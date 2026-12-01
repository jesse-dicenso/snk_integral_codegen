# Benchmarks and handoff notes — EXPERIMENTAL

> **Temporary and experimental.** This folder and the generator changes on the
> `experimental/codegen-optimizations` branch are a work in progress. Both rounds have been timed on
> an AMD Threadripper 9960X (Zen 5); round 1 also on an Apple M4 Pro. They may be rewritten, squashed
> or dropped before anything is merged into `main`. Do not use the generated kernels in production
> before validating them in the host code.

## What changed in the generator

All in `codegen.py` and `recurrences.py`. `generate_vrr` / `generate_hrr` keep their positional
signatures and the generated kernels keep their interface. The original generator is commit
`f15df00` (`common.ORIGINAL_COMMIT`, identical to `main`), round 1 is commit `6443db9`.

### Round 1 (commit `6443db9`, "ng1")

1. **Recurrence DAG, smaller shell first** (`method='dag'`): every distinct `[ijklmn]^N` gets one
   temporary; `sympy.cse` runs on top (`codegen.dag_cse()`). Used for different-center kernels.
2. **One templated per-primitive body** (`template <typename T, bool ACCUMULATE> <kernel>_prim`).
   The base buffer pointer must NOT be `__restrict` (GCC then treats all derived output pointers as
   aliasing each other and spills heavily).
3. Fixes: `VRR_S_X` different-center kernels compile (the original emits `PBx = PAx + ABx` without
   declaring `PAx`); `T(0.5)` instead of `0.5`; `store_order` option.

### Round 2 (this round)

1. **Axis choice per recurrence step** (`recurrences.choose_axis`): within the shell being built,
   decrement the axis that makes the most `1/2p` terms vanish (index 1, partner index 0). 25-45%
   fewer operations for one-center pyramids at high L (e.g. HRR G|G base integrals 2304 -> 1555
   operations per primitive and grid point; VRR K|S 2280 -> 1290).
2. **Head-Gordon-Pople per primitive** (`method='hgp'`, `recurrences.build_HGP_dag`): for
   different-center VRR kernels, run the recurrence on center A only, up to `[e|0]`, then transfer
   to shell B with the HRR (one FMA per intermediate) inside the grid loop. VRR F|F 2498 -> 1302,
   G|F 4209 -> 1956, G|G 9476 -> 3437 operations. The transfer always goes from A to B: from B to A
   is cheaper when LA < LB, but was measured 4-35x less accurate (see Accuracy below).
3. **Cost-model selection** (`method='auto'`, `hrr_method='auto'`): the generator now builds every
   applicable candidate and keeps the cheapest by operation count (`codegen.count_ops`, moved from
   `opcount.py`): `cse`/`dag` for same-center (the unrolled form stays the cheapest there), `dag`/`hgp`
   for different-center kernels, `cse`/`dag` (new `recurrences.build_HRR_dag`) for the final HRR step.
4. **Grid tiling** (`tile_bytes`, default 16384): all primitives of a tile of TB grid points are
   accumulated in a contiguous scratch tile on the stack (at most `SNK_TILE_BYTES`, i.e. L1-resident,
   with compile-time strides), which is then written out once (VRR) or turned into the final integrals
   by the HRR step (HRR kernels; `base_integrals` is then unused). Every tile is full (the last one
   overlaps the previous one and recomputes a few points bit-identically), so all loop bodies have a
   compile-time trip count: GCC then emits one copy of each body instead of three (vector, vector
   epilogue, scalar), e.g. 10k instead of 36k instructions for VRR G|F. Grid batches smaller than TB
   go through a padded copy of each primitive's inputs. VRR kernels use the untiled loop when called
   with fewer than `SNK_TILE_MIN_NPRIM` (default 3) primitives (the copy-out is not amortized) or
   when their output buffer is no larger than `SNK_TILE_MIN_BYTES` (default `SNK_TILE_BYTES`, i.e.
   it fits in L1 anyway: tiling same-center kernels with <= 30 integrals in double / <= 60 in float
   was neutral on average and up to 1.4x slower for some, while larger ones gained 1.4-2.2x at
   nprim = 10). `SNK_TILE_BYTES` / `SNK_TILE_MAX` / `SNK_TILE_MIN_NPRIM` / `SNK_TILE_MIN_BYTES` can
   be overridden at compile time.
5. **Register-pressure-aware statement order** (`store_order='greedy'`): a greedy list schedule of
   the grid loop (`codegen.greedy_order`), about half the peak number of live values of `'end'`
   (e.g. VRR G|F: 179 -> 90). The default `store_order='auto'` uses it only where the original
   order would keep more than `greedy_min_live` (default 32, the vector register count of AVX-512,
   NEON and SVE) grid values live at once (`codegen.peak_live`), for every kind of body and in both
   the tiled and untiled paths. Below the threshold the greedy order only serializes dependency
   chains and was neutral to up to 1.5x slower (e.g. VRR P|P, S|D, G|S same-center); above it, it
   avoids spills and was up to 1.5x faster (e.g. VRR F|P, D|D, G|F, HRR G|G). An intermediate
   rule (greedy for DAG / HGP bodies and in the tiled path, original order for unrolled same-center
   bodies in the untiled path) gave the same geometric means for GCC (within 2%) and 0-3% lower
   ones for clang (`results/zen5/previous_rule/`), and needed a second copy of the body in
   same-center VRR kernels.
6. Only the per-primitive scalars / pointers a kernel uses are declared, and DAG temporaries that
   CSE made redundant are dropped (`dag_cse`), so the generated code compiles warning-free with
   `-Wall` (the original warns for S|S and some same-center kernels). Without the dead temporaries
   the one-center DAG also becomes the cheaper candidate for the L = 8 one-center pyramids
   (VRR K|S / S|K same-center, the HRR same-center kernels with LA + LB = 8: 699 vs 805 operations).

## Results: AMD Threadripper 9960X (Zen 5), all kernels with LA + LB <= 8

146 kernels (VRR / HRR, same / different center, both shell orders), float and double, nprim = 1, 2,
10. Each timing covers 128,000 grid points (1000 calls of 128-point sub-batches with distinct
inputs), pinned to one hardware thread, boost off (4.2 GHz); 3 repeats, each a separate run with a
different code / data layout (see methodology below). Speedup over the original generator = ratio of
the mean times; geometric mean over the kernels of each group, "round 1 -> **round 2**" (round 2 =
the generator defaults now). Per-kernel mean ± standard deviation of every variant and speedups ± sd:
`results/zen5/summary_{gcc,clang}.md`, and all kernels in `ROUND2_REPORT.md`.

GCC 15.2.1, `-std=c++11 -O3 -march=native -ffast-math -fopenmp-simd` (the paper's flags):

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.49 → **2.39** | 1.50 → **2.31** | 1.42 → **2.29** | 1.67 → **2.44** | 1.60 → **2.38** | 1.49 → **2.37** |
| VRR same-center | 1.01 → **1.06** | 1.00 → **1.01** | 0.99 → **1.66** | 1.06 → **1.10** | 1.00 → **1.04** | 0.97 → **1.25** |
| HRR | 1.05 → **1.58** | 1.04 → **1.62** | 1.01 → **1.98** | 1.15 → **1.67** | 1.12 → **1.67** | 1.03 → **1.74** |
| HRR same-center | 1.01 → **1.08** | 0.99 → **1.11** | 0.97 → **1.29** | 1.02 → **1.10** | 1.01 → **1.14** | 0.96 → **1.16** |
| all | 1.15 → **1.48** | 1.14 → **1.45** | 1.11 → **1.81** | 1.23 → **1.52** | 1.18 → **1.50** | 1.12 → **1.60** |

clang 22.1.8, same flags:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.55 → **2.29** | 1.49 → **2.15** | 1.36 → **2.21** | 1.59 → **2.25** | 1.53 → **2.17** | 1.46 → **2.31** |
| VRR same-center | 1.01 → **1.10** | 1.01 → **1.10** | 1.00 → **1.63** | 1.02 → **1.10** | 1.00 → **1.09** | 1.01 → **1.33** |
| HRR | 1.18 → **1.76** | 1.23 → **1.94** | 1.18 → **2.18** | 1.26 → **1.82** | 1.28 → **1.96** | 1.25 → **2.10** |
| HRR same-center | 1.01 → **1.19** | 1.02 → **1.24** | 1.03 → **1.38** | 1.00 → **1.23** | 0.99 → **1.29** | 0.95 → **1.32** |
| all | 1.18 → **1.53** | 1.18 → **1.54** | 1.14 → **1.83** | 1.21 → **1.54** | 1.19 → **1.56** | 1.16 → **1.72** |

Only the 82 kernels with LA >= LB (the ones the host code uses), GCC: all 1.52 / 1.50 / 1.85
(double, nprim = 1 / 2 / 10) and 1.58 / 1.55 / 1.65 (float), different-center VRR 2.53-2.76;
clang: all 1.58 / 1.60 / 1.88 and 1.60 / 1.62 / 1.76.

The gains grow with L (GCC, round 2 vs original, geometric mean per LA + LB):

| kernels | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.08 | 1.03 | 1.10 | 1.29 | 1.84 | 2.15 | 2.53 | 3.48 | 4.57 |
| VRR | float n=1 | 1.06 | 1.06 | 1.10 | 1.26 | 1.79 | 2.19 | 2.66 | 3.68 | 4.64 |
| VRR | float n=2 | 1.05 | 1.07 | 1.09 | 1.25 | 1.74 | 2.14 | 2.61 | 3.67 | 4.33 |
| HRR | double n=10 |  |  | 1.16 | 1.14 | 1.49 | 2.16 | 2.30 | 2.11 | 2.32 |
| HRR | float n=10 |  |  | 1.08 | 0.98 | 1.29 | 1.66 | 1.88 | 1.98 | 2.18 |
| VRR same-center | float n=1 | 1.06 | 1.05 | 1.07 | 1.10 | 1.02 | 1.08 | 1.10 | 1.16 | 1.13 |
| VRR same-center | double n=10 | 1.13 | 1.00 | 1.03 | 1.07 | 1.12 | 1.58 | 1.97 | 2.34 | 2.26 |

Examples (GCC, ms for 128,000 points, mean ± sd; original / round 1 / round 2, speedup ± sd):

| kernel | precision | nprim | original | round 1 | round 2 | speedup |
| --- | --- | --- | --- | --- | --- | --- |
| VRR G\|G | float | 1 | 24.13 ± 0.01 | 13.03 ± 0.48 | 3.92 ± 0.06 | 6.16 ± 0.10 |
| VRR G\|F | double | 1 | 23.59 ± 0.07 | 11.40 ± 0.67 | 4.39 ± 0.02 | 5.37 ± 0.03 |
| VRR F\|D | float | 2 | 3.33 ± 0.14 | 1.82 ± 0.03 | 1.11 ± 0.02 | 3.00 ± 0.13 |
| HRR F\|F | double | 10 | 36.35 ± 0.65 | 39.24 ± 0.59 | 17.21 ± 0.54 | 2.11 ± 0.08 |
| HRR H\|F | double | 10 | 99.89 ± 1.46 | 101.31 ± 3.81 | 39.86 ± 2.94 | 2.51 ± 0.19 |
| HRR G\|G | float | 10 | 45.13 ± 1.45 | 43.53 ± 1.31 | 18.36 ± 0.46 | 2.46 ± 0.10 |
| VRR G\|G same-center | double | 10 | 95.69 ± 1.19 | 97.85 ± 2.48 | 31.20 ± 0.30 | 3.07 ± 0.05 |

**Precision of the timings.** The median relative standard deviation over the 3 repeats is 2.4%
(GCC) and 3.6% (clang). Of the 5256 timings per compiler, 8-11% vary by more than 10% and 1.1-1.3%
by more than 20%; these are almost always two agreeing repeats and one 2-3x slower one (e.g. round
2 VRR G|F double nprim = 10: 35.8, 34.9, 93.5 ms), i.e. an unlucky code/data layout in that run (see
methodology), not clock noise, since each timing lasts 1 ms to 0.6 s. Group averages hardly depend
on this: the geometric means from the median of the 3 repeats instead of the mean
(`summarize.py --median`, `summary_*_median.md`) differ by at most 0.06 (GCC VRR double nprim = 10,
from two such outliers) and 0.03 (clang).

Where the round 2 gains come from (geometric mean over all kernels, the six configurations above;
variants in `sweep.py`): new recurrences only (`ng_alg`) 1.24-1.42x (GCC) / 1.28-1.38x (clang),
+ statement order (`ng_untiled`) 1.34-1.47x / 1.42-1.48x, + tiling (`ng`, default) 1.45-1.81x /
1.53-1.83x (tiling matters most for nprim = 10 and for HRR kernels). The greedy order for every body
(`ng_greedy`, no threshold) gives 1.43-1.83x / 1.49-1.83x: the threshold gains 2-3% at nprim <= 2
(4-8% for same-center VRR kernels) and is neutral at nprim = 10.

Large kernels reach 40-50% of the arithmetic peak of 2 FMAs per cycle (operations counted as in
`opcount.py`, an FMA as two): e.g. GCC, VRR G|G float nprim = 10 130 Gop/s (48%), HRR G|G float
nprim = 10 122 Gop/s (45%), VRR F|F double nprim = 1 58 Gop/s (43%). Same-center kernels at small
nprim are limited by writing their outputs (VRR G|G same-center double nprim = 1: 9%, the same time
as the original).

**Comparison with single-batch timings.** An earlier run timed one 128-point batch, many times over,
with the fastest of 15 rounds per layout and the median over 5 layouts
(`results/zen5/singlebatch/`). It gave the same picture to within a few percent for nprim = 1 and 2.
For nprim = 10 the 128,000-point speedups are somewhat lower (GCC VRR float 2.37 vs 2.55, VRR
same-center double 1.66 vs 1.78), as expected: the inputs of 128,000 points no longer fit in the
caches and stream from memory, which adds the same time to every variant. (The single-batch run
used an earlier round 2: the greedy order for all bodies, tiles for every VRR call with nprim >= 3.)

Operations per primitive and grid point (`opcount.py`; HRR kernels: base integrals + final HRR step):

| kernel | original | round 1 | round 2 |
| --- | --- | --- | --- |
| VRR D\|D | 706 | 476 | 379 |
| VRR F\|F | 3995 | 2498 | 1302 |
| VRR G\|F | 8507 | 4209 | 1956 |
| VRR F\|H | 13142 | 6441 | 3972 |
| VRR G\|G | 15773 | 9476 | 3437 |
| HRR F\|F | 1001 + 702 | 902 + 702 | 664 + 638 |
| HRR G\|F | 1666 + 1030 | 1498 + 1030 | 1039 + 928 |
| HRR G\|G | 2615 + 2230 | 2304 + 2230 | 1555 + 1894 |
| VRR F\|F, G\|G same-center | 274, 805 | unchanged | unchanged |

Remaining weak spots: kernels significantly slower than the original (speedup + 2 sd < 0.95): with
GCC VRR F|F, D|H, F|H same-center double nprim = 2 (0.90, 0.82, 0.86) and HRR F|G same-center float
nprim = 1 (0.86); with clang VRR I|S same-center float nprim = 1 (0.76 ± 0.07), VRR F|H same-center
double nprim = 1, 2 (0.89, 0.90) and HRR P|P same-center double nprim = 10 (0.85 ± 0.05). Only three
of them have LA >= LB (F|F, I|S, HRR P|P), at 0.2-5 us per call. All are same-center kernels with
an unrolled + CSE body, where the statement order changes the speed by +-10-20% depending on the
kernel, the compiler and nprim in a way no simple rule captured (the intermediate rule had its own
weak spots, VRR P|P and S|D with clang). The smallest kernels hardly change (LA + LB <= 2: about 1.05x
on average).

**Accuracy** (max |error| / max |reference| over all integrals and grid points of one 128-point batch,
worst over all 146 kernels and nprim = 1, 2, 10; GCC):

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| original | 4.4e-16 (HRR_G_F) | 1.6e-14 (HRR_F_H) | 4.3e-07 (HRR_F_G) | 8.4e-06 (HRR_F_G) |
| round 1 | 4.6e-16 (HRR_D_F) | 1.8e-14 (HRR_F_G) | 3.4e-07 (HRR_D_F) | 7.4e-06 (HRR_F_H) |
| round 2 | 5.9e-16 (HRR_F_G) | 2.2e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 6.7e-06 (HRR_F_H) |

No kernel is more than 10x less accurate than the original in any configuration (clang: same
picture). The worst cases are the HRR kernels with LA < LB, in all versions (the host code only
uses LA >= LB). An earlier round 2
variant that ran the per-primitive HGP transfer from B to A for LA < LB was 4-35x less accurate for
those VRR kernels (worst F|H: double 2.2e-14 vs 6.4e-16, float 5.5e-6 vs 4.9e-7) and was changed to
always transfer A -> B. Round 2 passes `regress.py` (630 checks per compiler, GCC and clang, no
compiler warnings); round 1 passed the round 1 suite (224 checks) with both compilers.

**Compile time**: GCC needs 11 minutes for the original VRR G|G kernel and 2.3 minutes for round 1;
all 146 round 2 kernels compile in under a minute in parallel (fewer operations, compile-time trip
counts).

Round 1 on the M4 (for reference; single layout, older harness, 9 primitives): VRR 1.6-3.0x, HRR
1.3-1.7x, same-center 1.0x.

## Benchmark methodology (`sweep.py`)

* Every kernel with LA + LB <= 8: VRR and HRR, same and different center, both orders of the shells
  (146 kernels), float and double, nprim = 1, 2, 10, gb_size = 128 (the paper's sub-batch size).
* Each variant's kernel is compiled as its own translation unit, as in production (otherwise small
  kernels get inlined into the timing loop with a constant nprim), with the paper's flags
  (`-std=c++11 -O3 -march=native -ffast-math`, plus `-fopenmp-simd`), GCC 15.2.1 and clang 22.1.8.
* **Timing.** All variants of a kernel are linked into one binary. Each variant is timed on 128,000
  grid points as 1000 kernel calls of 128-point sub-batches, each sub-batch with its own grid inputs
  (Boys values, P - G; the per-primitive scalars are shared), reusing the output buffer (as the host
  code consumes each sub-batch's integrals right away); one untimed warm-up pass precedes the timed
  pass. Builds never overlap with timing; every binary runs pinned (`taskset`) to one hardware thread
  (CPU 5, SMT sibling idle). Boost was disabled (fixed 4.2 GHz, as in the paper).
* **Repeats and layouts.** The timing is repeated 3 times, each in a separate run of a separately
  linked binary, and reported as mean ± sample standard deviation. The speed of these very long
  straight-line loop bodies depends on where code and data end up: two byte-identical executables
  differed by 2.5x (VRR K|S same-center, float, nprim = 10: 6.0 vs 14.8 us per call; the slow one was
  tied to the file's physical pages), and moving a function by 16 bytes changes its speed by up to
  10-20%. So every repeat also uses a different layout: relinked with different padding in front of
  each variant's object (code alignment, new physical pages), different heap buffer offsets and a
  different stack offset, and the variant order rotates. The standard deviations therefore include
  layout effects, not just clock / OS noise. (Note that the first single-layout comparison of round 1
  on this machine showed several same-center kernels 10-60% slower than the original although their
  arithmetic is identical: those were layout effects.)
* The inputs of 128,000 points do not fit in the caches for the larger kernels with nprim = 10 (up to
  ~120 MB of Boys / PG values in double), so they stream from memory here, while in the host code
  the Boys values of a sub-batch are computed right before the kernel call. This adds the same
  input-read time to every variant.
* **Accuracy**, separately from the timing, on one 128-point batch: every variant is checked against
  a long double instantiation of the round 1 kernel
  (compiled without fast-math), with NaN-prefilled outputs, on random inputs (as in `regress.py`) and
  on physically consistent inputs (exponents 0.1-20, |AB| = 2.5 bohr, grid points around the pair,
  Boys functions computed in long double, validated against mpmath to 4e-19).
  Error = max |out - ref| / max |ref| over all integrals and grid points.

## Hardware-specific parameters: feasibility

**Experiment** (`results/zen5/hw_*.tsv`): 19 kernels (VRR / HRR, L up to 8) built for two targets on
the same CPU, AVX-512 (`-march=native`, 32 x 512-bit registers) and AVX2 (`-march=x86-64-v3`,
16 x 256-bit registers, as a stand-in for a different CPU class), each with the round 2 generator
untiled and tiled with 8 / 16 / 32 KB budgets (and the greedy order), 5 layouts. (These variants
predate two later changes: HGP built on A for LA < LB, and the untiled VRR path for nprim < 3.)

| fixed choice (geomean time / per-kernel best) | AVX-512 double | AVX-512 float | AVX2 double | AVX2 float |
| --- | --- | --- | --- | --- |
| untiled | 1.52 | 1.20 | 1.79 | 1.10 |
| tiles 8 KB | 1.11 | 1.10 | 1.17 | 1.17 |
| tiles 16 KB | 1.11 | 1.12 | 1.13 | 1.16 |
| tiles 32 KB | 1.08 | 1.14 | **1.06** | 1.09 |
| tiles 16 KB + greedy order | **1.07** | **1.05** | 1.08 | **1.08** |

* The best configuration does depend on the target: with AVX2 a 32 KB tile wins most large double
  VRR kernels and untiled code wins most float VRR kernels and the same-center HRR kernel; with
  AVX-512 the 16 KB greedy variant wins 66 of the 114 kernel x precision x nprim cases.
* But one robust default comes within 5-8% (geometric mean) of the per-kernel best on both
  targets. The large gains (2-4x) come from hardware-agnostic changes (fewer operations, fewer live
  values, L1-resident accumulation); per-target tuning adds single-digit percent on average, though
  up to ~1.5x for individual kernels.

**What could be an input, and how**

| parameter | what it would drive | mechanism | effort |
| --- | --- | --- | --- |
| L1d size | tile budget (`SNK_TILE_BYTES`), tile cap, nprim and footprint thresholds | compile-time macros (done) | none |
| SIMD width | tile granularity (now 64 B, fine for <= 512-bit), `simdlen`, `aligned` clauses (needs an alignment guarantee from the caller) | macros / generator option | small |
| vector registers | statement order threshold (`greedy_min_live`, done); choice between candidates with fewer operations vs fewer live values, loop fission for very large bodies | generator option (done) / `target` profile | none / medium |
| cache line / L1 sets | padding of the output strides (needs a leading-dimension argument, interface change) | interface + generator | medium |
| everything | per-kernel choice of method / tiling / order by measurement | `sweep.py` -> per-kernel config read by the generator (data-driven, like the paper's VRR/HRR choice) | medium |

Recommendation: keep the generator's defaults hardware-agnostic (as now), keep sizes that only
change constants as compile-time macros with safe defaults (a 16 KB scratch tile fits any modern
L1d), and, if per-machine tuning is wanted, make it empirical (autotune with `sweep.py` on the
target and feed the winners back as per-kernel options) rather than model-based: the effects of
spilling, code alignment and cache conflicts seen here are hard to predict from a few parameters,
and a model would have to be validated per CPU anyway. Any such tuning must randomize layouts (as
`sweep.py` does), otherwise it tunes to noise of the same size as the differences it is looking for.
For a binary that must run well on several CPU types, the per-target kernel sets could be built as
separate objects and selected at run time (CPUID dispatch, or GCC/clang `target_clones`).

## How to run

Needs Python with SymPy (1.13 / 1.14 tested), a C++11 compiler with OpenMP SIMD pragmas, and git
(the original and round 1 generators are read from the repo history). Run from the repo root:

```bash
# Correctness: 70 cases x 9 generator settings vs the original generator
python bench/regress.py --cxx g++

# Operation counts per primitive and grid point (HRR kernels: base integrals + final HRR step)
python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0 --methods dag,hgp,auto

# Full sweep (generation, build, pinned timing; work dir is reused, phases are cached)
python bench/sweep.py --variants orig,ng1,ng --cxx g++,clang++ --cpu 5 --out /path/to/work
python bench/summarize.py /path/to/work/results_g++-*.tsv --baseline orig [--best] [--detail]

# Subset, other flags (e.g. an AVX2 target), other variants (see VARIANTS in sweep.py)
python bench/sweep.py --kernels VRR:G:F:0,HRR:G:F:0 --variants ng,ng_tile8k,ng_tile32k --ref-variant ng1 \
    --flags "-std=c++11 -O3 -march=x86-64-v3 -ffast-math -fopenmp-simd" --out /path/to/work
```

`sweep.py` options: `--lmax`, `--kinds VRR,HRR`, `--centers 0,1`, `--kernels`, `--variants` (first
is the baseline), `--cxx` (comma list), `--flags`, `--cpu`, `--nprim`, `--gb` (points per call),
`--points` (points per timing), `--repeats`, `--jobs`, `--phases gen,build,run`. `SNK_AB_LEN` (environment) sets
|AB| of the physical accuracy inputs. `bench.py` (round 1 harness, includes the kernels in one TU,
with the `_pad` stride-padding variants) is kept, with a new `--cpu` option.

## Files

| File | Purpose |
| --- | --- |
| `common.py` | Exports a generator from git, generates kernels in subprocesses, shared C++ input setup |
| `sweep.py` | Full sweep: generation, separate-TU builds, layout-randomized pinned timing, accuracy |
| `summarize.py` | Speedup / accuracy tables from `sweep.py` results |
| `regress.py` | Correctness check against the original generator |
| `opcount.py` | Operation counts per method |
| `bench.py` | Round 1 timing harness (single layout) |
| `results/zen5/` | Raw results (TSV) and summaries of the Threadripper 9960X runs (`previous_rule/`: the same sweep with the intermediate statement-order rule; `singlebatch/`: the earlier single-batch timing; `hw_*`: the AVX-512 / AVX2 experiment) |
| `ROUND2_REPORT.md` | Round 2 report: all changes, all results for all kernels, prompts and console output of the session |
