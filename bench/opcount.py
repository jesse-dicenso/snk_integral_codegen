#
#   Count floating point operations per primitive per grid point (EXPERIMENTAL, see bench/README.md)
#
#   python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0 --methods cse,dag,hgp
#   python bench/opcount.py --pure [--lmax 8] [--json counts.json]    PURE kernels (round 5) vs Cartesian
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
    """(per-primitive ops, temporaries), and for HRR / 'shg' kernels the once-per-grid-point part;
    'auto' is the generator's default (stored searched paths), 'path' also searches missing plans,
    the other methods are without the path search (the generator's own expressions in every case)"""
    import codegen
    vLA, vLB = multishell(A), multishell(B)
    if sc and method in ('shg', 'auto', 'path'):
        (pr, pe, _), (fr, fe) = codegen.shg_exprs(vLA, vLB)
        return codegen.count_ops(pr, pe), codegen.count_ops(fr, fe)
    path = {'path': True, 'auto': 'auto'}.get(method, False)
    method = 'auto' if method == 'path' else method
    if kind == "VRR":
        return codegen.count_ops(*codegen.vrr_kernel_exprs(vLA, vLB, sc, method, path)), None
    hrr_method = method if method in ('cse', 'dag') else 'auto'
    br, be, _, hr, he = codegen.hrr_kernel_exprs(vLA, vLB, sc, method, hrr_method, path)
    return codegen.count_ops(br, be), codegen.count_ops(hr, he)

def cart_costs(A, B, sc):
    """round 4 Cartesian kernels (generator defaults): {'vrr': (per primitive, outputs), 'hrr': (per
    primitive, base values, step) or None}; same center: 'vrr' is the recurrence body (single
    primitive), 'shg': (per primitive, accumulators, finish)"""
    import codegen
    vLA, vLB = multishell(A), multishell(B)
    out = {}
    out['vrr'] = (codegen.count_ops(*codegen.vrr_kernel_exprs(vLA, vLB, sc, 'auto' if not sc else 'auto', 'auto'))[0],
                  sum((x+1)*(x+2)*(y+1)*(y+2)//4 for x in vLA for y in vLB))
    if sc:
        (pr, pe, _), (fr, fe) = codegen.shg_exprs(vLA, vLB)
        out['shg'] = (codegen.count_ops(pr, pe)[0], len(pe), codegen.count_ops(fr, fe)[0])
        out['hrr'] = None
    elif max(vLA) > 0 and max(vLB) > 0:
        br, be, ri, hr, he = codegen.hrr_kernel_exprs(vLA, vLB, sc, 'auto', 'auto', 'auto')
        out['hrr'] = (codegen.count_ops(br, be)[0] + sum(r is not None for r in ri), len(be), codegen.count_ops(hr, he)[0])
    else:
        out['hrr'] = None
    return out

def cart_total(c, n):
    """operations per grid point of the cheaper Cartesian kernel at nprim = n (accumulations counted)"""
    v, nci = c['vrr']
    tots = [n * v + (n - 1) * nci]
    for key in ('hrr', 'shg'):
        if c.get(key):
            p, a, s = c[key]
            if key == 'shg' and n == 1:
                continue            # same-center VRR kernels use the recurrence for one primitive
            tots.append(n * p + (n - 1) * a + s)
    return min(tots)

def pure_costs(A, B, sc, **kw):
    """PURE kernel (after dag_cse): fused ops, per-primitive ops (incl. ratio multiplies), accumulated
    values, ops after the contraction (incl. the tile's coords), outputs, choices"""
    import codegen
    vLA, vLB = multishell(A), multishell(B)
    ex = codegen.pure_kernel_exprs(vLA, vLB, sc, **kw)
    k = ex['kernel']
    post = codegen.count_ops(*ex['fin'])[0] + (codegen.count_ops(*ex['coords'])[0] if ex['coords'] else 0)
    return {'fused': codegen.count_ops(*ex['fused'])[0], 'pre': codegen.count_ops(*ex['prim'])[0],
            'acc': len(ex['prim'][1]), 'post': post, 'npure': sum((2*x+1)*(2*y+1) for x in vLA for y in vLB),
            'choice': (k.fused_choice, k.tiled_choice), 'candidates': k.info}

def pure_total(c, n):
    return c['fused'] if n == 1 else n * c['pre'] + (n - 1) * c['acc'] + c['post']

def pure_table(kernels, nprims=(1, 2, 10), json_out=None, **kw):
    import json
    rows = []
    print(f"{'pair':<16}{'outputs':>10}  " + "".join(f"{'n=' + str(n) + ' cart/pure':>22}" for n in nprims) +
          "   pure: one primitive | per primitive + accumulated + after; frame/method (one primitive; tiled)")
    for _, A, B, sc in kernels:
        c, p = cart_costs(A, B, sc), pure_costs(A, B, sc, **kw)
        nci = c['vrr'][1]
        cells = []
        for n in nprims:
            ct, pt = cart_total(c, n), pure_total(p, n)
            cells.append(f"{ct:>8} / {pt:<6} {pt / ct:4.2f}")
        name = f"{A}|{B}" + (" same" if sc else "")
        (ff, fm), (tf, tm) = p['choice']
        print(f"{name:<16}{nci:>4} / {p['npure']:<4} " + "".join(f"{x:>22}" for x in cells) +
              f"   {p['fused']} | {p['pre']} + {p['acc']} + {p['post']}; {ff}/{fm}; {tf}/{tm}", flush=True)
        rows.append({'pair': f"{A}|{B}", 'same_center': sc, 'cart': c, 'pure': {k: v for k, v in p.items() if k != 'candidates'},
                     'candidates': {f"{f}/{m}": v for (f, m), v in p['candidates'].items()},
                     'totals': {n: (cart_total(c, n), pure_total(p, n)) for n in nprims}})
    if json_out:
        with open(json_out, "w") as f:
            json.dump(rows, f, indent=1, default=str)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kernels", default="VRR:D:P:0,VRR:D:D:0,VRR:F:D:0,VRR:F:F:0,VRR:G:F:0,HRR:F:F:0,HRR:G:F:0,VRR:D:D:1,VRR:F:F:1")
    ap.add_argument("--methods", default="dag,hgp,auto", help="comma list from cse,dag,hgp,shg,auto,path (auto + path_search)")
    ap.add_argument("--pure", action="store_true", help="PURE kernels vs the cheaper round 4 Cartesian kernel (pairs "
                    "LA >= LB, LA + LB <= --lmax, different and same center, unless --kernels PURE:A:B:sc,...)")
    ap.add_argument("--lmax", type=int, default=8)
    ap.add_argument("--json", default=None, help="--pure: also write the counts to this file")
    ap.add_argument("--frame", default="auto")
    ap.add_argument("--method", default="auto")
    args = ap.parse_args()
    if args.pure:
        SH = "SPDFGHIJKLMNO"
        if "PURE" in args.kernels:
            kernels = parse_kernels(args.kernels)
        else:
            kernels = [("PURE", SH[a], SH[L - a], sc) for sc in (False, True) for L in range(1, args.lmax + 1)
                       for a in range(L, -1, -1) if a >= L - a]
        pure_table(kernels, json_out=args.json, frame=args.frame, method=args.method)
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
