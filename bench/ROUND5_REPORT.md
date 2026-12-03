# Round 5 of agentic optimizations: report (integrals over pure functions)

> **Experimental.** Everything described here lives on the `experimental/codegen-optimizations`
> branch and may be rewritten, squashed or dropped before anything is merged into `main`. Validate
> the generated kernels in the host code before using them in production.

* **What:** the fifth round of optimizations of the SNK integral code generator made by an AI coding
  agent (Claude Code, model Claude Opus 5.5), at the request of and directed by the repository owner:
  kernels that compute the 3c1e integrals directly over real solid harmonics (pure functions),
  (2LA+1)(2LB+1) per shell pair instead of the Cartesian set (G|G: 81 instead of 225). The starting
  point was a prototype made in another session (`pure/round5-files.zip`: a SymPy-free generator and
  a report timed on an Intel Xeon cloud VM). This round reviewed it, built the scheme into the
  generator (`codegen.generate_pure`, `pure.py`) with several improvements, and benchmarked it on
  Zen 5 against the round 4 kernels. Previous rounds: round 4 `9c730a9`.
* **Date:** 2026-12-03.
* **Machine:** AMD Ryzen Threadripper 9960X (Zen 5), boost off (4.2 GHz); GCC 15.2.1 and clang 22.1.8.
* **Scope:** every pair with LA >= LB and 1 <= LA + LB <= 8 (24 pairs), different and same center,
  float and double, nprim = 1, 2, 10. The generator also supports LA < LB and multishells (SP, SPD),
  which are checked exactly and in `regress.py` but not timed (the host uses LA >= LB).
* **Batch size:** a scan of grid batch sizes (section 6.7) made 192 points the new default of
  `bench/sweep.py` (rounds 1–4: 128). The main results are timed with 192-point batches; the
  128-point timings of this round are kept (section 6.3, section 8). All rounds' Cartesian kernels
  were timed again with both batch sizes (section 6.10), and the original kernels compared with the
  round 5 kernels at both (section 6.11).
* **Decisions of the user:** one kernel `PURE_<A>_<B>[_SAMECENTER]` per pair, with the VRR kernels'
  arguments, serving every nprim and coexisting with the Cartesian kernels (so the host can choose per
  pair and nprim); outputs are Racah-normalized real solid harmonics with m = -l..l, except p shells,
  which keep the order x, y, z; no "local-frame output" variant this round (section 7).

Contents: [1. Summary](#1-summary) · [2. Review of the prototype](#2-review-of-the-prototype) ·
[3. The scheme as implemented](#3-the-scheme-as-implemented) · [4. Implementation and verification](#4-implementation-and-verification) ·
[5. Operation counts](#5-operation-counts) · [6. Benchmarks](#6-benchmarks)
([6.6 Why the gains are modest](#66-why-the-pure-kernels-gain-little-or-lose), [6.7 Batch size](#67-grid-batch-size),
[6.10 All rounds at 192 points](#610-all-rounds-with-192-point-batches),
[6.11 Original vs round 5, 128 and 192 points](#611-the-original-kernels-and-round-5-at-128-and-192-points)) ·
[7. Discussion and next steps](#7-discussion-and-next-steps) · [8. Results for every pair](#8-results-for-every-pair) ·
[Appendix A](#appendix-a-prompts-and-console-output)

## 1. Summary

* **New:** `codegen.generate_pure(MSA, MSB, same_center, ...)` writes `PURE_<A>_<B>` /
  `PURE_<A>_<B>_SAMECENTER`: the same integrals over real solid harmonics, with the arguments of the
  VRR kernels, for any nprim (one fused loop for a single primitive pair; L1 tiles otherwise). The
  Cartesian kernels are unchanged: all 162 VRR / HRR kernels (LA + LB <= 8 and the SP / SPD
  multishells) regenerate byte for byte.
* **The prototype is correct** (section 2): its scheme (a pair frame with AB along an axis, the OS
  recurrence and HRR in that frame, cheap harmonic projections, a back-rotation with real Wigner
  factors; for same center a Gaunt form of round 3's closed form) is an exact identity, and its output
  convention is Q-Chem's (checked against `purecart_d.csv` / `purecart_f.csv`). Gaps: no multishells,
  no LA < LB, numerically computed rotation and Gaunt coefficients (4e-13 error at l = 5, growing with
  l), rebuilt baselines instead of the generator's kernels, frames tuned on a Xeon VM.
* **Improvements made in the port** (section 3):
  1. **Transverse separation (method `'sep'`, new):** in the pair frame P - A has a single component
     and the components of G - P across AB do not depend on the primitive, so per primitive only a
     one-dimensional recurrence along AB is needed; the transverse factors are applied once per grid
     point after the contraction. G|G per primitive: 1472 / 1002 / 262 operations and 145 / 145 / 82
     accumulated values (round 4 HRR kernel / the prototype's structure in frame `'zy'` / `'sep'`;
     raw DAG counts).
  2. Primitive-invariant frame coordinates: G' - P' is computed once per tile, not per primitive.
  3. Exact coefficients (B(theta) polynomials, Gaunt coefficients), non-integer constants as `T`
     constants; a joint phi rotation of both indices; same center: cheaper monic recurrences for the
     solid harmonics and a second form (round 3's Cartesian finish + projection) for small pairs.
  4. Frames chosen per body: the fused body (one primitive) by operation count, the tiled bodies in
     frame `'zy'` (measured on Zen 5: within 1–4% of the fastest frame, never slower than the
     Cartesian kernels at nprim = 10; section 6.4).
* **Speed** (PURE kernel vs the faster Cartesian kernel of round 4, VRR or HRR, as the host's
  timing-based choice would pick; geometric mean [min .. max] over the 24 pairs; mean of 5 timings of
  128,064 grid points in 192-point batches, the new default (section 6.7); with 128-point batches as in
  rounds 1–4: section 6.3):

| kernels | compiler | precision | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 0.78 [0.59 .. 0.98] | 1.02 [0.66 .. 1.55] | 1.71 [1.25 .. 2.62] |
| different centers | GCC 15.2 | float | 0.76 [0.60 .. 1.19] | 0.98 [0.59 .. 1.75] | 1.71 [1.22 .. 2.48] |
| different centers | clang 22.1 | double | 0.74 [0.42 .. 0.98] | 1.17 [0.65 .. 1.67] | 1.79 [1.02 .. 2.92] |
| different centers | clang 22.1 | float | 0.71 [0.50 .. 0.94] | 1.08 [0.63 .. 1.60] | 1.81 [1.21 .. 2.94] |
| same center | GCC 15.2 | double | 1.27 [0.84 .. 2.33] | 1.10 [0.79 .. 2.01] | 1.03 [0.91 .. 1.19] |
| same center | GCC 15.2 | float | 1.10 [0.54 .. 2.26] | 1.09 [0.66 .. 1.93] | 1.07 [0.65 .. 3.47] |
| same center | clang 22.1 | double | 1.51 [0.97 .. 2.41] | 1.25 [0.95 .. 1.62] | 1.09 [1.00 .. 1.33] |
| same center | clang 22.1 | float | 1.33 [0.84 .. 2.44] | 1.22 [0.99 .. 1.69] | 1.09 [0.93 .. 1.27] |

  * **Different centers:** faster at nprim = 10 in every case (96 of 96 cases of pairs x compilers x
    precisions, 1.02–2.94x), by doing fewer operations ('sep': 0.29–0.73x the round 4 operations).
    At nprim = 2 about even (faster in 57 of 96 cases). At nprim = 1 slower in 94 of 96 cases
    (0.4–1.2x).
  * **Same center:** faster in 75 / 73 / 75 of the 96 cases at nprim = 1 / 2 / 10, by 1.0–1.5x in the
    geometric mean (G|G, double: 1.44 / 1.35 / 1.19 with GCC, 1.71 / 1.55 / 1.33 with clang).
* **Why the gains are modest** (section 6.6): the pure basis saves stores (1.2–2.8x fewer outputs per
  grid point) but adds a dense transform per grid point inside the kernel (projection and
  back-rotation; G|G: about half of the fused body). On Zen 5 the round 4 kernels are not limited by
  their stores: at nprim = 1 the different-center kernels run at 44–74% of FMA peak. So the saved
  stores gain little, and the added arithmetic costs more than its count: up to 28% more operations at
  a lower IPC (G|G: 1.64 instead of 2.22 instructions per cycle), because the fused bodies spill
  1.7–7x more vector registers. Where the PURE kernels win, they win by doing fewer operations (the
  `'sep'` per-primitive body at nprim >= 2), not by storing less.
* **Memory-bound kernels and % of peak (the question of this round):** the low-% kernels of round 4
  were the large same-center kernels with 128-point batches (7–35% of FMA peak). That was mostly an
  effect of the batch size. At one grid point such a kernel writes one cache line of each of its
  60–225 output arrays, and with a stride of 1 KB (double) these lines fall into only 4 of the 64 L1
  sets. With 192-point batches (8 sets) the same Cartesian kernels are 1.4x faster in the geometric
  mean (double; G|G 2.7x), and those with 60 or more outputs reach 23–51% of peak at nprim = 1
  instead of 9–35%. The PURE kernels write 1.7–2.8x fewer output arrays, so for these pairs they were
  1.5–3.9x faster at 128 points (double, nprim = 1), but are 0.8–1.7x (GCC) and 1.3–2.4x (clang)
  faster at 192 points.
  The remaining low-% cases (same center at nprim = 10: 11–20% for both kinds) do little arithmetic
  per primitive and are limited by reading the per-primitive inputs, not by storing the integrals.
* **Grid batch size** (section 6.7): 120-point batches help double (0.87x the time of 128-point
  batches, geometric mean over all kernels, GCC) but hurt float (1.12x): 120 floats are 7.5 cache
  lines and 7.5 vectors of 16, so half of the arrays start mid-line, every loop has a remainder, and
  the tiled kernels recompute part of their last tile. A scan of 17 sizes from 64 to 448 points (GCC;
  5 sizes with clang) gives two rules: avoid sizes whose stride maps the lines of one grid point to few
  L1 sets (powers of two: 128 → 4 sets in double, 256 → 2), and use a multiple of 64 points (whole
  vectors in both precisions, whole tiles). 192 = 3 x 64 satisfies both. Over all kernels it is the
  best size or within 1.2% of it in both precisions with both compilers: 0.86x (double) and 0.98x
  (float) the time of 128 with GCC, 0.87x and 0.99x with clang. It is not the best size for every
  kernel: small same-center kernels whose call fits in the 48 KB L1 at 128 points but not at 192 are
  1.15–1.8x slower with 192 (their outputs no longer stay in L1 between calls). 64-point batches, or
  128-point batches with a padded stride of 192, would serve both kinds (section 6.7).
* **Choosing per case:** with the faster of the PURE and the Cartesian kernel per (pair, nprim), as
  the host already chooses between VRR and HRR kernels (speedup over round 4, 192-point batches):

| kernels | compiler | precision | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 1.00 | 1.09 | 1.71 |
| different centers | GCC 15.2 | float | 1.01 | 1.07 | 1.71 |
| different centers | clang 22.1 | double | 1.00 | 1.23 | 1.79 |
| different centers | clang 22.1 | float | 1.00 | 1.17 | 1.81 |
| same center | GCC 15.2 | double | 1.28 | 1.13 | 1.04 |
| same center | GCC 15.2 | float | 1.18 | 1.14 | 1.11 |
| same center | clang 22.1 | double | 1.51 | 1.26 | 1.09 |
| same center | clang 22.1 | float | 1.36 | 1.22 | 1.10 |

* **All rounds with 192-point batches** (section 6.10; 80 Cartesian kernels, LA >= LB): the round 4
  (= round 5 Cartesian) kernels are 1.75 / 2.10 / 3.08x faster than the original ones (GCC, double,
  nprim = 1 / 2 / 10; clang 1.79 / 2.20 / 3.34x), about as with 128-point batches (1.65 / 1.99 /
  3.12x). The tiles of round 2 still pay (without them 1.10 / 1.34 / 2.13x the time).
* **The original kernels vs round 5** (section 6.11; per pair: the faster original kernel against the
  fastest round 5 kernel, PURE, VRR or HRR; geometric means over the 24 pairs): with the original
  kernels at 128 points (the starting point of the work) and at 192 points (the kernels alone), both
  against round 5 at 192 points. The original kernels themselves are 1.11–1.22x faster with 192 points
  in double and unchanged in float (geometric means).

| kernels | compiler | precision | over the original at 128 points: nprim = 1 / 2 / 10 | over the original at 192 points: nprim = 1 / 2 / 10 |
| --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 2.16 / 2.14 / 3.24 | 1.95 / 1.94 / 2.99 |
| different centers | GCC 15.2 | float | 1.95 / 1.97 / 2.95 | 1.94 / 1.93 / 2.95 |
| different centers | clang 22.1 | double | 2.26 / 2.57 / 3.75 | 2.07 / 2.41 / 3.52 |
| different centers | clang 22.1 | float | 2.11 / 2.36 / 3.62 | 2.12 / 2.36 / 3.69 |
| same center | GCC 15.2 | double | 1.99 / 2.38 / 3.78 | 1.48 / 1.92 / 3.40 |
| same center | GCC 15.2 | float | 1.39 / 1.99 / 3.48 | 1.34 / 1.94 / 3.65 |
| same center | clang 22.1 | double | 2.51 / 2.89 / 4.39 | 1.81 / 2.31 / 4.03 |
| same center | clang 22.1 | float | 1.65 / 2.37 / 4.15 | 1.59 / 2.29 / 4.32 |

* **Operations** (section 5): different centers, PURE / Cartesian: 0.96–1.28 / 0.57–1.76 / 0.29–0.73 (nprim = 1 /
  2 / 10); same center: 0.41–2.06 / 0.65–1.95 / 0.75–1.62. Outputs per grid point 1.2–2.8x fewer; accumulated values
  per primitive (tiled) up to 1.8x fewer than the round 4 HRR kernels.
* **Exact and accurate:** every construction (every pair with LA + LB <= 8 in both orders, SP / SPD,
  every frame, method and same-center form) agrees with the OS recurrence followed by the exact
  transform in 50-digit arithmetic (worst relative difference 2e-48); `regress.py` passes all 2,132
  checks with GCC and clang; every generated kernel compiles with `-Wall -Wextra -Werror`. Measured
  accuracy is that of the Cartesian kernel followed by an exact transform, within a few x (section 6.8).
* **Cost** (section 6.9): generation 0.2–4.8 s per PURE kernel (G|G), 63 s for all 48 (the round 4 VRR and HRR kernels of the same pairs: 85 s); compile GCC 0.2–35 s per kernel (G|G; its VRR kernel 18 s), 180 s for all 48 (VRR + HRR: 172 s); clang 0.1–2.7 s, 29 s for all 48 (VRR + HRR: 42 s).
* **Recommendations** (section 7): add the PURE kernels as a third candidate of the host's per-case
  choice (on this machine: PURE for every pair at nprim >= 10 and for most from D|D up at nprim = 2;
  same center for most pairs at every nprim; Cartesian different-center kernels at nprim = 1); avoid
  power-of-two strides and keep a call's arrays within L1 where possible: 192-point batches are best on
  average, 64-point batches or 128-point batches with a padded stride of 192 may be better for a host
  (to be measured there); next, move the back-rotation into the host's contraction (local-frame outputs), which
  removes the extra work that makes the PURE kernels slower at nprim = 1.

## 2. Review of the prototype

**What it was.** `pure/round5-files.zip` holds `pure.py` (the scheme), `solidharm.py` (harmonics,
cheap bases, Gaunt coefficients), `exprdag.py` and `pure_cgen.py` (a SymPy-free expression DAG and C++
writer; SymPy could not be installed in that session), `rrbase.py` (the round 3 / 4 kernels rebuilt on
that DAG as baselines), `bench/pure_bench.py` and `bench/ROUND5_REPORT.md`. Its report measured on a
2-vCPU Intel Xeon (Emerald Rapids) VM, GCC 13 and clang 18: 1.28x over the rebuilt round 4 kernels at
nprim = 1 (different centers, double, 128-point batches), 1.39x at nprim = 10, and 1.73x for same
center at nprim = 1, with large spreads between layouts.

**Correctness.** I re-derived every step:

* *Different centers.* With Q the rotation of the pair frame (AB along z in `'zy'`), the OS
  recurrence on A is covariant under rotations of (P - A, P - B, P - G) with the Boys values and
  1/(2p) unchanged, so the frame's base integrals [e|0]' are the integrals of the rotated monomials.
  P - A = -(b/p) AB is parallel to AB for every primitive (a physical fact the kernels assume, as round
  3's same-center kernels assume a shared P - G). The HRR (a|b+1_i)' = (a+1_i|b)' + AB'_i (a|b)' is a
  polynomial identity; along axes with AB'_i = 0 it is a relabeling. Projecting each shell onto any
  basis h of its harmonic space is valid, because the back-rotation W = D_z(phi) D_y(theta) T_h^-1
  absorbs the change of basis T_h.
* *Same center.* (la ma|lb mb) = (-1)^D sum_{L,M} G^{LM}_{ma mb} S_LM(P - G) rho_L follows from round
  3's Laplacian form [f] = sum_i (Lap^i f)(u) A_i / i!, the real Gaunt (Fischer) decomposition
  S_la S_lb = sum G r^(D-L) S_LM and Lap^i (r^(2k) S_L) = prod_{j<i} 2(k-j)(2(k-j)+2L+1) r^(2(k-i)) S_L.
* *Its own checks* (`python pure.py 5`, run from the zip): worst relative error 8.6e-15 for every
  frame and pair up to L = 5. The rotation coefficients B(theta), computed by a numerical inverse,
  already lose accuracy with l (4e-13 at l = 5).
* *Convention.* Q-Chem's purecart matrices (rows m = -l..l, columns in the kernels' Cartesian order,
  acting on individually normalized Cartesians) are the Racah S_lm on the kernels' monomials times
  N_c / N_(x^l): e.g. d, m = -2: 1 x xy_norm = sqrt(3) xy; f, m = 0: 0.6708 = 1.5 / sqrt(5).
  `python pure.py` checks both CSV files to 2e-16. The x^l normalization is applied by the host anyway.

**Gaps and issues** (all addressed in the port): no multishells and no LA < LB; rotation and Gaunt
coefficients computed numerically (least squares / inverse); baselines rebuilt on its own DAG rather
than the generator's kernels; frames chosen from first timing runs on the Xeon; the per-primitive
G' - P' recomputed for every primitive (13 operations in `'zy'`); a same-center finish with more
operations than needed (G|G 855 vs 656 here); unused code (`solidharm._nullspace_exact`). The
prototype's files are not added to the repository; their content is ported into `pure.py` and
`codegen.py`.

**On Zen 5 its structures are slower than reported on the Xeon.** The variant `pure_r5` (methods
`'hgp'` and `'path'`, every frame, i.e. the prototype's candidates, built by this round's generator)
gives 0.80 / 0.90 / 1.17 with GCC and 0.78 / 1.00 / 1.22 with clang (nprim = 1 / 2 / 10, double, 128-point batches). The Xeon's gains at nprim = 1 came largely from the
store side (a VM with 2 vCPUs and its own cache behavior); on Zen 5 the Cartesian kernels at
nprim = 1 run at 39–75% of FMA peak and are not limited by their stores.

## 3. The scheme as implemented

### 3.1 Conventions and inputs

Inputs as for the VRR kernels (per primitive and grid point the scaled Boys values and P - G; per
primitive p and P - A; per call AB and, for multishells, the contraction ratios). Outputs:
(2la+1)(2lb+1) per (la, lb) block, Racah-normalized real solid harmonics S_lm (Helgaker, Jorgensen &
Olsen, Eqs. 6.4.47–52) with m = -l..l, p shells as x, y, z; blocks in the VRR kernels' order
(iLA, ma, iLB, mb). `pure.solid_harmonic` builds S_lm = N_lm P_lm exactly (N_lm a square root of a
rational, P_lm rational).

### 3.2 Pair frames and primitive-invariant coordinates

With rho = (ABx² + ABy²)^1/2, cos phi = ABx / rho, sin phi = ABy / rho, cos theta = ABz / |AB|,
sin theta = rho / |AB| (per call, in double):

* frame `'zy'`: Q = Ry(-theta) Rz(-phi), rows e1 = (cθ cφ, cθ sφ, -sθ), e2 = (-sφ, cφ, 0),
  e3 = n = AB / |AB|; AB' = (0, 0, |AB|), PA' = (0, 0, n.PA);
* frame `'z'`: Q = Rz(-phi); AB' = (rho, 0, ABz), PA' = (cφ PAx + sφ PAy, 0, PAz);
* frame `'orig'`: Q = 1.

The OS recurrence needs t = G' - P' = -Q (P - G) per primitive and grid point. Since P_p - P_0 is
parallel to AB for every primitive p, the components of t across AB are the same for every primitive,
and the component along AB shifts by a per-primitive scalar: in `'zy'`

    t_x,p = t_x,0,   t_y,p = t_y,0,   t_z,p = t_z,0 - (n.PA_p - n.PA_0).

The tiled kernels therefore compute t of primitive 0 once per tile (13 operations, the `_coords`
body) and per primitive only the shift (1 operation instead of 13; frame `'z'`: 2 instead of 7), and
read P - G of primitive 0 only. The fused body (one primitive) computes t directly.

### 3.3 Per-primitive structures

* **`'hgp'`** (the prototype's): the OS recurrence on A in the frame up to the base integrals [e|0]'
  (LA <= |e| <= LA+LB). Along an axis with PA'_i = 0 a step has one product less and does not need
  [e]^(m). The axis of each step is chosen by cost (six tie-breaking heuristics are tried, the cheapest
  kept), and the differences [e]^(m) - [e]^(m+1) are shared nodes.
* **`'path'`**: the stored round 4 VRR plan (`paths/VRR_<A>_<B>.json`) with its symbols replaced by
  the frame's (zero components drop out); accumulates the Cartesian (a|b)'.
* **`'sep'`** (new, frame `'zy'`): the transverse separation. With PA' = (0, 0, a), t = G' - P' and
  delta = 1/(4p), for every exponent triple e = (ex, ey, ez):

      [e]^(0) = sum_{j1, j2} X_{ex,j1}(tx) X_{ey,j2}(ty) delta^J Z^(ex+ey-2J)_J(ez),   J = j1 + j2,
      Z^(n)_J(ez) = sum_{l=0..J} C(J, l) (-1)^l W^(n+l)(ez),
      W^(n)(ez) = [0, 0, ez]^(n)  (the one-dimensional OS recurrence along z),
      X_{n,j}(w) = n! / ((n-2j)! j!) w^(n-2j).

  *Derivation.* In the moment representation of the OS integrals (the summary document of rounds
  1–4, section 3.3), [e]^(m) = L[ τ^m prod_i E_i[(X + PA'_i)^(e_i)] ] with L[τ^n] = F_n (the scaled
  Boys values; τ is the Boys integration variable) and, for fixed τ, independent Gaussian moments with
  means τ t_i (t_i the components of G' - P') and variance (1 - τ)/(2p). For x and y,
  PA'_x = PA'_y = 0, and the moments of a Gaussian are E[X^n] = sum_j n! / ((n-2j)! j! 2^j) v^j mu^(n-2j);
  with mu = τ tx, v = (1 - τ)/(2p) this is sum_j X_{n,j}(tx) delta^j (1 - τ)^j τ^(n-2j). Multiplying the
  x and y factors and applying L with (1 - τ)^J τ^s = sum_l C(J, l) (-1)^l τ^(s+l) gives the formula,
  where the remaining z factor is exactly the one-dimensional OS integral W^(n)(ez). (Checked numerically to 1e-15 against the OS
  recurrence for every e with |e| <= 8, then exactly in the generated DAGs, section 4.3.)

  *Algorithm.* tx and ty do not depend on the primitive (3.2), so per primitive only the
  one-dimensional triangle W^(n)(ez) (ez <= LA+LB, n <= LA+LB-ez), the differences
  Z^(n)_J = Z^(n)_(J-1) - Z^(n+1)_(J-1) and the products delta^J Z are computed and accumulated: the
  quantities A_(n,J,ez) with LA <= n + 2J + ez <= LA+LB (G|G: 82 instead of 145 base integrals).
  The 1-D step W^(n)(ez+1) = a W^(n)(ez) + t_z W^(n+1)(ez) + ez tpi Z^(n)_1(ez-1) reuses the difference
  that is also an accumulated quantity. After the contraction (3.4) the z-HRR acts on the accumulated
  families (the HRR along z does not change ex + ey) and the transverse factors are applied as nested
  sums. Per primitive (G|G) this needs 262 operations and 82 accumulated values (raw DAG counts; 271 after CSE in the kernel), against 1002 and 145 for `'hgp'` in the same frame.

### 3.4 After the contraction

* **HRR.** `'hgp'`: (a|b)' by the HRR in the frame (`'zy'`: along z only, the x and y steps are
  relabelings; three axis heuristics tried). `'sep'`: H_(n,J)(az, bz+1) = H_(n,J)(az+1, bz) + |AB|
  H_(n,J)(az, bz) on each accumulated family (n, J), then
  (a|b)' = sum_{j1} X_{sx,j1}(tx) sum_{j2} X_{sy,j2}(ty) H_(sx+sy-2J, J)(az, bz) with sx = ax + bx,
  sy = ay + by, as nested partial sums (both orders tried); coefficient-power products are shared nodes.
* **Projection** onto a basis of each shell's harmonic space: frame `'zy'` the cheap bases of the
  prototype (harmonic polynomials with 1–3 terms and definite parity in x, y, z, integer coefficients;
  `pure.cheap_basis`, exact), `'z'` the S_lm scaled to integer coefficients, `'orig'` the S_lm
  (irrational coefficients grouped by absolute value). Shell B first or shell A first, whichever is
  cheaper.
* **Back-rotation** S_lm(r) = sum_k W_mk h_k(Q r): `'zy'`: W = D_z(phi) B(theta) with
  B(theta) = D_y(theta) T_h^-1, block-diagonal by y parity; its entries are exact polynomials in
  cos theta, sin theta (`pure.rb_polys`, from S_lm(Ry(theta) v) expressed in the h basis), evaluated in
  double per call; entries that do not depend on theta are folded in as numbers. D_z(phi):
  S_l,|m| = cos(mφ) u_|m| - sin(mφ) u_-|m|, S_l,-|m| = sin(mφ) u_|m| + cos(mφ) u_-|m|. `'z'`:
  W = D_z(phi) Lambda^-1.
* **Joint phi rotation** (new, optional per kernel by operation count): for |ma| = a > 0, |mb| = b > 0
  the 2x2 block V of (B_A Y B_B^T) is rotated on both sides, R(aφ) V R(bφ)^T. Writing V = M1 + M2 with
  M1 = [[A, B], [-B, A]] (A = (p+t)/2, B = (q-r)/2) and M2 = [[C, E], [E, -C]] (C = (p-t)/2,
  E = (q+r)/2), M1 commutes with rotations and M2 R(-β) = R(β) M2, so
  R(α) V R(-β) = R(α-β) M1 + R(α+β) M2: 20 operations per block instead of 24 (with cos, sin of
  (a ± b)φ / 2 per call).

### 3.5 Same center

Per primitive round 3's accumulators A_i (`shg.prim_targets`, with the contraction ratios). Per grid
point one of two forms, whichever has fewer operations after CSE:

* **Gaunt form:** (la ma|lb mb) = sum_{L,M} (G^{LM}_{ma mb} sigma_LM) Q_LM(u) rho_L with
  rho_L = sum_i c_{k,L,i} / i! s^(k-i) A_i (k = (la+lb-L)/2, s = u.u) and the exact real Gaunt
  coefficients (`pure.gaunt`: rational elimination per parity class). The solid harmonics are
  evaluated as monic polynomials Q_LM = S_LM / sigma_LM with Q_(l+1,m) = z Q_lm - beta_lm r² Q_(l-1,m),
  Q_(l+1,±(l+1)) = x Q_ll ∓ y Q_(l,-l) (one multiplication less per harmonic than the Racah
  recurrence; sigma folded into the Gaunt coefficients). Symmetric outputs (la = lb) are computed once.
* **Projection form:** round 3's Cartesian finish (`shg.finish_dag`) followed by the projection onto
  the S_lm. Chosen for P|P, D|P and F|P; the Gaunt form for every other pair.

### 3.6 Choice of structure

`method` (`'auto'`, `'hgp'`, `'sep'`, `'path'` or a comma list) and `frame` (`'auto'`, `'ops'`,
`'orig'`, `'z'`, `'zy'`). Every (frame, method) candidate is built with its cheapest variants (raw DAG
operation counts: post-contraction variants first, then the OS axis heuristics). The fused body takes
the candidate with the fewest operations; the tiled bodies the candidate with the smallest worst ratio
to the best over nprim = 2, 4, 10, 30 (round 4's rule for HRR kernels), counting
n·(per primitive) + (n-1)·(accumulated values) + (after the contraction, with the tile's coords).
`frame='auto'` restricts the tiled candidates to frame `'zy'` (measured, section 6.4); `frame='ops'`
lets the operation count choose every frame for both bodies.

## 4. Implementation and verification

### 4.1 Files

| file | change |
| --- | --- |
| `pure.py` | new: harmonics, cheap bases, B(theta) polynomials, Gaunt coefficients (all exact); frames; the per-primitive structures `'hgp'`, `'sep'`, `'path'`; HRR, transverse sums, projection, back-rotation, joint rotation; same-center forms; candidate selection; per-call setup C++; `python pure.py [--check]` |
| `codegen.py` | new `generate_pure` and `pure_kernel_exprs` (reusing `dag_cse`, `count_ops`, `schedule`, `resolve_store_order`, `write_tile_struct`); `prototypes()` takes `pure` |
| `codestrings.py` | `pure` flag for the `integrals` comment |
| `main.py`, `README.md` | examples and documentation of `generate_pure` |
| `bench/common.py` | PURE kind, `pure_transform_cpp` (exact transform), `make_consistent_inputs`; `GENERATOR_FILES` now includes `pathsearch.py` and `pure.py` (cache keys of `sweep.py`) |
| `bench/sweep.py` | PURE kind: its binaries also time the Cartesian VRR / HRR kernels of `--cart-variants` on the same pair, interleaved; accuracy against the exact transform of the long double reference; variants `pure`, `pure_ops`, `pure_r5`, `pure_hgp`, `pure_sep`, `pure_orig`, `pure_z`, `pure_zy`; variant `ng3` (round 3 as committed); options `--cart-variants`, `--suffix`; default batch size 192 points (`--gb 192 --points 128064`; was 128 and 128,000) |
| `bench/pure_summarize.py` | new: speedups over the faster Cartesian kernel, per-pair tables, % of FMA peak, accuracy |
| `bench/opcount.py` | `--pure` (with `--json`, `--frame`, `--method`) |
| `bench/regress.py` | 23 PURE kernels x 11 settings x float / double x nprim 1, 3 against the long double VRR kernel + exact transform; one translation unit per variant, compiled in parallel (5 minutes instead of over 20) |
| `bench/results/zen5/round5/` | raw timings (`sweep_gb192_*`: 192-point batches, `sweep_gb128_*`: the same binaries at 128 points; `all_rounds/`: every round's Cartesian kernels at both sizes, with the full `summarize.py --detail` output; `sweep_diff_*`, `sweep_same_*`, `sweep_variants_*`, `sweep_diff_run2_*`: 128-point batches; `sweep_gb120_gcc`), the batch-size scan (`gbscan/`, with `analyze.py`), the diagnosis of section 6.6 (`why/`: counter program and output, static loop profile, setup cost, tile budget test), op counts, exact-check output, generation / compile cost |

### 4.2 Generated kernels

```c++
template <typename T>
void PURE_G_G(T* integrals, const T* v_scaled_boys, const T* v_p, const T* v_PGx, const T* v_PGy,
              const T* v_PGz, const T* v_PAx, const T* v_PAy, const T* v_PAz, T ABx, T ABy, T ABz,
              int nprim, int gb_size);                          // + v_ratios for multishells
```

`integrals[k*gb_size + g]`, k over (iLA, ma, iLB, mb). Inside: `_frame` (per-call scalars) and
`_setup` (computes them from AB in double), `_coords` (G' - P' of primitive 0 for a tile), `_prim<T,
ACCUMULATE>` (per primitive into the tile), `_fin<T, NB>` (after the contraction, per tile), `_one<T,
NB>` (one primitive, straight into the integrals), `_tiled` (tile loop; the last tile overlaps, padded
inputs for batches below one tile), and the public function (nprim == 1: `_one`; otherwise `_tiled`).
The macros `SNK_TILE_BYTES` and `SNK_TILE_MAX` work as for the other kernels; `tile_bytes` is required.
The files include no headers (`SNK_SQRT` maps to `__builtin_sqrt`, or `std::sqrt` from `<cmath>` on
other compilers), so they can be included inside a namespace like the Cartesian kernels.
Different-center kernels assume P - A parallel to AB and derive P - G of every primitive from
primitive 0's; same-center kernels read P - G of primitive 0 (as round 3's).

### 4.3 Verification

* **Exact:** `python pure.py --check` evaluates every candidate (frames `'orig'`, `'z'`, `'zy'`;
  methods `'hgp'`, `'sep'`, `'path'`; same-center forms `'gaunt'` and `'proj'`) for every pair with
  LA + LB <= 8 in both orders and SP|SP, SPD|P, P|SPD, SPD|SP, SPD|SPD, fused (one primitive) and
  tiled (three primitives with contraction ratios), against the two-center OS recurrence followed by
  the exact transform, all in 50-digit arithmetic with random physical geometry: worst relative
  difference 2.2e-48 (`bench/results/zen5/round5/pure_check.txt`). Degenerate orientations (AB along
  ±z, along x or y, nearly along z, |AB| = 1e-6) agree to 1e-50.
* **C++:** `regress.py`: 2,132 checks (the 1,120 Cartesian checks of round 4 and 1,012 PURE checks)
  pass with GCC and clang (PURE: double <= 2e-15, float <= 1.3e-6 relative to the largest integral).
  All 240 PURE sources of the timing runs compile with `-Wall -Wextra -Werror` (GCC and clang).
* **Unchanged Cartesian kernels:** all 162 VRR / HRR kernels (LA + LB <= 8, both centers, SP / SPD
  multishells) are byte-identical to round 4's.
* Bugs found by these checks during the round: irrational coefficients treated as symbols, the same
  HRR intermediates shared between multishell blocks with different ratios (tiled kernels only), a
  standard header included inside a namespace.

## 5. Operation counts

Per grid point with the generator's cost model (`codegen.count_ops`: an FMA counts two). Cartesian:
the cheaper of the round 4 VRR and HRR kernels at each nprim (accumulations included; same center:
round 3's `'shg'`, and the recurrence for one primitive). PURE: the default kernel; one primitive =
the fused body; nprim = n: n·(per primitive) + (n-1)·(accumulated values) + (after the contraction,
including the tile's coords). `bench/opcount.py --pure` (`bench/results/zen5/round5/opcounts.*`).

| pair | outputs, Cartesian / pure | Cartesian, nprim = 1 / 2 / 10 | PURE, nprim = 1 / 2 / 10 | ratio | PURE tiles: per primitive + accumulated + after the contraction | structures (one primitive; tiles) | PURE with frames by op count (`'ops'`), nprim = 1 / 2 / 10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 3 / 3 | 9 / 21 / 117 | 9 / 37 / 85 | 1.00 / 1.76 / 0.73 | 4 + 2 + 27 | orig/hgp; zy/sep | 9 / 21 / 117 |
| D\|S | 6 / 5 | 41 / 88 / 464 | 49 / 89 / 233 | 1.20 / 1.01 / 0.50 | 14 + 4 + 57 | orig/hgp; zy/sep | 49 / 89 / 233 |
| P\|P | 9 / 9 | 50 / 103 / 503 | 50 / 126 / 286 | 1.00 / 1.22 / 0.57 | 14 + 6 + 92 | orig/path; zy/sep | 50 / 126 / 286 |
| F\|S | 10 / 7 | 100 / 210 / 1090 | 120 / 177 / 465 | 1.20 / 0.84 / 0.43 | 30 + 6 + 111 | orig/hgp; zy/sep | 120 / 177 / 465 |
| D\|P | 18 / 15 | 136 / 258 / 1234 | 160 / 279 / 607 | 1.18 / 1.08 / 0.49 | 31 + 10 + 207 | orig/path; zy/sep | 160 / 279 / 607 |
| G\|S | 15 / 9 | 192 / 399 / 2055 | 229 / 307 / 811 | 1.19 / 0.77 / 0.39 | 54 + 9 + 190 | z/hgp; zy/sep | 229 / 307 / 811 |
| F\|P | 30 / 21 | 264 / 499 / 2379 | 324 / 510 / 1078 | 1.23 / 1.02 / 0.45 | 56 + 15 + 383 | orig/path; zy/sep | 324 / 510 / 1078 |
| D\|D | 36 / 25 | 354 / 607 / 2583 | 442 / 583 / 1191 | 1.25 / 0.96 / 0.46 | 57 + 19 + 450 | orig/path; zy/sep | 442 / 583 / 1191 |
| H\|S | 21 / 11 | 344 / 709 / 3629 | 381 / 479 / 1247 | 1.11 / 0.68 / 0.34 | 84 + 12 + 299 | z/hgp; zy/sep | 381 / 479 / 1247 |
| G\|P | 45 / 27 | 453 / 858 / 4098 | 561 / 827 / 1707 | 1.24 / 0.96 / 0.42 | 89 + 21 + 628 | orig/path; zy/sep | 561 / 827 / 1707 |
| F\|D | 60 / 35 | 624 / 1062 / 4526 | 777 / 999 / 1943 | 1.25 / 0.94 / 0.43 | 91 + 27 + 790 | z/hgp; zy/sep | 777 / 999 / 1943 |
| I\|S | 28 / 13 | 558 / 1144 / 5832 | 576 / 708 / 1852 | 1.03 / 0.62 / 0.32 | 127 + 16 + 438 | zy/sep; zy/sep | 576 / 708 / 1852 |
| H\|P | 63 / 33 | 734 / 1397 / 6701 | 932 / 1238 / 2534 | 1.27 / 0.89 / 0.38 | 134 + 28 + 942 | z/hgp; zy/sep | 932 / 1238 / 2534 |
| G\|D | 90 / 45 | 998 / 1696 / 7256 | 1208 / 1563 / 2963 | 1.21 / 0.92 / 0.41 | 138 + 37 + 1250 | z/hgp; zy/sep | 1208 / 1563 / 2963 |
| F\|F | 100 / 49 | 1243 / 1976 / 7768 | 1432 / 1700 / 3164 | 1.15 / 0.86 / 0.41 | 140 + 43 + 1377 | z/hgp; zy/sep | 1432 / 1700 / 3164 |
| J\|S | 36 / 15 | 801 / 1638 / 8334 | 822 / 1000 / 2568 | 1.03 / 0.61 / 0.31 | 176 + 20 + 628 | zy/sep; zy/sep | 822 / 1000 / 2568 |
| I\|P | 84 / 39 | 1081 / 2060 / 9892 | 1382 / 1751 / 3543 | 1.28 / 0.85 / 0.36 | 188 + 36 + 1339 | z/hgp; zy/sep | 1382 / 1751 / 3543 |
| H\|D | 126 / 55 | 1475 / 2525 / 10925 | 1810 / 2280 / 4216 | 1.23 / 0.90 / 0.39 | 194 + 48 + 1844 | z/hgp; zy/sep | 1810 / 2280 / 4216 |
| G\|F | 150 / 63 | 1872 / 2966 / 11710 | 2167 / 2588 / 4628 | 1.16 / 0.87 / 0.40 | 198 + 57 + 2135 | z/hgp; zy/sep | 2167 / 2588 / 4628 |
| K\|S | 45 / 17 | 1160 / 2365 / 12005 | 1113 / 1342 / 3438 | 0.96 / 0.57 / 0.29 | 237 + 25 + 843 | zy/sep; zy/sep | 1113 / 1342 / 3438 |
| J\|P | 108 / 45 | 1502 / 2875 / 13859 | 1908 / 2412 / 4788 | 1.27 / 0.84 / 0.35 | 252 + 45 + 1863 | z/path; zy/sep | 1908 / 2412 / 4788 |
| I\|D | 168 / 65 | 2077 / 3597 / 15701 | 2561 / 3156 / 5732 | 1.23 / 0.88 / 0.37 | 261 + 61 + 2573 | z/hgp; zy/sep | 2561 / 3156 / 5732 |
| H\|F | 210 / 77 | 2663 / 4264 / 16960 | 3127 / 3686 / 6406 | 1.17 / 0.86 / 0.38 | 267 + 73 + 3079 | z/hgp; zy/sep | 3127 / 3686 / 6406 |
| G\|G | 225 / 81 | 3186 / 4813 / 17749 | 3553 / 3915 / 6739 | 1.12 / 0.81 / 0.38 | 271 + 82 + 3291 | zy/hgp; zy/sep | 3553 / 3915 / 6739 |
| P\|S same | 3 / 3 | 6 / 6 / 22 | 4 / 6 / 22 | 0.67 / 1.00 / 1.00 | 1 + 1 + 3 | -/gaunt; -/gaunt | 4 / 6 / 22 |
| D\|S same | 6 / 5 | 16 / 21 / 53 | 22 / 28 / 60 | 1.38 / 1.33 / 1.13 | 2 + 2 + 22 | -/gaunt; -/gaunt | 22 / 28 / 60 |
| P\|P same | 9 / 9 | 16 / 21 / 53 | 18 / 21 / 53 | 1.12 / 1.00 / 1.00 | 2 + 2 + 15 | -/proj; -/proj | 18 / 21 / 53 |
| F\|S same | 10 / 7 | 37 / 46 / 86 | 47 / 54 / 94 | 1.27 / 1.17 / 1.09 | 3 + 2 + 46 | -/gaunt; -/gaunt | 47 / 54 / 94 |
| D\|P same | 18 / 15 | 37 / 46 / 86 | 67 / 68 / 108 | 1.81 / 1.48 / 1.26 | 3 + 2 + 60 | -/proj; -/proj | 67 / 68 / 108 |
| G\|S same | 15 / 9 | 70 / 90 / 162 | 78 / 93 / 165 | 1.11 / 1.03 / 1.02 | 6 + 3 + 78 | -/gaunt; -/gaunt | 78 / 93 / 165 |
| F\|P same | 30 / 21 | 70 / 90 / 162 | 141 / 145 / 217 | 2.01 / 1.61 / 1.34 | 6 + 3 + 130 | -/proj; -/proj | 141 / 145 / 217 |
| D\|D same | 36 / 25 | 70 / 90 / 162 | 143 / 153 / 225 | 2.04 / 1.70 / 1.39 | 6 + 3 + 138 | -/gaunt; -/gaunt | 143 / 153 / 225 |
| H\|S same | 21 / 11 | 136 / 148 / 228 | 119 / 135 / 215 | 0.88 / 0.91 / 0.94 | 7 + 3 + 118 | -/gaunt; -/gaunt | 119 / 135 / 215 |
| G\|P same | 45 / 27 | 136 / 148 / 228 | 210 / 224 / 304 | 1.54 / 1.51 / 1.33 | 7 + 3 + 207 | -/gaunt; -/gaunt | 210 / 224 / 304 |
| F\|D same | 60 / 35 | 136 / 148 / 228 | 280 / 289 / 369 | 2.06 / 1.95 / 1.62 | 7 + 3 + 272 | -/gaunt; -/gaunt | 280 / 289 / 369 |
| I\|S same | 28 / 13 | 274 / 239 / 367 | 166 / 194 / 322 | 0.61 / 0.81 / 0.88 | 12 + 4 + 166 | -/gaunt; -/gaunt | 166 / 194 / 322 |
| H\|P same | 63 / 33 | 274 / 239 / 367 | 285 / 312 / 440 | 1.04 / 1.31 / 1.20 | 12 + 4 + 284 | -/gaunt; -/gaunt | 285 / 312 / 440 |
| G\|D same | 90 / 45 | 274 / 239 / 367 | 404 / 428 / 556 | 1.47 / 1.79 / 1.51 | 12 + 4 + 400 | -/gaunt; -/gaunt | 404 / 428 / 556 |
| F\|F same | 100 / 49 | 274 / 239 / 367 | 347 / 369 / 497 | 1.27 / 1.54 / 1.35 | 12 + 4 + 341 | -/gaunt; -/gaunt | 347 / 369 / 497 |
| J\|S same | 36 / 15 | 459 / 350 / 486 | 223 / 252 / 388 | 0.49 / 0.72 / 0.80 | 13 + 4 + 222 | -/gaunt; -/gaunt | 223 / 252 / 388 |
| I\|P same | 84 / 39 | 459 / 350 / 486 | 366 / 393 / 529 | 0.80 / 1.12 / 1.09 | 13 + 4 + 363 | -/gaunt; -/gaunt | 366 / 393 / 529 |
| H\|D same | 126 / 55 | 459 / 350 / 486 | 532 / 550 / 686 | 1.16 / 1.57 / 1.41 | 13 + 4 + 520 | -/gaunt; -/gaunt | 532 / 550 / 686 |
| G\|F same | 150 / 63 | 459 / 350 / 486 | 644 / 652 / 788 | 1.40 / 1.86 / 1.62 | 13 + 4 + 622 | -/gaunt; -/gaunt | 644 / 652 / 788 |
| K\|S same | 45 / 17 | 699 / 510 / 710 | 286 / 331 / 531 | 0.41 / 0.65 / 0.75 | 20 + 5 + 286 | -/gaunt; -/gaunt | 286 / 331 / 531 |
| J\|P same | 108 / 45 | 805 / 510 / 710 | 452 / 496 / 696 | 0.56 / 0.97 / 0.98 | 20 + 5 + 451 | -/gaunt; -/gaunt | 452 / 496 / 696 |
| I\|D same | 168 / 65 | 805 / 510 / 710 | 673 / 710 / 910 | 0.84 / 1.39 / 1.28 | 20 + 5 + 665 | -/gaunt; -/gaunt | 673 / 710 / 910 |
| H\|F same | 210 / 77 | 805 / 510 / 710 | 812 / 847 / 1047 | 1.01 / 1.66 / 1.47 | 20 + 5 + 802 | -/gaunt; -/gaunt | 812 / 847 / 1047 |
| G\|G same | 225 / 81 | 805 / 510 / 710 | 674 / 701 / 901 | 0.84 / 1.37 / 1.27 | 20 + 5 + 656 | -/gaunt; -/gaunt | 674 / 701 / 901 |

Per primitive (different centers): the round 4 HRR kernel, the prototype's structure in frame
`'zy'` and `'sep'` (per primitive / accumulated values / after the contraction):

| pair | round 4 HRR kernel: per primitive / accumulated / after | 'hgp' in 'zy': per primitive / accumulated / after | 'sep': per primitive / accumulated / after |
| --- | --- | --- | --- |
| P\|S | – | 6 / 3 / 25 | 4 / 2 / 27 |
| D\|S | – | 24 / 6 / 46 | 14 / 4 / 58 |
| P\|P | 41 / 9 / 12 | 26 / 9 / 83 | 14 / 6 / 95 |
| F\|S | – | 66 / 10 / 81 | 30 / 6 / 112 |
| D\|P | 106 / 16 / 30 | 69 / 16 / 172 | 31 / 10 / 209 |
| G\|S | – | 130 / 15 / 128 | 54 / 9 / 191 |
| F\|P | 210 / 25 / 54 | 142 / 25 / 305 | 56 / 15 / 385 |
| D\|D | 216 / 31 / 144 | 145 / 31 / 365 | 57 / 19 / 445 |
| H\|S | – | 226 / 21 / 189 | 84 / 12 / 300 |
| G\|P | 369 / 36 / 84 | 251 / 36 / 476 | 89 / 21 / 628 |
| F\|D | 387 / 46 / 242 | 261 / 46 / 628 | 91 / 27 / 787 |
| I\|S | – | 361 / 28 / 262 | 124 / 16 / 443 |
| H\|P | 614 / 49 / 120 | 409 / 49 / 691 | 131 / 28 / 949 |
| G\|D | 631 / 64 / 370 | 425 / 64 / 959 | 135 / 37 / 1244 |
| F\|F | 650 / 74 / 602 | 435 / 74 / 1106 | 137 / 43 / 1382 |
| J\|S | – | 552 / 36 / 353 | 170 / 20 / 629 |
| I\|P | 915 / 64 / 166 | 626 / 64 / 944 | 182 / 36 / 1355 |
| H\|D | 965 / 85 / 510 | 654 / 85 / 1368 | 188 / 48 / 1836 |
| G\|F | 993 / 100 / 880 | 670 / 100 / 1654 | 192 / 57 / 2129 |
| K\|S | – | 805 / 45 / 442 | 228 / 25 / 846 |
| J\|P | 1292 / 81 / 210 | 919 / 81 / 1253 | 243 / 45 / 1871 |
| I\|D | 1404 / 109 / 680 | 958 / 109 / 1845 | 252 / 61 / 2572 |
| H\|F | 1457 / 130 / 1220 | 986 / 130 / 2321 | 258 / 73 / 3079 |
| G\|G | 1472 / 145 / 1724 | 1002 / 145 / 2541 | 262 / 82 / 3279 |

## 6. Benchmarks

### 6.1 Method

`bench/sweep.py --kinds PURE` as in rounds 2–4: each kernel its own translation unit
(`-std=c++11 -O3 -march=native -ffast-math -fopenmp-simd`), grid points in batches with distinct
inputs per batch, 5 repeats with different code and data layouts (relinking with padding, heap and
stack offsets), pinned to CPU 5, mean ± standard deviation. Each PURE binary also holds the round 4
Cartesian VRR and HRR kernels of the same pair (`ng`, generator defaults) and the original kernels
(`orig`), timed in the same process and rotation; the speedup is the faster Cartesian kernel's time
over the PURE kernel's. Accuracy on one batch, against the round 1 VRR kernel instantiated in long
double and transformed exactly to pure functions, on geometrically consistent random inputs and on
physical inputs (|AB| = 2.5 bohr).

Runs:

* **Main (section 6.2), 192-point batches** (128,064 points per timing): all 48 kernels, both
  compilers, variants `pure`, `ng`, `orig` (`bench/results/zen5/round5/sweep_gb192_*`).
* **128-point batches** (128,000 points, the setting of rounds 1–4; section 6.3): a first
  different-center run with the op-count choice and the variants `pure_orig`, `pure_z`, `pure_zy`,
  `pure_sep`, `pure_r5` (section 6.4); the final different-center run (variants `pure`, `pure_ops`,
  `pure_zy`, `pure_r5`); same center (`pure`); both compilers.
* **Batch-size scan (section 6.7):** 10 pairs per center, double and float, nprim = 1, 2, 10, variants
  `pure`, `ng`, `orig`; 17 batch sizes from 64 to 448 with GCC and 64, 120, 128, 192, 320 with clang
  (about 128,000 points per timing, rounded to whole batches; `bench/results/zen5/round5/gbscan/`).
  Also 120-point batches for every pair with GCC (section 8.17).

### 6.2 Results (192-point batches)

| kernels | compiler | precision | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 0.78 [0.59 .. 0.98] | 1.02 [0.66 .. 1.55] | 1.71 [1.25 .. 2.62] |
| different centers | GCC 15.2 | float | 0.76 [0.60 .. 1.19] | 0.98 [0.59 .. 1.75] | 1.71 [1.22 .. 2.48] |
| different centers | clang 22.1 | double | 0.74 [0.42 .. 0.98] | 1.17 [0.65 .. 1.67] | 1.79 [1.02 .. 2.92] |
| different centers | clang 22.1 | float | 0.71 [0.50 .. 0.94] | 1.08 [0.63 .. 1.60] | 1.81 [1.21 .. 2.94] |
| same center | GCC 15.2 | double | 1.27 [0.84 .. 2.33] | 1.10 [0.79 .. 2.01] | 1.03 [0.91 .. 1.19] |
| same center | GCC 15.2 | float | 1.10 [0.54 .. 2.26] | 1.09 [0.66 .. 1.93] | 1.07 [0.65 .. 3.47] |
| same center | clang 22.1 | double | 1.51 [0.97 .. 2.41] | 1.25 [0.95 .. 1.62] | 1.09 [1.00 .. 1.33] |
| same center | clang 22.1 | float | 1.33 [0.84 .. 2.44] | 1.22 [0.99 .. 1.69] | 1.09 [0.93 .. 1.27] |

Cases (pair, compiler, precision) in which the PURE kernel is faster: different centers: nprim 1: 2 of 96, nprim 2: 57 of 96, nprim 10: 96 of 96; same center: nprim 1: 75 of 96, nprim 2: 73 of 96, nprim 10: 75 of 96.

With a per-case choice between the PURE and the Cartesian kernel:

| kernels | compiler | precision | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 1.00 | 1.09 | 1.71 |
| different centers | GCC 15.2 | float | 1.01 | 1.07 | 1.71 |
| different centers | clang 22.1 | double | 1.00 | 1.23 | 1.79 |
| different centers | clang 22.1 | float | 1.00 | 1.17 | 1.81 |
| same center | GCC 15.2 | double | 1.28 | 1.13 | 1.04 |
| same center | GCC 15.2 | float | 1.18 | 1.14 | 1.11 |
| same center | clang 22.1 | double | 1.51 | 1.26 | 1.09 |
| same center | clang 22.1 | float | 1.36 | 1.22 | 1.10 |

Which kernel is faster, per pair (P = PURE, V = VRR, H = HRR; with the speedup of the PURE kernel
over the faster Cartesian one):

| pair | center | GCC 15.2 d, n = 1 | GCC 15.2 d, n = 2 | GCC 15.2 d, n = 10 | GCC 15.2 f, n = 1 | GCC 15.2 f, n = 2 | GCC 15.2 f, n = 10 | clang 22.1 d, n = 1 | clang 22.1 d, n = 2 | clang 22.1 d, n = 10 | clang 22.1 f, n = 1 | clang 22.1 f, n = 2 | clang 22.1 f, n = 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | diff | V 0.98 | V 0.79 | P 1.40 | P 1.01 | V 1.00 | P 1.86 | V 0.98 | V 0.85 | P 1.72 | V 0.94 | V 0.93 | P 1.66 |
| D\|S | diff | V 0.75 | V 0.75 | P 1.28 | V 0.60 | V 0.70 | P 1.41 | V 0.88 | V 0.65 | P 1.02 | V 0.66 | V 0.64 | P 1.63 |
| P\|P | diff | V 0.94 | V 0.66 | P 1.37 | V 0.83 | V 0.59 | P 1.49 | V 0.92 | V 0.68 | P 1.13 | V 0.82 | V 0.63 | P 1.92 |
| F\|S | diff | V 0.76 | V 0.97 | P 1.25 | V 0.70 | V 0.81 | P 1.65 | V 0.80 | V 0.92 | P 1.11 | V 0.72 | V 0.79 | P 1.51 |
| D\|P | diff | V 0.80 | V 0.84 | P 1.30 | V 0.76 | V 0.78 | P 1.22 | V 0.78 | V 0.88 | P 1.14 | V 0.77 | V 0.68 | P 1.59 |
| G\|S | diff | V 0.85 | P 1.11 | P 1.42 | V 0.80 | P 1.01 | P 1.53 | V 0.83 | P 1.09 | P 1.60 | V 0.74 | V 0.98 | P 1.21 |
| F\|P | diff | V 0.75 | P 1.00 | P 1.53 | V 0.70 | V 0.92 | P 1.50 | V 0.81 | P 1.10 | P 1.24 | V 0.77 | V 0.93 | P 1.26 |
| D\|D | diff | V 0.75 | P 1.02 | P 1.49 | V 0.75 | H 0.90 | P 1.38 | V 0.82 | P 1.20 | P 1.57 | V 0.72 | P 1.03 | P 1.40 |
| H\|S | diff | V 0.89 | P 1.40 | P 1.66 | V 0.79 | P 1.25 | P 1.73 | V 0.94 | P 1.38 | P 1.94 | V 0.84 | P 1.29 | P 1.77 |
| G\|P | diff | V 0.78 | P 1.05 | P 1.67 | V 0.75 | P 1.01 | P 1.44 | V 0.76 | P 1.25 | P 1.67 | V 0.75 | P 1.11 | P 1.51 |
| F\|D | diff | V 0.66 | H 0.95 | P 1.62 | V 0.64 | H 0.85 | P 1.43 | V 0.55 | P 1.21 | P 1.67 | V 0.50 | P 1.15 | P 1.42 |
| I\|S | diff | V 0.87 | P 1.51 | P 2.07 | V 0.75 | P 1.37 | P 1.80 | V 0.88 | P 1.56 | P 2.33 | V 0.67 | P 1.38 | P 2.08 |
| H\|P | diff | V 0.69 | V 0.98 | P 1.78 | V 0.67 | H 0.93 | P 1.68 | V 0.58 | P 1.40 | P 2.05 | V 0.57 | P 1.30 | P 1.92 |
| G\|D | diff | H 0.77 | H 0.88 | P 1.74 | H 0.70 | H 0.88 | P 1.72 | H 0.62 | P 1.21 | P 1.93 | H 0.65 | P 1.13 | P 1.91 |
| F\|F | diff | H 0.84 | P 1.00 | P 1.89 | H 0.78 | H 0.95 | P 1.95 | H 0.76 | P 1.40 | P 2.04 | H 0.78 | P 1.33 | P 2.27 |
| J\|S | diff | V 0.84 | P 1.55 | P 2.28 | V 0.78 | P 1.45 | P 2.10 | V 0.78 | P 1.67 | P 2.64 | V 0.69 | P 1.55 | P 2.21 |
| I\|P | diff | V 0.67 | P 1.10 | P 2.11 | V 0.80 | P 1.06 | P 2.15 | V 0.70 | P 1.33 | P 2.45 | V 0.69 | P 1.30 | P 2.47 |
| H\|D | diff | V 0.82 | P 1.15 | P 2.08 | V 0.81 | P 1.04 | P 2.09 | H 0.71 | P 1.14 | P 2.42 | H 0.65 | P 1.13 | P 2.36 |
| G\|F | diff | H 0.78 | H 0.93 | P 1.95 | H 0.66 | H 0.94 | P 2.04 | V 0.73 | P 1.67 | P 2.23 | V 0.81 | P 1.42 | P 2.14 |
| K\|S | diff | V 0.83 | P 1.52 | P 2.61 | P 1.19 | P 1.75 | P 2.12 | V 0.72 | P 1.59 | P 2.92 | V 0.73 | P 1.60 | P 2.52 |
| J\|P | diff | V 0.65 | V 0.99 | P 2.45 | V 0.62 | H 0.98 | P 2.48 | V 0.65 | P 1.29 | P 2.89 | V 0.63 | P 1.23 | P 2.94 |
| I\|D | diff | V 0.84 | P 1.03 | P 2.62 | V 0.78 | P 1.07 | P 2.23 | V 0.75 | P 1.35 | P 2.36 | V 0.75 | P 1.26 | P 2.31 |
| H\|F | diff | H 0.85 | H 0.80 | P 1.33 | H 0.85 | H 0.79 | P 1.31 | H 0.72 | P 1.12 | P 1.46 | H 0.64 | P 1.09 | P 1.38 |
| G\|G | diff | H 0.59 | P 1.05 | P 1.34 | H 0.64 | P 1.05 | P 1.40 | H 0.42 | H 0.87 | P 1.49 | H 0.63 | H 0.87 | P 1.38 |
| P\|S | same | V 0.98 | P 1.00 | V 1.00 | V 0.98 | V 0.99 | V 0.98 | V 0.99 | V 0.96 | P 1.03 | P 1.00 | P 1.02 | P 1.02 |
| D\|S | same | P 1.40 | P 1.04 | P 1.09 | P 1.23 | V 0.99 | P 1.11 | P 1.32 | V 0.99 | P 1.02 | P 1.25 | P 1.01 | V 0.96 |
| P\|P | same | V 0.96 | P 1.01 | P 1.01 | V 0.89 | H 0.98 | P 1.22 | V 0.97 | H 0.95 | H 1.00 | V 0.96 | H 0.99 | P 1.07 |
| F\|S | same | P 1.60 | P 1.08 | P 1.07 | P 1.27 | P 1.91 | P 3.47 | P 2.20 | P 1.12 | P 1.11 | P 2.10 | P 1.09 | P 1.16 |
| D\|P | same | P 1.02 | P 1.03 | P 1.04 | P 1.06 | P 1.00 | P 1.06 | P 1.01 | P 1.06 | P 1.12 | V 0.85 | P 1.05 | P 1.06 |
| G\|S | same | P 1.15 | P 1.03 | P 1.03 | P 1.01 | P 1.18 | P 1.10 | P 1.41 | P 1.06 | P 1.11 | P 1.15 | P 1.21 | P 1.06 |
| F\|P | same | P 1.09 | P 1.08 | P 1.08 | V 0.71 | H 0.90 | P 1.08 | P 1.19 | P 1.18 | P 1.06 | V 0.84 | H 1.00 | P 1.05 |
| D\|D | same | P 1.36 | P 1.15 | P 1.04 | V 0.83 | H 0.96 | P 1.06 | P 1.45 | P 1.24 | P 1.06 | V 0.90 | P 1.05 | P 1.05 |
| H\|S | same | P 1.23 | P 1.07 | V 0.98 | P 1.22 | P 1.08 | P 1.08 | P 1.37 | P 1.05 | P 1.01 | P 1.18 | P 1.24 | P 1.11 |
| G\|P | same | P 1.26 | P 1.04 | H 0.97 | V 0.84 | H 0.92 | P 1.06 | P 1.55 | P 1.25 | P 1.11 | P 1.06 | P 1.04 | P 1.10 |
| F\|D | same | V 0.84 | V 0.79 | H 0.92 | V 0.54 | V 0.66 | H 0.91 | P 1.48 | P 1.33 | P 1.17 | P 1.10 | P 1.17 | P 1.17 |
| I\|S | same | P 1.58 | P 1.16 | P 1.05 | P 1.48 | P 1.22 | P 1.09 | P 1.69 | P 1.15 | P 1.00 | P 1.55 | P 1.30 | P 1.05 |
| H\|P | same | P 1.34 | P 1.09 | P 1.05 | P 1.17 | V 0.97 | P 1.10 | P 1.58 | P 1.32 | P 1.01 | P 1.42 | P 1.26 | P 1.09 |
| G\|D | same | V 0.96 | H 0.88 | H 0.93 | V 0.86 | H 0.82 | H 0.84 | P 1.40 | P 1.35 | P 1.08 | P 1.31 | P 1.18 | P 1.09 |
| F\|F | same | P 1.41 | P 1.30 | P 1.06 | P 1.11 | P 1.10 | P 1.06 | P 1.78 | P 1.62 | P 1.12 | P 1.57 | P 1.38 | P 1.23 |
| J\|S | same | P 2.33 | P 1.63 | P 1.11 | P 1.92 | P 1.82 | P 1.21 | P 2.38 | P 1.35 | P 1.05 | P 2.44 | P 1.51 | P 1.18 |
| I\|P | same | P 1.39 | P 1.10 | H 0.97 | P 1.26 | P 1.14 | P 1.11 | P 1.87 | P 1.44 | P 1.07 | P 1.77 | P 1.41 | P 1.13 |
| H\|D | same | P 1.04 | H 0.99 | H 1.00 | H 0.99 | V 0.89 | P 1.02 | P 1.42 | P 1.35 | P 1.08 | P 1.29 | P 1.30 | P 1.14 |
| G\|F | same | H 1.00 | H 0.90 | H 0.99 | H 0.92 | H 0.90 | H 0.96 | P 1.30 | P 1.32 | P 1.15 | P 1.09 | P 1.13 | P 1.14 |
| K\|S | same | P 2.31 | P 2.01 | P 1.13 | P 2.26 | P 1.93 | P 1.02 | P 2.26 | P 1.51 | P 1.08 | P 2.16 | P 1.69 | P 1.19 |
| J\|P | same | P 1.69 | P 1.34 | P 1.04 | P 1.81 | P 1.45 | H 0.98 | P 2.41 | P 1.62 | P 1.10 | P 2.13 | P 1.52 | P 1.27 |
| I\|D | same | P 1.05 | H 0.95 | H 0.91 | P 1.05 | H 0.98 | H 0.65 | P 1.37 | P 1.34 | P 1.11 | P 1.33 | P 1.25 | H 0.98 |
| H\|F | same | P 1.09 | P 1.02 | P 1.04 | H 0.99 | V 0.95 | H 0.85 | P 1.31 | P 1.29 | P 1.16 | P 1.09 | P 1.21 | H 0.93 |
| G\|G | same | P 1.44 | P 1.35 | P 1.19 | P 1.30 | P 1.24 | H 0.98 | P 1.71 | P 1.55 | P 1.33 | P 2.08 | P 1.55 | P 1.11 |

Note on G|G (different centers, nprim = 1): in one of the five layouts the PURE kernel ran at 128
(GCC) and 241 (clang) ns per point instead of 66–80, hence the large standard deviations in
section 8.1 and 8.3 (medians 80 and 67 ns per point; the batch-size scan at 192 points, with other
layouts, measured 76–81). Its fused body is the most spill-heavy of all kernels (section 6.6), and
such bodies are the most sensitive to code and data placement.

### 6.3 Results with 128-point batches (rounds 1–4's setting)

| kernels | compiler | precision | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 0.81 [0.69 .. 0.97] | 1.08 [0.64 .. 1.52] | 1.70 [1.17 .. 2.49] |
| different centers | GCC 15.2 | float | 0.73 [0.61 .. 1.01] | 0.96 [0.56 .. 1.42] | 1.71 [1.23 .. 2.42] |
| different centers | clang 22.1 | double | 0.79 [0.67 .. 0.97] | 1.23 [0.62 .. 1.69] | 1.78 [1.10 .. 2.80] |
| different centers | clang 22.1 | float | 0.70 [0.50 .. 0.96] | 1.06 [0.60 .. 1.53] | 1.83 [1.15 .. 2.74] |
| same center | GCC 15.2 | double | 1.66 [0.86 .. 2.86] | 1.44 [0.95 .. 2.56] | 1.15 [0.96 .. 1.81] |
| same center | GCC 15.2 | float | 1.11 [0.52 .. 2.23] | 1.09 [0.58 .. 1.94] | 1.01 [0.68 .. 2.79] |
| same center | clang 22.1 | double | 2.09 [0.91 .. 3.90] | 1.76 [0.94 .. 4.06] | 1.25 [0.96 .. 2.26] |
| same center | clang 22.1 | float | 1.35 [0.82 .. 2.44] | 1.24 [0.95 .. 1.78] | 1.07 [0.91 .. 1.22] |
| different centers, 120-point batches | GCC 15.2 | double | 0.73 [0.61 .. 0.99] | 0.97 [0.61 .. 1.46] | 1.66 [1.14 .. 2.52] |
| different centers, 120-point batches | GCC 15.2 | float | 0.76 [0.63 .. 0.90] | 0.98 [0.68 .. 1.44] | 1.71 [1.21 .. 2.19] |
| same center, 120-point batches | GCC 15.2 | double | 1.12 [0.74 .. 2.32] | 1.04 [0.69 .. 2.00] | 0.99 [0.89 .. 1.15] |
| same center, 120-point batches | GCC 15.2 | float | 1.21 [0.63 .. 2.63] | 1.14 [0.64 .. 2.07] | 1.02 [0.70 .. 3.23] |

Cases (pair, compiler, precision) in which the PURE kernel is faster: different centers: nprim 1: 1 of 96, nprim 2: 61 of 96, nprim 10: 96 of 96; same center: nprim 1: 81 of 96, nprim 2: 77 of 96, nprim 10: 67 of 96.

With a per-case choice between the PURE and the Cartesian kernel:

| kernels | compiler | precision | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 1.00 | 1.14 | 1.70 |
| different centers | GCC 15.2 | float | 1.00 | 1.06 | 1.71 |
| different centers | clang 22.1 | double | 1.00 | 1.30 | 1.78 |
| different centers | clang 22.1 | float | 1.00 | 1.15 | 1.83 |
| same center | GCC 15.2 | double | 1.67 | 1.45 | 1.16 |
| same center | GCC 15.2 | float | 1.19 | 1.15 | 1.06 |
| same center | clang 22.1 | double | 2.09 | 1.77 | 1.25 |
| same center | clang 22.1 | float | 1.38 | 1.24 | 1.08 |

Which kernel is faster, per pair:

| pair | center | GCC 15.2 d, n = 1 | GCC 15.2 d, n = 2 | GCC 15.2 d, n = 10 | GCC 15.2 f, n = 1 | GCC 15.2 f, n = 2 | GCC 15.2 f, n = 10 | clang 22.1 d, n = 1 | clang 22.1 d, n = 2 | clang 22.1 d, n = 10 | clang 22.1 f, n = 1 | clang 22.1 f, n = 2 | clang 22.1 f, n = 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | diff | V 0.97 | V 0.77 | P 1.62 | P 1.01 | V 0.91 | P 1.87 | V 0.97 | V 0.80 | P 1.92 | V 0.96 | V 0.83 | P 1.83 |
| D\|S | diff | V 0.74 | V 0.77 | P 1.45 | V 0.61 | V 0.66 | P 1.52 | V 0.77 | V 0.62 | P 1.32 | V 0.63 | V 0.60 | P 1.66 |
| P\|P | diff | V 0.97 | V 0.64 | P 1.28 | V 0.78 | V 0.56 | P 1.57 | V 0.95 | V 0.69 | P 1.14 | V 0.74 | V 0.61 | P 2.03 |
| F\|S | diff | V 0.75 | V 0.99 | P 1.17 | V 0.69 | V 0.81 | P 1.83 | V 0.78 | V 0.92 | P 1.18 | V 0.68 | V 0.76 | P 1.73 |
| D\|P | diff | V 0.77 | V 0.85 | P 1.29 | V 0.73 | V 0.78 | P 1.23 | V 0.81 | H 0.93 | P 1.10 | V 0.73 | V 0.67 | P 1.84 |
| G\|S | diff | V 0.84 | P 1.12 | P 1.49 | V 0.77 | V 0.97 | P 1.34 | V 0.79 | P 1.09 | P 1.43 | V 0.71 | V 0.94 | P 1.15 |
| F\|P | diff | V 0.74 | V 1.00 | P 1.50 | V 0.69 | V 0.93 | P 1.46 | V 0.82 | P 1.07 | P 1.31 | V 0.77 | P 1.00 | P 1.33 |
| D\|D | diff | V 0.76 | P 1.00 | P 1.39 | V 0.74 | H 0.94 | P 1.44 | V 0.81 | P 1.22 | P 1.49 | V 0.77 | P 1.03 | P 1.28 |
| H\|S | diff | V 0.91 | P 1.40 | P 1.74 | V 0.78 | P 1.20 | P 1.62 | V 0.89 | P 1.35 | P 1.85 | V 0.80 | P 1.22 | P 1.73 |
| G\|P | diff | V 0.75 | P 1.10 | P 1.71 | V 0.71 | P 1.01 | P 1.50 | V 0.74 | P 1.37 | P 1.70 | V 0.72 | P 1.10 | P 1.56 |
| F\|D | diff | V 0.70 | P 1.08 | P 1.54 | V 0.62 | H 0.86 | P 1.46 | V 0.69 | P 1.41 | P 1.64 | V 0.50 | P 1.07 | P 1.48 |
| I\|S | diff | V 0.87 | P 1.48 | P 2.02 | V 0.74 | P 1.35 | P 1.63 | V 0.90 | P 1.55 | P 2.15 | V 0.70 | P 1.36 | P 1.63 |
| H\|P | diff | V 0.78 | P 1.09 | P 1.76 | V 0.64 | H 0.93 | P 1.69 | V 0.68 | P 1.63 | P 2.00 | V 0.61 | P 1.25 | P 1.89 |
| G\|D | diff | V 0.87 | P 1.18 | P 1.79 | H 0.62 | H 0.90 | P 1.69 | V 0.78 | P 1.58 | P 2.01 | H 0.66 | P 1.20 | P 1.81 |
| F\|F | diff | V 0.93 | P 1.17 | P 1.84 | H 0.84 | H 0.95 | P 2.05 | H 0.76 | P 1.35 | P 2.05 | H 0.78 | P 1.33 | P 2.42 |
| J\|S | diff | V 0.81 | P 1.52 | P 2.22 | V 0.75 | P 1.42 | P 2.00 | V 0.88 | P 1.64 | P 2.55 | V 0.72 | P 1.53 | P 2.25 |
| I\|P | diff | V 0.80 | P 1.25 | P 2.15 | V 0.79 | P 1.10 | P 2.04 | V 0.74 | P 1.52 | P 2.34 | V 0.66 | P 1.27 | P 2.32 |
| H\|D | diff | V 0.83 | P 1.37 | P 2.01 | V 0.81 | P 1.02 | P 2.18 | V 0.74 | P 1.48 | P 2.23 | H 0.71 | P 1.14 | P 2.37 |
| G\|F | diff | H 0.94 | P 1.04 | P 1.80 | H 0.78 | H 0.92 | P 2.01 | V 0.86 | P 1.41 | P 2.07 | V 0.83 | P 1.42 | P 2.27 |
| K\|S | diff | V 0.84 | P 1.51 | P 2.49 | V 0.75 | P 1.36 | P 2.07 | V 0.73 | P 1.67 | P 2.80 | V 0.69 | P 1.51 | P 2.41 |
| J\|P | diff | V 0.69 | P 1.05 | P 2.41 | V 0.61 | V 0.99 | P 2.37 | V 0.70 | P 1.39 | P 2.68 | V 0.61 | P 1.23 | P 2.74 |
| I\|D | diff | V 0.81 | P 1.20 | P 2.35 | V 0.79 | P 1.04 | P 2.42 | V 0.79 | P 1.69 | P 2.43 | V 0.75 | P 1.28 | P 2.41 |
| H\|F | diff | V 0.80 | H 0.84 | P 1.27 | H 0.82 | H 0.77 | P 1.31 | V 0.82 | P 1.26 | P 1.46 | H 0.62 | P 1.05 | P 1.41 |
| G\|G | diff | V 0.70 | P 1.11 | P 1.38 | H 0.65 | P 1.05 | P 1.47 | H 0.67 | H 0.89 | P 1.39 | H 0.63 | H 0.90 | P 1.58 |
| P\|S | same | V 0.99 | V 0.99 | V 0.97 | V 0.96 | P 1.01 | V 0.93 | P 1.05 | V 0.99 | V 0.99 | P 1.03 | P 1.00 | V 1.00 |
| D\|S | same | P 1.34 | P 1.02 | V 0.98 | P 1.24 | V 1.00 | V 0.88 | P 1.30 | V 0.99 | V 0.97 | P 1.26 | P 1.02 | V 0.91 |
| P\|P | same | P 1.08 | P 1.01 | H 0.96 | V 0.88 | H 0.99 | H 0.93 | P 1.00 | H 0.94 | H 0.96 | V 0.98 | H 0.99 | H 0.92 |
| F\|S | same | P 1.48 | P 1.07 | P 1.01 | P 1.20 | P 1.94 | P 2.79 | P 1.97 | P 1.15 | P 1.04 | P 1.84 | P 1.09 | V 0.98 |
| D\|P | same | P 1.16 | P 1.02 | P 1.00 | V 0.97 | H 0.99 | H 0.93 | P 1.04 | P 1.04 | P 1.02 | V 0.82 | P 1.05 | H 0.99 |
| G\|S | same | P 1.19 | P 1.04 | P 1.02 | P 1.10 | P 1.15 | P 1.06 | P 1.10 | P 1.11 | P 1.12 | P 1.24 | P 1.21 | P 1.06 |
| F\|P | same | V 0.86 | H 0.95 | H 0.96 | V 0.78 | H 0.85 | P 1.00 | V 0.91 | P 1.05 | P 1.01 | V 0.85 | H 0.95 | P 1.03 |
| D\|D | same | P 1.04 | P 1.03 | H 0.97 | V 0.82 | H 0.92 | H 0.97 | P 1.06 | P 1.17 | P 1.04 | V 0.87 | H 0.99 | H 0.98 |
| H\|S | same | P 1.17 | P 1.06 | V 0.98 | P 1.18 | P 1.03 | P 1.01 | P 1.14 | P 1.16 | P 1.03 | P 1.16 | P 1.26 | P 1.09 |
| G\|P | same | P 1.30 | P 1.07 | H 0.97 | V 0.88 | H 0.81 | H 0.91 | P 1.58 | P 1.35 | P 1.06 | P 1.06 | P 1.03 | P 1.00 |
| F\|D | same | P 1.52 | P 1.31 | P 1.13 | V 0.52 | H 0.58 | H 0.91 | P 2.72 | P 2.29 | P 1.33 | P 1.00 | P 1.07 | P 1.07 |
| I\|S | same | P 1.54 | P 1.15 | P 1.03 | P 1.52 | P 1.23 | P 1.07 | P 1.85 | P 1.15 | P 1.00 | P 1.77 | P 1.30 | P 1.05 |
| H\|P | same | P 2.43 | P 1.74 | P 1.10 | P 1.01 | H 0.92 | P 1.02 | P 3.06 | P 2.16 | P 1.20 | P 1.23 | P 1.15 | P 1.07 |
| G\|D | same | P 2.15 | P 1.88 | P 1.23 | H 0.80 | H 0.83 | H 0.89 | P 3.62 | P 2.83 | P 1.46 | P 1.19 | P 1.12 | P 1.02 |
| F\|F | same | P 2.86 | P 2.56 | P 1.46 | P 1.17 | P 1.15 | P 1.08 | P 3.90 | P 3.32 | P 1.59 | P 1.57 | P 1.50 | P 1.21 |
| J\|S | same | P 2.08 | P 1.60 | P 1.09 | P 1.84 | P 1.78 | P 1.14 | P 2.20 | P 1.33 | P 1.03 | P 2.38 | P 1.50 | P 1.17 |
| I\|P | same | P 2.34 | P 1.76 | P 1.13 | P 1.22 | P 1.15 | P 1.09 | P 3.78 | P 2.60 | P 1.34 | P 1.63 | P 1.35 | P 1.14 |
| H\|D | same | P 2.05 | P 1.89 | P 1.37 | P 1.08 | V 0.99 | P 1.02 | P 3.90 | P 3.47 | P 1.69 | P 1.49 | P 1.38 | P 1.16 |
| G\|F | same | P 2.26 | P 2.23 | P 1.59 | P 1.03 | H 0.99 | V 0.98 | P 3.78 | P 3.72 | P 2.00 | P 1.31 | P 1.34 | P 1.19 |
| K\|S | same | P 2.30 | P 1.97 | P 1.17 | P 2.23 | P 1.94 | V 0.99 | P 2.16 | P 1.53 | P 1.03 | P 2.13 | P 1.72 | P 1.17 |
| J\|P | same | P 2.36 | P 1.80 | P 1.21 | P 1.83 | P 1.46 | V 0.93 | P 3.20 | P 2.16 | P 1.20 | P 2.15 | P 1.57 | P 1.20 |
| I\|D | same | P 2.11 | P 1.86 | P 1.32 | P 1.13 | P 1.05 | V 0.68 | P 3.68 | P 2.98 | P 1.68 | P 1.59 | P 1.41 | P 1.03 |
| H\|F | same | P 2.24 | P 2.15 | P 1.64 | P 1.14 | P 1.09 | V 0.87 | P 3.50 | P 3.50 | P 1.98 | P 1.24 | P 1.37 | P 1.01 |
| G\|G | same | P 2.39 | P 2.47 | P 1.81 | P 1.49 | P 1.46 | P 1.02 | P 3.63 | P 4.06 | P 2.26 | P 2.44 | P 1.78 | P 1.22 |

### 6.4 Frames and structures (128-point batches)

Time relative to the fastest of the six variants of the first run (geometric mean over the 24 pairs
and both precisions; in brackets: number of cases in which the variant was the fastest):

| variant | GCC 15.2, nprim = 1 | GCC 15.2, nprim = 2 | GCC 15.2, nprim = 10 | clang 22.1, nprim = 1 | clang 22.1, nprim = 2 | clang 22.1, nprim = 10 |
| --- | --- | --- | --- | --- | --- | --- |
| op-count choice (all frames) | 1.055 (12) | 1.043 (11) | 1.072 (10) | 1.124 (4) | 1.042 (7) | 1.085 (5) |
| frame 'orig' | 1.069 (17) | 1.204 (8) | 1.958 (0) | 1.046 (28) | 1.260 (9) | 2.020 (0) |
| frame 'z' | 1.082 (13) | 1.147 (5) | 1.626 (0) | 1.138 (10) | 1.215 (1) | 1.634 (0) |
| frame 'zy' | 1.282 (0) | 1.032 (16) | 1.014 (21) | 1.321 (5) | 1.037 (21) | 1.012 (26) |
| method 'sep' | 1.312 (1) | 1.039 (7) | 1.028 (17) | 1.385 (0) | 1.038 (7) | 1.029 (17) |
| methods 'hgp', 'path' (round 5) | 1.062 (5) | 1.234 (1) | 1.517 (0) | 1.126 (1) | 1.255 (3) | 1.564 (0) |

The tiled bodies (nprim >= 2) are fastest in frame `'zy'`: within 1–4% of the best variant, while
the operation count over all frames is 4–9% off. It picks `'orig'` or `'z'` tiles for small pairs,
which accumulate more values per primitive, and was slower than the Cartesian kernels at nprim = 10 for
a few small pairs. For the fused body no frame is consistently best, so it stays with the operation
count. Hence `frame='auto'`: fused body by operation count, tiled bodies in `'zy'`. (An intermediate
default with the fused body always in `'orig'`, timed in a second run, was 0.55x for G|G at nprim = 1
and no better on average; `bench/results/zen5/round5/sweep_diff_run2_*`.) The final comparison
(third run):

| compiler | precision | variant | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| GCC 15.2 | double | `pure` (default: one primitive by operation count, tiles 'zy') | 0.81 [0.69 .. 0.97] | 1.08 [0.64 .. 1.52] | 1.70 [1.17 .. 2.49] |
| GCC 15.2 | double | `pure_ops` (frames by operation count) | 0.80 [0.69 .. 0.98] | 1.09 [0.64 .. 1.56] | 1.66 [0.91 .. 2.50] |
| GCC 15.2 | double | `pure_zy` (frame 'zy' for both bodies) | 0.67 [0.47 .. 0.93] | 1.08 [0.63 .. 1.55] | 1.70 [1.16 .. 2.52] |
| GCC 15.2 | double | `pure_r5` (round 5 prototype's structures, no 'sep') | 0.80 [0.65 .. 0.99] | 0.90 [0.64 .. 1.14] | 1.17 [0.94 .. 1.44] |
| GCC 15.2 | float | `pure` (default: one primitive by operation count, tiles 'zy') | 0.73 [0.61 .. 1.01] | 0.96 [0.56 .. 1.42] | 1.71 [1.23 .. 2.42] |
| GCC 15.2 | float | `pure_ops` (frames by operation count) | 0.73 [0.61 .. 1.03] | 0.95 [0.58 .. 1.42] | 1.73 [0.79 .. 2.44] |
| GCC 15.2 | float | `pure_zy` (frame 'zy' for both bodies) | 0.60 [0.40 .. 0.76] | 0.95 [0.58 .. 1.41] | 1.80 [1.34 .. 2.46] |
| GCC 15.2 | float | `pure_r5` (round 5 prototype's structures, no 'sep') | 0.73 [0.58 .. 0.99] | 0.80 [0.54 .. 1.07] | 1.29 [0.99 .. 1.82] |
| clang 22.1 | double | `pure` (default: one primitive by operation count, tiles 'zy') | 0.79 [0.67 .. 0.97] | 1.23 [0.62 .. 1.69] | 1.78 [1.10 .. 2.80] |
| clang 22.1 | double | `pure_ops` (frames by operation count) | 0.79 [0.68 .. 1.00] | 1.23 [0.62 .. 1.72] | 1.73 [0.84 .. 2.79] |
| clang 22.1 | double | `pure_zy` (frame 'zy' for both bodies) | 0.67 [0.51 .. 0.91] | 1.23 [0.62 .. 1.73] | 1.79 [1.12 .. 2.76] |
| clang 22.1 | double | `pure_r5` (round 5 prototype's structures, no 'sep') | 0.78 [0.67 .. 0.98] | 1.00 [0.66 .. 1.29] | 1.22 [0.94 .. 2.00] |
| clang 22.1 | float | `pure` (default: one primitive by operation count, tiles 'zy') | 0.70 [0.50 .. 0.96] | 1.06 [0.60 .. 1.53] | 1.83 [1.15 .. 2.74] |
| clang 22.1 | float | `pure_ops` (frames by operation count) | 0.70 [0.50 .. 1.00] | 1.06 [0.60 .. 1.47] | 1.84 [0.92 .. 2.81] |
| clang 22.1 | float | `pure_zy` (frame 'zy' for both bodies) | 0.59 [0.43 .. 0.87] | 1.06 [0.61 .. 1.53] | 1.93 [1.38 .. 2.80] |
| clang 22.1 | float | `pure_r5` (round 5 prototype's structures, no 'sep') | 0.71 [0.50 .. 0.97] | 0.88 [0.49 .. 1.11] | 1.34 [1.11 .. 1.98] |

### 6.5 Where the time goes: % of peak

The per-pair tables (section 8) list operations per grid point and the achieved fraction of the FMA
peak (2 FMAs x 2 operations x 8 (double) or 16 (float) lanes x 4.2 GHz).

* **Different centers:** at nprim = 1 the Cartesian kernels run at 44–74% of peak (double, F|D and
  up, both compilers, 192-point batches); the PURE kernels at 26–75%: they do up to 28% more
  operations (projection, back-rotation) at a lower rate (section 6.6). At nprim = 10 the PURE
  kernels do 0.29–0.73x the operations and win although their efficiency is lower (26–49% of peak vs
  36–60%): the `'sep'` body per primitive is small (G|G: 271 operations for 82 accumulated values), so
  the accumulation into the tile (a load and a store per value) limits it.
* **Same center, 128-point batches:** the round 3 kernels of the pairs with 60 or more outputs reach
  only 9–35% of peak in double at nprim = 1, 7–22% at nprim = 2 and 7–14% at nprim = 10, almost
  independent of their operation count: they write 60–225 output arrays, 1 KB apart. The PURE kernels
  do more arithmetic (up to 2x) but write 1.7–2.8x fewer arrays and reach 22–70% (nprim = 1), 23–55%
  (nprim = 2) and 15–22% (nprim = 10): G|G 2.39x / 2.47x / 1.81x (GCC) and 3.63x / 4.06x / 2.26x (clang) at nprim = 1 / 2 / 10.
* **Same center, 192-point batches:** for the same pairs the Cartesian kernels reach 23–51%
  (nprim = 1), 15–32% (nprim = 2) and 11–17% (nprim = 10) in double, the PURE kernels 35–69%, 30–54%
  and 15–23%. The PURE kernels' advantage shrinks to 0.8–1.7x (GCC) and 1.3–2.4x (clang) at
  nprim = 1, and to 0.8–1.6x at nprim = 2. At nprim = 10 both are at 11–23%: per primitive
  these kernels only scale and accumulate round 3's D + 1 values A_i (a few operations per input
  value), so they are limited by reading the per-primitive inputs (10 primitives x (D + 4) arrays per
  batch), not by their arithmetic or their output stores.

### 6.6 Why the PURE kernels gain little or lose

The PURE kernels were meant to relieve kernels limited by storing their integrals. On Zen 5 few
kernels are limited that way once the batch size is right (section 6.7), and the transform inside
the kernel costs more than its operation count. Evidence: hardware counters (`perf_event_open`, GCC,
double, the kernels called as in the sweep, 128- and 120-point batches) and a static profile of the
hot loops (objdump; vector instructions per iteration of 8 grid points); scripts and output in
`bench/results/zen5/round5/why/`.

Static profile (GCC, double; "one primitive" is the fused body, "VRR (untiled)" the round 4 VRR
kernel's loop; spill loads and stores are full vectors moved to and from the stack):

| body (double, GCC) | vector instructions | FMA | mul | add/sub | loads | stores | spill loads | spill stores | broadcast scalars from the stack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D_P PURE one primitive | 188 | 62 | 41 | 13 | 39 | 11 | 11 | 11 | 1 |
| D_P VRR (untiled) | 168 | 56 | 29 | 23 | 48 | 5 | 5 | 5 | 0 |
| D_P HRR per primitive | 113 | 50 | 18 | 12 | 23 | 16 | 0 | 0 | 0 |
| F_D PURE one primitive | 948 | 279 | 161 | 86 | 322 | 153 | 243 | 153 | 13 |
| F_D VRR (untiled) | 688 | 271 | 93 | 89 | 231 | 41 | 50 | 41 | 0 |
| F_D PURE per primitive | 121 | 37 | 15 | 32 | 37 | 27 | 1 | 0 | 0 |
| F_D HRR per primitive | 402 | 177 | 71 | 51 | 132 | 47 | 4 | 1 | 0 |
| G_G PURE one primitive | 4092 | 1184 | 688 | 508 | 1593 | 641 | 1415 | 641 | 0 |
| G_G VRR (untiled) | 3872 | 1379 | 362 | 439 | 1295 | 469 | 731 | 469 | 0 |
| G_G PURE per primitive | 389 | 111 | 36 | 103 | 143 | 92 | 27 | 10 | 0 |
| G_G PURE finish | 3746 | 1139 | 601 | 431 | 1494 | 497 | 1226 | 497 | 0 |
| G_G HRR per primitive | 1750 | 665 | 289 | 221 | 512 | 265 | 158 | 120 | 0 |
| G_G HRR step | 1634 | 778 | 9 | 73 | 735 | 101 | 121 | 101 | 0 |
| K_S PURE one primitive | 1528 | 323 | 284 | 150 | 696 | 353 | 468 | 353 | 169 |
| K_S VRR (untiled) | 1140 | 516 | 237 | 129 | 253 | 46 | 73 | 46 | 0 |
| K_S PURE per primitive | 251 | 80 | 36 | 73 | 57 | 36 | 20 | 11 | 0 |

Counters (cycles per grid point, instructions per cycle, L1D read misses per grid point):

| kernel (double, GCC, nprim) | cycles per point, 128 / 120 points | instructions per cycle, 128 / 120 | L1D load misses per point, 128 / 120 |
| --- | --- | --- | --- |
| PURE G\|G, 1 | 342 / 356 | 1.64 / 1.68 | 17.4 / 13.0 |
| PURE G\|G, 10 | 716 / 791 | 1.50 / 1.45 | 44.1 / 40.2 |
| VRR G\|G, 1 | 230 / 226 | 2.22 / 2.26 | 37.2 / 30.0 |
| VRR G\|G, 10 | 2157 / 2018 | 2.37 / 2.54 | 124.8 / 61.6 |
| HRR G\|G, 1 | 223 / 214 | 2.27 / 2.37 | 36.9 / 29.1 |
| HRR G\|G, 10 | 902 / 913 | 2.89 / 2.86 | 61.4 / 52.1 |
| PURE F\|D, 1 | 52 / 55 | 2.31 / 2.32 | 4.0 / 4.3 |
| PURE F\|D, 10 | 178 / 182 | 1.60 / 1.67 | 22.3 / 22.3 |
| VRR F\|D, 1 | 33 / 33 | 2.69 / 2.66 | 10.7 / 9.2 |
| VRR F\|D, 10 | 384 / 376 | 2.34 / 2.55 | 30.1 / 27.3 |
| HRR F\|D, 1 | 48 / 37 | 2.04 / 2.86 | 15.7 / 9.9 |
| HRR F\|D, 10 | 279 / 285 | 2.14 / 2.23 | 31.5 / 29.1 |
| PURE D\|P, 1 | 8 / 8 | 3.21 / 3.24 | 0.9 / 0.9 |
| PURE D\|P, 10 | 81 / 78 | 1.16 / 1.28 | 8.9 / 9.5 |
| VRR D\|P, 1 | 6 / 6 | 3.13 / 3.22 | 0.9 / 0.9 |
| VRR D\|P, 10 | 104 / 111 | 1.96 / 1.97 | 13.4 / 14.3 |
| PURE K\|S, 1 | 68 / 72 | 2.34 / 2.36 | 4.2 / 4.6 |
| PURE K\|S, 10 | 273 / 265 | 1.65 / 1.81 | 27.6 / 27.9 |
| VRR K\|S, 1 | 57 / 57 | 2.59 / 2.60 | 7.6 / 7.4 |
| VRR K\|S, 10 | 691 / 691 | 2.13 / 2.28 | 32.8 / 30.5 |
| PURE G\|G same, 1 | 96 / 59 | 1.24 / 2.16 | 29.5 / 13.5 |
| PURE G\|G same, 10 | 181 / 155 | 0.87 / 1.09 | 40.7 / 29.6 |
| VRR G\|G same, 1 | 272 / 84 | 0.57 / 1.86 | 111.1 / 29.3 |
| VRR G\|G same, 10 | 305 / 165 | 0.59 / 1.17 | 107.5 / 45.8 |
| HRR G\|G same, 1 | 228 / 74 | 0.57 / 1.88 | 97.2 / 30.8 |
| HRR G\|G same, 10 | 303 / 158 | 0.59 / 1.22 | 108.2 / 45.9 |
| PURE F\|D same, 1 | 21 / 23 | 2.19 / 2.10 | 2.9 / 2.7 |
| PURE F\|D same, 10 | 66 / 70 | 0.95 / 0.95 | 14.4 / 14.4 |
| VRR F\|D same, 1 | 31 / 18 | 0.98 / 1.76 | 13.8 / 8.4 |
| VRR F\|D same, 10 | 81 / 70 | 0.66 / 0.81 | 23.4 / 16.3 |

The causes, roughly in order of weight:

1. **The Cartesian kernels are not store-bound** (different centers). At nprim = 1 they run at
   44–74% of FMA peak. A G|G VRR iteration has 3,872 vector instructions, 225 of them output stores;
   storing 81 values instead of 225 saves 144 instructions per iteration (4%), and stores issue in
   parallel with the arithmetic anyway.
2. **The transform is dense arithmetic.** The back-rotation W = D_z(phi) B(theta) mixes all m of a
   shell, for every block, at every grid point: G|G about 1,700 of the 3,553 operations of the fused
   body. PURE / Cartesian operations at nprim = 1: 0.96–1.28 (section 5).
3. **Register pressure.** The rotation needs a whole block (G|G: up to 81 values) and the per-call
   coefficients at once. The fused PURE bodies move 1.7–7x as many vectors to and from the stack as
   the Cartesian VRR bodies (G|G 2,056 vs 1,200 per iteration, F|D 396 vs 91, K|S 821 vs 119 plus 169
   broadcasts of per-call coefficients kept on the stack), and their IPC is lower: G|G 1.64 vs 2.22,
   F|D 2.31 vs 2.69, K|S 2.34 vs 2.59. Spill-heavy bodies are also the most sensitive to code and
   data placement (the G|G outlier of section 6.2).
4. **Per-call setup** in double (the frame, cos and sin of m phi, the B(theta) polynomials): from
   8 ns (P|P, 24 per-call scalars) to 66 ns (K|S, 172 scalars) per call, i.e. 2–5% of a 192-point
   call and 3–8% of a 128-point call (`why/setup_cost.txt`). The Cartesian kernels have none.
5. **Tile granularity.** At nprim = 1 the PURE kernels run the fused body per tile of T_B points;
   a batch that is not a multiple of T_B recomputes the overlap of its last tile. Hence the PURE
   kernels' preference for multiples of 64 points (section 6.7).
6. **Accumulation-bound `'sep'` tiles** (nprim >= 2). The per-primitive body is small (G|G: 389
   vector instructions per iteration, 143 loads and 92 stores, against 1,750 / 512 / 265 for the
   round 4 HRR kernel), so the tile's loads and stores limit it: IPC 1.5 against 2.9 for the HRR
   kernel at nprim = 10. It still wins (G|G: 716 vs 902 cycles per point) because it does 3–4x fewer
   operations. A 32 KB tile budget instead of 16 KB made G|G 12% and F|D 7% faster at nprim = 10
   (64 KB: G|G 24% slower; `why/tile_bytes_test.txt`); not made the default.

Where the stores did limit the Cartesian kernels (same center, 128-point batches), the cause was the
power-of-two batch stride, which a better batch size removes for every kernel (section 6.7); with it
the same-center PURE kernels keep an advantage of 1.03–1.51x in the geometric mean. To make the pure basis pay at nprim = 1 the
back-rotation has to leave the kernel (local-frame outputs, section 7): the kernel would then do fewer
operations than the Cartesian one (G|G about 1,850 vs 3,186) with a smaller live set.

### 6.7 Grid batch size

**Mechanism.** A kernel call reads and writes arrays of `gb_size` values (inputs per primitive,
outputs per integral), all with the same stride. Zen 5's L1D has 48 KB in 64 sets of 12 ways of
64-byte lines. At one grid point (one vector of 8 doubles or 16 floats) a kernel touches one line of
each array, and with a stride of s lines these lines fall into 64 / gcd(s, 64) different sets:

| gb_size | lines per array, double / float | sets per grid point, double / float | multiple of 64 points |
| --- | --- | --- | --- |
| 64 | 8 / 4 | 8 / 16 | yes |
| 96 | 12 / 6 | 16 / 32 | no |
| 104 | 13 / 6.5 | 64 / misaligned | no |
| 112 | 14 / 7 | 32 / 64 | no |
| 120 | 15 / 7.5 | 64 / misaligned | no |
| **128** | 16 / 8 | **4 / 8** | yes |
| 136 | 17 / 8.5 | 64 / misaligned | no |
| 144 | 18 / 9 | 32 / 64 | no |
| 160 | 20 / 10 | 16 / 32 | no |
| 176 | 22 / 11 | 32 / 64 | no |
| **192** | 24 / 12 | **8 / 16** | yes |
| 208 | 26 / 13 | 32 / 64 | no |
| 240 | 30 / 15 | 32 / 64 | no |
| 256 | 32 / 16 | 2 / 4 | yes |
| 320 | 40 / 20 | 8 / 16 | yes |
| 384 | 48 / 24 | 4 / 8 | yes |
| 448 | 56 / 28 | 8 / 16 | yes |

With 128 points in double the lines of one grid point share 4 sets (48 lines). A same-center G|G
kernel writes 225 output lines per grid point, which evict the inputs and the spilled temporaries
mapped to the same sets: the Cartesian VRR kernel at nprim = 1 has 111 L1D read misses per point
with 128-point batches and 29 (about one per output line, the compulsory rate) with 120, and takes 272 instead of 84 cycles per
point (section 6.6). The inputs are arrays with the same stride (P - G and the Boys values of every
primitive), so the untiled VRR kernels with many primitives lose as well (G|G, nprim = 10, about 130
input arrays: 125 vs 62 misses, 2,157 vs 2,018 cycles). The tiled kernels accumulate in an L1 tile and
are less sensitive.

**Alignment.** A float vector is 16 values, one cache line. If gb_size is not a multiple of 16, half
of the arrays start in the middle of a line, every second vector access crosses a line, and the loops
have remainders: 104, 120 and 136 points are 1.13–1.29x slower than 128 in float. The tiled kernels
(the PURE kernels at every nprim, the HRR kernels) process tiles of T_B <= 64 points and recompute the
overlap of the last tile when gb_size is not a multiple of T_B: 136 = 2 x 64 + 8 computes 192 points,
so 136 and 144 are the worst sizes for the PURE kernels.

**Capacity** (found with the all-rounds sweep of section 6.10). The timing harness, like the host,
reuses the output buffer from call to call. If the arrays of a call (outputs and inputs, (n_out +
n_in) x gb_size x sizeof(T)) fit in the 48 KB L1, the outputs are still in L1 at the next call and
their stores hit; above that size they go to L2 every call. This matters for the kernels that do
little arithmetic per output, i.e. the same-center kernels at nprim = 1 in double and at nprim = 10 in
float. In the scan (GCC, double, nprim = 1) the round 4 same-center VRR kernel of D|D (36 outputs, 8
inputs) takes 1.5–1.8 ns per point up to 128 points (45 KB) and 2.5–3.0 from 160 points (56 KB) on;
F|P (30 outputs, 8 inputs) jumps between 160 and 176 points (49 and 54 KB); D|P (18 + 7 arrays) at
240 points (48 KB). So larger batches cost the small same-center kernels what they gain the large
ones, and no single batch size is best for every kernel (section 6.11, comparison 1). Two layouts
serve both: 64-point batches (8 sets per grid point in double, the smallest working set; the best
size of the scan in double) or 128-point batches stored with a padded stride of 192 (the working set
of 128 points with the set spread of 192; needs a leading-dimension argument, not tried).

**Scan** (time per grid point relative to 128-point batches, geometric means over 10 pairs per
center and nprim = 1, 2, 10; bold: the best size of each row). GCC:

| kernels | 64 | 96 | 104 | 112 | 120 | 128 | 136 | 144 | 160 | 176 | 192 | 208 | 240 | 256 | 320 | 384 | 448 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| diff double round 4 Cartesian (VRR + HRR) | 0.955 | 0.988 | 0.993 | 0.983 | 0.961 | 1.000 | 1.015 | 0.998 | 0.973 | 0.954 | **0.938** | 0.980 | 0.949 | 1.409 | 0.949 | 1.017 | 0.959 |
| diff double original (VRR + HRR) | 0.959 | 0.957 | 0.944 | 0.954 | 0.958 | 1.000 | **0.937** | 0.942 | 0.957 | 0.940 | 0.952 | 0.944 | 0.943 | 1.247 | 0.942 | 1.007 | 0.959 |
| diff double PURE | 1.004 | 1.113 | 1.113 | 1.053 | 1.034 | 1.000 | 1.173 | 1.127 | 1.050 | 1.016 | 0.957 | 1.079 | 0.989 | 1.062 | 0.938 | 0.957 | **0.934** |
| diff double fastest of PURE / VRR / HRR | 0.972 | 1.001 | 1.017 | 1.002 | 0.988 | 1.000 | 1.022 | 1.008 | 0.984 | 0.973 | 0.949 | 0.985 | 0.958 | 1.150 | **0.947** | 0.979 | 0.954 |
| diff float round 4 Cartesian (VRR + HRR) | 1.013 | 1.089 | 1.202 | 1.020 | 1.146 | 1.000 | 1.241 | 1.093 | 1.050 | 1.014 | 0.994 | 1.051 | 1.004 | 1.048 | 0.984 | 1.002 | **0.981** |
| diff float original (VRR + HRR) | 1.038 | 1.014 | 1.251 | 1.002 | 1.264 | 1.000 | 1.245 | 1.007 | 0.995 | 0.996 | 0.993 | 1.007 | **0.990** | 1.052 | 0.993 | 0.999 | 1.001 |
| diff float PURE | 1.053 | 1.204 | 1.205 | 1.122 | 1.105 | 1.000 | 1.301 | 1.215 | 1.114 | 1.068 | 0.988 | 1.168 | 1.033 | 0.992 | 0.967 | 0.982 | **0.965** |
| diff float fastest of PURE / VRR / HRR | 1.029 | 1.093 | 1.200 | 1.048 | 1.114 | 1.000 | 1.220 | 1.099 | 1.054 | 1.030 | 1.002 | 1.077 | 1.017 | 1.021 | **0.976** | 1.003 | 0.983 |
| same double round 4 Cartesian (VRR + HRR) | **0.660** | 0.762 | 0.723 | 0.701 | 0.689 | 1.000 | 0.802 | 0.785 | 0.744 | 0.714 | 0.713 | 0.769 | 0.722 | 1.916 | 0.737 | 1.086 | 0.764 |
| same double original (VRR + HRR) | **0.710** | 0.722 | 0.723 | 0.727 | 0.742 | 1.000 | 0.728 | 0.740 | 0.758 | 0.771 | 0.780 | 0.780 | 0.792 | 1.886 | 0.790 | 1.075 | 0.811 |
| same double PURE | 0.961 | 1.157 | 1.072 | 1.022 | 0.992 | 1.000 | 1.197 | 1.155 | 1.067 | 0.993 | **0.928** | 1.078 | 0.979 | 1.359 | 0.942 | 1.042 | 0.970 |
| same double fastest of PURE / VRR / HRR | **0.880** | 1.022 | 0.973 | 0.943 | 0.933 | 1.000 | 1.072 | 1.050 | 0.997 | 0.948 | 0.916 | 1.016 | 0.942 | 1.373 | 0.929 | 1.051 | 0.956 |
| same float round 4 Cartesian (VRR + HRR) | **0.955** | 1.120 | 1.208 | 1.026 | 1.121 | 1.000 | 1.301 | 1.158 | 1.092 | 1.040 | 0.971 | 1.111 | 1.039 | 1.514 | 1.020 | 1.119 | 1.055 |
| same float original (VRR + HRR) | 1.008 | 0.970 | 1.251 | **0.957** | 1.310 | 1.000 | 1.284 | 0.981 | 0.985 | 0.996 | 0.997 | 1.005 | 1.011 | 1.405 | 1.041 | 1.106 | 1.084 |
| same float PURE | 1.020 | 1.229 | 1.226 | 1.095 | 1.125 | 1.000 | 1.359 | 1.241 | 1.145 | 1.065 | **0.984** | 1.151 | 1.033 | 1.048 | 0.985 | 1.013 | 0.998 |
| same float fastest of PURE / VRR / HRR | **0.987** | 1.146 | 1.229 | 1.052 | 1.137 | 1.000 | 1.296 | 1.163 | 1.102 | 1.054 | 0.992 | 1.121 | 1.053 | 1.137 | 1.029 | 1.081 | 1.053 |
| ALL double (PURE + round 4, both centers) | **0.855** | 0.952 | 0.925 | 0.896 | 0.877 | 1.000 | 0.992 | 0.966 | 0.917 | 0.883 | 0.859 | 0.935 | 0.878 | 1.475 | 0.871 | 1.033 | 0.888 |
| ALL float (PURE + round 4, both centers) | 1.001 | 1.142 | 1.209 | 1.052 | 1.127 | 1.000 | 1.291 | 1.159 | 1.091 | 1.040 | **0.983** | 1.107 | 1.026 | 1.171 | 0.993 | 1.037 | 1.005 |

clang:

| kernels | 64 | 120 | 128 | 192 | 320 |
| --- | --- | --- | --- | --- | --- |
| diff double round 4 Cartesian (VRR + HRR) | 0.955 | 0.961 | 1.000 | **0.948** | 0.957 |
| diff double original (VRR + HRR) | 0.974 | 0.947 | 1.000 | 0.953 | **0.944** |
| diff double PURE | 1.022 | 1.049 | 1.000 | 0.976 | **0.942** |
| diff double fastest of PURE / VRR / HRR | 0.984 | 0.993 | 1.000 | 0.955 | **0.942** |
| diff float round 4 Cartesian (VRR + HRR) | 1.013 | 1.169 | 1.000 | 0.989 | **0.988** |
| diff float original (VRR + HRR) | 1.014 | 1.252 | 1.000 | **0.993** | 1.003 |
| diff float PURE | 1.039 | 1.053 | 1.000 | 0.986 | **0.965** |
| diff float fastest of PURE / VRR / HRR | 1.015 | 1.107 | 1.000 | 0.984 | **0.969** |
| same double round 4 Cartesian (VRR + HRR) | **0.659** | 0.666 | 1.000 | 0.707 | 0.731 |
| same double original (VRR + HRR) | **0.712** | 0.732 | 1.000 | 0.759 | 0.768 |
| same double PURE | 0.991 | 1.016 | 1.000 | **0.980** | 1.005 |
| same double fastest of PURE / VRR / HRR | **0.983** | 1.011 | 1.000 | 0.988 | 1.013 |
| same float round 4 Cartesian (VRR + HRR) | **0.972** | 1.122 | 1.000 | 0.985 | 1.006 |
| same float original (VRR + HRR) | 1.024 | 1.337 | **1.000** | 1.016 | 1.044 |
| same float PURE | 1.023 | 1.108 | **1.000** | 1.016 | 1.013 |
| same float fastest of PURE / VRR / HRR | 1.029 | 1.129 | **1.000** | 1.021 | 1.027 |
| ALL double (PURE + round 4, both centers) | **0.861** | 0.874 | 1.000 | 0.871 | 0.881 |
| ALL float (PURE + round 4, both centers) | 1.006 | 1.123 | 1.000 | **0.992** | 0.994 |

Every size with 8 or more sets per grid point in double (all but 128, 256 and 384) helps the
Cartesian same-center kernels in double (0.66–0.80x); 384 = 3 x 128 has 4 sets, like 128, and is
slower. The float rows and the PURE rows favor multiples of 64. Over all kernels 64, 192, 320 and 448
are within 4% of each other; 192 is the best size
in float with both compilers and within 1.2% of the best (64) in double. A 64-point batch triples
the relative weight of the per-call setup and is small for a host, so the new default of the
benchmarks is 192; for a host, 64 points or a padded stride may be better (capacity, above). Per
kernel and nprim (GCC; the small same-center pairs at nprim = 1 in double, e.g. "same d n1 ng:VRR",
prefer the small sizes):

| kernels | 64 | 96 | 104 | 112 | 120 | 128 | 136 | 144 | 160 | 176 | 192 | 208 | 240 | 256 | 320 | 384 | 448 | best |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| diff d n1 pure | 0.996 | 1.122 | 1.135 | 1.054 | 1.035 | 1.000 | 1.199 | 1.131 | 1.057 | 1.016 | 0.946 | 1.123 | 0.991 | 1.122 | 0.947 | 0.995 | 0.956 | 192 |
| diff d n1 ng:VRR | 0.994 | 0.977 | 0.976 | 1.001 | 0.978 | 1.000 | 0.965 | 0.978 | 0.986 | 0.974 | 0.972 | 0.976 | 0.964 | 1.554 | 0.990 | 1.019 | 1.016 | 240 |
| diff d n1 ng:HRR | 0.843 | 0.932 | 0.938 | 0.900 | 0.875 | 1.000 | 0.992 | 0.952 | 0.910 | 0.875 | 0.838 | 0.915 | 0.860 | 1.811 | 0.856 | 1.040 | 0.858 | 192 |
| diff d n1 orig:VRR | 1.070 | 1.032 | 1.006 | 1.040 | 1.024 | 1.000 | 0.990 | 0.996 | 1.000 | 0.994 | 1.009 | 0.991 | 0.990 | 1.061 | 1.014 | 1.008 | 1.015 | 240 |
| diff d n1 orig:HRR | 0.854 | 0.885 | 0.885 | 0.872 | 0.882 | 1.000 | 0.876 | 0.888 | 0.907 | 0.898 | 0.915 | 0.913 | 0.922 | 1.638 | 0.953 | 1.153 | 1.026 | 64 |
| diff d n2 pure | 1.001 | 1.125 | 1.114 | 1.057 | 1.029 | 1.000 | 1.190 | 1.145 | 1.049 | 1.012 | 0.955 | 1.065 | 0.989 | 1.086 | 0.926 | 0.947 | 0.912 | 448 |
| diff d n2 ng:VRR | 0.994 | 0.991 | 0.964 | 0.974 | 0.978 | 1.000 | 0.960 | 0.961 | 0.968 | 0.950 | 0.959 | 0.958 | 0.966 | 1.604 | 0.956 | 0.998 | 0.990 | 176 |
| diff d n2 ng:HRR | 0.882 | 0.974 | 0.990 | 0.955 | 0.920 | 1.000 | 1.030 | 0.988 | 0.950 | 0.914 | 0.884 | 0.958 | 0.909 | 1.551 | 0.899 | 1.004 | 0.895 | 64 |
| diff d n2 orig:VRR | 1.030 | 1.000 | 0.982 | 1.006 | 1.009 | 1.000 | 0.970 | 0.968 | 0.998 | 0.970 | 0.985 | 0.975 | 0.965 | 1.053 | 0.975 | 0.982 | 0.981 | 240 |
| diff d n2 orig:HRR | 0.889 | 0.879 | 0.887 | 0.871 | 0.883 | 1.000 | 0.867 | 0.878 | 0.894 | 0.887 | 0.907 | 0.893 | 0.905 | 1.574 | 0.934 | 1.082 | 0.984 | 136 |
| diff d n10 pure | 1.014 | 1.092 | 1.089 | 1.047 | 1.038 | 1.000 | 1.131 | 1.104 | 1.042 | 1.021 | 0.970 | 1.050 | 0.987 | 0.983 | 0.940 | 0.930 | 0.935 | 384 |
| diff d n10 ng:VRR | 0.999 | 0.987 | 1.022 | 1.011 | 0.981 | 1.000 | 1.063 | 1.049 | 0.989 | 0.986 | 0.978 | 1.034 | 0.976 | 0.992 | 0.968 | 1.017 | 0.978 | 320 |
| diff d n10 ng:HRR | 1.019 | 1.076 | 1.078 | 1.058 | 1.036 | 1.000 | 1.098 | 1.068 | 1.035 | 1.025 | 0.998 | 1.045 | 1.021 | 1.140 | 1.029 | 1.028 | 1.020 | 192 |
| diff d n10 orig:VRR | 0.989 | 1.004 | 0.993 | 1.007 | 1.024 | 1.000 | 0.997 | 0.993 | 1.025 | 0.975 | 0.968 | 0.979 | 0.964 | 1.024 | 0.926 | 0.931 | 0.914 | 448 |
| diff d n10 orig:HRR | 0.920 | 0.935 | 0.906 | 0.925 | 0.922 | 1.000 | 0.914 | 0.919 | 0.912 | 0.907 | 0.921 | 0.906 | 0.903 | 1.351 | 0.851 | 0.917 | 0.843 | 448 |
| diff f n1 pure | 1.074 | 1.235 | 1.254 | 1.150 | 1.168 | 1.000 | 1.349 | 1.228 | 1.107 | 1.066 | 0.969 | 1.160 | 1.014 | 1.002 | 0.950 | 0.951 | 0.938 | 448 |
| diff f n1 ng:VRR | 1.030 | 1.011 | 1.217 | 0.999 | 1.195 | 1.000 | 1.173 | 0.992 | 1.008 | 0.992 | 0.989 | 0.993 | 0.988 | 1.006 | 0.994 | 0.985 | 0.981 | 448 |
| diff f n1 ng:HRR | 0.998 | 1.182 | 1.234 | 1.055 | 1.122 | 1.000 | 1.344 | 1.191 | 1.080 | 1.031 | 0.994 | 1.110 | 1.015 | 1.155 | 0.970 | 1.000 | 0.973 | 320 |
| diff f n1 orig:VRR | 1.051 | 1.016 | 1.225 | 1.025 | 1.223 | 1.000 | 1.207 | 1.009 | 0.984 | 1.001 | 0.988 | 1.028 | 0.985 | 0.982 | 0.986 | 0.973 | 0.971 | 448 |
| diff f n1 orig:HRR | 1.053 | 1.005 | 1.333 | 0.997 | 1.347 | 1.000 | 1.323 | 0.998 | 0.988 | 0.995 | 0.991 | 1.013 | 1.001 | 1.144 | 1.014 | 1.021 | 1.043 | 160 |
| diff f n2 pure | 1.039 | 1.248 | 1.249 | 1.140 | 1.099 | 1.000 | 1.345 | 1.239 | 1.125 | 1.067 | 0.982 | 1.189 | 1.041 | 0.989 | 0.966 | 0.961 | 0.972 | 384 |
| diff f n2 ng:VRR | 1.032 | 1.015 | 1.239 | 0.994 | 1.241 | 1.000 | 1.215 | 0.989 | 0.996 | 0.977 | 1.001 | 0.973 | 0.986 | 0.991 | 0.963 | 0.963 | 0.948 | 448 |
| diff f n2 ng:HRR | 1.003 | 1.193 | 1.242 | 1.073 | 1.127 | 1.000 | 1.355 | 1.203 | 1.100 | 1.055 | 1.011 | 1.136 | 1.034 | 1.117 | 0.999 | 1.014 | 1.004 | 320 |
| diff f n2 orig:VRR | 1.062 | 1.019 | 1.235 | 1.019 | 1.229 | 1.000 | 1.207 | 1.017 | 0.991 | 0.990 | 0.982 | 1.001 | 0.980 | 0.986 | 0.974 | 0.969 | 0.983 | 384 |
| diff f n2 orig:HRR | 1.053 | 1.016 | 1.316 | 0.993 | 1.317 | 1.000 | 1.295 | 0.985 | 0.980 | 0.983 | 0.985 | 0.987 | 0.979 | 1.112 | 0.990 | 1.000 | 1.004 | 240 |
| diff f n10 pure | 1.046 | 1.134 | 1.117 | 1.077 | 1.050 | 1.000 | 1.214 | 1.179 | 1.109 | 1.072 | 1.013 | 1.154 | 1.044 | 0.984 | 0.983 | 1.036 | 0.984 | 320 |
| diff f n10 ng:VRR | 0.987 | 1.061 | 1.135 | 0.990 | 1.083 | 1.000 | 1.158 | 1.092 | 1.055 | 1.016 | 0.971 | 1.039 | 1.001 | 1.013 | 0.972 | 1.020 | 0.984 | 192 |
| diff f n10 ng:HRR | 1.025 | 1.106 | 1.151 | 1.021 | 1.107 | 1.000 | 1.234 | 1.133 | 1.076 | 1.022 | 0.997 | 1.083 | 1.009 | 1.033 | 1.012 | 1.035 | 1.003 | 192 |
| diff f n10 orig:VRR | 1.023 | 1.011 | 1.193 | 1.013 | 1.227 | 1.000 | 1.204 | 1.026 | 1.018 | 1.010 | 1.011 | 1.013 | 1.006 | 1.016 | 0.989 | 1.012 | 1.021 | 320 |
| diff f n10 orig:HRR | 0.987 | 1.016 | 1.220 | 0.964 | 1.258 | 1.000 | 1.251 | 1.001 | 1.010 | 0.993 | 1.004 | 0.998 | 0.989 | 1.105 | 1.006 | 1.027 | 0.988 | 112 |
| same d n1 pure | 0.919 | 1.161 | 1.062 | 1.003 | 0.959 | 1.000 | 1.214 | 1.159 | 1.052 | 0.973 | 0.900 | 1.085 | 0.977 | 1.519 | 0.948 | 1.105 | 0.998 | 192 |
| same d n1 ng:VRR | 0.600 | 0.574 | 0.581 | 0.586 | 0.599 | 1.000 | 0.606 | 0.616 | 0.621 | 0.641 | 0.693 | 0.664 | 0.674 | 2.249 | 0.750 | 1.172 | 0.786 | 96 |
| same d n1 ng:HRR | 0.533 | 0.681 | 0.645 | 0.625 | 0.596 | 1.000 | 0.758 | 0.733 | 0.678 | 0.646 | 0.640 | 0.717 | 0.666 | 2.291 | 0.667 | 1.126 | 0.707 | 64 |
| same d n1 orig:VRR | 0.643 | 0.625 | 0.636 | 0.650 | 0.644 | 1.000 | 0.638 | 0.645 | 0.673 | 0.700 | 0.725 | 0.706 | 0.727 | 2.256 | 0.752 | 1.148 | 0.779 | 96 |
| same d n1 orig:HRR | 0.694 | 0.730 | 0.736 | 0.720 | 0.743 | 1.000 | 0.742 | 0.767 | 0.789 | 0.801 | 0.816 | 0.822 | 0.850 | 2.064 | 0.882 | 1.231 | 0.941 | 64 |
| same d n2 pure | 0.923 | 1.141 | 1.050 | 1.006 | 0.983 | 1.000 | 1.205 | 1.159 | 1.070 | 0.993 | 0.923 | 1.081 | 0.969 | 1.406 | 0.929 | 1.030 | 0.966 | 192 |
| same d n2 ng:VRR | 0.616 | 0.762 | 0.707 | 0.677 | 0.665 | 1.000 | 0.824 | 0.790 | 0.734 | 0.691 | 0.685 | 0.758 | 0.691 | 1.987 | 0.697 | 1.081 | 0.733 | 64 |
| same d n2 ng:HRR | 0.583 | 0.727 | 0.667 | 0.641 | 0.635 | 1.000 | 0.784 | 0.754 | 0.700 | 0.661 | 0.658 | 0.719 | 0.660 | 2.132 | 0.674 | 1.101 | 0.701 | 64 |
| same d n2 orig:VRR | 0.646 | 0.630 | 0.615 | 0.620 | 0.635 | 1.000 | 0.620 | 0.631 | 0.651 | 0.661 | 0.680 | 0.674 | 0.685 | 2.249 | 0.718 | 1.079 | 0.762 | 104 |
| same d n2 orig:HRR | 0.746 | 0.762 | 0.747 | 0.755 | 0.789 | 1.000 | 0.778 | 0.789 | 0.812 | 0.812 | 0.826 | 0.835 | 0.849 | 1.884 | 0.886 | 1.188 | 0.923 | 64 |
| same d n10 pure | 1.046 | 1.169 | 1.105 | 1.058 | 1.035 | 1.000 | 1.174 | 1.147 | 1.081 | 1.014 | 0.963 | 1.068 | 0.991 | 1.177 | 0.951 | 0.993 | 0.947 | 448 |
| same d n10 ng:VRR | 0.857 | 0.958 | 0.902 | 0.870 | 0.846 | 1.000 | 0.958 | 0.944 | 0.899 | 0.844 | 0.818 | 0.903 | 0.835 | 1.478 | 0.831 | 1.020 | 0.838 | 192 |
| same d n10 ng:HRR | 0.833 | 0.947 | 0.894 | 0.860 | 0.835 | 1.000 | 0.948 | 0.930 | 0.873 | 0.827 | 0.798 | 0.880 | 0.823 | 1.545 | 0.814 | 1.023 | 0.826 | 192 |
| same d n10 orig:VRR | 0.685 | 0.726 | 0.743 | 0.736 | 0.765 | 1.000 | 0.739 | 0.738 | 0.749 | 0.759 | 0.747 | 0.751 | 0.760 | 1.766 | 0.685 | 0.896 | 0.672 | 448 |
| same d n10 orig:HRR | 0.890 | 0.919 | 0.918 | 0.946 | 0.938 | 1.000 | 0.915 | 0.936 | 0.929 | 0.944 | 0.931 | 0.945 | 0.933 | 1.249 | 0.869 | 0.965 | 0.849 | 448 |
| same f n1 pure | 1.039 | 1.273 | 1.287 | 1.120 | 1.152 | 1.000 | 1.473 | 1.270 | 1.154 | 1.057 | 0.973 | 1.173 | 1.026 | 1.067 | 0.979 | 0.990 | 0.982 | 192 |
| same f n1 ng:VRR | 0.973 | 0.947 | 1.203 | 0.939 | 1.183 | 1.000 | 1.152 | 0.938 | 0.945 | 0.944 | 0.944 | 0.957 | 0.979 | 1.651 | 1.029 | 1.161 | 1.092 | 144 |
| same f n1 ng:HRR | 0.932 | 1.151 | 1.231 | 1.017 | 1.100 | 1.000 | 1.465 | 1.236 | 1.137 | 1.063 | 0.961 | 1.182 | 1.073 | 1.687 | 1.019 | 1.116 | 1.060 | 64 |
| same f n1 orig:VRR | 1.021 | 0.966 | 1.170 | 0.943 | 1.124 | 1.000 | 1.105 | 0.947 | 0.937 | 0.943 | 0.951 | 0.956 | 0.973 | 1.522 | 1.025 | 1.091 | 1.073 | 160 |
| same f n1 orig:HRR | 1.102 | 1.010 | 1.380 | 1.007 | 1.447 | 1.000 | 1.381 | 1.003 | 1.008 | 1.022 | 1.011 | 1.016 | 1.023 | 1.420 | 1.094 | 1.143 | 1.162 | 128 |
| same f n2 pure | 1.034 | 1.250 | 1.256 | 1.095 | 1.147 | 1.000 | 1.454 | 1.285 | 1.185 | 1.093 | 0.991 | 1.197 | 1.063 | 1.068 | 1.005 | 1.017 | 1.016 | 192 |
| same f n2 ng:VRR | 0.973 | 1.177 | 1.292 | 1.040 | 1.140 | 1.000 | 1.466 | 1.252 | 1.153 | 1.078 | 0.981 | 1.189 | 1.092 | 1.601 | 1.046 | 1.104 | 1.080 | 64 |
| same f n2 ng:HRR | 0.950 | 1.167 | 1.261 | 1.032 | 1.135 | 1.000 | 1.464 | 1.249 | 1.150 | 1.074 | 0.982 | 1.191 | 1.082 | 1.688 | 1.048 | 1.137 | 1.084 | 64 |
| same f n2 orig:VRR | 0.961 | 0.922 | 1.246 | 0.921 | 1.331 | 1.000 | 1.321 | 0.935 | 0.932 | 0.927 | 0.933 | 0.949 | 0.947 | 1.543 | 0.969 | 1.043 | 1.029 | 112 |
| same f n2 orig:HRR | 1.065 | 1.021 | 1.408 | 1.009 | 1.452 | 1.000 | 1.392 | 0.993 | 0.999 | 1.008 | 0.987 | 0.999 | 1.014 | 1.335 | 1.040 | 1.090 | 1.103 | 192 |
| same f n10 pure | 0.989 | 1.166 | 1.140 | 1.071 | 1.077 | 1.000 | 1.172 | 1.171 | 1.098 | 1.045 | 0.987 | 1.087 | 1.012 | 1.009 | 0.973 | 1.032 | 0.996 | 320 |
| same f n10 ng:VRR | 0.956 | 1.150 | 1.135 | 1.081 | 1.083 | 1.000 | 1.156 | 1.171 | 1.105 | 1.050 | 0.982 | 1.100 | 1.018 | 1.255 | 0.991 | 1.086 | 1.012 | 64 |
| same f n10 ng:HRR | 0.944 | 1.158 | 1.134 | 1.058 | 1.082 | 1.000 | 1.177 | 1.154 | 1.089 | 1.042 | 0.977 | 1.077 | 1.002 | 1.283 | 0.989 | 1.110 | 1.002 | 64 |
| same f n10 orig:VRR | 0.912 | 0.923 | 1.141 | 0.895 | 1.289 | 1.000 | 1.296 | 1.011 | 1.035 | 1.055 | 1.079 | 1.090 | 1.084 | 1.480 | 1.102 | 1.179 | 1.115 | 112 |
| same f n10 orig:HRR | 1.012 | 0.992 | 1.207 | 0.988 | 1.270 | 1.000 | 1.244 | 1.006 | 1.014 | 1.034 | 1.032 | 1.029 | 1.035 | 1.141 | 1.023 | 1.095 | 1.031 | 112 |

**Answers to the questions of the round.**

* *Are 120-point batches faster than 128-point batches because of caching?* In double, yes: the
  15-line stride spreads the lines of one grid point over all 64 sets.
* *Should all benchmarks use 120 points?* No: in float, 120 is slower than 128 (misaligned vectors,
  remainders, tile overlap), and the PURE kernels gain nothing at 120 (0.99–1.13x the time of 128).
  192 gives the gain in double without the loss in float.
* *Do quantities such as P - G per primitive compete for the same cache lines?* Yes, together with
  the outputs and the spilled temporaries; all of them are arrays with the same stride. In the
  same-center kernels the 60–225 output arrays dominate (G|G at nprim = 1 reads 12 input arrays); in the untiled
  different-center VRR kernels at nprim = 10 the inputs (about 130 arrays) matter as well.
* *Is 192 a good number for most cases?* For most kernels and on average, yes (both compilers, both
  precisions). Kernels whose call fits in L1 at 128 points but not at 192 (small same-center pairs:
  D|D, F|P, G|P in double at nprim = 1, F|D, H|P in float at nprim = 10) are 1.15–1.8x slower with
  192 points (the original kernels, section 8.21; the round 4 kernels alike); 64-point batches or a
  padded stride avoid that (capacity, above).
* *Is this hardware-specific?* The rules are general: avoid power-of-two strides, and use multiples
  of the vector width and the tile size. The best numbers depend on the L1 geometry, the vector width
  and the generator's tile sizes. Recent x86 cores (Zen 2–5, Intel since Skylake) have L1D caches of
  64 sets of 64-byte lines (a virtually indexed cache with 4 KB pages has at most 4 KB per way), so
  a size of 64 k points with k odd (192, 320, 448) gives 8 sets per grid point in double and 16 in
  float on all of them, and is aligned for AVX2 and AVX-512 and for every tile size up to 64. 120
  instead is good only in double and only on such caches. On cores whose L1 ways are larger (e.g.
  Apple's ARM cores, with 16 KB pages) the scan should be repeated (`sweep.py --gb`,
  `bench/results/zen5/round5/gbscan/analyze.py`).

**New default.** `sweep.py` now uses `--gb 192 --points 128064` (667 batches). The round 5 timings
(section 6.2, section 8) were rerun with it for every pair, both centers and both compilers, with the
PURE, round 4 and original kernels. The 128-point timings of this round (section 6.3) and of rounds
1–4 are kept; the frame study (section 6.4) and the accuracy figures (section 6.8) are from the
128-point runs.

### 6.8 Accuracy

Worst relative error (max |error| / max |reference|) over nprim = 1, 2, 10 and both compilers;
consistent random inputs / physical inputs. "VRR + transform" / "HRR + transform": the round 4
Cartesian kernel followed by an exact transform, i.e. what a host gets today:

| pair | precision | different centers: PURE | VRR + transform | HRR + transform | same center: PURE | VRR + transform | HRR + transform |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | double | 3e-16 / 5e-16 | 3e-16 / 3e-16 | – | 2e-16 / 3e-16 | 2e-16 / 3e-16 | – |
| P\|S | float | 1e-07 / 2e-07 | 1e-07 / 2e-07 | – | 1e-07 / 1e-07 | 1e-07 / 1e-07 | – |
| D\|S | double | 5e-16 / 4e-16 | 2e-16 / 4e-16 | – | 3e-16 / 4e-16 | 3e-16 / 5e-16 | – |
| D\|S | float | 2e-07 / 3e-07 | 1e-07 / 2e-07 | – | 1e-07 / 2e-07 | 2e-07 / 3e-07 | – |
| P\|P | double | 8e-16 / 6e-16 | 3e-16 / 5e-16 | 3e-16 / 4e-16 | 2e-16 / 3e-16 | 2e-16 / 3e-16 | 2e-16 / 3e-16 |
| P\|P | float | 3e-07 / 2e-07 | 2e-07 / 2e-07 | 2e-07 / 2e-07 | 1e-07 / 1e-07 | 1e-07 / 1e-07 | 1e-07 / 1e-07 |
| F\|S | double | 6e-16 / 8e-16 | 3e-16 / 5e-16 | – | 3e-16 / 5e-16 | 2e-16 / 5e-16 | – |
| F\|S | float | 2e-07 / 2e-07 | 2e-07 / 3e-07 | – | 1e-07 / 2e-07 | 8e-08 / 4e-07 | – |
| D\|P | double | 7e-16 / 1e-15 | 2e-16 / 8e-16 | 3e-16 / 8e-16 | 3e-16 / 3e-16 | 2e-16 / 3e-16 | 2e-16 / 3e-16 |
| D\|P | float | 3e-07 / 4e-07 | 2e-07 / 3e-07 | 1e-07 / 4e-07 | 1e-07 / 2e-07 | 1e-07 / 2e-07 | 1e-07 / 1e-07 |
| G\|S | double | 9e-16 / 1e-15 | 4e-16 / 7e-16 | – | 5e-16 / 5e-16 | 4e-16 / 2e-15 | – |
| G\|S | float | 3e-07 / 3e-07 | 2e-07 / 5e-07 | – | 2e-07 / 3e-07 | 2e-07 / 1e-06 | – |
| F\|P | double | 1e-15 / 3e-15 | 3e-16 / 9e-16 | 4e-16 / 2e-15 | 3e-16 / 1e-15 | 3e-16 / 8e-16 | 3e-16 / 8e-16 |
| F\|P | float | 3e-07 / 2e-06 | 1e-07 / 5e-07 | 1e-07 / 1e-06 | 2e-07 / 6e-07 | 2e-07 / 5e-07 | 2e-07 / 5e-07 |
| D\|D | double | 9e-16 / 2e-15 | 3e-16 / 7e-16 | 5e-16 / 2e-15 | 2e-16 / 4e-16 | 2e-16 / 4e-16 | 2e-16 / 4e-16 |
| D\|D | float | 2e-07 / 2e-06 | 2e-07 / 5e-07 | 2e-07 / 7e-07 | 1e-07 / 2e-07 | 1e-07 / 2e-07 | 1e-07 / 2e-07 |
| H\|S | double | 1e-15 / 1e-15 | 4e-16 / 1e-15 | – | 3e-16 / 9e-16 | 4e-16 / 1e-15 | – |
| H\|S | float | 4e-07 / 4e-07 | 2e-07 / 6e-07 | – | 2e-07 / 5e-07 | 2e-07 / 7e-07 | – |
| G\|P | double | 1e-15 / 3e-15 | 6e-16 / 1e-15 | 8e-16 / 3e-15 | 4e-16 / 6e-16 | 3e-16 / 6e-16 | 3e-16 / 6e-16 |
| G\|P | float | 4e-07 / 1e-06 | 2e-07 / 1e-06 | 3e-07 / 2e-06 | 2e-07 / 3e-07 | 2e-07 / 3e-07 | 2e-07 / 3e-07 |
| F\|D | double | 1e-15 / 4e-15 | 5e-16 / 1e-15 | 5e-16 / 4e-15 | 2e-16 / 4e-16 | 2e-16 / 3e-16 | 2e-16 / 3e-16 |
| F\|D | float | 3e-07 / 2e-06 | 2e-07 / 8e-07 | 3e-07 / 3e-06 | 1e-07 / 2e-07 | 1e-07 / 2e-07 | 1e-07 / 2e-07 |
| I\|S | double | 1e-15 / 3e-15 | 6e-16 / 2e-15 | – | 4e-16 / 3e-15 | 6e-16 / 7e-15 | – |
| I\|S | float | 5e-07 / 1e-06 | 4e-07 / 1e-06 | – | 2e-07 / 6e-07 | 3e-07 / 4e-06 | – |
| H\|P | double | 1e-15 / 3e-15 | 5e-16 / 3e-15 | 6e-16 / 4e-15 | 5e-16 / 9e-16 | 4e-16 / 3e-15 | 4e-16 / 3e-15 |
| H\|P | float | 4e-07 / 1e-06 | 3e-07 / 1e-06 | 3e-07 / 2e-06 | 3e-07 / 5e-07 | 2e-07 / 2e-06 | 2e-07 / 2e-06 |
| G\|D | double | 1e-15 / 8e-15 | 5e-16 / 3e-15 | 5e-16 / 1e-14 | 3e-16 / 5e-16 | 4e-16 / 2e-15 | 4e-16 / 2e-15 |
| G\|D | float | 5e-07 / 4e-06 | 2e-07 / 2e-06 | 3e-07 / 5e-06 | 2e-07 / 3e-07 | 2e-07 / 9e-07 | 2e-07 / 9e-07 |
| F\|F | double | 9e-16 / 9e-15 | 5e-16 / 2e-15 | 6e-16 / 5e-15 | 3e-16 / 4e-16 | 3e-16 / 5e-16 | 3e-16 / 5e-16 |
| F\|F | float | 5e-07 / 4e-06 | 3e-07 / 1e-06 | 3e-07 / 3e-06 | 2e-07 / 3e-07 | 1e-07 / 3e-07 | 1e-07 / 3e-07 |
| J\|S | double | 1e-15 / 3e-15 | 1e-15 / 2e-15 | – | 5e-16 / 2e-15 | 6e-16 / 4e-15 | – |
| J\|S | float | 4e-07 / 1e-06 | 5e-07 / 2e-06 | – | 2e-07 / 9e-07 | 3e-07 / 2e-06 | – |
| I\|P | double | 2e-15 / 3e-15 | 9e-16 / 4e-15 | 1e-15 / 7e-15 | 4e-16 / 1e-15 | 5e-16 / 2e-15 | 5e-16 / 2e-15 |
| I\|P | float | 5e-07 / 1e-06 | 8e-07 / 2e-06 | 5e-07 / 4e-06 | 3e-07 / 7e-07 | 3e-07 / 9e-07 | 3e-07 / 9e-07 |
| H\|D | double | 1e-15 / 2e-14 | 8e-16 / 1e-14 | 8e-16 / 2e-14 | 3e-16 / 6e-16 | 4e-16 / 1e-15 | 4e-16 / 1e-15 |
| H\|D | float | 5e-07 / 8e-06 | 5e-07 / 6e-06 | 4e-07 / 1e-05 | 2e-07 / 5e-07 | 2e-07 / 5e-07 | 2e-07 / 5e-07 |
| G\|F | double | 1e-15 / 2e-14 | 7e-16 / 4e-15 | 6e-16 / 1e-14 | 4e-16 / 6e-16 | 3e-16 / 6e-16 | 3e-16 / 6e-16 |
| G\|F | float | 4e-07 / 8e-06 | 5e-07 / 3e-06 | 3e-07 / 1e-05 | 2e-07 / 3e-07 | 2e-07 / 4e-07 | 2e-07 / 4e-07 |
| K\|S | double | 2e-15 / 6e-15 | 9e-16 / 7e-15 | – | 7e-16 / 5e-15 | 2e-15 / 2e-14 | – |
| K\|S | float | 6e-07 / 2e-06 | 7e-07 / 2e-06 | – | 2e-07 / 1e-06 | 7e-07 / 9e-06 | – |
| J\|P | double | 2e-15 / 5e-15 | 9e-16 / 8e-15 | 1e-15 / 7e-15 | 8e-16 / 4e-15 | 1e-15 / 9e-15 | 1e-15 / 9e-15 |
| J\|P | float | 8e-07 / 3e-06 | 6e-07 / 6e-06 | 7e-07 / 5e-06 | 3e-07 / 9e-07 | 6e-07 / 6e-06 | 6e-07 / 6e-06 |
| I\|D | double | 1e-15 / 1e-14 | 1e-15 / 2e-14 | 1e-15 / 4e-14 | 5e-16 / 9e-16 | 9e-16 / 5e-15 | 8e-16 / 5e-15 |
| I\|D | float | 6e-07 / 1e-05 | 5e-07 / 8e-06 | 5e-07 / 2e-05 | 2e-07 / 7e-07 | 5e-07 / 3e-06 | 6e-07 / 3e-06 |
| H\|F | double | 2e-15 / 2e-14 | 1e-15 / 1e-14 | 1e-15 / 3e-14 | 4e-16 / 1e-15 | 6e-16 / 3e-15 | 5e-16 / 3e-15 |
| H\|F | float | 6e-07 / 1e-05 | 5e-07 / 6e-06 | 5e-07 / 1e-05 | 1e-07 / 4e-07 | 3e-07 / 2e-06 | 4e-07 / 2e-06 |
| G\|G | double | 2e-15 / 1e-14 | 9e-16 / 6e-15 | 2e-15 / 1e-14 | 5e-16 / 7e-16 | 5e-16 / 9e-16 | 5e-16 / 9e-16 |
| G\|G | float | 6e-07 / 6e-06 | 7e-07 / 3e-06 | 1e-06 / 7e-06 | 2e-07 / 5e-07 | 3e-07 / 7e-07 | 3e-07 / 7e-07 |

The PURE kernels are as accurate as the Cartesian kernels with a transform: different centers within
a few x either way (the largest, about 2e-14 in double and 8e-6 in float for H|D, G|F and H|F on
physical inputs, are matched by the HRR kernel + transform within about 2x); same center equal or more accurate (the Gaunt form never forms the Cartesian
values whose differences the transform takes).

### 6.9 Generation and compile cost

Per kernel, one process each, on an otherwise idle core (`taskset`); compile with the timing flags;
`.text` size of the object file:

| pair | generation, s: PURE / VRR / HRR | GCC compile, s: PURE / VRR / HRR | clang compile, s: PURE / VRR / HRR | GCC .text, KB: PURE / VRR / HRR |
| --- | --- | --- | --- | --- |
| P\|S | 0.2 / 0.2 / – | 0.3 / 0.2 / – | 0.1 / 0.1 / – | 19 / 15 / – |
| D\|S | 0.2 / 0.2 / – | 0.4 / 0.3 / – | 0.2 / 0.2 / – | 26 / 16 / – |
| P\|P | 0.3 / 0.2 / 0.2 | 0.4 / 0.3 / 0.2 | 0.2 / 0.2 / 0.1 | 26 / 17 / 14 |
| F\|S | 0.3 / 0.2 / – | 0.5 / 0.4 / – | 0.2 / 0.2 / – | 33 / 22 / – |
| D\|P | 0.4 / 0.3 / 0.2 | 0.6 / 0.4 / 0.3 | 0.3 / 0.2 / 0.1 | 42 / 28 / 17 |
| G\|S | 0.4 / 0.3 / – | 0.7 / 0.5 / – | 0.3 / 0.2 / – | 47 / 30 / – |
| F\|P | 0.6 / 0.3 / 0.3 | 1.1 / 0.8 / 0.4 | 0.3 / 0.3 / 0.2 | 69 / 45 / 24 |
| D\|D | 0.6 / 0.4 / 0.4 | 1.3 / 0.9 / 0.5 | 0.4 / 0.3 / 0.2 | 77 / 57 / 29 |
| H\|S | 0.5 / 0.4 / – | 1.0 / 0.8 / – | 0.3 / 0.3 / – | 70 / 48 / – |
| G\|P | 0.8 / 0.5 / 0.4 | 2.0 / 1.2 / 0.6 | 0.5 / 0.4 / 0.2 | 112 / 70 / 32 |
| F\|D | 1.1 / 0.7 / 0.6 | 2.7 / 1.8 / 0.8 | 0.6 / 0.5 / 0.3 | 138 / 97 / 44 |
| I\|S | 0.8 / 0.6 / – | 1.5 / 1.2 / – | 0.5 / 0.4 / – | 99 / 71 / – |
| H\|P | 1.2 / 0.7 / 0.6 | 3.3 / 2.2 / 0.9 | 0.8 / 0.6 / 0.3 | 165 / 112 / 47 |
| G\|D | 1.8 / 1.1 / 1.0 | 5.4 / 3.4 / 1.3 | 1.0 / 0.8 / 0.5 | 223 / 158 / 65 |
| F\|F | 2.3 / 1.3 / 1.1 | 6.1 / 4.5 / 1.5 | 1.1 / 1.0 / 0.6 | 249 / 199 / 68 |
| J\|S | 1.1 / 0.8 / – | 2.3 / 1.7 / – | 0.6 / 0.5 / – | 144 / 101 / – |
| I\|P | 1.8 / 1.0 / 0.8 | 5.8 / 3.3 / 1.3 | 1.0 / 0.8 / 0.5 | 240 / 159 / 64 |
| H\|D | 2.6 / 1.5 / 1.2 | 9.8 / 5.9 / 1.9 | 1.4 / 1.2 / 0.6 | 332 / 236 / 80 |
| G\|F | 3.1 / 2.0 / 1.7 | 14.4 / 7.5 / 2.6 | 1.8 / 1.7 / 0.8 | 400 / 300 / 102 |
| K\|S | 3.4 / 1.1 / – | 3.7 / 2.4 / – | 0.8 / 0.6 / – | 200 / 144 / – |
| J\|P | 2.6 / 1.4 / 1.1 | 10.0 / 4.9 / 1.7 | 1.4 / 1.0 / 0.6 | 344 / 217 / 81 |
| I\|D | 3.6 / 2.0 / 1.7 | 16.4 / 9.5 / 2.9 | 2.0 / 1.9 / 0.9 | 461 / 327 / 112 |
| H\|F | 4.5 / 2.8 / 2.5 | 26.3 / 13.6 / 3.9 | 2.5 / 2.3 / 1.1 | 567 / 424 / 140 |
| G\|G | 4.8 / 3.5 / 3.2 | 35.1 / 18.4 / 5.5 | 2.7 / 2.9 / 1.4 | 623 / 516 / 183 |
| P\|S same | 0.2 / 0.2 / – | 0.2 / 0.2 / – | 0.1 / 0.1 / – | 10 / 9 / – |
| D\|S same | 0.2 / 0.2 / – | 0.3 / 0.3 / – | 0.1 / 0.1 / – | 19 / 16 / – |
| P\|P same | 0.2 / 0.2 / 0.2 | 0.3 / 0.3 / 0.2 | 0.1 / 0.1 / 0.1 | 17 / 15 / 13 |
| F\|S same | 0.2 / 0.2 / – | 0.3 / 0.3 / – | 0.1 / 0.1 / – | 20 / 18 / – |
| D\|P same | 0.3 / 0.2 / 0.2 | 0.4 / 0.3 / 0.2 | 0.2 / 0.2 / 0.1 | 22 / 19 / 15 |
| G\|S same | 0.3 / 0.3 / – | 0.4 / 0.4 / – | 0.1 / 0.2 / – | 24 / 22 / – |
| F\|P same | 0.4 / 0.3 / 0.2 | 0.5 / 0.5 / 0.3 | 0.2 / 0.2 / 0.2 | 35 / 28 / 21 |
| D\|D same | 0.4 / 0.3 / 0.2 | 0.6 / 0.5 / 0.4 | 0.2 / 0.2 / 0.2 | 38 / 30 / 22 |
| H\|S same | 0.4 / 0.4 / – | 0.4 / 0.5 / – | 0.2 / 0.2 / – | 28 / 30 / – |
| G\|P same | 0.6 / 0.5 / 0.2 | 0.8 / 0.7 / 0.5 | 0.3 / 0.3 / 0.2 | 50 / 40 / 29 |
| F\|D same | 0.8 / 0.6 / 0.2 | 1.1 / 0.9 / 0.5 | 0.3 / 0.3 / 0.2 | 67 / 47 / 33 |
| I\|S same | 0.6 / 0.6 / – | 0.5 / 0.8 / – | 0.2 / 0.3 / – | 34 / 44 / – |
| H\|P same | 0.9 / 0.8 / 0.2 | 1.0 / 1.2 / 0.7 | 0.3 / 0.4 / 0.2 | 66 / 58 / 39 |
| G\|D same | 1.2 / 1.1 / 0.2 | 1.5 / 1.5 / 0.9 | 0.5 / 0.5 / 0.3 | 95 / 71 / 46 |
| F\|F same | 1.1 / 1.3 / 0.2 | 1.4 / 1.7 / 0.9 | 0.4 / 0.5 / 0.3 | 86 / 74 / 49 |
| J\|S same | 0.8 / 1.1 / – | 0.6 / 1.1 / – | 0.2 / 0.4 / – | 41 / 63 / – |
| I\|P same | 1.2 / 1.7 / 0.2 | 1.3 / 1.9 / 1.0 | 0.4 / 0.5 / 0.3 | 81 / 81 / 51 |
| H\|D same | 1.7 / 2.4 / 0.2 | 2.2 / 2.6 / 1.3 | 0.6 / 0.7 / 0.4 | 124 / 101 / 63 |
| G\|F same | 2.0 / 3.0 / 0.2 | 2.9 / 3.2 / 1.5 | 0.7 / 0.7 / 0.4 | 152 / 108 / 64 |
| K\|S same | 1.0 / 2.0 / – | 0.7 / 1.6 / – | 0.3 / 0.5 / – | 49 / 82 / – |
| J\|P same | 1.6 / 3.5 / 0.3 | 1.6 / 3.1 / 1.4 | 0.5 / 0.8 / 0.4 | 98 / 115 / 63 |
| I\|D same | 2.3 / 5.5 / 0.3 | 3.0 / 4.9 / 2.1 | 0.7 / 1.0 / 0.6 | 156 / 140 / 78 |
| H\|F same | 2.7 / 7.1 / 0.3 | 4.0 / 6.6 / 2.8 | 0.9 / 1.3 / 0.7 | 182 / 158 / 88 |
| G\|G same | 2.5 / 8.0 / 0.3 | 3.2 / 7.3 / 3.1 | 0.8 / 1.4 / 0.8 | 150 / 165 / 92 |

### 6.10 All rounds with 192-point batches

**What was run.** All Cartesian kernels used in production were timed again in one sweep: the 80
kernels with LA >= LB and 1 <= LA + LB <= 8 (VRR and HRR, different and same center; S|S left out,
LA < LB not run), float and double, nprim = 1, 2, 10, both compilers, 5 repeats with layouts. The
variants are each round's generator as committed and the ablations of round 2's sweep:

| variant | generator |
| --- | --- |
| `orig` | the original generator (`f15df00`) |
| `ng1` | round 1 (`6443db9`) |
| `ng2` | round 2 (`06e78a7`) |
| `ng3` | round 3 (`5333338`; new variant of `sweep.py`) |
| `ng` | round 4 (`9c730a9`); the working tree, whose Cartesian kernels are byte-identical to round 4's and are the Cartesian kernels of round 5 |
| `ng_untiled`, `ng_alg`, `ng_greedy` | the current generator without tiles; without tiles and statement order; with the greedy order for every body |

The same binaries were timed with 192-point batches (128,064 points per timing) and with 128-point
batches (128,000 points), so the two batch sizes compare identical code. Raw data and the full
`summarize.py --detail` output (every kernel, every variant, speedups ± sd) per compiler and batch
size: `bench/results/zen5/round5/all_rounds/`.

**Speedup of each round over the original kernels, 192-point batches** (time of the original kernel /
time of the round's kernel, geometric mean over the kernels of each group; "all": with [min .. max]).
GCC 15.2:

| round | kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| round 1 | VRR | 1.78 | 1.73 | 1.56 | 1.81 | 1.75 | 1.57 |
| round 1 | HRR | 1.11 | 1.11 | 1.03 | 1.13 | 1.12 | 1.02 |
| round 1 | VRR same-center | 1.00 | 1.01 | 0.98 | 1.04 | 1.01 | 0.96 |
| round 1 | HRR same-center | 1.02 | 1.01 | 0.98 | 1.01 | 1.00 | 0.94 |
| round 1 | **all** | 1.22 [0.91 .. 4.83] | 1.21 [0.95 .. 4.73] | 1.14 [0.85 .. 4.34] | 1.24 [0.86 .. 4.78] | 1.21 [0.93 .. 4.96] | 1.12 [0.83 .. 4.51] |
| round 2 | VRR | 2.82 | 2.76 | 2.64 | 2.88 | 2.81 | 2.68 |
| round 2 | HRR | 1.69 | 1.63 | 1.75 | 1.72 | 1.68 | 1.71 |
| round 2 | VRR same-center | 1.06 | 1.04 | 1.36 | 1.10 | 1.05 | 1.29 |
| round 2 | HRR same-center | 1.20 | 1.19 | 1.25 | 1.17 | 1.18 | 1.19 |
| round 2 | **all** | 1.60 [0.86 .. 7.82] | 1.56 [0.91 .. 7.95] | 1.72 [0.88 .. 9.43] | 1.62 [0.91 .. 8.60] | 1.59 [0.78 .. 9.38] | 1.67 [0.70 .. 10.14] |
| round 3 | VRR | 2.80 | 2.75 | 2.65 | 2.93 | 2.83 | 2.70 |
| round 3 | HRR | 1.68 | 1.61 | 1.75 | 1.72 | 1.67 | 1.69 |
| round 3 | VRR same-center | 1.05 | 1.76 | 4.69 | 1.12 | 1.74 | 4.45 |
| round 3 | HRR same-center | 1.54 | 1.86 | 3.05 | 1.53 | 1.90 | 3.08 |
| round 3 | **all** | 1.67 [0.92 .. 7.88] | 2.00 [0.96 .. 8.45] | 2.98 [0.97 .. 8.95] | 1.73 [0.92 .. 8.63] | 2.03 [1.03 .. 9.22] | 2.93 [0.85 .. 10.91] |
| round 4 (= round 5 Cartesian) | VRR | 2.94 | 2.88 | 2.70 | 3.05 | 2.95 | 2.79 |
| round 4 (= round 5 Cartesian) | HRR | 1.93 | 1.89 | 1.91 | 1.97 | 1.96 | 1.85 |
| round 4 (= round 5 Cartesian) | VRR same-center | 1.06 | 1.77 | 4.79 | 1.12 | 1.73 | 4.74 |
| round 4 (= round 5 Cartesian) | HRR same-center | 1.53 | 1.87 | 3.11 | 1.53 | 1.91 | 3.27 |
| round 4 (= round 5 Cartesian) | **all** | 1.75 [0.75 .. 7.94] | 2.10 [1.00 .. 8.01] | 3.08 [1.00 .. 9.28] | 1.80 [0.92 .. 9.38] | 2.12 [1.05 .. 9.57] | 3.11 [0.84 .. 11.08] |

clang 22.1:

| round | kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| round 1 | VRR | 1.78 | 1.71 | 1.50 | 1.75 | 1.67 | 1.51 |
| round 1 | HRR | 1.24 | 1.29 | 1.24 | 1.26 | 1.29 | 1.24 |
| round 1 | VRR same-center | 1.00 | 0.99 | 0.98 | 1.02 | 1.00 | 0.98 |
| round 1 | HRR same-center | 1.01 | 1.02 | 1.03 | 1.01 | 0.99 | 0.95 |
| round 1 | **all** | 1.24 [0.90 .. 3.55] | 1.24 [0.96 .. 3.32] | 1.18 [0.86 .. 3.10] | 1.25 [0.87 .. 3.15] | 1.23 [0.91 .. 3.54] | 1.16 [0.80 .. 3.40] |
| round 2 | VRR | 2.70 | 2.54 | 2.44 | 2.65 | 2.59 | 2.62 |
| round 2 | HRR | 1.79 | 1.95 | 2.07 | 1.84 | 1.96 | 2.03 |
| round 2 | VRR same-center | 1.05 | 1.06 | 1.34 | 1.10 | 1.10 | 1.28 |
| round 2 | HRR same-center | 1.23 | 1.27 | 1.33 | 1.31 | 1.37 | 1.31 |
| round 2 | **all** | 1.60 [0.86 .. 6.33] | 1.61 [0.94 .. 6.07] | 1.75 [0.85 .. 6.27] | 1.64 [0.81 .. 6.15] | 1.67 [0.91 .. 6.19] | 1.75 [0.66 .. 6.52] |
| round 3 | VRR | 2.65 | 2.52 | 2.46 | 2.64 | 2.59 | 2.62 |
| round 3 | HRR | 1.79 | 1.93 | 2.09 | 1.83 | 1.95 | 2.02 |
| round 3 | VRR same-center | 1.09 | 1.94 | 5.11 | 1.10 | 1.99 | 5.06 |
| round 3 | HRR same-center | 1.60 | 1.92 | 3.53 | 1.69 | 2.09 | 3.73 |
| round 3 | **all** | 1.70 [0.95 .. 5.65] | 2.09 [1.00 .. 5.55] | 3.19 [0.96 .. 9.52] | 1.73 [0.87 .. 6.15] | 2.17 [1.02 .. 5.94] | 3.25 [0.81 .. 10.87] |
| round 4 (= round 5 Cartesian) | VRR | 2.85 | 2.66 | 2.59 | 2.86 | 2.70 | 2.78 |
| round 4 (= round 5 Cartesian) | HRR | 2.10 | 2.25 | 2.35 | 2.16 | 2.25 | 2.33 |
| round 4 (= round 5 Cartesian) | VRR same-center | 1.10 | 1.95 | 5.23 | 1.10 | 2.00 | 5.37 |
| round 4 (= round 5 Cartesian) | HRR same-center | 1.60 | 1.93 | 3.55 | 1.69 | 2.09 | 3.91 |
| round 4 (= round 5 Cartesian) | **all** | 1.79 [0.90 .. 6.76] | 2.20 [1.02 .. 5.88] | 3.34 [0.97 .. 9.40] | 1.83 [0.87 .. 7.06] | 2.26 [1.02 .. 7.15] | 3.50 [0.89 .. 10.99] |

Every kernel of every round and both precisions: sections 8.18 and 8.19; the same table with
128-point batches: section 8.20. Over all 80 kernels the round 4 (= round 5 Cartesian) kernels are
1.75 / 2.10 / 3.08x (GCC, double, nprim = 1 / 2 / 10) and 1.79 / 2.20 / 3.34x (clang) faster than the
original ones with 192-point batches, against 1.65 / 1.99 / 3.12x and 1.72 / 2.06 / 3.34x with
128-point batches. The batch size changes the overall gains by a few percent because the original
kernels also become faster with 192 points (section 6.11). Two changes stand out:

* Round 2's tiles meant more for the same-center VRR kernels with 128 points (1.62x over the original
  at nprim = 10, GCC double) than with 192 points (1.36x): part of their gain was avoiding the
  power-of-two stride of the output, which the batch size now avoids for every kernel.
* Round 3's same-center HRR kernels gain more with 192 points (3.05–3.53x at nprim = 10, double,
  against 2.69–3.07x).

**Kernels slower than the original** with 192-point batches (round 4 kernels, both compilers, 960
cases): the slowest are HRR P|P same center (double, nprim = 1, GCC: 0.75x, one slow layout of five,
2.22 instead of 0.67–0.73 ns per point) and four small kernels in float at nprim = 10 (GCC: VRR F|S
0.84x, HRR P|P 0.86x, HRR D|P 0.87x, VRR D|S 0.94x; 0.90–1.00x with 128-point batches). The HRR
kernels are always tiled, and for these small ones the tile does not pay: their untiled variants are
faster (HRR P|P 5.96 instead of 7.70 ns per point, about as fast as the original). The two VRR
kernels already skip the tile at this size (output below `SNK_TILE_MIN_BYTES`); their differences
(about ± 10%) are within the spread of their timings. An untiled path for small HRR kernels, like the
VRR kernels' threshold, would remove the HRR cases; not done in this round.

**Ablations of the current generator** (time of the variant / time of the default `ng`, geometric
mean [min .. max] over the 80 kernels; > 1: the default is faster):

| compiler | batch | variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GCC 15.2 | 128 | `ng_untiled` (no tiles) | 1.05 [0.73 .. 1.69] | 1.29 [0.93 .. 2.77] | 2.18 [0.91 .. 10.01] | 1.11 [0.94 .. 1.77] | 1.35 [0.83 .. 2.62] | 2.00 [0.83 .. 10.85] |
| GCC 15.2 | 128 | `ng_alg` (no tiles, order 'end') | 1.22 [0.72 .. 2.58] | 1.48 [0.98 .. 3.05] | 2.41 [0.89 .. 9.47] | 1.18 [0.83 .. 1.96] | 1.45 [0.89 .. 2.56] | 2.14 [0.81 .. 9.69] |
| GCC 15.2 | 128 | `ng_greedy` (greedy order everywhere) | 1.00 [0.84 .. 1.42] | 1.00 [0.94 .. 1.11] | 0.98 [0.77 .. 1.11] | 1.02 [0.93 .. 1.49] | 1.01 [0.82 .. 1.19] | 0.99 [0.82 .. 1.41] |
| GCC 15.2 | 192 | `ng_untiled` (no tiles) | 1.10 [0.73 .. 1.67] | 1.34 [0.92 .. 2.60] | 2.13 [0.87 .. 8.88] | 1.13 [0.93 .. 1.70] | 1.35 [0.92 .. 2.39] | 2.14 [0.77 .. 9.66] |
| GCC 15.2 | 192 | `ng_alg` (no tiles, order 'end') | 1.18 [0.73 .. 1.92] | 1.44 [0.97 .. 2.58] | 2.29 [0.88 .. 8.84] | 1.20 [0.91 .. 1.92] | 1.44 [0.91 .. 2.58] | 2.27 [0.73 .. 9.66] |
| GCC 15.2 | 192 | `ng_greedy` (greedy order everywhere) | 1.00 [0.72 .. 1.57] | 1.00 [0.92 .. 1.20] | 0.98 [0.78 .. 1.08] | 1.02 [0.92 .. 1.49] | 1.00 [0.90 .. 1.19] | 0.99 [0.76 .. 1.15] |
| clang 22.1 | 128 | `ng_untiled` (no tiles) | 1.08 [0.87 .. 1.65] | 1.30 [0.94 .. 2.70] | 2.22 [0.87 .. 9.01] | 1.08 [0.82 .. 1.69] | 1.36 [0.91 .. 2.96] | 2.13 [0.83 .. 9.99] |
| clang 22.1 | 128 | `ng_alg` (no tiles, order 'end') | 1.29 [0.84 .. 3.00] | 1.52 [0.93 .. 3.56] | 2.53 [0.87 .. 10.58] | 1.25 [0.84 .. 2.39] | 1.56 [0.92 .. 3.49] | 2.39 [0.81 .. 10.60] |
| clang 22.1 | 128 | `ng_greedy` (greedy order everywhere) | 1.01 [0.94 .. 1.56] | 1.01 [0.95 .. 1.36] | 0.98 [0.79 .. 1.10] | 1.03 [0.94 .. 1.51] | 1.01 [0.94 .. 1.39] | 0.99 [0.83 .. 1.26] |
| clang 22.1 | 192 | `ng_untiled` (no tiles) | 1.09 [0.87 .. 1.99] | 1.35 [0.95 .. 2.95] | 2.17 [0.79 .. 9.08] | 1.11 [0.91 .. 1.92] | 1.36 [0.95 .. 2.85] | 2.27 [0.81 .. 10.38] |
| clang 22.1 | 192 | `ng_alg` (no tiles, order 'end') | 1.26 [0.89 .. 2.25] | 1.53 [0.94 .. 3.07] | 2.45 [0.82 .. 9.33] | 1.29 [0.85 .. 2.47] | 1.57 [0.94 .. 3.17] | 2.52 [0.80 .. 11.05] |
| clang 22.1 | 192 | `ng_greedy` (greedy order everywhere) | 1.01 [0.88 .. 1.61] | 1.01 [0.95 .. 1.39] | 0.99 [0.87 .. 1.09] | 1.03 [0.94 .. 1.55] | 1.01 [0.80 .. 1.36] | 1.00 [0.83 .. 1.17] |

The tiles still pay with 192-point batches: without them the kernels take 1.10 / 1.34 / 2.13x the time
(GCC, double, nprim = 1 / 2 / 10), about as with 128-point batches (1.05 / 1.29 / 2.18x). The greedy
order of every body is neutral on average (0.98–1.03x), as in round 2. Cases in which the untiled
variant is more than 10% faster than the default (both compilers, 960 cases per batch size):

* 128-point batches: untiled more than 10% faster in 19 of 960 cases; largest: VRR F\|S same double n=1 (gcc) 1.37x, HRR G\|G same float n=1 (clang) 1.22x, VRR D\|P float n=10 (gcc) 1.21x, HRR D\|P float n=10 (clang) 1.21x
* 192-point batches: untiled more than 10% faster in 22 of 960 cases; largest: VRR F\|S same double n=1 (gcc) 1.38x, HRR P\|P float n=10 (gcc) 1.29x, VRR G\|S double n=10 (clang) 1.27x, VRR I\|D double n=1 (gcc) 1.23x

**Accuracy** of every variant (worst relative error over all kernels and nprim, consistent random
and physical inputs, 192-point runs): unchanged by the batch size, and the same for every round.

| compiler | precision | orig | ng1 | ng2 | ng3 | ng | ng_untiled | ng_alg | ng_greedy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GCC 15.2 | double | 8.8e-15 | 8.0e-15 | 1.0e-14 | 1.0e-14 | 1.0e-14 | 8.2e-15 | 8.2e-15 | 1.0e-14 |
| GCC 15.2 | float | 3.9e-06 | 5.0e-06 | 4.8e-06 | 4.8e-06 | 4.9e-06 | 4.9e-06 | 4.4e-06 | 4.9e-06 |
| clang 22.1 | double | 7.0e-15 | 6.6e-15 | 1.1e-14 | 1.1e-14 | 6.1e-15 | 7.4e-15 | 6.1e-15 | 6.1e-15 |
| clang 22.1 | float | 3.9e-06 | 4.9e-06 | 5.1e-06 | 5.1e-06 | 4.8e-06 | 4.8e-06 | 4.8e-06 | 4.8e-06 |

### 6.11 The original kernels and round 5 at 128 and 192 points

Three comparisons, as requested:

1. the original kernels with 128-point batches against the same kernels with 192-point batches;
2. the original kernels with 128-point batches against the fastest round 5 kernel with 192-point
   batches: what a host gains by moving from the original setup to round 5 and the new batch size;
3. the original kernels with 192-point batches against the fastest round 5 kernel with 192-point
   batches: the gain of the kernels alone.

**(1) The original kernels, 128 vs 192 points** (time per grid point with 128-point batches / with
192-point batches, geometric mean [min .. max]; > 1: faster with 192 points; from the Cartesian sweep
of section 6.10, the same binaries at both sizes):

| compiler | kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GCC 15.2 | VRR | 1.01 [0.84 .. 1.09] | 1.02 [0.93 .. 1.19] | 1.04 [0.86 .. 1.32] | 0.99 [0.81 .. 1.20] | 1.00 [0.83 .. 1.05] | 0.98 [0.86 .. 1.09] |
| GCC 15.2 | HRR | 1.17 [0.88 .. 1.49] | 1.14 [0.89 .. 1.36] | 1.12 [0.96 .. 1.37] | 1.00 [0.91 .. 1.08] | 1.01 [0.91 .. 1.05] | 1.00 [0.84 .. 1.05] |
| GCC 15.2 | VRR same-center | 1.32 [0.55 .. 2.66] | 1.35 [0.93 .. 2.38] | 1.24 [0.89 .. 1.93] | 1.05 [0.86 .. 1.31] | 1.06 [0.97 .. 1.20] | 0.95 [0.69 .. 1.12] |
| GCC 15.2 | HRR same-center | 1.40 [0.63 .. 2.40] | 1.34 [0.84 .. 2.03] | 1.13 [0.93 .. 1.39] | 0.98 [0.78 .. 1.09] | 0.99 [0.84 .. 1.06] | 0.93 [0.85 .. 1.08] |
| GCC 15.2 | **all** | 1.20 [0.55 .. 2.66] | 1.20 [0.84 .. 2.38] | 1.13 [0.86 .. 1.93] | 1.01 [0.78 .. 1.31] | 1.02 [0.83 .. 1.20] | 0.96 [0.69 .. 1.12] |
| clang 22.1 | VRR | 1.00 [0.92 .. 1.11] | 1.02 [0.91 .. 1.12] | 1.04 [0.92 .. 1.18] | 1.03 [0.93 .. 1.20] | 1.02 [0.86 .. 1.14] | 0.99 [0.79 .. 1.11] |
| clang 22.1 | HRR | 1.14 [0.95 .. 1.33] | 1.09 [0.95 .. 1.22] | 1.06 [0.98 .. 1.23] | 0.99 [0.90 .. 1.08] | 1.00 [0.89 .. 1.08] | 1.00 [0.90 .. 1.07] |
| clang 22.1 | VRR same-center | 1.35 [0.57 .. 2.76] | 1.34 [0.83 .. 2.40] | 1.22 [0.76 .. 1.94] | 1.03 [0.84 .. 1.28] | 1.05 [0.92 .. 1.17] | 0.98 [0.64 .. 1.14] |
| clang 22.1 | HRR same-center | 1.52 [0.83 .. 2.35] | 1.38 [0.91 .. 1.94] | 1.13 [0.98 .. 1.34] | 0.97 [0.86 .. 1.11] | 0.96 [0.86 .. 1.08] | 0.93 [0.85 .. 1.03] |
| clang 22.1 | **all** | 1.22 [0.57 .. 2.76] | 1.19 [0.83 .. 2.40] | 1.11 [0.76 .. 1.94] | 1.01 [0.84 .. 1.28] | 1.01 [0.86 .. 1.17] | 0.98 [0.64 .. 1.14] |

Every kernel: section 8.21. In double the original kernels are 1.11–1.22x faster with 192-point
batches overall, the same-center ones 1.13–1.52x (up to 2.8x for the large pairs at nprim = 1); the
different-center VRR kernels hardly change (1.00–1.04x). In float the batch size makes no difference
on average (0.93–1.06x per group). Not every kernel gains: the small same-center kernels whose call
(outputs and inputs) fits in the 48 KB L1 with 128 points but not with 192 lose 1.15–1.8x (VRR D|D:
0.55x, F|P 0.64x, G|P 0.86x in double at nprim = 1; F|D 0.64–0.69x, H|P 0.69–0.73x in float at
nprim = 10), because their outputs no longer stay in L1 from one call to the next (section 6.7,
capacity). The kernels of every round gain about as much (time with 128 points / time with 192
points, all 80 kernels):

| compiler | kernels of | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GCC 15.2 | the original generator | 1.20 [0.55 .. 2.66] | 1.20 [0.84 .. 2.38] | 1.13 [0.86 .. 1.93] | 1.01 [0.78 .. 1.31] | 1.02 [0.83 .. 1.20] | 0.96 [0.69 .. 1.12] |
| GCC 15.2 | round 1 | 1.26 [0.57 .. 2.74] | 1.24 [0.82 .. 2.53] | 1.14 [0.83 .. 1.98] | 1.01 [0.78 .. 1.36] | 1.03 [0.82 .. 1.20] | 0.95 [0.64 .. 1.19] |
| GCC 15.2 | round 2 | 1.28 [0.55 .. 2.78] | 1.24 [0.89 .. 2.66] | 1.05 [0.92 .. 1.42] | 1.03 [0.70 .. 1.31] | 1.03 [0.83 .. 1.21] | 1.02 [0.82 .. 1.34] |
| GCC 15.2 | round 3 | 1.28 [0.60 .. 2.89] | 1.26 [0.83 .. 2.78] | 1.12 [0.91 .. 1.81] | 1.03 [0.88 .. 1.33] | 1.01 [0.85 .. 1.18] | 1.01 [0.82 .. 1.37] |
| GCC 15.2 | round 4 (= round 5 Cartesian) | 1.28 [0.62 .. 2.97] | 1.26 [0.85 .. 2.77] | 1.12 [0.78 .. 1.85] | 1.03 [0.89 .. 1.34] | 1.02 [0.90 .. 1.26] | 1.01 [0.83 .. 1.14] |
| clang 22.1 | the original generator | 1.22 [0.57 .. 2.76] | 1.19 [0.83 .. 2.40] | 1.11 [0.76 .. 1.94] | 1.01 [0.84 .. 1.28] | 1.01 [0.86 .. 1.17] | 0.98 [0.64 .. 1.14] |
| clang 22.1 | round 1 | 1.25 [0.62 .. 2.75] | 1.22 [0.80 .. 2.49] | 1.12 [0.80 .. 2.02] | 1.01 [0.87 .. 1.25] | 1.02 [0.70 .. 1.20] | 0.96 [0.60 .. 1.12] |
| clang 22.1 | round 2 | 1.24 [0.63 .. 2.93] | 1.20 [0.78 .. 2.62] | 1.04 [0.70 .. 1.36] | 1.02 [0.86 .. 1.25] | 1.03 [0.82 .. 1.20] | 1.00 [0.80 .. 1.31] |
| clang 22.1 | round 3 | 1.26 [0.60 .. 2.92] | 1.26 [0.86 .. 2.81] | 1.12 [0.70 .. 1.87] | 1.02 [0.83 .. 1.25] | 1.02 [0.87 .. 1.26] | 1.01 [0.83 .. 1.16] |
| clang 22.1 | round 4 (= round 5 Cartesian) | 1.28 [0.60 .. 2.96] | 1.27 [0.86 .. 2.83] | 1.11 [0.77 .. 1.84] | 1.02 [0.84 .. 1.23] | 1.02 [0.82 .. 1.26] | 1.01 [0.84 .. 1.15] |

**(2), (3) The original kernels vs the fastest round 5 kernel.** Per pair (LA >= LB, 24 pairs per
center): "original" is the faster of the original VRR and HRR kernels, "round 5" the fastest of the
PURE kernel and the round 4 (= round 5 Cartesian) VRR and HRR kernels, as a host choosing per (pair,
nprim) by timing would pick. All five kernels of a pair are in the same binary (the PURE binaries of
section 6.2, which also hold the original and round 4 kernels), timed with 192-point batches and again
with 128-point batches. The PURE kernels deliver integrals over pure functions, which the host
otherwise gets by transforming its contracted Cartesian matrices; that transform is not counted.

(2) The original kernels at 128 points / the fastest round 5 kernel at 192 points (time per grid
point; geometric mean [min .. max] over the 24 pairs):

| kernels | compiler | precision | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 2.16 [1.05 .. 4.26] | 2.14 [1.08 .. 3.80] | 3.24 [1.36 .. 6.34] |
| different centers | GCC 15.2 | float | 1.95 [1.05 .. 3.68] | 1.97 [1.07 .. 3.70] | 2.95 [1.19 .. 5.77] |
| different centers | clang 22.1 | double | 2.26 [1.03 .. 3.47] | 2.57 [1.06 .. 4.00] | 3.75 [1.20 .. 7.39] |
| different centers | clang 22.1 | float | 2.11 [1.13 .. 2.94] | 2.36 [1.09 .. 3.68] | 3.62 [1.51 .. 7.77] |
| same center | GCC 15.2 | double | 1.99 [0.81 .. 4.45] | 2.38 [1.07 .. 4.77] | 3.78 [2.34 .. 7.04] |
| same center | GCC 15.2 | float | 1.39 [0.92 .. 3.54] | 1.99 [1.09 .. 4.48] | 3.48 [2.26 .. 10.07] |
| same center | clang 22.1 | double | 2.51 [0.86 .. 6.88] | 2.89 [1.11 .. 7.11] | 4.39 [2.75 .. 8.41] |
| same center | clang 22.1 | float | 1.65 [1.01 .. 4.83] | 2.37 [1.29 .. 6.47] | 4.15 [2.48 .. 9.55] |

(3) The original kernels at 192 points / the fastest round 5 kernel at 192 points:

| kernels | compiler | precision | nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- |
| different centers | GCC 15.2 | double | 1.95 [1.07 .. 3.21] | 1.94 [1.03 .. 3.97] | 2.99 [1.41 .. 6.09] |
| different centers | GCC 15.2 | float | 1.94 [1.01 .. 3.46] | 1.93 [1.02 .. 3.59] | 2.95 [1.21 .. 5.54] |
| different centers | clang 22.1 | double | 2.07 [0.94 .. 3.13] | 2.41 [0.99 .. 3.55] | 3.52 [1.05 .. 6.75] |
| different centers | clang 22.1 | float | 2.12 [1.03 .. 3.31] | 2.36 [1.02 .. 3.60] | 3.69 [1.58 .. 7.12] |
| same center | GCC 15.2 | double | 1.48 [1.02 .. 3.54] | 1.92 [1.12 .. 4.02] | 3.40 [2.36 .. 5.61] |
| same center | GCC 15.2 | float | 1.34 [0.96 .. 3.59] | 1.94 [1.14 .. 4.40] | 3.65 [2.37 .. 9.47] |
| same center | clang 22.1 | double | 1.81 [0.95 .. 5.33] | 2.31 [1.09 .. 5.62] | 4.03 [2.67 .. 7.35] |
| same center | clang 22.1 | float | 1.59 [0.94 .. 4.86] | 2.29 [1.19 .. 6.40] | 4.32 [2.64 .. 10.09] |

Every pair: sections 8.22 and 8.23. Moving from the original kernels with 128-point batches to the
round 5 kernels with 192-point batches makes the integrals 1.4–2.5x faster at nprim = 1, 2.0–2.9x at
nprim = 2 and 2.9–4.4x at nprim = 10 (geometric means); the kernels alone (both at 192 points) account
for 1.3–2.1x, 1.9–2.4x and 2.9–4.3x. The difference is the batch size's gain for the original kernels,
mostly the same-center ones in double (comparison 1). With both at 192 points, no pair is more than
6% slower than the original kernels (D|S, D|P, G|P at nprim = 1, D|S also at nprim = 2 with 0.99x;
within the spread of the timings; minimum 0.94x). Against the original kernels at 128 points, the
small same-center pairs P|P, D|P, F|P and D|D at nprim = 1 are slower (0.81–0.97x, mostly in double):
the capacity effect of comparison 1, which no round 5 kernel escapes at 192 points.

Which round 5 kernel is the fastest (cases over 24 pairs x 2 precisions x 3 nprim x 2 compilers per
center; `pure` = PURE kernel, `ng:VRR` / `ng:HRR` = round 4 Cartesian kernels):

* different centers: `pure` 155, `ng:VRR` 99, `ng:HRR` 34 of 288
* same center: `pure` 223, `ng:VRR` 30, `ng:HRR` 35 of 288

Consistency check: the original kernels were timed both in the Cartesian sweep and in the PURE
binaries; their times agree to 1–2% in the geometric mean (individual kernels within the layout
spread):

* GCC 15.2, 128-point batches: PURE binaries / Cartesian sweep, original kernels: geometric mean 1.021 [0.77 .. 1.43] (480 cases)
* GCC 15.2, 192-point batches: PURE binaries / Cartesian sweep, original kernels: geometric mean 1.014 [0.77 .. 1.44] (480 cases)
* clang 22.1, 128-point batches: PURE binaries / Cartesian sweep, original kernels: geometric mean 1.012 [0.70 .. 1.78] (480 cases)
* clang 22.1, 192-point batches: PURE binaries / Cartesian sweep, original kernels: geometric mean 1.010 [0.83 .. 1.26] (480 cases)

## 7. Discussion and next steps

* **Answer to the question of the round.** A scheme that computes the integrals directly over pure
  functions exists, is exact, vectorizes over grid points like the other kernels and keeps their
  interface. On Zen 5 it is faster where its new per-primitive structure saves operations (different
  centers with contracted pairs: 1.02–2.94x at nprim = 10, every case) and, by less, where the round 4
  kernels were limited by memory traffic (same center: 1.03–1.51x in the geometric mean with
  192-point batches; 1.5–4x for the large pairs with 128-point batches). It is not faster in every
  case: different-center pairs at nprim = 1 are up to 2x slower (0.4–1.2x), because the Cartesian kernels there are compute-bound and the in-kernel
  back-rotation adds work, registers and setup (section 6.6). The largest single gain for the
  low-% kernels came from the batch size, not the basis (section 6.7). "At least as fast as today"
  holds per case when the host picks the faster kernel per (pair, nprim), which it already does
  between VRR and HRR kernels (section 6.2).
* **Host choice on this machine** (192-point batches, section 6.2): different centers: PURE at
  nprim >= 10 for every pair; at nprim = 2 for most pairs from D|D up with clang and for about half
  of them with GCC; Cartesian at nprim = 1 (VRR, or HRR for G|D, F|F, G|F, H|F, G|G). Same center:
  PURE for most pairs at every nprim with clang; with GCC for most pairs except F|D, G|D, G|F (and
  H|D, I|D at nprim >= 2), where the PURE kernels are 0.5–1.0x as fast.
* **Batch size and output leading dimension.** Three effects (section 6.7): power-of-two strides
  crowd the arrays of a call into few L1 sets; sizes that are not multiples of 64 cost alignment and
  tile overlap; and a call whose arrays exceed the L1 loses its outputs between calls, which costs the
  small same-center kernels up to 1.8x. 192-point batches are the best compromise for the benchmarks
  (best or within 1.2% of the best on average). For a host, two options keep the small working set of
  128 points or less and avoid the set conflicts: 64-point batches (the best size of the scan in
  double, within 2% in float), or 128-point batches stored with a padded stride of 192 (a
  leading-dimension argument in the kernels; not tried). Either should be measured in the host, which
  also reads the outputs after each call.
* **Register pressure in the fused PURE bodies.** An alternative for nprim = 1 is to run the tiled
  path (per primitive into the tile, then the finish), whose bodies are smaller, or to schedule the
  back-rotation one m-block at a time. Not tried; it addresses cause 3 of section 6.6 but not the
  extra operations.
* **Local-frame outputs (the largest remaining step, deferred by the user).** The back-rotation is
  about half of the work of a fused different-center PURE kernel (G|G: about 1,700 of 3,550
  operations). Returning the integrals of the pair's local-frame functions and letting the host apply
  W to its vectors in the contraction (two vector rotations per pair and grid point, O(l²) instead of
  O(l³)) would make the PURE kernels cheaper than the Cartesian ones at every nprim (G|G one primitive:
  about 1,850 operations vs 3,186). It needs an emitted per-pair W (or a routine applying it) and host
  changes.
* **Accumulation-bound tiles.** The `'sep'` tiles accumulate 82 values per primitive for 271
  operations (G|G), so loads and stores of the tile limit them (26–49% of peak in double at
  nprim = 10). Two primitives per tile pass (summing both before one accumulation) would halve that
  traffic; the same applies to the round 4 HRR kernels. A larger tile budget (32 KB) helped some
  pairs by 7–12% (section 6.6).
* **Cheaper `'sep'` finish.** The transverse expansion adds about 900 operations for G|G. In the pair
  frame A, B and P lie on the z axis, so the transverse factors are those of a same-center problem in
  2-D; a cylindrical form (products of cos/sin of the azimuth, as round 3's Gaunt form in 3-D) could
  replace part of the expansion and projection. Not tried.
* **Not done:** path search in the frames (round 4's search with the frames' costs), timing of LA < LB
  and multishell PURE kernels (both verified), the Xeon re-run of this generator.

## 8. Results for every pair

Mean ± standard deviation of 5 timings, ns per grid point; speedup = faster Cartesian / PURE; operations
per grid point and % of FMA peak (section 6.5). Sections 8.1–8.8: 192-point batches (with the original
kernels); 8.9–8.16: 128-point batches; 8.17: 120-point batches.

### 8.1 Different centers, GCC 15.2, double, 192-point batches

| pair | nprim | original (faster of VRR, HRR) | round 4 VRR | round 4 HRR | PURE | PURE over round 4 | ops per point, round 4 / PURE | % of FMA peak, round 4 / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.40 ± 0.14 | 0.36 ± 0.03 | – | 0.37 ± 0.02 | 0.98 ± 0.10 | 9 / 9 | 19% / 18% |
| P\|S | 2 | 0.76 ± 0.06 | 0.74 ± 0.06 | – | 0.94 ± 0.03 | 0.79 ± 0.06 | 21 / 37 | 21% / 29% |
| P\|S | 10 | 8.37 ± 0.52 | 8.13 ± 0.50 | – | 5.81 ± 0.18 | 1.40 ± 0.10 | 117 / 85 | 11% / 11% |
| D\|S | 1 | 0.52 ± 0.05 | 0.48 ± 0.06 | – | 0.64 ± 0.03 | 0.75 ± 0.09 | 41 / 49 | 63% / 57% |
| D\|S | 2 | 1.05 ± 0.10 | 1.01 ± 0.09 | – | 1.35 ± 0.04 | 0.75 ± 0.07 | 88 / 89 | 65% / 49% |
| D\|S | 10 | 14.67 ± 2.24 | 13.16 ± 1.28 | – | 10.28 ± 0.39 | 1.28 ± 0.13 | 464 / 233 | 26% / 17% |
| P\|P | 1 | 0.76 ± 0.05 | 0.60 ± 0.06 | 0.90 ± 0.07 | 0.64 ± 0.03 | 0.94 ± 0.11 | 50 / 50 | 62% / 59% |
| P\|P | 2 | 1.58 ± 0.07 | 1.26 ± 0.07 | 1.60 ± 0.09 | 1.92 ± 0.05 | 0.66 ± 0.04 | 103 / 126 | 61% / 49% |
| P\|P | 10 | 16.71 ± 1.00 | 17.58 ± 0.45 | 15.86 ± 1.51 | 11.59 ± 0.49 | 1.37 ± 0.14 | 503 / 286 | 24% / 18% |
| F\|S | 1 | 1.18 ± 0.02 | 1.05 ± 0.01 | – | 1.39 ± 0.01 | 0.76 ± 0.01 | 100 / 120 | 71% / 64% |
| F\|S | 2 | 2.47 ± 0.03 | 2.16 ± 0.09 | – | 2.23 ± 0.09 | 0.97 ± 0.06 | 210 / 177 | 72% / 59% |
| F\|S | 10 | 22.69 ± 2.61 | 19.98 ± 0.52 | – | 16.04 ± 0.47 | 1.25 ± 0.05 | 1090 / 465 | 41% / 22% |
| D\|P | 1 | 2.29 ± 0.02 | 1.49 ± 0.11 | 1.95 ± 0.06 | 1.86 ± 0.04 | 0.80 ± 0.06 | 136 / 160 | 68% / 64% |
| D\|P | 2 | 4.14 ± 0.09 | 3.10 ± 0.07 | 3.28 ± 0.08 | 3.67 ± 0.05 | 0.84 ± 0.02 | 258 / 279 | 62% / 57% |
| D\|P | 10 | 28.90 ± 1.10 | 25.27 ± 1.42 | 23.99 ± 1.07 | 18.47 ± 0.25 | 1.30 ± 0.06 | 1234 / 607 | 38% / 24% |
| G\|S | 1 | 2.70 ± 0.04 | 2.13 ± 0.08 | – | 2.50 ± 0.04 | 0.85 ± 0.03 | 192 / 229 | 67% / 68% |
| G\|S | 2 | 5.56 ± 0.09 | 4.21 ± 0.03 | – | 3.78 ± 0.05 | 1.11 ± 0.02 | 399 / 307 | 71% / 60% |
| G\|S | 10 | 37.41 ± 1.05 | 29.76 ± 2.15 | – | 20.95 ± 0.97 | 1.42 ± 0.12 | 2055 / 811 | 51% / 29% |
| F\|P | 1 | 6.22 ± 0.15 | 2.98 ± 0.21 | 4.12 ± 0.19 | 3.99 ± 0.07 | 0.75 ± 0.05 | 264 / 324 | 66% / 60% |
| F\|P | 2 | 9.87 ± 0.15 | 6.27 ± 0.36 | 6.54 ± 0.12 | 6.24 ± 0.05 | 1.00 ± 0.06 | 499 / 510 | 59% / 61% |
| F\|P | 10 | 53.20 ± 0.97 | 39.42 ± 2.01 | 39.10 ± 1.78 | 25.48 ± 1.09 | 1.53 ± 0.10 | 2379 / 1078 | 45% / 31% |
| D\|D | 1 | 8.95 ± 0.12 | 3.61 ± 0.02 | 4.93 ± 0.50 | 4.81 ± 0.07 | 0.75 ± 0.01 | 354 / 442 | 73% / 68% |
| D\|D | 2 | 14.92 ± 0.15 | 7.88 ± 0.19 | 7.48 ± 0.30 | 7.34 ± 0.18 | 1.02 ± 0.05 | 607 / 583 | 60% / 59% |
| D\|D | 10 | 72.33 ± 1.32 | 47.05 ± 0.97 | 42.88 ± 1.31 | 28.87 ± 0.80 | 1.49 ± 0.06 | 2583 / 1191 | 45% / 31% |
| H\|S | 1 | 5.85 ± 0.20 | 3.82 ± 0.04 | – | 4.28 ± 0.05 | 0.89 ± 0.01 | 344 / 381 | 67% / 66% |
| H\|S | 2 | 11.86 ± 0.27 | 7.90 ± 0.03 | – | 5.63 ± 0.06 | 1.40 ± 0.02 | 709 / 479 | 67% / 63% |
| H\|S | 10 | 68.65 ± 1.43 | 46.01 ± 1.24 | – | 27.65 ± 2.79 | 1.66 ± 0.17 | 3629 / 1247 | 59% / 34% |
| G\|P | 1 | 11.70 ± 0.52 | 5.38 ± 0.18 | 7.05 ± 0.09 | 6.89 ± 0.18 | 0.78 ± 0.03 | 453 / 561 | 63% / 61% |
| G\|P | 2 | 19.87 ± 0.55 | 11.27 ± 0.06 | 11.89 ± 0.10 | 10.69 ± 0.14 | 1.05 ± 0.01 | 858 / 827 | 57% / 58% |
| G\|P | 10 | 101.13 ± 2.65 | 69.72 ± 0.71 | 61.31 ± 1.22 | 36.62 ± 1.97 | 1.67 ± 0.10 | 4098 / 1707 | 50% / 35% |
| F\|D | 1 | 16.35 ± 0.48 | 8.00 ± 0.14 | 8.61 ± 0.36 | 12.13 ± 0.11 | 0.66 ± 0.01 | 624 / 777 | 58% / 48% |
| F\|D | 2 | 25.86 ± 0.18 | 16.49 ± 0.20 | 13.58 ± 0.23 | 14.34 ± 0.19 | 0.95 ± 0.02 | 1062 / 999 | 58% / 52% |
| F\|D | 10 | 125.53 ± 6.26 | 84.16 ± 0.89 | 66.61 ± 2.38 | 41.06 ± 0.49 | 1.62 ± 0.06 | 4526 / 1943 | 51% / 35% |
| I\|S | 1 | 11.81 ± 0.28 | 6.18 ± 0.09 | – | 7.13 ± 0.14 | 0.87 ± 0.02 | 558 / 576 | 67% / 60% |
| I\|S | 2 | 24.24 ± 0.78 | 12.72 ± 0.10 | – | 8.43 ± 0.12 | 1.51 ± 0.03 | 1144 / 708 | 67% / 62% |
| I\|S | 10 | 142.91 ± 5.72 | 74.31 ± 1.56 | – | 35.89 ± 0.40 | 2.07 ± 0.05 | 5832 / 1852 | 58% / 38% |
| H\|P | 1 | 20.50 ± 0.42 | 8.83 ± 0.10 | 12.24 ± 1.13 | 12.86 ± 0.22 | 0.69 ± 0.01 | 734 / 932 | 62% / 54% |
| H\|P | 2 | 35.44 ± 0.36 | 19.15 ± 0.40 | 19.91 ± 1.57 | 19.47 ± 0.34 | 0.98 ± 0.03 | 1397 / 1238 | 54% / 47% |
| H\|P | 10 | 186.64 ± 4.03 | 116.10 ± 2.25 | 94.33 ± 2.88 | 53.08 ± 3.34 | 1.78 ± 0.12 | 6701 / 2534 | 53% / 36% |
| G\|D | 1 | 25.93 ± 0.22 | 15.86 ± 0.15 | 14.58 ± 0.52 | 18.91 ± 0.39 | 0.77 ± 0.03 | 998 / 1208 | 51% / 48% |
| G\|D | 2 | 42.83 ± 0.69 | 31.42 ± 0.53 | 22.13 ± 0.19 | 25.16 ± 0.64 | 0.88 ± 0.02 | 1696 / 1563 | 57% / 46% |
| G\|D | 10 | 229.61 ± 8.43 | 187.03 ± 12.93 | 103.44 ± 4.26 | 59.52 ± 0.36 | 1.74 ± 0.07 | 7256 / 2963 | 52% / 37% |
| F\|F | 1 | 30.83 ± 0.49 | 20.03 ± 0.29 | 18.00 ± 0.69 | 21.40 ± 0.18 | 0.84 ± 0.03 | 1243 / 1432 | 51% / 50% |
| F\|F | 2 | 49.36 ± 0.93 | 40.03 ± 0.98 | 27.50 ± 0.79 | 27.44 ± 0.24 | 1.00 ± 0.03 | 1976 / 1700 | 53% / 46% |
| F\|F | 10 | 256.85 ± 6.53 | 223.05 ± 15.55 | 138.37 ± 15.23 | 73.17 ± 3.87 | 1.89 ± 0.23 | 7768 / 3164 | 42% / 32% |
| J\|S | 1 | 21.60 ± 0.57 | 9.57 ± 0.13 | – | 11.46 ± 0.23 | 0.84 ± 0.02 | 801 / 822 | 62% / 53% |
| J\|S | 2 | 42.47 ± 1.15 | 19.26 ± 0.09 | – | 12.43 ± 0.26 | 1.55 ± 0.03 | 1638 / 1000 | 63% / 60% |
| J\|S | 10 | 230.93 ± 6.73 | 108.56 ± 2.78 | – | 47.67 ± 2.01 | 2.28 ± 0.11 | 8334 / 2568 | 57% / 40% |
| I\|P | 1 | 33.19 ± 0.68 | 16.10 ± 1.75 | 17.80 ± 0.69 | 24.14 ± 8.52 | 0.67 ± 0.25 | 1081 / 1382 | 50% / 43% |
| I\|P | 2 | 58.46 ± 0.34 | 31.28 ± 0.53 | 29.50 ± 0.17 | 26.76 ± 0.44 | 1.10 ± 0.02 | 2060 / 1751 | 52% / 49% |
| I\|P | 10 | 326.35 ± 15.68 | 209.80 ± 13.61 | 142.16 ± 3.06 | 67.49 ± 0.98 | 2.11 ± 0.05 | 9892 / 3543 | 52% / 39% |
| H\|D | 1 | 43.56 ± 1.09 | 24.36 ± 0.12 | 24.76 ± 0.77 | 29.58 ± 0.62 | 0.82 ± 0.02 | 1475 / 1810 | 45% / 46% |
| H\|D | 2 | 69.93 ± 1.58 | 47.23 ± 0.47 | 40.56 ± 4.73 | 35.21 ± 1.07 | 1.15 ± 0.14 | 2525 / 2280 | 46% / 48% |
| H\|D | 10 | 365.35 ± 4.58 | 294.47 ± 14.52 | 185.94 ± 18.57 | 89.32 ± 2.56 | 2.08 ± 0.22 | 10925 / 4216 | 44% / 35% |
| G\|F | 1 | 89.28 ± 2.65 | 30.91 ± 0.62 | 28.32 ± 0.57 | 36.30 ± 0.46 | 0.78 ± 0.02 | 1872 / 2167 | 49% / 44% |
| G\|F | 2 | 119.54 ± 1.25 | 58.51 ± 1.44 | 42.74 ± 0.82 | 45.97 ± 1.05 | 0.93 ± 0.03 | 2966 / 2588 | 52% / 42% |
| G\|F | 10 | 456.63 ± 12.81 | 278.61 ± 11.18 | 192.85 ± 13.72 | 98.85 ± 1.71 | 1.95 ± 0.14 | 11710 / 4628 | 45% / 35% |
| K\|S | 1 | 42.72 ± 9.98 | 13.58 ± 0.26 | – | 16.34 ± 0.74 | 0.83 ± 0.04 | 1160 / 1113 | 64% / 51% |
| K\|S | 2 | 72.65 ± 13.18 | 27.73 ± 0.07 | – | 18.28 ± 0.11 | 1.52 ± 0.01 | 2365 / 1342 | 63% / 55% |
| K\|S | 10 | 365.54 ± 14.91 | 156.74 ± 3.45 | – | 59.99 ± 1.19 | 2.61 ± 0.08 | 12005 / 3438 | 57% / 43% |
| J\|P | 1 | 51.86 ± 1.03 | 20.94 ± 0.27 | 24.71 ± 0.35 | 32.02 ± 1.07 | 0.65 ± 0.02 | 1502 / 1908 | 53% / 44% |
| J\|P | 2 | 92.35 ± 1.03 | 43.55 ± 0.64 | 45.72 ± 0.54 | 43.91 ± 1.08 | 0.99 ± 0.03 | 2875 / 2412 | 49% / 41% |
| J\|P | 10 | 518.05 ± 10.38 | 286.41 ± 12.56 | 233.34 ± 15.12 | 95.22 ± 1.95 | 2.45 ± 0.17 | 13859 / 4788 | 44% / 37% |
| I\|D | 1 | 110.96 ± 2.63 | 35.47 ± 2.09 | 36.25 ± 1.31 | 42.45 ± 0.37 | 0.84 ± 0.05 | 2077 / 2561 | 44% / 45% |
| I\|D | 2 | 162.22 ± 6.04 | 68.56 ± 1.48 | 69.86 ± 18.20 | 66.31 ± 17.73 | 1.03 ± 0.28 | 3597 / 3156 | 39% / 35% |
| I\|D | 10 | 623.79 ± 7.71 | 340.93 ± 39.62 | 325.59 ± 135.58 | 124.15 ± 18.39 | 2.62 ± 1.16 | 15701 / 5732 | 36% / 34% |
| H\|F | 1 | 135.09 ± 5.36 | 44.96 ± 2.54 | 42.07 ± 0.86 | 49.74 ± 0.94 | 0.85 ± 0.02 | 2663 / 3127 | 47% / 47% |
| H\|F | 2 | 191.60 ± 12.56 | 93.09 ± 3.55 | 67.61 ± 2.82 | 84.50 ± 4.73 | 0.80 ± 0.06 | 4264 / 3686 | 47% / 32% |
| H\|F | 10 | 657.69 ± 9.96 | 435.04 ± 20.05 | 246.69 ± 14.90 | 185.99 ± 3.27 | 1.33 ± 0.08 | 16960 / 6406 | 51% / 26% |
| G\|G | 1 | 139.63 ± 4.67 | 54.87 ± 2.04 | 52.69 ± 2.77 | 89.01 ± 21.99 | 0.59 ± 0.15 | 3186 / 3553 | 45% / 30% |
| G\|G | 2 | 189.60 ± 6.51 | 112.71 ± 1.31 | 77.47 ± 3.39 | 73.51 ± 1.47 | 1.05 ± 0.05 | 4813 / 3915 | 46% / 40% |
| G\|G | 10 | 684.58 ± 14.71 | 518.44 ± 26.39 | 227.56 ± 13.58 | 170.28 ± 1.94 | 1.34 ± 0.08 | 17749 / 6739 | 58% / 29% |

### 8.2 Different centers, GCC 15.2, float, 192-point batches

| pair | nprim | original (faster of VRR, HRR) | round 4 VRR | round 4 HRR | PURE | PURE over round 4 | ops per point, round 4 / PURE | % of FMA peak, round 4 / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.19 ± 0.02 | 0.18 ± 0.01 | – | 0.18 ± 0.01 | 1.01 ± 0.05 | 9 / 9 | 18% / 18% |
| P\|S | 2 | 0.39 ± 0.04 | 0.38 ± 0.03 | – | 0.38 ± 0.03 | 1.00 ± 0.11 | 21 / 37 | 20% / 36% |
| P\|S | 10 | 2.85 ± 0.31 | 2.66 ± 0.30 | – | 1.43 ± 0.36 | 1.86 ± 0.51 | 117 / 85 | 16% / 22% |
| D\|S | 1 | 0.25 ± 0.02 | 0.25 ± 0.02 | – | 0.41 ± 0.01 | 0.60 ± 0.06 | 41 / 49 | 62% / 44% |
| D\|S | 2 | 0.56 ± 0.04 | 0.55 ± 0.06 | – | 0.79 ± 0.02 | 0.70 ± 0.08 | 88 / 89 | 59% / 42% |
| D\|S | 10 | 4.91 ± 0.83 | 4.91 ± 0.99 | – | 3.48 ± 0.85 | 1.41 ± 0.45 | 464 / 233 | 35% / 25% |
| P\|P | 1 | 0.37 ± 0.02 | 0.29 ± 0.02 | 0.50 ± 0.01 | 0.35 ± 0.01 | 0.83 ± 0.05 | 50 / 50 | 64% / 53% |
| P\|P | 2 | 0.85 ± 0.08 | 0.66 ± 0.05 | 0.89 ± 0.07 | 1.11 ± 0.02 | 0.59 ± 0.04 | 103 / 126 | 58% / 42% |
| P\|P | 10 | 6.32 ± 0.46 | 5.51 ± 0.51 | 7.39 ± 1.13 | 3.69 ± 0.78 | 1.49 ± 0.34 | 503 / 286 | 34% / 29% |
| F\|S | 1 | 0.59 ± 0.01 | 0.53 ± 0.00 | – | 0.76 ± 0.01 | 0.70 ± 0.01 | 100 / 120 | 70% / 59% |
| F\|S | 2 | 1.22 ± 0.02 | 1.08 ± 0.01 | – | 1.34 ± 0.02 | 0.81 ± 0.01 | 210 / 177 | 72% / 49% |
| F\|S | 10 | 8.81 ± 1.29 | 9.04 ± 0.74 | – | 5.48 ± 0.78 | 1.65 ± 0.27 | 1090 / 465 | 45% / 32% |
| D\|P | 1 | 1.13 ± 0.01 | 0.74 ± 0.02 | 0.99 ± 0.01 | 0.97 ± 0.01 | 0.76 ± 0.02 | 136 / 160 | 68% / 61% |
| D\|P | 2 | 1.90 ± 0.09 | 1.58 ± 0.04 | 1.68 ± 0.02 | 2.01 ± 0.02 | 0.78 ± 0.02 | 258 / 279 | 61% / 52% |
| D\|P | 10 | 10.69 ± 0.71 | 11.22 ± 0.84 | 10.83 ± 0.65 | 8.85 ± 0.67 | 1.22 ± 0.12 | 1234 / 607 | 42% / 26% |
| G\|S | 1 | 1.33 ± 0.01 | 1.05 ± 0.03 | – | 1.31 ± 0.01 | 0.80 ± 0.02 | 192 / 229 | 68% / 65% |
| G\|S | 2 | 2.76 ± 0.05 | 2.12 ± 0.07 | – | 2.10 ± 0.02 | 1.01 ± 0.04 | 399 / 307 | 70% / 55% |
| G\|S | 10 | 16.13 ± 0.51 | 13.05 ± 0.94 | – | 8.54 ± 0.69 | 1.53 ± 0.17 | 2055 / 811 | 59% / 35% |
| F\|P | 1 | 2.74 ± 0.10 | 1.44 ± 0.01 | 2.16 ± 0.14 | 2.04 ± 0.02 | 0.70 ± 0.01 | 264 / 324 | 68% / 59% |
| F\|P | 2 | 4.37 ± 0.06 | 3.06 ± 0.02 | 3.46 ± 0.21 | 3.34 ± 0.05 | 0.92 ± 0.01 | 499 / 510 | 61% / 57% |
| F\|P | 10 | 21.42 ± 0.71 | 18.51 ± 0.48 | 17.51 ± 1.16 | 11.67 ± 0.90 | 1.50 ± 0.15 | 2379 / 1078 | 51% / 34% |
| D\|D | 1 | 4.59 ± 0.11 | 1.86 ± 0.06 | 2.19 ± 0.02 | 2.49 ± 0.04 | 0.75 ± 0.03 | 354 / 442 | 71% / 66% |
| D\|D | 2 | 7.26 ± 0.22 | 3.89 ± 0.05 | 3.48 ± 0.04 | 3.87 ± 0.06 | 0.90 ± 0.02 | 607 / 583 | 65% / 56% |
| D\|D | 10 | 30.84 ± 1.86 | 22.44 ± 0.52 | 19.27 ± 0.55 | 13.92 ± 0.83 | 1.38 ± 0.09 | 2583 / 1191 | 50% / 32% |
| H\|S | 1 | 2.99 ± 0.04 | 1.92 ± 0.02 | – | 2.43 ± 0.03 | 0.79 ± 0.01 | 344 / 381 | 67% / 58% |
| H\|S | 2 | 5.98 ± 0.03 | 3.93 ± 0.02 | – | 3.16 ± 0.02 | 1.25 ± 0.01 | 709 / 479 | 67% / 56% |
| H\|S | 10 | 32.71 ± 1.37 | 21.75 ± 0.81 | – | 12.55 ± 0.41 | 1.73 ± 0.09 | 3629 / 1247 | 62% / 37% |
| G\|P | 1 | 5.93 ± 0.17 | 2.67 ± 0.04 | 3.33 ± 0.06 | 3.54 ± 0.08 | 0.75 ± 0.02 | 453 / 561 | 63% / 59% |
| G\|P | 2 | 9.85 ± 0.32 | 5.57 ± 0.02 | 5.59 ± 0.06 | 5.52 ± 0.15 | 1.01 ± 0.03 | 858 / 827 | 57% / 56% |
| G\|P | 10 | 50.01 ± 2.13 | 32.70 ± 1.18 | 28.80 ± 1.00 | 20.02 ± 1.14 | 1.44 ± 0.10 | 4098 / 1707 | 53% / 32% |
| F\|D | 1 | 8.27 ± 0.64 | 3.99 ± 0.08 | 4.30 ± 0.23 | 6.29 ± 0.09 | 0.64 ± 0.01 | 624 / 777 | 58% / 46% |
| F\|D | 2 | 12.79 ± 0.65 | 8.23 ± 0.12 | 6.40 ± 0.08 | 7.50 ± 0.27 | 0.85 ± 0.03 | 1062 / 999 | 62% / 50% |
| F\|D | 10 | 57.61 ± 1.20 | 40.58 ± 0.67 | 30.26 ± 0.71 | 21.20 ± 0.72 | 1.43 ± 0.06 | 4526 / 1943 | 56% / 34% |
| I\|S | 1 | 6.04 ± 0.41 | 3.05 ± 0.04 | – | 4.07 ± 0.06 | 0.75 ± 0.01 | 558 / 576 | 68% / 53% |
| I\|S | 2 | 11.89 ± 0.38 | 6.29 ± 0.04 | – | 4.61 ± 0.03 | 1.37 ± 0.01 | 1144 / 708 | 68% / 57% |
| I\|S | 10 | 64.35 ± 2.20 | 36.92 ± 0.24 | – | 20.53 ± 0.32 | 1.80 ± 0.03 | 5832 / 1852 | 59% / 34% |
| H\|P | 1 | 10.25 ± 0.19 | 4.54 ± 0.11 | 5.70 ± 0.20 | 6.74 ± 0.04 | 0.67 ± 0.02 | 734 / 932 | 60% / 51% |
| H\|P | 2 | 17.33 ± 0.34 | 9.53 ± 0.21 | 9.27 ± 0.15 | 9.96 ± 0.13 | 0.93 ± 0.02 | 1397 / 1238 | 56% / 46% |
| H\|P | 10 | 94.25 ± 4.74 | 56.45 ± 1.19 | 43.99 ± 1.14 | 26.18 ± 0.82 | 1.68 ± 0.07 | 6701 / 2534 | 57% / 36% |
| G\|D | 1 | 13.37 ± 0.45 | 8.00 ± 0.05 | 6.84 ± 0.41 | 9.76 ± 0.20 | 0.70 ± 0.04 | 998 / 1208 | 54% / 46% |
| G\|D | 2 | 21.89 ± 0.26 | 15.41 ± 0.09 | 10.88 ± 0.28 | 12.38 ± 0.16 | 0.88 ± 0.03 | 1696 / 1563 | 58% / 47% |
| G\|D | 10 | 114.24 ± 4.44 | 88.68 ± 8.93 | 48.76 ± 0.90 | 28.33 ± 0.52 | 1.72 ± 0.04 | 7256 / 2963 | 55% / 39% |
| F\|F | 1 | 15.71 ± 0.61 | 10.17 ± 0.27 | 8.40 ± 0.14 | 10.75 ± 0.22 | 0.78 ± 0.02 | 1243 / 1432 | 55% / 50% |
| F\|F | 2 | 25.16 ± 0.60 | 19.93 ± 0.41 | 12.79 ± 0.49 | 13.49 ± 0.28 | 0.95 ± 0.04 | 1976 / 1700 | 57% / 47% |
| F\|F | 10 | 118.63 ± 6.01 | 99.27 ± 5.51 | 64.22 ± 2.84 | 32.86 ± 0.85 | 1.95 ± 0.10 | 7768 / 3164 | 45% / 36% |
| J\|S | 1 | 10.74 ± 0.27 | 4.71 ± 0.03 | – | 6.04 ± 0.06 | 0.78 ± 0.01 | 801 / 822 | 63% / 51% |
| J\|S | 2 | 21.10 ± 0.21 | 9.53 ± 0.06 | – | 6.56 ± 0.03 | 1.45 ± 0.01 | 1638 / 1000 | 64% / 57% |
| J\|S | 10 | 113.08 ± 2.08 | 55.62 ± 2.38 | – | 26.47 ± 0.37 | 2.10 ± 0.09 | 8334 / 2568 | 56% / 36% |
| I\|P | 1 | 16.81 ± 0.39 | 7.86 ± 0.23 | 8.50 ± 0.56 | 9.80 ± 0.21 | 0.80 ± 0.03 | 1081 / 1382 | 51% / 52% |
| I\|P | 2 | 28.86 ± 0.36 | 15.29 ± 0.09 | 14.01 ± 0.46 | 13.20 ± 0.19 | 1.06 ± 0.04 | 2060 / 1751 | 55% / 49% |
| I\|P | 10 | 145.53 ± 2.91 | 88.89 ± 3.02 | 68.42 ± 1.89 | 31.77 ± 0.91 | 2.15 ± 0.09 | 9892 / 3543 | 54% / 41% |
| H\|D | 1 | 21.57 ± 0.56 | 12.02 ± 0.14 | 12.20 ± 0.72 | 14.88 ± 0.22 | 0.81 ± 0.02 | 1475 / 1810 | 46% / 45% |
| H\|D | 2 | 36.10 ± 2.15 | 23.40 ± 0.19 | 18.28 ± 0.56 | 17.52 ± 0.31 | 1.04 ± 0.04 | 2525 / 2280 | 51% / 48% |
| H\|D | 10 | 182.75 ± 5.89 | 141.96 ± 9.65 | 87.11 ± 5.40 | 41.67 ± 1.20 | 2.09 ± 0.14 | 10925 / 4216 | 47% / 38% |
| G\|F | 1 | 45.32 ± 0.83 | 15.34 ± 0.06 | 13.94 ± 0.13 | 21.01 ± 6.73 | 0.66 ± 0.21 | 1872 / 2167 | 50% / 38% |
| G\|F | 2 | 61.46 ± 1.15 | 29.33 ± 0.26 | 20.78 ± 0.18 | 22.16 ± 0.17 | 0.94 ± 0.01 | 2966 / 2588 | 53% / 43% |
| G\|F | 10 | 220.48 ± 7.85 | 134.41 ± 5.82 | 94.93 ± 8.79 | 46.62 ± 0.86 | 2.04 ± 0.19 | 11710 / 4628 | 46% / 37% |
| K\|S | 1 | 19.18 ± 0.39 | 9.97 ± 7.28 | – | 8.40 ± 0.14 | 1.19 ± 0.87 | 1160 / 1113 | 43% / 49% |
| K\|S | 2 | 34.45 ± 0.44 | 16.74 ± 7.11 | – | 9.59 ± 0.09 | 1.75 ± 0.74 | 2365 / 1342 | 53% / 52% |
| K\|S | 10 | 183.74 ± 3.98 | 76.53 ± 2.05 | – | 36.08 ± 0.72 | 2.12 ± 0.07 | 12005 / 3438 | 58% / 35% |
| J\|P | 1 | 25.36 ± 0.23 | 10.27 ± 0.20 | 11.39 ± 0.27 | 16.51 ± 0.34 | 0.62 ± 0.02 | 1502 / 1908 | 54% / 43% |
| J\|P | 2 | 46.61 ± 1.70 | 20.97 ± 0.06 | 20.84 ± 0.16 | 21.30 ± 0.17 | 0.98 ± 0.01 | 2875 / 2412 | 51% / 42% |
| J\|P | 10 | 260.09 ± 6.42 | 137.19 ± 9.71 | 116.32 ± 8.00 | 46.94 ± 1.86 | 2.48 ± 0.20 | 13859 / 4788 | 44% / 38% |
| I\|D | 1 | 59.30 ± 1.10 | 17.14 ± 0.20 | 18.18 ± 0.44 | 21.90 ± 0.82 | 0.78 ± 0.03 | 2077 / 2561 | 45% / 44% |
| I\|D | 2 | 83.28 ± 1.99 | 33.54 ± 0.33 | 29.82 ± 0.48 | 27.97 ± 0.14 | 1.07 ± 0.02 | 3597 / 3156 | 45% / 42% |
| I\|D | 10 | 310.78 ± 6.14 | 157.31 ± 6.41 | 125.75 ± 7.56 | 56.36 ± 0.64 | 2.23 ± 0.14 | 15701 / 5732 | 46% / 38% |
| H\|F | 1 | 65.62 ± 1.41 | 21.15 ± 0.23 | 20.99 ± 0.16 | 24.69 ± 0.71 | 0.85 ± 0.03 | 2663 / 3127 | 47% / 47% |
| H\|F | 2 | 91.62 ± 1.36 | 43.82 ± 0.35 | 31.41 ± 0.87 | 39.87 ± 0.24 | 0.79 ± 0.02 | 4264 / 3686 | 51% / 34% |
| H\|F | 10 | 334.46 ± 7.46 | 212.84 ± 7.07 | 118.53 ± 11.58 | 90.32 ± 0.74 | 1.31 ± 0.13 | 16960 / 6406 | 53% / 26% |
| G\|G | 1 | 72.61 ± 1.07 | 26.40 ± 0.53 | 25.40 ± 0.06 | 39.50 ± 0.40 | 0.64 ± 0.01 | 3186 / 3553 | 47% / 33% |
| G\|G | 2 | 98.37 ± 3.94 | 54.84 ± 1.29 | 39.82 ± 4.42 | 37.96 ± 6.65 | 1.05 ± 0.22 | 4813 / 3915 | 45% / 38% |
| G\|G | 10 | 348.87 ± 13.12 | 244.46 ± 30.68 | 121.55 ± 13.19 | 86.81 ± 7.84 | 1.40 ± 0.20 | 17749 / 6739 | 54% / 29% |

### 8.3 Different centers, clang 22.1, double, 192-point batches

| pair | nprim | original (faster of VRR, HRR) | round 4 VRR | round 4 HRR | PURE | PURE over round 4 | ops per point, round 4 / PURE | % of FMA peak, round 4 / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.37 ± 0.03 | 0.36 ± 0.03 | – | 0.37 ± 0.02 | 0.98 ± 0.10 | 9 / 9 | 19% / 18% |
| P\|S | 2 | 0.81 ± 0.05 | 0.76 ± 0.05 | – | 0.90 ± 0.04 | 0.85 ± 0.06 | 21 / 37 | 20% / 31% |
| P\|S | 10 | 8.19 ± 0.43 | 8.17 ± 0.53 | – | 4.74 ± 0.14 | 1.72 ± 0.12 | 117 / 85 | 11% / 13% |
| D\|S | 1 | 0.48 ± 0.06 | 0.51 ± 0.13 | – | 0.58 ± 0.04 | 0.88 ± 0.24 | 41 / 49 | 60% / 63% |
| D\|S | 2 | 1.01 ± 0.11 | 1.01 ± 0.17 | – | 1.56 ± 0.04 | 0.65 ± 0.11 | 88 / 89 | 65% / 42% |
| D\|S | 10 | 11.50 ± 0.33 | 11.18 ± 1.11 | – | 10.98 ± 0.28 | 1.02 ± 0.10 | 464 / 233 | 31% / 16% |
| P\|P | 1 | 0.75 ± 0.04 | 0.60 ± 0.05 | 0.91 ± 0.04 | 0.66 ± 0.05 | 0.92 ± 0.11 | 50 / 50 | 62% / 56% |
| P\|P | 2 | 1.52 ± 0.10 | 1.24 ± 0.10 | 1.61 ± 0.06 | 1.82 ± 0.05 | 0.68 ± 0.06 | 103 / 126 | 62% / 52% |
| P\|P | 10 | 16.13 ± 0.84 | 15.75 ± 0.30 | 16.70 ± 0.40 | 13.97 ± 0.90 | 1.13 ± 0.08 | 503 / 286 | 24% / 15% |
| F\|S | 1 | 1.12 ± 0.05 | 0.99 ± 0.09 | – | 1.24 ± 0.04 | 0.80 ± 0.08 | 100 / 120 | 75% / 72% |
| F\|S | 2 | 2.35 ± 0.05 | 2.00 ± 0.09 | – | 2.18 ± 0.04 | 0.92 ± 0.04 | 210 / 177 | 78% / 61% |
| F\|S | 10 | 24.26 ± 1.54 | 17.41 ± 0.93 | – | 15.68 ± 0.37 | 1.11 ± 0.06 | 1090 / 465 | 47% / 22% |
| D\|P | 1 | 2.95 ± 0.89 | 1.39 ± 0.04 | 1.88 ± 0.04 | 1.77 ± 0.09 | 0.78 ± 0.05 | 136 / 160 | 73% / 67% |
| D\|P | 2 | 4.22 ± 0.11 | 2.94 ± 0.11 | 3.23 ± 0.07 | 3.35 ± 0.08 | 0.88 ± 0.04 | 258 / 279 | 65% / 62% |
| D\|P | 10 | 27.04 ± 0.63 | 31.73 ± 2.00 | 22.83 ± 0.68 | 19.97 ± 0.89 | 1.14 ± 0.06 | 1234 / 607 | 40% / 23% |
| G\|S | 1 | 2.71 ± 0.12 | 1.97 ± 0.12 | – | 2.38 ± 0.13 | 0.83 ± 0.07 | 192 / 229 | 72% / 72% |
| G\|S | 2 | 6.12 ± 0.41 | 3.88 ± 0.11 | – | 3.55 ± 0.06 | 1.09 ± 0.04 | 399 / 307 | 77% / 64% |
| G\|S | 10 | 40.12 ± 3.53 | 33.57 ± 0.80 | – | 20.96 ± 1.56 | 1.60 ± 0.12 | 2055 / 811 | 46% / 29% |
| F\|P | 1 | 8.32 ± 1.49 | 2.70 ± 0.11 | 4.08 ± 0.36 | 3.32 ± 0.08 | 0.81 ± 0.04 | 264 / 324 | 73% / 73% |
| F\|P | 2 | 13.57 ± 2.47 | 6.10 ± 0.39 | 6.27 ± 0.21 | 5.53 ± 0.11 | 1.10 ± 0.07 | 499 / 510 | 61% / 69% |
| F\|P | 10 | 68.99 ± 6.56 | 38.79 ± 1.00 | 36.46 ± 3.49 | 29.46 ± 3.13 | 1.24 ± 0.18 | 2379 / 1078 | 49% / 27% |
| D\|D | 1 | 10.07 ± 0.71 | 3.62 ± 0.35 | 5.14 ± 0.62 | 4.41 ± 0.13 | 0.82 ± 0.08 | 354 / 442 | 73% / 75% |
| D\|D | 2 | 17.74 ± 1.34 | 9.74 ± 0.57 | 7.33 ± 0.32 | 6.12 ± 0.03 | 1.20 ± 0.05 | 607 / 583 | 62% / 71% |
| D\|D | 10 | 84.20 ± 4.85 | 49.15 ± 1.56 | 42.21 ± 1.31 | 26.87 ± 1.61 | 1.57 ± 0.11 | 2583 / 1191 | 46% / 33% |
| H\|S | 1 | 5.41 ± 0.19 | 3.54 ± 0.15 | – | 3.78 ± 0.09 | 0.94 ± 0.05 | 344 / 381 | 72% / 75% |
| H\|S | 2 | 11.82 ± 0.29 | 7.55 ± 0.30 | – | 5.47 ± 0.38 | 1.38 ± 0.11 | 709 / 479 | 70% / 65% |
| H\|S | 10 | 75.33 ± 2.77 | 49.27 ± 1.66 | – | 25.37 ± 0.50 | 1.94 ± 0.08 | 3629 / 1247 | 55% / 37% |
| G\|P | 1 | 14.88 ± 1.42 | 4.78 ± 0.15 | 6.97 ± 0.51 | 6.28 ± 0.50 | 0.76 ± 0.06 | 453 / 561 | 70% / 66% |
| G\|P | 2 | 25.78 ± 2.11 | 10.78 ± 0.42 | 11.01 ± 0.24 | 8.61 ± 0.04 | 1.25 ± 0.05 | 858 / 827 | 59% / 71% |
| G\|P | 10 | 129.65 ± 8.67 | 66.46 ± 1.04 | 54.85 ± 1.90 | 32.94 ± 0.54 | 1.67 ± 0.06 | 4098 / 1707 | 56% / 39% |
| F\|D | 1 | 21.07 ± 0.47 | 6.74 ± 0.28 | 8.85 ± 0.29 | 12.24 ± 0.83 | 0.55 ± 0.04 | 624 / 777 | 69% / 47% |
| F\|D | 2 | 35.87 ± 1.61 | 17.55 ± 0.51 | 13.32 ± 0.26 | 10.98 ± 0.37 | 1.21 ± 0.05 | 1062 / 999 | 59% / 68% |
| F\|D | 10 | 171.72 ± 7.68 | 81.26 ± 1.00 | 62.20 ± 0.75 | 37.35 ± 0.78 | 1.67 ± 0.04 | 4526 / 1943 | 54% / 39% |
| I\|S | 1 | 10.57 ± 0.54 | 5.59 ± 0.13 | – | 6.38 ± 0.69 | 0.88 ± 0.10 | 558 / 576 | 74% / 67% |
| I\|S | 2 | 21.68 ± 0.83 | 11.46 ± 0.10 | – | 7.34 ± 0.20 | 1.56 ± 0.05 | 1144 / 708 | 74% / 72% |
| I\|S | 10 | 128.87 ± 3.03 | 72.82 ± 3.70 | – | 31.19 ± 1.14 | 2.33 ± 0.15 | 5832 / 1852 | 60% / 44% |
| H\|P | 1 | 24.78 ± 1.39 | 8.10 ± 0.26 | 11.52 ± 0.27 | 14.08 ± 0.84 | 0.58 ± 0.04 | 734 / 932 | 67% / 49% |
| H\|P | 2 | 45.24 ± 3.52 | 19.16 ± 0.48 | 18.63 ± 0.35 | 13.26 ± 0.44 | 1.40 ± 0.05 | 1397 / 1238 | 56% / 69% |
| H\|P | 10 | 252.35 ± 20.85 | 110.04 ± 4.23 | 87.37 ± 2.20 | 42.57 ± 0.19 | 2.05 ± 0.05 | 6701 / 2534 | 57% / 44% |
| G\|D | 1 | 30.71 ± 1.67 | 15.57 ± 1.64 | 13.90 ± 0.21 | 22.25 ± 1.49 | 0.62 ± 0.04 | 998 / 1208 | 53% / 40% |
| G\|D | 2 | 52.77 ± 2.58 | 34.65 ± 1.08 | 22.07 ± 0.75 | 18.20 ± 0.36 | 1.21 ± 0.05 | 1696 / 1563 | 57% / 64% |
| G\|D | 10 | 269.51 ± 13.83 | 190.84 ± 17.70 | 104.38 ± 2.40 | 54.15 ± 1.60 | 1.93 ± 0.07 | 7256 / 2963 | 52% / 41% |
| F\|F | 1 | 40.77 ± 0.50 | 21.20 ± 0.85 | 20.30 ± 0.24 | 26.68 ± 0.78 | 0.76 ± 0.02 | 1243 / 1432 | 46% / 40% |
| F\|F | 2 | 67.66 ± 0.82 | 52.65 ± 3.08 | 29.08 ± 0.22 | 20.84 ± 0.53 | 1.40 ± 0.04 | 1976 / 1700 | 51% / 61% |
| F\|F | 10 | 322.29 ± 7.48 | 213.73 ± 3.08 | 131.16 ± 2.88 | 64.33 ± 0.86 | 2.04 ± 0.05 | 7768 / 3164 | 44% / 37% |
| J\|S | 1 | 17.20 ± 1.55 | 8.37 ± 0.12 | – | 10.67 ± 0.94 | 0.78 ± 0.07 | 801 / 822 | 71% / 57% |
| J\|S | 2 | 34.37 ± 2.03 | 17.36 ± 0.63 | – | 10.39 ± 0.07 | 1.67 ± 0.06 | 1638 / 1000 | 70% / 72% |
| J\|S | 10 | 196.54 ± 2.89 | 105.16 ± 1.53 | – | 39.86 ± 0.64 | 2.64 ± 0.06 | 8334 / 2568 | 59% / 48% |
| I\|P | 1 | 36.58 ± 1.36 | 13.56 ± 0.76 | 17.55 ± 1.02 | 19.45 ± 1.26 | 0.70 ± 0.06 | 1081 / 1382 | 59% / 53% |
| I\|P | 2 | 66.38 ± 3.85 | 29.72 ± 1.35 | 28.23 ± 0.51 | 21.16 ± 0.59 | 1.33 ± 0.04 | 2060 / 1751 | 54% / 62% |
| I\|P | 10 | 351.11 ± 22.86 | 201.75 ± 13.91 | 133.49 ± 4.25 | 54.55 ± 2.04 | 2.45 ± 0.12 | 9892 / 3543 | 55% / 48% |
| H\|D | 1 | 48.99 ± 4.02 | 23.19 ± 0.91 | 22.70 ± 0.54 | 31.99 ± 1.65 | 0.71 ± 0.04 | 1475 / 1810 | 48% / 42% |
| H\|D | 2 | 84.69 ± 6.92 | 53.68 ± 1.55 | 35.93 ± 0.52 | 31.41 ± 1.62 | 1.14 ± 0.06 | 2525 / 2280 | 52% / 54% |
| H\|D | 10 | 438.74 ± 29.13 | 258.02 ± 6.51 | 184.88 ± 10.78 | 76.51 ± 1.51 | 2.42 ± 0.15 | 10925 / 4216 | 44% / 41% |
| G\|F | 1 | 66.25 ± 7.34 | 29.75 ± 1.29 | 37.44 ± 8.98 | 40.68 ± 1.75 | 0.73 ± 0.04 | 1872 / 2167 | 47% / 40% |
| G\|F | 2 | 112.45 ± 11.93 | 72.66 ± 3.88 | 56.50 ± 18.76 | 33.76 ± 1.79 | 1.67 ± 0.56 | 2966 / 2588 | 39% / 57% |
| G\|F | 10 | 535.03 ± 50.64 | 314.58 ± 23.18 | 194.10 ± 12.60 | 87.12 ± 1.86 | 2.23 ± 0.15 | 11710 / 4628 | 45% / 40% |
| K\|S | 1 | 28.23 ± 0.46 | 11.67 ± 0.08 | – | 16.09 ± 0.69 | 0.72 ± 0.03 | 1160 / 1113 | 74% / 51% |
| K\|S | 2 | 54.75 ± 1.40 | 24.60 ± 0.36 | – | 15.43 ± 1.25 | 1.59 ± 0.13 | 2365 / 1342 | 72% / 65% |
| K\|S | 10 | 303.60 ± 8.14 | 151.58 ± 2.92 | – | 51.95 ± 1.70 | 2.92 ± 0.11 | 12005 / 3438 | 59% / 49% |
| J\|P | 1 | 55.59 ± 2.28 | 19.44 ± 0.73 | 23.26 ± 0.17 | 29.69 ± 1.05 | 0.65 ± 0.03 | 1502 / 1908 | 57% / 48% |
| J\|P | 2 | 102.37 ± 4.72 | 44.15 ± 1.70 | 42.86 ± 0.42 | 33.09 ± 0.77 | 1.29 ± 0.03 | 2875 / 2412 | 50% / 54% |
| J\|P | 10 | 545.11 ± 18.03 | 266.85 ± 13.11 | 236.34 ± 7.13 | 81.67 ± 2.09 | 2.89 ± 0.11 | 13859 / 4788 | 44% / 44% |
| I\|D | 1 | 80.38 ± 8.12 | 32.94 ± 0.33 | 36.11 ± 0.50 | 44.05 ± 2.16 | 0.75 ± 0.04 | 2077 / 2561 | 47% / 43% |
| I\|D | 2 | 141.64 ± 14.31 | 77.29 ± 4.03 | 59.54 ± 0.98 | 44.03 ± 0.50 | 1.35 ± 0.03 | 3597 / 3156 | 45% / 53% |
| I\|D | 10 | 700.30 ± 67.40 | 344.68 ± 19.64 | 245.21 ± 5.73 | 103.73 ± 2.77 | 2.36 ± 0.08 | 15701 / 5732 | 48% / 41% |
| H\|F | 1 | 101.16 ± 7.19 | 44.76 ± 6.12 | 40.50 ± 6.41 | 56.29 ± 5.00 | 0.72 ± 0.13 | 2663 / 3127 | 49% / 41% |
| H\|F | 2 | 169.39 ± 9.54 | 99.11 ± 10.58 | 66.45 ± 12.74 | 59.13 ± 8.81 | 1.12 ± 0.27 | 4264 / 3686 | 48% / 46% |
| H\|F | 10 | 767.21 ± 69.42 | 418.75 ± 20.41 | 228.50 ± 22.49 | 156.15 ± 6.82 | 1.46 ± 0.16 | 16960 / 6406 | 55% / 31% |
| G\|G | 1 | 121.73 ± 16.64 | 54.24 ± 4.09 | 43.07 ± 0.30 | 102.09 ± 77.81 | 0.42 ± 0.32 | 3186 / 3553 | 55% / 26% |
| G\|G | 2 | 196.89 ± 26.58 | 115.37 ± 1.72 | 68.56 ± 0.67 | 78.86 ± 0.75 | 0.87 ± 0.01 | 4813 / 3915 | 52% / 37% |
| G\|G | 10 | 853.87 ± 116.29 | 563.73 ± 23.98 | 278.17 ± 12.94 | 186.46 ± 3.11 | 1.49 ± 0.07 | 17749 / 6739 | 47% / 27% |

### 8.4 Different centers, clang 22.1, float, 192-point batches

| pair | nprim | original (faster of VRR, HRR) | round 4 VRR | round 4 HRR | PURE | PURE over round 4 | ops per point, round 4 / PURE | % of FMA peak, round 4 / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.19 ± 0.02 | 0.18 ± 0.01 | – | 0.19 ± 0.01 | 0.94 ± 0.09 | 9 / 9 | 19% / 17% |
| P\|S | 2 | 0.43 ± 0.04 | 0.39 ± 0.03 | – | 0.42 ± 0.02 | 0.93 ± 0.08 | 21 / 37 | 20% / 33% |
| P\|S | 10 | 2.92 ± 0.06 | 2.65 ± 0.56 | – | 1.60 ± 0.44 | 1.66 ± 0.58 | 117 / 85 | 16% / 20% |
| D\|S | 1 | 0.24 ± 0.02 | 0.23 ± 0.02 | – | 0.35 ± 0.01 | 0.66 ± 0.07 | 41 / 49 | 65% / 52% |
| D\|S | 2 | 0.51 ± 0.06 | 0.50 ± 0.06 | – | 0.78 ± 0.03 | 0.64 ± 0.07 | 88 / 89 | 66% / 42% |
| D\|S | 10 | 4.92 ± 0.92 | 4.78 ± 1.32 | – | 2.93 ± 0.37 | 1.63 ± 0.49 | 464 / 233 | 36% / 30% |
| P\|P | 1 | 0.39 ± 0.02 | 0.32 ± 0.03 | 0.51 ± 0.01 | 0.39 ± 0.01 | 0.82 ± 0.07 | 50 / 50 | 58% / 48% |
| P\|P | 2 | 0.79 ± 0.03 | 0.69 ± 0.02 | 0.86 ± 0.04 | 1.09 ± 0.06 | 0.63 ± 0.04 | 103 / 126 | 55% / 43% |
| P\|P | 10 | 5.91 ± 0.83 | 6.09 ± 0.84 | 7.13 ± 0.52 | 3.17 ± 0.47 | 1.92 ± 0.39 | 503 / 286 | 31% / 34% |
| F\|S | 1 | 0.57 ± 0.02 | 0.49 ± 0.03 | – | 0.68 ± 0.02 | 0.72 ± 0.05 | 100 / 120 | 75% / 65% |
| F\|S | 2 | 1.17 ± 0.05 | 1.02 ± 0.04 | – | 1.29 ± 0.02 | 0.79 ± 0.04 | 210 / 177 | 77% / 51% |
| F\|S | 10 | 8.90 ± 0.68 | 7.72 ± 1.32 | – | 5.10 ± 0.14 | 1.51 ± 0.26 | 1090 / 465 | 53% / 34% |
| D\|P | 1 | 1.47 ± 0.02 | 0.69 ± 0.01 | 0.97 ± 0.01 | 0.90 ± 0.00 | 0.77 ± 0.02 | 136 / 160 | 73% / 66% |
| D\|P | 2 | 2.22 ± 0.17 | 1.50 ± 0.05 | 1.62 ± 0.05 | 2.21 ± 0.03 | 0.68 ± 0.02 | 258 / 279 | 64% / 47% |
| D\|P | 10 | 10.70 ± 0.72 | 10.75 ± 0.58 | 11.11 ± 0.70 | 6.77 ± 0.49 | 1.59 ± 0.14 | 1234 / 607 | 43% / 33% |
| G\|S | 1 | 1.30 ± 0.05 | 0.94 ± 0.02 | – | 1.27 ± 0.07 | 0.74 ± 0.04 | 192 / 229 | 76% / 67% |
| G\|S | 2 | 2.86 ± 0.21 | 1.92 ± 0.05 | – | 1.96 ± 0.02 | 0.98 ± 0.03 | 399 / 307 | 77% / 58% |
| G\|S | 10 | 17.15 ± 1.78 | 11.89 ± 0.61 | – | 9.82 ± 0.84 | 1.21 ± 0.12 | 2055 / 811 | 64% / 31% |
| F\|P | 1 | 4.36 ± 0.26 | 1.32 ± 0.02 | 1.87 ± 0.05 | 1.71 ± 0.03 | 0.77 ± 0.02 | 264 / 324 | 75% / 70% |
| F\|P | 2 | 7.26 ± 0.30 | 2.82 ± 0.14 | 3.01 ± 0.12 | 3.02 ± 0.02 | 0.93 ± 0.05 | 499 / 510 | 66% / 63% |
| F\|P | 10 | 33.12 ± 2.20 | 18.86 ± 0.76 | 15.72 ± 0.73 | 12.51 ± 0.63 | 1.26 ± 0.09 | 2379 / 1078 | 56% / 32% |
| D\|D | 1 | 4.43 ± 0.34 | 1.71 ± 0.03 | 2.19 ± 0.08 | 2.39 ± 0.22 | 0.72 ± 0.07 | 354 / 442 | 77% / 69% |
| D\|D | 2 | 7.18 ± 0.89 | 3.97 ± 0.28 | 3.44 ± 0.07 | 3.35 ± 0.04 | 1.03 ± 0.02 | 607 / 583 | 66% / 65% |
| D\|D | 10 | 33.76 ± 6.53 | 22.63 ± 0.85 | 18.86 ± 0.50 | 13.52 ± 0.47 | 1.40 ± 0.06 | 2583 / 1191 | 51% / 33% |
| H\|S | 1 | 2.50 ± 0.08 | 1.73 ± 0.03 | – | 2.06 ± 0.03 | 0.84 ± 0.02 | 344 / 381 | 74% / 69% |
| H\|S | 2 | 5.35 ± 0.20 | 3.71 ± 0.09 | – | 2.89 ± 0.02 | 1.29 ± 0.03 | 709 / 479 | 71% / 62% |
| H\|S | 10 | 31.81 ± 1.06 | 21.23 ± 0.67 | – | 11.97 ± 0.67 | 1.77 ± 0.11 | 3629 / 1247 | 64% / 39% |
| G\|P | 1 | 7.19 ± 0.25 | 2.45 ± 0.08 | 3.35 ± 0.08 | 3.27 ± 0.12 | 0.75 ± 0.04 | 453 / 561 | 69% / 64% |
| G\|P | 2 | 12.63 ± 0.82 | 5.17 ± 0.17 | 5.46 ± 0.26 | 4.67 ± 0.06 | 1.11 ± 0.04 | 858 / 827 | 62% / 66% |
| G\|P | 10 | 63.87 ± 5.02 | 31.49 ± 0.93 | 25.87 ± 0.55 | 17.17 ± 0.97 | 1.51 ± 0.09 | 4098 / 1707 | 59% / 37% |
| F\|D | 1 | 10.58 ± 1.00 | 3.25 ± 0.16 | 4.03 ± 0.04 | 6.55 ± 0.26 | 0.50 ± 0.03 | 624 / 777 | 71% / 44% |
| F\|D | 2 | 17.47 ± 1.65 | 9.03 ± 0.48 | 6.63 ± 0.25 | 5.74 ± 0.13 | 1.15 ± 0.05 | 1062 / 999 | 60% / 65% |
| F\|D | 10 | 87.21 ± 5.81 | 39.33 ± 1.63 | 28.86 ± 0.40 | 20.35 ± 2.62 | 1.42 ± 0.18 | 4526 / 1943 | 58% / 36% |
| I\|S | 1 | 5.09 ± 0.39 | 2.72 ± 0.02 | – | 4.03 ± 0.11 | 0.67 ± 0.02 | 558 / 576 | 76% / 53% |
| I\|S | 2 | 10.70 ± 0.42 | 5.60 ± 0.09 | – | 4.05 ± 0.02 | 1.38 ± 0.02 | 1144 / 708 | 76% / 65% |
| I\|S | 10 | 59.58 ± 1.75 | 36.90 ± 0.82 | – | 17.75 ± 0.69 | 2.08 ± 0.09 | 5832 / 1852 | 59% / 39% |
| H\|P | 1 | 12.74 ± 0.40 | 4.11 ± 0.24 | 5.37 ± 0.08 | 7.23 ± 0.14 | 0.57 ± 0.04 | 734 / 932 | 66% / 48% |
| H\|P | 2 | 22.75 ± 1.18 | 9.35 ± 0.51 | 8.84 ± 0.28 | 6.81 ± 0.05 | 1.30 ± 0.04 | 1397 / 1238 | 59% / 68% |
| H\|P | 10 | 123.74 ± 6.24 | 52.61 ± 1.57 | 42.62 ± 2.21 | 22.15 ± 0.78 | 1.92 ± 0.12 | 6701 / 2534 | 58% / 43% |
| G\|D | 1 | 15.27 ± 1.29 | 8.06 ± 0.41 | 6.64 ± 0.17 | 10.28 ± 0.89 | 0.65 ± 0.06 | 998 / 1208 | 56% / 44% |
| G\|D | 2 | 26.47 ± 2.73 | 17.16 ± 0.59 | 10.10 ± 0.06 | 8.95 ± 0.20 | 1.13 ± 0.03 | 1696 / 1563 | 62% / 65% |
| G\|D | 10 | 141.43 ± 14.27 | 80.85 ± 1.83 | 47.73 ± 0.78 | 24.99 ± 0.55 | 1.91 ± 0.05 | 7256 / 2963 | 57% / 44% |
| F\|F | 1 | 20.70 ± 2.24 | 10.62 ± 0.55 | 10.13 ± 0.14 | 12.90 ± 0.24 | 0.78 ± 0.02 | 1243 / 1432 | 46% / 41% |
| F\|F | 2 | 33.45 ± 3.53 | 23.10 ± 1.23 | 14.02 ± 0.16 | 10.57 ± 0.24 | 1.33 ± 0.03 | 1976 / 1700 | 52% / 60% |
| F\|F | 10 | 153.83 ± 12.82 | 100.28 ± 1.16 | 66.43 ± 2.97 | 29.21 ± 0.56 | 2.27 ± 0.11 | 7768 / 3164 | 43% / 40% |
| J\|S | 1 | 8.76 ± 0.38 | 4.14 ± 0.06 | – | 6.03 ± 0.14 | 0.69 ± 0.02 | 801 / 822 | 72% / 51% |
| J\|S | 2 | 18.02 ± 0.40 | 8.51 ± 0.18 | – | 5.50 ± 0.02 | 1.55 ± 0.03 | 1638 / 1000 | 72% / 68% |
| J\|S | 10 | 101.19 ± 2.98 | 50.60 ± 0.87 | – | 22.89 ± 0.69 | 2.21 ± 0.08 | 8334 / 2568 | 61% / 42% |
| I\|P | 1 | 19.96 ± 1.84 | 6.99 ± 0.36 | 8.06 ± 0.33 | 10.11 ± 0.34 | 0.69 ± 0.04 | 1081 / 1382 | 58% / 51% |
| I\|P | 2 | 36.07 ± 3.58 | 14.58 ± 0.60 | 13.32 ± 0.35 | 10.27 ± 0.20 | 1.30 ± 0.04 | 2060 / 1751 | 58% / 63% |
| I\|P | 10 | 183.71 ± 16.73 | 88.73 ± 4.77 | 63.72 ± 2.11 | 25.78 ± 0.65 | 2.47 ± 0.10 | 9892 / 3543 | 58% / 51% |
| H\|D | 1 | 25.42 ± 1.09 | 11.08 ± 0.58 | 10.41 ± 0.35 | 16.10 ± 0.24 | 0.65 ± 0.02 | 1475 / 1810 | 53% / 42% |
| H\|D | 2 | 43.79 ± 1.36 | 25.17 ± 1.73 | 16.87 ± 0.43 | 14.92 ± 0.09 | 1.13 ± 0.03 | 2525 / 2280 | 56% / 57% |
| H\|D | 10 | 220.59 ± 10.35 | 122.01 ± 8.99 | 85.26 ± 5.76 | 36.08 ± 0.71 | 2.36 ± 0.17 | 10925 / 4216 | 48% / 43% |
| G\|F | 1 | 33.20 ± 2.99 | 15.37 ± 0.62 | 16.39 ± 0.43 | 18.94 ± 1.23 | 0.81 ± 0.06 | 1872 / 2167 | 45% / 43% |
| G\|F | 2 | 54.93 ± 5.29 | 39.43 ± 2.04 | 22.86 ± 0.38 | 16.13 ± 0.63 | 1.42 ± 0.06 | 2966 / 2588 | 48% / 60% |
| G\|F | 10 | 268.70 ± 19.90 | 143.83 ± 5.35 | 89.37 ± 2.69 | 41.78 ± 0.78 | 2.14 ± 0.08 | 11710 / 4628 | 49% / 41% |
| K\|S | 1 | 14.81 ± 0.51 | 5.97 ± 0.07 | – | 8.17 ± 1.31 | 0.73 ± 0.12 | 1160 / 1113 | 72% / 51% |
| K\|S | 2 | 28.06 ± 1.08 | 12.46 ± 0.19 | – | 7.80 ± 0.10 | 1.60 ± 0.03 | 2365 / 1342 | 71% / 64% |
| K\|S | 10 | 169.07 ± 9.44 | 72.71 ± 2.07 | – | 28.87 ± 0.46 | 2.52 ± 0.08 | 12005 / 3438 | 61% / 44% |
| J\|P | 1 | 27.67 ± 1.57 | 9.90 ± 0.21 | 11.19 ± 0.19 | 15.79 ± 0.33 | 0.63 ± 0.02 | 1502 / 1908 | 56% / 45% |
| J\|P | 2 | 50.29 ± 3.61 | 19.96 ± 0.14 | 19.79 ± 0.24 | 16.13 ± 0.12 | 1.23 ± 0.02 | 2875 / 2412 | 54% / 56% |
| J\|P | 10 | 269.23 ± 18.64 | 124.23 ± 7.95 | 114.22 ± 2.31 | 38.81 ± 0.29 | 2.94 ± 0.06 | 13859 / 4788 | 45% / 46% |
| I\|D | 1 | 39.46 ± 1.10 | 15.65 ± 0.89 | 17.98 ± 0.31 | 20.97 ± 1.49 | 0.75 ± 0.07 | 2077 / 2561 | 49% / 45% |
| I\|D | 2 | 67.77 ± 1.38 | 37.44 ± 2.68 | 28.69 ± 0.21 | 22.74 ± 2.11 | 1.26 ± 0.12 | 3597 / 3156 | 47% / 52% |
| I\|D | 10 | 340.10 ± 3.94 | 163.12 ± 5.03 | 119.75 ± 8.64 | 51.87 ± 2.51 | 2.31 ± 0.20 | 15701 / 5732 | 49% / 41% |
| H\|F | 1 | 53.02 ± 5.21 | 21.86 ± 2.30 | 18.63 ± 2.52 | 29.18 ± 1.10 | 0.64 ± 0.09 | 2663 / 3127 | 53% / 40% |
| H\|F | 2 | 89.79 ± 10.86 | 46.14 ± 4.64 | 28.67 ± 4.14 | 26.27 ± 2.09 | 1.09 ± 0.18 | 4264 / 3686 | 55% / 52% |
| H\|F | 10 | 422.53 ± 38.43 | 197.41 ± 11.41 | 107.95 ± 11.13 | 78.50 ± 6.21 | 1.38 ± 0.18 | 16960 / 6406 | 58% / 30% |
| G\|G | 1 | 65.28 ± 1.79 | 25.87 ± 0.23 | 21.15 ± 0.23 | 33.72 ± 0.04 | 0.63 ± 0.01 | 3186 / 3553 | 56% / 39% |
| G\|G | 2 | 104.35 ± 2.29 | 59.26 ± 0.90 | 33.46 ± 0.54 | 38.34 ± 1.18 | 0.87 ± 0.03 | 4813 / 3915 | 54% / 38% |
| G\|G | 10 | 460.46 ± 12.38 | 267.53 ± 15.56 | 122.54 ± 4.07 | 88.57 ± 2.61 | 1.38 ± 0.06 | 17749 / 6739 | 54% / 28% |

### 8.5 Same center, GCC 15.2, double, 192-point batches

| pair | nprim | original (faster of VRR, HRR) | round 4 VRR | round 4 HRR | PURE | PURE over round 4 | ops per point, round 4 / PURE | % of FMA peak, round 4 / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.33 ± 0.02 | 0.32 ± 0.02 | – | 0.33 ± 0.01 | 0.98 ± 0.07 | 6 / 4 | 14% / 9% |
| P\|S | 2 | 0.66 ± 0.05 | 0.57 ± 0.02 | – | 0.57 ± 0.03 | 1.00 ± 0.06 | 6 / 6 | 8% / 8% |
| P\|S | 10 | 7.53 ± 0.52 | 2.06 ± 0.23 | – | 2.07 ± 0.30 | 1.00 ± 0.18 | 22 / 22 | 8% / 8% |
| D\|S | 1 | 0.60 ± 0.15 | 0.53 ± 0.05 | – | 0.38 ± 0.02 | 1.40 ± 0.15 | 16 / 22 | 23% / 43% |
| D\|S | 2 | 1.13 ± 0.03 | 1.02 ± 0.04 | – | 0.98 ± 0.04 | 1.04 ± 0.06 | 21 / 28 | 15% / 21% |
| D\|S | 10 | 14.20 ± 0.78 | 5.96 ± 0.30 | – | 5.45 ± 0.56 | 1.09 ± 0.13 | 53 / 60 | 7% / 8% |
| P\|P | 1 | 0.55 ± 0.05 | 0.54 ± 0.05 | 0.71 ± 0.02 | 0.56 ± 0.04 | 0.96 ± 0.12 | 16 / 18 | 22% / 24% |
| P\|P | 2 | 1.19 ± 0.10 | 1.07 ± 0.05 | 1.07 ± 0.06 | 1.06 ± 0.05 | 1.01 ± 0.06 | 21 / 21 | 15% / 15% |
| P\|P | 10 | 13.50 ± 1.11 | 5.78 ± 0.31 | 5.43 ± 0.41 | 5.35 ± 0.45 | 1.01 ± 0.12 | 53 / 53 | 7% / 7% |
| F\|S | 1 | 0.80 ± 0.03 | 0.83 ± 0.06 | – | 0.52 ± 0.02 | 1.60 ± 0.14 | 37 / 47 | 33% / 68% |
| F\|S | 2 | 1.75 ± 0.08 | 1.20 ± 0.06 | – | 1.11 ± 0.06 | 1.08 ± 0.08 | 46 / 54 | 29% / 36% |
| F\|S | 10 | 19.11 ± 1.13 | 6.42 ± 0.19 | – | 6.03 ± 0.61 | 1.07 ± 0.11 | 86 / 94 | 10% / 12% |
| D\|P | 1 | 0.90 ± 0.11 | 0.88 ± 0.05 | 1.01 ± 0.03 | 0.86 ± 0.04 | 1.02 ± 0.08 | 37 / 67 | 31% / 58% |
| D\|P | 2 | 2.07 ± 0.15 | 1.46 ± 0.06 | 1.46 ± 0.08 | 1.41 ± 0.11 | 1.03 ± 0.10 | 46 / 68 | 23% / 36% |
| D\|P | 10 | 21.19 ± 0.74 | 7.24 ± 0.56 | 6.37 ± 0.65 | 6.14 ± 0.47 | 1.04 ± 0.13 | 86 / 108 | 10% / 13% |
| G\|S | 1 | 1.26 ± 0.30 | 0.99 ± 0.10 | – | 0.86 ± 0.01 | 1.15 ± 0.12 | 70 / 78 | 53% / 67% |
| G\|S | 2 | 2.17 ± 0.15 | 1.89 ± 0.04 | – | 1.83 ± 0.05 | 1.03 ± 0.04 | 90 / 93 | 35% / 38% |
| G\|S | 10 | 28.25 ± 1.39 | 11.43 ± 0.76 | – | 11.10 ± 0.45 | 1.03 ± 0.08 | 162 / 165 | 11% / 11% |
| F\|P | 1 | 2.06 ± 0.37 | 1.90 ± 0.07 | 2.39 ± 0.70 | 1.74 ± 0.05 | 1.09 ± 0.05 | 70 / 141 | 27% / 60% |
| F\|P | 2 | 4.57 ± 0.09 | 2.91 ± 0.07 | 2.86 ± 0.04 | 2.65 ± 0.07 | 1.08 ± 0.03 | 90 / 145 | 23% / 41% |
| F\|P | 10 | 29.34 ± 1.11 | 12.71 ± 0.48 | 12.84 ± 0.51 | 11.75 ± 0.74 | 1.08 ± 0.08 | 162 / 217 | 9% / 14% |
| D\|D | 1 | 2.89 ± 0.23 | 2.84 ± 0.43 | 2.98 ± 0.66 | 2.08 ± 0.36 | 1.36 ± 0.32 | 70 / 143 | 18% / 51% |
| D\|D | 2 | 5.32 ± 0.12 | 3.35 ± 0.20 | 3.27 ± 0.09 | 2.85 ± 0.18 | 1.15 ± 0.08 | 90 / 153 | 20% / 40% |
| D\|D | 10 | 28.76 ± 0.55 | 12.80 ± 0.38 | 12.66 ± 0.69 | 12.18 ± 0.50 | 1.04 ± 0.07 | 162 / 225 | 10% / 14% |
| H\|S | 1 | 1.82 ± 0.15 | 1.57 ± 0.05 | – | 1.28 ± 0.01 | 1.23 ± 0.04 | 136 / 119 | 64% / 69% |
| H\|S | 2 | 3.65 ± 0.17 | 2.61 ± 0.06 | – | 2.44 ± 0.09 | 1.07 ± 0.04 | 148 / 135 | 42% / 41% |
| H\|S | 10 | 36.89 ± 0.88 | 11.56 ± 0.39 | – | 11.83 ± 0.31 | 0.98 ± 0.04 | 228 / 215 | 15% / 14% |
| G\|P | 1 | 3.44 ± 0.05 | 3.32 ± 0.03 | 3.35 ± 0.06 | 2.64 ± 0.03 | 1.26 ± 0.02 | 136 / 210 | 30% / 59% |
| G\|P | 2 | 7.22 ± 0.17 | 4.01 ± 0.09 | 3.98 ± 0.08 | 3.83 ± 0.16 | 1.04 ± 0.05 | 148 / 224 | 28% / 44% |
| G\|P | 10 | 43.05 ± 2.16 | 13.62 ± 0.41 | 13.52 ± 0.56 | 13.87 ± 0.86 | 0.97 ± 0.07 | 228 / 304 | 13% / 16% |
| F\|D | 1 | 4.63 ± 0.04 | 4.45 ± 0.05 | 4.47 ± 0.05 | 5.27 ± 0.10 | 0.84 ± 0.02 | 136 / 280 | 23% / 40% |
| F\|D | 2 | 8.93 ± 0.12 | 5.13 ± 0.10 | 5.18 ± 0.11 | 6.51 ± 0.05 | 0.79 ± 0.02 | 148 / 289 | 21% / 33% |
| F\|D | 10 | 43.30 ± 1.00 | 15.18 ± 0.46 | 14.63 ± 0.40 | 15.84 ± 0.54 | 0.92 ± 0.04 | 228 / 369 | 12% / 17% |
| I\|S | 1 | 3.30 ± 0.35 | 2.85 ± 0.12 | – | 1.80 ± 0.01 | 1.58 ± 0.07 | 274 / 166 | 72% / 69% |
| I\|S | 2 | 6.91 ± 0.35 | 4.03 ± 0.14 | – | 3.47 ± 0.26 | 1.16 ± 0.09 | 239 / 194 | 44% / 42% |
| I\|S | 10 | 64.97 ± 5.52 | 17.89 ± 0.42 | – | 17.07 ± 0.53 | 1.05 ± 0.04 | 367 / 322 | 15% / 14% |
| H\|P | 1 | 5.63 ± 0.32 | 4.95 ± 0.24 | 5.07 ± 0.33 | 3.70 ± 0.08 | 1.34 ± 0.07 | 274 / 285 | 41% / 57% |
| H\|P | 2 | 11.75 ± 0.18 | 6.03 ± 0.21 | 5.93 ± 0.06 | 5.46 ± 0.16 | 1.09 ± 0.03 | 239 / 312 | 30% / 42% |
| H\|P | 10 | 73.39 ± 2.01 | 22.74 ± 0.87 | 22.31 ± 0.76 | 21.15 ± 1.12 | 1.05 ± 0.07 | 367 / 440 | 12% / 15% |
| G\|D | 1 | 7.86 ± 0.58 | 7.08 ± 0.11 | 7.23 ± 0.22 | 7.37 ± 0.07 | 0.96 ± 0.02 | 274 / 404 | 29% / 41% |
| G\|D | 2 | 13.62 ± 0.16 | 8.41 ± 0.30 | 8.33 ± 0.23 | 9.50 ± 0.25 | 0.88 ± 0.03 | 239 / 428 | 21% / 34% |
| G\|D | 10 | 74.59 ± 3.81 | 24.43 ± 0.84 | 23.35 ± 0.54 | 25.17 ± 0.45 | 0.93 ± 0.03 | 367 / 556 | 12% / 16% |
| F\|F | 1 | 8.95 ± 0.99 | 8.02 ± 0.33 | 8.00 ± 0.29 | 5.66 ± 0.12 | 1.41 ± 0.06 | 274 / 347 | 25% / 46% |
| F\|F | 2 | 14.26 ± 0.70 | 9.00 ± 0.24 | 9.01 ± 0.20 | 6.95 ± 0.17 | 1.30 ± 0.05 | 239 / 369 | 20% / 40% |
| F\|F | 10 | 69.48 ± 4.10 | 25.36 ± 0.54 | 25.10 ± 0.81 | 23.63 ± 0.60 | 1.06 ± 0.04 | 367 / 497 | 11% / 16% |
| J\|S | 1 | 7.11 ± 0.29 | 5.62 ± 0.36 | – | 2.41 ± 0.03 | 2.33 ± 0.15 | 459 / 223 | 61% / 69% |
| J\|S | 2 | 13.41 ± 0.44 | 6.72 ± 0.19 | – | 4.13 ± 0.37 | 1.63 ± 0.15 | 350 / 252 | 39% / 45% |
| J\|S | 10 | 83.52 ± 3.29 | 20.82 ± 0.48 | – | 18.82 ± 0.71 | 1.11 ± 0.05 | 486 / 388 | 17% / 15% |
| I\|P | 1 | 8.97 ± 0.30 | 7.94 ± 0.48 | 7.31 ± 0.34 | 5.27 ± 0.16 | 1.39 ± 0.08 | 459 / 366 | 47% / 52% |
| I\|P | 2 | 19.84 ± 0.30 | 8.31 ± 0.15 | 8.19 ± 0.17 | 7.48 ± 0.20 | 1.10 ± 0.04 | 350 / 393 | 32% / 39% |
| I\|P | 10 | 91.80 ± 3.05 | 24.74 ± 1.05 | 23.79 ± 0.37 | 24.41 ± 1.12 | 0.97 ± 0.05 | 486 / 529 | 15% / 16% |
| H\|D | 1 | 12.54 ± 0.18 | 12.73 ± 1.57 | 10.58 ± 0.41 | 10.21 ± 0.12 | 1.04 ± 0.04 | 459 / 532 | 32% / 39% |
| H\|D | 2 | 22.36 ± 0.27 | 11.51 ± 0.19 | 11.46 ± 0.23 | 11.63 ± 0.16 | 0.99 ± 0.02 | 350 / 550 | 23% / 35% |
| H\|D | 10 | 94.33 ± 2.93 | 28.96 ± 1.84 | 28.27 ± 0.57 | 28.30 ± 0.73 | 1.00 ± 0.03 | 486 / 686 | 13% / 18% |
| G\|F | 1 | 14.41 ± 0.13 | 13.97 ± 1.04 | 12.54 ± 0.70 | 12.58 ± 0.62 | 1.00 ± 0.07 | 459 / 644 | 27% / 38% |
| G\|F | 2 | 24.01 ± 0.34 | 13.25 ± 0.30 | 13.21 ± 0.39 | 14.67 ± 0.42 | 0.90 ± 0.04 | 350 / 652 | 20% / 33% |
| G\|F | 10 | 93.50 ± 2.68 | 31.19 ± 1.24 | 30.67 ± 0.75 | 30.87 ± 1.56 | 0.99 ± 0.06 | 486 / 788 | 12% / 19% |
| K\|S | 1 | 11.13 ± 0.43 | 7.25 ± 0.19 | – | 3.14 ± 0.06 | 2.31 ± 0.07 | 699 / 286 | 72% / 68% |
| K\|S | 2 | 22.76 ± 0.82 | 11.37 ± 0.55 | – | 5.66 ± 0.10 | 2.01 ± 0.10 | 510 / 331 | 33% / 44% |
| K\|S | 10 | 136.25 ± 3.86 | 27.52 ± 1.85 | – | 24.29 ± 0.69 | 1.13 ± 0.08 | 710 / 531 | 19% / 16% |
| J\|P | 1 | 15.42 ± 0.68 | 15.15 ± 1.08 | 11.65 ± 0.40 | 6.87 ± 0.21 | 1.69 ± 0.08 | 805 / 452 | 51% / 49% |
| J\|P | 2 | 31.04 ± 0.36 | 13.34 ± 0.48 | 13.07 ± 0.31 | 9.74 ± 0.23 | 1.34 ± 0.04 | 510 / 496 | 29% / 38% |
| J\|P | 10 | 146.03 ± 4.48 | 33.25 ± 1.47 | 31.93 ± 0.66 | 30.59 ± 2.29 | 1.04 ± 0.08 | 710 / 696 | 17% / 17% |
| I\|D | 1 | 20.78 ± 0.57 | 20.48 ± 1.23 | 14.94 ± 0.36 | 14.19 ± 0.52 | 1.05 ± 0.05 | 805 / 673 | 40% / 35% |
| I\|D | 2 | 35.02 ± 0.29 | 17.13 ± 1.07 | 16.92 ± 0.58 | 17.83 ± 0.13 | 0.95 ± 0.03 | 510 / 710 | 22% / 30% |
| I\|D | 10 | 144.74 ± 1.91 | 37.67 ± 0.56 | 36.97 ± 1.11 | 40.65 ± 0.68 | 0.91 ± 0.03 | 710 / 910 | 14% / 17% |
| H\|F | 1 | 24.48 ± 0.65 | 24.08 ± 0.96 | 19.00 ± 0.41 | 17.50 ± 0.22 | 1.09 ± 0.03 | 805 / 812 | 32% / 35% |
| H\|F | 2 | 50.45 ± 0.92 | 20.71 ± 0.36 | 20.65 ± 0.30 | 20.31 ± 0.29 | 1.02 ± 0.02 | 510 / 847 | 18% / 31% |
| H\|F | 10 | 171.86 ± 3.78 | 41.81 ± 0.90 | 40.61 ± 0.44 | 39.20 ± 1.42 | 1.04 ± 0.04 | 710 / 1047 | 13% / 20% |
| G\|G | 1 | 25.25 ± 0.71 | 25.27 ± 0.62 | 20.44 ± 0.54 | 14.22 ± 0.17 | 1.44 ± 0.04 | 805 / 674 | 29% / 35% |
| G\|G | 2 | 52.85 ± 0.64 | 22.43 ± 1.21 | 22.10 ± 0.55 | 16.31 ± 0.29 | 1.35 ± 0.04 | 510 / 701 | 17% / 32% |
| G\|G | 10 | 169.44 ± 4.30 | 43.22 ± 1.42 | 42.17 ± 1.19 | 35.47 ± 1.09 | 1.19 ± 0.05 | 710 / 901 | 13% / 19% |

### 8.6 Same center, GCC 15.2, float, 192-point batches

| pair | nprim | original (faster of VRR, HRR) | round 4 VRR | round 4 HRR | PURE | PURE over round 4 | ops per point, round 4 / PURE | % of FMA peak, round 4 / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.17 ± 0.01 | 0.17 ± 0.01 | – | 0.17 ± 0.00 | 0.98 ± 0.06 | 6 / 4 | 13% / 9% |
| P\|S | 2 | 0.36 ± 0.03 | 0.28 ± 0.01 | – | 0.28 ± 0.01 | 0.99 ± 0.06 | 6 / 6 | 8% / 8% |
| P\|S | 10 | 2.38 ± 0.31 | 0.68 ± 0.10 | – | 0.69 ± 0.10 | 0.98 ± 0.20 | 22 / 22 | 12% / 12% |
| D\|S | 1 | 0.26 ± 0.02 | 0.26 ± 0.01 | – | 0.21 ± 0.01 | 1.23 ± 0.09 | 16 / 22 | 23% / 38% |
| D\|S | 2 | 0.57 ± 0.03 | 0.50 ± 0.03 | – | 0.51 ± 0.03 | 0.99 ± 0.08 | 21 / 28 | 16% / 21% |
| D\|S | 10 | 4.92 ± 0.29 | 2.22 ± 0.41 | – | 1.99 ± 0.55 | 1.11 ± 0.37 | 53 / 60 | 9% / 11% |
| P\|P | 1 | 0.29 ± 0.01 | 0.26 ± 0.02 | 0.37 ± 0.01 | 0.29 ± 0.01 | 0.89 ± 0.08 | 16 / 18 | 23% / 23% |
| P\|P | 2 | 0.66 ± 0.05 | 0.53 ± 0.04 | 0.52 ± 0.04 | 0.53 ± 0.04 | 0.98 ± 0.10 | 21 / 21 | 15% / 15% |
| P\|P | 10 | 5.20 ± 0.61 | 2.45 ± 0.59 | 2.19 ± 0.45 | 1.79 ± 0.50 | 1.22 ± 0.43 | 53 / 53 | 9% / 11% |
| F\|S | 1 | 0.40 ± 0.02 | 0.36 ± 0.03 | – | 0.28 ± 0.02 | 1.27 ± 0.14 | 37 / 47 | 38% / 62% |
| F\|S | 2 | 0.86 ± 0.05 | 0.69 ± 0.03 | – | 0.36 ± 0.02 | 1.91 ± 0.15 | 46 / 54 | 25% / 55% |
| F\|S | 10 | 8.29 ± 0.42 | 3.03 ± 0.13 | – | 0.88 ± 0.25 | 3.47 ± 0.99 | 86 / 94 | 11% / 40% |
| D\|P | 1 | 0.45 ± 0.11 | 0.49 ± 0.06 | 0.50 ± 0.04 | 0.46 ± 0.01 | 1.06 ± 0.14 | 37 / 67 | 28% / 54% |
| D\|P | 2 | 0.94 ± 0.07 | 0.71 ± 0.05 | 0.70 ± 0.05 | 0.70 ± 0.07 | 1.00 ± 0.12 | 46 / 68 | 24% / 36% |
| D\|P | 10 | 7.79 ± 1.40 | 3.04 ± 0.32 | 2.58 ± 0.45 | 2.45 ± 0.38 | 1.06 ± 0.25 | 86 / 108 | 12% / 16% |
| G\|S | 1 | 0.44 ± 0.02 | 0.43 ± 0.04 | – | 0.43 ± 0.00 | 1.01 ± 0.10 | 70 / 78 | 60% / 68% |
| G\|S | 2 | 1.09 ± 0.08 | 0.93 ± 0.06 | – | 0.78 ± 0.05 | 1.18 ± 0.11 | 90 / 93 | 36% / 44% |
| G\|S | 10 | 11.58 ± 1.60 | 4.43 ± 0.29 | – | 4.04 ± 0.31 | 1.10 ± 0.11 | 162 / 165 | 14% / 15% |
| F\|P | 1 | 0.74 ± 0.06 | 0.64 ± 0.01 | 0.86 ± 0.02 | 0.90 ± 0.03 | 0.71 ± 0.03 | 70 / 141 | 41% / 58% |
| F\|P | 2 | 1.69 ± 0.04 | 1.21 ± 0.04 | 1.18 ± 0.04 | 1.31 ± 0.06 | 0.90 ± 0.05 | 90 / 145 | 28% / 41% |
| F\|P | 10 | 12.24 ± 1.31 | 5.20 ± 0.27 | 4.78 ± 0.41 | 4.42 ± 0.30 | 1.08 ± 0.12 | 162 / 217 | 13% / 18% |
| D\|D | 1 | 0.82 ± 0.03 | 0.80 ± 0.03 | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.83 ± 0.03 | 70 / 143 | 32% / 55% |
| D\|D | 2 | 1.91 ± 0.06 | 1.31 ± 0.05 | 1.27 ± 0.05 | 1.32 ± 0.04 | 0.96 ± 0.05 | 90 / 153 | 26% / 43% |
| D\|D | 10 | 12.78 ± 0.75 | 5.27 ± 0.28 | 4.92 ± 0.39 | 4.64 ± 0.21 | 1.06 ± 0.10 | 162 / 225 | 12% / 18% |
| H\|S | 1 | 0.86 ± 0.11 | 0.79 ± 0.08 | – | 0.64 ± 0.01 | 1.22 ± 0.12 | 136 / 119 | 64% / 69% |
| H\|S | 2 | 1.69 ± 0.06 | 1.24 ± 0.14 | – | 1.15 ± 0.06 | 1.08 ± 0.13 | 148 / 135 | 44% / 44% |
| H\|S | 10 | 14.69 ± 1.13 | 4.84 ± 0.29 | – | 4.50 ± 0.21 | 1.08 ± 0.08 | 228 / 215 | 18% / 18% |
| G\|P | 1 | 1.12 ± 0.02 | 1.17 ± 0.08 | 1.51 ± 0.24 | 1.39 ± 0.06 | 0.84 ± 0.07 | 136 / 210 | 43% / 56% |
| G\|P | 2 | 2.77 ± 0.10 | 1.75 ± 0.11 | 1.73 ± 0.12 | 1.88 ± 0.05 | 0.92 ± 0.07 | 148 / 224 | 32% / 44% |
| G\|P | 10 | 16.90 ± 1.78 | 5.98 ± 0.33 | 5.76 ± 0.13 | 5.45 ± 0.25 | 1.06 ± 0.05 | 228 / 304 | 15% / 21% |
| F\|D | 1 | 1.80 ± 0.03 | 1.56 ± 0.07 | 1.69 ± 0.02 | 2.91 ± 0.06 | 0.54 ± 0.03 | 136 / 280 | 32% / 36% |
| F\|D | 2 | 4.01 ± 0.16 | 2.18 ± 0.10 | 2.19 ± 0.09 | 3.28 ± 0.03 | 0.66 ± 0.03 | 148 / 289 | 25% / 33% |
| F\|D | 10 | 18.55 ± 1.75 | 6.68 ± 0.29 | 6.05 ± 0.22 | 6.66 ± 0.37 | 0.91 ± 0.06 | 228 / 369 | 14% / 21% |
| I\|S | 1 | 1.41 ± 0.04 | 1.34 ± 0.05 | – | 0.90 ± 0.02 | 1.48 ± 0.06 | 274 / 166 | 76% / 68% |
| I\|S | 2 | 3.04 ± 0.23 | 1.92 ± 0.04 | – | 1.57 ± 0.08 | 1.22 ± 0.07 | 239 / 194 | 46% / 46% |
| I\|S | 10 | 23.97 ± 1.25 | 8.68 ± 0.22 | – | 7.94 ± 0.24 | 1.09 ± 0.04 | 367 / 322 | 16% / 15% |
| H\|P | 1 | 2.82 ± 0.09 | 2.29 ± 0.04 | 2.30 ± 0.12 | 1.96 ± 0.06 | 1.17 ± 0.04 | 274 / 285 | 44% / 54% |
| H\|P | 2 | 5.70 ± 0.16 | 2.79 ± 0.03 | 2.81 ± 0.06 | 2.88 ± 0.10 | 0.97 ± 0.03 | 239 / 312 | 32% / 40% |
| H\|P | 10 | 24.19 ± 1.08 | 10.35 ± 0.53 | 10.14 ± 0.27 | 9.20 ± 0.44 | 1.10 ± 0.06 | 367 / 440 | 13% / 18% |
| G\|D | 1 | 3.75 ± 0.12 | 3.24 ± 0.06 | 3.36 ± 0.18 | 3.77 ± 0.03 | 0.86 ± 0.02 | 274 / 404 | 32% / 40% |
| G\|D | 2 | 6.54 ± 0.31 | 3.73 ± 0.04 | 3.67 ± 0.09 | 4.50 ± 0.12 | 0.82 ± 0.03 | 239 / 428 | 24% / 35% |
| G\|D | 10 | 26.37 ± 0.98 | 11.32 ± 0.31 | 11.14 ± 0.42 | 13.21 ± 1.19 | 0.84 ± 0.08 | 367 / 556 | 12% / 16% |
| F\|F | 1 | 4.32 ± 0.02 | 3.36 ± 0.30 | 3.53 ± 0.09 | 3.02 ± 0.04 | 1.11 ± 0.10 | 274 / 347 | 30% / 43% |
| F\|F | 2 | 6.91 ± 0.21 | 3.94 ± 0.09 | 3.91 ± 0.06 | 3.54 ± 0.08 | 1.10 ± 0.03 | 239 / 369 | 23% / 39% |
| F\|F | 10 | 31.08 ± 1.52 | 11.84 ± 0.31 | 11.10 ± 0.17 | 10.51 ± 0.51 | 1.06 ± 0.05 | 367 / 497 | 12% / 18% |
| J\|S | 1 | 3.35 ± 0.05 | 2.40 ± 0.06 | – | 1.25 ± 0.01 | 1.92 ± 0.05 | 459 / 223 | 71% / 67% |
| J\|S | 2 | 6.47 ± 0.15 | 3.39 ± 0.05 | – | 1.86 ± 0.04 | 1.82 ± 0.05 | 350 / 252 | 38% / 50% |
| J\|S | 10 | 39.70 ± 1.60 | 10.37 ± 0.39 | – | 8.58 ± 0.21 | 1.21 ± 0.05 | 486 / 388 | 17% / 17% |
| I\|P | 1 | 4.50 ± 0.16 | 3.84 ± 0.08 | 3.46 ± 0.05 | 2.74 ± 0.05 | 1.26 ± 0.03 | 459 / 366 | 49% / 50% |
| I\|P | 2 | 9.35 ± 0.20 | 4.00 ± 0.14 | 3.92 ± 0.08 | 3.45 ± 0.08 | 1.14 ± 0.03 | 350 / 393 | 33% / 42% |
| I\|P | 10 | 46.71 ± 3.70 | 12.05 ± 0.41 | 11.77 ± 0.30 | 10.64 ± 0.28 | 1.11 ± 0.04 | 486 / 529 | 15% / 18% |
| H\|D | 1 | 6.23 ± 0.07 | 5.31 ± 0.11 | 4.98 ± 0.31 | 5.06 ± 0.10 | 0.99 ± 0.06 | 459 / 532 | 34% / 39% |
| H\|D | 2 | 11.14 ± 0.64 | 5.15 ± 0.08 | 5.33 ± 0.21 | 5.77 ± 0.18 | 0.89 ± 0.03 | 350 / 550 | 25% / 35% |
| H\|D | 10 | 50.99 ± 3.27 | 13.56 ± 0.48 | 14.14 ± 1.34 | 13.36 ± 0.41 | 1.02 ± 0.05 | 486 / 686 | 13% / 19% |
| G\|F | 1 | 6.37 ± 0.05 | 6.01 ± 0.05 | 5.86 ± 0.16 | 6.37 ± 0.13 | 0.92 ± 0.03 | 459 / 644 | 29% / 38% |
| G\|F | 2 | 11.51 ± 0.25 | 6.45 ± 0.59 | 6.28 ± 0.14 | 6.98 ± 0.14 | 0.90 ± 0.03 | 350 / 652 | 21% / 35% |
| G\|F | 10 | 50.01 ± 2.37 | 14.53 ± 0.40 | 13.98 ± 0.52 | 14.57 ± 0.50 | 0.96 ± 0.05 | 486 / 788 | 13% / 20% |
| K\|S | 1 | 5.69 ± 0.13 | 3.58 ± 0.06 | – | 1.58 ± 0.02 | 2.26 ± 0.05 | 699 / 286 | 73% / 67% |
| K\|S | 2 | 10.99 ± 0.33 | 4.83 ± 0.06 | – | 2.50 ± 0.05 | 1.93 ± 0.04 | 510 / 331 | 39% / 49% |
| K\|S | 10 | 72.74 ± 3.58 | 12.55 ± 0.39 | – | 12.36 ± 0.40 | 1.02 ± 0.05 | 710 / 531 | 21% / 16% |
| J\|P | 1 | 7.22 ± 0.12 | 6.96 ± 0.10 | 6.33 ± 0.07 | 3.49 ± 0.09 | 1.81 ± 0.05 | 805 / 452 | 47% / 48% |
| J\|P | 2 | 14.69 ± 0.33 | 6.71 ± 0.12 | 6.82 ± 0.29 | 4.62 ± 0.04 | 1.45 ± 0.03 | 510 / 496 | 28% / 40% |
| J\|P | 10 | 78.28 ± 6.13 | 15.29 ± 1.43 | 14.74 ± 0.50 | 15.04 ± 0.39 | 0.98 ± 0.04 | 710 / 696 | 18% / 17% |
| I\|D | 1 | 8.65 ± 0.18 | 8.35 ± 0.34 | 7.38 ± 0.14 | 7.01 ± 0.10 | 1.05 ± 0.02 | 805 / 673 | 41% / 36% |
| I\|D | 2 | 16.99 ± 0.57 | 7.89 ± 0.20 | 7.85 ± 0.22 | 7.97 ± 0.04 | 0.98 ± 0.03 | 510 / 710 | 24% / 33% |
| I\|D | 10 | 78.29 ± 3.26 | 16.20 ± 0.55 | 15.78 ± 0.57 | 24.35 ± 1.23 | 0.65 ± 0.04 | 710 / 910 | 17% / 14% |
| H\|F | 1 | 9.93 ± 0.14 | 9.42 ± 0.33 | 8.80 ± 0.55 | 8.92 ± 0.28 | 0.99 ± 0.07 | 805 / 812 | 34% / 34% |
| H\|F | 2 | 21.54 ± 0.23 | 9.20 ± 0.32 | 9.21 ± 0.38 | 9.74 ± 0.08 | 0.95 ± 0.03 | 510 / 847 | 21% / 32% |
| H\|F | 10 | 83.94 ± 2.38 | 17.55 ± 0.34 | 17.47 ± 0.88 | 20.49 ± 0.54 | 0.85 ± 0.05 | 710 / 1047 | 15% / 19% |
| G\|G | 1 | 10.27 ± 0.12 | 9.70 ± 0.15 | 9.01 ± 0.30 | 6.95 ± 0.18 | 1.30 ± 0.05 | 805 / 674 | 33% / 36% |
| G\|G | 2 | 22.32 ± 0.25 | 9.40 ± 0.05 | 9.56 ± 0.23 | 7.56 ± 0.16 | 1.24 ± 0.03 | 510 / 701 | 20% / 34% |
| G\|G | 10 | 92.23 ± 1.54 | 17.83 ± 0.36 | 17.52 ± 0.68 | 17.92 ± 0.70 | 0.98 ± 0.05 | 710 / 901 | 15% / 19% |

### 8.7 Same center, clang 22.1, double, 192-point batches

| pair | nprim | original (faster of VRR, HRR) | round 4 VRR | round 4 HRR | PURE | PURE over round 4 | ops per point, round 4 / PURE | % of FMA peak, round 4 / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.32 ± 0.02 | 0.32 ± 0.02 | – | 0.32 ± 0.01 | 0.99 ± 0.08 | 6 / 4 | 14% / 9% |
| P\|S | 2 | 0.69 ± 0.00 | 0.51 ± 0.01 | – | 0.53 ± 0.01 | 0.96 ± 0.02 | 6 / 6 | 9% / 8% |
| P\|S | 10 | 7.83 ± 0.44 | 1.65 ± 0.18 | – | 1.60 ± 0.22 | 1.03 ± 0.18 | 22 / 22 | 10% / 10% |
| D\|S | 1 | 0.48 ± 0.05 | 0.51 ± 0.13 | – | 0.39 ± 0.03 | 1.32 ± 0.36 | 16 / 22 | 23% / 42% |
| D\|S | 2 | 1.01 ± 0.08 | 0.92 ± 0.06 | – | 0.93 ± 0.06 | 0.99 ± 0.09 | 21 / 28 | 17% / 22% |
| D\|S | 10 | 13.35 ± 1.02 | 5.10 ± 0.36 | – | 4.99 ± 0.13 | 1.02 ± 0.08 | 53 / 60 | 8% / 9% |
| P\|P | 1 | 0.61 ± 0.03 | 0.61 ± 0.03 | 0.73 ± 0.03 | 0.63 ± 0.03 | 0.97 ± 0.06 | 16 / 18 | 20% / 21% |
| P\|P | 2 | 1.29 ± 0.08 | 1.10 ± 0.04 | 1.06 ± 0.05 | 1.11 ± 0.05 | 0.95 ± 0.06 | 21 / 21 | 15% / 14% |
| P\|P | 10 | 14.24 ± 1.19 | 5.56 ± 0.14 | 5.18 ± 0.43 | 5.20 ± 0.44 | 1.00 ± 0.12 | 53 / 53 | 8% / 8% |
| F\|S | 1 | 1.02 ± 0.02 | 0.96 ± 0.05 | – | 0.44 ± 0.02 | 2.20 ± 0.15 | 37 / 47 | 29% / 80% |
| F\|S | 2 | 1.88 ± 0.11 | 1.13 ± 0.05 | – | 1.01 ± 0.06 | 1.12 ± 0.09 | 46 / 54 | 30% / 40% |
| F\|S | 10 | 19.89 ± 0.84 | 5.96 ± 0.25 | – | 5.38 ± 0.63 | 1.11 ± 0.14 | 86 / 94 | 11% / 13% |
| D\|P | 1 | 0.85 ± 0.06 | 0.91 ± 0.03 | 1.05 ± 0.04 | 0.90 ± 0.11 | 1.01 ± 0.13 | 37 / 67 | 30% / 56% |
| D\|P | 2 | 1.99 ± 0.09 | 1.47 ± 0.07 | 1.49 ± 0.06 | 1.39 ± 0.06 | 1.06 ± 0.07 | 46 / 68 | 23% / 36% |
| D\|P | 10 | 21.00 ± 0.71 | 6.71 ± 0.36 | 6.62 ± 0.92 | 5.91 ± 0.50 | 1.12 ± 0.18 | 86 / 108 | 10% / 14% |
| G\|S | 1 | 1.13 ± 0.25 | 1.07 ± 0.36 | – | 0.76 ± 0.01 | 1.41 ± 0.47 | 70 / 78 | 49% / 76% |
| G\|S | 2 | 2.09 ± 0.12 | 1.87 ± 0.09 | – | 1.76 ± 0.24 | 1.06 ± 0.16 | 90 / 93 | 36% / 39% |
| G\|S | 10 | 28.40 ± 0.52 | 10.76 ± 0.39 | – | 9.66 ± 0.54 | 1.11 ± 0.07 | 162 / 165 | 11% / 13% |
| F\|P | 1 | 1.96 ± 0.04 | 1.95 ± 0.23 | 2.21 ± 0.07 | 1.64 ± 0.06 | 1.19 ± 0.15 | 70 / 141 | 27% / 64% |
| F\|P | 2 | 4.43 ± 0.12 | 2.91 ± 0.07 | 2.97 ± 0.07 | 2.46 ± 0.06 | 1.18 ± 0.04 | 90 / 145 | 23% / 44% |
| F\|P | 10 | 30.96 ± 0.97 | 11.98 ± 0.22 | 11.70 ± 0.80 | 10.99 ± 0.55 | 1.06 ± 0.09 | 162 / 217 | 10% / 15% |
| D\|D | 1 | 2.61 ± 0.07 | 2.58 ± 0.06 | 2.61 ± 0.03 | 1.77 ± 0.15 | 1.45 ± 0.13 | 70 / 143 | 20% / 60% |
| D\|D | 2 | 5.20 ± 0.12 | 3.33 ± 0.07 | 3.37 ± 0.01 | 2.68 ± 0.11 | 1.24 ± 0.06 | 90 / 153 | 20% / 42% |
| D\|D | 10 | 31.61 ± 0.68 | 13.01 ± 0.21 | 11.89 ± 0.55 | 11.22 ± 0.61 | 1.06 ± 0.08 | 162 / 225 | 10% / 15% |
| H\|S | 1 | 1.86 ± 0.25 | 1.62 ± 0.20 | – | 1.19 ± 0.01 | 1.37 ± 0.17 | 136 / 119 | 62% / 74% |
| H\|S | 2 | 3.80 ± 0.20 | 2.45 ± 0.06 | – | 2.33 ± 0.42 | 1.05 ± 0.19 | 148 / 135 | 45% / 43% |
| H\|S | 10 | 39.33 ± 1.08 | 10.41 ± 0.42 | – | 10.28 ± 0.57 | 1.01 ± 0.07 | 228 / 215 | 16% / 16% |
| G\|P | 1 | 3.41 ± 0.05 | 3.40 ± 0.16 | 3.49 ± 0.10 | 2.20 ± 0.01 | 1.55 ± 0.07 | 136 / 210 | 30% / 71% |
| G\|P | 2 | 7.24 ± 0.11 | 4.03 ± 0.10 | 4.19 ± 0.06 | 3.23 ± 0.09 | 1.25 ± 0.05 | 148 / 224 | 27% / 52% |
| G\|P | 10 | 42.22 ± 0.49 | 12.96 ± 0.49 | 12.35 ± 0.66 | 11.17 ± 0.49 | 1.11 ± 0.08 | 228 / 304 | 14% / 20% |
| F\|D | 1 | 4.53 ± 0.04 | 4.49 ± 0.06 | 4.63 ± 0.06 | 3.03 ± 0.12 | 1.48 ± 0.06 | 136 / 280 | 23% / 69% |
| F\|D | 2 | 9.09 ± 0.08 | 5.24 ± 0.11 | 5.32 ± 0.11 | 3.95 ± 0.07 | 1.33 ± 0.04 | 148 / 289 | 21% / 54% |
| F\|D | 10 | 44.08 ± 1.12 | 13.89 ± 0.41 | 14.10 ± 0.39 | 11.86 ± 0.32 | 1.17 ± 0.05 | 228 / 369 | 12% / 23% |
| I\|S | 1 | 3.18 ± 0.46 | 3.02 ± 0.54 | – | 1.79 ± 0.00 | 1.69 ± 0.30 | 274 / 166 | 67% / 69% |
| I\|S | 2 | 6.84 ± 0.71 | 3.88 ± 0.12 | – | 3.37 ± 0.31 | 1.15 ± 0.11 | 239 / 194 | 46% / 43% |
| I\|S | 10 | 52.78 ± 4.58 | 18.67 ± 0.91 | – | 18.64 ± 0.64 | 1.00 ± 0.06 | 367 / 322 | 15% / 13% |
| H\|P | 1 | 5.95 ± 0.59 | 4.96 ± 0.29 | 5.15 ± 0.12 | 3.14 ± 0.13 | 1.58 ± 0.11 | 274 / 285 | 41% / 67% |
| H\|P | 2 | 12.60 ± 0.72 | 6.56 ± 0.35 | 6.37 ± 0.24 | 4.84 ± 0.14 | 1.32 ± 0.06 | 239 / 312 | 28% / 48% |
| H\|P | 10 | 68.16 ± 4.99 | 22.82 ± 1.15 | 21.39 ± 1.24 | 21.16 ± 0.46 | 1.01 ± 0.06 | 367 / 440 | 13% / 15% |
| G\|D | 1 | 8.39 ± 0.78 | 6.78 ± 0.20 | 7.52 ± 0.21 | 4.85 ± 0.26 | 1.40 ± 0.08 | 274 / 404 | 30% / 62% |
| G\|D | 2 | 15.21 ± 0.54 | 8.95 ± 0.55 | 8.83 ± 0.14 | 6.55 ± 0.11 | 1.35 ± 0.03 | 239 / 428 | 20% / 49% |
| G\|D | 10 | 72.22 ± 7.43 | 25.22 ± 0.85 | 23.88 ± 0.57 | 22.07 ± 1.00 | 1.08 ± 0.06 | 367 / 556 | 11% / 19% |
| F\|F | 1 | 8.92 ± 0.13 | 7.66 ± 0.18 | 8.46 ± 0.23 | 4.31 ± 0.11 | 1.78 ± 0.06 | 274 / 347 | 27% / 60% |
| F\|F | 2 | 13.95 ± 0.52 | 9.50 ± 0.19 | 9.70 ± 0.22 | 5.87 ± 0.30 | 1.62 ± 0.09 | 239 / 369 | 19% / 47% |
| F\|F | 10 | 71.07 ± 4.84 | 26.16 ± 0.60 | 25.53 ± 0.61 | 22.86 ± 0.42 | 1.12 ± 0.03 | 367 / 497 | 11% / 16% |
| J\|S | 1 | 7.65 ± 0.93 | 5.44 ± 0.72 | – | 2.29 ± 0.02 | 2.38 ± 0.31 | 459 / 223 | 63% / 73% |
| J\|S | 2 | 15.26 ± 1.91 | 5.49 ± 0.37 | – | 4.08 ± 0.19 | 1.35 ± 0.11 | 350 / 252 | 47% / 46% |
| J\|S | 10 | 98.41 ± 9.42 | 19.78 ± 0.69 | – | 18.87 ± 0.77 | 1.05 ± 0.06 | 486 / 388 | 18% / 15% |
| I\|P | 1 | 9.48 ± 0.29 | 9.53 ± 1.23 | 7.39 ± 0.60 | 3.94 ± 0.11 | 1.87 ± 0.16 | 459 / 366 | 46% / 69% |
| I\|P | 2 | 22.22 ± 0.86 | 8.60 ± 0.25 | 8.81 ± 0.22 | 5.97 ± 0.17 | 1.44 ± 0.06 | 350 / 393 | 30% / 49% |
| I\|P | 10 | 106.25 ± 5.92 | 24.14 ± 0.76 | 24.56 ± 0.29 | 22.55 ± 0.40 | 1.07 ± 0.04 | 486 / 529 | 15% / 17% |
| H\|D | 1 | 14.31 ± 2.12 | 12.62 ± 0.86 | 10.54 ± 0.54 | 7.44 ± 0.57 | 1.42 ± 0.13 | 459 / 532 | 32% / 53% |
| H\|D | 2 | 24.90 ± 1.77 | 11.60 ± 0.11 | 11.82 ± 0.12 | 8.61 ± 0.28 | 1.35 ± 0.05 | 350 / 550 | 22% / 48% |
| H\|D | 10 | 108.19 ± 12.33 | 28.80 ± 0.82 | 28.80 ± 0.90 | 26.71 ± 2.00 | 1.08 ± 0.09 | 486 / 686 | 13% / 19% |
| G\|F | 1 | 15.55 ± 1.42 | 14.24 ± 1.23 | 12.68 ± 0.59 | 9.78 ± 0.79 | 1.30 ± 0.12 | 459 / 644 | 27% / 49% |
| G\|F | 2 | 26.98 ± 2.21 | 13.97 ± 0.28 | 14.00 ± 0.23 | 10.61 ± 0.25 | 1.32 ± 0.04 | 350 / 652 | 19% / 46% |
| G\|F | 10 | 112.21 ± 9.77 | 30.82 ± 0.57 | 31.16 ± 0.60 | 26.92 ± 0.72 | 1.15 ± 0.04 | 486 / 788 | 12% / 22% |
| K\|S | 1 | 15.76 ± 2.02 | 6.67 ± 0.49 | – | 2.96 ± 0.02 | 2.26 ± 0.17 | 699 / 286 | 78% / 72% |
| K\|S | 2 | 30.85 ± 3.30 | 8.28 ± 0.17 | – | 5.49 ± 0.55 | 1.51 ± 0.15 | 510 / 331 | 46% / 45% |
| K\|S | 10 | 177.98 ± 19.58 | 26.14 ± 0.87 | – | 24.20 ± 0.88 | 1.08 ± 0.05 | 710 / 531 | 20% / 16% |
| J\|P | 1 | 17.97 ± 0.34 | 18.05 ± 0.32 | 11.74 ± 0.80 | 4.87 ± 0.14 | 2.41 ± 0.18 | 805 / 452 | 51% / 69% |
| J\|P | 2 | 38.26 ± 2.43 | 12.66 ± 0.13 | 13.14 ± 0.35 | 7.80 ± 0.06 | 1.62 ± 0.02 | 510 / 496 | 30% / 47% |
| J\|P | 10 | 201.43 ± 13.90 | 32.33 ± 1.24 | 33.03 ± 1.16 | 29.52 ± 1.37 | 1.10 ± 0.07 | 710 / 696 | 16% / 18% |
| I\|D | 1 | 22.74 ± 1.42 | 21.88 ± 0.63 | 14.28 ± 0.51 | 10.44 ± 0.21 | 1.37 ± 0.06 | 805 / 673 | 42% / 48% |
| I\|D | 2 | 46.03 ± 0.68 | 16.36 ± 0.08 | 16.15 ± 0.20 | 12.09 ± 0.28 | 1.34 ± 0.04 | 510 / 710 | 23% / 44% |
| I\|D | 10 | 225.88 ± 10.11 | 36.54 ± 1.11 | 36.27 ± 1.02 | 32.78 ± 0.73 | 1.11 ± 0.04 | 710 / 910 | 15% / 21% |
| H\|F | 1 | 26.64 ± 1.84 | 24.64 ± 1.47 | 18.77 ± 1.00 | 14.36 ± 0.86 | 1.31 ± 0.10 | 805 / 812 | 32% / 42% |
| H\|F | 2 | 54.01 ± 4.14 | 26.25 ± 2.08 | 22.28 ± 1.76 | 17.32 ± 1.38 | 1.29 ± 0.14 | 510 / 847 | 17% / 36% |
| H\|F | 10 | 240.04 ± 9.32 | 47.07 ± 1.82 | 43.32 ± 1.86 | 37.44 ± 0.69 | 1.16 ± 0.05 | 710 / 1047 | 12% / 21% |
| G\|G | 1 | 30.23 ± 3.56 | 30.99 ± 5.22 | 21.18 ± 1.00 | 12.42 ± 1.11 | 1.71 ± 0.17 | 805 / 674 | 28% / 40% |
| G\|G | 2 | 53.41 ± 2.70 | 24.64 ± 1.50 | 25.12 ± 1.76 | 15.94 ± 0.90 | 1.55 ± 0.13 | 510 / 701 | 15% / 33% |
| G\|G | 10 | 227.52 ± 19.03 | 44.66 ± 1.96 | 45.19 ± 0.80 | 33.46 ± 0.99 | 1.33 ± 0.07 | 710 / 901 | 12% / 20% |

### 8.8 Same center, clang 22.1, float, 192-point batches

| pair | nprim | original (faster of VRR, HRR) | round 4 VRR | round 4 HRR | PURE | PURE over round 4 | ops per point, round 4 / PURE | % of FMA peak, round 4 / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.16 ± 0.01 | 0.16 ± 0.01 | – | 0.16 ± 0.00 | 1.00 ± 0.07 | 6 / 4 | 14% / 9% |
| P\|S | 2 | 0.38 ± 0.02 | 0.28 ± 0.00 | – | 0.27 ± 0.00 | 1.02 ± 0.01 | 6 / 6 | 8% / 8% |
| P\|S | 10 | 2.33 ± 0.20 | 0.74 ± 0.12 | – | 0.73 ± 0.09 | 1.02 ± 0.20 | 22 / 22 | 11% / 11% |
| D\|S | 1 | 0.25 ± 0.02 | 0.25 ± 0.02 | – | 0.20 ± 0.01 | 1.25 ± 0.11 | 16 / 22 | 24% / 41% |
| D\|S | 2 | 0.52 ± 0.05 | 0.44 ± 0.03 | – | 0.44 ± 0.03 | 1.01 ± 0.10 | 21 / 28 | 18% / 24% |
| D\|S | 10 | 4.92 ± 0.52 | 1.86 ± 0.46 | – | 1.93 ± 0.30 | 0.96 ± 0.28 | 53 / 60 | 11% / 12% |
| P\|P | 1 | 0.32 ± 0.01 | 0.30 ± 0.01 | 0.35 ± 0.01 | 0.32 ± 0.02 | 0.96 ± 0.06 | 16 / 18 | 20% / 21% |
| P\|P | 2 | 0.68 ± 0.03 | 0.53 ± 0.03 | 0.51 ± 0.03 | 0.51 ± 0.03 | 0.99 ± 0.09 | 21 / 21 | 15% / 15% |
| P\|P | 10 | 5.27 ± 0.60 | 2.13 ± 0.60 | 1.86 ± 0.36 | 1.74 ± 0.49 | 1.07 ± 0.37 | 53 / 53 | 11% / 11% |
| F\|S | 1 | 0.47 ± 0.01 | 0.47 ± 0.02 | – | 0.22 ± 0.01 | 2.10 ± 0.12 | 37 / 47 | 30% / 79% |
| F\|S | 2 | 0.92 ± 0.04 | 0.54 ± 0.04 | – | 0.49 ± 0.04 | 1.09 ± 0.12 | 46 / 54 | 32% / 41% |
| F\|S | 10 | 8.43 ± 0.70 | 2.57 ± 0.30 | – | 2.23 ± 0.57 | 1.16 ± 0.33 | 86 / 94 | 12% / 16% |
| D\|P | 1 | 0.39 ± 0.01 | 0.41 ± 0.02 | 0.54 ± 0.03 | 0.48 ± 0.06 | 0.85 ± 0.12 | 37 / 67 | 33% / 52% |
| D\|P | 2 | 0.98 ± 0.03 | 0.74 ± 0.04 | 0.72 ± 0.04 | 0.68 ± 0.05 | 1.05 ± 0.10 | 46 / 68 | 24% / 37% |
| D\|P | 10 | 9.10 ± 0.85 | 3.02 ± 0.37 | 2.71 ± 0.45 | 2.55 ± 0.56 | 1.06 ± 0.29 | 86 / 108 | 12% / 16% |
| G\|S | 1 | 0.50 ± 0.06 | 0.44 ± 0.05 | – | 0.38 ± 0.00 | 1.15 ± 0.13 | 70 / 78 | 60% / 77% |
| G\|S | 2 | 0.99 ± 0.06 | 0.87 ± 0.05 | – | 0.72 ± 0.05 | 1.21 ± 0.10 | 90 / 93 | 38% / 48% |
| G\|S | 10 | 11.54 ± 1.08 | 4.34 ± 0.22 | – | 4.11 ± 0.33 | 1.06 ± 0.10 | 162 / 165 | 14% / 15% |
| F\|P | 1 | 0.75 ± 0.01 | 0.73 ± 0.02 | 0.99 ± 0.08 | 0.86 ± 0.03 | 0.84 ± 0.04 | 70 / 141 | 36% / 61% |
| F\|P | 2 | 1.70 ± 0.06 | 1.29 ± 0.04 | 1.25 ± 0.05 | 1.25 ± 0.05 | 1.00 ± 0.06 | 90 / 145 | 27% / 43% |
| F\|P | 10 | 12.87 ± 1.73 | 5.20 ± 0.21 | 4.96 ± 0.20 | 4.70 ± 0.41 | 1.05 ± 0.10 | 162 / 217 | 12% / 17% |
| D\|D | 1 | 0.81 ± 0.02 | 0.79 ± 0.02 | 1.05 ± 0.03 | 0.88 ± 0.02 | 0.90 ± 0.03 | 70 / 143 | 33% / 60% |
| D\|D | 2 | 1.87 ± 0.06 | 1.41 ± 0.05 | 1.35 ± 0.09 | 1.29 ± 0.04 | 1.05 ± 0.08 | 90 / 153 | 25% / 44% |
| D\|D | 10 | 14.13 ± 2.11 | 5.15 ± 0.22 | 4.85 ± 0.37 | 4.63 ± 0.29 | 1.05 ± 0.10 | 162 / 225 | 12% / 18% |
| H\|S | 1 | 0.73 ± 0.05 | 0.74 ± 0.06 | – | 0.63 ± 0.02 | 1.18 ± 0.09 | 136 / 119 | 68% / 70% |
| H\|S | 2 | 1.64 ± 0.07 | 1.14 ± 0.07 | – | 0.92 ± 0.08 | 1.24 ± 0.13 | 148 / 135 | 48% / 54% |
| H\|S | 10 | 15.49 ± 1.57 | 4.84 ± 0.23 | – | 4.37 ± 0.31 | 1.11 ± 0.10 | 228 / 215 | 18% / 18% |
| G\|P | 1 | 1.13 ± 0.03 | 1.24 ± 0.09 | 1.36 ± 0.06 | 1.17 ± 0.02 | 1.06 ± 0.08 | 136 / 210 | 41% / 67% |
| G\|P | 2 | 2.66 ± 0.07 | 1.70 ± 0.04 | 1.71 ± 0.05 | 1.63 ± 0.07 | 1.04 ± 0.05 | 148 / 224 | 32% / 51% |
| G\|P | 10 | 17.68 ± 1.08 | 5.59 ± 0.26 | 5.36 ± 0.36 | 4.89 ± 0.21 | 1.10 ± 0.09 | 228 / 304 | 16% / 23% |
| F\|D | 1 | 2.02 ± 0.06 | 1.70 ± 0.04 | 1.90 ± 0.04 | 1.54 ± 0.03 | 1.10 ± 0.03 | 136 / 280 | 30% / 68% |
| F\|D | 2 | 4.22 ± 0.27 | 2.32 ± 0.06 | 2.42 ± 0.03 | 1.98 ± 0.08 | 1.17 ± 0.06 | 148 / 289 | 24% / 54% |
| F\|D | 10 | 18.84 ± 1.46 | 6.44 ± 0.31 | 6.05 ± 0.36 | 5.18 ± 0.29 | 1.17 ± 0.09 | 228 / 369 | 14% / 26% |
| I\|S | 1 | 1.39 ± 0.15 | 1.38 ± 0.28 | – | 0.89 ± 0.00 | 1.55 ± 0.32 | 274 / 166 | 74% / 69% |
| I\|S | 2 | 3.06 ± 0.25 | 1.78 ± 0.08 | – | 1.36 ± 0.05 | 1.30 ± 0.08 | 239 / 194 | 50% / 53% |
| I\|S | 10 | 24.40 ± 2.73 | 6.77 ± 0.26 | – | 6.43 ± 0.47 | 1.05 ± 0.09 | 367 / 322 | 20% / 19% |
| H\|P | 1 | 2.94 ± 0.16 | 2.27 ± 0.06 | 2.39 ± 0.16 | 1.60 ± 0.05 | 1.42 ± 0.05 | 274 / 285 | 45% / 66% |
| H\|P | 2 | 6.19 ± 0.21 | 2.87 ± 0.09 | 3.05 ± 0.06 | 2.28 ± 0.03 | 1.26 ± 0.04 | 239 / 312 | 31% / 51% |
| H\|P | 10 | 31.35 ± 1.46 | 8.80 ± 0.36 | 8.19 ± 0.28 | 7.50 ± 0.35 | 1.09 ± 0.06 | 367 / 440 | 17% / 22% |
| G\|D | 1 | 3.93 ± 0.13 | 3.17 ± 0.03 | 3.47 ± 0.06 | 2.42 ± 0.08 | 1.31 ± 0.05 | 274 / 404 | 32% / 62% |
| G\|D | 2 | 7.20 ± 0.29 | 3.97 ± 0.24 | 4.02 ± 0.16 | 3.37 ± 0.09 | 1.18 ± 0.08 | 239 / 428 | 22% / 47% |
| G\|D | 10 | 32.10 ± 1.91 | 9.99 ± 0.51 | 9.78 ± 0.75 | 8.94 ± 0.39 | 1.09 ± 0.10 | 367 / 556 | 14% / 23% |
| F\|F | 1 | 4.40 ± 0.15 | 3.46 ± 0.11 | 3.81 ± 0.17 | 2.21 ± 0.11 | 1.57 ± 0.10 | 274 / 347 | 29% / 58% |
| F\|F | 2 | 6.79 ± 0.56 | 4.06 ± 0.10 | 4.34 ± 0.07 | 2.94 ± 0.02 | 1.38 ± 0.03 | 239 / 369 | 22% / 47% |
| F\|F | 10 | 27.50 ± 1.85 | 10.35 ± 0.40 | 10.56 ± 0.16 | 8.42 ± 0.22 | 1.23 ± 0.06 | 367 / 497 | 13% / 22% |
| J\|S | 1 | 3.36 ± 0.27 | 2.78 ± 0.35 | – | 1.14 ± 0.01 | 2.44 ± 0.31 | 459 / 223 | 62% / 73% |
| J\|S | 2 | 7.26 ± 0.70 | 2.51 ± 0.06 | – | 1.66 ± 0.07 | 1.51 ± 0.07 | 350 / 252 | 52% / 56% |
| J\|S | 10 | 49.20 ± 2.96 | 8.03 ± 0.25 | – | 6.80 ± 0.29 | 1.18 ± 0.06 | 486 / 388 | 23% / 21% |
| I\|P | 1 | 4.65 ± 0.26 | 4.73 ± 0.39 | 3.57 ± 0.08 | 2.02 ± 0.05 | 1.77 ± 0.06 | 459 / 366 | 48% / 67% |
| I\|P | 2 | 10.46 ± 0.59 | 3.90 ± 0.11 | 4.11 ± 0.10 | 2.77 ± 0.06 | 1.41 ± 0.05 | 350 / 393 | 33% / 53% |
| I\|P | 10 | 51.16 ± 1.22 | 10.32 ± 0.36 | 9.29 ± 0.24 | 8.20 ± 0.41 | 1.13 ± 0.06 | 486 / 529 | 19% / 24% |
| H\|D | 1 | 6.35 ± 0.22 | 5.70 ± 0.30 | 4.87 ± 0.13 | 3.78 ± 0.22 | 1.29 ± 0.08 | 459 / 532 | 35% / 52% |
| H\|D | 2 | 12.14 ± 1.23 | 5.52 ± 0.20 | 5.52 ± 0.09 | 4.26 ± 0.05 | 1.30 ± 0.05 | 350 / 550 | 24% / 48% |
| H\|D | 10 | 54.89 ± 3.85 | 12.30 ± 0.37 | 11.43 ± 0.48 | 10.02 ± 0.28 | 1.14 ± 0.06 | 486 / 686 | 16% / 25% |
| G\|F | 1 | 6.69 ± 0.22 | 6.08 ± 0.21 | 5.59 ± 0.18 | 5.14 ± 0.14 | 1.09 ± 0.05 | 459 / 644 | 31% / 47% |
| G\|F | 2 | 12.72 ± 1.10 | 6.03 ± 0.13 | 6.25 ± 0.14 | 5.33 ± 0.13 | 1.13 ± 0.04 | 350 / 652 | 22% / 46% |
| G\|F | 10 | 56.34 ± 2.57 | 12.69 ± 0.44 | 12.44 ± 0.68 | 10.92 ± 0.26 | 1.14 ± 0.07 | 486 / 788 | 15% / 27% |
| K\|S | 1 | 7.15 ± 0.50 | 3.18 ± 0.15 | – | 1.47 ± 0.00 | 2.16 ± 0.10 | 699 / 286 | 82% / 72% |
| K\|S | 2 | 14.27 ± 1.08 | 3.78 ± 0.08 | – | 2.23 ± 0.05 | 1.69 ± 0.05 | 510 / 331 | 50% / 55% |
| K\|S | 10 | 98.20 ± 7.65 | 11.63 ± 0.46 | – | 9.74 ± 0.20 | 1.19 ± 0.05 | 710 / 531 | 23% / 20% |
| J\|P | 1 | 8.15 ± 0.64 | 8.06 ± 1.01 | 5.33 ± 0.29 | 2.51 ± 0.04 | 2.13 ± 0.12 | 805 / 452 | 56% / 67% |
| J\|P | 2 | 18.05 ± 0.61 | 5.61 ± 0.10 | 6.07 ± 0.19 | 3.69 ± 0.05 | 1.52 ± 0.03 | 510 / 496 | 34% / 50% |
| J\|P | 10 | 97.42 ± 1.80 | 15.73 ± 1.13 | 15.37 ± 0.51 | 12.12 ± 0.69 | 1.27 ± 0.08 | 710 / 696 | 17% / 21% |
| I\|D | 1 | 9.17 ± 0.40 | 9.33 ± 0.52 | 6.45 ± 0.23 | 4.86 ± 0.24 | 1.33 ± 0.08 | 805 / 673 | 46% / 52% |
| I\|D | 2 | 21.77 ± 1.06 | 7.23 ± 0.07 | 7.22 ± 0.11 | 5.75 ± 0.08 | 1.25 ± 0.03 | 510 / 710 | 26% / 46% |
| I\|D | 10 | 109.25 ± 4.69 | 16.53 ± 0.54 | 15.78 ± 0.63 | 16.11 ± 0.41 | 0.98 ± 0.05 | 710 / 910 | 17% / 21% |
| H\|F | 1 | 10.83 ± 0.51 | 10.56 ± 1.05 | 7.81 ± 0.49 | 7.18 ± 0.45 | 1.09 ± 0.10 | 805 / 812 | 38% / 42% |
| H\|F | 2 | 22.48 ± 1.81 | 9.22 ± 1.15 | 9.29 ± 0.78 | 7.62 ± 0.35 | 1.21 ± 0.16 | 510 / 847 | 21% / 41% |
| H\|F | 10 | 104.72 ± 12.37 | 19.79 ± 0.91 | 18.41 ± 0.88 | 19.71 ± 0.87 | 0.93 ± 0.06 | 710 / 1047 | 14% / 20% |
| G\|G | 1 | 11.15 ± 1.00 | 12.12 ± 2.41 | 12.61 ± 0.94 | 5.84 ± 0.30 | 2.08 ± 0.43 | 805 / 674 | 25% / 43% |
| G\|G | 2 | 25.49 ± 1.60 | 11.04 ± 2.42 | 14.93 ± 2.28 | 7.11 ± 1.24 | 1.55 ± 0.43 | 510 / 701 | 17% / 37% |
| G\|G | 10 | 118.52 ± 9.81 | 20.56 ± 2.46 | 23.97 ± 2.74 | 18.51 ± 2.26 | 1.11 ± 0.19 | 710 / 901 | 13% / 18% |

### 8.9 Different centers, GCC 15.2, double, 128-point batches

| pair | nprim | Cartesian VRR | Cartesian HRR | PURE | speedup | ops per point, Cartesian / PURE | % of FMA peak, Cartesian / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.37 ± 0.03 | – | 0.38 ± 0.03 | 0.97 ± 0.10 | 9 / 9 | 18% / 17% |
| P\|S | 2 | 0.78 ± 0.06 | – | 1.01 ± 0.00 | 0.77 ± 0.06 | 21 / 37 | 20% / 27% |
| P\|S | 10 | 8.15 ± 0.71 | – | 5.03 ± 0.59 | 1.62 ± 0.24 | 117 / 85 | 11% / 13% |
| D\|S | 1 | 0.50 ± 0.06 | – | 0.68 ± 0.04 | 0.74 ± 0.10 | 41 / 49 | 61% / 53% |
| D\|S | 2 | 1.10 ± 0.10 | – | 1.42 ± 0.02 | 0.77 ± 0.07 | 88 / 89 | 60% / 47% |
| D\|S | 10 | 14.00 ± 1.60 | – | 9.64 ± 0.75 | 1.45 ± 0.20 | 464 / 233 | 25% / 18% |
| P\|P | 1 | 0.64 ± 0.11 | 0.86 ± 0.01 | 0.66 ± 0.01 | 0.97 ± 0.17 | 50 / 50 | 58% / 56% |
| P\|P | 2 | 1.26 ± 0.07 | 1.52 ± 0.08 | 1.97 ± 0.05 | 0.64 ± 0.04 | 103 / 126 | 61% / 48% |
| P\|P | 10 | 15.40 ± 1.39 | 14.01 ± 0.26 | 10.95 ± 0.65 | 1.28 ± 0.08 | 503 / 286 | 27% / 19% |
| F\|S | 1 | 1.13 ± 0.08 | – | 1.49 ± 0.06 | 0.75 ± 0.06 | 100 / 120 | 66% / 60% |
| F\|S | 2 | 2.28 ± 0.15 | – | 2.29 ± 0.06 | 0.99 ± 0.07 | 210 / 177 | 69% / 58% |
| F\|S | 10 | 18.67 ± 2.22 | – | 16.01 ± 0.31 | 1.17 ± 0.14 | 1090 / 465 | 43% / 22% |
| D\|P | 1 | 1.43 ± 0.01 | 1.96 ± 0.05 | 1.87 ± 0.01 | 0.77 ± 0.01 | 136 / 160 | 71% / 64% |
| D\|P | 2 | 3.12 ± 0.15 | 3.21 ± 0.05 | 3.68 ± 0.04 | 0.85 ± 0.04 | 258 / 279 | 62% / 56% |
| D\|P | 10 | 26.57 ± 3.60 | 23.74 ± 2.01 | 18.47 ± 0.94 | 1.29 ± 0.13 | 1234 / 607 | 39% / 24% |
| G\|S | 1 | 2.18 ± 0.11 | – | 2.61 ± 0.12 | 0.84 ± 0.06 | 192 / 229 | 66% / 65% |
| G\|S | 2 | 4.34 ± 0.19 | – | 3.87 ± 0.05 | 1.12 ± 0.05 | 399 / 307 | 68% / 59% |
| G\|S | 10 | 31.61 ± 3.85 | – | 21.16 ± 1.37 | 1.49 ± 0.21 | 2055 / 811 | 48% / 29% |
| F\|P | 1 | 2.95 ± 0.11 | 3.88 ± 0.09 | 3.97 ± 0.04 | 0.74 ± 0.03 | 264 / 324 | 67% / 61% |
| F\|P | 2 | 6.24 ± 0.05 | 6.57 ± 0.69 | 6.25 ± 0.05 | 1.00 ± 0.01 | 499 / 510 | 60% / 61% |
| F\|P | 10 | 40.06 ± 1.26 | 38.55 ± 0.93 | 25.74 ± 1.57 | 1.50 ± 0.10 | 2379 / 1078 | 46% / 31% |
| D\|D | 1 | 3.70 ± 0.05 | 4.64 ± 0.15 | 4.86 ± 0.07 | 0.76 ± 0.02 | 354 / 442 | 71% / 68% |
| D\|D | 2 | 8.66 ± 0.47 | 7.50 ± 0.32 | 7.48 ± 0.26 | 1.00 ± 0.06 | 607 / 583 | 60% / 58% |
| D\|D | 10 | 47.68 ± 0.93 | 44.06 ± 0.69 | 31.69 ± 3.91 | 1.39 ± 0.17 | 2583 / 1191 | 44% / 28% |
| H\|S | 1 | 4.01 ± 0.18 | – | 4.40 ± 0.12 | 0.91 ± 0.05 | 344 / 381 | 64% / 64% |
| H\|S | 2 | 8.14 ± 0.26 | – | 5.81 ± 0.10 | 1.40 ± 0.05 | 709 / 479 | 65% / 61% |
| H\|S | 10 | 47.98 ± 1.76 | – | 27.60 ± 2.45 | 1.74 ± 0.17 | 3629 / 1247 | 56% / 34% |
| G\|P | 1 | 5.42 ± 0.22 | 8.21 ± 0.42 | 7.23 ± 0.14 | 0.75 ± 0.03 | 453 / 561 | 62% / 58% |
| G\|P | 2 | 11.79 ± 0.29 | 12.53 ± 0.15 | 10.73 ± 0.17 | 1.10 ± 0.03 | 858 / 827 | 54% / 57% |
| G\|P | 10 | 73.17 ± 2.68 | 64.69 ± 1.88 | 37.72 ± 2.74 | 1.71 ± 0.13 | 4098 / 1707 | 47% / 34% |
| F\|D | 1 | 8.65 ± 0.36 | 11.98 ± 0.56 | 12.40 ± 0.22 | 0.70 ± 0.03 | 624 / 777 | 54% / 47% |
| F\|D | 2 | 18.65 ± 0.49 | 16.53 ± 0.63 | 15.23 ± 0.48 | 1.08 ± 0.05 | 1062 / 999 | 48% / 49% |
| F\|D | 10 | 90.05 ± 3.53 | 67.56 ± 0.58 | 43.77 ± 1.89 | 1.54 ± 0.07 | 4526 / 1943 | 50% / 33% |
| I\|S | 1 | 6.23 ± 0.15 | – | 7.20 ± 0.14 | 0.87 ± 0.03 | 558 / 576 | 67% / 60% |
| I\|S | 2 | 12.79 ± 0.11 | – | 8.63 ± 0.08 | 1.48 ± 0.02 | 1144 / 708 | 67% / 61% |
| I\|S | 10 | 76.18 ± 1.39 | – | 37.64 ± 1.72 | 2.02 ± 0.10 | 5832 / 1852 | 57% / 37% |
| H\|P | 1 | 10.23 ± 0.95 | 14.88 ± 0.44 | 13.08 ± 0.33 | 0.78 ± 0.08 | 734 / 932 | 53% / 53% |
| H\|P | 2 | 21.48 ± 0.70 | 22.47 ± 0.42 | 19.63 ± 0.34 | 1.09 ± 0.04 | 1397 / 1238 | 48% / 47% |
| H\|P | 10 | 119.67 ± 3.94 | 94.61 ± 2.27 | 53.69 ± 3.01 | 1.76 ± 0.11 | 6701 / 2534 | 53% / 35% |
| G\|D | 1 | 17.19 ± 1.17 | 23.66 ± 1.19 | 19.84 ± 0.49 | 0.87 ± 0.06 | 998 / 1208 | 43% / 45% |
| G\|D | 2 | 33.48 ± 0.56 | 29.96 ± 1.33 | 25.33 ± 0.36 | 1.18 ± 0.06 | 1696 / 1563 | 42% / 46% |
| G\|D | 10 | 194.20 ± 13.80 | 110.21 ± 5.82 | 61.56 ± 1.67 | 1.79 ± 0.11 | 7256 / 2963 | 49% / 36% |
| F\|F | 1 | 21.43 ± 1.17 | 23.59 ± 1.11 | 22.96 ± 0.40 | 0.93 ± 0.05 | 1243 / 1432 | 43% / 46% |
| F\|F | 2 | 41.95 ± 0.45 | 32.76 ± 1.29 | 28.06 ± 0.23 | 1.17 ± 0.05 | 1976 / 1700 | 45% / 45% |
| F\|F | 10 | 210.20 ± 4.95 | 133.26 ± 14.75 | 72.32 ± 1.21 | 1.84 ± 0.21 | 7768 / 3164 | 43% / 33% |
| J\|S | 1 | 9.53 ± 0.13 | – | 11.83 ± 0.17 | 0.81 ± 0.02 | 801 / 822 | 63% / 52% |
| J\|S | 2 | 19.53 ± 0.37 | – | 12.89 ± 0.24 | 1.52 ± 0.04 | 1638 / 1000 | 62% / 58% |
| J\|S | 10 | 112.90 ± 2.51 | – | 50.76 ± 2.60 | 2.22 ± 0.12 | 8334 / 2568 | 55% / 38% |
| I\|P | 1 | 16.45 ± 0.95 | 24.58 ± 1.35 | 20.58 ± 0.30 | 0.80 ± 0.05 | 1081 / 1382 | 49% / 50% |
| I\|P | 2 | 33.70 ± 1.18 | 35.85 ± 1.34 | 27.02 ± 0.36 | 1.25 ± 0.05 | 2060 / 1751 | 45% / 48% |
| I\|P | 10 | 212.96 ± 13.03 | 143.87 ± 3.44 | 67.02 ± 0.57 | 2.15 ± 0.05 | 9892 / 3543 | 51% / 39% |
| H\|D | 1 | 25.84 ± 2.01 | 35.72 ± 1.45 | 31.21 ± 0.24 | 0.83 ± 0.06 | 1475 / 1810 | 42% / 43% |
| H\|D | 2 | 50.92 ± 0.96 | 51.37 ± 3.12 | 37.28 ± 1.07 | 1.37 ± 0.05 | 2525 / 2280 | 37% / 45% |
| H\|D | 10 | 294.34 ± 17.57 | 177.23 ± 2.43 | 88.14 ± 3.66 | 2.01 ± 0.09 | 10925 / 4216 | 46% / 36% |
| G\|F | 1 | 47.60 ± 33.21 | 35.87 ± 2.61 | 38.19 ± 0.63 | 0.94 ± 0.07 | 1872 / 2167 | 39% / 42% |
| G\|F | 2 | 80.52 ± 33.04 | 50.45 ± 1.41 | 48.40 ± 2.40 | 1.04 ± 0.06 | 2966 / 2588 | 44% / 40% |
| G\|F | 10 | 279.83 ± 14.34 | 183.18 ± 1.64 | 102.01 ± 2.14 | 1.80 ± 0.04 | 11710 / 4628 | 48% / 34% |
| K\|S | 1 | 13.67 ± 0.88 | – | 16.24 ± 0.26 | 0.84 ± 0.06 | 1160 / 1113 | 63% / 51% |
| K\|S | 2 | 28.85 ± 0.88 | – | 19.13 ± 0.55 | 1.51 ± 0.06 | 2365 / 1342 | 61% / 52% |
| K\|S | 10 | 162.88 ± 6.12 | – | 65.29 ± 3.68 | 2.49 ± 0.17 | 12005 / 3438 | 55% / 39% |
| J\|P | 1 | 22.48 ± 0.61 | 34.57 ± 1.70 | 32.35 ± 0.38 | 0.69 ± 0.02 | 1502 / 1908 | 50% / 44% |
| J\|P | 2 | 46.15 ± 0.53 | 54.09 ± 0.90 | 43.76 ± 0.49 | 1.05 ± 0.02 | 2875 / 2412 | 46% / 41% |
| J\|P | 10 | 269.67 ± 4.43 | 229.90 ± 19.34 | 95.49 ± 1.94 | 2.41 ± 0.21 | 13859 / 4788 | 45% / 37% |
| I\|D | 1 | 36.16 ± 3.26 | 56.46 ± 3.17 | 44.48 ± 0.42 | 0.81 ± 0.07 | 2077 / 2561 | 43% / 43% |
| I\|D | 2 | 72.52 ± 4.01 | 78.28 ± 2.63 | 60.41 ± 1.65 | 1.20 ± 0.07 | 3597 / 3156 | 37% / 39% |
| I\|D | 10 | 345.47 ± 12.41 | 280.64 ± 10.04 | 119.22 ± 1.97 | 2.35 ± 0.09 | 15701 / 5732 | 42% / 36% |
| H\|F | 1 | 45.13 ± 1.35 | 62.57 ± 1.77 | 56.25 ± 0.84 | 0.80 ± 0.03 | 2663 / 3127 | 44% / 41% |
| H\|F | 2 | 94.54 ± 0.95 | 77.07 ± 6.34 | 91.48 ± 16.43 | 0.84 ± 0.17 | 4264 / 3686 | 41% / 30% |
| H\|F | 10 | 471.22 ± 12.15 | 245.41 ± 5.68 | 193.92 ± 18.70 | 1.27 ± 0.13 | 16960 / 6406 | 51% / 25% |
| G\|G | 1 | 56.81 ± 1.90 | 61.71 ± 21.75 | 80.66 ± 0.82 | 0.70 ± 0.02 | 3186 / 3553 | 42% / 33% |
| G\|G | 2 | 116.64 ± 2.32 | 85.99 ± 21.56 | 77.19 ± 0.80 | 1.11 ± 0.28 | 4813 / 3915 | 42% / 38% |
| G\|G | 10 | 521.05 ± 23.37 | 240.89 ± 31.00 | 174.62 ± 4.97 | 1.38 ± 0.18 | 17749 / 6739 | 55% / 29% |

### 8.10 Different centers, GCC 15.2, float, 128-point batches

| pair | nprim | Cartesian VRR | Cartesian HRR | PURE | speedup | ops per point, Cartesian / PURE | % of FMA peak, Cartesian / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.19 ± 0.01 | – | 0.19 ± 0.01 | 1.01 ± 0.07 | 9 / 9 | 17% / 18% |
| P\|S | 2 | 0.39 ± 0.03 | – | 0.43 ± 0.01 | 0.91 ± 0.07 | 21 / 37 | 20% / 32% |
| P\|S | 10 | 2.32 ± 0.13 | – | 1.25 ± 0.36 | 1.87 ± 0.55 | 117 / 85 | 19% / 25% |
| D\|S | 1 | 0.26 ± 0.02 | – | 0.43 ± 0.01 | 0.61 ± 0.04 | 41 / 49 | 59% / 43% |
| D\|S | 2 | 0.54 ± 0.05 | – | 0.81 ± 0.03 | 0.66 ± 0.07 | 88 / 89 | 61% / 41% |
| D\|S | 10 | 4.52 ± 0.38 | – | 2.98 ± 0.72 | 1.52 ± 0.39 | 464 / 233 | 38% / 29% |
| P\|P | 1 | 0.29 ± 0.01 | 0.53 ± 0.01 | 0.36 ± 0.01 | 0.78 ± 0.03 | 50 / 50 | 65% / 51% |
| P\|P | 2 | 0.65 ± 0.04 | 0.85 ± 0.04 | 1.16 ± 0.07 | 0.56 ± 0.05 | 103 / 126 | 59% / 40% |
| P\|P | 10 | 5.30 ± 0.39 | 5.89 ± 0.27 | 3.37 ± 1.12 | 1.57 ± 0.53 | 503 / 286 | 35% / 32% |
| F\|S | 1 | 0.56 ± 0.02 | – | 0.81 ± 0.01 | 0.69 ± 0.03 | 100 / 120 | 67% / 55% |
| F\|S | 2 | 1.16 ± 0.05 | – | 1.43 ± 0.02 | 0.81 ± 0.04 | 210 / 177 | 67% / 46% |
| F\|S | 10 | 8.23 ± 0.99 | – | 4.50 ± 0.46 | 1.83 ± 0.29 | 1090 / 465 | 49% / 38% |
| D\|P | 1 | 0.73 ± 0.01 | 0.98 ± 0.01 | 1.00 ± 0.01 | 0.73 ± 0.01 | 136 / 160 | 69% / 59% |
| D\|P | 2 | 1.60 ± 0.05 | 1.65 ± 0.05 | 2.06 ± 0.04 | 0.78 ± 0.03 | 258 / 279 | 60% / 51% |
| D\|P | 10 | 9.65 ± 0.38 | 10.19 ± 0.97 | 7.82 ± 0.61 | 1.23 ± 0.11 | 1234 / 607 | 48% / 29% |
| G\|S | 1 | 1.07 ± 0.03 | – | 1.39 ± 0.02 | 0.77 ± 0.03 | 192 / 229 | 67% / 61% |
| G\|S | 2 | 2.14 ± 0.07 | – | 2.20 ± 0.03 | 0.97 ± 0.04 | 399 / 307 | 69% / 52% |
| G\|S | 10 | 12.27 ± 0.63 | – | 9.16 ± 1.70 | 1.34 ± 0.26 | 2055 / 811 | 62% / 33% |
| F\|P | 1 | 1.45 ± 0.02 | 2.15 ± 0.24 | 2.10 ± 0.04 | 0.69 ± 0.01 | 264 / 324 | 68% / 57% |
| F\|P | 2 | 3.17 ± 0.07 | 3.30 ± 0.18 | 3.40 ± 0.04 | 0.93 ± 0.02 | 499 / 510 | 59% / 56% |
| F\|P | 10 | 17.10 ± 0.53 | 18.45 ± 1.26 | 11.75 ± 0.65 | 1.46 ± 0.09 | 2379 / 1078 | 52% / 34% |
| D\|D | 1 | 1.87 ± 0.04 | 2.32 ± 0.11 | 2.52 ± 0.02 | 0.74 ± 0.02 | 354 / 442 | 70% / 65% |
| D\|D | 2 | 4.05 ± 0.12 | 3.59 ± 0.20 | 3.82 ± 0.02 | 0.94 ± 0.05 | 607 / 583 | 63% / 57% |
| D\|D | 10 | 22.81 ± 0.71 | 19.09 ± 0.80 | 13.29 ± 0.87 | 1.44 ± 0.11 | 2583 / 1191 | 50% / 33% |
| H\|S | 1 | 1.95 ± 0.04 | – | 2.51 ± 0.03 | 0.78 ± 0.02 | 344 / 381 | 66% / 56% |
| H\|S | 2 | 3.99 ± 0.06 | – | 3.34 ± 0.03 | 1.20 ± 0.02 | 709 / 479 | 66% / 53% |
| H\|S | 10 | 21.40 ± 0.69 | – | 13.19 ± 0.72 | 1.62 ± 0.10 | 3629 / 1247 | 63% / 35% |
| G\|P | 1 | 2.67 ± 0.01 | 3.26 ± 0.04 | 3.74 ± 0.13 | 0.71 ± 0.03 | 453 / 561 | 63% / 56% |
| G\|P | 2 | 5.75 ± 0.07 | 5.59 ± 0.07 | 5.54 ± 0.09 | 1.01 ± 0.02 | 858 / 827 | 57% / 56% |
| G\|P | 10 | 32.43 ± 0.46 | 29.24 ± 0.68 | 19.51 ± 2.16 | 1.50 ± 0.17 | 4098 / 1707 | 52% / 33% |
| F\|D | 1 | 3.89 ± 0.11 | 4.24 ± 0.27 | 6.29 ± 0.05 | 0.62 ± 0.02 | 624 / 777 | 60% / 46% |
| F\|D | 2 | 8.19 ± 0.22 | 6.39 ± 0.09 | 7.41 ± 0.23 | 0.86 ± 0.03 | 1062 / 999 | 62% / 50% |
| F\|D | 10 | 40.49 ± 1.08 | 30.94 ± 0.96 | 21.14 ± 1.18 | 1.46 ± 0.09 | 4526 / 1943 | 54% / 34% |
| I\|S | 1 | 3.09 ± 0.07 | – | 4.18 ± 0.11 | 0.74 ± 0.02 | 558 / 576 | 67% / 51% |
| I\|S | 2 | 6.41 ± 0.10 | – | 4.74 ± 0.04 | 1.35 ± 0.02 | 1144 / 708 | 66% / 56% |
| I\|S | 10 | 34.64 ± 1.12 | – | 21.26 ± 0.51 | 1.63 ± 0.07 | 5832 / 1852 | 63% / 32% |
| H\|P | 1 | 4.37 ± 0.03 | 5.55 ± 0.29 | 6.85 ± 0.13 | 0.64 ± 0.01 | 734 / 932 | 62% / 51% |
| H\|P | 2 | 9.32 ± 0.10 | 9.17 ± 0.22 | 9.89 ± 0.16 | 0.93 ± 0.03 | 1397 / 1238 | 57% / 47% |
| H\|P | 10 | 53.36 ± 2.46 | 43.86 ± 1.18 | 25.96 ± 1.30 | 1.69 ± 0.10 | 6701 / 2534 | 57% / 36% |
| G\|D | 1 | 8.01 ± 0.05 | 7.18 ± 0.33 | 11.52 ± 4.08 | 0.62 ± 0.22 | 998 / 1208 | 52% / 39% |
| G\|D | 2 | 15.91 ± 0.12 | 11.05 ± 0.33 | 12.25 ± 0.07 | 0.90 ± 0.03 | 1696 / 1563 | 57% / 47% |
| G\|D | 10 | 94.84 ± 2.78 | 47.92 ± 1.70 | 28.34 ± 0.99 | 1.69 ± 0.08 | 7256 / 2963 | 56% / 39% |
| F\|F | 1 | 10.09 ± 0.13 | 8.99 ± 0.44 | 10.69 ± 0.13 | 0.84 ± 0.04 | 1243 / 1432 | 51% / 50% |
| F\|F | 2 | 20.55 ± 0.39 | 12.84 ± 0.13 | 13.51 ± 0.17 | 0.95 ± 0.02 | 1976 / 1700 | 57% / 47% |
| F\|F | 10 | 109.35 ± 3.97 | 70.08 ± 1.78 | 34.21 ± 0.87 | 2.05 ± 0.07 | 7768 / 3164 | 41% / 34% |
| J\|S | 1 | 4.73 ± 0.07 | – | 6.32 ± 0.13 | 0.75 ± 0.02 | 801 / 822 | 63% / 48% |
| J\|S | 2 | 9.63 ± 0.04 | – | 6.79 ± 0.08 | 1.42 ± 0.02 | 1638 / 1000 | 63% / 55% |
| J\|S | 10 | 54.18 ± 2.43 | – | 27.06 ± 0.48 | 2.00 ± 0.10 | 8334 / 2568 | 57% / 35% |
| I\|P | 1 | 7.76 ± 0.06 | 8.52 ± 0.36 | 9.82 ± 0.11 | 0.79 ± 0.01 | 1081 / 1382 | 52% / 52% |
| I\|P | 2 | 15.60 ± 0.16 | 14.32 ± 0.17 | 13.05 ± 0.20 | 1.10 ± 0.02 | 2060 / 1751 | 54% / 50% |
| I\|P | 10 | 101.73 ± 1.94 | 67.10 ± 1.66 | 32.86 ± 1.70 | 2.04 ± 0.12 | 9892 / 3543 | 55% / 40% |
| H\|D | 1 | 12.04 ± 0.08 | 12.12 ± 0.51 | 14.77 ± 0.23 | 0.81 ± 0.01 | 1475 / 1810 | 46% / 46% |
| H\|D | 2 | 24.49 ± 0.80 | 18.13 ± 0.33 | 17.85 ± 0.19 | 1.02 ± 0.02 | 2525 / 2280 | 52% / 48% |
| H\|D | 10 | 141.77 ± 5.64 | 90.32 ± 1.15 | 41.52 ± 1.27 | 2.18 ± 0.07 | 10925 / 4216 | 45% / 38% |
| G\|F | 1 | 15.75 ± 0.19 | 13.96 ± 0.33 | 17.96 ± 0.15 | 0.78 ± 0.02 | 1872 / 2167 | 50% / 45% |
| G\|F | 2 | 30.94 ± 0.28 | 20.64 ± 0.21 | 22.54 ± 0.11 | 0.92 ± 0.01 | 2966 / 2588 | 53% / 43% |
| G\|F | 10 | 141.47 ± 13.09 | 95.65 ± 1.44 | 47.58 ± 1.51 | 2.01 ± 0.07 | 11710 / 4628 | 46% / 36% |
| K\|S | 1 | 6.72 ± 0.15 | – | 8.99 ± 0.19 | 0.75 ± 0.02 | 1160 / 1113 | 64% / 46% |
| K\|S | 2 | 13.60 ± 0.10 | – | 9.98 ± 0.14 | 1.36 ± 0.02 | 2365 / 1342 | 65% / 50% |
| K\|S | 10 | 76.03 ± 2.75 | – | 36.79 ± 1.54 | 2.07 ± 0.11 | 12005 / 3438 | 59% / 35% |
| J\|P | 1 | 10.27 ± 0.19 | 11.91 ± 0.28 | 16.71 ± 0.21 | 0.61 ± 0.01 | 1502 / 1908 | 54% / 42% |
| J\|P | 2 | 21.71 ± 0.31 | 21.82 ± 0.26 | 21.95 ± 0.84 | 0.99 ± 0.04 | 2875 / 2412 | 49% / 41% |
| J\|P | 10 | 134.52 ± 4.98 | 111.57 ± 5.72 | 47.15 ± 2.19 | 2.37 ± 0.16 | 13859 / 4788 | 46% / 38% |
| I\|D | 1 | 17.27 ± 0.05 | 18.03 ± 0.63 | 21.76 ± 0.46 | 0.79 ± 0.02 | 2077 / 2561 | 45% / 44% |
| I\|D | 2 | 34.61 ± 0.12 | 29.49 ± 0.51 | 28.33 ± 0.44 | 1.04 ± 0.02 | 3597 / 3156 | 45% / 41% |
| I\|D | 10 | 167.18 ± 16.33 | 135.43 ± 3.68 | 56.07 ± 1.14 | 2.42 ± 0.08 | 15701 / 5732 | 43% / 38% |
| H\|F | 1 | 21.77 ± 0.21 | 20.58 ± 0.06 | 25.11 ± 0.85 | 0.82 ± 0.03 | 2663 / 3127 | 48% / 46% |
| H\|F | 2 | 45.93 ± 0.65 | 31.25 ± 1.22 | 40.50 ± 1.24 | 0.77 ± 0.04 | 4264 / 3686 | 51% / 34% |
| H\|F | 10 | 224.56 ± 8.37 | 111.38 ± 7.75 | 84.82 ± 2.21 | 1.31 ± 0.10 | 16960 / 6406 | 57% / 28% |
| G\|G | 1 | 27.36 ± 0.30 | 25.64 ± 0.18 | 39.24 ± 0.17 | 0.65 ± 0.01 | 3186 / 3553 | 46% / 34% |
| G\|G | 2 | 56.82 ± 0.55 | 37.30 ± 0.58 | 35.46 ± 0.56 | 1.05 ± 0.02 | 4813 / 3915 | 48% / 41% |
| G\|G | 10 | 241.08 ± 14.32 | 113.18 ± 7.41 | 77.06 ± 2.91 | 1.47 ± 0.11 | 17749 / 6739 | 58% / 33% |

### 8.11 Different centers, clang 22.1, double, 128-point batches

| pair | nprim | Cartesian VRR | Cartesian HRR | PURE | speedup | ops per point, Cartesian / PURE | % of FMA peak, Cartesian / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.36 ± 0.03 | – | 0.38 ± 0.02 | 0.97 ± 0.11 | 9 / 9 | 18% / 18% |
| P\|S | 2 | 0.74 ± 0.07 | – | 0.93 ± 0.02 | 0.80 ± 0.07 | 21 / 37 | 21% / 30% |
| P\|S | 10 | 8.27 ± 0.28 | – | 4.32 ± 0.14 | 1.92 ± 0.09 | 117 / 85 | 11% / 15% |
| D\|S | 1 | 0.46 ± 0.04 | – | 0.60 ± 0.04 | 0.77 ± 0.08 | 41 / 49 | 66% / 61% |
| D\|S | 2 | 1.01 ± 0.09 | – | 1.62 ± 0.01 | 0.62 ± 0.06 | 88 / 89 | 65% / 41% |
| D\|S | 10 | 13.81 ± 1.46 | – | 10.49 ± 1.17 | 1.32 ± 0.20 | 464 / 233 | 25% / 17% |
| P\|P | 1 | 0.65 ± 0.12 | 0.91 ± 0.01 | 0.68 ± 0.03 | 0.95 ± 0.18 | 50 / 50 | 57% / 54% |
| P\|P | 2 | 1.28 ± 0.09 | 1.59 ± 0.07 | 1.87 ± 0.05 | 0.69 ± 0.05 | 103 / 126 | 60% / 50% |
| P\|P | 10 | 14.95 ± 1.01 | 15.87 ± 0.49 | 13.07 ± 0.66 | 1.14 ± 0.10 | 503 / 286 | 25% / 16% |
| F\|S | 1 | 0.99 ± 0.05 | – | 1.28 ± 0.01 | 0.78 ± 0.04 | 100 / 120 | 75% / 70% |
| F\|S | 2 | 2.03 ± 0.11 | – | 2.20 ± 0.04 | 0.92 ± 0.05 | 210 / 177 | 77% / 60% |
| F\|S | 10 | 17.91 ± 1.51 | – | 15.14 ± 0.77 | 1.18 ± 0.12 | 1090 / 465 | 45% / 23% |
| D\|P | 1 | 1.42 ± 0.09 | 1.88 ± 0.02 | 1.75 ± 0.02 | 0.81 ± 0.05 | 136 / 160 | 71% / 68% |
| D\|P | 2 | 3.18 ± 0.12 | 3.17 ± 0.15 | 3.40 ± 0.06 | 0.93 ± 0.05 | 258 / 279 | 60% / 61% |
| D\|P | 10 | 31.84 ± 2.36 | 21.90 ± 1.57 | 19.86 ± 0.60 | 1.10 ± 0.09 | 1234 / 607 | 42% / 23% |
| G\|S | 1 | 1.91 ± 0.10 | – | 2.42 ± 0.08 | 0.79 ± 0.05 | 192 / 229 | 75% / 71% |
| G\|S | 2 | 3.93 ± 0.20 | – | 3.61 ± 0.07 | 1.09 ± 0.06 | 399 / 307 | 75% / 63% |
| G\|S | 10 | 28.43 ± 5.84 | – | 19.91 ± 2.35 | 1.43 ± 0.34 | 2055 / 811 | 54% / 30% |
| F\|P | 1 | 2.72 ± 0.10 | 3.68 ± 0.11 | 3.33 ± 0.05 | 0.82 ± 0.03 | 264 / 324 | 72% / 72% |
| F\|P | 2 | 6.54 ± 0.40 | 6.03 ± 0.07 | 5.62 ± 0.05 | 1.07 ± 0.02 | 499 / 510 | 62% / 67% |
| F\|P | 10 | 40.75 ± 2.51 | 38.93 ± 8.72 | 29.65 ± 6.34 | 1.31 ± 0.41 | 2379 / 1078 | 45% / 27% |
| D\|D | 1 | 3.75 ± 0.26 | 4.92 ± 0.43 | 4.66 ± 0.32 | 0.81 ± 0.08 | 354 / 442 | 70% / 71% |
| D\|D | 2 | 10.61 ± 0.56 | 7.68 ± 0.50 | 6.28 ± 0.08 | 1.22 ± 0.08 | 607 / 583 | 59% / 69% |
| D\|D | 10 | 49.32 ± 1.51 | 44.06 ± 1.52 | 29.54 ± 4.55 | 1.49 ± 0.24 | 2583 / 1191 | 44% / 30% |
| H\|S | 1 | 3.47 ± 0.15 | – | 3.89 ± 0.03 | 0.89 ± 0.04 | 344 / 381 | 74% / 73% |
| H\|S | 2 | 7.22 ± 0.33 | – | 5.33 ± 0.05 | 1.35 ± 0.06 | 709 / 479 | 73% / 67% |
| H\|S | 10 | 50.27 ± 1.56 | – | 27.22 ± 1.52 | 1.85 ± 0.12 | 3629 / 1247 | 54% / 34% |
| G\|P | 1 | 5.01 ± 0.25 | 7.81 ± 0.31 | 6.81 ± 0.53 | 0.74 ± 0.07 | 453 / 561 | 67% / 61% |
| G\|P | 2 | 12.15 ± 0.56 | 12.24 ± 0.28 | 8.85 ± 0.12 | 1.37 ± 0.07 | 858 / 827 | 53% / 70% |
| G\|P | 10 | 69.54 ± 3.12 | 57.93 ± 1.04 | 34.16 ± 1.79 | 1.70 ± 0.09 | 4098 / 1707 | 53% / 37% |
| F\|D | 1 | 8.38 ± 0.41 | 11.64 ± 0.38 | 12.16 ± 0.52 | 0.69 ± 0.04 | 624 / 777 | 55% / 48% |
| F\|D | 2 | 19.73 ± 0.51 | 16.19 ± 0.48 | 11.51 ± 1.04 | 1.41 ± 0.13 | 1062 / 999 | 49% / 65% |
| F\|D | 10 | 82.61 ± 2.26 | 64.59 ± 2.96 | 39.32 ± 1.71 | 1.64 ± 0.10 | 4526 / 1943 | 52% / 37% |
| I\|S | 1 | 5.76 ± 0.18 | – | 6.37 ± 0.53 | 0.90 ± 0.08 | 558 / 576 | 72% / 67% |
| I\|S | 2 | 11.70 ± 0.19 | – | 7.57 ± 0.15 | 1.55 ± 0.04 | 1144 / 708 | 73% / 70% |
| I\|S | 10 | 73.41 ± 2.37 | – | 34.07 ± 2.10 | 2.15 ± 0.15 | 5832 / 1852 | 59% / 40% |
| H\|P | 1 | 9.77 ± 0.58 | 14.85 ± 0.44 | 14.32 ± 0.70 | 0.68 ± 0.05 | 734 / 932 | 56% / 48% |
| H\|P | 2 | 21.84 ± 1.28 | 21.92 ± 0.69 | 13.37 ± 0.13 | 1.63 ± 0.10 | 1397 / 1238 | 48% / 69% |
| H\|P | 10 | 113.53 ± 4.48 | 90.33 ± 1.84 | 45.13 ± 2.32 | 2.00 ± 0.11 | 6701 / 2534 | 55% / 42% |
| G\|D | 1 | 15.90 ± 0.63 | 21.43 ± 0.44 | 20.28 ± 1.25 | 0.78 ± 0.06 | 998 / 1208 | 47% / 44% |
| G\|D | 2 | 37.06 ± 1.52 | 29.54 ± 1.43 | 18.67 ± 0.40 | 1.58 ± 0.08 | 1696 / 1563 | 43% / 62% |
| G\|D | 10 | 202.99 ± 21.64 | 110.82 ± 4.52 | 55.01 ± 1.44 | 2.01 ± 0.10 | 7256 / 2963 | 49% / 40% |
| F\|F | 1 | 21.52 ± 1.65 | 20.41 ± 0.37 | 26.69 ± 1.38 | 0.76 ± 0.04 | 1243 / 1432 | 45% / 40% |
| F\|F | 2 | 52.14 ± 3.35 | 29.54 ± 0.49 | 21.85 ± 0.33 | 1.35 ± 0.03 | 1976 / 1700 | 50% / 58% |
| F\|F | 10 | 219.29 ± 8.44 | 131.94 ± 5.25 | 64.29 ± 1.11 | 2.05 ± 0.09 | 7768 / 3164 | 44% / 37% |
| J\|S | 1 | 8.57 ± 0.22 | – | 9.79 ± 0.80 | 0.88 ± 0.08 | 801 / 822 | 70% / 62% |
| J\|S | 2 | 17.69 ± 0.30 | – | 10.79 ± 0.25 | 1.64 ± 0.05 | 1638 / 1000 | 69% / 69% |
| J\|S | 10 | 109.42 ± 2.14 | – | 42.92 ± 3.34 | 2.55 ± 0.20 | 8334 / 2568 | 57% / 45% |
| I\|P | 1 | 15.00 ± 0.96 | 23.36 ± 1.56 | 20.25 ± 1.09 | 0.74 ± 0.06 | 1081 / 1382 | 54% / 51% |
| I\|P | 2 | 32.13 ± 0.63 | 33.64 ± 1.45 | 21.11 ± 0.48 | 1.52 ± 0.05 | 2060 / 1751 | 48% / 62% |
| I\|P | 10 | 205.69 ± 13.58 | 132.98 ± 3.30 | 56.91 ± 3.29 | 2.34 ± 0.15 | 9892 / 3543 | 55% / 46% |
| H\|D | 1 | 23.35 ± 1.08 | 36.53 ± 1.37 | 31.75 ± 1.74 | 0.74 ± 0.05 | 1475 / 1810 | 47% / 42% |
| H\|D | 2 | 55.24 ± 0.86 | 46.63 ± 1.22 | 31.51 ± 1.13 | 1.48 ± 0.07 | 2525 / 2280 | 40% / 54% |
| H\|D | 10 | 265.64 ± 14.09 | 170.00 ± 11.39 | 76.08 ± 2.72 | 2.23 ± 0.17 | 10925 / 4216 | 48% / 41% |
| G\|F | 1 | 32.35 ± 3.29 | 34.00 ± 1.72 | 37.82 ± 2.36 | 0.86 ± 0.10 | 1872 / 2167 | 43% / 43% |
| G\|F | 2 | 76.72 ± 3.91 | 48.71 ± 1.58 | 34.47 ± 1.51 | 1.41 ± 0.08 | 2966 / 2588 | 45% / 56% |
| G\|F | 10 | 322.83 ± 10.38 | 181.55 ± 2.64 | 87.68 ± 1.83 | 2.07 ± 0.05 | 11710 / 4628 | 48% / 39% |
| K\|S | 1 | 11.64 ± 0.07 | – | 15.90 ± 0.90 | 0.73 ± 0.04 | 1160 / 1113 | 74% / 52% |
| K\|S | 2 | 25.51 ± 0.30 | – | 15.28 ± 0.30 | 1.67 ± 0.04 | 2365 / 1342 | 69% / 65% |
| K\|S | 10 | 158.41 ± 5.03 | – | 56.62 ± 4.87 | 2.80 ± 0.26 | 12005 / 3438 | 56% / 45% |
| J\|P | 1 | 21.23 ± 1.57 | 34.33 ± 1.23 | 30.47 ± 0.35 | 0.70 ± 0.05 | 1502 / 1908 | 53% / 47% |
| J\|P | 2 | 46.96 ± 1.69 | 51.68 ± 0.41 | 33.66 ± 0.56 | 1.39 ± 0.06 | 2875 / 2412 | 46% / 53% |
| J\|P | 10 | 259.07 ± 9.03 | 226.87 ± 16.40 | 84.67 ± 2.86 | 2.68 ± 0.21 | 13859 / 4788 | 45% / 42% |
| I\|D | 1 | 33.86 ± 1.58 | 52.15 ± 2.44 | 43.07 ± 1.54 | 0.79 ± 0.05 | 2077 / 2561 | 46% / 44% |
| I\|D | 2 | 79.44 ± 4.25 | 77.54 ± 6.07 | 46.01 ± 1.48 | 1.69 ± 0.14 | 3597 / 3156 | 35% / 51% |
| I\|D | 10 | 379.18 ± 13.07 | 259.39 ± 16.19 | 106.80 ± 3.18 | 2.43 ± 0.17 | 15701 / 5732 | 45% / 40% |
| H\|F | 1 | 46.13 ± 3.68 | 48.31 ± 0.69 | 56.24 ± 4.51 | 0.82 ± 0.09 | 2663 / 3127 | 43% / 41% |
| H\|F | 2 | 98.96 ± 5.77 | 69.21 ± 1.28 | 55.03 ± 1.23 | 1.26 ± 0.04 | 4264 / 3686 | 46% / 50% |
| H\|F | 10 | 448.52 ± 18.27 | 223.78 ± 15.87 | 152.86 ± 1.99 | 1.46 ± 0.11 | 16960 / 6406 | 56% / 31% |
| G\|G | 1 | 54.53 ± 5.53 | 45.67 ± 0.47 | 67.98 ± 0.68 | 0.67 ± 0.01 | 3186 / 3553 | 52% / 39% |
| G\|G | 2 | 121.47 ± 10.56 | 69.99 ± 1.22 | 78.95 ± 1.90 | 0.89 ± 0.03 | 4813 / 3915 | 51% / 37% |
| G\|G | 10 | 608.97 ± 18.94 | 254.37 ± 10.26 | 183.55 ± 4.01 | 1.39 ± 0.06 | 17749 / 6739 | 52% / 27% |

### 8.12 Different centers, clang 22.1, float, 128-point batches

| pair | nprim | Cartesian VRR | Cartesian HRR | PURE | speedup | ops per point, Cartesian / PURE | % of FMA peak, Cartesian / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.18 ± 0.01 | – | 0.19 ± 0.01 | 0.96 ± 0.07 | 9 / 9 | 19% / 18% |
| P\|S | 2 | 0.38 ± 0.03 | – | 0.46 ± 0.01 | 0.83 ± 0.07 | 21 / 37 | 20% / 30% |
| P\|S | 10 | 2.37 ± 0.19 | – | 1.29 ± 0.45 | 1.83 ± 0.65 | 117 / 85 | 18% / 24% |
| D\|S | 1 | 0.24 ± 0.01 | – | 0.38 ± 0.01 | 0.63 ± 0.03 | 41 / 49 | 64% / 48% |
| D\|S | 2 | 0.52 ± 0.05 | – | 0.86 ± 0.02 | 0.60 ± 0.06 | 88 / 89 | 64% / 39% |
| D\|S | 10 | 4.32 ± 0.40 | – | 2.61 ± 0.61 | 1.66 ± 0.42 | 464 / 233 | 40% / 33% |
| P\|P | 1 | 0.31 ± 0.02 | 0.55 ± 0.01 | 0.42 ± 0.01 | 0.74 ± 0.05 | 50 / 50 | 60% / 45% |
| P\|P | 2 | 0.68 ± 0.09 | 0.86 ± 0.05 | 1.12 ± 0.01 | 0.61 ± 0.08 | 103 / 126 | 56% / 42% |
| P\|P | 10 | 6.08 ± 0.94 | 5.87 ± 0.39 | 2.90 ± 0.60 | 2.03 ± 0.44 | 503 / 286 | 32% / 37% |
| F\|S | 1 | 0.50 ± 0.01 | – | 0.73 ± 0.01 | 0.68 ± 0.01 | 100 / 120 | 75% / 61% |
| F\|S | 2 | 1.03 ± 0.04 | – | 1.35 ± 0.03 | 0.76 ± 0.03 | 210 / 177 | 76% / 49% |
| F\|S | 10 | 7.12 ± 0.93 | – | 4.12 ± 0.28 | 1.73 ± 0.25 | 1090 / 465 | 57% / 42% |
| D\|P | 1 | 0.70 ± 0.01 | 1.05 ± 0.02 | 0.95 ± 0.01 | 0.73 ± 0.01 | 136 / 160 | 72% / 62% |
| D\|P | 2 | 1.51 ± 0.07 | 1.65 ± 0.02 | 2.27 ± 0.03 | 0.67 ± 0.03 | 258 / 279 | 63% / 46% |
| D\|P | 10 | 10.10 ± 0.40 | 10.29 ± 0.38 | 5.49 ± 0.37 | 1.84 ± 0.14 | 1234 / 607 | 45% / 41% |
| G\|S | 1 | 0.95 ± 0.02 | – | 1.34 ± 0.03 | 0.71 ± 0.02 | 192 / 229 | 75% / 64% |
| G\|S | 2 | 1.95 ± 0.08 | – | 2.07 ± 0.04 | 0.94 ± 0.04 | 399 / 307 | 76% / 55% |
| G\|S | 10 | 11.16 ± 0.88 | – | 9.72 ± 1.33 | 1.15 ± 0.18 | 2055 / 811 | 68% / 31% |
| F\|P | 1 | 1.38 ± 0.04 | 2.01 ± 0.27 | 1.78 ± 0.03 | 0.77 ± 0.03 | 264 / 324 | 71% / 68% |
| F\|P | 2 | 3.09 ± 0.09 | 3.16 ± 0.07 | 3.09 ± 0.02 | 1.00 ± 0.03 | 499 / 510 | 60% / 61% |
| F\|P | 10 | 16.46 ± 0.79 | 16.36 ± 0.50 | 12.26 ± 1.56 | 1.33 ± 0.17 | 2379 / 1078 | 54% / 33% |
| D\|D | 1 | 1.80 ± 0.09 | 2.21 ± 0.12 | 2.35 ± 0.06 | 0.77 ± 0.04 | 354 / 442 | 73% / 70% |
| D\|D | 2 | 4.32 ± 0.15 | 3.54 ± 0.14 | 3.45 ± 0.04 | 1.03 ± 0.04 | 607 / 583 | 64% / 63% |
| D\|D | 10 | 23.69 ± 0.67 | 18.12 ± 0.42 | 14.12 ± 2.47 | 1.28 ± 0.23 | 2583 / 1191 | 53% / 31% |
| H\|S | 1 | 1.76 ± 0.04 | – | 2.19 ± 0.05 | 0.80 ± 0.03 | 344 / 381 | 73% / 65% |
| H\|S | 2 | 3.68 ± 0.13 | – | 3.02 ± 0.02 | 1.22 ± 0.05 | 709 / 479 | 72% / 59% |
| H\|S | 10 | 20.10 ± 0.51 | – | 11.60 ± 1.04 | 1.73 ± 0.16 | 3629 / 1247 | 67% / 40% |
| G\|P | 1 | 2.48 ± 0.06 | 3.43 ± 0.30 | 3.47 ± 0.24 | 0.72 ± 0.05 | 453 / 561 | 68% / 60% |
| G\|P | 2 | 5.57 ± 0.33 | 5.27 ± 0.15 | 4.79 ± 0.07 | 1.10 ± 0.03 | 858 / 827 | 61% / 64% |
| G\|P | 10 | 31.47 ± 0.93 | 27.02 ± 1.47 | 17.29 ± 1.26 | 1.56 ± 0.14 | 4098 / 1707 | 56% / 37% |
| F\|D | 1 | 3.23 ± 0.12 | 4.16 ± 0.13 | 6.42 ± 0.17 | 0.50 ± 0.02 | 624 / 777 | 72% / 45% |
| F\|D | 2 | 8.96 ± 0.58 | 6.46 ± 0.26 | 6.02 ± 0.34 | 1.07 ± 0.08 | 1062 / 999 | 61% / 62% |
| F\|D | 10 | 38.44 ± 0.53 | 28.99 ± 0.36 | 19.61 ± 1.59 | 1.48 ± 0.12 | 4526 / 1943 | 58% / 37% |
| I\|S | 1 | 2.85 ± 0.17 | – | 4.09 ± 0.19 | 0.70 ± 0.05 | 558 / 576 | 73% / 52% |
| I\|S | 2 | 5.70 ± 0.09 | – | 4.19 ± 0.04 | 1.36 ± 0.03 | 1144 / 708 | 75% / 63% |
| I\|S | 10 | 30.30 ± 0.70 | – | 18.56 ± 0.76 | 1.63 ± 0.08 | 5832 / 1852 | 72% / 37% |
| H\|P | 1 | 4.38 ± 0.29 | 5.25 ± 0.26 | 7.14 ± 0.32 | 0.61 ± 0.05 | 734 / 932 | 62% / 49% |
| H\|P | 2 | 9.82 ± 0.51 | 8.71 ± 0.36 | 6.99 ± 0.08 | 1.25 ± 0.05 | 1397 / 1238 | 60% / 66% |
| H\|P | 10 | 50.74 ± 0.87 | 43.18 ± 1.72 | 22.84 ± 1.74 | 1.89 ± 0.16 | 6701 / 2534 | 58% / 41% |
| G\|D | 1 | 8.00 ± 0.20 | 6.78 ± 0.12 | 10.28 ± 0.51 | 0.66 ± 0.03 | 998 / 1208 | 55% / 44% |
| G\|D | 2 | 17.39 ± 0.33 | 10.81 ± 0.38 | 9.04 ± 0.20 | 1.20 ± 0.05 | 1696 / 1563 | 58% / 64% |
| G\|D | 10 | 93.77 ± 3.24 | 46.94 ± 2.23 | 25.92 ± 1.14 | 1.81 ± 0.12 | 7256 / 2963 | 58% / 43% |
| F\|F | 1 | 10.68 ± 0.37 | 10.12 ± 0.14 | 13.04 ± 0.96 | 0.78 ± 0.06 | 1243 / 1432 | 46% / 41% |
| F\|F | 2 | 23.22 ± 1.46 | 14.23 ± 0.24 | 10.69 ± 0.18 | 1.33 ± 0.03 | 1976 / 1700 | 52% / 59% |
| F\|F | 10 | 109.80 ± 4.26 | 72.98 ± 2.73 | 30.19 ± 0.65 | 2.42 ± 0.10 | 7768 / 3164 | 40% / 39% |
| J\|S | 1 | 4.27 ± 0.05 | – | 5.96 ± 0.13 | 0.72 ± 0.02 | 801 / 822 | 70% / 51% |
| J\|S | 2 | 8.64 ± 0.11 | – | 5.64 ± 0.04 | 1.53 ± 0.02 | 1638 / 1000 | 71% / 66% |
| J\|S | 10 | 50.35 ± 1.38 | – | 22.34 ± 1.13 | 2.25 ± 0.13 | 8334 / 2568 | 62% / 43% |
| I\|P | 1 | 6.99 ± 0.45 | 8.20 ± 0.47 | 10.60 ± 0.53 | 0.66 ± 0.05 | 1081 / 1382 | 58% / 49% |
| I\|P | 2 | 15.08 ± 0.94 | 13.37 ± 0.15 | 10.52 ± 0.23 | 1.27 ± 0.03 | 2060 / 1751 | 57% / 62% |
| I\|P | 10 | 97.49 ± 2.47 | 63.01 ± 3.16 | 27.15 ± 0.56 | 2.32 ± 0.13 | 9892 / 3543 | 58% / 49% |
| H\|D | 1 | 11.65 ± 0.50 | 10.94 ± 0.10 | 15.46 ± 0.87 | 0.71 ± 0.04 | 1475 / 1810 | 50% / 44% |
| H\|D | 2 | 27.15 ± 2.09 | 17.24 ± 0.29 | 15.16 ± 0.17 | 1.14 ± 0.02 | 2525 / 2280 | 54% / 56% |
| H\|D | 10 | 123.65 ± 1.69 | 86.67 ± 2.17 | 36.50 ± 1.53 | 2.37 ± 0.12 | 10925 / 4216 | 47% / 43% |
| G\|F | 1 | 15.18 ± 0.57 | 16.00 ± 0.44 | 18.35 ± 1.41 | 0.83 ± 0.07 | 1872 / 2167 | 46% / 44% |
| G\|F | 2 | 38.59 ± 2.08 | 22.81 ± 0.49 | 16.07 ± 0.28 | 1.42 ± 0.04 | 2966 / 2588 | 48% / 60% |
| G\|F | 10 | 147.25 ± 2.18 | 95.00 ± 2.05 | 41.86 ± 1.96 | 2.27 ± 0.12 | 11710 / 4628 | 46% / 41% |
| K\|S | 1 | 5.94 ± 0.07 | – | 8.57 ± 0.63 | 0.69 ± 0.05 | 1160 / 1113 | 73% / 48% |
| K\|S | 2 | 12.35 ± 0.17 | – | 8.17 ± 0.14 | 1.51 ± 0.03 | 2365 / 1342 | 71% / 61% |
| K\|S | 10 | 71.23 ± 1.89 | – | 29.57 ± 1.25 | 2.41 ± 0.12 | 12005 / 3438 | 63% / 43% |
| J\|P | 1 | 9.91 ± 0.12 | 11.49 ± 0.23 | 16.19 ± 0.36 | 0.61 ± 0.02 | 1502 / 1908 | 56% / 44% |
| J\|P | 2 | 20.59 ± 0.15 | 20.31 ± 0.12 | 16.53 ± 0.15 | 1.23 ± 0.01 | 2875 / 2412 | 53% / 54% |
| J\|P | 10 | 128.18 ± 5.12 | 109.36 ± 2.82 | 39.96 ± 0.92 | 2.74 ± 0.09 | 13859 / 4788 | 47% / 45% |
| I\|D | 1 | 15.76 ± 0.54 | 17.87 ± 0.59 | 21.07 ± 1.59 | 0.75 ± 0.06 | 2077 / 2561 | 49% / 45% |
| I\|D | 2 | 39.03 ± 0.31 | 28.93 ± 0.36 | 22.61 ± 1.09 | 1.28 ± 0.06 | 3597 / 3156 | 46% / 52% |
| I\|D | 10 | 168.08 ± 5.02 | 123.68 ± 4.63 | 51.41 ± 1.88 | 2.41 ± 0.13 | 15701 / 5732 | 47% / 41% |
| H\|F | 1 | 20.74 ± 0.48 | 18.24 ± 0.62 | 29.47 ± 0.63 | 0.62 ± 0.02 | 2663 / 3127 | 54% / 39% |
| H\|F | 2 | 43.94 ± 1.22 | 27.51 ± 0.33 | 26.18 ± 0.98 | 1.05 ± 0.04 | 4264 / 3686 | 58% / 52% |
| H\|F | 10 | 206.58 ± 11.53 | 98.63 ± 0.90 | 69.97 ± 2.21 | 1.41 ± 0.05 | 16960 / 6406 | 64% / 34% |
| G\|G | 1 | 26.46 ± 0.55 | 21.19 ± 0.14 | 33.65 ± 0.25 | 0.63 ± 0.01 | 3186 / 3553 | 56% / 39% |
| G\|G | 2 | 58.73 ± 2.07 | 34.11 ± 0.30 | 37.98 ± 0.08 | 0.90 ± 0.01 | 4813 / 3915 | 52% / 38% |
| G\|G | 10 | 280.47 ± 6.34 | 124.44 ± 5.18 | 78.61 ± 3.11 | 1.58 ± 0.09 | 17749 / 6739 | 53% / 32% |

### 8.13 Same center, GCC 15.2, double, 128-point batches

| pair | nprim | Cartesian VRR | Cartesian HRR | PURE | speedup | ops per point, Cartesian / PURE | % of FMA peak, Cartesian / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.33 ± 0.04 | – | 0.33 ± 0.02 | 0.99 ± 0.13 | 6 / 4 | 14% / 9% |
| P\|S | 2 | 0.59 ± 0.01 | – | 0.60 ± 0.00 | 0.99 ± 0.02 | 6 / 6 | 8% / 7% |
| P\|S | 10 | 1.87 ± 0.43 | – | 1.92 ± 0.41 | 0.97 ± 0.30 | 22 / 22 | 9% / 9% |
| D\|S | 1 | 0.49 ± 0.05 | – | 0.37 ± 0.04 | 1.34 ± 0.19 | 16 / 22 | 24% / 45% |
| D\|S | 2 | 0.99 ± 0.03 | – | 0.97 ± 0.03 | 1.02 ± 0.04 | 21 / 28 | 16% / 21% |
| D\|S | 10 | 5.40 ± 0.51 | – | 5.51 ± 0.39 | 0.98 ± 0.12 | 53 / 60 | 7% / 8% |
| P\|P | 1 | 0.63 ± 0.05 | 0.83 ± 0.21 | 0.58 ± 0.06 | 1.08 ± 0.13 | 16 / 18 | 19% / 23% |
| P\|P | 2 | 1.08 ± 0.03 | 1.08 ± 0.03 | 1.07 ± 0.03 | 1.01 ± 0.04 | 21 / 21 | 15% / 15% |
| P\|P | 10 | 5.65 ± 0.50 | 5.41 ± 0.48 | 5.61 ± 0.71 | 0.96 ± 0.15 | 53 / 53 | 7% / 7% |
| F\|S | 1 | 0.77 ± 0.06 | – | 0.52 ± 0.03 | 1.48 ± 0.14 | 37 / 47 | 36% / 67% |
| F\|S | 2 | 1.17 ± 0.04 | – | 1.10 ± 0.05 | 1.07 ± 0.07 | 46 / 54 | 29% / 37% |
| F\|S | 10 | 6.12 ± 0.79 | – | 6.07 ± 0.37 | 1.01 ± 0.14 | 86 / 94 | 10% / 12% |
| D\|P | 1 | 1.07 ± 0.47 | 1.14 ± 0.12 | 0.92 ± 0.09 | 1.16 ± 0.53 | 37 / 67 | 26% / 54% |
| D\|P | 2 | 1.41 ± 0.05 | 1.42 ± 0.08 | 1.38 ± 0.05 | 1.02 ± 0.05 | 46 / 68 | 24% / 37% |
| D\|P | 10 | 6.94 ± 0.74 | 6.37 ± 0.50 | 6.35 ± 0.39 | 1.00 ± 0.10 | 86 / 108 | 10% / 13% |
| G\|S | 1 | 1.09 ± 0.27 | – | 0.91 ± 0.07 | 1.19 ± 0.31 | 70 / 78 | 48% / 64% |
| G\|S | 2 | 1.88 ± 0.12 | – | 1.81 ± 0.07 | 1.04 ± 0.07 | 90 / 93 | 36% / 38% |
| G\|S | 10 | 11.88 ± 0.32 | – | 11.64 ± 0.50 | 1.02 ± 0.05 | 162 / 165 | 10% / 11% |
| F\|P | 1 | 1.52 ± 0.12 | 1.65 ± 0.06 | 1.76 ± 0.09 | 0.86 ± 0.08 | 70 / 141 | 34% / 60% |
| F\|P | 2 | 2.37 ± 0.05 | 2.36 ± 0.04 | 2.50 ± 0.05 | 0.95 ± 0.02 | 90 / 145 | 28% / 43% |
| F\|P | 10 | 12.99 ± 0.85 | 12.50 ± 0.81 | 13.04 ± 0.62 | 0.96 ± 0.08 | 162 / 217 | 10% / 12% |
| D\|D | 1 | 1.86 ± 0.19 | 2.04 ± 0.13 | 1.79 ± 0.07 | 1.04 ± 0.11 | 70 / 143 | 28% / 59% |
| D\|D | 2 | 2.92 ± 0.16 | 2.85 ± 0.07 | 2.78 ± 0.05 | 1.03 ± 0.03 | 90 / 153 | 24% / 41% |
| D\|D | 10 | 12.91 ± 1.15 | 12.76 ± 0.86 | 13.10 ± 0.53 | 0.97 ± 0.08 | 162 / 225 | 9% / 13% |
| H\|S | 1 | 1.49 ± 0.19 | – | 1.28 ± 0.01 | 1.17 ± 0.15 | 136 / 119 | 68% / 69% |
| H\|S | 2 | 2.55 ± 0.04 | – | 2.39 ± 0.05 | 1.06 ± 0.03 | 148 / 135 | 43% / 42% |
| H\|S | 10 | 12.45 ± 0.63 | – | 12.75 ± 0.57 | 0.98 ± 0.07 | 228 / 215 | 14% / 13% |
| G\|P | 1 | 3.44 ± 0.55 | 3.42 ± 0.11 | 2.64 ± 0.10 | 1.30 ± 0.06 | 136 / 210 | 30% / 59% |
| G\|P | 2 | 4.37 ± 0.12 | 4.31 ± 0.12 | 4.04 ± 0.48 | 1.07 ± 0.13 | 148 / 224 | 26% / 41% |
| G\|P | 10 | 14.59 ± 0.76 | 14.55 ± 0.53 | 15.04 ± 0.72 | 0.97 ± 0.06 | 228 / 304 | 12% / 15% |
| F\|D | 1 | 8.10 ± 0.34 | 8.18 ± 0.19 | 5.34 ± 0.08 | 1.52 ± 0.07 | 136 / 280 | 12% / 39% |
| F\|D | 2 | 8.81 ± 0.14 | 8.77 ± 0.12 | 6.69 ± 0.17 | 1.31 ± 0.04 | 148 / 289 | 13% / 32% |
| F\|D | 10 | 18.71 ± 1.16 | 18.63 ± 0.58 | 16.49 ± 0.39 | 1.13 ± 0.04 | 228 / 369 | 9% / 17% |
| I\|S | 1 | 2.76 ± 0.18 | – | 1.80 ± 0.02 | 1.54 ± 0.10 | 274 / 166 | 74% / 69% |
| I\|S | 2 | 3.90 ± 0.16 | – | 3.40 ± 0.05 | 1.15 ± 0.05 | 239 / 194 | 46% / 43% |
| I\|S | 10 | 18.65 ± 0.94 | – | 18.13 ± 0.73 | 1.03 ± 0.07 | 367 / 322 | 15% / 13% |
| H\|P | 1 | 9.44 ± 0.58 | 8.80 ± 0.49 | 3.62 ± 0.08 | 2.43 ± 0.15 | 274 / 285 | 23% / 59% |
| H\|P | 2 | 9.65 ± 0.28 | 9.48 ± 0.26 | 5.44 ± 0.24 | 1.74 ± 0.09 | 239 / 312 | 19% / 43% |
| H\|P | 10 | 24.71 ± 1.27 | 24.21 ± 0.81 | 22.03 ± 0.62 | 1.10 ± 0.05 | 367 / 440 | 11% / 15% |
| G\|D | 1 | 18.23 ± 0.85 | 17.01 ± 0.59 | 7.90 ± 0.11 | 2.15 ± 0.08 | 274 / 404 | 12% / 38% |
| G\|D | 2 | 17.67 ± 0.47 | 17.62 ± 0.32 | 9.36 ± 0.15 | 1.88 ± 0.05 | 239 / 428 | 10% / 34% |
| G\|D | 10 | 32.29 ± 1.31 | 31.79 ± 1.09 | 25.85 ± 0.63 | 1.23 ± 0.05 | 367 / 556 | 9% / 16% |
| F\|F | 1 | 22.07 ± 1.65 | 20.88 ± 0.37 | 7.30 ± 0.31 | 2.86 ± 0.13 | 274 / 347 | 10% / 35% |
| F\|F | 2 | 21.74 ± 0.30 | 21.48 ± 0.34 | 8.39 ± 0.10 | 2.56 ± 0.05 | 239 / 369 | 8% / 33% |
| F\|F | 10 | 36.38 ± 1.26 | 35.98 ± 1.10 | 24.65 ± 0.70 | 1.46 ± 0.06 | 367 / 497 | 8% / 15% |
| J\|S | 1 | 5.05 ± 0.20 | – | 2.42 ± 0.01 | 2.08 ± 0.08 | 459 / 223 | 68% / 69% |
| J\|S | 2 | 6.65 ± 0.24 | – | 4.16 ± 0.23 | 1.60 ± 0.11 | 350 / 252 | 39% / 45% |
| J\|S | 10 | 21.32 ± 1.01 | – | 19.59 ± 0.94 | 1.09 ± 0.07 | 486 / 388 | 17% / 15% |
| I\|P | 1 | 15.90 ± 0.72 | 12.33 ± 0.59 | 5.27 ± 0.13 | 2.34 ± 0.13 | 459 / 366 | 28% / 52% |
| I\|P | 2 | 13.08 ± 0.36 | 13.22 ± 0.61 | 7.44 ± 0.39 | 1.76 ± 0.10 | 350 / 393 | 20% / 39% |
| I\|P | 10 | 28.65 ± 0.96 | 28.18 ± 1.50 | 24.88 ± 0.31 | 1.13 ± 0.06 | 486 / 529 | 13% / 16% |
| H\|D | 1 | 31.57 ± 1.60 | 25.84 ± 0.80 | 12.62 ± 0.03 | 2.05 ± 0.06 | 459 / 532 | 13% / 31% |
| H\|D | 2 | 26.49 ± 0.25 | 26.45 ± 0.48 | 14.00 ± 0.25 | 1.89 ± 0.05 | 350 / 550 | 10% / 29% |
| H\|D | 10 | 42.92 ± 2.40 | 41.59 ± 0.97 | 30.42 ± 0.63 | 1.37 ± 0.04 | 486 / 686 | 9% / 17% |
| G\|F | 1 | 39.66 ± 1.78 | 36.85 ± 1.17 | 16.27 ± 0.52 | 2.26 ± 0.10 | 459 / 644 | 9% / 29% |
| G\|F | 2 | 37.62 ± 0.98 | 37.54 ± 0.84 | 16.85 ± 0.20 | 2.23 ± 0.06 | 350 / 652 | 7% / 29% |
| G\|F | 10 | 52.21 ± 1.33 | 51.73 ± 1.12 | 32.60 ± 0.74 | 1.59 ± 0.05 | 486 / 788 | 7% / 18% |
| K\|S | 1 | 7.21 ± 0.26 | – | 3.14 ± 0.04 | 2.30 ± 0.09 | 699 / 286 | 72% / 68% |
| K\|S | 2 | 11.04 ± 0.24 | – | 5.61 ± 0.22 | 1.97 ± 0.09 | 510 / 331 | 34% / 44% |
| K\|S | 10 | 28.20 ± 2.29 | – | 24.13 ± 1.81 | 1.17 ± 0.13 | 710 / 531 | 19% / 16% |
| J\|P | 1 | 26.84 ± 1.23 | 17.02 ± 0.33 | 7.21 ± 0.09 | 2.36 ± 0.05 | 805 / 452 | 35% / 47% |
| J\|P | 2 | 18.49 ± 0.21 | 18.31 ± 0.29 | 10.20 ± 0.17 | 1.80 ± 0.04 | 510 / 496 | 21% / 36% |
| J\|P | 10 | 37.03 ± 1.89 | 37.00 ± 2.13 | 30.63 ± 1.31 | 1.21 ± 0.09 | 710 / 696 | 14% / 17% |
| I\|D | 1 | 46.14 ± 1.46 | 37.63 ± 1.78 | 17.80 ± 0.23 | 2.11 ± 0.10 | 805 / 673 | 16% / 28% |
| I\|D | 2 | 38.09 ± 0.55 | 37.99 ± 0.35 | 20.37 ± 0.16 | 1.86 ± 0.02 | 510 / 710 | 10% / 26% |
| I\|D | 10 | 56.33 ± 2.38 | 56.47 ± 2.15 | 42.65 ± 0.98 | 1.32 ± 0.06 | 710 / 910 | 9% / 16% |
| H\|F | 1 | 59.81 ± 1.64 | 51.62 ± 1.71 | 23.10 ± 0.20 | 2.24 ± 0.08 | 805 / 812 | 12% / 26% |
| H\|F | 2 | 52.41 ± 0.52 | 52.64 ± 0.69 | 24.40 ± 0.38 | 2.15 ± 0.04 | 510 / 847 | 7% / 26% |
| H\|F | 10 | 70.87 ± 2.16 | 71.24 ± 1.95 | 43.26 ± 0.85 | 1.64 ± 0.06 | 710 / 1047 | 7% / 18% |
| G\|G | 1 | 66.62 ± 1.11 | 55.35 ± 1.32 | 23.12 ± 0.34 | 2.39 ± 0.07 | 805 / 674 | 11% / 22% |
| G\|G | 2 | 57.19 ± 1.28 | 57.37 ± 1.58 | 23.13 ± 0.09 | 2.47 ± 0.06 | 510 / 701 | 7% / 23% |
| G\|G | 10 | 76.05 ± 2.90 | 76.87 ± 1.95 | 42.08 ± 1.37 | 1.81 ± 0.09 | 710 / 901 | 7% / 16% |

### 8.14 Same center, GCC 15.2, float, 128-point batches

| pair | nprim | Cartesian VRR | Cartesian HRR | PURE | speedup | ops per point, Cartesian / PURE | % of FMA peak, Cartesian / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.16 ± 0.00 | – | 0.17 ± 0.00 | 0.96 ± 0.03 | 6 / 4 | 14% / 9% |
| P\|S | 2 | 0.29 ± 0.00 | – | 0.29 ± 0.00 | 1.01 ± 0.02 | 6 / 6 | 8% / 8% |
| P\|S | 10 | 0.67 ± 0.16 | – | 0.72 ± 0.08 | 0.93 ± 0.24 | 22 / 22 | 12% / 11% |
| D\|S | 1 | 0.25 ± 0.02 | – | 0.20 ± 0.01 | 1.24 ± 0.10 | 16 / 22 | 24% / 40% |
| D\|S | 2 | 0.48 ± 0.02 | – | 0.48 ± 0.03 | 1.00 ± 0.07 | 21 / 28 | 16% / 22% |
| D\|S | 10 | 1.97 ± 0.58 | – | 2.23 ± 0.34 | 0.88 ± 0.29 | 53 / 60 | 10% / 10% |
| P\|P | 1 | 0.27 ± 0.01 | 0.38 ± 0.02 | 0.30 ± 0.01 | 0.88 ± 0.03 | 16 / 18 | 22% / 22% |
| P\|P | 2 | 0.54 ± 0.04 | 0.53 ± 0.03 | 0.54 ± 0.03 | 0.99 ± 0.08 | 21 / 21 | 15% / 15% |
| P\|P | 10 | 2.39 ± 0.35 | 2.12 ± 0.46 | 2.29 ± 0.51 | 0.93 ± 0.29 | 53 / 53 | 9% / 9% |
| F\|S | 1 | 0.35 ± 0.02 | – | 0.30 ± 0.01 | 1.20 ± 0.07 | 37 / 47 | 39% / 59% |
| F\|S | 2 | 0.71 ± 0.01 | – | 0.37 ± 0.02 | 1.94 ± 0.10 | 46 / 54 | 24% / 55% |
| F\|S | 10 | 3.17 ± 0.20 | – | 1.14 ± 0.36 | 2.79 ± 0.90 | 86 / 94 | 10% / 31% |
| D\|P | 1 | 0.46 ± 0.08 | 0.63 ± 0.02 | 0.47 ± 0.03 | 0.97 ± 0.19 | 37 / 67 | 30% / 53% |
| D\|P | 2 | 0.70 ± 0.03 | 0.69 ± 0.04 | 0.70 ± 0.03 | 0.99 ± 0.07 | 46 / 68 | 25% / 36% |
| D\|P | 10 | 3.00 ± 0.37 | 2.80 ± 0.42 | 3.01 ± 0.48 | 0.93 ± 0.20 | 86 / 108 | 11% / 13% |
| G\|S | 1 | 0.47 ± 0.06 | – | 0.43 ± 0.00 | 1.10 ± 0.13 | 70 / 78 | 55% / 68% |
| G\|S | 2 | 0.89 ± 0.05 | – | 0.77 ± 0.04 | 1.15 ± 0.09 | 90 / 93 | 38% / 45% |
| G\|S | 10 | 4.34 ± 0.37 | – | 4.08 ± 0.44 | 1.06 ± 0.15 | 162 / 165 | 14% / 15% |
| F\|P | 1 | 0.73 ± 0.04 | 0.84 ± 0.04 | 0.94 ± 0.05 | 0.78 ± 0.06 | 70 / 141 | 36% / 56% |
| F\|P | 2 | 1.11 ± 0.02 | 1.09 ± 0.04 | 1.28 ± 0.05 | 0.85 ± 0.04 | 90 / 145 | 31% / 42% |
| F\|P | 10 | 4.76 ± 0.44 | 4.52 ± 0.32 | 4.51 ± 0.51 | 1.00 ± 0.13 | 162 / 217 | 13% / 18% |
| D\|D | 1 | 0.79 ± 0.06 | 0.94 ± 0.03 | 0.96 ± 0.04 | 0.82 ± 0.08 | 70 / 143 | 33% / 55% |
| D\|D | 2 | 1.25 ± 0.02 | 1.20 ± 0.03 | 1.31 ± 0.03 | 0.92 ± 0.03 | 90 / 153 | 28% / 43% |
| D\|D | 10 | 4.71 ± 0.46 | 4.53 ± 0.32 | 4.68 ± 0.35 | 0.97 ± 0.10 | 162 / 225 | 13% / 18% |
| H\|S | 1 | 0.75 ± 0.05 | – | 0.64 ± 0.00 | 1.18 ± 0.07 | 136 / 119 | 68% / 70% |
| H\|S | 2 | 1.17 ± 0.04 | – | 1.14 ± 0.03 | 1.03 ± 0.04 | 148 / 135 | 47% / 44% |
| H\|S | 10 | 4.86 ± 0.17 | – | 4.83 ± 0.47 | 1.01 ± 0.10 | 228 / 215 | 17% / 17% |
| G\|P | 1 | 1.24 ± 0.16 | 1.38 ± 0.20 | 1.41 ± 0.02 | 0.88 ± 0.11 | 136 / 210 | 41% / 55% |
| G\|P | 2 | 1.52 ± 0.04 | 1.49 ± 0.04 | 1.83 ± 0.02 | 0.81 ± 0.03 | 148 / 224 | 37% / 45% |
| G\|P | 10 | 5.35 ± 0.39 | 5.28 ± 0.38 | 5.80 ± 0.62 | 0.91 ± 0.12 | 228 / 304 | 16% / 19% |
| F\|D | 1 | 1.51 ± 0.08 | 1.56 ± 0.09 | 2.92 ± 0.13 | 0.52 ± 0.03 | 136 / 280 | 33% / 36% |
| F\|D | 2 | 1.87 ± 0.10 | 1.85 ± 0.13 | 3.18 ± 0.04 | 0.58 ± 0.04 | 148 / 289 | 30% / 34% |
| F\|D | 10 | 6.42 ± 0.37 | 6.34 ± 0.33 | 7.00 ± 0.43 | 0.91 ± 0.07 | 228 / 369 | 13% / 20% |
| I\|S | 1 | 1.36 ± 0.05 | – | 0.89 ± 0.01 | 1.52 ± 0.06 | 274 / 166 | 75% / 69% |
| I\|S | 2 | 1.94 ± 0.06 | – | 1.58 ± 0.04 | 1.23 ± 0.05 | 239 / 194 | 46% / 46% |
| I\|S | 10 | 8.49 ± 0.52 | – | 7.91 ± 0.37 | 1.07 ± 0.08 | 367 / 322 | 16% / 15% |
| H\|P | 1 | 2.19 ± 0.08 | 1.99 ± 0.02 | 1.98 ± 0.04 | 1.01 ± 0.02 | 274 / 285 | 51% / 54% |
| H\|P | 2 | 2.51 ± 0.04 | 2.49 ± 0.04 | 2.69 ± 0.05 | 0.92 ± 0.02 | 239 / 312 | 36% / 43% |
| H\|P | 10 | 10.03 ± 0.27 | 9.98 ± 0.44 | 9.79 ± 0.55 | 1.02 ± 0.07 | 367 / 440 | 14% / 17% |
| G\|D | 1 | 3.11 ± 0.06 | 3.01 ± 0.27 | 3.76 ± 0.06 | 0.80 ± 0.07 | 274 / 404 | 34% / 40% |
| G\|D | 2 | 3.56 ± 0.04 | 3.52 ± 0.03 | 4.27 ± 0.05 | 0.83 ± 0.01 | 239 / 428 | 25% / 37% |
| G\|D | 10 | 11.15 ± 0.40 | 11.08 ± 0.46 | 12.47 ± 0.94 | 0.89 ± 0.08 | 367 / 556 | 12% / 17% |
| F\|F | 1 | 3.57 ± 0.10 | 3.47 ± 0.10 | 2.96 ± 0.03 | 1.17 ± 0.04 | 274 / 347 | 29% / 44% |
| F\|F | 2 | 4.10 ± 0.06 | 4.05 ± 0.06 | 3.51 ± 0.32 | 1.15 ± 0.11 | 239 / 369 | 22% / 39% |
| F\|F | 10 | 12.03 ± 0.47 | 11.47 ± 0.78 | 10.64 ± 0.80 | 1.08 ± 0.11 | 367 / 497 | 12% / 17% |
| J\|S | 1 | 2.36 ± 0.07 | – | 1.28 ± 0.01 | 1.84 ± 0.06 | 459 / 223 | 72% / 65% |
| J\|S | 2 | 3.42 ± 0.13 | – | 1.92 ± 0.06 | 1.78 ± 0.09 | 350 / 252 | 38% / 49% |
| J\|S | 10 | 10.18 ± 0.41 | – | 8.94 ± 0.38 | 1.14 ± 0.07 | 486 / 388 | 18% / 16% |
| I\|P | 1 | 3.65 ± 0.06 | 3.23 ± 0.04 | 2.65 ± 0.04 | 1.22 ± 0.03 | 459 / 366 | 53% / 51% |
| I\|P | 2 | 3.97 ± 0.17 | 3.88 ± 0.14 | 3.38 ± 0.08 | 1.15 ± 0.05 | 350 / 393 | 34% / 43% |
| I\|P | 10 | 12.26 ± 0.54 | 12.04 ± 0.76 | 11.05 ± 0.48 | 1.09 ± 0.08 | 486 / 529 | 15% / 18% |
| H\|D | 1 | 5.98 ± 0.06 | 5.28 ± 0.22 | 4.91 ± 0.07 | 1.08 ± 0.05 | 459 / 532 | 32% / 40% |
| H\|D | 2 | 5.63 ± 0.05 | 5.71 ± 0.22 | 5.67 ± 0.16 | 0.99 ± 0.03 | 350 / 550 | 23% / 36% |
| H\|D | 10 | 14.40 ± 0.36 | 14.23 ± 0.64 | 14.01 ± 0.46 | 1.02 ± 0.06 | 486 / 686 | 13% / 18% |
| G\|F | 1 | 6.93 ± 0.06 | 6.38 ± 0.05 | 6.17 ± 0.15 | 1.03 ± 0.03 | 459 / 644 | 27% / 39% |
| G\|F | 2 | 6.78 ± 0.16 | 6.78 ± 0.09 | 6.82 ± 0.12 | 0.99 ± 0.02 | 350 / 652 | 19% / 36% |
| G\|F | 10 | 14.88 ± 0.56 | 15.03 ± 0.20 | 15.23 ± 0.47 | 0.98 ± 0.05 | 486 / 788 | 12% / 19% |
| K\|S | 1 | 3.58 ± 0.03 | – | 1.60 ± 0.01 | 2.23 ± 0.03 | 699 / 286 | 73% / 66% |
| K\|S | 2 | 4.87 ± 0.12 | – | 2.51 ± 0.06 | 1.94 ± 0.06 | 510 / 331 | 39% / 49% |
| K\|S | 10 | 12.13 ± 0.66 | – | 12.29 ± 0.54 | 0.99 ± 0.07 | 710 / 531 | 22% / 16% |
| J\|P | 1 | 6.93 ± 0.16 | 6.27 ± 0.12 | 3.42 ± 0.10 | 1.83 ± 0.06 | 805 / 452 | 48% / 49% |
| J\|P | 2 | 6.49 ± 0.07 | 6.53 ± 0.09 | 4.46 ± 0.04 | 1.46 ± 0.02 | 510 / 496 | 29% / 41% |
| J\|P | 10 | 14.28 ± 0.48 | 14.55 ± 0.39 | 15.38 ± 0.57 | 0.93 ± 0.05 | 710 / 696 | 18% / 17% |
| I\|D | 1 | 10.07 ± 0.17 | 7.78 ± 0.32 | 6.87 ± 0.08 | 1.13 ± 0.05 | 805 / 673 | 38% / 36% |
| I\|D | 2 | 8.29 ± 0.10 | 8.26 ± 0.12 | 7.87 ± 0.17 | 1.05 ± 0.03 | 510 / 710 | 23% / 34% |
| I\|D | 10 | 16.13 ± 0.46 | 16.28 ± 0.30 | 23.65 ± 2.46 | 0.68 ± 0.07 | 710 / 910 | 16% / 14% |
| H\|F | 1 | 11.99 ± 0.05 | 9.87 ± 0.10 | 8.69 ± 0.16 | 1.14 ± 0.02 | 805 / 812 | 30% / 35% |
| H\|F | 2 | 10.45 ± 0.26 | 10.64 ± 0.53 | 9.63 ± 0.13 | 1.09 ± 0.03 | 510 / 847 | 18% / 33% |
| H\|F | 10 | 18.44 ± 0.41 | 18.53 ± 0.32 | 21.10 ± 0.43 | 0.87 ± 0.03 | 710 / 1047 | 14% / 18% |
| G\|G | 1 | 12.55 ± 0.09 | 10.87 ± 0.72 | 7.31 ± 0.28 | 1.49 ± 0.11 | 805 / 674 | 28% / 34% |
| G\|G | 2 | 11.24 ± 0.13 | 11.37 ± 0.34 | 7.72 ± 0.30 | 1.46 ± 0.06 | 510 / 701 | 17% / 34% |
| G\|G | 10 | 18.91 ± 0.61 | 18.89 ± 0.39 | 18.52 ± 0.68 | 1.02 ± 0.04 | 710 / 901 | 14% / 18% |

### 8.15 Same center, clang 22.1, double, 128-point batches

| pair | nprim | Cartesian VRR | Cartesian HRR | PURE | speedup | ops per point, Cartesian / PURE | % of FMA peak, Cartesian / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.35 ± 0.01 | – | 0.33 ± 0.00 | 1.05 ± 0.03 | 6 / 4 | 13% / 9% |
| P\|S | 2 | 0.52 ± 0.01 | – | 0.53 ± 0.01 | 0.99 ± 0.03 | 6 / 6 | 9% / 8% |
| P\|S | 10 | 1.68 ± 0.30 | – | 1.70 ± 0.24 | 0.99 ± 0.22 | 22 / 22 | 10% / 10% |
| D\|S | 1 | 0.52 ± 0.05 | – | 0.40 ± 0.03 | 1.30 ± 0.15 | 16 / 22 | 23% / 41% |
| D\|S | 2 | 0.95 ± 0.05 | – | 0.95 ± 0.04 | 0.99 ± 0.06 | 21 / 28 | 17% / 22% |
| D\|S | 10 | 4.99 ± 0.45 | – | 5.14 ± 0.30 | 0.97 ± 0.10 | 53 / 60 | 8% / 9% |
| P\|P | 1 | 0.62 ± 0.03 | 0.73 ± 0.03 | 0.62 ± 0.05 | 1.00 ± 0.09 | 16 / 18 | 19% / 22% |
| P\|P | 2 | 1.10 ± 0.03 | 1.02 ± 0.03 | 1.09 ± 0.02 | 0.94 ± 0.03 | 21 / 21 | 15% / 14% |
| P\|P | 10 | 5.39 ± 0.47 | 5.05 ± 0.41 | 5.27 ± 0.38 | 0.96 ± 0.10 | 53 / 53 | 8% / 7% |
| F\|S | 1 | 0.87 ± 0.04 | – | 0.44 ± 0.02 | 1.97 ± 0.13 | 37 / 47 | 32% / 79% |
| F\|S | 2 | 1.19 ± 0.06 | – | 1.04 ± 0.07 | 1.15 ± 0.10 | 46 / 54 | 29% / 39% |
| F\|S | 10 | 5.73 ± 0.44 | – | 5.52 ± 0.66 | 1.04 ± 0.15 | 86 / 94 | 11% / 13% |
| D\|P | 1 | 0.90 ± 0.06 | 1.11 ± 0.11 | 0.86 ± 0.06 | 1.04 ± 0.10 | 37 / 67 | 31% / 58% |
| D\|P | 2 | 1.43 ± 0.08 | 1.44 ± 0.05 | 1.37 ± 0.06 | 1.04 ± 0.07 | 46 / 68 | 24% / 37% |
| D\|P | 10 | 6.20 ± 0.66 | 6.27 ± 0.52 | 6.09 ± 0.55 | 1.02 ± 0.14 | 86 / 108 | 10% / 13% |
| G\|S | 1 | 0.83 ± 0.11 | – | 0.75 ± 0.01 | 1.10 ± 0.14 | 70 / 78 | 63% / 77% |
| G\|S | 2 | 1.84 ± 0.05 | – | 1.66 ± 0.05 | 1.11 ± 0.04 | 90 / 93 | 36% / 42% |
| G\|S | 10 | 10.63 ± 0.50 | – | 9.48 ± 0.32 | 1.12 ± 0.07 | 162 / 165 | 11% / 13% |
| F\|P | 1 | 1.44 ± 0.04 | 1.73 ± 0.06 | 1.59 ± 0.06 | 0.91 ± 0.05 | 70 / 141 | 36% / 66% |
| F\|P | 2 | 2.52 ± 0.09 | 2.53 ± 0.06 | 2.41 ± 0.07 | 1.05 ± 0.05 | 90 / 145 | 27% / 45% |
| F\|P | 10 | 11.58 ± 0.68 | 11.34 ± 0.56 | 11.23 ± 0.36 | 1.01 ± 0.06 | 162 / 217 | 11% / 14% |
| D\|D | 1 | 1.98 ± 0.25 | 2.42 ± 0.59 | 1.87 ± 0.23 | 1.06 ± 0.19 | 70 / 143 | 26% / 57% |
| D\|D | 2 | 2.96 ± 0.09 | 2.96 ± 0.10 | 2.53 ± 0.03 | 1.17 ± 0.04 | 90 / 153 | 23% / 45% |
| D\|D | 10 | 12.35 ± 0.98 | 12.01 ± 0.56 | 11.60 ± 0.47 | 1.04 ± 0.06 | 162 / 225 | 10% / 14% |
| H\|S | 1 | 1.36 ± 0.12 | – | 1.19 ± 0.01 | 1.14 ± 0.10 | 136 / 119 | 75% / 75% |
| H\|S | 2 | 2.40 ± 0.16 | – | 2.07 ± 0.10 | 1.16 ± 0.10 | 148 / 135 | 46% / 48% |
| H\|S | 10 | 10.28 ± 0.42 | – | 10.00 ± 0.48 | 1.03 ± 0.07 | 228 / 215 | 16% / 16% |
| G\|P | 1 | 3.57 ± 0.52 | 3.48 ± 0.14 | 2.20 ± 0.06 | 1.58 ± 0.08 | 136 / 210 | 29% / 71% |
| G\|P | 2 | 4.33 ± 0.17 | 4.48 ± 0.23 | 3.20 ± 0.05 | 1.35 ± 0.06 | 148 / 224 | 25% / 52% |
| G\|P | 10 | 12.75 ± 0.87 | 12.32 ± 0.30 | 11.67 ± 0.32 | 1.06 ± 0.04 | 228 / 304 | 14% / 19% |
| F\|D | 1 | 8.13 ± 0.31 | 8.49 ± 0.14 | 2.99 ± 0.06 | 2.72 ± 0.12 | 136 / 280 | 12% / 70% |
| F\|D | 2 | 8.91 ± 0.17 | 8.90 ± 0.09 | 3.89 ± 0.07 | 2.29 ± 0.05 | 148 / 289 | 12% / 55% |
| F\|D | 10 | 17.51 ± 0.72 | 17.24 ± 0.59 | 12.98 ± 0.80 | 1.33 ± 0.09 | 228 / 369 | 10% / 21% |
| I\|S | 1 | 3.27 ± 0.28 | – | 1.77 ± 0.01 | 1.85 ± 0.16 | 274 / 166 | 62% / 70% |
| I\|S | 2 | 3.83 ± 0.15 | – | 3.33 ± 0.16 | 1.15 ± 0.07 | 239 / 194 | 46% / 43% |
| I\|S | 10 | 18.77 ± 0.94 | – | 18.74 ± 0.71 | 1.00 ± 0.06 | 367 / 322 | 15% / 13% |
| H\|P | 1 | 9.62 ± 0.66 | 9.81 ± 0.74 | 3.15 ± 0.16 | 3.06 ± 0.26 | 274 / 285 | 21% / 67% |
| H\|P | 2 | 10.32 ± 0.40 | 10.36 ± 0.25 | 4.78 ± 0.09 | 2.16 ± 0.09 | 239 / 312 | 17% / 49% |
| H\|P | 10 | 24.93 ± 0.82 | 24.54 ± 0.36 | 20.45 ± 0.91 | 1.20 ± 0.06 | 367 / 440 | 11% / 16% |
| G\|D | 1 | 18.65 ± 0.74 | 18.04 ± 0.34 | 4.98 ± 0.13 | 3.62 ± 0.12 | 274 / 404 | 11% / 60% |
| G\|D | 2 | 19.33 ± 0.51 | 19.09 ± 0.22 | 6.74 ± 0.29 | 2.83 ± 0.13 | 239 / 428 | 9% / 47% |
| G\|D | 10 | 33.39 ± 1.12 | 33.26 ± 1.41 | 22.83 ± 1.24 | 1.46 ± 0.10 | 367 / 556 | 8% / 18% |
| F\|F | 1 | 22.64 ± 0.93 | 22.16 ± 0.38 | 5.68 ± 0.56 | 3.90 ± 0.39 | 274 / 347 | 9% / 45% |
| F\|F | 2 | 23.03 ± 0.27 | 22.91 ± 0.36 | 6.90 ± 0.06 | 3.32 ± 0.06 | 239 / 369 | 8% / 40% |
| F\|F | 10 | 38.44 ± 0.52 | 37.73 ± 0.31 | 23.77 ± 0.96 | 1.59 ± 0.07 | 367 / 497 | 7% / 16% |
| J\|S | 1 | 4.96 ± 0.08 | – | 2.26 ± 0.01 | 2.20 ± 0.04 | 459 / 223 | 69% / 73% |
| J\|S | 2 | 5.30 ± 0.20 | – | 4.00 ± 0.17 | 1.33 ± 0.08 | 350 / 252 | 49% / 47% |
| J\|S | 10 | 19.50 ± 0.61 | – | 18.87 ± 0.69 | 1.03 ± 0.05 | 486 / 388 | 19% / 15% |
| I\|P | 1 | 15.25 ± 1.86 | 14.78 ± 0.28 | 3.91 ± 0.09 | 3.78 ± 0.12 | 459 / 366 | 23% / 70% |
| I\|P | 2 | 15.63 ± 0.46 | 15.91 ± 0.33 | 6.02 ± 0.11 | 2.60 ± 0.09 | 350 / 393 | 17% / 49% |
| I\|P | 10 | 30.20 ± 1.11 | 30.72 ± 0.47 | 22.58 ± 1.13 | 1.34 ± 0.08 | 486 / 529 | 12% / 17% |
| H\|D | 1 | 30.42 ± 1.88 | 29.73 ± 0.87 | 7.63 ± 0.92 | 3.90 ± 0.48 | 459 / 532 | 11% / 52% |
| H\|D | 2 | 30.72 ± 0.44 | 30.80 ± 0.24 | 8.85 ± 0.17 | 3.47 ± 0.08 | 350 / 550 | 8% / 46% |
| H\|D | 10 | 45.44 ± 0.75 | 45.63 ± 0.94 | 26.95 ± 0.39 | 1.69 ± 0.04 | 486 / 686 | 8% / 19% |
| G\|F | 1 | 39.02 ± 2.52 | 38.18 ± 0.63 | 10.10 ± 1.14 | 3.78 ± 0.43 | 459 / 644 | 9% / 47% |
| G\|F | 2 | 39.49 ± 0.75 | 39.74 ± 0.30 | 10.62 ± 0.25 | 3.72 ± 0.11 | 350 / 652 | 7% / 46% |
| G\|F | 10 | 54.56 ± 1.41 | 54.82 ± 0.53 | 27.22 ± 0.75 | 2.00 ± 0.08 | 486 / 788 | 7% / 22% |
| K\|S | 1 | 6.29 ± 0.37 | – | 2.92 ± 0.01 | 2.16 ± 0.13 | 699 / 286 | 83% / 73% |
| K\|S | 2 | 8.20 ± 0.38 | – | 5.37 ± 0.19 | 1.53 ± 0.09 | 510 / 331 | 46% / 46% |
| K\|S | 10 | 26.47 ± 1.75 | – | 25.61 ± 0.59 | 1.03 ± 0.07 | 710 / 531 | 20% / 15% |
| J\|P | 1 | 28.74 ± 2.80 | 17.34 ± 0.77 | 5.41 ± 0.50 | 3.20 ± 0.33 | 805 / 452 | 35% / 62% |
| J\|P | 2 | 17.39 ± 0.47 | 18.22 ± 0.37 | 8.06 ± 0.23 | 2.16 ± 0.09 | 510 / 496 | 22% / 46% |
| J\|P | 10 | 36.69 ± 1.35 | 36.61 ± 0.72 | 30.46 ± 0.45 | 1.20 ± 0.03 | 710 / 696 | 14% / 17% |
| I\|D | 1 | 47.70 ± 3.09 | 36.08 ± 1.62 | 9.81 ± 0.78 | 3.68 ± 0.34 | 805 / 673 | 17% / 51% |
| I\|D | 2 | 35.46 ± 0.64 | 36.90 ± 0.70 | 11.92 ± 0.35 | 2.98 ± 0.10 | 510 / 710 | 11% / 44% |
| I\|D | 10 | 55.19 ± 1.48 | 56.41 ± 1.34 | 32.80 ± 1.86 | 1.68 ± 0.11 | 710 / 910 | 10% / 21% |
| H\|F | 1 | 66.54 ± 1.98 | 51.45 ± 1.50 | 14.72 ± 0.47 | 3.50 ± 0.15 | 805 / 812 | 12% / 41% |
| H\|F | 2 | 57.84 ± 0.79 | 52.82 ± 0.37 | 15.09 ± 0.44 | 3.50 ± 0.11 | 510 / 847 | 7% / 42% |
| H\|F | 10 | 76.50 ± 1.31 | 71.08 ± 1.46 | 35.89 ± 0.46 | 1.98 ± 0.05 | 710 / 1047 | 7% / 22% |
| G\|G | 1 | 72.61 ± 3.03 | 56.56 ± 1.47 | 15.60 ± 3.18 | 3.63 ± 0.75 | 805 / 674 | 11% / 32% |
| G\|G | 2 | 58.81 ± 0.64 | 58.11 ± 0.57 | 14.31 ± 0.39 | 4.06 ± 0.12 | 510 / 701 | 7% / 36% |
| G\|G | 10 | 77.86 ± 1.91 | 77.24 ± 0.96 | 34.24 ± 0.44 | 2.26 ± 0.04 | 710 / 901 | 7% / 20% |

### 8.16 Same center, clang 22.1, float, 128-point batches

| pair | nprim | Cartesian VRR | Cartesian HRR | PURE | speedup | ops per point, Cartesian / PURE | % of FMA peak, Cartesian / PURE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 0.17 ± 0.00 | – | 0.17 ± 0.00 | 1.03 ± 0.04 | 6 / 4 | 13% / 9% |
| P\|S | 2 | 0.29 ± 0.00 | – | 0.29 ± 0.00 | 1.00 ± 0.01 | 6 / 6 | 8% / 8% |
| P\|S | 10 | 0.78 ± 0.06 | – | 0.78 ± 0.09 | 1.00 ± 0.13 | 22 / 22 | 10% / 10% |
| D\|S | 1 | 0.25 ± 0.02 | – | 0.20 ± 0.01 | 1.26 ± 0.09 | 16 / 22 | 24% / 41% |
| D\|S | 2 | 0.47 ± 0.03 | – | 0.46 ± 0.02 | 1.02 ± 0.08 | 21 / 28 | 17% / 23% |
| D\|S | 10 | 1.83 ± 0.39 | – | 2.00 ± 0.43 | 0.91 ± 0.28 | 53 / 60 | 11% / 11% |
| P\|P | 1 | 0.31 ± 0.01 | 0.35 ± 0.01 | 0.31 ± 0.00 | 0.98 ± 0.02 | 16 / 18 | 19% / 22% |
| P\|P | 2 | 0.53 ± 0.02 | 0.50 ± 0.03 | 0.51 ± 0.02 | 0.99 ± 0.07 | 21 / 21 | 15% / 15% |
| P\|P | 10 | 1.98 ± 0.53 | 1.84 ± 0.49 | 1.99 ± 0.41 | 0.92 ± 0.31 | 53 / 53 | 11% / 10% |
| F\|S | 1 | 0.47 ± 0.04 | – | 0.26 ± 0.02 | 1.84 ± 0.20 | 37 / 47 | 29% / 69% |
| F\|S | 2 | 0.56 ± 0.02 | – | 0.51 ± 0.04 | 1.09 ± 0.09 | 46 / 54 | 31% / 39% |
| F\|S | 10 | 2.48 ± 0.52 | – | 2.52 ± 0.43 | 0.98 ± 0.27 | 86 / 94 | 13% / 14% |
| D\|P | 1 | 0.41 ± 0.01 | 0.64 ± 0.02 | 0.50 ± 0.06 | 0.82 ± 0.10 | 37 / 67 | 33% / 50% |
| D\|P | 2 | 0.74 ± 0.02 | 0.70 ± 0.02 | 0.67 ± 0.05 | 1.05 ± 0.08 | 46 / 68 | 24% / 38% |
| D\|P | 10 | 2.90 ± 0.57 | 2.85 ± 0.44 | 2.88 ± 0.46 | 0.99 ± 0.22 | 86 / 108 | 11% / 14% |
| G\|S | 1 | 0.48 ± 0.10 | – | 0.39 ± 0.00 | 1.24 ± 0.26 | 70 / 78 | 54% / 75% |
| G\|S | 2 | 0.89 ± 0.03 | – | 0.73 ± 0.05 | 1.21 ± 0.09 | 90 / 93 | 38% / 47% |
| G\|S | 10 | 4.31 ± 0.31 | – | 4.08 ± 0.20 | 1.06 ± 0.09 | 162 / 165 | 14% / 15% |
| F\|P | 1 | 0.75 ± 0.08 | 0.89 ± 0.03 | 0.89 ± 0.08 | 0.85 ± 0.12 | 70 / 141 | 35% / 59% |
| F\|P | 2 | 1.22 ± 0.03 | 1.15 ± 0.03 | 1.22 ± 0.05 | 0.95 ± 0.04 | 90 / 145 | 29% / 44% |
| F\|P | 10 | 4.80 ± 0.33 | 4.53 ± 0.25 | 4.39 ± 0.25 | 1.03 ± 0.08 | 162 / 217 | 13% / 18% |
| D\|D | 1 | 0.81 ± 0.03 | 1.04 ± 0.02 | 0.93 ± 0.09 | 0.87 ± 0.09 | 70 / 143 | 32% / 57% |
| D\|D | 2 | 1.32 ± 0.03 | 1.28 ± 0.03 | 1.30 ± 0.02 | 0.99 ± 0.03 | 90 / 153 | 26% / 44% |
| D\|D | 10 | 4.86 ± 0.52 | 4.67 ± 0.47 | 4.77 ± 0.25 | 0.98 ± 0.11 | 162 / 225 | 13% / 18% |
| H\|S | 1 | 0.73 ± 0.07 | – | 0.63 ± 0.03 | 1.16 ± 0.12 | 136 / 119 | 69% / 70% |
| H\|S | 2 | 1.12 ± 0.04 | – | 0.89 ± 0.04 | 1.26 ± 0.07 | 148 / 135 | 49% / 57% |
| H\|S | 10 | 4.73 ± 0.15 | – | 4.32 ± 0.37 | 1.09 ± 0.10 | 228 / 215 | 18% / 19% |
| G\|P | 1 | 1.23 ± 0.18 | 1.28 ± 0.02 | 1.16 ± 0.03 | 1.06 ± 0.16 | 136 / 210 | 41% / 67% |
| G\|P | 2 | 1.65 ± 0.05 | 1.60 ± 0.04 | 1.56 ± 0.05 | 1.03 ± 0.04 | 148 / 224 | 34% / 53% |
| G\|P | 10 | 5.31 ± 0.44 | 4.93 ± 0.24 | 4.93 ± 0.23 | 1.00 ± 0.07 | 228 / 304 | 17% / 23% |
| F\|D | 1 | 1.56 ± 0.08 | 1.74 ± 0.03 | 1.56 ± 0.03 | 1.00 ± 0.05 | 136 / 280 | 32% / 67% |
| F\|D | 2 | 2.06 ± 0.14 | 2.08 ± 0.05 | 1.93 ± 0.04 | 1.07 ± 0.08 | 148 / 289 | 27% / 56% |
| F\|D | 10 | 6.08 ± 0.46 | 5.87 ± 0.45 | 5.49 ± 0.24 | 1.07 ± 0.09 | 228 / 369 | 14% / 25% |
| I\|S | 1 | 1.63 ± 0.08 | – | 0.92 ± 0.08 | 1.77 ± 0.17 | 274 / 166 | 63% / 67% |
| I\|S | 2 | 1.82 ± 0.05 | – | 1.41 ± 0.06 | 1.30 ± 0.06 | 239 / 194 | 49% / 51% |
| I\|S | 10 | 6.85 ± 0.26 | – | 6.52 ± 0.36 | 1.05 ± 0.07 | 367 / 322 | 20% / 18% |
| H\|P | 1 | 1.97 ± 0.12 | 2.08 ± 0.09 | 1.60 ± 0.01 | 1.23 ± 0.08 | 274 / 285 | 52% / 66% |
| H\|P | 2 | 2.58 ± 0.10 | 2.64 ± 0.04 | 2.25 ± 0.04 | 1.15 ± 0.05 | 239 / 312 | 34% / 52% |
| H\|P | 10 | 8.56 ± 0.60 | 8.15 ± 0.32 | 7.60 ± 0.62 | 1.07 ± 0.10 | 367 / 440 | 17% / 22% |
| G\|D | 1 | 2.89 ± 0.06 | 3.03 ± 0.06 | 2.42 ± 0.06 | 1.19 ± 0.04 | 274 / 404 | 35% / 62% |
| G\|D | 2 | 3.61 ± 0.08 | 3.75 ± 0.04 | 3.21 ± 0.04 | 1.12 ± 0.03 | 239 / 428 | 25% / 50% |
| G\|D | 10 | 9.85 ± 0.52 | 9.87 ± 0.49 | 9.68 ± 0.65 | 1.02 ± 0.09 | 367 / 556 | 14% / 21% |
| F\|F | 1 | 3.38 ± 0.04 | 3.65 ± 0.16 | 2.15 ± 0.06 | 1.57 ± 0.04 | 274 / 347 | 30% / 60% |
| F\|F | 2 | 4.19 ± 0.11 | 4.31 ± 0.05 | 2.79 ± 0.07 | 1.50 ± 0.05 | 239 / 369 | 21% / 49% |
| F\|F | 10 | 10.67 ± 0.44 | 10.98 ± 0.60 | 8.79 ± 0.19 | 1.21 ± 0.06 | 367 / 497 | 13% / 21% |
| J\|S | 1 | 2.70 ± 0.41 | – | 1.13 ± 0.01 | 2.38 ± 0.36 | 459 / 223 | 63% / 73% |
| J\|S | 2 | 2.49 ± 0.07 | – | 1.66 ± 0.04 | 1.50 ± 0.05 | 350 / 252 | 52% / 56% |
| J\|S | 10 | 8.02 ± 0.33 | – | 6.87 ± 0.53 | 1.17 ± 0.10 | 486 / 388 | 23% / 21% |
| I\|P | 1 | 4.48 ± 0.51 | 3.28 ± 0.15 | 2.02 ± 0.04 | 1.63 ± 0.08 | 459 / 366 | 52% / 67% |
| I\|P | 2 | 3.67 ± 0.11 | 3.82 ± 0.11 | 2.72 ± 0.06 | 1.35 ± 0.05 | 350 / 393 | 35% / 54% |
| I\|P | 10 | 10.18 ± 0.87 | 9.63 ± 0.80 | 8.46 ± 0.44 | 1.14 ± 0.11 | 486 / 529 | 19% / 23% |
| H\|D | 1 | 5.97 ± 0.24 | 5.13 ± 0.07 | 3.45 ± 0.38 | 1.49 ± 0.17 | 459 / 532 | 33% / 57% |
| H\|D | 2 | 5.74 ± 0.12 | 5.78 ± 0.09 | 4.15 ± 0.06 | 1.38 ± 0.03 | 350 / 550 | 23% / 49% |
| H\|D | 10 | 12.78 ± 0.46 | 11.99 ± 0.45 | 10.36 ± 0.67 | 1.16 ± 0.09 | 486 / 686 | 15% / 25% |
| G\|F | 1 | 7.18 ± 0.17 | 6.51 ± 0.08 | 4.98 ± 0.28 | 1.31 ± 0.08 | 459 / 644 | 26% / 48% |
| G\|F | 2 | 6.90 ± 0.13 | 7.12 ± 0.12 | 5.13 ± 0.05 | 1.34 ± 0.03 | 350 / 652 | 19% / 47% |
| G\|F | 10 | 13.54 ± 0.50 | 13.27 ± 0.35 | 11.15 ± 0.38 | 1.19 ± 0.05 | 486 / 788 | 14% / 26% |
| K\|S | 1 | 3.13 ± 0.15 | – | 1.47 ± 0.01 | 2.13 ± 0.10 | 699 / 286 | 83% / 72% |
| K\|S | 2 | 3.81 ± 0.06 | – | 2.22 ± 0.06 | 1.72 ± 0.05 | 510 / 331 | 50% / 56% |
| K\|S | 10 | 11.46 ± 0.36 | – | 9.79 ± 0.29 | 1.17 ± 0.05 | 710 / 531 | 23% / 20% |
| J\|P | 1 | 8.02 ± 1.22 | 5.48 ± 0.21 | 2.54 ± 0.04 | 2.15 ± 0.09 | 805 / 452 | 55% / 66% |
| J\|P | 2 | 5.64 ± 0.10 | 6.15 ± 0.10 | 3.59 ± 0.07 | 1.57 ± 0.04 | 510 / 496 | 34% / 51% |
| J\|P | 10 | 14.89 ± 0.45 | 14.73 ± 0.57 | 12.26 ± 0.63 | 1.20 ± 0.08 | 710 / 696 | 18% / 21% |
| I\|D | 1 | 10.74 ± 0.25 | 7.44 ± 0.54 | 4.68 ± 0.15 | 1.59 ± 0.13 | 805 / 673 | 40% / 53% |
| I\|D | 2 | 8.10 ± 0.06 | 8.13 ± 0.46 | 5.74 ± 0.05 | 1.41 ± 0.02 | 510 / 710 | 23% / 46% |
| I\|D | 10 | 16.60 ± 0.45 | 16.50 ± 0.37 | 16.04 ± 0.62 | 1.03 ± 0.05 | 710 / 910 | 16% / 21% |
| H\|F | 1 | 12.95 ± 0.29 | 9.25 ± 0.12 | 7.47 ± 0.29 | 1.24 ± 0.05 | 805 / 812 | 32% / 40% |
| H\|F | 2 | 10.21 ± 0.11 | 10.09 ± 0.13 | 7.38 ± 0.11 | 1.37 ± 0.03 | 510 / 847 | 19% / 43% |
| H\|F | 10 | 18.72 ± 0.22 | 18.07 ± 0.36 | 17.92 ± 0.71 | 1.01 ± 0.05 | 710 / 1047 | 15% / 22% |
| G\|G | 1 | 13.53 ± 0.36 | 14.17 ± 0.28 | 5.56 ± 0.36 | 2.44 ± 0.17 | 805 / 674 | 22% / 45% |
| G\|G | 2 | 11.00 ± 0.12 | 14.94 ± 0.37 | 6.18 ± 0.11 | 1.78 ± 0.04 | 510 / 701 | 17% / 42% |
| G\|G | 10 | 19.30 ± 0.52 | 23.14 ± 0.27 | 15.87 ± 0.62 | 1.22 ± 0.06 | 710 / 901 | 14% / 21% |

### 8.17 120-point batches, GCC 15.2

Different centers, double:

| pair | nprim | Cartesian (best), 128 / 120 points | PURE, 128 / 120 points | speedup, 128 / 120 points |
| --- | --- | --- | --- | --- |
| P\|S | 1 | 0.37 / 0.35 | 0.38 / 0.36 | 0.97 / 0.99 |
| P\|S | 2 | 0.78 / 0.71 | 1.01 / 0.97 | 0.77 / 0.73 |
| P\|S | 10 | 8.15 / 8.09 | 5.03 / 5.68 | 1.62 / 1.42 |
| D\|S | 1 | 0.50 / 0.47 | 0.68 / 0.71 | 0.74 / 0.66 |
| D\|S | 2 | 1.10 / 1.00 | 1.42 / 1.44 | 0.77 / 0.69 |
| D\|S | 10 | 14.00 / 12.64 | 9.64 / 10.40 | 1.45 / 1.21 |
| P\|P | 1 | 0.64 / 0.59 | 0.66 / 0.70 | 0.97 / 0.84 |
| P\|P | 2 | 1.26 / 1.27 | 1.97 / 2.07 | 0.64 / 0.61 |
| P\|P | 10 | 14.01 / 14.65 | 10.95 / 11.26 | 1.28 / 1.30 |
| F\|S | 1 | 1.13 / 1.09 | 1.49 / 1.54 | 0.75 / 0.71 |
| F\|S | 2 | 2.28 / 2.16 | 2.29 / 2.39 | 0.99 / 0.91 |
| F\|S | 10 | 18.67 / 18.90 | 16.01 / 16.61 | 1.17 / 1.14 |
| D\|P | 1 | 1.43 / 1.44 | 1.87 / 1.98 | 0.77 / 0.73 |
| D\|P | 2 | 3.12 / 3.09 | 3.68 / 3.92 | 0.85 / 0.79 |
| D\|P | 10 | 23.74 / 22.82 | 18.47 / 19.93 | 1.29 / 1.14 |
| G\|S | 1 | 2.18 / 2.14 | 2.61 / 2.71 | 0.84 / 0.79 |
| G\|S | 2 | 4.34 / 4.23 | 3.87 / 4.03 | 1.12 / 1.05 |
| G\|S | 10 | 31.61 / 33.81 | 21.16 / 22.77 | 1.49 / 1.48 |
| F\|P | 1 | 2.95 / 2.94 | 3.97 / 4.30 | 0.74 / 0.68 |
| F\|P | 2 | 6.24 / 6.20 | 6.25 / 6.62 | 1.00 / 0.94 |
| F\|P | 10 | 38.55 / 40.05 | 25.74 / 26.31 | 1.50 / 1.52 |
| D\|D | 1 | 3.70 / 3.68 | 4.86 / 5.14 | 0.76 / 0.72 |
| D\|D | 2 | 7.50 / 7.52 | 7.48 / 7.80 | 1.00 / 0.96 |
| D\|D | 10 | 44.06 / 46.49 | 31.69 / 30.03 | 1.39 / 1.55 |
| H\|S | 1 | 4.01 / 3.85 | 4.40 / 4.65 | 0.91 / 0.83 |
| H\|S | 2 | 8.14 / 7.85 | 5.81 / 6.19 | 1.40 / 1.27 |
| H\|S | 10 | 47.98 / 48.65 | 27.60 / 27.89 | 1.74 / 1.74 |
| G\|P | 1 | 5.42 / 5.29 | 7.23 / 7.54 | 0.75 / 0.70 |
| G\|P | 2 | 11.79 / 11.33 | 10.73 / 11.85 | 1.10 / 0.96 |
| G\|P | 10 | 64.69 / 65.03 | 37.72 / 39.61 | 1.71 / 1.64 |
| F\|D | 1 | 8.65 / 7.99 | 12.40 / 12.99 | 0.70 / 0.61 |
| F\|D | 2 | 16.53 / 13.69 | 15.23 / 15.42 | 1.08 / 0.89 |
| F\|D | 10 | 67.56 / 68.02 | 43.77 / 45.16 | 1.54 / 1.51 |
| I\|S | 1 | 6.23 / 6.33 | 7.20 / 8.20 | 0.87 / 0.77 |
| I\|S | 2 | 12.79 / 12.87 | 8.63 / 9.02 | 1.48 / 1.43 |
| I\|S | 10 | 76.18 / 78.50 | 37.64 / 37.90 | 2.02 / 2.07 |
| H\|P | 1 | 10.23 / 9.04 | 13.08 / 13.76 | 0.78 / 0.66 |
| H\|P | 2 | 21.48 / 19.86 | 19.63 / 21.37 | 1.09 / 0.93 |
| H\|P | 10 | 94.61 / 102.08 | 53.69 / 57.32 | 1.76 / 1.78 |
| G\|D | 1 | 17.19 / 14.20 | 19.84 / 20.39 | 0.87 / 0.70 |
| G\|D | 2 | 29.96 / 22.57 | 25.33 / 26.38 | 1.18 / 0.86 |
| G\|D | 10 | 110.21 / 106.99 | 61.56 / 64.38 | 1.79 / 1.66 |
| F\|F | 1 | 21.43 / 18.88 | 22.96 / 22.91 | 0.93 / 0.82 |
| F\|F | 2 | 32.76 / 28.02 | 28.06 / 29.23 | 1.17 / 0.96 |
| F\|F | 10 | 133.26 / 136.67 | 72.32 / 75.42 | 1.84 / 1.81 |
| J\|S | 1 | 9.53 / 9.49 | 11.83 / 12.70 | 0.81 / 0.75 |
| J\|S | 2 | 19.53 / 19.30 | 12.89 / 13.42 | 1.52 / 1.44 |
| J\|S | 10 | 112.90 / 115.56 | 50.76 / 48.40 | 2.22 / 2.39 |
| I\|P | 1 | 16.45 / 15.62 | 20.58 / 21.58 | 0.80 / 0.72 |
| I\|P | 2 | 33.70 / 29.43 | 27.02 / 28.46 | 1.25 / 1.03 |
| I\|P | 10 | 143.87 / 147.72 | 67.02 / 71.09 | 2.15 / 2.08 |
| H\|D | 1 | 25.84 / 24.69 | 31.21 / 31.80 | 0.83 / 0.78 |
| H\|D | 2 | 50.92 / 40.79 | 37.28 / 37.91 | 1.37 / 1.08 |
| H\|D | 10 | 177.23 / 189.95 | 88.14 / 93.53 | 2.01 / 2.03 |
| G\|F | 1 | 35.87 / 29.41 | 38.19 / 38.75 | 0.94 / 0.76 |
| G\|F | 2 | 50.45 / 44.47 | 48.40 / 47.77 | 1.04 / 0.93 |
| G\|F | 10 | 183.18 / 200.97 | 102.01 / 103.67 | 1.80 / 1.94 |
| K\|S | 1 | 13.67 / 13.61 | 16.24 / 17.82 | 0.84 / 0.76 |
| K\|S | 2 | 28.85 / 28.59 | 19.13 / 19.52 | 1.51 / 1.46 |
| K\|S | 10 | 162.88 / 164.10 | 65.29 / 65.19 | 2.49 / 2.52 |
| J\|P | 1 | 22.48 / 21.80 | 32.35 / 34.95 | 0.69 / 0.62 |
| J\|P | 2 | 46.15 / 44.26 | 43.76 / 46.59 | 1.05 / 0.95 |
| J\|P | 10 | 229.90 / 256.79 | 95.49 / 103.10 | 2.41 / 2.49 |
| I\|D | 1 | 36.16 / 34.37 | 44.48 / 46.35 | 0.81 / 0.74 |
| I\|D | 2 | 72.52 / 64.65 | 60.41 / 61.04 | 1.20 / 1.06 |
| I\|D | 10 | 280.64 / 264.39 | 119.22 / 120.42 | 2.35 / 2.20 |
| H\|F | 1 | 45.13 / 42.14 | 56.25 / 54.02 | 0.80 / 0.78 |
| H\|F | 2 | 77.07 / 65.83 | 91.48 / 87.46 | 0.84 / 0.75 |
| H\|F | 10 | 245.41 / 236.27 | 193.92 / 206.20 | 1.27 / 1.15 |
| G\|G | 1 | 56.81 / 51.09 | 80.66 / 83.84 | 0.70 / 0.61 |
| G\|G | 2 | 85.99 / 83.78 | 77.19 / 78.19 | 1.11 / 1.07 |
| G\|G | 10 | 240.89 / 250.79 | 174.62 / 189.30 | 1.38 / 1.32 |

Different centers, float:

| pair | nprim | Cartesian (best), 128 / 120 points | PURE, 128 / 120 points | speedup, 128 / 120 points |
| --- | --- | --- | --- | --- |
| P\|S | 1 | 0.19 / 0.19 | 0.19 / 0.22 | 1.01 / 0.86 |
| P\|S | 2 | 0.39 / 0.41 | 0.43 / 0.44 | 0.91 / 0.94 |
| P\|S | 10 | 2.32 / 2.78 | 1.25 / 2.02 | 1.87 / 1.37 |
| D\|S | 1 | 0.26 / 0.28 | 0.43 / 0.45 | 0.61 / 0.63 |
| D\|S | 2 | 0.54 / 0.62 | 0.81 / 0.87 | 0.66 / 0.71 |
| D\|S | 10 | 4.52 / 4.55 | 2.98 / 3.76 | 1.52 / 1.21 |
| P\|P | 1 | 0.29 / 0.33 | 0.36 / 0.42 | 0.78 / 0.79 |
| P\|P | 2 | 0.65 / 0.82 | 1.16 / 1.20 | 0.56 / 0.68 |
| P\|P | 10 | 5.30 / 6.27 | 3.37 / 3.80 | 1.57 / 1.65 |
| F\|S | 1 | 0.56 / 0.60 | 0.81 / 0.86 | 0.69 / 0.70 |
| F\|S | 2 | 1.16 / 1.26 | 1.43 / 1.54 | 0.81 / 0.82 |
| F\|S | 10 | 8.23 / 9.34 | 4.50 / 5.11 | 1.83 / 1.83 |
| D\|P | 1 | 0.73 / 0.82 | 1.00 / 1.08 | 0.73 / 0.75 |
| D\|P | 2 | 1.60 / 1.82 | 2.06 / 2.20 | 0.78 / 0.83 |
| D\|P | 10 | 9.65 / 10.84 | 7.82 / 7.90 | 1.23 / 1.37 |
| G\|S | 1 | 1.07 / 1.13 | 1.39 / 1.51 | 0.77 / 0.75 |
| G\|S | 2 | 2.14 / 2.33 | 2.20 / 2.39 | 0.97 / 0.97 |
| G\|S | 10 | 12.27 / 13.88 | 9.16 / 9.77 | 1.34 / 1.42 |
| F\|P | 1 | 1.45 / 1.75 | 2.10 / 2.30 | 0.69 / 0.76 |
| F\|P | 2 | 3.17 / 3.70 | 3.40 / 3.68 | 0.93 / 1.00 |
| F\|P | 10 | 17.10 / 18.39 | 11.75 / 11.78 | 1.46 / 1.56 |
| D\|D | 1 | 1.87 / 2.48 | 2.52 / 2.76 | 0.74 / 0.90 |
| D\|D | 2 | 3.59 / 4.36 | 3.82 / 4.20 | 0.94 / 1.04 |
| D\|D | 10 | 19.09 / 23.82 | 13.29 / 13.09 | 1.44 / 1.82 |
| H\|S | 1 | 1.95 / 2.08 | 2.51 / 2.70 | 0.78 / 0.77 |
| H\|S | 2 | 3.99 / 4.31 | 3.34 / 3.60 | 1.20 / 1.20 |
| H\|S | 10 | 21.40 / 23.69 | 13.19 / 13.63 | 1.62 / 1.74 |
| G\|P | 1 | 2.67 / 3.00 | 3.74 / 4.02 | 0.71 / 0.75 |
| G\|P | 2 | 5.59 / 6.20 | 5.54 / 6.22 | 1.01 / 1.00 |
| G\|P | 10 | 29.24 / 30.26 | 19.51 / 20.67 | 1.50 / 1.46 |
| F\|D | 1 | 3.89 / 4.74 | 6.29 / 6.90 | 0.62 / 0.69 |
| F\|D | 2 | 6.39 / 7.30 | 7.41 / 8.49 | 0.86 / 0.86 |
| F\|D | 10 | 30.94 / 36.52 | 21.14 / 22.19 | 1.46 / 1.65 |
| I\|S | 1 | 3.09 / 3.35 | 4.18 / 4.58 | 0.74 / 0.73 |
| I\|S | 2 | 6.41 / 7.02 | 4.74 / 5.12 | 1.35 / 1.37 |
| I\|S | 10 | 34.64 / 38.59 | 21.26 / 21.28 | 1.63 / 1.81 |
| H\|P | 1 | 4.37 / 5.70 | 6.85 / 7.87 | 0.64 / 0.72 |
| H\|P | 2 | 9.17 / 10.01 | 9.89 / 11.09 | 0.93 / 0.90 |
| H\|P | 10 | 43.86 / 46.77 | 25.96 / 27.61 | 1.69 / 1.69 |
| G\|D | 1 | 7.18 / 7.75 | 11.52 / 11.01 | 0.62 / 0.70 |
| G\|D | 2 | 11.05 / 11.83 | 12.25 / 13.91 | 0.90 / 0.85 |
| G\|D | 10 | 47.92 / 53.10 | 28.34 / 31.17 | 1.69 / 1.70 |
| F\|F | 1 | 8.99 / 10.20 | 10.69 / 11.85 | 0.84 / 0.86 |
| F\|F | 2 | 12.84 / 14.78 | 13.51 / 15.37 | 0.95 / 0.96 |
| F\|F | 10 | 70.08 / 63.02 | 34.21 / 35.12 | 2.05 / 1.79 |
| J\|S | 1 | 4.73 / 5.05 | 6.32 / 6.95 | 0.75 / 0.73 |
| J\|S | 2 | 9.63 / 10.51 | 6.79 / 7.33 | 1.42 / 1.44 |
| J\|S | 10 | 54.18 / 57.82 | 27.06 / 26.70 | 2.00 / 2.17 |
| I\|P | 1 | 7.76 / 8.95 | 9.82 / 11.06 | 0.79 / 0.81 |
| I\|P | 2 | 14.32 / 15.25 | 13.05 / 14.64 | 1.10 / 1.04 |
| I\|P | 10 | 67.10 / 69.05 | 32.86 / 34.46 | 2.04 / 2.00 |
| H\|D | 1 | 12.04 / 13.71 | 14.77 / 16.27 | 0.81 / 0.84 |
| H\|D | 2 | 18.13 / 20.85 | 17.85 / 19.90 | 1.02 / 1.05 |
| H\|D | 10 | 90.32 / 86.79 | 41.52 / 43.60 | 2.18 / 1.99 |
| G\|F | 1 | 13.96 / 17.51 | 17.96 / 19.86 | 0.78 / 0.88 |
| G\|F | 2 | 20.64 / 25.49 | 22.54 / 24.81 | 0.92 / 1.03 |
| G\|F | 10 | 95.65 / 92.95 | 47.58 / 50.62 | 2.01 / 1.84 |
| K\|S | 1 | 6.72 / 7.50 | 8.99 / 10.53 | 0.75 / 0.71 |
| K\|S | 2 | 13.60 / 15.02 | 9.98 / 10.73 | 1.36 / 1.40 |
| K\|S | 10 | 76.03 / 77.88 | 36.79 / 35.61 | 2.07 / 2.19 |
| J\|P | 1 | 10.27 / 12.22 | 16.71 / 18.23 | 0.61 / 0.67 |
| J\|P | 2 | 21.71 / 22.73 | 21.95 / 23.83 | 0.99 / 0.95 |
| J\|P | 10 | 111.57 / 105.12 | 47.15 / 48.16 | 2.37 / 2.18 |
| I\|D | 1 | 17.27 / 19.13 | 21.76 / 23.97 | 0.79 / 0.80 |
| I\|D | 2 | 29.49 / 33.42 | 28.33 / 31.16 | 1.04 / 1.07 |
| I\|D | 10 | 135.43 / 122.34 | 56.07 / 59.49 | 2.42 / 2.06 |
| H\|F | 1 | 20.58 / 23.27 | 25.11 / 26.74 | 0.82 / 0.87 |
| H\|F | 2 | 31.25 / 33.79 | 40.50 / 43.02 | 0.77 / 0.79 |
| H\|F | 10 | 111.38 / 129.65 | 84.82 / 84.94 | 1.31 / 1.53 |
| G\|G | 1 | 25.64 / 27.68 | 39.24 / 44.08 | 0.65 / 0.63 |
| G\|G | 2 | 37.30 / 40.30 | 35.46 / 39.48 | 1.05 / 1.02 |
| G\|G | 10 | 113.18 / 123.64 | 77.06 / 81.10 | 1.47 / 1.52 |

Same center, double:

| pair | nprim | Cartesian (best), 128 / 120 points | PURE, 128 / 120 points | speedup, 128 / 120 points |
| --- | --- | --- | --- | --- |
| P\|S | 1 | 0.33 / 0.35 | 0.33 / 0.36 | 0.99 / 1.00 |
| P\|S | 2 | 0.59 / 0.58 | 0.60 / 0.59 | 0.99 / 0.99 |
| P\|S | 10 | 1.87 / 1.79 | 1.92 / 1.96 | 0.97 / 0.92 |
| D\|S | 1 | 0.49 / 0.51 | 0.37 / 0.40 | 1.34 / 1.29 |
| D\|S | 2 | 0.99 / 1.09 | 0.97 / 1.04 | 1.02 / 1.05 |
| D\|S | 10 | 5.40 / 5.55 | 5.51 / 5.81 | 0.98 / 0.95 |
| P\|P | 1 | 0.63 / 0.60 | 0.58 / 0.62 | 1.08 / 0.97 |
| P\|P | 2 | 1.08 / 1.16 | 1.07 / 1.14 | 1.01 / 1.02 |
| P\|P | 10 | 5.41 / 5.63 | 5.61 / 5.69 | 0.96 / 0.99 |
| F\|S | 1 | 0.77 / 0.84 | 0.52 / 0.56 | 1.48 / 1.51 |
| F\|S | 2 | 1.17 / 1.26 | 1.10 / 1.19 | 1.07 / 1.06 |
| F\|S | 10 | 6.12 / 6.14 | 6.07 / 5.86 | 1.01 / 1.05 |
| D\|P | 1 | 1.07 / 0.82 | 0.92 / 0.86 | 1.16 / 0.95 |
| D\|P | 2 | 1.41 / 1.44 | 1.38 / 1.44 | 1.02 / 1.00 |
| D\|P | 10 | 6.37 / 6.63 | 6.35 / 6.34 | 1.00 / 1.05 |
| G\|S | 1 | 1.09 / 0.94 | 0.91 / 0.93 | 1.19 / 1.01 |
| G\|S | 2 | 1.88 / 1.96 | 1.81 / 1.88 | 1.04 / 1.05 |
| G\|S | 10 | 11.88 / 11.51 | 11.64 / 11.39 | 1.02 / 1.01 |
| F\|P | 1 | 1.52 / 1.44 | 1.76 / 1.84 | 0.86 / 0.79 |
| F\|P | 2 | 2.36 / 2.49 | 2.50 / 2.74 | 0.95 / 0.91 |
| F\|P | 10 | 12.50 / 12.59 | 13.04 / 12.74 | 0.96 / 0.99 |
| D\|D | 1 | 1.86 / 1.69 | 1.79 / 1.93 | 1.04 / 0.87 |
| D\|D | 2 | 2.85 / 2.81 | 2.78 / 2.95 | 1.03 / 0.95 |
| D\|D | 10 | 12.76 / 13.21 | 13.10 / 13.23 | 0.97 / 1.00 |
| H\|S | 1 | 1.49 / 1.43 | 1.28 / 1.38 | 1.17 / 1.04 |
| H\|S | 2 | 2.55 / 2.61 | 2.39 / 2.47 | 1.06 / 1.06 |
| H\|S | 10 | 12.45 / 12.48 | 12.75 / 12.99 | 0.98 / 0.96 |
| G\|P | 1 | 3.42 / 2.58 | 2.64 / 2.81 | 1.30 / 0.92 |
| G\|P | 2 | 4.31 / 3.76 | 4.04 / 3.97 | 1.07 / 0.95 |
| G\|P | 10 | 14.55 / 14.17 | 15.04 / 15.30 | 0.97 / 0.93 |
| F\|D | 1 | 8.10 / 4.18 | 5.34 / 5.62 | 1.52 / 0.74 |
| F\|D | 2 | 8.77 / 4.96 | 6.69 / 7.16 | 1.31 / 0.69 |
| F\|D | 10 | 18.63 / 15.27 | 16.49 / 17.02 | 1.13 / 0.90 |
| I\|S | 1 | 2.76 / 2.69 | 1.80 / 1.94 | 1.54 / 1.39 |
| I\|S | 2 | 3.90 / 4.07 | 3.40 / 3.63 | 1.15 / 1.12 |
| I\|S | 10 | 18.65 / 19.39 | 18.13 / 18.24 | 1.03 / 1.06 |
| H\|P | 1 | 8.80 / 5.04 | 3.62 / 3.87 | 2.43 / 1.30 |
| H\|P | 2 | 9.48 / 5.88 | 5.44 / 5.76 | 1.74 / 1.02 |
| H\|P | 10 | 24.21 / 22.71 | 22.03 / 22.25 | 1.10 / 1.02 |
| G\|D | 1 | 17.01 / 6.24 | 7.90 / 8.18 | 2.15 / 0.76 |
| G\|D | 2 | 17.62 / 8.04 | 9.36 / 9.93 | 1.88 / 0.81 |
| G\|D | 10 | 31.79 / 24.62 | 25.85 / 26.82 | 1.23 / 0.92 |
| F\|F | 1 | 20.88 / 7.34 | 7.30 / 6.10 | 2.86 / 1.20 |
| F\|F | 2 | 21.48 / 8.71 | 8.39 / 7.39 | 2.56 / 1.18 |
| F\|F | 10 | 35.98 / 25.25 | 24.65 / 24.26 | 1.46 / 1.04 |
| J\|S | 1 | 5.05 / 4.94 | 2.42 / 2.60 | 2.08 / 1.90 |
| J\|S | 2 | 6.65 / 7.34 | 4.16 / 4.32 | 1.60 / 1.70 |
| J\|S | 10 | 21.32 / 22.34 | 19.59 / 19.85 | 1.09 / 1.13 |
| I\|P | 1 | 12.33 / 7.66 | 5.27 / 5.60 | 2.34 / 1.37 |
| I\|P | 2 | 13.08 / 8.39 | 7.44 / 8.05 | 1.76 / 1.04 |
| I\|P | 10 | 28.18 / 25.23 | 24.88 / 26.26 | 1.13 / 0.96 |
| H\|D | 1 | 25.84 / 9.54 | 12.62 / 11.02 | 2.05 / 0.87 |
| H\|D | 2 | 26.45 / 10.99 | 14.00 / 11.86 | 1.89 / 0.93 |
| H\|D | 10 | 41.59 / 28.60 | 30.42 / 29.91 | 1.37 / 0.96 |
| G\|F | 1 | 36.85 / 11.97 | 16.27 / 13.06 | 2.26 / 0.92 |
| G\|F | 2 | 37.54 / 12.62 | 16.85 / 15.30 | 2.23 / 0.82 |
| G\|F | 10 | 51.73 / 29.91 | 32.60 / 32.86 | 1.59 / 0.91 |
| K\|S | 1 | 7.21 / 7.80 | 3.14 / 3.36 | 2.30 / 2.32 |
| K\|S | 2 | 11.04 / 11.69 | 5.61 / 5.84 | 1.97 / 2.00 |
| K\|S | 10 | 28.20 / 29.17 | 24.13 / 25.32 | 1.17 / 1.15 |
| J\|P | 1 | 17.02 / 13.82 | 7.21 / 7.32 | 2.36 / 1.89 |
| J\|P | 2 | 18.31 / 13.95 | 10.20 / 9.89 | 1.80 / 1.41 |
| J\|P | 10 | 37.00 / 34.16 | 30.63 / 31.11 | 1.21 / 1.10 |
| I\|D | 1 | 37.63 / 15.34 | 17.80 / 14.83 | 2.11 / 1.03 |
| I\|D | 2 | 37.99 / 16.12 | 20.37 / 18.46 | 1.86 / 0.87 |
| I\|D | 10 | 56.33 / 37.02 | 42.65 / 41.82 | 1.32 / 0.89 |
| H\|F | 1 | 51.62 / 17.38 | 23.10 / 18.77 | 2.24 / 0.93 |
| H\|F | 2 | 52.41 / 18.33 | 24.40 / 20.83 | 2.15 / 0.88 |
| H\|F | 10 | 70.87 / 39.23 | 43.26 / 40.88 | 1.64 / 0.96 |
| G\|G | 1 | 55.35 / 17.95 | 23.12 / 14.82 | 2.39 / 1.21 |
| G\|G | 2 | 57.19 / 18.98 | 23.13 / 16.90 | 2.47 / 1.12 |
| G\|G | 10 | 76.05 / 39.52 | 42.08 / 37.69 | 1.81 / 1.05 |

Same center, float:

| pair | nprim | Cartesian (best), 128 / 120 points | PURE, 128 / 120 points | speedup, 128 / 120 points |
| --- | --- | --- | --- | --- |
| P\|S | 1 | 0.16 / 0.23 | 0.17 / 0.19 | 0.96 / 1.20 |
| P\|S | 2 | 0.29 / 0.34 | 0.29 / 0.34 | 1.01 / 0.98 |
| P\|S | 10 | 0.67 / 0.80 | 0.72 / 0.82 | 0.93 / 0.97 |
| D\|S | 1 | 0.25 / 0.32 | 0.20 / 0.21 | 1.24 / 1.51 |
| D\|S | 2 | 0.48 / 0.55 | 0.48 / 0.56 | 1.00 / 0.98 |
| D\|S | 10 | 1.97 / 2.13 | 2.23 / 2.25 | 0.88 / 0.95 |
| P\|P | 1 | 0.27 / 0.33 | 0.30 / 0.38 | 0.88 / 0.88 |
| P\|P | 2 | 0.53 / 0.62 | 0.54 / 0.61 | 0.99 / 1.01 |
| P\|P | 10 | 2.12 / 2.10 | 2.29 / 2.27 | 0.93 / 0.93 |
| F\|S | 1 | 0.35 / 0.47 | 0.30 / 0.30 | 1.20 / 1.55 |
| F\|S | 2 | 0.71 / 0.83 | 0.37 / 0.42 | 1.94 / 1.97 |
| F\|S | 10 | 3.17 / 3.28 | 1.14 / 1.02 | 2.79 / 3.23 |
| D\|P | 1 | 0.46 / 0.54 | 0.47 / 0.54 | 0.97 / 1.01 |
| D\|P | 2 | 0.69 / 0.83 | 0.70 / 0.82 | 0.99 / 1.01 |
| D\|P | 10 | 2.80 / 2.43 | 3.01 / 2.74 | 0.93 / 0.89 |
| G\|S | 1 | 0.47 / 0.56 | 0.43 / 0.46 | 1.10 / 1.22 |
| G\|S | 2 | 0.89 / 1.04 | 0.77 / 0.89 | 1.15 / 1.17 |
| G\|S | 10 | 4.34 / 4.55 | 4.08 / 4.24 | 1.06 / 1.07 |
| F\|P | 1 | 0.73 / 0.87 | 0.94 / 1.06 | 0.78 / 0.82 |
| F\|P | 2 | 1.09 / 1.37 | 1.28 / 1.45 | 0.85 / 0.95 |
| F\|P | 10 | 4.52 / 4.61 | 4.51 / 4.78 | 1.00 / 0.96 |
| D\|D | 1 | 0.79 / 1.00 | 0.96 / 1.34 | 0.82 / 0.74 |
| D\|D | 2 | 1.20 / 1.48 | 1.31 / 1.55 | 0.92 / 0.95 |
| D\|D | 10 | 4.53 / 4.83 | 4.68 / 5.06 | 0.97 / 0.96 |
| H\|S | 1 | 0.75 / 1.17 | 0.64 / 0.69 | 1.18 / 1.70 |
| H\|S | 2 | 1.17 / 1.67 | 1.14 / 1.20 | 1.03 / 1.39 |
| H\|S | 10 | 4.86 / 5.36 | 4.83 / 5.08 | 1.01 / 1.05 |
| G\|P | 1 | 1.24 / 1.76 | 1.41 / 1.69 | 0.88 / 1.04 |
| G\|P | 2 | 1.49 / 2.11 | 1.83 / 2.13 | 0.81 / 0.99 |
| G\|P | 10 | 5.28 / 5.78 | 5.80 / 6.02 | 0.91 / 0.96 |
| F\|D | 1 | 1.51 / 2.10 | 2.92 / 3.32 | 0.52 / 0.63 |
| F\|D | 2 | 1.85 / 2.43 | 3.18 / 3.81 | 0.58 / 0.64 |
| F\|D | 10 | 6.34 / 6.43 | 7.00 / 7.55 | 0.91 / 0.85 |
| I\|S | 1 | 1.36 / 1.76 | 0.89 / 0.99 | 1.52 / 1.78 |
| I\|S | 2 | 1.94 / 2.58 | 1.58 / 1.77 | 1.23 / 1.46 |
| I\|S | 10 | 8.49 / 9.24 | 7.91 / 8.56 | 1.07 / 1.08 |
| H\|P | 1 | 1.99 / 2.69 | 1.98 / 2.34 | 1.01 / 1.15 |
| H\|P | 2 | 2.49 / 3.22 | 2.69 / 3.27 | 0.92 / 0.98 |
| H\|P | 10 | 9.98 / 10.25 | 9.79 / 9.83 | 1.02 / 1.04 |
| G\|D | 1 | 3.01 / 3.37 | 3.76 / 4.32 | 0.80 / 0.78 |
| G\|D | 2 | 3.52 / 3.88 | 4.27 / 5.01 | 0.83 / 0.78 |
| G\|D | 10 | 11.08 / 11.45 | 12.47 / 13.88 | 0.89 / 0.82 |
| F\|F | 1 | 3.47 / 3.70 | 2.96 / 3.56 | 1.17 / 1.04 |
| F\|F | 2 | 4.05 / 4.36 | 3.51 / 4.06 | 1.15 / 1.07 |
| F\|F | 10 | 11.47 / 11.85 | 10.64 / 11.04 | 1.08 / 1.07 |
| J\|S | 1 | 2.36 / 3.65 | 1.28 / 1.39 | 1.84 / 2.63 |
| J\|S | 2 | 3.42 / 4.09 | 1.92 / 2.13 | 1.78 / 1.92 |
| J\|S | 10 | 10.18 / 11.35 | 8.94 / 9.40 | 1.14 / 1.21 |
| I\|P | 1 | 3.23 / 4.20 | 2.65 / 3.09 | 1.22 / 1.36 |
| I\|P | 2 | 3.88 / 4.75 | 3.38 / 3.95 | 1.15 / 1.20 |
| I\|P | 10 | 12.04 / 13.26 | 11.05 / 11.20 | 1.09 / 1.18 |
| H\|D | 1 | 5.28 / 5.82 | 4.91 / 5.99 | 1.08 / 0.97 |
| H\|D | 2 | 5.63 / 5.95 | 5.67 / 6.50 | 0.99 / 0.92 |
| H\|D | 10 | 14.23 / 15.07 | 14.01 / 14.76 | 1.02 / 1.02 |
| G\|F | 1 | 6.38 / 6.73 | 6.17 / 7.20 | 1.03 / 0.93 |
| G\|F | 2 | 6.78 / 7.63 | 6.82 / 7.88 | 0.99 / 0.97 |
| G\|F | 10 | 14.88 / 15.91 | 15.23 / 15.89 | 0.98 / 1.00 |
| K\|S | 1 | 3.58 / 4.63 | 1.60 / 1.76 | 2.23 / 2.63 |
| K\|S | 2 | 4.87 / 5.79 | 2.51 / 2.80 | 1.94 / 2.07 |
| K\|S | 10 | 12.13 / 13.40 | 12.29 / 12.77 | 0.99 / 1.05 |
| J\|P | 1 | 6.27 / 7.51 | 3.42 / 4.05 | 1.83 / 1.85 |
| J\|P | 2 | 6.49 / 7.99 | 4.46 / 5.15 | 1.46 / 1.55 |
| J\|P | 10 | 14.28 / 15.71 | 15.38 / 16.48 | 0.93 / 0.95 |
| I\|D | 1 | 7.78 / 8.81 | 6.87 / 7.98 | 1.13 / 1.10 |
| I\|D | 2 | 8.26 / 9.50 | 7.87 / 9.08 | 1.05 / 1.05 |
| I\|D | 10 | 16.13 / 17.39 | 23.65 / 24.83 | 0.68 / 0.70 |
| H\|F | 1 | 9.87 / 10.74 | 8.69 / 9.76 | 1.14 / 1.10 |
| H\|F | 2 | 10.45 / 11.00 | 9.63 / 10.56 | 1.09 / 1.04 |
| H\|F | 10 | 18.44 / 19.18 | 21.10 / 22.39 | 0.87 / 0.86 |
| G\|G | 1 | 10.87 / 10.88 | 7.31 / 8.02 | 1.49 / 1.36 |
| G\|G | 2 | 11.24 / 11.31 | 7.72 / 8.01 | 1.46 / 1.41 |
| G\|G | 10 | 18.89 / 19.61 | 18.52 / 19.76 | 1.02 / 0.99 |

### 8.18 All rounds, every Cartesian kernel, GCC 15.2, 192-point batches

ns per grid point of the original kernel (mean ± standard deviation of 5 timings) and the speedup of
each round's kernel over it (r1–r4: rounds 1–4; r4 = the Cartesian kernels of round 5); section 6.10.

| kernel | nprim | double: original (ns per point) | r1 | r2 | r3 | r4 | float: original (ns per point) | r1 | r2 | r3 | r4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR P\|S | 1 | 0.38 ± 0.04 | 1.01 | 1.01 | 1.01 | 1.01 | 0.20 ± 0.01 | 1.03 | 1.04 | 1.06 | 1.07 |
| VRR P\|S | 2 | 0.81 ± 0.05 | 1.06 | 1.02 | 1.03 | 1.05 | 0.42 ± 0.03 | 1.06 | 1.06 | 1.06 | 1.06 |
| VRR P\|S | 10 | 7.81 ± 0.07 | 0.97 | 1.00 | 0.97 | 1.00 | 2.92 ± 0.55 | 1.08 | 1.08 | 1.06 | 1.06 |
| VRR D\|S | 1 | 0.50 ± 0.05 | 1.04 | 1.04 | 0.92 | 1.01 | 0.26 ± 0.02 | 1.05 | 1.06 | 1.05 | 1.04 |
| VRR D\|S | 2 | 1.10 ± 0.10 | 1.04 | 1.04 | 0.96 | 1.02 | 0.55 ± 0.06 | 1.03 | 1.03 | 1.05 | 1.05 |
| VRR D\|S | 10 | 13.01 ± 1.54 | 1.13 | 1.00 | 1.01 | 1.02 | 5.05 ± 1.00 | 0.95 | 0.95 | 0.96 | 0.94 |
| VRR P\|P | 1 | 0.77 ± 0.03 | 1.23 | 1.25 | 1.26 | 1.28 | 0.38 ± 0.04 | 1.28 | 1.27 | 1.31 | 1.30 |
| VRR P\|P | 2 | 1.65 ± 0.12 | 1.33 | 1.29 | 1.27 | 1.30 | 0.82 ± 0.07 | 1.24 | 1.24 | 1.24 | 1.24 |
| VRR P\|P | 10 | 16.89 ± 0.96 | 1.22 | 0.91 | 0.99 | 1.00 | 6.95 ± 0.97 | 1.10 | 1.14 | 1.11 | 1.11 |
| VRR F\|S | 1 | 1.19 ± 0.05 | 1.00 | 1.13 | 1.12 | 1.13 | 0.60 ± 0.01 | 0.97 | 1.14 | 1.14 | 1.13 |
| VRR F\|S | 2 | 2.50 ± 0.13 | 1.01 | 1.13 | 1.14 | 1.14 | 1.24 ± 0.02 | 0.96 | 1.13 | 1.13 | 1.13 |
| VRR F\|S | 10 | 23.01 ± 2.29 | 1.11 | 1.11 | 1.09 | 1.11 | 8.28 ± 0.56 | 0.88 | 0.86 | 0.85 | 0.84 |
| VRR D\|P | 1 | 2.27 ± 0.01 | 1.45 | 1.52 | 1.51 | 1.55 | 1.15 ± 0.01 | 1.48 | 1.62 | 1.61 | 1.60 |
| VRR D\|P | 2 | 4.64 ± 0.07 | 1.47 | 1.54 | 1.54 | 1.51 | 2.33 ± 0.02 | 1.46 | 1.54 | 1.55 | 1.53 |
| VRR D\|P | 10 | 33.62 ± 1.12 | 1.14 | 1.39 | 1.34 | 1.30 | 12.71 ± 0.40 | 1.23 | 1.20 | 1.19 | 1.09 |
| VRR G\|S | 1 | 2.69 ± 0.02 | 0.95 | 1.25 | 1.25 | 1.29 | 1.33 ± 0.01 | 0.94 | 1.21 | 1.24 | 1.28 |
| VRR G\|S | 2 | 5.53 ± 0.05 | 0.96 | 1.26 | 1.26 | 1.32 | 2.74 ± 0.02 | 0.96 | 1.26 | 1.26 | 1.33 |
| VRR G\|S | 10 | 36.84 ± 1.80 | 1.06 | 1.19 | 1.19 | 1.33 | 16.01 ± 0.69 | 0.95 | 1.07 | 1.12 | 1.18 |
| VRR F\|P | 1 | 7.55 ± 0.41 | 2.03 | 2.61 | 2.62 | 2.62 | 3.81 ± 0.05 | 2.08 | 2.58 | 2.58 | 2.65 |
| VRR F\|P | 2 | 15.37 ± 0.53 | 1.97 | 2.51 | 2.50 | 2.49 | 7.73 ± 0.29 | 1.97 | 2.49 | 2.49 | 2.50 |
| VRR F\|P | 10 | 93.97 ± 6.98 | 1.57 | 2.42 | 2.48 | 2.43 | 43.23 ± 1.49 | 1.77 | 2.31 | 2.34 | 2.27 |
| VRR D\|D | 1 | 9.14 ± 0.17 | 1.40 | 2.37 | 2.37 | 2.52 | 4.76 ± 0.17 | 1.44 | 2.43 | 2.45 | 2.60 |
| VRR D\|D | 2 | 18.86 ± 0.42 | 1.38 | 2.12 | 2.12 | 2.39 | 9.20 ± 0.21 | 1.36 | 2.11 | 2.11 | 2.36 |
| VRR D\|D | 10 | 112.39 ± 4.96 | 1.25 | 2.25 | 2.27 | 2.39 | 51.24 ± 1.40 | 1.35 | 2.17 | 2.19 | 2.30 |
| VRR H\|S | 1 | 5.73 ± 0.04 | 0.98 | 1.41 | 1.42 | 1.49 | 2.95 ± 0.04 | 1.01 | 1.45 | 1.45 | 1.54 |
| VRR H\|S | 2 | 11.65 ± 0.23 | 0.98 | 1.41 | 1.41 | 1.48 | 5.96 ± 0.12 | 1.00 | 1.43 | 1.43 | 1.52 |
| VRR H\|S | 10 | 71.54 ± 4.29 | 1.00 | 1.46 | 1.43 | 1.53 | 35.99 ± 3.22 | 1.11 | 1.33 | 1.29 | 1.60 |
| VRR G\|P | 1 | 18.72 ± 0.23 | 2.15 | 3.53 | 3.52 | 3.61 | 9.40 ± 0.16 | 2.06 | 3.44 | 3.46 | 3.56 |
| VRR G\|P | 2 | 37.92 ± 1.15 | 2.12 | 3.30 | 3.32 | 3.44 | 18.71 ± 0.25 | 2.08 | 3.25 | 3.25 | 3.34 |
| VRR G\|P | 10 | 215.31 ± 8.66 | 1.95 | 3.14 | 3.13 | 3.20 | 106.26 ± 2.40 | 2.01 | 3.04 | 3.13 | 3.22 |
| VRR F\|D | 1 | 24.93 ± 0.23 | 1.71 | 2.97 | 3.06 | 3.21 | 12.62 ± 0.06 | 1.76 | 3.08 | 3.11 | 3.15 |
| VRR F\|D | 2 | 48.40 ± 0.47 | 1.67 | 2.77 | 2.77 | 2.97 | 25.05 ± 0.26 | 1.71 | 2.81 | 2.87 | 3.07 |
| VRR F\|D | 10 | 274.51 ± 3.47 | 1.44 | 2.93 | 2.99 | 3.32 | 133.95 ± 2.00 | 1.43 | 3.00 | 2.90 | 3.27 |
| VRR I\|S | 1 | 11.67 ± 0.21 | 1.04 | 1.81 | 1.81 | 1.90 | 5.82 ± 0.09 | 1.04 | 1.82 | 1.81 | 1.90 |
| VRR I\|S | 2 | 23.71 ± 0.39 | 1.03 | 1.79 | 1.79 | 1.87 | 11.78 ± 0.21 | 1.02 | 1.77 | 1.78 | 1.86 |
| VRR I\|S | 10 | 131.19 ± 2.10 | 0.99 | 1.76 | 1.78 | 1.77 | 66.90 ± 3.42 | 1.04 | 1.75 | 1.80 | 1.83 |
| VRR H\|P | 1 | 40.84 ± 0.98 | 2.46 | 4.49 | 4.46 | 4.61 | 20.23 ± 0.34 | 2.43 | 4.27 | 4.40 | 4.52 |
| VRR H\|P | 2 | 75.29 ± 2.45 | 2.25 | 3.98 | 3.92 | 3.91 | 38.25 ± 1.06 | 2.31 | 3.94 | 4.02 | 4.03 |
| VRR H\|P | 10 | 382.94 ± 7.60 | 1.70 | 3.41 | 3.41 | 3.38 | 193.18 ± 3.35 | 1.82 | 3.53 | 3.60 | 3.53 |
| VRR G\|D | 1 | 54.84 ± 0.73 | 2.34 | 3.36 | 3.34 | 3.43 | 38.11 ± 19.02 | 3.37 | 3.29 | 4.62 | 4.72 |
| VRR G\|D | 2 | 114.29 ± 8.98 | 2.31 | 3.58 | 3.54 | 3.66 | 75.45 ± 19.72 | 3.06 | 3.89 | 4.75 | 4.88 |
| VRR G\|D | 10 | 611.05 ± 92.91 | 1.84 | 3.24 | 2.90 | 3.24 | 391.02 ± 137.12 | 2.34 | 4.29 | 4.40 | 4.66 |
| VRR F\|F | 1 | 77.26 ± 30.91 | 2.24 | 3.62 | 3.58 | 3.82 | 32.44 ± 0.51 | 1.87 | 3.15 | 3.18 | 3.20 |
| VRR F\|F | 2 | 145.20 ± 32.05 | 1.97 | 3.54 | 3.55 | 3.67 | 60.70 ± 0.87 | 1.75 | 2.95 | 2.95 | 3.01 |
| VRR F\|F | 10 | 760.34 ± 86.03 | 1.59 | 3.04 | 3.22 | 2.61 | 306.11 ± 3.75 | 1.44 | 2.82 | 2.86 | 3.11 |
| VRR J\|S | 1 | 21.63 ± 0.49 | 1.05 | 2.11 | 2.10 | 2.30 | 10.97 ± 0.21 | 1.06 | 2.14 | 2.16 | 2.34 |
| VRR J\|S | 2 | 42.42 ± 1.24 | 1.02 | 2.03 | 2.03 | 2.20 | 21.26 ± 0.40 | 1.01 | 2.05 | 2.05 | 2.24 |
| VRR J\|S | 10 | 226.43 ± 4.82 | 0.89 | 1.88 | 1.88 | 2.10 | 114.53 ± 4.60 | 0.93 | 1.97 | 1.96 | 2.11 |
| VRR I\|P | 1 | 96.77 ± 0.23 | 3.56 | 6.34 | 6.11 | 6.28 | 55.35 ± 16.07 | 4.20 | 7.19 | 7.22 | 7.10 |
| VRR I\|P | 2 | 191.08 ± 3.40 | 3.42 | 6.01 | 6.03 | 6.06 | 101.67 ± 14.98 | 3.60 | 6.65 | 6.66 | 6.60 |
| VRR I\|P | 10 | 971.42 ± 3.96 | 2.72 | 4.39 | 4.95 | 4.47 | 498.34 ± 12.51 | 2.78 | 5.71 | 5.22 | 5.06 |
| VRR H\|D | 1 | 151.03 ± 3.28 | 4.12 | 5.98 | 5.90 | 6.12 | 75.24 ± 0.22 | 4.03 | 5.99 | 5.90 | 6.34 |
| VRR H\|D | 2 | 313.69 ± 3.65 | 4.10 | 6.41 | 5.63 | 6.61 | 156.23 ± 0.26 | 4.03 | 6.35 | 5.97 | 6.69 |
| VRR H\|D | 10 | 1678.70 ± 6.37 | 3.42 | 5.74 | 6.10 | 5.58 | 845.47 ± 3.25 | 3.39 | 6.18 | 6.04 | 6.21 |
| VRR G\|F | 1 | 183.45 ± 0.46 | 2.50 | 5.47 | 5.41 | 5.91 | 91.66 ± 0.17 | 2.23 | 5.61 | 5.60 | 5.87 |
| VRR G\|F | 2 | 368.30 ± 0.94 | 2.37 | 5.97 | 5.99 | 6.24 | 183.59 ± 0.31 | 2.23 | 5.95 | 5.91 | 6.05 |
| VRR G\|F | 10 | 1905.38 ± 6.60 | 2.13 | 6.56 | 6.22 | 6.74 | 961.59 ± 3.66 | 2.12 | 7.20 | 6.93 | 7.13 |
| VRR K\|S | 1 | 37.44 ± 0.59 | 1.08 | 2.49 | 2.51 | 2.81 | 19.21 ± 0.14 | 1.09 | 2.59 | 2.59 | 2.88 |
| VRR K\|S | 2 | 67.32 ± 1.70 | 1.00 | 1.96 | 2.17 | 2.44 | 34.13 ± 0.66 | 1.01 | 2.23 | 2.22 | 2.53 |
| VRR K\|S | 10 | 374.80 ± 4.41 | 0.91 | 2.15 | 2.18 | 2.40 | 186.72 ± 9.49 | 0.92 | 2.20 | 2.22 | 2.47 |
| VRR J\|P | 1 | 163.25 ± 0.39 | 3.74 | 6.99 | 6.91 | 7.63 | 82.19 ± 0.31 | 3.83 | 7.10 | 7.13 | 7.93 |
| VRR J\|P | 2 | 320.05 ± 1.04 | 3.57 | 6.72 | 6.80 | 7.29 | 161.11 ± 1.44 | 3.71 | 7.11 | 7.06 | 7.64 |
| VRR J\|P | 10 | 1619.40 ± 5.15 | 3.02 | 5.51 | 5.61 | 5.72 | 822.91 ± 2.72 | 2.96 | 5.64 | 6.09 | 6.35 |
| VRR I\|D | 1 | 290.00 ± 0.74 | 4.83 | 7.82 | 7.88 | 7.01 | 146.84 ± 0.48 | 4.78 | 8.60 | 8.63 | 8.63 |
| VRR I\|D | 2 | 588.79 ± 2.79 | 4.73 | 7.95 | 8.45 | 8.01 | 318.87 ± 53.72 | 4.96 | 9.38 | 9.22 | 9.57 |
| VRR I\|D | 10 | 3027.89 ± 2.90 | 4.34 | 9.43 | 8.95 | 9.28 | 1733.06 ± 473.73 | 4.51 | 10.14 | 10.91 | 11.08 |
| VRR H\|F | 1 | 346.57 ± 3.51 | 2.69 | 7.26 | 7.07 | 7.94 | 195.13 ± 46.48 | 3.13 | 8.16 | 8.15 | 9.38 |
| VRR H\|F | 2 | 689.49 ± 4.01 | 2.56 | 7.42 | 7.11 | 7.36 | 364.33 ± 46.61 | 2.88 | 7.80 | 7.79 | 8.21 |
| VRR H\|F | 10 | 3467.45 ± 18.64 | 2.38 | 7.98 | 8.38 | 7.51 | 1769.79 ± 43.29 | 2.57 | 9.02 | 8.53 | 8.24 |
| VRR G\|G | 1 | 391.99 ± 40.60 | 1.95 | 5.89 | 6.00 | 7.25 | 189.31 ± 2.98 | 1.91 | 6.43 | 6.42 | 7.26 |
| VRR G\|G | 2 | 733.21 ± 42.62 | 1.80 | 5.57 | 5.62 | 6.55 | 354.94 ± 2.91 | 1.76 | 6.04 | 6.07 | 6.57 |
| VRR G\|G | 10 | 3459.55 ± 43.74 | 1.63 | 6.45 | 6.18 | 6.95 | 1726.47 ± 3.87 | 1.62 | 5.65 | 6.63 | 7.38 |
| HRR P\|P | 1 | 1.00 ± 0.02 | 1.11 | 1.10 | 1.12 | 1.17 | 0.52 ± 0.01 | 1.17 | 1.01 | 1.00 | 1.05 |
| HRR P\|P | 2 | 1.80 ± 0.05 | 1.13 | 1.12 | 1.12 | 1.14 | 0.93 ± 0.04 | 1.17 | 1.03 | 1.03 | 1.06 |
| HRR P\|P | 10 | 16.39 ± 0.59 | 1.04 | 1.05 | 1.04 | 1.08 | 6.60 ± 1.01 | 1.11 | 0.84 | 0.85 | 0.86 |
| HRR D\|P | 1 | 2.46 ± 0.03 | 1.01 | 1.23 | 1.25 | 1.22 | 1.12 ± 0.02 | 0.98 | 1.14 | 1.12 | 1.14 |
| HRR D\|P | 2 | 4.01 ± 0.07 | 1.03 | 1.24 | 1.24 | 1.21 | 1.90 ± 0.06 | 1.00 | 1.17 | 1.15 | 1.16 |
| HRR D\|P | 10 | 27.90 ± 0.44 | 0.99 | 1.15 | 1.16 | 1.13 | 9.80 ± 0.38 | 0.95 | 0.90 | 0.85 | 0.87 |
| HRR F\|P | 1 | 6.10 ± 0.19 | 1.02 | 1.48 | 1.48 | 1.44 | 2.70 ± 0.11 | 1.00 | 1.39 | 1.41 | 1.35 |
| HRR F\|P | 2 | 9.88 ± 0.25 | 1.08 | 1.49 | 1.48 | 1.51 | 4.69 ± 0.30 | 1.09 | 1.47 | 1.49 | 1.41 |
| HRR F\|P | 10 | 53.49 ± 2.41 | 1.00 | 1.43 | 1.43 | 1.38 | 24.00 ± 2.36 | 1.09 | 1.37 | 1.35 | 1.21 |
| HRR D\|D | 1 | 9.63 ± 0.14 | 1.33 | 1.98 | 1.98 | 2.14 | 4.69 ± 0.12 | 1.34 | 1.86 | 1.85 | 2.09 |
| HRR D\|D | 2 | 14.62 ± 0.20 | 1.24 | 1.88 | 1.90 | 1.95 | 7.28 ± 0.20 | 1.30 | 1.90 | 1.89 | 2.04 |
| HRR D\|D | 10 | 72.38 ± 2.10 | 1.22 | 1.71 | 1.71 | 1.69 | 29.86 ± 1.07 | 1.12 | 1.62 | 1.59 | 1.53 |
| HRR G\|P | 1 | 11.54 ± 0.16 | 0.99 | 1.60 | 1.60 | 1.65 | 5.93 ± 0.16 | 1.02 | 1.79 | 1.78 | 1.79 |
| HRR G\|P | 2 | 19.23 ± 0.36 | 0.99 | 1.62 | 1.54 | 1.64 | 9.59 ± 0.33 | 0.98 | 1.68 | 1.69 | 1.71 |
| HRR G\|P | 10 | 98.52 ± 1.58 | 1.04 | 1.66 | 1.65 | 1.59 | 45.80 ± 2.29 | 0.93 | 1.61 | 1.60 | 1.56 |
| HRR F\|D | 1 | 15.79 ± 0.24 | 0.98 | 1.58 | 1.55 | 1.82 | 7.80 ± 0.22 | 0.95 | 1.52 | 1.54 | 1.88 |
| HRR F\|D | 2 | 24.71 ± 0.35 | 1.01 | 1.66 | 1.65 | 1.86 | 12.15 ± 0.33 | 0.94 | 1.58 | 1.59 | 1.88 |
| HRR F\|D | 10 | 117.98 ± 3.06 | 0.97 | 1.83 | 1.81 | 1.82 | 53.58 ± 1.81 | 0.88 | 1.68 | 1.71 | 1.72 |
| HRR H\|P | 1 | 20.07 ± 0.51 | 1.00 | 1.61 | 1.61 | 1.69 | 10.15 ± 0.21 | 0.99 | 1.72 | 1.73 | 1.80 |
| HRR H\|P | 2 | 34.72 ± 0.67 | 1.03 | 1.71 | 1.70 | 1.81 | 17.53 ± 0.34 | 1.01 | 1.78 | 1.79 | 1.89 |
| HRR H\|P | 10 | 191.81 ± 8.63 | 1.00 | 1.99 | 2.02 | 2.09 | 87.45 ± 4.16 | 0.92 | 1.89 | 1.90 | 1.98 |
| HRR G\|D | 1 | 25.46 ± 0.39 | 0.98 | 1.44 | 1.42 | 1.72 | 13.20 ± 0.20 | 1.05 | 1.48 | 1.49 | 1.86 |
| HRR G\|D | 2 | 42.05 ± 0.61 | 1.03 | 1.58 | 1.57 | 1.88 | 21.83 ± 0.45 | 1.06 | 1.67 | 1.67 | 2.01 |
| HRR G\|D | 10 | 209.51 ± 9.65 | 0.88 | 1.93 | 1.93 | 2.07 | 112.66 ± 7.95 | 0.99 | 2.13 | 2.15 | 2.34 |
| HRR F\|F | 1 | 30.47 ± 0.23 | 1.01 | 1.45 | 1.46 | 1.74 | 15.50 ± 0.41 | 0.86 | 1.48 | 1.48 | 1.75 |
| HRR F\|F | 2 | 48.47 ± 0.62 | 1.03 | 1.54 | 1.53 | 1.82 | 25.07 ± 0.62 | 0.93 | 1.67 | 1.64 | 1.94 |
| HRR F\|F | 10 | 259.73 ± 10.58 | 1.01 | 1.76 | 1.79 | 1.88 | 120.35 ± 4.44 | 0.96 | 1.81 | 1.81 | 1.92 |
| HRR I\|P | 1 | 33.00 ± 0.42 | 0.97 | 1.77 | 1.78 | 1.88 | 16.72 ± 0.32 | 1.00 | 1.90 | 1.80 | 2.01 |
| HRR I\|P | 2 | 58.14 ± 0.85 | 1.01 | 1.88 | 1.89 | 1.99 | 28.81 ± 0.53 | 1.01 | 1.95 | 1.94 | 2.07 |
| HRR I\|P | 10 | 328.08 ± 5.83 | 0.97 | 2.13 | 2.13 | 2.34 | 143.03 ± 2.32 | 0.91 | 1.91 | 1.92 | 2.09 |
| HRR H\|D | 1 | 42.98 ± 0.37 | 1.04 | 1.52 | 1.52 | 1.82 | 21.99 ± 1.30 | 1.08 | 1.53 | 1.56 | 1.89 |
| HRR H\|D | 2 | 69.54 ± 1.72 | 1.06 | 1.49 | 1.37 | 1.86 | 35.60 ± 0.90 | 1.08 | 1.54 | 1.54 | 2.00 |
| HRR H\|D | 10 | 371.51 ± 11.03 | 1.01 | 1.57 | 1.65 | 2.16 | 181.07 ± 5.31 | 1.00 | 1.59 | 1.69 | 2.14 |
| HRR G\|F | 1 | 87.58 ± 1.23 | 1.61 | 2.44 | 2.45 | 3.14 | 43.93 ± 0.55 | 1.60 | 2.56 | 2.56 | 3.18 |
| HRR G\|F | 2 | 118.58 ± 1.63 | 1.43 | 2.05 | 1.92 | 2.80 | 60.64 ± 0.78 | 1.46 | 2.20 | 2.21 | 2.97 |
| HRR G\|F | 10 | 448.53 ± 9.25 | 1.15 | 2.05 | 2.03 | 2.34 | 217.17 ± 4.86 | 1.15 | 2.04 | 2.16 | 2.50 |
| HRR J\|P | 1 | 51.18 ± 0.99 | 0.96 | 1.87 | 1.80 | 2.08 | 25.45 ± 0.48 | 0.98 | 1.94 | 1.95 | 2.23 |
| HRR J\|P | 2 | 91.86 ± 1.46 | 0.99 | 1.65 | 1.67 | 2.00 | 46.18 ± 0.92 | 1.00 | 1.84 | 1.85 | 2.19 |
| HRR J\|P | 10 | 499.69 ± 4.78 | 1.00 | 1.86 | 1.86 | 2.07 | 256.92 ± 7.27 | 1.02 | 2.13 | 2.00 | 2.37 |
| HRR I\|D | 1 | 109.95 ± 4.62 | 1.49 | 2.62 | 2.61 | 3.09 | 59.58 ± 1.69 | 1.63 | 2.90 | 2.90 | 3.29 |
| HRR I\|D | 2 | 156.37 ± 2.64 | 1.35 | 2.19 | 2.19 | 2.58 | 83.45 ± 1.31 | 1.46 | 2.38 | 2.00 | 2.80 |
| HRR I\|D | 10 | 597.16 ± 8.42 | 1.08 | 2.14 | 2.09 | 2.31 | 309.45 ± 6.10 | 1.09 | 2.17 | 1.77 | 2.51 |
| HRR H\|F | 1 | 132.79 ± 1.55 | 1.36 | 2.32 | 2.29 | 3.13 | 66.59 ± 3.08 | 1.44 | 2.42 | 2.40 | 3.19 |
| HRR H\|F | 2 | 182.87 ± 2.21 | 1.27 | 1.84 | 1.77 | 2.75 | 91.70 ± 2.18 | 1.34 | 1.90 | 2.03 | 2.86 |
| HRR H\|F | 10 | 657.78 ± 10.47 | 1.09 | 2.11 | 1.91 | 2.78 | 328.56 ± 10.14 | 1.08 | 2.37 | 2.36 | 2.76 |
| HRR G\|G | 1 | 135.23 ± 3.17 | 1.20 | 1.72 | 1.69 | 2.60 | 70.65 ± 2.21 | 1.35 | 1.90 | 1.90 | 2.76 |
| HRR G\|G | 2 | 188.05 ± 3.21 | 1.14 | 1.54 | 1.61 | 2.42 | 96.56 ± 2.25 | 1.30 | 1.73 | 1.73 | 2.57 |
| HRR G\|G | 10 | 674.50 ± 7.44 | 1.05 | 2.24 | 2.32 | 2.96 | 340.89 ± 3.36 | 1.09 | 2.39 | 2.39 | 3.08 |
| VRR P\|S same | 1 | 0.32 ± 0.02 | 0.98 | 0.98 | 0.99 | 1.00 | 0.17 ± 0.01 | 1.01 | 1.01 | 1.02 | 1.05 |
| VRR P\|S same | 2 | 0.66 ± 0.05 | 1.01 | 0.99 | 1.16 | 1.15 | 0.37 ± 0.01 | 0.99 | 1.02 | 1.29 | 1.30 |
| VRR P\|S same | 10 | 6.66 ± 0.98 | 0.91 | 0.88 | 3.27 | 3.55 | 2.29 ± 0.32 | 0.99 | 1.03 | 3.20 | 3.41 |
| VRR D\|S same | 1 | 0.46 ± 0.05 | 1.02 | 1.01 | 1.01 | 0.99 | 0.24 ± 0.02 | 1.02 | 0.98 | 1.02 | 1.01 |
| VRR D\|S same | 2 | 0.96 ± 0.09 | 1.00 | 0.98 | 1.00 | 1.00 | 0.49 ± 0.05 | 1.01 | 1.02 | 1.09 | 1.08 |
| VRR D\|S same | 10 | 12.87 ± 0.53 | 1.00 | 0.99 | 2.25 | 2.38 | 4.56 ± 0.70 | 0.99 | 0.92 | 2.09 | 2.63 |
| VRR P\|P same | 1 | 0.50 ± 0.02 | 0.99 | 1.07 | 1.02 | 1.01 | 0.28 ± 0.00 | 1.11 | 1.12 | 1.12 | 1.12 |
| VRR P\|P same | 2 | 1.14 ± 0.07 | 1.02 | 1.02 | 1.11 | 1.14 | 0.59 ± 0.02 | 1.10 | 1.10 | 1.20 | 1.21 |
| VRR P\|P same | 10 | 15.64 ± 0.64 | 0.92 | 0.95 | 2.65 | 2.78 | 5.31 ± 0.78 | 1.01 | 0.93 | 2.27 | 2.69 |
| VRR F\|S same | 1 | 0.78 ± 0.04 | 1.23 | 1.35 | 1.01 | 1.00 | 0.38 ± 0.02 | 1.17 | 1.14 | 1.18 | 1.16 |
| VRR F\|S same | 2 | 1.65 ± 0.07 | 1.09 | 1.13 | 1.46 | 1.45 | 0.83 ± 0.02 | 1.05 | 1.02 | 1.26 | 1.27 |
| VRR F\|S same | 10 | 18.08 ± 0.72 | 1.00 | 0.96 | 2.78 | 3.03 | 7.09 ± 0.82 | 0.92 | 0.89 | 2.37 | 2.70 |
| VRR D\|P same | 1 | 0.94 ± 0.09 | 1.10 | 1.07 | 1.09 | 1.07 | 0.43 ± 0.05 | 1.09 | 1.11 | 1.11 | 1.11 |
| VRR D\|P same | 2 | 2.02 ± 0.05 | 0.98 | 0.99 | 1.43 | 1.38 | 0.93 ± 0.04 | 0.99 | 0.92 | 1.32 | 1.35 |
| VRR D\|P same | 10 | 24.20 ± 1.03 | 0.93 | 1.07 | 3.49 | 3.54 | 7.61 ± 1.41 | 0.87 | 0.70 | 2.47 | 3.08 |
| VRR G\|S same | 1 | 0.88 ± 0.03 | 1.00 | 0.99 | 0.99 | 1.00 | 0.43 ± 0.02 | 1.01 | 1.03 | 1.04 | 1.04 |
| VRR G\|S same | 2 | 2.11 ± 0.02 | 1.01 | 1.01 | 1.13 | 1.13 | 1.05 ± 0.06 | 1.06 | 1.08 | 1.15 | 1.14 |
| VRR G\|S same | 10 | 27.33 ± 0.74 | 1.04 | 1.21 | 2.46 | 2.43 | 10.45 ± 0.70 | 1.06 | 0.95 | 2.33 | 2.38 |
| VRR F\|P same | 1 | 2.06 ± 0.29 | 0.94 | 0.86 | 1.02 | 1.00 | 0.72 ± 0.04 | 1.08 | 1.09 | 1.11 | 1.10 |
| VRR F\|P same | 2 | 4.59 ± 0.16 | 1.05 | 0.99 | 1.61 | 1.62 | 1.62 ± 0.05 | 1.00 | 0.97 | 1.37 | 1.37 |
| VRR F\|P same | 10 | 47.22 ± 5.04 | 1.15 | 1.50 | 3.75 | 3.67 | 13.75 ± 1.39 | 0.88 | 0.89 | 2.60 | 2.70 |
| VRR D\|D same | 1 | 2.92 ± 0.59 | 1.05 | 1.07 | 1.06 | 1.11 | 0.84 ± 0.04 | 1.08 | 1.04 | 1.06 | 1.07 |
| VRR D\|D same | 2 | 5.51 ± 0.28 | 1.02 | 0.97 | 1.67 | 1.70 | 2.00 ± 0.10 | 1.03 | 1.02 | 1.51 | 1.52 |
| VRR D\|D same | 10 | 50.01 ± 1.94 | 0.95 | 1.31 | 3.92 | 3.98 | 15.58 ± 0.98 | 0.94 | 0.97 | 2.89 | 3.03 |
| VRR H\|S same | 1 | 1.71 ± 0.11 | 0.92 | 0.92 | 0.95 | 1.02 | 0.81 ± 0.07 | 1.10 | 1.08 | 1.07 | 1.05 |
| VRR H\|S same | 2 | 3.68 ± 0.15 | 1.02 | 1.02 | 1.39 | 1.39 | 1.77 ± 0.11 | 1.07 | 1.02 | 1.59 | 1.58 |
| VRR H\|S same | 10 | 37.57 ± 1.42 | 0.96 | 1.23 | 3.15 | 3.19 | 13.32 ± 1.92 | 0.95 | 0.84 | 2.66 | 2.82 |
| VRR G\|P same | 1 | 3.41 ± 0.04 | 0.95 | 0.89 | 1.01 | 1.03 | 1.11 ± 0.02 | 1.01 | 0.91 | 0.92 | 0.92 |
| VRR G\|P same | 2 | 7.14 ± 0.24 | 0.99 | 0.92 | 1.76 | 1.75 | 2.66 ± 0.06 | 1.01 | 0.91 | 1.60 | 1.57 |
| VRR G\|P same | 10 | 57.79 ± 3.47 | 0.95 | 1.48 | 4.22 | 4.39 | 20.50 ± 1.82 | 0.83 | 1.21 | 3.48 | 3.62 |
| VRR F\|D same | 1 | 4.80 ± 0.55 | 1.01 | 1.08 | 1.05 | 1.09 | 1.84 ± 0.07 | 0.95 | 1.07 | 1.13 | 1.15 |
| VRR F\|D same | 2 | 9.53 ± 0.34 | 0.99 | 0.96 | 1.78 | 1.83 | 4.18 ± 0.20 | 0.99 | 0.95 | 1.93 | 1.92 |
| VRR F\|D same | 10 | 83.85 ± 5.23 | 0.96 | 1.62 | 5.55 | 5.73 | 46.70 ± 6.65 | 1.03 | 2.08 | 6.80 | 7.29 |
| VRR I\|S same | 1 | 2.84 ± 0.07 | 1.01 | 1.03 | 1.06 | 1.03 | 1.39 ± 0.04 | 1.04 | 1.04 | 1.06 | 1.07 |
| VRR I\|S same | 2 | 6.28 ± 0.18 | 0.95 | 1.05 | 1.57 | 1.57 | 2.95 ± 0.06 | 0.98 | 1.04 | 1.53 | 1.51 |
| VRR I\|S same | 10 | 59.25 ± 8.70 | 0.91 | 1.46 | 3.31 | 3.33 | 23.42 ± 2.47 | 0.97 | 1.22 | 2.64 | 2.72 |
| VRR H\|P same | 1 | 5.56 ± 0.16 | 1.01 | 1.07 | 1.09 | 1.12 | 2.78 ± 0.10 | 1.07 | 1.19 | 1.22 | 1.22 |
| VRR H\|P same | 2 | 12.33 ± 0.23 | 1.01 | 1.05 | 2.11 | 2.09 | 5.69 ± 0.09 | 0.99 | 1.08 | 2.06 | 2.05 |
| VRR H\|P same | 10 | 124.75 ± 14.37 | 0.99 | 1.99 | 5.54 | 5.59 | 54.60 ± 7.23 | 0.96 | 1.83 | 5.24 | 5.43 |
| VRR G\|D same | 1 | 7.56 ± 0.13 | 0.97 | 1.07 | 1.08 | 1.08 | 3.75 ± 0.04 | 1.08 | 1.14 | 1.19 | 1.15 |
| VRR G\|D same | 2 | 16.12 ± 0.31 | 1.00 | 1.02 | 1.99 | 2.01 | 7.72 ± 0.12 | 1.01 | 1.08 | 2.06 | 2.08 |
| VRR G\|D same | 10 | 147.12 ± 4.71 | 0.91 | 1.56 | 5.95 | 6.03 | 67.11 ± 3.56 | 0.87 | 1.49 | 5.74 | 6.04 |
| VRR F\|F same | 1 | 8.73 ± 1.13 | 0.99 | 1.05 | 1.11 | 1.10 | 4.35 ± 0.04 | 1.07 | 1.25 | 1.32 | 1.31 |
| VRR F\|F same | 2 | 17.36 ± 0.11 | 1.00 | 1.02 | 1.92 | 1.92 | 8.41 ± 0.14 | 1.00 | 1.10 | 2.10 | 2.13 |
| VRR F\|F same | 10 | 157.84 ± 7.17 | 1.04 | 1.52 | 6.20 | 6.24 | 77.74 ± 7.80 | 1.02 | 1.78 | 6.37 | 6.68 |
| VRR J\|S same | 1 | 6.66 ± 0.53 | 0.96 | 1.26 | 1.30 | 1.26 | 3.25 ± 0.02 | 0.96 | 1.30 | 1.39 | 1.38 |
| VRR J\|S same | 2 | 12.67 ± 0.53 | 0.97 | 1.17 | 1.81 | 1.84 | 6.21 ± 0.21 | 0.97 | 1.20 | 1.81 | 1.82 |
| VRR J\|S same | 10 | 78.89 ± 8.76 | 1.04 | 1.28 | 3.71 | 3.73 | 42.84 ± 2.87 | 0.99 | 1.45 | 4.07 | 4.20 |
| VRR I\|P same | 1 | 9.12 ± 0.14 | 0.97 | 1.13 | 1.05 | 1.13 | 4.38 ± 0.18 | 0.99 | 1.16 | 1.16 | 1.15 |
| VRR I\|P same | 2 | 19.63 ± 0.60 | 0.99 | 1.03 | 2.33 | 2.34 | 9.24 ± 0.07 | 0.99 | 1.06 | 2.34 | 2.33 |
| VRR I\|P same | 10 | 170.46 ± 22.66 | 0.98 | 1.42 | 6.90 | 6.96 | 88.35 ± 7.10 | 1.07 | 1.67 | 7.06 | 7.37 |
| VRR H\|D same | 1 | 12.57 ± 0.17 | 1.00 | 1.04 | 0.96 | 1.03 | 6.13 ± 0.17 | 1.05 | 1.16 | 1.16 | 1.17 |
| VRR H\|D same | 2 | 26.56 ± 0.62 | 1.01 | 1.01 | 2.30 | 2.30 | 12.27 ± 0.16 | 1.01 | 1.04 | 2.37 | 2.37 |
| VRR H\|D same | 10 | 220.41 ± 5.29 | 0.96 | 1.55 | 7.26 | 7.61 | 110.56 ± 7.44 | 0.99 | 1.72 | 8.01 | 8.37 |
| VRR G\|F same | 1 | 14.42 ± 0.37 | 0.91 | 1.05 | 1.04 | 1.07 | 6.38 ± 0.05 | 1.00 | 1.04 | 1.05 | 1.07 |
| VRR G\|F same | 2 | 30.19 ± 0.44 | 1.00 | 1.03 | 2.24 | 2.20 | 13.30 ± 0.21 | 1.01 | 1.01 | 2.09 | 1.91 |
| VRR G\|F same | 10 | 249.65 ± 4.52 | 1.02 | 1.79 | 8.03 | 8.10 | 118.77 ± 6.20 | 1.01 | 1.86 | 8.09 | 8.16 |
| VRR K\|S same | 1 | 10.88 ± 0.11 | 0.99 | 1.50 | 1.50 | 1.52 | 5.62 ± 0.11 | 1.01 | 1.56 | 1.56 | 1.58 |
| VRR K\|S same | 2 | 22.48 ± 0.33 | 1.00 | 1.44 | 2.03 | 2.03 | 10.93 ± 0.21 | 0.98 | 1.46 | 2.25 | 2.21 |
| VRR K\|S same | 10 | 135.60 ± 5.66 | 0.96 | 1.41 | 5.05 | 5.08 | 67.30 ± 3.09 | 0.88 | 1.42 | 5.32 | 5.35 |
| VRR J\|P same | 1 | 14.95 ± 0.18 | 0.99 | 1.01 | 1.02 | 0.97 | 7.20 ± 0.10 | 1.02 | 1.02 | 1.00 | 1.01 |
| VRR J\|P same | 2 | 34.00 ± 2.04 | 1.02 | 1.03 | 2.48 | 2.48 | 15.00 ± 0.23 | 0.99 | 1.03 | 2.20 | 2.23 |
| VRR J\|P same | 10 | 255.85 ± 8.50 | 0.95 | 1.29 | 7.63 | 7.51 | 130.87 ± 4.54 | 0.98 | 1.50 | 8.65 | 8.79 |
| VRR I\|D same | 1 | 21.93 ± 3.21 | 1.04 | 1.09 | 1.09 | 1.07 | 8.66 ± 0.12 | 1.01 | 1.03 | 1.01 | 1.01 |
| VRR I\|D same | 2 | 47.11 ± 6.72 | 1.02 | 1.04 | 2.70 | 2.78 | 18.69 ± 0.38 | 0.99 | 1.05 | 2.33 | 2.33 |
| VRR I\|D same | 10 | 326.40 ± 3.94 | 1.01 | 1.64 | 8.79 | 8.91 | 155.06 ± 3.80 | 0.99 | 1.73 | 9.31 | 9.60 |
| VRR H\|F same | 1 | 24.11 ± 0.59 | 1.04 | 1.02 | 0.98 | 0.98 | 9.76 ± 0.11 | 1.03 | 1.05 | 1.06 | 1.05 |
| VRR H\|F same | 2 | 50.19 ± 0.72 | 1.00 | 1.03 | 2.38 | 2.40 | 21.29 ± 0.27 | 1.00 | 1.05 | 2.34 | 2.34 |
| VRR H\|F same | 10 | 361.66 ± 7.66 | 1.00 | 1.61 | 8.57 | 8.64 | 169.86 ± 4.32 | 1.00 | 1.64 | 9.55 | 9.79 |
| VRR G\|G same | 1 | 25.17 ± 0.27 | 1.05 | 1.00 | 0.98 | 0.99 | 10.15 ± 0.06 | 1.04 | 1.05 | 1.06 | 1.06 |
| VRR G\|G same | 2 | 53.80 ± 1.36 | 1.03 | 1.04 | 2.37 | 2.44 | 22.08 ± 0.16 | 0.95 | 1.04 | 2.31 | 2.33 |
| VRR G\|G same | 10 | 377.70 ± 3.08 | 1.01 | 1.60 | 8.74 | 8.81 | 175.66 ± 4.93 | 0.98 | 1.68 | 9.81 | 10.01 |
| HRR P\|P same | 1 | 0.75 ± 0.01 | 0.99 | 0.92 | 1.07 | 0.75 | 0.40 ± 0.02 | 0.91 | 0.93 | 1.14 | 1.14 |
| HRR P\|P same | 2 | 1.30 ± 0.06 | 0.98 | 0.91 | 1.22 | 1.29 | 0.66 ± 0.04 | 1.02 | 0.78 | 1.29 | 1.30 |
| HRR P\|P same | 10 | 13.15 ± 0.73 | 0.97 | 0.98 | 2.11 | 2.31 | 5.04 ± 0.46 | 0.95 | 0.86 | 1.95 | 2.41 |
| HRR D\|P same | 1 | 1.65 ± 0.02 | 1.18 | 1.31 | 1.56 | 1.58 | 0.71 ± 0.03 | 1.05 | 1.09 | 1.42 | 1.39 |
| HRR D\|P same | 2 | 2.78 ± 0.07 | 1.08 | 1.32 | 1.93 | 1.91 | 1.19 ± 0.04 | 1.03 | 1.06 | 1.65 | 1.65 |
| HRR D\|P same | 10 | 19.92 ± 0.82 | 1.02 | 1.09 | 2.87 | 3.09 | 8.59 ± 0.74 | 1.00 | 1.06 | 2.82 | 3.37 |
| HRR F\|P same | 1 | 3.77 ± 0.50 | 1.02 | 1.47 | 1.68 | 1.71 | 1.09 ± 0.02 | 1.03 | 1.03 | 1.29 | 1.31 |
| HRR F\|P same | 2 | 4.65 ± 0.11 | 0.98 | 1.27 | 1.64 | 1.65 | 1.72 ± 0.06 | 1.04 | 1.03 | 1.52 | 1.52 |
| HRR F\|P same | 10 | 27.73 ± 0.68 | 0.98 | 1.17 | 2.15 | 2.19 | 11.35 ± 0.89 | 1.02 | 0.94 | 2.19 | 2.34 |
| HRR D\|D same | 1 | 4.15 ± 0.36 | 1.03 | 1.31 | 1.48 | 1.55 | 1.25 ± 0.01 | 1.02 | 1.02 | 1.20 | 1.21 |
| HRR D\|D same | 2 | 5.16 ± 0.08 | 0.99 | 1.26 | 1.59 | 1.58 | 1.89 ± 0.03 | 1.01 | 1.04 | 1.49 | 1.45 |
| HRR D\|D same | 10 | 28.84 ± 0.95 | 0.97 | 1.10 | 2.19 | 2.22 | 12.11 ± 1.17 | 1.05 | 1.08 | 2.25 | 2.36 |
| HRR G\|P same | 1 | 5.78 ± 0.30 | 0.99 | 1.27 | 1.67 | 1.71 | 2.13 ± 0.10 | 0.95 | 1.20 | 1.54 | 1.50 |
| HRR G\|P same | 2 | 7.62 ± 0.29 | 1.01 | 1.25 | 1.88 | 1.90 | 3.19 ± 0.28 | 0.97 | 1.19 | 1.90 | 1.92 |
| HRR G\|P same | 10 | 41.00 ± 1.07 | 1.00 | 1.20 | 2.98 | 2.99 | 16.84 ± 1.06 | 0.96 | 1.05 | 2.80 | 3.00 |
| HRR F\|D same | 1 | 6.76 ± 0.40 | 1.01 | 1.17 | 1.49 | 1.54 | 2.95 ± 0.04 | 1.01 | 1.22 | 1.71 | 1.72 |
| HRR F\|D same | 2 | 8.52 ± 0.12 | 1.02 | 1.18 | 1.66 | 1.67 | 4.01 ± 0.24 | 1.01 | 1.16 | 1.88 | 1.87 |
| HRR F\|D same | 10 | 42.26 ± 1.08 | 1.00 | 1.21 | 2.79 | 2.80 | 17.53 ± 1.74 | 0.95 | 1.03 | 2.52 | 2.81 |
| HRR H\|P same | 1 | 8.26 ± 0.17 | 0.98 | 1.10 | 1.61 | 1.65 | 3.96 ± 0.03 | 1.02 | 1.15 | 1.77 | 1.77 |
| HRR H\|P same | 2 | 11.74 ± 0.14 | 1.00 | 1.11 | 1.97 | 2.00 | 5.66 ± 0.29 | 1.03 | 1.15 | 2.06 | 2.05 |
| HRR H\|P same | 10 | 71.40 ± 2.10 | 1.10 | 1.49 | 3.17 | 3.21 | 25.12 ± 2.24 | 0.83 | 1.03 | 2.41 | 2.49 |
| HRR G\|D same | 1 | 9.85 ± 0.15 | 0.99 | 1.04 | 1.33 | 1.33 | 4.93 ± 0.12 | 1.07 | 1.08 | 1.45 | 1.46 |
| HRR G\|D same | 2 | 13.56 ± 0.31 | 1.03 | 1.08 | 1.66 | 1.67 | 6.65 ± 0.25 | 1.03 | 1.13 | 1.78 | 1.80 |
| HRR G\|D same | 10 | 74.42 ± 1.82 | 1.03 | 1.51 | 3.08 | 3.13 | 27.98 ± 3.25 | 0.93 | 1.16 | 2.42 | 2.44 |
| HRR F\|F same | 1 | 10.67 ± 0.53 | 1.00 | 1.02 | 1.31 | 1.28 | 5.06 ± 0.08 | 1.04 | 1.03 | 1.42 | 1.40 |
| HRR F\|F same | 2 | 14.21 ± 0.38 | 1.02 | 1.07 | 1.55 | 1.56 | 6.81 ± 0.30 | 1.03 | 1.10 | 1.73 | 1.74 |
| HRR F\|F same | 10 | 74.98 ± 0.67 | 1.20 | 1.51 | 2.99 | 3.01 | 28.87 ± 1.76 | 0.96 | 1.18 | 2.48 | 2.53 |
| HRR I\|P same | 1 | 13.52 ± 0.73 | 1.00 | 1.19 | 1.78 | 1.78 | 6.46 ± 0.20 | 0.96 | 1.25 | 1.83 | 1.83 |
| HRR I\|P same | 2 | 19.53 ± 0.56 | 1.00 | 1.18 | 2.35 | 2.35 | 9.50 ± 0.31 | 0.96 | 1.27 | 2.43 | 2.43 |
| HRR I\|P same | 10 | 81.10 ± 3.34 | 1.01 | 1.12 | 3.41 | 3.33 | 42.67 ± 2.68 | 0.88 | 1.20 | 3.51 | 3.60 |
| HRR H\|D same | 1 | 15.95 ± 0.17 | 0.98 | 1.09 | 1.51 | 1.49 | 7.78 ± 0.09 | 0.95 | 1.26 | 1.54 | 1.58 |
| HRR H\|D same | 2 | 22.39 ± 0.32 | 1.00 | 1.11 | 1.93 | 1.95 | 11.33 ± 0.59 | 0.99 | 1.34 | 2.05 | 2.11 |
| HRR H\|D same | 10 | 87.18 ± 3.27 | 0.99 | 1.11 | 2.96 | 3.02 | 49.27 ± 2.63 | 1.00 | 1.36 | 3.36 | 3.56 |
| HRR G\|F same | 1 | 17.40 ± 0.40 | 0.96 | 1.05 | 1.37 | 1.41 | 8.37 ± 0.10 | 0.95 | 1.10 | 1.38 | 1.38 |
| HRR G\|F same | 2 | 23.83 ± 0.49 | 0.98 | 1.08 | 1.77 | 1.78 | 11.73 ± 0.53 | 0.96 | 1.15 | 1.81 | 1.82 |
| HRR G\|F same | 10 | 94.86 ± 3.96 | 1.07 | 1.17 | 3.04 | 3.11 | 50.64 ± 3.01 | 0.95 | 1.36 | 3.46 | 3.55 |
| HRR J\|P same | 1 | 19.30 ± 1.00 | 1.07 | 1.18 | 1.59 | 1.63 | 9.08 ± 0.12 | 1.00 | 1.26 | 1.41 | 1.42 |
| HRR J\|P same | 2 | 30.67 ± 0.36 | 1.00 | 1.23 | 2.28 | 2.31 | 14.58 ± 0.32 | 0.96 | 1.34 | 2.15 | 2.16 |
| HRR J\|P same | 10 | 143.71 ± 1.63 | 0.85 | 1.37 | 4.38 | 4.50 | 81.63 ± 6.23 | 0.92 | 1.58 | 5.45 | 5.55 |
| HRR I\|D same | 1 | 23.54 ± 0.25 | 1.03 | 1.10 | 1.55 | 1.56 | 11.54 ± 0.21 | 1.02 | 1.31 | 1.55 | 1.55 |
| HRR I\|D same | 2 | 34.97 ± 0.43 | 0.99 | 1.17 | 2.06 | 2.07 | 17.32 ± 1.03 | 0.98 | 1.39 | 2.21 | 2.19 |
| HRR I\|D same | 10 | 149.01 ± 2.44 | 0.86 | 1.32 | 3.95 | 3.97 | 77.38 ± 3.60 | 0.87 | 1.39 | 4.68 | 4.79 |
| HRR H\|F same | 1 | 36.96 ± 1.28 | 1.01 | 1.54 | 1.93 | 1.93 | 17.50 ± 0.41 | 1.09 | 1.32 | 1.96 | 1.97 |
| HRR H\|F same | 2 | 48.26 ± 1.08 | 0.98 | 1.44 | 2.32 | 2.32 | 22.88 ± 0.53 | 1.03 | 1.35 | 2.44 | 2.44 |
| HRR H\|F same | 10 | 170.53 ± 5.71 | 0.88 | 1.41 | 4.06 | 4.09 | 83.60 ± 1.06 | 0.88 | 1.48 | 4.68 | 4.83 |
| HRR G\|G same | 1 | 41.17 ± 2.01 | 1.11 | 1.62 | 2.02 | 2.01 | 19.69 ± 0.73 | 1.08 | 1.63 | 2.15 | 2.15 |
| HRR G\|G same | 2 | 52.48 ± 2.48 | 1.05 | 1.51 | 2.36 | 2.39 | 25.11 ± 0.65 | 1.04 | 1.57 | 2.62 | 2.65 |
| HRR G\|G same | 10 | 167.50 ± 4.78 | 0.85 | 1.46 | 3.84 | 3.87 | 90.15 ± 5.53 | 0.94 | 1.58 | 4.92 | 5.08 |

### 8.19 All rounds, every Cartesian kernel, clang 22.1, 192-point batches

| kernel | nprim | double: original (ns per point) | r1 | r2 | r3 | r4 | float: original (ns per point) | r1 | r2 | r3 | r4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR P\|S | 1 | 0.38 ± 0.03 | 1.03 | 1.03 | 1.03 | 1.03 | 0.20 ± 0.01 | 1.09 | 1.08 | 1.07 | 1.09 |
| VRR P\|S | 2 | 0.79 ± 0.06 | 1.04 | 1.05 | 1.05 | 1.05 | 0.42 ± 0.04 | 1.11 | 1.10 | 1.10 | 1.08 |
| VRR P\|S | 10 | 7.74 ± 0.09 | 0.96 | 0.94 | 0.96 | 0.97 | 2.92 ± 0.28 | 1.04 | 1.09 | 1.02 | 1.05 |
| VRR D\|S | 1 | 0.49 ± 0.05 | 0.97 | 1.02 | 0.98 | 1.04 | 0.26 ± 0.02 | 1.04 | 1.09 | 1.08 | 1.08 |
| VRR D\|S | 2 | 0.97 ± 0.07 | 1.01 | 1.01 | 1.00 | 1.02 | 0.51 ± 0.04 | 1.00 | 1.02 | 1.02 | 1.02 |
| VRR D\|S | 10 | 11.88 ± 0.56 | 1.03 | 1.10 | 1.10 | 1.08 | 5.25 ± 0.93 | 1.08 | 1.06 | 1.06 | 1.08 |
| VRR P\|P | 1 | 0.78 ± 0.02 | 1.28 | 1.21 | 1.22 | 1.25 | 0.39 ± 0.01 | 1.18 | 1.19 | 1.20 | 1.21 |
| VRR P\|P | 2 | 1.59 ± 0.03 | 1.22 | 1.22 | 1.21 | 1.20 | 0.82 ± 0.04 | 1.17 | 1.17 | 1.18 | 1.18 |
| VRR P\|P | 10 | 16.62 ± 0.56 | 1.04 | 1.03 | 1.01 | 1.02 | 6.63 ± 0.90 | 1.04 | 1.01 | 0.95 | 1.02 |
| VRR F\|S | 1 | 1.11 ± 0.03 | 0.98 | 1.15 | 1.14 | 1.15 | 0.57 ± 0.00 | 1.00 | 1.16 | 1.15 | 1.16 |
| VRR F\|S | 2 | 2.37 ± 0.10 | 1.02 | 1.15 | 1.18 | 1.19 | 1.17 ± 0.01 | 1.00 | 1.15 | 1.15 | 1.15 |
| VRR F\|S | 10 | 22.97 ± 0.66 | 1.15 | 1.32 | 1.31 | 1.34 | 9.89 ± 1.37 | 1.11 | 1.21 | 1.15 | 1.08 |
| VRR D\|P | 1 | 3.34 ± 0.78 | 2.27 | 2.49 | 2.43 | 2.49 | 1.20 ± 0.27 | 1.61 | 1.75 | 1.75 | 1.76 |
| VRR D\|P | 2 | 6.27 ± 1.29 | 2.07 | 2.12 | 2.08 | 2.11 | 2.47 ± 0.51 | 1.63 | 1.72 | 1.73 | 1.70 |
| VRR D\|P | 10 | 35.86 ± 5.17 | 1.21 | 1.14 | 1.16 | 1.15 | 15.07 ± 1.94 | 1.48 | 1.44 | 1.42 | 1.32 |
| VRR G\|S | 1 | 2.75 ± 0.30 | 1.15 | 1.39 | 1.39 | 1.46 | 1.30 ± 0.01 | 1.06 | 1.29 | 1.29 | 1.39 |
| VRR G\|S | 2 | 5.93 ± 0.62 | 1.13 | 1.48 | 1.50 | 1.55 | 2.83 ± 0.18 | 1.06 | 1.39 | 1.39 | 1.49 |
| VRR G\|S | 10 | 40.38 ± 4.04 | 1.06 | 1.11 | 1.12 | 1.15 | 17.02 ± 1.59 | 0.99 | 1.47 | 1.45 | 1.45 |
| VRR F\|P | 1 | 10.10 ± 0.44 | 3.09 | 3.77 | 3.72 | 3.79 | 4.56 ± 0.34 | 2.74 | 3.36 | 3.33 | 3.45 |
| VRR F\|P | 2 | 20.38 ± 0.69 | 2.73 | 3.39 | 3.29 | 3.37 | 8.90 ± 0.76 | 2.48 | 3.14 | 3.20 | 3.25 |
| VRR F\|P | 10 | 113.39 ± 4.49 | 1.63 | 2.81 | 2.78 | 2.83 | 48.74 ± 4.41 | 2.07 | 2.57 | 2.63 | 2.63 |
| VRR D\|D | 1 | 10.34 ± 0.27 | 2.15 | 2.77 | 2.74 | 3.03 | 5.87 ± 0.24 | 2.41 | 2.78 | 2.80 | 3.35 |
| VRR D\|D | 2 | 21.08 ± 1.14 | 1.71 | 2.22 | 2.20 | 2.21 | 12.34 ± 0.60 | 2.05 | 2.64 | 2.64 | 3.08 |
| VRR D\|D | 10 | 120.66 ± 14.31 | 1.34 | 2.12 | 2.11 | 2.53 | 68.40 ± 4.54 | 1.73 | 2.56 | 2.57 | 2.96 |
| VRR H\|S | 1 | 5.13 ± 0.17 | 1.10 | 1.38 | 1.38 | 1.48 | 2.64 ± 0.12 | 1.13 | 1.44 | 1.40 | 1.53 |
| VRR H\|S | 2 | 11.20 ± 0.57 | 1.12 | 1.52 | 1.52 | 1.56 | 5.52 ± 0.14 | 1.14 | 1.53 | 1.52 | 1.52 |
| VRR H\|S | 10 | 70.64 ± 3.80 | 1.19 | 1.32 | 1.40 | 1.42 | 32.92 ± 1.34 | 1.09 | 1.43 | 1.43 | 1.62 |
| VRR G\|P | 1 | 19.40 ± 0.86 | 2.34 | 3.96 | 3.98 | 4.15 | 10.51 ± 0.97 | 2.56 | 4.24 | 4.22 | 4.44 |
| VRR G\|P | 2 | 40.52 ± 2.37 | 2.35 | 3.71 | 3.68 | 3.72 | 21.22 ± 1.76 | 2.27 | 4.08 | 4.07 | 4.08 |
| VRR G\|P | 10 | 223.32 ± 19.78 | 2.01 | 3.14 | 3.21 | 3.43 | 114.99 ± 9.89 | 1.80 | 3.48 | 3.52 | 3.62 |
| VRR F\|D | 1 | 28.83 ± 1.86 | 2.13 | 3.03 | 3.03 | 4.22 | 14.51 ± 0.75 | 1.97 | 2.97 | 2.97 | 4.24 |
| VRR F\|D | 2 | 58.76 ± 4.46 | 1.91 | 2.68 | 2.66 | 3.41 | 30.62 ± 2.48 | 1.88 | 2.87 | 2.86 | 3.32 |
| VRR F\|D | 10 | 329.90 ± 21.45 | 1.48 | 3.65 | 3.66 | 4.00 | 174.28 ± 10.80 | 1.60 | 3.82 | 3.89 | 4.39 |
| VRR I\|S | 1 | 9.79 ± 0.66 | 1.18 | 1.71 | 1.70 | 1.74 | 4.96 ± 0.27 | 1.17 | 1.69 | 1.68 | 1.81 |
| VRR I\|S | 2 | 20.70 ± 1.07 | 1.14 | 1.76 | 1.74 | 1.80 | 10.61 ± 0.67 | 1.11 | 1.79 | 1.78 | 1.90 |
| VRR I\|S | 10 | 122.58 ± 4.18 | 1.07 | 1.68 | 1.66 | 1.71 | 60.27 ± 1.55 | 1.05 | 1.58 | 1.58 | 1.67 |
| VRR H\|P | 1 | 36.55 ± 2.10 | 2.32 | 4.07 | 4.09 | 4.26 | 19.35 ± 1.17 | 2.39 | 4.28 | 4.27 | 4.62 |
| VRR H\|P | 2 | 73.92 ± 6.99 | 2.30 | 3.59 | 3.65 | 3.78 | 38.26 ± 2.34 | 2.25 | 3.97 | 3.97 | 3.99 |
| VRR H\|P | 10 | 408.12 ± 25.64 | 1.82 | 3.72 | 3.79 | 3.64 | 213.68 ± 15.91 | 1.72 | 4.08 | 4.14 | 4.18 |
| VRR G\|D | 1 | 57.43 ± 4.10 | 2.29 | 3.55 | 3.49 | 3.58 | 28.49 ± 1.82 | 2.08 | 3.33 | 3.37 | 3.52 |
| VRR G\|D | 2 | 123.21 ± 10.78 | 2.24 | 3.06 | 3.07 | 3.46 | 58.73 ± 3.55 | 2.01 | 3.11 | 3.13 | 3.32 |
| VRR G\|D | 10 | 664.87 ± 43.84 | 1.93 | 3.29 | 3.46 | 3.60 | 311.89 ± 29.08 | 1.80 | 3.71 | 3.74 | 3.87 |
| VRR F\|F | 1 | 56.11 ± 3.33 | 1.60 | 2.60 | 2.58 | 2.70 | 29.77 ± 0.74 | 1.55 | 2.73 | 2.73 | 2.90 |
| VRR F\|F | 2 | 114.78 ± 7.10 | 1.55 | 2.34 | 2.32 | 2.25 | 61.59 ± 1.09 | 1.55 | 2.41 | 2.42 | 2.75 |
| VRR F\|F | 10 | 623.00 ± 37.68 | 1.37 | 2.65 | 2.64 | 2.78 | 332.14 ± 4.23 | 1.46 | 3.07 | 3.09 | 3.35 |
| VRR J\|S | 1 | 17.60 ± 1.07 | 1.16 | 1.89 | 1.92 | 2.11 | 8.66 ± 0.29 | 1.19 | 1.91 | 1.91 | 2.07 |
| VRR J\|S | 2 | 35.49 ± 1.76 | 1.07 | 1.86 | 1.86 | 2.05 | 17.72 ± 0.39 | 1.12 | 1.91 | 1.91 | 2.09 |
| VRR J\|S | 10 | 208.65 ± 7.87 | 1.05 | 1.78 | 1.80 | 2.01 | 100.91 ± 5.89 | 0.99 | 1.77 | 1.79 | 1.99 |
| VRR I\|P | 1 | 76.26 ± 0.25 | 2.88 | 5.06 | 4.98 | 5.34 | 38.39 ± 0.38 | 2.88 | 4.99 | 5.02 | 5.44 |
| VRR I\|P | 2 | 176.03 ± 43.74 | 3.32 | 5.19 | 5.16 | 5.79 | 77.52 ± 1.05 | 2.94 | 5.03 | 5.03 | 5.27 |
| VRR I\|P | 10 | 1011.50 ± 401.10 | 3.10 | 4.76 | 4.48 | 4.72 | 416.04 ± 9.81 | 2.56 | 4.06 | 4.16 | 4.80 |
| VRR H\|D | 1 | 124.45 ± 1.05 | 2.84 | 5.16 | 5.00 | 5.41 | 60.45 ± 0.15 | 2.65 | 4.73 | 4.69 | 5.12 |
| VRR H\|D | 2 | 253.92 ± 3.73 | 2.72 | 4.36 | 4.41 | 4.89 | 127.13 ± 10.85 | 2.77 | 4.49 | 4.49 | 4.44 |
| VRR H\|D | 10 | 1320.45 ± 12.50 | 2.44 | 4.53 | 4.58 | 4.96 | 682.44 ± 98.81 | 2.52 | 4.79 | 5.09 | 5.73 |
| VRR G\|F | 1 | 135.26 ± 0.87 | 1.76 | 4.47 | 4.39 | 4.59 | 68.54 ± 1.44 | 2.12 | 4.34 | 4.33 | 4.33 |
| VRR G\|F | 2 | 274.88 ± 3.01 | 1.83 | 3.69 | 3.69 | 3.76 | 137.86 ± 1.60 | 1.90 | 4.03 | 3.99 | 3.49 |
| VRR G\|F | 10 | 1449.83 ± 18.11 | 1.86 | 4.64 | 4.67 | 4.80 | 727.12 ± 7.89 | 1.74 | 5.02 | 5.04 | 5.22 |
| VRR K\|S | 1 | 28.54 ± 0.71 | 1.14 | 2.13 | 2.12 | 2.44 | 14.70 ± 0.25 | 1.18 | 2.12 | 2.13 | 2.46 |
| VRR K\|S | 2 | 54.15 ± 1.46 | 1.03 | 1.89 | 1.90 | 2.19 | 27.51 ± 1.39 | 1.03 | 1.96 | 1.97 | 2.23 |
| VRR K\|S | 10 | 308.14 ± 9.07 | 0.98 | 1.84 | 1.84 | 2.04 | 156.59 ± 11.61 | 0.93 | 1.96 | 1.93 | 2.14 |
| VRR J\|P | 1 | 121.53 ± 0.84 | 3.02 | 5.31 | 5.04 | 6.05 | 61.32 ± 0.73 | 2.97 | 5.34 | 5.34 | 6.03 |
| VRR J\|P | 2 | 249.36 ± 3.59 | 3.05 | 4.91 | 4.94 | 5.52 | 144.70 ± 44.36 | 3.54 | 6.19 | 5.94 | 7.15 |
| VRR J\|P | 10 | 1311.59 ± 15.12 | 2.73 | 4.50 | 4.50 | 5.08 | 845.01 ± 413.77 | 3.40 | 6.12 | 5.93 | 6.71 |
| VRR I\|D | 1 | 222.03 ± 1.43 | 3.55 | 6.33 | 5.07 | 6.76 | 107.00 ± 0.63 | 3.15 | 6.15 | 6.15 | 7.06 |
| VRR I\|D | 2 | 447.60 ± 3.70 | 3.28 | 6.07 | 5.47 | 5.75 | 215.53 ± 1.32 | 3.14 | 5.83 | 5.83 | 5.97 |
| VRR I\|D | 10 | 2292.82 ± 20.56 | 2.83 | 6.27 | 6.28 | 6.52 | 1108.26 ± 5.79 | 2.89 | 6.52 | 6.47 | 7.01 |
| VRR H\|F | 1 | 265.72 ± 1.43 | 2.52 | 5.67 | 5.65 | 6.00 | 129.34 ± 1.23 | 2.51 | 5.77 | 5.75 | 6.20 |
| VRR H\|F | 2 | 542.49 ± 2.24 | 2.31 | 5.53 | 5.55 | 5.88 | 275.42 ± 22.93 | 2.48 | 5.60 | 5.53 | 6.16 |
| VRR H\|F | 10 | 2789.84 ± 12.71 | 2.12 | 5.63 | 5.70 | 6.62 | 1475.76 ± 204.53 | 2.34 | 6.21 | 6.66 | 7.63 |
| VRR G\|G | 1 | 251.16 ± 1.12 | 1.74 | 4.63 | 4.56 | 4.25 | 126.82 ± 0.99 | 1.63 | 4.45 | 4.45 | 4.81 |
| VRR G\|G | 2 | 520.12 ± 20.43 | 1.33 | 4.30 | 4.31 | 4.34 | 258.52 ± 2.16 | 1.07 | 4.17 | 4.18 | 4.36 |
| VRR G\|G | 10 | 2727.50 ± 190.18 | 1.14 | 4.54 | 4.63 | 4.99 | 1356.35 ± 16.16 | 0.85 | 4.94 | 4.74 | 4.92 |
| HRR P\|P | 1 | 1.48 ± 0.03 | 1.17 | 1.47 | 1.55 | 1.62 | 0.66 ± 0.02 | 1.13 | 1.27 | 1.26 | 1.26 |
| HRR P\|P | 2 | 2.34 ± 0.10 | 1.19 | 1.44 | 1.44 | 1.44 | 1.11 ± 0.03 | 1.12 | 1.22 | 1.21 | 1.23 |
| HRR P\|P | 10 | 16.98 ± 0.29 | 1.00 | 1.03 | 1.08 | 0.99 | 6.71 ± 1.16 | 0.99 | 0.82 | 0.81 | 0.90 |
| HRR D\|P | 1 | 2.79 ± 0.03 | 1.01 | 1.41 | 1.41 | 1.41 | 1.58 ± 0.29 | 1.00 | 1.58 | 1.57 | 1.58 |
| HRR D\|P | 2 | 4.13 ± 0.08 | 1.01 | 1.31 | 1.30 | 1.30 | 2.16 ± 0.20 | 1.01 | 1.33 | 1.33 | 1.33 |
| HRR D\|P | 10 | 27.90 ± 1.21 | 1.00 | 1.16 | 1.15 | 1.22 | 10.71 ± 1.28 | 0.90 | 0.91 | 0.91 | 0.89 |
| HRR F\|P | 1 | 7.71 ± 0.59 | 1.33 | 1.83 | 1.87 | 1.84 | 4.13 ± 0.42 | 1.47 | 2.02 | 2.04 | 2.11 |
| HRR F\|P | 2 | 12.80 ± 1.44 | 1.39 | 1.94 | 1.95 | 2.03 | 6.68 ± 0.59 | 1.54 | 2.08 | 2.11 | 2.20 |
| HRR F\|P | 10 | 65.35 ± 5.76 | 1.27 | 1.89 | 1.87 | 1.89 | 30.27 ± 2.11 | 1.34 | 1.76 | 1.72 | 1.80 |
| HRR D\|D | 1 | 10.07 ± 0.62 | 1.41 | 2.17 | 2.16 | 2.14 | 4.75 ± 0.13 | 1.57 | 2.22 | 2.23 | 2.22 |
| HRR D\|D | 2 | 17.34 ± 1.15 | 1.59 | 2.39 | 2.38 | 2.28 | 7.89 ± 0.20 | 1.66 | 2.30 | 2.30 | 2.29 |
| HRR D\|D | 10 | 84.49 ± 3.97 | 1.36 | 2.07 | 2.06 | 2.01 | 35.48 ± 2.20 | 1.58 | 1.92 | 1.92 | 1.90 |
| HRR G\|P | 1 | 15.01 ± 0.61 | 1.48 | 2.15 | 2.17 | 2.20 | 7.15 ± 0.39 | 1.42 | 2.05 | 2.05 | 2.03 |
| HRR G\|P | 2 | 26.89 ± 1.07 | 1.41 | 2.39 | 2.38 | 2.46 | 12.47 ± 0.79 | 1.34 | 2.23 | 2.22 | 2.30 |
| HRR G\|P | 10 | 138.94 ± 10.24 | 1.28 | 2.42 | 2.39 | 2.50 | 61.03 ± 4.16 | 1.23 | 2.16 | 2.16 | 2.28 |
| HRR F\|D | 1 | 19.32 ± 1.25 | 1.40 | 1.74 | 1.75 | 2.21 | 9.75 ± 0.87 | 1.32 | 1.80 | 1.81 | 2.36 |
| HRR F\|D | 2 | 32.85 ± 2.47 | 1.40 | 2.05 | 2.03 | 2.44 | 16.40 ± 1.96 | 1.37 | 2.10 | 2.11 | 2.54 |
| HRR F\|D | 10 | 166.79 ± 11.79 | 1.36 | 2.36 | 2.36 | 2.71 | 84.28 ± 11.46 | 1.39 | 2.45 | 2.41 | 2.86 |
| HRR H\|P | 1 | 24.28 ± 1.12 | 1.35 | 2.04 | 2.03 | 2.01 | 12.56 ± 0.69 | 1.21 | 2.19 | 2.18 | 2.24 |
| HRR H\|P | 2 | 44.91 ± 4.20 | 1.39 | 2.14 | 2.29 | 2.31 | 22.13 ± 1.02 | 1.24 | 2.32 | 2.32 | 2.46 |
| HRR H\|P | 10 | 252.51 ± 28.52 | 1.34 | 2.75 | 2.76 | 2.84 | 117.92 ± 6.84 | 1.24 | 2.64 | 2.65 | 2.84 |
| HRR G\|D | 1 | 31.31 ± 2.17 | 1.24 | 1.79 | 1.79 | 2.25 | 15.85 ± 1.86 | 1.21 | 1.81 | 1.80 | 2.33 |
| HRR G\|D | 2 | 54.88 ± 4.22 | 1.31 | 2.09 | 2.03 | 2.51 | 27.18 ± 3.48 | 1.28 | 2.09 | 2.08 | 2.63 |
| HRR G\|D | 10 | 282.26 ± 25.40 | 1.15 | 2.43 | 2.43 | 2.79 | 138.13 ± 11.42 | 1.20 | 2.38 | 2.38 | 2.87 |
| HRR F\|F | 1 | 37.61 ± 4.48 | 1.14 | 1.33 | 1.32 | 1.85 | 20.35 ± 2.01 | 1.23 | 1.49 | 1.49 | 1.99 |
| HRR F\|F | 2 | 62.53 ± 9.00 | 1.23 | 1.62 | 1.62 | 2.17 | 32.97 ± 3.03 | 1.29 | 1.79 | 1.77 | 2.30 |
| HRR F\|F | 10 | 299.11 ± 36.10 | 1.26 | 1.81 | 1.83 | 2.13 | 150.17 ± 13.74 | 1.21 | 1.83 | 1.83 | 2.22 |
| HRR I\|P | 1 | 37.30 ± 2.53 | 1.20 | 2.09 | 2.09 | 2.23 | 20.55 ± 1.23 | 1.26 | 2.41 | 2.39 | 2.58 |
| HRR I\|P | 2 | 67.48 ± 4.58 | 1.21 | 2.19 | 2.18 | 2.42 | 37.14 ± 2.83 | 1.30 | 2.55 | 2.55 | 2.78 |
| HRR I\|P | 10 | 354.57 ± 17.40 | 1.15 | 2.40 | 2.41 | 2.69 | 188.78 ± 9.70 | 1.22 | 2.64 | 2.60 | 2.88 |
| HRR H\|D | 1 | 53.42 ± 5.05 | 1.17 | 1.74 | 1.74 | 2.37 | 25.49 ± 0.58 | 1.23 | 1.74 | 1.74 | 2.28 |
| HRR H\|D | 2 | 93.00 ± 10.26 | 1.22 | 2.00 | 1.81 | 2.61 | 43.94 ± 1.99 | 1.23 | 1.95 | 1.95 | 2.49 |
| HRR H\|D | 10 | 475.26 ± 50.03 | 1.22 | 2.13 | 2.23 | 2.70 | 222.78 ± 11.64 | 1.21 | 2.16 | 2.18 | 2.75 |
| HRR G\|F | 1 | 66.36 ± 6.82 | 1.22 | 1.60 | 1.60 | 1.99 | 32.07 ± 2.53 | 1.18 | 1.41 | 1.41 | 1.93 |
| HRR G\|F | 2 | 112.34 ± 12.39 | 1.33 | 1.91 | 1.92 | 2.45 | 53.18 ± 4.52 | 1.21 | 1.77 | 1.74 | 2.32 |
| HRR G\|F | 10 | 532.57 ± 53.23 | 1.40 | 2.14 | 2.16 | 2.87 | 265.86 ± 12.93 | 1.24 | 2.27 | 2.36 | 3.06 |
| HRR J\|P | 1 | 56.36 ± 3.89 | 1.26 | 2.06 | 2.01 | 2.39 | 27.64 ± 1.60 | 1.18 | 2.11 | 2.12 | 2.47 |
| HRR J\|P | 2 | 105.97 ± 7.00 | 1.32 | 2.03 | 2.04 | 2.47 | 49.40 ± 3.59 | 1.19 | 2.03 | 2.02 | 2.49 |
| HRR J\|P | 10 | 559.85 ± 19.11 | 1.28 | 2.04 | 2.14 | 2.56 | 260.10 ± 14.31 | 1.18 | 2.06 | 1.94 | 2.44 |
| HRR I\|D | 1 | 78.33 ± 7.98 | 1.23 | 1.90 | 1.88 | 2.18 | 39.61 ± 2.37 | 1.28 | 1.85 | 1.93 | 2.19 |
| HRR I\|D | 2 | 137.54 ± 14.89 | 1.25 | 2.04 | 2.03 | 2.28 | 68.91 ± 4.31 | 1.33 | 2.08 | 2.13 | 2.20 |
| HRR I\|D | 10 | 678.28 ± 72.54 | 1.23 | 2.26 | 2.24 | 2.76 | 344.16 ± 22.47 | 1.29 | 2.44 | 2.48 | 2.90 |
| HRR H\|F | 1 | 99.55 ± 5.23 | 1.18 | 1.80 | 1.76 | 2.78 | 47.83 ± 3.74 | 1.17 | 1.82 | 1.81 | 2.72 |
| HRR H\|F | 2 | 166.39 ± 8.23 | 1.25 | 1.99 | 1.92 | 2.93 | 81.04 ± 6.65 | 1.23 | 2.01 | 1.96 | 2.95 |
| HRR H\|F | 10 | 774.08 ± 41.52 | 1.29 | 2.66 | 2.72 | 3.65 | 390.62 ± 20.62 | 1.30 | 2.82 | 2.90 | 3.76 |
| HRR G\|G | 1 | 115.85 ± 15.51 | 1.17 | 1.85 | 1.84 | 2.65 | 62.03 ± 2.78 | 1.33 | 2.03 | 1.89 | 2.92 |
| HRR G\|G | 2 | 184.56 ± 22.60 | 1.22 | 1.95 | 1.93 | 2.68 | 100.31 ± 3.26 | 1.40 | 1.99 | 1.92 | 2.40 |
| HRR G\|G | 10 | 806.04 ± 86.33 | 1.26 | 2.62 | 2.58 | 2.98 | 445.48 ± 15.60 | 1.42 | 2.89 | 2.87 | 3.49 |
| VRR P\|S same | 1 | 0.34 ± 0.00 | 1.01 | 1.00 | 1.01 | 0.90 | 0.17 ± 0.01 | 1.01 | 1.01 | 1.03 | 1.03 |
| VRR P\|S same | 2 | 0.70 ± 0.01 | 1.02 | 1.03 | 1.37 | 1.35 | 0.38 ± 0.02 | 1.04 | 1.06 | 1.32 | 1.34 |
| VRR P\|S same | 10 | 6.99 ± 1.07 | 0.99 | 0.95 | 4.03 | 4.40 | 2.43 ± 0.30 | 0.98 | 1.06 | 3.25 | 3.33 |
| VRR D\|S same | 1 | 0.45 ± 0.01 | 0.90 | 0.92 | 0.99 | 0.99 | 0.24 ± 0.00 | 0.89 | 1.04 | 1.04 | 1.04 |
| VRR D\|S same | 2 | 0.95 ± 0.03 | 0.97 | 1.01 | 1.07 | 1.06 | 0.49 ± 0.01 | 0.93 | 1.06 | 1.15 | 1.16 |
| VRR D\|S same | 10 | 12.85 ± 0.48 | 0.97 | 0.98 | 2.43 | 2.55 | 4.69 ± 0.79 | 0.95 | 0.96 | 2.49 | 3.03 |
| VRR P\|P same | 1 | 0.58 ± 0.04 | 0.96 | 0.94 | 0.98 | 0.98 | 0.31 ± 0.01 | 1.05 | 1.07 | 1.08 | 1.06 |
| VRR P\|P same | 2 | 1.19 ± 0.08 | 0.97 | 0.95 | 1.08 | 1.13 | 0.66 ± 0.04 | 1.04 | 1.06 | 1.31 | 1.32 |
| VRR P\|P same | 10 | 15.91 ± 0.68 | 1.00 | 1.00 | 2.67 | 3.01 | 5.65 ± 1.09 | 1.02 | 0.96 | 2.50 | 3.07 |
| VRR F\|S same | 1 | 1.01 ± 0.04 | 0.99 | 0.92 | 1.02 | 1.04 | 0.48 ± 0.01 | 1.07 | 1.05 | 0.99 | 0.99 |
| VRR F\|S same | 2 | 1.94 ± 0.08 | 1.02 | 1.02 | 1.68 | 1.67 | 0.95 ± 0.04 | 1.00 | 1.00 | 1.68 | 1.67 |
| VRR F\|S same | 10 | 19.29 ± 1.27 | 1.01 | 0.99 | 3.12 | 3.41 | 7.92 ± 1.18 | 0.95 | 0.94 | 2.93 | 3.43 |
| VRR D\|P same | 1 | 0.88 ± 0.11 | 1.04 | 1.03 | 0.97 | 0.97 | 0.39 ± 0.02 | 1.00 | 1.00 | 0.95 | 0.95 |
| VRR D\|P same | 2 | 2.07 ± 0.16 | 0.99 | 1.00 | 1.43 | 1.43 | 0.94 ± 0.04 | 0.97 | 0.97 | 1.29 | 1.29 |
| VRR D\|P same | 10 | 26.69 ± 0.86 | 1.03 | 1.05 | 3.99 | 4.19 | 8.88 ± 1.66 | 1.01 | 0.91 | 2.84 | 3.50 |
| VRR G\|S same | 1 | 0.89 ± 0.03 | 0.96 | 0.86 | 0.95 | 0.98 | 0.46 ± 0.01 | 1.11 | 1.00 | 1.05 | 1.06 |
| VRR G\|S same | 2 | 2.02 ± 0.08 | 0.96 | 0.98 | 1.06 | 1.08 | 1.00 ± 0.05 | 1.00 | 1.00 | 1.16 | 1.16 |
| VRR G\|S same | 10 | 27.46 ± 0.57 | 0.95 | 1.00 | 2.63 | 2.65 | 11.20 ± 1.37 | 1.14 | 0.99 | 2.49 | 2.59 |
| VRR F\|P same | 1 | 2.12 ± 0.45 | 1.01 | 1.09 | 1.06 | 1.10 | 0.73 ± 0.00 | 1.05 | 1.07 | 1.02 | 1.02 |
| VRR F\|P same | 2 | 4.52 ± 0.17 | 0.96 | 0.98 | 1.58 | 1.59 | 1.60 ± 0.02 | 1.02 | 1.02 | 1.26 | 1.26 |
| VRR F\|P same | 10 | 47.56 ± 1.44 | 0.97 | 1.28 | 4.01 | 4.14 | 11.83 ± 0.76 | 0.99 | 0.66 | 2.27 | 2.42 |
| VRR D\|D same | 1 | 2.83 ± 0.48 | 1.06 | 1.02 | 1.05 | 1.06 | 0.83 ± 0.01 | 1.08 | 1.05 | 1.03 | 1.03 |
| VRR D\|D same | 2 | 5.68 ± 0.18 | 0.97 | 0.94 | 1.70 | 1.72 | 1.91 ± 0.04 | 1.04 | 1.01 | 1.32 | 1.34 |
| VRR D\|D same | 10 | 62.73 ± 3.95 | 1.22 | 1.45 | 5.02 | 4.97 | 16.04 ± 1.42 | 0.86 | 0.84 | 3.08 | 3.20 |
| VRR H\|S same | 1 | 1.86 ± 0.18 | 1.04 | 0.95 | 1.12 | 1.17 | 0.78 ± 0.05 | 0.87 | 0.95 | 1.02 | 1.02 |
| VRR H\|S same | 2 | 3.79 ± 0.26 | 1.04 | 1.01 | 1.47 | 1.52 | 1.63 ± 0.07 | 0.91 | 0.95 | 1.40 | 1.41 |
| VRR H\|S same | 10 | 37.31 ± 0.93 | 0.98 | 1.06 | 3.62 | 3.62 | 13.96 ± 2.46 | 0.89 | 0.86 | 2.89 | 3.06 |
| VRR G\|P same | 1 | 3.59 ± 0.52 | 1.02 | 1.02 | 1.04 | 1.08 | 1.13 ± 0.02 | 1.05 | 0.93 | 0.87 | 0.87 |
| VRR G\|P same | 2 | 6.99 ± 0.14 | 0.99 | 0.95 | 1.69 | 1.72 | 2.72 ± 0.12 | 1.01 | 0.91 | 1.56 | 1.61 |
| VRR G\|P same | 10 | 58.85 ± 4.76 | 0.86 | 1.50 | 4.69 | 4.81 | 25.55 ± 1.66 | 1.02 | 1.42 | 4.63 | 4.85 |
| VRR F\|D same | 1 | 4.50 ± 0.04 | 0.91 | 0.89 | 1.02 | 1.02 | 2.07 ± 0.03 | 1.25 | 1.13 | 1.16 | 1.15 |
| VRR F\|D same | 2 | 9.45 ± 0.13 | 0.97 | 0.96 | 1.79 | 1.84 | 4.29 ± 0.08 | 1.05 | 1.01 | 1.89 | 1.89 |
| VRR F\|D same | 10 | 91.64 ± 2.25 | 1.01 | 1.74 | 6.68 | 6.69 | 45.72 ± 8.18 | 0.94 | 1.81 | 7.10 | 7.48 |
| VRR I\|S same | 1 | 3.26 ± 0.52 | 0.92 | 1.00 | 1.00 | 1.00 | 1.41 ± 0.17 | 1.02 | 0.81 | 0.96 | 0.96 |
| VRR I\|S same | 2 | 7.06 ± 0.79 | 1.00 | 1.08 | 1.83 | 1.83 | 3.09 ± 0.27 | 0.97 | 0.99 | 1.69 | 1.71 |
| VRR I\|S same | 10 | 57.55 ± 3.44 | 0.92 | 1.21 | 3.24 | 3.10 | 22.89 ± 2.19 | 0.89 | 1.01 | 3.24 | 3.21 |
| VRR H\|P same | 1 | 5.84 ± 0.27 | 1.01 | 1.17 | 1.20 | 1.21 | 3.03 ± 0.14 | 1.03 | 1.39 | 1.34 | 1.36 |
| VRR H\|P same | 2 | 14.19 ± 0.67 | 0.97 | 1.24 | 2.17 | 2.17 | 6.88 ± 0.37 | 1.00 | 1.36 | 2.43 | 2.45 |
| VRR H\|P same | 10 | 126.20 ± 5.13 | 0.86 | 2.04 | 5.38 | 5.48 | 68.79 ± 4.47 | 1.00 | 2.37 | 7.77 | 7.91 |
| VRR G\|D same | 1 | 8.09 ± 0.32 | 1.08 | 1.19 | 1.18 | 1.17 | 4.14 ± 0.21 | 1.08 | 1.30 | 1.30 | 1.30 |
| VRR G\|D same | 2 | 18.52 ± 1.51 | 1.00 | 1.15 | 2.13 | 2.12 | 9.22 ± 0.15 | 1.03 | 1.28 | 2.45 | 2.46 |
| VRR G\|D same | 10 | 143.22 ± 25.94 | 0.96 | 1.41 | 5.54 | 5.63 | 67.70 ± 2.78 | 0.96 | 1.59 | 6.32 | 7.01 |
| VRR F\|F same | 1 | 9.13 ± 1.15 | 0.99 | 1.21 | 1.19 | 1.12 | 4.31 ± 0.16 | 1.02 | 1.23 | 1.26 | 1.25 |
| VRR F\|F same | 2 | 21.11 ± 1.27 | 0.99 | 1.21 | 2.19 | 2.23 | 10.08 ± 0.42 | 1.00 | 1.29 | 2.49 | 2.49 |
| VRR F\|F same | 10 | 183.49 ± 4.69 | 1.04 | 1.67 | 6.80 | 6.90 | 82.26 ± 6.61 | 1.02 | 1.72 | 7.70 | 8.10 |
| VRR J\|S same | 1 | 7.67 ± 0.29 | 1.07 | 1.19 | 1.47 | 1.42 | 3.52 ± 0.32 | 0.97 | 1.43 | 1.40 | 1.39 |
| VRR J\|S same | 2 | 15.61 ± 0.55 | 1.01 | 1.22 | 2.89 | 2.93 | 7.29 ± 0.57 | 0.97 | 1.40 | 2.90 | 2.88 |
| VRR J\|S same | 10 | 93.93 ± 3.73 | 0.89 | 1.34 | 4.75 | 4.88 | 47.22 ± 4.89 | 0.94 | 1.38 | 5.88 | 5.85 |
| VRR I\|P same | 1 | 9.47 ± 0.33 | 0.97 | 0.98 | 0.99 | 1.02 | 4.76 ± 0.21 | 1.05 | 1.08 | 0.98 | 0.97 |
| VRR I\|P same | 2 | 22.12 ± 1.21 | 0.97 | 0.95 | 2.64 | 2.58 | 10.67 ± 0.40 | 1.03 | 1.03 | 2.70 | 2.69 |
| VRR I\|P same | 10 | 161.77 ± 8.64 | 0.91 | 1.28 | 6.44 | 6.62 | 81.56 ± 4.25 | 1.01 | 1.43 | 7.86 | 8.02 |
| VRR H\|D same | 1 | 13.26 ± 0.47 | 1.02 | 1.06 | 1.04 | 1.04 | 6.34 ± 0.31 | 1.00 | 1.14 | 1.12 | 1.12 |
| VRR H\|D same | 2 | 31.40 ± 1.63 | 1.02 | 1.02 | 2.66 | 2.69 | 13.64 ± 0.46 | 0.99 | 1.01 | 2.59 | 2.60 |
| VRR H\|D same | 10 | 244.58 ± 8.03 | 1.16 | 1.46 | 8.39 | 8.44 | 104.85 ± 8.41 | 0.98 | 1.26 | 8.14 | 8.40 |
| VRR G\|F same | 1 | 15.48 ± 0.57 | 1.01 | 1.10 | 1.05 | 1.08 | 6.65 ± 0.21 | 0.95 | 1.08 | 1.10 | 1.10 |
| VRR G\|F same | 2 | 33.99 ± 2.00 | 1.01 | 0.99 | 2.37 | 2.38 | 15.03 ± 0.25 | 0.98 | 1.01 | 2.55 | 2.54 |
| VRR G\|F same | 10 | 244.95 ± 8.69 | 0.93 | 1.63 | 7.65 | 7.83 | 112.61 ± 5.73 | 1.02 | 1.74 | 8.83 | 9.05 |
| VRR K\|S same | 1 | 14.48 ± 1.29 | 0.97 | 2.25 | 2.24 | 2.27 | 7.41 ± 0.25 | 0.92 | 2.41 | 2.40 | 2.40 |
| VRR K\|S same | 2 | 28.85 ± 2.98 | 0.97 | 2.00 | 3.35 | 3.41 | 15.03 ± 0.93 | 0.97 | 2.28 | 3.89 | 3.91 |
| VRR K\|S same | 10 | 165.24 ± 13.44 | 0.92 | 1.57 | 6.35 | 6.32 | 94.69 ± 9.48 | 0.96 | 1.82 | 7.82 | 8.12 |
| VRR J\|P same | 1 | 16.59 ± 1.33 | 0.95 | 0.96 | 0.99 | 1.00 | 8.39 ± 0.61 | 1.00 | 0.98 | 0.97 | 0.97 |
| VRR J\|P same | 2 | 38.57 ± 3.33 | 0.99 | 1.07 | 2.86 | 2.88 | 18.82 ± 1.54 | 1.04 | 1.13 | 3.27 | 3.28 |
| VRR J\|P same | 10 | 283.36 ± 22.35 | 1.00 | 1.41 | 8.39 | 8.50 | 135.14 ± 7.75 | 1.01 | 1.35 | 8.68 | 8.65 |
| VRR I\|D same | 1 | 22.49 ± 2.59 | 1.01 | 1.00 | 1.06 | 1.07 | 9.24 ± 0.57 | 1.02 | 0.97 | 0.99 | 0.99 |
| VRR I\|D same | 2 | 48.14 ± 1.69 | 0.99 | 1.01 | 2.92 | 2.97 | 21.40 ± 1.30 | 1.00 | 1.05 | 2.94 | 2.94 |
| VRR I\|D same | 10 | 346.18 ± 5.18 | 1.00 | 1.65 | 9.30 | 9.38 | 157.83 ± 7.42 | 0.97 | 1.66 | 9.48 | 9.73 |
| VRR H\|F same | 1 | 25.90 ± 0.82 | 0.98 | 1.02 | 1.05 | 1.04 | 10.35 ± 0.81 | 0.96 | 0.98 | 0.95 | 0.94 |
| VRR H\|F same | 2 | 56.80 ± 2.17 | 1.00 | 1.06 | 2.40 | 2.40 | 24.86 ± 1.41 | 1.00 | 1.07 | 2.96 | 2.97 |
| VRR H\|F same | 10 | 392.55 ± 8.41 | 1.00 | 1.63 | 8.57 | 8.58 | 182.61 ± 11.57 | 0.97 | 1.86 | 10.07 | 10.41 |
| VRR G\|G same | 1 | 27.23 ± 1.40 | 1.05 | 1.02 | 1.05 | 1.06 | 11.31 ± 0.86 | 1.05 | 0.87 | 1.05 | 1.03 |
| VRR G\|G same | 2 | 59.11 ± 1.30 | 1.03 | 1.06 | 2.71 | 2.74 | 26.96 ± 1.35 | 1.06 | 1.03 | 3.06 | 3.06 |
| VRR G\|G same | 10 | 408.36 ± 9.11 | 1.03 | 1.73 | 9.52 | 9.40 | 194.39 ± 5.17 | 1.01 | 1.58 | 10.87 | 10.99 |
| HRR P\|P same | 1 | 0.84 ± 0.02 | 1.01 | 1.03 | 1.17 | 1.18 | 0.42 ± 0.01 | 1.01 | 1.08 | 1.20 | 1.20 |
| HRR P\|P same | 2 | 1.34 ± 0.01 | 1.01 | 0.99 | 1.31 | 1.34 | 0.68 ± 0.03 | 1.00 | 1.11 | 1.44 | 1.43 |
| HRR P\|P same | 10 | 14.83 ± 0.86 | 1.08 | 0.85 | 2.61 | 2.78 | 5.26 ± 0.78 | 0.99 | 0.98 | 2.42 | 2.97 |
| HRR D\|P same | 1 | 2.24 ± 0.13 | 0.98 | 1.62 | 2.08 | 2.09 | 1.10 ± 0.07 | 1.03 | 1.35 | 1.87 | 1.99 |
| HRR D\|P same | 2 | 3.11 ± 0.10 | 1.03 | 1.48 | 2.06 | 2.07 | 1.61 ± 0.18 | 1.00 | 1.28 | 2.20 | 2.25 |
| HRR D\|P same | 10 | 20.12 ± 0.69 | 0.98 | 1.04 | 2.95 | 3.15 | 9.18 ± 0.81 | 0.98 | 1.33 | 3.01 | 3.50 |
| HRR F\|P same | 1 | 3.85 ± 0.52 | 1.03 | 1.42 | 1.70 | 1.74 | 1.78 ± 0.07 | 1.03 | 1.56 | 1.89 | 1.87 |
| HRR F\|P same | 2 | 4.83 ± 0.14 | 1.01 | 1.26 | 1.63 | 1.63 | 2.42 ± 0.05 | 1.03 | 1.40 | 1.99 | 1.97 |
| HRR F\|P same | 10 | 29.50 ± 0.53 | 1.02 | 1.07 | 2.50 | 2.50 | 12.79 ± 0.72 | 0.98 | 0.94 | 2.55 | 2.70 |
| HRR D\|D same | 1 | 4.28 ± 0.41 | 0.97 | 1.38 | 1.60 | 1.45 | 1.95 ± 0.04 | 0.99 | 1.41 | 1.81 | 1.82 |
| HRR D\|D same | 2 | 5.23 ± 0.10 | 0.98 | 1.24 | 1.53 | 1.51 | 2.64 ± 0.20 | 1.00 | 1.40 | 1.91 | 1.94 |
| HRR D\|D same | 10 | 30.55 ± 0.48 | 1.01 | 1.14 | 2.41 | 2.51 | 13.52 ± 1.22 | 1.01 | 1.03 | 2.55 | 2.73 |
| HRR G\|P same | 1 | 5.72 ± 0.42 | 1.03 | 1.27 | 1.63 | 1.65 | 2.49 ± 0.10 | 0.99 | 1.30 | 1.81 | 1.84 |
| HRR G\|P same | 2 | 7.51 ± 0.13 | 1.00 | 1.21 | 1.77 | 1.80 | 3.48 ± 0.33 | 0.98 | 1.28 | 2.03 | 2.02 |
| HRR G\|P same | 10 | 40.97 ± 0.47 | 0.99 | 1.14 | 3.29 | 3.20 | 16.85 ± 1.40 | 0.94 | 1.01 | 3.04 | 3.13 |
| HRR F\|D same | 1 | 6.88 ± 0.37 | 0.98 | 1.21 | 1.47 | 1.47 | 3.10 ± 0.05 | 1.01 | 1.20 | 1.61 | 1.62 |
| HRR F\|D same | 2 | 8.90 ± 0.40 | 1.02 | 1.18 | 1.67 | 1.68 | 4.16 ± 0.27 | 0.99 | 1.13 | 1.74 | 1.76 |
| HRR F\|D same | 10 | 42.71 ± 0.36 | 0.98 | 1.21 | 3.08 | 3.01 | 18.06 ± 0.75 | 0.94 | 0.98 | 2.80 | 2.97 |
| HRR H\|P same | 1 | 8.69 ± 0.42 | 1.02 | 1.15 | 1.64 | 1.66 | 4.02 ± 0.09 | 1.01 | 1.13 | 1.65 | 1.65 |
| HRR H\|P same | 2 | 12.67 ± 0.63 | 1.02 | 1.17 | 1.93 | 1.94 | 5.77 ± 0.30 | 0.98 | 1.17 | 1.94 | 1.95 |
| HRR H\|P same | 10 | 64.96 ± 4.06 | 0.98 | 1.36 | 3.01 | 2.94 | 28.71 ± 2.71 | 0.82 | 1.27 | 3.26 | 3.46 |
| HRR G\|D same | 1 | 10.48 ± 0.77 | 1.02 | 1.09 | 1.37 | 1.38 | 5.18 ± 0.17 | 1.04 | 1.09 | 1.48 | 1.45 |
| HRR G\|D same | 2 | 14.43 ± 0.67 | 1.02 | 1.14 | 1.63 | 1.64 | 7.17 ± 0.41 | 1.01 | 1.19 | 1.84 | 1.81 |
| HRR G\|D same | 10 | 70.00 ± 2.81 | 1.01 | 1.38 | 2.81 | 2.86 | 29.43 ± 2.50 | 0.90 | 1.20 | 3.02 | 3.00 |
| HRR F\|F same | 1 | 10.64 ± 0.51 | 1.04 | 1.00 | 1.23 | 1.22 | 5.04 ± 0.15 | 0.99 | 0.98 | 1.34 | 1.32 |
| HRR F\|F same | 2 | 14.65 ± 0.43 | 1.04 | 1.09 | 1.52 | 1.53 | 6.91 ± 0.33 | 0.98 | 1.07 | 1.65 | 1.62 |
| HRR F\|F same | 10 | 71.48 ± 2.50 | 1.19 | 1.38 | 2.81 | 2.79 | 29.78 ± 1.67 | 0.80 | 1.18 | 2.90 | 2.82 |
| HRR I\|P same | 1 | 13.97 ± 0.83 | 1.04 | 1.18 | 1.87 | 1.95 | 7.11 ± 0.34 | 1.08 | 1.32 | 1.96 | 1.94 |
| HRR I\|P same | 2 | 21.60 ± 1.23 | 1.04 | 1.30 | 2.44 | 2.46 | 10.91 ± 0.65 | 1.05 | 1.41 | 2.67 | 2.65 |
| HRR I\|P same | 10 | 104.32 ± 6.24 | 1.01 | 1.37 | 4.29 | 4.27 | 52.96 ± 5.54 | 0.98 | 1.45 | 5.37 | 5.54 |
| HRR H\|D same | 1 | 16.05 ± 1.12 | 0.99 | 1.05 | 1.52 | 1.54 | 7.97 ± 0.56 | 1.01 | 1.23 | 1.61 | 1.60 |
| HRR H\|D same | 2 | 24.18 ± 2.81 | 1.04 | 1.19 | 2.00 | 1.99 | 11.63 ± 1.31 | 0.99 | 1.21 | 2.09 | 2.02 |
| HRR H\|D same | 10 | 107.44 ± 8.76 | 1.07 | 1.32 | 3.69 | 3.63 | 51.13 ± 4.77 | 0.95 | 1.38 | 4.20 | 4.27 |
| HRR G\|F same | 1 | 19.03 ± 0.38 | 1.03 | 1.08 | 1.46 | 1.47 | 9.10 ± 0.21 | 1.00 | 1.27 | 1.67 | 1.65 |
| HRR G\|F same | 2 | 27.78 ± 0.30 | 1.04 | 1.22 | 1.94 | 1.95 | 13.42 ± 0.77 | 0.99 | 1.42 | 2.17 | 2.16 |
| HRR G\|F same | 10 | 116.89 ± 4.24 | 1.01 | 1.43 | 3.74 | 3.71 | 58.46 ± 4.71 | 0.97 | 1.55 | 4.53 | 4.70 |
| HRR J\|P same | 1 | 22.17 ± 1.16 | 0.94 | 1.39 | 1.83 | 1.87 | 11.41 ± 0.23 | 0.97 | 1.64 | 2.14 | 2.12 |
| HRR J\|P same | 2 | 37.04 ± 2.30 | 0.97 | 1.58 | 2.73 | 2.67 | 18.83 ± 0.49 | 0.96 | 1.84 | 3.07 | 3.04 |
| HRR J\|P same | 10 | 196.76 ± 14.34 | 1.02 | 1.74 | 6.05 | 6.07 | 97.70 ± 2.53 | 0.92 | 1.80 | 6.40 | 6.31 |
| HRR I\|D same | 1 | 27.75 ± 2.16 | 0.98 | 1.33 | 1.91 | 1.96 | 14.14 ± 0.94 | 0.99 | 1.67 | 2.18 | 2.14 |
| HRR I\|D same | 2 | 43.23 ± 4.98 | 0.99 | 1.52 | 2.67 | 2.68 | 21.92 ± 1.38 | 0.98 | 1.85 | 2.98 | 2.96 |
| HRR I\|D same | 10 | 211.10 ± 28.44 | 1.01 | 1.78 | 5.68 | 5.71 | 101.35 ± 5.74 | 0.97 | 1.82 | 6.21 | 6.29 |
| HRR H\|F same | 1 | 31.47 ± 1.74 | 0.99 | 1.33 | 1.71 | 1.72 | 15.03 ± 0.84 | 1.00 | 1.55 | 1.99 | 1.97 |
| HRR H\|F same | 2 | 47.13 ± 4.09 | 1.01 | 1.47 | 2.36 | 2.36 | 23.49 ± 2.39 | 1.00 | 1.78 | 2.80 | 2.80 |
| HRR H\|F same | 10 | 221.85 ± 18.31 | 1.04 | 1.82 | 5.34 | 5.39 | 108.41 ± 9.01 | 1.00 | 1.85 | 6.27 | 6.57 |
| HRR G\|G same | 1 | 32.90 ± 2.90 | 1.05 | 1.29 | 1.64 | 1.64 | 14.77 ± 1.18 | 0.98 | 1.49 | 1.24 | 1.27 |
| HRR G\|G same | 2 | 48.52 ± 4.53 | 1.06 | 1.43 | 2.24 | 2.25 | 22.26 ± 3.13 | 0.99 | 1.66 | 1.75 | 1.79 |
| HRR G\|G same | 10 | 211.84 ± 26.41 | 1.03 | 1.71 | 4.86 | 4.87 | 103.16 ± 16.01 | 1.00 | 1.78 | 4.71 | 4.97 |

### 8.20 All rounds with 128-point batches (the same binaries)

Speedup over the original kernels, geometric mean over the kernels of each group, as in section 6.10
but timed with 128-point batches. GCC 15.2:

| round | kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| round 1 | VRR | 1.60 | 1.62 | 1.55 | 1.76 | 1.71 | 1.60 |
| round 1 | HRR | 1.06 | 1.06 | 1.01 | 1.14 | 1.12 | 1.04 |
| round 1 | VRR same-center | 1.00 | 0.99 | 0.98 | 1.05 | 1.00 | 0.97 |
| round 1 | HRR same-center | 1.00 | 1.00 | 0.97 | 1.02 | 1.01 | 0.96 |
| round 1 | **all** | 1.17 [0.90 .. 3.71] | 1.17 [0.90 .. 3.75] | 1.13 [0.83 .. 3.68] | 1.24 [0.93 .. 5.45] | 1.20 [0.95 .. 4.80] | 1.14 [0.86 .. 3.98] |
| round 2 | VRR | 2.73 | 2.68 | 2.70 | 2.86 | 2.77 | 2.63 |
| round 2 | HRR | 1.52 | 1.61 | 1.91 | 1.68 | 1.69 | 1.68 |
| round 2 | VRR same-center | 1.05 | 1.01 | 1.62 | 1.09 | 1.04 | 1.16 |
| round 2 | HRR same-center | 1.05 | 1.10 | 1.24 | 1.12 | 1.15 | 1.10 |
| round 2 | **all** | 1.51 [0.91 .. 8.40] | 1.51 [0.87 .. 7.73] | 1.85 [0.89 .. 8.18] | 1.59 [0.91 .. 10.02] | 1.57 [0.85 .. 9.09] | 1.58 [0.73 .. 9.21] |
| round 3 | VRR | 2.78 | 2.72 | 2.73 | 2.86 | 2.77 | 2.63 |
| round 3 | HRR | 1.51 | 1.62 | 1.91 | 1.67 | 1.68 | 1.70 |
| round 3 | VRR same-center | 1.04 | 1.72 | 4.89 | 1.11 | 1.82 | 4.15 |
| round 3 | HRR same-center | 1.29 | 1.52 | 2.69 | 1.48 | 1.86 | 2.83 |
| round 3 | **all** | 1.57 [0.92 .. 8.46] | 1.90 [0.98 .. 8.00] | 3.02 [0.98 .. 9.34] | 1.69 [0.95 .. 10.02] | 2.04 [1.05 .. 8.97] | 2.81 [0.93 .. 9.54] |
| round 4 (= round 5 Cartesian) | VRR | 2.93 | 2.84 | 2.77 | 3.01 | 2.87 | 2.74 |
| round 4 (= round 5 Cartesian) | HRR | 1.77 | 1.88 | 2.06 | 1.95 | 1.97 | 1.84 |
| round 4 (= round 5 Cartesian) | VRR same-center | 1.04 | 1.72 | 5.02 | 1.10 | 1.82 | 4.42 |
| round 4 (= round 5 Cartesian) | HRR same-center | 1.29 | 1.53 | 2.75 | 1.47 | 1.86 | 2.98 |
| round 4 (= round 5 Cartesian) | **all** | 1.65 [0.91 .. 8.95] | 1.99 [0.97 .. 8.33] | 3.12 [0.95 .. 9.28] | 1.77 [0.95 .. 10.22] | 2.13 [1.01 .. 7.73] | 2.97 [0.90 .. 9.81] |

clang 22.1:

| round | kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| round 1 | VRR | 1.72 | 1.64 | 1.51 | 1.79 | 1.70 | 1.58 |
| round 1 | HRR | 1.17 | 1.21 | 1.18 | 1.25 | 1.28 | 1.24 |
| round 1 | VRR same-center | 1.00 | 1.00 | 0.99 | 1.01 | 0.99 | 0.98 |
| round 1 | HRR same-center | 1.00 | 1.01 | 1.01 | 1.00 | 0.99 | 0.94 |
| round 1 | **all** | 1.21 [0.91 .. 3.13] | 1.21 [0.94 .. 3.42] | 1.17 [0.90 .. 3.30] | 1.25 [0.89 .. 3.27] | 1.22 [0.90 .. 3.03] | 1.18 [0.82 .. 2.74] |
| round 2 | VRR | 2.70 | 2.52 | 2.56 | 2.72 | 2.63 | 2.64 |
| round 2 | HRR | 1.68 | 1.89 | 2.11 | 1.79 | 1.93 | 1.99 |
| round 2 | VRR same-center | 1.10 | 1.10 | 1.58 | 1.09 | 1.09 | 1.23 |
| round 2 | HRR same-center | 1.17 | 1.21 | 1.34 | 1.22 | 1.28 | 1.23 |
| round 2 | **all** | 1.58 [0.89 .. 6.15] | 1.60 [0.92 .. 6.08] | 1.87 [0.85 .. 7.01] | 1.62 [0.73 .. 6.06] | 1.64 [0.89 .. 5.57] | 1.70 [0.67 .. 6.49] |
| round 3 | VRR | 2.68 | 2.53 | 2.55 | 2.72 | 2.63 | 2.64 |
| round 3 | HRR | 1.68 | 1.91 | 2.12 | 1.79 | 1.92 | 1.99 |
| round 3 | VRR same-center | 1.11 | 1.84 | 5.31 | 1.10 | 2.04 | 4.83 |
| round 3 | HRR same-center | 1.40 | 1.59 | 3.07 | 1.58 | 1.95 | 3.40 |
| round 3 | **all** | 1.64 [0.93 .. 6.08] | 1.98 [0.97 .. 6.31] | 3.18 [0.93 .. 10.43] | 1.71 [0.88 .. 6.06] | 2.15 [1.04 .. 5.73] | 3.15 [0.86 .. 10.33] |
| round 4 (= round 5 Cartesian) | VRR | 2.83 | 2.62 | 2.65 | 2.90 | 2.73 | 2.78 |
| round 4 (= round 5 Cartesian) | HRR | 1.98 | 2.21 | 2.46 | 2.10 | 2.26 | 2.31 |
| round 4 (= round 5 Cartesian) | VRR same-center | 1.09 | 1.85 | 5.39 | 1.10 | 2.04 | 5.09 |
| round 4 (= round 5 Cartesian) | HRR same-center | 1.38 | 1.59 | 3.11 | 1.59 | 1.96 | 3.61 |
| round 4 (= round 5 Cartesian) | **all** | 1.72 [0.92 .. 6.64] | 2.06 [1.01 .. 6.29] | 3.34 [0.90 .. 10.44] | 1.80 [0.88 .. 6.62] | 2.25 [1.06 .. 6.20] | 3.38 [0.86 .. 10.65] |

### 8.21 The original kernels, 128 vs 192 points, every kernel

Time per grid point with 128-point batches over the time with 192-point batches (> 1: faster with 192
points); section 6.11.

| kernel | GCC d n=1 | GCC d n=2 | GCC d n=10 | GCC f n=1 | GCC f n=2 | GCC f n=10 | clang d n=1 | clang d n=2 | clang d n=10 | clang f n=1 | clang f n=2 | clang f n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR P\|S | 1.09 | 1.03 | 1.01 | 1.01 | 1.02 | 1.04 | 1.03 | 1.03 | 1.00 | 1.06 | 1.01 | 1.01 |
| VRR D\|S | 0.94 | 0.93 | 1.05 | 0.91 | 0.96 | 0.95 | 1.01 | 1.07 | 1.05 | 1.06 | 1.10 | 0.95 |
| VRR P\|P | 0.99 | 0.95 | 1.09 | 0.99 | 1.01 | 0.95 | 0.95 | 1.01 | 1.06 | 1.16 | 1.06 | 0.99 |
| VRR F\|S | 1.05 | 0.98 | 0.98 | 1.01 | 1.01 | 1.01 | 1.02 | 0.96 | 0.94 | 1.03 | 1.03 | 0.86 |
| VRR D\|P | 1.00 | 1.02 | 0.86 | 1.00 | 1.02 | 1.02 | 0.99 | 0.98 | 1.07 | 1.20 | 1.14 | 1.02 |
| VRR G\|S | 1.00 | 1.01 | 0.95 | 1.00 | 1.02 | 0.97 | 1.00 | 1.02 | 1.06 | 1.04 | 1.01 | 0.96 |
| VRR F\|P | 1.00 | 1.03 | 1.07 | 1.00 | 1.02 | 0.98 | 0.92 | 0.91 | 0.92 | 1.06 | 1.12 | 1.11 |
| VRR D\|D | 1.03 | 1.06 | 1.10 | 0.99 | 1.01 | 0.93 | 1.08 | 1.11 | 1.13 | 0.97 | 0.97 | 0.98 |
| VRR H\|S | 1.02 | 1.03 | 0.98 | 1.02 | 1.02 | 0.95 | 1.02 | 1.02 | 1.04 | 1.00 | 1.02 | 0.96 |
| VRR G\|P | 1.01 | 1.08 | 1.20 | 0.98 | 1.02 | 0.97 | 1.01 | 1.03 | 1.14 | 0.93 | 1.03 | 1.05 |
| VRR F\|D | 1.03 | 1.04 | 1.07 | 1.01 | 1.04 | 0.98 | 0.96 | 0.99 | 0.98 | 0.97 | 0.95 | 0.92 |
| VRR I\|S | 1.01 | 0.99 | 1.05 | 1.01 | 1.00 | 0.94 | 1.03 | 1.02 | 1.07 | 1.00 | 1.02 | 1.00 |
| VRR H\|P | 1.04 | 1.04 | 1.06 | 1.02 | 1.04 | 1.09 | 1.03 | 1.04 | 1.04 | 1.03 | 1.04 | 1.04 |
| VRR G\|D | 1.04 | 1.05 | 1.04 | 0.81 | 0.83 | 0.86 | 0.97 | 0.96 | 1.00 | 1.03 | 1.01 | 1.01 |
| VRR F\|F | 0.84 | 0.93 | 1.00 | 1.05 | 1.05 | 1.08 | 1.11 | 1.12 | 1.10 | 1.03 | 1.03 | 1.04 |
| VRR J\|S | 1.00 | 1.02 | 1.08 | 1.01 | 1.04 | 0.99 | 0.94 | 0.97 | 0.98 | 1.03 | 1.06 | 1.06 |
| VRR I\|P | 1.03 | 1.19 | 1.32 | 0.87 | 0.93 | 0.99 | 1.00 | 1.12 | 1.18 | 1.01 | 1.03 | 1.03 |
| VRR H\|D | 0.99 | 1.00 | 1.01 | 0.99 | 1.00 | 1.00 | 1.00 | 0.99 | 1.00 | 1.00 | 0.97 | 0.95 |
| VRR G\|F | 1.04 | 1.02 | 1.01 | 1.00 | 1.00 | 1.00 | 1.08 | 1.03 | 1.01 | 1.00 | 1.02 | 1.05 |
| VRR K\|S | 1.03 | 1.03 | 1.05 | 1.02 | 1.05 | 0.97 | 0.99 | 1.05 | 1.11 | 1.04 | 1.06 | 1.02 |
| VRR J\|P | 1.01 | 1.07 | 1.11 | 1.05 | 1.02 | 1.01 | 1.00 | 0.99 | 1.00 | 1.00 | 0.86 | 0.79 |
| VRR I\|D | 1.06 | 1.03 | 1.01 | 1.20 | 1.01 | 0.90 | 1.00 | 1.09 | 1.16 | 1.00 | 1.00 | 1.02 |
| VRR H\|F | 1.00 | 1.00 | 1.01 | 0.89 | 0.95 | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 | 1.02 | 1.05 |
| VRR G\|G | 0.96 | 0.97 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.98 | 0.97 | 1.00 | 1.04 | 1.06 |
| HRR P\|P | 0.96 | 0.94 | 1.03 | 1.08 | 1.03 | 0.97 | 0.98 | 0.95 | 1.01 | 1.02 | 0.98 | 0.95 |
| HRR D\|P | 0.88 | 0.89 | 0.96 | 1.00 | 0.97 | 0.99 | 0.99 | 1.01 | 0.98 | 0.90 | 0.97 | 0.91 |
| HRR F\|P | 0.89 | 0.96 | 0.99 | 0.93 | 0.91 | 0.84 | 1.07 | 1.05 | 1.03 | 0.94 | 0.97 | 0.97 |
| HRR D\|D | 0.97 | 1.02 | 1.05 | 0.93 | 0.96 | 1.00 | 0.95 | 0.95 | 1.01 | 0.91 | 0.91 | 0.97 |
| HRR G\|P | 1.05 | 1.06 | 1.15 | 0.91 | 0.96 | 0.98 | 0.96 | 0.95 | 1.00 | 0.99 | 1.03 | 1.07 |
| HRR F\|D | 1.13 | 1.13 | 1.37 | 0.95 | 1.02 | 0.99 | 1.11 | 1.06 | 1.20 | 1.04 | 1.02 | 0.94 |
| HRR H\|P | 1.11 | 1.09 | 1.22 | 0.99 | 0.97 | 0.94 | 1.12 | 1.09 | 1.11 | 0.95 | 0.94 | 0.92 |
| HRR G\|D | 1.38 | 1.27 | 1.14 | 1.02 | 1.02 | 0.99 | 1.33 | 1.21 | 1.08 | 1.02 | 1.05 | 1.07 |
| HRR F\|F | 1.44 | 1.32 | 1.14 | 1.02 | 1.05 | 1.03 | 1.23 | 1.13 | 1.05 | 0.97 | 0.97 | 1.01 |
| HRR I\|P | 1.16 | 1.13 | 1.08 | 0.99 | 1.02 | 1.04 | 1.11 | 1.08 | 1.03 | 1.00 | 1.01 | 1.06 |
| HRR H\|D | 1.49 | 1.35 | 1.12 | 1.00 | 1.02 | 1.05 | 1.28 | 1.16 | 1.03 | 1.04 | 1.02 | 1.03 |
| HRR G\|F | 1.32 | 1.26 | 1.15 | 1.05 | 1.04 | 1.05 | 1.27 | 1.15 | 1.06 | 1.07 | 1.08 | 1.06 |
| HRR J\|P | 1.20 | 1.12 | 1.05 | 1.00 | 1.02 | 1.01 | 1.13 | 1.05 | 1.00 | 1.02 | 1.04 | 1.05 |
| HRR I\|D | 1.30 | 1.24 | 1.12 | 1.04 | 1.04 | 1.04 | 1.31 | 1.21 | 1.05 | 1.00 | 1.00 | 1.00 |
| HRR H\|F | 1.35 | 1.30 | 1.17 | 1.01 | 1.05 | 1.03 | 1.31 | 1.20 | 1.07 | 1.08 | 1.07 | 1.07 |
| HRR G\|G | 1.42 | 1.36 | 1.23 | 1.04 | 1.03 | 1.05 | 1.21 | 1.22 | 1.23 | 0.90 | 0.89 | 0.90 |
| VRR P\|S same | 0.98 | 1.03 | 1.03 | 0.99 | 1.02 | 1.12 | 0.97 | 1.03 | 0.99 | 1.00 | 1.00 | 1.10 |
| VRR D\|S same | 0.97 | 0.98 | 1.02 | 0.98 | 1.01 | 0.97 | 1.06 | 1.03 | 1.03 | 1.06 | 1.09 | 0.95 |
| VRR P\|P same | 1.01 | 0.94 | 0.97 | 1.08 | 1.04 | 0.90 | 1.05 | 1.06 | 1.05 | 1.10 | 1.05 | 1.03 |
| VRR F\|S same | 0.93 | 0.94 | 1.01 | 0.94 | 0.98 | 1.08 | 0.94 | 0.96 | 1.05 | 1.04 | 1.03 | 1.09 |
| VRR D\|P same | 0.90 | 0.98 | 0.93 | 1.06 | 1.07 | 1.07 | 0.95 | 1.10 | 1.02 | 1.06 | 1.14 | 1.05 |
| VRR G\|S same | 0.98 | 1.04 | 0.94 | 1.07 | 1.13 | 1.07 | 0.93 | 0.99 | 1.00 | 1.11 | 1.06 | 0.95 |
| VRR F\|P same | 0.64 | 0.96 | 0.90 | 1.09 | 1.08 | 0.85 | 0.65 | 0.88 | 0.83 | 1.03 | 1.10 | 0.99 |
| VRR D\|D same | 0.55 | 0.93 | 0.89 | 1.05 | 1.07 | 0.89 | 0.57 | 0.84 | 0.76 | 1.04 | 1.03 | 0.77 |
| VRR H\|S same | 0.95 | 0.96 | 0.91 | 1.11 | 1.09 | 1.11 | 0.91 | 1.00 | 0.96 | 1.06 | 1.10 | 1.08 |
| VRR G\|P same | 0.86 | 1.10 | 1.15 | 1.18 | 1.20 | 0.94 | 0.87 | 1.08 | 1.18 | 1.00 | 1.12 | 0.79 |
| VRR F\|D same | 1.58 | 1.56 | 1.36 | 0.92 | 1.00 | 0.69 | 1.72 | 1.61 | 1.31 | 0.84 | 0.96 | 0.64 |
| VRR I\|S same | 0.97 | 1.02 | 0.89 | 1.04 | 1.02 | 0.79 | 0.92 | 1.01 | 0.98 | 1.04 | 1.02 | 0.89 |
| VRR H\|P same | 1.62 | 1.45 | 1.26 | 0.86 | 0.97 | 0.73 | 1.87 | 1.56 | 1.34 | 0.91 | 0.92 | 0.69 |
| VRR G\|D same | 2.22 | 2.07 | 1.63 | 0.93 | 0.97 | 0.97 | 2.06 | 1.81 | 1.59 | 0.92 | 1.00 | 1.04 |
| VRR F\|F same | 2.35 | 2.27 | 1.79 | 0.94 | 1.01 | 0.95 | 2.40 | 2.00 | 1.55 | 0.93 | 1.01 | 1.06 |
| VRR J\|S same | 1.03 | 1.07 | 1.20 | 1.02 | 1.06 | 0.86 | 0.76 | 0.83 | 0.95 | 0.99 | 1.06 | 1.00 |
| VRR I\|P same | 1.74 | 1.55 | 1.36 | 0.97 | 1.00 | 0.92 | 1.99 | 1.65 | 1.44 | 0.91 | 0.96 | 1.04 |
| VRR H\|D same | 2.28 | 2.02 | 1.68 | 1.06 | 1.10 | 1.01 | 2.57 | 2.06 | 1.55 | 1.01 | 1.09 | 1.12 |
| VRR G\|F same | 2.43 | 2.29 | 1.86 | 1.20 | 1.16 | 1.03 | 2.76 | 2.34 | 1.83 | 1.16 | 1.13 | 1.13 |
| VRR K\|S same | 0.99 | 1.05 | 1.21 | 0.98 | 1.00 | 0.90 | 1.04 | 1.08 | 1.18 | 0.98 | 0.97 | 0.94 |
| VRR J\|P same | 1.85 | 1.60 | 1.37 | 1.00 | 1.05 | 1.01 | 1.94 | 1.62 | 1.32 | 1.02 | 1.05 | 1.10 |
| VRR I\|D same | 2.16 | 1.97 | 1.63 | 1.22 | 1.15 | 1.04 | 2.38 | 2.18 | 1.69 | 1.26 | 1.17 | 1.14 |
| VRR H\|F same | 2.50 | 2.37 | 1.89 | 1.29 | 1.16 | 1.05 | 2.61 | 2.33 | 1.87 | 1.28 | 1.16 | 1.09 |
| VRR G\|G same | 2.66 | 2.38 | 1.93 | 1.31 | 1.17 | 1.04 | 2.65 | 2.40 | 1.94 | 1.23 | 1.11 | 1.05 |
| HRR P\|P same | 1.02 | 1.03 | 1.04 | 1.00 | 1.05 | 0.87 | 1.01 | 1.04 | 0.98 | 1.03 | 1.08 | 0.92 |
| HRR D\|P same | 0.89 | 0.88 | 1.06 | 0.99 | 1.00 | 0.99 | 0.92 | 0.97 | 1.07 | 0.93 | 0.93 | 1.03 |
| HRR F\|P same | 0.63 | 0.84 | 0.98 | 1.03 | 1.06 | 1.08 | 0.83 | 0.91 | 1.00 | 0.86 | 0.88 | 0.98 |
| HRR D\|D same | 0.77 | 0.88 | 0.96 | 0.95 | 0.96 | 0.98 | 0.90 | 0.92 | 0.99 | 0.90 | 0.86 | 0.96 |
| HRR G\|P same | 0.95 | 1.01 | 0.98 | 0.87 | 0.91 | 0.96 | 0.98 | 1.05 | 0.99 | 0.91 | 0.93 | 0.97 |
| HRR F\|D same | 1.33 | 1.30 | 1.01 | 0.78 | 0.84 | 0.96 | 1.40 | 1.28 | 1.03 | 0.91 | 0.90 | 0.97 |
| HRR H\|P same | 1.37 | 1.27 | 0.93 | 0.86 | 0.88 | 0.93 | 1.44 | 1.28 | 1.04 | 0.92 | 0.94 | 0.96 |
| HRR G\|D same | 1.85 | 1.60 | 0.98 | 0.95 | 0.96 | 0.92 | 1.89 | 1.62 | 1.07 | 0.97 | 0.95 | 0.91 |
| HRR F\|F same | 2.10 | 1.81 | 1.02 | 1.01 | 0.99 | 0.90 | 2.15 | 1.81 | 1.13 | 1.00 | 0.99 | 0.93 |
| HRR I\|P same | 1.58 | 1.46 | 1.25 | 1.00 | 1.02 | 0.92 | 1.54 | 1.41 | 1.24 | 0.97 | 0.96 | 0.85 |
| HRR H\|D same | 2.16 | 1.85 | 1.33 | 1.03 | 0.99 | 0.91 | 2.16 | 1.81 | 1.32 | 1.01 | 1.00 | 0.90 |
| HRR G\|F same | 2.40 | 2.03 | 1.34 | 1.07 | 1.04 | 0.89 | 2.27 | 1.87 | 1.28 | 0.98 | 0.94 | 0.85 |
| HRR J\|P same | 1.71 | 1.48 | 1.33 | 1.04 | 1.04 | 0.85 | 1.69 | 1.44 | 1.18 | 0.99 | 0.99 | 0.96 |
| HRR I\|D same | 2.23 | 1.86 | 1.39 | 1.06 | 1.01 | 0.93 | 2.05 | 1.68 | 1.22 | 1.02 | 1.00 | 0.94 |
| HRR H\|F same | 1.58 | 1.47 | 1.30 | 1.09 | 1.06 | 0.90 | 2.27 | 1.87 | 1.25 | 1.05 | 0.97 | 0.87 |
| HRR G\|G same | 1.60 | 1.49 | 1.30 | 1.05 | 1.06 | 0.89 | 2.35 | 1.94 | 1.34 | 1.11 | 1.06 | 0.94 |

### 8.22 The original kernels at 128 points vs the fastest round 5 kernel at 192 points, every pair

Time per grid point of the faster original kernel (VRR or HRR) at 128 points over that of the fastest
round 5 kernel (PURE, VRR or HRR) at 192 points; section 6.11.

| pair | center | GCC d n=1 | GCC d n=2 | GCC d n=10 | GCC f n=1 | GCC f n=2 | GCC f n=10 | clang d n=1 | clang d n=2 | clang d n=10 | clang f n=1 | clang f n=2 | clang f n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | diff | 1.05 | 1.08 | 1.41 | 1.07 | 1.08 | 1.99 | 1.08 | 1.06 | 1.83 | 1.13 | 1.09 | 1.89 |
| D\|S | diff | 1.09 | 1.11 | 1.43 | 1.05 | 1.07 | 1.34 | 1.03 | 1.09 | 1.20 | 1.15 | 1.17 | 1.67 |
| P\|P | diff | 1.26 | 1.39 | 1.53 | 1.28 | 1.21 | 1.68 | 1.30 | 1.22 | 1.25 | 1.28 | 1.21 | 1.79 |
| F\|S | diff | 1.23 | 1.22 | 1.36 | 1.21 | 1.24 | 1.65 | 1.18 | 1.20 | 1.60 | 1.19 | 1.19 | 1.80 |
| D\|P | diff | 1.49 | 1.21 | 1.44 | 1.52 | 1.19 | 1.19 | 1.98 | 1.49 | 1.27 | 2.06 | 1.41 | 1.51 |
| G\|S | diff | 1.31 | 1.57 | 1.98 | 1.28 | 1.36 | 1.83 | 1.35 | 1.69 | 1.98 | 1.45 | 1.55 | 1.68 |
| F\|P | diff | 1.91 | 1.53 | 2.09 | 1.79 | 1.49 | 1.85 | 3.11 | 2.47 | 2.37 | 2.94 | 2.25 | 2.25 |
| D\|D | diff | 2.46 | 1.98 | 2.62 | 2.36 | 2.00 | 2.18 | 2.58 | 2.74 | 3.03 | 2.61 | 2.25 | 2.48 |
| H\|S | diff | 1.59 | 2.23 | 2.77 | 1.56 | 1.91 | 2.57 | 1.43 | 1.99 | 2.89 | 1.49 | 1.86 | 2.55 |
| G\|P | diff | 2.23 | 1.87 | 3.21 | 2.07 | 1.71 | 2.37 | 3.11 | 3.10 | 4.36 | 2.85 | 2.73 | 3.77 |
| F\|D | diff | 2.20 | 2.09 | 4.19 | 1.89 | 1.89 | 2.55 | 3.47 | 3.49 | 5.31 | 2.86 | 2.77 | 3.79 |
| I\|S | diff | 1.88 | 2.84 | 4.09 | 1.95 | 2.60 | 3.29 | 1.67 | 2.78 | 4.39 | 1.78 | 2.59 | 3.07 |
| H\|P | diff | 2.59 | 1.99 | 4.20 | 2.21 | 1.89 | 3.29 | 3.29 | 3.72 | 6.72 | 2.94 | 3.19 | 5.08 |
| G\|D | diff | 2.42 | 2.41 | 4.25 | 1.93 | 2.03 | 3.83 | 3.05 | 3.92 | 5.77 | 2.41 | 3.23 | 6.01 |
| F\|F | diff | 2.45 | 2.34 | 3.93 | 1.90 | 2.02 | 3.65 | 2.30 | 3.45 | 5.02 | 1.95 | 3.02 | 5.43 |
| J\|S | diff | 2.31 | 3.49 | 5.12 | 2.29 | 3.36 | 4.11 | 1.95 | 3.30 | 5.08 | 2.19 | 3.34 | 4.34 |
| I\|P | diff | 2.40 | 2.42 | 5.12 | 2.17 | 2.26 | 4.72 | 2.99 | 3.39 | 6.72 | 2.77 | 3.41 | 7.28 |
| H\|D | diff | 2.63 | 2.67 | 4.60 | 1.86 | 2.10 | 4.67 | 3.04 | 3.47 | 6.53 | 2.53 | 3.00 | 6.29 |
| G\|F | diff | 4.12 | 3.57 | 5.20 | 3.41 | 3.11 | 5.02 | 2.90 | 3.97 | 6.65 | 2.20 | 3.43 | 6.60 |
| K\|S | diff | 2.85 | 3.80 | 6.34 | 2.33 | 3.70 | 5.02 | 2.44 | 3.62 | 6.26 | 2.48 | 3.68 | 5.60 |
| J\|P | diff | 2.93 | 2.39 | 5.58 | 2.48 | 2.28 | 5.56 | 3.46 | 3.55 | 7.13 | 2.74 | 3.29 | 7.77 |
| I\|D | diff | 3.97 | 2.95 | 5.46 | 3.68 | 3.17 | 5.77 | 3.31 | 4.00 | 7.39 | 2.65 | 3.13 | 6.88 |
| H\|F | diff | 4.26 | 3.50 | 4.14 | 3.20 | 3.10 | 3.84 | 3.37 | 3.54 | 5.58 | 2.61 | 3.10 | 4.88 |
| G\|G | diff | 3.62 | 3.59 | 4.92 | 2.97 | 2.72 | 4.27 | 2.90 | 2.93 | 4.67 | 2.90 | 2.90 | 4.99 |
| P\|S | same | 1.02 | 1.18 | 3.79 | 1.03 | 1.31 | 3.55 | 1.04 | 1.41 | 5.23 | 1.01 | 1.37 | 3.67 |
| D\|S | same | 1.33 | 1.07 | 2.60 | 1.20 | 1.09 | 2.26 | 1.25 | 1.11 | 2.84 | 1.25 | 1.29 | 2.48 |
| P\|P | same | 0.96 | 1.10 | 2.58 | 1.15 | 1.23 | 2.68 | 0.95 | 1.19 | 2.75 | 1.12 | 1.39 | 2.96 |
| F\|S | same | 1.59 | 1.58 | 3.43 | 1.38 | 2.44 | 10.07 | 2.50 | 2.00 | 4.04 | 2.34 | 2.12 | 4.12 |
| D\|P | same | 0.97 | 1.49 | 3.41 | 0.92 | 1.37 | 3.34 | 0.97 | 1.60 | 3.80 | 1.01 | 1.49 | 3.73 |
| G\|S | same | 1.38 | 1.38 | 2.40 | 1.14 | 1.53 | 3.03 | 1.19 | 1.22 | 2.95 | 1.34 | 1.52 | 2.96 |
| F\|P | same | 0.81 | 1.52 | 2.42 | 1.24 | 1.59 | 2.69 | 0.86 | 1.61 | 2.82 | 1.03 | 1.55 | 2.52 |
| D\|D | same | 0.86 | 1.64 | 2.34 | 1.08 | 1.50 | 2.73 | 0.96 | 1.84 | 2.78 | 1.05 | 1.71 | 2.89 |
| H\|S | same | 1.55 | 1.73 | 3.22 | 1.37 | 1.72 | 3.42 | 1.75 | 1.88 | 3.63 | 1.32 | 2.13 | 3.67 |
| G\|P | same | 1.20 | 1.99 | 3.01 | 1.04 | 1.70 | 3.21 | 1.49 | 2.41 | 3.75 | 1.02 | 1.88 | 3.67 |
| F\|D | same | 1.75 | 2.22 | 3.01 | 1.03 | 1.56 | 3.03 | 2.54 | 2.94 | 3.84 | 1.10 | 1.89 | 3.72 |
| I\|S | same | 1.82 | 2.00 | 3.56 | 1.86 | 2.12 | 2.47 | 1.88 | 2.20 | 3.24 | 1.68 | 2.46 | 3.21 |
| H\|P | same | 2.53 | 2.86 | 3.44 | 1.20 | 1.85 | 2.81 | 3.41 | 3.31 | 3.49 | 1.71 | 2.31 | 3.53 |
| G\|D | same | 2.39 | 2.65 | 3.42 | 1.08 | 1.70 | 2.37 | 3.51 | 3.63 | 3.63 | 1.42 | 2.05 | 3.41 |
| F\|F | same | 3.58 | 3.72 | 3.54 | 1.38 | 1.90 | 2.65 | 5.20 | 4.62 | 3.83 | 1.86 | 2.44 | 3.58 |
| J\|S | same | 3.20 | 3.60 | 5.24 | 2.82 | 3.63 | 4.14 | 3.12 | 3.68 | 5.12 | 3.08 | 4.46 | 6.28 |
| I\|P | same | 3.07 | 3.72 | 4.66 | 1.53 | 2.67 | 4.15 | 4.80 | 5.04 | 5.23 | 2.14 | 3.87 | 6.03 |
| H\|D | same | 2.79 | 3.58 | 4.36 | 1.32 | 2.18 | 3.51 | 4.67 | 5.14 | 5.12 | 1.80 | 2.87 | 5.06 |
| G\|F | same | 2.90 | 3.61 | 4.20 | 1.31 | 1.93 | 3.09 | 4.39 | 4.97 | 5.42 | 1.47 | 2.48 | 4.77 |
| K\|S | same | 3.71 | 4.33 | 7.04 | 3.54 | 4.48 | 5.21 | 5.50 | 5.90 | 8.09 | 4.83 | 6.47 | 9.55 |
| J\|P | same | 4.08 | 4.77 | 6.22 | 2.06 | 3.22 | 4.64 | 6.88 | 7.11 | 8.41 | 3.29 | 5.08 | 7.53 |
| I\|D | same | 3.44 | 3.93 | 5.81 | 1.51 | 2.23 | 4.64 | 5.09 | 5.71 | 7.38 | 2.37 | 3.65 | 5.99 |
| H\|F | same | 3.37 | 3.58 | 5.75 | 1.42 | 2.68 | 4.49 | 4.75 | 4.96 | 7.02 | 1.86 | 3.12 | 5.36 |
| G\|G | same | 4.45 | 4.59 | 6.20 | 1.88 | 3.37 | 4.64 | 5.83 | 5.83 | 8.37 | 2.35 | 3.28 | 5.34 |

### 8.23 The original kernels at 192 points vs the fastest round 5 kernel at 192 points, every pair

| pair | center | GCC d n=1 | GCC d n=2 | GCC d n=10 | GCC f n=1 | GCC f n=2 | GCC f n=10 | clang d n=1 | clang d n=2 | clang d n=10 | clang f n=1 | clang f n=2 | clang f n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | diff | 1.12 | 1.03 | 1.44 | 1.05 | 1.03 | 1.99 | 1.02 | 1.06 | 1.73 | 1.06 | 1.10 | 1.83 |
| D\|S | diff | 1.07 | 1.04 | 1.43 | 1.01 | 1.02 | 1.41 | 0.94 | 0.99 | 1.05 | 1.03 | 1.02 | 1.68 |
| P\|P | diff | 1.28 | 1.25 | 1.44 | 1.28 | 1.29 | 1.71 | 1.23 | 1.22 | 1.15 | 1.21 | 1.15 | 1.86 |
| F\|S | diff | 1.13 | 1.14 | 1.41 | 1.12 | 1.13 | 1.61 | 1.13 | 1.17 | 1.55 | 1.15 | 1.15 | 1.74 |
| D\|P | diff | 1.54 | 1.34 | 1.56 | 1.51 | 1.20 | 1.21 | 2.12 | 1.43 | 1.35 | 2.13 | 1.48 | 1.58 |
| G\|S | diff | 1.27 | 1.47 | 1.79 | 1.27 | 1.32 | 1.89 | 1.38 | 1.72 | 1.91 | 1.38 | 1.49 | 1.75 |
| F\|P | diff | 2.09 | 1.58 | 2.09 | 1.90 | 1.43 | 1.84 | 3.09 | 2.46 | 2.34 | 3.31 | 2.58 | 2.65 |
| D\|D | diff | 2.48 | 2.03 | 2.51 | 2.47 | 2.09 | 2.22 | 2.78 | 2.90 | 3.13 | 2.59 | 2.14 | 2.50 |
| H\|S | diff | 1.53 | 2.11 | 2.48 | 1.56 | 1.90 | 2.61 | 1.53 | 2.16 | 2.97 | 1.44 | 1.85 | 2.66 |
| G\|P | diff | 2.18 | 1.86 | 2.76 | 2.22 | 1.79 | 2.50 | 3.11 | 2.99 | 3.94 | 2.94 | 2.70 | 3.72 |
| F\|D | diff | 2.04 | 1.90 | 3.06 | 2.07 | 2.00 | 2.72 | 3.13 | 3.27 | 4.60 | 3.25 | 3.04 | 4.29 |
| I\|S | diff | 1.91 | 2.88 | 3.98 | 1.98 | 2.58 | 3.13 | 1.89 | 2.96 | 4.13 | 1.87 | 2.64 | 3.36 |
| H\|P | diff | 2.32 | 1.85 | 3.52 | 2.26 | 1.87 | 3.60 | 3.06 | 3.41 | 5.93 | 3.10 | 3.34 | 5.59 |
| G\|D | diff | 1.78 | 1.94 | 3.86 | 1.95 | 2.01 | 4.03 | 2.21 | 2.90 | 4.98 | 2.30 | 2.96 | 5.66 |
| F\|F | diff | 1.71 | 1.80 | 3.51 | 1.87 | 1.97 | 3.61 | 2.01 | 3.25 | 5.01 | 2.04 | 3.16 | 5.27 |
| J\|S | diff | 2.26 | 3.42 | 4.84 | 2.28 | 3.22 | 4.27 | 2.05 | 3.31 | 4.93 | 2.12 | 3.28 | 4.42 |
| I\|P | diff | 2.06 | 2.18 | 4.84 | 2.14 | 2.19 | 4.58 | 2.70 | 3.14 | 6.44 | 2.86 | 3.51 | 7.12 |
| H\|D | diff | 1.79 | 1.99 | 4.09 | 1.79 | 2.06 | 4.39 | 2.16 | 2.70 | 5.73 | 2.44 | 2.94 | 6.11 |
| G\|F | diff | 3.15 | 2.80 | 4.62 | 3.25 | 2.96 | 4.73 | 2.23 | 3.33 | 6.14 | 2.16 | 3.41 | 6.43 |
| K\|S | diff | 3.14 | 3.97 | 6.09 | 2.28 | 3.59 | 5.09 | 2.42 | 3.55 | 5.84 | 2.48 | 3.60 | 5.86 |
| J\|P | diff | 2.48 | 2.12 | 5.44 | 2.47 | 2.24 | 5.54 | 2.86 | 3.09 | 6.67 | 2.79 | 3.12 | 6.94 |
| I\|D | diff | 3.13 | 2.45 | 5.02 | 3.46 | 2.98 | 5.51 | 2.44 | 3.22 | 6.75 | 2.52 | 2.98 | 6.56 |
| H\|F | diff | 3.21 | 2.83 | 3.54 | 3.13 | 2.92 | 3.70 | 2.50 | 2.86 | 4.91 | 2.85 | 3.42 | 5.38 |
| G\|G | diff | 2.65 | 2.58 | 4.02 | 2.86 | 2.59 | 4.02 | 2.83 | 2.87 | 4.58 | 3.09 | 3.12 | 5.20 |
| P\|S | same | 1.02 | 1.17 | 3.65 | 1.00 | 1.28 | 3.52 | 1.02 | 1.36 | 4.90 | 1.01 | 1.38 | 3.19 |
| D\|S | same | 1.58 | 1.15 | 2.61 | 1.23 | 1.14 | 2.47 | 1.25 | 1.09 | 2.67 | 1.23 | 1.19 | 2.64 |
| P\|P | same | 1.02 | 1.12 | 2.52 | 1.12 | 1.26 | 2.91 | 1.00 | 1.22 | 2.75 | 1.04 | 1.33 | 3.03 |
| F\|S | same | 1.55 | 1.57 | 3.17 | 1.40 | 2.37 | 9.47 | 2.34 | 1.86 | 3.70 | 2.12 | 1.87 | 3.79 |
| D\|P | same | 1.05 | 1.47 | 3.45 | 0.97 | 1.35 | 3.18 | 0.95 | 1.43 | 3.56 | 0.94 | 1.43 | 3.57 |
| G\|S | same | 1.47 | 1.19 | 2.55 | 1.04 | 1.39 | 2.86 | 1.48 | 1.19 | 2.94 | 1.34 | 1.38 | 2.81 |
| F\|P | same | 1.18 | 1.72 | 2.50 | 1.15 | 1.43 | 2.77 | 1.20 | 1.80 | 2.82 | 1.04 | 1.35 | 2.74 |
| D\|D | same | 1.39 | 1.87 | 2.36 | 1.02 | 1.51 | 2.75 | 1.47 | 1.94 | 2.82 | 1.03 | 1.46 | 3.05 |
| H\|S | same | 1.42 | 1.50 | 3.19 | 1.33 | 1.48 | 3.26 | 1.56 | 1.63 | 3.83 | 1.16 | 1.78 | 3.55 |
| G\|P | same | 1.30 | 1.89 | 3.18 | 0.96 | 1.60 | 3.10 | 1.55 | 2.24 | 3.78 | 0.97 | 1.63 | 3.62 |
| F\|D | same | 1.04 | 1.74 | 2.96 | 1.15 | 1.84 | 3.07 | 1.49 | 2.30 | 3.72 | 1.32 | 2.13 | 3.64 |
| I\|S | same | 1.83 | 1.99 | 3.81 | 1.56 | 1.94 | 3.02 | 1.78 | 2.03 | 2.83 | 1.56 | 2.24 | 3.79 |
| H\|P | same | 1.52 | 2.15 | 3.47 | 1.44 | 2.05 | 2.63 | 1.89 | 2.60 | 3.22 | 1.83 | 2.72 | 4.18 |
| G\|D | same | 1.11 | 1.63 | 3.19 | 1.16 | 1.78 | 2.37 | 1.73 | 2.32 | 3.27 | 1.62 | 2.14 | 3.59 |
| F\|F | same | 1.58 | 2.05 | 2.94 | 1.43 | 1.95 | 2.96 | 2.07 | 2.38 | 3.11 | 1.99 | 2.31 | 3.26 |
| J\|S | same | 2.95 | 3.24 | 4.44 | 2.69 | 3.47 | 4.63 | 3.34 | 3.74 | 5.22 | 2.95 | 4.37 | 7.24 |
| I\|P | same | 1.70 | 2.65 | 3.86 | 1.64 | 2.71 | 4.39 | 2.40 | 3.72 | 4.71 | 2.30 | 3.77 | 6.24 |
| H\|D | same | 1.23 | 1.95 | 3.34 | 1.25 | 2.16 | 3.82 | 1.92 | 2.89 | 4.05 | 1.68 | 2.85 | 5.48 |
| G\|F | same | 1.15 | 1.82 | 3.05 | 1.09 | 1.83 | 3.58 | 1.59 | 2.54 | 4.17 | 1.30 | 2.39 | 5.16 |
| K\|S | same | 3.54 | 4.02 | 5.61 | 3.59 | 4.40 | 5.89 | 5.33 | 5.62 | 7.35 | 4.86 | 6.40 | 10.09 |
| J\|P | same | 2.24 | 3.19 | 4.77 | 2.07 | 3.18 | 5.31 | 3.69 | 4.90 | 6.82 | 3.25 | 4.89 | 8.04 |
| I\|D | same | 1.46 | 2.07 | 3.91 | 1.23 | 2.16 | 4.96 | 2.18 | 3.81 | 6.89 | 1.89 | 3.78 | 6.92 |
| H\|F | same | 1.40 | 2.48 | 4.38 | 1.13 | 2.34 | 4.81 | 1.86 | 3.12 | 6.41 | 1.51 | 2.95 | 5.69 |
| G\|G | same | 1.78 | 3.24 | 4.78 | 1.48 | 2.95 | 5.26 | 2.44 | 3.35 | 6.80 | 1.91 | 3.58 | 6.40 |

## Appendix A. Prompts and console output

The prompts of round 5 and all text I printed to the console, in order. Tool calls and their output (shell commands, compiler and benchmark output, file edits) are not included; the raw session log has them. Notes:

* The session log does not record every message: about a third of this round's messages are missing from it. Messages the log has are taken from it; the others are copied from the conversation itself. All are numbered.
* The question dialog, its answers and the plan approval are noted in brackets. Automatic messages (background-task notifications, “Tool loaded.” notices, the session continuation message) are not prompts and are not reproduced.
* Prompt 2 (`clear`) was typed by accident. For prompt 4, the messages after this report was built (commit and push) and the final reply are not included.

### Prompt 1 (2026-12-03 07:24:14 UTC)

> /plan I recently prompted Claude with the following:
> """
> In round 3 of optimizations, we explored a solid-harmonic scheme for computing same-center 3c1e integrals. While this scheme does give appreciable speedups, the resulting integrals are still in the Cartesian basis, i.e. there are (L_A + 1)(L_A + 2)(L_B + 1)(L_B + 2) / 4 integrals, rather than only (2L_A + 1)(2L_B+ 1) integrals if they were computed directly in the pure (solid harmonic basis). Computation directly in the pure basis would be desirable as:
>
> The reports show that, especially for the larger L kernels, many are limited by memory rather than compute, i.e. the number of arithmetic operations is not as significant as the number of stores in the final integral buffer. Computing directly in the pure basis would greatly reduce the number of final integrals to accumulate. For example, there are 225 Cartesian (G|G) integrals but only 81 pure (G|G) integrals.
> The original basis set used in calculations involving these 3c1e integrals use pure functions most of the time; computing integrals directly in the pure basis circumvents the need to transform certain quantities between the pure and Cartesian bases.
>
> I am wondering if you would be able to develop a scheme for computing 3c1e integrals directly in the pure basis, i.e. a set of recurrence relations which take as input the Gaussian primitive data (same as the inputs taken by the kernels in the code generator) and construct the final, pure 3c1e integrals directly.
>
> It may help to do a thorough literature search beforehand. Consider adaptations or combinations of several schemes, such as Obara-Saika, McMurchie-Davidson, etc. The resulting scheme should be at least as fast as the kernels currently available from the current iteration of the code generator and should involve fewer arithmetic/memory operations. The scheme should also easily vectorize over gridpoints and be generally compatible with the above implementations.
>
> Feel free to request any papers of interest, as I have institutional access to many journals which would otherwise require payment.
> """
> The files within round5-files.zip were produced (in pure/). Please look over these files and do the following:
> - check correctness of the algorithm and if any improvements are possible
> - implement the algorithm in snk_integral_codegen_claude
> - benchmark the resulting pure kernels, for opcounts and timings, as we have done previously. I am especially curious as to how the pure kernels perform for larger L cases where memory operations (i.e. accumulating into the final integral buffers) began to dominate. I hope this may fix some issues with low % of theoretical FLOPS.

#### Console output for prompt 1

*[Plan mode was turned on by the /plan command.]*

**[1]** I'm reading the round 5 files from the zip (report, then `pure.py`, `pure_cgen.py`, `solidharm.py`) to check the scheme before planning the port into `snk_integral_codegen_claude`.

**[2]** Still reading the round 5 code: `solidharm.py` is done and the recurrences in `pure.py` check out so far. Next are the rest of `pure.py`, `pure_cgen.py` and `exprdag.py`.

**[3]** Still in the read-only review: I've finished the round 5 sources and am now checking how the repo's bench harness (`sweep.py`) feeds inputs and checks accuracy, since the pure kernels need physically consistent inputs.

**[4]** Review so far: the round 5 scheme is mathematically sound, and I've found two possible improvements. I'm now checking the second one numerically with a throwaway script (nothing is written to disk).

**[5]** I've finished reviewing the round 5 prototype and the parts of the generator it would plug into. Three decisions are yours before I write the plan:

*[Question dialog: (1) how the pure kernels are exposed — answer: "One PURE kernel per pair (Recommended)"; (2) output convention — answer: "Racah S_lm, p as x,y,z (Recommended)"; (3) local-frame output variant — answer: "No, final pure integrals only (Recommended)".]*

*[The plan was approved.]*

**[6]** Now step 1: run the prototype's own exactness checks straight from the zip (zipimport, isolated mode).

**[7]** Prototype checks pass (worst relative error 8.6e-15; the numerical B(θ) polynomials lose accuracy with l, 4e-13 at l = 5, which the exact SymPy version will fix). Now I'll look at the DAG helpers in `recurrences.py` that the port will reuse.

**[8]** Prototype checks pass. Next I'm writing `pure.py`, the SymPy port. It includes the new `'sep'` structure, primitive-invariant frame coordinates, exact coefficients and the joint φ rotation.

**[9]** Now writing `pure.py` (math, DAG builders, selection, checks).

**[10]** The first draft has a few bugs I caught on review: the B(θ) inverse indexing, eager construction of unused G′ − P′ nodes, no dead-node pruning in the raw counts, and redundant candidate builds. I'm fixing those and switching the same-center harmonics to a cheaper monic recurrence.

**[11]** Now I'll replace the kernel-body/selection section (from `class Body` through the selection code) with the restructured version.

**[12]** Different-center frames are exact (errors ~1e-51), and the CSV convention check matches to 2e-16. The same-center Gaunt form is off, so I'm debugging its pieces.

**[13]** Two bugs: `lincomb` treated irrational numbers like √3/2 as symbolic coefficients (SymPy's `is_Number` is False for them), and the check's evaluator turned `sqrt` into 1. Fixing both.

**[14]** Every construction is exact now: all frames and methods, multishells, LA < LB and same center agree to ~1e-51. Next I'm checking the operation counts and how long selection takes for a large pair.

**[15]** Selection is fast: 3.6 s for G|G. `'sep'` delivers what I estimated: G|G needs 262 operations per primitive (round 5 prototype 985, round 4 1466) with 82 accumulated values. Its finish is about 900 operations larger, so nprim = 10 totals about 6.8k operations against 17.7k for round 4. Two small refinements before the writer: share the OS difference nodes explicitly, and pre-multiply the transverse coefficients.

**[16]** The CSE pass barely changes the counts (+9 and +12), so selecting on raw DAG counts is sound. Now the C++ writer, `codegen.generate_pure`: I'll first add the PURE parameter comment to `codestrings.py`, keeping existing output byte-identical.

**[17]** Now the writer itself, appended to `codegen.py`.

**[18]** The generated code looks right. One cheap improvement: B(θ) entries that don't depend on θ (e.g. `rb1_0_1 = 1`) should be folded in as numbers. Then I'll look at `regress.py` to hook in compiled-kernel checks.

**[19]** I'll extend the bench helpers in `common.py` (a PURE kind, exact transform matrices, geometrically consistent random inputs), then add PURE tests to `regress.py`.

**[20]** Now the PURE tests in `regress.py`: every variant is compared against the long double Cartesian VRR kernel plus the exact transform, on geometrically consistent inputs, for nprim = 1 and 3.

**[21]** Before the full regression run, a quick compile of a few generated PURE kernels with `-Wall -Wextra -Werror`, to catch C++ errors early.

**[22]** The PURE kernels `#include <cmath>`, and `regress.cpp` includes the kernels inside namespaces, so the header was pulled into a namespace. Including `<cmath>` at the top of the harness, before the namespaces, makes the nested include a no-op.

**[23]** Duplicate transform functions, because the same pair appears both same-center and different-center. Deduplicating, and splitting the one-line loops that triggered warnings.

**[24]** While the regression compiles (one large translation unit), I'll work on the PURE kind in `sweep.py`.

**[25]** I'll add the PURE kind to `sweep.py`. Each PURE binary also times the Cartesian VRR/HRR kernels of the same pair ("companions"), interleaved in the same process. Accuracy is checked against the long double Cartesian reference transformed exactly to pure functions.

**[26]** One bug in that patch: for non-PURE kernels the reference's second buffer is the HRR base buffer, so it must also be sized for `NBASE`. Fixing that, then checking on the regression run.

**[27]** While the regression compiles, I'm starting the byte-identity check: all 146 Cartesian kernels plus the multishell ones, generated with HEAD and with the working tree, then diffed.

**[28]** While both background jobs run, I'm extending `bench/opcount.py` with a `--pure` table: per pair, the round 4 Cartesian VRR and HRR costs versus the PURE bodies, with totals at nprim 1/2/10.

**[29]** The op counts look promising. G|G different-center needs 0.38x the round 4 operations at nprim = 10 (6.7k vs 17.7k) and 0.81x at nprim = 2. At nprim = 1 it needs 1.12x the operations but writes 81 values instead of 225. Checking the regression run:

**[30]** The HEAD export lacked `pathsearch.py` and `paths/`. `GENERATOR_FILES` predates round 4, so only half the kernels were compared. I'll redo the comparison with a full `git archive` of HEAD, and add `pure.py` and `pathsearch.py` to `GENERATOR_FILES` so sweep's cache keys see changes to them.

**[31]** All 162 Cartesian kernels (324 files) regenerate byte-identical to HEAD. Waiting for the regression binary to finish compiling and run.

**[32]** While that runs, I'll look at `summarize.py` so the pure-vs-Cartesian summarizer can reuse its parsing.

**[33]** Writing `bench/pure_summarize.py`. It reports pure vs the faster Cartesian kernel per pair and nprim (geometric means and per-pair tables), throughput as % of FMA peak using the opcount JSON, and accuracy.

**[34]** Smoke test of the sweep pipeline on two pairs (D|P different-center, D|D same-center) with few points and one repeat. These are not real timings.

**[35]** The PURE kernels' `#include <cmath>` breaks wherever a kernel is included inside a namespace (the sweep's per-variant TUs do this). I'll make the generated code header-free like the Cartesian kernels: use a `SNK_SQRT` macro that maps to `__builtin_sqrt` on GCC/clang and falls back to `<cmath>` otherwise.

**[36]** The pipeline works end to end, and accuracy is at rounding level. Checking the regression run:

**[37]** The regression TU has been compiling for 14 minutes (all variants in one file). While it finishes, I'll do the docs: `main.py` examples and the README.

**[38]** Docs are done. Starting the full exactness check, `pure.py --check` for LA + LB ≤ 8 (every frame, method, multishell and same-center case), in the background.

**[39]** Starting the op-count table for all 48 pairs (`opcount.py --pure`, with JSON output) in the background as well.

**[40]** Both background jobs are running. Meanwhile, I'm checking the toolchains for the timing sweeps.

**[41]** The regression found 52 failures, all in multishell PURE kernels, and the exactness check failed too. Looking at both logs:

**[42]** All single shells are exact (errors ≈ 1e-49). The multishell failures come from the post-contraction memo keys: `hrr_frame` and `sep_post` don't include the block, so in tiled kernels, blocks with different contraction ratios shared HRR intermediates. The fused body passes because its values are the same per-primitive values for every block. Fixing by adding the block to those keys.

**[43]** The block-tag fix makes every multishell candidate exact. To speed up the regression (the one-TU compile took about 20 minutes), I'll split it into one translation unit per variant, compiled in parallel. The kernels are explicitly instantiated, so the test TU only needs the headers.

**[44]** All 2132 regression cases pass with GCC, in 5 minutes instead of over 20. Now the PURE error levels, then the same run with clang:

**[45]** The 181 clang warnings all come from the long double reference copies of the VRR kernels in the test harness (`#pragma omp simd` cannot vectorize long double). None comes from the PURE kernels. Clang passes all 2132 cases. Now the op-count table:

**[46]** Op counts for all 48 pairs:
- **Different centers:** at nprim = 10 the PURE kernels need 0.29–0.57x the round 4 operations (P|S unchanged at 1.00x). At nprim = 2 they need 0.57–1.22x; at nprim = 1 1.0–1.28x more, from the back-rotation, but they write 1.2–2.8x fewer values.
- **Same center:** the Gaunt finish costs more arithmetic than round 3's Cartesian finish, especially for small pairs.

An obvious second same-center candidate is round 3's Cartesian finish followed by the exact projection. For D|P that's about 62 operations instead of 81; for P|P it's identical to the Cartesian kernel. I'll add it and choose by operation count, like the other candidates.

**[47]** Both same-center forms are exact. The finish-plus-projection form wins for small pairs (D|P 66 vs 91 operations, P|P 17 vs 34) and the Gaunt form for large ones (G|G 745 vs 1459). The raw and post-CSE counts differ more in the Gaunt sums, so the same-center choice will compare counts after `dag_cse` (only two candidates, cheap).

**[48]** The same-center choice now picks the Cartesian finish plus projection for P|P, D|P and F|P, and the Gaunt form elsewhere.

Next, the main timing sweeps on Zen 5, pinned to CPU 5 as before (128,000 points in 128-point batches, 5 repeats with layouts, nprim 1/2/10, GCC and clang, float and double):
1. The 24 different-center pairs with LA ≥ LB: variants `pure`, `pure_r5`, `pure_sep` and the three single-frame variants, with the round 4 VRR and HRR kernels timed in the same binaries.
2. The 24 same-center pairs: `pure` plus the Cartesian kernels.
3. Afterwards, a 120-point-batch run of the defaults.

The three runs go in one chain, so builds never overlap a timing run.

**[49]** While the sweeps generate and compile, I'll rerun the full exactness check. It is single-threaded and finishes before the timing phase.

**[50]** The exactness check passes everywhere: every pair with LA + LB ≤ 8 in both orders, the multishells, all frames and methods and both same-center forms. The worst error is 2.2e-48 in 50-digit arithmetic, and both purecart CSVs match to 2e-16.

While the sweeps time (CPU 5 pinned, so I'm keeping other work light), I'm preparing the round 5 section of `bench/README.md` and the report builder.

**[51]** The summarizer works; I still need to escape the `|` in pair names for Markdown tables. Checking sweep progress:

**[52]** The timing runs are now under way on CPU 5. Meanwhile I'll check the frame setup at degenerate geometries (AB along ±z, along y, tiny AB), pinned to a core on another CCD so the timings aren't disturbed.

**[53]** All degenerate orientations are exact (≈1e-50). I'll wait for the different-center sweep to finish before analyzing.

**[54]** While waiting, I'll look at how the round 4 report's appendix (prompts and console output) was built, to reuse it.

**[55]** The appendix builder reads the session log directly, so I can reuse that approach. Waiting for the different-center timings.

**[56]** While waiting, I'll write the generation and compile cost script, to run after the sweeps. Per kernel it measures generation time, then compile time and `.text` size for GCC and clang, for PURE and for the round 4 VRR and HRR kernels.

**[57]** The GCC different-center timings are in (63 s of runs). A first look while clang runs, pinned away from CPU 5:

**[58]** A clear first picture from GCC (different centers, double), against the faster round 4 kernel:
- **nprim = 10:** PURE is 1.69x faster (geometric mean; 0.93–2.60x per pair), almost all of it from `'sep'`. The prototype's structures (`pure_r5`) give only 1.17x.
- **nprim = 2:** about 1.05x.
- **nprim = 1:** PURE is slower for every pair (0.78x geometric mean, 0.65–0.94x). On Zen 5 the round 4 VRR kernels already run at 45–70% of FMA peak at nprim = 1, so they are not store-bound. The extra projection and back-rotation work costs more than the stores it saves.

So the low-% cases from earlier rounds must be the same-center ones. I'll check once that sweep runs. The rest of the GCC table:

**[59]** Accuracy is fine but not yet comparable. The PURE errors are relative to the largest pure integral, which can be much smaller than the Cartesian values it is built from. The fair comparison is the accuracy a host gets today: the Cartesian kernel's output transformed exactly to pure functions. I'll make the companion entries report exactly that in PURE binaries. This takes effect for the pending sweeps, and I'll redo a short accuracy-only pass for the different-center kernels afterwards.

**[60]** The same-center sweep started just before that edit, so it uses the old companion check. The 120-point run will use the new one, and the accuracy-only pass will cover both center types. The clang different-center summary:

**[61]** Two observations:
- `pure_zy` and `pure_sep` beat the default `pure` at nprim = 10. For small pairs the op-count rule picks a non-`'sep'` tiled body (e.g. P|S frame `'orig'`: 8.6 vs 4.6 ns per point). Op counts underweight the tile accumulations for tiny kernels.
- At nprim = 1 no PURE variant beats the round 4 kernels.

A per-pair table of the fastest variant will show whether a simple rule fits better than op counts.

**[62]** The data favors a simple measured rule over op counts:
- **Tiled bodies (nprim ≥ 2):** frame `'zy'` (method chosen by op count within it) is within 1–3% of the fastest variant (geometric mean) for both compilers. The op-count choice across frames is 4–8.5% off.
- **Single-primitive body:** frame `'orig'` is within 5–7%, and better than the op-count choice with clang (1.046 vs 1.124).

This is the consistent misprediction case my plan allowed a measured override for. I'll make `frame='auto'` mean fused `'orig'` plus tiled `'zy'`, and keep the pure op-count choice as `frame='ops'`. I'm writing the file in one step so the pending 120-point sweep picks it up cleanly.

**[63]** The 120-point sweep started before this change and could mix old and new generator code. I'll stop it and restart the remaining runs cleanly with the new default:
1. Different centers: `pure` (new default), `pure_ops` (the earlier op-count choice), `pure_r5` and `pure_zy`.
2. The same-center sweep again, for the transformed-companion accuracy.
3. The 120-point run.

**[64]** The `pkill` pattern also matched my own shell command (exit 144). Checking what state things are in, then finishing the steps:

**[65]** While the runs go, the first same-center results. Their timings are valid; only the companion accuracy column uses the old definition.

**[66]** The same-center results confirm your hypothesis. In double, round 3's large same-center kernels run at only 7–14% of FMA peak, held back by storing their outputs. The PURE kernels reach 16–38% and are about 2–3x faster from F|D up (G|G 2.4x at nprim = 1, 2.5x at nprim = 2, 1.8x at nprim = 10; F|F 3.1x at nprim = 1). Small pairs are about equal, and the gains in float are smaller, since float outputs take half the bytes.

While the reruns build, I'll recompute op counts for the new default and for `frame='ops'`, pinned away from CPU 5.

**[67]** The reruns are done except the 120-point one. New different-center geometric means, both compilers:

**[68]** Results from the reruns:
- **Different centers, new default:** at nprim = 10, PURE is 1.69x faster (double) and 1.74x (float) than the faster Cartesian kernel with GCC, and 1.79x / 1.80x with clang. No pair is slower: the minimum went from 0.86–0.95x with the op-count choice to 1.15–1.29x.
- **nprim = 2:** 0.97–1.23x on average.
- **nprim = 1:** 0.70–0.80x. On Zen 5 the in-kernel back-rotation costs more than the stores it saves. Choosing the single-primitive frame by measurement or by op count is a wash, within about ±5% noise.
- **Same center:** 1.66 / 1.44 / 1.15x (GCC, double) and 2.09 / 1.76 / 1.25x (clang) at nprim = 1 / 2 / 10, up to 4x for large pairs.

While the 120-point run finishes, I'll write the report builder and template.

**[69]** All timing runs are done. Next: the generation/compile cost script (serial on core 22), and in parallel a strict `-Wall -Wextra -Werror` compile of every generated PURE kernel with both compilers.

**[70]** Only the default variant's sources matched that glob; I'll repeat it for the other variants' sources as well.

**[71]** All 240 PURE sources (48 default kernels plus 192 variant kernels) compile warning-free with `-Wall -Wextra -Werror` under GCC and clang. Now the 120-point-batch results:

**[72]** At 120-point batches the different-center results are unchanged (1.68x at nprim = 10). The same-center gain largely disappears (1.12 / 1.04 / 0.99x in double). So most of the same-center win at 128 points comes from the 1 KB output stride of power-of-two batches, where many store streams compete for a few L1 sets; fewer outputs means fewer conflicting streams. The large pairs at 120 points:

**[73]** That confirms it. At 120-point batches the round 3 same-center G|G kernel drops from 57 to 18 ns per point at nprim = 1 (3.2x), while the PURE kernel goes from 24 to 15 ns. The low % of peak of the large same-center kernels mostly comes from the power-of-two output stride, as round 3's batch-size test suggested. PURE kernels relieve it by writing 2.8x fewer streams, but a padded leading dimension in the host would help both kinds of kernel more. That goes into the report as a finding and recommendation.

Checking the cost measurement:

**[74]** The cost run is about 48 of 128 kernels in. Meanwhile I'll copy the raw results (gzipped TSVs, op counts, exactness log) into `bench/results/zen5/round5/`.

**[75]** Now the accuracy comparison with the corrected companion measure (Cartesian kernel plus exact transform, against the pure reference):

**[76]** Accuracy is fine. Different-center PURE kernels are within about 1–6x of Cartesian plus exact transform (e.g. G|G double, physical inputs: 1.3e-14 vs 5.6e-15 for VRR and 1.4e-14 for HRR). Same-center PURE kernels are equal or more accurate.

Next is the report. For the appendix (prompts and console output) I'll check what the session log recorded for this round:

**[77]** The session log again misses some messages, so for the appendix I'll take the logged messages and fill the gaps from the conversation, as in round 4. First the tables: a builder script computes every table and headline number from the stored results.

**[78]** Tables built. Two more for the report: a per-pair "which kernel should the host use" table, and the geometric means when the host picks the faster of PURE and Cartesian in each case.

**[79]** Most of the report data is ready (cost: 58 of 128 kernels). The key per-pair numbers I'll quote:

**[80]** One problem in the data: making the single-primitive body always use frame `'orig'` costs large pairs badly (G|G nprim = 1: 93.7 ns vs 80 ns with the op-count choice). The first-run evidence for the single-primitive frame was mixed (GCC favored the op-count choice, clang `'orig'`), so it was not a consistent misprediction. I'll revert that half: the single-primitive body goes back to op-count selection over all frames, and only the tiled bodies keep the measured `'zy'` rule, which was consistent. I'll wait for the cost run to finish compiling before re-timing the different-center kernels with this final default, so its compile times aren't disturbed.

**[81]** The cost run is still on the different-center part, and the remaining PURE kernel it generates is unaffected in cost by this. While it finishes, I'll write the report template. The narrative cites numbers via placeholders that the builder fills from the final data.

**[82]** Template written. Checking whether the cost measurement is done so the final different-center re-timing can start:

**[83]** About 35 messages are missing from the log. I'll fill them in from the conversation when I build the appendix at the end, so it also covers the remaining steps. Checking the cost run:

**[84]** The cost measurement is complete (128 kernels). Now the final different-center re-timing with the final default (`pure`, plus `pure_ops`, `pure_zy` and `pure_r5`, both compilers), and the different-center part of the 120-point run:

**[85]** The cost table is done. For the 24 different-center pairs, generating the PURE kernels takes 39 s in total (G|G 4.8 s) and the GCC compile 151 s (G|G 35 s vs 18 s for the VRR kernel); clang compiles all of them in 21 s. Same-center PURE kernels are cheaper to generate than the round 3 VRR kernels (24 vs 41 s).

While the final re-timing runs, I'm drafting the round 5 section of `bench/README.md`.

**[86]** The final runs are done. Updating the stored results: the final different-center runs replace the earlier ones (kept as `sweep_diff_run2_*`), the 120-point file merges the new different-center rows with the earlier same-center rows (unaffected by the frame change), and the op counts are recomputed for the final default.

**[87]** Final numbers, different centers: at nprim = 10 PURE is 1.70x / 1.71x (GCC, double / float) and 1.78x / 1.83x (clang) faster, and faster in all 96 pair/compiler/precision cases (minimum 1.10x). At nprim = 2 it is 0.96–1.23x on average; at nprim = 1 0.70–0.81x. Now the remaining statistics the narrative quotes, computed rather than estimated:

**[88]** The computed statistics differ slightly from my draft wording, so I'll correct the narrative to match:
- different-center nprim = 1 costs −4% to +28% operations and runs at 0.5–1.0x;
- the round 4 kernels there run at 39–75% of peak;
- large same-center kernels at nprim = 1 rise from 9–35% of peak to 22–70%;
- the nprim = 10 range is 1.10–2.80x.

Then I'll fill in the placeholders.

**[89]** One of the replacements was a no-op that didn't match, and it aborted the batch before anything was written. Removing it and rerunning:

**[90]** I'm also aligning the template's descriptions of the default and the runs with the final rule. Then I'll assemble the appendix file: logged messages are pulled from the log by their opening words, and messages missing from the log are copied from the conversation.

**[91]** Writing the appendix source (`turns5.txt`): logged messages referenced by their opening words, missing ones verbatim.

**[92]** Now the builder that fills the template and assembles the appendix. It reports any referenced message it cannot find in the log, so I can fill those in.

**[93]** Six recent messages aren't in the log yet; I'll put their text in directly.

**[94]** The report builds. I'll proofread the draft, starting with sections 1–3:

**[95]** A few fixes from this part: a duplicated "operations and" in the per-primitive line, a stray "per kernel" in the cost bullet, "100–225 streams / 2.8x" should read "60–225 / 1.7–2.8x", and the same-center % of peak needs separate ranges per nprim. Continuing to read:

**[96]** More fixes: a doubled phrase in the `'sep'` cost sentence, an awkward closing clause in "Gaps and issues", and the derivation uses t both for G′ − P′ and for the Boys variable. I'll rename the latter τ. Reading on:

**[97]** The op-count table repeats the one-primitive count in two columns, so I'll drop the duplicate. Reading sections 6–7:

**[98]** The 120-point table interrupts a bullet list, which is acceptable in Markdown. I'll apply the corrections noted (stream counts, %-of-peak ranges, the H|F error values), after checking the accuracy rows and the end of section 7:

**[99]** Applying the corrections to the template and the table builder, then rebuilding:

**[100]** The report is in good shape. Next, the round 5 sections of `bench/README.md`: a summary of changes, the how-to commands and the files table.

**[101]** I also need to bring the root README, the `generate_pure` comment in `codegen.py` and `main.py` in line with the final frame rule (tiled bodies in `'zy'`, `'ops'` for the pure op-count choice):

**[102]** Before finalizing, a static check of the new Python code for leftovers, and a run of the new `main.py` examples (in a scratch directory):

**[103]** These failures are only because I left `-fopenmp-simd` out of this compile command; every kernel uses `#pragma omp simd`. Recompiling with the flag, and fixing the f-string warning pyflakes found in `codegen.py`:

**[104]** All seven example kernels compile cleanly with both compilers, and pyflakes is clean. Since `pure.py` changed after the last regression run (the projection form and the frame rule), I'm rerunning the full regression with both compilers, plus the Cartesian byte-identity check:

**[105]** Everything passes again: 2,132 of 2,132 regression checks with GCC and with clang, and all 162 Cartesian kernels are byte-identical. I'll add this round's last console messages to the appendix source, then install the report as `bench/ROUND5_REPORT.md`.

**[106]** I built the pure-basis scheme into the generator and benchmarked it on Zen 5. The PURE kernels win clearly for contracted pairs and for large same-center pairs, but are slower than the round 4 kernels for different-center pairs with a single primitive. Nothing is committed yet.

**Correctness of the prototype.** The round 5 scheme is an exact identity and its output convention is Q-Chem's: I checked it against your `purecart_d.csv` and `purecart_f.csv` to 2e-16. Its gaps were no multishells, no LA < LB, rotation and Gaunt coefficients computed numerically (already 4e-13 off at l = 5), baselines rebuilt rather than the generator's own kernels, and frames tuned on a Xeon VM.

**What I added beyond the prototype:**
- **New per-primitive structure `'sep'`.** In the frame with AB along z, the grid point's offset across AB is the same for every primitive. So each primitive only needs a one-dimensional recurrence along AB, and the rest is applied once per grid point after the sum over primitives. For G|G that is 262 operations and 82 accumulated values per primitive, against 1472 and 145 for the round 4 HRR kernel. This is where most of the speed comes from.
- **Smaller improvements:**
  - That offset is computed once per tile instead of once per primitive.
  - All coefficients are exact.
  - A cheaper rotation for the m angle.
  - Same center: a cheaper evaluation of the harmonics, plus a second form that wins for small pairs.
- **Frame choice.** The tiled bodies always use the AB-along-z frame. That rule is measured: choosing by operation count picked slower tiles for small pairs.

The new entry point is `codegen.generate_pure`, which writes one `PURE_<A>_<B>[_SAMECENTER]` kernel per pair with the VRR kernels' arguments. It handles multishells and LA < LB, though I only timed LA ≥ LB.

**Results.** Speedup of the PURE kernel over the faster round 4 kernel (VRR or HRR), geometric mean over 24 pairs, GCC, double; clang is similar or better:

| | nprim = 1 | nprim = 2 | nprim = 10 |
|---|---|---|---|
| Different centers | 0.81x | 1.08x | 1.70x (every pair faster, 1.1–2.8x) |
| Same center | 1.66x | 1.44x | 1.15x (large pairs 2–4x; G|G up to 4.1x with clang) |

**Your question about memory-bound kernels.** The low-% kernels were the large same-center ones. With 128-point batches they run at only 7–35% of FMA peak, because their 60–225 output arrays sit 1 KB apart and compete for the same few L1 cache lines. The PURE kernels write 1.7–2.8x fewer outputs and are 2–4x faster there. But with 120-point batches the Cartesian kernels are themselves up to 3x faster (G|G: 55 → 18 ns per point), and the PURE advantage shrinks to about 1.0–1.1x. So padding the output leading dimension in the host (e.g. gb_size + 8) would help every kernel about as much as the pure basis does. The different-center kernels at nprim = 1 were never memory-bound on this machine (39–75% of peak), which is why the extra projection and rotation work makes PURE slower there.

**Recommendation for the host:** add the PURE kernels as a third choice per (pair, nprim). On this machine that means PURE for different centers at nprim ≥ 2 (all pairs at 10, most from G|S/D|D up at 2), PURE for same center from F|D up, and Cartesian for different centers at nprim = 1. The next big step would be the local-frame outputs you deferred: letting the host apply the rotation would remove the extra work that costs the nprim = 1 cases.

**Checks:**
- Every frame, structure and multishell agrees with the OS recurrence plus exact transform in 50-digit arithmetic (worst 2e-48).
- `regress.py` passes 2,132/2,132 with GCC and clang.
- All PURE kernels compile cleanly with `-Wall -Wextra -Werror`.
- All 162 Cartesian kernels regenerate byte for byte.
- Accuracy matches the Cartesian kernels followed by an exact transform, within a few x; same center is equal or better.

The full report, including per-pair tables, operation counts, generation and compile cost, and all prompts and console output, is `bench/ROUND5_REPORT.md`. It reads from `bench/results/zen5/round5/`. Shall I commit and push it as round 5?

### Prompt 2 (2026-12-03 17:51:37 UTC)

> clear

#### Console output for prompt 2

**[1]** I can't clear the conversation myself. To start a fresh session, type `/clear` with the slash.

Nothing is lost by doing that: all of round 5 is saved in the working tree, uncommitted. The report is `bench/ROUND5_REPORT.md`, with its data in `bench/results/zen5/round5/`. The background job that just stopped was only waiting for the cost measurement, which had already finished, so no data is missing.

### Prompt 3 (2026-12-03 18:00:40 UTC)

> Whoops, that was a reflexive terminal command. Thank you for the results. It is a good time to:
> - commit and push
> - update the tex document with the round 5 changes, including a full derivation of the pure scheme
>
> Perhaps before committing, it may be good to assess why the pure kernels tend to give relatively poor speedups or even slowdowns for many cases, and add this to the round 5 document.
>
> Before concluding round 5, I wonder if it is best to search for more optimal grid batch sizes. I am aware we already perform tiling; is there anything else to be gained? You mentioned 120 point grid batches (gb_size = 120) instead of 128. Is this simply because of caching? Would it be better to rerun all benchmarks with 120 point batches instead? Is the issue that quantities such as (P - G) per primitive are competing for the same cache lines with 128 point batches? If we can see appreciable speedups, I would prefer to make 120 point grid batches the default for all benchmarks. Still keep the 128 point timing data for the other runs.
>
> Is there anything significantly hardware specific about 120 being relatively optimal, or is this a good number to settle on for most cases?

#### Console output for prompt 3

**[1]** No problem. I'll do this in an order that lets each finding feed the next:
1. Batch-size study.
2. Diagnosis of the weak PURE cases.
3. If a better batch size shows appreciable gains, make it the default and rerun the round 5 timings.
4. Report and LaTeX updates.
5. Commit and push.

First, whether earlier sweep work directories still hold generated sources I can reuse, since generating the original generator's kernels is the slow part:

*[Some console messages of this prompt from before the conversation was compacted (the start of the batch-size scan and of the diagnosis of the PURE kernels) are missing from the session log and could not be recovered.]*

**[2]** The round 4 HRR kernel uses 8-point tiles, one 512-bit vector, so its bodies have no loop branch at all. I'll treat a function with no loop as one iteration:

**[3]** While the extended scan runs (about 15 minutes), I'll start on the LaTeX document. First its current structure, to place the round 5 material:

**[4]** Now writing the round 5 section, with the frame rotation written as Ω to avoid a clash with the moment functions Q of Section 3.3:

**[5]** Checking the VRR equation as the document states it, so the frame recurrences use consistent signs:

**[6]** Test-compiling the document, with the commit placeholder filled temporarily:

**[7]** Four lines are too wide; I'll split those equations over two lines:

**[8]** The document compiles cleanly at 35 pages; I'll proofread the rendered pages later. The extended scan should be close to done:

**[9]** The reruns are under way (generation and build of the remaining pairs, then timing with both compilers). Meanwhile I'll proofread the new LaTeX pages visually, starting with the round 5 pages:

**[10]** The GCC 192-point results are in, and clang is running. First look:

**[11]** The patterns for the small kernels also matched loops inside the inlined tile function, so the one-primitive and per-primitive rows coincide. Tightening them to match only the intended functions:

**[12]** Pointing the copied scan analysis script at the stored, compressed files:

*[The conversation was compacted here (an automatic summary replaced the earlier context).]*

**[13]** Status: the 192-point reruns and the batch-size scan are finished and the tables are built. Next I'm writing the "why PURE underperforms" and batch-size sections into the round 5 report, then committing.

**[14]** I'll read the template to restructure it: 192-point results become the headline, the 128-point data stays, and two new sections are added (why PURE underperforms, batch size).

**[15]** Status: writing the "why PURE underperforms" and batch-size sections for the report. First I'm checking how the profiler counts spills, so the numbers are stated correctly.

**[16]** Stack-relative loads include broadcasts of per-call scalars (the frame's rotation coefficients), not only register spills. I'm separating the two before quoting numbers:

**[17]** Spill counts are confirmed. Except for K|S, the stack loads in the fused bodies are real register spills; K|S also has 169 broadcasts of per-call coefficients. Next I'm pulling the headline numbers at 192 points for the summary:

**[18]** Note: the 192-point PURE G|G different-center times at nprim = 1 vary a lot (GCC 89 ± 22, clang 102 ± 78 ns per point). Checking the individual repeats:

**[19]** These are layout outliers: one of the five code/data layouts ran slowly for PURE G|G in each compiler (GCC 128 ns, clang 241 ns per point, against 66–80 ns in the other layouts), and the batch-size scan at 192 points didn't show it. I'll report it as measured and note the medians. Next, the per-pair choice table at 192 points:

**[20]** The per-pair data is in. Now I'm restructuring the report template: 192-point results become the headline, the 128-point results stay as a full section, and the two new sections are added.

**[21]** Next come the two new sections. First I'm checking which L1D event the counter program measured, so the table header is accurate:

**[22]** The counter is L1D read misses, which matches the table label. Adding sections 6.6 and 6.7 and updating sections 7 and 8:

**[23]** The appendix builder only handles `/plan` prompts, and this round has a second prompt (the current request). I'll check the session log for the user messages and my console text since then:

**[24]** Some ranges in the new text cover all pairs from F|D up, while the 128-point statements cover only pairs with at least 60 Cartesian outputs. Recomputing on the same basis:

**[25]** Next, the README files. I'm finding the places that state the batch size or the round 5 conclusions:

**[26]** Next, the wording of the batch-size remark in the LaTeX document:

**[27]** The document compiles cleanly. Next I'm updating the memory notes that refer to 128-point batches:

**[28]** Now the appendix. I'm extending the source file with prompt 1's final reply and the two later prompts, and letting the builder handle prompts that aren't `/plan` commands:

**[29]** Four messages aren't in the log yet; I'm putting their text in directly, then installing the report and proofreading the new sections:

**[30]** Proofreading found four statements the scan table doesn't quite support:

- "every size that is not a power of two helps": 64 helps and 384 doesn't;
- "within 3%": it is 4%;
- "PURE slower at 120 in both precisions": same-center double is 0.99x;
- "F|D and up": these pairs are defined by output count.

Fixing them and rebuilding:

**[31]** The batch of fixes didn't apply: one search string had wrong indentation, so the script stopped before writing. Correcting it and adding a wording fix in section 7:

**[32]** Next, the files table in section 4.1 and the batch-size note in section 2:

**[33]** The stored diagnosis scripts point at scratch build directories. I'm making them take the sweep work directory as an argument:

**[34]** Status: the report, READMEs and memory notes are updated. I'm now checking the files to be committed and the previous commit message format, then committing and pushing.

**[35]** Pushed as `3d4e2c6`. Next, the commit hash goes into the LaTeX document, followed by a final compile:

**[36]** I've committed and pushed round 5, and the LaTeX document now has the round 5 section. I used **192-point batches** as the new default rather than 120, because 120 makes float slower.

**Commit and push**
- `3d4e2c6` is pushed to `experimental/codegen-optimizations`.
- `bench/ROUND5_REPORT.md` has two new sections: why the PURE kernels gain little (6.6) and the batch-size study (6.7). It now leads with the 192-point results and keeps the 128-point ones, and its appendix includes this prompt.
- Raw data, the batch-size scan and the diagnosis files are in `bench/results/zen5/round5/`.

**LaTeX document**
- **Round 5 section:** derives the whole scheme:
  - output functions and the Q-Chem convention;
  - rotation covariance (a proof);
  - pair frames, and why the coordinates across AB are the same for every primitive (a proof);
  - the transverse separation theorem with its proof, and how it is accumulated;
  - after the contraction: HRR, transverse sums, cheap harmonic bases, back-rotation and the joint φ rotation;
  - same center: a Laplacian lemma with proof, the Gaunt form and monic harmonics;
  - how the structure is chosen, and the implementation.
- **Tiling section:** adds a short note on choosing the batch size.
- It compiles to 35 pages with no errors, overfull boxes or undefined references, and has the commit hash. It is still outside git; a compiled copy is at `/tmp/claude-1000/-home-j1438-berkeley-integral-optimizations/a423bf3f-eb7c-47ed-a20c-2d6d2c5a16f6/scratchpad/texbuild/doc.pdf`.

**Why the PURE kernels give modest speedups or slowdowns**
1. **The Cartesian kernels aren't limited by their stores.** At nprim = 1 they run at 44–74% of FMA peak. For G|G, storing 81 values instead of 225 saves only about 4% of the instructions.
2. **The rotation back from the pair frame is dense arithmetic at every grid point.** For G|G it is about half of the single-primitive kernel. Overall the PURE kernels do up to 28% more operations at nprim = 1.
3. **More register spills.** The single-primitive PURE kernels move 1.7–7x as many values to and from the stack, so they complete fewer instructions per cycle (G|G: 1.64 vs 2.22).
4. **Per-call setup in double**, which the Cartesian kernels don't have. It costs 8–66 ns per call, or 2–5% of a 192-point call.
5. **They win by doing fewer operations, not by storing less.** The new per-primitive structure for contracted pairs is so small that loading and storing its partial sums limits it, yet it still wins at nprim = 10.

Most of the large same-center gains at 128 points came from the batch stride, not from the pure basis.

**Batch size: your questions**
- **Is 120 faster because of caching?** In double, yes. Every output and input array has the same stride. With 128 points the cache lines a kernel touches at one grid point all fall into 4 of the 64 L1 sets. For same-center G|G that means 111 cache misses per point instead of 29, and 272 instead of 84 cycles. 120 spreads them over all 64 sets.
- **Do quantities like P − G per primitive compete for the same lines?** Partly. Outputs, inputs and spilled temporaries all crowd into the same few sets. The 60–225 output arrays dominate in the same-center kernels, and the inputs matter too for the untiled VRR kernels at nprim = 10.
- **Why not 120 as the default?** It costs float.
  - 120 floats is 7.5 vectors of 16, so arrays start mid-line and loops have leftovers.
  - Kernels that work in 64-point tiles recompute part of their last tile.
  - Over all kernels, 120 is 0.87x the time of 128 in double but 1.12x in float.
- **The scan (17 sizes with GCC, 5 with clang)** points to sizes that are multiples of 64 but not powers of two.
  - 192 = 3 × 64 takes 0.86x (double) and 0.98x (float) the time of 128 with GCC, and 0.87x / 0.99x with clang.
  - It is the best size or within 1.2% of the best in both precisions with both compilers.
- **Is this hardware-specific?** The rules are general: avoid power-of-two strides and use multiples of the vector width and tile size. Recent x86 cores (Zen 2–5, Intel since Skylake) all have L1 caches of 64 sets of 64-byte lines. On all of them 192, 320 or 448 is aligned for AVX2 and AVX-512 and spreads lines over 8 sets (double) or 16 (float). 120 only helps double. A machine with a different L1 layout, such as Apple's ARM cores, would need its own scan.

`sweep.py` now defaults to 192 points per batch. I reran round 5 at 192 for all 48 pairs with both compilers (PURE, round 4 and the original kernels). The 128-point data is kept.

**Results at 192 points**
PURE vs the faster round 4 kernel, geometric mean, GCC, double / float:

| | nprim = 1 | nprim = 2 | nprim = 10 |
|---|---|---|---|
| different centers | 0.78 / 0.76 | 1.02 / 0.98 | 1.71 / 1.71 |
| same center | 1.27 / 1.10 | 1.10 / 1.09 | 1.03 / 1.07 |

At nprim = 10, PURE is faster for every different-center case with both compilers (1.02–2.94x). If the host picks the faster kernel per pair and nprim, it is never slower than round 4.

**Caveats**
- One of the five layouts made PURE G|G (different centers, nprim = 1) very slow: 128 ns per point with GCC and 241 with clang, against 66–80. The table means include it; the report gives the medians.
- The frame comparison and the accuracy figures are still from the 128-point runs.
- The sweeps from rounds 1–4 were not rerun at 192. I can do that if you want all rounds on one batch size.

### Prompt 4 (2026-12-03 18:52:52 UTC)

> Yes please, let us include all the sweeps in the final round 5 report as well. Do not worry about cases with LA < LB. Also, please include the following tables:
> - original kernels: 128 vs 192 gb_size
> - original kernels with 128 gb_size versus fastest round 5 kernels with 192 gb_size
> - original kernels with 192 gb_size versus fastest round 5 kernels with 192 gb_size
> Then please include our discussion regarding gb_size in the tex document, as well as in the round 5 document, along with all prompts and responses. Then commit and push. Thank you!

#### Console output for prompt 4

**[1]** I'll start by checking which `sweep.py` variants stand for rounds 1–4 and which earlier builds can be reused.

**[2]** Each round's committed generator is pinned in `sweep.py` except round 3; round 4's Cartesian kernels are the current working tree. Next I'm checking how the default kernel list is built, so the run can be limited to LA ≥ LB:

**[3]** I'll add a variant pinned to round 3's commit (`5333338`), then run everything in one chain so builds never overlap timing:

- the Cartesian sweep of all 80 LA ≥ LB kernels (VRR and HRR, both centers):
  - each round's generator (`orig`, `ng1`, `ng2`, `ng3`, `ng`);
  - round 2's ablations on the current generator (`ng_untiled`, `ng_alg`, `ng_greedy`);
  - timed at 192 points, then at 128 points in the same binaries;
- the PURE binaries again at 128 points.

**[4]** While the sweeps run, I'll add the batch-size discussion to the LaTeX document. First, the spot to insert it:

**[5]** Now writing the subsection, placed at the end of the round 5 section:

**[6]** The document compiles at 37 pages with no warnings. Checking the new pages visually:

**[7]** The lemma's "same share" claim only holds when the number of arrays is a multiple of the period. Restating it exactly:

**[8]** The sweeps are building now. Meanwhile I'm checking what `summarize.py` already produces, so the per-round tables can reuse it:

**[9]** `summarize.py` already produces per-round group tables. I'll put its full output in the results directory and build compact tables for the report. Next, the existing table helpers I can reuse:

**[10]** The sweep results will go into a new `bench/results/zen5/round5/all_rounds/` directory. While the sweeps run, I'm writing the table generator for:

- the round-by-round speedups;
- the round 2 ablations (tiling, statement order) at both batch sizes;
- the three tables you asked for;
- the per-kernel and per-pair detail.

**[11]** Adding a compact combined summary of the two "original vs round 5" comparisons for section 1:

**[12]** The compile phase is nearly done. Meanwhile I'm locating prompt 3's final reply and this prompt in the session log, for the appendix:

**[13]** Several of this prompt's messages haven't reached the log yet. I'll let the appendix source carry a fallback text for each message, used only if the log lacks it:

**[14]** The compile phase is finishing its largest kernels. Meanwhile I'm adding the new sections' skeleton to the report template; the prose follows once the numbers are in:

**[15]** The builds are done and the timing has started. Waiting for the 192-point results.

**[16]** The 192-point results are in, and the 128-point timing is running. First look, using `summarize.py` on a core away from the timing CPU:

**[17]** The headline holds at 192 points: the round 4 Cartesian kernels are 1.75–3.11x faster than the original overall (GCC). One case needs checking: a same-center HRR kernel at 0.75x the original's speed (double, nprim = 1). Finding it:

**[18]** That one is a layout outlier: one repeat of the round 4 kernel took 2.22 ns per point, the other four 0.67–0.73.

The next three are real but small:

- **The kernels:** VRR F|S, HRR P|P and HRR D|P in float at nprim = 10.
- **The slowdown:** they run at 0.84–0.87x the original's speed at 192 points.
- **Likely cause:** their untiled variant is faster, so the tiles may cost more than they save at this batch size.

I'll compare with the 128-point run once it finishes.

**[19]** GCC's 128-point run is done. Comparing those three small kernels across batch sizes:

**[20]** Same result at 128 points: these small float kernels at nprim = 10 were already 0.90–0.94x the original's speed. They are small kernels whose outputs fit in L1, so tiling gains them nothing (the untiled variant matches the original's speed). Overall, tiling still pays at 192 points: the untiled kernels take 1.48x the time in the geometric mean. I'll note this in the report as a follow-up rather than change defaults.

Next, moving the per-kernel section placeholder after 8.17 so the numbering stays in order:

**[21]** Writing the per-kernel section text now; it doesn't depend on the remaining runs:

**[22]** The Cartesian runs are done, and the PURE binaries are being timed at 128 points. Meanwhile I'm storing the Cartesian results and the full `summarize.py` output:

**[23]** All runs are done. I'm storing the PURE 128-point results and generating the new tables:

**[24]** The tables build cleanly. Two of them still need checking before I write the prose: the 128-point rounds table and the clang 192-point one.

**[25]** All the numbers are in. Writing sections 6.10 and 6.11:

**[26]** Checking those claims against the data:

- At 128 points the four small kernels were 0.90–1.00x the original's speed, not 0.90–0.94x.
- VRR F|S and D|S skip the tile at this size anyway, so their gap is within the timing spread; only the HRR ones are explained by tiling.

Correcting the paragraph:

**[27]** Now section 6.11, with the three tables you asked for:

**[28]** Some of those ranges need checking against the data, including the minimum in comparison (2) (0.81x for same center). Finding the pairs below 1:

**[29]** For F|P and D|D same center (double, nprim = 1), the original kernel at 128 points beats the fastest round 5 kernel at 192. Checking the raw times at both sizes:

**[30]** Confirmed: some kernels are clearly slower with 192-point batches, despite the better average:

- **Small same-center pairs in double at nprim = 1:** F|P and D|D take 1.3–1.8x longer (VRR D|D: 1.78 → 2.89 ns per point).
- **Several same-center pairs in float at nprim = 10:** they lose 10–35%.

The batch-size scan covered 10 pairs, so I'll check how these kernels behaved across all scanned sizes:

**[31]** The scan data explains it: these losses follow how much data one call touches.

- **Fits in L1:** the harness reuses the output buffer, as the host does. If a call's outputs and inputs fit in the 48 KB L1, the outputs stay there from call to call.
- **D|D same center (double):** 44 arrays × 8 bytes × gb_size, i.e. 45 KB at 128 points and 54 KB at 192. In the scan its time jumps between 128 and 160 points.
- **F|P same center:** 38 arrays; its time jumps between 160 and 176 points (49 → 54 KB).
- **D|P same center:** 25 arrays; its time jumps at 240 points (48 KB).

So there are two opposing effects. Small kernels want small batches so their data fits in L1; large kernels want strides that are not powers of two. 192 is best on average but not for every kernel. 64-point batches, or 128 points stored with a padded stride, would serve both. I'll add this to the report and the LaTeX document. First, the report's batch-size section:

**[32]** A correction to the slowdown range: from the per-kernel table, the affected kernels are 1.15–1.8x slower at 192 points, not 1.1–1.8x. Fixing that and the D|D range:

**[33]** Next, the ranges and minimums in section 6.11, plus the capacity effect in comparison (1):

**[34]** Two statements need small corrections: D|S is also below 1 at nprim = 2 (0.99x), and the pairs below 1 in comparison (2) include P|P and D|P as well:

**[35]** Now section 1 of the report: the batch-size bullet gets the capacity caveat, and the progress table becomes the new original-vs-round-5 summary:

**[36]** Section 7's batch-size bullet needs the same nuance:

**[37]** The report builds with every placeholder filled. Now the same capacity discussion goes into the LaTeX document's batch-size subsection:

**[38]** The pages read well. The closing sentence now repeats the padded-stride point from "Rule", so I'm shortening it:

**[39]** Next, the report's files table needs the new results and the `ng3` variant:

**[40]** Now the appendix. Checking which of this prompt's later messages the log has recorded:

**[41]** Six of these messages are missing from the log. I'm adding them with their full text, then building and installing the report:
