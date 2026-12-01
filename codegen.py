#
#   For generating integral kernel C++ code
#

from multishells import MULTISHELLS, num_cartesian_integrals
from recurrences import do_VRR_multishell, get_hrr_blist, do_HRR_multishell, build_VRR_dag, vrr_targets_multishell
from codestrings import get_codestrings

import re
from pathlib import Path
from sympy import cse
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

#   method:
#       'cse'  : fully unroll every target integral, then sympy.cse (original approach)
#       'dag'  : one temporary per recurrence intermediate (build_VRR_dag), then sympy.cse on top.
#                Far fewer operations for different-center integrals.
#       'auto' : 'dag' for different-center, 'cse' for same-center (where the unrolled form is cheaper)
#
#   store_order:
#       'end'  : all temporaries first, then all integral stores (original)
#       'asap' : each integral is stored right after the last temporary it needs. This changes
#                register pressure; whether it helps depends on the kernel and compiler.

def resolve_method(method, same_center):
    if method == 'auto':
        return 'cse' if same_center else 'dag'
    if method not in ('cse', 'dag'):
        raise ValueError(f"codegen: unknown method '{method}' (expected 'auto', 'cse' or 'dag').")
    return method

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
    return repls, out_exprs

def vrr_cse_exprs(targets, unrolled_exprs_fn, same_center, method, verbose=False):
    method = resolve_method(method, same_center)
    if verbose:
        print(f"Performing CSE (method '{method}')...")
    if method == 'cse':
        return cse(unrolled_exprs_fn(), optimizations='basic')
    assignments, outputs = build_VRR_dag(targets, same_center, verbose)
    return dag_cse(assignments, outputs)

def is_grid_dependent(expr, grid_syms):
    return any(s.name.endswith('[g]') or (s in grid_syms) for s in expr.free_symbols)

def schedule(repls, exprs, store_order):
    """
    Split into per-primitive scalars (no grid dependence; hoisted out of the grid loop) and the
    ordered statements of the grid loop: ('t', Symbol, expr) temporaries and ('o', index, expr) stores.
    """
    if store_order not in ('end', 'asap'):
        raise ValueError(f"codegen: unknown store_order '{store_order}' (expected 'end' or 'asap').")
    grid_syms = set()
    hoisted, body = [], []
    for s, e in repls:
        if is_grid_dependent(e, grid_syms):
            grid_syms.add(s)
            body.append(('t', s, e))
        else:
            hoisted.append((s, e))
    if store_order == 'end':
        return hoisted, body + [('o', i, e) for i, e in enumerate(exprs)]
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

def write_prim_kernel(f, helper_name, outname, nout, repls, exprs, ratio_idx,
                      same_center, need_coeff_ratios, nratios, LAmax, LBmax, Nmax, store_order):
    """
    One primitive shellpair's contribution, written once as a template on ACCUMULATE:
    ACCUMULATE == false overwrites the output buffer (first primitive), true accumulates into it.
    The compiler instantiates both, so the machine code matches the old duplicated loops.

    Note: 'out' is deliberately NOT __restrict. Every output pointer below is derived from it,
    and GCC treats __restrict pointers derived from one __restrict pointer as possibly aliasing
    each other, which serializes the loads/stores and causes heavy spilling.
    """
    params, _ = prim_kernel_args(same_center, need_coeff_ratios)
    hoisted, stmts = schedule(repls, exprs, store_order)

    f.write("template <typename T, bool ACCUMULATE>\n")
    f.write(f"static inline void {helper_name}(\n")
    f.write(f"        T* out,\n")
    for p in params:
        f.write(f"        {p},\n")
    f.write("        int prim,\n        int gb_size)\n{\n")

    for i in range(nout):
        f.write(f"    T* __restrict {outname}_{i} = &out[{i}*gb_size];\n")
    f.write("\n")

    f.write("    const T tpi = T(0.5) / v_p[prim];\n")
    for c in tpi_multiples(repls, exprs):
        f.write(f"    const T tpi_{c} = T({c}) * tpi;\n")
    if not same_center:
        if (LAmax > 0):
            f.write("    const T PAx = v_PAx[prim];\n")
            f.write("    const T PAy = v_PAy[prim];\n")
            f.write("    const T PAz = v_PAz[prim];\n")
        if (LBmax > 0):
            f.write("    const T PBx = v_PAx[prim] + ABx;\n")
            f.write("    const T PBy = v_PAy[prim] + ABy;\n")
            f.write("    const T PBz = v_PAz[prim] + ABz;\n")
    f.write("    const T* __restrict PGx = &v_PGx[prim*gb_size];\n")
    f.write("    const T* __restrict PGy = &v_PGy[prim*gb_size];\n")
    f.write("    const T* __restrict PGz = &v_PGz[prim*gb_size];\n")
    if need_coeff_ratios:
        f.write(f"    const T* __restrict ratios = &v_ratios[prim*{nratios}];\n")
    for N in range(0, Nmax+1):
        f.write(f"    const T* __restrict scaled_boys_{N} = &v_scaled_boys[prim*{(Nmax+1)}*gb_size+{N}*gb_size];\n")
    for s, e in hoisted:
        f.write(f"    const T {s} = {ccode_nopow(e)};\n")

    f.write("\n    #pragma omp simd\n")
    f.write("    for (int g = 0; g < gb_size; ++g) {\n")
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

def write_prim_loop(f, helper_name, buffer, same_center, need_coeff_ratios):
    """overwrite with the first primitive, accumulate the rest (no zeroing of the buffer needed)"""
    _, args = prim_kernel_args(same_center, need_coeff_ratios)
    a = ", ".join(args)
    f.write("    if (nprim < 1) return;\n")
    f.write("    // overwrite integrals for first primitive, accumulate otherwise\n")
    f.write(f"    {helper_name}<T, false>({buffer}, {a}, 0, gb_size);\n")
    f.write("    for (int prim = 1; prim < nprim; ++prim)\n")
    f.write(f"        {helper_name}<T, true>({buffer}, {a}, prim, gb_size);\n")

#####################################
#                                   #
#   VRR Automatic Code Generation   #
#                                   #
#####################################

def generate_vrr(MSA, MSB, same_center, dname="SNK_CODEGEN", verbose=False, method='auto', store_order='end'):
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    nci = num_cartesian_integrals(vLA, vLB)

    nLA, nLB = len(vLA), len(vLB)
    LAmax, LBmax = max(vLA), max(vLB)
    Nmax = LAmax + LBmax

    if verbose:
        sc_str = "same center," if same_center else ""
        print(f"Automatic integral code generation, {MSA}-{MSB} (multi)shellpair,{sc_str} {nci} cartesian integrals.")

    cse_repls, cse_exprs = vrr_cse_exprs(
        vrr_targets_multishell(vLA, vLB),
        lambda: do_VRR_multishell(vLA, vLB, same_center, verbose),
        same_center, method, verbose)

    if verbose:
        print(f"Writing generated code...")

    need_coeff_ratios = (len(vLA)>1) or (len(vLB)>1)
    args_str_T, args_str_f, args_str_d, header_str = get_codestrings(False, need_coeff_ratios, same_center)

    func_name = f"VRR_{MSA}_{MSB}"
    if same_center:
        func_name += "_SAMECENTER"
    func_proto_h = f"void {func_name}(\n{header_str}"
    func_proto_T = f"void {func_name}(\n{args_str_T}"
    func_proto_f = f"void {func_name}<float>(\n{args_str_f}"
    func_proto_d = f"void {func_name}<double>(\n{args_str_d}"

    code_dir = Path(dname)
    code_dir.mkdir(exist_ok=True)
    write_header(dname, func_name, func_proto_h)

    # Implementation file
    helper_name = f"{func_name}_prim"
    with open(f"{dname}/{func_name}.C", 'w') as f:
        f.write(f'#include "{func_name}.h"\n\n')
        write_prim_kernel(f, helper_name, "integral", len(cse_exprs), cse_repls, cse_exprs,
                          vrr_ratio_indices(vLA, vLB) if need_coeff_ratios else [None]*len(cse_exprs),
                          same_center, need_coeff_ratios, nLA*nLB-1, LAmax, LBmax, Nmax, store_order)
        f.write("template <typename T>\n")
        f.write(f"{func_proto_T} \n{{\n")
        write_prim_loop(f, helper_name, "integrals", same_center, need_coeff_ratios)
        f.write(f"}} // {func_name}\n\n")
        f.write(f"template {func_proto_f};\n\n")
        f.write(f"template {func_proto_d};\n\n")

    if verbose:
        print(f"Finished!")

#####################################
#                                   #
#   HRR Automatic Code Generation   #
#                                   #
#####################################

def generate_hrr(MSA, MSB, same_center, dname="SNK_CODEGEN", verbose=False, method='auto', store_order='end'):
    vLA, vLB = MULTISHELLS[MSA], MULTISHELLS[MSB]
    nci = num_cartesian_integrals(vLA, vLB)
    hrr_blist = get_hrr_blist(vLA, vLB, same_center)

    nLA, nLB = len(vLA), len(vLB)
    LAmax, LBmax = max(vLA), max(vLB)
    if (LAmax==0) or (LBmax==0):
        if verbose:
            print(f"Skipping this {MSA}-{MSB} (multi)shellpair, no HRRs to do!")
        return

    Nmax = LAmax + LBmax

    if verbose:
        sc_str = "same center," if same_center else ""
        print(f"Automatic integral code generation, {MSA}-{MSB} (multi)shellpair,{sc_str} {nci} cartesian integrals.")

    unroll_base = resolve_method(method, same_center) == 'cse'
    hrr_bi_exprs, hrr_exprs = do_HRR_multishell(vLA, vLB, same_center, hrr_blist, verbose, unroll_base)

    cse_bi_repls, cse_bi_exprs = vrr_cse_exprs(
        [lqns[:6] for lqns in hrr_blist], lambda: hrr_bi_exprs, same_center, method, verbose)
    cse_repls, cse_exprs = cse(hrr_exprs, optimizations='basic')

    need_coeff_ratios = (len(vLA)>1) or (len(vLB)>1)
    args_str_T, args_str_f, args_str_d, header_str = get_codestrings(True, need_coeff_ratios, same_center)

    code_dir = Path(dname)
    code_dir.mkdir(exist_ok=True)

    if verbose:
        print(f"Writing generated code...")

    func_name = f"HRR_{MSA}_{MSB}"
    if same_center:
        func_name += "_SAMECENTER"
    func_proto_h = f"void {func_name}(\n{header_str}"
    func_proto_T = f"void {func_name}(\n{args_str_T}"
    func_proto_f = f"void {func_name}<float>(\n{args_str_f}"
    func_proto_d = f"void {func_name}<double>(\n{args_str_d}"

    write_header(dname, func_name, func_proto_h)

    # Implementation file
    helper_name = f"{func_name}_prim"
    with open(f"{dname}/{func_name}.C", 'w') as f:
        f.write(f'#include "{func_name}.h"\n\n')

        #
        #   Base integrals (per primitive)
        #

        write_prim_kernel(f, helper_name, "base_integral", len(cse_bi_exprs), cse_bi_repls, cse_bi_exprs,
                          hrr_base_ratio_indices(vLA, vLB, same_center) if need_coeff_ratios else [None]*len(cse_bi_exprs),
                          same_center, need_coeff_ratios, nLA*nLB-1, LAmax, LBmax, Nmax, store_order)
        f.write("template <typename T>\n")
        f.write(f"{func_proto_T} \n{{\n")
        write_prim_loop(f, helper_name, "base_integrals", same_center, need_coeff_ratios)
        f.write("\n")

        #
        #   Final HRR integrals (once per contracted shellpair)
        #

        for i in range(0, len(cse_bi_exprs)):
            f.write(f"    const T* __restrict base_integral_{i} = &base_integrals[{i}*gb_size];\n")
        for i in range(0, len(cse_exprs)):
            f.write(f"    T* __restrict integral_{i} = &integrals[{i}*gb_size];\n")
        f.write("\n    #pragma omp simd\n")
        f.write("    for (int g = 0; g < gb_size; ++g) {\n\n")
        for r in cse_repls:
            f.write(f"        const T {r[0]} = {ccode_nopow(r[1])};\n")
        if (len(cse_repls) > 0):
            f.write("\n")

        for i, e in enumerate(cse_exprs):
            f.write(f"        integral_{i}[g] = {ccode_nopow(e)};\n")
        f.write("\n    } // for g\n")

        f.write(f"}} // {func_name}\n\n")
        f.write(f"template {func_proto_f};\n\n")
        f.write(f"template {func_proto_d};\n\n")

    if verbose:
        print(f"Finished!")
