# Benchmarks and handoff notes — EXPERIMENTAL

> **Temporary and experimental.** This folder and the generator changes on the
> `experimental/codegen-optimizations` branch are a work in progress. They have only been timed on an
> Apple M4 Pro (ARM) so far and still need to be validated on x86. They may be rewritten, squashed or
> dropped before anything is merged into `main`. Do not use the generated kernels in production yet.

## What changed in the generator

All in `codegen.py` and `recurrences.py`; `generate_vrr` / `generate_hrr` keep their signatures.

1. **Recurrence DAG, smaller shell first** (`method='auto'` default, `'dag'` / `'cse'` to force).
   `recurrences.build_VRR_dag()` gives every distinct `[ijklmn]^N` one temporary, decrementing all
   indices of the smaller shell first; `sympy.cse` runs on top (`codegen.dag_cse()`). Used for
   different-center kernels only: for same-center kernels the original unrolled + CSE form is cheaper.
2. **One templated per-primitive body.** `template <typename T, bool ACCUMULATE> <kernel>_prim(...)`
   replaces the duplicated first-primitive / accumulate loops. Same speed, half the source. The base
   buffer pointer must NOT be `__restrict` (GCC then treats all derived output pointers as aliasing
   each other and spills heavily).
3. **Small fixes / options:** `VRR_S_P`-type kernels (LA = 0, different center) now compile (the
   original emitted `PBx = PAx + ABx` without declaring `PAx`); `T(0.5)` instead of `0.5`; new
   `store_order` option (`'end'` default, `'asap'`).

The original generator is commit `f15df00` (`common.ORIGINAL_COMMIT`); the scripts here export it
with `git show` and compare against it.

## Results so far (Apple M4 Pro, Apple clang 17 and GCC 15, gb_size = 128, 9 primitives)

Operations per primitive per grid point (`python bench/opcount.py`) and measured speedup of the
new default over the original (range over clang/GCC x float/double):

| Kernel | Original ops | New ops | Speedup |
| --- | --- | --- | --- |
| VRR D\|P | 236 | 145 | 1.6x |
| VRR D\|D | 706 | 476 | 1.6–1.7x |
| VRR F\|D | 1802 | 937 | 2.1–2.3x |
| VRR F\|F | 3995 | 2498 | 1.8–1.9x |
| VRR G\|D | 3966 | 1628 | 2.8–3.0x |
| HRR F\|F (base) | 1001 | 902 | 1.4–1.6x |
| HRR G\|F (base) | 1666 | 1498 | 1.4–1.6x |
| HRR G\|G (base) | 2615 | 2304 | 1.3–1.7x |
| VRR D\|D, F\|F same-center | unchanged | unchanged | 1.0x |

HRR gains come mostly from 22–33% fewer temporaries (less register spilling) rather than arithmetic.

Not implemented, but measured with the `*_pad` variants: with a power-of-two `gb_size` the integral
buffers' stride makes ~100 output streams collide in a few L1 cache sets. Padding each stride by
128 B took HRR G|F (double, gb_size = 256) from 314 us (original) to 123 us. This needs either a
non-power-of-two `gb_size` or a padded leading-dimension argument (an interface change).

`store_order='asap'` ranged from 25% slower to 10% faster depending on kernel and compiler.
Tiling the grid loop (primitive loop inside grid blocks) made no difference on the M4.

Note: an early version of the op-count script undercounted the DAG method; the numbers above are
from the corrected `opcount.py`. The timings were never affected.

## To do on x86

- [ ] `python bench/regress.py --cxx <compiler>` passes (exit code 0) with each compiler used.
- [ ] Time the default kernel set with GCC, clang and icx (commands below), float and double.
- [ ] Padding: compare `ng` vs `ng_pad` at `--gb 128,256` and at a non-power-of-two size (e.g. 120,
      136). Intel L1 sets repeat every 4 KB, so conflicts may already hit at gb_size = 128 in double.
- [ ] AVX-512: GCC and clang often default to 256-bit vectors on Intel; compare with
      `-mprefer-vector-width=512`.
- [ ] `store_order`: is `ng_asap` consistently better or worse for any kernel class?
- [ ] Decide what to merge, and whether to add a padded leading-dimension option to the generator.

## How to run

Needs Python with SymPy (1.13 tested), a C++11 compiler with OpenMP SIMD pragmas, and git (the
original generator is read from the repo history). Run from the repo root:

```bash
# Correctness: 56 cases x 4 generator settings vs the original generator
python bench/regress.py --cxx g++

# Operation counts, unrolled CSE vs DAG
python bench/opcount.py --kernels VRR:F:F:0,HRR:G:F:0

# Timings (default: 10 kernels, variants orig,ng,ng_asap,ng_pad, gb_size 128,192,256)
python bench/bench.py --cxx g++     --flags "-std=c++11 -O3 -march=native -fopenmp-simd"
python bench/bench.py --cxx clang++ --flags "-std=c++11 -O3 -march=native -fopenmp-simd"
python bench/bench.py --cxx icpx    --flags "-std=c++11 -O3 -xHost -qopenmp-simd"
python bench/bench.py --cxx g++     --flags "-std=c++11 -O3 -march=native -mprefer-vector-width=512 -fopenmp-simd"
```

`bench.py` options: `--kernels KIND:A:B:samecenter,...` (e.g. `VRR:F:F:0,HRR:G:F:0,VRR:D:D:1`),
`--variants` (first is the baseline; `orig`, `ng`, `ng_asap`, `ng_cse`, each optionally with
`_pad`), `--gb`, `--nprim`, `--reps`, `--pad-bytes` (default 64), `--out` (work directory; default a
new temp dir). Results are printed and saved to `<work dir>/results.txt`. Kernel variants are
compiled into one binary per kernel and timed round-robin (15 rounds, fastest kept) after a warm-up,
so clock ramp-up does not favour any variant. For stable numbers, pin the process to one core
(`taskset -c 2 python bench/bench.py ...`) and disable turbo / frequency scaling if possible.

## Files

| File | Purpose |
| --- | --- |
| `common.py` | Exports the original generator from git, generates kernels in subprocesses, shared C++ input setup |
| `bench.py` | Timing harness |
| `regress.py` | Correctness check against the original generator |
| `opcount.py` | Operation counter, unrolled CSE vs DAG |
