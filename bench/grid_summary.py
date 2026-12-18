#
#   Markdown tables of the grid suite's results (average.csv of bench/grid_suite.py; EXPERIMENTAL, see
#   bench/README.md): how the frame-rotation (different centers) and solid-harmonic (same center) kernels compare
#   with the Obara-Saika kernels of this generator and with the original generator's kernels.
#
#   python bench/grid_summary.py [--gb 192] [--results bench/results/zen5/frame_rotation] [--pairs]
#
#   Groups per case (LA, LB, nprim, precision, center): OS = the faster of VRR and HRR, ALT = the faster of
#   VRR_FR and HRR_FR (different centers) or VRR_SHG and HRR_SHG (same center), ORIG = the faster original kernel.
#   Ratios are speeds (integrals per second); geometric means over the pairs; "wins" counts the cases where a
#   kernel is the fastest of all.
#

import argparse
import collections
import csv
import math
import os

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))
ALT = {"different": ("VRR_FR", "HRR_FR"), "same": ("VRR_SHG", "HRR_SHG")}
KINDS = {"different": ["ORIG_VRR", "ORIG_HRR", "VRR", "HRR", "VRR_FR", "HRR_FR"],
         "same": ["ORIG_VRR", "ORIG_HRR", "VRR", "HRR", "VRR_SHG", "HRR_SHG"]}

def load(path):
    """{(LA, LB, nprim, precision, center): {kernel: (mean, sd)}}, pairs in file order"""
    d, order = collections.defaultdict(dict), []
    with open(path) as f:
        for r in csv.DictReader(f):
            key = (r["LA"], r["LB"], int(r["nprim"]), r["precision"], r["center"])
            d[key][r["kernel"]] = (float(r["integrals_per_second_mean"]), float(r["integrals_per_second_sd"]))
            if (r["LA"], r["LB"], r["center"]) not in order:
                order.append((r["LA"], r["LB"], r["center"]))
    return d, order

def best(ks, names):
    c = [(ks[n][0], n) for n in names if n in ks]
    return max(c) if c else (None, None)

def gmean(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else float("nan")

def summary(d, order):
    out = []
    for center in ("different", "same"):
        alt = "FR" if center == "different" else "SHG"
        out.append(f"\n**{center} centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)\n")
        out.append(f"| nprim | precision | {alt} / OS | best / OS | best / ORIG | OS / ORIG | wins |")
        out.append("| --- | --- | --- | --- | --- | --- | --- |")
        for n in (1, 2, 10, 30):
            for prec in ("FP64", "FP32"):
                r1, r2, r3, r4, wins = [], [], [], [], collections.Counter()
                for LA, LB, c in order:
                    if c != center or (LA, LB, n, prec, c) not in d:
                        continue
                    ks = d[(LA, LB, n, prec, c)]
                    os_, _ = best(ks, ("VRR", "HRR"))
                    al, _ = best(ks, ALT[c])
                    og, _ = best(ks, ("ORIG_VRR", "ORIG_HRR"))
                    bb, bn = best(ks, list(ks))
                    if None in (os_, al, og):
                        continue
                    r1.append(al / os_); r2.append(bb / os_); r3.append(bb / og); r4.append(os_ / og)
                    wins[bn] += 1
                f = lambda xs: f"{gmean(xs):.2f} [{min(xs):.2f} .. {max(xs):.2f}]"
                w = ", ".join(f"{k} {v}" for k, v in sorted(wins.items(), key=lambda t: -t[1]))
                out.append(f"| {n} | {prec} | {f(r1)} | {f(r2)} | {f(r3)} | {f(r4)} | {w} |")
    return "\n".join(out)

def pair_tables(d, order):
    """per center and nprim: rows (LA|LB), integrals per second (1e9/s) of every kernel in FP64 / FP32, fastest in bold"""
    out = []
    for center in ("different", "same"):
        for n in (1, 2, 10, 30):
            out.append(f"\n**{center} centers, nprim = {n}** (1e9 integrals/s, FP64 / FP32; bold: fastest; {'/'.join(ALT[center])}: "
                       f"{'frame rotation' if center == 'different' else 'solid-harmonic separation'})\n")
            out.append("| pair | " + " | ".join(KINDS[center]) + " | ALT / OS |")
            out.append("| --- |" + " --- |" * (len(KINDS[center]) + 1))
            for LA, LB, c in order:
                if c != center:
                    continue
                cells, ratios = [], []
                bests = {}
                for prec in ("FP64", "FP32"):
                    ks = d.get((LA, LB, n, prec, c), {})
                    bests[prec] = best(ks, list(ks))[1]
                    os_, al = best(ks, ("VRR", "HRR"))[0], best(ks, ALT[c])[0]
                    ratios.append(f"{al / os_:.2f}" if os_ and al else "-")
                for k in KINDS[center]:
                    v = []
                    for prec in ("FP64", "FP32"):
                        ks = d.get((LA, LB, n, prec, c), {})
                        if k not in ks:
                            v.append("–")
                        else:
                            s = f"{ks[k][0] / 1e9:.2f}"
                            v.append(f"**{s}**" if bests[prec] == k else s)
                    cells.append(" / ".join(v))
                out.append(f"| {LA}\\|{LB} | " + " | ".join(cells) + f" | {' / '.join(ratios)} |")
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser(description="Markdown tables of the grid suite's results (see the top of this file)")
    ap.add_argument("--gb", default="192")
    ap.add_argument("--results", default=os.path.join(BENCH_DIR, "results", "zen5", "frame_rotation"))
    ap.add_argument("--pairs", action="store_true", help="also the per-pair tables")
    args = ap.parse_args()
    d, order = load(os.path.join(args.results, f"gb{args.gb}", "average.csv"))
    print(f"### Batches of {args.gb} points\n" + summary(d, order))
    if args.pairs:
        print(pair_tables(d, order))

if __name__ == "__main__":
    main()
