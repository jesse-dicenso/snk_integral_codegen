# Benchmarks and handoff notes — EXPERIMENTAL

> **Temporary and experimental.** This folder and the generator changes on the
> `experimental/codegen-optimizations` branch are a work in progress. All rounds have been timed on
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

### Round 2 (commits `6e52920`, `06e78a7`, "ng2")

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

### Round 3: same-center kernels (`method='shg'`, see `ROUND3_REPORT.md`)

For a same-center pair P = A for every primitive, so P − G is the same for all primitives, and a
same-center integral separates into a radial part that depends on the exponents and an angular part
that does not (the solid-harmonic Gaussian idea of Golze et al., J. Chem. Phys. 146, 034105 (2017);
exact closed form of the same-center OS recurrence, `shg.py`):
[x^e] = (−1)^D Σ_i (Δ^i x^e)(PG) Γ_{D,i}, Γ_{D,i} = Σ_prim ratio (tpi/2)^i/i! Σ_j C(i,j)(−1)^j F_{D−2i+j}.
* Per primitive only the Γ's are accumulated (G|G: 20 operations instead of 805); the angular part
  (a factorized, exponent-independent recurrence in PG) runs once per grid point after the primitive
  loop (465 operations for G|G).
* Same-center VRR kernels also contain the round 2 recurrence kernel and use it for calls with fewer
  than `SNK_SHG_MIN_NPRIM` (default 2) primitives, where it is faster for small kernels; HRR kernels
  use `shg` for every nprim. `method='auto'` picks `shg` for same-center kernels.
* Same interface and outputs (Cartesian). The kernels assume all primitives of a call share P − G
  (true for a same-center pair) and read it from the first primitive. Different-center kernels are
  byte-identical to round 2.
* Results (same-center kernels, 5 repeats, vs round 2, geometric mean, double / float): GCC 1.08 /
  1.13 at nprim = 1, 1.59 / 1.71 at 2, 2.65 / 3.17 at 10; clang 1.08 / 1.12, 1.55 / 1.76,
  2.88 / 3.46. No kernel significantly slower than the original or round 2; accuracy equal or
  better. Details and every kernel: `ROUND3_REPORT.md`, `results/zen5/round3/`.
* Test inputs for same-center kernels are now physically consistent (one P − G for all primitives in
  `regress.py` and `sweep.py`; B = A for the physical inputs).
* Batch size: with 128-point batches, the same-center kernels with many outputs (F|F to G|G) run
  1.4–3x slower in double than with 120 or 136 points (output arrays 1 KB apart, cache-set
  conflicts); D|D, K|S and float are unaffected. A host-side choice or an interface change, not made
  (`ROUND3_REPORT.md` section 6.9, `results/zen5/round3/batchsize_gcc.tsv.gz`).

### Round 4: searched recursion paths (`path_search`, see `ROUND4_REPORT.md`)

A search over all ways to build a different-center kernel's integrals (`pathsearch.py`): every
intermediate may be built by VRR on A, VRR on B or HRR (at any auxiliary index), and an HRR kernel may
contract any set of intermediates before its HRR step. Local search with exact incremental cost from
today's kernels as seeds, checked against an exact ILP on small kernels; plans stored in `paths/` and
verified exactly in rational arithmetic.
* Freely mixing VRR and HRR saves only 0–4% beyond the best fixed structure, and the best plans keep
  the two shapes of the VRR and HRR kernels, so the searched paths go into the existing kernels: option
  `path_search`, the default (`'auto'`: the stored plans; `False` gives the round 3 kernels byte for
  byte). A searched path is used only where it has fewer operations, so it is never a worse choice by
  operation count.
* Operations: median 3–4% fewer, up to 10% (K|S, J|S, J|P).
* The searched HRR step needs to be ordered like the other bodies (it is, with path search); the new
  option `hrr_store_order` orders the round 3 HRR step too.
* Timings vs round 3 (geometric mean, double / float, nprim = 1, 2, 10): VRR kernels 1.03–1.06x; HRR
  kernels 1.09–1.19x (GCC) and 1.14–1.18x (clang); the ordered step alone gives 1.01–1.12x. No kernel
  slower than the original; slower than round 3: 3 VRR cases (2 of them D|I, an LA < LB order; clang
  G|F float nprim = 2 0.85–0.89). Accuracy unchanged.
* Cost: a one-off search of 62 CPU-minutes for the 85 stored plans; generation 65 s instead of 48 s
  for the 73 different-center kernels; compile 6–14% faster, code 7–8% smaller.
* All 144 kernels, round 4 defaults vs the original (geometric mean, double / float): GCC 1.61 / 1.70 at
  nprim = 1, 1.93 / 2.05 at 2, 3.03 / 2.86 at 10; clang 1.65 / 1.71, 1.98 / 2.17, 3.21 / 3.26
  (`ROUND4_REPORT.md` section 12.4, every kernel).

### Round 5: kernels over pure functions (`codegen.generate_pure`, see `ROUND5_REPORT.md`)

New kernels `PURE_<A>_<B>[_SAMECENTER]` return the integrals over real solid harmonics (Racah
normalization, m = -l..l, p shells x, y, z; Q-Chem's purecart convention), (2LA+1)(2LB+1) per pair
(G|G: 81 instead of 225), with the VRR kernels' arguments, for every nprim (`pure.py`). Built from a
prototype made in another session (a pair frame with AB along an axis, the OS recurrence and HRR in
that frame, cheap harmonic projections, a back-rotation; Gaunt form for same center), reviewed (exact;
gaps: multishells, LA < LB, numerical coefficients) and improved: a new per-primitive structure
`'sep'` (transverse separation: per primitive only a 1-D recurrence along AB; G|G 262 operations and
82 accumulated values per primitive instead of 1472 and 145 for the round 4 HRR kernel),
primitive-invariant frame coordinates, exact coefficients, a joint phi rotation, a second same-center
form, and the tiled bodies in frame `'zy'` (measured). The Cartesian kernels are unchanged (byte for
byte).
* Exact in 50-digit arithmetic for every pair with LA + LB <= 8 (both orders), SP / SPD, every frame
  and method (`python pure.py --check`); `regress.py` covers 29 PURE kernels x 11 settings (23 before the SS
  multishells were added).
* Speed vs the faster round 4 Cartesian kernel (VRR or HRR), geometric mean over 24 pairs, double /
  float, GCC, 192-point batches: different centers 0.78 / 0.76 at nprim = 1, 1.02 / 0.98 at 2,
  1.71 / 1.71 at 10 (faster in every case at nprim = 10, 1.02–2.94x with both compilers); same center
  1.27 / 1.10, 1.10 / 1.09, 1.03 / 1.07 (clang: 1.51 / 1.33, 1.25 / 1.22, 1.09 / 1.09). With
  128-point batches the same-center gains were 2–4x for the large pairs, mostly from the batch stride
  (next bullet).
* Why the gains are modest: the pure basis saves stores, but on Zen 5 the Cartesian kernels are not
  store-bound once the batch size is right (44–74% of FMA peak at nprim = 1, different centers); the
  in-kernel projection and back-rotation add up to 28% operations, 1.7–7x more register spills (IPC
  1.64 vs 2.22 for G|G) and a per-call setup in double. The PURE kernels win by doing fewer operations
  (`'sep'` at nprim >= 2), not by storing less (`ROUND5_REPORT.md` section 6.6).
* Grid batch size: a scan of 17 sizes (64–448 points) showed that power-of-two batches put the lines
  that a kernel touches at one grid point into few L1 sets (128 points in double: 4 of 64), and that
  sizes that are not multiples of 64 cost float vector alignment and tile overlap (120 points: 0.87x
  the time of 128 in double, 1.12x in float). 192 = 3 x 64 avoids both: 0.86x (double) and 0.98x
  (float) the time of 128 over all kernels. `sweep.py` now uses 192-point batches by default; the
  round 5 results were rerun with them (`ROUND5_REPORT.md` section 6.7). Not every kernel gains:
  small same-center kernels whose call fits in the 48 KB L1 at 128 points but not at 192 are
  1.15–1.8x slower (their outputs no longer stay in L1 between calls); 64-point batches or a padded
  stride may suit a host better.
* All rounds at 192 points (80 Cartesian kernels, LA >= LB, the same binaries also at 128 points;
  `results/zen5/round5/all_rounds/`): round 4 (= round 5 Cartesian) over the original 1.75 / 2.10 /
  3.08x (GCC, double, nprim = 1 / 2 / 10), 1.79 / 2.20 / 3.34x (clang); the fastest round 5 kernel
  per pair (PURE, VRR or HRR) at 192 points over the original kernels at 128 points: 1.4–2.5x,
  2.0–2.9x, 2.9–4.4x (`ROUND5_REPORT.md` sections 6.10 and 6.11).
* Recommendation: PURE as a third candidate of the host's per-case choice (different centers at
  nprim >= 2, same center for most pairs), and a host batch size (or output leading dimension) that
  is a multiple of 64 but not a power of two, e.g. 192.

### SS multishells

Larger cc-pVXZ basis sets contract two S functions over the same exponents with different coefficients:
an SS multishell, `"SS": (0, 0)` in `multishells.py` (now listed there with `"SP": (0, 1)`, as in the
production generator). X|SS kernels (VRR, with `shg` for same-center pairs, and PURE; there is no HRR kernel
since LB = 0) have the outputs of X|S once per S function, A outer, in the order of the reference kernels;
both S blocks share every per-primitive value, so X|SS costs X|S plus one multiply-add per output and
primitive (same center: the `shg` accumulators and the angular step are doubled, the PG powers shared).
* Bug fixed: `shg.finish_dag` and `recurrences.rr_targets` found the block of an integral with
  `vLA.index(LA)`, which returns the first block of a repeated L, so the same-center X|SS kernels (and PURE
  P|SS, SP|SS, D|SS, which use the `shg` step) read the first S function's accumulators for both. Both now
  use `recurrences.vrr_target_blocks` (by position). Kernels without a repeated L are unchanged (byte for
  byte). The exact check `python shg.py` now gives every block its own contraction ratio (with all ratios
  1, as before, it could not see this) and includes SS pairs; `pure.py --check` includes SS pairs.
* Reference: the X|SS kernels of the production generator (`integral_codegen/VRR_ZERO`, 22 pairs) equal the
  original generator's with SS added, bit for bit (nprim = 1, 2, 10), so the original generator is the
  reference in `regress.py` and the grid suite.
* `paths/`: recursion plans for the 9 different-center X|SS pairs (exact; per primitive within 2% of X|S's
  plan instead of up to 11% more without one).

## Results: AMD Threadripper 9960X (Zen 5), all kernels with LA + LB <= 8

144 kernels (VRR / HRR, same / different center, both shell orders; the two S|S kernels, which
contain no recurrence, are timed but left out of all results), float and double, nprim = 1, 2,
10. Each timing covers 128,000 grid points (1000 calls of 128-point sub-batches with distinct
inputs; the setting of rounds 1–4), pinned to one hardware thread, boost off (4.2 GHz); 5 repeats, each a separate run with a
different code / data layout (see methodology below). Speedup over the original generator = ratio of
the mean times; geometric mean over the kernels of each group, "round 1 -> **round 2**" (round 2 =
the generator defaults now). Per-kernel mean ± standard deviation of every variant and speedups ± sd:
`results/zen5/summary_{gcc,clang}.md`, and all kernels in `ROUND2_REPORT.md`.

GCC 15.2.1, `-std=c++11 -O3 -march=native -ffast-math -fopenmp-simd` (the paper's flags):

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.49 → **2.40** | 1.49 → **2.34** | 1.42 → **2.33** | 1.72 → **2.51** | 1.62 → **2.42** | 1.50 → **2.36** |
| VRR same-center | 1.01 → **1.05** | 0.99 → **1.01** | 0.98 → **1.64** | 1.05 → **1.10** | 0.99 → **1.04** | 0.99 → **1.23** |
| HRR | 1.05 → **1.57** | 1.05 → **1.62** | 1.00 → **1.93** | 1.15 → **1.70** | 1.12 → **1.68** | 1.03 → **1.72** |
| HRR same-center | 1.01 → **1.07** | 1.00 → **1.10** | 0.97 → **1.26** | 1.02 → **1.11** | 1.01 → **1.15** | 0.97 → **1.14** |
| all | 1.15 → **1.46** | 1.14 → **1.45** | 1.10 → **1.79** | 1.23 → **1.54** | 1.18 → **1.51** | 1.13 → **1.58** |

clang 22.1.8, same flags:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.53 → **2.26** | 1.49 → **2.16** | 1.37 → **2.21** | 1.62 → **2.28** | 1.55 → **2.23** | 1.47 → **2.33** |
| VRR same-center | 1.00 → **1.09** | 1.00 → **1.09** | 0.99 → **1.62** | 1.02 → **1.09** | 1.00 → **1.09** | 1.02 → **1.32** |
| HRR | 1.17 → **1.72** | 1.22 → **1.93** | 1.19 → **2.16** | 1.25 → **1.80** | 1.28 → **1.96** | 1.26 → **2.06** |
| HRR same-center | 1.00 → **1.17** | 1.01 → **1.24** | 1.03 → **1.40** | 1.02 → **1.23** | 1.00 → **1.30** | 0.97 → **1.31** |
| all | 1.17 → **1.51** | 1.18 → **1.54** | 1.14 → **1.83** | 1.22 → **1.54** | 1.20 → **1.57** | 1.18 → **1.71** |

Only the 80 kernels with LA >= LB (the ones the host code uses), GCC: all 1.52 / 1.51 / 1.85 / 1.61 / 1.57 / 1.63
(double then float, nprim = 1 / 2 / 10), different-center VRR 2.63-2.88; clang: all 1.58 / 1.60 / 1.88 / 1.61 / 1.63 / 1.75.

The gains grow with L (GCC, round 2 vs original, geometric mean per LA + LB):

| kernels | config | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.04 | 1.09 | 1.29 | 1.83 | 2.11 | 2.54 | 3.51 | 4.28 |
| VRR | float n=1 | 1.05 | 1.10 | 1.27 | 1.78 | 2.17 | 2.92 | 3.67 | 4.59 |
| VRR | float n=2 | 1.07 | 1.09 | 1.26 | 1.71 | 2.13 | 2.70 | 3.61 | 4.34 |
| HRR | double n=10 |  | 1.10 | 1.16 | 1.45 | 2.02 | 2.22 | 2.06 | 2.27 |
| HRR | float n=10 |  | 0.99 | 0.92 | 1.26 | 1.64 | 1.90 | 1.97 | 2.19 |
| VRR same-center | float n=1 | 1.03 | 1.07 | 1.03 | 1.10 | 1.05 | 1.12 | 1.15 | 1.13 |
| VRR same-center | double n=10 | 1.00 | 1.00 | 1.01 | 1.14 | 1.66 | 1.93 | 2.20 | 2.20 |

Examples (GCC, ms for 128,000 points, mean ± sd; original / round 1 / round 2, speedup ± sd):

| kernel | precision | nprim | original | round 1 | round 2 | speedup |
| --- | --- | --- | --- | --- | --- | --- |
| VRR G\|G | float | 1 | 24.15 ± 0.07 | 12.76 ± 0.04 | 3.95 ± 0.05 | 6.12 ± 0.09 |
| VRR G\|F | double | 1 | 24.89 ± 2.94 | 11.62 ± 0.66 | 4.41 ± 0.02 | 5.64 ± 0.67 |
| VRR F\|D | float | 2 | 3.34 ± 0.02 | 1.84 ± 0.04 | 1.10 ± 0.01 | 3.04 ± 0.03 |
| HRR F\|F | double | 10 | 37.79 ± 1.03 | 38.84 ± 0.42 | 17.63 ± 0.24 | 2.14 ± 0.07 |
| HRR H\|F | double | 10 | 99.06 ± 0.70 | 98.26 ± 2.22 | 40.44 ± 2.35 | 2.45 ± 0.14 |
| HRR G\|G | float | 10 | 48.23 ± 3.32 | 42.85 ± 0.86 | 18.79 ± 0.68 | 2.57 ± 0.20 |
| VRR G\|G same-center | double | 10 | 95.92 ± 2.82 | 97.79 ± 2.23 | 33.19 ± 3.12 | 2.89 ± 0.29 |

**Precision of the timings.** The median relative standard deviation over the 5 repeats is 3.0%
(GCC) and 4.4% (clang). Of the 5184 timings per compiler, 7.9% (GCC) / 10.4% (clang) vary by more
than 10% and 1.1% / 0.7% by more than 20%; these are mostly repeats with one or two 1.3-3x slower
layouts (e.g. round 2 VRR G|G double nprim = 1: 23.6, 8.9, 8.7, 8.8, 9.3 ms, GCC), i.e. unlucky code/data layouts in those runs (see
methodology). Group averages hardly depend on this: the geometric means from the median of the
repeats instead of the mean (`summarize.py --median`, `summary_*_median.md`) differ by at most
0.04 (GCC) and 0.03 (clang).

**Are the timings long enough?** They last 20 us to 0.5 s (a third under 1 ms). 24 kernels with large
standard deviations were re-timed with 5 repeats at 128,000 and 1,280,000 points, with different
layouts per repeat and with a fixed binary and layout (`sweep.py --fixed-layout`), and the 10
smallest also with 10 timed passes over the same 128,000 points (`--passes 10`;
`results/zen5/longtest/`, details in `ROUND2_REPORT.md` section 5.10):
* With a fixed layout the run-to-run noise of timings >= 1 ms is small (median 1.2% GCC, 2.6% clang)
  and 10x more points reduce it only a little (0.9%, 1.9%).
* The large deviations come from the layout changes between repeats and persist with 10x more
  points: the same layouts give the same slow repeats (VRR G|F double nprim = 10: 34.9, 41.7, 35.1,
  34.6, 40.1 ms at 128,000 points, 35.6, 43.5, 35.6, 34.6, 40.8 ms per 128,000 at 1,280,000).
* 10x more distinct points push the inputs out of the L3 cache (round 2 speedups 6% lower on
  average, short timings noisier), which the host code does not see; 10 passes over the same points
  do not reduce the spread with varied layouts (median 6.3% -> 6.0% GCC, 6.4% -> 6.2% clang) and do
  not change the speedups (ratio 1.00 / 1.01). Some short timings are bimodal from run to run even
  with a fixed binary.
* An independent 5-repeat rerun of those 24 kernels agrees with the main results (geometric mean of
  the speedup ratio 0.99 GCC / 1.00 clang).

So the timings are long enough; tighter results need more repeats with different layouts (the
results above use 5) or the median, not longer timings.

Where the round 2 gains come from (geometric mean over all kernels, the six configurations above;
variants in `sweep.py`): new recurrences only (`ng_alg`) 1.23-1.43x (GCC) / 1.28-1.38x (clang),
+ statement order (`ng_untiled`) 1.33-1.48x / 1.41-1.50x, + tiling (`ng`, default) 1.45-1.79x /
1.51-1.83x (tiling matters most for nprim = 10 and for HRR kernels). The greedy order for every body
(`ng_greedy`, no threshold) gives 1.42-1.79x / 1.46-1.84x: the threshold gains 2-3% (GCC) / 2-4%
(clang) at nprim <= 2 (4-8% / 5-9% for same-center VRR kernels), ratio 1.00-1.01 / 1.00-1.02 at nprim = 10.

Large kernels reach 37-51% of the arithmetic peak of 2 FMAs per cycle (median times; operations counted as in
`opcount.py`, an FMA as two): e.g. GCC, VRR G|G float nprim = 10 132 Gop/s (49%), HRR G|G float
nprim = 10 120 Gop/s (45%), VRR F|F double nprim = 1 57 Gop/s (42%). Same-center kernels at small
nprim are limited by writing their outputs (VRR G|G same-center double nprim = 1: 12 Gop/s (9%), the same time
as the original).

**Comparison with single-batch timings.** An earlier run timed one 128-point batch, many times over,
with the fastest of 15 rounds per layout and the median over 5 layouts
(`results/zen5/singlebatch/`). It gave the same picture to within a few percent for nprim = 1 and 2.
For nprim = 10 the 128,000-point speedups are somewhat lower (GCC VRR float 2.36 vs 2.55, VRR
same-center double 1.64 vs 1.78), as expected: the inputs of 128,000 points no longer fit in the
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
GCC VRR D|P same-center float nprim = 10 (0.76 ± 0.05); VRR D|H same-center double nprim = 1 (0.88 ± 0.03); VRR D|H same-center double nprim = 2 (0.82 ± 0.03); VRR G|F same-center double nprim = 2 (0.90 ± 0.02); VRR F|H same-center double nprim = 2 (0.84 ± 0.03); HRR F|G same-center float nprim = 1 (0.85 ± 0.03); with clang VRR D|D same-center float nprim = 10 (0.79 ± 0.07); VRR F|F same-center double nprim = 2 (0.92 ± 0.01); HRR P|P same-center double nprim = 10 (0.86 ± 0.04). All are same-center kernels with an unrolled + CSE body; the variants show three causes: the
statement order (GCC VRR G|F same-center double nprim = 2: 0.97 with the original order, 0.90 with
the greedy one; clang 1.13x faster with it), the templated loop structure of small kernels with GCC
at nprim = 10 (VRR D|P / P|D same-center float: 0.76-0.78 already with only the new operation
counts, 0.84-0.93 in round 1; clang 1.02 and 0.94), and tiling in one case (clang VRR D|D same-center
float nprim = 10: 0.86 untiled, 0.79 tiled). The clang VRR I|S same-center case flagged in the
earlier 3-repeat run is run-to-run noise (0.80 ± 0.19 now). The smallest kernels hardly change (LA + LB <= 2:
1.04x (GCC) and 1.07x (clang) on average).

**Accuracy** (max |error| / max |reference| over all integrals and grid points of one 128-point batch,
worst over all 144 kernels and nprim = 1, 2, 10; GCC):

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
  (146 kernels), float and double, nprim = 1, 2, 10, gb_size = 128 (the paper's sub-batch size) for
  rounds 1–4. Since round 5 the default is gb_size = 192 (128,064 points per timing): power-of-two
  sizes cause L1 set conflicts (`ROUND5_REPORT.md` section 6.7). The results of rounds 1–4 in this
  file and in their reports are at 128 points.
* Each variant's kernel is compiled as its own translation unit, as in production (otherwise small
  kernels get inlined into the timing loop with a constant nprim), with the paper's flags
  (`-std=c++11 -O3 -march=native -ffast-math`, plus `-fopenmp-simd`), GCC 15.2.1 and clang 22.1.8.
* **Timing.** All variants of a kernel are linked into one binary. Each variant is timed on 128,000
  grid points as 1000 kernel calls of 128-point sub-batches, each sub-batch with its own grid inputs
  (Boys values, P - G; the per-primitive scalars are shared), reusing the output buffer (as the host
  code consumes each sub-batch's integrals right away); one untimed warm-up pass precedes the timed
  pass. Builds never overlap with timing; every binary runs pinned (`taskset`) to one hardware thread
  (CPU 5, SMT sibling idle). Boost was disabled (fixed 4.2 GHz, as in the paper).
* **Repeats and layouts.** The timing is repeated 5 times, each in a separate run of a separately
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
# Correctness: 70 cases x 15 generator settings vs the original generator
python bench/regress.py --cxx g++

# Exact check of the same-center 'shg' formula against the OS recurrence (rational arithmetic)
python shg.py

# Operations per primitive and grid point (+ once per grid point: HRR step / 'shg' angular part)
python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0,VRR:G:G:1 --methods dag,hgp,shg,auto

# Full sweep (generation, build, pinned timing; work dir is reused, phases are cached)
python bench/sweep.py --variants orig,ng1,ng --cxx g++,clang++ --cpu 5 --out /path/to/work
python bench/summarize.py /path/to/work/results_g++-*.tsv --baseline orig [--best] [--detail]

# Round 5: exact checks of the pure-function kernels (every pair, frame, method; 50 digits), op counts,
# and the PURE sweep (its binaries also time the Cartesian VRR / HRR kernels of --cart-variants)
python pure.py --check
python bench/opcount.py --pure --json counts.json
python bench/sweep.py --kinds PURE --lmax 8 --centers 0 --variants pure,pure_ops,pure_zy --ref-variant ng1 \
    --cxx g++,clang++ --cpu 5 --out /path/to/work_pure
python bench/pure_summarize.py /path/to/work_pure/results_g++-*.tsv --ops counts.json --detail
# (the main round 5 run: --lmax 8 with both centers, --variants pure --cart-variants orig,ng)

# Batch-size scan: one sweep per size (e.g. --gb 120 --points 128040 --suffix _gbscan120), then
python bench/results/zen5/round5/gbscan/analyze.py g++    # reads the stored scan_*.tsv.gz files

# Subset, other flags (e.g. an AVX2 target), other variants (see VARIANTS in sweep.py)
python bench/sweep.py --kernels VRR:G:F:0,HRR:G:F:0 --variants ng,ng_tile8k,ng_tile32k --ref-variant ng1 \
    --flags "-std=c++11 -O3 -march=x86-64-v3 -ffast-math -fopenmp-simd" --out /path/to/work
```

`sweep.py` options: `--lmax`, `--kinds VRR,HRR`, `--centers 0,1`, `--kernels`, `--variants` (first
is the baseline), `--cxx` (comma list), `--flags`, `--cpu`, `--nprim`, `--gb` (points per call,
default 192; rounds 1–4: 128), `--points` (distinct grid points per timing, default 128,064), `--cart-variants`
(PURE kind: the Cartesian variants timed in the same binaries), `--suffix` (results file name), `--passes` (timed passes over them), `--repeats`,
`--fixed-layout` (repeat the same binary and layout: run-to-run noise only), `--jobs`,
`--phases gen,build,run`. `summarize.py` leaves out the S|S kernels (no recurrence) unless
`--exclude ''` is given. `SNK_AB_LEN` (environment) sets
|AB| of the physical accuracy inputs. The round 1 harness `bench.py` (single layout, all kernels in
one TU) was removed in round 3; `sweep.py` covers it (it is in the history at `ed7cf3a`).

## Grid suite: which kernel for which case (`grid_suite.py`)

Runs every kernel on a real molecular grid (`grid_c16_50-194.txt`: the (50,194) grid of the C16
alkane, 372,092 points; first line the number of points, then `x y z w`) and writes integrals per
second, from which the fastest kernel of each case (LA, LB, nprim, precision, center) can be read off.

```bash
python bench/grid_suite.py          # generate, build, check, time, CSVs (phases cached in bench/grid_work/)
python bench/grid_table.py          # tables (PNG, not in the repository) next to every average.csv
python bench/grid_suite.py --kernels D:SP:0,G:G:1 --work /tmp/w --results /tmp/r    # a few pairs
```

* **Kernels:** `VRR`, `HRR`, `PURE` (this generator) and `ORIG_VRR`, `ORIG_HRR` (the original one), for
  LA >= LB without S|S, LA + LB <= 8 (different centers) and <= 12 (same center); multishells SP (L = 1
  for the limits) and SS (X|SS: P, SP, D, ... as A). 42 + 74 pairs, 492 kernels (the 22 X|SS pairs, 66
  kernels, were added later and timed on their own; `check` and `run` merge their rows into the work
  directory's files, so `csv` writes every pair).
* **Same inputs for every kernel of a pair:** one set of exponents, coefficients and centers
  (`grid_harness.h`: a mid-chain carbon and one of its hydrogens; nprim = 1, 2, 10, 30 as 1x1, 2x1, 5x2, 5x6).
* **Timed:** only the kernel calls. The Boys values and P - G of a few batches (at most 512 KB) are computed
  first, so the kernels read them from the cache, as in a host that evaluates the Boys function right
  before the recursion. `sweep.py` streams precomputed inputs from memory instead, so its
  nprim = 10 timings are 1.1–2.4x slower; nprim = 1 and 2 agree within about 10% in the median.
* **integrals/s** = nprim x (Cartesian integrals of the pair) x (grid points) / time. PURE kernels are
  counted with the Cartesian number too, so the kernels of a pair compare by time.
* **Check:** every kernel against the original VRR kernel in long double, on the first grid batch and on one
  near the pair (the first one sits on a chain-end atom); PURE kernels against its exact transform. Limit:
  1e-11 (FP64) / 1e-4 (FP32) of the largest integral, or 10x the original kernel's error in the same precision
  (for PURE: followed by the exact transform, `ORIG_VRR+T` in `check.csv`). Kernels that fail are left
  out of the CSVs.
* **Four runs** at the same time, one on each CCD (cores 2, 8, 14, 20), each with another code padding
  and other buffer offsets (the layout alone changes the speed of these kernels).
* **Batch sizes** 112, 128, 144, 160, 176, 192 (`--gb`). All hold whole vectors in both precisions. 128 (and
  less so 192) has L1 set conflicts; the sizes that are not multiples of the 64-point tile make tiled
  kernels recompute points (144 the most: 1.33x).

Results in `results/zen5/grid_c16/gb<N>/`: `run1.csv`–`run4.csv`, `average.csv` (mean and standard
deviation), `check.csv`, `ips_<n>prim.png` (not in the repository), and `fastest.csv` with two winners per case: `shells` =
`pure` (all kernels; needs every shell with L > 1 to be pure, since a PURE kernel transforms both) and
`cartesian` (kernels with Cartesian outputs only; also for mixed pairs). `clear` says whether
the lead over the runner-up exceeds the combined standard deviation.

**Rules (GCC 15.2).** In the geometric mean over all cases they give 99.7% (Cartesian) and 99.4% (pure shells) of
the speed of the best measured kernel, using the median of the four runs (X|SS alone: 100% / 99.8%). They were
fitted to the same data. For single cases use `fastest.csv`. `switch_gen.py` writes them as C++
(section "Kernel dispatch").

| case | nprim = 1 | nprim = 2 | nprim = 10, 30 |
| --- | --- | --- | --- |
| different centers, Cartesian or mixed | HRR if LB >= 3 or G\|D, else VRR | HRR if LB >= 2, except D\|D; else VRR | HRR if LA >= 2 and LB >= 1, else VRR |
| different centers, pure | as Cartesian | PURE for X\|S with LA >= 4, I\|P, I\|D, G\|G, H\|D; else as Cartesian | PURE always |
| same center, Cartesian or mixed | HRR if LA+LB >= 10 and LB is not S or SP, else VRR (1) | VRR (= HRR) | VRR (= HRR) |
| same center, pure | PURE if LA+LB >= 8 (not H\|F), or LA >= 5 and LB <= 1; else VRR (2) | PURE, except F\|D, G\|D, G\|F, H\|D, H\|F, I\|D: VRR (3) | as nprim = 2 (3) |
| X\|SS, pure (Cartesian: VRR) | different centers: VRR; same center: PURE if LA >= 5, else VRR (4) | different centers: VRR; same center: PURE if LA >= 2 | PURE always |

At 128 and 192 points: (1) HRR if LA+LB >= 8 and LB >= 1; (2) PURE, except F\|D, G\|D, G\|F: VRR.
At 128 points: (3) PURE, except F\|D: VRR. At 128 and 192 points: (4) PURE if LA >= 3.
X|SS differs from X|S: at nprim = 2 (different centers) PURE loses to VRR for every LA (0.46–0.99x), since the
VRR kernel shares all per-primitive work between the two S functions.

| batch size | 112 | 128 | 144 | 160 | 176 | 192 |
| --- | --- | --- | --- | --- | --- | --- |
| speed of the best Cartesian kernel (112 = 1) | 1 | 0.94 | 0.92 | 0.98 | 1.02 | 1.05 |
| speed of the best kernel, pure shells (112 = 1) | 1 | 1.04 | 0.90 | 0.98 | 1.04 | 1.09 |
| rules / best, Cartesian: mean (worst case) | 99.8% (93%) | 99.3% (66%) | 99.6% (79%) | 99.8% (89%) | 99.8% (93%) | 99.7% (88%) |
| rules / best, pure: mean (worst case) | 99.5% (79%) | 98.9% (42%) | 99.5% (77%) | 99.6% (83%) | 99.5% (67%) | 99.6% (74%) |

* No screening is done here, so the larger sizes look better than they will in a host that screens batches.
* X|SS (geometric means over pairs and sizes): integrals per second 1.56–1.67x those of X|S for the VRR kernels
  with different centers (a call costs 1.2–1.3x an X|S call for twice the integrals), same center 1.48x at
  nprim = 1, 1.03x at 2 (the `shg` angular step is doubled), 1.27–1.51x at 10, 30. Against the original X|SS
  kernels: 1.32–1.44x (different centers), 1.23–1.29x (same center, nprim = 1, 2) and 4.1–7.0x (nprim = 10, 30);
  the best kernel with pure shells another 1.5–2.4x for the same center.
* 17 of the 852 timed (kernel, precision) combinations of the first 94 pairs are more than 20% slower in one of the
  four runs, at most sizes and nprim, presumably from the code placement of that run. The X|SS timings spread as
  much as the X|S ones (338 vs 285 of 3,168 cells with more than 10% between the fastest and slowest run). `average.csv` and `fastest.csv` use the mean, which
  such a run pulls down.

## Kernel dispatch (`switch_gen.py`)

Writes a C++ function that computes the kernel id with the rules above, followed by the body of the host's
kernel switch for the generated kernels.

```bash
python switch_gen.py -o switch_case.C --gb 192     # snk_kernel_id() for 192-point batches, then the switch
```

**Kernel id** (uint32_t, from bit 0): bits 0-1 multishell flags (bit 0: B, bit 1: A; SP and SS), bit 2 HRR
(1) / VRR (0), bit 3 PURE, bit 4 same center (1), bits 5-17 the L mask of B (bit L for every L of the
(multi)shell: S = 1, P = 10, SP = 11; SS = the S mask with its multishell flag), bits 18-30 that of A. This is
the layout of the production switch with the PURE bit inserted after the HRR bit, so every id moved.
* One case per (pair, center, kernel) for LA >= LB with LA + LB <= 8 (different) / 12 (same center), in the
  production switch's order: X|S and X|SS take the VRR kernel for both values of the HRR bit (no HRR kernel),
  PURE cases ignore it. HRR cases size the base buffer with `m_base_integrals.resize(N*gb_size)` (no zeroing
  needed: every kernel assigns on its first primitive; with the default tiling the HRR kernels keep their
  base integrals on the stack and do not touch it). S|S, S|SS, SS|S and SS|SS (`contract_SS`) have one case
  with a label for every value of the flag bits (32), and the general kernel is the `default:`; their calls
  are left as placeholder comments. `--prefix` (default `OS_`) names the kernels; `--no-pure` leaves out the PURE cases.
* Checked: in the production layout without PURE cases it reproduces every non-S|S case of the production
  switch (236 ids: kernel, arguments, base size; same order). Dispatch test (`bench/grid_work/switch_test/`,
  not in the repository): every one of the 472 labels called through the compiled switch on the C16 inputs,
  checked as in the grid suite against the original VRR kernel in long double (PURE: exact transform),
  192 points, nprim = 1, 2, 10, FP64 and FP32: 5,664 comparisons, none failed.
* `uint32_t snk_kernel_id(const std::vector<unsigned>& vla, const std::vector<unsigned>& vlb, unsigned LAmax,
  unsigned LBmax, size_t nprim, bool same_center, bool both_pure)` (vla / vlb: the L of every function of the
  shell, e.g. SS = {0, 0}; LAmax >= LBmax) applies the rules of the grid suite for the batch size `--gb`
  (nprim 3-9 as 10 and 30), building the id with `bits |= 1u << N`. PURE only if `both_pure`. It returns
  `UINT32_MAX` (no case: `default`) for a shell with more than two functions, LA + LB > 8 at different
  centers or > 12, and also for LA < LB and two-function shells other than SP and SS, so that an id without a
  case never has the PURE bit; the host tests `id != UINT32_MAX` before reading that bit. S|S-type pairs get
  their bits for the host's contract_SS cases. Checked: equal to the rules on every case of the grid-suite
  data at all six sizes (11,136 cases), every id for a pair in range is a label of the switch, and the
  `UINT32_MAX` cases.

**PURE kernels with the host's transforms.** The host forms F_cart = C^T F (pure -> Cartesian on F's
basis-function index), computes the Cartesian integrals and contracts them into G_cart, then G = C G_cart.
All three steps are linear and the transforms act per shell, so C_A (A^cart (C_B^T F_B)) = A^pure F_B and the
kernel can be chosen **per shell pair**:
* keep the pure F (the input) next to F_cart;
* pairs whose id has the PURE bit: contract A^pure with the pure F rows of B and accumulate straight into the
  pure G rows of A (and the transposed term, (A^pure)^T F_A, into the rows of B);
* all other pairs: as now, with F_cart into G_cart;
* last step: G += C G_cart (add instead of overwrite).
No extra memory beyond keeping F, and the contraction of a PURE pair is smaller ((2L+1) instead of
(L+1)(L+2)/2 functions per shell). The host branches on bit 3 of the id (after `id != UINT32_MAX`) to pick the F and G rows. Our
PURE outputs follow Q-Chem's purecart convention for D and F (checked); G and higher have not been compared
with Q-Chem.

## Files
## Files

| File | Purpose |
| --- | --- |
| `common.py` | Exports a generator from git, generates kernels in subprocesses, shared C++ input setup |
| `sweep.py` | Full sweep: generation, separate-TU builds, layout-randomized pinned timing, accuracy |
| `summarize.py` | Speedup / accuracy tables from `sweep.py` results |
| `regress.py` | Correctness check against the original generator |
| `opcount.py` | Operation counts per method; `--pure`: PURE kernels vs the Cartesian ones |
| `grid_suite.py`, `grid_harness.h`, `grid_table.py` | Every kernel on the C16 grid: integrals per second, fastest kernel per case, tables |
| `../switch_gen.py` | Switch bodies for the host's kernel dispatch and the kernel-id function with the grid-suite rules |
| `pure_summarize.py` | Round 5: PURE vs the faster Cartesian kernel, per-pair tables, % of FMA peak, accuracy |
| `results/zen5/` | Raw results (TSV) and summaries of the Threadripper 9960X runs (`round5/`: the PURE kernel timings (192-point batches: `sweep_gb192_*`, the same binaries at 128 points: `sweep_gb128_*`; 128-point batches: different and same center, frame variants; 120-point batches), the batch-size scan (`gbscan/`, with its analysis script), the diagnosis of the PURE kernels' speed (`why/`: counters, static loop profile, setup cost, tile budget), every round's Cartesian kernels (LA >= LB) at 192 and 128 points (`all_rounds/`, raw data and `summarize.py --detail` output), op counts, exact-check output, generation and compile cost; `round4/`: the path-search timings, op counts, gate data, generation and compile cost; `round3/`: same-center kernels, round 3, the batch-size test and the timing check after the code review; `previous_rule/`: the same sweep with the intermediate statement-order rule (3 repeats); `three_repeats/`: the earlier main run with 3 repeats; `longtest/`: the longer-timing / fixed-layout tests; `singlebatch/`: the earlier single-batch timing; `hw_*`: the AVX-512 / AVX2 experiment) |
| `ROUND2_REPORT.md` | Round 2 report: all changes, all results for all kernels, prompts and console output of the session |
| `ROUND3_REPORT.md` | Round 3 report: same-center kernels with the solid-harmonic separation (`method='shg'`), results for every same-center kernel, prompts and console output |
| `ROUND4_REPORT.md` | Round 4 report: searched recursion paths (`path_search`), the gate analysis, op counts and timings for every different-center kernel, generation and compile cost, prompts and console output |
| `ROUND5_REPORT.md` | Round 5 report: kernels over pure functions (`generate_pure`), the review of the prototype, the scheme and its derivations, op counts and timings for every pair, % of peak and batch-size analysis, accuracy, generation and compile cost, prompts and console output |
