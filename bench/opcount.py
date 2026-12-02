#
#   Count floating point operations per primitive per grid point (EXPERIMENTAL, see bench/README.md)
#
#   python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0 --methods cse,dag,hgp
#
#   Uses the generator's own cost model (codegen.count_ops): an Add with k terms -> k-1 add/sub;
#   a Mul with k grid-dependent factors -> k-1 mul, +1 if it also has grid-independent factors (those
#   are grouped and hoisted); a lone -1 factor is a negation unless it sits inside an Add; x**n -> n-1 mul.
#   For HRR kernels the per-primitive base integrals and (separately) the final HRR step, which runs
#   once per grid point, are counted; for method 'shg' (same-center kernels) the per-primitive radial
#   part and (separately) the angular part, once per grid point. 'auto' is what the generator picks
#   by default ('shg' for same-center kernels; their VRR kernels use the recurrence for calls with a
#   single primitive). The unrolled 'cse' method is very slow to build for different-center kernels
#   at high L.
#

import argparse

from common import multishell, parse_kernels

def kernel_ops(kind, A, B, sc, method):
    import codegen
    from recurrences import do_VRR_multishell, get_hrr_blist, do_HRR_multishell, vrr_targets_multishell
    vLA, vLB = multishell(A), multishell(B)
    if sc and method in ('shg', 'auto'):
        (pr, pe, _), (fr, fe) = codegen.shg_exprs(vLA, vLB)
        return codegen.count_ops(pr, pe), codegen.count_ops(fr, fe)
    if kind == "VRR":
        repls, exprs = codegen.vrr_cse_exprs(vrr_targets_multishell(vLA, vLB),
                                             lambda: do_VRR_multishell(vLA, vLB, sc), sc, method)
        return codegen.count_ops(repls, exprs), None
    blist = get_hrr_blist(vLA, vLB, sc)
    unroll = 'cse' in codegen.resolve_method(method, sc, hrr_base=True)
    bex, hex_ = do_HRR_multishell(vLA, vLB, sc, blist, False, unroll)
    repls, exprs = codegen.vrr_cse_exprs([k[:6] for k in blist], lambda: bex, sc, method, hrr_base=True)
    hrr_method = method if method in ('cse', 'dag') else 'auto'
    hr, he = codegen.hrr_step_exprs(vLA, vLB, sc, blist, lambda: hex_, hrr_method)
    return codegen.count_ops(repls, exprs), codegen.count_ops(hr, he)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kernels", default="VRR:D:P:0,VRR:D:D:0,VRR:F:D:0,VRR:F:F:0,VRR:G:F:0,HRR:F:F:0,HRR:G:F:0,VRR:D:D:1,VRR:F:F:1")
    ap.add_argument("--methods", default="dag,hgp,auto", help="comma list from cse,dag,hgp,shg,auto")
    args = ap.parse_args()
    methods = args.methods.split(",")
    print(f"{'kernel':<22}" + "".join(f"{m:>12}" for m in methods) + "   (per-primitive ops + once per grid point: HRR step / 'shg' angular part)")
    for kind, A, B, sc in parse_kernels(args.kernels):
        cells = []
        for m in methods:
            if m == 'shg' and not sc:
                cells.append("-")
                continue
            (ops, tmp), hrr = kernel_ops(kind, A, B, sc, m)
            cells.append(f"{ops}" + (f"+{hrr[0]}" if hrr else ""))
        name = f"{kind} {A}|{B}" + (" same-center" if sc else "")
        print(f"{name:<22}" + "".join(f"{c:>12}" for c in cells), flush=True)

if __name__ == "__main__":
    main()
