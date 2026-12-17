#
#   Tables of the grid suite's results (average.csv of bench/grid_suite.py):
#   one PNG per nprim, rows (LA|LB), four groups of columns (different /
#   same center, FP64 / FP32) with one column per kernel type (EXPERIMENTAL, see bench/README.md).
#
#   python bench/grid_table.py                                   every gb*/average.csv of the default results
#   python bench/grid_table.py path/to/average.csv [...]         the given files; PNGs go next to each file
#
#   Cells: mean +- standard deviation of the integrals per second; shading: within each row and group, from
#   the slowest to the fastest kernel; gray "NI": no such kernel. Bold: the fastest kernel; italic: the
#   fastest one with cartesian outputs, where PURE is the fastest (PURE needs every shell with L > 1 pure).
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
KERNELS = [("ORIG_VRR", "orig. VRR"), ("ORIG_HRR", "orig. HRR"), ("VRR", "VRR"), ("HRR", "HRR"), ("PURE", "PURE")]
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
    cols = pd.MultiIndex.from_tuples([(c, p, k) for c, p, _ in GROUPS for k, _ in KERNELS])
    return tuple(d.pivot(index="pair", columns=["center", "precision", "kernel"], values=v).reindex(index=order, columns=cols)
                 for v in ("integrals_per_second_mean", "integrals_per_second_sd"))

def draw(mean, sd, title, path, dpi):
    W, W0, H = 1.2, 0.85, 0.24                      # cell width, index width, row height (inches)
    nr, nk = len(mean), len(KERNELS)
    width, height = W0 + W * mean.shape[1], H * (nr + 4.4)
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width); ax.set_ylim(height, 0); ax.axis("off")
    ax.text(0.1, 0.6 * H, title, va="center", fontsize=11, weight="bold")
    top = 1.2 * H
    for g, (center, prec, cmap_name) in enumerate(GROUPS):
        cmap, x0 = truncated_cmap(cmap_name), W0 + g * nk * W
        ax.add_patch(Rectangle((x0, top), nk * W, H, color=cmap(0.6), lw=0))
        ax.text(x0 + nk * W / 2, top + H / 2, f"{center} center, {prec}", ha="center", va="center", fontsize=10, weight="bold")
        for j, (_, label) in enumerate(KERNELS):
            ax.text(x0 + (j + 0.5) * W, top + 1.5 * H, label, ha="center", va="center", fontsize=9, weight="bold")
        for i in range(nr):
            y = top + (2 + i) * H
            v = np.array([mean.iloc[i][(center, prec, k)] for k, _ in KERNELS], dtype=float)
            s = [sd.iloc[i][(center, prec, k)] for k, _ in KERNELS]
            ok = ~np.isnan(v)
            best = int(np.nanargmax(v)) if ok.any() else -1
            cart = int(np.nanargmax(v[:-1])) if ok[:-1].any() else -1        # PURE is the last column
            for j in range(nk):
                if ok[j]:
                    lo, hi = np.nanmin(v), np.nanmax(v)
                    color = cmap((v[j] - lo) / (hi - lo) if hi > lo else 0.0)
                else:
                    color = "lightgray"
                ax.add_patch(Rectangle((x0 + j * W, y), W, H, facecolor=color, edgecolor="white", lw=0.4))
                ax.text(x0 + (j + 0.5) * W, y + H / 2, fmt(v[j], s[j]) if ok[j] else "NI", ha="center", va="center", fontsize=8.5,
                        weight="bold" if j == best else "normal", style="italic" if j == cart and j != best else "normal")
        ax.plot([x0, x0], [top, top + (2 + nr) * H], color="black", lw=0.8)
    for i, p in enumerate(mean.index):
        ax.text(W0 / 2, top + (2.5 + i) * H, p, ha="center", va="center", fontsize=9, weight="bold")
    ax.plot([0, width], [top + 2 * H] * 2, color="black", lw=0.8)
    ax.text(0.1, top + (2.6 + nr) * H, "Integrals per second, mean ± standard deviation; PURE is counted with the cartesian number of integrals. "
            "Bold: fastest kernel. Italic: fastest kernel with cartesian outputs, where PURE is the fastest. NI: not implemented.",
            va="center", fontsize=8.5)
    buf = io.BytesIO()
    fig.savefig(buf, dpi=dpi)
    plt.close(fig)
    Image.open(buf).convert("RGB").quantize(256, dither=Image.Dither.NONE).save(path, optimize=True)     # palette: much smaller files

def main():
    ap = argparse.ArgumentParser(description="Tables of the grid suite's results (see the top of this file)")
    ap.add_argument("files", nargs="*", help="average.csv files (default: every one under bench/results/zen5/grid_c16)")
    ap.add_argument("--dpi", type=int, default=200)
    args = ap.parse_args()
    files = args.files or sorted(glob.glob(os.path.join(BENCH_DIR, "results", "zen5", "grid_c16", "gb*", "average.csv")))
    for f in files:
        df = pd.read_csv(f)
        gb = os.path.basename(os.path.dirname(os.path.abspath(f))).replace("gb", "")
        for nprim in sorted(df.nprim.unique()):
            mean, sd = pivot(df, nprim)
            out = os.path.join(os.path.dirname(os.path.abspath(f)), f"ips_{nprim}prim.png")
            draw(mean, sd, f"nprim = {nprim}, batches of {gb} grid points", out, args.dpi)
            print(out)

if __name__ == "__main__":
    main()
