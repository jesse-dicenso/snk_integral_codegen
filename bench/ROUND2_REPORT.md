# Round 2 of agentic optimizations: report

> **Experimental.** Everything described here lives on the `experimental/codegen-optimizations`
> branch and may be rewritten, squashed or dropped before anything is merged into `main`. Validate
> the generated kernels in the host code before using them in production.

* **What:** the second round of optimizations of the SNK integral code generator made by an AI
  coding agent (Claude Code, model Claude Opus 5.5), at the request of and directed by the
  repository owner. Round 1 is commit `6443db9`; the original generator is `f15df00` (`main`).
* **Date:** 2026-11-30 to 2026-12-01.
* **Machine:** AMD Ryzen Threadripper 9960X (Zen 5), boost off (4.2 GHz); GCC 15.2.1 and clang 22.1.8.
* **Scope:** all 146 VRR / HRR kernels with LA + LB <= 8 (same and different center, both shell
  orders), float and double, nprim = 1, 2, 10.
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
  mean of 3 timings of 128,000 grid points each, GCC with the paper's flags):
  different-center VRR **2.29-2.44x**, different-center HRR **1.58-1.98x**, same-center VRR
  1.01-1.66x, same-center HRR 1.08-1.29x; all 146 kernels **1.45-1.81x** (round 1: 1.11-1.23x).
  clang: all kernels 1.53-1.83x. Restricted to the 82 kernels with LA >= LB that the host code uses:
  1.50-1.85x (GCC), 1.58-1.88x (clang). The gains grow with L: different-center VRR at
  LA + LB = 8 is 4.2-4.6x faster (GCC), individual kernels up to 8-9x (VRR I|D, H|F with GCC; 6-7x
  with clang). Section 5 has all group tables, section 7 every kernel.
* **Where the gains come from** (all hardware-agnostic): 2.6-4.6x fewer floating point operations
  for the large different-center kernels (per-step axis choice, Head-Gordon-Pople per primitive,
  cost-model selection between candidate formulations), L1-resident accumulation over primitives
  (grid tiling with compile-time trip counts), and a register-pressure-aware statement order where
  the body is large enough to spill.
* **Correctness:** `regress.py` passes all 630 checks with GCC and clang (35 kernels incl. multishells
  x float / double x 9 generator settings, against the original generator); every kernel was
  checked against a long double reference on random and physically consistent inputs; no kernel is
  more than 10x less accurate than the original in any configuration, and the worst errors are at
  the original's level (GCC: 2.2e-14 double, 6.7e-6 float, both in HRR kernels with LA < LB, which
  the host code does not use). All 146 generated kernels compile warning-free with `-Wall -Werror`
  (GCC and clang). Round 1 was re-checked and is correct.
* **Hardware-specific inputs** are feasible, and the cheap ones are done (compile-time tile-size
  macros, the `greedy_min_live` register threshold), but one hardware-agnostic default came within
  5-8% (geometric mean) of the best per-kernel configuration on both AVX-512 and AVX2. Per-machine
  tuning, if wanted, should be empirical (section 6).
* **Weak spots:** 4 (GCC) and 4 (clang) of the 876 kernel x precision x nprim cases are
  significantly slower than the original (speedup + 2 sd < 0.95), 0.76-0.90x, all same-center
  kernels with an unrolled body, 0.2-17 us per call; only 1 (GCC) and 2 (clang) of them have
  LA >= LB.

## 2. Are the kernels optimal?

Not in a provable sense, and not for every single kernel, but I believe round 2 has reached the
point of diminishing returns for hardware-agnostic changes within this generator's design and the
kernels' interface:

* **Arithmetic.** The operation counts of the large different-center kernels are down 2.6-4.6x from
  the original (VRR G|G 15773 -> 3437 per primitive and grid point), and the generator already
  chooses per kernel between several recurrence formulations by operation count. The large kernels
  now execute **40-50% of the machine's arithmetic peak** (2 FMAs per cycle; operations counted as
  in `opcount.py`, an FMA as two), see the table below. The rest of the time goes to loads and
  stores that the computation needs anyway: the inputs, hundreds of outputs per grid point, and
  some spilling. A further large step would need fewer operations, i.e. a different integral
  algorithm, which is outside the scope of an Obara-Saika / Head-Gordon-Pople generator.
* **Memory traffic.** Accumulation over primitives now happens in an L1-resident tile. Same-center
  kernels at small nprim do little arithmetic per output and are limited by writing their outputs
  (e.g. VRR G|G same-center double, nprim = 1: 9% of peak, the same time as the original); that is
  fixed by the interface (one output array per primitive pair, written once per call).
* **Instruction order** is the last knob, and the one where the measurements stopped improving: the
  last change of this round (section 3.3, item 8) changed the averages by -1% to +3%; alternatives
  differ by a few percent on average, and individual small same-center kernels move by +-10-20% with the
  compiler and nprim in a way no simple rule captured. These account for all the remaining
  significant slowdowns.

What could still give more needs either hardware-specific tuning or an interface change:

1. **Per-kernel, per-machine tuning by measurement** (method, statement order, tile size): 5-8% on
   average and up to ~1.5x for individual kernels in the AVX-512 / AVX2 experiment (section 6).
2. **Interface changes:** e.g. padded output strides (cache-set conflicts), letting the kernel
   consume or contract its integrals instead of storing all of them (the store-bound same-center
   kernels), or computing the Boys values inside the kernel (the input stream at nprim = 10).

Achieved throughput (round 2, 128,000 grid points; peak = 2 FMAs x 2 operations x SIMD lanes x
4.2 GHz = 134 G operations/s in double, 269 in float):

| kernel | precision | nprim | operations per grid point | GCC: G op/s (% of peak) | clang: G op/s (% of peak) |
| --- | --- | --- | --- | --- | --- |
| VRR_G_G | double | 1 | 3437 x 1 | 51 (38%) | 63 (47%) |
| VRR_G_G | float | 1 | 3437 x 1 | 112 (42%) | 121 (45%) |
| VRR_G_G | float | 10 | 3437 x 10 | 130 (48%) | 121 (45%) |
| VRR_H_F | float | 10 | 2792 x 10 | 138 (51%) | 121 (45%) |
| VRR_F_F | double | 1 | 1302 x 1 | 58 (43%) | 58 (43%) |
| HRR_G_G | double | 10 | 1555 x 10 + 1894 | 54 (40%) | 54 (40%) |
| HRR_G_G | float | 10 | 1555 x 10 + 1894 | 122 (45%) | 117 (43%) |
| HRR_H_F | double | 10 | 1537 x 10 + 1272 | 53 (40%) | 54 (40%) |
| VRR_G_G_SAMECENTER | double | 1 | 805 x 1 | 12 (9%) | 11 (8%) |
| VRR_G_G_SAMECENTER | double | 10 | 805 x 10 | 33 (25%) | 30 (22%) |
| VRR_K_S_SAMECENTER | float | 1 | 699 x 1 | 195 (73%) | 234 (87%) |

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
  128,000 grid points in 128-point sub-batches with 3 repeats, and a separate one-batch accuracy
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
* **Repeats and layouts.** The timing is repeated 3 times, each in a separate run of a separately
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
| VRR | 1.49 → **2.39** | 1.50 → **2.31** | 1.42 → **2.29** | 1.67 → **2.44** | 1.60 → **2.38** | 1.49 → **2.37** |
| VRR same-center | 1.01 → **1.06** | 1.00 → **1.01** | 0.99 → **1.66** | 1.06 → **1.10** | 1.00 → **1.04** | 0.97 → **1.25** |
| HRR | 1.05 → **1.58** | 1.04 → **1.62** | 1.01 → **1.98** | 1.15 → **1.67** | 1.12 → **1.67** | 1.03 → **1.74** |
| HRR same-center | 1.01 → **1.08** | 0.99 → **1.11** | 0.97 → **1.29** | 1.02 → **1.10** | 1.01 → **1.14** | 0.96 → **1.16** |
| all | 1.15 → **1.48** | 1.14 → **1.45** | 1.11 → **1.81** | 1.23 → **1.52** | 1.18 → **1.50** | 1.12 → **1.60** |

clang 22.1.8:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.55 → **2.29** | 1.49 → **2.15** | 1.36 → **2.21** | 1.59 → **2.25** | 1.53 → **2.17** | 1.46 → **2.31** |
| VRR same-center | 1.01 → **1.10** | 1.01 → **1.10** | 1.00 → **1.63** | 1.02 → **1.10** | 1.00 → **1.09** | 1.01 → **1.33** |
| HRR | 1.18 → **1.76** | 1.23 → **1.94** | 1.18 → **2.18** | 1.26 → **1.82** | 1.28 → **1.96** | 1.25 → **2.10** |
| HRR same-center | 1.01 → **1.19** | 1.02 → **1.24** | 1.03 → **1.38** | 1.00 → **1.23** | 0.99 → **1.29** | 0.95 → **1.32** |
| all | 1.18 → **1.53** | 1.18 → **1.54** | 1.14 → **1.83** | 1.21 → **1.54** | 1.19 → **1.56** | 1.16 → **1.72** |

Same, with minimum and maximum over the kernels (round 2), GCC:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.39 [1.03 .. 9.35] | 2.31 [1.03 .. 8.62] | 2.29 [0.94 .. 8.82] | 2.44 [0.99 .. 8.36] | 2.38 [1.03 .. 8.18] | 2.37 [0.97 .. 9.16] |
| VRR same-center | 1.06 [0.91 .. 1.53] | 1.01 [0.82 .. 1.42] | 1.66 [0.98 .. 3.51] | 1.10 [0.92 .. 1.54] | 1.04 [0.92 .. 1.45] | 1.25 [0.80 .. 2.09] |
| HRR | 1.58 [1.06 .. 2.23] | 1.62 [1.08 .. 2.20] | 1.98 [1.10 .. 2.61] | 1.67 [1.10 .. 3.05] | 1.67 [1.09 .. 2.53] | 1.74 [0.94 .. 2.46] |
| HRR same-center | 1.08 [0.87 .. 1.29] | 1.11 [0.93 .. 1.25] | 1.29 [1.09 .. 1.57] | 1.10 [0.86 .. 1.52] | 1.14 [0.85 .. 1.49] | 1.16 [0.95 .. 1.40] |
| all | 1.48 [0.87 .. 9.35] | 1.45 [0.82 .. 8.62] | 1.81 [0.94 .. 8.82] | 1.52 [0.86 .. 8.36] | 1.50 [0.85 .. 8.18] | 1.60 [0.80 .. 9.16] |

clang:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.29 [1.02 .. 6.39] | 2.15 [1.01 .. 5.84] | 2.21 [0.96 .. 6.03] | 2.25 [1.03 .. 6.05] | 2.17 [1.04 .. 5.85] | 2.31 [1.02 .. 6.72] |
| VRR same-center | 1.10 [0.89 .. 2.13] | 1.10 [0.90 .. 1.92] | 1.63 [0.96 .. 3.13] | 1.10 [0.76 .. 2.42] | 1.09 [0.89 .. 2.21] | 1.33 [0.88 .. 2.02] |
| HRR | 1.76 [1.31 .. 2.30] | 1.94 [1.31 .. 2.40] | 2.18 [1.05 .. 2.81] | 1.82 [1.20 .. 2.60] | 1.96 [1.14 .. 2.54] | 2.10 [0.94 .. 3.13] |
| HRR same-center | 1.19 [0.99 .. 1.63] | 1.24 [1.06 .. 1.55] | 1.38 [0.85 .. 1.98] | 1.23 [1.02 .. 1.59] | 1.29 [1.07 .. 1.73] | 1.32 [0.99 .. 1.82] |
| all | 1.53 [0.89 .. 6.39] | 1.54 [0.90 .. 5.84] | 1.83 [0.85 .. 6.03] | 1.54 [0.76 .. 6.05] | 1.56 [0.89 .. 5.85] | 1.72 [0.88 .. 6.72] |

Only the 82 kernels with LA >= LB (the ones the host code uses), GCC:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.56 → **2.70** | 1.59 → **2.59** | 1.48 → **2.53** | 1.73 → **2.76** | 1.69 → **2.68** | 1.58 → **2.66** |
| VRR same-center | 1.00 → **1.06** | 1.00 → **1.02** | 0.99 → **1.65** | 1.06 → **1.09** | 1.00 → **1.04** | 0.97 → **1.25** |
| HRR | 1.06 → **1.54** | 1.06 → **1.60** | 1.01 → **1.95** | 1.15 → **1.69** | 1.13 → **1.69** | 1.04 → **1.72** |
| HRR same-center | 1.00 → **1.07** | 0.99 → **1.10** | 0.97 → **1.30** | 1.03 → **1.10** | 1.01 → **1.13** | 0.96 → **1.15** |
| all | 1.16 → **1.52** | 1.16 → **1.50** | 1.12 → **1.85** | 1.24 → **1.58** | 1.20 → **1.55** | 1.14 → **1.65** |

clang:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.68 → **2.63** | 1.60 → **2.46** | 1.44 → **2.46** | 1.72 → **2.59** | 1.65 → **2.47** | 1.55 → **2.58** |
| VRR same-center | 1.00 → **1.09** | 1.01 → **1.10** | 1.00 → **1.61** | 1.01 → **1.09** | 0.99 → **1.08** | 1.01 → **1.31** |
| HRR | 1.18 → **1.72** | 1.23 → **1.93** | 1.19 → **2.14** | 1.27 → **1.81** | 1.30 → **1.95** | 1.26 → **2.05** |
| HRR same-center | 1.01 → **1.19** | 1.01 → **1.23** | 1.03 → **1.37** | 1.01 → **1.23** | 0.99 → **1.29** | 0.95 → **1.31** |
| all | 1.21 → **1.58** | 1.21 → **1.60** | 1.16 → **1.88** | 1.24 → **1.60** | 1.22 → **1.62** | 1.19 → **1.76** |

### 5.2 By LA + LB

Round 2 vs original, geometric mean over the kernels with that LA + LB. GCC:

| kernels | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.08 | 1.03 | 1.10 | 1.29 | 1.84 | 2.15 | 2.53 | 3.48 | 4.57 |
| VRR | double n=2 | 1.03 | 1.07 | 1.09 | 1.27 | 1.79 | 2.06 | 2.43 | 3.43 | 4.19 |
| VRR | double n=10 | 1.04 | 0.98 | 1.04 | 1.09 | 1.80 | 2.29 | 2.51 | 3.10 | 4.47 |
| VRR | float n=1 | 1.06 | 1.06 | 1.10 | 1.26 | 1.79 | 2.19 | 2.66 | 3.68 | 4.64 |
| VRR | float n=2 | 1.05 | 1.07 | 1.09 | 1.25 | 1.74 | 2.14 | 2.61 | 3.67 | 4.33 |
| VRR | float n=10 | 0.97 | 1.22 | 1.14 | 1.11 | 1.68 | 2.14 | 2.61 | 3.60 | 4.48 |
| VRR same-center | double n=1 | 1.06 | 0.98 | 1.01 | 1.17 | 1.03 | 1.04 | 1.02 | 1.07 | 1.12 |
| VRR same-center | double n=2 | 1.00 | 0.99 | 1.00 | 1.02 | 1.07 | 0.98 | 0.98 | 0.99 | 1.06 |
| VRR same-center | double n=10 | 1.13 | 1.00 | 1.03 | 1.07 | 1.12 | 1.58 | 1.97 | 2.34 | 2.26 |
| VRR same-center | float n=1 | 1.06 | 1.05 | 1.07 | 1.10 | 1.02 | 1.08 | 1.10 | 1.16 | 1.13 |
| VRR same-center | float n=2 | 0.99 | 1.00 | 1.03 | 0.99 | 1.06 | 0.99 | 1.04 | 1.07 | 1.10 |
| VRR same-center | float n=10 | 1.00 | 1.12 | 1.09 | 0.90 | 0.95 | 1.15 | 1.27 | 1.55 | 1.61 |
| HRR | double n=1 |  |  | 1.06 | 1.13 | 1.52 | 1.46 | 1.45 | 1.76 | 1.89 |
| HRR | double n=2 |  |  | 1.08 | 1.14 | 1.64 | 1.54 | 1.58 | 1.80 | 1.82 |
| HRR | double n=10 |  |  | 1.16 | 1.14 | 1.49 | 2.16 | 2.30 | 2.11 | 2.32 |
| HRR | float n=1 |  |  | 1.10 | 1.14 | 1.40 | 1.51 | 1.55 | 1.88 | 2.15 |
| HRR | float n=2 |  |  | 1.09 | 1.12 | 1.49 | 1.60 | 1.71 | 1.81 | 1.95 |
| HRR | float n=10 |  |  | 1.08 | 0.98 | 1.29 | 1.66 | 1.88 | 1.98 | 2.18 |
| HRR same-center | double n=1 |  |  | 0.95 | 1.24 | 1.11 | 1.09 | 1.02 | 1.12 | 1.04 |
| HRR same-center | double n=2 |  |  | 0.98 | 1.24 | 1.13 | 1.14 | 1.03 | 1.15 | 1.09 |
| HRR same-center | double n=10 |  |  | 1.11 | 1.16 | 1.24 | 1.15 | 1.27 | 1.35 | 1.45 |
| HRR same-center | float n=1 |  |  | 0.90 | 0.94 | 1.04 | 1.06 | 1.10 | 1.08 | 1.28 |
| HRR same-center | float n=2 |  |  | 0.85 | 1.10 | 1.07 | 1.13 | 1.08 | 1.11 | 1.32 |
| HRR same-center | float n=10 |  |  | 0.96 | 1.29 | 1.10 | 1.01 | 1.05 | 1.15 | 1.36 |

clang:

| kernels | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.06 | 1.05 | 1.11 | 1.59 | 2.16 | 2.20 | 2.38 | 2.96 | 3.61 |
| VRR | double n=2 | 1.04 | 1.09 | 1.09 | 1.47 | 2.09 | 2.15 | 2.22 | 2.71 | 3.26 |
| VRR | double n=10 | 1.24 | 0.98 | 1.11 | 1.24 | 1.98 | 2.44 | 2.47 | 2.84 | 3.36 |
| VRR | float n=1 | 1.03 | 1.12 | 1.13 | 1.46 | 2.04 | 2.25 | 2.30 | 2.99 | 3.48 |
| VRR | float n=2 | 1.04 | 1.09 | 1.06 | 1.38 | 1.94 | 2.21 | 2.29 | 2.89 | 3.33 |
| VRR | float n=10 | 1.02 | 1.25 | 1.16 | 1.30 | 1.95 | 2.49 | 2.60 | 2.97 | 3.57 |
| VRR same-center | double n=1 | 1.06 | 1.01 | 1.00 | 0.98 | 1.05 | 1.05 | 1.03 | 1.20 | 1.28 |
| VRR same-center | double n=2 | 1.01 | 1.07 | 1.02 | 1.06 | 1.02 | 1.00 | 1.06 | 1.15 | 1.27 |
| VRR same-center | double n=10 | 1.29 | 1.06 | 1.02 | 1.07 | 1.06 | 1.57 | 1.98 | 2.11 | 2.28 |
| VRR same-center | float n=1 | 1.13 | 1.00 | 1.07 | 1.00 | 1.06 | 1.03 | 1.14 | 1.13 | 1.20 |
| VRR same-center | float n=2 | 1.04 | 0.99 | 1.03 | 0.98 | 0.99 | 0.95 | 1.20 | 1.10 | 1.28 |
| VRR same-center | float n=10 | 1.02 | 1.19 | 1.14 | 1.08 | 0.98 | 1.10 | 1.46 | 1.50 | 1.82 |
| HRR | double n=1 |  |  | 1.49 | 1.36 | 2.14 | 1.88 | 1.79 | 1.74 | 1.71 |
| HRR | double n=2 |  |  | 1.36 | 1.31 | 2.31 | 2.10 | 2.05 | 1.95 | 1.95 |
| HRR | double n=10 |  |  | 1.05 | 1.13 | 2.02 | 2.45 | 2.51 | 2.33 | 2.43 |
| HRR | float n=1 |  |  | 1.31 | 1.28 | 1.95 | 1.92 | 1.94 | 1.79 | 1.93 |
| HRR | float n=2 |  |  | 1.19 | 1.20 | 2.08 | 2.18 | 2.18 | 1.97 | 2.03 |
| HRR | float n=10 |  |  | 1.03 | 1.01 | 1.70 | 2.32 | 2.36 | 2.34 | 2.48 |
| HRR same-center | double n=1 |  |  | 0.99 | 1.61 | 1.41 | 1.09 | 1.08 | 1.15 | 1.22 |
| HRR same-center | double n=2 |  |  | 1.06 | 1.53 | 1.27 | 1.15 | 1.15 | 1.23 | 1.33 |
| HRR same-center | double n=10 |  |  | 0.85 | 1.18 | 1.17 | 1.12 | 1.32 | 1.51 | 1.79 |
| HRR same-center | float n=1 |  |  | 1.04 | 1.11 | 1.32 | 1.23 | 1.11 | 1.17 | 1.40 |
| HRR same-center | float n=2 |  |  | 1.10 | 1.18 | 1.24 | 1.22 | 1.13 | 1.27 | 1.58 |
| HRR same-center | float n=10 |  |  | 1.14 | 1.61 | 1.01 | 1.07 | 1.17 | 1.31 | 1.76 |

### 5.3 Where the gains come from

Geometric mean speedup over the original of each `sweep.py` variant, all 146 kernels (section 4 lists
the variants). GCC:

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| round 1 (`ng1`) | 1.15 | 1.14 | 1.11 | 1.23 | 1.18 | 1.12 |
| round 2 operation counts only (`ng_alg`) | 1.30 | 1.29 | 1.24 | 1.42 | 1.39 | 1.28 |
| + statement-order rule, untiled (`ng_untiled`) | 1.41 | 1.39 | 1.34 | 1.47 | 1.44 | 1.39 |
| tiled, greedy order everywhere (`ng_greedy`) | 1.45 | 1.43 | 1.83 | 1.50 | 1.47 | 1.59 |
| **round 2 default (`ng`)** | 1.48 | 1.45 | 1.81 | 1.52 | 1.50 | 1.60 |

clang:

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| round 1 (`ng1`) | 1.18 | 1.18 | 1.14 | 1.21 | 1.19 | 1.16 |
| round 2 operation counts only (`ng_alg`) | 1.28 | 1.31 | 1.28 | 1.38 | 1.37 | 1.31 |
| + statement-order rule, untiled (`ng_untiled`) | 1.43 | 1.44 | 1.42 | 1.47 | 1.48 | 1.45 |
| tiled, greedy order everywhere (`ng_greedy`) | 1.49 | 1.51 | 1.83 | 1.49 | 1.52 | 1.70 |
| **round 2 default (`ng`)** | 1.53 | 1.54 | 1.83 | 1.54 | 1.56 | 1.72 |

The new operation counts alone (`ng_alg`) give 1.24-1.42x (GCC) / 1.28-1.38x (clang); the
statement-order rule adds 3-12% without tiling (`ng_untiled`), and tiling adds most at nprim = 10 and
for the HRR kernels.

### 5.4 The statement-order threshold

`ng` (default: greedy order only above 32 live values) vs `ng_greedy` (greedy order everywhere), same
run: time of `ng_greedy` / time of `ng` (> 1: the threshold is faster). GCC:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | **1.01** | **1.01** | **0.96** | **1.02** | **1.02** | **0.99** |
| VRR same-center | **1.06** | **1.04** | **0.98** | **1.05** | **1.04** | **1.01** |
| HRR | **0.99** | **0.99** | **1.00** | **0.99** | **0.99** | **1.01** |
| HRR same-center | **1.00** | **1.00** | **1.01** | **0.99** | **0.99** | **1.02** |
| all | **1.02** | **1.02** | **0.99** | **1.02** | **1.02** | **1.01** |

clang:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | **1.02** | **1.02** | **0.99** | **1.02** | **1.03** | **1.02** |
| VRR same-center | **1.08** | **1.05** | **1.01** | **1.08** | **1.05** | **1.01** |
| HRR | **1.00** | **1.00** | **1.01** | **1.00** | **0.99** | **1.00** |
| HRR same-center | **1.00** | **1.01** | **1.01** | **1.01** | **1.01** | **1.01** |
| all | **1.03** | **1.02** | **1.00** | **1.03** | **1.02** | **1.01** |

Against the intermediate rule (greedy for DAG / HGP bodies and in the tiled path, original order for
unrolled bodies in the untiled path), measured in a separate run of the same sweep
(`results/zen5/previous_rule/`), the all-kernel geometric means were 1.47 / 1.45 / 1.82 / 1.51 /
1.49 / 1.57 (GCC; double then float, nprim = 1 / 2 / 10) and 1.49 / 1.50 / 1.83 / 1.53 / 1.52 / 1.69
(clang), vs 1.48 / 1.45 / 1.81 / 1.52 / 1.50 / 1.60 and 1.53 / 1.54 / 1.83 / 1.54 / 1.56 / 1.72 now.
Its significant slowdowns were VRR P|P / S|D at nprim <= 2 with clang (0.87-0.94; now 1.23-1.24 /
1.01-1.08) and HRR P|P same-center float nprim = 2 with GCC (0.87 ± 0.02; now 0.85 ± 0.09, about
15-20 ns per call, about the same under both rules); the threshold rule has its own weak spots (5.6). For the LA >= LB
kernels the two rules are equal for GCC (within 2%) and the threshold rule is 1-4% faster for clang.

### 5.5 Precision of the timings

Median relative standard deviation over the 3 repeats: 2.4% (GCC), 3.6% (clang). Of the 5256
timings per compiler (146 kernels x 6 configurations x 6 variants), 7.8% (GCC) / 10.7% (clang) vary
by more than 10% and 1.1% / 1.3% by more than 20%. These are almost always two agreeing repeats and
one 2-3x slower one (e.g. round 2 VRR G|F double nprim = 10: 35.8, 34.9, 93.5 ms), i.e. an unlucky
code / data layout in that run, not clock noise (each timing lasts 1 ms to 0.6 s). The group
geometric means computed from the median of the 3 repeats instead of the mean differ by at most
0.06 (GCC, VRR double nprim = 10, from two such outliers) and 0.03 (clang)
(`results/zen5/summary_*_median.md`). In the per-kernel tables, a large standard deviation usually
means one such repeat.

### 5.6 Kernels slower than the original

Of the 876 kernel x precision x nprim cases, 90% (GCC) / 93% (clang) are at least as fast as the
original (point estimates). Significantly slower (speedup + 2 sd < 0.95):

| compiler | kernel | precision | nprim | speedup ± sd | original, per call | LA >= LB |
| --- | --- | --- | --- | --- | --- | --- |
| gcc | VRR_F_F_SAMECENTER | double | 2 | 0.90 ± 0.01 | 5.02 µs | yes |
| gcc | VRR_D_H_SAMECENTER | double | 2 | 0.82 ± 0.02 | 6.95 µs | no |
| gcc | VRR_F_H_SAMECENTER | double | 2 | 0.86 ± 0.02 | 15.93 µs | no |
| gcc | HRR_F_G_SAMECENTER | float | 1 | 0.86 ± 0.02 | 1.15 µs | no |
| clang | VRR_I_S_SAMECENTER | float | 1 | 0.76 ± 0.07 | 0.21 µs | yes |
| clang | VRR_F_H_SAMECENTER | double | 1 | 0.89 ± 0.02 | 8.43 µs | no |
| clang | VRR_F_H_SAMECENTER | double | 2 | 0.90 ± 0.02 | 16.73 µs | no |
| clang | HRR_P_P_SAMECENTER | double | 10 | 0.85 ± 0.05 | 1.88 µs | yes |

All are same-center kernels with an unrolled + CSE body, where the statement order changes the
speed by +-10-20% depending on kernel, compiler and nprim (section 2). The smallest kernels hardly
change (LA + LB <= 2: about 1.05x on average).

### 5.7 Accuracy

Max |error| / max |reference| over all integrals and grid points of one 128-point batch, worst over
all 146 kernels and nprim = 1, 2, 10 (the kernel in parentheses). GCC:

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
  float 2.55 vs 2.37 now), because the 128,000-point inputs stream from memory, which adds the same
  time to every variant. That run used an earlier round 2 (greedy order everywhere, tiles for every
  VRR call with nprim >= 3).
* **Round 1 on this machine:** 1.11-1.23x over all kernels (GCC), 1.14-1.21x (clang); different-center
  VRR 1.42-1.67x. On the Apple M4 Pro (older single-layout harness) it had measured VRR 1.6-3.0x,
  HRR 1.3-1.7x.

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
standard deviation over 3 repeats; "×" columns are speedups over the original (± sd for round 1 and
round 2). The ablation columns are the `sweep.py` variants of section 4 (`ng_alg`, `ng_untiled`,
`ng_greedy`). Errors are max |error| / max |reference| on one batch, random / physical inputs. Kernel
names are those of the generated functions (`VRR_F_D` = VRR F|D; `_SAMECENTER` = same-center). The
same data, with every variant's mean ± sd, is in `results/zen5/summary_{gcc,clang}.md`; the raw
timings (every repeat) in `results/zen5/sweep_{gcc,clang}.tsv.gz`.

### 7.1 GCC 15.2.1

#### GCC 15.2.1, double, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 8.8 ± 0.8 | 9.1 ± 0.7 | 8.2 ± 0.2 | 0.96 ± 0.11 | **1.08** ± 0.10 | 0.95 | 1.01 | 1.06 | 0.0e+00 / 0.0e+00 | 0.0e+00 / 0.0e+00 |
| VRR_P_S | 51.2 ± 5.1 | 49.3 ± 2.3 | 49.3 ± 3.3 | 1.04 ± 0.11 | **1.04** ± 0.12 | 1.05 | 1.00 | 0.99 | 1.2e-16 / 8.3e-17 | 1.2e-16 / 8.3e-17 |
| VRR_S_P | 48.1 ± 5.0 | 46.7 ± 3.5 | 46.7 ± 3.7 | 1.03 ± 0.13 | **1.03** ± 0.14 | 1.03 | 0.95 | 0.99 | 9.6e-17 / 1.6e-16 | 9.6e-17 / 1.6e-16 |
| VRR_D_S | 68.3 ± 6.9 | 64.6 ± 7.5 | 65.6 ± 9.4 | 1.06 ± 0.16 | **1.04** ± 0.18 | 1.03 | 1.03 | 0.98 | 1.1e-16 / 1.5e-16 | 9.6e-17 / 1.6e-16 |
| VRR_P_P | 94.8 ± 2.8 | 75.0 ± 5.5 | 78.5 ± 7.8 | 1.26 ± 0.10 | **1.21** ± 0.13 | 1.21 | 1.18 | 1.12 | 1.1e-16 / 1.6e-16 | 1.1e-16 / 1.6e-16 |
| VRR_S_D | 64.6 ± 9.2 | 67.1 ± 7.8 | 61.2 ± 7.7 | 0.96 ± 0.18 | **1.05** ± 0.20 | 1.07 | 1.03 | 0.97 | 1.9e-16 / 2.7e-16 | 1.9e-16 / 2.7e-16 |
| VRR_D_P | 289.7 ± 3.7 | 214.3 ± 24.4 | 190.7 ± 8.8 | 1.35 ± 0.15 | **1.52** ± 0.07 | 1.50 | 1.50 | 1.56 | 1.1e-16 / 1.8e-16 | 1.1e-16 / 3.0e-16 |
| VRR_F_S | 156.6 ± 8.7 | 158.9 ± 8.8 | 138.7 ± 7.8 | 0.99 ± 0.08 | **1.13** ± 0.09 | 1.13 | 1.13 | 1.12 | 1.1e-16 / 1.8e-16 | 1.0e-16 / 1.3e-16 |
| VRR_P_D | 299.1 ± 26.6 | 218.0 ± 27.0 | 209.6 ± 9.1 | 1.37 ± 0.21 | **1.43** ± 0.14 | 1.41 | 1.44 | 1.42 | 1.4e-16 / 3.0e-16 | 1.1e-16 / 3.6e-16 |
| VRR_S_F | 151.7 ± 1.9 | 157.7 ± 3.8 | 133.6 ± 1.2 | 0.96 ± 0.03 | **1.14** ± 0.02 | 1.13 | 1.14 | 1.14 | 1.0e-16 / 3.7e-16 | 1.2e-16 / 3.7e-16 |
| VRR_D_D | 1280.3 ± 152.9 | 845.9 ± 14.4 | 491.2 ± 4.5 | 1.51 ± 0.18 | **2.61** ± 0.31 | 2.26 | 2.59 | 2.58 | 2.4e-16 / 3.1e-16 | 1.6e-16 / 2.5e-16 |
| VRR_F_P | 974.1 ± 64.2 | 467.2 ± 3.2 | 367.2 ± 3.3 | 2.09 ± 0.14 | **2.65** ± 0.18 | 2.47 | 2.64 | 2.64 | 1.5e-16 / 2.0e-16 | 1.2e-16 / 1.9e-16 |
| VRR_G_S | 345.4 ± 3.3 | 365.5 ± 3.5 | 282.8 ± 15.3 | 0.95 ± 0.01 | **1.22** ± 0.07 | 1.26 | 1.26 | 1.24 | 1.4e-16 / 1.7e-16 | 1.4e-16 / 1.4e-16 |
| VRR_P_F | 874.8 ± 76.7 | 467.8 ± 3.7 | 423.4 ± 15.3 | 1.87 ± 0.16 | **2.07** ± 0.20 | 1.96 | 2.04 | 2.07 | 2.1e-16 / 3.2e-16 | 1.8e-16 / 4.9e-16 |
| VRR_S_G | 348.6 ± 9.5 | 369.5 ± 13.1 | 285.6 ± 20.3 | 0.94 ± 0.04 | **1.22** ± 0.09 | 1.22 | 1.22 | 1.17 | 1.4e-16 / 4.1e-16 | 1.4e-16 / 4.3e-16 |
| VRR_D_F | 3035.1 ± 159.9 | 2019.7 ± 12.3 | 1368.7 ± 31.4 | 1.50 ± 0.08 | **2.22** ± 0.13 | 1.76 | 2.15 | 2.22 | 1.9e-16 / 3.5e-16 | 2.9e-16 / 2.8e-16 |
| VRR_F_D | 3283.9 ± 176.5 | 2061.6 ± 26.1 | 1073.4 ± 19.7 | 1.59 ± 0.09 | **3.06** ± 0.17 | 2.11 | 2.94 | 3.05 | 2.3e-16 / 2.7e-16 | 1.7e-16 / 2.9e-16 |
| VRR_G_P | 2422.2 ± 76.7 | 1529.1 ± 679.5 | 687.1 ± 6.4 | 1.58 ± 0.71 | **3.53** ± 0.12 | 2.89 | 3.53 | 3.51 | 1.2e-16 / 3.1e-16 | 1.4e-16 / 1.9e-16 |
| VRR_H_S | 747.3 ± 8.0 | 749.3 ± 5.3 | 518.6 ± 5.2 | 1.00 ± 0.01 | **1.44** ± 0.02 | 1.44 | 1.43 | 1.45 | 1.4e-16 / 2.4e-16 | 1.4e-16 / 2.4e-16 |
| VRR_P_G | 2048.3 ± 37.8 | 1188.3 ± 44.3 | 1038.9 ± 22.8 | 1.72 ± 0.07 | **1.97** ± 0.06 | 1.96 | 1.96 | 1.97 | 4.0e-16 / 3.5e-16 | 1.7e-16 / 4.7e-16 |
| VRR_S_H | 761.4 ± 10.4 | 745.8 ± 10.4 | 520.7 ± 5.4 | 1.02 ± 0.02 | **1.46** ± 0.03 | 1.48 | 1.47 | 1.49 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 5.4e-16 |
| VRR_D_G | 6236.0 ± 92.9 | 4067.8 ± 15.3 | 3023.8 ± 21.7 | 1.53 ± 0.02 | **2.06** ± 0.03 | 1.75 | 2.06 | 2.05 | 1.4e-16 / 5.1e-16 | 1.4e-16 / 5.3e-16 |
| VRR_F_F | 8099.3 ± 343.5 | 5895.7 ± 217.5 | 2876.0 ± 20.7 | 1.37 ± 0.08 | **2.82** ± 0.12 | 2.07 | 2.81 | 2.80 | 1.5e-16 / 2.7e-16 | 1.3e-16 / 4.5e-16 |
| VRR_G_D | 7179.2 ± 269.4 | 4043.3 ± 22.2 | 2114.5 ± 18.3 | 1.78 ± 0.07 | **3.40** ± 0.13 | 2.28 | 3.36 | 3.42 | 1.2e-16 / 3.1e-16 | 1.5e-16 / 2.9e-16 |
| VRR_H_P | 5411.9 ± 138.0 | 2377.9 ± 26.7 | 1205.9 ± 44.9 | 2.28 ± 0.06 | **4.49** ± 0.20 | 2.84 | 4.39 | 4.48 | 1.6e-16 / 3.3e-16 | 1.7e-16 / 3.7e-16 |
| VRR_I_S | 1480.4 ± 19.9 | 1401.4 ± 9.8 | 817.6 ± 4.0 | 1.06 ± 0.02 | **1.81** ± 0.03 | 1.66 | 1.81 | 1.81 | 1.8e-16 / 2.1e-16 | 1.6e-16 / 4.0e-16 |
| VRR_P_H | 3976.3 ± 123.8 | 2493.3 ± 19.2 | 1729.4 ± 76.4 | 1.59 ± 0.05 | **2.30** ± 0.12 | 1.84 | 2.28 | 2.29 | 2.3e-16 / 3.3e-16 | 1.8e-16 / 5.2e-16 |
| VRR_S_I | 1480.6 ± 38.5 | 1388.5 ± 20.1 | 822.0 ± 8.2 | 1.07 ± 0.03 | **1.80** ± 0.05 | 1.67 | 1.81 | 1.80 | 1.4e-16 / 5.4e-16 | 1.4e-16 / 5.4e-16 |
| VRR_D_H | 13246.2 ± 212.1 | 6839.5 ± 52.1 | 5283.8 ± 79.8 | 1.94 ± 0.03 | **2.51** ± 0.06 | 2.00 | 2.50 | 2.51 | 2.6e-16 / 3.7e-16 | 2.6e-16 / 6.4e-16 |
| VRR_F_G | 20424.6 ± 174.9 | 11876.7 ± 183.9 | 5335.8 ± 77.6 | 1.72 ± 0.03 | **3.83** ± 0.06 | 2.84 | 3.77 | 3.82 | 2.2e-16 / 4.0e-16 | 3.3e-16 / 6.9e-16 |
| VRR_G_F | 23591.9 ± 73.2 | 11404.3 ± 668.3 | 4393.6 ± 22.9 | 2.07 ± 0.12 | **5.37** ± 0.03 | 3.35 | 5.23 | 5.40 | 3.1e-16 / 5.3e-16 | 3.4e-16 / 3.9e-16 |
| VRR_H_D | 19258.2 ± 320.6 | 6770.3 ± 243.7 | 3278.3 ± 17.7 | 2.84 ± 0.11 | **5.87** ± 0.10 | 3.71 | 5.90 | 5.88 | 2.5e-16 / 3.9e-16 | 3.1e-16 / 3.0e-16 |
| VRR_I_P | 12492.1 ± 110.0 | 4417.8 ± 20.1 | 2042.7 ± 63.1 | 2.83 ± 0.03 | **6.12** ± 0.20 | 3.69 | 6.19 | 6.11 | 2.0e-16 / 4.1e-16 | 1.7e-16 / 4.1e-16 |
| VRR_J_S | 2749.6 ± 57.5 | 2601.1 ± 103.5 | 1324.9 ± 16.6 | 1.06 ± 0.05 | **2.08** ± 0.05 | 1.84 | 2.08 | 2.07 | 1.2e-16 / 2.4e-16 | 1.6e-16 / 2.4e-16 |
| VRR_P_I | 6825.2 ± 126.0 | 4448.3 ± 24.4 | 2606.0 ± 61.9 | 1.53 ± 0.03 | **2.62** ± 0.08 | 1.85 | 2.62 | 2.63 | 1.5e-16 / 4.0e-16 | 1.5e-16 / 4.6e-16 |
| VRR_S_J | 2813.7 ± 70.4 | 2635.4 ± 38.2 | 1316.9 ± 10.5 | 1.07 ± 0.03 | **2.14** ± 0.06 | 1.87 | 2.14 | 2.15 | 1.5e-16 / 5.0e-16 | 1.5e-16 / 5.0e-16 |
| VRR_D_I | 26337.3 ± 367.9 | 11163.6 ± 249.0 | 6892.2 ± 100.8 | 2.36 ± 0.06 | **3.82** ± 0.08 | 2.64 | 3.76 | 3.23 | 1.9e-16 / 5.3e-16 | 1.9e-16 / 4.5e-16 |
| VRR_F_H | 38758.2 ± 129.5 | 19286.0 ± 120.3 | 10590.4 ± 69.1 | 2.01 ± 0.01 | **3.66** ± 0.03 | 3.12 | 2.53 | 3.65 | 2.1e-16 / 4.5e-16 | 2.1e-16 / 1.0e-15 |
| VRR_G_G | 47909.5 ± 104.6 | 28828.9 ± 406.4 | 8561.6 ± 247.2 | 1.66 ± 0.02 | **5.60** ± 0.16 | 4.00 | 5.94 | 5.36 | 1.9e-16 / 7.2e-16 | 2.8e-16 / 8.1e-16 |
| VRR_H_F | 44170.9 ± 42.9 | 19838.8 ± 235.9 | 6509.5 ± 78.3 | 2.23 ± 0.03 | **6.79** ± 0.08 | 4.06 | 4.33 | 6.91 | 2.3e-16 / 4.1e-16 | 3.5e-16 / 4.1e-16 |
| VRR_I_D | 42829.4 ± 9902.0 | 10869.2 ± 403.1 | 4580.7 ± 44.3 | 3.94 ± 0.92 | **9.35** ± 2.16 | 5.32 | 9.28 | 9.32 | 2.4e-16 / 6.2e-16 | 2.1e-16 / 4.6e-16 |
| VRR_J_P | 21092.0 ± 261.7 | 7367.3 ± 60.5 | 3001.9 ± 34.8 | 2.86 ± 0.04 | **7.03** ± 0.12 | 4.41 | 7.04 | 6.97 | 1.7e-16 / 2.6e-16 | 2.0e-16 / 5.1e-16 |
| VRR_K_S | 4925.5 ± 133.5 | 4551.0 ± 216.7 | 1931.8 ± 41.6 | 1.08 ± 0.06 | **2.55** ± 0.09 | 2.33 | 2.57 | 2.57 | 1.6e-16 / 3.6e-16 | 1.6e-16 / 3.6e-16 |
| VRR_P_J | 14302.3 ± 325.2 | 7033.7 ± 17.8 | 3722.3 ± 47.9 | 2.03 ± 0.05 | **3.84** ± 0.10 | 2.75 | 3.84 | 3.83 | 2.0e-16 / 3.9e-16 | 1.5e-16 / 4.4e-16 |
| VRR_S_K | 4920.6 ± 110.9 | 4383.7 ± 222.9 | 1918.4 ± 14.3 | 1.12 ± 0.06 | **2.56** ± 0.06 | 2.16 | 2.47 | 2.56 | 2.0e-16 / 4.6e-16 | 2.0e-16 / 4.6e-16 |
| VRR_S_S_SAMECENTER | 8.7 ± 0.7 | 9.1 ± 1.5 | 8.3 ± 0.7 | 0.96 ± 0.18 | **1.06** ± 0.12 | 0.94 | 1.02 | 1.07 | 0.0e+00 / 0.0e+00 | 0.0e+00 / 0.0e+00 |
| VRR_P_S_SAMECENTER | 44.8 ± 0.8 | 44.9 ± 1.0 | 45.5 ± 0.4 | 1.00 ± 0.03 | **0.99** ± 0.02 | 0.99 | 0.99 | 0.99 | 5.9e-17 / 6.9e-17 | 5.9e-17 / 6.9e-17 |
| VRR_S_P_SAMECENTER | 44.7 ± 0.8 | 45.1 ± 0.8 | 45.4 ± 0.6 | 0.99 ± 0.03 | **0.98** ± 0.02 | 1.00 | 1.00 | 0.98 | 5.9e-17 / 6.9e-17 | 5.9e-17 / 6.9e-17 |
| VRR_D_S_SAMECENTER | 65.8 ± 6.8 | 67.9 ± 1.8 | 67.5 ± 1.7 | 0.97 ± 0.10 | **0.97** ± 0.10 | 0.96 | 0.96 | 0.94 | 1.1e-16 / 9.5e-17 | 1.1e-16 / 9.5e-17 |
| VRR_P_P_SAMECENTER | 65.1 ± 7.4 | 65.2 ± 6.8 | 62.4 ± 6.2 | 1.00 ± 0.15 | **1.04** ± 0.16 | 0.98 | 1.00 | 0.79 | 1.1e-16 / 9.5e-17 | 1.1e-16 / 9.5e-17 |
| VRR_S_D_SAMECENTER | 66.3 ± 5.6 | 65.1 ± 6.8 | 65.0 ± 7.4 | 1.02 ± 0.14 | **1.02** ± 0.15 | 0.96 | 0.94 | 0.99 | 1.1e-16 / 9.5e-17 | 1.1e-16 / 9.5e-17 |
| VRR_D_P_SAMECENTER | 114.8 ± 14.2 | 102.7 ± 9.5 | 101.4 ± 9.2 | 1.12 ± 0.17 | **1.13** ± 0.17 | 1.12 | 1.13 | 1.04 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| VRR_F_S_SAMECENTER | 95.3 ± 2.5 | 79.4 ± 11.6 | 75.9 ± 9.9 | 1.20 ± 0.18 | **1.25** ± 0.17 | 1.18 | 1.20 | 1.01 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| VRR_P_D_SAMECENTER | 102.7 ± 15.0 | 98.6 ± 12.3 | 99.6 ± 9.8 | 1.04 ± 0.20 | **1.03** ± 0.18 | 1.01 | 1.02 | 0.82 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| VRR_S_F_SAMECENTER | 93.2 ± 5.9 | 82.3 ± 5.8 | 73.4 ± 11.0 | 1.13 ± 0.11 | **1.27** ± 0.21 | 1.23 | 1.22 | 1.03 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| VRR_D_D_SAMECENTER | 215.0 ± 16.6 | 208.5 ± 6.2 | 205.8 ± 13.4 | 1.03 ± 0.09 | **1.04** ± 0.11 | 1.06 | 1.05 | 1.01 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_F_P_SAMECENTER | 174.8 ± 13.5 | 172.3 ± 16.1 | 170.0 ± 15.3 | 1.01 ± 0.12 | **1.03** ± 0.12 | 1.01 | 1.01 | 0.96 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_G_S_SAMECENTER | 109.0 ± 16.1 | 109.4 ± 10.7 | 104.2 ± 1.7 | 1.00 ± 0.18 | **1.05** ± 0.16 | 1.02 | 1.05 | 0.67 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_P_F_SAMECENTER | 165.3 ± 4.1 | 158.3 ± 6.1 | 167.2 ± 2.5 | 1.04 ± 0.05 | **0.99** ± 0.03 | 1.03 | 1.05 | 0.98 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_S_G_SAMECENTER | 105.9 ± 11.5 | 113.9 ± 14.2 | 103.0 ± 0.3 | 0.93 ± 0.15 | **1.03** ± 0.11 | 0.98 | 0.99 | 0.67 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| VRR_D_F_SAMECENTER | 980.2 ± 13.5 | 967.3 ± 8.7 | 945.3 ± 22.9 | 1.01 ± 0.02 | **1.04** ± 0.03 | 1.01 | 1.04 | 1.03 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_F_D_SAMECENTER | 959.2 ± 25.5 | 981.2 ± 21.1 | 950.8 ± 25.8 | 0.98 ± 0.03 | **1.01** ± 0.04 | 1.03 | 1.03 | 1.01 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_G_P_SAMECENTER | 371.5 ± 8.2 | 386.1 ± 15.8 | 377.6 ± 11.9 | 0.96 ± 0.04 | **0.98** ± 0.04 | 0.97 | 0.98 | 0.97 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_H_S_SAMECENTER | 208.6 ± 46.5 | 201.4 ± 22.5 | 189.6 ± 31.4 | 1.04 ± 0.26 | **1.10** ± 0.31 | 1.02 | 1.04 | 0.85 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_P_G_SAMECENTER | 386.1 ± 2.3 | 384.7 ± 17.0 | 386.6 ± 24.7 | 1.00 ± 0.04 | **1.00** ± 0.06 | 1.03 | 1.00 | 1.02 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_S_H_SAMECENTER | 200.4 ± 35.8 | 180.1 ± 34.6 | 175.0 ± 21.0 | 1.11 ± 0.29 | **1.15** ± 0.25 | 1.15 | 1.15 | 0.84 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| VRR_D_G_SAMECENTER | 2205.3 ± 132.4 | 2128.4 ± 25.9 | 2200.8 ± 49.3 | 1.04 ± 0.06 | **1.00** ± 0.06 | 1.04 | 1.00 | 0.99 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_F_F_SAMECENTER | 2532.5 ± 21.4 | 2582.1 ± 105.8 | 2704.7 ± 5.8 | 0.98 ± 0.04 | **0.94** ± 0.01 | 1.01 | 0.94 | 0.94 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_G_D_SAMECENTER | 2127.0 ± 18.1 | 2087.7 ± 28.8 | 2177.8 ± 37.3 | 1.02 ± 0.02 | **0.98** ± 0.02 | 0.99 | 0.96 | 0.97 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_H_P_SAMECENTER | 1154.1 ± 7.5 | 1145.8 ± 31.1 | 1102.4 ± 5.9 | 1.01 ± 0.03 | **1.05** ± 0.01 | 1.03 | 1.03 | 1.05 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_I_S_SAMECENTER | 358.6 ± 24.0 | 336.9 ± 5.4 | 330.7 ± 3.9 | 1.06 ± 0.07 | **1.08** ± 0.07 | 1.07 | 1.08 | 1.08 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_P_H_SAMECENTER | 1167.1 ± 28.7 | 1207.5 ± 148.9 | 1134.5 ± 4.7 | 0.97 ± 0.12 | **1.03** ± 0.03 | 1.01 | 1.04 | 1.04 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_S_I_SAMECENTER | 360.9 ± 22.1 | 358.9 ± 19.6 | 335.7 ± 3.8 | 1.01 ± 0.08 | **1.07** ± 0.07 | 0.94 | 1.08 | 1.07 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| VRR_D_H_SAMECENTER | 3789.9 ± 410.4 | 3687.6 ± 41.9 | 4094.7 ± 52.1 | 1.03 ± 0.11 | **0.93** ± 0.10 | 1.04 | 0.93 | 0.92 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_F_G_SAMECENTER | 4659.3 ± 25.2 | 4846.1 ± 551.8 | 4890.0 ± 108.4 | 0.96 ± 0.11 | **0.95** ± 0.02 | 0.96 | 0.95 | 0.95 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_G_F_SAMECENTER | 4527.0 ± 79.1 | 4788.4 ± 400.9 | 4861.3 ± 15.9 | 0.95 ± 0.08 | **0.93** ± 0.02 | 0.93 | 0.93 | 0.93 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_H_D_SAMECENTER | 3614.2 ± 62.5 | 3913.3 ± 496.3 | 3789.0 ± 88.0 | 0.92 ± 0.12 | **0.95** ± 0.03 | 1.02 | 0.96 | 0.95 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_I_P_SAMECENTER | 2043.2 ± 10.5 | 2036.2 ± 31.4 | 1829.7 ± 69.6 | 1.00 ± 0.02 | **1.12** ± 0.04 | 0.95 | 1.13 | 1.11 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_J_S_SAMECENTER | 887.8 ± 96.5 | 911.1 ± 78.7 | 667.6 ± 63.1 | 0.97 ± 0.14 | **1.33** ± 0.19 | 1.00 | 1.24 | 1.32 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| VRR_P_I_SAMECENTER | 2207.0 ± 310.3 | 2077.0 ± 106.4 | 2049.7 ± 19.1 | 1.06 ± 0.16 | **1.08** ± 0.15 | 1.05 | 1.08 | 1.07 | 1.8e-16 / 1.6e-16 | 1.5e-16 / 1.6e-16 |
| VRR_S_J_SAMECENTER | 885.0 ± 123.7 | 907.8 ± 74.1 | 664.4 ± 67.4 | 0.97 ± 0.16 | **1.33** ± 0.23 | 0.99 | 1.20 | 1.25 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| VRR_D_I_SAMECENTER | 5962.1 ± 13.8 | 5752.7 ± 33.1 | 6059.5 ± 76.3 | 1.04 ± 0.01 | **0.98** ± 0.01 | 1.01 | 0.96 | 0.98 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_F_H_SAMECENTER | 8002.7 ± 182.3 | 8220.3 ± 529.0 | 8818.6 ± 255.8 | 0.97 ± 0.07 | **0.91** ± 0.03 | 0.99 | 0.89 | 0.90 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_G_G_SAMECENTER | 8422.3 ± 191.5 | 8647.8 ± 112.1 | 8348.6 ± 97.3 | 0.97 ± 0.03 | **1.01** ± 0.03 | 0.98 | 1.01 | 1.01 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_H_F_SAMECENTER | 7935.2 ± 215.1 | 7940.1 ± 221.5 | 7601.5 ± 255.4 | 1.00 ± 0.04 | **1.04** ± 0.05 | 1.00 | 1.04 | 1.04 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_I_D_SAMECENTER | 6039.2 ± 135.4 | 6332.5 ± 499.2 | 5657.1 ± 132.2 | 0.95 ± 0.08 | **1.07** ± 0.03 | 1.00 | 1.07 | 1.06 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_J_P_SAMECENTER | 3534.7 ± 75.5 | 3635.8 ± 53.2 | 3247.6 ± 54.6 | 0.97 ± 0.03 | **1.09** ± 0.03 | 0.94 | 1.10 | 1.10 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_K_S_SAMECENTER | 1399.1 ± 10.7 | 1396.0 ± 46.6 | 911.8 ± 12.0 | 1.00 ± 0.03 | **1.53** ± 0.02 | 1.27 | 1.51 | 1.53 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 3.3e-16 |
| VRR_P_J_SAMECENTER | 3671.6 ± 252.6 | 3539.9 ± 121.1 | 3262.1 ± 33.3 | 1.04 ± 0.08 | **1.13** ± 0.08 | 1.06 | 1.12 | 1.12 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 4.3e-16 |
| VRR_S_K_SAMECENTER | 1381.5 ± 6.3 | 1379.6 ± 21.7 | 920.0 ± 19.7 | 1.00 ± 0.02 | **1.50** ± 0.03 | 1.30 | 1.50 | 1.50 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 3.3e-16 |
| HRR_P_P | 128.7 ± 8.6 | 118.6 ± 10.5 | 121.5 ± 6.7 | 1.08 ± 0.12 | **1.06** ± 0.09 | 1.06 | 1.09 | 1.08 | 1.1e-16 / 1.1e-16 | 1.1e-16 / 1.1e-16 |
| HRR_D_P | 286.5 ± 16.5 | 295.3 ± 18.2 | 248.3 ± 2.9 | 0.97 ± 0.08 | **1.15** ± 0.07 | 1.03 | 1.03 | 1.17 | 1.4e-16 / 3.0e-16 | 1.2e-16 / 3.0e-16 |
| HRR_P_D | 277.2 ± 1.9 | 272.2 ± 3.4 | 249.4 ± 0.8 | 1.02 ± 0.01 | **1.11** ± 0.01 | 1.05 | 1.05 | 1.12 | 1.0e-16 / 6.8e-16 | 1.8e-16 / 5.5e-16 |
| HRR_D_D | 1187.6 ± 6.2 | 898.6 ± 12.5 | 649.2 ± 16.6 | 1.32 ± 0.02 | **1.83** ± 0.05 | 1.47 | 1.38 | 1.83 | 2.0e-16 / 5.1e-16 | 2.0e-16 / 2.5e-16 |
| HRR_F_P | 720.9 ± 24.4 | 692.2 ± 7.4 | 509.8 ± 15.1 | 1.04 ± 0.04 | **1.41** ± 0.06 | 1.17 | 1.18 | 1.46 | 1.2e-16 / 1.8e-16 | 2.0e-16 / 1.6e-16 |
| HRR_P_F | 720.3 ± 29.7 | 704.6 ± 9.1 | 526.0 ± 8.9 | 1.02 ± 0.04 | **1.37** ± 0.06 | 1.17 | 1.16 | 1.44 | 2.1e-16 / 1.3e-15 | 2.1e-16 / 6.1e-16 |
| HRR_D_F | 2286.4 ± 110.6 | 2353.9 ± 40.3 | 1629.7 ± 82.4 | 0.97 ± 0.05 | **1.40** ± 0.10 | 1.10 | 1.09 | 1.40 | 2.1e-16 / 4.0e-15 | 1.9e-16 / 2.1e-15 |
| HRR_F_D | 2297.7 ± 122.6 | 2306.7 ± 42.0 | 1623.7 ± 66.2 | 1.00 ± 0.06 | **1.42** ± 0.10 | 1.14 | 1.12 | 1.40 | 1.7e-16 / 3.0e-16 | 1.7e-16 / 2.9e-16 |
| HRR_G_P | 1569.2 ± 56.0 | 1543.9 ± 5.3 | 1054.6 ± 58.1 | 1.02 ± 0.04 | **1.49** ± 0.10 | 1.28 | 1.27 | 1.51 | 1.6e-16 / 2.1e-16 | 1.4e-16 / 1.9e-16 |
| HRR_P_G | 1596.6 ± 30.2 | 1599.3 ± 37.7 | 1026.8 ± 11.0 | 1.00 ± 0.03 | **1.56** ± 0.03 | 1.23 | 1.26 | 1.56 | 2.4e-16 / 1.2e-15 | 1.7e-16 / 6.3e-16 |
| HRR_D_G | 4671.6 ± 14.4 | 4847.7 ± 82.3 | 3472.0 ± 51.4 | 0.96 ± 0.02 | **1.35** ± 0.02 | 1.06 | 1.24 | 1.35 | 1.7e-16 / 4.2e-15 | 2.4e-16 / 2.0e-15 |
| HRR_F_F | 5720.0 ± 194.2 | 6043.9 ± 19.8 | 4131.8 ± 72.1 | 0.95 ± 0.03 | **1.38** ± 0.05 | 0.97 | 1.17 | 1.40 | 1.3e-16 / 4.7e-16 | 1.3e-16 / 4.5e-16 |
| HRR_G_D | 4524.7 ± 56.3 | 4720.4 ± 98.5 | 3343.7 ± 71.1 | 0.96 ± 0.02 | **1.35** ± 0.03 | 1.08 | 1.26 | 1.35 | 1.5e-16 / 3.7e-16 | 1.5e-16 / 3.1e-16 |
| HRR_H_P | 2935.7 ± 70.0 | 2970.0 ± 14.4 | 1923.5 ± 60.3 | 0.99 ± 0.02 | **1.53** ± 0.06 | 1.25 | 1.31 | 1.52 | 2.0e-16 / 3.3e-16 | 1.7e-16 / 3.3e-16 |
| HRR_P_H | 3233.3 ± 72.2 | 3260.4 ± 139.3 | 1954.3 ± 110.1 | 0.99 ± 0.05 | **1.65** ± 0.10 | 1.31 | 1.32 | 1.67 | 1.8e-16 / 1.2e-15 | 1.7e-16 / 9.3e-16 |
| HRR_D_H | 8441.5 ± 183.3 | 8632.0 ± 125.9 | 5328.0 ± 201.1 | 0.98 ± 0.03 | **1.58** ± 0.07 | 1.09 | 1.26 | 1.57 | 1.7e-16 / 4.4e-15 | 1.9e-16 / 3.9e-15 |
| HRR_F_G | 14190.7 ± 159.8 | 11893.8 ± 296.1 | 6983.2 ± 96.6 | 1.19 ± 0.03 | **2.03** ± 0.04 | 1.28 | 1.53 | 2.04 | 2.3e-16 / 1.3e-14 | 2.4e-16 / 1.1e-14 |
| HRR_G_F | 14866.8 ± 159.3 | 11309.6 ± 231.2 | 6977.2 ± 100.5 | 1.31 ± 0.03 | **2.13** ± 0.04 | 1.38 | 1.65 | 2.12 | 4.4e-16 / 5.8e-16 | 2.7e-16 / 4.4e-16 |
| HRR_H_D | 8131.1 ± 99.9 | 8406.4 ± 122.3 | 5164.6 ± 150.1 | 0.97 ± 0.02 | **1.57** ± 0.05 | 1.05 | 1.23 | 1.56 | 2.5e-16 / 4.0e-16 | 2.5e-16 / 2.7e-16 |
| HRR_I_P | 4914.0 ± 74.5 | 5284.2 ± 146.6 | 3274.2 ± 161.4 | 0.93 ± 0.03 | **1.50** ± 0.08 | 1.19 | 1.50 | 1.49 | 2.9e-16 / 3.2e-16 | 1.7e-16 / 4.0e-16 |
| HRR_P_I | 5453.2 ± 70.2 | 5692.4 ± 334.7 | 2933.7 ± 146.6 | 0.96 ± 0.06 | **1.86** ± 0.10 | 1.16 | 1.42 | 1.87 | 1.5e-16 / 1.2e-15 | 2.0e-16 / 1.2e-15 |
| HRR_D_I | 17907.6 ± 90.7 | 14903.7 ± 73.7 | 8013.1 ± 129.6 | 1.20 ± 0.01 | **2.23** ± 0.04 | 1.40 | 1.62 | 2.23 | 2.1e-16 / 3.9e-15 | 1.9e-16 / 4.1e-15 |
| HRR_F_H | 22539.8 ± 488.2 | 17964.3 ± 50.7 | 11434.2 ± 96.8 | 1.25 ± 0.03 | **1.97** ± 0.05 | 1.40 | 1.63 | 1.96 | 3.0e-16 / 1.6e-14 | 3.2e-16 / 2.2e-14 |
| HRR_G_G | 24865.4 ± 326.9 | 22105.0 ± 659.4 | 14418.9 ± 442.8 | 1.12 ± 0.04 | **1.72** ± 0.06 | 1.36 | 1.61 | 1.76 | 1.9e-16 / 9.4e-16 | 2.8e-16 / 9.6e-16 |
| HRR_H_F | 23072.7 ± 484.7 | 18931.0 ± 620.0 | 13445.2 ± 1943.6 | 1.22 ± 0.05 | **1.72** ± 0.25 | 1.41 | 1.66 | 1.90 | 1.6e-16 / 5.7e-16 | 2.3e-16 / 6.0e-16 |
| HRR_I_D | 18203.7 ± 224.3 | 14170.9 ± 50.0 | 8454.8 ± 376.8 | 1.28 ± 0.02 | **2.15** ± 0.10 | 1.44 | 1.68 | 2.14 | 2.1e-16 / 4.5e-16 | 2.3e-16 / 4.6e-16 |
| HRR_J_P | 7881.1 ± 366.7 | 7897.6 ± 196.0 | 4809.9 ± 187.8 | 1.00 ± 0.05 | **1.64** ± 0.10 | 1.18 | 1.41 | 1.63 | 2.8e-16 / 3.1e-16 | 2.0e-16 / 3.1e-16 |
| HRR_P_J | 8424.9 ± 149.8 | 8901.8 ± 86.8 | 4492.8 ± 66.2 | 0.95 ± 0.02 | **1.88** ± 0.04 | 1.21 | 1.45 | 1.88 | 2.1e-16 / 7.8e-16 | 2.0e-16 / 1.1e-15 |
| HRR_P_P_SAMECENTER | 95.7 ± 1.7 | 100.3 ± 5.7 | 100.5 ± 1.1 | 0.95 ± 0.06 | **0.95** ± 0.02 | 0.93 | 0.95 | 0.90 | 1.1e-16 / 9.5e-17 | 1.1e-16 / 8.2e-17 |
| HRR_D_P_SAMECENTER | 188.9 ± 4.0 | 162.3 ± 5.2 | 158.2 ± 6.5 | 1.16 ± 0.04 | **1.19** ± 0.06 | 1.14 | 1.15 | 1.15 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| HRR_P_D_SAMECENTER | 197.1 ± 16.4 | 160.4 ± 3.7 | 153.3 ± 3.4 | 1.23 ± 0.11 | **1.29** ± 0.11 | 1.22 | 1.23 | 1.29 | 1.4e-16 / 1.2e-16 | 1.4e-16 / 1.2e-16 |
| HRR_D_D_SAMECENTER | 376.9 ± 6.2 | 400.7 ± 45.9 | 330.4 ± 1.9 | 0.94 ± 0.11 | **1.14** ± 0.02 | 0.99 | 1.00 | 1.13 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| HRR_F_P_SAMECENTER | 290.9 ± 0.6 | 293.8 ± 4.2 | 270.4 ± 2.1 | 0.99 ± 0.01 | **1.08** ± 0.01 | 0.95 | 0.99 | 1.06 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| HRR_P_F_SAMECENTER | 305.6 ± 22.6 | 302.8 ± 10.8 | 275.3 ± 3.2 | 1.01 ± 0.08 | **1.11** ± 0.08 | 0.99 | 1.03 | 1.11 | 2.1e-16 / 1.6e-16 | 2.1e-16 / 1.6e-16 |
| HRR_D_F_SAMECENTER | 1158.1 ± 51.3 | 1123.3 ± 18.2 | 1247.6 ± 34.3 | 1.03 ± 0.05 | **0.93** ± 0.05 | 0.99 | 0.99 | 0.93 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| HRR_F_D_SAMECENTER | 1188.5 ± 50.4 | 1131.1 ± 4.4 | 1159.0 ± 74.8 | 1.05 ± 0.04 | **1.03** ± 0.08 | 1.05 | 1.04 | 1.01 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| HRR_G_P_SAMECENTER | 711.7 ± 64.2 | 687.1 ± 16.6 | 577.7 ± 14.0 | 1.04 ± 0.10 | **1.23** ± 0.12 | 1.05 | 1.05 | 1.23 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| HRR_P_G_SAMECENTER | 693.3 ± 29.1 | 691.1 ± 22.7 | 579.4 ± 3.0 | 1.00 ± 0.05 | **1.20** ± 0.05 | 1.02 | 1.03 | 1.20 | 1.8e-16 / 1.1e-16 | 1.8e-16 / 1.1e-16 |
| HRR_D_G_SAMECENTER | 2428.1 ± 73.8 | 2395.5 ± 50.2 | 2384.7 ± 26.0 | 1.01 ± 0.04 | **1.02** ± 0.03 | 1.05 | 1.05 | 1.02 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_F_F_SAMECENTER | 2812.5 ± 35.4 | 2748.0 ± 36.1 | 2783.6 ± 23.7 | 1.02 ± 0.02 | **1.01** ± 0.02 | 1.06 | 1.03 | 1.02 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_G_D_SAMECENTER | 2340.1 ± 6.9 | 2301.7 ± 16.5 | 2347.5 ± 22.8 | 1.02 ± 0.01 | **1.00** ± 0.01 | 1.01 | 1.01 | 1.02 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_H_P_SAMECENTER | 1456.2 ± 4.5 | 1463.4 ± 118.0 | 1406.7 ± 60.7 | 1.00 ± 0.08 | **1.04** ± 0.04 | 1.02 | 1.08 | 1.03 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_P_H_SAMECENTER | 1514.0 ± 80.5 | 1450.8 ± 11.1 | 1423.0 ± 55.0 | 1.04 ± 0.06 | **1.06** ± 0.07 | 1.10 | 1.09 | 1.07 | 2.6e-16 / 1.7e-16 | 2.2e-16 / 1.7e-16 |
| HRR_D_H_SAMECENTER | 4412.3 ± 85.9 | 4334.3 ± 80.6 | 4100.3 ± 73.7 | 1.02 ± 0.03 | **1.08** ± 0.03 | 1.04 | 1.07 | 1.08 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_F_G_SAMECENTER | 5380.2 ± 150.6 | 5327.7 ± 111.7 | 4933.6 ± 38.6 | 1.01 ± 0.04 | **1.09** ± 0.03 | 1.03 | 1.03 | 1.09 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_G_F_SAMECENTER | 5304.7 ± 144.0 | 5211.1 ± 61.5 | 4970.0 ± 90.6 | 1.02 ± 0.03 | **1.07** ± 0.03 | 1.03 | 1.04 | 1.07 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_H_D_SAMECENTER | 4445.0 ± 76.5 | 4383.6 ± 133.9 | 4039.9 ± 130.2 | 1.01 ± 0.04 | **1.10** ± 0.04 | 1.03 | 1.07 | 1.11 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_I_P_SAMECENTER | 2747.0 ± 106.2 | 2722.1 ± 57.5 | 2370.4 ± 51.7 | 1.01 ± 0.04 | **1.16** ± 0.05 | 1.03 | 1.08 | 1.16 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_P_I_SAMECENTER | 2884.1 ± 279.1 | 2762.1 ± 76.1 | 2300.4 ± 91.5 | 1.04 ± 0.11 | **1.25** ± 0.13 | 1.06 | 1.13 | 1.26 | 2.5e-16 / 2.1e-16 | 1.5e-16 / 2.1e-16 |
| HRR_D_I_SAMECENTER | 6771.6 ± 66.1 | 6718.2 ± 195.6 | 6160.3 ± 157.2 | 1.01 ± 0.03 | **1.10** ± 0.03 | 1.03 | 1.08 | 1.11 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_F_H_SAMECENTER | 7297.8 ± 278.5 | 9266.0 ± 158.4 | 8196.7 ± 704.5 | 0.79 ± 0.03 | **0.89** ± 0.08 | 0.90 | 0.94 | 0.89 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_G_G_SAMECENTER | 8111.2 ± 390.8 | 9500.5 ± 218.3 | 9320.0 ± 852.4 | 0.85 ± 0.05 | **0.87** ± 0.09 | 0.96 | 0.99 | 0.87 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_H_F_SAMECENTER | 7674.3 ± 86.2 | 8199.4 ± 134.2 | 7796.7 ± 66.5 | 0.94 ± 0.02 | **0.98** ± 0.01 | 0.97 | 1.01 | 0.99 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_I_D_SAMECENTER | 6741.7 ± 46.8 | 6625.7 ± 193.1 | 6052.8 ± 74.4 | 1.02 ± 0.03 | **1.11** ± 0.02 | 1.05 | 1.09 | 1.11 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_J_P_SAMECENTER | 4225.2 ± 27.0 | 4286.1 ± 267.7 | 3545.2 ± 34.8 | 0.99 ± 0.06 | **1.19** ± 0.01 | 1.10 | 1.16 | 1.19 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |
| HRR_P_J_SAMECENTER | 4382.7 ± 131.4 | 4273.9 ± 256.2 | 3710.7 ± 150.9 | 1.03 ± 0.07 | **1.18** ± 0.06 | 1.09 | 1.20 | 1.18 | 2.0e-16 / 2.7e-16 | 1.4e-16 / 2.6e-16 |

#### GCC 15.2.1, double, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 19.7 ± 0.3 | 19.4 ± 0.1 | 19.1 ± 0.4 | 1.01 ± 0.02 | **1.03** ± 0.03 | 1.02 | 1.02 | 1.02 | 6.1e-17 / 7.4e-17 | 6.1e-17 / 7.4e-17 |
| VRR_P_S | 112.0 ± 0.7 | 103.5 ± 0.7 | 103.6 ± 1.0 | 1.08 ± 0.01 | **1.08** ± 0.01 | 1.07 | 1.08 | 1.01 | 1.3e-16 / 9.2e-17 | 1.3e-16 / 9.2e-17 |
| VRR_S_P | 99.8 ± 9.0 | 93.3 ± 6.9 | 94.4 ± 7.8 | 1.07 ± 0.13 | **1.06** ± 0.13 | 1.06 | 1.07 | 1.00 | 1.3e-16 / 1.9e-16 | 1.3e-16 / 1.9e-16 |
| VRR_D_S | 151.3 ± 1.5 | 150.1 ± 5.9 | 145.9 ± 2.0 | 1.01 ± 0.04 | **1.04** ± 0.02 | 1.04 | 1.04 | 0.92 | 2.9e-16 / 1.3e-16 | 2.9e-16 / 1.5e-16 |
| VRR_P_P | 208.7 ± 6.3 | 169.4 ± 2.7 | 174.1 ± 0.9 | 1.23 ± 0.04 | **1.20** ± 0.04 | 1.20 | 1.21 | 1.04 | 1.3e-16 / 2.3e-16 | 1.7e-16 / 2.5e-16 |
| VRR_S_D | 143.9 ± 17.2 | 138.8 ± 17.1 | 138.8 ± 16.0 | 1.04 ± 0.18 | **1.04** ± 0.17 | 1.05 | 1.05 | 0.93 | 1.8e-16 / 2.0e-16 | 1.8e-16 / 2.0e-16 |
| VRR_D_P | 610.7 ± 10.0 | 437.4 ± 30.0 | 411.4 ± 24.9 | 1.40 ± 0.10 | **1.48** ± 0.09 | 1.49 | 1.48 | 1.35 | 1.2e-16 / 2.9e-16 | 1.9e-16 / 3.0e-16 |
| VRR_F_S | 330.1 ± 16.0 | 334.0 ± 15.6 | 292.8 ± 18.2 | 0.99 ± 0.07 | **1.13** ± 0.09 | 1.12 | 1.13 | 1.13 | 2.6e-16 / 1.6e-16 | 2.6e-16 / 1.6e-16 |
| VRR_P_D | 597.0 ± 7.1 | 431.1 ± 17.9 | 438.4 ± 13.7 | 1.38 ± 0.06 | **1.36** ± 0.05 | 1.39 | 1.36 | 1.28 | 2.1e-16 / 3.0e-16 | 1.2e-16 / 2.6e-16 |
| VRR_S_F | 313.6 ± 3.4 | 317.9 ± 4.2 | 273.4 ± 1.6 | 0.99 ± 0.02 | **1.15** ± 0.01 | 1.14 | 1.15 | 1.16 | 1.5e-16 / 2.8e-16 | 1.5e-16 / 2.8e-16 |
| VRR_D_D | 2629.1 ± 163.4 | 1779.0 ± 32.7 | 1155.7 ± 19.0 | 1.48 ± 0.10 | **2.28** ± 0.15 | 1.95 | 2.21 | 2.27 | 1.6e-16 / 3.2e-16 | 1.6e-16 / 3.8e-16 |
| VRR_F_P | 2068.1 ± 155.5 | 1003.6 ± 17.9 | 783.0 ± 12.9 | 2.06 ± 0.16 | **2.64** ± 0.20 | 2.45 | 2.61 | 2.64 | 1.2e-16 / 3.0e-16 | 1.2e-16 / 3.1e-16 |
| VRR_G_S | 703.9 ± 4.7 | 730.6 ± 1.8 | 557.5 ± 3.1 | 0.96 ± 0.01 | **1.26** ± 0.01 | 1.28 | 1.26 | 1.23 | 1.3e-16 / 2.0e-16 | 1.8e-16 / 2.4e-16 |
| VRR_P_F | 1728.9 ± 81.6 | 1061.9 ± 13.7 | 909.1 ± 43.0 | 1.63 ± 0.08 | **1.90** ± 0.13 | 1.64 | 1.89 | 1.92 | 1.7e-16 / 2.7e-16 | 1.5e-16 / 2.9e-16 |
| VRR_S_G | 719.1 ± 29.3 | 749.5 ± 21.7 | 567.5 ± 23.0 | 0.96 ± 0.05 | **1.27** ± 0.07 | 1.26 | 1.25 | 1.22 | 1.7e-16 / 2.8e-16 | 2.4e-16 / 3.1e-16 |
| VRR_D_F | 6033.5 ± 181.0 | 4016.8 ± 20.5 | 2834.3 ± 78.9 | 1.50 ± 0.05 | **2.13** ± 0.09 | 1.80 | 2.07 | 2.12 | 1.5e-16 / 4.0e-16 | 1.3e-16 / 7.5e-16 |
| VRR_F_D | 6380.3 ± 53.5 | 4011.0 ± 94.1 | 2469.0 ± 98.9 | 1.59 ± 0.04 | **2.58** ± 0.11 | 2.05 | 2.60 | 2.61 | 1.9e-16 / 4.0e-16 | 2.8e-16 / 5.8e-16 |
| VRR_G_P | 5096.7 ± 99.0 | 2727.6 ± 594.0 | 1489.8 ± 13.6 | 1.87 ± 0.41 | **3.42** ± 0.07 | 2.88 | 3.42 | 3.44 | 2.3e-16 / 2.8e-16 | 2.0e-16 / 4.0e-16 |
| VRR_H_S | 1529.6 ± 32.3 | 1549.5 ± 13.4 | 1062.0 ± 1.6 | 0.99 ± 0.02 | **1.44** ± 0.03 | 1.43 | 1.44 | 1.44 | 2.6e-16 / 2.9e-16 | 1.6e-16 / 3.6e-16 |
| VRR_P_G | 3993.4 ± 187.4 | 2514.7 ± 49.6 | 2031.1 ± 34.9 | 1.59 ± 0.08 | **1.97** ± 0.10 | 1.80 | 1.96 | 1.96 | 1.5e-16 / 2.9e-16 | 1.1e-16 / 3.8e-16 |
| VRR_S_H | 1520.8 ± 6.2 | 1513.1 ± 7.4 | 1062.3 ± 6.2 | 1.01 ± 0.01 | **1.43** ± 0.01 | 1.44 | 1.43 | 1.44 | 1.5e-16 / 4.0e-16 | 1.5e-16 / 3.9e-16 |
| VRR_D_G | 11920.1 ± 261.0 | 7893.2 ± 30.4 | 5900.2 ± 41.6 | 1.51 ± 0.03 | **2.02** ± 0.05 | 1.76 | 1.99 | 2.01 | 1.8e-16 / 5.0e-16 | 1.7e-16 / 8.3e-16 |
| VRR_F_F | 17387.4 ± 227.4 | 10915.3 ± 81.8 | 5628.9 ± 89.1 | 1.59 ± 0.02 | **3.09** ± 0.06 | 2.39 | 3.08 | 3.10 | 2.1e-16 / 5.4e-16 | 1.4e-16 / 1.0e-15 |
| VRR_G_D | 15615.3 ± 1288.4 | 7851.9 ± 32.6 | 4286.0 ± 18.7 | 1.99 ± 0.16 | **3.64** ± 0.30 | 2.66 | 3.60 | 3.53 | 1.9e-16 / 4.0e-16 | 1.6e-16 / 7.8e-16 |
| VRR_H_P | 10069.6 ± 177.5 | 4793.8 ± 153.4 | 3384.5 ± 1336.8 | 2.10 ± 0.08 | **2.98** ± 1.18 | 2.68 | 3.79 | 3.88 | 1.9e-16 / 3.8e-16 | 1.6e-16 / 4.4e-16 |
| VRR_I_S | 3114.2 ± 144.7 | 2948.9 ± 81.5 | 1714.4 ± 26.9 | 1.06 ± 0.06 | **1.82** ± 0.09 | 1.68 | 1.82 | 1.82 | 2.2e-16 / 2.3e-16 | 1.7e-16 / 3.6e-16 |
| VRR_P_H | 7732.1 ± 435.9 | 5144.6 ± 75.4 | 3508.3 ± 157.1 | 1.50 ± 0.09 | **2.20** ± 0.16 | 1.79 | 2.20 | 2.20 | 2.0e-16 / 3.8e-16 | 1.6e-16 / 3.1e-16 |
| VRR_S_I | 3100.2 ± 123.6 | 2973.0 ± 61.5 | 1691.7 ± 2.4 | 1.04 ± 0.05 | **1.83** ± 0.07 | 1.70 | 1.82 | 1.83 | 1.7e-16 / 3.8e-16 | 1.7e-16 / 3.8e-16 |
| VRR_D_H | 26828.1 ± 92.0 | 12792.0 ± 13.6 | 10212.2 ± 157.8 | 2.10 ± 0.01 | **2.63** ± 0.04 | 2.15 | 2.61 | 2.62 | 1.5e-16 / 5.7e-16 | 1.5e-16 / 5.5e-16 |
| VRR_F_G | 39234.7 ± 133.8 | 22819.3 ± 233.9 | 10339.1 ± 158.7 | 1.72 ± 0.02 | **3.79** ± 0.06 | 2.89 | 3.80 | 3.81 | 2.1e-16 / 6.7e-16 | 3.5e-16 / 1.2e-15 |
| VRR_G_F | 47292.1 ± 168.3 | 22301.6 ± 937.2 | 8717.5 ± 274.4 | 2.12 ± 0.09 | **5.42** ± 0.17 | 3.65 | 5.50 | 5.30 | 2.2e-16 / 1.1e-15 | 3.6e-16 / 1.5e-15 |
| VRR_H_D | 40075.2 ± 135.9 | 12776.7 ± 179.2 | 6621.0 ± 118.9 | 3.14 ± 0.05 | **6.05** ± 0.11 | 4.13 | 5.93 | 5.76 | 1.3e-16 / 8.9e-16 | 2.3e-16 / 8.4e-16 |
| VRR_I_P | 24884.9 ± 740.9 | 8595.2 ± 35.9 | 4263.4 ± 83.2 | 2.90 ± 0.09 | **5.84** ± 0.21 | 3.94 | 5.81 | 5.78 | 1.6e-16 / 5.3e-16 | 1.3e-16 / 4.4e-16 |
| VRR_J_S | 5509.7 ± 157.0 | 5456.1 ± 42.0 | 2695.2 ± 20.7 | 1.01 ± 0.03 | **2.04** ± 0.06 | 1.73 | 2.04 | 2.03 | 1.6e-16 / 4.8e-16 | 1.6e-16 / 2.9e-16 |
| VRR_P_I | 12957.8 ± 200.7 | 8590.7 ± 46.7 | 5368.8 ± 175.4 | 1.51 ± 0.02 | **2.41** ± 0.09 | 1.94 | 2.43 | 2.42 | 2.2e-16 / 5.7e-16 | 1.5e-16 / 4.2e-16 |
| VRR_S_J | 5533.6 ± 79.2 | 5551.3 ± 113.1 | 2709.0 ± 27.6 | 1.00 ± 0.02 | **2.04** ± 0.04 | 1.75 | 2.04 | 2.03 | 1.5e-16 / 5.5e-16 | 1.6e-16 / 3.9e-16 |
| VRR_D_I | 49787.5 ± 302.7 | 19881.1 ± 138.5 | 14572.7 ± 403.4 | 2.50 ± 0.02 | **3.42** ± 0.10 | 2.69 | 3.37 | 3.14 | 2.1e-16 / 5.2e-16 | 2.1e-16 / 4.6e-16 |
| VRR_F_H | 76645.0 ± 106.5 | 36239.5 ± 26.0 | 21043.2 ± 279.4 | 2.11 ± 0.00 | **3.64** ± 0.05 | 3.05 | 3.02 | 3.62 | 4.1e-16 / 6.4e-16 | 2.1e-16 / 1.2e-15 |
| VRR_G_G | 100091.8 ± 15796.5 | 55399.1 ± 88.4 | 17799.5 ± 178.8 | 1.81 ± 0.29 | **5.62** ± 0.89 | 4.06 | 5.87 | 5.55 | 2.1e-16 / 9.0e-16 | 1.6e-16 / 2.3e-15 |
| VRR_H_F | 87843.6 ± 484.0 | 36630.9 ± 173.8 | 13006.8 ± 205.6 | 2.40 ± 0.02 | **6.75** ± 0.11 | 4.13 | 5.27 | 6.75 | 3.1e-16 / 1.4e-15 | 2.5e-16 / 2.0e-15 |
| VRR_I_D | 80656.3 ± 9531.2 | 20261.6 ± 108.8 | 9358.2 ± 198.5 | 3.98 ± 0.47 | **8.62** ± 1.03 | 4.84 | 8.53 | 8.60 | 2.2e-16 / 1.1e-15 | 2.9e-16 / 1.0e-15 |
| VRR_J_P | 41452.8 ± 361.7 | 14170.2 ± 663.4 | 6661.8 ± 814.0 | 2.93 ± 0.14 | **6.22** ± 0.76 | 4.01 | 5.88 | 6.00 | 2.3e-16 / 6.6e-16 | 1.6e-16 / 7.2e-16 |
| VRR_K_S | 8961.7 ± 267.7 | 9261.5 ± 671.4 | 4366.6 ± 236.7 | 0.97 ± 0.08 | **2.05** ± 0.13 | 1.77 | 2.16 | 2.15 | 1.9e-16 / 3.9e-16 | 1.9e-16 / 3.3e-16 |
| VRR_P_J | 27197.7 ± 150.2 | 13628.6 ± 69.4 | 7718.1 ± 282.7 | 2.00 ± 0.01 | **3.52** ± 0.13 | 2.73 | 2.97 | 3.51 | 2.7e-16 / 5.9e-16 | 2.3e-16 / 4.1e-16 |
| VRR_S_K | 8961.5 ± 322.0 | 8900.3 ± 24.0 | 4126.8 ± 36.6 | 1.01 ± 0.04 | **2.17** ± 0.08 | 1.87 | 2.07 | 2.18 | 1.8e-16 / 4.4e-16 | 3.2e-16 / 3.6e-16 |
| VRR_S_S_SAMECENTER | 20.1 ± 0.1 | 20.1 ± 0.7 | 20.1 ± 0.3 | 1.00 ± 0.04 | **1.00** ± 0.02 | 1.00 | 0.97 | 0.99 | 6.1e-17 / 7.4e-17 | 6.1e-17 / 7.4e-17 |
| VRR_P_S_SAMECENTER | 85.1 ± 10.5 | 84.2 ± 9.8 | 86.4 ± 7.9 | 1.01 ± 0.17 | **0.99** ± 0.15 | 1.00 | 1.01 | 0.99 | 6.2e-17 / 7.1e-17 | 6.2e-17 / 7.1e-17 |
| VRR_S_P_SAMECENTER | 91.7 ± 1.2 | 90.6 ± 1.5 | 92.5 ± 2.3 | 1.01 ± 0.02 | **0.99** ± 0.03 | 1.01 | 1.01 | 1.00 | 6.2e-17 / 7.1e-17 | 6.2e-17 / 7.1e-17 |
| VRR_D_S_SAMECENTER | 142.9 ± 2.2 | 149.2 ± 13.4 | 145.5 ± 0.8 | 0.96 ± 0.09 | **0.98** ± 0.02 | 1.00 | 1.00 | 0.94 | 1.3e-16 / 1.5e-16 | 1.3e-16 / 1.5e-16 |
| VRR_P_P_SAMECENTER | 151.9 ± 13.7 | 152.5 ± 13.5 | 147.1 ± 14.5 | 1.00 ± 0.13 | **1.03** ± 0.14 | 1.00 | 1.00 | 0.90 | 1.3e-16 / 1.5e-16 | 1.3e-16 / 1.5e-16 |
| VRR_S_D_SAMECENTER | 137.4 ± 12.6 | 136.0 ± 15.3 | 137.5 ± 14.9 | 1.01 ± 0.15 | **1.00** ± 0.14 | 0.99 | 1.00 | 0.95 | 1.3e-16 / 1.5e-16 | 1.3e-16 / 1.5e-16 |
| VRR_D_P_SAMECENTER | 311.6 ± 18.3 | 317.0 ± 37.2 | 327.5 ± 16.6 | 0.98 ± 0.13 | **0.95** ± 0.07 | 0.96 | 0.94 | 0.90 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| VRR_F_S_SAMECENTER | 209.9 ± 16.4 | 203.4 ± 21.0 | 187.8 ± 24.4 | 1.03 ± 0.13 | **1.12** ± 0.17 | 1.08 | 1.08 | 1.04 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| VRR_P_D_SAMECENTER | 262.5 ± 7.2 | 275.3 ± 4.0 | 292.0 ± 8.9 | 0.95 ± 0.03 | **0.90** ± 0.04 | 0.93 | 0.94 | 0.80 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| VRR_S_F_SAMECENTER | 205.7 ± 13.4 | 195.7 ± 16.1 | 184.4 ± 19.5 | 1.05 ± 0.11 | **1.12** ± 0.14 | 1.08 | 1.08 | 1.03 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| VRR_D_D_SAMECENTER | 709.7 ± 64.6 | 696.4 ± 52.4 | 705.0 ± 62.2 | 1.02 ± 0.12 | **1.01** ± 0.13 | 1.02 | 1.01 | 0.94 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_F_P_SAMECENTER | 566.1 ± 70.5 | 551.0 ± 75.6 | 532.2 ± 62.8 | 1.03 ± 0.19 | **1.06** ± 0.18 | 1.06 | 1.05 | 0.94 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_G_S_SAMECENTER | 284.2 ± 22.9 | 277.5 ± 13.6 | 249.8 ± 12.5 | 1.02 ± 0.10 | **1.14** ± 0.11 | 1.04 | 1.04 | 0.82 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_P_F_SAMECENTER | 528.8 ± 59.4 | 526.0 ± 35.6 | 504.0 ± 37.5 | 1.01 ± 0.13 | **1.05** ± 0.14 | 1.06 | 1.06 | 0.95 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_S_G_SAMECENTER | 269.4 ± 29.9 | 263.5 ± 22.5 | 244.0 ± 9.5 | 1.02 ± 0.14 | **1.10** ± 0.13 | 1.04 | 1.04 | 0.81 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_D_F_SAMECENTER | 1882.6 ± 15.5 | 1949.7 ± 56.8 | 1987.4 ± 51.4 | 0.97 ± 0.03 | **0.95** ± 0.03 | 0.97 | 0.95 | 0.96 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_F_D_SAMECENTER | 1892.7 ± 42.4 | 1949.7 ± 44.5 | 1978.1 ± 63.9 | 0.97 ± 0.03 | **0.96** ± 0.04 | 0.99 | 0.98 | 0.96 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_G_P_SAMECENTER | 985.6 ± 31.5 | 999.0 ± 23.3 | 1050.0 ± 63.5 | 0.99 ± 0.04 | **0.94** ± 0.06 | 1.00 | 0.95 | 0.94 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_H_S_SAMECENTER | 456.1 ± 48.4 | 442.5 ± 40.0 | 439.1 ± 36.0 | 1.03 ± 0.14 | **1.04** ± 0.14 | 1.02 | 1.01 | 0.87 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_P_G_SAMECENTER | 1022.3 ± 65.5 | 1046.7 ± 70.2 | 1082.7 ± 53.8 | 0.98 ± 0.09 | **0.94** ± 0.08 | 1.01 | 0.95 | 0.95 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_S_H_SAMECENTER | 457.1 ± 47.8 | 444.8 ± 37.8 | 433.4 ± 33.8 | 1.03 ± 0.14 | **1.05** ± 0.14 | 1.02 | 1.02 | 0.88 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| VRR_D_G_SAMECENTER | 4237.5 ± 10.6 | 4190.2 ± 17.5 | 4500.8 ± 58.5 | 1.01 ± 0.00 | **0.94** ± 0.01 | 0.99 | 0.94 | 0.94 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_F_F_SAMECENTER | 5018.4 ± 19.0 | 5067.3 ± 118.2 | 5584.0 ± 83.4 | 0.99 ± 0.02 | **0.90** ± 0.01 | 0.99 | 0.89 | 0.90 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_G_D_SAMECENTER | 4210.8 ± 56.1 | 4273.0 ± 30.3 | 4429.9 ± 73.8 | 0.99 ± 0.01 | **0.95** ± 0.02 | 0.98 | 0.94 | 0.95 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_H_P_SAMECENTER | 2261.7 ± 30.2 | 2310.0 ± 31.4 | 2245.9 ± 37.4 | 0.98 ± 0.02 | **1.01** ± 0.02 | 0.99 | 1.02 | 1.01 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_I_S_SAMECENTER | 807.3 ± 35.5 | 809.6 ± 31.6 | 750.3 ± 8.4 | 1.00 ± 0.06 | **1.08** ± 0.05 | 1.01 | 1.06 | 1.07 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_P_H_SAMECENTER | 2276.2 ± 34.3 | 2290.9 ± 24.5 | 2371.2 ± 77.7 | 0.99 ± 0.02 | **0.96** ± 0.03 | 0.98 | 0.97 | 0.95 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_S_I_SAMECENTER | 784.9 ± 30.9 | 810.3 ± 32.8 | 746.8 ± 10.3 | 0.97 ± 0.05 | **1.05** ± 0.04 | 1.01 | 1.06 | 1.05 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| VRR_D_H_SAMECENTER | 6950.2 ± 62.2 | 7084.1 ± 136.0 | 8505.3 ± 150.9 | 0.98 ± 0.02 | **0.82** ± 0.02 | 0.96 | 0.82 | 0.82 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_F_G_SAMECENTER | 8999.9 ± 349.6 | 9082.9 ± 279.6 | 9780.6 ± 212.4 | 0.99 ± 0.05 | **0.92** ± 0.04 | 0.97 | 0.92 | 0.92 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_G_F_SAMECENTER | 8862.0 ± 248.8 | 9270.4 ± 61.6 | 9890.1 ± 193.4 | 0.96 ± 0.03 | **0.90** ± 0.03 | 0.96 | 0.89 | 0.90 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_H_D_SAMECENTER | 6940.0 ± 190.8 | 7059.6 ± 227.7 | 7755.9 ± 265.1 | 0.98 ± 0.04 | **0.89** ± 0.04 | 0.95 | 0.90 | 0.90 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_I_P_SAMECENTER | 3955.5 ± 93.2 | 4033.1 ± 77.1 | 3715.0 ± 100.2 | 0.98 ± 0.03 | **1.06** ± 0.04 | 0.98 | 1.07 | 1.06 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_J_S_SAMECENTER | 1745.3 ± 122.9 | 1733.5 ± 112.5 | 1451.4 ± 129.9 | 1.01 ± 0.10 | **1.20** ± 0.14 | 0.99 | 1.18 | 1.23 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_P_I_SAMECENTER | 3952.9 ± 103.8 | 3994.2 ± 55.2 | 4121.8 ± 49.5 | 0.99 ± 0.03 | **0.96** ± 0.03 | 1.00 | 0.97 | 0.96 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_S_J_SAMECENTER | 1771.8 ± 108.8 | 1817.4 ± 114.6 | 1450.4 ± 72.0 | 0.97 ± 0.09 | **1.22** ± 0.10 | 1.00 | 1.15 | 1.18 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| VRR_D_I_SAMECENTER | 11785.0 ± 221.8 | 12248.3 ± 949.5 | 12534.5 ± 73.7 | 0.96 ± 0.08 | **0.94** ± 0.02 | 0.96 | 0.90 | 0.93 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_F_H_SAMECENTER | 15926.3 ± 276.4 | 15986.2 ± 130.9 | 18560.9 ± 270.4 | 1.00 ± 0.02 | **0.86** ± 0.02 | 1.01 | 0.85 | 0.86 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_G_G_SAMECENTER | 16659.2 ± 512.8 | 17024.3 ± 308.2 | 17482.0 ± 82.8 | 0.98 ± 0.03 | **0.95** ± 0.03 | 0.99 | 0.96 | 0.95 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_H_F_SAMECENTER | 15419.5 ± 460.8 | 15456.1 ± 273.8 | 15805.9 ± 285.7 | 1.00 ± 0.03 | **0.98** ± 0.03 | 0.97 | 0.99 | 0.98 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_I_D_SAMECENTER | 11937.4 ± 229.3 | 12163.0 ± 332.9 | 11581.4 ± 115.2 | 0.98 ± 0.03 | **1.03** ± 0.02 | 0.97 | 1.05 | 1.02 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_J_P_SAMECENTER | 6939.8 ± 126.8 | 6908.7 ± 99.0 | 6466.0 ± 101.7 | 1.00 ± 0.02 | **1.07** ± 0.03 | 0.96 | 1.07 | 1.08 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_K_S_SAMECENTER | 3034.6 ± 66.1 | 3026.0 ± 25.5 | 2140.4 ± 82.6 | 1.00 ± 0.02 | **1.42** ± 0.06 | 1.22 | 1.41 | 1.42 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| VRR_P_J_SAMECENTER | 6825.5 ± 37.5 | 6730.2 ± 22.7 | 6457.4 ± 124.9 | 1.01 ± 0.01 | **1.06** ± 0.02 | 1.00 | 1.05 | 1.05 | 1.8e-16 / 4.0e-16 | 1.6e-16 / 5.6e-16 |
| VRR_S_K_SAMECENTER | 3007.2 ± 0.7 | 3006.5 ± 15.2 | 2140.9 ± 43.8 | 1.00 ± 0.01 | **1.40** ± 0.03 | 1.18 | 1.40 | 1.42 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_P_P | 224.1 ± 5.5 | 203.2 ± 4.6 | 207.1 ± 10.1 | 1.10 ± 0.04 | **1.08** ± 0.06 | 1.09 | 1.13 | 1.08 | 2.1e-16 / 2.5e-16 | 2.9e-16 / 2.5e-16 |
| HRR_D_P | 468.9 ± 3.6 | 460.6 ± 7.6 | 412.1 ± 5.3 | 1.02 ± 0.02 | **1.14** ± 0.02 | 1.07 | 1.06 | 1.15 | 2.3e-16 / 2.7e-16 | 2.3e-16 / 2.3e-16 |
| HRR_P_D | 477.1 ± 9.9 | 453.1 ± 12.2 | 416.1 ± 15.3 | 1.05 ± 0.04 | **1.15** ± 0.05 | 1.07 | 1.10 | 1.15 | 2.0e-16 / 6.2e-16 | 1.9e-16 / 6.2e-16 |
| HRR_D_D | 1901.3 ± 65.8 | 1506.2 ± 17.4 | 1005.3 ± 33.2 | 1.26 ± 0.05 | **1.89** ± 0.09 | 1.49 | 1.39 | 1.91 | 1.6e-16 / 6.2e-16 | 1.6e-16 / 6.0e-16 |
| HRR_F_P | 1255.9 ± 26.9 | 1133.3 ± 7.3 | 816.0 ± 10.8 | 1.11 ± 0.02 | **1.54** ± 0.04 | 1.31 | 1.31 | 1.59 | 1.6e-16 / 3.9e-16 | 1.5e-16 / 4.4e-16 |
| HRR_P_F | 1255.0 ± 48.0 | 1140.8 ± 19.0 | 826.2 ± 11.3 | 1.10 ± 0.05 | **1.52** ± 0.06 | 1.31 | 1.31 | 1.55 | 2.3e-16 / 4.8e-16 | 2.5e-16 / 5.3e-16 |
| HRR_D_F | 3475.4 ± 29.5 | 3610.9 ± 6.7 | 2301.1 ± 66.5 | 0.96 ± 0.01 | **1.51** ± 0.05 | 1.14 | 1.16 | 1.51 | 3.0e-16 / 1.1e-15 | 1.7e-16 / 1.0e-15 |
| HRR_F_D | 3488.9 ± 39.8 | 3543.5 ± 199.1 | 2327.9 ± 80.7 | 0.98 ± 0.06 | **1.50** ± 0.05 | 1.12 | 1.19 | 1.50 | 1.7e-16 / 7.6e-16 | 1.7e-16 / 6.3e-16 |
| HRR_G_P | 2600.2 ± 54.0 | 2650.6 ± 67.1 | 1655.9 ± 31.9 | 0.98 ± 0.03 | **1.57** ± 0.04 | 1.26 | 1.34 | 1.57 | 2.3e-16 / 6.1e-16 | 2.3e-16 / 4.4e-16 |
| HRR_P_G | 2571.3 ± 48.3 | 2639.5 ± 16.5 | 1639.9 ± 9.3 | 0.97 ± 0.02 | **1.57** ± 0.03 | 1.26 | 1.31 | 1.57 | 2.2e-16 / 6.8e-16 | 2.2e-16 / 5.8e-16 |
| HRR_D_G | 6885.4 ± 57.3 | 7110.6 ± 77.4 | 4601.8 ± 20.6 | 0.97 ± 0.01 | **1.50** ± 0.01 | 1.11 | 1.33 | 1.50 | 2.3e-16 / 1.2e-15 | 2.8e-16 / 9.7e-16 |
| HRR_F_F | 8162.5 ± 90.5 | 8465.9 ± 212.2 | 5257.8 ± 83.5 | 0.96 ± 0.03 | **1.55** ± 0.03 | 1.02 | 1.27 | 1.56 | 1.6e-16 / 1.2e-15 | 1.5e-16 / 1.7e-15 |
| HRR_G_D | 6820.7 ± 84.0 | 6938.6 ± 74.0 | 4398.6 ± 49.1 | 0.98 ± 0.02 | **1.55** ± 0.03 | 1.14 | 1.36 | 1.55 | 1.6e-16 / 1.1e-15 | 1.6e-16 / 1.1e-15 |
| HRR_H_P | 4941.8 ± 108.2 | 4887.3 ± 68.2 | 3118.7 ± 243.3 | 1.01 ± 0.03 | **1.58** ± 0.13 | 1.31 | 1.42 | 1.66 | 1.6e-16 / 5.9e-16 | 1.6e-16 / 6.5e-16 |
| HRR_P_H | 5212.1 ± 158.0 | 5375.4 ± 267.2 | 3014.3 ± 144.4 | 0.97 ± 0.06 | **1.73** ± 0.10 | 1.33 | 1.43 | 1.75 | 4.1e-16 / 5.0e-16 | 2.5e-16 / 5.6e-16 |
| HRR_D_H | 12044.1 ± 122.7 | 12599.9 ± 196.1 | 7415.5 ± 170.4 | 0.96 ± 0.02 | **1.62** ± 0.04 | 1.13 | 1.32 | 1.60 | 2.1e-16 / 1.2e-15 | 2.1e-16 / 1.5e-15 |
| HRR_F_G | 18498.2 ± 452.2 | 16473.8 ± 400.0 | 9466.5 ± 204.9 | 1.12 ± 0.04 | **1.95** ± 0.06 | 1.26 | 1.55 | 1.81 | 2.5e-16 / 4.4e-15 | 2.5e-16 / 2.9e-15 |
| HRR_G_F | 19520.3 ± 573.6 | 15688.2 ± 96.3 | 8870.3 ± 139.9 | 1.24 ± 0.04 | **2.20** ± 0.07 | 1.40 | 1.73 | 2.19 | 2.9e-16 / 2.0e-15 | 2.9e-16 / 1.6e-15 |
| HRR_H_D | 11921.9 ± 134.9 | 12254.3 ± 148.5 | 7726.3 ± 255.1 | 0.97 ± 0.02 | **1.54** ± 0.05 | 1.10 | 1.30 | 1.55 | 2.0e-16 / 1.3e-15 | 1.9e-16 / 1.1e-15 |
| HRR_I_P | 8322.0 ± 90.3 | 8499.7 ± 70.9 | 4858.9 ± 178.1 | 0.98 ± 0.01 | **1.71** ± 0.07 | 1.33 | 1.59 | 1.70 | 2.5e-16 / 7.2e-16 | 1.3e-16 / 6.3e-16 |
| HRR_P_I | 8734.4 ± 168.6 | 9024.3 ± 22.9 | 4704.7 ± 180.7 | 0.97 ± 0.02 | **1.86** ± 0.08 | 1.29 | 1.52 | 1.88 | 2.3e-16 / 7.5e-16 | 1.9e-16 / 4.9e-16 |
| HRR_D_I | 24383.5 ± 190.5 | 21243.9 ± 388.2 | 11829.0 ± 142.3 | 1.15 ± 0.02 | **2.06** ± 0.03 | 1.39 | 1.66 | 2.05 | 3.1e-16 / 9.4e-16 | 3.3e-16 / 6.7e-16 |
| HRR_F_H | 30200.9 ± 1232.4 | 25286.2 ± 9.0 | 17916.5 ± 3637.1 | 1.19 ± 0.05 | **1.69** ± 0.35 | 1.38 | 1.68 | 1.91 | 3.5e-16 / 2.5e-15 | 3.1e-16 / 1.9e-15 |
| HRR_G_G | 33207.3 ± 1088.0 | 31728.7 ± 1723.8 | 18700.9 ± 276.2 | 1.05 ± 0.07 | **1.78** ± 0.06 | 1.35 | 1.69 | 1.66 | 1.7e-16 / 2.3e-15 | 1.7e-16 / 2.4e-15 |
| HRR_H_F | 30465.5 ± 402.2 | 26911.0 ± 669.9 | 18782.1 ± 4748.1 | 1.13 ± 0.03 | **1.62** ± 0.41 | 1.37 | 1.66 | 1.90 | 2.0e-16 / 2.2e-15 | 2.3e-16 / 2.5e-15 |
| HRR_I_D | 24550.3 ± 134.2 | 20336.9 ± 347.2 | 11922.0 ± 465.0 | 1.21 ± 0.02 | **2.06** ± 0.08 | 1.43 | 1.70 | 1.91 | 2.1e-16 / 1.1e-15 | 2.1e-16 / 9.2e-16 |
| HRR_J_P | 13384.2 ± 357.2 | 13377.7 ± 87.5 | 7902.2 ± 147.4 | 1.00 ± 0.03 | **1.69** ± 0.06 | 1.31 | 1.57 | 1.70 | 2.4e-16 / 5.1e-16 | 2.4e-16 / 5.2e-16 |
| HRR_P_J | 13717.7 ± 64.8 | 14517.1 ± 97.7 | 7323.6 ± 66.4 | 0.94 ± 0.01 | **1.87** ± 0.02 | 1.29 | 1.57 | 1.87 | 2.5e-16 / 6.2e-16 | 3.3e-16 / 5.1e-16 |
| HRR_P_P_SAMECENTER | 172.4 ± 10.8 | 171.5 ± 13.0 | 176.5 ± 7.8 | 1.01 ± 0.10 | **0.98** ± 0.07 | 0.96 | 0.98 | 0.96 | 1.3e-16 / 1.5e-16 | 1.3e-16 / 1.5e-16 |
| HRR_D_P_SAMECENTER | 317.3 ± 15.6 | 289.9 ± 15.8 | 253.3 ± 11.0 | 1.09 ± 0.08 | **1.25** ± 0.08 | 1.09 | 1.10 | 1.23 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| HRR_P_D_SAMECENTER | 315.8 ± 13.1 | 296.4 ± 11.6 | 256.3 ± 9.1 | 1.07 ± 0.06 | **1.23** ± 0.07 | 1.09 | 1.07 | 1.23 | 1.2e-16 / 2.0e-16 | 1.2e-16 / 2.0e-16 |
| HRR_D_D_SAMECENTER | 564.4 ± 9.8 | 613.7 ± 38.8 | 507.2 ± 11.5 | 0.92 ± 0.06 | **1.11** ± 0.03 | 0.95 | 0.96 | 1.10 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| HRR_F_P_SAMECENTER | 507.6 ± 27.2 | 521.5 ± 54.1 | 423.5 ± 9.0 | 0.97 ± 0.11 | **1.20** ± 0.07 | 0.98 | 1.00 | 1.17 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| HRR_P_F_SAMECENTER | 494.0 ± 20.1 | 523.4 ± 4.1 | 452.0 ± 24.2 | 0.94 ± 0.04 | **1.09** ± 0.07 | 0.95 | 0.97 | 1.15 | 1.6e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| HRR_D_F_SAMECENTER | 1439.2 ± 43.4 | 1426.4 ± 37.7 | 1325.4 ± 15.7 | 1.01 ± 0.04 | **1.09** ± 0.04 | 0.98 | 0.99 | 1.07 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| HRR_F_D_SAMECENTER | 1450.7 ± 48.4 | 1416.5 ± 38.1 | 1315.3 ± 27.9 | 1.02 ± 0.04 | **1.10** ± 0.04 | 1.02 | 1.02 | 1.08 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| HRR_G_P_SAMECENTER | 1011.6 ± 99.2 | 1017.5 ± 78.1 | 833.7 ± 29.9 | 0.99 ± 0.12 | **1.21** ± 0.13 | 1.01 | 1.00 | 1.21 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| HRR_P_G_SAMECENTER | 993.8 ± 73.2 | 984.6 ± 44.3 | 842.9 ± 8.6 | 1.01 ± 0.09 | **1.18** ± 0.09 | 1.04 | 1.03 | 1.17 | 1.4e-16 / 2.5e-16 | 1.4e-16 / 2.5e-16 |
| HRR_D_G_SAMECENTER | 2858.0 ± 83.0 | 2799.0 ± 77.0 | 2793.8 ± 51.2 | 1.02 ± 0.04 | **1.02** ± 0.04 | 1.01 | 1.04 | 1.03 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_F_F_SAMECENTER | 3234.5 ± 43.3 | 3181.8 ± 3.5 | 3205.9 ± 150.7 | 1.02 ± 0.01 | **1.01** ± 0.05 | 1.04 | 1.03 | 1.01 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_G_D_SAMECENTER | 2777.5 ± 39.6 | 2743.8 ± 34.9 | 2698.2 ± 26.7 | 1.01 ± 0.02 | **1.03** ± 0.02 | 0.99 | 1.02 | 1.04 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_H_P_SAMECENTER | 1913.6 ± 54.2 | 1883.2 ± 113.6 | 1774.0 ± 52.0 | 1.02 ± 0.07 | **1.08** ± 0.04 | 0.99 | 1.06 | 1.08 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_P_H_SAMECENTER | 1894.4 ± 21.5 | 1876.4 ± 8.9 | 1836.9 ± 85.0 | 1.01 ± 0.01 | **1.03** ± 0.05 | 1.02 | 1.04 | 1.04 | 1.3e-16 / 3.1e-16 | 1.6e-16 / 3.5e-16 |
| HRR_D_H_SAMECENTER | 5507.3 ± 103.0 | 5239.2 ± 154.5 | 4861.6 ± 138.9 | 1.05 ± 0.04 | **1.13** ± 0.04 | 1.07 | 1.10 | 1.13 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_F_G_SAMECENTER | 6341.2 ± 212.7 | 6181.7 ± 213.0 | 5639.9 ± 36.7 | 1.03 ± 0.05 | **1.12** ± 0.04 | 1.03 | 1.05 | 1.12 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_G_F_SAMECENTER | 6244.3 ± 120.4 | 6191.1 ± 35.0 | 5675.1 ± 96.4 | 1.01 ± 0.02 | **1.10** ± 0.03 | 1.03 | 1.05 | 1.10 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_H_D_SAMECENTER | 5328.5 ± 114.5 | 5307.4 ± 171.0 | 4721.1 ± 138.8 | 1.00 ± 0.04 | **1.13** ± 0.04 | 1.03 | 1.07 | 1.12 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_I_P_SAMECENTER | 3587.4 ± 106.0 | 3664.9 ± 108.4 | 3031.6 ± 47.0 | 0.98 ± 0.04 | **1.18** ± 0.04 | 1.00 | 1.07 | 1.17 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_P_I_SAMECENTER | 3668.4 ± 178.6 | 3668.7 ± 110.4 | 3032.4 ± 131.6 | 1.00 ± 0.06 | **1.21** ± 0.08 | 1.01 | 1.06 | 1.22 | 2.1e-16 / 3.3e-16 | 2.1e-16 / 2.6e-16 |
| HRR_D_I_SAMECENTER | 8459.2 ± 90.1 | 8393.2 ± 103.5 | 7308.1 ± 158.0 | 1.01 ± 0.02 | **1.16** ± 0.03 | 1.07 | 1.13 | 1.17 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_F_H_SAMECENTER | 9169.1 ± 262.7 | 11093.6 ± 20.2 | 9455.9 ± 684.0 | 0.83 ± 0.02 | **0.97** ± 0.08 | 0.96 | 1.00 | 0.97 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_G_G_SAMECENTER | 9635.9 ± 268.2 | 11165.7 ± 143.2 | 10397.6 ± 708.7 | 0.86 ± 0.03 | **0.93** ± 0.07 | 0.96 | 1.02 | 0.93 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_H_F_SAMECENTER | 9271.7 ± 138.1 | 10071.3 ± 176.7 | 8988.5 ± 87.3 | 0.92 ± 0.02 | **1.03** ± 0.02 | 1.01 | 1.06 | 1.03 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_I_D_SAMECENTER | 8409.1 ± 40.7 | 8359.4 ± 49.4 | 7281.0 ± 55.0 | 1.01 ± 0.01 | **1.15** ± 0.01 | 1.08 | 1.14 | 1.16 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_J_P_SAMECENTER | 5846.6 ± 36.0 | 5960.1 ± 9.8 | 4707.7 ± 95.2 | 0.98 ± 0.01 | **1.24** ± 0.03 | 1.12 | 1.19 | 1.23 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |
| HRR_P_J_SAMECENTER | 5921.7 ± 73.2 | 5915.0 ± 89.6 | 5075.5 ± 272.9 | 1.00 ± 0.02 | **1.17** ± 0.06 | 1.11 | 1.21 | 1.20 | 1.8e-16 / 4.0e-16 | 3.1e-16 / 6.9e-16 |

#### GCC 15.2.1, double, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 110.4 ± 9.9 | 111.9 ± 12.1 | 106.4 ± 2.4 | 0.99 ± 0.14 | **1.04** ± 0.10 | 0.96 | 1.06 | 1.06 | 1.7e-16 / 1.7e-16 | 1.7e-16 / 1.7e-16 |
| VRR_P_S | 1045.1 ± 93.9 | 1036.4 ± 6.0 | 1027.9 ± 10.1 | 1.01 ± 0.09 | **1.02** ± 0.09 | 1.01 | 1.01 | 1.05 | 2.5e-16 / 2.9e-16 | 2.5e-16 / 2.9e-16 |
| VRR_S_P | 1017.4 ± 34.8 | 1093.7 ± 70.3 | 1087.2 ± 37.2 | 0.93 ± 0.07 | **0.94** ± 0.05 | 0.97 | 0.97 | 1.03 | 2.7e-16 / 2.5e-16 | 2.7e-16 / 2.5e-16 |
| VRR_D_S | 1683.5 ± 195.3 | 2046.5 ± 162.2 | 1731.8 ± 180.8 | 0.82 ± 0.12 | **0.97** ± 0.15 | 1.00 | 1.02 | 1.12 | 2.2e-16 / 3.7e-16 | 2.2e-16 / 3.7e-16 |
| VRR_P_P | 2330.2 ± 37.0 | 1782.7 ± 171.1 | 2237.6 ± 282.2 | 1.31 ± 0.13 | **1.04** ± 0.13 | 1.09 | 1.12 | 1.25 | 4.1e-16 / 3.0e-16 | 2.7e-16 / 4.5e-16 |
| VRR_S_D | 1763.1 ± 188.1 | 1530.0 ± 114.2 | 1571.8 ± 136.7 | 1.15 ± 0.15 | **1.12** ± 0.15 | 1.16 | 1.14 | 1.09 | 3.8e-16 / 2.2e-16 | 3.8e-16 / 2.2e-16 |
| VRR_D_P | 3776.2 ± 236.6 | 3439.1 ± 390.2 | 3215.3 ± 272.4 | 1.10 ± 0.14 | **1.17** ± 0.12 | 1.13 | 1.13 | 1.13 | 2.1e-16 / 3.4e-16 | 2.1e-16 / 4.1e-16 |
| VRR_F_S | 2693.2 ± 258.5 | 2741.1 ± 456.2 | 2509.9 ± 406.1 | 0.98 ± 0.19 | **1.07** ± 0.20 | 1.25 | 1.18 | 1.24 | 2.7e-16 / 2.5e-16 | 2.7e-16 / 2.2e-16 |
| VRR_P_D | 3628.8 ± 194.4 | 3266.0 ± 369.1 | 3297.6 ± 138.0 | 1.11 ± 0.14 | **1.10** ± 0.07 | 1.07 | 1.06 | 1.20 | 1.9e-16 / 3.0e-16 | 2.4e-16 / 2.9e-16 |
| VRR_S_F | 2543.4 ± 279.3 | 2498.3 ± 299.7 | 2455.0 ± 260.9 | 1.02 ± 0.17 | **1.04** ± 0.16 | 1.09 | 1.07 | 1.21 | 2.6e-16 / 3.0e-16 | 3.4e-16 / 3.0e-16 |
| VRR_D_D | 15285.4 ± 409.8 | 12047.7 ± 523.9 | 6458.5 ± 47.7 | 1.27 ± 0.06 | **2.37** ± 0.07 | 1.57 | 1.86 | 2.37 | 2.7e-16 / 3.8e-16 | 3.8e-16 / 3.8e-16 |
| VRR_F_P | 12333.3 ± 862.5 | 6964.5 ± 152.2 | 4958.1 ± 149.1 | 1.77 ± 0.13 | **2.49** ± 0.19 | 2.34 | 2.49 | 2.37 | 2.7e-16 / 3.6e-16 | 2.0e-16 / 2.8e-16 |
| VRR_G_S | 4664.7 ± 548.6 | 4130.0 ± 122.5 | 3987.9 ± 1008.0 | 1.13 ± 0.14 | **1.17** ± 0.33 | 1.23 | 1.30 | 1.36 | 2.4e-16 / 2.4e-16 | 2.5e-16 / 3.5e-16 |
| VRR_P_F | 10825.8 ± 275.7 | 7567.8 ± 142.1 | 5452.2 ± 234.2 | 1.43 ± 0.05 | **1.99** ± 0.10 | 1.49 | 1.89 | 1.96 | 3.4e-16 / 3.2e-16 | 2.7e-16 / 3.2e-16 |
| VRR_S_G | 4985.2 ± 690.4 | 4806.1 ± 200.0 | 3601.2 ± 297.9 | 1.04 ± 0.15 | **1.38** ± 0.22 | 1.51 | 1.50 | 1.52 | 3.8e-16 / 3.2e-16 | 2.9e-16 / 3.1e-16 |
| VRR_D_F | 38071.9 ± 1034.6 | 25085.8 ± 429.5 | 14292.6 ± 267.1 | 1.52 ± 0.05 | **2.66** ± 0.09 | 1.55 | 1.78 | 2.68 | 2.8e-16 / 4.7e-16 | 4.2e-16 / 3.8e-16 |
| VRR_F_D | 37689.7 ± 1174.4 | 27218.8 ± 1104.4 | 12686.6 ± 243.7 | 1.38 ± 0.07 | **2.97** ± 0.11 | 1.78 | 1.86 | 3.06 | 2.9e-16 / 3.9e-16 | 4.8e-16 / 5.1e-16 |
| VRR_G_P | 33039.8 ± 2519.6 | 18493.6 ± 818.2 | 9605.0 ± 284.3 | 1.79 ± 0.16 | **3.44** ± 0.28 | 2.29 | 2.81 | 3.52 | 2.7e-16 / 4.6e-16 | 2.7e-16 / 3.4e-16 |
| VRR_H_S | 8311.4 ± 372.2 | 9558.7 ± 118.1 | 6501.7 ± 416.1 | 0.87 ± 0.04 | **1.28** ± 0.10 | 1.29 | 1.26 | 1.32 | 2.5e-16 / 2.1e-16 | 3.2e-16 / 2.8e-16 |
| VRR_P_G | 27853.2 ± 811.5 | 19782.9 ± 261.4 | 9836.5 ± 328.1 | 1.41 ± 0.05 | **2.83** ± 0.13 | 1.62 | 1.97 | 2.83 | 3.2e-16 / 4.0e-16 | 3.5e-16 / 4.0e-16 |
| VRR_S_H | 9462.1 ± 219.9 | 8833.0 ± 261.8 | 6485.1 ± 529.9 | 1.07 ± 0.04 | **1.46** ± 0.12 | 1.40 | 1.38 | 1.44 | 3.4e-16 / 4.4e-16 | 3.4e-16 / 4.0e-16 |
| VRR_D_G | 68108.7 ± 1825.6 | 48511.0 ± 310.7 | 35548.7 ± 2394.8 | 1.40 ± 0.04 | **1.92** ± 0.14 | 1.60 | 1.64 | 2.01 | 2.2e-16 / 4.0e-16 | 4.1e-16 / 3.4e-16 |
| VRR_F_F | 100114.0 ± 1297.6 | 63071.0 ± 539.2 | 30635.3 ± 1917.0 | 1.59 ± 0.02 | **3.27** ± 0.21 | 2.26 | 2.54 | 3.47 | 1.9e-16 / 5.8e-16 | 2.0e-16 / 3.8e-16 |
| VRR_G_D | 87810.3 ± 12662.7 | 46739.3 ± 437.7 | 25332.2 ± 1365.8 | 1.88 ± 0.27 | **3.47** ± 0.53 | 2.25 | 2.61 | 3.43 | 1.5e-16 / 5.5e-16 | 2.0e-16 / 4.4e-16 |
| VRR_H_P | 51764.0 ± 361.3 | 33186.5 ± 1184.0 | 14755.1 ± 207.7 | 1.56 ± 0.06 | **3.51** ± 0.06 | 2.00 | 2.18 | 3.43 | 2.1e-16 / 4.1e-16 | 2.2e-16 / 4.0e-16 |
| VRR_I_S | 17496.0 ± 401.2 | 16988.8 ± 307.3 | 9667.8 ± 98.8 | 1.03 ± 0.03 | **1.81** ± 0.05 | 1.44 | 1.72 | 1.78 | 1.9e-16 / 2.1e-16 | 2.4e-16 / 2.3e-16 |
| VRR_P_H | 42072.2 ± 465.1 | 32479.4 ± 153.7 | 17333.6 ± 505.2 | 1.30 ± 0.02 | **2.43** ± 0.08 | 1.49 | 1.58 | 2.40 | 2.6e-16 / 5.0e-16 | 1.7e-16 / 5.1e-16 |
| VRR_S_I | 18842.1 ± 511.2 | 16898.8 ± 375.9 | 10039.5 ± 85.1 | 1.11 ± 0.04 | **1.88** ± 0.05 | 1.72 | 1.91 | 1.87 | 1.5e-16 / 3.6e-16 | 1.6e-16 / 5.5e-16 |
| VRR_D_H | 144257.7 ± 1112.6 | 70290.5 ± 867.2 | 61052.3 ± 1393.3 | 2.05 ± 0.03 | **2.36** ± 0.06 | 2.11 | 2.31 | 2.36 | 2.8e-16 / 3.7e-16 | 3.7e-16 / 4.8e-16 |
| VRR_F_G | 200891.0 ± 805.4 | 118984.1 ± 320.3 | 42222.6 ± 2333.4 | 1.69 ± 0.01 | **4.76** ± 0.26 | 2.68 | 3.14 | 4.79 | 1.5e-16 / 6.9e-16 | 2.4e-16 / 5.5e-16 |
| VRR_G_F | 246545.8 ± 820.8 | 118647.1 ± 759.3 | 54741.2 ± 33565.8 | 2.08 ± 0.01 | **4.50** ± 2.76 | 3.41 | 4.52 | 6.89 | 2.2e-16 / 4.3e-16 | 2.8e-16 / 5.2e-16 |
| VRR_H_D | 217107.1 ± 235.6 | 71536.1 ± 318.8 | 37745.1 ± 858.4 | 3.03 ± 0.01 | **5.75** ± 0.13 | 3.79 | 4.73 | 5.60 | 2.3e-16 / 5.9e-16 | 2.0e-16 / 5.7e-16 |
| VRR_I_P | 126429.2 ± 731.4 | 53421.3 ± 807.3 | 25564.2 ± 1619.8 | 2.37 ± 0.04 | **4.95** ± 0.31 | 3.13 | 3.82 | 4.97 | 1.7e-16 / 5.0e-16 | 2.5e-16 / 4.0e-16 |
| VRR_J_S | 29875.5 ± 1000.0 | 32552.7 ± 2117.8 | 15667.0 ± 139.5 | 0.92 ± 0.07 | **1.91** ± 0.07 | 1.56 | 1.80 | 1.96 | 1.6e-16 / 2.5e-16 | 2.4e-16 / 2.1e-16 |
| VRR_P_I | 69719.5 ± 1264.7 | 52598.4 ± 741.8 | 32265.3 ± 1741.9 | 1.33 ± 0.03 | **2.16** ± 0.12 | 1.62 | 1.77 | 2.24 | 2.4e-16 / 3.8e-16 | 2.1e-16 / 3.8e-16 |
| VRR_S_J | 32123.1 ± 368.9 | 33367.0 ± 659.8 | 22466.2 ± 11157.0 | 0.96 ± 0.02 | **1.43** ± 0.71 | 1.57 | 1.94 | 2.06 | 1.7e-16 / 4.3e-16 | 1.7e-16 / 5.1e-16 |
| VRR_D_I | 249099.2 ± 284.6 | 102388.0 ± 1502.3 | 72480.0 ± 11817.1 | 2.43 ± 0.04 | **3.44** ± 0.56 | 2.57 | 2.88 | 3.05 | 2.5e-16 / 4.8e-16 | 3.3e-16 / 4.7e-16 |
| VRR_F_H | 389936.9 ± 824.6 | 178797.7 ± 583.1 | 83483.9 ± 14120.3 | 2.18 ± 0.01 | **4.67** ± 0.79 | 2.79 | 3.17 | 4.11 | 1.8e-16 / 5.2e-16 | 1.8e-16 / 4.8e-16 |
| VRR_G_G | 519232.6 ± 136691.4 | 277733.9 ± 481.6 | 73315.2 ± 3848.0 | 1.87 ± 0.49 | **7.08** ± 1.90 | 3.88 | 5.31 | 7.23 | 2.7e-16 / 5.2e-16 | 1.8e-16 / 1.1e-15 |
| VRR_H_F | 446098.3 ± 3535.2 | 180451.4 ± 1081.3 | 58991.6 ± 3475.2 | 2.47 ± 0.02 | **7.56** ± 0.45 | 3.87 | 5.50 | 7.99 | 1.8e-16 / 6.6e-16 | 2.3e-16 / 5.6e-16 |
| VRR_I_D | 394057.2 ± 9180.8 | 105540.0 ± 1464.3 | 44696.7 ± 1995.3 | 3.73 ± 0.10 | **8.82** ± 0.44 | 4.32 | 6.58 | 7.94 | 1.3e-16 / 6.2e-16 | 3.4e-16 / 7.1e-16 |
| VRR_J_P | 209639.3 ± 416.3 | 77038.9 ± 897.4 | 37637.0 ± 1495.3 | 2.72 ± 0.03 | **5.57** ± 0.22 | 3.61 | 4.68 | 5.68 | 3.8e-16 / 4.4e-16 | 2.3e-16 / 6.7e-16 |
| VRR_K_S | 50957.3 ± 686.2 | 54562.6 ± 1994.9 | 22938.2 ± 266.2 | 0.93 ± 0.04 | **2.22** ± 0.04 | 1.51 | 1.80 | 2.26 | 1.7e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_P_J | 144700.5 ± 440.9 | 76572.3 ± 723.0 | 42742.4 ± 1607.7 | 1.89 ± 0.02 | **3.39** ± 0.13 | 2.52 | 2.41 | 3.09 | 2.1e-16 / 4.3e-16 | 2.1e-16 / 4.1e-16 |
| VRR_S_K | 51703.6 ± 2026.5 | 56125.4 ± 489.8 | 22898.5 ± 413.1 | 0.92 ± 0.04 | **2.26** ± 0.10 | 1.63 | 1.81 | 2.25 | 1.7e-16 / 6.1e-16 | 1.7e-16 / 6.9e-16 |
| VRR_S_S_SAMECENTER | 120.9 ± 26.3 | 125.5 ± 19.7 | 106.5 ± 1.1 | 0.96 ± 0.26 | **1.13** ± 0.25 | 0.92 | 1.03 | 1.11 | 1.7e-16 / 1.7e-16 | 1.7e-16 / 1.7e-16 |
| VRR_P_S_SAMECENTER | 937.4 ± 98.6 | 1029.4 ± 84.8 | 936.1 ± 97.0 | 0.91 ± 0.12 | **1.00** ± 0.15 | 0.87 | 0.92 | 1.00 | 1.0e-16 / 2.0e-16 | 1.0e-16 / 2.0e-16 |
| VRR_S_P_SAMECENTER | 926.0 ± 105.0 | 1015.9 ± 95.6 | 930.9 ± 91.7 | 0.91 ± 0.13 | **0.99** ± 0.15 | 0.91 | 0.92 | 0.98 | 1.0e-16 / 2.0e-16 | 1.0e-16 / 2.0e-16 |
| VRR_D_S_SAMECENTER | 1748.4 ± 55.3 | 1719.2 ± 63.4 | 1697.4 ± 92.8 | 1.02 ± 0.05 | **1.03** ± 0.07 | 1.06 | 1.06 | 1.04 | 4.1e-16 / 5.0e-16 | 4.1e-16 / 5.0e-16 |
| VRR_P_P_SAMECENTER | 2094.6 ± 202.8 | 2300.9 ± 45.2 | 2010.4 ± 155.2 | 0.91 ± 0.09 | **1.04** ± 0.13 | 1.11 | 1.08 | 1.07 | 4.1e-16 / 5.0e-16 | 4.1e-16 / 5.0e-16 |
| VRR_S_D_SAMECENTER | 1728.2 ± 45.3 | 1681.5 ± 69.0 | 1700.2 ± 81.9 | 1.03 ± 0.05 | **1.02** ± 0.06 | 1.05 | 1.06 | 1.03 | 4.1e-16 / 5.0e-16 | 4.1e-16 / 5.0e-16 |
| VRR_D_P_SAMECENTER | 3266.2 ± 332.5 | 3332.4 ± 263.3 | 3115.6 ± 122.7 | 0.98 ± 0.13 | **1.05** ± 0.11 | 0.96 | 0.97 | 1.19 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| VRR_F_S_SAMECENTER | 2618.5 ± 196.5 | 2557.6 ± 217.3 | 2597.5 ± 136.3 | 1.02 ± 0.12 | **1.01** ± 0.09 | 0.98 | 1.02 | 0.99 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| VRR_P_D_SAMECENTER | 3057.8 ± 277.1 | 3320.8 ± 240.4 | 2435.6 ± 258.7 | 0.92 ± 0.11 | **1.26** ± 0.18 | 0.86 | 0.90 | 1.27 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| VRR_S_F_SAMECENTER | 2537.0 ± 74.0 | 2486.4 ± 104.4 | 2544.6 ± 189.5 | 1.02 ± 0.05 | **1.00** ± 0.08 | 0.99 | 1.00 | 0.97 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| VRR_D_D_SAMECENTER | 6015.8 ± 370.8 | 6080.6 ± 413.6 | 4727.3 ± 109.1 | 0.99 ± 0.09 | **1.27** ± 0.08 | 0.97 | 0.99 | 1.42 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_F_P_SAMECENTER | 4958.4 ± 349.4 | 5051.1 ± 231.6 | 4228.2 ± 204.9 | 0.98 ± 0.08 | **1.17** ± 0.10 | 0.99 | 0.99 | 1.28 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_G_S_SAMECENTER | 3373.3 ± 332.4 | 3229.7 ± 288.4 | 3406.9 ± 222.5 | 1.04 ± 0.14 | **0.99** ± 0.12 | 0.99 | 1.00 | 1.18 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_P_F_SAMECENTER | 5127.5 ± 358.5 | 5050.4 ± 563.6 | 4249.7 ± 397.5 | 1.02 ± 0.13 | **1.21** ± 0.14 | 1.04 | 1.03 | 1.30 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_S_G_SAMECENTER | 3266.9 ± 179.4 | 3239.3 ± 149.9 | 3316.8 ± 142.3 | 1.01 ± 0.07 | **0.98** ± 0.07 | 0.99 | 1.00 | 1.12 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| VRR_D_F_SAMECENTER | 15676.9 ± 1532.4 | 16277.3 ± 1772.9 | 7458.6 ± 494.9 | 0.96 ± 0.14 | **2.10** ± 0.25 | 0.95 | 1.03 | 2.38 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_F_D_SAMECENTER | 15691.8 ± 1578.9 | 14397.8 ± 1099.1 | 7653.4 ± 610.4 | 1.09 ± 0.14 | **2.05** ± 0.26 | 0.96 | 0.91 | 1.98 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_G_P_SAMECENTER | 8611.9 ± 237.1 | 9587.8 ± 257.6 | 5424.9 ± 643.5 | 0.90 ± 0.03 | **1.59** ± 0.19 | 0.83 | 0.91 | 1.83 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_H_S_SAMECENTER | 4281.9 ± 325.3 | 4290.2 ± 285.8 | 3848.1 ± 348.3 | 1.00 ± 0.10 | **1.11** ± 0.13 | 1.00 | 1.01 | 1.04 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_P_G_SAMECENTER | 8858.0 ± 732.4 | 9429.3 ± 804.8 | 4831.4 ± 144.7 | 0.94 ± 0.11 | **1.83** ± 0.16 | 1.02 | 1.04 | 1.60 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_S_H_SAMECENTER | 4248.0 ± 313.6 | 4269.7 ± 288.3 | 3816.4 ± 464.6 | 0.99 ± 0.10 | **1.11** ± 0.16 | 1.00 | 1.00 | 1.08 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| VRR_D_G_SAMECENTER | 31884.9 ± 159.6 | 30941.2 ± 464.8 | 13082.9 ± 551.8 | 1.03 ± 0.02 | **2.44** ± 0.10 | 1.05 | 1.09 | 2.53 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_F_F_SAMECENTER | 33730.4 ± 2134.6 | 35573.0 ± 640.3 | 13622.0 ± 1580.1 | 0.95 ± 0.06 | **2.48** ± 0.33 | 0.93 | 0.93 | 2.66 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_G_D_SAMECENTER | 32184.6 ± 118.1 | 30855.0 ± 1421.2 | 12820.9 ± 225.6 | 1.04 ± 0.05 | **2.51** ± 0.05 | 1.05 | 1.05 | 2.51 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_H_P_SAMECENTER | 19676.1 ± 588.4 | 19230.2 ± 1436.0 | 8323.7 ± 96.0 | 1.02 ± 0.08 | **2.36** ± 0.08 | 0.99 | 1.28 | 2.34 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_I_S_SAMECENTER | 6616.7 ± 324.8 | 6862.1 ± 242.1 | 5414.3 ± 158.7 | 0.96 ± 0.06 | **1.22** ± 0.07 | 1.00 | 1.17 | 1.17 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_P_H_SAMECENTER | 19377.1 ± 326.1 | 19180.5 ± 1046.9 | 8660.5 ± 88.9 | 1.01 ± 0.06 | **2.24** ± 0.04 | 0.98 | 1.18 | 2.25 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_S_I_SAMECENTER | 6597.9 ± 301.4 | 6754.0 ± 229.1 | 5691.2 ± 278.0 | 0.98 ± 0.06 | **1.16** ± 0.08 | 1.00 | 1.21 | 1.16 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| VRR_D_H_SAMECENTER | 47664.8 ± 970.1 | 48845.1 ± 598.0 | 17053.9 ± 340.1 | 0.98 ± 0.02 | **2.79** ± 0.08 | 0.95 | 0.92 | 2.74 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_F_G_SAMECENTER | 61801.9 ± 2157.7 | 62310.2 ± 1784.3 | 17582.8 ± 293.9 | 0.99 ± 0.04 | **3.51** ± 0.14 | 0.98 | 1.01 | 3.50 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_G_F_SAMECENTER | 58730.5 ± 2449.0 | 62152.1 ± 1627.1 | 17771.3 ± 318.2 | 0.94 ± 0.05 | **3.30** ± 0.15 | 0.95 | 0.98 | 3.31 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_H_D_SAMECENTER | 48814.8 ± 400.3 | 49802.3 ± 236.8 | 18033.3 ± 1813.2 | 0.98 ± 0.01 | **2.71** ± 0.27 | 0.96 | 1.00 | 2.84 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_I_P_SAMECENTER | 31287.9 ± 523.9 | 30743.2 ± 494.7 | 15067.2 ± 424.2 | 1.02 ± 0.02 | **2.08** ± 0.07 | 1.02 | 1.14 | 2.02 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_J_S_SAMECENTER | 12502.6 ± 576.9 | 11425.4 ± 1049.7 | 7848.8 ± 211.0 | 1.09 ± 0.11 | **1.59** ± 0.09 | 1.03 | 1.19 | 1.57 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_P_I_SAMECENTER | 30060.1 ± 228.7 | 29770.6 ± 1613.2 | 16026.3 ± 901.5 | 1.01 ± 0.06 | **1.88** ± 0.11 | 0.96 | 1.07 | 1.93 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_S_J_SAMECENTER | 12696.0 ± 531.7 | 11736.7 ± 617.0 | 7732.8 ± 129.4 | 1.08 ± 0.07 | **1.64** ± 0.07 | 1.02 | 1.14 | 1.56 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| VRR_D_I_SAMECENTER | 69516.7 ± 601.1 | 69752.0 ± 1032.7 | 27603.5 ± 1291.4 | 1.00 ± 0.02 | **2.52** ± 0.12 | 0.97 | 0.97 | 2.59 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_F_H_SAMECENTER | 88858.2 ± 3105.1 | 89903.2 ± 2297.6 | 30457.8 ± 485.6 | 0.99 ± 0.04 | **2.92** ± 0.11 | 1.01 | 0.84 | 2.76 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_G_G_SAMECENTER | 95689.6 ± 1193.8 | 97850.2 ± 2485.0 | 31195.8 ± 304.4 | 0.98 ± 0.03 | **3.07** ± 0.05 | 1.00 | 0.95 | 2.91 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_H_F_SAMECENTER | 86522.1 ± 2221.7 | 86663.2 ± 2627.5 | 29561.6 ± 492.2 | 1.00 ± 0.04 | **2.93** ± 0.09 | 1.00 | 0.96 | 2.94 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_I_D_SAMECENTER | 71193.6 ± 56.2 | 72510.5 ± 521.3 | 25805.7 ± 1243.5 | 0.98 ± 0.01 | **2.76** ± 0.13 | 0.98 | 1.05 | 2.79 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_J_P_SAMECENTER | 45370.9 ± 675.3 | 45446.6 ± 1087.5 | 25550.9 ± 2534.1 | 1.00 ± 0.03 | **1.78** ± 0.18 | 0.98 | 1.05 | 1.94 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_K_S_SAMECENTER | 21357.7 ± 1108.6 | 21821.0 ± 1414.8 | 13151.1 ± 162.9 | 0.98 ± 0.08 | **1.62** ± 0.09 | 1.26 | 1.15 | 1.66 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| VRR_P_J_SAMECENTER | 43708.6 ± 797.1 | 43068.6 ± 784.1 | 24193.9 ± 1432.4 | 1.01 ± 0.03 | **1.81** ± 0.11 | 0.99 | 1.00 | 1.74 | 2.5e-16 / 4.2e-16 | 3.1e-16 / 5.8e-16 |
| VRR_S_K_SAMECENTER | 21441.7 ± 877.9 | 22035.5 ± 1166.4 | 12971.5 ± 128.8 | 0.97 ± 0.07 | **1.65** ± 0.07 | 1.19 | 1.16 | 1.63 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_P_P | 2276.0 ± 60.2 | 2191.6 ± 130.3 | 1959.9 ± 62.6 | 1.04 ± 0.07 | **1.16** ± 0.05 | 1.15 | 1.19 | 1.14 | 2.4e-16 / 5.9e-16 | 2.4e-16 / 5.9e-16 |
| HRR_D_P | 3468.2 ± 415.9 | 3510.2 ± 241.5 | 3162.1 ± 105.2 | 0.99 ± 0.14 | **1.10** ± 0.14 | 1.00 | 1.06 | 1.07 | 2.2e-16 / 5.3e-16 | 1.8e-16 / 4.6e-16 |
| HRR_P_D | 3459.7 ± 263.2 | 3507.7 ± 265.1 | 2944.4 ± 220.3 | 0.99 ± 0.11 | **1.18** ± 0.13 | 1.06 | 1.09 | 1.13 | 4.4e-16 / 1.5e-15 | 4.4e-16 / 1.5e-15 |
| HRR_D_D | 9804.7 ± 341.7 | 8106.9 ± 282.9 | 5640.7 ± 142.2 | 1.21 ± 0.06 | **1.74** ± 0.07 | 1.45 | 1.53 | 1.74 | 3.0e-16 / 4.8e-16 | 3.0e-16 / 6.1e-16 |
| HRR_F_P | 6812.8 ± 163.8 | 6088.2 ± 219.3 | 4917.3 ± 88.1 | 1.12 ± 0.05 | **1.39** ± 0.04 | 1.23 | 1.22 | 1.39 | 2.6e-16 / 6.7e-16 | 2.9e-16 / 9.3e-16 |
| HRR_P_F | 7004.7 ± 158.4 | 6329.4 ± 545.5 | 5135.6 ± 54.1 | 1.11 ± 0.10 | **1.36** ± 0.03 | 1.16 | 1.21 | 1.41 | 3.3e-16 / 1.1e-15 | 4.1e-16 / 9.4e-16 |
| HRR_D_F | 22087.8 ± 1458.0 | 23017.7 ± 1015.9 | 9019.7 ± 86.2 | 0.96 ± 0.08 | **2.45** ± 0.16 | 1.37 | 1.53 | 2.49 | 4.2e-16 / 3.3e-15 | 4.7e-16 / 3.3e-15 |
| HRR_F_D | 21584.7 ± 892.3 | 21293.2 ± 910.2 | 8926.0 ± 163.0 | 1.01 ± 0.06 | **2.42** ± 0.11 | 1.22 | 1.55 | 2.44 | 3.4e-16 / 8.7e-16 | 5.5e-16 / 7.3e-16 |
| HRR_G_P | 14819.8 ± 179.6 | 12812.0 ± 150.6 | 7774.1 ± 120.6 | 1.16 ± 0.02 | **1.91** ± 0.04 | 1.37 | 1.51 | 1.88 | 2.7e-16 / 7.8e-16 | 4.0e-16 / 6.4e-16 |
| HRR_P_G | 15258.8 ± 216.0 | 15578.5 ± 345.3 | 7860.2 ± 130.8 | 0.98 ± 0.03 | **1.94** ± 0.04 | 1.32 | 1.45 | 1.91 | 3.0e-16 / 1.1e-15 | 3.8e-16 / 1.1e-15 |
| HRR_D_G | 34020.5 ± 1054.7 | 33155.4 ± 1358.6 | 15235.5 ± 262.1 | 1.03 ± 0.05 | **2.23** ± 0.08 | 1.12 | 1.29 | 2.23 | 3.5e-16 / 1.7e-15 | 2.3e-16 / 2.1e-15 |
| HRR_F_F | 36350.9 ± 650.2 | 39237.0 ± 590.9 | 17214.1 ± 536.9 | 0.93 ± 0.02 | **2.11** ± 0.08 | 1.04 | 1.28 | 2.09 | 1.9e-16 / 7.9e-16 | 1.9e-16 / 7.8e-16 |
| HRR_G_D | 33859.3 ± 457.8 | 36094.3 ± 332.2 | 15210.5 ± 287.8 | 0.94 ± 0.02 | **2.23** ± 0.05 | 1.16 | 1.28 | 2.21 | 3.0e-16 / 7.8e-16 | 2.3e-16 / 8.9e-16 |
| HRR_H_P | 31183.6 ± 1440.2 | 30659.1 ± 714.7 | 12942.4 ± 139.3 | 1.02 ± 0.05 | **2.41** ± 0.11 | 1.27 | 1.40 | 2.44 | 2.3e-16 / 7.5e-16 | 2.3e-16 / 7.5e-16 |
| HRR_P_H | 33478.2 ± 1473.4 | 30319.6 ± 2804.2 | 13256.8 ± 333.7 | 1.10 ± 0.11 | **2.53** ± 0.13 | 1.35 | 1.47 | 2.58 | 2.2e-16 / 8.6e-16 | 1.8e-16 / 1.1e-15 |
| HRR_D_H | 53561.7 ± 1011.0 | 55329.7 ± 821.3 | 26682.7 ± 189.6 | 0.97 ± 0.02 | **2.01** ± 0.04 | 1.13 | 1.25 | 2.00 | 3.6e-16 / 1.6e-15 | 3.1e-16 / 2.0e-15 |
| HRR_F_G | 65790.3 ± 1043.9 | 63995.7 ± 1421.9 | 29406.7 ± 2294.8 | 1.03 ± 0.03 | **2.24** ± 0.18 | 1.17 | 1.37 | 2.20 | 4.0e-16 / 4.9e-15 | 5.9e-16 / 6.2e-15 |
| HRR_G_F | 66912.0 ± 955.8 | 64004.3 ± 1167.1 | 29106.3 ± 2321.4 | 1.05 ± 0.02 | **2.30** ± 0.19 | 1.22 | 1.39 | 2.42 | 2.2e-16 / 8.6e-16 | 1.6e-16 / 9.6e-16 |
| HRR_H_D | 50721.3 ± 413.9 | 54053.4 ± 551.4 | 27091.1 ± 2189.0 | 0.94 ± 0.01 | **1.87** ± 0.15 | 1.07 | 1.17 | 1.97 | 3.1e-16 / 1.1e-15 | 2.0e-16 / 1.3e-15 |
| HRR_I_P | 43021.1 ± 955.2 | 47042.1 ± 758.2 | 20780.8 ± 266.2 | 0.91 ± 0.03 | **2.07** ± 0.05 | 1.21 | 1.36 | 2.00 | 2.5e-16 / 7.9e-16 | 2.5e-16 / 5.5e-16 |
| HRR_P_I | 45212.5 ± 1575.3 | 45932.7 ± 756.6 | 20712.0 ± 324.0 | 0.98 ± 0.04 | **2.18** ± 0.08 | 1.22 | 1.38 | 2.15 | 3.5e-16 / 7.2e-16 | 2.4e-16 / 5.8e-16 |
| HRR_D_I | 87583.1 ± 1055.0 | 83985.7 ± 354.1 | 38898.1 ± 1732.5 | 1.04 ± 0.01 | **2.25** ± 0.10 | 1.31 | 1.54 | 2.15 | 2.5e-16 / 1.7e-15 | 2.0e-16 / 1.9e-15 |
| HRR_F_H | 99321.9 ± 1403.7 | 97647.5 ± 2795.7 | 38703.7 ± 2889.8 | 1.02 ± 0.03 | **2.57** ± 0.20 | 1.22 | 1.45 | 2.52 | 2.3e-16 / 3.5e-15 | 2.4e-16 / 4.0e-15 |
| HRR_G_G | 108940.1 ± 1151.7 | 116813.5 ± 13392.6 | 41676.7 ± 1268.9 | 0.93 ± 0.11 | **2.61** ± 0.08 | 1.18 | 1.51 | 2.54 | 1.9e-16 / 8.8e-16 | 1.9e-16 / 9.4e-16 |
| HRR_H_F | 99885.1 ± 1457.6 | 101311.5 ± 3807.3 | 39865.0 ± 2936.0 | 0.99 ± 0.04 | **2.51** ± 0.19 | 1.21 | 1.45 | 2.50 | 3.5e-16 / 1.4e-15 | 2.1e-16 / 1.0e-15 |
| HRR_I_D | 86548.5 ± 793.9 | 82874.6 ± 1758.8 | 36987.3 ± 1701.5 | 1.04 ± 0.02 | **2.34** ± 0.11 | 1.30 | 1.51 | 2.22 | 2.1e-16 / 1.2e-15 | 2.4e-16 / 9.6e-16 |
| HRR_J_P | 67762.6 ± 1845.6 | 69416.6 ± 698.3 | 33861.5 ± 2927.6 | 0.98 ± 0.03 | **2.00** ± 0.18 | 1.34 | 1.48 | 2.14 | 2.1e-16 / 7.4e-16 | 3.0e-16 / 7.4e-16 |
| HRR_P_J | 65990.9 ± 1443.8 | 69878.0 ± 783.8 | 32746.1 ± 1707.8 | 0.94 ± 0.02 | **2.02** ± 0.11 | 1.29 | 1.46 | 2.06 | 2.1e-16 / 1.1e-15 | 1.8e-16 / 8.8e-16 |
| HRR_P_P_SAMECENTER | 1814.8 ± 172.3 | 1888.6 ± 124.2 | 1639.0 ± 50.3 | 0.96 ± 0.11 | **1.11** ± 0.11 | 1.10 | 1.06 | 1.08 | 4.1e-16 / 5.0e-16 | 4.1e-16 / 5.0e-16 |
| HRR_D_P_SAMECENTER | 2856.3 ± 151.1 | 2819.6 ± 46.0 | 2387.0 ± 58.2 | 1.01 ± 0.06 | **1.20** ± 0.07 | 0.99 | 1.00 | 1.04 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| HRR_P_D_SAMECENTER | 2738.1 ± 141.9 | 2857.8 ± 55.5 | 2436.7 ± 56.4 | 0.96 ± 0.05 | **1.12** ± 0.06 | 0.95 | 0.95 | 1.16 | 2.0e-16 / 2.7e-16 | 2.0e-16 / 2.7e-16 |
| HRR_D_D_SAMECENTER | 3620.5 ± 92.6 | 3807.1 ± 100.4 | 3121.2 ± 9.1 | 0.95 ± 0.03 | **1.16** ± 0.03 | 0.97 | 0.97 | 1.17 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| HRR_F_P_SAMECENTER | 3577.9 ± 173.7 | 3752.1 ± 44.0 | 2569.1 ± 38.3 | 0.95 ± 0.05 | **1.39** ± 0.07 | 0.95 | 0.96 | 1.24 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| HRR_P_F_SAMECENTER | 3471.0 ± 79.7 | 3596.8 ± 125.1 | 2932.2 ± 144.9 | 0.97 ± 0.04 | **1.18** ± 0.06 | 0.98 | 0.98 | 1.20 | 2.8e-16 / 4.1e-16 | 2.8e-16 / 4.1e-16 |
| HRR_D_F_SAMECENTER | 5485.5 ± 303.9 | 5394.8 ± 370.3 | 5026.2 ± 37.5 | 1.02 ± 0.09 | **1.09** ± 0.06 | 0.99 | 0.99 | 1.08 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| HRR_F_D_SAMECENTER | 5381.2 ± 28.7 | 5327.3 ± 80.9 | 4847.1 ± 207.7 | 1.01 ± 0.02 | **1.11** ± 0.05 | 0.98 | 0.99 | 1.07 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| HRR_G_P_SAMECENTER | 5351.0 ± 461.0 | 5405.3 ± 637.3 | 4189.8 ± 121.4 | 0.99 ± 0.14 | **1.28** ± 0.12 | 0.99 | 1.00 | 1.23 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| HRR_P_G_SAMECENTER | 4953.4 ± 280.0 | 5055.6 ± 368.1 | 4355.9 ± 40.2 | 0.98 ± 0.09 | **1.14** ± 0.07 | 0.97 | 0.99 | 1.14 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.4e-16 |
| HRR_D_G_SAMECENTER | 10124.2 ± 89.8 | 9067.7 ± 516.7 | 7730.9 ± 180.2 | 1.12 ± 0.06 | **1.31** ± 0.03 | 1.02 | 1.22 | 1.34 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_F_F_SAMECENTER | 9676.4 ± 67.7 | 9618.6 ± 57.4 | 8001.7 ± 45.5 | 1.01 ± 0.01 | **1.21** ± 0.01 | 0.98 | 1.13 | 1.21 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_G_D_SAMECENTER | 9977.4 ± 107.9 | 8745.5 ± 117.4 | 7642.4 ± 105.2 | 1.14 ± 0.02 | **1.31** ± 0.02 | 1.07 | 1.20 | 1.28 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_H_P_SAMECENTER | 8615.9 ± 140.4 | 8011.5 ± 158.5 | 6883.5 ± 174.0 | 1.08 ± 0.03 | **1.25** ± 0.04 | 0.98 | 1.17 | 1.27 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_P_H_SAMECENTER | 8563.4 ± 42.7 | 7841.9 ± 104.7 | 6788.3 ± 33.6 | 1.09 ± 0.02 | **1.26** ± 0.01 | 1.04 | 1.24 | 1.26 | 1.4e-16 / 4.2e-16 | 1.9e-16 / 4.7e-16 |
| HRR_D_H_SAMECENTER | 16395.8 ± 498.8 | 13932.2 ± 781.1 | 12258.9 ± 29.7 | 1.18 ± 0.08 | **1.34** ± 0.04 | 1.10 | 1.16 | 1.31 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_F_G_SAMECENTER | 16460.5 ± 715.1 | 17925.0 ± 842.0 | 12747.6 ± 112.8 | 0.92 ± 0.06 | **1.29** ± 0.06 | 1.01 | 1.08 | 1.28 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_G_F_SAMECENTER | 16883.2 ± 672.4 | 16069.9 ± 1447.5 | 13001.6 ± 334.2 | 1.05 ± 0.10 | **1.30** ± 0.06 | 1.16 | 0.98 | 1.30 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_H_D_SAMECENTER | 16581.9 ± 339.5 | 16389.7 ± 530.3 | 11978.2 ± 154.2 | 1.01 ± 0.04 | **1.38** ± 0.03 | 1.04 | 1.18 | 1.39 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_I_P_SAMECENTER | 14296.0 ± 510.3 | 13900.4 ± 456.0 | 10393.3 ± 322.9 | 1.03 ± 0.05 | **1.38** ± 0.07 | 0.95 | 1.15 | 1.34 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_P_I_SAMECENTER | 14223.0 ± 514.6 | 13767.7 ± 316.8 | 10153.4 ± 217.6 | 1.03 ± 0.04 | **1.40** ± 0.06 | 1.01 | 1.04 | 1.38 | 1.8e-16 / 3.4e-16 | 1.8e-16 / 3.4e-16 |
| HRR_D_I_SAMECENTER | 26651.3 ± 805.4 | 30715.0 ± 775.9 | 17973.4 ± 147.5 | 0.87 ± 0.03 | **1.48** ± 0.05 | 1.10 | 1.13 | 1.49 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_F_H_SAMECENTER | 27063.8 ± 120.1 | 33216.7 ± 1168.0 | 20564.1 ± 1077.3 | 0.81 ± 0.03 | **1.32** ± 0.07 | 1.05 | 1.03 | 1.31 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_G_G_SAMECENTER | 29539.7 ± 553.9 | 34973.9 ± 332.5 | 21437.2 ± 1292.6 | 0.84 ± 0.02 | **1.38** ± 0.09 | 0.98 | 1.12 | 1.37 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_H_F_SAMECENTER | 28195.1 ± 531.9 | 32409.5 ± 732.6 | 19424.0 ± 312.7 | 0.87 ± 0.03 | **1.45** ± 0.04 | 1.10 | 1.07 | 1.46 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_I_D_SAMECENTER | 27242.1 ± 533.7 | 31922.7 ± 777.8 | 18387.5 ± 489.5 | 0.85 ± 0.03 | **1.48** ± 0.05 | 1.12 | 1.13 | 1.52 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_J_P_SAMECENTER | 24027.2 ± 327.9 | 28641.1 ± 810.4 | 15303.9 ± 477.8 | 0.84 ± 0.03 | **1.57** ± 0.05 | 1.13 | 1.06 | 1.59 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |
| HRR_P_J_SAMECENTER | 22984.7 ± 553.1 | 28741.0 ± 566.3 | 15643.8 ± 595.7 | 0.80 ± 0.02 | **1.47** ± 0.07 | 1.05 | 1.06 | 1.45 | 2.5e-16 / 4.2e-16 | 2.5e-16 / 4.4e-16 |

#### GCC 15.2.1, float, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 4.9 ± 0.3 | 5.0 ± 0.3 | 4.7 ± 0.1 | 0.98 ± 0.09 | **1.06** ± 0.07 | 0.94 | 0.99 | 1.02 | 0.0e+00 / 0.0e+00 | 0.0e+00 / 0.0e+00 |
| VRR_P_S | 26.9 ± 0.3 | 24.5 ± 1.3 | 24.4 ± 1.0 | 1.10 ± 0.06 | **1.10** ± 0.04 | 1.09 | 1.11 | 1.06 | 4.3e-08 / 2.0e-08 | 4.3e-08 / 2.0e-08 |
| VRR_S_P | 24.6 ± 1.1 | 23.5 ± 1.2 | 24.1 ± 0.7 | 1.05 ± 0.07 | **1.02** ± 0.06 | 1.03 | 1.04 | 0.99 | 4.7e-08 / 7.9e-08 | 4.7e-08 / 7.9e-08 |
| VRR_D_S | 34.7 ± 0.4 | 34.7 ± 0.5 | 35.0 ± 0.7 | 1.00 ± 0.02 | **0.99** ± 0.02 | 1.03 | 1.06 | 0.92 | 5.8e-08 / 4.3e-08 | 8.6e-08 / 4.3e-08 |
| VRR_P_P | 48.9 ± 6.9 | 39.6 ± 2.9 | 37.7 ± 1.3 | 1.24 ± 0.20 | **1.30** ± 0.19 | 1.20 | 1.24 | 1.17 | 6.2e-08 / 1.5e-07 | 5.5e-08 / 8.2e-08 |
| VRR_S_D | 33.1 ± 3.9 | 34.0 ± 2.2 | 31.8 ± 2.2 | 0.97 ± 0.13 | **1.04** ± 0.14 | 1.03 | 1.03 | 0.92 | 8.3e-08 / 1.5e-07 | 6.3e-08 / 9.1e-08 |
| VRR_D_P | 148.6 ± 2.0 | 100.9 ± 0.5 | 98.0 ± 3.5 | 1.47 ± 0.02 | **1.52** ± 0.06 | 1.56 | 1.55 | 1.46 | 6.9e-08 / 1.4e-07 | 7.3e-08 / 9.2e-08 |
| VRR_F_S | 81.2 ± 2.7 | 81.9 ± 2.1 | 71.3 ± 2.6 | 0.99 ± 0.04 | **1.14** ± 0.06 | 1.15 | 1.15 | 1.15 | 6.0e-08 / 7.0e-08 | 5.9e-08 / 7.0e-08 |
| VRR_P_D | 137.5 ± 5.1 | 102.6 ± 1.1 | 105.0 ± 2.9 | 1.34 ± 0.05 | **1.31** ± 0.06 | 1.34 | 1.35 | 1.33 | 6.9e-08 / 1.9e-07 | 7.5e-08 / 1.1e-07 |
| VRR_S_F | 76.7 ± 0.4 | 77.9 ± 1.1 | 69.0 ± 1.6 | 0.98 ± 0.02 | **1.11** ± 0.03 | 1.12 | 1.12 | 1.13 | 1.1e-07 / 1.5e-07 | 1.1e-07 / 1.5e-07 |
| VRR_D_D | 634.9 ± 27.0 | 438.4 ± 19.0 | 259.9 ± 9.1 | 1.45 ± 0.09 | **2.44** ± 0.13 | 1.97 | 2.46 | 2.45 | 8.4e-08 / 1.4e-07 | 1.2e-07 / 1.3e-07 |
| VRR_F_P | 488.6 ± 16.4 | 236.1 ± 1.2 | 189.3 ± 0.3 | 2.07 ± 0.07 | **2.58** ± 0.09 | 2.44 | 2.59 | 2.57 | 6.9e-08 / 8.3e-08 | 6.1e-08 / 6.8e-08 |
| VRR_G_S | 171.2 ± 3.3 | 181.4 ± 1.4 | 137.9 ± 1.1 | 0.94 ± 0.02 | **1.24** ± 0.03 | 1.24 | 1.23 | 1.22 | 7.5e-08 / 9.1e-08 | 6.1e-08 / 9.1e-08 |
| VRR_P_F | 421.3 ± 12.9 | 241.4 ± 3.0 | 217.2 ± 8.8 | 1.75 ± 0.06 | **1.94** ± 0.10 | 1.85 | 1.89 | 1.93 | 8.3e-08 / 1.6e-07 | 9.8e-08 / 2.0e-07 |
| VRR_S_G | 171.7 ± 0.5 | 182.6 ± 3.1 | 141.1 ± 2.7 | 0.94 ± 0.02 | **1.22** ± 0.02 | 1.21 | 1.21 | 1.20 | 9.3e-08 / 1.7e-07 | 6.4e-08 / 2.3e-07 |
| VRR_D_F | 1498.6 ± 32.3 | 827.2 ± 16.7 | 626.2 ± 15.8 | 1.81 ± 0.05 | **2.39** ± 0.08 | 2.15 | 2.24 | 2.39 | 1.1e-07 / 2.7e-07 | 1.9e-07 / 2.1e-07 |
| VRR_F_D | 1624.6 ± 40.7 | 893.6 ± 8.7 | 502.2 ± 13.0 | 1.82 ± 0.05 | **3.23** ± 0.12 | 2.90 | 3.22 | 3.28 | 1.0e-07 / 1.3e-07 | 1.1e-07 / 1.2e-07 |
| VRR_G_P | 1152.8 ± 26.0 | 576.7 ± 2.9 | 350.7 ± 8.1 | 2.00 ± 0.05 | **3.29** ± 0.11 | 2.93 | 3.33 | 3.32 | 8.2e-08 / 6.1e-08 | 8.2e-08 / 1.7e-07 |
| VRR_H_S | 387.9 ± 7.6 | 376.6 ± 8.8 | 262.8 ± 0.7 | 1.03 ± 0.03 | **1.48** ± 0.03 | 1.49 | 1.49 | 1.48 | 6.0e-08 / 1.2e-07 | 6.0e-08 / 7.4e-08 |
| VRR_P_G | 987.4 ± 37.7 | 574.1 ± 5.8 | 508.8 ± 5.8 | 1.72 ± 0.07 | **1.94** ± 0.08 | 1.91 | 1.93 | 1.92 | 8.7e-08 / 2.5e-07 | 1.3e-07 / 2.5e-07 |
| VRR_S_H | 393.4 ± 4.7 | 371.8 ± 1.6 | 263.1 ± 1.7 | 1.06 ± 0.01 | **1.50** ± 0.02 | 1.52 | 1.52 | 1.52 | 1.2e-07 / 2.2e-07 | 1.2e-07 / 2.8e-07 |
| VRR_D_G | 3075.3 ± 28.8 | 1477.8 ± 14.5 | 1412.7 ± 18.9 | 2.08 ± 0.03 | **2.18** ± 0.04 | 2.09 | 1.28 | 2.19 | 1.2e-07 / 2.8e-07 | 7.5e-08 / 3.5e-07 |
| VRR_F_F | 4324.6 ± 9.8 | 2249.4 ± 14.7 | 1335.9 ± 4.0 | 1.92 ± 0.01 | **3.24** ± 0.01 | 3.43 | 3.22 | 3.23 | 1.0e-07 / 1.9e-07 | 8.1e-08 / 2.3e-07 |
| VRR_G_D | 3788.2 ± 21.0 | 1468.3 ± 7.9 | 1056.0 ± 7.9 | 2.58 ± 0.02 | **3.59** ± 0.03 | 3.75 | 3.63 | 3.63 | 8.1e-08 / 1.1e-07 | 1.3e-07 / 1.6e-07 |
| VRR_H_P | 2621.8 ± 6.1 | 1042.7 ± 3.7 | 576.8 ± 6.6 | 2.51 ± 0.01 | **4.55** ± 0.05 | 3.72 | 4.46 | 4.57 | 1.1e-07 / 1.1e-07 | 7.5e-08 / 6.8e-08 |
| VRR_I_S | 743.4 ± 5.0 | 715.6 ± 10.9 | 409.0 ± 3.5 | 1.04 ± 0.02 | **1.82** ± 0.02 | 1.63 | 1.80 | 1.83 | 1.1e-07 / 7.7e-08 | 8.5e-08 / 8.3e-08 |
| VRR_P_H | 2001.6 ± 41.8 | 997.9 ± 6.3 | 813.7 ± 36.7 | 2.01 ± 0.04 | **2.46** ± 0.12 | 2.26 | 2.44 | 2.45 | 1.6e-07 / 2.6e-07 | 1.1e-07 / 3.0e-07 |
| VRR_S_I | 750.0 ± 20.9 | 710.2 ± 12.7 | 412.1 ± 3.3 | 1.06 ± 0.03 | **1.82** ± 0.05 | 1.64 | 1.83 | 1.78 | 1.3e-07 / 2.9e-07 | 7.2e-08 / 3.3e-07 |
| VRR_D_H | 6624.2 ± 9.9 | 2344.2 ± 41.7 | 2633.1 ± 25.0 | 2.83 ± 0.05 | **2.52** ± 0.02 | 2.61 | 2.51 | 2.39 | 1.1e-07 / 2.8e-07 | 9.6e-08 / 2.7e-07 |
| VRR_F_G | 11680.7 ± 2187.0 | 4897.6 ± 242.0 | 2502.1 ± 7.1 | 2.38 ± 0.46 | **4.67** ± 0.87 | 4.49 | 4.70 | 4.70 | 1.3e-07 / 2.5e-07 | 1.7e-07 / 4.2e-07 |
| VRR_G_F | 12972.0 ± 2090.3 | 5248.4 ± 23.9 | 2145.1 ± 17.3 | 2.47 ± 0.40 | **6.05** ± 0.98 | 6.07 | 6.06 | 6.06 | 1.2e-07 / 1.8e-07 | 1.5e-07 / 2.6e-07 |
| VRR_H_D | 9618.0 ± 32.5 | 2448.5 ± 55.0 | 1608.2 ± 16.7 | 3.93 ± 0.09 | **5.98** ± 0.07 | 5.83 | 5.99 | 3.61 | 1.6e-07 / 1.8e-07 | 9.2e-08 / 1.4e-07 |
| VRR_I_P | 6194.6 ± 12.1 | 1706.9 ± 8.5 | 981.6 ± 13.0 | 3.63 ± 0.02 | **6.31** ± 0.08 | 5.68 | 6.27 | 6.32 | 1.2e-07 / 1.7e-07 | 8.3e-08 / 1.3e-07 |
| VRR_J_S | 1410.6 ± 59.1 | 1299.5 ± 41.6 | 658.9 ± 7.6 | 1.09 ± 0.06 | **2.14** ± 0.09 | 1.89 | 2.11 | 2.14 | 7.2e-08 / 1.5e-07 | 7.8e-08 / 1.5e-07 |
| VRR_P_I | 3438.7 ± 53.7 | 1717.1 ± 4.4 | 1260.4 ± 19.7 | 2.00 ± 0.03 | **2.73** ± 0.06 | 2.61 | 2.72 | 2.72 | 1.3e-07 / 2.6e-07 | 8.1e-08 / 3.4e-07 |
| VRR_S_J | 1419.5 ± 71.2 | 1272.8 ± 47.8 | 656.3 ± 2.4 | 1.12 ± 0.07 | **2.16** ± 0.11 | 1.90 | 2.17 | 2.16 | 9.0e-08 / 3.2e-07 | 6.5e-08 / 3.2e-07 |
| VRR_D_I | 13074.2 ± 27.1 | 4003.5 ± 81.7 | 3599.2 ± 7.1 | 3.27 ± 0.07 | **3.63** ± 0.01 | 3.85 | 3.62 | 3.63 | 1.1e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_F_H | 19487.5 ± 52.1 | 8016.3 ± 8.7 | 4959.5 ± 43.3 | 2.43 ± 0.01 | **3.93** ± 0.04 | 4.12 | 3.91 | 3.93 | 1.2e-07 / 3.2e-07 | 7.6e-08 / 7.5e-07 |
| VRR_G_G | 24131.3 ± 8.0 | 13034.6 ± 480.6 | 3915.7 ± 60.5 | 1.85 ± 0.07 | **6.16** ± 0.10 | 5.96 | 6.14 | 6.15 | 9.0e-08 / 2.7e-07 | 7.6e-08 / 4.6e-07 |
| VRR_H_F | 22413.7 ± 76.1 | 8955.1 ± 1479.8 | 3166.7 ± 40.0 | 2.50 ± 0.41 | **7.08** ± 0.09 | 6.60 | 7.08 | 7.15 | 9.6e-08 / 1.4e-07 | 7.9e-08 / 2.5e-07 |
| VRR_I_D | 18828.2 ± 17.6 | 4070.5 ± 133.6 | 2252.5 ± 13.8 | 4.63 ± 0.15 | **8.36** ± 0.05 | 7.61 | 7.78 | 8.44 | 8.8e-08 / 1.9e-07 | 9.3e-08 / 1.4e-07 |
| VRR_J_P | 10542.2 ± 34.5 | 2819.7 ± 16.1 | 1481.3 ± 6.1 | 3.74 ± 0.02 | **7.12** ± 0.04 | 6.17 | 7.07 | 7.12 | 7.1e-08 / 1.3e-07 | 7.8e-08 / 1.1e-07 |
| VRR_K_S | 2482.6 ± 38.9 | 2261.6 ± 67.7 | 951.9 ± 15.7 | 1.10 ± 0.04 | **2.61** ± 0.06 | 2.41 | 2.62 | 2.62 | 7.0e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_P_J | 7054.8 ± 32.4 | 2793.5 ± 17.8 | 1806.1 ± 22.4 | 2.53 ± 0.02 | **3.91** ± 0.05 | 3.83 | 3.92 | 3.89 | 1.1e-07 / 2.6e-07 | 6.1e-08 / 3.4e-07 |
| VRR_S_K | 2538.4 ± 12.1 | 2106.0 ± 5.0 | 964.8 ± 2.7 | 1.21 ± 0.01 | **2.63** ± 0.01 | 2.41 | 2.59 | 2.63 | 7.6e-08 / 3.6e-07 | 4.9e-08 / 3.6e-07 |
| VRR_S_S_SAMECENTER | 4.6 ± 0.4 | 4.5 ± 0.4 | 4.3 ± 0.2 | 1.02 ± 0.13 | **1.06** ± 0.10 | 0.97 | 0.99 | 1.04 | 0.0e+00 / 0.0e+00 | 0.0e+00 / 0.0e+00 |
| VRR_P_S_SAMECENTER | 21.2 ± 2.0 | 20.8 ± 1.3 | 20.3 ± 0.2 | 1.02 ± 0.11 | **1.05** ± 0.10 | 0.97 | 0.98 | 1.03 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_S_P_SAMECENTER | 22.5 ± 0.7 | 22.4 ± 0.6 | 21.5 ± 1.5 | 1.01 ± 0.04 | **1.05** ± 0.08 | 1.00 | 1.00 | 1.04 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_D_S_SAMECENTER | 34.5 ± 1.2 | 34.1 ± 1.6 | 34.0 ± 1.7 | 1.01 ± 0.06 | **1.02** ± 0.06 | 1.02 | 1.02 | 1.01 | 7.1e-08 / 4.9e-08 | 7.1e-08 / 4.9e-08 |
| VRR_P_P_SAMECENTER | 37.8 ± 2.5 | 33.3 ± 2.8 | 31.7 ± 1.3 | 1.14 ± 0.12 | **1.19** ± 0.09 | 1.13 | 1.12 | 0.90 | 7.1e-08 / 4.9e-08 | 7.1e-08 / 4.9e-08 |
| VRR_S_D_SAMECENTER | 34.5 ± 3.0 | 34.0 ± 2.8 | 34.0 ± 2.9 | 1.01 ± 0.12 | **1.01** ± 0.13 | 1.02 | 1.02 | 1.00 | 7.1e-08 / 4.9e-08 | 7.1e-08 / 4.9e-08 |
| VRR_D_P_SAMECENTER | 53.0 ± 2.8 | 49.8 ± 2.2 | 50.6 ± 2.8 | 1.06 ± 0.07 | **1.05** ± 0.08 | 1.02 | 1.04 | 0.90 | 6.7e-08 / 5.9e-08 | 6.7e-08 / 5.9e-08 |
| VRR_F_S_SAMECENTER | 45.6 ± 6.0 | 40.9 ± 2.6 | 43.2 ± 6.7 | 1.12 ± 0.16 | **1.06** ± 0.22 | 1.05 | 1.01 | 0.92 | 6.7e-08 / 5.9e-08 | 6.7e-08 / 5.9e-08 |
| VRR_P_D_SAMECENTER | 62.7 ± 2.1 | 56.0 ± 3.5 | 55.1 ± 6.2 | 1.12 ± 0.08 | **1.14** ± 0.13 | 1.08 | 1.10 | 0.99 | 6.7e-08 / 5.9e-08 | 6.7e-08 / 5.9e-08 |
| VRR_S_F_SAMECENTER | 50.1 ± 10.5 | 42.5 ± 3.6 | 42.3 ± 2.9 | 1.18 ± 0.27 | **1.18** ± 0.26 | 1.17 | 1.14 | 0.87 | 6.7e-08 / 5.9e-08 | 6.7e-08 / 5.9e-08 |
| VRR_D_D_SAMECENTER | 109.5 ± 8.2 | 96.8 ± 1.0 | 104.3 ± 2.2 | 1.13 ± 0.09 | **1.05** ± 0.08 | 1.16 | 1.16 | 1.08 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_F_P_SAMECENTER | 91.5 ± 3.5 | 90.4 ± 6.5 | 90.3 ± 7.0 | 1.01 ± 0.08 | **1.01** ± 0.09 | 1.07 | 1.07 | 0.95 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_G_S_SAMECENTER | 57.3 ± 5.6 | 57.0 ± 4.4 | 55.6 ± 2.2 | 1.01 ± 0.13 | **1.03** ± 0.11 | 1.01 | 1.04 | 0.71 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_P_F_SAMECENTER | 91.5 ± 4.6 | 88.9 ± 9.5 | 92.2 ± 5.7 | 1.03 ± 0.12 | **0.99** ± 0.08 | 1.05 | 1.06 | 1.03 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_S_G_SAMECENTER | 56.5 ± 4.4 | 56.6 ± 4.3 | 54.7 ± 3.4 | 1.00 ± 0.11 | **1.03** ± 0.10 | 1.01 | 1.04 | 0.70 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_D_F_SAMECENTER | 210.7 ± 2.1 | 196.8 ± 3.6 | 183.8 ± 11.1 | 1.07 ± 0.02 | **1.15** ± 0.07 | 1.06 | 1.10 | 1.14 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_F_D_SAMECENTER | 226.1 ± 23.4 | 211.2 ± 5.9 | 196.8 ± 25.2 | 1.07 ± 0.11 | **1.15** ± 0.19 | 1.08 | 1.16 | 1.19 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_G_P_SAMECENTER | 146.0 ± 6.3 | 133.1 ± 1.7 | 159.5 ± 37.9 | 1.10 ± 0.05 | **0.92** ± 0.22 | 1.09 | 0.89 | 0.96 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_H_S_SAMECENTER | 112.0 ± 1.6 | 89.4 ± 2.9 | 99.3 ± 5.3 | 1.25 ± 0.04 | **1.13** ± 0.06 | 1.25 | 1.26 | 0.88 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_P_G_SAMECENTER | 145.9 ± 1.7 | 140.3 ± 8.6 | 149.3 ± 11.2 | 1.04 ± 0.07 | **0.98** ± 0.07 | 1.01 | 0.91 | 0.97 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_S_H_SAMECENTER | 119.6 ± 15.3 | 98.9 ± 5.8 | 99.5 ± 7.4 | 1.21 ± 0.17 | **1.20** ± 0.18 | 1.21 | 1.21 | 0.93 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| VRR_D_G_SAMECENTER | 453.9 ± 6.7 | 414.0 ± 10.5 | 391.2 ± 3.6 | 1.10 ± 0.03 | **1.16** ± 0.02 | 1.05 | 1.16 | 1.16 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_F_F_SAMECENTER | 522.4 ± 1.5 | 492.5 ± 2.3 | 464.2 ± 2.1 | 1.06 ± 0.01 | **1.13** ± 0.01 | 1.08 | 1.12 | 1.14 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_G_D_SAMECENTER | 465.8 ± 8.0 | 447.9 ± 34.4 | 405.2 ± 8.1 | 1.04 ± 0.08 | **1.15** ± 0.03 | 0.99 | 1.15 | 1.17 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_H_P_SAMECENTER | 309.2 ± 15.1 | 302.2 ± 15.7 | 279.9 ± 14.8 | 1.02 ± 0.07 | **1.10** ± 0.08 | 1.05 | 1.11 | 1.11 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_I_S_SAMECENTER | 177.9 ± 3.4 | 175.0 ± 1.7 | 173.6 ± 0.8 | 1.02 ± 0.02 | **1.03** ± 0.02 | 1.01 | 1.03 | 1.02 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_P_H_SAMECENTER | 309.7 ± 4.4 | 285.3 ± 6.4 | 275.1 ± 7.5 | 1.09 ± 0.03 | **1.13** ± 0.03 | 1.03 | 1.12 | 1.12 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_S_I_SAMECENTER | 177.7 ± 1.7 | 172.5 ± 0.6 | 173.8 ± 1.5 | 1.03 ± 0.01 | **1.02** ± 0.01 | 0.99 | 1.01 | 1.02 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| VRR_D_H_SAMECENTER | 809.7 ± 8.0 | 787.1 ± 8.8 | 777.8 ± 15.9 | 1.03 ± 0.02 | **1.04** ± 0.02 | 1.04 | 1.06 | 1.04 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_F_G_SAMECENTER | 976.8 ± 14.5 | 943.4 ± 7.4 | 883.2 ± 3.5 | 1.04 ± 0.02 | **1.11** ± 0.02 | 1.05 | 1.10 | 1.10 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_G_F_SAMECENTER | 982.0 ± 23.0 | 938.6 ± 19.9 | 883.8 ± 16.3 | 1.05 ± 0.03 | **1.11** ± 0.03 | 1.05 | 1.11 | 1.12 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_H_D_SAMECENTER | 828.1 ± 10.7 | 791.5 ± 7.8 | 761.8 ± 17.6 | 1.05 ± 0.02 | **1.09** ± 0.03 | 1.06 | 1.10 | 1.07 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_I_P_SAMECENTER | 532.8 ± 11.3 | 514.0 ± 7.0 | 475.2 ± 9.0 | 1.04 ± 0.03 | **1.12** ± 0.03 | 1.06 | 1.12 | 1.14 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_J_S_SAMECENTER | 433.4 ± 25.6 | 434.2 ± 23.5 | 322.8 ± 23.5 | 1.00 ± 0.08 | **1.34** ± 0.13 | 1.02 | 1.29 | 1.33 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| VRR_P_I_SAMECENTER | 546.9 ± 21.5 | 520.9 ± 9.3 | 475.1 ± 8.5 | 1.05 ± 0.05 | **1.15** ± 0.05 | 1.05 | 1.14 | 1.16 | 7.3e-08 / 4.2e-08 | 9.5e-08 / 9.2e-08 |
| VRR_S_J_SAMECENTER | 435.0 ± 11.6 | 432.3 ± 19.9 | 323.1 ± 6.6 | 1.01 ± 0.05 | **1.35** ± 0.05 | 1.02 | 1.21 | 1.34 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| VRR_D_I_SAMECENTER | 1360.6 ± 7.4 | 1311.1 ± 12.3 | 1317.7 ± 14.3 | 1.04 ± 0.01 | **1.03** ± 0.01 | 1.04 | 1.04 | 1.04 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_F_H_SAMECENTER | 1591.5 ± 13.3 | 1526.2 ± 48.0 | 1646.4 ± 20.9 | 1.04 ± 0.03 | **0.97** ± 0.01 | 1.03 | 0.97 | 0.97 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_G_G_SAMECENTER | 1679.9 ± 8.2 | 1582.6 ± 1.0 | 1608.1 ± 6.9 | 1.06 ± 0.01 | **1.04** ± 0.01 | 1.04 | 1.05 | 1.04 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_H_F_SAMECENTER | 1617.2 ± 7.3 | 1497.3 ± 11.4 | 1559.7 ± 15.8 | 1.08 ± 0.01 | **1.04** ± 0.01 | 1.04 | 1.03 | 1.04 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_I_D_SAMECENTER | 1360.2 ± 4.9 | 1326.8 ± 13.2 | 1289.2 ± 5.6 | 1.03 ± 0.01 | **1.06** ± 0.01 | 1.04 | 1.05 | 1.05 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_J_P_SAMECENTER | 936.1 ± 4.5 | 897.7 ± 6.7 | 901.6 ± 9.4 | 1.04 ± 0.01 | **1.04** ± 0.01 | 1.03 | 1.04 | 1.05 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_K_S_SAMECENTER | 704.6 ± 11.7 | 695.1 ± 6.2 | 458.9 ± 5.1 | 1.01 ± 0.02 | **1.54** ± 0.03 | 1.28 | 1.51 | 1.54 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 9.3e-08 |
| VRR_P_J_SAMECENTER | 971.8 ± 2.4 | 939.8 ± 9.2 | 883.8 ± 11.4 | 1.03 ± 0.01 | **1.10** ± 0.01 | 0.97 | 1.09 | 1.09 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.9e-07 |
| VRR_S_K_SAMECENTER | 712.2 ± 4.7 | 703.6 ± 5.5 | 465.2 ± 14.7 | 1.01 ± 0.01 | **1.53** ± 0.05 | 1.29 | 1.51 | 1.53 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 9.3e-08 |
| HRR_P_P | 71.6 ± 2.5 | 58.4 ± 1.4 | 65.1 ± 1.0 | 1.23 ± 0.05 | **1.10** ± 0.04 | 1.15 | 1.18 | 1.11 | 7.5e-08 / 4.7e-08 | 7.5e-08 / 4.7e-08 |
| HRR_D_P | 142.3 ± 2.1 | 143.4 ± 2.5 | 127.6 ± 1.6 | 0.99 ± 0.02 | **1.12** ± 0.02 | 1.04 | 1.01 | 1.09 | 7.3e-08 / 9.2e-08 | 7.3e-08 / 9.2e-08 |
| HRR_P_D | 151.2 ± 3.2 | 141.5 ± 5.0 | 130.7 ± 2.6 | 1.07 ± 0.04 | **1.16** ± 0.03 | 1.09 | 1.10 | 1.16 | 1.0e-07 / 4.4e-07 | 1.5e-07 / 2.8e-07 |
| HRR_D_D | 565.0 ± 12.2 | 404.8 ± 6.4 | 336.2 ± 33.5 | 1.40 ± 0.04 | **1.68** ± 0.17 | 1.55 | 1.54 | 1.73 | 8.8e-08 / 1.4e-07 | 8.8e-08 / 2.0e-07 |
| HRR_F_P | 324.1 ± 3.8 | 314.8 ± 4.4 | 247.0 ± 2.6 | 1.03 ± 0.02 | **1.31** ± 0.02 | 1.15 | 1.15 | 1.35 | 1.1e-07 / 7.9e-08 | 7.6e-08 / 6.8e-08 |
| HRR_P_F | 327.2 ± 11.0 | 316.7 ± 12.9 | 260.9 ± 17.1 | 1.03 ± 0.05 | **1.25** ± 0.09 | 1.14 | 1.12 | 1.34 | 1.1e-07 / 4.7e-07 | 1.2e-07 / 3.2e-07 |
| HRR_D_F | 972.2 ± 11.7 | 977.4 ± 5.9 | 667.8 ± 15.4 | 0.99 ± 0.01 | **1.46** ± 0.04 | 1.21 | 1.08 | 1.34 | 1.3e-07 / 1.7e-06 | 1.3e-07 / 1.4e-06 |
| HRR_F_D | 922.3 ± 22.2 | 982.9 ± 17.5 | 646.7 ± 4.0 | 0.94 ± 0.03 | **1.43** ± 0.04 | 1.17 | 1.02 | 1.44 | 1.1e-07 / 1.1e-07 | 1.1e-07 / 1.2e-07 |
| HRR_G_P | 698.4 ± 13.3 | 677.6 ± 5.4 | 426.0 ± 9.7 | 1.03 ± 0.02 | **1.64** ± 0.05 | 1.31 | 1.33 | 1.63 | 8.2e-08 / 1.3e-07 | 8.2e-08 / 1.1e-07 |
| HRR_P_G | 673.0 ± 7.5 | 656.7 ± 6.9 | 436.1 ± 9.1 | 1.02 ± 0.02 | **1.54** ± 0.04 | 1.33 | 1.33 | 1.54 | 1.3e-07 / 6.0e-07 | 1.3e-07 / 4.7e-07 |
| HRR_D_G | 1802.8 ± 34.6 | 1670.1 ± 20.3 | 1204.0 ± 44.0 | 1.08 ± 0.02 | **1.50** ± 0.06 | 1.24 | 1.35 | 1.46 | 2.2e-07 / 2.2e-06 | 1.7e-07 / 1.4e-06 |
| HRR_F_F | 2037.2 ± 33.1 | 1989.2 ± 49.6 | 1316.2 ± 43.1 | 1.02 ± 0.03 | **1.55** ± 0.06 | 1.32 | 1.34 | 1.54 | 6.2e-08 / 2.0e-07 | 1.0e-07 / 2.4e-07 |
| HRR_G_D | 1727.5 ± 41.1 | 1644.5 ± 30.3 | 1173.0 ± 18.8 | 1.05 ± 0.03 | **1.47** ± 0.04 | 1.29 | 1.37 | 1.47 | 1.3e-07 / 1.9e-07 | 1.3e-07 / 1.6e-07 |
| HRR_H_P | 1294.3 ± 29.7 | 1273.5 ± 10.7 | 753.0 ± 38.8 | 1.02 ± 0.02 | **1.72** ± 0.10 | 1.39 | 1.40 | 1.72 | 8.3e-08 / 1.3e-07 | 7.5e-08 / 6.8e-08 |
| HRR_P_H | 1318.9 ± 64.8 | 1235.2 ± 15.5 | 851.2 ± 48.2 | 1.07 ± 0.05 | **1.55** ± 0.12 | 1.43 | 1.45 | 1.57 | 1.8e-07 / 5.8e-07 | 1.1e-07 / 4.0e-07 |
| HRR_D_H | 2981.1 ± 21.7 | 2770.3 ± 6.7 | 1970.9 ± 72.8 | 1.08 ± 0.01 | **1.51** ± 0.06 | 1.29 | 1.33 | 1.56 | 1.0e-07 / 2.2e-06 | 9.1e-08 / 1.5e-06 |
| HRR_F_G | 5727.2 ± 16.3 | 3952.8 ± 43.4 | 2707.6 ± 10.3 | 1.45 ± 0.02 | **2.12** ± 0.01 | 1.68 | 1.81 | 2.12 | 1.4e-07 / 8.4e-06 | 1.2e-07 / 6.0e-06 |
| HRR_G_F | 6060.1 ± 56.9 | 3666.4 ± 24.1 | 2260.2 ± 34.1 | 1.65 ± 0.02 | **2.68** ± 0.05 | 1.98 | 2.12 | 2.71 | 2.7e-07 / 2.5e-07 | 2.2e-07 / 2.4e-07 |
| HRR_H_D | 2800.6 ± 6.4 | 2716.7 ± 57.2 | 1860.5 ± 52.7 | 1.03 ± 0.02 | **1.51** ± 0.04 | 1.30 | 1.32 | 1.51 | 1.0e-07 / 1.7e-07 | 1.2e-07 / 1.2e-07 |
| HRR_I_P | 2111.2 ± 42.5 | 2169.5 ± 21.9 | 1153.3 ± 21.2 | 0.97 ± 0.02 | **1.83** ± 0.05 | 1.40 | 1.53 | 1.84 | 1.1e-07 / 1.3e-07 | 8.6e-08 / 9.9e-08 |
| HRR_P_I | 2342.0 ± 386.8 | 1925.6 ± 19.4 | 1262.5 ± 29.7 | 1.22 ± 0.20 | **1.86** ± 0.31 | 1.53 | 1.76 | 1.85 | 9.0e-08 / 5.0e-07 | 7.8e-08 / 5.1e-07 |
| HRR_D_I | 7729.7 ± 94.5 | 5475.6 ± 19.5 | 3412.8 ± 740.3 | 1.41 ± 0.02 | **2.26** ± 0.49 | 1.80 | 1.86 | 2.57 | 1.1e-07 / 2.0e-06 | 1.2e-07 / 1.6e-06 |
| HRR_F_H | 8752.0 ± 51.7 | 6037.1 ± 28.2 | 3708.7 ± 49.2 | 1.45 ± 0.01 | **2.36** ± 0.03 | 1.86 | 1.85 | 2.39 | 1.2e-07 / 6.8e-06 | 9.0e-08 / 6.7e-06 |
| HRR_G_G | 9482.5 ± 391.7 | 6757.5 ± 62.5 | 5133.2 ± 107.0 | 1.40 ± 0.06 | **1.85** ± 0.09 | 1.59 | 1.64 | 1.86 | 1.0e-07 / 4.1e-07 | 1.2e-07 / 4.6e-07 |
| HRR_H_F | 8599.4 ± 134.6 | 6303.0 ± 36.0 | 3684.6 ± 104.7 | 1.36 ± 0.02 | **2.33** ± 0.08 | 1.55 | 1.87 | 2.29 | 9.1e-08 / 2.6e-07 | 1.0e-07 / 2.6e-07 |
| HRR_I_D | 7919.6 ± 27.0 | 4760.5 ± 49.1 | 2594.2 ± 86.5 | 1.66 ± 0.02 | **3.05** ± 0.10 | 2.02 | 2.07 | 3.06 | 8.4e-08 / 2.0e-07 | 9.3e-08 / 1.5e-07 |
| HRR_J_P | 3194.2 ± 55.9 | 3370.7 ± 24.2 | 1764.8 ± 28.0 | 0.95 ± 0.02 | **1.81** ± 0.04 | 1.44 | 1.52 | 1.84 | 9.4e-08 / 2.1e-07 | 9.4e-08 / 2.1e-07 |
| HRR_P_J | 3198.0 ± 9.4 | 3149.2 ± 33.0 | 1922.2 ± 7.9 | 1.02 ± 0.01 | **1.66** ± 0.01 | 1.46 | 1.52 | 1.66 | 1.1e-07 / 5.1e-07 | 7.3e-08 / 4.1e-07 |
| HRR_P_P_SAMECENTER | 52.1 ± 1.0 | 52.4 ± 1.5 | 57.7 ± 1.5 | 1.00 ± 0.03 | **0.90** ± 0.03 | 1.01 | 1.00 | 0.89 | 7.1e-08 / 4.9e-08 | 7.1e-08 / 4.9e-08 |
| HRR_D_P_SAMECENTER | 90.5 ± 3.8 | 87.0 ± 5.4 | 96.4 ± 2.5 | 1.04 ± 0.08 | **0.94** ± 0.05 | 1.06 | 1.05 | 0.95 | 6.7e-08 / 5.9e-08 | 7.6e-08 / 5.9e-08 |
| HRR_P_D_SAMECENTER | 91.1 ± 4.0 | 86.2 ± 3.8 | 97.4 ± 2.8 | 1.06 ± 0.07 | **0.94** ± 0.05 | 1.07 | 1.08 | 0.93 | 6.7e-08 / 5.9e-08 | 7.6e-08 / 5.9e-08 |
| HRR_D_D_SAMECENTER | 159.0 ± 12.0 | 150.7 ± 3.2 | 154.6 ± 6.8 | 1.06 ± 0.08 | **1.03** ± 0.09 | 1.05 | 1.05 | 1.02 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_F_P_SAMECENTER | 146.1 ± 0.1 | 137.6 ± 3.3 | 135.9 ± 2.1 | 1.06 ± 0.03 | **1.07** ± 0.02 | 1.02 | 1.01 | 1.06 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_P_F_SAMECENTER | 141.1 ± 2.7 | 140.1 ± 0.7 | 140.5 ± 3.3 | 1.01 ± 0.02 | **1.00** ± 0.03 | 0.99 | 0.99 | 0.99 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_D_F_SAMECENTER | 309.3 ± 15.1 | 294.7 ± 11.3 | 272.5 ± 6.5 | 1.05 ± 0.07 | **1.14** ± 0.06 | 1.05 | 1.05 | 1.13 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| HRR_F_D_SAMECENTER | 312.3 ± 21.8 | 307.0 ± 19.6 | 277.7 ± 6.9 | 1.02 ± 0.10 | **1.12** ± 0.08 | 1.03 | 1.03 | 1.13 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| HRR_G_P_SAMECENTER | 232.5 ± 4.3 | 238.9 ± 13.3 | 231.3 ± 2.6 | 0.97 ± 0.06 | **1.01** ± 0.02 | 0.98 | 0.98 | 1.01 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| HRR_P_G_SAMECENTER | 226.6 ± 8.6 | 243.2 ± 15.9 | 227.5 ± 4.6 | 0.93 ± 0.07 | **1.00** ± 0.04 | 0.91 | 0.91 | 1.00 | 8.9e-08 / 5.6e-08 | 8.9e-08 / 5.6e-08 |
| HRR_D_G_SAMECENTER | 576.7 ± 12.2 | 585.5 ± 12.4 | 540.6 ± 12.2 | 0.98 ± 0.03 | **1.07** ± 0.03 | 0.99 | 1.01 | 1.06 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_F_F_SAMECENTER | 637.5 ± 8.3 | 636.8 ± 21.8 | 615.9 ± 3.7 | 1.00 ± 0.04 | **1.04** ± 0.01 | 1.01 | 1.03 | 1.03 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_G_D_SAMECENTER | 604.8 ± 16.2 | 580.8 ± 17.2 | 535.8 ± 3.4 | 1.04 ± 0.04 | **1.13** ± 0.03 | 1.03 | 1.06 | 1.13 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_H_P_SAMECENTER | 439.2 ± 16.2 | 435.8 ± 29.0 | 378.6 ± 5.3 | 1.01 ± 0.08 | **1.16** ± 0.05 | 1.00 | 1.05 | 1.17 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_P_H_SAMECENTER | 422.3 ± 3.0 | 411.8 ± 17.0 | 384.2 ± 3.3 | 1.03 ± 0.04 | **1.10** ± 0.01 | 0.99 | 1.02 | 1.10 | 1.3e-07 / 9.6e-08 | 1.3e-07 / 1.2e-07 |
| HRR_D_H_SAMECENTER | 1035.3 ± 15.9 | 1034.9 ± 18.0 | 937.2 ± 18.2 | 1.00 ± 0.02 | **1.10** ± 0.03 | 1.00 | 1.09 | 1.10 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_F_G_SAMECENTER | 1149.6 ± 24.4 | 1174.3 ± 8.0 | 1329.9 ± 11.8 | 0.98 ± 0.02 | **0.86** ± 0.02 | 0.97 | 1.11 | 0.87 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_G_F_SAMECENTER | 1144.6 ± 32.1 | 1154.6 ± 23.3 | 1313.5 ± 125.2 | 0.99 ± 0.03 | **0.87** ± 0.09 | 0.98 | 1.12 | 0.94 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_H_D_SAMECENTER | 1033.3 ± 32.0 | 1040.8 ± 28.4 | 928.6 ± 11.7 | 0.99 ± 0.04 | **1.11** ± 0.04 | 1.00 | 1.10 | 1.11 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_I_P_SAMECENTER | 816.2 ± 27.0 | 829.8 ± 22.0 | 639.8 ± 15.6 | 0.98 ± 0.04 | **1.28** ± 0.05 | 0.98 | 1.10 | 1.29 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_P_I_SAMECENTER | 841.9 ± 17.9 | 884.7 ± 114.8 | 618.0 ± 8.9 | 0.95 ± 0.13 | **1.36** ± 0.03 | 1.01 | 1.15 | 1.34 | 1.2e-07 / 6.8e-08 | 1.2e-07 / 9.2e-08 |
| HRR_D_I_SAMECENTER | 1560.1 ± 13.0 | 1476.3 ± 10.3 | 1365.6 ± 27.4 | 1.06 ± 0.01 | **1.14** ± 0.02 | 1.09 | 1.21 | 1.15 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_F_H_SAMECENTER | 2517.2 ± 11.6 | 2425.1 ± 166.6 | 1652.8 ± 157.6 | 1.04 ± 0.07 | **1.52** ± 0.15 | 1.19 | 1.34 | 1.52 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_G_G_SAMECENTER | 2658.4 ± 6.8 | 2339.3 ± 36.8 | 1904.2 ± 266.1 | 1.14 ± 0.02 | **1.40** ± 0.20 | 1.28 | 1.35 | 1.56 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_H_F_SAMECENTER | 2450.4 ± 83.5 | 2150.1 ± 7.5 | 1612.3 ± 123.2 | 1.14 ± 0.04 | **1.52** ± 0.13 | 1.15 | 1.31 | 1.52 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_I_D_SAMECENTER | 1559.7 ± 13.1 | 1467.4 ± 12.6 | 1447.4 ± 137.2 | 1.06 ± 0.01 | **1.08** ± 0.10 | 1.09 | 1.23 | 1.13 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_J_P_SAMECENTER | 1187.4 ± 2.7 | 1168.0 ± 6.4 | 990.7 ± 21.4 | 1.02 ± 0.01 | **1.20** ± 0.03 | 1.06 | 1.19 | 1.21 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |
| HRR_P_J_SAMECENTER | 1196.4 ± 1.7 | 1149.5 ± 5.2 | 1007.2 ± 21.0 | 1.04 ± 0.00 | **1.19** ± 0.02 | 1.06 | 1.19 | 1.19 | 7.7e-08 / 1.3e-07 | 9.5e-08 / 1.1e-07 |

#### GCC 15.2.1, float, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 10.0 ± 0.5 | 9.8 ± 0.3 | 9.5 ± 0.3 | 1.02 ± 0.06 | **1.05** ± 0.06 | 1.02 | 1.06 | 1.04 | 3.3e-08 / 3.9e-08 | 3.3e-08 / 3.9e-08 |
| VRR_P_S | 58.4 ± 1.5 | 53.8 ± 0.7 | 53.8 ± 0.7 | 1.08 ± 0.03 | **1.09** ± 0.03 | 1.06 | 1.08 | 1.02 | 6.0e-08 / 5.2e-08 | 6.0e-08 / 5.2e-08 |
| VRR_S_P | 51.1 ± 5.0 | 47.8 ± 3.5 | 48.3 ± 3.4 | 1.07 ± 0.13 | **1.06** ± 0.13 | 1.05 | 1.06 | 1.01 | 6.3e-08 / 5.7e-08 | 6.3e-08 / 5.7e-08 |
| VRR_D_S | 78.8 ± 0.8 | 76.7 ± 0.7 | 76.8 ± 0.8 | 1.03 ± 0.01 | **1.03** ± 0.02 | 1.02 | 1.03 | 0.94 | 8.7e-08 / 5.3e-08 | 9.2e-08 / 6.8e-08 |
| VRR_P_P | 108.8 ± 7.5 | 89.2 ± 4.4 | 88.9 ± 2.1 | 1.22 ± 0.10 | **1.22** ± 0.09 | 1.24 | 1.25 | 1.02 | 8.1e-08 / 8.6e-08 | 8.8e-08 / 1.0e-07 |
| VRR_S_D | 75.8 ± 9.3 | 72.6 ± 7.1 | 73.6 ± 6.1 | 1.04 ± 0.16 | **1.03** ± 0.15 | 1.05 | 1.05 | 0.95 | 8.2e-08 / 6.8e-08 | 5.5e-08 / 8.0e-08 |
| VRR_D_P | 300.2 ± 6.0 | 211.8 ± 2.7 | 208.2 ± 1.8 | 1.42 ± 0.03 | **1.44** ± 0.03 | 1.48 | 1.47 | 1.35 | 8.2e-08 / 9.9e-08 | 9.9e-08 / 1.4e-07 |
| VRR_F_S | 167.2 ± 7.8 | 163.8 ± 6.6 | 143.3 ± 8.0 | 1.02 ± 0.06 | **1.17** ± 0.08 | 1.16 | 1.17 | 1.15 | 1.3e-07 / 9.3e-08 | 1.3e-07 / 9.6e-08 |
| VRR_P_D | 280.1 ± 5.7 | 216.4 ± 7.6 | 216.9 ± 3.3 | 1.29 ± 0.05 | **1.29** ± 0.03 | 1.31 | 1.32 | 1.25 | 9.3e-08 / 1.5e-07 | 7.4e-08 / 1.5e-07 |
| VRR_S_F | 160.2 ± 1.1 | 162.8 ± 2.6 | 141.5 ± 2.9 | 0.98 ± 0.02 | **1.13** ± 0.02 | 1.11 | 1.10 | 1.13 | 8.1e-08 / 1.1e-07 | 8.1e-08 / 1.1e-07 |
| VRR_D_D | 1227.5 ± 65.6 | 919.4 ± 85.7 | 591.2 ± 32.0 | 1.34 ± 0.14 | **2.08** ± 0.16 | 1.77 | 2.11 | 2.13 | 7.6e-08 / 1.8e-07 | 5.3e-08 / 3.7e-07 |
| VRR_F_P | 1023.4 ± 73.7 | 497.2 ± 4.2 | 402.4 ± 4.4 | 2.06 ± 0.15 | **2.54** ± 0.19 | 2.44 | 2.51 | 2.51 | 1.3e-07 / 1.7e-07 | 7.2e-08 / 2.3e-07 |
| VRR_G_S | 353.0 ± 5.2 | 367.7 ± 3.6 | 281.1 ± 3.5 | 0.96 ± 0.02 | **1.26** ± 0.02 | 1.27 | 1.26 | 1.22 | 9.1e-08 / 1.3e-07 | 9.1e-08 / 1.3e-07 |
| VRR_P_F | 874.6 ± 73.0 | 539.8 ± 6.7 | 458.8 ± 15.2 | 1.62 ± 0.14 | **1.91** ± 0.17 | 1.74 | 1.88 | 1.92 | 7.4e-08 / 1.5e-07 | 7.8e-08 / 1.7e-07 |
| VRR_S_G | 354.8 ± 1.5 | 364.9 ± 2.4 | 283.5 ± 4.3 | 0.97 ± 0.01 | **1.25** ± 0.02 | 1.27 | 1.27 | 1.24 | 9.2e-08 / 8.2e-08 | 5.7e-08 / 1.1e-07 |
| VRR_D_F | 3029.8 ± 69.1 | 1749.2 ± 35.5 | 1327.8 ± 38.6 | 1.73 ± 0.05 | **2.28** ± 0.08 | 2.14 | 2.19 | 2.28 | 1.1e-07 / 2.2e-07 | 8.1e-08 / 5.2e-07 |
| VRR_F_D | 3326.8 ± 136.9 | 1816.6 ± 29.9 | 1110.2 ± 15.4 | 1.83 ± 0.08 | **3.00** ± 0.13 | 2.65 | 2.95 | 3.03 | 1.4e-07 / 1.9e-07 | 8.2e-08 / 5.4e-07 |
| VRR_G_P | 2415.5 ± 62.3 | 1182.3 ± 48.9 | 751.1 ± 6.6 | 2.04 ± 0.10 | **3.22** ± 0.09 | 2.87 | 3.24 | 3.24 | 1.3e-07 / 1.2e-07 | 8.5e-08 / 2.4e-07 |
| VRR_H_S | 785.8 ± 33.2 | 772.6 ± 6.9 | 536.7 ± 1.7 | 1.02 ± 0.04 | **1.46** ± 0.06 | 1.47 | 1.46 | 1.47 | 7.2e-08 / 1.3e-07 | 7.1e-08 / 1.1e-07 |
| VRR_P_G | 1987.3 ± 42.9 | 1251.5 ± 23.4 | 973.9 ± 11.0 | 1.59 ± 0.05 | **2.04** ± 0.05 | 1.81 | 2.03 | 2.05 | 1.1e-07 / 1.9e-07 | 1.1e-07 / 1.6e-07 |
| VRR_S_H | 769.6 ± 6.7 | 759.9 ± 2.0 | 533.1 ± 1.9 | 1.01 ± 0.01 | **1.44** ± 0.01 | 1.44 | 1.44 | 1.46 | 8.7e-08 / 1.0e-07 | 8.6e-08 / 1.4e-07 |
| VRR_D_G | 6491.8 ± 764.6 | 3290.9 ± 25.1 | 2891.4 ± 13.8 | 1.97 ± 0.23 | **2.25** ± 0.26 | 2.20 | 1.65 | 2.25 | 8.6e-08 / 2.4e-07 | 9.9e-08 / 6.9e-07 |
| VRR_F_F | 8177.6 ± 91.6 | 4671.0 ± 93.8 | 2701.7 ± 40.1 | 1.75 ± 0.04 | **3.03** ± 0.06 | 3.12 | 3.06 | 3.04 | 1.3e-07 / 2.8e-07 | 8.1e-08 / 6.7e-07 |
| VRR_G_D | 8043.8 ± 693.5 | 3319.3 ± 65.0 | 2090.3 ± 20.6 | 2.42 ± 0.21 | **3.85** ± 0.33 | 3.60 | 3.81 | 3.87 | 1.1e-07 / 2.3e-07 | 1.0e-07 / 5.0e-07 |
| VRR_H_P | 5092.8 ± 75.3 | 2121.8 ± 10.8 | 1201.0 ± 13.1 | 2.40 ± 0.04 | **4.24** ± 0.08 | 3.57 | 4.15 | 4.24 | 8.5e-08 / 2.0e-07 | 8.5e-08 / 2.6e-07 |
| VRR_I_S | 1503.6 ± 46.6 | 1491.8 ± 26.3 | 855.0 ± 8.5 | 1.01 ± 0.04 | **1.76** ± 0.06 | 1.63 | 1.77 | 1.76 | 1.2e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_P_H | 3727.0 ± 79.1 | 2078.1 ± 9.6 | 1614.0 ± 81.2 | 1.79 ± 0.04 | **2.31** ± 0.13 | 2.04 | 2.30 | 2.29 | 1.4e-07 / 1.6e-07 | 1.8e-07 / 1.7e-07 |
| VRR_S_I | 1585.1 ± 24.0 | 1491.9 ± 14.9 | 863.9 ± 9.1 | 1.06 ± 0.02 | **1.83** ± 0.03 | 1.72 | 1.85 | 1.85 | 1.5e-07 / 1.5e-07 | 1.8e-07 / 1.3e-07 |
| VRR_D_H | 13838.3 ± 387.4 | 5042.7 ± 12.4 | 5069.8 ± 71.3 | 2.74 ± 0.08 | **2.73** ± 0.09 | 2.34 | 2.73 | 2.63 | 7.3e-08 / 2.6e-07 | 9.2e-08 / 4.5e-07 |
| VRR_F_G | 20877.4 ± 1784.9 | 11375.0 ± 1933.0 | 4919.0 ± 91.6 | 1.84 ± 0.35 | **4.24** ± 0.37 | 4.19 | 4.28 | 4.23 | 1.3e-07 / 3.4e-07 | 1.6e-07 / 9.8e-07 |
| VRR_G_F | 26121.5 ± 2340.5 | 10576.5 ± 31.0 | 4156.1 ± 71.5 | 2.47 ± 0.22 | **6.29** ± 0.57 | 6.13 | 6.27 | 6.21 | 1.3e-07 / 4.3e-07 | 1.7e-07 / 1.1e-06 |
| VRR_H_D | 20041.7 ± 55.1 | 5165.5 ± 103.9 | 3198.6 ± 15.3 | 3.88 ± 0.08 | **6.27** ± 0.03 | 5.90 | 6.22 | 4.68 | 8.8e-08 / 3.4e-07 | 1.2e-07 / 7.1e-07 |
| VRR_I_P | 12147.3 ± 39.9 | 3575.7 ± 77.2 | 2000.7 ± 11.0 | 3.40 ± 0.07 | **6.07** ± 0.04 | 5.31 | 5.97 | 6.12 | 9.1e-08 / 2.2e-07 | 1.2e-07 / 3.5e-07 |
| VRR_J_S | 2768.8 ± 63.6 | 2723.6 ± 26.8 | 1347.2 ± 5.5 | 1.02 ± 0.03 | **2.06** ± 0.05 | 1.79 | 2.06 | 2.06 | 1.1e-07 / 2.1e-07 | 1.1e-07 / 1.6e-07 |
| VRR_P_I | 6811.3 ± 76.3 | 3785.6 ± 43.7 | 2547.6 ± 44.9 | 1.80 ± 0.03 | **2.67** ± 0.06 | 2.39 | 2.66 | 2.67 | 7.8e-08 / 2.0e-07 | 1.3e-07 / 2.1e-07 |
| VRR_S_J | 2878.9 ± 26.2 | 2841.7 ± 39.5 | 1344.6 ± 5.7 | 1.01 ± 0.02 | **2.14** ± 0.02 | 1.84 | 2.14 | 2.14 | 1.0e-07 / 1.1e-07 | 1.0e-07 / 1.7e-07 |
| VRR_D_I | 24774.6 ± 77.7 | 8574.3 ± 228.1 | 7546.3 ± 27.1 | 2.89 ± 0.08 | **3.28** ± 0.02 | 3.33 | 3.23 | 3.12 | 1.1e-07 / 3.7e-07 | 1.4e-07 / 2.6e-07 |
| VRR_F_H | 38291.2 ± 182.3 | 17234.2 ± 1746.6 | 10515.5 ± 543.9 | 2.22 ± 0.23 | **3.64** ± 0.19 | 3.96 | 3.97 | 3.75 | 1.2e-07 / 4.9e-07 | 1.1e-07 / 1.2e-06 |
| VRR_G_G | 45294.1 ± 130.6 | 25902.9 ± 381.9 | 7815.6 ± 474.5 | 1.75 ± 0.03 | **5.80** ± 0.35 | 5.72 | 5.86 | 5.88 | 1.6e-07 / 7.3e-07 | 9.4e-08 / 1.4e-06 |
| VRR_H_F | 44068.5 ± 23.7 | 17058.5 ± 1459.7 | 6184.9 ± 9.5 | 2.58 ± 0.22 | **7.13** ± 0.01 | 6.90 | 7.09 | 7.13 | 1.2e-07 / 8.0e-07 | 1.0e-07 / 1.3e-06 |
| VRR_I_D | 37751.4 ± 7.5 | 8430.2 ± 332.6 | 4613.6 ± 65.5 | 4.48 ± 0.18 | **8.18** ± 0.12 | 7.47 | 7.79 | 8.26 | 9.6e-08 / 4.4e-07 | 9.6e-08 / 4.9e-07 |
| VRR_J_P | 20631.6 ± 39.1 | 5738.3 ± 67.3 | 2941.8 ± 12.7 | 3.60 ± 0.04 | **7.01** ± 0.03 | 5.93 | 6.83 | 7.01 | 6.8e-08 / 2.4e-07 | 8.9e-08 / 2.2e-07 |
| VRR_K_S | 4525.3 ± 31.3 | 4430.5 ± 35.5 | 1970.4 ± 9.2 | 1.02 ± 0.01 | **2.30** ± 0.02 | 2.05 | 2.28 | 2.29 | 1.3e-07 / 2.8e-07 | 7.2e-08 / 1.9e-07 |
| VRR_P_J | 13572.1 ± 47.2 | 5863.8 ± 45.2 | 3695.1 ± 24.1 | 2.31 ± 0.02 | **3.67** ± 0.03 | 2.91 | 3.71 | 3.69 | 1.1e-07 / 1.7e-07 | 1.1e-07 / 2.2e-07 |
| VRR_S_K | 4459.7 ± 41.2 | 4365.5 ± 36.9 | 1975.4 ± 12.2 | 1.02 ± 0.01 | **2.26** ± 0.03 | 2.04 | 2.28 | 2.25 | 1.4e-07 / 1.6e-07 | 1.1e-07 / 1.4e-07 |
| VRR_S_S_SAMECENTER | 9.4 ± 0.3 | 9.5 ± 0.5 | 9.5 ± 0.4 | 1.00 ± 0.06 | **0.99** ± 0.05 | 1.02 | 1.04 | 1.02 | 3.3e-08 / 3.9e-08 | 3.3e-08 / 3.9e-08 |
| VRR_P_S_SAMECENTER | 47.1 ± 0.4 | 46.9 ± 0.5 | 47.1 ± 0.2 | 1.00 ± 0.01 | **1.00** ± 0.01 | 1.06 | 1.06 | 1.04 | 3.9e-08 / 3.7e-08 | 3.9e-08 / 3.7e-08 |
| VRR_S_P_SAMECENTER | 47.6 ± 0.7 | 47.9 ± 0.5 | 47.5 ± 0.6 | 0.99 ± 0.02 | **1.00** ± 0.02 | 0.98 | 0.99 | 1.00 | 3.9e-08 / 3.7e-08 | 3.9e-08 / 3.7e-08 |
| VRR_D_S_SAMECENTER | 76.5 ± 1.0 | 75.8 ± 1.0 | 75.4 ± 0.5 | 1.01 ± 0.02 | **1.01** ± 0.02 | 1.00 | 1.01 | 0.99 | 9.7e-08 / 7.6e-08 | 9.7e-08 / 7.6e-08 |
| VRR_P_P_SAMECENTER | 85.3 ± 5.7 | 78.5 ± 5.8 | 80.5 ± 5.9 | 1.09 ± 0.11 | **1.06** ± 0.10 | 1.04 | 1.05 | 0.89 | 9.7e-08 / 7.6e-08 | 9.7e-08 / 7.6e-08 |
| VRR_S_D_SAMECENTER | 71.7 ± 7.5 | 71.5 ± 6.8 | 71.2 ± 7.6 | 1.00 ± 0.14 | **1.01** ± 0.15 | 1.01 | 1.01 | 0.98 | 9.7e-08 / 7.6e-08 | 9.7e-08 / 7.6e-08 |
| VRR_D_P_SAMECENTER | 132.6 ± 11.8 | 145.1 ± 18.1 | 144.9 ± 19.3 | 0.91 ± 0.14 | **0.92** ± 0.15 | 0.91 | 0.88 | 0.85 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| VRR_F_S_SAMECENTER | 109.8 ± 4.0 | 109.2 ± 5.2 | 110.8 ± 2.3 | 1.01 ± 0.06 | **0.99** ± 0.04 | 0.99 | 0.99 | 0.92 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| VRR_P_D_SAMECENTER | 147.6 ± 16.0 | 138.3 ± 10.2 | 141.3 ± 13.3 | 1.07 ± 0.14 | **1.04** ± 0.15 | 1.05 | 1.03 | 0.89 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| VRR_S_F_SAMECENTER | 111.7 ± 5.4 | 113.2 ± 8.6 | 112.5 ± 6.9 | 0.99 ± 0.09 | **0.99** ± 0.08 | 0.96 | 0.98 | 0.89 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| VRR_D_D_SAMECENTER | 274.5 ± 25.7 | 274.3 ± 18.8 | 276.0 ± 18.5 | 1.00 ± 0.12 | **0.99** ± 0.11 | 0.98 | 1.00 | 0.90 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_F_P_SAMECENTER | 248.6 ± 3.0 | 252.1 ± 3.9 | 241.9 ± 3.4 | 0.99 ± 0.02 | **1.03** ± 0.02 | 1.01 | 1.00 | 0.87 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_G_S_SAMECENTER | 148.4 ± 16.0 | 135.1 ± 2.0 | 129.2 ± 0.4 | 1.10 ± 0.12 | **1.15** ± 0.12 | 1.09 | 1.10 | 0.84 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_P_F_SAMECENTER | 217.8 ± 4.9 | 219.4 ± 14.3 | 214.4 ± 4.2 | 0.99 ± 0.07 | **1.02** ± 0.03 | 1.00 | 1.01 | 0.89 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_S_G_SAMECENTER | 150.9 ± 13.2 | 145.3 ± 11.2 | 132.3 ± 6.8 | 1.04 ± 0.12 | **1.14** ± 0.12 | 1.06 | 1.06 | 0.85 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| VRR_D_F_SAMECENTER | 505.8 ± 11.5 | 502.5 ± 3.6 | 523.3 ± 20.4 | 1.01 ± 0.02 | **0.97** ± 0.04 | 1.01 | 0.97 | 0.97 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_F_D_SAMECENTER | 535.6 ± 40.1 | 541.6 ± 46.4 | 570.7 ± 47.9 | 0.99 ± 0.11 | **0.94** ± 0.11 | 1.00 | 0.93 | 0.95 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_G_P_SAMECENTER | 380.1 ± 28.6 | 379.7 ± 34.2 | 401.0 ± 17.5 | 1.00 ± 0.12 | **0.95** ± 0.08 | 1.02 | 0.93 | 0.95 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_H_S_SAMECENTER | 229.7 ± 3.9 | 225.4 ± 4.6 | 219.2 ± 12.6 | 1.02 ± 0.03 | **1.05** ± 0.06 | 0.98 | 0.99 | 0.86 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_P_G_SAMECENTER | 406.6 ± 29.3 | 387.1 ± 14.6 | 427.3 ± 2.9 | 1.05 ± 0.09 | **0.95** ± 0.07 | 1.04 | 0.92 | 0.95 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_S_H_SAMECENTER | 241.7 ± 21.0 | 228.2 ± 17.7 | 222.9 ± 7.9 | 1.06 ± 0.12 | **1.08** ± 0.10 | 1.02 | 1.03 | 0.91 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| VRR_D_G_SAMECENTER | 989.7 ± 17.8 | 1025.0 ± 30.8 | 955.0 ± 32.2 | 0.97 ± 0.03 | **1.04** ± 0.04 | 0.97 | 1.03 | 1.03 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_F_F_SAMECENTER | 1105.7 ± 27.0 | 1132.2 ± 29.7 | 1073.3 ± 8.4 | 0.98 ± 0.04 | **1.03** ± 0.03 | 1.00 | 1.02 | 1.03 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_G_D_SAMECENTER | 970.8 ± 27.9 | 1006.9 ± 45.6 | 954.1 ± 40.7 | 0.96 ± 0.05 | **1.02** ± 0.05 | 0.98 | 0.99 | 1.02 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_H_P_SAMECENTER | 698.2 ± 8.9 | 715.4 ± 7.0 | 651.8 ± 11.8 | 0.98 ± 0.02 | **1.07** ± 0.02 | 0.97 | 1.06 | 1.07 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_I_S_SAMECENTER | 379.5 ± 10.6 | 390.4 ± 2.9 | 373.1 ± 7.5 | 0.97 ± 0.03 | **1.02** ± 0.04 | 1.00 | 1.01 | 1.03 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_P_H_SAMECENTER | 719.0 ± 14.4 | 719.9 ± 27.0 | 665.4 ± 17.1 | 1.00 ± 0.04 | **1.08** ± 0.04 | 0.94 | 1.06 | 1.08 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_S_I_SAMECENTER | 391.6 ± 26.6 | 402.3 ± 20.0 | 388.6 ± 20.1 | 0.97 ± 0.08 | **1.01** ± 0.09 | 0.99 | 1.01 | 1.02 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| VRR_D_H_SAMECENTER | 1682.2 ± 88.1 | 1700.8 ± 104.2 | 1672.3 ± 39.7 | 0.99 ± 0.08 | **1.01** ± 0.06 | 0.99 | 1.01 | 1.00 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_F_G_SAMECENTER | 1988.5 ± 50.1 | 2000.9 ± 20.3 | 1966.4 ± 26.3 | 0.99 ± 0.03 | **1.01** ± 0.03 | 0.99 | 1.01 | 1.01 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_G_F_SAMECENTER | 1974.1 ± 3.0 | 1958.2 ± 26.0 | 1900.3 ± 56.9 | 1.01 ± 0.01 | **1.04** ± 0.03 | 0.99 | 1.04 | 1.04 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_H_D_SAMECENTER | 1726.1 ± 41.6 | 1729.7 ± 49.3 | 1736.3 ± 29.4 | 1.00 ± 0.04 | **0.99** ± 0.03 | 1.01 | 0.98 | 0.99 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_I_P_SAMECENTER | 1180.6 ± 11.5 | 1172.1 ± 9.9 | 1166.1 ± 25.5 | 1.01 ± 0.01 | **1.01** ± 0.02 | 1.01 | 1.00 | 1.02 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_J_S_SAMECENTER | 832.5 ± 16.8 | 839.8 ± 12.3 | 685.6 ± 19.8 | 0.99 ± 0.02 | **1.21** ± 0.04 | 1.01 | 1.18 | 1.21 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_P_I_SAMECENTER | 1229.8 ± 58.5 | 1262.9 ± 50.6 | 1164.2 ± 73.0 | 0.97 ± 0.06 | **1.06** ± 0.08 | 0.99 | 1.04 | 1.05 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_S_J_SAMECENTER | 821.7 ± 15.3 | 819.6 ± 32.8 | 664.4 ± 11.1 | 1.00 ± 0.04 | **1.24** ± 0.03 | 1.02 | 1.16 | 1.24 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_D_I_SAMECENTER | 2734.4 ± 16.6 | 2720.5 ± 18.8 | 2654.0 ± 26.7 | 1.01 ± 0.01 | **1.03** ± 0.01 | 0.99 | 1.03 | 1.03 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_F_H_SAMECENTER | 3213.4 ± 100.2 | 3131.6 ± 92.1 | 3337.9 ± 9.8 | 1.03 ± 0.04 | **0.96** ± 0.03 | 1.01 | 0.94 | 0.95 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_G_G_SAMECENTER | 3333.6 ± 38.1 | 3333.0 ± 49.5 | 3276.7 ± 15.4 | 1.00 ± 0.02 | **1.02** ± 0.01 | 0.97 | 1.02 | 1.01 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_H_F_SAMECENTER | 3200.6 ± 79.6 | 3169.4 ± 67.5 | 3135.3 ± 60.4 | 1.01 ± 0.03 | **1.02** ± 0.03 | 0.96 | 1.02 | 1.02 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_I_D_SAMECENTER | 2694.6 ± 59.7 | 2721.0 ± 71.1 | 2606.0 ± 54.0 | 0.99 ± 0.03 | **1.03** ± 0.03 | 0.99 | 1.03 | 1.03 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_J_P_SAMECENTER | 2084.1 ± 7.6 | 2117.6 ± 15.9 | 2017.8 ± 48.5 | 0.98 ± 0.01 | **1.03** ± 0.03 | 0.98 | 1.04 | 1.04 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_K_S_SAMECENTER | 1417.0 ± 27.3 | 1472.0 ± 28.5 | 976.0 ± 8.6 | 0.96 ± 0.03 | **1.45** ± 0.03 | 1.26 | 1.43 | 1.45 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| VRR_P_J_SAMECENTER | 2093.1 ± 77.8 | 2134.2 ± 66.8 | 1971.8 ± 50.7 | 0.98 ± 0.05 | **1.06** ± 0.05 | 0.96 | 1.06 | 1.06 | 9.7e-08 / 2.5e-07 | 9.7e-08 / 2.5e-07 |
| VRR_S_K_SAMECENTER | 1387.4 ± 46.8 | 1410.4 ± 27.3 | 967.3 ± 6.2 | 0.98 ± 0.04 | **1.43** ± 0.05 | 1.26 | 1.28 | 1.43 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_P_P | 127.6 ± 1.1 | 107.0 ± 6.8 | 117.5 ± 6.4 | 1.19 ± 0.08 | **1.09** ± 0.06 | 1.18 | 1.19 | 1.09 | 6.8e-08 / 1.3e-07 | 8.6e-08 / 1.3e-07 |
| HRR_D_P | 231.5 ± 1.4 | 229.6 ± 4.4 | 206.5 ± 2.8 | 1.01 ± 0.02 | **1.12** ± 0.02 | 1.06 | 1.08 | 1.10 | 1.4e-07 / 1.3e-07 | 1.4e-07 / 1.3e-07 |
| HRR_P_D | 243.2 ± 3.9 | 229.4 ± 5.8 | 216.3 ± 7.1 | 1.06 ± 0.03 | **1.12** ± 0.04 | 1.12 | 1.12 | 1.16 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.3e-07 |
| HRR_D_D | 900.4 ± 17.6 | 682.7 ± 12.5 | 491.9 ± 14.7 | 1.32 ± 0.04 | **1.83** ± 0.07 | 1.58 | 1.50 | 1.86 | 9.4e-08 / 2.7e-07 | 6.6e-08 / 3.7e-07 |
| HRR_F_P | 551.8 ± 16.9 | 548.0 ± 41.5 | 411.7 ± 3.1 | 1.01 ± 0.08 | **1.34** ± 0.04 | 1.21 | 1.23 | 1.38 | 1.1e-07 / 2.0e-07 | 1.1e-07 / 3.1e-07 |
| HRR_P_F | 573.7 ± 22.0 | 523.5 ± 5.8 | 422.6 ± 8.7 | 1.10 ± 0.04 | **1.36** ± 0.06 | 1.29 | 1.30 | 1.41 | 1.1e-07 / 2.3e-07 | 1.5e-07 / 2.3e-07 |
| HRR_D_F | 1589.3 ± 73.0 | 1621.5 ± 73.4 | 981.1 ± 9.5 | 0.98 ± 0.06 | **1.62** ± 0.08 | 1.21 | 1.18 | 1.55 | 1.3e-07 / 5.9e-07 | 1.2e-07 / 8.7e-07 |
| HRR_F_D | 1478.5 ± 50.0 | 1540.0 ± 34.8 | 957.3 ± 11.5 | 0.96 ± 0.04 | **1.54** ± 0.06 | 1.21 | 1.15 | 1.54 | 8.5e-08 / 3.3e-07 | 7.3e-08 / 4.8e-07 |
| HRR_G_P | 1206.1 ± 54.7 | 1245.5 ± 17.3 | 726.4 ± 1.6 | 0.97 ± 0.05 | **1.66** ± 0.08 | 1.36 | 1.33 | 1.66 | 1.1e-07 / 2.4e-07 | 8.4e-08 / 2.4e-07 |
| HRR_P_G | 1170.6 ± 11.4 | 1181.2 ± 6.6 | 735.3 ± 2.9 | 0.99 ± 0.01 | **1.59** ± 0.02 | 1.36 | 1.37 | 1.59 | 9.9e-08 / 1.9e-07 | 8.3e-08 / 2.5e-07 |
| HRR_D_G | 2932.0 ± 75.5 | 2742.6 ± 48.6 | 1740.2 ± 34.9 | 1.07 ± 0.03 | **1.68** ± 0.06 | 1.32 | 1.46 | 1.65 | 2.1e-07 / 5.0e-07 | 2.3e-07 / 5.5e-07 |
| HRR_F_F | 3336.6 ± 91.9 | 3142.3 ± 23.6 | 1922.1 ± 36.9 | 1.06 ± 0.03 | **1.74** ± 0.06 | 1.33 | 1.47 | 1.72 | 9.9e-08 / 5.6e-07 | 1.3e-07 / 6.6e-07 |
| HRR_G_D | 2859.1 ± 69.9 | 2667.2 ± 53.3 | 1727.2 ± 25.5 | 1.07 ± 0.03 | **1.66** ± 0.05 | 1.36 | 1.47 | 1.66 | 1.1e-07 / 4.9e-07 | 9.5e-08 / 4.7e-07 |
| HRR_H_P | 2212.4 ± 105.1 | 2204.5 ± 19.7 | 1261.6 ± 49.3 | 1.00 ± 0.05 | **1.75** ± 0.11 | 1.39 | 1.49 | 1.75 | 1.3e-07 / 2.8e-07 | 9.6e-08 / 3.1e-07 |
| HRR_P_H | 2366.1 ± 87.9 | 2224.3 ± 95.7 | 1380.6 ± 48.9 | 1.06 ± 0.06 | **1.71** ± 0.09 | 1.45 | 1.52 | 1.72 | 1.3e-07 / 2.4e-07 | 1.8e-07 / 2.6e-07 |
| HRR_D_H | 4880.6 ± 74.4 | 4555.8 ± 57.1 | 3227.5 ± 29.2 | 1.07 ± 0.02 | **1.51** ± 0.03 | 1.35 | 1.39 | 1.52 | 1.6e-07 / 6.2e-07 | 1.6e-07 / 6.8e-07 |
| HRR_F_G | 7814.4 ± 134.6 | 5894.6 ± 53.2 | 4072.1 ± 30.1 | 1.33 ± 0.03 | **1.92** ± 0.04 | 1.60 | 1.74 | 1.92 | 1.6e-07 / 1.5e-06 | 1.6e-07 / 1.5e-06 |
| HRR_G_F | 8245.6 ± 80.6 | 5610.8 ± 5.1 | 3587.6 ± 19.0 | 1.47 ± 0.01 | **2.30** ± 0.03 | 1.80 | 1.96 | 2.29 | 2.3e-07 / 7.7e-07 | 2.3e-07 / 7.4e-07 |
| HRR_H_D | 4676.1 ± 60.7 | 4415.0 ± 82.7 | 2998.0 ± 95.6 | 1.06 ± 0.02 | **1.56** ± 0.05 | 1.39 | 1.43 | 1.55 | 1.4e-07 / 7.3e-07 | 2.4e-07 / 4.7e-07 |
| HRR_I_P | 3778.4 ± 88.7 | 3715.4 ± 66.3 | 1905.2 ± 9.6 | 1.02 ± 0.03 | **1.98** ± 0.05 | 1.50 | 1.66 | 1.98 | 1.3e-07 / 3.1e-07 | 1.3e-07 / 2.9e-07 |
| HRR_P_I | 4076.2 ± 467.5 | 3622.3 ± 14.7 | 2399.6 ± 439.5 | 1.13 ± 0.13 | **1.70** ± 0.37 | 1.65 | 1.80 | 1.93 | 1.3e-07 / 2.4e-07 | 1.3e-07 / 3.4e-07 |
| HRR_D_I | 10892.9 ± 95.9 | 8339.1 ± 83.8 | 6090.0 ± 2031.6 | 1.31 ± 0.02 | **1.79** ± 0.60 | 1.78 | 1.85 | 2.23 | 1.8e-07 / 5.4e-07 | 1.4e-07 / 4.8e-07 |
| HRR_F_H | 12201.9 ± 105.4 | 9087.6 ± 103.2 | 6034.1 ± 46.8 | 1.34 ± 0.02 | **2.02** ± 0.02 | 1.77 | 1.70 | 1.95 | 2.1e-07 / 1.6e-06 | 1.9e-07 / 1.3e-06 |
| HRR_G_G | 12979.5 ± 299.3 | 10062.2 ± 37.7 | 7354.8 ± 45.9 | 1.29 ± 0.03 | **1.76** ± 0.04 | 1.52 | 1.65 | 1.61 | 1.2e-07 / 1.0e-06 | 1.1e-07 / 1.1e-06 |
| HRR_H_F | 12107.5 ± 130.2 | 9220.0 ± 48.9 | 6195.5 ± 94.5 | 1.31 ± 0.02 | **1.95** ± 0.04 | 1.61 | 1.87 | 1.97 | 1.3e-07 / 1.8e-06 | 1.1e-07 / 1.2e-06 |
| HRR_I_D | 11290.4 ± 91.9 | 7670.5 ± 106.5 | 4458.3 ± 31.9 | 1.47 ± 0.02 | **2.53** ± 0.03 | 1.95 | 2.02 | 2.53 | 9.9e-08 / 7.1e-07 | 9.6e-08 / 6.4e-07 |
| HRR_J_P | 5995.2 ± 127.3 | 6037.5 ± 142.7 | 3309.2 ± 38.8 | 0.99 ± 0.03 | **1.81** ± 0.04 | 1.64 | 1.74 | 1.83 | 9.5e-08 / 2.8e-07 | 9.6e-08 / 2.8e-07 |
| HRR_P_J | 6034.2 ± 265.1 | 5833.1 ± 64.3 | 3271.5 ± 58.7 | 1.03 ± 0.05 | **1.84** ± 0.09 | 1.68 | 1.77 | 1.87 | 1.7e-07 / 2.6e-07 | 1.5e-07 / 2.2e-07 |
| HRR_P_P_SAMECENTER | 89.9 ± 6.9 | 88.2 ± 7.1 | 105.4 ± 8.0 | 1.02 ± 0.11 | **0.85** ± 0.09 | 1.02 | 1.01 | 0.88 | 9.7e-08 / 7.6e-08 | 9.7e-08 / 7.6e-08 |
| HRR_D_P_SAMECENTER | 154.2 ± 2.6 | 149.4 ± 3.3 | 139.1 ± 4.5 | 1.03 ± 0.03 | **1.11** ± 0.04 | 1.03 | 1.02 | 1.11 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| HRR_P_D_SAMECENTER | 151.2 ± 3.7 | 150.8 ± 3.2 | 138.7 ± 6.2 | 1.00 ± 0.03 | **1.09** ± 0.06 | 1.00 | 1.03 | 1.08 | 5.7e-08 / 9.2e-08 | 5.7e-08 / 9.2e-08 |
| HRR_D_D_SAMECENTER | 238.3 ± 13.9 | 230.0 ± 17.6 | 225.6 ± 5.9 | 1.04 ± 0.10 | **1.06** ± 0.07 | 1.01 | 1.00 | 1.05 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| HRR_F_P_SAMECENTER | 227.7 ± 11.3 | 219.4 ± 18.1 | 209.2 ± 7.6 | 1.04 ± 0.10 | **1.09** ± 0.07 | 1.00 | 1.00 | 1.08 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| HRR_P_F_SAMECENTER | 227.3 ± 6.9 | 223.7 ± 3.8 | 213.3 ± 6.4 | 1.02 ± 0.04 | **1.07** ± 0.05 | 0.99 | 0.99 | 1.04 | 8.9e-08 / 1.7e-07 | 8.9e-08 / 1.7e-07 |
| HRR_D_F_SAMECENTER | 437.2 ± 16.5 | 425.3 ± 7.9 | 381.9 ± 6.1 | 1.03 ± 0.04 | **1.14** ± 0.05 | 1.06 | 1.05 | 1.15 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| HRR_F_D_SAMECENTER | 442.5 ± 25.1 | 424.9 ± 15.8 | 386.1 ± 11.8 | 1.04 ± 0.07 | **1.15** ± 0.07 | 1.06 | 1.05 | 1.14 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| HRR_G_P_SAMECENTER | 391.3 ± 31.7 | 389.8 ± 42.6 | 338.2 ± 1.9 | 1.00 ± 0.14 | **1.16** ± 0.09 | 0.99 | 0.98 | 1.15 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| HRR_P_G_SAMECENTER | 359.0 ± 5.9 | 363.1 ± 9.1 | 336.2 ± 6.5 | 0.99 ± 0.03 | **1.07** ± 0.03 | 0.99 | 0.98 | 1.08 | 8.8e-08 / 1.6e-07 | 8.8e-08 / 1.6e-07 |
| HRR_D_G_SAMECENTER | 800.8 ± 2.3 | 808.1 ± 8.6 | 754.1 ± 5.2 | 0.99 ± 0.01 | **1.06** ± 0.01 | 0.97 | 1.00 | 1.05 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_F_F_SAMECENTER | 869.2 ± 23.5 | 863.0 ± 13.8 | 824.2 ± 11.6 | 1.01 ± 0.03 | **1.05** ± 0.03 | 1.00 | 1.02 | 1.04 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_G_D_SAMECENTER | 816.3 ± 15.3 | 799.5 ± 10.2 | 761.1 ± 9.1 | 1.02 ± 0.02 | **1.07** ± 0.02 | 1.00 | 1.01 | 1.07 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_H_P_SAMECENTER | 638.3 ± 15.6 | 643.7 ± 27.2 | 579.7 ± 10.4 | 0.99 ± 0.05 | **1.10** ± 0.03 | 0.98 | 1.01 | 1.11 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_P_H_SAMECENTER | 633.1 ± 9.3 | 624.9 ± 16.4 | 575.9 ± 7.2 | 1.01 ± 0.03 | **1.10** ± 0.02 | 0.98 | 1.02 | 1.10 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.4e-07 |
| HRR_D_H_SAMECENTER | 1455.3 ± 34.0 | 1457.0 ± 19.7 | 1277.8 ± 6.6 | 1.00 ± 0.03 | **1.14** ± 0.03 | 0.99 | 1.08 | 1.13 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_F_G_SAMECENTER | 1579.7 ± 65.8 | 1605.7 ± 50.0 | 1659.6 ± 17.0 | 0.98 ± 0.05 | **0.95** ± 0.04 | 0.97 | 1.07 | 0.95 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_G_F_SAMECENTER | 1575.5 ± 21.0 | 1593.4 ± 15.2 | 1670.0 ± 109.5 | 0.99 ± 0.02 | **0.94** ± 0.06 | 0.97 | 1.11 | 1.00 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_H_D_SAMECENTER | 1460.9 ± 32.6 | 1465.9 ± 22.0 | 1259.1 ± 8.3 | 1.00 ± 0.03 | **1.16** ± 0.03 | 0.99 | 1.10 | 1.16 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_I_P_SAMECENTER | 1209.5 ± 31.0 | 1224.9 ± 14.3 | 968.1 ± 12.1 | 0.99 ± 0.03 | **1.25** ± 0.04 | 0.97 | 1.08 | 1.26 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_P_I_SAMECENTER | 1237.4 ± 17.3 | 1302.9 ± 124.0 | 962.5 ± 8.0 | 0.95 ± 0.09 | **1.29** ± 0.02 | 0.98 | 1.09 | 1.28 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_D_I_SAMECENTER | 2289.9 ± 28.6 | 2313.1 ± 24.8 | 1861.9 ± 28.7 | 0.99 ± 0.02 | **1.23** ± 0.02 | 1.12 | 1.25 | 1.22 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_F_H_SAMECENTER | 3197.4 ± 33.6 | 3225.0 ± 119.2 | 2139.3 ± 176.1 | 0.99 ± 0.04 | **1.49** ± 0.12 | 1.17 | 1.30 | 1.49 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_G_G_SAMECENTER | 3325.7 ± 40.1 | 3102.6 ± 34.3 | 2512.8 ± 432.6 | 1.07 ± 0.02 | **1.32** ± 0.23 | 1.22 | 1.31 | 1.52 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_H_F_SAMECENTER | 3125.8 ± 54.3 | 3155.4 ± 324.2 | 2121.3 ± 114.1 | 0.99 ± 0.10 | **1.47** ± 0.08 | 1.15 | 1.28 | 1.48 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_I_D_SAMECENTER | 2258.2 ± 42.4 | 2267.8 ± 35.4 | 1864.8 ± 6.6 | 1.00 ± 0.02 | **1.21** ± 0.02 | 1.12 | 1.24 | 1.20 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_J_P_SAMECENTER | 1880.1 ± 18.9 | 1931.8 ± 29.5 | 1500.4 ± 27.7 | 0.97 ± 0.02 | **1.25** ± 0.03 | 1.13 | 1.23 | 1.26 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |
| HRR_P_J_SAMECENTER | 1914.5 ± 53.7 | 1909.1 ± 63.4 | 1499.6 ± 16.1 | 1.00 ± 0.04 | **1.28** ± 0.04 | 1.14 | 1.26 | 1.27 | 9.7e-08 / 2.5e-07 | 1.1e-07 / 3.8e-07 |

#### GCC 15.2.1, float, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 53.2 ± 1.0 | 54.1 ± 0.4 | 54.6 ± 1.2 | 0.98 ± 0.02 | **0.97** ± 0.03 | 1.01 | 1.00 | 0.98 | 1.2e-07 / 6.9e-08 | 1.2e-07 / 6.9e-08 |
| VRR_P_S | 394.1 ± 34.5 | 414.9 ± 97.5 | 328.9 ± 33.1 | 0.95 ± 0.24 | **1.20** ± 0.16 | 0.97 | 1.15 | 1.10 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 1.7e-07 |
| VRR_S_P | 406.2 ± 89.8 | 390.4 ± 57.9 | 326.9 ± 25.8 | 1.04 ± 0.28 | **1.24** ± 0.29 | 1.03 | 1.19 | 1.13 | 1.4e-07 / 1.3e-07 | 1.4e-07 / 1.3e-07 |
| VRR_D_S | 691.8 ± 155.7 | 674.2 ± 93.1 | 602.4 ± 6.8 | 1.03 ± 0.27 | **1.15** ± 0.26 | 1.01 | 1.14 | 1.06 | 1.9e-07 / 1.7e-07 | 1.1e-07 / 1.7e-07 |
| VRR_P_P | 879.7 ± 145.1 | 821.3 ± 163.0 | 723.2 ± 3.5 | 1.07 ± 0.28 | **1.22** ± 0.20 | 1.07 | 1.23 | 1.16 | 1.6e-07 / 1.7e-07 | 1.6e-07 / 2.4e-07 |
| VRR_S_D | 680.9 ± 149.3 | 634.5 ± 137.9 | 640.5 ± 42.9 | 1.07 ± 0.33 | **1.06** ± 0.24 | 1.01 | 1.13 | 1.05 | 1.6e-07 / 1.4e-07 | 1.6e-07 / 1.4e-07 |
| VRR_D_P | 1683.1 ± 35.6 | 1379.8 ± 99.8 | 1314.7 ± 89.8 | 1.22 ± 0.09 | **1.28** ± 0.09 | 1.21 | 1.26 | 1.26 | 1.3e-07 / 2.1e-07 | 1.5e-07 / 2.0e-07 |
| VRR_F_S | 1122.4 ± 168.9 | 1076.9 ± 133.0 | 1062.8 ± 87.6 | 1.04 ± 0.20 | **1.06** ± 0.18 | 1.03 | 1.07 | 1.14 | 1.4e-07 / 1.2e-07 | 1.4e-07 / 1.2e-07 |
| VRR_P_D | 1550.1 ± 48.9 | 1320.6 ± 126.2 | 1491.3 ± 137.8 | 1.17 ± 0.12 | **1.04** ± 0.10 | 1.10 | 1.15 | 1.20 | 1.2e-07 / 2.7e-07 | 1.3e-07 / 2.5e-07 |
| VRR_S_F | 1090.4 ± 83.2 | 1182.4 ± 59.1 | 999.7 ± 28.5 | 0.92 ± 0.08 | **1.09** ± 0.09 | 0.98 | 1.19 | 1.18 | 1.5e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_D | 6457.3 ± 451.4 | 4697.7 ± 343.6 | 2937.4 ± 31.8 | 1.37 ± 0.14 | **2.20** ± 0.16 | 1.60 | 1.96 | 2.16 | 1.4e-07 / 2.0e-07 | 1.4e-07 / 2.2e-07 |
| VRR_F_P | 5684.8 ± 807.9 | 2638.5 ± 35.2 | 2107.1 ± 45.1 | 2.15 ± 0.31 | **2.70** ± 0.39 | 2.47 | 2.68 | 2.71 | 2.0e-07 / 2.0e-07 | 1.1e-07 / 1.9e-07 |
| VRR_G_S | 1948.7 ± 41.2 | 1974.9 ± 46.2 | 1891.7 ± 258.6 | 0.99 ± 0.03 | **1.03** ± 0.14 | 1.24 | 1.06 | 1.25 | 1.1e-07 / 1.5e-07 | 9.7e-08 / 1.5e-07 |
| VRR_P_F | 4565.8 ± 500.0 | 3059.0 ± 109.0 | 2438.8 ± 108.2 | 1.49 ± 0.17 | **1.87** ± 0.22 | 1.63 | 1.91 | 1.89 | 1.7e-07 / 1.9e-07 | 1.4e-07 / 1.3e-07 |
| VRR_S_G | 2046.7 ± 117.5 | 2058.6 ± 95.6 | 1747.6 ± 98.6 | 0.99 ± 0.07 | **1.17** ± 0.09 | 1.25 | 1.30 | 1.28 | 1.8e-07 / 1.4e-07 | 1.7e-07 / 1.3e-07 |
| VRR_D_F | 15710.9 ± 225.7 | 9972.3 ± 134.4 | 6420.9 ± 289.6 | 1.58 ± 0.03 | **2.45** ± 0.12 | 1.83 | 2.05 | 2.46 | 2.2e-07 / 1.9e-07 | 1.8e-07 / 2.1e-07 |
| VRR_F_D | 17316.7 ± 371.8 | 10604.5 ± 372.1 | 5632.7 ± 145.4 | 1.63 ± 0.07 | **3.07** ± 0.10 | 2.12 | 2.41 | 3.04 | 2.3e-07 / 2.1e-07 | 2.6e-07 / 2.1e-07 |
| VRR_G_P | 13497.6 ± 496.7 | 6054.5 ± 336.3 | 4142.2 ± 1.4 | 2.23 ± 0.15 | **3.26** ± 0.12 | 2.85 | 3.14 | 2.94 | 2.2e-07 / 1.7e-07 | 1.4e-07 / 1.7e-07 |
| VRR_H_S | 4015.4 ± 67.3 | 3916.3 ± 34.4 | 3134.9 ± 345.0 | 1.03 ± 0.02 | **1.28** ± 0.14 | 1.39 | 1.35 | 1.33 | 1.7e-07 / 1.9e-07 | 9.1e-08 / 1.5e-07 |
| VRR_P_G | 10541.2 ± 450.9 | 6996.0 ± 273.8 | 4678.4 ± 199.7 | 1.51 ± 0.09 | **2.25** ± 0.14 | 1.72 | 2.14 | 2.25 | 2.2e-07 / 1.7e-07 | 2.2e-07 / 2.2e-07 |
| VRR_S_H | 4167.6 ± 298.7 | 3868.7 ± 51.1 | 3057.8 ± 55.0 | 1.08 ± 0.08 | **1.36** ± 0.10 | 1.46 | 1.37 | 1.37 | 2.9e-07 / 1.4e-07 | 2.0e-07 / 1.4e-07 |
| VRR_D_G | 34367.0 ± 729.3 | 21794.3 ± 105.2 | 15851.7 ± 366.0 | 1.58 ± 0.03 | **2.17** ± 0.07 | 1.76 | 1.74 | 2.14 | 1.2e-07 / 2.0e-07 | 1.1e-07 / 2.4e-07 |
| VRR_F_F | 43279.4 ± 614.8 | 29579.1 ± 1149.7 | 14575.4 ± 442.5 | 1.46 ± 0.06 | **2.97** ± 0.10 | 2.41 | 2.42 | 3.04 | 1.8e-07 / 3.3e-07 | 9.2e-08 / 2.8e-07 |
| VRR_G_D | 42147.5 ± 1333.5 | 22336.0 ± 321.6 | 12078.7 ± 436.2 | 1.89 ± 0.07 | **3.49** ± 0.17 | 2.47 | 2.76 | 3.43 | 1.3e-07 / 2.4e-07 | 1.0e-07 / 3.0e-07 |
| VRR_H_P | 27581.8 ± 412.7 | 11256.8 ± 234.9 | 6615.7 ± 157.5 | 2.45 ± 0.06 | **4.17** ± 0.12 | 3.15 | 3.54 | 4.00 | 1.6e-07 / 2.2e-07 | 1.0e-07 / 2.7e-07 |
| VRR_I_S | 8286.5 ± 61.7 | 7862.4 ± 438.2 | 4628.4 ± 285.1 | 1.05 ± 0.06 | **1.79** ± 0.11 | 1.65 | 1.84 | 1.78 | 1.0e-07 / 1.1e-07 | 9.5e-08 / 1.5e-07 |
| VRR_P_H | 21469.0 ± 288.1 | 12742.6 ± 163.9 | 7684.0 ± 67.2 | 1.68 ± 0.03 | **2.79** ± 0.04 | 1.94 | 2.20 | 2.71 | 1.3e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_S_I | 8825.9 ± 547.7 | 7813.8 ± 84.3 | 5015.7 ± 242.6 | 1.13 ± 0.07 | **1.76** ± 0.14 | 1.72 | 1.91 | 1.86 | 1.3e-07 / 1.7e-07 | 1.2e-07 / 2.2e-07 |
| VRR_D_H | 72859.8 ± 631.9 | 32379.8 ± 339.1 | 29278.4 ± 141.7 | 2.25 ± 0.03 | **2.49** ± 0.02 | 1.94 | 2.45 | 2.50 | 1.7e-07 / 2.2e-07 | 2.1e-07 / 2.0e-07 |
| VRR_F_G | 101049.7 ± 1593.6 | 68208.3 ± 17874.6 | 20465.8 ± 546.7 | 1.48 ± 0.39 | **4.94** ± 0.15 | 3.44 | 3.37 | 4.88 | 1.6e-07 / 2.4e-07 | 1.0e-07 / 3.2e-07 |
| VRR_G_F | 138225.9 ± 22591.3 | 58688.1 ± 624.4 | 17567.5 ± 987.9 | 2.36 ± 0.39 | **7.87** ± 1.36 | 5.28 | 5.40 | 8.00 | 1.3e-07 / 3.2e-07 | 1.2e-07 / 3.7e-07 |
| VRR_H_D | 108251.5 ± 853.4 | 31901.3 ± 549.7 | 17655.6 ± 95.6 | 3.39 ± 0.06 | **6.13** ± 0.06 | 4.83 | 5.09 | 6.11 | 1.5e-07 / 3.5e-07 | 2.8e-07 / 3.6e-07 |
| VRR_I_P | 63428.1 ± 373.1 | 23251.2 ± 239.1 | 13174.2 ± 780.6 | 2.73 ± 0.03 | **4.81** ± 0.29 | 3.90 | 4.18 | 4.88 | 9.5e-08 / 2.4e-07 | 6.7e-08 / 2.9e-07 |
| VRR_J_S | 14179.9 ± 356.8 | 14824.2 ± 169.0 | 7342.6 ± 367.4 | 0.96 ± 0.03 | **1.93** ± 0.11 | 1.63 | 1.96 | 1.91 | 8.9e-08 / 1.6e-07 | 9.3e-08 / 1.6e-07 |
| VRR_P_I | 37354.2 ± 800.9 | 23889.6 ± 575.9 | 14657.9 ± 386.7 | 1.56 ± 0.05 | **2.55** ± 0.09 | 1.97 | 2.11 | 2.52 | 1.3e-07 / 2.1e-07 | 1.9e-07 / 2.1e-07 |
| VRR_S_J | 14787.8 ± 569.6 | 15010.9 ± 279.3 | 7406.0 ± 95.9 | 0.99 ± 0.04 | **2.00** ± 0.08 | 1.76 | 2.04 | 1.99 | 1.8e-07 / 1.7e-07 | 1.8e-07 / 1.8e-07 |
| VRR_D_I | 125277.1 ± 816.4 | 50901.1 ± 3187.1 | 28945.4 ± 558.6 | 2.46 ± 0.15 | **4.33** ± 0.09 | 2.82 | 2.85 | 4.11 | 8.6e-08 / 2.1e-07 | 9.4e-08 / 2.5e-07 |
| VRR_F_H | 196569.0 ± 1642.2 | 96585.9 ± 15474.2 | 58486.2 ± 15127.7 | 2.04 ± 0.33 | **3.36** ± 0.87 | 3.56 | 3.73 | 3.94 | 9.1e-08 / 2.7e-07 | 1.4e-07 / 3.1e-07 |
| VRR_G_G | 220946.4 ± 602.1 | 135934.5 ± 614.8 | 33857.5 ± 1002.7 | 1.63 ± 0.01 | **6.53** ± 0.19 | 4.76 | 4.88 | 6.58 | 1.3e-07 / 3.0e-07 | 1.6e-07 / 3.4e-07 |
| VRR_H_F | 225177.3 ± 1097.8 | 88082.1 ± 1590.7 | 25891.9 ± 1539.1 | 2.56 ± 0.05 | **8.70** ± 0.52 | 6.00 | 6.03 | 8.33 | 7.1e-08 / 3.3e-07 | 2.1e-07 / 3.9e-07 |
| VRR_I_D | 195184.6 ± 435.0 | 48885.8 ± 2964.1 | 21309.7 ± 764.0 | 3.99 ± 0.24 | **9.16** ± 0.33 | 6.29 | 6.81 | 9.09 | 9.7e-08 / 4.1e-07 | 2.2e-07 / 4.9e-07 |
| VRR_J_P | 105575.3 ± 59.8 | 36092.9 ± 588.8 | 17115.8 ± 289.1 | 2.93 ± 0.05 | **6.17** ± 0.10 | 4.61 | 4.97 | 5.94 | 1.9e-07 / 2.7e-07 | 1.9e-07 / 2.6e-07 |
| VRR_K_S | 23781.6 ± 841.7 | 25344.5 ± 498.7 | 10719.6 ± 324.8 | 0.94 ± 0.04 | **2.22** ± 0.10 | 1.81 | 1.91 | 2.21 | 1.2e-07 / 1.8e-07 | 1.2e-07 / 2.4e-07 |
| VRR_P_J | 71246.9 ± 440.0 | 36675.8 ± 274.3 | 22543.0 ± 164.4 | 1.94 ± 0.02 | **3.16** ± 0.03 | 2.53 | 2.97 | 3.28 | 8.9e-08 / 1.8e-07 | 8.6e-08 / 3.1e-07 |
| VRR_S_K | 24670.6 ± 1642.9 | 25985.3 ± 584.1 | 11026.5 ± 489.7 | 0.95 ± 0.07 | **2.24** ± 0.18 | 1.90 | 2.05 | 2.33 | 1.1e-07 / 1.4e-07 | 1.0e-07 / 1.6e-07 |
| VRR_S_S_SAMECENTER | 55.4 ± 0.4 | 55.6 ± 0.6 | 55.2 ± 0.4 | 1.00 ± 0.01 | **1.00** ± 0.01 | 1.01 | 1.01 | 1.00 | 1.2e-07 / 6.9e-08 | 1.2e-07 / 6.9e-08 |
| VRR_P_S_SAMECENTER | 336.8 ± 35.6 | 348.7 ± 43.0 | 313.6 ± 8.2 | 0.97 ± 0.16 | **1.07** ± 0.12 | 0.93 | 1.05 | 1.07 | 1.1e-07 / 9.0e-08 | 1.1e-07 / 9.0e-08 |
| VRR_S_P_SAMECENTER | 370.1 ± 76.5 | 372.1 ± 88.7 | 316.4 ± 6.7 | 0.99 ± 0.31 | **1.17** ± 0.24 | 1.01 | 1.13 | 1.17 | 1.1e-07 / 9.0e-08 | 1.1e-07 / 9.0e-08 |
| VRR_D_S_SAMECENTER | 646.7 ± 128.0 | 651.6 ± 131.7 | 601.5 ± 28.2 | 0.99 ± 0.28 | **1.08** ± 0.22 | 0.98 | 1.08 | 1.06 | 1.3e-07 / 1.8e-07 | 1.3e-07 / 1.8e-07 |
| VRR_P_P_SAMECENTER | 793.0 ± 221.7 | 791.2 ± 137.9 | 719.9 ± 34.8 | 1.00 ± 0.33 | **1.10** ± 0.31 | 0.88 | 1.02 | 1.08 | 1.3e-07 / 1.8e-07 | 1.3e-07 / 1.8e-07 |
| VRR_S_D_SAMECENTER | 645.7 ± 142.1 | 646.7 ± 74.7 | 597.3 ± 33.9 | 1.00 ± 0.25 | **1.08** ± 0.25 | 0.95 | 1.04 | 1.04 | 1.3e-07 / 1.8e-07 | 1.3e-07 / 1.8e-07 |
| VRR_D_P_SAMECENTER | 1150.3 ± 138.9 | 1343.0 ± 109.7 | 1437.8 ± 58.5 | 0.86 ± 0.12 | **0.80** ± 0.10 | 0.78 | 0.83 | 0.87 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| VRR_F_S_SAMECENTER | 1071.3 ± 54.6 | 1163.0 ± 149.9 | 1066.4 ± 76.1 | 0.92 ± 0.13 | **1.00** ± 0.09 | 0.90 | 0.96 | 0.99 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| VRR_P_D_SAMECENTER | 1116.2 ± 278.5 | 1288.8 ± 411.2 | 1374.5 ± 88.0 | 0.87 ± 0.35 | **0.81** ± 0.21 | 0.77 | 0.84 | 0.80 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| VRR_S_F_SAMECENTER | 1045.8 ± 64.0 | 1061.4 ± 188.3 | 1061.2 ± 81.5 | 0.99 ± 0.18 | **0.99** ± 0.10 | 0.99 | 1.05 | 0.98 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| VRR_D_D_SAMECENTER | 1813.9 ± 180.8 | 1921.2 ± 161.3 | 1899.8 ± 38.5 | 0.94 ± 0.12 | **0.95** ± 0.10 | 0.99 | 1.03 | 0.97 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_F_P_SAMECENTER | 1790.5 ± 51.7 | 1955.0 ± 97.2 | 1845.0 ± 132.0 | 0.92 ± 0.05 | **0.97** ± 0.07 | 0.97 | 0.98 | 0.88 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_G_S_SAMECENTER | 1391.7 ± 47.6 | 1471.2 ± 194.6 | 1397.1 ± 52.2 | 0.95 ± 0.13 | **1.00** ± 0.05 | 0.93 | 0.98 | 0.94 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_P_F_SAMECENTER | 1522.3 ± 84.2 | 1551.7 ± 35.7 | 1839.3 ± 216.0 | 0.98 ± 0.06 | **0.83** ± 0.11 | 0.99 | 0.99 | 0.85 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_S_G_SAMECENTER | 1442.2 ± 239.1 | 1476.6 ± 248.5 | 1427.1 ± 70.8 | 0.98 ± 0.23 | **1.01** ± 0.17 | 0.93 | 0.98 | 1.02 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| VRR_D_F_SAMECENTER | 4110.8 ± 296.9 | 3589.1 ± 123.4 | 2751.8 ± 58.4 | 1.15 ± 0.09 | **1.49** ± 0.11 | 1.09 | 1.13 | 1.22 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_F_D_SAMECENTER | 4168.2 ± 707.4 | 3953.1 ± 496.5 | 3391.9 ± 103.6 | 1.05 ± 0.22 | **1.23** ± 0.21 | 1.09 | 1.00 | 1.36 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_G_P_SAMECENTER | 2432.4 ± 147.5 | 2655.8 ± 238.4 | 2326.1 ± 242.9 | 0.92 ± 0.10 | **1.05** ± 0.13 | 0.98 | 0.94 | 0.93 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_H_S_SAMECENTER | 1916.9 ± 127.2 | 2158.3 ± 163.8 | 1887.9 ± 163.2 | 0.89 ± 0.09 | **1.02** ± 0.11 | 0.91 | 0.86 | 0.97 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_P_G_SAMECENTER | 2648.7 ± 366.1 | 2548.0 ± 43.6 | 2186.4 ± 52.7 | 1.04 ± 0.14 | **1.21** ± 0.17 | 1.12 | 0.93 | 1.19 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_S_H_SAMECENTER | 1746.9 ± 175.2 | 1838.2 ± 187.5 | 1753.4 ± 243.3 | 0.95 ± 0.14 | **1.00** ± 0.17 | 0.87 | 0.91 | 1.02 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| VRR_D_G_SAMECENTER | 9271.8 ± 288.2 | 9254.4 ± 152.3 | 6910.8 ± 186.3 | 1.00 ± 0.04 | **1.34** ± 0.06 | 1.05 | 0.99 | 1.31 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_F_F_SAMECENTER | 10586.8 ± 908.3 | 10567.0 ± 329.6 | 7155.8 ± 20.3 | 1.00 ± 0.09 | **1.48** ± 0.13 | 0.96 | 1.01 | 1.39 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_G_D_SAMECENTER | 9155.4 ± 935.0 | 9882.1 ± 443.2 | 7033.5 ± 105.4 | 0.93 ± 0.10 | **1.30** ± 0.13 | 1.00 | 0.95 | 1.28 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_H_P_SAMECENTER | 5186.0 ± 571.6 | 5277.8 ± 312.0 | 3791.4 ± 104.6 | 0.98 ± 0.12 | **1.37** ± 0.16 | 0.87 | 1.11 | 1.42 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_I_S_SAMECENTER | 2300.7 ± 321.5 | 2621.2 ± 246.2 | 2222.0 ± 240.5 | 0.88 ± 0.15 | **1.04** ± 0.18 | 0.75 | 1.01 | 1.04 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_P_H_SAMECENTER | 5294.8 ± 176.0 | 5520.9 ± 86.5 | 3648.7 ± 94.8 | 0.96 ± 0.04 | **1.45** ± 0.06 | 0.89 | 1.11 | 1.44 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_S_I_SAMECENTER | 2343.5 ± 224.2 | 3002.7 ± 247.4 | 2297.5 ± 209.2 | 0.78 ± 0.10 | **1.02** ± 0.13 | 0.75 | 1.01 | 1.04 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| VRR_D_H_SAMECENTER | 14546.1 ± 727.6 | 14960.8 ± 529.7 | 9580.0 ± 819.8 | 0.97 ± 0.06 | **1.52** ± 0.15 | 0.97 | 0.97 | 1.54 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.8e-07 |
| VRR_F_G_SAMECENTER | 16345.0 ± 469.0 | 16308.6 ± 283.5 | 7926.1 ± 382.1 | 1.00 ± 0.03 | **2.06** ± 0.12 | 1.01 | 1.00 | 1.92 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.4e-07 |
| VRR_G_F_SAMECENTER | 16380.7 ± 411.1 | 15942.4 ± 137.4 | 7852.3 ± 88.2 | 1.03 ± 0.03 | **2.09** ± 0.06 | 1.01 | 1.03 | 1.99 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.4e-07 |
| VRR_H_D_SAMECENTER | 15315.2 ± 623.4 | 14935.3 ± 567.1 | 9448.9 ± 502.5 | 1.03 ± 0.06 | **1.62** ± 0.11 | 1.05 | 1.02 | 1.60 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.8e-07 |
| VRR_I_P_SAMECENTER | 10804.4 ± 127.8 | 10235.5 ± 288.0 | 7969.2 ± 395.2 | 1.06 ± 0.03 | **1.36** ± 0.07 | 1.00 | 0.97 | 1.32 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.8e-07 |
| VRR_J_S_SAMECENTER | 4979.2 ± 496.4 | 4417.3 ± 84.9 | 3601.0 ± 165.1 | 1.13 ± 0.11 | **1.38** ± 0.15 | 1.09 | 1.27 | 1.34 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| VRR_P_I_SAMECENTER | 11001.8 ± 260.3 | 11168.1 ± 660.2 | 8016.1 ± 103.0 | 0.99 ± 0.06 | **1.37** ± 0.04 | 1.01 | 1.00 | 1.33 | 9.2e-08 / 2.2e-07 | 9.2e-08 / 1.8e-07 |
| VRR_S_J_SAMECENTER | 4618.5 ± 289.5 | 4251.4 ± 357.8 | 3684.6 ± 263.7 | 1.09 ± 0.11 | **1.25** ± 0.12 | 1.05 | 1.14 | 1.28 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| VRR_D_I_SAMECENTER | 21084.1 ± 656.1 | 20865.4 ± 587.8 | 11241.1 ± 513.2 | 1.01 ± 0.04 | **1.88** ± 0.10 | 1.03 | 1.06 | 1.89 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_F_H_SAMECENTER | 22896.2 ± 293.3 | 23048.3 ± 488.5 | 13275.0 ± 322.0 | 0.99 ± 0.02 | **1.72** ± 0.05 | 1.01 | 0.98 | 1.78 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_G_G_SAMECENTER | 23658.6 ± 480.3 | 24243.8 ± 527.2 | 14072.3 ± 1702.1 | 0.98 ± 0.03 | **1.68** ± 0.21 | 0.99 | 1.03 | 1.68 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_H_F_SAMECENTER | 23134.5 ± 377.9 | 23187.9 ± 578.1 | 13195.5 ± 331.3 | 1.00 ± 0.03 | **1.75** ± 0.05 | 1.00 | 1.03 | 1.79 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_I_D_SAMECENTER | 20652.3 ± 125.0 | 20429.8 ± 208.2 | 10927.3 ± 117.7 | 1.01 ± 0.01 | **1.89** ± 0.02 | 1.01 | 1.04 | 1.77 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_J_P_SAMECENTER | 17157.8 ± 801.3 | 17912.0 ± 900.6 | 11807.9 ± 283.3 | 0.96 ± 0.07 | **1.45** ± 0.08 | 1.02 | 1.00 | 1.46 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_K_S_SAMECENTER | 7968.0 ± 110.5 | 8476.3 ± 144.1 | 5681.4 ± 52.3 | 0.94 ± 0.02 | **1.40** ± 0.02 | 1.08 | 1.33 | 1.39 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| VRR_P_J_SAMECENTER | 17567.1 ± 742.4 | 17853.5 ± 763.0 | 11817.2 ± 933.7 | 0.98 ± 0.06 | **1.49** ± 0.13 | 1.03 | 1.04 | 1.52 | 1.3e-07 / 3.3e-07 | 1.4e-07 / 3.3e-07 |
| VRR_S_K_SAMECENTER | 8002.1 ± 572.9 | 8679.7 ± 549.5 | 5948.6 ± 185.2 | 0.92 ± 0.09 | **1.35** ± 0.11 | 1.06 | 1.27 | 1.39 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_P_P | 825.2 ± 154.9 | 735.3 ± 177.4 | 764.1 ± 44.0 | 1.12 ± 0.34 | **1.08** ± 0.21 | 1.10 | 1.22 | 1.02 | 1.4e-07 / 2.7e-07 | 1.4e-07 / 2.7e-07 |
| HRR_D_P | 1252.0 ± 115.7 | 1257.6 ± 140.8 | 1331.7 ± 38.1 | 1.00 ± 0.14 | **0.94** ± 0.09 | 0.98 | 1.02 | 0.88 | 1.6e-07 / 2.1e-07 | 1.2e-07 / 2.1e-07 |
| HRR_P_D | 1364.6 ± 93.2 | 1345.3 ± 142.5 | 1341.2 ± 42.6 | 1.01 ± 0.13 | **1.02** ± 0.08 | 1.01 | 1.08 | 0.93 | 1.4e-07 / 6.4e-07 | 1.4e-07 / 6.4e-07 |
| HRR_D_D | 3810.0 ± 177.9 | 3308.7 ± 342.7 | 2455.0 ± 118.5 | 1.15 ± 0.13 | **1.55** ± 0.10 | 1.37 | 1.50 | 1.57 | 1.5e-07 / 2.3e-07 | 1.5e-07 / 3.9e-07 |
| HRR_F_P | 2537.2 ± 90.6 | 2459.6 ± 196.1 | 2313.2 ± 247.0 | 1.03 ± 0.09 | **1.10** ± 0.12 | 1.09 | 1.14 | 1.20 | 1.5e-07 / 3.8e-07 | 1.2e-07 / 3.8e-07 |
| HRR_P_F | 2766.2 ± 321.6 | 2690.1 ± 187.0 | 2216.5 ± 18.6 | 1.03 ± 0.14 | **1.25** ± 0.15 | 1.23 | 1.23 | 1.24 | 2.1e-07 / 7.3e-07 | 1.9e-07 / 5.1e-07 |
| HRR_D_F | 6893.8 ± 486.4 | 7094.7 ± 385.9 | 4042.9 ± 97.5 | 0.97 ± 0.09 | **1.71** ± 0.13 | 1.17 | 1.36 | 1.64 | 4.0e-07 / 1.9e-06 | 4.7e-07 / 1.4e-06 |
| HRR_F_D | 6864.5 ± 243.0 | 6619.3 ± 112.4 | 4050.7 ± 56.7 | 1.04 ± 0.04 | **1.69** ± 0.06 | 1.23 | 1.40 | 1.67 | 1.7e-07 / 5.8e-07 | 1.8e-07 / 4.3e-07 |
| HRR_G_P | 5837.9 ± 277.1 | 5991.2 ± 143.6 | 3658.6 ± 128.2 | 0.97 ± 0.05 | **1.60** ± 0.09 | 1.29 | 1.46 | 1.56 | 1.5e-07 / 4.2e-07 | 1.5e-07 / 2.6e-07 |
| HRR_P_G | 5765.1 ± 183.9 | 5830.1 ± 109.5 | 3530.8 ± 134.1 | 0.99 ± 0.04 | **1.63** ± 0.08 | 1.34 | 1.48 | 1.58 | 2.7e-07 / 5.7e-07 | 2.7e-07 / 5.7e-07 |
| HRR_D_G | 14043.7 ± 363.5 | 13725.5 ± 697.0 | 6850.7 ± 193.3 | 1.02 ± 0.06 | **2.05** ± 0.08 | 1.23 | 1.50 | 2.02 | 2.7e-07 / 9.9e-07 | 2.0e-07 / 8.9e-07 |
| HRR_F_F | 16059.8 ± 449.6 | 16897.2 ± 706.2 | 9436.7 ± 237.9 | 0.95 ± 0.05 | **1.70** ± 0.06 | 1.18 | 1.46 | 1.67 | 1.3e-07 / 6.7e-07 | 1.3e-07 / 3.3e-07 |
| HRR_G_D | 13483.6 ± 561.0 | 14011.2 ± 497.0 | 6881.7 ± 175.6 | 0.96 ± 0.05 | **1.96** ± 0.10 | 1.27 | 1.43 | 1.94 | 1.4e-07 / 8.3e-07 | 1.5e-07 / 4.2e-07 |
| HRR_H_P | 10792.4 ± 445.2 | 10579.0 ± 186.9 | 5869.4 ± 57.4 | 1.02 ± 0.05 | **1.84** ± 0.08 | 1.32 | 1.61 | 1.84 | 9.7e-08 / 5.2e-07 | 1.1e-07 / 3.8e-07 |
| HRR_P_H | 11304.4 ± 637.0 | 10575.5 ± 368.4 | 5970.5 ± 177.8 | 1.07 ± 0.07 | **1.89** ± 0.12 | 1.36 | 1.60 | 1.85 | 1.6e-07 / 5.2e-07 | 1.6e-07 / 5.2e-07 |
| HRR_D_H | 24877.4 ± 318.1 | 23786.4 ± 1095.5 | 13770.8 ± 326.5 | 1.05 ± 0.05 | **1.81** ± 0.05 | 1.28 | 1.25 | 1.76 | 2.6e-07 / 9.5e-07 | 2.5e-07 / 9.5e-07 |
| HRR_F_G | 28965.5 ± 539.4 | 26908.1 ± 538.8 | 14595.6 ± 339.1 | 1.08 ± 0.03 | **1.98** ± 0.06 | 1.27 | 1.33 | 2.00 | 4.3e-07 / 2.8e-06 | 2.6e-07 / 3.2e-06 |
| HRR_G_F | 29851.5 ± 218.3 | 25838.9 ± 744.9 | 14246.4 ± 231.6 | 1.16 ± 0.03 | **2.10** ± 0.04 | 1.34 | 1.45 | 2.11 | 1.1e-07 / 8.6e-07 | 8.4e-08 / 4.8e-07 |
| HRR_H_D | 24046.8 ± 1429.1 | 23624.0 ± 1241.2 | 13535.6 ± 42.3 | 1.02 ± 0.08 | **1.78** ± 0.11 | 1.23 | 1.33 | 1.74 | 8.2e-08 / 7.8e-07 | 8.1e-08 / 6.1e-07 |
| HRR_I_P | 19899.3 ± 288.0 | 20259.6 ± 804.6 | 9258.6 ± 189.6 | 0.98 ± 0.04 | **2.15** ± 0.05 | 1.46 | 1.62 | 2.13 | 7.6e-08 / 5.2e-07 | 8.4e-08 / 4.0e-07 |
| HRR_P_I | 20401.6 ± 1934.2 | 21034.7 ± 1507.6 | 9695.5 ± 581.0 | 0.97 ± 0.12 | **2.10** ± 0.24 | 1.48 | 1.70 | 2.13 | 2.5e-07 / 5.3e-07 | 2.0e-07 / 4.1e-07 |
| HRR_D_I | 41666.3 ± 459.2 | 37369.0 ± 169.4 | 23079.7 ± 7471.0 | 1.11 ± 0.01 | **1.81** ± 0.58 | 1.51 | 1.58 | 2.15 | 1.1e-07 / 6.8e-07 | 1.6e-07 / 6.8e-07 |
| HRR_F_H | 43209.6 ± 556.6 | 40506.4 ± 1074.1 | 18020.1 ± 1723.5 | 1.07 ± 0.03 | **2.40** ± 0.23 | 1.41 | 1.36 | 2.50 | 1.8e-07 / 2.3e-06 | 2.3e-07 / 3.0e-06 |
| HRR_G_G | 45133.5 ± 1447.9 | 43528.1 ± 1310.7 | 18364.5 ± 457.8 | 1.04 ± 0.05 | **2.46** ± 0.10 | 1.34 | 1.38 | 2.28 | 8.3e-08 / 5.5e-07 | 7.0e-08 / 4.1e-07 |
| HRR_H_F | 43407.5 ± 555.7 | 40360.4 ± 579.4 | 18102.2 ± 1452.3 | 1.08 ± 0.02 | **2.40** ± 0.19 | 1.39 | 1.43 | 2.29 | 1.6e-07 / 8.6e-07 | 1.3e-07 / 5.4e-07 |
| HRR_I_D | 41036.1 ± 344.3 | 36607.1 ± 673.4 | 18164.5 ± 509.3 | 1.12 ± 0.02 | **2.26** ± 0.07 | 1.51 | 1.57 | 2.28 | 1.1e-07 / 6.9e-07 | 1.0e-07 / 7.0e-07 |
| HRR_J_P | 32711.1 ± 696.0 | 33068.8 ± 499.5 | 16667.0 ± 473.8 | 0.99 ± 0.03 | **1.96** ± 0.07 | 1.49 | 1.61 | 1.90 | 1.3e-07 / 5.9e-07 | 1.3e-07 / 6.7e-07 |
| HRR_P_J | 32635.3 ± 150.3 | 31798.9 ± 855.6 | 15847.2 ± 298.6 | 1.03 ± 0.03 | **2.06** ± 0.04 | 1.55 | 1.63 | 2.02 | 1.4e-07 / 3.5e-07 | 1.0e-07 / 2.4e-07 |
| HRR_P_P_SAMECENTER | 649.5 ± 134.9 | 652.2 ± 67.5 | 673.1 ± 22.4 | 1.00 ± 0.23 | **0.96** ± 0.20 | 0.93 | 1.02 | 0.96 | 1.3e-07 / 1.8e-07 | 1.3e-07 / 1.8e-07 |
| HRR_D_P_SAMECENTER | 1232.0 ± 140.3 | 1197.1 ± 243.2 | 943.8 ± 37.9 | 1.03 ± 0.24 | **1.31** ± 0.16 | 0.99 | 1.05 | 1.17 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| HRR_P_D_SAMECENTER | 1236.7 ± 148.6 | 1232.0 ± 142.1 | 963.8 ± 42.4 | 1.00 ± 0.17 | **1.28** ± 0.16 | 0.99 | 1.06 | 1.21 | 1.2e-07 / 1.4e-07 | 1.2e-07 / 1.4e-07 |
| HRR_D_D_SAMECENTER | 1603.1 ± 194.7 | 1607.1 ± 93.9 | 1426.2 ± 6.5 | 1.00 ± 0.13 | **1.12** ± 0.14 | 0.93 | 0.96 | 1.11 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| HRR_F_P_SAMECENTER | 1515.8 ± 50.5 | 1477.3 ± 93.7 | 1445.9 ± 38.7 | 1.03 ± 0.07 | **1.05** ± 0.04 | 0.93 | 0.99 | 1.05 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| HRR_P_F_SAMECENTER | 1536.7 ± 222.9 | 1546.1 ± 208.1 | 1366.9 ± 12.6 | 0.99 ± 0.20 | **1.12** ± 0.16 | 0.96 | 0.99 | 1.07 | 1.5e-07 / 2.5e-07 | 1.5e-07 / 2.5e-07 |
| HRR_D_F_SAMECENTER | 2336.9 ± 275.4 | 2304.0 ± 282.4 | 2154.4 ± 290.1 | 1.01 ± 0.17 | **1.08** ± 0.19 | 1.04 | 1.05 | 1.07 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_F_D_SAMECENTER | 2126.7 ± 261.7 | 2265.3 ± 211.7 | 2061.9 ± 30.3 | 0.94 ± 0.15 | **1.03** ± 0.13 | 0.92 | 1.00 | 0.98 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_G_P_SAMECENTER | 2000.2 ± 176.7 | 2037.3 ± 209.7 | 2098.2 ± 146.5 | 0.98 ± 0.13 | **0.95** ± 0.11 | 0.86 | 0.91 | 0.91 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_P_G_SAMECENTER | 1950.5 ± 64.3 | 1997.3 ± 202.1 | 2029.4 ± 25.1 | 0.98 ± 0.10 | **0.96** ± 0.03 | 0.87 | 0.96 | 0.93 | 1.0e-07 / 1.5e-07 | 1.0e-07 / 1.5e-07 |
| HRR_D_G_SAMECENTER | 3256.6 ± 48.3 | 3454.7 ± 102.3 | 3207.8 ± 116.0 | 0.94 ± 0.03 | **1.02** ± 0.04 | 0.88 | 1.04 | 1.03 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_F_F_SAMECENTER | 3534.2 ± 36.6 | 3562.3 ± 84.5 | 3323.5 ± 97.3 | 0.99 ± 0.03 | **1.06** ± 0.03 | 0.97 | 1.04 | 1.05 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_G_D_SAMECENTER | 3386.5 ± 32.9 | 3525.5 ± 138.5 | 3257.2 ± 109.6 | 0.96 ± 0.04 | **1.04** ± 0.04 | 0.95 | 1.03 | 1.02 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_H_P_SAMECENTER | 3213.9 ± 24.3 | 3181.0 ± 138.0 | 2973.6 ± 45.1 | 1.01 ± 0.04 | **1.08** ± 0.02 | 0.92 | 1.14 | 1.05 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_P_H_SAMECENTER | 3208.3 ± 162.5 | 3160.3 ± 141.2 | 3010.0 ± 97.8 | 1.02 ± 0.07 | **1.07** ± 0.06 | 0.97 | 1.13 | 1.03 | 8.3e-08 / 3.0e-07 | 9.7e-08 / 3.0e-07 |
| HRR_D_H_SAMECENTER | 5603.1 ± 666.2 | 5731.8 ± 375.1 | 4829.0 ± 205.3 | 0.98 ± 0.13 | **1.16** ± 0.15 | 1.02 | 1.12 | 1.14 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_F_G_SAMECENTER | 5700.7 ± 663.3 | 6102.4 ± 160.1 | 5036.3 ± 176.3 | 0.93 ± 0.11 | **1.13** ± 0.14 | 0.97 | 1.15 | 1.10 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_G_F_SAMECENTER | 5511.5 ± 97.0 | 6166.5 ± 264.6 | 5100.6 ± 87.9 | 0.89 ± 0.04 | **1.08** ± 0.03 | 0.98 | 1.11 | 1.09 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_H_D_SAMECENTER | 5738.0 ± 684.9 | 5498.7 ± 205.7 | 4799.0 ± 153.9 | 1.04 ± 0.13 | **1.20** ± 0.15 | 1.00 | 1.19 | 1.20 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_I_P_SAMECENTER | 5128.6 ± 233.5 | 5268.7 ± 360.1 | 4419.8 ± 121.0 | 0.97 ± 0.08 | **1.16** ± 0.06 | 0.86 | 1.07 | 1.13 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_P_I_SAMECENTER | 5179.6 ± 166.2 | 5415.6 ± 334.5 | 4321.6 ± 48.7 | 0.96 ± 0.07 | **1.20** ± 0.04 | 0.90 | 1.04 | 1.14 | 9.2e-08 / 1.8e-07 | 9.2e-08 / 1.8e-07 |
| HRR_D_I_SAMECENTER | 9523.2 ± 229.4 | 10625.3 ± 304.6 | 7040.1 ± 318.9 | 0.90 ± 0.03 | **1.35** ± 0.07 | 1.18 | 1.27 | 1.38 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_F_H_SAMECENTER | 9988.2 ± 281.4 | 11197.8 ± 127.6 | 7276.1 ± 363.4 | 0.89 ± 0.03 | **1.37** ± 0.08 | 1.11 | 1.21 | 1.34 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_G_G_SAMECENTER | 9952.1 ± 350.8 | 11075.9 ± 267.3 | 7528.4 ± 425.2 | 0.90 ± 0.04 | **1.32** ± 0.09 | 1.01 | 1.22 | 1.36 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_H_F_SAMECENTER | 9784.1 ± 172.4 | 11375.8 ± 884.7 | 7013.6 ± 281.6 | 0.86 ± 0.07 | **1.40** ± 0.06 | 1.09 | 1.19 | 1.40 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_I_D_SAMECENTER | 9289.9 ± 232.1 | 10144.5 ± 161.7 | 6923.7 ± 234.2 | 0.92 ± 0.03 | **1.34** ± 0.06 | 1.11 | 1.27 | 1.28 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_J_P_SAMECENTER | 8956.9 ± 60.3 | 10412.3 ± 294.0 | 6570.1 ± 159.4 | 0.86 ± 0.02 | **1.36** ± 0.03 | 1.21 | 1.26 | 1.38 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |
| HRR_P_J_SAMECENTER | 9032.8 ± 382.1 | 9990.8 ± 358.2 | 6430.7 ± 206.2 | 0.90 ± 0.05 | **1.40** ± 0.07 | 1.20 | 1.26 | 1.37 | 1.3e-07 / 3.3e-07 | 2.6e-07 / 3.5e-07 |

### 7.2 clang 22.1.8

#### clang 22.1.8, double, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 9.2 ± 0.2 | 8.9 ± 0.7 | 8.6 ± 0.4 | 1.03 ± 0.09 | **1.06** ± 0.05 | 1.01 | 1.07 | 1.04 | 0.0e+00 / 0.0e+00 | 0.0e+00 / 0.0e+00 |
| VRR_P_S | 46.2 ± 1.3 | 46.9 ± 4.6 | 44.9 ± 1.2 | 0.98 ± 0.10 | **1.03** ± 0.04 | 0.87 | 0.98 | 1.00 | 1.2e-16 / 7.7e-17 | 1.2e-16 / 7.7e-17 |
| VRR_S_P | 52.3 ± 5.2 | 49.2 ± 3.7 | 48.7 ± 3.6 | 1.06 ± 0.13 | **1.07** ± 0.13 | 1.07 | 1.07 | 1.02 | 9.6e-17 / 1.4e-16 | 9.6e-17 / 1.4e-16 |
| VRR_D_S | 63.1 ± 6.5 | 65.7 ± 6.3 | 61.7 ± 6.2 | 0.96 ± 0.14 | **1.02** ± 0.15 | 0.97 | 0.97 | 0.94 | 9.6e-17 / 1.3e-16 | 9.6e-17 / 1.3e-16 |
| VRR_P_P | 92.9 ± 1.2 | 76.0 ± 7.8 | 72.8 ± 2.0 | 1.22 ± 0.13 | **1.28** ± 0.04 | 1.18 | 1.22 | 0.86 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_S_D | 62.7 ± 8.4 | 60.7 ± 8.6 | 60.7 ± 8.7 | 1.03 ± 0.20 | **1.03** ± 0.20 | 1.03 | 1.03 | 0.94 | 1.9e-16 / 2.4e-16 | 1.9e-16 / 2.4e-16 |
| VRR_D_P | 417.3 ± 128.6 | 184.1 ± 2.0 | 173.9 ± 1.0 | 2.27 ± 0.70 | **2.40** ± 0.74 | 2.39 | 2.39 | 2.10 | 1.1e-16 / 1.9e-16 | 1.1e-16 / 1.9e-16 |
| VRR_F_S | 147.1 ± 6.6 | 148.7 ± 7.8 | 125.1 ± 0.6 | 0.99 ± 0.07 | **1.18** ± 0.05 | 1.16 | 1.16 | 1.16 | 1.2e-16 / 1.8e-16 | 1.2e-16 / 1.8e-16 |
| VRR_P_D | 357.9 ± 8.7 | 191.1 ± 3.1 | 188.3 ± 2.3 | 1.87 ± 0.06 | **1.90** ± 0.05 | 1.90 | 1.87 | 1.84 | 1.4e-16 / 2.3e-16 | 1.4e-16 / 2.3e-16 |
| VRR_S_F | 156.2 ± 15.1 | 152.4 ± 6.6 | 131.7 ± 7.4 | 1.02 ± 0.11 | **1.19** ± 0.13 | 1.20 | 1.22 | 1.19 | 1.1e-16 / 3.1e-16 | 1.2e-16 / 2.9e-16 |
| VRR_D_D | 1444.8 ± 164.4 | 630.7 ± 34.9 | 443.7 ± 9.1 | 2.29 ± 0.29 | **3.26** ± 0.38 | 2.36 | 3.31 | 3.28 | 2.1e-16 / 3.3e-16 | 2.0e-16 / 2.9e-16 |
| VRR_F_P | 1271.2 ± 36.8 | 407.9 ± 3.7 | 342.2 ± 1.7 | 3.12 ± 0.09 | **3.71** ± 0.11 | 3.46 | 3.72 | 3.71 | 1.8e-16 / 2.2e-16 | 1.2e-16 / 2.2e-16 |
| VRR_G_S | 337.0 ± 6.3 | 304.5 ± 0.7 | 253.1 ± 0.5 | 1.11 ± 0.02 | **1.33** ± 0.02 | 1.33 | 1.33 | 1.34 | 1.0e-16 / 2.4e-16 | 1.4e-16 / 2.4e-16 |
| VRR_P_F | 994.5 ± 222.7 | 433.5 ± 27.8 | 453.3 ± 71.6 | 2.29 ± 0.53 | **2.19** ± 0.60 | 2.43 | 2.36 | 2.18 | 1.4e-16 / 5.1e-16 | 1.8e-16 / 3.8e-16 |
| VRR_S_G | 355.0 ± 20.3 | 320.7 ± 6.0 | 264.3 ± 17.1 | 1.11 ± 0.07 | **1.34** ± 0.12 | 1.34 | 1.34 | 1.36 | 1.4e-16 / 4.6e-16 | 1.4e-16 / 3.7e-16 |
| VRR_D_F | 3156.4 ± 185.2 | 2246.3 ± 83.2 | 1590.1 ± 22.5 | 1.41 ± 0.10 | **1.98** ± 0.12 | 1.70 | 2.04 | 1.98 | 2.8e-16 / 4.4e-16 | 5.1e-16 / 4.5e-16 |
| VRR_F_D | 3884.1 ± 38.1 | 1906.4 ± 60.1 | 1208.1 ± 90.3 | 2.04 ± 0.07 | **3.22** ± 0.24 | 2.36 | 3.28 | 3.19 | 1.7e-16 / 2.8e-16 | 3.8e-16 / 1.7e-16 |
| VRR_G_P | 2437.7 ± 169.5 | 1221.4 ± 35.5 | 642.3 ± 21.5 | 2.00 ± 0.15 | **3.80** ± 0.29 | 2.80 | 3.89 | 3.78 | 1.4e-16 / 2.0e-16 | 3.0e-16 / 1.7e-16 |
| VRR_H_S | 723.7 ± 80.6 | 605.8 ± 15.3 | 479.6 ± 4.1 | 1.19 ± 0.14 | **1.51** ± 0.17 | 1.52 | 1.51 | 1.52 | 1.0e-16 / 1.8e-16 | 1.8e-16 / 1.8e-16 |
| VRR_P_G | 2072.7 ± 67.5 | 1022.1 ± 33.8 | 996.0 ± 51.3 | 2.03 ± 0.09 | **2.08** ± 0.13 | 2.11 | 2.06 | 2.08 | 3.1e-16 / 4.8e-16 | 2.2e-16 / 4.4e-16 |
| VRR_S_H | 704.3 ± 33.2 | 598.0 ± 7.2 | 474.1 ± 1.3 | 1.18 ± 0.06 | **1.49** ± 0.07 | 1.48 | 1.48 | 1.48 | 2.9e-16 / 4.0e-16 | 1.7e-16 / 4.0e-16 |
| VRR_D_G | 5732.1 ± 366.4 | 4220.8 ± 217.7 | 3021.0 ± 193.2 | 1.36 ± 0.11 | **1.90** ± 0.17 | 1.40 | 1.82 | 1.88 | 1.9e-16 / 5.4e-16 | 1.4e-16 / 7.3e-16 |
| VRR_F_F | 7800.8 ± 128.9 | 5076.0 ± 111.0 | 2887.4 ± 76.7 | 1.54 ± 0.04 | **2.70** ± 0.08 | 1.76 | 2.90 | 2.72 | 1.2e-16 / 3.5e-16 | 1.9e-16 / 3.3e-16 |
| VRR_G_D | 7397.7 ± 446.2 | 3594.5 ± 15.9 | 2062.8 ± 119.5 | 2.06 ± 0.12 | **3.59** ± 0.30 | 1.95 | 3.60 | 3.63 | 1.4e-16 / 3.8e-16 | 1.6e-16 / 2.6e-16 |
| VRR_H_P | 4980.8 ± 47.4 | 2204.7 ± 41.5 | 1320.3 ± 20.9 | 2.26 ± 0.05 | **3.77** ± 0.07 | 2.74 | 3.92 | 3.78 | 1.6e-16 / 2.0e-16 | 2.2e-16 / 1.7e-16 |
| VRR_I_S | 1234.8 ± 68.9 | 1044.3 ± 10.3 | 738.9 ± 5.7 | 1.18 ± 0.07 | **1.67** ± 0.09 | 1.65 | 1.70 | 1.68 | 2.9e-16 / 1.7e-16 | 1.9e-16 / 3.1e-16 |
| VRR_P_H | 3332.9 ± 344.2 | 2269.0 ± 195.3 | 1592.6 ± 122.6 | 1.47 ± 0.20 | **2.09** ± 0.27 | 1.69 | 2.13 | 2.10 | 1.3e-16 / 4.7e-16 | 1.2e-16 / 4.7e-16 |
| VRR_S_I | 1319.0 ± 29.3 | 1076.5 ± 9.3 | 749.5 ± 7.7 | 1.23 ± 0.03 | **1.76** ± 0.04 | 1.70 | 1.76 | 1.77 | 1.2e-16 / 4.9e-16 | 1.4e-16 / 4.9e-16 |
| VRR_D_H | 11533.9 ± 105.3 | 7499.6 ± 453.1 | 5540.7 ± 247.0 | 1.54 ± 0.09 | **2.08** ± 0.09 | 1.65 | 2.15 | 2.08 | 2.7e-16 / 5.3e-16 | 2.6e-16 / 5.3e-16 |
| VRR_F_G | 15315.7 ± 307.8 | 12382.7 ± 264.2 | 5151.0 ± 323.7 | 1.24 ± 0.04 | **2.97** ± 0.20 | 1.73 | 3.20 | 2.97 | 2.4e-16 / 5.5e-16 | 4.9e-16 / 8.0e-16 |
| VRR_G_F | 17198.9 ± 85.9 | 9146.4 ± 668.6 | 3822.9 ± 185.9 | 1.88 ± 0.14 | **4.50** ± 0.22 | 2.18 | 4.28 | 4.52 | 3.1e-16 / 3.5e-16 | 3.5e-16 / 5.1e-16 |
| VRR_H_D | 16107.2 ± 52.6 | 6142.6 ± 235.5 | 2967.8 ± 42.0 | 2.62 ± 0.10 | **5.43** ± 0.08 | 2.79 | 5.13 | 5.40 | 2.0e-16 / 3.3e-16 | 2.8e-16 / 2.2e-16 |
| VRR_I_P | 9800.2 ± 133.8 | 3772.6 ± 301.5 | 1961.6 ± 15.0 | 2.60 ± 0.21 | **5.00** ± 0.08 | 2.77 | 4.81 | 5.02 | 2.3e-16 / 2.9e-16 | 2.3e-16 / 1.9e-16 |
| VRR_J_S | 2236.4 ± 188.6 | 1896.9 ± 80.3 | 1192.5 ± 21.7 | 1.18 ± 0.11 | **1.88** ± 0.16 | 1.68 | 1.88 | 1.88 | 1.5e-16 / 3.4e-16 | 1.4e-16 / 2.5e-16 |
| VRR_P_I | 5853.0 ± 306.6 | 3837.9 ± 53.1 | 2589.0 ± 73.7 | 1.53 ± 0.08 | **2.26** ± 0.13 | 1.63 | 2.30 | 2.26 | 2.9e-16 / 5.6e-16 | 1.7e-16 / 4.6e-16 |
| VRR_S_J | 2184.4 ± 37.3 | 1843.6 ± 10.9 | 1177.3 ± 14.1 | 1.18 ± 0.02 | **1.86** ± 0.04 | 1.67 | 1.89 | 1.88 | 1.6e-16 / 5.2e-16 | 1.5e-16 / 5.2e-16 |
| VRR_D_I | 18836.0 ± 500.9 | 10903.8 ± 140.7 | 6985.3 ± 229.3 | 1.73 ± 0.05 | **2.70** ± 0.11 | 1.71 | 2.48 | 2.69 | 3.0e-16 / 6.0e-16 | 1.3e-16 / 4.6e-16 |
| VRR_F_H | 31208.8 ± 7799.3 | 19119.4 ± 580.8 | 8332.7 ± 546.5 | 1.63 ± 0.41 | **3.75** ± 0.97 | 2.21 | 3.58 | 3.74 | 2.9e-16 / 5.4e-16 | 2.1e-16 / 1.5e-15 |
| VRR_G_G | 32204.4 ± 273.1 | 21139.3 ± 625.2 | 7036.9 ± 611.4 | 1.52 ± 0.05 | **4.58** ± 0.40 | 2.29 | 4.36 | 4.56 | 2.0e-16 / 4.4e-16 | 2.3e-16 / 9.4e-16 |
| VRR_H_F | 34274.7 ± 367.7 | 15344.5 ± 272.2 | 6339.9 ± 191.9 | 2.23 ± 0.05 | **5.41** ± 0.17 | 2.79 | 5.70 | 5.37 | 2.1e-16 / 3.3e-16 | 2.4e-16 / 3.7e-16 |
| VRR_I_D | 28568.6 ± 452.6 | 9523.7 ± 772.3 | 4468.2 ± 235.3 | 3.00 ± 0.25 | **6.39** ± 0.35 | 3.06 | 6.36 | 6.39 | 2.1e-16 / 4.3e-16 | 2.4e-16 / 2.3e-16 |
| VRR_J_P | 15619.7 ± 210.3 | 5585.4 ± 225.3 | 2860.8 ± 116.3 | 2.80 ± 0.12 | **5.46** ± 0.23 | 3.26 | 5.44 | 5.43 | 1.7e-16 / 3.3e-16 | 2.5e-16 / 2.8e-16 |
| VRR_K_S | 3582.0 ± 156.7 | 3208.9 ± 53.2 | 1694.7 ± 12.1 | 1.12 ± 0.05 | **2.11** ± 0.09 | 1.76 | 2.12 | 2.12 | 1.8e-16 / 2.4e-16 | 2.4e-16 / 2.4e-16 |
| VRR_P_J | 10399.0 ± 332.0 | 6252.8 ± 307.0 | 3884.1 ± 252.1 | 1.66 ± 0.10 | **2.68** ± 0.19 | 2.00 | 2.64 | 2.67 | 2.0e-16 / 6.5e-16 | 2.0e-16 / 4.2e-16 |
| VRR_S_K | 3588.5 ± 214.5 | 3109.3 ± 257.0 | 1698.5 ± 25.7 | 1.15 ± 0.12 | **2.11** ± 0.13 | 1.85 | 2.11 | 2.13 | 3.2e-16 / 5.7e-16 | 2.5e-16 / 5.4e-16 |
| VRR_S_S_SAMECENTER | 8.6 ± 0.9 | 8.4 ± 0.8 | 8.1 ± 0.3 | 1.02 ± 0.14 | **1.06** ± 0.12 | 1.01 | 1.07 | 1.06 | 0.0e+00 / 0.0e+00 | 0.0e+00 / 0.0e+00 |
| VRR_P_S_SAMECENTER | 45.0 ± 0.5 | 44.7 ± 0.1 | 45.3 ± 0.8 | 1.01 ± 0.01 | **0.99** ± 0.02 | 1.01 | 1.00 | 1.00 | 5.9e-17 / 6.4e-17 | 5.9e-17 / 6.4e-17 |
| VRR_S_P_SAMECENTER | 43.1 ± 4.6 | 42.0 ± 4.9 | 42.3 ± 5.0 | 1.03 ± 0.16 | **1.02** ± 0.16 | 1.02 | 1.01 | 0.93 | 5.9e-17 / 6.4e-17 | 5.9e-17 / 6.4e-17 |
| VRR_D_S_SAMECENTER | 63.9 ± 6.3 | 76.8 ± 12.8 | 64.6 ± 6.3 | 0.83 ± 0.16 | **0.99** ± 0.14 | 0.98 | 0.98 | 0.96 | 9.5e-17 / 2.0e-16 | 9.5e-17 / 2.0e-16 |
| VRR_P_P_SAMECENTER | 73.5 ± 3.5 | 73.5 ± 5.4 | 73.6 ± 3.6 | 1.00 ± 0.09 | **1.00** ± 0.07 | 1.00 | 1.00 | 0.80 | 9.5e-17 / 2.0e-16 | 9.5e-17 / 2.0e-16 |
| VRR_S_D_SAMECENTER | 61.5 ± 8.2 | 71.2 ± 7.0 | 60.4 ± 8.3 | 0.86 ± 0.14 | **1.02** ± 0.19 | 0.96 | 1.01 | 0.99 | 9.5e-17 / 2.0e-16 | 9.5e-17 / 2.0e-16 |
| VRR_D_P_SAMECENTER | 108.1 ± 15.4 | 108.0 ± 13.4 | 120.0 ± 31.3 | 1.00 ± 0.19 | **0.90** ± 0.27 | 1.05 | 1.05 | 0.65 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_F_S_SAMECENTER | 125.2 ± 9.5 | 122.2 ± 7.8 | 127.3 ± 13.9 | 1.03 ± 0.10 | **0.98** ± 0.13 | 1.07 | 1.08 | 1.02 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_P_D_SAMECENTER | 102.6 ± 18.4 | 98.6 ± 13.9 | 102.4 ± 15.1 | 1.04 ± 0.24 | **1.00** ± 0.23 | 0.98 | 0.98 | 0.66 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_S_F_SAMECENTER | 121.3 ± 6.6 | 128.9 ± 25.0 | 118.4 ± 8.7 | 0.94 ± 0.19 | **1.02** ± 0.09 | 1.03 | 1.06 | 1.03 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_D_D_SAMECENTER | 214.0 ± 4.1 | 239.4 ± 27.2 | 239.0 ± 18.2 | 0.89 ± 0.10 | **0.90** ± 0.07 | 0.87 | 0.88 | 0.72 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_F_P_SAMECENTER | 176.9 ± 1.3 | 161.8 ± 5.1 | 155.3 ± 3.8 | 1.09 ± 0.04 | **1.14** ± 0.03 | 1.07 | 1.07 | 0.87 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_G_S_SAMECENTER | 106.8 ± 16.5 | 104.1 ± 7.5 | 96.9 ± 5.8 | 1.03 ± 0.17 | **1.10** ± 0.18 | 1.07 | 1.07 | 0.62 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_P_F_SAMECENTER | 166.2 ± 1.5 | 160.6 ± 2.6 | 160.9 ± 4.1 | 1.03 ± 0.02 | **1.03** ± 0.03 | 1.00 | 1.02 | 0.80 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_S_G_SAMECENTER | 103.0 ± 9.9 | 104.9 ± 3.4 | 94.4 ± 0.5 | 0.98 ± 0.10 | **1.09** ± 0.10 | 1.02 | 1.05 | 0.60 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| VRR_D_F_SAMECENTER | 984.4 ± 7.3 | 989.1 ± 13.8 | 962.1 ± 17.5 | 1.00 ± 0.02 | **1.02** ± 0.02 | 0.99 | 1.02 | 1.04 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_F_D_SAMECENTER | 979.9 ± 5.5 | 978.8 ± 14.4 | 963.4 ± 18.4 | 1.00 ± 0.02 | **1.02** ± 0.02 | 1.00 | 1.02 | 1.02 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_G_P_SAMECENTER | 398.5 ± 16.1 | 378.8 ± 7.4 | 371.0 ± 21.9 | 1.05 ± 0.05 | **1.07** ± 0.08 | 1.08 | 1.04 | 1.05 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_H_S_SAMECENTER | 205.4 ± 37.6 | 183.2 ± 19.1 | 201.4 ± 39.1 | 1.12 ± 0.24 | **1.02** ± 0.27 | 1.02 | 1.02 | 0.80 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_P_G_SAMECENTER | 405.4 ± 21.8 | 379.3 ± 2.0 | 374.8 ± 36.7 | 1.07 ± 0.06 | **1.08** ± 0.12 | 1.05 | 1.05 | 1.06 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_S_H_SAMECENTER | 203.0 ± 5.2 | 183.4 ± 14.9 | 185.3 ± 6.6 | 1.11 ± 0.09 | **1.10** ± 0.05 | 1.00 | 1.02 | 0.86 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| VRR_D_G_SAMECENTER | 2407.1 ± 147.8 | 2190.9 ± 95.7 | 2269.4 ± 8.6 | 1.10 ± 0.08 | **1.06** ± 0.07 | 1.05 | 1.08 | 1.06 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_F_F_SAMECENTER | 2642.4 ± 112.4 | 2673.1 ± 54.1 | 2781.8 ± 11.9 | 0.99 ± 0.05 | **0.95** ± 0.04 | 0.97 | 0.95 | 0.95 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_G_D_SAMECENTER | 2363.4 ± 241.2 | 2264.0 ± 201.3 | 2301.0 ± 4.7 | 1.04 ± 0.14 | **1.03** ± 0.10 | 1.01 | 1.03 | 1.02 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_H_P_SAMECENTER | 1242.8 ± 86.2 | 1191.4 ± 51.9 | 1134.0 ± 18.2 | 1.04 ± 0.09 | **1.10** ± 0.08 | 1.01 | 1.08 | 1.08 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_I_S_SAMECENTER | 380.5 ± 61.3 | 357.7 ± 87.8 | 367.3 ± 45.0 | 1.06 ± 0.31 | **1.04** ± 0.21 | 1.14 | 1.04 | 1.04 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_P_H_SAMECENTER | 1212.4 ± 68.8 | 1314.6 ± 147.8 | 1154.1 ± 12.3 | 0.92 ± 0.12 | **1.05** ± 0.06 | 0.95 | 1.06 | 1.05 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_S_I_SAMECENTER | 393.8 ± 15.8 | 354.2 ± 82.2 | 385.7 ± 45.4 | 1.11 ± 0.26 | **1.02** ± 0.13 | 1.24 | 1.04 | 1.02 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| VRR_D_H_SAMECENTER | 4380.6 ± 127.6 | 4503.1 ± 146.7 | 3991.2 ± 15.3 | 0.97 ± 0.04 | **1.10** ± 0.03 | 1.01 | 1.07 | 1.10 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_F_G_SAMECENTER | 5567.0 ± 75.8 | 5237.4 ± 63.0 | 5027.5 ± 93.5 | 1.06 ± 0.02 | **1.11** ± 0.03 | 1.07 | 1.11 | 1.10 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_G_F_SAMECENTER | 5495.4 ± 92.8 | 5493.3 ± 546.5 | 4893.0 ± 248.3 | 1.00 ± 0.10 | **1.12** ± 0.06 | 1.04 | 1.11 | 1.12 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_H_D_SAMECENTER | 4345.5 ± 42.8 | 4360.6 ± 142.1 | 3807.9 ± 268.5 | 1.00 ± 0.03 | **1.14** ± 0.08 | 1.03 | 1.16 | 1.14 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_I_P_SAMECENTER | 2410.8 ± 30.4 | 2542.1 ± 220.2 | 1823.6 ± 299.4 | 0.95 ± 0.08 | **1.32** ± 0.22 | 0.96 | 1.38 | 1.33 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_J_S_SAMECENTER | 958.5 ± 29.2 | 895.0 ± 22.4 | 824.3 ± 50.6 | 1.07 ± 0.04 | **1.16** ± 0.08 | 1.01 | 1.19 | 1.14 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| VRR_P_I_SAMECENTER | 2502.1 ± 128.0 | 2556.1 ± 234.0 | 1928.9 ± 90.6 | 0.98 ± 0.10 | **1.30** ± 0.09 | 0.99 | 1.25 | 1.29 | 1.8e-16 / 2.8e-16 | 2.2e-16 / 2.8e-16 |
| VRR_S_J_SAMECENTER | 864.0 ± 96.7 | 763.1 ± 90.4 | 634.3 ± 96.9 | 1.13 ± 0.18 | **1.36** ± 0.26 | 0.94 | 1.22 | 1.33 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| VRR_D_I_SAMECENTER | 7221.2 ± 71.3 | 6647.3 ± 488.0 | 6473.6 ± 283.2 | 1.09 ± 0.08 | **1.12** ± 0.05 | 1.06 | 1.16 | 1.12 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_F_H_SAMECENTER | 8429.8 ± 182.4 | 8684.0 ± 964.1 | 9487.8 ± 133.8 | 0.97 ± 0.11 | **0.89** ± 0.02 | 1.02 | 0.90 | 0.89 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_G_G_SAMECENTER | 9067.7 ± 285.6 | 9163.0 ± 82.6 | 9028.3 ± 131.9 | 0.99 ± 0.03 | **1.00** ± 0.03 | 1.01 | 1.01 | 1.00 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_H_F_SAMECENTER | 8490.4 ± 191.3 | 8589.7 ± 329.4 | 8398.7 ± 101.9 | 0.99 ± 0.04 | **1.01** ± 0.03 | 0.99 | 1.05 | 1.01 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_I_D_SAMECENTER | 6728.8 ± 263.4 | 6548.6 ± 38.8 | 5935.9 ± 340.0 | 1.03 ± 0.04 | **1.13** ± 0.08 | 1.00 | 1.18 | 1.13 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_J_P_SAMECENTER | 4216.4 ± 165.6 | 4510.2 ± 408.4 | 3358.5 ± 79.1 | 0.93 ± 0.09 | **1.26** ± 0.06 | 1.00 | 1.25 | 1.25 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_K_S_SAMECENTER | 1814.7 ± 203.2 | 1936.4 ± 147.5 | 858.0 ± 120.6 | 0.94 ± 0.13 | **2.11** ± 0.38 | 1.43 | 2.11 | 2.12 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| VRR_P_J_SAMECENTER | 4642.7 ± 377.8 | 3998.6 ± 194.7 | 3289.7 ± 32.3 | 1.16 ± 0.11 | **1.41** ± 0.12 | 1.11 | 1.41 | 1.41 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 3.7e-16 |
| VRR_S_K_SAMECENTER | 1754.1 ± 211.3 | 1959.4 ± 47.2 | 821.9 ± 74.5 | 0.90 ± 0.11 | **2.13** ± 0.32 | 1.36 | 2.08 | 2.14 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_P_P | 184.5 ± 2.6 | 165.0 ± 2.5 | 123.7 ± 1.4 | 1.12 ± 0.02 | **1.49** ± 0.03 | 1.18 | 1.20 | 1.50 | 1.1e-16 / 9.3e-17 | 1.1e-16 / 9.3e-17 |
| HRR_D_P | 336.5 ± 3.7 | 334.7 ± 4.9 | 240.4 ± 1.2 | 1.01 ± 0.02 | **1.40** ± 0.02 | 1.07 | 1.08 | 1.39 | 1.4e-16 / 1.9e-16 | 1.1e-16 / 1.9e-16 |
| HRR_P_D | 321.2 ± 7.5 | 304.8 ± 9.4 | 244.7 ± 4.2 | 1.05 ± 0.04 | **1.31** ± 0.04 | 1.16 | 1.15 | 1.30 | 1.4e-16 / 5.6e-16 | 1.8e-16 / 4.8e-16 |
| HRR_D_D | 1271.1 ± 92.8 | 831.2 ± 8.7 | 598.5 ± 4.3 | 1.53 ± 0.11 | **2.12** ± 0.16 | 1.66 | 1.50 | 2.16 | 2.2e-16 / 2.9e-16 | 2.0e-16 / 2.0e-16 |
| HRR_F_P | 1055.3 ± 170.6 | 693.4 ± 4.3 | 523.0 ± 56.9 | 1.52 ± 0.25 | **2.02** ± 0.39 | 1.63 | 1.65 | 2.08 | 1.4e-16 / 2.7e-16 | 2.0e-16 / 1.8e-16 |
| HRR_P_F | 1085.2 ± 81.0 | 662.2 ± 11.5 | 471.3 ± 5.4 | 1.64 ± 0.13 | **2.30** ± 0.17 | 1.76 | 1.76 | 2.31 | 2.2e-16 / 6.9e-16 | 2.1e-16 / 5.0e-16 |
| HRR_D_F | 2798.4 ± 405.3 | 2308.7 ± 96.9 | 1583.9 ± 13.3 | 1.21 ± 0.18 | **1.77** ± 0.26 | 1.36 | 1.25 | 1.75 | 2.8e-16 / 2.6e-15 | 2.9e-16 / 4.1e-15 |
| HRR_F_D | 2806.9 ± 169.5 | 2137.0 ± 100.0 | 1528.0 ± 83.9 | 1.31 ± 0.10 | **1.84** ± 0.15 | 1.43 | 1.34 | 1.82 | 1.7e-16 / 4.3e-16 | 3.8e-16 / 1.7e-16 |
| HRR_G_P | 1963.4 ± 99.8 | 1362.8 ± 31.4 | 978.5 ± 40.7 | 1.44 ± 0.08 | **2.01** ± 0.13 | 1.63 | 1.40 | 2.02 | 1.4e-16 / 1.7e-16 | 3.0e-16 / 1.7e-16 |
| HRR_P_G | 1840.9 ± 75.0 | 1401.3 ± 11.8 | 969.1 ± 18.0 | 1.31 ± 0.05 | **1.90** ± 0.09 | 1.49 | 1.37 | 1.90 | 3.1e-16 / 6.7e-16 | 2.2e-16 / 7.3e-16 |
| HRR_D_G | 5004.6 ± 619.2 | 4482.8 ± 63.6 | 2980.8 ± 147.6 | 1.12 ± 0.14 | **1.68** ± 0.22 | 1.20 | 1.27 | 1.70 | 1.4e-16 / 2.6e-15 | 1.6e-16 / 2.5e-15 |
| HRR_F_F | 6370.5 ± 121.4 | 5629.7 ± 198.1 | 4179.0 ± 59.5 | 1.13 ± 0.05 | **1.52** ± 0.04 | 1.04 | 1.14 | 1.55 | 1.9e-16 / 7.1e-16 | 1.9e-16 / 3.3e-16 |
| HRR_G_D | 5460.1 ± 5.3 | 4813.5 ± 1.5 | 2726.2 ± 104.7 | 1.13 ± 0.00 | **2.00** ± 0.08 | 1.27 | 1.37 | 1.98 | 1.9e-16 / 3.3e-16 | 1.4e-16 / 2.6e-16 |
| HRR_H_P | 3336.6 ± 178.4 | 2819.8 ± 80.9 | 1871.5 ± 7.3 | 1.18 ± 0.07 | **1.78** ± 0.10 | 1.43 | 1.46 | 1.78 | 2.3e-16 / 2.5e-16 | 2.2e-16 / 1.7e-16 |
| HRR_P_H | 3717.3 ± 5.2 | 2957.4 ± 188.1 | 1853.7 ± 109.4 | 1.26 ± 0.08 | **2.01** ± 0.12 | 1.55 | 1.57 | 2.02 | 1.8e-16 / 8.7e-16 | 1.7e-16 / 4.8e-16 |
| HRR_D_H | 8219.4 ± 1080.7 | 7986.1 ± 11.9 | 4717.7 ± 54.8 | 1.03 ± 0.14 | **1.74** ± 0.23 | 1.22 | 1.39 | 1.74 | 2.5e-16 / 2.7e-15 | 2.6e-16 / 1.6e-15 |
| HRR_F_G | 10580.8 ± 202.7 | 9233.8 ± 256.7 | 5822.0 ± 45.3 | 1.15 ± 0.04 | **1.82** ± 0.04 | 1.21 | 1.39 | 1.79 | 2.5e-16 / 1.1e-14 | 3.3e-16 / 8.7e-15 |
| HRR_G_F | 10404.3 ± 580.5 | 9738.3 ± 138.4 | 7274.4 ± 0.6 | 1.07 ± 0.06 | **1.43** ± 0.08 | 1.00 | 1.10 | 1.44 | 3.3e-16 / 5.4e-16 | 3.7e-16 / 4.6e-16 |
| HRR_H_D | 9313.3 ± 108.8 | 8224.1 ± 352.4 | 5093.7 ± 172.3 | 1.13 ± 0.05 | **1.83** ± 0.07 | 1.28 | 1.44 | 1.83 | 2.5e-16 / 3.6e-16 | 2.9e-16 / 2.6e-16 |
| HRR_I_P | 5349.3 ± 102.5 | 4838.2 ± 158.7 | 3151.4 ± 182.0 | 1.11 ± 0.04 | **1.70** ± 0.10 | 1.34 | 1.49 | 1.73 | 2.2e-16 / 2.8e-16 | 1.9e-16 / 1.9e-16 |
| HRR_P_I | 5960.7 ± 278.5 | 5527.8 ± 108.9 | 2992.6 ± 109.7 | 1.08 ± 0.05 | **1.99** ± 0.12 | 1.38 | 1.48 | 1.97 | 2.0e-16 / 8.2e-16 | 2.0e-16 / 4.6e-16 |
| HRR_D_I | 13000.7 ± 337.5 | 11969.1 ± 533.4 | 6958.4 ± 53.0 | 1.09 ± 0.06 | **1.87** ± 0.05 | 1.21 | 1.35 | 1.85 | 3.0e-16 / 4.6e-15 | 2.0e-16 / 1.7e-15 |
| HRR_F_H | 15690.2 ± 970.7 | 14439.9 ± 722.9 | 10283.7 ± 146.2 | 1.09 ± 0.09 | **1.53** ± 0.10 | 0.95 | 1.19 | 1.51 | 2.9e-16 / 1.5e-14 | 2.4e-16 / 5.4e-15 |
| HRR_G_G | 16349.2 ± 911.9 | 14446.6 ± 268.0 | 11962.1 ± 12.3 | 1.13 ± 0.07 | **1.37** ± 0.08 | 0.93 | 1.09 | 1.39 | 2.0e-16 / 9.4e-16 | 1.9e-16 / 7.7e-16 |
| HRR_H_F | 17460.3 ± 1285.6 | 15808.9 ± 630.1 | 10995.6 ± 546.9 | 1.10 ± 0.09 | **1.59** ± 0.14 | 1.06 | 1.18 | 1.59 | 2.3e-16 / 4.7e-16 | 2.4e-16 / 3.7e-16 |
| HRR_I_D | 13285.6 ± 475.6 | 12689.1 ± 419.5 | 7214.9 ± 126.6 | 1.05 ± 0.05 | **1.84** ± 0.07 | 1.19 | 1.35 | 1.78 | 2.4e-16 / 3.1e-16 | 2.4e-16 / 2.3e-16 |
| HRR_J_P | 8598.3 ± 564.7 | 7950.5 ± 861.1 | 4727.0 ± 80.0 | 1.08 ± 0.14 | **1.82** ± 0.12 | 1.42 | 1.58 | 1.81 | 2.8e-16 / 2.8e-16 | 2.8e-16 / 2.8e-16 |
| HRR_P_J | 9365.8 ± 233.4 | 8442.0 ± 137.9 | 4627.2 ± 120.7 | 1.11 ± 0.03 | **2.02** ± 0.07 | 1.38 | 1.46 | 2.07 | 4.0e-16 / 7.6e-16 | 2.3e-16 / 4.8e-16 |
| HRR_P_P_SAMECENTER | 106.5 ± 4.6 | 106.8 ± 2.0 | 107.9 ± 1.3 | 1.00 ± 0.05 | **0.99** ± 0.04 | 1.00 | 1.01 | 0.99 | 9.5e-17 / 2.0e-16 | 9.5e-17 / 2.0e-16 |
| HRR_D_P_SAMECENTER | 279.4 ± 18.5 | 255.9 ± 11.1 | 175.0 ± 11.1 | 1.09 ± 0.09 | **1.60** ± 0.15 | 1.17 | 1.14 | 1.62 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| HRR_P_D_SAMECENTER | 279.5 ± 24.9 | 272.5 ± 29.8 | 171.7 ± 3.8 | 1.03 ± 0.14 | **1.63** ± 0.15 | 1.11 | 1.12 | 1.66 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| HRR_D_D_SAMECENTER | 485.9 ± 52.6 | 488.4 ± 36.4 | 364.6 ± 29.1 | 1.00 ± 0.13 | **1.33** ± 0.18 | 1.11 | 1.14 | 1.36 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| HRR_F_P_SAMECENTER | 408.2 ± 16.9 | 410.9 ± 17.1 | 280.7 ± 7.1 | 0.99 ± 0.06 | **1.45** ± 0.07 | 1.01 | 1.01 | 1.44 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| HRR_P_F_SAMECENTER | 414.4 ± 46.8 | 400.2 ± 18.9 | 288.9 ± 18.9 | 1.04 ± 0.13 | **1.43** ± 0.19 | 1.05 | 1.05 | 1.40 | 2.1e-16 / 3.1e-16 | 2.1e-16 / 3.1e-16 |
| HRR_D_F_SAMECENTER | 1181.7 ± 29.0 | 1165.5 ± 1.3 | 1102.8 ± 8.2 | 1.01 ± 0.02 | **1.07** ± 0.03 | 1.04 | 1.03 | 1.06 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| HRR_F_D_SAMECENTER | 1191.5 ± 36.3 | 1142.8 ± 16.0 | 1096.8 ± 6.8 | 1.04 ± 0.03 | **1.09** ± 0.03 | 1.05 | 1.05 | 1.08 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| HRR_G_P_SAMECENTER | 725.1 ± 50.7 | 689.7 ± 15.6 | 620.7 ± 65.9 | 1.05 ± 0.08 | **1.17** ± 0.15 | 1.04 | 1.04 | 1.17 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| HRR_P_G_SAMECENTER | 707.7 ± 22.5 | 685.4 ± 4.0 | 673.3 ± 88.0 | 1.03 ± 0.03 | **1.05** ± 0.14 | 1.04 | 1.04 | 1.06 | 3.1e-16 / 2.1e-16 | 3.1e-16 / 2.1e-16 |
| HRR_D_G_SAMECENTER | 2514.2 ± 41.5 | 2446.1 ± 20.5 | 2425.9 ± 162.5 | 1.03 ± 0.02 | **1.04** ± 0.07 | 1.00 | 0.99 | 1.04 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_F_F_SAMECENTER | 2870.7 ± 35.6 | 2891.4 ± 62.9 | 2710.5 ± 108.9 | 0.99 ± 0.02 | **1.06** ± 0.04 | 1.00 | 0.99 | 1.06 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_G_D_SAMECENTER | 2465.5 ± 61.2 | 2485.5 ± 54.1 | 2314.1 ± 92.2 | 0.99 ± 0.03 | **1.07** ± 0.05 | 1.00 | 0.98 | 1.05 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_H_P_SAMECENTER | 1556.4 ± 28.9 | 1499.6 ± 27.6 | 1374.2 ± 10.9 | 1.04 ± 0.03 | **1.13** ± 0.02 | 1.06 | 0.97 | 1.13 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_P_H_SAMECENTER | 1587.1 ± 56.0 | 1535.4 ± 68.8 | 1453.2 ± 103.5 | 1.03 ± 0.06 | **1.09** ± 0.09 | 1.03 | 0.97 | 1.09 | 2.6e-16 / 6.2e-16 | 2.6e-16 / 4.7e-16 |
| HRR_D_H_SAMECENTER | 4600.0 ± 107.4 | 4640.7 ± 30.1 | 4015.0 ± 187.5 | 0.99 ± 0.02 | **1.15** ± 0.06 | 1.00 | 1.07 | 1.15 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_F_G_SAMECENTER | 5624.9 ± 240.5 | 5643.5 ± 96.2 | 5011.7 ± 50.6 | 1.00 ± 0.05 | **1.12** ± 0.05 | 1.02 | 1.05 | 1.13 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_G_F_SAMECENTER | 5577.3 ± 147.6 | 5454.6 ± 165.5 | 5047.9 ± 206.5 | 1.02 ± 0.04 | **1.10** ± 0.05 | 1.03 | 1.06 | 1.10 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_H_D_SAMECENTER | 4613.7 ± 77.4 | 4578.1 ± 46.7 | 4048.0 ± 164.9 | 1.01 ± 0.02 | **1.14** ± 0.05 | 1.02 | 1.06 | 1.13 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_I_P_SAMECENTER | 2793.9 ± 40.5 | 2837.0 ± 35.5 | 2394.4 ± 139.7 | 0.98 ± 0.02 | **1.17** ± 0.07 | 1.05 | 1.07 | 1.16 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_P_I_SAMECENTER | 2851.7 ± 76.5 | 2906.7 ± 85.6 | 2338.3 ± 62.5 | 0.98 ± 0.04 | **1.22** ± 0.05 | 1.07 | 1.14 | 1.22 | 1.9e-16 / 2.8e-16 | 1.9e-16 / 2.8e-16 |
| HRR_D_I_SAMECENTER | 7183.9 ± 310.3 | 7488.6 ± 235.0 | 5879.6 ± 51.8 | 0.96 ± 0.05 | **1.22** ± 0.05 | 1.08 | 1.16 | 1.23 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_F_H_SAMECENTER | 9140.1 ± 347.5 | 9245.5 ± 214.8 | 8050.3 ± 337.4 | 0.99 ± 0.04 | **1.14** ± 0.06 | 1.09 | 1.14 | 1.13 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_G_G_SAMECENTER | 9870.8 ± 300.8 | 9956.1 ± 99.0 | 8549.5 ± 228.2 | 0.99 ± 0.03 | **1.15** ± 0.05 | 1.08 | 1.14 | 1.15 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_H_F_SAMECENTER | 9094.3 ± 259.6 | 9332.4 ± 68.2 | 7839.3 ± 253.8 | 0.97 ± 0.03 | **1.16** ± 0.05 | 1.07 | 1.14 | 1.16 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_I_D_SAMECENTER | 7475.5 ± 48.8 | 7344.9 ± 92.7 | 6052.8 ± 219.5 | 1.02 ± 0.01 | **1.24** ± 0.05 | 1.12 | 1.22 | 1.23 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_J_P_SAMECENTER | 4577.3 ± 28.3 | 4950.6 ± 21.5 | 3531.7 ± 214.7 | 0.92 ± 0.01 | **1.30** ± 0.08 | 1.08 | 1.26 | 1.29 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |
| HRR_P_J_SAMECENTER | 4863.8 ± 172.8 | 5100.3 ± 143.1 | 3502.1 ± 148.9 | 0.95 ± 0.04 | **1.39** ± 0.08 | 1.21 | 1.33 | 1.40 | 2.0e-16 / 3.7e-16 | 1.6e-16 / 5.3e-16 |

#### clang 22.1.8, double, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 20.5 ± 0.1 | 20.0 ± 0.2 | 19.7 ± 0.4 | 1.02 ± 0.01 | **1.04** ± 0.02 | 0.94 | 1.03 | 1.02 | 6.1e-17 / 7.7e-17 | 6.1e-17 / 7.7e-17 |
| VRR_P_S | 101.4 ± 8.6 | 95.5 ± 6.0 | 94.0 ± 6.2 | 1.06 ± 0.11 | **1.08** ± 0.12 | 1.06 | 1.08 | 1.03 | 1.3e-16 / 1.0e-16 | 1.2e-16 / 1.1e-16 |
| VRR_S_P | 107.9 ± 7.8 | 99.8 ± 3.5 | 98.4 ± 6.3 | 1.08 ± 0.09 | **1.10** ± 0.11 | 1.08 | 1.10 | 1.03 | 1.3e-16 / 1.7e-16 | 1.3e-16 / 1.9e-16 |
| VRR_D_S | 131.4 ± 13.6 | 136.0 ± 12.8 | 127.9 ± 13.4 | 0.97 ± 0.14 | **1.03** ± 0.15 | 0.96 | 0.96 | 0.90 | 1.5e-16 / 1.4e-16 | 1.6e-16 / 1.4e-16 |
| VRR_P_P | 185.7 ± 0.8 | 157.8 ± 16.0 | 149.5 ± 1.0 | 1.18 ± 0.12 | **1.24** ± 0.01 | 1.22 | 1.27 | 0.92 | 1.2e-16 / 2.5e-16 | 1.7e-16 / 1.8e-16 |
| VRR_S_D | 128.3 ± 15.7 | 126.7 ± 16.6 | 127.0 ± 16.5 | 1.01 ± 0.18 | **1.01** ± 0.18 | 1.02 | 1.02 | 0.91 | 1.5e-16 / 2.3e-16 | 1.5e-16 / 2.3e-16 |
| VRR_D_P | 795.5 ± 248.1 | 399.5 ± 25.8 | 389.3 ± 28.5 | 1.99 ± 0.63 | **2.04** ± 0.65 | 2.07 | 2.09 | 1.83 | 1.2e-16 / 2.4e-16 | 1.4e-16 / 2.8e-16 |
| VRR_F_S | 305.2 ± 13.7 | 308.3 ± 13.6 | 268.2 ± 12.5 | 0.99 ± 0.06 | **1.14** ± 0.07 | 1.13 | 1.14 | 1.11 | 1.9e-16 / 1.5e-16 | 2.0e-16 / 2.8e-16 |
| VRR_P_D | 723.1 ± 34.3 | 406.6 ± 5.0 | 413.4 ± 29.6 | 1.78 ± 0.09 | **1.75** ± 0.15 | 1.76 | 1.77 | 1.65 | 1.6e-16 / 2.7e-16 | 1.7e-16 / 2.4e-16 |
| VRR_S_F | 303.9 ± 15.4 | 306.4 ± 15.5 | 264.9 ± 16.4 | 0.99 ± 0.07 | **1.15** ± 0.09 | 1.14 | 1.15 | 1.12 | 1.5e-16 / 2.3e-16 | 2.6e-16 / 2.3e-16 |
| VRR_D_D | 2941.6 ± 364.6 | 1714.0 ± 131.5 | 1122.3 ± 40.2 | 1.72 ± 0.25 | **2.62** ± 0.34 | 2.04 | 2.60 | 2.66 | 1.3e-16 / 2.7e-16 | 1.6e-16 / 4.0e-16 |
| VRR_F_P | 2641.6 ± 104.1 | 953.3 ± 34.6 | 782.8 ± 8.5 | 2.77 ± 0.15 | **3.37** ± 0.14 | 2.74 | 3.35 | 3.41 | 1.3e-16 / 2.9e-16 | 1.2e-16 / 2.6e-16 |
| VRR_G_S | 745.1 ± 16.0 | 672.1 ± 1.0 | 510.1 ± 4.5 | 1.11 ± 0.02 | **1.46** ± 0.03 | 1.46 | 1.43 | 1.44 | 1.8e-16 / 2.8e-16 | 1.4e-16 / 2.8e-16 |
| VRR_P_F | 2134.6 ± 528.7 | 1070.7 ± 70.5 | 1015.9 ± 133.2 | 1.99 ± 0.51 | **2.10** ± 0.59 | 2.23 | 2.15 | 2.12 | 1.8e-16 / 2.8e-16 | 1.7e-16 / 2.8e-16 |
| VRR_S_G | 774.1 ± 32.2 | 669.2 ± 26.1 | 521.1 ± 6.9 | 1.16 ± 0.07 | **1.49** ± 0.06 | 1.43 | 1.43 | 1.45 | 2.2e-16 / 2.1e-16 | 1.8e-16 / 2.7e-16 |
| VRR_D_F | 6538.3 ± 369.4 | 4747.6 ± 272.0 | 3726.9 ± 37.9 | 1.38 ± 0.11 | **1.75** ± 0.10 | 1.61 | 1.82 | 1.76 | 1.9e-16 / 4.4e-16 | 1.5e-16 / 7.6e-16 |
| VRR_F_D | 7868.8 ± 123.1 | 4283.8 ± 122.7 | 2802.6 ± 211.3 | 1.84 ± 0.06 | **2.81** ± 0.22 | 2.32 | 2.91 | 2.78 | 1.6e-16 / 3.2e-16 | 1.6e-16 / 5.4e-16 |
| VRR_G_P | 5279.7 ± 359.6 | 2505.1 ± 99.0 | 1484.2 ± 8.4 | 2.11 ± 0.17 | **3.56** ± 0.24 | 2.51 | 3.62 | 3.54 | 2.6e-16 / 3.2e-16 | 2.3e-16 / 3.9e-16 |
| VRR_H_S | 1600.8 ± 152.0 | 1327.1 ± 15.3 | 947.8 ± 5.5 | 1.21 ± 0.12 | **1.69** ± 0.16 | 1.69 | 1.71 | 1.66 | 2.8e-16 / 2.0e-16 | 1.9e-16 / 2.1e-16 |
| VRR_P_G | 4365.9 ± 63.7 | 2531.7 ± 55.2 | 2163.3 ± 124.6 | 1.72 ± 0.05 | **2.02** ± 0.12 | 1.95 | 2.10 | 2.03 | 1.1e-16 / 2.3e-16 | 1.3e-16 / 2.6e-16 |
| VRR_S_H | 1589.7 ± 107.0 | 1386.3 ± 79.9 | 960.9 ± 16.7 | 1.15 ± 0.10 | **1.65** ± 0.11 | 1.66 | 1.69 | 1.63 | 1.0e-16 / 2.6e-16 | 1.2e-16 / 2.6e-16 |
| VRR_D_G | 11765.8 ± 1089.0 | 8521.1 ± 364.2 | 7376.0 ± 459.3 | 1.38 ± 0.14 | **1.60** ± 0.18 | 1.47 | 1.57 | 1.59 | 2.0e-16 / 5.0e-16 | 1.6e-16 / 8.1e-16 |
| VRR_F_F | 15947.8 ± 231.7 | 10979.8 ± 708.4 | 6584.1 ± 63.5 | 1.45 ± 0.10 | **2.42** ± 0.04 | 1.92 | 2.51 | 2.43 | 1.8e-16 / 4.8e-16 | 1.6e-16 / 8.8e-16 |
| VRR_G_D | 16632.8 ± 2068.7 | 8083.6 ± 112.1 | 4947.8 ± 317.0 | 2.06 ± 0.26 | **3.36** ± 0.47 | 2.54 | 3.38 | 3.37 | 1.3e-16 / 4.2e-16 | 2.1e-16 / 6.3e-16 |
| VRR_H_P | 9903.7 ± 440.0 | 4707.7 ± 48.4 | 3052.7 ± 128.6 | 2.10 ± 0.10 | **3.24** ± 0.20 | 2.39 | 3.39 | 3.24 | 2.6e-16 / 3.8e-16 | 2.0e-16 / 4.7e-16 |
| VRR_I_S | 2645.1 ± 119.1 | 2310.4 ± 73.9 | 1515.6 ± 4.8 | 1.14 ± 0.06 | **1.75** ± 0.08 | 1.76 | 1.76 | 1.76 | 2.3e-16 / 3.1e-16 | 1.7e-16 / 2.3e-16 |
| VRR_P_H | 6917.4 ± 1038.8 | 4667.1 ± 285.2 | 3472.3 ± 300.1 | 1.48 ± 0.24 | **1.99** ± 0.35 | 1.67 | 2.04 | 1.99 | 2.0e-16 / 3.4e-16 | 1.5e-16 / 2.8e-16 |
| VRR_S_I | 2784.4 ± 45.9 | 2417.0 ± 24.5 | 1526.0 ± 3.3 | 1.15 ± 0.02 | **1.82** ± 0.03 | 1.84 | 1.83 | 1.83 | 1.7e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_D_H | 23405.0 ± 149.4 | 15564.0 ± 380.9 | 11833.6 ± 130.3 | 1.50 ± 0.04 | **1.98** ± 0.03 | 1.60 | 2.15 | 1.98 | 1.6e-16 / 3.7e-16 | 1.8e-16 / 4.3e-16 |
| VRR_F_G | 30961.8 ± 10.6 | 25064.0 ± 780.8 | 11556.9 ± 656.2 | 1.24 ± 0.04 | **2.68** ± 0.15 | 1.91 | 2.89 | 2.67 | 2.1e-16 / 5.0e-16 | 2.4e-16 / 1.2e-15 |
| VRR_G_F | 35016.6 ± 218.5 | 19939.3 ± 994.5 | 9498.8 ± 931.1 | 1.76 ± 0.09 | **3.69** ± 0.36 | 2.42 | 3.52 | 3.65 | 2.2e-16 / 8.3e-16 | 2.1e-16 / 1.5e-15 |
| VRR_H_D | 32797.4 ± 178.7 | 12837.3 ± 108.0 | 7196.5 ± 131.9 | 2.55 ± 0.03 | **4.56** ± 0.09 | 3.26 | 4.47 | 4.57 | 1.5e-16 / 5.9e-16 | 1.7e-16 / 9.6e-16 |
| VRR_I_P | 20017.3 ± 100.6 | 7375.7 ± 239.9 | 4576.7 ± 391.0 | 2.71 ± 0.09 | **4.37** ± 0.37 | 2.77 | 4.55 | 4.57 | 1.3e-16 / 5.4e-16 | 1.3e-16 / 5.3e-16 |
| VRR_J_S | 4644.4 ± 46.5 | 4228.0 ± 131.9 | 2470.1 ± 44.2 | 1.10 ± 0.04 | **1.88** ± 0.04 | 1.50 | 1.89 | 1.87 | 2.8e-16 / 2.7e-16 | 1.2e-16 / 3.1e-16 |
| VRR_P_I | 11817.0 ± 602.7 | 7566.8 ± 319.3 | 5773.2 ± 530.8 | 1.56 ± 0.10 | **2.05** ± 0.22 | 1.67 | 2.20 | 2.16 | 2.3e-16 / 3.3e-16 | 2.3e-16 / 4.7e-16 |
| VRR_S_J | 4627.6 ± 21.3 | 4088.1 ± 113.5 | 2414.6 ± 9.2 | 1.13 ± 0.03 | **1.92** ± 0.01 | 1.59 | 1.92 | 1.91 | 2.4e-16 / 3.2e-16 | 2.0e-16 / 3.7e-16 |
| VRR_D_I | 37710.3 ± 240.7 | 22722.0 ± 357.5 | 15934.9 ± 157.5 | 1.66 ± 0.03 | **2.37** ± 0.03 | 1.67 | 2.37 | 2.36 | 1.9e-16 / 5.6e-16 | 2.1e-16 / 4.9e-16 |
| VRR_F_H | 59208.5 ± 8124.5 | 39657.2 ± 1476.5 | 19240.5 ± 457.2 | 1.49 ± 0.21 | **3.08** ± 0.43 | 2.32 | 3.02 | 3.12 | 2.7e-16 / 7.1e-16 | 1.7e-16 / 1.6e-15 |
| VRR_G_G | 65759.3 ± 668.3 | 44911.3 ± 1283.3 | 15857.5 ± 431.4 | 1.46 ± 0.04 | **4.15** ± 0.12 | 2.66 | 4.18 | 4.24 | 2.1e-16 / 1.1e-15 | 2.4e-16 / 2.2e-15 |
| VRR_H_F | 69389.7 ± 146.8 | 39223.7 ± 8902.8 | 13633.1 ± 313.2 | 1.77 ± 0.40 | **5.09** ± 0.12 | 3.09 | 5.02 | 5.09 | 2.5e-16 / 1.4e-15 | 2.3e-16 / 2.4e-15 |
| VRR_I_D | 57337.0 ± 635.0 | 20273.1 ± 408.0 | 9818.4 ± 444.0 | 2.83 ± 0.06 | **5.84** ± 0.27 | 3.61 | 5.66 | 5.90 | 1.8e-16 / 7.0e-16 | 2.7e-16 / 1.4e-15 |
| VRR_J_P | 35779.0 ± 6921.7 | 11475.0 ± 402.8 | 6560.0 ± 359.3 | 3.12 ± 0.61 | **5.45** ± 1.10 | 3.56 | 5.55 | 5.46 | 2.3e-16 / 4.8e-16 | 2.5e-16 / 6.7e-16 |
| VRR_K_S | 7258.1 ± 376.4 | 7203.6 ± 347.4 | 3776.9 ± 129.3 | 1.01 ± 0.07 | **1.92** ± 0.12 | 1.60 | 1.96 | 1.93 | 1.4e-16 / 4.0e-16 | 1.4e-16 / 2.6e-16 |
| VRR_P_J | 20959.4 ± 244.5 | 12178.8 ± 564.1 | 8667.7 ± 459.3 | 1.72 ± 0.08 | **2.42** ± 0.13 | 1.98 | 2.50 | 2.41 | 3.0e-16 / 5.6e-16 | 2.2e-16 / 3.8e-16 |
| VRR_S_K | 7069.0 ± 595.5 | 6933.8 ± 194.8 | 3815.4 ± 268.5 | 1.02 ± 0.09 | **1.85** ± 0.20 | 1.60 | 1.93 | 1.91 | 2.3e-16 / 3.1e-16 | 2.4e-16 / 4.9e-16 |
| VRR_S_S_SAMECENTER | 21.4 ± 1.2 | 21.1 ± 0.6 | 21.2 ± 0.6 | 1.02 ± 0.06 | **1.01** ± 0.06 | 1.03 | 1.02 | 1.02 | 6.1e-17 / 7.7e-17 | 6.1e-17 / 7.7e-17 |
| VRR_P_S_SAMECENTER | 93.6 ± 17.6 | 85.8 ± 9.6 | 83.9 ± 8.3 | 1.09 ± 0.24 | **1.12** ± 0.24 | 1.11 | 1.11 | 1.11 | 6.2e-17 / 7.0e-17 | 6.2e-17 / 7.0e-17 |
| VRR_S_P_SAMECENTER | 87.7 ± 9.6 | 85.2 ± 9.8 | 85.6 ± 9.3 | 1.03 ± 0.16 | **1.02** ± 0.16 | 1.03 | 1.04 | 1.04 | 6.2e-17 / 7.0e-17 | 6.2e-17 / 7.0e-17 |
| VRR_D_S_SAMECENTER | 141.3 ± 2.8 | 144.2 ± 12.2 | 135.3 ± 9.0 | 0.98 ± 0.09 | **1.04** ± 0.07 | 1.03 | 1.04 | 1.01 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_P_P_SAMECENTER | 161.5 ± 12.6 | 161.4 ± 14.0 | 161.7 ± 12.6 | 1.00 ± 0.12 | **1.00** ± 0.11 | 0.99 | 1.00 | 0.85 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_S_D_SAMECENTER | 129.1 ± 12.5 | 134.4 ± 12.1 | 125.4 ± 14.7 | 0.96 ± 0.13 | **1.03** ± 0.16 | 1.01 | 1.02 | 0.99 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_D_P_SAMECENTER | 264.5 ± 24.4 | 261.9 ± 13.7 | 270.5 ± 14.6 | 1.01 ± 0.11 | **0.98** ± 0.10 | 1.00 | 1.01 | 0.80 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| VRR_F_S_SAMECENTER | 249.1 ± 22.0 | 229.0 ± 2.8 | 228.3 ± 2.8 | 1.09 ± 0.10 | **1.09** ± 0.10 | 1.10 | 1.10 | 1.04 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| VRR_P_D_SAMECENTER | 286.6 ± 56.1 | 275.6 ± 36.7 | 278.4 ± 21.1 | 1.04 ± 0.25 | **1.03** ± 0.22 | 1.08 | 1.05 | 0.81 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| VRR_S_F_SAMECENTER | 248.3 ± 19.1 | 226.6 ± 11.4 | 218.1 ± 20.9 | 1.10 ± 0.10 | **1.14** ± 0.14 | 1.11 | 1.12 | 1.09 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| VRR_D_D_SAMECENTER | 659.1 ± 21.6 | 629.2 ± 30.7 | 628.3 ± 37.4 | 1.05 ± 0.06 | **1.05** ± 0.07 | 1.04 | 1.05 | 0.97 | 2.0e-16 / 2.9e-16 | 2.0e-16 / 2.9e-16 |
| VRR_F_P_SAMECENTER | 536.2 ± 90.0 | 528.9 ± 78.4 | 518.6 ± 66.4 | 1.01 ± 0.23 | **1.03** ± 0.22 | 1.01 | 1.00 | 0.94 | 2.0e-16 / 2.9e-16 | 2.0e-16 / 2.9e-16 |
| VRR_G_S_SAMECENTER | 264.2 ± 40.1 | 277.0 ± 41.8 | 262.5 ± 35.2 | 0.95 ± 0.20 | **1.01** ± 0.20 | 0.95 | 1.00 | 0.71 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| VRR_P_F_SAMECENTER | 481.1 ± 7.9 | 500.5 ± 16.1 | 492.9 ± 13.2 | 0.96 ± 0.03 | **0.98** ± 0.03 | 0.97 | 0.97 | 0.88 | 2.0e-16 / 2.9e-16 | 2.0e-16 / 2.9e-16 |
| VRR_S_G_SAMECENTER | 256.5 ± 21.3 | 263.7 ± 2.5 | 246.5 ± 8.1 | 0.97 ± 0.08 | **1.04** ± 0.09 | 0.96 | 1.03 | 0.73 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| VRR_D_F_SAMECENTER | 1973.4 ± 28.1 | 2022.8 ± 25.6 | 1961.0 ± 73.0 | 0.98 ± 0.02 | **1.01** ± 0.04 | 0.99 | 1.00 | 1.00 | 1.6e-16 / 2.6e-16 | 1.6e-16 / 2.6e-16 |
| VRR_F_D_SAMECENTER | 1954.8 ± 36.0 | 1979.1 ± 11.4 | 1932.6 ± 64.5 | 0.99 ± 0.02 | **1.01** ± 0.04 | 1.00 | 1.01 | 1.00 | 1.6e-16 / 2.6e-16 | 1.6e-16 / 2.6e-16 |
| VRR_G_P_SAMECENTER | 1003.9 ± 64.5 | 1066.0 ± 79.5 | 1034.5 ± 76.2 | 0.94 ± 0.09 | **0.97** ± 0.09 | 0.98 | 0.95 | 0.97 | 1.6e-16 / 2.6e-16 | 1.6e-16 / 2.6e-16 |
| VRR_H_S_SAMECENTER | 471.8 ± 13.5 | 445.8 ± 18.2 | 451.4 ± 12.7 | 1.06 ± 0.05 | **1.05** ± 0.04 | 1.00 | 1.04 | 0.88 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| VRR_P_G_SAMECENTER | 988.6 ± 72.9 | 1047.5 ± 56.9 | 1055.6 ± 109.3 | 0.94 ± 0.09 | **0.94** ± 0.12 | 0.98 | 0.93 | 0.94 | 1.6e-16 / 2.6e-16 | 1.6e-16 / 2.6e-16 |
| VRR_S_H_SAMECENTER | 479.7 ± 46.5 | 456.5 ± 28.7 | 456.3 ± 40.6 | 1.05 ± 0.12 | **1.05** ± 0.14 | 1.03 | 1.04 | 0.90 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| VRR_D_G_SAMECENTER | 4728.3 ± 319.2 | 4633.4 ± 352.7 | 4676.3 ± 145.5 | 1.02 ± 0.10 | **1.01** ± 0.08 | 1.01 | 1.04 | 1.02 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_F_F_SAMECENTER | 5253.9 ± 221.5 | 5177.8 ± 116.5 | 5736.3 ± 32.1 | 1.01 ± 0.05 | **0.92** ± 0.04 | 0.99 | 0.91 | 0.91 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_G_D_SAMECENTER | 4704.2 ± 483.2 | 4686.8 ± 400.3 | 4618.6 ± 93.2 | 1.00 ± 0.13 | **1.02** ± 0.11 | 0.99 | 1.01 | 1.01 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_H_P_SAMECENTER | 2602.5 ± 184.7 | 2568.7 ± 123.0 | 2299.0 ± 56.7 | 1.01 ± 0.09 | **1.13** ± 0.09 | 0.99 | 1.13 | 1.13 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_I_S_SAMECENTER | 922.0 ± 149.7 | 824.7 ± 66.8 | 803.2 ± 34.6 | 1.12 ± 0.20 | **1.15** ± 0.19 | 1.15 | 1.16 | 1.18 | 1.1e-16 / 3.8e-16 | 1.4e-16 / 3.8e-16 |
| VRR_P_H_SAMECENTER | 2503.4 ± 152.6 | 2749.8 ± 173.0 | 2357.0 ± 12.6 | 0.91 ± 0.08 | **1.06** ± 0.07 | 0.95 | 1.07 | 1.07 | 1.0e-16 / 3.0e-16 | 1.4e-16 / 3.0e-16 |
| VRR_S_I_SAMECENTER | 926.1 ± 49.9 | 822.9 ± 134.7 | 807.5 ± 73.0 | 1.13 ± 0.19 | **1.15** ± 0.12 | 1.13 | 1.14 | 1.14 | 1.1e-16 / 3.8e-16 | 1.4e-16 / 3.8e-16 |
| VRR_D_H_SAMECENTER | 8416.9 ± 150.0 | 8467.3 ± 328.8 | 7719.0 ± 85.6 | 0.99 ± 0.04 | **1.09** ± 0.02 | 1.01 | 1.08 | 1.09 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_F_G_SAMECENTER | 10567.0 ± 231.3 | 10341.6 ± 461.7 | 9617.2 ± 101.8 | 1.02 ± 0.05 | **1.10** ± 0.03 | 1.03 | 1.10 | 1.10 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_G_F_SAMECENTER | 10208.7 ± 292.6 | 10045.5 ± 130.8 | 9287.2 ± 280.9 | 1.02 ± 0.03 | **1.10** ± 0.05 | 1.00 | 1.12 | 1.10 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_H_D_SAMECENTER | 7998.7 ± 41.7 | 8202.5 ± 198.3 | 7270.3 ± 542.2 | 0.98 ± 0.02 | **1.10** ± 0.08 | 1.01 | 1.11 | 1.10 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_I_P_SAMECENTER | 4615.4 ± 46.8 | 4649.8 ± 83.7 | 3840.8 ± 477.8 | 0.99 ± 0.02 | **1.20** ± 0.15 | 0.99 | 1.25 | 1.20 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_J_S_SAMECENTER | 2049.0 ± 13.8 | 2034.9 ± 67.8 | 1712.4 ± 20.9 | 1.01 ± 0.03 | **1.20** ± 0.02 | 1.01 | 1.20 | 1.20 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| VRR_P_I_SAMECENTER | 5008.4 ± 426.8 | 4901.8 ± 203.2 | 4141.5 ± 229.0 | 1.02 ± 0.10 | **1.21** ± 0.12 | 1.07 | 1.19 | 1.20 | 2.4e-16 / 3.5e-16 | 2.4e-16 / 3.5e-16 |
| VRR_S_J_SAMECENTER | 1714.0 ± 280.9 | 1721.0 ± 269.3 | 1405.5 ± 170.9 | 1.00 ± 0.23 | **1.22** ± 0.25 | 0.89 | 1.12 | 1.20 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| VRR_D_I_SAMECENTER | 13727.2 ± 561.3 | 13427.6 ± 563.3 | 11987.7 ± 306.4 | 1.02 ± 0.06 | **1.15** ± 0.06 | 1.03 | 1.16 | 1.15 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_F_H_SAMECENTER | 16725.4 ± 290.4 | 17129.3 ± 816.9 | 18556.4 ± 38.7 | 0.98 ± 0.05 | **0.90** ± 0.02 | 0.98 | 0.91 | 0.90 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_G_G_SAMECENTER | 18803.2 ± 632.4 | 18277.9 ± 241.3 | 17140.4 ± 280.3 | 1.03 ± 0.04 | **1.10** ± 0.04 | 1.01 | 1.06 | 1.09 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_H_F_SAMECENTER | 16758.2 ± 390.4 | 16932.5 ± 510.2 | 15171.5 ± 250.2 | 0.99 ± 0.04 | **1.10** ± 0.03 | 0.98 | 1.10 | 1.10 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_I_D_SAMECENTER | 13172.7 ± 443.3 | 13216.5 ± 157.9 | 11264.7 ± 229.7 | 1.00 ± 0.04 | **1.17** ± 0.05 | 1.01 | 1.21 | 1.16 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_J_P_SAMECENTER | 8130.8 ± 472.8 | 8466.6 ± 668.0 | 6407.7 ± 50.7 | 0.96 ± 0.09 | **1.27** ± 0.07 | 1.01 | 1.28 | 1.28 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_K_S_SAMECENTER | 3711.2 ± 364.8 | 4021.1 ± 240.0 | 2023.1 ± 140.2 | 0.92 ± 0.11 | **1.83** ± 0.22 | 1.35 | 1.79 | 1.81 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| VRR_P_J_SAMECENTER | 8524.0 ± 266.8 | 8000.3 ± 267.7 | 6398.4 ± 141.5 | 1.07 ± 0.05 | **1.33** ± 0.05 | 1.05 | 1.35 | 1.32 | 2.4e-16 / 4.6e-16 | 2.4e-16 / 4.4e-16 |
| VRR_S_K_SAMECENTER | 3807.8 ± 323.3 | 3978.9 ± 183.2 | 1987.9 ± 74.6 | 0.96 ± 0.09 | **1.92** ± 0.18 | 1.44 | 1.87 | 1.90 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_P_P | 292.2 ± 10.8 | 258.9 ± 16.9 | 214.5 ± 0.8 | 1.13 ± 0.08 | **1.36** ± 0.05 | 1.13 | 1.13 | 1.36 | 1.3e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_D_P | 507.9 ± 1.4 | 511.7 ± 9.4 | 387.4 ± 12.0 | 0.99 ± 0.02 | **1.31** ± 0.04 | 1.07 | 1.08 | 1.27 | 1.4e-16 / 3.3e-16 | 1.3e-16 / 4.1e-16 |
| HRR_P_D | 509.0 ± 28.2 | 486.8 ± 15.8 | 388.6 ± 2.9 | 1.05 ± 0.07 | **1.31** ± 0.07 | 1.12 | 1.15 | 1.24 | 2.0e-16 / 6.6e-16 | 1.3e-16 / 5.2e-16 |
| HRR_D_D | 2240.8 ± 160.7 | 1358.2 ± 36.6 | 934.6 ± 24.2 | 1.65 ± 0.13 | **2.40** ± 0.18 | 1.87 | 1.65 | 2.38 | 1.5e-16 / 7.3e-16 | 1.4e-16 / 5.0e-16 |
| HRR_F_P | 1847.3 ± 196.3 | 1112.8 ± 32.8 | 821.3 ± 58.4 | 1.66 ± 0.18 | **2.25** ± 0.29 | 1.91 | 1.92 | 2.26 | 1.5e-16 / 5.0e-16 | 1.3e-16 / 5.0e-16 |
| HRR_P_F | 1821.6 ± 109.1 | 1055.9 ± 15.3 | 794.0 ± 46.9 | 1.73 ± 0.11 | **2.29** ± 0.19 | 1.94 | 1.95 | 2.26 | 2.3e-16 / 5.2e-16 | 1.8e-16 / 5.5e-16 |
| HRR_D_F | 4566.2 ± 794.6 | 3633.7 ± 70.1 | 2221.6 ± 17.8 | 1.26 ± 0.22 | **2.06** ± 0.36 | 1.49 | 1.41 | 2.03 | 3.9e-16 / 1.4e-15 | 2.1e-16 / 1.1e-15 |
| HRR_F_D | 4655.8 ± 293.0 | 3498.0 ± 28.9 | 2183.7 ± 85.1 | 1.33 ± 0.08 | **2.13** ± 0.16 | 1.58 | 1.52 | 2.12 | 2.2e-16 / 7.8e-16 | 1.6e-16 / 6.3e-16 |
| HRR_G_P | 3407.9 ± 130.4 | 2500.2 ± 51.4 | 1560.3 ± 40.2 | 1.36 ± 0.06 | **2.18** ± 0.10 | 1.72 | 1.58 | 2.17 | 2.3e-16 / 4.2e-16 | 2.3e-16 / 4.2e-16 |
| HRR_P_G | 3220.5 ± 246.0 | 2424.8 ± 60.9 | 1594.5 ± 36.4 | 1.33 ± 0.11 | **2.02** ± 0.16 | 1.60 | 1.47 | 2.02 | 1.7e-16 / 4.0e-16 | 1.5e-16 / 5.7e-16 |
| HRR_D_G | 8076.7 ± 944.7 | 6653.7 ± 32.6 | 4113.2 ± 149.6 | 1.21 ± 0.14 | **1.96** ± 0.24 | 1.37 | 1.43 | 1.97 | 2.8e-16 / 9.6e-16 | 2.1e-16 / 1.1e-15 |
| HRR_F_F | 9986.7 ± 308.8 | 8051.0 ± 75.2 | 5427.9 ± 133.2 | 1.24 ± 0.04 | **1.84** ± 0.07 | 1.24 | 1.30 | 1.86 | 1.6e-16 / 1.2e-15 | 1.6e-16 / 9.8e-16 |
| HRR_G_D | 8600.8 ± 156.5 | 7068.2 ± 43.2 | 3867.7 ± 105.0 | 1.22 ± 0.02 | **2.22** ± 0.07 | 1.42 | 1.53 | 2.21 | 1.5e-16 / 7.4e-16 | 2.2e-16 / 7.6e-16 |
| HRR_H_P | 5869.7 ± 549.3 | 4856.4 ± 58.8 | 2861.8 ± 4.5 | 1.21 ± 0.11 | **2.05** ± 0.19 | 1.55 | 1.58 | 2.04 | 1.6e-16 / 6.8e-16 | 2.0e-16 / 4.9e-16 |
| HRR_P_H | 6341.2 ± 69.9 | 4803.9 ± 367.4 | 2871.6 ± 88.4 | 1.32 ± 0.10 | **2.21** ± 0.07 | 1.70 | 1.73 | 2.20 | 2.1e-16 / 4.5e-16 | 2.0e-16 / 5.1e-16 |
| HRR_D_H | 12546.7 ± 1952.6 | 11921.0 ± 339.8 | 6802.5 ± 154.5 | 1.05 ± 0.17 | **1.84** ± 0.29 | 1.28 | 1.46 | 1.83 | 1.9e-16 / 1.9e-15 | 2.3e-16 / 9.6e-16 |
| HRR_F_G | 16460.2 ± 31.8 | 13096.3 ± 661.2 | 8243.5 ± 76.9 | 1.26 ± 0.06 | **2.00** ± 0.02 | 1.39 | 1.54 | 1.99 | 2.4e-16 / 3.0e-15 | 2.4e-16 / 2.6e-15 |
| HRR_G_F | 16136.9 ± 1126.2 | 13960.4 ± 538.5 | 10202.5 ± 1630.6 | 1.16 ± 0.09 | **1.58** ± 0.28 | 1.18 | 1.29 | 1.75 | 2.2e-16 / 2.2e-15 | 3.9e-16 / 1.3e-15 |
| HRR_H_D | 14606.1 ± 389.1 | 12228.7 ± 845.1 | 6840.7 ± 42.4 | 1.19 ± 0.09 | **2.14** ± 0.06 | 1.41 | 1.61 | 2.14 | 2.8e-16 / 1.1e-15 | 2.2e-16 / 9.0e-16 |
| HRR_I_P | 9381.1 ± 197.1 | 8075.8 ± 194.8 | 4630.5 ± 283.4 | 1.16 ± 0.04 | **2.03** ± 0.13 | 1.57 | 1.67 | 2.03 | 1.3e-16 / 6.2e-16 | 1.6e-16 / 5.7e-16 |
| HRR_P_I | 10093.7 ± 330.5 | 8808.7 ± 492.4 | 4686.4 ± 112.3 | 1.15 ± 0.07 | **2.15** ± 0.09 | 1.57 | 1.66 | 2.15 | 2.3e-16 / 4.2e-16 | 2.3e-16 / 6.2e-16 |
| HRR_D_I | 20626.0 ± 343.1 | 18811.5 ± 594.7 | 10413.9 ± 63.1 | 1.10 ± 0.04 | **1.98** ± 0.04 | 1.37 | 1.49 | 1.97 | 3.7e-16 / 7.4e-16 | 2.7e-16 / 9.2e-16 |
| HRR_F_H | 24713.8 ± 2703.9 | 21340.5 ± 1046.1 | 13351.0 ± 611.0 | 1.16 ± 0.14 | **1.85** ± 0.22 | 1.11 | 1.37 | 1.88 | 4.1e-16 / 1.8e-15 | 4.0e-16 / 2.0e-15 |
| HRR_G_G | 25914.1 ± 1812.6 | 21560.8 ± 272.3 | 14819.8 ± 228.5 | 1.20 ± 0.09 | **1.75** ± 0.13 | 1.17 | 1.33 | 1.77 | 2.4e-16 / 2.5e-15 | 1.9e-16 / 2.5e-15 |
| HRR_H_F | 25799.5 ± 2150.8 | 22263.5 ± 670.4 | 13491.5 ± 107.8 | 1.16 ± 0.10 | **1.91** ± 0.16 | 1.23 | 1.37 | 1.92 | 2.6e-16 / 2.7e-15 | 2.3e-16 / 3.1e-15 |
| HRR_I_D | 20938.7 ± 1013.4 | 19635.0 ± 469.5 | 9945.6 ± 67.4 | 1.07 ± 0.06 | **2.11** ± 0.10 | 1.32 | 1.49 | 2.08 | 1.6e-16 / 1.7e-15 | 2.9e-16 / 1.4e-15 |
| HRR_J_P | 14839.5 ± 1237.8 | 13051.7 ± 1366.0 | 7414.9 ± 118.3 | 1.14 ± 0.15 | **2.00** ± 0.17 | 1.52 | 1.71 | 2.01 | 2.1e-16 / 6.0e-16 | 2.5e-16 / 4.9e-16 |
| HRR_P_J | 16050.8 ± 354.5 | 13161.0 ± 507.8 | 7699.9 ± 43.0 | 1.22 ± 0.05 | **2.08** ± 0.05 | 1.56 | 1.64 | 2.11 | 2.5e-16 / 5.0e-16 | 2.5e-16 / 6.1e-16 |
| HRR_P_P_SAMECENTER | 189.1 ± 1.4 | 186.4 ± 3.0 | 178.1 ± 6.1 | 1.01 ± 0.02 | **1.06** ± 0.04 | 1.02 | 1.03 | 1.04 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| HRR_D_P_SAMECENTER | 400.8 ± 20.6 | 375.9 ± 7.3 | 260.2 ± 10.7 | 1.07 ± 0.06 | **1.54** ± 0.10 | 1.10 | 1.09 | 1.56 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| HRR_P_D_SAMECENTER | 392.8 ± 14.6 | 373.2 ± 22.6 | 257.3 ± 9.9 | 1.05 ± 0.07 | **1.53** ± 0.08 | 1.12 | 1.11 | 1.53 | 1.1e-16 / 1.7e-16 | 1.1e-16 / 1.7e-16 |
| HRR_D_D_SAMECENTER | 607.9 ± 12.4 | 628.8 ± 5.3 | 514.9 ± 23.2 | 0.97 ± 0.02 | **1.18** ± 0.06 | 1.03 | 1.03 | 1.11 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| HRR_F_P_SAMECENTER | 560.0 ± 12.5 | 552.9 ± 17.6 | 427.2 ± 12.7 | 1.01 ± 0.04 | **1.31** ± 0.05 | 1.01 | 1.02 | 1.24 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| HRR_P_F_SAMECENTER | 572.0 ± 32.7 | 562.6 ± 14.8 | 436.2 ± 3.0 | 1.02 ± 0.06 | **1.31** ± 0.08 | 1.04 | 1.05 | 1.26 | 1.9e-16 / 2.9e-16 | 1.9e-16 / 2.9e-16 |
| HRR_D_F_SAMECENTER | 1464.0 ± 41.5 | 1440.8 ± 22.9 | 1386.5 ± 65.2 | 1.02 ± 0.03 | **1.06** ± 0.06 | 1.04 | 1.05 | 1.03 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| HRR_F_D_SAMECENTER | 1432.1 ± 38.1 | 1409.0 ± 17.5 | 1349.1 ± 79.2 | 1.02 ± 0.03 | **1.06** ± 0.07 | 1.02 | 1.03 | 1.05 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| HRR_G_P_SAMECENTER | 1017.6 ± 56.0 | 980.5 ± 15.0 | 804.9 ± 17.0 | 1.04 ± 0.06 | **1.26** ± 0.07 | 1.04 | 1.04 | 1.23 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| HRR_P_G_SAMECENTER | 1015.1 ± 25.2 | 989.8 ± 34.9 | 820.6 ± 9.9 | 1.03 ± 0.04 | **1.24** ± 0.03 | 1.04 | 1.05 | 1.21 | 1.5e-16 / 2.6e-16 | 1.5e-16 / 2.6e-16 |
| HRR_D_G_SAMECENTER | 3102.0 ± 103.7 | 2932.8 ± 13.7 | 2668.1 ± 68.6 | 1.06 ± 0.04 | **1.16** ± 0.05 | 1.01 | 1.04 | 1.17 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_F_F_SAMECENTER | 3379.1 ± 73.9 | 3347.6 ± 84.4 | 3114.4 ± 172.6 | 1.01 ± 0.03 | **1.08** ± 0.06 | 1.01 | 1.01 | 1.09 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_G_D_SAMECENTER | 3047.9 ± 146.0 | 3024.5 ± 140.4 | 2617.7 ± 31.6 | 1.01 ± 0.07 | **1.16** ± 0.06 | 1.02 | 1.02 | 1.14 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_H_P_SAMECENTER | 2098.2 ± 45.7 | 2001.9 ± 23.6 | 1768.5 ± 18.0 | 1.05 ± 0.03 | **1.19** ± 0.03 | 1.06 | 1.03 | 1.19 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_P_H_SAMECENTER | 2116.1 ± 72.7 | 2019.8 ± 59.3 | 1818.3 ± 76.3 | 1.05 ± 0.05 | **1.16** ± 0.06 | 1.02 | 1.02 | 1.16 | 1.1e-16 / 3.8e-16 | 1.1e-16 / 3.8e-16 |
| HRR_D_H_SAMECENTER | 5815.1 ± 78.3 | 5663.1 ± 21.8 | 4746.9 ± 119.2 | 1.03 ± 0.01 | **1.23** ± 0.03 | 1.02 | 1.11 | 1.22 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_F_G_SAMECENTER | 6695.6 ± 350.0 | 6500.4 ± 318.9 | 5721.5 ± 154.6 | 1.03 ± 0.07 | **1.17** ± 0.07 | 1.03 | 1.07 | 1.18 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_G_F_SAMECENTER | 6758.7 ± 336.5 | 6466.6 ± 195.3 | 5808.0 ± 146.8 | 1.05 ± 0.06 | **1.16** ± 0.06 | 1.04 | 1.09 | 1.16 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_H_D_SAMECENTER | 5774.1 ± 56.7 | 5630.6 ± 80.0 | 4724.9 ± 221.5 | 1.03 ± 0.02 | **1.22** ± 0.06 | 1.04 | 1.10 | 1.22 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_I_P_SAMECENTER | 3927.3 ± 70.4 | 3918.2 ± 41.8 | 3059.9 ± 103.4 | 1.00 ± 0.02 | **1.28** ± 0.05 | 1.06 | 1.12 | 1.27 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_P_I_SAMECENTER | 3947.4 ± 116.8 | 3967.7 ± 130.5 | 2995.1 ± 45.9 | 0.99 ± 0.04 | **1.32** ± 0.04 | 1.08 | 1.18 | 1.32 | 2.1e-16 / 3.5e-16 | 2.1e-16 / 3.5e-16 |
| HRR_D_I_SAMECENTER | 9164.4 ± 603.9 | 9371.0 ± 305.4 | 7164.2 ± 381.7 | 0.98 ± 0.07 | **1.28** ± 0.11 | 1.17 | 1.23 | 1.31 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_F_H_SAMECENTER | 11194.3 ± 607.5 | 11244.8 ± 431.8 | 9188.8 ± 393.0 | 1.00 ± 0.07 | **1.22** ± 0.08 | 1.13 | 1.22 | 1.23 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_G_G_SAMECENTER | 11956.8 ± 610.5 | 11890.7 ± 319.3 | 9611.3 ± 262.5 | 1.01 ± 0.06 | **1.24** ± 0.07 | 1.14 | 1.22 | 1.24 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_H_F_SAMECENTER | 11253.9 ± 611.7 | 11360.6 ± 538.6 | 8877.3 ± 280.8 | 0.99 ± 0.07 | **1.27** ± 0.08 | 1.12 | 1.20 | 1.25 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_I_D_SAMECENTER | 9796.4 ± 72.1 | 9500.0 ± 128.5 | 7190.8 ± 194.2 | 1.03 ± 0.02 | **1.36** ± 0.04 | 1.22 | 1.32 | 1.36 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_J_P_SAMECENTER | 6617.9 ± 166.1 | 7025.9 ± 51.0 | 4639.9 ± 282.9 | 0.94 ± 0.02 | **1.43** ± 0.09 | 1.19 | 1.36 | 1.43 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |
| HRR_P_J_SAMECENTER | 7173.3 ± 425.4 | 7347.2 ± 66.9 | 4624.1 ± 85.3 | 0.98 ± 0.06 | **1.55** ± 0.10 | 1.36 | 1.47 | 1.56 | 2.4e-16 / 4.6e-16 | 2.0e-16 / 4.8e-16 |

#### clang 22.1.8, double, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 131.6 ± 43.3 | 139.4 ± 42.1 | 106.6 ± 1.7 | 0.94 ± 0.42 | **1.24** ± 0.41 | 0.96 | 1.13 | 1.20 | 1.7e-16 / 2.5e-16 | 1.7e-16 / 2.5e-16 |
| VRR_P_S | 972.3 ± 6.6 | 1004.3 ± 43.2 | 1017.0 ± 31.8 | 0.97 ± 0.04 | **0.96** ± 0.03 | 0.97 | 0.97 | 1.02 | 2.5e-16 / 3.1e-16 | 1.5e-16 / 2.0e-16 |
| VRR_S_P | 1050.6 ± 100.1 | 1063.5 ± 69.6 | 1036.1 ± 24.9 | 0.99 ± 0.11 | **1.01** ± 0.10 | 0.99 | 1.00 | 1.09 | 2.7e-16 / 2.7e-16 | 1.9e-16 / 2.1e-16 |
| VRR_D_S | 1585.0 ± 135.8 | 1781.9 ± 364.5 | 1443.9 ± 136.7 | 0.89 ± 0.20 | **1.10** ± 0.14 | 1.09 | 1.10 | 1.06 | 3.3e-16 / 3.4e-16 | 2.2e-16 / 2.7e-16 |
| VRR_P_P | 2173.4 ± 132.5 | 1765.6 ± 270.6 | 1929.9 ± 142.0 | 1.23 ± 0.20 | **1.13** ± 0.11 | 1.14 | 1.14 | 1.27 | 2.4e-16 / 2.9e-16 | 2.2e-16 / 2.6e-16 |
| VRR_S_D | 1522.0 ± 13.5 | 1430.9 ± 28.3 | 1393.3 ± 17.9 | 1.06 ± 0.02 | **1.09** ± 0.02 | 1.08 | 1.09 | 1.05 | 2.2e-16 / 2.7e-16 | 2.2e-16 / 1.6e-16 |
| VRR_D_P | 4879.5 ± 620.2 | 3358.7 ± 220.4 | 4048.2 ± 75.0 | 1.45 ± 0.21 | **1.21** ± 0.15 | 1.45 | 1.46 | 1.30 | 2.4e-16 / 3.8e-16 | 3.7e-16 / 2.7e-16 |
| VRR_F_S | 2897.7 ± 364.8 | 2637.0 ± 192.5 | 2273.7 ± 230.1 | 1.10 ± 0.16 | **1.27** ± 0.21 | 1.17 | 1.16 | 1.25 | 2.2e-16 / 4.1e-16 | 2.2e-16 / 2.0e-16 |
| VRR_P_D | 5023.9 ± 374.6 | 3848.2 ± 282.5 | 4088.4 ± 70.3 | 1.31 ± 0.14 | **1.23** ± 0.09 | 1.29 | 1.29 | 1.34 | 1.9e-16 / 3.6e-16 | 1.9e-16 / 2.1e-16 |
| VRR_S_F | 2853.4 ± 308.3 | 2661.4 ± 377.7 | 2275.9 ± 243.5 | 1.07 ± 0.19 | **1.25** ± 0.19 | 1.18 | 1.20 | 1.23 | 2.6e-16 / 3.4e-16 | 3.2e-16 / 2.2e-16 |
| VRR_D_D | 16423.9 ± 1937.4 | 12415.9 ± 848.4 | 7361.0 ± 287.2 | 1.32 ± 0.18 | **2.23** ± 0.28 | 1.63 | 2.11 | 2.21 | 3.1e-16 / 4.5e-16 | 7.4e-16 / 3.6e-16 |
| VRR_F_P | 14568.3 ± 1318.7 | 6960.6 ± 630.8 | 5156.3 ± 267.8 | 2.09 ± 0.27 | **2.83** ± 0.29 | 2.10 | 2.87 | 2.81 | 3.7e-16 / 4.8e-16 | 2.1e-16 / 3.2e-16 |
| VRR_G_S | 4945.4 ± 170.8 | 4725.3 ± 512.9 | 3314.9 ± 389.6 | 1.05 ± 0.12 | **1.49** ± 0.18 | 1.52 | 1.57 | 1.65 | 3.1e-16 / 3.1e-16 | 2.5e-16 / 2.3e-16 |
| VRR_P_F | 12463.4 ± 2580.8 | 7639.4 ± 718.0 | 6393.4 ± 85.1 | 1.63 ± 0.37 | **1.95** ± 0.40 | 1.96 | 1.93 | 1.98 | 3.1e-16 / 2.6e-16 | 3.2e-16 / 3.1e-16 |
| VRR_S_G | 5085.9 ± 86.3 | 4106.3 ± 195.2 | 3091.1 ± 129.9 | 1.24 ± 0.06 | **1.65** ± 0.07 | 1.56 | 1.61 | 1.68 | 3.6e-16 / 3.5e-16 | 3.8e-16 / 2.1e-16 |
| VRR_D_F | 37856.1 ± 2177.3 | 29842.9 ± 2011.5 | 15555.7 ± 317.3 | 1.27 ± 0.11 | **2.43** ± 0.15 | 1.35 | 1.61 | 2.43 | 4.4e-16 / 4.7e-16 | 3.6e-16 / 3.6e-16 |
| VRR_F_D | 44062.3 ± 696.4 | 29010.0 ± 1839.3 | 12035.9 ± 554.8 | 1.52 ± 0.10 | **3.66** ± 0.18 | 1.86 | 2.14 | 3.68 | 3.1e-16 / 5.8e-16 | 3.7e-16 / 5.4e-16 |
| VRR_G_P | 32862.9 ± 2323.1 | 18286.4 ± 1702.7 | 9287.5 ± 296.1 | 1.80 ± 0.21 | **3.54** ± 0.27 | 1.85 | 3.05 | 3.58 | 3.8e-16 / 3.1e-16 | 4.2e-16 / 2.8e-16 |
| VRR_H_S | 10380.7 ± 410.1 | 9048.5 ± 581.9 | 6580.8 ± 170.2 | 1.15 ± 0.09 | **1.58** ± 0.07 | 1.71 | 1.59 | 1.61 | 3.0e-16 / 4.1e-16 | 3.0e-16 / 1.5e-16 |
| VRR_P_G | 26294.4 ± 1643.5 | 19131.3 ± 153.9 | 9314.2 ± 138.7 | 1.37 ± 0.09 | **2.82** ± 0.18 | 1.53 | 2.03 | 2.80 | 3.2e-16 / 2.9e-16 | 3.0e-16 / 4.0e-16 |
| VRR_S_H | 9882.9 ± 547.6 | 8545.9 ± 112.9 | 6569.9 ± 139.9 | 1.16 ± 0.07 | **1.50** ± 0.09 | 1.62 | 1.70 | 1.50 | 3.4e-16 / 2.9e-16 | 3.4e-16 / 2.5e-16 |
| VRR_D_G | 68456.0 ± 4380.7 | 51150.3 ± 1279.5 | 35242.2 ± 774.5 | 1.34 ± 0.09 | **1.94** ± 0.13 | 1.44 | 1.39 | 1.83 | 2.8e-16 / 3.4e-16 | 3.2e-16 / 2.5e-16 |
| VRR_F_F | 85809.3 ± 27.4 | 64920.3 ± 2666.9 | 28692.7 ± 868.2 | 1.32 ± 0.05 | **2.99** ± 0.09 | 1.78 | 2.02 | 2.53 | 2.1e-16 / 4.7e-16 | 2.3e-16 / 3.7e-16 |
| VRR_G_D | 86927.4 ± 4659.1 | 52041.5 ± 1509.8 | 24947.0 ± 2858.6 | 1.67 ± 0.10 | **3.48** ± 0.44 | 2.19 | 2.42 | 3.68 | 2.4e-16 / 4.8e-16 | 2.0e-16 / 4.0e-16 |
| VRR_H_P | 55102.8 ± 2221.0 | 30185.2 ± 654.8 | 14353.2 ± 65.9 | 1.83 ± 0.08 | **3.84** ± 0.16 | 1.78 | 2.68 | 3.66 | 2.1e-16 / 4.0e-16 | 2.5e-16 / 4.3e-16 |
| VRR_I_S | 15794.6 ± 625.6 | 13774.7 ± 275.1 | 9469.1 ± 33.3 | 1.15 ± 0.05 | **1.67** ± 0.07 | 1.66 | 1.77 | 1.70 | 2.6e-16 / 4.3e-16 | 2.3e-16 / 4.3e-16 |
| VRR_P_H | 41525.8 ± 5178.2 | 30086.3 ± 881.8 | 17186.8 ± 392.9 | 1.38 ± 0.18 | **2.42** ± 0.31 | 1.44 | 1.74 | 2.41 | 2.3e-16 / 3.6e-16 | 1.6e-16 / 4.7e-16 |
| VRR_S_I | 16949.0 ± 347.3 | 15372.6 ± 67.2 | 9459.6 ± 35.3 | 1.10 ± 0.02 | **1.79** ± 0.04 | 1.76 | 1.81 | 1.80 | 2.5e-16 / 3.8e-16 | 2.2e-16 / 3.7e-16 |
| VRR_D_H | 125637.0 ± 535.5 | 87766.4 ± 1410.9 | 55437.7 ± 672.3 | 1.43 ± 0.02 | **2.27** ± 0.03 | 1.48 | 1.86 | 2.27 | 2.6e-16 / 4.2e-16 | 2.4e-16 / 5.4e-16 |
| VRR_F_G | 168742.3 ± 965.6 | 138816.3 ± 7850.4 | 49817.5 ± 222.3 | 1.22 ± 0.07 | **3.39** ± 0.02 | 1.98 | 2.39 | 3.30 | 1.8e-16 / 4.8e-16 | 3.1e-16 / 5.1e-16 |
| VRR_G_F | 186245.9 ± 1283.8 | 114844.2 ± 5317.7 | 41365.7 ± 752.6 | 1.62 ± 0.08 | **4.50** ± 0.09 | 2.38 | 2.80 | 4.47 | 2.2e-16 / 6.7e-16 | 2.1e-16 / 6.0e-16 |
| VRR_H_D | 172827.8 ± 1850.9 | 76386.8 ± 480.8 | 36706.0 ± 163.0 | 2.26 ± 0.03 | **4.71** ± 0.05 | 3.27 | 3.47 | 4.59 | 1.7e-16 / 6.2e-16 | 2.9e-16 / 5.9e-16 |
| VRR_I_P | 107657.6 ± 1202.4 | 46761.3 ± 1823.3 | 28014.0 ± 2470.2 | 2.30 ± 0.09 | **3.84** ± 0.34 | 2.39 | 3.28 | 4.12 | 2.5e-16 / 4.4e-16 | 2.9e-16 / 3.4e-16 |
| VRR_J_S | 26376.0 ± 1094.2 | 26947.4 ± 2441.3 | 15505.5 ± 595.6 | 0.98 ± 0.10 | **1.70** ± 0.10 | 1.31 | 1.61 | 1.70 | 1.7e-16 / 2.8e-16 | 1.6e-16 / 2.8e-16 |
| VRR_P_I | 69829.1 ± 652.0 | 46302.6 ± 1157.7 | 31311.9 ± 1866.6 | 1.51 ± 0.04 | **2.23** ± 0.13 | 1.49 | 1.94 | 2.41 | 2.7e-16 / 2.4e-16 | 3.1e-16 / 3.3e-16 |
| VRR_S_J | 28134.4 ± 1324.6 | 27292.5 ± 2570.1 | 15933.0 ± 1062.0 | 1.03 ± 0.11 | **1.77** ± 0.14 | 1.46 | 1.94 | 1.89 | 4.3e-16 / 2.5e-16 | 4.3e-16 / 3.1e-16 |
| VRR_D_I | 199264.8 ± 1892.4 | 124598.3 ± 3151.2 | 83378.9 ± 2696.9 | 1.60 ± 0.04 | **2.39** ± 0.08 | 1.60 | 2.12 | 2.54 | 2.5e-16 / 2.9e-16 | 3.3e-16 / 4.1e-16 |
| VRR_F_H | 291259.0 ± 10827.8 | 211899.9 ± 4156.0 | 101332.2 ± 4258.9 | 1.37 ± 0.06 | **2.87** ± 0.16 | 2.34 | 2.55 | 2.75 | 1.6e-16 / 5.6e-16 | 2.4e-16 / 5.4e-16 |
| VRR_G_G | 339122.2 ± 698.2 | 240955.2 ± 893.3 | 79227.3 ± 2016.4 | 1.41 ± 0.01 | **4.28** ± 0.11 | 2.88 | 3.71 | 4.19 | 1.7e-16 / 5.1e-16 | 3.4e-16 / 6.2e-16 |
| VRR_H_F | 358973.1 ± 895.8 | 239384.2 ± 78280.5 | 67751.2 ± 2759.6 | 1.50 ± 0.49 | **5.30** ± 0.22 | 3.11 | 4.24 | 5.40 | 3.4e-16 / 5.8e-16 | 3.5e-16 / 7.2e-16 |
| VRR_I_D | 294994.6 ± 5993.1 | 120307.5 ± 3697.2 | 48950.9 ± 607.1 | 2.45 ± 0.09 | **6.03** ± 0.14 | 3.70 | 4.76 | 6.33 | 2.4e-16 / 9.5e-16 | 4.5e-16 / 7.2e-16 |
| VRR_J_P | 204210.9 ± 62729.5 | 67682.1 ± 1769.5 | 37533.4 ± 1394.1 | 3.02 ± 0.93 | **5.44** ± 1.68 | 3.35 | 4.62 | 5.69 | 2.4e-16 / 5.8e-16 | 3.5e-16 / 5.1e-16 |
| VRR_K_S | 46040.5 ± 2636.4 | 44118.7 ± 4490.1 | 22206.4 ± 327.9 | 1.04 ± 0.12 | **2.07** ± 0.12 | 1.46 | 1.90 | 2.10 | 3.6e-16 / 2.6e-16 | 2.5e-16 / 2.8e-16 |
| VRR_P_J | 112418.5 ± 704.1 | 69940.8 ± 2285.5 | 44724.6 ± 1126.9 | 1.61 ± 0.05 | **2.51** ± 0.07 | 1.83 | 2.10 | 2.46 | 1.7e-16 / 2.7e-16 | 1.6e-16 / 6.5e-16 |
| VRR_S_K | 44290.6 ± 5885.1 | 45015.1 ± 584.3 | 21380.4 ± 585.9 | 0.98 ± 0.13 | **2.07** ± 0.28 | 1.38 | 1.61 | 2.02 | 2.5e-16 / 4.0e-16 | 1.6e-16 / 4.3e-16 |
| VRR_S_S_SAMECENTER | 137.6 ± 51.1 | 142.2 ± 41.4 | 106.8 ± 1.1 | 0.97 ± 0.46 | **1.29** ± 0.48 | 1.00 | 1.20 | 1.28 | 1.7e-16 / 2.5e-16 | 1.7e-16 / 2.5e-16 |
| VRR_P_S_SAMECENTER | 960.4 ± 103.5 | 949.7 ± 93.2 | 846.6 ± 12.5 | 1.01 ± 0.15 | **1.13** ± 0.12 | 1.03 | 1.04 | 1.05 | 1.0e-16 / 2.2e-16 | 1.0e-16 / 2.2e-16 |
| VRR_S_P_SAMECENTER | 895.1 ± 14.4 | 892.5 ± 17.4 | 910.1 ± 100.2 | 1.00 ± 0.03 | **0.98** ± 0.11 | 0.95 | 0.98 | 0.99 | 1.0e-16 / 2.2e-16 | 1.0e-16 / 2.2e-16 |
| VRR_D_S_SAMECENTER | 1681.4 ± 76.3 | 1664.2 ± 98.1 | 1691.4 ± 80.8 | 1.01 ± 0.08 | **0.99** ± 0.07 | 1.01 | 1.00 | 1.02 | 1.9e-16 / 2.5e-16 | 1.9e-16 / 2.5e-16 |
| VRR_P_P_SAMECENTER | 2311.5 ± 114.7 | 2147.1 ± 99.7 | 2139.7 ± 102.6 | 1.08 ± 0.07 | **1.08** ± 0.07 | 1.09 | 1.09 | 0.97 | 1.9e-16 / 2.5e-16 | 1.9e-16 / 2.5e-16 |
| VRR_S_D_SAMECENTER | 1667.5 ± 98.0 | 1676.1 ± 63.6 | 1693.0 ± 60.3 | 0.99 ± 0.07 | **0.98** ± 0.07 | 0.99 | 0.99 | 1.02 | 1.9e-16 / 2.5e-16 | 1.9e-16 / 2.5e-16 |
| VRR_D_P_SAMECENTER | 3624.1 ± 105.5 | 3606.1 ± 225.2 | 3266.9 ± 122.7 | 1.01 ± 0.07 | **1.11** ± 0.05 | 0.98 | 0.99 | 1.02 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_F_S_SAMECENTER | 2768.6 ± 115.6 | 2705.4 ± 68.9 | 2715.2 ± 82.3 | 1.02 ± 0.05 | **1.02** ± 0.05 | 1.02 | 1.03 | 1.06 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_P_D_SAMECENTER | 3635.2 ± 140.0 | 3714.9 ± 117.3 | 3250.1 ± 130.8 | 0.98 ± 0.05 | **1.12** ± 0.06 | 0.98 | 0.99 | 1.04 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_S_F_SAMECENTER | 2730.7 ± 96.2 | 2722.6 ± 39.9 | 2682.6 ± 52.0 | 1.00 ± 0.04 | **1.02** ± 0.04 | 1.01 | 1.01 | 1.03 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_D_D_SAMECENTER | 6321.2 ± 318.5 | 5732.7 ± 586.4 | 5485.4 ± 282.6 | 1.10 ± 0.13 | **1.15** ± 0.08 | 1.01 | 1.01 | 1.29 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_F_P_SAMECENTER | 4992.9 ± 224.2 | 4736.3 ± 417.8 | 4665.0 ± 256.8 | 1.05 ± 0.10 | **1.07** ± 0.08 | 1.04 | 1.03 | 1.16 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_G_S_SAMECENTER | 3481.4 ± 130.5 | 3569.8 ± 208.5 | 3489.3 ± 142.3 | 0.98 ± 0.07 | **1.00** ± 0.06 | 0.98 | 0.98 | 1.06 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_P_F_SAMECENTER | 5141.3 ± 255.2 | 4928.5 ± 178.1 | 4811.1 ± 206.5 | 1.04 ± 0.06 | **1.07** ± 0.07 | 1.03 | 1.03 | 1.06 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_S_G_SAMECENTER | 3572.0 ± 151.1 | 3577.1 ± 234.3 | 3475.4 ± 173.7 | 1.00 ± 0.08 | **1.03** ± 0.07 | 0.99 | 1.00 | 1.10 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| VRR_D_F_SAMECENTER | 16458.6 ± 1175.3 | 16837.4 ± 422.5 | 7331.4 ± 287.8 | 0.98 ± 0.07 | **2.24** ± 0.18 | 0.91 | 1.21 | 2.22 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_F_D_SAMECENTER | 15957.6 ± 665.1 | 15745.2 ± 1262.8 | 7638.0 ± 237.8 | 1.01 ± 0.09 | **2.09** ± 0.11 | 1.01 | 1.05 | 2.10 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_G_P_SAMECENTER | 8904.3 ± 304.4 | 9973.8 ± 941.5 | 4988.2 ± 32.9 | 0.89 ± 0.09 | **1.79** ± 0.06 | 0.86 | 0.90 | 1.77 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_H_S_SAMECENTER | 4578.9 ± 130.2 | 4525.1 ± 185.4 | 4620.3 ± 71.2 | 1.01 ± 0.05 | **0.99** ± 0.03 | 1.00 | 1.02 | 1.05 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_P_G_SAMECENTER | 9532.2 ± 66.5 | 10521.9 ± 221.7 | 5107.9 ± 74.1 | 0.91 ± 0.02 | **1.87** ± 0.03 | 1.06 | 1.10 | 1.83 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_S_H_SAMECENTER | 4463.8 ± 164.3 | 4399.8 ± 205.3 | 4640.5 ± 106.1 | 1.01 ± 0.06 | **0.96** ± 0.04 | 1.01 | 1.01 | 1.02 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| VRR_D_G_SAMECENTER | 32625.1 ± 663.3 | 32503.2 ± 654.4 | 12997.0 ± 152.9 | 1.00 ± 0.03 | **2.51** ± 0.06 | 1.00 | 1.02 | 2.47 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_F_F_SAMECENTER | 36382.1 ± 1010.7 | 35213.8 ± 732.8 | 14111.5 ± 133.9 | 1.03 ± 0.04 | **2.58** ± 0.08 | 0.98 | 0.98 | 2.63 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_G_D_SAMECENTER | 28286.9 ± 1735.1 | 30819.0 ± 461.7 | 12981.2 ± 306.7 | 0.92 ± 0.06 | **2.18** ± 0.14 | 0.86 | 0.91 | 2.16 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_H_P_SAMECENTER | 21200.4 ± 864.6 | 19329.3 ± 703.2 | 8405.6 ± 105.5 | 1.10 ± 0.06 | **2.52** ± 0.11 | 1.12 | 1.14 | 2.59 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_I_S_SAMECENTER | 6964.8 ± 518.0 | 6563.3 ± 203.6 | 6155.0 ± 49.2 | 1.06 ± 0.09 | **1.13** ± 0.08 | 1.00 | 1.27 | 1.14 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_P_H_SAMECENTER | 21526.0 ± 199.6 | 21710.0 ± 377.2 | 8601.7 ± 99.6 | 0.99 ± 0.02 | **2.50** ± 0.04 | 1.04 | 1.23 | 2.55 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_S_I_SAMECENTER | 7246.7 ± 249.1 | 6665.8 ± 614.4 | 6016.2 ± 140.1 | 1.09 ± 0.11 | **1.20** ± 0.05 | 1.02 | 1.31 | 1.18 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| VRR_D_H_SAMECENTER | 49569.0 ± 1103.9 | 49251.3 ± 1908.4 | 18739.4 ± 430.7 | 1.01 ± 0.04 | **2.65** ± 0.08 | 1.01 | 1.06 | 2.28 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_F_G_SAMECENTER | 62936.9 ± 64.5 | 61120.7 ± 1415.2 | 20104.1 ± 597.1 | 1.03 ± 0.02 | **3.13** ± 0.09 | 1.00 | 1.06 | 3.03 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_G_F_SAMECENTER | 59779.1 ± 1629.3 | 60637.4 ± 909.4 | 19878.8 ± 534.4 | 0.99 ± 0.03 | **3.01** ± 0.12 | 0.98 | 1.12 | 2.87 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_H_D_SAMECENTER | 47224.9 ± 889.1 | 47695.3 ± 3283.8 | 20759.6 ± 1916.8 | 0.99 ± 0.07 | **2.27** ± 0.21 | 1.00 | 1.03 | 2.11 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_I_P_SAMECENTER | 30449.4 ± 3455.4 | 31846.6 ± 1121.0 | 17124.4 ± 1479.2 | 0.96 ± 0.11 | **1.78** ± 0.25 | 0.96 | 1.10 | 1.68 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_J_S_SAMECENTER | 13449.4 ± 543.8 | 14133.5 ± 1184.9 | 9439.7 ± 185.6 | 0.95 ± 0.09 | **1.42** ± 0.06 | 0.93 | 1.12 | 1.44 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_P_I_SAMECENTER | 32973.2 ± 1330.0 | 30909.1 ± 308.9 | 15242.4 ± 20.6 | 1.07 ± 0.04 | **2.16** ± 0.09 | 1.03 | 1.09 | 2.12 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_S_J_SAMECENTER | 11567.2 ± 1112.6 | 11815.0 ± 1309.8 | 9315.1 ± 146.1 | 0.98 ± 0.14 | **1.24** ± 0.12 | 0.81 | 1.02 | 1.24 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| VRR_D_I_SAMECENTER | 75205.1 ± 1961.3 | 74701.5 ± 2129.1 | 28970.6 ± 1770.8 | 1.01 ± 0.04 | **2.60** ± 0.17 | 1.00 | 1.17 | 2.65 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_F_H_SAMECENTER | 93584.7 ± 2322.2 | 96782.8 ± 3173.0 | 34362.8 ± 1784.0 | 0.97 ± 0.04 | **2.72** ± 0.16 | 0.97 | 0.98 | 2.69 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_G_G_SAMECENTER | 102929.1 ± 3251.4 | 101574.3 ± 1833.7 | 34379.4 ± 919.1 | 1.01 ± 0.04 | **2.99** ± 0.12 | 1.01 | 1.13 | 2.82 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_H_F_SAMECENTER | 94410.9 ± 1877.8 | 94984.5 ± 247.8 | 33776.9 ± 2103.1 | 0.99 ± 0.02 | **2.80** ± 0.18 | 1.00 | 1.17 | 2.82 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_I_D_SAMECENTER | 73041.9 ± 1293.0 | 74228.6 ± 1004.6 | 27705.3 ± 943.4 | 0.98 ± 0.02 | **2.64** ± 0.10 | 1.01 | 1.22 | 2.64 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_J_P_SAMECENTER | 46922.8 ± 1245.8 | 48612.5 ± 2974.3 | 25359.2 ± 1226.9 | 0.97 ± 0.06 | **1.85** ± 0.10 | 1.00 | 1.19 | 1.73 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_K_S_SAMECENTER | 25802.1 ± 1769.3 | 28808.5 ± 1619.1 | 15267.9 ± 1808.6 | 0.90 ± 0.08 | **1.69** ± 0.23 | 1.26 | 1.53 | 1.82 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| VRR_P_J_SAMECENTER | 49354.0 ± 1197.2 | 49015.6 ± 1750.2 | 24830.0 ± 138.9 | 1.01 ± 0.04 | **1.99** ± 0.05 | 1.02 | 1.28 | 1.95 | 2.8e-16 / 5.2e-16 | 3.1e-16 / 5.2e-16 |
| VRR_S_K_SAMECENTER | 24598.5 ± 3141.0 | 27991.4 ± 1385.8 | 14182.1 ± 246.3 | 0.88 ± 0.12 | **1.73** ± 0.22 | 1.26 | 1.43 | 1.74 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_P_P | 2193.5 ± 110.7 | 2252.5 ± 78.8 | 2096.5 ± 323.3 | 0.97 ± 0.06 | **1.05** ± 0.17 | 0.95 | 0.95 | 1.13 | 3.8e-16 / 5.8e-16 | 2.1e-16 / 5.8e-16 |
| HRR_D_P | 3392.7 ± 162.7 | 3573.9 ± 204.6 | 2947.9 ± 267.9 | 0.95 ± 0.07 | **1.15** ± 0.12 | 0.97 | 0.96 | 1.04 | 2.5e-16 / 4.4e-16 | 2.1e-16 / 5.4e-16 |
| HRR_P_D | 3274.9 ± 80.5 | 3611.2 ± 348.1 | 2964.0 ± 344.5 | 0.91 ± 0.09 | **1.10** ± 0.13 | 0.93 | 0.99 | 1.06 | 3.6e-16 / 1.7e-15 | 2.9e-16 / 1.2e-15 |
| HRR_D_D | 11280.8 ± 406.3 | 7778.8 ± 477.0 | 5387.7 ± 126.7 | 1.45 ± 0.10 | **2.09** ± 0.09 | 1.65 | 1.84 | 2.07 | 4.3e-16 / 7.0e-16 | 2.9e-16 / 5.9e-16 |
| HRR_F_P | 9261.1 ± 459.2 | 6308.4 ± 247.5 | 4602.3 ± 247.3 | 1.47 ± 0.09 | **2.01** ± 0.15 | 1.74 | 1.78 | 2.06 | 3.3e-16 / 7.5e-16 | 2.4e-16 / 6.7e-16 |
| HRR_P_F | 9152.7 ± 836.8 | 6196.6 ± 79.0 | 4696.9 ± 128.9 | 1.48 ± 0.14 | **1.95** ± 0.19 | 1.75 | 1.77 | 1.99 | 5.7e-16 / 9.7e-16 | 2.9e-16 / 7.7e-16 |
| HRR_D_F | 23903.5 ± 4022.0 | 20426.7 ± 320.0 | 9385.1 ± 177.0 | 1.17 ± 0.20 | **2.55** ± 0.43 | 1.59 | 1.68 | 2.49 | 5.0e-16 / 3.7e-15 | 4.7e-16 / 4.2e-15 |
| HRR_F_D | 26135.6 ± 725.1 | 20641.3 ± 642.9 | 9314.2 ± 271.3 | 1.27 ± 0.05 | **2.81** ± 0.11 | 1.75 | 1.83 | 2.84 | 5.3e-16 / 1.3e-15 | 5.5e-16 / 1.3e-15 |
| HRR_G_P | 16995.6 ± 395.7 | 15624.1 ± 215.6 | 7533.7 ± 78.0 | 1.09 ± 0.03 | **2.26** ± 0.06 | 1.41 | 1.67 | 2.19 | 4.0e-16 / 7.6e-16 | 3.8e-16 / 1.0e-15 |
| HRR_P_G | 17705.3 ± 1256.7 | 14575.8 ± 511.1 | 7979.3 ± 96.3 | 1.21 ± 0.10 | **2.22** ± 0.16 | 1.40 | 1.62 | 2.22 | 3.4e-16 / 1.0e-15 | 3.4e-16 / 1.2e-15 |
| HRR_D_G | 38175.6 ± 5357.7 | 31440.7 ± 298.2 | 15416.5 ± 178.9 | 1.21 ± 0.17 | **2.48** ± 0.35 | 1.28 | 1.51 | 2.44 | 3.5e-16 / 2.8e-15 | 3.5e-16 / 1.8e-15 |
| HRR_F_F | 45026.1 ± 1347.7 | 36144.9 ± 434.1 | 20917.9 ± 679.4 | 1.25 ± 0.04 | **2.15** ± 0.10 | 1.38 | 1.51 | 2.00 | 1.9e-16 / 8.3e-16 | 2.3e-16 / 8.3e-16 |
| HRR_G_D | 39390.3 ± 598.6 | 32595.5 ± 225.8 | 15609.6 ± 122.4 | 1.21 ± 0.02 | **2.52** ± 0.04 | 1.33 | 1.59 | 2.48 | 2.6e-16 / 1.1e-15 | 2.8e-16 / 1.1e-15 |
| HRR_H_P | 34679.3 ± 4141.8 | 31495.9 ± 679.7 | 12324.4 ± 63.0 | 1.10 ± 0.13 | **2.81** ± 0.34 | 1.38 | 1.67 | 2.84 | 2.5e-16 / 9.2e-16 | 2.4e-16 / 1.1e-15 |
| HRR_P_H | 35334.4 ± 996.5 | 29584.3 ± 2988.9 | 13502.4 ± 826.6 | 1.19 ± 0.13 | **2.62** ± 0.18 | 1.38 | 1.69 | 2.65 | 3.1e-16 / 1.2e-15 | 2.8e-16 / 7.3e-16 |
| HRR_D_H | 58021.7 ± 9830.4 | 53533.4 ± 3474.3 | 26505.3 ± 1303.7 | 1.08 ± 0.20 | **2.19** ± 0.39 | 1.34 | 1.52 | 2.16 | 6.2e-16 / 1.7e-15 | 6.2e-16 / 1.9e-15 |
| HRR_F_G | 72653.7 ± 1240.5 | 55509.3 ± 2586.0 | 27825.8 ± 397.1 | 1.31 ± 0.06 | **2.61** ± 0.06 | 1.51 | 1.62 | 2.59 | 1.1e-15 / 6.0e-15 | 5.9e-16 / 5.2e-15 |
| HRR_G_F | 70602.5 ± 6238.7 | 57016.7 ± 2777.9 | 34771.5 ± 3697.8 | 1.24 ± 0.12 | **2.03** ± 0.28 | 1.46 | 1.40 | 2.14 | 1.7e-16 / 1.0e-15 | 1.9e-16 / 8.8e-16 |
| HRR_H_D | 65358.9 ± 3724.5 | 52060.5 ± 5133.0 | 28163.8 ± 2404.8 | 1.26 ± 0.14 | **2.32** ± 0.24 | 1.44 | 1.68 | 2.33 | 1.2e-16 / 1.3e-15 | 2.0e-16 / 1.4e-15 |
| HRR_I_P | 47935.9 ± 1140.9 | 44360.9 ± 282.9 | 19684.9 ± 885.6 | 1.08 ± 0.03 | **2.44** ± 0.12 | 1.47 | 1.61 | 2.32 | 2.5e-16 / 7.1e-16 | 1.6e-16 / 9.1e-16 |
| HRR_P_I | 49443.2 ± 1288.4 | 45825.8 ± 823.9 | 20412.2 ± 513.3 | 1.08 ± 0.03 | **2.42** ± 0.09 | 1.43 | 1.67 | 2.39 | 4.9e-16 / 6.0e-16 | 4.9e-16 / 6.4e-16 |
| HRR_D_I | 90169.6 ± 2272.2 | 79843.2 ± 1710.5 | 37183.1 ± 1015.3 | 1.13 ± 0.04 | **2.43** ± 0.09 | 1.55 | 1.62 | 2.31 | 3.7e-16 / 1.5e-15 | 2.4e-16 / 1.8e-15 |
| HRR_F_H | 104611.7 ± 10865.0 | 86576.3 ± 4087.2 | 37766.7 ± 383.8 | 1.21 ± 0.14 | **2.77** ± 0.29 | 1.44 | 1.62 | 2.76 | 5.1e-16 / 4.7e-15 | 2.1e-16 / 5.8e-15 |
| HRR_G_G | 112399.6 ± 8949.0 | 87708.3 ± 1955.3 | 41593.4 ± 509.1 | 1.28 ± 0.11 | **2.70** ± 0.22 | 1.61 | 1.63 | 2.70 | 2.8e-16 / 1.2e-15 | 2.0e-16 / 9.9e-16 |
| HRR_H_F | 107274.7 ± 8912.4 | 89155.6 ± 4750.9 | 39350.5 ± 1088.9 | 1.20 ± 0.12 | **2.73** ± 0.24 | 1.57 | 1.61 | 2.79 | 2.3e-16 / 1.1e-15 | 1.9e-16 / 1.2e-15 |
| HRR_I_D | 90297.0 ± 7894.8 | 80580.9 ± 1153.8 | 42130.1 ± 629.7 | 1.12 ± 0.10 | **2.14** ± 0.19 | 1.53 | 1.61 | 2.33 | 3.1e-16 / 1.4e-15 | 1.7e-16 / 1.2e-15 |
| HRR_J_P | 73644.3 ± 5820.6 | 62341.5 ± 2772.9 | 34792.7 ± 1826.4 | 1.18 ± 0.11 | **2.12** ± 0.20 | 1.49 | 1.71 | 2.12 | 3.5e-16 / 1.0e-15 | 2.3e-16 / 8.5e-16 |
| HRR_P_J | 77706.9 ± 2112.4 | 62845.3 ± 2225.5 | 34910.8 ± 1667.1 | 1.24 ± 0.06 | **2.23** ± 0.12 | 1.54 | 1.74 | 2.19 | 3.1e-16 / 8.1e-16 | 1.8e-16 / 8.1e-16 |
| HRR_P_P_SAMECENTER | 1876.9 ± 89.6 | 1775.5 ± 88.0 | 2196.5 ± 55.6 | 1.06 ± 0.07 | **0.85** ± 0.05 | 1.12 | 1.09 | 0.88 | 1.9e-16 / 2.5e-16 | 1.9e-16 / 2.5e-16 |
| HRR_D_P_SAMECENTER | 2911.5 ± 129.2 | 2871.4 ± 81.5 | 2473.2 ± 38.7 | 1.01 ± 0.05 | **1.18** ± 0.06 | 1.02 | 1.03 | 1.13 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| HRR_P_D_SAMECENTER | 2895.9 ± 128.5 | 2831.9 ± 33.0 | 2436.3 ± 93.1 | 1.02 ± 0.05 | **1.19** ± 0.07 | 1.01 | 1.01 | 1.12 | 2.9e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| HRR_D_D_SAMECENTER | 3921.8 ± 33.6 | 3901.9 ± 101.2 | 3125.8 ± 168.3 | 1.01 ± 0.03 | **1.25** ± 0.07 | 1.04 | 1.04 | 1.07 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| HRR_F_P_SAMECENTER | 3861.2 ± 31.5 | 3664.6 ± 87.3 | 3395.1 ± 79.9 | 1.05 ± 0.03 | **1.14** ± 0.03 | 1.04 | 1.04 | 1.07 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| HRR_P_F_SAMECENTER | 3839.4 ± 40.6 | 3739.3 ± 32.5 | 3457.2 ± 86.0 | 1.03 ± 0.01 | **1.11** ± 0.03 | 1.03 | 1.03 | 1.08 | 2.3e-16 / 3.9e-16 | 2.3e-16 / 3.9e-16 |
| HRR_D_F_SAMECENTER | 5599.2 ± 46.7 | 5676.8 ± 64.2 | 5025.5 ± 81.3 | 0.99 ± 0.01 | **1.11** ± 0.02 | 1.02 | 1.02 | 1.15 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_F_D_SAMECENTER | 5528.1 ± 171.1 | 5549.6 ± 75.4 | 5157.7 ± 319.6 | 1.00 ± 0.03 | **1.07** ± 0.07 | 1.02 | 1.01 | 1.17 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_G_P_SAMECENTER | 5188.5 ± 92.7 | 5253.3 ± 83.1 | 4483.6 ± 65.1 | 0.99 ± 0.02 | **1.16** ± 0.03 | 1.01 | 1.01 | 1.17 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_P_G_SAMECENTER | 5297.8 ± 81.6 | 5306.0 ± 43.0 | 4718.3 ± 139.8 | 1.00 ± 0.02 | **1.12** ± 0.04 | 1.02 | 1.02 | 1.17 | 1.7e-16 / 2.7e-16 | 1.7e-16 / 2.7e-16 |
| HRR_D_G_SAMECENTER | 10510.1 ± 594.8 | 9826.2 ± 383.3 | 7898.0 ± 300.0 | 1.07 ± 0.07 | **1.33** ± 0.09 | 1.13 | 1.31 | 1.34 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_F_F_SAMECENTER | 10609.6 ± 425.8 | 9582.3 ± 79.4 | 7963.6 ± 157.7 | 1.11 ± 0.05 | **1.33** ± 0.06 | 1.05 | 1.25 | 1.33 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_G_D_SAMECENTER | 9469.0 ± 462.8 | 9663.0 ± 457.6 | 7760.7 ± 118.1 | 0.98 ± 0.07 | **1.22** ± 0.06 | 1.02 | 1.10 | 1.22 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_H_P_SAMECENTER | 9249.4 ± 298.2 | 8483.2 ± 46.6 | 6733.1 ± 148.9 | 1.09 ± 0.04 | **1.37** ± 0.05 | 1.06 | 1.23 | 1.37 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_P_H_SAMECENTER | 8870.2 ± 105.7 | 8841.3 ± 246.7 | 6486.3 ± 351.4 | 1.00 ± 0.03 | **1.37** ± 0.08 | 0.99 | 1.24 | 1.29 | 1.3e-16 / 4.4e-16 | 1.3e-16 / 4.4e-16 |
| HRR_D_H_SAMECENTER | 18046.9 ± 503.6 | 17846.8 ± 187.2 | 12015.0 ± 162.1 | 1.01 ± 0.03 | **1.50** ± 0.05 | 0.99 | 1.25 | 1.48 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_F_G_SAMECENTER | 18554.4 ± 2564.4 | 17821.6 ± 1578.6 | 12903.4 ± 108.9 | 1.04 ± 0.17 | **1.44** ± 0.20 | 0.96 | 1.13 | 1.43 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_G_F_SAMECENTER | 18502.4 ± 2144.7 | 18950.3 ± 1338.9 | 13020.4 ± 162.0 | 0.98 ± 0.13 | **1.42** ± 0.17 | 1.01 | 1.16 | 1.40 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_H_D_SAMECENTER | 19685.0 ± 300.4 | 17778.1 ± 349.8 | 12032.5 ± 197.1 | 1.11 ± 0.03 | **1.64** ± 0.04 | 1.09 | 1.33 | 1.65 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_I_P_SAMECENTER | 15940.0 ± 387.7 | 16873.9 ± 927.3 | 10401.7 ± 252.0 | 0.94 ± 0.06 | **1.53** ± 0.05 | 1.01 | 1.17 | 1.55 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_P_I_SAMECENTER | 16098.9 ± 1466.9 | 15119.9 ± 522.5 | 10492.0 ± 338.7 | 1.06 ± 0.10 | **1.53** ± 0.15 | 1.10 | 1.24 | 1.49 | 2.2e-16 / 3.6e-16 | 2.2e-16 / 3.6e-16 |
| HRR_D_I_SAMECENTER | 30185.2 ± 3152.2 | 30835.8 ± 3109.1 | 18605.0 ± 226.8 | 0.98 ± 0.14 | **1.62** ± 0.17 | 1.29 | 1.31 | 1.65 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_F_H_SAMECENTER | 35526.2 ± 2315.8 | 35065.3 ± 1700.6 | 21039.8 ± 572.4 | 1.01 ± 0.08 | **1.69** ± 0.12 | 1.24 | 1.44 | 1.70 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_G_G_SAMECENTER | 37358.5 ± 3415.1 | 37133.1 ± 2810.9 | 21248.5 ± 546.4 | 1.01 ± 0.12 | **1.76** ± 0.17 | 1.22 | 1.45 | 1.73 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_H_F_SAMECENTER | 34643.5 ± 1947.0 | 32448.3 ± 3478.6 | 20879.1 ± 472.2 | 1.07 ± 0.13 | **1.66** ± 0.10 | 1.29 | 1.47 | 1.67 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_I_D_SAMECENTER | 35387.2 ± 1227.0 | 34510.5 ± 239.5 | 18679.4 ± 214.8 | 1.03 ± 0.04 | **1.89** ± 0.07 | 1.33 | 1.53 | 1.90 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_J_P_SAMECENTER | 30685.8 ± 929.5 | 28588.6 ± 1338.8 | 15792.7 ± 500.6 | 1.07 ± 0.06 | **1.94** ± 0.09 | 1.36 | 1.53 | 1.93 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |
| HRR_P_J_SAMECENTER | 31828.1 ± 2135.8 | 30740.0 ± 1346.2 | 16088.9 ± 344.1 | 1.04 ± 0.08 | **1.98** ± 0.14 | 1.64 | 1.51 | 2.00 | 2.8e-16 / 5.2e-16 | 2.5e-16 / 4.7e-16 |

#### clang 22.1.8, float, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 5.0 ± 0.3 | 5.1 ± 0.3 | 4.9 ± 0.2 | 0.99 ± 0.08 | **1.03** ± 0.07 | 0.97 | 1.01 | 1.01 | 0.0e+00 / 0.0e+00 | 0.0e+00 / 0.0e+00 |
| VRR_P_S | 26.4 ± 1.9 | 22.9 ± 1.4 | 22.9 ± 1.2 | 1.15 ± 0.11 | **1.15** ± 0.10 | 1.18 | 1.18 | 1.08 | 4.3e-08 / 2.0e-08 | 4.3e-08 / 2.0e-08 |
| VRR_S_P | 26.5 ± 2.4 | 24.0 ± 1.8 | 24.3 ± 1.9 | 1.10 ± 0.13 | **1.09** ± 0.13 | 1.09 | 1.10 | 1.03 | 4.7e-08 / 7.9e-08 | 4.7e-08 / 7.9e-08 |
| VRR_D_S | 34.2 ± 1.6 | 35.7 ± 5.2 | 31.7 ± 2.1 | 0.96 ± 0.15 | **1.08** ± 0.09 | 1.07 | 1.07 | 0.93 | 8.6e-08 / 4.5e-08 | 8.6e-08 / 4.5e-08 |
| VRR_P_P | 54.4 ± 1.5 | 40.1 ± 1.4 | 44.1 ± 5.8 | 1.36 ± 0.06 | **1.23** ± 0.17 | 1.32 | 1.34 | 0.88 | 5.2e-08 / 8.0e-08 | 5.5e-08 / 8.0e-08 |
| VRR_S_D | 33.1 ± 1.4 | 33.3 ± 3.4 | 30.7 ± 2.3 | 1.00 ± 0.11 | **1.08** ± 0.09 | 1.09 | 1.11 | 0.93 | 6.3e-08 / 9.1e-08 | 6.3e-08 / 9.1e-08 |
| VRR_D_P | 193.1 ± 10.7 | 100.5 ± 4.7 | 93.0 ± 3.8 | 1.92 ± 0.14 | **2.08** ± 0.14 | 2.15 | 2.16 | 1.77 | 8.3e-08 / 8.8e-08 | 6.5e-08 / 8.4e-08 |
| VRR_F_S | 76.7 ± 2.9 | 74.1 ± 0.9 | 64.4 ± 0.9 | 1.04 ± 0.04 | **1.19** ± 0.05 | 1.15 | 1.15 | 1.13 | 6.6e-08 / 4.9e-08 | 6.6e-08 / 4.9e-08 |
| VRR_P_D | 158.2 ± 24.3 | 106.8 ± 16.5 | 101.9 ± 7.6 | 1.48 ± 0.32 | **1.55** ± 0.27 | 1.38 | 1.39 | 1.47 | 6.9e-08 / 1.8e-07 | 7.5e-08 / 1.6e-07 |
| VRR_S_F | 75.9 ± 2.4 | 75.0 ± 3.1 | 64.5 ± 2.2 | 1.01 ± 0.05 | **1.18** ± 0.05 | 1.17 | 1.17 | 1.08 | 9.3e-08 / 1.8e-07 | 9.3e-08 / 1.8e-07 |
| VRR_D_D | 748.4 ± 42.4 | 300.5 ± 3.1 | 248.0 ± 19.6 | 2.49 ± 0.14 | **3.02** ± 0.29 | 2.65 | 3.31 | 3.05 | 1.0e-07 / 1.6e-07 | 8.4e-08 / 1.3e-07 |
| VRR_F_P | 578.5 ± 7.4 | 214.0 ± 0.8 | 176.3 ± 1.9 | 2.70 ± 0.04 | **3.28** ± 0.05 | 3.16 | 3.32 | 3.27 | 1.1e-07 / 8.5e-08 | 7.6e-08 / 7.3e-08 |
| VRR_G_S | 166.4 ± 2.2 | 157.2 ± 0.6 | 130.0 ± 0.3 | 1.06 ± 0.01 | **1.28** ± 0.02 | 1.30 | 1.30 | 1.29 | 5.7e-08 / 6.2e-08 | 5.7e-08 / 4.3e-08 |
| VRR_P_F | 521.7 ± 32.6 | 265.5 ± 11.8 | 251.1 ± 14.2 | 1.97 ± 0.15 | **2.08** ± 0.17 | 2.11 | 2.11 | 2.12 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 2.6e-07 |
| VRR_S_G | 176.2 ± 6.7 | 159.8 ± 0.4 | 131.8 ± 3.1 | 1.10 ± 0.04 | **1.34** ± 0.06 | 1.35 | 1.35 | 1.34 | 9.6e-08 / 3.0e-07 | 1.1e-07 / 3.0e-07 |
| VRR_D_F | 1663.7 ± 91.5 | 929.2 ± 4.3 | 796.9 ± 39.6 | 1.79 ± 0.10 | **2.09** ± 0.15 | 2.14 | 2.09 | 2.08 | 9.6e-08 / 1.8e-07 | 1.3e-07 / 2.3e-07 |
| VRR_F_D | 1880.0 ± 186.5 | 827.5 ± 88.4 | 541.0 ± 112.4 | 2.27 ± 0.33 | **3.48** ± 0.80 | 2.72 | 3.84 | 3.45 | 8.4e-08 / 1.4e-07 | 1.1e-07 / 1.5e-07 |
| VRR_G_P | 1272.4 ± 46.4 | 546.6 ± 48.0 | 320.6 ± 2.9 | 2.33 ± 0.22 | **3.97** ± 0.15 | 3.27 | 3.90 | 3.94 | 8.0e-08 / 7.8e-08 | 8.2e-08 / 6.3e-08 |
| VRR_H_S | 329.5 ± 12.0 | 303.9 ± 4.6 | 240.0 ± 0.5 | 1.08 ± 0.04 | **1.37** ± 0.05 | 1.37 | 1.37 | 1.39 | 5.7e-08 / 4.3e-08 | 7.1e-08 / 5.2e-08 |
| VRR_P_G | 894.0 ± 67.8 | 523.9 ± 57.1 | 412.2 ± 55.6 | 1.71 ± 0.23 | **2.17** ± 0.34 | 1.99 | 2.06 | 2.17 | 1.1e-07 / 2.5e-07 | 1.3e-07 / 2.3e-07 |
| VRR_S_H | 364.1 ± 21.1 | 301.4 ± 0.8 | 242.7 ± 2.1 | 1.21 ± 0.07 | **1.50** ± 0.09 | 1.51 | 1.51 | 1.52 | 1.2e-07 / 2.9e-07 | 1.2e-07 / 2.9e-07 |
| VRR_D_G | 2706.9 ± 151.7 | 1783.9 ± 88.8 | 1619.0 ± 18.3 | 1.52 ± 0.11 | **1.67** ± 0.10 | 1.55 | 1.66 | 1.68 | 1.3e-07 / 2.9e-07 | 6.8e-08 / 3.3e-07 |
| VRR_F_F | 3960.0 ± 21.2 | 2501.8 ± 36.1 | 1390.7 ± 4.3 | 1.58 ± 0.02 | **2.85** ± 0.02 | 2.30 | 2.97 | 2.86 | 1.7e-07 / 1.9e-07 | 1.0e-07 / 1.6e-07 |
| VRR_G_D | 3711.8 ± 203.1 | 1598.6 ± 138.1 | 1042.7 ± 15.6 | 2.32 ± 0.24 | **3.56** ± 0.20 | 2.75 | 3.49 | 3.55 | 7.9e-08 / 1.1e-07 | 9.0e-08 / 9.8e-08 |
| VRR_H_P | 2556.4 ± 164.3 | 1064.2 ± 72.2 | 668.7 ± 52.9 | 2.40 ± 0.22 | **3.82** ± 0.39 | 2.96 | 3.83 | 3.81 | 8.5e-08 / 9.0e-08 | 9.0e-08 / 8.8e-08 |
| VRR_I_S | 634.3 ± 12.6 | 552.9 ± 9.1 | 383.6 ± 5.6 | 1.15 ± 0.03 | **1.65** ± 0.04 | 1.66 | 1.69 | 1.66 | 1.1e-07 / 4.3e-08 | 1.1e-07 / 5.7e-08 |
| VRR_P_H | 1669.1 ± 94.3 | 902.0 ± 60.9 | 814.2 ± 107.8 | 1.85 ± 0.16 | **2.05** ± 0.29 | 1.96 | 2.00 | 2.08 | 1.1e-07 / 2.7e-07 | 8.1e-08 / 3.0e-07 |
| VRR_S_I | 611.3 ± 8.4 | 537.7 ± 7.2 | 388.4 ± 12.4 | 1.14 ± 0.02 | **1.57** ± 0.05 | 1.61 | 1.56 | 1.58 | 1.2e-07 / 3.4e-07 | 6.3e-08 / 3.4e-07 |
| VRR_D_H | 5776.3 ± 22.0 | 3157.9 ± 248.2 | 2559.3 ± 248.3 | 1.83 ± 0.14 | **2.26** ± 0.22 | 1.88 | 2.31 | 2.26 | 1.3e-07 / 2.9e-07 | 1.6e-07 / 3.3e-07 |
| VRR_F_G | 7905.0 ± 32.2 | 5384.4 ± 362.0 | 2398.3 ± 141.4 | 1.47 ± 0.10 | **3.30** ± 0.19 | 2.46 | 3.36 | 3.30 | 1.5e-07 / 2.1e-07 | 1.7e-07 / 2.6e-07 |
| VRR_G_F | 8721.4 ± 103.1 | 4186.7 ± 195.2 | 1951.0 ± 99.8 | 2.08 ± 0.10 | **4.47** ± 0.23 | 2.80 | 4.68 | 4.45 | 1.4e-07 / 1.9e-07 | 2.1e-07 / 1.4e-07 |
| VRR_H_D | 7797.5 ± 70.5 | 2873.9 ± 27.6 | 1599.7 ± 1.9 | 2.71 ± 0.04 | **4.87** ± 0.04 | 3.31 | 4.84 | 4.88 | 1.2e-07 / 1.3e-07 | 1.4e-07 / 1.1e-07 |
| VRR_I_P | 4947.8 ± 23.9 | 1663.9 ± 53.4 | 1002.8 ± 124.0 | 2.97 ± 0.10 | **4.93** ± 0.61 | 3.80 | 5.23 | 4.96 | 1.1e-07 / 9.6e-08 | 1.0e-07 / 7.8e-08 |
| VRR_J_S | 1083.4 ± 82.4 | 924.6 ± 32.7 | 587.8 ± 3.0 | 1.17 ± 0.10 | **1.84** ± 0.14 | 1.59 | 1.86 | 1.85 | 7.8e-08 / 9.4e-08 | 1.1e-07 / 6.7e-08 |
| VRR_P_I | 2734.3 ± 80.7 | 1547.4 ± 95.7 | 1186.9 ± 97.2 | 1.77 ± 0.12 | **2.30** ± 0.20 | 2.05 | 2.27 | 2.29 | 1.2e-07 / 2.7e-07 | 1.0e-07 / 2.5e-07 |
| VRR_S_J | 1137.8 ± 59.7 | 933.6 ± 10.5 | 602.9 ± 14.8 | 1.22 ± 0.07 | **1.89** ± 0.11 | 1.77 | 1.90 | 1.89 | 1.4e-07 / 3.2e-07 | 1.1e-07 / 3.2e-07 |
| VRR_D_I | 9304.9 ± 23.3 | 4863.1 ± 31.1 | 3621.4 ± 104.9 | 1.91 ± 0.01 | **2.57** ± 0.07 | 1.98 | 2.59 | 2.57 | 9.3e-08 / 3.0e-07 | 1.5e-07 / 3.6e-07 |
| VRR_F_H | 13314.1 ± 58.0 | 8546.9 ± 115.5 | 4706.1 ± 128.5 | 1.56 ± 0.02 | **2.83** ± 0.08 | 2.20 | 3.04 | 2.82 | 1.5e-07 / 2.9e-07 | 1.0e-07 / 3.9e-07 |
| VRR_G_G | 16176.5 ± 37.9 | 9959.4 ± 290.0 | 3622.7 ± 93.1 | 1.62 ± 0.05 | **4.47** ± 0.12 | 2.96 | 4.46 | 4.46 | 8.7e-08 / 1.9e-07 | 9.3e-08 / 3.1e-07 |
| VRR_H_F | 16590.0 ± 134.7 | 10100.2 ± 6512.6 | 2970.7 ± 49.5 | 1.64 ± 1.06 | **5.58** ± 0.10 | 3.67 | 5.62 | 5.58 | 1.0e-07 / 2.3e-07 | 8.4e-08 / 2.2e-07 |
| VRR_I_D | 13633.5 ± 36.3 | 4348.5 ± 103.1 | 2253.4 ± 86.2 | 3.14 ± 0.07 | **6.05** ± 0.23 | 3.93 | 5.98 | 5.99 | 1.4e-07 / 1.8e-07 | 8.4e-08 / 1.5e-07 |
| VRR_J_P | 7785.1 ± 56.1 | 2510.6 ± 138.6 | 1463.0 ± 48.1 | 3.10 ± 0.17 | **5.32** ± 0.18 | 3.63 | 5.37 | 5.30 | 7.2e-08 / 1.1e-07 | 1.0e-07 / 1.1e-07 |
| VRR_K_S | 1901.2 ± 108.0 | 1526.9 ± 41.0 | 887.7 ± 12.3 | 1.25 ± 0.08 | **2.14** ± 0.13 | 1.90 | 2.20 | 2.14 | 5.5e-08 / 1.3e-07 | 9.3e-08 / 5.2e-08 |
| VRR_P_J | 5260.1 ± 143.8 | 2535.5 ± 161.9 | 1858.5 ± 55.0 | 2.07 ± 0.14 | **2.83** ± 0.11 | 2.45 | 2.69 | 2.83 | 6.1e-08 / 3.5e-07 | 1.2e-07 / 3.5e-07 |
| VRR_S_K | 1860.1 ± 26.8 | 1656.8 ± 22.7 | 868.0 ± 18.1 | 1.12 ± 0.02 | **2.14** ± 0.05 | 1.89 | 2.19 | 2.12 | 7.6e-08 / 3.7e-07 | 1.3e-07 / 3.7e-07 |
| VRR_S_S_SAMECENTER | 4.4 ± 0.9 | 4.3 ± 0.6 | 3.9 ± 0.3 | 1.02 ± 0.25 | **1.13** ± 0.25 | 1.06 | 1.13 | 1.11 | 0.0e+00 / 0.0e+00 | 0.0e+00 / 0.0e+00 |
| VRR_P_S_SAMECENTER | 20.4 ± 1.3 | 20.9 ± 1.3 | 20.6 ± 1.2 | 0.98 ± 0.09 | **0.99** ± 0.09 | 0.95 | 0.94 | 0.96 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_S_P_SAMECENTER | 21.7 ± 2.4 | 22.9 ± 4.0 | 21.6 ± 1.7 | 0.95 ± 0.20 | **1.01** ± 0.14 | 1.02 | 1.02 | 1.03 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_D_S_SAMECENTER | 33.9 ± 1.7 | 35.0 ± 0.5 | 33.0 ± 2.4 | 0.97 ± 0.05 | **1.03** ± 0.09 | 1.03 | 1.02 | 0.99 | 4.8e-08 / 6.5e-08 | 4.8e-08 / 6.5e-08 |
| VRR_P_P_SAMECENTER | 44.0 ± 1.5 | 39.4 ± 1.7 | 39.3 ± 0.7 | 1.12 ± 0.06 | **1.12** ± 0.04 | 1.19 | 1.18 | 0.82 | 4.8e-08 / 6.5e-08 | 4.8e-08 / 6.5e-08 |
| VRR_S_D_SAMECENTER | 33.6 ± 2.7 | 35.5 ± 4.4 | 31.9 ± 2.9 | 0.95 ± 0.14 | **1.05** ± 0.13 | 1.06 | 1.05 | 1.02 | 4.8e-08 / 6.5e-08 | 4.8e-08 / 6.5e-08 |
| VRR_D_P_SAMECENTER | 52.2 ± 0.4 | 64.3 ± 5.5 | 54.6 ± 1.3 | 0.81 ± 0.07 | **0.96** ± 0.02 | 1.02 | 1.01 | 0.57 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| VRR_F_S_SAMECENTER | 65.0 ± 2.9 | 62.2 ± 3.0 | 61.3 ± 3.2 | 1.04 ± 0.07 | **1.06** ± 0.07 | 1.07 | 1.08 | 1.02 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| VRR_P_D_SAMECENTER | 51.8 ± 1.8 | 51.5 ± 1.0 | 55.3 ± 2.7 | 1.01 ± 0.04 | **0.94** ± 0.06 | 1.02 | 1.02 | 0.66 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| VRR_S_F_SAMECENTER | 64.0 ± 3.1 | 59.8 ± 2.2 | 60.9 ± 1.3 | 1.07 ± 0.07 | **1.05** ± 0.06 | 1.10 | 1.06 | 1.01 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| VRR_D_D_SAMECENTER | 106.6 ± 4.0 | 97.4 ± 1.4 | 98.5 ± 1.4 | 1.09 ± 0.04 | **1.08** ± 0.04 | 1.07 | 1.06 | 0.96 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_F_P_SAMECENTER | 97.2 ± 4.2 | 86.7 ± 2.2 | 88.3 ± 2.9 | 1.12 ± 0.06 | **1.10** ± 0.06 | 1.16 | 1.15 | 0.86 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_G_S_SAMECENTER | 64.9 ± 2.0 | 75.4 ± 16.9 | 62.6 ± 4.6 | 0.86 ± 0.19 | **1.04** ± 0.08 | 1.00 | 0.92 | 0.64 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_P_F_SAMECENTER | 89.7 ± 2.4 | 84.6 ± 1.7 | 83.6 ± 0.6 | 1.06 ± 0.04 | **1.07** ± 0.03 | 1.09 | 1.08 | 0.83 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_S_G_SAMECENTER | 62.8 ± 1.2 | 67.9 ± 16.3 | 61.2 ± 5.7 | 0.92 ± 0.22 | **1.03** ± 0.10 | 1.00 | 0.97 | 0.62 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_D_F_SAMECENTER | 213.3 ± 3.8 | 194.3 ± 1.2 | 186.5 ± 2.8 | 1.10 ± 0.02 | **1.14** ± 0.03 | 1.09 | 1.17 | 1.16 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_F_D_SAMECENTER | 216.3 ± 1.7 | 193.3 ± 1.9 | 193.1 ± 13.2 | 1.12 ± 0.01 | **1.12** ± 0.08 | 1.07 | 1.13 | 1.11 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_G_P_SAMECENTER | 148.0 ± 6.7 | 136.5 ± 4.2 | 151.5 ± 27.8 | 1.08 ± 0.06 | **0.98** ± 0.18 | 1.07 | 0.95 | 0.97 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_H_S_SAMECENTER | 100.9 ± 5.5 | 105.5 ± 2.5 | 103.9 ± 1.1 | 0.96 ± 0.06 | **0.97** ± 0.05 | 1.04 | 1.03 | 0.79 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_P_G_SAMECENTER | 166.9 ± 18.3 | 146.6 ± 14.4 | 158.4 ± 23.5 | 1.14 ± 0.17 | **1.05** ± 0.19 | 1.03 | 1.03 | 1.06 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_S_H_SAMECENTER | 95.6 ± 6.0 | 102.2 ± 5.8 | 100.9 ± 7.3 | 0.93 ± 0.08 | **0.95** ± 0.09 | 1.00 | 1.01 | 0.75 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| VRR_D_G_SAMECENTER | 497.6 ± 38.4 | 455.2 ± 20.8 | 396.0 ± 44.6 | 1.09 ± 0.10 | **1.26** ± 0.17 | 1.11 | 1.19 | 1.26 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_F_F_SAMECENTER | 554.9 ± 59.4 | 533.9 ± 51.2 | 441.5 ± 21.8 | 1.04 ± 0.15 | **1.26** ± 0.15 | 1.09 | 1.25 | 1.26 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_G_D_SAMECENTER | 454.5 ± 12.7 | 442.9 ± 7.8 | 364.8 ± 6.9 | 1.03 ± 0.03 | **1.25** ± 0.04 | 1.01 | 1.26 | 1.24 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_H_P_SAMECENTER | 341.5 ± 4.7 | 311.9 ± 5.0 | 258.5 ± 19.6 | 1.09 ± 0.02 | **1.32** ± 0.10 | 1.11 | 1.39 | 1.33 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_I_S_SAMECENTER | 206.7 ± 18.2 | 178.6 ± 21.3 | 270.9 ± 9.3 | 1.16 ± 0.17 | **0.76** ± 0.07 | 1.11 | 0.76 | 0.76 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_P_H_SAMECENTER | 349.3 ± 5.7 | 303.7 ± 0.6 | 240.1 ± 9.7 | 1.15 ± 0.02 | **1.45** ± 0.06 | 1.07 | 1.45 | 1.44 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_S_I_SAMECENTER | 185.0 ± 14.0 | 162.0 ± 8.0 | 219.2 ± 50.5 | 1.14 ± 0.10 | **0.84** ± 0.20 | 1.17 | 0.86 | 0.84 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| VRR_D_H_SAMECENTER | 863.1 ± 11.5 | 880.1 ± 46.4 | 733.2 ± 21.9 | 0.98 ± 0.05 | **1.18** ± 0.04 | 1.06 | 1.17 | 1.18 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_F_G_SAMECENTER | 1002.6 ± 44.9 | 982.9 ± 20.2 | 884.0 ± 32.1 | 1.02 ± 0.05 | **1.13** ± 0.07 | 1.01 | 1.12 | 1.11 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_G_F_SAMECENTER | 974.1 ± 12.8 | 975.7 ± 34.9 | 897.5 ± 18.4 | 1.00 ± 0.04 | **1.09** ± 0.03 | 0.97 | 1.03 | 1.09 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_H_D_SAMECENTER | 825.3 ± 26.6 | 810.2 ± 19.1 | 807.2 ± 73.6 | 1.02 ± 0.04 | **1.02** ± 0.10 | 1.01 | 1.05 | 1.03 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_I_P_SAMECENTER | 559.7 ± 13.4 | 538.8 ± 30.9 | 519.3 ± 4.6 | 1.04 ± 0.06 | **1.08** ± 0.03 | 1.04 | 1.07 | 1.07 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_J_S_SAMECENTER | 405.7 ± 19.2 | 488.2 ± 17.4 | 375.3 ± 23.0 | 0.83 ± 0.05 | **1.08** ± 0.08 | 0.87 | 0.99 | 1.08 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| VRR_P_I_SAMECENTER | 646.7 ± 22.8 | 569.3 ± 50.5 | 543.6 ± 25.6 | 1.14 ± 0.11 | **1.19** ± 0.07 | 1.19 | 1.18 | 1.09 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 9.7e-08 |
| VRR_S_J_SAMECENTER | 445.4 ± 41.5 | 461.2 ± 62.9 | 347.9 ± 58.0 | 0.97 ± 0.16 | **1.28** ± 0.24 | 0.99 | 1.22 | 1.30 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| VRR_D_I_SAMECENTER | 1476.8 ± 21.2 | 1474.6 ± 39.8 | 1467.6 ± 53.8 | 1.00 ± 0.03 | **1.01** ± 0.04 | 1.00 | 1.07 | 1.00 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_F_H_SAMECENTER | 1671.4 ± 70.5 | 1675.1 ± 39.6 | 1864.5 ± 88.1 | 1.00 ± 0.05 | **0.90** ± 0.06 | 0.99 | 0.86 | 0.90 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_G_G_SAMECENTER | 1745.8 ± 63.2 | 1760.8 ± 26.1 | 1738.5 ± 18.9 | 0.99 ± 0.04 | **1.00** ± 0.04 | 0.97 | 1.01 | 1.00 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_H_F_SAMECENTER | 1633.9 ± 81.4 | 1613.3 ± 77.8 | 1657.2 ± 31.3 | 1.01 ± 0.07 | **0.99** ± 0.05 | 1.01 | 1.02 | 0.99 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_I_D_SAMECENTER | 1429.1 ± 45.1 | 1443.0 ± 52.6 | 1434.9 ± 102.5 | 0.99 ± 0.05 | **1.00** ± 0.08 | 0.95 | 0.99 | 1.00 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_J_P_SAMECENTER | 1144.4 ± 27.8 | 1038.0 ± 29.6 | 1008.5 ± 31.3 | 1.10 ± 0.04 | **1.13** ± 0.04 | 1.10 | 1.11 | 1.14 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_K_S_SAMECENTER | 924.1 ± 59.7 | 993.1 ± 23.0 | 382.5 ± 18.9 | 0.93 ± 0.06 | **2.42** ± 0.20 | 1.69 | 2.41 | 2.41 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| VRR_P_J_SAMECENTER | 1078.5 ± 96.3 | 1107.3 ± 48.5 | 1145.2 ± 10.2 | 0.97 ± 0.10 | **0.94** ± 0.08 | 0.95 | 0.99 | 0.94 | 7.7e-08 / 1.2e-07 | 8.1e-08 / 1.3e-07 |
| VRR_S_K_SAMECENTER | 893.3 ± 56.7 | 956.4 ± 62.0 | 403.5 ± 12.7 | 0.93 ± 0.08 | **2.21** ± 0.16 | 1.75 | 2.21 | 2.22 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_P_P | 89.9 ± 6.2 | 81.7 ± 6.2 | 68.6 ± 1.0 | 1.10 ± 0.11 | **1.31** ± 0.09 | 1.07 | 1.08 | 1.31 | 9.9e-08 / 5.6e-08 | 9.9e-08 / 5.6e-08 |
| HRR_D_P | 184.2 ± 11.2 | 180.2 ± 13.6 | 134.5 ± 4.5 | 1.02 ± 0.10 | **1.37** ± 0.10 | 1.11 | 1.12 | 1.35 | 7.3e-08 / 8.1e-08 | 7.3e-08 / 7.8e-08 |
| HRR_P_D | 155.2 ± 0.8 | 149.9 ± 0.5 | 129.5 ± 1.2 | 1.03 ± 0.01 | **1.20** ± 0.01 | 1.06 | 1.06 | 1.15 | 7.6e-08 / 6.1e-07 | 1.1e-07 / 4.0e-07 |
| HRR_D_D | 570.3 ± 13.5 | 341.6 ± 2.8 | 297.4 ± 27.3 | 1.67 ± 0.04 | **1.92** ± 0.18 | 1.78 | 1.67 | 1.96 | 7.4e-08 / 1.4e-07 | 8.4e-08 / 1.3e-07 |
| HRR_F_P | 498.7 ± 46.1 | 347.7 ± 15.4 | 241.4 ± 3.4 | 1.43 ± 0.15 | **2.07** ± 0.19 | 1.60 | 1.61 | 2.16 | 6.9e-08 / 6.6e-08 | 7.6e-08 / 5.9e-08 |
| HRR_P_F | 471.2 ± 11.1 | 312.6 ± 5.6 | 250.4 ± 14.7 | 1.51 ± 0.04 | **1.88** ± 0.12 | 1.72 | 1.72 | 1.94 | 1.5e-07 / 6.2e-07 | 1.2e-07 / 4.3e-07 |
| HRR_D_F | 1311.6 ± 60.8 | 956.2 ± 20.2 | 809.4 ± 19.0 | 1.37 ± 0.07 | **1.62** ± 0.08 | 1.58 | 1.40 | 1.59 | 1.3e-07 / 2.4e-06 | 1.3e-07 / 1.6e-06 |
| HRR_F_D | 1313.8 ± 158.7 | 890.3 ± 13.7 | 681.2 ± 9.9 | 1.48 ± 0.18 | **1.93** ± 0.23 | 1.71 | 1.55 | 1.95 | 1.4e-07 / 1.0e-07 | 2.4e-07 / 1.5e-07 |
| HRR_G_P | 877.8 ± 65.4 | 588.2 ± 5.0 | 417.4 ± 37.8 | 1.49 ± 0.11 | **2.10** ± 0.25 | 1.67 | 1.51 | 2.10 | 9.3e-08 / 7.3e-08 | 9.3e-08 / 6.3e-08 |
| HRR_P_G | 881.5 ± 55.1 | 569.5 ± 17.1 | 423.5 ± 15.4 | 1.55 ± 0.11 | **2.08** ± 0.15 | 1.81 | 1.65 | 2.09 | 1.3e-07 / 7.8e-07 | 1.3e-07 / 5.4e-07 |
| HRR_D_G | 2334.1 ± 197.3 | 1943.3 ± 167.3 | 1271.2 ± 10.5 | 1.20 ± 0.14 | **1.84** ± 0.16 | 1.41 | 1.33 | 1.84 | 1.5e-07 / 2.9e-06 | 9.0e-08 / 1.9e-06 |
| HRR_F_F | 2472.2 ± 109.8 | 2209.4 ± 4.7 | 1802.2 ± 53.3 | 1.12 ± 0.05 | **1.37** ± 0.07 | 1.15 | 1.16 | 1.37 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_G_D | 2177.8 ± 33.4 | 1617.2 ± 37.8 | 1108.8 ± 25.5 | 1.35 ± 0.04 | **1.96** ± 0.05 | 1.65 | 1.45 | 1.99 | 8.3e-08 / 1.4e-07 | 9.0e-08 / 9.8e-08 |
| HRR_H_P | 1630.9 ± 79.0 | 1220.0 ± 142.5 | 771.9 ± 15.3 | 1.34 ± 0.17 | **2.11** ± 0.11 | 1.76 | 1.69 | 2.11 | 8.0e-08 / 1.1e-07 | 9.0e-08 / 6.9e-08 |
| HRR_P_H | 1907.8 ± 673.6 | 1169.8 ± 62.4 | 734.5 ± 14.5 | 1.63 ± 0.58 | **2.60** ± 0.92 | 2.21 | 2.13 | 2.57 | 1.8e-07 / 6.0e-07 | 8.1e-08 / 4.0e-07 |
| HRR_D_H | 3847.9 ± 393.1 | 3367.4 ± 235.0 | 2144.7 ± 27.5 | 1.14 ± 0.14 | **1.79** ± 0.18 | 1.39 | 1.33 | 1.80 | 1.9e-07 / 2.5e-06 | 1.9e-07 / 1.9e-06 |
| HRR_F_G | 4703.5 ± 461.3 | 4189.8 ± 81.5 | 2668.3 ± 43.6 | 1.12 ± 0.11 | **1.76** ± 0.18 | 1.34 | 1.34 | 1.75 | 2.7e-07 / 8.1e-06 | 2.0e-07 / 7.6e-06 |
| HRR_G_F | 4242.6 ± 73.3 | 3529.0 ± 341.3 | 2999.4 ± 42.6 | 1.20 ± 0.12 | **1.41** ± 0.03 | 1.21 | 1.25 | 1.43 | 3.2e-07 / 2.0e-07 | 1.8e-07 / 1.4e-07 |
| HRR_H_D | 3392.7 ± 70.9 | 2767.7 ± 39.6 | 1880.0 ± 14.5 | 1.23 ± 0.03 | **1.80** ± 0.04 | 1.47 | 1.54 | 1.82 | 1.8e-07 / 1.6e-07 | 1.4e-07 / 1.1e-07 |
| HRR_I_P | 2563.7 ± 232.2 | 1995.8 ± 14.2 | 1103.6 ± 9.2 | 1.28 ± 0.12 | **2.32** ± 0.21 | 1.67 | 1.72 | 2.30 | 9.6e-08 / 6.6e-08 | 1.6e-07 / 7.8e-08 |
| HRR_P_I | 2420.4 ± 93.1 | 2091.2 ± 32.9 | 1369.5 ± 40.0 | 1.16 ± 0.05 | **1.77** ± 0.09 | 1.51 | 1.59 | 1.76 | 1.7e-07 / 5.5e-07 | 1.3e-07 / 4.2e-07 |
| HRR_D_I | 5971.0 ± 875.7 | 5212.0 ± 142.0 | 2977.0 ± 38.4 | 1.15 ± 0.17 | **2.01** ± 0.30 | 1.35 | 1.55 | 2.01 | 1.0e-07 / 1.9e-06 | 1.6e-07 / 1.3e-06 |
| HRR_F_H | 7583.2 ± 840.2 | 6359.8 ± 519.6 | 3540.1 ± 24.2 | 1.19 ± 0.16 | **2.14** ± 0.24 | 1.45 | 1.52 | 2.14 | 1.1e-07 / 6.9e-06 | 1.4e-07 / 7.0e-06 |
| HRR_G_G | 7509.9 ± 393.5 | 6330.4 ± 436.8 | 4000.5 ± 38.1 | 1.19 ± 0.10 | **1.88** ± 0.10 | 1.20 | 1.23 | 1.86 | 1.2e-07 / 3.1e-07 | 1.1e-07 / 3.1e-07 |
| HRR_H_F | 6273.6 ± 320.6 | 5950.6 ± 406.1 | 3515.7 ± 3.4 | 1.05 ± 0.09 | **1.78** ± 0.09 | 1.13 | 1.27 | 1.78 | 1.1e-07 / 2.2e-07 | 8.4e-08 / 2.2e-07 |
| HRR_I_D | 5193.3 ± 309.9 | 4292.0 ± 382.4 | 2699.3 ± 32.6 | 1.21 ± 0.13 | **1.92** ± 0.12 | 1.49 | 1.51 | 1.93 | 8.8e-08 / 1.5e-07 | 1.1e-07 / 1.5e-07 |
| HRR_J_P | 3791.1 ± 39.1 | 2983.6 ± 132.3 | 1741.4 ± 68.5 | 1.27 ± 0.06 | **2.18** ± 0.09 | 1.65 | 1.78 | 2.18 | 1.1e-07 / 9.0e-08 | 1.0e-07 / 7.1e-08 |
| HRR_P_J | 3455.3 ± 324.3 | 3234.9 ± 28.5 | 2081.0 ± 20.0 | 1.07 ± 0.10 | **1.66** ± 0.16 | 1.43 | 1.61 | 1.66 | 9.2e-08 / 4.6e-07 | 1.2e-07 / 4.2e-07 |
| HRR_P_P_SAMECENTER | 54.3 ± 0.6 | 53.5 ± 2.0 | 52.5 ± 0.4 | 1.02 ± 0.04 | **1.04** ± 0.01 | 1.06 | 1.07 | 1.02 | 4.8e-08 / 6.5e-08 | 4.8e-08 / 6.5e-08 |
| HRR_D_P_SAMECENTER | 136.7 ± 11.5 | 133.8 ± 19.7 | 121.7 ± 3.2 | 1.02 ± 0.17 | **1.12** ± 0.10 | 1.00 | 0.99 | 1.04 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| HRR_P_D_SAMECENTER | 131.3 ± 12.4 | 126.7 ± 7.6 | 118.9 ± 3.4 | 1.04 ± 0.12 | **1.10** ± 0.11 | 0.97 | 0.98 | 1.12 | 9.3e-08 / 5.9e-08 | 9.3e-08 / 5.9e-08 |
| HRR_D_D_SAMECENTER | 210.8 ± 6.0 | 222.7 ± 1.3 | 185.5 ± 37.8 | 0.95 ± 0.03 | **1.14** ± 0.23 | 1.14 | 1.15 | 1.14 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_F_P_SAMECENTER | 214.7 ± 34.3 | 207.6 ± 24.6 | 144.2 ± 2.4 | 1.03 ± 0.21 | **1.49** ± 0.24 | 1.08 | 1.06 | 1.39 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_P_F_SAMECENTER | 201.0 ± 14.6 | 197.0 ± 20.8 | 148.5 ± 0.5 | 1.02 ± 0.13 | **1.35** ± 0.10 | 1.05 | 1.03 | 1.31 | 7.5e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| HRR_D_F_SAMECENTER | 361.5 ± 20.6 | 352.8 ± 25.1 | 277.3 ± 1.5 | 1.02 ± 0.09 | **1.30** ± 0.07 | 1.14 | 1.14 | 1.30 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| HRR_F_D_SAMECENTER | 351.0 ± 6.6 | 346.4 ± 8.9 | 284.2 ± 7.2 | 1.01 ± 0.03 | **1.24** ± 0.04 | 1.12 | 1.13 | 1.23 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| HRR_G_P_SAMECENTER | 294.7 ± 12.0 | 294.7 ± 15.4 | 245.9 ± 27.0 | 1.00 ± 0.07 | **1.20** ± 0.14 | 1.09 | 1.08 | 1.17 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| HRR_P_G_SAMECENTER | 272.7 ± 11.2 | 277.1 ± 8.4 | 233.2 ± 7.8 | 0.98 ± 0.05 | **1.17** ± 0.06 | 1.05 | 1.04 | 1.15 | 8.9e-08 / 8.0e-08 | 8.9e-08 / 8.0e-08 |
| HRR_D_G_SAMECENTER | 607.1 ± 18.5 | 634.2 ± 29.1 | 560.6 ± 15.7 | 0.96 ± 0.05 | **1.08** ± 0.04 | 1.04 | 1.04 | 1.08 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_F_F_SAMECENTER | 646.0 ± 15.3 | 658.9 ± 17.9 | 630.4 ± 4.7 | 0.98 ± 0.04 | **1.02** ± 0.03 | 1.00 | 1.02 | 1.02 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_G_D_SAMECENTER | 653.3 ± 27.2 | 613.8 ± 9.4 | 563.4 ± 14.7 | 1.06 ± 0.05 | **1.16** ± 0.06 | 1.10 | 1.13 | 1.16 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_H_P_SAMECENTER | 467.9 ± 5.0 | 473.6 ± 13.5 | 396.7 ± 6.9 | 0.99 ± 0.03 | **1.18** ± 0.02 | 1.06 | 1.00 | 1.18 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_P_H_SAMECENTER | 456.3 ± 14.8 | 456.9 ± 28.1 | 417.4 ± 3.7 | 1.00 ± 0.07 | **1.09** ± 0.04 | 1.02 | 0.99 | 1.10 | 1.3e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_D_H_SAMECENTER | 971.6 ± 27.6 | 967.9 ± 100.4 | 936.9 ± 16.4 | 1.00 ± 0.11 | **1.04** ± 0.03 | 0.98 | 1.06 | 1.03 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_F_G_SAMECENTER | 1183.0 ± 68.0 | 1183.3 ± 68.9 | 1094.3 ± 18.8 | 1.00 ± 0.08 | **1.08** ± 0.06 | 1.04 | 1.11 | 1.08 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_G_F_SAMECENTER | 1185.8 ± 39.3 | 1220.8 ± 13.0 | 1090.7 ± 7.7 | 0.97 ± 0.03 | **1.09** ± 0.04 | 1.02 | 1.10 | 1.09 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_H_D_SAMECENTER | 1055.8 ± 67.6 | 1039.7 ± 69.0 | 937.7 ± 10.5 | 1.02 ± 0.09 | **1.13** ± 0.07 | 0.99 | 1.08 | 1.12 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_I_P_SAMECENTER | 883.8 ± 70.7 | 759.7 ± 15.2 | 660.5 ± 20.9 | 1.16 ± 0.10 | **1.34** ± 0.12 | 1.07 | 1.22 | 1.34 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_P_I_SAMECENTER | 927.3 ± 53.8 | 836.8 ± 34.2 | 668.9 ± 22.9 | 1.11 ± 0.08 | **1.39** ± 0.09 | 1.11 | 1.29 | 1.40 | 1.2e-07 / 9.2e-08 | 1.2e-07 / 5.1e-08 |
| HRR_D_I_SAMECENTER | 1804.5 ± 65.8 | 1898.0 ± 51.0 | 1335.5 ± 28.9 | 0.95 ± 0.04 | **1.35** ± 0.06 | 1.23 | 1.49 | 1.36 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_F_H_SAMECENTER | 2020.4 ± 156.7 | 1998.4 ± 118.5 | 1537.2 ± 16.3 | 1.01 ± 0.10 | **1.31** ± 0.10 | 1.21 | 1.43 | 1.32 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_G_G_SAMECENTER | 2127.0 ± 23.9 | 2121.7 ± 33.0 | 1598.8 ± 57.2 | 1.00 ± 0.02 | **1.33** ± 0.05 | 1.24 | 1.43 | 1.33 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_H_F_SAMECENTER | 2024.3 ± 142.5 | 2076.0 ± 17.4 | 1507.4 ± 40.8 | 0.98 ± 0.07 | **1.34** ± 0.10 | 1.20 | 1.43 | 1.34 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_I_D_SAMECENTER | 1770.1 ± 24.1 | 1828.1 ± 22.8 | 1285.6 ± 22.8 | 0.97 ± 0.02 | **1.38** ± 0.03 | 1.30 | 1.45 | 1.22 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_J_P_SAMECENTER | 1485.0 ± 37.6 | 1575.6 ± 45.3 | 933.7 ± 0.4 | 0.94 ± 0.04 | **1.59** ± 0.04 | 1.26 | 1.58 | 1.59 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |
| HRR_P_J_SAMECENTER | 1470.5 ± 36.1 | 1597.3 ± 32.6 | 954.1 ± 9.6 | 0.92 ± 0.03 | **1.54** ± 0.04 | 1.30 | 1.60 | 1.55 | 7.7e-08 / 1.2e-07 | 9.2e-08 / 1.7e-07 |

#### clang 22.1.8, float, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 10.5 ± 0.5 | 10.2 ± 0.5 | 10.1 ± 0.2 | 1.04 ± 0.07 | **1.04** ± 0.06 | 1.01 | 1.06 | 1.05 | 3.3e-08 / 3.9e-08 | 3.3e-08 / 3.9e-08 |
| VRR_P_S | 52.8 ± 5.1 | 46.9 ± 4.2 | 49.4 ± 4.3 | 1.13 ± 0.15 | **1.07** ± 0.14 | 1.08 | 1.08 | 1.01 | 6.0e-08 / 5.2e-08 | 5.1e-08 / 7.8e-08 |
| VRR_S_P | 57.9 ± 1.6 | 52.0 ± 0.1 | 51.9 ± 0.5 | 1.11 ± 0.03 | **1.12** ± 0.03 | 1.12 | 1.10 | 1.02 | 6.3e-08 / 5.7e-08 | 5.6e-08 / 7.4e-08 |
| VRR_D_S | 75.1 ± 7.2 | 73.4 ± 10.7 | 70.9 ± 7.8 | 1.02 ± 0.18 | **1.06** ± 0.15 | 1.14 | 1.06 | 0.95 | 1.1e-07 / 8.0e-08 | 7.4e-08 / 8.3e-08 |
| VRR_P_P | 105.0 ± 2.0 | 91.0 ± 3.1 | 97.8 ± 4.6 | 1.15 ± 0.04 | **1.07** ± 0.05 | 1.10 | 1.11 | 0.89 | 8.1e-08 / 1.1e-07 | 6.4e-08 / 9.7e-08 |
| VRR_S_D | 69.3 ± 6.2 | 74.2 ± 3.2 | 66.3 ± 6.8 | 0.93 ± 0.09 | **1.05** ± 0.14 | 1.04 | 1.06 | 0.93 | 9.2e-08 / 7.9e-08 | 9.2e-08 / 7.4e-08 |
| VRR_D_P | 376.6 ± 28.7 | 208.4 ± 3.9 | 192.2 ± 2.2 | 1.81 ± 0.14 | **1.96** ± 0.15 | 1.94 | 1.93 | 1.69 | 6.8e-08 / 1.1e-07 | 7.7e-08 / 1.3e-07 |
| VRR_F_S | 156.6 ± 5.9 | 153.9 ± 4.5 | 136.8 ± 5.7 | 1.02 ± 0.05 | **1.14** ± 0.06 | 1.14 | 1.06 | 1.10 | 1.3e-07 / 7.9e-08 | 1.2e-07 / 1.1e-07 |
| VRR_P_D | 284.9 ± 39.3 | 196.2 ± 1.6 | 198.7 ± 4.2 | 1.45 ± 0.20 | **1.43** ± 0.20 | 1.43 | 1.44 | 1.29 | 8.5e-08 / 1.8e-07 | 8.4e-08 / 1.5e-07 |
| VRR_S_F | 154.0 ± 10.2 | 157.1 ± 8.8 | 137.4 ± 7.5 | 0.98 ± 0.08 | **1.12** ± 0.10 | 1.13 | 1.13 | 1.07 | 1.0e-07 / 1.0e-07 | 1.0e-07 / 1.5e-07 |
| VRR_D_D | 1469.9 ± 75.0 | 770.2 ± 9.0 | 598.5 ± 28.6 | 1.91 ± 0.10 | **2.46** ± 0.17 | 2.44 | 2.62 | 2.47 | 8.2e-08 / 1.9e-07 | 8.3e-08 / 2.3e-07 |
| VRR_F_P | 1104.4 ± 44.0 | 460.5 ± 15.7 | 366.9 ± 3.3 | 2.40 ± 0.13 | **3.01** ± 0.12 | 2.77 | 3.04 | 3.05 | 8.2e-08 / 1.5e-07 | 9.3e-08 / 2.0e-07 |
| VRR_G_S | 346.5 ± 12.5 | 325.0 ± 5.6 | 258.8 ± 0.5 | 1.07 ± 0.04 | **1.34** ± 0.05 | 1.34 | 1.33 | 1.34 | 9.1e-08 / 1.2e-07 | 6.9e-08 / 1.4e-07 |
| VRR_P_F | 1055.2 ± 65.0 | 561.9 ± 24.4 | 542.1 ± 19.7 | 1.88 ± 0.14 | **1.95** ± 0.14 | 2.15 | 1.92 | 1.95 | 7.4e-08 / 1.2e-07 | 7.4e-08 / 1.6e-07 |
| VRR_S_G | 373.0 ± 7.5 | 334.2 ± 4.1 | 263.0 ± 2.3 | 1.12 ± 0.03 | **1.42** ± 0.03 | 1.40 | 1.42 | 1.45 | 7.7e-08 / 1.0e-07 | 7.8e-08 / 9.8e-08 |
| VRR_D_F | 3404.9 ± 192.3 | 2054.0 ± 39.2 | 1868.6 ± 83.1 | 1.66 ± 0.10 | **1.82** ± 0.13 | 1.95 | 1.96 | 1.82 | 1.1e-07 / 1.7e-07 | 8.0e-08 / 4.3e-07 |
| VRR_F_D | 3884.4 ± 385.3 | 1862.9 ± 123.3 | 1228.6 ± 113.1 | 2.09 ± 0.25 | **3.16** ± 0.43 | 2.83 | 3.41 | 3.16 | 1.4e-07 / 1.8e-07 | 1.4e-07 / 2.8e-07 |
| VRR_G_P | 2562.6 ± 165.2 | 1242.2 ± 40.6 | 683.7 ± 12.2 | 2.06 ± 0.15 | **3.75** ± 0.25 | 2.64 | 3.72 | 3.72 | 1.2e-07 / 1.5e-07 | 1.4e-07 / 1.4e-07 |
| VRR_H_S | 736.2 ± 69.7 | 638.3 ± 29.8 | 475.5 ± 14.5 | 1.15 ± 0.12 | **1.55** ± 0.15 | 1.58 | 1.57 | 1.54 | 1.0e-07 / 1.4e-07 | 8.0e-08 / 1.2e-07 |
| VRR_P_G | 1864.7 ± 116.9 | 1155.3 ± 117.5 | 882.6 ± 137.5 | 1.61 ± 0.19 | **2.11** ± 0.35 | 1.70 | 2.05 | 2.13 | 1.2e-07 / 1.4e-07 | 1.1e-07 / 1.8e-07 |
| VRR_S_H | 772.5 ± 27.1 | 611.6 ± 4.2 | 470.4 ± 6.8 | 1.26 ± 0.05 | **1.64** ± 0.06 | 1.65 | 1.65 | 1.57 | 8.6e-08 / 1.0e-07 | 8.6e-08 / 1.1e-07 |
| VRR_D_G | 5818.7 ± 225.3 | 4122.3 ± 433.2 | 3587.0 ± 76.3 | 1.41 ± 0.16 | **1.62** ± 0.07 | 1.50 | 1.56 | 1.62 | 1.7e-07 / 2.3e-07 | 8.7e-08 / 5.3e-07 |
| VRR_F_F | 8075.5 ± 84.8 | 5435.7 ± 21.9 | 3294.7 ± 55.3 | 1.49 ± 0.02 | **2.45** ± 0.05 | 2.38 | 2.49 | 2.46 | 9.9e-08 / 2.7e-07 | 9.4e-08 / 7.0e-07 |
| VRR_G_D | 7729.8 ± 271.3 | 3647.3 ± 129.5 | 2287.7 ± 110.6 | 2.12 ± 0.11 | **3.38** ± 0.20 | 3.02 | 3.22 | 3.39 | 1.1e-07 / 3.1e-07 | 9.5e-08 / 6.7e-07 |
| VRR_H_P | 5146.5 ± 381.9 | 2227.7 ± 79.4 | 1336.3 ± 72.0 | 2.31 ± 0.19 | **3.85** ± 0.35 | 2.70 | 3.85 | 3.86 | 9.3e-08 / 2.1e-07 | 1.3e-07 / 3.0e-07 |
| VRR_I_S | 1383.4 ± 22.4 | 1258.9 ± 65.2 | 771.1 ± 18.8 | 1.10 ± 0.06 | **1.79** ± 0.05 | 1.81 | 1.80 | 1.79 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.8e-07 |
| VRR_P_H | 3489.4 ± 177.5 | 1962.7 ± 125.3 | 1708.1 ± 188.7 | 1.78 ± 0.15 | **2.04** ± 0.25 | 1.87 | 1.98 | 2.05 | 1.2e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| VRR_S_I | 1334.5 ± 17.6 | 1185.6 ± 36.7 | 776.6 ± 18.0 | 1.13 ± 0.04 | **1.72** ± 0.05 | 1.69 | 1.74 | 1.73 | 1.2e-07 / 1.2e-07 | 1.4e-07 / 1.1e-07 |
| VRR_D_H | 11643.6 ± 107.6 | 6554.5 ± 344.2 | 5402.4 ± 483.8 | 1.78 ± 0.09 | **2.16** ± 0.19 | 1.83 | 2.18 | 2.08 | 7.8e-08 / 2.2e-07 | 8.3e-08 / 2.2e-07 |
| VRR_F_G | 16056.8 ± 194.8 | 11385.3 ± 376.4 | 5328.8 ± 76.4 | 1.41 ± 0.05 | **3.01** ± 0.06 | 2.44 | 3.18 | 2.99 | 9.5e-08 / 3.6e-07 | 1.9e-07 / 8.1e-07 |
| VRR_G_F | 17947.9 ± 608.2 | 9115.2 ± 294.0 | 4195.3 ± 267.5 | 1.97 ± 0.09 | **4.28** ± 0.31 | 2.95 | 4.44 | 4.27 | 7.4e-08 / 6.3e-07 | 1.2e-07 / 7.3e-07 |
| VRR_H_D | 16007.2 ± 344.6 | 6116.4 ± 258.6 | 3912.8 ± 524.2 | 2.62 ± 0.12 | **4.09** ± 0.56 | 3.91 | 4.49 | 4.44 | 9.8e-08 / 3.7e-07 | 1.0e-07 / 4.0e-07 |
| VRR_I_P | 10021.8 ± 44.7 | 3333.5 ± 100.8 | 1987.7 ± 153.2 | 3.01 ± 0.09 | **5.04** ± 0.39 | 3.63 | 5.19 | 5.07 | 1.2e-07 / 2.3e-07 | 9.3e-08 / 2.8e-07 |
| VRR_J_S | 2328.2 ± 103.5 | 2084.2 ± 33.2 | 1197.3 ± 18.9 | 1.12 ± 0.05 | **1.94** ± 0.09 | 1.61 | 1.94 | 1.94 | 1.1e-07 / 1.7e-07 | 1.1e-07 / 1.7e-07 |
| VRR_P_I | 5461.7 ± 477.9 | 3363.0 ± 96.8 | 2478.0 ± 180.5 | 1.62 ± 0.15 | **2.20** ± 0.25 | 1.90 | 2.19 | 2.20 | 8.1e-08 / 1.6e-07 | 8.0e-08 / 1.9e-07 |
| VRR_S_J | 2391.7 ± 48.7 | 2169.8 ± 98.4 | 1217.0 ± 23.3 | 1.10 ± 0.05 | **1.97** ± 0.05 | 1.65 | 1.96 | 1.96 | 9.5e-08 / 1.5e-07 | 7.2e-08 / 1.1e-07 |
| VRR_D_I | 18894.4 ± 49.0 | 9751.6 ± 200.1 | 7575.1 ± 265.2 | 1.94 ± 0.04 | **2.49** ± 0.09 | 1.93 | 2.59 | 1.79 | 1.5e-07 / 2.8e-07 | 1.4e-07 / 2.7e-07 |
| VRR_F_H | 26854.1 ± 240.0 | 17445.6 ± 132.2 | 9499.5 ± 146.4 | 1.54 ± 0.02 | **2.83** ± 0.05 | 2.28 | 2.94 | 2.83 | 1.4e-07 / 3.7e-07 | 1.4e-07 / 7.7e-07 |
| VRR_G_G | 33596.9 ± 1241.8 | 20767.3 ± 459.4 | 8072.4 ± 261.3 | 1.62 ± 0.07 | **4.16** ± 0.20 | 3.34 | 4.25 | 4.13 | 1.6e-07 / 5.5e-07 | 1.2e-07 / 8.9e-07 |
| VRR_H_F | 33700.4 ± 470.4 | 17698.4 ± 6191.7 | 6694.6 ± 16.6 | 1.90 ± 0.67 | **5.03** ± 0.07 | 3.76 | 5.10 | 4.98 | 1.1e-07 / 1.1e-06 | 1.5e-07 / 9.1e-07 |
| VRR_I_D | 27548.7 ± 5.7 | 9331.8 ± 414.2 | 4706.7 ± 33.1 | 2.95 ± 0.13 | **5.85** ± 0.04 | 4.66 | 5.59 | 5.84 | 1.1e-07 / 7.0e-07 | 1.7e-07 / 5.5e-07 |
| VRR_J_P | 15801.9 ± 178.5 | 5091.6 ± 213.6 | 3037.0 ± 85.4 | 3.10 ± 0.13 | **5.20** ± 0.16 | 3.60 | 5.17 | 5.20 | 8.5e-08 / 3.6e-07 | 1.4e-07 / 2.7e-07 |
| VRR_K_S | 3687.9 ± 128.1 | 3314.3 ± 186.8 | 1793.5 ± 4.2 | 1.11 ± 0.07 | **2.06** ± 0.07 | 1.75 | 2.08 | 2.05 | 1.7e-07 / 1.7e-07 | 9.5e-08 / 1.8e-07 |
| VRR_P_J | 10562.8 ± 129.2 | 5324.1 ± 280.5 | 3963.0 ± 159.8 | 1.98 ± 0.11 | **2.67** ± 0.11 | 2.35 | 2.66 | 2.74 | 1.0e-07 / 2.1e-07 | 1.7e-07 / 2.2e-07 |
| VRR_S_K | 3609.9 ± 100.1 | 3481.2 ± 88.8 | 1785.6 ± 11.8 | 1.04 ± 0.04 | **2.02** ± 0.06 | 1.73 | 2.08 | 2.02 | 1.4e-07 / 1.5e-07 | 1.4e-07 / 1.1e-07 |
| VRR_S_S_SAMECENTER | 9.8 ± 0.5 | 9.6 ± 0.4 | 9.5 ± 0.2 | 1.02 ± 0.07 | **1.04** ± 0.06 | 1.02 | 1.08 | 1.04 | 3.3e-08 / 3.9e-08 | 3.3e-08 / 3.9e-08 |
| VRR_P_S_SAMECENTER | 44.5 ± 4.4 | 44.5 ± 4.6 | 44.7 ± 4.7 | 1.00 ± 0.14 | **0.99** ± 0.14 | 1.00 | 1.01 | 1.00 | 3.9e-08 / 3.7e-08 | 3.9e-08 / 3.7e-08 |
| VRR_S_P_SAMECENTER | 44.2 ± 4.8 | 45.1 ± 5.7 | 45.2 ± 5.5 | 0.98 ± 0.16 | **0.98** ± 0.16 | 0.99 | 0.99 | 0.99 | 3.9e-08 / 3.7e-08 | 3.9e-08 / 3.7e-08 |
| VRR_D_S_SAMECENTER | 73.9 ± 5.8 | 75.5 ± 5.1 | 70.5 ± 6.4 | 0.98 ± 0.10 | **1.05** ± 0.13 | 1.06 | 1.05 | 1.03 | 5.8e-08 / 1.0e-07 | 5.8e-08 / 1.0e-07 |
| VRR_P_P_SAMECENTER | 84.2 ± 4.0 | 85.7 ± 7.6 | 86.6 ± 5.0 | 0.98 ± 0.10 | **0.97** ± 0.07 | 0.98 | 0.98 | 0.78 | 5.8e-08 / 1.0e-07 | 5.8e-08 / 1.0e-07 |
| VRR_S_D_SAMECENTER | 70.0 ± 7.8 | 71.8 ± 4.4 | 65.6 ± 8.3 | 0.97 ± 0.12 | **1.07** ± 0.18 | 1.07 | 1.05 | 1.03 | 5.8e-08 / 1.0e-07 | 5.8e-08 / 1.0e-07 |
| VRR_D_P_SAMECENTER | 138.0 ± 3.8 | 154.6 ± 9.9 | 154.9 ± 12.6 | 0.89 ± 0.06 | **0.89** ± 0.08 | 0.92 | 0.93 | 0.73 | 5.9e-08 / 9.0e-08 | 5.9e-08 / 9.0e-08 |
| VRR_F_S_SAMECENTER | 129.3 ± 5.4 | 128.1 ± 1.4 | 125.9 ± 0.8 | 1.01 ± 0.04 | **1.03** ± 0.04 | 1.03 | 1.03 | 1.01 | 6.3e-08 / 9.0e-08 | 6.3e-08 / 9.0e-08 |
| VRR_P_D_SAMECENTER | 131.0 ± 3.8 | 133.8 ± 6.3 | 132.1 ± 7.1 | 0.98 ± 0.05 | **0.99** ± 0.06 | 0.99 | 0.97 | 0.72 | 5.9e-08 / 9.0e-08 | 5.9e-08 / 9.0e-08 |
| VRR_S_F_SAMECENTER | 125.6 ± 7.5 | 125.3 ± 9.5 | 123.4 ± 6.1 | 1.00 ± 0.10 | **1.02** ± 0.08 | 1.02 | 1.03 | 1.01 | 6.3e-08 / 9.0e-08 | 6.3e-08 / 9.0e-08 |
| VRR_D_D_SAMECENTER | 283.8 ± 27.8 | 281.4 ± 25.6 | 286.1 ± 32.6 | 1.01 ± 0.13 | **0.99** ± 0.15 | 0.98 | 1.00 | 0.86 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_F_P_SAMECENTER | 233.6 ± 13.9 | 233.4 ± 11.2 | 236.3 ± 7.9 | 1.00 ± 0.08 | **0.99** ± 0.07 | 1.03 | 1.02 | 0.83 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_G_S_SAMECENTER | 141.3 ± 8.3 | 152.0 ± 25.8 | 139.8 ± 9.0 | 0.93 ± 0.17 | **1.01** ± 0.09 | 1.00 | 1.01 | 0.71 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_P_F_SAMECENTER | 232.8 ± 8.2 | 243.1 ± 7.0 | 242.1 ± 7.8 | 0.96 ± 0.04 | **0.96** ± 0.05 | 1.04 | 1.03 | 0.84 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_S_G_SAMECENTER | 134.4 ± 6.5 | 141.4 ± 21.9 | 132.1 ± 4.0 | 0.95 ± 0.15 | **1.02** ± 0.06 | 1.02 | 1.01 | 0.69 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| VRR_D_F_SAMECENTER | 530.5 ± 20.6 | 514.8 ± 17.1 | 534.8 ± 39.3 | 1.03 ± 0.05 | **0.99** ± 0.08 | 1.02 | 1.00 | 0.99 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_F_D_SAMECENTER | 509.5 ± 14.0 | 498.1 ± 27.4 | 519.6 ± 43.6 | 1.02 ± 0.06 | **0.98** ± 0.09 | 1.01 | 0.97 | 0.98 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_G_P_SAMECENTER | 372.9 ± 22.5 | 377.4 ± 23.6 | 408.3 ± 41.0 | 0.99 ± 0.09 | **0.91** ± 0.11 | 0.97 | 0.86 | 0.91 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_H_S_SAMECENTER | 237.6 ± 8.0 | 265.0 ± 11.6 | 257.7 ± 24.8 | 0.90 ± 0.05 | **0.92** ± 0.09 | 0.95 | 0.95 | 0.84 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_P_G_SAMECENTER | 380.2 ± 35.0 | 374.8 ± 32.3 | 387.4 ± 35.1 | 1.01 ± 0.13 | **0.98** ± 0.13 | 1.03 | 0.97 | 0.98 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_S_H_SAMECENTER | 213.9 ± 10.1 | 232.4 ± 4.4 | 226.6 ± 8.3 | 0.92 ± 0.05 | **0.94** ± 0.06 | 0.96 | 0.96 | 0.82 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| VRR_D_G_SAMECENTER | 1190.4 ± 77.2 | 1176.3 ± 85.8 | 952.3 ± 65.7 | 1.01 ± 0.10 | **1.25** ± 0.12 | 0.99 | 1.25 | 1.25 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_F_F_SAMECENTER | 1392.2 ± 81.7 | 1302.0 ± 34.3 | 1053.2 ± 28.2 | 1.07 ± 0.07 | **1.32** ± 0.09 | 1.09 | 1.31 | 1.32 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_G_D_SAMECENTER | 1102.1 ± 67.2 | 1145.8 ± 23.4 | 913.8 ± 9.7 | 0.96 ± 0.06 | **1.21** ± 0.07 | 0.97 | 1.19 | 1.21 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_H_P_SAMECENTER | 922.3 ± 47.1 | 889.0 ± 68.7 | 692.9 ± 70.6 | 1.04 ± 0.10 | **1.33** ± 0.15 | 1.02 | 1.33 | 1.33 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_I_S_SAMECENTER | 446.5 ± 25.0 | 436.3 ± 32.7 | 459.3 ± 30.5 | 1.02 ± 0.10 | **0.97** ± 0.08 | 1.02 | 0.99 | 0.96 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_P_H_SAMECENTER | 865.7 ± 17.6 | 825.9 ± 42.0 | 615.5 ± 23.8 | 1.05 ± 0.06 | **1.41** ± 0.06 | 0.95 | 1.40 | 1.40 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_S_I_SAMECENTER | 407.0 ± 13.1 | 413.7 ± 34.3 | 404.8 ± 48.4 | 0.98 ± 0.09 | **1.01** ± 0.12 | 1.02 | 1.02 | 0.99 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| VRR_D_H_SAMECENTER | 1962.6 ± 77.4 | 1975.4 ± 113.7 | 1782.4 ± 67.0 | 0.99 ± 0.07 | **1.10** ± 0.06 | 1.04 | 1.10 | 1.10 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_F_G_SAMECENTER | 2245.2 ± 108.7 | 2154.8 ± 20.6 | 2085.5 ± 74.1 | 1.04 ± 0.05 | **1.08** ± 0.06 | 1.03 | 1.07 | 1.07 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_G_F_SAMECENTER | 2206.8 ± 35.0 | 2193.2 ± 40.9 | 2099.3 ± 38.4 | 1.01 ± 0.02 | **1.05** ± 0.03 | 0.99 | 1.03 | 1.06 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_H_D_SAMECENTER | 1969.5 ± 39.7 | 1910.7 ± 44.2 | 1891.5 ± 133.4 | 1.03 ± 0.03 | **1.04** ± 0.08 | 1.02 | 1.02 | 1.04 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_I_P_SAMECENTER | 1374.6 ± 43.8 | 1369.7 ± 82.3 | 1302.6 ± 59.3 | 1.00 ± 0.07 | **1.06** ± 0.06 | 1.01 | 1.03 | 1.06 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_J_S_SAMECENTER | 894.4 ± 24.1 | 1017.7 ± 30.4 | 788.1 ± 39.8 | 0.88 ± 0.04 | **1.13** ± 0.06 | 0.92 | 1.11 | 1.15 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| VRR_P_I_SAMECENTER | 1463.8 ± 28.2 | 1397.5 ± 75.3 | 1330.2 ± 55.2 | 1.05 ± 0.06 | **1.10** ± 0.05 | 1.05 | 1.09 | 1.07 | 1.2e-07 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_S_J_SAMECENTER | 992.3 ± 167.8 | 976.8 ± 191.9 | 780.8 ± 175.3 | 1.02 ± 0.26 | **1.27** ± 0.36 | 1.02 | 1.29 | 1.27 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| VRR_D_I_SAMECENTER | 3273.0 ± 59.3 | 3272.0 ± 131.7 | 2994.1 ± 157.9 | 1.00 ± 0.04 | **1.09** ± 0.06 | 0.99 | 1.11 | 1.09 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_F_H_SAMECENTER | 3624.6 ± 250.2 | 3577.0 ± 39.6 | 3590.3 ± 203.4 | 1.01 ± 0.07 | **1.01** ± 0.09 | 1.02 | 0.97 | 1.01 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_G_G_SAMECENTER | 3780.8 ± 272.8 | 3756.8 ± 68.9 | 3496.1 ± 49.8 | 1.01 ± 0.07 | **1.08** ± 0.08 | 0.99 | 1.10 | 1.05 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_H_F_SAMECENTER | 3589.5 ± 285.9 | 3452.8 ± 101.0 | 3288.3 ± 59.8 | 1.04 ± 0.09 | **1.09** ± 0.09 | 1.03 | 1.11 | 1.09 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_I_D_SAMECENTER | 3169.6 ± 206.4 | 3130.8 ± 148.4 | 2983.9 ± 296.0 | 1.01 ± 0.08 | **1.06** ± 0.13 | 0.97 | 1.07 | 1.06 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_J_P_SAMECENTER | 2669.6 ± 37.1 | 2373.1 ± 61.9 | 2073.5 ± 17.5 | 1.12 ± 0.03 | **1.29** ± 0.02 | 1.13 | 1.27 | 1.29 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_K_S_SAMECENTER | 1896.3 ± 94.4 | 1945.2 ± 47.3 | 856.4 ± 14.7 | 0.97 ± 0.05 | **2.21** ± 0.12 | 1.61 | 2.26 | 2.24 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| VRR_P_J_SAMECENTER | 2519.2 ± 314.4 | 2547.3 ± 102.3 | 2298.7 ± 47.5 | 0.99 ± 0.13 | **1.10** ± 0.14 | 0.97 | 1.14 | 1.10 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 2.3e-07 |
| VRR_S_K_SAMECENTER | 1929.1 ± 151.0 | 1947.7 ± 159.6 | 900.6 ± 32.7 | 0.99 ± 0.11 | **2.14** ± 0.18 | 1.66 | 2.12 | 2.13 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_P_P | 143.6 ± 5.0 | 132.2 ± 3.4 | 120.2 ± 0.9 | 1.09 ± 0.05 | **1.19** ± 0.04 | 1.06 | 1.06 | 1.21 | 6.8e-08 / 1.3e-07 | 7.8e-08 / 2.0e-07 |
| HRR_D_P | 271.6 ± 15.3 | 269.4 ± 14.8 | 212.9 ± 5.0 | 1.01 ± 0.08 | **1.28** ± 0.08 | 1.12 | 1.12 | 1.27 | 1.4e-07 / 1.4e-07 | 7.7e-08 / 2.0e-07 |
| HRR_P_D | 237.7 ± 1.7 | 233.5 ± 2.1 | 209.3 ± 6.4 | 1.02 ± 0.01 | **1.14** ± 0.04 | 1.08 | 1.06 | 1.10 | 1.2e-07 / 3.5e-07 | 1.2e-07 / 4.3e-07 |
| HRR_D_D | 991.9 ± 23.6 | 574.8 ± 27.2 | 452.6 ± 17.6 | 1.73 ± 0.09 | **2.19** ± 0.10 | 1.86 | 1.72 | 2.22 | 7.4e-08 / 2.7e-07 | 9.4e-08 / 2.5e-07 |
| HRR_F_P | 809.2 ± 99.3 | 552.1 ± 44.6 | 395.5 ± 8.9 | 1.47 ± 0.22 | **2.05** ± 0.26 | 1.77 | 1.76 | 2.15 | 1.1e-07 / 2.1e-07 | 1.1e-07 / 2.5e-07 |
| HRR_P_F | 799.7 ± 16.5 | 534.9 ± 20.7 | 401.0 ± 6.5 | 1.49 ± 0.07 | **1.99** ± 0.05 | 1.66 | 1.68 | 2.03 | 7.4e-08 / 2.9e-07 | 8.9e-08 / 2.7e-07 |
| HRR_D_F | 2084.5 ± 88.4 | 1572.9 ± 22.9 | 1109.5 ± 23.9 | 1.33 ± 0.06 | **1.88** ± 0.09 | 1.57 | 1.56 | 1.85 | 1.6e-07 / 6.3e-07 | 1.2e-07 / 6.3e-07 |
| HRR_F_D | 2210.3 ± 283.8 | 1477.1 ± 34.3 | 995.1 ± 12.1 | 1.50 ± 0.20 | **2.22** ± 0.29 | 1.79 | 1.70 | 2.23 | 1.3e-07 / 4.2e-07 | 9.1e-08 / 4.2e-07 |
| HRR_G_P | 1595.2 ± 172.9 | 1094.1 ± 33.7 | 699.7 ± 28.4 | 1.46 ± 0.16 | **2.28** ± 0.26 | 1.64 | 1.61 | 2.15 | 1.4e-07 / 1.7e-07 | 1.2e-07 / 1.7e-07 |
| HRR_P_G | 1645.3 ± 110.8 | 1064.9 ± 11.5 | 695.6 ± 15.5 | 1.55 ± 0.11 | **2.37** ± 0.17 | 1.98 | 1.83 | 2.35 | 1.8e-07 / 2.2e-07 | 1.1e-07 / 2.2e-07 |
| HRR_D_G | 3736.1 ± 309.7 | 2913.7 ± 237.6 | 1783.8 ± 12.3 | 1.28 ± 0.15 | **2.09** ± 0.17 | 1.55 | 1.44 | 2.09 | 1.7e-07 / 6.1e-07 | 1.7e-07 / 5.2e-07 |
| HRR_F_F | 3970.6 ± 267.6 | 3380.0 ± 130.4 | 2417.2 ± 36.3 | 1.17 ± 0.09 | **1.64** ± 0.11 | 1.29 | 1.30 | 1.62 | 9.4e-08 / 7.6e-07 | 1.6e-07 / 7.6e-07 |
| HRR_G_D | 3903.4 ± 12.5 | 2624.6 ± 90.6 | 1656.9 ± 16.7 | 1.49 ± 0.05 | **2.36** ± 0.02 | 1.90 | 1.65 | 2.37 | 1.0e-07 / 5.9e-07 | 7.7e-08 / 5.9e-07 |
| HRR_H_P | 2968.1 ± 213.8 | 2095.1 ± 292.5 | 1245.1 ± 6.5 | 1.42 ± 0.22 | **2.38** ± 0.17 | 1.90 | 1.86 | 2.39 | 1.3e-07 / 2.5e-07 | 1.0e-07 / 3.4e-07 |
| HRR_P_H | 3126.6 ± 789.0 | 2175.5 ± 147.7 | 1231.3 ± 34.0 | 1.44 ± 0.38 | **2.54** ± 0.64 | 1.99 | 2.16 | 2.52 | 1.3e-07 / 2.8e-07 | 1.3e-07 / 1.9e-07 |
| HRR_D_H | 6266.0 ± 675.5 | 5233.3 ± 245.4 | 3642.0 ± 816.5 | 1.20 ± 0.14 | **1.72** ± 0.43 | 1.54 | 1.47 | 2.01 | 1.1e-07 / 4.1e-07 | 1.2e-07 / 5.2e-07 |
| HRR_F_G | 7493.4 ± 638.1 | 6345.3 ± 135.3 | 3872.3 ± 20.0 | 1.18 ± 0.10 | **1.94** ± 0.17 | 1.51 | 1.52 | 1.94 | 1.3e-07 / 9.2e-07 | 1.1e-07 / 1.4e-06 |
| HRR_G_F | 6963.5 ± 182.7 | 5660.3 ± 690.0 | 3963.1 ± 61.6 | 1.23 ± 0.15 | **1.76** ± 0.05 | 1.41 | 1.46 | 1.77 | 2.1e-07 / 9.0e-07 | 2.8e-07 / 9.0e-07 |
| HRR_H_D | 5795.2 ± 62.5 | 4728.0 ± 48.9 | 2900.9 ± 83.4 | 1.23 ± 0.02 | **2.00** ± 0.06 | 1.55 | 1.62 | 2.00 | 1.4e-07 / 5.4e-07 | 1.7e-07 / 5.5e-07 |
| HRR_I_P | 4687.3 ± 494.1 | 3524.2 ± 63.7 | 1915.1 ± 14.4 | 1.33 ± 0.14 | **2.45** ± 0.26 | 1.85 | 1.88 | 2.44 | 1.3e-07 / 2.5e-07 | 1.3e-07 / 2.9e-07 |
| HRR_P_I | 4419.1 ± 172.3 | 3797.0 ± 25.7 | 2161.4 ± 62.8 | 1.16 ± 0.05 | **2.04** ± 0.10 | 1.68 | 1.76 | 2.04 | 1.3e-07 / 2.2e-07 | 8.4e-08 / 1.9e-07 |
| HRR_D_I | 9753.8 ± 1303.0 | 8260.4 ± 164.0 | 4566.0 ± 55.2 | 1.18 ± 0.16 | **2.14** ± 0.29 | 1.52 | 1.72 | 2.10 | 1.6e-07 / 4.0e-07 | 2.1e-07 / 5.5e-07 |
| HRR_F_H | 12526.8 ± 1595.3 | 9856.5 ± 598.1 | 5448.1 ± 118.0 | 1.27 ± 0.18 | **2.30** ± 0.30 | 1.66 | 1.75 | 2.28 | 1.7e-07 / 1.0e-06 | 2.1e-07 / 1.2e-06 |
| HRR_G_G | 12167.1 ± 769.4 | 9741.1 ± 522.4 | 6063.9 ± 122.3 | 1.25 ± 0.10 | **2.01** ± 0.13 | 1.40 | 1.45 | 2.03 | 1.2e-07 / 1.1e-06 | 1.6e-07 / 1.4e-06 |
| HRR_H_F | 10451.7 ± 522.9 | 9397.2 ± 492.5 | 5272.6 ± 1.8 | 1.11 ± 0.08 | **1.98** ± 0.10 | 1.31 | 1.48 | 1.96 | 1.5e-07 / 1.3e-06 | 1.9e-07 / 1.5e-06 |
| HRR_I_D | 8880.1 ± 359.1 | 7261.0 ± 535.0 | 4199.4 ± 23.6 | 1.22 ± 0.10 | **2.11** ± 0.09 | 1.62 | 1.64 | 2.12 | 1.7e-07 / 5.8e-07 | 1.7e-07 / 6.4e-07 |
| HRR_J_P | 6940.2 ± 121.0 | 5344.2 ± 224.4 | 3604.2 ± 662.2 | 1.30 ± 0.06 | **1.93** ± 0.36 | 1.78 | 1.89 | 2.16 | 1.5e-07 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_P_J | 6277.7 ± 734.9 | 5626.0 ± 106.4 | 3481.0 ± 48.8 | 1.12 ± 0.13 | **1.80** ± 0.21 | 1.56 | 1.73 | 1.80 | 1.5e-07 / 2.0e-07 | 1.8e-07 / 1.8e-07 |
| HRR_P_P_SAMECENTER | 96.5 ± 7.2 | 94.2 ± 7.1 | 88.0 ± 1.0 | 1.02 ± 0.11 | **1.10** ± 0.08 | 1.06 | 1.06 | 1.15 | 5.8e-08 / 1.0e-07 | 5.8e-08 / 1.0e-07 |
| HRR_D_P_SAMECENTER | 195.4 ± 4.2 | 196.7 ± 2.4 | 164.3 ± 5.5 | 0.99 ± 0.02 | **1.19** ± 0.05 | 0.99 | 0.99 | 1.12 | 6.3e-08 / 9.0e-08 | 6.3e-08 / 9.0e-08 |
| HRR_P_D_SAMECENTER | 193.3 ± 14.2 | 192.8 ± 13.4 | 165.6 ± 6.7 | 1.00 ± 0.10 | **1.17** ± 0.10 | 1.00 | 0.99 | 1.19 | 6.3e-08 / 9.0e-08 | 6.3e-08 / 9.0e-08 |
| HRR_D_D_SAMECENTER | 299.7 ± 9.4 | 316.2 ± 5.7 | 237.0 ± 5.3 | 0.95 ± 0.03 | **1.26** ± 0.05 | 1.13 | 1.13 | 1.23 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| HRR_F_P_SAMECENTER | 273.3 ± 24.9 | 276.1 ± 13.4 | 212.9 ± 3.1 | 0.99 ± 0.10 | **1.28** ± 0.12 | 1.02 | 1.01 | 1.26 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| HRR_P_F_SAMECENTER | 278.5 ± 8.5 | 272.3 ± 11.3 | 234.5 ± 14.5 | 1.02 ± 0.05 | **1.19** ± 0.08 | 1.07 | 1.06 | 1.21 | 8.9e-08 / 1.5e-07 | 8.9e-08 / 1.5e-07 |
| HRR_D_F_SAMECENTER | 487.4 ± 19.0 | 495.9 ± 16.7 | 390.7 ± 2.1 | 0.98 ± 0.05 | **1.25** ± 0.05 | 1.08 | 1.08 | 1.25 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| HRR_F_D_SAMECENTER | 492.4 ± 17.2 | 487.5 ± 26.2 | 392.2 ± 5.0 | 1.01 ± 0.06 | **1.26** ± 0.05 | 1.09 | 1.09 | 1.23 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| HRR_G_P_SAMECENTER | 424.0 ± 13.2 | 422.2 ± 16.2 | 351.7 ± 24.2 | 1.00 ± 0.05 | **1.21** ± 0.09 | 1.05 | 1.03 | 1.21 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| HRR_P_G_SAMECENTER | 405.6 ± 11.8 | 419.1 ± 18.7 | 346.3 ± 16.5 | 0.97 ± 0.05 | **1.17** ± 0.07 | 0.98 | 0.99 | 1.17 | 6.7e-08 / 1.6e-07 | 6.7e-08 / 1.6e-07 |
| HRR_D_G_SAMECENTER | 842.6 ± 50.9 | 874.9 ± 40.0 | 766.9 ± 11.6 | 0.96 ± 0.07 | **1.10** ± 0.07 | 1.01 | 1.06 | 1.10 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_F_F_SAMECENTER | 895.8 ± 6.8 | 910.0 ± 15.4 | 838.3 ± 8.3 | 0.98 ± 0.02 | **1.07** ± 0.01 | 0.97 | 1.07 | 1.06 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_G_D_SAMECENTER | 907.8 ± 35.0 | 892.9 ± 41.8 | 760.3 ± 4.2 | 1.02 ± 0.06 | **1.19** ± 0.05 | 1.06 | 1.15 | 1.19 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_H_P_SAMECENTER | 663.6 ± 34.3 | 694.0 ± 30.4 | 590.7 ± 1.4 | 0.96 ± 0.06 | **1.12** ± 0.06 | 0.97 | 1.02 | 1.14 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_P_H_SAMECENTER | 712.4 ± 31.4 | 691.5 ± 35.4 | 605.9 ± 3.8 | 1.03 ± 0.07 | **1.18** ± 0.05 | 1.02 | 1.08 | 1.18 | 1.0e-07 / 2.0e-07 | 1.0e-07 / 2.0e-07 |
| HRR_D_H_SAMECENTER | 1375.0 ± 86.0 | 1442.5 ± 145.0 | 1246.9 ± 21.7 | 0.95 ± 0.11 | **1.10** ± 0.07 | 0.92 | 1.06 | 1.10 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_F_G_SAMECENTER | 1666.1 ± 163.0 | 1709.1 ± 159.0 | 1403.5 ± 19.8 | 0.97 ± 0.13 | **1.19** ± 0.12 | 0.99 | 1.13 | 1.19 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_G_F_SAMECENTER | 1722.5 ± 83.4 | 1798.5 ± 31.9 | 1412.3 ± 3.4 | 0.96 ± 0.05 | **1.22** ± 0.06 | 0.99 | 1.14 | 1.22 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_H_D_SAMECENTER | 1523.0 ± 147.3 | 1534.7 ± 143.1 | 1248.6 ± 12.6 | 0.99 ± 0.13 | **1.22** ± 0.12 | 0.96 | 1.11 | 1.21 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_I_P_SAMECENTER | 1391.4 ± 88.1 | 1247.3 ± 6.2 | 959.9 ± 25.1 | 1.12 ± 0.07 | **1.45** ± 0.10 | 1.04 | 1.19 | 1.46 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_P_I_SAMECENTER | 1436.4 ± 96.6 | 1378.9 ± 79.7 | 967.6 ± 3.6 | 1.04 ± 0.09 | **1.48** ± 0.10 | 1.07 | 1.28 | 1.49 | 1.4e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| HRR_D_I_SAMECENTER | 2767.8 ± 180.1 | 2951.6 ± 101.0 | 1771.3 ± 19.3 | 0.94 ± 0.07 | **1.56** ± 0.10 | 1.32 | 1.64 | 1.55 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_F_H_SAMECENTER | 2993.4 ± 262.0 | 2925.3 ± 256.1 | 2000.1 ± 9.4 | 1.02 ± 0.13 | **1.50** ± 0.13 | 1.28 | 1.57 | 1.50 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_G_G_SAMECENTER | 3192.7 ± 93.9 | 3112.4 ± 6.9 | 2070.3 ± 62.1 | 1.03 ± 0.03 | **1.54** ± 0.06 | 1.34 | 1.62 | 1.55 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_H_F_SAMECENTER | 2996.7 ± 277.9 | 3103.6 ± 74.4 | 1996.2 ± 44.4 | 0.97 ± 0.09 | **1.50** ± 0.14 | 1.22 | 1.56 | 1.49 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_I_D_SAMECENTER | 2617.5 ± 45.2 | 2774.7 ± 169.3 | 1721.3 ± 33.3 | 0.94 ± 0.06 | **1.52** ± 0.04 | 1.37 | 1.58 | 1.37 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_J_P_SAMECENTER | 2376.8 ± 9.6 | 2522.5 ± 20.8 | 1376.8 ± 7.8 | 0.94 ± 0.01 | **1.73** ± 0.01 | 1.29 | 1.70 | 1.73 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |
| HRR_P_J_SAMECENTER | 2369.2 ± 98.5 | 2641.4 ± 81.6 | 1387.5 ± 33.5 | 0.90 ± 0.05 | **1.71** ± 0.08 | 1.28 | 1.71 | 1.64 | 1.0e-07 / 2.3e-07 | 1.0e-07 / 3.1e-07 |

#### clang 22.1.8, float, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 1 × | round 2 × | recurrences only × | + order × | greedy everywhere × | error original | error round 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_S_S | 57.2 ± 1.5 | 57.1 ± 0.8 | 56.3 ± 1.4 | 1.00 ± 0.03 | **1.02** ± 0.04 | 1.01 | 1.02 | 1.02 | 1.2e-07 / 7.7e-08 | 1.2e-07 / 7.7e-08 |
| VRR_P_S | 399.0 ± 56.2 | 376.9 ± 42.3 | 319.8 ± 27.0 | 1.06 ± 0.19 | **1.25** ± 0.21 | 1.07 | 1.26 | 1.11 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 1.1e-07 |
| VRR_S_P | 399.9 ± 64.0 | 373.1 ± 88.9 | 319.4 ± 18.3 | 1.07 ± 0.31 | **1.25** ± 0.21 | 1.06 | 1.18 | 1.11 | 1.4e-07 / 1.3e-07 | 1.1e-07 / 7.9e-08 |
| VRR_D_S | 706.4 ± 112.3 | 650.9 ± 82.4 | 596.0 ± 15.9 | 1.09 ± 0.22 | **1.19** ± 0.19 | 1.03 | 1.16 | 1.10 | 1.4e-07 / 1.7e-07 | 1.4e-07 / 1.3e-07 |
| VRR_P_P | 861.4 ± 207.5 | 804.2 ± 196.5 | 787.2 ± 99.2 | 1.07 ± 0.37 | **1.09** ± 0.30 | 0.93 | 1.06 | 1.16 | 1.6e-07 / 1.7e-07 | 1.2e-07 / 1.5e-07 |
| VRR_S_D | 636.2 ± 148.3 | 590.9 ± 77.0 | 535.5 ± 55.1 | 1.08 ± 0.29 | **1.19** ± 0.30 | 0.91 | 1.11 | 1.05 | 1.2e-07 / 1.7e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_P | 2036.5 ± 94.0 | 1325.2 ± 42.3 | 1290.7 ± 99.5 | 1.54 ± 0.09 | **1.58** ± 0.14 | 1.47 | 1.53 | 1.65 | 1.3e-07 / 1.9e-07 | 1.3e-07 / 1.4e-07 |
| VRR_F_S | 1164.9 ± 266.5 | 1093.5 ± 117.6 | 977.4 ± 124.0 | 1.07 ± 0.27 | **1.19** ± 0.31 | 1.01 | 1.04 | 1.19 | 1.5e-07 / 1.3e-07 | 1.2e-07 / 8.6e-08 |
| VRR_P_D | 1731.1 ± 138.4 | 1336.5 ± 127.6 | 1273.0 ± 87.8 | 1.30 ± 0.16 | **1.36** ± 0.14 | 1.29 | 1.29 | 1.31 | 1.4e-07 / 1.4e-07 | 1.2e-07 / 1.1e-07 |
| VRR_S_F | 1085.7 ± 101.0 | 1068.2 ± 174.4 | 957.9 ± 151.6 | 1.02 ± 0.19 | **1.13** ± 0.21 | 0.97 | 1.03 | 1.01 | 1.4e-07 / 1.2e-07 | 1.4e-07 / 1.3e-07 |
| VRR_D_D | 7950.7 ± 434.8 | 4718.6 ± 61.7 | 3247.8 ± 110.2 | 1.68 ± 0.09 | **2.45** ± 0.16 | 2.33 | 2.23 | 2.43 | 2.2e-07 / 1.9e-07 | 2.3e-07 / 2.0e-07 |
| VRR_F_P | 6190.9 ± 690.5 | 2614.3 ± 121.3 | 1996.4 ± 19.2 | 2.37 ± 0.29 | **3.10** ± 0.35 | 2.59 | 3.09 | 3.15 | 1.6e-07 / 2.1e-07 | 1.4e-07 / 2.0e-07 |
| VRR_G_S | 1952.5 ± 156.3 | 1763.7 ± 53.4 | 1437.8 ± 20.1 | 1.11 ± 0.09 | **1.36** ± 0.11 | 1.27 | 1.31 | 1.33 | 1.7e-07 / 1.7e-07 | 1.6e-07 / 1.6e-07 |
| VRR_P_F | 5801.3 ± 596.1 | 3219.0 ± 155.4 | 3094.8 ± 194.4 | 1.80 ± 0.20 | **1.87** ± 0.23 | 1.88 | 1.82 | 1.87 | 2.2e-07 / 1.7e-07 | 2.2e-07 / 1.6e-07 |
| VRR_S_G | 2146.4 ± 157.3 | 1953.2 ± 98.1 | 1468.3 ± 7.2 | 1.10 ± 0.10 | **1.46** ± 0.11 | 1.38 | 1.46 | 1.50 | 2.7e-07 / 1.1e-07 | 1.5e-07 / 1.1e-07 |
| VRR_D_F | 19173.1 ± 807.1 | 12415.9 ± 312.7 | 7252.7 ± 221.1 | 1.54 ± 0.08 | **2.64** ± 0.14 | 1.72 | 1.88 | 2.59 | 1.7e-07 / 2.7e-07 | 1.8e-07 / 2.0e-07 |
| VRR_F_D | 21909.4 ± 2228.2 | 11374.6 ± 306.4 | 5633.2 ± 247.1 | 1.93 ± 0.20 | **3.89** ± 0.43 | 2.67 | 2.97 | 3.78 | 2.4e-07 / 2.7e-07 | 2.5e-07 / 2.1e-07 |
| VRR_G_P | 13822.6 ± 1284.0 | 7088.8 ± 561.7 | 4136.6 ± 110.2 | 1.95 ± 0.24 | **3.34** ± 0.32 | 2.17 | 3.27 | 3.29 | 1.9e-07 / 2.2e-07 | 1.8e-07 / 1.8e-07 |
| VRR_H_S | 4142.7 ± 472.6 | 3541.0 ± 213.4 | 2598.7 ± 105.7 | 1.17 ± 0.15 | **1.59** ± 0.19 | 1.65 | 1.65 | 1.60 | 2.0e-07 / 1.3e-07 | 1.7e-07 / 1.1e-07 |
| VRR_P_G | 10345.9 ± 784.9 | 6798.3 ± 966.2 | 4413.1 ± 57.5 | 1.52 ± 0.25 | **2.34** ± 0.18 | 1.53 | 2.20 | 2.33 | 2.4e-07 / 1.7e-07 | 2.4e-07 / 1.7e-07 |
| VRR_S_H | 4712.5 ± 350.3 | 3553.5 ± 110.8 | 2569.4 ± 106.2 | 1.33 ± 0.11 | **1.83** ± 0.16 | 1.80 | 1.93 | 1.80 | 1.9e-07 / 1.8e-07 | 2.2e-07 / 1.0e-07 |
| VRR_D_G | 33796.7 ± 1425.4 | 24535.4 ± 900.9 | 17270.3 ± 557.4 | 1.38 ± 0.08 | **1.96** ± 0.10 | 1.34 | 1.38 | 1.95 | 1.4e-07 / 2.0e-07 | 1.2e-07 / 2.2e-07 |
| VRR_F_F | 43746.8 ± 797.6 | 32159.3 ± 637.6 | 14417.7 ± 136.7 | 1.36 ± 0.04 | **3.03** ± 0.06 | 2.09 | 1.82 | 3.02 | 1.8e-07 / 2.9e-07 | 1.1e-07 / 2.4e-07 |
| VRR_G_D | 41793.0 ± 2348.8 | 23282.0 ± 660.4 | 12116.5 ± 434.0 | 1.80 ± 0.11 | **3.45** ± 0.23 | 2.30 | 2.51 | 3.53 | 1.2e-07 / 3.2e-07 | 1.1e-07 / 2.6e-07 |
| VRR_H_P | 27865.6 ± 2701.7 | 13632.0 ± 213.6 | 6494.9 ± 138.6 | 2.04 ± 0.20 | **4.29** ± 0.43 | 2.33 | 3.32 | 4.19 | 1.7e-07 / 2.3e-07 | 1.1e-07 / 2.8e-07 |
| VRR_I_S | 7853.6 ± 398.7 | 7645.0 ± 628.2 | 4110.4 ± 65.3 | 1.03 ± 0.10 | **1.91** ± 0.10 | 1.77 | 1.84 | 1.84 | 1.5e-07 / 1.6e-07 | 1.3e-07 / 1.6e-07 |
| VRR_P_H | 20785.3 ± 617.1 | 12386.7 ± 341.7 | 8025.5 ± 192.6 | 1.68 ± 0.07 | **2.59** ± 0.10 | 1.78 | 1.89 | 2.57 | 1.1e-07 / 1.7e-07 | 1.2e-07 / 2.1e-07 |
| VRR_S_I | 7346.7 ± 282.5 | 6815.2 ± 178.7 | 3980.4 ± 100.5 | 1.08 ± 0.05 | **1.85** ± 0.08 | 1.55 | 1.77 | 1.82 | 1.6e-07 / 2.9e-07 | 1.6e-07 / 3.1e-07 |
| VRR_D_H | 63046.4 ± 817.9 | 38048.9 ± 845.0 | 26801.7 ± 241.9 | 1.66 ± 0.04 | **2.35** ± 0.04 | 1.69 | 1.87 | 2.33 | 1.9e-07 / 2.6e-07 | 1.9e-07 / 2.8e-07 |
| VRR_F_G | 86182.6 ± 864.0 | 64688.0 ± 955.8 | 24453.2 ± 713.0 | 1.33 ± 0.02 | **3.52** ± 0.11 | 2.29 | 2.77 | 3.39 | 1.5e-07 / 2.7e-07 | 1.6e-07 / 2.6e-07 |
| VRR_G_F | 94632.9 ± 1679.2 | 52505.6 ± 3278.4 | 18818.3 ± 645.3 | 1.80 ± 0.12 | **5.03** ± 0.19 | 2.75 | 3.52 | 4.95 | 2.0e-07 / 3.2e-07 | 1.5e-07 / 2.9e-07 |
| VRR_H_D | 83636.6 ± 323.1 | 37851.9 ± 1060.5 | 17695.2 ± 384.8 | 2.21 ± 0.06 | **4.73** ± 0.10 | 3.57 | 3.29 | 4.70 | 1.5e-07 / 3.0e-07 | 1.7e-07 / 3.7e-07 |
| VRR_I_P | 54116.2 ± 495.1 | 20041.3 ± 195.3 | 13015.7 ± 778.1 | 2.70 ± 0.04 | **4.16** ± 0.25 | 2.72 | 3.60 | 4.20 | 8.0e-08 / 3.9e-07 | 1.3e-07 / 2.2e-07 |
| VRR_J_S | 12824.5 ± 254.1 | 13079.4 ± 510.4 | 6955.5 ± 44.0 | 0.98 ± 0.04 | **1.84** ± 0.04 | 1.51 | 1.85 | 1.79 | 1.1e-07 / 1.5e-07 | 1.1e-07 / 1.7e-07 |
| VRR_P_I | 30579.1 ± 2063.1 | 20693.5 ± 806.0 | 14486.6 ± 372.4 | 1.48 ± 0.12 | **2.11** ± 0.15 | 1.56 | 1.85 | 2.08 | 1.5e-07 / 2.1e-07 | 1.8e-07 / 2.9e-07 |
| VRR_S_J | 13137.1 ± 247.0 | 12478.1 ± 413.4 | 6948.1 ± 111.5 | 1.05 ± 0.04 | **1.89** ± 0.05 | 1.58 | 1.86 | 1.94 | 2.0e-07 / 1.7e-07 | 2.0e-07 / 1.7e-07 |
| VRR_D_I | 101692.6 ± 570.6 | 54109.9 ± 1225.7 | 37205.2 ± 766.7 | 1.88 ± 0.04 | **2.73** ± 0.06 | 1.95 | 2.37 | 2.74 | 9.4e-08 / 2.4e-07 | 1.3e-07 / 2.5e-07 |
| VRR_F_H | 140029.3 ± 799.3 | 93008.2 ± 1777.2 | 43141.9 ± 999.5 | 1.51 ± 0.03 | **3.25** ± 0.08 | 2.26 | 2.71 | 3.22 | 1.5e-07 / 2.8e-07 | 8.1e-08 / 3.1e-07 |
| VRR_G_G | 180638.3 ± 12678.3 | 112250.1 ± 2186.0 | 36232.2 ± 3595.6 | 1.61 ± 0.12 | **4.99** ± 0.61 | 3.44 | 3.80 | 4.92 | 1.3e-07 / 2.6e-07 | 1.3e-07 / 3.5e-07 |
| VRR_H_F | 176621.0 ± 3923.7 | 85071.8 ± 5231.6 | 29539.6 ± 2569.1 | 2.08 ± 0.14 | **5.98** ± 0.54 | 3.82 | 4.31 | 5.65 | 8.1e-08 / 5.1e-07 | 8.4e-08 / 4.0e-07 |
| VRR_I_D | 143464.8 ± 987.9 | 52970.4 ± 2096.3 | 21358.5 ± 504.7 | 2.71 ± 0.11 | **6.72** ± 0.17 | 4.48 | 4.54 | 6.31 | 1.1e-07 / 4.0e-07 | 1.5e-07 / 5.1e-07 |
| VRR_J_P | 84567.5 ± 746.8 | 31260.0 ± 282.0 | 18125.0 ± 372.8 | 2.71 ± 0.03 | **4.67** ± 0.10 | 3.11 | 3.62 | 4.80 | 1.1e-07 / 3.0e-07 | 1.3e-07 / 3.2e-07 |
| VRR_K_S | 20775.3 ± 712.1 | 19381.5 ± 1529.8 | 9990.2 ± 272.3 | 1.07 ± 0.09 | **2.08** ± 0.09 | 1.64 | 1.96 | 2.07 | 2.4e-07 / 2.7e-07 | 2.4e-07 / 2.1e-07 |
| VRR_P_J | 56632.9 ± 662.4 | 31974.7 ± 1409.5 | 21167.6 ± 180.1 | 1.77 ± 0.08 | **2.68** ± 0.04 | 2.04 | 2.08 | 2.68 | 8.5e-08 / 1.2e-07 | 8.6e-08 / 1.5e-07 |
| VRR_S_K | 20627.8 ± 360.3 | 20327.5 ± 632.5 | 10086.9 ± 239.1 | 1.01 ± 0.04 | **2.05** ± 0.06 | 1.57 | 1.93 | 2.03 | 1.1e-07 / 2.0e-07 | 1.1e-07 / 1.3e-07 |
| VRR_S_S_SAMECENTER | 57.4 ± 1.1 | 56.2 ± 1.0 | 56.2 ± 0.6 | 1.02 ± 0.03 | **1.02** ± 0.02 | 1.02 | 1.03 | 1.02 | 1.2e-07 / 7.7e-08 | 1.2e-07 / 7.7e-08 |
| VRR_P_S_SAMECENTER | 391.6 ± 86.9 | 380.0 ± 55.9 | 309.6 ± 18.0 | 1.03 ± 0.27 | **1.26** ± 0.29 | 1.13 | 1.28 | 1.26 | 1.1e-07 / 8.6e-08 | 1.1e-07 / 8.6e-08 |
| VRR_S_P_SAMECENTER | 346.8 ± 42.3 | 379.3 ± 72.3 | 311.1 ± 0.6 | 0.91 ± 0.21 | **1.11** ± 0.14 | 0.97 | 1.13 | 1.13 | 1.1e-07 / 8.6e-08 | 1.1e-07 / 8.6e-08 |
| VRR_D_S_SAMECENTER | 663.1 ± 106.9 | 699.3 ± 106.4 | 589.5 ± 28.9 | 0.95 ± 0.21 | **1.12** ± 0.19 | 0.99 | 1.10 | 1.11 | 1.0e-07 / 1.8e-07 | 1.0e-07 / 1.8e-07 |
| VRR_P_P_SAMECENTER | 882.7 ± 156.9 | 905.6 ± 115.6 | 741.0 ± 21.4 | 0.97 ± 0.21 | **1.19** ± 0.21 | 0.99 | 1.15 | 1.08 | 1.0e-07 / 1.8e-07 | 1.0e-07 / 1.8e-07 |
| VRR_S_D_SAMECENTER | 665.7 ± 105.3 | 704.9 ± 140.0 | 609.6 ± 7.7 | 0.94 ± 0.24 | **1.09** ± 0.17 | 0.98 | 1.11 | 1.10 | 1.0e-07 / 1.8e-07 | 1.0e-07 / 1.8e-07 |
| VRR_D_P_SAMECENTER | 1380.3 ± 195.7 | 1373.6 ± 310.7 | 1399.4 ± 177.3 | 1.00 ± 0.27 | **0.99** ± 0.19 | 0.99 | 1.03 | 0.98 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_F_S_SAMECENTER | 1228.2 ± 151.2 | 1217.1 ± 171.1 | 1122.2 ± 20.1 | 1.01 ± 0.19 | **1.09** ± 0.14 | 1.03 | 1.08 | 1.09 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_P_D_SAMECENTER | 1413.2 ± 187.8 | 1346.3 ± 230.2 | 1303.4 ± 55.2 | 1.05 ± 0.23 | **1.08** ± 0.15 | 1.03 | 1.08 | 0.97 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_S_F_SAMECENTER | 1245.3 ± 195.0 | 1242.3 ± 236.6 | 1073.6 ± 99.8 | 1.00 ± 0.25 | **1.16** ± 0.21 | 0.98 | 1.08 | 1.14 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_D_D_SAMECENTER | 1940.8 ± 111.5 | 2046.0 ± 233.4 | 2195.5 ± 157.9 | 0.95 ± 0.12 | **0.88** ± 0.08 | 0.99 | 1.01 | 0.92 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_F_P_SAMECENTER | 1775.1 ± 317.7 | 1733.1 ± 264.7 | 1812.6 ± 80.2 | 1.02 ± 0.24 | **0.98** ± 0.18 | 0.97 | 0.97 | 0.86 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_G_S_SAMECENTER | 1450.5 ± 74.1 | 1153.6 ± 83.4 | 1401.8 ± 41.8 | 1.26 ± 0.11 | **1.03** ± 0.06 | 0.98 | 1.02 | 1.00 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_P_F_SAMECENTER | 1834.1 ± 302.3 | 2030.1 ± 322.0 | 1889.0 ± 346.9 | 0.90 ± 0.21 | **0.97** ± 0.24 | 0.99 | 1.03 | 0.95 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_S_G_SAMECENTER | 1486.0 ± 134.4 | 1214.5 ± 88.9 | 1437.5 ± 24.3 | 1.22 ± 0.14 | **1.03** ± 0.10 | 0.93 | 1.01 | 1.02 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| VRR_D_F_SAMECENTER | 4090.0 ± 349.7 | 4066.7 ± 198.4 | 3178.3 ± 151.7 | 1.01 ± 0.10 | **1.29** ± 0.13 | 1.02 | 0.97 | 1.32 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_F_D_SAMECENTER | 3677.9 ± 322.1 | 3781.9 ± 531.4 | 3282.9 ± 105.0 | 0.97 ± 0.16 | **1.12** ± 0.10 | 0.98 | 0.92 | 1.12 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_G_P_SAMECENTER | 2658.8 ± 333.7 | 2780.6 ± 136.9 | 2311.6 ± 39.1 | 0.96 ± 0.13 | **1.15** ± 0.15 | 0.95 | 0.94 | 1.12 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_H_S_SAMECENTER | 1899.2 ± 148.7 | 2245.1 ± 217.8 | 2123.6 ± 239.6 | 0.85 ± 0.11 | **0.89** ± 0.12 | 0.84 | 0.82 | 0.94 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_P_G_SAMECENTER | 2878.9 ± 197.9 | 2636.8 ± 241.4 | 2193.7 ± 103.8 | 1.09 ± 0.13 | **1.31** ± 0.11 | 1.11 | 1.05 | 1.25 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_S_H_SAMECENTER | 1950.3 ± 307.1 | 2160.2 ± 146.2 | 2094.4 ± 142.6 | 0.90 ± 0.15 | **0.93** ± 0.16 | 0.85 | 0.85 | 1.05 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| VRR_D_G_SAMECENTER | 10178.8 ± 204.9 | 10062.2 ± 596.2 | 7042.9 ± 48.5 | 1.01 ± 0.06 | **1.45** ± 0.03 | 1.01 | 1.23 | 1.42 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_F_F_SAMECENTER | 11463.5 ± 472.0 | 11036.9 ± 534.7 | 7456.5 ± 92.2 | 1.04 ± 0.07 | **1.54** ± 0.07 | 1.00 | 1.10 | 1.52 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_G_D_SAMECENTER | 9508.5 ± 603.8 | 9468.2 ± 534.8 | 6882.0 ± 257.4 | 1.00 ± 0.09 | **1.38** ± 0.10 | 0.95 | 1.10 | 1.31 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_H_P_SAMECENTER | 6617.2 ± 200.2 | 6717.9 ± 489.3 | 3866.9 ± 289.6 | 0.99 ± 0.08 | **1.71** ± 0.14 | 0.99 | 1.27 | 1.76 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_I_S_SAMECENTER | 2650.4 ± 30.7 | 2621.6 ± 173.7 | 2182.9 ± 88.3 | 1.01 ± 0.07 | **1.21** ± 0.05 | 0.90 | 1.20 | 1.20 | 1.0e-07 / 4.0e-07 | 1.4e-07 / 4.0e-07 |
| VRR_P_H_SAMECENTER | 6846.9 ± 515.3 | 6389.1 ± 257.5 | 3776.8 ± 130.5 | 1.07 ± 0.09 | **1.81** ± 0.15 | 0.94 | 1.41 | 1.86 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| VRR_S_I_SAMECENTER | 2569.4 ± 67.7 | 2676.8 ± 385.1 | 2139.0 ± 43.4 | 0.96 ± 0.14 | **1.20** ± 0.04 | 0.93 | 1.16 | 1.16 | 1.0e-07 / 4.0e-07 | 1.4e-07 / 4.0e-07 |
| VRR_D_H_SAMECENTER | 15680.1 ± 464.4 | 16022.6 ± 603.1 | 10016.7 ± 349.9 | 0.98 ± 0.05 | **1.57** ± 0.07 | 0.98 | 1.00 | 1.59 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_F_G_SAMECENTER | 17224.7 ± 1083.0 | 16515.6 ± 693.7 | 8894.3 ± 274.2 | 1.04 ± 0.08 | **1.94** ± 0.14 | 1.00 | 1.03 | 1.97 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_G_F_SAMECENTER | 17185.6 ± 276.3 | 17424.8 ± 470.4 | 8990.1 ± 1114.1 | 0.99 ± 0.03 | **1.91** ± 0.24 | 0.96 | 0.99 | 2.06 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_H_D_SAMECENTER | 15978.4 ± 527.1 | 15579.0 ± 306.7 | 9944.5 ± 369.9 | 1.03 ± 0.04 | **1.61** ± 0.08 | 1.03 | 0.99 | 1.48 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_I_P_SAMECENTER | 11490.8 ± 526.6 | 9903.0 ± 644.6 | 9112.3 ± 680.7 | 1.16 ± 0.09 | **1.26** ± 0.11 | 1.01 | 1.00 | 1.26 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_J_S_SAMECENTER | 5512.2 ± 81.0 | 5988.9 ± 71.4 | 4283.6 ± 206.3 | 0.92 ± 0.02 | **1.29** ± 0.06 | 0.94 | 1.12 | 1.27 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_P_I_SAMECENTER | 11041.2 ± 444.1 | 12184.3 ± 782.6 | 8686.8 ± 301.5 | 0.91 ± 0.07 | **1.27** ± 0.07 | 0.91 | 0.96 | 1.31 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_S_J_SAMECENTER | 5682.3 ± 1134.5 | 5562.4 ± 780.6 | 4260.4 ± 154.7 | 1.02 ± 0.25 | **1.33** ± 0.27 | 1.02 | 1.33 | 1.31 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| VRR_D_I_SAMECENTER | 22937.5 ± 48.3 | 22966.3 ± 295.3 | 12576.4 ± 801.9 | 1.00 ± 0.01 | **1.82** ± 0.12 | 0.98 | 1.08 | 1.69 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_F_H_SAMECENTER | 25369.5 ± 1632.7 | 25040.1 ± 395.7 | 13025.5 ± 201.0 | 1.01 ± 0.07 | **1.95** ± 0.13 | 1.02 | 1.05 | 1.85 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_G_G_SAMECENTER | 26065.0 ± 1918.4 | 25859.7 ± 818.8 | 14550.0 ± 388.8 | 1.01 ± 0.08 | **1.79** ± 0.14 | 0.99 | 1.09 | 1.68 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_H_F_SAMECENTER | 24914.3 ± 1264.4 | 24161.2 ± 378.1 | 14402.5 ± 1294.2 | 1.03 ± 0.05 | **1.73** ± 0.18 | 1.02 | 1.09 | 1.92 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_I_D_SAMECENTER | 23264.4 ± 1366.5 | 22866.1 ± 914.4 | 11609.5 ± 496.3 | 1.02 ± 0.07 | **2.00** ± 0.15 | 0.99 | 1.07 | 2.00 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_J_P_SAMECENTER | 20192.9 ± 26.5 | 18722.0 ± 601.6 | 12382.8 ± 233.7 | 1.08 ± 0.03 | **1.63** ± 0.03 | 1.06 | 1.19 | 1.63 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_K_S_SAMECENTER | 11995.3 ± 438.9 | 11394.6 ± 292.7 | 6118.4 ± 388.4 | 1.05 ± 0.05 | **1.96** ± 0.14 | 1.48 | 2.06 | 1.93 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| VRR_P_J_SAMECENTER | 19125.1 ± 2149.4 | 19285.0 ± 489.7 | 12269.5 ± 383.3 | 0.99 ± 0.11 | **1.56** ± 0.18 | 0.96 | 1.10 | 1.53 | 1.8e-07 / 3.3e-07 | 1.8e-07 / 3.3e-07 |
| VRR_S_K_SAMECENTER | 12222.8 ± 1060.8 | 11637.9 ± 986.6 | 6040.9 ± 313.3 | 1.05 ± 0.13 | **2.02** ± 0.20 | 1.45 | 1.97 | 2.00 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_P_P | 880.6 ± 153.7 | 940.3 ± 169.9 | 859.1 ± 76.3 | 0.94 ± 0.24 | **1.03** ± 0.20 | 0.90 | 1.00 | 1.07 | 1.7e-07 / 2.4e-07 | 1.7e-07 / 2.0e-07 |
| HRR_D_P | 1297.7 ± 173.5 | 1450.0 ± 198.3 | 1377.5 ± 68.3 | 0.89 ± 0.17 | **0.94** ± 0.13 | 1.00 | 1.03 | 0.91 | 1.6e-07 / 2.1e-07 | 8.1e-08 / 2.1e-07 |
| HRR_P_D | 1472.1 ± 598.6 | 1486.7 ± 308.1 | 1370.3 ± 30.1 | 0.99 ± 0.45 | **1.07** ± 0.44 | 1.11 | 1.15 | 1.04 | 1.7e-07 / 5.8e-07 | 1.4e-07 / 8.8e-07 |
| HRR_D_D | 4425.6 ± 80.8 | 2898.5 ± 109.1 | 2367.2 ± 86.7 | 1.53 ± 0.06 | **1.87** ± 0.08 | 1.56 | 1.66 | 1.84 | 2.0e-07 / 3.9e-07 | 1.7e-07 / 4.6e-07 |
| HRR_F_P | 3554.1 ± 543.2 | 2808.5 ± 265.9 | 2261.3 ± 42.8 | 1.27 ± 0.23 | **1.57** ± 0.24 | 1.59 | 1.68 | 1.68 | 1.5e-07 / 4.2e-07 | 1.0e-07 / 4.6e-07 |
| HRR_P_F | 3511.1 ± 191.4 | 2523.2 ± 47.9 | 2098.1 ± 117.1 | 1.39 ± 0.08 | **1.67** ± 0.13 | 1.44 | 1.59 | 1.71 | 3.3e-07 / 4.7e-07 | 1.7e-07 / 4.8e-07 |
| HRR_D_F | 9508.9 ± 864.9 | 7358.2 ± 396.8 | 4534.4 ± 99.1 | 1.29 ± 0.14 | **2.10** ± 0.20 | 1.60 | 1.78 | 2.09 | 2.5e-07 / 1.3e-06 | 4.7e-07 / 1.7e-06 |
| HRR_F_D | 10365.5 ± 1170.5 | 6875.5 ± 273.7 | 4450.3 ± 106.3 | 1.51 ± 0.18 | **2.33** ± 0.27 | 1.78 | 1.95 | 2.26 | 2.3e-07 / 7.4e-07 | 3.1e-07 / 7.4e-07 |
| HRR_G_P | 8065.5 ± 710.5 | 5663.1 ± 193.1 | 3375.7 ± 49.2 | 1.42 ± 0.13 | **2.39** ± 0.21 | 1.64 | 1.87 | 2.33 | 1.9e-07 / 3.5e-07 | 2.5e-07 / 4.0e-07 |
| HRR_P_G | 8604.5 ± 767.7 | 5766.0 ± 149.9 | 3476.4 ± 91.9 | 1.49 ± 0.14 | **2.48** ± 0.23 | 2.03 | 2.20 | 2.38 | 3.4e-07 / 6.3e-07 | 3.4e-07 / 6.3e-07 |
| HRR_D_G | 17632.4 ± 1277.4 | 13476.2 ± 1028.4 | 7371.4 ± 54.5 | 1.31 ± 0.14 | **2.39** ± 0.17 | 1.65 | 1.60 | 2.37 | 3.0e-07 / 2.5e-06 | 2.2e-07 / 1.4e-06 |
| HRR_F_F | 19014.2 ± 1527.2 | 16661.0 ± 324.6 | 11709.3 ± 431.1 | 1.14 ± 0.09 | **1.62** ± 0.14 | 1.33 | 1.47 | 1.65 | 1.6e-07 / 5.9e-07 | 1.0e-07 / 5.9e-07 |
| HRR_G_D | 21312.7 ± 888.4 | 12659.1 ± 1036.6 | 7499.1 ± 28.6 | 1.68 ± 0.15 | **2.84** ± 0.12 | 2.13 | 2.03 | 2.80 | 2.2e-07 / 4.8e-07 | 1.5e-07 / 4.8e-07 |
| HRR_H_P | 14934.9 ± 1266.1 | 10442.2 ± 1283.5 | 5670.8 ± 117.3 | 1.43 ± 0.21 | **2.63** ± 0.23 | 1.84 | 1.94 | 2.59 | 1.4e-07 / 6.3e-07 | 1.4e-07 / 4.6e-07 |
| HRR_P_H | 14706.1 ± 1605.8 | 11868.7 ± 1014.4 | 5865.0 ± 181.8 | 1.24 ± 0.17 | **2.51** ± 0.28 | 1.71 | 2.00 | 2.48 | 2.4e-07 / 8.6e-07 | 1.7e-07 / 7.6e-07 |
| HRR_D_H | 30199.6 ± 3638.7 | 25203.7 ± 696.0 | 14266.8 ± 428.9 | 1.20 ± 0.15 | **2.12** ± 0.26 | 1.55 | 1.50 | 2.19 | 2.9e-07 / 1.2e-06 | 2.9e-07 / 1.2e-06 |
| HRR_F_G | 35507.1 ± 2422.2 | 28460.7 ± 654.5 | 14758.1 ± 459.7 | 1.25 ± 0.09 | **2.41** ± 0.18 | 1.70 | 1.61 | 2.41 | 2.6e-07 / 3.2e-06 | 1.8e-07 / 3.2e-06 |
| HRR_G_F | 33245.8 ± 1289.3 | 27392.9 ± 2026.0 | 15385.0 ± 328.8 | 1.21 ± 0.10 | **2.16** ± 0.10 | 1.69 | 1.56 | 2.13 | 1.8e-07 / 6.1e-07 | 8.0e-08 / 4.8e-07 |
| HRR_H_D | 28984.0 ± 121.5 | 24646.6 ± 703.1 | 13615.9 ± 270.7 | 1.18 ± 0.03 | **2.13** ± 0.04 | 1.44 | 1.45 | 2.14 | 1.7e-07 / 8.3e-07 | 1.7e-07 / 5.8e-07 |
| HRR_I_P | 25086.4 ± 3009.1 | 19236.2 ± 276.1 | 8897.5 ± 126.1 | 1.30 ± 0.16 | **2.82** ± 0.34 | 1.85 | 1.92 | 2.80 | 1.3e-07 / 4.7e-07 | 1.3e-07 / 4.7e-07 |
| HRR_P_I | 23838.6 ± 1602.9 | 20326.4 ± 377.4 | 9570.7 ± 245.0 | 1.17 ± 0.08 | **2.49** ± 0.18 | 1.61 | 1.76 | 2.46 | 3.0e-07 / 4.2e-07 | 3.0e-07 / 4.2e-07 |
| HRR_D_I | 46308.4 ± 4844.3 | 37844.4 ± 1383.8 | 19385.9 ± 603.5 | 1.22 ± 0.14 | **2.39** ± 0.26 | 1.71 | 1.70 | 2.43 | 1.4e-07 / 8.0e-07 | 1.6e-07 / 6.3e-07 |
| HRR_F_H | 57615.0 ± 7430.9 | 42534.9 ± 2267.2 | 18422.8 ± 1342.7 | 1.35 ± 0.19 | **3.13** ± 0.46 | 1.85 | 1.82 | 3.17 | 1.4e-07 / 2.8e-06 | 1.6e-07 / 1.6e-06 |
| HRR_G_G | 54849.5 ± 2950.9 | 43587.4 ± 679.0 | 19164.5 ± 685.1 | 1.26 ± 0.07 | **2.86** ± 0.18 | 1.58 | 1.60 | 2.84 | 1.6e-07 / 3.8e-07 | 1.6e-07 / 6.2e-07 |
| HRR_H_F | 50196.7 ± 1853.6 | 43645.9 ± 1163.4 | 17630.5 ± 410.2 | 1.15 ± 0.05 | **2.85** ± 0.12 | 1.54 | 1.57 | 2.81 | 2.1e-07 / 5.1e-07 | 2.1e-07 / 8.0e-07 |
| HRR_I_D | 43941.0 ± 2668.1 | 36101.1 ± 1364.5 | 19511.8 ± 588.6 | 1.22 ± 0.09 | **2.25** ± 0.15 | 1.72 | 1.55 | 2.34 | 2.2e-07 / 6.3e-07 | 2.2e-07 / 7.0e-07 |
| HRR_J_P | 37039.9 ± 411.2 | 29657.8 ± 1067.9 | 17496.7 ± 313.2 | 1.25 ± 0.05 | **2.12** ± 0.04 | 1.64 | 1.75 | 2.11 | 2.6e-07 / 9.5e-07 | 2.6e-07 / 6.2e-07 |
| HRR_P_J | 34106.2 ± 2654.9 | 29492.6 ± 666.9 | 17107.9 ± 555.5 | 1.16 ± 0.09 | **1.99** ± 0.17 | 1.48 | 1.61 | 1.98 | 1.4e-07 / 4.3e-07 | 1.4e-07 / 2.4e-07 |
| HRR_P_P_SAMECENTER | 748.0 ± 154.2 | 744.6 ± 78.0 | 656.2 ± 36.1 | 1.00 ± 0.23 | **1.14** ± 0.24 | 1.04 | 1.13 | 1.15 | 1.0e-07 / 1.8e-07 | 1.0e-07 / 1.8e-07 |
| HRR_D_P_SAMECENTER | 1363.9 ± 161.7 | 1312.7 ± 199.9 | 840.8 ± 50.4 | 1.04 ± 0.20 | **1.62** ± 0.22 | 0.99 | 1.06 | 1.57 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| HRR_P_D_SAMECENTER | 1334.7 ± 147.4 | 1284.6 ± 201.2 | 835.4 ± 84.2 | 1.04 ± 0.20 | **1.60** ± 0.24 | 1.04 | 1.11 | 1.58 | 1.3e-07 / 1.5e-07 | 1.3e-07 / 1.5e-07 |
| HRR_D_D_SAMECENTER | 1719.7 ± 120.4 | 1725.8 ± 199.9 | 1620.9 ± 91.6 | 1.00 ± 0.13 | **1.06** ± 0.10 | 0.98 | 1.02 | 0.99 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| HRR_F_P_SAMECENTER | 1668.5 ± 135.8 | 1663.7 ± 96.0 | 1685.3 ± 5.4 | 1.00 ± 0.10 | **0.99** ± 0.08 | 0.97 | 1.00 | 0.95 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| HRR_P_F_SAMECENTER | 1675.2 ± 93.0 | 1634.2 ± 62.5 | 1700.3 ± 103.7 | 1.03 ± 0.07 | **0.99** ± 0.08 | 0.99 | 1.01 | 1.02 | 1.5e-07 / 2.4e-07 | 1.5e-07 / 2.4e-07 |
| HRR_D_F_SAMECENTER | 2350.1 ± 162.3 | 2625.7 ± 369.0 | 2140.2 ± 97.8 | 0.90 ± 0.14 | **1.10** ± 0.09 | 0.98 | 0.96 | 1.12 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_F_D_SAMECENTER | 2193.3 ± 363.4 | 2613.9 ± 174.3 | 2117.2 ± 71.6 | 0.84 ± 0.15 | **1.04** ± 0.18 | 0.90 | 0.85 | 1.06 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_G_P_SAMECENTER | 2116.0 ± 212.1 | 2483.3 ± 199.8 | 2033.7 ± 57.5 | 0.85 ± 0.11 | **1.04** ± 0.11 | 0.82 | 0.92 | 1.06 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_P_G_SAMECENTER | 2298.8 ± 481.8 | 2223.6 ± 156.4 | 2080.1 ± 120.6 | 1.03 ± 0.23 | **1.11** ± 0.24 | 0.90 | 0.96 | 1.10 | 1.0e-07 / 1.6e-07 | 1.0e-07 / 1.6e-07 |
| HRR_D_G_SAMECENTER | 3474.1 ± 293.5 | 4226.3 ± 164.6 | 3111.2 ± 68.9 | 0.82 ± 0.08 | **1.12** ± 0.10 | 0.95 | 1.08 | 1.10 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_F_F_SAMECENTER | 3774.1 ± 144.9 | 4309.1 ± 294.0 | 3190.6 ± 60.6 | 0.88 ± 0.07 | **1.18** ± 0.05 | 0.92 | 1.17 | 1.15 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_G_D_SAMECENTER | 3676.0 ± 188.7 | 3751.3 ± 154.9 | 3079.0 ± 49.8 | 0.98 ± 0.06 | **1.19** ± 0.06 | 1.01 | 1.20 | 1.19 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_H_P_SAMECENTER | 3341.4 ± 192.1 | 4206.3 ± 221.3 | 2863.8 ± 88.0 | 0.79 ± 0.06 | **1.17** ± 0.08 | 0.88 | 1.10 | 1.15 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_P_H_SAMECENTER | 3507.3 ± 132.7 | 3403.0 ± 90.2 | 2903.0 ± 126.1 | 1.03 ± 0.05 | **1.21** ± 0.07 | 0.97 | 1.25 | 1.21 | 1.0e-07 / 4.0e-07 | 8.3e-08 / 4.0e-07 |
| HRR_D_H_SAMECENTER | 5590.0 ± 591.3 | 6044.7 ± 353.0 | 4827.1 ± 63.0 | 0.92 ± 0.11 | **1.16** ± 0.12 | 0.93 | 1.13 | 1.15 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_F_G_SAMECENTER | 6299.2 ± 803.4 | 6581.2 ± 760.5 | 4947.7 ± 99.3 | 0.96 ± 0.16 | **1.27** ± 0.16 | 0.95 | 1.16 | 1.25 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_G_F_SAMECENTER | 6877.6 ± 527.1 | 7113.1 ± 76.4 | 4971.4 ± 83.0 | 0.97 ± 0.07 | **1.38** ± 0.11 | 0.96 | 1.22 | 1.37 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_H_D_SAMECENTER | 6109.7 ± 760.5 | 6489.9 ± 735.1 | 4787.2 ± 104.1 | 0.94 ± 0.16 | **1.28** ± 0.16 | 0.93 | 1.16 | 1.27 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_I_P_SAMECENTER | 6287.4 ± 324.4 | 5771.7 ± 252.9 | 4501.2 ± 132.5 | 1.09 ± 0.07 | **1.40** ± 0.08 | 1.03 | 1.19 | 1.38 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_P_I_SAMECENTER | 6215.3 ± 447.5 | 6403.4 ± 236.6 | 4564.5 ± 62.0 | 0.97 ± 0.08 | **1.36** ± 0.10 | 1.01 | 1.18 | 1.35 | 9.2e-08 / 2.7e-07 | 1.2e-07 / 2.7e-07 |
| HRR_D_I_SAMECENTER | 12535.4 ± 1174.1 | 13255.0 ± 620.6 | 6907.4 ± 85.5 | 0.95 ± 0.10 | **1.81** ± 0.17 | 1.38 | 1.78 | 1.71 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_F_H_SAMECENTER | 12390.6 ± 1366.8 | 12463.3 ± 1618.4 | 7129.6 ± 208.6 | 0.99 ± 0.17 | **1.74** ± 0.20 | 1.33 | 1.73 | 1.65 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_G_G_SAMECENTER | 13218.7 ± 687.4 | 13039.0 ± 478.5 | 7405.3 ± 358.0 | 1.01 ± 0.06 | **1.79** ± 0.13 | 1.44 | 1.90 | 1.80 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_H_F_SAMECENTER | 12307.2 ± 1553.8 | 12958.2 ± 609.6 | 7319.3 ± 96.2 | 0.95 ± 0.13 | **1.68** ± 0.21 | 1.24 | 1.60 | 1.74 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_I_D_SAMECENTER | 11463.7 ± 276.5 | 12366.3 ± 1355.7 | 6806.9 ± 388.7 | 0.93 ± 0.10 | **1.68** ± 0.10 | 1.35 | 1.77 | 1.67 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_J_P_SAMECENTER | 11646.2 ± 124.3 | 12371.4 ± 669.9 | 6518.9 ± 357.8 | 0.94 ± 0.05 | **1.79** ± 0.10 | 1.36 | 1.71 | 1.74 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |
| HRR_P_J_SAMECENTER | 11791.7 ± 440.4 | 12256.4 ± 577.9 | 6477.6 ± 15.1 | 0.96 ± 0.06 | **1.82** ± 0.07 | 1.26 | 1.75 | 1.75 | 1.8e-07 / 3.3e-07 | 2.0e-07 / 3.8e-07 |

## Appendix A. Prompts and console output

Every prompt of the round 2 session and all text I printed to the console, in order. Tool calls and their output (shell commands, compiler and benchmark output, file edits) are not included; the raw session log has them. Each message is preceded by its time stamp. Notes:

* The session began with the `/effort` command (effort level set to xhigh), which is not a prompt.
* Between prompts 2 and 3 the session's context filled up and was continued from an automatic summary. The summary is not reproduced; the messages before and after it are.
* Prompts 1 and 2 and the replies to them are taken from the session log. The log turned out not to record every message: several of my replies to prompt 3 were missing from it, so those are copied from the conversation itself, up to the point where this report was committed, and a few short progress messages may also be missing for prompts 1 and 2. The final reply to prompt 3 (which reports the commit) came after the commit and is not included. The replies to prompt 3 are numbered instead of time-stamped.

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
