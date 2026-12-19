# Benchmarks and generator notes — EXPERIMENTAL

> **Experimental branch `frame_rotation`.** A prototype branch made from `experimental/codegen-optimizations`
> (its reports and results are in that branch's history, not here). Do not use the generated kernels in
> production before validating them in the host code.

## The generator

`generate_vrr` / `generate_hrr` (`codegen.py`) keep the positional signature of the original generator
(commit `f15df00`, `common.ORIGINAL_COMMIT`, identical to `main`) and the generated kernels keep its
interface. What they do differently:

* **Recurrence DAG** (`method='dag'`): every distinct `[ijklmn]^N` gets one temporary, built on the smaller
  shell first, with the axis of every step chosen so that as many `1/2p` terms as possible vanish
  (`recurrences.choose_axis`); `sympy.cse` runs on top (`codegen.dag_cse`). `method='cse'` is the original
  fully unrolled form.
* **Head-Gordon–Pople per primitive** (`method='hgp'`, different-center VRR kernels): the recurrence on A only,
  up to `[e|0]`, then the HRR to B inside the grid loop (always A -> B: B -> A was up to 35x less accurate).
* **Cost-model selection** (`method='auto'`, `hrr_method='auto'`): every applicable candidate is built and the
  one with the fewest operations per grid point (`codegen.count_ops`) is kept.
* **Frame-rotation kernels** (`generate_fr`, `FR_<A>_<B>`, different centers, any LA, LB; `frame.py`): in the
  pair frame with AB along z the offset of a grid point across AB is the same for every primitive, so per
  primitive only a 1-D recurrence along AB is needed; it is summed over the primitives in a tile, and the
  transverse expansion, the HRR along AB and the back-rotation to the molecule's Cartesian functions follow once
  per grid point. Called HRR_FR in the reports and result files. See `FRAME_ROTATION_REPORT.md`.
* **Same center**: `VRR_*_SAMECENTER` (the recurrence) and `HRR_*_SAMECENTER` (base `[LA+LB|0]` summed in a
  tile, then a relabeling).
* **One algorithm per kernel**: no kernel switches algorithm by nprim; the host chooses the kernel per case
  (`../switch_gen.py`).
* **Grid tiling** (`tile_bytes`, default 16384): the primitives of a tile of TB grid points are accumulated in
  a contiguous on-stack tile (at most `SNK_TILE_BYTES`, L1-resident, compile-time strides). VRR kernels: the last
  primitive adds the tile to its contribution and writes the integrals; HRR kernels: the step after the primitive
  loop turns the tile into the integrals. Every tile is full (the last one overlaps), so the loops of a tile have a
  compile-time trip count. VRR kernels accumulate straight into the output for fewer than `SNK_TILE_MIN_NPRIM`
  (3) primitives, output buffers no larger than `SNK_TILE_MIN_BYTES` or batches smaller than a tile; HRR kernels
  run such a batch as one partial tile. The HRR kernels' `base_integrals` argument is not used.
* **Vectorization without OpenMP flags**: every grid loop is preceded by `SNK_SIMD` (`#pragma GCC ivdep` for GCC,
  `#pragma omp simd` otherwise), and a loop that would exceed GCC's limit of 1000 memory references is split
  into several (`codegen.MAX_DATAREFS`, `split_loops`); copies that GCC would turn into `memcpy` calls are avoided.
  `veccheck.py` checks that GCC vectorizes every grid loop at `-O3 -march=native` without `-ffast-math`.
* **Statement order** (`store_order`): `'greedy'` is a register-pressure-aware list schedule
  (`codegen.greedy_order`, about half the live values of `'end'`); `'auto'` uses it only where `'end'` would
  keep more than `greedy_min_live` (32) values live.
* Only the scalars a kernel uses are declared and dead DAG temporaries are dropped: the kernels compile
  warning-free with `-Wall` (with `-Wno-unknown-pragmas` when `SNK_SIMD` falls back to `omp simd` without
  OpenMP flags).
* Multishells: `SP` = (0, 1) and `SS` = (0, 0) (two S functions with the same exponents and different
  coefficients, cc-pVXZ) are in `multishells.py`; the tests also use `SPD` = (0, 1, 2).

Removed on this branch: the PURE kernels and the options that only reproduced earlier rounds (round 1 of
`frame_rotation`); the solid-harmonic same-center kernels (`shg.py`, `shg=True`), the fused frame-rotation VRR
kernels (`VRR_*_FR`) and the searched recursion plans (`pathsearch.py`, `paths/`) (round 2,
`SIMPLIFICATION_REPORT.md`).

## Results of round 2 (`SIMPLIFICATION_REPORT.md`)

C16 grid, 116 pairs, 4 runs, flags without `-fopenmp-simd`; geometric means over the pairs, FP64 / FP32, 192 points
(128 points in the report):

| nprim | 1 | 2 | 10 | 30 |
| --- | --- | --- | --- | --- |
| different centers, FR / the faster OS kernel | 0.34 / 0.32 | 0.60 / 0.57 | 1.50 / 1.46 | 2.16 / 2.14 |
| different centers, VRR / previous VRR (the stored plans' worth) | 0.96 / 0.96 | 0.97 / 0.97 | 0.96 / 0.96 | 0.96 / 0.97 |
| same center, HRR / VRR | 0.84 / 0.77 | 1.39 / 1.33 | 1.78 / 1.84 | 1.91 / 1.97 |
| same center, HRR / previous HRR (vectorized relabel step) | 1.37 / 1.18 | 1.34 / 1.18 | 1.24 / 1.12 | 1.15 / 1.08 |

The kernel-id rules of `../switch_gen.py` are the same for every batch size: different centers FR from nprim 3
(B = S), 4 (B = P, SP, SS) or 10 (LB ≥ 2), otherwise VRR (HRR for LB ≥ 2, nprim ≥ 2); same center VRR at nprim = 1,
HRR from 2. They reach 99.4% / 99.7% (128 / 192 points) of the fastest kernel. The forced generator options
(`results/zen5/simplified/methods/`) are within the timing noise of the defaults except for a few same-center VRR
kernels. Raw data: `results/zen5/simplified/gb<N>/`, `results/zen5/simplified/methods/gb192/`,
`results/zen5/simplified/nprim345/gb<N>/`. The frame-rotation round (`FRAME_ROTATION_REPORT.md`,
`results/zen5/frame_rotation/`) was measured with `-fopenmp-simd` and the SHG kernels.

## Benchmark methodology

* **`grid_suite.py`** (the protocol of the kernel choice): every kernel of every pair on a real molecular grid
  (`grid_c16_50-194.txt`: the (50,194) grid of the C16 alkane, 372,092 points; first line the number of
  points, then `x y z w`), integrals per second per (LA, LB, nprim, precision, center, kernel).
  * Pairs: LA >= LB without S|S, LA + LB <= 8 (different centers) and <= 12 (same center), with the SP and SS
    multishells (116 pairs). Kernel types (`--types`): this generator's `VRR`, `HRR`, `FR` (different
    centers), the original generator's (`ORIG_VRR`, `ORIG_HRR`) and the previous generator's (`PREV_VRR`,
    `PREV_HRR`, commit `f413f1e`) — the set `main`, 606 kernels — or this generator's kernels with one option
    forced (`VRR_CSE`, `HRR_STEP_DAG`, ...: the set `methods`, 1,368 kernels). The original and previous
    generators' sources get `#pragma GCC ivdep` in place of `#pragma omp simd`, so that they are vectorized as in
    their rounds without OpenMP flags.
  * One shell pair for every kernel (`grid_harness.h`: a mid-chain carbon and one of its hydrogens; nprim = 1,
    2, 10, 30 as 1x1, 2x1, 5x2, 5x6 primitives), physical inputs.
  * Only the kernel calls are timed; the Boys values and P − G of a few batches (at most 512 KB) are computed
    first, so the kernels read them from the cache, as in a host that evaluates the Boys function right
    before the recursion.
  * Four runs at the same time, one on each CCD (cores 2, 8, 14, 20), each with another code padding and
    other buffer offsets (the layout alone changes the speed of these long loop bodies); mean and standard
    deviation over the runs. Batch sizes `--gb` (round 2: 128 and 192); no screening.
  * Check: every kernel against the original VRR kernel in long double on the first grid batch and on one
    near the pair. Limit: 1e-11 (FP64) / 1e-4 (FP32) of the largest integral, or 10x the original kernel's
    error in the same precision. Kernels that fail are left out of the CSVs.
  * integrals/s = nprim x (Cartesian integrals of the pair) x (grid points) / time.
  * Results: `results/zen5/simplified/gb<N>/`: `run1.csv`–`run4.csv`, `average.csv`, `check.csv`, `fastest.csv`;
    `grid_table.py` draws the tables (PNG, not in the repository), `grid_summary.py` the Markdown tables.
* **`sweep.py`**: every kernel (`--kinds`) with LA + LB <= `--lmax`, all variants of a kernel linked into one binary,
  timed on 128,064 points in 192-point sub-batches (distinct inputs per sub-batch, streamed from memory),
  5 repeats with different code / data layouts, pinned to one core; accuracy on one batch against a long
  double reference on consistent random and on physical inputs. `summarize.py` reports speedups.
* **`veccheck.py`**: every grid loop of the given kernels must be vectorized by GCC at `-O3 -march=native`
  (no `-ffast-math`, no OpenMP flags), from `-fopt-info-vec-optimized-missed`.
* Flags: `-std=c++11 -O3 -march=native -ffast-math` (GCC 15.2; until the frame-rotation round also `-fopenmp-simd`);
  the timing machine is an AMD Threadripper 9960X (Zen 5, AVX-512, 48 KB L1d), boost off (4.2 GHz).

## How to run

Needs Python with SymPy (1.13 / 1.14 tested), a C++11 compiler (GCC for `veccheck.py`), and git (the
original, round 1 and previous generators are read from the repository history). From the repository root:

```bash
python bench/regress.py --cxx g++          # correctness: every setting against the original generator
python frame.py --check                    # exact check of the frame-rotation bodies (50 digits)
python bench/veccheck.py DIR               # every grid loop of the kernels in DIR vectorized by GCC
python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0,VRR:G:G:1 --methods dag,hgp,auto
python bench/opcount.py --table counts.json  # every kernel type of every grid-suite pair
python bench/grid_suite.py --gb 128,192    # generate, build, check, time, CSVs (work dir bench/grid_work/simp)
python bench/grid_suite.py --types methods --gb 192 --work bench/grid_work/simp_methods \
                           --results bench/results/zen5/simplified/methods      # every generator option forced
python bench/grid_table.py                 # tables next to every average.csv
python bench/grid_summary.py --gb 192 --pairs   # Markdown tables (report section 5)
python bench/grid_summary.py --methods     # the forced options against the defaults (report section 6)
python bench/grid_suite.py --kernels D:SP:0,G:G:1 --work /tmp/w --results /tmp/r    # a few pairs
python bench/sweep.py --variants orig,ng --cxx g++ --cpu 5 --out /path/to/work
python bench/summarize.py /path/to/work/results_g++-*.tsv --baseline orig --detail
python switch_gen.py -o switch_case.C       # kernel-id functions and switch body for the host
```

## Files

| File | Purpose |
| --- | --- |
| `common.py` | Exports a generator from git, generates kernels in subprocesses, shared C++ input setup |
| `grid_suite.py`, `grid_harness.h`, `grid_table.py` | Every kernel on the C16 grid: integrals per second, fastest kernel per case, tables |
| `sweep.py`, `summarize.py` | Layout-randomized pinned timing of every kernel and variant; speedup / accuracy tables |
| `regress.py` | Correctness check against the original generator |
| `opcount.py` | Operation counts per method; `--table`: every kernel type of every grid-suite pair |
| `grid_summary.py` | Markdown tables of the grid-suite results (final vs previous vs original kernels, per pair; forced options) |
| `veccheck.py` | Vectorization check of generated kernels (GCC, no `-ffast-math`, no OpenMP flags) |
| `FRAME_ROTATION_REPORT.md` | Report of the frame-rotation round: changes, the frame-rotation scheme, verification, results for every pair, rules, accuracy, costs, prompts and console output |
| `SIMPLIFICATION_REPORT.md` | Report of round 2: SHG, VRR_FR and path search removed, review, vectorization without OpenMP flags, results, the options timed, rules, export, prompts and console output |
| `results/zen5/` | Raw results (`frame_rotation/`: the frame-rotation round; `simplified/`: round 2) |
| `../switch_gen.py` | Kernel-id functions (`get_kernel_id_opt`, `get_kernel_id_specific`) and switch body for the host's kernel dispatch |
