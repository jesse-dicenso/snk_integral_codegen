#
#   For generating integral kernel C++ code
#

from multishells import MULTISHELLS, num_cartesian_integrals
from recurrences import (do_VRR_multishell, get_hrr_blist, do_HRR_multishell, build_VRR_dag, build_HGP_dag,
                         build_HRR_dag, vrr_targets_multishell)
from codestrings import get_codestrings
import shg

import re
from contextlib import nullcontext
from pathlib import Path
from sympy import cse, Mul
from sympy.printing.c import C99CodePrinter

class CustomCPrinter(C99CodePrinter):
    def _print_Pow(self, expr):
        base, exp = expr.as_base_exp()
        if exp.is_Integer and exp.is_positive:
            base_str = self._print(base)
            return "*".join([base_str] * int(exp))
        return super()._print_Pow(expr)

def ccode_nopow(expr, **settings):
    return CustomCPrinter(settings).doprint(expr)

#########################################
#                                       #
#   Expression generation / scheduling  #
#                                       #
#########################################

#   method (per-primitive integrals: the VRR kernel's integrals / the HRR kernel's base integrals):
#       'cse'  : fully unroll every target integral, then sympy.cse (original approach)
#       'dag'  : one temporary per recurrence intermediate (build_VRR_dag), then sympy.cse on top.
#                Far fewer operations for different-center integrals.
#       'hgp'  : OS on one center + HRR inside the grid loop (build_HGP_dag); VRR kernels with
#                different centers only (for HRR kernel base integrals it is the same as 'dag').
#       'shg'  : same-center kernels only (shg.py): the integrals separate into a radial part that
#                depends on the exponents, a few scalars per grid point accumulated over the
#                primitives, and an angular part that does not, evaluated once per grid point after
#                the primitive loop (the solid-harmonic Gaussian idea of Golze et al. 2017, in the
#                exact closed form of the same-center OS recurrence). Always tiled. Same-center VRR
#                kernels also contain the recurrence kernel and use it below SNK_SHG_MIN_NPRIM
#                primitives (shg_min_nprim, default 2).
#       'auto' : same-center kernels: 'shg' (if tile_bytes is set; measured faster for every kernel
#                and nprim on Zen 5, with the recurrence fallback for single-primitive VRR calls).
#                Otherwise build every applicable candidate and keep the one with the fewest
#                floating point operations per grid point (count_ops): 'cse' / 'dag' for
#                same-center (untiled), 'dag' / 'hgp' for different-center (the fully unrolled form
#                is far more expensive there, and very slow to generate at high L).
#
#   path_search (different-center VRR / HRR kernels; default 'auto'): also consider the recursion
#       path found by pathsearch.py, where every intermediate may be built by VRR on A, VRR on B or
#       HRR (at any auxiliary index), and an HRR kernel may contract any set of intermediates. The
#       searched path is kept only where it has fewer operations (VRR kernels: per primitive; HRR
#       kernels: at every nprim of pathsearch.HRR_NPRIMS), so it is never a worse choice by the cost
#       model. 'auto': the plan stored in paths/, if there is one; True: also search a missing plan
#       (deterministic, can take minutes for high L); False: the round 3 paths only.
#
#   hrr_store_order (HRR kernels): statement order of the HRR step, as store_order; default None:
#       'end' (the original order), or store_order's rule with path_search.
#
#   hrr_method (HRR kernels: the final HRR step, once per contracted shell pair):
#       'cse'  : fully unrolled HRR + sympy.cse (original)
#       'dag'  : one temporary per HRR intermediate (build_HRR_dag) + sympy.cse
#       'auto' : the one with fewer operations
#
#   store_order:
#       'end'  : all temporaries first, then all integral stores (original)
#       'asap' : each integral is stored right after the last temporary it needs. This changes
#                register pressure; whether it helps depends on the kernel and compiler.
#       'greedy': register-pressure-aware list schedule of temporaries and stores (greedy_order):
#                roughly halves the peak number of live grid values compared with 'end'.
#       'auto' : 'greedy' only for bodies where 'end' keeps more than greedy_min_live grid values
#                live at once (peak_live), 'end' otherwise (resolve_store_order). Below that the
#                values fit in the vector registers anyway and the greedy order only costs
#                instruction-level parallelism (measured up to ~1.5x slower for small kernels).
#
#   greedy_min_live (default 32, the vector register count of AVX-512, NEON and SVE): the threshold
#       of store_order='auto'. A hardware parameter in principle (16 for AVX2 / SSE may be better, not
#       measured); on Zen 5 the greedy order started to pay off between 28 and 36 live values.

METHODS = ('auto', 'cse', 'dag', 'hgp', 'shg')

def resolve_method(method, same_center, hrr_base=False):
    """list of candidate methods for the per-primitive expressions"""
    if method not in METHODS:
        raise ValueError(f"codegen: unknown method '{method}' (expected one of {METHODS}).")
    if method == 'auto':
        if same_center:
            return ['cse', 'dag']
        return ['dag'] if hrr_base else ['dag', 'hgp']
    if method == 'hgp' and (same_center or hrr_base):
        return ['dag']      # one-center base integrals / AB = 0: nothing to transfer
    if method == 'shg' and not same_center:
        raise ValueError("codegen: method 'shg' is only for same-center kernels.")
    return [method]

#####################################
#                                   #
#   Operation count (cost model)    #
#                                   #
#####################################

#   Counts the C operations of the expressions as they are printed, per grid point: an Add with k
#   terms -> k-1 add/sub; a Mul with k grid-dependent factors -> k-1 mul, +1 if it also has
#   grid-independent factors (those are grouped and hoisted out of the grid loop); a lone -1 factor
#   is a negation unless it sits inside an Add (then it is a subtraction); x**n -> n-1 mul.
#   Grid-independent temporaries are hoisted (see schedule()) and not counted.

def _grid_dependent(e, grid_syms):
    return any(s.name.endswith('[g]') or (s in grid_syms) for s in e.free_symbols)

def _count(e, grid_syms, parent_add=False):
    if e.is_Symbol or e.is_Number or not _grid_dependent(e, grid_syms):
        return 0
    if e.is_Add:
        return len(e.args) - 1 + sum(_count(t, grid_syms, True) for t in e.args)
    if e.is_Mul:
        coeff, rest = e.as_coeff_Mul()
        facs = Mul.make_args(rest)
        var = [t for t in facs if _grid_dependent(t, grid_syms)]
        has_inv = len(var) < len(facs) or coeff not in (1, -1)
        n = len(var) - 1 + (1 if has_inv else 0)
        if coeff == -1 and not has_inv and not parent_add:
            n += 1
        return n + sum(_count(t, grid_syms) for t in var)
    if e.is_Pow:
        b, ex = e.as_base_exp()
        return int(ex) - 1 + _count(b, grid_syms)
    raise ValueError(f"codegen.count_ops: unexpected expression {e}")

def count_ops(repls, exprs):
    """(operations per grid point, grid-dependent temporaries) for sympy.cse-style (repls, exprs)"""
    grid_syms, total = set(), 0
    for s, e in repls:
        if _grid_dependent(e, grid_syms):
            grid_syms.add(s)
        total += _count(e, grid_syms)
    total += sum(_count(e, grid_syms) for e in exprs)
    return total, len(grid_syms)

def cheapest(candidates, verbose=False, what=""):
    """candidates: list of (name, thunk returning (repls, exprs)). Returns (name, repls, exprs)."""
    best = None
    for name, thunk in candidates:
        repls, exprs = thunk()
        cost = count_ops(repls, exprs)
        if verbose and len(candidates) > 1:
            print(f"  {what} '{name}': {cost[0]} operations, {cost[1]} temporaries per grid point")
        if best is None or cost < best[0]:
            best = (cost, name, repls, exprs)
    if verbose:
        print(f"  {what}: using '{best[1]}'")
    return best[1], best[2], best[3]

def dag_cse(assignments, outputs):
    """
    CSE on top of the recurrence DAG. Returns (repls, exprs) in the same form as sympy.cse:
    repls is an ordered list of (Symbol, expr), with every CSE temporary placed right before
    the first DAG node that uses it.
    """
    n = len(assignments)
    cse_repls, reduced = cse([e for _, e in assignments] + list(outputs), optimizations='basic')
    node_exprs, out_exprs = reduced[:n], reduced[n:]
    cse_def = dict(cse_repls)
    cse_pos = {s: k for k, (s, _) in enumerate(cse_repls)}
    emitted = set()
    repls = []

    def emit_needed(expr):
        needed, stack = set(), [expr]
        while stack:
            for s in stack.pop().free_symbols:
                if s in cse_def and s not in emitted and s not in needed:
                    needed.add(s)
                    stack.append(cse_def[s])
        for s in sorted(needed, key=cse_pos.get):   # sympy.cse output is already topologically ordered
            repls.append((s, cse_def[s]))
            emitted.add(s)

    for (sym, _), expr in zip(assignments, node_exprs):
        emit_needed(expr)
        repls.append((sym, expr))
    for expr in out_exprs:
        emit_needed(expr)
    # drop temporaries nothing uses any more (CSE can make DAG nodes redundant, e.g. same-center)
    live = set().union(*(e.free_symbols for e in out_exprs)) if out_exprs else set()
    kept = []
    for s, e in reversed(repls):
        if s in live:
            kept.append((s, e))
            live |= e.free_symbols
    return kept[::-1], out_exprs

def vrr_cse_exprs(targets, unrolled_exprs_fn, same_center, method, verbose=False, hrr_base=False, extra=None):
    """
    per-primitive (repls, exprs) with the given method; 'auto' keeps the cheapest candidate.
    extra: further candidates {name: builder}, compared with the method's (e.g. the searched path)
    """
    builders = {
        'cse': lambda: cse(unrolled_exprs_fn(), optimizations='basic'),
        'dag': lambda: dag_cse(*build_VRR_dag(targets, same_center, verbose)),
        'hgp': lambda: dag_cse(*build_HGP_dag(targets, verbose)),
    }
    builders.update(extra or {})
    cands = resolve_method(method, same_center, hrr_base) + list(extra or {})
    if verbose:
        print(f"Building per-primitive expressions (candidates {cands})...")
    _, repls, exprs = cheapest([(m, builders[m]) for m in cands], verbose, "per-primitive")
    return repls, exprs

def shg_exprs(vLA, vLB):
    """method 'shg': (repls, exprs, ratio indices) of the per-primitive part and (repls, exprs) of
    the finish step, which runs once per grid point after the primitive loop"""
    prim_exprs, ratio_idx, _ = shg.prim_targets(vLA, vLB)
    prim_repls, prim_exprs = cse(prim_exprs, optimizations='basic')
    return (prim_repls, prim_exprs, ratio_idx), dag_cse(*shg.finish_dag(vLA, vLB))

def vrr_kernel_exprs(vLA, vLB, same_center, method='auto', path_search=False, verbose=False):
    """
    The per-primitive (repls, exprs) of a VRR kernel, in output order. path_search ('auto': stored
    plans, True: also search missing ones): the searched path (pathsearch.py; different-center
    kernels) is a further candidate, kept if it is cheaper.
    """
    extra = {}
    if path_search and not same_center:
        import pathsearch           # imported here: pathsearch imports codegen
        dag = pathsearch.plan_dag('vrr', vLA, vLB, search_missing=path_search is True)
        if dag is not None:         # the final integrals, in output order
            extra['path'] = lambda: dag_cse(dag[0], [v for v, _ in dag[1]])
    return vrr_cse_exprs(vrr_targets_multishell(vLA, vLB), lambda: do_VRR_multishell(vLA, vLB, same_center, verbose),
                         same_center, method, verbose, extra=extra)

def hrr_kernel_exprs(vLA, vLB, same_center, method='auto', hrr_method='auto', path_search=False, max_base=None,
                     verbose=False):
    """
    (base repls, base exprs, base ratio indices, step repls, step exprs) of an HRR kernel: the
    contracted base values, built per primitive, and the HRR step after the contraction.
    path_search ('auto': stored plans, True: also search missing ones; different-center kernels):
    the searched plan (pathsearch.py), and its base values
    with today's step when they are today's base integrals, compete with today's; a candidate
    replaces today's only if it is cheaper at every nprim of pathsearch.HRR_NPRIMS (accumulation
    included) and has at most max_base base values (untiled kernels accumulate in the host's
    base_integrals buffer).
    """
    nblocks = len(vLA)*len(vLB)
    hrr_blist = get_hrr_blist(vLA, vLB, same_center)
    unroll_base = 'cse' in resolve_method(method, same_center, hrr_base=True)
    hrr_bi_exprs, hrr_exprs = do_HRR_multishell(vLA, vLB, same_center, hrr_blist, verbose, unroll_base)
    br, be = vrr_cse_exprs([k[:6] for k in hrr_blist], lambda: hrr_bi_exprs, same_center, method, verbose, hrr_base=True)
    sr, se = hrr_step_exprs(vLA, vLB, same_center, hrr_blist, lambda: hrr_exprs, hrr_method, verbose)
    today = (br, be, hrr_base_ratio_indices(vLA, vLB, same_center) if nblocks > 1 else [None]*len(be), sr, se)
    if not path_search or same_center:
        return today
    import pathsearch               # imported here: pathsearch imports codegen
    dag = pathsearch.plan_dag('hrr', vLA, vLB, search_missing=path_search is True)
    if dag is None:
        return today
    pre, acc, post, outputs = dag
    ratio = lambda node: node[1] if node[1] != nblocks - 1 else None
    cands = [today, dag_cse(pre, [v for v, _ in acc]) + ([ratio(n) for _, n in acc],) + dag_cse(post, outputs)]
    value = {n[2] + n[3] + (vLA[n[1] // len(vLB)], vLB[n[1] % len(vLB)]): v for v, n in acc}
    if set(value) == set(hrr_blist):
        cands.append(dag_cse(pre, [value[k] for k in hrr_blist]) + today[2:])
    counts = [(count_ops(c[0], c[1])[0], len(c[1]), sum(r is not None for r in c[2]), count_ops(c[3], c[4])[0])
              for c in cands]
    tot = lambda k, n: n*(counts[k][0] + counts[k][2]) + (n - 1)*counts[k][1] + counts[k][3]
    ok = [k for k in range(len(cands)) if max_base is None or counts[k][1] <= max_base]
    best = min(ok, key=lambda k: max(tot(k, n) / tot(0, n) for n in pathsearch.HRR_NPRIMS))
    if verbose:
        names = ["today", "path", "path base + today's step"]
        for k, c in enumerate(counts):
            print(f"  HRR kernel '{names[k]}': {c[0]} + {c[3]} operations, {c[1]} base values")
        print(f"  HRR kernel: using '{names[best]}'")
    return cands[best]

def peak_live(stmts):
    """peak number of grid temporaries live at once when the grid loop's statements run in this order"""
    defs = {st[1] for st in stmts if st[0] == 't'}
    last = {}
    for k, st in enumerate(stmts):
        for s in st[2].free_symbols:
            if s in defs:
                last[s] = k
    live = peak = 0
    for k, st in enumerate(stmts):
        if st[0] == 't' and st[1] in last:
            live += 1
            peak = max(peak, live)
        for s in st[2].free_symbols:
            if s in defs and last[s] == k:
                live -= 1
    return peak

def resolve_store_order(store_order, repls, exprs, greedy_min_live=32):
    """'auto' (as measured fastest on Zen 5, all 146 kernels with LA + LB <= 8): the greedy schedule
    only when the original order keeps more than greedy_min_live grid values live at once. Below
    that (e.g. VRR P|P, S|D, G|S same-center, HRR P|P) the greedy order was neutral to ~1.5x slower;
    above it (e.g. VRR F|P, D|D, G|F, HRR G|G) it reduces spilling and was up to ~1.5x faster."""
    if store_order != 'auto':
        return store_order
    _, stmts = schedule(repls, exprs, 'end')
    return 'greedy' if peak_live(stmts) > greedy_min_live else 'end'

def hrr_step_exprs(vLA, vLB, same_center, hrr_blist, hrr_exprs_fn, hrr_method, verbose=False):
    """the final HRR step's (repls, exprs); 'auto' keeps the cheaper of unrolled+CSE and the DAG"""
    if hrr_method not in ('auto', 'cse', 'dag'):
        raise ValueError(f"codegen: unknown hrr_method '{hrr_method}' (expected 'auto', 'cse' or 'dag').")
    builders = {
        'cse': lambda: cse(hrr_exprs_fn(), optimizations='basic'),
        'dag': lambda: dag_cse(*build_HRR_dag(vLA, vLB, same_center, hrr_blist, verbose)),
    }
    cands = ['cse', 'dag'] if hrr_method == 'auto' else [hrr_method]
    _, repls, exprs = cheapest([(m, builders[m]) for m in cands], verbose, "HRR step")
    return repls, exprs

def schedule(repls, exprs, store_order):
    """
    Split into per-primitive scalars (no grid dependence; hoisted out of the grid loop) and the
    ordered statements of the grid loop: ('t', Symbol, expr) temporaries and ('o', index, expr) stores.
    """
    if store_order not in ('end', 'asap', 'greedy'):
        raise ValueError(f"codegen: unknown store_order '{store_order}' (expected 'auto', 'end', 'asap' or 'greedy').")
    grid_syms = set()
    hoisted, body = [], []
    for s, e in repls:
        if _grid_dependent(e, grid_syms):
            grid_syms.add(s)
            body.append(('t', s, e))
        else:
            hoisted.append((s, e))
    if store_order == 'end':
        return hoisted, body + [('o', i, e) for i, e in enumerate(exprs)]
    if store_order == 'greedy':
        return hoisted, greedy_order(body + [('o', i, e) for i, e in enumerate(exprs)])
    pos = {st[1]: k for k, st in enumerate(body)}
    stores_after = {}
    for i, e in enumerate(exprs):
        k = max((pos[s] for s in e.free_symbols if s in pos), default=-1)
        stores_after.setdefault(k, []).append(i)
    stmts = [('o', i, exprs[i]) for i in stores_after.get(-1, [])]
    for k, st in enumerate(body):
        stmts.append(st)
        stmts += [('o', i, exprs[i]) for i in stores_after.get(k, [])]
    return hoisted, stmts

def greedy_order(stmts):
    """
    Register-pressure-aware list schedule of the grid loop's statements (GCC barely reorders
    straight-line code on x86, so the emitted order is close to the machine order). At each step,
    among the statements whose inputs are all computed, take the one that increases the number of
    live grid values the least (a store or a statement consuming the last use of its operands
    first), ties broken by the original order. Typically halves the peak number of live values.
    """
    n = len(stmts)
    defs = {st[1]: k for k, st in enumerate(stmts) if st[0] == 't'}
    used = [{s for s in st[2].free_symbols if s in defs} for st in stmts]
    users = {}
    for k, u in enumerate(used):
        for s in u:
            users.setdefault(s, []).append(k)
    remaining = {s: len(v) for s, v in users.items()}
    npred = [len(u) for u in used]
    ready = [k for k in range(n) if npred[k] == 0]

    def key(k):     # (live values added - live values freed, original position)
        adds = 1 if (stmts[k][0] == 't' and stmts[k][1] in users) else 0
        return (adds - sum(1 for s in used[k] if remaining[s] == 1), k)

    order = []
    while ready:
        best = min(ready, key=key)
        ready.remove(best)
        order.append(best)
        for s in used[best]:
            remaining[s] -= 1
        if stmts[best][0] == 't':
            for u in users.get(stmts[best][1], []):
                npred[u] -= 1
                if npred[u] == 0:
                    ready.append(u)
    assert len(order) == n
    return [stmts[k] for k in order]

def tpi_multiples(repls, exprs):
    """integer c for every tpi_c (= c*tpi) symbol used by the DAG expressions"""
    found = set()
    for e in [e for _, e in repls] + list(exprs):
        for s in e.free_symbols:
            m = re.fullmatch(r"tpi_(\d+)", s.name)
            if m:
                found.add(int(m.group(1)))
    return sorted(found)

#####################################
#                                   #
#   Contraction coefficient ratios  #
#                                   #
#####################################

def vrr_ratio_indices(vLA, vLB):
    """ratio index (or None for the max-L shell pair) for every integral, in output order"""
    nLA, nLB = len(vLA), len(vLB)
    idx = []
    for iLA in range(nLA):
        LA = vLA[iLA]
        for lax in range(LA,-1,-1):
            for lay in range(LA-lax,-1,-1):
                for iLB in range(nLB):
                    LB = vLB[iLB]
                    n = (LB+1)*(LB+2)//2
                    r = None if (iLA==(nLA-1)) and (iLB==(nLB-1)) else iLA*nLB+iLB
                    idx += [r]*n
    return idx

def hrr_base_ratio_indices(vLA, vLB, same_center):
    """ratio index (or None for the max-L shell pair) for every HRR base integral, in output order"""
    nLA, nLB = len(vLA), len(vLB)
    idx = []
    for iLA in range(nLA):
        LA = vLA[iLA]
        for iLB in range(nLB):
            LB = vLB[iLB]
            Ls = [LA+LB] if same_center else range(max(LA,LB), LA+LB+1)
            n = sum((L+1)*(L+2)//2 for L in Ls)
            r = None if (iLA==(nLA-1)) and (iLB==(nLB-1)) else iLA*nLB+iLB
            idx += [r]*n
    return idx

#####################################
#                                   #
#   C++ writing helpers             #
#                                   #
#####################################

NOINLINE_MACRO = ("#ifndef SNK_NOINLINE\n#if defined(__GNUC__)\n#define SNK_NOINLINE __attribute__((noinline))\n"
                  "#else\n#define SNK_NOINLINE\n#endif\n#endif\n")

def prototypes(func_name, hrr, need_coeff_ratios, same_center, pure=False):
    """(declaration for the header, template definition, float and double instantiations)"""
    args_T, args_f, args_d, header = get_codestrings(hrr, need_coeff_ratios, same_center, pure)
    return (f"void {func_name}(\n{header}", f"void {func_name}(\n{args_T}",
            f"void {func_name}<float>(\n{args_f}", f"void {func_name}<double>(\n{args_d}")

def write_header(dname, func_name, func_proto_h):
    with open(f"{dname}/{func_name}.h", 'w') as f:
        f.write(f"#ifndef SNK_{func_name}\n")
        f.write(f"#define SNK_{func_name}\n\n")
        f.write("template <typename T>\n")
        f.write(f"{func_proto_h}\n\n")
        f.write(f"#endif // SNK_{func_name}")

def prim_kernel_args(same_center, need_coeff_ratios):
    """(parameter list, argument list) shared by the per-primitive helper and its call sites"""
    params = ["const T* v_scaled_boys", "const T* v_p", "const T* v_PGx", "const T* v_PGy", "const T* v_PGz"]
    if not same_center:
        params += ["const T* v_PAx", "const T* v_PAy", "const T* v_PAz", "T ABx", "T ABy", "T ABz"]
    if need_coeff_ratios:
        params += ["const T* v_ratios"]
    args = [p.split()[-1] for p in params]
    return params, args

#   Grid tiling (tile_bytes):
#       None : every primitive sweeps the whole grid batch, accumulating straight into the output
#              buffer (HRR kernels: into base_integrals, then one HRR pass). With nci output streams
#              at a stride of gb_size, a power-of-two gb_size maps them onto a few L1 cache sets and
#              every primitive re-reads/re-writes the whole buffer from L2.
#       int  : the grid batch is processed in tiles of TB points; all primitives of a tile are
#              accumulated into a contiguous scratch tile on the stack (nout x TB, 64-byte aligned,
#              at most SNK_TILE_BYTES; default tile_bytes) that stays in L1, which is then written
#              out once (VRR) or turned into the final integrals by the HRR step (HRR kernels; the
#              base_integrals argument is then not used). The scratch stride TB is a compile-time
#              constant, so the output addresses are immediate offsets instead of nout pointers.
#              TB is a multiple of 64 bytes; SNK_TILE_BYTES can be overridden when compiling.

def write_tile_struct(f, struct_name, nout, tile_bytes, vrr=False):
    f.write("#ifndef SNK_TILE_BYTES\n")
    f.write(f"#define SNK_TILE_BYTES {tile_bytes}  // scratch tile per call, meant to stay in L1 (override with -DSNK_TILE_BYTES=...)\n")
    f.write("#endif\n")
    if vrr:
        f.write("#ifndef SNK_TILE_MIN_NPRIM\n")
        f.write("#define SNK_TILE_MIN_NPRIM 3  // VRR kernels: fewer primitives accumulate straight into the output, untiled\n")
        f.write("#endif\n")
        f.write("#ifndef SNK_TILE_MIN_BYTES\n")
        f.write("#define SNK_TILE_MIN_BYTES SNK_TILE_BYTES  // VRR kernels: untiled if the output buffer is no larger\n")
        f.write("#endif\n")
    f.write("#ifndef SNK_TILE_MAX\n#define SNK_TILE_MAX 64  // grid points per tile, upper bound\n#endif\n\n")
    f.write("// grid points per tile: 64 bytes times a power of two (so that power-of-two batches split into\n")
    f.write(f"// whole tiles), as large as fits ({nout} x TB values) into SNK_TILE_BYTES, at most SNK_TILE_MAX\n")
    f.write(f"template <typename T> struct {struct_name} {{\n")
    f.write("    enum { LINE = 64 / (int)sizeof(T),\n")
    f.write(f"           M = SNK_TILE_BYTES / ({nout} * (int)sizeof(T)) / LINE,\n")
    f.write("           P = M >= 64 ? 64 : M >= 32 ? 32 : M >= 16 ? 16 : M >= 8 ? 8 : M >= 4 ? 4 : M >= 2 ? 2 : 1,\n")
    f.write("           FIT = LINE * P,\n")
    f.write("           value = FIT > SNK_TILE_MAX ? (SNK_TILE_MAX > LINE ? SNK_TILE_MAX : LINE) : FIT };\n")
    f.write("};\n\n")

def write_prim_kernel(f, helper_name, outname, nout, repls, exprs, ratio_idx,
                      same_center, need_coeff_ratios, nratios, Nmax, store_order):
    """
    One primitive shellpair's contribution to grid points g0 .. g0+nb-1, written once as a template:
    ACCUMULATE == false overwrites the output buffer (first primitive), true accumulates into it.
    LD is the output buffer's leading dimension (compile-time tile size), or 0 for gb_size; NB the
    number of grid points (compile-time: full tiles), or 0 for the runtime nb.

    Note: 'out' is deliberately NOT __restrict. Every output pointer below is derived from it,
    and GCC treats __restrict pointers derived from one __restrict pointer as possibly aliasing
    each other, which serializes the loads/stores and causes heavy spilling.
    """
    params, _ = prim_kernel_args(same_center, need_coeff_ratios)
    hoisted, stmts = schedule(repls, exprs, store_order)

    f.write("template <typename T, bool ACCUMULATE, int LD, int NB>\n")
    f.write(f"static inline void {helper_name}(\n")
    f.write("        T* out,\n")
    for p in params:
        f.write(f"        {p},\n")
    f.write("        int prim,\n        int g0,\n        int nb,\n        int gb_size)\n{\n")

    f.write("    const int ld = LD > 0 ? LD : gb_size;\n")
    for i in range(nout):
        f.write(f"    T* __restrict {outname}_{i} = &out[{i}*ld];\n")
    f.write("\n")

    # per-primitive scalars, only those the expressions use (no unused-variable warnings)
    used = set()
    for e in [e for _, e in repls] + list(exprs):
        used |= {s.name for s in e.free_symbols}
    multiples = tpi_multiples(repls, exprs)
    if 'tpi' in used or multiples:
        f.write("    const T tpi = T(0.5) / v_p[prim];\n")
    for c in multiples:
        f.write(f"    const T tpi_{c} = T({c}) * tpi;\n")
    if 'htpi' in used:          # method 'shg': tpi/2
        f.write("    const T htpi = T(0.25) / v_p[prim];\n")
    if not same_center:
        for c in "xyz":
            if f"PA{c}" in used:
                f.write(f"    const T PA{c} = v_PA{c}[prim];\n")
        for c in "xyz":
            if f"PB{c}" in used:
                f.write(f"    const T PB{c} = v_PA{c}[prim] + AB{c};\n")
    for c in "xyz":
        if f"PG{c}[g]" in used:
            f.write(f"    const T* __restrict PG{c} = &v_PG{c}[prim*gb_size + g0];\n")
    if need_coeff_ratios:
        f.write(f"    const T* __restrict ratios = &v_ratios[prim*{nratios}];\n")
    for N in range(0, Nmax+1):
        if f"scaled_boys_{N}[g]" in used:
            f.write(f"    const T* __restrict scaled_boys_{N} = &v_scaled_boys[(prim*{(Nmax+1)}+{N})*gb_size + g0];\n")
    for s, e in hoisted:
        f.write(f"    const T {s} = {ccode_nopow(e)};\n")

    f.write("\n    const int n = NB > 0 ? NB : nb;   // tiles are always full: compile-time trip count\n")
    f.write("    #pragma omp simd\n")
    f.write("    for (int g = 0; g < n; ++g) {\n")
    for st in stmts:
        if st[0] == 't':
            f.write(f"        const T {st[1]} = {ccode_nopow(st[2])};\n")
        else:
            i, e = st[1], st[2]
            val = ccode_nopow(e)
            if ratio_idx[i] is not None:
                val = f"ratios[{ratio_idx[i]}] * ({val})"
            f.write(f"        {{ const T r = {val}; if (ACCUMULATE) {outname}_{i}[g] += r; else {outname}_{i}[g] = r; }}\n")
    f.write("    } // for g\n")
    f.write(f"}} // {helper_name}\n\n")

def write_prim_loop(f, helper_name, buffer, same_center, need_coeff_ratios, ld="0", ntile="0", g0="0", nb="gb_size", indent="    "):
    """overwrite with the first primitive, accumulate the rest (no zeroing of the buffer needed)"""
    _, args = prim_kernel_args(same_center, need_coeff_ratios)
    a = ", ".join(args)
    f.write(f"{indent}// overwrite integrals for first primitive, accumulate otherwise\n")
    f.write(f"{indent}{helper_name}<T, false, {ld}, {ntile}>({buffer}, {a}, 0, {g0}, {nb}, gb_size);\n")
    f.write(f"{indent}for (int prim = 1; prim < nprim; ++prim)\n")
    f.write(f"{indent}    {helper_name}<T, true, {ld}, {ntile}>({buffer}, {a}, prim, {g0}, {nb}, gb_size);\n")

def write_tiled_prims(f, helper_name, struct_name, nout, Nmax, nratios, same_center, need_coeff_ratios, finish_full, finish_small):
    """
    Tile loop: every tile is a full TB points (the last one overlaps the previous one and recomputes
    a few points, bit-identically), so the per-primitive body always has a compile-time trip count.
    Batches smaller than one tile copy each primitive's grid inputs into a padded tile instead.
    finish_full(indent) / finish_small(indent) write the code that consumes the finished tile.
    """
    _, args = prim_kernel_args(same_center, need_coeff_ratios)
    f.write(f"    const int TB = {struct_name}<T>::value;\n")
    f.write(f"    alignas(64) T tile[{nout}*TB];\n")
    f.write("    if (gb_size >= TB) {\n")
    f.write("        for (int t0 = 0; t0 < gb_size; t0 += TB) {\n")
    f.write("            const int g0 = t0 + TB <= gb_size ? t0 : gb_size - TB;   // last tile overlaps\n")
    write_prim_loop(f, helper_name, "tile", same_center, need_coeff_ratios, ld="TB", ntile="TB", g0="g0", nb="TB", indent="            ")
    finish_full(f, "            ")
    f.write("        }\n")
    f.write("    } else {\n")
    f.write("        // small batch: pad each primitive's grid inputs (boys 0..Nmax, PGx, PGy, PGz) to one tile\n")
    f.write(f"        alignas(64) T pin[{Nmax + 4}*TB];\n")
    f.write("        for (int prim = 0; prim < nprim; ++prim) {\n")
    f.write("            for (int g = 0; g < TB; ++g) {\n")
    f.write("                const bool in = g < gb_size;\n")
    f.write(f"                for (int k = 0; k <= {Nmax}; ++k) pin[k*TB + g] = in ? v_scaled_boys[(prim*{Nmax + 1} + k)*gb_size + g] : T(0);\n")
    f.write(f"                pin[{Nmax + 1}*TB + g] = in ? v_PGx[prim*gb_size + g] : T(0);\n")
    f.write(f"                pin[{Nmax + 2}*TB + g] = in ? v_PGy[prim*gb_size + g] : T(0);\n")
    f.write(f"                pin[{Nmax + 3}*TB + g] = in ? v_PGz[prim*gb_size + g] : T(0);\n")
    f.write("            }\n")
    sub = {"v_scaled_boys": "pin", "v_p": "v_p + prim", "v_PGx": f"pin + {Nmax + 1}*TB", "v_PGy": f"pin + {Nmax + 2}*TB",
           "v_PGz": f"pin + {Nmax + 3}*TB", "v_PAx": "v_PAx + prim", "v_PAy": "v_PAy + prim", "v_PAz": "v_PAz + prim",
           "v_ratios": f"v_ratios + prim*{nratios}"}
    pa = ", ".join(sub.get(x, x) for x in args)
    f.write(f"            if (prim == 0) {helper_name}<T, false, TB, TB>(tile, {pa}, 0, 0, TB, TB);\n")
    f.write(f"            else           {helper_name}<T, true, TB, TB>(tile, {pa}, 0, 0, TB, TB);\n")
    f.write("        }\n")
    finish_small(f, "        ")
    f.write("    }\n")

def write_finish_step(f, helper_name, nbase, nout, hoisted, stmts, params=(), setup=()):
    """
    The step after the primitive loop, for grid points g0 .. g0+n-1 (n = NB if NB > 0, else nb):
    accumulated values (leading dimension LDB, or gb_size for LDB == 0, already offset to g0) ->
    integrals (leading dimension gb_size). HRR kernels: the HRR step (params: AB for different
    centers); method 'shg': the angular part (params: P - G, read from primitive 0 by setup lines).
    """
    used = set()
    for e in [e for _, e in hoisted] + [st[2] for st in stmts]:
        used |= {x.name for x in e.free_symbols}
    f.write("template <typename T, int LDB, int NB>\n")
    f.write(f"static inline void {helper_name}(\n")
    f.write("        T* integrals,\n        const T* base,\n")
    for p in params:
        f.write(f"        {p},\n")
    f.write("        int g0,\n        int nb,\n        int gb_size)\n{\n")
    f.write("    const int ldb = LDB > 0 ? LDB : gb_size;\n")
    for i in range(nbase):
        if f"base_integral_{i}[g]" in used:
            f.write(f"    const T* __restrict base_integral_{i} = &base[{i}*ldb];\n")
    for line in setup:
        f.write(f"    {line}\n")
    for i in range(nout):
        f.write(f"    T* __restrict integral_{i} = &integrals[{i}*gb_size + g0];\n")
    for sym, e in hoisted:
        f.write(f"    const T {sym} = {ccode_nopow(e)};\n")
    f.write("\n    const int n = NB > 0 ? NB : nb;\n")
    f.write("    #pragma omp simd\n")
    f.write("    for (int g = 0; g < n; ++g) {\n")
    for st in stmts:
        if st[0] == 't':
            f.write(f"        const T {st[1]} = {ccode_nopow(st[2])};\n")
        else:
            f.write(f"        integral_{st[1]}[g] = {ccode_nopow(st[2])};\n")
    f.write("    } // for g\n")
    f.write(f"}} // {helper_name}\n\n")

def generate_shg(kind, MSA, MSB, dname="SNK_CODEGEN", verbose=False, store_order='auto', tile_bytes=16384,
                 greedy_min_live=32, shg_min_nprim=2, fallback_method='auto'):
    """
    Same-center VRR or HRR kernel with method 'shg' (see shg.py): the per-primitive body
    accumulates the radial scalars of every (LA, LB) block in an on-stack tile, the finish step
    turns them into the integrals with P - G. Same interface and outputs as the other methods
    (an HRR kernel's base_integrals argument is not used).
    VRR kernels also contain the recurrence kernel (fallback_method, as a static function) and use
    it when called with fewer than SNK_SHG_MIN_NPRIM primitives (default shg_min_nprim = 2): with
    a single primitive there is nothing to amortize the finish step over, and for small kernels
    the recurrence is faster (measured on Zen 5; HRR kernels use 'shg' for every nprim).
    """
    if not tile_bytes:
        raise ValueError("codegen: method 'shg' needs tile_bytes (the accumulators live in the tile).")
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    hrr = (kind == "HRR")
    nLA, nLB = len(vLA), len(vLB)
    LAmax, LBmax = max(vLA), max(vLB)
    Nmax = LAmax + LBmax
    nci = num_cartesian_integrals(vLA, vLB)
    if verbose:
        print(f"Automatic integral code generation, {MSA}-{MSB} (multi)shellpair, same center, method 'shg', "
              f"{nci} cartesian integrals.")

    (prim_repls, prim_exprs, ratio_idx), (fin_repls, fin_exprs) = shg_exprs(vLA, vLB)
    prim_order = resolve_store_order(store_order, prim_repls, prim_exprs, greedy_min_live)
    fin_order = resolve_store_order(store_order, fin_repls, fin_exprs, greedy_min_live)
    fin_hoisted, fin_stmts = schedule(fin_repls, fin_exprs, fin_order)
    if verbose:
        print(f"  per primitive: {count_ops(prim_repls, prim_exprs)[0]} operations, finish: "
              f"{count_ops(fin_repls, fin_exprs)[0]} operations per grid point")

    need_coeff_ratios = (nLA > 1) or (nLB > 1)
    func_name = f"{kind}_{MSA}_{MSB}_SAMECENTER"
    func_proto_h, func_proto_T, func_proto_f, func_proto_d = prototypes(func_name, hrr, need_coeff_ratios, True)
    Path(dname).mkdir(parents=True, exist_ok=True)
    write_header(dname, func_name, func_proto_h)

    helper_name, fin_name, tile_name = f"{func_name}_prim", f"{func_name}_fin", f"{func_name}_tile"
    nacc = len(prim_exprs)
    _, pargs = prim_kernel_args(True, need_coeff_ratios)
    call_args = ", ".join(["integrals"] + pargs + ["nprim", "gb_size"])
    with open(f"{dname}/{func_name}.C", 'w') as f:
        f.write(f'#include "{func_name}.h"\n\n')
        if not hrr:
            # the recurrence kernel, for calls with few primitives
            generate_vrr(MSA, MSB, True, dname, False, fallback_method, store_order, tile_bytes, greedy_min_live,
                         _into=f, _name=f"{func_name}_os")
        write_tile_struct(f, tile_name, nacc, tile_bytes)
        write_prim_kernel(f, helper_name, "acc", nacc, prim_repls, prim_exprs, ratio_idx,
                          True, need_coeff_ratios, nLA*nLB-1, Nmax, prim_order)
        fin_used = {x.name for e in [e for _, e in fin_hoisted] + [st[2] for st in fin_stmts] for x in e.free_symbols}
        write_finish_step(f, fin_name, nacc, len(fin_exprs), fin_hoisted, fin_stmts,
                          params=[f"const T* v_PG{c}" for c in "xyz"],
                          setup=[f"const T* __restrict PG{c} = &v_PG{c}[g0];   // primitive 0" if f"PG{c}[g]" in fin_used
                                 else f"(void)v_PG{c};" for c in "xyz"])
        f.write("template <typename T>\n")
        if hrr:
            f.write(f"{func_proto_T} \n{{\n")
            f.write("    if (nprim < 1) return;\n")
            f.write("    (void)base_integrals;  // not needed: the integrals are built from the accumulator tile\n")
        else:
            # own (not inlined) function: its tile makes a stack frame the fallback should not pay for
            f.write(NOINLINE_MACRO)
            f.write(f"SNK_NOINLINE static {prototypes(func_name + '_shg', False, need_coeff_ratios, True)[1]}\n{{\n")
        write_tiled_prims(f, helper_name, tile_name, nacc, Nmax, nLA*nLB-1, True, need_coeff_ratios,
                          lambda f, ind: f.write(f"{ind}{fin_name}<T, TB, TB>(integrals, tile, v_PGx, v_PGy, v_PGz, g0, TB, gb_size);\n"),
                          lambda f, ind: f.write(f"{ind}{fin_name}<T, TB, 0>(integrals, tile, v_PGx, v_PGy, v_PGz, 0, gb_size, gb_size);\n"))
        if hrr:
            f.write(f"}} // {func_name}\n\n")
        else:
            f.write(f"}} // {func_name}_shg\n\n")
            f.write("#ifndef SNK_SHG_MIN_NPRIM\n")
            f.write(f"#define SNK_SHG_MIN_NPRIM {shg_min_nprim}  // same-center VRR kernels: fewer primitives use the recurrence kernel\n")
            f.write("#endif\n\n")
            f.write("template <typename T>\n")
            f.write(f"{func_proto_T} \n{{\n")
            f.write("    if (nprim < 1) return;\n")
            f.write(f"    if (nprim < SNK_SHG_MIN_NPRIM) {func_name}_os<T>({call_args});\n")
            f.write(f"    else {func_name}_shg<T>({call_args});\n")
            f.write(f"}} // {func_name}\n\n")
        f.write(f"template {func_proto_f};\n\n")
        f.write(f"template {func_proto_d};\n\n")
    if verbose:
        print("Finished!")

#####################################
#                                   #
#   VRR Automatic Code Generation   #
#                                   #
#####################################

def generate_vrr(MSA, MSB, same_center, dname="SNK_CODEGEN", verbose=False, method='auto', store_order='auto',
                 tile_bytes=16384, greedy_min_live=32, shg_min_nprim=2, path_search='auto', _into=None, _name=None):
    """
    path_search: also consider the searched recursion path (pathsearch.py; different-center kernels):
    'auto' the stored plan, True also search a missing plan, False the round 3 paths.
    _into / _name (internal, used by generate_shg): write the kernel into the open file _into as a
    static function _name, without header file, #include and explicit instantiations.
    """
    if same_center and _into is None and (method == 'shg' or (method == 'auto' and tile_bytes)):
        return generate_shg("VRR", MSA, MSB, dname, verbose, store_order, tile_bytes, greedy_min_live,
                            shg_min_nprim, fallback_method='auto' if method == 'shg' else method)
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    nci = num_cartesian_integrals(vLA, vLB)

    nLA, nLB = len(vLA), len(vLB)
    LAmax, LBmax = max(vLA), max(vLB)
    Nmax = LAmax + LBmax

    if verbose:
        sc_str = "same center," if same_center else ""
        print(f"Automatic integral code generation, {MSA}-{MSB} (multi)shellpair,{sc_str} {nci} cartesian integrals.")

    cse_repls, cse_exprs = vrr_kernel_exprs(vLA, vLB, same_center, method, path_search, verbose)
    store_order = resolve_store_order(store_order, cse_repls, cse_exprs, greedy_min_live)

    if verbose:
        print("Writing generated code...")

    need_coeff_ratios = (len(vLA)>1) or (len(vLB)>1)
    func_name = _name if _into is not None else f"VRR_{MSA}_{MSB}" + ("_SAMECENTER" if same_center else "")
    func_proto_h, func_proto_T, func_proto_f, func_proto_d = prototypes(func_name, False, need_coeff_ratios, same_center)
    if _into is not None:
        func_proto_T = "static " + func_proto_T
    else:
        Path(dname).mkdir(parents=True, exist_ok=True)
        write_header(dname, func_name, func_proto_h)

    # Implementation file
    helper_name = f"{func_name}_prim"
    nout = len(cse_exprs)
    with (open(f"{dname}/{func_name}.C", 'w') if _into is None else nullcontext(_into)) as f:
        if _into is None:
            f.write(f'#include "{func_name}.h"\n\n')
        if tile_bytes:
            write_tile_struct(f, f"{func_name}_tile", nout, tile_bytes, vrr=True)
        ratio_idx = vrr_ratio_indices(vLA, vLB) if need_coeff_ratios else [None]*nout
        write_prim_kernel(f, helper_name, "integral", nout, cse_repls, cse_exprs, ratio_idx,
                          same_center, need_coeff_ratios, nLA*nLB-1, Nmax, store_order)
        if tile_bytes:
            # the tiled path lives in its own (not inlined) function: its scratch arrays make a large,
            # 64-byte aligned stack frame (probed page by page with -fstack-clash-protection), which
            # the untiled path for few primitives should not pay for (~15 ns per call measured)
            _, pargs = prim_kernel_args(same_center, need_coeff_ratios)
            f.write(NOINLINE_MACRO + "\n")
            f.write("template <typename T>\n")
            f.write(f"SNK_NOINLINE static {prototypes(func_name + '_tiled', False, need_coeff_ratios, same_center)[1]}\n{{\n")
            def copy_out(g0, n):
                def w(f, ind):
                    f.write(f"{ind}for (int i = 0; i < {nout}; ++i) {{  // write the tile out\n")
                    f.write(f"{ind}    T* __restrict dst = &integrals[i*gb_size + {g0}];\n")
                    f.write(f"{ind}    const T* __restrict src = &tile[i*TB];\n")
                    f.write(f"{ind}    #pragma omp simd\n")
                    f.write(f"{ind}    for (int g = 0; g < {n}; ++g) dst[g] = src[g];\n")
                    f.write(f"{ind}}}\n")
                return w
            write_tiled_prims(f, helper_name, f"{func_name}_tile", nout, Nmax, nLA*nLB-1, same_center, need_coeff_ratios,
                              copy_out("g0", "TB"), copy_out("0", "gb_size"))
            f.write(f"}} // {func_name}_tiled\n\n")
        f.write("template <typename T>\n")
        f.write(f"{func_proto_T} \n{{\n")
        f.write("    if (nprim < 1) return;\n")
        if tile_bytes:
            # tiles only pay off with enough primitives to accumulate and an output buffer that does
            # not fit into the tile budget anyway (measured on Zen 5)
            f.write(f"    if (nprim >= SNK_TILE_MIN_NPRIM && (long)gb_size*{nout}*(long)sizeof(T) > SNK_TILE_MIN_BYTES) {{\n")
            f.write(f"        {func_name}_tiled<T>(integrals, {', '.join(pargs)}, nprim, gb_size);\n")
            f.write("        return;\n")
            f.write("    }\n")
        write_prim_loop(f, helper_name, "integrals", same_center, need_coeff_ratios)
        f.write(f"}} // {func_name}\n\n")
        if _into is None:
            f.write(f"template {func_proto_f};\n\n")
            f.write(f"template {func_proto_d};\n\n")

    if verbose and _into is None:
        print("Finished!")

#####################################
#                                   #
#   HRR Automatic Code Generation   #
#                                   #
#####################################

def generate_hrr(MSA, MSB, same_center, dname="SNK_CODEGEN", verbose=False, method='auto', store_order='auto',
                 hrr_method='auto', tile_bytes=16384, greedy_min_live=32, path_search='auto', hrr_store_order=None):
    """
    path_search: also consider the searched recursion paths (pathsearch.py; different-center kernels):
    'auto' the stored plan, True also search a missing plan, False the round 3 paths.
    hrr_store_order: statement order of the HRR step ('auto', 'end', 'asap', 'greedy'); None: 'end'
    (the original order), or store_order's rule with path_search.
    """
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    nci = num_cartesian_integrals(vLA, vLB)
    hrr_blist = get_hrr_blist(vLA, vLB, same_center)

    nLA, nLB = len(vLA), len(vLB)
    LAmax, LBmax = max(vLA), max(vLB)
    if (LAmax==0) or (LBmax==0):
        if verbose:
            print(f"Skipping this {MSA}-{MSB} (multi)shellpair, no HRRs to do!")
        return
    if same_center and (method == 'shg' or (method == 'auto' and tile_bytes)):
        return generate_shg("HRR", MSA, MSB, dname, verbose, store_order, tile_bytes, greedy_min_live)

    Nmax = LAmax + LBmax

    if verbose:
        sc_str = "same center," if same_center else ""
        print(f"Automatic integral code generation, {MSA}-{MSB} (multi)shellpair,{sc_str} {nci} cartesian integrals.")

    cse_bi_repls, cse_bi_exprs, base_ratio_idx, cse_repls, cse_exprs = hrr_kernel_exprs(
        vLA, vLB, same_center, method, hrr_method, path_search, None if tile_bytes else len(hrr_blist), verbose)
    # the HRR step keeps the original statement order unless hrr_store_order is given; with
    # path_search, its DAG (many temporaries) is ordered like the other bodies (store_order)
    if hrr_store_order is None:
        hrr_store_order = store_order if path_search else 'end'
    step_order = resolve_store_order(hrr_store_order, cse_repls, cse_exprs, greedy_min_live)
    store_order = resolve_store_order(store_order, cse_bi_repls, cse_bi_exprs, greedy_min_live)
    hrr_hoisted, hrr_stmts = schedule(cse_repls, cse_exprs, step_order)

    need_coeff_ratios = (len(vLA)>1) or (len(vLB)>1)
    if verbose:
        print("Writing generated code...")

    func_name = f"HRR_{MSA}_{MSB}" + ("_SAMECENTER" if same_center else "")
    func_proto_h, func_proto_T, func_proto_f, func_proto_d = prototypes(func_name, True, need_coeff_ratios, same_center)
    Path(dname).mkdir(parents=True, exist_ok=True)
    write_header(dname, func_name, func_proto_h)

    # Implementation file
    helper_name = f"{func_name}_prim"
    hrr_name = f"{func_name}_hrr"
    nbase, nout = len(cse_bi_exprs), len(cse_exprs)
    ab = "" if same_center else "ABx, ABy, ABz, "
    with open(f"{dname}/{func_name}.C", 'w') as f:
        f.write(f'#include "{func_name}.h"\n\n')
        if tile_bytes:
            write_tile_struct(f, f"{func_name}_tile", nbase, tile_bytes)

        # base integrals (per primitive) and the final HRR step (once per contracted shell pair)
        write_prim_kernel(f, helper_name, "base_integral", nbase, cse_bi_repls, cse_bi_exprs,
                          base_ratio_idx,
                          same_center, need_coeff_ratios, nLA*nLB-1, Nmax, store_order)
        write_finish_step(f, hrr_name, nbase, nout, hrr_hoisted, hrr_stmts,
                          params=[] if same_center else ["T ABx", "T ABy", "T ABz"])

        f.write("template <typename T>\n")
        f.write(f"{func_proto_T} \n{{\n")
        f.write("    if (nprim < 1) return;\n")
        if tile_bytes:
            f.write("    (void)base_integrals;  // the base integrals live in the on-stack tile\n")
            write_tiled_prims(f, helper_name, f"{func_name}_tile", nbase, Nmax, nLA*nLB-1, same_center, need_coeff_ratios,
                              lambda f, ind: f.write(f"{ind}{hrr_name}<T, TB, TB>(integrals, tile, {ab}g0, TB, gb_size);\n"),
                              lambda f, ind: f.write(f"{ind}{hrr_name}<T, TB, 0>(integrals, tile, {ab}0, gb_size, gb_size);\n"))
        else:
            write_prim_loop(f, helper_name, "base_integrals", same_center, need_coeff_ratios)
            f.write(f"    {hrr_name}<T, 0, 0>(integrals, base_integrals, {ab}0, gb_size, gb_size);\n")
        f.write(f"}} // {func_name}\n\n")
        f.write(f"template {func_proto_f};\n\n")
        f.write(f"template {func_proto_d};\n\n")

    if verbose:
        print("Finished!")

#####################################
#                                   #
#   Pure (solid harmonic) kernels   #
#                                   #
#####################################

#   generate_pure: one kernel PURE_<A>_<B>[_SAMECENTER] per (multi)shell pair with the VRR kernels'
#   arguments, returning the integrals over real solid harmonics (Racah normalization, m = -l..l, p
#   shells as x, y, z; see pure.py) instead of Cartesian functions, for any nprim:
#       nprim == 1 : one fused grid loop straight into the integrals (_one)
#       nprim >= 2 : per tile of TB grid points (as the HRR kernels' tiles), the coords of the tile
#                    (G' - P'_0 in the pair frame, frames 'z' / 'zy'), every primitive's accumulated
#                    values in the tile (_prim), then the finish (_fin): HRR / transverse expansion,
#                    projection and back-rotation once per grid point
#   method  ('auto', 'hgp', 'sep', 'path'; different centers): per-primitive structure (pure.py);
#   frame   ('auto', 'ops', 'orig', 'z', 'zy'): the pair frame. The fused body is the candidate with the
#           fewest operations, the tiled bodies the one with the smallest worst ratio to the best over
#           nprim = 2, 4, 10, 30 (as round 4's HRR kernels); 'auto' takes the tiled bodies from frame
#           'zy' (measured on Zen 5, pure.AUTO_FRAMES), 'ops' lets the operation count choose every
#           frame. Same center: the Gaunt form of round 3's 'shg', or its Cartesian finish + projection.
#   tile_bytes is required (the accumulators live in the tile), as for method 'shg'.

PURE_PER_PRIM = ('tpi', 'htpi')

def _pure_inputs(repls, exprs):
    """input symbol names of a body (free symbols that are not assigned in it)"""
    assigned = {s for s, _ in repls}
    names = set()
    for e in [e for _, e in repls] + list(exprs):
        names |= {s.name for s in e.free_symbols if s not in assigned}
    return names

def _pure_decls(names, pure_mod, Nmax, nratios, coords_idx, consts, prim="prim"):
    """C++ declarations of the input symbols of a body (pointers already offset to the grid tile)"""
    import re as _re
    scal = pure_mod.PRIM_SCALARS
    lines, done = [], set()
    def need_scalar(n):
        if n in done:
            return
        done.add(n)
        for d in scal[n][1]:
            if d in scal:
                need_scalar(d)
        lines.append(f"const T {n} = {scal[n][0].replace('[prim]', f'[{prim}]')};")
    frame_members = set()
    for n in sorted(names):
        if n in scal:
            frame_members |= {d for d in scal[n][1] if d not in scal}
            for d in scal[n][1]:
                if d in scal:
                    frame_members |= {x for x in scal[d][1] if x not in scal}
    tp = sorted(int(m.group(1)) for n in names for m in [_re.fullmatch(r"tpi_(\d+)", n)] if m)
    if 'tpi' in names or tp:
        lines.append(f"const T tpi = T(0.5) / v_p[{prim}];")
        lines += [f"const T tpi_{c} = T({c}) * tpi;" for c in tp]
    if 'htpi' in names:
        lines.append(f"const T htpi = T(0.25) / v_p[{prim}];")
    for n in sorted(names, key=lambda n: (n.endswith('[g]'), n)):
        g = n[:-3] if n.endswith('[g]') else None
        if n in scal:
            need_scalar(n)
        elif n == 'tpi' or n == 'htpi' or _re.fullmatch(r"tpi_\d+", n):
            continue
        elif _re.fullmatch(r"ratio_\d+", n):
            lines.append(f"const T {n} = v_ratios[{prim}*{nratios} + {n[6:]}];")
        elif _re.fullmatch(r"kc\d+", n):
            lines.append(f"const T {n} = T({pure_mod._f(consts.values[n])});")
        elif g is not None and g.startswith("scaled_boys_"):
            lines.append(f"const T* __restrict {g} = &sb[{g[12:]}*ldi];")
        elif g is not None and g in ("PGx", "PGy", "PGz"):
            lines.append(f"const T* __restrict {g} = pg{g[2]};")
        elif g is not None and g in ("fx", "fy", "fz"):
            lines.append(f"const T* __restrict {g} = &coords[{coords_idx['xyz'.index(g[1])]}*TB];")
        elif g is not None and g.startswith("base_integral_"):
            lines.append(f"const T* __restrict {g} = &base[{g[14:]}*TB];")
        elif g is None:
            frame_members.add(n)
            lines.append(f"const T {n} = fr.{n};")
        else:
            raise ValueError(f"codegen.generate_pure: unexpected input {n}")
    return lines, frame_members

def _write_pure_body(f, head, params, decls, repls, exprs, store, store_order, greedy_min_live, nexpr, tb=True):
    """one grid-loop function: head (template line + name), params, declarations, the statements"""
    order = resolve_store_order(store_order, repls, exprs, greedy_min_live)
    hoisted, stmts = schedule(repls, exprs, order)
    f.write(head + "(\n" + ",\n".join(f"        {p}" for p in params) + ")\n{\n")
    pnames = [p.split()[-1] for p in params]
    f.write("    " + " ".join(f"(void){n};" for n in pnames) + "\n")
    if tb:
        f.write(f"    const int TB = {tb}<T>::value; (void)TB;\n" if isinstance(tb, str) else "")
    for line in decls:
        f.write(f"    {line}\n")
    for s, e in hoisted:
        f.write(f"    const T {s} = {ccode_nopow(e)};\n")
    ops = count_ops(repls, exprs)[0]
    f.write(f"    // {ops} operations per grid point, statement order '{order}'\n")
    f.write(f"    const int n = {nexpr};\n")
    f.write("    #pragma omp simd\n")
    f.write("    for (int g = 0; g < n; ++g) {\n")
    for st in stmts:
        if st[0] == 't':
            f.write(f"        const T {st[1]} = {ccode_nopow(st[2])};\n")
        else:
            f.write(f"        {store(st[1], ccode_nopow(st[2]))}\n")
    f.write("    } // for g\n}\n\n")
    return ops

def pure_kernel_exprs(vLA, vLB, same_center, method='auto', frame='auto', path_search='auto', verbose=False):
    """
    The bodies of a PURE kernel after dag_cse: dict with 'fused', 'prim', 'fin', 'coords' as (repls,
    exprs) (coords None for frame 'orig' / same center), the consts tables ('fused_consts',
    'fin_consts'), the selection ('kernel': pure.PureKernel)
    """
    import pure as P
    k = P.select(vLA, vLB, same_center, method, frame, path_search, verbose)
    out = {'kernel': k}
    out['fused'] = dag_cse(k.fused[0].assignments, k.fused[0].outputs)
    out['fused_consts'] = k.fused[1]
    out['prim'] = dag_cse(k.prim.assignments, k.prim.outputs)
    out['fin'] = dag_cse(k.fin[0].assignments, k.fin[0].outputs)
    out['fin_consts'] = k.fin[1]
    out['coords'] = None if k.coords is None else (list(k.coords.assignments), list(k.coords.outputs))
    return out

def generate_pure(MSA, MSB, same_center, dname="SNK_CODEGEN", verbose=False, method='auto', frame='auto',
                  store_order='auto', tile_bytes=16384, greedy_min_live=32, path_search='auto'):
    """
    PURE_<MSA>_<MSB>[_SAMECENTER]: the integrals over real solid harmonics (pure.py), with the VRR
    kernels' arguments. See the comment above.
    """
    import pure as P
    if not tile_bytes:
        raise ValueError("codegen: pure kernels need tile_bytes (the accumulators live in the tile).")
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    nLA, nLB = len(vLA), len(vLB)
    Nmax = max(vLA) + max(vLB)
    npure = sum((2*a + 1)*(2*b + 1) for a in vLA for b in vLB)
    need_coeff_ratios = nLA > 1 or nLB > 1
    nratios = nLA*nLB - 1
    if verbose:
        print(f"Pure integral code generation, {MSA}-{MSB} (multi)shellpair{', same center' if same_center else ''}, "
              f"{npure} pure integrals.")
    ex = pure_kernel_exprs(vLA, vLB, same_center, method, frame, path_search, verbose)
    k = ex['kernel']
    func_name = f"PURE_{MSA}_{MSB}" + ("_SAMECENTER" if same_center else "")
    func_proto_h, func_proto_T, func_proto_f, func_proto_d = prototypes(func_name, False, need_coeff_ratios, same_center, True)
    Path(dname).mkdir(parents=True, exist_ok=True)
    write_header(dname, func_name, func_proto_h)

    has_frame = not same_center
    coords = ex['coords']
    coords_idx = {i: j for j, i in enumerate(P.coords_used(k.tiled_choice[0], k.tiled_choice[1]))} if coords else {}
    ncoords = len(coords[1]) if coords else 0
    nacc = len(ex['prim'][1])
    tile, fr_t = f"{func_name}_tile", f"{func_name}_frame<T>"
    fr_p = [f"const {fr_t}& fr"] if has_frame else []
    in_p = ["const T* sb", "const T* pgx", "const T* pgy", "const T* pgz", "int ldi", "const T* v_p"]
    if not same_center:
        in_p += ["const T* v_PAx", "const T* v_PAy", "const T* v_PAz"]
    if need_coeff_ratios:
        in_p += ["const T* v_ratios"]
    ls = sorted(set(vLA) | set(vLB))
    members = set()
    bodies = {}
    # declarations first (they define the frame struct members)
    for name, (repls, exprs), consts, prim in (('prim', ex['prim'], None, "prim"), ('fin', ex['fin'], ex['fin_consts'], "0"),
                                               ('fused', ex['fused'], ex['fused_consts'], "0")):
        decls, mem = _pure_decls(_pure_inputs(repls, exprs), P, Nmax, nratios, coords_idx, consts, prim)
        bodies[name] = decls
        members |= mem
    if coords:
        decls, mem = _pure_decls(_pure_inputs(*coords), P, Nmax, nratios, coords_idx, None, "0")
        bodies['coords'] = decls
        members |= mem

    with open(f"{dname}/{func_name}.C", 'w') as f:
        f.write(f'#include "{func_name}.h"\n\n')
        f.write("#ifndef SNK_SQRT   // per-call setup only; no headers, so that the file can be included in a namespace\n"
                "#if defined(__GNUC__) || defined(__clang__)\n#define SNK_SQRT(x) __builtin_sqrt(x)\n#else\n"
                "#include <cmath>\n#define SNK_SQRT(x) std::sqrt(x)\n#endif\n#endif\n\n")
        f.write("// integrals over real solid harmonics (Racah normalization, m = -l..l, p shells x, y, z), see pure.py\n")
        if has_frame:
            f.write(f"// one primitive: frame '{k.fused_choice[0]}', method '{k.fused_choice[1]}'; "
                    f"tiled: frame '{k.tiled_choice[0]}', method '{k.tiled_choice[1]}'\n")
        f.write("\n")
        write_tile_struct(f, tile, nacc + ncoords, tile_bytes)
        f.write(NOINLINE_MACRO + "\n")
        if has_frame:
            f.write(f"template <typename T> struct {func_name}_frame {{   // per-call scalars of the pair frame and the back-rotation\n")
            for m in sorted(members):
                f.write(f"    T {m};\n")
            if not members:
                f.write("    T unused;\n")
            f.write("};\n\n")
            f.write("template <typename T>\n")
            f.write(f"static inline void {func_name}_setup({fr_t}& fr, T ABx, T ABy, T ABz)\n{{\n")
            for line in P.setup_lines(members, ls):
                f.write(f"    {line}\n")
            if not members:
                f.write("    fr.unused = T(0);\n")
            f.write("}\n\n")
        # coords of a tile
        if coords:
            f.write("// G' - P' of primitive 0 in the pair frame (the components perpendicular to AB are the same for\n")
            f.write("// every primitive; the parallel one is shifted per primitive)\n")
            _write_pure_body(f, f"template <typename T>\nstatic inline void {func_name}_coords",
                             ["T* coords"] + fr_p + ["const T* pgx", "const T* pgy", "const T* pgz"], bodies['coords'],
                             coords[0], coords[1], lambda i, e: f"coords[{i}*TB + g] = {e};", 'end', greedy_min_live, "TB", tile)
        # per primitive
        repls, exprs = ex['prim']
        decls = [f"T* __restrict acc_{i} = &out[{i}*TB];" for i in range(nacc)] + bodies['prim']
        _write_pure_body(f, f"template <typename T, bool ACCUMULATE>\nstatic inline void {func_name}_prim",
                         ["T* out", "const T* coords"] + fr_p + in_p + ["int prim"], decls, repls, exprs,
                         lambda i, e: f"{{ const T r = {e}; if (ACCUMULATE) acc_{i}[g] += r; else acc_{i}[g] = r; }}",
                         store_order, greedy_min_live, "TB", tile)
        # finish
        repls, exprs = ex['fin']
        decls = bodies['fin'] + [f"T* __restrict integral_{i} = &integrals[{i}*gb_size + g0];" for i in range(npure)]
        _write_pure_body(f, f"template <typename T, int NB>\nstatic inline void {func_name}_fin",
                         ["T* integrals", "const T* base", "const T* coords"] + fr_p + ["const T* pgx", "const T* pgy", "const T* pgz",
                          "int g0", "int nb", "int gb_size"], decls, repls, exprs,
                         lambda i, e: f"integral_{i}[g] = {e};", store_order, greedy_min_live, "NB > 0 ? NB : nb", tile)
        # one primitive
        repls, exprs = ex['fused']
        decls = bodies['fused'] + [f"T* __restrict integral_{i} = &integrals[{i}*gb_size + g0];" for i in range(npure)]
        _write_pure_body(f, f"template <typename T, int NB>\nstatic inline void {func_name}_one",
                         ["T* integrals"] + fr_p + in_p + ["int g0", "int nb", "int gb_size"], decls, repls, exprs,
                         lambda i, e: f"integral_{i}[g] = {e};", store_order, greedy_min_live, "NB > 0 ? NB : nb", tile)
        # tiled driver
        pa = ["v_p"] + (["v_PAx", "v_PAy", "v_PAz"] if not same_center else []) + (["v_ratios"] if need_coeff_ratios else [])
        fr_a = ["fr"] if has_frame else []
        f.write("template <typename T>\n")
        f.write(f"SNK_NOINLINE static void {func_name}_tiled(T* integrals, " + ", ".join(fr_p + [p for p in
                prim_kernel_args(same_center, need_coeff_ratios)[0] if not p.startswith("T AB")]) + ", int nprim, int gb_size)\n{\n")
        f.write(f"    const int TB = {tile}<T>::value;\n")
        f.write(f"    alignas(64) T tile[{nacc + ncoords}*TB];\n")
        f.write(f"    T* coords = tile + {nacc}*TB; (void)coords;\n")
        f.write("    if (gb_size >= TB) {\n")
        f.write("        for (int t0 = 0; t0 < gb_size; t0 += TB) {\n")
        f.write("            const int g0 = t0 + TB <= gb_size ? t0 : gb_size - TB;   // the last tile overlaps\n")
        if coords:
            f.write(f"            {func_name}_coords<T>(coords, " + ", ".join(fr_a + ["v_PGx + g0", "v_PGy + g0", "v_PGz + g0"]) + ");\n")
        args = lambda p: ", ".join(["tile", "coords"] + fr_a + [f"&v_scaled_boys[{p}*{Nmax + 1}*gb_size + g0]",
                                   f"&v_PGx[{p}*gb_size + g0]", f"&v_PGy[{p}*gb_size + g0]", f"&v_PGz[{p}*gb_size + g0]", "gb_size"] + pa + [p])
        f.write(f"            {func_name}_prim<T, false>({args('0')});\n")
        f.write("            for (int prim = 1; prim < nprim; ++prim)\n")
        f.write(f"                {func_name}_prim<T, true>({args('prim')});\n")
        f.write(f"            {func_name}_fin<T, TB>(integrals, tile, " + ", ".join(["coords"] + fr_a + ["v_PGx + g0", "v_PGy + g0", "v_PGz + g0"]) +
                ", g0, TB, gb_size);\n")
        f.write("        }\n")
        f.write("    } else {\n")
        f.write("        // small batch: each primitive's grid inputs (boys 0..Nmax, PGx, PGy, PGz) padded to one tile\n")
        f.write(f"        alignas(64) T pin[{Nmax + 4}*TB];\n")
        f.write("        for (int prim = 0; prim < nprim; ++prim) {\n")
        f.write("            for (int g = 0; g < TB; ++g) {\n")
        f.write("                const bool in = g < gb_size;\n")
        f.write(f"                for (int k = 0; k <= {Nmax}; ++k) pin[k*TB + g] = in ? v_scaled_boys[(prim*{Nmax + 1} + k)*gb_size + g] : T(0);\n")
        f.write(f"                pin[{Nmax + 1}*TB + g] = in ? v_PGx[prim*gb_size + g] : T(0);\n")
        f.write(f"                pin[{Nmax + 2}*TB + g] = in ? v_PGy[prim*gb_size + g] : T(0);\n")
        f.write(f"                pin[{Nmax + 3}*TB + g] = in ? v_PGz[prim*gb_size + g] : T(0);\n")
        f.write("            }\n")
        if coords:
            f.write(f"            if (prim == 0) {func_name}_coords<T>(coords, " + ", ".join(fr_a + [f"pin + {Nmax + 1}*TB", f"pin + {Nmax + 2}*TB",
                    f"pin + {Nmax + 3}*TB"]) + ");\n")
        pargs = ", ".join(["tile", "coords"] + fr_a + ["pin", f"pin + {Nmax + 1}*TB", f"pin + {Nmax + 2}*TB", f"pin + {Nmax + 3}*TB", "TB"] + pa + ["prim"])
        f.write(f"            if (prim == 0) {func_name}_prim<T, false>({pargs});\n")
        f.write(f"            else           {func_name}_prim<T, true>({pargs});\n")
        f.write("        }\n")
        f.write(f"        {func_name}_fin<T, 0>(integrals, tile, " + ", ".join(["coords"] + fr_a + ["v_PGx", "v_PGy", "v_PGz"]) +
                ", 0, gb_size, gb_size);\n")
        f.write("    }\n")
        f.write(f"}} // {func_name}_tiled\n\n")
        # public function
        f.write("template <typename T>\n")
        f.write(f"{func_proto_T} \n{{\n")
        f.write("    if (nprim < 1) return;\n")
        if has_frame:
            f.write(f"    {fr_t} fr;\n")
            f.write(f"    {func_name}_setup<T>(fr, ABx, ABy, ABz);\n")
        f.write("    if (nprim == 1) {   // one primitive: straight into the integrals\n")
        f.write(f"        const int TB = {tile}<T>::value;\n")
        oargs = lambda g0: ", ".join(["integrals"] + fr_a + [f"v_scaled_boys + {g0}", f"v_PGx + {g0}", f"v_PGy + {g0}", f"v_PGz + {g0}",
                                     "gb_size"] + pa)
        f.write("        if (gb_size >= TB) {\n")
        f.write("            for (int t0 = 0; t0 < gb_size; t0 += TB) {\n")
        f.write("                const int g0 = t0 + TB <= gb_size ? t0 : gb_size - TB;\n")
        f.write(f"                {func_name}_one<T, TB>({oargs('g0')}, g0, TB, gb_size);\n")
        f.write("            }\n")
        f.write("        } else {\n")
        f.write(f"            {func_name}_one<T, 0>({oargs('0')}, 0, gb_size, gb_size);\n")
        f.write("        }\n")
        f.write("        return;\n")
        f.write("    }\n")
        targs = ", ".join(["integrals"] + fr_a + [p.split()[-1] for p in prim_kernel_args(same_center, need_coeff_ratios)[0]
                                                  if not p.startswith("T AB")] + ["nprim", "gb_size"])
        f.write(f"    {func_name}_tiled<T>({targs});\n")
        f.write(f"}} // {func_name}\n\n")
        f.write(f"template {func_proto_f};\n\n")
        f.write(f"template {func_proto_d};\n\n")
    if verbose:
        c = k.counts if hasattr(k, 'counts') else None
        print(f"  {func_name}: written" + (f" ({c})" if c else ""))
        print("Finished!")
