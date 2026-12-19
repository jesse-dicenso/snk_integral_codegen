#
#   For generating integral kernel C++ code
#

from multishells import MULTISHELLS, num_cartesian_integrals
from recurrences import (do_VRR_targets, get_hrr_blist, do_HRR_multishell, build_VRR_dag, build_HGP_dag,
                         build_HRR_dag, vrr_targets_multishell, live_only)
from codestrings import get_codestrings
import frame

from contextlib import contextmanager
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

#   Kernel types (one algorithm each, for every nprim: the host chooses the kernel per case):
#       VRR_A_B, VRR_A_B_SAMECENTER   generate_vrr: per primitive the integrals, summed into the outputs
#       HRR_A_B, HRR_A_B_SAMECENTER   generate_hrr: per primitive the base integrals [e|0], summed in a tile, then the
#                                     HRR once per grid point (same center: a relabeling); LA, LB > 0
#       FR_A_B                        generate_fr, different centers: the frame rotation (frame.py), per primitive a
#                                     1-D recurrence along AB, summed in a tile, then the rest once per grid point
#                                     (any LA, LB)
#
#   method (the per-primitive integrals of the VRR / HRR kernels):
#       'cse'  : fully unroll every target integral, then sympy.cse (original approach)
#       'dag'  : one temporary per recurrence intermediate (build_VRR_dag), then sympy.cse on top.
#       'hgp'  : OS on one center + HRR inside the grid loop (build_HGP_dag); VRR kernels with
#                different centers only (for HRR kernel base integrals it is the same as 'dag').
#       'auto' : every applicable candidate is built and the one with the fewest floating point
#                operations per grid point (count_ops) is kept.
#
#   hrr_method (HRR kernels: the final HRR step, once per grid point after the primitive loop):
#       'cse' (fully unrolled HRR + sympy.cse), 'dag' (one temporary per HRR intermediate), or 'auto'
#       (the one with fewer operations).
#
#   store_order (statement order in the grid loops):
#       'end'   : all temporaries first, then all integral stores (original)
#       'greedy': register-pressure-aware list schedule of temporaries and stores (greedy_order):
#                 roughly halves the peak number of live grid values compared with 'end'.
#       'auto'  : 'greedy' only for bodies where 'end' keeps more than greedy_min_live grid values live
#                 at once (peak_live), 'end' otherwise. Below that the values fit in the vector
#                 registers anyway and the greedy order only costs instruction-level parallelism.
#
#   greedy_min_live (default 32, the vector register count of AVX-512, NEON and SVE): the threshold of
#       store_order='auto'.

METHODS = ('auto', 'cse', 'dag', 'hgp')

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
    """candidates: list of (name, thunk returning (repls, exprs)). Returns the (repls, exprs) with the fewest operations."""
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
    return best[2], best[3]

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
    return live_only(repls, out_exprs)      # CSE can make DAG nodes redundant, e.g. same-center

def vrr_cse_exprs(targets, same_center, method, verbose=False, hrr_base=False):
    """per-primitive (repls, exprs) with the given method; 'auto' keeps the cheapest candidate"""
    builders = {
        'cse': lambda: cse(do_VRR_targets(targets, same_center, verbose), optimizations='basic'),
        'dag': lambda: dag_cse(*build_VRR_dag(targets, same_center, verbose)),
        'hgp': lambda: dag_cse(*build_HGP_dag(targets, verbose)),
    }
    cands = resolve_method(method, same_center, hrr_base)
    if verbose:
        print(f"Building per-primitive expressions (candidates {cands})...")
    return cheapest([(m, builders[m]) for m in cands], verbose, "per-primitive")

def vrr_kernel_exprs(vLA, vLB, same_center, method='auto', verbose=False):
    """the per-primitive (repls, exprs) of a VRR kernel, in output order"""
    return vrr_cse_exprs(vrr_targets_multishell(vLA, vLB), same_center, method, verbose)

def hrr_kernel_exprs(vLA, vLB, same_center, method='auto', hrr_method='auto', verbose=False):
    """
    (base repls, base exprs, base ratio indices, step repls, step exprs) of an HRR kernel: the
    contracted base integrals, built per primitive, and the HRR step after the contraction
    """
    hrr_blist = get_hrr_blist(vLA, vLB, same_center)
    br, be = vrr_cse_exprs([k[:6] for k in hrr_blist], same_center, method, verbose, hrr_base=True)
    sr, se = hrr_step_exprs(vLA, vLB, same_center, hrr_blist, hrr_method, verbose)
    return br, be, hrr_base_ratio_indices(vLA, vLB, same_center), sr, se

def fr_exprs(vLA, vLB):
    """
    (prim repls, prim exprs, ratio indices, finish repls, finish exprs) of an FR kernel (frame.py): the values
    accumulated per primitive and the finish after the contraction
    """
    prim, ratio_idx, fin = frame.fr_bodies(vLA, vLB)
    return dag_cse(*prim) + (ratio_idx,) + dag_cse(*fin)

def hrr_step_exprs(vLA, vLB, same_center, hrr_blist, hrr_method, verbose=False):
    """the final HRR step's (repls, exprs); 'auto' keeps the cheaper of unrolled+CSE and the DAG"""
    if hrr_method not in ('auto', 'cse', 'dag'):
        raise ValueError(f"codegen: unknown hrr_method '{hrr_method}' (expected 'auto', 'cse' or 'dag').")
    builders = {
        'cse': lambda: cse(do_HRR_multishell(vLA, vLB, same_center, hrr_blist, verbose), optimizations='basic'),
        'dag': lambda: dag_cse(*build_HRR_dag(vLA, vLB, same_center, hrr_blist, verbose)),
    }
    cands = ['cse', 'dag'] if hrr_method == 'auto' else [hrr_method]
    return cheapest([(m, builders[m]) for m in cands], verbose, "HRR step")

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

def schedule(repls, exprs, store_order='auto', greedy_min_live=32):
    """
    The body (hoisted, stmts) of a grid loop: per-primitive scalars (no grid dependence; hoisted out of the grid
    loop) and the ordered statements, ('t', Symbol, expr) temporaries and ('o', index, expr) stores. 'auto' (as
    measured fastest on Zen 5): the greedy order only where the original order keeps more than greedy_min_live
    grid values live at once.
    """
    if store_order not in ('auto', 'end', 'greedy'):
        raise ValueError(f"codegen: unknown store_order '{store_order}' (expected 'auto', 'end' or 'greedy').")
    grid_syms = set()
    hoisted, stmts = [], []
    for s, e in repls:
        if _grid_dependent(e, grid_syms):
            grid_syms.add(s)
            stmts.append(('t', s, e))
        else:
            hoisted.append((s, e))
    stmts += [('o', i, e) for i, e in enumerate(exprs)]
    if store_order == 'greedy' or (store_order == 'auto' and peak_live(stmts) > greedy_min_live):
        stmts = greedy_order(stmts)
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

def used_names(hoisted, stmts):
    """names of the symbols a body (schedule) uses"""
    return {s.name for e in [e for _, e in hoisted] + [st[2] for st in stmts] for s in e.free_symbols}

#####################################
#                                   #
#   Contraction coefficient ratios  #
#                                   #
#####################################

def _ratio_index(iLA, iLB, nLA, nLB):
    return None if (iLA == nLA - 1) and (iLB == nLB - 1) else iLA*nLB + iLB

def vrr_ratio_indices(vLA, vLB):
    """ratio index (or None for the last block) for every integral, in output order"""
    idx = []
    for iLA, LA in enumerate(vLA):
        for _ in range((LA+1)*(LA+2)//2):
            for iLB, LB in enumerate(vLB):
                idx += [_ratio_index(iLA, iLB, len(vLA), len(vLB))] * ((LB+1)*(LB+2)//2)
    return idx

def hrr_base_ratio_indices(vLA, vLB, same_center):
    """ratio index (or None for the last block) for every HRR base integral, in output order"""
    idx = []
    for iLA, LA in enumerate(vLA):
        for iLB, LB in enumerate(vLB):
            Ls = [LA+LB] if same_center else range(max(LA,LB), LA+LB+1)
            idx += [_ratio_index(iLA, iLB, len(vLA), len(vLB))] * sum((L+1)*(L+2)//2 for L in Ls)
    return idx

#####################################
#                                   #
#   C++ writing helpers             #
#                                   #
#####################################

#   Every grid loop is preceded by SNK_SIMD: its iterations are independent (every output row is its own, the
#   inputs are only read). GCC cannot prove that for hundreds of output rows (it would need a runtime alias check per
#   pair) and does not vectorize them without OpenMP flags; 'GCC ivdep' tells it, at -O3 without further flags (it
#   cannot be combined with 'omp simd'). Other compilers get 'omp simd' (honored with e.g. -fopenmp-simd).
SIMD_MACRO = ("// SNK_SIMD before every grid loop: its iterations are independent (GCC vectorizes it at -O3 without OpenMP\n"
              "// flags; other compilers: 'omp simd', e.g. with -fopenmp-simd)\n"
              "#ifndef SNK_SIMD\n#if defined(__GNUC__) && !defined(__clang__)\n#define SNK_SIMD _Pragma(\"GCC ivdep\")\n"
              "#else\n#define SNK_SIMD _Pragma(\"omp simd\")\n#endif\n#endif\n\n")

NOINLINE_MACRO = ("#ifndef SNK_NOINLINE\n#if defined(__GNUC__)\n#define SNK_NOINLINE __attribute__((noinline))\n"
                  "#else\n#define SNK_NOINLINE\n#endif\n#endif\n")

def prototypes(func_name, hrr, need_coeff_ratios, same_center):
    """(declaration for the header, template definition, float and double instantiations)"""
    args_T, args_f, args_d, header = get_codestrings(hrr, need_coeff_ratios, same_center)
    return (f"void {func_name}(\n{header}", f"void {func_name}(\n{args_T}",
            f"void {func_name}<float>(\n{args_f}", f"void {func_name}<double>(\n{args_d}")

@contextmanager
def kernel_file(dname, func_name, hrr, need_coeff_ratios, same_center):
    """writes <func_name>.h and opens <func_name>.C with its #include; yields (file, the template
    definition's prototype); the float and double instantiations are appended at the end"""
    proto_h, proto_T, proto_f, proto_d = prototypes(func_name, hrr, need_coeff_ratios, same_center)
    Path(dname).mkdir(parents=True, exist_ok=True)
    with open(f"{dname}/{func_name}.h", 'w') as f:
        f.write(f"#ifndef SNK_{func_name}\n#define SNK_{func_name}\n\ntemplate <typename T>\n{proto_h}\n\n#endif // SNK_{func_name}")
    with open(f"{dname}/{func_name}.C", 'w') as f:
        f.write(f'#include "{func_name}.h"\n\n')
        f.write(SIMD_MACRO)
        yield f, proto_T
        f.write(f"template {proto_f};\n\ntemplate {proto_d};\n\n")

def prim_kernel_params(vLA, vLB, same_center, extra=()):
    """parameters of the per-primitive helper after its output; extra: e.g. the frame struct of the FR kernels"""
    params = ["const T* v_scaled_boys", "const T* v_p", "const T* v_PGx", "const T* v_PGy", "const T* v_PGz"]
    if not same_center:
        params += ["const T* v_PAx", "const T* v_PAy", "const T* v_PAz", "T ABx", "T ABy", "T ABz"]
    if len(vLA)*len(vLB) > 1:
        params += ["const T* v_ratios"]
    return params + list(extra)

def call_args(params):
    """the names of C++ parameters, as the argument list of a call"""
    return ", ".join(p.split()[-1] for p in params)

#   GCC does not vectorize a loop with more than 1000 data references (--param loop-max-datarefs-for-datadeps): a
#   grid loop whose memory references would exceed MAX_DATAREFS is written as several loops over the same points, each
#   with the temporaries its stores need (recomputed where shared). The references are counted as GCC sees them:
#   every store (and the load of an accumulated value), and every load of a grid input or a ratio, again after each
#   store (the outputs may alias the inputs as far as GCC knows, so a value loaded before a store is loaded again).
MAX_DATAREFS = 900

def split_loops(stmts, refs_per_store=1, store_loads=lambda st: ()):
    """
    the ordered statements of one grid loop -> [the statements of each loop], in the original order, each loop
    with at most MAX_DATAREFS data references: refs_per_store per store (2 if it also loads the accumulated
    value), store_loads(store): further references of a store (its contraction ratio)
    """
    loads = [{x.name for x in st[2].free_symbols if x.name.endswith("[g]")}
             | (set(store_loads(st)) if st[0] == 'o' else set()) for st in stmts]
    def refs(ks):                   # data references of a loop with the statements ks
        n, avail = 0, set()
        for k in ks:
            n += len(loads[k] - avail)
            avail |= loads[k]
            if stmts[k][0] == 'o':
                n += refs_per_store
                avail = set()
        return n
    if refs(range(len(stmts))) <= MAX_DATAREFS:
        return [stmts]

    bit, need = {}, {}              # per temporary: its bit, the temporaries it needs (bitset, itself included)
    def deps(e):
        m = 0
        for x in e.free_symbols:
            m |= need.get(x, 0)
        return m
    for st in stmts:
        if st[0] == 't':
            bit[st[1]] = 1 << len(bit)
            need[st[1]] = bit[st[1]] | deps(st[2])
    def members(temps, stores):
        return [k for k, st in enumerate(stmts) if (bit[st[1]] & temps if st[0] == 't' else st[1] in stores)]
    loops, temps, stores = [], 0, set()
    for st in stmts:
        if st[0] == 't':
            continue
        if stores and refs(members(temps | deps(st[2]), stores | {st[1]})) > MAX_DATAREFS:
            loops.append(members(temps, stores))
            temps, stores = 0, set()
        temps |= deps(st[2])
        stores = stores | {st[1]}
    loops.append(members(temps, stores))
    return [[stmts[k] for k in ks] for ks in loops]

def write_grid_loops(f, stmts, store, *refs):
    """the grid loops of a body; store(st) -> C++ statement of a store; refs: see split_loops"""
    loops = split_loops(stmts, *refs)
    f.write("\n    const int n = NB > 0 ? NB : nb;   // full tiles: compile-time trip count\n")
    for k, part in enumerate(loops):
        if len(loops) > 1:
            f.write(f"    // part {k + 1} of {len(loops)} (at most {MAX_DATAREFS} data references per loop)\n")
        f.write("    SNK_SIMD\n")
        f.write("    for (int g = 0; g < n; ++g) {\n")
        for st in part:
            f.write(f"        const T {st[1]} = {ccode_nopow(st[2])};\n" if st[0] == 't' else f"        {store(st)}\n")
        f.write("    } // for g\n")

#   Grid tiling (tile_bytes, default 16384): the grid batch is processed in tiles of TB points; all
#   primitives of a tile are accumulated into a contiguous scratch tile on the stack (nout x TB, 64-byte
#   aligned, at most SNK_TILE_BYTES) that stays in L1. VRR kernels: the last primitive adds the tile to its
#   contribution and writes the integrals; HRR kernels: the step after the primitive loop turns the tile
#   into the integrals (their base_integrals argument is not used). The scratch stride TB is a compile-time
#   constant, so the output addresses are immediate offsets instead of nout pointers. TB is a multiple of
#   64 bytes; SNK_TILE_BYTES can be overridden when compiling. VRR kernels accumulate straight into the
#   output buffer (untiled) for fewer than SNK_TILE_MIN_NPRIM primitives, small buffers or batches smaller
#   than a tile (the same arithmetic); HRR kernels run such a batch as one partial tile.

def write_tile_struct(f, func_name, nout, tile_bytes, vrr=False):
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
    f.write(f"template <typename T> struct {func_name}_tile {{\n")
    f.write("    enum { LINE = 64 / (int)sizeof(T),\n")
    f.write(f"           M = SNK_TILE_BYTES / ({nout} * (int)sizeof(T)) / LINE,\n")
    f.write("           P = M >= 64 ? 64 : M >= 32 ? 32 : M >= 16 ? 16 : M >= 8 ? 8 : M >= 4 ? 4 : M >= 2 ? 2 : 1,\n")
    f.write("           FIT = LINE * P,\n")
    f.write("           value = FIT > SNK_TILE_MAX ? (SNK_TILE_MAX > LINE ? SNK_TILE_MAX : LINE) : FIT };\n")
    f.write("};\n\n")

def write_prim_kernel(f, func_name, outname, body, ratio_idx, vLA, vLB, same_center, extra=(), extra_decls=(), final=False):
    """
    <func_name>_prim: one primitive shellpair's contribution to grid points g0 .. g0+nb-1 (body: see schedule),
    written once as a template: ACCUMULATE == false overwrites the output buffer (first primitive), true accumulates
    into it. LD is the output buffer's leading dimension (compile-time tile size), or 0 for gb_size; NB the number of
    grid points (compile-time: full tiles), or 0 for the runtime nb. final (VRR kernels): the template parameter is
    MODE instead (0 overwrite, 1 accumulate, 2 the last primitive of a tile: the buffer plus the contribution into
    dst, the integrals, leading dimension gb_size, offset g0), so that the tile is not copied out separately.
    extra: further parameters (prim_kernel_params), extra_decls: declarations before the hoisted scalars.
    """
    hoisted, stmts = body
    nout, nratios, Nmax = len(ratio_idx), len(vLA)*len(vLB) - 1, max(vLA) + max(vLB)

    f.write(f"template <typename T, {'int MODE' if final else 'bool ACCUMULATE'}, int LD, int NB>\n")
    f.write(f"static inline void {func_name}_prim(\n")
    f.write("        T* out,\n")
    if final:
        f.write("        T* dst,\n")
    for p in prim_kernel_params(vLA, vLB, same_center, extra):
        f.write(f"        {p},\n")
    f.write("        int prim,\n        int g0,\n        int nb,\n        int gb_size)\n{\n")

    # 'out' is deliberately not __restrict: GCC treats __restrict pointers derived from one __restrict pointer as
    # possibly aliasing each other, which serialized the loads / stores and caused heavy spilling
    f.write("    const int ld = LD > 0 ? LD : gb_size;\n")
    for i in range(nout):
        f.write(f"    T* __restrict {outname}_{i} = &out[{i}*ld];\n")
    if final:
        for i in range(nout):
            f.write(f"    T* __restrict dst_{i} = &dst[{i}*gb_size + g0];\n")
    f.write("\n")

    # per-primitive scalars, only those the expressions use (no unused-variable warnings)
    used = used_names(hoisted, stmts)
    multiples = sorted(int(n[4:]) for n in used if n.startswith("tpi_"))        # tpi_c = c*tpi
    if 'tpi' in used or multiples:
        f.write("    const T tpi = T(0.5) / v_p[prim];\n")
    for c in multiples:
        f.write(f"    const T tpi_{c} = T({c}) * tpi;\n")
    if 'htpi' in used:          # frame rotation: tpi/2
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
    if nratios > 0:
        f.write(f"    const T* __restrict ratios = &v_ratios[prim*{nratios}];\n")
    for N in range(0, Nmax+1):
        if f"scaled_boys_{N}[g]" in used:
            f.write(f"    const T* __restrict scaled_boys_{N} = &v_scaled_boys[(prim*{(Nmax+1)}+{N})*gb_size + g0];\n")
    for line in extra_decls:
        f.write(f"    {line}\n")
    for s, e in hoisted:
        f.write(f"    const T {s} = {ccode_nopow(e)};\n")

    def store(st):
        i, val = st[1], ccode_nopow(st[2])
        if ratio_idx[i] is not None:
            val = f"ratios[{ratio_idx[i]}] * ({val})"
        if final:
            return (f"{{ const T r = {val}; if (MODE == 0) {outname}_{i}[g] = r; else if (MODE == 1) {outname}_{i}[g] += r; "
                    f"else dst_{i}[g] = {outname}_{i}[g] + r; }}")
        return f"{{ const T r = {val}; if (ACCUMULATE) {outname}_{i}[g] += r; else {outname}_{i}[g] = r; }}"
    ratio_ref = lambda st: () if ratio_idx[st[1]] is None else (f"ratios[{ratio_idx[st[1]]}]",)
    write_grid_loops(f, stmts, store, 2, ratio_ref)
    f.write(f"}} // {func_name}_prim\n\n")

def write_prim_loop(f, func_name, args, buffer, LD="0", NB="0", g0="0", n="gb_size", ind="    ", dst=None):
    """
    overwrite the buffer with the first primitive, accumulate the rest (no zeroing of the buffer needed). dst (VRR
    kernels, MODE template parameter): the integrals; where they are not the buffer itself, the last primitive adds
    the buffer into them
    """
    last = dst not in (None, buffer)
    out, first, more = (buffer, "false", "true") if dst is None else (f"{buffer}, {dst}", "0", "1")
    call = lambda mode, prim: f"{func_name}_prim<T, {mode}, {LD}, {NB}>({out}, {args}, {prim}, {g0}, {n}, gb_size);\n"
    if last:
        f.write(f"{ind}// overwrite the tile for the first primitive, accumulate, the last one adds the tile into the integrals (nprim >= 2)\n")
    else:
        f.write(f"{ind}// overwrite integrals for first primitive, accumulate otherwise\n")
    f.write(ind + call(first, "0"))
    f.write(f"{ind}for (int prim = 1; prim < nprim{' - 1' if last else ''}; ++prim)\n")
    f.write(ind + "    " + call(more, "prim"))
    if last:
        f.write(ind + call("2", "nprim - 1"))

def write_tiled_prims(f, func_name, args, nout, finish=None, before=None, tile_decls=(), dst=None):
    """
    Tile loop: every tile is a full TB points (the last one overlaps the previous one and recomputes
    a few points, bit-identically), so the per-primitive body has a compile-time trip count.
    finish(NB, g0, n) / before(g0, n): the call after / before the primitive loop, for n points from g0 on (NB:
    the compile-time n, or 0); tile_decls: lines after the tile's declaration. HRR and FR kernels run a batch
    smaller than one tile as one partial tile (runtime trip count). VRR kernels have dst instead of finish (see
    write_prim_loop) and only come here for gb_size >= TB.
    """
    def decls(ind, init=""):
        f.write(f"{ind}alignas(64) T tile[{nout}*TB]{init};\n" + "".join(f"{ind}{line}\n" for line in tile_decls))
    def prims(ind, NB, g0, n):
        if before:
            f.write(f"{ind}{before(g0, n)}\n")
        write_prim_loop(f, func_name, args, "tile", "TB", NB, g0, n, ind, dst)
        if finish:
            f.write(f"{ind}{finish(NB, g0, n)}\n")

    f.write(f"    const int TB = {func_name}_tile<T>::value;\n")
    ind = "        " if finish else "    "
    if finish:
        f.write("    if (gb_size >= TB) {\n")
    decls(ind)
    f.write(f"{ind}for (int t0 = 0; t0 < gb_size; t0 += TB) {{\n")
    f.write(f"{ind}    const int g0 = t0 + TB <= gb_size ? t0 : gb_size - TB;   // last tile overlaps\n")
    prims(ind + "    ", "TB", "g0", "TB")
    f.write(f"{ind}}}\n")
    if finish:
        f.write("    } else {\n")
        f.write("        // small batch: one partial tile (runtime trip count; zeroed, as GCC cannot see that only the first\n")
        f.write("        // gb_size points of a row are read)\n")
        decls(ind, " = {}")
        prims(ind, "0", "0", "gb_size")
        f.write("    }\n")

def write_finish_step(f, name, body, params=(), decls=()):
    """
    The step after the primitive loop (body: see schedule), for grid points g0 .. g0+n-1 (n = NB if NB > 0, else nb):
    accumulated values (leading dimension LDB, already offset to g0) -> integrals (leading dimension gb_size). HRR
    kernels: the HRR step (params: AB for different centers; for the same center a relabeling); FR kernels: z-HRR,
    transverse expansion and back-rotation (params: coords and frame; decls: their declarations).
    """
    hoisted, stmts = body
    f.write("template <typename T, int LDB, int NB>\n")
    f.write(f"static inline void {name}(\n")
    for p in ["T* integrals", "const T* base", *params]:
        f.write(f"        {p},\n")
    f.write("        int g0,\n        int nb,\n        int gb_size)\n{\n")
    f.write("    const int ldb = LDB > 0 ? LDB : gb_size;\n")
    base = "base_integral_"
    for i in sorted(int(n[len(base):-3]) for n in used_names(hoisted, stmts) if n.startswith(base)):
        f.write(f"    const T* __restrict {base}{i} = &base[{i}*ldb];\n")
    for line in decls:
        f.write(f"    {line}\n")
    for i in range(sum(st[0] == 'o' for st in stmts)):
        f.write(f"    T* __restrict integral_{i} = &integrals[{i}*gb_size + g0];\n")
    for sym, e in hoisted:
        f.write(f"    const T {sym} = {ccode_nopow(e)};\n")
    write_grid_loops(f, stmts, lambda st: f"integral_{st[1]}[g] = {ccode_nopow(st[2])};")
    f.write(f"}} // {name}\n\n")

def _check_tile_bytes(tile_bytes):
    if not isinstance(tile_bytes, int) or tile_bytes <= 0:
        raise ValueError("codegen: tile_bytes must be a positive number of bytes.")

#####################################
#                                   #
#   Frame rotation (frame.py)       #
#   helpers                         #
#                                   #
#####################################

SQRT_MACRO = ("#ifndef SNK_SQRT   // per-call setup only; no headers, so that the file can be included in a namespace\n"
              "#if defined(__GNUC__) || defined(__clang__)\n#define SNK_SQRT(x) __builtin_sqrt(x)\n#else\n"
              "#include <cmath>\n#define SNK_SQRT(x) std::sqrt(x)\n#endif\n#endif\n\n")

def write_frame(f, func_name, members):
    """the frame struct (per-call scalars) and its setup from AB (in double)"""
    f.write(SQRT_MACRO)
    f.write(f"template <typename T> struct {func_name}_frame {{   // per-call scalars: the pair frame, the back-rotation\n")
    for m in sorted(members):
        f.write(f"    T {m};\n")
    f.write("};\n\n")
    f.write("template <typename T>\n")
    f.write(f"static inline void {func_name}_setup({func_name}_frame<T>& fr, T ABx, T ABy, T ABz)\n{{\n")
    for line in frame.setup_lines(members):
        f.write(f"    {line}\n")
    f.write("}\n\n")

def frame_decls(names, ld):
    """declarations of the FR inputs of a body: the tile's coords, frame members, per-primitive scalars"""
    lines = [f"const T* __restrict f{c} = &coords[{i}*{ld}];" for i, c in enumerate("xyz") if f"f{c}[g]" in names]
    lines += [f"const T {m} = fr.{m};" for m in sorted(n for n in names if frame.is_member(n))]
    return lines + (frame.PRIM_SCALARS if "zy_pa" in names else [])

#####################################
#                                   #
#   VRR Automatic Code Generation   #
#                                   #
#####################################

def generate_vrr(MSA, MSB, same_center, dname="SNK_CODEGEN", verbose=False, method='auto', store_order='auto',
                 tile_bytes=16384, greedy_min_live=32):
    """
    VRR_<MSA>_<MSB>[_SAMECENTER]: every primitive's integrals summed into the outputs; tiled for nprim >=
    SNK_TILE_MIN_NPRIM and output buffers larger than SNK_TILE_MIN_BYTES (see the comments above)
    """
    _check_tile_bytes(tile_bytes)
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    nLA, nLB = len(vLA), len(vLB)
    if verbose:
        sc_str = "same center," if same_center else ""
        print(f"Automatic integral code generation, {MSA}-{MSB} (multi)shellpair,{sc_str} "
              f"{num_cartesian_integrals(vLA, vLB)} cartesian integrals.")
    cse_repls, cse_exprs = vrr_kernel_exprs(vLA, vLB, same_center, method, verbose)
    body = schedule(cse_repls, cse_exprs, store_order, greedy_min_live)

    need_coeff_ratios = (nLA > 1) or (nLB > 1)
    func_name = f"VRR_{MSA}_{MSB}"
    if same_center:
        func_name += "_SAMECENTER"
    nout = len(cse_exprs)
    args = call_args(prim_kernel_params(vLA, vLB, same_center))
    with kernel_file(dname, func_name, False, need_coeff_ratios, same_center) as (f, func_proto_T):
        write_tile_struct(f, func_name, nout, tile_bytes, vrr=True)
        write_prim_kernel(f, func_name, "integral", body, vrr_ratio_indices(vLA, vLB), vLA, vLB, same_center, final=True)
        # the tiled path lives in its own (not inlined) function: its scratch arrays make a large, 64-byte
        # aligned stack frame (probed page by page with -fstack-clash-protection), which the untiled path for
        # few primitives should not pay for (~15 ns per call measured)
        f.write(NOINLINE_MACRO + "\n")
        f.write("template <typename T>\n")
        f.write(f"SNK_NOINLINE static {prototypes(func_name + '_tiled', False, need_coeff_ratios, same_center)[1]}\n{{\n")
        write_tiled_prims(f, func_name, args, nout, dst="integrals")
        f.write(f"}} // {func_name}_tiled\n\n")
        f.write("template <typename T>\n")
        f.write(f"{func_proto_T} \n{{\n")
        f.write("    if (nprim < 1) return;\n")
        # tiles only pay off with enough primitives to accumulate and an output buffer that does not fit
        # into the tile budget anyway (measured on Zen 5); a batch smaller than one tile is untiled
        f.write(f"    if (nprim >= SNK_TILE_MIN_NPRIM && nprim >= 2 && (long)gb_size*{nout}*(long)sizeof(T) > SNK_TILE_MIN_BYTES\n")
        f.write(f"        && gb_size >= {func_name}_tile<T>::value) {{\n")
        f.write(f"        {func_name}_tiled<T>(integrals, {args}, nprim, gb_size);\n")
        f.write("        return;\n")
        f.write("    }\n")
        write_prim_loop(f, func_name, args, "integrals", dst="integrals")
        f.write(f"}} // {func_name}\n\n")
    if verbose:
        print("Finished!")

#####################################
#                                   #
#   HRR Automatic Code Generation   #
#                                   #
#####################################

def generate_hrr(MSA, MSB, same_center, dname="SNK_CODEGEN", verbose=False, method='auto', store_order='auto',
                 hrr_method='auto', tile_bytes=16384, greedy_min_live=32):
    """
    HRR_<MSA>_<MSB>[_SAMECENTER] (LA, LB > 0): base integrals summed over the primitives in a tile, then the
    HRR step once per grid point
    """
    _check_tile_bytes(tile_bytes)
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    nLA, nLB = len(vLA), len(vLB)
    LAmax, LBmax = max(vLA), max(vLB)
    if (LAmax==0) or (LBmax==0):
        if verbose:
            print(f"Skipping this {MSA}-{MSB} (multi)shellpair, no HRRs to do!")
        return
    if verbose:
        sc_str = "same center," if same_center else ""
        print(f"Automatic integral code generation, {MSA}-{MSB} (multi)shellpair,{sc_str} "
              f"{num_cartesian_integrals(vLA, vLB)} cartesian integrals.")

    bi_repls, bi_exprs, base_ratio_idx, step_repls, step_exprs = hrr_kernel_exprs(
        vLA, vLB, same_center, method, hrr_method, verbose)
    bi_body = schedule(bi_repls, bi_exprs, store_order, greedy_min_live)
    step_body = schedule(step_repls, step_exprs, store_order, greedy_min_live)

    need_coeff_ratios = (nLA > 1) or (nLB > 1)
    func_name = f"HRR_{MSA}_{MSB}"
    if same_center:
        func_name += "_SAMECENTER"
    nbase = len(bi_exprs)
    args = call_args(prim_kernel_params(vLA, vLB, same_center))
    ab = [] if same_center else ["T ABx", "T ABy", "T ABz"]
    hrr_args = call_args(["T* integrals", "T* tile"] + ab)
    with kernel_file(dname, func_name, True, need_coeff_ratios, same_center) as (f, func_proto_T):
        write_tile_struct(f, func_name, nbase, tile_bytes)
        # base integrals (per primitive) and the final HRR step (once per tile)
        write_prim_kernel(f, func_name, "base_integral", bi_body, base_ratio_idx, vLA, vLB, same_center)
        write_finish_step(f, f"{func_name}_hrr", step_body, ab)
        f.write("template <typename T>\n")
        f.write(f"{func_proto_T} \n{{\n")
        f.write("    if (nprim < 1) return;\n")
        f.write("    (void)base_integrals;  // the base integrals live in the on-stack tile\n")
        write_tiled_prims(f, func_name, args, nbase,
                          lambda NB, g0, n: f"{func_name}_hrr<T, TB, {NB}>({hrr_args}, {g0}, {n}, gb_size);")
        f.write(f"}} // {func_name}\n\n")
    if verbose:
        print("Finished!")

#####################################
#                                   #
#   FR Automatic Code Generation    #
#                                   #
#####################################

def generate_fr(MSA, MSB, dname="SNK_CODEGEN", verbose=False, store_order='auto', tile_bytes=16384, greedy_min_live=32):
    """
    FR_<MSA>_<MSB> (frame rotation, frame.py; different centers, any LA, LB): the values of the 1-D recurrence along AB
    summed over the primitives in a tile, then z-HRR, transverse expansion and back-rotation once per grid point
    """
    _check_tile_bytes(tile_bytes)
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    nLA, nLB = len(vLA), len(vLB)
    func_name = f"FR_{MSA}_{MSB}"
    if verbose:
        print(f"Automatic integral code generation, {MSA}-{MSB} (multi)shellpair, frame rotation, "
              f"{num_cartesian_integrals(vLA, vLB)} cartesian integrals.")
    prim_repls, prim_exprs, ratio_idx, fin_repls, fin_exprs = fr_exprs(vLA, vLB)
    if verbose:
        print(f"  per primitive: {count_ops(prim_repls, prim_exprs)[0]} operations, {len(prim_exprs)} accumulated values; "
              f"finish: {count_ops(fin_repls, fin_exprs)[0]} operations per grid point")
    prim_body = schedule(prim_repls, prim_exprs, store_order, greedy_min_live)
    fin_body = schedule(fin_repls, fin_exprs, store_order, greedy_min_live)
    coords = frame.coords_exprs()
    pnames, fnames, cnames = used_names(*prim_body), used_names(*fin_body), {s.name for e in coords for s in e.free_symbols}
    members = frame.members_of(pnames | fnames | cnames)

    need_coeff_ratios = (nLA > 1) or (nLB > 1)
    nacc = len(prim_exprs)
    extra = ["const T* coords", f"const {func_name}_frame<T>& fr"]
    args = call_args(prim_kernel_params(vLA, vLB, False, extra))
    with kernel_file(dname, func_name, True, need_coeff_ratios, False) as (f, func_proto_T):
        f.write("// frame rotation (frame.py): per primitive the 1-D recurrence along AB in the pair frame, summed in a tile;\n"
                "// z-HRR, transverse expansion and back-rotation once per grid point\n\n")
        write_frame(f, func_name, members)
        write_tile_struct(f, func_name, nacc + 3, tile_bytes)
        f.write("// G' - P' of primitive 0 in the pair frame at the TB points of a tile (the components across AB are the\n"
                "// same for every primitive, the one along AB is shifted per primitive)\n")
        f.write("template <typename T>\n")
        f.write(f"static inline void {func_name}_coords(T* coords, const {func_name}_frame<T>& fr, "
                "const T* pgx, const T* pgy, const T* pgz, int n)\n{\n")
        f.write(f"    const int TB = {func_name}_tile<T>::value;\n")
        for m in sorted(n for n in cnames if frame.is_member(n)):
            f.write(f"    const T {m} = fr.{m};\n")
        f.write("    SNK_SIMD\n    for (int g = 0; g < n; ++g) {\n")
        for i, e in enumerate(coords):
            f.write(f"        coords[{i}*TB + g] = {ccode_nopow(e)};\n")
        f.write("    }\n}\n\n")
        write_prim_kernel(f, func_name, "acc", prim_body, ratio_idx, vLA, vLB, False, extra, frame_decls(pnames, "ld"))
        write_finish_step(f, f"{func_name}_fin", fin_body, extra, frame_decls(fnames, "ldb"))
        f.write("template <typename T>\n")
        f.write(f"{func_proto_T} \n{{\n")
        f.write("    if (nprim < 1) return;\n")
        f.write("    (void)base_integrals;  // the accumulated values live in the on-stack tile\n")
        f.write(f"    {func_name}_frame<T> fr;\n")
        f.write(f"    {func_name}_setup<T>(fr, ABx, ABy, ABz);\n")
        if "zy_pa0" in members:         # n.PA of primitive 0, for the per-primitive shift along AB
            f.write("    fr.zy_pa0 = fr.zy_n0*v_PAx[0] + fr.zy_n1*v_PAy[0] + fr.zy_n2*v_PAz[0];\n")
        pg = lambda g0: ", ".join(f"v_PG{c}" + (f" + {g0}" if g0 != "0" else "") for c in "xyz")
        write_tiled_prims(f, func_name, args, nacc + 3,
                          lambda NB, g0, n: f"{func_name}_fin<T, TB, {NB}>(integrals, tile, coords, fr, {g0}, {n}, gb_size);",
                          lambda g0, n: f"{func_name}_coords<T>(coords, fr, {pg(g0)}, {n});",
                          [f"T* coords = tile + {nacc}*TB;   // G' - P' of primitive 0"])
        f.write(f"}} // {func_name}\n\n")
    if verbose:
        print("Finished!")
