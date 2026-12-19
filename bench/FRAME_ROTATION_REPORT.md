# Frame rotation in the Cartesian kernels (branch `frame_rotation`) — EXPERIMENTAL

> Prototype branch, not to be merged. All timings on an AMD Threadripper 9960X (Zen 5), GCC 15.2.1, with the
> grid-suite protocol of the experimental branch. Do not use the generated kernels in production before
> validating them in the host code.
>
> Names since this report: `HRR_<A>_<B>_FR` is now `FR_<A>_<B>` (`generate_fr`); `snk_kernel_id()` is `get_kernel_id_opt()`.

## 1. Summary

**What was asked.** The user asked for four things:
- a new branch with only Cartesian kernels: the kernels over pure functions removed, as were the round reports and
  the generated data;
- generator code as small as possible, with the generated kernels unchanged;
- the frame rotation of round 5's PURE kernels tried inside the Cartesian VRR / HRR kernels (option
  `frame_rotation`);
- no kernel choosing its algorithm by nprim, since the host's switch chooses; then the frame-rotation kernels
  benchmarked against the others and the originals, and the switch / kernel-id generator redone with a
  frame-rotation bit in place of the PURE bit.

**What was done.**

* **Branch `frame_rotation`.** It was made from `438f261`. The PURE code, reports and results were removed, and so
  were four options that only reproduced earlier rounds: `store_order='asap'`, `tile_bytes=None`,
  `hrr_store_order` and `path_search`. The generator went from 3,952 to 1,999 lines (2,707 with the new kernels).
  All 1,080 kernel files of the defaults and 8 option settings are byte-identical to `438f261`.
* **One algorithm per kernel.** The same-center VRR kernels no longer switch between the recurrence and SHG at
  `SNK_SHG_MIN_NPRIM`. There are now four same-center kernels:
  * `VRR_*_SAMECENTER` (recurrence);
  * `HRR_*_SAMECENTER` (base integrals and a relabeling);
  * `VRR_*_SAMECENTER_SHG` (new, fused SHG);
  * `HRR_*_SAMECENTER_SHG` (the round 3 tiled SHG kernel; any LB).
* **Frame-rotation kernels** (`frame.py`). The integrals are computed in the pair frame with AB along z. Per
  primitive only a 1-D recurrence along AB is needed; the transverse expansion, the HRR along AB and the rotation
  back to the molecule's Cartesian functions come after.
  * `HRR_*_FR` sums the 1-D values in a tile and does the rest once per grid point.
  * `VRR_*_FR` does everything per primitive.
  * Both are exact (50-digit check). The back-rotation of two Cartesian indices is the fixed cost: 72 operations
    per grid point for P|P, 504 for D|D, 5,640 for G|G.

**Results** (C16 grid, 116 pairs, 608 kernels, 4 runs, 192-point batches; geometric means over the pairs, FP64 /
FP32).

| case | nprim | new kernel vs the faster of VRR / HRR of this generator | fastest kernel vs the original generator's kernels |
| --- | --- | --- | --- |
| different centers | 1 | FR 0.39 / 0.37 | 1.86 / 1.88 |
| different centers | 2 | FR 0.57 / 0.54 | 1.73 / 1.74 |
| different centers | 10 | **FR 1.41 / 1.41** (0.84 – 2.66) | 2.42 / 2.42 |
| different centers | 30 | **FR 2.04 / 2.07** (1.41 – 3.69) | 3.52 / 3.58 |
| same center | 1 | SHG 1.06 / 1.02 | 1.27 / 1.28 |
| same center | 2 | SHG 1.81 / 1.77 | 2.25 / 2.20 |
| same center | 10 | SHG 4.03 / 3.98 | 5.63 / 5.43 |
| same center | 30 | SHG 6.05 / 6.07 | 8.83 / 8.59 |

* **Different centers.**
  * HRR_FR is the fastest kernel of 39–40 of the 42 pairs at nprim = 10 and of all 42 at nprim = 30. It loses at
    nprim 1–2.
  * Timed at nprim 3, 4 and 5 (192 points), it overtakes the Obara-Saika kernels at nprim 3 for X|S and at 4–6
    for most pairs with LB ≤ 1. For LB ≥ 2 it overtakes at about LA + LB + 2, and for G|G and H|F at 13–16.
  * VRR_FR (fused) is never the fastest: the back-rotation per primitive costs more than it saves. The same holds
    at the other five batch sizes (FR / OS 1.24–1.41 at nprim = 10, 1.84–2.07 at 30).
* **Same center.**
  * HRR_SHG is the fastest from nprim = 2 on.
  * At nprim = 1 the new fused VRR_SHG wins most pairs (31 / 38 of 74), VRR the X|S-type ones.
* **Accuracy.** Every kernel passes the grid suite's check (58,368 comparisons). FR kernels are as accurate as the
  Obara-Saika HRR kernels (largest error 1.0e-14 FP64 / 4.5e-6 FP32 of the largest integral).
* **Costs.** FR kernels are larger and slower to compile (HRR_FR median 118 KB of code vs 54 KB for HRR; G|G
  about 270 s to compile vs 10 s). Generating them is fast (frame expressions: 37 s for all pairs).
* **Kernel choice.** Bit 3 of the kernel id means frame rotation (different centers) / SHG (same center).
  * Rules fitted to every measured case reached 99.5–99.7% of the best measured kernel at all six batch sizes
    (section 7.1).
  * After review, `switch_gen.py` uses simplified rules (section 7.2): kernels within 10% count as equal, and pairs
    of two contracted high-L shells count as rare. They reach 99.2% of best on the realistic cases and 98.9–99.5%
    over all cases per batch size.

## 2. What changed

### 2.1 The branch and the cleanup (commit `9a7bba8`)

`frame_rotation` was made from `experimental/codegen-optimizations` at `438f261` (history kept, so the scripts
that read the original generator `f15df00` and the round 1 reference `6443db9` from git still work).

Removed:

* the kernels over pure functions: `pure.py` (1,488 lines), `codegen.generate_pure` and its helpers, the PURE
  parts of `bench/common.py`, `sweep.py`, `regress.py`, `opcount.py`, `grid_suite.py`, `grid_harness.h`,
  `grid_table.py`, `switch_gen.py`, `main.py` and the READMEs, and `bench/pure_summarize.py`;
* the round reports `bench/ROUND2_REPORT.md` – `ROUND5_REPORT.md` and the 289 files of `bench/results/`;
* the options that only reproduced earlier rounds:

  | option | now |
  | --- | --- |
  | `store_order='asap'` | removed (`'auto'`, `'end'`, `'greedy'` remain) |
  | `tile_bytes=None` | removed, with the untiled HRR path (HRR kernels always accumulate in the on-stack tile) |
  | `hrr_store_order` | removed; the HRR step follows `store_order`, as it did by default |
  | `path_search` | removed: the plans in `paths/` are always candidates and used where cheaper; a pair without a plan keeps the recurrences (no search during generation). `pathsearch.py --search` / `--check` remain the tools that make and check the plans |
  | `method`, `hrr_method`, `greedy_min_live`, `tile_bytes` (size) | kept |
  | the VRR kernels' untiled loop for nprim < 3 | kept (the same arithmetic, only the loop order) |

Condensed:

* `recurrences.py`: the sympy `Function` classes of the unrolled recurrences (`VRR` with six near-identical
  branches, `HRR_ltr`, `HRR_rtl`) became two memoized functions that build the same expressions (checked: the
  same expression objects, and every generated kernel byte for byte).
* `codegen.py`: `kernel_file` (header, `#include`, instantiations) and `write_vrr_kernel` (the VRR kernel body,
  used by every fused kernel) are shared; the `if tile_bytes:` branches, the untiled HRR path, `max_base`, the
  `'asap'` scheduler and the PURE writer are gone.
* `bench/README.md` was rewritten as method and how-to-run notes without results (618 -> 115 lines).

Lines (generator = `codegen.py`, `codestrings.py`, `multishells.py`, `pathsearch.py`, `recurrences.py`,
`shg.py`, `pure.py` / `frame.py`):

| | 438f261 (experimental) | 9a7bba8 (cleanup) | final (with SHG split and frame rotation) |
| --- | --- | --- | --- |
| generator | 3,952 | 1,999 | 2,707 (of which `frame.py` 553) |
| `codegen.py` | 1,225 | 819 | 958 |
| `recurrences.py` | 528 | 468 | 468 |
| generator + bench scripts + `main.py` + `switch_gen.py` + READMEs | 7,520 | 4,405 | 5,370 |

### 2.2 One algorithm per kernel: Obara-Saika and SHG kernels for the same center (commit `8f6413d`)

No kernel chooses its algorithm by nprim any more (your rule); every algorithm is its own kernel and the host
chooses with the kernel id. Before, the same-center VRR kernels contained both the recurrence and the
solid-harmonic separation (SHG, round 3) and switched at `SNK_SHG_MIN_NPRIM` = 2, and the same-center HRR
kernels were SHG kernels. Now (`shg=True` replaces `method='shg'`; `SNK_SHG_MIN_NPRIM` / `shg_min_nprim` and the
fallback embedding are gone):

| kernel | algorithm |
| --- | --- |
| `VRR_A_B_SAMECENTER` | the recurrence (the cheaper of `'cse'` and `'dag'`), summed into the outputs; = the old kernel's fallback |
| `HRR_A_B_SAMECENTER` (LA, LB > 0) | the base integrals [LA+LB\|0] summed in the tile; the HRR step is a relabeling (AB = 0) |
| `VRR_A_B_SAMECENTER_SHG` (new) | per primitive the radial scalars and the angular polynomial in P − G, summed into the outputs (fused) |
| `HRR_A_B_SAMECENTER_SHG` (any LA, LB) | the radial scalars summed in the tile, the angular part once per grid point; = the old SHG kernel |

The VRR untiled loop for nprim < 3 stays inside the VRR-type kernels: it is the same arithmetic in another loop
order, not another algorithm.

### 2.3 Frame-rotation kernels (commit `8f6413d`, `frame.py`)

`generate_vrr(..., frame_rotation=True)` writes `VRR_A_B_FR`, `generate_hrr(..., frame_rotation=True)` writes
`HRR_A_B_FR` (different centers only; any LA, LB, also X|S and X|SS). The scheme is in section 3. `frame.py`
was built from round 5's `pure.py` (frame `'zy'` and the per-primitive structure `'sep'`, the parts that made the
PURE kernels fast at nprim >= 2) and adds the Cartesian back-rotation; the projection onto solid harmonics, the
other frames and structures, the Gaunt same-center form and the candidate selection are not needed. Kernel
structure:

* a struct `<kernel>_frame<T>` with the per-call scalars (the frame axes, |AB|, the entries of the rotation
  stages) and `<kernel>_setup()`, which computes them from AB in double (one `sqrt` pair per call);
* `VRR_*_FR`: the VRR kernel structure (`write_vrr_kernel`, untiled for nprim < 3 or small buffers, tiled
  otherwise), whose per-primitive body is the whole computation;
* `HRR_*_FR`: per tile of TB points, the frame coordinates of primitive 0 (three rows appended to the tile), the
  accumulation of every primitive's 1-D values, then the finish (z-HRR, transverse expansion, back-rotation)
  per point; small batches go through the padded-input path as the other tiled kernels. n·PA of primitive 0
  (`zy_pa0`) is stored in the frame struct, because the small-batch path passes every primitive's PA pointer
  offset to that primitive.

Both assume physical inputs (P − A parallel to AB, true for any primitive pair); `HRR_*_FR` also derives the
transverse offset of every primitive from primitive 0's P − G (P − G_p = P − G_0 + PA_p − PA_0).

### 2.4 Bench scripts and dispatch

* `common.py`, `regress.py`, `sweep.py`, `grid_suite.py`, `grid_table.py`, `opcount.py`: kernel kinds `VRR_FR`,
  `HRR_FR` (different centers) and `VRR_SHG`, `HRR_SHG` (same center); kernels with an HRR argument list are
  those whose name starts with HRR. `sweep.py` checks accuracy on consistent random inputs now.
* `regress.py`: 103 kernels (44 VRR / HRR with 9 settings, 59 FR / SHG with 5), nprim 1 and 3, against the
  original generator's VRR kernel of the pair.
* `opcount.py --table`: per-primitive operations, accumulated values and finish of every kernel type of every
  grid-suite pair.
* `grid_summary.py` (new): the Markdown tables of this report from `average.csv`.
* `switch_gen.py`: bit 3 of the kernel id is the second algorithm (FR for different centers, SHG for the same
  center), cases for every kind, and the id function with the rules of section 7.

## 3. The frame-rotation scheme

**The frame.** For a primitive pair with exponents a, b on centers A, B, P − A = −(b/p) AB is parallel to
AB. In the frame r' = Q r with Q = Ry(−θ) Rz(−φ) (rows e1 = (cosθ cosφ, cosθ sinφ, −sinθ), e2 = (−sinφ, cosφ,
0), e3 = n = AB/|AB|):

* AB' = (0, 0, R) with R = |AB|, and PA' = (0, 0, a_p) with a_p = n·PA_p;
* the offset t = G' − P'_p of a grid point has t_x, t_y equal for every primitive (P_p − P_0 is parallel to AB),
  and t_z = t_z,0 − (a_p − a_0).

**Per primitive** (transverse separation, as round 5's `'sep'`). For a fixed Boys variable the x and y moments
of the integrand are those of a Gaussian centered at the transverse offset, so with δ = 1/(4p)

    [e]' = Σ_{j1,j2} X_{ex,j1}(t_x) X_{ey,j2}(t_y) δ^J Z^(ex+ey−2J)_J(ez),       J = j1 + j2,
    X_{n,j}(w) = n! / ((n−2j)! j!) w^(n−2j),
    Z^(n)_J(ez) = Z^(n)_{J−1}(ez) − Z^(n+1)_{J−1}(ez),   Z^(n)_0(ez) = W^(n)(ez),
    W^(n)(ez) = a W^(n)(ez−1) + t_z W^(n+1)(ez−1) + (ez−1)/(2p) Z^(n)_1(ez−2),   W^(n)(0) = scaled Boys F_n,

where W is the one-dimensional OS recurrence along AB. Per primitive only the triangle W, the differences Z and
δ^J are computed; the values δ^J Z^(n)_J(ez) that the finish needs are accumulated per (LA, LB) block (times the
block's contraction ratio). P|S: 4 operations and 2 accumulated values per primitive (`acc_0 += F_1`,
`acc_1 += F_1 (t_z − Δa) + F_0 a`), instead of 9 and 3 for the Cartesian VRR kernel.

**Finish** (exponent-independent, once per grid point for `HRR_*_FR`):

1. z-HRR on the accumulated values: H(n,J; az, bz+1) = H(n,J; az+1, bz) + R H(n,J; az, bz). The x and y steps
   of the HRR are relabelings, since AB'_x = AB'_y = 0; the frame integral depends on (a', b') only through
   (ax+bx, ay+by, az, bz).
2. Transverse expansion: the nested sums over j1, j2 with powers of t_x, t_y (whichever order of the two sums is
   cheaper), giving the Cartesian integrals (a'|b')' in the frame.
3. Back-rotation to the molecule's Cartesian functions. With Qᵀ = Rz(φ) Ry(θ),
   (r − A)^a = (Qᵀ (r' − A'))^a = Σ_{a'} C_{a a'} (r' − A')^{a'}, and C factorizes into two block-diagonal stages:
   u = Ry(θ) r' (u_x = cosθ x' + sinθ z', u_y = y', u_z = −sinθ x' + cosθ z'; blocks of equal y power) and
   r = Rz(φ) u (x = cosφ u_x − sinφ u_y, y = sinφ u_x + cosφ u_y, z = u_z; blocks of equal z power). A block of
   degree n is the (n+1) x (n+1) rotation of a binary form, entries polynomials in cos and sin computed per
   call. Each index of a block (LA, LB) is rotated in turn: (a|b) = Σ_{a'} C^LA_{a a'} Σ_{b'} C^LB_{b b'}
   (a'|b')'. Cost per grid point: ncart(LB) c(LA) + ncart(LA) c(LB), with c(L) = 2 Σ_{n=1..L} (n+1)(2n+1) =
   12, 42, 98, 188 for L = 1–4 (P|S 12, P|P 72, D|D 504, F|F 1,960, G|F 3,350, G|G 5,640 operations).

**The two kernels.** `HRR_*_FR` does the finish once per grid point after the primitive loop (cheap per
primitive, a fixed cost per point). `VRR_*_FR` runs the same DAG on each primitive's own inputs (frame
coordinates from its own P − G, no shift), finish included, and sums the integrals: the analog of a VRR kernel,
the cheapest frame-rotation form for one primitive, and costly for many.

**Exactness.** `python frame.py --check`: the fused and the tiled bodies (coordinates of primitive 0,
accumulation over 3 primitives with ratios, finish) against the two-center OS recurrence in 50-digit
arithmetic on random physically consistent inputs: every pair with LA + LB <= 8 in both orders and the SP / SPD
/ SS multishells (55 pairs), worst relative error 4.1e-50 (exact up to rounding).

## 4. Verification

| check | what | result |
| --- | --- | --- |
| cleanup, byte for byte | every VRR / HRR kernel of the grid suite (116 pairs, both centers) at the defaults, and the 44 VRR / HRR kernels of `regress.py` with 8 option settings (`method` cse / dag / hgp, `store_order` end / greedy, `tile_bytes` 64 / 32768, `greedy_min_live` 16), generated by `438f261` and by `9a7bba8` | 1,080 files, 0 different |
| OS / SHG split | `VRR_*_SAMECENTER` (final) against the recurrence fallback inside the old same-center VRR kernel, and `HRR_*_SAMECENTER_SHG` against the old same-center HRR kernel, after renaming | 122 kernels, 0 different |
| `python shg.py` | the SHG forms (accumulators + finish, and fused) against the same-center OS recurrence, exact rational arithmetic, random ratios per block | 3,331 integrals of 56 pairs, exact |
| `python frame.py --check` | fused and tiled FR bodies against the OS recurrence, 50 digits (section 3) | 55 pairs, worst 4.1e-50 |
| `python pathsearch.py --check` | the stored plans, exact | 73 plans, exact |
| `bench/regress.py` | 103 kernels x float / double x nprim 1, 3 x settings against the original generator's VRR kernel (FR kernels on consistent inputs) | 2,764 comparisons, 0 failures; worst relative error OS 4.3e-16 / 1.9e-7 (double / float), SHG 3.0e-16 / 1.6e-7, FR 2.1e-15 / 5.1e-7 |
| grid suite `check` | every one of the 608 kernels, FP64 and FP32, nprim 1 / 2 / 10 / 30, all six batch sizes, on the first grid batch and on one near the pair, against the original VRR kernel in long double | 58,368 comparisons, 0 failed |

## 5. Benchmark protocol

The grid suite of the experimental branch, unchanged except for the kernel types (`bench/grid_suite.py`,
`grid_harness.h`):

* the (50,194) grid of the C16 alkane (372,092 points); one shell pair for every kernel: a mid-chain carbon and
  one of its hydrogens (|AB| = 2.08 bohr), nprim = 1, 2, 10, 30 as 1x1, 2x1, 5x2, 5x6 primitives, physical
  inputs (so the FR kernels' assumptions hold exactly as in a host);
* 116 pairs: LA >= LB without S|S, LA + LB <= 8 (different centers, 42 pairs) and <= 12 (same center, 74
  pairs), with the SP and SS multishells; 608 kernels: `VRR`, `HRR`, `VRR_FR`, `HRR_FR` (different centers),
  `VRR`, `HRR`, `VRR_SHG`, `HRR_SHG` (same center) of this generator and `ORIG_VRR`, `ORIG_HRR` of the original
  generator (`f15df00`); each kernel is its own translation unit, all kernels of a pair in one executable;
* only the kernel calls are timed; the Boys values and P − G of a few batches (at most 512 KB) are computed first,
  so the kernels read them from the cache, as in a host that evaluates the Boys function right before;
* every (pair, center): FP64 and FP32, batch sizes 112, 128, 144, 160, 176, 192, at least 50 ms per timing
  (more sweeps of the grid for short ones);
* four runs at the same time, one per CCD (cores 2, 8, 14, 20), each with another code padding and other buffer
  and stack offsets; mean and standard deviation over the four runs; nothing else ran on the machine during the
  timings;
* GCC 15.2.1, `-std=c++11 -O3 -march=native -ffast-math -fopenmp-simd`; AMD Threadripper 9960X (Zen 5), boost off
  (4.2 GHz);
* integrals/s = nprim x (Cartesian integrals of the pair) x (grid points) / time; no screening (so the larger
  batch sizes look better than in a host that screens batches).

## 6. Results

Integrals per second, mean of the four runs; ratios of the speeds of the faster kernel of each group, geometric
means over the pairs (`python bench/grid_summary.py --gb N`). OS = the faster of VRR and HRR of this generator; FR =
the faster of VRR_FR and HRR_FR; SHG = the faster of VRR_SHG and HRR_SHG; ORIG = the faster of the original
generator's VRR and HRR kernels; best = the fastest of all. Raw data: `results/zen5/frame_rotation/gb<N>/`.

### 6.1 Batches of 192 points

**different centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | FR / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.39 [0.16 .. 0.66] | 1.00 [1.00 .. 1.03] | 1.86 [1.00 .. 4.99] | 1.86 [0.98 .. 4.99] | VRR 36, HRR 5, ORIG_VRR 1 |
| 1 | FP32 | 0.37 [0.17 .. 0.62] | 1.00 [1.00 .. 1.00] | 1.88 [1.01 .. 4.87] | 1.88 [1.01 .. 4.87] | VRR 38, HRR 4 |
| 2 | FP64 | 0.57 [0.31 .. 1.02] | 1.00 [1.00 .. 1.03] | 1.73 [1.00 .. 3.47] | 1.72 [0.98 .. 3.47] | VRR 30, HRR 10, ORIG_VRR 1, HRR_FR 1 |
| 2 | FP32 | 0.54 [0.33 .. 0.95] | 1.00 [1.00 .. 1.02] | 1.74 [1.00 .. 3.44] | 1.74 [0.98 .. 3.44] | VRR 31, HRR 10, ORIG_VRR 1 |
| 10 | FP64 | 1.41 [0.84 .. 2.66] | 1.43 [1.00 .. 2.66] | 2.42 [1.27 .. 4.89] | 1.70 [0.97 .. 2.75] | HRR_FR 39, HRR 3 |
| 10 | FP32 | 1.41 [0.85 .. 2.54] | 1.42 [1.00 .. 2.54] | 2.42 [1.34 .. 5.11] | 1.70 [0.90 .. 2.79] | HRR_FR 40, HRR 2 |
| 30 | FP64 | 2.04 [1.41 .. 3.69] | 2.04 [1.41 .. 3.69] | 3.52 [1.59 .. 6.69] | 1.72 [0.96 .. 2.71] | HRR_FR 42 |
| 30 | FP32 | 2.07 [1.55 .. 3.53] | 2.07 [1.55 .. 3.53] | 3.58 [1.72 .. 7.75] | 1.72 [0.89 .. 2.84] | HRR_FR 42 |

**same centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | SHG / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 1.06 [0.53 .. 1.76] | 1.13 [1.00 .. 1.76] | 1.27 [1.00 .. 2.23] | 1.12 [0.80 .. 2.06] | VRR_SHG 31, VRR 24, HRR_SHG 17, ORIG_VRR 1, HRR 1 |
| 1 | FP32 | 1.02 [0.49 .. 1.84] | 1.12 [1.00 .. 1.84] | 1.28 [1.00 .. 2.20] | 1.15 [0.77 .. 2.16] | VRR_SHG 38, VRR 28, HRR_SHG 6, ORIG_VRR 1, HRR 1 |
| 2 | FP64 | 1.81 [0.93 .. 12.37] | 1.81 [1.00 .. 12.37] | 2.25 [1.02 .. 11.86] | 1.24 [0.88 .. 2.28] | HRR_SHG 71, VRR 2, VRR_SHG 1 |
| 2 | FP32 | 1.77 [0.92 .. 8.62] | 1.77 [1.00 .. 8.62] | 2.20 [1.04 .. 8.41] | 1.24 [0.94 .. 2.19] | HRR_SHG 69, VRR 4, VRR_SHG 1 |
| 10 | FP64 | 4.03 [1.61 .. 19.57] | 4.03 [1.61 .. 19.57] | 5.63 [1.63 .. 21.27] | 1.40 [0.97 .. 2.65] | HRR_SHG 74 |
| 10 | FP32 | 3.98 [1.89 .. 9.92] | 3.98 [1.89 .. 9.92] | 5.43 [1.97 .. 13.78] | 1.37 [0.93 .. 2.28] | HRR_SHG 74 |
| 30 | FP64 | 6.05 [1.84 .. 20.01] | 6.05 [1.84 .. 20.01] | 8.83 [1.81 .. 27.61] | 1.46 [0.97 .. 2.73] | HRR_SHG 74 |
| 30 | FP32 | 6.07 [1.91 .. 15.80] | 6.07 [1.91 .. 15.80] | 8.59 [1.97 .. 28.29] | 1.42 [0.92 .. 2.47] | HRR_SHG 74 |

* **Different centers.** HRR_FR is the fastest kernel of 39 (FP64) and 40 (FP32) of the 42 pairs at nprim = 10,
  and of all of them at nprim = 30. Where it loses at nprim = 10 (G|G, H|F, and J|SP in FP64), it is 0.84–0.99x the
  HRR kernel. At nprim = 1 and 2 the frame-rotation kernels are 0.16–0.66x and 0.31–1.02x the OS kernels: the fixed
  cost of the coordinates, the transverse expansion and the back-rotation is paid once per call however few
  primitives there are.
* VRR_FR is never the fastest kernel. At nprim = 1 it is the faster of the two frame-rotation kernels for 31–33 of
  the 42 pairs (no tile round trip), but still 0.2–0.65x the OS kernels; at nprim = 2 HRR_FR is the faster one for 38 / 41 pairs (not for some X|SS), from nprim = 10 on for all.
* **Same center.** The OS kernels are the plain recurrence now, so SHG's advantage shows in full: 1.8x at nprim = 2,
  4x at 10, 6x at 30 (up to 20x for the L = 11, 12 pairs I|H, J|G, K|G, L|F). At nprim = 1 the fused VRR_SHG wins
  31 / 38 pairs, VRR 24 / 28 (the X|S, X|SS pairs with LA >= 3 and some with B = SP) and HRR_SHG 17 / 6 (large pairs); the differences are
  mostly within 10%.
* **Against the original generator** the fastest kernel is 1.9x faster at nprim = 1 and 2.4x / 3.5x at nprim =
  10 / 30 (different centers), and 1.3x, 2.2x, 5.5x and 8.7x at nprim = 1, 2, 10, 30 (same center).

### 6.2 Where frame rotation starts to pay off (nprim 3, 4, 5)

The suite's nprim values leave a gap between 2 and 10, where the frame-rotation kernels overtake the OS kernels.
The harness also supports nprim = 3, 4, 5 (3–5 primitives on A, one on B). They were timed for the 42
different-center pairs at 192 points (same protocol, four runs, nothing else running;
`results/zen5/frame_rotation_nprim345/gb192/`). The table gives FR / OS (FP64 / FP32) and the first measured nprim
where FR wins in both precisions:

```
FR/OS speed (FP64/FP32) at nprim 1 2 3 4 5 10 30; first nprim where FR wins in both precisions
P|S   0.64/0.56  0.83/0.95  1.04/1.30  1.12/1.49  1.21/1.58  1.46/1.78  1.66/1.85   FR from nprim 3
P|SS  0.60/0.61  0.68/0.66  0.76/0.96  0.88/1.16  0.99/1.28  1.31/1.67  1.68/2.02   FR from nprim 10
P|P   0.36/0.37  0.62/0.51  0.81/0.70  0.99/0.85  1.08/0.98  1.57/1.33  2.01/1.68   FR from nprim 10
SP|S   0.61/0.57  0.75/0.84  0.83/1.13  0.92/1.33  0.97/1.41  1.29/1.71  1.60/1.87   FR from nprim 10
SP|SS  0.66/0.62  0.73/0.69  0.92/0.73  1.15/0.87  1.17/0.97  1.67/1.40  2.21/1.96   FR from nprim 10
SP|P   0.41/0.39  0.65/0.50  0.94/0.70  1.06/0.85  1.13/1.00  1.34/1.38  1.56/1.87   FR from nprim 10
SP|SP  0.43/0.41  0.69/0.65  1.01/0.83  1.10/0.98  1.17/1.10  1.32/1.38  1.46/1.58   FR from nprim 5
D|S   0.43/0.41  0.73/0.55  0.91/0.74  1.10/0.89  1.18/1.00  1.55/1.31  1.89/1.69   FR from nprim 5
D|SS  0.51/0.50  0.60/0.53  0.96/0.75  1.08/0.90  1.14/1.04  1.34/1.50  1.52/2.03   FR from nprim 5
D|P   0.44/0.43  0.78/0.75  1.03/0.95  1.18/1.09  1.30/1.18  1.66/1.46  2.13/1.77   FR from nprim 4
D|SP  0.39/0.39  0.76/0.68  1.04/0.97  1.16/1.10  1.25/1.18  1.56/1.46  1.92/1.81   FR from nprim 4
D|D   0.38/0.36  0.57/0.52  0.69/0.68  0.84/0.79  0.93/0.91  1.36/1.29  2.07/1.93   FR from nprim 10
F|S   0.56/0.48  0.94/0.72  1.22/0.97  1.42/1.14  1.59/1.29  2.08/1.76  2.68/2.29   FR from nprim 4
F|SS  0.55/0.53  0.63/0.55  0.98/0.75  1.11/0.89  1.23/1.01  1.53/1.38  1.89/1.83   FR from nprim 5
F|P   0.37/0.36  0.70/0.71  0.94/0.93  1.08/1.08  1.23/1.19  1.71/1.59  2.38/2.21   FR from nprim 4
F|SP  0.29/0.31  0.62/0.55  0.86/0.79  0.97/0.96  1.11/1.04  1.49/1.38  2.10/1.92   FR from nprim 5
F|D   0.32/0.33  0.52/0.52  0.67/0.65  0.80/0.77  0.92/0.88  1.36/1.29  2.20/2.05   FR from nprim 10
F|F   0.38/0.37  0.44/0.44  0.54/0.53  0.64/0.63  0.73/0.72  1.10/1.10  1.90/1.87   FR from nprim 10
G|S   0.58/0.54  0.97/0.89  1.40/1.17  1.61/1.38  1.79/1.55  2.29/2.09  2.95/2.71   FR from nprim 3
G|SS  0.52/0.49  0.59/0.55  0.92/0.84  1.07/1.02  1.17/1.14  1.53/1.46  1.98/1.88   FR from nprim 4
G|P   0.30/0.29  0.57/0.55  0.81/0.75  0.99/0.91  1.14/1.05  1.70/1.56  2.72/2.45   FR from nprim 5
G|SP  0.24/0.25  0.48/0.46  0.70/0.68  0.81/0.80  0.92/0.92  1.28/1.30  1.90/1.90   FR from nprim 10
G|D   0.35/0.32  0.42/0.38  0.52/0.50  0.62/0.60  0.72/0.70  1.15/1.09  2.00/1.97   FR from nprim 10
G|F   0.31/0.29  0.41/0.42  0.47/0.53  0.58/0.62  0.66/0.71  1.06/1.08  1.93/1.96   FR from nprim 10
G|G   0.25/0.26  0.36/0.37  0.32/0.49  0.37/0.56  0.42/0.63  0.84/0.85  1.52/1.55   FR from nprim 30
H|S   0.57/0.52  1.02/0.93  1.49/1.24  1.77/1.53  1.93/1.71  2.66/2.31  3.52/3.22   FR from nprim 3
H|SS  0.53/0.49  0.56/0.52  0.85/0.81  0.99/0.96  1.10/1.10  1.47/1.55  1.95/2.17   FR from nprim 5
H|P   0.29/0.29  0.55/0.52  0.72/0.69  0.88/0.82  1.01/0.94  1.54/1.39  2.51/2.26   FR from nprim 10
H|SP  0.27/0.26  0.48/0.46  0.65/0.63  0.77/0.75  0.88/0.87  1.29/1.27  1.95/1.97   FR from nprim 10
H|D   0.35/0.30  0.39/0.41  0.52/0.53  0.64/0.63  0.74/0.73  1.09/1.18  2.05/2.16   FR from nprim 10
H|F   0.23/0.22  0.33/0.33  0.41/0.41  0.49/0.47  0.56/0.54  0.85/0.85  1.62/1.62   FR from nprim 30
I|S   0.52/0.50  0.90/0.89  1.38/1.29  1.67/1.54  1.88/1.77  2.66/2.54  3.69/3.53   FR from nprim 3
I|SS  0.51/0.52  0.44/0.44  0.67/0.68  0.77/0.82  0.85/0.94  1.10/1.40  1.41/2.15   FR from nprim 10
I|P   0.31/0.30  0.52/0.49  0.69/0.68  0.84/0.82  0.97/0.95  1.51/1.47  2.60/2.58   FR from nprim 10
I|SP  0.24/0.26  0.41/0.44  0.60/0.58  0.72/0.69  0.83/0.80  1.23/1.22  2.04/2.07   FR from nprim 10
I|D   0.22/0.23  0.39/0.39  0.49/0.44  0.58/0.52  0.66/0.60  1.02/1.01  1.90/1.87   FR from nprim 10
J|S   0.46/0.44  0.71/0.67  1.00/1.02  1.18/1.26  1.33/1.45  1.76/2.11  2.33/3.22   FR from nprim 3
J|SS  0.39/0.35  0.39/0.40  0.62/0.62  0.76/0.75  0.89/0.87  1.34/1.32  2.10/2.10   FR from nprim 10
J|P   0.29/0.25  0.45/0.46  0.64/0.63  0.77/0.76  0.90/0.88  1.41/1.38  2.40/2.42   FR from nprim 10
J|SP  0.16/0.17  0.31/0.34  0.45/0.47  0.56/0.57  0.63/0.68  0.99/1.04  1.77/1.81   FR from nprim 30
K|S   0.41/0.36  0.68/0.66  0.93/0.98  1.10/1.19  1.24/1.39  1.72/2.07  2.30/3.16   FR from nprim 4
K|SS  0.43/0.42  0.36/0.38  0.62/0.63  0.74/0.74  0.84/0.85  1.12/1.21  1.77/1.88   FR from nprim 10
{3: 5, 10: 21, 5: 7, 4: 6, 30: 3}
```

A line t(nprim) = α + β nprim per kernel through the seven measured nprim values gives the crossover:

```
P|S   LA+LB  1  crossover nprim FP64   2.9  FP32   1.7
P|SS  LA+LB  1  crossover nprim FP64   4.9  FP32   3.4
P|P   LA+LB  2  crossover nprim FP64   4.1  FP32   5.1
SP|S   LA+LB  1  crossover nprim FP64   4.6  FP32   2.4
SP|SS  LA+LB  1  crossover nprim FP64   3.3  FP32   4.9
SP|P   LA+LB  2  crossover nprim FP64   3.6  FP32   4.9
SP|SP  LA+LB  2  crossover nprim FP64   3.3  FP32   4.2
D|S   LA+LB  2  crossover nprim FP64   3.4  FP32   5.0
D|SS  LA+LB  2  crossover nprim FP64   4.0  FP32   4.6
D|P   LA+LB  3  crossover nprim FP64   2.9  FP32   3.3
D|SP  LA+LB  3  crossover nprim FP64   2.9  FP32   3.4
D|D   LA+LB  4  crossover nprim FP64   5.7  FP32   6.0
F|S   LA+LB  3  crossover nprim FP64   2.3  FP32   3.2
F|SS  LA+LB  3  crossover nprim FP64   3.6  FP32   5.0
F|P   LA+LB  4  crossover nprim FP64   3.4  FP32   3.5
F|SP  LA+LB  4  crossover nprim FP64   4.3  FP32   4.8
F|D   LA+LB  5  crossover nprim FP64   5.9  FP32   6.3
F|F   LA+LB  6  crossover nprim FP64   8.4  FP32   8.5
G|S   LA+LB  4  crossover nprim FP64   1.9  FP32   2.4
G|SS  LA+LB  4  crossover nprim FP64   4.0  FP32   4.4
G|P   LA+LB  5  crossover nprim FP64   4.2  FP32   4.8
G|SP  LA+LB  5  crossover nprim FP64   5.9  FP32   6.0
G|D   LA+LB  6  crossover nprim FP64   8.1  FP32   8.6
G|F   LA+LB  7  crossover nprim FP64   9.4  FP32   8.8
G|G   LA+LB  8  crossover nprim FP64  15.6  FP32  12.9
H|S   LA+LB  5  crossover nprim FP64   1.8  FP32   2.3
H|SS  LA+LB  5  crossover nprim FP64   4.4  FP32   4.6
H|P   LA+LB  6  crossover nprim FP64   4.9  FP32   5.5
H|SP  LA+LB  6  crossover nprim FP64   6.3  FP32   6.5
H|D   LA+LB  7  crossover nprim FP64   8.4  FP32   7.9
H|F   LA+LB  8  crossover nprim FP64  13.1  FP32  13.0
I|S   LA+LB  6  crossover nprim FP64   2.0  FP32   2.2
I|SS  LA+LB  6  crossover nprim FP64   7.9  FP32   5.7
I|P   LA+LB  7  crossover nprim FP64   5.3  FP32   5.5
I|SP  LA+LB  7  crossover nprim FP64   7.1  FP32   7.2
I|D   LA+LB  8  crossover nprim FP64   9.8  FP32  10.6
J|S   LA+LB  7  crossover nprim FP64   3.2  FP32   3.1
J|SS  LA+LB  7  crossover nprim FP64   6.3  FP32   6.4
J|P   LA+LB  8  crossover nprim FP64   6.0  FP32   6.2
J|SP  LA+LB  8  crossover nprim FP64  10.3  FP32   9.6
K|S   LA+LB  8  crossover nprim FP64   3.4  FP32   3.2
K|SS  LA+LB  8  crossover nprim FP64   7.8  FP32   7.2
```

* X|S with a single S (any LA >= 3) switches at nprim ≈ 2–3: these pairs have no HRR to do, and the frame-rotation
  finish is small (the transverse expansion and one rotated index).
* Pairs with LB <= 1 (P, SP, SS) switch at nprim ≈ 3–7, growing with LA. X|SS pairs switch later than X|S: the OS
  kernel shares its per-primitive work between the two S functions, while the frame-rotation finish runs once per
  S function.
* Pairs with LB >= 2 switch at about LA + LB + 2 (D|D 6, F|F 8.5, G|F 9, I|D 10). G|G and H|F are the exceptions at
  13–16, because of their back-rotation (5,640 and 5,258 operations per grid point).

### 6.3 The other batch sizes

The FR / OS ratios hardly depend on the batch size (`python bench/grid_summary.py --gb N`):

| batch size | FR / OS at nprim = 10 (FP64 / FP32) | FR / OS at nprim = 30 | SHG / OS at nprim = 10 | SHG / OS at nprim = 30 |
| --- | --- | --- | --- | --- |
| 112 | 1.33 / 1.32 | 1.94 / 1.98 | 3.67 / 3.99 | 5.66 / 6.14 |
| 128 | 1.38 / 1.38 | 2.01 / 2.07 | 3.49 / 4.40 | 5.29 / 6.55 |
| 144 | 1.27 / 1.24 | 1.84 / 1.84 | 3.28 / 3.72 | 4.99 / 5.69 |
| 160 | 1.33 / 1.30 | 1.93 / 1.93 | 3.42 / 3.81 | 5.20 / 5.77 |
| 176 | 1.37 / 1.38 | 1.98 / 2.04 | 3.69 / 4.02 | 5.65 / 6.12 |
| 192 | 1.41 / 1.41 | 2.04 / 2.07 | 4.03 / 3.98 | 6.05 / 6.07 |

#### Batches of 112 points

**different centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | FR / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.37 [0.17 .. 0.66] | 1.00 [1.00 .. 1.05] | 1.87 [1.00 .. 4.97] | 1.87 [0.96 .. 4.97] | VRR 36, HRR 5, ORIG_VRR 1 |
| 1 | FP32 | 0.35 [0.17 .. 0.55] | 1.00 [1.00 .. 1.00] | 1.86 [1.00 .. 4.83] | 1.86 [1.00 .. 4.83] | VRR 38, HRR 3, ORIG_VRR 1 |
| 2 | FP64 | 0.51 [0.33 .. 0.87] | 1.00 [1.00 .. 1.04] | 1.71 [1.00 .. 3.45] | 1.71 [0.96 .. 3.45] | VRR 33, HRR 8, ORIG_VRR 1 |
| 2 | FP32 | 0.48 [0.28 .. 0.76] | 1.00 [1.00 .. 1.03] | 1.69 [1.00 .. 3.41] | 1.68 [0.97 .. 3.41] | VRR 33, HRR 7, ORIG_VRR 2 |
| 10 | FP64 | 1.33 [0.84 .. 2.58] | 1.35 [1.00 .. 2.58] | 2.14 [1.13 .. 3.92] | 1.58 [0.86 .. 2.83] | HRR_FR 35, HRR 6, VRR 1 |
| 10 | FP32 | 1.32 [0.74 .. 2.11] | 1.34 [1.00 .. 2.11] | 2.11 [1.20 .. 4.29] | 1.58 [0.87 .. 2.94] | HRR_FR 38, HRR 3, VRR 1 |
| 30 | FP64 | 1.94 [1.37 .. 3.64] | 1.94 [1.37 .. 3.64] | 3.09 [1.40 .. 5.83] | 1.59 [0.91 .. 2.87] | HRR_FR 42 |
| 30 | FP32 | 1.98 [1.35 .. 3.06] | 1.98 [1.35 .. 3.06] | 3.14 [1.59 .. 6.79] | 1.58 [0.93 .. 2.91] | HRR_FR 42 |

**same centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | SHG / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 1.01 [0.52 .. 1.79] | 1.10 [1.00 .. 1.79] | 1.25 [1.00 .. 2.02] | 1.14 [0.83 .. 2.02] | VRR_SHG 41, VRR 29, ORIG_VRR 2, HRR_SHG 1, HRR 1 |
| 1 | FP32 | 1.02 [0.49 .. 1.84] | 1.12 [1.00 .. 1.84] | 1.31 [1.03 .. 2.16] | 1.18 [0.78 .. 2.16] | VRR_SHG 43, VRR 29, HRR_SHG 1, HRR 1 |
| 2 | FP64 | 1.56 [0.82 .. 4.37] | 1.58 [1.00 .. 4.37] | 1.89 [1.00 .. 4.24] | 1.19 [0.92 .. 2.36] | HRR_SHG 61, VRR 8, VRR_SHG 4, ORIG_VRR 1 |
| 2 | FP32 | 1.67 [0.80 .. 8.87] | 1.69 [1.00 .. 8.87] | 1.98 [1.01 .. 5.88] | 1.17 [0.66 .. 2.24] | HRR_SHG 63, VRR 7, VRR_SHG 4 |
| 10 | FP64 | 3.67 [1.88 .. 6.67] | 3.67 [1.88 .. 6.67] | 4.77 [1.86 .. 13.22] | 1.30 [0.84 .. 2.67] | HRR_SHG 74 |
| 10 | FP32 | 3.99 [1.98 .. 10.36] | 3.99 [1.98 .. 10.36] | 4.96 [2.01 .. 12.85] | 1.24 [0.92 .. 2.41] | HRR_SHG 74 |
| 30 | FP64 | 5.66 [1.93 .. 13.35] | 5.66 [1.93 .. 13.35] | 7.59 [1.78 .. 27.39] | 1.34 [0.88 .. 2.80] | HRR_SHG 74 |
| 30 | FP32 | 6.14 [2.08 .. 15.72] | 6.14 [2.08 .. 15.72] | 7.90 [2.22 .. 26.21] | 1.29 [0.93 .. 2.57] | HRR_SHG 74 |
#### Batches of 128 points

**different centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | FR / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.35 [0.14 .. 0.66] | 1.00 [1.00 .. 1.04] | 2.00 [1.00 .. 5.00] | 2.00 [0.96 .. 5.00] | VRR 40, ORIG_VRR 1, HRR 1 |
| 1 | FP32 | 0.35 [0.16 .. 0.59] | 1.00 [1.00 .. 1.02] | 1.86 [1.00 .. 4.84] | 1.86 [0.98 .. 4.84] | VRR 36, HRR 5, ORIG_VRR 1 |
| 2 | FP64 | 0.56 [0.27 .. 0.99] | 1.00 [1.00 .. 1.02] | 1.77 [1.00 .. 3.51] | 1.77 [0.98 .. 3.51] | VRR 34, HRR 7, ORIG_VRR 1 |
| 2 | FP32 | 0.53 [0.32 .. 0.87] | 1.00 [1.00 .. 1.01] | 1.72 [1.00 .. 3.37] | 1.72 [0.99 .. 3.37] | VRR 29, HRR 11, ORIG_VRR 2 |
| 10 | FP64 | 1.38 [0.73 .. 2.62] | 1.41 [1.00 .. 2.62] | 2.49 [1.34 .. 4.37] | 1.76 [0.97 .. 3.41] | HRR_FR 37, HRR 4, VRR 1 |
| 10 | FP32 | 1.38 [0.84 .. 2.38] | 1.39 [1.00 .. 2.38] | 2.38 [1.36 .. 4.94] | 1.71 [0.90 .. 2.88] | HRR_FR 38, HRR 4 |
| 30 | FP64 | 2.01 [1.39 .. 3.69] | 2.01 [1.39 .. 3.69] | 3.63 [1.70 .. 6.59] | 1.80 [0.98 .. 3.38] | HRR_FR 42 |
| 30 | FP32 | 2.07 [1.54 .. 3.43] | 2.07 [1.54 .. 3.43] | 3.56 [1.76 .. 7.80] | 1.72 [0.93 .. 2.92] | HRR_FR 42 |

**same centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | SHG / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 1.12 [0.63 .. 1.92] | 1.19 [1.00 .. 1.92] | 1.42 [1.00 .. 2.71] | 1.19 [0.88 .. 2.52] | VRR_SHG 39, VRR 24, HRR_SHG 9, ORIG_VRR 2 |
| 1 | FP32 | 1.04 [0.49 .. 1.80] | 1.14 [1.00 .. 1.80] | 1.33 [1.02 .. 2.32] | 1.17 [0.78 .. 2.32] | VRR_SHG 33, VRR 29, HRR_SHG 11, HRR 1 |
| 2 | FP64 | 1.79 [1.01 .. 11.92] | 1.79 [1.03 .. 11.92] | 2.22 [1.00 .. 10.55] | 1.24 [0.79 .. 2.69] | HRR_SHG 72, ORIG_VRR 1, VRR_SHG 1 |
| 2 | FP32 | 1.90 [0.94 .. 23.30] | 1.91 [1.00 .. 23.30] | 2.44 [1.04 .. 26.01] | 1.28 [0.93 .. 2.29] | HRR_SHG 69, VRR 3, VRR_SHG 2 |
| 10 | FP64 | 3.49 [1.74 .. 14.64] | 3.49 [1.74 .. 14.64] | 5.00 [1.88 .. 14.66] | 1.43 [0.78 .. 3.15] | HRR_SHG 74 |
| 10 | FP32 | 4.40 [1.96 .. 41.68] | 4.40 [1.96 .. 41.68] | 6.04 [2.08 .. 42.34] | 1.37 [0.92 .. 2.39] | HRR_SHG 74 |
| 30 | FP64 | 5.29 [1.83 .. 15.56] | 5.29 [1.83 .. 15.56] | 8.17 [1.86 .. 32.84] | 1.54 [0.94 .. 3.54] | HRR_SHG 74 |
| 30 | FP32 | 6.55 [1.94 .. 39.14] | 6.55 [1.94 .. 39.14] | 9.30 [2.14 .. 47.30] | 1.42 [0.88 .. 2.60] | HRR_SHG 74 |
#### Batches of 144 points

**different centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | FR / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.38 [0.17 .. 0.66] | 1.00 [1.00 .. 1.04] | 1.86 [1.00 .. 4.96] | 1.86 [0.96 .. 4.96] | VRR 36, HRR 5, ORIG_VRR 1 |
| 1 | FP32 | 0.36 [0.17 .. 0.59] | 1.00 [1.00 .. 1.01] | 1.85 [1.00 .. 4.88] | 1.85 [0.99 .. 4.88] | VRR 38, HRR 3, ORIG_VRR 1 |
| 2 | FP64 | 0.48 [0.33 .. 0.75] | 1.00 [1.00 .. 1.04] | 1.71 [1.00 .. 3.45] | 1.71 [0.96 .. 3.45] | VRR 33, HRR 8, ORIG_VRR 1 |
| 2 | FP32 | 0.44 [0.29 .. 0.70] | 1.00 [1.00 .. 1.00] | 1.69 [1.00 .. 3.40] | 1.69 [1.00 .. 3.40] | VRR 35, HRR 7 |
| 10 | FP64 | 1.27 [0.84 .. 2.63] | 1.29 [1.00 .. 2.63] | 1.97 [1.02 .. 3.29] | 1.53 [0.76 .. 2.83] | HRR_FR 36, HRR 4, VRR 2 |
| 10 | FP32 | 1.24 [0.76 .. 2.09] | 1.26 [1.00 .. 2.09] | 1.88 [1.03 .. 3.79] | 1.49 [0.89 .. 2.86] | HRR_FR 35, HRR 6, VRR 1 |
| 30 | FP64 | 1.84 [1.16 .. 3.63] | 1.84 [1.16 .. 3.63] | 2.84 [1.19 .. 5.93] | 1.54 [0.78 .. 2.84] | HRR_FR 42 |
| 30 | FP32 | 1.84 [1.33 .. 3.20] | 1.84 [1.33 .. 3.20] | 2.73 [1.37 .. 5.87] | 1.48 [0.88 .. 2.81] | HRR_FR 42 |

**same centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | SHG / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 1.01 [0.52 .. 1.73] | 1.10 [1.00 .. 1.73] | 1.25 [1.00 .. 2.02] | 1.14 [0.85 .. 2.02] | VRR_SHG 42, VRR 28, ORIG_VRR 2, HRR_SHG 1, HRR 1 |
| 1 | FP32 | 1.01 [0.49 .. 1.81] | 1.11 [1.00 .. 1.81] | 1.29 [1.01 .. 2.12] | 1.16 [0.80 .. 2.12] | VRR_SHG 46, VRR 27, HRR 1 |
| 2 | FP64 | 1.38 [0.70 .. 3.73] | 1.42 [1.00 .. 3.73] | 1.69 [1.00 .. 3.61] | 1.19 [0.89 .. 2.34] | HRR_SHG 56, VRR 10, VRR_SHG 6, ORIG_VRR 2 |
| 2 | FP32 | 1.48 [0.68 .. 7.44] | 1.53 [1.00 .. 7.44] | 1.74 [1.00 .. 5.04] | 1.13 [0.68 .. 2.19] | HRR_SHG 57, VRR 10, VRR_SHG 6, ORIG_VRR 1 |
| 10 | FP64 | 3.28 [1.72 .. 5.70] | 3.28 [1.72 .. 5.70] | 4.17 [1.71 .. 11.10] | 1.27 [0.73 .. 2.64] | HRR_SHG 74 |
| 10 | FP32 | 3.72 [1.82 .. 8.58] | 3.72 [1.82 .. 8.58] | 4.32 [1.85 .. 10.61] | 1.16 [0.77 .. 2.35] | HRR_SHG 74 |
| 30 | FP64 | 4.99 [1.69 .. 11.47] | 4.99 [1.69 .. 11.47] | 6.56 [1.55 .. 22.68] | 1.31 [0.78 .. 2.77] | HRR_SHG 74 |
| 30 | FP32 | 5.69 [2.03 .. 13.45] | 5.69 [2.03 .. 13.45] | 6.81 [2.05 .. 21.96] | 1.20 [0.79 .. 2.53] | HRR_SHG 74 |
#### Batches of 160 points

**different centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | FR / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.38 [0.17 .. 0.65] | 1.00 [1.00 .. 1.04] | 1.87 [1.00 .. 4.99] | 1.87 [0.97 .. 4.99] | VRR 37, HRR 4, ORIG_VRR 1 |
| 1 | FP32 | 0.36 [0.17 .. 0.61] | 1.00 [1.00 .. 1.02] | 1.87 [1.00 .. 4.85] | 1.87 [0.98 .. 4.85] | VRR 36, HRR 5, ORIG_VRR 1 |
| 2 | FP64 | 0.51 [0.32 .. 0.81] | 1.00 [1.00 .. 1.03] | 1.73 [1.00 .. 3.49] | 1.73 [0.97 .. 3.49] | VRR 32, HRR 9, ORIG_VRR 1 |
| 2 | FP32 | 0.48 [0.32 .. 0.80] | 1.00 [1.00 .. 1.02] | 1.71 [1.00 .. 3.40] | 1.71 [0.98 .. 3.40] | VRR 33, HRR 8, ORIG_VRR 1 |
| 10 | FP64 | 1.33 [0.84 .. 2.65] | 1.34 [1.00 .. 2.65] | 2.17 [1.07 .. 3.74] | 1.62 [0.82 .. 2.79] | HRR_FR 40, HRR 2 |
| 10 | FP32 | 1.30 [0.84 .. 2.50] | 1.32 [1.00 .. 2.50] | 2.08 [1.14 .. 4.28] | 1.57 [0.91 .. 2.83] | HRR_FR 36, HRR 6 |
| 30 | FP64 | 1.93 [1.28 .. 3.68] | 1.93 [1.28 .. 3.68] | 3.15 [1.29 .. 6.50] | 1.63 [0.88 .. 2.81] | HRR_FR 42 |
| 30 | FP32 | 1.93 [1.45 .. 3.52] | 1.93 [1.45 .. 3.52] | 3.04 [1.48 .. 6.56] | 1.57 [0.90 .. 2.84] | HRR_FR 42 |

**same centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | SHG / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 1.02 [0.51 .. 1.73] | 1.10 [1.00 .. 1.73] | 1.25 [1.00 .. 2.01] | 1.13 [0.83 .. 2.01] | VRR_SHG 43, VRR 27, ORIG_VRR 2, HRR_SHG 1, HRR 1 |
| 1 | FP32 | 1.01 [0.49 .. 1.82] | 1.11 [1.00 .. 1.82] | 1.28 [1.00 .. 2.10] | 1.16 [0.78 .. 2.10] | VRR_SHG 44, VRR 27, ORIG_VRR 1, HRR_SHG 1, HRR 1 |
| 2 | FP64 | 1.49 [0.76 .. 3.96] | 1.51 [1.00 .. 3.96] | 1.86 [1.00 .. 4.33] | 1.23 [0.94 .. 2.32] | HRR_SHG 61, VRR 7, VRR_SHG 5, ORIG_VRR 1 |
| 2 | FP32 | 1.57 [0.74 .. 7.37] | 1.61 [1.00 .. 7.37] | 1.90 [1.02 .. 6.04] | 1.18 [0.81 .. 2.18] | HRR_SHG 59, VRR 9, VRR_SHG 6 |
| 10 | FP64 | 3.42 [1.85 .. 6.37] | 3.42 [1.85 .. 6.37] | 4.60 [1.75 .. 12.18] | 1.35 [0.82 .. 2.62] | HRR_SHG 74 |
| 10 | FP32 | 3.81 [2.04 .. 8.61] | 3.81 [2.04 .. 8.61] | 4.77 [2.07 .. 11.78] | 1.25 [0.78 .. 2.35] | HRR_SHG 74 |
| 30 | FP64 | 5.20 [1.85 .. 12.27] | 5.20 [1.85 .. 12.27] | 7.29 [1.68 .. 24.57] | 1.40 [0.83 .. 2.76] | HRR_SHG 74 |
| 30 | FP32 | 5.77 [2.00 .. 13.23] | 5.77 [2.00 .. 13.23] | 7.46 [2.07 .. 24.01] | 1.29 [0.86 .. 2.49] | HRR_SHG 74 |
#### Batches of 176 points

**different centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | FR / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.38 [0.17 .. 0.66] | 1.00 [1.00 .. 1.02] | 1.87 [1.00 .. 4.96] | 1.87 [0.98 .. 4.96] | VRR 36, HRR 5, ORIG_VRR 1 |
| 1 | FP32 | 0.36 [0.17 .. 0.60] | 1.00 [1.00 .. 1.00] | 1.87 [1.01 .. 4.81] | 1.87 [1.01 .. 4.81] | VRR 38, HRR 4 |
| 2 | FP64 | 0.53 [0.32 .. 0.90] | 1.00 [1.00 .. 1.02] | 1.73 [1.00 .. 3.47] | 1.72 [0.98 .. 3.47] | VRR 33, HRR 8, ORIG_VRR 1 |
| 2 | FP32 | 0.51 [0.29 .. 0.87] | 1.00 [1.00 .. 1.00] | 1.71 [1.01 .. 3.35] | 1.71 [1.01 .. 3.35] | VRR 32, HRR 10 |
| 10 | FP64 | 1.37 [0.84 .. 2.63] | 1.39 [1.00 .. 2.63] | 2.23 [1.23 .. 4.05] | 1.61 [0.91 .. 2.75] | HRR_FR 38, HRR 4 |
| 10 | FP32 | 1.38 [0.77 .. 2.49] | 1.40 [1.00 .. 2.49] | 2.23 [1.25 .. 4.70] | 1.60 [0.93 .. 2.81] | HRR_FR 40, HRR 2 |
| 30 | FP64 | 1.98 [1.41 .. 3.64] | 1.98 [1.41 .. 3.64] | 3.22 [1.52 .. 5.87] | 1.63 [0.96 .. 2.78] | HRR_FR 42 |
| 30 | FP32 | 2.04 [1.41 .. 3.52] | 2.04 [1.41 .. 3.52] | 3.28 [1.61 .. 7.24] | 1.61 [0.93 .. 2.77] | HRR_FR 42 |

**same centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | SHG / OS | best / OS | best / ORIG | OS / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 1.02 [0.52 .. 1.69] | 1.10 [1.00 .. 1.69] | 1.25 [1.00 .. 2.01] | 1.13 [0.86 .. 1.99] | VRR_SHG 44, VRR 27, HRR_SHG 2, HRR 1 |
| 1 | FP32 | 1.01 [0.49 .. 1.82] | 1.11 [1.00 .. 1.82] | 1.28 [1.00 .. 2.07] | 1.16 [0.79 .. 2.07] | VRR_SHG 43, VRR 29, HRR_SHG 1, HRR 1 |
| 2 | FP64 | 1.63 [0.85 .. 4.44] | 1.64 [1.00 .. 4.44] | 1.98 [1.00 .. 4.39] | 1.21 [0.91 .. 2.35] | HRR_SHG 65, VRR 7, ORIG_VRR 1, VRR_SHG 1 |
| 2 | FP32 | 1.70 [0.83 .. 8.80] | 1.72 [1.00 .. 8.80] | 2.01 [1.00 .. 6.13] | 1.17 [0.70 .. 2.16] | HRR_SHG 64, VRR 7, VRR_SHG 2, ORIG_VRR 1 |
| 10 | FP64 | 3.69 [1.76 .. 7.02] | 3.69 [1.76 .. 7.02] | 4.93 [1.76 .. 13.25] | 1.34 [0.94 .. 2.64] | HRR_SHG 74 |
| 10 | FP32 | 4.02 [2.07 .. 10.16] | 4.02 [2.07 .. 10.16] | 5.09 [2.13 .. 12.70] | 1.27 [0.88 .. 2.30] | HRR_SHG 74 |
| 30 | FP64 | 5.65 [1.90 .. 13.96] | 5.65 [1.90 .. 13.96] | 7.89 [1.78 .. 26.40] | 1.40 [0.93 .. 2.74] | HRR_SHG 74 |
| 30 | FP32 | 6.12 [2.00 .. 15.84] | 6.12 [2.00 .. 15.84] | 8.07 [2.04 .. 26.52] | 1.32 [0.87 .. 2.50] | HRR_SHG 74 |

### 6.4 Every pair, 192 points

1e9 integrals per second, FP64 / FP32, the fastest kernel in bold, and the ratio of the faster new kernel (FR /
SHG) to the faster OS kernel. Tables for the other batch sizes: `python bench/grid_summary.py --gb N --pairs`.

**different centers, nprim = 1** (1e9 integrals/s, FP64 / FP32; bold: fastest; VRR_FR/HRR_FR: frame rotation)

| pair | ORIG_VRR | ORIG_HRR | VRR | HRR | VRR_FR | HRR_FR | ALT / OS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 12.54 / 21.79 | – / – | **12.97** / **24.96** | – / – | 8.30 / 13.86 | 7.01 / 12.66 | 0.64 / 0.56 |
| P\|SS | **25.18** / 40.58 | – / – | 24.55 / **40.82** | – / – | 14.65 / 24.93 | 10.17 / 15.77 | 0.60 / 0.61 |
| P\|P | 11.99 / 23.91 | 9.49 / 17.88 | **18.79** / **34.50** | 11.96 / 21.99 | 6.75 / 12.80 | 6.62 / 12.39 | 0.36 / 0.37 |
| SP\|S | 15.55 / 26.11 | – / – | **17.51** / **31.83** | – / – | 10.74 / 18.09 | 8.88 / 15.04 | 0.61 / 0.57 |
| SP\|SS | 25.38 / 43.35 | – / – | **26.85** / **47.74** | – / – | 17.74 / 29.78 | 11.97 / 19.72 | 0.66 / 0.62 |
| SP\|P | 11.81 / 23.19 | 7.80 / 17.22 | **18.92** / **37.75** | 12.36 / 22.73 | 7.73 / 14.85 | 7.25 / 12.65 | 0.41 / 0.39 |
| SP\|SP | 13.18 / 28.10 | 7.75 / 16.87 | **21.52** / **42.94** | 12.56 / 24.10 | 9.25 / 17.60 | 8.45 / 15.14 | 0.43 / 0.41 |
| D\|S | 14.62 / 29.09 | – / – | **15.58** / **30.59** | – / – | 6.77 / 12.41 | 6.63 / 11.69 | 0.43 / 0.41 |
| D\|SS | 22.07 / 41.64 | – / – | **23.35** / **43.99** | – / – | 11.91 / 22.13 | 7.73 / 12.95 | 0.51 / 0.50 |
| D\|P | 8.41 / 16.65 | 7.42 / 16.29 | **13.48** / **26.45** | 9.94 / 19.29 | 5.87 / 11.20 | 5.87 / 11.43 | 0.44 / 0.43 |
| D\|SP | 9.25 / 17.68 | 6.26 / 16.59 | **16.11** / **31.98** | 10.16 / 20.23 | 6.28 / 12.38 | 6.12 / 11.48 | 0.39 / 0.39 |
| D\|D | 4.26 / 8.20 | 3.76 / 7.73 | **10.45** / **20.74** | 8.11 / 16.17 | 4.01 / 7.39 | 3.15 / 6.20 | 0.38 / 0.36 |
| F\|S | 8.91 / 17.59 | – / – | **10.07** / **19.76** | – / – | 5.04 / 9.44 | 5.61 / 9.32 | 0.56 / 0.48 |
| F\|SS | 14.85 / 29.83 | – / – | **16.41** / **32.26** | – / – | 9.01 / 17.03 | 5.54 / 9.94 | 0.55 / 0.53 |
| F\|P | 4.41 / 8.34 | 5.12 / 11.15 | **10.81** / **21.81** | 6.97 / 13.80 | 3.10 / 6.03 | 4.02 / 7.95 | 0.37 / 0.36 |
| F\|SP | 4.85 / 9.60 | 4.91 / 9.44 | **13.30** / **26.68** | 7.54 / 14.88 | 3.90 / 8.18 | 3.84 / 7.66 | 0.29 / 0.31 |
| F\|D | 2.70 / 5.38 | 3.90 / 7.78 | **8.36** / **16.20** | 7.01 / 14.55 | 2.71 / 5.18 | 2.62 / 5.27 | 0.32 / 0.33 |
| F\|F | 1.50 / 3.14 | 3.39 / 6.66 | 5.26 / 10.53 | **5.95** / **11.73** | 2.25 / 4.32 | 1.97 / 3.81 | 0.38 / 0.37 |
| G\|S | 5.85 / 11.85 | – / – | **7.50** / **15.00** | – / – | 3.83 / 7.24 | 4.34 / 8.07 | 0.58 / 0.54 |
| G\|SS | 10.03 / 20.03 | – / – | **12.64** / **25.98** | – / – | 6.58 / 12.79 | 4.07 / 7.90 | 0.52 / 0.49 |
| G\|P | 2.59 / 4.56 | 4.09 / 8.18 | **9.04** / **17.85** | 6.38 / 14.20 | 2.51 / 4.88 | 2.69 / 5.10 | 0.30 / 0.29 |
| G\|SP | 3.20 / 6.42 | 4.51 / 8.65 | **11.10** / **21.86** | 6.39 / 14.61 | 2.68 / 5.49 | 2.65 / 5.41 | 0.24 / 0.25 |
| G\|D | 1.67 / 3.11 | 3.64 / 7.05 | 5.92 / 11.93 | **6.21** / **13.22** | 2.20 / 4.30 | 1.87 / 3.83 | 0.35 / 0.32 |
| G\|F | 0.82 / 1.63 | 1.70 / 3.28 | 5.19 / 10.39 | **5.50** / **11.37** | 1.68 / 3.16 | 1.56 / 3.30 | 0.31 / 0.29 |
| G\|G | 0.60 / 1.20 | 1.65 / 3.13 | 4.23 / 8.98 | **4.51** / **9.16** | 1.08 / 2.38 | 1.14 / 2.32 | 0.25 / 0.26 |
| H\|S | 3.95 / 7.57 | – / – | **5.69** / **11.37** | – / – | 3.02 / 5.87 | 3.24 / 5.92 | 0.57 / 0.52 |
| H\|SS | 7.01 / 13.74 | – / – | **9.96** / **19.93** | – / – | 5.29 / 9.75 | 2.97 / 5.33 | 0.53 / 0.49 |
| H\|P | 1.69 / 3.28 | 3.27 / 6.62 | **7.64** / **15.01** | 5.54 / 11.31 | 2.19 / 4.34 | 2.11 / 3.96 | 0.29 / 0.29 |
| H\|SP | 2.16 / 4.24 | 3.78 / 7.39 | **8.20** / **17.44** | 5.86 / 11.88 | 1.96 / 4.53 | 2.20 / 4.27 | 0.27 / 0.26 |
| H\|D | 0.78 / 1.67 | 2.92 / 6.09 | **5.51** / **11.03** | 5.39 / 10.69 | 1.92 / 3.36 | 1.44 / 3.24 | 0.35 / 0.30 |
| H\|F | 0.61 / 1.21 | 1.56 / 3.19 | 5.05 / **10.56** | **5.19** / 10.52 | 1.20 / 2.36 | 1.13 / 2.30 | 0.23 / 0.22 |
| I\|S | 2.68 / 5.38 | – / – | **4.74** / **9.51** | – / – | 2.25 / 4.21 | 2.46 / 4.79 | 0.52 / 0.50 |
| I\|SS | 4.26 / 8.60 | – / – | **8.25** / **16.47** | – / – | 4.20 / 8.50 | 2.05 / 3.81 | 0.51 / 0.52 |
| I\|P | 0.86 / 1.73 | 2.68 / 5.18 | **5.80** / **11.37** | 4.91 / 10.66 | 1.82 / 3.37 | 1.68 / 3.37 | 0.31 / 0.30 |
| I\|SP | 1.08 / 2.07 | 3.13 / 6.10 | **7.43** / **14.43** | 5.07 / 11.15 | 1.79 / 3.76 | 1.58 / 3.27 | 0.24 / 0.26 |
| I\|D | 0.58 / 1.14 | 1.57 / 2.84 | **5.19** / **10.24** | 5.03 / 9.62 | 1.16 / 2.32 | 1.13 / 2.28 | 0.22 / 0.23 |
| J\|S | 1.87 / 3.60 | – / – | **4.01** / **8.03** | – / – | 1.86 / 3.54 | 1.63 / 2.91 | 0.46 / 0.44 |
| J\|SS | 3.33 / 6.73 | – / – | **7.39** / **14.60** | – / – | 2.91 / 5.05 | 1.57 / 3.06 | 0.39 / 0.35 |
| J\|P | 0.46 / 1.31 | 2.20 / 4.38 | **5.60** / **11.47** | 4.53 / 9.89 | 1.62 / 2.90 | 1.32 / 2.61 | 0.29 / 0.25 |
| J\|SP | 0.74 / 1.62 | 1.39 / 2.77 | **6.91** / **13.47** | 4.50 / 9.42 | 1.11 / 2.32 | 1.09 / 2.33 | 0.16 / 0.17 |
| K\|S | 1.33 / 2.57 | – / – | **3.50** / **7.05** | – / – | 1.31 / 2.17 | 1.42 / 2.57 | 0.41 / 0.36 |
| K\|SS | 2.42 / 4.85 | – / – | **6.21** / **12.31** | – / – | 2.69 / 5.14 | 1.09 / 2.38 | 0.43 / 0.42 |

**different centers, nprim = 2** (1e9 integrals/s, FP64 / FP32; bold: fastest; VRR_FR/HRR_FR: frame rotation)

| pair | ORIG_VRR | ORIG_HRR | VRR | HRR | VRR_FR | HRR_FR | ALT / OS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 10.65 / 21.36 | – / – | **11.81** / **23.29** | – / – | 8.97 / 16.07 | 9.77 / 22.21 | 0.83 / 0.95 |
| P\|SS | **23.04** / 41.58 | – / – | 22.48 / **42.90** | – / – | 15.33 / 27.59 | 12.19 / 28.49 | 0.68 / 0.66 |
| P\|P | 12.62 / 25.13 | 11.21 / 21.00 | **17.60** / **35.77** | 14.52 / 26.80 | 6.92 / 13.10 | 10.93 / 18.17 | 0.62 / 0.51 |
| SP\|S | 13.57 / 24.55 | – / – | **15.26** / **31.22** | – / – | 11.51 / 20.76 | 10.17 / 26.21 | 0.75 / 0.84 |
| SP\|SS | 22.07 / 41.19 | – / – | **23.70** / **44.64** | – / – | 17.22 / 31.00 | 16.93 / 22.57 | 0.73 / 0.69 |
| SP\|P | 11.92 / 23.29 | 9.43 / 19.26 | **18.46** / **36.24** | 15.08 / 28.55 | 7.72 / 15.22 | 11.92 / 18.09 | 0.65 / 0.50 |
| SP\|SP | 12.94 / 27.04 | 9.15 / 19.24 | **19.46** / **39.00** | 15.02 / 30.34 | 9.43 / 18.28 | 13.43 / 25.36 | 0.69 / 0.65 |
| D\|S | 14.32 / 27.74 | – / – | **14.99** / **29.95** | – / – | 6.99 / 13.23 | 10.96 / 16.33 | 0.73 / 0.55 |
| D\|SS | 20.03 / **40.44** | – / – | **20.72** / 39.66 | – / – | 11.03 / 20.80 | 12.35 / 20.93 | 0.60 / 0.53 |
| D\|P | 8.35 / 16.64 | 9.39 / 20.63 | **13.00** / **25.89** | 11.93 / 24.12 | 5.77 / 11.39 | 10.20 / 19.37 | 0.78 / 0.75 |
| D\|SP | 8.52 / 17.18 | 8.60 / 19.62 | **14.51** / **30.37** | 12.75 / 25.41 | 6.19 / 12.14 | 11.05 / 20.68 | 0.76 / 0.68 |
| D\|D | 4.22 / 8.52 | 4.99 / 10.00 | 9.92 / 19.94 | **10.27** / **21.60** | 3.97 / 7.79 | 5.83 / 11.33 | 0.57 / 0.52 |
| F\|S | 8.74 / 17.34 | – / – | **10.04** / **20.02** | – / – | 5.17 / 9.69 | 9.45 / 14.51 | 0.94 / 0.72 |
| F\|SS | 14.78 / 29.07 | – / – | **15.30** / **31.53** | – / – | 7.43 / 14.46 | 9.67 / 17.30 | 0.63 / 0.55 |
| F\|P | 4.31 / 8.58 | 6.29 / 14.17 | **10.46** / **20.88** | 9.30 / 19.04 | 3.44 / 6.89 | 7.29 / 14.79 | 0.70 / 0.71 |
| F\|SP | 4.72 / 9.51 | 6.34 / 12.34 | **11.76** / **24.60** | 10.65 / 21.86 | 4.01 / 8.27 | 7.33 / 13.60 | 0.62 / 0.55 |
| F\|D | 2.60 / 5.04 | 4.99 / 10.19 | 8.08 / 15.94 | **9.57** / **18.63** | 2.77 / 5.33 | 4.96 / 9.71 | 0.52 / 0.52 |
| F\|F | 1.49 / 3.38 | 4.23 / 8.15 | 5.39 / 10.53 | **8.21** / **16.34** | 2.42 / 4.62 | 3.63 / 7.26 | 0.44 / 0.44 |
| G\|S | 5.82 / 11.59 | – / – | **7.59** / **15.27** | – / – | 4.04 / 7.45 | 7.39 / 13.61 | 0.97 / 0.89 |
| G\|SS | 9.89 / 20.02 | – / – | **12.25** / **25.26** | – / – | 5.56 / 10.92 | 7.27 / 13.86 | 0.59 / 0.55 |
| G\|P | 2.52 / 4.66 | 4.85 / 9.79 | **8.70** / **17.17** | 8.08 / 16.58 | 2.66 / 5.19 | 5.00 / 9.39 | 0.57 / 0.55 |
| G\|SP | 3.13 / 6.15 | 5.51 / 10.75 | **10.37** / **20.97** | 8.81 / 18.21 | 2.70 / 5.57 | 4.95 / 9.75 | 0.48 / 0.46 |
| G\|D | 1.66 / 3.07 | 4.33 / 8.29 | 6.11 / 12.25 | **8.56** / **17.87** | 2.31 / 4.42 | 3.58 / 6.79 | 0.42 / 0.38 |
| G\|F | 0.82 / 1.63 | 2.53 / 4.90 | 5.41 / 10.57 | **7.54** / **15.14** | 1.51 / 2.92 | 3.07 / 6.33 | 0.41 / 0.42 |
| G\|G | 0.64 / 1.27 | 2.42 / 4.66 | 4.23 / 8.57 | **6.19** / **12.10** | 1.14 / 2.41 | 2.20 / 4.50 | 0.36 / 0.37 |
| H\|S | 3.93 / 7.49 | – / – | 5.65 / **11.25** | – / – | 3.10 / 5.98 | **5.76** / 10.52 | 1.02 / 0.93 |
| H\|SS | 6.52 / 12.22 | – / – | **9.14** / **18.50** | – / – | 4.65 / 9.02 | 5.15 / 9.70 | 0.56 / 0.52 |
| H\|P | 1.73 / 3.37 | 3.82 / 7.91 | **7.12** / **14.42** | 6.97 / 14.17 | 2.23 / 4.13 | 3.91 / 7.49 | 0.55 / 0.52 |
| H\|SP | 2.22 / 4.17 | 4.35 / 8.50 | **8.31** / **16.85** | 7.70 / 15.77 | 2.08 / 4.61 | 3.96 / 7.75 | 0.48 / 0.46 |
| H\|D | 0.78 / 1.61 | 3.67 / 7.41 | 5.64 / 11.31 | **7.20** / **14.78** | 1.86 / 3.41 | 2.79 / 6.08 | 0.39 / 0.41 |
| H\|F | 0.61 / 1.22 | 2.29 / 4.62 | 4.89 / 9.86 | **6.68** / **13.68** | 1.17 / 2.35 | 2.19 / 4.46 | 0.33 / 0.33 |
| I\|S | 2.63 / 5.29 | – / – | **4.68** / **9.32** | – / – | 2.30 / 4.38 | 4.23 / 8.32 | 0.90 / 0.89 |
| I\|SS | 4.23 / 8.55 | – / – | **8.07** / **15.86** | – / – | 3.43 / 6.90 | 3.56 / 6.91 | 0.44 / 0.44 |
| I\|P | 0.88 / 1.74 | 2.96 / 5.92 | 5.94 / 11.67 | **6.10** / **12.54** | 1.91 / 3.58 | 3.18 / 6.20 | 0.52 / 0.49 |
| I\|SP | 1.11 / 2.17 | 3.60 / 7.07 | **7.34** / **14.39** | 6.03 / 14.00 | 1.77 / 3.65 | 3.00 / 6.28 | 0.41 / 0.44 |
| I\|D | 0.58 / 1.14 | 2.20 / 4.10 | 5.35 / 10.39 | **5.61** / **11.41** | 1.14 / 2.06 | 2.20 / 4.42 | 0.39 / 0.39 |
| J\|S | 1.87 / 3.61 | – / – | **4.01** / **7.94** | – / – | 1.88 / 3.56 | 2.84 / 5.34 | 0.71 / 0.67 |
| J\|SS | 3.22 / 6.41 | – / – | **7.31** / **14.31** | – / – | 2.72 / 4.84 | 2.86 / 5.69 | 0.39 / 0.40 |
| J\|P | 0.53 / 1.34 | 2.46 / 4.72 | **5.53** / **10.93** | 4.78 / 10.23 | 1.59 / 2.90 | 2.51 / 5.02 | 0.45 / 0.46 |
| J\|SP | 0.79 / 1.60 | 1.96 / 3.85 | **6.80** / **13.22** | 5.46 / 11.15 | 1.14 / 2.33 | 2.08 / 4.43 | 0.31 / 0.34 |
| K\|S | 1.40 / 2.73 | – / – | **3.50** / **7.04** | – / – | 1.45 / 2.53 | 2.39 / 4.67 | 0.68 / 0.66 |
| K\|SS | 2.43 / 4.88 | – / – | **6.01** / **11.85** | – / – | 2.18 / 4.05 | 2.04 / 4.46 | 0.36 / 0.38 |

**different centers, nprim = 10** (1e9 integrals/s, FP64 / FP32; bold: fastest; VRR_FR/HRR_FR: frame rotation)

| pair | ORIG_VRR | ORIG_HRR | VRR | HRR | VRR_FR | HRR_FR | ALT / OS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 11.50 / 21.10 | – / – | 12.89 / 23.57 | – / – | 9.50 / 18.41 | **18.83** / **42.07** | 1.46 / 1.78 |
| P\|SS | 22.48 / 42.08 | – / – | 21.75 / 41.49 | – / – | 15.76 / 30.01 | **28.58** / **69.33** | 1.31 / 1.67 |
| P\|P | 12.67 / 25.20 | 13.90 / 24.68 | 17.01 / 34.18 | 16.72 / 35.51 | 7.04 / 13.82 | **26.70** / **47.29** | 1.57 / 1.33 |
| SP\|S | 13.98 / 24.44 | – / – | 17.39 / 30.56 | – / – | 12.18 / 23.66 | **22.39** / **52.21** | 1.29 / 1.71 |
| SP\|SS | 20.28 / 40.64 | – / – | 21.62 / 41.79 | – / – | 16.82 / 32.73 | **36.16** / **58.36** | 1.67 / 1.40 |
| SP\|P | 12.92 / 25.21 | 12.53 / 24.61 | 17.46 / 35.72 | 18.74 / 37.63 | 7.48 / 15.58 | **25.05** / **51.77** | 1.34 / 1.38 |
| SP\|SP | 13.58 / 28.45 | 12.91 / 25.90 | 19.11 / 37.23 | 19.94 / 38.17 | 8.80 / 18.94 | **26.38** / **52.50** | 1.32 / 1.38 |
| D\|S | 14.14 / 28.28 | – / – | 14.33 / 29.03 | – / – | 7.13 / 13.99 | **22.24** / **37.92** | 1.55 / 1.31 |
| D\|SS | 19.29 / 39.80 | – / – | 18.62 / 35.93 | – / – | 10.31 / 20.70 | **24.96** / **53.91** | 1.34 / 1.50 |
| D\|P | 8.33 / 16.74 | 13.16 / 26.46 | 12.34 / 25.38 | 15.32 / 30.63 | 5.40 / 11.70 | **25.46** / **44.76** | 1.66 / 1.46 |
| D\|SP | 8.38 / 16.79 | 11.90 / 28.93 | 15.01 / 29.77 | 17.28 / 35.18 | 5.91 / 11.33 | **27.00** / **51.43** | 1.56 / 1.46 |
| D\|D | 4.26 / 8.84 | 6.65 / 13.68 | 9.60 / 19.53 | 14.09 / 27.54 | 4.21 / 8.49 | **19.16** / **35.50** | 1.36 / 1.29 |
| F\|S | 8.68 / 17.20 | – / – | 10.02 / 20.06 | – / – | 5.34 / 10.17 | **20.80** / **35.39** | 2.08 / 1.76 |
| F\|SS | 14.66 / 29.66 | – / – | 14.67 / 31.09 | – / – | 7.07 / 12.49 | **22.46** / **42.82** | 1.53 / 1.38 |
| F\|P | 4.30 / 8.82 | 8.57 / 18.99 | 10.10 / 20.38 | 12.87 / 25.86 | 4.17 / 8.19 | **22.03** / **41.08** | 1.71 / 1.59 |
| F\|SP | 4.29 / 9.51 | 8.22 / 16.10 | 12.27 / 24.60 | 14.88 / 29.90 | 4.32 / 7.37 | **22.20** / **41.26** | 1.49 / 1.38 |
| F\|D | 2.58 / 5.35 | 6.57 / 14.02 | 9.02 / 17.88 | 12.86 / 25.95 | 3.17 / 6.41 | **17.54** / **33.53** | 1.36 / 1.29 |
| F\|F | 1.50 / 3.58 | 5.48 / 11.06 | 6.81 / 13.76 | 12.26 / 24.68 | 2.45 / 4.81 | **13.51** / **27.15** | 1.10 / 1.10 |
| G\|S | 5.80 / 11.53 | – / – | 7.49 / 15.65 | – / – | 3.91 / 7.88 | **17.20** / **32.77** | 2.29 / 2.09 |
| G\|SS | 9.81 / 20.59 | – / – | 12.31 / 24.13 | – / – | 5.28 / 9.77 | **18.90** / **35.17** | 1.53 / 1.46 |
| G\|P | 2.60 / 5.29 | 5.91 / 11.62 | 8.37 / 16.74 | 10.01 / 20.12 | 2.94 / 5.89 | **17.02** / **31.30** | 1.70 / 1.56 |
| G\|SP | 3.13 / 6.45 | 6.91 / 14.22 | 10.30 / 20.67 | 11.84 / 24.14 | 3.17 / 6.32 | **15.10** / **31.33** | 1.28 / 1.30 |
| G\|D | 1.74 / 3.07 | 5.51 / 10.41 | 7.58 / 15.26 | 11.71 / 24.05 | 2.28 / 4.55 | **13.43** / **26.33** | 1.15 / 1.09 |
| G\|F | 0.82 / 1.64 | 4.36 / 8.84 | 6.23 / 13.52 | 11.32 / 23.38 | 1.21 / 2.59 | **11.96** / **25.23** | 1.06 / 1.08 |
| G\|G | 0.68 / 1.35 | 4.16 / 8.03 | 5.33 / 10.70 | **10.89** / **21.79** | 1.19 / 2.39 | 9.10 / 18.52 | 0.84 / 0.85 |
| H\|S | 3.92 / 7.15 | – / – | 5.50 / 11.34 | – / – | 3.14 / 6.07 | **14.63** / **26.22** | 2.66 / 2.31 |
| H\|SS | 6.28 / 12.36 | – / – | 8.99 / 18.05 | – / – | 4.26 / 8.54 | **13.20** / **27.91** | 1.47 / 1.55 |
| H\|P | 1.88 / 3.59 | 4.47 / 9.27 | 7.49 / 15.12 | 8.77 / 17.92 | 2.33 / 4.61 | **13.51** / **24.93** | 1.54 / 1.39 |
| H\|SP | 2.28 / 4.38 | 5.20 / 10.31 | 9.09 / 18.55 | 10.29 / 21.04 | 1.89 / 3.44 | **13.30** / **26.79** | 1.29 / 1.27 |
| H\|D | 0.78 / 1.57 | 4.65 / 9.24 | 6.56 / 13.48 | 10.11 / 20.89 | 1.37 / 2.68 | **11.07** / **24.60** | 1.09 / 1.18 |
| H\|F | 0.62 / 1.24 | 4.06 / 7.96 | 6.01 / 12.29 | **10.74** / **21.86** | 1.10 / 2.22 | 9.13 / 18.56 | 0.85 / 0.85 |
| I\|S | 2.48 / 5.31 | – / – | 4.56 / 9.14 | – / – | 2.33 / 4.31 | **12.13** / **23.23** | 2.66 / 2.54 |
| I\|SS | 4.22 / 8.68 | – / – | 7.86 / 15.72 | – / – | 2.99 / 5.86 | **8.66** / **22.09** | 1.10 / 1.40 |
| I\|P | 0.90 / 1.79 | 3.32 / 7.09 | 6.49 / 12.52 | 7.70 / 15.60 | 1.81 / 3.67 | **11.62** / **22.95** | 1.51 / 1.47 |
| I\|SP | 1.14 / 2.27 | 4.10 / 8.31 | 7.87 / 16.67 | 8.95 / 18.66 | 1.46 / 2.81 | **10.99** / **22.85** | 1.23 / 1.22 |
| I\|D | 0.57 / 1.14 | 3.45 / 6.70 | 5.90 / 12.84 | 8.83 / 18.07 | 1.06 / 1.96 | **9.04** / **18.18** | 1.02 / 1.01 |
| J\|S | 1.98 / 3.94 | – / – | 3.94 / 7.89 | – / – | 1.69 / 3.41 | **6.94** / **16.61** | 1.76 / 2.11 |
| J\|SS | 3.24 / 6.47 | – / – | 7.05 / 14.22 | – / – | 2.13 / 4.21 | **9.45** / **18.72** | 1.34 / 1.32 |
| J\|P | 0.64 / 1.37 | 2.67 / 5.23 | 5.90 / 11.93 | 6.78 / 13.77 | 1.07 / 2.12 | **9.57** / **19.01** | 1.41 / 1.38 |
| J\|SP | 0.85 / 1.59 | 2.96 / 5.88 | 7.39 / 15.24 | **8.14** / 16.40 | 1.03 / 2.00 | 8.08 / **17.01** | 0.99 / 1.04 |
| K\|S | 1.50 / 2.83 | – / – | 3.51 / 6.99 | – / – | 1.26 / 2.47 | **6.05** / **14.48** | 1.72 / 2.07 |
| K\|SS | 2.38 / 4.83 | – / – | 6.04 / 12.10 | – / – | 1.30 / 3.00 | **6.77** / **14.67** | 1.12 / 1.21 |

**different centers, nprim = 30** (1e9 integrals/s, FP64 / FP32; bold: fastest; VRR_FR/HRR_FR: frame rotation)

| pair | ORIG_VRR | ORIG_HRR | VRR | HRR | VRR_FR | HRR_FR | ALT / OS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 12.02 / 21.21 | – / – | 13.52 / 24.58 | – / – | 9.72 / 18.89 | **22.42** / **45.38** | 1.66 / 1.85 |
| P\|SS | 22.86 / 41.63 | – / – | 21.91 / 41.96 | – / – | 15.94 / 30.59 | **36.82** / **84.68** | 1.68 / 2.02 |
| P\|P | 12.88 / 26.04 | 15.20 / 26.19 | 16.81 / 34.89 | 18.56 / 38.40 | 7.07 / 13.86 | **37.28** / **64.52** | 2.01 / 1.68 |
| SP\|S | 14.61 / 24.32 | – / – | 17.46 / 31.50 | – / – | 12.39 / 24.27 | **27.88** / **58.93** | 1.60 / 1.87 |
| SP\|SS | 20.21 / 40.30 | – / – | 21.42 / 41.65 | – / – | 16.79 / 32.88 | **47.41** / **81.70** | 2.21 / 1.96 |
| SP\|P | 12.48 / 26.46 | 13.18 / 27.80 | 18.75 / 35.84 | 20.11 / 40.44 | 7.66 / 15.63 | **31.29** / **75.74** | 1.56 / 1.87 |
| SP\|SP | 13.79 / 27.28 | 14.20 / 30.13 | 20.40 / 36.14 | 21.67 / 40.74 | 9.05 / 19.00 | **31.68** / **64.21** | 1.46 / 1.58 |
| D\|S | 14.51 / 28.52 | – / – | 14.57 / 29.14 | – / – | 7.20 / 14.08 | **27.60** / **49.18** | 1.89 / 1.69 |
| D\|SS | 19.30 / 40.89 | – / – | 20.14 / 36.49 | – / – | 10.58 / 21.12 | **30.67** / **74.07** | 1.52 / 2.03 |
| D\|P | 8.36 / 16.70 | 14.03 / 27.76 | 12.99 / 26.04 | 16.17 / 32.24 | 5.52 / 11.75 | **34.44** / **57.21** | 2.13 / 1.77 |
| D\|SP | 8.10 / 16.58 | 13.35 / 31.02 | 15.94 / 31.74 | 18.68 / 37.48 | 6.05 / 11.53 | **35.85** / **68.01** | 1.92 / 1.81 |
| D\|D | 4.18 / 8.97 | 7.03 / 14.36 | 10.01 / 20.25 | 15.19 / 29.28 | 4.29 / 8.68 | **31.49** / **56.64** | 2.07 / 1.93 |
| F\|S | 8.66 / 17.19 | – / – | 10.05 / 20.10 | – / – | 5.36 / 10.21 | **26.90** / **46.07** | 2.68 / 2.29 |
| F\|SS | 14.48 / 29.40 | – / – | 15.58 / 30.28 | – / – | 7.21 / 12.11 | **29.48** / **55.26** | 1.89 / 1.83 |
| F\|P | 4.15 / 9.01 | 9.02 / 18.37 | 10.56 / 21.04 | 13.74 / 27.38 | 4.24 / 8.34 | **32.63** / **60.40** | 2.38 / 2.21 |
| F\|SP | 4.53 / 9.79 | 8.72 / 17.42 | 12.88 / 25.80 | 15.99 / 32.33 | 4.48 / 7.49 | **33.61** / **61.96** | 2.10 / 1.92 |
| F\|D | 2.61 / 5.42 | 6.97 / 14.99 | 9.40 / 18.77 | 13.75 / 27.62 | 3.30 / 6.63 | **30.24** / **56.63** | 2.20 / 2.05 |
| F\|F | 1.50 / 3.60 | 5.82 / 11.77 | 7.14 / 14.41 | 13.28 / 26.93 | 2.62 / 5.18 | **25.22** / **50.38** | 1.90 / 1.87 |
| G\|S | 5.81 / 11.49 | – / – | 7.71 / 15.68 | – / – | 4.00 / 7.97 | **22.73** / **42.56** | 2.95 / 2.71 |
| G\|SS | 9.69 / 20.49 | – / – | 12.98 / 25.44 | – / – | 5.37 / 9.88 | **25.74** / **47.87** | 1.98 / 1.88 |
| G\|P | 2.64 / 5.41 | 6.07 / 11.96 | 8.60 / 17.23 | 10.40 / 20.90 | 3.03 / 6.12 | **28.31** / **51.13** | 2.72 / 2.45 |
| G\|SP | 3.16 / 6.51 | 7.18 / 13.93 | 10.72 / 21.51 | 12.59 / 25.38 | 3.33 / 6.65 | **23.98** / **48.19** | 1.90 / 1.90 |
| G\|D | 1.77 / 3.07 | 5.78 / 10.96 | 8.07 / 16.02 | 12.59 / 25.55 | 2.44 / 4.87 | **25.22** / **50.20** | 2.00 / 1.97 |
| G\|F | 0.82 / 1.64 | 5.07 / 10.26 | 6.99 / 14.08 | 12.75 / 25.44 | 1.21 / 2.61 | **24.57** / **49.85** | 1.93 / 1.96 |
| G\|G | 0.68 / 1.36 | 4.63 / 9.07 | 5.90 / 11.90 | 12.49 / 25.03 | 1.19 / 2.39 | **18.98** / **38.70** | 1.52 / 1.55 |
| H\|S | 4.03 / 7.47 | – / – | 5.63 / 11.39 | – / – | 3.18 / 6.02 | **19.84** / **36.70** | 3.52 / 3.22 |
| H\|SS | 6.24 / 11.97 | – / – | 9.31 / 18.79 | – / – | 4.28 / 8.61 | **18.13** / **40.74** | 1.95 / 2.17 |
| H\|P | 1.93 / 3.61 | 4.58 / 9.65 | 7.76 / 15.59 | 9.22 / 18.66 | 2.44 / 4.85 | **23.09** / **42.15** | 2.51 / 2.26 |
| H\|SP | 2.30 / 4.39 | 5.37 / 10.84 | 9.48 / 19.23 | 11.01 / 22.17 | 2.02 / 3.47 | **21.51** / **43.58** | 1.95 / 1.97 |
| H\|D | 0.78 / 1.56 | 4.89 / 9.70 | 7.25 / 14.47 | 10.96 / 22.29 | 1.36 / 2.66 | **22.49** / **48.19** | 2.05 / 2.16 |
| H\|F | 0.63 / 1.25 | 4.50 / 9.08 | 6.74 / 13.66 | 11.89 / 24.31 | 1.10 / 2.23 | **19.22** / **39.26** | 1.62 / 1.62 |
| I\|S | 2.56 / 5.33 | – / – | 4.64 / 9.27 | – / – | 2.38 / 4.44 | **17.14** / **32.73** | 3.69 / 3.53 |
| I\|SS | 4.27 / 8.66 | – / – | 8.11 / 16.20 | – / – | 3.06 / 6.07 | **11.42** / **34.82** | 1.41 / 2.15 |
| I\|P | 0.91 / 1.80 | 3.41 / 7.27 | 6.78 / 13.43 | 8.06 / 16.15 | 1.95 / 3.92 | **20.93** / **41.75** | 2.60 / 2.58 |
| I\|SP | 1.15 / 2.28 | 4.25 / 8.44 | 8.37 / 17.47 | 9.75 / 19.85 | 1.53 / 2.91 | **19.91** / **41.00** | 2.04 / 2.07 |
| I\|D | 0.57 / 1.14 | 3.77 / 7.41 | 6.71 / 14.09 | 9.72 / 20.19 | 1.06 / 1.94 | **18.48** / **37.66** | 1.90 / 1.87 |
| J\|S | 2.01 / 3.99 | – / – | 4.00 / 8.00 | – / – | 1.78 / 3.57 | **9.32** / **25.77** | 2.33 / 3.22 |
| J\|SS | 3.25 / 6.47 | – / – | 7.24 / 14.60 | – / – | 2.26 / 4.48 | **15.23** / **30.64** | 2.10 / 2.10 |
| J\|P | 0.68 / 1.37 | 2.74 / 5.32 | 6.29 / 12.77 | 7.33 / 14.78 | 1.07 / 2.13 | **17.59** / **35.76** | 2.40 / 2.42 |
| J\|SP | 0.87 / 1.59 | 3.22 / 6.42 | 7.59 / 16.03 | 8.74 / 18.22 | 1.04 / 1.99 | **15.48** / **32.96** | 1.77 / 1.81 |
| K\|S | 1.52 / 2.90 | – / – | 3.54 / 7.11 | – / – | 1.32 / 2.71 | **8.16** / **22.49** | 2.30 / 3.16 |
| K\|SS | 2.38 / 4.84 | – / – | 6.32 / 12.68 | – / – | 1.31 / 3.14 | **11.17** / **23.89** | 1.77 / 1.88 |

**same centers, nprim = 1** (1e9 integrals/s, FP64 / FP32; bold: fastest; VRR_SHG/HRR_SHG: solid-harmonic separation)

| pair | ORIG_VRR | ORIG_HRR | VRR | HRR | VRR_SHG | HRR_SHG | ALT / OS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 14.80 / 27.10 | – / – | 14.88 / 27.03 | – / – | 15.23 / **30.69** | **15.29** / 29.33 | 1.03 / 1.14 |
| P\|SS | 27.85 / 44.31 | – / – | 27.26 / 45.31 | – / – | **27.99** / **47.85** | 14.64 / 34.28 | 1.03 / 1.06 |
| P\|P | 23.74 / 41.50 | 14.12 / 27.75 | 24.12 / **47.39** | 14.67 / 26.79 | **25.59** / 46.58 | 18.57 / 36.49 | 1.06 / 0.98 |
| SP\|S | 16.48 / 30.00 | – / – | 16.72 / 30.80 | – / – | **17.15** / **32.51** | 14.92 / 28.43 | 1.03 / 1.06 |
| SP\|SS | 27.08 / 46.09 | – / – | 27.46 / 47.65 | – / – | **27.51** / **51.04** | 18.48 / 31.77 | 1.00 / 1.07 |
| SP\|P | 20.40 / 39.24 | 14.00 / 23.14 | **24.48** / 48.36 | 15.16 / 28.40 | 24.36 / **50.95** | 20.04 / 36.97 | 1.00 / 1.05 |
| SP\|SP | 26.20 / 50.98 | 13.06 / 26.13 | **27.20** / 53.92 | 15.09 / 29.06 | 24.29 / **55.18** | 21.30 / 37.12 | 0.89 / 1.02 |
| D\|S | 17.12 / 33.97 | – / – | 17.32 / 33.61 | – / – | **17.96** / **37.62** | 15.79 / 29.05 | 1.04 / 1.12 |
| D\|SS | 24.49 / 49.70 | – / – | 25.51 / 51.14 | – / – | **25.63** / **51.98** | 19.66 / 26.76 | 1.00 / 1.02 |
| D\|P | 25.22 / 51.39 | 11.33 / 27.36 | 24.73 / 51.63 | 16.23 / 31.56 | **25.57** / **51.85** | 21.85 / 38.99 | 1.03 / 1.00 |
| D\|SP | 16.98 / 42.17 | 8.71 / 25.89 | 17.68 / 41.49 | 13.88 / 28.91 | **20.94** / **44.75** | 18.23 / 40.04 | 1.18 / 1.08 |
| D\|D | 13.63 / 47.42 | 9.38 / 29.97 | **14.10** / **49.81** | 12.29 / 32.63 | 14.08 / 48.04 | 14.09 / 40.45 | 1.00 / 0.96 |
| F\|S | 14.05 / 32.01 | – / – | 21.46 / 38.49 | – / – | **22.49** / **43.45** | 18.25 / 25.54 | 1.05 / 1.13 |
| F\|SS | 22.75 / 48.40 | – / – | **24.47** / **51.70** | – / – | 23.49 / 49.10 | 19.18 / 34.88 | 0.96 / 0.95 |
| F\|P | 16.48 / 43.43 | 8.79 / 28.07 | 16.64 / **45.76** | 12.47 / 30.07 | **16.77** / 42.05 | 15.47 / 40.29 | 1.01 / 0.92 |
| F\|SP | 13.29 / 34.48 | 7.03 / 18.80 | **13.88** / **36.48** | 9.98 / 25.61 | 13.78 / 35.74 | 13.25 / 33.80 | 0.99 / 0.98 |
| F\|D | 13.49 / 34.54 | 9.31 / 20.45 | 13.92 / 36.27 | 11.05 / 25.82 | **14.07** / **38.13** | 14.05 / 33.79 | 1.01 / 1.05 |
| F\|F | 12.79 / 25.07 | 9.82 / 19.46 | 13.06 / **31.19** | 9.89 / 21.16 | **13.63** / 30.23 | 13.12 / 29.73 | 1.04 / 0.97 |
| G\|S | 19.70 / 40.34 | – / – | **20.37** / **42.15** | – / – | 16.31 / 32.20 | 14.38 / 26.44 | 0.80 / 0.76 |
| G\|SS | **16.11** / 44.48 | – / – | 15.71 / **45.26** | – / – | 14.61 / 33.45 | 12.53 / 26.54 | 0.93 / 0.74 |
| G\|P | 12.44 / **42.00** | 8.34 / 21.69 | 13.00 / 38.01 | 10.36 / 26.96 | 13.37 / 39.80 | **13.86** / 33.66 | 1.07 / 1.05 |
| G\|SP | 13.63 / 29.59 | 6.96 / 13.95 | 13.73 / **31.79** | 9.15 / 20.60 | **13.96** / 30.46 | 13.44 / 29.04 | 1.02 / 0.96 |
| G\|D | 12.69 / 25.36 | 9.45 / 18.88 | 13.58 / 29.98 | 9.64 / 20.12 | **13.62** / **30.40** | 13.37 / 27.22 | 1.00 / 1.01 |
| G\|F | 11.14 / 25.58 | 8.74 / 17.97 | 11.85 / 27.25 | 9.28 / 20.25 | **13.14** / **32.17** | 12.79 / 26.83 | 1.11 / 1.18 |
| G\|G | 9.23 / 23.61 | 5.67 / 11.29 | 9.22 / 24.72 | 8.62 / 18.92 | **11.73** / **30.15** | 11.30 / 25.92 | 1.27 / 1.22 |
| H\|S | 13.67 / 29.56 | – / – | **14.37** / **32.24** | – / – | 13.43 / 26.77 | 12.68 / 26.16 | 0.93 / 0.83 |
| H\|SS | 13.73 / 37.04 | – / – | **13.83** / **38.09** | – / – | 12.59 / 25.21 | 10.04 / 20.71 | 0.91 / 0.66 |
| H\|P | 12.40 / 25.80 | 7.95 / 16.61 | 13.54 / 29.26 | 8.60 / 19.09 | 13.59 / **31.39** | **13.79** / 30.59 | 1.02 / 1.07 |
| H\|SP | 10.85 / 21.63 | 6.29 / 12.50 | **12.62** / **25.61** | 8.27 / 18.10 | 11.69 / 23.84 | 11.92 / 24.30 | 0.94 / 0.95 |
| H\|D | 10.94 / 23.13 | 8.00 / 15.94 | 11.44 / 26.06 | 8.85 / 20.44 | **13.26** / **29.10** | 12.71 / 25.85 | 1.16 / 1.12 |
| H\|F | 9.16 / 23.09 | 5.43 / 11.67 | 9.00 / 23.98 | 8.56 / 18.85 | **11.65** / **29.17** | 11.19 / 25.24 | 1.29 / 1.22 |
| H\|G | 7.44 / 18.18 | 4.83 / 11.71 | 5.94 / 18.57 | 5.93 / 13.35 | **8.88** / **22.30** | 8.69 / 20.17 | 1.49 / 1.20 |
| H\|H | 6.89 / 13.58 | 4.36 / 9.48 | 5.78 / 17.26 | 4.99 / 10.83 | **7.56** / **21.91** | 7.30 / 18.52 | 1.31 / 1.27 |
| I\|S | 10.46 / 20.92 | – / – | **11.30** / **22.42** | – / – | 10.72 / 21.68 | 10.54 / 21.19 | 0.95 / 0.97 |
| I\|SS | 11.93 / 25.35 | – / – | **13.60** / **31.99** | – / – | 10.74 / 21.00 | 7.19 / 14.21 | 0.79 / 0.66 |
| I\|P | 9.81 / 20.31 | 6.50 / 13.28 | 11.15 / 23.47 | 7.88 / 16.59 | 12.26 / 24.61 | **12.38** / **26.28** | 1.11 / 1.12 |
| I\|SP | 8.79 / 18.03 | 5.86 / 11.96 | 10.02 / **21.00** | 7.15 / 15.99 | **10.06** / 19.68 | 9.34 / 18.55 | 1.00 / 0.94 |
| I\|D | 8.78 / 20.76 | 7.27 / 14.59 | 8.80 / 21.61 | 8.19 / 19.92 | 11.72 / **26.17** | **11.86** / 23.19 | 1.35 / 1.21 |
| I\|F | 7.29 / 15.10 | 4.18 / 10.18 | 7.08 / 18.72 | 5.86 / 12.83 | 8.65 / **19.98** | **8.79** / 19.43 | 1.24 / 1.07 |
| I\|G | 6.66 / 16.62 | 4.70 / 9.37 | 6.16 / 16.66 | 4.98 / 10.84 | **8.58** / **20.70** | 7.79 / 17.76 | 1.39 / 1.24 |
| I\|H | 6.32 / 15.25 | 0.42 / 2.36 | 5.76 / 11.70 | 0.39 / 2.37 | 7.89 / **19.26** | **8.09** / 18.58 | 1.41 / 1.65 |
| I\|I | 5.16 / 12.27 | 0.42 / 2.35 | 5.44 / 11.51 | 0.42 / 2.16 | 7.55 / **18.67** | **7.56** / 18.08 | 1.39 / 1.62 |
| J\|S | 5.90 / 11.22 | – / – | **7.83** / **15.17** | – / – | 6.85 / 13.72 | 7.39 / 12.65 | 0.94 / 0.90 |
| J\|SS | 9.33 / 18.92 | – / – | **10.97** / **22.37** | – / – | 8.41 / 16.33 | 6.30 / 12.44 | 0.77 / 0.73 |
| J\|P | 7.95 / 16.66 | 5.82 / 12.01 | 7.90 / 16.50 | 7.04 / 15.66 | **10.65** / **21.81** | 9.64 / 17.83 | 1.35 / 1.32 |
| J\|SP | 7.04 / 15.40 | 5.02 / 10.57 | 7.18 / 15.53 | 6.23 / 14.11 | 7.83 / 16.32 | **8.38** / **17.21** | 1.17 / 1.11 |
| J\|D | 7.61 / 19.49 | 3.57 / 8.74 | 7.84 / 20.54 | 7.43 / 16.88 | 9.61 / **23.01** | **10.43** / 22.19 | 1.33 / 1.12 |
| J\|F | 6.38 / 15.69 | 4.11 / 8.43 | 6.35 / 16.46 | 4.39 / 9.62 | **7.88** / **18.63** | 7.72 / 17.52 | 1.24 / 1.13 |
| J\|G | 6.07 / 14.95 | 0.41 / 2.40 | 5.77 / 12.92 | 0.39 / 2.40 | **7.89** / **19.16** | 7.62 / 17.96 | 1.37 / 1.48 |
| J\|H | 5.11 / 12.13 | 0.41 / 2.33 | 4.36 / 13.21 | 0.38 / 2.41 | **7.13** / **18.46** | 6.96 / 17.86 | 1.64 / 1.40 |
| K\|S | 4.32 / 8.14 | – / – | **6.84** / **13.25** | – / – | 6.38 / 13.18 | 4.96 / 10.79 | 0.93 / 0.99 |
| K\|SS | 7.32 / 15.01 | – / – | **10.54** / **21.70** | – / – | 5.69 / 11.85 | 5.46 / 10.65 | 0.54 / 0.55 |
| K\|P | 6.76 / 14.71 | 5.35 / 10.59 | 7.13 / 15.58 | 6.63 / 14.86 | 8.33 / **17.06** | **8.87** / 16.53 | 1.24 / 1.10 |
| K\|SP | 5.89 / 12.51 | 2.63 / 4.87 | 5.92 / 13.96 | 5.60 / 11.96 | **7.30** / **14.93** | 7.06 / 13.80 | 1.23 / 1.07 |
| K\|D | 5.83 / 14.02 | 3.52 / 7.03 | 5.71 / 14.65 | 4.84 / 10.81 | 7.33 / **16.54** | **7.38** / 16.06 | 1.29 / 1.13 |
| K\|F | 5.85 / 14.51 | 3.62 / 8.08 | 5.27 / 12.30 | 4.72 / 10.15 | **7.91** / **19.21** | 7.75 / 17.58 | 1.50 / 1.56 |
| K\|G | 5.04 / 11.52 | 0.41 / 2.38 | 5.26 / 12.25 | 0.41 / 2.33 | **7.57** / **18.32** | 7.54 / 17.30 | 1.44 / 1.50 |
| L\|S | 3.84 / 7.52 | – / – | **5.67** / **11.25** | – / – | 4.86 / 9.42 | 5.07 / 9.08 | 0.89 / 0.84 |
| L\|SS | 6.01 / 12.71 | – / – | **8.98** / **18.41** | – / – | 5.09 / 9.99 | 4.69 / 9.34 | 0.57 / 0.54 |
| L\|P | 5.18 / 11.44 | 4.28 / 8.44 | 5.26 / 11.72 | 5.70 / 11.94 | 6.79 / 14.05 | **7.36** / **14.87** | 1.29 / 1.25 |
| L\|SP | 5.35 / 11.23 | 2.12 / 4.44 | **6.54** / **13.22** | 5.11 / 11.02 | 5.72 / 11.69 | 6.18 / 13.04 | 0.94 / 0.99 |
| L\|D | 5.65 / 13.05 | 3.33 / 6.87 | 4.93 / 11.41 | 4.59 / 9.46 | 6.59 / 14.87 | **6.87** / **15.07** | 1.39 / 1.32 |
| L\|F | 4.60 / 10.17 | 0.40 / 2.38 | 4.93 / 11.11 | 0.40 / 2.36 | 7.15 / **16.96** | **7.38** / 16.58 | 1.50 / 1.53 |
| M\|S | 2.69 / 5.24 | – / – | **5.03** / **9.80** | – / – | 3.70 / 7.46 | 3.71 / 7.22 | 0.74 / 0.76 |
| M\|SS | 4.66 / 9.96 | – / – | **8.27** / **16.77** | – / – | 4.42 / 8.21 | 4.02 / 7.73 | 0.53 / 0.49 |
| M\|P | 4.73 / 10.21 | 2.33 / 4.87 | 4.76 / 11.78 | 5.28 / 11.29 | 6.39 / 13.17 | **6.76** / **13.78** | 1.28 / 1.17 |
| M\|SP | 4.47 / 9.29 | 1.96 / 4.12 | 4.21 / 8.65 | 4.49 / 9.38 | **5.10** / **10.38** | 4.61 / 8.83 | 1.14 / 1.11 |
| M\|D | 3.83 / 8.42 | 2.72 / 5.72 | 4.00 / 8.70 | 3.83 / 8.45 | **7.04** / **15.98** | 6.61 / 14.07 | 1.76 / 1.84 |
| N\|S | 2.49 / 4.65 | – / – | **4.35** / **8.66** | – / – | 3.36 / 6.87 | 3.52 / 7.23 | 0.81 / 0.84 |
| N\|SS | 4.00 / 8.62 | – / – | **7.29** / **15.11** | – / – | 3.88 / 7.85 | 3.32 / 6.53 | 0.53 / 0.52 |
| N\|P | 2.71 / 5.69 | 1.96 / 4.19 | 3.59 / 7.14 | 4.34 / 9.79 | 4.28 / 10.11 | **6.04** / **12.50** | 1.39 / 1.28 |
| N\|SP | 2.49 / 5.17 | 1.50 / 3.28 | 3.96 / 7.59 | **4.21** / **9.09** | 4.10 / 8.63 | 4.02 / 7.66 | 0.97 / 0.95 |
| O\|S | 1.82 / 3.38 | – / – | **3.65** / **7.11** | – / – | 3.03 / 6.12 | 3.23 / 5.96 | 0.89 / 0.86 |
| O\|SS | 3.07 / 5.89 | – / – | **6.35** / **12.74** | – / – | 4.06 / 7.92 | 2.93 / 5.88 | 0.64 / 0.62 |

**same centers, nprim = 2** (1e9 integrals/s, FP64 / FP32; bold: fastest; VRR_SHG/HRR_SHG: solid-harmonic separation)

| pair | ORIG_VRR | ORIG_HRR | VRR | HRR | VRR_SHG | HRR_SHG | ALT / OS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 14.45 / 27.45 | – / – | 14.32 / 26.40 | – / – | 14.90 / 29.89 | **19.61** / **38.40** | 1.37 / 1.45 |
| P\|SS | 26.41 / 44.66 | – / – | 26.10 / 46.44 | – / – | 25.93 / 46.16 | **26.98** / **58.83** | 1.03 / 1.27 |
| P\|P | 20.16 / 35.41 | 17.46 / 33.22 | 20.32 / 42.17 | 17.68 / 27.73 | 22.76 / 42.42 | **24.49** / **54.87** | 1.21 / 1.30 |
| SP\|S | 14.84 / 28.71 | – / – | 15.11 / 29.17 | – / – | 16.23 / 30.96 | **16.78** / **34.98** | 1.11 / 1.20 |
| SP\|SS | 23.59 / 41.69 | – / – | 23.70 / 42.81 | – / – | **24.94** / **47.55** | 21.94 / 45.95 | 1.05 / 1.11 |
| SP\|P | 17.74 / 30.97 | 15.16 / 28.31 | 19.46 / 38.13 | 18.43 / 37.38 | 21.48 / 45.72 | **26.50** / **53.58** | 1.36 / 1.41 |
| SP\|SP | 20.43 / 41.14 | 13.85 / 29.71 | 19.81 / 42.53 | 18.18 / 37.02 | 21.13 / 47.77 | **24.29** / **52.70** | 1.23 / 1.24 |
| D\|S | 17.10 / 32.32 | – / – | 16.68 / 32.60 | – / – | 17.95 / 37.17 | **18.87** / **41.05** | 1.13 / 1.26 |
| D\|SS | 22.03 / 44.91 | – / – | 22.46 / 45.54 | – / – | 22.35 / 45.83 | **23.82** / **46.92** | 1.06 / 1.03 |
| D\|P | 21.80 / 44.57 | 13.50 / 34.95 | 20.80 / 41.85 | 20.30 / 40.33 | 22.78 / 45.06 | **32.84** / **66.17** | 1.58 / 1.58 |
| D\|SP | 15.59 / 34.27 | 11.61 / 30.30 | 15.99 / 36.01 | 17.56 / 40.39 | 17.95 / 39.92 | **25.15** / **59.76** | 1.43 / 1.48 |
| D\|D | 13.74 / 40.82 | 14.85 / 40.49 | 13.07 / 40.31 | 18.84 / 44.68 | 13.60 / 39.75 | **24.77** / **70.62** | 1.31 / 1.58 |
| F\|S | 13.80 / 29.46 | – / – | 16.40 / 31.68 | – / – | 21.15 / 41.77 | **23.99** / **43.82** | 1.46 / 1.38 |
| F\|SS | 20.80 / 45.29 | – / – | 19.45 / 44.65 | – / – | 19.98 / 43.11 | **27.39** / **57.70** | 1.41 / 1.29 |
| F\|P | 14.27 / 42.64 | 13.29 / 38.65 | 14.08 / 41.60 | 18.09 / 41.56 | 14.53 / 39.66 | **24.51** / **66.16** | 1.35 / 1.59 |
| F\|SP | 12.83 / 31.64 | 10.26 / 26.21 | 13.07 / 33.45 | 14.48 / 33.58 | 12.76 / 32.09 | **23.72** / **50.05** | 1.64 / 1.49 |
| F\|D | 13.35 / 31.48 | 14.52 / 30.66 | 13.24 / 30.47 | 17.58 / 37.98 | 13.17 / 32.37 | **25.90** / **62.05** | 1.47 / 1.63 |
| F\|F | 12.24 / 25.63 | 15.17 / 30.86 | 12.43 / 28.16 | 15.56 / 34.84 | 12.22 / 26.74 | **24.53** / **56.84** | 1.58 / 1.63 |
| G\|S | 16.17 / 34.79 | – / – | 17.46 / 36.60 | – / – | 15.91 / 31.51 | **21.04** / **43.82** | 1.21 / 1.20 |
| G\|SS | 14.44 / 38.73 | – / – | 14.37 / 38.20 | – / – | 12.49 / 29.72 | **22.33** / **44.51** | 1.55 / 1.17 |
| G\|P | 12.78 / 35.78 | 12.71 / 29.32 | 12.65 / 32.73 | 16.10 / 36.65 | 13.09 / 35.68 | **24.74** / **59.28** | 1.54 / 1.62 |
| G\|SP | 12.85 / 27.10 | 9.65 / 19.88 | 13.07 / 26.30 | 13.47 / 28.93 | 12.33 / 25.57 | **24.91** / **52.84** | 1.85 / 1.83 |
| G\|D | 11.97 / 24.69 | 14.36 / 29.27 | 12.33 / 26.65 | 15.29 / 32.50 | 12.12 / 26.11 | **24.80** / **55.50** | 1.62 / 1.71 |
| G\|F | 10.54 / 23.95 | 13.14 / 27.39 | 11.23 / 24.92 | 14.56 / 31.18 | 11.97 / 26.84 | **24.65** / **52.41** | 1.69 / 1.68 |
| G\|G | 9.05 / 21.04 | 8.91 / 18.02 | 9.19 / 22.00 | 13.44 / 28.45 | 11.04 / 25.16 | **21.57** / **49.44** | 1.60 / 1.74 |
| H\|S | 13.27 / 27.26 | – / – | 13.23 / 28.26 | – / – | 12.55 / 25.88 | **20.42** / **46.52** | 1.54 / 1.65 |
| H\|SS | 13.22 / 33.01 | – / – | 13.78 / 33.14 | – / – | 11.24 / 23.52 | **17.90** / **37.59** | 1.30 / 1.13 |
| H\|P | 11.75 / 24.29 | 11.72 / 24.17 | 12.15 / 26.42 | 12.58 / 27.76 | 11.92 / 26.12 | **25.13** / **52.17** | 2.00 / 1.88 |
| H\|SP | 9.94 / 20.10 | 8.31 / 16.82 | 11.10 / 22.85 | 11.86 / 25.77 | 10.40 / 20.89 | **22.31** / **42.93** | 1.88 / 1.67 |
| H\|D | 10.16 / 22.25 | 11.76 / 23.74 | 10.44 / 22.95 | 13.54 / 30.18 | 11.58 / 25.11 | **24.12** / **50.29** | 1.78 / 1.67 |
| H\|F | 8.99 / 20.55 | 8.45 / 18.31 | 9.07 / 21.57 | 12.87 / 27.55 | 11.07 / 24.24 | **21.31** / **48.98** | 1.66 / 1.78 |
| H\|G | 6.18 / 13.78 | 7.74 / 17.85 | 5.68 / 14.40 | 9.54 / 21.54 | 7.43 / 16.55 | **16.65** / **39.50** | 1.74 / 1.83 |
| H\|H | 5.45 / 10.35 | 6.92 / 14.89 | 5.37 / 12.09 | 8.28 / 17.37 | 6.03 / 13.81 | **14.27** / **36.60** | 1.72 / 2.11 |
| I\|S | 10.46 / 21.04 | – / – | 10.85 / 22.00 | – / – | 9.72 / 20.35 | **17.89** / **36.10** | 1.65 / 1.64 |
| I\|SS | 11.10 / 24.15 | – / – | 12.60 / **26.94** | – / – | 9.74 / 19.19 | **13.51** / 26.35 | 1.07 / 0.98 |
| I\|P | 9.06 / 19.43 | 9.16 / 18.41 | 9.76 / 20.17 | 11.31 / 23.76 | 10.51 / 22.29 | **23.40** / **50.16** | 2.07 / 2.11 |
| I\|SP | 8.41 / 17.33 | 7.38 / 15.20 | 9.13 / 18.71 | 10.19 / 21.87 | 9.09 / 17.12 | **18.55** / **35.15** | 1.82 / 1.61 |
| I\|D | 8.38 / 19.07 | 9.96 / 20.63 | 8.38 / 20.00 | 12.22 / 27.76 | 10.74 / 21.64 | **22.36** / **44.85** | 1.83 / 1.62 |
| I\|F | 5.59 / 11.91 | 6.78 / 15.33 | 6.33 / 13.85 | 9.68 / 20.74 | 7.20 / 15.68 | **16.90** / **37.92** | 1.74 / 1.83 |
| I\|G | 5.24 / 12.20 | 7.34 / 14.67 | 5.10 / 11.65 | 7.87 / 17.15 | 5.36 / 12.00 | **14.92** / **35.15** | 1.90 / 2.05 |
| I\|H | 1.53 / 1.67 | 0.81 / 4.41 | 1.45 / 2.12 | 0.77 / 4.48 | 1.04 / 4.18 | **15.77** / **36.92** | 10.85 / 8.23 |
| I\|I | 1.26 / 1.84 | 0.82 / 4.27 | 1.30 / 2.08 | 0.83 / 4.17 | 1.08 / 4.03 | **14.95** / **35.92** | 11.49 / 8.62 |
| J\|S | 6.15 / 12.02 | – / – | 7.63 / 14.98 | – / – | 6.75 / 13.77 | **13.56** / **22.59** | 1.78 / 1.51 |
| J\|SS | 8.92 / 18.17 | – / – | 9.97 / 20.06 | – / – | 7.83 / 15.08 | **12.18** / **23.91** | 1.22 / 1.19 |
| J\|P | 7.44 / 15.60 | 7.43 / 15.70 | 7.59 / 16.12 | 9.70 / 21.31 | 9.68 / 19.80 | **18.69** / **33.74** | 1.93 / 1.58 |
| J\|SP | 6.93 / 14.53 | 6.23 / 12.29 | 7.10 / 14.59 | 8.15 / 17.59 | 7.64 / 15.47 | **16.00** / **33.11** | 1.96 / 1.88 |
| J\|D | 7.58 / 17.44 | 5.69 / 13.25 | 7.85 / 18.00 | 10.99 / 23.20 | 9.26 / 20.60 | **20.26** / **42.78** | 1.84 / 1.84 |
| J\|F | 5.07 / 11.23 | 6.40 / 13.16 | 3.52 / 8.76 | 6.83 / 15.18 | 6.66 / 14.91 | **15.02** / **34.18** | 2.20 / 2.25 |
| J\|G | 1.36 / 1.75 | 0.79 / 4.43 | 1.65 / 2.16 | 0.77 / 4.62 | 1.09 / 4.11 | **15.14** / **35.76** | 9.19 / 7.75 |
| J\|H | 1.27 / 1.72 | 0.80 / 4.33 | 1.12 / 2.10 | 0.74 / 4.52 | 1.04 / 3.97 | **13.80** / **35.34** | 12.37 / 7.81 |
| K\|S | 4.38 / 8.79 | – / – | 6.70 / 13.26 | – / – | 6.22 / 12.75 | **9.27** / **20.25** | 1.38 / 1.53 |
| K\|SS | 6.81 / 14.10 | – / – | 9.95 / 20.20 | – / – | 5.79 / 11.53 | **10.44** / **20.58** | 1.05 / 1.02 |
| K\|P | 6.43 / 13.46 | 6.50 / 12.95 | 6.60 / 13.42 | 8.78 / 18.99 | 7.90 / 15.81 | **16.67** / **31.99** | 1.90 / 1.68 |
| K\|SP | 5.86 / 11.95 | 3.85 / 7.21 | 5.91 / 12.75 | 6.54 / 13.59 | 6.84 / 13.04 | **13.89** / **26.60** | 2.12 / 1.96 |
| K\|D | 4.62 / 9.83 | 5.33 / 10.56 | 5.30 / 11.29 | 7.16 / 15.33 | 6.35 / 13.59 | **14.26** / **31.73** | 1.99 / 2.07 |
| K\|F | 4.66 / 10.26 | 5.60 / 12.31 | 3.61 / 7.88 | 7.65 / 16.16 | 5.85 / 13.25 | **15.23** / **34.46** | 1.99 / 2.13 |
| K\|G | 1.31 / 1.67 | 0.77 / 4.26 | 1.50 / 1.83 | 0.79 / 4.45 | 1.18 / 3.60 | **14.70** / **33.99** | 9.82 / 7.64 |
| L\|S | 3.73 / 7.14 | – / – | 5.54 / 11.00 | – / – | 4.74 / 9.61 | **9.61** / **17.56** | 1.73 / 1.60 |
| L\|SS | 5.69 / 11.53 | – / – | 8.65 / 16.75 | – / – | 5.23 / 10.27 | **9.07** / **18.04** | 1.05 / 1.08 |
| L\|P | 5.24 / 10.59 | 5.26 / 10.23 | 5.23 / 11.26 | 6.70 / 13.96 | 6.78 / 13.88 | **14.10** / **28.46** | 2.10 / 2.04 |
| L\|SP | 4.84 / 10.22 | 3.09 / 6.34 | 6.11 / 12.19 | 5.97 / 12.40 | 5.82 / 11.73 | **11.83** / **24.74** | 1.94 / 1.99 |
| L\|D | 4.13 / 9.00 | 4.92 / 9.87 | 4.18 / 9.22 | 6.59 / 14.31 | 5.82 / 12.66 | **13.31** / **29.76** | 2.02 / 2.08 |
| L\|F | 1.23 / 1.45 | 0.77 / 4.19 | 1.49 / 1.71 | 0.78 / 4.45 | 1.66 / 3.77 | **14.61** / **32.51** | 9.81 / 7.30 |
| M\|S | 2.71 / 5.26 | – / – | 4.83 / 9.59 | – / – | 3.82 / 7.72 | **7.13** / **13.76** | 1.48 / 1.44 |
| M\|SS | 4.56 / 9.26 | – / – | 7.88 / **15.24** | – / – | 4.52 / 8.40 | **7.91** / 15.00 | 1.00 / 0.98 |
| M\|P | 4.74 / 9.01 | 3.31 / 6.75 | 5.01 / 11.28 | 6.68 / 13.86 | 6.38 / 12.90 | **12.97** / **26.51** | 1.94 / 1.91 |
| M\|SP | 3.13 / 5.65 | 2.72 / 5.81 | 3.15 / 6.66 | 5.31 / 11.26 | 4.08 / 6.97 | **8.97** / **17.35** | 1.69 / 1.54 |
| M\|D | 3.26 / 6.87 | 3.87 / 8.26 | 3.59 / 7.48 | 5.73 / 12.82 | 5.00 / 10.22 | **12.96** / **27.65** | 2.26 / 2.16 |
| N\|S | 2.43 / 4.67 | – / – | 4.24 / 8.19 | – / – | 3.37 / 6.76 | **6.65** / **13.76** | 1.57 / 1.68 |
| N\|SS | 4.07 / 8.01 | – / – | **7.04** / **13.87** | – / – | 3.95 / 7.88 | 6.55 / 12.75 | 0.93 / 0.92 |
| N\|P | 2.35 / 4.77 | 2.58 / 5.80 | 2.80 / 5.37 | 5.37 / 10.80 | 4.15 / 8.95 | **11.66** / **24.10** | 2.17 / 2.23 |
| N\|SP | 2.10 / 4.30 | 2.05 / 4.37 | 1.54 / 1.80 | 4.80 / 8.93 | 3.25 / 6.02 | **7.78** / **14.77** | 1.62 / 1.66 |
| O\|S | 1.80 / 3.25 | – / – | 3.64 / 7.03 | – / – | 3.10 / 5.92 | **6.21** / **11.28** | 1.71 / 1.60 |
| O\|SS | 2.72 / 5.54 | – / – | **6.14** / **12.12** | – / – | 3.77 / 7.33 | 5.75 / 11.50 | 0.94 / 0.95 |

**same centers, nprim = 10** (1e9 integrals/s, FP64 / FP32; bold: fastest; VRR_SHG/HRR_SHG: solid-harmonic separation)

| pair | ORIG_VRR | ORIG_HRR | VRR | HRR | VRR_SHG | HRR_SHG | ALT / OS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 14.42 / 26.06 | – / – | 14.48 / 26.99 | – / – | 15.12 / 28.98 | **38.45** / **79.04** | 2.66 / 2.93 |
| P\|SS | 24.77 / 44.84 | – / – | 24.70 / 47.48 | – / – | 24.91 / 46.41 | **60.77** / **137.66** | 2.46 / 2.90 |
| P\|P | 17.74 / 33.84 | 21.87 / 40.97 | 17.76 / 38.33 | 22.17 / 40.81 | 21.03 / 41.47 | **35.62** / **82.80** | 1.61 / 2.03 |
| SP\|S | 15.81 / 27.13 | – / – | 15.86 / 27.98 | – / – | 17.96 / 30.91 | **27.62** / **58.71** | 1.74 / 2.10 |
| SP\|SS | 21.85 / 39.97 | – / – | 21.93 / 40.84 | – / – | 24.29 / 46.39 | **45.08** / **90.24** | 2.06 / 2.21 |
| SP\|P | 16.28 / 29.08 | 17.33 / 32.48 | 20.88 / 32.88 | 23.72 / 50.45 | 20.82 / 42.52 | **44.57** / **104.48** | 1.88 / 2.07 |
| SP\|SP | 17.73 / 35.57 | 19.19 / 34.27 | 22.58 / 36.92 | 25.23 / 53.20 | 22.72 / 42.93 | **51.36** / **119.08** | 2.04 / 2.24 |
| D\|S | 16.30 / 29.90 | – / – | 15.86 / 30.85 | – / – | 17.91 / 35.45 | **30.92** / **58.87** | 1.95 / 1.91 |
| D\|SS | 20.05 / 42.88 | – / – | 21.35 / 41.82 | – / – | 21.78 / 41.65 | **43.35** / **92.30** | 2.03 / 2.21 |
| D\|P | 19.44 / 41.80 | 21.78 / 42.67 | 21.29 / 36.33 | 30.17 / 62.69 | 22.16 / 41.53 | **60.20** / **141.42** | 2.00 / 2.26 |
| D\|SP | 13.41 / 33.48 | 17.21 / 38.03 | 18.80 / 35.26 | 27.65 / 56.27 | 20.62 / 37.97 | **59.87** / **131.17** | 2.17 / 2.33 |
| D\|D | 13.10 / 38.48 | 28.50 / 58.24 | 18.95 / 37.99 | 35.28 / 73.85 | 19.59 / 39.73 | **67.29** / **139.45** | 1.91 / 1.89 |
| F\|S | 13.88 / 28.84 | – / – | 13.95 / 27.81 | – / – | 20.12 / 39.50 | **38.56** / **80.62** | 2.76 / 2.90 |
| F\|SS | 19.17 / 44.10 | – / – | 20.31 / 40.79 | – / – | 21.66 / 39.80 | **63.14** / **138.41** | 3.11 / 3.39 |
| F\|P | 12.78 / 38.12 | 23.77 / 53.51 | 20.45 / 36.95 | 31.51 / 65.12 | 20.66 / 37.12 | **60.50** / **128.19** | 1.92 / 1.97 |
| F\|SP | 11.67 / 29.41 | 15.85 / 40.66 | 16.90 / 34.79 | 23.60 / 46.75 | 17.20 / 34.59 | **68.88** / **137.92** | 2.92 / 2.95 |
| F\|D | 12.12 / 28.99 | 26.25 / 56.42 | 18.66 / 37.91 | 34.87 / 67.30 | 20.21 / 41.26 | **83.11** / **194.59** | 2.38 / 2.89 |
| F\|F | 11.86 / 25.52 | 27.26 / 59.80 | 15.32 / 31.20 | 31.41 / 64.69 | 17.13 / 35.94 | **86.51** / **198.37** | 2.75 / 3.07 |
| G\|S | 13.30 / 33.02 | – / – | 18.03 / 34.79 | – / – | 14.65 / 31.80 | **37.33** / **75.56** | 2.07 / 2.17 |
| G\|SS | 12.99 / 36.73 | – / – | 18.78 / 35.33 | – / – | 16.10 / 30.86 | **56.78** / **115.10** | 3.02 / 3.26 |
| G\|P | 11.92 / 32.34 | 20.95 / 46.27 | 17.95 / 36.09 | 28.10 / 53.53 | 18.43 / 37.37 | **72.46** / **153.09** | 2.58 / 2.86 |
| G\|SP | 12.04 / 25.01 | 13.43 / 31.99 | 17.44 / 35.07 | 21.73 / 45.12 | 15.84 / 32.12 | **70.04** / **152.23** | 3.22 / 3.37 |
| G\|D | 11.67 / 25.78 | 25.31 / 53.08 | 15.00 / 30.54 | 28.82 / 58.37 | 16.71 / 34.82 | **82.16** / **183.59** | 2.85 / 3.15 |
| G\|F | 10.14 / 22.78 | 22.87 / 48.10 | 13.64 / 28.76 | 27.73 / 56.95 | 17.25 / 36.86 | **95.90** / **208.27** | 3.46 / 3.66 |
| G\|G | 9.04 / 19.73 | 17.10 / 36.06 | 13.08 / 28.16 | 26.03 / 53.61 | 16.97 / 36.66 | **91.06** / **208.39** | 3.50 / 3.89 |
| H\|S | 12.34 / 27.85 | – / – | 15.17 / 26.68 | – / – | 12.43 / 26.10 | **47.14** / **96.97** | 3.11 / 3.63 |
| H\|SS | 12.93 / 31.47 | – / – | 17.32 / 34.78 | – / – | 13.16 / 26.71 | **59.76** / **118.61** | 3.45 / 3.41 |
| H\|P | 11.07 / 22.67 | 18.04 / 39.12 | 14.45 / 28.99 | 21.60 / 43.41 | 16.70 / 33.84 | **71.33** / **151.39** | 3.30 / 3.49 |
| H\|SP | 9.46 / 19.27 | 11.13 / 23.08 | 13.78 / 27.67 | 19.13 / 40.09 | 13.68 / 27.86 | **73.53** / **157.37** | 3.84 / 3.93 |
| H\|D | 9.78 / 21.45 | 19.43 / 39.76 | 13.86 / 27.98 | 24.21 / 50.43 | 15.84 / 32.16 | **88.83** / **184.08** | 3.67 / 3.65 |
| H\|F | 8.87 / 19.32 | 16.18 / 34.98 | 10.57 / 27.10 | 24.57 / 51.53 | 16.32 / 34.95 | **87.86** / **204.66** | 3.58 / 3.97 |
| H\|G | 5.61 / 12.17 | 15.49 / 33.25 | 11.88 / 25.59 | 22.34 / 47.00 | 16.34 / 34.62 | **75.48** / **177.57** | 3.38 / 3.78 |
| H\|H | 4.72 / 8.99 | 14.31 / 29.21 | 11.21 / 23.70 | 20.22 / 42.41 | 14.85 / 34.51 | **63.67** / **163.03** | 3.15 / 3.84 |
| I\|S | 9.92 / 21.18 | – / – | 10.86 / 21.35 | – / – | 10.53 / 20.42 | **42.57** / **86.13** | 3.92 / 4.03 |
| I\|SS | 10.61 / 23.75 | – / – | 14.53 / 29.39 | – / – | 11.46 / 23.08 | **46.03** / **94.94** | 3.17 / 3.23 |
| I\|P | 8.70 / 19.45 | 13.62 / 27.98 | 11.75 / 23.95 | 17.28 / 35.91 | 14.35 / 29.10 | **77.86** / **166.60** | 4.51 / 4.64 |
| I\|SP | 8.05 / 16.78 | 9.47 / 19.67 | 11.55 / 23.59 | 15.32 / 31.76 | 12.36 / 25.09 | **68.56** / **135.50** | 4.48 / 4.27 |
| I\|D | 8.19 / 17.93 | 14.70 / 31.65 | 11.82 / 24.79 | 20.66 / 44.46 | 15.51 / 33.84 | **85.58** / **186.53** | 4.14 / 4.20 |
| I\|F | 4.80 / 11.42 | 13.86 / 29.03 | 11.84 / 24.36 | 20.67 / 42.85 | 15.93 / 34.44 | **73.93** / **167.50** | 3.58 / 3.91 |
| I\|G | 4.69 / 10.17 | 14.06 / 28.52 | 10.95 / 23.08 | 19.32 / 41.11 | 14.51 / 32.35 | **67.29** / **157.26** | 3.48 / 3.83 |
| I\|H | 0.90 / 0.98 | 3.45 / 15.80 | 1.94 / 2.27 | 3.63 / 17.68 | 3.05 / 3.32 | **71.04** / **168.69** | 19.57 / 9.54 |
| I\|I | 0.77 / 1.09 | 3.39 / 14.46 | 1.32 / 1.25 | 3.62 / 16.40 | 2.65 / 2.73 | **67.71** / **162.67** | 18.71 / 9.92 |
| J\|S | 6.35 / 13.34 | – / – | 8.26 / 16.57 | – / – | 8.99 / 18.01 | **42.05** / **74.98** | 5.09 / 4.52 |
| J\|SS | 8.47 / 18.43 | – / – | 10.95 / 22.12 | – / – | 9.63 / 19.41 | **44.89** / **94.91** | 4.10 / 4.29 |
| J\|P | 6.93 / 14.62 | 9.99 / 20.92 | 9.64 / 19.09 | 14.38 / 29.89 | 13.16 / 25.57 | **69.17** / **131.38** | 4.81 / 4.40 |
| J\|SP | 6.83 / 14.17 | 7.86 / 15.59 | 9.30 / 19.48 | 12.68 / 25.64 | 10.58 / 23.01 | **62.71** / **129.43** | 4.95 / 5.05 |
| J\|D | 7.55 / 16.57 | 11.11 / 23.33 | 10.47 / 22.17 | 18.54 / 38.64 | 14.91 / 32.10 | **85.43** / **183.83** | 4.61 / 4.76 |
| J\|F | 4.38 / 9.37 | 11.99 / 25.15 | 10.22 / 21.30 | 16.06 / 35.79 | 14.45 / 31.68 | **66.73** / **150.97** | 4.15 / 4.22 |
| J\|G | 0.82 / 1.03 | 3.30 / 15.29 | 1.86 / 2.27 | 3.47 / 17.70 | 2.44 / 3.24 | **67.66** / **162.51** | 19.50 / 9.18 |
| J\|H | 0.81 / 1.03 | 3.33 / 14.10 | 1.17 / 1.36 | 3.45 / 17.01 | 2.69 / 2.88 | **62.41** / **159.17** | 18.10 / 9.36 |
| K\|S | 4.50 / 9.12 | – / – | 6.55 / 13.10 | – / – | 7.35 / 14.70 | **31.44** / **67.91** | 4.80 / 5.18 |
| K\|SS | 6.55 / 13.44 | – / – | 10.60 / 21.10 | – / – | 8.30 / 16.91 | **40.84** / **79.55** | 3.85 / 3.77 |
| K\|P | 6.27 / 13.48 | 8.49 / 16.52 | 8.09 / 17.08 | 12.58 / 25.84 | 12.07 / 25.51 | **66.73** / **134.50** | 5.30 / 5.21 |
| K\|SP | 5.92 / 11.53 | 6.22 / 12.36 | 6.19 / 15.79 | 10.83 / 22.13 | 9.37 / 20.49 | **57.22** / **110.65** | 5.28 / 5.00 |
| K\|D | 4.03 / 7.99 | 9.41 / 19.00 | 8.75 / 18.08 | 14.73 / 30.63 | 12.87 / 25.28 | **62.52** / **135.67** | 4.24 / 4.43 |
| K\|F | 4.17 / 8.44 | 10.64 / 21.47 | 7.78 / 17.79 | 17.04 / 35.59 | 13.81 / 31.04 | **66.83** / **157.84** | 3.92 / 4.43 |
| K\|G | 0.82 / 0.99 | 3.16 / 12.58 | 1.21 / 1.26 | 3.46 / 16.21 | 2.42 / 3.07 | **65.79** / **154.64** | 19.02 / 9.54 |
| L\|S | 3.50 / 7.58 | – / – | 5.54 / 11.15 | – / – | 6.37 / 12.60 | **34.71** / **64.43** | 6.27 / 5.78 |
| L\|SS | 5.73 / 11.54 | – / – | 8.93 / 18.10 | – / – | 6.79 / 13.57 | **37.66** / **74.07** | 4.22 / 4.09 |
| L\|P | 5.25 / 10.89 | 6.61 / 13.18 | 6.37 / 12.27 | 10.64 / 21.62 | 10.78 / 23.30 | **57.42** / **115.19** | 5.39 / 5.33 |
| L\|SP | 4.69 / 10.52 | 5.09 / 10.42 | 7.29 / 15.53 | 9.60 / 19.36 | 8.38 / 17.14 | **48.56** / **98.93** | 5.06 / 5.11 |
| L\|D | 3.49 / 7.46 | 8.36 / 16.84 | 7.05 / 14.35 | 13.58 / 28.19 | 12.62 / 27.10 | **59.34** / **130.79** | 4.37 / 4.64 |
| L\|F | 0.76 / 0.85 | 3.02 / 11.19 | 1.05 / 1.11 | 3.37 / 15.49 | 2.53 / 2.82 | **64.25** / **145.13** | 19.07 / 9.37 |
| M\|S | 2.83 / 5.77 | – / – | 4.63 / 9.21 | – / – | 5.11 / 10.09 | **27.79** / **52.69** | 6.00 / 5.72 |
| M\|SS | 4.57 / 9.12 | – / – | 7.64 / 15.81 | – / – | 6.21 / 13.16 | **33.04** / **63.69** | 4.33 / 4.03 |
| M\|P | 4.83 / 8.30 | 5.23 / 10.50 | 6.39 / 13.06 | 9.85 / 19.95 | 9.67 / 20.70 | **54.46** / **113.58** | 5.53 / 5.69 |
| M\|SP | 2.56 / 4.50 | 4.31 / 8.83 | 5.33 / 14.10 | 8.62 / 17.48 | 7.53 / 15.50 | **39.77** / **76.84** | 4.61 / 4.40 |
| M\|D | 2.89 / 6.06 | 6.55 / 13.33 | 4.92 / 10.04 | 10.89 / 23.79 | 11.71 / 24.03 | **57.52** / **124.61** | 5.28 / 5.24 |
| N\|S | 2.39 / 4.70 | – / – | 4.21 / 8.48 | – / – | 4.24 / 8.48 | **27.28** / **55.23** | 6.47 / 6.52 |
| N\|SS | 4.03 / 7.93 | – / – | 6.82 / 14.61 | – / – | 5.36 / 10.94 | **28.40** / **56.40** | 4.17 / 3.86 |
| N\|P | 2.16 / 4.31 | 3.52 / 8.16 | 5.69 / 11.56 | 7.71 / 13.57 | 8.99 / 19.08 | **50.05** / **102.59** | 6.49 / 7.56 |
| N\|SP | 1.89 / 3.83 | 2.94 / 5.97 | 1.01 / 1.11 | 7.79 / 11.34 | 5.88 / 13.25 | **34.32** / **64.74** | 4.40 / 5.71 |
| O\|S | 1.89 / 3.40 | – / – | 3.36 / 7.15 | – / – | 3.76 / 7.31 | **25.25** / **46.80** | 7.52 / 6.54 |
| O\|SS | 2.53 / 5.51 | – / – | 6.17 / 12.58 | – / – | 4.65 / 9.69 | **25.32** / **51.07** | 4.10 / 4.06 |

**same centers, nprim = 30** (1e9 integrals/s, FP64 / FP32; bold: fastest; VRR_SHG/HRR_SHG: solid-harmonic separation)

| pair | ORIG_VRR | ORIG_HRR | VRR | HRR | VRR_SHG | HRR_SHG | ALT / OS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 14.79 / 26.22 | – / – | 14.90 / 27.45 | – / – | 15.24 / 29.15 | **43.62** / **92.17** | 2.93 / 3.36 |
| P\|SS | 25.35 / 44.56 | – / – | 25.31 / 47.88 | – / – | 25.63 / 46.81 | **79.31** / **178.63** | 3.13 / 3.73 |
| P\|P | 18.02 / 33.09 | 24.34 / 44.77 | 18.06 / 38.07 | 23.95 / 44.93 | 21.23 / 40.64 | **44.10** / **88.40** | 1.84 / 1.97 |
| SP\|S | 16.24 / 27.54 | – / – | 16.29 / 28.37 | – / – | 18.34 / 31.76 | **30.32** / **60.78** | 1.86 / 2.14 |
| SP\|SS | 21.92 / 39.43 | – / – | 21.85 / 40.15 | – / – | 24.19 / 46.48 | **56.04** / **110.20** | 2.57 / 2.74 |
| SP\|P | 16.16 / 29.19 | 18.42 / 35.38 | 23.30 / 32.96 | 27.57 / 54.92 | 23.11 / 42.86 | **57.03** / **115.33** | 2.07 / 2.10 |
| SP\|SP | 16.95 / 33.48 | 20.29 / 36.37 | 24.86 / 35.08 | 28.50 / 58.15 | 24.76 / 40.83 | **69.15** / **145.70** | 2.43 / 2.51 |
| D\|S | 16.79 / 30.41 | – / – | 16.29 / 31.60 | – / – | 19.09 / 37.47 | **32.18** / **60.20** | 1.98 / 1.91 |
| D\|SS | 19.40 / 42.79 | – / – | 24.75 / 41.14 | – / – | 25.30 / 40.91 | **55.85** / **112.30** | 2.26 / 2.73 |
| D\|P | 18.83 / 41.86 | 24.89 / 48.04 | 22.52 / 37.10 | 34.45 / 70.44 | 23.93 / 41.93 | **80.61** / **160.46** | 2.34 / 2.28 |
| D\|SP | 14.20 / 33.72 | 18.19 / 41.50 | 20.03 / 36.56 | 31.59 / 62.92 | 22.21 / 39.48 | **80.65** / **161.37** | 2.55 / 2.56 |
| D\|D | 13.33 / 35.72 | 33.63 / 76.01 | 20.21 / 40.38 | 43.89 / 88.21 | 21.30 / 43.02 | **94.43** / **187.78** | 2.15 / 2.13 |
| F\|S | 12.98 / 29.51 | – / – | 13.19 / 27.86 | – / – | 19.81 / 39.98 | **47.42** / **94.24** | 3.59 / 3.38 |
| F\|SS | 19.76 / 43.94 | – / – | 22.09 / 40.27 | – / – | 24.39 / 39.32 | **87.98** / **174.81** | 3.98 / 4.34 |
| F\|P | 12.37 / 37.83 | 26.76 / 60.45 | 22.24 / 39.14 | 37.38 / 75.42 | 22.61 / 39.90 | **82.66** / **164.10** | 2.21 / 2.18 |
| F\|SP | 12.19 / 28.55 | 17.70 / 47.28 | 18.06 / 36.95 | 27.23 / 51.60 | 18.34 / 36.77 | **100.37** / **196.47** | 3.69 / 3.81 |
| F\|D | 12.12 / 28.30 | 31.24 / 68.19 | 20.09 / 40.62 | 42.85 / 80.39 | 22.07 / 44.76 | **134.31** / **289.59** | 3.13 / 3.60 |
| F\|F | 11.83 / 25.41 | 31.43 / 71.81 | 16.56 / 33.37 | 37.63 / 75.10 | 18.81 / 38.73 | **148.75** / **324.46** | 3.95 / 4.32 |
| G\|S | 13.16 / 33.60 | – / – | 19.92 / 34.47 | – / – | 15.59 / 31.92 | **45.25** / **88.61** | 2.27 / 2.57 |
| G\|SS | 13.89 / 34.90 | – / – | 20.06 / 37.67 | – / – | 17.15 / 32.74 | **80.34** / **157.73** | 4.00 / 4.19 |
| G\|P | 11.62 / 30.59 | 23.83 / 53.83 | 18.96 / 38.20 | 32.29 / 60.41 | 19.64 / 39.86 | **111.29** / **225.81** | 3.45 / 3.74 |
| G\|SP | 11.88 / 24.32 | 15.02 / 35.50 | 18.68 / 37.46 | 24.68 / 50.08 | 16.98 / 34.18 | **108.65** / **230.02** | 4.40 / 4.59 |
| G\|D | 11.58 / 25.61 | 28.84 / 61.75 | 16.30 / 32.66 | 33.91 / 67.24 | 18.30 / 37.50 | **137.95** / **296.30** | 4.07 / 4.41 |
| G\|F | 10.08 / 22.07 | 26.07 / 55.19 | 14.97 / 30.83 | 32.73 / 66.39 | 19.44 / 40.30 | **187.38** / **398.13** | 5.72 / 6.00 |
| G\|G | 8.74 / 19.41 | 20.84 / 43.81 | 14.35 / 30.51 | 30.21 / 62.52 | 19.09 / 40.70 | **185.99** / **414.32** | 6.16 / 6.63 |
| H\|S | 12.67 / 27.88 | – / – | 16.07 / 27.41 | – / – | 13.06 / 25.93 | **59.74** / **119.21** | 3.72 / 4.35 |
| H\|SS | 12.77 / 30.85 | – / – | 18.17 / 36.83 | – / – | 13.95 / 27.92 | **96.97** / **189.98** | 5.34 / 5.16 |
| H\|P | 10.98 / 22.53 | 19.76 / 44.21 | 15.41 / 31.60 | 24.48 / 48.49 | 18.04 / 36.05 | **108.13** / **223.10** | 4.42 / 4.60 |
| H\|SP | 9.37 / 19.07 | 11.77 / 25.46 | 14.83 / 29.48 | 21.30 / 43.62 | 14.51 / 29.26 | **123.77** / **258.82** | 5.81 / 5.93 |
| H\|D | 9.60 / 21.27 | 21.57 / 44.77 | 14.99 / 30.12 | 27.70 / 56.37 | 17.21 / 34.72 | **164.23** / **338.57** | 5.93 / 6.01 |
| H\|F | 8.83 / 18.87 | 18.54 / 40.88 | 11.39 / 29.41 | 28.40 / 58.66 | 18.19 / 38.09 | **182.14** / **401.83** | 6.41 / 6.85 |
| H\|G | 5.51 / 11.65 | 18.59 / 40.21 | 13.25 / 28.17 | 27.69 / 58.16 | 18.36 / 39.88 | **167.62** / **402.21** | 6.05 / 6.92 |
| H\|H | 4.69 / 8.90 | 17.20 / 34.98 | 12.77 / 26.44 | 27.19 / 56.33 | 16.78 / 38.41 | **147.22** / **391.08** | 5.41 / 6.94 |
| I\|S | 9.89 / 21.23 | – / – | 11.30 / 22.29 | – / – | 10.99 / 21.10 | **55.13** / **110.36** | 4.88 / 4.95 |
| I\|SS | 10.55 / 23.81 | – / – | 15.21 / 31.26 | – / – | 11.98 / 24.06 | **80.80** / **163.08** | 5.31 / 5.22 |
| I\|P | 8.56 / 19.33 | 14.83 / 30.38 | 12.47 / 25.25 | 19.11 / 38.98 | 15.33 / 30.81 | **129.85** / **267.61** | 6.79 / 6.87 |
| I\|SP | 8.04 / 16.39 | 9.98 / 20.84 | 12.32 / 24.90 | 16.68 / 34.20 | 13.12 / 26.31 | **127.64** / **242.96** | 7.65 / 7.10 |
| I\|D | 8.08 / 17.82 | 15.75 / 33.97 | 12.49 / 26.70 | 23.33 / 48.61 | 17.18 / 36.57 | **168.29** / **344.13** | 7.21 / 7.08 |
| I\|F | 4.68 / 11.32 | 16.62 / 35.00 | 12.82 / 26.94 | 25.24 / 52.45 | 17.97 / 38.96 | **163.65** / **383.40** | 6.48 / 7.31 |
| I\|G | 4.66 / 9.95 | 16.59 / 33.87 | 12.34 / 25.59 | 25.85 / 53.94 | 16.35 / 37.43 | **152.84** / **377.01** | 5.91 / 6.99 |
| I\|H | 0.85 / 0.92 | 7.42 / 24.97 | 1.86 / 2.16 | 8.78 / 34.71 | 2.96 / 3.13 | **171.36** / **417.85** | 19.51 / 12.04 |
| I\|I | 0.73 / 1.02 | 7.08 / 22.26 | 1.26 / 1.17 | 8.72 / 32.37 | 2.56 / 2.57 | **168.69** / **408.30** | 19.35 / 12.61 |
| J\|S | 6.56 / 13.34 | – / – | 8.52 / 17.08 | – / – | 9.30 / 18.64 | **62.42** / **120.19** | 7.33 / 7.04 |
| J\|SS | 8.43 / 18.34 | – / – | 11.50 / 23.44 | – / – | 9.97 / 20.06 | **85.77** / **181.87** | 7.46 / 7.76 |
| J\|P | 7.01 / 14.24 | 10.12 / 22.61 | 10.07 / 20.46 | 15.57 / 32.06 | 13.92 / 28.48 | **122.36** / **238.12** | 7.86 / 7.43 |
| J\|SP | 6.86 / 14.28 | 8.17 / 16.54 | 9.71 / 20.64 | 13.49 / 28.31 | 11.13 / 23.96 | **122.73** / **249.09** | 9.10 / 8.80 |
| J\|D | 7.67 / 16.44 | 13.17 / 27.96 | 11.30 / 23.76 | 20.88 / 42.55 | 16.31 / 34.81 | **175.94** / **370.20** | 8.43 / 8.70 |
| J\|F | 4.24 / 9.13 | 14.12 / 29.50 | 11.43 / 23.57 | 20.68 / 46.66 | 15.93 / 35.23 | **149.06** / **350.39** | 7.21 / 7.51 |
| J\|G | 0.76 / 0.96 | 7.06 / 23.84 | 1.78 / 2.16 | 8.39 / 33.69 | 2.36 / 3.06 | **163.71** / **406.56** | 19.51 / 12.07 |
| J\|H | 0.72 / 0.96 | 7.12 / 21.48 | 1.12 / 1.28 | 8.44 / 31.74 | 2.60 / 2.73 | **155.30** / **401.59** | 18.40 / 12.65 |
| K\|S | 4.45 / 9.31 | – / – | 6.75 / 13.53 | – / – | 7.49 / 15.10 | **54.24** / **110.39** | 8.04 / 8.16 |
| K\|SS | 6.51 / 13.49 | – / – | 11.07 / 22.37 | – / – | 8.53 / 17.34 | **78.22** / **153.23** | 7.07 / 6.85 |
| K\|P | 6.27 / 13.34 | 8.71 / 17.57 | 8.41 / 17.77 | 13.38 / 27.56 | 12.80 / 26.91 | **134.33** / **260.36** | 10.04 / 9.45 |
| K\|SP | 5.79 / 11.46 | 6.93 / 13.97 | 6.60 / 16.77 | 12.03 / 24.80 | 9.91 / 21.80 | **116.61** / **230.33** | 9.70 / 9.29 |
| K\|D | 3.87 / 7.76 | 10.80 / 22.36 | 9.60 / 19.85 | 17.76 / 36.85 | 14.13 / 27.16 | **133.09** / **305.67** | 7.49 / 8.30 |
| K\|F | 4.12 / 8.21 | 12.35 / 24.77 | 8.68 / 20.33 | 21.60 / 44.67 | 15.67 / 34.25 | **155.30** / **379.35** | 7.19 / 8.49 |
| K\|G | 0.77 / 0.92 | 6.44 / 18.10 | 1.15 / 1.19 | 8.12 / 29.12 | 2.34 / 2.90 | **159.68** / **388.64** | 19.68 / 13.34 |
| L\|S | 3.58 / 7.47 | – / – | 5.65 / 11.42 | – / – | 6.45 / 12.99 | **62.06** / **116.22** | 10.99 / 10.18 |
| L\|SS | 5.59 / 11.67 | – / – | 9.31 / 18.91 | – / – | 7.22 / 14.83 | **78.25** / **156.80** | 8.41 / 8.29 |
| L\|P | 5.13 / 10.84 | 6.84 / 13.95 | 6.76 / 13.69 | 11.33 / 23.89 | 11.03 / 24.36 | **113.51** / **232.84** | 10.02 / 9.75 |
| L\|SP | 4.61 / 10.62 | 5.69 / 11.48 | 8.16 / 16.93 | 10.65 / 21.56 | 9.22 / 19.00 | **97.89** / **194.75** | 9.20 / 9.03 |
| L\|D | 3.44 / 7.46 | 9.36 / 18.94 | 8.01 / 16.33 | 16.36 / 33.80 | 13.58 / 29.86 | **133.31** / **308.00** | 8.15 / 9.11 |
| L\|F | 0.71 / 0.80 | 5.98 / 15.17 | 1.00 / 1.05 | 7.55 / 27.33 | 2.44 / 2.67 | **151.16** / **359.19** | 20.01 / 13.14 |
| M\|S | 2.80 / 5.79 | – / – | 4.87 / 9.77 | – / – | 5.47 / 10.97 | **53.26** / **102.35** | 10.93 / 10.48 |
| M\|SS | 4.49 / 9.11 | – / – | 7.88 / 16.50 | – / – | 6.39 / 13.62 | **70.53** / **140.04** | 8.95 / 8.49 |
| M\|P | 4.74 / 8.11 | 5.70 / 11.77 | 6.98 / 14.26 | 10.51 / 21.58 | 10.15 / 22.08 | **113.25** / **243.64** | 10.78 / 11.29 |
| M\|SP | 2.54 / 4.35 | 4.69 / 9.49 | 6.02 / 15.48 | 9.62 / 19.66 | 8.49 / 17.53 | **90.42** / **185.50** | 9.40 / 9.44 |
| M\|D | 2.86 / 5.94 | 7.35 / 14.95 | 5.23 / 10.45 | 12.92 / 28.04 | 13.25 / 27.74 | **130.72** / **297.78** | 10.12 / 10.62 |
| N\|S | 2.34 / 4.71 | – / – | 4.20 / 8.74 | – / – | 4.36 / 9.47 | **55.91** / **111.37** | 13.32 / 12.75 |
| N\|SS | 3.98 / 7.95 | – / – | 7.08 / 15.15 | – / – | 5.88 / 11.93 | **64.82** / **132.38** | 9.16 / 8.74 |
| N\|P | 2.13 / 4.22 | 3.80 / 8.75 | 6.18 / 12.71 | 8.38 / 14.23 | 9.51 / 20.33 | **104.83** / **224.80** | 12.52 / 15.80 |
| N\|SP | 1.84 / 3.77 | 3.19 / 6.32 | 0.96 / 1.05 | 8.70 / 12.47 | 6.46 / 15.43 | **76.67** / **151.88** | 8.81 / 12.18 |
| O\|S | 1.89 / 3.48 | – / – | 3.41 / 7.59 | – / – | 3.92 / 8.27 | **50.30** / **98.40** | 14.74 / 12.97 |
| O\|SS | 2.48 / 5.51 | – / – | 6.48 / 13.58 | – / – | 5.18 / 10.79 | **57.94** / **121.59** | 8.94 / 8.95 |

## 7. Kernel choice: rules and switch

### 7.1 Rules fitted to every measured case (first version)

The rules were fitted to the measurements: the kernel with the best geometric mean over FP64 and FP32 per case,
nprim 3–9 from the crossover fits of section 6.2. They are the same for all batch sizes except one condition.

| case | nprim = 1 | nprim = 2 | nprim >= 3 |
| --- | --- | --- | --- |
| different centers | HRR if LB >= 3 or G\|D, else VRR | HRR if LB >= 2, else VRR | HRR_FR if nprim >= T, else HRR if LA >= 2 and LB >= 1, else VRR |
| same center | VRR if LB = 0 (S or SS) and LA >= 3, else VRR_SHG | HRR_SHG (1) | HRR_SHG |

T = 3 for X|S (B a single S shell), 3 + (LA + LB + 1)/2 for LB <= 1 (B = P, SP or SS), LA + LB + 2 for LB >= 2,
and 15 for G|G and H|F. (1) For batch sizes that are not a multiple of 64 (112, 144, 160, 176), X|SS at nprim = 2
as at nprim = 1: the last of their tiles overlaps the previous one and recomputes points, which costs the tiled
HRR_SHG kernel more than the untiled VRR ones.

Speed of the rules' choice relative to the best measured kernel (geometric mean over every case and precision;
nprim 1, 2, 10, 30; at 192 points also 3, 4, 5 for different centers: 99.2%):

| batch size | 112 | 128 | 144 | 160 | 176 | 192 |
| --- | --- | --- | --- | --- | --- | --- |
| rules / best: mean (worst case) | 99.67% (78%) | 99.52% (66%) | 99.58% (81%) | 99.65% (82%) | 99.63% (73%) | 99.68% (71%) |

The worst cases are single cases with a different winner at that size. Examples: G|D at nprim = 1 and 128 points
(HRR 0.66x the VRR kernel there), and N|P same center at nprim = 1, 192 points (VRR_SHG 0.71x HRR_SHG). For a
single case use `fastest.csv`.

`switch_gen.py` (commit `5eb8fe3`) wrote them as `snk_kernel_id()`; section 7.2 replaced them. The function no longer takes `both_pure`:
`uint32_t snk_kernel_id(const std::vector<unsigned>& vla, const std::vector<unsigned>& vlb, unsigned LAmax,
unsigned LBmax, size_t nprim, bool same_center)`.

* **Kernel id.** The layout is as before:
  * bits 0–1: multishell flags of B, A;
  * bit 2: HRR;
  * bit 3: the second algorithm, frame rotation for different centers and SHG for the same center (was PURE);
  * bit 4: same center;
  * bits 5–17 / 18–30: the L masks of B / A.
* **Cases.** The switch has one case per (pair, center, kernel): VRR, HRR, VRR_FR / VRR_SHG and HRR_FR / HRR_SHG,
  with 504 labels.
  * A pair with LB = 0 has no OS HRR kernel: with bit 3 clear, its HRR bit goes to the VRR kernel.
  * The OS HRR cases resize the base buffer as before; the FR / SHG HRR kernels take it but never use it.
  * S|S-type pairs keep their 32 labels (bit 3 in place of the PURE bit) for the host's contract_SS.
  * The general kernel is the default.
* **Checks** (git-ignored scripts in `bench/grid_work/switch_test_fr/`):
  * The id function equals the rules on all 5,568 cases of the grid-suite data at all six sizes.
  * Every id for a pair in range (28,320 calls, nprim 1–40) is a label of the switch; the edge cases return
    `UINT32_MAX`; S|S-type pairs get their contract_SS bits.
  * All 472 kernel labels called through the compiled switch match the original VRR kernel in long double (192
    points, nprim 1, 2, 10, FP64 and FP32): 5,664 comparisons, 0 failed.
  * `switch_case.C` itself is not in the repository.

### 7.2 Simplified rules (current `switch_gen.py`)

After the review of section 7.1 the user asked for a simpler selection, by two criteria:
* kernels within 10% of each other count as equal;
* realism. High-L shells are usually uncontracted, so nprim > 1 essentially needs a contracted s or p shell
  (B = S, SS, P or SP), and common basis sets go up to h (L = 5). Cases with nprim > 1 and LB >= 2, or with
  LA >= 6, count as rare.

| case | nprim = 1 | nprim >= 2 |
| --- | --- | --- |
| different centers | VRR | HRR_FR from nprim = T on (T = 3 for B = S; 4 for B = P, SP, SS; 10 for LB >= 2); below T: VRR, or HRR if LB >= 2 |
| same center | VRR if B is S or SS and LA >= 3, else VRR_SHG | HRR_SHG |

The same for every batch size. Dropped from section 7.1:
* the batch-size-dependent X|SS condition (X|SS at nprim = 2, same center);
* G|D at nprim = 1;
* the LA-dependent frame-rotation thresholds and the G|G / H|F exception.

Speed of the chosen kernel relative to the best measured one (geometric mean; all six batch sizes; nprim 1, 2,
10, 30, and 3, 4, 5 for different centers at 192 points):

| | cases | 7.1 rules | 7.2 rules |
| --- | --- | --- | --- |
| realistic | 2,562 | 99.44% (97.9% of the cases within 10%) | 99.17% (96.9% within 10%) |
| rare | 3,258 | 99.69% (99.2% within 10%) | 99.06% (96.4% within 10%) |

All cases at nprim 1, 2, 10, 30 per batch size (the id test):

| batch size | 112 | 128 | 144 | 160 | 176 | 192 |
| --- | --- | --- | --- | --- | --- | --- |
| 7.1 rules | 99.67% | 99.52% | 99.58% | 99.65% | 99.63% | 99.68% |
| 7.2 rules | 99.32% | 99.48% | 98.85% | 99.22% | 99.45% | 99.54% |

Where the simplified rules miss the best kernel by more than 10%:
* **Realistic cases.**
  * Near the frame-rotation crossover at nprim 3–4 (192 points):
    * X|P, X|SP and X|SS pairs, where the choice reaches 0.75–0.88x the better of the OS kernel and HRR_FR;
    * SP|S and D|S at nprim 3 (HRR_FR 0.74–0.83x VRR).
  * F|F at nprim 1: VRR reaches 0.86–0.90x HRR at most batch sizes, but is the faster one at 128 points.
  * Same center at nprim 1, B = SP with LA >= 4: VRR_SHG down to 0.84x VRR.
  * Same center at nprim 2, at batch sizes that are not a multiple of 64: X|SS, P|P and SP|SP are up to 1.5x faster
    with VRR or VRR_SHG (SP|SS at 144 points). nprim = 2 is itself uncommon for contracted shells.
* **Rare cases.**
  * G|G, H|F and I|D at nprim 10–14: HRR_FR 0.73–0.88x HRR.
  * I, J and K shells with B = P, SP or SS at nprim 4–9: frame rotation too early, down to 0.5x for J|SP.
  * Same-center X|SS at nprim 2, LA >= 6, at non-multiple-of-64 sizes.

Checks:
* the id test (`bench/grid_work/switch_test_fr/idtest.py`, rules above) passes: 5,568 cases, 0 mismatches;
* every id for a pair in range is a switch label, and the edge cases pass;
* the switch's labels are unchanged, so the dispatch test of section 7.1 still applies.

## 8. Accuracy

The grid suite's check: every kernel, both precisions, all six batch sizes, nprim 1 / 2 / 10 / 30, on the first
grid batch and on one near the pair, against the original VRR kernel in long double. Error = max |out − ref| /
max |ref|. All 58,368 comparisons passed (limit 1e-11 FP64 / 1e-4 FP32, or 10x the original kernel's error).

| center | precision | kernel | largest error (relative to the largest integral) | error / ORIG_VRR error: median, largest |
| --- | --- | --- | --- | --- |
| different | FP32 | HRR | 6.3e-06 | 1.38, 17.6 |
| different | FP32 | HRR_FR | 4.5e-06 | 1.42, 13.2 |
| different | FP32 | ORIG_HRR | 8.7e-06 | 2.17, 24.0 |
| different | FP32 | ORIG_VRR | 1.7e-06 | 1.00, 1.0 |
| different | FP32 | VRR | 2.4e-06 | 1.00, 6.0 |
| different | FP32 | VRR_FR | 3.8e-06 | 1.21, 7.9 |
| different | FP64 | HRR | 1.3e-14 | 1.48, 11.5 |
| different | FP64 | HRR_FR | 1.0e-14 | 2.06, 11.9 |
| different | FP64 | ORIG_HRR | 1.6e-14 | 2.14, 16.7 |
| different | FP64 | ORIG_VRR | 3.0e-15 | 1.00, 1.0 |
| different | FP64 | VRR | 5.6e-15 | 1.05, 7.1 |
| different | FP64 | VRR_FR | 7.1e-15 | 1.97, 6.3 |
| same | FP32 | HRR | 2.5e-06 | 1.00, 5.2 |
| same | FP32 | HRR_SHG | 2.6e-06 | 0.95, 3.3 |
| same | FP32 | ORIG_HRR | 2.4e-06 | 1.00, 2.0 |
| same | FP32 | ORIG_VRR | 2.4e-06 | 1.00, 1.0 |
| same | FP32 | VRR | 2.5e-06 | 1.00, 3.9 |
| same | FP32 | VRR_SHG | 2.6e-06 | 1.00, 3.6 |
| same | FP64 | HRR | 9.8e-15 | 1.00, 1.6 |
| same | FP64 | HRR_SHG | 8.9e-15 | 0.91, 1.9 |
| same | FP64 | ORIG_HRR | 8.2e-15 | 1.00, 1.3 |
| same | FP64 | ORIG_VRR | 8.2e-15 | 1.00, 1.0 |
| same | FP64 | VRR | 9.8e-15 | 1.00, 1.6 |
| same | FP64 | VRR_SHG | 9.2e-15 | 1.00, 1.8 |

58368 comparisons

The FR kernels' errors are those of the OS HRR kernels (about 2x the original VRR kernel's in the median, as the
HRR step's). The SHG kernels are as accurate as the original kernels.

## 9. Operation counts

`python bench/opcount.py --table` (the generator's cost model, after CSE; per-primitive counts include the
contraction ratios, finish counts the frame coordinates; raw data `results/zen5/frame_rotation/opcounts.json`).
The cost model puts the crossover at nprim ≈ 1.6–2.0 for X|S (LA >= 3), 3–4 for most pairs and about 4 for G|G
and H|F; measured, it is 2–3, 3–7 and 13–16 (section 6.2). The operation count misses the cost of the very long
finish bodies of the large pairs (register spills, code size) and of the tile traffic: G|G accumulates 82 values
for 262 operations per primitive.

**Different centers.** Per kernel: operations per primitive / values accumulated per primitive / operations once per grid point (VRR-type kernels: per primitive / outputs). Best: the operations per grid point at nprim = 1 / 2 / 10 / 30 of the cheaper OS kernel and of the cheaper FR kernel (accumulations counted).

| pair | VRR | HRR | VRR_FR | HRR_FR | best OS | best FR | OS / FR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 9 / 3 | – | 30 / 3 | 4 / 2 / 27 | 9 / 21 / 117 / 357 | 30 / 37 / 85 / 205 | 0.30 / 0.57 / 1.38 / 1.74 |
| P\|SS | 12 / 6 | – | 43 / 6 | 6 / 4 / 41 | 12 / 30 / 174 / 534 | 43 / 57 / 137 / 337 | 0.28 / 0.53 / 1.27 / 1.58 |
| P\|P | 50 / 9 | 41 / 9 / 12 | 116 / 9 | 14 / 6 / 102 | 50 / 103 / 503 / 1503 | 116 / 136 / 296 / 696 | 0.43 / 0.76 / 1.70 / 2.16 |
| SP\|S | 10 / 4 | – | 31 / 4 | 5 / 3 / 27 | 10 / 24 / 136 / 416 | 31 / 40 / 104 / 264 | 0.32 / 0.60 / 1.31 / 1.58 |
| SP\|SS | 14 / 8 | – | 45 / 8 | 8 / 6 / 41 | 14 / 36 / 212 / 652 | 45 / 63 / 175 / 455 | 0.31 / 0.57 / 1.21 / 1.43 |
| SP\|P | 59 / 12 | 45 / 13 / 18 | 135 / 12 | 17 / 9 / 118 | 59 / 121 / 585 / 1745 | 135 / 161 / 369 / 889 | 0.44 / 0.75 / 1.59 / 1.96 |
| SP\|SP | 63 / 16 | 49 / 17 / 18 | 151 / 16 | 20 / 12 / 132 | 63 / 133 / 661 / 1981 | 151 / 184 / 440 / 1080 | 0.42 / 0.72 / 1.50 / 1.83 |
| D\|S | 41 / 6 | – | 80 / 6 | 14 / 4 / 66 | 41 / 88 / 464 / 1404 | 80 / 98 / 242 / 602 | 0.51 / 0.90 / 1.92 / 2.33 |
| D\|SS | 47 / 12 | – | 128 / 12 | 18 / 8 / 117 | 47 / 106 / 578 / 1758 | 128 / 161 / 369 / 889 | 0.37 / 0.66 / 1.57 / 1.98 |
| D\|P | 136 / 18 | 106 / 16 / 30 | 289 / 18 | 31 / 10 / 258 | 136 / 258 / 1234 / 3674 | 289 / 330 / 658 / 1478 | 0.47 / 0.78 / 1.88 / 2.49 |
| D\|SP | 142 / 24 | 112 / 22 / 30 | 348 / 24 | 35 / 14 / 309 | 142 / 276 / 1348 / 4028 | 344 / 393 / 785 / 1765 | 0.41 / 0.70 / 1.72 / 2.28 |
| D\|D | 354 / 36 | 216 / 31 / 144 | 696 / 36 | 57 / 19 / 637 | 354 / 607 / 2583 / 7523 | 694 / 770 / 1378 / 2898 | 0.51 / 0.79 / 1.87 / 2.60 |
| F\|S | 100 / 10 | – | 171 / 10 | 30 / 6 / 141 | 100 / 210 / 1090 / 3290 | 171 / 207 / 495 / 1215 | 0.58 / 1.01 / 2.20 / 2.71 |
| F\|SS | 110 / 20 | – | 284 / 20 | 36 / 12 / 263 | 110 / 240 / 1280 / 3880 | 284 / 347 / 731 / 1691 | 0.39 / 0.69 / 1.75 / 2.29 |
| F\|P | 264 / 30 | 210 / 25 / 54 | 582 / 30 | 56 / 15 / 524 | 264 / 499 / 2379 / 7079 | 580 / 651 / 1219 / 2639 | 0.46 / 0.77 / 1.95 / 2.68 |
| F\|SP | 274 / 40 | 220 / 35 / 54 | 718 / 40 | 63 / 21 / 646 | 274 / 529 / 2569 / 7669 | 709 / 793 / 1465 / 3145 | 0.39 / 0.67 / 1.75 / 2.44 |
| F\|D | 624 / 60 | 387 / 46 / 242 | 1342 / 60 | 91 / 27 / 1245 | 624 / 1062 / 4526 / 13186 | 1336 / 1454 / 2398 / 4758 | 0.47 / 0.73 / 1.89 / 2.77 |
| F\|F | 1243 / 100 | 650 / 74 / 602 | 2553 / 100 | 140 / 43 / 2404 | 1243 / 1976 / 7768 / 22248 | 2544 / 2727 / 4191 / 7851 | 0.49 / 0.72 / 1.85 / 2.83 |
| G\|S | 192 / 15 | – | 318 / 15 | 54 / 9 / 262 | 192 / 399 / 2055 / 6195 | 316 / 379 / 883 / 2143 | 0.61 / 1.05 / 2.33 / 2.89 |
| G\|SS | 207 / 30 | – | 536 / 30 | 63 / 18 / 501 | 207 / 444 / 2340 / 7080 | 536 / 645 / 1293 / 2913 | 0.39 / 0.69 / 1.81 / 2.43 |
| G\|P | 453 / 45 | 369 / 36 / 84 | 1030 / 45 | 89 / 21 / 935 | 453 / 858 / 4098 / 12198 | 1024 / 1134 / 2014 / 4214 | 0.44 / 0.76 / 2.03 / 2.89 |
| G\|SP | 468 / 60 | 384 / 51 / 84 | 1292 / 60 | 100 / 30 / 1174 | 468 / 903 / 4383 / 13083 | 1274 / 1404 / 2444 / 5044 | 0.37 / 0.64 / 1.79 / 2.59 |
| G\|D | 998 / 90 | 631 / 64 / 370 | 2300 / 90 | 138 / 37 / 2151 | 998 / 1696 / 7256 / 21156 | 2289 / 2464 / 3864 / 7364 | 0.44 / 0.69 / 1.88 / 2.87 |
| G\|F | 1872 / 150 | 993 / 100 / 880 | 4274 / 150 | 198 / 57 / 4059 | 1872 / 2966 / 11710 / 33570 | 4257 / 4512 / 6552 / 11652 | 0.44 / 0.66 / 1.79 / 2.88 |
| G\|G | 3186 / 225 | 1472 / 145 / 1724 | 7110 / 225 | 271 / 82 / 6809 | 3186 / 4813 / 17749 / 50089 | 7080 / 7433 / 10257 / 17317 | 0.45 / 0.65 / 1.73 / 2.89 |
| H\|S | 344 / 21 | – | 532 / 21 | 84 / 12 / 442 | 344 / 709 / 3629 / 10929 | 526 / 622 / 1390 / 3310 | 0.65 / 1.14 / 2.61 / 3.30 |
| H\|SS | 371 / 42 | – | 903 / 42 | 96 / 24 / 855 | 371 / 784 / 4088 / 12348 | 903 / 1071 / 2031 / 4431 | 0.41 / 0.73 / 2.01 / 2.79 |
| H\|P | 736 / 63 | 614 / 49 / 120 | 1665 / 63 | 134 / 28 / 1520 | 734 / 1397 / 6701 / 19961 | 1654 / 1816 / 3112 / 6352 | 0.44 / 0.77 / 2.15 / 3.14 |
| H\|SP | 759 / 84 | 629 / 70 / 122 | 2113 / 84 | 147 / 40 / 1933 | 751 / 1450 / 7042 / 21022 | 2080 / 2267 / 3763 / 7503 | 0.36 / 0.64 / 1.87 / 2.80 |
| H\|D | 1484 / 126 | 965 / 85 / 510 | 3628 / 126 | 194 / 48 / 3415 | 1475 / 2525 / 10925 / 31925 | 3609 / 3851 / 5787 / 10627 | 0.41 / 0.66 / 1.89 / 3.00 |
| H\|F | 2663 / 210 | 1457 / 130 / 1220 | 6626 / 210 | 267 / 73 / 6328 | 2663 / 4264 / 16960 / 48700 | 6595 / 6935 / 9655 / 16455 | 0.40 / 0.61 / 1.76 / 2.96 |
| I\|S | 558 / 28 | – | 831 / 28 | 127 / 16 / 693 | 558 / 1144 / 5832 / 17552 | 820 / 963 / 2107 / 4967 | 0.68 / 1.19 / 2.77 / 3.53 |
| I\|SS | 574 / 56 | – | 1413 / 56 | 143 / 32 / 1351 | 574 / 1204 / 6244 / 18844 | 1413 / 1669 / 3069 / 6569 | 0.41 / 0.72 / 2.03 / 2.87 |
| I\|P | 1087 / 84 | 915 / 64 / 166 | 2523 / 84 | 188 / 36 / 2316 | 1081 / 2060 / 9892 / 29472 | 2504 / 2728 / 4520 / 9000 | 0.43 / 0.76 / 2.19 / 3.27 |
| I\|SP | 1113 / 112 | 943 / 92 / 162 | 3232 / 112 | 209 / 52 / 2974 | 1105 / 2140 / 10420 / 31120 | 3183 / 3444 / 5532 / 10752 | 0.35 / 0.62 / 1.88 / 2.89 |
| I\|D | 2077 / 168 | 1404 / 109 / 680 | 5396 / 168 | 261 / 61 / 5102 | 2077 / 3597 / 15701 / 45961 | 5363 / 5685 / 8261 / 14701 | 0.39 / 0.63 / 1.90 / 3.13 |
| J\|S | 801 / 36 | – | 1223 / 36 | 176 / 20 / 1028 | 801 / 1638 / 8334 / 25074 | 1204 / 1400 / 2968 / 6888 | 0.67 / 1.17 / 2.81 / 3.64 |
| J\|SS | 849 / 72 | – | 2082 / 72 | 196 / 40 / 2013 | 849 / 1770 / 9138 / 27558 | 2082 / 2445 / 4333 / 9053 | 0.41 / 0.72 / 2.11 / 3.04 |
| J\|P | 1502 / 108 | 1292 / 81 / 210 | 3638 / 108 | 252 / 45 / 3354 | 1502 / 2875 / 13859 / 41319 | 3606 / 3903 / 6279 / 12219 | 0.42 / 0.74 / 2.21 / 3.38 |
| J\|SP | 1554 / 144 | 1333 / 117 / 210 | 4695 / 144 | 280 / 65 / 4339 | 1543 / 2993 / 14593 / 43593 | 4619 / 4964 / 7724 / 14624 | 0.33 / 0.60 / 1.89 / 2.98 |
| K\|S | 1160 / 45 | – | 1731 / 45 | 237 / 25 / 1461 | 1160 / 2365 / 12005 / 36105 | 1698 / 1960 / 4056 / 9296 | 0.68 / 1.21 / 2.96 / 3.88 |
| K\|SS | 1210 / 90 | – | 2943 / 90 | 262 / 50 / 2871 | 1210 / 2510 / 12910 / 38910 | 2943 / 3445 / 5941 / 12181 | 0.41 / 0.73 / 2.17 / 3.19 |

**Same center.** Per kernel: operations per primitive / values accumulated per primitive / operations once per grid point (VRR-type kernels: per primitive / outputs). Best: the operations per grid point at nprim = 1 / 2 / 10 / 30 of the cheaper OS kernel and of the cheaper SHG kernel (accumulations counted).

| pair | VRR | HRR | VRR_SHG | HRR_SHG | best OS | best SHG | OS / SHG |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 6 / 3 | – | 4 / 3 | 1 / 1 / 3 | 6 / 15 / 87 / 267 | 4 / 6 / 22 / 62 | 1.50 / 2.50 / 3.95 / 4.31 |
| P\|SS | 9 / 6 | – | 10 / 6 | 2 / 2 / 6 | 9 / 24 / 144 / 444 | 8 / 12 / 44 / 124 | 1.12 / 2.00 / 3.27 / 3.58 |
| P\|P | 16 / 9 | 16 / 6 / 0 | 17 / 9 | 2 / 2 / 15 | 16 / 38 / 214 / 654 | 17 / 21 / 53 / 133 | 0.94 / 1.81 / 4.04 / 4.92 |
| SP\|S | 7 / 4 | – | 5 / 4 | 2 / 2 / 3 | 7 / 18 / 106 / 326 | 5 / 9 / 41 / 121 | 1.40 / 2.00 / 2.59 / 2.69 |
| SP\|SS | 11 / 8 | – | 12 / 8 | 4 / 4 / 6 | 11 / 30 / 182 / 562 | 10 / 18 / 82 / 242 | 1.10 / 1.67 / 2.22 / 2.32 |
| SP\|P | 25 / 12 | 25 / 9 / 0 | 24 / 12 | 4 / 3 / 18 | 25 / 59 / 331 / 1011 | 22 / 29 / 85 / 225 | 1.14 / 2.03 / 3.89 / 4.49 |
| SP\|SP | 29 / 16 | 29 / 13 / 0 | 31 / 16 | 6 / 5 / 21 | 29 / 71 / 407 / 1247 | 27 / 38 / 126 / 346 | 1.07 / 1.87 / 3.23 / 3.60 |
| D\|S | 16 / 6 | – | 17 / 6 | 2 / 2 / 15 | 16 / 38 / 214 / 654 | 17 / 21 / 53 / 133 | 0.94 / 1.81 / 4.04 / 4.92 |
| D\|SS | 22 / 12 | – | 35 / 12 | 4 / 4 / 27 | 22 / 56 / 328 / 1008 | 31 / 39 / 103 / 263 | 0.71 / 1.44 / 3.18 / 3.83 |
| D\|P | 37 / 18 | 37 / 10 / 0 | 41 / 18 | 3 / 2 / 38 | 37 / 84 / 460 / 1400 | 41 / 46 / 86 / 186 | 0.90 / 1.83 / 5.35 / 7.53 |
| D\|SP | 55 / 24 | 55 / 16 / 0 | 61 / 24 | 7 / 4 / 50 | 55 / 126 / 694 / 2114 | 57 / 68 / 156 / 376 | 0.96 / 1.85 / 4.45 / 5.62 |
| D\|D | 70 / 36 | 70 / 15 / 0 | 81 / 36 | 6 / 3 / 75 | 70 / 155 / 835 / 2535 | 81 / 90 / 162 / 342 | 0.86 / 1.72 / 5.15 / 7.41 |
| F\|S | 37 / 10 | – | 41 / 10 | 3 / 2 / 38 | 37 / 84 / 460 / 1400 | 41 / 46 / 86 / 186 | 0.90 / 1.83 / 5.35 / 7.53 |
| F\|SS | 47 / 20 | – | 82 / 20 | 5 / 4 / 69 | 47 / 114 / 650 / 1990 | 74 / 83 / 155 / 335 | 0.64 / 1.37 / 4.19 / 5.94 |
| F\|P | 70 / 30 | 70 / 15 / 0 | 81 / 30 | 6 / 3 / 75 | 70 / 155 / 835 / 2535 | 81 / 90 / 162 / 342 | 0.86 / 1.72 / 5.15 / 7.41 |
| F\|SP | 108 / 40 | 108 / 25 / 0 | 125 / 40 | 11 / 5 / 106 | 108 / 241 / 1305 / 3965 | 117 / 133 / 261 / 581 | 0.92 / 1.81 / 5.00 / 6.82 |
| F\|D | 136 / 60 | 136 / 21 / 0 | 138 / 60 | 7 / 3 / 131 | 136 / 293 / 1549 / 4689 | 138 / 148 / 228 / 428 | 0.99 / 1.98 / 6.79 / 10.96 |
| F\|F | 274 / 100 | 274 / 28 / 0 | 223 / 100 | 12 / 4 / 211 | 274 / 576 / 2992 / 9032 | 223 / 239 / 367 / 687 | 1.23 / 2.41 / 8.15 / 13.15 |
| G\|S | 70 / 15 | – | 81 / 15 | 6 / 3 / 75 | 70 / 155 / 835 / 2535 | 81 / 90 / 162 / 342 | 0.86 / 1.72 / 5.15 / 7.41 |
| G\|SS | 85 / 30 | – | 160 / 30 | 9 / 6 / 139 | 85 / 200 / 1120 / 3420 | 148 / 163 / 283 / 583 | 0.57 / 1.23 / 3.96 / 5.87 |
| G\|P | 136 / 45 | 136 / 21 / 0 | 138 / 45 | 7 / 3 / 131 | 136 / 293 / 1549 / 4689 | 138 / 148 / 228 / 428 | 0.99 / 1.98 / 6.79 / 10.96 |
| G\|SP | 206 / 60 | 206 / 36 / 0 | 223 / 60 | 16 / 6 / 195 | 206 / 448 / 2384 / 7224 | 211 / 233 / 409 / 849 | 0.98 / 1.92 / 5.83 / 8.51 |
| G\|D | 274 / 90 | 274 / 28 / 0 | 223 / 90 | 12 / 4 / 211 | 274 / 576 / 2992 / 9032 | 223 / 239 / 367 / 687 | 1.23 / 2.41 / 8.15 / 13.15 |
| G\|F | 459 / 150 | 459 / 36 / 0 | 333 / 150 | 13 / 4 / 320 | 459 / 954 / 4914 / 14814 | 333 / 350 / 486 / 826 | 1.38 / 2.73 / 10.11 / 17.93 |
| G\|G | 805 / 225 | 699 / 45 / 0 | 485 / 225 | 20 / 5 / 465 | 699 / 1443 / 7395 / 22275 | 485 / 510 / 710 / 1210 | 1.44 / 2.83 / 10.42 / 18.41 |
| H\|S | 136 / 21 | – | 138 / 21 | 7 / 3 / 131 | 136 / 293 / 1549 / 4689 | 138 / 148 / 228 / 428 | 0.99 / 1.98 / 6.79 / 10.96 |
| H\|SS | 157 / 42 | – | 274 / 42 | 10 / 6 / 246 | 157 / 356 / 1948 / 5928 | 256 / 272 / 400 / 720 | 0.61 / 1.31 / 4.87 / 8.23 |
| H\|P | 274 / 63 | 274 / 28 / 0 | 223 / 63 | 12 / 4 / 211 | 274 / 576 / 2992 / 9032 | 223 / 239 / 367 / 687 | 1.23 / 2.41 / 8.15 / 13.15 |
| H\|SP | 382 / 84 | 382 / 49 / 0 | 366 / 84 | 22 / 7 / 326 | 382 / 813 / 4261 / 12881 | 348 / 377 / 609 / 1189 | 1.10 / 2.16 / 7.00 / 10.83 |
| H\|D | 459 / 126 | 459 / 36 / 0 | 333 / 126 | 13 / 4 / 320 | 459 / 954 / 4914 / 14814 | 333 / 350 / 486 / 826 | 1.38 / 2.73 / 10.11 / 17.93 |
| H\|F | 805 / 210 | 699 / 45 / 0 | 485 / 210 | 20 / 5 / 465 | 699 / 1443 / 7395 / 22275 | 485 / 510 / 710 / 1210 | 1.44 / 2.83 / 10.42 / 18.41 |
| H\|G | 1259 / 315 | 979 / 55 / 0 | 672 / 315 | 21 / 5 / 651 | 979 / 2013 / 10285 / 30965 | 672 / 698 / 906 / 1426 | 1.46 / 2.88 / 11.35 / 21.71 |
| H\|H | 1918 / 441 | 1320 / 66 / 0 | 917 / 441 | 30 / 6 / 887 | 1320 / 2706 / 13794 / 41514 | 917 / 953 / 1241 / 1961 | 1.44 / 2.84 / 11.12 / 21.17 |
| I\|S | 274 / 28 | – | 223 / 28 | 12 / 4 / 211 | 274 / 576 / 2992 / 9032 | 223 / 239 / 367 / 687 | 1.23 / 2.41 / 8.15 / 13.15 |
| I\|SS | 302 / 56 | – | 441 / 56 | 16 / 8 / 401 | 302 / 660 / 3524 / 10684 | 417 / 441 / 633 / 1113 | 0.72 / 1.50 / 5.57 / 9.60 |
| I\|P | 459 / 84 | 459 / 36 / 0 | 333 / 84 | 13 / 4 / 320 | 459 / 954 / 4914 / 14814 | 333 / 350 / 486 / 826 | 1.38 / 2.73 / 10.11 / 17.93 |
| I\|SP | 658 / 112 | 622 / 64 / 0 | 562 / 112 | 28 / 8 / 510 | 622 / 1308 / 6796 / 20516 | 538 / 574 / 862 / 1582 | 1.16 / 2.28 / 7.88 / 12.97 |
| I\|D | 805 / 168 | 699 / 45 / 0 | 485 / 168 | 20 / 5 / 465 | 699 / 1443 / 7395 / 22275 | 485 / 510 / 710 / 1210 | 1.44 / 2.83 / 10.42 / 18.41 |
| I\|F | 1259 / 280 | 979 / 55 / 0 | 672 / 280 | 21 / 5 / 651 | 979 / 2013 / 10285 / 30965 | 672 / 698 / 906 / 1426 | 1.46 / 2.88 / 11.35 / 21.71 |
| I\|G | 1918 / 420 | 1320 / 66 / 0 | 917 / 420 | 30 / 6 / 887 | 1320 / 2706 / 13794 / 41514 | 917 / 953 / 1241 / 1961 | 1.44 / 2.84 / 11.12 / 21.17 |
| I\|H | 2855 / 588 | 1747 / 78 / 0 | 1209 / 588 | 31 / 6 / 1178 | 1747 / 3572 / 18172 / 54672 | 1209 / 1246 / 1542 / 2282 | 1.44 / 2.87 / 11.78 / 23.96 |
| I\|I | 3842 / 784 | 2266 / 91 / 0 | 1577 / 784 | 42 / 7 / 1535 | 2266 / 4623 / 23479 / 70619 | 1577 / 1626 / 2018 / 2998 | 1.44 / 2.84 / 11.63 / 23.56 |
| J\|S | 459 / 36 | – | 333 / 36 | 13 / 4 / 320 | 459 / 954 / 4914 / 14814 | 333 / 350 / 486 / 826 | 1.38 / 2.73 / 10.11 / 17.93 |
| J\|SS | 495 / 72 | – | 662 / 72 | 17 / 8 / 613 | 495 / 1062 / 5598 / 16938 | 630 / 655 / 855 / 1355 | 0.79 / 1.62 / 6.55 / 12.50 |
| J\|P | 805 / 108 | 699 / 45 / 0 | 485 / 108 | 20 / 5 / 465 | 699 / 1443 / 7395 / 22275 | 485 / 510 / 710 / 1210 | 1.44 / 2.83 / 10.42 / 18.41 |
| J\|SP | 1065 / 144 | 915 / 81 / 0 | 826 / 144 | 36 / 9 / 758 | 915 / 1911 / 9879 / 29799 | 794 / 839 / 1199 / 2099 | 1.15 / 2.28 / 8.24 / 14.20 |
| J\|D | 1259 / 216 | 979 / 55 / 0 | 672 / 216 | 21 / 5 / 651 | 979 / 2013 / 10285 / 30965 | 672 / 698 / 906 / 1426 | 1.46 / 2.88 / 11.35 / 21.71 |
| J\|F | 1918 / 360 | 1320 / 66 / 0 | 917 / 360 | 30 / 6 / 887 | 1320 / 2706 / 13794 / 41514 | 917 / 953 / 1241 / 1961 | 1.44 / 2.84 / 11.12 / 21.17 |
| J\|G | 2855 / 540 | 1747 / 78 / 0 | 1209 / 540 | 31 / 6 / 1178 | 1747 / 3572 / 18172 / 54672 | 1209 / 1246 / 1542 / 2282 | 1.44 / 2.87 / 11.78 / 23.96 |
| J\|H | 3842 / 756 | 2266 / 91 / 0 | 1577 / 756 | 42 / 7 / 1535 | 2266 / 4623 / 23479 / 70619 | 1577 / 1626 / 2018 / 2998 | 1.44 / 2.84 / 11.63 / 23.56 |
| K\|S | 699 / 45 | – | 485 / 45 | 20 / 5 / 465 | 699 / 1443 / 7395 / 22275 | 485 / 510 / 710 / 1210 | 1.44 / 2.83 / 10.42 / 18.41 |
| K\|SS | 744 / 90 | – | 962 / 90 | 25 / 10 / 897 | 744 / 1578 / 8250 / 24930 | 922 / 957 / 1237 / 1937 | 0.81 / 1.65 / 6.67 / 12.87 |
| K\|P | 1259 / 135 | 979 / 55 / 0 | 672 / 135 | 21 / 5 / 651 | 979 / 2013 / 10285 / 30965 | 672 / 698 / 906 / 1426 | 1.46 / 2.88 / 11.35 / 21.71 |
| K\|SP | 1652 / 180 | 1286 / 100 / 0 | 1168 / 180 | 45 / 10 / 1083 | 1286 / 2672 / 13760 / 41480 | 1128 / 1183 / 1623 / 2723 | 1.14 / 2.26 / 8.48 / 15.23 |
| K\|D | 1918 / 270 | 1320 / 66 / 0 | 917 / 270 | 30 / 6 / 887 | 1320 / 2706 / 13794 / 41514 | 917 / 953 / 1241 / 1961 | 1.44 / 2.84 / 11.12 / 21.17 |
| K\|F | 2855 / 450 | 1747 / 78 / 0 | 1209 / 450 | 31 / 6 / 1178 | 1747 / 3572 / 18172 / 54672 | 1209 / 1246 / 1542 / 2282 | 1.44 / 2.87 / 11.78 / 23.96 |
| K\|G | 3842 / 675 | 2266 / 91 / 0 | 1577 / 675 | 42 / 7 / 1535 | 2266 / 4623 / 23479 / 70619 | 1577 / 1626 / 2018 / 2998 | 1.44 / 2.84 / 11.63 / 23.56 |
| L\|S | 979 / 55 | – | 672 / 55 | 21 / 5 / 651 | 979 / 2013 / 10285 / 30965 | 672 / 698 / 906 / 1426 | 1.46 / 2.88 / 11.35 / 21.71 |
| L\|SS | 1034 / 110 | – | 1338 / 110 | 26 / 10 / 1262 | 1034 / 2178 / 11330 / 34210 | 1288 / 1324 / 1612 / 2332 | 0.80 / 1.65 / 7.03 / 14.67 |
| L\|P | 1918 / 165 | 1320 / 66 / 0 | 917 / 165 | 30 / 6 / 887 | 1320 / 2706 / 13794 / 41514 | 917 / 953 / 1241 / 1961 | 1.44 / 2.84 / 11.12 / 21.17 |
| L\|SP | 2280 / 220 | 1722 / 121 / 0 | 1603 / 220 | 55 / 11 / 1498 | 1722 / 3565 / 18309 / 55169 | 1553 / 1619 / 2147 / 3467 | 1.11 / 2.20 / 8.53 / 15.91 |
| L\|D | 2855 / 330 | 1747 / 78 / 0 | 1209 / 330 | 31 / 6 / 1178 | 1747 / 3572 / 18172 / 54672 | 1209 / 1246 / 1542 / 2282 | 1.44 / 2.87 / 11.78 / 23.96 |
| L\|F | 3842 / 550 | 2266 / 91 / 0 | 1577 / 550 | 42 / 7 / 1535 | 2266 / 4623 / 23479 / 70619 | 1577 / 1626 / 2018 / 2998 | 1.44 / 2.84 / 11.63 / 23.56 |
| M\|S | 1320 / 66 | – | 917 / 66 | 30 / 6 / 887 | 1320 / 2706 / 13794 / 41514 | 917 / 953 / 1241 / 1961 | 1.44 / 2.84 / 11.12 / 21.17 |
| M\|SS | 1386 / 132 | – | 1823 / 132 | 36 / 12 / 1727 | 1386 / 2904 / 15048 / 45408 | 1763 / 1811 / 2195 / 3155 | 0.79 / 1.60 / 6.86 / 14.39 |
| M\|P | 2567 / 198 | 1747 / 78 / 0 | 1209 / 198 | 31 / 6 / 1178 | 1747 / 3572 / 18172 / 54672 | 1209 / 1246 / 1542 / 2282 | 1.44 / 2.87 / 11.78 / 23.96 |
| M\|SP | 2961 / 264 | 2254 / 144 / 0 | 2144 / 264 | 66 / 12 / 2018 | 2254 / 4652 / 23836 / 71796 | 2084 / 2162 / 2786 / 4346 | 1.08 / 2.15 / 8.56 / 16.52 |
| M\|D | 3842 / 396 | 2266 / 91 / 0 | 1577 / 396 | 42 / 7 / 1535 | 2266 / 4623 / 23479 / 70619 | 1577 / 1626 / 2018 / 2998 | 1.44 / 2.84 / 11.63 / 23.56 |
| N\|S | 1747 / 78 | – | 1209 / 78 | 31 / 6 / 1178 | 1747 / 3572 / 18172 / 54672 | 1209 / 1246 / 1542 / 2282 | 1.44 / 2.87 / 11.78 / 23.96 |
| N\|SS | 1825 / 156 | – | 2410 / 156 | 37 / 12 / 2301 | 1825 / 3806 / 19654 / 59274 | 2338 / 2387 / 2779 / 3759 | 0.78 / 1.59 / 7.07 / 15.77 |
| N\|P | 3290 / 234 | 2266 / 91 / 0 | 1577 / 234 | 42 / 7 / 1535 | 2266 / 4623 / 23479 / 70619 | 1577 / 1626 / 2018 / 2998 | 1.44 / 2.84 / 11.63 / 23.56 |
| N\|SP | 3770 / 312 | 2908 / 169 / 0 | 2807 / 312 | 77 / 13 / 2658 | 2908 / 5985 / 30601 / 92141 | 2735 / 2825 / 3545 / 5345 | 1.06 / 2.12 / 8.63 / 17.24 |
| O\|S | 2266 / 91 | – | 1577 / 91 | 42 / 7 / 1535 | 2266 / 4623 / 23479 / 70619 | 1577 / 1626 / 2018 / 2998 | 1.44 / 2.84 / 11.63 / 23.56 |
| O\|SS | 2357 / 182 | – | 3140 / 182 | 49 / 14 / 3007 | 2357 / 4896 / 25208 / 75988 | 3056 / 3119 / 3623 / 4883 | 0.77 / 1.57 / 6.96 / 15.56 |

Expression building time (opcount, sum over the pairs, s): HRR 668, HRR_FR 18, HRR_SHG 12, VRR 2714, VRR_FR 19, VRR_SHG 11

## 10. Generation, compile cost and code size

| | different centers | | | | same center | | | |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kernel | VRR | HRR | VRR_FR | HRR_FR | VRR | HRR | VRR_SHG | HRR_SHG |
| kernels | 42 | 24 | 42 | 42 | 74 | 48 | 74 | 74 |
| expression building, all pairs (s) | 38 | 20 | 19 | 18 | 2677 | 649 | 11 | 12 |
| compile, all pairs (user s) | 181 | 56 | 1,504 | 1,226 | 1,667 | 146 | 1,221 | 801 |
| compile, median / largest (s) | 2.0 / 28 | 2.0 / 9.7 | 7.3 / 286 | 4.6 / 273 | 5.2 / 197 | 2.9 / 8.3 | 4.3 / 149 | 2.6 / 102 |
| compiler peak memory, largest (MB) | 371 | 378 | 697 | 703 | 696 | 236 | 455 | 386 |
| object code, median (KB) | 73 | 54 | 201 | 118 | 135 | 77 | 129 | 69 |

(Compile: one kernel per translation unit, `-O3 -march=native -ffast-math -fopenmp-simd`, 44 in parallel. The
original generator's kernels for comparison: 2,648 s different-center VRR, up to 685 s for G|G.)

* The frame-rotation expressions are cheap to build: 37 s for all 84 FR kernels together, about as much as the
  different-center OS kernels (58 s). The same-center OS kernels take 3,300 s, because the generator also builds
  their fully unrolled candidates (up to L = 12).
* The FR kernels compile slower and are larger. The finish of a large pair is one long loop body: G|G about 6,000
  operations. VRR_FR has it in the per-primitive body of both the untiled and the tiled path.
* Same-center OS HRR kernels with more than about 500 outputs (I|H, J|G, I|I, J|H, K|G, L|F) run about 10x slower
  than their operation count suggests (0.08x the best kernel at nprim = 1). The cause was not investigated; the
  rules never choose them.

## 11. Observations and possible next steps

* **The frame rotation pays off from a few primitives on.** For pairs of contracted shells, e.g. the
  general-contracted s shells of cc-pVXZ with 8–10 primitives and contracted p shells with 3–4, there are tens of
  primitive pairs. There HRR_FR is the kernel of choice: 1.3–1.8x the best OS kernel at nprim = 10 and 1.5–2.2x at
  30 for the s / p pairs, up to 3.7x for high L. For pairs of uncontracted shells (nprim 1–2) the OS kernels stay.
* **The Cartesian back-rotation is the price.** A Cartesian shell rotates in two block stages, (n+1) x (n+1)
  blocks per degree n: 188 operations per index vector for G (15 functions), while round 5 rotated only the 9 pure
  functions per G index, in a factored form. This is why the Cartesian FR kernels need more primitives than round
  5's PURE kernels did. Possible reductions:
  * Rotate in the host's contraction instead: a local-frame output, with the density rows rotated per pair. Only
    one index would then need rotating, per pair and grid point.
  * Use the structure (a'|b')' = f(ax+bx, ay+by, az, bz) of the frame integrals, which the current rotation ignores.
  * Decompose into harmonic components (r² S_{L-2}, ...) and rotate those with the D_z(φ) B(θ) factorization of
    round 5.
* **VRR_FR could be dropped.** It is never chosen, and it is the largest and slowest to compile.
* **Accumulation-bound tiles.** As in round 5, the HRR_FR tiles move more values than they compute (G|G: 82
  accumulated for 262 operations per primitive). Summing two primitives before each tile update would halve that
  traffic.
* **The X|SS finish runs twice.** X|SS frame-rotation kernels run the finish once per S function. The finish is
  linear, so a combined accumulation is not possible (different coefficients). X|SS switch to FR later than X|S.
* **The rules' nprim 3–9 thresholds** come from one batch size (192). They are the most uncertain part of the
  rules, though near a crossover both kernels are about equally fast.
* **Same center.** With one algorithm per kernel the host chooses as follows:
  * nprim = 1: the fused SHG (VRR_SHG) or, for X|S-type pairs, the recurrence;
  * nprim >= 2: the tiled SHG.

  The old combined kernel did the same automatically with the recurrence, but not with the fused SHG, which is new
  and wins 31–38 pairs at nprim = 1.

## 12. Prompts and console output

Every prompt of this round (from the frame-rotation prompt on), the answers to Claude's questions, and Claude's text output, from the session log up to the writing of this report (tool calls and their output are not included). Claude's approved plan follows the plan approval.

**Prompt** (2026-12-18 00:22:03 UTC)

/plan Thank you! I would like to take things in another direction. I believe the kernel generation is getting a bit too complicated and would like to scale things back. For one, I plan to only compute Cartesian integrals as integration of the pure kernels is a bit too complicated, and has other issues with memory. However, I do like the frame rotation idea currently used in the pure kernels. This seems to eliminate much of the per-primitive work. Instead of having pure kernels, I would like for you to test how well the frame rotation can be integrated into the current Cartesian integral kernels:
- I do not plan to ever merge the experimental branch; this exists just for prototyping. Let us begin a new GitHub branch called "frame_rotation."
- Copy the existing experimental branch to this branch, but eliminate any code related to the pure kernels (including from the testing scripts). Also, exclude the round reports and any actual generated data from this branch (keep the test scripts).
- Try to simplify and condense the kernel generation code as much as possible to prevent bloat; ensure the generated kernels are the same before and after.
- Develop a new scheme for working the frame rotation idea into the Cartesian kernels. It would be nice for the VRR/HRR generators to accept an additional "frame_rotation=True/False" kwarg to choose whether or not to generate kernels using the frame rotation.
- Benchmark the frame rotation kernels versus the non-rotation kernels and the original kernels (VRR/HRR) using the same protocol as before and report the results.
There is also a philosophical design change I would like made. It seems that the current pure kernels default to the standard VRR and convert to pure for certain numbers of primitives. I do not want the kernels themselves to be making this selection. It is ok for one kernel type to be slower than another; the selection is made after generation using the kernel id and switch case. Also, once the results are produced, please re-generate the scripts for producing the switch case and kernel id as pure kernels will no longer be used. We can simply replace the pure bit with a frame-rotation bit.

**Claude** (2026-12-18 00:22:32 UTC)

Still exploring (read-only): generator and benchmark scripts read; now checking the remaining test scripts and READMEs before designing the frame-rotation scheme.

**Claude** (2026-12-18 00:30:29 UTC)

I've finished reading the code. Before writing the plan I need four design decisions from you.

**Questions (Claude)** (2026-12-18 00:30:40 UTC)

- **FR kernels**: Frame rotation only applies to different centers, and I'd build it like the PURE kernels' fastest form: rotate so AB lies along z, do a 1-D recurrence along AB per primitive, then expand the transverse part and rotate the Cartesian results back. What should VRR+FR and HRR+FR mean? My operation counts say the back-rotation is costly at high L (about 5,600 operations per grid point for G|G, 72 for P|P), so FR should only pay off at larger nprim. Options: *Both, VRR+FR fused (Recommended)* (VRR+FR: all work per primitive, including the back-rotation, summed into the outputs like a VRR kernel (the cheapest FR form at nprim = 1, probably never faster than plain VRR). HRR+FR: per primitive only the 1-D recurrence, summed in a tile; HRR along AB, transverse expansion and back-rotation once per grid point. HRR+FR also exists for X|S and X|SS (the P|S case).); *HRR+FR only* (Only generate_hrr takes frame_rotation (also for LB = 0). No VRR+FR kernels, fewer kernels to generate and time; the FR bit then always goes with the HRR bit.)
- **SHG switch**: The same-center VRR kernels also pick their algorithm inside the kernel: the OS recurrence for nprim = 1, SHG for nprim >= 2 (SNK_SHG_MIN_NPRIM). Should that internal choice go too, under your no-selection-inside-kernels rule? Options: *Split it (Recommended)* (Same-center VRR = recurrence only. Same-center HRR = SHG only, now also for X|S and X|SS. The switch picks between them. Changes the same-center VRR kernels, verified separately after the byte-identical cleanup. The VRR untiled loop for nprim < 3 stays: same arithmetic, only loop order.); *Keep as is* (Same-center kernels stay byte-identical. The rule applies only to the new FR kernels.)
- **Simplify**: How far should the simplification go? The default kernels stay byte-identical either way. Options: *Drop legacy options (Recommended)* (Remove options the defaults never use and that only reproduce earlier rounds: store_order 'asap', tile_bytes=None, hrr_store_order, path_search True/False (stored plans always used where cheaper; pathsearch.py remains the tool that makes the plans). method stays. Old variants stay reachable through git history.); *Keep every option* (Remove only the pure code, dead code and duplication. Every option still generates the same kernels byte for byte.)
- **Results**: Where should the frame-rotation results go, given that the branch should have no round reports or generated data? Options: *Chat + README section (Recommended)* (Full results reported here. bench/README.md (rewritten as method and how-to-run documentation, no old results) gets a short frame-rotation section with the headline numbers. Raw CSVs stay in the git-ignored work directory.); *Full report committed* (A report file as in earlier rounds (changes, per-kernel results, prompts and console output), plus the result CSVs, committed on the branch.); *Report committed, no CSVs* (The report file is committed; the raw CSVs stay in the git-ignored work directory.)

**Answer** (2026-12-18 00:41:40 UTC)

The user answered: "Frame rotation only applies to different centers, and I'd build it like the PURE kernels' fastest form: rotate so AB lies along z, do a 1-D recurrence along AB per primitive, then expand the transverse part and rotate the Cartesian results back. What should VRR+FR and HRR+FR mean? My operation counts say the back-rotation is costly at high L (about 5,600 operations per grid point for G|G, 72 for P|P), so FR should only pay off at larger nprim."="Both, VRR+FR fused (Recommended)", "The same-center VRR kernels also pick their algorithm inside the kernel: the OS recurrence for nprim = 1, SHG for nprim >= 2 (SNK_SHG_MIN_NPRIM). Should that internal choice go too, under your no-selection-inside-kernels rule?"="Split the kernels; let us generate both OS and SHG kernels for VRR and HRR and time them separately.", "How far should the simplification go? The default kernels stay byte-identical either way."="Drop legacy options (Recommended)", "Where should the frame-rotation results go, given that the branch should have no round reports or generated data?"="Let us do the full report committed. Begin with the first prompt here.". Read the answers carefully — they may request clarification, changes, or that you not proceed — and follow what they actually say.

**Prompt** (2026-12-18 00:42:13 UTC)

Also, please pause before running the tests as I have some things running I will stop beforehand.

**Claude** (2026-12-18 00:45:26 UTC)

[plan submitted for approval]

**Answer** (2026-12-18 00:47:45 UTC)

Plan approved.

<details><summary>The approved plan</summary>

#### Branch `frame_rotation`: Cartesian kernels only, frame rotation, OS and SHG split

##### Context
Kernel generation on `experimental/codegen-optimizations` has grown complicated. You will only compute
Cartesian integrals, so the PURE kernels go. Their frame rotation stays: AB along z, P − A along AB, so
the grid offset across AB is the same for every primitive. This round tests that idea inside the
Cartesian VRR/HRR kernels.

Design rule: a kernel never chooses its algorithm by nprim. Every algorithm is its own kernel, and the
kernel id and switch choose after generation.

Your decisions:
- **Frame rotation:** VRR+FR is fused, HRR+FR is tiled; both are built and timed.
- **Same center:** OS and SHG become separate kernels for VRR and HRR, all timed.
- **Options:** the legacy options are dropped.
- **Report:** the full report and result CSVs are committed. Its prompts section starts with the
  frame-rotation prompt.

Repository: `snk_integral_codegen_claude`. Python: `/home/j1438/anaconda3/bin/python`.

**Pause (you asked).** Code edits come first. Before the first test or heavy job I stop and wait for
your go-ahead, since you have jobs running that you will stop first. "Heavy" means generating the
reference set, `regress.py`, the exact checks, and the grid-suite generation, build and run. After
your go-ahead, the tests and the benchmark in stages 1–5 run without further pauses unless you say
otherwise.

##### Stage 0: branch
- `git checkout -b frame_rotation` from `experimental/codegen-optimizations` at 438f261. History is
  kept, so the scripts that export `f15df00` (original) and `6443db9` (ng1 reference) from git still
  work.
- `stash@{0}` is left alone.

##### Stage 1: remove PURE code and data, simplify (default kernels byte-identical)
1. **Reference set first.** Generate a reference with the generator at 438f261, exported by
   `common.export_generator`, into the scratchpad. It holds every VRR/HRR kernel of the grid suite at
   default options: 138 pairs, both centers, SP/SS multishells. It also holds the `regress.py` kernels
   under each option kept below (`method` cse/dag/hgp, `store_order` end/greedy, `tile_bytes`
   64/32768, `greedy_min_live` 16).
2. **Delete:**
   - `pure.py`, `bench/pure_summarize.py`, `bench/ROUND{2,3,4,5}_REPORT.md`, `bench/results/`.
   - `codegen.generate_pure` and its helpers (`_pure_*`, `pure_kernel_exprs`).
   - The `pure` argument in `codestrings.py`.
   - The PURE parts of `main.py`, `README.md`, `bench/common.py`, `sweep.py`, `regress.py`,
     `opcount.py`, `grid_suite.py`, `grid_harness.h` and `grid_table.py`, and the PURE cases in
     `switch_gen.py` (stage 5 rewrites it).
   - `paths/` and the grid file stay: they are generator and benchmark inputs.
3. **Drop the legacy options.** The plans in `paths/` are always used where cheaper.
   `pathsearch.py --search/--check` stays as the tool that makes and checks the plans.

   | option | after |
   | --- | --- |
   | `store_order='asap'` | removed |
   | `tile_bytes=None` | removed, with the untiled HRR path and `max_base` |
   | `hrr_store_order` | removed; the HRR step follows `store_order`, as by default today |
   | `path_search` | removed, including the on-the-fly search during generation |
   | `method` | kept |
   | `greedy_min_live` | kept |
   | the VRR untiled loop for nprim < 3 | kept: same arithmetic, only the loop order |

4. **Condense.**
   - Fold the six near-identical branches of the `recurrences.py` sympy `VRR` class, and `HRR_ltr` /
     `HRR_rtl`, into axis loops that build the same expressions.
   - Share the boilerplate of the `generate_vrr` and `generate_hrr` headers and drivers.
   - Prune `sweep.py` VARIANTS to `orig`, `ng1` (accuracy reference), `ng` and the kept options.
   - Rewrite `bench/README.md` as method and how-to-run documentation with no old results.
   - Line counts before and after go in the report.
5. **Verify.**
   - `diff -r` against the reference set must be empty.
   - `python shg.py`, `python pathsearch.py --check` and `bench/regress.py` must pass.
6. **Commit and push** `frame_rotation` to origin. This creates the GitHub branch.

##### Stage 2: same center, OS and SHG as separate kernels
`generate_vrr` and `generate_hrr` get the kwarg `shg=False`, valid for same center only. `'shg'` is no
longer a `method` value. `SNK_SHG_MIN_NPRIM`, `shg_min_nprim` and the `_into`/`_name` fallback
embedding are removed.

| kernel | what it does |
| --- | --- |
| `VRR_A_B_SAMECENTER` | OS recurrence (cheapest of cse/dag), tiled as today. Equals today's `_os` fallback. |
| `HRR_A_B_SAMECENTER` (LB > 0) | accumulates the base [LA+LB\|0] in the tile; HRR step = relabeling (AB = 0) |
| `VRR_A_B_SAMECENTER_SHG` (new, fused) | radial scalars and angular part per primitive, summed into the outputs: `shg.finish_dag` with acc = the primitive's radial expressions |
| `HRR_A_B_SAMECENTER_SHG` (any LB, also X\|S and X\|SS) | today's tiled SHG kernel |

Verify:
- The new OS VRR kernels equal the old `_os` functions after renaming, and the new HRR_SHG kernels
  equal the old HRR_SAMECENTER kernels after renaming.
- `shg.py` also checks the fused form exactly.
- `regress.py` gets cases for all four kernels, including LB = 0.
- Commit.

##### Stage 3: frame rotation (`frame_rotation=True`, different centers only)
New module `frame.py`, built from round 5's `pure.py` (git 438f261) and reduced to frame `'zy'`, method
`'sep'`, the per-call setup, the per-primitive scalars and the mpmath checks. It adds a Cartesian
back-rotation. `codegen` builds both kernels on its existing VRR/HRR writers, adding a per-call frame
struct, a setup in double, and a coords tile for HRR.

**The frame.**
- r' = Q r with Q = Ry(−θ)Rz(−φ), so AB' = (0, 0, R) and PA'_p = (0, 0, a_p), a_p = n·PA_p.
- t = G' − P'_p = (tx, ty, tz0 − (a_p − a_0)), where tx, ty and tz0 come from primitive 0.

**Per primitive ('sep').**
- The 1-D OS recurrence along z:
  W^(n)(ez) = a W^(n)(ez−1) + tz W^(n+1)(ez−1) + (ez−1)·tpi·Z^(n)_1(ez−2).
- Z^(n)_J = Z^(n)_{J−1} − Z^(n+1)_{J−1}.
- Accumulate δ^J Z^(n)_J(ez) per block, with δ = 1/(4p).

**After the contraction.**
- z-HRR: H(az, bz+1) = H(az+1, bz) + R·H(az, bz).
- Transverse expansion in tx and ty, giving (a'|b')'.
- Back-rotation to the original frame: x^a = (Qᵀr')^a with Qᵀ = Rz(φ)Ry(θ). For each shell index this
  is two block-diagonal stages: Ry, with blocks by y power, then Rz, with blocks by z power. A degree-n
  block costs (n+1)(2n+1) operations; the entries are polynomials in cos/sin, computed per call.

**Back-rotation cost per grid point:**

| pair | operations |
| --- | --- |
| P\|S | 12 |
| P\|P | 72 |
| D\|D | 504 |
| F\|F | 1,960 |
| G\|F | 3,350 |
| G\|G | 5,640 |

**The two kernels.**

| kernel | structure |
| --- | --- |
| `VRR_A_B_FR` (fused) | the same DAG on the primitive's own values: frame coords from its own PG, z-HRR, transverse expansion, rotation, × ratio, summed into the outputs. VRR loop structure. |
| `HRR_A_B_FR` (tiled, any LB including X\|S and X\|SS) | per tile, the coords of primitive 0, per-primitive accumulation, then the finish per tile |

Both need physical inputs (P − A parallel to AB); HRR+FR also needs PG_p = PG_0 + (PA_p − PA_0). FR and
SHG kernels keep their kind's argument list. HRR kernels keep `base_integrals`, which no tiled kernel
uses; whether to drop it is your call later.

**Verify.**
- `python frame.py --check`: 50-digit mpmath against the OS recurrence, fused and tiled, for every pair
  with LA + LB ≤ 8 in both orders, and the SP/SPD/SS multishells.
- `regress.py` FR cases on consistent inputs: nprim 1 and 3, gb 37, also `tile_bytes` 64.
- `opcount.py --fr`: per-primitive, accumulated and finish counts against VRR/HRR.
- Commit.

##### Stage 4: benchmark (grid-suite protocol)
- **Pairs and kernel types.** All 138 pairs (51 different-center, 87 same-center). Kernel types `VRR`,
  `HRR`, `VRR_FR`, `HRR_FR` (different centers), `VRR_SHG`, `HRR_SHG` (same center), and `ORIG_VRR`,
  `ORIG_HRR` (original generator). About 740 kernels.
- **Settings.** gb 112, 128, 144, 160, 176, 192; nprim 1, 2, 10, 30; 4 runs at once on CPUs
  2/8/14/20, each with its own layout. The check phase compares against the original VRR kernel in
  long double, with the same limits as before.
- **Where.** Fresh work directory `bench/grid_work/fr/` (git-ignored). Results go to
  `bench/results/zen5/frame_rotation/gb<N>/`: `run1–4.csv`, `average.csv`, `check.csv`, `fastest.csv`.
  PNG tables are not committed.
- **Cost.** Estimated 1.5–2 h of running plus generation and compiling. Generation time, compile time
  and code size are also recorded.

##### Stage 5: kernel id and switch (`switch_gen.py`)
- **Bit 3** (was PURE) = FR for different centers, SHG for same center.
- **Function.** `snk_kernel_id(vla, vlb, LAmax, LBmax, size_t nprim, bool same_center)`; `both_pure`
  is gone. Rules are fitted to the new data for each `--gb`. Guards and the `UINT32_MAX` behaviour stay
  as now.
- **Cases per pair and center:**
  - VRR;
  - HRR when LB > 0; when LB = 0, HRR with bit 3 clear goes to VRR;
  - VRR+FR/SHG;
  - HRR+FR/SHG.
- **HRR cases.** OS HRR cases keep `m_base_integrals.resize(N*gb_size)`; FR/SHG HRR cases pass
  `.data()` with a "not used" comment.
- **S|S block.** 32 labels as now, with bit 3 in place of PURE.
- **Checks.**
  - The git-ignored dispatch test calls every label through the compiled switch and checks it as in
    the grid suite.
  - The id test compares the id function against the rules on every case at all six sizes, checks the
    edge cases, and confirms every id is a label or `UINT32_MAX`.
- The generated `switch_case.C` is not committed.

##### Stage 6: report, commit, push
- **`bench/FRAME_ROTATION_REPORT.md`:**
  - every change, with line counts;
  - the frame-rotation scheme and derivation;
  - operation counts per pair;
  - per-pair results for every nprim, precision and center (gb 192 in the text, all sizes in the CSVs);
  - the rules and the switch;
  - accuracy;
  - generation and compile cost;
  - all prompts, beginning with the frame-rotation prompt, with the answers to the questions, and
    Claude's console output from the session log, checked for missing messages.
- **Other updates.** Update `README.md`, `main.py` examples and `bench/README.md` (point to the
  report).
- **Commit and push.** Commit the report and CSVs, then push.
- **Memory.** Update the memory files (new branch, kernel set, bit 3).
</details>


**Claude** (2026-12-18 00:48:58 UTC)

Branch created. Now the stage 1 code edits (no tests until you give the go-ahead). First, the condensed `codegen.py` without the PURE code and legacy options:

**Claude** (2026-12-18 00:52:08 UTC)

Now `recurrences.py`: fold the six-branch `VRR` class and the two HRR classes into memoized functions that build the same expressions.

**Claude** (2026-12-18 00:53:43 UTC)

I'll rewrite `regress.py` whole instead of patching it:

**Claude** (2026-12-18 00:54:12 UTC)

Now `sweep.py`: drop the PURE variants, harness parts and legacy-option variants.

**Claude** (2026-12-18 00:55:27 UTC)

Still on stage 1 code edits (no tests run). `regress.py`, `sweep.py` and `opcount.py` have no PURE code left; next are the grid suite, harness and table scripts.

**Claude** (2026-12-18 00:56:34 UTC)

Now `main.py`: the examples without the PURE kernels and the dropped options.

**Claude** (2026-12-18 00:57:00 UTC)

Quick single-core sanity check: generate three small kernels with old and new code and compare.

**Claude** (2026-12-18 00:57:16 UTC)

Byte-identical for those. Now the rewritten `bench/README.md` (methods and how to run, no old results):

**Claude** (2026-12-18 00:58:03 UTC)

Stage 1 code is done: 7,520 lines down to 4,405 across the generator, bench scripts and READMEs. I'll commit it locally (not pushed until verified) and move on to stage 2.

**Claude** (2026-12-18 01:02:12 UTC)

Quick single-core sanity check of the frame construction on a few small pairs (seconds):

**Claude** (2026-12-18 01:03:30 UTC)

Now the generator functions themselves (from the "Kernel bodies" section to the end of `codegen.py`):

**Claude** (2026-12-18 01:04:21 UTC)

I'm moving `zy_dpa`'s primitive-0 term into the frame struct (`zy_pa0`), because the small-batch path offsets the PA pointers per primitive. Now the new tail of `codegen.py`:

**Claude** (2026-12-18 01:05:58 UTC)

Smoke test: generate one small kernel of each new type and compile it single-threaded at -O1.

**Claude** (2026-12-18 01:06:04 UTC)

That was my one-line wrapper (the `#include` needs its own line). Retrying:

**Claude** (2026-12-18 01:06:10 UTC)

Everything compiles warning-free with -Wall. Next, a quick numeric check of these kernels against the OS VRR kernel: double precision, consistent inputs, nprim 1 and 3, gb 37 and 130.

**Claude** (2026-12-18 01:07:26 UTC)

116 pairs and 608 kernels: the 22 X|SS pairs were already part of the 116, so the plan's estimate of about 740 was high. Now `regress.py` with all six kinds:

**Claude** (2026-12-18 01:08:09 UTC)

Now `opcount.py`: add a `--table` mode with per-pair operation counts of every kernel type for the report (run later, in parallel, after your go-ahead).

**Claude** (2026-12-18 01:08:38 UTC)

Counts look right (HRR_FR P|S: 4 operations and 2 accumulated values per primitive; its finish is 27 including the per-tile coords). Now `main.py` examples for the new kernel types:

**Claude** (2026-12-18 01:09:04 UTC)

Now the READMEs for the OS/SHG split and frame rotation:

**Claude** (2026-12-18 01:09:36 UTC)

Next, `switch_gen.py`: the case structure with bit 3 = FR (different centers) / SHG (same center). The id-function rules wait for the benchmark data.

**Claude** (2026-12-18 01:10:02 UTC)

Case structure works: 504 labels. Syntax and import check, then a local commit of stages 2 and 3:

**Claude** (2026-12-18 01:11:07 UTC)

All code for stages 1–3 is written and committed locally (nothing pushed yet), and the bench scripts handle the new kernel types. So far I've only run small single-core sanity checks:
- **Small kernels:** 4 kernels generated by both old and new code are byte-identical.
- **Folded recurrences:** they build the same 544 expressions.
- **New kernel types:** every type (FR, SHG and the same-center OS kernels) matches the OS VRR kernel to about 1e-16 in double, through the untiled, tiled and small-batch paths.

**What's in the two local commits:**
- **9a7bba8, stage 1:**
  - Removed the PURE code, the round reports and results, and the legacy options.
  - Condensed the recurrences and generator boilerplate.
  - Generator, bench scripts and READMEs went from 7,520 to 4,405 lines.
- **8f6413d, stages 2 and 3:**
  - Same center: OS and SHG are now separate kernels. `VRR_*_SAMECENTER_SHG` is fused and new; `HRR_*_SAMECENTER_SHG` is tiled and works for any LB.
  - Different centers: new `frame.py` with `VRR_*_FR` (fused) and `HRR_*_FR` (tiled).
  - Kernel counts per primitive: P|S drops from 9 operations and 3 accumulated values to 4 and 2. G|G per primitive is 262 operations and 82 accumulated values, but its finish is about 6.8k, of which 5.6k is the back-rotation.
  - Correction to the plan: the grid suite has 116 pairs and 608 kernels, not about 740.

**Paused before the heavy work you asked me to hold.** Everything below uses many cores at once:
1. **Verification:**
   - generate the reference kernels from 438f261 and from the stage-1 commit and compare them byte for byte;
   - the stage 2 renaming comparisons;
   - `shg.py`, `pathsearch.py --check`, `frame.py --check`, `regress.py`, and `opcount.py --table`.
2. **Push:** push stage 1 once it is verified.
3. **Grid suite:** generate, build and check the 608 kernels, then the timed run on CPUs 2, 8, 14 and 20 for about 1.5–2 h.

Have you stopped your jobs, and may I start the verification and grid-suite runs on this machine now?

**Prompt** (2026-12-18 01:38:30 UTC)

Yes, I am finished. Please proceed with the tests.

**Claude** (2026-12-18 01:38:36 UTC)

Verification generation is running with 44 jobs. Alongside it I'm starting the three single-core exact checks: `shg.py`, `pathsearch.py --check` and `frame.py --check`.

**Claude** (2026-12-18 01:40:48 UTC)

1,316 kernels to generate across the old, stage-1 and HEAD generators. While that runs, I'll look at the session log format for the report's prompts section.

**Claude** (2026-12-18 01:41:02 UTC)

The extraction works. I'll refine it at the end to include your answers to the questions and the mid-turn pause message. Checking generation progress:

**Claude** (2026-12-18 01:45:55 UTC)

Waiting on the last 16 kernels: the large same-center ones, which build the slow unrolled candidates.

**Claude** (2026-12-18 01:57:59 UTC)

While `regress.py` runs, I'm pushing the verified stage-1 commit; this creates the `frame_rotation` branch on GitHub:

**Claude** (2026-12-18 01:58:06 UTC)

Branch `frame_rotation` is on GitHub at stage 1 (9a7bba8). Checking `regress.py`:

**Claude** (2026-12-18 01:59:13 UTC)

The original-generator TU (huge unrolled reference kernels such as VRR G|F) is compiling on one core. The rest of the machine is idle, so I'll start the grid-suite generation phase now:

**Claude** (2026-12-18 02:06:40 UTC)

Grid generation finished: 608 kernels in 6 min. The regress reference TU is still compiling on one core, so I'll start the grid build and accuracy check meanwhile:

**Claude** (2026-12-18 02:12:49 UTC)

`regress.py` passes: 2,764 comparisons, 0 failures. Worst errors per kernel kind:

**Claude** (2026-12-18 02:12:53 UTC)

FR kernels are about 2–4x the OS kernels' error on these random inputs (worst 2e-15 in double, 5e-7 in float), well within tolerance. Waiting for the grid build and check:

**Claude** (2026-12-18 02:16:21 UTC)

Only two original-generator kernels are still compiling (G|G and H|F). I'll run the operation-count table on the idle cores meanwhile:

**Claude** (2026-12-18 02:21:59 UTC)

Operation counts done (420 kernels). Checking that nothing else of mine is running before the timed run:

**Claude** (2026-12-18 02:22:22 UTC)

Idle. Starting the timed grid-suite run: 4 instances on CPUs 2, 8, 14 and 20, six batch sizes, nprim 1/2/10/30.

**Claude** (2026-12-18 02:23:57 UTC)

The timed run is going. It takes about 1.5–2 h; progress is logged every 10 pairs. Meanwhile I'll look at the operation counts (pinned away from the timing CPUs):

**Claude** (2026-12-18 02:26:46 UTC)

About 20 s per pair so far, so roughly an hour in total. Meanwhile I'm collecting the line counts after the changes for the report:

**Claude** (2026-12-18 02:40:09 UTC)

About 50 s per pair now, so roughly 70 minutes left. Meanwhile I'm writing the rule-fitting helper for the kernel-id function. It prints the best kernel per case and scores candidate rules.

**Claude** (2026-12-18 02:45:13 UTC)

While waiting, a peek at the partial timings of the finished different-center pairs, from instance 1 only:

**Claude** (2026-12-18 03:20:36 UTC)

Now I'll update the extraction to include tool_result answers, the plan approval and queued messages:

**Claude** (2026-12-18 03:26:15 UTC)

About 78% done (22,656 of 29,184 timing rows per instance), so roughly 35 more minutes.

**Claude** (2026-12-18 03:51:13 UTC)

About 89% done; roughly 20 minutes left.

**Claude** (2026-12-18 04:10:49 UTC)

Instance 1 is done; waiting for the other three to finish and the CSV phase:

**Claude** (2026-12-18 04:11:55 UTC)

The timed run finished in 109 min, with 4,864 rows per run and batch size. Summary at 192 points:

**Claude** (2026-12-18 04:27:36 UTC)

The csv phase needs `check.tsv`. I'll link the main run's file (no failures there; nprim 3–5 weren't checked separately) and rerun only the csv phase:

**Claude** (2026-12-18 04:29:40 UTC)

The rule set reaches 99.0–99.7% of the best measured kernel at every size. The weakest spot is same center at nprim 2 for 144 and 160 points (95.5% and 97.5%). Checking which pairs cause it:

**Claude** (2026-12-18 04:30:36 UTC)

I'll fix the typo ("primprimitives"), then look at the old dispatch and id tests to update them for the new kernel set:

**Claude** (2026-12-18 04:30:51 UTC)

I'll write updated copies of both tests for the new kernel set (git-ignored, in a new directory `switch_test_fr`, keeping the old ones):

**Claude** (2026-12-18 04:31:06 UTC)

Now the id test: the C++ function against the Python rules, at all six sizes:

**Claude** (2026-12-18 04:42:20 UTC)

While the dispatch test runs, I'm preparing the compile-cost measurement for the report: every grid-suite kernel compiled again with `/usr/bin/time`, run after the dispatch test.

**Claude** (2026-12-18 04:45:48 UTC)

The dispatch test is waiting on the original generator's huge VRR G|G kernel, the slowest compile. Meanwhile I'm writing the results section of the report.

**Claude** (2026-12-18 04:47:17 UTC)

No `/usr/bin/time` on this machine. I'll measure through `os.wait4` resource usage instead:

**Claude** (2026-12-18 04:57:37 UTC)

While the compile measurement runs: same-center OS HRR kernels at L = 12 (e.g. I|H, I|I) were about 12x slower than the best kernel. Checking their operation counts to explain it in the report:

**Claude** (2026-12-18 05:01:43 UTC)

I'm adding a `.gitignore` rule so PNG tables under `bench/results` stay out of git, then writing the report's narrative sections:

