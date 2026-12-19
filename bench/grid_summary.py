#
#   Markdown tables of the grid suite's results (average.csv of bench/grid_suite.py; EXPERIMENTAL, see
#   bench/README.md).
#
#   python bench/grid_summary.py [--gb 192] [--results bench/results/zen5/simplified] [--pairs]
#   python bench/grid_summary.py --methods [--results bench/results/zen5/simplified/methods] [--gb 192]
#
#   Main set (--types main): per case (LA, LB, nprim, precision, center) OS = the faster of VRR and HRR, BEST = the
#   fastest of VRR, HRR, FR, PREV = the faster of PREV_VRR / PREV_HRR (the generator before round 2 of
#   frame_rotation), ORIG = the faster original kernel. Methods set (--types methods): every kernel type with one
#   generator option forced against the default ('auto') kernel. Ratios are speeds (integrals per second); geometric
#   means over the pairs; "wins" counts the cases where a kernel is the fastest.
#

import argparse
import collections
import csv
import math
import os

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))
FINAL = ("VRR", "HRR", "FR")
KINDS = {"different": ["ORIG_VRR", "ORIG_HRR", "PREV_VRR", "PREV_HRR", "VRR", "HRR", "FR"],
         "same": ["ORIG_VRR", "ORIG_HRR", "PREV_VRR", "PREV_HRR", "VRR", "HRR"]}
# methods set: default kernel type -> {forced variant: label}
VARIANTS = {"VRR": {"VRR_CSE": "method cse", "VRR_DAG": "method dag", "VRR_HGP": "method hgp",
                    "VRR_END": "store_order end", "VRR_GREEDY": "store_order greedy"},
            "HRR": {"HRR_CSE": "method cse", "HRR_DAG": "method dag", "HRR_STEP_CSE": "hrr_method cse",
                    "HRR_STEP_DAG": "hrr_method dag", "HRR_END": "store_order end", "HRR_GREEDY": "store_order greedy"},
            "FR": {"FR_END": "store_order end", "FR_GREEDY": "store_order greedy"}}

def load(path):
    """{(LA, LB, nprim, precision, center): {kernel: (mean, sd)}}, pairs in file order (the FR kernels were called
    HRR_FR up to the results of round 2)"""
    d, order = collections.defaultdict(dict), []
    with open(path) as f:
        for r in csv.DictReader(f):
            key = (r["LA"], r["LB"], int(r["nprim"]), r["precision"], r["center"])
            d[key][r["kernel"].replace("HRR_FR", "FR")] = (float(r["integrals_per_second_mean"]), float(r["integrals_per_second_sd"]))
            if (r["LA"], r["LB"], r["center"]) not in order:
                order.append((r["LA"], r["LB"], r["center"]))
    return d, order

def best(ks, names):
    c = [(ks[n][0], n) for n in names if n in ks]
    return max(c) if c else (None, None)

def gmean(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else float("nan")

def f_range(xs):
    return f"{gmean(xs):.2f} [{min(xs):.2f} .. {max(xs):.2f}]" if xs else "–"

def summary(d, order):
    out = []
    for center in ("different", "same"):
        first = "FR / OS" if center == "different" else "HRR / VRR"
        out.append(f"\n**{center} centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)\n")
        out.append(f"| nprim | precision | {first} | VRR / PREV_VRR | HRR / PREV_HRR | BEST / PREV | BEST / ORIG | wins |")
        out.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for n in (1, 2, 10, 30):
            for prec in ("FP64", "FP32"):
                cols, wins = [[] for _ in range(5)], collections.Counter()
                for LA, LB, c in order:
                    ks = d.get((LA, LB, n, prec, c))
                    if c != center or not ks:
                        continue
                    os_ = best(ks, ("VRR", "HRR"))[0]
                    bb = best(ks, FINAL)[0]
                    if center == "different" and "FR" in ks:
                        cols[0].append(ks["FR"][0] / os_)
                    elif center == "same" and "HRR" in ks:
                        cols[0].append(ks["HRR"][0] / ks["VRR"][0])
                    for j, (a, b) in enumerate((("VRR", "PREV_VRR"), ("HRR", "PREV_HRR")), 1):
                        if a in ks and b in ks:
                            cols[j].append(ks[a][0] / ks[b][0])
                    pv, og = best(ks, ("PREV_VRR", "PREV_HRR"))[0], best(ks, ("ORIG_VRR", "ORIG_HRR"))[0]
                    if pv:
                        cols[3].append(bb / pv)
                    if og:
                        cols[4].append(bb / og)
                    wins[best(ks, list(ks))[1]] += 1
                w = ", ".join(f"{k} {v}" for k, v in sorted(wins.items(), key=lambda t: -t[1]))
                out.append(f"| {n} | {prec} | " + " | ".join(f_range(x) for x in cols) + f" | {w} |")
    return "\n".join(out)

def pair_tables(d, order):
    """per center and nprim: rows (LA|LB), integrals per second (1e9/s) of every kernel in FP64 / FP32, fastest in bold"""
    out = []
    for center in ("different", "same"):
        for n in (1, 2, 10, 30):
            out.append(f"\n**{center} centers, nprim = {n}** (1e9 integrals/s, FP64 / FP32; bold: fastest)\n")
            out.append("| pair | " + " | ".join(KINDS[center]) + " |")
            out.append("| --- |" + " --- |" * len(KINDS[center]))
            for LA, LB, c in order:
                if c != center:
                    continue
                bests = {prec: best(d.get((LA, LB, n, prec, c), {}), KINDS[center])[1] for prec in ("FP64", "FP32")}
                cells = []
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
                out.append(f"| {LA}\\|{LB} | " + " | ".join(cells) + " |")
    return "\n".join(out)

def methods_summary(d, order):
    """per default kernel type, center and nprim: every forced option against the default ('auto') kernel, and how
    often the default is more than 10% slower than the fastest variant"""
    out = []
    for kind, variants in VARIANTS.items():
        for center in ("different", "same"):
            if kind == "FR" and center == "same":
                continue
            names = [v for v in variants if any(v in ks for (_, _, _, _, c), ks in d.items() if c == center)]
            if not names:
                continue
            out.append(f"\n**{kind}, {center} centers** (speed of the variant / the default kernel; geometric mean over the "
                       f"pairs and both precisions [min .. max]; default >10% slower: cases where the fastest variant is more "
                       f"than 1.1x the default)\n")
            out.append("| nprim | " + " | ".join(variants[v] for v in names) + " | best / default | default >10% slower |")
            out.append("| --- |" + " --- |" * (len(names) + 2))
            for n in (1, 2, 10, 30):
                cols, bestr, slow, cases = [[] for _ in names], [], 0, 0
                for LA, LB, c in order:
                    for prec in ("FP64", "FP32"):
                        ks = d.get((LA, LB, n, prec, c))
                        if c != center or not ks or kind not in ks:
                            continue
                        base = ks[kind][0]
                        for j, v in enumerate(names):
                            if v in ks:
                                cols[j].append(ks[v][0] / base)
                        b = best(ks, [kind] + names)[0] / base
                        bestr.append(b)
                        cases += 1
                        slow += b > 1.1
                out.append(f"| {n} | " + " | ".join(f_range(x) for x in cols) + f" | {f_range(bestr)} | {slow} / {cases} |")
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser(description="Markdown tables of the grid suite's results (see the top of this file)")
    ap.add_argument("--gb", default="192")
    ap.add_argument("--results", default=None, help="default: bench/results/zen5/simplified (with --methods: .../simplified/methods)")
    ap.add_argument("--pairs", action="store_true", help="also the per-pair tables")
    ap.add_argument("--methods", action="store_true", help="the methods set: forced options against the defaults")
    args = ap.parse_args()
    results = args.results or os.path.join(BENCH_DIR, "results", "zen5", "simplified", *(["methods"] if args.methods else []))
    d, order = load(os.path.join(results, f"gb{args.gb}", "average.csv"))
    if args.methods:
        print(f"### Generator options, batches of {args.gb} points\n" + methods_summary(d, order))
        return
    print(f"### Batches of {args.gb} points\n" + summary(d, order))
    if args.pairs:
        print(pair_tables(d, order))

if __name__ == "__main__":
    main()
