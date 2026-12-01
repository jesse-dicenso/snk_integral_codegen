#
#   Count floating point operations per primitive per grid point (EXPERIMENTAL, see bench/README.md)
#
#   python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0
#
#   Counts the C operations of the per-primitive expressions as codegen prints them:
#   Add with k terms -> k-1 add/sub; Mul with k grid-dependent factors -> k-1 mul, +1 if it also has
#   grid-independent factors (those are grouped and hoisted); a lone -1 factor is a negation unless it
#   sits inside an Add (then it is a subtraction); x**n -> n-1 mul.
#   For HRR kernels only the per-primitive base integrals are counted (the HRR step runs once per batch).
#

import argparse

from sympy import Mul

from common import multishell, parse_kernels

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
    raise ValueError(f"opcount: unexpected expression {e}")

def opcount(repls, exprs):
    """(operations, grid-dependent temporaries) for sympy.cse-style (repls, exprs)"""
    grid_syms, total = set(), 0
    for s, e in repls:
        if _grid_dependent(e, grid_syms):
            grid_syms.add(s)
        total += _count(e, grid_syms)
    total += sum(_count(e, grid_syms) for e in exprs)
    return total, len(grid_syms)

def kernel_ops(kind, A, B, sc, method):
    import codegen
    from recurrences import do_VRR_multishell, get_hrr_blist, do_HRR_multishell, vrr_targets_multishell
    vLA, vLB = multishell(A), multishell(B)
    if kind == "VRR":
        repls, exprs = codegen.vrr_cse_exprs(vrr_targets_multishell(vLA, vLB),
                                             lambda: do_VRR_multishell(vLA, vLB, sc), sc, method)
    else:
        blist = get_hrr_blist(vLA, vLB, sc)
        unroll = codegen.resolve_method(method, sc) == 'cse'
        bex, _ = do_HRR_multishell(vLA, vLB, sc, blist, False, unroll)
        repls, exprs = codegen.vrr_cse_exprs([k[:6] for k in blist], lambda: bex, sc, method)
    return opcount(repls, exprs)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kernels", default="VRR:D:P:0,VRR:D:D:0,VRR:F:D:0,VRR:F:F:0,HRR:F:F:0,HRR:G:F:0,VRR:D:D:1,VRR:F:F:1")
    args = ap.parse_args()
    print(f"{'kernel':<24} {'cse ops':>9} {'dag ops':>9} {'change':>8}   (temporaries cse / dag)")
    for kind, A, B, sc in parse_kernels(args.kernels):
        c_ops, c_tmp = kernel_ops(kind, A, B, sc, 'cse')
        d_ops, d_tmp = kernel_ops(kind, A, B, sc, 'dag')
        name = f"{kind} {A}|{B}" + (" same-center" if sc else "")
        print(f"{name:<24} {c_ops:>9} {d_ops:>9} {100*(d_ops - c_ops)/c_ops:>+7.0f}%   ({c_tmp} / {d_tmp})", flush=True)

if __name__ == "__main__":
    main()
