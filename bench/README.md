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
* **Stored recursion plans** (`pathsearch.py`, `paths/`): a search over all ways to build a different-center
  kernel's integrals (every intermediate by VRR on A, VRR on B or HRR; an HRR kernel may contract any set of
  intermediates). The plan is a further candidate and is used where it has fewer operations (VRR kernels:
  per primitive; HRR kernels: at nprim = 2, 4, 10 and 30). `python pathsearch.py --search` makes the plans,
  `--check` verifies them exactly; a pair without a stored plan keeps the recurrences above.
* **Cost-model selection** (`method='auto'`, `hrr_method='auto'`): every applicable candidate is built and the
  one with the fewest operations per grid point (`codegen.count_ops`) is kept.
* **Same-center SHG kernels** (`shg=True`): P − G is the same for every primitive, so each integral separates
  into a few exponent-dependent scalars per primitive and a polynomial in P − G (`shg.py`, the closed form of the
  same-center OS recurrence; the solid-harmonic idea of Golze et al., J. Chem. Phys. 146, 034105 (2017)).
  `VRR_*_SAMECENTER_SHG`: both parts per primitive, summed into the outputs; `HRR_*_SAMECENTER_SHG`: the scalars
  summed in a tile, the polynomial once per grid point (any LA, LB). The same-center `VRR_*` / `HRR_*` kernels are
  the recurrence (the HRR step is a relabeling for A = B).
* **Frame-rotation kernels** (`frame_rotation=True`, different centers, `frame.py`): in the pair frame with AB
  along z the offset of a grid point across AB is the same for every primitive, so per primitive only a 1-D
  recurrence along AB is needed; the transverse expansion, the HRR along AB and the back-rotation to the
  molecule's Cartesian functions follow. `VRR_*_FR`: all of it per primitive (fused); `HRR_*_FR`: the 1-D values
  summed in a tile, the rest once per grid point (any LA, LB). See `FRAME_ROTATION_REPORT.md`.
* **One algorithm per kernel**: no kernel switches algorithm by nprim; the host chooses the kernel per case
  (`../switch_gen.py`).
* **Grid tiling** (`tile_bytes`, default 16384): the primitives of a tile of TB grid points are accumulated in
  a contiguous on-stack tile (at most `SNK_TILE_BYTES`, L1-resident, compile-time strides) that is written
  out once (VRR) or turned into the integrals by the step after the primitive loop (HRR, `shg`). Every tile
  is full (the last one overlaps), so every loop has a compile-time trip count. VRR kernels accumulate
  straight into the output for fewer than `SNK_TILE_MIN_NPRIM` (3) primitives or output buffers no larger
  than `SNK_TILE_MIN_BYTES` (the same arithmetic). The HRR kernels' `base_integrals` argument is not used.
* **Statement order** (`store_order`): `'greedy'` is a register-pressure-aware list schedule
  (`codegen.greedy_order`, about half the live values of `'end'`); `'auto'` uses it only where `'end'` would
  keep more than `greedy_min_live` (32) values live.
* Only the scalars a kernel uses are declared and dead DAG temporaries are dropped: the kernels compile
  warning-free with `-Wall`.
* Multishells: `SP` = (0, 1) and `SS` = (0, 0) (two S functions with the same exponents and different
  coefficients, cc-pVXZ) are in `multishells.py`; the tests also use `SPD` = (0, 1, 2).

Removed on this branch: the PURE kernels (`generate_pure`, `pure.py`) and the options that only reproduced
earlier rounds (`store_order='asap'`, `tile_bytes=None`, `hrr_store_order`, `path_search`; the stored plans
are always used where cheaper).

## Results of the frame-rotation round (`FRAME_ROTATION_REPORT.md`)

C16 grid, 116 pairs, 608 kernels, 4 runs, 192-point batches; speed of the new kernels relative to the faster VRR /
HRR kernel of this generator, geometric mean over the pairs, FP64 / FP32:

| nprim | 1 | 2 | 10 | 30 |
| --- | --- | --- | --- | --- |
| different centers, frame rotation (HRR_FR) | 0.39 / 0.37 | 0.57 / 0.54 | 1.41 / 1.41 | 2.04 / 2.07 |
| same center, SHG (VRR_SHG / HRR_SHG) | 1.06 / 1.02 | 1.81 / 1.77 | 4.03 / 3.98 | 6.05 / 6.07 |

HRR_FR overtakes the Obara-Saika kernels at nprim 3 (X|S) to about LA + LB + 2 (LB >= 2; G|G, H|F about 15);
VRR_FR is never the fastest. The simplified kernel-id rules of `../switch_gen.py` (report section 7.2) are the same
for every batch size:
* different centers: HRR_FR from nprim 3 (B = S), 4 (B = P, SP, SS) or 10 (LB >= 2), otherwise VRR (HRR for LB >= 2,
  nprim >= 2);
* same center: VRR_SHG (VRR for X|S, X|SS with LA >= 3) at nprim = 1, HRR_SHG from 2.

They reach 99.2% of the best measured kernel on realistic cases. Raw data: `results/zen5/frame_rotation/gb<N>/` (and
`results/zen5/frame_rotation_nprim345/gb192/`: nprim 3, 4, 5, different centers), `opcounts.json`,
`compile_cost.json`.

## Benchmark methodology

* **`grid_suite.py`** (the protocol of the kernel choice): every kernel of every pair on a real molecular grid
  (`grid_c16_50-194.txt`: the (50,194) grid of the C16 alkane, 372,092 points; first line the number of
  points, then `x y z w`), integrals per second per (LA, LB, nprim, precision, center, kernel).
  * Pairs: LA >= LB without S|S, LA + LB <= 8 (different centers) and <= 12 (same center), with the SP and SS
    multishells (116 pairs). Kernels of this generator (`VRR`, `HRR`, `VRR_FR`, `HRR_FR` for different centers,
    `VRR_SHG`, `HRR_SHG` for the same center) and of the original one (`ORIG_VRR`, `ORIG_HRR`): 608 kernels.
  * One shell pair for every kernel (`grid_harness.h`: a mid-chain carbon and one of its hydrogens; nprim = 1,
    2, 10, 30 as 1x1, 2x1, 5x2, 5x6 primitives), physical inputs.
  * Only the kernel calls are timed; the Boys values and P − G of a few batches (at most 512 KB) are computed
    first, so the kernels read them from the cache, as in a host that evaluates the Boys function right
    before the recursion.
  * Four runs at the same time, one on each CCD (cores 2, 8, 14, 20), each with another code padding and
    other buffer offsets (the layout alone changes the speed of these long loop bodies); mean and standard
    deviation over the runs. Batch sizes 112, 128, 144, 160, 176, 192 (`--gb`); no screening.
  * Check: every kernel against the original VRR kernel in long double on the first grid batch and on one
    near the pair. Limit: 1e-11 (FP64) / 1e-4 (FP32) of the largest integral, or 10x the original kernel's
    error in the same precision. Kernels that fail are left out of the CSVs.
  * integrals/s = nprim x (Cartesian integrals of the pair) x (grid points) / time.
  * Results: `results/zen5/frame_rotation/gb<N>/`: `run1.csv`–`run4.csv`, `average.csv`, `check.csv`, `fastest.csv`;
    `grid_table.py` draws the tables (PNG, not in the repository).
* **`sweep.py`**: every kernel (`--kinds`) with LA + LB <= `--lmax`, all variants of a kernel linked into one binary,
  timed on 128,064 points in 192-point sub-batches (distinct inputs per sub-batch, streamed from memory),
  5 repeats with different code / data layouts, pinned to one core; accuracy on one batch against a long
  double reference on consistent random and on physical inputs. `summarize.py` reports speedups.
* Flags: `-std=c++11 -O3 -march=native -ffast-math -fopenmp-simd` (GCC 15.2); the timing machine is an AMD
  Threadripper 9960X (Zen 5, AVX-512, 48 KB L1d), boost off (4.2 GHz).

## How to run

Needs Python with SymPy (1.13 / 1.14 tested), a C++11 compiler with OpenMP SIMD pragmas, and git (the
original and round 1 generators are read from the repository history). From the repository root:

```bash
python bench/regress.py --cxx g++          # correctness: every setting against the original generator
python shg.py                              # exact check of the SHG forms (rational arithmetic)
python frame.py --check                    # exact check of the frame-rotation bodies (50 digits)
python pathsearch.py --check               # exact check of the stored plans
python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0,VRR:G:G:1 --methods dag,hgp,shg,auto
python bench/opcount.py --table counts.json  # every kernel type of every grid-suite pair
python bench/grid_suite.py                 # generate, build, check, time, CSVs (work dir bench/grid_work/fr)
python bench/grid_table.py                 # tables next to every average.csv
python bench/grid_summary.py --gb 192 --pairs   # Markdown tables (report section 6)
python bench/grid_suite.py --kernels D:SP:0,G:G:1 --work /tmp/w --results /tmp/r    # a few pairs
python bench/sweep.py --variants orig,ng --cxx g++ --cpu 5 --out /path/to/work
python bench/summarize.py /path/to/work/results_g++-*.tsv --baseline orig --detail
python switch_gen.py -o switch_case.C       # kernel-id function and switch body for the host
```

## Files

| File | Purpose |
| --- | --- |
| `common.py` | Exports a generator from git, generates kernels in subprocesses, shared C++ input setup |
| `grid_suite.py`, `grid_harness.h`, `grid_table.py` | Every kernel on the C16 grid: integrals per second, fastest kernel per case, tables |
| `sweep.py`, `summarize.py` | Layout-randomized pinned timing of every kernel and variant; speedup / accuracy tables |
| `regress.py` | Correctness check against the original generator |
| `opcount.py` | Operation counts per method; `--table`: every kernel type of every grid-suite pair |
| `grid_summary.py` | Markdown tables of the grid-suite results (new kernels vs OS vs original, per pair) |
| `FRAME_ROTATION_REPORT.md` | Report of this round: changes, the frame-rotation scheme, verification, results for every pair, rules, accuracy, costs, prompts and console output |
| `results/zen5/` | Raw results of this round (grid suite CSVs, op counts, compile cost) |
| `../switch_gen.py` | Kernel-id function and switch bodies for the host's kernel dispatch |
