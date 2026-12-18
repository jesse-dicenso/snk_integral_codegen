#
#   Count floating point operations per primitive per grid point (EXPERIMENTAL, see bench/README.md)
#
#   python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0 --methods cse,dag,hgp
#   python bench/opcount.py --table counts.json [--jobs 8]    every kernel type of every grid-suite pair (per
#                                                              primitive, accumulated values, finish; totals)
#
#   Uses the generator's own cost model (codegen.count_ops): an Add with k terms -> k-1 add/sub;
#   a Mul with k grid-dependent factors -> k-1 mul, +1 if it also has grid-independent factors (those
#   are grouped and hoisted); a lone -1 factor is a negation unless it sits inside an Add; x**n -> n-1 mul.
#   For HRR kernels the per-primitive base integrals and (separately) the final HRR step, which runs
#   once per grid point, are counted; for method 'shg' (same-center kernels) the per-primitive radial
#   part and (separately) the angular part, once per grid point (the HRR_SHG kernel). Different-center kernels include the
#   stored recursion plans (paths/) as candidates, as the generator does. The unrolled 'cse' method is
#   very slow to build for different-center kernels at high L.
#

import argparse

from common import multishell, parse_kernels

def kernel_ops(kind, A, B, sc, method):
    """(per-primitive ops, temporaries), and for HRR / 'shg' kernels the once-per-grid-point part"""
    import codegen
    vLA, vLB = multishell(A), multishell(B)
    if sc and method == 'shg':
        (pr, pe, _), (fr, fe) = codegen.shg_exprs(vLA, vLB)
        return codegen.count_ops(pr, pe), codegen.count_ops(fr, fe)
    if kind == "VRR":
        return codegen.count_ops(*codegen.vrr_kernel_exprs(vLA, vLB, sc, method)), None
    hrr_method = method if method in ('cse', 'dag') else 'auto'
    br, be, _, hr, he = codegen.hrr_kernel_exprs(vLA, vLB, sc, method, hrr_method)
    return codegen.count_ops(br, be), codegen.count_ops(hr, he)

def kernel_counts(kind, A, B, sc):
    """{'prim': ops per primitive (ratio multiplies included), 'acc': values accumulated per primitive, 'fin': ops
    once per grid point} of a kernel as the generator builds it (defaults)"""
    import codegen, frame, shg
    vLA, vLB = multishell(A), multishell(B)
    nratio = lambda idx: sum(r is not None for r in idx)
    if kind == "VRR":
        r, e = codegen.vrr_kernel_exprs(vLA, vLB, sc)
        return {'prim': codegen.count_ops(r, e)[0] + nratio(codegen.vrr_ratio_indices(vLA, vLB)) * (len(vLA)*len(vLB) > 1),
                'acc': len(e), 'fin': 0}
    if kind == "HRR":
        br, be, ri, hr, he = codegen.hrr_kernel_exprs(vLA, vLB, sc)
        return {'prim': codegen.count_ops(br, be)[0] + nratio(ri), 'acc': len(be), 'fin': codegen.count_ops(hr, he)[0]}
    if kind == "VRR_SHG":
        r, e = codegen.dag_cse(*shg.fused_dag(vLA, vLB))
        return {'prim': codegen.count_ops(r, e)[0] + nratio(codegen.vrr_ratio_indices(vLA, vLB)) * (len(vLA)*len(vLB) > 1),
                'acc': len(e), 'fin': 0}
    if kind == "HRR_SHG":
        (pr, pe, ri), (fr, fe) = codegen.shg_exprs(vLA, vLB)
        return {'prim': codegen.count_ops(pr, pe)[0] + nratio(ri), 'acc': len(pe), 'fin': codegen.count_ops(fr, fe)[0]}
    if kind == "VRR_FR":
        b = frame.fused_body(vLA, vLB)
        r, e = codegen.dag_cse(b.assignments, b.outputs)
        return {'prim': codegen.count_ops(r, e)[0] + nratio(codegen.vrr_ratio_indices(vLA, vLB)) * (len(vLA)*len(vLB) > 1),
                'acc': len(e), 'fin': 0}
    tb = frame.tiled_bodies(vLA, vLB)
    pr, pe = codegen.dag_cse(tb['prim'].assignments, tb['prim'].outputs)
    fr, fe = codegen.dag_cse(tb['fin'].assignments, tb['fin'].outputs)
    coords = codegen.count_ops([], tb['coords'].outputs)[0]
    return {'prim': codegen.count_ops(pr, pe)[0] + nratio(tb['ratio']), 'acc': len(pe), 'fin': codegen.count_ops(fr, fe)[0] + coords}

def total(c, n):
    """operations per grid point at nprim = n (accumulations counted, the first primitive assigns)"""
    return n * c['prim'] + (n - 1) * c['acc'] + c['fin']

def _row(k):
    import time
    t = time.time()
    c = kernel_counts(*k)
    return list(k) + [c, round(time.time() - t, 1)]

def table(path, jobs):
    """every kernel type of every grid-suite pair (bench/grid_suite.py), in parallel; JSON rows [kind, A, B, same, counts, s]"""
    import concurrent.futures as cf
    import json
    import grid_suite
    pairs = grid_suite.all_pairs(8, False) + grid_suite.all_pairs(12, True)
    ks = [k for p in pairs for t, k in grid_suite.entries(p) if not t.startswith("ORIG")]
    with cf.ProcessPoolExecutor(max_workers=jobs) as ex:
        rows = list(ex.map(_row, ks))
    with open(path, "w") as f:
        json.dump(rows, f, indent=0)
    for kind, A, B, sc, c, sec in rows:
        print(f"{kind:8} {A}|{B}{' same' if sc else ''}: per primitive {c['prim']}, accumulated {c['acc']}, finish {c['fin']}; "
              f"nprim 1/2/10/30: {', '.join(str(total(c, n)) for n in (1, 2, 10, 30))}  ({sec} s)")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kernels", default="VRR:D:P:0,VRR:D:D:0,VRR:F:D:0,VRR:F:F:0,VRR:G:F:0,HRR:F:F:0,HRR:G:F:0,VRR:D:D:1,VRR:F:F:1")
    ap.add_argument("--methods", default="dag,hgp,auto", help="comma list from cse,dag,hgp,shg,auto")
    ap.add_argument("--table", default=None, help="write the counts of every kernel type of every grid-suite pair to this JSON file")
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()
    if args.table:
        table(args.table, args.jobs)
        return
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
