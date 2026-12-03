"""Batch-size study (round 5): ns per grid point vs gb_size per kernel kind, relative to gb = 128.
python bench/results/zen5/round5/gbscan/analyze.py [g++|clang++]   (from the repository root)"""
import collections, glob, os, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", ".."))
from summarize import load, gmean
CXX = sys.argv[1] if len(sys.argv) > 1 else "g++"
files = sorted(glob.glob(os.path.join(HERE, f"scan_{CXX}_*.tsv.gz")), key=lambda f: int(re.search(r"_(\d+)\.tsv", f).group(1)))
data = {}       # (kind, pair, sc, T, nprim) -> {gb: ns/pt}
for f in files:
    gb = int(re.search(r"_(\d+)\.tsv", f).group(1))
    for r in load(f):
        parts = r["kernel"].split("_")
        pair, sc = f"{parts[1]}|{parts[2]}", r["kernel"].endswith("SAMECENTER")
        kind = r["variant"]                       # pure, ng:VRR, ng:HRR, orig:VRR, orig:HRR
        data.setdefault((kind, pair, sc, r["type"], r["nprim"]), {})[gb] = r["t"] / r["points"]
gbs = sorted({g for d in data.values() for g in d})
kinds = ["pure", "ng:VRR", "ng:HRR", "orig:VRR", "orig:HRR"]
print("geometric mean over the 10 pairs of time per point relative to gb = 128 (lower is better)\n")
print(f"{'kernels':<28}" + "".join(f"{g:>7}" for g in gbs))
for sc in (False, True):
    for T in ("double", "float"):
        for n in (1, 2, 10):
            for k in kinds:
                rows = [d for (kk, p, s, t, nn), d in data.items() if kk == k and s == sc and t == T and nn == n and len(d) == len(gbs)]
                if not rows:
                    continue
                rel = [gmean([d[g] / d[128] for d in rows]) for g in gbs]
                best = gbs[min(range(len(gbs)), key=lambda i: rel[i])]
                print(f"{('same ' if sc else 'diff ') + T[0] + ' n' + str(n) + ' ' + k:<28}" + "".join(f"{x:7.3f}" for x in rel) + f"   best {best}")
        print()
# per-call overhead: fit t_call = a + b gb over gb >= 96 (nprim = 1)
print("per-call overhead a (ns) and per-point cost b (ns) from t_call = a + b*gb, nprim = 1, double, gb in 96..256 except powers of two")
for sc in (False, True):
    for k in kinds:
        for (kk, p, s, t, nn), d in sorted(data.items()):
            if kk != k or s != sc or t != "double" or nn != 1:
                continue
            xs = [g for g in d if g >= 96 and g not in (128, 256)]
            if len(xs) < 3:
                continue
            ys = [d[g] * g for g in xs]
            mx, my = statistics.fmean(xs), statistics.fmean(ys)
            b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
            a = my - b * mx
            print(f"  {'same' if sc else 'diff'} {k:<9} {p:<5} a = {a:7.1f} ns  b = {b:6.2f} ns/pt  (a / (128 b) = {a / (128 * b):.2f})")

print("\noverall geometric means of time per point relative to gb = 128 (all 10 pairs, nprim 1/2/10):")
groups = {"round 4 Cartesian (VRR + HRR)": ["ng:VRR", "ng:HRR"], "original (VRR + HRR)": ["orig:VRR", "orig:HRR"], "PURE": ["pure"]}
print(f"{'':<46}" + "".join(f"{g:>7}" for g in gbs))
for sc in (False, True):
    for T in ("double", "float"):
        for name, ks in groups.items():
            rows = [d for (kk, p, s, t, nn), d in data.items() if kk in ks and s == sc and t == T and len(d) == len(gbs)]
            print(f"{('same ' if sc else 'diff ') + T + ' ' + name:<46}" + "".join(f"{gmean([d[g] / d[128] for d in rows]):7.3f}" for g in gbs))
        # host choice: fastest of PURE, ng:VRR, ng:HRR per case, at each gb (relative to the same at 128)
        best = collections.defaultdict(dict)
        for (kk, p, s, t, nn), d in data.items():
            if s == sc and t == T and kk in ("pure", "ng:VRR", "ng:HRR") and len(d) == len(gbs):
                for g in gbs:
                    best[(p, nn)][g] = min(best[(p, nn)].get(g, 1e30), d[g])
        print(f"{('same ' if sc else 'diff ') + T + ' fastest of PURE / VRR / HRR':<46}" + "".join(f"{gmean([b[g] / b[128] for b in best.values()]):7.3f}" for g in gbs))
for T in ("double", "float"):
    rows = [d for (kk, p, s, t, nn), d in data.items() if kk in ("pure", "ng:VRR", "ng:HRR") and t == T and len(d) == len(gbs)]
    print(f"{'ALL ' + T + ' (PURE + round 4, both centers)':<46}" + "".join(f"{gmean([d[g] / d[128] for d in rows]):7.3f}" for g in gbs))
