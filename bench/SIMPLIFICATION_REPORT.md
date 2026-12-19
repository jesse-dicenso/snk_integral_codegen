# Round 2 of the frame-rotation branch: a simpler generator, vectorized without OpenMP flags — EXPERIMENTAL

> Prototype branch `frame_rotation`, not to be merged. All timings on an AMD Threadripper 9960X (Zen 5), GCC
> 15.2.1, with the grid-suite protocol. Do not use the generated kernels in production before validating them in the
> host code.
>
> Names since this report: `HRR_FR_<A>_<B>` is now `FR_<A>_<B>` (`generate_fr`, without the keyword `frame_rotation`);
> `snk_kernel_id()` is `get_kernel_id_opt()`.

Contents: [1. Summary](#1-summary) · [2. What changed](#2-what-changed) · [3. Verification](#3-verification) · [4. Benchmark protocol](#4-benchmark-protocol) · [5. Results](#5-results) · [6. The generator options, timed](#6-the-generator-options-timed) · [7. Kernel choice: rules and switch](#7-kernel-choice-rules-and-switch) · [8. Export](#8-export) · [9. Generation, compile cost and code size](#9-generation-compile-cost-and-code-size) · [10. Observations and possible next steps](#10-observations-and-possible-next-steps) · [11. Prompts and console output](#11-prompts-and-console-output)

## 1. Summary

**What was asked.** The user's paper (arXiv 2610.21075) puts same-center integrals at about 15% of all integrals
for linear alkanes and under 5% for diamond clusters, so the user asked to simplify the generator further:
* remove the solid-harmonic (SHG) same-center kernels and the fused frame-rotation VRR kernels, keep the HRR_FR
  kernels (named `HRR_FR_A_B`), drop the redundant `OS_` prefix;
* remove the path search if its gain (about 5% in round 4) is not significant (Claude recommended removing it; the
  user agreed);
* review the code for dead code and simplifications in the original generator's style;
* make every grid loop of every kernel vectorize with GCC at `-O3 -march=native`, without `-ffast-math` and without
  `-fopenmp-simd`, and time with `-ffast-math` but without `-fopenmp-simd`;
* keep the generator options for now, but time every method on the grid, as operation counts are not always reliable;
* regenerate every kernel, the switch and the kernel-id function; benchmark at 128 and 192 points; full report.

**What was done.**

* **Removed:** `shg.py`, `pathsearch.py` and its 107 stored plans, `VRR_*_FR`, and the code only they used. The
  generator shrank from 2,707 to 1,831 lines (the original: 774). After the removals and the review, all 746 kernels
  of a reference set (1,492 files) were byte-identical to the previous generator with the plan lookup disabled.
* **Names:** `VRR_<A>_<B>[_SAMECENTER]`, `HRR_<A>_<B>[_SAMECENTER]`, `HRR_FR_<A>_<B>`; no prefix anywhere.
* **Vectorization without OpenMP flags** (section 2.4). Without `-fopenmp-simd` GCC ignored the kernels'
  `#pragma omp simd` and left most grid loops scalar. Now:
  * every grid loop carries `SNK_SIMD` (`#pragma GCC ivdep` for GCC, `#pragma omp simd` otherwise);
  * loops that would exceed GCC's limit of 1000 memory references are split (12 large same-center kernels; this
    also fixes the frame-rotation round's scalar same-center HRR step, 12x slower than VRR at nprim 1);
  * copy loops that GCC turns into `memcpy` calls are gone: the last primitive of a VRR tile writes the integrals,
    and small batches run on a partial tile.

  `bench/veccheck.py` (new) confirms it from GCC's own report: every grid loop of all 1,252 generated kernels (the
  defaults and every forced option) and of the 235 exported ones is vectorized.
* **Benchmarks** (C16 grid, 116 pairs, 4 runs, 128 and 192 points, flags without `-fopenmp-simd`):
  * main set: final kernels, previous kernels (`f413f1e`) and original kernels;
  * every forced option at 192 points;
  * nprim 3–5 for the different-center pairs.
* **Kernel choice.** Bit 3 of the kernel id means HRR_FR (different centers only). The rules are unchanged for
  different centers; for the same center they are VRR at nprim 1, HRR from 2. Switch: 346 labels, 235 kernels. The
  export is in `/home/j1438/berkeley/integral_optimizations/CODEGEN_{VRR,HRR,HRR_FR}/` with `include.h`, `cmake.txt`
  and `kernel_switch.C`.

**Results** (192 points; geometric means over the pairs, FP64 / FP32):

| | nprim 1 | nprim 2 | nprim 10 | nprim 30 |
| --- | --- | --- | --- | --- |
| different centers: HRR_FR / the faster OS kernel | 0.34 / 0.32 | 0.60 / 0.57 | **1.50 / 1.46** | **2.16 / 2.14** |
| different centers: VRR / PREV_VRR (what the stored plans were worth) | 0.96 / 0.96 | 0.97 / 0.97 | 0.96 / 0.96 | 0.96 / 0.97 |
| different centers: HRR / PREV_HRR | 0.94 / 0.94 | 0.91 / 0.92 | 0.93 / 0.95 | 0.93 / 0.95 |
| same center: HRR / VRR | 0.84 / 0.77 | 1.39 / 1.33 | 1.78 / 1.84 | 1.91 / 1.97 |
| same center: HRR / PREV_HRR | 1.37 / 1.18 | 1.34 / 1.18 | 1.24 / 1.12 | 1.15 / 1.08 |
| fastest kernel / the original generator's, different centers | 1.80 / 1.81 | 1.63 / 1.63 | 2.43 / 2.37 | 3.55 / 3.52 |
| fastest kernel / the original generator's, same center | 1.12 / 1.14 | 1.42 / 1.37 | 1.61 / 1.48 | 1.61 / 1.49 |

* **Path search, measured now.** It was worth nothing up to LA + LB = 4 and grew with L. At LA + LB = 8 it gave
  7–12% for VRR and 7–21% for the OS HRR kernels. Over all pairs it gave 3–4% (VRR) and 5–9% (HRR; up to 6% at 128
  points), as in round 4.
* **Same center.** The six large pairs (I|H, J|G, I|I, J|H, K|G, L|F) are now vectorized: HRR is 1.6–30x faster than
  before (3.5–30x at nprim 1–2), and VRR at nprim ≥ 2 is 2.3–11x faster.
* **Generator options** (section 6). The operation-count choices hold up: no forced option beats the default
  consistently except `method='dag'` for three same-center VRR kernels (SP|P, F|S, K|SP: 1.14–1.39x). Identical
  kernels differ by more than 10% in 2.1% of the cases (layout noise).
* **Rules.** The chosen kernel reaches 99.4% (128 points) and 99.7% (192) of the fastest one, and 99.2% / 99.5% on
  realistic cases.
* **Accuracy.** Every kernel passes the grid-suite check: 19,392 + 21,888 + 5,760 comparisons, 0 failed.
  `regress.py`: 2,044 comparisons, 0 failures. `frame.py --check`: exact.
* **Costs.** Compile time grew for HRR (2.3x) and HRR_FR (2,271 CPU-s for the 42 kernels), because of the
  partial-tile instantiation and loops that are now vectorized. Code size grew for HRR kernels (2.5x), from the
  small-batch path (section 9).

## 2. What changed

### 2.1 Removed: SHG, VRR_FR, path search

| removed | what it was | why |
| --- | --- | --- |
| `shg.py`, `shg=True`, `generate_vrr_shg` / `generate_hrr_shg` | the solid-harmonic same-center kernels `VRR_*_SAMECENTER_SHG`, `HRR_*_SAMECENTER_SHG` | same-center integrals are only about 15% (linear alkanes, the best case) and under 5% (diamond clusters) of all integrals (arXiv 2610.21075), so their speedups give little in practice |
| `frame.fused_body`, the fused branch of `generate_fr`, `VRR_*_FR` | the frame rotation done per primitive | never the fastest kernel (frame-rotation round, section 6) |
| `pathsearch.py`, `paths/` (107 plans), the rr_* / `build_RR_dag` section of `recurrences.py`, the plan candidates in `codegen.py` | the searched recursion plans of round 4 (different-center VRR / HRR kernels) | about 5% in round 4; now measured at 4% (VRR) and 5–9% (HRR) (section 5.2), for about 600 lines and a search tool |

Nothing else in the generator depended on them. The options `method`, `hrr_method`, `store_order`,
`greedy_min_live` and `tile_bytes` stay (the user's choice); section 6 times each of their values.

### 2.2 Names

* The frame-rotation kernels are `HRR_FR_<A>_<B>` (were `HRR_<A>_<B>_FR`): file, function, header guard and helpers
  (`HRR_FR_<A>_<B>_{frame,setup,coords,prim,fin,tile}`). `frame_rotation=True` is a keyword of `generate_hrr` only.
* Every name is now `<kind>_<A>_<B>[_SAMECENTER]` with kind `VRR`, `HRR` or `HRR_FR` (`switch_gen.kernel_name`,
  `common.kernel_name`).
* No `OS_` prefix: `switch_gen.py` lost `--prefix`; the export uses the generator's names.

### 2.3 Review (the original generator's style)

* `codegen.py`:
  * `write_vrr_kernel` (one caller left) is folded back into `generate_vrr`, which again writes its kernel like
    the original's (`cse_repls`, `cse_exprs`, `func_name`, `need_coeff_ratios`, `Nmax`).
  * `generate_fr(kind, ...)` became `generate_hrr_fr`, next to `generate_hrr`; `_check_kind` is gone (one check in
    `generate_hrr`).
  * `vrr_cse_exprs` lost its `extra` candidates, `vrr_kernel_exprs` / `hrr_kernel_exprs` their plan candidates;
    `hrr_fr_exprs` builds the HRR_FR bodies (also for `opcount.py`).
  * A duplicated section banner was removed.
* `recurrences.py`: the path-search section (about 130 lines), `vrr_target_blocks` (only `shg.py` and the plans used
  it) and the unused `on_A=False` branch of `build_HGP_dag` are gone.
* `frame.py`: `fused_body`, the untiled branch of `pt_fn` and the fused part of `--check` are gone.
* `codestrings.py`, `multishells.py`: unchanged.

Checked with a reference set made by the previous generator with the plan lookup disabled: all 746 kernels (1,492
files: every switch kernel at defaults and the `regress.py` pairs under nine option settings) were byte-identical
after these steps, apart from the HRR_FR names.

### 2.4 Every grid loop vectorizes with GCC without OpenMP flags

The kernels relied on `#pragma omp simd`, which GCC ignores without `-fopenmp-simd` / `-fopenmp`. Compiled with
`-O3 -march=native` alone, most grid loops were not vectorized. Three causes, three changes:

1. **Aliasing.** Every output row is a `__restrict` local pointer derived from one argument; GCC does not take
   that as independence and would need a runtime alias check per pair of rows (HRR D|P: 171 checks, the limit is 15,
   `--param vect-max-version-for-alias-checks`). Every grid loop is now preceded by `SNK_SIMD`, defined at the top
   of each kernel file:

   ```cpp
   #ifndef SNK_SIMD
   #if defined(__GNUC__) && !defined(__clang__)
   #define SNK_SIMD _Pragma("GCC ivdep")
   #else
   #define SNK_SIMD _Pragma("omp simd")
   #endif
   #endif
   ```

   `GCC ivdep` asserts that the iterations are independent (true by construction: each output row is written by
   one statement, the inputs are only read) and is honored at `-O3` without flags. It cannot be combined with
   `omp simd` (GCC rejects the pair in either order with `-fopenmp-simd`), hence the macro.
2. **More than 1000 memory references in one loop.** GCC does not vectorize such a loop at all
   (`--param loop-max-datarefs-for-datadeps`), with or without pragmas. This is why the same-center HRR relabel
   step of I|H, J|G, I|I, J|H, K|G, L|F ran scalar in the frame-rotation round (12x slower than VRR at nprim 1), and
   it also hit the accumulating bodies of the same-center VRR kernels of these pairs. A grid loop whose references
   (stores, accumulated loads, input loads, counted again after every store as GCC must reload them) would exceed
   `MAX_DATAREFS` = 900 is now written as several loops over the same points (`codegen.split_loops`), each with the
   temporaries its stores need (recomputed where shared). This splits 12 kernels in two: the VRR and HRR same-center
   kernels of those six pairs.
3. **Copy loops become `memcpy` calls.** Without the OpenMP pragma GCC turns a loop that only copies one row into
   a library call (loop distribution); per row and per tile this would have been thousands of small calls (VRR
   G|G: about 5,400 per kernel call). Changes:
   * the VRR tile is no longer copied out: the last primitive of a tile adds the tile to its contribution and
     writes the integrals (template parameter `MODE` 0 / 1 / 2 of the per-primitive helper); this also saves a pass
     over the outputs;
   * the same-center relabel stays one straight-line loop over all integrals (several rows read the same base row,
     which GCC does not distribute), split as in 2.;
   * small batches (fewer points than one tile) no longer copy their inputs into a padded tile: VRR kernels take
     the untiled path, HRR / HRR_FR kernels run the per-primitive body once on a partial tile with a runtime trip
     count (and HRR_FR computes the coords of those points only). A padded copy with conditional loads
     (`g < gb_size ? src[g] : 0`) was tried and also failed: GCC splits it at `g < gb_size` into a `memcpy` and a
     `memset`. The partial tile costs code (one more instantiation of the body for HRR kernels, section 9), not time
     (it only runs for batches smaller than a tile). Its tile is zero-initialized, as GCC otherwise warns
     (`-Wmaybe-uninitialized`) about the unwritten points it never reads.

`bench/veccheck.py` (new) compiles each kernel on its own with `-fopt-info-vec-optimized-missed` and passes it only if
every grid loop (every `for (int g ...)` loop of the file) has a "loop vectorized" message and no "couldn't vectorize
loop" message. Results, `g++ -std=c++11 -O3 -march=native` (GCC 15.2.1), no `-ffast-math`, no OpenMP flags:

| set | kernels | grid loops | not vectorized |
| --- | --- | --- | --- |
| this generator, defaults (every grid-suite kernel) | 230 | 402 | 0 |
| this generator, every forced option of section 6 | 1,022 | 1,708 | 0 |
| the export (section 8) | 235 | 411 | 0 |
| original generator (`f15df00`, `omp simd` replaced by `GCC ivdep`) | 188 | 448 | 12 kernels (the six large same-center pairs, VRR and HRR: more than 1000 references) |
| previous generator (`f413f1e`, `omp simd` replaced by `GCC ivdep`) | 188 | 680 | 188 kernels: the small-batch padding loop of every kernel (nested loop) and its copies (`memcpy`); 13 kernels also a main loop (the six large same-center pairs and VRR N\|SP) |

Vectorized loops with a runtime trip count keep a scalar remainder for the last few points (GCC vectorizes the
remainder with 256- and 128-bit vectors first); the scalar arithmetic instructions `veccheck.py` counts come from
these remainders and the per-call / per-primitive setup.

### 2.5 Bench scripts

* `common.py`: kinds VRR, HRR, HRR_FR; `kernel_name(kind, A, B, sc)`; `export_generator` exports every file of a
  commit outside `bench/` (older generators need `shg.py`, `pathsearch.py` and `paths/`).
* `grid_suite.py`: `--types` (a comma list or the sets `main` and `methods`); kernel types `PREV_VRR` / `PREV_HRR`
  (the generator before this round, `f413f1e`) and one type per forced option (`VRR_CSE`, `HRR_STEP_DAG`, ...); the
  generator kwargs of a variant are passed (they were not: every earlier type used the defaults); the sources of
  the original and previous generators get `GCC ivdep` in place of `omp simd` (`PRAGMA_SWAP`), so that they are
  vectorized as in their rounds; default work / results directories `grid_work/simp`, `results/zen5/simplified`.
* `sweep.py`: variants `prev`, `ng_hrr_cse`, `ng_hrr_dag`; `DEFAULT_FLAGS` = `-std=c++11 -O3 -march=native
  -ffast-math` (no `-fopenmp-simd`).
* `regress.py`: VRR, HRR, HRR_FR lists (the SHG / VRR_FR ones removed); flags `-std=c++11 -O2 -Wall
  -Wno-unknown-pragmas -Wno-unused-variable`.
* `grid_summary.py`: the tables of this report (`--methods` for section 6); `grid_table.py`: the new types;
  `opcount.py`: VRR, HRR, HRR_FR.
* `veccheck.py`: new (section 2.4).

### 2.6 Line counts

| file | before (`f413f1e`) | after | original generator (`f15df00`) |
| --- | --- | --- | --- |
| `codegen.py` | 958 | 901 | 379 |
| `recurrences.py` | 468 | 335 | 282 |
| `frame.py` | 553 | 528 | – |
| `shg.py` | 190 | – | – |
| `pathsearch.py` | 471 | – | – |
| `codestrings.py` | 40 | 40 | 86 |
| `multishells.py` | 27 | 27 | 27 |
| **generator** | **2,707** | **1,831** | **774** |
| `main.py` | 143 | 129 | 7 |
| `switch_gen.py` | 217 | 212 | – |
| `bench/*.py`, `grid_harness.h` | 2,111 | 2,275 (`veccheck.py` new) | – |
| `paths/*.json` | 107 files | – | – |

`codegen.py` lost about 170 lines to the removals and gained about 110 for the vectorization (loop splitting, the
last-primitive write, the partial tile).

## 3. Verification

| check | result |
| --- | --- |
| byte identity after the removals and the review (stage 2), 746 kernels / 1,492 files against the previous generator with the plan lookup disabled, HRR_FR names mapped | 0 different |
| `python frame.py --check` (HRR_FR bodies of 55 pairs and multishells, 50 digits, against the OS recurrence) | worst relative error 4.1e-50 |
| `bench/regress.py` (VRR, HRR, HRR_FR, nine settings, nprim 1 and 3, float and double, NaN-prefilled outputs, `-O2 -Wall`) | 2,044 comparisons, 0 failures, no warnings; worst relative error 2.1e-15 (double, HRR_FR), 5.1e-7 (float, HRR_FR) |
| `bench/veccheck.py` | section 2.4: every grid loop of every kernel of this generator vectorized |
| grid-suite check (every kernel against the original VRR kernel in long double, two batches, limits as before) | main set 19,392 comparisons, 0 failed; methods set 21,888 comparisons, 0 failed; nprim 3–5 5,760 comparisons, 0 failed |
| dispatch test (every switch label called through the compiled switch on the C16 grid inputs, checked like the grid suite) | all 322 labels, 128 and 192 points, nprim 1, 2, 10: 7,728 comparisons, 0 failed |
| id test (`snk_kernel_id()` against the rules on every case at 128 and 192 points, every in-range id a label, edge cases) | 1,856 rule cases, 0 mismatches; 4,720 in-range calls per size, all labels; edge cases and the S\|S block correct |
| export: sources identical to the tested ones, every file compiled (`-O3 -march=native -Wall -Wextra`) and linked with the switch | 470 files identical; 235 kernels compiled (only `-Wunused-parameter` from `-Wextra`) and linked; id spot checks correct |

Largest error of each kernel type in the grid-suite check (relative to the largest integral of the batch, 192
points; 128 points in parentheses where larger):

| kernel | different centers FP64 | FP32 | same center FP64 | FP32 |
| --- | --- | --- | --- | --- |
| VRR | 6.1e-15 (8.3e-15) | 2.8e-6 (5.6e-6) | 9.8e-15 | 2.4e-6 |
| HRR | 9.3e-15 (1.5e-14) | 4.5e-6 (8.2e-6) | 9.8e-15 | 2.4e-6 |
| HRR_FR | 6.2e-15 (7.9e-15) | 4.2e-6 (5.6e-6) | – | – |
| PREV_VRR | 3.2e-15 (5.5e-15) | 1.7e-6 (2.4e-6) | 9.8e-15 | 2.4e-6 |
| PREV_HRR | 7.2e-15 (1.3e-14) | 3.1e-6 (6.3e-6) | 9.8e-15 | 2.4e-6 |
| ORIG_VRR | 3.0e-15 | 1.7e-6 | 8.2e-15 | 9.7e-7 |
| ORIG_HRR | 1.1e-14 (1.6e-14) | 4.4e-6 (6.8e-6) | 8.2e-15 | 9.7e-7 |

The different-center VRR kernels are a little less accurate than with the stored plans (6.1e-15 vs 3.2e-15 FP64;
the 'hgp' and 'dag' recurrences instead of the searched paths), well within the limits (1e-11 / 1e-4, or 10x the
original kernel).

## 4. Benchmark protocol

The grid suite of the frame-rotation round (`bench/README.md`), with these differences:

* **Flags** `-std=c++11 -O3 -march=native -ffast-math` (GCC 15.2.1): no `-fopenmp-simd` (the user's choice). The
  frame-rotation round's numbers were measured with it and are not directly comparable.
* **Batch sizes** 128 and 192 (the user's choice); 4 runs at the same time on CPUs 2, 8, 14, 20; nprim 1, 2, 10, 30;
  116 pairs (42 different-center with LA + LB ≤ 8, 74 same-center with LA + LB ≤ 12, SP and SS multishells).
* **Main set** (606 kernels): `VRR`, `HRR`, `HRR_FR` (this round), `PREV_VRR`, `PREV_HRR` (the generator before
  this round, `f413f1e` = the generator of `5eb8fe3`: path search, the old relabel step, the padded small batches),
  `ORIG_VRR`, `ORIG_HRR` (original generator). The original and previous kernels get `GCC ivdep` in place of `omp
  simd` (otherwise most of their loops would not be vectorized under these flags).
* **Methods set** (1,368 kernels, 192 points): every forced option of section 6 with the defaults and `ORIG_VRR`
  (the check's reference).
* **nprim 3, 4, 5** (different centers, 128 and 192 points): the main set's executables, to place the
  frame-rotation thresholds.
* Run times: main set 38 min, methods set 30 min, nprim 3–5 4 min.

## 5. Results

Speeds are integrals per second; ratios are geometric means over the pairs [min .. max]. OS = the faster of VRR and
HRR; BEST = the fastest of VRR, HRR, HRR_FR; PREV = the faster of PREV_VRR and PREV_HRR (the previous generator's OS
kernels; its HRR_FR is not in the set, so BEST / PREV at nprim 10 and 30 mostly shows HRR_FR against OS); ORIG = the
faster original kernel.

### 5.1 Batches of 192 points

**different centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | HRR_FR / OS | VRR / PREV_VRR | HRR / PREV_HRR | BEST / PREV | BEST / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.34 [0.19 .. 0.60] | 0.96 [0.87 .. 1.03] | 0.94 [0.75 .. 1.18] | 0.96 [0.85 .. 1.03] | 1.80 [0.98 .. 4.43] | PREV_VRR 28, VRR 8, PREV_HRR 5, ORIG_VRR 1 |
| 1 | FP32 | 0.32 [0.20 .. 0.56] | 0.96 [0.84 .. 1.05] | 0.94 [0.79 .. 1.20] | 0.96 [0.84 .. 1.05] | 1.81 [0.97 .. 4.47] | PREV_VRR 32, VRR 6, PREV_HRR 4 |
| 2 | FP64 | 0.60 [0.35 .. 1.05] | 0.97 [0.86 .. 1.04] | 0.91 [0.67 .. 1.08] | 0.94 [0.67 .. 1.04] | 1.63 [0.97 .. 3.15] | PREV_VRR 23, PREV_HRR 9, VRR 7, ORIG_VRR 3 |
| 2 | FP32 | 0.57 [0.38 .. 0.95] | 0.97 [0.87 .. 1.03] | 0.92 [0.71 .. 1.12] | 0.95 [0.71 .. 1.03] | 1.63 [0.97 .. 3.18] | PREV_VRR 22, VRR 9, PREV_HRR 9, ORIG_VRR 2 |
| 10 | FP64 | 1.50 [0.92 .. 2.74] | 0.96 [0.85 .. 1.11] | 0.93 [0.75 .. 1.06] | 1.43 [0.80 .. 2.63] | 2.43 [1.26 .. 5.30] | HRR_FR 38, PREV_HRR 4 |
| 10 | FP32 | 1.46 [0.98 .. 2.50] | 0.96 [0.74 .. 1.11] | 0.95 [0.78 .. 1.06] | 1.39 [0.78 .. 2.40] | 2.37 [1.33 .. 4.30] | HRR_FR 39, PREV_HRR 3 |
| 30 | FP64 | 2.16 [1.44 .. 4.10] | 0.96 [0.84 .. 1.07] | 0.93 [0.79 .. 1.07] | 2.04 [1.38 .. 3.59] | 3.55 [1.55 .. 7.95] | HRR_FR 42 |
| 30 | FP32 | 2.14 [1.32 .. 3.76] | 0.97 [0.75 .. 1.16] | 0.95 [0.80 .. 1.06] | 2.04 [1.37 .. 3.34] | 3.52 [1.70 .. 6.97] | HRR_FR 42 |

**same centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | HRR / VRR | VRR / PREV_VRR | HRR / PREV_HRR | BEST / PREV | BEST / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.84 [0.58 .. 1.28] | 1.00 [0.81 .. 1.25] | 1.37 [0.95 .. 14.32] | 1.00 [0.85 .. 1.19] | 1.12 [0.82 .. 2.11] | PREV_VRR 27, VRR 23, ORIG_VRR 17, PREV_HRR 4, HRR 3 |
| 1 | FP32 | 0.77 [0.53 .. 1.40] | 1.00 [0.88 .. 1.13] | 1.18 [0.85 .. 5.18] | 1.00 [0.88 .. 1.13] | 1.14 [0.80 .. 2.48] | PREV_VRR 30, VRR 28, ORIG_VRR 11, HRR 3, PREV_HRR 2 |
| 2 | FP64 | 1.39 [0.99 .. 2.48] | 1.10 [0.87 .. 2.83] | 1.34 [0.89 .. 11.50] | 1.15 [0.89 .. 6.22] | 1.42 [0.93 .. 6.51] | HRR 27, PREV_HRR 20, VRR 12, PREV_VRR 10, ORIG_VRR 5 |
| 2 | FP32 | 1.33 [0.67 .. 2.31] | 1.15 [0.93 .. 5.62] | 1.18 [0.89 .. 4.41] | 1.11 [0.89 .. 4.41] | 1.37 [0.96 .. 4.57] | HRR 26, PREV_HRR 19, VRR 14, PREV_VRR 9, ORIG_VRR 6 |
| 10 | FP64 | 1.78 [1.05 .. 3.12] | 1.15 [0.84 .. 5.58] | 1.24 [0.96 .. 5.62] | 1.16 [0.88 .. 5.62] | 1.61 [0.95 .. 6.14] | HRR 28, PREV_HRR 20, VRR 12, PREV_VRR 11, ORIG_VRR 3 |
| 10 | FP32 | 1.84 [1.05 .. 3.26] | 1.20 [0.79 .. 10.21] | 1.12 [0.95 .. 2.54] | 1.07 [0.82 .. 2.54] | 1.48 [0.89 .. 3.10] | PREV_HRR 24, HRR 24, PREV_VRR 14, VRR 10, ORIG_VRR 2 |
| 30 | FP64 | 1.91 [1.12 .. 3.79] | 1.18 [0.86 .. 6.06] | 1.15 [0.96 .. 3.06] | 1.10 [0.91 .. 3.06] | 1.61 [0.94 .. 3.70] | HRR 26, PREV_HRR 21, VRR 15, PREV_VRR 7, ORIG_VRR 4, ORIG_HRR 1 |
| 30 | FP32 | 1.97 [1.15 .. 4.04] | 1.23 [0.77 .. 11.07] | 1.08 [0.95 .. 1.73] | 1.05 [0.83 .. 1.73] | 1.49 [0.83 .. 3.13] | HRR 26, PREV_HRR 22, PREV_VRR 14, VRR 10, ORIG_VRR 2 |

### 5.2 Batches of 128 points

**different centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | HRR_FR / OS | VRR / PREV_VRR | HRR / PREV_HRR | BEST / PREV | BEST / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.32 [0.15 .. 0.58] | 0.97 [0.85 .. 1.04] | 1.02 [0.72 .. 1.61] | 0.97 [0.82 .. 1.04] | 1.95 [0.98 .. 4.83] | PREV_VRR 32, VRR 8, ORIG_VRR 1, PREV_HRR 1 |
| 1 | FP32 | 0.31 [0.18 .. 0.53] | 0.96 [0.84 .. 1.02] | 0.96 [0.82 .. 1.23] | 0.96 [0.84 .. 1.02] | 1.81 [0.93 .. 4.50] | PREV_VRR 31, PREV_HRR 5, VRR 4, ORIG_VRR 2 |
| 2 | FP64 | 0.58 [0.30 .. 1.04] | 0.96 [0.85 .. 1.04] | 0.97 [0.67 .. 1.42] | 0.96 [0.67 .. 1.04] | 1.69 [0.95 .. 3.31] | PREV_VRR 23, VRR 9, PREV_HRR 7, ORIG_VRR 2, HRR 1 |
| 2 | FP32 | 0.56 [0.36 .. 0.89] | 0.97 [0.86 .. 1.05] | 0.94 [0.71 .. 1.12] | 0.95 [0.71 .. 1.06] | 1.63 [0.96 .. 3.12] | PREV_VRR 21, PREV_HRR 10, VRR 7, ORIG_VRR 2, HRR 2 |
| 10 | FP64 | 1.47 [0.80 .. 2.75] | 0.96 [0.86 .. 1.11] | 0.95 [0.75 .. 1.10] | 1.41 [0.75 .. 2.58] | 2.49 [1.32 .. 5.34] | HRR_FR 37, PREV_HRR 4, PREV_VRR 1 |
| 10 | FP32 | 1.44 [0.97 .. 2.44] | 0.95 [0.72 .. 1.11] | 0.95 [0.77 .. 1.06] | 1.37 [0.77 .. 2.33] | 2.38 [1.34 .. 4.15] | HRR_FR 37, PREV_HRR 5 |
| 30 | FP64 | 2.13 [1.48 .. 4.12] | 0.96 [0.84 .. 1.07] | 0.94 [0.78 .. 1.07] | 2.03 [1.25 .. 3.61] | 3.68 [1.63 .. 8.06] | HRR_FR 42 |
| 30 | FP32 | 2.13 [1.31 .. 3.71] | 0.96 [0.75 .. 1.17] | 0.95 [0.80 .. 1.06] | 2.03 [1.36 .. 3.27] | 3.55 [1.73 .. 6.86] | HRR_FR 42 |

**same centers** (geometric mean over the pairs [min .. max]; wins: cases where the kernel is the fastest)

| nprim | precision | HRR / VRR | VRR / PREV_VRR | HRR / PREV_HRR | BEST / PREV | BEST / ORIG | wins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FP64 | 0.86 [0.45 .. 1.25] | 1.00 [0.89 .. 1.22] | 1.31 [0.93 .. 9.21] | 1.01 [0.89 .. 1.23] | 1.21 [0.91 .. 2.56] | PREV_VRR 26, VRR 20, ORIG_VRR 12, HRR 9, PREV_HRR 5, ORIG_HRR 2 |
| 1 | FP32 | 0.83 [0.57 .. 1.36] | 0.99 [0.90 .. 1.08] | 1.51 [0.87 .. 30.53] | 1.00 [0.91 .. 1.09] | 1.16 [0.84 .. 2.60] | PREV_VRR 27, VRR 26, ORIG_VRR 14, HRR 6, PREV_HRR 1 |
| 2 | FP64 | 1.52 [0.72 .. 2.49] | 1.14 [0.97 .. 4.17] | 1.30 [0.92 .. 8.44] | 1.18 [0.92 .. 8.44] | 1.45 [0.94 .. 6.75] | HRR 24, PREV_HRR 19, VRR 12, PREV_VRR 11, ORIG_VRR 6, ORIG_HRR 2 |
| 2 | FP32 | 1.41 [0.69 .. 2.31] | 1.17 [0.94 .. 6.27] | 1.49 [0.89 .. 25.16] | 1.22 [0.89 .. 12.73] | 1.55 [0.97 .. 15.11] | HRR 27, PREV_HRR 19, VRR 15, PREV_VRR 10, ORIG_VRR 3 |
| 10 | FP64 | 1.63 [1.21 .. 2.60] | 1.14 [0.86 .. 5.18] | 1.23 [0.96 .. 5.51] | 1.15 [0.93 .. 5.51] | 1.65 [0.95 .. 4.77] | HRR 27, PREV_HRR 21, VRR 11, PREV_VRR 10, ORIG_VRR 5 |
| 10 | FP32 | 1.87 [1.11 .. 3.20] | 1.19 [0.80 .. 10.20] | 1.37 [0.95 .. 12.19] | 1.22 [0.84 .. 12.19] | 1.67 [0.89 .. 12.58] | HRR 30, PREV_HRR 17, PREV_VRR 16, VRR 7, ORIG_VRR 3, ORIG_HRR 1 |
| 30 | FP64 | 1.87 [1.31 .. 3.47] | 1.17 [0.90 .. 5.89] | 1.16 [0.98 .. 3.49] | 1.11 [0.92 .. 3.49] | 1.71 [0.94 .. 3.45] | HRR 28, PREV_HRR 20, VRR 14, PREV_VRR 7, ORIG_VRR 5 |
| 30 | FP32 | 1.99 [1.23 .. 3.97] | 1.22 [0.79 .. 11.08] | 1.25 [0.96 .. 5.72] | 1.15 [0.86 .. 5.72] | 1.62 [0.90 .. 6.49] | HRR 30, PREV_HRR 18, PREV_VRR 13, VRR 9, ORIG_VRR 4 |

### 5.3 What the path search was worth

The different-center VRR and HRR kernels of this round differ from PREV_VRR / PREV_HRR only by the missing stored
plans (their small-batch path and tile write-out changed too, but neither matters for these batch sizes, and the
pragma is the same). New / PREV, geometric mean over the pairs of each LA + LB and both precisions:

| kernel | nprim | batch | LA+LB = 1 | LA+LB = 2 | LA+LB = 3 | LA+LB = 4 | LA+LB = 5 | LA+LB = 6 | LA+LB = 7 | LA+LB = 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | 1 | 192 | 0.99 | 1.01 | 1.00 | 0.97 | 0.96 | 0.96 | 0.94 | 0.91 |
| VRR | 1 | 128 | 0.99 | 0.99 | 1.00 | 0.96 | 0.97 | 0.97 | 0.95 | 0.91 |
| VRR | 2 | 192 | 1.00 | 1.00 | 1.00 | 0.96 | 0.95 | 0.98 | 0.95 | 0.93 |
| VRR | 2 | 128 | 1.00 | 0.99 | 1.00 | 0.96 | 0.95 | 0.99 | 0.95 | 0.92 |
| VRR | 10 | 192 | 1.00 | 1.02 | 1.04 | 1.00 | 0.97 | 0.94 | 0.92 | 0.88 |
| VRR | 10 | 128 | 1.00 | 1.00 | 1.03 | 0.98 | 0.96 | 0.93 | 0.92 | 0.90 |
| HRR | 1 | 192 | – | 0.99 | 1.03 | 1.08 | 0.91 | 0.92 | 0.92 | 0.86 |
| HRR | 1 | 128 | – | 0.99 | 1.04 | 1.07 | 0.98 | 0.97 | 1.00 | 0.93 |
| HRR | 2 | 192 | – | 1.00 | 1.02 | 1.04 | 0.94 | 0.90 | 0.88 | 0.79 |
| HRR | 2 | 128 | – | 1.01 | 1.02 | 1.04 | 1.00 | 0.94 | 0.95 | 0.84 |
| HRR | 10 | 192 | – | 1.02 | 1.03 | 1.03 | 0.99 | 0.92 | 0.90 | 0.83 |
| HRR | 10 | 128 | – | 1.01 | 1.03 | 1.03 | 1.00 | 0.93 | 0.92 | 0.85 |

The plans were worth nothing up to LA + LB = 4 and grow with L: at LA + LB = 8, 7–12% for VRR and 7–21% for the OS
HRR kernels. Over all pairs: 3–4% (VRR) and 5–9% (HRR; up to 6% at 128 points), as in round 4. In the kernel
choice (section 7) VRR is used at nprim = 1 and HRR for LB ≥ 2 at nprim 2–9; the realistic high-L case, an
uncontracted pair at nprim = 1, loses 3–9% for LA + LB = 5–8.

### 5.4 Same center

* HRR / VRR at nprim 1: 0.77–0.86 (VRR is the kernel at one primitive); at nprim 2: 1.33–1.52 (min 0.67 for P|P
  FP32); at nprim 10: 1.63–1.87; at nprim 30: 1.87–1.99.
* The six large pairs (I|H, J|G, I|I, J|H, K|G, L|F) now vectorize:

(FP64 / FP32)

| pair | batch | HRR / PREV_HRR nprim 1 | 2 | 10 | 30 | VRR / PREV_VRR nprim 1 | 2 | 10 | 30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I\|H | 192 | 13.7 / 5.2 | 11.1 / 4.4 | 5.6 / 2.5 | 3.1 / 1.7 | 1.0 / 1.1 | 2.8 / 4.7 | 4.4 / 6.8 | 4.8 / 7.4 |
| J\|G | 192 | 14.3 / 4.8 | 11.5 / 4.1 | 5.5 / 2.4 | 2.9 / 1.6 | 1.0 / 1.1 | 2.8 / 5.6 | 4.3 / 7.2 | 5.1 / 8.2 |
| I\|I | 192 | 11.9 / 4.6 | 9.8 / 4.0 | 5.4 / 2.4 | 2.9 / 1.6 | 0.9 / 1.0 | 2.8 / 4.0 | 4.9 / 9.6 | 5.3 / 10.7 |
| J\|H | 192 | 10.7 / 4.1 | 9.4 / 3.6 | 5.1 / 2.3 | 2.9 / 1.6 | 0.8 / 0.9 | 2.6 / 4.2 | 5.0 / 9.8 | 5.5 / 10.8 |
| K\|G | 192 | 13.1 / 4.9 | 10.6 / 4.0 | 5.1 / 2.3 | 2.7 / 1.6 | 0.9 / 0.9 | 2.3 / 4.2 | 4.7 / 9.8 | 5.2 / 10.8 |
| L\|F | 192 | 13.0 / 4.1 | 10.0 / 3.5 | 4.7 / 2.2 | 2.5 / 1.7 | 1.0 / 1.0 | 2.7 / 4.9 | 5.6 / 10.2 | 6.1 / 11.1 |
| I\|H | 128 | 8.0 / 30.2 | 7.4 / 24.9 | 4.5 / 12.2 | 3.1 / 5.7 | 1.1 / 1.1 | 4.0 / 6.0 | 4.0 / 7.1 | 4.6 / 8.2 |
| J\|G | 128 | 8.7 / 29.1 | 7.8 / 23.6 | 4.6 / 11.6 | 3.1 / 5.4 | 1.1 / 1.0 | 3.9 / 5.6 | 3.9 / 7.1 | 4.8 / 8.1 |
| I\|I | 128 | 9.1 / 25.7 | 8.4 / 21.7 | 5.1 / 10.9 | 3.0 / 5.4 | 1.0 / 1.0 | 4.2 / 6.0 | 4.4 / 9.6 | 5.1 / 10.7 |
| J\|H | 128 | 8.1 / 24.7 | 7.5 / 21.9 | 5.4 / 11.2 | 3.1 / 5.5 | 0.9 / 0.9 | 3.8 / 6.3 | 4.5 / 9.8 | 5.3 / 10.9 |
| K\|G | 128 | 9.1 / 30.5 | 8.0 / 25.2 | 5.5 / 12.0 | 3.5 / 5.6 | 1.0 / 0.9 | 3.5 / 5.0 | 4.4 / 9.7 | 5.0 / 10.8 |
| L\|F | 128 | 9.2 / 25.5 | 8.0 / 20.7 | 5.2 / 9.8 | 2.8 / 4.7 | 1.1 / 1.0 | 3.3 / 5.0 | 5.2 / 10.2 | 5.9 / 11.1 |

* Elsewhere the same-center kernels are as before (VRR / PREV_VRR 1.00 at nprim 1).

### 5.5 Every pair, 192 points

**different centers, nprim = 1** (1e9 integrals/s, FP64 / FP32; bold: fastest)

| pair | ORIG_VRR | ORIG_HRR | PREV_VRR | PREV_HRR | VRR | HRR | HRR_FR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 12.71 / 21.46 | – / – | **13.63** / **24.83** | – / – | 13.38 / 24.81 | – / – | 7.21 / 12.41 |
| P\|SS | **24.39** / 42.80 | – / – | 24.20 / **43.08** | – / – | 24.03 / 42.98 | – / – | 9.96 / 16.27 |
| P\|P | 14.61 / 31.26 | 8.97 / 16.43 | 18.84 / 37.72 | 11.75 / 22.45 | **18.96** / **37.83** | 11.25 / 21.52 | 6.42 / 11.57 |
| SP\|S | 15.56 / 25.83 | – / – | **17.41** / **32.60** | – / – | 17.16 / 32.33 | – / – | 8.82 / 14.89 |
| SP\|SS | 26.66 / 46.85 | – / – | **26.84** / **46.97** | – / – | 26.57 / 45.58 | – / – | 11.88 / 19.37 |
| SP\|P | 11.90 / 23.53 | 7.65 / 15.79 | 19.74 / 37.26 | 12.36 / 22.77 | **20.29** / **39.19** | 12.13 / 23.09 | 7.23 / 12.68 |
| SP\|SP | 14.37 / 28.83 | 8.04 / 16.92 | **21.37** / 43.84 | 12.37 / 24.47 | 21.20 / **43.88** | 12.42 / 24.74 | 8.35 / 16.13 |
| D\|S | 14.37 / 29.40 | – / – | 15.44 / **30.87** | – / – | **15.48** / 30.82 | – / – | 6.45 / 11.76 |
| D\|SS | 21.97 / 41.82 | – / – | 22.99 / **43.35** | – / – | **23.07** / 42.93 | – / – | 7.89 / 13.25 |
| D\|P | 8.42 / 16.49 | 7.39 / 16.50 | **13.34** / 26.31 | 9.78 / 19.08 | 13.16 / **26.35** | 9.72 / 19.12 | 5.88 / 11.37 |
| D\|SP | 9.29 / 17.90 | 6.16 / 15.80 | 15.87 / 31.59 | 9.89 / 20.12 | **15.88** / **31.62** | 10.17 / 22.02 | 6.34 / 12.38 |
| D\|D | 4.11 / 8.45 | 3.86 / 7.90 | **10.47** / **20.66** | 7.78 / 16.89 | 9.67 / 19.46 | 7.33 / 15.66 | 3.09 / 6.08 |
| F\|S | 8.65 / 17.19 | – / – | **10.15** / **19.97** | – / – | 10.13 / 19.85 | – / – | 5.65 / 8.95 |
| F\|SS | 14.51 / 28.53 | – / – | 16.50 / 32.68 | – / – | **16.51** / **32.72** | – / – | 5.44 / 10.56 |
| F\|P | 4.02 / 7.99 | 5.19 / 11.05 | 10.82 / **21.53** | 6.64 / 14.52 | **10.84** / 21.49 | 7.81 / 16.80 | 4.24 / 8.04 |
| F\|SP | 4.53 / 9.13 | 4.91 / 10.40 | 12.96 / **26.25** | 7.71 / 15.17 | **13.15** / 25.78 | 8.54 / 18.18 | 3.90 / 7.53 |
| F\|D | 2.72 / 5.32 | 3.93 / 7.59 | **8.33** / **16.51** | 6.99 / 14.94 | 7.85 / 15.71 | 5.90 / 12.85 | 2.63 / 5.20 |
| F\|F | 1.35 / 3.26 | 3.38 / 6.84 | 5.20 / 10.57 | **5.93** / **11.67** | 5.06 / 10.19 | 5.73 / 11.48 | 2.04 / 4.41 |
| G\|S | 5.81 / 11.65 | – / – | **7.58** / **15.24** | – / – | 7.21 / 14.48 | – / – | 4.29 / 8.13 |
| G\|SS | 9.68 / 19.13 | – / – | **12.78** / **25.42** | – / – | 12.45 / 23.93 | – / – | 4.16 / 7.78 |
| G\|P | 2.55 / 5.09 | 4.09 / 8.08 | **9.02** / **17.92** | 6.52 / 14.09 | 8.76 / 17.50 | 6.36 / 13.36 | 2.67 / 4.79 |
| G\|SP | 3.07 / 6.08 | 4.44 / 8.41 | **11.28** / **21.94** | 6.61 / 14.82 | 11.01 / 21.68 | 6.00 / 13.62 | 2.58 / 5.38 |
| G\|D | 1.66 / 3.19 | 3.55 / 7.17 | 5.97 / 12.06 | **6.63** / **13.98** | 5.75 / 11.61 | 6.13 / 12.00 | 1.82 / 3.62 |
| G\|F | 0.81 / 1.62 | 1.63 / 3.42 | 5.19 / 10.48 | **5.52** / **11.21** | 4.74 / 9.60 | 5.18 / 10.80 | 1.45 / 2.95 |
| G\|G | 0.60 / 1.20 | 1.51 / 3.16 | 4.29 / 8.71 | **4.42** / **9.14** | 3.91 / 8.03 | 3.29 / 8.26 | 1.15 / 2.30 |
| H\|S | 3.88 / 7.27 | – / – | **5.62** / **11.34** | – / – | 5.31 / 10.74 | – / – | 3.18 / 6.02 |
| H\|SS | 6.74 / 13.51 | – / – | **9.83** / **19.88** | – / – | 9.43 / 19.00 | – / – | 2.94 / 5.60 |
| H\|P | 1.58 / 3.01 | 3.23 / 6.33 | **7.58** / **15.25** | 5.57 / 10.77 | 7.53 / 14.76 | 4.89 / 9.57 | 2.16 / 4.00 |
| H\|SP | 2.05 / 3.94 | 3.91 / 7.38 | **8.62** / **16.93** | 5.74 / 12.18 | 7.70 / 15.19 | 5.38 / 10.88 | 2.27 / 4.01 |
| H\|D | 0.86 / 1.70 | 3.00 / 6.13 | **5.43** / **11.03** | 5.42 / 10.97 | 5.26 / 10.52 | 5.16 / 10.28 | 1.50 / 3.09 |
| H\|F | 0.61 / 1.21 | 1.52 / 3.06 | 5.02 / **10.60** | **5.19** / 10.46 | 4.36 / 9.17 | 4.42 / 9.02 | 1.02 / 2.08 |
| I\|S | 2.55 / 5.07 | – / – | **4.72** / **9.49** | – / – | 4.47 / 8.91 | – / – | 2.14 / 3.79 |
| I\|SS | 4.23 / 8.41 | – / – | **8.24** / **16.34** | – / – | 8.12 / 16.15 | – / – | 1.93 / 3.99 |
| I\|P | 0.84 / 1.69 | 2.57 / 5.12 | **6.09** / **11.35** | 4.95 / 10.62 | 5.85 / 11.10 | 4.29 / 9.02 | 1.80 / 2.85 |
| I\|SP | 1.05 / 2.11 | 3.06 / 5.96 | **7.44** / **14.26** | 4.98 / 11.17 | 7.03 / 13.90 | 5.00 / 9.79 | 1.53 / 3.26 |
| I\|D | 0.59 / 1.17 | 1.51 / 2.94 | **5.30** / **10.34** | 5.09 / 9.49 | 4.99 / 10.25 | 4.04 / 9.12 | 1.12 / 2.28 |
| J\|S | 1.75 / 3.58 | – / – | **4.01** / **8.03** | – / – | 3.65 / 7.32 | – / – | 1.75 / 2.96 |
| J\|SS | 3.11 / 6.41 | – / – | **7.34** / **14.48** | – / – | 6.77 / 13.31 | – / – | 1.57 / 2.99 |
| J\|P | 0.63 / 1.24 | 2.14 / 4.26 | **5.73** / **11.78** | 4.46 / 10.07 | 5.03 / 9.95 | 3.79 / 7.95 | 1.44 / 2.58 |
| J\|SP | 0.79 / 1.57 | 1.39 / 2.71 | **6.49** / **13.27** | 4.56 / 9.56 | 6.16 / 12.10 | 4.40 / 8.80 | 1.17 / 2.42 |
| K\|S | 1.31 / 2.61 | – / – | **3.55** / **7.03** | – / – | 3.21 / 6.38 | – / – | 1.38 / 2.13 |
| K\|SS | 2.40 / 4.76 | – / – | **6.23** / **12.28** | – / – | 5.88 / 11.58 | – / – | 1.25 / 2.50 |

**different centers, nprim = 2** (1e9 integrals/s, FP64 / FP32; bold: fastest)

| pair | ORIG_VRR | ORIG_HRR | PREV_VRR | PREV_HRR | VRR | HRR | HRR_FR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 10.71 / 21.30 | – / – | **12.12** / 23.34 | – / – | 11.96 / **23.44** | – / – | 10.30 / 21.87 |
| P\|SS | **23.40** / **42.68** | – / – | 22.99 / 42.63 | – / – | 23.19 / 42.47 | – / – | 11.76 / 29.29 |
| P\|P | 13.23 / 26.74 | 10.76 / 20.31 | 17.27 / **33.59** | 14.18 / 26.74 | **17.40** / 33.39 | 13.86 / 27.07 | 10.69 / 17.46 |
| SP\|S | 13.43 / 24.75 | – / – | 14.95 / **31.20** | – / – | **15.53** / 31.13 | – / – | 9.76 / 26.49 |
| SP\|SS | **23.34** / 42.03 | – / – | 23.25 / **43.53** | – / – | 23.34 / 43.11 | – / – | 17.06 / 23.08 |
| SP\|P | 11.94 / 24.63 | 9.48 / 19.95 | **18.59** / 35.49 | 15.08 / 27.81 | 18.44 / **36.63** | 14.84 / 29.28 | 11.76 / 19.19 |
| SP\|SP | 13.44 / 26.30 | 9.22 / 20.17 | **19.76** / 39.18 | 15.08 / 30.41 | 18.83 / **39.68** | 14.98 / 30.48 | 13.20 / 25.65 |
| D\|S | 14.25 / 27.49 | – / – | **15.15** / **29.07** | – / – | 15.15 / 28.62 | – / – | 10.12 / 16.82 |
| D\|SS | **19.14** / **39.59** | – / – | 18.43 / 38.69 | – / – | 18.53 / 38.38 | – / – | 12.59 / 20.71 |
| D\|P | 8.34 / 16.44 | 9.33 / 20.63 | 13.03 / 25.64 | 11.98 / 24.11 | **13.10** / **25.93** | 11.86 / 24.09 | 10.22 / 19.34 |
| D\|SP | 8.62 / 18.09 | 8.60 / 19.01 | **14.68** / 30.58 | 12.46 / 26.53 | 14.67 / **30.67** | 13.06 / 27.59 | 11.09 / 21.15 |
| D\|D | 4.09 / 8.21 | 4.86 / 10.41 | 10.02 / 19.91 | **10.37** / **20.28** | 8.66 / 17.30 | 10.25 / 18.85 | 5.72 / 10.97 |
| F\|S | 8.48 / 16.88 | – / – | 9.83 / **19.68** | – / – | **9.86** / 19.63 | – / – | 9.31 / 14.78 |
| F\|SS | 14.32 / 27.98 | – / – | **15.48** / 28.42 | – / – | 15.48 / **28.56** | – / – | 9.65 / 17.56 |
| F\|P | 4.12 / 7.98 | 6.80 / 14.52 | 10.54 / 20.64 | 9.57 / 18.21 | **10.56** / **20.67** | 9.76 / 20.43 | 7.89 / 13.78 |
| F\|SP | 4.54 / 9.32 | 6.27 / 13.44 | 11.55 / 23.37 | 10.47 / 21.17 | **11.67** / **23.87** | 11.30 / 23.77 | 7.35 / 14.04 |
| F\|D | 2.57 / 4.99 | 5.01 / 9.80 | 8.13 / 15.84 | **9.58** / **19.15** | 7.14 / 14.75 | 8.57 / 16.76 | 4.95 / 9.74 |
| F\|F | 1.39 / 2.95 | 4.20 / 8.35 | 5.39 / 10.93 | **8.39** / **16.03** | 5.30 / 10.55 | 8.05 / 15.71 | 3.66 / 8.41 |
| G\|S | 5.74 / 11.40 | – / – | **7.66** / **15.32** | – / – | 7.26 / 14.31 | – / – | 7.18 / 13.62 |
| G\|SS | 9.62 / 19.35 | – / – | **12.26** / **24.99** | – / – | 11.95 / 23.81 | – / – | 7.32 / 13.49 |
| G\|P | 2.58 / 4.95 | 4.87 / 9.69 | **8.74** / **17.21** | 7.91 / 16.74 | 8.48 / 16.65 | 7.87 / 16.40 | 5.03 / 9.04 |
| G\|SP | 3.03 / 5.95 | 5.56 / 10.18 | **10.70** / **21.11** | 8.82 / 18.01 | 10.23 / 20.56 | 8.41 / 17.01 | 4.82 / 9.94 |
| G\|D | 1.63 / 2.86 | 4.36 / 8.58 | 6.19 / 12.31 | **8.43** / **17.72** | 5.96 / 11.95 | 6.81 / 15.29 | 3.45 / 6.89 |
| G\|F | 0.82 / 1.63 | 2.45 / 4.92 | 5.39 / 10.28 | **7.06** / **14.96** | 5.07 / 10.05 | 6.22 / 12.63 | 2.84 / 5.77 |
| G\|G | 0.64 / 1.28 | 2.27 / 4.69 | 4.32 / 8.50 | **6.09** / **12.27** | 4.02 / 7.76 | 4.06 / 9.61 | 2.21 / 4.44 |
| H\|S | 3.83 / 7.21 | – / – | **5.62** / **11.21** | – / – | 5.28 / 10.66 | – / – | 5.56 / 10.09 |
| H\|SS | 6.25 / 12.55 | – / – | **8.90** / **18.13** | – / – | 8.67 / 17.26 | – / – | 5.46 / 10.21 |
| H\|P | 1.69 / 3.22 | 3.77 / 7.53 | 7.18 / 14.17 | 7.04 / 14.38 | **7.41** / **14.46** | 6.33 / 12.51 | 4.07 / 7.54 |
| H\|SP | 2.15 / 4.04 | 4.42 / 8.34 | **8.25** / **16.46** | 7.52 / 16.06 | 7.90 / 15.58 | 7.14 / 14.41 | 4.20 / 7.54 |
| H\|D | 0.82 / 1.63 | 3.64 / 7.13 | 5.65 / 11.13 | **7.28** / **13.94** | 5.39 / 10.68 | 5.39 / 12.48 | 2.87 / 5.93 |
| H\|F | 0.61 / 1.23 | 2.27 / 4.54 | 4.90 / 9.96 | **6.72** / **13.21** | 4.64 / 9.28 | 5.12 / 9.35 | 1.96 / 4.02 |
| I\|S | 2.64 / 5.19 | – / – | **4.67** / **9.26** | – / – | 4.44 / 8.84 | – / – | 3.53 / 7.14 |
| I\|SS | 4.25 / 8.42 | – / – | **8.08** / **15.81** | – / – | 7.98 / 15.71 | – / – | 3.54 / 7.27 |
| I\|P | 0.87 / 1.76 | 2.92 / 5.72 | **6.10** / 11.58 | 6.00 / **12.57** | 5.90 / 11.56 | 5.48 / 10.90 | 3.40 / 5.26 |
| I\|SP | 1.09 / 2.18 | 3.51 / 6.70 | **7.34** / **14.22** | 5.52 / 13.37 | 6.91 / 13.90 | 5.87 / 11.90 | 2.94 / 6.18 |
| I\|D | 0.58 / 1.15 | 2.15 / 4.19 | 5.12 / **10.43** | **5.82** / 10.28 | 5.24 / 10.23 | 4.56 / 9.71 | 2.17 / 4.39 |
| J\|S | 1.80 / 3.78 | – / – | **4.01** / **7.96** | – / – | 3.64 / 7.27 | – / – | 3.18 / 5.29 |
| J\|SS | 3.07 / 6.18 | – / – | **7.14** / **14.28** | – / – | 6.60 / 13.04 | – / – | 2.84 / 5.53 |
| J\|P | 0.66 / 1.31 | 2.39 / 4.65 | **5.48** / **11.14** | 5.35 / 11.09 | 5.03 / 9.99 | 4.17 / 8.21 | 2.69 / 4.92 |
| J\|SP | 0.83 / 1.66 | 1.96 / 3.75 | **6.61** / **13.08** | 5.49 / 11.27 | 6.17 / 11.95 | 4.57 / 10.55 | 2.19 / 4.59 |
| K\|S | 1.39 / 2.71 | – / – | **3.47** / **7.03** | – / – | 3.19 / 6.17 | – / – | 2.53 / 3.89 |
| K\|SS | 2.39 / 4.69 | – / – | **6.02** / **11.81** | – / – | 5.60 / 10.85 | – / – | 2.32 / 4.63 |

**different centers, nprim = 10** (1e9 integrals/s, FP64 / FP32; bold: fastest)

| pair | ORIG_VRR | ORIG_HRR | PREV_VRR | PREV_HRR | VRR | HRR | HRR_FR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 11.38 / 21.07 | – / – | 12.94 / 24.08 | – / – | 12.99 / 24.59 | – / – | **18.88** / **41.90** |
| P\|SS | 22.50 / 40.27 | – / – | 22.32 / 40.39 | – / – | 22.42 / 40.51 | – / – | **28.39** / **72.08** |
| P\|P | 12.83 / 24.99 | 13.17 / 24.56 | 16.41 / 32.84 | 17.11 / 34.05 | 16.42 / 32.43 | 16.96 / 36.15 | **26.93** / **48.34** |
| SP\|S | 14.42 / 24.48 | – / – | 17.65 / 30.38 | – / – | 17.39 / 30.55 | – / – | **22.33** / **51.46** |
| SP\|SS | 21.51 / 39.64 | – / – | 21.31 / 41.12 | – / – | 21.11 / 40.99 | – / – | **35.75** / **60.67** |
| SP\|P | 13.06 / 25.74 | 12.84 / 26.53 | 17.57 / 35.16 | 18.86 / 37.30 | 18.12 / 35.48 | 18.82 / 37.64 | **25.36** / **53.46** |
| SP\|SP | 13.75 / 28.33 | 12.66 / 27.43 | 18.74 / 37.47 | 19.49 / 37.99 | 19.70 / 37.88 | 19.67 / 39.43 | **26.54** / **48.48** |
| D\|S | 14.30 / 28.44 | – / – | 14.63 / 28.52 | – / – | 14.65 / 28.58 | – / – | **22.00** / **37.85** |
| D\|SS | 18.74 / 39.50 | – / – | 18.90 / 36.26 | – / – | 20.17 / 36.22 | – / – | **25.53** / **54.16** |
| D\|P | 8.30 / 16.54 | 13.42 / 26.77 | 12.40 / 25.47 | 15.26 / 30.69 | 13.44 / 25.60 | 15.37 / 30.81 | **24.41** / **46.44** |
| D\|SP | 8.09 / 17.22 | 12.75 / 26.53 | 14.97 / 30.01 | 17.32 / 34.84 | 16.18 / 30.78 | 18.39 / 36.36 | **25.71** / **51.33** |
| D\|D | 4.17 / 7.84 | 6.27 / 14.18 | 9.63 / 19.38 | 14.25 / 27.78 | 8.95 / 18.35 | 14.45 / 28.80 | **18.58** / **35.30** |
| F\|S | 8.42 / 16.78 | – / – | 9.70 / 19.49 | – / – | 9.70 / 19.48 | – / – | **20.78** / **35.61** |
| F\|SS | 14.24 / 28.77 | – / – | 14.43 / 32.02 | – / – | 16.06 / 32.09 | – / – | **22.18** / **42.39** |
| F\|P | 4.25 / 8.32 | 8.94 / 18.61 | 10.10 / 20.33 | 12.81 / 25.22 | 10.85 / 21.32 | 12.79 / 25.62 | **22.32** / **39.12** |
| F\|SP | 4.56 / 9.51 | 7.89 / 18.08 | 12.22 / 24.52 | 14.69 / 29.58 | 12.51 / 25.25 | 15.34 / 30.82 | **22.16** / **41.07** |
| F\|D | 2.55 / 4.99 | 6.47 / 13.23 | 8.90 / 17.82 | 12.90 / 26.05 | 7.69 / 15.31 | 12.37 / 24.84 | **17.23** / **33.48** |
| F\|F | 1.46 / 2.76 | 5.42 / 10.90 | 6.85 / 10.98 | 12.22 / 24.64 | 6.18 / 12.17 | 11.74 / 23.75 | **13.51** / **30.11** |
| G\|S | 5.72 / 11.41 | – / – | 7.55 / 15.60 | – / – | 7.33 / 14.56 | – / – | **17.36** / **32.48** |
| G\|SS | 9.52 / 19.36 | – / – | 12.05 / 23.98 | – / – | 12.64 / 25.18 | – / – | **18.88** / **35.42** |
| G\|P | 2.73 / 5.53 | 5.92 / 11.72 | 8.37 / 16.77 | 10.03 / 20.16 | 8.39 / 16.91 | 10.09 / 20.40 | **16.77** / **30.32** |
| G\|SP | 3.20 / 6.35 | 6.91 / 13.60 | 10.23 / 20.57 | 11.89 / 24.02 | 10.07 / 19.57 | 11.81 / 24.18 | **15.30** / **33.05** |
| G\|D | 1.64 / 2.74 | 5.40 / 10.87 | 7.77 / 15.27 | 11.87 / 23.73 | 6.86 / 13.64 | 9.63 / 21.96 | **13.19** / **25.93** |
| G\|F | 0.83 / 1.65 | 4.31 / 8.73 | 6.64 / 12.82 | **11.22** / **23.31** | 5.96 / 11.96 | 9.94 / 20.05 | 11.07 / 22.47 |
| G\|G | 0.68 / 1.36 | 3.97 / 8.05 | 5.31 / 10.67 | **10.85** / **21.69** | 4.51 / 7.93 | 8.13 / 17.34 | 8.91 / 17.81 |
| H\|S | 3.86 / 7.56 | – / – | 5.49 / 11.30 | – / – | 5.44 / 10.84 | – / – | **14.47** / **27.12** |
| H\|SS | 6.15 / 12.36 | – / – | 9.12 / 17.98 | – / – | 9.38 / 18.71 | – / – | **16.14** / **29.87** |
| H\|P | 1.84 / 3.56 | 4.49 / 9.24 | 7.52 / 14.76 | 8.86 / 17.82 | 7.28 / 13.53 | 8.12 / 16.45 | **13.99** / **26.09** |
| H\|SP | 2.25 / 4.52 | 5.15 / 10.32 | 9.11 / 18.13 | 10.18 / 21.28 | 8.71 / 17.37 | 9.70 / 19.67 | **13.53** / **25.58** |
| H\|D | 0.79 / 1.58 | 4.53 / 9.07 | 6.64 / 13.44 | 10.07 / 20.60 | 6.31 / 12.21 | 8.32 / 18.48 | **10.92** / **22.09** |
| H\|F | 0.62 / 1.25 | 3.97 / 7.88 | 6.02 / 12.31 | **10.86** / **21.48** | 5.52 / 11.24 | 8.67 / 16.67 | 8.01 / 16.30 |
| I\|S | 2.61 / 5.48 | – / – | 4.58 / 9.16 | – / – | 4.38 / 8.72 | – / – | **8.25** / **20.30** |
| I\|SS | 4.25 / 8.72 | – / – | 7.85 / 15.62 | – / – | 6.92 / 13.88 | – / – | **11.07** / **22.00** |
| I\|P | 0.91 / 1.81 | 3.35 / 6.69 | 6.43 / 13.09 | 7.57 / 15.70 | 5.95 / 12.30 | 7.03 / 14.32 | **12.19** / **19.67** |
| I\|SP | 1.13 / 2.26 | 4.08 / 7.98 | 7.52 / 16.57 | 8.74 / 18.60 | 7.57 / 15.36 | 8.35 / 17.01 | **10.29** / **21.76** |
| I\|D | 0.58 / 1.14 | 3.38 / 6.77 | 6.29 / 11.32 | **8.95** / 17.40 | 5.34 / 10.41 | 7.62 / 15.97 | 8.62 / **17.45** |
| J\|S | 1.98 / 4.05 | – / – | 3.94 / 7.88 | – / – | 3.47 / 6.96 | – / – | **9.51** / **16.58** |
| J\|SS | 3.13 / 6.19 | – / – | 7.05 / 14.15 | – / – | 6.49 / 13.03 | – / – | **9.25** / **18.72** |
| J\|P | 0.69 / 1.37 | 2.65 / 5.24 | 5.93 / 9.97 | 6.95 / 14.17 | 5.40 / 10.77 | 6.00 / 12.03 | **9.47** / **18.14** |
| J\|SP | 0.87 / 1.73 | 2.95 / 5.89 | 7.42 / 14.98 | 8.11 / 16.65 | 6.40 / 12.03 | 6.61 / 14.82 | **8.15** / **16.97** |
| K\|S | 1.48 / 3.00 | – / – | 3.53 / 7.06 | – / – | 3.08 / 6.25 | – / – | **7.82** / **12.93** |
| K\|SS | 2.39 / 4.67 | – / – | 6.06 / 12.09 | – / – | 5.22 / 10.52 | – / – | **7.48** / **15.39** |

**different centers, nprim = 30** (1e9 integrals/s, FP64 / FP32; bold: fastest)

| pair | ORIG_VRR | ORIG_HRR | PREV_VRR | PREV_HRR | VRR | HRR | HRR_FR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 11.88 / 21.09 | – / – | 13.56 / 24.72 | – / – | 13.48 / 24.71 | – / – | **22.53** / **45.64** |
| P\|SS | 23.03 / 40.62 | – / – | 22.81 / 41.14 | – / – | 22.81 / 41.03 | – / – | **35.82** / **86.05** |
| P\|P | 12.16 / 25.45 | 14.43 / 25.66 | 16.44 / 33.29 | 19.31 / 36.61 | 16.45 / 33.38 | 18.68 / 38.89 | **37.83** / **67.11** |
| SP\|S | 14.77 / 24.63 | – / – | 17.67 / 31.68 | – / – | 17.42 / 31.41 | – / – | **28.11** / **59.25** |
| SP\|SS | 21.41 / 39.38 | – / – | 21.35 / 41.44 | – / – | 20.93 / 41.39 | – / – | **47.35** / **84.61** |
| SP\|P | 13.12 / 26.24 | 13.44 / 28.26 | 18.87 / 34.81 | 20.32 / 40.16 | 18.72 / 34.94 | 20.40 / 40.05 | **31.03** / **78.30** |
| SP\|SP | 14.05 / 29.05 | 13.16 / 28.96 | 20.38 / 38.12 | 21.28 / 40.77 | 20.22 / 38.53 | 21.44 / 42.21 | **31.82** / **55.87** |
| D\|S | 14.46 / 28.58 | – / – | 14.74 / 28.84 | – / – | 14.72 / 28.85 | – / – | **27.40** / **48.67** |
| D\|SS | 18.14 / 39.66 | – / – | 20.20 / 36.15 | – / – | 21.45 / 36.22 | – / – | **30.96** / **74.35** |
| D\|P | 8.34 / 16.62 | 14.59 / 27.94 | 13.07 / 25.84 | 16.28 / 32.19 | 13.54 / 26.49 | 16.27 / 32.52 | **32.44** / **60.87** |
| D\|SP | 8.24 / 17.76 | 13.89 / 27.34 | 15.90 / 31.77 | 18.62 / 37.29 | 16.33 / 32.22 | 19.91 / 38.28 | **33.08** / **66.02** |
| D\|D | 4.19 / 7.52 | 6.65 / 15.21 | 10.03 / 20.18 | 15.24 / 29.60 | 9.52 / 19.23 | 15.65 / 31.00 | **30.39** / **55.39** |
| F\|S | 8.41 / 16.76 | – / – | 9.71 / 19.50 | – / – | 9.71 / 19.49 | – / – | **26.63** / **45.84** |
| F\|SS | 14.17 / 28.64 | – / – | 15.27 / 30.91 | – / – | 16.35 / 30.92 | – / – | **29.77** / **54.57** |
| F\|P | 4.16 / 7.77 | 9.71 / 17.83 | 10.53 / 20.92 | 13.56 / 26.93 | 10.87 / 21.51 | 13.56 / 26.88 | **32.48** / **57.92** |
| F\|SP | 4.33 / 9.39 | 8.53 / 18.38 | 12.84 / 25.58 | 15.78 / 31.52 | 13.06 / 26.25 | 16.49 / 32.86 | **33.13** / **62.55** |
| F\|D | 2.55 / 4.94 | 6.80 / 14.32 | 9.25 / 18.60 | 13.79 / 27.65 | 7.97 / 15.91 | 13.49 / 26.84 | **29.80** / **55.63** |
| F\|F | 1.48 / 2.72 | 5.72 / 11.59 | 7.23 / 11.88 | 13.33 / 27.09 | 6.96 / 13.80 | 12.82 / 25.90 | **25.14** / **53.06** |
| G\|S | 5.72 / 11.41 | – / – | 7.78 / 15.64 | – / – | 7.34 / 14.60 | – / – | **23.06** / **42.11** |
| G\|SS | 9.51 / 19.51 | – / – | 12.70 / 25.20 | – / – | 12.71 / 25.45 | – / – | **25.80** / **46.80** |
| G\|P | 2.84 / 5.68 | 6.02 / 12.46 | 8.58 / 17.24 | 10.44 / 20.95 | 8.55 / 17.24 | 10.63 / 21.36 | **27.43** / **50.84** |
| G\|SP | 3.26 / 6.40 | 7.20 / 14.30 | 10.69 / 21.42 | 12.64 / 25.27 | 10.04 / 19.71 | 12.69 / 25.58 | **24.19** / **54.20** |
| G\|D | 1.63 / 2.75 | 5.72 / 11.49 | 8.08 / 16.02 | 12.68 / 25.17 | 7.56 / 14.92 | 10.12 / 23.41 | **24.80** / **47.73** |
| G\|F | 0.83 / 1.65 | 4.90 / 9.80 | 7.05 / 13.73 | 12.59 / 25.58 | 6.71 / 13.54 | 11.12 / 22.51 | **21.92** / **43.85** |
| G\|G | 0.69 / 1.37 | 4.52 / 9.20 | 5.94 / 11.71 | 12.38 / 24.93 | 5.30 / 8.73 | 9.73 / 20.06 | **17.81** / **35.77** |
| H\|S | 3.85 / 7.51 | – / – | 5.63 / 11.31 | – / – | 5.45 / 10.88 | – / – | **19.68** / **36.40** |
| H\|SS | 6.20 / 12.72 | – / – | 9.50 / 18.67 | – / – | 9.55 / 19.03 | – / – | **24.08** / **44.38** |
| H\|P | 1.87 / 3.62 | 4.69 / 9.57 | 7.79 / 15.31 | 9.30 / 18.66 | 7.65 / 14.87 | 8.57 / 17.29 | **23.53** / **45.48** |
| H\|SP | 2.25 / 4.66 | 5.36 / 10.66 | 9.47 / 18.82 | 10.96 / 22.36 | 9.35 / 18.76 | 10.38 / 20.88 | **21.51** / **43.02** |
| H\|D | 0.79 / 1.57 | 4.68 / 9.38 | 7.25 / 14.43 | 10.94 / 22.30 | 6.93 / 13.31 | 9.53 / 20.12 | **20.33** / **40.79** |
| H\|F | 0.62 / 1.25 | 4.45 / 8.86 | 6.71 / 13.66 | 11.97 / 24.13 | 6.43 / 12.87 | 9.73 / 19.29 | **16.47** / **33.40** |
| I\|S | 2.68 / 5.50 | – / – | 4.66 / 9.28 | – / – | 4.37 / 8.72 | – / – | **10.75** / **31.01** |
| I\|SS | 4.28 / 8.67 | – / – | 8.10 / 16.14 | – / – | 6.78 / 13.69 | – / – | **17.15** / **33.23** |
| I\|P | 0.92 / 1.82 | 3.45 / 7.08 | 6.78 / 13.65 | 7.97 / 16.16 | 6.45 / 13.05 | 7.37 / 14.90 | **21.50** / **36.49** |
| I\|SP | 1.14 / 2.27 | 4.21 / 8.11 | 7.99 / 17.30 | 9.70 / 19.74 | 8.20 / 16.37 | 9.09 / 18.16 | **17.97** / **37.54** |
| I\|D | 0.58 / 1.14 | 3.77 / 7.39 | 6.92 / 12.25 | 9.92 / 20.07 | 6.01 / 12.05 | 8.61 / 18.00 | **17.00** / **34.57** |
| J\|S | 1.97 / 4.07 | – / – | 3.99 / 7.98 | – / – | 3.50 / 7.01 | – / – | **14.33** / **26.33** |
| J\|SS | 3.15 / 6.24 | – / – | 7.26 / 14.56 | – / – | 6.64 / 13.39 | – / – | **14.90** / **31.54** |
| J\|P | 0.69 / 1.38 | 2.66 / 5.33 | 6.18 / 10.52 | 7.32 / 14.86 | 5.83 / 11.71 | 6.50 / 13.03 | **16.42** / **32.36** |
| J\|SP | 0.88 / 1.75 | 3.20 / 6.33 | 7.68 / 15.99 | 8.92 / 18.16 | 7.15 / 13.85 | 7.09 / 15.94 | **14.95** / **30.90** |
| K\|S | 1.50 / 3.04 | – / – | 3.58 / 7.16 | – / – | 3.12 / 6.37 | – / – | **11.92** / **21.17** |
| K\|SS | 2.40 / 4.71 | – / – | 6.29 / 12.64 | – / – | 5.61 / 11.36 | – / – | **11.71** / **25.18** |

**same centers, nprim = 1** (1e9 integrals/s, FP64 / FP32; bold: fastest)

| pair | ORIG_VRR | ORIG_HRR | PREV_VRR | PREV_HRR | VRR | HRR |
| --- | --- | --- | --- | --- | --- | --- |
| P\|S | 14.35 / **27.42** | – / – | 14.41 / 27.30 | – / – | **14.42** / 27.12 | – / – |
| P\|SS | **26.22** / **47.44** | – / – | 25.98 / 45.27 | – / – | 26.12 / 44.84 | – / – |
| P\|P | 21.65 / 41.65 | 14.35 / 27.53 | 21.51 / 46.67 | 15.33 / 28.14 | **21.78** / **46.72** | 15.27 / 27.48 |
| SP\|S | 16.52 / 30.22 | – / – | 16.98 / **30.97** | – / – | **17.07** / 30.97 | – / – |
| SP\|SS | **27.13** / **47.54** | – / – | 26.86 / 46.67 | – / – | 26.80 / 46.52 | – / – |
| SP\|P | 19.49 / 40.76 | 11.28 / 24.72 | **25.07** / **47.25** | 15.24 / 28.80 | 24.95 / 47.05 | 15.14 / 28.75 |
| SP\|SP | 25.98 / 51.19 | 12.72 / 25.98 | 27.10 / **53.94** | 15.53 / 29.13 | **27.12** / 53.84 | 15.74 / 28.29 |
| D\|S | 17.70 / 33.65 | – / – | 17.77 / 34.13 | – / – | **17.82** / **34.20** | – / – |
| D\|SS | **26.03** / 48.90 | – / – | 25.78 / 48.83 | – / – | 25.96 / **48.97** | – / – |
| D\|P | **25.37** / 49.83 | 12.77 / 25.45 | 24.92 / **50.10** | 16.47 / 31.44 | 24.96 / 49.76 | 16.55 / 31.18 |
| D\|SP | **17.37** / 41.73 | 8.39 / 23.29 | 16.19 / 42.47 | 13.87 / 29.13 | 16.61 / **43.32** | 14.00 / 29.17 |
| D\|D | 13.85 / 45.59 | 9.36 / 29.13 | 14.15 / 47.37 | 12.28 / 32.46 | **14.16** / **47.44** | 12.38 / 32.72 |
| F\|S | 15.30 / 29.14 | – / – | 19.32 / 38.23 | – / – | **19.66** / **38.37** | – / – |
| F\|SS | 22.48 / 49.01 | – / – | **24.58** / 51.11 | – / – | 24.54 / **51.18** | – / – |
| F\|P | **16.71** / 45.00 | 8.85 / 28.14 | 16.48 / 46.47 | 12.69 / 30.11 | 16.62 / **46.68** | 12.72 / 30.47 |
| F\|SP | 13.24 / 35.83 | 6.95 / 18.61 | **13.55** / **36.31** | 9.92 / 25.76 | 13.49 / 35.40 | 10.14 / 25.60 |
| F\|D | 13.57 / 32.93 | 9.33 / 20.79 | **13.96** / **37.71** | 10.84 / 25.63 | 13.96 / 37.44 | 11.14 / 27.13 |
| F\|F | 12.80 / 25.20 | 9.75 / 20.78 | **13.94** / 32.49 | 9.76 / 22.21 | 13.87 / **32.74** | 9.73 / 21.22 |
| G\|S | 17.34 / 40.63 | – / – | 19.72 / 41.49 | – / – | **19.89** / **41.57** | – / – |
| G\|SS | 15.93 / **42.53** | – / – | 16.22 / 39.69 | – / – | **16.23** / 40.04 | – / – |
| G\|P | 13.67 / 35.52 | 8.42 / 22.43 | **13.77** / 36.26 | 10.34 / 27.21 | 13.73 / **36.45** | 10.57 / 28.32 |
| G\|SP | 13.57 / 28.91 | 6.61 / 13.59 | **13.74** / **31.26** | 9.19 / 20.78 | 13.65 / 30.80 | 9.12 / 20.40 |
| G\|D | 12.77 / 25.54 | 9.71 / 19.57 | 13.69 / **31.15** | 9.89 / 20.85 | **13.70** / 30.25 | 9.59 / 19.92 |
| G\|F | 11.00 / 24.72 | 8.45 / 17.50 | 11.69 / **27.54** | 9.23 / 22.85 | **11.86** / 27.28 | 8.97 / 20.19 |
| G\|G | 8.99 / 23.66 | 5.77 / 12.07 | **9.21** / **24.84** | 8.97 / 19.37 | 8.93 / 24.79 | 8.95 / 19.31 |
| H\|S | 14.98 / 30.66 | – / – | **15.59** / **31.78** | – / – | 15.56 / 31.75 | – / – |
| H\|SS | 13.72 / 40.03 | – / – | **13.98** / **40.15** | – / – | 13.91 / 40.00 | – / – |
| H\|P | 12.62 / 25.70 | 7.97 / 16.81 | **14.18** / **29.05** | 8.69 / 18.87 | 13.97 / 28.86 | 8.57 / 19.13 |
| H\|SP | 11.00 / 21.72 | 6.27 / 12.82 | **12.69** / 26.04 | 8.32 / 17.73 | 12.67 / **26.31** | 7.86 / 16.83 |
| H\|D | 10.87 / 23.23 | 8.09 / 15.96 | 11.49 / **26.21** | 8.97 / 20.66 | **11.56** / 25.89 | 8.72 / 17.61 |
| H\|F | 9.03 / 23.15 | 5.84 / 11.01 | **9.15** / 23.92 | 8.78 / 18.37 | 9.08 / **24.05** | 8.78 / 18.36 |
| H\|G | **7.42** / 18.41 | 4.73 / 11.38 | 7.18 / **18.50** | 5.75 / 13.21 | 7.09 / 18.33 | 5.68 / 12.82 |
| H\|H | **6.67** / **17.39** | 4.46 / 9.99 | 5.63 / 17.15 | 4.91 / 11.20 | 5.50 / 16.70 | 5.10 / 11.17 |
| I\|S | 11.16 / 22.92 | – / – | **11.62** / **22.99** | – / – | 11.44 / 22.70 | – / – |
| I\|SS | 12.29 / 24.87 | – / – | **13.86** / **30.90** | – / – | 13.78 / 30.74 | – / – |
| I\|P | 10.04 / 20.09 | 6.68 / 12.98 | 11.24 / 23.85 | 7.95 / 16.68 | **11.52** / **24.28** | 7.77 / 15.44 |
| I\|SP | 8.82 / 17.86 | 6.08 / 11.65 | **10.05** / **20.63** | 7.16 / 15.58 | 10.04 / 20.56 | 7.01 / 14.20 |
| I\|D | 8.61 / 21.05 | 7.40 / 16.00 | **8.93** / **22.29** | 8.20 / 19.58 | 8.81 / 22.28 | 8.08 / 17.55 |
| I\|F | **7.29** / 17.72 | 4.92 / 10.01 | 7.15 / **18.01** | 5.83 / 12.31 | 6.98 / 17.94 | 5.72 / 12.22 |
| I\|G | **6.69** / **16.98** | 4.03 / 9.68 | 6.15 / 15.56 | 5.02 / 11.79 | 6.38 / 16.74 | 5.03 / 11.99 |
| I\|H | **6.34** / 14.85 | 0.42 / 2.68 | 5.70 / 13.79 | 0.39 / 2.39 | 5.65 / **15.52** | 5.31 / 12.38 |
| I\|I | **5.28** / 12.33 | 0.42 / 2.71 | 5.27 / **12.95** | 0.39 / 2.21 | 4.59 / 12.44 | 4.61 / 10.17 |
| J\|S | 5.61 / 10.81 | – / – | 7.36 / 13.61 | – / – | **7.62** / **14.01** | – / – |
| J\|SS | 9.44 / 18.88 | – / – | 10.78 / 21.90 | – / – | **10.80** / **21.95** | – / – |
| J\|P | 7.90 / **16.52** | 6.17 / 12.24 | 7.94 / 15.87 | 7.10 / 15.60 | **7.96** / 16.39 | 7.05 / 14.64 |
| J\|SP | **7.30** / **16.37** | 5.11 / 10.52 | 7.23 / 15.36 | 6.20 / 14.62 | 7.25 / 15.58 | 6.08 / 13.48 |
| J\|D | 7.67 / 19.46 | 4.48 / 8.76 | **7.87** / 20.00 | 7.65 / 16.31 | 7.79 / **20.21** | 7.67 / 16.32 |
| J\|F | 6.32 / 16.31 | 4.07 / 8.72 | 6.20 / **16.93** | 4.30 / 9.95 | **6.33** / 16.39 | 4.66 / 10.11 |
| J\|G | **6.19** / **15.04** | 0.41 / 2.69 | 5.75 / 12.85 | 0.37 / 2.43 | 5.78 / 13.72 | 5.37 / 11.69 |
| J\|H | 4.90 / 12.24 | 0.41 / 2.74 | **5.00** / **12.93** | 0.40 / 2.34 | 4.03 / 11.59 | 4.25 / 9.70 |
| K\|S | 4.81 / 9.04 | – / – | **6.86** / **13.55** | – / – | 6.85 / 13.54 | – / – |
| K\|SS | 7.45 / 15.51 | – / – | **11.00** / 21.38 | – / – | 10.77 / **21.60** | – / – |
| K\|P | 6.63 / 14.77 | 5.37 / 10.89 | **7.09** / 15.40 | 6.56 / 14.32 | 7.04 / **15.59** | 6.52 / 13.06 |
| K\|SP | 5.92 / 13.07 | 2.47 / 4.85 | 6.09 / 12.82 | 5.82 / 12.07 | **6.21** / **13.28** | 5.58 / 11.94 |
| K\|D | **5.97** / 14.02 | 3.65 / 7.60 | 5.66 / **14.64** | 5.14 / 11.25 | 5.71 / 14.59 | 4.95 / 10.80 |
| K\|F | **5.89** / **14.99** | 3.61 / 8.40 | 5.18 / 13.64 | 4.81 / 10.40 | 5.19 / 12.02 | 4.77 / 10.67 |
| K\|G | 5.04 / 11.67 | 0.41 / 2.64 | 5.10 / **12.09** | 0.42 / 2.34 | 4.66 / 10.82 | **5.45** / 11.40 |
| L\|S | 3.90 / 7.53 | – / – | **5.70** / **11.24** | – / – | 5.66 / 11.22 | – / – |
| L\|SS | 6.34 / 12.90 | – / – | **9.15** / 18.53 | – / – | 9.15 / **18.64** | – / – |
| L\|P | 5.37 / 11.40 | 4.28 / 8.72 | 5.41 / 11.91 | 5.80 / **13.18** | 5.33 / 11.75 | **5.82** / 11.65 |
| L\|SP | 5.31 / 11.07 | 2.18 / 4.24 | **6.48** / **12.89** | 5.01 / 10.74 | 6.48 / 11.82 | 4.93 / 10.64 |
| L\|D | **5.59** / **12.94** | 3.33 / 6.58 | 5.06 / 11.23 | 4.58 / 9.65 | 4.91 / 11.18 | 4.52 / 9.57 |
| L\|F | 4.69 / 10.18 | 0.40 / 2.57 | 4.72 / 10.83 | 0.39 / 2.37 | 4.83 / **10.89** | **5.03** / 9.71 |
| M\|S | 2.77 / 5.64 | – / – | 4.96 / 9.69 | – / – | **4.96** / **9.81** | – / – |
| M\|SS | 4.69 / 9.45 | – / – | **8.28** / 17.09 | – / – | 8.24 / **17.23** | – / – |
| M\|P | 4.71 / 10.39 | 2.65 / 5.21 | 4.79 / 11.58 | 5.01 / 11.04 | **5.97** / **11.62** | 5.38 / 9.85 |
| M\|SP | 4.16 / 8.57 | 1.92 / 4.09 | 4.24 / 8.39 | **4.54** / 8.55 | 4.16 / 8.40 | 4.50 / **9.34** |
| M\|D | 3.83 / 8.38 | 2.63 / 5.23 | 3.97 / 8.61 | **3.99** / 8.78 | 3.95 / 8.59 | 3.97 / **9.01** |
| N\|S | 2.54 / 4.75 | – / – | **4.38** / **8.63** | – / – | 4.33 / 8.50 | – / – |
| N\|SS | 4.05 / 8.64 | – / – | 7.42 / 14.92 | – / – | **7.46** / **15.08** | – / – |
| N\|P | 2.77 / 5.93 | 1.87 / 4.01 | 3.62 / 7.24 | **4.67** / 9.97 | 3.63 / 7.19 | 4.67 / **10.05** |
| N\|SP | 2.50 / 5.11 | 1.44 / 2.92 | 3.94 / 7.63 | **4.12** / **9.03** | 3.69 / 7.22 | 4.05 / 8.87 |
| O\|S | 1.83 / 3.48 | – / – | 3.63 / **7.13** | – / – | **3.64** / 7.08 | – / – |
| O\|SS | 3.06 / 5.29 | – / – | 6.35 / 13.06 | – / – | **6.44** / **13.10** | – / – |

**same centers, nprim = 2** (1e9 integrals/s, FP64 / FP32; bold: fastest)

| pair | ORIG_VRR | ORIG_HRR | PREV_VRR | PREV_HRR | VRR | HRR |
| --- | --- | --- | --- | --- | --- | --- |
| P\|S | **14.37** / **27.50** | – / – | 14.17 / 27.13 | – / – | 14.18 / 27.09 | – / – |
| P\|SS | 26.35 / **47.66** | – / – | 26.48 / 46.19 | – / – | **26.51** / 46.22 | – / – |
| P\|P | 18.74 / 35.63 | 17.53 / 33.54 | 18.34 / **41.13** | **18.76** / 27.58 | 18.29 / 40.97 | 18.14 / 27.62 |
| SP\|S | 14.85 / 28.18 | – / – | **15.00** / 28.25 | – / – | 14.91 / **28.48** | – / – |
| SP\|SS | **24.55** / 41.90 | – / – | 24.46 / **43.79** | – / – | 24.41 / 43.74 | – / – |
| SP\|P | 16.48 / 33.30 | 13.21 / 28.62 | 18.72 / **39.87** | 18.71 / 37.29 | 18.68 / 39.81 | **18.77** / 38.46 |
| SP\|SP | 18.72 / 35.23 | 12.50 / 29.51 | 17.72 / 38.43 | 18.82 / 36.18 | 17.68 / 38.52 | **19.07** / **40.26** |
| D\|S | 17.07 / 32.08 | – / – | 17.37 / 32.54 | – / – | **17.44** / **32.79** | – / – |
| D\|SS | **21.90** / 42.25 | – / – | 21.38 / 43.96 | – / – | 21.38 / **44.02** | – / – |
| D\|P | 17.52 / **41.88** | 14.83 / 31.72 | 18.02 / 41.09 | 20.37 / 40.25 | 18.00 / 41.30 | **20.73** / 41.27 |
| D\|SP | 14.60 / 35.03 | 11.07 / 28.93 | 15.66 / 36.22 | 17.33 / **39.82** | 15.80 / 36.33 | **17.43** / 37.40 |
| D\|D | 13.91 / 40.68 | 14.49 / 40.31 | 13.42 / 39.79 | **18.99** / 44.77 | 13.37 / 39.86 | 18.94 / **46.37** |
| F\|S | 14.83 / 27.70 | – / – | 15.54 / 31.36 | – / – | **15.62** / **31.41** | – / – |
| F\|SS | **20.81** / **44.31** | – / – | 19.59 / 42.76 | – / – | 19.44 / 42.61 | – / – |
| F\|P | 14.93 / 40.33 | 13.21 / 38.43 | 13.96 / 39.29 | 18.01 / 40.43 | 14.17 / 39.08 | **18.14** / **42.37** |
| F\|SP | 12.73 / 31.60 | 10.24 / 24.00 | 12.75 / 31.61 | 14.41 / 33.45 | 12.69 / 31.07 | **14.92** / **34.45** |
| F\|D | 13.67 / 31.73 | 14.65 / 31.79 | 13.37 / 30.90 | 17.41 / 37.46 | 13.43 / 30.90 | **17.80** / **40.55** |
| F\|F | 12.27 / 25.51 | 15.01 / 32.41 | 12.91 / 28.73 | **16.07** / **35.73** | 12.78 / 28.61 | 15.81 / 34.88 |
| G\|S | 13.87 / 32.14 | – / – | 14.33 / **33.65** | – / – | **14.37** / 32.97 | – / – |
| G\|SS | **14.86** / **38.14** | – / – | 14.39 / 36.89 | – / – | 14.50 / 36.93 | – / – |
| G\|P | 13.02 / 36.65 | 12.76 / 29.90 | 12.91 / 32.30 | 15.90 / 35.84 | 12.84 / 32.61 | **16.38** / **39.18** |
| G\|SP | 12.47 / 27.46 | 9.41 / 19.48 | 12.82 / 28.08 | 13.57 / 28.62 | 12.76 / 28.00 | **13.72** / **29.59** |
| G\|D | 12.18 / 25.46 | 14.93 / 30.49 | 12.75 / 27.85 | **15.14** / **33.16** | 12.72 / 27.47 | 15.04 / 32.48 |
| G\|F | 10.81 / 23.68 | 12.93 / 26.72 | 11.17 / 24.73 | **14.22** / **34.36** | 11.15 / 24.68 | 14.11 / 30.80 |
| G\|G | 9.00 / 20.63 | 9.21 / 18.77 | 9.02 / 21.99 | **13.07** / 28.53 | 8.89 / 22.05 | 12.97 / **28.55** |
| H\|S | 13.37 / 27.99 | – / – | **13.67** / 28.89 | – / – | 13.66 / **28.91** | – / – |
| H\|SS | 13.35 / 33.63 | – / – | 13.79 / **33.69** | – / – | **13.82** / 33.30 | – / – |
| H\|P | 11.51 / 24.44 | 11.88 / 24.64 | 12.66 / 26.65 | **12.77** / 27.16 | 12.59 / 26.64 | 12.59 / **27.17** |
| H\|SP | 10.12 / 21.07 | 8.21 / 16.69 | 11.23 / 23.41 | **12.01** / **25.78** | 11.21 / 23.29 | 11.67 / 23.79 |
| H\|D | 10.44 / 22.40 | 11.93 / 23.70 | 10.57 / 23.80 | **13.75** / **31.33** | 10.60 / 23.72 | 13.71 / 28.45 |
| H\|F | 9.06 / 20.53 | 9.09 / 17.48 | 8.83 / 21.21 | **13.04** / 27.58 | 8.68 / 21.21 | 13.03 / **27.88** |
| H\|G | 6.17 / 13.69 | 7.59 / 17.95 | 6.35 / 13.99 | **9.40** / **21.63** | 6.30 / 14.30 | 9.31 / 21.21 |
| H\|H | 5.31 / 12.21 | 7.02 / 15.47 | 4.83 / 11.47 | 7.97 / **18.06** | 4.18 / 10.74 | **8.24** / 17.99 |
| I\|S | 10.48 / **22.61** | – / – | **10.93** / 22.44 | – / – | 10.74 / 22.42 | – / – |
| I\|SS | 11.74 / 24.51 | – / – | **12.79** / **27.00** | – / – | 12.70 / 26.93 | – / – |
| I\|P | 9.51 / 19.93 | 9.37 / 18.33 | 10.21 / 21.49 | **11.31** / **24.12** | 10.31 / 21.68 | 10.74 / 22.95 |
| I\|SP | 8.53 / 16.06 | 7.45 / 14.90 | 8.80 / 19.05 | 10.13 / **22.04** | 8.75 / 18.91 | **10.25** / 20.95 |
| I\|D | 8.38 / 18.70 | 10.35 / 21.36 | 8.46 / 18.35 | 11.96 / **28.13** | 8.40 / 18.94 | **12.12** / 25.72 |
| I\|F | 5.70 / 12.73 | 7.62 / 15.56 | 6.27 / 13.98 | **9.37** / **20.13** | 6.19 / 13.70 | 9.36 / 20.07 |
| I\|G | 5.36 / 12.21 | 6.42 / 14.81 | 5.14 / 10.60 | 7.53 / 18.15 | 5.32 / 11.45 | **8.19** / **18.52** |
| I\|H | 1.48 / 1.86 | 0.81 / 4.38 | 1.52 / 2.14 | 0.80 / 4.55 | 4.24 / 10.04 | **8.84** / **20.06** |
| I\|I | 1.20 / 1.78 | 0.81 / 4.29 | 1.30 / 2.11 | 0.79 / 4.21 | 3.70 / 8.53 | **7.78** / **16.80** |
| J\|S | 6.02 / 11.70 | – / – | 7.36 / 14.31 | – / – | **7.50** / **14.32** | – / – |
| J\|SS | 9.00 / 18.38 | – / – | 9.94 / 19.90 | – / – | **9.96** / **20.04** | – / – |
| J\|P | 7.17 / 15.36 | 7.70 / 15.64 | 7.57 / 15.68 | 8.94 / **21.67** | 7.53 / 15.77 | **9.30** / 20.75 |
| J\|SP | 6.93 / 14.43 | 6.26 / 12.34 | 6.70 / 14.41 | **8.44** / **16.05** | 6.82 / 14.61 | 8.19 / 14.89 |
| J\|D | 7.59 / 16.87 | 6.82 / 13.10 | 7.77 / 17.55 | 11.10 / 23.22 | 7.70 / 17.30 | **11.12** / **23.32** |
| J\|F | 5.13 / 11.65 | 6.29 / 13.21 | 5.47 / 10.11 | 6.70 / 15.50 | 5.44 / 10.29 | **7.20** / **15.86** |
| J\|G | 1.39 / 1.74 | 0.79 / 4.48 | 1.72 / 1.98 | 0.76 / 4.55 | 4.78 / 11.13 | **8.78** / **18.45** |
| J\|H | 1.30 / 1.82 | 0.80 / 4.30 | 1.14 / 2.04 | 0.76 / 4.53 | 2.97 / 8.53 | **7.11** / **16.33** |
| K\|S | 4.79 / 8.97 | – / – | 6.77 / 13.29 | – / – | **6.78** / **13.30** | – / – |
| K\|SS | 6.95 / 14.70 | – / – | **10.25** / **19.87** | – / – | 10.07 / 19.83 | – / – |
| K\|P | 6.30 / 13.24 | 6.49 / 13.18 | 6.60 / 13.36 | **8.66** / **19.03** | 6.57 / 13.65 | 8.57 / 18.67 |
| K\|SP | 5.90 / 12.08 | 3.71 / 7.14 | 5.88 / 12.28 | 6.56 / 13.66 | 5.96 / 12.24 | **6.58** / **13.66** |
| K\|D | 4.58 / 9.87 | 5.43 / 11.24 | 5.16 / 11.21 | **7.42** / **15.59** | 5.23 / 11.41 | 7.27 / 14.57 |
| K\|F | 4.59 / 10.87 | 5.55 / 12.68 | 4.19 / 8.94 | **7.78** / 16.31 | 4.52 / 9.98 | 7.72 / **16.73** |
| K\|G | 1.30 / 1.68 | 0.78 / 4.33 | 1.47 / 1.93 | 0.80 / 4.48 | 3.41 / 8.10 | **8.48** / **18.10** |
| L\|S | 3.71 / 7.28 | – / – | **5.57** / 10.81 | – / – | 5.55 / **10.86** | – / – |
| L\|SS | 5.88 / 11.38 | – / – | 8.70 / 16.90 | – / – | **8.73** / **16.94** | – / – |
| L\|P | 5.24 / 11.05 | 5.31 / 10.28 | 5.42 / 10.73 | **6.75** / **14.58** | 5.34 / 10.70 | 6.62 / 14.11 |
| L\|SP | 5.16 / 10.85 | 3.15 / 6.15 | 5.82 / 11.94 | 5.93 / 12.48 | **5.96** / 11.29 | 5.95 / **12.51** |
| L\|D | 4.26 / 8.65 | 4.94 / 9.72 | 3.67 / 7.98 | 6.71 / 14.28 | 3.80 / 7.45 | **6.86** / **14.34** |
| L\|F | 1.23 / 1.32 | 0.76 / 4.26 | 1.49 / 1.69 | 0.78 / 4.31 | 3.97 / 8.36 | **7.79** / **14.99** |
| M\|S | 2.75 / 5.34 | – / – | **4.75** / 9.04 | – / – | 4.64 / **9.30** | – / – |
| M\|SS | 4.61 / 8.96 | – / – | 7.84 / 15.34 | – / – | **7.87** / **15.39** | – / – |
| M\|P | 4.71 / 10.01 | 3.64 / 7.21 | 4.84 / 11.02 | 6.31 / **13.63** | 5.70 / 11.24 | **6.70** / 12.09 |
| M\|SP | 3.09 / 6.09 | 2.79 / 5.67 | 2.72 / 6.43 | 5.42 / 9.67 | 3.22 / 6.26 | **5.46** / **11.23** |
| M\|D | 3.26 / 6.83 | 3.70 / 7.59 | 3.35 / 7.37 | **6.03** / 12.99 | 3.44 / 7.48 | 5.77 / **13.14** |
| N\|S | 2.39 / 4.51 | – / – | **4.25** / 8.20 | – / – | 4.23 / **8.22** | – / – |
| N\|SS | 4.08 / 8.08 | – / – | 7.06 / 13.39 | – / – | **7.12** / **13.85** | – / – |
| N\|P | 2.34 / 4.86 | 2.61 / 5.43 | 2.78 / 5.47 | 5.63 / 11.11 | 2.79 / 5.12 | **5.64** / **11.81** |
| N\|SP | 2.09 / 4.23 | 1.91 / 3.88 | 1.56 / 1.80 | **5.00** / **10.37** | 3.07 / 6.14 | 4.46 / 9.90 |
| O\|S | 1.82 / 3.47 | – / – | **3.66** / **7.07** | – / – | 3.63 / 6.73 | – / – |
| O\|SS | 2.67 / 5.42 | – / – | **6.20** / **12.25** | – / – | 6.10 / 12.25 | – / – |

**same centers, nprim = 10** (1e9 integrals/s, FP64 / FP32; bold: fastest)

| pair | ORIG_VRR | ORIG_HRR | PREV_VRR | PREV_HRR | VRR | HRR |
| --- | --- | --- | --- | --- | --- | --- |
| P\|S | 14.34 / 26.40 | – / – | 14.32 / **27.25** | – / – | **14.35** / 27.24 | – / – |
| P\|SS | **25.22** / **47.77** | – / – | 24.79 / 45.13 | – / – | 24.73 / 45.47 | – / – |
| P\|P | 17.38 / 34.77 | 21.75 / 40.24 | 16.55 / 39.06 | 22.11 / **41.08** | 16.58 / 38.98 | **22.28** / 40.87 |
| SP\|S | 15.69 / 27.63 | – / – | 15.66 / 27.64 | – / – | **15.79** / **27.81** | – / – |
| SP\|SS | **23.26** / 39.91 | – / – | 23.22 / 44.65 | – / – | 23.15 / **44.76** | – / – |
| SP\|P | 14.61 / 29.36 | 16.68 / 32.35 | 20.93 / 35.13 | **23.69** / **51.82** | 21.88 / 35.09 | 23.60 / 50.57 |
| SP\|SP | 15.98 / 32.85 | 15.93 / 33.88 | 22.03 / 30.43 | **24.52** / 52.33 | 23.39 / 30.39 | 24.46 / **53.84** |
| D\|S | 16.62 / 30.23 | – / – | 16.68 / **31.17** | – / – | **16.68** / 31.06 | – / – |
| D\|SS | 19.95 / 38.13 | – / – | 21.68 / 39.92 | – / – | **22.90** / **40.02** | – / – |
| D\|P | 13.68 / 40.71 | 22.15 / 39.86 | 21.09 / 38.72 | **29.93** / 62.18 | 22.37 / 38.63 | 29.77 / **62.31** |
| D\|SP | 13.00 / 31.60 | 16.10 / 36.09 | 18.55 / 33.93 | 27.31 / **55.91** | 22.02 / 43.32 | **27.43** / 53.47 |
| D\|D | 13.44 / 36.28 | 26.97 / 64.48 | 18.75 / 36.46 | 36.02 / 74.62 | 22.65 / 46.44 | **36.75** / **76.14** |
| F\|S | **14.16** / 26.81 | – / – | 13.43 / 27.40 | – / – | 13.42 / **27.44** | – / – |
| F\|SS | 18.93 / **40.98** | – / – | 20.47 / 36.26 | – / – | **23.66** / 36.36 | – / – |
| F\|P | 13.66 / 38.09 | 22.23 / 55.28 | 19.98 / 35.93 | 31.05 / 63.42 | 22.41 / 43.14 | **31.62** / **64.91** |
| F\|SP | 11.77 / 29.93 | 16.34 / 40.23 | 17.49 / 35.85 | 23.65 / 46.97 | 19.60 / 40.24 | **25.36** / **49.68** |
| F\|D | 13.73 / 30.14 | 27.78 / 58.91 | 18.77 / 38.39 | 35.20 / 66.96 | 19.02 / 38.10 | **37.41** / **77.10** |
| F\|F | 11.92 / 25.29 | 28.00 / 61.98 | 15.83 / 32.30 | **31.60** / **64.64** | 16.28 / 33.46 | 31.50 / 64.13 |
| G\|S | 12.41 / 30.72 | – / – | 17.92 / **33.81** | – / – | **18.35** / 33.72 | – / – |
| G\|SS | 13.81 / 37.20 | – / – | 18.17 / 34.56 | – / – | **21.66** / **38.90** | – / – |
| G\|P | 12.60 / 33.18 | 20.92 / 49.53 | 18.21 / 36.47 | 28.41 / 53.63 | 19.01 / 38.06 | **31.20** / **64.24** |
| G\|SP | 11.87 / 25.84 | 14.51 / 30.77 | 17.60 / 35.29 | 21.97 / 44.88 | 17.64 / 35.07 | **24.65** / **50.32** |
| G\|D | 11.95 / 25.70 | 26.32 / 56.40 | 15.00 / 31.02 | **28.81** / 58.89 | 15.60 / 31.94 | 28.78 / **59.06** |
| G\|F | 10.78 / 22.64 | 22.89 / 45.18 | 13.73 / 29.03 | 27.20 / **59.79** | 13.66 / 26.70 | **27.65** / 57.56 |
| G\|G | 8.90 / 19.66 | 17.34 / 36.47 | 12.90 / 28.26 | 26.48 / **55.14** | 12.89 / 26.47 | **26.52** / 55.02 |
| H\|S | 11.67 / 28.86 | – / – | 15.72 / 29.08 | – / – | **17.10** / **29.15** | – / – |
| H\|SS | 13.32 / 30.21 | – / – | 17.12 / 34.58 | – / – | **19.04** / **38.79** | – / – |
| H\|P | 10.63 / 23.38 | 19.21 / 40.87 | 14.41 / 28.70 | 21.70 / **42.86** | 14.82 / 29.86 | **21.76** / 42.83 |
| H\|SP | 9.54 / 20.16 | 11.17 / 23.49 | 13.88 / 28.02 | **19.23** / **39.93** | 13.90 / 27.55 | 19.00 / 39.01 |
| H\|D | 10.01 / 21.48 | 19.66 / 39.32 | 13.93 / 28.76 | **24.13** / **51.16** | 13.59 / 28.29 | 23.89 / 49.46 |
| H\|F | 8.97 / 18.80 | 16.94 / 33.65 | 12.46 / 26.92 | **24.92** / 50.92 | 12.20 / 26.31 | 24.39 / **51.52** |
| H\|G | 5.56 / 12.19 | 15.88 / 34.00 | 11.48 / 25.41 | **21.85** / **46.04** | 10.75 / 21.45 | 21.77 / 45.64 |
| H\|H | 4.72 / 9.98 | 13.92 / 29.95 | 11.09 / 23.27 | 19.85 / **42.92** | 10.08 / 21.03 | **20.15** / 42.69 |
| I\|S | 9.68 / 22.70 | – / – | 10.82 / 21.17 | – / – | **11.69** / **23.26** | – / – |
| I\|SS | 11.41 / 24.01 | – / – | **14.39** / **29.33** | – / – | 13.89 / 28.39 | – / – |
| I\|P | 9.07 / 19.41 | 13.83 / 27.87 | 11.66 / 23.63 | **17.38** / **35.92** | 12.07 / 24.98 | 17.21 / 35.46 |
| I\|SP | 8.25 / 16.68 | 9.44 / 19.57 | 11.51 / 23.91 | 14.95 / **31.06** | 11.29 / 22.55 | **15.17** / 30.88 |
| I\|D | 8.27 / 17.79 | 15.01 / 32.18 | 11.74 / 24.72 | 20.70 / **44.13** | 11.31 / 23.00 | **20.97** / 42.57 |
| I\|F | 4.93 / 10.72 | 14.73 / 30.57 | 11.20 / 18.87 | **20.56** / 41.64 | 9.75 / 19.02 | 20.47 / **41.81** |
| I\|G | 4.84 / 10.19 | 13.09 / 28.80 | 10.72 / 22.97 | 18.74 / 41.86 | 10.09 / 21.26 | **19.68** / **42.29** |
| I\|H | 0.89 / 1.08 | 3.41 / 14.47 | 1.65 / 2.18 | 3.73 / 17.66 | 7.22 / 14.83 | **20.97** / **44.87** |
| I\|I | 0.72 / 1.05 | 3.38 / 13.39 | 1.32 / 1.38 | 3.52 / 16.80 | 6.42 / 13.22 | **18.85** / **40.84** |
| J\|S | 6.58 / 12.83 | – / – | **8.30** / 16.59 | – / – | 8.23 / **17.48** | – / – |
| J\|SS | 8.73 / 17.91 | – / – | **10.80** / **22.12** | – / – | 10.42 / 21.46 | – / – |
| J\|P | 7.03 / 14.88 | 10.27 / 19.98 | 9.57 / 19.16 | 13.36 / **30.12** | 9.30 / 18.57 | **14.45** / 29.34 |
| J\|SP | 6.75 / 14.15 | 7.94 / 15.83 | 9.37 / 18.90 | **12.74** / **24.99** | 9.04 / 17.75 | 12.32 / 24.17 |
| J\|D | 7.56 / 16.40 | 12.12 / 23.40 | 10.49 / 21.84 | **18.47** / **38.08** | 9.87 / 19.78 | 18.35 / 38.00 |
| J\|F | 4.44 / 9.58 | 11.97 / 24.74 | 10.11 / 21.37 | 16.40 / 36.22 | 8.63 / 17.01 | **17.09** / **36.41** |
| J\|G | 0.83 / 1.02 | 3.30 / 14.41 | 1.85 / 2.09 | 3.62 / 17.58 | 7.91 / 15.02 | **19.86** / **41.43** |
| J\|H | 0.82 / 1.08 | 3.32 / 13.69 | 1.25 / 1.34 | 3.55 / 17.36 | 6.29 / 13.19 | **18.05** / **39.94** |
| K\|S | 4.42 / 9.56 | – / – | **6.57** / 13.15 | – / – | 6.55 / **13.37** | – / – |
| K\|SS | 6.75 / 14.21 | – / – | **10.25** / **21.16** | – / – | 10.05 / 20.48 | – / – |
| K\|P | 6.27 / 13.25 | 8.49 / 17.04 | 8.09 / 16.68 | **12.43** / **25.51** | 7.46 / 15.08 | 12.40 / 25.50 |
| K\|SP | 5.95 / 12.16 | 6.23 / 12.20 | 7.46 / 14.87 | **10.87** / **22.03** | 7.05 / 13.58 | 10.70 / 21.68 |
| K\|D | 4.10 / 8.25 | 9.48 / 19.90 | 8.70 / 18.14 | **14.95** / **30.79** | 7.35 / 15.31 | 14.78 / 29.87 |
| K\|F | 4.16 / 8.89 | 10.46 / 22.41 | 7.15 / 16.94 | **17.20** / 35.50 | 7.23 / 14.62 | 17.09 / **35.80** |
| K\|G | 0.82 / 1.00 | 3.15 / 13.05 | 1.21 / 1.24 | 3.48 / 16.98 | 5.74 / 12.16 | **17.91** / **39.68** |
| L\|S | 3.80 / 7.33 | – / – | 5.50 / **11.05** | – / – | **5.52** / 10.98 | – / – |
| L\|SS | 5.79 / 11.30 | – / – | **8.91** / **18.17** | – / – | 8.74 / 17.66 | – / – |
| L\|P | 5.20 / 10.76 | 6.61 / 13.25 | 6.07 / 12.90 | **10.65** / **21.91** | 6.04 / 12.06 | 10.28 / 21.63 |
| L\|SP | 5.32 / 10.68 | 4.80 / 9.88 | 7.59 / 15.62 | **9.92** / 19.99 | 6.43 / 12.70 | 9.71 / **20.10** |
| L\|D | 3.57 / 7.01 | 8.44 / 16.57 | 7.14 / 14.77 | 13.74 / **28.28** | 6.88 / 13.76 | **13.81** / 28.26 |
| L\|F | 0.76 / 0.78 | 2.98 / 11.73 | 1.04 / 1.09 | 3.39 / 14.42 | 5.81 / 11.13 | **15.88** / **32.34** |
| M\|S | 2.85 / 5.60 | – / – | **4.58** / **9.20** | – / – | 4.53 / 8.66 | – / – |
| M\|SS | 4.65 / 9.16 | – / – | **7.52** / **16.01** | – / – | 7.10 / 14.87 | – / – |
| M\|P | 4.67 / 9.61 | 5.45 / 11.16 | 6.46 / 13.15 | 9.62 / **19.91** | 6.15 / 12.52 | **9.84** / 18.95 |
| M\|SP | 2.61 / 5.06 | 4.36 / 8.71 | 6.79 / 14.05 | 8.65 / 16.23 | 5.78 / 11.04 | **8.66** / **17.33** |
| M\|D | 2.93 / 6.04 | 6.30 / 12.75 | 4.75 / 12.43 | 11.62 / 23.91 | 4.49 / 10.38 | **11.77** / **25.59** |
| N\|S | 2.34 / 4.52 | – / – | **4.22** / **8.48** | – / – | 4.04 / 8.30 | – / – |
| N\|SS | 4.06 / 8.40 | – / – | **7.05** / **14.66** | – / – | 6.88 / 13.73 | – / – |
| N\|P | 2.08 / 4.33 | 4.18 / 8.46 | 5.75 / 11.47 | 8.26 / 16.66 | 5.54 / 11.02 | **8.39** / **17.60** |
| N\|SP | 1.86 / 3.75 | 2.62 / 5.30 | 1.01 / 1.11 | **7.83** / **15.82** | 3.78 / 8.59 | 7.48 / 15.54 |
| O\|S | 1.87 / 3.51 | – / – | 3.29 / **7.21** | – / – | **3.43** / 6.12 | – / – |
| O\|SS | 2.51 / 6.08 | – / – | **6.20** / **12.86** | – / – | 5.47 / 10.56 | – / – |

**same centers, nprim = 30** (1e9 integrals/s, FP64 / FP32; bold: fastest)

| pair | ORIG_VRR | ORIG_HRR | PREV_VRR | PREV_HRR | VRR | HRR |
| --- | --- | --- | --- | --- | --- | --- |
| P\|S | **15.05** / 26.51 | – / – | 14.98 / **27.56** | – / – | 14.98 / 27.43 | – / – |
| P\|SS | **25.64** / **48.37** | – / – | 25.40 / 46.32 | – / – | 25.40 / 46.27 | – / – |
| P\|P | 17.19 / 34.78 | **24.31** / 44.76 | 16.29 / 39.32 | 23.86 / 44.62 | 16.29 / 39.36 | 24.08 / **45.09** |
| SP\|S | 16.30 / 28.25 | – / – | 16.39 / **28.40** | – / – | **16.40** / 28.28 | – / – |
| SP\|SS | **23.76** / 39.85 | – / – | 23.52 / 43.19 | – / – | 23.52 / **44.65** | – / – |
| SP\|P | 14.03 / 29.22 | 18.03 / 34.40 | 23.23 / 34.84 | **27.70** / 55.09 | 24.06 / 34.83 | 27.24 / **55.23** |
| SP\|SP | 15.63 / 34.39 | 17.55 / 36.10 | 24.59 / 33.41 | **28.32** / **57.09** | 25.08 / 33.40 | 28.10 / 57.00 |
| D\|S | 16.94 / 30.83 | – / – | **17.00** / 31.54 | – / – | 16.99 / **31.61** | – / – |
| D\|SS | 19.66 / 38.83 | – / – | 25.14 / 39.88 | – / – | **25.38** / **39.90** | – / – |
| D\|P | 14.79 / 35.15 | 23.80 / 45.38 | 22.88 / 32.85 | 34.49 / **70.32** | 23.52 / 32.37 | **34.72** / 70.07 |
| D\|SP | 13.92 / 32.28 | 17.43 / 39.46 | 19.84 / 34.81 | **31.66** / **62.90** | 23.31 / 45.26 | 31.65 / 60.03 |
| D\|D | 12.27 / 34.38 | 32.47 / 71.14 | 19.88 / 38.28 | 43.93 / 88.86 | 25.27 / 50.70 | **44.91** / **89.81** |
| F\|S | **14.23** / 27.26 | – / – | 13.32 / 27.59 | – / – | 13.31 / **27.64** | – / – |
| F\|SS | 18.51 / **41.92** | – / – | 22.26 / 34.55 | – / – | **25.09** / 34.72 | – / – |
| F\|P | 13.56 / 37.86 | 25.75 / 62.65 | 21.85 / 37.93 | 37.18 / 74.99 | 24.86 / 46.64 | **37.80** / **76.12** |
| F\|SP | 11.39 / 28.26 | 18.34 / 44.02 | 18.66 / 38.29 | 26.73 / 52.66 | 21.27 / 42.84 | **28.81** / **56.31** |
| F\|D | 13.45 / 29.80 | 32.13 / 70.94 | 20.37 / 40.95 | 44.18 / 79.29 | 20.20 / 40.73 | **47.02** / **94.29** |
| F\|F | 11.89 / 25.10 | 31.45 / 69.57 | 17.14 / 34.55 | 37.41 / **74.40** | 17.51 / 36.15 | **37.47** / 74.11 |
| G\|S | 12.91 / 34.00 | – / – | 19.85 / **35.42** | – / – | **20.16** / 35.41 | – / – |
| G\|SS | 13.52 / 37.57 | – / – | 19.57 / 37.43 | – / – | **22.54** / **40.17** | – / – |
| G\|P | 12.66 / 32.25 | 24.65 / 56.72 | 19.24 / 38.50 | 33.54 / 60.32 | 20.25 / 41.06 | **37.37** / **74.29** |
| G\|SP | 11.65 / 25.63 | 15.70 / 33.19 | 18.92 / 37.63 | 24.81 / 49.57 | 18.62 / 37.75 | **28.74** / **58.40** |
| G\|D | 11.93 / 25.62 | 29.49 / 65.95 | 16.28 / 33.17 | **34.25** / 67.52 | 16.34 / 34.12 | 34.22 / **67.77** |
| G\|F | 10.47 / 22.68 | 25.57 / 54.38 | 15.09 / 30.94 | **32.46** / **68.04** | 15.09 / 29.99 | 32.45 / 66.51 |
| G\|G | 8.88 / 19.33 | 21.18 / 43.92 | 14.34 / 30.34 | 30.23 / 63.58 | 14.33 / 29.05 | **30.30** / **63.73** |
| H\|S | 12.09 / 28.83 | – / – | 16.89 / 28.93 | – / – | **18.07** / **28.95** | – / – |
| H\|SS | 13.19 / 31.91 | – / – | 18.20 / 36.49 | – / – | **20.75** / **40.81** | – / – |
| H\|P | 10.48 / 22.95 | 21.18 / 46.82 | 15.36 / 31.13 | 24.57 / 47.67 | 15.62 / 32.06 | **24.67** / **48.14** |
| H\|SP | 9.45 / 20.52 | 11.79 / 24.40 | 14.83 / 29.99 | **21.39** / **43.70** | 14.69 / 29.44 | 21.27 / 43.32 |
| H\|D | 10.05 / 21.36 | 22.29 / 45.16 | 15.07 / 30.71 | **27.98** / **57.48** | 14.78 / 30.14 | 27.88 / 56.60 |
| H\|F | 8.89 / 19.46 | 19.37 / 40.91 | 13.72 / 29.26 | **28.47** / 59.23 | 13.58 / 28.76 | 28.00 / **59.85** |
| H\|G | 5.47 / 11.90 | 19.06 / 40.16 | 12.96 / 27.84 | 27.27 / **57.47** | 12.74 / 26.05 | **27.34** / 57.26 |
| H\|H | 4.65 / 9.74 | 16.54 / 36.42 | 12.67 / 26.38 | 26.96 / **56.38** | 11.98 / 24.70 | **27.02** / 56.10 |
| I\|S | 9.42 / 21.97 | – / – | 11.36 / 21.89 | – / – | **11.98** / **24.02** | – / – |
| I\|SS | 11.20 / 23.92 | – / – | **15.39** / **31.25** | – / – | 14.45 / 29.65 | – / – |
| I\|P | 9.01 / 19.44 | 15.09 / 31.80 | 12.25 / 24.95 | **19.20** / **39.20** | 12.63 / 26.25 | 19.19 / 39.10 |
| I\|SP | 8.22 / 16.73 | 9.78 / 20.71 | 12.21 / 25.34 | 16.41 / 33.60 | 12.15 / 24.59 | **16.64** / **33.72** |
| I\|D | 8.23 / 17.83 | 16.34 / 33.47 | 12.44 / 26.27 | 23.39 / **49.13** | 12.01 / 24.80 | **23.73** / 48.43 |
| I\|F | 4.79 / 10.43 | 17.63 / 35.80 | 12.58 / 21.75 | 24.96 / **51.67** | 11.76 / 23.84 | **24.99** / 51.65 |
| I\|G | 4.78 / 10.00 | 15.74 / 34.86 | 12.23 / 25.49 | 25.50 / 54.15 | 12.04 / 24.99 | **25.96** / **54.37** |
| I\|H | 0.84 / 1.02 | 7.46 / 23.79 | 1.59 / 2.07 | 9.01 / 34.53 | 7.64 / 15.37 | **27.57** / **57.34** |
| I\|I | 0.70 / 0.99 | 7.26 / 22.05 | 1.26 / 1.30 | 8.65 / 33.42 | 6.68 / 13.93 | **25.31** / **54.57** |
| J\|S | 6.54 / 12.80 | – / – | 8.57 / 17.11 | – / – | **8.66** / **17.92** | – / – |
| J\|SS | 8.75 / 17.48 | – / – | **11.35** / **23.40** | – / – | 10.70 / 22.09 | – / – |
| J\|P | 6.94 / 14.90 | 10.56 / 21.77 | 9.84 / 20.32 | 14.54 / **32.18** | 10.06 / 20.18 | **15.40** / 32.02 |
| J\|SP | 6.84 / 14.23 | 8.25 / 16.64 | 9.91 / 20.33 | **13.88** / **27.89** | 9.93 / 19.66 | 13.37 / 27.35 |
| J\|D | 7.56 / 16.19 | 13.60 / 26.55 | 11.10 / 23.76 | **20.57** / 42.46 | 11.17 / 22.40 | 20.49 / **42.53** |
| J\|F | 4.39 / 9.28 | 14.01 / 30.08 | 11.39 / 23.57 | 22.09 / 46.78 | 10.50 / 20.93 | **22.46** / **46.81** |
| J\|G | 0.78 / 0.96 | 7.05 / 22.73 | 1.78 / 1.97 | 8.69 / 33.44 | 9.16 / 16.08 | **25.61** / **52.86** |
| J\|H | 0.77 / 1.01 | 7.04 / 22.18 | 1.19 / 1.26 | 8.52 / 34.20 | 6.57 / 13.67 | **24.82** / **54.08** |
| K\|S | 4.51 / 9.23 | – / – | 6.76 / 13.57 | – / – | **6.78** / **13.82** | – / – |
| K\|SS | 6.65 / 13.90 | – / – | 10.72 / **22.23** | – / – | **10.82** / 22.07 | – / – |
| K\|P | 6.35 / 13.30 | 8.80 / 18.63 | 8.35 / 17.54 | **13.32** / **27.22** | 8.30 / 16.77 | 13.30 / 27.20 |
| K\|SP | 5.81 / 12.18 | 6.91 / 14.03 | 7.71 / 16.16 | **12.00** / 24.76 | 7.91 / 15.51 | 11.84 / **24.93** |
| K\|D | 4.04 / 8.09 | 10.68 / 23.08 | 9.59 / 20.01 | **17.98** / **36.93** | 8.98 / 18.51 | 17.88 / 36.36 |
| K\|F | 4.12 / 8.66 | 12.02 / 25.25 | 8.26 / 19.70 | **21.76** / 44.85 | 8.41 / 15.95 | 21.70 / **45.01** |
| K\|G | 0.76 / 0.93 | 6.48 / 20.79 | 1.15 / 1.17 | 8.25 / 32.40 | 6.03 / 12.59 | **22.22** / **50.91** |
| L\|S | 3.75 / 7.56 | – / – | **5.60** / **11.30** | – / – | 5.58 / 11.29 | – / – |
| L\|SS | 5.72 / 11.52 | – / – | **9.40** / **19.09** | – / – | 9.35 / 18.79 | – / – |
| L\|P | 5.06 / 10.69 | 6.87 / 14.31 | 6.69 / 13.94 | **11.47** / **23.89** | 6.83 / 13.60 | 11.41 / 23.75 |
| L\|SP | 5.07 / 10.63 | 5.22 / 11.12 | 8.33 / 17.08 | **11.07** / **22.52** | 7.73 / 15.51 | 10.73 / 22.48 |
| L\|D | 3.51 / 6.82 | 9.40 / 18.90 | 7.95 / 16.32 | **16.58** / **33.99** | 7.80 / 15.87 | 16.56 / 33.89 |
| L\|F | 0.71 / 0.73 | 5.75 / 16.76 | 0.99 / 1.02 | 7.73 / 23.82 | 6.00 / 11.33 | **19.71** / **41.23** |
| M\|S | 2.78 / 5.68 | – / – | 4.74 / **9.74** | – / – | **4.78** / 9.48 | – / – |
| M\|SS | 4.62 / 9.14 | – / – | 7.73 / **16.45** | – / – | **7.79** / 16.09 | – / – |
| M\|P | 4.61 / 9.68 | 5.85 / 12.48 | 7.04 / 14.36 | 10.52 / **21.65** | 6.90 / 14.14 | **10.61** / 21.16 |
| M\|SP | 2.50 / 4.93 | 4.80 / 9.63 | 7.45 / 15.30 | 9.62 / 18.99 | 6.44 / 12.17 | **9.67** / **19.58** |
| M\|D | 2.90 / 5.94 | 6.98 / 14.46 | 4.96 / 14.54 | **13.94** / 29.38 | 4.77 / 11.26 | 13.76 / **30.80** |
| N\|S | 2.33 / 4.56 | – / – | **4.32** / **8.76** | – / – | 4.29 / 8.69 | – / – |
| N\|SS | 3.93 / 8.45 | – / – | 7.07 / **15.06** | – / – | **7.32** / 14.79 | – / – |
| N\|P | 2.05 / 4.26 | 4.66 / 9.41 | 6.23 / 12.77 | **9.30** / **18.50** | 6.17 / 12.58 | 9.11 / 18.40 |
| N\|SP | 1.83 / 3.68 | 2.81 / 5.64 | 0.96 / 1.04 | **8.74** / **17.83** | 3.94 / 9.07 | 8.56 / 17.66 |
| O\|S | 1.84 / 3.57 | – / – | 3.44 / **7.61** | – / – | **3.54** / 6.29 | – / – |
| O\|SS | 2.46 / 6.20 | – / – | **6.48** / **13.57** | – / – | 5.88 / 11.79 | – / – |

## 6. The generator options, timed

The defaults choose per kernel: `method='auto'` and `hrr_method='auto'` keep the candidate with the fewest
operations per grid point (`codegen.count_ops`), `store_order='auto'` the greedy order where the original order
would keep more than 32 values live. Operation counts are not always a reliable guide to speed, so every kernel was
also generated with each option forced and timed against the default in the same executables (192 points; methods
set, 1,368 kernels). A forced kernel whose source is identical to the default's measures the timing noise: of
these 4,320 cases, 90% are within ±3% of the default and 2.1% differ by more than 10% (at most 0.78 and 1.27).

Which forced option each default kernel equals (source identical):

| kernels | the default is |
| --- | --- |
| VRR, different centers (42) | `'hgp'` for 39 (`'dag'` for P\|P, SP\|P, SP\|SP); `'end'` order for 17, `'greedy'` for 25 |
| VRR, same center (74) | `'cse'` for 59, `'dag'` for 15 (X\|S, X\|SS with LA ≥ 8, L\|SP, M\|P, M\|SP, N\|P, N\|SP); `'end'` for 20, `'greedy'` for 56 (2 equal both) |
| HRR, different centers (24) | base `'dag'` (the only candidate); HRR step `'cse'` for 20, `'dag'` for 4 (F\|F, G\|F, G\|G, H\|F) |
| HRR, same center (48) | base `'cse'` for 18, `'dag'` for 30; the HRR step is a relabeling (both forms identical) |
| HRR_FR (42) | `'end'` for 14, `'greedy'` for 11, mixed (one body each) for 17 |

Speed of each forced option relative to the default (geometric mean over the pairs and both precisions [min ..
max]; "default >10% slower": cases where the fastest variant is more than 1.1x the default):

**VRR, different centers** (speed of the variant / the default kernel; geometric mean over the pairs and both precisions [min .. max]; default >10% slower: cases where the fastest variant is more than 1.1x the default)

| nprim | method cse | method dag | method hgp | store_order end | store_order greedy | best / default | default >10% slower |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.49 [0.14 .. 1.02] | 0.88 [0.46 .. 1.02] | 1.00 [0.95 .. 1.08] | 0.93 [0.76 .. 1.09] | 0.95 [0.68 .. 1.08] | 1.01 [1.00 .. 1.09] | 0 / 84 |
| 2 | 0.49 [0.14 .. 1.02] | 0.88 [0.45 .. 1.01] | 1.00 [0.86 .. 1.05] | 0.93 [0.78 .. 1.05] | 0.95 [0.68 .. 1.04] | 1.00 [1.00 .. 1.05] | 0 / 84 |
| 10 | 0.46 [0.13 .. 1.01] | 0.87 [0.37 .. 1.04] | 1.00 [0.93 .. 1.09] | 0.95 [0.75 .. 1.07] | 0.96 [0.65 .. 1.08] | 1.01 [1.00 .. 1.09] | 0 / 84 |
| 30 | 0.45 [0.12 .. 1.02] | 0.87 [0.34 .. 1.02] | 1.00 [0.97 .. 1.10] | 0.95 [0.74 .. 1.03] | 0.96 [0.64 .. 1.09] | 1.01 [1.00 .. 1.10] | 0 / 84 |

**VRR, same centers** (speed of the variant / the default kernel; geometric mean over the pairs and both precisions [min .. max]; default >10% slower: cases where the fastest variant is more than 1.1x the default)

| nprim | method cse | method dag | store_order end | store_order greedy | best / default | default >10% slower |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.92 [0.45 .. 1.11] | 0.73 [0.16 .. 1.24] | 0.95 [0.72 .. 1.30] | 0.95 [0.57 .. 1.10] | 1.03 [1.00 .. 1.30] | 23 / 148 |
| 2 | 0.92 [0.44 .. 1.06] | 0.77 [0.20 .. 1.37] | 0.96 [0.73 .. 1.27] | 0.96 [0.66 .. 1.03] | 1.04 [1.00 .. 1.37] | 25 / 148 |
| 10 | 0.92 [0.37 .. 1.26] | 0.73 [0.13 .. 1.56] | 0.97 [0.73 .. 1.34] | 0.99 [0.75 .. 1.18] | 1.04 [1.00 .. 1.56] | 21 / 148 |
| 30 | 0.92 [0.35 .. 1.27] | 0.72 [0.14 .. 1.60] | 0.97 [0.72 .. 1.49] | 0.99 [0.75 .. 1.18] | 1.04 [1.00 .. 1.60] | 24 / 148 |

**HRR, different centers** (speed of the variant / the default kernel; geometric mean over the pairs and both precisions [min .. max]; default >10% slower: cases where the fastest variant is more than 1.1x the default)

| nprim | method cse | method dag | hrr_method cse | hrr_method dag | store_order end | store_order greedy | best / default | default >10% slower |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.80 [0.54 .. 1.02] | 1.00 [0.88 .. 1.12] | 0.99 [0.85 .. 1.12] | 1.00 [0.84 .. 1.16] | 0.89 [0.68 .. 1.12] | 1.01 [0.97 .. 1.20] | 1.02 [1.00 .. 1.20] | 4 / 48 |
| 2 | 0.74 [0.55 .. 1.01] | 1.00 [0.89 .. 1.09] | 0.99 [0.77 .. 1.08] | 1.00 [0.92 .. 1.10] | 0.90 [0.65 .. 1.04] | 1.00 [0.90 .. 1.10] | 1.02 [1.00 .. 1.10] | 1 / 48 |
| 10 | 0.71 [0.39 .. 1.00] | 1.00 [0.88 .. 1.04] | 0.99 [0.92 .. 1.05] | 1.00 [0.98 .. 1.04] | 0.92 [0.78 .. 1.01] | 1.00 [0.85 .. 1.04] | 1.01 [1.00 .. 1.05] | 0 / 48 |
| 30 | 0.70 [0.36 .. 1.01] | 1.00 [0.88 .. 1.03] | 1.00 [0.96 .. 1.03] | 1.00 [0.99 .. 1.02] | 0.93 [0.81 .. 1.00] | 1.00 [0.84 .. 1.02] | 1.01 [1.00 .. 1.03] | 0 / 48 |

**HRR, same centers** (speed of the variant / the default kernel; geometric mean over the pairs and both precisions [min .. max]; default >10% slower: cases where the fastest variant is more than 1.1x the default)

| nprim | method cse | method dag | hrr_method cse | hrr_method dag | store_order end | store_order greedy | best / default | default >10% slower |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.87 [0.54 .. 1.06] | 0.99 [0.87 .. 1.12] | 1.00 [0.93 .. 1.11] | 1.00 [0.92 .. 1.11] | 0.97 [0.84 .. 1.10] | 1.00 [0.86 .. 1.11] | 1.02 [1.00 .. 1.12] | 4 / 96 |
| 2 | 0.82 [0.48 .. 1.01] | 0.98 [0.82 .. 1.11] | 1.00 [0.89 .. 1.11] | 1.00 [0.83 .. 1.12] | 0.96 [0.83 .. 1.11] | 1.00 [0.87 .. 1.11] | 1.02 [1.00 .. 1.12] | 4 / 96 |
| 10 | 0.74 [0.37 .. 1.01] | 0.97 [0.74 .. 1.07] | 1.00 [0.87 .. 1.07] | 1.00 [0.80 .. 1.08] | 0.95 [0.71 .. 1.04] | 1.00 [0.89 .. 1.08] | 1.01 [1.00 .. 1.08] | 0 / 96 |
| 30 | 0.71 [0.33 .. 1.01] | 0.97 [0.71 .. 1.09] | 1.00 [0.87 .. 1.09] | 1.00 [0.78 .. 1.09] | 0.94 [0.68 .. 1.03] | 1.00 [0.89 .. 1.08] | 1.01 [1.00 .. 1.09] | 0 / 96 |

**HRR_FR, different centers** (speed of the variant / the default kernel; geometric mean over the pairs and both precisions [min .. max]; default >10% slower: cases where the fastest variant is more than 1.1x the default)

| nprim | store_order end | store_order greedy | best / default | default >10% slower |
| --- | --- | --- | --- | --- |
| 1 | 1.00 [0.84 .. 1.42] | 1.01 [0.78 .. 1.48] | 1.04 [1.00 .. 1.48] | 8 / 84 |
| 2 | 1.00 [0.85 .. 1.37] | 1.01 [0.80 .. 1.38] | 1.04 [1.00 .. 1.38] | 6 / 84 |
| 10 | 0.99 [0.86 .. 1.24] | 1.01 [0.85 .. 1.14] | 1.03 [1.00 .. 1.24] | 7 / 84 |
| 30 | 0.98 [0.82 .. 1.14] | 1.02 [0.88 .. 1.25] | 1.03 [1.00 .. 1.25] | 7 / 84 |

Pairs where a forced option (with a source different from the default's) is more than 10% faster than the default
in at least 5 of the 8 cases (nprim 1, 2, 10, 30 × FP64, FP32), geometric mean over the 8 cases:

| kernel | default | faster option | variant / default |
| --- | --- | --- | --- |
| VRR SP\|P same center | `'cse'`, `'end'` | `method='dag'` | 1.14 [1.01 .. 1.26] |
| VRR F\|S same center | `'cse'`, `'end'` | `method='dag'` | 1.39 [1.09 .. 1.60] |
| VRR K\|SP same center | `'cse'`, `'greedy'` | `method='dag'` | 1.17 [1.10 .. 1.21] |
| VRR K\|F same center | `'cse'`, `'greedy'` | `store_order='end'` | 1.07 [0.86 .. 1.30] |

**Conclusions.**

* The operation count picks well almost everywhere. Different-center VRR: no forced option is more than 10% faster
  than the default in any case (`'hgp'`, the usual choice, ties; `'dag'` is 0.87x, the unrolled `'cse'` 0.46x).
  HRR kernels: the default is within 2% of the best variant on average, with 0–4 cases more than 10% behind out of
  48–96, all within the noise.
* The exceptions are a few same-center VRR kernels where `'dag'` has more operations than `'cse'` but runs faster
  (X|S and X|P types: SP|P, F|S, K|SP consistently; P|P, SP|SP, J|S, J|SS at some nprim). The default is 3–4% behind
  the best variant on average over the same-center VRR kernels.
* `store_order`: forcing `'end'` costs 5–7% on average, `'greedy'` 1–5%; the `'auto'` rule holds. For HRR_FR,
  `'end'` or `'greedy'` is 10–48% faster than the default in 6–8 of 84 cases (D|D, H|SP, G|F at nprim 1–2), but not
  consistently enough to point to a better rule.
* Recommendation (not applied, the options are kept): `'auto'` can stay as it is. If the options are dropped later,
  the data supports keeping the automatic choices without the user-facing forced values; the one refinement worth
  testing would be `'dag'` for the same-center VRR kernels of X|S / X|P type.

## 7. Kernel choice: rules and switch

### 7.1 Rules (`switch_gen.py`)

Bit 3 of the kernel id now means frame rotation (HRR_FR), for different centers only. With the SHG kernels gone, the
same-center choice is VRR or HRR. The rules follow the user's criteria: kernels within 10% count as equal, cases with
nprim > 1 count as realistic only for B = S, SS, P, SP with LA + LB ≤ 5, and one rule serves every batch size.

```cpp
    bool fr = false, hrr = false;
    if (!same_center) {
        // frame rotation (HRR_FR) from nprim_fr primitives on; below: VRR (HRR for LB >= 2 at nprim >= 2)
        const size_t nprim_fr = (vlb.size() == 1 && LBmax == 0) ? 3         // X|S
                              : LBmax <= 1 ? 4                              // X|P, X|SP, X|SS
                              : 10;                                         // LB >= 2 (rare with nprim > 1)
        if (nprim >= nprim_fr) fr = hrr = true;
        else hrr = nprim >= 2 && LBmax >= 2;
    } else {
        // VRR at one primitive, HRR from two primitives on (X|S, X|SS: VRR)
        hrr = nprim >= 2;
    }
    if (fr) bits |= 1u << 3;                                                // HRR_FR kernel
    if (hrr && (fr || LBmax > 0)) bits |= 1u << 2;                          // HRR kernel
```

The different-center part is the frame-rotation round's simplified rule, unchanged: the new data (with nprim 3, 4,
5 added) do not support anything better.

Speed of the chosen kernel / the fastest of VRR, HRR, HRR_FR (geometric mean; in parentheses the share of cases
within 10% of the fastest):

| cases | 128 points | 192 points |
| --- | --- | --- |
| all (nprim 1, 2, 10, 30; 928) | 99.4% (97.5%) | 99.7% (98.9%) |
| realistic (484) | 99.2% (96.3%) | 99.5% (98.1%) |
| different centers, nprim 1, 2, 3, 4, 5, 10, 30 (588) | 97.8% (91.3%) | 98.1% (92.2%) |
| different centers, realistic, all nprim | 98.8% (94.3%) | 98.8% (95.2%) |
| different centers, nprim 3, 4, 5 | 95.6% (81.7%) | 96.0% (83.3%) |

Alternative frame-rotation thresholds (for B = S / P / SS / SP / LB ≥ 2), different centers, all nprim:

| thresholds S / P / SS / SP / LB ≥ 2 | batch | all | realistic | nprim 3–5 |
| --- | --- | --- | --- | --- |
| 3/4/4/4/10 (current) | 128 | 97.8% (91.3%) | 98.8% (94.3%) | 95.6% (81.7%) |
| 3/4/4/4/10 (current) | 192 | 98.1% (92.2%) | 98.8% (95.2%) | 96.0% (83.3%) |
| 3/4/4/5/10 | 128 | 98.0% (91.5%) | 98.7% (93.8%) | 96.1% (82.1%) |
| 3/4/4/5/10 | 192 | 98.2% (92.2%) | 98.8% (94.6%) | 96.2% (83.3%) |
| 3/4/4/10/10 | 128 | 98.0% (91.0%) | 98.4% (92.0%) | 96.0% (81.0%) |
| 3/4/4/10/10 | 192 | 98.0% (91.3%) | 98.4% (92.9%) | 95.7% (81.3%) |
| 3/5/5/5/10 | 128 | 98.1% (92.0%) | 98.6% (93.2%) | 96.4% (83.3%) |
| 3/5/5/5/10 | 192 | 98.2% (91.8%) | 98.7% (93.2%) | 96.3% (82.5%) |
| 3/4/5/10/10 | 128 | 98.3% (92.0%) | 98.4% (92.0%) | 96.6% (83.3%) |
| 3/4/5/10/10 | 192 | 98.2% (92.2%) | 98.5% (92.6%) | 96.2% (83.3%) |
| 4/4/4/4/10 | 128 | 97.6% (90.5%) | 98.5% (93.5%) | 95.1% (79.8%) |
| 4/4/4/4/10 | 192 | 97.8% (91.0%) | 98.5% (94.0%) | 95.3% (80.6%) |
| 3/5/5/10/10 | 128 | 98.1% (91.5%) | 98.3% (91.4%) | 96.3% (82.1%) |
| 3/5/5/10/10 | 192 | 98.0% (91.0%) | 98.3% (91.4%) | 95.8% (80.6%) |
| 3/4/5/5/10 | 128 | 98.3% (92.5%) | 98.8% (93.8%) | 96.6% (84.5%) |
| 3/4/5/5/10 | 192 | 98.4% (93.0%) | 98.8% (94.3%) | 96.6% (85.3%) |

All are within half a percent of each other on the realistic cases; the current one is the simplest and best or
tied there.

Cases more than 10% from the fastest kernel (nprim 1, 2, 10, 30):

* different centers: F|F and G|F at nprim 1 (HRR 1.12–1.16x VRR); H|D, I|D at nprim 2 (VRR 1.15–1.47x HRR, 128 points,
  FP64); H|F at nprim 10 (HRR 1.25x HRR_FR, 128 points FP64). None is realistic except the nprim 1 ones.
* same center, nprim 1: HRR is 1.10–1.37x VRR for some pairs with LA + LB ≥ 9 (H|G, H|H, I|F, J|H, K|D, K|G, L|D, L|F,
  M|D at 128 points FP64; N|P, N|SP, M|SP, K|G in both sizes) but 0.7–0.9x for others or in the other precision or
  size; no simple rule captures it.
* same center, nprim 2: P|P FP32 (VRR 1.45–1.49x HRR; FP64 equal); L|SP, M|P at 128 points FP64.

The crossovers at nprim 3–5 (HRR_FR / the faster OS kernel; first nprim where HRR_FR is the fastest, FP64 / FP32):

(192 points, FP64 / FP32; 128 points in `results/zen5/simplified/nprim345/gb128/`)

| pair | nprim 2 | 3 | 4 | 5 | 10 | first (FP64 / FP32) | rule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 0.86/0.93 | 1.05/1.26 | 1.11/1.45 | 1.21/1.57 | 1.45/1.70 | 3/3 | 3 |
| P\|SS | 0.51/0.69 | 0.74/0.95 | 0.86/1.19 | 0.98/1.34 | 1.27/1.78 | 10/4 | 4 |
| SP\|S | 0.63/0.85 | 0.85/1.14 | 0.93/1.35 | 1.02/1.44 | 1.28/1.68 | 5/3 | 3 |
| SP\|SS | 0.73/0.54 | 0.93/0.77 | 1.14/0.93 | 1.18/1.08 | 1.69/1.48 | 4/5 | 4 |
| D\|S | 0.67/0.59 | 0.85/0.78 | 1.05/0.91 | 1.13/1.03 | 1.50/1.32 | 4/5 | 3 |
| D\|SS | 0.68/0.54 | 0.87/0.80 | 1.00/0.93 | 1.05/1.05 | 1.27/1.50 | 4/5 | 4 |
| P\|P | 0.61/0.52 | 0.83/0.76 | 1.02/0.93 | 1.13/1.04 | 1.59/1.34 | 4/5 | 4 |
| SP\|P | 0.64/0.52 | 0.90/0.72 | 1.03/0.87 | 1.10/1.03 | 1.35/1.42 | 4/5 | 4 |
| SP\|SP | 0.70/0.65 | 0.92/0.83 | 1.03/0.96 | 1.12/1.09 | 1.35/1.23 | 4/5 | 4 |
| D\|P | 0.78/0.75 | 1.03/0.97 | 1.16/1.08 | 1.27/1.20 | 1.59/1.51 | 3/4 | 4 |
| D\|SP | 0.76/0.69 | 0.98/0.90 | 1.08/1.03 | 1.16/1.13 | 1.40/1.41 | 4/4 | 4 |
| F\|S | 0.94/0.75 | 1.25/1.01 | 1.47/1.23 | 1.64/1.37 | 2.14/1.83 | 3/3 | 3 |
| F\|SS | 0.62/0.62 | 0.83/0.77 | 0.96/0.91 | 1.06/1.00 | 1.38/1.32 | 5/10 | 4 |
| F\|P | 0.75/0.67 | 0.99/0.86 | 1.13/1.01 | 1.30/1.12 | 1.75/1.53 | 4/4 | 4 |
| F\|SP | 0.63/0.59 | 0.81/0.75 | 0.91/0.84 | 1.04/0.97 | 1.44/1.33 | 5/10 | 4 |
| G\|S | 0.99/0.95 | 1.34/1.23 | 1.57/1.46 | 1.78/1.64 | 2.37/2.23 | 3/3 | 3 |
| G\|SS | 0.61/0.57 | 0.81/0.78 | 0.98/0.92 | 1.09/1.03 | 1.49/1.41 | 5/5 | 4 |
| G\|P | 0.59/0.54 | 0.81/0.72 | 0.97/0.86 | 1.12/1.01 | 1.66/1.49 | 5/5 | 4 |
| G\|SP | 0.47/0.48 | 0.70/0.72 | 0.82/0.83 | 0.93/0.96 | 1.30/1.37 | 10/10 | 4 |
| H\|S | 1.05/0.95 | 1.34/1.27 | 1.61/1.56 | 1.90/1.78 | 2.66/2.50 | 2/3 | 3 |
| H\|SS | 0.63/0.59 | 0.87/0.79 | 1.05/0.96 | 1.21/1.08 | 1.72/1.60 | 4/5 | 4 |
| H\|P | 0.55/0.52 | 0.83/0.72 | 1.00/0.86 | 1.14/0.99 | 1.72/1.59 | 5/10 | 4 |
| H\|SP | 0.53/0.48 | 0.72/0.66 | 0.85/0.79 | 0.94/0.90 | 1.40/1.30 | 10/10 | 4 |
| I\|S | 0.80/0.81 | 1.05/1.12 | 1.26/1.37 | 1.39/1.63 | 1.88/2.33 | 3/3 | 3 |
| I\|SS | 0.44/0.46 | 0.67/0.69 | 0.87/0.86 | 1.03/1.03 | 1.60/1.59 | 5/5 | 4 |
| I\|P | 0.58/0.46 | 0.79/0.68 | 0.96/0.83 | 1.11/0.96 | 1.73/1.37 | 5/10 | 4 |
| I\|SP | 0.43/0.44 | 0.62/0.63 | 0.73/0.74 | 0.84/0.85 | 1.23/1.28 | 10/10 | 4 |
| J\|S | 0.87/0.73 | 1.29/1.05 | 1.59/1.31 | 1.86/1.53 | 2.74/2.38 | 3/3 | 3 |
| J\|SS | 0.43/0.42 | 0.71/0.64 | 0.85/0.78 | 0.99/0.90 | 1.43/1.44 | 10/10 | 4 |
| J\|P | 0.53/0.49 | 0.82/0.72 | 0.96/0.86 | 1.09/0.96 | 1.58/1.51 | 5/10 | 4 |
| J\|SP | 0.35/0.38 | 0.56/0.57 | 0.65/0.68 | 0.74/0.78 | 1.23/1.15 | 10/10 | 4 |
| K\|S | 0.80/0.63 | 1.20/0.98 | 1.47/1.20 | 1.69/1.39 | 2.54/2.07 | 3/4 | 3 |
| K\|SS | 0.41/0.43 | 0.76/0.71 | 0.88/0.83 | 1.00/0.96 | 1.43/1.46 | 10/10 | 4 |
| D\|D | 0.56/0.58 | 0.68/0.64 | 0.81/0.78 | 0.89/0.86 | 1.29/1.23 | 10/10 | 10 |
| F\|D | 0.58/0.58 | 0.69/0.70 | 0.81/0.81 | 0.90/0.91 | 1.39/1.35 | 10/10 | 10 |
| F\|F | 0.45/0.54 | 0.74/0.65 | 0.84/0.76 | 0.93/0.88 | 1.15/1.27 | 10/10 | 10 |
| G\|D | 0.51/0.45 | 0.56/0.55 | 0.69/0.67 | 0.76/0.76 | 1.37/1.18 | 10/10 | 10 |
| G\|F | 0.46/0.46 | 0.55/0.56 | 0.64/0.66 | 0.74/0.73 | 1.11/1.12 | 10/10 | 10 |
| H\|D | 0.53/0.48 | 0.60/0.64 | 0.72/0.74 | 0.82/0.83 | 1.31/1.20 | 10/10 | 10 |
| G\|G | 0.54/0.46 | 0.57/0.55 | 0.65/0.63 | 0.71/0.70 | 1.10/1.03 | 10/10 | 10 |
| H\|F | 0.38/0.43 | 0.52/0.52 | 0.60/0.60 | 0.68/0.68 | 0.92/0.98 | >10/>10 | 10 |
| I\|D | 0.41/0.43 | 0.54/0.58 | 0.64/0.67 | 0.73/0.75 | 1.13/1.09 | 10/10 | 10 |

### 7.2 Switch

* Labels: VRR, HRR and HRR_FR (for both values of the HRR bit) for every different-center pair with LA + LB ≤ 8;
  VRR and HRR for every same-center pair with LA + LB ≤ 12; a pair without an OS HRR kernel (LB = 0) takes VRR for
  both values of the HRR bit. The S|S block has a label for every value of the flag bits (24: bit 3 only for
  different centers). 346 labels, 235 kernels (VRR 118, HRR 74, HRR_FR 43).
* Names without prefix (`VRR_D_P<T>(...)`, `HRR_FR_D_P<T>(...)`); `--prefix` is gone.
* `snk_kernel_id(vla, vlb, LAmax, LBmax, nprim, same_center)` keeps its signature, guards and `UINT32_MAX` for
  shells or pairs without a case.
* Tests (git-ignored `bench/grid_work/switch_test_fr/`): the id test (1,856 rule cases at 128 and 192 points, 4,720
  in-range calls per size, edge cases, the S|S block) passed with 0 failures; the dispatch test called all 322 labels
  through the compiled switch at 128 and 192 points, nprim 1, 2, 10 (7,728 comparisons against the original VRR
  kernel in long double, 0 failed).

## 8. Export

In `/home/j1438/berkeley/integral_optimizations/` (the previous export folders were already gone; `switch_case.C`,
`pure/` and the `.tex` file were not touched):

| file | content |
| --- | --- |
| `CODEGEN_VRR/` | 118 kernels `VRR_<A>_<B>[_SAMECENTER].{h,C}` |
| `CODEGEN_HRR/` | 74 kernels `HRR_<A>_<B>[_SAMECENTER].{h,C}` |
| `CODEGEN_HRR_FR/` | 43 kernels `HRR_FR_<A>_<B>.{h,C}` |
| `include.h`, `cmake.txt` | 235 lines each, in the switch's order |
| `kernel_switch.C` | `snk_kernel_id()` and the switch body (`python switch_gen.py`) |

Checks: the 470 files are identical to the sources tested in the grid suite and the dispatch test; `veccheck.py`
passes on all 235 (411 grid loops); every file compiles with `-std=c++11 -O3 -march=native -ffast-math -Wall -Wextra`
(the only warnings: 3,268 `-Wunused-parameter` from `-Wextra`, arguments a kernel does not need) and links with the switch; `snk_kernel_id()` returns 0x10004c for D|P at nprim 10 (HRR_FR) and 0x400210
for G|G same center at nprim 1 (VRR).

## 9. Generation, compile cost and code size

Compile time (user CPU seconds, one translation unit per kernel, `-std=c++11 -O3 -march=native -ffast-math`) and
code size (text of the object) of the grid suite's kernels, this round against the previous generator (`f413f1e`,
with `GCC ivdep` in place of `omp simd`):

| kernels | compile total | median | max | code total | median |
| --- | --- | --- | --- | --- | --- |
| VRR, different centers (42) | 309 s (prev 230 s) | 2.9 s (2.2 s) | 69 s (32 s) | 6.7 MB (5.9 MB) | 94 KB (87 KB) |
| VRR, same center (74) | 3,439 s (2,584 s) | 6.8 s (6.9 s) | 312 s (328 s) | 24.7 MB (18.9 MB) | 182 KB (159 KB) |
| HRR, different centers (24) | 142 s (61 s) | 4.1 s (2.1 s) | 36 s (8 s) | 4.0 MB (1.6 MB) | 135 KB (56 KB) |
| HRR, same center (48) | 311 s (160 s) | 5.3 s (3.2 s) | 23 s (9 s) | 11.3 MB (4.4 MB) | 182 KB (84 KB) |
| HRR_FR (42) | 2,271 s | 7.0 s | 449 s | 9.3 MB | 143 KB |
| original generator, for reference: VRR / HRR | | | | 37.1 / 19.7 MB | |

(`results/zen5/simplified/compile_cost.json`; the vectorization check's tables are in `results/zen5/simplified/veccheck/`.)

Where the growth comes from:
* **HRR and HRR_FR:** the small-batch path now has its own instantiations of the per-primitive body (runtime trip
  count, with vector remainder loops) instead of reusing the full-tile one on padded inputs. Those padded copies
  cannot be vectorized loops without OpenMP flags (section 2.4). The path only runs for batches smaller than one tile
  (8–64 points), so the time per call does not change. HRR_FR (1,226 s in the frame-rotation round, with
  `-fopenmp-simd`) also compiles its larger finish steps with vector remainders.
* **VRR:** the third instantiation of the tile body (the last primitive writes the integrals) and the split loops of
  the large same-center kernels (recomputed temporaries).

Generation: the main set (the 582 kernels not yet cached: this generator's 230 and the original and previous
generators') took 543 s on 44 processes, the forced options (1,022 kernels) 532 s. Without the stored plans, generating a different-center kernel no longer reads and rebuilds a plan.

## 10. Observations and possible next steps

* **Path search.** Removed. It was worth 5–21% for LA + LB = 7–8 and nothing up to LA + LB = 4. For uncontracted
  high-L pairs at nprim = 1 (VRR) this costs 3–9%. It is in the history (`f413f1e`) if it is wanted back. The stored
  plans alone (without the search) would be about 200 lines.
* **Same-center VRR, `'dag'` vs `'cse'`.** For X|S and X|P same-center pairs (SP|P, F|S, K|SP consistently, P|P,
  SP|SP, J|S at some nprim) the DAG is faster despite more operations. A rule "same center, LB ≤ 1: 'dag'" could be
  timed. These pairs are rare (same-center integrals are a small share).
* **Same center at nprim 1, high L.** HRR is sometimes faster than VRR (LA + LB ≥ 9), but not consistently across
  precisions and batch sizes.
* **The small-batch path.** The cost of strict vectorization is code size for the HRR kernels. If the host never
  calls a kernel with fewer points than a tile, the path could be dropped (an assertion instead), which would bring
  HRR / HRR_FR code size back to the previous level.
* **Frame-rotation thresholds.** They were measured at nprim 3, 4, 5 and are unchanged; X|SP with LA ≥ 4 and X|SS
  with LA ≥ 7 cross later (between 5 and 10).
* **`SNK_SIMD` with other compilers.** It falls back to `omp simd` (honored with `-fopenmp-simd`); clang and the
  Intel compilers were not tested in this round.

## 11. Prompts and console output

The user's prompts (with the answers to Claude's questions and the plan decisions) and Claude's text messages of this round, from the session log, in order (UTC). Tool calls and their output are not included. The last message (the final summary) was written after this report.

**Prompt** (2026-12-18 19:23:57 UTC)

/plan
            
            I wonder how realistic the gains will be from SHG. See https://arxiv.org/pdf/2610.21075; for linear alkanes (best case for same-center), the same-center integrals are only about 15% of the total integral count. For diamond clusters, they never really make up more than 5% of the total integral count. I am thinking of just further simplifying the kernel generator by removing SHG. I do like the frame rotation HRR kernels since they actually might give realistic gains (they especially seem to help with the lower L kernels, which are more likely to be highly contracted). What do you think of the following plan:
- Remove all SHG code.
- Remove VRR FR (if not already).
- Keep the name of the HRR kernels as HRR_FR
- Remove the OS prefix from the kernel naming (seems redundant)
I also wonder how much the optimal path search really helps. If I recall correctly, it only gave about a 5% gain? If you think it is significant, I am fine keeping it. Otherwise, it may be better to throw this out as well to further simplify the code.

Once this is all done, please review the code once more to check for any dead code or possible simplifications, trying to keep the style of the original generator as much as possible. Then, please regenerate all kernels, as well as an updated switch case and kernel id generator.

**Claude** (2026-12-18 19:24:43 UTC)

I'm reading through the generator (codegen, path search, switch_gen) and the old round 4 path-search numbers to build the removal plan.

**Claude** (2026-12-18 19:29:38 UTC)

I have what I need for the plan. Checking two memory notes on report and benchmark preferences before asking the open questions.

**Questions (Claude)** (2026-12-18 19:29:52 UTC)

- **Path search**: Path search: in round 4 the stored plans sped up the different-center VRR kernels by about 4–5% (geometric mean; up to about 10% at LA+LB = 7–8 with nprim 1, the common high-L case) and the OS HRR kernels by 7–9% on top of the statement ordering, which stays either way. Its cost is pathsearch.py (471 lines), about 110 lines of recurrences.py, about 45 lines of codegen.py, 107 plan files in paths/, and about 35% longer generation. What should happen to it? Options: *Remove it (Recommended)* (Delete pathsearch.py, paths/ and the plan code. VRR/HRR fall back to the cheaper of the dag/hgp recurrences. The final benchmark measures the actual loss against today's kernels, and the code stays in git if it turns out larger than expected.); *Keep stored plans only* (Keep paths/ plus a loader and exact checker of about 200 lines. Delete the search, ILP and seeds (about 300 lines). The gain stays for LA+LB ≤ 8, but plans can't be regenerated without git history.); *Keep it as is* (Only SHG, VRR_FR and dead code go.)
- **Options**: Besides frame_rotation, generate_vrr/generate_hrr still take method, hrr_method, store_order, greedy_min_live and tile_bytes. All default to the measured-best 'auto' behaviour. Should these options be trimmed? The default kernels are the same either way. Options: *Keep 2 tuning knobs (Recommended)* (Drop method, hrr_method and store_order, which always use the 'auto' choice. Keep tile_bytes and greedy_min_live (e.g. 16 for AVX2) as machine-tuning knobs. The regress/sweep variants shrink to match.); *Keep all options* (Only dead code is removed.); *Drop all but frame_rotation* (Closest to the original generator's interface. The tile size stays adjustable at compile time (-DSNK_TILE_BYTES); greedy_min_live is fixed at 32.)
- **Benchmark**: After the changes, how should kernel speed and the selection rules be checked? The existing data already supports a same-center rule of VRR at nprim 1 and HRR from nprim 2 (96–99% of the best OS kernel). The kernels that change are the same-center HRR (fix for GCC not vectorizing the relabel step above about 500 outputs, which runs 12x slower at LA+LB ≥ 11) and, if path search goes, the different-center VRR/HRR. Options: *Grid suite at gb 192 (Recommended)* (Final kernels, the original kernels, and today's VRR/HRR as a comparison (shows what path search is worth now and confirms the relabel fix). 4 runs, nprim 1/2/10/30, about 1 h including compiling. I'll ask before starting so you can stop your jobs.); *Full grid suite (6 sizes)* (The same at gb 112–192, about 2–3 h.); *No benchmark* (Correctness tests only (regress, frame check, dispatch and id tests). Rules come from the existing data.)
- **Commit**: When everything is done, what should be committed to the frame_rotation branch? It also holds last session's uncommitted simplified rules. Options: *Commit + push, full report (Recommended)* (New bench/SIMPLIFICATION_REPORT.md as for the frame-rotation round: changes with line counts, verification, results, rules, prompts and console output. Result CSVs committed; PNGs and the generated switch not.); *Commit + push, short report* (Changes, line counts, verification, results and rules, without the prompts or console output.); *Commit + push, no report* (Only README.md and bench/README.md are updated.); *Don't commit* (Leave everything in the working tree.)

**Answer** (2026-12-18 19:34:54 UTC)

The user answered: "Path search: in round 4 the stored plans sped up the different-center VRR kernels by about 4–5% (geometric mean; up to about 10% at LA+LB = 7–8 with nprim 1, the common high-L case) and the OS HRR kernels by 7–9% on top of the statement ordering, which stays either way. Its cost is pathsearch.py (471 lines), about 110 lines of recurrences.py, about 45 lines of codegen.py, 107 plan files in paths/, and about 35% longer generation. What should happen to it?"="Remove it (Recommended)", "Besides frame_rotation, generate_vrr/generate_hrr still take method, hrr_method, store_order, greedy_min_live and tile_bytes. All default to the measured-best 'auto' behaviour. Should these options be trimmed? The default kernels are the same either way."="For now, keep all options. I would like you to actually run the full timing tests for the different methods (pick one grid batch size) since operation counts are not always reliable.", "After the changes, how should kernel speed and the selection rules be checked? The existing data already supports a same-center rule of VRR at nprim 1 and HRR from nprim 2 (96–99% of the best OS kernel). The kernels that change are the same-center HRR (fix for GCC not vectorizing the relabel step above about 500 outputs, which runs 12x slower at LA+LB ≥ 11) and, if path search goes, the different-center VRR/HRR."="Do the tests for 128 and 192 grid points. Do not ask beforehand as I will not be running anything.", "When everything is done, what should be committed to the frame_rotation branch? It also holds last session's uncommitted simplified rules."="Commit + push, full report (Recommended)". Read the answers carefully — they may request clarification, changes, or that you not proceed — and follow what they actually say.

**Claude** (2026-12-18 19:36:59 UTC)

[plan submitted for approval]

**Answer** (2026-12-18 19:42:05 UTC)

Plan not approved: Let's name the FR kernels HRR_FR_A_B. Also, please make sure that every grid loop in every kernel vectorizes with GCC (these loops should vectorize with -O3 -march=native, i.e. without -ffast-math; but when actually compiling for the timings, do use -ffast-math).

**Questions (Claude)** (2026-12-18 19:43:05 UTC)

- **Vec flags**: For the vectorization check (every grid loop must vectorize without -ffast-math), should -fopenmp-simd be on? Every grid loop carries `#pragma omp simd`. GCC ignores that pragma without -fopenmp-simd or -fopenmp, and then it has to prove on its own that the hundreds of output pointers don't alias the inputs. Options: *-O3 -march=native -fopenmp-simd (Recommended)* (The pragma is honored. These are the timing flags minus -ffast-math, and they match a production build with -fopenmp.); *-O3 -march=native only* (The pragma is ignored. Stricter: some loops may need generator changes (restrict, loop structure) before GCC vectorizes them.); *Both* (Check and report both. Fix the generator until the strict set (no -fopenmp-simd) also vectorizes.)

**Answer** (2026-12-18 19:44:37 UTC)

The user answered: "For the vectorization check (every grid loop must vectorize without -ffast-math), should -fopenmp-simd be on? Every grid loop carries `#pragma omp simd`. GCC ignores that pragma without -fopenmp-simd or -fopenmp, and then it has to prove on its own that the hundreds of output pointers don't alias the inputs."="Exclude -fopenmp-simd from both the vectorization check and the timing runs. They should all vectorize without this.". Read the answers carefully — they may request clarification, changes, or that you not proceed — and follow what they actually say.

**Answer** (2026-12-18 19:46:47 UTC)

Plan approved.

**Claude** (2026-12-18 19:46:48 UTC)

Starting with stage 0: commit last session's pending rule changes on their own.

**Claude** (2026-12-18 19:48:57 UTC)

The reference set is still generating. I'm rewriting `codegen.py` now: SHG, VRR_FR and path search out, `write_vrr_kernel` folded into `generate_vrr`, FR kernels renamed `HRR_FR_A_B`.

**Claude** (2026-12-18 19:50:30 UTC)

Generator files are trimmed. Next, the bench scripts: `common.py` first. Its `export_generator` must now export a whole commit (the PREV generator needs `pathsearch.py`, `shg.py` and `paths/`).

**Claude** (2026-12-18 19:51:30 UTC)

Now updating `grid_suite.py`: the new kernel types (final, ORIG, PREV and the method variants), a `--types` option, and new default work/results directories.

**Claude** (2026-12-18 19:52:31 UTC)

The reference set is nearly done (743 of 746 kernels). Meanwhile I'm checking which kernels are left and starting the new generator's run of the same set.

**Claude** (2026-12-18 19:54:17 UTC)

The reference set is complete (746 kernels); the new set is at 210. Meanwhile I'm updating `main.py`'s examples and header.

**Claude** (2026-12-18 19:54:38 UTC)

Next, `grid_summary.py` and `grid_table.py` for the new types: final vs PREV vs ORIG, plus a summary for the methods run.

**Claude** (2026-12-18 19:58:24 UTC)

The last two kernels (same-center I|I and J|H, the slow `cse` unroll) are still running. Meanwhile I'm updating the README.

**Claude** (2026-12-18 19:58:43 UTC)

Only one kernel is left in the new set. Meanwhile I'm starting on stage 3: compiling a few kernels without `-ffast-math`/`-fopenmp-simd` to see how GCC reports their grid loops.

**Claude** (2026-12-18 20:03:34 UTC)

The copy loops report nothing at all. GCC most likely turned them into `memcpy` calls (loop-distribution pattern) rather than vectorizing them. Checking the objects for `memcpy` calls.

**Claude** (2026-12-18 20:07:55 UTC)

Now the three callers (VRR copy-out, same-center relabel, HRR_FR coords).

**Claude** (2026-12-18 20:34:57 UTC)

Both jobs are running. Meanwhile I'm updating the git-ignored dispatch and id test scripts for the new kinds.

**Claude** (2026-12-18 20:35:26 UTC)

While those run, I'm updating `README.md`.

**Claude** (2026-12-18 20:40:02 UTC)

Generation is at about 125 of 582 kernels (the original generator's high-L same-center kernels are slow to unroll). Meanwhile I'm preparing the export script: no `OS_` prefix, three folders.

**Claude** (2026-12-18 21:01:22 UTC)

Methods-set generation is done. Running the vectorization check on every forced-option variant too.

**Claude** (2026-12-18 21:58:22 UTC)

The timing run is at 10 of 116 pairs (about 74 s), so roughly 20–30 minutes in total. Meanwhile I'm preparing the extraction of this round's prompts and console output from the session log.

**Claude** (2026-12-18 21:58:53 UTC)

The run continues. Meanwhile I'm writing the report sections that don't depend on the timings (changes, vectorization, verification) into a scratch draft.

**Claude** (2026-12-18 22:07:40 UTC)

The source hash matches (`ng-4d1b7d8b75fd`), so the generator is byte-identical to the version that was generated, checked and built. Restarting the main-set timing run on an idle machine.

**Claude** (2026-12-18 22:08:32 UTC)

The timing run is going; I'm drafting `bench/README.md` meanwhile (results get filled in afterwards).

**Claude** (2026-12-18 22:47:34 UTC)

Main set done (38 min). Starting the forced-option set (build the remaining objects, check, time at gb 192) and looking at the main results meanwhile.

**Claude** (2026-12-18 22:47:57 UTC)

The provisional rules already reach 99.4–99.7% of the fastest kernel (99.2–99.5% on realistic cases). Listing the cases more than 10% off, to see whether a simple adjustment helps.

**Claude** (2026-12-18 22:49:19 UTC)

Accuracy: 9,696 comparisons per batch size, 0 failures; the final kernels' errors are on the same scale as before. The forced-option run is still compiling its last file.

**Claude** (2026-12-18 22:53:26 UTC)

While waiting, I'm writing the report draft: changes, vectorization and verification sections.

**Claude** (2026-12-18 23:42:40 UTC)

The forced-option run is done (about 30 min). Starting the nprim 3/4/5 run (different centers, 128 and 192 points, main-set executables) and analyzing the method timings meanwhile.

**Claude** (2026-12-18 23:44:52 UTC)

Those objects are intact (from the main build at 13:25–13:52) and now marked current. Restarting the nprim 3/4/5 run.

**Claude** (2026-12-18 23:45:59 UTC)

The nprim 3/4/5 check passes (5,760 comparisons, 0 failed) and the timing is running (about 10 minutes). Meanwhile I'm writing the method-timing section of the report.

**Claude** (2026-12-18 23:51:23 UTC)

All timing runs are done; the machine is idle now. Analyzing the frame-rotation crossovers with nprim 1, 2, 3, 4, 5, 10 and 30 combined.

**Claude** (2026-12-18 23:55:12 UTC)

The link test and compile-time measurement are running. Meanwhile I'm writing the rules and export sections.

**Claude** (2026-12-19 00:08:57 UTC)

The export passes too: 235 kernels, 411 grid loops, all vectorized. Assembling the report now.

**Claude** (2026-12-19 00:10:08 UTC)

Assembling the report from the parts and the generated tables.

**Claude** (2026-12-19 00:10:40 UTC)

The report is assembled (1,343 lines, no placeholders left). Reading through the key sections to check formatting and numbers.

**Claude** (2026-12-19 00:11:11 UTC)

One remaining check from the plan: `python main.py --all`. I'm running it from the scratchpad so the example output stays out of the repository.

**Claude** (2026-12-19 00:11:29 UTC)

`main.py --all` and the default run both work. Updating the memory notes next.

