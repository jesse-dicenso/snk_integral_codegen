#
#   Summarize bench/sweep.py results of PURE kernels (round 5, EXPERIMENTAL, see bench/README.md)
#
#   python bench/pure_summarize.py results_g++-*.tsv[.gz] [--ops counts.json] [--ghz 4.2] [--detail]
#
#   Every PURE binary times the PURE variants and the Cartesian VRR / HRR kernels of the same pair
#   (sweep.py --cart-variants, named '<variant>:VRR' / ':HRR'), interleaved in one process.
#   Speedup = time of the faster Cartesian kernel (as the host's timing-based choice between VRR and
#   HRR kernels would pick) / time of the PURE kernel, means over the repeats (uncertainty from both
#   standard deviations). Throughput (--ops, from bench/opcount.py --pure --json): operations per
#   grid point / time, as % of the FMA peak (2 FMAs x 2 operations x SIMD lanes x --ghz; AVX-512:
#   8 lanes double, 16 float), the same definition as rounds 2 and 3.
#

import argparse
import collections
import json

from summarize import gmean, load, speedup

def pair_of(kernel):
    parts = kernel.split("_")
    return f"{parts[1]}|{parts[2]}", kernel.endswith("SAMECENTER")

def collect(rows, cart_variant):
    """{(pair, same, type, nprim, gb): {'pure variant': row, ..., 'VRR': row, 'HRR': row}}"""
    out = collections.defaultdict(dict)
    for r in rows:
        if not r["kernel"].startswith("PURE_"):
            continue
        pair, sc = pair_of(r["kernel"])
        key = (pair, sc, r["type"], r["nprim"], r["gb"])
        v = r["variant"]
        if ":" in v:
            cv, kind = v.split(":")
            if cv == cart_variant:
                out[key][kind] = r
        else:
            out[key][v] = r
    return out

def best_cart(d):
    cands = [d[k] for k in ("VRR", "HRR") if k in d]
    return min(cands, key=lambda r: r["t"]) if cands else None

def order_key(pair):
    S = "SPDFGHIJK"
    a, b = pair.split("|")
    return (S.index(a) + S.index(b), -S.index(a))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results", nargs="+")
    ap.add_argument("--cart-variant", default="ng")
    ap.add_argument("--variants", default=None, help="PURE variants to report (default: all found)")
    ap.add_argument("--ops", default=None, help="bench/opcount.py --pure --json output (throughput)")
    ap.add_argument("--ghz", type=float, default=4.2)
    ap.add_argument("--lanes", default="double:8,float:16")
    ap.add_argument("--detail", action="store_true", help="per-pair tables")
    ap.add_argument("--median", action="store_true", help="median instead of mean over the repeats")
    args = ap.parse_args()
    ops = {}
    if args.ops:
        for r in json.load(open(args.ops)):
            ops[(r["pair"], r["same_center"])] = r
    lanes = {k: int(v) for k, v in (x.split(":") for x in args.lanes.split(","))}
    for path in args.results:
        rows = load(path, args.median)
        data = collect(rows, args.cart_variant)
        variants = args.variants.split(",") if args.variants else sorted({v for d in data.values() for v in d if v not in ("VRR", "HRR")})
        print(f"## {path}\n")
        # geometric means
        print("Speedup of the PURE kernel over the faster Cartesian kernel (VRR or HRR), geometric mean "
              "[min .. max] over the pairs:\n")
        nprims = sorted({k[3] for k in data})
        print("| kernels | variant | gb | precision | " + " | ".join(f"nprim = {n}" for n in nprims) + " |")
        print("| --- | --- | --- | --- | " + " | ".join("---" for _ in nprims) + " |")
        for sc in (False, True):
            for v in variants:
                for gb in sorted({k[4] for k in data}):
                    for T in ("double", "float"):
                        cells = []
                        for n in nprims:
                            sp = []
                            for key, d in data.items():
                                if key[1] == sc and key[2] == T and key[3] == n and key[4] == gb and v in d and best_cart(d):
                                    sp.append(best_cart(d)["t"] / d[v]["t"])
                            cells.append(f"{gmean(sp):.2f} [{min(sp):.2f} .. {max(sp):.2f}]" if sp else "-")
                        if any(c != "-" for c in cells):
                            print(f"| {'same center' if sc else 'different centers'} | {v} | {gb} | {T} | " + " | ".join(cells) + " |")
        print()
        if args.detail:
            for sc in (False, True):
                for T in ("double", "float"):
                    print(f"\n### {'Same center' if sc else 'Different centers'}, {T}: ns per grid point (mean ± sd over the repeats)\n")
                    hdr = "| pair | nprim | Cartesian VRR | Cartesian HRR | " + " | ".join(f"{v}" for v in variants) + \
                          " | speedup (" + variants[0] + ") |"
                    if ops:
                        hdr += " ops per point, Cartesian / pure | % of peak, Cartesian / pure |"
                    print(hdr)
                    print("|" + " --- |" * (hdr.count("|") - 1))
                    keys = sorted((k for k in data if k[1] == sc and k[2] == T), key=lambda k: (order_key(k[0]), k[3], k[4]))
                    for key in keys:
                        d = data[key]
                        pts = lambda r: r["points"]
                        f = lambda r: f"{r['t'] / pts(r):.2f} ± {r['sd'] / pts(r):.2f}" if r else "-"
                        bc = best_cart(d)
                        cells = [f(d.get("VRR")), f(d.get("HRR"))] + [f(d.get(v)) for v in variants]
                        s = speedup(bc, d[variants[0]]) if (bc and variants[0] in d) else None
                        sps = f"{s[0]:.2f} ± {s[1]:.2f}" if s and s[1] is not None else (f"{s[0]:.2f}" if s else "-")
                        line = f"| {key[0].replace('|', chr(92) + '|')} | {key[3]} | " + " | ".join(cells) + f" | {sps} |"
                        if ops and (key[0], sc) in ops and bc and variants[0] in d:
                            o = ops[(key[0], sc)]["totals"]
                            co, po = o.get(str(key[3]), o.get(key[3], (None, None)))
                            peak = 2 * 2 * lanes[T] * args.ghz            # G op/s
                            gc = co / (bc["t"] / bc["points"])            # ops/ns = G op/s
                            gp = po / (d[variants[0]]["t"] / d[variants[0]]["points"])
                            line += f" {co} / {po} | {100 * gc / peak:.0f}% / {100 * gp / peak:.0f}% |"
                        print(line)
        # accuracy
        print("\nAccuracy (max |error| / max |reference| over one batch; consistent random inputs / physical inputs), "
              "worst over nprim:\n")
        acc = collections.defaultdict(lambda: [0.0, 0.0])
        for key, d in data.items():
            for v, r in d.items():
                a = acc[(key[0], key[1], key[2], v)]
                a[0], a[1] = max(a[0], r["relerr"]), max(a[1], r["relerr_phys"])
        names = variants[:1] + ["VRR", "HRR"]
        print("| pair | center | precision | " + " | ".join(names) + " |")
        print("| --- | --- | --- | " + " | ".join("---" for _ in names) + " |")
        for (pair, sc, T) in sorted({k[:3] for k in acc}, key=lambda k: (k[1], order_key(k[0]), k[2])):
            cells = []
            for v in names:
                a = acc.get((pair, sc, T, v))
                cells.append(f"{a[0]:.1e} / {a[1]:.1e}" if a else "-")
            print(f"| {pair.replace('|', chr(92) + '|')} | {'same' if sc else 'diff'} | {T} | " + " | ".join(cells) + " |")
        print()

if __name__ == "__main__":
    main()
