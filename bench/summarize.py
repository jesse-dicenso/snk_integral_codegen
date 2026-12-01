#
#   Summarize bench/sweep.py results (EXPERIMENTAL, see bench/README.md)
#
#   python bench/summarize.py results_g++-*.tsv[.gz] [--baseline orig] [--detail] [--best]
#
#   Timing = mean over the repeats (sweep.py --repeats) of the time for all --points grid points,
#   with the sample standard deviation. Speedup = baseline mean / variant mean for the same kernel,
#   precision and nprim; its uncertainty combines both relative standard deviations.
#   Groups: VRR / VRR same-center / HRR / HRR same-center; geometric mean, min and max per group
#   and per LA + LB. Accuracy: max |error| / max |reference| over all kernels (random and physical
#   inputs, one batch), and every kernel where a variant is more than 10x (and above 1e-14 / 1e-6)
#   less accurate than the baseline.
#   (Also reads the older single-batch format: median over layouts of the fastest round, no sd.)
#   The S|S kernels are left out by default (--exclude).
#

import argparse
import collections
import gzip
import math
import statistics

SHELLS = "SPDFGHIJK"

def _open(path):
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path)

def load(path, use_median=False):
    """rows, one per (kernel, type, nprim, gb, variant): 't' mean (or median) time (ns), 'sd' standard
    deviation (None for the old format), 'n' number of repeats, 'points' grid points per timing"""
    raw, header = collections.defaultdict(list), None
    with _open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if header is None:
                header = parts
                continue
            r = dict(zip(header, parts))
            for k in ("ns_total", "ns_min", "ns_median", "relerr", "relerr_phys"):
                if k in r:
                    r[k] = float(r[k])
            r["nprim"], r["gb"] = int(r["nprim"]), int(r["gb"])
            raw[(r["kernel"], r["type"], r["nprim"], r["gb"], r["variant"])].append(r)
    rows = []
    for key, rs in raw.items():
        r = dict(rs[0])
        if "ns_total" in r:
            ts = [x["ns_total"] for x in rs]
            r["t"] = statistics.median(ts) if use_median else statistics.fmean(ts)
            r["sd"] = statistics.stdev(ts) if len(ts) > 1 else 0.0
            r["points"] = int(r["points"])
        else:                                   # old format: per-call time of one batch
            ts = sorted(x["ns_min"] for x in rs)
            r["t"] = statistics.median(ts)
            r["sd"] = None
            r["points"] = r["gb"]
        r["n"] = len(rs)
        for k in ("relerr", "relerr_phys"):
            if k in r:
                r[k] = max(x[k] for x in rs)
        rows.append(r)
    return rows

def kernel_info(name):
    parts = name.split("_")
    kind, A, B = parts[0], parts[1], parts[2]
    sc = name.endswith("SAMECENTER")
    return kind, A, B, sc, SHELLS.index(A) + SHELLS.index(B)

def group_of(name):
    kind, _, _, sc, _ = kernel_info(name)
    return kind + (" same-center" if sc else "")

def gmean(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))

def speedup(b, v):
    """(speedup, standard deviation or None)"""
    s = b["t"] / v["t"]
    if b["sd"] is None or v["sd"] is None:
        return s, None
    return s, s * math.hypot(b["sd"] / b["t"], v["sd"] / v["t"])

def fmt_time(r):
    """mean +- sd in us (new format: per timing of all points) or ns (old format: per call)"""
    if r["sd"] is None:
        return f"{r['t']:.0f} ns"
    return f"{r['t'] / 1e3:.1f} ± {r['sd'] / 1e3:.1f}"

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results", nargs="+")
    ap.add_argument("--baseline", default="orig")
    ap.add_argument("--detail", action="store_true", help="per-kernel tables: mean +- sd of every variant, speedups")
    ap.add_argument("--best", action="store_true", help="fastest variant(s) per kernel and configuration")
    ap.add_argument("--median", action="store_true", help="median over the repeats instead of the mean (robust to one bad layout)")
    ap.add_argument("--exclude", default="VRR_S_S,VRR_S_S_SAMECENTER",
                    help="kernels left out of every table (default: the S|S kernels, which contain no recurrence, only a "
                         "sum of Boys values over primitives); '' for none")
    args = ap.parse_args()
    excluded = set(filter(None, args.exclude.split(",")))

    for path in args.results:
        rows = [r for r in load(path, args.median) if r["kernel"] not in excluded]
        with _open(path) as f:
            print(f"## {f.readline().lstrip('# ').strip()}\n")
        if excluded:
            print(f"Excluded kernels: {', '.join(sorted(excluded))}.\n")
        by = {(r["kernel"], r["type"], r["nprim"], r["gb"], r["variant"]): r for r in rows}
        variants = [v for v in dict.fromkeys(r["variant"] for r in rows) if v != args.baseline]
        allv = [args.baseline] + variants
        configs = sorted({(r["type"], r["nprim"], r["gb"]) for r in rows}, key=lambda c: (c[0] != "double", c[1], c[2]))
        kernels = list(dict.fromkeys(r["kernel"] for r in rows))
        groups = ["VRR", "VRR same-center", "HRR", "HRR same-center"]
        new_format = rows[0]["sd"] is not None

        if new_format:
            pts = rows[0]["points"]
            stat = "median" if args.median else "mean"
            print(f"Times: {stat} ± sample standard deviation over {rows[0]['n']} repeats, us for {pts} grid points "
                  f"({pts // rows[0]['gb']} kernel calls of {rows[0]['gb']} points).\n")
            print("Precision: median (max) relative standard deviation of the timings over all kernels\n")
            print("| variant | " + " | ".join(f"{t} n={n}" for t, n, g in configs) + " |")
            print("|" + " --- |" * (len(configs) + 1))
            for v in allv:
                cells = []
                for t, n, g in configs:
                    cv = [by[(k, t, n, g, v)]["sd"] / by[(k, t, n, g, v)]["t"] for k in kernels if (k, t, n, g, v) in by]
                    cells.append(f"{100 * statistics.median(cv):.2f}% ({100 * max(cv):.1f}%)")
                print(f"| {v} | " + " | ".join(cells) + " |")
            print()

        for v in variants:
            print(f"### {v} vs {args.baseline}: speedup (geometric mean [min .. max])\n")
            print("| group | " + " | ".join(f"{t} n={n}" for t, n, g in configs) + " |")
            print("|" + " --- |" * (len(configs) + 1))
            for grp in groups + ["all"]:
                cells = []
                for t, n, g in configs:
                    sp = [(by[(k, t, n, g, args.baseline)]["t"] / by[(k, t, n, g, v)]["t"], k)
                          for k in kernels if (grp == "all" or group_of(k) == grp) and (k, t, n, g, v) in by]
                    if not sp:
                        cells.append("")
                        continue
                    cells.append(f"{gmean([s for s, _ in sp]):.2f} [{min(sp)[0]:.2f} .. {max(sp)[0]:.2f}]")
                print(f"| {grp} | " + " | ".join(cells) + " |")
            print()
            print(f"#### {v} vs {args.baseline} by LA+LB (geometric mean over kernels with that LA+LB)\n")
            print("| group | config | " + " | ".join(str(L) for L in range(9)) + " |")
            print("|" + " --- |" * 11)
            for grp in groups:
                for t, n, g in configs:
                    cells = []
                    for L in range(9):
                        sp = [by[(k, t, n, g, args.baseline)]["t"] / by[(k, t, n, g, v)]["t"]
                              for k in kernels if group_of(k) == grp and kernel_info(k)[4] == L and (k, t, n, g, v) in by]
                        cells.append(f"{gmean(sp):.2f}" if sp else "")
                    print(f"| {grp} | {t} n={n} | " + " | ".join(cells) + " |")
            print()

        # accuracy
        print("### Accuracy: max over kernels of max|err| / max|ref| (long double reference, one batch)\n")
        print("| variant | double random | double physical | float random | float physical |")
        print("| --- | --- | --- | --- | --- |")
        for v in allv:
            cells = []
            for t in ("double", "float"):
                for col in ("relerr", "relerr_phys"):
                    rs = [r for r in rows if r["variant"] == v and r["type"] == t and col in r]
                    worst = max(rs, key=lambda r: r[col]) if rs else None
                    cells.append(f"{worst[col]:.1e} ({worst['kernel']})" if worst else "n/a")
            print(f"| {v} | " + " | ".join(cells) + " |")
        print()
        flagged = []
        for (k, t, n, g, v), r in by.items():
            if v == args.baseline:
                continue
            b = by[(k, t, n, g, args.baseline)]
            floor = 1e-14 if t == "double" else 1e-6
            for col in ("relerr", "relerr_phys"):
                if col in r and r[col] > 10 * b[col] and r[col] > floor:
                    flagged.append(f"{k} {t} nprim={n} {v}: {col} {r[col]:.1e} vs {b[col]:.1e}")
        print(f"Kernels more than 10x less accurate than {args.baseline} (and above 1e-14 double / 1e-6 float): "
              + (str(len(flagged)) if flagged else "none"))
        for x in flagged[:40]:
            print("  " + x)
        print()

        if args.best:
            print(f"### Fastest variant per kernel (time relative to {args.baseline}; ties within 3% listed)\n")
            print("| kernel | " + " | ".join(f"{t} n={n}" for t, n, g in configs) + " |")
            print("|" + " --- |" * (len(configs) + 1))
            for k in sorted(kernels, key=lambda k: (group_of(k), kernel_info(k)[4], k)):
                cells = []
                for t, n, g in configs:
                    cand = [(by[(k, t, n, g, v)]["t"], v) for v in allv if (k, t, n, g, v) in by]
                    best = min(cand)[0]
                    base = by[(k, t, n, g, args.baseline)]["t"]
                    cells.append(", ".join(v for ns, v in sorted(cand) if ns <= 1.03 * best) + f" ({base / best:.2f}x)")
                print(f"| {k} | " + " | ".join(cells) + " |")
            print()

        if args.detail:
            unit = f"us for {rows[0]['points']} points, mean ± sd" if new_format else "ns per call"
            for t, n, g in configs:
                print(f"### Per kernel: {t}, nprim = {n} ({unit}; speedup vs {args.baseline} ± sd)\n")
                print("| kernel | " + " | ".join(allv) + " | " + " | ".join(f"speedup {v}" for v in variants) + " |")
                print("|" + " --- |" * (1 + len(allv) + len(variants)))
                for k in sorted(kernels, key=lambda k: (group_of(k), kernel_info(k)[4], k)):
                    if (k, t, n, g, args.baseline) not in by:
                        continue
                    b = by[(k, t, n, g, args.baseline)]
                    cells = [fmt_time(by[(k, t, n, g, v)]) if (k, t, n, g, v) in by else "" for v in allv]
                    for v in variants:
                        if (k, t, n, g, v) in by:
                            s, sd = speedup(b, by[(k, t, n, g, v)])
                            cells.append(f"{s:.2f}" + (f" ± {sd:.2f}" if sd is not None else ""))
                        else:
                            cells.append("")
                    print(f"| {k} | " + " | ".join(cells) + " |")
                print()

if __name__ == "__main__":
    main()
