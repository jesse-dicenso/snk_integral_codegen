#
#   Tables of the grid suite's results (average.csv of bench/grid_suite.py):
#   one PNG per nprim, rows (LA|LB), four groups of columns (different /
#   same center, FP64 / FP32) with one column per kernel type (EXPERIMENTAL, see bench/README.md).
#
#   python bench/grid_table.py                                   every gb*/average.csv of the default results
#   python bench/grid_table.py path/to/average.csv [...]         the given files; PNGs go next to each file
#
#   Cells: mean +- standard deviation of the integrals per second; shading: within each row and group, from
#   the slowest to the fastest kernel; gray "NI": no such kernel. Bold: the fastest kernel.
#

import argparse
import glob
import io
import os

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from PIL import Image

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = [("ORIG_VRR", "orig. VRR"), ("ORIG_HRR", "orig. HRR"), ("PREV_VRR", "prev. VRR"), ("PREV_HRR", "prev. HRR"),
        ("VRR", "VRR"), ("HRR", "HRR")]
KERNELS = {"different": BASE + [("FR", "FR")], "same": BASE}
GROUPS = [("different", "FP64", "Greens"), ("different", "FP32", "Blues"), ("same", "FP64", "Oranges"), ("same", "FP32", "Purples")]

def truncated_cmap(name):
    return LinearSegmentedColormap.from_list(f"Truncated_{name}", plt.get_cmap(name)(np.linspace(0.05, 0.4, 100)))

def fmt(mean, sd):
    s = f"{mean:.1e}" + ("" if pd.isna(sd) else f" ± {sd:.0e}")
    return s.replace("e+0", "e").replace("e+", "e")

def pivot(df, nprim):
    """(mean, sd): rows (LA|LB) in file order, columns (center, precision, kernel)"""
    d = df[df.nprim == nprim].copy()
    d["pair"] = "(" + d.LA + "|" + d.LB + ")"
    order = list(dict.fromkeys(d[d.center == "same"].pair))
    order += [p for p in dict.fromkeys(d.pair) if p not in order]
    cols = pd.MultiIndex.from_tuples([(c, p, k) for c, p, _ in GROUPS for k, _ in KERNELS[c]])
    return tuple(d.pivot(index="pair", columns=["center", "precision", "kernel"], values=v).reindex(index=order, columns=cols)
                 for v in ("integrals_per_second_mean", "integrals_per_second_sd"))

def draw(mean, sd, title, path, dpi):
    W, W0, H = 1.2, 0.85, 0.24                      # cell width, index width, row height (inches)
    nr = len(mean)
    width, height = W0 + W * mean.shape[1], H * (nr + 4.4)
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width); ax.set_ylim(height, 0); ax.axis("off")
    ax.text(0.1, 0.6 * H, title, va="center", fontsize=11, weight="bold")
    top = 1.2 * H
    x0 = W0
    for center, prec, cmap_name in GROUPS:
        cmap, nk = truncated_cmap(cmap_name), len(KERNELS[center])
        ax.add_patch(Rectangle((x0, top), nk * W, H, color=cmap(0.6), lw=0))
        ax.text(x0 + nk * W / 2, top + H / 2, f"{center} center, {prec}", ha="center", va="center", fontsize=10, weight="bold")
        for j, (_, label) in enumerate(KERNELS[center]):
            ax.text(x0 + (j + 0.5) * W, top + 1.5 * H, label, ha="center", va="center", fontsize=9, weight="bold")
        for i in range(nr):
            y = top + (2 + i) * H
            v = np.array([mean.iloc[i][(center, prec, k)] for k, _ in KERNELS[center]], dtype=float)
            s = [sd.iloc[i][(center, prec, k)] for k, _ in KERNELS[center]]
            ok = ~np.isnan(v)
            best = int(np.nanargmax(v)) if ok.any() else -1
            for j in range(nk):
                if ok[j]:
                    lo, hi = np.nanmin(v), np.nanmax(v)
                    color = cmap((v[j] - lo) / (hi - lo) if hi > lo else 0.0)
                else:
                    color = "lightgray"
                ax.add_patch(Rectangle((x0 + j * W, y), W, H, facecolor=color, edgecolor="white", lw=0.4))
                ax.text(x0 + (j + 0.5) * W, y + H / 2, fmt(v[j], s[j]) if ok[j] else "NI", ha="center", va="center", fontsize=8.5,
                        weight="bold" if j == best else "normal")
        ax.plot([x0, x0], [top, top + (2 + nr) * H], color="black", lw=0.8)
        x0 += nk * W
    for i, p in enumerate(mean.index):
        ax.text(W0 / 2, top + (2.5 + i) * H, p, ha="center", va="center", fontsize=9, weight="bold")
    ax.plot([0, width], [top + 2 * H] * 2, color="black", lw=0.8)
    ax.text(0.1, top + (2.6 + nr) * H, "Integrals per second, mean ± standard deviation. FR: frame rotation (different centers); "
            "prev.: the generator before round 2 of frame_rotation. Bold: fastest kernel. NI: no such kernel.",
            va="center", fontsize=8.5)
    buf = io.BytesIO()
    fig.savefig(buf, dpi=dpi)
    plt.close(fig)
    Image.open(buf).convert("RGB").quantize(256, dither=Image.Dither.NONE).save(path, optimize=True)     # palette: much smaller files

def main():
    ap = argparse.ArgumentParser(description="Tables of the grid suite's results (see the top of this file)")
    ap.add_argument("files", nargs="*", help="average.csv files (default: every gb* one under bench/results/zen5/simplified)")
    ap.add_argument("--dpi", type=int, default=200)
    args = ap.parse_args()
    files = args.files or sorted(glob.glob(os.path.join(BENCH_DIR, "results", "zen5", "simplified", "gb*", "average.csv")))
    for f in files:
        df = pd.read_csv(f)
        df["kernel"] = df.kernel.str.replace("HRR_FR", "FR")        # their name up to the results of round 2
        gb = os.path.basename(os.path.dirname(os.path.abspath(f))).replace("gb", "")
        for nprim in sorted(df.nprim.unique()):
            mean, sd = pivot(df, nprim)
            out = os.path.join(os.path.dirname(os.path.abspath(f)), f"ips_{nprim}prim.png")
            draw(mean, sd, f"nprim = {nprim}, batches of {gb} grid points", out, args.dpi)
            print(out)

if __name__ == "__main__":
    main()
