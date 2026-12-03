# SNK integral codegen

> **Experimental branch.** The generator changes on this branch (`method` / `hrr_method` /
> `store_order` / `tile_bytes` / `greedy_min_live` / `shg_min_nprim` options, recurrence-DAG and
> per-primitive HGP expressions, grid tiling, the solid-harmonic same-center scheme, templated
> per-primitive body, searched recursion paths, kernels over pure functions) are temporary and
> experimental. The first round of changes was timed on an Apple M4 Pro; everything (all rounds) has
> been timed on an AMD Threadripper 9960X (Zen 5) only.
> See [`bench/README.md`](bench/README.md) and the reports
> [`bench/ROUND2_REPORT.md`](bench/ROUND2_REPORT.md), [`bench/ROUND3_REPORT.md`](bench/ROUND3_REPORT.md),
> [`bench/ROUND4_REPORT.md`](bench/ROUND4_REPORT.md) and [`bench/ROUND5_REPORT.md`](bench/ROUND5_REPORT.md).
> Use `main` for the published version.

Integral kernel code generation for evaluating 3c1e nuclear attraction-type integrals, originally used for seminumerical exchange (SNK). Both VRR and HRR kernels can be generated with/without same-center optimizations for arbitrary multishells (sets of shells sharing the same center and primitive exponents but potentially having different L quantum numbers and contraction coefficients). 

The output kernels are written as templates for mixed precision evaluation (FP32 and FP64). These kernels are optimized for CPUs with SIMD vector instructions. No external C++ headers are required and the generated code is compatible with C++11 projects.

## Requirements

- Python (3.13.5 used originally)
- SymPy  (1.13.3 used originally)

## Structure

The code is structured as an executable `main.py` along with several helper files. `recurrences.py` contains the actual recurrence relations used to produce algebraic expressions for the 3c1e integrals. `codegen.py` uses these expressions, along with Common Subexpression Elimination (CSE) to produce optimal C++ code for the actual computation of 3c1e integrals. `codestrings.py` is a helper file for writing C++ code. `multishells.py` contains the multishell definitions, mapping strings to lists of L quantum numbers to be used as inputs to `codegen.generate_vrr()` and `codegen.generate_hrr()` (see below). The experimental rounds added `shg.py` (the same-center method `'shg'`), `pathsearch.py` (the searched recursion paths of the option `path_search`, with the searched plans stored in `paths/`) and `pure.py` (the kernels over pure functions of `codegen.generate_pure()`, see below).

## Usage

Run with 

```bash
python main.py
```

By default, `main.py` runs the example configuration, generating a same center VRR (D|P) kernel and a different center HRR (G|F) kernel:

```python
# For a VRR kernel:
codegen.generate_vrr(MSA="D", MSB="P", same_center=True, dname="SNK_CODEGEN", verbose=True)

# For an HRR kernel:
codegen.generate_hrr(MSA="G", MSB="F", same_center=False, dname="SNK_CODEGEN", verbose=False)
```

where `MSA`, `MSB` are strings corresponding to a multishell in `MULTISHELLS` (`multishells.py`), `same_center` is a boolean controlling whether or not a same-center kernel is generated, `dname` is the output directory name (which will be created if it does not exist), and `verbose` is a boolean controlling the level of printing during execution.

`main.py` also contains commented examples of every option for every kernel type (VRR and HRR, same and different center, multishells): `python main.py --list` lists them, `python main.py --all` runs all of them (each into its own directory under `SNK_EXAMPLES/`), and `python main.py NAME` runs one.

Both functions also take these optional keyword arguments:

- `method` (`'auto'`, `'cse'`, `'dag'`, `'hgp'` or `'shg'`, default `'auto'`): how the per-primitive expressions (VRR kernel integrals, HRR kernel base integrals) are built. `'cse'` fully unrolls every target integral and applies SymPy CSE (original approach). `'dag'` assigns one temporary to every distinct recurrence intermediate (decrementing the smaller shell first, and choosing the axis of every step so that as many `1/2p` terms as possible vanish) and applies CSE on top. `'hgp'` (different-center VRR kernels only) runs the recurrence on center A only and transfers angular momentum to shell B with the horizontal recurrence inside the grid loop (Head-Gordon–Pople per primitive; the transfer always goes from A to B, which keeps the accuracy of the original kernels, while the B to A direction was measured to be up to 35x less accurate for LA < LB). `'shg'` (same-center kernels only) separates the integrals into a radial part that depends on the exponents (a few scalars per grid point, accumulated over the primitives) and an angular part that does not (evaluated once per grid point after the primitive loop), following the solid-harmonic Gaussian scheme of Golze et al., J. Chem. Phys. 146, 034105 (2017); see `shg.py` (`python shg.py` checks the formula against the recurrence in exact arithmetic) and `bench/ROUND3_REPORT.md`. The outputs are the same Cartesian integrals. `'auto'` uses `'shg'` for same-center kernels (when `tile_bytes` is set), and otherwise builds every applicable candidate and keeps the one with the fewest floating point operations per grid point (`'cse'`/`'dag'` for same-center, `'dag'`/`'hgp'` for different-center kernels).
- `shg_min_nprim` (`generate_vrr` only, integer, default `2`): same-center VRR kernels generated with `'shg'` also contain the recurrence kernel and use it when called with fewer than `SNK_SHG_MIN_NPRIM` (default `shg_min_nprim`, can be overridden at compile time) primitives, where it is faster for small kernels. The `'shg'` kernels assume that all primitives of a call share P − G, which holds for a same-center pair (P = A); they read it from the first primitive.
- `path_search` (`'auto'`, `True` or `False`, default `'auto'`; different-center kernels): also consider the recursion paths found by `pathsearch.py`, a search over all ways to build the integrals in which every intermediate may be built by VRR on A, VRR on B or HRR (at any auxiliary index), and an HRR kernel may contract any set of intermediates before its final HRR step. The searched path is used only where it has fewer operations than the default one (VRR kernels per primitive; HRR kernels at nprim = 2, 4, 10 and 30). The searched path is thus never a worse choice by operation count. `'auto'` uses the plans stored in `paths/` (every pair with LA + LB <= 8 and the SP / SPD multishell pairs of the tests) and the previous paths for any other kernel; `True` also searches a missing plan during generation (deterministic; minutes for high L); `False` gives the round 3 kernels. `python pathsearch.py --search` regenerates the plans, `--check` verifies them exactly. Same interface and outputs. See `bench/ROUND4_REPORT.md`.
- `hrr_store_order` (`generate_hrr` only; `None`, `'auto'`, `'end'`, `'asap'` or `'greedy'`, default `None`): the statement order of the final HRR step, with the same meaning as `store_order`. `None` applies `store_order`'s rule when `path_search` is on (the default) and keeps the original order (`'end'`) with `path_search=False`.
- `hrr_method` (`generate_hrr` only; `'auto'`, `'cse'` or `'dag'`, default `'auto'`): the same choice for the final HRR step, which runs once per contracted shell pair.
- `store_order` (`'auto'`, `'end'`, `'asap'` or `'greedy'`, default `'auto'`): the order of the statements in the grid loop. `'end'` computes all temporaries first and then stores all integrals (original), `'asap'` stores each integral right after the last temporary it needs, `'greedy'` is a register-pressure-aware list schedule (about half the peak number of live values of `'end'`; GCC hardly reorders straight-line code on x86, so this order is close to the machine order). `'auto'` uses `'greedy'` only where the `'end'` order would keep more than `greedy_min_live` grid values live at once, and `'end'` otherwise: below that the values fit in the vector registers anyway, and the greedy order only costs instruction-level parallelism (it was measured up to ~1.5x slower for small kernels and up to ~1.5x faster for large ones).
- `greedy_min_live` (integer, default `32`): the threshold of `store_order='auto'`. 32 is the number of vector registers of AVX-512, NEON and SVE; on Zen 5 the greedy order stopped losing and started to pay off between 28 and 36 live values of the `'end'` order (measured for every kernel with LA + LB <= 8, untiled). For a target with 16 vector registers (AVX2, SSE) 16 may be better (not measured).
- `tile_bytes` (integer or `None`, default `16384`): if set, the grid batch is processed in tiles of TB grid points, and all primitives of a tile are accumulated in a small contiguous scratch tile on the stack (at most `tile_bytes`, so that it stays in the L1 cache) before it is written out once (VRR) or turned into the final integrals by the HRR step (HRR kernels; the `base_integrals` argument is then not used). This avoids re-reading and re-writing the whole integral buffer from L2 for every primitive and the cache-set conflicts of its power-of-two strides. VRR kernels skip the tile and accumulate straight into the output when called with fewer than `SNK_TILE_MIN_NPRIM` (default 3) primitives, or when their output buffer (integrals x `gb_size` x `sizeof(T)`) is no larger than `SNK_TILE_MIN_BYTES` (default `SNK_TILE_BYTES`) and fits in L1 anyway; both were measured faster untiled. TB is a power-of-two multiple of 64 bytes; the generated code reads the budget from the `SNK_TILE_BYTES` macro (default `tile_bytes`) and caps TB at `SNK_TILE_MAX` (default 64 points); these macros can be changed per machine at compile time (e.g. `-DSNK_TILE_BYTES=32768`) without regenerating the kernels. `None` gives the untiled loop structure.

The kernels' interface is unchanged. With tiling, the stack use of a kernel call grows by at most `SNK_TILE_BYTES` (plus a small input buffer for grid batches with fewer than TB points).

### Kernels over pure functions (experimental, round 5)

```python
codegen.generate_pure(MSA="G", MSB="G", same_center=False, dname="SNK_CODEGEN", verbose=True)
```

writes `PURE_G_G` (`PURE_G_G_SAMECENTER` for `same_center=True`): the same integrals over real solid harmonics instead of Cartesian functions, (2LA+1)(2LB+1) per block (G|G: 81 instead of 225), in Racah normalization with m = -l..l, except that p shells keep the Cartesian order x, y, z. This is the convention of Q-Chem's purecart matrices on the kernels' monomials (up to the normalization of x^l, which the host applies anyway; `python pure.py` checks it against `purecart_d.csv` / `purecart_f.csv` when they are present). Multishell outputs are ordered (iLA, ma, iLB, mb) as the VRR kernels' blocks. A PURE kernel takes the VRR kernel's arguments and serves every nprim: one fused loop straight into the integrals for a single primitive pair, otherwise tiles (as the HRR kernels' tiles) in which the per-primitive values are accumulated and turned into the integrals once per grid point. Different-center kernels assume that P - A is parallel to AB for every primitive pair (true for any physical pair; the tiled kernels also derive P - G of the other primitives from primitive 0's).

- `method` (different centers; `'auto'`, `'hgp'`, `'sep'`, `'path'` or a comma list, default `'auto'`) and `frame` (`'auto'`, `'ops'`, `'orig'`, `'z'` or `'zy'`, default `'auto'`): the per-primitive structure and the pair frame (`pure.py`). In frame `'zy'` (AB along z) P - A has a single component and the HRR runs along z only; `'z'` (AB in the xz plane) rotates about z only; `'orig'` does not rotate. `'hgp'`: the Obara-Saika recurrence on A in the frame, contracted, then the HRR, projection onto the harmonic functions and the back-rotation per grid point. `'sep'` (frame `'zy'`): the transverse separation, where per primitive only a one-dimensional recurrence along AB and a few differences are computed and accumulated (G|G: about 270 operations and 82 accumulated values per primitive and grid point, vs 1472 and 145 for the round 4 HRR kernel); the components across AB are applied after the contraction. `'path'`: the stored round 4 VRR plan in the frame. The generator builds every candidate and keeps the cheapest by operation count, separately for the single-primitive body and for the tiled bodies (worst ratio to the best over nprim = 2, 4, 10, 30); `frame='auto'` takes the tiled bodies from frame `'zy'` (measured on Zen 5: within 1–3% of the fastest frame, while the operation count over all frames, `frame='ops'`, picked slower tiles for small pairs).
- Same center: round 3's `'shg'` accumulators per primitive and, per grid point, the Gaunt form (la ma|lb mb) = sum G S_LM(P - G) rho_L.
- `store_order`, `greedy_min_live`, `tile_bytes` (required) and `path_search` (for `'path'`) as above.

`python pure.py --check` verifies every construction (every pair with LA + LB <= 8, both orders, the SP / SPD multishells, every frame and method, same center) against the Obara-Saika recurrence followed by the exact transform, in 50-digit arithmetic. See `bench/ROUND5_REPORT.md`.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Citation

If you use this program in your research, please cite the following:

```bibtex
@misc{dicenso2026data,
      title={Data-Driven Optimization of Seminumerical Exchange for SIMD CPUs}, 
      author={Jesse DiCenso and Henryk Laqua and Martin Head-Gordon},
      year={2026},
      eprint={2610.21075},
      archivePrefix={arXiv},
      primaryClass={physics.chem-ph},
      url={https://arxiv.org/abs/2610.21075} 
}
```
