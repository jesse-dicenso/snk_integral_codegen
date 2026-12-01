# Round 2 of agentic optimizations: report

> **Experimental.** Everything described here lives on the `experimental/codegen-optimizations`
> branch and may be rewritten, squashed or dropped before anything is merged into `main`. Validate
> the generated kernels in the host code before using them in production.

* **What:** the second round of optimizations of the SNK integral code generator made by an AI
  coding agent (Claude Code, model Claude Opus 5.5), at the request of and directed by the
  repository owner. Round 1 is commit `6443db9`; the original generator is `f15df00` (`main`).
* **Date:** 2026-11-30 to 2026-12-01.
* **Machine:** AMD Ryzen Threadripper 9960X (Zen 5), boost off (4.2 GHz); GCC 15.2.1 and clang 22.1.8.
* **Scope:** all VRR / HRR kernels with LA + LB <= 8 (same and different center, both shell
  orders), float and double, nprim = 1, 2, 10: 146 kernels, of which the two S|S kernels (no
  recurrence, only a sum of Boys values over primitives) are left out of the results (section 4), so
  144 are reported.
* **Constraints given:** optimizations must be hardware-agnostic; the original repository
  (`snk_integral_codegen`) was not modified; the feasibility of hardware-specific generator inputs was
  to be assessed separately.

Contents: [1. Summary](#1-summary) · [2. Are the kernels optimal?](#2-are-the-kernels-optimal) ·
[3. Changes made in round 2](#3-changes-made-in-round-2) ·
[4. Benchmark methodology](#4-benchmark-methodology-benchsweeppy) · [5. Results](#5-results) ·
[6. Hardware-specific parameters](#6-hardware-specific-parameters-feasibility) ·
[7. Results for every kernel](#7-results-for-every-kernel) ·
[Appendix A. Prompts and console output](#appendix-a-prompts-and-console-output)

## 1. Summary

* **Speed** (round 2 vs the original generator, geometric mean over the kernels of each group,
  mean of 5 timings of 128,000 grid points each, GCC with the paper's flags):
  different-center VRR **2.33-2.51x**, different-center HRR **1.57-1.93x**, same-center VRR
  1.01-1.64x, same-center HRR 1.07-1.26x; all 144 kernels **1.45-1.79x** (round 1: 1.10-1.23x).
  clang: all kernels 1.51-1.83x. Restricted to the 80 kernels with LA >= LB that the host code uses:
  1.51-1.85x (GCC), 1.58-1.88x (clang). The gains grow with L: different-center VRR at
  LA + LB = 8 is 4.0-4.6x faster (GCC), individual kernels up to 9.0x (VRR I|D float nprim = 10) with GCC and
  6.4x (VRR I|D double nprim = 1) with clang. Section 5 has all group tables, section 7 every kernel.
* **Where the gains come from** (all hardware-agnostic): 2.6-4.6x fewer floating point operations
  for the large different-center kernels (per-step axis choice, Head-Gordon-Pople per primitive,
  cost-model selection between candidate formulations), L1-resident accumulation over primitives
  (grid tiling with compile-time trip counts), and a register-pressure-aware statement order where
  the body is large enough to spill.
* **Correctness:** `regress.py` passes all 630 checks with GCC and clang (35 kernels incl. multishells
  x float / double x 9 generator settings, against the original generator); every kernel was
  checked against a long double reference on random and physically consistent inputs; no kernel is
  more than 10x less accurate than the original in any configuration, and the worst errors are at
  the original's level (GCC: 2.2e-14 double, 6.7e-06 float, in HRR kernels with LA < LB, which
  the host code does not use). All 146 generated kernels compile warning-free with `-Wall -Werror`
  (GCC and clang). Round 1 was re-checked and is correct.
* **Hardware-specific inputs** are feasible, and the cheap ones are done (compile-time tile-size
  macros, the `greedy_min_live` register threshold), but one hardware-agnostic default came within
  5-8% (geometric mean) of the best per-kernel configuration on both AVX-512 and AVX2. Per-machine
  tuning, if wanted, should be empirical (section 6).
* **Weak spots:** 6 (GCC) and 3 (clang) of the 864 kernel x precision x nprim cases are
  significantly slower than the original (speedup + 2 sd < 0.95; section 5.6); 2 (GCC) and
  3 (clang) of them have LA >= LB.
* **Timing precision:** the 128,000-point timings are long enough; their spread (median 3.0% GCC,
  4.4% clang over 5 repeats) comes from code and data placement between runs, which longer
  timings or more grid points do not remove (tested in 5.10).

## 2. Are the kernels optimal?

Not in a provable sense, and not for every single kernel, but I believe round 2 has reached the
point of diminishing returns for hardware-agnostic changes within this generator's design and the
kernels' interface:

* **Arithmetic.** The operation counts of the large different-center kernels are down 2.6-4.6x from
  the original (VRR G|G 15773 -> 3437 per primitive and grid point), and the generator already
  chooses per kernel between several recurrence formulations by operation count. The large kernels
  now execute **37-51% of the machine's arithmetic peak** (2 FMAs per cycle; operations counted as
  in `opcount.py`, an FMA as two), see the table below. The rest of the time goes to loads and
  stores that the computation needs anyway: the inputs, hundreds of outputs per grid point, and
  some spilling. A further large step would need fewer operations, i.e. a different integral
  algorithm, which is outside the scope of an Obara-Saika / Head-Gordon-Pople generator.
* **Memory traffic.** Accumulation over primitives now happens in an L1-resident tile. Same-center
  kernels at small nprim do little arithmetic per output and are limited by writing their outputs
  (e.g. VRR G|G same-center double, nprim = 1: 9% of peak, the same time as the original); that is
  fixed by the interface (one output array per primitive pair, written once per call).
* **Instruction order** is the last knob, and the one where the measurements stopped improving: the
  last change of this round (section 3.3, item 8) changed the averages by -2% to +1% (GCC) and
  0% to +3% (clang); alternatives differ by a few percent on average, and individual same-center
  kernels move by +-10-20% with the compiler and nprim in a way no simple rule captured. This, the
  loop structure of a few small same-center kernels with GCC, and tiling in one case account for
  the remaining significant slowdowns (5.6).

What could still give more needs either hardware-specific tuning or an interface change:

1. **Per-kernel, per-machine tuning by measurement** (method, statement order, tile size): 5-8% on
   average and up to ~1.5x for individual kernels in the AVX-512 / AVX2 experiment (section 6).
2. **Interface changes:** e.g. padded output strides (cache-set conflicts), letting the kernel
   consume or contract its integrals instead of storing all of them (the store-bound same-center
   kernels), or computing the Boys values inside the kernel (the input stream at nprim = 10).

Achieved throughput (round 2, 128,000 grid points, median of the 5 repeats; peak = 2 FMAs x 2 operations x SIMD lanes x
4.2 GHz = 134 G operations/s in double, 269 in float):

| kernel | precision | nprim | operations per grid point | GCC: G op/s (% of peak) | clang: G op/s (% of peak) |
| --- | --- | --- | --- | --- | --- |
| VRR_G_G | double | 1 | 3437 x 1 | 50 (37%) | 63 (47%) |
| VRR_G_G | float | 1 | 3437 x 1 | 112 (42%) | 123 (46%) |
| VRR_G_G | float | 10 | 3437 x 10 | 132 (49%) | 109 (41%) |
| VRR_H_F | float | 10 | 2792 x 10 | 138 (51%) | 118 (44%) |
| VRR_F_F | double | 1 | 1302 x 1 | 57 (42%) | 61 (46%) |
| HRR_G_G | double | 10 | 1555 x 10 + 1894 | 53 (40%) | 54 (40%) |
| HRR_G_G | float | 10 | 1555 x 10 + 1894 | 120 (45%) | 115 (43%) |
| HRR_H_F | double | 10 | 1537 x 10 + 1272 | 52 (39%) | 56 (41%) |
| VRR_G_G_SAMECENTER | double | 1 | 805 x 1 | 12 (9%) | 11 (8%) |
| VRR_G_G_SAMECENTER | double | 10 | 805 x 10 | 33 (24%) | 28 (21%) |
| VRR_K_S_SAMECENTER | float | 1 | 699 x 1 | 195 (73%) | 231 (86%) |

## 3. Changes made in round 2

All generator changes are in `codegen.py` and `recurrences.py`. `generate_vrr` / `generate_hrr` keep
their positional signatures and only gained keyword options; the generated kernels keep their
interface (same arguments, same output layout). With the defaults, a tiled HRR kernel no longer
writes its `base_integrals` argument (the base integrals live in an on-stack tile), and a kernel
call uses at most `SNK_TILE_BYTES` (16 KB by default) of extra stack.

### 3.1 Fewer operations

1. **Axis choice per recurrence step** (`recurrences.choose_axis`). When a recurrence step reduces
   one Cartesian component of the shell being built, round 1 always took the first non-zero axis.
   Round 2 picks the axis that makes the most `1/2p` terms vanish (index 1 in the shell being built,
   index 0 in the partner shell), ties broken by the smallest index. 25-45% fewer operations for the
   one-center pyramids at high L, e.g. HRR G|G base integrals 2304 -> 1555 operations per primitive
   and grid point, VRR K|S 2280 -> 1290.
2. **Head-Gordon-Pople per primitive** (`method='hgp'`, `recurrences.build_HGP_dag`), for
   different-center VRR kernels: the Obara-Saika recurrence runs on center A only, up to
   `[e|0]` with `e <= LA + LB`, and angular momentum is then moved to shell B with the horizontal
   recurrence `[a|b+1] = [a+1|b] + AB [a|b]` (one FMA per intermediate) inside the grid loop.
   VRR F|F 2498 -> 1302, G|F 4209 -> 1956, G|G 9476 -> 3437 operations. The transfer always goes
   from A to B. Building on B (cheaper when LA < LB) was tried and measured 4-35x less accurate
   for those kernels (worst F|H: double 2.2e-14 vs 6.4e-16, float 5.5e-6 vs 4.9e-7), so it was
   dropped.
3. **DAG for the final HRR step** (`recurrences.build_HRR_dag`, `hrr_method`): one temporary per HRR
   intermediate, keyed per (LA, LB) so multishell base buffers with different contraction ratios
   stay separate, plus CSE.
4. **Cost-model selection** (`method='auto'`, `hrr_method='auto'`): the generator builds every
   applicable candidate and keeps the one with the fewest floating point operations per grid point
   (`codegen.count_ops`, moved here from `bench/opcount.py`): `cse` / `dag` for same-center kernels
   (the unrolled form stays the cheapest there except for the L = 8 one-center pyramids),
   `dag` / `hgp` for different-center kernels, `cse` / `dag` for the final HRR step.
5. **Dead temporaries** (`codegen.dag_cse`): DAG temporaries that CSE made redundant are dropped,
   and only the per-primitive scalars / pointers / Boys orders a kernel uses are declared. The
   generated code compiles warning-free with `-Wall` (the original warns for S|S and some
   same-center kernels), and the one-center DAG becomes the cheaper candidate for the L = 8
   one-center pyramids (VRR K|S / S|K same-center, the HRR same-center kernels with LA + LB = 8:
   699 vs 805 operations).

### 3.2 Memory traffic: grid tiling

6. **Grid tiling** (`tile_bytes`, default 16384). The grid batch is processed in tiles of TB
   points (TB a power-of-two multiple of 64 bytes, at most `SNK_TILE_MAX` = 64 points), and all
   primitives of a tile are accumulated in a contiguous scratch tile on the stack (at most
   `SNK_TILE_BYTES`, so it stays in L1, with compile-time strides). The tile is then written out
   once (VRR) or turned into the final integrals by the HRR step (HRR kernels). Without tiles,
   every primitive re-reads and re-writes the whole integral buffer (up to ~230 KB for G|G
   double), from L2, with power-of-two strides that conflict in the L1 sets.
   * Every tile is full: the last tile overlaps the previous one and recomputes a few points
     bit-identically, so all loop bodies have a compile-time trip count. GCC then emits one copy
     of each body instead of three (vector, vector epilogue, scalar), e.g. 10k instead of 36k
     instructions for VRR G|F. Grid batches smaller than TB go through a padded copy of each
     primitive's inputs.
   * The tiled path is its own `noinline` function: its 64-byte aligned frame is probed page by
     page under `-fstack-clash-protection`, which cost tiny kernels ~15 ns per call when inlined.
   * VRR kernels use the untiled loop when called with fewer than `SNK_TILE_MIN_NPRIM` (default 3)
     primitives (the copy-out is not amortized) or when their output buffer is no larger than
     `SNK_TILE_MIN_BYTES` (default `SNK_TILE_BYTES`: it fits in L1 anyway; tiling same-center
     kernels with <= 30 integrals in double / <= 60 in float was neutral on average and up to 1.4x
     slower for some, while larger ones gained 1.4-2.2x at nprim = 10). HRR kernels are always
     tiled.
   * All four sizes are preprocessor macros with safe defaults, so they can be changed per
     machine at compile time without regenerating the kernels.

### 3.3 Instruction order

7. **Register-pressure-aware statement order** (`store_order='greedy'`, `codegen.greedy_order`): a
   greedy list schedule of the grid loop's temporaries and stores. Among the statements whose
   inputs are ready, it takes the one that increases the number of live grid values the least
   (a store, or a statement consuming the last use of its operands, first). This roughly halves
   the peak number of live values of the original order (e.g. VRR G|F: 179 -> 90). GCC hardly
   reorders long straight-line code on x86, so the emitted order is close to the machine order.
8. **When to use it** (`store_order='auto'`, `greedy_min_live=32`, the last change of this round):
   the greedy order is used only where the original order would keep more than 32 grid values
   live at once (`codegen.peak_live`); otherwise the original order is kept. Below that threshold
   the values fit in the 32 vector registers anyway (AVX-512, NEON, SVE), and the greedy order only
   serializes dependency chains: it was neutral to up to 1.5x slower (VRR P|P, S|D, D|P, G|S
   same-center, HRR P|P, ...). Above it, it avoids spills and was up to 1.5x faster (VRR F|P,
   D|D, G|F, H|P, HRR G|G, ...). The rule is the same for every kind of body (unrolled + CSE, DAG,
   HGP) and for the tiled and untiled paths, so a VRR kernel again has a single copy of its body.
   It replaces an intermediate rule (greedy for DAG / HGP bodies and in the tiled path, original
   order for unrolled bodies in the untiled path), which left VRR P|P and S|D slower than the
   original at nprim <= 2 with clang. Section 5.4 compares the rules.

### 3.4 Code structure

9. One templated per-primitive body serves all paths:
   `template <typename T, bool ACCUMULATE, int LD, int NB> <kernel>_prim` (LD = leading dimension of
   the output, i.e. the tile size, or 0 for the runtime `gb_size`; NB = compile-time trip count, or 0
   for a runtime count), and the HRR step is
   `template <typename T, int LDB, int NB> <kernel>_hrr`.

### 3.5 Benchmark and test tools (`bench/`)

* `sweep.py` (new): generation, one translation unit per variant and kernel (as in production, so
  the harness cannot inline a kernel into the timing loop), layout-randomized pinned timing over
  128,000 grid points in 128-point sub-batches with 3 repeats (`--fixed-layout` and `--passes` for
  the noise tests of section 5.10), and a separate one-batch accuracy
  check against a long double reference on random and physically consistent inputs (with Boys
  functions in long double, validated against mpmath to 4e-19). Patches the original
  generator's VRR S|X kernels (undeclared `PAx`) in the generated files so they can be timed.
* `summarize.py` (new): mean / median ± sd, speedups ± sd, per-group and per-LA+LB geometric means,
  precision of the timings, accuracy and "more than 10x less accurate" flags, per-kernel tables.
* `regress.py`: 35 kernels (up to G, SP / SPD multishells, SPD|SPD) x float / double x 9 generator
  settings against the original generator (630 checks per compiler), with NaN-prefilled outputs,
  odd `gb_size` and tile sizes that exercise the full-tile, overlapping-tile and small-batch paths.
* `opcount.py`: uses the generator's own cost model, reports every candidate and the HRR step.
* `common.py`: drops generator options a generator function does not take (e.g. `hrr_method` for
  VRR kernels, every new option for the original generator).
* `bench.py` (round 1 harness): new `--cpu` option.
* `results/zen5/`: raw results (TSV) and summaries of every run reported here.

### 3.6 Review of round 1

Round 1 (commit `6443db9`) was re-read and re-tested on x86: it is correct (all kernels agree with
the original generator and the long double reference with both compilers; accuracy unchanged).
Its first single-layout timing on this machine showed several same-center kernels 10-60% slower
than the original although their arithmetic is identical; that turned out to be the code / data
layout effect described in section 4, not a real regression.

## 4. Benchmark methodology (`bench/sweep.py`)

* **Kernels.** Every kernel with LA + LB <= 8: VRR and HRR, same and different center, both orders
  of the shells (146 kernels; HRR kernels need LA, LB >= 1), in float and double, with nprim = 1, 2
  and 10 primitives and gb_size = 128 grid points per call (the paper's sub-batch size).
* **S|S excluded from the results.** The two VRR S|S kernels (same- and different-center) contain no
  recurrence: the integral is the order-0 scaled Boys value summed over the primitives (a copy for
  nprim = 1), and none of the round 2 changes apply to them. They were generated, built and timed
  like the others (they are in the raw data), but all results, averages and counts in this report are
  over the remaining 144 kernels. Their speedups (0.94-1.11x) show how much code structure and
  placement alone change a kernel whose arithmetic is identical: a few percent, sometimes
  systematically (GCC VRR S|S same-center float nprim = 10: 0.96 ± 0.01).
* **Machine.** AMD Ryzen Threadripper 9960X (Zen 5, 24 cores, AVX-512 with a full 512-bit datapath,
  48 KB L1d and 1 MB L2 per core), boost disabled (fixed 4.2 GHz, as in the paper). GCC 15.2.1 and
  clang 22.1.8, both with `-std=c++11 -O3 -march=native -ffast-math -fopenmp-simd` (the paper's
  flags plus the OpenMP SIMD pragmas). Both compilers emit 512-bit (`zmm`) loops here.
* **Builds.** Each variant's kernel is compiled as its own translation unit, as in production
  (otherwise small kernels are inlined into the timing loop with a constant nprim). All variants of
  one kernel are linked into one timing binary. Builds never overlap with timing.
* **Timing.** Every binary runs pinned (`taskset`) to one hardware thread (CPU 5; its SMT sibling
  and the rest of the machine idle). Each variant is timed on 128,000 grid points as 1000 kernel
  calls of 128-point sub-batches, each sub-batch with its own grid inputs (Boys values and P - G;
  the per-primitive scalars are shared), reusing the output buffer (the host code consumes each
  sub-batch's integrals right away). One untimed warm-up pass precedes the timed pass.
* **Repeats and layouts.** The timing is repeated 5 times, each in a separate run of a separately
  linked binary, and reported as mean ± sample standard deviation. The speed of these very long
  straight-line loop bodies depends on where code and data end up: two byte-identical
  executables differed by 2.5x (VRR K|S same-center, float, nprim = 10: 6.0 vs 14.8 µs per call;
  the slow one was tied to the file's physical pages), and moving a function by 16 bytes changed
  its speed by up to 10-20%. Every repeat therefore also uses a different layout: relinked with
  different padding in front of each variant's object (code alignment, new physical pages),
  different heap buffer offsets and a different stack offset, and the order of the variants
  rotates. The standard deviations include these layout effects, not just clock or OS noise.
* **Speedups** are ratios of mean times; their uncertainty combines both relative standard
  deviations. Group results are geometric means over the kernels of a group.
* **Inputs vs. caches.** The inputs of 128,000 points do not fit in the caches for the larger
  kernels with nprim = 10 (up to ~120 MB of Boys and P - G values in double), so they stream from
  memory here, while the host code computes the Boys values of a sub-batch right before the
  kernel call. This adds the same input-read time to every variant and makes the nprim = 10
  speedups somewhat smaller than in a single-batch timing.
* **Accuracy**, separately from the timing, on one 128-point batch per kernel, precision and nprim:
  every variant against a long double instantiation of the round 1 kernel (compiled without
  fast-math), with NaN-prefilled outputs, on random inputs (as in `regress.py`) and on physically
  consistent inputs (exponents 0.1-20, |AB| = 2.5 bohr, grid points around the pair, Boys functions
  computed in long double). Error = max |out - ref| / max |ref| over all integrals and grid points.
* **Variants** (rows of the tables below; `sweep.py` `VARIANTS`):

  | variant | generator | meaning |
  | --- | --- | --- |
  | `orig` | `f15df00` (`main`) | original generator |
  | `ng1` | `6443db9` | round 1 |
  | `ng_alg` | round 2, `store_order='end'`, `tile_bytes=None` | round 2 operation-count changes only (section 3.1) |
  | `ng_untiled` | round 2, `tile_bytes=None` | + statement order rule (3.3), no tiling |
  | `ng_greedy` | round 2, `store_order='greedy'` | defaults, but the greedy order for every body (no threshold) |
  | `ng` | round 2, defaults | **round 2** |

## 5. Results

### 5.1 Speedup over the original generator

Geometric mean over the kernels of each group of (original mean time / variant mean time), "round 1
-> **round 2**". GCC 15.2.1:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.49 → **2.40** | 1.49 → **2.34** | 1.42 → **2.33** | 1.72 → **2.51** | 1.62 → **2.42** | 1.50 → **2.36** |
| VRR same-center | 1.01 → **1.05** | 0.99 → **1.01** | 0.98 → **1.64** | 1.05 → **1.10** | 0.99 → **1.04** | 0.99 → **1.23** |
| HRR | 1.05 → **1.57** | 1.05 → **1.62** | 1.00 → **1.93** | 1.15 → **1.70** | 1.12 → **1.68** | 1.03 → **1.72** |
| HRR same-center | 1.01 → **1.07** | 1.00 → **1.10** | 0.97 → **1.26** | 1.02 → **1.11** | 1.01 → **1.15** | 0.97 → **1.14** |
| all | 1.15 → **1.46** | 1.14 → **1.45** | 1.10 → **1.79** | 1.23 → **1.54** | 1.18 → **1.51** | 1.13 → **1.58** |

clang 22.1.8:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.53 → **2.26** | 1.49 → **2.16** | 1.37 → **2.21** | 1.62 → **2.28** | 1.55 → **2.23** | 1.47 → **2.33** |
| VRR same-center | 1.00 → **1.09** | 1.00 → **1.09** | 0.99 → **1.62** | 1.02 → **1.09** | 1.00 → **1.09** | 1.02 → **1.32** |
| HRR | 1.17 → **1.72** | 1.22 → **1.93** | 1.19 → **2.16** | 1.25 → **1.80** | 1.28 → **1.96** | 1.26 → **2.06** |
| HRR same-center | 1.00 → **1.17** | 1.01 → **1.24** | 1.03 → **1.40** | 1.02 → **1.23** | 1.00 → **1.30** | 0.97 → **1.31** |
| all | 1.17 → **1.51** | 1.18 → **1.54** | 1.14 → **1.83** | 1.22 → **1.54** | 1.20 → **1.57** | 1.18 → **1.71** |

Same, with minimum and maximum over the kernels (round 2), GCC:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.40 [1.01 .. 8.08] | 2.34 [1.05 .. 8.14] | 2.33 [0.96 .. 8.59] | 2.51 [0.96 .. 8.36] | 2.42 [1.03 .. 8.30] | 2.36 [1.03 .. 8.99] |
| VRR same-center | 1.05 [0.88 .. 1.49] | 1.01 [0.82 .. 1.42] | 1.64 [0.94 .. 3.45] | 1.10 [0.88 .. 1.56] | 1.04 [0.90 .. 1.44] | 1.23 [0.75 .. 2.00] |
| HRR | 1.57 [1.08 .. 2.24] | 1.62 [1.08 .. 2.22] | 1.93 [1.10 .. 2.57] | 1.70 [1.07 .. 2.78] | 1.68 [1.13 .. 2.31] | 1.72 [0.89 .. 2.57] |
| HRR same-center | 1.07 [0.92 .. 1.21] | 1.10 [0.99 .. 1.27] | 1.26 [1.06 .. 1.63] | 1.11 [0.85 .. 1.63] | 1.15 [0.85 .. 1.60] | 1.14 [0.95 .. 1.42] |
| all | 1.46 [0.88 .. 8.08] | 1.45 [0.82 .. 8.14] | 1.79 [0.94 .. 8.59] | 1.54 [0.85 .. 8.36] | 1.51 [0.85 .. 8.30] | 1.58 [0.75 .. 8.99] |

clang:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.26 [1.02 .. 6.39] | 2.16 [0.99 .. 5.90] | 2.21 [0.95 .. 5.91] | 2.28 [1.04 .. 5.96] | 2.23 [1.03 .. 5.70] | 2.33 [1.06 .. 6.33] |
| VRR same-center | 1.09 [0.92 .. 2.36] | 1.09 [0.92 .. 2.08] | 1.62 [0.96 .. 3.06] | 1.09 [0.78 .. 2.23] | 1.09 [0.90 .. 2.09] | 1.32 [0.79 .. 2.09] |
| HRR | 1.72 [1.30 .. 2.03] | 1.93 [1.27 .. 2.24] | 2.16 [0.97 .. 2.88] | 1.80 [1.23 .. 2.29] | 1.96 [1.13 .. 2.37] | 2.06 [0.84 .. 2.94] |
| HRR same-center | 1.17 [0.95 .. 1.54] | 1.24 [1.04 .. 1.59] | 1.40 [0.86 .. 2.07] | 1.23 [1.01 .. 1.62] | 1.30 [1.07 .. 1.76] | 1.31 [0.97 .. 1.90] |
| all | 1.51 [0.92 .. 6.39] | 1.54 [0.92 .. 5.90] | 1.83 [0.86 .. 5.91] | 1.54 [0.78 .. 5.96] | 1.57 [0.90 .. 5.70] | 1.71 [0.79 .. 6.33] |

Only the 80 kernels with LA >= LB (the ones the host code uses), GCC:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.59 → **2.75** | 1.60 → **2.69** | 1.51 → **2.63** | 1.79 → **2.88** | 1.72 → **2.79** | 1.59 → **2.68** |
| VRR same-center | 1.01 → **1.05** | 0.99 → **1.01** | 0.97 → **1.63** | 1.05 → **1.10** | 0.99 → **1.03** | 0.99 → **1.23** |
| HRR | 1.07 → **1.54** | 1.06 → **1.61** | 1.01 → **1.91** | 1.16 → **1.71** | 1.14 → **1.69** | 1.04 → **1.70** |
| HRR same-center | 1.01 → **1.06** | 0.99 → **1.10** | 0.98 → **1.26** | 1.02 → **1.12** | 1.01 → **1.14** | 0.98 → **1.14** |
| all | 1.17 → **1.52** | 1.16 → **1.51** | 1.12 → **1.85** | 1.25 → **1.61** | 1.21 → **1.57** | 1.15 → **1.63** |

clang:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.70 → **2.67** | 1.62 → **2.49** | 1.47 → **2.47** | 1.75 → **2.65** | 1.67 → **2.55** | 1.56 → **2.62** |
| VRR same-center | 1.01 → **1.11** | 1.01 → **1.10** | 0.99 → **1.63** | 1.02 → **1.09** | 1.00 → **1.09** | 1.01 → **1.30** |
| HRR | 1.17 → **1.69** | 1.23 → **1.93** | 1.20 → **2.12** | 1.25 → **1.78** | 1.27 → **1.92** | 1.23 → **2.01** |
| HRR same-center | 1.00 → **1.16** | 1.01 → **1.22** | 1.03 → **1.37** | 1.02 → **1.23** | 1.00 → **1.29** | 0.97 → **1.29** |
| all | 1.21 → **1.58** | 1.21 → **1.60** | 1.17 → **1.88** | 1.25 → **1.61** | 1.22 → **1.63** | 1.19 → **1.75** |

### 5.2 By LA + LB

Round 2 vs original, geometric mean over the kernels with that LA + LB. GCC:

| kernels | config | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.04 | 1.09 | 1.29 | 1.83 | 2.11 | 2.54 | 3.51 | 4.28 |
| VRR | double n=2 | 1.06 | 1.11 | 1.28 | 1.76 | 2.07 | 2.48 | 3.44 | 4.03 |
| VRR | double n=10 | 0.98 | 0.99 | 1.14 | 1.72 | 2.26 | 2.48 | 3.41 | 4.25 |
| VRR | float n=1 | 1.05 | 1.10 | 1.27 | 1.78 | 2.17 | 2.92 | 3.67 | 4.59 |
| VRR | float n=2 | 1.07 | 1.09 | 1.26 | 1.71 | 2.13 | 2.70 | 3.61 | 4.34 |
| VRR | float n=10 | 1.17 | 1.13 | 1.11 | 1.60 | 2.06 | 2.63 | 3.39 | 4.49 |
| VRR same-center | double n=1 | 0.98 | 1.00 | 1.12 | 1.02 | 1.04 | 1.00 | 1.05 | 1.11 |
| VRR same-center | double n=2 | 0.99 | 1.01 | 0.97 | 1.03 | 0.99 | 0.99 | 0.99 | 1.06 |
| VRR same-center | double n=10 | 1.00 | 1.00 | 1.01 | 1.14 | 1.66 | 1.93 | 2.20 | 2.20 |
| VRR same-center | float n=1 | 1.03 | 1.07 | 1.03 | 1.10 | 1.05 | 1.12 | 1.15 | 1.13 |
| VRR same-center | float n=2 | 1.01 | 1.03 | 0.96 | 1.03 | 0.98 | 1.03 | 1.06 | 1.11 |
| VRR same-center | float n=10 | 1.13 | 1.00 | 0.85 | 0.90 | 1.08 | 1.31 | 1.51 | 1.60 |
| HRR | double n=1 |  | 1.08 | 1.13 | 1.55 | 1.43 | 1.40 | 1.77 | 1.88 |
| HRR | double n=2 |  | 1.08 | 1.13 | 1.58 | 1.54 | 1.57 | 1.84 | 1.83 |
| HRR | double n=10 |  | 1.10 | 1.16 | 1.45 | 2.02 | 2.22 | 2.06 | 2.27 |
| HRR | float n=1 |  | 1.07 | 1.19 | 1.40 | 1.50 | 1.57 | 1.90 | 2.25 |
| HRR | float n=2 |  | 1.13 | 1.17 | 1.49 | 1.58 | 1.73 | 1.83 | 1.97 |
| HRR | float n=10 |  | 0.99 | 0.92 | 1.26 | 1.64 | 1.90 | 1.97 | 2.19 |
| HRR same-center | double n=1 |  | 0.96 | 1.19 | 1.11 | 1.06 | 1.01 | 1.10 | 1.05 |
| HRR same-center | double n=2 |  | 0.99 | 1.19 | 1.15 | 1.08 | 1.04 | 1.13 | 1.11 |
| HRR same-center | double n=10 |  | 1.06 | 1.14 | 1.22 | 1.14 | 1.24 | 1.29 | 1.44 |
| HRR same-center | float n=1 |  | 0.90 | 0.94 | 1.03 | 1.07 | 1.09 | 1.08 | 1.33 |
| HRR same-center | float n=2 |  | 0.85 | 1.10 | 1.07 | 1.12 | 1.08 | 1.12 | 1.36 |
| HRR same-center | float n=10 |  | 0.95 | 1.19 | 1.08 | 1.01 | 1.05 | 1.15 | 1.34 |

clang:

| kernels | config | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.03 | 1.09 | 1.48 | 2.16 | 2.08 | 2.31 | 2.93 | 3.51 |
| VRR | double n=2 | 1.09 | 1.06 | 1.42 | 2.05 | 2.07 | 2.15 | 2.79 | 3.25 |
| VRR | double n=10 | 0.96 | 1.12 | 1.23 | 1.95 | 2.36 | 2.43 | 2.89 | 3.24 |
| VRR | float n=1 | 1.12 | 1.11 | 1.49 | 2.04 | 2.18 | 2.37 | 2.97 | 3.45 |
| VRR | float n=2 | 1.11 | 1.06 | 1.40 | 2.03 | 2.17 | 2.32 | 2.92 | 3.35 |
| VRR | float n=10 | 1.23 | 1.10 | 1.32 | 1.97 | 2.42 | 2.54 | 2.99 | 3.55 |
| VRR same-center | double n=1 | 1.00 | 0.99 | 0.97 | 1.02 | 1.03 | 1.02 | 1.18 | 1.29 |
| VRR same-center | double n=2 | 1.04 | 1.00 | 1.00 | 0.99 | 1.00 | 1.05 | 1.15 | 1.28 |
| VRR same-center | double n=10 | 1.08 | 1.03 | 1.07 | 1.07 | 1.55 | 1.94 | 2.05 | 2.30 |
| VRR same-center | float n=1 | 1.01 | 1.05 | 1.01 | 1.07 | 0.99 | 1.16 | 1.10 | 1.20 |
| VRR same-center | float n=2 | 0.98 | 1.05 | 1.00 | 1.00 | 0.95 | 1.18 | 1.08 | 1.29 |
| VRR same-center | float n=10 | 1.14 | 1.08 | 1.02 | 0.94 | 1.10 | 1.43 | 1.54 | 1.81 |
| HRR | double n=1 |  | 1.50 | 1.37 | 1.97 | 1.85 | 1.77 | 1.73 | 1.67 |
| HRR | double n=2 |  | 1.37 | 1.33 | 2.16 | 2.10 | 2.06 | 1.97 | 1.93 |
| HRR | double n=10 |  | 0.97 | 1.13 | 1.82 | 2.48 | 2.52 | 2.33 | 2.45 |
| HRR | float n=1 |  | 1.32 | 1.35 | 1.88 | 1.96 | 1.82 | 1.77 | 1.93 |
| HRR | float n=2 |  | 1.22 | 1.20 | 2.07 | 2.17 | 2.05 | 2.04 | 2.08 |
| HRR | float n=10 |  | 1.01 | 0.87 | 1.70 | 2.30 | 2.24 | 2.35 | 2.52 |
| HRR same-center | double n=1 |  | 1.02 | 1.52 | 1.37 | 1.03 | 1.05 | 1.13 | 1.24 |
| HRR same-center | double n=2 |  | 1.04 | 1.49 | 1.24 | 1.14 | 1.12 | 1.24 | 1.35 |
| HRR same-center | double n=10 |  | 0.86 | 1.15 | 1.18 | 1.13 | 1.30 | 1.53 | 1.85 |
| HRR same-center | float n=1 |  | 1.06 | 1.10 | 1.34 | 1.19 | 1.09 | 1.18 | 1.44 |
| HRR same-center | float n=2 |  | 1.14 | 1.16 | 1.26 | 1.21 | 1.15 | 1.26 | 1.63 |
| HRR same-center | float n=10 |  | 1.04 | 1.48 | 0.97 | 1.05 | 1.18 | 1.28 | 1.83 |

### 5.3 Where the gains come from

Geometric mean speedup over the original of each `sweep.py` variant, all 144 kernels (section 4 lists
the variants). GCC:

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| round 1 (`ng1`) | 1.15 | 1.14 | 1.10 | 1.23 | 1.18 | 1.13 |
| round 2 operation counts only (`ng_alg`) | 1.30 | 1.29 | 1.23 | 1.43 | 1.40 | 1.31 |
| + statement-order rule, untiled (`ng_untiled`) | 1.40 | 1.39 | 1.33 | 1.48 | 1.45 | 1.37 |
| tiled, greedy order everywhere (`ng_greedy`) | 1.42 | 1.43 | 1.79 | 1.52 | 1.48 | 1.56 |
| **round 2 default (`ng`)** | 1.46 | 1.45 | 1.79 | 1.54 | 1.51 | 1.58 |

clang:

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| round 1 (`ng1`) | 1.17 | 1.18 | 1.14 | 1.22 | 1.20 | 1.18 |
| round 2 operation counts only (`ng_alg`) | 1.28 | 1.31 | 1.28 | 1.38 | 1.38 | 1.34 |
| + statement-order rule, untiled (`ng_untiled`) | 1.41 | 1.43 | 1.42 | 1.48 | 1.50 | 1.45 |
| tiled, greedy order everywhere (`ng_greedy`) | 1.46 | 1.50 | 1.84 | 1.50 | 1.54 | 1.68 |
| **round 2 default (`ng`)** | 1.51 | 1.54 | 1.83 | 1.54 | 1.57 | 1.71 |

The new operation counts alone (`ng_alg`) give 1.23-1.43x (GCC) / 1.28-1.38x (clang); the
statement-order rule adds 3-8% (GCC) / 7-11% (clang) without tiling (`ng_untiled`), and tiling adds
most at nprim = 10 and for the HRR kernels.

### 5.4 The statement-order threshold

`ng` (default: greedy order only above 32 live values) vs `ng_greedy` (greedy order everywhere), same
run: time of `ng_greedy` / time of `ng` (> 1: the threshold is faster). GCC:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | **1.01** | **1.02** | **0.98** | **1.00** | **1.02** | **1.00** |
| VRR same-center | **1.08** | **1.04** | **1.01** | **1.06** | **1.04** | **1.01** |
| HRR | **1.00** | **1.00** | **1.00** | **1.00** | **0.99** | **1.00** |
| HRR same-center | **1.02** | **1.01** | **1.01** | **1.00** | **1.00** | **1.03** |
| all | **1.03** | **1.02** | **1.00** | **1.02** | **1.02** | **1.01** |

clang:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | **1.02** | **1.02** | **0.98** | **1.02** | **1.02** | **1.02** |
| VRR same-center | **1.09** | **1.05** | **1.01** | **1.08** | **1.05** | **1.02** |
| HRR | **1.01** | **1.01** | **1.00** | **1.00** | **1.01** | **1.01** |
| HRR same-center | **1.02** | **1.01** | **1.01** | **1.01** | **1.01** | **1.02** |
| all | **1.04** | **1.03** | **1.00** | **1.03** | **1.02** | **1.02** |

Against the intermediate rule (greedy for DAG / HGP bodies and in the tiled path, original order for
unrolled bodies in the untiled path), measured in a separate run of the same sweep
(`results/zen5/previous_rule/`, 3 repeats), the all-kernel geometric means were 1.47 / 1.46 / 1.83 / 1.52 / 1.49 / 1.58
(GCC; double then float, nprim = 1 / 2 / 10) and 1.50 / 1.51 / 1.84 / 1.53 / 1.53 / 1.70 (clang), vs 1.46 / 1.45 / 1.79 / 1.54 / 1.51 / 1.58 and
1.51 / 1.54 / 1.83 / 1.54 / 1.57 / 1.71 now (-2% to +1% and 0% to +3%; for the LA >= LB kernels -2% to +1% and -1% to +2%).
Its significant slowdowns were VRR P|P / S|D at nprim <= 2 with clang (0.87-0.94; now 1.19-1.22 /
1.02-1.08) and HRR P|P same-center float nprim = 2 with GCC (0.87 ± 0.02; now 0.85 ± 0.07, about
15 ns per call); the threshold rule has its own weak spots (5.6).

### 5.5 Precision of the timings

Median relative standard deviation over the 5 repeats: 3.0% (GCC), 4.4% (clang). Of the 5184
timings per compiler (144 kernels x 6 configurations x 6 variants), 7.9% (GCC) / 10.4% (clang) vary
by more than 10% and 1.1% / 0.7% by more than 20%. These are mostly repeats with one or two
1.3-3x slower layouts (the largest for round 2 above 1 ms: GCC VRR G|G double nprim = 1: 23.6, 8.9, 8.7, 8.8, 9.3 ms; clang VRR F|H float nprim = 1: 4.5, 4.1, 4.1, 10.2, 4.1 ms), i.e. unlucky
code / data layouts in those runs, not clock noise (section 5.10 tests this with longer timings). The group
geometric means computed from the median of the 5 repeats instead of the mean differ by at most
0.04 (GCC, VRR float nprim = 1) and 0.03 (clang, VRR float nprim = 10) (`results/zen5/summary_*_median.md`), and the
earlier run with 3 repeats (`results/zen5/three_repeats/`) gave group means within 0.06 (GCC) / 0.07
(clang) of these. In the per-kernel tables, a large standard deviation usually
means one such repeat.

### 5.6 Kernels slower than the original

Of the 864 kernel x precision x nprim cases, 89% (GCC) / 91% (clang) are at least as fast as the
original (point estimates). Significantly slower (speedup + 2 sd < 0.95):

| compiler | kernel | precision | nprim | speedup ± sd | original, per call | LA >= LB |
| --- | --- | --- | --- | --- | --- | --- |
| gcc | VRR_D_P_SAMECENTER | float | 10 | 0.76 ± 0.05 | 1.13 µs | yes |
| gcc | VRR_D_H_SAMECENTER | double | 1 | 0.88 ± 0.03 | 3.63 µs | no |
| gcc | VRR_D_H_SAMECENTER | double | 2 | 0.82 ± 0.03 | 6.94 µs | no |
| gcc | VRR_G_F_SAMECENTER | double | 2 | 0.90 ± 0.02 | 8.93 µs | yes |
| gcc | VRR_F_H_SAMECENTER | double | 2 | 0.84 ± 0.03 | 15.86 µs | no |
| gcc | HRR_F_G_SAMECENTER | float | 1 | 0.85 ± 0.03 | 1.16 µs | no |
| clang | VRR_D_D_SAMECENTER | float | 10 | 0.79 ± 0.07 | 1.78 µs | yes |
| clang | VRR_F_F_SAMECENTER | double | 2 | 0.92 ± 0.01 | 5.34 µs | yes |
| clang | HRR_P_P_SAMECENTER | double | 10 | 0.86 ± 0.04 | 1.84 µs | yes |

All are same-center kernels with an unrolled + CSE body. The variants of section 5.3 show three
causes:

* **Statement order** (GCC VRR G|F same-center double nprim = 2: 0.97 with the original order, 0.90
  with the greedy order, which the rule picks for this body; with clang the same order makes it
  1.13x faster). For unrolled same-center bodies the better order depends on kernel, compiler and
  nprim by +-10-20%, in a way no simple rule captured.
* **Loop structure of small kernels with GCC at nprim = 10** (VRR D|P and P|D same-center float:
  0.76-0.78 already with only the operation-count changes (`ng_alg`) and 0.84-0.93 in round 1,
  i.e. from the templated per-primitive loop that round 1 introduced, not from the recurrences;
  clang, round 2: 1.02 and 0.94).
* **Tiling** (clang VRR D|D same-center float nprim = 10: 0.86 untiled, 0.79 tiled).

The clang VRR I|S same-center float nprim = 1 case, significantly slower in the earlier 3-repeat
run (0.76 ± 0.07), is bimodal run-to-run noise (section 5.10) and is no longer flagged with 5
repeats (0.80 ± 0.19). The smallest kernels hardly
change (LA + LB <= 2: 1.04x (GCC) and 1.07x (clang) on average).

### 5.7 Accuracy

Max |error| / max |reference| over all integrals and grid points of one 128-point batch, worst over
all 144 kernels and nprim = 1, 2, 10 (the kernel in parentheses). GCC:

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| original | 4.4e-16 (HRR_G_F) | 1.6e-14 (HRR_F_H) | 4.3e-07 (HRR_F_G) | 8.4e-06 (HRR_F_G) |
| round 1 | 4.6e-16 (HRR_D_F) | 1.8e-14 (HRR_F_G) | 3.4e-07 (HRR_D_F) | 7.4e-06 (HRR_F_H) |
| round 2 | 5.9e-16 (HRR_F_G) | 2.2e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 6.7e-06 (HRR_F_H) |

clang:

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| original | 1.1e-15 (HRR_F_G) | 1.5e-14 (HRR_F_H) | 3.4e-07 (HRR_P_G) | 8.1e-06 (HRR_F_G) |
| round 1 | 8.8e-16 (HRR_D_H) | 1.4e-14 (HRR_F_G) | 3.9e-07 (HRR_G_F) | 8.0e-06 (HRR_F_G) |
| round 2 | 7.4e-16 (VRR_D_D) | 8.7e-15 (HRR_F_G) | 4.7e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |

No kernel is more than 10x less accurate than the original in any configuration, with either
compiler (and above 1e-14 double / 1e-6 float). The worst cases are the HRR kernels with LA < LB, in
all versions. Per-kernel errors are in the section 7 tables.

### 5.8 Operation counts

Per primitive and grid point (`opcount.py`; HRR kernels: base integrals + final HRR step, which runs
once per contracted shell pair):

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

### 5.9 Other observations

* **Compile time:** GCC needs 11 minutes for the original VRR G|G kernel and 2.3 minutes for
  round 1; all 146 round 2 kernels compile in under a minute in parallel (fewer operations,
  compile-time trip counts).
* **Single-batch timing** (an earlier run of this round: one 128-point batch timed many times, best
  of 15 rounds per layout, median over 5 layouts; `results/zen5/singlebatch/`) gave the same picture
  to within a few percent at nprim = 1 and 2, and somewhat larger speedups at nprim = 10 (GCC VRR
  float 2.55 vs 2.36 now), because the 128,000-point inputs stream from memory, which adds the same
  time to every variant. That run used an earlier round 2 (greedy order everywhere, tiles for every
  VRR call with nprim >= 3).
* **Round 1 on this machine:** 1.10-1.23x over all kernels (GCC), 1.14-1.22x (clang); different-center
  VRR 1.42-1.72x (GCC). On the Apple M4 Pro (older single-layout harness) it had measured VRR 1.6-3.0x,
  HRR 1.3-1.7x.

### 5.10 Are the timings long enough?

The timings of section 5 last 20 µs to 0.5 s each (128,000 grid points); about a third are shorter
than 1 ms (mostly LA + LB <= 4 at nprim <= 2). To check whether longer timings would average out
the spread, 24 kernels (the ones with the largest standard deviations, the significantly slower ones
of 5.6, and HRR G|G as a stable reference) were timed again with the original, round 1 and round 2
generators, 5 repeats each, with GCC and clang, under four conditions: 128,000 or 1,280,000 grid
points per timing, and a different code / data layout for every repeat (as in section 4) or the same
binary, offsets and inputs every time (`sweep.py --fixed-layout`; only the physical memory pages of
the data still change from run to run). Spread = coefficient of variation (sd / mean) of the 5
repeats, over the 432 kernel x precision x nprim x variant timings per condition:

| compiler | points per timing | layout per repeat | median CV | CV > 10% | CV > 20% | median CV, timings < 1 ms | median CV, timings >= 1 ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gcc | 128,000 | different | 3.1% | 12% | 3% | 4.9% | 2.8% |
| gcc | 1,280,000 | different | 3.8% | 16% | 3% | 8.1% | 2.3% |
| gcc | 128,000 | same | 1.6% | 6% | 0% | 3.0% | 1.2% |
| gcc | 1,280,000 | same | 1.3% | 4% | 0% | 3.4% | 0.9% |
| clang | 128,000 | different | 4.5% | 16% | 3% | 5.5% | 4.1% |
| clang | 1,280,000 | different | 4.4% | 19% | 7% | 8.5% | 3.2% |
| clang | 128,000 | same | 3.6% | 13% | 2% | 6.8% | 2.6% |
| clang | 1,280,000 | same | 2.2% | 7% | 1% | 3.6% | 1.9% |

* **With a fixed layout the run-to-run noise is small** for timings of 1 ms or more (median 1.2%
  GCC, 2.6% clang) and shrinks only a little with 10x more points (0.9%, 1.9%). Those timings are
  long enough.
* **Much of the spread comes from the layout change between repeats** (it halves the median CV for
  GCC when removed), and 10x more points do not
  remove it: the same layouts give the same slow repeats. E.g. round 2 VRR G|F double nprim = 10,
  GCC, ms per 128,000 points for the 5 layouts: 34.9, **41.7**, 35.1, 34.6, **40.1** at 128,000 points
  and 35.6, **43.5**, 35.6, 34.6, **40.8** at 1,280,000 points; with a fixed layout 34.8-35.7.
  This variation is real (it is what code placement does to these kernels), so it belongs in the
  error bars; more repeats with different layouts reduce its effect on the mean, longer timings do
  not.
* **10x more distinct grid points change what is measured.** At 1,280,000 points the inputs of most
  kernels no longer fit in the 32 MB L3 cache of the CCD and stream from memory (in the host code the Boys
  values of a sub-batch are computed right before the call and are in cache). This adds the same
  time to every variant: round 2's speedups are on average 6% lower than at 128,000 points
  (geometric mean of the ratio 0.94 for both compilers, 0.60-1.31 for individual kernels and
  configurations), and short timings get noisier (median 4.9% -> 8.1% for GCC).
* **For the short timings, more passes over the same points do not help either.** The 10 smallest
  kernels of the set (timings of 0.03-13 ms, most below 1 ms) were timed with 1 and with 10 timed passes over the same
  128,000 points (`sweep.py --passes`), i.e. 10x longer timings with the same inputs and cache
  behavior:

| compiler | timed passes over the 128,000 points | layout per repeat | median CV | CV > 10% | CV > 20% |
| --- | --- | --- | --- | --- | --- |
| gcc | 1 | different | 6.3% | 18% | 1% |
| gcc | 1 | same | 4.1% | 12% | 2% |
| gcc | 10 | different | 6.0% | 12% | 0% |
| gcc | 10 | same | 3.0% | 6% | 0% |
| clang | 1 | different | 6.4% | 25% | 6% |
| clang | 1 | same | 6.5% | 28% | 4% |
| clang | 10 | different | 6.2% | 26% | 4% |
| clang | 10 | same | 3.6% | 13% | 1% |

  With different layouts the spread stays at about 6%; only with a fixed layout does it drop (to
  3-4%). The speedups do not change (geometric mean of the ratio 10 passes / 1 pass: 1.00 GCC,
  1.01 clang). Some short timings are bimodal from run to run even with a fixed binary (clang VRR I|S
  same-center float nprim = 1: about 160 or 250-280 µs per 128,000 points, for the original as well
  as round 2), presumably from the physical placement of the data, which no timing length averages
  out within one run.
* **Reproducibility of the results.** The 5-repeat rerun at 128,000 points reproduces the main run:
  geometric mean of the ratio of round 2 speedups 0.99 (GCC) and 1.00 (clang); the largest
  differences for individual kernels come from single slow repeats (GCC VRR H|P float nprim = 1: 6.45 in the main run, 4.53 in the rerun;
  clang VRR H|F float nprim = 10: 5.78 in the main run, 4.35 in the rerun). The significantly slower kernels of 5.6:

| compiler | kernel | precision | nprim | main run (5 repeats) | rerun, 128,000 points (5 repeats) | rerun, 1,280,000 points (5 repeats) |
| --- | --- | --- | --- | --- | --- | --- |
| gcc | VRR_D_P_SAMECENTER | float | 10 | 0.76 ± 0.05 | not rerun | not rerun |
| gcc | VRR_D_H_SAMECENTER | double | 1 | 0.88 ± 0.03 | 0.88 ± 0.03 | 1.02 ± 0.02 |
| gcc | VRR_D_H_SAMECENTER | double | 2 | 0.82 ± 0.03 | 0.82 ± 0.04 | 0.97 ± 0.01 |
| gcc | VRR_G_F_SAMECENTER | double | 2 | 0.90 ± 0.02 | not rerun | not rerun |
| gcc | VRR_F_H_SAMECENTER | double | 2 | 0.84 ± 0.03 | 0.84 ± 0.02 | 0.86 ± 0.01 |
| gcc | HRR_F_G_SAMECENTER | float | 1 | 0.85 ± 0.03 | 0.85 ± 0.02 | 0.85 ± 0.05 |
| clang | VRR_D_D_SAMECENTER | float | 10 | 0.79 ± 0.07 | not rerun | not rerun |
| clang | VRR_F_F_SAMECENTER | double | 2 | 0.92 ± 0.01 | 0.94 ± 0.04 | 1.06 ± 0.02 |
| clang | HRR_P_P_SAMECENTER | double | 10 | 0.86 ± 0.04 | 0.86 ± 0.06 | 0.86 ± 0.02 |

  Those that were in the rerun set reproduce at 128,000 points. (At 1,280,000 points some speedups
  move because the inputs stream from memory, see above.) The one case of the earlier 3-repeat main
  run that did not reproduce, clang VRR I|S same-center float nprim = 1 (0.76 ± 0.07 then), is the
  bimodal case above: 0.85 ± 0.26 in the rerun, 1.08 ± 0.34 at 1,280,000 points, and 0.80 ± 0.19 in
  the 5-repeat main run, so it is not flagged any more.

Conclusion: the 128,000-point timings are long enough; the spread is between runs (code and data
placement), so the way to tighter results is more repeats with different layouts (section 5 uses 5)
and the median as a robust statistic (`summarize.py --median`), not longer timings or more grid
points. The data are in
`results/zen5/longtest/`.

## 6. Hardware-specific parameters: feasibility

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

## 7. Results for every kernel

Times are for 128,000 grid points (1000 calls of 128 points), in microseconds, mean ± sample
standard deviation over 5 repeats; "×" columns are speedups over the original (± sd for round 1 and
round 2). The ablation columns are the `sweep.py` variants of section 4 (`ng_alg`, `ng_untiled`,
`ng_greedy`). Errors are max |error| / max |reference| on one batch, random / physical inputs. Kernel
names are those of the generated functions (`VRR_F_D` = VRR F|D; `_SAMECENTER` = same-center). The
same data, with every variant's mean ± sd, is in `results/zen5/summary_{gcc,clang}.md`; the raw
timings (every repeat, including the S|S kernels) in `results/zen5/sweep_{gcc,clang}.tsv.gz`.

### 7.1 GCC 15.2.1

#### GCC 15.2.1, double, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 50.8 ± 4.9 | 48.7 ± 4.1 | 49.0 ± 4.2 | 1.04 ± 0.13 | **1.04** ± 0.13 | 1.04 | 1.05 | 1.00 | 1.2e-16 / 8.3e-17 | 1.2e-16 / 8.3e-17 |
| VRR_S_P | 52.4 ± 4.3 | 50.2 ± 3.3 | 50.7 ± 3.5 | 1.04 ± 0.11 | **1.03** ± 0.11 | 1.05 | 1.05 | 0.90 | 9.6e-17 / 1.6e-16 | 9.6e-17 / 1.6e-16 |
| VRR_D_S | 66.7 ± 7.2 | 62.8 ± 6.6 | 66.1 ± 13.9 | 1.06 ± 0.16 | **1.01** ± 0.24 | 1.08 | 1.08 | 0.86 | 1.1e-16 / 1.5e-16 | 9.6e-17 / 1.6e-16 |
| VRR_P_P | 92.5 ± 9.1 | 74.9 ± 8.4 | 74.3 ± 7.6 | 1.23 ± 0.18 | **1.25** ± 0.18 | 1.22 | 1.21 | 1.15 | 1.1e-16 / 1.6e-16 | 1.1e-16 / 1.6e-16 |
| VRR_S_D | 65.3 ± 6.8 | 66.9 ± 6.6 | 62.5 ± 7.3 | 0.98 ± 0.14 | **1.04** ± 0.16 | 1.01 | 0.95 | 0.96 | 1.9e-16 / 2.7e-16 | 1.9e-16 / 2.7e-16 |
| VRR_D_P | 298.4 ± 12.7 | 210.3 ± 10.0 | 196.8 ± 6.0 | 1.42 ± 0.09 | **1.52** ± 0.08 | 1.52 | 1.55 | 1.50 | 1.1e-16 / 1.8e-16 | 1.1e-16 / 3.0e-16 |
| VRR_F_S | 151.8 ± 1.8 | 154.8 ± 2.7 | 134.8 ± 1.4 | 0.98 ± 0.02 | **1.13** ± 0.02 | 1.13 | 1.11 | 1.13 | 1.1e-16 / 1.8e-16 | 1.0e-16 / 1.3e-16 |
| VRR_P_D | 294.1 ± 39.3 | 205.3 ± 9.8 | 204.6 ± 10.7 | 1.43 ± 0.20 | **1.44** ± 0.21 | 1.44 | 1.44 | 1.43 | 1.4e-16 / 3.0e-16 | 1.1e-16 / 3.6e-16 |
| VRR_S_F | 151.0 ± 1.4 | 159.0 ± 6.0 | 135.8 ± 3.3 | 0.95 ± 0.04 | **1.11** ± 0.03 | 1.11 | 1.12 | 1.10 | 1.0e-16 / 3.7e-16 | 1.2e-16 / 3.7e-16 |
| VRR_D_D | 1215.3 ± 60.3 | 827.5 ± 19.1 | 497.4 ± 3.7 | 1.47 ± 0.08 | **2.44** ± 0.12 | 2.18 | 2.41 | 2.46 | 2.4e-16 / 3.1e-16 | 1.6e-16 / 2.5e-16 |
| VRR_F_P | 976.8 ± 74.5 | 471.9 ± 7.2 | 375.0 ± 11.0 | 2.07 ± 0.16 | **2.61** ± 0.21 | 2.47 | 2.60 | 2.63 | 1.5e-16 / 2.0e-16 | 1.2e-16 / 1.9e-16 |
| VRR_G_S | 345.8 ± 3.1 | 364.0 ± 3.8 | 276.0 ± 1.6 | 0.95 ± 0.01 | **1.25** ± 0.01 | 1.25 | 1.26 | 1.24 | 1.4e-16 / 1.7e-16 | 1.4e-16 / 1.4e-16 |
| VRR_P_F | 852.7 ± 65.6 | 473.5 ± 5.4 | 419.3 ± 16.0 | 1.80 ± 0.14 | **2.03** ± 0.17 | 1.90 | 2.01 | 2.02 | 2.1e-16 / 3.2e-16 | 1.8e-16 / 4.9e-16 |
| VRR_S_G | 343.1 ± 4.1 | 363.3 ± 1.9 | 274.4 ± 1.3 | 0.94 ± 0.01 | **1.25** ± 0.02 | 1.25 | 1.25 | 1.24 | 1.4e-16 / 4.1e-16 | 1.4e-16 / 4.3e-16 |
| VRR_D_F | 2979.4 ± 99.5 | 2033.8 ± 16.0 | 1371.8 ± 27.4 | 1.46 ± 0.05 | **2.17** ± 0.08 | 1.72 | 2.13 | 2.19 | 1.9e-16 / 3.5e-16 | 2.9e-16 / 2.8e-16 |
| VRR_F_D | 3215.3 ± 89.5 | 2040.5 ± 24.4 | 1084.4 ± 36.3 | 1.58 ± 0.05 | **2.96** ± 0.13 | 2.07 | 2.89 | 2.99 | 2.3e-16 / 2.7e-16 | 1.7e-16 / 2.9e-16 |
| VRR_G_P | 2414.0 ± 105.4 | 1134.3 ± 9.2 | 704.2 ± 25.4 | 2.13 ± 0.09 | **3.43** ± 0.19 | 2.90 | 3.41 | 3.44 | 1.2e-16 / 3.1e-16 | 1.4e-16 / 1.9e-16 |
| VRR_H_S | 740.8 ± 10.5 | 756.5 ± 12.9 | 529.3 ± 17.7 | 0.98 ± 0.02 | **1.40** ± 0.05 | 1.40 | 1.39 | 1.37 | 1.4e-16 / 2.4e-16 | 1.4e-16 / 2.4e-16 |
| VRR_P_G | 2021.5 ± 79.1 | 1170.7 ± 8.7 | 1047.3 ± 27.5 | 1.73 ± 0.07 | **1.93** ± 0.09 | 1.96 | 1.94 | 1.94 | 4.0e-16 / 3.5e-16 | 1.7e-16 / 4.7e-16 |
| VRR_S_H | 770.2 ± 17.4 | 744.5 ± 2.9 | 521.6 ± 1.2 | 1.03 ± 0.02 | **1.48** ± 0.03 | 1.48 | 1.47 | 1.50 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 5.4e-16 |
| VRR_D_G | 6132.3 ± 162.1 | 4177.5 ± 53.7 | 3007.9 ± 25.8 | 1.47 ± 0.04 | **2.04** ± 0.06 | 1.73 | 2.04 | 2.03 | 1.4e-16 / 5.1e-16 | 1.4e-16 / 5.3e-16 |
| VRR_F_F | 8398.9 ± 866.2 | 5720.6 ± 87.3 | 2902.9 ± 35.7 | 1.47 ± 0.15 | **2.89** ± 0.30 | 2.11 | 2.87 | 2.91 | 1.5e-16 / 2.7e-16 | 1.3e-16 / 4.5e-16 |
| VRR_G_D | 7211.2 ± 200.1 | 4139.1 ± 66.1 | 2129.0 ± 40.4 | 1.74 ± 0.06 | **3.39** ± 0.11 | 2.24 | 3.34 | 3.38 | 1.2e-16 / 3.1e-16 | 1.5e-16 / 2.9e-16 |
| VRR_H_P | 5372.3 ± 169.2 | 2397.3 ± 45.4 | 1194.5 ± 33.1 | 2.24 ± 0.08 | **4.50** ± 0.19 | 2.81 | 4.20 | 4.32 | 1.6e-16 / 3.3e-16 | 1.7e-16 / 3.7e-16 |
| VRR_I_S | 1503.4 ± 80.2 | 1402.5 ± 25.0 | 825.1 ± 13.0 | 1.07 ± 0.06 | **1.82** ± 0.10 | 1.67 | 1.81 | 1.82 | 1.8e-16 / 2.1e-16 | 1.6e-16 / 4.0e-16 |
| VRR_P_H | 3972.5 ± 104.8 | 2481.9 ± 49.0 | 1714.2 ± 95.0 | 1.60 ± 0.05 | **2.32** ± 0.14 | 1.82 | 2.26 | 2.32 | 2.3e-16 / 3.3e-16 | 1.8e-16 / 5.2e-16 |
| VRR_S_I | 1482.4 ± 51.7 | 2130.3 ± 1647.3 | 826.2 ± 10.9 | 0.70 ± 0.54 | **1.79** ± 0.07 | 1.66 | 1.79 | 1.79 | 1.4e-16 / 5.4e-16 | 1.4e-16 / 5.4e-16 |
| VRR_D_H | 13109.3 ± 49.2 | 6789.8 ± 161.8 | 5266.6 ± 70.7 | 1.93 ± 0.05 | **2.49** ± 0.03 | 2.00 | 2.42 | 2.47 | 2.6e-16 / 3.7e-16 | 2.6e-16 / 6.4e-16 |
| VRR_F_G | 20412.1 ± 170.0 | 11707.0 ± 89.1 | 5268.8 ± 31.3 | 1.74 ± 0.02 | **3.87** ± 0.04 | 2.93 | 3.85 | 3.87 | 2.2e-16 / 4.0e-16 | 3.3e-16 / 6.9e-16 |
| VRR_G_F | 24889.3 ± 2943.8 | 11617.7 ± 659.5 | 4409.2 ± 21.7 | 2.14 ± 0.28 | **5.64** ± 0.67 | 3.62 | 5.63 | 4.56 | 3.1e-16 / 5.3e-16 | 3.4e-16 / 3.9e-16 |
| VRR_H_D | 19167.2 ± 117.4 | 6890.9 ± 149.8 | 3257.0 ± 27.0 | 2.78 ± 0.06 | **5.89** ± 0.06 | 3.59 | 5.83 | 5.89 | 2.5e-16 / 3.9e-16 | 3.1e-16 / 3.0e-16 |
| VRR_I_P | 12427.7 ± 26.3 | 4460.8 ± 43.7 | 2029.4 ± 82.6 | 2.79 ± 0.03 | **6.12** ± 0.25 | 3.75 | 5.71 | 6.11 | 2.0e-16 / 4.1e-16 | 1.7e-16 / 4.1e-16 |
| VRR_J_S | 2780.3 ± 45.0 | 2605.6 ± 60.8 | 1327.1 ± 20.7 | 1.07 ± 0.03 | **2.10** ± 0.05 | 1.84 | 2.08 | 2.06 | 1.2e-16 / 2.4e-16 | 1.6e-16 / 2.4e-16 |
| VRR_P_I | 6817.0 ± 117.3 | 4462.8 ± 87.8 | 2586.5 ± 65.8 | 1.53 ± 0.04 | **2.64** ± 0.08 | 1.88 | 2.61 | 2.63 | 1.5e-16 / 4.0e-16 | 1.5e-16 / 4.6e-16 |
| VRR_S_J | 2797.5 ± 60.5 | 2638.0 ± 87.9 | 1325.2 ± 22.4 | 1.06 ± 0.04 | **2.11** ± 0.06 | 1.86 | 2.12 | 2.10 | 1.5e-16 / 5.0e-16 | 1.5e-16 / 5.0e-16 |
| VRR_D_I | 26424.3 ± 511.3 | 10868.2 ± 117.5 | 7015.8 ± 112.5 | 2.43 ± 0.05 | **3.77** ± 0.09 | 2.69 | 3.69 | 3.76 | 1.9e-16 / 5.3e-16 | 1.9e-16 / 4.5e-16 |
| VRR_F_H | 38767.3 ± 69.7 | 19454.3 ± 346.1 | 11311.8 ± 1341.1 | 1.99 ± 0.04 | **3.43** ± 0.41 | 2.65 | 3.75 | 3.61 | 2.1e-16 / 4.5e-16 | 2.1e-16 / 1.0e-15 |
| VRR_G_G | 47993.6 ± 408.3 | 33260.6 ± 9864.8 | 11874.3 ± 6577.7 | 1.44 ± 0.43 | **4.04** ± 2.24 | 3.99 | 5.70 | 5.31 | 1.9e-16 / 7.2e-16 | 2.8e-16 / 8.1e-16 |
| VRR_H_F | 44278.2 ± 21.0 | 19875.9 ± 344.8 | 6478.4 ± 121.0 | 2.23 ± 0.04 | **6.83** ± 0.13 | 4.07 | 6.68 | 6.86 | 2.3e-16 / 4.1e-16 | 3.5e-16 / 4.1e-16 |
| VRR_I_D | 37158.3 ± 106.1 | 10714.7 ± 223.2 | 4600.0 ± 74.3 | 3.47 ± 0.07 | **8.08** ± 0.13 | 4.52 | 7.76 | 8.02 | 2.4e-16 / 6.2e-16 | 2.1e-16 / 4.6e-16 |
| VRR_J_P | 20976.2 ± 109.8 | 7333.1 ± 54.6 | 3007.6 ± 42.0 | 2.86 ± 0.03 | **6.97** ± 0.10 | 4.20 | 6.85 | 6.90 | 1.7e-16 / 2.6e-16 | 2.0e-16 / 5.1e-16 |
| VRR_K_S | 4923.0 ± 122.1 | 4528.7 ± 132.6 | 1935.1 ± 63.9 | 1.09 ± 0.04 | **2.54** ± 0.11 | 2.33 | 2.54 | 2.50 | 1.6e-16 / 3.6e-16 | 1.6e-16 / 3.6e-16 |
| VRR_P_J | 14063.1 ± 99.3 | 7233.2 ± 340.4 | 3758.9 ± 108.6 | 1.94 ± 0.09 | **3.74** ± 0.11 | 2.71 | 3.59 | 3.71 | 2.0e-16 / 3.9e-16 | 1.5e-16 / 4.4e-16 |
| VRR_S_K | 4869.4 ± 149.6 | 4277.5 ± 117.5 | 1922.0 ± 18.7 | 1.14 ± 0.05 | **2.53** ± 0.08 | 2.25 | 2.49 | 2.46 | 2.0e-16 / 4.6e-16 | 2.0e-16 / 4.6e-16 |
| VRR_P_S_SAMECENTER | 42.1 ± 4.7 | 43.4 ± 3.9 | 42.2 ± 4.3 | 0.97 ± 0.14 | **1.00** ± 0.15 | 0.97 | 0.95 | 1.01 | 5.9e-17 / 6.9e-17 | 5.9e-17 / 6.9e-17 |
| VRR_S_P_SAMECENTER | 43.9 ± 2.6 | 46.8 ± 3.4 | 45.8 ± 0.7 | 0.94 ± 0.09 | **0.96** ± 0.06 | 0.97 | 0.97 | 0.97 | 5.9e-17 / 6.9e-17 | 5.9e-17 / 6.9e-17 |
| VRR_D_S_SAMECENTER | 61.6 ± 6.3 | 61.5 ± 6.3 | 63.1 ± 6.9 | 1.00 ± 0.14 | **0.98** ± 0.15 | 1.02 | 0.86 | 0.93 | 1.1e-16 / 9.5e-17 | 1.1e-16 / 9.5e-17 |
| VRR_P_P_SAMECENTER | 75.8 ± 3.6 | 74.1 ± 9.2 | 74.7 ± 3.6 | 1.02 ± 0.14 | **1.02** ± 0.07 | 1.04 | 0.98 | 0.82 | 1.1e-16 / 9.5e-17 | 1.1e-16 / 9.5e-17 |
| VRR_S_D_SAMECENTER | 64.4 ± 7.2 | 63.3 ± 6.8 | 63.1 ± 7.2 | 1.02 ± 0.16 | **1.02** ± 0.16 | 1.01 | 1.02 | 0.99 | 1.1e-16 / 9.5e-17 | 1.1e-16 / 9.5e-17 |
| VRR_D_P_SAMECENTER | 108.1 ± 6.4 | 103.4 ± 12.8 | 104.8 ± 12.6 | 1.05 ± 0.14 | **1.03** ± 0.14 | 1.04 | 0.99 | 0.92 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| VRR_F_S_SAMECENTER | 94.2 ± 6.3 | 83.5 ± 11.7 | 82.3 ± 14.3 | 1.13 ± 0.18 | **1.15** ± 0.21 | 1.18 | 1.11 | 0.87 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| VRR_P_D_SAMECENTER | 104.4 ± 10.0 | 105.6 ± 10.3 | 104.0 ± 10.4 | 0.99 ± 0.14 | **1.00** ± 0.14 | 0.99 | 0.97 | 0.64 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| VRR_S_F_SAMECENTER | 89.9 ± 4.9 | 80.3 ± 9.7 | 68.5 ± 1.9 | 1.12 ± 0.15 | **1.31** ± 0.08 | 1.26 | 1.26 | 0.99 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| VRR_D_D_SAMECENTER | 210.0 ± 6.3 | 204.3 ± 3.6 | 202.8 ± 6.5 | 1.03 ± 0.04 | **1.04** ± 0.05 | 1.02 | 1.00 | 0.96 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_F_P_SAMECENTER | 168.9 ± 6.6 | 178.1 ± 12.3 | 164.1 ± 5.8 | 0.95 ± 0.08 | **1.03** ± 0.05 | 1.03 | 0.98 | 0.95 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_G_S_SAMECENTER | 112.2 ± 22.6 | 108.2 ± 11.5 | 108.5 ± 11.5 | 1.04 ± 0.24 | **1.03** ± 0.24 | 1.02 | 1.03 | 0.66 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_P_F_SAMECENTER | 171.9 ± 7.0 | 166.6 ± 7.6 | 175.0 ± 10.3 | 1.03 ± 0.06 | **0.98** ± 0.07 | 1.03 | 1.03 | 0.94 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_S_G_SAMECENTER | 109.0 ± 4.7 | 109.6 ± 5.6 | 109.0 ± 11.0 | 1.00 ± 0.07 | **1.00** ± 0.11 | 1.02 | 0.97 | 0.61 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_D_F_SAMECENTER | 966.9 ± 7.4 | 956.2 ± 15.3 | 941.6 ± 18.7 | 1.01 ± 0.02 | **1.03** ± 0.02 | 1.01 | 1.02 | 1.03 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_F_D_SAMECENTER | 954.4 ± 28.9 | 946.5 ± 9.4 | 940.1 ± 28.1 | 1.01 ± 0.03 | **1.02** ± 0.04 | 1.02 | 1.04 | 1.01 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_G_P_SAMECENTER | 370.9 ± 7.8 | 375.0 ± 5.0 | 393.1 ± 26.5 | 0.99 ± 0.02 | **0.94** ± 0.07 | 0.96 | 0.94 | 0.94 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_H_S_SAMECENTER | 208.9 ± 32.8 | 195.1 ± 31.9 | 184.7 ± 24.9 | 1.07 ± 0.24 | **1.13** ± 0.23 | 1.07 | 1.06 | 0.85 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_P_G_SAMECENTER | 381.2 ± 12.9 | 369.3 ± 6.3 | 373.4 ± 20.8 | 1.03 ± 0.04 | **1.02** ± 0.07 | 1.02 | 1.01 | 1.00 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_S_H_SAMECENTER | 210.2 ± 34.5 | 186.3 ± 21.7 | 185.5 ± 18.4 | 1.13 ± 0.23 | **1.13** ± 0.22 | 1.15 | 1.14 | 0.83 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_D_G_SAMECENTER | 2144.0 ± 35.6 | 2136.7 ± 30.2 | 2205.8 ± 30.8 | 1.00 ± 0.02 | **0.97** ± 0.02 | 0.99 | 0.98 | 0.97 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_F_F_SAMECENTER | 2564.3 ± 82.1 | 2555.3 ± 56.2 | 2705.1 ± 54.6 | 1.00 ± 0.04 | **0.95** ± 0.04 | 1.01 | 0.95 | 0.94 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_G_D_SAMECENTER | 2132.0 ± 15.4 | 2122.5 ± 26.3 | 2198.4 ± 20.2 | 1.00 ± 0.01 | **0.97** ± 0.01 | 1.01 | 0.96 | 0.97 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_H_P_SAMECENTER | 1176.3 ± 65.3 | 1138.2 ± 25.0 | 1111.6 ± 19.8 | 1.03 ± 0.06 | **1.06** ± 0.06 | 1.06 | 1.04 | 1.04 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_I_S_SAMECENTER | 345.8 ± 5.4 | 341.7 ± 7.6 | 333.9 ± 3.6 | 1.01 ± 0.03 | **1.04** ± 0.02 | 1.02 | 1.01 | 1.03 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_P_H_SAMECENTER | 1141.6 ± 9.2 | 1129.5 ± 17.0 | 1128.0 ± 17.4 | 1.01 ± 0.02 | **1.01** ± 0.02 | 1.02 | 1.01 | 1.00 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_S_I_SAMECENTER | 354.8 ± 24.4 | 354.5 ± 24.8 | 346.2 ± 30.1 | 1.00 ± 0.10 | **1.02** ± 0.11 | 1.03 | 1.00 | 1.01 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_D_H_SAMECENTER | 3632.2 ± 74.3 | 3643.4 ± 44.0 | 4115.6 ± 102.8 | 1.00 ± 0.02 | **0.88** ± 0.03 | 1.00 | 0.89 | 0.87 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_F_G_SAMECENTER | 4720.8 ± 134.5 | 4556.4 ± 97.9 | 4921.9 ± 186.4 | 1.04 ± 0.04 | **0.96** ± 0.05 | 1.02 | 0.96 | 0.93 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_G_F_SAMECENTER | 4486.6 ± 89.8 | 4662.0 ± 286.4 | 4840.2 ± 92.8 | 0.96 ± 0.06 | **0.93** ± 0.03 | 0.96 | 0.93 | 0.93 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_H_D_SAMECENTER | 3741.8 ± 152.6 | 3768.9 ± 338.7 | 3839.7 ± 100.3 | 0.99 ± 0.10 | **0.97** ± 0.05 | 1.03 | 0.98 | 0.96 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_I_P_SAMECENTER | 2040.1 ± 25.5 | 2056.9 ± 37.8 | 1875.7 ± 88.2 | 0.99 ± 0.02 | **1.09** ± 0.05 | 1.02 | 1.11 | 1.07 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_J_S_SAMECENTER | 870.3 ± 88.4 | 901.2 ± 81.2 | 657.8 ± 52.1 | 0.97 ± 0.13 | **1.32** ± 0.17 | 0.97 | 1.24 | 1.29 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| VRR_P_I_SAMECENTER | 2036.5 ± 18.0 | 2135.1 ± 277.8 | 2043.6 ± 26.7 | 0.95 ± 0.12 | **1.00** ± 0.02 | 0.99 | 1.00 | 0.97 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_S_J_SAMECENTER | 851.5 ± 62.7 | 901.4 ± 67.3 | 655.9 ± 66.0 | 0.94 ± 0.10 | **1.30** ± 0.16 | 0.95 | 1.24 | 1.30 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| VRR_D_I_SAMECENTER | 6060.2 ± 262.0 | 5971.7 ± 173.5 | 6093.9 ± 65.6 | 1.01 ± 0.05 | **0.99** ± 0.04 | 1.01 | 1.00 | 0.98 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_F_H_SAMECENTER | 7906.4 ± 231.3 | 7897.5 ± 88.3 | 8749.6 ± 48.0 | 1.00 ± 0.03 | **0.90** ± 0.03 | 1.02 | 0.90 | 0.90 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_G_G_SAMECENTER | 8452.7 ± 203.6 | 8608.0 ± 263.6 | 8423.1 ± 185.1 | 0.98 ± 0.04 | **1.00** ± 0.03 | 1.00 | 1.00 | 0.99 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_H_F_SAMECENTER | 7940.2 ± 426.4 | 7916.8 ± 157.8 | 7468.7 ± 119.9 | 1.00 ± 0.06 | **1.06** ± 0.06 | 1.00 | 1.06 | 1.04 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_I_D_SAMECENTER | 6061.4 ± 134.6 | 6027.2 ± 115.7 | 5723.0 ± 122.4 | 1.01 ± 0.03 | **1.06** ± 0.03 | 0.98 | 1.05 | 1.04 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_J_P_SAMECENTER | 3552.1 ± 109.2 | 3630.5 ± 90.7 | 3238.1 ± 114.2 | 0.98 ± 0.04 | **1.10** ± 0.05 | 0.97 | 1.10 | 1.08 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_K_S_SAMECENTER | 1393.7 ± 4.1 | 1396.6 ± 14.5 | 933.2 ± 45.1 | 1.00 ± 0.01 | **1.49** ± 0.07 | 1.30 | 1.44 | 1.45 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 3.3e-16 |
| VRR_P_J_SAMECENTER | 3477.9 ± 59.3 | 3476.4 ± 67.7 | 3255.7 ± 61.5 | 1.00 ± 0.03 | **1.07** ± 0.03 | 1.00 | 1.06 | 1.03 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_S_K_SAMECENTER | 1378.2 ± 9.4 | 1372.2 ± 9.4 | 942.4 ± 35.8 | 1.00 ± 0.01 | **1.46** ± 0.06 | 1.29 | 1.41 | 1.44 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 3.3e-16 |
| HRR_P_P | 126.1 ± 6.7 | 116.3 ± 7.6 | 116.7 ± 3.8 | 1.08 ± 0.09 | **1.08** ± 0.07 | 1.13 | 1.11 | 1.09 | 1.1e-16 / 1.1e-16 | 1.1e-16 / 1.1e-16 |
| HRR_D_P | 273.3 ± 4.1 | 290.7 ± 3.6 | 244.9 ± 1.3 | 0.94 ± 0.02 | **1.12** ± 0.02 | 1.00 | 1.00 | 1.12 | 1.4e-16 / 3.0e-16 | 1.2e-16 / 3.0e-16 |
| HRR_P_D | 281.9 ± 1.9 | 276.3 ± 3.2 | 246.6 ± 1.6 | 1.02 ± 0.01 | **1.14** ± 0.01 | 1.07 | 1.06 | 1.14 | 1.0e-16 / 6.8e-16 | 1.8e-16 / 5.5e-16 |
| HRR_D_D | 1200.8 ± 40.8 | 904.6 ± 18.0 | 650.8 ± 34.7 | 1.33 ± 0.05 | **1.85** ± 0.12 | 1.49 | 1.43 | 1.87 | 2.0e-16 / 5.1e-16 | 2.0e-16 / 2.5e-16 |
| HRR_F_P | 710.8 ± 22.2 | 685.3 ± 3.5 | 496.5 ± 11.2 | 1.04 ± 0.03 | **1.43** ± 0.06 | 1.15 | 1.13 | 1.47 | 1.2e-16 / 1.8e-16 | 2.0e-16 / 1.6e-16 |
| HRR_P_F | 727.8 ± 42.8 | 706.4 ± 2.9 | 516.4 ± 22.5 | 1.03 ± 0.06 | **1.41** ± 0.10 | 1.18 | 1.17 | 1.46 | 2.1e-16 / 1.3e-15 | 2.1e-16 / 6.1e-16 |
| HRR_D_F | 2224.0 ± 43.7 | 2325.5 ± 8.3 | 1660.3 ± 60.7 | 0.96 ± 0.02 | **1.34** ± 0.06 | 1.07 | 1.07 | 1.34 | 2.1e-16 / 4.0e-15 | 1.9e-16 / 2.1e-15 |
| HRR_F_D | 2271.6 ± 50.3 | 2275.6 ± 20.3 | 1601.7 ± 71.4 | 1.00 ± 0.02 | **1.42** ± 0.07 | 1.13 | 1.10 | 1.40 | 1.7e-16 / 3.0e-16 | 1.7e-16 / 2.9e-16 |
| HRR_G_P | 1556.1 ± 72.7 | 1544.8 ± 45.4 | 1012.5 ± 46.5 | 1.01 ± 0.06 | **1.54** ± 0.10 | 1.28 | 1.27 | 1.51 | 1.6e-16 / 2.1e-16 | 1.4e-16 / 1.9e-16 |
| HRR_P_G | 1561.9 ± 30.7 | 1583.2 ± 6.8 | 1085.9 ± 72.0 | 0.99 ± 0.02 | **1.44** ± 0.10 | 1.23 | 1.24 | 1.41 | 2.4e-16 / 1.2e-15 | 1.7e-16 / 6.3e-16 |
| HRR_D_G | 4618.4 ± 46.9 | 4860.9 ± 58.4 | 3535.5 ± 64.7 | 0.95 ± 0.01 | **1.31** ± 0.03 | 1.01 | 1.23 | 1.29 | 1.7e-16 / 4.2e-15 | 2.4e-16 / 2.0e-15 |
| HRR_F_F | 5682.0 ± 105.5 | 6028.5 ± 81.3 | 4163.0 ± 112.1 | 0.94 ± 0.02 | **1.36** ± 0.04 | 0.96 | 1.16 | 1.36 | 1.3e-16 / 4.7e-16 | 1.3e-16 / 4.5e-16 |
| HRR_G_D | 4536.1 ± 51.2 | 4683.2 ± 169.8 | 3392.2 ± 25.6 | 0.97 ± 0.04 | **1.34** ± 0.02 | 1.09 | 1.26 | 1.32 | 1.5e-16 / 3.7e-16 | 1.5e-16 / 3.1e-16 |
| HRR_H_P | 2858.6 ± 68.3 | 2963.6 ± 48.6 | 1979.0 ± 51.7 | 0.96 ± 0.03 | **1.44** ± 0.05 | 1.23 | 1.24 | 1.42 | 2.0e-16 / 3.3e-16 | 1.7e-16 / 3.3e-16 |
| HRR_P_H | 3087.4 ± 28.9 | 3120.5 ± 61.7 | 1980.3 ± 103.5 | 0.99 ± 0.02 | **1.56** ± 0.08 | 1.24 | 1.28 | 1.55 | 1.8e-16 / 1.2e-15 | 1.7e-16 / 9.3e-16 |
| HRR_D_H | 8203.2 ± 99.0 | 8508.8 ± 140.0 | 5219.5 ± 199.7 | 0.96 ± 0.02 | **1.57** ± 0.06 | 1.07 | 1.22 | 1.56 | 1.7e-16 / 4.4e-15 | 1.9e-16 / 3.9e-15 |
| HRR_F_G | 14402.3 ± 291.5 | 11987.0 ± 271.2 | 7184.8 ± 223.2 | 1.20 ± 0.04 | **2.00** ± 0.07 | 1.29 | 1.53 | 1.93 | 2.3e-16 / 1.3e-14 | 2.4e-16 / 1.1e-14 |
| HRR_G_F | 15002.8 ± 213.2 | 11292.6 ± 209.7 | 6684.9 ± 238.8 | 1.33 ± 0.03 | **2.24** ± 0.09 | 1.38 | 1.66 | 2.19 | 4.4e-16 / 5.8e-16 | 2.7e-16 / 4.4e-16 |
| HRR_H_D | 8265.0 ± 61.5 | 8598.2 ± 233.0 | 5246.1 ± 168.2 | 0.96 ± 0.03 | **1.58** ± 0.05 | 1.04 | 1.23 | 1.53 | 2.5e-16 / 4.0e-16 | 2.5e-16 / 2.7e-16 |
| HRR_I_P | 4901.6 ± 31.1 | 5278.7 ± 259.1 | 3291.2 ± 168.8 | 0.93 ± 0.05 | **1.49** ± 0.08 | 1.20 | 1.45 | 1.44 | 2.9e-16 / 3.2e-16 | 1.7e-16 / 4.0e-16 |
| HRR_P_I | 5420.4 ± 52.4 | 5493.7 ± 25.5 | 2879.6 ± 86.8 | 0.99 ± 0.01 | **1.88** ± 0.06 | 1.20 | 1.44 | 1.87 | 1.5e-16 / 1.2e-15 | 2.0e-16 / 1.2e-15 |
| HRR_D_I | 18034.1 ± 209.1 | 15270.3 ± 241.0 | 8139.0 ± 173.6 | 1.18 ± 0.02 | **2.22** ± 0.05 | 1.38 | 1.61 | 2.20 | 2.1e-16 / 3.9e-15 | 1.9e-16 / 4.1e-15 |
| HRR_F_H | 22548.7 ± 693.7 | 18486.3 ± 444.0 | 11701.3 ± 299.1 | 1.22 ± 0.05 | **1.93** ± 0.08 | 1.38 | 1.60 | 1.93 | 3.0e-16 / 1.6e-14 | 3.2e-16 / 2.2e-14 |
| HRR_G_G | 24861.4 ± 274.5 | 21360.2 ± 559.3 | 14308.2 ± 129.7 | 1.16 ± 0.03 | **1.74** ± 0.02 | 1.34 | 1.60 | 1.70 | 1.9e-16 / 9.4e-16 | 2.8e-16 / 9.6e-16 |
| HRR_H_F | 22887.0 ± 342.3 | 18881.4 ± 171.6 | 13546.6 ± 2723.3 | 1.21 ± 0.02 | **1.69** ± 0.34 | 1.40 | 1.64 | 1.86 | 1.6e-16 / 5.7e-16 | 2.3e-16 / 6.0e-16 |
| HRR_I_D | 18362.7 ± 281.3 | 14049.0 ± 248.3 | 8576.4 ± 225.5 | 1.31 ± 0.03 | **2.14** ± 0.07 | 1.46 | 1.70 | 2.17 | 2.1e-16 / 4.5e-16 | 2.3e-16 / 4.6e-16 |
| HRR_J_P | 7959.1 ± 153.7 | 7826.6 ± 76.0 | 4873.9 ± 193.0 | 1.02 ± 0.02 | **1.63** ± 0.07 | 1.19 | 1.40 | 1.63 | 2.8e-16 / 3.1e-16 | 2.0e-16 / 3.1e-16 |
| HRR_P_J | 8341.1 ± 79.7 | 8875.8 ± 134.3 | 4476.7 ± 86.0 | 0.94 ± 0.02 | **1.86** ± 0.04 | 1.20 | 1.43 | 1.84 | 2.1e-16 / 7.8e-16 | 2.0e-16 / 1.1e-15 |
| HRR_P_P_SAMECENTER | 101.2 ± 5.5 | 103.5 ± 2.9 | 105.4 ± 4.2 | 0.98 ± 0.06 | **0.96** ± 0.06 | 0.97 | 0.97 | 0.90 | 1.1e-16 / 9.5e-17 | 1.1e-16 / 8.2e-17 |
| HRR_D_P_SAMECENTER | 189.2 ± 5.1 | 164.4 ± 7.1 | 155.7 ± 6.6 | 1.15 ± 0.06 | **1.21** ± 0.06 | 1.11 | 1.13 | 1.20 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| HRR_P_D_SAMECENTER | 190.6 ± 5.8 | 165.6 ± 5.0 | 164.6 ± 4.1 | 1.15 ± 0.05 | **1.16** ± 0.05 | 1.14 | 1.14 | 1.17 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| HRR_D_D_SAMECENTER | 380.9 ± 9.2 | 377.7 ± 5.2 | 348.9 ± 31.5 | 1.01 ± 0.03 | **1.09** ± 0.10 | 1.00 | 0.97 | 1.03 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| HRR_F_P_SAMECENTER | 295.7 ± 2.8 | 292.6 ± 3.4 | 270.1 ± 3.7 | 1.01 ± 0.02 | **1.09** ± 0.02 | 1.00 | 0.90 | 1.06 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| HRR_P_F_SAMECENTER | 300.8 ± 15.2 | 293.3 ± 3.1 | 266.2 ± 3.0 | 1.03 ± 0.05 | **1.13** ± 0.06 | 0.98 | 0.99 | 1.08 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| HRR_D_F_SAMECENTER | 1133.3 ± 13.7 | 1120.6 ± 19.8 | 1175.8 ± 61.4 | 1.01 ± 0.02 | **0.96** ± 0.05 | 1.01 | 0.99 | 0.96 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| HRR_F_D_SAMECENTER | 1145.7 ± 23.4 | 1113.4 ± 18.5 | 1171.5 ± 58.2 | 1.03 ± 0.03 | **0.98** ± 0.05 | 1.01 | 1.02 | 0.99 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| HRR_G_P_SAMECENTER | 682.5 ± 25.3 | 693.7 ± 11.0 | 612.4 ± 69.6 | 0.98 ± 0.04 | **1.11** ± 0.13 | 1.01 | 0.98 | 1.10 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| HRR_P_G_SAMECENTER | 693.6 ± 16.8 | 684.3 ± 13.9 | 586.9 ± 16.6 | 1.01 ± 0.03 | **1.18** ± 0.04 | 1.03 | 1.01 | 1.15 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| HRR_D_G_SAMECENTER | 2409.7 ± 12.6 | 2340.6 ± 22.1 | 2356.4 ± 49.9 | 1.03 ± 0.01 | **1.02** ± 0.02 | 1.06 | 1.03 | 0.99 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_F_F_SAMECENTER | 2850.8 ± 18.6 | 2776.7 ± 75.5 | 2780.1 ± 85.5 | 1.03 ± 0.03 | **1.03** ± 0.03 | 1.07 | 1.04 | 1.02 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_G_D_SAMECENTER | 2330.5 ± 16.7 | 2297.8 ± 25.3 | 2414.1 ± 119.9 | 1.01 ± 0.01 | **0.97** ± 0.05 | 1.01 | 1.01 | 0.97 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_H_P_SAMECENTER | 1445.6 ± 6.0 | 1400.5 ± 12.9 | 1395.3 ± 59.4 | 1.03 ± 0.01 | **1.04** ± 0.04 | 1.01 | 1.05 | 1.03 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_P_H_SAMECENTER | 1476.0 ± 13.0 | 1507.3 ± 151.4 | 1466.2 ± 77.4 | 0.98 ± 0.10 | **1.01** ± 0.05 | 1.03 | 1.04 | 0.98 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_D_H_SAMECENTER | 4414.8 ± 88.7 | 4361.2 ± 112.4 | 4129.7 ± 78.1 | 1.01 ± 0.03 | **1.07** ± 0.03 | 1.03 | 1.05 | 1.05 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_F_G_SAMECENTER | 5368.5 ± 61.2 | 5232.1 ± 110.9 | 5095.4 ± 220.6 | 1.03 ± 0.02 | **1.05** ± 0.05 | 1.03 | 1.03 | 1.04 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_G_F_SAMECENTER | 5290.4 ± 86.2 | 5140.9 ± 117.2 | 5070.5 ± 154.2 | 1.03 ± 0.03 | **1.04** ± 0.04 | 1.01 | 1.03 | 1.03 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_H_D_SAMECENTER | 4450.1 ± 54.3 | 4266.5 ± 101.3 | 4073.9 ± 132.1 | 1.04 ± 0.03 | **1.09** ± 0.04 | 1.04 | 1.04 | 1.07 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_I_P_SAMECENTER | 2721.3 ± 83.9 | 2660.3 ± 68.7 | 2320.3 ± 58.2 | 1.02 ± 0.04 | **1.17** ± 0.05 | 1.04 | 1.09 | 1.13 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_P_I_SAMECENTER | 2773.6 ± 79.1 | 2699.5 ± 46.1 | 2378.6 ± 77.0 | 1.03 ± 0.03 | **1.17** ± 0.05 | 1.02 | 1.06 | 1.13 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_D_I_SAMECENTER | 6818.2 ± 102.9 | 6741.2 ± 187.1 | 6145.5 ± 198.8 | 1.01 ± 0.03 | **1.11** ± 0.04 | 1.03 | 1.08 | 1.10 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_F_H_SAMECENTER | 7487.6 ± 217.3 | 8807.3 ± 424.1 | 7841.5 ± 140.0 | 0.85 ± 0.05 | **0.95** ± 0.03 | 0.92 | 0.96 | 0.94 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_G_G_SAMECENTER | 8386.8 ± 453.4 | 9118.9 ± 465.7 | 8655.7 ± 553.9 | 0.92 ± 0.07 | **0.97** ± 0.08 | 0.98 | 1.02 | 0.96 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_H_F_SAMECENTER | 7503.6 ± 159.1 | 8440.2 ± 266.4 | 8191.3 ± 542.8 | 0.89 ± 0.03 | **0.92** ± 0.06 | 0.95 | 0.99 | 0.90 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_I_D_SAMECENTER | 6731.4 ± 44.0 | 6612.6 ± 208.1 | 6153.9 ± 89.7 | 1.02 ± 0.03 | **1.09** ± 0.02 | 1.04 | 1.10 | 1.08 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_J_P_SAMECENTER | 4215.5 ± 48.5 | 4271.1 ± 160.0 | 3577.6 ± 118.8 | 0.99 ± 0.04 | **1.18** ± 0.04 | 1.08 | 1.15 | 1.14 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_P_J_SAMECENTER | 4324.0 ± 10.7 | 4210.7 ± 183.4 | 3755.3 ± 108.9 | 1.03 ± 0.04 | **1.15** ± 0.03 | 1.08 | 1.18 | 1.13 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |

#### GCC 15.2.1, double, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 104.1 ± 8.6 | 97.4 ± 7.0 | 99.3 ± 5.9 | 1.07 ± 0.12 | **1.05** ± 0.11 | 1.06 | 1.07 | 1.00 | 1.3e-16 / 9.2e-17 | 1.3e-16 / 9.2e-17 |
| VRR_S_P | 111.3 ± 1.4 | 103.6 ± 1.2 | 104.2 ± 1.4 | 1.08 ± 0.02 | **1.07** ± 0.02 | 1.05 | 1.07 | 1.00 | 1.3e-16 / 1.9e-16 | 1.3e-16 / 1.9e-16 |
| VRR_D_S | 140.1 ± 12.8 | 135.1 ± 11.8 | 133.7 ± 12.0 | 1.04 ± 0.13 | **1.05** ± 0.13 | 1.04 | 1.00 | 0.93 | 2.9e-16 / 1.3e-16 | 2.9e-16 / 1.5e-16 |
| VRR_P_P | 206.9 ± 20.3 | 165.3 ± 13.3 | 166.6 ± 13.8 | 1.25 ± 0.16 | **1.24** ± 0.16 | 1.26 | 1.25 | 1.08 | 1.3e-16 / 2.3e-16 | 1.7e-16 / 2.5e-16 |
| VRR_S_D | 140.9 ± 13.2 | 138.4 ± 12.7 | 134.8 ± 13.4 | 1.02 ± 0.13 | **1.05** ± 0.14 | 1.04 | 1.03 | 0.91 | 1.8e-16 / 2.0e-16 | 1.8e-16 / 2.0e-16 |
| VRR_D_P | 612.5 ± 16.0 | 422.3 ± 19.1 | 403.9 ± 18.6 | 1.45 ± 0.08 | **1.52** ± 0.08 | 1.51 | 1.47 | 1.34 | 1.2e-16 / 2.9e-16 | 1.9e-16 / 3.0e-16 |
| VRR_F_S | 317.6 ± 10.4 | 314.0 ± 3.7 | 273.5 ± 1.9 | 1.01 ± 0.04 | **1.16** ± 0.04 | 1.16 | 1.17 | 1.17 | 2.6e-16 / 1.6e-16 | 2.6e-16 / 1.6e-16 |
| VRR_P_D | 574.3 ± 33.2 | 425.7 ± 18.2 | 428.9 ± 15.8 | 1.35 ± 0.10 | **1.34** ± 0.09 | 1.35 | 1.34 | 1.29 | 2.1e-16 / 3.0e-16 | 1.2e-16 / 2.6e-16 |
| VRR_S_F | 310.4 ± 2.1 | 317.1 ± 2.5 | 273.0 ± 1.3 | 0.98 ± 0.01 | **1.14** ± 0.01 | 1.13 | 1.14 | 1.13 | 1.5e-16 / 2.8e-16 | 1.5e-16 / 2.8e-16 |
| VRR_D_D | 2508.2 ± 113.7 | 1789.8 ± 41.1 | 1177.4 ± 44.5 | 1.40 ± 0.07 | **2.13** ± 0.13 | 1.86 | 2.08 | 2.13 | 1.6e-16 / 3.2e-16 | 1.6e-16 / 3.8e-16 |
| VRR_F_P | 2058.8 ± 119.8 | 1005.0 ± 10.2 | 791.2 ± 19.2 | 2.05 ± 0.12 | **2.60** ± 0.16 | 2.43 | 2.56 | 2.59 | 1.2e-16 / 3.0e-16 | 1.2e-16 / 3.1e-16 |
| VRR_G_S | 707.4 ± 14.0 | 739.1 ± 12.3 | 570.1 ± 9.1 | 0.96 ± 0.02 | **1.24** ± 0.03 | 1.27 | 1.24 | 1.22 | 1.3e-16 / 2.0e-16 | 1.8e-16 / 2.4e-16 |
| VRR_P_F | 1736.8 ± 102.1 | 1039.3 ± 9.4 | 891.3 ± 36.5 | 1.67 ± 0.10 | **1.95** ± 0.14 | 1.67 | 1.92 | 1.95 | 1.7e-16 / 2.7e-16 | 1.5e-16 / 2.9e-16 |
| VRR_S_G | 705.7 ± 11.2 | 738.6 ± 12.6 | 560.6 ± 5.4 | 0.96 ± 0.02 | **1.26** ± 0.02 | 1.27 | 1.27 | 1.25 | 1.7e-16 / 2.8e-16 | 2.4e-16 / 3.1e-16 |
| VRR_D_F | 6022.6 ± 73.8 | 4041.2 ± 82.5 | 2889.8 ± 30.7 | 1.49 ± 0.04 | **2.08** ± 0.03 | 1.79 | 2.00 | 2.06 | 1.5e-16 / 4.0e-16 | 1.3e-16 / 7.5e-16 |
| VRR_F_D | 6416.4 ± 176.0 | 4128.0 ± 212.2 | 2399.1 ± 90.7 | 1.55 ± 0.09 | **2.67** ± 0.12 | 2.08 | 2.64 | 2.68 | 1.9e-16 / 4.0e-16 | 2.8e-16 / 5.8e-16 |
| VRR_G_P | 5115.8 ± 68.7 | 2370.0 ± 62.9 | 1480.2 ± 16.5 | 2.16 ± 0.06 | **3.46** ± 0.06 | 2.89 | 3.40 | 3.45 | 2.3e-16 / 2.8e-16 | 2.0e-16 / 4.0e-16 |
| VRR_H_S | 1518.1 ± 14.7 | 1554.6 ± 15.7 | 1079.5 ± 29.8 | 0.98 ± 0.01 | **1.41** ± 0.04 | 1.41 | 1.40 | 1.37 | 2.6e-16 / 2.9e-16 | 1.6e-16 / 3.6e-16 |
| VRR_P_G | 3983.3 ± 116.8 | 2475.5 ± 31.1 | 2001.9 ± 57.5 | 1.61 ± 0.05 | **1.99** ± 0.08 | 1.80 | 1.97 | 1.98 | 1.5e-16 / 2.9e-16 | 1.1e-16 / 3.8e-16 |
| VRR_S_H | 1533.6 ± 48.1 | 1538.6 ± 25.3 | 1063.8 ± 10.6 | 1.00 ± 0.04 | **1.44** ± 0.05 | 1.45 | 1.44 | 1.43 | 1.5e-16 / 4.0e-16 | 1.5e-16 / 3.9e-16 |
| VRR_D_G | 11966.1 ± 301.7 | 7928.6 ± 86.4 | 5972.2 ± 30.0 | 1.51 ± 0.04 | **2.00** ± 0.05 | 1.76 | 1.98 | 2.00 | 1.8e-16 / 5.0e-16 | 1.7e-16 / 8.3e-16 |
| VRR_F_F | 17257.2 ± 1632.8 | 10927.3 ± 68.5 | 5630.0 ± 37.6 | 1.58 ± 0.15 | **3.07** ± 0.29 | 2.37 | 3.00 | 3.05 | 2.1e-16 / 5.4e-16 | 1.4e-16 / 1.0e-15 |
| VRR_G_D | 15107.7 ± 915.8 | 7946.7 ± 282.2 | 4249.5 ± 53.0 | 1.90 ± 0.13 | **3.56** ± 0.22 | 2.50 | 3.46 | 3.54 | 1.9e-16 / 4.0e-16 | 1.6e-16 / 7.8e-16 |
| VRR_H_P | 9930.3 ± 200.2 | 4663.6 ± 63.2 | 2572.0 ± 81.7 | 2.13 ± 0.05 | **3.86** ± 0.15 | 2.73 | 3.75 | 3.87 | 1.9e-16 / 3.8e-16 | 1.6e-16 / 4.4e-16 |
| VRR_I_S | 3065.4 ± 68.6 | 2981.0 ± 54.1 | 1705.8 ± 19.8 | 1.03 ± 0.03 | **1.80** ± 0.05 | 1.64 | 1.79 | 1.80 | 2.2e-16 / 2.3e-16 | 1.7e-16 / 3.6e-16 |
| VRR_P_H | 7357.3 ± 179.3 | 4860.7 ± 42.5 | 3508.1 ± 140.8 | 1.51 ± 0.04 | **2.10** ± 0.10 | 1.74 | 2.05 | 2.10 | 2.0e-16 / 3.8e-16 | 1.6e-16 / 3.1e-16 |
| VRR_S_I | 3081.1 ± 64.8 | 3698.3 ± 1612.8 | 1713.8 ± 31.0 | 0.83 ± 0.36 | **1.80** ± 0.05 | 1.64 | 1.78 | 1.80 | 1.7e-16 / 3.8e-16 | 1.7e-16 / 3.8e-16 |
| VRR_D_H | 27167.5 ± 490.9 | 13062.4 ± 421.3 | 10451.7 ± 759.2 | 2.08 ± 0.08 | **2.60** ± 0.19 | 2.18 | 2.66 | 2.68 | 1.5e-16 / 5.7e-16 | 1.5e-16 / 5.5e-16 |
| VRR_F_G | 39308.8 ± 200.5 | 22802.0 ± 86.9 | 10538.0 ± 520.4 | 1.72 ± 0.01 | **3.73** ± 0.19 | 2.93 | 3.79 | 3.80 | 2.1e-16 / 6.7e-16 | 3.5e-16 / 1.2e-15 |
| VRR_G_F | 48596.7 ± 2987.9 | 22694.1 ± 942.0 | 8620.5 ± 79.2 | 2.14 ± 0.16 | **5.64** ± 0.35 | 3.69 | 5.48 | 4.97 | 2.2e-16 / 1.1e-15 | 3.6e-16 / 1.5e-15 |
| VRR_H_D | 40384.4 ± 498.1 | 13148.7 ± 473.5 | 6545.0 ± 85.3 | 3.07 ± 0.12 | **6.17** ± 0.11 | 4.10 | 6.10 | 6.08 | 1.3e-16 / 8.9e-16 | 2.3e-16 / 8.4e-16 |
| VRR_I_P | 24484.3 ± 260.4 | 8602.7 ± 62.3 | 4294.9 ± 67.0 | 2.85 ± 0.04 | **5.70** ± 0.11 | 3.88 | 5.74 | 5.75 | 1.6e-16 / 5.3e-16 | 1.3e-16 / 4.4e-16 |
| VRR_J_S | 5589.9 ± 96.6 | 5485.1 ± 68.4 | 2724.6 ± 42.3 | 1.02 ± 0.02 | **2.05** ± 0.05 | 1.74 | 2.03 | 2.05 | 1.6e-16 / 4.8e-16 | 1.6e-16 / 2.9e-16 |
| VRR_P_I | 12823.7 ± 354.5 | 8537.2 ± 79.2 | 5291.2 ± 115.7 | 1.50 ± 0.04 | **2.42** ± 0.09 | 1.94 | 2.40 | 2.41 | 2.2e-16 / 5.7e-16 | 1.5e-16 / 4.2e-16 |
| VRR_S_J | 5657.8 ± 105.9 | 5485.0 ± 45.5 | 2733.5 ± 36.6 | 1.03 ± 0.02 | **2.07** ± 0.05 | 1.80 | 2.09 | 2.09 | 1.5e-16 / 5.5e-16 | 1.6e-16 / 3.9e-16 |
| VRR_D_I | 50161.2 ± 716.1 | 20586.3 ± 809.1 | 15210.8 ± 937.8 | 2.44 ± 0.10 | **3.30** ± 0.21 | 2.70 | 3.36 | 3.23 | 2.1e-16 / 5.2e-16 | 2.1e-16 / 4.6e-16 |
| VRR_F_H | 76697.7 ± 131.2 | 36362.7 ± 205.2 | 21795.1 ± 1563.8 | 2.11 ± 0.01 | **3.52** ± 0.25 | 2.88 | 3.67 | 3.61 | 4.1e-16 / 6.4e-16 | 2.1e-16 / 1.2e-15 |
| VRR_G_G | 90737.8 ± 592.8 | 60792.9 ± 12041.4 | 20476.6 ± 5712.2 | 1.49 ± 0.30 | **4.43** ± 1.24 | 3.77 | 5.12 | 5.03 | 2.1e-16 / 9.0e-16 | 1.6e-16 / 2.3e-15 |
| VRR_H_F | 87923.1 ± 550.1 | 41787.8 ± 11078.9 | 13085.5 ± 254.3 | 2.10 ± 0.56 | **6.72** ± 0.14 | 4.13 | 6.61 | 6.71 | 3.1e-16 / 1.4e-15 | 2.5e-16 / 2.0e-15 |
| VRR_I_D | 75844.5 ± 790.2 | 20562.2 ± 546.9 | 9316.8 ± 185.9 | 3.69 ± 0.11 | **8.14** ± 0.18 | 4.78 | 7.64 | 7.94 | 2.2e-16 / 1.1e-15 | 2.9e-16 / 1.0e-15 |
| VRR_J_P | 41081.2 ± 119.8 | 14074.2 ± 235.8 | 6461.8 ± 476.1 | 2.92 ± 0.05 | **6.36** ± 0.47 | 4.21 | 6.44 | 6.45 | 2.3e-16 / 6.6e-16 | 1.6e-16 / 7.2e-16 |
| VRR_K_S | 9007.0 ± 272.0 | 9042.2 ± 139.1 | 4285.9 ± 351.1 | 1.00 ± 0.03 | **2.10** ± 0.18 | 1.89 | 2.18 | 2.19 | 1.9e-16 / 3.9e-16 | 1.9e-16 / 3.3e-16 |
| VRR_P_J | 27543.9 ± 535.8 | 13725.2 ± 55.5 | 8111.1 ± 771.6 | 2.01 ± 0.04 | **3.40** ± 0.33 | 2.74 | 3.54 | 3.43 | 2.7e-16 / 5.9e-16 | 2.3e-16 / 4.1e-16 |
| VRR_S_K | 8953.9 ± 371.9 | 8952.9 ± 115.7 | 4118.4 ± 24.0 | 1.00 ± 0.04 | **2.17** ± 0.09 | 1.87 | 2.17 | 2.17 | 1.8e-16 / 4.4e-16 | 3.2e-16 / 3.6e-16 |
| VRR_P_S_SAMECENTER | 87.7 ± 7.9 | 88.1 ± 7.5 | 89.9 ± 6.8 | 1.00 ± 0.12 | **0.98** ± 0.11 | 1.00 | 1.00 | 0.97 | 6.2e-17 / 7.1e-17 | 6.2e-17 / 7.1e-17 |
| VRR_S_P_SAMECENTER | 88.4 ± 8.1 | 88.9 ± 5.9 | 88.8 ± 7.3 | 0.99 ± 0.11 | **1.00** ± 0.12 | 1.00 | 1.00 | 1.00 | 6.2e-17 / 7.1e-17 | 6.2e-17 / 7.1e-17 |
| VRR_D_S_SAMECENTER | 134.8 ± 13.3 | 133.3 ± 12.2 | 133.7 ± 10.6 | 1.01 ± 0.14 | **1.01** ± 0.13 | 1.01 | 1.00 | 0.96 | 1.3e-16 / 1.5e-16 | 1.3e-16 / 1.5e-16 |
| VRR_P_P_SAMECENTER | 155.6 ± 13.2 | 163.2 ± 22.0 | 153.5 ± 11.7 | 0.95 ± 0.15 | **1.01** ± 0.12 | 0.99 | 0.99 | 0.90 | 1.3e-16 / 1.5e-16 | 1.3e-16 / 1.5e-16 |
| VRR_S_D_SAMECENTER | 138.0 ± 10.7 | 139.4 ± 11.0 | 138.1 ± 11.7 | 0.99 ± 0.11 | **1.00** ± 0.12 | 0.99 | 0.99 | 0.98 | 1.3e-16 / 1.5e-16 | 1.3e-16 / 1.5e-16 |
| VRR_D_P_SAMECENTER | 263.0 ± 21.6 | 272.2 ± 28.0 | 307.3 ± 49.3 | 0.97 ± 0.13 | **0.86** ± 0.15 | 0.90 | 0.90 | 0.80 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| VRR_F_S_SAMECENTER | 215.9 ± 8.4 | 208.2 ± 11.0 | 201.6 ± 13.7 | 1.04 ± 0.07 | **1.07** ± 0.08 | 1.06 | 1.06 | 1.00 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| VRR_P_D_SAMECENTER | 255.6 ± 15.6 | 272.9 ± 14.8 | 291.9 ± 14.8 | 0.94 ± 0.08 | **0.88** ± 0.07 | 0.88 | 0.88 | 0.76 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| VRR_S_F_SAMECENTER | 197.8 ± 9.7 | 193.0 ± 12.3 | 180.5 ± 6.9 | 1.02 ± 0.08 | **1.10** ± 0.07 | 1.06 | 1.06 | 1.01 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| VRR_D_D_SAMECENTER | 664.7 ± 25.8 | 661.3 ± 27.9 | 684.1 ± 29.0 | 1.01 ± 0.06 | **0.97** ± 0.06 | 1.00 | 0.98 | 0.90 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_F_P_SAMECENTER | 525.1 ± 30.7 | 511.8 ± 15.7 | 511.4 ± 28.4 | 1.03 ± 0.07 | **1.03** ± 0.08 | 1.06 | 1.04 | 0.92 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_G_S_SAMECENTER | 275.9 ± 27.3 | 271.1 ± 16.6 | 259.0 ± 21.8 | 1.02 ± 0.12 | **1.07** ± 0.14 | 1.04 | 1.03 | 0.79 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_P_F_SAMECENTER | 573.1 ± 56.3 | 577.3 ± 69.4 | 550.0 ± 57.8 | 0.99 ± 0.15 | **1.04** ± 0.15 | 1.03 | 1.05 | 0.94 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_S_G_SAMECENTER | 281.0 ± 20.2 | 281.5 ± 28.6 | 264.5 ± 17.3 | 1.00 ± 0.12 | **1.06** ± 0.10 | 1.03 | 0.95 | 0.80 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_D_F_SAMECENTER | 1897.9 ± 27.4 | 1917.4 ± 21.8 | 1968.1 ± 58.5 | 0.99 ± 0.02 | **0.96** ± 0.03 | 0.98 | 0.96 | 0.96 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_F_D_SAMECENTER | 1882.5 ± 26.4 | 1906.7 ± 27.8 | 1954.4 ± 84.7 | 0.99 ± 0.02 | **0.96** ± 0.04 | 0.98 | 0.98 | 0.96 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_G_P_SAMECENTER | 1039.6 ± 31.3 | 1045.2 ± 40.9 | 1080.7 ± 52.9 | 0.99 ± 0.05 | **0.96** ± 0.06 | 1.01 | 0.98 | 0.96 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_H_S_SAMECENTER | 462.2 ± 56.2 | 452.3 ± 59.6 | 438.8 ± 30.1 | 1.02 ± 0.18 | **1.05** ± 0.15 | 1.02 | 1.00 | 0.88 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_P_G_SAMECENTER | 975.4 ± 37.8 | 998.9 ± 51.8 | 1049.0 ± 77.0 | 0.98 ± 0.06 | **0.93** ± 0.08 | 0.99 | 0.93 | 0.93 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_S_H_SAMECENTER | 457.9 ± 45.3 | 440.7 ± 33.0 | 425.6 ± 32.8 | 1.04 ± 0.13 | **1.08** ± 0.14 | 1.05 | 1.03 | 0.89 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_D_G_SAMECENTER | 4264.6 ± 44.6 | 4212.1 ± 55.8 | 4486.6 ± 28.8 | 1.01 ± 0.02 | **0.95** ± 0.01 | 0.99 | 0.94 | 0.95 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_F_F_SAMECENTER | 5083.6 ± 23.2 | 5105.6 ± 69.5 | 5564.3 ± 111.3 | 1.00 ± 0.01 | **0.91** ± 0.02 | 1.00 | 0.91 | 0.91 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_G_D_SAMECENTER | 4292.6 ± 64.3 | 4311.6 ± 41.6 | 4490.0 ± 44.3 | 1.00 ± 0.02 | **0.96** ± 0.02 | 1.01 | 0.95 | 0.96 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_H_P_SAMECENTER | 2286.6 ± 85.7 | 2301.6 ± 23.3 | 2238.5 ± 61.6 | 0.99 ± 0.04 | **1.02** ± 0.05 | 1.01 | 1.03 | 1.02 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_I_S_SAMECENTER | 810.3 ± 40.6 | 836.1 ± 31.2 | 761.0 ± 33.7 | 0.97 ± 0.06 | **1.06** ± 0.07 | 0.99 | 1.03 | 1.06 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_P_H_SAMECENTER | 2285.1 ± 45.0 | 2315.2 ± 40.3 | 2329.3 ± 40.0 | 0.99 ± 0.03 | **0.98** ± 0.03 | 0.99 | 0.97 | 0.98 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_S_I_SAMECENTER | 790.7 ± 20.9 | 796.9 ± 24.7 | 740.7 ± 35.3 | 0.99 ± 0.04 | **1.07** ± 0.06 | 1.02 | 1.06 | 1.06 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_D_H_SAMECENTER | 6940.2 ± 172.8 | 7091.2 ± 71.2 | 8480.4 ± 163.4 | 0.98 ± 0.03 | **0.82** ± 0.03 | 0.97 | 0.82 | 0.82 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_F_G_SAMECENTER | 9091.4 ± 132.2 | 9246.1 ± 294.4 | 9886.2 ± 298.1 | 0.98 ± 0.03 | **0.92** ± 0.03 | 0.96 | 0.92 | 0.92 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_G_F_SAMECENTER | 8926.7 ± 145.6 | 9208.9 ± 110.8 | 9885.3 ± 135.4 | 0.97 ± 0.02 | **0.90** ± 0.02 | 0.97 | 0.90 | 0.90 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_H_D_SAMECENTER | 6991.8 ± 206.7 | 7166.5 ± 145.4 | 7787.4 ± 162.6 | 0.98 ± 0.03 | **0.90** ± 0.03 | 0.95 | 0.90 | 0.90 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_I_P_SAMECENTER | 3987.7 ± 49.4 | 4041.4 ± 31.7 | 3757.0 ± 59.5 | 0.99 ± 0.01 | **1.06** ± 0.02 | 1.00 | 1.07 | 1.06 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_J_S_SAMECENTER | 1730.0 ± 126.8 | 1754.0 ± 80.6 | 1430.9 ± 60.3 | 0.99 ± 0.09 | **1.21** ± 0.10 | 0.96 | 1.16 | 1.21 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_P_I_SAMECENTER | 3920.5 ± 37.6 | 3945.5 ± 45.2 | 4079.7 ± 74.7 | 0.99 ± 0.01 | **0.96** ± 0.02 | 0.99 | 0.96 | 0.96 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_S_J_SAMECENTER | 1743.0 ± 160.4 | 1773.8 ± 90.8 | 1477.4 ± 145.0 | 0.98 ± 0.10 | **1.18** ± 0.16 | 0.99 | 1.19 | 1.21 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_D_I_SAMECENTER | 11810.6 ± 481.2 | 11899.8 ± 251.9 | 12305.2 ± 70.9 | 0.99 ± 0.05 | **0.96** ± 0.04 | 0.98 | 0.95 | 0.96 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_F_H_SAMECENTER | 15863.4 ± 416.3 | 15753.7 ± 240.5 | 18775.3 ± 379.6 | 1.01 ± 0.03 | **0.84** ± 0.03 | 1.00 | 0.85 | 0.85 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_G_G_SAMECENTER | 16558.5 ± 297.0 | 16730.9 ± 249.9 | 17537.3 ± 250.3 | 0.99 ± 0.02 | **0.94** ± 0.02 | 1.00 | 0.93 | 0.93 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_H_F_SAMECENTER | 15399.5 ± 233.7 | 15469.0 ± 207.9 | 15550.8 ± 179.5 | 1.00 ± 0.02 | **0.99** ± 0.02 | 0.97 | 0.99 | 0.99 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_I_D_SAMECENTER | 11670.3 ± 125.5 | 12075.4 ± 251.8 | 11375.3 ± 226.4 | 0.97 ± 0.02 | **1.03** ± 0.02 | 0.97 | 1.01 | 1.03 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_J_P_SAMECENTER | 7033.6 ± 112.3 | 7080.4 ± 133.6 | 6597.0 ± 393.0 | 0.99 ± 0.02 | **1.07** ± 0.07 | 0.98 | 1.09 | 1.07 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_K_S_SAMECENTER | 3005.0 ± 19.5 | 3034.9 ± 54.0 | 2110.3 ± 34.3 | 0.99 ± 0.02 | **1.42** ± 0.02 | 1.20 | 1.40 | 1.42 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| VRR_P_J_SAMECENTER | 6773.7 ± 147.5 | 6758.0 ± 96.9 | 6470.5 ± 81.2 | 1.00 ± 0.03 | **1.05** ± 0.03 | 1.00 | 1.04 | 1.05 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_S_K_SAMECENTER | 2995.4 ± 91.8 | 3028.1 ± 112.1 | 2121.7 ± 46.2 | 0.99 ± 0.05 | **1.41** ± 0.05 | 1.22 | 1.40 | 1.40 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_P_P | 225.6 ± 14.6 | 201.3 ± 11.3 | 207.9 ± 11.4 | 1.12 ± 0.10 | **1.08** ± 0.09 | 1.15 | 1.14 | 1.07 | 2.1e-16 / 2.5e-16 | 2.9e-16 / 2.5e-16 |
| HRR_D_P | 469.9 ± 16.3 | 466.7 ± 9.4 | 409.7 ± 5.1 | 1.01 ± 0.04 | **1.15** ± 0.04 | 1.07 | 1.06 | 1.12 | 2.3e-16 / 2.7e-16 | 2.3e-16 / 2.3e-16 |
| HRR_P_D | 475.4 ± 14.0 | 446.7 ± 3.3 | 424.7 ± 10.9 | 1.06 ± 0.03 | **1.12** ± 0.04 | 1.11 | 1.10 | 1.14 | 2.0e-16 / 6.2e-16 | 1.9e-16 / 6.2e-16 |
| HRR_D_D | 1925.0 ± 27.6 | 1508.3 ± 31.8 | 1076.4 ± 73.6 | 1.28 ± 0.03 | **1.79** ± 0.13 | 1.48 | 1.43 | 1.79 | 1.6e-16 / 6.2e-16 | 1.6e-16 / 6.0e-16 |
| HRR_F_P | 1255.8 ± 57.2 | 1115.6 ± 6.2 | 824.6 ± 15.0 | 1.13 ± 0.05 | **1.52** ± 0.07 | 1.31 | 1.29 | 1.52 | 1.6e-16 / 3.9e-16 | 1.5e-16 / 4.4e-16 |
| HRR_P_F | 1206.9 ± 19.8 | 1128.9 ± 27.8 | 833.0 ± 28.4 | 1.07 ± 0.03 | **1.45** ± 0.05 | 1.28 | 1.26 | 1.45 | 2.3e-16 / 4.8e-16 | 2.5e-16 / 5.3e-16 |
| HRR_D_F | 3508.1 ± 123.6 | 3607.0 ± 70.8 | 2355.7 ± 89.9 | 0.97 ± 0.04 | **1.49** ± 0.08 | 1.15 | 1.18 | 1.44 | 3.0e-16 / 1.1e-15 | 1.7e-16 / 1.0e-15 |
| HRR_F_D | 3558.9 ± 82.2 | 3541.2 ± 49.5 | 2282.5 ± 81.7 | 1.00 ± 0.03 | **1.56** ± 0.07 | 1.17 | 1.20 | 1.55 | 1.7e-16 / 7.6e-16 | 1.7e-16 / 6.3e-16 |
| HRR_G_P | 2586.2 ± 72.9 | 2635.6 ± 39.7 | 1621.1 ± 34.0 | 0.98 ± 0.03 | **1.60** ± 0.06 | 1.27 | 1.34 | 1.59 | 2.3e-16 / 6.1e-16 | 2.3e-16 / 4.4e-16 |
| HRR_P_G | 2574.9 ± 61.6 | 2659.6 ± 30.3 | 1689.1 ± 75.9 | 0.97 ± 0.03 | **1.52** ± 0.08 | 1.25 | 1.31 | 1.52 | 2.2e-16 / 6.8e-16 | 2.2e-16 / 5.8e-16 |
| HRR_D_G | 6855.5 ± 65.0 | 7078.6 ± 43.5 | 4549.5 ± 74.8 | 0.97 ± 0.01 | **1.51** ± 0.03 | 1.11 | 1.34 | 1.51 | 2.3e-16 / 1.2e-15 | 2.8e-16 / 9.7e-16 |
| HRR_F_F | 8208.0 ± 95.4 | 8639.2 ± 232.7 | 5221.8 ± 185.0 | 0.95 ± 0.03 | **1.57** ± 0.06 | 1.02 | 1.27 | 1.57 | 1.6e-16 / 1.2e-15 | 1.5e-16 / 1.7e-15 |
| HRR_G_D | 6797.3 ± 77.4 | 6893.0 ± 126.2 | 4567.7 ± 399.9 | 0.99 ± 0.02 | **1.49** ± 0.13 | 1.15 | 1.35 | 1.53 | 1.6e-16 / 1.1e-15 | 1.6e-16 / 1.1e-15 |
| HRR_H_P | 4929.1 ± 79.2 | 4866.2 ± 78.7 | 3023.1 ± 59.7 | 1.01 ± 0.02 | **1.63** ± 0.04 | 1.31 | 1.40 | 1.63 | 1.6e-16 / 5.9e-16 | 1.6e-16 / 6.5e-16 |
| HRR_P_H | 5029.8 ± 40.6 | 5076.0 ± 41.0 | 3025.7 ± 96.7 | 0.99 ± 0.01 | **1.66** ± 0.05 | 1.30 | 1.38 | 1.65 | 4.1e-16 / 5.0e-16 | 2.5e-16 / 5.6e-16 |
| HRR_D_H | 12160.2 ± 339.6 | 12651.3 ± 479.4 | 7357.0 ± 171.1 | 0.96 ± 0.05 | **1.65** ± 0.06 | 1.13 | 1.33 | 1.66 | 2.1e-16 / 1.2e-15 | 2.1e-16 / 1.5e-15 |
| HRR_F_G | 18777.3 ± 862.2 | 16418.7 ± 302.2 | 9641.4 ± 192.5 | 1.14 ± 0.06 | **1.95** ± 0.10 | 1.30 | 1.57 | 1.84 | 2.5e-16 / 4.4e-15 | 2.5e-16 / 2.9e-15 |
| HRR_G_F | 19454.7 ± 385.0 | 15848.5 ± 252.2 | 8752.0 ± 122.8 | 1.23 ± 0.03 | **2.22** ± 0.05 | 1.37 | 1.70 | 2.20 | 2.9e-16 / 2.0e-15 | 2.9e-16 / 1.6e-15 |
| HRR_H_D | 12006.5 ± 74.9 | 12319.8 ± 256.0 | 7465.6 ± 197.5 | 0.97 ± 0.02 | **1.61** ± 0.04 | 1.09 | 1.31 | 1.59 | 2.0e-16 / 1.3e-15 | 1.9e-16 / 1.1e-15 |
| HRR_I_P | 8379.7 ± 75.2 | 8594.0 ± 124.7 | 4847.5 ± 203.0 | 0.98 ± 0.02 | **1.73** ± 0.07 | 1.33 | 1.47 | 1.72 | 2.5e-16 / 7.2e-16 | 1.3e-16 / 6.3e-16 |
| HRR_P_I | 8960.2 ± 139.2 | 9093.3 ± 116.8 | 4663.4 ± 152.0 | 0.99 ± 0.02 | **1.92** ± 0.07 | 1.32 | 1.53 | 1.94 | 2.3e-16 / 7.5e-16 | 1.9e-16 / 4.9e-16 |
| HRR_D_I | 24377.7 ± 225.8 | 21437.2 ± 258.7 | 12409.7 ± 800.7 | 1.14 ± 0.02 | **1.96** ± 0.13 | 1.38 | 1.65 | 2.02 | 3.1e-16 / 9.4e-16 | 3.3e-16 / 6.7e-16 |
| HRR_F_H | 29290.0 ± 602.9 | 25541.1 ± 416.2 | 17007.3 ± 2172.0 | 1.15 ± 0.03 | **1.72** ± 0.22 | 1.34 | 1.63 | 1.84 | 3.5e-16 / 2.5e-15 | 3.1e-16 / 1.9e-15 |
| HRR_G_G | 32534.8 ± 229.5 | 29654.3 ± 1076.6 | 18740.5 ± 366.0 | 1.10 ± 0.04 | **1.74** ± 0.04 | 1.30 | 1.64 | 1.73 | 1.7e-16 / 2.3e-15 | 1.7e-16 / 2.4e-15 |
| HRR_H_F | 30520.9 ± 614.7 | 26466.2 ± 608.1 | 17037.0 ± 1418.0 | 1.15 ± 0.04 | **1.79** ± 0.15 | 1.37 | 1.63 | 1.87 | 2.0e-16 / 2.2e-15 | 2.3e-16 / 2.5e-15 |
| HRR_I_D | 24700.0 ± 248.7 | 20351.0 ± 273.1 | 12224.1 ± 257.6 | 1.21 ± 0.02 | **2.02** ± 0.05 | 1.44 | 1.66 | 2.04 | 2.1e-16 / 1.1e-15 | 2.1e-16 / 9.2e-16 |
| HRR_J_P | 13396.0 ± 107.7 | 13440.9 ± 198.9 | 7847.9 ± 131.0 | 1.00 ± 0.02 | **1.71** ± 0.03 | 1.28 | 1.55 | 1.70 | 2.4e-16 / 5.1e-16 | 2.4e-16 / 5.2e-16 |
| HRR_P_J | 13878.7 ± 137.0 | 14757.7 ± 453.4 | 7416.2 ± 105.7 | 0.94 ± 0.03 | **1.87** ± 0.03 | 1.29 | 1.57 | 1.78 | 2.5e-16 / 6.2e-16 | 3.3e-16 / 5.1e-16 |
| HRR_P_P_SAMECENTER | 178.2 ± 10.7 | 177.6 ± 8.1 | 179.6 ± 8.4 | 1.00 ± 0.08 | **0.99** ± 0.08 | 0.97 | 0.98 | 0.97 | 1.3e-16 / 1.5e-16 | 1.3e-16 / 1.5e-16 |
| HRR_D_P_SAMECENTER | 318.2 ± 16.1 | 293.7 ± 16.6 | 262.5 ± 13.5 | 1.08 ± 0.08 | **1.21** ± 0.09 | 1.10 | 1.08 | 1.20 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| HRR_P_D_SAMECENTER | 310.2 ± 9.2 | 290.7 ± 12.4 | 263.4 ± 8.4 | 1.07 ± 0.06 | **1.18** ± 0.05 | 1.07 | 1.06 | 1.21 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| HRR_D_D_SAMECENTER | 568.1 ± 9.3 | 585.7 ± 13.6 | 504.3 ± 14.5 | 0.97 ± 0.03 | **1.13** ± 0.04 | 0.98 | 0.97 | 1.12 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| HRR_F_P_SAMECENTER | 497.5 ± 22.1 | 496.9 ± 24.3 | 422.7 ± 12.1 | 1.00 ± 0.07 | **1.18** ± 0.06 | 1.00 | 1.00 | 1.17 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| HRR_P_F_SAMECENTER | 487.0 ± 19.0 | 494.0 ± 17.4 | 425.2 ± 10.1 | 0.99 ± 0.05 | **1.15** ± 0.05 | 0.99 | 0.96 | 1.13 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| HRR_D_F_SAMECENTER | 1415.8 ± 29.5 | 1394.9 ± 32.7 | 1355.7 ± 42.6 | 1.01 ± 0.03 | **1.04** ± 0.04 | 1.01 | 0.99 | 1.03 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| HRR_F_D_SAMECENTER | 1423.3 ± 41.0 | 1402.0 ± 25.8 | 1345.9 ± 49.3 | 1.02 ± 0.03 | **1.06** ± 0.05 | 1.02 | 1.03 | 1.06 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| HRR_G_P_SAMECENTER | 993.3 ± 67.3 | 1000.2 ± 52.4 | 905.8 ± 73.4 | 0.99 ± 0.09 | **1.10** ± 0.12 | 0.99 | 0.98 | 1.08 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| HRR_P_G_SAMECENTER | 967.0 ± 34.2 | 977.4 ± 37.0 | 865.7 ± 89.4 | 0.99 ± 0.05 | **1.12** ± 0.12 | 1.00 | 0.99 | 1.08 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| HRR_D_G_SAMECENTER | 2894.9 ± 69.4 | 2849.4 ± 88.4 | 2846.9 ± 139.0 | 1.02 ± 0.04 | **1.02** ± 0.06 | 1.03 | 1.04 | 1.00 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_F_F_SAMECENTER | 3282.0 ± 44.4 | 3252.5 ± 98.2 | 3209.5 ± 157.2 | 1.01 ± 0.03 | **1.02** ± 0.05 | 1.03 | 1.02 | 1.01 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_G_D_SAMECENTER | 2805.5 ± 55.9 | 2769.8 ± 50.3 | 2725.7 ± 134.2 | 1.01 ± 0.03 | **1.03** ± 0.05 | 0.99 | 1.02 | 1.03 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_H_P_SAMECENTER | 1894.0 ± 34.6 | 1868.8 ± 23.0 | 1754.9 ± 29.3 | 1.01 ± 0.02 | **1.08** ± 0.03 | 0.99 | 1.03 | 1.08 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_P_H_SAMECENTER | 1922.3 ± 28.2 | 1891.7 ± 28.3 | 1789.2 ± 85.7 | 1.02 ± 0.02 | **1.07** ± 0.05 | 1.00 | 1.03 | 1.07 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_D_H_SAMECENTER | 5357.6 ± 137.4 | 5258.3 ± 65.1 | 4841.5 ± 87.4 | 1.02 ± 0.03 | **1.11** ± 0.03 | 1.03 | 1.08 | 1.11 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_F_G_SAMECENTER | 6337.1 ± 83.2 | 6160.6 ± 156.7 | 5884.7 ± 250.7 | 1.03 ± 0.03 | **1.08** ± 0.05 | 1.03 | 1.05 | 1.06 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_G_F_SAMECENTER | 6179.6 ± 50.2 | 6139.4 ± 76.1 | 5769.8 ± 139.8 | 1.01 ± 0.01 | **1.07** ± 0.03 | 1.02 | 1.02 | 1.05 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_H_D_SAMECENTER | 5345.5 ± 108.0 | 5191.9 ± 125.8 | 4795.3 ± 118.2 | 1.03 ± 0.03 | **1.11** ± 0.04 | 1.04 | 1.06 | 1.11 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_I_P_SAMECENTER | 3673.5 ± 120.2 | 3621.4 ± 93.1 | 3020.6 ± 73.1 | 1.01 ± 0.04 | **1.22** ± 0.05 | 1.02 | 1.08 | 1.21 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_P_I_SAMECENTER | 3637.5 ± 105.7 | 3596.9 ± 87.1 | 3047.4 ± 59.7 | 1.01 ± 0.04 | **1.19** ± 0.04 | 1.02 | 1.09 | 1.21 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_D_I_SAMECENTER | 8361.1 ± 56.0 | 8333.6 ± 34.3 | 7224.1 ± 98.2 | 1.00 ± 0.01 | **1.16** ± 0.02 | 1.07 | 1.11 | 1.15 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_F_H_SAMECENTER | 9103.7 ± 287.2 | 10503.2 ± 490.4 | 8943.5 ± 120.8 | 0.87 ± 0.05 | **1.02** ± 0.03 | 0.96 | 0.99 | 1.01 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_G_G_SAMECENTER | 9860.4 ± 420.0 | 11102.4 ± 534.3 | 9808.8 ± 529.0 | 0.89 ± 0.06 | **1.01** ± 0.07 | 0.96 | 1.01 | 0.99 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_H_F_SAMECENTER | 9298.8 ± 358.2 | 10320.9 ± 185.4 | 9434.0 ± 530.1 | 0.90 ± 0.04 | **0.99** ± 0.07 | 1.00 | 1.01 | 0.98 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_I_D_SAMECENTER | 8358.2 ± 100.9 | 8290.4 ± 99.9 | 7379.4 ± 207.2 | 1.01 ± 0.02 | **1.13** ± 0.03 | 1.05 | 1.12 | 1.13 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_J_P_SAMECENTER | 5995.3 ± 377.8 | 6123.0 ± 362.3 | 4738.8 ± 199.1 | 0.98 ± 0.08 | **1.27** ± 0.10 | 1.12 | 1.21 | 1.26 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_P_J_SAMECENTER | 5931.9 ± 70.8 | 5883.5 ± 69.4 | 4920.6 ± 160.1 | 1.01 ± 0.02 | **1.21** ± 0.04 | 1.12 | 1.22 | 1.21 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |

#### GCC 15.2.1, double, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 1009.8 ± 16.2 | 1080.5 ± 57.5 | 1028.9 ± 16.2 | 0.93 ± 0.05 | **0.98** ± 0.02 | 0.96 | 0.95 | 1.01 | 2.5e-16 / 2.9e-16 | 2.5e-16 / 2.9e-16 |
| VRR_S_P | 1034.6 ± 30.4 | 1059.1 ± 30.7 | 1059.4 ± 38.5 | 0.98 ± 0.04 | **0.98** ± 0.05 | 1.00 | 0.96 | 1.01 | 2.7e-16 / 2.5e-16 | 2.7e-16 / 2.5e-16 |
| VRR_D_S | 1688.2 ± 155.4 | 1729.7 ± 215.9 | 1761.4 ± 80.3 | 0.98 ± 0.15 | **0.96** ± 0.10 | 0.92 | 0.88 | 1.05 | 2.2e-16 / 3.7e-16 | 2.2e-16 / 3.7e-16 |
| VRR_P_P | 2218.2 ± 131.6 | 1684.0 ± 181.8 | 2269.8 ± 150.9 | 1.32 ± 0.16 | **0.98** ± 0.09 | 1.11 | 1.08 | 1.27 | 4.1e-16 / 3.0e-16 | 2.7e-16 / 4.5e-16 |
| VRR_S_D | 1596.8 ± 171.6 | 1511.8 ± 90.7 | 1529.9 ± 127.5 | 1.06 ± 0.13 | **1.04** ± 0.14 | 1.10 | 1.06 | 1.01 | 3.8e-16 / 2.2e-16 | 3.8e-16 / 2.2e-16 |
| VRR_D_P | 3943.4 ± 302.6 | 3234.9 ± 387.8 | 3017.5 ± 127.9 | 1.22 ± 0.17 | **1.31** ± 0.11 | 1.26 | 1.25 | 1.27 | 2.1e-16 / 3.4e-16 | 2.1e-16 / 4.1e-16 |
| VRR_F_S | 2872.7 ± 600.0 | 2419.6 ± 226.3 | 2566.8 ± 295.2 | 1.19 ± 0.27 | **1.12** ± 0.27 | 1.35 | 1.20 | 1.26 | 2.7e-16 / 2.5e-16 | 2.7e-16 / 2.2e-16 |
| VRR_P_D | 3480.8 ± 98.7 | 3030.9 ± 198.6 | 3295.0 ± 265.7 | 1.15 ± 0.08 | **1.06** ± 0.09 | 1.13 | 1.13 | 1.13 | 1.9e-16 / 3.0e-16 | 2.4e-16 / 2.9e-16 |
| VRR_S_F | 2606.3 ± 365.1 | 2548.8 ± 307.3 | 2364.2 ± 285.9 | 1.02 ± 0.19 | **1.10** ± 0.20 | 1.12 | 1.12 | 1.25 | 2.6e-16 / 3.0e-16 | 3.4e-16 / 3.0e-16 |
| VRR_D_D | 15003.2 ± 857.6 | 11681.3 ± 485.8 | 6263.5 ± 108.4 | 1.28 ± 0.09 | **2.40** ± 0.14 | 1.56 | 1.85 | 2.38 | 2.7e-16 / 3.8e-16 | 3.8e-16 / 3.8e-16 |
| VRR_F_P | 12651.1 ± 852.4 | 6931.2 ± 106.1 | 5107.5 ± 176.4 | 1.83 ± 0.13 | **2.48** ± 0.19 | 2.13 | 2.54 | 2.47 | 2.7e-16 / 3.6e-16 | 2.0e-16 / 2.8e-16 |
| VRR_G_S | 4471.2 ± 451.2 | 4284.5 ± 278.4 | 4301.4 ± 374.0 | 1.04 ± 0.13 | **1.04** ± 0.14 | 1.23 | 1.20 | 1.29 | 2.4e-16 / 2.4e-16 | 2.5e-16 / 3.5e-16 |
| VRR_P_F | 11122.2 ± 371.2 | 7154.9 ± 201.4 | 5408.4 ± 158.8 | 1.55 ± 0.07 | **2.06** ± 0.09 | 1.68 | 1.93 | 2.06 | 3.4e-16 / 3.2e-16 | 2.7e-16 / 3.2e-16 |
| VRR_S_G | 4361.8 ± 233.9 | 5167.8 ± 685.4 | 3681.9 ± 324.8 | 0.84 ± 0.12 | **1.18** ± 0.12 | 1.24 | 1.21 | 1.32 | 3.8e-16 / 3.2e-16 | 2.9e-16 / 3.1e-16 |
| VRR_D_F | 37705.2 ± 1988.5 | 24802.7 ± 575.3 | 13909.6 ± 268.1 | 1.52 ± 0.09 | **2.71** ± 0.15 | 1.54 | 1.72 | 2.69 | 2.8e-16 / 4.7e-16 | 4.2e-16 / 3.8e-16 |
| VRR_F_D | 39267.8 ± 730.9 | 27743.0 ± 1069.0 | 12948.4 ± 569.7 | 1.42 ± 0.06 | **3.03** ± 0.14 | 1.80 | 1.98 | 3.13 | 2.9e-16 / 3.9e-16 | 4.8e-16 / 5.1e-16 |
| VRR_G_P | 30401.1 ± 1519.6 | 15879.4 ± 714.3 | 9454.0 ± 231.7 | 1.91 ± 0.13 | **3.22** ± 0.18 | 2.12 | 2.44 | 3.21 | 2.7e-16 / 4.6e-16 | 2.7e-16 / 3.4e-16 |
| VRR_H_S | 8916.6 ± 454.7 | 8902.3 ± 427.4 | 6576.4 ± 196.5 | 1.00 ± 0.07 | **1.36** ± 0.08 | 1.40 | 1.38 | 1.38 | 2.5e-16 / 2.1e-16 | 3.2e-16 / 2.8e-16 |
| VRR_P_G | 27369.6 ± 1815.8 | 19324.3 ± 950.8 | 9972.2 ± 119.3 | 1.42 ± 0.12 | **2.74** ± 0.19 | 1.61 | 2.07 | 2.74 | 3.2e-16 / 4.0e-16 | 3.5e-16 / 4.0e-16 |
| VRR_S_H | 9298.1 ± 408.2 | 9320.3 ± 435.7 | 6908.0 ± 605.8 | 1.00 ± 0.06 | **1.35** ± 0.13 | 1.34 | 1.35 | 1.36 | 3.4e-16 / 4.4e-16 | 3.4e-16 / 4.0e-16 |
| VRR_D_G | 67454.6 ± 723.3 | 47588.9 ± 1348.4 | 34008.8 ± 1742.8 | 1.42 ± 0.04 | **1.98** ± 0.10 | 1.58 | 1.62 | 2.03 | 2.2e-16 / 4.0e-16 | 4.1e-16 / 3.4e-16 |
| VRR_F_F | 94821.1 ± 10475.9 | 61762.8 ± 1667.0 | 30625.6 ± 1751.8 | 1.54 ± 0.17 | **3.10** ± 0.39 | 2.15 | 2.43 | 2.66 | 1.9e-16 / 5.8e-16 | 2.0e-16 / 3.8e-16 |
| VRR_G_D | 81889.1 ± 11260.7 | 46310.9 ± 1958.2 | 25340.2 ± 2291.6 | 1.77 ± 0.25 | **3.23** ± 0.53 | 2.11 | 2.47 | 3.24 | 1.5e-16 / 5.5e-16 | 2.0e-16 / 4.4e-16 |
| VRR_H_P | 50977.2 ± 2029.6 | 31533.1 ± 549.1 | 15191.5 ± 360.1 | 1.62 ± 0.07 | **3.36** ± 0.16 | 1.99 | 2.16 | 3.40 | 2.1e-16 / 4.1e-16 | 2.2e-16 / 4.0e-16 |
| VRR_I_S | 18793.1 ± 1031.3 | 17241.3 ± 572.1 | 9734.1 ± 230.7 | 1.09 ± 0.07 | **1.93** ± 0.12 | 1.56 | 1.85 | 1.89 | 1.9e-16 / 2.1e-16 | 2.4e-16 / 2.3e-16 |
| VRR_P_H | 42864.1 ± 1217.3 | 32570.8 ± 684.9 | 16967.7 ± 406.5 | 1.32 ± 0.05 | **2.53** ± 0.09 | 1.62 | 1.59 | 2.48 | 2.6e-16 / 5.0e-16 | 1.7e-16 / 5.1e-16 |
| VRR_S_I | 18024.0 ± 418.7 | 17411.4 ± 1604.1 | 10198.2 ± 443.0 | 1.04 ± 0.10 | **1.77** ± 0.09 | 1.63 | 1.79 | 1.82 | 1.5e-16 / 3.6e-16 | 1.6e-16 / 5.5e-16 |
| VRR_D_H | 146621.7 ± 1003.7 | 69891.9 ± 524.9 | 61954.7 ± 2068.2 | 2.10 ± 0.02 | **2.37** ± 0.08 | 2.14 | 2.36 | 2.38 | 2.8e-16 / 3.7e-16 | 3.7e-16 / 4.8e-16 |
| VRR_F_G | 200242.3 ± 1868.5 | 118816.4 ± 1002.4 | 43331.0 ± 1922.4 | 1.69 ± 0.02 | **4.62** ± 0.21 | 2.65 | 3.15 | 4.52 | 1.5e-16 / 6.9e-16 | 2.4e-16 / 5.5e-16 |
| VRR_G_F | 248013.1 ± 3629.8 | 118146.2 ± 1193.6 | 36199.2 ± 759.6 | 2.10 ± 0.04 | **6.85** ± 0.18 | 3.45 | 4.58 | 6.63 | 2.2e-16 / 4.3e-16 | 2.8e-16 / 5.2e-16 |
| VRR_H_D | 216034.5 ± 1948.1 | 70796.0 ± 418.0 | 37086.5 ± 1494.6 | 3.05 ± 0.03 | **5.83** ± 0.24 | 3.77 | 4.72 | 5.60 | 2.3e-16 / 5.9e-16 | 2.0e-16 / 5.7e-16 |
| VRR_I_P | 126304.6 ± 982.3 | 53115.2 ± 1046.3 | 25728.2 ± 1127.0 | 2.38 ± 0.05 | **4.91** ± 0.22 | 3.10 | 3.82 | 4.85 | 1.7e-16 / 5.0e-16 | 2.5e-16 / 4.0e-16 |
| VRR_J_S | 31595.1 ± 789.5 | 33078.9 ± 1434.2 | 16599.0 ± 2698.4 | 0.96 ± 0.05 | **1.90** ± 0.31 | 1.67 | 1.93 | 2.02 | 1.6e-16 / 2.5e-16 | 2.4e-16 / 2.1e-16 |
| VRR_P_I | 72631.7 ± 1770.6 | 52360.1 ± 607.3 | 32982.7 ± 2482.1 | 1.39 ± 0.04 | **2.20** ± 0.17 | 1.73 | 1.85 | 2.28 | 2.4e-16 / 3.8e-16 | 2.1e-16 / 3.8e-16 |
| VRR_S_J | 31848.3 ± 1435.9 | 32746.2 ± 222.1 | 15808.5 ± 249.2 | 0.97 ± 0.04 | **2.01** ± 0.10 | 1.62 | 1.90 | 2.05 | 1.7e-16 / 4.3e-16 | 1.7e-16 / 5.1e-16 |
| VRR_D_I | 248909.6 ± 376.6 | 104869.9 ± 2441.8 | 74588.6 ± 11128.0 | 2.37 ± 0.06 | **3.34** ± 0.50 | 2.55 | 2.87 | 2.96 | 2.5e-16 / 4.8e-16 | 3.3e-16 / 4.7e-16 |
| VRR_F_H | 390212.2 ± 821.3 | 179202.1 ± 665.1 | 92049.3 ± 12266.5 | 2.18 ± 0.01 | **4.24** ± 0.56 | 2.77 | 3.34 | 4.11 | 1.8e-16 / 5.2e-16 | 1.8e-16 / 4.8e-16 |
| VRR_G_G | 439873.3 ± 499.4 | 287999.5 ± 22627.5 | 74362.0 ± 3377.0 | 1.53 ± 0.12 | **5.92** ± 0.27 | 3.25 | 4.47 | 6.14 | 2.7e-16 / 5.2e-16 | 1.8e-16 / 1.1e-15 |
| VRR_H_F | 445140.4 ± 1177.8 | 226015.9 ± 101801.6 | 58435.3 ± 2159.3 | 1.97 ± 0.89 | **7.62** ± 0.28 | 3.81 | 5.69 | 7.98 | 1.8e-16 / 6.6e-16 | 2.3e-16 / 5.6e-16 |
| VRR_I_D | 390500.8 ± 1489.4 | 107925.3 ± 2181.0 | 45444.8 ± 3168.0 | 3.62 ± 0.07 | **8.59** ± 0.60 | 4.53 | 6.54 | 8.13 | 1.3e-16 / 6.2e-16 | 3.4e-16 / 7.1e-16 |
| VRR_J_P | 209361.2 ± 632.5 | 78306.2 ± 749.7 | 37672.5 ± 1088.4 | 2.67 ± 0.03 | **5.56** ± 0.16 | 3.60 | 4.68 | 5.37 | 3.8e-16 / 4.4e-16 | 2.3e-16 / 6.7e-16 |
| VRR_K_S | 48657.4 ± 1948.4 | 54266.8 ± 964.0 | 23040.6 ± 425.0 | 0.90 ± 0.04 | **2.11** ± 0.09 | 1.54 | 1.73 | 2.13 | 1.7e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_P_J | 144868.3 ± 702.4 | 77300.4 ± 661.1 | 43989.9 ± 3166.4 | 1.87 ± 0.02 | **3.29** ± 0.24 | 2.50 | 2.83 | 3.29 | 2.1e-16 / 4.3e-16 | 2.1e-16 / 4.1e-16 |
| VRR_S_K | 49740.5 ± 2536.1 | 56125.1 ± 976.4 | 23075.0 ± 592.7 | 0.89 ± 0.05 | **2.16** ± 0.12 | 1.55 | 1.75 | 2.15 | 1.7e-16 / 6.1e-16 | 1.7e-16 / 6.9e-16 |
| VRR_P_S_SAMECENTER | 940.1 ± 101.1 | 956.5 ± 100.5 | 921.3 ± 87.1 | 0.98 ± 0.15 | **1.02** ± 0.15 | 0.98 | 0.98 | 0.95 | 1.0e-16 / 2.0e-16 | 1.0e-16 / 2.0e-16 |
| VRR_S_P_SAMECENTER | 892.8 ± 63.0 | 919.7 ± 72.1 | 911.2 ± 86.9 | 0.97 ± 0.10 | **0.98** ± 0.12 | 0.97 | 0.97 | 0.95 | 1.0e-16 / 2.0e-16 | 1.0e-16 / 2.0e-16 |
| VRR_D_S_SAMECENTER | 1676.5 ± 114.3 | 1650.5 ± 75.4 | 1654.5 ± 88.1 | 1.02 ± 0.08 | **1.01** ± 0.09 | 1.05 | 1.05 | 1.03 | 4.1e-16 / 5.0e-16 | 4.1e-16 / 5.0e-16 |
| VRR_P_P_SAMECENTER | 2055.2 ± 180.3 | 2273.8 ± 44.5 | 2054.5 ± 167.5 | 0.90 ± 0.08 | **1.00** ± 0.12 | 1.04 | 1.04 | 1.02 | 4.1e-16 / 5.0e-16 | 4.1e-16 / 5.0e-16 |
| VRR_S_D_SAMECENTER | 1654.6 ± 76.3 | 1647.6 ± 83.5 | 1659.4 ± 78.1 | 1.00 ± 0.07 | **1.00** ± 0.07 | 1.04 | 1.04 | 1.01 | 4.1e-16 / 5.0e-16 | 4.1e-16 / 5.0e-16 |
| VRR_D_P_SAMECENTER | 2926.3 ± 322.9 | 3251.6 ± 229.5 | 2929.7 ± 62.9 | 0.90 ± 0.12 | **1.00** ± 0.11 | 0.90 | 0.92 | 0.87 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| VRR_F_S_SAMECENTER | 2550.0 ± 141.8 | 2559.5 ± 85.8 | 2637.1 ± 167.6 | 1.00 ± 0.06 | **0.97** ± 0.08 | 0.99 | 0.97 | 0.95 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| VRR_P_D_SAMECENTER | 2999.2 ± 357.8 | 3344.6 ± 253.5 | 2608.0 ± 155.3 | 0.90 ± 0.13 | **1.15** ± 0.15 | 0.83 | 0.85 | 0.93 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| VRR_S_F_SAMECENTER | 2447.6 ± 202.9 | 2544.4 ± 150.7 | 2592.4 ± 139.3 | 0.96 ± 0.10 | **0.94** ± 0.09 | 0.96 | 0.94 | 0.91 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| VRR_D_D_SAMECENTER | 5869.9 ± 271.1 | 5993.1 ± 287.7 | 4754.9 ± 335.4 | 0.98 ± 0.07 | **1.23** ± 0.10 | 0.97 | 0.96 | 1.42 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_F_P_SAMECENTER | 5204.9 ± 353.0 | 5032.9 ± 366.8 | 4229.9 ± 109.8 | 1.03 ± 0.10 | **1.23** ± 0.09 | 1.00 | 1.01 | 1.28 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_G_S_SAMECENTER | 3276.2 ± 154.3 | 3227.9 ± 166.5 | 3269.3 ± 184.6 | 1.01 ± 0.07 | **1.00** ± 0.07 | 1.01 | 0.99 | 1.18 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_P_F_SAMECENTER | 5377.7 ± 279.1 | 5147.7 ± 409.7 | 4358.1 ± 267.2 | 1.04 ± 0.10 | **1.23** ± 0.10 | 1.05 | 1.04 | 1.37 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_S_G_SAMECENTER | 3395.4 ± 123.4 | 3291.0 ± 140.3 | 3347.8 ± 106.3 | 1.03 ± 0.06 | **1.01** ± 0.05 | 1.02 | 1.02 | 1.16 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_D_F_SAMECENTER | 16749.7 ± 925.3 | 14624.5 ± 1222.2 | 7263.5 ± 544.0 | 1.15 ± 0.11 | **2.31** ± 0.21 | 0.97 | 1.10 | 2.19 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_F_D_SAMECENTER | 14873.3 ± 567.9 | 14758.8 ± 683.1 | 6824.1 ± 178.9 | 1.01 ± 0.06 | **2.18** ± 0.10 | 0.88 | 0.93 | 2.14 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_G_P_SAMECENTER | 8757.6 ± 670.0 | 9258.4 ± 533.6 | 4663.4 ± 173.6 | 0.95 ± 0.09 | **1.88** ± 0.16 | 0.92 | 0.93 | 1.79 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_H_S_SAMECENTER | 4241.1 ± 393.3 | 4235.5 ± 322.3 | 3855.3 ± 111.1 | 1.00 ± 0.12 | **1.10** ± 0.11 | 1.00 | 0.99 | 1.03 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_P_G_SAMECENTER | 9116.3 ± 428.3 | 9591.6 ± 615.7 | 4923.1 ± 484.2 | 0.95 ± 0.08 | **1.85** ± 0.20 | 1.00 | 1.03 | 1.77 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_S_H_SAMECENTER | 4102.3 ± 511.4 | 4214.8 ± 351.0 | 3837.5 ± 303.8 | 0.97 ± 0.15 | **1.07** ± 0.16 | 0.99 | 0.98 | 1.00 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_D_G_SAMECENTER | 32182.5 ± 783.1 | 29986.0 ± 602.6 | 12777.7 ± 334.0 | 1.07 ± 0.03 | **2.52** ± 0.09 | 1.06 | 1.12 | 2.40 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_F_F_SAMECENTER | 35456.6 ± 612.9 | 34919.1 ± 1713.5 | 12916.9 ± 185.8 | 1.02 ± 0.05 | **2.74** ± 0.06 | 0.99 | 0.99 | 2.72 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_G_D_SAMECENTER | 30977.8 ± 634.1 | 31775.8 ± 613.1 | 13160.9 ± 1064.8 | 0.97 ± 0.03 | **2.35** ± 0.20 | 1.04 | 1.01 | 2.40 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_H_P_SAMECENTER | 16209.5 ± 1037.8 | 19245.8 ± 659.9 | 8384.9 ± 305.3 | 0.84 ± 0.06 | **1.93** ± 0.14 | 0.82 | 0.99 | 1.89 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_I_S_SAMECENTER | 6512.4 ± 442.0 | 6845.2 ± 377.1 | 5457.0 ± 543.8 | 0.95 ± 0.08 | **1.19** ± 0.14 | 0.96 | 1.12 | 1.16 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_P_H_SAMECENTER | 19157.5 ± 709.3 | 19245.3 ± 379.2 | 8322.9 ± 192.4 | 1.00 ± 0.04 | **2.30** ± 0.10 | 0.97 | 1.15 | 2.31 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_S_I_SAMECENTER | 6227.1 ± 856.1 | 6806.0 ± 217.8 | 5428.6 ± 352.3 | 0.91 ± 0.13 | **1.15** ± 0.17 | 0.95 | 1.13 | 1.06 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_D_H_SAMECENTER | 48311.6 ± 788.2 | 47683.6 ± 1203.9 | 16983.4 ± 396.6 | 1.01 ± 0.03 | **2.84** ± 0.08 | 0.98 | 0.94 | 2.86 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_F_G_SAMECENTER | 60983.4 ± 897.5 | 61778.2 ± 1029.0 | 17700.7 ± 520.8 | 0.99 ± 0.02 | **3.45** ± 0.11 | 0.98 | 1.00 | 3.43 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_G_F_SAMECENTER | 60346.1 ± 637.7 | 62535.5 ± 418.4 | 17742.8 ± 356.6 | 0.96 ± 0.01 | **3.40** ± 0.08 | 0.96 | 0.99 | 3.28 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_H_D_SAMECENTER | 47592.8 ± 2234.2 | 47212.6 ± 2143.9 | 18497.0 ± 3798.2 | 1.01 ± 0.07 | **2.57** ± 0.54 | 0.93 | 0.98 | 2.43 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_I_P_SAMECENTER | 29632.1 ± 1416.0 | 30704.6 ± 931.2 | 15184.2 ± 397.1 | 0.97 ± 0.05 | **1.95** ± 0.11 | 0.95 | 1.03 | 1.89 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_J_S_SAMECENTER | 10891.2 ± 400.2 | 10784.9 ± 642.2 | 8622.0 ± 1031.0 | 1.01 ± 0.07 | **1.26** ± 0.16 | 0.94 | 1.07 | 1.23 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_P_I_SAMECENTER | 29982.1 ± 621.7 | 29746.9 ± 1273.4 | 15290.5 ± 844.3 | 1.01 ± 0.05 | **1.96** ± 0.12 | 0.96 | 1.09 | 1.94 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_S_J_SAMECENTER | 10900.8 ± 274.4 | 11608.2 ± 1175.8 | 8217.3 ± 441.8 | 0.94 ± 0.10 | **1.33** ± 0.08 | 0.94 | 1.06 | 1.31 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_D_I_SAMECENTER | 68983.3 ± 2702.8 | 69628.2 ± 2412.7 | 27146.3 ± 2003.3 | 0.99 ± 0.05 | **2.54** ± 0.21 | 0.97 | 0.95 | 2.76 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_F_H_SAMECENTER | 89974.3 ± 3992.8 | 90112.8 ± 4047.7 | 31188.5 ± 3819.9 | 1.00 ± 0.06 | **2.88** ± 0.38 | 1.01 | 0.85 | 3.03 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_G_G_SAMECENTER | 95918.4 ± 2816.4 | 97788.3 ± 2226.5 | 33185.7 ± 3124.8 | 0.98 ± 0.04 | **2.89** ± 0.29 | 0.99 | 0.95 | 2.76 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_H_F_SAMECENTER | 88827.3 ± 2509.9 | 89487.1 ± 1573.0 | 33028.5 ± 3654.6 | 0.99 ± 0.03 | **2.69** ± 0.31 | 0.99 | 0.97 | 2.88 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_I_D_SAMECENTER | 69970.4 ± 803.2 | 72035.4 ± 905.6 | 25237.8 ± 993.4 | 0.97 ± 0.02 | **2.77** ± 0.11 | 0.98 | 1.02 | 2.81 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_J_P_SAMECENTER | 45806.9 ± 851.7 | 45512.0 ± 745.9 | 25195.9 ± 1736.0 | 1.01 ± 0.02 | **1.82** ± 0.13 | 0.99 | 1.06 | 1.84 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_K_S_SAMECENTER | 19921.7 ± 392.2 | 22586.3 ± 1220.5 | 13627.5 ± 424.4 | 0.88 ± 0.05 | **1.46** ± 0.05 | 1.13 | 1.03 | 1.46 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| VRR_P_J_SAMECENTER | 43969.7 ± 301.2 | 43797.1 ± 438.4 | 23396.2 ± 591.7 | 1.00 ± 0.01 | **1.88** ± 0.05 | 0.98 | 1.01 | 1.85 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_S_K_SAMECENTER | 19953.9 ± 651.1 | 22655.6 ± 731.1 | 13057.8 ± 166.2 | 0.88 ± 0.04 | **1.53** ± 0.05 | 1.16 | 1.03 | 1.49 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_P_P | 2162.6 ± 77.4 | 2131.1 ± 135.5 | 1965.9 ± 60.3 | 1.01 ± 0.07 | **1.10** ± 0.05 | 1.17 | 1.14 | 1.08 | 2.4e-16 / 5.9e-16 | 2.4e-16 / 5.9e-16 |
| HRR_D_P | 3462.6 ± 164.2 | 3430.3 ± 73.9 | 3005.9 ± 164.2 | 1.01 ± 0.05 | **1.15** ± 0.08 | 1.16 | 1.06 | 1.11 | 2.2e-16 / 5.3e-16 | 1.8e-16 / 4.6e-16 |
| HRR_P_D | 3370.8 ± 171.2 | 3376.4 ± 96.3 | 2863.2 ± 106.9 | 1.00 ± 0.06 | **1.18** ± 0.07 | 1.01 | 1.05 | 1.10 | 4.4e-16 / 1.5e-15 | 4.4e-16 / 1.5e-15 |
| HRR_D_D | 9750.5 ± 250.0 | 8318.9 ± 241.9 | 5650.1 ± 144.2 | 1.17 ± 0.05 | **1.73** ± 0.06 | 1.36 | 1.56 | 1.72 | 3.0e-16 / 4.8e-16 | 3.0e-16 / 6.1e-16 |
| HRR_F_P | 6843.6 ± 113.8 | 5938.2 ± 150.7 | 4970.0 ± 141.6 | 1.15 ± 0.03 | **1.38** ± 0.05 | 1.26 | 1.26 | 1.44 | 2.6e-16 / 6.7e-16 | 2.9e-16 / 9.3e-16 |
| HRR_P_F | 6534.8 ± 118.4 | 6505.8 ± 309.1 | 5096.4 ± 161.9 | 1.00 ± 0.05 | **1.28** ± 0.05 | 1.13 | 1.09 | 1.41 | 3.3e-16 / 1.1e-15 | 4.1e-16 / 9.4e-16 |
| HRR_D_F | 19318.0 ± 1547.1 | 19907.5 ± 1442.9 | 9033.1 ± 277.9 | 0.97 ± 0.10 | **2.14** ± 0.18 | 1.19 | 1.46 | 2.20 | 4.2e-16 / 3.3e-15 | 4.7e-16 / 3.3e-15 |
| HRR_F_D | 21287.6 ± 1314.3 | 20849.9 ± 776.0 | 8920.5 ± 319.5 | 1.02 ± 0.07 | **2.39** ± 0.17 | 1.17 | 1.55 | 2.41 | 3.4e-16 / 8.7e-16 | 5.5e-16 / 7.3e-16 |
| HRR_G_P | 14342.4 ± 280.4 | 14094.2 ± 766.6 | 8038.4 ± 532.5 | 1.02 ± 0.06 | **1.78** ± 0.12 | 1.27 | 1.45 | 1.84 | 2.7e-16 / 7.8e-16 | 4.0e-16 / 6.4e-16 |
| HRR_P_G | 14830.1 ± 519.4 | 14892.0 ± 240.1 | 8105.5 ± 217.8 | 1.00 ± 0.04 | **1.83** ± 0.08 | 1.19 | 1.43 | 1.87 | 3.0e-16 / 1.1e-15 | 3.8e-16 / 1.1e-15 |
| HRR_D_G | 32864.7 ± 629.5 | 34173.5 ± 258.8 | 15406.5 ± 452.0 | 0.96 ± 0.02 | **2.13** ± 0.07 | 1.09 | 1.24 | 2.15 | 3.5e-16 / 1.7e-15 | 2.3e-16 / 2.1e-15 |
| HRR_F_F | 37787.6 ± 1030.0 | 38843.1 ± 417.0 | 17628.8 ± 236.9 | 0.97 ± 0.03 | **2.14** ± 0.07 | 1.09 | 1.35 | 1.95 | 1.9e-16 / 7.9e-16 | 1.9e-16 / 7.8e-16 |
| HRR_G_D | 34114.0 ± 517.3 | 34855.2 ± 1091.3 | 16329.8 ± 1641.4 | 0.98 ± 0.03 | **2.09** ± 0.21 | 1.18 | 1.29 | 2.25 | 3.0e-16 / 7.8e-16 | 2.3e-16 / 8.9e-16 |
| HRR_H_P | 30570.7 ± 520.5 | 29569.0 ± 1763.2 | 12775.9 ± 180.8 | 1.03 ± 0.06 | **2.39** ± 0.05 | 1.26 | 1.40 | 2.36 | 2.3e-16 / 7.5e-16 | 2.3e-16 / 7.5e-16 |
| HRR_P_H | 31856.6 ± 1659.0 | 29380.0 ± 2331.6 | 13443.5 ± 341.2 | 1.08 ± 0.10 | **2.37** ± 0.14 | 1.33 | 1.53 | 2.33 | 2.2e-16 / 8.6e-16 | 1.8e-16 / 1.1e-15 |
| HRR_D_H | 52800.1 ± 757.6 | 54911.5 ± 1078.7 | 28393.4 ± 2385.3 | 0.96 ± 0.02 | **1.86** ± 0.16 | 1.12 | 1.22 | 1.93 | 3.6e-16 / 1.6e-15 | 3.1e-16 / 2.0e-15 |
| HRR_F_G | 64477.7 ± 733.2 | 63859.9 ± 1894.3 | 29413.2 ± 1809.9 | 1.01 ± 0.03 | **2.19** ± 0.14 | 1.15 | 1.34 | 2.07 | 4.0e-16 / 4.9e-15 | 5.9e-16 / 6.2e-15 |
| HRR_G_F | 65832.2 ± 1490.2 | 63777.5 ± 914.8 | 28194.3 ± 843.9 | 1.03 ± 0.03 | **2.33** ± 0.09 | 1.19 | 1.37 | 2.28 | 2.2e-16 / 8.6e-16 | 1.6e-16 / 9.6e-16 |
| HRR_H_D | 49566.7 ± 929.5 | 54075.1 ± 728.9 | 27286.4 ± 2052.3 | 0.92 ± 0.02 | **1.82** ± 0.14 | 1.05 | 1.16 | 1.86 | 3.1e-16 / 1.1e-15 | 2.0e-16 / 1.3e-15 |
| HRR_I_P | 42622.8 ± 1444.0 | 47397.3 ± 721.5 | 20877.6 ± 293.7 | 0.90 ± 0.03 | **2.04** ± 0.07 | 1.22 | 1.26 | 2.03 | 2.5e-16 / 7.9e-16 | 2.5e-16 / 5.5e-16 |
| HRR_P_I | 44133.9 ± 953.5 | 47174.6 ± 926.9 | 20505.6 ± 511.0 | 0.94 ± 0.03 | **2.15** ± 0.07 | 1.20 | 1.34 | 2.14 | 3.5e-16 / 7.2e-16 | 2.4e-16 / 5.8e-16 |
| HRR_D_I | 86499.9 ± 614.8 | 84451.9 ± 404.4 | 39720.5 ± 2603.5 | 1.02 ± 0.01 | **2.18** ± 0.14 | 1.29 | 1.50 | 2.20 | 2.5e-16 / 1.7e-15 | 2.0e-16 / 1.9e-15 |
| HRR_F_H | 97761.8 ± 914.0 | 96937.1 ± 911.0 | 39484.7 ± 4807.5 | 1.01 ± 0.01 | **2.48** ± 0.30 | 1.22 | 1.42 | 2.53 | 2.3e-16 / 3.5e-15 | 2.4e-16 / 4.0e-15 |
| HRR_G_G | 107312.9 ± 1409.8 | 108858.2 ± 1942.7 | 41820.1 ± 1231.4 | 0.99 ± 0.02 | **2.57** ± 0.08 | 1.16 | 1.49 | 2.58 | 1.9e-16 / 8.8e-16 | 1.9e-16 / 9.4e-16 |
| HRR_H_F | 99060.0 ± 704.8 | 98255.8 ± 2224.3 | 40444.8 ± 2346.3 | 1.01 ± 0.02 | **2.45** ± 0.14 | 1.19 | 1.45 | 2.43 | 3.5e-16 / 1.4e-15 | 2.1e-16 / 1.0e-15 |
| HRR_I_D | 85766.2 ± 847.6 | 82256.7 ± 517.6 | 40370.2 ± 1149.2 | 1.04 ± 0.01 | **2.12** ± 0.06 | 1.29 | 1.51 | 2.02 | 2.1e-16 / 1.2e-15 | 2.4e-16 / 9.6e-16 |
| HRR_J_P | 67701.4 ± 848.1 | 69667.2 ± 631.9 | 34493.0 ± 3470.8 | 0.97 ± 0.02 | **1.96** ± 0.20 | 1.33 | 1.47 | 2.00 | 2.1e-16 / 7.4e-16 | 3.0e-16 / 7.4e-16 |
| HRR_P_J | 68332.4 ± 974.2 | 70378.5 ± 219.9 | 31498.4 ± 878.9 | 0.97 ± 0.01 | **2.17** ± 0.07 | 1.33 | 1.50 | 2.04 | 2.1e-16 / 1.1e-15 | 1.8e-16 / 8.8e-16 |
| HRR_P_P_SAMECENTER | 1797.7 ± 134.6 | 1843.7 ± 124.9 | 1693.0 ± 100.6 | 0.98 ± 0.10 | **1.06** ± 0.10 | 1.03 | 1.06 | 1.04 | 4.1e-16 / 5.0e-16 | 4.1e-16 / 5.0e-16 |
| HRR_D_P_SAMECENTER | 2769.2 ± 176.6 | 2815.3 ± 165.0 | 2355.2 ± 73.2 | 0.98 ± 0.09 | **1.18** ± 0.08 | 0.99 | 0.99 | 1.11 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| HRR_P_D_SAMECENTER | 2720.0 ± 93.8 | 2705.4 ± 114.6 | 2472.1 ± 169.2 | 1.01 ± 0.05 | **1.10** ± 0.08 | 0.99 | 1.00 | 1.09 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| HRR_D_D_SAMECENTER | 3482.9 ± 35.4 | 3622.9 ± 82.9 | 3080.1 ± 49.1 | 0.96 ± 0.02 | **1.13** ± 0.02 | 0.99 | 0.99 | 1.14 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| HRR_F_P_SAMECENTER | 3517.1 ± 135.1 | 3619.7 ± 116.2 | 2827.1 ± 145.5 | 0.97 ± 0.05 | **1.24** ± 0.08 | 0.99 | 0.99 | 1.22 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| HRR_P_F_SAMECENTER | 3509.6 ± 136.9 | 3562.4 ± 193.4 | 2704.8 ± 64.2 | 0.99 ± 0.07 | **1.30** ± 0.06 | 0.97 | 1.00 | 1.24 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| HRR_D_F_SAMECENTER | 5406.2 ± 226.6 | 5398.0 ± 185.3 | 4932.9 ± 176.3 | 1.00 ± 0.05 | **1.10** ± 0.06 | 0.99 | 0.98 | 1.08 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| HRR_F_D_SAMECENTER | 5486.1 ± 401.6 | 5453.0 ± 303.7 | 4873.5 ± 75.2 | 1.01 ± 0.09 | **1.13** ± 0.08 | 1.00 | 1.00 | 1.10 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| HRR_G_P_SAMECENTER | 5057.0 ± 174.1 | 5139.4 ± 205.9 | 4307.6 ± 126.4 | 0.98 ± 0.05 | **1.17** ± 0.05 | 0.97 | 0.99 | 1.15 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| HRR_P_G_SAMECENTER | 5015.4 ± 162.3 | 5084.2 ± 186.5 | 4334.8 ± 132.7 | 0.99 ± 0.05 | **1.16** ± 0.05 | 0.98 | 0.98 | 1.12 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| HRR_D_G_SAMECENTER | 9437.8 ± 529.0 | 9186.7 ± 311.1 | 7611.7 ± 185.8 | 1.03 ± 0.07 | **1.24** ± 0.08 | 1.04 | 1.16 | 1.25 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_F_F_SAMECENTER | 9669.4 ± 360.5 | 8667.6 ± 208.3 | 8090.6 ± 196.5 | 1.12 ± 0.05 | **1.20** ± 0.05 | 0.94 | 1.11 | 1.22 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_G_D_SAMECENTER | 9405.6 ± 297.7 | 9119.5 ± 439.0 | 7734.3 ± 295.3 | 1.03 ± 0.06 | **1.22** ± 0.06 | 0.95 | 1.15 | 1.23 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_H_P_SAMECENTER | 8523.1 ± 113.7 | 7833.2 ± 68.4 | 6528.3 ± 379.5 | 1.09 ± 0.02 | **1.31** ± 0.08 | 0.98 | 1.23 | 1.28 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_P_H_SAMECENTER | 8189.2 ± 465.3 | 8165.4 ± 289.8 | 6693.8 ± 328.0 | 1.00 ± 0.07 | **1.22** ± 0.09 | 0.94 | 1.17 | 1.20 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_D_H_SAMECENTER | 15363.1 ± 1233.0 | 15846.9 ± 422.0 | 12688.0 ± 776.0 | 0.97 ± 0.08 | **1.21** ± 0.12 | 1.04 | 1.08 | 1.26 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_F_G_SAMECENTER | 17491.3 ± 433.7 | 16053.7 ± 1249.3 | 13311.1 ± 433.3 | 1.09 ± 0.09 | **1.31** ± 0.05 | 1.10 | 1.12 | 1.32 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_G_F_SAMECENTER | 17461.2 ± 284.6 | 15548.4 ± 1392.5 | 12928.6 ± 76.8 | 1.12 ± 0.10 | **1.35** ± 0.02 | 1.05 | 1.05 | 1.34 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_H_D_SAMECENTER | 15672.8 ± 1270.9 | 15035.9 ± 1469.2 | 12072.3 ± 332.2 | 1.04 ± 0.13 | **1.30** ± 0.11 | 1.09 | 1.08 | 1.27 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_I_P_SAMECENTER | 13702.6 ± 1143.0 | 13310.5 ± 691.7 | 10665.5 ± 778.2 | 1.03 ± 0.10 | **1.28** ± 0.14 | 0.93 | 1.05 | 1.32 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_P_I_SAMECENTER | 13278.6 ± 1173.4 | 12861.2 ± 450.5 | 10326.7 ± 221.4 | 1.03 ± 0.10 | **1.29** ± 0.12 | 1.01 | 0.99 | 1.28 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_D_I_SAMECENTER | 25865.5 ± 672.1 | 29873.8 ± 692.2 | 17949.5 ± 551.3 | 0.87 ± 0.03 | **1.44** ± 0.06 | 1.05 | 1.03 | 1.45 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_F_H_SAMECENTER | 27528.5 ± 698.7 | 34032.6 ± 1133.2 | 20058.8 ± 778.4 | 0.81 ± 0.03 | **1.37** ± 0.06 | 1.09 | 1.02 | 1.40 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_G_G_SAMECENTER | 28050.4 ± 1272.4 | 33138.9 ± 1233.0 | 20654.3 ± 971.0 | 0.85 ± 0.05 | **1.36** ± 0.09 | 0.92 | 1.05 | 1.37 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_H_F_SAMECENTER | 27628.2 ± 458.1 | 33550.5 ± 734.9 | 20043.6 ± 806.9 | 0.82 ± 0.02 | **1.38** ± 0.06 | 1.10 | 1.06 | 1.39 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_I_D_SAMECENTER | 26071.0 ± 384.8 | 31615.0 ± 585.3 | 18360.3 ± 646.1 | 0.82 ± 0.02 | **1.42** ± 0.05 | 1.03 | 1.08 | 1.44 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_J_P_SAMECENTER | 24788.1 ± 498.1 | 28555.9 ± 679.7 | 15213.3 ± 462.1 | 0.87 ± 0.03 | **1.63** ± 0.06 | 1.10 | 1.12 | 1.61 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_P_J_SAMECENTER | 23282.3 ± 246.8 | 27941.2 ± 838.4 | 15535.9 ± 288.4 | 0.83 ± 0.03 | **1.50** ± 0.03 | 1.02 | 1.07 | 1.50 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |

#### GCC 15.2.1, float, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 25.8 ± 1.4 | 25.0 ± 1.6 | 24.9 ± 1.2 | 1.03 ± 0.09 | **1.04** ± 0.08 | 1.05 | 1.05 | 1.01 | 4.3e-08 / 2.0e-08 | 4.3e-08 / 2.0e-08 |
| VRR_S_P | 26.1 ± 0.8 | 24.9 ± 0.5 | 24.4 ± 0.9 | 1.05 ± 0.04 | **1.07** ± 0.05 | 1.04 | 1.05 | 1.03 | 4.7e-08 / 7.9e-08 | 4.7e-08 / 7.9e-08 |
| VRR_D_S | 32.6 ± 2.6 | 32.0 ± 2.6 | 33.8 ± 4.6 | 1.02 ± 0.12 | **0.96** ± 0.15 | 0.98 | 1.01 | 0.93 | 5.8e-08 / 4.3e-08 | 8.6e-08 / 4.3e-08 |
| VRR_P_P | 52.2 ± 5.1 | 38.8 ± 3.2 | 38.5 ± 1.6 | 1.35 ± 0.17 | **1.35** ± 0.14 | 1.37 | 1.32 | 1.21 | 6.2e-08 / 1.5e-07 | 5.5e-08 / 8.2e-08 |
| VRR_S_D | 33.7 ± 2.7 | 35.0 ± 2.1 | 33.1 ± 1.8 | 0.96 ± 0.10 | **1.02** ± 0.10 | 1.04 | 1.02 | 0.94 | 8.3e-08 / 1.5e-07 | 6.3e-08 / 9.1e-08 |
| VRR_D_P | 145.9 ± 1.3 | 101.4 ± 0.9 | 94.7 ± 0.9 | 1.44 ± 0.02 | **1.54** ± 0.02 | 1.55 | 1.51 | 1.41 | 6.9e-08 / 1.4e-07 | 7.3e-08 / 9.2e-08 |
| VRR_F_S | 78.3 ± 3.6 | 79.0 ± 1.9 | 68.8 ± 0.5 | 0.99 ± 0.05 | **1.14** ± 0.05 | 1.14 | 1.14 | 1.15 | 6.0e-08 / 7.0e-08 | 5.9e-08 / 7.0e-08 |
| VRR_P_D | 138.7 ± 6.5 | 101.4 ± 1.1 | 104.9 ± 1.9 | 1.37 ± 0.07 | **1.32** ± 0.07 | 1.36 | 1.37 | 1.29 | 6.9e-08 / 1.9e-07 | 7.5e-08 / 1.1e-07 |
| VRR_S_F | 77.1 ± 0.4 | 78.9 ± 1.3 | 68.4 ± 0.9 | 0.98 ± 0.02 | **1.13** ± 0.02 | 1.10 | 1.09 | 1.14 | 1.1e-07 / 1.5e-07 | 1.1e-07 / 1.5e-07 |
| VRR_D_D | 609.7 ± 33.2 | 417.8 ± 2.3 | 256.0 ± 8.2 | 1.46 ± 0.08 | **2.38** ± 0.15 | 2.04 | 2.41 | 2.42 | 8.4e-08 / 1.4e-07 | 1.2e-07 / 1.3e-07 |
| VRR_F_P | 481.5 ± 19.1 | 236.9 ± 3.5 | 191.8 ± 3.8 | 2.03 ± 0.09 | **2.51** ± 0.11 | 2.40 | 2.55 | 2.52 | 6.9e-08 / 8.3e-08 | 6.1e-08 / 6.8e-08 |
| VRR_G_S | 170.7 ± 0.9 | 181.8 ± 1.0 | 140.2 ± 2.3 | 0.94 ± 0.01 | **1.22** ± 0.02 | 1.23 | 1.24 | 1.21 | 7.5e-08 / 9.1e-08 | 6.1e-08 / 9.1e-08 |
| VRR_P_F | 433.7 ± 34.4 | 239.8 ± 1.1 | 216.8 ± 7.5 | 1.81 ± 0.14 | **2.00** ± 0.17 | 1.90 | 1.94 | 1.99 | 8.3e-08 / 1.6e-07 | 9.8e-08 / 2.0e-07 |
| VRR_S_G | 171.5 ± 0.2 | 181.2 ± 0.3 | 139.6 ± 0.7 | 0.95 ± 0.00 | **1.23** ± 0.01 | 1.23 | 1.24 | 1.22 | 9.3e-08 / 1.7e-07 | 6.4e-08 / 2.3e-07 |
| VRR_D_F | 1480.5 ± 25.3 | 830.1 ± 2.2 | 615.7 ± 10.6 | 1.78 ± 0.03 | **2.40** ± 0.06 | 2.18 | 2.23 | 2.38 | 1.1e-07 / 2.7e-07 | 1.9e-07 / 2.1e-07 |
| VRR_F_D | 1614.3 ± 56.5 | 894.6 ± 14.0 | 501.6 ± 4.5 | 1.80 ± 0.07 | **3.22** ± 0.12 | 2.86 | 3.15 | 3.21 | 1.0e-07 / 1.3e-07 | 1.1e-07 / 1.2e-07 |
| VRR_G_P | 1158.4 ± 29.6 | 580.4 ± 6.5 | 348.7 ± 2.0 | 2.00 ± 0.06 | **3.32** ± 0.09 | 2.92 | 3.28 | 3.30 | 8.2e-08 / 6.1e-08 | 8.2e-08 / 1.7e-07 |
| VRR_H_S | 372.5 ± 9.1 | 372.4 ± 4.6 | 264.0 ± 3.8 | 1.00 ± 0.03 | **1.41** ± 0.04 | 1.41 | 1.42 | 1.41 | 6.0e-08 / 1.2e-07 | 6.0e-08 / 7.4e-08 |
| VRR_P_G | 985.3 ± 17.6 | 576.3 ± 6.1 | 512.7 ± 11.2 | 1.71 ± 0.04 | **1.92** ± 0.05 | 1.90 | 1.92 | 1.93 | 8.7e-08 / 2.5e-07 | 1.3e-07 / 2.5e-07 |
| VRR_S_H | 395.0 ± 3.5 | 375.9 ± 4.5 | 266.1 ± 5.6 | 1.05 ± 0.02 | **1.48** ± 0.03 | 1.52 | 1.52 | 1.52 | 1.2e-07 / 2.2e-07 | 1.2e-07 / 2.8e-07 |
| VRR_D_G | 4253.3 ± 2648.1 | 1462.0 ± 18.9 | 1421.1 ± 28.9 | 2.91 ± 1.81 | **2.99** ± 1.86 | 2.84 | 2.99 | 3.00 | 1.2e-07 / 2.8e-07 | 7.5e-08 / 3.5e-07 |
| VRR_F_F | 4363.6 ± 113.3 | 2247.2 ± 29.7 | 1350.9 ± 23.9 | 1.94 ± 0.06 | **3.23** ± 0.10 | 3.46 | 3.27 | 3.26 | 1.0e-07 / 1.9e-07 | 8.1e-08 / 2.3e-07 |
| VRR_G_D | 3915.6 ± 358.2 | 1451.0 ± 14.4 | 1047.8 ± 7.3 | 2.70 ± 0.25 | **3.74** ± 0.34 | 3.93 | 3.76 | 3.80 | 8.1e-08 / 1.1e-07 | 1.3e-07 / 1.6e-07 |
| VRR_H_P | 3736.5 ± 2543.9 | 1039.2 ± 11.1 | 579.2 ± 7.6 | 3.60 ± 2.45 | **6.45** ± 4.39 | 5.31 | 6.38 | 6.51 | 1.1e-07 / 1.1e-07 | 7.5e-08 / 6.8e-08 |
| VRR_I_S | 742.5 ± 19.9 | 707.2 ± 14.3 | 412.0 ± 4.1 | 1.05 ± 0.04 | **1.80** ± 0.05 | 1.63 | 1.81 | 1.81 | 1.1e-07 / 7.7e-08 | 8.5e-08 / 8.3e-08 |
| VRR_P_H | 2006.3 ± 32.3 | 993.0 ± 8.8 | 824.4 ± 21.4 | 2.02 ± 0.04 | **2.43** ± 0.07 | 2.29 | 2.43 | 2.44 | 1.6e-07 / 2.6e-07 | 1.1e-07 / 3.0e-07 |
| VRR_S_I | 729.4 ± 21.5 | 705.4 ± 16.0 | 413.6 ± 4.1 | 1.03 ± 0.04 | **1.76** ± 0.05 | 1.60 | 1.75 | 1.77 | 1.3e-07 / 2.9e-07 | 7.2e-08 / 3.3e-07 |
| VRR_D_H | 6615.9 ± 27.4 | 2344.0 ± 42.2 | 2625.9 ± 12.9 | 2.82 ± 0.05 | **2.52** ± 0.02 | 2.63 | 2.53 | 2.54 | 1.1e-07 / 2.8e-07 | 9.6e-08 / 2.7e-07 |
| VRR_F_G | 10375.5 ± 476.4 | 4834.0 ± 320.9 | 2466.1 ± 23.6 | 2.15 ± 0.17 | **4.21** ± 0.20 | 4.01 | 4.23 | 4.23 | 1.3e-07 / 2.5e-07 | 1.7e-07 / 4.2e-07 |
| VRR_G_F | 11791.4 ± 28.4 | 5272.0 ± 25.9 | 2128.1 ± 25.2 | 2.24 ± 0.01 | **5.54** ± 0.07 | 5.45 | 5.49 | 5.51 | 1.2e-07 / 1.8e-07 | 1.5e-07 / 2.6e-07 |
| VRR_H_D | 9587.3 ± 21.7 | 2451.6 ± 56.5 | 1616.5 ± 11.7 | 3.91 ± 0.09 | **5.93** ± 0.04 | 5.77 | 5.96 | 5.93 | 1.6e-07 / 1.8e-07 | 9.2e-08 / 1.4e-07 |
| VRR_I_P | 6210.5 ± 28.6 | 1693.4 ± 13.7 | 986.7 ± 11.9 | 3.67 ± 0.03 | **6.29** ± 0.08 | 5.66 | 6.30 | 6.32 | 1.2e-07 / 1.7e-07 | 8.3e-08 / 1.3e-07 |
| VRR_J_S | 1398.7 ± 56.4 | 1309.9 ± 37.9 | 655.9 ± 3.1 | 1.07 ± 0.05 | **2.13** ± 0.09 | 1.87 | 2.13 | 2.14 | 7.2e-08 / 1.5e-07 | 7.8e-08 / 1.5e-07 |
| VRR_P_I | 4119.0 ± 1452.3 | 1731.2 ± 58.6 | 1251.2 ± 16.9 | 2.38 ± 0.84 | **3.29** ± 1.16 | 3.14 | 3.29 | 3.29 | 1.3e-07 / 2.6e-07 | 8.1e-08 / 3.4e-07 |
| VRR_S_J | 1418.3 ± 53.4 | 1272.5 ± 40.1 | 662.1 ± 6.6 | 1.11 ± 0.05 | **2.14** ± 0.08 | 1.88 | 2.14 | 2.16 | 9.0e-08 / 3.2e-07 | 6.5e-08 / 3.2e-07 |
| VRR_D_I | 13156.6 ± 76.0 | 4013.0 ± 93.7 | 3617.2 ± 21.6 | 3.28 ± 0.08 | **3.64** ± 0.03 | 3.90 | 3.64 | 3.64 | 1.1e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_F_H | 19511.2 ± 42.9 | 8034.0 ± 51.3 | 5473.5 ± 1021.7 | 2.43 ± 0.02 | **3.56** ± 0.67 | 4.30 | 3.89 | 3.89 | 1.2e-07 / 3.2e-07 | 7.6e-08 / 7.5e-07 |
| VRR_G_G | 24152.3 ± 66.3 | 12756.1 ± 38.1 | 3948.5 ± 54.0 | 1.89 ± 0.01 | **6.12** ± 0.09 | 5.95 | 4.50 | 6.13 | 9.0e-08 / 2.7e-07 | 7.6e-08 / 4.6e-07 |
| VRR_H_F | 22375.9 ± 40.5 | 8812.9 ± 1537.4 | 3174.5 ± 25.7 | 2.54 ± 0.44 | **7.05** ± 0.06 | 6.50 | 7.07 | 7.07 | 9.6e-08 / 1.4e-07 | 7.9e-08 / 2.5e-07 |
| VRR_I_D | 18864.1 ± 122.9 | 4138.6 ± 99.4 | 2257.7 ± 37.3 | 4.56 ± 0.11 | **8.36** ± 0.15 | 7.56 | 8.41 | 8.38 | 8.8e-08 / 1.9e-07 | 9.3e-08 / 1.4e-07 |
| VRR_J_P | 10565.4 ± 16.6 | 2802.4 ± 18.5 | 1473.4 ± 28.5 | 3.77 ± 0.03 | **7.17** ± 0.14 | 6.23 | 7.15 | 7.14 | 7.1e-08 / 1.3e-07 | 7.8e-08 / 1.1e-07 |
| VRR_K_S | 2521.2 ± 50.6 | 2317.9 ± 64.9 | 956.9 ± 17.1 | 1.09 ± 0.04 | **2.63** ± 0.07 | 2.39 | 2.63 | 2.65 | 7.0e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_P_J | 7062.9 ± 30.3 | 2829.3 ± 32.1 | 1826.6 ± 31.9 | 2.50 ± 0.03 | **3.87** ± 0.07 | 3.41 | 3.89 | 3.87 | 1.1e-07 / 2.6e-07 | 6.1e-08 / 3.4e-07 |
| VRR_S_K | 2527.1 ± 40.0 | 2100.6 ± 27.1 | 959.9 ± 13.2 | 1.20 ± 0.02 | **2.63** ± 0.06 | 2.41 | 2.66 | 2.66 | 7.6e-08 / 3.6e-07 | 4.9e-08 / 3.6e-07 |
| VRR_P_S_SAMECENTER | 20.9 ± 1.6 | 21.2 ± 1.6 | 20.8 ± 1.5 | 0.99 ± 0.11 | **1.00** ± 0.10 | 0.94 | 0.95 | 1.03 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_S_P_SAMECENTER | 22.6 ± 1.0 | 22.0 ± 1.9 | 21.5 ± 1.7 | 1.03 ± 0.10 | **1.05** ± 0.10 | 0.99 | 1.00 | 1.04 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_D_S_SAMECENTER | 33.7 ± 2.0 | 32.5 ± 2.0 | 32.8 ± 2.2 | 1.04 ± 0.09 | **1.03** ± 0.09 | 1.04 | 1.05 | 1.02 | 7.1e-08 / 4.9e-08 | 7.1e-08 / 4.9e-08 |
| VRR_P_P_SAMECENTER | 41.1 ± 2.5 | 37.4 ± 2.4 | 35.5 ± 2.3 | 1.10 ± 0.10 | **1.16** ± 0.10 | 1.09 | 1.12 | 0.87 | 7.1e-08 / 4.9e-08 | 7.1e-08 / 4.9e-08 |
| VRR_S_D_SAMECENTER | 33.9 ± 2.5 | 33.0 ± 2.5 | 33.2 ± 2.7 | 1.03 ± 0.11 | **1.02** ± 0.11 | 1.02 | 1.02 | 0.99 | 7.1e-08 / 4.9e-08 | 7.1e-08 / 4.9e-08 |
| VRR_D_P_SAMECENTER | 54.5 ± 4.2 | 54.1 ± 5.2 | 51.5 ± 2.4 | 1.01 ± 0.13 | **1.06** ± 0.10 | 1.03 | 1.01 | 0.88 | 6.7e-08 / 5.9e-08 | 6.7e-08 / 5.9e-08 |
| VRR_F_S_SAMECENTER | 50.2 ± 4.3 | 46.4 ± 5.7 | 48.4 ± 3.0 | 1.08 ± 0.16 | **1.04** ± 0.11 | 1.03 | 1.05 | 0.91 | 6.7e-08 / 5.9e-08 | 6.7e-08 / 5.9e-08 |
| VRR_P_D_SAMECENTER | 54.5 ± 3.8 | 57.7 ± 4.2 | 58.1 ± 9.9 | 0.94 ± 0.10 | **0.94** ± 0.17 | 1.02 | 0.91 | 0.78 | 6.7e-08 / 5.9e-08 | 6.7e-08 / 5.9e-08 |
| VRR_S_F_SAMECENTER | 48.7 ± 3.3 | 44.2 ± 2.5 | 44.6 ± 0.7 | 1.10 ± 0.10 | **1.09** ± 0.08 | 1.07 | 1.06 | 0.90 | 6.7e-08 / 5.9e-08 | 6.7e-08 / 5.9e-08 |
| VRR_D_D_SAMECENTER | 108.7 ± 6.0 | 99.4 ± 1.7 | 101.5 ± 5.5 | 1.09 ± 0.06 | **1.07** ± 0.08 | 1.11 | 1.06 | 1.06 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_F_P_SAMECENTER | 97.1 ± 11.6 | 87.6 ± 6.9 | 84.9 ± 1.7 | 1.11 ± 0.16 | **1.14** ± 0.14 | 1.14 | 1.14 | 1.04 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_G_S_SAMECENTER | 60.6 ± 5.5 | 60.2 ± 3.3 | 57.4 ± 4.2 | 1.01 ± 0.11 | **1.06** ± 0.12 | 1.00 | 1.00 | 0.71 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_P_F_SAMECENTER | 96.1 ± 9.7 | 94.2 ± 5.8 | 84.7 ± 2.8 | 1.02 ± 0.12 | **1.13** ± 0.12 | 1.15 | 1.16 | 1.12 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_S_G_SAMECENTER | 59.4 ± 3.8 | 58.9 ± 1.8 | 54.6 ± 1.7 | 1.01 ± 0.07 | **1.09** ± 0.08 | 1.08 | 1.07 | 0.73 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_D_F_SAMECENTER | 209.8 ± 4.8 | 202.7 ± 6.7 | 186.9 ± 13.5 | 1.04 ± 0.04 | **1.12** ± 0.09 | 1.04 | 1.15 | 1.12 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_F_D_SAMECENTER | 210.7 ± 5.9 | 202.8 ± 7.6 | 184.0 ± 22.3 | 1.04 ± 0.05 | **1.14** ± 0.14 | 1.04 | 1.12 | 1.12 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_G_P_SAMECENTER | 144.6 ± 2.3 | 141.3 ± 6.0 | 164.5 ± 25.7 | 1.02 ± 0.05 | **0.88** ± 0.14 | 1.01 | 0.86 | 0.89 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_H_S_SAMECENTER | 109.0 ± 4.9 | 94.8 ± 7.5 | 97.7 ± 5.3 | 1.15 ± 0.10 | **1.12** ± 0.08 | 1.11 | 1.12 | 0.83 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_P_G_SAMECENTER | 148.6 ± 9.0 | 141.5 ± 9.1 | 154.2 ± 16.4 | 1.05 ± 0.09 | **0.96** ± 0.12 | 1.09 | 0.93 | 1.01 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_S_H_SAMECENTER | 114.6 ± 15.2 | 101.1 ± 13.6 | 103.5 ± 11.7 | 1.13 ± 0.21 | **1.11** ± 0.19 | 1.09 | 1.10 | 0.84 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_D_G_SAMECENTER | 455.0 ± 4.5 | 414.0 ± 4.6 | 386.9 ± 12.9 | 1.10 ± 0.02 | **1.18** ± 0.04 | 1.05 | 1.16 | 1.17 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_F_F_SAMECENTER | 566.4 ± 86.0 | 490.1 ± 8.6 | 460.2 ± 7.3 | 1.16 ± 0.18 | **1.23** ± 0.19 | 1.16 | 1.22 | 1.23 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_G_D_SAMECENTER | 445.8 ± 5.3 | 425.8 ± 6.2 | 396.8 ± 7.3 | 1.05 ± 0.02 | **1.12** ± 0.02 | 1.05 | 1.11 | 1.12 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_H_P_SAMECENTER | 303.8 ± 4.4 | 287.6 ± 3.6 | 271.0 ± 5.5 | 1.06 ± 0.02 | **1.12** ± 0.03 | 1.01 | 1.11 | 1.12 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_I_S_SAMECENTER | 183.6 ± 4.8 | 175.6 ± 1.5 | 177.0 ± 5.0 | 1.05 ± 0.03 | **1.04** ± 0.04 | 1.03 | 1.05 | 1.04 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_P_H_SAMECENTER | 313.1 ± 4.1 | 287.9 ± 3.2 | 272.9 ± 2.1 | 1.09 ± 0.02 | **1.15** ± 0.02 | 1.04 | 1.16 | 1.15 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_S_I_SAMECENTER | 181.8 ± 5.1 | 177.6 ± 5.1 | 176.3 ± 3.8 | 1.02 ± 0.04 | **1.03** ± 0.04 | 1.02 | 1.03 | 1.03 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_D_H_SAMECENTER | 812.1 ± 13.2 | 793.4 ± 15.0 | 776.8 ± 13.6 | 1.02 ± 0.03 | **1.05** ± 0.02 | 1.05 | 1.06 | 1.05 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_F_G_SAMECENTER | 982.3 ± 17.2 | 941.8 ± 21.6 | 892.0 ± 19.6 | 1.04 ± 0.03 | **1.10** ± 0.03 | 1.05 | 1.10 | 1.09 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_G_F_SAMECENTER | 982.3 ± 13.2 | 943.3 ± 12.1 | 868.0 ± 21.7 | 1.04 ± 0.02 | **1.13** ± 0.03 | 1.05 | 1.12 | 1.12 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_H_D_SAMECENTER | 832.0 ± 8.1 | 796.6 ± 7.8 | 775.9 ± 14.9 | 1.04 ± 0.01 | **1.07** ± 0.02 | 1.06 | 1.10 | 1.08 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_I_P_SAMECENTER | 532.1 ± 7.3 | 514.2 ± 5.4 | 477.6 ± 5.7 | 1.03 ± 0.02 | **1.11** ± 0.02 | 1.05 | 1.12 | 1.13 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_J_S_SAMECENTER | 423.1 ± 25.2 | 431.6 ± 15.5 | 321.0 ± 11.1 | 0.98 ± 0.07 | **1.32** ± 0.09 | 1.00 | 1.28 | 1.32 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| VRR_P_I_SAMECENTER | 541.8 ± 12.6 | 511.4 ± 7.7 | 492.7 ± 47.9 | 1.06 ± 0.03 | **1.10** ± 0.11 | 1.05 | 1.10 | 1.10 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_S_J_SAMECENTER | 434.4 ± 26.8 | 430.4 ± 20.9 | 327.5 ± 20.0 | 1.01 ± 0.08 | **1.33** ± 0.12 | 1.03 | 1.28 | 1.33 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| VRR_D_I_SAMECENTER | 1345.1 ± 18.5 | 1312.7 ± 17.5 | 1318.1 ± 21.3 | 1.02 ± 0.02 | **1.02** ± 0.02 | 1.03 | 1.02 | 1.02 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_F_H_SAMECENTER | 1598.8 ± 9.9 | 1508.8 ± 18.5 | 1658.6 ± 23.8 | 1.06 ± 0.01 | **0.96** ± 0.02 | 1.03 | 0.96 | 0.97 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_G_G_SAMECENTER | 1702.9 ± 32.2 | 1609.4 ± 21.2 | 1637.2 ± 19.3 | 1.06 ± 0.02 | **1.04** ± 0.02 | 1.04 | 1.04 | 1.04 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_H_F_SAMECENTER | 1606.7 ± 18.7 | 1488.1 ± 25.5 | 1561.5 ± 19.6 | 1.08 ± 0.02 | **1.03** ± 0.02 | 1.04 | 1.03 | 1.03 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_I_D_SAMECENTER | 1355.1 ± 17.7 | 1320.1 ± 20.4 | 1303.5 ± 20.3 | 1.03 ± 0.02 | **1.04** ± 0.02 | 1.04 | 1.05 | 1.04 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_J_P_SAMECENTER | 922.7 ± 9.6 | 902.2 ± 13.7 | 896.6 ± 23.1 | 1.02 ± 0.02 | **1.03** ± 0.03 | 1.02 | 1.05 | 1.04 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_K_S_SAMECENTER | 716.3 ± 18.1 | 712.5 ± 34.6 | 460.0 ± 6.0 | 1.01 ± 0.06 | **1.56** ± 0.04 | 1.26 | 1.54 | 1.54 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 9.3e-08 |
| VRR_P_J_SAMECENTER | 978.2 ± 8.7 | 945.8 ± 9.7 | 896.6 ± 8.2 | 1.03 ± 0.01 | **1.09** ± 0.01 | 0.98 | 1.09 | 1.09 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_S_K_SAMECENTER | 711.5 ± 10.9 | 705.4 ± 12.2 | 462.2 ± 7.8 | 1.01 ± 0.02 | **1.54** ± 0.04 | 1.29 | 1.53 | 1.54 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 9.3e-08 |
| HRR_P_P | 73.1 ± 1.7 | 61.5 ± 4.1 | 68.2 ± 3.4 | 1.19 ± 0.08 | **1.07** ± 0.06 | 1.18 | 1.18 | 1.08 | 7.5e-08 / 4.7e-08 | 7.5e-08 / 4.7e-08 |
| HRR_D_P | 145.6 ± 7.2 | 144.1 ± 1.9 | 126.4 ± 0.6 | 1.01 ± 0.05 | **1.15** ± 0.06 | 1.02 | 1.01 | 1.11 | 7.3e-08 / 9.2e-08 | 7.3e-08 / 9.2e-08 |
| HRR_P_D | 156.9 ± 9.9 | 143.0 ± 10.3 | 127.8 ± 1.2 | 1.10 ± 0.10 | **1.23** ± 0.08 | 1.13 | 1.13 | 1.21 | 1.0e-07 / 4.4e-07 | 1.5e-07 / 2.8e-07 |
| HRR_D_D | 552.9 ± 16.2 | 410.7 ± 16.4 | 315.7 ± 19.1 | 1.35 ± 0.07 | **1.75** ± 0.12 | 1.55 | 1.55 | 1.76 | 8.8e-08 / 1.4e-07 | 8.8e-08 / 2.0e-07 |
| HRR_F_P | 316.8 ± 3.4 | 314.2 ± 6.5 | 248.0 ± 2.8 | 1.01 ± 0.02 | **1.28** ± 0.02 | 1.14 | 1.14 | 1.31 | 1.1e-07 / 7.9e-08 | 7.6e-08 / 6.8e-08 |
| HRR_P_F | 317.5 ± 3.3 | 299.7 ± 3.1 | 257.5 ± 9.5 | 1.06 ± 0.02 | **1.23** ± 0.05 | 1.19 | 1.19 | 1.21 | 1.1e-07 / 4.7e-07 | 1.2e-07 / 3.2e-07 |
| HRR_D_F | 988.3 ± 39.1 | 1005.5 ± 28.3 | 692.0 ± 34.2 | 0.98 ± 0.05 | **1.43** ± 0.09 | 1.19 | 1.08 | 1.47 | 1.3e-07 / 1.7e-06 | 1.3e-07 / 1.4e-06 |
| HRR_F_D | 923.4 ± 13.0 | 977.5 ± 8.9 | 651.1 ± 5.9 | 0.94 ± 0.02 | **1.42** ± 0.02 | 1.17 | 1.03 | 1.44 | 1.1e-07 / 1.1e-07 | 1.1e-07 / 1.2e-07 |
| HRR_G_P | 687.1 ± 19.5 | 676.6 ± 10.0 | 424.3 ± 3.6 | 1.02 ± 0.03 | **1.62** ± 0.05 | 1.31 | 1.34 | 1.63 | 8.2e-08 / 1.3e-07 | 8.2e-08 / 1.1e-07 |
| HRR_P_G | 681.7 ± 22.8 | 663.0 ± 19.9 | 439.5 ± 8.0 | 1.03 ± 0.05 | **1.55** ± 0.06 | 1.32 | 1.33 | 1.55 | 1.3e-07 / 6.0e-07 | 1.3e-07 / 4.7e-07 |
| HRR_D_G | 1873.6 ± 134.2 | 1647.3 ± 10.6 | 1203.4 ± 27.3 | 1.14 ± 0.08 | **1.56** ± 0.12 | 1.30 | 1.40 | 1.56 | 2.2e-07 / 2.2e-06 | 1.7e-07 / 1.4e-06 |
| HRR_F_F | 1993.2 ± 19.7 | 1974.9 ± 24.7 | 1310.7 ± 9.0 | 1.01 ± 0.02 | **1.52** ± 0.02 | 1.29 | 1.31 | 1.52 | 6.2e-08 / 2.0e-07 | 1.0e-07 / 2.4e-07 |
| HRR_G_D | 1711.0 ± 30.0 | 1629.7 ± 29.0 | 1137.1 ± 33.9 | 1.05 ± 0.03 | **1.50** ± 0.05 | 1.27 | 1.36 | 1.48 | 1.3e-07 / 1.9e-07 | 1.3e-07 / 1.6e-07 |
| HRR_H_P | 1270.2 ± 47.4 | 1301.3 ± 34.8 | 729.8 ± 48.1 | 0.98 ± 0.04 | **1.74** ± 0.13 | 1.35 | 1.37 | 1.75 | 8.3e-08 / 1.3e-07 | 7.5e-08 / 6.8e-08 |
| HRR_P_H | 1284.5 ± 63.7 | 1244.7 ± 27.5 | 832.6 ± 39.4 | 1.03 ± 0.06 | **1.54** ± 0.11 | 1.36 | 1.43 | 1.54 | 1.8e-07 / 5.8e-07 | 1.1e-07 / 4.0e-07 |
| HRR_D_H | 2983.7 ± 11.7 | 2787.5 ± 12.5 | 1920.9 ± 33.7 | 1.07 ± 0.01 | **1.55** ± 0.03 | 1.28 | 1.31 | 1.56 | 1.0e-07 / 2.2e-06 | 9.1e-08 / 1.5e-06 |
| HRR_F_G | 6157.5 ± 665.9 | 3945.0 ± 42.4 | 2701.1 ± 44.8 | 1.56 ± 0.17 | **2.28** ± 0.25 | 1.82 | 1.94 | 2.27 | 1.4e-07 / 8.4e-06 | 1.2e-07 / 6.0e-06 |
| HRR_G_F | 6141.9 ± 403.9 | 3762.8 ± 118.3 | 2255.0 ± 23.2 | 1.63 ± 0.12 | **2.72** ± 0.18 | 2.00 | 2.15 | 2.72 | 2.7e-07 / 2.5e-07 | 2.2e-07 / 2.4e-07 |
| HRR_H_D | 2847.0 ± 49.4 | 2764.3 ± 77.0 | 1826.3 ± 39.4 | 1.03 ± 0.03 | **1.56** ± 0.04 | 1.33 | 1.35 | 1.56 | 1.0e-07 / 1.7e-07 | 1.2e-07 / 1.2e-07 |
| HRR_I_P | 2144.4 ± 36.6 | 2158.2 ± 36.5 | 1150.3 ± 32.3 | 0.99 ± 0.02 | **1.86** ± 0.06 | 1.42 | 1.56 | 1.86 | 1.1e-07 / 1.3e-07 | 8.6e-08 / 9.9e-08 |
| HRR_P_I | 2121.7 ± 35.5 | 1947.3 ± 15.6 | 1271.1 ± 27.9 | 1.09 ± 0.02 | **1.67** ± 0.05 | 1.44 | 1.59 | 1.70 | 9.0e-08 / 5.0e-07 | 7.8e-08 / 5.1e-07 |
| HRR_D_I | 7733.0 ± 40.9 | 5505.0 ± 51.2 | 2960.6 ± 46.3 | 1.40 ± 0.02 | **2.61** ± 0.04 | 1.81 | 1.86 | 2.56 | 1.1e-07 / 2.0e-06 | 1.2e-07 / 1.6e-06 |
| HRR_F_H | 8888.4 ± 95.0 | 6768.6 ± 1469.0 | 3763.2 ± 76.3 | 1.31 ± 0.29 | **2.36** ± 0.05 | 1.89 | 1.93 | 2.33 | 1.2e-07 / 6.8e-06 | 9.0e-08 / 6.7e-06 |
| HRR_G_G | 12110.7 ± 3571.6 | 6814.1 ± 119.5 | 5064.6 ± 159.2 | 1.78 ± 0.53 | **2.39** ± 0.71 | 2.04 | 2.09 | 2.30 | 1.0e-07 / 4.1e-07 | 1.2e-07 / 4.6e-07 |
| HRR_H_F | 8630.0 ± 70.0 | 6166.6 ± 227.3 | 3758.1 ± 224.8 | 1.40 ± 0.05 | **2.30** ± 0.14 | 1.92 | 1.93 | 2.29 | 9.1e-08 / 2.6e-07 | 1.0e-07 / 2.6e-07 |
| HRR_I_D | 7830.3 ± 67.0 | 4919.0 ± 107.0 | 2820.1 ± 392.7 | 1.59 ± 0.04 | **2.78** ± 0.39 | 1.97 | 2.06 | 2.97 | 8.4e-08 / 2.0e-07 | 9.3e-08 / 1.5e-07 |
| HRR_J_P | 3245.3 ± 49.5 | 3410.9 ± 45.5 | 1773.6 ± 24.3 | 0.95 ± 0.02 | **1.83** ± 0.04 | 1.41 | 1.53 | 1.86 | 9.4e-08 / 2.1e-07 | 9.4e-08 / 2.1e-07 |
| HRR_P_J | 3250.7 ± 23.9 | 3174.9 ± 28.9 | 1930.7 ± 28.8 | 1.02 ± 0.01 | **1.68** ± 0.03 | 1.50 | 1.53 | 1.67 | 1.1e-07 / 5.1e-07 | 7.3e-08 / 4.1e-07 |
| HRR_P_P_SAMECENTER | 52.4 ± 0.6 | 52.3 ± 1.1 | 58.0 ± 1.6 | 1.00 ± 0.02 | **0.90** ± 0.03 | 0.99 | 1.00 | 0.89 | 7.1e-08 / 4.9e-08 | 7.1e-08 / 4.9e-08 |
| HRR_D_P_SAMECENTER | 93.0 ± 7.7 | 88.8 ± 5.9 | 96.9 ± 2.0 | 1.05 ± 0.11 | **0.96** ± 0.08 | 1.06 | 1.04 | 0.95 | 6.7e-08 / 5.9e-08 | 7.6e-08 / 5.9e-08 |
| HRR_P_D_SAMECENTER | 93.0 ± 4.3 | 89.1 ± 4.9 | 101.1 ± 8.3 | 1.04 ± 0.08 | **0.92** ± 0.09 | 1.05 | 1.06 | 0.95 | 6.7e-08 / 5.9e-08 | 7.6e-08 / 5.9e-08 |
| HRR_D_D_SAMECENTER | 154.0 ± 6.2 | 153.2 ± 3.6 | 152.0 ± 2.8 | 1.01 ± 0.05 | **1.01** ± 0.04 | 1.00 | 1.01 | 1.00 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_F_P_SAMECENTER | 145.1 ± 2.6 | 138.8 ± 2.2 | 136.6 ± 2.5 | 1.05 ± 0.02 | **1.06** ± 0.03 | 0.99 | 0.99 | 1.05 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_P_F_SAMECENTER | 142.1 ± 2.5 | 138.2 ± 2.0 | 138.7 ± 3.4 | 1.03 ± 0.02 | **1.02** ± 0.03 | 0.99 | 1.00 | 1.02 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_D_F_SAMECENTER | 310.9 ± 16.9 | 293.1 ± 14.5 | 274.7 ± 7.3 | 1.06 ± 0.08 | **1.13** ± 0.07 | 1.08 | 1.06 | 1.12 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| HRR_F_D_SAMECENTER | 299.8 ± 11.7 | 287.5 ± 9.1 | 268.6 ± 4.9 | 1.04 ± 0.05 | **1.12** ± 0.05 | 1.05 | 1.05 | 1.12 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| HRR_G_P_SAMECENTER | 235.0 ± 7.6 | 244.6 ± 13.4 | 227.9 ± 2.6 | 0.96 ± 0.06 | **1.03** ± 0.04 | 0.97 | 0.98 | 1.04 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| HRR_P_G_SAMECENTER | 232.6 ± 9.8 | 236.4 ± 10.6 | 228.3 ± 1.6 | 0.98 ± 0.06 | **1.02** ± 0.04 | 0.97 | 0.97 | 1.01 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| HRR_D_G_SAMECENTER | 583.9 ± 9.3 | 585.8 ± 14.2 | 553.7 ± 23.0 | 1.00 ± 0.03 | **1.05** ± 0.05 | 0.99 | 1.01 | 1.06 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_F_F_SAMECENTER | 643.2 ± 26.2 | 637.0 ± 27.6 | 613.4 ± 14.6 | 1.01 ± 0.06 | **1.05** ± 0.05 | 1.00 | 1.01 | 1.05 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_G_D_SAMECENTER | 593.3 ± 14.5 | 584.9 ± 17.2 | 537.1 ± 18.6 | 1.01 ± 0.04 | **1.10** ± 0.05 | 1.00 | 1.02 | 1.10 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_H_P_SAMECENTER | 430.6 ± 10.5 | 435.0 ± 14.5 | 387.7 ± 10.2 | 0.99 ± 0.04 | **1.11** ± 0.04 | 0.99 | 1.00 | 1.12 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_P_H_SAMECENTER | 427.2 ± 11.9 | 423.8 ± 12.8 | 376.2 ± 6.2 | 1.01 ± 0.04 | **1.14** ± 0.04 | 1.01 | 1.05 | 1.13 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_D_H_SAMECENTER | 1026.0 ± 8.6 | 1029.4 ± 26.8 | 930.7 ± 16.0 | 1.00 ± 0.03 | **1.10** ± 0.02 | 1.00 | 1.03 | 1.10 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_F_G_SAMECENTER | 1155.9 ± 30.5 | 1184.8 ± 18.3 | 1355.4 ± 21.0 | 0.98 ± 0.03 | **0.85** ± 0.03 | 0.98 | 1.10 | 0.86 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_G_F_SAMECENTER | 1152.6 ± 26.2 | 1169.3 ± 28.8 | 1245.0 ± 15.1 | 0.99 ± 0.03 | **0.93** ± 0.02 | 0.98 | 1.10 | 0.92 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_H_D_SAMECENTER | 1025.9 ± 17.4 | 1037.9 ± 18.2 | 933.9 ± 17.7 | 0.99 ± 0.02 | **1.10** ± 0.03 | 1.01 | 1.09 | 1.10 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_I_P_SAMECENTER | 827.4 ± 20.0 | 844.7 ± 23.0 | 634.6 ± 18.5 | 0.98 ± 0.04 | **1.30** ± 0.05 | 0.99 | 1.10 | 1.32 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_P_I_SAMECENTER | 824.4 ± 18.0 | 813.2 ± 19.5 | 633.5 ± 16.0 | 1.01 ± 0.03 | **1.30** ± 0.04 | 1.00 | 1.11 | 1.31 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_D_I_SAMECENTER | 1552.7 ± 13.1 | 1463.4 ± 26.7 | 1383.9 ± 38.7 | 1.06 ± 0.02 | **1.12** ± 0.03 | 1.08 | 1.20 | 1.14 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_F_H_SAMECENTER | 2778.3 ± 64.6 | 2665.0 ± 175.2 | 1818.7 ± 258.0 | 1.04 ± 0.07 | **1.53** ± 0.22 | 1.30 | 1.48 | 1.66 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_G_G_SAMECENTER | 2709.2 ± 107.9 | 2484.8 ± 40.1 | 1663.9 ± 116.4 | 1.09 ± 0.05 | **1.63** ± 0.13 | 1.30 | 1.36 | 1.63 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_H_F_SAMECENTER | 2476.2 ± 143.2 | 2211.1 ± 23.1 | 1615.6 ± 142.0 | 1.12 ± 0.07 | **1.53** ± 0.16 | 1.15 | 1.31 | 1.54 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_I_D_SAMECENTER | 1584.9 ± 27.7 | 1502.0 ± 33.4 | 1376.0 ± 36.5 | 1.06 ± 0.03 | **1.15** ± 0.04 | 1.09 | 1.23 | 1.16 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_J_P_SAMECENTER | 1198.8 ± 14.3 | 1171.2 ± 11.2 | 994.6 ± 9.8 | 1.02 ± 0.02 | **1.21** ± 0.02 | 1.06 | 1.20 | 1.20 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_P_J_SAMECENTER | 1207.5 ± 8.9 | 1145.2 ± 13.1 | 999.2 ± 14.0 | 1.05 ± 0.01 | **1.21** ± 0.02 | 1.07 | 1.20 | 1.21 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |

#### GCC 15.2.1, float, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 53.5 ± 4.4 | 50.4 ± 4.1 | 50.3 ± 2.9 | 1.06 ± 0.12 | **1.06** ± 0.11 | 1.06 | 1.06 | 1.00 | 6.0e-08 / 5.2e-08 | 6.0e-08 / 5.2e-08 |
| VRR_S_P | 56.7 ± 0.8 | 52.4 ± 0.6 | 52.7 ± 0.7 | 1.08 ± 0.02 | **1.08** ± 0.02 | 1.06 | 1.08 | 1.00 | 6.3e-08 / 5.7e-08 | 6.3e-08 / 5.7e-08 |
| VRR_D_S | 72.4 ± 7.1 | 70.2 ± 5.8 | 69.0 ± 7.2 | 1.03 ± 0.13 | **1.05** ± 0.15 | 1.03 | 1.06 | 0.94 | 8.7e-08 / 5.3e-08 | 9.2e-08 / 6.8e-08 |
| VRR_P_P | 107.7 ± 5.8 | 88.7 ± 4.6 | 89.5 ± 5.0 | 1.21 ± 0.09 | **1.20** ± 0.09 | 1.21 | 1.22 | 1.02 | 8.1e-08 / 8.6e-08 | 8.8e-08 / 1.0e-07 |
| VRR_S_D | 72.9 ± 5.2 | 73.0 ± 4.2 | 71.1 ± 6.6 | 1.00 ± 0.09 | **1.03** ± 0.12 | 1.01 | 1.04 | 0.94 | 8.2e-08 / 6.8e-08 | 5.5e-08 / 8.0e-08 |
| VRR_D_P | 303.0 ± 7.4 | 211.4 ± 5.5 | 203.2 ± 7.8 | 1.43 ± 0.05 | **1.49** ± 0.07 | 1.50 | 1.49 | 1.33 | 8.2e-08 / 9.9e-08 | 9.9e-08 / 1.4e-07 |
| VRR_F_S | 160.2 ± 1.1 | 162.5 ± 1.7 | 142.1 ± 1.0 | 0.99 ± 0.01 | **1.13** ± 0.01 | 1.12 | 1.12 | 1.12 | 1.3e-07 / 9.3e-08 | 1.3e-07 / 9.6e-08 |
| VRR_P_D | 278.1 ± 7.6 | 209.6 ± 6.4 | 214.0 ± 3.9 | 1.33 ± 0.05 | **1.30** ± 0.04 | 1.30 | 1.32 | 1.20 | 9.3e-08 / 1.5e-07 | 7.4e-08 / 1.5e-07 |
| VRR_S_F | 160.3 ± 1.9 | 162.0 ± 0.7 | 140.6 ± 0.4 | 0.99 ± 0.01 | **1.14** ± 0.01 | 1.10 | 1.09 | 1.12 | 8.1e-08 / 1.1e-07 | 8.1e-08 / 1.1e-07 |
| VRR_D_D | 1213.0 ± 58.1 | 900.1 ± 39.3 | 595.1 ± 38.0 | 1.35 ± 0.09 | **2.04** ± 0.16 | 1.80 | 2.01 | 2.06 | 7.6e-08 / 1.8e-07 | 5.3e-08 / 3.7e-07 |
| VRR_F_P | 978.8 ± 26.8 | 501.3 ± 9.2 | 405.9 ± 8.9 | 1.95 ± 0.06 | **2.41** ± 0.08 | 2.30 | 2.40 | 2.43 | 1.3e-07 / 1.7e-07 | 7.2e-08 / 2.3e-07 |
| VRR_G_S | 353.6 ± 2.4 | 367.6 ± 3.9 | 283.9 ± 0.9 | 0.96 ± 0.01 | **1.25** ± 0.01 | 1.27 | 1.27 | 1.22 | 9.1e-08 / 1.3e-07 | 9.1e-08 / 1.3e-07 |
| VRR_P_F | 862.8 ± 34.5 | 548.8 ± 23.1 | 458.2 ± 22.4 | 1.57 ± 0.09 | **1.88** ± 0.12 | 1.72 | 1.86 | 1.89 | 7.4e-08 / 1.5e-07 | 7.8e-08 / 1.7e-07 |
| VRR_S_G | 356.2 ± 3.8 | 365.9 ± 2.6 | 283.1 ± 3.8 | 0.97 ± 0.01 | **1.26** ± 0.02 | 1.27 | 1.27 | 1.24 | 9.2e-08 / 8.2e-08 | 5.7e-08 / 1.1e-07 |
| VRR_D_F | 3054.2 ± 50.7 | 1773.5 ± 56.9 | 1343.2 ± 32.4 | 1.72 ± 0.06 | **2.27** ± 0.07 | 2.16 | 2.16 | 2.24 | 1.1e-07 / 2.2e-07 | 8.1e-08 / 5.2e-07 |
| VRR_F_D | 3339.0 ± 20.6 | 1835.3 ± 44.5 | 1098.0 ± 10.2 | 1.82 ± 0.05 | **3.04** ± 0.03 | 2.65 | 2.93 | 3.04 | 1.4e-07 / 1.9e-07 | 8.2e-08 / 5.4e-07 |
| VRR_G_P | 2418.9 ± 33.3 | 1145.6 ± 24.9 | 750.9 ± 5.3 | 2.11 ± 0.05 | **3.22** ± 0.05 | 2.89 | 3.22 | 3.21 | 1.3e-07 / 1.2e-07 | 8.5e-08 / 2.4e-07 |
| VRR_H_S | 786.7 ± 46.6 | 766.4 ± 10.6 | 543.2 ± 10.2 | 1.03 ± 0.06 | **1.45** ± 0.09 | 1.46 | 1.45 | 1.46 | 7.2e-08 / 1.3e-07 | 7.1e-08 / 1.1e-07 |
| VRR_P_G | 1965.5 ± 64.4 | 1219.8 ± 70.6 | 990.6 ± 34.6 | 1.61 ± 0.11 | **1.98** ± 0.09 | 1.81 | 1.98 | 1.98 | 1.1e-07 / 1.9e-07 | 1.1e-07 / 1.6e-07 |
| VRR_S_H | 786.2 ± 22.2 | 766.6 ± 5.2 | 535.2 ± 4.5 | 1.03 ± 0.03 | **1.47** ± 0.04 | 1.47 | 1.45 | 1.48 | 8.7e-08 / 1.0e-07 | 8.6e-08 / 1.4e-07 |
| VRR_D_G | 7158.9 ± 2428.0 | 3345.6 ± 64.8 | 2937.6 ± 76.9 | 2.14 ± 0.73 | **2.44** ± 0.83 | 2.42 | 2.42 | 2.41 | 8.6e-08 / 2.4e-07 | 9.9e-08 / 6.9e-07 |
| VRR_F_F | 8156.8 ± 206.2 | 4662.3 ± 42.0 | 2728.5 ± 65.5 | 1.75 ± 0.05 | **2.99** ± 0.10 | 3.09 | 2.96 | 2.98 | 1.3e-07 / 2.8e-07 | 8.1e-08 / 6.7e-07 |
| VRR_G_D | 7988.1 ± 446.6 | 3291.4 ± 48.5 | 2076.4 ± 39.2 | 2.43 ± 0.14 | **3.85** ± 0.23 | 3.62 | 3.78 | 3.68 | 1.1e-07 / 2.3e-07 | 1.0e-07 / 5.0e-07 |
| VRR_H_P | 6191.5 ± 2527.3 | 2119.9 ± 33.4 | 1197.4 ± 11.0 | 2.92 ± 1.19 | **5.17** ± 2.11 | 4.36 | 5.13 | 5.21 | 8.5e-08 / 2.0e-07 | 8.5e-08 / 2.6e-07 |
| VRR_I_S | 1508.1 ± 19.9 | 1482.1 ± 24.3 | 856.1 ± 6.0 | 1.02 ± 0.02 | **1.76** ± 0.03 | 1.63 | 1.77 | 1.76 | 1.2e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_P_H | 3786.6 ± 95.0 | 2104.1 ± 44.9 | 1665.6 ± 86.4 | 1.80 ± 0.06 | **2.27** ± 0.13 | 2.07 | 2.32 | 2.33 | 1.4e-07 / 1.6e-07 | 1.8e-07 / 1.7e-07 |
| VRR_S_I | 1542.0 ± 20.5 | 1508.8 ± 16.3 | 858.8 ± 3.4 | 1.02 ± 0.02 | **1.80** ± 0.02 | 1.65 | 1.81 | 1.79 | 1.5e-07 / 1.5e-07 | 1.8e-07 / 1.3e-07 |
| VRR_D_H | 13417.0 ± 87.9 | 5033.8 ± 84.6 | 5048.6 ± 61.9 | 2.67 ± 0.05 | **2.66** ± 0.04 | 2.63 | 2.65 | 2.66 | 7.3e-08 / 2.6e-07 | 9.2e-08 / 4.5e-07 |
| VRR_F_G | 19745.3 ± 420.3 | 10129.0 ± 361.2 | 5063.1 ± 338.3 | 1.95 ± 0.08 | **3.90** ± 0.27 | 3.91 | 3.93 | 3.89 | 1.3e-07 / 3.4e-07 | 1.6e-07 / 9.8e-07 |
| VRR_G_F | 23599.0 ± 55.4 | 10668.3 ± 40.7 | 4138.5 ± 47.9 | 2.21 ± 0.01 | **5.70** ± 0.07 | 5.61 | 5.68 | 5.70 | 1.3e-07 / 4.3e-07 | 1.7e-07 / 1.1e-06 |
| VRR_H_D | 20088.9 ± 158.5 | 5167.9 ± 136.9 | 3265.1 ± 86.7 | 3.89 ± 0.11 | **6.15** ± 0.17 | 5.81 | 6.15 | 6.21 | 8.8e-08 / 3.4e-07 | 1.2e-07 / 7.1e-07 |
| VRR_I_P | 12173.0 ± 28.2 | 3611.8 ± 35.4 | 1991.1 ± 35.1 | 3.37 ± 0.03 | **6.11** ± 0.11 | 5.31 | 6.03 | 6.15 | 9.1e-08 / 2.2e-07 | 1.2e-07 / 3.5e-07 |
| VRR_J_S | 2813.0 ± 19.2 | 2738.9 ± 30.8 | 1349.4 ± 3.2 | 1.03 ± 0.01 | **2.08** ± 0.02 | 1.80 | 2.10 | 2.09 | 1.1e-07 / 2.1e-07 | 1.1e-07 / 1.6e-07 |
| VRR_P_I | 7323.8 ± 1339.3 | 3789.5 ± 116.8 | 2552.9 ± 20.1 | 1.93 ± 0.36 | **2.87** ± 0.53 | 2.57 | 2.85 | 2.87 | 7.8e-08 / 2.0e-07 | 1.3e-07 / 2.1e-07 |
| VRR_S_J | 2904.1 ± 51.6 | 2862.1 ± 45.8 | 1351.9 ± 8.3 | 1.01 ± 0.02 | **2.15** ± 0.04 | 1.85 | 2.14 | 2.15 | 1.0e-07 / 1.1e-07 | 1.0e-07 / 1.7e-07 |
| VRR_D_I | 24846.3 ± 54.1 | 8542.1 ± 385.1 | 7750.2 ± 425.6 | 2.91 ± 0.13 | **3.21** ± 0.18 | 3.25 | 3.28 | 2.57 | 1.1e-07 / 3.7e-07 | 1.4e-07 / 2.6e-07 |
| VRR_F_H | 38610.5 ± 752.3 | 16399.7 ± 439.3 | 10412.8 ± 971.0 | 2.35 ± 0.08 | **3.71** ± 0.35 | 4.02 | 4.00 | 3.86 | 1.2e-07 / 4.9e-07 | 1.1e-07 / 1.2e-06 |
| VRR_G_G | 45348.8 ± 95.3 | 26272.2 ± 1018.4 | 7737.5 ± 80.8 | 1.73 ± 0.07 | **5.86** ± 0.06 | 5.64 | 4.92 | 5.87 | 1.6e-07 / 7.3e-07 | 9.4e-08 / 1.4e-06 |
| VRR_H_F | 44251.6 ± 206.8 | 17197.2 ± 1611.0 | 6277.7 ± 81.0 | 2.57 ± 0.24 | **7.05** ± 0.10 | 6.81 | 7.01 | 6.52 | 1.2e-07 / 8.0e-07 | 1.0e-07 / 1.3e-06 |
| VRR_I_D | 37745.5 ± 56.7 | 10312.5 ± 3987.1 | 4546.0 ± 42.8 | 3.66 ± 1.42 | **8.30** ± 0.08 | 7.50 | 8.17 | 8.01 | 9.6e-08 / 4.4e-07 | 9.6e-08 / 4.9e-07 |
| VRR_J_P | 20633.5 ± 37.8 | 5749.3 ± 48.2 | 2952.0 ± 38.2 | 3.59 ± 0.03 | **6.99** ± 0.09 | 5.96 | 6.86 | 6.99 | 6.8e-08 / 2.4e-07 | 8.9e-08 / 2.2e-07 |
| VRR_K_S | 4569.6 ± 63.7 | 4467.2 ± 46.8 | 1974.9 ± 17.1 | 1.02 ± 0.02 | **2.31** ± 0.04 | 2.07 | 2.27 | 2.31 | 1.3e-07 / 2.8e-07 | 7.2e-08 / 1.9e-07 |
| VRR_P_J | 13563.9 ± 34.7 | 5890.3 ± 53.9 | 3761.9 ± 167.1 | 2.30 ± 0.02 | **3.61** ± 0.16 | 3.22 | 3.69 | 3.71 | 1.1e-07 / 1.7e-07 | 1.1e-07 / 2.2e-07 |
| VRR_S_K | 4571.8 ± 93.6 | 4376.4 ± 21.8 | 1995.2 ± 6.1 | 1.04 ± 0.02 | **2.29** ± 0.05 | 1.93 | 2.30 | 2.31 | 1.4e-07 / 1.6e-07 | 1.1e-07 / 1.4e-07 |
| VRR_P_S_SAMECENTER | 45.5 ± 3.9 | 45.4 ± 3.6 | 46.0 ± 3.9 | 1.00 ± 0.12 | **0.99** ± 0.12 | 0.98 | 0.99 | 1.00 | 3.9e-08 / 3.7e-08 | 3.9e-08 / 3.7e-08 |
| VRR_S_P_SAMECENTER | 45.8 ± 4.0 | 46.9 ± 2.7 | 44.6 ± 4.6 | 0.98 ± 0.10 | **1.03** ± 0.14 | 0.99 | 0.99 | 1.03 | 3.9e-08 / 3.7e-08 | 3.9e-08 / 3.7e-08 |
| VRR_D_S_SAMECENTER | 68.7 ± 6.3 | 71.3 ± 7.3 | 68.0 ± 6.6 | 0.96 ± 0.13 | **1.01** ± 0.13 | 0.98 | 1.00 | 0.98 | 9.7e-08 / 7.6e-08 | 9.7e-08 / 7.6e-08 |
| VRR_P_P_SAMECENTER | 87.2 ± 5.7 | 83.8 ± 8.4 | 82.3 ± 6.0 | 1.04 ± 0.12 | **1.06** ± 0.10 | 1.00 | 1.01 | 0.89 | 9.7e-08 / 7.6e-08 | 9.7e-08 / 7.6e-08 |
| VRR_S_D_SAMECENTER | 73.7 ± 6.5 | 73.2 ± 5.9 | 72.9 ± 5.9 | 1.01 ± 0.12 | **1.01** ± 0.12 | 1.01 | 1.01 | 0.98 | 9.7e-08 / 7.6e-08 | 9.7e-08 / 7.6e-08 |
| VRR_D_P_SAMECENTER | 131.0 ± 8.0 | 146.9 ± 21.4 | 145.5 ± 13.3 | 0.89 ± 0.14 | **0.90** ± 0.10 | 0.90 | 0.89 | 0.83 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| VRR_F_S_SAMECENTER | 114.7 ± 7.4 | 113.1 ± 3.9 | 112.8 ± 5.5 | 1.01 ± 0.07 | **1.02** ± 0.08 | 1.00 | 0.99 | 0.92 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| VRR_P_D_SAMECENTER | 132.1 ± 6.1 | 137.8 ± 9.3 | 140.5 ± 8.7 | 0.96 ± 0.08 | **0.94** ± 0.07 | 0.96 | 0.94 | 0.82 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| VRR_S_F_SAMECENTER | 101.6 ± 2.9 | 103.2 ± 1.9 | 104.1 ± 2.6 | 0.98 ± 0.03 | **0.98** ± 0.04 | 0.99 | 0.99 | 0.93 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| VRR_D_D_SAMECENTER | 284.7 ± 28.5 | 283.2 ± 20.3 | 291.4 ± 32.1 | 1.01 ± 0.12 | **0.98** ± 0.15 | 1.01 | 1.00 | 0.93 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_F_P_SAMECENTER | 233.5 ± 21.6 | 236.4 ± 19.1 | 230.2 ± 15.4 | 0.99 ± 0.12 | **1.01** ± 0.12 | 0.98 | 0.99 | 0.87 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_G_S_SAMECENTER | 145.5 ± 6.6 | 147.2 ± 6.3 | 135.1 ± 8.4 | 0.99 ± 0.06 | **1.08** ± 0.08 | 1.02 | 1.02 | 0.79 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_P_F_SAMECENTER | 233.3 ± 21.1 | 242.0 ± 22.6 | 229.7 ± 23.9 | 0.96 ± 0.13 | **1.02** ± 0.14 | 1.02 | 1.01 | 0.87 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_S_G_SAMECENTER | 145.4 ± 11.0 | 141.3 ± 4.8 | 133.2 ± 9.6 | 1.03 ± 0.09 | **1.09** ± 0.11 | 1.04 | 1.05 | 0.81 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_D_F_SAMECENTER | 537.3 ± 30.1 | 528.3 ± 20.0 | 551.2 ± 37.5 | 1.02 ± 0.07 | **0.97** ± 0.09 | 1.02 | 0.99 | 0.98 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_F_D_SAMECENTER | 531.3 ± 35.3 | 527.9 ± 27.5 | 540.0 ± 21.6 | 1.01 ± 0.08 | **0.98** ± 0.08 | 1.00 | 0.97 | 0.99 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_G_P_SAMECENTER | 369.4 ± 34.5 | 375.2 ± 37.0 | 401.8 ± 36.0 | 0.98 ± 0.13 | **0.92** ± 0.12 | 0.98 | 0.89 | 0.92 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_H_S_SAMECENTER | 241.6 ± 31.0 | 228.5 ± 29.0 | 229.1 ± 22.5 | 1.06 ± 0.19 | **1.05** ± 0.17 | 1.01 | 1.02 | 0.88 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_P_G_SAMECENTER | 371.4 ± 11.2 | 363.6 ± 15.2 | 404.0 ± 15.8 | 1.02 ± 0.05 | **0.92** ± 0.05 | 1.03 | 0.88 | 0.93 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_S_H_SAMECENTER | 233.1 ± 8.4 | 222.7 ± 13.5 | 224.9 ± 10.5 | 1.05 ± 0.07 | **1.04** ± 0.06 | 1.00 | 1.01 | 0.87 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_D_G_SAMECENTER | 970.8 ± 24.8 | 992.5 ± 35.1 | 950.7 ± 19.7 | 0.98 ± 0.04 | **1.02** ± 0.03 | 0.97 | 1.01 | 1.02 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_F_F_SAMECENTER | 1113.7 ± 26.8 | 1138.2 ± 29.8 | 1077.5 ± 53.6 | 0.98 ± 0.03 | **1.03** ± 0.06 | 1.00 | 1.03 | 1.03 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_G_D_SAMECENTER | 963.6 ± 25.0 | 999.2 ± 26.7 | 956.6 ± 43.7 | 0.96 ± 0.04 | **1.01** ± 0.05 | 0.96 | 0.98 | 1.01 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_H_P_SAMECENTER | 709.2 ± 23.8 | 709.6 ± 11.8 | 680.6 ± 27.3 | 1.00 ± 0.04 | **1.04** ± 0.05 | 0.98 | 1.00 | 1.04 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_I_S_SAMECENTER | 384.8 ± 6.5 | 387.3 ± 5.1 | 371.6 ± 4.9 | 0.99 ± 0.02 | **1.04** ± 0.02 | 1.01 | 1.04 | 1.04 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_P_H_SAMECENTER | 729.6 ± 26.2 | 746.4 ± 33.6 | 673.8 ± 27.9 | 0.98 ± 0.06 | **1.08** ± 0.06 | 0.92 | 1.06 | 1.08 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_S_I_SAMECENTER | 378.4 ± 11.2 | 394.2 ± 6.8 | 372.2 ± 3.4 | 0.96 ± 0.03 | **1.02** ± 0.03 | 0.99 | 1.01 | 1.02 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_D_H_SAMECENTER | 1708.5 ± 30.3 | 1713.9 ± 30.2 | 1678.8 ± 32.2 | 1.00 ± 0.02 | **1.02** ± 0.03 | 0.99 | 1.01 | 1.02 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_F_G_SAMECENTER | 1958.2 ± 40.9 | 1963.8 ± 34.6 | 1944.0 ± 69.2 | 1.00 ± 0.03 | **1.01** ± 0.04 | 0.99 | 1.01 | 1.01 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_G_F_SAMECENTER | 1989.4 ± 70.3 | 1974.8 ± 55.3 | 1929.0 ± 77.5 | 1.01 ± 0.05 | **1.03** ± 0.06 | 0.99 | 0.99 | 1.03 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_H_D_SAMECENTER | 1688.0 ± 52.4 | 1705.6 ± 59.4 | 1756.8 ± 103.6 | 0.99 ± 0.05 | **0.96** ± 0.06 | 1.00 | 0.98 | 0.99 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_I_P_SAMECENTER | 1225.4 ± 47.2 | 1239.7 ± 34.7 | 1186.3 ± 22.9 | 0.99 ± 0.05 | **1.03** ± 0.04 | 0.99 | 1.03 | 1.04 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_J_S_SAMECENTER | 830.8 ± 24.9 | 826.7 ± 26.8 | 688.5 ± 19.6 | 1.01 ± 0.04 | **1.21** ± 0.05 | 1.01 | 1.19 | 1.21 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_P_I_SAMECENTER | 1218.5 ± 19.3 | 1245.5 ± 22.4 | 1146.1 ± 34.3 | 0.98 ± 0.02 | **1.06** ± 0.04 | 1.00 | 1.04 | 1.06 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_S_J_SAMECENTER | 819.5 ± 46.1 | 829.8 ± 44.3 | 695.6 ± 50.0 | 0.99 ± 0.08 | **1.18** ± 0.11 | 1.00 | 1.18 | 1.20 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_D_I_SAMECENTER | 2779.2 ± 52.8 | 2766.9 ± 54.8 | 2682.9 ± 26.7 | 1.00 ± 0.03 | **1.04** ± 0.02 | 0.99 | 1.04 | 1.03 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_F_H_SAMECENTER | 3351.3 ± 350.3 | 3172.1 ± 58.9 | 3351.4 ± 37.7 | 1.06 ± 0.11 | **1.00** ± 0.11 | 1.05 | 1.00 | 0.99 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_G_G_SAMECENTER | 3311.0 ± 85.8 | 3310.4 ± 77.9 | 3233.4 ± 15.9 | 1.00 ± 0.04 | **1.02** ± 0.03 | 0.99 | 1.02 | 1.01 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_H_F_SAMECENTER | 3186.2 ± 17.6 | 3137.3 ± 34.7 | 3113.4 ± 52.8 | 1.02 ± 0.01 | **1.02** ± 0.02 | 1.00 | 1.02 | 1.01 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_I_D_SAMECENTER | 2789.8 ± 31.8 | 2802.9 ± 36.4 | 2678.3 ± 24.0 | 1.00 ± 0.02 | **1.04** ± 0.02 | 1.00 | 1.05 | 1.04 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_J_P_SAMECENTER | 2028.1 ± 28.5 | 2062.8 ± 33.9 | 2009.7 ± 39.1 | 0.98 ± 0.02 | **1.01** ± 0.02 | 0.98 | 1.01 | 1.00 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_K_S_SAMECENTER | 1387.5 ± 42.4 | 1428.4 ± 53.5 | 979.1 ± 12.5 | 0.97 ± 0.05 | **1.42** ± 0.05 | 1.26 | 1.40 | 1.43 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| VRR_P_J_SAMECENTER | 2125.6 ± 63.9 | 2147.4 ± 59.9 | 1988.4 ± 54.8 | 0.99 ± 0.04 | **1.07** ± 0.04 | 0.97 | 1.07 | 1.07 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_S_K_SAMECENTER | 1410.5 ± 32.9 | 1491.2 ± 110.6 | 982.9 ± 18.8 | 0.95 ± 0.07 | **1.44** ± 0.04 | 1.27 | 1.41 | 1.44 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_P_P | 130.2 ± 7.4 | 106.4 ± 3.8 | 114.9 ± 5.2 | 1.22 ± 0.08 | **1.13** ± 0.08 | 1.22 | 1.22 | 1.13 | 6.8e-08 / 1.3e-07 | 8.6e-08 / 1.3e-07 |
| HRR_D_P | 237.9 ± 4.5 | 230.1 ± 3.8 | 210.0 ± 5.8 | 1.03 ± 0.03 | **1.13** ± 0.04 | 1.08 | 1.07 | 1.13 | 1.4e-07 / 1.3e-07 | 1.4e-07 / 1.3e-07 |
| HRR_P_D | 256.6 ± 17.6 | 230.2 ± 5.1 | 210.8 ± 2.8 | 1.11 ± 0.08 | **1.22** ± 0.09 | 1.16 | 1.16 | 1.22 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.3e-07 |
| HRR_D_D | 889.3 ± 23.3 | 697.6 ± 18.9 | 480.3 ± 6.7 | 1.27 ± 0.05 | **1.85** ± 0.05 | 1.54 | 1.52 | 1.87 | 9.4e-08 / 2.7e-07 | 6.6e-08 / 3.7e-07 |
| HRR_F_P | 552.0 ± 24.1 | 533.3 ± 7.2 | 409.3 ± 5.7 | 1.04 ± 0.05 | **1.35** ± 0.06 | 1.23 | 1.22 | 1.37 | 1.1e-07 / 2.0e-07 | 1.1e-07 / 3.1e-07 |
| HRR_P_F | 559.0 ± 22.7 | 522.6 ± 7.8 | 426.3 ± 14.3 | 1.07 ± 0.05 | **1.31** ± 0.07 | 1.28 | 1.27 | 1.35 | 1.1e-07 / 2.3e-07 | 1.5e-07 / 2.3e-07 |
| HRR_D_F | 1542.2 ± 34.7 | 1605.1 ± 35.8 | 1000.4 ± 31.8 | 0.96 ± 0.03 | **1.54** ± 0.06 | 1.19 | 1.17 | 1.56 | 1.3e-07 / 5.9e-07 | 1.2e-07 / 8.7e-07 |
| HRR_F_D | 1480.8 ± 34.3 | 1592.9 ± 44.4 | 968.2 ± 11.6 | 0.93 ± 0.03 | **1.53** ± 0.04 | 1.16 | 1.14 | 1.54 | 8.5e-08 / 3.3e-07 | 7.3e-08 / 4.8e-07 |
| HRR_G_P | 1204.9 ± 13.8 | 1239.1 ± 15.7 | 718.7 ± 5.7 | 0.97 ± 0.02 | **1.68** ± 0.02 | 1.36 | 1.38 | 1.68 | 1.1e-07 / 2.4e-07 | 8.4e-08 / 2.4e-07 |
| HRR_P_G | 1162.8 ± 35.6 | 1188.4 ± 19.0 | 738.8 ± 6.1 | 0.98 ± 0.03 | **1.57** ± 0.05 | 1.35 | 1.37 | 1.57 | 9.9e-08 / 1.9e-07 | 8.3e-08 / 2.5e-07 |
| HRR_D_G | 3066.3 ± 193.9 | 2730.5 ± 45.1 | 1718.6 ± 33.0 | 1.12 ± 0.07 | **1.78** ± 0.12 | 1.39 | 1.54 | 1.78 | 2.1e-07 / 5.0e-07 | 2.3e-07 / 5.5e-07 |
| HRR_F_F | 3293.6 ± 57.1 | 3116.3 ± 34.8 | 1928.2 ± 45.5 | 1.06 ± 0.02 | **1.71** ± 0.05 | 1.32 | 1.48 | 1.72 | 9.9e-08 / 5.6e-07 | 1.3e-07 / 6.6e-07 |
| HRR_G_D | 2854.9 ± 40.6 | 2711.8 ± 35.5 | 1701.2 ± 25.6 | 1.05 ± 0.02 | **1.68** ± 0.03 | 1.34 | 1.47 | 1.67 | 1.1e-07 / 4.9e-07 | 9.5e-08 / 4.7e-07 |
| HRR_H_P | 2241.0 ± 96.5 | 2198.2 ± 38.2 | 1229.4 ± 29.9 | 1.02 ± 0.05 | **1.82** ± 0.09 | 1.40 | 1.49 | 1.83 | 1.3e-07 / 2.8e-07 | 9.6e-08 / 3.1e-07 |
| HRR_P_H | 2223.6 ± 33.2 | 2193.0 ± 36.0 | 1342.5 ± 38.7 | 1.01 ± 0.02 | **1.66** ± 0.05 | 1.39 | 1.47 | 1.66 | 1.3e-07 / 2.4e-07 | 1.8e-07 / 2.6e-07 |
| HRR_D_H | 4893.0 ± 78.1 | 4539.4 ± 46.7 | 3222.5 ± 24.9 | 1.08 ± 0.02 | **1.52** ± 0.03 | 1.36 | 1.40 | 1.52 | 1.6e-07 / 6.2e-07 | 1.6e-07 / 6.8e-07 |
| HRR_F_G | 8163.9 ± 420.7 | 6360.5 ± 886.9 | 4041.9 ± 26.8 | 1.28 ± 0.19 | **2.02** ± 0.10 | 1.70 | 1.82 | 2.03 | 1.6e-07 / 1.5e-06 | 1.6e-07 / 1.5e-06 |
| HRR_G_F | 8296.6 ± 311.1 | 5747.7 ± 142.6 | 3591.6 ± 40.8 | 1.44 ± 0.06 | **2.31** ± 0.09 | 1.84 | 1.99 | 2.14 | 2.3e-07 / 7.7e-07 | 2.3e-07 / 7.4e-07 |
| HRR_H_D | 4682.5 ± 48.2 | 4508.6 ± 105.5 | 3001.5 ± 80.9 | 1.04 ± 0.03 | **1.56** ± 0.05 | 1.38 | 1.44 | 1.57 | 1.4e-07 / 7.3e-07 | 2.4e-07 / 4.7e-07 |
| HRR_I_P | 3758.1 ± 57.2 | 3689.6 ± 50.0 | 1923.8 ± 36.0 | 1.02 ± 0.02 | **1.95** ± 0.05 | 1.50 | 1.66 | 1.95 | 1.3e-07 / 3.1e-07 | 1.3e-07 / 2.9e-07 |
| HRR_P_I | 3723.8 ± 23.7 | 3598.4 ± 31.0 | 2145.8 ± 15.7 | 1.03 ± 0.01 | **1.74** ± 0.02 | 1.52 | 1.65 | 1.67 | 1.3e-07 / 2.4e-07 | 1.3e-07 / 3.4e-07 |
| HRR_D_I | 10940.5 ± 184.3 | 8344.4 ± 66.8 | 5188.0 ± 676.5 | 1.31 ± 0.02 | **2.11** ± 0.28 | 1.78 | 1.85 | 2.24 | 1.8e-07 / 5.4e-07 | 1.4e-07 / 4.8e-07 |
| HRR_F_H | 12180.9 ± 126.4 | 9880.4 ± 1466.9 | 6241.0 ± 105.7 | 1.23 ± 0.18 | **1.95** ± 0.04 | 1.77 | 1.84 | 1.96 | 2.1e-07 / 1.6e-06 | 1.9e-07 / 1.3e-06 |
| HRR_G_G | 15669.4 ± 3619.9 | 10042.9 ± 125.3 | 7365.9 ± 49.6 | 1.56 ± 0.36 | **2.13** ± 0.49 | 1.87 | 1.95 | 2.08 | 1.2e-07 / 1.0e-06 | 1.1e-07 / 1.1e-06 |
| HRR_H_F | 12252.2 ± 157.1 | 9157.5 ± 266.9 | 6186.4 ± 89.4 | 1.34 ± 0.04 | **1.98** ± 0.04 | 1.83 | 1.92 | 1.95 | 1.3e-07 / 1.8e-06 | 1.1e-07 / 1.2e-06 |
| HRR_I_D | 11130.9 ± 57.9 | 7716.9 ± 95.8 | 5406.3 ± 1310.5 | 1.44 ± 0.02 | **2.06** ± 0.50 | 1.87 | 1.97 | 2.47 | 9.9e-08 / 7.1e-07 | 9.6e-08 / 6.4e-07 |
| HRR_J_P | 6008.4 ± 80.1 | 6096.4 ± 108.5 | 3418.7 ± 249.0 | 0.99 ± 0.02 | **1.76** ± 0.13 | 1.57 | 1.73 | 1.82 | 9.5e-08 / 2.8e-07 | 9.6e-08 / 2.8e-07 |
| HRR_P_J | 6003.9 ± 97.3 | 5930.9 ± 55.1 | 3277.7 ± 46.0 | 1.01 ± 0.02 | **1.83** ± 0.04 | 1.66 | 1.71 | 1.81 | 1.7e-07 / 2.6e-07 | 1.5e-07 / 2.2e-07 |
| HRR_P_P_SAMECENTER | 92.3 ± 5.4 | 91.3 ± 5.7 | 109.2 ± 5.9 | 1.01 ± 0.09 | **0.85** ± 0.07 | 1.02 | 1.02 | 0.87 | 9.7e-08 / 7.6e-08 | 9.7e-08 / 7.6e-08 |
| HRR_D_P_SAMECENTER | 154.5 ± 7.0 | 149.8 ± 5.1 | 141.7 ± 6.0 | 1.03 ± 0.06 | **1.09** ± 0.07 | 1.00 | 0.99 | 1.09 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| HRR_P_D_SAMECENTER | 155.4 ± 5.1 | 156.9 ± 10.4 | 140.0 ± 5.9 | 0.99 ± 0.07 | **1.11** ± 0.06 | 1.02 | 1.03 | 1.10 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| HRR_D_D_SAMECENTER | 233.7 ± 3.9 | 230.1 ± 10.3 | 221.5 ± 5.8 | 1.02 ± 0.05 | **1.05** ± 0.03 | 0.99 | 0.99 | 1.04 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| HRR_F_P_SAMECENTER | 224.1 ± 7.0 | 210.7 ± 4.8 | 211.1 ± 7.2 | 1.06 ± 0.04 | **1.06** ± 0.05 | 0.99 | 1.01 | 1.07 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| HRR_P_F_SAMECENTER | 226.7 ± 8.6 | 214.9 ± 6.5 | 207.0 ± 4.7 | 1.05 ± 0.05 | **1.10** ± 0.05 | 1.00 | 1.00 | 1.08 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| HRR_D_F_SAMECENTER | 441.9 ± 21.2 | 434.7 ± 17.3 | 384.0 ± 8.8 | 1.02 ± 0.06 | **1.15** ± 0.06 | 1.05 | 1.04 | 1.15 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| HRR_F_D_SAMECENTER | 436.2 ± 9.9 | 420.4 ± 9.6 | 384.2 ± 14.1 | 1.04 ± 0.03 | **1.14** ± 0.05 | 1.06 | 1.05 | 1.14 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| HRR_G_P_SAMECENTER | 371.5 ± 15.4 | 371.0 ± 10.5 | 338.4 ± 10.1 | 1.00 ± 0.05 | **1.10** ± 0.06 | 0.93 | 0.99 | 1.10 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| HRR_P_G_SAMECENTER | 363.6 ± 14.4 | 367.1 ± 13.8 | 333.9 ± 6.7 | 0.99 ± 0.05 | **1.09** ± 0.05 | 0.98 | 0.97 | 1.10 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| HRR_D_G_SAMECENTER | 794.0 ± 8.0 | 801.7 ± 10.9 | 755.9 ± 7.6 | 0.99 ± 0.02 | **1.05** ± 0.01 | 0.98 | 1.01 | 1.05 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_F_F_SAMECENTER | 872.0 ± 46.2 | 854.0 ± 17.8 | 820.4 ± 18.8 | 1.02 ± 0.06 | **1.06** ± 0.06 | 1.01 | 1.03 | 1.06 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_G_D_SAMECENTER | 809.4 ± 20.6 | 797.6 ± 13.0 | 748.9 ± 4.7 | 1.01 ± 0.03 | **1.08** ± 0.03 | 1.00 | 1.02 | 1.08 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_H_P_SAMECENTER | 642.6 ± 15.5 | 643.6 ± 17.4 | 578.6 ± 5.9 | 1.00 ± 0.04 | **1.11** ± 0.03 | 1.00 | 1.00 | 1.12 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_P_H_SAMECENTER | 628.5 ± 9.0 | 637.9 ± 24.6 | 573.0 ± 5.6 | 0.99 ± 0.04 | **1.10** ± 0.02 | 0.99 | 1.01 | 1.09 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_D_H_SAMECENTER | 1443.1 ± 39.4 | 1457.1 ± 24.1 | 1264.1 ± 16.5 | 0.99 ± 0.03 | **1.14** ± 0.03 | 0.98 | 1.04 | 1.14 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_F_G_SAMECENTER | 1560.1 ± 28.4 | 1601.7 ± 12.9 | 1665.1 ± 20.0 | 0.97 ± 0.02 | **0.94** ± 0.02 | 0.98 | 1.12 | 0.94 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_G_F_SAMECENTER | 1569.7 ± 39.8 | 1597.7 ± 36.5 | 1593.1 ± 16.9 | 0.98 ± 0.03 | **0.99** ± 0.03 | 0.97 | 1.11 | 0.98 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_H_D_SAMECENTER | 1441.3 ± 8.4 | 1446.3 ± 19.4 | 1265.3 ± 25.6 | 1.00 ± 0.01 | **1.14** ± 0.02 | 1.00 | 1.09 | 1.14 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_I_P_SAMECENTER | 1239.9 ± 34.1 | 1259.4 ± 27.7 | 970.9 ± 17.5 | 0.98 ± 0.03 | **1.28** ± 0.04 | 0.97 | 1.08 | 1.29 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_P_I_SAMECENTER | 1246.0 ± 54.1 | 1244.4 ± 42.9 | 966.1 ± 16.9 | 1.00 ± 0.06 | **1.29** ± 0.06 | 0.99 | 1.09 | 1.29 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_D_I_SAMECENTER | 2301.4 ± 171.7 | 2244.2 ± 22.5 | 1863.8 ± 39.9 | 1.03 ± 0.08 | **1.23** ± 0.10 | 1.15 | 1.27 | 1.24 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_F_H_SAMECENTER | 3413.8 ± 123.6 | 3375.1 ± 174.2 | 2289.4 ± 258.2 | 1.01 ± 0.06 | **1.49** ± 0.18 | 1.26 | 1.40 | 1.59 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_G_G_SAMECENTER | 3465.1 ± 225.0 | 3238.0 ± 67.2 | 2162.7 ± 101.6 | 1.07 ± 0.07 | **1.60** ± 0.13 | 1.27 | 1.36 | 1.61 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_H_F_SAMECENTER | 3097.7 ± 82.7 | 3040.6 ± 188.2 | 2096.8 ± 133.6 | 1.02 ± 0.07 | **1.48** ± 0.10 | 1.15 | 1.28 | 1.48 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_I_D_SAMECENTER | 2245.3 ± 33.8 | 2242.2 ± 37.9 | 1850.3 ± 32.6 | 1.00 ± 0.02 | **1.21** ± 0.03 | 1.12 | 1.24 | 1.21 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_J_P_SAMECENTER | 1887.4 ± 22.1 | 1947.9 ± 49.5 | 1484.7 ± 10.8 | 0.97 ± 0.03 | **1.27** ± 0.02 | 1.13 | 1.24 | 1.27 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_P_J_SAMECENTER | 1915.8 ± 16.8 | 1920.3 ± 30.1 | 1488.8 ± 25.6 | 1.00 ± 0.02 | **1.29** ± 0.02 | 1.15 | 1.26 | 1.29 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |

#### GCC 15.2.1, float, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 394.3 ± 68.2 | 357.0 ± 40.4 | 331.4 ± 24.7 | 1.10 ± 0.23 | **1.19** ± 0.22 | 1.08 | 1.07 | 1.02 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 1.7e-07 |
| VRR_S_P | 384.2 ± 74.8 | 355.1 ± 78.5 | 333.9 ± 7.8 | 1.08 ± 0.32 | **1.15** ± 0.23 | 1.08 | 1.09 | 1.01 | 1.4e-07 / 1.3e-07 | 1.4e-07 / 1.3e-07 |
| VRR_D_S | 647.6 ± 91.5 | 628.1 ± 97.6 | 587.7 ± 55.2 | 1.03 ± 0.22 | **1.10** ± 0.19 | 1.00 | 0.99 | 0.95 | 1.9e-07 / 1.7e-07 | 1.1e-07 / 1.7e-07 |
| VRR_P_P | 898.4 ± 148.2 | 770.8 ± 132.3 | 751.6 ± 111.6 | 1.17 ± 0.28 | **1.20** ± 0.27 | 1.10 | 1.11 | 1.10 | 1.6e-07 / 1.7e-07 | 1.6e-07 / 2.4e-07 |
| VRR_S_D | 636.7 ± 105.9 | 636.7 ± 103.0 | 588.8 ± 35.1 | 1.00 ± 0.23 | **1.08** ± 0.19 | 0.96 | 0.99 | 0.92 | 1.6e-07 / 1.4e-07 | 1.6e-07 / 1.4e-07 |
| VRR_D_P | 1761.7 ± 118.9 | 1334.6 ± 86.1 | 1387.6 ± 64.2 | 1.32 ± 0.12 | **1.27** ± 0.10 | 1.32 | 1.34 | 1.26 | 1.3e-07 / 2.1e-07 | 1.5e-07 / 2.0e-07 |
| VRR_F_S | 1104.4 ± 96.0 | 1138.0 ± 85.3 | 1063.1 ± 123.4 | 0.97 ± 0.11 | **1.04** ± 0.15 | 1.10 | 1.01 | 1.07 | 1.4e-07 / 1.2e-07 | 1.4e-07 / 1.2e-07 |
| VRR_P_D | 1502.7 ± 43.0 | 1310.6 ± 19.0 | 1435.0 ± 52.4 | 1.15 ± 0.04 | **1.05** ± 0.05 | 1.11 | 1.08 | 1.15 | 1.2e-07 / 2.7e-07 | 1.3e-07 / 2.5e-07 |
| VRR_S_F | 1137.3 ± 145.1 | 1187.3 ± 110.4 | 1037.1 ± 156.6 | 0.96 ± 0.15 | **1.10** ± 0.22 | 1.04 | 1.03 | 1.06 | 1.5e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_D | 6112.1 ± 257.4 | 4668.2 ± 345.7 | 2986.9 ± 82.7 | 1.31 ± 0.11 | **2.05** ± 0.10 | 1.59 | 1.83 | 2.03 | 1.4e-07 / 2.0e-07 | 1.4e-07 / 2.2e-07 |
| VRR_F_P | 4964.6 ± 303.5 | 2695.8 ± 94.7 | 2150.2 ± 46.7 | 1.84 ± 0.13 | **2.31** ± 0.15 | 2.12 | 2.24 | 2.31 | 2.0e-07 / 2.0e-07 | 1.1e-07 / 1.9e-07 |
| VRR_G_S | 2023.4 ± 131.3 | 1974.6 ± 84.0 | 1959.7 ± 241.2 | 1.02 ± 0.08 | **1.03** ± 0.14 | 1.24 | 1.16 | 1.22 | 1.1e-07 / 1.5e-07 | 9.7e-08 / 1.5e-07 |
| VRR_P_F | 4339.1 ± 233.4 | 2969.2 ± 81.7 | 2370.6 ± 126.5 | 1.46 ± 0.09 | **1.83** ± 0.14 | 1.57 | 1.84 | 1.77 | 1.7e-07 / 1.9e-07 | 1.4e-07 / 1.3e-07 |
| VRR_S_G | 2025.7 ± 128.4 | 1960.0 ± 81.2 | 1733.1 ± 97.4 | 1.03 ± 0.08 | **1.17** ± 0.10 | 1.28 | 1.30 | 1.27 | 1.8e-07 / 1.4e-07 | 1.7e-07 / 1.3e-07 |
| VRR_D_F | 16183.8 ± 331.7 | 9729.9 ± 505.9 | 6440.4 ± 141.5 | 1.66 ± 0.09 | **2.51** ± 0.08 | 1.98 | 2.13 | 2.51 | 2.2e-07 / 1.9e-07 | 1.8e-07 / 2.1e-07 |
| VRR_F_D | 17300.0 ± 551.6 | 10606.3 ± 704.1 | 5603.8 ± 142.2 | 1.63 ± 0.12 | **3.09** ± 0.13 | 2.21 | 2.36 | 3.07 | 2.3e-07 / 2.1e-07 | 2.6e-07 / 2.1e-07 |
| VRR_G_P | 12980.9 ± 520.9 | 6314.9 ± 343.0 | 4492.5 ± 316.5 | 2.06 ± 0.14 | **2.89** ± 0.23 | 2.67 | 3.11 | 3.01 | 2.2e-07 / 1.7e-07 | 1.4e-07 / 1.7e-07 |
| VRR_H_S | 3991.1 ± 298.1 | 4020.1 ± 101.8 | 3368.9 ± 237.8 | 0.99 ± 0.08 | **1.18** ± 0.12 | 1.33 | 1.31 | 1.34 | 1.7e-07 / 1.9e-07 | 9.1e-08 / 1.5e-07 |
| VRR_P_G | 10577.1 ± 806.0 | 6892.9 ± 660.2 | 4632.2 ± 162.9 | 1.53 ± 0.19 | **2.28** ± 0.19 | 1.77 | 2.10 | 2.29 | 2.2e-07 / 1.7e-07 | 2.2e-07 / 2.2e-07 |
| VRR_S_H | 4066.4 ± 169.7 | 3971.5 ± 90.2 | 3208.5 ± 392.4 | 1.02 ± 0.05 | **1.27** ± 0.16 | 1.44 | 1.39 | 1.37 | 2.9e-07 / 1.4e-07 | 2.0e-07 / 1.4e-07 |
| VRR_D_G | 34957.3 ± 2422.9 | 22346.1 ± 950.2 | 16211.7 ± 351.9 | 1.56 ± 0.13 | **2.16** ± 0.16 | 1.87 | 1.85 | 2.17 | 1.2e-07 / 2.0e-07 | 1.1e-07 / 2.4e-07 |
| VRR_F_F | 42793.0 ± 393.4 | 29015.6 ± 864.2 | 14428.3 ± 272.9 | 1.47 ± 0.05 | **2.97** ± 0.06 | 2.38 | 2.37 | 2.91 | 1.8e-07 / 3.3e-07 | 9.2e-08 / 2.8e-07 |
| VRR_G_D | 43589.1 ± 4010.8 | 22060.8 ± 653.9 | 12377.5 ± 657.5 | 1.98 ± 0.19 | **3.52** ± 0.37 | 2.60 | 2.82 | 3.58 | 1.3e-07 / 2.4e-07 | 1.0e-07 / 3.0e-07 |
| VRR_H_P | 28336.2 ± 2482.3 | 11488.3 ± 246.2 | 6618.4 ± 248.1 | 2.47 ± 0.22 | **4.28** ± 0.41 | 3.20 | 3.66 | 4.18 | 1.6e-07 / 2.2e-07 | 1.0e-07 / 2.7e-07 |
| VRR_I_S | 8502.3 ± 294.1 | 7782.4 ± 215.9 | 4698.9 ± 230.0 | 1.09 ± 0.05 | **1.81** ± 0.11 | 1.67 | 1.87 | 1.83 | 1.0e-07 / 1.1e-07 | 9.5e-08 / 1.5e-07 |
| VRR_P_H | 21488.5 ± 1164.3 | 12636.3 ± 416.1 | 7646.9 ± 287.0 | 1.70 ± 0.11 | **2.81** ± 0.19 | 1.96 | 2.22 | 2.74 | 1.3e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_S_I | 8326.9 ± 443.2 | 7766.8 ± 327.3 | 4636.7 ± 68.2 | 1.07 ± 0.07 | **1.80** ± 0.10 | 1.47 | 1.80 | 1.79 | 1.3e-07 / 1.7e-07 | 1.2e-07 / 2.2e-07 |
| VRR_D_H | 72330.6 ± 906.2 | 31846.8 ± 981.2 | 29471.8 ± 405.6 | 2.27 ± 0.08 | **2.45** ± 0.05 | 2.34 | 2.41 | 2.07 | 1.7e-07 / 2.2e-07 | 2.1e-07 / 2.0e-07 |
| VRR_F_G | 100281.1 ± 737.9 | 57414.1 ± 614.3 | 21568.4 ± 1890.2 | 1.75 ± 0.02 | **4.65** ± 0.41 | 3.34 | 3.32 | 4.89 | 1.6e-07 / 2.4e-07 | 1.0e-07 / 3.2e-07 |
| VRR_G_F | 123762.3 ± 927.3 | 58135.3 ± 879.4 | 17035.9 ± 777.3 | 2.13 ± 0.04 | **7.26** ± 0.34 | 4.85 | 4.82 | 7.02 | 1.3e-07 / 3.2e-07 | 1.2e-07 / 3.7e-07 |
| VRR_H_D | 108409.0 ± 809.9 | 32449.4 ± 612.5 | 23410.0 ± 12888.2 | 3.34 ± 0.07 | **4.63** ± 2.55 | 4.88 | 5.04 | 6.09 | 1.5e-07 / 3.5e-07 | 2.8e-07 / 3.6e-07 |
| VRR_I_P | 64058.0 ± 970.8 | 22620.6 ± 777.3 | 13095.1 ± 809.6 | 2.83 ± 0.11 | **4.89** ± 0.31 | 4.02 | 4.27 | 5.03 | 9.5e-08 / 2.4e-07 | 6.7e-08 / 2.9e-07 |
| VRR_J_S | 14190.4 ± 189.2 | 14804.6 ± 310.4 | 7246.8 ± 97.9 | 0.96 ± 0.02 | **1.96** ± 0.04 | 1.62 | 1.92 | 1.94 | 8.9e-08 / 1.6e-07 | 9.3e-08 / 1.6e-07 |
| VRR_P_I | 36426.6 ± 1563.5 | 23728.8 ± 618.8 | 15002.5 ± 407.8 | 1.54 ± 0.08 | **2.43** ± 0.12 | 1.91 | 2.05 | 2.41 | 1.3e-07 / 2.1e-07 | 1.9e-07 / 2.1e-07 |
| VRR_S_J | 14402.9 ± 605.7 | 14933.7 ± 293.8 | 7351.0 ± 156.4 | 0.96 ± 0.04 | **1.96** ± 0.09 | 1.70 | 2.00 | 1.98 | 1.8e-07 / 1.7e-07 | 1.8e-07 / 1.8e-07 |
| VRR_D_I | 125412.6 ± 393.6 | 49287.6 ± 3319.5 | 30587.4 ± 795.6 | 2.54 ± 0.17 | **4.10** ± 0.11 | 2.76 | 2.84 | 4.10 | 8.6e-08 / 2.1e-07 | 9.4e-08 / 2.5e-07 |
| VRR_F_H | 196133.0 ± 567.8 | 87708.0 ± 491.6 | 49163.9 ± 749.8 | 2.24 ± 0.01 | **3.99** ± 0.06 | 3.57 | 3.70 | 3.98 | 9.1e-08 / 2.7e-07 | 1.4e-07 / 3.1e-07 |
| VRR_G_G | 221023.4 ± 522.5 | 140616.8 ± 8236.4 | 33861.8 ± 1541.2 | 1.57 ± 0.09 | **6.53** ± 0.30 | 4.86 | 4.75 | 6.80 | 1.3e-07 / 3.0e-07 | 1.6e-07 / 3.4e-07 |
| VRR_H_F | 225300.8 ± 868.6 | 87810.0 ± 1559.5 | 25925.5 ± 1317.1 | 2.57 ± 0.05 | **8.69** ± 0.44 | 5.86 | 5.95 | 8.32 | 7.1e-08 / 3.3e-07 | 2.1e-07 / 3.9e-07 |
| VRR_I_D | 195467.3 ± 232.3 | 66849.6 ± 38431.0 | 21731.6 ± 1558.9 | 2.92 ± 1.68 | **8.99** ± 0.65 | 6.34 | 6.87 | 8.85 | 9.7e-08 / 4.1e-07 | 2.2e-07 / 4.9e-07 |
| VRR_J_P | 105363.8 ± 268.3 | 36154.8 ± 932.7 | 17852.9 ± 553.7 | 2.91 ± 0.08 | **5.90** ± 0.18 | 4.60 | 4.91 | 5.92 | 1.9e-07 / 2.7e-07 | 1.9e-07 / 2.6e-07 |
| VRR_K_S | 23410.8 ± 514.2 | 25324.7 ± 759.6 | 10863.0 ± 475.9 | 0.92 ± 0.03 | **2.16** ± 0.11 | 1.77 | 1.97 | 2.17 | 1.2e-07 / 1.8e-07 | 1.2e-07 / 2.4e-07 |
| VRR_P_J | 71623.1 ± 553.2 | 36690.4 ± 418.7 | 21829.4 ± 658.1 | 1.95 ± 0.03 | **3.28** ± 0.10 | 2.71 | 2.94 | 3.23 | 8.9e-08 / 1.8e-07 | 8.6e-08 / 3.1e-07 |
| VRR_S_K | 23005.4 ± 558.6 | 25570.9 ± 587.5 | 10713.2 ± 217.1 | 0.90 ± 0.03 | **2.15** ± 0.07 | 1.75 | 1.87 | 2.13 | 1.1e-07 / 1.4e-07 | 1.0e-07 / 1.6e-07 |
| VRR_P_S_SAMECENTER | 349.2 ± 69.9 | 330.4 ± 44.9 | 310.6 ± 5.6 | 1.06 ± 0.26 | **1.12** ± 0.23 | 1.05 | 1.02 | 1.04 | 1.1e-07 / 9.0e-08 | 1.1e-07 / 9.0e-08 |
| VRR_S_P_SAMECENTER | 350.6 ± 76.5 | 354.8 ± 52.8 | 310.9 ± 9.4 | 0.99 ± 0.26 | **1.13** ± 0.25 | 1.04 | 0.99 | 1.03 | 1.1e-07 / 9.0e-08 | 1.1e-07 / 9.0e-08 |
| VRR_D_S_SAMECENTER | 624.0 ± 75.0 | 637.3 ± 94.7 | 620.4 ± 27.7 | 0.98 ± 0.19 | **1.01** ± 0.13 | 0.95 | 0.93 | 0.91 | 1.3e-07 / 1.8e-07 | 1.3e-07 / 1.8e-07 |
| VRR_P_P_SAMECENTER | 788.6 ± 118.1 | 793.4 ± 144.3 | 790.4 ± 60.6 | 0.99 ± 0.23 | **1.00** ± 0.17 | 0.94 | 0.99 | 0.94 | 1.3e-07 / 1.8e-07 | 1.3e-07 / 1.8e-07 |
| VRR_S_D_SAMECENTER | 642.2 ± 90.0 | 644.2 ± 117.0 | 640.0 ± 43.2 | 1.00 ± 0.23 | **1.00** ± 0.16 | 0.96 | 0.97 | 0.91 | 1.3e-07 / 1.8e-07 | 1.3e-07 / 1.8e-07 |
| VRR_D_P_SAMECENTER | 1127.1 ± 63.0 | 1338.6 ± 160.6 | 1481.4 ± 59.6 | 0.84 ± 0.11 | **0.76** ± 0.05 | 0.76 | 0.76 | 0.78 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| VRR_F_S_SAMECENTER | 1141.2 ± 125.6 | 1166.2 ± 111.2 | 1189.4 ± 84.8 | 0.98 ± 0.14 | **0.96** ± 0.13 | 0.99 | 0.97 | 0.94 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| VRR_P_D_SAMECENTER | 1075.9 ± 155.3 | 1157.2 ± 175.0 | 1433.9 ± 114.7 | 0.93 ± 0.19 | **0.75** ± 0.12 | 0.78 | 0.74 | 0.74 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| VRR_S_F_SAMECENTER | 1118.8 ± 120.8 | 1158.6 ± 88.6 | 1188.8 ± 98.4 | 0.97 ± 0.13 | **0.94** ± 0.13 | 0.94 | 0.90 | 0.89 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| VRR_D_D_SAMECENTER | 1768.1 ± 196.6 | 1915.7 ± 194.9 | 1952.4 ± 60.9 | 0.92 ± 0.14 | **0.91** ± 0.10 | 0.97 | 0.99 | 0.92 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_F_P_SAMECENTER | 1590.9 ± 86.6 | 1707.1 ± 38.3 | 1862.2 ± 126.8 | 0.93 ± 0.05 | **0.85** ± 0.07 | 0.89 | 0.98 | 0.84 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_G_S_SAMECENTER | 1425.7 ± 136.1 | 1317.9 ± 74.8 | 1492.3 ± 141.3 | 1.08 ± 0.12 | **0.96** ± 0.13 | 1.00 | 1.01 | 0.98 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_P_F_SAMECENTER | 1622.9 ± 276.0 | 1602.9 ± 271.7 | 1888.0 ± 151.0 | 1.01 ± 0.24 | **0.86** ± 0.16 | 1.03 | 1.04 | 0.89 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_S_G_SAMECENTER | 1381.5 ± 101.8 | 1371.3 ± 37.1 | 1455.7 ± 138.1 | 1.01 ± 0.08 | **0.95** ± 0.11 | 0.98 | 0.95 | 0.97 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_D_F_SAMECENTER | 4163.1 ± 240.0 | 3692.7 ± 160.6 | 3371.2 ± 325.7 | 1.13 ± 0.08 | **1.23** ± 0.14 | 1.11 | 1.07 | 1.30 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_F_D_SAMECENTER | 4074.3 ± 287.0 | 3792.9 ± 285.9 | 2887.6 ± 99.3 | 1.07 ± 0.11 | **1.41** ± 0.11 | 1.03 | 0.97 | 1.34 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_G_P_SAMECENTER | 2326.1 ± 54.3 | 2624.1 ± 220.8 | 2193.0 ± 35.4 | 0.89 ± 0.08 | **1.06** ± 0.03 | 0.96 | 0.89 | 1.04 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_H_S_SAMECENTER | 2100.3 ± 475.1 | 2101.3 ± 444.5 | 2162.5 ± 417.8 | 1.00 ± 0.31 | **0.97** ± 0.29 | 0.91 | 0.94 | 1.01 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_P_G_SAMECENTER | 2478.0 ± 172.2 | 2560.6 ± 279.8 | 2801.3 ± 323.0 | 0.97 ± 0.13 | **0.88** ± 0.12 | 1.08 | 0.89 | 1.04 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_S_H_SAMECENTER | 1814.1 ± 219.4 | 1850.2 ± 184.8 | 1858.7 ± 249.2 | 0.98 ± 0.15 | **0.98** ± 0.18 | 0.94 | 0.88 | 1.02 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_D_G_SAMECENTER | 9783.7 ± 270.4 | 9333.8 ± 443.7 | 7177.1 ± 540.1 | 1.05 ± 0.06 | **1.36** ± 0.11 | 1.03 | 1.01 | 1.33 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_F_F_SAMECENTER | 10529.9 ± 644.7 | 9851.0 ± 695.6 | 7662.5 ± 406.9 | 1.07 ± 0.10 | **1.37** ± 0.11 | 1.00 | 0.95 | 1.41 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_G_D_SAMECENTER | 8897.5 ± 478.4 | 9678.4 ± 601.9 | 7083.4 ± 370.5 | 0.92 ± 0.08 | **1.26** ± 0.09 | 0.95 | 0.88 | 1.23 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_H_P_SAMECENTER | 5497.0 ± 351.0 | 5246.9 ± 241.0 | 3739.2 ± 113.1 | 1.05 ± 0.08 | **1.47** ± 0.10 | 0.92 | 1.11 | 1.46 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_I_S_SAMECENTER | 2419.8 ± 425.2 | 2279.6 ± 291.6 | 2069.6 ± 109.5 | 1.06 ± 0.23 | **1.17** ± 0.21 | 0.93 | 1.20 | 1.15 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_P_H_SAMECENTER | 5633.3 ± 225.7 | 5396.5 ± 239.5 | 3724.2 ± 193.2 | 1.04 ± 0.06 | **1.51** ± 0.10 | 0.88 | 1.12 | 1.51 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_S_I_SAMECENTER | 2251.7 ± 119.4 | 2364.5 ± 139.3 | 2075.0 ± 75.4 | 0.95 ± 0.08 | **1.09** ± 0.07 | 0.84 | 1.11 | 1.05 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_D_H_SAMECENTER | 15228.7 ± 369.3 | 14997.4 ± 220.8 | 9090.2 ± 314.8 | 1.02 ± 0.03 | **1.68** ± 0.07 | 1.03 | 1.02 | 1.62 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.8e-07 |
| VRR_F_G_SAMECENTER | 16019.2 ± 317.0 | 15756.8 ± 203.5 | 8075.1 ± 131.6 | 1.02 ± 0.02 | **1.98** ± 0.05 | 1.01 | 0.99 | 1.98 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.4e-07 |
| VRR_G_F_SAMECENTER | 16514.5 ± 617.5 | 16284.8 ± 435.3 | 8246.9 ± 555.6 | 1.01 ± 0.05 | **2.00** ± 0.15 | 1.01 | 1.04 | 1.95 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.4e-07 |
| VRR_H_D_SAMECENTER | 14537.2 ± 155.5 | 14500.0 ± 251.7 | 9748.0 ± 718.7 | 1.00 ± 0.02 | **1.49** ± 0.11 | 1.05 | 0.98 | 1.58 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.8e-07 |
| VRR_I_P_SAMECENTER | 10755.0 ± 316.6 | 10484.3 ± 570.6 | 7891.0 ± 233.5 | 1.03 ± 0.06 | **1.36** ± 0.06 | 1.02 | 1.01 | 1.35 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.8e-07 |
| VRR_J_S_SAMECENTER | 4946.5 ± 214.4 | 4592.1 ± 370.4 | 4151.2 ± 534.9 | 1.08 ± 0.10 | **1.19** ± 0.16 | 1.05 | 1.24 | 1.25 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| VRR_P_I_SAMECENTER | 10841.2 ± 340.9 | 11498.1 ± 397.9 | 7986.5 ± 378.1 | 0.94 ± 0.04 | **1.36** ± 0.08 | 0.97 | 1.02 | 1.34 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.8e-07 |
| VRR_S_J_SAMECENTER | 4809.3 ± 450.1 | 4479.7 ± 230.0 | 3908.9 ± 398.4 | 1.07 ± 0.11 | **1.23** ± 0.17 | 1.03 | 1.27 | 1.19 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| VRR_D_I_SAMECENTER | 21242.9 ± 437.6 | 21220.2 ± 576.4 | 11305.7 ± 308.1 | 1.00 ± 0.03 | **1.88** ± 0.06 | 1.00 | 1.04 | 1.66 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_F_H_SAMECENTER | 23128.2 ± 596.1 | 23218.3 ± 488.2 | 13965.1 ± 1458.1 | 1.00 ± 0.03 | **1.66** ± 0.18 | 1.02 | 0.99 | 1.74 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_G_G_SAMECENTER | 23398.7 ± 625.2 | 23794.7 ± 278.3 | 13572.2 ± 1083.3 | 0.98 ± 0.03 | **1.72** ± 0.15 | 1.01 | 1.03 | 1.65 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_H_F_SAMECENTER | 23229.6 ± 297.0 | 23078.3 ± 234.9 | 14068.0 ± 1513.0 | 1.01 ± 0.02 | **1.65** ± 0.18 | 1.01 | 1.05 | 1.58 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_I_D_SAMECENTER | 21193.1 ± 250.5 | 21153.6 ± 204.8 | 11677.9 ± 983.2 | 1.00 ± 0.02 | **1.81** ± 0.15 | 1.01 | 1.06 | 1.83 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_J_P_SAMECENTER | 16987.9 ± 460.0 | 17484.1 ± 608.1 | 11192.6 ± 352.1 | 0.97 ± 0.04 | **1.52** ± 0.06 | 1.04 | 1.00 | 1.49 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_K_S_SAMECENTER | 7646.1 ± 226.0 | 8488.1 ± 485.3 | 5649.9 ± 215.3 | 0.90 ± 0.06 | **1.35** ± 0.07 | 1.12 | 1.21 | 1.31 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| VRR_P_J_SAMECENTER | 17972.7 ± 273.4 | 18213.3 ± 197.6 | 11698.4 ± 637.5 | 0.99 ± 0.02 | **1.54** ± 0.09 | 1.06 | 1.04 | 1.54 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_S_K_SAMECENTER | 7911.6 ± 477.7 | 8755.0 ± 511.5 | 5705.8 ± 205.4 | 0.90 ± 0.08 | **1.39** ± 0.10 | 1.14 | 1.28 | 1.34 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_P_P | 803.9 ± 108.7 | 712.7 ± 101.1 | 814.9 ± 43.8 | 1.13 ± 0.22 | **0.99** ± 0.14 | 1.08 | 1.12 | 0.92 | 1.4e-07 / 2.7e-07 | 1.4e-07 / 2.7e-07 |
| HRR_D_P | 1299.4 ± 113.4 | 1251.6 ± 85.4 | 1375.3 ± 56.9 | 1.04 ± 0.11 | **0.94** ± 0.09 | 1.05 | 1.05 | 0.90 | 1.6e-07 / 2.1e-07 | 1.2e-07 / 2.1e-07 |
| HRR_P_D | 1278.6 ± 91.2 | 1276.5 ± 150.9 | 1441.1 ± 184.4 | 1.00 ± 0.14 | **0.89** ± 0.13 | 1.05 | 1.04 | 0.89 | 1.4e-07 / 6.4e-07 | 1.4e-07 / 6.4e-07 |
| HRR_D_D | 3776.2 ± 51.5 | 3258.3 ± 121.8 | 2427.1 ± 80.4 | 1.16 ± 0.05 | **1.56** ± 0.06 | 1.32 | 1.53 | 1.52 | 1.5e-07 / 2.3e-07 | 1.5e-07 / 3.9e-07 |
| HRR_F_P | 2633.3 ± 196.9 | 2418.1 ± 103.5 | 2200.3 ± 118.9 | 1.09 ± 0.09 | **1.20** ± 0.11 | 1.18 | 1.17 | 1.21 | 1.5e-07 / 3.8e-07 | 1.2e-07 / 3.8e-07 |
| HRR_P_F | 2563.1 ± 230.8 | 2543.2 ± 195.9 | 2405.2 ± 116.3 | 1.01 ± 0.12 | **1.07** ± 0.11 | 1.14 | 1.24 | 1.14 | 2.1e-07 / 7.3e-07 | 1.9e-07 / 5.1e-07 |
| HRR_D_F | 6839.7 ± 468.2 | 6872.1 ± 282.5 | 4034.0 ± 163.2 | 1.00 ± 0.08 | **1.70** ± 0.13 | 1.15 | 1.34 | 1.67 | 4.0e-07 / 1.9e-06 | 4.7e-07 / 1.4e-06 |
| HRR_F_D | 6779.6 ± 184.3 | 6826.3 ± 214.3 | 4027.8 ± 120.6 | 0.99 ± 0.04 | **1.68** ± 0.07 | 1.21 | 1.40 | 1.65 | 1.7e-07 / 5.8e-07 | 1.8e-07 / 4.3e-07 |
| HRR_G_P | 5717.8 ± 386.2 | 6319.5 ± 93.9 | 3589.5 ± 124.1 | 0.90 ± 0.06 | **1.59** ± 0.12 | 1.34 | 1.44 | 1.52 | 1.5e-07 / 4.2e-07 | 1.5e-07 / 2.6e-07 |
| HRR_P_G | 5862.8 ± 421.8 | 6243.6 ± 164.6 | 3665.7 ± 102.6 | 0.94 ± 0.07 | **1.60** ± 0.12 | 1.37 | 1.51 | 1.56 | 2.7e-07 / 5.7e-07 | 2.7e-07 / 5.7e-07 |
| HRR_D_G | 14948.1 ± 1237.7 | 13914.9 ± 341.8 | 6800.3 ± 107.1 | 1.07 ± 0.09 | **2.20** ± 0.19 | 1.36 | 1.63 | 2.21 | 2.7e-07 / 9.9e-07 | 2.0e-07 / 8.9e-07 |
| HRR_F_F | 16168.2 ± 591.8 | 16830.7 ± 398.6 | 9590.7 ± 748.8 | 0.96 ± 0.04 | **1.69** ± 0.15 | 1.22 | 1.51 | 1.68 | 1.3e-07 / 6.7e-07 | 1.3e-07 / 3.3e-07 |
| HRR_G_D | 14125.5 ± 421.5 | 13797.9 ± 660.3 | 6756.3 ± 71.1 | 1.02 ± 0.06 | **2.09** ± 0.07 | 1.31 | 1.51 | 2.10 | 1.4e-07 / 8.3e-07 | 1.5e-07 / 4.2e-07 |
| HRR_H_P | 10625.1 ± 489.0 | 10779.9 ± 512.1 | 5849.1 ± 126.8 | 0.99 ± 0.07 | **1.82** ± 0.09 | 1.32 | 1.55 | 1.80 | 9.7e-08 / 5.2e-07 | 1.1e-07 / 3.8e-07 |
| HRR_P_H | 10800.1 ± 409.3 | 10974.5 ± 248.1 | 6108.8 ± 233.2 | 0.98 ± 0.04 | **1.77** ± 0.10 | 1.28 | 1.53 | 1.75 | 1.6e-07 / 5.2e-07 | 1.6e-07 / 5.2e-07 |
| HRR_D_H | 25195.1 ± 422.9 | 23055.8 ± 1114.5 | 14061.7 ± 942.6 | 1.09 ± 0.06 | **1.79** ± 0.12 | 1.34 | 1.25 | 1.85 | 2.6e-07 / 9.5e-07 | 2.5e-07 / 9.5e-07 |
| HRR_F_G | 29547.9 ± 536.0 | 29214.9 ± 5030.9 | 14504.2 ± 506.6 | 1.01 ± 0.18 | **2.04** ± 0.08 | 1.35 | 1.39 | 1.97 | 4.3e-07 / 2.8e-06 | 2.6e-07 / 3.2e-06 |
| HRR_G_F | 29840.9 ± 406.3 | 26261.5 ± 687.9 | 14556.4 ± 426.0 | 1.14 ± 0.03 | **2.05** ± 0.07 | 1.36 | 1.39 | 2.02 | 1.1e-07 / 8.6e-07 | 8.4e-08 / 4.8e-07 |
| HRR_H_D | 24477.4 ± 481.4 | 24407.0 ± 1093.3 | 13226.6 ± 826.4 | 1.00 ± 0.05 | **1.85** ± 0.12 | 1.21 | 1.34 | 1.84 | 8.2e-08 / 7.8e-07 | 8.1e-08 / 6.1e-07 |
| HRR_I_P | 19649.4 ± 535.1 | 19802.3 ± 666.0 | 9519.3 ± 163.3 | 0.99 ± 0.04 | **2.06** ± 0.07 | 1.46 | 1.56 | 2.08 | 7.6e-08 / 5.2e-07 | 8.4e-08 / 4.0e-07 |
| HRR_P_I | 19350.1 ± 634.7 | 20636.3 ± 1287.6 | 9597.4 ± 418.7 | 0.94 ± 0.07 | **2.02** ± 0.11 | 1.45 | 1.62 | 2.01 | 2.5e-07 / 5.3e-07 | 2.0e-07 / 4.1e-07 |
| HRR_D_I | 41195.8 ± 464.5 | 37545.7 ± 600.2 | 18913.9 ± 1570.9 | 1.10 ± 0.02 | **2.18** ± 0.18 | 1.49 | 1.53 | 2.25 | 1.1e-07 / 6.8e-07 | 1.6e-07 / 6.8e-07 |
| HRR_F_H | 44384.2 ± 522.3 | 41562.0 ± 1648.7 | 17804.0 ± 1423.5 | 1.07 ± 0.04 | **2.49** ± 0.20 | 1.44 | 1.45 | 2.58 | 1.8e-07 / 2.3e-06 | 2.3e-07 / 3.0e-06 |
| HRR_G_G | 48228.9 ± 3316.8 | 42846.5 ± 863.9 | 18788.7 ± 682.1 | 1.13 ± 0.08 | **2.57** ± 0.20 | 1.45 | 1.49 | 2.52 | 8.3e-08 / 5.5e-07 | 7.0e-08 / 4.1e-07 |
| HRR_H_F | 43473.3 ± 839.2 | 41025.2 ± 917.9 | 18153.0 ± 1254.5 | 1.06 ± 0.03 | **2.39** ± 0.17 | 1.41 | 1.43 | 2.40 | 1.6e-07 / 8.6e-07 | 1.3e-07 / 5.4e-07 |
| HRR_I_D | 41557.3 ± 477.5 | 37146.3 ± 612.3 | 23904.9 ± 11601.8 | 1.12 ± 0.02 | **1.74** ± 0.84 | 1.55 | 1.57 | 2.28 | 1.1e-07 / 6.9e-07 | 1.0e-07 / 7.0e-07 |
| HRR_J_P | 32259.6 ± 1264.3 | 32563.9 ± 271.5 | 16343.8 ± 738.5 | 0.99 ± 0.04 | **1.97** ± 0.12 | 1.49 | 1.58 | 1.88 | 1.3e-07 / 5.9e-07 | 1.3e-07 / 6.7e-07 |
| HRR_P_J | 33062.7 ± 767.7 | 33002.0 ± 633.3 | 15889.9 ± 615.4 | 1.00 ± 0.03 | **2.08** ± 0.09 | 1.53 | 1.67 | 2.06 | 1.4e-07 / 3.5e-07 | 1.0e-07 / 2.4e-07 |
| HRR_P_P_SAMECENTER | 665.7 ± 93.7 | 670.0 ± 92.5 | 697.4 ± 30.7 | 0.99 ± 0.20 | **0.95** ± 0.14 | 1.00 | 0.98 | 0.92 | 1.3e-07 / 1.8e-07 | 1.3e-07 / 1.8e-07 |
| HRR_D_P_SAMECENTER | 1168.3 ± 122.9 | 1158.9 ± 142.3 | 984.4 ± 62.5 | 1.01 ± 0.16 | **1.19** ± 0.15 | 0.95 | 0.94 | 1.07 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| HRR_P_D_SAMECENTER | 1189.1 ± 184.4 | 1202.6 ± 108.3 | 994.8 ± 56.8 | 0.99 ± 0.18 | **1.20** ± 0.20 | 1.01 | 0.99 | 1.13 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| HRR_D_D_SAMECENTER | 1560.5 ± 63.4 | 1416.3 ± 98.3 | 1436.5 ± 51.2 | 1.10 ± 0.09 | **1.09** ± 0.06 | 1.03 | 1.01 | 1.05 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| HRR_F_P_SAMECENTER | 1562.9 ± 148.3 | 1467.5 ± 99.2 | 1439.5 ± 62.5 | 1.07 ± 0.12 | **1.09** ± 0.11 | 1.04 | 1.03 | 1.01 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| HRR_P_F_SAMECENTER | 1538.5 ± 84.6 | 1556.7 ± 208.8 | 1449.5 ± 106.6 | 0.99 ± 0.14 | **1.06** ± 0.10 | 1.04 | 1.01 | 0.96 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| HRR_D_F_SAMECENTER | 2207.8 ± 165.8 | 2219.3 ± 95.5 | 2153.0 ± 120.7 | 0.99 ± 0.09 | **1.03** ± 0.10 | 0.98 | 0.92 | 0.95 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_F_D_SAMECENTER | 2185.8 ± 146.5 | 2185.3 ± 136.4 | 2175.1 ± 128.2 | 1.00 ± 0.09 | **1.00** ± 0.09 | 1.00 | 0.98 | 0.93 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_G_P_SAMECENTER | 2048.7 ± 139.9 | 1945.5 ± 183.2 | 2128.1 ± 106.3 | 1.05 ± 0.12 | **0.96** ± 0.08 | 0.95 | 0.95 | 0.94 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_P_G_SAMECENTER | 2144.3 ± 206.0 | 2146.8 ± 197.8 | 2029.4 ± 86.4 | 1.00 ± 0.13 | **1.06** ± 0.11 | 0.93 | 0.96 | 0.97 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_D_G_SAMECENTER | 3352.7 ± 129.2 | 3398.7 ± 198.8 | 3179.7 ± 87.4 | 0.99 ± 0.07 | **1.05** ± 0.05 | 0.90 | 1.04 | 1.02 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_F_F_SAMECENTER | 3373.7 ± 225.5 | 3493.4 ± 233.2 | 3341.1 ± 164.2 | 0.97 ± 0.09 | **1.01** ± 0.08 | 0.96 | 1.04 | 1.00 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_G_D_SAMECENTER | 3291.7 ± 248.0 | 3330.2 ± 110.6 | 3195.5 ± 81.4 | 0.99 ± 0.08 | **1.03** ± 0.08 | 0.97 | 1.05 | 1.01 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_H_P_SAMECENTER | 3309.7 ± 313.3 | 3226.3 ± 253.0 | 3047.3 ± 108.7 | 1.03 ± 0.13 | **1.09** ± 0.11 | 0.97 | 1.11 | 1.04 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_P_H_SAMECENTER | 3237.7 ± 165.9 | 3177.3 ± 186.0 | 3014.6 ± 144.6 | 1.02 ± 0.08 | **1.07** ± 0.08 | 1.02 | 1.15 | 1.05 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_D_H_SAMECENTER | 5604.2 ± 271.1 | 5727.6 ± 313.2 | 4832.7 ± 178.6 | 0.98 ± 0.07 | **1.16** ± 0.07 | 0.97 | 1.10 | 1.11 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_F_G_SAMECENTER | 5643.8 ± 262.4 | 5869.3 ± 218.8 | 5165.0 ± 200.5 | 0.96 ± 0.06 | **1.09** ± 0.07 | 1.01 | 1.06 | 1.04 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_G_F_SAMECENTER | 5763.5 ± 227.6 | 5913.6 ± 349.2 | 4989.7 ± 117.7 | 0.97 ± 0.07 | **1.16** ± 0.05 | 1.05 | 1.18 | 1.14 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_H_D_SAMECENTER | 5353.9 ± 273.9 | 5392.5 ± 255.8 | 4686.2 ± 127.8 | 0.99 ± 0.07 | **1.14** ± 0.07 | 0.99 | 1.09 | 1.11 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_I_P_SAMECENTER | 5227.5 ± 233.1 | 5358.3 ± 347.0 | 4491.2 ± 126.1 | 0.98 ± 0.08 | **1.16** ± 0.06 | 0.95 | 1.09 | 1.15 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_P_I_SAMECENTER | 5247.6 ± 45.7 | 5382.7 ± 158.8 | 4522.0 ± 112.2 | 0.97 ± 0.03 | **1.16** ± 0.03 | 0.95 | 1.01 | 1.13 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_D_I_SAMECENTER | 8938.7 ± 268.0 | 10270.3 ± 70.9 | 7184.4 ± 286.6 | 0.87 ± 0.03 | **1.24** ± 0.06 | 1.17 | 1.22 | 1.28 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_F_H_SAMECENTER | 10099.9 ± 521.1 | 11289.9 ± 441.7 | 7409.7 ± 503.9 | 0.89 ± 0.06 | **1.36** ± 0.12 | 1.21 | 1.26 | 1.38 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_G_G_SAMECENTER | 10175.1 ± 520.7 | 11025.7 ± 579.6 | 7156.3 ± 313.4 | 0.92 ± 0.07 | **1.42** ± 0.10 | 1.08 | 1.23 | 1.41 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_H_F_SAMECENTER | 9616.1 ± 44.4 | 10883.9 ± 346.1 | 7043.5 ± 132.5 | 0.88 ± 0.03 | **1.37** ± 0.03 | 1.11 | 1.18 | 1.37 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_I_D_SAMECENTER | 9062.6 ± 483.3 | 10209.6 ± 577.5 | 6923.7 ± 130.5 | 0.89 ± 0.07 | **1.31** ± 0.07 | 1.16 | 1.27 | 1.30 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_J_P_SAMECENTER | 8915.3 ± 398.5 | 10104.7 ± 228.3 | 6420.0 ± 58.9 | 0.88 ± 0.04 | **1.39** ± 0.06 | 1.19 | 1.23 | 1.38 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_P_J_SAMECENTER | 8959.7 ± 161.4 | 10035.7 ± 300.0 | 6752.6 ± 491.5 | 0.89 ± 0.03 | **1.33** ± 0.10 | 1.21 | 1.24 | 1.39 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |

### 7.2 clang 22.1.8

#### clang 22.1.8, double, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 48.1 ± 3.6 | 47.3 ± 3.7 | 45.7 ± 3.0 | 1.02 ± 0.11 | **1.05** ± 0.11 | 1.04 | 1.05 | 1.02 | 1.2e-16 / 7.7e-17 | 1.2e-16 / 7.7e-17 |
| VRR_S_P | 47.9 ± 3.4 | 47.5 ± 3.8 | 47.2 ± 3.6 | 1.01 ± 0.11 | **1.02** ± 0.11 | 1.05 | 1.05 | 1.01 | 9.6e-17 / 1.4e-16 | 9.6e-17 / 1.4e-16 |
| VRR_D_S | 65.8 ± 6.6 | 66.9 ± 5.8 | 63.9 ± 6.3 | 0.98 ± 0.13 | **1.03** ± 0.15 | 0.99 | 0.98 | 0.82 | 9.6e-17 / 1.3e-16 | 9.6e-17 / 1.3e-16 |
| VRR_P_P | 95.7 ± 2.1 | 76.3 ± 5.4 | 78.1 ± 6.9 | 1.26 ± 0.09 | **1.23** ± 0.11 | 1.18 | 1.23 | 0.85 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_S_D | 67.7 ± 5.9 | 67.3 ± 6.7 | 66.3 ± 5.8 | 1.01 ± 0.13 | **1.02** ± 0.13 | 1.02 | 0.95 | 0.93 | 1.9e-16 / 2.4e-16 | 1.9e-16 / 2.4e-16 |
| VRR_D_P | 404.2 ± 133.6 | 190.7 ± 5.3 | 178.4 ± 6.8 | 2.12 ± 0.70 | **2.27** ± 0.75 | 2.30 | 2.29 | 2.20 | 1.1e-16 / 1.9e-16 | 1.1e-16 / 1.9e-16 |
| VRR_F_S | 145.0 ± 5.8 | 149.5 ± 8.1 | 127.1 ± 6.2 | 0.97 ± 0.07 | **1.14** ± 0.07 | 1.04 | 1.12 | 1.12 | 1.2e-16 / 1.8e-16 | 1.2e-16 / 1.8e-16 |
| VRR_P_D | 312.2 ± 50.3 | 194.6 ± 6.9 | 192.2 ± 5.9 | 1.60 ± 0.26 | **1.62** ± 0.27 | 1.63 | 1.62 | 1.57 | 1.4e-16 / 2.3e-16 | 1.4e-16 / 2.3e-16 |
| VRR_S_F | 142.3 ± 1.1 | 146.2 ± 1.1 | 124.2 ± 1.4 | 0.97 ± 0.01 | **1.15** ± 0.02 | 1.13 | 1.13 | 1.09 | 1.1e-16 / 3.1e-16 | 1.2e-16 / 2.9e-16 |
| VRR_D_D | 1397.0 ± 149.4 | 615.4 ± 33.4 | 441.7 ± 28.0 | 2.27 ± 0.27 | **3.16** ± 0.39 | 2.42 | 3.06 | 3.17 | 2.1e-16 / 3.3e-16 | 2.0e-16 / 2.9e-16 |
| VRR_F_P | 1233.8 ± 58.0 | 412.8 ± 4.8 | 342.5 ± 1.7 | 2.99 ± 0.14 | **3.60** ± 0.17 | 3.32 | 3.60 | 3.62 | 1.8e-16 / 2.2e-16 | 1.2e-16 / 2.2e-16 |
| VRR_G_S | 322.8 ± 2.4 | 304.2 ± 1.1 | 254.6 ± 3.1 | 1.06 ± 0.01 | **1.27** ± 0.02 | 1.26 | 1.27 | 1.28 | 1.0e-16 / 2.4e-16 | 1.4e-16 / 2.4e-16 |
| VRR_P_F | 962.0 ± 145.5 | 416.8 ± 21.8 | 411.0 ± 48.3 | 2.31 ± 0.37 | **2.34** ± 0.45 | 2.36 | 2.40 | 2.33 | 1.4e-16 / 5.1e-16 | 1.8e-16 / 3.8e-16 |
| VRR_S_G | 360.1 ± 23.0 | 319.7 ± 11.1 | 261.2 ± 14.5 | 1.13 ± 0.08 | **1.38** ± 0.12 | 1.38 | 1.38 | 1.37 | 1.4e-16 / 4.6e-16 | 1.4e-16 / 3.7e-16 |
| VRR_D_F | 3258.9 ± 126.2 | 2238.9 ± 87.2 | 1954.3 ± 791.0 | 1.46 ± 0.08 | **1.67** ± 0.68 | 1.62 | 2.16 | 2.01 | 2.8e-16 / 4.4e-16 | 5.1e-16 / 4.5e-16 |
| VRR_F_D | 3568.3 ± 382.4 | 1919.2 ± 28.0 | 1184.7 ± 60.3 | 1.86 ± 0.20 | **3.01** ± 0.36 | 2.13 | 3.02 | 2.99 | 1.7e-16 / 2.8e-16 | 3.8e-16 / 1.7e-16 |
| VRR_G_P | 2458.2 ± 75.7 | 1017.2 ± 64.0 | 653.3 ± 25.3 | 2.42 ± 0.17 | **3.76** ± 0.19 | 2.86 | 3.74 | 3.78 | 1.4e-16 / 2.0e-16 | 3.0e-16 / 1.7e-16 |
| VRR_H_S | 689.0 ± 55.4 | 601.4 ± 5.2 | 477.8 ± 3.1 | 1.15 ± 0.09 | **1.44** ± 0.12 | 1.45 | 1.46 | 1.47 | 1.0e-16 / 1.8e-16 | 1.8e-16 / 1.8e-16 |
| VRR_P_G | 1921.6 ± 255.4 | 1013.9 ± 48.5 | 925.7 ± 87.0 | 1.90 ± 0.27 | **2.08** ± 0.34 | 1.99 | 2.00 | 2.03 | 3.1e-16 / 4.8e-16 | 2.2e-16 / 4.4e-16 |
| VRR_S_H | 678.5 ± 47.9 | 599.4 ± 9.1 | 476.5 ± 4.6 | 1.13 ± 0.08 | **1.42** ± 0.10 | 1.42 | 1.41 | 1.41 | 2.9e-16 / 4.0e-16 | 1.7e-16 / 4.0e-16 |
| VRR_D_G | 6206.5 ± 140.4 | 4382.0 ± 181.4 | 3300.7 ± 36.3 | 1.42 ± 0.07 | **1.88** ± 0.05 | 1.55 | 2.11 | 1.87 | 1.9e-16 / 5.4e-16 | 1.4e-16 / 7.3e-16 |
| VRR_F_F | 7803.7 ± 261.0 | 5151.7 ± 68.5 | 2769.7 ± 161.6 | 1.51 ± 0.05 | **2.82** ± 0.19 | 1.77 | 2.89 | 2.83 | 1.2e-16 / 3.5e-16 | 1.9e-16 / 3.3e-16 |
| VRR_G_D | 6781.9 ± 506.9 | 3585.3 ± 65.3 | 2080.9 ± 123.6 | 1.89 ± 0.15 | **3.26** ± 0.31 | 1.94 | 3.12 | 3.27 | 1.4e-16 / 3.8e-16 | 1.6e-16 / 2.6e-16 |
| VRR_H_P | 4597.8 ± 171.3 | 2251.4 ± 67.5 | 1198.6 ± 128.1 | 2.04 ± 0.10 | **3.84** ± 0.43 | 2.51 | 3.93 | 3.80 | 1.6e-16 / 2.0e-16 | 2.2e-16 / 1.7e-16 |
| VRR_I_S | 1201.8 ± 136.3 | 1057.5 ± 39.8 | 758.4 ± 23.7 | 1.14 ± 0.14 | **1.58** ± 0.19 | 1.53 | 1.60 | 1.60 | 2.9e-16 / 1.7e-16 | 1.9e-16 / 3.1e-16 |
| VRR_P_H | 3304.5 ± 356.0 | 2049.3 ± 66.1 | 1636.3 ± 63.3 | 1.61 ± 0.18 | **2.02** ± 0.23 | 1.67 | 2.06 | 2.01 | 1.3e-16 / 4.7e-16 | 1.2e-16 / 4.7e-16 |
| VRR_S_I | 1248.5 ± 65.0 | 1067.1 ± 22.4 | 759.1 ± 26.9 | 1.17 ± 0.07 | **1.64** ± 0.10 | 1.64 | 1.65 | 1.62 | 1.2e-16 / 4.9e-16 | 1.4e-16 / 4.9e-16 |
| VRR_D_H | 11469.3 ± 71.9 | 7403.1 ± 620.9 | 5051.4 ± 511.3 | 1.55 ± 0.13 | **2.27** ± 0.23 | 1.67 | 2.19 | 2.28 | 2.7e-16 / 5.3e-16 | 2.6e-16 / 5.3e-16 |
| VRR_F_G | 15182.2 ± 72.0 | 12012.5 ± 289.7 | 4991.8 ± 95.6 | 1.26 ± 0.03 | **3.04** ± 0.06 | 1.85 | 3.05 | 3.04 | 2.4e-16 / 5.5e-16 | 4.9e-16 / 8.0e-16 |
| VRR_G_F | 17260.6 ± 136.7 | 9288.3 ± 116.3 | 3945.9 ± 292.3 | 1.86 ± 0.03 | **4.37** ± 0.33 | 2.14 | 4.06 | 4.28 | 3.1e-16 / 3.5e-16 | 3.5e-16 / 5.1e-16 |
| VRR_H_D | 15905.6 ± 187.6 | 6133.8 ± 320.9 | 3111.2 ± 97.0 | 2.59 ± 0.14 | **5.11** ± 0.17 | 2.79 | 5.04 | 5.11 | 2.0e-16 / 3.3e-16 | 2.8e-16 / 2.2e-16 |
| VRR_I_P | 9846.3 ± 41.3 | 3684.6 ± 172.1 | 1902.1 ± 88.0 | 2.67 ± 0.13 | **5.18** ± 0.24 | 2.94 | 4.84 | 5.11 | 2.3e-16 / 2.9e-16 | 2.3e-16 / 1.9e-16 |
| VRR_J_S | 2041.9 ± 81.6 | 1861.7 ± 68.7 | 1184.9 ± 9.4 | 1.10 ± 0.06 | **1.72** ± 0.07 | 1.54 | 1.72 | 1.72 | 1.5e-16 / 3.4e-16 | 1.4e-16 / 2.5e-16 |
| VRR_P_I | 5619.4 ± 284.0 | 3904.3 ± 194.7 | 2523.5 ± 176.8 | 1.44 ± 0.10 | **2.23** ± 0.19 | 1.57 | 2.12 | 2.20 | 2.9e-16 / 5.6e-16 | 1.7e-16 / 4.6e-16 |
| VRR_S_J | 2098.4 ± 84.4 | 1909.2 ± 72.6 | 1179.2 ± 25.9 | 1.10 ± 0.06 | **1.78** ± 0.08 | 1.58 | 1.78 | 1.77 | 1.6e-16 / 5.2e-16 | 1.5e-16 / 5.2e-16 |
| VRR_D_I | 18720.2 ± 227.6 | 11375.9 ± 227.6 | 7404.6 ± 402.8 | 1.65 ± 0.04 | **2.53** ± 0.14 | 1.75 | 2.54 | 2.50 | 3.0e-16 / 6.0e-16 | 1.3e-16 / 4.6e-16 |
| VRR_F_H | 26640.9 ± 147.0 | 19180.4 ± 397.6 | 8796.2 ± 1067.0 | 1.39 ± 0.03 | **3.03** ± 0.37 | 1.88 | 3.05 | 3.02 | 2.9e-16 / 5.4e-16 | 2.1e-16 / 1.5e-15 |
| VRR_G_G | 32145.8 ± 220.6 | 20979.8 ± 426.9 | 6996.5 ± 219.4 | 1.53 ± 0.03 | **4.59** ± 0.15 | 2.30 | 4.33 | 4.51 | 2.0e-16 / 4.4e-16 | 2.3e-16 / 9.4e-16 |
| VRR_H_F | 34034.3 ± 153.6 | 15235.5 ± 392.7 | 6161.3 ± 317.3 | 2.23 ± 0.06 | **5.52** ± 0.29 | 2.87 | 5.67 | 5.46 | 2.1e-16 / 3.3e-16 | 2.4e-16 / 3.7e-16 |
| VRR_I_D | 28657.0 ± 267.1 | 9206.2 ± 618.9 | 4486.9 ± 128.2 | 3.11 ± 0.21 | **6.39** ± 0.19 | 3.17 | 6.26 | 6.26 | 2.1e-16 / 4.3e-16 | 2.4e-16 / 2.3e-16 |
| VRR_J_P | 15584.7 ± 220.7 | 5523.1 ± 164.1 | 2867.5 ± 133.3 | 2.82 ± 0.09 | **5.43** ± 0.26 | 3.18 | 5.07 | 5.37 | 1.7e-16 / 3.3e-16 | 2.5e-16 / 2.8e-16 |
| VRR_K_S | 3705.2 ± 211.1 | 3150.0 ± 94.6 | 1716.5 ± 33.8 | 1.18 ± 0.08 | **2.16** ± 0.13 | 1.85 | 2.18 | 2.11 | 1.8e-16 / 2.4e-16 | 2.4e-16 / 2.4e-16 |
| VRR_P_J | 10189.3 ± 37.3 | 5940.6 ± 137.7 | 3748.5 ± 123.5 | 1.72 ± 0.04 | **2.72** ± 0.09 | 1.86 | 2.77 | 2.71 | 2.0e-16 / 6.5e-16 | 2.0e-16 / 4.2e-16 |
| VRR_S_K | 3477.0 ± 90.8 | 3015.4 ± 109.9 | 1696.7 ± 18.6 | 1.15 ± 0.05 | **2.05** ± 0.06 | 1.80 | 2.02 | 2.00 | 3.2e-16 / 5.7e-16 | 2.5e-16 / 5.4e-16 |
| VRR_P_S_SAMECENTER | 45.2 ± 5.2 | 43.7 ± 4.4 | 43.6 ± 3.6 | 1.03 ± 0.16 | **1.04** ± 0.15 | 1.04 | 1.04 | 1.04 | 5.9e-17 / 6.4e-17 | 5.9e-17 / 6.4e-17 |
| VRR_S_P_SAMECENTER | 43.7 ± 3.1 | 43.4 ± 3.3 | 45.5 ± 0.8 | 1.01 ± 0.11 | **0.96** ± 0.07 | 0.99 | 1.00 | 0.96 | 5.9e-17 / 6.4e-17 | 5.9e-17 / 6.4e-17 |
| VRR_D_S_SAMECENTER | 67.1 ± 4.9 | 72.9 ± 6.3 | 66.6 ± 5.2 | 0.92 ± 0.10 | **1.01** ± 0.11 | 1.01 | 1.00 | 0.95 | 9.5e-17 / 2.0e-16 | 9.5e-17 / 2.0e-16 |
| VRR_P_P_SAMECENTER | 75.5 ± 3.6 | 76.0 ± 2.9 | 77.3 ± 3.9 | 0.99 ± 0.06 | **0.98** ± 0.07 | 0.96 | 0.99 | 0.81 | 9.5e-17 / 2.0e-16 | 9.5e-17 / 2.0e-16 |
| VRR_S_D_SAMECENTER | 65.1 ± 5.6 | 70.3 ± 6.2 | 66.2 ± 7.6 | 0.93 ± 0.11 | **0.98** ± 0.14 | 1.01 | 0.93 | 0.96 | 9.5e-17 / 2.0e-16 | 9.5e-17 / 2.0e-16 |
| VRR_D_P_SAMECENTER | 101.8 ± 10.6 | 106.7 ± 10.3 | 103.7 ± 9.9 | 0.95 ± 0.14 | **0.98** ± 0.14 | 1.01 | 1.00 | 0.67 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_F_S_SAMECENTER | 119.3 ± 5.6 | 119.8 ± 8.3 | 121.8 ± 11.4 | 1.00 ± 0.08 | **0.98** ± 0.10 | 1.05 | 1.04 | 0.99 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_P_D_SAMECENTER | 99.8 ± 11.9 | 111.1 ± 35.5 | 106.5 ± 19.9 | 0.90 ± 0.31 | **0.94** ± 0.21 | 1.02 | 1.03 | 0.62 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_S_F_SAMECENTER | 123.0 ± 10.0 | 123.7 ± 10.5 | 127.5 ± 16.9 | 0.99 ± 0.12 | **0.96** ± 0.15 | 1.06 | 0.93 | 0.93 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_D_D_SAMECENTER | 209.2 ± 7.4 | 206.8 ± 11.0 | 214.1 ± 4.7 | 1.01 ± 0.06 | **0.98** ± 0.04 | 0.96 | 0.99 | 0.92 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_F_P_SAMECENTER | 168.0 ± 9.6 | 166.7 ± 10.6 | 164.0 ± 10.5 | 1.01 ± 0.09 | **1.02** ± 0.09 | 0.98 | 0.98 | 0.70 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_G_S_SAMECENTER | 102.2 ± 4.0 | 107.2 ± 11.2 | 96.4 ± 2.3 | 0.95 ± 0.11 | **1.06** ± 0.05 | 1.00 | 1.01 | 0.61 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_P_F_SAMECENTER | 168.8 ± 10.3 | 168.6 ± 9.5 | 164.1 ± 11.2 | 1.00 ± 0.08 | **1.03** ± 0.09 | 0.98 | 0.97 | 0.79 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_S_G_SAMECENTER | 101.8 ± 2.8 | 109.4 ± 16.9 | 102.9 ± 17.4 | 0.93 ± 0.15 | **0.99** ± 0.17 | 0.98 | 0.99 | 0.60 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_D_F_SAMECENTER | 978.1 ± 9.8 | 979.8 ± 15.5 | 951.8 ± 24.6 | 1.00 ± 0.02 | **1.03** ± 0.03 | 1.00 | 1.02 | 1.03 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_F_D_SAMECENTER | 987.2 ± 2.3 | 989.7 ± 7.7 | 972.4 ± 16.2 | 1.00 ± 0.01 | **1.02** ± 0.02 | 1.00 | 1.02 | 1.01 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_G_P_SAMECENTER | 395.0 ± 20.8 | 377.1 ± 7.4 | 382.2 ± 32.3 | 1.05 ± 0.06 | **1.03** ± 0.10 | 1.08 | 1.03 | 1.02 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_H_S_SAMECENTER | 208.0 ± 15.9 | 184.2 ± 7.2 | 201.4 ± 21.9 | 1.13 ± 0.10 | **1.03** ± 0.14 | 1.02 | 1.00 | 0.82 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_P_G_SAMECENTER | 414.5 ± 30.2 | 416.3 ± 58.8 | 396.5 ± 40.4 | 1.00 ± 0.16 | **1.05** ± 0.13 | 1.01 | 1.04 | 1.01 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_S_H_SAMECENTER | 196.3 ± 22.7 | 172.8 ± 9.3 | 187.3 ± 18.7 | 1.14 ± 0.15 | **1.05** ± 0.16 | 1.01 | 0.99 | 0.81 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_D_G_SAMECENTER | 2212.7 ± 190.7 | 2216.8 ± 168.8 | 2291.9 ± 32.3 | 1.00 ± 0.11 | **0.97** ± 0.08 | 0.98 | 0.98 | 0.97 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_F_F_SAMECENTER | 2759.4 ± 43.4 | 2720.0 ± 83.9 | 2792.7 ± 28.1 | 1.01 ± 0.04 | **0.99** ± 0.02 | 1.03 | 1.00 | 0.98 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_G_D_SAMECENTER | 2283.7 ± 177.5 | 2316.3 ± 186.9 | 2307.2 ± 27.7 | 0.99 ± 0.11 | **0.99** ± 0.08 | 1.06 | 1.01 | 0.99 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_H_P_SAMECENTER | 1400.9 ± 155.2 | 1260.6 ± 191.4 | 1139.3 ± 5.2 | 1.11 ± 0.21 | **1.23** ± 0.14 | 1.05 | 1.23 | 1.23 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_I_S_SAMECENTER | 396.2 ± 52.9 | 373.2 ± 74.9 | 397.3 ± 52.7 | 1.06 ± 0.26 | **1.00** ± 0.19 | 1.22 | 1.03 | 0.99 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_P_H_SAMECENTER | 1207.8 ± 66.0 | 1227.0 ± 79.1 | 1161.3 ± 8.7 | 0.98 ± 0.08 | **1.04** ± 0.06 | 1.01 | 1.05 | 1.02 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_S_I_SAMECENTER | 373.0 ± 66.2 | 386.6 ± 84.8 | 384.9 ± 62.9 | 0.96 ± 0.27 | **0.97** ± 0.23 | 1.16 | 0.99 | 0.98 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_D_H_SAMECENTER | 4294.7 ± 213.0 | 4392.8 ± 437.9 | 4150.1 ± 176.1 | 0.98 ± 0.11 | **1.03** ± 0.07 | 1.00 | 1.05 | 1.02 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_F_G_SAMECENTER | 5476.9 ± 80.2 | 5200.7 ± 209.8 | 4829.8 ± 409.4 | 1.05 ± 0.05 | **1.13** ± 0.10 | 1.06 | 1.12 | 1.11 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_G_F_SAMECENTER | 5466.2 ± 125.9 | 5339.2 ± 129.5 | 4786.0 ± 196.1 | 1.02 ± 0.03 | **1.14** ± 0.05 | 1.02 | 1.14 | 1.14 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_H_D_SAMECENTER | 4241.3 ± 195.3 | 4254.5 ± 65.4 | 3712.8 ± 179.1 | 1.00 ± 0.05 | **1.14** ± 0.08 | 1.01 | 1.12 | 1.14 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_I_P_SAMECENTER | 2550.2 ± 127.2 | 2499.4 ± 130.8 | 1803.0 ± 131.1 | 1.02 ± 0.07 | **1.41** ± 0.12 | 1.02 | 1.40 | 1.37 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_J_S_SAMECENTER | 846.2 ± 165.0 | 819.4 ± 144.3 | 715.2 ± 179.2 | 1.03 ± 0.27 | **1.18** ± 0.38 | 0.93 | 1.14 | 1.17 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| VRR_P_I_SAMECENTER | 2469.3 ± 104.8 | 2590.8 ± 207.3 | 2032.0 ± 196.7 | 0.95 ± 0.09 | **1.22** ± 0.13 | 0.99 | 1.27 | 1.18 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_S_J_SAMECENTER | 836.8 ± 157.4 | 812.4 ± 133.2 | 716.5 ± 178.6 | 1.03 ± 0.26 | **1.17** ± 0.36 | 0.93 | 1.13 | 1.17 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| VRR_D_I_SAMECENTER | 6664.8 ± 172.7 | 6674.8 ± 205.4 | 6515.1 ± 417.7 | 1.00 ± 0.04 | **1.02** ± 0.07 | 0.99 | 1.07 | 1.01 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_F_H_SAMECENTER | 8642.1 ± 197.8 | 8732.8 ± 396.9 | 9421.5 ± 132.3 | 0.99 ± 0.05 | **0.92** ± 0.02 | 1.01 | 0.93 | 0.91 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_G_G_SAMECENTER | 9037.8 ± 207.7 | 9265.5 ± 304.6 | 9141.4 ± 345.7 | 0.98 ± 0.04 | **0.99** ± 0.04 | 0.99 | 1.00 | 0.97 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_H_F_SAMECENTER | 8577.0 ± 331.5 | 8462.2 ± 413.7 | 8063.4 ± 329.8 | 1.01 ± 0.06 | **1.06** ± 0.06 | 1.03 | 1.05 | 1.06 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_I_D_SAMECENTER | 6796.2 ± 171.7 | 6779.9 ± 192.3 | 5953.2 ± 453.9 | 1.00 ± 0.04 | **1.14** ± 0.09 | 1.01 | 1.21 | 1.11 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_J_P_SAMECENTER | 4249.2 ± 185.2 | 4355.5 ± 259.9 | 3121.7 ± 104.8 | 0.98 ± 0.07 | **1.36** ± 0.07 | 1.02 | 1.31 | 1.35 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_K_S_SAMECENTER | 1913.9 ± 194.6 | 1863.6 ± 115.2 | 811.3 ± 86.2 | 1.03 ± 0.12 | **2.36** ± 0.35 | 1.52 | 2.29 | 2.31 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| VRR_P_J_SAMECENTER | 4095.4 ± 331.3 | 4186.7 ± 81.4 | 3355.4 ± 175.7 | 0.98 ± 0.08 | **1.22** ± 0.12 | 0.97 | 1.20 | 1.19 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_S_K_SAMECENTER | 1888.8 ± 171.2 | 1894.5 ± 131.0 | 838.0 ± 104.0 | 1.00 ± 0.11 | **2.25** ± 0.35 | 1.52 | 2.24 | 2.22 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_P_P | 181.5 ± 4.9 | 159.4 ± 3.5 | 121.2 ± 2.2 | 1.14 ± 0.04 | **1.50** ± 0.05 | 1.15 | 1.15 | 1.50 | 1.1e-16 / 9.3e-17 | 1.1e-16 / 9.3e-17 |
| HRR_D_P | 344.6 ± 12.9 | 353.6 ± 28.5 | 240.2 ± 6.5 | 0.97 ± 0.09 | **1.43** ± 0.07 | 1.09 | 1.09 | 1.40 | 1.4e-16 / 1.9e-16 | 1.1e-16 / 1.9e-16 |
| HRR_P_D | 327.2 ± 8.4 | 319.0 ± 18.6 | 251.0 ± 9.8 | 1.03 ± 0.07 | **1.30** ± 0.06 | 1.17 | 1.17 | 1.28 | 1.4e-16 / 5.6e-16 | 1.8e-16 / 4.8e-16 |
| HRR_D_D | 1209.1 ± 93.1 | 859.9 ± 61.6 | 630.2 ± 86.5 | 1.41 ± 0.15 | **1.92** ± 0.30 | 1.56 | 1.46 | 1.89 | 2.2e-16 / 2.9e-16 | 2.0e-16 / 2.0e-16 |
| HRR_F_P | 1041.5 ± 114.6 | 705.4 ± 9.1 | 530.1 ± 63.9 | 1.48 ± 0.16 | **1.96** ± 0.32 | 1.60 | 1.54 | 1.98 | 1.4e-16 / 2.7e-16 | 2.0e-16 / 1.8e-16 |
| HRR_P_F | 965.0 ± 138.3 | 679.2 ± 21.8 | 476.4 ± 8.8 | 1.42 ± 0.21 | **2.03** ± 0.29 | 1.57 | 1.56 | 2.05 | 2.2e-16 / 6.9e-16 | 2.1e-16 / 5.0e-16 |
| HRR_D_F | 2819.7 ± 228.8 | 2190.9 ± 133.4 | 1588.7 ± 30.8 | 1.29 ± 0.13 | **1.77** ± 0.15 | 1.33 | 1.34 | 1.77 | 2.8e-16 / 2.6e-15 | 2.9e-16 / 4.1e-15 |
| HRR_F_D | 2820.1 ± 125.2 | 2188.1 ± 93.6 | 1485.8 ± 14.1 | 1.29 ± 0.08 | **1.90** ± 0.09 | 1.43 | 1.35 | 1.89 | 1.7e-16 / 4.3e-16 | 3.8e-16 / 1.7e-16 |
| HRR_G_P | 1888.6 ± 166.6 | 1386.1 ± 97.8 | 976.7 ± 48.8 | 1.36 ± 0.15 | **1.93** ± 0.20 | 1.57 | 1.43 | 1.94 | 1.4e-16 / 1.7e-16 | 3.0e-16 / 1.7e-16 |
| HRR_P_G | 1810.3 ± 86.8 | 1388.8 ± 14.3 | 1009.9 ± 57.1 | 1.30 ± 0.06 | **1.79** ± 0.13 | 1.44 | 1.38 | 1.78 | 3.1e-16 / 6.7e-16 | 2.2e-16 / 7.3e-16 |
| HRR_D_G | 5286.9 ± 78.0 | 4605.0 ± 181.5 | 2973.0 ± 83.4 | 1.15 ± 0.05 | **1.78** ± 0.06 | 1.24 | 1.29 | 1.75 | 1.4e-16 / 2.6e-15 | 1.6e-16 / 2.5e-15 |
| HRR_F_F | 6378.2 ± 324.0 | 5464.1 ± 141.2 | 4198.0 ± 114.7 | 1.17 ± 0.07 | **1.52** ± 0.09 | 1.05 | 1.17 | 1.52 | 1.9e-16 / 7.1e-16 | 1.9e-16 / 3.3e-16 |
| HRR_G_D | 5155.5 ± 374.0 | 4645.8 ± 167.8 | 2790.4 ± 102.9 | 1.11 ± 0.09 | **1.85** ± 0.15 | 1.22 | 1.29 | 1.81 | 1.9e-16 / 3.3e-16 | 1.4e-16 / 2.6e-16 |
| HRR_H_P | 3473.8 ± 158.3 | 2726.8 ± 167.4 | 1954.6 ± 49.5 | 1.27 ± 0.10 | **1.78** ± 0.09 | 1.54 | 1.62 | 1.76 | 2.3e-16 / 2.5e-16 | 2.2e-16 / 1.7e-16 |
| HRR_P_H | 3613.5 ± 92.2 | 3030.4 ± 118.0 | 1871.4 ± 83.2 | 1.19 ± 0.06 | **1.93** ± 0.10 | 1.49 | 1.55 | 1.91 | 1.8e-16 / 8.7e-16 | 1.7e-16 / 4.8e-16 |
| HRR_D_H | 8689.5 ± 712.3 | 7630.5 ± 137.0 | 4703.9 ± 27.6 | 1.14 ± 0.10 | **1.85** ± 0.15 | 1.29 | 1.41 | 1.83 | 2.5e-16 / 2.7e-15 | 2.6e-16 / 1.6e-15 |
| HRR_F_G | 10554.3 ± 612.8 | 9097.2 ± 380.6 | 5802.3 ± 102.2 | 1.16 ± 0.08 | **1.82** ± 0.11 | 1.29 | 1.45 | 1.83 | 2.5e-16 / 1.1e-14 | 3.3e-16 / 8.7e-15 |
| HRR_G_F | 10882.9 ± 924.1 | 9850.1 ± 280.4 | 7340.2 ± 159.0 | 1.10 ± 0.10 | **1.48** ± 0.13 | 1.00 | 1.14 | 1.48 | 3.3e-16 / 5.4e-16 | 3.7e-16 / 4.6e-16 |
| HRR_H_D | 8794.9 ± 293.3 | 8218.4 ± 412.3 | 5155.7 ± 115.3 | 1.07 ± 0.06 | **1.71** ± 0.07 | 1.20 | 1.31 | 1.69 | 2.5e-16 / 3.6e-16 | 2.9e-16 / 2.6e-16 |
| HRR_I_P | 5286.8 ± 224.0 | 4770.1 ± 172.9 | 3210.5 ± 224.8 | 1.11 ± 0.06 | **1.65** ± 0.13 | 1.34 | 1.45 | 1.61 | 2.2e-16 / 2.8e-16 | 1.9e-16 / 1.9e-16 |
| HRR_P_I | 5628.6 ± 415.5 | 5364.4 ± 277.8 | 2983.1 ± 126.2 | 1.05 ± 0.09 | **1.89** ± 0.16 | 1.32 | 1.37 | 1.86 | 2.0e-16 / 8.2e-16 | 2.0e-16 / 4.6e-16 |
| HRR_D_I | 12824.5 ± 233.7 | 12128.8 ± 243.4 | 6992.6 ± 73.7 | 1.06 ± 0.03 | **1.83** ± 0.04 | 1.25 | 1.34 | 1.81 | 3.0e-16 / 4.6e-15 | 2.0e-16 / 1.7e-15 |
| HRR_F_H | 15576.1 ± 650.0 | 14355.5 ± 787.1 | 10396.3 ± 217.2 | 1.09 ± 0.07 | **1.50** ± 0.07 | 0.98 | 1.13 | 1.49 | 2.9e-16 / 1.5e-14 | 2.4e-16 / 5.4e-15 |
| HRR_G_G | 16385.9 ± 1094.9 | 15066.1 ± 451.8 | 12076.7 ± 294.0 | 1.09 ± 0.08 | **1.36** ± 0.10 | 0.93 | 1.05 | 1.37 | 2.0e-16 / 9.4e-16 | 1.9e-16 / 7.7e-16 |
| HRR_H_F | 16839.6 ± 777.1 | 15493.3 ± 425.0 | 10571.8 ± 215.0 | 1.09 ± 0.06 | **1.59** ± 0.08 | 1.07 | 1.15 | 1.59 | 2.3e-16 / 4.7e-16 | 2.4e-16 / 3.7e-16 |
| HRR_I_D | 13668.0 ± 321.0 | 12705.4 ± 285.8 | 7344.5 ± 127.5 | 1.08 ± 0.03 | **1.86** ± 0.05 | 1.24 | 1.33 | 1.87 | 2.4e-16 / 3.1e-16 | 2.4e-16 / 2.3e-16 |
| HRR_J_P | 8347.8 ± 569.9 | 7336.6 ± 356.5 | 4824.9 ± 136.1 | 1.14 ± 0.10 | **1.73** ± 0.13 | 1.36 | 1.55 | 1.74 | 2.8e-16 / 2.8e-16 | 2.8e-16 / 2.8e-16 |
| HRR_P_J | 8767.6 ± 895.9 | 8154.8 ± 198.2 | 4694.2 ± 148.7 | 1.08 ± 0.11 | **1.87** ± 0.20 | 1.28 | 1.45 | 1.88 | 4.0e-16 / 7.6e-16 | 2.3e-16 / 4.8e-16 |
| HRR_P_P_SAMECENTER | 111.4 ± 13.5 | 105.8 ± 5.3 | 109.4 ± 3.2 | 1.05 ± 0.14 | **1.02** ± 0.13 | 1.08 | 1.08 | 1.02 | 9.5e-17 / 2.0e-16 | 9.5e-17 / 2.0e-16 |
| HRR_D_P_SAMECENTER | 263.0 ± 15.0 | 261.6 ± 17.5 | 171.1 ± 2.8 | 1.01 ± 0.09 | **1.54** ± 0.09 | 1.05 | 0.96 | 1.43 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| HRR_P_D_SAMECENTER | 258.0 ± 12.9 | 263.3 ± 13.5 | 171.1 ± 6.3 | 0.98 ± 0.07 | **1.51** ± 0.09 | 1.07 | 1.08 | 1.44 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| HRR_D_D_SAMECENTER | 463.5 ± 13.9 | 470.7 ± 8.2 | 349.6 ± 8.2 | 0.98 ± 0.03 | **1.33** ± 0.05 | 1.10 | 1.08 | 1.31 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| HRR_F_P_SAMECENTER | 404.2 ± 16.5 | 406.0 ± 14.1 | 291.7 ± 13.6 | 1.00 ± 0.05 | **1.39** ± 0.09 | 1.04 | 1.04 | 1.39 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| HRR_P_F_SAMECENTER | 417.3 ± 47.6 | 423.7 ± 40.9 | 301.1 ± 46.9 | 0.98 ± 0.15 | **1.39** ± 0.27 | 0.99 | 1.02 | 1.38 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| HRR_D_F_SAMECENTER | 1157.4 ± 25.2 | 1174.6 ± 34.6 | 1215.0 ± 75.6 | 0.99 ± 0.04 | **0.95** ± 0.06 | 1.03 | 1.02 | 0.92 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| HRR_F_D_SAMECENTER | 1189.9 ± 34.5 | 1120.8 ± 13.9 | 1142.3 ± 58.6 | 1.06 ± 0.03 | **1.04** ± 0.06 | 1.06 | 1.02 | 1.03 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| HRR_G_P_SAMECENTER | 701.1 ± 36.6 | 689.5 ± 14.2 | 679.3 ± 62.7 | 1.02 ± 0.06 | **1.03** ± 0.11 | 1.02 | 1.02 | 1.01 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| HRR_P_G_SAMECENTER | 699.1 ± 20.8 | 688.7 ± 8.8 | 628.6 ± 73.1 | 1.02 ± 0.03 | **1.11** ± 0.13 | 1.01 | 1.03 | 1.08 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| HRR_D_G_SAMECENTER | 2494.7 ± 52.0 | 2496.8 ± 138.9 | 2317.2 ± 153.9 | 1.00 ± 0.06 | **1.08** ± 0.07 | 1.00 | 1.00 | 1.05 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_F_F_SAMECENTER | 2874.8 ± 41.5 | 2882.4 ± 22.1 | 2842.4 ± 115.8 | 1.00 ± 0.02 | **1.01** ± 0.04 | 0.99 | 0.97 | 1.02 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_G_D_SAMECENTER | 2437.0 ± 44.6 | 2458.6 ± 17.4 | 2296.6 ± 35.9 | 0.99 ± 0.02 | **1.06** ± 0.03 | 0.99 | 0.99 | 1.06 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_H_P_SAMECENTER | 1488.1 ± 19.2 | 1478.7 ± 45.5 | 1413.2 ± 61.2 | 1.01 ± 0.03 | **1.05** ± 0.05 | 1.02 | 0.98 | 1.05 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_P_H_SAMECENTER | 1523.8 ± 36.1 | 1484.9 ± 17.8 | 1421.1 ± 75.1 | 1.03 ± 0.03 | **1.07** ± 0.06 | 1.01 | 0.98 | 1.05 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_D_H_SAMECENTER | 4479.4 ± 124.6 | 4538.4 ± 86.1 | 4001.8 ± 107.1 | 0.99 ± 0.03 | **1.12** ± 0.04 | 0.98 | 1.05 | 1.11 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_F_G_SAMECENTER | 5708.1 ± 91.1 | 5531.3 ± 116.0 | 5038.6 ± 168.4 | 1.03 ± 0.03 | **1.13** ± 0.04 | 1.03 | 1.06 | 1.11 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_G_F_SAMECENTER | 5616.1 ± 64.2 | 5458.4 ± 63.5 | 4992.8 ± 174.8 | 1.03 ± 0.02 | **1.12** ± 0.04 | 1.03 | 1.07 | 1.11 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_H_D_SAMECENTER | 4534.8 ± 62.0 | 4494.9 ± 76.8 | 4070.1 ± 105.3 | 1.01 ± 0.02 | **1.11** ± 0.03 | 1.01 | 1.05 | 1.08 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_I_P_SAMECENTER | 2691.1 ± 62.3 | 2678.3 ± 86.0 | 2374.9 ± 118.5 | 1.00 ± 0.04 | **1.13** ± 0.06 | 0.98 | 1.03 | 1.12 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_P_I_SAMECENTER | 2768.3 ± 123.3 | 2872.9 ± 196.9 | 2376.1 ± 76.6 | 0.96 ± 0.08 | **1.17** ± 0.06 | 1.02 | 1.06 | 1.12 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_D_I_SAMECENTER | 7360.0 ± 220.7 | 7424.0 ± 83.5 | 6107.6 ± 299.7 | 0.99 ± 0.03 | **1.21** ± 0.07 | 1.10 | 1.18 | 1.19 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_F_H_SAMECENTER | 9282.7 ± 96.2 | 9468.5 ± 234.7 | 7995.8 ± 275.8 | 0.98 ± 0.03 | **1.16** ± 0.04 | 1.09 | 1.15 | 1.14 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_G_G_SAMECENTER | 9937.6 ± 154.4 | 9972.1 ± 132.9 | 8331.5 ± 62.3 | 1.00 ± 0.02 | **1.19** ± 0.02 | 1.11 | 1.16 | 1.18 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_H_F_SAMECENTER | 9313.2 ± 75.5 | 9481.1 ± 142.4 | 7814.8 ± 259.2 | 0.98 ± 0.02 | **1.19** ± 0.04 | 1.09 | 1.16 | 1.18 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_I_D_SAMECENTER | 7161.3 ± 196.2 | 7352.1 ± 193.5 | 5853.4 ± 157.9 | 0.97 ± 0.04 | **1.22** ± 0.05 | 1.09 | 1.17 | 1.19 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_J_P_SAMECENTER | 4656.9 ± 137.7 | 4867.4 ± 211.2 | 3547.5 ± 215.8 | 0.96 ± 0.05 | **1.31** ± 0.09 | 1.13 | 1.31 | 1.29 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_P_J_SAMECENTER | 4966.2 ± 53.3 | 4967.3 ± 170.3 | 3567.6 ± 188.6 | 1.00 ± 0.04 | **1.39** ± 0.08 | 1.21 | 1.37 | 1.38 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |

#### clang 22.1.8, double, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 111.8 ± 1.1 | 97.6 ± 6.5 | 102.2 ± 0.8 | 1.15 ± 0.08 | **1.09** ± 0.01 | 1.14 | 1.12 | 1.03 | 1.3e-16 / 1.0e-16 | 1.2e-16 / 1.1e-16 |
| VRR_S_P | 105.5 ± 12.9 | 96.3 ± 8.2 | 96.4 ± 5.9 | 1.10 ± 0.16 | **1.10** ± 0.15 | 1.08 | 1.08 | 1.02 | 1.3e-16 / 1.7e-16 | 1.3e-16 / 1.9e-16 |
| VRR_D_S | 138.2 ± 11.5 | 138.4 ± 11.5 | 139.0 ± 10.8 | 1.00 ± 0.12 | **0.99** ± 0.11 | 1.00 | 1.00 | 0.89 | 1.5e-16 / 1.4e-16 | 1.6e-16 / 1.4e-16 |
| VRR_P_P | 196.5 ± 7.7 | 164.6 ± 12.3 | 165.1 ± 12.8 | 1.19 ± 0.10 | **1.19** ± 0.10 | 1.19 | 1.17 | 0.88 | 1.2e-16 / 2.5e-16 | 1.7e-16 / 1.8e-16 |
| VRR_S_D | 133.2 ± 12.0 | 136.4 ± 9.4 | 130.9 ± 12.3 | 0.98 ± 0.11 | **1.02** ± 0.13 | 0.99 | 0.95 | 0.85 | 1.5e-16 / 2.3e-16 | 1.5e-16 / 2.3e-16 |
| VRR_D_P | 777.5 ± 225.8 | 396.9 ± 19.1 | 383.6 ± 20.0 | 1.96 ± 0.58 | **2.03** ± 0.60 | 2.04 | 2.04 | 1.82 | 1.2e-16 / 2.4e-16 | 1.4e-16 / 2.8e-16 |
| VRR_F_S | 297.5 ± 16.6 | 302.9 ± 14.0 | 262.9 ± 11.4 | 0.98 ± 0.07 | **1.13** ± 0.08 | 1.13 | 1.13 | 1.11 | 1.9e-16 / 1.5e-16 | 2.0e-16 / 2.8e-16 |
| VRR_P_D | 640.2 ± 39.0 | 412.6 ± 20.9 | 413.6 ± 22.1 | 1.55 ± 0.12 | **1.55** ± 0.13 | 1.55 | 1.54 | 1.42 | 1.6e-16 / 2.7e-16 | 1.7e-16 / 2.4e-16 |
| VRR_S_F | 297.9 ± 1.9 | 296.6 ± 1.6 | 258.7 ± 3.2 | 1.00 ± 0.01 | **1.15** ± 0.02 | 1.16 | 1.16 | 1.13 | 1.5e-16 / 2.3e-16 | 2.6e-16 / 2.3e-16 |
| VRR_D_D | 2882.1 ± 324.9 | 1671.1 ± 121.8 | 1198.3 ± 70.9 | 1.72 ± 0.23 | **2.41** ± 0.31 | 2.07 | 2.41 | 2.40 | 1.3e-16 / 2.7e-16 | 1.6e-16 / 4.0e-16 |
| VRR_F_P | 2537.6 ± 214.5 | 1064.7 ± 140.1 | 779.5 ± 33.4 | 2.38 ± 0.37 | **3.26** ± 0.31 | 2.55 | 3.21 | 3.23 | 1.3e-16 / 2.9e-16 | 1.2e-16 / 2.6e-16 |
| VRR_G_S | 745.5 ± 20.1 | 682.9 ± 39.8 | 516.5 ± 6.3 | 1.09 ± 0.07 | **1.44** ± 0.04 | 1.44 | 1.41 | 1.42 | 1.8e-16 / 2.8e-16 | 1.4e-16 / 2.8e-16 |
| VRR_P_F | 2014.5 ± 321.8 | 1011.9 ± 75.2 | 932.4 ± 38.0 | 1.99 ± 0.35 | **2.16** ± 0.36 | 2.16 | 2.17 | 2.15 | 1.8e-16 / 2.8e-16 | 1.7e-16 / 2.8e-16 |
| VRR_S_G | 791.4 ± 32.6 | 677.1 ± 25.5 | 533.1 ± 25.0 | 1.17 ± 0.07 | **1.48** ± 0.09 | 1.47 | 1.47 | 1.49 | 2.2e-16 / 2.1e-16 | 1.8e-16 / 2.7e-16 |
| VRR_D_F | 6796.2 ± 275.3 | 4638.3 ± 207.1 | 4018.9 ± 791.8 | 1.47 ± 0.09 | **1.69** ± 0.34 | 1.61 | 1.91 | 1.84 | 1.9e-16 / 4.4e-16 | 1.5e-16 / 7.6e-16 |
| VRR_F_D | 7350.5 ± 817.2 | 4279.7 ± 118.4 | 2805.4 ± 198.3 | 1.72 ± 0.20 | **2.62** ± 0.35 | 2.14 | 2.63 | 2.59 | 1.6e-16 / 3.2e-16 | 1.6e-16 / 5.4e-16 |
| VRR_G_P | 5207.5 ± 82.3 | 2163.7 ± 124.2 | 1456.1 ± 62.8 | 2.41 ± 0.14 | **3.58** ± 0.16 | 2.34 | 3.53 | 3.58 | 2.6e-16 / 3.2e-16 | 2.3e-16 / 3.9e-16 |
| VRR_H_S | 1533.5 ± 163.7 | 1318.4 ± 59.9 | 960.4 ± 23.7 | 1.16 ± 0.13 | **1.60** ± 0.17 | 1.60 | 1.60 | 1.59 | 2.8e-16 / 2.0e-16 | 1.9e-16 / 2.1e-16 |
| VRR_P_G | 4027.2 ± 374.7 | 2500.0 ± 189.2 | 2022.7 ± 197.2 | 1.61 ± 0.19 | **1.99** ± 0.27 | 1.82 | 2.01 | 1.99 | 1.1e-16 / 2.3e-16 | 1.3e-16 / 2.6e-16 |
| VRR_S_H | 1487.2 ± 176.9 | 1306.3 ± 56.1 | 946.4 ± 19.9 | 1.14 ± 0.14 | **1.57** ± 0.19 | 1.55 | 1.58 | 1.52 | 1.0e-16 / 2.6e-16 | 1.2e-16 / 2.6e-16 |
| VRR_D_G | 13101.4 ± 488.7 | 9156.1 ± 397.4 | 8136.8 ± 283.4 | 1.43 ± 0.08 | **1.61** ± 0.08 | 1.68 | 1.91 | 1.62 | 2.0e-16 / 5.0e-16 | 1.6e-16 / 8.1e-16 |
| VRR_F_F | 16199.0 ± 703.0 | 11260.3 ± 211.6 | 6461.1 ± 416.9 | 1.44 ± 0.07 | **2.51** ± 0.19 | 1.92 | 2.55 | 2.56 | 1.8e-16 / 4.8e-16 | 1.6e-16 / 8.8e-16 |
| VRR_G_D | 14282.1 ± 997.0 | 7951.6 ± 176.4 | 5188.4 ± 155.8 | 1.80 ± 0.13 | **2.75** ± 0.21 | 2.35 | 2.82 | 2.75 | 1.3e-16 / 4.2e-16 | 2.1e-16 / 6.3e-16 |
| VRR_H_P | 9229.2 ± 514.9 | 4781.5 ± 166.8 | 2796.3 ± 234.8 | 1.93 ± 0.13 | **3.30** ± 0.33 | 2.29 | 3.37 | 3.23 | 2.6e-16 / 3.8e-16 | 2.0e-16 / 4.7e-16 |
| VRR_I_S | 2576.1 ± 192.7 | 2352.9 ± 108.6 | 1536.5 ± 44.3 | 1.09 ± 0.10 | **1.68** ± 0.13 | 1.69 | 1.68 | 1.67 | 2.3e-16 / 3.1e-16 | 1.7e-16 / 2.3e-16 |
| VRR_P_H | 6887.6 ± 900.8 | 4360.2 ± 292.9 | 3602.1 ± 162.9 | 1.58 ± 0.23 | **1.91** ± 0.26 | 1.62 | 1.95 | 1.90 | 2.0e-16 / 3.4e-16 | 1.5e-16 / 2.8e-16 |
| VRR_S_I | 2761.5 ± 177.1 | 2437.9 ± 158.3 | 1543.3 ± 45.3 | 1.13 ± 0.10 | **1.79** ± 0.13 | 1.82 | 1.79 | 1.79 | 1.7e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_D_H | 28583.8 ± 11531.1 | 14868.9 ± 839.4 | 11205.4 ± 870.5 | 1.92 ± 0.78 | **2.55** ± 1.05 | 1.96 | 2.57 | 2.57 | 1.6e-16 / 3.7e-16 | 1.8e-16 / 4.3e-16 |
| VRR_F_G | 31019.0 ± 199.2 | 24792.4 ± 511.8 | 10690.8 ± 148.3 | 1.25 ± 0.03 | **2.90** ± 0.04 | 2.01 | 2.84 | 2.89 | 2.1e-16 / 5.0e-16 | 2.4e-16 / 1.2e-15 |
| VRR_G_F | 35300.0 ± 655.2 | 20120.0 ± 928.9 | 9762.2 ± 1231.5 | 1.75 ± 0.09 | **3.62** ± 0.46 | 2.38 | 3.58 | 3.62 | 2.2e-16 / 8.3e-16 | 2.1e-16 / 1.5e-15 |
| VRR_H_D | 32460.1 ± 473.6 | 13232.0 ± 432.0 | 7573.4 ± 348.5 | 2.45 ± 0.09 | **4.29** ± 0.21 | 3.32 | 4.32 | 4.29 | 1.5e-16 / 5.9e-16 | 1.7e-16 / 9.6e-16 |
| VRR_I_P | 20137.1 ± 122.1 | 7550.5 ± 277.6 | 4421.9 ± 185.0 | 2.67 ± 0.10 | **4.55** ± 0.19 | 2.84 | 4.53 | 4.56 | 1.3e-16 / 5.4e-16 | 1.3e-16 / 5.3e-16 |
| VRR_J_S | 4325.2 ± 114.4 | 4084.1 ± 112.2 | 2453.3 ± 32.2 | 1.06 ± 0.04 | **1.76** ± 0.05 | 1.43 | 1.79 | 1.76 | 2.8e-16 / 2.7e-16 | 1.2e-16 / 3.1e-16 |
| VRR_P_I | 11529.6 ± 793.1 | 8104.6 ± 445.2 | 5410.0 ± 271.3 | 1.42 ± 0.13 | **2.13** ± 0.18 | 1.57 | 2.17 | 2.11 | 2.3e-16 / 3.3e-16 | 2.3e-16 / 4.7e-16 |
| VRR_S_J | 4513.9 ± 137.8 | 4349.3 ± 163.1 | 2424.1 ± 28.2 | 1.04 ± 0.05 | **1.86** ± 0.06 | 1.45 | 1.87 | 1.85 | 2.4e-16 / 3.2e-16 | 2.0e-16 / 3.7e-16 |
| VRR_D_I | 38142.6 ± 515.9 | 22741.3 ± 533.8 | 15945.0 ± 609.8 | 1.68 ± 0.05 | **2.39** ± 0.10 | 1.72 | 2.38 | 2.41 | 1.9e-16 / 5.6e-16 | 2.1e-16 / 4.9e-16 |
| VRR_F_H | 54381.4 ± 678.0 | 39429.6 ± 704.9 | 19439.0 ± 1828.1 | 1.38 ± 0.03 | **2.80** ± 0.27 | 2.13 | 2.83 | 2.80 | 2.7e-16 / 7.1e-16 | 1.7e-16 / 1.6e-15 |
| VRR_G_G | 65194.4 ± 157.3 | 44705.8 ± 537.2 | 15740.5 ± 368.3 | 1.46 ± 0.02 | **4.14** ± 0.10 | 2.65 | 4.13 | 4.11 | 2.1e-16 / 1.1e-15 | 2.4e-16 / 2.2e-15 |
| VRR_H_F | 75657.6 ± 15324.9 | 34164.6 ± 830.1 | 13360.2 ± 767.5 | 2.21 ± 0.45 | **5.66** ± 1.19 | 3.51 | 5.58 | 5.60 | 2.5e-16 / 1.4e-15 | 2.3e-16 / 2.4e-15 |
| VRR_I_D | 58164.9 ± 496.6 | 19981.3 ± 500.6 | 9850.9 ± 308.1 | 2.91 ± 0.08 | **5.90** ± 0.19 | 3.72 | 6.01 | 5.96 | 1.8e-16 / 7.0e-16 | 2.7e-16 / 1.4e-15 |
| VRR_J_P | 31898.0 ± 452.2 | 11584.4 ± 423.5 | 6515.5 ± 247.7 | 2.75 ± 0.11 | **4.90** ± 0.20 | 3.20 | 4.93 | 4.93 | 2.3e-16 / 4.8e-16 | 2.5e-16 / 6.7e-16 |
| VRR_K_S | 7418.8 ± 529.5 | 6754.4 ± 220.3 | 3814.3 ± 83.2 | 1.10 ± 0.09 | **1.95** ± 0.15 | 1.68 | 2.02 | 1.96 | 1.4e-16 / 4.0e-16 | 1.4e-16 / 2.6e-16 |
| VRR_P_J | 20596.7 ± 64.9 | 12186.3 ± 433.8 | 8304.0 ± 395.9 | 1.69 ± 0.06 | **2.48** ± 0.12 | 1.88 | 2.67 | 2.25 | 3.0e-16 / 5.6e-16 | 2.2e-16 / 3.8e-16 |
| VRR_S_K | 6830.0 ± 304.1 | 6678.4 ± 146.7 | 3716.7 ± 35.4 | 1.02 ± 0.05 | **1.84** ± 0.08 | 1.57 | 1.86 | 1.83 | 2.3e-16 / 3.1e-16 | 2.4e-16 / 4.9e-16 |
| VRR_P_S_SAMECENTER | 90.5 ± 7.0 | 94.2 ± 4.5 | 87.5 ± 6.2 | 0.96 ± 0.09 | **1.03** ± 0.11 | 1.04 | 1.04 | 1.04 | 6.2e-17 / 7.0e-17 | 6.2e-17 / 7.0e-17 |
| VRR_S_P_SAMECENTER | 93.6 ± 0.7 | 91.1 ± 0.9 | 89.9 ± 1.1 | 1.03 ± 0.01 | **1.04** ± 0.01 | 1.04 | 1.03 | 0.99 | 6.2e-17 / 7.0e-17 | 6.2e-17 / 7.0e-17 |
| VRR_D_S_SAMECENTER | 140.9 ± 8.8 | 145.7 ± 9.9 | 138.2 ± 8.2 | 0.97 ± 0.09 | **1.02** ± 0.09 | 1.02 | 1.01 | 0.98 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_P_P_SAMECENTER | 162.2 ± 9.7 | 160.6 ± 7.8 | 165.2 ± 8.2 | 1.01 ± 0.08 | **0.98** ± 0.08 | 0.98 | 1.00 | 0.83 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_S_D_SAMECENTER | 137.0 ± 10.9 | 141.7 ± 11.6 | 135.4 ± 11.7 | 0.97 ± 0.11 | **1.01** ± 0.12 | 1.01 | 1.01 | 0.98 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_D_P_SAMECENTER | 278.1 ± 22.2 | 282.0 ± 19.2 | 288.8 ± 19.6 | 0.99 ± 0.10 | **0.96** ± 0.10 | 1.00 | 0.99 | 0.79 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| VRR_F_S_SAMECENTER | 245.4 ± 22.9 | 226.8 ± 12.5 | 229.3 ± 16.8 | 1.08 ± 0.12 | **1.07** ± 0.13 | 1.10 | 1.09 | 1.03 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| VRR_P_D_SAMECENTER | 271.9 ± 29.4 | 275.1 ± 30.9 | 286.6 ± 22.0 | 0.99 ± 0.15 | **0.95** ± 0.13 | 0.99 | 0.95 | 0.77 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| VRR_S_F_SAMECENTER | 242.0 ± 23.0 | 229.1 ± 9.6 | 232.5 ± 16.4 | 1.06 ± 0.11 | **1.04** ± 0.12 | 1.07 | 1.07 | 1.01 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| VRR_D_D_SAMECENTER | 629.6 ± 35.6 | 610.1 ± 37.8 | 613.6 ± 3.8 | 1.03 ± 0.09 | **1.03** ± 0.06 | 1.04 | 1.03 | 0.95 | 2.0e-16 / 2.9e-16 | 2.0e-16 / 2.9e-16 |
| VRR_F_P_SAMECENTER | 484.9 ± 22.3 | 493.0 ± 27.3 | 500.0 ± 31.1 | 0.98 ± 0.07 | **0.97** ± 0.07 | 0.99 | 0.97 | 0.89 | 2.0e-16 / 2.9e-16 | 2.0e-16 / 2.9e-16 |
| VRR_G_S_SAMECENTER | 242.1 ± 3.8 | 265.6 ± 31.2 | 245.2 ± 4.3 | 0.91 ± 0.11 | **0.99** ± 0.02 | 0.95 | 0.96 | 0.70 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| VRR_P_F_SAMECENTER | 504.5 ± 56.2 | 527.0 ± 46.0 | 521.1 ± 50.1 | 0.96 ± 0.14 | **0.97** ± 0.14 | 0.97 | 0.96 | 0.88 | 2.0e-16 / 2.9e-16 | 2.0e-16 / 2.9e-16 |
| VRR_S_G_SAMECENTER | 243.9 ± 9.0 | 259.7 ± 17.6 | 246.1 ± 11.1 | 0.94 ± 0.07 | **0.99** ± 0.06 | 0.99 | 0.99 | 0.71 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| VRR_D_F_SAMECENTER | 1966.9 ± 33.3 | 1981.3 ± 8.6 | 1940.4 ± 58.6 | 0.99 ± 0.02 | **1.01** ± 0.04 | 1.00 | 1.00 | 0.99 | 1.6e-16 / 2.6e-16 | 1.6e-16 / 2.6e-16 |
| VRR_F_D_SAMECENTER | 1952.6 ± 2.6 | 1981.1 ± 16.4 | 1953.0 ± 50.5 | 0.99 ± 0.01 | **1.00** ± 0.03 | 1.01 | 0.99 | 0.98 | 1.6e-16 / 2.6e-16 | 1.6e-16 / 2.6e-16 |
| VRR_G_P_SAMECENTER | 996.7 ± 90.3 | 1037.2 ± 100.6 | 1086.9 ± 146.5 | 0.96 ± 0.13 | **0.92** ± 0.15 | 0.99 | 0.94 | 0.93 | 1.6e-16 / 2.6e-16 | 1.6e-16 / 2.6e-16 |
| VRR_H_S_SAMECENTER | 455.1 ± 46.9 | 427.8 ± 29.5 | 433.5 ± 33.1 | 1.06 ± 0.13 | **1.05** ± 0.13 | 1.03 | 1.01 | 0.85 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| VRR_P_G_SAMECENTER | 964.3 ± 32.9 | 1057.7 ± 124.4 | 1015.6 ± 55.4 | 0.91 ± 0.11 | **0.95** ± 0.06 | 0.98 | 0.93 | 0.94 | 1.6e-16 / 2.6e-16 | 1.6e-16 / 2.6e-16 |
| VRR_S_H_SAMECENTER | 454.9 ± 51.3 | 429.5 ± 37.6 | 433.8 ± 39.9 | 1.06 ± 0.15 | **1.05** ± 0.15 | 1.03 | 1.02 | 0.88 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| VRR_D_G_SAMECENTER | 4450.9 ± 223.4 | 4646.2 ± 328.9 | 4676.8 ± 20.4 | 0.96 ± 0.08 | **0.95** ± 0.05 | 0.95 | 0.97 | 0.96 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_F_F_SAMECENTER | 5338.5 ± 36.0 | 5333.8 ± 283.8 | 5801.6 ± 49.1 | 1.00 ± 0.05 | **0.92** ± 0.01 | 0.99 | 0.91 | 0.91 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_G_D_SAMECENTER | 4596.2 ± 420.5 | 4730.1 ± 293.4 | 4648.0 ± 55.1 | 0.97 ± 0.11 | **0.99** ± 0.09 | 0.96 | 0.99 | 0.99 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_H_P_SAMECENTER | 2811.2 ± 198.9 | 2560.7 ± 180.6 | 2278.4 ± 12.3 | 1.10 ± 0.11 | **1.23** ± 0.09 | 1.03 | 1.21 | 1.23 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_I_S_SAMECENTER | 888.5 ± 69.5 | 815.8 ± 58.9 | 798.2 ± 45.4 | 1.09 ± 0.12 | **1.11** ± 0.11 | 1.12 | 1.11 | 1.11 | 1.1e-16 / 3.8e-16 | 1.4e-16 / 3.8e-16 |
| VRR_P_H_SAMECENTER | 2579.4 ± 162.1 | 2645.9 ± 241.8 | 2335.2 ± 9.0 | 0.97 ± 0.11 | **1.10** ± 0.07 | 0.99 | 1.11 | 1.10 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_S_I_SAMECENTER | 872.6 ± 101.2 | 861.1 ± 86.5 | 817.1 ± 66.2 | 1.01 ± 0.16 | **1.07** ± 0.15 | 1.03 | 1.06 | 1.06 | 1.1e-16 / 3.8e-16 | 1.4e-16 / 3.8e-16 |
| VRR_D_H_SAMECENTER | 8250.8 ± 203.3 | 8156.7 ± 353.7 | 8005.0 ± 430.6 | 1.01 ± 0.05 | **1.03** ± 0.06 | 1.02 | 1.04 | 1.01 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_F_G_SAMECENTER | 10546.8 ± 266.3 | 10442.4 ± 241.4 | 9637.8 ± 251.1 | 1.01 ± 0.03 | **1.09** ± 0.04 | 1.01 | 1.10 | 1.09 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_G_F_SAMECENTER | 10209.0 ± 237.0 | 10116.0 ± 278.0 | 9038.8 ± 288.7 | 1.01 ± 0.04 | **1.13** ± 0.04 | 1.00 | 1.13 | 1.12 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_H_D_SAMECENTER | 8338.8 ± 280.2 | 8083.0 ± 163.5 | 7110.9 ± 288.3 | 1.03 ± 0.04 | **1.17** ± 0.06 | 1.06 | 1.14 | 1.17 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_I_P_SAMECENTER | 4870.8 ± 266.7 | 4906.6 ± 184.2 | 3969.4 ± 241.5 | 0.99 ± 0.07 | **1.23** ± 0.10 | 1.01 | 1.25 | 1.22 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_J_S_SAMECENTER | 1847.8 ± 285.1 | 1849.5 ± 239.7 | 1497.7 ± 212.8 | 1.00 ± 0.20 | **1.23** ± 0.26 | 0.93 | 1.17 | 1.23 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| VRR_P_I_SAMECENTER | 4751.6 ± 238.0 | 4757.5 ± 160.7 | 4191.8 ± 230.3 | 1.00 ± 0.06 | **1.13** ± 0.08 | 0.99 | 1.18 | 1.14 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_S_J_SAMECENTER | 1866.3 ± 316.6 | 1866.4 ± 273.1 | 1528.1 ± 260.9 | 1.00 ± 0.22 | **1.22** ± 0.29 | 0.94 | 1.17 | 1.22 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| VRR_D_I_SAMECENTER | 12898.8 ± 197.8 | 13199.4 ± 208.2 | 11952.6 ± 224.5 | 0.98 ± 0.02 | **1.08** ± 0.03 | 0.98 | 1.08 | 1.08 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_F_H_SAMECENTER | 17153.4 ± 525.0 | 17403.5 ± 329.2 | 18620.0 ± 490.1 | 0.99 ± 0.04 | **0.92** ± 0.04 | 0.99 | 0.94 | 0.93 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_G_G_SAMECENTER | 18143.3 ± 280.9 | 18331.6 ± 534.7 | 17224.5 ± 557.4 | 0.99 ± 0.03 | **1.05** ± 0.04 | 0.99 | 1.05 | 1.05 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_H_F_SAMECENTER | 16844.3 ± 470.7 | 16979.2 ± 363.4 | 15124.6 ± 225.7 | 0.99 ± 0.03 | **1.11** ± 0.04 | 0.99 | 1.08 | 1.10 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_I_D_SAMECENTER | 13316.4 ± 220.2 | 13453.7 ± 297.7 | 11273.4 ± 638.8 | 0.99 ± 0.03 | **1.18** ± 0.07 | 0.99 | 1.22 | 1.18 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_J_P_SAMECENTER | 8170.1 ± 415.7 | 8276.4 ± 290.0 | 6205.0 ± 120.4 | 0.99 ± 0.06 | **1.32** ± 0.07 | 1.01 | 1.30 | 1.31 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_K_S_SAMECENTER | 4122.1 ± 369.4 | 3832.2 ± 269.5 | 1979.4 ± 136.0 | 1.08 ± 0.12 | **2.08** ± 0.24 | 1.56 | 2.02 | 2.03 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| VRR_P_J_SAMECENTER | 8079.4 ± 612.5 | 8387.2 ± 166.1 | 6460.1 ± 276.6 | 0.96 ± 0.08 | **1.25** ± 0.11 | 0.98 | 1.27 | 1.25 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_S_K_SAMECENTER | 3991.3 ± 263.4 | 3969.4 ± 247.2 | 2050.8 ± 78.0 | 1.01 ± 0.09 | **1.95** ± 0.15 | 1.47 | 1.96 | 1.95 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_P_P | 284.3 ± 9.3 | 252.8 ± 6.0 | 207.1 ± 11.1 | 1.12 ± 0.05 | **1.37** ± 0.09 | 1.15 | 1.15 | 1.38 | 1.3e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_D_P | 540.7 ± 15.7 | 515.2 ± 12.7 | 390.2 ± 8.1 | 1.05 ± 0.04 | **1.39** ± 0.05 | 1.11 | 1.11 | 1.34 | 1.4e-16 / 3.3e-16 | 1.3e-16 / 4.1e-16 |
| HRR_P_D | 510.4 ± 17.8 | 495.8 ± 11.3 | 401.6 ± 11.2 | 1.03 ± 0.04 | **1.27** ± 0.06 | 1.14 | 1.14 | 1.22 | 2.0e-16 / 6.6e-16 | 1.3e-16 / 5.2e-16 |
| HRR_D_D | 2134.5 ± 215.1 | 1402.3 ± 37.5 | 974.7 ± 79.9 | 1.52 ± 0.16 | **2.19** ± 0.28 | 1.74 | 1.59 | 2.18 | 1.5e-16 / 7.3e-16 | 1.4e-16 / 5.0e-16 |
| HRR_F_P | 1740.0 ± 232.7 | 1136.8 ± 27.7 | 778.4 ± 22.0 | 1.53 ± 0.21 | **2.24** ± 0.31 | 1.80 | 1.81 | 2.20 | 1.5e-16 / 5.0e-16 | 1.3e-16 / 5.0e-16 |
| HRR_P_F | 1650.5 ± 250.9 | 1130.6 ± 82.9 | 801.9 ± 14.6 | 1.46 ± 0.25 | **2.06** ± 0.32 | 1.71 | 1.66 | 2.04 | 2.3e-16 / 5.2e-16 | 1.8e-16 / 5.5e-16 |
| HRR_D_F | 4612.4 ± 478.2 | 3518.8 ± 219.3 | 2230.9 ± 47.9 | 1.31 ± 0.16 | **2.07** ± 0.22 | 1.48 | 1.52 | 2.04 | 3.9e-16 / 1.4e-15 | 2.1e-16 / 1.1e-15 |
| HRR_F_D | 4672.5 ± 292.7 | 3521.5 ± 103.8 | 2116.2 ± 20.8 | 1.33 ± 0.09 | **2.21** ± 0.14 | 1.57 | 1.50 | 2.17 | 2.2e-16 / 7.8e-16 | 1.6e-16 / 6.3e-16 |
| HRR_G_P | 3430.0 ± 445.0 | 2481.3 ± 120.7 | 1568.1 ± 53.4 | 1.38 ± 0.19 | **2.19** ± 0.29 | 1.78 | 1.63 | 2.15 | 2.3e-16 / 4.2e-16 | 2.3e-16 / 4.2e-16 |
| HRR_P_G | 3159.3 ± 284.7 | 2484.8 ± 113.9 | 1627.9 ± 77.0 | 1.27 ± 0.13 | **1.94** ± 0.20 | 1.57 | 1.47 | 1.92 | 1.7e-16 / 4.0e-16 | 1.5e-16 / 5.7e-16 |
| HRR_D_G | 8688.6 ± 75.2 | 6940.5 ± 213.0 | 4193.9 ± 144.5 | 1.25 ± 0.04 | **2.07** ± 0.07 | 1.43 | 1.47 | 2.03 | 2.8e-16 / 9.6e-16 | 2.1e-16 / 1.1e-15 |
| HRR_F_F | 9950.0 ± 370.7 | 8030.3 ± 269.9 | 5320.9 ± 36.6 | 1.24 ± 0.06 | **1.87** ± 0.07 | 1.27 | 1.33 | 1.86 | 1.6e-16 / 1.2e-15 | 1.6e-16 / 9.8e-16 |
| HRR_G_D | 8201.4 ± 578.8 | 6890.6 ± 231.2 | 3976.8 ± 116.9 | 1.19 ± 0.09 | **2.06** ± 0.16 | 1.39 | 1.44 | 2.00 | 1.5e-16 / 7.4e-16 | 2.2e-16 / 7.6e-16 |
| HRR_H_P | 6172.3 ± 486.9 | 4756.1 ± 401.3 | 2958.9 ± 50.5 | 1.30 ± 0.15 | **2.09** ± 0.17 | 1.61 | 1.73 | 2.04 | 1.6e-16 / 6.8e-16 | 2.0e-16 / 4.9e-16 |
| HRR_P_H | 6413.0 ± 168.5 | 5156.6 ± 331.2 | 2899.7 ± 68.9 | 1.24 ± 0.09 | **2.21** ± 0.08 | 1.68 | 1.76 | 2.21 | 2.1e-16 / 4.5e-16 | 2.0e-16 / 5.1e-16 |
| HRR_D_H | 13813.3 ± 1415.3 | 11794.8 ± 535.6 | 6685.5 ± 59.2 | 1.17 ± 0.13 | **2.07** ± 0.21 | 1.44 | 1.53 | 2.05 | 1.9e-16 / 1.9e-15 | 2.3e-16 / 9.6e-16 |
| HRR_F_G | 16570.6 ± 1097.4 | 13104.2 ± 463.7 | 8281.1 ± 137.3 | 1.26 ± 0.09 | **2.00** ± 0.14 | 1.48 | 1.59 | 2.00 | 2.4e-16 / 3.0e-15 | 2.4e-16 / 2.6e-15 |
| HRR_G_F | 16588.1 ± 1557.7 | 13991.2 ± 273.0 | 9258.5 ± 116.4 | 1.19 ± 0.11 | **1.79** ± 0.17 | 1.19 | 1.32 | 1.80 | 2.2e-16 / 2.2e-15 | 3.9e-16 / 1.3e-15 |
| HRR_H_D | 13862.2 ± 660.3 | 12450.3 ± 373.3 | 7093.6 ± 599.8 | 1.11 ± 0.06 | **1.95** ± 0.19 | 1.33 | 1.47 | 2.03 | 2.8e-16 / 1.1e-15 | 2.2e-16 / 9.0e-16 |
| HRR_I_P | 9267.1 ± 452.5 | 7903.2 ± 189.5 | 4736.7 ± 230.7 | 1.17 ± 0.06 | **1.96** ± 0.13 | 1.55 | 1.62 | 1.96 | 1.3e-16 / 6.2e-16 | 1.6e-16 / 5.7e-16 |
| HRR_P_I | 9540.5 ± 894.8 | 8717.3 ± 387.8 | 4663.8 ± 249.6 | 1.09 ± 0.11 | **2.05** ± 0.22 | 1.48 | 1.52 | 2.02 | 2.3e-16 / 4.2e-16 | 2.3e-16 / 6.2e-16 |
| HRR_D_I | 20397.5 ± 529.6 | 18157.7 ± 838.3 | 10354.6 ± 131.5 | 1.12 ± 0.06 | **1.97** ± 0.06 | 1.39 | 1.50 | 1.96 | 3.7e-16 / 7.4e-16 | 2.7e-16 / 9.2e-16 |
| HRR_F_H | 24636.1 ± 609.7 | 21276.2 ± 1320.5 | 14193.6 ± 1066.4 | 1.16 ± 0.08 | **1.74** ± 0.14 | 1.16 | 1.29 | 1.79 | 4.1e-16 / 1.8e-15 | 4.0e-16 / 2.0e-15 |
| HRR_G_G | 26387.2 ± 1625.4 | 22639.8 ± 940.6 | 14791.1 ± 197.5 | 1.17 ± 0.09 | **1.78** ± 0.11 | 1.18 | 1.30 | 1.78 | 2.4e-16 / 2.5e-15 | 1.9e-16 / 2.5e-15 |
| HRR_H_F | 26067.6 ± 1572.9 | 22408.2 ± 483.2 | 13484.5 ± 228.3 | 1.16 ± 0.07 | **1.93** ± 0.12 | 1.25 | 1.36 | 1.93 | 2.6e-16 / 2.7e-15 | 2.3e-16 / 3.1e-15 |
| HRR_I_D | 21795.3 ± 985.4 | 18968.0 ± 681.8 | 10107.1 ± 127.6 | 1.15 ± 0.07 | **2.16** ± 0.10 | 1.43 | 1.54 | 2.15 | 1.6e-16 / 1.7e-15 | 2.9e-16 / 1.4e-15 |
| HRR_J_P | 14867.0 ± 820.1 | 12175.6 ± 710.2 | 7470.4 ± 199.1 | 1.22 ± 0.10 | **1.99** ± 0.12 | 1.51 | 1.70 | 1.97 | 2.1e-16 / 6.0e-16 | 2.5e-16 / 4.9e-16 |
| HRR_P_J | 14888.5 ± 1894.2 | 13169.8 ± 471.3 | 7684.9 ± 187.1 | 1.13 ± 0.15 | **1.94** ± 0.25 | 1.43 | 1.63 | 1.93 | 2.5e-16 / 5.0e-16 | 2.5e-16 / 6.1e-16 |
| HRR_P_P_SAMECENTER | 186.2 ± 6.0 | 189.4 ± 13.7 | 179.8 ± 5.5 | 0.98 ± 0.08 | **1.04** ± 0.05 | 1.02 | 1.02 | 1.02 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| HRR_D_P_SAMECENTER | 385.2 ± 9.4 | 378.7 ± 12.6 | 258.4 ± 15.8 | 1.02 ± 0.04 | **1.49** ± 0.10 | 1.08 | 1.08 | 1.49 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| HRR_P_D_SAMECENTER | 385.3 ± 18.4 | 375.9 ± 11.1 | 260.4 ± 14.3 | 1.03 ± 0.06 | **1.48** ± 0.11 | 1.08 | 1.08 | 1.48 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| HRR_D_D_SAMECENTER | 622.8 ± 30.4 | 633.5 ± 24.6 | 515.5 ± 9.0 | 0.98 ± 0.06 | **1.21** ± 0.06 | 1.05 | 1.05 | 1.14 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| HRR_F_P_SAMECENTER | 551.5 ± 20.3 | 554.2 ± 16.7 | 455.2 ± 55.0 | 1.00 ± 0.05 | **1.21** ± 0.15 | 1.02 | 1.01 | 1.22 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| HRR_P_F_SAMECENTER | 558.2 ± 34.8 | 568.7 ± 33.8 | 427.7 ± 9.8 | 0.98 ± 0.08 | **1.31** ± 0.09 | 0.96 | 0.97 | 1.20 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| HRR_D_F_SAMECENTER | 1472.3 ± 43.4 | 1469.1 ± 41.2 | 1387.6 ± 93.1 | 1.00 ± 0.04 | **1.06** ± 0.08 | 1.04 | 1.02 | 1.05 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| HRR_F_D_SAMECENTER | 1451.5 ± 46.0 | 1383.2 ± 22.9 | 1384.9 ± 88.4 | 1.05 ± 0.04 | **1.05** ± 0.07 | 1.04 | 1.04 | 1.04 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| HRR_G_P_SAMECENTER | 996.2 ± 62.3 | 968.2 ± 30.3 | 815.9 ± 9.5 | 1.03 ± 0.07 | **1.22** ± 0.08 | 1.03 | 1.03 | 1.18 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| HRR_P_G_SAMECENTER | 1038.6 ± 64.6 | 986.6 ± 22.6 | 834.2 ± 51.5 | 1.05 ± 0.07 | **1.24** ± 0.11 | 1.07 | 1.06 | 1.21 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| HRR_D_G_SAMECENTER | 3013.7 ± 106.7 | 2924.2 ± 103.3 | 2636.3 ± 21.9 | 1.03 ± 0.05 | **1.14** ± 0.04 | 1.02 | 1.02 | 1.15 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_F_F_SAMECENTER | 3431.0 ± 61.0 | 3410.7 ± 41.5 | 3009.2 ± 32.9 | 1.01 ± 0.02 | **1.14** ± 0.02 | 1.01 | 1.00 | 1.14 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_G_D_SAMECENTER | 2935.6 ± 74.2 | 2918.8 ± 37.6 | 2709.6 ± 167.2 | 1.01 ± 0.03 | **1.08** ± 0.07 | 1.00 | 1.02 | 1.09 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_H_P_SAMECENTER | 1954.9 ± 37.4 | 1901.2 ± 44.5 | 1785.3 ± 85.3 | 1.03 ± 0.03 | **1.09** ± 0.06 | 1.02 | 1.01 | 1.10 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_P_H_SAMECENTER | 2048.7 ± 55.5 | 2011.6 ± 70.2 | 1792.0 ± 64.3 | 1.02 ± 0.04 | **1.14** ± 0.05 | 0.99 | 1.01 | 1.14 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_D_H_SAMECENTER | 5725.1 ± 278.9 | 5641.5 ± 190.9 | 4661.3 ± 90.2 | 1.01 ± 0.06 | **1.23** ± 0.06 | 1.01 | 1.10 | 1.23 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_F_G_SAMECENTER | 6945.6 ± 109.1 | 6624.2 ± 82.5 | 5685.5 ± 208.2 | 1.05 ± 0.02 | **1.22** ± 0.05 | 1.05 | 1.11 | 1.22 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_G_F_SAMECENTER | 6800.1 ± 35.5 | 6547.3 ± 88.4 | 5654.2 ± 165.4 | 1.04 ± 0.02 | **1.20** ± 0.04 | 1.05 | 1.11 | 1.19 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_H_D_SAMECENTER | 5757.2 ± 112.9 | 5613.5 ± 44.2 | 4736.2 ± 144.7 | 1.03 ± 0.02 | **1.22** ± 0.04 | 1.03 | 1.10 | 1.21 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_I_P_SAMECENTER | 3834.8 ± 143.7 | 3763.5 ± 91.1 | 3036.2 ± 71.7 | 1.02 ± 0.05 | **1.26** ± 0.06 | 1.00 | 1.10 | 1.25 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_P_I_SAMECENTER | 3950.7 ± 175.1 | 3901.9 ± 83.1 | 3058.3 ± 91.1 | 1.01 ± 0.05 | **1.29** ± 0.07 | 1.04 | 1.11 | 1.29 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_D_I_SAMECENTER | 9640.6 ± 488.9 | 9527.7 ± 252.2 | 7234.9 ± 247.1 | 1.01 ± 0.06 | **1.33** ± 0.08 | 1.19 | 1.28 | 1.33 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_F_H_SAMECENTER | 11295.5 ± 538.5 | 11371.2 ± 445.9 | 9070.4 ± 292.9 | 0.99 ± 0.06 | **1.25** ± 0.07 | 1.15 | 1.22 | 1.25 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_G_G_SAMECENTER | 12373.3 ± 149.5 | 12217.1 ± 182.3 | 9356.4 ± 136.8 | 1.01 ± 0.02 | **1.32** ± 0.03 | 1.17 | 1.25 | 1.31 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_H_F_SAMECENTER | 11627.3 ± 23.6 | 11716.9 ± 191.9 | 8949.1 ± 277.9 | 0.99 ± 0.02 | **1.30** ± 0.04 | 1.17 | 1.27 | 1.30 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_I_D_SAMECENTER | 9263.5 ± 577.0 | 9434.0 ± 350.8 | 6999.2 ± 129.2 | 0.98 ± 0.07 | **1.32** ± 0.09 | 1.18 | 1.26 | 1.33 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_J_P_SAMECENTER | 6768.1 ± 303.1 | 6805.3 ± 293.8 | 4864.4 ± 274.7 | 0.99 ± 0.06 | **1.39** ± 0.10 | 1.25 | 1.39 | 1.43 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_P_J_SAMECENTER | 7393.3 ± 181.6 | 7012.0 ± 327.1 | 4653.8 ± 202.3 | 1.05 ± 0.06 | **1.59** ± 0.08 | 1.37 | 1.50 | 1.58 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |

#### clang 22.1.8, double, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 1011.0 ± 63.9 | 1089.5 ± 48.6 | 1044.2 ± 11.0 | 0.93 ± 0.07 | **0.97** ± 0.06 | 0.94 | 0.94 | 1.03 | 2.5e-16 / 3.1e-16 | 1.5e-16 / 2.0e-16 |
| VRR_S_P | 998.0 ± 18.1 | 1078.7 ± 55.9 | 1053.2 ± 12.1 | 0.93 ± 0.05 | **0.95** ± 0.02 | 0.92 | 0.94 | 1.00 | 2.7e-16 / 2.7e-16 | 1.9e-16 / 2.1e-16 |
| VRR_D_S | 1600.5 ± 195.4 | 1478.1 ± 114.0 | 1484.7 ± 233.7 | 1.08 ± 0.16 | **1.08** ± 0.21 | 1.16 | 1.07 | 1.04 | 3.3e-16 / 3.4e-16 | 2.2e-16 / 2.7e-16 |
| VRR_P_P | 2267.0 ± 170.3 | 1956.5 ± 350.4 | 1940.0 ± 169.4 | 1.16 ± 0.23 | **1.17** ± 0.13 | 1.14 | 1.11 | 1.20 | 2.4e-16 / 2.9e-16 | 2.2e-16 / 2.6e-16 |
| VRR_S_D | 1587.1 ± 115.0 | 1830.6 ± 280.4 | 1427.8 ± 115.7 | 0.87 ± 0.15 | **1.11** ± 0.12 | 0.98 | 1.07 | 1.07 | 2.2e-16 / 2.7e-16 | 2.2e-16 / 1.6e-16 |
| VRR_D_P | 4873.4 ± 938.7 | 3453.2 ± 436.4 | 3965.6 ± 181.9 | 1.41 ± 0.33 | **1.23** ± 0.24 | 1.37 | 1.39 | 1.31 | 2.4e-16 / 3.8e-16 | 3.7e-16 / 2.7e-16 |
| VRR_F_S | 2761.8 ± 313.2 | 2483.1 ± 341.9 | 2197.9 ± 211.5 | 1.11 ± 0.20 | **1.26** ± 0.19 | 1.17 | 1.18 | 1.18 | 2.2e-16 / 4.1e-16 | 2.2e-16 / 2.0e-16 |
| VRR_P_D | 4741.1 ± 161.8 | 3552.9 ± 299.5 | 4003.1 ± 148.9 | 1.33 ± 0.12 | **1.18** ± 0.06 | 1.27 | 1.26 | 1.30 | 1.9e-16 / 3.6e-16 | 1.9e-16 / 2.1e-16 |
| VRR_S_F | 2920.8 ± 254.9 | 2633.0 ± 449.3 | 2326.2 ± 243.5 | 1.11 ± 0.21 | **1.26** ± 0.17 | 1.28 | 1.26 | 1.28 | 2.6e-16 / 3.4e-16 | 3.2e-16 / 2.2e-16 |
| VRR_D_D | 16423.6 ± 1955.0 | 11770.4 ± 833.6 | 7354.2 ± 239.3 | 1.40 ± 0.19 | **2.23** ± 0.28 | 1.65 | 2.02 | 2.21 | 3.1e-16 / 4.5e-16 | 7.4e-16 / 3.6e-16 |
| VRR_F_P | 14294.8 ± 737.0 | 7872.7 ± 1043.7 | 5228.3 ± 33.6 | 1.82 ± 0.26 | **2.73** ± 0.14 | 1.98 | 2.80 | 2.76 | 3.7e-16 / 4.8e-16 | 2.1e-16 / 3.2e-16 |
| VRR_G_S | 4976.5 ± 763.1 | 4433.9 ± 285.5 | 3218.3 ± 254.3 | 1.12 ± 0.19 | **1.55** ± 0.27 | 1.55 | 1.59 | 1.63 | 3.1e-16 / 3.1e-16 | 2.5e-16 / 2.3e-16 |
| VRR_P_F | 11545.5 ± 2008.0 | 7202.4 ± 822.3 | 6442.7 ± 161.3 | 1.60 ± 0.33 | **1.79** ± 0.31 | 1.77 | 1.96 | 1.80 | 3.1e-16 / 2.6e-16 | 3.2e-16 / 3.1e-16 |
| VRR_S_G | 5527.0 ± 287.9 | 4225.9 ± 226.2 | 3281.0 ± 179.1 | 1.31 ± 0.10 | **1.68** ± 0.13 | 1.73 | 1.71 | 1.83 | 3.6e-16 / 3.5e-16 | 3.8e-16 / 2.1e-16 |
| VRR_D_F | 38250.1 ± 1598.9 | 28432.7 ± 1142.4 | 15360.6 ± 552.6 | 1.35 ± 0.08 | **2.49** ± 0.14 | 1.31 | 1.61 | 2.48 | 4.4e-16 / 4.7e-16 | 3.6e-16 / 3.6e-16 |
| VRR_F_D | 41019.2 ± 4415.4 | 28960.3 ± 996.4 | 12132.4 ± 351.2 | 1.42 ± 0.16 | **3.38** ± 0.38 | 1.73 | 2.03 | 3.40 | 3.1e-16 / 5.8e-16 | 3.7e-16 / 5.4e-16 |
| VRR_G_P | 31562.9 ± 1298.3 | 16886.7 ± 1528.9 | 9100.1 ± 339.9 | 1.87 ± 0.19 | **3.47** ± 0.19 | 1.75 | 2.71 | 3.47 | 3.8e-16 / 3.1e-16 | 4.2e-16 / 2.8e-16 |
| VRR_H_S | 9526.0 ± 1524.9 | 8212.4 ± 966.6 | 6580.5 ± 159.6 | 1.16 ± 0.23 | **1.45** ± 0.23 | 1.59 | 1.51 | 1.50 | 3.0e-16 / 4.1e-16 | 3.0e-16 / 1.5e-16 |
| VRR_P_G | 25525.8 ± 1702.4 | 18688.2 ± 1646.8 | 9324.1 ± 258.2 | 1.37 ± 0.15 | **2.74** ± 0.20 | 1.40 | 1.77 | 2.73 | 3.2e-16 / 2.9e-16 | 3.0e-16 / 4.0e-16 |
| VRR_S_H | 9639.2 ± 990.6 | 8222.3 ± 418.4 | 6531.2 ± 142.8 | 1.17 ± 0.13 | **1.48** ± 0.16 | 1.59 | 1.69 | 1.49 | 3.4e-16 / 2.9e-16 | 3.4e-16 / 2.5e-16 |
| VRR_D_G | 75220.5 ± 2738.2 | 54726.0 ± 1617.8 | 34157.6 ± 1315.6 | 1.37 ± 0.06 | **2.20** ± 0.12 | 1.57 | 1.63 | 2.00 | 2.8e-16 / 3.4e-16 | 3.2e-16 / 2.5e-16 |
| VRR_F_F | 86875.4 ± 2637.4 | 68788.8 ± 1935.1 | 30161.0 ± 1639.5 | 1.26 ± 0.05 | **2.88** ± 0.18 | 1.77 | 2.00 | 2.81 | 2.1e-16 / 4.7e-16 | 2.3e-16 / 3.7e-16 |
| VRR_G_D | 80363.7 ± 5325.4 | 50740.1 ± 1426.2 | 24351.9 ± 981.9 | 1.58 ± 0.11 | **3.30** ± 0.26 | 2.05 | 2.23 | 3.33 | 2.4e-16 / 4.8e-16 | 2.0e-16 / 4.0e-16 |
| VRR_H_P | 51401.3 ± 4204.9 | 30849.1 ± 1164.8 | 14597.0 ± 966.8 | 1.67 ± 0.15 | **3.52** ± 0.37 | 1.76 | 2.46 | 3.65 | 2.1e-16 / 4.0e-16 | 2.5e-16 / 4.3e-16 |
| VRR_I_S | 16182.1 ± 1187.6 | 14568.7 ± 994.2 | 9486.7 ± 85.0 | 1.11 ± 0.11 | **1.71** ± 0.13 | 1.74 | 1.78 | 1.72 | 2.6e-16 / 4.3e-16 | 2.3e-16 / 4.3e-16 |
| VRR_P_H | 40450.6 ± 4217.1 | 29690.4 ± 1266.7 | 17565.7 ± 729.7 | 1.36 ± 0.15 | **2.30** ± 0.26 | 1.44 | 1.64 | 2.33 | 2.3e-16 / 3.6e-16 | 1.6e-16 / 4.7e-16 |
| VRR_S_I | 16278.6 ± 999.1 | 15074.0 ± 1366.3 | 9458.6 ± 118.1 | 1.08 ± 0.12 | **1.72** ± 0.11 | 1.71 | 1.80 | 1.71 | 2.5e-16 / 3.8e-16 | 2.2e-16 / 3.7e-16 |
| VRR_D_H | 171992.9 ± 104594.9 | 82079.0 ± 3965.3 | 57144.8 ± 1954.7 | 2.10 ± 1.28 | **3.01** ± 1.83 | 2.06 | 2.52 | 3.10 | 2.6e-16 / 4.2e-16 | 2.4e-16 / 5.4e-16 |
| VRR_F_G | 168373.9 ± 840.8 | 136404.2 ± 6025.8 | 50683.6 ± 1544.9 | 1.23 ± 0.05 | **3.32** ± 0.10 | 1.97 | 2.39 | 3.29 | 1.8e-16 / 4.8e-16 | 3.1e-16 / 5.1e-16 |
| VRR_G_F | 187077.6 ± 2820.7 | 112554.3 ± 5051.3 | 42557.7 ± 1469.7 | 1.66 ± 0.08 | **4.40** ± 0.17 | 2.35 | 2.91 | 4.35 | 2.2e-16 / 6.7e-16 | 2.1e-16 / 6.0e-16 |
| VRR_H_D | 170070.8 ± 3345.0 | 78849.3 ± 3219.3 | 36842.3 ± 1310.8 | 2.16 ± 0.10 | **4.62** ± 0.19 | 3.18 | 3.33 | 4.34 | 1.7e-16 / 6.2e-16 | 2.9e-16 / 5.9e-16 |
| VRR_I_P | 108092.9 ± 935.6 | 47026.6 ± 1831.9 | 28350.4 ± 1750.9 | 2.30 ± 0.09 | **3.81** ± 0.24 | 2.41 | 3.43 | 3.82 | 2.5e-16 / 4.4e-16 | 2.9e-16 / 3.4e-16 |
| VRR_J_S | 26416.8 ± 964.0 | 26156.4 ± 1324.3 | 15508.1 ± 491.8 | 1.01 ± 0.06 | **1.70** ± 0.08 | 1.31 | 1.65 | 1.73 | 1.7e-16 / 2.8e-16 | 1.6e-16 / 2.8e-16 |
| VRR_P_I | 67939.4 ± 4021.8 | 48684.0 ± 2517.3 | 31463.8 ± 2141.6 | 1.40 ± 0.11 | **2.16** ± 0.19 | 1.41 | 1.85 | 2.30 | 2.7e-16 / 2.4e-16 | 3.1e-16 / 3.3e-16 |
| VRR_S_J | 26453.0 ± 663.9 | 29621.8 ± 1526.8 | 15415.9 ± 755.3 | 0.89 ± 0.05 | **1.72** ± 0.09 | 1.29 | 1.77 | 1.76 | 4.3e-16 / 2.5e-16 | 4.3e-16 / 3.1e-16 |
| VRR_D_I | 201057.2 ± 4979.3 | 126002.6 ± 4180.5 | 77377.0 ± 4946.9 | 1.60 ± 0.07 | **2.60** ± 0.18 | 1.62 | 2.09 | 2.63 | 2.5e-16 / 2.9e-16 | 3.3e-16 / 4.1e-16 |
| VRR_F_H | 284492.0 ± 4985.4 | 208300.4 ± 1345.6 | 100021.0 ± 6669.1 | 1.37 ± 0.03 | **2.84** ± 0.20 | 2.27 | 2.53 | 2.98 | 1.6e-16 / 5.6e-16 | 2.4e-16 / 5.4e-16 |
| VRR_G_G | 338228.2 ± 1271.2 | 243556.1 ± 2639.2 | 83915.2 ± 2943.9 | 1.39 ± 0.02 | **4.03** ± 0.14 | 2.76 | 3.57 | 4.18 | 1.7e-16 / 5.1e-16 | 3.4e-16 / 6.2e-16 |
| VRR_H_F | 417236.6 ± 138109.2 | 190246.0 ± 1318.2 | 70594.8 ± 3028.5 | 2.19 ± 0.73 | **5.91** ± 1.97 | 3.78 | 5.07 | 6.30 | 3.4e-16 / 5.8e-16 | 3.5e-16 / 7.2e-16 |
| VRR_I_D | 298660.9 ± 2874.7 | 118548.0 ± 4044.6 | 57815.6 ± 20994.1 | 2.52 ± 0.09 | **5.17** ± 1.88 | 3.80 | 4.90 | 6.22 | 2.4e-16 / 9.5e-16 | 4.5e-16 / 7.2e-16 |
| VRR_J_P | 167804.7 ± 1533.2 | 68571.0 ± 1292.0 | 37261.7 ± 1568.0 | 2.45 ± 0.05 | **4.50** ± 0.19 | 2.76 | 3.81 | 4.55 | 2.4e-16 / 5.8e-16 | 3.5e-16 / 5.1e-16 |
| VRR_K_S | 46146.1 ± 2277.8 | 42225.1 ± 1929.0 | 22413.9 ± 970.1 | 1.09 ± 0.07 | **2.06** ± 0.14 | 1.47 | 1.93 | 2.10 | 3.6e-16 / 2.6e-16 | 2.5e-16 / 2.8e-16 |
| VRR_P_J | 110990.3 ± 770.5 | 70313.9 ± 2304.4 | 45964.5 ± 456.1 | 1.58 ± 0.05 | **2.41** ± 0.03 | 1.75 | 2.19 | 2.46 | 1.7e-16 / 2.7e-16 | 1.6e-16 / 6.5e-16 |
| VRR_S_K | 42181.3 ± 4400.7 | 43746.5 ± 1382.0 | 21564.8 ± 1165.4 | 0.96 ± 0.11 | **1.96** ± 0.23 | 1.32 | 1.62 | 1.94 | 2.5e-16 / 4.0e-16 | 1.6e-16 / 4.3e-16 |
| VRR_P_S_SAMECENTER | 1003.9 ± 101.5 | 1032.7 ± 62.3 | 949.5 ± 96.2 | 0.97 ± 0.11 | **1.06** ± 0.15 | 1.04 | 1.03 | 1.04 | 1.0e-16 / 2.2e-16 | 1.0e-16 / 2.2e-16 |
| VRR_S_P_SAMECENTER | 1018.6 ± 94.2 | 997.2 ± 107.9 | 924.5 ± 98.2 | 1.02 ± 0.15 | **1.10** ± 0.16 | 1.08 | 1.10 | 1.08 | 1.0e-16 / 2.2e-16 | 1.0e-16 / 2.2e-16 |
| VRR_D_S_SAMECENTER | 1765.1 ± 150.3 | 1834.9 ± 117.4 | 1754.6 ± 113.1 | 0.96 ± 0.10 | **1.01** ± 0.11 | 0.99 | 0.99 | 1.00 | 1.9e-16 / 2.5e-16 | 1.9e-16 / 2.5e-16 |
| VRR_P_P_SAMECENTER | 2238.8 ± 134.2 | 2028.4 ± 101.7 | 2069.1 ± 124.7 | 1.10 ± 0.09 | **1.08** ± 0.09 | 1.08 | 1.05 | 0.95 | 1.9e-16 / 2.5e-16 | 1.9e-16 / 2.5e-16 |
| VRR_S_D_SAMECENTER | 1650.8 ± 45.9 | 1689.7 ± 22.6 | 1668.5 ± 31.9 | 0.98 ± 0.03 | **0.99** ± 0.03 | 0.98 | 0.98 | 0.99 | 1.9e-16 / 2.5e-16 | 1.9e-16 / 2.5e-16 |
| VRR_D_P_SAMECENTER | 3629.2 ± 267.0 | 3570.4 ± 368.1 | 3216.8 ± 93.0 | 1.02 ± 0.13 | **1.13** ± 0.09 | 0.98 | 0.99 | 1.02 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_F_S_SAMECENTER | 2713.4 ± 130.8 | 2688.8 ± 34.0 | 2650.9 ± 39.3 | 1.01 ± 0.05 | **1.02** ± 0.05 | 1.01 | 1.02 | 1.05 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_P_D_SAMECENTER | 3527.8 ± 186.8 | 3430.1 ± 206.8 | 3243.8 ± 114.1 | 1.03 ± 0.08 | **1.09** ± 0.07 | 0.98 | 0.98 | 0.98 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_S_F_SAMECENTER | 2753.1 ± 97.9 | 2692.6 ± 99.0 | 2664.4 ± 59.1 | 1.02 ± 0.05 | **1.03** ± 0.04 | 1.02 | 1.04 | 1.05 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_D_D_SAMECENTER | 5925.8 ± 210.9 | 5105.1 ± 179.1 | 5533.0 ± 329.9 | 1.16 ± 0.06 | **1.07** ± 0.07 | 1.01 | 1.00 | 1.18 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_F_P_SAMECENTER | 5377.0 ± 357.2 | 5199.8 ± 285.7 | 4726.5 ± 218.7 | 1.03 ± 0.09 | **1.14** ± 0.09 | 1.04 | 1.05 | 1.27 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_G_S_SAMECENTER | 3434.2 ± 113.5 | 3676.6 ± 153.1 | 3409.8 ± 105.2 | 0.93 ± 0.05 | **1.01** ± 0.05 | 1.00 | 1.00 | 1.08 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_P_F_SAMECENTER | 5126.0 ± 407.4 | 5069.2 ± 409.9 | 4567.6 ± 311.5 | 1.01 ± 0.11 | **1.12** ± 0.12 | 1.00 | 0.99 | 1.06 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_S_G_SAMECENTER | 3461.3 ± 99.2 | 3731.0 ± 189.0 | 3449.3 ± 154.3 | 0.93 ± 0.05 | **1.00** ± 0.05 | 0.99 | 0.99 | 1.05 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_D_F_SAMECENTER | 16769.6 ± 1569.5 | 16032.6 ± 799.5 | 7523.5 ± 339.7 | 1.05 ± 0.11 | **2.23** ± 0.23 | 0.93 | 1.22 | 2.13 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_F_D_SAMECENTER | 16602.7 ± 710.5 | 16212.1 ± 1020.7 | 7277.2 ± 203.4 | 1.02 ± 0.08 | **2.28** ± 0.12 | 1.04 | 1.02 | 2.26 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_G_P_SAMECENTER | 8535.9 ± 803.0 | 9895.5 ± 675.2 | 5100.5 ± 74.5 | 0.86 ± 0.10 | **1.67** ± 0.16 | 0.83 | 0.90 | 1.66 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_H_S_SAMECENTER | 4376.1 ± 120.2 | 4374.5 ± 186.0 | 4570.8 ± 64.0 | 1.00 ± 0.05 | **0.96** ± 0.03 | 0.99 | 0.99 | 1.00 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_P_G_SAMECENTER | 9081.0 ± 567.1 | 10578.2 ± 415.0 | 5248.9 ± 159.2 | 0.86 ± 0.06 | **1.73** ± 0.12 | 0.95 | 1.09 | 1.69 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_S_H_SAMECENTER | 4489.7 ± 248.8 | 4496.2 ± 233.2 | 4574.1 ± 44.2 | 1.00 ± 0.08 | **0.98** ± 0.06 | 1.02 | 1.02 | 1.03 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_D_G_SAMECENTER | 31251.7 ± 3353.3 | 32533.8 ± 915.8 | 13532.2 ± 305.0 | 0.96 ± 0.11 | **2.31** ± 0.25 | 0.94 | 0.98 | 2.34 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_F_F_SAMECENTER | 35208.0 ± 866.3 | 35685.0 ± 670.5 | 14336.9 ± 273.5 | 0.99 ± 0.03 | **2.46** ± 0.08 | 0.97 | 0.93 | 2.41 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_G_D_SAMECENTER | 28961.8 ± 3716.3 | 31325.2 ± 1042.2 | 12854.6 ± 493.7 | 0.92 ± 0.12 | **2.25** ± 0.30 | 0.86 | 0.93 | 2.21 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_H_P_SAMECENTER | 21247.8 ± 1531.6 | 21295.5 ± 918.3 | 8313.4 ± 186.0 | 1.00 ± 0.08 | **2.56** ± 0.19 | 1.08 | 1.20 | 2.52 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_I_S_SAMECENTER | 7059.5 ± 227.1 | 6876.7 ± 220.2 | 6044.8 ± 145.2 | 1.03 ± 0.05 | **1.17** ± 0.05 | 1.06 | 1.29 | 1.15 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_P_H_SAMECENTER | 21463.1 ± 908.7 | 19903.7 ± 1311.1 | 9034.7 ± 936.2 | 1.08 ± 0.08 | **2.38** ± 0.27 | 1.05 | 1.17 | 2.44 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_S_I_SAMECENTER | 7134.6 ± 103.6 | 7015.2 ± 221.5 | 6169.7 ± 169.4 | 1.02 ± 0.04 | **1.16** ± 0.04 | 1.01 | 1.22 | 1.14 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_D_H_SAMECENTER | 49648.3 ± 1077.6 | 48743.1 ± 1870.2 | 20158.2 ± 1718.8 | 1.02 ± 0.04 | **2.46** ± 0.22 | 1.01 | 1.02 | 2.59 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_F_G_SAMECENTER | 62105.6 ± 636.0 | 62377.6 ± 1412.8 | 20272.8 ± 963.0 | 1.00 ± 0.02 | **3.06** ± 0.15 | 0.97 | 1.08 | 3.02 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_G_F_SAMECENTER | 58891.5 ± 2244.9 | 60243.0 ± 2459.6 | 20290.5 ± 1099.4 | 0.98 ± 0.05 | **2.90** ± 0.19 | 0.98 | 1.11 | 2.96 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_H_D_SAMECENTER | 50850.8 ± 1398.1 | 50071.3 ± 979.5 | 21038.8 ± 879.8 | 1.02 ± 0.03 | **2.42** ± 0.12 | 1.04 | 1.10 | 2.39 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_I_P_SAMECENTER | 30424.3 ± 1949.6 | 31791.7 ± 830.2 | 16143.8 ± 373.5 | 0.96 ± 0.07 | **1.88** ± 0.13 | 0.95 | 1.09 | 1.92 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_J_S_SAMECENTER | 11563.4 ± 1398.6 | 13454.8 ± 1346.0 | 9231.4 ± 104.8 | 0.86 ± 0.13 | **1.25** ± 0.15 | 0.83 | 1.01 | 1.22 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_P_I_SAMECENTER | 31404.8 ± 1214.0 | 30088.2 ± 692.3 | 16123.3 ± 197.1 | 1.04 ± 0.05 | **1.95** ± 0.08 | 0.99 | 1.07 | 1.86 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_S_J_SAMECENTER | 11680.5 ± 1400.1 | 13046.4 ± 1506.5 | 9281.4 ± 246.1 | 0.90 ± 0.15 | **1.26** ± 0.15 | 0.83 | 1.06 | 1.26 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_D_I_SAMECENTER | 73610.6 ± 1576.7 | 74794.8 ± 2963.1 | 28986.6 ± 1200.4 | 0.98 ± 0.04 | **2.54** ± 0.12 | 0.99 | 1.17 | 2.37 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_F_H_SAMECENTER | 96280.5 ± 4227.6 | 96533.7 ± 2083.5 | 35505.6 ± 1496.5 | 1.00 ± 0.05 | **2.71** ± 0.17 | 1.00 | 0.99 | 2.83 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_G_G_SAMECENTER | 101639.1 ± 1880.0 | 103046.8 ± 1450.8 | 36341.4 ± 1551.2 | 0.99 ± 0.02 | **2.80** ± 0.13 | 0.99 | 1.11 | 2.82 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_H_F_SAMECENTER | 94524.5 ± 2440.4 | 95651.2 ± 892.7 | 33193.6 ± 1271.5 | 0.99 ± 0.03 | **2.85** ± 0.13 | 0.99 | 1.18 | 2.67 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_I_D_SAMECENTER | 73811.0 ± 1646.0 | 74906.8 ± 1705.6 | 28496.9 ± 2808.9 | 0.99 ± 0.03 | **2.59** ± 0.26 | 0.99 | 1.24 | 2.53 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_J_P_SAMECENTER | 48278.7 ± 1518.9 | 48340.3 ± 1321.8 | 26145.0 ± 1292.5 | 1.00 ± 0.04 | **1.85** ± 0.11 | 1.01 | 1.23 | 1.87 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_K_S_SAMECENTER | 27171.7 ± 2520.8 | 27089.7 ± 1364.0 | 14127.3 ± 589.2 | 1.00 ± 0.11 | **1.92** ± 0.20 | 1.43 | 1.65 | 1.91 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| VRR_P_J_SAMECENTER | 48516.8 ± 2381.9 | 49511.2 ± 1650.1 | 25444.9 ± 761.2 | 0.98 ± 0.06 | **1.91** ± 0.11 | 1.00 | 1.23 | 1.86 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_S_K_SAMECENTER | 26632.9 ± 1104.6 | 28188.4 ± 996.8 | 13957.9 ± 400.0 | 0.94 ± 0.05 | **1.91** ± 0.10 | 1.31 | 1.63 | 1.90 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_P_P | 2168.3 ± 105.2 | 2235.9 ± 165.7 | 2239.2 ± 95.7 | 0.97 ± 0.09 | **0.97** ± 0.06 | 0.96 | 0.93 | 1.06 | 3.8e-16 / 5.8e-16 | 2.1e-16 / 5.8e-16 |
| HRR_D_P | 3501.5 ± 46.9 | 3551.1 ± 154.3 | 3094.7 ± 248.7 | 0.99 ± 0.04 | **1.13** ± 0.09 | 1.00 | 1.00 | 1.08 | 2.5e-16 / 4.4e-16 | 2.1e-16 / 5.4e-16 |
| HRR_P_D | 3333.2 ± 163.2 | 3292.0 ± 132.0 | 2941.6 ± 177.0 | 1.01 ± 0.06 | **1.13** ± 0.09 | 1.02 | 1.00 | 1.09 | 3.6e-16 / 1.7e-15 | 2.9e-16 / 1.2e-15 |
| HRR_D_D | 10785.0 ± 712.8 | 7450.8 ± 411.8 | 5498.8 ± 167.7 | 1.45 ± 0.12 | **1.96** ± 0.14 | 1.61 | 1.79 | 1.96 | 4.3e-16 / 7.0e-16 | 2.9e-16 / 5.9e-16 |
| HRR_F_P | 8993.2 ± 1043.4 | 6415.4 ± 131.2 | 5107.8 ± 1149.1 | 1.40 ± 0.17 | **1.76** ± 0.45 | 1.70 | 1.71 | 1.98 | 3.3e-16 / 7.5e-16 | 2.4e-16 / 6.7e-16 |
| HRR_P_F | 8476.0 ± 1026.7 | 6643.0 ± 463.4 | 4872.7 ± 125.8 | 1.28 ± 0.18 | **1.74** ± 0.22 | 1.64 | 1.66 | 1.81 | 5.7e-16 / 9.7e-16 | 2.9e-16 / 7.7e-16 |
| HRR_D_F | 24844.9 ± 2792.0 | 19642.6 ± 674.6 | 9601.6 ± 363.0 | 1.26 ± 0.15 | **2.59** ± 0.31 | 1.68 | 1.73 | 2.56 | 5.0e-16 / 3.7e-15 | 4.7e-16 / 4.2e-15 |
| HRR_F_D | 26398.7 ± 2039.5 | 19962.0 ± 455.5 | 9180.4 ± 243.2 | 1.32 ± 0.11 | **2.88** ± 0.23 | 1.75 | 1.85 | 2.86 | 5.3e-16 / 1.3e-15 | 5.5e-16 / 1.3e-15 |
| HRR_G_P | 18845.2 ± 1881.4 | 15802.4 ± 729.9 | 7669.5 ± 340.7 | 1.19 ± 0.13 | **2.46** ± 0.27 | 1.61 | 1.88 | 2.40 | 4.0e-16 / 7.6e-16 | 3.8e-16 / 1.0e-15 |
| HRR_P_G | 16609.3 ± 2200.6 | 14720.5 ± 845.9 | 8085.2 ± 372.3 | 1.13 ± 0.16 | **2.05** ± 0.29 | 1.38 | 1.59 | 2.05 | 3.4e-16 / 1.0e-15 | 3.4e-16 / 1.2e-15 |
| HRR_D_G | 41965.2 ± 850.2 | 32301.9 ± 684.2 | 15700.1 ± 490.3 | 1.30 ± 0.04 | **2.67** ± 0.10 | 1.39 | 1.61 | 2.68 | 3.5e-16 / 2.8e-15 | 3.5e-16 / 1.8e-15 |
| HRR_F_F | 44588.7 ± 1251.7 | 36200.7 ± 791.3 | 21364.4 ± 395.4 | 1.23 ± 0.04 | **2.09** ± 0.07 | 1.42 | 1.53 | 2.08 | 1.9e-16 / 8.3e-16 | 2.3e-16 / 8.3e-16 |
| HRR_G_D | 37914.6 ± 2215.8 | 31124.8 ± 1966.8 | 15727.7 ± 596.9 | 1.22 ± 0.10 | **2.41** ± 0.17 | 1.33 | 1.51 | 2.39 | 2.6e-16 / 1.1e-15 | 2.8e-16 / 1.1e-15 |
| HRR_H_P | 35457.4 ± 2740.6 | 32185.4 ± 1585.4 | 12660.8 ± 347.1 | 1.10 ± 0.10 | **2.80** ± 0.23 | 1.43 | 1.63 | 2.81 | 2.5e-16 / 9.2e-16 | 2.4e-16 / 1.1e-15 |
| HRR_P_H | 36658.8 ± 1538.7 | 31255.4 ± 2816.5 | 13501.9 ± 223.4 | 1.17 ± 0.12 | **2.72** ± 0.12 | 1.48 | 1.67 | 2.78 | 3.1e-16 / 1.2e-15 | 2.8e-16 / 7.3e-16 |
| HRR_D_H | 63680.0 ± 6236.1 | 53261.8 ± 3037.1 | 26061.0 ± 501.8 | 1.20 ± 0.14 | **2.44** ± 0.24 | 1.48 | 1.56 | 2.50 | 6.2e-16 / 1.7e-15 | 6.2e-16 / 1.9e-15 |
| HRR_F_G | 72518.9 ± 4991.2 | 55036.1 ± 2415.3 | 27866.5 ± 1073.3 | 1.32 ± 0.11 | **2.60** ± 0.21 | 1.58 | 1.64 | 2.51 | 1.1e-15 / 6.0e-15 | 5.9e-16 / 5.2e-15 |
| HRR_G_F | 71697.1 ± 6448.5 | 54884.0 ± 1104.7 | 32771.4 ± 1889.9 | 1.31 ± 0.12 | **2.19** ± 0.23 | 1.49 | 1.43 | 2.10 | 1.7e-16 / 1.0e-15 | 1.9e-16 / 8.8e-16 |
| HRR_H_D | 62144.6 ± 3439.3 | 56073.2 ± 2221.6 | 26921.3 ± 501.7 | 1.11 ± 0.08 | **2.31** ± 0.13 | 1.36 | 1.59 | 2.20 | 1.2e-16 / 1.3e-15 | 2.0e-16 / 1.4e-15 |
| HRR_I_P | 46640.2 ± 2004.5 | 42724.1 ± 767.2 | 20558.9 ± 542.4 | 1.09 ± 0.05 | **2.27** ± 0.11 | 1.44 | 1.50 | 2.26 | 2.5e-16 / 7.1e-16 | 1.6e-16 / 9.1e-16 |
| HRR_P_I | 46368.0 ± 4938.7 | 43831.5 ± 1448.9 | 20912.0 ± 504.6 | 1.06 ± 0.12 | **2.22** ± 0.24 | 1.34 | 1.49 | 2.23 | 4.9e-16 / 6.0e-16 | 4.9e-16 / 6.4e-16 |
| HRR_D_I | 89466.6 ± 2565.2 | 77658.9 ± 5792.5 | 38132.1 ± 519.8 | 1.15 ± 0.09 | **2.35** ± 0.07 | 1.57 | 1.62 | 2.32 | 3.7e-16 / 1.5e-15 | 2.4e-16 / 1.8e-15 |
| HRR_F_H | 104773.0 ± 6351.7 | 83094.2 ± 3769.8 | 39282.4 ± 2386.0 | 1.26 ± 0.10 | **2.67** ± 0.23 | 1.49 | 1.60 | 2.75 | 5.1e-16 / 4.7e-15 | 2.1e-16 / 5.8e-15 |
| HRR_G_G | 113329.8 ± 8446.2 | 91503.0 ± 2286.7 | 41360.0 ± 1260.7 | 1.24 ± 0.10 | **2.74** ± 0.22 | 1.56 | 1.58 | 2.77 | 2.8e-16 / 1.2e-15 | 2.0e-16 / 9.9e-16 |
| HRR_H_F | 108541.7 ± 8229.0 | 87611.1 ± 3095.2 | 38686.0 ± 1530.9 | 1.24 ± 0.10 | **2.81** ± 0.24 | 1.55 | 1.60 | 2.81 | 2.3e-16 / 1.1e-15 | 1.9e-16 / 1.2e-15 |
| HRR_I_D | 95372.5 ± 4886.2 | 78417.8 ± 3470.7 | 40344.9 ± 1487.5 | 1.22 ± 0.08 | **2.36** ± 0.15 | 1.67 | 1.72 | 2.34 | 3.1e-16 / 1.4e-15 | 1.7e-16 / 1.2e-15 |
| HRR_J_P | 73820.4 ± 4195.7 | 61950.8 ± 3434.7 | 34053.5 ± 1216.9 | 1.19 ± 0.09 | **2.17** ± 0.15 | 1.47 | 1.73 | 2.13 | 3.5e-16 / 1.0e-15 | 2.3e-16 / 8.5e-16 |
| HRR_P_J | 73261.9 ± 7393.1 | 63589.6 ± 2295.9 | 34375.0 ± 2173.4 | 1.15 ± 0.12 | **2.13** ± 0.25 | 1.48 | 1.69 | 2.21 | 3.1e-16 / 8.1e-16 | 1.8e-16 / 8.1e-16 |
| HRR_P_P_SAMECENTER | 1843.1 ± 77.4 | 1794.6 ± 74.4 | 2141.3 ± 23.1 | 1.03 ± 0.06 | **0.86** ± 0.04 | 1.08 | 1.06 | 0.88 | 1.9e-16 / 2.5e-16 | 1.9e-16 / 2.5e-16 |
| HRR_D_P_SAMECENTER | 2853.6 ± 116.7 | 2813.8 ± 63.5 | 2481.3 ± 129.7 | 1.01 ± 0.05 | **1.15** ± 0.08 | 1.02 | 1.01 | 1.10 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| HRR_P_D_SAMECENTER | 2850.9 ± 139.4 | 2849.3 ± 95.7 | 2479.0 ± 79.0 | 1.00 ± 0.06 | **1.15** ± 0.07 | 1.01 | 1.02 | 1.11 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| HRR_D_D_SAMECENTER | 3977.8 ± 75.7 | 3926.5 ± 83.6 | 3253.4 ± 69.0 | 1.01 ± 0.03 | **1.22** ± 0.03 | 1.07 | 1.06 | 1.10 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| HRR_F_P_SAMECENTER | 3856.9 ± 85.0 | 3675.5 ± 76.9 | 3348.6 ± 160.1 | 1.05 ± 0.03 | **1.15** ± 0.06 | 1.03 | 1.03 | 1.09 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| HRR_P_F_SAMECENTER | 3887.3 ± 109.6 | 3719.6 ± 25.9 | 3321.5 ± 194.5 | 1.05 ± 0.03 | **1.17** ± 0.08 | 1.04 | 1.03 | 1.10 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| HRR_D_F_SAMECENTER | 5639.8 ± 81.2 | 5638.7 ± 164.8 | 5150.4 ± 113.9 | 1.00 ± 0.03 | **1.10** ± 0.03 | 1.01 | 1.00 | 1.12 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_F_D_SAMECENTER | 5639.9 ± 137.7 | 5617.4 ± 99.6 | 4921.5 ± 124.0 | 1.00 ± 0.03 | **1.15** ± 0.04 | 1.03 | 1.03 | 1.17 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_G_P_SAMECENTER | 5283.2 ± 295.1 | 5149.2 ± 112.3 | 4658.6 ± 170.0 | 1.03 ± 0.06 | **1.13** ± 0.08 | 1.05 | 1.04 | 1.19 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_P_G_SAMECENTER | 5303.0 ± 275.3 | 5220.5 ± 204.2 | 4548.1 ± 161.1 | 1.02 ± 0.07 | **1.17** ± 0.07 | 1.04 | 1.04 | 1.21 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_D_G_SAMECENTER | 10163.9 ± 389.8 | 10230.3 ± 604.2 | 7814.4 ± 160.2 | 0.99 ± 0.07 | **1.30** ± 0.06 | 1.07 | 1.26 | 1.31 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_F_F_SAMECENTER | 10611.3 ± 249.0 | 9518.5 ± 70.2 | 8216.1 ± 352.7 | 1.11 ± 0.03 | **1.29** ± 0.06 | 1.06 | 1.21 | 1.31 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_G_D_SAMECENTER | 9371.3 ± 268.1 | 9285.8 ± 235.1 | 7473.5 ± 130.8 | 1.01 ± 0.04 | **1.25** ± 0.04 | 1.03 | 1.08 | 1.25 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_H_P_SAMECENTER | 9025.1 ± 322.4 | 8410.4 ± 741.2 | 6717.7 ± 273.8 | 1.07 ± 0.10 | **1.34** ± 0.07 | 1.09 | 1.22 | 1.35 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_P_H_SAMECENTER | 8542.7 ± 356.0 | 9420.3 ± 260.6 | 6587.0 ± 203.4 | 0.91 ± 0.05 | **1.30** ± 0.07 | 0.95 | 1.18 | 1.26 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_D_H_SAMECENTER | 17653.3 ± 1339.4 | 17838.8 ± 587.1 | 11824.2 ± 164.2 | 0.99 ± 0.08 | **1.49** ± 0.12 | 1.00 | 1.23 | 1.48 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_F_G_SAMECENTER | 19577.3 ± 969.7 | 18306.1 ± 484.1 | 13137.3 ± 304.2 | 1.07 ± 0.06 | **1.49** ± 0.08 | 1.07 | 1.18 | 1.49 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_G_F_SAMECENTER | 19391.6 ± 827.5 | 19737.9 ± 379.9 | 13208.3 ± 355.8 | 0.98 ± 0.05 | **1.47** ± 0.07 | 1.04 | 1.26 | 1.48 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_H_D_SAMECENTER | 19808.1 ± 282.4 | 17357.7 ± 357.3 | 11860.1 ± 146.1 | 1.14 ± 0.03 | **1.67** ± 0.03 | 1.08 | 1.32 | 1.65 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_I_P_SAMECENTER | 15660.4 ± 1125.4 | 16288.3 ± 982.2 | 10399.5 ± 292.2 | 0.96 ± 0.09 | **1.51** ± 0.12 | 0.95 | 1.16 | 1.51 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_P_I_SAMECENTER | 16404.2 ± 1082.4 | 15252.9 ± 271.7 | 10325.1 ± 286.4 | 1.08 ± 0.07 | **1.59** ± 0.11 | 1.10 | 1.17 | 1.57 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_D_I_SAMECENTER | 35133.3 ± 1597.6 | 31789.5 ± 1974.6 | 18711.8 ± 805.6 | 1.11 ± 0.09 | **1.88** ± 0.12 | 1.38 | 1.52 | 1.86 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_F_H_SAMECENTER | 36423.3 ± 2766.9 | 35343.4 ± 1424.2 | 20705.9 ± 182.5 | 1.03 ± 0.09 | **1.76** ± 0.13 | 1.27 | 1.47 | 1.78 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_G_G_SAMECENTER | 38999.9 ± 1375.6 | 38167.5 ± 436.1 | 21333.1 ± 432.9 | 1.02 ± 0.04 | **1.83** ± 0.07 | 1.27 | 1.46 | 1.86 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_H_F_SAMECENTER | 37114.9 ± 825.8 | 34886.8 ± 2190.8 | 20639.1 ± 754.0 | 1.06 ± 0.07 | **1.80** ± 0.08 | 1.35 | 1.46 | 1.78 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_I_D_SAMECENTER | 32204.8 ± 2657.6 | 32863.5 ± 1132.8 | 18228.6 ± 735.0 | 0.98 ± 0.09 | **1.77** ± 0.16 | 1.20 | 1.44 | 1.73 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_J_P_SAMECENTER | 31136.5 ± 1505.1 | 28463.2 ± 1806.3 | 16371.3 ± 505.5 | 1.09 ± 0.09 | **1.90** ± 0.11 | 1.48 | 1.50 | 1.93 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_P_J_SAMECENTER | 33161.7 ± 1152.6 | 29545.1 ± 893.2 | 16021.9 ± 166.9 | 1.12 ± 0.05 | **2.07** ± 0.08 | 1.57 | 1.54 | 2.01 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |

#### clang 22.1.8, float, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 27.7 ± 1.3 | 24.4 ± 1.5 | 24.8 ± 1.4 | 1.13 ± 0.09 | **1.11** ± 0.08 | 1.18 | 1.16 | 1.07 | 4.3e-08 / 2.0e-08 | 4.3e-08 / 2.0e-08 |
| VRR_S_P | 26.7 ± 1.9 | 24.2 ± 1.5 | 23.5 ± 1.0 | 1.10 ± 0.11 | **1.13** ± 0.10 | 1.14 | 1.14 | 1.08 | 4.7e-08 / 7.9e-08 | 4.7e-08 / 7.9e-08 |
| VRR_D_S | 35.0 ± 2.2 | 36.0 ± 3.9 | 33.5 ± 3.5 | 0.97 ± 0.12 | **1.04** ± 0.13 | 1.08 | 1.08 | 0.93 | 8.6e-08 / 4.5e-08 | 8.6e-08 / 4.5e-08 |
| VRR_P_P | 53.8 ± 1.2 | 41.3 ± 2.7 | 44.0 ± 6.0 | 1.30 ± 0.09 | **1.22** ± 0.17 | 1.27 | 1.26 | 0.87 | 5.2e-08 / 8.0e-08 | 5.5e-08 / 8.0e-08 |
| VRR_S_D | 34.5 ± 1.8 | 34.4 ± 2.1 | 32.1 ± 2.0 | 1.01 ± 0.08 | **1.08** ± 0.09 | 1.07 | 1.04 | 0.93 | 6.3e-08 / 9.1e-08 | 6.3e-08 / 9.1e-08 |
| VRR_D_P | 192.2 ± 9.8 | 102.0 ± 9.1 | 91.1 ± 1.6 | 1.88 ± 0.19 | **2.11** ± 0.11 | 2.10 | 2.14 | 1.76 | 8.3e-08 / 8.8e-08 | 6.5e-08 / 8.4e-08 |
| VRR_F_S | 75.0 ± 1.3 | 74.7 ± 1.3 | 64.3 ± 1.8 | 1.00 ± 0.03 | **1.17** ± 0.04 | 1.14 | 1.15 | 1.11 | 6.6e-08 / 4.9e-08 | 6.6e-08 / 4.9e-08 |
| VRR_P_D | 162.7 ± 21.9 | 96.9 ± 1.5 | 96.4 ± 1.2 | 1.68 ± 0.23 | **1.69** ± 0.23 | 1.69 | 1.67 | 1.53 | 6.9e-08 / 1.8e-07 | 7.5e-08 / 1.6e-07 |
| VRR_S_F | 75.3 ± 1.2 | 74.5 ± 1.5 | 63.2 ± 0.5 | 1.01 ± 0.03 | **1.19** ± 0.02 | 1.19 | 1.19 | 1.14 | 9.3e-08 / 1.8e-07 | 9.3e-08 / 1.8e-07 |
| VRR_D_D | 751.5 ± 21.5 | 331.5 ± 45.2 | 265.2 ± 19.1 | 2.27 ± 0.32 | **2.83** ± 0.22 | 2.29 | 2.80 | 2.83 | 1.0e-07 / 1.6e-07 | 8.4e-08 / 1.3e-07 |
| VRR_F_P | 594.9 ± 25.2 | 231.6 ± 15.4 | 177.6 ± 1.2 | 2.57 ± 0.20 | **3.35** ± 0.14 | 3.12 | 3.35 | 3.35 | 1.1e-07 / 8.5e-08 | 7.6e-08 / 7.3e-08 |
| VRR_G_S | 171.4 ± 3.9 | 159.9 ± 1.3 | 132.2 ± 2.9 | 1.07 ± 0.03 | **1.30** ± 0.04 | 1.32 | 1.32 | 1.31 | 5.7e-08 / 6.2e-08 | 5.7e-08 / 4.3e-08 |
| VRR_P_F | 525.4 ± 34.9 | 242.2 ± 19.5 | 238.3 ± 25.6 | 2.17 ± 0.23 | **2.20** ± 0.28 | 2.47 | 2.23 | 2.23 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 2.6e-07 |
| VRR_S_G | 172.6 ± 8.5 | 159.5 ± 0.8 | 132.7 ± 9.2 | 1.08 ± 0.05 | **1.30** ± 0.11 | 1.30 | 1.31 | 1.32 | 9.6e-08 / 3.0e-07 | 1.1e-07 / 3.0e-07 |
| VRR_D_F | 1587.8 ± 45.0 | 996.4 ± 49.3 | 772.8 ± 26.3 | 1.59 ± 0.09 | **2.05** ± 0.09 | 2.01 | 1.99 | 2.06 | 9.6e-08 / 1.8e-07 | 1.3e-07 / 2.3e-07 |
| VRR_F_D | 1804.5 ± 146.9 | 870.4 ± 93.5 | 588.5 ± 93.1 | 2.07 ± 0.28 | **3.07** ± 0.55 | 2.52 | 3.58 | 3.06 | 8.4e-08 / 1.4e-07 | 1.1e-07 / 1.5e-07 |
| VRR_G_P | 1282.4 ± 85.1 | 517.9 ± 39.1 | 326.8 ± 17.9 | 2.48 ± 0.25 | **3.92** ± 0.34 | 3.26 | 3.94 | 3.92 | 8.0e-08 / 7.8e-08 | 8.2e-08 / 6.3e-08 |
| VRR_H_S | 335.1 ± 16.6 | 304.4 ± 2.5 | 242.6 ± 4.0 | 1.10 ± 0.06 | **1.38** ± 0.07 | 1.39 | 1.39 | 1.40 | 5.7e-08 / 4.3e-08 | 7.1e-08 / 5.2e-08 |
| VRR_P_G | 907.8 ± 97.6 | 510.3 ± 36.4 | 410.1 ± 37.1 | 1.78 ± 0.23 | **2.21** ± 0.31 | 1.94 | 2.03 | 2.20 | 1.1e-07 / 2.5e-07 | 1.3e-07 / 2.3e-07 |
| VRR_S_H | 349.4 ± 19.0 | 307.4 ± 2.3 | 244.7 ± 2.0 | 1.14 ± 0.06 | **1.43** ± 0.08 | 1.42 | 1.43 | 1.45 | 1.2e-07 / 2.9e-07 | 1.2e-07 / 2.9e-07 |
| VRR_D_G | 3151.1 ± 111.1 | 1901.7 ± 89.6 | 1623.9 ± 12.3 | 1.66 ± 0.10 | **1.94** ± 0.07 | 1.89 | 2.01 | 1.93 | 1.3e-07 / 2.9e-07 | 6.8e-08 / 3.3e-07 |
| VRR_F_F | 3863.7 ± 206.2 | 2374.5 ± 112.5 | 1428.9 ± 47.8 | 1.63 ± 0.12 | **2.70** ± 0.17 | 2.21 | 2.75 | 2.71 | 1.7e-07 / 1.9e-07 | 1.0e-07 / 1.6e-07 |
| VRR_G_D | 3641.4 ± 462.4 | 1717.4 ± 112.3 | 1074.8 ± 21.3 | 2.12 ± 0.30 | **3.39** ± 0.44 | 2.85 | 3.47 | 3.38 | 7.9e-08 / 1.1e-07 | 9.0e-08 / 9.8e-08 |
| VRR_H_P | 2485.1 ± 67.7 | 996.8 ± 42.2 | 641.6 ± 55.6 | 2.49 ± 0.13 | **3.87** ± 0.35 | 3.01 | 4.02 | 3.89 | 8.5e-08 / 9.0e-08 | 9.0e-08 / 8.8e-08 |
| VRR_I_S | 634.0 ± 76.2 | 541.3 ± 10.0 | 383.6 ± 6.9 | 1.17 ± 0.14 | **1.65** ± 0.20 | 1.68 | 1.65 | 1.65 | 1.1e-07 / 4.3e-08 | 1.1e-07 / 5.7e-08 |
| VRR_P_H | 1735.2 ± 108.7 | 903.6 ± 46.9 | 802.7 ± 48.4 | 1.92 ± 0.16 | **2.16** ± 0.19 | 1.97 | 2.23 | 2.17 | 1.1e-07 / 2.7e-07 | 8.1e-08 / 3.0e-07 |
| VRR_S_I | 656.0 ± 35.9 | 537.1 ± 11.6 | 383.5 ± 7.5 | 1.22 ± 0.07 | **1.71** ± 0.10 | 1.74 | 1.73 | 1.71 | 1.2e-07 / 3.4e-07 | 6.3e-08 / 3.4e-07 |
| VRR_D_H | 5772.1 ± 20.3 | 3355.4 ± 258.5 | 2650.7 ± 184.3 | 1.72 ± 0.13 | **2.18** ± 0.15 | 1.96 | 2.26 | 2.19 | 1.3e-07 / 2.9e-07 | 1.6e-07 / 3.3e-07 |
| VRR_F_G | 7970.1 ± 59.5 | 5447.8 ± 252.3 | 2556.4 ± 99.6 | 1.46 ± 0.07 | **3.12** ± 0.12 | 2.34 | 3.12 | 3.11 | 1.5e-07 / 2.1e-07 | 1.7e-07 / 2.6e-07 |
| VRR_G_F | 8740.7 ± 115.1 | 4110.2 ± 162.1 | 1984.2 ± 49.1 | 2.13 ± 0.09 | **4.41** ± 0.12 | 2.92 | 4.47 | 4.40 | 1.4e-07 / 1.9e-07 | 2.1e-07 / 1.4e-07 |
| VRR_H_D | 7749.4 ± 28.3 | 2967.3 ± 93.9 | 1614.4 ± 24.1 | 2.61 ± 0.08 | **4.80** ± 0.07 | 3.35 | 4.87 | 4.79 | 1.2e-07 / 1.3e-07 | 1.4e-07 / 1.1e-07 |
| VRR_I_P | 4944.4 ± 40.9 | 2010.8 ± 721.4 | 982.7 ± 87.2 | 2.46 ± 0.88 | **5.03** ± 0.45 | 3.62 | 5.33 | 5.01 | 1.1e-07 / 9.6e-08 | 1.0e-07 / 7.8e-08 |
| VRR_J_S | 1119.4 ± 38.8 | 929.6 ± 23.3 | 587.1 ± 5.9 | 1.20 ± 0.05 | **1.91** ± 0.07 | 1.58 | 1.88 | 1.91 | 7.8e-08 / 9.4e-08 | 1.1e-07 / 6.7e-08 |
| VRR_P_I | 2842.4 ± 91.7 | 1612.7 ± 114.2 | 1174.0 ± 101.3 | 1.76 ± 0.14 | **2.42** ± 0.22 | 2.09 | 2.43 | 2.42 | 1.2e-07 / 2.7e-07 | 1.0e-07 / 2.5e-07 |
| VRR_S_J | 1098.4 ± 31.5 | 920.2 ± 17.8 | 599.6 ± 3.1 | 1.19 ± 0.04 | **1.83** ± 0.05 | 1.62 | 1.82 | 1.83 | 1.4e-07 / 3.2e-07 | 1.1e-07 / 3.2e-07 |
| VRR_D_I | 9326.6 ± 29.6 | 4875.7 ± 92.6 | 3499.5 ± 29.2 | 1.91 ± 0.04 | **2.67** ± 0.02 | 1.94 | 2.59 | 2.66 | 9.3e-08 / 3.0e-07 | 1.5e-07 / 3.6e-07 |
| VRR_F_H | 13401.6 ± 125.0 | 8380.4 ± 266.8 | 5427.0 ± 2666.8 | 1.60 ± 0.05 | **2.47** ± 1.21 | 2.36 | 3.03 | 3.20 | 1.5e-07 / 2.9e-07 | 1.0e-07 / 3.9e-07 |
| VRR_G_G | 16252.2 ± 101.5 | 11740.5 ± 3038.9 | 3670.6 ± 147.5 | 1.38 ± 0.36 | **4.43** ± 0.18 | 2.94 | 4.54 | 4.43 | 8.7e-08 / 1.9e-07 | 9.3e-08 / 3.1e-07 |
| VRR_H_F | 16514.1 ± 108.9 | 6565.5 ± 203.8 | 2991.1 ± 178.5 | 2.52 ± 0.08 | **5.52** ± 0.33 | 3.75 | 5.58 | 5.54 | 1.0e-07 / 2.3e-07 | 8.4e-08 / 2.2e-07 |
| VRR_I_D | 13696.8 ± 63.5 | 4177.7 ± 97.9 | 2296.7 ± 51.4 | 3.28 ± 0.08 | **5.96** ± 0.14 | 4.11 | 6.17 | 5.99 | 1.4e-07 / 1.8e-07 | 8.4e-08 / 1.5e-07 |
| VRR_J_P | 7784.0 ± 164.8 | 2610.3 ± 114.2 | 1499.9 ± 29.9 | 2.98 ± 0.14 | **5.19** ± 0.15 | 3.68 | 5.37 | 5.18 | 7.2e-08 / 1.1e-07 | 1.0e-07 / 1.1e-07 |
| VRR_K_S | 2055.1 ± 326.9 | 1567.3 ± 38.9 | 891.1 ± 10.3 | 1.31 ± 0.21 | **2.31** ± 0.37 | 1.96 | 2.37 | 2.30 | 5.5e-08 / 1.3e-07 | 9.3e-08 / 5.2e-08 |
| VRR_P_J | 5201.5 ± 45.9 | 2582.8 ± 174.0 | 1884.0 ± 91.0 | 2.01 ± 0.14 | **2.76** ± 0.14 | 2.24 | 2.70 | 2.74 | 6.1e-08 / 3.5e-07 | 1.2e-07 / 3.5e-07 |
| VRR_S_K | 1870.1 ± 42.1 | 1647.2 ± 73.3 | 865.3 ± 20.0 | 1.14 ± 0.06 | **2.16** ± 0.07 | 1.99 | 2.21 | 2.15 | 7.6e-08 / 3.7e-07 | 1.3e-07 / 3.7e-07 |
| VRR_P_S_SAMECENTER | 22.1 ± 1.5 | 21.7 ± 1.3 | 22.1 ± 1.1 | 1.02 ± 0.09 | **1.00** ± 0.08 | 1.02 | 1.02 | 1.02 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_S_P_SAMECENTER | 22.3 ± 1.0 | 21.8 ± 0.6 | 22.0 ± 0.6 | 1.02 ± 0.05 | **1.01** ± 0.05 | 1.02 | 1.02 | 1.02 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_D_S_SAMECENTER | 34.5 ± 1.5 | 36.9 ± 2.5 | 33.9 ± 2.0 | 0.94 ± 0.07 | **1.02** ± 0.07 | 1.02 | 1.02 | 0.99 | 4.8e-08 / 6.5e-08 | 4.8e-08 / 6.5e-08 |
| VRR_P_P_SAMECENTER | 44.8 ± 0.5 | 40.6 ± 1.6 | 40.1 ± 1.5 | 1.10 ± 0.04 | **1.12** ± 0.04 | 1.14 | 1.13 | 0.82 | 4.8e-08 / 6.5e-08 | 4.8e-08 / 6.5e-08 |
| VRR_S_D_SAMECENTER | 34.1 ± 2.5 | 35.9 ± 2.8 | 33.3 ± 2.7 | 0.95 ± 0.10 | **1.02** ± 0.11 | 1.04 | 1.03 | 1.00 | 4.8e-08 / 6.5e-08 | 4.8e-08 / 6.5e-08 |
| VRR_D_P_SAMECENTER | 55.0 ± 7.1 | 54.2 ± 6.2 | 61.1 ± 20.1 | 1.01 ± 0.17 | **0.90** ± 0.32 | 0.99 | 1.03 | 0.60 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| VRR_F_S_SAMECENTER | 68.8 ± 9.2 | 59.7 ± 2.1 | 59.4 ± 1.9 | 1.15 ± 0.16 | **1.16** ± 0.16 | 1.16 | 1.17 | 1.12 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| VRR_P_D_SAMECENTER | 52.0 ± 2.7 | 52.4 ± 2.6 | 54.7 ± 2.9 | 0.99 ± 0.07 | **0.95** ± 0.07 | 1.02 | 1.02 | 0.63 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| VRR_S_F_SAMECENTER | 63.3 ± 1.7 | 59.8 ± 1.9 | 59.2 ± 2.5 | 1.06 ± 0.04 | **1.07** ± 0.05 | 1.06 | 1.07 | 1.03 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| VRR_D_D_SAMECENTER | 107.6 ± 3.8 | 100.9 ± 4.9 | 101.6 ± 4.3 | 1.07 ± 0.06 | **1.06** ± 0.06 | 1.06 | 1.06 | 0.83 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_F_P_SAMECENTER | 94.8 ± 2.1 | 86.5 ± 1.9 | 87.9 ± 2.5 | 1.10 ± 0.03 | **1.08** ± 0.04 | 1.15 | 1.15 | 0.88 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_G_S_SAMECENTER | 62.8 ± 1.7 | 61.4 ± 7.5 | 57.7 ± 4.7 | 1.02 ± 0.13 | **1.09** ± 0.09 | 1.02 | 1.02 | 0.64 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_P_F_SAMECENTER | 94.3 ± 4.8 | 87.3 ± 4.0 | 92.6 ± 8.5 | 1.08 ± 0.07 | **1.02** ± 0.11 | 1.10 | 1.09 | 0.76 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_S_G_SAMECENTER | 61.1 ± 2.3 | 55.4 ± 3.8 | 55.3 ± 2.9 | 1.10 ± 0.09 | **1.11** ± 0.07 | 1.05 | 1.04 | 0.64 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_D_F_SAMECENTER | 215.7 ± 5.1 | 196.2 ± 3.8 | 188.4 ± 9.9 | 1.10 ± 0.03 | **1.14** ± 0.07 | 1.09 | 1.14 | 1.14 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_F_D_SAMECENTER | 218.5 ± 4.8 | 195.9 ± 4.9 | 195.3 ± 21.2 | 1.12 ± 0.04 | **1.12** ± 0.12 | 1.10 | 1.11 | 1.13 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_G_P_SAMECENTER | 146.3 ± 3.7 | 141.7 ± 8.7 | 160.7 ± 22.9 | 1.03 ± 0.07 | **0.91** ± 0.13 | 1.06 | 0.84 | 0.92 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_H_S_SAMECENTER | 109.1 ± 3.2 | 121.6 ± 2.6 | 116.2 ± 4.8 | 0.90 ± 0.03 | **0.94** ± 0.05 | 1.02 | 1.02 | 0.81 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_P_G_SAMECENTER | 144.8 ± 2.1 | 139.9 ± 9.4 | 155.0 ± 19.5 | 1.04 ± 0.07 | **0.93** ± 0.12 | 1.07 | 0.95 | 0.97 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_S_H_SAMECENTER | 100.6 ± 4.9 | 116.7 ± 13.7 | 109.3 ± 9.9 | 0.86 ± 0.11 | **0.92** ± 0.09 | 1.00 | 1.00 | 0.78 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_D_G_SAMECENTER | 473.8 ± 11.5 | 489.0 ± 66.3 | 361.1 ± 4.3 | 0.97 ± 0.13 | **1.31** ± 0.04 | 1.07 | 1.30 | 1.30 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_F_F_SAMECENTER | 521.2 ± 37.2 | 507.6 ± 6.1 | 436.8 ± 10.0 | 1.03 ± 0.07 | **1.19** ± 0.09 | 1.03 | 1.17 | 1.20 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_G_D_SAMECENTER | 452.0 ± 12.6 | 447.6 ± 11.9 | 372.2 ± 8.0 | 1.01 ± 0.04 | **1.21** ± 0.04 | 0.93 | 1.22 | 1.22 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_H_P_SAMECENTER | 373.8 ± 46.6 | 325.6 ± 37.3 | 240.3 ± 12.8 | 1.15 ± 0.19 | **1.56** ± 0.21 | 1.11 | 1.54 | 1.56 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_I_S_SAMECENTER | 192.5 ± 26.3 | 171.9 ± 15.0 | 241.3 ± 47.1 | 1.12 ± 0.18 | **0.80** ± 0.19 | 1.10 | 0.83 | 0.78 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_P_H_SAMECENTER | 364.2 ± 30.0 | 312.1 ± 8.3 | 242.5 ± 12.5 | 1.17 ± 0.10 | **1.50** ± 0.15 | 1.18 | 1.47 | 1.40 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_S_I_SAMECENTER | 205.2 ± 32.5 | 190.1 ± 20.7 | 263.0 ± 9.9 | 1.08 ± 0.21 | **0.78** ± 0.13 | 1.15 | 0.82 | 0.78 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_D_H_SAMECENTER | 846.3 ± 41.9 | 821.0 ± 41.1 | 794.6 ± 68.8 | 1.03 ± 0.07 | **1.07** ± 0.11 | 1.04 | 1.11 | 1.10 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_F_G_SAMECENTER | 1004.6 ± 28.9 | 1006.1 ± 53.0 | 913.6 ± 41.3 | 1.00 ± 0.06 | **1.10** ± 0.06 | 1.05 | 1.12 | 1.11 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_G_F_SAMECENTER | 972.6 ± 44.3 | 1004.4 ± 28.9 | 911.3 ± 35.9 | 0.97 ± 0.05 | **1.07** ± 0.06 | 0.97 | 1.07 | 1.07 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_H_D_SAMECENTER | 814.7 ± 29.2 | 819.1 ± 34.9 | 766.7 ± 43.9 | 0.99 ± 0.06 | **1.06** ± 0.07 | 1.01 | 1.05 | 1.05 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_I_P_SAMECENTER | 558.1 ± 47.9 | 586.2 ± 47.0 | 561.2 ± 46.1 | 0.95 ± 0.11 | **0.99** ± 0.12 | 0.95 | 0.97 | 0.98 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_J_S_SAMECENTER | 425.0 ± 30.8 | 495.6 ± 16.7 | 367.7 ± 11.9 | 0.86 ± 0.07 | **1.16** ± 0.09 | 0.87 | 1.05 | 1.15 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| VRR_P_I_SAMECENTER | 615.7 ± 55.0 | 549.4 ± 35.1 | 569.7 ± 20.3 | 1.12 ± 0.12 | **1.08** ± 0.10 | 1.12 | 1.11 | 1.09 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_S_J_SAMECENTER | 433.8 ± 47.7 | 438.2 ± 73.7 | 329.0 ± 54.7 | 0.99 ± 0.20 | **1.32** ± 0.26 | 1.02 | 1.23 | 1.32 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| VRR_D_I_SAMECENTER | 1453.2 ± 43.2 | 1448.3 ± 17.8 | 1469.0 ± 31.1 | 1.00 ± 0.03 | **0.99** ± 0.04 | 1.00 | 1.00 | 0.99 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_F_H_SAMECENTER | 1682.1 ± 93.3 | 1710.3 ± 36.7 | 1851.7 ± 79.2 | 0.98 ± 0.06 | **0.91** ± 0.06 | 1.00 | 0.89 | 0.91 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_G_G_SAMECENTER | 1759.1 ± 81.2 | 1702.9 ± 126.1 | 1698.3 ± 33.1 | 1.03 ± 0.09 | **1.04** ± 0.05 | 1.00 | 1.03 | 1.04 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_H_F_SAMECENTER | 1672.4 ± 70.3 | 1643.2 ± 74.7 | 1662.3 ± 75.4 | 1.02 ± 0.06 | **1.01** ± 0.06 | 1.00 | 0.98 | 1.01 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_I_D_SAMECENTER | 1480.1 ± 31.0 | 1457.5 ± 38.6 | 1520.9 ± 63.6 | 1.02 ± 0.03 | **0.97** ± 0.05 | 0.98 | 1.02 | 0.98 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_J_P_SAMECENTER | 1158.4 ± 54.7 | 1055.2 ± 25.6 | 1078.6 ± 66.5 | 1.10 ± 0.06 | **1.07** ± 0.08 | 1.10 | 1.11 | 1.07 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_K_S_SAMECENTER | 879.7 ± 65.3 | 942.4 ± 102.1 | 397.1 ± 19.4 | 0.93 ± 0.12 | **2.22** ± 0.20 | 1.53 | 2.22 | 2.23 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| VRR_P_J_SAMECENTER | 1166.8 ± 23.7 | 1037.0 ± 42.7 | 1078.6 ± 53.5 | 1.13 ± 0.05 | **1.08** ± 0.06 | 1.12 | 1.13 | 1.09 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_S_K_SAMECENTER | 880.2 ± 50.6 | 949.5 ± 60.6 | 394.7 ± 14.9 | 0.93 ± 0.08 | **2.23** ± 0.15 | 1.63 | 2.21 | 2.25 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_P_P | 90.6 ± 4.2 | 80.6 ± 3.5 | 68.5 ± 1.1 | 1.12 ± 0.07 | **1.32** ± 0.06 | 1.06 | 1.09 | 1.33 | 9.9e-08 / 5.6e-08 | 9.9e-08 / 5.6e-08 |
| HRR_D_P | 192.6 ± 24.6 | 181.0 ± 15.8 | 130.0 ± 1.1 | 1.06 ± 0.16 | **1.48** ± 0.19 | 1.17 | 1.14 | 1.45 | 7.3e-08 / 8.1e-08 | 7.3e-08 / 7.8e-08 |
| HRR_P_D | 162.2 ± 8.3 | 157.9 ± 13.2 | 131.5 ± 0.7 | 1.03 ± 0.10 | **1.23** ± 0.06 | 1.10 | 1.11 | 1.21 | 7.6e-08 / 6.1e-07 | 1.1e-07 / 4.0e-07 |
| HRR_D_D | 536.4 ± 62.2 | 353.7 ± 5.5 | 304.6 ± 33.0 | 1.52 ± 0.18 | **1.76** ± 0.28 | 1.64 | 1.58 | 1.74 | 7.4e-08 / 1.4e-07 | 8.4e-08 / 1.3e-07 |
| HRR_F_P | 528.8 ± 5.8 | 336.0 ± 15.0 | 262.6 ± 25.1 | 1.57 ± 0.07 | **2.01** ± 0.19 | 1.72 | 1.76 | 2.09 | 6.9e-08 / 6.6e-08 | 7.6e-08 / 5.9e-08 |
| HRR_P_F | 484.9 ± 25.3 | 333.1 ± 30.9 | 259.1 ± 28.6 | 1.46 ± 0.15 | **1.87** ± 0.23 | 1.76 | 1.75 | 1.98 | 1.5e-07 / 6.2e-07 | 1.2e-07 / 4.3e-07 |
| HRR_D_F | 1356.3 ± 17.0 | 995.3 ± 22.6 | 819.1 ± 24.9 | 1.36 ± 0.04 | **1.66** ± 0.05 | 1.55 | 1.45 | 1.69 | 1.3e-07 / 2.4e-06 | 1.3e-07 / 1.6e-06 |
| HRR_F_D | 1234.9 ± 67.4 | 894.8 ± 26.1 | 678.5 ± 6.9 | 1.38 ± 0.09 | **1.82** ± 0.10 | 1.62 | 1.47 | 1.81 | 1.4e-07 / 1.0e-07 | 2.4e-07 / 1.5e-07 |
| HRR_G_P | 917.9 ± 53.0 | 613.3 ± 37.0 | 416.2 ± 30.0 | 1.50 ± 0.12 | **2.21** ± 0.20 | 1.74 | 1.61 | 2.19 | 9.3e-08 / 7.3e-08 | 9.3e-08 / 6.3e-08 |
| HRR_P_G | 911.5 ± 59.8 | 584.1 ± 12.4 | 413.8 ± 6.2 | 1.56 ± 0.11 | **2.20** ± 0.15 | 1.84 | 1.62 | 2.18 | 1.3e-07 / 7.8e-07 | 1.3e-07 / 5.4e-07 |
| HRR_D_G | 2400.6 ± 126.5 | 1764.6 ± 95.5 | 1299.9 ± 40.0 | 1.36 ± 0.10 | **1.85** ± 0.11 | 1.44 | 1.33 | 1.88 | 1.5e-07 / 2.9e-06 | 9.0e-08 / 1.9e-06 |
| HRR_F_F | 2437.8 ± 266.8 | 2044.5 ± 177.1 | 1788.3 ± 47.2 | 1.19 ± 0.17 | **1.36** ± 0.15 | 1.23 | 1.22 | 1.42 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_G_D | 1978.2 ± 118.7 | 1703.3 ± 94.7 | 1121.1 ± 17.1 | 1.16 ± 0.09 | **1.76** ± 0.11 | 1.40 | 1.39 | 1.75 | 8.3e-08 / 1.4e-07 | 9.0e-08 / 9.8e-08 |
| HRR_H_P | 1614.0 ± 101.6 | 1278.8 ± 21.6 | 705.3 ± 39.7 | 1.26 ± 0.08 | **2.29** ± 0.19 | 1.72 | 1.70 | 2.31 | 8.0e-08 / 1.1e-07 | 9.0e-08 / 6.9e-08 |
| HRR_P_H | 1470.9 ± 83.8 | 1219.7 ± 44.0 | 739.6 ± 11.8 | 1.21 ± 0.08 | **1.99** ± 0.12 | 1.69 | 1.59 | 2.00 | 1.8e-07 / 6.0e-07 | 8.1e-08 / 4.0e-07 |
| HRR_D_H | 4082.8 ± 350.2 | 3525.0 ± 181.9 | 2130.5 ± 18.7 | 1.16 ± 0.12 | **1.92** ± 0.17 | 1.36 | 1.56 | 1.91 | 1.9e-07 / 2.5e-06 | 1.9e-07 / 1.9e-06 |
| HRR_F_G | 4959.0 ± 277.9 | 4017.7 ± 449.9 | 2694.0 ± 47.8 | 1.23 ± 0.15 | **1.84** ± 0.11 | 1.32 | 1.38 | 1.80 | 2.7e-07 / 8.1e-06 | 2.0e-07 / 7.6e-06 |
| HRR_G_F | 4127.4 ± 151.9 | 3535.4 ± 303.1 | 3025.8 ± 92.2 | 1.17 ± 0.11 | **1.36** ± 0.07 | 1.22 | 1.22 | 1.38 | 3.2e-07 / 2.0e-07 | 1.8e-07 / 1.4e-07 |
| HRR_H_D | 3275.5 ± 75.5 | 2680.7 ± 64.9 | 1896.8 ± 38.9 | 1.22 ± 0.04 | **1.73** ± 0.05 | 1.38 | 1.64 | 1.72 | 1.8e-07 / 1.6e-07 | 1.4e-07 / 1.1e-07 |
| HRR_I_P | 2371.8 ± 213.4 | 2011.3 ± 80.5 | 1180.2 ± 62.5 | 1.18 ± 0.12 | **2.01** ± 0.21 | 1.52 | 1.66 | 2.01 | 9.6e-08 / 6.6e-08 | 1.6e-07 / 7.8e-08 |
| HRR_P_I | 2409.8 ± 190.8 | 2022.8 ± 60.4 | 1328.2 ± 36.2 | 1.19 ± 0.10 | **1.81** ± 0.15 | 1.54 | 1.61 | 1.81 | 1.7e-07 / 5.5e-07 | 1.3e-07 / 4.2e-07 |
| HRR_D_I | 6202.1 ± 603.2 | 5048.0 ± 737.4 | 3003.1 ± 25.5 | 1.23 ± 0.22 | **2.07** ± 0.20 | 1.42 | 1.51 | 2.05 | 1.0e-07 / 1.9e-06 | 1.6e-07 / 1.3e-06 |
| HRR_F_H | 7560.7 ± 641.2 | 6692.5 ± 98.8 | 3572.1 ± 28.6 | 1.13 ± 0.10 | **2.12** ± 0.18 | 1.30 | 1.42 | 2.12 | 1.1e-07 / 6.9e-06 | 1.4e-07 / 7.0e-06 |
| HRR_G_G | 7789.7 ± 475.9 | 6304.4 ± 422.2 | 4033.8 ± 59.6 | 1.24 ± 0.11 | **1.93** ± 0.12 | 1.21 | 1.26 | 1.84 | 1.2e-07 / 3.1e-07 | 1.1e-07 / 3.1e-07 |
| HRR_H_F | 6429.0 ± 460.4 | 5524.1 ± 344.8 | 3516.4 ± 23.7 | 1.16 ± 0.11 | **1.83** ± 0.13 | 1.18 | 1.26 | 1.83 | 1.1e-07 / 2.2e-07 | 8.4e-08 / 2.2e-07 |
| HRR_I_D | 5127.5 ± 230.2 | 4403.2 ± 168.5 | 2686.0 ± 33.5 | 1.16 ± 0.07 | **1.91** ± 0.09 | 1.46 | 1.59 | 1.83 | 8.8e-08 / 1.5e-07 | 1.1e-07 / 1.5e-07 |
| HRR_J_P | 3679.0 ± 57.7 | 3009.2 ± 132.1 | 1788.4 ± 24.5 | 1.22 ± 0.06 | **2.06** ± 0.04 | 1.58 | 1.68 | 2.07 | 1.1e-07 / 9.0e-08 | 1.0e-07 / 7.1e-08 |
| HRR_P_J | 3513.0 ± 325.9 | 3152.6 ± 97.2 | 2105.7 ± 15.3 | 1.11 ± 0.11 | **1.67** ± 0.16 | 1.48 | 1.61 | 1.67 | 9.2e-08 / 4.6e-07 | 1.2e-07 / 4.2e-07 |
| HRR_P_P_SAMECENTER | 55.5 ± 2.3 | 53.9 ± 3.7 | 52.6 ± 2.0 | 1.03 ± 0.08 | **1.06** ± 0.06 | 1.05 | 1.07 | 1.03 | 4.8e-08 / 6.5e-08 | 4.8e-08 / 6.5e-08 |
| HRR_D_P_SAMECENTER | 128.9 ± 3.5 | 124.8 ± 3.0 | 118.0 ± 3.2 | 1.03 ± 0.04 | **1.09** ± 0.04 | 1.02 | 1.02 | 0.96 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| HRR_P_D_SAMECENTER | 129.8 ± 1.9 | 123.1 ± 2.9 | 117.8 ± 3.5 | 1.05 ± 0.03 | **1.10** ± 0.04 | 1.01 | 0.98 | 1.13 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| HRR_D_D_SAMECENTER | 232.0 ± 10.2 | 237.4 ± 17.8 | 170.4 ± 2.3 | 0.98 ± 0.09 | **1.36** ± 0.06 | 1.15 | 1.15 | 1.37 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_F_P_SAMECENTER | 193.2 ± 5.8 | 194.9 ± 3.9 | 146.9 ± 1.8 | 0.99 ± 0.04 | **1.32** ± 0.04 | 1.05 | 1.00 | 1.23 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_P_F_SAMECENTER | 198.0 ± 13.0 | 194.1 ± 15.2 | 148.5 ± 2.7 | 1.02 ± 0.10 | **1.33** ± 0.09 | 1.01 | 1.02 | 1.29 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_D_F_SAMECENTER | 353.0 ± 16.8 | 346.5 ± 13.4 | 288.8 ± 21.7 | 1.02 ± 0.06 | **1.22** ± 0.11 | 1.14 | 1.13 | 1.20 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| HRR_F_D_SAMECENTER | 349.8 ± 7.7 | 339.2 ± 5.0 | 284.4 ± 5.1 | 1.03 ± 0.03 | **1.23** ± 0.03 | 1.10 | 1.11 | 1.14 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| HRR_G_P_SAMECENTER | 280.0 ± 11.2 | 285.1 ± 14.6 | 240.4 ± 13.9 | 0.98 ± 0.06 | **1.16** ± 0.08 | 1.07 | 1.05 | 1.15 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| HRR_P_G_SAMECENTER | 269.4 ± 5.1 | 281.8 ± 11.7 | 235.0 ± 7.6 | 0.96 ± 0.04 | **1.15** ± 0.04 | 1.04 | 1.04 | 1.13 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| HRR_D_G_SAMECENTER | 621.1 ± 19.3 | 635.2 ± 8.9 | 578.9 ± 22.1 | 0.98 ± 0.03 | **1.07** ± 0.05 | 1.03 | 1.03 | 1.08 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_F_F_SAMECENTER | 639.2 ± 15.7 | 642.6 ± 16.1 | 631.2 ± 4.3 | 0.99 ± 0.03 | **1.01** ± 0.03 | 1.00 | 0.99 | 1.00 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_G_D_SAMECENTER | 647.6 ± 29.1 | 628.2 ± 17.4 | 588.6 ± 25.6 | 1.03 ± 0.05 | **1.10** ± 0.07 | 1.08 | 1.11 | 1.10 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_H_P_SAMECENTER | 477.6 ± 26.1 | 476.7 ± 24.4 | 409.1 ± 14.5 | 1.00 ± 0.08 | **1.17** ± 0.08 | 1.06 | 1.05 | 1.16 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_P_H_SAMECENTER | 455.4 ± 17.6 | 446.7 ± 23.0 | 411.5 ± 17.6 | 1.02 ± 0.07 | **1.11** ± 0.06 | 0.93 | 1.00 | 1.11 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_D_H_SAMECENTER | 1039.9 ± 84.0 | 1011.2 ± 86.8 | 958.1 ± 36.1 | 1.03 ± 0.12 | **1.09** ± 0.10 | 0.98 | 1.11 | 1.07 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_F_G_SAMECENTER | 1207.7 ± 85.8 | 1214.1 ± 105.5 | 1098.8 ± 11.9 | 0.99 ± 0.11 | **1.10** ± 0.08 | 1.04 | 1.13 | 1.09 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_G_F_SAMECENTER | 1197.8 ± 15.3 | 1178.2 ± 45.1 | 1097.0 ± 19.3 | 1.02 ± 0.04 | **1.09** ± 0.02 | 1.01 | 1.10 | 1.09 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_H_D_SAMECENTER | 1031.6 ± 83.2 | 1015.3 ± 67.5 | 948.0 ± 16.1 | 1.02 ± 0.11 | **1.09** ± 0.09 | 1.01 | 1.08 | 1.09 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_I_P_SAMECENTER | 855.3 ± 53.5 | 842.2 ± 48.3 | 643.2 ± 9.6 | 1.02 ± 0.09 | **1.33** ± 0.09 | 1.06 | 1.21 | 1.33 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_P_I_SAMECENTER | 930.8 ± 48.9 | 807.9 ± 61.7 | 637.9 ± 7.7 | 1.15 ± 0.11 | **1.46** ± 0.08 | 1.11 | 1.34 | 1.45 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_D_I_SAMECENTER | 1836.2 ± 154.6 | 1850.3 ± 112.9 | 1330.5 ± 47.6 | 0.99 ± 0.10 | **1.38** ± 0.13 | 1.32 | 1.51 | 1.39 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_F_H_SAMECENTER | 2060.1 ± 115.2 | 2107.0 ± 103.2 | 1527.5 ± 30.2 | 0.98 ± 0.07 | **1.35** ± 0.08 | 1.20 | 1.46 | 1.35 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_G_G_SAMECENTER | 2198.8 ± 252.8 | 2114.8 ± 107.0 | 1600.1 ± 42.1 | 1.04 ± 0.13 | **1.37** ± 0.16 | 1.24 | 1.47 | 1.37 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_H_F_SAMECENTER | 2126.5 ± 52.0 | 2096.4 ± 51.3 | 1511.7 ± 20.1 | 1.01 ± 0.04 | **1.41** ± 0.04 | 1.27 | 1.49 | 1.40 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_I_D_SAMECENTER | 1905.7 ± 104.6 | 1870.2 ± 117.0 | 1325.6 ± 38.5 | 1.02 ± 0.08 | **1.44** ± 0.09 | 1.33 | 1.52 | 1.45 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_J_P_SAMECENTER | 1536.8 ± 74.7 | 1448.3 ± 87.6 | 949.7 ± 8.3 | 1.06 ± 0.08 | **1.62** ± 0.08 | 1.33 | 1.67 | 1.61 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_P_J_SAMECENTER | 1487.8 ± 101.6 | 1457.9 ± 116.9 | 956.3 ± 9.9 | 1.02 ± 0.11 | **1.56** ± 0.11 | 1.37 | 1.65 | 1.56 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |

#### clang 22.1.8, float, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 56.7 ± 4.5 | 51.2 ± 3.1 | 51.1 ± 3.0 | 1.11 ± 0.11 | **1.11** ± 0.11 | 1.11 | 1.11 | 1.04 | 6.0e-08 / 5.2e-08 | 5.1e-08 / 7.8e-08 |
| VRR_S_P | 55.0 ± 5.7 | 50.0 ± 4.0 | 50.0 ± 4.1 | 1.10 ± 0.14 | **1.10** ± 0.15 | 1.10 | 1.10 | 1.02 | 6.3e-08 / 5.7e-08 | 5.6e-08 / 7.4e-08 |
| VRR_D_S | 72.1 ± 6.7 | 75.2 ± 2.6 | 69.2 ± 6.6 | 0.96 ± 0.10 | **1.04** ± 0.14 | 1.05 | 1.05 | 0.94 | 1.1e-07 / 8.0e-08 | 7.4e-08 / 8.3e-08 |
| VRR_P_P | 108.2 ± 2.9 | 93.3 ± 3.7 | 97.3 ± 5.9 | 1.16 ± 0.06 | **1.11** ± 0.07 | 1.14 | 1.12 | 0.87 | 8.1e-08 / 1.1e-07 | 6.4e-08 / 9.7e-08 |
| VRR_S_D | 70.1 ± 7.2 | 72.8 ± 6.8 | 67.7 ± 7.3 | 0.96 ± 0.13 | **1.03** ± 0.15 | 1.06 | 1.05 | 0.92 | 9.2e-08 / 7.9e-08 | 9.2e-08 / 7.4e-08 |
| VRR_D_P | 378.9 ± 15.4 | 209.5 ± 6.9 | 197.7 ± 10.9 | 1.81 ± 0.09 | **1.92** ± 0.13 | 1.97 | 1.97 | 1.68 | 6.8e-08 / 1.1e-07 | 7.7e-08 / 1.3e-07 |
| VRR_F_S | 152.7 ± 1.9 | 151.8 ± 1.5 | 135.6 ± 4.8 | 1.01 ± 0.02 | **1.13** ± 0.04 | 1.12 | 1.12 | 1.07 | 1.3e-07 / 7.9e-08 | 1.2e-07 / 1.1e-07 |
| VRR_P_D | 319.1 ± 35.4 | 202.7 ± 6.9 | 204.0 ± 7.6 | 1.57 ± 0.18 | **1.56** ± 0.18 | 1.58 | 1.57 | 1.41 | 8.5e-08 / 1.8e-07 | 8.4e-08 / 1.5e-07 |
| VRR_S_F | 150.2 ± 2.5 | 155.5 ± 6.4 | 133.5 ± 0.7 | 0.97 ± 0.04 | **1.13** ± 0.02 | 1.13 | 1.12 | 1.08 | 1.0e-07 / 1.0e-07 | 1.0e-07 / 1.5e-07 |
| VRR_D_D | 1616.8 ± 111.0 | 800.6 ± 29.6 | 612.1 ± 30.7 | 2.02 ± 0.16 | **2.64** ± 0.22 | 2.35 | 2.68 | 2.62 | 8.2e-08 / 1.9e-07 | 8.3e-08 / 2.3e-07 |
| VRR_F_P | 1205.6 ± 108.8 | 508.5 ± 45.8 | 370.7 ± 11.1 | 2.37 ± 0.30 | **3.25** ± 0.31 | 2.61 | 3.27 | 3.25 | 8.2e-08 / 1.5e-07 | 9.3e-08 / 2.0e-07 |
| VRR_G_S | 360.1 ± 8.5 | 332.6 ± 5.2 | 269.0 ± 14.7 | 1.08 ± 0.03 | **1.34** ± 0.08 | 1.38 | 1.38 | 1.39 | 9.1e-08 / 1.2e-07 | 6.9e-08 / 1.4e-07 |
| VRR_P_F | 1046.5 ± 105.3 | 530.1 ± 59.8 | 491.3 ± 37.8 | 1.97 ± 0.30 | **2.13** ± 0.27 | 2.30 | 2.11 | 2.14 | 7.4e-08 / 1.2e-07 | 7.4e-08 / 1.6e-07 |
| VRR_S_G | 375.2 ± 14.2 | 343.6 ± 17.7 | 267.9 ± 11.9 | 1.09 ± 0.07 | **1.40** ± 0.08 | 1.40 | 1.41 | 1.42 | 7.7e-08 / 1.0e-07 | 7.8e-08 / 9.8e-08 |
| VRR_D_F | 3244.2 ± 103.8 | 2290.8 ± 128.5 | 1745.1 ± 24.8 | 1.42 ± 0.09 | **1.86** ± 0.07 | 1.78 | 1.77 | 1.86 | 1.1e-07 / 1.7e-07 | 8.0e-08 / 4.3e-07 |
| VRR_F_D | 3752.7 ± 271.8 | 1960.9 ± 199.3 | 1333.5 ± 130.3 | 1.91 ± 0.24 | **2.81** ± 0.34 | 2.58 | 3.09 | 2.81 | 1.4e-07 / 1.8e-07 | 1.4e-07 / 2.8e-07 |
| VRR_G_P | 2589.3 ± 175.1 | 1162.6 ± 51.7 | 698.6 ± 43.6 | 2.23 ± 0.18 | **3.71** ± 0.34 | 2.76 | 3.72 | 3.73 | 1.2e-07 / 1.5e-07 | 1.4e-07 / 1.4e-07 |
| VRR_H_S | 711.2 ± 34.0 | 627.9 ± 15.4 | 466.3 ± 4.2 | 1.13 ± 0.06 | **1.53** ± 0.07 | 1.53 | 1.53 | 1.46 | 1.0e-07 / 1.4e-07 | 8.0e-08 / 1.2e-07 |
| VRR_P_G | 1962.8 ± 127.4 | 1184.0 ± 126.6 | 870.2 ± 79.2 | 1.66 ± 0.21 | **2.26** ± 0.25 | 1.74 | 2.13 | 2.26 | 1.2e-07 / 1.4e-07 | 1.1e-07 / 1.8e-07 |
| VRR_S_H | 753.2 ± 66.8 | 647.2 ± 20.8 | 474.8 ± 6.7 | 1.16 ± 0.11 | **1.59** ± 0.14 | 1.61 | 1.60 | 1.52 | 8.6e-08 / 1.0e-07 | 8.6e-08 / 1.1e-07 |
| VRR_D_G | 6659.9 ± 369.5 | 3975.0 ± 149.8 | 3555.4 ± 33.6 | 1.68 ± 0.11 | **1.87** ± 0.11 | 1.75 | 1.91 | 1.87 | 1.7e-07 / 2.3e-07 | 8.7e-08 / 5.3e-07 |
| VRR_F_F | 7842.9 ± 475.9 | 5289.3 ± 151.8 | 3342.9 ± 207.3 | 1.48 ± 0.10 | **2.35** ± 0.20 | 2.25 | 2.37 | 2.36 | 9.9e-08 / 2.7e-07 | 9.4e-08 / 7.0e-07 |
| VRR_G_D | 7278.7 ± 747.7 | 3791.5 ± 178.9 | 2351.8 ± 83.2 | 1.92 ± 0.22 | **3.09** ± 0.34 | 2.95 | 3.06 | 3.09 | 1.1e-07 / 3.1e-07 | 9.5e-08 / 6.7e-07 |
| VRR_H_P | 4916.8 ± 147.1 | 2076.7 ± 155.5 | 1302.5 ± 61.2 | 2.37 ± 0.19 | **3.77** ± 0.21 | 2.68 | 3.81 | 3.78 | 9.3e-08 / 2.1e-07 | 1.3e-07 / 3.0e-07 |
| VRR_I_S | 1382.9 ± 76.9 | 1181.5 ± 29.8 | 775.1 ± 14.6 | 1.17 ± 0.07 | **1.78** ± 0.10 | 1.82 | 1.79 | 1.79 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.8e-07 |
| VRR_P_H | 3566.8 ± 187.0 | 1948.9 ± 90.8 | 1644.1 ± 110.9 | 1.83 ± 0.13 | **2.17** ± 0.19 | 1.93 | 2.17 | 2.16 | 1.2e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| VRR_S_I | 1381.7 ± 57.5 | 1169.6 ± 28.6 | 764.6 ± 16.3 | 1.18 ± 0.06 | **1.81** ± 0.08 | 1.80 | 1.81 | 1.81 | 1.2e-07 / 1.2e-07 | 1.4e-07 / 1.1e-07 |
| VRR_D_H | 11618.3 ± 83.4 | 6759.4 ± 262.1 | 5486.6 ± 367.0 | 1.72 ± 0.07 | **2.12** ± 0.14 | 1.87 | 2.14 | 2.12 | 7.8e-08 / 2.2e-07 | 8.3e-08 / 2.2e-07 |
| VRR_F_G | 16281.3 ± 402.0 | 11409.0 ± 263.4 | 5197.2 ± 152.9 | 1.43 ± 0.05 | **3.13** ± 0.12 | 2.32 | 2.98 | 3.12 | 9.5e-08 / 3.6e-07 | 1.9e-07 / 8.1e-07 |
| VRR_G_F | 17565.5 ± 221.8 | 9215.9 ± 200.3 | 4380.1 ± 227.2 | 1.91 ± 0.05 | **4.01** ± 0.21 | 2.93 | 4.14 | 3.97 | 7.4e-08 / 6.3e-07 | 1.2e-07 / 7.3e-07 |
| VRR_H_D | 15807.4 ± 180.2 | 6203.0 ± 62.0 | 3577.0 ± 93.6 | 2.55 ± 0.04 | **4.42** ± 0.13 | 3.94 | 4.52 | 4.44 | 9.8e-08 / 3.7e-07 | 1.0e-07 / 4.0e-07 |
| VRR_I_P | 10065.1 ± 99.7 | 3804.2 ± 859.0 | 2018.5 ± 160.7 | 2.65 ± 0.60 | **4.99** ± 0.40 | 3.48 | 5.20 | 4.97 | 1.2e-07 / 2.3e-07 | 9.3e-08 / 2.8e-07 |
| VRR_J_S | 2385.3 ± 133.2 | 2112.7 ± 72.7 | 1207.2 ± 9.0 | 1.13 ± 0.07 | **1.98** ± 0.11 | 1.57 | 1.98 | 1.98 | 1.1e-07 / 1.7e-07 | 1.1e-07 / 1.7e-07 |
| VRR_P_I | 5676.4 ± 311.6 | 3396.3 ± 187.1 | 2434.4 ± 151.7 | 1.67 ± 0.13 | **2.33** ± 0.19 | 1.94 | 2.32 | 2.34 | 8.1e-08 / 1.6e-07 | 8.0e-08 / 1.9e-07 |
| VRR_S_J | 2373.9 ± 91.6 | 2043.9 ± 56.0 | 1211.4 ± 6.9 | 1.16 ± 0.05 | **1.96** ± 0.08 | 1.59 | 1.95 | 1.96 | 9.5e-08 / 1.5e-07 | 7.2e-08 / 1.1e-07 |
| VRR_D_I | 19512.9 ± 1471.0 | 9789.0 ± 154.2 | 7234.8 ± 66.2 | 1.99 ± 0.15 | **2.70** ± 0.20 | 2.02 | 2.63 | 2.61 | 1.5e-07 / 2.8e-07 | 1.4e-07 / 2.7e-07 |
| VRR_F_H | 27320.1 ± 417.5 | 17038.8 ± 252.5 | 10423.6 ± 2655.3 | 1.60 ± 0.03 | **2.62** ± 0.67 | 2.22 | 2.87 | 2.93 | 1.4e-07 / 3.7e-07 | 1.4e-07 / 7.7e-07 |
| VRR_G_G | 33007.9 ± 55.2 | 23590.8 ± 3230.1 | 8031.8 ± 285.6 | 1.40 ± 0.19 | **4.11** ± 0.15 | 3.22 | 4.04 | 4.09 | 1.6e-07 / 5.5e-07 | 1.2e-07 / 8.9e-07 |
| VRR_H_F | 33466.9 ± 282.8 | 14209.3 ± 177.1 | 6559.4 ± 264.9 | 2.36 ± 0.04 | **5.10** ± 0.21 | 4.07 | 5.21 | 5.13 | 1.1e-07 / 1.1e-06 | 1.5e-07 / 9.1e-07 |
| VRR_I_D | 27548.6 ± 189.0 | 8950.2 ± 181.5 | 4831.2 ± 161.1 | 3.08 ± 0.07 | **5.70** ± 0.19 | 4.67 | 5.86 | 5.69 | 1.1e-07 / 7.0e-07 | 1.7e-07 / 5.5e-07 |
| VRR_J_P | 16257.1 ± 1262.0 | 5239.0 ± 217.4 | 3008.4 ± 48.2 | 3.10 ± 0.27 | **5.40** ± 0.43 | 3.73 | 5.14 | 5.40 | 8.5e-08 / 3.6e-07 | 1.4e-07 / 2.7e-07 |
| VRR_K_S | 3833.1 ± 428.1 | 3428.8 ± 96.3 | 1805.3 ± 29.1 | 1.12 ± 0.13 | **2.12** ± 0.24 | 1.75 | 2.16 | 2.12 | 1.7e-07 / 1.7e-07 | 9.5e-08 / 1.8e-07 |
| VRR_P_J | 10527.1 ± 79.0 | 5366.1 ± 266.3 | 3890.2 ± 123.3 | 1.96 ± 0.10 | **2.71** ± 0.09 | 2.16 | 2.68 | 2.71 | 1.0e-07 / 2.1e-07 | 1.7e-07 / 2.2e-07 |
| VRR_S_K | 3606.5 ± 47.1 | 3451.8 ± 140.0 | 1767.1 ± 14.0 | 1.04 ± 0.04 | **2.04** ± 0.03 | 1.80 | 2.08 | 2.04 | 1.4e-07 / 1.5e-07 | 1.4e-07 / 1.1e-07 |
| VRR_P_S_SAMECENTER | 45.6 ± 3.7 | 45.4 ± 3.9 | 45.9 ± 3.4 | 1.00 ± 0.12 | **0.99** ± 0.11 | 1.00 | 1.00 | 1.00 | 3.9e-08 / 3.7e-08 | 3.9e-08 / 3.7e-08 |
| VRR_S_P_SAMECENTER | 47.2 ± 0.7 | 47.8 ± 0.5 | 48.3 ± 1.7 | 0.99 ± 0.02 | **0.98** ± 0.04 | 0.99 | 0.99 | 0.97 | 3.9e-08 / 3.7e-08 | 3.9e-08 / 3.7e-08 |
| VRR_D_S_SAMECENTER | 74.8 ± 4.5 | 77.2 ± 4.3 | 71.4 ± 5.3 | 0.97 ± 0.08 | **1.05** ± 0.10 | 1.04 | 1.03 | 1.01 | 5.8e-08 / 1.0e-07 | 5.8e-08 / 1.0e-07 |
| VRR_P_P_SAMECENTER | 91.8 ± 3.5 | 86.5 ± 5.5 | 88.1 ± 3.9 | 1.06 ± 0.08 | **1.04** ± 0.06 | 1.07 | 1.08 | 0.86 | 5.8e-08 / 1.0e-07 | 5.8e-08 / 1.0e-07 |
| VRR_S_D_SAMECENTER | 72.6 ± 6.1 | 73.7 ± 4.5 | 69.3 ± 6.1 | 0.99 ± 0.10 | **1.05** ± 0.13 | 1.05 | 1.05 | 1.02 | 5.8e-08 / 1.0e-07 | 5.8e-08 / 1.0e-07 |
| VRR_D_P_SAMECENTER | 135.7 ± 11.5 | 146.1 ± 16.5 | 137.7 ± 7.6 | 0.93 ± 0.13 | **0.99** ± 0.10 | 0.98 | 0.98 | 0.74 | 5.9e-08 / 9.0e-08 | 5.9e-08 / 9.0e-08 |
| VRR_F_S_SAMECENTER | 131.3 ± 8.0 | 124.9 ± 6.2 | 125.2 ± 6.2 | 1.05 ± 0.08 | **1.05** ± 0.08 | 1.05 | 1.07 | 1.05 | 6.3e-08 / 9.0e-08 | 6.3e-08 / 9.0e-08 |
| VRR_P_D_SAMECENTER | 131.9 ± 11.9 | 135.2 ± 12.1 | 140.3 ± 13.9 | 0.98 ± 0.12 | **0.94** ± 0.13 | 0.99 | 0.99 | 0.69 | 5.9e-08 / 9.0e-08 | 5.9e-08 / 9.0e-08 |
| VRR_S_F_SAMECENTER | 128.1 ± 6.5 | 127.4 ± 12.4 | 123.2 ± 6.1 | 1.01 ± 0.11 | **1.04** ± 0.07 | 1.03 | 1.04 | 1.03 | 6.3e-08 / 9.0e-08 | 6.3e-08 / 9.0e-08 |
| VRR_D_D_SAMECENTER | 281.8 ± 14.6 | 271.3 ± 20.1 | 275.3 ± 19.4 | 1.04 ± 0.09 | **1.02** ± 0.09 | 1.03 | 1.01 | 0.88 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_F_P_SAMECENTER | 216.5 ± 12.6 | 218.8 ± 12.0 | 216.9 ± 11.3 | 0.99 ± 0.08 | **1.00** ± 0.08 | 1.01 | 0.99 | 0.83 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_G_S_SAMECENTER | 132.7 ± 3.7 | 131.5 ± 4.1 | 131.5 ± 3.5 | 1.01 ± 0.04 | **1.01** ± 0.04 | 1.01 | 1.00 | 0.70 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_P_F_SAMECENTER | 233.6 ± 18.9 | 240.0 ± 20.5 | 240.9 ± 23.2 | 0.97 ± 0.11 | **0.97** ± 0.12 | 1.00 | 1.00 | 0.79 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_S_G_SAMECENTER | 136.7 ± 7.5 | 137.9 ± 10.1 | 134.9 ± 6.7 | 0.99 ± 0.09 | **1.01** ± 0.07 | 1.01 | 1.00 | 0.71 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_D_F_SAMECENTER | 557.5 ± 38.1 | 537.9 ± 20.4 | 558.8 ± 37.7 | 1.04 ± 0.08 | **1.00** ± 0.10 | 1.03 | 1.00 | 0.99 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_F_D_SAMECENTER | 514.5 ± 8.6 | 505.4 ± 7.3 | 532.1 ± 31.1 | 1.02 ± 0.02 | **0.97** ± 0.06 | 1.00 | 0.95 | 0.96 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_G_P_SAMECENTER | 389.3 ± 43.1 | 382.8 ± 46.2 | 431.8 ± 50.7 | 1.02 ± 0.17 | **0.90** ± 0.15 | 1.01 | 0.89 | 0.91 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_H_S_SAMECENTER | 229.5 ± 11.6 | 249.9 ± 7.9 | 242.4 ± 13.2 | 0.92 ± 0.05 | **0.95** ± 0.07 | 0.98 | 0.99 | 0.85 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_P_G_SAMECENTER | 367.6 ± 16.8 | 366.4 ± 11.5 | 387.6 ± 22.4 | 1.00 ± 0.06 | **0.95** ± 0.07 | 1.01 | 0.93 | 0.95 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_S_H_SAMECENTER | 218.1 ± 8.3 | 239.5 ± 8.1 | 233.8 ± 11.8 | 0.91 ± 0.05 | **0.93** ± 0.06 | 0.95 | 0.96 | 0.82 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_D_G_SAMECENTER | 1152.5 ± 96.2 | 1163.7 ± 63.9 | 920.0 ± 27.4 | 0.99 ± 0.10 | **1.25** ± 0.11 | 0.99 | 1.24 | 1.26 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_F_F_SAMECENTER | 1338.8 ± 65.3 | 1270.1 ± 39.1 | 1052.2 ± 25.2 | 1.05 ± 0.06 | **1.27** ± 0.07 | 1.06 | 1.27 | 1.27 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_G_D_SAMECENTER | 1088.5 ± 73.0 | 1144.5 ± 42.5 | 916.7 ± 41.9 | 0.95 ± 0.07 | **1.19** ± 0.10 | 0.94 | 1.16 | 1.19 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_H_P_SAMECENTER | 894.9 ± 112.0 | 844.2 ± 66.1 | 630.1 ± 73.5 | 1.06 ± 0.16 | **1.42** ± 0.24 | 1.00 | 1.42 | 1.41 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_I_S_SAMECENTER | 407.5 ± 15.9 | 410.9 ± 29.1 | 424.5 ± 55.0 | 0.99 ± 0.08 | **0.96** ± 0.13 | 0.97 | 0.98 | 0.96 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_P_H_SAMECENTER | 881.5 ± 66.4 | 822.4 ± 22.7 | 668.3 ± 84.2 | 1.07 ± 0.09 | **1.32** ± 0.19 | 0.99 | 1.41 | 1.41 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_S_I_SAMECENTER | 424.7 ± 37.6 | 429.6 ± 16.8 | 452.2 ± 21.1 | 0.99 ± 0.10 | **0.94** ± 0.09 | 0.97 | 0.96 | 0.94 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_D_H_SAMECENTER | 2004.0 ± 55.7 | 1944.1 ± 63.2 | 1882.4 ± 74.4 | 1.03 ± 0.04 | **1.06** ± 0.05 | 1.01 | 1.04 | 1.07 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_F_G_SAMECENTER | 2183.2 ± 41.8 | 2219.3 ± 174.4 | 2117.3 ± 119.3 | 0.98 ± 0.08 | **1.03** ± 0.06 | 1.01 | 1.05 | 1.04 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_G_F_SAMECENTER | 2184.5 ± 88.1 | 2192.5 ± 78.7 | 2104.7 ± 42.6 | 1.00 ± 0.05 | **1.04** ± 0.05 | 1.00 | 1.02 | 1.04 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_H_D_SAMECENTER | 1842.9 ± 61.2 | 1874.1 ± 45.8 | 1859.3 ± 88.5 | 0.98 ± 0.04 | **0.99** ± 0.06 | 1.00 | 0.98 | 0.99 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_I_P_SAMECENTER | 1355.5 ± 107.3 | 1425.1 ± 88.2 | 1379.0 ± 79.7 | 0.95 ± 0.10 | **0.98** ± 0.10 | 0.94 | 0.95 | 0.98 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_J_S_SAMECENTER | 931.0 ± 77.8 | 1015.6 ± 48.2 | 785.4 ± 30.8 | 0.92 ± 0.09 | **1.19** ± 0.11 | 0.92 | 1.16 | 1.16 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| VRR_P_I_SAMECENTER | 1459.1 ± 57.1 | 1404.1 ± 38.1 | 1389.4 ± 44.1 | 1.04 ± 0.05 | **1.05** ± 0.05 | 1.02 | 1.06 | 1.05 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_S_J_SAMECENTER | 965.8 ± 102.6 | 936.0 ± 120.8 | 726.6 ± 84.3 | 1.03 ± 0.17 | **1.33** ± 0.21 | 1.06 | 1.31 | 1.33 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| VRR_D_I_SAMECENTER | 3218.8 ± 130.8 | 3253.1 ± 151.7 | 3000.0 ± 115.2 | 0.99 ± 0.06 | **1.07** ± 0.06 | 0.99 | 1.09 | 1.07 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_F_H_SAMECENTER | 3798.1 ± 354.4 | 3576.0 ± 24.0 | 3529.3 ± 139.6 | 1.06 ± 0.10 | **1.08** ± 0.11 | 1.06 | 1.04 | 1.07 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_G_G_SAMECENTER | 3806.9 ± 90.7 | 3666.3 ± 254.6 | 3447.1 ± 68.8 | 1.04 ± 0.08 | **1.10** ± 0.03 | 1.01 | 1.11 | 1.11 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_H_F_SAMECENTER | 3627.9 ± 131.5 | 3520.1 ± 139.1 | 3294.0 ± 154.5 | 1.03 ± 0.06 | **1.10** ± 0.07 | 1.01 | 1.07 | 1.10 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_I_D_SAMECENTER | 3300.5 ± 16.0 | 3122.0 ± 43.8 | 3124.0 ± 56.6 | 1.06 ± 0.02 | **1.06** ± 0.02 | 1.00 | 1.08 | 1.06 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_J_P_SAMECENTER | 2699.9 ± 127.0 | 2417.6 ± 50.1 | 2147.2 ± 98.4 | 1.12 ± 0.06 | **1.26** ± 0.08 | 1.14 | 1.27 | 1.26 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_K_S_SAMECENTER | 1800.6 ± 105.0 | 1852.6 ± 147.0 | 863.3 ± 22.0 | 0.97 ± 0.10 | **2.09** ± 0.13 | 1.52 | 2.09 | 2.09 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| VRR_P_J_SAMECENTER | 2742.9 ± 62.1 | 2480.6 ± 103.7 | 2196.2 ± 158.0 | 1.11 ± 0.05 | **1.25** ± 0.09 | 1.12 | 1.28 | 1.25 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_S_K_SAMECENTER | 1784.5 ± 91.5 | 1835.4 ± 97.3 | 863.0 ± 25.9 | 0.97 ± 0.07 | **2.07** ± 0.12 | 1.56 | 2.07 | 2.07 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_P_P | 142.0 ± 6.1 | 127.7 ± 5.9 | 116.5 ± 6.8 | 1.11 ± 0.07 | **1.22** ± 0.09 | 1.12 | 1.12 | 1.24 | 6.8e-08 / 1.3e-07 | 7.8e-08 / 2.0e-07 |
| HRR_D_P | 263.2 ± 7.2 | 259.9 ± 8.3 | 206.5 ± 1.6 | 1.01 ± 0.04 | **1.27** ± 0.04 | 1.07 | 1.10 | 1.25 | 1.4e-07 / 1.4e-07 | 7.7e-08 / 2.0e-07 |
| HRR_P_D | 237.4 ± 5.2 | 234.1 ± 3.1 | 209.2 ± 3.4 | 1.01 ± 0.03 | **1.13** ± 0.03 | 1.07 | 1.07 | 1.11 | 1.2e-07 / 3.5e-07 | 1.2e-07 / 4.3e-07 |
| HRR_D_D | 870.6 ± 141.1 | 600.4 ± 35.0 | 473.5 ± 25.5 | 1.45 ± 0.25 | **1.84** ± 0.31 | 1.67 | 1.53 | 1.84 | 7.4e-08 / 2.7e-07 | 9.4e-08 / 2.5e-07 |
| HRR_F_P | 890.9 ± 34.6 | 556.6 ± 25.1 | 397.5 ± 11.2 | 1.60 ± 0.10 | **2.24** ± 0.11 | 1.96 | 1.95 | 2.30 | 1.1e-07 / 2.1e-07 | 1.1e-07 / 2.5e-07 |
| HRR_P_F | 855.3 ± 68.7 | 559.0 ± 46.5 | 399.5 ± 12.1 | 1.53 ± 0.18 | **2.14** ± 0.18 | 1.95 | 1.96 | 2.18 | 7.4e-08 / 2.9e-07 | 8.9e-08 / 2.7e-07 |
| HRR_D_F | 2187.4 ± 130.8 | 1602.2 ± 44.6 | 1120.9 ± 17.3 | 1.37 ± 0.09 | **1.95** ± 0.12 | 1.57 | 1.62 | 1.98 | 1.6e-07 / 6.3e-07 | 1.2e-07 / 6.3e-07 |
| HRR_F_D | 2110.2 ± 191.9 | 1558.0 ± 39.2 | 995.0 ± 19.5 | 1.35 ± 0.13 | **2.12** ± 0.20 | 1.67 | 1.62 | 2.13 | 1.3e-07 / 4.2e-07 | 9.1e-08 / 4.2e-07 |
| HRR_G_P | 1623.8 ± 117.8 | 1094.5 ± 26.3 | 700.1 ± 30.3 | 1.48 ± 0.11 | **2.32** ± 0.20 | 1.79 | 1.78 | 2.31 | 1.4e-07 / 1.7e-07 | 1.2e-07 / 1.7e-07 |
| HRR_P_G | 1624.9 ± 103.2 | 1038.2 ± 18.1 | 698.8 ± 11.4 | 1.57 ± 0.10 | **2.33** ± 0.15 | 1.97 | 1.81 | 2.31 | 1.8e-07 / 2.2e-07 | 1.1e-07 / 2.2e-07 |
| HRR_D_G | 3887.7 ± 236.1 | 2775.7 ± 143.2 | 1829.2 ± 34.2 | 1.40 ± 0.11 | **2.13** ± 0.14 | 1.53 | 1.42 | 2.13 | 1.7e-07 / 6.1e-07 | 1.7e-07 / 5.2e-07 |
| HRR_F_F | 3932.8 ± 355.2 | 3168.8 ± 246.5 | 2387.6 ± 38.0 | 1.24 ± 0.15 | **1.65** ± 0.15 | 1.36 | 1.34 | 1.68 | 9.4e-08 / 7.6e-07 | 1.6e-07 / 7.6e-07 |
| HRR_G_D | 3433.3 ± 251.7 | 2747.1 ± 144.2 | 1672.0 ± 15.0 | 1.25 ± 0.11 | **2.05** ± 0.15 | 1.57 | 1.54 | 2.04 | 1.0e-07 / 5.9e-07 | 7.7e-08 / 5.9e-07 |
| HRR_H_P | 2845.5 ± 107.8 | 2293.0 ± 86.6 | 1201.7 ± 40.9 | 1.24 ± 0.07 | **2.37** ± 0.12 | 1.69 | 1.78 | 2.39 | 1.3e-07 / 2.5e-07 | 1.0e-07 / 3.4e-07 |
| HRR_P_H | 2613.0 ± 170.6 | 2176.7 ± 54.6 | 1238.4 ± 49.0 | 1.20 ± 0.08 | **2.11** ± 0.16 | 1.69 | 1.71 | 2.15 | 1.3e-07 / 2.8e-07 | 1.3e-07 / 1.9e-07 |
| HRR_D_H | 6611.7 ± 590.0 | 5404.1 ± 219.4 | 3072.0 ± 56.3 | 1.22 ± 0.12 | **2.15** ± 0.20 | 1.51 | 1.69 | 2.17 | 1.1e-07 / 4.1e-07 | 1.2e-07 / 5.2e-07 |
| HRR_F_G | 8042.8 ± 681.7 | 6102.4 ± 585.7 | 3844.8 ± 39.6 | 1.32 ± 0.17 | **2.09** ± 0.18 | 1.54 | 1.61 | 1.86 | 1.3e-07 / 9.2e-07 | 1.1e-07 / 1.4e-06 |
| HRR_G_F | 6936.6 ± 398.8 | 5700.5 ± 509.2 | 4088.8 ± 284.9 | 1.22 ± 0.13 | **1.70** ± 0.15 | 1.47 | 1.44 | 1.75 | 2.1e-07 / 9.0e-07 | 2.8e-07 / 9.0e-07 |
| HRR_H_D | 5766.6 ± 330.6 | 4577.8 ± 151.7 | 2930.6 ± 28.3 | 1.26 ± 0.08 | **1.97** ± 0.11 | 1.51 | 1.77 | 1.96 | 1.4e-07 / 5.4e-07 | 1.7e-07 / 5.5e-07 |
| HRR_I_P | 4313.1 ± 411.0 | 3561.5 ± 143.3 | 1970.1 ± 61.2 | 1.21 ± 0.13 | **2.19** ± 0.22 | 1.69 | 1.79 | 2.19 | 1.3e-07 / 2.5e-07 | 1.3e-07 / 2.9e-07 |
| HRR_P_I | 4585.5 ± 603.9 | 3692.0 ± 117.5 | 2106.0 ± 59.5 | 1.24 ± 0.17 | **2.18** ± 0.29 | 1.74 | 1.85 | 2.17 | 1.3e-07 / 2.2e-07 | 8.4e-08 / 1.9e-07 |
| HRR_D_I | 10162.2 ± 971.6 | 7756.1 ± 873.6 | 4640.7 ± 72.3 | 1.31 ± 0.19 | **2.19** ± 0.21 | 1.58 | 1.68 | 2.13 | 1.6e-07 / 4.0e-07 | 2.1e-07 / 5.5e-07 |
| HRR_F_H | 12105.4 ± 966.0 | 10130.0 ± 95.9 | 5394.1 ± 32.1 | 1.20 ± 0.10 | **2.24** ± 0.18 | 1.49 | 1.62 | 2.25 | 1.7e-07 / 1.0e-06 | 2.1e-07 / 1.2e-06 |
| HRR_G_G | 12489.2 ± 741.4 | 9731.9 ± 545.3 | 6021.0 ± 150.3 | 1.28 ± 0.10 | **2.07** ± 0.13 | 1.41 | 1.46 | 1.87 | 1.2e-07 / 1.1e-06 | 1.6e-07 / 1.4e-06 |
| HRR_H_F | 10767.0 ± 788.4 | 8905.5 ± 447.1 | 5348.4 ± 40.0 | 1.21 ± 0.11 | **2.01** ± 0.15 | 1.38 | 1.48 | 2.03 | 1.5e-07 / 1.3e-06 | 1.9e-07 / 1.5e-06 |
| HRR_I_D | 8776.3 ± 396.4 | 7184.9 ± 234.5 | 4231.6 ± 77.9 | 1.22 ± 0.07 | **2.07** ± 0.10 | 1.61 | 1.73 | 2.01 | 1.7e-07 / 5.8e-07 | 1.7e-07 / 6.4e-07 |
| HRR_J_P | 6813.7 ± 151.1 | 5370.9 ± 273.0 | 3228.2 ± 23.2 | 1.27 ± 0.07 | **2.11** ± 0.05 | 1.72 | 1.81 | 2.10 | 1.5e-07 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_P_J | 6448.1 ± 638.8 | 5517.9 ± 255.7 | 3482.8 ± 21.5 | 1.17 ± 0.13 | **1.85** ± 0.18 | 1.59 | 1.77 | 1.86 | 1.5e-07 / 2.0e-07 | 1.8e-07 / 1.8e-07 |
| HRR_P_P_SAMECENTER | 97.3 ± 2.9 | 94.9 ± 3.9 | 85.6 ± 3.7 | 1.03 ± 0.05 | **1.14** ± 0.06 | 1.07 | 1.06 | 1.15 | 5.8e-08 / 1.0e-07 | 5.8e-08 / 1.0e-07 |
| HRR_D_P_SAMECENTER | 189.2 ± 5.1 | 184.5 ± 9.9 | 165.4 ± 6.3 | 1.03 ± 0.06 | **1.14** ± 0.05 | 1.00 | 0.99 | 1.08 | 6.3e-08 / 9.0e-08 | 6.3e-08 / 9.0e-08 |
| HRR_P_D_SAMECENTER | 192.1 ± 7.1 | 184.9 ± 5.5 | 164.4 ± 5.1 | 1.04 ± 0.05 | **1.17** ± 0.06 | 1.00 | 0.98 | 1.18 | 6.3e-08 / 9.0e-08 | 6.3e-08 / 9.0e-08 |
| HRR_D_D_SAMECENTER | 295.0 ± 11.4 | 315.5 ± 18.1 | 237.7 ± 4.0 | 0.94 ± 0.06 | **1.24** ± 0.05 | 1.11 | 1.12 | 1.22 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| HRR_F_P_SAMECENTER | 271.9 ± 23.1 | 271.2 ± 17.3 | 214.3 ± 1.3 | 1.00 ± 0.11 | **1.27** ± 0.11 | 1.00 | 1.00 | 1.25 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| HRR_P_F_SAMECENTER | 276.5 ± 14.1 | 272.8 ± 18.3 | 218.2 ± 4.4 | 1.01 ± 0.09 | **1.27** ± 0.07 | 1.01 | 1.02 | 1.23 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| HRR_D_F_SAMECENTER | 505.5 ± 18.1 | 491.1 ± 26.3 | 392.8 ± 11.8 | 1.03 ± 0.07 | **1.29** ± 0.06 | 1.12 | 1.11 | 1.26 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| HRR_F_D_SAMECENTER | 477.7 ± 14.5 | 475.1 ± 7.6 | 397.2 ± 8.5 | 1.01 ± 0.03 | **1.20** ± 0.04 | 1.06 | 1.07 | 1.19 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| HRR_G_P_SAMECENTER | 408.2 ± 16.0 | 418.9 ± 20.9 | 347.2 ± 21.5 | 0.97 ± 0.06 | **1.18** ± 0.09 | 1.03 | 1.03 | 1.17 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| HRR_P_G_SAMECENTER | 396.9 ± 9.5 | 406.9 ± 7.9 | 337.3 ± 8.9 | 0.98 ± 0.03 | **1.18** ± 0.04 | 1.00 | 1.01 | 1.15 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| HRR_D_G_SAMECENTER | 860.5 ± 51.1 | 883.4 ± 8.4 | 769.6 ± 11.7 | 0.97 ± 0.06 | **1.12** ± 0.07 | 1.00 | 1.08 | 1.12 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_F_F_SAMECENTER | 895.9 ± 19.9 | 914.5 ± 19.8 | 835.1 ± 6.7 | 0.98 ± 0.03 | **1.07** ± 0.03 | 0.95 | 1.05 | 1.07 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_G_D_SAMECENTER | 889.4 ± 33.7 | 908.4 ± 37.7 | 769.7 ± 19.4 | 0.98 ± 0.06 | **1.16** ± 0.05 | 1.06 | 1.11 | 1.14 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_H_P_SAMECENTER | 710.3 ± 21.8 | 734.6 ± 13.9 | 591.4 ± 11.5 | 0.97 ± 0.03 | **1.20** ± 0.04 | 1.04 | 1.11 | 1.19 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_P_H_SAMECENTER | 705.4 ± 33.8 | 692.1 ± 21.7 | 586.2 ± 10.3 | 1.02 ± 0.06 | **1.20** ± 0.06 | 1.01 | 1.11 | 1.20 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_D_H_SAMECENTER | 1490.4 ± 161.4 | 1514.2 ± 159.9 | 1271.1 ± 6.0 | 0.98 ± 0.15 | **1.17** ± 0.13 | 0.94 | 1.14 | 1.18 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_F_G_SAMECENTER | 1695.1 ± 143.2 | 1709.1 ± 127.4 | 1419.4 ± 18.2 | 0.99 ± 0.11 | **1.19** ± 0.10 | 1.01 | 1.16 | 1.19 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_G_F_SAMECENTER | 1723.8 ± 33.3 | 1759.5 ± 65.0 | 1407.1 ± 19.7 | 0.98 ± 0.04 | **1.23** ± 0.03 | 0.97 | 1.13 | 1.22 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_H_D_SAMECENTER | 1501.8 ± 154.0 | 1523.7 ± 121.4 | 1281.5 ± 41.4 | 0.99 ± 0.13 | **1.17** ± 0.13 | 0.97 | 1.10 | 1.19 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_I_P_SAMECENTER | 1309.9 ± 52.3 | 1351.5 ± 93.9 | 973.9 ± 13.2 | 0.97 ± 0.08 | **1.35** ± 0.06 | 1.02 | 1.20 | 1.35 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_P_I_SAMECENTER | 1427.8 ± 92.5 | 1315.3 ± 99.6 | 953.3 ± 10.2 | 1.09 ± 0.11 | **1.50** ± 0.10 | 1.08 | 1.31 | 1.47 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_D_I_SAMECENTER | 2781.0 ± 304.6 | 2828.2 ± 258.5 | 1758.4 ± 62.1 | 0.98 ± 0.14 | **1.58** ± 0.18 | 1.39 | 1.67 | 1.59 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_F_H_SAMECENTER | 3050.5 ± 226.7 | 3132.3 ± 157.0 | 1980.6 ± 32.9 | 0.97 ± 0.09 | **1.54** ± 0.12 | 1.25 | 1.61 | 1.54 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_G_G_SAMECENTER | 3144.0 ± 356.2 | 3040.0 ± 198.4 | 2033.5 ± 40.5 | 1.03 ± 0.14 | **1.55** ± 0.18 | 1.33 | 1.62 | 1.54 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_H_F_SAMECENTER | 3126.3 ± 49.2 | 3082.3 ± 72.3 | 1986.6 ± 29.1 | 1.01 ± 0.03 | **1.57** ± 0.03 | 1.29 | 1.65 | 1.59 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_I_D_SAMECENTER | 2899.7 ± 182.1 | 2840.9 ± 209.9 | 1750.9 ± 44.2 | 1.02 ± 0.10 | **1.66** ± 0.11 | 1.43 | 1.72 | 1.67 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_J_P_SAMECENTER | 2456.7 ± 74.6 | 2362.8 ± 235.1 | 1404.8 ± 15.6 | 1.04 ± 0.11 | **1.75** ± 0.06 | 1.40 | 1.78 | 1.75 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_P_J_SAMECENTER | 2466.3 ± 171.5 | 2338.8 ± 245.4 | 1404.0 ± 1.0 | 1.05 ± 0.13 | **1.76** ± 0.12 | 1.41 | 1.80 | 1.76 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |

#### clang 22.1.8, float, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 373.9 ± 78.2 | 320.5 ± 39.9 | 303.5 ± 18.6 | 1.17 ± 0.28 | **1.23** ± 0.27 | 1.13 | 1.12 | 0.99 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 1.1e-07 |
| VRR_S_P | 381.9 ± 68.4 | 335.6 ± 51.0 | 312.1 ± 29.3 | 1.14 ± 0.27 | **1.22** ± 0.25 | 1.15 | 1.12 | 1.01 | 1.4e-07 / 1.3e-07 | 1.1e-07 / 7.9e-08 |
| VRR_D_S | 643.8 ± 102.0 | 613.2 ± 82.2 | 575.3 ± 32.8 | 1.05 ± 0.22 | **1.12** ± 0.19 | 1.06 | 1.04 | 0.96 | 1.4e-07 / 1.7e-07 | 1.4e-07 / 1.3e-07 |
| VRR_P_P | 837.7 ± 78.4 | 789.1 ± 79.3 | 791.7 ± 113.7 | 1.06 ± 0.15 | **1.06** ± 0.18 | 0.94 | 0.96 | 1.04 | 1.6e-07 / 1.7e-07 | 1.2e-07 / 1.5e-07 |
| VRR_S_D | 634.5 ± 90.8 | 601.4 ± 101.2 | 568.2 ± 36.7 | 1.06 ± 0.23 | **1.12** ± 0.18 | 1.05 | 1.10 | 0.95 | 1.2e-07 / 1.7e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_P | 2086.3 ± 88.6 | 1325.0 ± 93.5 | 1311.1 ± 55.2 | 1.57 ± 0.13 | **1.59** ± 0.10 | 1.45 | 1.52 | 1.56 | 1.3e-07 / 1.9e-07 | 1.3e-07 / 1.4e-07 |
| VRR_F_S | 1135.0 ± 109.7 | 1077.9 ± 102.0 | 976.0 ± 138.9 | 1.05 ± 0.14 | **1.16** ± 0.20 | 1.17 | 1.13 | 1.11 | 1.5e-07 / 1.3e-07 | 1.2e-07 / 8.6e-08 |
| VRR_P_D | 1903.7 ± 106.3 | 1316.2 ± 55.8 | 1303.7 ± 97.1 | 1.45 ± 0.10 | **1.46** ± 0.14 | 1.39 | 1.43 | 1.42 | 1.4e-07 / 1.4e-07 | 1.2e-07 / 1.1e-07 |
| VRR_S_F | 1056.5 ± 68.2 | 1037.4 ± 105.9 | 943.7 ± 76.5 | 1.02 ± 0.12 | **1.12** ± 0.12 | 1.01 | 1.08 | 1.16 | 1.4e-07 / 1.2e-07 | 1.4e-07 / 1.3e-07 |
| VRR_D_D | 8535.4 ± 903.4 | 4919.2 ± 324.0 | 3351.4 ± 196.6 | 1.74 ± 0.22 | **2.55** ± 0.31 | 2.10 | 2.41 | 2.55 | 2.2e-07 / 1.9e-07 | 2.3e-07 / 2.0e-07 |
| VRR_F_P | 6262.1 ± 896.5 | 3019.5 ± 360.6 | 2063.2 ± 74.9 | 2.07 ± 0.39 | **3.04** ± 0.45 | 2.02 | 3.09 | 3.07 | 1.6e-07 / 2.1e-07 | 1.4e-07 / 2.0e-07 |
| VRR_G_S | 2028.7 ± 115.1 | 1868.4 ± 100.1 | 1477.4 ± 46.4 | 1.09 ± 0.08 | **1.37** ± 0.09 | 1.40 | 1.29 | 1.40 | 1.7e-07 / 1.7e-07 | 1.6e-07 / 1.6e-07 |
| VRR_P_F | 5480.1 ± 870.6 | 3024.5 ± 338.2 | 2724.3 ± 240.9 | 1.81 ± 0.35 | **2.01** ± 0.37 | 2.07 | 1.98 | 2.00 | 2.2e-07 / 1.7e-07 | 2.2e-07 / 1.6e-07 |
| VRR_S_G | 2138.0 ± 162.5 | 2037.8 ± 148.5 | 1546.0 ± 91.4 | 1.05 ± 0.11 | **1.38** ± 0.13 | 1.36 | 1.39 | 1.43 | 2.7e-07 / 1.1e-07 | 1.5e-07 / 1.1e-07 |
| VRR_D_F | 17788.4 ± 577.4 | 13465.3 ± 952.9 | 7296.9 ± 191.5 | 1.32 ± 0.10 | **2.44** ± 0.10 | 1.59 | 1.62 | 2.41 | 1.7e-07 / 2.7e-07 | 1.8e-07 / 2.0e-07 |
| VRR_F_D | 21064.5 ± 1494.5 | 11814.2 ± 850.1 | 5586.3 ± 91.2 | 1.78 ± 0.18 | **3.77** ± 0.27 | 2.43 | 2.65 | 3.59 | 2.4e-07 / 2.7e-07 | 2.5e-07 / 2.1e-07 |
| VRR_G_P | 14163.4 ± 1233.5 | 7276.2 ± 273.7 | 4158.5 ± 92.2 | 1.95 ± 0.18 | **3.41** ± 0.31 | 2.36 | 3.36 | 3.37 | 1.9e-07 / 2.2e-07 | 1.8e-07 / 1.8e-07 |
| VRR_H_S | 4066.3 ± 499.3 | 3476.1 ± 183.0 | 2585.7 ± 177.0 | 1.17 ± 0.16 | **1.57** ± 0.22 | 1.66 | 1.65 | 1.54 | 2.0e-07 / 1.3e-07 | 1.7e-07 / 1.1e-07 |
| VRR_P_G | 10485.6 ± 980.6 | 7107.0 ± 639.9 | 4515.9 ± 136.4 | 1.48 ± 0.19 | **2.32** ± 0.23 | 1.49 | 2.10 | 2.31 | 2.4e-07 / 1.7e-07 | 2.4e-07 / 1.7e-07 |
| VRR_S_H | 4518.0 ± 746.9 | 3691.2 ± 193.3 | 2578.5 ± 84.9 | 1.22 ± 0.21 | **1.75** ± 0.30 | 1.87 | 1.81 | 1.70 | 1.9e-07 / 1.8e-07 | 2.2e-07 / 1.0e-07 |
| VRR_D_G | 38021.0 ± 2159.9 | 24170.8 ± 578.8 | 17194.6 ± 252.1 | 1.57 ± 0.10 | **2.21** ± 0.13 | 1.56 | 1.59 | 2.20 | 1.4e-07 / 2.0e-07 | 1.2e-07 / 2.2e-07 |
| VRR_F_F | 42911.6 ± 2613.3 | 31401.8 ± 914.0 | 14952.4 ± 748.8 | 1.37 ± 0.09 | **2.87** ± 0.23 | 2.04 | 1.77 | 2.88 | 1.8e-07 / 2.9e-07 | 1.1e-07 / 2.4e-07 |
| VRR_G_D | 38956.4 ± 3831.7 | 22676.4 ± 1276.5 | 12489.4 ± 407.8 | 1.72 ± 0.19 | **3.12** ± 0.32 | 2.21 | 2.32 | 3.06 | 1.2e-07 / 3.2e-07 | 1.1e-07 / 2.6e-07 |
| VRR_H_P | 26843.3 ± 1159.3 | 12420.1 ± 1299.7 | 6593.4 ± 142.9 | 2.16 ± 0.24 | **4.07** ± 0.20 | 2.38 | 3.08 | 3.97 | 1.7e-07 / 2.3e-07 | 1.1e-07 / 2.8e-07 |
| VRR_I_S | 7555.2 ± 608.1 | 7003.2 ± 577.2 | 4169.7 ± 78.3 | 1.08 ± 0.12 | **1.81** ± 0.15 | 1.80 | 1.79 | 1.82 | 1.5e-07 / 1.6e-07 | 1.3e-07 / 1.6e-07 |
| VRR_P_H | 20936.3 ± 2165.0 | 11965.6 ± 1439.4 | 8004.9 ± 254.7 | 1.75 ± 0.28 | **2.62** ± 0.28 | 1.81 | 2.04 | 2.58 | 1.1e-07 / 1.7e-07 | 1.2e-07 / 2.1e-07 |
| VRR_S_I | 7284.8 ± 233.9 | 6688.8 ± 533.4 | 4025.2 ± 146.2 | 1.09 ± 0.09 | **1.81** ± 0.09 | 1.72 | 1.81 | 1.82 | 1.6e-07 / 2.9e-07 | 1.6e-07 / 3.1e-07 |
| VRR_D_H | 62846.9 ± 919.2 | 38064.8 ± 1178.8 | 27444.6 ± 831.3 | 1.65 ± 0.06 | **2.29** ± 0.08 | 1.74 | 1.85 | 2.29 | 1.9e-07 / 2.6e-07 | 1.9e-07 / 2.8e-07 |
| VRR_F_G | 87583.3 ± 574.6 | 64668.1 ± 514.4 | 23869.6 ± 1008.5 | 1.35 ± 0.01 | **3.67** ± 0.16 | 2.20 | 2.65 | 3.58 | 1.5e-07 / 2.7e-07 | 1.6e-07 / 2.6e-07 |
| VRR_G_F | 93812.7 ± 1280.3 | 54111.7 ± 2676.0 | 19250.3 ± 1208.6 | 1.73 ± 0.09 | **4.87** ± 0.31 | 2.74 | 3.33 | 4.99 | 2.0e-07 / 3.2e-07 | 1.5e-07 / 2.9e-07 |
| VRR_H_D | 83697.8 ± 1703.1 | 36163.7 ± 620.8 | 17540.2 ± 453.3 | 2.31 ± 0.06 | **4.77** ± 0.16 | 3.77 | 3.43 | 4.76 | 1.5e-07 / 3.0e-07 | 1.7e-07 / 3.7e-07 |
| VRR_I_P | 54538.8 ± 982.9 | 20904.2 ± 1378.5 | 13148.1 ± 559.8 | 2.61 ± 0.18 | **4.15** ± 0.19 | 2.70 | 3.57 | 4.08 | 8.0e-08 / 3.9e-07 | 1.3e-07 / 2.2e-07 |
| VRR_J_S | 12818.2 ± 1060.3 | 12987.0 ± 297.6 | 7034.8 ± 157.4 | 0.99 ± 0.08 | **1.82** ± 0.16 | 1.46 | 1.80 | 1.79 | 1.1e-07 / 1.5e-07 | 1.1e-07 / 1.7e-07 |
| VRR_P_I | 32946.5 ± 1816.4 | 21430.6 ± 1685.4 | 14743.3 ± 544.5 | 1.54 ± 0.15 | **2.23** ± 0.15 | 1.61 | 1.89 | 2.22 | 1.5e-07 / 2.1e-07 | 1.8e-07 / 2.9e-07 |
| VRR_S_J | 13274.9 ± 564.5 | 12042.4 ± 443.4 | 6837.4 ± 63.9 | 1.10 ± 0.06 | **1.94** ± 0.08 | 1.50 | 1.91 | 1.91 | 2.0e-07 / 1.7e-07 | 2.0e-07 / 1.7e-07 |
| VRR_D_I | 107608.2 ± 13316.9 | 54312.7 ± 1607.5 | 35994.1 ± 1377.2 | 1.98 ± 0.25 | **2.99** ± 0.39 | 2.02 | 2.46 | 2.90 | 9.4e-08 / 2.4e-07 | 1.3e-07 / 2.5e-07 |
| VRR_F_H | 143576.1 ± 2881.3 | 92318.3 ± 1064.7 | 44342.6 ± 2386.1 | 1.56 ± 0.04 | **3.24** ± 0.19 | 2.08 | 2.62 | 3.18 | 1.5e-07 / 2.8e-07 | 8.1e-08 / 3.1e-07 |
| VRR_G_G | 172900.2 ± 1046.5 | 123008.3 ± 20562.8 | 38340.8 ± 2910.3 | 1.41 ± 0.24 | **4.51** ± 0.34 | 3.26 | 3.45 | 4.83 | 1.3e-07 / 2.6e-07 | 1.3e-07 / 3.5e-07 |
| VRR_H_F | 175263.1 ± 1963.1 | 80993.3 ± 385.3 | 30327.4 ± 1089.7 | 2.16 ± 0.03 | **5.78** ± 0.22 | 3.99 | 4.44 | 5.60 | 8.1e-08 / 5.1e-07 | 8.4e-08 / 4.0e-07 |
| VRR_I_D | 144823.5 ± 2082.9 | 52592.0 ± 2007.0 | 22862.8 ± 865.9 | 2.75 ± 0.11 | **6.33** ± 0.26 | 4.56 | 4.69 | 6.49 | 1.1e-07 / 4.0e-07 | 1.5e-07 / 5.1e-07 |
| VRR_J_P | 88932.8 ± 10805.5 | 31887.5 ± 750.6 | 17780.6 ± 328.3 | 2.79 ± 0.35 | **5.00** ± 0.61 | 3.25 | 3.85 | 5.00 | 1.1e-07 / 3.0e-07 | 1.3e-07 / 3.2e-07 |
| VRR_K_S | 20818.6 ± 1220.4 | 20999.6 ± 1418.7 | 10418.7 ± 220.2 | 0.99 ± 0.09 | **2.00** ± 0.12 | 1.59 | 1.95 | 2.00 | 2.4e-07 / 2.7e-07 | 2.4e-07 / 2.1e-07 |
| VRR_P_J | 57189.3 ± 253.2 | 32374.2 ± 874.6 | 21268.7 ± 451.9 | 1.77 ± 0.05 | **2.69** ± 0.06 | 1.88 | 2.11 | 2.50 | 8.5e-08 / 1.2e-07 | 8.6e-08 / 1.5e-07 |
| VRR_S_K | 20923.7 ± 796.9 | 20029.7 ± 400.3 | 10042.0 ± 269.2 | 1.04 ± 0.04 | **2.08** ± 0.10 | 1.69 | 1.92 | 2.07 | 1.1e-07 / 2.0e-07 | 1.1e-07 / 1.3e-07 |
| VRR_P_S_SAMECENTER | 339.4 ± 41.1 | 357.6 ± 52.6 | 302.5 ± 15.3 | 0.95 ± 0.18 | **1.12** ± 0.15 | 1.05 | 1.03 | 1.02 | 1.1e-07 / 8.6e-08 | 1.1e-07 / 8.6e-08 |
| VRR_S_P_SAMECENTER | 358.9 ± 64.8 | 354.3 ± 57.5 | 310.4 ± 9.8 | 1.01 ± 0.25 | **1.16** ± 0.21 | 1.10 | 1.08 | 1.10 | 1.1e-07 / 8.6e-08 | 1.1e-07 / 8.6e-08 |
| VRR_D_S_SAMECENTER | 615.8 ± 38.4 | 632.9 ± 40.1 | 592.1 ± 23.8 | 0.97 ± 0.09 | **1.04** ± 0.08 | 0.97 | 1.01 | 0.96 | 1.0e-07 / 1.8e-07 | 1.0e-07 / 1.8e-07 |
| VRR_P_P_SAMECENTER | 832.5 ± 80.4 | 862.1 ± 174.6 | 749.3 ± 58.3 | 0.97 ± 0.22 | **1.11** ± 0.14 | 1.02 | 1.01 | 0.96 | 1.0e-07 / 1.8e-07 | 1.0e-07 / 1.8e-07 |
| VRR_S_D_SAMECENTER | 668.5 ± 79.1 | 652.4 ± 75.1 | 606.7 ± 38.2 | 1.02 ± 0.17 | **1.10** ± 0.15 | 1.04 | 1.03 | 1.04 | 1.0e-07 / 1.8e-07 | 1.0e-07 / 1.8e-07 |
| VRR_D_P_SAMECENTER | 1351.9 ± 200.2 | 1188.5 ± 166.0 | 1321.0 ± 45.0 | 1.14 ± 0.23 | **1.02** ± 0.16 | 1.01 | 1.05 | 0.93 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_F_S_SAMECENTER | 1190.6 ± 136.7 | 1171.5 ± 191.9 | 1111.2 ± 101.8 | 1.02 ± 0.20 | **1.07** ± 0.16 | 1.03 | 1.05 | 1.03 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_P_D_SAMECENTER | 1323.0 ± 111.4 | 1163.5 ± 127.2 | 1403.4 ± 76.8 | 1.14 ± 0.16 | **0.94** ± 0.09 | 1.05 | 1.06 | 0.89 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_S_F_SAMECENTER | 1208.0 ± 153.7 | 1199.6 ± 174.9 | 1135.0 ± 115.7 | 1.01 ± 0.19 | **1.06** ± 0.17 | 1.04 | 1.02 | 1.01 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_D_D_SAMECENTER | 1778.0 ± 138.3 | 1916.9 ± 239.5 | 2245.8 ± 84.8 | 0.93 ± 0.14 | **0.79** ± 0.07 | 0.89 | 0.86 | 0.82 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_F_P_SAMECENTER | 1476.0 ± 93.9 | 1535.8 ± 62.6 | 1553.0 ± 99.7 | 0.96 ± 0.07 | **0.95** ± 0.09 | 0.90 | 0.89 | 0.84 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_G_S_SAMECENTER | 1526.6 ± 113.6 | 1315.9 ± 111.0 | 1506.8 ± 116.1 | 1.16 ± 0.13 | **1.01** ± 0.11 | 1.02 | 1.01 | 0.99 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_P_F_SAMECENTER | 1575.5 ± 160.5 | 1729.3 ± 217.6 | 1668.3 ± 272.1 | 0.91 ± 0.15 | **0.94** ± 0.18 | 0.88 | 0.89 | 0.82 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_S_G_SAMECENTER | 1497.8 ± 126.2 | 1157.3 ± 51.8 | 1444.5 ± 92.3 | 1.29 ± 0.12 | **1.04** ± 0.11 | 1.01 | 1.01 | 0.98 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_D_F_SAMECENTER | 4398.7 ± 394.6 | 4255.2 ± 226.7 | 3191.7 ± 133.0 | 1.03 ± 0.11 | **1.38** ± 0.14 | 1.09 | 1.02 | 1.38 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_F_D_SAMECENTER | 3688.7 ± 154.7 | 3892.8 ± 267.2 | 3260.3 ± 149.5 | 0.95 ± 0.08 | **1.13** ± 0.07 | 1.01 | 0.90 | 1.12 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_G_P_SAMECENTER | 2922.0 ± 353.2 | 2839.8 ± 297.9 | 2561.1 ± 390.6 | 1.03 ± 0.16 | **1.14** ± 0.22 | 1.00 | 1.02 | 1.19 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_H_S_SAMECENTER | 1960.5 ± 217.4 | 2055.4 ± 164.5 | 2129.5 ± 266.7 | 0.95 ± 0.13 | **0.92** ± 0.15 | 0.91 | 0.90 | 1.08 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_P_G_SAMECENTER | 2679.7 ± 94.7 | 2687.9 ± 383.5 | 2309.0 ± 163.1 | 1.00 ± 0.15 | **1.16** ± 0.09 | 1.08 | 1.01 | 1.11 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_S_H_SAMECENTER | 1893.1 ± 292.2 | 2118.2 ± 191.2 | 2083.9 ± 258.0 | 0.89 ± 0.16 | **0.91** ± 0.18 | 0.89 | 0.89 | 1.03 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_D_G_SAMECENTER | 10028.5 ± 139.4 | 9872.3 ± 384.9 | 7086.5 ± 231.1 | 1.02 ± 0.04 | **1.42** ± 0.05 | 1.00 | 1.21 | 1.42 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_F_F_SAMECENTER | 11751.2 ± 354.2 | 11080.4 ± 381.4 | 7336.8 ± 330.3 | 1.06 ± 0.05 | **1.60** ± 0.09 | 1.03 | 1.12 | 1.58 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_G_D_SAMECENTER | 9118.1 ± 522.8 | 9521.8 ± 462.7 | 7321.0 ± 682.0 | 0.96 ± 0.07 | **1.25** ± 0.14 | 0.93 | 1.07 | 1.23 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_H_P_SAMECENTER | 6691.6 ± 430.0 | 6914.7 ± 236.0 | 3585.6 ± 104.3 | 0.97 ± 0.07 | **1.87** ± 0.13 | 0.99 | 1.26 | 1.85 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_I_S_SAMECENTER | 2586.7 ± 119.3 | 2638.8 ± 292.8 | 2235.1 ± 234.4 | 0.98 ± 0.12 | **1.16** ± 0.13 | 0.91 | 1.11 | 1.16 | 1.0e-07 / 4.0e-07 | 1.4e-07 / 4.0e-07 |
| VRR_P_H_SAMECENTER | 7024.0 ± 644.6 | 6098.3 ± 339.9 | 3751.2 ± 185.5 | 1.15 ± 0.12 | **1.87** ± 0.20 | 1.03 | 1.48 | 1.86 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_S_I_SAMECENTER | 2630.6 ± 210.6 | 2825.7 ± 268.2 | 2447.3 ± 247.7 | 0.93 ± 0.12 | **1.07** ± 0.14 | 0.85 | 1.07 | 1.11 | 1.0e-07 / 4.0e-07 | 1.4e-07 / 4.0e-07 |
| VRR_D_H_SAMECENTER | 15986.9 ± 338.5 | 15861.4 ± 415.0 | 10040.1 ± 531.7 | 1.01 ± 0.03 | **1.59** ± 0.09 | 0.97 | 0.98 | 1.55 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_F_G_SAMECENTER | 16898.1 ± 816.0 | 16784.4 ± 238.9 | 8242.4 ± 453.8 | 1.01 ± 0.05 | **2.05** ± 0.15 | 0.98 | 1.01 | 2.11 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_G_F_SAMECENTER | 17128.1 ± 420.9 | 16778.3 ± 1098.4 | 8829.8 ± 442.2 | 1.02 ± 0.07 | **1.94** ± 0.11 | 0.98 | 0.98 | 2.08 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_H_D_SAMECENTER | 15680.5 ± 427.2 | 15380.4 ± 364.7 | 10299.2 ± 598.9 | 1.02 ± 0.04 | **1.52** ± 0.10 | 1.02 | 0.97 | 1.39 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_I_P_SAMECENTER | 11528.6 ± 502.8 | 10647.9 ± 812.4 | 8843.5 ± 649.8 | 1.08 ± 0.10 | **1.30** ± 0.11 | 0.98 | 0.97 | 1.29 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_J_S_SAMECENTER | 5821.2 ± 295.0 | 5930.6 ± 265.5 | 4243.1 ± 158.7 | 0.98 ± 0.07 | **1.37** ± 0.09 | 0.96 | 1.26 | 1.32 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_P_I_SAMECENTER | 11473.6 ± 235.3 | 12321.0 ± 401.7 | 8539.5 ± 583.4 | 0.93 ± 0.04 | **1.34** ± 0.10 | 0.91 | 0.99 | 1.33 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_S_J_SAMECENTER | 5823.2 ± 417.1 | 5696.2 ± 149.1 | 4331.8 ± 247.5 | 1.02 ± 0.08 | **1.34** ± 0.12 | 1.05 | 1.38 | 1.34 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_D_I_SAMECENTER | 23260.2 ± 1059.6 | 23355.6 ± 669.8 | 12892.9 ± 934.2 | 1.00 ± 0.05 | **1.80** ± 0.15 | 1.01 | 1.06 | 1.82 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_F_H_SAMECENTER | 25391.2 ± 1195.9 | 25412.7 ± 470.6 | 13345.7 ± 480.1 | 1.00 ± 0.05 | **1.90** ± 0.11 | 1.01 | 1.03 | 1.85 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_G_G_SAMECENTER | 26126.3 ± 537.7 | 25423.4 ± 922.7 | 14218.0 ± 787.1 | 1.03 ± 0.04 | **1.84** ± 0.11 | 1.01 | 1.09 | 1.73 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_H_F_SAMECENTER | 25697.3 ± 837.7 | 25383.8 ± 661.9 | 14530.6 ± 905.5 | 1.01 ± 0.04 | **1.77** ± 0.12 | 1.00 | 1.08 | 1.87 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_I_D_SAMECENTER | 23881.2 ± 441.1 | 22703.5 ± 491.5 | 11429.9 ± 300.1 | 1.05 ± 0.03 | **2.09** ± 0.07 | 1.02 | 1.09 | 1.98 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_J_P_SAMECENTER | 19826.4 ± 534.7 | 18420.4 ± 515.3 | 12380.0 ± 581.3 | 1.08 ± 0.04 | **1.60** ± 0.09 | 1.07 | 1.16 | 1.57 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_K_S_SAMECENTER | 11784.9 ± 923.3 | 11039.2 ± 952.1 | 6362.5 ± 303.4 | 1.07 ± 0.12 | **1.85** ± 0.17 | 1.49 | 2.00 | 1.94 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| VRR_P_J_SAMECENTER | 20476.5 ± 358.1 | 19345.8 ± 827.2 | 12578.1 ± 574.2 | 1.06 ± 0.05 | **1.63** ± 0.08 | 1.05 | 1.18 | 1.64 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_S_K_SAMECENTER | 11667.5 ± 523.1 | 11141.2 ± 621.5 | 6246.9 ± 425.1 | 1.05 ± 0.07 | **1.87** ± 0.15 | 1.48 | 1.94 | 1.95 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_P_P | 818.3 ± 76.1 | 912.3 ± 164.0 | 812.4 ± 37.2 | 0.90 ± 0.18 | **1.01** ± 0.10 | 0.95 | 0.94 | 0.94 | 1.7e-07 / 2.4e-07 | 1.7e-07 / 2.0e-07 |
| HRR_D_P | 1299.2 ± 133.0 | 1402.6 ± 222.3 | 1430.9 ± 163.8 | 0.93 ± 0.17 | **0.91** ± 0.14 | 1.04 | 1.01 | 0.88 | 1.6e-07 / 2.1e-07 | 8.1e-08 / 2.1e-07 |
| HRR_P_D | 1232.5 ± 134.2 | 1280.1 ± 141.3 | 1474.7 ± 133.8 | 0.96 ± 0.15 | **0.84** ± 0.12 | 0.98 | 0.94 | 0.85 | 1.7e-07 / 5.8e-07 | 1.4e-07 / 8.8e-07 |
| HRR_D_D | 3918.8 ± 586.8 | 2791.6 ± 121.9 | 2421.7 ± 98.9 | 1.40 ± 0.22 | **1.62** ± 0.25 | 1.56 | 1.57 | 1.58 | 2.0e-07 / 3.9e-07 | 1.7e-07 / 4.6e-07 |
| HRR_F_P | 3962.4 ± 237.7 | 2924.2 ± 349.4 | 2220.7 ± 150.6 | 1.36 ± 0.18 | **1.78** ± 0.16 | 1.89 | 1.86 | 1.81 | 1.5e-07 / 4.2e-07 | 1.0e-07 / 4.6e-07 |
| HRR_P_F | 3947.6 ± 456.6 | 2487.5 ± 100.2 | 2331.2 ± 285.3 | 1.59 ± 0.19 | **1.69** ± 0.29 | 1.84 | 1.98 | 1.84 | 3.3e-07 / 4.7e-07 | 1.7e-07 / 4.8e-07 |
| HRR_D_F | 10048.5 ± 803.5 | 7256.7 ± 447.5 | 4644.6 ± 99.1 | 1.38 ± 0.14 | **2.16** ± 0.18 | 1.67 | 1.91 | 2.14 | 2.5e-07 / 1.3e-06 | 4.7e-07 / 1.7e-06 |
| HRR_F_D | 10016.7 ± 670.4 | 7415.1 ± 348.1 | 4413.5 ± 111.1 | 1.35 ± 0.11 | **2.27** ± 0.16 | 1.67 | 1.79 | 2.25 | 2.3e-07 / 7.4e-07 | 3.1e-07 / 7.4e-07 |
| HRR_G_P | 8496.1 ± 923.4 | 5996.0 ± 259.0 | 3471.8 ± 114.8 | 1.42 ± 0.17 | **2.45** ± 0.28 | 1.85 | 2.00 | 2.35 | 1.9e-07 / 3.5e-07 | 2.5e-07 / 4.0e-07 |
| HRR_P_G | 8387.9 ± 816.5 | 5689.4 ± 311.8 | 3596.0 ± 110.6 | 1.47 ± 0.16 | **2.33** ± 0.24 | 2.00 | 2.03 | 2.26 | 3.4e-07 / 6.3e-07 | 3.4e-07 / 6.3e-07 |
| HRR_D_G | 18673.3 ± 1726.7 | 13222.7 ± 759.5 | 7507.1 ± 165.3 | 1.41 ± 0.15 | **2.49** ± 0.24 | 1.72 | 1.59 | 2.41 | 3.0e-07 / 2.5e-06 | 2.2e-07 / 1.4e-06 |
| HRR_F_F | 18979.8 ± 1303.8 | 15385.8 ± 768.3 | 11357.8 ± 397.6 | 1.23 ± 0.10 | **1.67** ± 0.13 | 1.40 | 1.43 | 1.66 | 1.6e-07 / 5.9e-07 | 1.0e-07 / 5.9e-07 |
| HRR_G_D | 18699.5 ± 778.1 | 13348.2 ± 800.0 | 7714.4 ± 124.5 | 1.40 ± 0.10 | **2.42** ± 0.11 | 1.76 | 1.80 | 2.38 | 2.2e-07 / 4.8e-07 | 1.5e-07 / 4.8e-07 |
| HRR_H_P | 14198.2 ± 554.0 | 12043.8 ± 825.9 | 5963.8 ± 112.5 | 1.18 ± 0.09 | **2.38** ± 0.10 | 1.63 | 1.85 | 2.33 | 1.4e-07 / 6.3e-07 | 1.4e-07 / 4.6e-07 |
| HRR_P_H | 13476.1 ± 995.5 | 11099.1 ± 167.3 | 5776.7 ± 86.0 | 1.21 ± 0.09 | **2.33** ± 0.18 | 1.66 | 1.83 | 2.29 | 2.4e-07 / 8.6e-07 | 1.7e-07 / 7.6e-07 |
| HRR_D_H | 32185.0 ± 2991.6 | 25392.9 ± 1610.5 | 13848.4 ± 669.7 | 1.27 ± 0.14 | **2.32** ± 0.24 | 1.52 | 1.62 | 2.39 | 2.9e-07 / 1.2e-06 | 2.9e-07 / 1.2e-06 |
| HRR_F_G | 38208.2 ± 4781.2 | 28358.0 ± 1987.2 | 15011.9 ± 379.9 | 1.35 ± 0.19 | **2.55** ± 0.32 | 1.75 | 1.73 | 2.47 | 2.6e-07 / 3.2e-06 | 1.8e-07 / 3.2e-06 |
| HRR_G_F | 34251.3 ± 1646.3 | 28210.6 ± 2119.0 | 16457.7 ± 1014.1 | 1.21 ± 0.11 | **2.08** ± 0.16 | 1.73 | 1.56 | 2.09 | 1.8e-07 / 6.1e-07 | 8.0e-08 / 4.8e-07 |
| HRR_H_D | 29086.0 ± 1196.6 | 23895.9 ± 969.9 | 13688.8 ± 273.2 | 1.22 ± 0.07 | **2.12** ± 0.10 | 1.44 | 1.58 | 2.13 | 1.7e-07 / 8.3e-07 | 1.7e-07 / 5.8e-07 |
| HRR_I_P | 23476.9 ± 2286.9 | 19210.1 ± 782.5 | 9207.9 ± 279.6 | 1.22 ± 0.13 | **2.55** ± 0.26 | 1.70 | 1.84 | 2.57 | 1.3e-07 / 4.7e-07 | 1.3e-07 / 4.7e-07 |
| HRR_P_I | 24370.3 ± 2737.9 | 19923.1 ± 1009.4 | 9589.0 ± 407.5 | 1.22 ± 0.15 | **2.54** ± 0.31 | 1.64 | 1.83 | 2.55 | 3.0e-07 / 4.2e-07 | 3.0e-07 / 4.2e-07 |
| HRR_D_I | 47691.2 ± 3328.2 | 36062.4 ± 3603.4 | 19456.8 ± 414.2 | 1.32 ± 0.16 | **2.45** ± 0.18 | 1.72 | 1.66 | 2.47 | 1.4e-07 / 8.0e-07 | 1.6e-07 / 6.3e-07 |
| HRR_F_H | 53346.3 ± 4823.6 | 43712.7 ± 850.0 | 18155.2 ± 958.8 | 1.22 ± 0.11 | **2.94** ± 0.31 | 1.64 | 1.59 | 2.95 | 1.4e-07 / 2.8e-06 | 1.6e-07 / 1.6e-06 |
| HRR_G_G | 56943.2 ± 2740.6 | 42334.3 ± 1983.2 | 19478.7 ± 457.7 | 1.35 ± 0.09 | **2.92** ± 0.16 | 1.72 | 1.61 | 2.81 | 1.6e-07 / 3.8e-07 | 1.6e-07 / 6.2e-07 |
| HRR_H_F | 51066.4 ± 3897.7 | 41413.9 ± 1778.5 | 17392.6 ± 398.0 | 1.23 ± 0.11 | **2.94** ± 0.23 | 1.63 | 1.58 | 2.95 | 2.1e-07 / 5.1e-07 | 2.1e-07 / 8.0e-07 |
| HRR_I_D | 44211.9 ± 1449.7 | 35694.4 ± 1256.3 | 18648.5 ± 430.0 | 1.24 ± 0.06 | **2.37** ± 0.10 | 1.69 | 1.64 | 2.25 | 2.2e-07 / 6.3e-07 | 2.2e-07 / 7.0e-07 |
| HRR_J_P | 35807.2 ± 761.7 | 29239.1 ± 2101.0 | 16997.9 ± 193.4 | 1.22 ± 0.09 | **2.11** ± 0.05 | 1.56 | 1.67 | 2.01 | 2.6e-07 / 9.5e-07 | 2.6e-07 / 6.2e-07 |
| HRR_P_J | 34976.1 ± 3013.5 | 29268.8 ± 2082.1 | 16949.6 ± 569.1 | 1.19 ± 0.13 | **2.06** ± 0.19 | 1.49 | 1.63 | 2.06 | 1.4e-07 / 4.3e-07 | 1.4e-07 / 2.4e-07 |
| HRR_P_P_SAMECENTER | 696.5 ± 108.2 | 669.0 ± 57.0 | 671.2 ± 3.9 | 1.04 ± 0.18 | **1.04** ± 0.16 | 1.04 | 1.03 | 1.02 | 1.0e-07 / 1.8e-07 | 1.0e-07 / 1.8e-07 |
| HRR_D_P_SAMECENTER | 1299.7 ± 114.5 | 1302.9 ± 169.2 | 861.0 ± 61.4 | 1.00 ± 0.16 | **1.51** ± 0.17 | 1.05 | 1.06 | 1.48 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| HRR_P_D_SAMECENTER | 1315.4 ± 153.7 | 1325.6 ± 89.7 | 909.6 ± 46.0 | 0.99 ± 0.13 | **1.45** ± 0.18 | 1.05 | 1.05 | 1.49 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| HRR_D_D_SAMECENTER | 1641.8 ± 68.1 | 1636.4 ± 95.9 | 1694.2 ± 84.9 | 1.00 ± 0.07 | **0.97** ± 0.06 | 0.99 | 0.96 | 0.95 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| HRR_F_P_SAMECENTER | 1712.7 ± 113.9 | 1635.6 ± 80.3 | 1747.0 ± 95.0 | 1.05 ± 0.09 | **0.98** ± 0.08 | 1.04 | 1.04 | 0.98 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| HRR_P_F_SAMECENTER | 1653.3 ± 83.0 | 1600.2 ± 110.1 | 1697.1 ± 76.2 | 1.03 ± 0.09 | **0.97** ± 0.07 | 0.99 | 0.99 | 0.95 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| HRR_D_F_SAMECENTER | 2312.5 ± 426.8 | 2354.4 ± 164.3 | 2156.6 ± 73.0 | 0.98 ± 0.19 | **1.07** ± 0.20 | 0.94 | 0.87 | 1.04 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_F_D_SAMECENTER | 2236.8 ± 196.9 | 2426.6 ± 158.6 | 2154.7 ± 121.2 | 0.92 ± 0.10 | **1.04** ± 0.11 | 0.90 | 0.88 | 1.01 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_G_P_SAMECENTER | 2271.9 ± 345.9 | 2321.2 ± 320.0 | 2073.6 ± 123.1 | 0.98 ± 0.20 | **1.10** ± 0.18 | 0.98 | 0.97 | 1.13 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_P_G_SAMECENTER | 2128.8 ± 139.1 | 2313.8 ± 136.2 | 2111.3 ± 93.3 | 0.92 ± 0.08 | **1.01** ± 0.08 | 0.91 | 0.88 | 1.03 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_D_G_SAMECENTER | 3712.1 ± 347.9 | 4494.3 ± 220.9 | 3288.8 ± 163.2 | 0.83 ± 0.09 | **1.13** ± 0.12 | 1.01 | 1.18 | 1.11 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_F_F_SAMECENTER | 3772.6 ± 184.9 | 4644.0 ± 69.3 | 3235.0 ± 35.4 | 0.81 ± 0.04 | **1.17** ± 0.06 | 0.96 | 1.16 | 1.13 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_G_D_SAMECENTER | 3545.3 ± 188.2 | 3676.8 ± 170.6 | 3142.1 ± 79.8 | 0.96 ± 0.07 | **1.13** ± 0.07 | 0.98 | 1.13 | 1.09 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_H_P_SAMECENTER | 3535.5 ± 162.5 | 4254.8 ± 179.9 | 2882.3 ± 66.6 | 0.83 ± 0.05 | **1.23** ± 0.06 | 1.03 | 1.17 | 1.21 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_P_H_SAMECENTER | 3693.7 ± 245.9 | 3442.2 ± 236.9 | 2891.9 ± 147.8 | 1.07 ± 0.10 | **1.28** ± 0.11 | 1.03 | 1.27 | 1.24 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_D_H_SAMECENTER | 6090.0 ± 836.6 | 6421.7 ± 679.9 | 4945.1 ± 218.2 | 0.95 ± 0.16 | **1.23** ± 0.18 | 0.95 | 1.22 | 1.23 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_F_G_SAMECENTER | 6354.6 ± 627.3 | 6574.3 ± 494.8 | 5049.7 ± 96.5 | 0.97 ± 0.12 | **1.26** ± 0.13 | 0.96 | 1.20 | 1.23 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_G_F_SAMECENTER | 6807.0 ± 90.4 | 6851.5 ± 233.1 | 5083.5 ± 83.2 | 0.99 ± 0.04 | **1.34** ± 0.03 | 0.95 | 1.24 | 1.30 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_H_D_SAMECENTER | 5883.9 ± 734.0 | 6194.0 ± 562.6 | 4835.3 ± 122.6 | 0.95 ± 0.15 | **1.22** ± 0.15 | 0.96 | 1.17 | 1.20 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_I_P_SAMECENTER | 5945.5 ± 311.7 | 6181.6 ± 524.3 | 4558.0 ± 109.9 | 0.96 ± 0.10 | **1.30** ± 0.08 | 1.02 | 1.15 | 1.24 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_P_I_SAMECENTER | 6149.4 ± 448.5 | 6033.7 ± 354.7 | 4561.7 ± 116.0 | 1.02 ± 0.10 | **1.35** ± 0.10 | 1.07 | 1.23 | 1.31 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_D_I_SAMECENTER | 12580.9 ± 1335.8 | 13015.9 ± 1501.2 | 6699.1 ± 120.7 | 0.97 ± 0.15 | **1.88** ± 0.20 | 1.42 | 1.83 | 1.74 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_F_H_SAMECENTER | 12734.0 ± 1300.1 | 13482.5 ± 473.2 | 6949.4 ± 161.8 | 0.94 ± 0.10 | **1.83** ± 0.19 | 1.26 | 1.72 | 1.77 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_G_G_SAMECENTER | 12621.8 ± 1216.7 | 12966.9 ± 1059.1 | 7608.9 ± 360.2 | 0.97 ± 0.12 | **1.66** ± 0.18 | 1.41 | 1.80 | 1.69 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_H_F_SAMECENTER | 12765.0 ± 345.9 | 13285.9 ± 239.3 | 6955.2 ± 194.6 | 0.96 ± 0.03 | **1.84** ± 0.07 | 1.31 | 1.72 | 1.70 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_I_D_SAMECENTER | 12861.5 ± 899.1 | 13084.5 ± 914.1 | 6754.5 ± 137.2 | 0.98 ± 0.10 | **1.90** ± 0.14 | 1.46 | 1.91 | 1.86 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_J_P_SAMECENTER | 12242.9 ± 457.1 | 11568.3 ± 1144.1 | 6794.5 ± 279.0 | 1.06 ± 0.11 | **1.80** ± 0.10 | 1.47 | 1.78 | 1.85 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_P_J_SAMECENTER | 12223.7 ± 685.8 | 10924.9 ± 974.8 | 6503.4 ± 315.7 | 1.12 ± 0.12 | **1.88** ± 0.14 | 1.38 | 1.90 | 1.81 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |

## Appendix A. Prompts and console output

Every prompt of the round 2 session and all text I printed to the console, in order. Tool calls and their output (shell commands, compiler and benchmark output, file edits) are not included; the raw session log has them. Notes:

* The session began with the `/effort` command (effort level set to xhigh), which is not a prompt.
* Between prompts 2 and 3 the session's context filled up and was continued from an automatic summary. The summary is not reproduced; the messages before and after it are.
* Replies to prompts 1 and 2 are taken from the session log and carry its time stamps. The log turned out not to record every message: about half of the short progress messages of prompts 3, 6, 7 and 8 were missing from it, so those replies are copied from the conversation itself and numbered instead of time-stamped (prompts 4 and 5 likewise); a few short progress messages may also be missing for prompts 1 and 2.
* The report was first committed during prompt 3 and revised during prompts 6 (S|S left out, section 5.10 added) and 7 (all timings repeated with 5 runs), and committed and pushed in prompt 8. This appendix runs up to that commit; the final reply to prompt 8 came after it and is not included.

### Prompt 1 (2026-12-01 03:30:50 UTC)

> I recently wrote a code generator for outputting optimized C++11 3c1e molecular integral kernels using the Obara-Saika and Head-Gordon-Pople recurrence schemes. The paper they are used in is here: https://arxiv.org/html/2610.21075v2. The GitHub repository is here: https://github.com/jesse-dicenso/snk_integral_codegen. 
>
> In an earlier Claude code session, I requested further optimizations to the original code. The original code is in snk_integral_codegen while the updated code is in snk_integral_codegen_claude. The new code was benchmarked and the results, along with a summary of the changes, can be found in bench.
>
> I am now on a Threadripper 9960X instead of a Mac. I would like to re-benchmark the kernels compared to the old for all LA + LB <= 8, keeping all tests pinned to the same hardware thread. I would also like you to re-analyze the new code, checking for correctness as well as any further optimizations which may be made. Note that these optimizations should be hardware-agnostic as this generator is meant to be general and not specifically tailored towards any CPU. 
> I would also like to assess the feasibility of allowing for hardware-specific optimizations, such as being able to provide things like the SIMD vector width, cache sizes, etc. as inputs to the generator. You may change anything in snk_integral_codegen_claude and may read anything in snk_integral_codegen, but please do not make any changes to snk_integral_codegen. Thanks!

#### Console output for prompt 1

**[03:30:53]** I'll start by exploring the workspace to understand the layout of both code versions and the previous benchmark results.

**[03:31:02]** The codebase is small enough to read in full. Let me read the original generator first.

**[03:31:05]** Now the new (Claude-modified) generator:

**[03:31:08]** Now the bench scripts:

**[03:31:12]** I've read all the code. Now let me check the hardware, toolchain, and Python environment.

**[03:31:19]** Zen 5 (AVX-512 with full 512-bit datapath), boost already disabled — good for stable timing. System Python lacks SymPy; let me check the Anaconda install and the frequency/EPP state.

**[03:31:26]** Anaconda Python 3.13 has SymPy 1.14 — I'll use that. Let me check SMT sibling topology and per-core preferences so I can pick a quiet hardware thread.

**[03:35:28]** Original generator is ~4–13× slower to generate but tractable so far. The worst cases will be the LA+LB=8 different-center VRR kernels; let me time those in the background while I continue.

**[03:35:32]** While that runs, let me check what vector width each compiler picks for Zen 5 with `-march=native`, since that affects interpretation.

**[03:35:41]** No `/usr/bin/time` on this system; rerunning without it. (Both compilers emit 512-bit `zmm` main loops for znver5 by default, so no `-mprefer-vector-width` override is needed.)

**[03:35:45]** Meanwhile, I'll run the existing regression suite against both compilers as the correctness baseline for the current new code.

**[03:38:18]** Only the `0.5` constant, fine. Let me look at the shape of a generated new-style kernel (VRR D|D different-center) and the same-center one.

**[03:51:46]** GCC takes 11 minutes on the original VRR G|G (vs. 2.3 min for the new one), so the full build will take a while. First, a quick smoke test of the sweep harness on a small subset (LA+LB ≤ 2):

**[03:55:48]** All six strategies agree with the original unrolled recurrence to machine precision. Now the op counts, same-center first:

**[03:59:14]** The "smallest index first" rule is clearly best among these simple rules, so I'll adopt it. Let me check on the background build.

**[04:00:53]** Now the DAG builder for the final HRR step (keyed per shell pair, so multishell base buffers with different contraction ratios stay separate):

**[04:01:04]** Now `codegen.py`: the op counter moves in, `auto` picks the cheapest candidate, and the final HRR step gets the same treatment (plus hoisting of its grid-independent temporaries).

**[04:01:33]** Now wire these into `generate_vrr` / `generate_hrr`:

**[04:01:56]** Now update `bench/opcount.py` to use the generator's own cost model and report all candidates, including the final HRR step:

**[04:02:39]** Now a quick smoke test of the new generator: op counts via the updated tool (pinned away from CCD0 so it won't disturb the later timing core):

**[04:13:37]** Since the orig-vs-ng1 timing is the headline deliverable, I'll run it with the machine otherwise idle, so I'm waiting for the one GCC regression compile to finish first. Checking its status:

**[04:14:36]** Let me validate the long-double Boys implementation against mpmath before relying on it, including both sides of the T=50 switch:

**[04:14:44]** Boys values are accurate to 4×10⁻¹⁹ (full long-double precision) across T = 0…2000. Checking the GCC regression run:

**[04:17:08]** The first timing sweep finished. Let me check it ran cleanly:

**[04:18:32]** The loop structures look alike in size, so static inspection won't settle this. Let me measure instead: check whether `perf` is usable here.

**[04:19:01]** Now the variants: the original, `ng1` as-is, and `ng1` with its hoisted grid-independent temporaries moved back inside the loop (the main structural difference for same-center kernels):

**[04:20:27]** Relinking the very same objects in the same order reproduces the 0x20a00 placement but runs at 6.1 µs, not 14.8 µs. So placement alone isn't it either. Let me compare the two executables directly:

**[04:22:11]** Now `summarize.py` aggregates over layouts: the median of the per-layout best times (and the worst error, which should be layout-independent anyway):

**[04:22:19]** Smoke test of the layout machinery on the small kernel set:

**[04:22:28]** Two small bugs: a literal `%` in the new stack-offset code inside the %-formatted harness template, and `summarize.py` choking on the older TSV that lacks the physical-error column. Fixing both:

**[04:22:49]** Now I'll rewrite the two implementation-file blocks to use the shared helpers, with tiled and untiled paths:

**[04:23:48]** Now the regression suite with all 8 generator settings, both compilers, pinned away from the timing core:

**[04:28:29]** Now wire `write_tiled_prims` into both generators and lower the tile cap to 64 points:

**[04:28:44]** The regression run in the background started before this change, so it's validating the superseded tiling code. I'll stop it and restart with the current generator:

**[04:28:48]** Clang already passed all checks on the previous tiling design. I'll stop the GCC run and restart both on the current code:

**[04:29:00]** That `pkill -f` pattern matched my own shell's command line. Rerunning without it:

**[04:29:13]** The generated code looks right. The remaining warning is the unused `PG*` pointers in S|S (also present in the original); emitting them only when used is a one-line change:

**[04:29:19]** Restarting the regression suite (8 settings, both compilers) in the background:

**[04:29:26]** While that runs, a quick indicative A/B of the revised tiling (full tiles only) on a large and a medium VRR kernel and a large HRR kernel:

**[04:31:58]** The sweep build finished surprisingly quickly. Let me check the log:

**[04:33:32]** The GCC regression is still compiling. Meanwhile, an indicative A/B of the three statement orders (`end` / `asap` / `greedy`, all tiled) on four representative kernels with GCC:

**[04:37:13]** Both HW-experiment targets are built. Checking on the long GCC regression compile:

**[04:37:33]** Let me load the Monitor tool to wait for the regression to finish cleanly instead of polling:

**[04:37:37]** The regression task will notify me when it completes. Meanwhile, I'll re-read the full modified `codegen.py` as a self-review pass:

**[04:37:41]** The structure reads correctly. A quick sanity look at what the greedy schedule emits (stores should now be interleaved with the temporaries rather than all at the end):

**[04:40:45]** Now an A/B check of the direct path at nprim=1 against the untiled code and the previous tiled version (all greedy-scheduled, 16 KB), for small and large VRR kernels:

**[04:43:15]** While the sweep runs (roughly 25–30 minutes; I'm keeping the machine idle), I'll prepare the documentation. Current root README section on options:

**[04:44:12]** That banner overstates things: only the previous round was timed on the M4, and this round only on Zen 5. Correcting it:

**[04:44:29]** I'll write `bench/README.md` in one pass once the numbers are in. The GCC half of the run should finish first, and I can analyze it (light CPU) while clang runs. I'll wait for the GCC results file:

**[04:44:33]** While waiting, I'll write the bench README with placeholders for the result tables:

**[04:45:04]** The README skeleton is ready. Waiting for the GCC timing results to land.

**[04:49:08]** GCC timing is done (284 s); clang is running now. Analyzing the GCC results (light work, pinned away from the timing core):

**[04:55:51]** Now update the variant definitions in `sweep.py` and `regress.py` for the new defaults:

**[04:56:12]** While that runs, I'll bring the docs in line with the final design (VRR nprim threshold instead of the n=1 direct path; HGP always built on A):

**[05:02:01]** While the final timing runs (about 10–12 minutes, machine otherwise idle), I'll write the hardware-feasibility section of the bench README from the experiment data:

**[05:02:20]** Two claims in that text don't match the data, so I'm correcting them: greedy won 66 of 114 cases on AVX-512 (more than half, not two thirds), and greedy helps about as much on AVX2 as on AVX-512.

**[05:02:23]** Waiting for the final GCC timing results:

**[05:07:56]** The main entry point no longer allocates the big frame or probes the stack, and both compilers build cleanly. Let me check that the clang timing has finished before rebuilding:

**[05:21:54]** Sweep rebuilt, and clang's regression passed. GCC's single-TU regression compile takes ~13 minutes; I'll hold the timing run until it finishes. Meanwhile, a light look at the clang regression log:

**[05:21:58]** Clang: 560/560 pass, zero warnings, worst relative error 6.4e-16 (double) and 2.3e-7 (float). Waiting for GCC's regression compile:

**[05:22:48]** GCC also passes all 560 checks with zero warnings. (That task's exit code 1 comes from the final `grep -c` finding no warnings.) The machine is idle, so here's the definitive timing run:

**[05:22:54]** While it runs (~10 minutes, machine otherwise idle), I'll wait for the GCC half:

**[05:32:59]** Now let me generate the compact tables for the README from the archived data:

**[05:33:11]** Now I'll fill the results section of the bench README:

**[05:33:43]** Let me verify a couple of the README's numbers against the final data files before finalizing (the `ng_alg` range came from an earlier run):

**[05:33:57]** The README is complete. Final checks: the stock `main.py` example still runs with the new defaults, the generated code compiles cleanly in isolation, and a diff summary of everything changed:

**[05:35:32]** All 146 kernels compile warning-free (`-Wall -Werror`) with both compilers. To be safe after that last edit, a final clang run of the regression suite:

**[05:37:35]** All 560 pass. The 1,519 warnings are from enabling `-Wall` on the whole regression TU, which also contains the original generator's kernels. Let me confirm none come from the new generator's output:

**[05:37:40]** Not clean after all: the new generator's output does produce unused-variable warnings in some variants. Let me see which variables:

**[05:39:36]** Oops: `new` is a C++ keyword and can't be a namespace name. Renaming the variant:

**[05:40:28]** Accuracy is unchanged versus the original. Final regression for both compilers, now with `-Wall` including unused-variable warnings, in the background (GCC takes ~13 minutes):

**[05:40:34]** Meanwhile, I'll document the post-sweep DCE change in the bench README so the tables aren't misattributed:

**[05:40:40]** While the regression runs, I'll proofread the final bench README in full:

**[05:40:44]** Two consistency fixes: the accuracy factor appears as both "10-30x" and "4-35x" across files (the data says 4–35×), and the platform sentence at the top is clumsy:

**[05:41:08]** Now waiting for the final regression to complete:

**[05:51:05]** I re-benchmarked all 146 kernels with LA+LB ≤ 8, reviewed the previous code (it's correct), and made further hardware-agnostic changes. With the paper's GCC flags, the new defaults are **2.3–2.6× faster than your original on different-center VRR kernels and 1.6–1.9× on HRR kernels**, with no accuracy loss. All changes are in `snk_integral_codegen_claude`, uncommitted; `snk_integral_codegen` is untouched. The full write-up is in `snk_integral_codegen_claude/bench/README.md`.

**How I measured.** The 146 kernels are VRR and HRR, same- and different-center, both shell orders, in float and double, at 1, 2 and 10 primitives with a 128-point batch. Everything ran on CPU 5, with boost off (4.2 GHz) and nothing else timing at the same time. Each kernel version is compiled as its own source file, as in production. Accuracy is checked against a long-double reference on both random and physically realistic inputs.

One thing to know before trusting any single number: the speed of these kernels depends heavily on where code and data end up in memory. Two byte-identical executables differed by 2.5×. So every number below is the median over 5 relinked layouts. My first one-layout run showed some same-center kernels in the previous version 10–60% slower than your original; that turned out to be this effect, not a real regression.

**Results (geometric-mean speedup over your original; previous version → new defaults)**

| kernels | GCC double n=1 / n=10 | GCC float n=1 / n=10 | clang double n=1 / n=10 |
|---|---|---|---|
| VRR, different center | 1.47→**2.36** / 1.52→**2.48** | 1.68→**2.41** / 1.57→**2.55** | 1.56→**2.24** / 1.47→**2.47** |
| HRR, different center | 1.04→**1.57** / 1.03→**1.89** | 1.14→**1.69** / 1.07→**1.84** | 1.17→**1.77** / 1.31→**2.40** |
| VRR same-center | 1.02→0.99 / 1.00→**1.78** | 1.05→1.03 / 0.99→**1.31** | 1.00→0.99 / 1.00→**1.94** |
| HRR same-center | 1.01→1.07 / 0.98→**1.28** | 1.02→1.13 / 1.00→**1.22** | 1.01→1.17 / 1.05→**1.47** |

Gains grow with angular momentum: different-center VRR at LA+LB = 8 is about 4.6× faster, and the largest single case is VRR G|G float at 6.3×.

Weak spots:
- **Same-center VRR at 1–2 primitives:** unchanged on average; a few individual kernels are slower, by about 20% at most for the larger ones.
- **Smallest kernels (LA+LB = 1):** about 5% slower.
- **Compile time:** GCC needs 11 minutes for your original VRR G|G; all 146 new kernels compile in under a minute.

**Correctness**
- **Previous version:** correct. All kernels agree with your original and with the long-double reference, and accuracy is unchanged.
- **New version:** passes the regression suite (560 checks each with GCC and clang). It also produces no compiler warnings, which your original does for S|S and some same-center kernels. No kernel is more than 10× less accurate than your original.
- **Accuracy issue found and fixed:** one of my new methods originally lost 4–35× accuracy on VRR kernels with LA < LB (e.g. F|H float went from 5e-7 to 5.5e-6). I changed it so that doesn't happen.
- **Same issue in your existing HRR kernels:** LA < LB HRR kernels have this weaker accuracy in all versions, including your original; they are the worst-accuracy kernels throughout.
- **Shell order in Q-Chem:** since your original's VRR S|X kernels never compiled, I suspect Q-Chem only calls kernels with LA ≥ LB. Worth confirming.

**What changed in the generator** (none of it depends on the CPU):
- **Fewer operations:** each recurrence step now picks the axis that makes the most terms vanish, and different-center VRR kernels now build on A and then use the horizontal recurrence inside the per-primitive loop. The generator builds each candidate and keeps the one with the fewest operations; G|G per-primitive operations drop from 9476 (previous version) to 3437.
- **Statement order:** the code is now emitted in an order that roughly halves the number of values live at once. GCC hardly reorders this kind of code on x86, so the emitted order matters.
- **Grid tiling (default 16 KB):** all primitives for a block of grid points are summed in a small stack buffer that stays in L1, instead of rewriting the whole output from L2 for every primitive. HRR kernels always use it; VRR kernels use it from 3 primitives up, which is where it measured faster. In tiled HRR kernels the `base_integrals` argument is no longer written; the interface is otherwise unchanged.

**Hardware-specific inputs: feasible, but the payoff is modest.** I built the same kernels for AVX-512 and for AVX2 on this machine. The best setup does shift (for example, 32 KB tiles win more often under AVX2), but one fixed default came within 5–8% of the best per-kernel choice on both targets. The big gains came from the hardware-agnostic changes. Tile size and the 3-primitive threshold are already compile-time macros (`SNK_TILE_BYTES`, `SNK_TILE_MIN_NPRIM`), so they can be tuned per machine without regenerating. If you want per-CPU tuning, I'd measure rather than model: let `bench/sweep.py` pick the best variant per kernel on the target machine and feed that back to the generator.

Two other points for when you read the README:
- **Clang run redone:** I accidentally contaminated one clang run by timing on the same core; I discarded it and reran.
- **Last-minute change:** after the full sweep, a cleanup changed nine same-center kernels with LA+LB = 8. I timed those separately (about 10% faster, same accuracy); they aren't in the tables above.

I can also turn the results into a shareable web page if that's useful.

Files are in `snk_integral_codegen_claude`:
- bench/README.md
- bench/results/zen5/
- bench/sweep.py
- bench/summarize.py

### Prompt 2 (2026-12-01 05:59:04 UTC)

> Thank you! You are correct that only shellpairs with LA >= LB were ever needed (although it is a nice extension to allow LA < LB). It looks like timings were performed with just a single 128 point grid batch. I wonder if this might be too small for consistency. How about instead rerunning all the timings for 128,000 grid points broken into 128 grid-point sub-batches? It may also be better to do an accuracy test on just one 128 point batch while having the timings be separate. This would allow for quick evaluation of accuracy compared to a reference while also averaging out any uncertainty related to CPU fluctuations. It may be advisable to repeat the timings 3 times and report averages/standard deviations for each kernel.

#### Console output for prompt 2

**[06:00:01]** Let me first look at what this would cost in run time, using the per-call times from the last sweep.

**[06:01:41]** Now the module docstring, which still describes the old round-robin/fastest-round scheme:

**[06:02:26]** Smoke test of the new harness on the small kernel set (12,800 points, 3 repeats):

**[06:02:41]** The harness works. One fix before the full run: printing in ms with 3 decimals is too coarse for the tiny kernels (S|S takes ~4 µs for 12,800 points), so I'll report microseconds:

**[06:02:48]** Now generate and build the full sweep (all 5 variants, both compilers). The generator's final changes mean `ng`, `ng_alg` and `ng_untiled` are regenerated; orig and ng1 objects are cached.

**[06:04:26]** Build done. Running the timing phase alone on the idle machine: 146 kernels × 2 precisions × nprim {1, 2, 10} × 5 variants × 128,000 points × 3 repeats, for GCC then clang, pinned to CPU 5.

**[06:04:31]** While it runs (machine otherwise idle), I'll update the methodology section of the bench README for the new timing scheme:

**[06:04:46]** Also the "How to run" option list still names the removed `--rounds/--target-us/--layouts` flags:

**[06:04:50]** Now waiting for the GCC half of the 128k-point run:

**[06:14:40]** The old single-batch TSVs didn't move (`git mv -k` silently skips untracked files) and were overwritten. The originals are still in the scratchpad archive, so I'll restore them into `singlebatch/`:

**[06:14:46]** Restored. Now the compact tables for the README from the 128k-point data, with means, a median-based cross-check, and examples given as mean ± sd:

**[06:16:53]** While that runs (~15 minutes, GCC's regression TU being the long pole), I'll update the round-2 description in the bench README:

**[06:16:58]** Waiting for the regression and rebuild to finish:

**[06:27:04]** Both background tasks will notify on completion. Checking the main one's state:

**[06:27:09]** Sweep build and clang regression are done; GCC's regression TU is about 10 minutes in. Blocking until it finishes:

**[06:29:26]** Both compilers pass all 560 checks with no warnings from new-generator code, and the machine is idle. Launching the final 128k-point timing run:

**[06:39:19]** Done. Archiving into the repo, regenerating summaries, and computing the tables and the significant-slowdown check:

**[06:42:25]** Now the regression suite (both compilers) in parallel with the sweep rebuild, then the timing run alone:

**[06:52:33]** The regression's GCC compile is the long pole (~13 minutes). Blocking until it completes:

**[06:55:09]** Both compilers pass all 560 checks with no warnings, and the build is done. Launching the final timing run on the idle machine:

**[07:05:50]** Let me make sure the README's accuracy table matches the final run:

**[07:05:57]** The table matches. Two small clarifications: accuracy is measured on one 128-point batch per kernel and nprim, and the LA < LB worst cases aren't used by Q-Chem, as you confirmed.

**[07:06:03]** Finally, I'll record your benchmarking preference so future sessions use this methodology by default:

**[07:06:22]** I reran all 146 kernels the way you described, and the overall picture holds. The more stable measurements also exposed a few same-center slowdowns caused by one of my defaults, which I've fixed and re-measured.

**How it's measured now**
- **Timing:** each kernel and version is timed on 128,000 grid points as 1000 calls of 128 points, each sub-batch with its own inputs. The output buffer is reused between calls, as in Q-Chem.
- **Repeats:** 3, each in a separate run with a different code/data placement, reported as mean ± standard deviation.
- **Accuracy:** checked separately on one 128-point batch against the long-double reference.

**Final results** (geometric-mean speedup over your original, previous round → now):

| kernels | GCC, nprim 1 / 2 / 10 (double) | clang, nprim 1 / 2 / 10 (double) |
|---|---|---|
| VRR | 1.50 → **2.40** / 2.29 / 2.40 | 1.53 → **2.24** / 2.12 / 2.24 |
| HRR | 1.05 → **1.57** / 1.63 / 1.97 | 1.17 → **1.73** / 1.92 / 2.16 |
| VRR same-center | 1.01 → **1.05** / 1.02 / 1.64 | 1.00 → **1.05** / 1.03 / 1.60 |
| HRR same-center | 1.00 → **1.06** / 1.11 / 1.27 | 1.00 → **1.19** / 1.22 / 1.37 |

Float is similar: VRR 2.35–2.44× with GCC. At LA+LB = 8 the VRR speedup is about 4.6×; for example VRR G|G float went from 24.16 ± 0.03 to 3.92 ± 0.03 ms (6.2×).

**Precision.** The typical standard deviation is 2–4%. About 1% of timings vary by more than 20%; in those, two repeats agree and the third is 2–3× slower, which is the code/data-placement effect from before, not clock noise. Using the median of the 3 repeats instead of the mean changes the group averages by at most 0.02.

**Compared with the single-batch numbers:** they agree within a few percent at nprim 1–2. At nprim=10 the speedups are a bit lower here (GCC VRR float 2.35× vs 2.55×). That's expected: 128,000 points of inputs (up to ~120 MB) stream from memory, which adds the same time to every version, whereas Q-Chem computes the Boys values right before each call.

**What the stable data exposed, and the fix.** My register-pressure-aware statement order made small same-center kernels up to ~1.5× slower (e.g. VRR G|S same-center 0.64×). Some small same-center kernels were also slower with tiling. Three generator changes fix this:
- the statement order now depends on the kind of kernel body and on whether the tiled path is used (new `store_order='auto'`);
- VRR kernels only use the tiled path when their output buffer doesn't fit in L1 anyway;
- for that L1 cutoff there's one new compile-time knob, `SNK_TILE_MIN_BYTES`.

Kernels significantly slower than your original went from 14 to 1 with GCC (HRR P|P same-center float at nprim=2, 0.87×) and from 23 to 4 with clang (VRR S|D and P|P, 0.87–0.94×), all taking under 300 ns per call.

**Correctness.** All 560 regression checks pass with both compilers, with no compiler warnings from the generated code, and no kernel is more than 10× less accurate than your original. The worst errors are still in HRR kernels with LA < LB, in every version including yours, and Q-Chem doesn't use those.

`bench/README.md` has the updated results and methodology. Per-kernel mean ± sd tables for all variants are in `bench/results/zen5/summary_gcc.md` and `summary_clang.md`, and the earlier single-batch results are kept in `bench/results/zen5/singlebatch/`. Nothing is committed, and `snk_integral_codegen` is untouched.

### Prompt 3 (2026-12-01 17:20:55 UTC)

> Thank you! If you believe the kernels are optimal, please commit the changes to the experimental branch, noting that this is round 2 of agentic optimizations. Also, please create a document summarizing all changes made, as well as all results for all kernels. Finally, please add all of my prompts, along with all of your console outputs, to the end of the document.

#### Console output for prompt 3

**[1]** Before committing, I'm checking the remaining slow small kernels in the data. The register-pressure statement order looks slower than the original order for small different-center kernels, and I'm checking whether a simple size rule fixes that.

**[2]** The data points to a clear pattern. The register-pressure order only pays off when the original order needs more than about 32 live values. Below that, as in S|D, P|P and D|P, it's 5–40% slower. I'm checking how this applies to same-center and HRR bodies before changing the rule.

**[3]** I'm adding a size rule to the generator: use the register-pressure order only when the original order would keep more than 32 values live. Then I'll re-measure everything against the current rule before deciding what to commit.

**[4]** The data across all 146 kernels confirms it: wherever the original order keeps no more than about 32 values live, the register-pressure order is neutral or up to 1.5× slower. That covers same-center and HRR bodies too. I'm making this one rule for every kernel body.

**[5]** Now the edits to the generator:

**[6]** Those errors only come from `-Wextra`, which I added here by mistake: it reports function parameters a kernel doesn't use, which is part of the kernel interface. The earlier check used `-Wall -Werror`, so I'm re-checking with that.

**[7]** The generated kernels compile without warnings under GCC and clang. Next I'm running the full regression suite with both compilers, then a new full timing sweep. The new rule changes the order for about half the kernel bodies.

**[8]** The clang run never started because of a shell mistake. GCC's regression run is still going in the background. Starting clang separately:

**[9]** GCC: 630 of 630 checks pass, with no warnings from the new generator. While clang runs, I'm pulling your prompts and my console messages out of the session log for the report's appendix.

**[10]** The session log is missing some of my messages from this turn, so for this turn I'll copy them into the appendix from my own context. Meanwhile I'm generating and building the new sweep. Builds don't time anything, so they can overlap with the regression run; timing waits until the machine is idle.

**[11]** While the build runs, I'm writing the script that produces the per-kernel tables for the report, and testing it on the previous run's data.

**[12]** While the build and the clang regression run, I'm drafting the report's text sections, starting with the changes and methodology, which don't depend on the new numbers.

**[13]** Clang: 630 of 630 checks pass. The only warnings come from your original kernels, which the regression program also compiles. The build is done too, so I'm starting the timing run on the otherwise idle machine, pinned to CPU 5 (about 25 minutes for both compilers).

**[14]** While the timing runs, I'm updating the docs for the new rule; this is light work that stays off the timing core.

**[15]** While the timing runs, I'm drafting the parts of the report that don't depend on the new numbers.

**[16]** The timing run finished. I'm analyzing the new rule against the greedy-everywhere variant and against the previous run.

**[17]** The new rule helps small kernels at 1–2 primitives (+1–8%), but the data shows two places where it is worse than the previous rule:
- large same-center bodies in the untiled path (GCC double, e.g. VRR D|H same-center 0.82× vs your original);
- small bodies inside tiles (GCC VRR double at nprim=10, −4%).

I'm checking each path separately before settling the rule.

**[18]** No single rule wins everywhere, because the order effect for small kernels flips with nprim and compiler. Averaged within each category, the new rule is as good as or better than the alternatives. Across all kernels it is 0–4% faster than the previous rule in 11 of 12 compiler/precision/nprim combinations. I'm keeping it and will document the remaining trade-offs.

Next I'm computing how close the largest kernels run to the machine's arithmetic peak, to back up the "is it optimal" assessment.

**[19]** Large different-center kernels now run at 40–50% of the FMA peak. Small same-center kernels at nprim=1 are limited by writing their outputs, as your original is, which the kernel interface fixes. Next I'm archiving the new results in the repo and regenerating the summaries.

**[20]** The new rule's remaining slowdowns compared with your original are mostly in LA < LB same-center kernels (F|H, D|H, HRR F|G), which Q-Chem doesn't use. Next I'm checking the comparison restricted to the LA ≥ LB kernels that production uses.

**[21]** For the LA ≥ LB kernels, the new rule matches the previous one with GCC and is 1–4% faster with clang. Each compiler still has the same number of significant slowdowns (1 with GCC, 2 with clang). It's also simpler, with one rule and one copy of the body, so it stays. Next I'm updating `bench/README.md` with the new numbers.

**[22]** Now the results section of `bench/README.md`, rebuilt from the new run:

**[23]** I wrote that 32 was "the best fixed threshold", but I only measured 32 against no threshold. Correcting that wording in both places:

**[24]** The timed build used exactly these sources. To be thorough, I'm regenerating all 146 kernels with the final generator and comparing them byte for byte with the timed ones.

**[25]** All 146 kernels from the final generator are byte-identical to the ones timed. As a last check I'm compiling all 146 with `-Wall -Werror` under both compilers.

**[26]** All 146 compile warning-free at `-O3 -Wall -Werror` with both compilers; the exit code 1 comes from `grep` finding no failures. Next I'm updating the hardware-parameters table now that the register count is an input, and then writing the report.

**[27]** Now writing the report itself:

**[28]** Before filling in the template, I'm checking a few claims in it against the data.

**[29]** The session log is still missing some of this turn's messages, so I'm writing this turn's console output into the appendix from the conversation itself. Then I'll build the final report and commit.

**[30]** Everything checks out, so I'm committing to the experimental branch:

**[31]** Committed as `6e52920` on the experimental branch, not pushed. The working tree is clean and `snk_integral_codegen` is untouched. Last, I'm updating my notes for future sessions.

**[32]** I committed round 2 to `experimental/codegen-optimizations` as `6e52920`, with the message noting it's round 2 of agentic optimizations. It isn't pushed, and `snk_integral_codegen` is untouched. The report is `bench/ROUND2_REPORT.md`.

**Are the kernels optimal?** Not in a provable sense, and not every single kernel. But I believe further hardware-agnostic changes to the generator would gain little:
- **Arithmetic:** the large different-center kernels now do 2.6–4.6× fewer operations than your original and run at 40–50% of the CPU's arithmetic peak (2 FMAs per cycle). Most of the remaining time is loading inputs and storing hundreds of outputs per grid point.
- **Same-center kernels at 1–2 primitives:** they take as long as your original, because writing their outputs is the bottleneck. Only a change to the kernel interface would help there.
- **What's left:** per-machine tuning by measurement (5–8% on average, up to ~1.5× for individual kernels), or interface changes such as padded output strides, or contracting the integrals or computing the Boys values inside the kernel.

**One more change before committing.** Checking the data for remaining slow kernels showed a pattern: the register-pressure statement order only helps when the original order would keep more than about 32 values live at once. Below that it's neutral to 1.5× slower. So the generator now uses it only above that size, with a new option `greedy_min_live=32`.
- This was re-verified fully: all 630 regression checks pass with both compilers, and all 146 kernels compile without warnings under `-Wall -Werror`.
- A full new 128k-point run (3 repeats) was done, and the kernels timed are byte-identical to what the committed generator produces.
- **Effect:** overall averages are within −1% to +3% of the previous rule. It fixes the clang VRR P|P and S|D slowdowns (now 1.23× and up to 1.08× faster than your original).
- **New weak spots:** a few same-center kernels are slower than your original, 0.76–0.90×. Only 1 (GCC) and 2 (clang) of them have LA ≥ LB. For these unrolled same-center bodies, no simple rule picks the faster order every time.

**Final results** (geometric-mean speedup over your original, across double/float and 1, 2 or 10 primitives):

| kernels | GCC | clang |
|---|---|---|
| all 146 | 1.45–1.81× (round 1: 1.11–1.23×) | 1.53–1.83× |
| the 82 with LA ≥ LB | 1.50–1.85× | 1.58–1.88× |
| different-center VRR | 2.29–2.44× | — |

At LA+LB = 8, different-center VRR is 4.2–4.6× faster with GCC. No kernel is more than 10× less accurate than your original.

**The report covers:**
- a summary and the "is it optimal" assessment;
- every change, with the reasons and measurements behind it;
- methodology, then all group tables for both compilers, broken down by LA+LB and by which change contributed;
- precision of the timings, slow kernels and accuracy;
- the hardware-specific feasibility study;
- per-kernel tables for all 146 kernels: mean ± sd times for your original, round 1 and round 2, speedups, and errors, for each compiler, precision and nprim;
- Appendix A: your three prompts and my console output, without tool calls or their output.

Appendix gaps:
- **Messages not in the session log:** the log doesn't record every message I print. I filled this turn's missing ones from the conversation; a few short progress messages from the earlier two prompts may still be missing.
- **This reply:** it isn't in the appendix, since it came after the commit.

`bench/README.md` and the root `README.md` are updated too. The raw data is in `bench/results/zen5/`, and the previous rule's run is kept in `previous_rule/` for comparison.

I can also publish the report as a shareable web page if that's useful.

### Prompt 4 (2026-12-01 18:10:50 UTC)

> Thank you. Please push the changes to GitHub.

#### Console output for prompt 4

**[1]** The branch is one commit ahead of GitHub and hasn't diverged, so this is a plain fast-forward push:

**[2]** Round 2 is now on GitHub: I pushed commit `6e52920` to the `experimental/codegen-optimizations` branch. It added the one new commit on top of round 1, and the local branch now matches GitHub.

`main` is unchanged, and so is your local `snk_integral_codegen` folder. The report is at `bench/ROUND2_REPORT.md` on that branch.

### Prompt 5 (2026-12-01 18:16:27 UTC)

> Thank you. I see (S|S) kernels in the results. I do not think the (S|S) kernel would actually do anything other than transfer data since there is no recurrence, correct?

#### Console output for prompt 5

**[1]** Let me check what the generated S|S kernels actually contain.

**[2]** You're right that there's no recurrence. The S|S kernel does more than a plain copy in one case, though: with several primitives it sums them.

Here is what both your original and round 2 generate for VRR S|S:

```cpp
integral_0[g]  = scaled_boys_0[g];   // first primitive
integral_0[g] += scaled_boys_0[g];   // each further primitive
```

So the result is the order-0 scaled Boys value summed over the primitive pairs:
- With nprim = 1 it is a straight copy of 128 values.
- With nprim > 1 it adds nprim − 1 values per grid point. That sum is the contraction, the only work the kernel does.
- It never uses `p`, P−G, P−A or AB. That's why your original warns about unused variables for S|S.

The same-center and different-center versions do exactly the same thing. There is no HRR S|S kernel: the generator skips HRR when LA or LB is 0, so only the two VRR S|S kernels are in the results.

**What this means for the results:**
- **No algorithmic change:** none of round 2's changes apply to S|S. Its output is too small to be tiled, so round 2 runs the same loop as your original.
- **A null test:** the measured speedups are 0.97–1.29×, and every one is within about 1.5 standard deviations of 1.0. That reflects code placement and noise, not an improvement. This is a useful check that the timing setup doesn't invent speedups where nothing changed.
- **Effect on averages:** they are 2 of the 146 kernels, so they barely move the group averages.

I can leave S|S out of the averages, or label it as a control in the report, if you prefer.

### Prompt 6 (2026-12-01 18:20:10 UTC)

> Yes, please remove (S|S) from the report. I also wonder if the tests themselves do not take enough time to average out the timing fluctuations. Could we perhaps test a few kernels with more grid points? Especially those showing higher standard deviations?

#### Console output for prompt 6

**[1]** I'll do both. First I'm looking at which kernels have the largest standard deviations, and at how the harness varies the code/data layout between repeats. A longer run reduces clock noise but can't remove a layout effect, so the test needs to separate the two.

**[2]** Each repeat is relinked with different padding and different heap/stack offsets, so the standard deviation mixes two things: run-to-run noise, which more grid points would average out, and layout effects, which they would not. I'll check which applies. First, the kernels with the largest spreads:

**[3]** Two patterns stand out:
- **Large kernels** (timings of 2–700 ms) where two repeats agree and the third is 1.5–3× slower, e.g. VRR G|F double nprim=10: 35.8, 34.9, 93.5 ms. That points to code/data layout, which longer runs wouldn't fix.
- **Small kernels** whose whole 128,000-point timing is only 0.05–1 ms, with 20–30% spread, e.g. VRR S|G same-center float nprim=1: 61, 86, 56 µs. There, too-short timings are a plausible cause.

To separate the two, I'll add a "fixed layout" option to `sweep.py`, then time about 20 of these kernels at 1,280,000 points (10× more) in two ways: 5 repeats with varied layouts, and 5 repeats of one unchanged binary.

**[4]** I'll run the fixed-layout repeats on the unchanged binary itself rather than a fresh copy, because copying the file moves it to new physical memory pages, which was one of the layout effects found earlier. First, an estimate of the run time:

**[5]** About 26 minutes per long run for both compilers, so roughly an hour in total. Adding the option to `sweep.py`:

**[6]** Now the build for the selected kernels, followed by the four timing runs back to back on the otherwise idle machine. After each run its results are moved aside so the main sweep's files aren't overwritten.

**[7]** While that runs (about an hour), I'm taking S|S out of the report. The raw timing files keep it; it's left out of every table, average and count. Recomputing all the numbers quoted in the text without it:

**[8]** Without S|S there are 144 kernels (80 of them with LA ≥ LB). The averages move by at most 0.05 (different-center VRR), and nothing else in the conclusions changes. Next I'm finding every place the text quotes these numbers.

**[9]** Next, `summarize.py` gets an `--exclude` option that leaves out S|S by default, and the summary files are regenerated:

**[10]** One claim in the precision paragraph is wrong: it says each timing lasts 1 ms to 0.6 s, but the smallest kernels' 128,000-point timings take only 30–100 µs. I'll rewrite that paragraph once the longer runs answer the question. Waiting for them now:

**[11]** While the last runs finish, I'm writing the analysis for them. For each condition it compares how much the repeats vary, separately for short and long timings, and checks whether the speedups change with 10× more points.

**[12]** I started a second wait loop by mistake; stopping it.

**[13]** The remaining wait (`bcz634rbt`) will tell me when the timing runs are done. Until then I'm making the report's methodology text accurate about how long the timings actually are:

**[14]** The 128,000-point timings range from 20 µs to 0.5 s: about a third are under 1 ms and 5–6% under 0.1 ms. So the "too short" concern is plausible for the small kernels. Waiting for the runs to finish.

**[15]** About 40 minutes of timing are left: clang at 1.28M points, then the two fixed-layout runs.

**[16]** The GCC run at 1.28M points has finished, so I'm looking at it while clang continues:

**[17]** An early result already answers part of the question:
- **Large kernels:** the slow repeats are tied to the layout. VRR G|F double nprim=10 has the same two slow repeats (layouts 1 and 4) at both 128,000 and 1,280,000 points: 34.9, **41.7**, 35.1, 34.6, **40.1** ms vs 35.6, **43.5**, 35.6, 34.6, **40.8** ms per 128,000 points. Timing 10× longer doesn't remove them.
- **Small kernels:** 10× more *distinct* points changes what is measured. Their inputs (e.g. 4 MB for VRR S|G same-center float) no longer fit in the L3 cache at 1.28M points and stream from main memory, so they get 2–3× slower per point and vary more.

A fairer longer test for small kernels repeats the timed pass several times over the same 128,000 points. That gives a longer timing with the same inputs and cache behaviour. I'm checking how to add that to the harness:

**[18]** The harness gets a `--passes` option. I'll apply it only after the current runs finish, because each `sweep.py` call in the running script reads the file fresh and would rebuild the timing binaries in the middle of the comparison. Preparing the patch now:

**[19]** The 128,000-point fixed-layout runs have finished; the last run (1.28M points, fixed layout) takes about 25 minutes. Comparing fixed and varied layouts at 128,000 points meanwhile:

**[20]** Fixing the layout cuts the spread of the long timings sharply: median from 2.8% to 1.2% (GCC) and from 4.1% to 2.6% (clang), and the >20% outliers disappear. The short timings keep 3–7% of run-to-run noise even with a fixed binary. In some cases this is bimodal.

For example, clang VRR I|S same-center float nprim=1 runs at either about 165 µs or about 250–280 µs per 128,000 points, for your original as well as round 2. So its "significant 0.76× slowdown" in the main run is likely an artifact of which mode the 3 repeats landed in. Something that changes per process, such as where the input arrays land in physical memory or whether they get huge pages, would explain it. Checking the huge-page setting:

**[21]** The kernel doesn't request huge pages, so they're off for these runs. The remaining per-process variability is most likely where the input and output arrays land in physical memory, which no timing length can average out within one run.

Once the last run finishes, one more test settles the question for the small kernels. Their timings will be repeated 10 passes over the same 128,000 points: 10× longer, with the same inputs and cache behaviour. Waiting for the 1.28M fixed-layout run:

**[22]** All four runs are done. Now the passes patch, a rebuild of the small kernels, and the 10-pass runs (varied and fixed layout, 5 repeats each):

**[23]** While those run (the small kernels take only a few minutes), here is the full analysis of the four longer-timing runs:

**[24]** Both compilers show the same picture. For the clang VRR I|S same-center float nprim=1 "slowdown" (0.76× in the main run), the speedup is 0.85 in a 5-repeat rerun and 1.08 at 1.28M points. Its run-to-run spread is about 24% even with a fixed binary, so that case is noise. The other significant slowdowns reproduce. Waiting for the 10-pass runs of the small kernels:

**[25]** With the same inputs, 10 timed passes instead of 1 make no difference under varied layouts. The median spread moves from 6.3% to 6.0% (GCC) and from 6.4% to 6.2% (clang). It drops (to 3.0% and 3.6%) only when the binary and layout are fixed. The speedups are unchanged (ratio 1.00 / 1.01). So the timings are long enough: the spread comes from differences between runs (code/data placement, sometimes bimodal), and more independent repeats are what reduce it, not longer timings.

Now writing this up. First, the raw data of these tests goes into the repo:

**[26]** Now the report's new section on the longer-timing tests, with its tables generated from these files:

**[27]** Now the text of the new section, plus fixes to the precision paragraph and the summary:

**[28]** Before rebuilding, checking two numbers the new text quotes: the timing range of the small kernels, and the rerun result for clang VRR I|S same-center.

**[29]** Next, the appendix. It ended at the round 2 commit, so I'm extending it with your later prompts (push, S|S, and this one) and my replies, including the commit report that was left out before. Checking what the session log has recorded since then:

**[30]** The log has the final replies to your last three prompts, but it is missing about half of the progress messages from this turn and from the round 2 commit turn. I'll take what the log has and fill the gaps from the conversation:

**[31]** The appendix now covers all six prompts. Next, `bench/README.md`: fixing the same precision claim, adding a summary of the longer-timing test, and documenting the new options.

**[32]** Rebuilding the report with the new section and the extended appendix, then checking the result:

**[33]** S|S no longer appears in any table; it is only mentioned where the report explains why it's excluded. Proofreading the new section:

**[34]** A few small fixes to that text: the outlier wording should match the README, I'm adding a pointer from the slowdown table to the rerun, and "most" overstates the layout share for clang.

**[35]** Both scripts are fine. Last, updating my notes for future sessions with what these tests showed:

**[36]** I removed S|S from the report and ran the longer-timing tests. The tests show the timings are already long enough: the large standard deviations come from where code and data land in memory in each run, not from runs being too short. The changes are in the working tree; nothing is committed or pushed yet.

**S|S removed.** The report now covers 144 kernels: S|S is left out of every table, average and count, with a note explaining why. The raw data files still contain it. The numbers barely move: all kernels 1.46–1.82× with GCC and 1.54–1.84× with clang, different-center VRR 2.34–2.48×. `bench/README.md` and the summary files match, and `summarize.py` now leaves S|S out by default.

**The timing test.** I re-timed 24 kernels (the noisiest ones, the "significantly slower" ones, and HRR G|G as a stable reference). Each had 5 repeats, for your original, round 1 and round 2, with both compilers. I compared:
- 128,000 vs 1,280,000 grid points per timing;
- a new code/data layout for every repeat vs the same binary every time (new `sweep.py --fixed-layout` option);
- for the 10 smallest kernels, 1 vs 10 timed passes over the same 128,000 points (new `--passes` option), i.e. 10× longer with the same inputs.

**What it showed:**
- **Timings of 1 ms or more:** with a fixed binary, repeats differ by only 1.2% (GCC) / 2.6% (clang), and 10× more points barely changes that (0.9% / 1.9%).
- **Where the large deviations come from:** the code/data layout of each run, so 10× more points doesn't remove them. For example, VRR G|F double nprim=10 has the same two slow layouts at both sizes:

  | | 5 layouts, ms per 128,000 points |
  |---|---|
  | 128,000 points | 34.9, **41.7**, 35.1, 34.6, **40.1** |
  | 1,280,000 points | 35.6, **43.5**, 35.6, 34.6, **40.8** |

- **More grid points change what is measured.** At 1.28M points the inputs no longer fit in the L3 cache and come from main memory, which doesn't happen in Q-Chem. This lowers round 2's speedups by 6% on average and makes short timings noisier.
- **Short timings:** 10 passes over the same points don't reduce the spread either (about 6% with varied layouts), and the speedups don't change (ratio 1.00–1.01). A few small kernels are bimodal from one run to the next even with the same binary.

**One correction.** Seven of the eight "significantly slower" kernels reproduced in a 5-repeat rerun. The eighth, clang VRR I|S same-center float nprim=1 (0.76×), is one of these bimodal cases: 0.85 ± 0.26 on rerun and 1.08 at 1.28M points. So it is not a real slowdown, and the report now says so.

Tighter error bars would need more repeats, each with a new layout, not longer timings. A full rerun with 5 repeats instead of 3 would take about 40 minutes of machine time if you want it.

The details are in the new section 5.10 of `bench/ROUND2_REPORT.md`, and its raw data in `bench/results/zen5/longtest/`. I also extended the report's appendix with your later prompts and my replies. Do you want me to commit and push these changes?

### Prompt 7 (2026-12-01 19:39:44 UTC)

> Thank you. Let us repeat the timings with 5 runs for tighter error bars.

#### Console output for prompt 7

**[1]** I'll rerun the full sweep (all 146 kernels, all 6 variants, both compilers) with 5 repeats, each with its own layout, then regenerate every table and number in the report and READMEs from it. First, checking that the machine is idle and nothing in the work directory would be overwritten:

**[2]** The machine is idle and nothing would be overwritten. Starting the build and then the 5-repeat timing run, about 20–25 minutes of timing:

**[3]** While the timing runs, I'll make the report generator compute every number it quotes from the data, rather than having them typed into the text. Then the new run updates the whole report and README consistently. First, finding all hard-coded numbers in the text:

**[4]** Most of the quoted numbers depend on the main run. I'm moving them into a shared module that computes them from the data, used for both the report and the README:

**[5]** The computed values reproduce every number currently in the text, which confirms the module is right. One correction already shows up: the S|S speedups lie within 1.8 standard deviations of 1.0, not 1.5 as I wrote earlier. Now replacing the hard-coded numbers in the templates with these values:

**[6]** Now the same for the README's results section:

**[7]** Testing both builds on the current data, so any template problem shows up before the new run lands:

**[8]** As expected, the appendix needs to handle your new (7th) prompt. Checking what the log has for the end of prompt 6:

**[9]** The appendix now covers all seven prompts. Waiting for the 5-repeat timing run:

**[10]** GCC is done (about 9 minutes); clang takes about as long. A first look at the GCC results meanwhile:

**[11]** With 5 repeats the GCC group averages are within ±0.03 of the 3-repeat run. The median spread is now 3.0% (was 2.4%), because 5 layouts capture more of the layout variation that 3 underestimated.

The list of significant slowdowns changed somewhat:
- **Dropped out:** VRR F|F same-center.
- **New:** VRR G|F same-center double nprim=2 (0.90) and VRR D|P same-center float nprim=10 (0.76 ± 0.05).

D|P had been 0.80 before, just short of the significance cutoff. I'll look at that one more closely once clang finishes.

**[12]** Both compilers are done. Archiving the 5-repeat results as the main data and keeping the 3-repeat run alongside for comparison:

**[13]** The averages hardly change, which is good. Two things need a closer look before I write them up:
- **New slowdowns:** two small same-center kernels at float nprim=10 are now significant: VRR D|P with GCC (0.76×) and VRR D|D with clang (0.79×).
- **S|S:** with 5 repeats one S|S case is 3 standard deviations from 1.0, so code placement alone can produce a measurable ~6% difference even with identical arithmetic.

Checking both:

**[14]** Each new slowdown has an identifiable cause in the variant data:
- **GCC VRR D|P (and P|D) same-center float nprim=10:** already 0.76× with only round 2's operation-count changes (`ng_alg`), and 0.84× in round 1. The cause is the loop structure the generator has used since round 1 for these small unrolled bodies, not the recurrences or the statement order. Clang doesn't show it (1.02×).
- **GCC VRR G|F same-center double nprim=2:** 0.97× with the original order, 0.90× with the register-pressure order. With clang the same order makes it 1.13× faster.
- **Clang VRR D|D same-center float nprim=10:** 0.86× untiled vs 0.79× tiled, so tiling costs a little here.
- **S|S:** GCC same-center float nprim=10 is 0.96 ± 0.01 with identical arithmetic. Code structure and placement alone shift small kernels by a few percent, systematically.

Computing two more comparisons for the text: the 3- vs 5-repeat run, and what happened to the clang I|S case.

**[15]** Now updating the text that depends on the new slowdown list:

**[16]** Making 5 repeats the default in `sweep.py` and updating the README's methodology to match:

**[17]** Two problems in the proofread:
- **Throughput table:** the GCC VRR G|G double nprim=1 row shows 28% of peak because one of its 5 layouts was 2.7× slower, which inflates the mean. Throughput is better computed from the median, and the "40–50%" in the text should come from the table too.
- **Precision paragraph:** a file reference ended up in the wrong sentence.

Fixing both:

**[18]** Throughput now comes from medians, and the text gives the range from the table (37–51%). Rebuilding everything:

**[19]** Everything is rebuilt with no unfilled values. Saving the 5-repeat default to my notes:

**[20]** I reran the full benchmark with 5 repeats per timing, each with its own code/data layout, and every table and number in the report and READMEs now comes from that run. The results hold: group averages moved by at most 0.07 compared with the 3-repeat run. I didn't change the generator, and nothing is committed yet.

**Results with 5 repeats** (speedup over your original, range over double/float and 1, 2 or 10 primitives; S|S excluded):

| | GCC | clang |
|---|---|---|
| all 144 kernels | 1.45–1.79× | 1.51–1.83× |
| the 80 with LA ≥ LB | 1.51–1.85× | 1.58–1.88× |
| different-center VRR | 2.33–2.51× | 2.16–2.33× |
| different-center HRR | 1.57–1.93× | 1.72–2.16× |

**Error bars:** the median spread is now 3.0% (GCC) and 4.4% (clang), up from 2.4% and 3.6%. That is expected: 3 repeats sample too few layouts and underestimate the true spread, so the 5-repeat values are the more honest ones. Using the median of the 5 repeats instead of the mean changes the group averages by at most 0.04.

**Kernels significantly slower than your original:** 6 with GCC and 3 with clang (5 with LA ≥ LB in total), all same-center kernels with an unrolled body. The list changed at the edges:
- **No longer flagged:** clang VRR I|S same-center, as expected since it was noise (now 0.80 ± 0.19), and GCC F|F same-center.
- **Newly flagged:** a few kernels that were just short of the cutoff before.

The variant data points to three causes:
- **Statement order:** GCC VRR G|F same-center double nprim=2 is 0.90× with the register-pressure order and 0.97× with the original order. With clang the same order makes it 1.13× faster.
- **Loop structure, GCC only:** small same-center kernels at float nprim=10, e.g. D|P at 0.76×. The cause is the templated per-primitive loop introduced in round 1 (round 1 already had 0.84×), not the round 2 recurrences. Clang doesn't show this.
- **Tiling, one case:** clang VRR D|D same-center float nprim=10 is 0.86× untiled and 0.79× tiled.

Each of these costs under 2 µs per call except G|F same-center (about 1 µs extra on 9 µs), but they are real. The loop-structure one is the most likely to be fixable if you want me to look into it.

**Two corrections that came out of this:**
- **Throughput:** now computed from median times, because one layout outlier had pulled a row down to 28%. The large kernels reach 37–51% of peak; the text had said 40–50%.
- **S|S:** with 5 repeats, S|S shows that code structure alone can shift a small kernel by a few percent, systematically (GCC S|S same-center float nprim=10: 0.96 ± 0.01). The report now describes S|S that way instead of as a pure null test.

`bench/sweep.py` now defaults to 5 repeats. The earlier 3-repeat data is kept in `bench/results/zen5/three_repeats/`. The report's appendix now runs through your seven prompts.

Do you want me to commit and push these changes?

### Prompt 8 (2026-12-01 20:12:05 UTC)

> Yes please!

#### Console output for prompt 8

**[1]** I'll first extend the report's appendix with the end of the previous turn and this prompt, so the committed record is complete up to the commit. Then I'll commit and push.

**[2]** The log has the end of the previous turn. Checking it against my notes turned up one error: an entry I had written into the appendix ahead of time ("Rebuilding the README results section…") was never actually printed. I'm replacing it with the message that really appeared there, then adding this prompt:

**[3]** Rebuilding the report with the complete appendix, then committing and pushing:
