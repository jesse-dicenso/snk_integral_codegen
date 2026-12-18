# SNK integral codegen

> **Experimental branch `frame_rotation`.** A prototype branch (not to be merged), made from
> `experimental/codegen-optimizations` without its kernels over pure functions, reports and results. The
> generator changes (`method` / `hrr_method` / `store_order` / `tile_bytes` / `greedy_min_live` / `shg` /
> `frame_rotation` options, recurrence-DAG and per-primitive HGP expressions, grid tiling, the solid-harmonic
> same-center kernels, the frame-rotation kernels, stored recursion plans) are experimental and have been timed
> on an AMD Threadripper 9960X (Zen 5) only. See [`bench/README.md`](bench/README.md) and
> [`bench/FRAME_ROTATION_REPORT.md`](bench/FRAME_ROTATION_REPORT.md). Use `main` for the published version.

Integral kernel code generation for evaluating 3c1e nuclear attraction-type integrals, originally used for seminumerical exchange (SNK). Both VRR and HRR kernels can be generated with/without same-center optimizations for arbitrary multishells (sets of shells sharing the same center and primitive exponents but potentially having different L quantum numbers and contraction coefficients). 

The output kernels are written as templates for mixed precision evaluation (FP32 and FP64). These kernels are optimized for CPUs with SIMD vector instructions. No external C++ headers are required and the generated code is compatible with C++11 projects.

## Requirements

- Python (3.13.5 used originally)
- SymPy  (1.13.3 used originally)

## Structure

The code is structured as an executable `main.py` along with several helper files. `recurrences.py` contains the actual recurrence relations used to produce algebraic expressions for the 3c1e integrals. `codegen.py` uses these expressions, along with Common Subexpression Elimination (CSE) to produce optimal C++ code for the actual computation of 3c1e integrals. `codestrings.py` is a helper file for writing C++ code. `multishells.py` contains the multishell definitions, mapping strings to lists of L quantum numbers to be used as inputs to `codegen.generate_vrr()` and `codegen.generate_hrr()` (see below). The experimental rounds added `shg.py` (the solid-harmonic same-center kernels), `pathsearch.py` (searched recursion paths, with the plans stored in `paths/`) and `frame.py` (the frame-rotation kernels).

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

- `method` (`'auto'`, `'cse'`, `'dag'` or `'hgp'`, default `'auto'`): how the per-primitive expressions (VRR kernel integrals, HRR kernel base integrals) are built. `'cse'` fully unrolls every target integral and applies SymPy CSE (original approach). `'dag'` assigns one temporary to every distinct recurrence intermediate (decrementing the smaller shell first, and choosing the axis of every step so that as many `1/2p` terms as possible vanish) and applies CSE on top. `'hgp'` (different-center VRR kernels only) runs the recurrence on center A only and transfers angular momentum to shell B with the horizontal recurrence inside the grid loop (Head-Gordon–Pople per primitive; the transfer always goes from A to B, which keeps the accuracy of the original kernels, while the B to A direction was measured to be up to 35x less accurate for LA < LB). `'auto'` builds every applicable candidate and keeps the one with the fewest floating point operations per grid point (`'cse'`/`'dag'` for same-center, `'dag'`/`'hgp'` for different-center kernels).
- `shg` (`True` or `False`, default `False`; same-center kernels): the solid-harmonic separation instead of the recurrence, kernels `VRR_<A>_<B>_SAMECENTER_SHG` and `HRR_<A>_<B>_SAMECENTER_SHG`. For A = B every primitive has P = A, so P − G is the same for all of them, and each integral separates into a radial part that depends on the exponents (a few scalars per grid point) and an angular part that does not (a polynomial in P − G), following the solid-harmonic Gaussian scheme of Golze et al., J. Chem. Phys. 146, 034105 (2017), in the exact closed form of the same-center recurrence (`shg.py`; `python shg.py` checks it in exact arithmetic). The VRR kernel computes both parts per primitive and sums the integrals; the HRR kernel sums the radial scalars in a tile and evaluates the angular part once per grid point (also for an s shell). Both read P − G of the first primitive.
- `frame_rotation` (`True` or `False`, default `False`; different-center kernels): the integrals in the pair frame with AB along z (`frame.py`), kernels `VRR_<A>_<B>_FR` and `HRR_<A>_<B>_FR`. P − A is parallel to AB for every primitive pair, so in that frame the offset of a grid point across AB is the same for every primitive: per primitive only a one-dimensional recurrence along AB is needed (P|S: 4 operations and 2 accumulated values instead of 9 and 3), and the transverse expansion, the HRR along AB and the rotation back to the Cartesian functions of the molecule (two block-diagonal stages per shell, with entries computed per call) come after. The VRR kernel does all of it per primitive and sums the integrals; the HRR kernel sums the one-dimensional values in a tile and does the rest once per grid point (also for an s shell). Both assume physical inputs (P − A parallel to AB); the HRR kernel also derives P − G of every primitive from that of the first (P − G_p = P − G_0 + PA_p − PA_0). `python frame.py --check` verifies the construction in 50-digit arithmetic. See `bench/FRAME_ROTATION_REPORT.md`.
- Each kernel uses one algorithm for every number of primitives; the host chooses the kernel per case (`switch_gen.py` writes the kernel-id function and switch).
- Different-center kernels also consider the recursion plan stored in `paths/` (found by `pathsearch.py`, a search over all ways to build the integrals in which every intermediate may be built by VRR on A, VRR on B or HRR, and an HRR kernel may contract any set of intermediates before its final HRR step) and use it only where it has fewer operations (VRR kernels per primitive; HRR kernels at nprim = 2, 4, 10 and 30). `python pathsearch.py --search` regenerates the plans, `--check` verifies them exactly; a pair without a stored plan keeps the recurrences above.
- `hrr_method` (`generate_hrr` only; `'auto'`, `'cse'` or `'dag'`, default `'auto'`): the same choice for the final HRR step, which runs once per contracted shell pair.
- `store_order` (`'auto'`, `'end'` or `'greedy'`, default `'auto'`): the order of the statements in the grid loop. `'end'` computes all temporaries first and then stores all integrals (original), `'greedy'` is a register-pressure-aware list schedule (about half the peak number of live values of `'end'`; GCC hardly reorders straight-line code on x86, so this order is close to the machine order). `'auto'` uses `'greedy'` only where the `'end'` order would keep more than `greedy_min_live` grid values live at once, and `'end'` otherwise: below that the values fit in the vector registers anyway, and the greedy order only costs instruction-level parallelism (it was measured up to ~1.5x slower for small kernels and up to ~1.5x faster for large ones).
- `greedy_min_live` (integer, default `32`): the threshold of `store_order='auto'`. 32 is the number of vector registers of AVX-512, NEON and SVE; on Zen 5 the greedy order stopped losing and started to pay off between 28 and 36 live values of the `'end'` order (measured for every kernel with LA + LB <= 8, untiled). For a target with 16 vector registers (AVX2, SSE) 16 may be better (not measured).
- `tile_bytes` (integer, default `16384`): the grid batch is processed in tiles of TB grid points, and all primitives of a tile are accumulated in a small contiguous scratch tile on the stack (at most `tile_bytes`, so that it stays in the L1 cache) before it is written out once (VRR) or turned into the final integrals by the HRR step (HRR kernels; the `base_integrals` argument is then not used). This avoids re-reading and re-writing the whole integral buffer from L2 for every primitive and the cache-set conflicts of its power-of-two strides. VRR kernels skip the tile and accumulate straight into the output when called with fewer than `SNK_TILE_MIN_NPRIM` (default 3) primitives, or when their output buffer (integrals x `gb_size` x `sizeof(T)`) is no larger than `SNK_TILE_MIN_BYTES` (default `SNK_TILE_BYTES`) and fits in L1 anyway; both were measured faster untiled. TB is a power-of-two multiple of 64 bytes; the generated code reads the budget from the `SNK_TILE_BYTES` macro (default `tile_bytes`) and caps TB at `SNK_TILE_MAX` (default 64 points); these macros can be changed per machine at compile time (e.g. `-DSNK_TILE_BYTES=32768`) without regenerating the kernels.

The kernels' interface is unchanged. With tiling, the stack use of a kernel call grows by at most `SNK_TILE_BYTES` (plus a small input buffer for grid batches with fewer than TB points).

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
