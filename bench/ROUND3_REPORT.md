# Round 3 of agentic optimizations: report

> **Experimental.** Everything described here lives on the `experimental/codegen-optimizations`
> branch and may be rewritten, squashed or dropped before anything is merged into `main`. Validate
> the generated kernels in the host code before using them in production.

* **What:** the third round of optimizations of the SNK integral code generator made by an AI coding
  agent (Claude Code, model Claude Opus 5.5), at the request of and directed by the repository
  owner: evaluating the same-center kernels with the solid-harmonic separation of Golze et al.
  Previous rounds: round 1 `6443db9`, round 2 `6e52920` + `06e78a7`; the original generator is
  `f15df00` (`main`).
* **Date:** 2026-12-01.
* **Machine:** AMD Ryzen Threadripper 9960X (Zen 5), boost off (4.2 GHz); GCC 15.2.1 and clang 22.1.8.
* **Scope:** the 73 same-center kernels (VRR and HRR, LA + LB <= 8, both shell orders), float and
  double, nprim = 1, 2, 10. As in round 2 the S|S kernel (no recurrence) is left out of the
  results, so 72 are reported. The 73 different-center kernels are unchanged: the current generator
  produces byte-identical code for them, so the round 2 results (`ROUND2_REPORT.md`) stay valid.
* **Constraints given:** the new kernels must take the same inputs as their Cartesian
  counterparts; no changes to the different-center kernels for now (the host contracts the
  Cartesian outputs with matrices and transforms the contracted matrices to the pure basis); the
  original repository (`snk_integral_codegen`) was not modified.
* **Sources:** D. Golze, N. Benedikter, M. Iannuzzi, J. Wilhelm and J. Hutter, "Fast evaluation of
  solid harmonic Gaussian integrals for local resolution-of-the-identity methods and range-separated
  hybrid functionals", J. Chem. Phys. 146, 034105 (2017); H. Hu, G. Peslherbe, H. K. Ooi and A. Hu,
  "Computationally Efficient Molecular Integrals of Solid Harmonic Gaussian Orbitals Using Quantum
  Entanglement of Angular Momentum" (preprint); Q-Chem's purecart matrices for d and f
  (`pure/purecart_{d,f}.csv`, Schlegel & Frisch, Int. J. Quantum Chem. 54, 83 (1995), Eq. 15).

Contents: [1. Summary](#1-summary) · [2. The papers](#2-the-papers) ·
[3. Derivations](#3-derivations) · [4. Changes made in round 3](#4-changes-made-in-round-3) ·
[5. Benchmark methodology](#5-benchmark-methodology) · [6. Results](#6-results) ·
[7. Are the kernels optimal?](#7-are-the-kernels-optimal) ·
[8. Other approaches assessed](#8-other-approaches-assessed) ·
[9. Results for every kernel](#9-results-for-every-kernel) ·
[Appendix A. Prompts and console output](#appendix-a-prompts-and-console-output)

## 1. Summary

* **Speed**, same-center kernels, geometric mean over all 72 kernels, mean of 5 timings of
  128,000 grid points (double / float):

  | | nprim = 1 | nprim = 2 | nprim = 10 |
  | --- | --- | --- | --- |
  | round 3 vs round 2, GCC | 1.08 / 1.13 | 1.59 / 1.71 | 2.65 / 3.17 |
  | round 3 vs round 2, clang | 1.08 / 1.12 | 1.55 / 1.76 | 2.88 / 3.46 |
  | round 3 vs original, GCC | 1.16 / 1.25 | 1.67 / 1.85 | 3.94 / 3.71 |
  | round 3 vs original, clang | 1.23 / 1.28 | 1.77 / 2.05 | 4.37 / 4.45 |

  Largest single gains over the original: GCC 9.8x (VRR_D_I_SAMECENTER float nprim = 10), clang 10.7x (VRR_I_D_SAMECENTER float nprim = 10); over round 2: GCC
  6.2x (VRR_J_P_SAMECENTER float nprim = 10), clang 6.5x (VRR_I_P_SAMECENTER float nprim = 10).
* **Round 2's slow kernels are fixed.** All nine cases that round 2 reported as significantly slower
  than the original were same-center kernels. Eight are now 1.4–2.9x faster than the original; the
  ninth (GCC VRR D|H same-center, double, nprim = 1) runs the round 2 code by design and is not
  flagged (section 6.5).
* **No regressions:** kernels significantly slower (speedup + 2 sd < 0.95) than the original:
  0 (GCC), 0 (clang); than round 2: 0 (GCC), 0 (clang).
* **How:** for a same-center pair, P − G is the same for every primitive, and each integral
  separates exactly into a few exponent-dependent scalars per grid point (accumulated over the
  primitives) and an exponent-independent polynomial in P − G (evaluated once per grid point after
  the primitive loop). G|G: 20 operations per primitive instead of 805, plus 465 once per grid point.
  The formula used is the closed-form solution of the same-center Obara–Saika recurrence (derived in
  section 3), the Cartesian counterpart of the paper's solid-harmonic scheme.
* **Exact and accurate:** the new formula is a polynomial identity with the generator's same-center
  recurrence, checked in exact rational arithmetic for all 3,259 same-center integrals of every
  pair with LA + LB <= 8 and six SP / SPD multishell pairs (`python shg.py`). Measured errors are at the original's level (section 6.8);
  kernels more than 10x less accurate than the original: 0 (GCC), 0 (clang).
  `regress.py` passes all 840 checks with both compilers, without warnings from generated code.
* **Drop-in:** same arguments, same Cartesian outputs, same host flow. The one assumption is the
  physical one that all primitives of a same-center call share P − G (P = A).
* **Single primitive:** same-center VRR kernels also contain the round 2 code and use it for calls
  with one primitive (`SNK_SHG_MIN_NPRIM`, default 2), where it is faster for small kernels.
* **New finding, batch size:** with 128-point batches the same-center kernels with many outputs
  (F|F to G|G: 100–225) lose up to about two thirds of their speed in double precision to the
  placement of the output arrays (1 KB apart). With 120 or 136 points per batch they run 1.4–3x
  faster; the round 2 kernels are affected too (section 6.9). That is a host-side choice or an interface change (padded output stride), not made
  in this round.
* **Not changed, by analysis:** converting to pure functions inside the kernels costs more arithmetic
  than it saves in the host's contraction (section 8.1). For different-center kernels, neither paper
  nor any other scheme found in a literature search is expected to beat the current recurrence on a
  grid (sections 2.3, 8.2, 8.3).

## 2. The papers

### 2.1 Golze et al., J. Chem. Phys. 146, 034105 (2017)

**Problem.** Two-center integrals over contracted solid-harmonic Gaussians (SHGs) appear in local
resolution-of-the-identity (RI) methods and in range-separated hybrid functionals. The usual route,
Obara–Saika (OS), computes primitive Cartesian integrals with a recurrence, transforms them to
spherical (pure) functions and contracts them. Its cost grows quickly with angular momentum, and for
local operators the contraction of the primitive integrals alone takes up to half of the time
(paper, Sec. V.A). The paper evaluates instead, directly in the SHG basis:
* (a|O|b) for operators that depend on r1 − r2: overlap, Coulomb 1/r, long- and short-range Coulomb
  erf(ωr)/r and erfc(ωr)/r, Gaussian-damped Coulomb, and Gaussian operators (Sec. II.B, III);
* (a|r_a^{2n}|b), a local operator that depends on the position relative to one of the two centers
  (Sec. II.C);
* three-index overlaps (abã) where two of the three Gaussians sit on the same center, needed for
  local RI with an overlap metric (Sec. II.D);
* their Cartesian derivatives (Sec. II.E).

**Key ideas** (equation numbers are the paper's):
1. **Hobson's theorem (Eq. 10).** For a harmonic homogeneous polynomial H of degree L (a solid
   harmonic) and any radial function f(r²): H(∇) f(r²) = 2^L H(r) (d/dr²)^L f(r²). In general,
   applying a polynomial in ∇ to f(r²) produces terms with Laplacians of H; for harmonic H they all
   vanish and only the leading term survives.
2. **SHGs as operators (Eqs. 11–12).** Since (d/dr²)^L e^{−αr²} = (−α)^L e^{−αr²}, an SHG is a
   differential operator acting on the center of an s-type Gaussian:
   H(r − A) e^{−α|r−A|²} = (2α)^{−L} H(∇_A) e^{−α|r−A|²}.
3. **Two-center integrals (Eqs. 13–20).** For an operator that depends only on r1 − r2, the s-type
   integral (0_a|O|0_b) depends only on R_ab². Applying both SHG operators to it gives (Eq. 16) a sum
   of terms, each the product of a scalar derivative (0_a|O|0_b)^(k) with respect to R_ab² and an
   angular factor Q(R_ab) that does not depend on the exponents. The contraction over primitives
   is done on these few scalars (Eq. 19), not on the (2la+1)(2lb+1) primitive integrals, and the
   angular factors, built from regular solid harmonics with exponent-independent recursions
   (Sec. II.F, Eqs. 44–58), are computed once per contracted pair or even tabulated.
4. **Local operators r_a^{2n} (Eqs. 21–23, proof in App. A).** r^{2n}-weighted SHGs are again
   operators acting on s-type functions (Eq. 23, proved by induction with Hobson's theorem and the
   Leibniz rule), so (a|r_a^{2n}|b) reduces to derivatives of s-type integrals in the same way.
5. **Three-index overlaps (abã) (Eqs. 35–38).** The product of two SHGs on the same center is
   expanded with Gaunt coefficients into single SHGs times r^{l+l̃−L} (L in steps of 2), which reduces
   (abã) to case 4. This is the case closest to our same-center kernels.
6. **Derivatives (Eqs. 60–62)** follow from lower-order angular terms without a deeper recursion.

**Results (Sec. V).** Speed-ups over OS grow with l and the contraction length: for (a|O|b), 40–400
for l = 5 at contraction length K = 7 (up to about 1000 with derivatives); for (a|r^{2n}|b) up to two
orders of magnitude for h functions; with the MOLOPT basis sets 1.5–10 for hydrogen (s and p only)
and 1–2 orders of magnitude for basis sets with f functions. The gain comes from contracting scalars
instead of primitive integrals, and from angular parts that are computed once for all primitives.

### 2.2 How it applies to the SNK kernels

The SNK kernels compute 3-center 1-electron integrals (a b | 1/|r − G|) at the grid points G, for a
on center A and b on center B, with Cartesian outputs, summed over the primitive pairs inside the
kernel (with the contraction ratios of multishells). Their inputs per primitive pair and grid
point are scaled_boys_N = K_ab (2π/p) F_N(p|P − G|²), P − G and p (section 3.1).

* **Same center (A = B): the separation applies fully.** P = A for every primitive pair, so
  P − G is the same for all primitives, and the angular part of an integral depends only on P − G.
  This is the paper's (abã) case, with the third Gaussian replaced by a point charge at the grid
  point. Section 3 derives the formula.
* **Different centers: it does not carry over.** Our s-type integral,
  (2π/p) e^{−ρR_ab²} F_0(p|P − G|²), depends on P − G, and P = (αA + βB)/p moves with the exponents.
  The angular factors therefore change with every primitive pair and every grid point, and nothing
  exponent-independent can be factored out. Rough count for G|G: about 81 outputs × 250 terms per
  primitive and grid point, against 3437 operations for the current HGP body.

### 2.3 Hu, Peslherbe, Ooi & Hu (preprint)

**What it does.** The building block is the same as Golze's: a solid-harmonic Gaussian is a
solid-harmonic gradient operator on an s-Gaussian (Hobson, Eq. 3). The difference is the route,
which the authors call vector coupling:
1. Each orbital's solid harmonic is moved from its own center to the Gaussian product center P
   with the solid-harmonic addition theorem (Eqs. 7–8): Y_la(r−a) = Σ ε·Y_{la−l1}(P−a)·Y_{l1}(r−P).
   By homogeneity the (β/p) powers combine with Y(a−b) into Y(P−a), so only PA, PB are needed.
2. The two harmonics, now on the same center, are multiplied with Wigner 3j / Gaunt coefficients
   (Eq. 12) into Σ |r−P|^{l1+l2−lp} Y_{lp,mp}(r−P).
3. Each term's nuclear-attraction integral is Y_{lp,mp}(c−P)·(−d/dp)^k [2π F_lp(p|c−P|²)/p] (Eq. 13,
   with ∫₀¹u^{2l}e^{−Tu²}du = F_l(T)).
4. Eqs. 14–16 extend this to four-center two-electron integrals, which do not concern us.

The claimed speedups (Table 1, Fig. 1: L²P² + LP² vs L⁷P²; "up to 4 orders of magnitude") are
scaling estimates against a textbook McMurchie–Davidson scheme, not timings. They leave out the step
that combines the exponent-independent coefficient array with the solid harmonics and radial
factors for every output: about (2la+1)(2lb+1) × (number of coupled terms) per primitive pair and
per potential center. In our kernels the potential center is the grid point, so that step is the
per-grid-point work.

The assessment for our kernels is in section 8.2: for same-center kernels the method reduces to the
same formula as section 3.2; for different-center kernels it would be about 3–4x more work.

## 3. Derivations

### 3.1 Notation and kernel inputs

For one primitive pair with exponents α (on A) and β (on B), p = α + β and P = (αA + βB)/p. Per
grid point G the kernels receive

* sb_N = `scaled_boys_N` = K_ab (2π/p) F_N(T), T = p |P − G|², N = 0 .. LA + LB, where F_N is the
  Boys function and K_ab holds e^{−αβ|A−B|²/p} and whatever normalization and contraction factors
  the host includes;
* u = P − G (`PGx`, `PGy`, `PGz`) and p, from which the kernels form tpi = 1/(2p).

Below, δ = tpi/2 = 1/(4p) (the generator's `htpi`). For a same-center pair (A = B = P) the product
of a Cartesian component x^a of shell A and x^b of shell B is the single monomial x^e, e = a + b,
measured from A. Every output therefore depends only on e = (I, J, K), of degree D = I + J + K =
LA + LB, and a block (LA, LB) has only (D+1)(D+2)/2 distinct values. [e]^(m) denotes the OS auxiliary
integral of x^e with Boys index offset m, and [e] = [e]^(0). With P = A the OS recurrence loses its
PA term:

    [e + 1_k]^(m) = −u_k [e]^(m+1) + e_k tpi ( [e − 1_k]^(m) − [e − 1_k]^(m+1) ),    [0]^(m) = sb_m.

### 3.2 Route 1, the paper's: Hobson's theorem

1. **Decomposition into solid harmonics.** Every homogeneous polynomial of degree D decomposes
   uniquely as x^e = Σ_k r^{2k} H_{D−2k}(r), with H_L harmonic (ΔH_L = 0) and homogeneous of degree L
   (the Fischer decomposition; in the paper this enters through the Gaunt expansion, Eqs. 35–38).
2. **Operators.** By Hobson's theorem, H_L(r − A) e^{−p|r−A|²} = (2p)^{−L} H_L(∇_A) e^{−p|r−A|²}, and
   r_a^{2k} e^{−p r_a²} = (−∂/∂p)^k e^{−p r_a²}.
3. **The s-type potential.** ∫ e^{−p|r−A|²} / |r − G| dr = (2π/p) F_0(p s), s = |A − G|². H_L(∇_A)
   acts on a radial function of A − G, so Hobson's theorem applies again. With
   d/ds F_n(ps) = −p F_{n+1}(ps):
   H_L(∇_A) (2π/p) F_0(ps) = 2^L H_L(A − G) (2π/p) (−p)^L F_L(ps) = (2p)^L H_L(G − A) (2π/p) F_L(ps).
   The factors (2p)^{±L} cancel, and since H_L(r − A) does not depend on p,

       ∫ H_L(r − A) r_a^{2k} e^{−p r_a²} / |r − G| dr = H_L(G − A) · R_{L,k},
       R_{L,k} = (−∂_p)^k [ (2π/p) F_L(ps) ] = (2π/p) Σ_{b=0..k} (k!/b!) p^{−(k−b)} s^b F_{L+b}(ps)

   (Leibniz rule with (−∂_p)^j p^{−1} = j! p^{−j−1} and (−∂_p) F_n(ps) = s F_{n+1}(ps)). Every term
   is positive.
4. **In the kernel inputs** (p^{−1} = 2 tpi, s = u·u, G − A = −u, H_L(−u) = (−1)^L H_L(u)):

       [x^e] = (−1)^D Σ_k H_{D−2k}(u) · R_{D−2k,k},    R_{L,k} = Σ_b (k!/b!) (2 tpi)^{k−b} s^b sb_{L+b}.

   The exponents enter only the scalars R, which can be summed over the primitives; the angular
   factors H_L(u) are the same for all primitives. Hu et al.'s Eq. 13 is the same formula.

### 3.3 Route 2, used in the generator: closed form of the same-center recurrence

Let d^i sb_n = Σ_{j=0..i} C(i, j) (−1)^j sb_{n+j} be the i-th forward difference (d^0 sb_n = sb_n,
d^{i+1} sb_n = d^i sb_n − d^i sb_{n+1}), and Δ the Laplacian.

**Theorem.** For every e and m >= 0,

    [e]^(m) = (−1)^{|e|} Σ_{i >= 0} (Δ^i x^e)(u) · δ^i / i! · d^i sb_{m + |e| − 2i}.

(Δ^i x^e = 0 for 2i > |e|, so the sum is finite.)

**Lemma.** For any polynomial f, Δ^i (x_k f) = x_k Δ^i f + 2i ∂_k Δ^{i−1} f. *Proof:*
Δ(x_k f) = x_k Δf + 2 ∂_k f, and Δ commutes with ∂_k; by induction,
Δ^{i+1}(x_k f) = Δ(x_k Δ^i f + 2i ∂_k Δ^{i−1} f) = x_k Δ^{i+1} f + 2 ∂_k Δ^i f + 2i ∂_k Δ^i f.

**Proof of the theorem** by induction on |e|. For e = 0 only i = 0 contributes and the formula gives
sb_m. Assume it holds for degrees D and D − 1, and let |e| = D, f_e = x^e. The two terms of the
recurrence for [e + 1_k]^(m) are:

* −u_k [e]^(m+1) = (−1)^{D+1} Σ_i u_k (Δ^i f_e)(u) · δ^i/i! · d^i sb_{m+(D+1)−2i}.
* e_k tpi ([e − 1_k]^(m) − [e − 1_k]^(m+1)) = (−1)^{D+1} Σ_i e_k tpi (Δ^i f_{e−1_k})(u) δ^i/i!
  (d^i sb_{m+D−1−2i} − d^i sb_{m+D−2i}) = (−1)^{D+1} Σ_i e_k tpi (Δ^i f_{e−1_k})(u) δ^i/i!
  d^{i+1} sb_{m+D−1−2i}. Shifting i → i − 1 and using tpi δ^{i−1}/(i−1)! = 2i δ^i/i!, this is
  (−1)^{D+1} Σ_i 2i e_k (Δ^{i−1} f_{e−1_k})(u) · δ^i/i! · d^i sb_{m+(D+1)−2i}.

Both sums have the same radial factor, and since e_k f_{e−1_k} = ∂_k f_e, their angular factors add
up to x_k Δ^i f_e + 2i ∂_k Δ^{i−1} f_e = Δ^i (x_k f_e) = Δ^i f_{e+1_k} by the lemma. This is the
formula for e + 1_k. ∎

The proof uses nothing about the Boys functions: the formula is a polynomial identity in independent
sb_n, tpi and u, so it reproduces the generator's recurrence exactly for any input values. With
m = 0 and summed over the primitives (with the contraction ratios of multishells):

    [e] = (−1)^D Σ_i (Δ^i x^e)(u) · Γ_{D,i},    Γ_{D,i} = Σ_prim ratio · δ^i/i! · d^i sb_{D−2i}.

As in route 1, the exponents enter only the ⌊D/2⌋ + 1 scalars Γ_{D,i} of each block, and the angular
factors are the same for all primitives.

### 3.4 The two routes compared

For [xx] (D = 2; Δx² = 2): route 2 gives [xx] = u_x² sb_2 + 2δ (sb_0 − sb_1) = u_x² sb_2 +
tpi (sb_0 − sb_1), the OS result. Route 1, with x² = (x² − r²/3) + r²/3 and R_{0,1} = 2 tpi sb_0 +
s sb_1, gives [xx] = (u_x² − s/3) sb_2 + (2 tpi sb_0 + s sb_1)/3. The difference,
(s/3)(sb_1 − sb_2) − (tpi/3)(sb_0 − 3 sb_1), vanishes only through the Boys downward recursion
2T F_{n+1} = (2n + 1) F_n − e^{−T} (here 2T (F_1 − F_2) = F_0 − 3F_1, i.e. s (sb_1 − sb_2) =
tpi (sb_0 − 3 sb_1)). So the two routes give the same integrals, but only route 2 is an identity
with the existing kernels for arbitrary inputs. That is why the generator uses it:

* it equals the existing recurrence for any input values, so the new kernels agree with the old
  ones up to the rounding of the operations, also for inputs that are not exactly Boys-consistent
  (rounded host values, and the random inputs of `regress.py`);
* it needs no decomposition into solid harmonics, and all coefficients of the angular part are
  positive integers.

Both routes have the property that matters: per primitive only a few scalars, and an
exponent-independent angular part.

### 3.5 Factorization over the axes

With the multinomial expansion Δ^i = Σ_{i1+i2+i3=i} i!/(i1! i2! i3!) ∂_x^{2i1} ∂_y^{2i2} ∂_z^{2i3} and
∂_x^{2i1} x^I = I!/(I − 2i1)! x^{I−2i1},

    (Δ^i x^e) / i! = Σ_{i1+i2+i3=i} X_{I,i1}(x) X_{J,i2}(y) X_{K,i3}(z),    X_{n,i}(t) = n! / ((n − 2i)! i!) t^{n−2i}.

The 1/i! cancels, and with A_n = (−1)^D δ^n Σ_prim ratio · d^n sb_{D−2n} (= (−1)^D n! Γ_{D,n}):

    [I, J, K] = Σ_{i1, i2, i3} A_{i1+i2+i3} X_{I,i1}(u_x) X_{J,i2}(u_y) X_{K,i3}(u_z).

The kernels evaluate this as nested partial sums, shared between the outputs of a block:

    W_{K,m}   = Σ_{i3} X_{K,i3}(u_z) A_{m+i3}
    V_{J,K,l} = Σ_{i2} X_{J,i2}(u_y) W_{K,l+i2}
    [I, J, K] = Σ_{i1} X_{I,i1}(u_x) V_{J,K,i1}

Per primitive only the A_n of every (LA, LB) block are computed and accumulated (⌊D/2⌋ + 1 values per
block: 5 for D = 8). After the primitive loop the finish step evaluates the powers of u, then W, V
and the integrals, once per grid point. Outputs with the same product monomial share one value.

### 3.6 Examples, and the generated code

* p|s (D = 1): A_0 = −sb_1, so [x] = −u_x sb_1.
* p|p and d|s (D = 2): A_0 = sb_2, A_1 = δ (sb_0 − sb_1), X_{2,1} = 2, so [xx] = u_x² sb_2 +
  tpi (sb_0 − sb_1) and [xy] = u_x u_y sb_2.
* f|s, [xxx] (D = 3): A_0 = −sb_3, A_1 = −δ (sb_1 − sb_2), X_{3,1}(t) = 6t, so [xxx] = −u_x³ sb_3 −
  3 tpi u_x (sb_1 − sb_2). By the recurrence: [xxx] = −u_x [xx]^(1) + 2 tpi ([x]^(0) − [x]^(1)) =
  −u_x (u_x² sb_3 + tpi (sb_1 − sb_2)) − 2 tpi u_x (sb_1 − sb_2), the same.

The generated HRR P|P same-center kernel (`HRR_P_P_SAMECENTER.C`, abridged; the `//` comments are
added here). The per-primitive loop accumulates A_0 and A_1:

```c++
    const T htpi = T(0.25) / v_p[prim];
    ...
    for (int g = 0; g < n; ++g) {
        { const T r = scaled_boys_2[g]; if (ACCUMULATE) acc_0[g] += r; else acc_0[g] = r; }
        { const T r = htpi*(scaled_boys_0[g] - scaled_boys_1[g]); if (ACCUMULATE) acc_1[g] += r; else acc_1[g] = r; }
    }
```

and the finish step, once per grid point, builds the nine outputs from six distinct values:

```c++
    for (int g = 0; g < n; ++g) {
        const T s_p_0_2 = PGx[g]*PGx[g];
        const T x0 = 2*base_integral_1[g];
        const T s_u_0_2_0_0 = base_integral_0[g]*s_p_0_2 + x0;     // [xx]
        const T s_v_0_1_0_0 = PGy[g]*base_integral_0[g];
        const T s_u_0_1_1_0 = PGx[g]*s_v_0_1_0_0;                  // [xy]
        ...
        integral_0[g] = s_u_0_2_0_0;   // (x|x)
        integral_1[g] = s_u_0_1_1_0;   // (x|y)
        ...
        integral_3[g] = s_u_0_1_1_0;   // (y|x), the same monomial
        ...
    }
```

### 3.7 Operation counts

Per grid point, from the generator's cost model (`codegen.count_ops`, an FMA counted as two
operations), for LA >= LB. "Round 2" is the per-primitive body of the round 2 VRR kernel; the `shg`
counts are the same for both shell orders and for the HRR kernels:

| kernel (same center) | outputs / distinct values | round 2, per primitive | shg, per primitive | shg, once per grid point | shg / round 2 at nprim = 1 | nprim = 2 | nprim = 10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 3 / 3 | 6 | 1 | 3 | 0.67 | 0.42 | 0.22 |
| P\|P | 9 / 6 | 16 | 2 | 15 | 1.06 | 0.59 | 0.22 |
| D\|S | 6 / 6 | 16 | 2 | 15 | 1.06 | 0.59 | 0.22 |
| D\|P | 18 / 10 | 37 | 3 | 38 | 1.11 | 0.59 | 0.18 |
| D\|D | 36 / 15 | 70 | 6 | 75 | 1.16 | 0.62 | 0.19 |
| F\|S | 10 / 10 | 37 | 3 | 38 | 1.11 | 0.59 | 0.18 |
| F\|P | 30 / 15 | 70 | 6 | 75 | 1.16 | 0.62 | 0.19 |
| F\|D | 60 / 21 | 136 | 7 | 131 | 1.01 | 0.53 | 0.15 |
| F\|F | 100 / 28 | 274 | 12 | 211 | 0.81 | 0.43 | 0.12 |
| G\|S | 15 / 15 | 70 | 6 | 75 | 1.16 | 0.62 | 0.19 |
| G\|P | 45 / 21 | 136 | 7 | 131 | 1.01 | 0.53 | 0.15 |
| G\|D | 90 / 28 | 274 | 12 | 211 | 0.81 | 0.43 | 0.12 |
| G\|F | 150 / 36 | 459 | 13 | 320 | 0.73 | 0.38 | 0.10 |
| G\|G | 225 / 45 | 805 | 20 | 465 | 0.60 | 0.31 | 0.08 |
| H\|S | 21 / 21 | 136 | 7 | 131 | 1.01 | 0.53 | 0.15 |
| H\|P | 63 / 28 | 274 | 12 | 211 | 0.81 | 0.43 | 0.12 |
| H\|D | 126 / 36 | 459 | 13 | 320 | 0.73 | 0.38 | 0.10 |
| H\|F | 210 / 45 | 805 | 20 | 465 | 0.60 | 0.31 | 0.08 |
| I\|S | 28 / 28 | 274 | 12 | 211 | 0.81 | 0.43 | 0.12 |
| I\|P | 84 / 36 | 459 | 13 | 320 | 0.73 | 0.38 | 0.10 |
| I\|D | 168 / 45 | 805 | 20 | 465 | 0.60 | 0.31 | 0.08 |
| J\|S | 36 / 36 | 459 | 13 | 320 | 0.73 | 0.38 | 0.10 |
| J\|P | 108 / 45 | 805 | 20 | 465 | 0.60 | 0.31 | 0.08 |
| K\|S | 45 / 45 | 699 | 20 | 465 | 0.69 | 0.36 | 0.10 |

The per-primitive work drops by 6–40x. The finish step costs about as much as one primitive of the
old body, so the new scheme is cheaper from nprim = 2 on for every kernel, and at nprim = 1 for the
larger ones.

### 3.8 Verification

`shg.check_against_os(vLA, vLB)` (run by `python shg.py`) evaluates the new formula and the generator's own same-center
recurrence (the DAG form `recurrences.build_VRR_dag`; the unrolled `do_VRR_multishell` too up to
degree 7) in exact rational arithmetic, for random rational sb_n, tpi and u. All 3,259 same-center
integrals agree exactly: every single-shell pair with LA + LB <= 8 and the SP|SP, SPD|P, P|SPD,
SPD|SP, SP|SPD and SPD|SPD multishell pairs (2 s).
Since the identity is exact, the generated kernels can differ from the old ones only by rounding.

## 4. Changes made in round 3

All generator changes are in `codegen.py` and the new `shg.py` (174 lines). After the code
review of section 4.8, `codegen.py` is 840 lines (round 2: 731). `generate_vrr` /
`generate_hrr` keep their signatures and only gained keyword options. The generated kernels keep
their interface.

### 4.1 `shg.py` (new)

* `blocks(vLA, vLB)`: the (LA, LB) blocks of a (multi)shell pair in output order, with the index of
  the contraction ratio each block uses (none for the last block, as in the other methods).
* `radial_exprs(D)`: the per-primitive scalars A_n = (−1)^D htpi^n d^n sb_{D−2n}, n = 0 .. D/2, in
  terms of `htpi` = tpi/2 (a per-primitive scalar, so that no rational constants appear in the
  code: the code printer writes rationals as double literals, which would promote the float
  kernels to double arithmetic).
* `prim_targets(vLA, vLB)`: all accumulators of a kernel, with their ratio indices and per-block
  offsets.
* `finish_dag(vLA, vLB)`: the finish step as a DAG of memoized nodes (powers of u, W, V and the
  integrals of section 3.5), outputs in the order of `recurrences.vrr_targets_multishell`.
* `check_against_os(vLA, vLB)`: the exact verification of section 3.8; `python shg.py [lmax]` runs
  it for every pair.

### 4.2 `codegen.py`

* **`method='shg'`** (same-center kernels only; `resolve_method` rejects it for different-center
  kernels) and **`generate_shg`**, which writes a same-center VRR or HRR kernel:
  * the per-primitive body (`write_prim_kernel`, as for the other methods) computes the A_n and
    accumulates them in an on-stack tile (`write_tile_struct`, `write_tiled_prims` from round 2);
    `write_prim_kernel` declares `htpi = T(0.25) / v_p[prim]` when used;
  * a finish step (`write_finish_step`, shared with the HRR step) builds the integrals from the
    tile and P − G of the first primitive and writes them to the output array, for every tile (and
    for the small-batch path, when gb_size is smaller than a tile);
  * the finish DAG goes through the round 2 machinery: `dag_cse`, `resolve_store_order`, `schedule`
    and `count_ops`.
* **Fallback for one primitive (VRR kernels).** `generate_vrr` can write its normal kernel as a static
  function into an open file (internal options `_into`, `_name`). A same-center VRR kernel contains
  that kernel (`{name}_os`, the round 2 body), the `shg` body in its own non-inlined function
  (`{name}_shg`, so that the fallback does not pay for the tile's stack frame), and a public function
  that dispatches on nprim. The threshold is the macro `SNK_SHG_MIN_NPRIM` (generator option
  `shg_min_nprim`, default 2; override with `-DSNK_SHG_MIN_NPRIM=...`). HRR kernels use `shg` for
  every nprim.
* **`method='auto'`** now selects `shg` for same-center kernels when tiling is on (`tile_bytes`, the
  default); untiled generation and different-center kernels are unchanged.
* Method documentation and the new option in the comments at the top of `codegen.py`.
* The output directory `dname` is now created together with any missing parent directories, so it
  can be a nested path (added after the first round 3 commit, for the `main.py` examples).

### 4.3 Structure of a generated same-center kernel

```text
VRR_X_Y_SAMECENTER.C
  VRR_X_Y_SAMECENTER_os(...)            round 2 kernel (static): recurrence, tiled for nprim >= 3
  VRR_X_Y_SAMECENTER_tile<T>            tile size: 64 grid points (SNK_TILE_BYTES, SNK_TILE_MAX)
  VRR_X_Y_SAMECENTER_prim<T,...>(...)   per primitive: A_n -> tile (overwrite or accumulate)
  VRR_X_Y_SAMECENTER_fin<T,...>(...)    per tile: tile + P - G of primitive 0 -> integrals
  VRR_X_Y_SAMECENTER_shg(...)           noinline: loop over tiles { prim 0, prim 1.., fin }
  VRR_X_Y_SAMECENTER(...)               public: nprim < SNK_SHG_MIN_NPRIM ? _os : _shg
HRR_X_Y_SAMECENTER.C                    the same without _os; the public function is the shg body
```

The public VRR function, for example:

```c++
template <typename T>
void VRR_P_P_SAMECENTER(T* integrals, const T* v_scaled_boys, const T* v_p, const T* v_PGx,
                        const T* v_PGy, const T* v_PGz, int nprim, int gb_size)
{
    if (nprim < 1) return;
    if (nprim < SNK_SHG_MIN_NPRIM) VRR_P_P_SAMECENTER_os<T>(integrals, v_scaled_boys, v_p, v_PGx, v_PGy, v_PGz, nprim, gb_size);
    else VRR_P_P_SAMECENTER_shg<T>(integrals, v_scaled_boys, v_p, v_PGx, v_PGy, v_PGz, nprim, gb_size);
}
```

### 4.4 Interface and assumptions

* Same arguments and the same Cartesian outputs in the same order. Multishell kernels (SP, SPD) take
  the contraction ratios as before.
* **P − G is read from the first primitive** (`v_PGx[0*gb_size + g]`, ...). All primitives of a
  same-center call must therefore share P − G, which holds whenever A = B exactly. The old kernels
  read every primitive's P − G, so a host that calls a same-center kernel for two slightly different
  centers would now get different results.
* An HRR same-center kernel no longer reads or writes its `base_integrals` argument (as for tiled HRR
  kernels in round 2).
* A call uses at most `SNK_TILE_BYTES` (16 KB by default) of extra stack, as in round 2.

### 4.5 Tests and benchmark tools (`bench/`)

* **Physically consistent same-center inputs.** The test and timing inputs used to give same-center
  kernels a different P − G for every primitive, and the physical inputs put B 2.5 bohr from A. No
  real same-center pair produces either. The old kernels accepted such inputs (the reference used the
  same inputs), but the new ones rely on P − G being shared, and failed the regression tests with
  them (relative error 1.4) until the inputs were fixed. Now same-center kernels get one P − G for all
  primitives (the C++ `make_inputs` in `common.py`, `sweep.py` random and timing inputs) and B = A (`sweep.py`
  physical inputs). The timings of the Cartesian kernels do not depend on these values.
* `regress.py`: new settings `ng_shg` (`method='shg'`), `ng_shg_tile_min` (`method='shg'`,
  64-byte tiles: full tiles, the overlapping last tile and the small-batch path) and
  `ng_shg_fallback` (`shg_min_nprim = 4`, so that the 3-primitive tests take the fallback): 12
  generator settings, 840 checks per compiler.
* `sweep.py`: variants `ng2` (the round 2 generator, commit `06e78a7`, generated from git like `orig`
  and `ng1`) and `ng_shg` (`method='shg'` for same-center kernels, no fallback); the generator script
  of the bench tools applies `method='shg'` to same-center kernels only.

### 4.6 Documentation

`README.md` (`method='shg'`, the `auto` rule, `shg_min_nprim`, the P − G assumption),
`bench/README.md` (round 3 section, files), this report, and the raw results in
`bench/results/zen5/round3/`.

`main.py` (added after the first round 3 commit) keeps its two default examples (`python main.py`)
and now also contains commented examples of every generator option for every kernel type: VRR and
HRR kernels, different and same center, and multishells (SP, SPD). `python main.py --list` lists
them, `python main.py --all` runs all of them (each into its own directory under `SNK_EXAMPLES/`,
since several generate the same kernel with different options), `python main.py NAME` runs one.
The comments explain what each option changes in the generated code and when to use it, the
kernel types and their arguments, and the compile-time macros. All examples generate in about 15 s,
and the 30 generated files compile without warnings with `-Wall -Werror` under GCC and clang.

### 4.7 What did not change

The different-center kernels (byte-identical to round 2; checked for all 73), the recurrence
formulations, tiling, statement ordering and every option of round 2, and the generator's
behaviour with `tile_bytes=0` (untiled) or an explicit `method` other than `shg`.

### 4.8 Code review and cleanup

At the end of the round the whole code base was reviewed for unused, redundant or unnecessarily long
code (prompt 12). Changes:

* **`codegen.py`:**
  * the HRR step and the `shg` finish step are written by one function (`write_finish_step`);
  * prototypes (`prototypes`) and the `SNK_NOINLINE` macro are each built in one place;
  * `generate_shg` and `bench/opcount.py` share `shg_exprs`;
  * `greedy_order` keeps a plain list of ready statements (it kept a heap that it scanned and
    re-heapified at every step);
  * removed: a one-line wrapper (`is_grid_dependent`), parameters and locals that were never used,
    a duplicated branch, an import inside a function.
* **`recurrences.py`:** `do_VRR_multishell` / `do_HRR_multishell` iterate over
  `vrr_targets_multishell` (one definition of the output order instead of three nested loops);
  `get_hrr_blist` and `HRR_ltr` / `HRR_rtl` without the duplicated same-center branches; two wrong
  error messages fixed.
* **`codestrings.py`:** the kernel arguments as one table, from which the template, float and
  double argument lists are built (86 → 40 lines). This fixes four doc comments in the generated
  headers (`v_PAy`, `v_PAz`, `ABy`, `ABz` were described as "(Px - Ax)" and "(Ax - Bx)").
* **`shg.py`:** `python shg.py` runs the exact verification, which had no entry point.
* **Bench tools:** `bench.py` (the round 1 harness; broken with its default stride-padding variant
  since round 2, and superseded by `sweep.py`) removed; `sweep.py` uses the shared generation
  script and generator export of `common.py` instead of its own copies, and now hashes and exports
  `shg.py` too (before, a change in `shg.py` alone would have reused stale kernels, and a commit with
  `shg.py` could not be exported as a variant); `opcount.py` counts `shg`, and its `auto` column
  reports what the generator builds for same-center kernels.

In total 3,139 → 2,836 lines of Python. **Verification:**

* The generated code is unchanged: 2,064 files (14 option settings, including every option `main.py`
  demonstrates, for every kernel with LA + LB <= 5 and the SP / SPD multishells, and the defaults
  for every kernel with LA + LB <= 8) are identical before and after the cleanup apart from the four
  doc comments, and all 146 default kernels are identical to the kernels timed for this report. The
  compiled kernels, and therefore their speed, are the same.
* `regress.py` passes all 840 checks with GCC and clang without warnings; `python shg.py` confirms
  the exact identity (3,259 integrals); all `main.py` examples generate and compile without
  warnings (`-Wall -Werror`, both compilers).
* A short timing run with the cleaned-up `sweep.py` reproduces the timings of this report:
  GCC, five kernels (three same-center, two different-center), 128,000 points, 3 repeats,
  variants `orig`, `ng2` (exported from git with the new `export_generator`) and `ng`
  (`results/zen5/round3/cleanup_check_gcc.tsv.gz`). "Report run" is the run of section 6 for the
  same-center kernels and the round 2 run (`results/zen5/sweep_gcc.tsv.gz`) for the different-center
  ones, whose code has not changed since round 2. All ratios are 0.94–1.04, within the run-to-run
  variation (section 6.7), and the speedups over the original agree:

  | kernel | precision | nprim | this run, round 3 (µs) | report run (µs) | ratio | this run, round 3 / original | report run |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | HRR_G_F | double | 1 | 7036.4 ± 151.6 | 6684.9 ± 238.8 | 0.95 | 2.09 | 2.24 |
  | HRR_G_F | double | 2 | 8868.9 ± 150.4 | 8752.0 ± 122.8 | 0.99 | 2.16 | 2.22 |
  | HRR_G_F | double | 10 | 27498.6 ± 706.3 | 28194.3 ± 843.9 | 1.03 | 2.40 | 2.33 |
  | HRR_G_F | float | 1 | 2242.0 ± 50.4 | 2255.0 ± 23.2 | 1.01 | 2.74 | 2.72 |
  | HRR_G_F | float | 2 | 3633.9 ± 32.4 | 3591.6 ± 40.8 | 0.99 | 2.31 | 2.31 |
  | HRR_G_F | float | 10 | 14304.2 ± 361.7 | 14556.4 ± 426.0 | 1.02 | 2.06 | 2.05 |
  | HRR_G_G_SAMECENTER | double | 1 | 7170.3 ± 356.1 | 7056.5 ± 179.6 | 0.98 | 1.16 | 1.17 |
  | HRR_G_G_SAMECENTER | double | 2 | 7333.5 ± 195.0 | 7328.5 ± 248.4 | 1.00 | 1.33 | 1.34 |
  | HRR_G_G_SAMECENTER | double | 10 | 9925.5 ± 93.0 | 9981.8 ± 295.0 | 1.01 | 2.76 | 2.62 |
  | HRR_G_G_SAMECENTER | float | 1 | 1370.8 ± 20.8 | 1378.4 ± 37.5 | 1.01 | 1.90 | 1.93 |
  | HRR_G_G_SAMECENTER | float | 2 | 1454.8 ± 30.1 | 1457.6 ± 45.7 | 1.00 | 2.24 | 2.27 |
  | HRR_G_G_SAMECENTER | float | 10 | 2498.8 ± 19.4 | 2481.7 ± 63.0 | 0.99 | 4.00 | 4.09 |
  | VRR_F_D_SAMECENTER | double | 1 | 968.8 ± 44.4 | 957.3 ± 30.3 | 0.99 | 1.01 | 1.11 |
  | VRR_F_D_SAMECENTER | double | 2 | 1143.6 ± 55.2 | 1129.6 ± 26.1 | 0.99 | 1.66 | 1.69 |
  | VRR_F_D_SAMECENTER | double | 10 | 2467.7 ± 93.3 | 2441.0 ± 15.5 | 0.99 | 6.10 | 6.11 |
  | VRR_F_D_SAMECENTER | float | 1 | 171.9 ± 2.3 | 178.8 ± 11.2 | 1.04 | 1.23 | 1.16 |
  | VRR_F_D_SAMECENTER | float | 2 | 245.4 ± 11.0 | 234.1 ± 3.4 | 0.95 | 2.06 | 2.26 |
  | VRR_F_D_SAMECENTER | float | 10 | 862.9 ± 23.1 | 880.9 ± 24.1 | 1.02 | 5.16 | 4.64 |
  | VRR_G_F | double | 1 | 4681.8 ± 303.8 | 4409.2 ± 21.7 | 0.94 | 5.04 | 5.64 |
  | VRR_G_F | double | 2 | 8532.7 ± 173.0 | 8620.5 ± 79.2 | 1.01 | 5.53 | 5.64 |
  | VRR_G_F | double | 10 | 36907.6 ± 547.8 | 36199.2 ± 759.6 | 0.98 | 6.68 | 6.85 |
  | VRR_G_F | float | 1 | 2162.7 ± 15.7 | 2128.1 ± 25.2 | 0.98 | 5.44 | 5.54 |
  | VRR_G_F | float | 2 | 4225.1 ± 162.6 | 4138.5 ± 47.9 | 0.98 | 5.59 | 5.70 |
  | VRR_G_F | float | 10 | 17043.7 ± 665.5 | 17035.9 ± 777.3 | 1.00 | 7.25 | 7.26 |
  | VRR_G_G_SAMECENTER | double | 1 | 8399.0 ± 152.0 | 8398.8 ± 139.4 | 1.00 | 1.00 | 1.01 |
  | VRR_G_G_SAMECENTER | double | 2 | 7346.2 ± 225.8 | 7438.3 ± 524.6 | 1.01 | 2.28 | 2.26 |
  | VRR_G_G_SAMECENTER | double | 10 | 9913.9 ± 128.4 | 10197.8 ± 408.7 | 1.03 | 9.46 | 9.21 |
  | VRR_G_G_SAMECENTER | float | 1 | 1621.7 ± 33.5 | 1616.3 ± 9.5 | 1.00 | 1.04 | 1.04 |
  | VRR_G_G_SAMECENTER | float | 2 | 1444.5 ± 19.1 | 1455.4 ± 41.8 | 1.01 | 2.29 | 2.27 |
  | VRR_G_G_SAMECENTER | float | 10 | 2515.1 ± 11.0 | 2553.6 ± 60.5 | 1.02 | 9.44 | 9.40 |

## 5. Benchmark methodology

As in round 2 (`bench/README.md`, `ROUND2_REPORT.md` section 4):

* every same-center kernel with LA + LB <= 8 (VRR and HRR, both shell orders), float and double,
  nprim = 1, 2, 10, gb_size = 128;
* each timing covers 128,000 grid points: 1000 calls on 128-point sub-batches with distinct grid
  inputs (Boys values, P − G), output buffers reused (as in the host, which consumes them per
  batch);
* 5 repeats, each a separate run with its own code and data layout (padding objects in the link
  order, heap and stack offsets), mean ± sample standard deviation; pinned to CPU 5, boost off;
* a separate accuracy check on one 128-point batch against a long double reference (the round 1
  kernels instantiated with `long double`, compiled without fast-math), on random inputs and on
  physically consistent inputs (grid points around the center, some close to it), outputs
  pre-filled with NaN;
* variants: `orig` (original generator), `ng1` (round 1), `ng2` (round 2, as committed), `ng`
  (round 3); compilers GCC 15.2.1 and clang 22.1.8 with
  `-std=c++11 -O3 -march=native -ffast-math -fopenmp-simd`.

New in this round: same-center inputs share P − G across the primitives, and the physical inputs use
B = A (section 4.5). An earlier run (`results/zen5/round3/shg_nofallback_*`) timed `shg` without
the fallback (variant `ng_shg`) against the round 2 kernels; it is used in sections 6.3 and 6.4.

## 6. Results

### 6.1 Speedup over the original and over round 2

Geometric mean [min .. max] over the kernels of each group. GCC, round 3 vs original:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR same-center | 1.06 [0.90 .. 1.48] | 1.74 [1.06 .. 2.80] | 4.94 [2.20 .. 9.64] | 1.12 [0.87 .. 1.54] | 1.83 [1.13 .. 2.52] | 4.29 [2.05 .. 9.77] |
| HRR same-center | 1.35 [1.06 .. 1.98] | 1.56 [1.15 .. 2.43] | 2.76 [2.06 .. 5.14] | 1.49 [1.08 .. 2.00] | 1.87 [1.34 .. 2.47] | 2.95 [1.96 .. 4.71] |
| all | 1.16 [0.90 .. 1.98] | 1.67 [1.06 .. 2.80] | 3.94 [2.06 .. 9.64] | 1.25 [0.87 .. 2.00] | 1.85 [1.13 .. 2.52] | 3.71 [1.96 .. 9.77] |

GCC, round 3 vs round 2:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR same-center | 1.00 [0.79 .. 1.04] | 1.73 [1.07 .. 2.68] | 3.00 [2.18 .. 5.27] | 1.02 [0.96 .. 1.07] | 1.76 [1.12 .. 2.43] | 3.55 [1.92 .. 6.18] |
| HRR same-center | 1.23 [1.03 .. 1.68] | 1.40 [1.11 .. 1.97] | 2.18 [1.58 .. 3.23] | 1.34 [1.17 .. 1.68] | 1.63 [1.40 .. 1.96] | 2.66 [2.10 .. 3.61] |
| all | 1.08 [0.79 .. 1.68] | 1.59 [1.07 .. 2.68] | 2.65 [1.58 .. 5.27] | 1.13 [0.96 .. 1.68] | 1.71 [1.12 .. 2.43] | 3.17 [1.92 .. 6.18] |

clang, round 3 vs original:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR same-center | 1.12 [0.91 .. 2.32] | 1.87 [1.05 .. 3.68] | 5.37 [2.48 .. 10.52] | 1.10 [0.92 .. 2.25] | 2.07 [1.18 .. 3.80] | 5.06 [2.33 .. 10.71] |
| HRR same-center | 1.42 [1.05 .. 2.32] | 1.63 [1.13 .. 3.06] | 3.16 [2.19 .. 6.58] | 1.63 [1.15 .. 2.25] | 2.03 [1.49 .. 3.05] | 3.64 [2.22 .. 6.01] |
| all | 1.23 [0.91 .. 2.32] | 1.77 [1.05 .. 3.68] | 4.37 [2.19 .. 10.52] | 1.28 [0.92 .. 2.25] | 2.05 [1.18 .. 3.80] | 4.45 [2.22 .. 10.71] |

clang, round 3 vs round 2:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR same-center | 1.02 [0.93 .. 1.15] | 1.71 [1.04 .. 2.75] | 3.34 [2.45 .. 5.83] | 1.00 [0.94 .. 1.20] | 1.89 [1.15 .. 3.09] | 3.93 [2.33 .. 6.47] |
| HRR same-center | 1.18 [0.96 .. 1.68] | 1.32 [1.03 .. 2.00] | 2.29 [1.65 .. 3.45] | 1.33 [0.90 .. 1.59] | 1.57 [1.10 .. 1.92] | 2.84 [2.21 .. 3.71] |
| all | 1.08 [0.93 .. 1.68] | 1.55 [1.03 .. 2.75] | 2.88 [1.65 .. 5.83] | 1.12 [0.90 .. 1.59] | 1.76 [1.10 .. 3.09] | 3.46 [2.21 .. 6.47] |

For reference, the earlier rounds on the same run (geometric means, all 72 same-center kernels):

| compiler | vs original | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GCC | round 1 | 1.02 | 1.00 | 0.98 | 1.04 | 1.00 | 0.97 |
| GCC | round 2 | 1.08 | 1.05 | 1.49 | 1.11 | 1.08 | 1.17 |
| GCC | **round 3** | 1.16 | 1.67 | 3.94 | 1.25 | 1.85 | 3.71 |
| clang | round 1 | 1.01 | 1.01 | 1.00 | 1.02 | 1.00 | 0.99 |
| clang | round 2 | 1.14 | 1.14 | 1.52 | 1.14 | 1.17 | 1.29 |
| clang | **round 3** | 1.23 | 1.77 | 4.37 | 1.28 | 2.05 | 4.45 |

At nprim = 1 the VRR kernels run the round 2 code (section 6.4), so they stay at round 2's speed
there (1.00–1.02 on average); the HRR kernels gain at every nprim. The gains grow with nprim,
because the per-primitive work shrinks by 6–40x while the finish step runs once.

### 6.2 By LA + LB

Round 3 vs round 2, geometric mean per LA + LB. GCC:

| kernels | config | LA+LB = 1 | LA+LB = 2 | LA+LB = 3 | LA+LB = 4 | LA+LB = 5 | LA+LB = 6 | LA+LB = 7 | LA+LB = 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR same-center | double n=1 | 1.01 | 1.00 | 0.90 | 1.00 | 1.00 | 1.02 | 1.01 | 1.00 |
| VRR same-center | double n=2 | 1.22 | 1.08 | 1.50 | 1.47 | 1.68 | 1.78 | 2.02 | 2.20 |
| VRR same-center | double n=10 | 3.52 | 2.37 | 3.08 | 2.43 | 2.70 | 2.74 | 3.19 | 3.81 |
| VRR same-center | float n=1 | 1.03 | 1.01 | 1.01 | 1.01 | 1.02 | 1.02 | 1.03 | 1.00 |
| VRR same-center | float n=2 | 1.28 | 1.15 | 1.37 | 1.39 | 1.91 | 1.87 | 2.08 | 2.14 |
| VRR same-center | float n=10 | 3.13 | 2.26 | 3.32 | 2.88 | 3.30 | 3.03 | 4.10 | 5.13 |
| HRR same-center | double n=1 |  | 1.16 | 1.17 | 1.26 | 1.24 | 1.14 | 1.23 | 1.31 |
| HRR same-center | double n=2 |  | 1.28 | 1.48 | 1.40 | 1.34 | 1.28 | 1.41 | 1.50 |
| HRR same-center | double n=10 |  | 2.19 | 2.62 | 1.66 | 2.21 | 1.92 | 2.27 | 2.43 |
| HRR same-center | float n=1 |  | 1.19 | 1.21 | 1.28 | 1.27 | 1.43 | 1.52 | 1.26 |
| HRR same-center | float n=2 |  | 1.56 | 1.57 | 1.46 | 1.53 | 1.67 | 1.82 | 1.63 |
| HRR same-center | float n=10 |  | 2.15 | 2.52 | 2.28 | 2.93 | 2.26 | 2.66 | 3.17 |

clang:

| kernels | config | LA+LB = 1 | LA+LB = 2 | LA+LB = 3 | LA+LB = 4 | LA+LB = 5 | LA+LB = 6 | LA+LB = 7 | LA+LB = 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR same-center | double n=1 | 1.01 | 1.02 | 1.04 | 1.04 | 1.03 | 1.01 | 1.03 | 0.99 |
| VRR same-center | double n=2 | 1.35 | 1.14 | 1.54 | 1.38 | 1.63 | 1.74 | 1.93 | 2.26 |
| VRR same-center | double n=10 | 3.75 | 2.61 | 3.49 | 2.83 | 3.36 | 2.75 | 3.57 | 4.13 |
| VRR same-center | float n=1 | 1.00 | 0.99 | 0.96 | 0.97 | 1.05 | 1.06 | 0.98 | 1.01 |
| VRR same-center | float n=2 | 1.28 | 1.20 | 1.59 | 1.36 | 1.81 | 1.92 | 2.50 | 2.49 |
| VRR same-center | float n=10 | 3.08 | 2.39 | 3.27 | 2.81 | 3.76 | 3.74 | 5.22 | 5.31 |
| HRR same-center | double n=1 |  | 1.15 | 1.16 | 1.26 | 1.17 | 1.09 | 1.11 | 1.31 |
| HRR same-center | double n=2 |  | 1.34 | 1.40 | 1.33 | 1.35 | 1.17 | 1.24 | 1.47 |
| HRR same-center | double n=10 |  | 3.10 | 2.66 | 2.13 | 2.48 | 1.89 | 2.13 | 2.54 |
| HRR same-center | float n=1 |  | 1.10 | 1.46 | 1.29 | 1.34 | 1.42 | 1.42 | 1.23 |
| HRR same-center | float n=2 |  | 1.30 | 1.75 | 1.46 | 1.51 | 1.63 | 1.69 | 1.50 |
| HRR same-center | float n=10 |  | 2.22 | 2.24 | 2.74 | 3.00 | 2.55 | 3.22 | 3.02 |

### 6.3 Where the gains come from

Geometric mean speedup over round 2. "`shg` always" is the earlier run without the fallback (`ng_shg`
vs the round 2 kernels); "round 3" is the final run (`ng` vs `ng2`), with the fallback for
single-primitive VRR calls:

| compiler | kernels | variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GCC | VRR same-center | `shg` always (earlier run) | 0.93 | 1.73 | 3.03 | 0.93 | 1.79 | 3.57 |
| GCC | VRR same-center | **round 3** (final run) | 1.00 | 1.73 | 3.00 | 1.02 | 1.76 | 3.55 |
| GCC | HRR same-center | `shg` always (earlier run) | 1.24 | 1.40 | 2.18 | 1.34 | 1.64 | 2.67 |
| GCC | HRR same-center | **round 3** (final run) | 1.23 | 1.40 | 2.18 | 1.34 | 1.63 | 2.66 |
| clang | VRR same-center | `shg` always (earlier run) | 1.00 | 1.74 | 3.34 | 1.03 | 1.87 | 3.98 |
| clang | VRR same-center | **round 3** (final run) | 1.02 | 1.71 | 3.34 | 1.00 | 1.89 | 3.93 |
| clang | HRR same-center | `shg` always (earlier run) | 1.19 | 1.31 | 2.30 | 1.33 | 1.56 | 2.84 |
| clang | HRR same-center | **round 3** (final run) | 1.18 | 1.32 | 2.29 | 1.33 | 1.57 | 2.84 |

`shg` alone gives all of the gain at nprim >= 2. At nprim = 1 the VRR kernels lose with it on
average with GCC (0.93) and break even with clang, with large losses for single small kernels
(section 6.4); the fallback removes them. For the HRR kernels `shg` is faster at every nprim on
average.

### 6.4 The nprim threshold of the VRR kernels

`shg` without the fallback vs round 2 at nprim = 1, VRR same-center kernels, geometric mean per
LA + LB:

| LA+LB | GCC double | GCC float | clang double | clang float |
| --- | --- | --- | --- | --- |
| 1 | 0.90 | 0.91 | 1.01 | 1.05 |
| 2 | 0.80 | 0.77 | 0.84 | 0.88 |
| 3 | 0.73 | 0.61 | 1.01 | 0.88 |
| 4 | 0.77 | 0.81 | 0.71 | 0.73 |
| 5 | 0.87 | 0.89 | 0.87 | 0.93 |
| 6 | 0.95 | 1.00 | 0.97 | 1.02 |
| 7 | 1.06 | 1.06 | 1.09 | 1.21 |
| 8 | 1.13 | 1.12 | 1.29 | 1.31 |

With one primitive there is nothing to amortize the finish step and the tile over, and the small
kernels lose (down to 0.55x for single kernels). From LA + LB = 7 on, `shg` wins even at nprim = 1;
but with GCC, K|S same-center in double lost (0.72x) despite its high L. From nprim = 2 on, `shg`
never lost (worst single kernel 1.02–1.04x). So the threshold is 2 for all VRR kernels: one rule,
no per-kernel tuning, and it keeps every kernel at least at round 2's speed. HRR same-center kernels
were 1.19–1.34x faster with `shg` at nprim = 1 on average, so they use it always (worst single kernel
in the final run: 1.03x (HRR_F_F double) (GCC), 0.90x (HRR_G_G float) (clang)).

### 6.5 Round 2's slow kernels

The nine cases that round 2 reported as significantly slower than the original (speedup + 2 sd <
0.95; `ROUND2_REPORT.md` section 5.6), in this run:

| compiler | kernel | precision | nprim | round 2 report | round 2, this run | round 3, this run | round 3 uses |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gcc | VRR_D_P_SAMECENTER | float | 10 | 0.76 ± 0.05 | 0.79 ± 0.10 | **2.94** ± 0.31 | `shg` |
| gcc | VRR_D_H_SAMECENTER | double | 1 | 0.88 ± 0.03 | 0.91 ± 0.06 | **0.91** ± 0.06 | round 2 code (fallback) |
| gcc | VRR_D_H_SAMECENTER | double | 2 | 0.82 ± 0.03 | 0.82 ± 0.03 | **1.88** ± 0.09 | `shg` |
| gcc | VRR_G_F_SAMECENTER | double | 2 | 0.90 ± 0.02 | 0.90 ± 0.02 | **1.86** ± 0.05 | `shg` |
| gcc | VRR_F_H_SAMECENTER | double | 2 | 0.84 ± 0.03 | 0.83 ± 0.01 | **2.06** ± 0.05 | `shg` |
| gcc | HRR_F_G_SAMECENTER | float | 1 | 0.85 ± 0.03 | 0.86 ± 0.02 | **1.44** ± 0.05 | `shg` |
| clang | VRR_D_D_SAMECENTER | float | 10 | 0.79 ± 0.07 | 0.73 ± 0.08 | **2.56** ± 0.28 | `shg` |
| clang | VRR_F_F_SAMECENTER | double | 2 | 0.92 ± 0.01 | 0.93 ± 0.07 | **1.75** ± 0.13 | `shg` |
| clang | HRR_P_P_SAMECENTER | double | 10 | 0.86 ± 0.04 | 0.87 ± 0.05 | **2.70** ± 0.18 | `shg` |

All were same-center kernels. Eight now use `shg` and are 1.4–2.9x faster than the original. The
ninth runs the round 2 code (VRR, nprim = 1) and measures 0.91 ± 0.06 in this run, not flagged by the
criterion.

### 6.6 Lowest speedups

No kernel is significantly slower than the original or round 2 (criterion above). The lowest point
estimates:

| compiler | vs | kernel | precision | nprim | speedup ± sd | LA >= LB |
| --- | --- | --- | --- | --- | --- | --- |
| GCC | original | VRR_P_G_SAMECENTER | float | 1 | 0.87 ± 0.16 | no |
| GCC | original | VRR_F_H_SAMECENTER | double | 1 | 0.90 ± 0.04 | no |
| GCC | original | VRR_D_H_SAMECENTER | double | 1 | 0.91 ± 0.06 | no |
| GCC | original | VRR_G_S_SAMECENTER | double | 1 | 0.93 ± 0.11 | yes |
| GCC | original | VRR_F_G_SAMECENTER | double | 1 | 0.95 ± 0.06 | no |
| GCC | original | VRR_F_H_SAMECENTER | float | 1 | 0.96 ± 0.02 | no |
| GCC | round 2 | VRR_S_F_SAMECENTER | double | 1 | 0.79 ± 0.11 | no |
| GCC | round 2 | VRR_F_S_SAMECENTER | double | 1 | 0.80 ± 0.09 | yes |
| GCC | round 2 | VRR_F_D_SAMECENTER | float | 1 | 0.96 ± 0.09 | yes |
| GCC | round 2 | VRR_H_S_SAMECENTER | double | 1 | 0.96 ± 0.19 | yes |
| GCC | round 2 | VRR_K_S_SAMECENTER | double | 1 | 0.96 ± 0.07 | yes |
| GCC | round 2 | VRR_D_D_SAMECENTER | double | 1 | 0.96 ± 0.15 | yes |
| clang | original | VRR_F_H_SAMECENTER | double | 1 | 0.91 ± 0.06 | no |
| clang | original | VRR_P_D_SAMECENTER | float | 1 | 0.92 ± 0.05 | no |
| clang | original | VRR_F_H_SAMECENTER | float | 1 | 0.92 ± 0.06 | no |
| clang | original | VRR_P_D_SAMECENTER | double | 1 | 0.93 ± 0.11 | no |
| clang | original | VRR_D_P_SAMECENTER | float | 1 | 0.94 ± 0.08 | yes |
| clang | original | VRR_H_F_SAMECENTER | float | 1 | 0.97 ± 0.04 | yes |
| clang | round 2 | HRR_G_G_SAMECENTER | float | 1 | 0.90 ± 0.07 | yes |
| clang | round 2 | VRR_J_P_SAMECENTER | double | 1 | 0.93 ± 0.10 | yes |
| clang | round 2 | VRR_P_D_SAMECENTER | double | 1 | 0.93 ± 0.09 | no |
| clang | round 2 | VRR_S_J_SAMECENTER | float | 1 | 0.94 ± 0.20 | no |
| clang | round 2 | VRR_S_F_SAMECENTER | float | 1 | 0.94 ± 0.08 | no |
| clang | round 2 | VRR_G_S_SAMECENTER | float | 1 | 0.94 ± 0.23 | yes |

* **VRR kernels at nprim = 1.** All but one of the cases are VRR kernels at nprim = 1, where rounds 2
  and 3 run the same round 2 body (round 3 through the dispatch). Their ratios to round 2 mostly
  reflect run-to-run variation. GCC VRR S|F and F|S same-center double had round 2 times (73.7 ± 9.9
  and 79.1 ± 8.7 µs) below every other variant's (85.8–101.4 µs), and round 3 is back at the level of
  the original and round 1. Against the original, these cases carry round 2's behaviour at nprim = 1
  (round 2 report, section 5.6), mostly for LA < LB orders, which the host does not use in
  production.
* **clang HRR G|G same-center float, nprim = 1** is the one case where `shg` itself is slower than
  round 2: 0.90 ± 0.07 in this run (1832 ± 50 vs 1642 ± 119 µs) and 0.88 in the earlier run (1839 vs
  1622 µs). It is still faster than the original (2322 ± 642 and 1979 ± 110 µs in the two runs), and
  with GCC the same case is 1.25 ± 0.10x faster than round 2. A fallback for this one compiler, precision
  and kernel was not added: that would be per-kernel, per-machine tuning (`ROUND2_REPORT.md`
  section 6).

### 6.7 Precision of the timings

Median relative standard deviation over the 5 repeats: 3.5% (GCC), 4.4% (clang) over all
variants; 2.9% and 3.2% for round 3 alone. Of the 1728 timings per compiler (72 kernels × 6
configurations × 4 variants), 7.8% (GCC) / 11.5% (clang) vary by more than 10% and 0.5% / 0.8% by more
than 20%. Group geometric means computed from the median of the repeats instead of the mean differ by
at most 0.02 (GCC) and 0.02 (clang) (`results/zen5/round3/summary_samecenter_*_median.md`).

### 6.8 Accuracy

Max |error| / max |reference| over all integrals and grid points of one 128-point batch, worst over
all 72 kernels and nprim = 1, 2, 10. GCC:

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| original | 3.5e-16 (VRR_S_I_SAMECENTER) | 7.0e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_S_K_SAMECENTER) | 4.7e-07 (VRR_S_K_SAMECENTER) |
| round 1 | 3.5e-16 (VRR_S_I_SAMECENTER) | 7.0e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_S_K_SAMECENTER) | 4.7e-07 (VRR_S_K_SAMECENTER) |
| round 2 | 3.5e-16 (VRR_S_I_SAMECENTER) | 7.8e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_P_J_SAMECENTER) | 4.7e-07 (VRR_S_K_SAMECENTER) |
| round 3 | 2.9e-16 (VRR_S_G_SAMECENTER) | 6.1e-16 (VRR_S_K_SAMECENTER) | 1.6e-07 (VRR_S_G_SAMECENTER) | 3.4e-07 (VRR_S_K_SAMECENTER) |

clang:

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| original | 3.5e-16 (VRR_S_I_SAMECENTER) | 6.5e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_S_K_SAMECENTER) | 3.1e-07 (VRR_S_K_SAMECENTER) |
| round 1 | 3.5e-16 (VRR_S_I_SAMECENTER) | 6.5e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_S_K_SAMECENTER) | 4.2e-07 (VRR_P_J_SAMECENTER) |
| round 2 | 3.1e-16 (VRR_S_H_SAMECENTER) | 7.3e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_P_J_SAMECENTER) | 4.7e-07 (VRR_S_K_SAMECENTER) |
| round 3 | 3.1e-16 (VRR_S_H_SAMECENTER) | 5.6e-16 (VRR_S_K_SAMECENTER) | 1.8e-07 (VRR_S_K_SAMECENTER) | 3.6e-07 (VRR_S_K_SAMECENTER) |

The new kernels are as accurate as the original and round 2. This is expected from the formula: for
Boys-consistent inputs every term of an output has the same sign within a primitive, because
d^n F_k(T) = ∫_0^1 t^{2k} (1 − t²)^n e^{−Tt²} dt > 0 and u_x^{I−2i} has the sign of u_x^I. So the
finish step adds terms of equal sign. The differences d^n sb are formed per primitive from the
inputs, as the recurrence forms differences sb_m − sb_{m+1}; cancellation between primitives comes
from the contraction coefficients, as in any scheme.

### 6.9 Where the time goes now: throughput and the batch size

Achieved throughput (round 3, median of the repeats; operations as in section 3.7; peak = 2 FMAs × 2
operations × SIMD lanes × 4.2 GHz = 134 G operations/s in double, 269 in float):

| kernel | precision | nprim | operations per grid point | outputs per grid point | GCC: G op/s (% of peak) | clang: G op/s (% of peak) |
| --- | --- | --- | --- | --- | --- | --- |
| VRR_G_G_SAMECENTER | double | 2 | 20 x 2 + 465 | 225 | 9 (7%) | 9 (6%) |
| VRR_G_G_SAMECENTER | double | 10 | 20 x 10 + 465 | 225 | 8 (6%) | 8 (6%) |
| VRR_G_G_SAMECENTER | float | 2 | 20 x 2 + 465 | 225 | 45 (17%) | 45 (17%) |
| VRR_G_G_SAMECENTER | float | 10 | 20 x 10 + 465 | 225 | 34 (13%) | 33 (12%) |
| HRR_G_G_SAMECENTER | double | 2 | 20 x 2 + 465 | 225 | 9 (6%) | 9 (6%) |
| HRR_G_G_SAMECENTER | double | 10 | 20 x 10 + 465 | 225 | 9 (6%) | 8 (6%) |
| HRR_G_G_SAMECENTER | float | 2 | 20 x 2 + 465 | 225 | 44 (17%) | 33 (12%) |
| HRR_G_G_SAMECENTER | float | 10 | 20 x 10 + 465 | 225 | 34 (13%) | 28 (10%) |
| VRR_H_F_SAMECENTER | double | 2 | 20 x 2 + 465 | 210 | 9 (7%) | 9 (6%) |
| VRR_H_F_SAMECENTER | double | 10 | 20 x 10 + 465 | 210 | 9 (7%) | 8 (6%) |
| VRR_H_F_SAMECENTER | float | 2 | 20 x 2 + 465 | 210 | 47 (18%) | 49 (18%) |
| VRR_H_F_SAMECENTER | float | 10 | 20 x 10 + 465 | 210 | 35 (13%) | 34 (13%) |
| VRR_F_F_SAMECENTER | double | 2 | 12 x 2 + 211 | 100 | 11 (8%) | 10 (7%) |
| VRR_F_F_SAMECENTER | double | 10 | 12 x 10 + 211 | 100 | 9 (7%) | 8 (6%) |
| VRR_F_F_SAMECENTER | float | 2 | 12 x 2 + 211 | 100 | 57 (21%) | 56 (21%) |
| VRR_F_F_SAMECENTER | float | 10 | 12 x 10 + 211 | 100 | 26 (10%) | 29 (11%) |
| VRR_D_D_SAMECENTER | double | 2 | 6 x 2 + 75 | 36 | 31 (23%) | 29 (21%) |
| VRR_D_D_SAMECENTER | double | 10 | 6 x 10 + 75 | 36 | 10 (7%) | 11 (8%) |
| VRR_D_D_SAMECENTER | float | 2 | 6 x 2 + 75 | 36 | 69 (26%) | 64 (24%) |
| VRR_D_D_SAMECENTER | float | 10 | 6 x 10 + 75 | 36 | 25 (9%) | 25 (9%) |
| VRR_K_S_SAMECENTER | double | 2 | 20 x 2 + 465 | 45 | 44 (33%) | 59 (44%) |
| VRR_K_S_SAMECENTER | double | 10 | 20 x 10 + 465 | 45 | 25 (19%) | 25 (19%) |
| VRR_K_S_SAMECENTER | float | 2 | 20 x 2 + 465 | 45 | 104 (39%) | 132 (49%) |
| VRR_K_S_SAMECENTER | float | 10 | 20 x 10 + 465 | 45 | 53 (20%) | 58 (21%) |

The arithmetic is no longer the bottleneck: a G|G grid point needs 505 operations at nprim = 2,
but 225 outputs have to be written. In double, the large kernels reach only about 6% of peak. A
test of six large kernels with GCC (3 repeats) at batch sizes 120 and 136 instead of 128 shows why:

Each cell: ns per grid point with 128 / 120 / 136 points per batch.

| kernel | variant | double n=1 | double n=2 | double n=10 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR_G_G_SAMECENTER | round 2 | 67.1 / 20.5 / 26.1 | 135.8 / 45.2 / 44.2 | 253.4 / 217.1 / 210.0 | 25.2 / 30.3 / 30.2 | 100.0 / 106.8 / 111.4 |
| VRR_G_G_SAMECENTER | round 3 | 65.2 / 22.1 / 21.1 | 56.6 / 19.7 / 25.6 | 78.0 / 40.2 / 48.1 | 11.2 / 11.2 / 14.8 | 19.3 / 20.2 / 23.9 |
| HRR_G_G_SAMECENTER | round 2 | 66.9 / 30.3 / 32.5 | 74.6 / 35.8 / 39.1 | 157.3 / 118.3 / 127.4 | 16.2 / 19.3 / 25.1 | 56.9 / 59.2 / 75.1 |
| HRR_G_G_SAMECENTER | round 3 | 55.6 / 18.7 / 24.2 | 57.5 / 19.3 / 25.3 | 76.1 / 39.7 / 48.3 | 11.3 / 11.5 / 15.6 | 19.8 / 20.0 / 24.4 |
| VRR_H_F_SAMECENTER | round 2 | 62.4 / 24.1 / 23.5 | 121.5 / 43.4 / 42.2 | 237.9 / 198.0 / 195.5 | 24.1 / 29.2 / 28.8 | 105.9 / 99.7 / 100.2 |
| VRR_H_F_SAMECENTER | round 3 | 58.9 / 21.8 / 21.3 | 54.9 / 18.7 / 24.2 | 73.6 / 38.9 / 46.7 | 10.7 / 11.0 / 14.3 | 18.6 / 19.3 / 23.1 |
| VRR_F_F_SAMECENTER | round 2 | 21.5 / 8.2 / 9.0 | 43.8 / 16.4 / 16.5 | 102.3 / 99.1 / 96.6 | 8.4 / 11.3 / 11.3 | 55.4 / 41.2 / 44.8 |
| VRR_F_F_SAMECENTER | round 3 | 21.0 / 7.5 / 7.2 | 22.4 / 9.1 / 11.7 | 37.2 / 26.4 / 30.2 | 4.1 / 4.3 / 5.4 | 12.5 / 13.3 / 14.7 |
| VRR_D_D_SAMECENTER | round 2 | 1.5 / 1.7 / 2.0 | 5.4 / 4.2 / 4.4 | 37.6 / 38.8 / 39.2 | 1.9 / 3.2 / 3.1 | 16.0 / 15.9 / 19.4 |
| VRR_D_D_SAMECENTER | round 3 | 1.6 / 1.7 / 2.1 | 2.8 / 2.9 / 3.7 | 13.8 / 13.7 / 15.8 | 1.2 / 1.5 / 1.9 | 5.4 / 5.8 / 6.2 |
| VRR_K_S_SAMECENTER | round 2 | 8.0 / 8.3 / 8.4 | 16.8 / 16.5 / 15.8 | 102.5 / 98.0 / 106.1 | 7.5 / 9.6 / 9.5 | 48.4 / 50.3 / 62.5 |
| VRR_K_S_SAMECENTER | round 3 | 7.7 / 7.9 / 7.4 | 11.1 / 11.8 / 15.1 | 27.0 / 30.0 / 33.8 | 4.9 / 5.8 / 7.2 | 12.9 / 13.5 / 14.8 |

(`results/zen5/round3/batchsize_gcc.tsv.gz`.)

* **Double, many outputs:** the kernels with 100–225 outputs (F|F, H|F, G|G) run 1.4–3x faster
  with 120 or 136 points per batch. The round 2 kernels gain as much at nprim = 1 and 2, less at
  nprim = 10 (1.0–1.3x), where their per-primitive work dominates. With 128 points the output arrays are
  exactly 1 KB apart, so the cache lines written in one vector iteration fall into only 4 of the 64
  L1 cache sets; with 120 or 136 points they spread over all sets. This is consistent with
  cache-set conflicts between the outputs; the mechanism was not investigated further.
* **Double, few outputs:** D|D (36 outputs) and K|S (45) are unaffected.
* **Float:** no gain. The output arrays are 512 bytes apart (8 of the 64 sets), and batch sizes that
  are not a multiple of the vector length and of the 64-point tile cost extra work (120 points: 2
  tiles overlapping by 8 points; 136 points: 3 tiles), which shows as slowdowns.

This is not something the generator can fix with the current interface (the output stride is
gb_size). The host could use a batch size that is not a multiple of 512 bytes per output (e.g. 120
points), or the interface could take a padded output stride. Whether the effect also appears in
Q-Chem depends on its batch size and on what it does with the outputs; the different-center kernels
were not tested at other batch sizes.

### 6.10 Compile time and code size

All 73 same-center kernels, sum of the per-kernel compile times (12 compiles in parallel) and total
`.text` size (`-O3 -march=native -ffast-math -fopenmp-simd`): round 2 GCC 100 s / 4285 KiB, clang 30 s / 3452 KiB;
round 3 GCC 107 s / 4174 KiB, clang 30 s / 3433 KiB. The largest single kernel, VRR G|G same-center,
takes 7.4 s with GCC (round 2: 7.2 s). The VRR kernels now contain two bodies, but the `shg` body is
small.

## 7. Are the kernels optimal?

For the same-center kernels the arithmetic is now small: per primitive a handful of operations per
grid point, and the finish step evaluates each distinct value once with shared partial sums. What
remains is mostly writing the outputs, and the measurements point to three further steps, all
outside the generator's current interface:

1. **Batch size or output stride** (section 6.9): 1.4–3x for the same-center kernels with many
   outputs in double, if the host's batch size is a power of two. Cheapest to try: a host batch
   size of, e.g., 120 points (in double; float showed no gain).
2. **Fewer outputs.** A same-center block has only (D+1)(D+2)/2 distinct values (G|G: 45 of 225), and
   the host could read the duplicates from one array. This changes the output layout (section 7.1).
3. **Fusing the contraction into the kernel.** The host contracts the outputs with matrices right
   away; a kernel that does this would never store them.

The different-center kernels are as in round 2 (`ROUND2_REPORT.md` section 2): 37–51% of arithmetic
peak for high L, and no published scheme found that would do fewer operations on a grid (section 8).

### 7.1 Future direction: storing each distinct value once

**No value is computed twice today.** The generated code of all 146 kernels was checked loop by loop
(prompt 10 in the appendix). Every repeated output is written from a temporary computed once:

| kernels | output loops | loops with repeated values | repeated values recomputed |
| --- | --- | --- | --- |
| same-center | 191 | 84 | 0 |
| different-center | 101 | 0 | 0 |

* In the `shg` finish step, outputs with the same product monomial share one memoized node (G|G:
  45 values computed, 225 stores; the operation counts of section 3.7 count each value once).
* In the round 2 recurrence (the single-primitive fallback), identical expressions are merged by the
  common-subexpression elimination (P|P: 6 values for 9 outputs).
* Different-center kernels have no repeated values: with A ≠ B, (x|y) and (y|x) are different
  integrals. Intermediates shared between outputs are computed once by the recurrence DAG.

So the arithmetic has no duplicates left to remove; what is repeated is the store. Since the
stores now limit the large same-center kernels in double (section 6.9), removing the duplicate
stores is a natural next step:

* **Layout:** an optional generator setting (the current layout stays the default) under which a
  same-center kernel writes only the (D+1)(D+2)/2 distinct values of each block (G|G: 45 instead of
  225), with the same stride gb_size, both in the `shg` finish step and in the single-primitive
  fallback.
* **Map:** the generator also emits a constant table, e.g. in the kernel's header, mapping each
  Cartesian pair (a, b) to the index of its value; the host's contraction reads `out[map[a][b]]`
  instead of `out[a][b]`.
* **Expected effect:** 5x fewer stores for G|G, 4.7x for H|F, 3.6x for F|F, 2.4x for J|P; none
  for K|S, whose 45 outputs are all distinct. Probably also less of the batch-size penalty, since
  fewer output arrays compete for the cache sets. Not measured.
* **Cost:** a moderate generator change, regression checks through the map, timings; and a change
  in the host code. Only the same-center kernels are affected.

## 8. Other approaches assessed

### 8.1 Converting to pure functions inside the kernels

Per contracted shell pair and grid point, with c = Cartesian and p = pure component counts:
* An in-kernel two-stage transform (B index, then A index) costs about c_A·nnz_B + p_B·nnz_A
  multiply-adds, where nnz is the number of nonzeros in purecart: d 8, f 16, g about 25. For G|G
  that is about 600; for D|D about 90.
* It saves c_A·c_B − p_A·p_B multiply-adds per contraction pass in the host: G|G 144, D|D 11
  (×2 if both μν and νμ are used, × the number of density matrices).
* Transforming the contracted matrices costs about nnz_l per shell and grid point, i.e. per
  basis function rather than per shell pair, so it is negligible.

So the in-kernel transform costs several times more arithmetic than it saves. It could only win if
the host contraction is limited by memory traffic (pure outputs are 2.8x smaller for G|G), which
would need a measurement inside Q-Chem. **Not implemented;** the generator design keeps it possible
later.

The Q-Chem purecart matrices (`pure/purecart_{d,f}.csv`, Schlegel & Frisch Eq. 15) were checked for
the conventions such a transform would need: rows m = −l .. l, columns in the kernels' Cartesian
order, acting on individually normalized Cartesian functions (the host rescales the components).

### 8.2 Hu, Peslherbe, Ooi & Hu: assessment

**Same-center kernels.** With a = b = P the translation in step 1 is trivial (l1 = la, l2 = lb),
and Hu's Eqs. 12–13 become exactly the same-center formula of section 3.2 (route 1). Their Eq. 13 is our
R_{L,k} formula, which independently confirms the derivation. Their 3j-based product coefficients
are an alternative to the Fischer decomposition of route 1; the generator uses route 2
(section 3.3), which needs neither. **No additional speedup beyond section 3.**

**Different-center kernels.** This is the route section 2.2 estimated and set aside. In a generated
kernel the coefficients that depend on PA, PB and the exponents can be hoisted per primitive
(amortized over the grid batch). But P changes with every primitive, so for every primitive and grid
point we still need: solid harmonics of c − P up to la + lb, the radial terms, and the coupled sum
for every output. Nothing can be contracted before that.

Rough count for G|G, pure outputs: about 165 (lp, mp, k) products, then about 7000 multiply-adds to
assemble the 81 outputs (two-stage, through the 625 same-center-at-P intermediates). That is about
14,000 operations per primitive and grid point, against 3437 for the current HGP body (Cartesian
outputs). For D|P it is about 600 vs about 200. **So it is about 3–4x more work at every L we
generate; not worth implementing.** These are hand estimates; a SymPy prototype run through the
generator's `count_ops` would confirm them if needed.

### 8.3 Literature survey: other schemes for the different-center kernels

1. **Solid-harmonic / Hobson (STGO) schemes**: Golze 2017; Giese & York 2008; Dunlap 1990–2005;
   Hu & Dunlap 2013; Hu et al. 2024. Their savings need an angular part that does not depend on
   the exponents. That exists for two-center integrals and for products on one center (our same-center kernels, this round). It does not exist for different-center 3c1e integrals at a
   grid point.
2. **McMurchie–Davidson with the cart→pure transform folded into the Hermite→AO matrices**:
   Reine, Tellgren & Helgaker, PCCP 9, 4771 (2007); Neese's SHARK (ORCA); Asadchev & Valeev,
   arXiv 2307.03452, 2405.01834 (GPU) and 2506.12501 (CPU SIMD, up to 30x over Libint).
   * Their large point-charge speedups come from summing the Hermite integrals over all charges
     before the E contraction (a nuclear-attraction matrix). SNK needs a separate value at every
     grid point, so that does not apply.
   * They vectorize across shellsets; we vectorize across grid points.
   * The H = C·E matrices could be hoisted per primitive. But the per-point product costs about
     2·n_a·n_b·N_Hermite flops: G|G pure about 27k vs 3437 for our HGP body; D|D about 1.8k vs
     379. So it is not a win here.
3. **Rys quadrature**: Samu & Kállay, JCP 146, 204101 (2017) compared OS, MD, GHP and Rys for
   three-center Coulomb integrals.
   * Obara–Saika with Ahlrichs' simplification was the most cost-effective in most cases.
   * Rys was close in flops and best for a few shell triplets, but slower in wall time because of
     the root/weight evaluation.
   * For us the roots and weights would have to be computed in the kernel from T = p|PG|²
     (`scaled_boys_0` still supplies the prefactor), on top of the Boys values the host already
     provides. At most a high-L candidate; low priority.
4. **Ahlrichs' simplification** (three-center ERIs with a solid-harmonic third function) needs a
   Gaussian on the third center. Ours is a point charge (s-type), so there is nothing to simplify.

Conclusion: no published scheme is expected to beat the generated OS/HGP-DAG bodies for
different-center 3c1e kernels on a grid. Those bodies already run at 37–51% of FMA peak for high
L. Optional low-priority experiments: Rys and MD as extra `method='auto'` candidates judged by
`count_ops`.

## 9. Results for every kernel

### 9.1 Overview

Speedup of round 3 over the original, every same-center kernel (mean of 5 repeats; the per-kernel
tables below give the standard deviations). Kernel names are those of the generated functions:

| kernel | GCC d n=1 | GCC d n=2 | GCC d n=10 | GCC f n=1 | GCC f n=2 | GCC f n=10 | clang d n=1 | clang d n=2 | clang d n=10 | clang f n=1 | clang f n=2 | clang f n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 1.02 | 1.22 | 3.46 | 1.10 | 1.27 | 3.11 | 0.97 | 1.42 | 4.17 | 1.02 | 1.29 | 3.62 |
| VRR_S_P_SAMECENTER | 1.01 | 1.21 | 3.58 | 1.05 | 1.27 | 3.21 | 1.05 | 1.37 | 4.11 | 1.01 | 1.23 | 3.37 |
| VRR_D_S_SAMECENTER | 1.05 | 1.06 | 2.32 | 1.02 | 1.14 | 2.07 | 1.04 | 1.11 | 2.53 | 1.03 | 1.20 | 2.33 |
| VRR_P_P_SAMECENTER | 1.01 | 1.11 | 2.53 | 1.19 | 1.19 | 2.17 | 1.01 | 1.14 | 3.11 | 1.04 | 1.38 | 2.62 |
| VRR_S_D_SAMECENTER | 1.03 | 1.09 | 2.33 | 1.01 | 1.13 | 2.07 | 1.00 | 1.12 | 2.56 | 1.04 | 1.24 | 2.48 |
| VRR_D_P_SAMECENTER | 1.03 | 1.54 | 3.60 | 1.13 | 1.52 | 2.94 | 1.02 | 1.55 | 3.93 | 0.94 | 1.42 | 3.13 |
| VRR_F_S_SAMECENTER | 0.99 | 1.42 | 2.98 | 1.09 | 1.16 | 2.80 | 1.09 | 1.61 | 3.41 | 1.03 | 1.76 | 3.21 |
| VRR_P_D_SAMECENTER | 1.01 | 1.65 | 3.58 | 1.14 | 1.52 | 2.71 | 0.93 | 1.57 | 4.04 | 0.92 | 1.40 | 2.98 |
| VRR_S_F_SAMECENTER | 1.08 | 1.41 | 2.94 | 1.13 | 1.22 | 2.82 | 1.17 | 1.62 | 3.45 | 1.08 | 1.78 | 3.29 |
| VRR_D_D_SAMECENTER | 1.01 | 1.84 | 3.53 | 1.14 | 1.65 | 2.68 | 1.01 | 1.66 | 3.84 | 1.05 | 1.54 | 2.56 |
| VRR_F_P_SAMECENTER | 1.03 | 1.76 | 2.97 | 1.07 | 1.54 | 2.45 | 1.03 | 1.62 | 3.14 | 1.03 | 1.44 | 2.40 |
| VRR_G_S_SAMECENTER | 0.93 | 1.11 | 2.20 | 1.04 | 1.31 | 2.72 | 1.06 | 1.05 | 2.48 | 1.01 | 1.18 | 2.68 |
| VRR_P_F_SAMECENTER | 1.05 | 1.86 | 3.21 | 1.11 | 1.67 | 2.45 | 1.02 | 1.61 | 3.26 | 0.98 | 1.50 | 2.52 |
| VRR_S_G_SAMECENTER | 0.97 | 1.22 | 2.27 | 1.03 | 1.28 | 2.59 | 1.07 | 1.08 | 2.51 | 1.06 | 1.22 | 2.58 |
| VRR_D_F_SAMECENTER | 1.06 | 1.69 | 6.44 | 1.18 | 2.13 | 4.68 | 1.05 | 1.75 | 7.53 | 1.10 | 2.00 | 5.44 |
| VRR_F_D_SAMECENTER | 1.11 | 1.69 | 6.11 | 1.16 | 2.26 | 4.64 | 1.04 | 1.66 | 6.91 | 1.14 | 1.98 | 4.88 |
| VRR_G_P_SAMECENTER | 1.00 | 1.89 | 4.91 | 0.96 | 1.84 | 3.41 | 1.03 | 1.74 | 5.18 | 0.97 | 1.75 | 3.95 |
| VRR_H_S_SAMECENTER | 1.11 | 1.47 | 2.78 | 1.17 | 1.64 | 2.97 | 1.19 | 1.52 | 3.53 | 1.04 | 1.46 | 3.37 |
| VRR_P_G_SAMECENTER | 1.02 | 1.77 | 4.62 | 0.87 | 1.77 | 3.51 | 1.05 | 1.77 | 5.11 | 0.99 | 1.70 | 3.83 |
| VRR_S_H_SAMECENTER | 1.16 | 1.51 | 2.87 | 1.18 | 1.66 | 2.91 | 1.20 | 1.50 | 3.39 | 1.08 | 1.60 | 3.79 |
| VRR_D_G_SAMECENTER | 1.03 | 1.84 | 7.11 | 1.17 | 2.10 | 6.17 | 0.99 | 1.84 | 6.90 | 1.23 | 2.25 | 6.25 |
| VRR_F_F_SAMECENTER | 0.98 | 1.77 | 7.68 | 1.18 | 2.10 | 5.88 | 0.99 | 1.75 | 7.32 | 1.19 | 2.40 | 7.63 |
| VRR_G_D_SAMECENTER | 0.99 | 1.87 | 7.57 | 1.15 | 2.12 | 5.70 | 1.03 | 1.74 | 6.30 | 1.26 | 2.37 | 6.53 |
| VRR_H_P_SAMECENTER | 1.05 | 1.87 | 5.89 | 1.12 | 2.10 | 4.07 | 1.18 | 1.97 | 6.40 | 1.41 | 2.71 | 5.96 |
| VRR_I_S_SAMECENTER | 1.07 | 1.59 | 2.89 | 1.08 | 1.53 | 2.07 | 0.97 | 1.76 | 2.97 | 0.97 | 1.86 | 2.86 |
| VRR_P_H_SAMECENTER | 1.04 | 1.81 | 6.07 | 1.13 | 2.17 | 3.86 | 1.15 | 2.00 | 6.69 | 1.49 | 2.62 | 5.72 |
| VRR_S_I_SAMECENTER | 1.07 | 1.63 | 2.99 | 1.06 | 1.50 | 2.05 | 0.99 | 1.74 | 2.97 | 0.99 | 1.84 | 3.02 |
| VRR_D_H_SAMECENTER | 0.91 | 1.88 | 8.01 | 1.05 | 2.35 | 7.77 | 1.06 | 1.97 | 7.95 | 1.15 | 2.68 | 9.25 |
| VRR_F_G_SAMECENTER | 0.95 | 1.85 | 8.94 | 1.10 | 2.29 | 8.23 | 1.09 | 2.07 | 8.57 | 1.08 | 2.43 | 9.29 |
| VRR_G_F_SAMECENTER | 0.99 | 1.86 | 8.85 | 1.18 | 2.31 | 8.41 | 1.12 | 2.01 | 8.54 | 1.10 | 2.46 | 9.36 |
| VRR_H_D_SAMECENTER | 1.05 | 2.00 | 8.41 | 1.08 | 2.26 | 7.56 | 1.22 | 2.02 | 8.40 | 1.02 | 2.44 | 8.91 |
| VRR_I_P_SAMECENTER | 1.12 | 2.29 | 8.22 | 1.18 | 2.34 | 6.36 | 1.40 | 2.31 | 8.02 | 0.97 | 2.86 | 8.34 |
| VRR_J_S_SAMECENTER | 1.33 | 1.92 | 4.10 | 1.40 | 1.91 | 3.60 | 1.39 | 2.52 | 5.19 | 1.23 | 2.97 | 5.57 |
| VRR_P_I_SAMECENTER | 1.04 | 2.20 | 7.80 | 1.17 | 2.41 | 6.50 | 1.24 | 2.27 | 7.60 | 1.00 | 3.02 | 8.71 |
| VRR_S_J_SAMECENTER | 1.37 | 1.88 | 4.12 | 1.39 | 1.87 | 3.57 | 1.34 | 2.50 | 4.79 | 1.24 | 2.86 | 5.85 |
| VRR_D_I_SAMECENTER | 0.99 | 2.27 | 8.99 | 1.05 | 2.46 | 9.77 | 1.04 | 2.63 | 9.95 | 1.01 | 3.04 | 10.23 |
| VRR_F_H_SAMECENTER | 0.90 | 2.06 | 8.73 | 0.96 | 2.44 | 9.40 | 0.91 | 2.17 | 9.28 | 0.92 | 2.69 | 10.24 |
| VRR_G_G_SAMECENTER | 1.01 | 2.26 | 9.21 | 1.04 | 2.27 | 9.40 | 1.04 | 2.40 | 9.67 | 1.03 | 2.69 | 10.30 |
| VRR_H_F_SAMECENTER | 1.09 | 2.26 | 9.21 | 1.05 | 2.33 | 9.65 | 1.08 | 2.29 | 9.33 | 0.97 | 2.59 | 9.41 |
| VRR_I_D_SAMECENTER | 1.08 | 2.24 | 9.34 | 1.04 | 2.50 | 9.71 | 1.05 | 2.69 | 9.93 | 1.09 | 3.15 | 10.71 |
| VRR_J_P_SAMECENTER | 1.10 | 2.80 | 9.64 | 1.05 | 2.42 | 8.63 | 1.29 | 3.61 | 10.52 | 0.99 | 3.59 | 9.80 |
| VRR_K_S_SAMECENTER | 1.48 | 2.12 | 5.99 | 1.53 | 2.26 | 4.92 | 2.32 | 3.62 | 7.81 | 2.22 | 3.80 | 7.69 |
| VRR_P_J_SAMECENTER | 1.09 | 2.75 | 8.96 | 1.09 | 2.52 | 9.11 | 1.22 | 3.51 | 10.29 | 1.05 | 3.65 | 9.92 |
| VRR_S_K_SAMECENTER | 1.48 | 2.24 | 6.11 | 1.54 | 2.31 | 5.01 | 2.27 | 3.68 | 8.13 | 2.25 | 3.63 | 7.64 |
| HRR_P_P_SAMECENTER | 1.11 | 1.28 | 2.41 | 1.08 | 1.34 | 1.96 | 1.18 | 1.43 | 2.70 | 1.15 | 1.49 | 2.22 |
| HRR_D_P_SAMECENTER | 1.46 | 1.80 | 3.02 | 1.11 | 1.73 | 2.79 | 1.61 | 2.06 | 3.16 | 1.61 | 2.07 | 3.13 |
| HRR_P_D_SAMECENTER | 1.38 | 1.86 | 2.99 | 1.13 | 1.70 | 2.89 | 1.95 | 2.11 | 3.18 | 1.61 | 2.07 | 3.06 |
| HRR_D_D_SAMECENTER | 1.62 | 1.63 | 2.10 | 1.26 | 1.49 | 2.42 | 1.77 | 1.63 | 2.49 | 1.57 | 1.79 | 2.78 |
| HRR_F_P_SAMECENTER | 1.47 | 1.56 | 2.09 | 1.38 | 1.61 | 2.34 | 1.80 | 1.66 | 2.55 | 1.63 | 1.94 | 2.67 |
| HRR_P_F_SAMECENTER | 1.45 | 1.65 | 2.06 | 1.35 | 1.58 | 2.29 | 1.79 | 1.68 | 2.59 | 1.69 | 1.79 | 2.72 |
| HRR_D_F_SAMECENTER | 1.12 | 1.27 | 2.30 | 1.45 | 1.76 | 2.97 | 1.10 | 1.25 | 2.67 | 1.54 | 1.74 | 2.91 |
| HRR_F_D_SAMECENTER | 1.11 | 1.27 | 2.31 | 1.50 | 1.86 | 2.64 | 1.12 | 1.30 | 2.60 | 1.59 | 1.79 | 3.06 |
| HRR_G_P_SAMECENTER | 1.65 | 1.80 | 2.74 | 1.34 | 1.62 | 2.96 | 1.53 | 1.77 | 3.14 | 1.66 | 1.86 | 3.46 |
| HRR_P_G_SAMECENTER | 1.57 | 1.79 | 2.65 | 1.19 | 1.60 | 2.84 | 1.67 | 1.81 | 3.13 | 1.39 | 1.76 | 3.27 |
| HRR_D_G_SAMECENTER | 1.16 | 1.30 | 2.30 | 1.56 | 1.74 | 2.23 | 1.13 | 1.25 | 2.21 | 1.62 | 1.84 | 2.91 |
| HRR_F_F_SAMECENTER | 1.06 | 1.15 | 2.08 | 1.43 | 1.65 | 2.15 | 1.05 | 1.13 | 2.19 | 1.34 | 1.58 | 2.73 |
| HRR_G_D_SAMECENTER | 1.11 | 1.23 | 2.24 | 1.55 | 1.79 | 2.23 | 1.06 | 1.19 | 2.19 | 1.66 | 1.80 | 2.85 |
| HRR_H_P_SAMECENTER | 1.35 | 1.58 | 2.76 | 1.62 | 2.02 | 2.47 | 1.29 | 1.53 | 2.81 | 1.70 | 2.10 | 3.31 |
| HRR_P_H_SAMECENTER | 1.31 | 1.53 | 2.73 | 1.55 | 1.81 | 2.51 | 1.31 | 1.56 | 2.80 | 1.64 | 2.11 | 3.28 |
| HRR_D_H_SAMECENTER | 1.26 | 1.44 | 2.60 | 1.56 | 1.94 | 2.82 | 1.16 | 1.37 | 2.88 | 1.57 | 1.99 | 3.95 |
| HRR_F_G_SAMECENTER | 1.15 | 1.33 | 2.55 | 1.44 | 1.79 | 2.85 | 1.14 | 1.29 | 2.45 | 1.35 | 1.67 | 3.29 |
| HRR_G_F_SAMECENTER | 1.14 | 1.30 | 2.49 | 1.42 | 1.79 | 2.84 | 1.16 | 1.28 | 2.64 | 1.37 | 1.73 | 3.61 |
| HRR_H_D_SAMECENTER | 1.34 | 1.54 | 2.75 | 1.54 | 1.91 | 2.74 | 1.20 | 1.38 | 3.00 | 1.53 | 2.00 | 3.79 |
| HRR_I_P_SAMECENTER | 1.72 | 2.10 | 3.52 | 1.95 | 2.47 | 3.19 | 1.47 | 1.84 | 4.03 | 2.16 | 2.71 | 4.87 |
| HRR_P_I_SAMECENTER | 1.68 | 2.08 | 3.39 | 1.95 | 2.41 | 3.20 | 1.51 | 1.90 | 3.94 | 2.25 | 2.89 | 4.87 |
| HRR_D_I_SAMECENTER | 1.36 | 1.65 | 3.47 | 1.54 | 2.07 | 4.19 | 1.50 | 1.81 | 4.45 | 1.96 | 2.64 | 5.71 |
| HRR_F_H_SAMECENTER | 1.06 | 1.26 | 2.82 | 2.00 | 2.34 | 3.96 | 1.26 | 1.50 | 3.60 | 1.62 | 2.23 | 5.16 |
| HRR_G_G_SAMECENTER | 1.17 | 1.34 | 2.62 | 1.93 | 2.27 | 4.09 | 1.36 | 1.59 | 3.53 | 1.27 | 1.68 | 4.13 |
| HRR_H_F_SAMECENTER | 1.16 | 1.33 | 2.98 | 1.94 | 2.33 | 4.10 | 1.40 | 1.66 | 3.81 | 1.73 | 2.34 | 5.18 |
| HRR_I_D_SAMECENTER | 1.43 | 1.63 | 3.50 | 1.54 | 2.06 | 4.31 | 1.63 | 1.99 | 4.84 | 1.95 | 2.62 | 5.50 |
| HRR_J_P_SAMECENTER | 1.98 | 2.43 | 5.14 | 1.47 | 2.20 | 4.63 | 2.22 | 2.86 | 6.53 | 2.21 | 3.05 | 6.01 |
| HRR_P_J_SAMECENTER | 1.97 | 2.42 | 4.76 | 1.46 | 2.23 | 4.71 | 2.32 | 3.06 | 6.58 | 1.76 | 2.57 | 5.54 |

(d = double, f = float.)

Speedup of round 3 over round 2:

| kernel | GCC d n=1 | GCC d n=2 | GCC d n=10 | GCC f n=1 | GCC f n=2 | GCC f n=10 | clang d n=1 | clang d n=2 | clang d n=10 | clang f n=1 | clang f n=2 | clang f n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 1.02 | 1.23 | 3.60 | 1.04 | 1.28 | 3.14 | 1.00 | 1.36 | 3.86 | 1.00 | 1.29 | 3.04 |
| VRR_S_P_SAMECENTER | 1.01 | 1.22 | 3.43 | 1.03 | 1.27 | 3.13 | 1.03 | 1.33 | 3.65 | 0.99 | 1.26 | 3.12 |
| VRR_D_S_SAMECENTER | 1.02 | 1.07 | 2.37 | 1.01 | 1.13 | 2.21 | 1.00 | 1.09 | 2.58 | 0.98 | 1.15 | 2.33 |
| VRR_P_P_SAMECENTER | 0.98 | 1.10 | 2.60 | 1.02 | 1.13 | 2.38 | 1.03 | 1.17 | 2.76 | 1.00 | 1.31 | 2.49 |
| VRR_S_D_SAMECENTER | 1.01 | 1.09 | 2.18 | 1.00 | 1.18 | 2.21 | 1.02 | 1.15 | 2.51 | 1.00 | 1.16 | 2.36 |
| VRR_D_P_SAMECENTER | 1.04 | 1.70 | 3.18 | 0.98 | 1.61 | 3.70 | 0.99 | 1.57 | 3.60 | 0.98 | 1.47 | 3.46 |
| VRR_F_S_SAMECENTER | 0.80 | 1.30 | 3.10 | 1.05 | 1.14 | 2.99 | 1.14 | 1.51 | 3.36 | 0.96 | 1.71 | 3.25 |
| VRR_P_D_SAMECENTER | 0.98 | 1.82 | 2.92 | 0.97 | 1.59 | 3.58 | 0.93 | 1.57 | 3.61 | 0.96 | 1.43 | 3.14 |
| VRR_S_F_SAMECENTER | 0.79 | 1.28 | 3.11 | 1.05 | 1.22 | 3.06 | 1.11 | 1.51 | 3.38 | 0.94 | 1.76 | 3.24 |
| VRR_D_D_SAMECENTER | 0.96 | 1.86 | 2.83 | 1.04 | 1.59 | 3.07 | 1.04 | 1.60 | 3.24 | 0.98 | 1.52 | 3.50 |
| VRR_F_P_SAMECENTER | 1.04 | 1.69 | 2.33 | 0.98 | 1.56 | 2.74 | 1.02 | 1.64 | 3.14 | 0.96 | 1.45 | 2.56 |
| VRR_G_S_SAMECENTER | 1.00 | 1.08 | 2.20 | 1.01 | 1.16 | 2.84 | 0.97 | 1.04 | 2.45 | 0.94 | 1.19 | 2.63 |
| VRR_P_F_SAMECENTER | 1.00 | 1.78 | 2.59 | 1.02 | 1.60 | 2.96 | 1.07 | 1.66 | 3.00 | 0.95 | 1.51 | 2.78 |
| VRR_S_G_SAMECENTER | 0.98 | 1.14 | 2.28 | 1.01 | 1.12 | 2.82 | 1.08 | 1.08 | 2.45 | 1.01 | 1.18 | 2.70 |
| VRR_D_F_SAMECENTER | 0.99 | 1.72 | 2.67 | 1.01 | 2.23 | 3.92 | 1.00 | 1.68 | 3.32 | 1.02 | 2.03 | 4.10 |
| VRR_F_D_SAMECENTER | 1.02 | 1.73 | 2.99 | 0.96 | 2.40 | 3.54 | 1.01 | 1.62 | 3.31 | 1.01 | 2.01 | 4.09 |
| VRR_G_P_SAMECENTER | 1.03 | 2.04 | 2.69 | 1.02 | 1.98 | 3.19 | 0.98 | 1.82 | 3.25 | 1.01 | 1.82 | 3.47 |
| VRR_H_S_SAMECENTER | 0.96 | 1.37 | 2.61 | 1.06 | 1.56 | 3.22 | 1.09 | 1.43 | 3.66 | 1.12 | 1.59 | 3.59 |
| VRR_P_G_SAMECENTER | 1.01 | 1.94 | 2.71 | 1.03 | 1.87 | 3.07 | 1.01 | 1.86 | 3.13 | 1.04 | 1.79 | 3.46 |
| VRR_S_H_SAMECENTER | 0.98 | 1.38 | 2.56 | 1.02 | 1.55 | 2.94 | 1.07 | 1.42 | 3.53 | 1.08 | 1.66 | 3.94 |
| VRR_D_G_SAMECENTER | 1.04 | 1.95 | 3.02 | 1.02 | 2.06 | 4.41 | 1.01 | 1.89 | 3.10 | 1.00 | 1.88 | 5.11 |
| VRR_F_F_SAMECENTER | 1.04 | 1.96 | 2.72 | 1.02 | 2.07 | 4.33 | 1.01 | 1.89 | 2.91 | 1.02 | 1.93 | 4.98 |
| VRR_G_D_SAMECENTER | 1.01 | 1.96 | 3.11 | 1.01 | 2.08 | 4.46 | 1.02 | 1.85 | 2.97 | 1.03 | 1.94 | 5.23 |
| VRR_H_P_SAMECENTER | 1.01 | 1.84 | 2.70 | 0.99 | 1.97 | 2.77 | 1.01 | 1.71 | 2.52 | 1.00 | 2.01 | 3.37 |
| VRR_I_S_SAMECENTER | 1.00 | 1.49 | 2.50 | 1.04 | 1.51 | 1.93 | 1.03 | 1.57 | 2.55 | 1.14 | 1.87 | 2.57 |
| VRR_P_H_SAMECENTER | 1.01 | 1.84 | 2.57 | 1.02 | 2.05 | 2.69 | 1.03 | 1.72 | 2.71 | 1.01 | 1.89 | 3.34 |
| VRR_S_I_SAMECENTER | 1.01 | 1.47 | 2.63 | 1.03 | 1.48 | 1.92 | 0.99 | 1.61 | 2.59 | 1.20 | 1.91 | 2.65 |
| VRR_D_H_SAMECENTER | 1.00 | 2.28 | 3.01 | 1.01 | 2.33 | 4.75 | 1.01 | 1.97 | 3.40 | 1.05 | 2.54 | 5.94 |
| VRR_F_G_SAMECENTER | 1.01 | 2.05 | 2.67 | 1.01 | 2.25 | 4.11 | 0.97 | 1.88 | 2.96 | 1.00 | 2.36 | 4.51 |
| VRR_G_F_SAMECENTER | 1.02 | 2.05 | 2.72 | 1.01 | 2.23 | 4.25 | 0.97 | 1.76 | 2.89 | 1.02 | 2.41 | 4.43 |
| VRR_H_D_SAMECENTER | 1.00 | 2.21 | 3.18 | 1.02 | 2.27 | 4.79 | 1.04 | 1.78 | 3.71 | 0.95 | 2.53 | 6.16 |
| VRR_I_P_SAMECENTER | 1.03 | 2.15 | 4.30 | 1.03 | 2.33 | 4.90 | 1.03 | 1.93 | 4.16 | 0.95 | 2.86 | 6.47 |
| VRR_J_S_SAMECENTER | 0.99 | 1.66 | 2.92 | 1.07 | 1.61 | 2.93 | 1.15 | 2.09 | 3.83 | 0.97 | 2.33 | 4.14 |
| VRR_P_I_SAMECENTER | 0.99 | 2.26 | 4.08 | 1.02 | 2.31 | 4.85 | 0.95 | 2.01 | 4.10 | 0.94 | 2.92 | 6.38 |
| VRR_S_J_SAMECENTER | 1.00 | 1.60 | 3.01 | 1.07 | 1.53 | 2.88 | 1.09 | 2.09 | 3.78 | 0.94 | 2.16 | 4.38 |
| VRR_D_I_SAMECENTER | 1.03 | 2.38 | 3.46 | 1.00 | 2.37 | 5.45 | 0.99 | 2.39 | 3.82 | 1.03 | 2.80 | 5.90 |
| VRR_F_H_SAMECENTER | 0.99 | 2.48 | 2.98 | 1.00 | 2.42 | 5.26 | 1.02 | 2.34 | 3.33 | 1.02 | 2.60 | 5.33 |
| VRR_G_G_SAMECENTER | 1.01 | 2.35 | 3.53 | 1.00 | 2.22 | 5.27 | 1.02 | 2.24 | 3.87 | 1.01 | 2.48 | 5.51 |
| VRR_H_F_SAMECENTER | 1.02 | 2.27 | 3.15 | 1.00 | 2.28 | 5.69 | 1.03 | 2.04 | 3.31 | 1.00 | 2.52 | 5.48 |
| VRR_I_D_SAMECENTER | 1.01 | 2.22 | 3.57 | 1.00 | 2.43 | 5.52 | 0.99 | 2.35 | 3.98 | 1.05 | 2.87 | 5.36 |
| VRR_J_P_SAMECENTER | 1.03 | 2.61 | 5.27 | 1.01 | 2.29 | 6.18 | 0.93 | 2.68 | 5.83 | 0.96 | 2.94 | 6.31 |
| VRR_K_S_SAMECENTER | 0.96 | 1.52 | 3.95 | 0.99 | 1.57 | 3.67 | 0.96 | 1.85 | 4.13 | 0.97 | 1.80 | 3.97 |
| VRR_P_J_SAMECENTER | 1.01 | 2.68 | 5.04 | 1.02 | 2.31 | 6.09 | 0.95 | 2.75 | 5.29 | 1.10 | 3.09 | 6.29 |
| VRR_S_K_SAMECENTER | 0.99 | 1.62 | 3.89 | 0.99 | 1.61 | 3.75 | 1.00 | 1.87 | 4.27 | 0.96 | 1.71 | 4.15 |
| HRR_P_P_SAMECENTER | 1.16 | 1.28 | 2.19 | 1.19 | 1.56 | 2.15 | 1.15 | 1.34 | 3.10 | 1.10 | 1.30 | 2.22 |
| HRR_D_P_SAMECENTER | 1.19 | 1.46 | 2.59 | 1.19 | 1.59 | 2.53 | 1.05 | 1.39 | 2.74 | 1.43 | 1.78 | 2.21 |
| HRR_P_D_SAMECENTER | 1.15 | 1.49 | 2.64 | 1.23 | 1.55 | 2.51 | 1.28 | 1.41 | 2.59 | 1.48 | 1.72 | 2.26 |
| HRR_D_D_SAMECENTER | 1.37 | 1.39 | 1.81 | 1.24 | 1.40 | 2.22 | 1.27 | 1.33 | 2.06 | 1.30 | 1.41 | 2.74 |
| HRR_F_P_SAMECENTER | 1.31 | 1.39 | 1.58 | 1.29 | 1.51 | 2.33 | 1.23 | 1.28 | 2.18 | 1.26 | 1.46 | 2.73 |
| HRR_P_F_SAMECENTER | 1.12 | 1.41 | 1.61 | 1.31 | 1.49 | 2.28 | 1.28 | 1.38 | 2.17 | 1.31 | 1.49 | 2.74 |
| HRR_D_F_SAMECENTER | 1.12 | 1.22 | 2.03 | 1.27 | 1.54 | 2.85 | 1.05 | 1.23 | 2.34 | 1.26 | 1.47 | 2.79 |
| HRR_F_D_SAMECENTER | 1.13 | 1.19 | 2.07 | 1.38 | 1.63 | 2.86 | 1.08 | 1.16 | 2.28 | 1.31 | 1.49 | 2.93 |
| HRR_G_P_SAMECENTER | 1.42 | 1.50 | 2.43 | 1.28 | 1.50 | 3.02 | 1.23 | 1.52 | 2.74 | 1.59 | 1.60 | 3.23 |
| HRR_P_G_SAMECENTER | 1.31 | 1.50 | 2.32 | 1.17 | 1.44 | 3.01 | 1.36 | 1.52 | 2.57 | 1.21 | 1.50 | 3.06 |
| HRR_D_G_SAMECENTER | 1.14 | 1.25 | 1.84 | 1.49 | 1.64 | 2.20 | 1.10 | 1.09 | 1.83 | 1.40 | 1.57 | 2.49 |
| HRR_F_F_SAMECENTER | 1.03 | 1.11 | 1.70 | 1.41 | 1.58 | 2.10 | 0.96 | 1.03 | 1.65 | 1.37 | 1.50 | 2.36 |
| HRR_G_D_SAMECENTER | 1.08 | 1.17 | 1.88 | 1.41 | 1.65 | 2.26 | 0.99 | 1.09 | 1.74 | 1.47 | 1.59 | 2.54 |
| HRR_H_P_SAMECENTER | 1.24 | 1.47 | 2.09 | 1.44 | 1.78 | 2.34 | 1.22 | 1.36 | 2.14 | 1.40 | 1.74 | 2.67 |
| HRR_P_H_SAMECENTER | 1.25 | 1.44 | 2.13 | 1.41 | 1.71 | 2.40 | 1.21 | 1.34 | 2.12 | 1.47 | 1.76 | 2.72 |
| HRR_D_H_SAMECENTER | 1.16 | 1.30 | 2.13 | 1.43 | 1.71 | 2.52 | 1.07 | 1.15 | 2.01 | 1.40 | 1.67 | 3.17 |
| HRR_F_G_SAMECENTER | 1.07 | 1.21 | 1.93 | 1.68 | 1.91 | 2.71 | 1.04 | 1.11 | 1.85 | 1.31 | 1.50 | 2.89 |
| HRR_G_F_SAMECENTER | 1.08 | 1.20 | 1.93 | 1.53 | 1.79 | 2.61 | 1.03 | 1.10 | 1.83 | 1.31 | 1.51 | 2.90 |
| HRR_H_D_SAMECENTER | 1.22 | 1.37 | 2.20 | 1.39 | 1.67 | 2.53 | 1.05 | 1.17 | 2.01 | 1.38 | 1.66 | 3.11 |
| HRR_I_P_SAMECENTER | 1.47 | 1.74 | 2.79 | 1.58 | 1.96 | 2.82 | 1.22 | 1.46 | 2.60 | 1.58 | 1.92 | 3.71 |
| HRR_P_I_SAMECENTER | 1.41 | 1.75 | 2.85 | 1.55 | 1.91 | 2.81 | 1.25 | 1.47 | 2.63 | 1.55 | 1.92 | 3.63 |
| HRR_D_I_SAMECENTER | 1.24 | 1.46 | 2.41 | 1.35 | 1.70 | 3.24 | 1.20 | 1.33 | 2.47 | 1.39 | 1.66 | 3.21 |
| HRR_F_H_SAMECENTER | 1.07 | 1.22 | 1.99 | 1.28 | 1.56 | 2.97 | 1.07 | 1.19 | 2.03 | 1.21 | 1.44 | 2.89 |
| HRR_G_G_SAMECENTER | 1.18 | 1.31 | 2.02 | 1.25 | 1.52 | 2.91 | 1.18 | 1.28 | 2.08 | 0.90 | 1.10 | 2.51 |
| HRR_H_F_SAMECENTER | 1.22 | 1.34 | 2.11 | 1.19 | 1.47 | 2.88 | 1.19 | 1.30 | 2.21 | 1.26 | 1.51 | 2.89 |
| HRR_I_D_SAMECENTER | 1.29 | 1.43 | 2.45 | 1.34 | 1.68 | 3.23 | 1.29 | 1.42 | 2.50 | 1.41 | 1.67 | 3.39 |
| HRR_J_P_SAMECENTER | 1.68 | 1.97 | 3.23 | 1.21 | 1.72 | 3.41 | 1.68 | 1.98 | 3.45 | 1.40 | 1.75 | 3.34 |
| HRR_P_J_SAMECENTER | 1.65 | 1.96 | 3.10 | 1.23 | 1.76 | 3.61 | 1.68 | 2.00 | 3.39 | 1.11 | 1.49 | 3.02 |

(d = double, f = float.)

### 9.2 Per kernel and configuration

Times are for 128,000 grid points (1000 calls of 128 points), in microseconds, mean ± sample
standard deviation over 5 repeats; "×" columns are speedups over the original (± sd), the last
speedup column round 3 over round 2. Errors are max |error| / max |reference| on one batch, random /
physical inputs. The same data with every repeat is in `results/zen5/round3/sweep_samecenter_*.tsv.gz`.

#### GCC 15.2.1

##### GCC 15.2.1, double, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 45.6 ± 0.5 | 45.3 ± 0.4 | 45.6 ± 0.7 | 44.8 ± 0.4 | 1.01 ± 0.01 | 1.00 ± 0.02 | **1.02** ± 0.01 | 1.02 ± 0.02 | 5.9e-17 / 3.4e-17 | 5.9e-17 / 3.4e-17 |
| VRR_S_P_SAMECENTER | 45.2 ± 0.5 | 45.3 ± 0.7 | 45.2 ± 1.2 | 44.8 ± 0.5 | 1.00 ± 0.02 | 1.00 ± 0.03 | **1.01** ± 0.02 | 1.01 ± 0.03 | 5.9e-17 / 3.4e-17 | 5.9e-17 / 3.4e-17 |
| VRR_D_S_SAMECENTER | 67.2 ± 8.0 | 70.2 ± 12.0 | 65.8 ± 5.2 | 64.2 ± 5.8 | 0.96 ± 0.20 | 1.02 ± 0.15 | **1.05** ± 0.16 | 1.02 ± 0.12 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_P_P_SAMECENTER | 67.3 ± 7.8 | 71.0 ± 12.5 | 65.2 ± 7.9 | 66.3 ± 7.2 | 0.95 ± 0.20 | 1.03 ± 0.17 | **1.01** ± 0.16 | 0.98 ± 0.16 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_S_D_SAMECENTER | 66.2 ± 6.4 | 66.7 ± 11.9 | 64.4 ± 7.7 | 64.0 ± 7.1 | 0.99 ± 0.20 | 1.03 ± 0.16 | **1.03** ± 0.15 | 1.01 ± 0.16 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| VRR_D_P_SAMECENTER | 111.0 ± 12.1 | 108.8 ± 7.3 | 112.4 ± 5.3 | 107.6 ± 6.8 | 1.02 ± 0.13 | 0.99 ± 0.12 | **1.03** ± 0.13 | 1.04 ± 0.08 | 1.4e-16 / 1.3e-16 | 1.4e-16 / 1.3e-16 |
| VRR_F_S_SAMECENTER | 97.1 ± 1.9 | 85.8 ± 6.6 | 79.1 ± 8.7 | 98.4 ± 1.8 | 1.13 ± 0.09 | 1.23 ± 0.14 | **0.99** ± 0.03 | 0.80 ± 0.09 | 1.4e-16 / 1.3e-16 | 1.4e-16 / 1.3e-16 |
| VRR_P_D_SAMECENTER | 108.1 ± 9.3 | 113.3 ± 8.5 | 104.6 ± 10.3 | 106.8 ± 14.8 | 0.95 ± 0.11 | 1.03 ± 0.13 | **1.01** ± 0.17 | 0.98 ± 0.17 | 1.4e-16 / 1.3e-16 | 1.4e-16 / 1.3e-16 |
| VRR_S_F_SAMECENTER | 101.4 ± 17.0 | 85.9 ± 14.8 | 73.7 ± 9.9 | 93.8 ± 3.0 | 1.18 ± 0.28 | 1.37 ± 0.29 | **1.08** ± 0.18 | 0.79 ± 0.11 | 1.4e-16 / 1.3e-16 | 1.4e-16 / 1.3e-16 |
| VRR_D_D_SAMECENTER | 215.2 ± 11.8 | 216.0 ± 24.8 | 205.0 ± 22.3 | 212.5 ± 24.7 | 1.00 ± 0.13 | 1.05 ± 0.13 | **1.01** ± 0.13 | 0.96 ± 0.15 | 2.1e-16 / 1.8e-16 | 2.1e-16 / 1.8e-16 |
| VRR_F_P_SAMECENTER | 170.9 ± 7.7 | 171.5 ± 13.7 | 172.8 ± 11.9 | 166.2 ± 8.7 | 1.00 ± 0.09 | 0.99 ± 0.08 | **1.03** ± 0.07 | 1.04 ± 0.09 | 2.1e-16 / 1.8e-16 | 2.1e-16 / 1.8e-16 |
| VRR_G_S_SAMECENTER | 113.7 ± 12.0 | 119.2 ± 25.5 | 122.4 ± 16.6 | 122.5 ± 6.4 | 0.95 ± 0.23 | 0.93 ± 0.16 | **0.93** ± 0.11 | 1.00 ± 0.15 | 2.1e-16 / 1.8e-16 | 2.1e-16 / 1.8e-16 |
| VRR_P_F_SAMECENTER | 197.8 ± 57.5 | 176.6 ± 46.5 | 189.1 ± 33.6 | 188.9 ± 60.7 | 1.12 ± 0.44 | 1.05 ± 0.36 | **1.05** ± 0.45 | 1.00 ± 0.37 | 2.1e-16 / 1.8e-16 | 2.1e-16 / 1.8e-16 |
| VRR_S_G_SAMECENTER | 116.0 ± 17.7 | 120.8 ± 19.6 | 117.5 ± 12.3 | 119.3 ± 23.5 | 0.96 ± 0.21 | 0.99 ± 0.18 | **0.97** ± 0.24 | 0.98 ± 0.22 | 2.1e-16 / 1.8e-16 | 2.1e-16 / 1.8e-16 |
| VRR_D_F_SAMECENTER | 999.0 ± 89.3 | 964.4 ± 17.1 | 936.6 ± 18.5 | 944.6 ± 21.5 | 1.04 ± 0.09 | 1.07 ± 0.10 | **1.06** ± 0.10 | 0.99 ± 0.03 | 1.8e-16 / 8.7e-17 | 1.8e-16 / 8.7e-17 |
| VRR_F_D_SAMECENTER | 1064.2 ± 121.8 | 976.3 ± 19.4 | 976.0 ± 43.6 | 957.3 ± 30.3 | 1.09 ± 0.13 | 1.09 ± 0.13 | **1.11** ± 0.13 | 1.02 ± 0.06 | 1.8e-16 / 8.7e-17 | 1.8e-16 / 8.7e-17 |
| VRR_G_P_SAMECENTER | 378.8 ± 13.0 | 387.0 ± 16.4 | 392.6 ± 30.1 | 379.3 ± 31.2 | 0.98 ± 0.05 | 0.97 ± 0.08 | **1.00** ± 0.09 | 1.03 ± 0.12 | 1.8e-16 / 8.7e-17 | 1.8e-16 / 8.7e-17 |
| VRR_H_S_SAMECENTER | 211.1 ± 32.2 | 182.4 ± 21.2 | 182.9 ± 24.0 | 189.7 ± 28.3 | 1.16 ± 0.22 | 1.15 ± 0.23 | **1.11** ± 0.24 | 0.96 ± 0.19 | 1.8e-16 / 8.7e-17 | 1.8e-16 / 8.7e-17 |
| VRR_P_G_SAMECENTER | 398.2 ± 29.1 | 383.7 ± 20.8 | 391.3 ± 22.4 | 389.3 ± 20.9 | 1.04 ± 0.09 | 1.02 ± 0.09 | **1.02** ± 0.09 | 1.01 ± 0.08 | 1.8e-16 / 8.7e-17 | 1.8e-16 / 8.7e-17 |
| VRR_S_H_SAMECENTER | 204.6 ± 30.8 | 174.4 ± 8.7 | 173.0 ± 9.7 | 177.0 ± 13.0 | 1.17 ± 0.19 | 1.18 ± 0.19 | **1.16** ± 0.19 | 0.98 ± 0.09 | 1.8e-16 / 8.7e-17 | 1.8e-16 / 8.7e-17 |
| VRR_D_G_SAMECENTER | 2257.1 ± 220.1 | 2151.2 ± 77.6 | 2295.8 ± 190.8 | 2202.0 ± 42.0 | 1.05 ± 0.11 | 0.98 ± 0.13 | **1.03** ± 0.10 | 1.04 ± 0.09 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 3.1e-16 |
| VRR_F_F_SAMECENTER | 2591.0 ± 150.3 | 2649.7 ± 209.3 | 2753.0 ± 62.6 | 2640.0 ± 14.4 | 0.98 ± 0.10 | 0.94 ± 0.06 | **0.98** ± 0.06 | 1.04 ± 0.02 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 3.1e-16 |
| VRR_G_D_SAMECENTER | 2156.5 ± 24.2 | 2156.8 ± 101.5 | 2206.4 ± 35.4 | 2186.1 ± 29.0 | 1.00 ± 0.05 | 0.98 ± 0.02 | **0.99** ± 0.02 | 1.01 ± 0.02 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 3.1e-16 |
| VRR_H_P_SAMECENTER | 1153.5 ± 20.2 | 1160.3 ± 59.4 | 1111.4 ± 9.6 | 1097.5 ± 17.8 | 0.99 ± 0.05 | 1.04 ± 0.02 | **1.05** ± 0.03 | 1.01 ± 0.02 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 3.1e-16 |
| VRR_I_S_SAMECENTER | 355.9 ± 18.3 | 344.4 ± 14.3 | 332.4 ± 4.1 | 332.4 ± 3.2 | 1.03 ± 0.07 | 1.07 ± 0.06 | **1.07** ± 0.06 | 1.00 ± 0.02 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 3.1e-16 |
| VRR_P_H_SAMECENTER | 1166.0 ± 28.0 | 1175.7 ± 86.7 | 1134.2 ± 15.8 | 1122.2 ± 26.3 | 0.99 ± 0.08 | 1.03 ± 0.03 | **1.04** ± 0.03 | 1.01 ± 0.03 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 3.1e-16 |
| VRR_S_I_SAMECENTER | 358.3 ± 26.5 | 339.0 ± 3.6 | 337.6 ± 4.7 | 334.7 ± 2.8 | 1.06 ± 0.08 | 1.06 ± 0.08 | **1.07** ± 0.08 | 1.01 ± 0.02 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 3.1e-16 |
| VRR_D_H_SAMECENTER | 3744.0 ± 238.5 | 3728.7 ± 146.3 | 4125.6 ± 103.6 | 4121.8 ± 61.9 | 1.00 ± 0.08 | 0.91 ± 0.06 | **0.91** ± 0.06 | 1.00 ± 0.03 | 1.8e-16 / 3.2e-16 | 1.5e-16 / 3.2e-16 |
| VRR_F_G_SAMECENTER | 4676.1 ± 231.4 | 4681.4 ± 438.5 | 4985.7 ± 287.9 | 4919.5 ± 166.4 | 1.00 ± 0.11 | 0.94 ± 0.07 | **0.95** ± 0.06 | 1.01 ± 0.07 | 1.8e-16 / 3.2e-16 | 1.5e-16 / 3.2e-16 |
| VRR_G_F_SAMECENTER | 4870.8 ± 325.8 | 4690.6 ± 412.1 | 4991.5 ± 223.0 | 4911.1 ± 85.7 | 1.04 ± 0.11 | 0.98 ± 0.08 | **0.99** ± 0.07 | 1.02 ± 0.05 | 1.8e-16 / 3.2e-16 | 1.5e-16 / 3.2e-16 |
| VRR_H_D_SAMECENTER | 3995.6 ± 464.5 | 3826.3 ± 301.4 | 3823.0 ± 82.4 | 3817.4 ± 73.4 | 1.04 ± 0.15 | 1.05 ± 0.12 | **1.05** ± 0.12 | 1.00 ± 0.03 | 1.8e-16 / 3.2e-16 | 1.5e-16 / 3.2e-16 |
| VRR_I_P_SAMECENTER | 2113.8 ± 154.2 | 2075.0 ± 52.6 | 1927.0 ± 103.0 | 1879.2 ± 53.8 | 1.02 ± 0.08 | 1.10 ± 0.10 | **1.12** ± 0.09 | 1.03 ± 0.06 | 1.8e-16 / 3.2e-16 | 1.5e-16 / 3.2e-16 |
| VRR_J_S_SAMECENTER | 869.4 ± 68.0 | 899.4 ± 64.9 | 646.9 ± 43.8 | 651.8 ± 34.8 | 0.97 ± 0.10 | 1.34 ± 0.14 | **1.33** ± 0.13 | 0.99 ± 0.09 | 2.5e-16 / 3.2e-16 | 1.5e-16 / 3.2e-16 |
| VRR_P_I_SAMECENTER | 2157.7 ± 244.6 | 2096.1 ± 150.2 | 2059.6 ± 44.4 | 2074.5 ± 89.6 | 1.03 ± 0.14 | 1.05 ± 0.12 | **1.04** ± 0.13 | 0.99 ± 0.05 | 1.8e-16 / 3.2e-16 | 1.5e-16 / 3.2e-16 |
| VRR_S_J_SAMECENTER | 885.5 ± 81.3 | 907.2 ± 77.1 | 650.2 ± 56.5 | 648.0 ± 27.5 | 0.98 ± 0.12 | 1.36 ± 0.17 | **1.37** ± 0.14 | 1.00 ± 0.10 | 2.5e-16 / 3.2e-16 | 1.5e-16 / 3.2e-16 |
| VRR_D_I_SAMECENTER | 6015.2 ± 84.1 | 5957.1 ± 174.5 | 6210.7 ± 380.0 | 6048.7 ± 139.1 | 1.01 ± 0.03 | 0.97 ± 0.06 | **0.99** ± 0.03 | 1.03 ± 0.07 | 2.0e-16 / 3.5e-16 | 2.0e-16 / 4.7e-16 |
| VRR_F_H_SAMECENTER | 8021.3 ± 278.1 | 8035.8 ± 173.3 | 8868.3 ± 246.1 | 8950.9 ± 309.0 | 1.00 ± 0.04 | 0.90 ± 0.04 | **0.90** ± 0.04 | 0.99 ± 0.04 | 2.0e-16 / 3.5e-16 | 2.0e-16 / 4.7e-16 |
| VRR_G_G_SAMECENTER | 8457.8 ± 142.9 | 8546.5 ± 108.7 | 8507.8 ± 527.1 | 8398.8 ± 139.4 | 0.99 ± 0.02 | 0.99 ± 0.06 | **1.01** ± 0.02 | 1.01 ± 0.06 | 2.0e-16 / 3.5e-16 | 2.0e-16 / 4.7e-16 |
| VRR_H_F_SAMECENTER | 8161.5 ± 529.2 | 7867.0 ± 133.6 | 7640.7 ± 461.5 | 7509.5 ± 237.6 | 1.04 ± 0.07 | 1.07 ± 0.09 | **1.09** ± 0.08 | 1.02 ± 0.07 | 2.0e-16 / 3.5e-16 | 2.0e-16 / 4.7e-16 |
| VRR_I_D_SAMECENTER | 6214.2 ± 426.5 | 6094.2 ± 164.1 | 5805.4 ± 180.6 | 5747.7 ± 151.0 | 1.02 ± 0.08 | 1.07 ± 0.08 | **1.08** ± 0.08 | 1.01 ± 0.04 | 2.0e-16 / 3.5e-16 | 2.0e-16 / 4.7e-16 |
| VRR_J_P_SAMECENTER | 3543.4 ± 94.8 | 3551.5 ± 49.6 | 3322.6 ± 282.5 | 3231.5 ± 50.3 | 1.00 ± 0.03 | 1.07 ± 0.10 | **1.10** ± 0.03 | 1.03 ± 0.09 | 2.0e-16 / 3.5e-16 | 2.0e-16 / 4.7e-16 |
| VRR_K_S_SAMECENTER | 1401.1 ± 40.6 | 1394.6 ± 52.1 | 913.7 ± 20.9 | 947.3 ± 66.3 | 1.00 ± 0.05 | 1.53 ± 0.06 | **1.48** ± 0.11 | 0.96 ± 0.07 | 2.0e-16 / 3.5e-16 | 1.4e-16 / 6.1e-16 |
| VRR_P_J_SAMECENTER | 3558.4 ± 71.9 | 3505.2 ± 115.9 | 3293.2 ± 60.1 | 3273.4 ± 37.8 | 1.02 ± 0.04 | 1.08 ± 0.03 | **1.09** ± 0.03 | 1.01 ± 0.02 | 2.0e-16 / 3.5e-16 | 2.0e-16 / 4.7e-16 |
| VRR_S_K_SAMECENTER | 1402.7 ± 44.6 | 1396.7 ± 61.7 | 932.1 ± 23.7 | 945.8 ± 55.1 | 1.00 ± 0.05 | 1.50 ± 0.06 | **1.48** ± 0.10 | 0.99 ± 0.06 | 2.0e-16 / 3.5e-16 | 1.4e-16 / 6.1e-16 |
| HRR_P_P_SAMECENTER | 102.6 ± 6.2 | 101.8 ± 6.0 | 107.5 ± 3.3 | 92.6 ± 3.6 | 1.01 ± 0.09 | 0.95 ± 0.06 | **1.11** ± 0.08 | 1.16 ± 0.06 | 1.1e-16 / 1.3e-16 | 1.1e-16 / 1.3e-16 |
| HRR_D_P_SAMECENTER | 197.6 ± 12.0 | 167.7 ± 4.3 | 160.7 ± 7.5 | 135.0 ± 4.6 | 1.18 ± 0.08 | 1.23 ± 0.09 | **1.46** ± 0.10 | 1.19 ± 0.07 | 1.4e-16 / 1.3e-16 | 1.2e-16 / 1.3e-16 |
| HRR_P_D_SAMECENTER | 191.5 ± 8.1 | 165.0 ± 5.0 | 159.8 ± 6.2 | 138.4 ± 2.9 | 1.16 ± 0.06 | 1.20 ± 0.07 | **1.38** ± 0.07 | 1.15 ± 0.05 | 1.4e-16 / 1.3e-16 | 1.2e-16 / 1.3e-16 |
| HRR_D_D_SAMECENTER | 419.7 ± 70.4 | 397.1 ± 32.8 | 354.2 ± 19.7 | 258.6 ± 5.2 | 1.06 ± 0.20 | 1.18 ± 0.21 | **1.62** ± 0.27 | 1.37 ± 0.08 | 2.1e-16 / 1.8e-16 | 1.5e-16 / 1.5e-16 |
| HRR_F_P_SAMECENTER | 310.3 ± 30.1 | 308.1 ± 15.9 | 275.8 ± 7.6 | 210.8 ± 4.3 | 1.01 ± 0.11 | 1.13 ± 0.11 | **1.47** ± 0.15 | 1.31 ± 0.05 | 2.1e-16 / 1.8e-16 | 1.5e-16 / 1.5e-16 |
| HRR_P_F_SAMECENTER | 366.7 ± 84.6 | 342.8 ± 71.1 | 281.7 ± 18.1 | 252.5 ± 77.0 | 1.07 ± 0.33 | 1.30 ± 0.31 | **1.45** ± 0.56 | 1.12 ± 0.35 | 2.1e-16 / 1.8e-16 | 1.5e-16 / 1.5e-16 |
| HRR_D_F_SAMECENTER | 1166.7 ± 54.7 | 1139.4 ± 17.7 | 1166.4 ± 46.0 | 1042.8 ± 15.7 | 1.02 ± 0.05 | 1.00 ± 0.06 | **1.12** ± 0.06 | 1.12 ± 0.05 | 1.8e-16 / 8.7e-17 | 1.5e-16 / 1.4e-16 |
| HRR_F_D_SAMECENTER | 1156.3 ± 25.6 | 1125.2 ± 12.9 | 1179.5 ± 77.1 | 1042.0 ± 19.5 | 1.03 ± 0.03 | 0.98 ± 0.07 | **1.11** ± 0.03 | 1.13 ± 0.08 | 1.8e-16 / 8.7e-17 | 1.5e-16 / 1.4e-16 |
| HRR_G_P_SAMECENTER | 714.5 ± 54.9 | 699.1 ± 14.2 | 616.6 ± 70.7 | 433.4 ± 12.2 | 1.02 ± 0.08 | 1.16 ± 0.16 | **1.65** ± 0.13 | 1.42 ± 0.17 | 1.8e-16 / 8.7e-17 | 1.5e-16 / 1.4e-16 |
| HRR_P_G_SAMECENTER | 707.0 ± 26.3 | 704.0 ± 10.3 | 592.1 ± 21.6 | 451.7 ± 23.9 | 1.00 ± 0.04 | 1.19 ± 0.06 | **1.57** ± 0.10 | 1.31 ± 0.08 | 1.8e-16 / 8.7e-17 | 1.5e-16 / 1.4e-16 |
| HRR_D_G_SAMECENTER | 2500.1 ± 122.9 | 2385.4 ± 51.8 | 2448.1 ± 69.8 | 2155.1 ± 41.5 | 1.05 ± 0.06 | 1.02 ± 0.06 | **1.16** ± 0.06 | 1.14 ± 0.04 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 1.2e-16 |
| HRR_F_F_SAMECENTER | 2886.9 ± 109.5 | 2789.3 ± 55.3 | 2805.8 ± 40.8 | 2731.0 ± 69.5 | 1.04 ± 0.04 | 1.03 ± 0.04 | **1.06** ± 0.05 | 1.03 ± 0.03 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 1.2e-16 |
| HRR_G_D_SAMECENTER | 2440.0 ± 133.7 | 2361.0 ± 33.0 | 2358.0 ± 72.7 | 2190.5 ± 81.3 | 1.03 ± 0.06 | 1.03 ± 0.07 | **1.11** ± 0.07 | 1.08 ± 0.05 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 1.2e-16 |
| HRR_H_P_SAMECENTER | 1484.5 ± 29.6 | 1417.3 ± 13.9 | 1370.0 ± 16.4 | 1101.3 ± 61.1 | 1.05 ± 0.02 | 1.08 ± 0.03 | **1.35** ± 0.08 | 1.24 ± 0.07 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 1.2e-16 |
| HRR_P_H_SAMECENTER | 1514.9 ± 89.9 | 1435.3 ± 36.8 | 1438.3 ± 77.9 | 1154.0 ± 52.8 | 1.06 ± 0.07 | 1.05 ± 0.08 | **1.31** ± 0.10 | 1.25 ± 0.09 | 2.6e-16 / 2.1e-16 | 2.2e-16 / 1.2e-16 |
| HRR_D_H_SAMECENTER | 4479.0 ± 103.9 | 4369.3 ± 85.4 | 4121.1 ± 61.9 | 3541.3 ± 72.2 | 1.03 ± 0.03 | 1.09 ± 0.03 | **1.26** ± 0.04 | 1.16 ± 0.03 | 2.5e-16 / 3.2e-16 | 1.9e-16 / 2.7e-16 |
| HRR_F_G_SAMECENTER | 5430.5 ± 101.7 | 5268.4 ± 84.8 | 5076.1 ± 132.2 | 4726.4 ± 154.2 | 1.03 ± 0.03 | 1.07 ± 0.03 | **1.15** ± 0.04 | 1.07 ± 0.04 | 2.5e-16 / 3.2e-16 | 1.9e-16 / 2.7e-16 |
| HRR_G_F_SAMECENTER | 5318.5 ± 90.6 | 5273.2 ± 146.3 | 5047.9 ± 244.4 | 4655.9 ± 46.6 | 1.01 ± 0.03 | 1.05 ± 0.05 | **1.14** ± 0.02 | 1.08 ± 0.05 | 2.5e-16 / 3.2e-16 | 1.9e-16 / 2.7e-16 |
| HRR_H_D_SAMECENTER | 4496.7 ± 109.0 | 4394.5 ± 116.1 | 4100.7 ± 160.2 | 3350.2 ± 101.2 | 1.02 ± 0.04 | 1.10 ± 0.05 | **1.34** ± 0.05 | 1.22 ± 0.06 | 2.5e-16 / 3.2e-16 | 1.9e-16 / 2.7e-16 |
| HRR_I_P_SAMECENTER | 2738.0 ± 106.9 | 2708.8 ± 109.9 | 2327.3 ± 50.5 | 1587.6 ± 70.8 | 1.01 ± 0.06 | 1.18 ± 0.05 | **1.72** ± 0.10 | 1.47 ± 0.07 | 2.5e-16 / 3.2e-16 | 1.9e-16 / 2.7e-16 |
| HRR_P_I_SAMECENTER | 2792.2 ± 77.0 | 2762.2 ± 40.7 | 2351.5 ± 56.1 | 1665.9 ± 124.6 | 1.01 ± 0.03 | 1.19 ± 0.04 | **1.68** ± 0.13 | 1.41 ± 0.11 | 2.5e-16 / 3.2e-16 | 1.9e-16 / 2.7e-16 |
| HRR_D_I_SAMECENTER | 6851.4 ± 146.3 | 6729.7 ± 117.0 | 6233.0 ± 276.9 | 5020.2 ± 357.0 | 1.02 ± 0.03 | 1.10 ± 0.05 | **1.36** ± 0.10 | 1.24 ± 0.10 | 2.0e-16 / 3.5e-16 | 1.6e-16 / 2.3e-16 |
| HRR_F_H_SAMECENTER | 7704.9 ± 218.6 | 8812.7 ± 366.4 | 7765.5 ± 60.4 | 7241.8 ± 170.2 | 0.87 ± 0.04 | 0.99 ± 0.03 | **1.06** ± 0.04 | 1.07 ± 0.03 | 2.0e-16 / 3.5e-16 | 1.6e-16 / 2.3e-16 |
| HRR_G_G_SAMECENTER | 8254.2 ± 320.1 | 8947.0 ± 393.6 | 8304.5 ± 82.0 | 7056.5 ± 179.6 | 0.92 ± 0.05 | 0.99 ± 0.04 | **1.17** ± 0.05 | 1.18 ± 0.03 | 2.0e-16 / 3.5e-16 | 1.6e-16 / 2.3e-16 |
| HRR_H_F_SAMECENTER | 7774.1 ± 195.8 | 8193.7 ± 247.3 | 8176.5 ± 531.3 | 6729.2 ± 184.3 | 0.95 ± 0.04 | 0.95 ± 0.07 | **1.16** ± 0.04 | 1.22 ± 0.09 | 2.0e-16 / 3.5e-16 | 1.6e-16 / 2.3e-16 |
| HRR_I_D_SAMECENTER | 6768.2 ± 81.7 | 6496.7 ± 37.5 | 6098.0 ± 106.6 | 4729.9 ± 128.1 | 1.04 ± 0.01 | 1.11 ± 0.02 | **1.43** ± 0.04 | 1.29 ± 0.04 | 2.0e-16 / 3.5e-16 | 1.6e-16 / 2.3e-16 |
| HRR_J_P_SAMECENTER | 4282.6 ± 97.9 | 4168.0 ± 64.9 | 3623.2 ± 96.8 | 2158.2 ± 94.0 | 1.03 ± 0.03 | 1.18 ± 0.04 | **1.98** ± 0.10 | 1.68 ± 0.09 | 2.0e-16 / 3.5e-16 | 1.6e-16 / 2.3e-16 |
| HRR_P_J_SAMECENTER | 4393.4 ± 152.9 | 4147.8 ± 53.6 | 3678.0 ± 160.8 | 2232.5 ± 137.5 | 1.06 ± 0.04 | 1.19 ± 0.07 | **1.97** ± 0.14 | 1.65 ± 0.12 | 2.0e-16 / 3.5e-16 | 1.6e-16 / 2.3e-16 |

##### GCC 15.2.1, double, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 93.0 ± 1.1 | 91.8 ± 1.4 | 93.9 ± 1.4 | 76.5 ± 1.2 | 1.01 ± 0.02 | 0.99 ± 0.02 | **1.22** ± 0.02 | 1.23 ± 0.03 | 8.3e-17 / 7.2e-17 | 1.1e-16 / 1.1e-16 |
| VRR_S_P_SAMECENTER | 92.4 ± 1.0 | 91.4 ± 0.6 | 93.1 ± 1.0 | 76.5 ± 1.7 | 1.01 ± 0.01 | 0.99 ± 0.01 | **1.21** ± 0.03 | 1.22 ± 0.03 | 8.3e-17 / 7.2e-17 | 1.1e-16 / 1.1e-16 |
| VRR_D_S_SAMECENTER | 137.7 ± 13.2 | 138.1 ± 9.2 | 139.1 ± 10.7 | 130.5 ± 4.4 | 1.00 ± 0.12 | 0.99 ± 0.12 | **1.06** ± 0.11 | 1.07 ± 0.09 | 1.7e-16 / 1.7e-16 | 1.6e-16 / 1.7e-16 |
| VRR_P_P_SAMECENTER | 147.2 ± 14.4 | 149.6 ± 14.3 | 144.8 ± 14.0 | 132.1 ± 6.9 | 0.98 ± 0.13 | 1.02 ± 0.14 | **1.11** ± 0.12 | 1.10 ± 0.12 | 1.7e-16 / 1.7e-16 | 1.6e-16 / 1.7e-16 |
| VRR_S_D_SAMECENTER | 141.8 ± 10.8 | 139.1 ± 11.8 | 141.6 ± 11.4 | 130.4 ± 3.7 | 1.02 ± 0.12 | 1.00 ± 0.11 | **1.09** ± 0.09 | 1.09 ± 0.09 | 1.7e-16 / 1.7e-16 | 1.6e-16 / 1.7e-16 |
| VRR_D_P_SAMECENTER | 277.7 ± 26.2 | 293.0 ± 25.5 | 306.0 ± 17.0 | 180.4 ± 8.1 | 0.95 ± 0.12 | 0.91 ± 0.10 | **1.54** ± 0.16 | 1.70 ± 0.12 | 1.1e-16 / 1.8e-16 | 1.7e-16 / 1.7e-16 |
| VRR_F_S_SAMECENTER | 209.7 ± 8.9 | 201.4 ± 9.9 | 191.6 ± 13.3 | 147.8 ± 4.3 | 1.04 ± 0.07 | 1.09 ± 0.09 | **1.42** ± 0.07 | 1.30 ± 0.10 | 1.1e-16 / 1.8e-16 | 1.7e-16 / 1.7e-16 |
| VRR_P_D_SAMECENTER | 289.4 ± 22.6 | 309.9 ± 25.5 | 318.7 ± 24.0 | 175.5 ± 5.8 | 0.93 ± 0.11 | 0.91 ± 0.10 | **1.65** ± 0.14 | 1.82 ± 0.15 | 1.1e-16 / 1.8e-16 | 1.7e-16 / 1.7e-16 |
| VRR_S_F_SAMECENTER | 206.1 ± 12.2 | 200.8 ± 16.5 | 187.9 ± 14.9 | 146.4 ± 4.5 | 1.03 ± 0.10 | 1.10 ± 0.11 | **1.41** ± 0.09 | 1.28 ± 0.11 | 1.1e-16 / 1.8e-16 | 1.7e-16 / 1.7e-16 |
| VRR_D_D_SAMECENTER | 670.0 ± 17.8 | 666.4 ± 31.5 | 677.9 ± 29.1 | 363.9 ± 5.1 | 1.01 ± 0.05 | 0.99 ± 0.05 | **1.84** ± 0.06 | 1.86 ± 0.08 | 1.9e-16 / 2.8e-16 | 2.9e-16 / 2.6e-16 |
| VRR_F_P_SAMECENTER | 560.6 ± 22.6 | 546.1 ± 24.9 | 536.6 ± 37.2 | 317.8 ± 18.2 | 1.03 ± 0.06 | 1.04 ± 0.08 | **1.76** ± 0.12 | 1.69 ± 0.15 | 1.9e-16 / 2.8e-16 | 2.9e-16 / 2.6e-16 |
| VRR_G_S_SAMECENTER | 272.5 ± 22.1 | 279.0 ± 25.7 | 264.7 ± 29.0 | 244.5 ± 12.2 | 0.98 ± 0.12 | 1.03 ± 0.14 | **1.11** ± 0.11 | 1.08 ± 0.13 | 1.9e-16 / 2.8e-16 | 2.9e-16 / 2.6e-16 |
| VRR_P_F_SAMECENTER | 589.5 ± 42.7 | 585.0 ± 56.3 | 562.8 ± 50.9 | 316.1 ± 12.5 | 1.01 ± 0.12 | 1.05 ± 0.12 | **1.86** ± 0.15 | 1.78 ± 0.18 | 1.9e-16 / 2.8e-16 | 2.9e-16 / 2.6e-16 |
| VRR_S_G_SAMECENTER | 295.4 ± 35.1 | 293.5 ± 39.2 | 276.1 ± 27.1 | 241.9 ± 4.7 | 1.01 ± 0.18 | 1.07 ± 0.16 | **1.22** ± 0.15 | 1.14 ± 0.11 | 1.9e-16 / 2.8e-16 | 2.9e-16 / 2.6e-16 |
| VRR_D_F_SAMECENTER | 1931.0 ± 100.9 | 1912.1 ± 18.0 | 1960.9 ± 46.2 | 1140.7 ± 18.8 | 1.01 ± 0.05 | 0.98 ± 0.06 | **1.69** ± 0.09 | 1.72 ± 0.05 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| VRR_F_D_SAMECENTER | 1911.4 ± 20.8 | 1923.0 ± 34.9 | 1959.4 ± 65.8 | 1129.6 ± 26.1 | 0.99 ± 0.02 | 0.98 ± 0.03 | **1.69** ± 0.04 | 1.73 ± 0.07 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| VRR_G_P_SAMECENTER | 1045.6 ± 42.2 | 1064.2 ± 46.7 | 1124.9 ± 75.8 | 552.7 ± 16.4 | 0.98 ± 0.06 | 0.93 ± 0.07 | **1.89** ± 0.09 | 2.04 ± 0.15 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| VRR_H_S_SAMECENTER | 485.6 ± 38.7 | 462.6 ± 40.9 | 451.4 ± 31.0 | 329.4 ± 13.1 | 1.05 ± 0.13 | 1.08 ± 0.11 | **1.47** ± 0.13 | 1.37 ± 0.11 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| VRR_P_G_SAMECENTER | 995.6 ± 44.8 | 1048.2 ± 72.8 | 1088.3 ± 83.2 | 561.8 ± 22.0 | 0.95 ± 0.08 | 0.91 ± 0.08 | **1.77** ± 0.11 | 1.94 ± 0.17 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| VRR_S_H_SAMECENTER | 493.8 ± 22.5 | 454.6 ± 16.6 | 452.2 ± 21.4 | 327.0 ± 12.2 | 1.09 ± 0.06 | 1.09 ± 0.07 | **1.51** ± 0.09 | 1.38 ± 0.08 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| VRR_D_G_SAMECENTER | 4225.4 ± 54.8 | 4209.2 ± 128.0 | 4457.0 ± 39.8 | 2291.2 ± 68.5 | 1.00 ± 0.03 | 0.95 ± 0.01 | **1.84** ± 0.06 | 1.95 ± 0.06 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| VRR_F_F_SAMECENTER | 5020.9 ± 35.9 | 5070.6 ± 36.4 | 5560.5 ± 31.8 | 2832.7 ± 58.7 | 0.99 ± 0.01 | 0.90 ± 0.01 | **1.77** ± 0.04 | 1.96 ± 0.04 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| VRR_G_D_SAMECENTER | 4268.8 ± 23.5 | 4240.1 ± 62.9 | 4465.0 ± 43.2 | 2280.3 ± 67.5 | 1.01 ± 0.02 | 0.96 ± 0.01 | **1.87** ± 0.06 | 1.96 ± 0.06 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| VRR_H_P_SAMECENTER | 2318.4 ± 73.0 | 2328.3 ± 33.9 | 2281.6 ± 36.3 | 1241.3 ± 23.0 | 1.00 ± 0.03 | 1.02 ± 0.04 | **1.87** ± 0.07 | 1.84 ± 0.04 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| VRR_I_S_SAMECENTER | 814.9 ± 30.1 | 825.3 ± 13.0 | 767.3 ± 24.3 | 513.4 ± 33.4 | 0.99 ± 0.04 | 1.06 ± 0.05 | **1.59** ± 0.12 | 1.49 ± 0.11 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| VRR_P_H_SAMECENTER | 2270.2 ± 25.9 | 2295.8 ± 35.3 | 2302.3 ± 34.5 | 1251.3 ± 25.3 | 0.99 ± 0.02 | 0.99 ± 0.02 | **1.81** ± 0.04 | 1.84 ± 0.05 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| VRR_S_I_SAMECENTER | 838.7 ± 55.5 | 817.6 ± 13.5 | 757.1 ± 26.1 | 515.3 ± 46.5 | 1.03 ± 0.07 | 1.11 ± 0.08 | **1.63** ± 0.18 | 1.47 ± 0.14 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| VRR_D_H_SAMECENTER | 6976.1 ± 257.4 | 7037.9 ± 164.5 | 8482.5 ± 145.6 | 3718.1 ± 117.7 | 0.99 ± 0.04 | 0.82 ± 0.03 | **1.88** ± 0.09 | 2.28 ± 0.08 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| VRR_F_G_SAMECENTER | 8913.3 ± 239.5 | 8995.6 ± 199.7 | 9848.7 ± 175.7 | 4812.7 ± 139.6 | 0.99 ± 0.03 | 0.91 ± 0.03 | **1.85** ± 0.07 | 2.05 ± 0.07 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| VRR_G_F_SAMECENTER | 8981.4 ± 150.1 | 9184.4 ± 146.7 | 9930.1 ± 184.8 | 4840.5 ± 116.0 | 0.98 ± 0.02 | 0.90 ± 0.02 | **1.86** ± 0.05 | 2.05 ± 0.06 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| VRR_H_D_SAMECENTER | 7010.4 ± 76.8 | 7137.7 ± 47.7 | 7754.1 ± 233.8 | 3510.6 ± 128.0 | 0.98 ± 0.01 | 0.90 ± 0.03 | **2.00** ± 0.08 | 2.21 ± 0.10 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| VRR_I_P_SAMECENTER | 3974.5 ± 54.0 | 4022.0 ± 65.0 | 3733.7 ± 132.1 | 1734.4 ± 62.6 | 0.99 ± 0.02 | 1.06 ± 0.04 | **2.29** ± 0.09 | 2.15 ± 0.11 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| VRR_J_S_SAMECENTER | 1726.0 ± 107.2 | 1755.8 ± 92.3 | 1488.2 ± 88.4 | 897.4 ± 48.6 | 0.98 ± 0.08 | 1.16 ± 0.10 | **1.92** ± 0.16 | 1.66 ± 0.13 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| VRR_P_I_SAMECENTER | 3953.8 ± 33.3 | 3958.3 ± 51.5 | 4068.9 ± 66.6 | 1799.3 ± 55.3 | 1.00 ± 0.02 | 0.97 ± 0.02 | **2.20** ± 0.07 | 2.26 ± 0.08 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| VRR_S_J_SAMECENTER | 1684.9 ± 102.1 | 1740.7 ± 84.7 | 1429.2 ± 58.8 | 894.7 ± 34.0 | 0.97 ± 0.08 | 1.18 ± 0.09 | **1.88** ± 0.13 | 1.60 ± 0.09 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| VRR_D_I_SAMECENTER | 11645.6 ± 228.4 | 11672.3 ± 232.8 | 12171.4 ± 126.9 | 5122.1 ± 166.5 | 1.00 ± 0.03 | 0.96 ± 0.02 | **2.27** ± 0.09 | 2.38 ± 0.08 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| VRR_F_H_SAMECENTER | 15476.3 ± 234.3 | 15606.8 ± 158.8 | 18605.9 ± 155.2 | 7506.2 ± 127.6 | 0.99 ± 0.02 | 0.83 ± 0.01 | **2.06** ± 0.05 | 2.48 ± 0.05 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| VRR_G_G_SAMECENTER | 16777.7 ± 247.3 | 17102.5 ± 133.9 | 17471.5 ± 180.1 | 7438.3 ± 524.6 | 0.98 ± 0.02 | 0.96 ± 0.02 | **2.26** ± 0.16 | 2.35 ± 0.17 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| VRR_H_F_SAMECENTER | 15599.0 ± 438.6 | 15900.5 ± 616.2 | 15675.7 ± 386.5 | 6916.7 ± 221.5 | 0.98 ± 0.05 | 1.00 ± 0.04 | **2.26** ± 0.10 | 2.27 ± 0.09 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| VRR_I_D_SAMECENTER | 11517.2 ± 173.6 | 11774.0 ± 241.7 | 11422.0 ± 307.7 | 5135.0 ± 317.1 | 0.98 ± 0.02 | 1.01 ± 0.03 | **2.24** ± 0.14 | 2.22 ± 0.15 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| VRR_J_P_SAMECENTER | 6921.7 ± 222.1 | 6912.9 ± 102.4 | 6461.7 ± 135.3 | 2475.5 ± 126.4 | 1.00 ± 0.04 | 1.07 ± 0.04 | **2.80** ± 0.17 | 2.61 ± 0.14 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| VRR_K_S_SAMECENTER | 3057.3 ± 72.7 | 3117.4 ± 67.2 | 2200.2 ± 63.6 | 1443.0 ± 25.5 | 0.98 ± 0.03 | 1.39 ± 0.05 | **2.12** ± 0.06 | 1.52 ± 0.05 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| VRR_P_J_SAMECENTER | 7229.7 ± 1140.8 | 7184.6 ± 983.0 | 7044.2 ± 1231.2 | 2632.4 ± 369.9 | 1.01 ± 0.21 | 1.03 ± 0.24 | **2.75** ± 0.58 | 2.68 ± 0.60 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| VRR_S_K_SAMECENTER | 3418.1 ± 300.0 | 3368.4 ± 264.6 | 2469.3 ± 292.0 | 1527.7 ± 84.9 | 1.01 ± 0.12 | 1.38 ± 0.20 | **2.24** ± 0.23 | 1.62 ± 0.21 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| HRR_P_P_SAMECENTER | 178.2 ± 9.3 | 174.2 ± 10.8 | 178.3 ± 7.6 | 139.3 ± 6.6 | 1.02 ± 0.08 | 1.00 ± 0.07 | **1.28** ± 0.09 | 1.28 ± 0.08 | 1.7e-16 / 1.7e-16 | 1.6e-16 / 1.7e-16 |
| HRR_D_P_SAMECENTER | 316.6 ± 15.7 | 290.4 ± 14.8 | 256.9 ± 12.0 | 175.7 ± 7.1 | 1.09 ± 0.08 | 1.23 ± 0.08 | **1.80** ± 0.12 | 1.46 ± 0.09 | 1.1e-16 / 1.8e-16 | 1.7e-16 / 1.7e-16 |
| HRR_P_D_SAMECENTER | 322.2 ± 17.0 | 293.6 ± 11.7 | 258.7 ± 9.6 | 173.3 ± 10.4 | 1.10 ± 0.07 | 1.25 ± 0.08 | **1.86** ± 0.15 | 1.49 ± 0.11 | 1.1e-16 / 1.8e-16 | 1.7e-16 / 1.7e-16 |
| HRR_D_D_SAMECENTER | 598.2 ± 34.1 | 611.6 ± 14.4 | 509.3 ± 19.3 | 366.7 ± 6.9 | 0.98 ± 0.06 | 1.17 ± 0.08 | **1.63** ± 0.10 | 1.39 ± 0.06 | 1.9e-16 / 2.8e-16 | 2.9e-16 / 2.6e-16 |
| HRR_F_P_SAMECENTER | 486.0 ± 14.6 | 492.3 ± 14.6 | 433.0 ± 7.8 | 310.9 ± 7.3 | 0.99 ± 0.04 | 1.12 ± 0.04 | **1.56** ± 0.06 | 1.39 ± 0.04 | 1.9e-16 / 2.8e-16 | 2.9e-16 / 2.6e-16 |
| HRR_P_F_SAMECENTER | 508.2 ± 53.9 | 519.1 ± 54.1 | 435.1 ± 15.0 | 307.7 ± 7.1 | 0.98 ± 0.15 | 1.17 ± 0.13 | **1.65** ± 0.18 | 1.41 ± 0.06 | 1.9e-16 / 2.8e-16 | 2.9e-16 / 2.6e-16 |
| HRR_D_F_SAMECENTER | 1453.7 ± 75.9 | 1409.9 ± 17.8 | 1399.7 ± 71.0 | 1146.7 ± 14.0 | 1.03 ± 0.06 | 1.04 ± 0.08 | **1.27** ± 0.07 | 1.22 ± 0.06 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| HRR_F_D_SAMECENTER | 1433.5 ± 35.4 | 1417.9 ± 17.7 | 1337.1 ± 17.7 | 1127.7 ± 16.2 | 1.01 ± 0.03 | 1.07 ± 0.03 | **1.27** ± 0.04 | 1.19 ± 0.02 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| HRR_G_P_SAMECENTER | 1002.8 ± 51.9 | 982.4 ± 35.8 | 834.8 ± 44.0 | 557.7 ± 16.1 | 1.02 ± 0.06 | 1.20 ± 0.09 | **1.80** ± 0.11 | 1.50 ± 0.09 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| HRR_P_G_SAMECENTER | 1003.6 ± 40.3 | 996.6 ± 20.1 | 844.7 ± 24.0 | 561.3 ± 25.3 | 1.01 ± 0.05 | 1.19 ± 0.06 | **1.79** ± 0.11 | 1.50 ± 0.08 | 1.5e-16 / 2.2e-16 | 1.8e-16 / 2.5e-16 |
| HRR_D_G_SAMECENTER | 2889.5 ± 48.6 | 2813.2 ± 62.3 | 2781.3 ± 86.4 | 2218.9 ± 65.5 | 1.03 ± 0.03 | 1.04 ± 0.04 | **1.30** ± 0.04 | 1.25 ± 0.05 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| HRR_F_F_SAMECENTER | 3273.5 ± 59.1 | 3199.0 ± 36.1 | 3177.1 ± 65.4 | 2854.4 ± 78.4 | 1.02 ± 0.02 | 1.03 ± 0.03 | **1.15** ± 0.04 | 1.11 ± 0.04 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| HRR_G_D_SAMECENTER | 2826.6 ± 39.5 | 2783.2 ± 39.5 | 2675.1 ± 29.9 | 2292.3 ± 74.2 | 1.02 ± 0.02 | 1.06 ± 0.02 | **1.23** ± 0.04 | 1.17 ± 0.04 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| HRR_H_P_SAMECENTER | 1925.1 ± 82.1 | 1865.1 ± 32.8 | 1785.7 ± 65.4 | 1216.7 ± 17.0 | 1.03 ± 0.05 | 1.08 ± 0.06 | **1.58** ± 0.07 | 1.47 ± 0.06 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| HRR_P_H_SAMECENTER | 1929.1 ± 24.2 | 1901.0 ± 25.3 | 1820.5 ± 43.9 | 1264.3 ± 32.6 | 1.01 ± 0.02 | 1.06 ± 0.03 | **1.53** ± 0.04 | 1.44 ± 0.05 | 1.5e-16 / 3.8e-16 | 1.5e-16 / 2.9e-16 |
| HRR_D_H_SAMECENTER | 5284.8 ± 128.7 | 5290.0 ± 154.8 | 4777.7 ± 88.8 | 3671.7 ± 101.3 | 1.00 ± 0.04 | 1.11 ± 0.03 | **1.44** ± 0.05 | 1.30 ± 0.04 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| HRR_F_G_SAMECENTER | 6260.9 ± 82.6 | 6133.1 ± 142.0 | 5735.6 ± 262.3 | 4723.5 ± 109.9 | 1.02 ± 0.03 | 1.09 ± 0.05 | **1.33** ± 0.04 | 1.21 ± 0.06 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| HRR_G_F_SAMECENTER | 6149.1 ± 94.2 | 6106.7 ± 135.4 | 5707.9 ± 158.4 | 4743.0 ± 111.3 | 1.01 ± 0.03 | 1.08 ± 0.03 | **1.30** ± 0.04 | 1.20 ± 0.04 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| HRR_H_D_SAMECENTER | 5338.9 ± 96.2 | 5231.7 ± 100.4 | 4751.2 ± 146.5 | 3463.8 ± 144.0 | 1.02 ± 0.03 | 1.12 ± 0.04 | **1.54** ± 0.07 | 1.37 ± 0.07 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| HRR_I_P_SAMECENTER | 3630.6 ± 103.3 | 3589.6 ± 82.7 | 2999.4 ± 85.3 | 1727.0 ± 68.6 | 1.01 ± 0.04 | 1.21 ± 0.05 | **2.10** ± 0.10 | 1.74 ± 0.08 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| HRR_P_I_SAMECENTER | 3641.2 ± 84.9 | 3619.8 ± 94.5 | 3065.2 ± 66.9 | 1752.9 ± 78.3 | 1.01 ± 0.04 | 1.19 ± 0.04 | **2.08** ± 0.10 | 1.75 ± 0.09 | 2.2e-16 / 2.5e-16 | 2.2e-16 / 5.4e-16 |
| HRR_D_I_SAMECENTER | 8447.3 ± 128.1 | 8523.6 ± 278.9 | 7448.4 ± 561.8 | 5119.2 ± 234.2 | 0.99 ± 0.04 | 1.13 ± 0.09 | **1.65** ± 0.08 | 1.46 ± 0.13 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| HRR_F_H_SAMECENTER | 9419.3 ± 276.3 | 10661.7 ± 302.4 | 9147.4 ± 409.7 | 7490.2 ± 130.1 | 0.88 ± 0.04 | 1.03 ± 0.06 | **1.26** ± 0.04 | 1.22 ± 0.06 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| HRR_G_G_SAMECENTER | 9784.2 ± 432.7 | 10756.9 ± 320.7 | 9601.0 ± 76.9 | 7328.5 ± 248.4 | 0.91 ± 0.05 | 1.02 ± 0.05 | **1.34** ± 0.07 | 1.31 ± 0.05 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| HRR_H_F_SAMECENTER | 9377.7 ± 207.6 | 9973.2 ± 173.7 | 9432.5 ± 523.1 | 7062.4 ± 286.5 | 0.94 ± 0.03 | 0.99 ± 0.06 | **1.33** ± 0.06 | 1.34 ± 0.09 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| HRR_I_D_SAMECENTER | 8382.7 ± 86.6 | 8331.3 ± 62.0 | 7341.1 ± 209.4 | 5128.2 ± 145.5 | 1.01 ± 0.01 | 1.14 ± 0.03 | **1.63** ± 0.05 | 1.43 ± 0.06 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| HRR_J_P_SAMECENTER | 5862.7 ± 56.7 | 5942.7 ± 29.2 | 4737.2 ± 142.6 | 2409.4 ± 121.8 | 0.99 ± 0.01 | 1.24 ± 0.04 | **2.43** ± 0.13 | 1.97 ± 0.12 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |
| HRR_P_J_SAMECENTER | 5911.5 ± 83.6 | 5929.9 ± 79.2 | 4806.6 ± 127.9 | 2447.6 ± 51.1 | 1.00 ± 0.02 | 1.23 ± 0.04 | **2.42** ± 0.06 | 1.96 ± 0.07 | 1.8e-16 / 3.9e-16 | 2.2e-16 / 5.8e-16 |

##### GCC 15.2.1, double, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 976.3 ± 90.5 | 1009.4 ± 105.9 | 1017.5 ± 100.7 | 282.4 ± 11.7 | 0.97 ± 0.14 | 0.96 ± 0.13 | **3.46** ± 0.35 | 3.60 ± 0.39 | 1.9e-16 / 2.1e-16 | 1.4e-16 / 2.1e-16 |
| VRR_S_P_SAMECENTER | 1027.7 ± 47.7 | 988.6 ± 114.4 | 986.2 ± 116.2 | 287.2 ± 18.8 | 1.04 ± 0.13 | 1.04 ± 0.13 | **3.58** ± 0.29 | 3.43 ± 0.46 | 1.9e-16 / 2.1e-16 | 1.4e-16 / 2.1e-16 |
| VRR_D_S_SAMECENTER | 1763.9 ± 116.0 | 1797.4 ± 121.8 | 1797.0 ± 137.2 | 759.5 ± 48.0 | 0.98 ± 0.09 | 0.98 ± 0.10 | **2.32** ± 0.21 | 2.37 ± 0.23 | 2.4e-16 / 2.8e-16 | 2.1e-16 / 2.0e-16 |
| VRR_P_P_SAMECENTER | 2004.7 ± 250.1 | 2239.9 ± 78.4 | 2057.0 ± 209.9 | 791.6 ± 15.0 | 0.89 ± 0.12 | 0.97 ± 0.16 | **2.53** ± 0.32 | 2.60 ± 0.27 | 2.4e-16 / 2.8e-16 | 2.1e-16 / 2.0e-16 |
| VRR_S_D_SAMECENTER | 1834.9 ± 102.8 | 1793.9 ± 110.8 | 1718.7 ± 114.8 | 789.1 ± 22.4 | 1.02 ± 0.09 | 1.07 ± 0.09 | **2.33** ± 0.15 | 2.18 ± 0.16 | 2.4e-16 / 2.8e-16 | 2.1e-16 / 2.0e-16 |
| VRR_D_P_SAMECENTER | 3313.0 ± 353.8 | 3362.5 ± 250.8 | 2928.4 ± 431.2 | 920.5 ± 69.8 | 0.99 ± 0.13 | 1.13 ± 0.21 | **3.60** ± 0.47 | 3.18 ± 0.53 | 1.8e-16 / 2.4e-16 | 1.9e-16 / 2.9e-16 |
| VRR_F_S_SAMECENTER | 2558.9 ± 107.1 | 2635.9 ± 121.7 | 2658.6 ± 141.5 | 858.0 ± 39.6 | 0.97 ± 0.06 | 0.96 ± 0.07 | **2.98** ± 0.19 | 3.10 ± 0.22 | 1.8e-16 / 2.4e-16 | 1.9e-16 / 2.9e-16 |
| VRR_P_D_SAMECENTER | 3319.5 ± 373.5 | 3527.0 ± 201.0 | 2707.8 ± 527.2 | 927.4 ± 48.7 | 0.94 ± 0.12 | 1.23 ± 0.28 | **3.58** ± 0.44 | 2.92 ± 0.59 | 1.8e-16 / 2.4e-16 | 1.9e-16 / 2.9e-16 |
| VRR_S_F_SAMECENTER | 2515.5 ± 248.1 | 2564.4 ± 118.6 | 2665.5 ± 105.5 | 856.5 ± 17.4 | 0.98 ± 0.11 | 0.94 ± 0.10 | **2.94** ± 0.30 | 3.11 ± 0.14 | 1.8e-16 / 2.4e-16 | 1.9e-16 / 2.9e-16 |
| VRR_D_D_SAMECENTER | 5981.6 ± 163.6 | 6166.2 ± 203.1 | 4789.8 ± 223.9 | 1693.6 ± 110.0 | 0.97 ± 0.04 | 1.25 ± 0.07 | **3.53** ± 0.25 | 2.83 ± 0.23 | 1.8e-16 / 3.4e-16 | 2.0e-16 / 2.0e-16 |
| VRR_F_P_SAMECENTER | 5173.9 ± 308.6 | 5154.3 ± 192.1 | 4063.5 ± 162.2 | 1742.7 ± 57.6 | 1.00 ± 0.07 | 1.27 ± 0.09 | **2.97** ± 0.20 | 2.33 ± 0.12 | 1.8e-16 / 3.4e-16 | 2.0e-16 / 2.0e-16 |
| VRR_G_S_SAMECENTER | 3329.8 ± 163.0 | 3307.4 ± 215.3 | 3317.1 ± 168.3 | 1511.0 ± 59.1 | 1.01 ± 0.08 | 1.00 ± 0.07 | **2.20** ± 0.14 | 2.20 ± 0.14 | 1.8e-16 / 3.4e-16 | 2.0e-16 / 2.0e-16 |
| VRR_P_F_SAMECENTER | 5466.7 ± 292.7 | 5276.6 ± 338.8 | 4414.2 ± 320.0 | 1704.8 ± 94.1 | 1.04 ± 0.09 | 1.24 ± 0.11 | **3.21** ± 0.25 | 2.59 ± 0.24 | 1.8e-16 / 3.4e-16 | 2.0e-16 / 2.0e-16 |
| VRR_S_G_SAMECENTER | 3403.1 ± 207.9 | 3358.6 ± 87.8 | 3411.8 ± 199.8 | 1497.3 ± 59.6 | 1.01 ± 0.07 | 1.00 ± 0.08 | **2.27** ± 0.17 | 2.28 ± 0.16 | 1.8e-16 / 3.4e-16 | 2.0e-16 / 2.0e-16 |
| VRR_D_F_SAMECENTER | 16231.6 ± 979.9 | 14445.3 ± 647.7 | 6736.2 ± 280.2 | 2519.5 ± 45.9 | 1.12 ± 0.08 | 2.41 ± 0.18 | **6.44** ± 0.41 | 2.67 ± 0.12 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| VRR_F_D_SAMECENTER | 14912.9 ± 488.1 | 14774.4 ± 694.3 | 7301.2 ± 544.2 | 2441.0 ± 15.5 | 1.01 ± 0.06 | 2.04 ± 0.17 | **6.11** ± 0.20 | 2.99 ± 0.22 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| VRR_G_P_SAMECENTER | 9312.4 ± 541.2 | 9654.5 ± 269.5 | 5105.4 ± 535.4 | 1897.9 ± 51.9 | 0.96 ± 0.06 | 1.82 ± 0.22 | **4.91** ± 0.32 | 2.69 ± 0.29 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| VRR_H_S_SAMECENTER | 4409.2 ± 346.2 | 4501.4 ± 220.7 | 4140.3 ± 397.5 | 1587.8 ± 78.5 | 0.98 ± 0.09 | 1.06 ± 0.13 | **2.78** ± 0.26 | 2.61 ± 0.28 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| VRR_P_G_SAMECENTER | 8727.6 ± 706.3 | 9605.2 ± 558.4 | 5122.5 ± 720.2 | 1890.8 ± 49.2 | 0.91 ± 0.09 | 1.70 ± 0.28 | **4.62** ± 0.39 | 2.71 ± 0.39 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| VRR_S_H_SAMECENTER | 4505.9 ± 125.0 | 4484.3 ± 269.3 | 4025.7 ± 514.8 | 1572.1 ± 62.2 | 1.00 ± 0.07 | 1.12 ± 0.15 | **2.87** ± 0.14 | 2.56 ± 0.34 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| VRR_D_G_SAMECENTER | 30438.6 ± 998.1 | 30898.1 ± 903.3 | 12920.8 ± 568.7 | 4279.2 ± 37.2 | 0.99 ± 0.04 | 2.36 ± 0.13 | **7.11** ± 0.24 | 3.02 ± 0.14 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| VRR_F_F_SAMECENTER | 36660.6 ± 1316.6 | 35835.3 ± 1512.5 | 12975.0 ± 881.5 | 4774.1 ± 58.6 | 1.02 ± 0.06 | 2.83 ± 0.22 | **7.68** ± 0.29 | 2.72 ± 0.19 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| VRR_G_D_SAMECENTER | 32300.6 ± 326.9 | 31130.7 ± 382.9 | 13291.1 ± 644.6 | 4269.2 ± 50.4 | 1.04 ± 0.02 | 2.43 ± 0.12 | **7.57** ± 0.12 | 3.11 ± 0.16 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| VRR_H_P_SAMECENTER | 18823.1 ± 2010.3 | 18540.5 ± 1973.6 | 8626.6 ± 144.4 | 3198.2 ± 48.0 | 1.02 ± 0.15 | 2.18 ± 0.24 | **5.89** ± 0.63 | 2.70 ± 0.06 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| VRR_I_S_SAMECENTER | 6757.6 ± 251.5 | 7090.4 ± 352.4 | 5862.4 ± 210.5 | 2342.3 ± 69.6 | 0.95 ± 0.06 | 1.15 ± 0.06 | **2.89** ± 0.14 | 2.50 ± 0.12 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| VRR_P_H_SAMECENTER | 19434.7 ± 78.2 | 19642.7 ± 456.5 | 8217.6 ± 144.1 | 3201.1 ± 88.6 | 0.99 ± 0.02 | 2.37 ± 0.04 | **6.07** ± 0.17 | 2.57 ± 0.08 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| VRR_S_I_SAMECENTER | 7054.7 ± 246.1 | 7045.6 ± 187.9 | 6205.6 ± 393.2 | 2359.4 ± 82.9 | 1.00 ± 0.04 | 1.14 ± 0.08 | **2.99** ± 0.15 | 2.63 ± 0.19 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| VRR_D_H_SAMECENTER | 47536.1 ± 1439.2 | 47702.1 ± 1324.6 | 17877.2 ± 942.9 | 5936.8 ± 248.6 | 1.00 ± 0.04 | 2.66 ± 0.16 | **8.01** ± 0.41 | 3.01 ± 0.20 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| VRR_F_G_SAMECENTER | 60280.3 ± 1694.6 | 61449.8 ± 1187.3 | 17982.4 ± 793.8 | 6741.5 ± 68.3 | 0.98 ± 0.03 | 3.35 ± 0.18 | **8.94** ± 0.27 | 2.67 ± 0.12 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| VRR_G_F_SAMECENTER | 60027.7 ± 1362.3 | 62129.2 ± 1430.3 | 18407.0 ± 996.7 | 6779.7 ± 109.6 | 0.97 ± 0.03 | 3.26 ± 0.19 | **8.85** ± 0.25 | 2.72 ± 0.15 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| VRR_H_D_SAMECENTER | 47615.9 ± 496.7 | 47168.0 ± 2141.7 | 18020.9 ± 1444.8 | 5661.1 ± 261.9 | 1.01 ± 0.05 | 2.64 ± 0.21 | **8.41** ± 0.40 | 3.18 ± 0.29 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| VRR_I_P_SAMECENTER | 31088.0 ± 514.2 | 30933.3 ± 264.9 | 16263.6 ± 662.5 | 3784.0 ± 56.5 | 1.01 ± 0.02 | 1.91 ± 0.08 | **8.22** ± 0.18 | 4.30 ± 0.19 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| VRR_J_S_SAMECENTER | 11378.7 ± 597.4 | 11112.3 ± 185.6 | 8109.5 ± 633.5 | 2775.1 ± 76.9 | 1.02 ± 0.06 | 1.40 ± 0.13 | **4.10** ± 0.24 | 2.92 ± 0.24 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| VRR_P_I_SAMECENTER | 30466.8 ± 571.7 | 29871.3 ± 1046.3 | 15942.5 ± 899.4 | 3903.6 ± 73.2 | 1.02 ± 0.04 | 1.91 ± 0.11 | **7.80** ± 0.21 | 4.08 ± 0.24 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| VRR_S_J_SAMECENTER | 11411.9 ± 700.5 | 11437.1 ± 768.6 | 8344.6 ± 669.6 | 2769.0 ± 72.6 | 1.00 ± 0.09 | 1.37 ± 0.14 | **4.12** ± 0.28 | 3.01 ± 0.25 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| VRR_D_I_SAMECENTER | 69030.3 ± 1176.8 | 69248.5 ± 1189.3 | 26601.3 ± 2296.2 | 7682.4 ± 200.0 | 1.00 ± 0.02 | 2.59 ± 0.23 | **8.99** ± 0.28 | 3.46 ± 0.31 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| VRR_F_H_SAMECENTER | 89726.3 ± 3227.5 | 90643.7 ± 1495.0 | 30644.7 ± 1874.1 | 10282.5 ± 174.7 | 0.99 ± 0.04 | 2.93 ± 0.21 | **8.73** ± 0.35 | 2.98 ± 0.19 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| VRR_G_G_SAMECENTER | 93934.0 ± 1492.1 | 96363.5 ± 1269.0 | 36007.2 ± 1586.0 | 10197.8 ± 408.7 | 0.97 ± 0.02 | 2.61 ± 0.12 | **9.21** ± 0.40 | 3.53 ± 0.21 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| VRR_H_F_SAMECENTER | 88095.0 ± 2623.5 | 88190.6 ± 1449.4 | 30135.9 ± 634.3 | 9567.1 ± 331.5 | 1.00 ± 0.03 | 2.92 ± 0.11 | **9.21** ± 0.42 | 3.15 ± 0.13 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| VRR_I_D_SAMECENTER | 68985.8 ± 1768.2 | 70644.0 ± 1819.5 | 26374.6 ± 2060.0 | 7383.4 ± 198.8 | 0.98 ± 0.04 | 2.62 ± 0.22 | **9.34** ± 0.35 | 3.57 ± 0.30 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| VRR_J_P_SAMECENTER | 44944.8 ± 352.8 | 43821.3 ± 1983.6 | 24597.1 ± 2240.3 | 4664.5 ± 56.6 | 1.03 ± 0.05 | 1.83 ± 0.17 | **9.64** ± 0.14 | 5.27 ± 0.48 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| VRR_K_S_SAMECENTER | 20023.7 ± 658.8 | 22629.2 ± 1646.2 | 13211.9 ± 595.0 | 3344.0 ± 102.8 | 0.88 ± 0.07 | 1.52 ± 0.08 | **5.99** ± 0.27 | 3.95 ± 0.22 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| VRR_P_J_SAMECENTER | 43796.2 ± 1536.6 | 43647.2 ± 823.8 | 24669.9 ± 2331.3 | 4890.6 ± 130.7 | 1.00 ± 0.04 | 1.78 ± 0.18 | **8.96** ± 0.39 | 5.04 ± 0.50 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| VRR_S_K_SAMECENTER | 20707.5 ± 1286.2 | 22735.3 ± 2208.0 | 13171.1 ± 621.6 | 3389.2 ± 99.6 | 0.91 ± 0.10 | 1.57 ± 0.12 | **6.11** ± 0.42 | 3.89 ± 0.22 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| HRR_P_P_SAMECENTER | 1891.6 ± 157.7 | 1929.9 ± 130.9 | 1711.5 ± 127.2 | 783.3 ± 41.8 | 0.98 ± 0.11 | 1.11 ± 0.12 | **2.41** ± 0.24 | 2.19 ± 0.20 | 2.4e-16 / 2.8e-16 | 2.1e-16 / 2.0e-16 |
| HRR_D_P_SAMECENTER | 2768.9 ± 63.4 | 2721.0 ± 84.4 | 2377.4 ± 77.6 | 916.6 ± 84.0 | 1.02 ± 0.04 | 1.16 ± 0.05 | **3.02** ± 0.29 | 2.59 ± 0.25 | 1.8e-16 / 2.4e-16 | 1.9e-16 / 2.9e-16 |
| HRR_P_D_SAMECENTER | 2788.5 ± 131.0 | 2789.0 ± 133.9 | 2459.5 ± 232.1 | 931.6 ± 79.2 | 1.00 ± 0.07 | 1.13 ± 0.12 | **2.99** ± 0.29 | 2.64 ± 0.34 | 1.8e-16 / 2.4e-16 | 1.9e-16 / 2.9e-16 |
| HRR_D_D_SAMECENTER | 3699.0 ± 195.7 | 3777.9 ± 150.5 | 3190.1 ± 79.3 | 1761.9 ± 73.8 | 0.98 ± 0.06 | 1.16 ± 0.07 | **2.10** ± 0.14 | 1.81 ± 0.09 | 1.8e-16 / 3.4e-16 | 2.0e-16 / 2.0e-16 |
| HRR_F_P_SAMECENTER | 3599.6 ± 201.4 | 3661.0 ± 92.0 | 2718.5 ± 71.5 | 1724.2 ± 76.0 | 0.98 ± 0.06 | 1.32 ± 0.08 | **2.09** ± 0.15 | 1.58 ± 0.08 | 1.8e-16 / 3.4e-16 | 2.0e-16 / 2.0e-16 |
| HRR_P_F_SAMECENTER | 3559.8 ± 163.7 | 3643.8 ± 114.7 | 2786.2 ± 138.1 | 1729.3 ± 58.7 | 0.98 ± 0.05 | 1.28 ± 0.09 | **2.06** ± 0.12 | 1.61 ± 0.10 | 1.8e-16 / 3.4e-16 | 2.0e-16 / 2.0e-16 |
| HRR_D_F_SAMECENTER | 5709.0 ± 258.3 | 5689.9 ± 192.1 | 5059.6 ± 389.1 | 2487.1 ± 50.0 | 1.00 ± 0.06 | 1.13 ± 0.10 | **2.30** ± 0.11 | 2.03 ± 0.16 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| HRR_F_D_SAMECENTER | 5489.0 ± 294.8 | 5538.5 ± 202.7 | 4926.4 ± 178.7 | 2376.5 ± 93.4 | 0.99 ± 0.06 | 1.11 ± 0.07 | **2.31** ± 0.15 | 2.07 ± 0.11 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| HRR_G_P_SAMECENTER | 5132.2 ± 258.5 | 5175.0 ± 272.0 | 4547.5 ± 418.8 | 1872.6 ± 52.8 | 0.99 ± 0.07 | 1.13 ± 0.12 | **2.74** ± 0.16 | 2.43 ± 0.23 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| HRR_P_G_SAMECENTER | 5156.1 ± 189.4 | 5154.1 ± 265.3 | 4513.1 ± 376.3 | 1944.7 ± 61.4 | 1.00 ± 0.06 | 1.14 ± 0.10 | **2.65** ± 0.13 | 2.32 ± 0.21 | 2.3e-16 / 2.5e-16 | 2.5e-16 / 2.3e-16 |
| HRR_D_G_SAMECENTER | 9527.0 ± 251.3 | 9277.3 ± 550.2 | 7629.2 ± 274.4 | 4150.4 ± 51.5 | 1.03 ± 0.07 | 1.25 ± 0.06 | **2.30** ± 0.07 | 1.84 ± 0.07 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| HRR_F_F_SAMECENTER | 9838.0 ± 303.0 | 8703.5 ± 323.7 | 8018.4 ± 159.7 | 4723.8 ± 68.7 | 1.13 ± 0.05 | 1.23 ± 0.05 | **2.08** ± 0.07 | 1.70 ± 0.04 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| HRR_G_D_SAMECENTER | 9393.0 ± 515.3 | 9416.1 ± 234.8 | 7891.9 ± 115.0 | 4192.3 ± 89.0 | 1.00 ± 0.06 | 1.19 ± 0.07 | **2.24** ± 0.13 | 1.88 ± 0.05 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| HRR_H_P_SAMECENTER | 8681.5 ± 201.7 | 8287.5 ± 329.1 | 6597.3 ± 122.1 | 3150.1 ± 66.5 | 1.05 ± 0.05 | 1.32 ± 0.04 | **2.76** ± 0.09 | 2.09 ± 0.06 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| HRR_P_H_SAMECENTER | 8597.6 ± 69.0 | 8590.1 ± 346.7 | 6716.0 ± 205.3 | 3147.5 ± 27.8 | 1.00 ± 0.04 | 1.28 ± 0.04 | **2.73** ± 0.03 | 2.13 ± 0.07 | 3.5e-16 / 4.0e-16 | 1.6e-16 / 3.1e-16 |
| HRR_D_H_SAMECENTER | 14775.9 ± 1034.2 | 15583.2 ± 265.7 | 12151.2 ± 340.7 | 5691.8 ± 126.5 | 0.95 ± 0.07 | 1.22 ± 0.09 | **2.60** ± 0.19 | 2.13 ± 0.08 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| HRR_F_G_SAMECENTER | 17368.7 ± 300.7 | 16705.4 ± 505.0 | 13107.1 ± 262.4 | 6802.5 ± 79.4 | 1.04 ± 0.04 | 1.33 ± 0.04 | **2.55** ± 0.05 | 1.93 ± 0.04 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| HRR_G_F_SAMECENTER | 16840.9 ± 215.7 | 15697.5 ± 947.5 | 13026.7 ± 357.5 | 6757.4 ± 72.2 | 1.07 ± 0.07 | 1.29 ± 0.04 | **2.49** ± 0.04 | 1.93 ± 0.06 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| HRR_H_D_SAMECENTER | 15218.1 ± 747.4 | 15997.2 ± 564.4 | 12167.6 ± 271.4 | 5536.8 ± 121.2 | 0.95 ± 0.06 | 1.25 ± 0.07 | **2.75** ± 0.15 | 2.20 ± 0.07 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| HRR_I_P_SAMECENTER | 13104.6 ± 1153.0 | 13353.2 ± 762.6 | 10390.3 ± 286.2 | 3726.8 ± 38.4 | 0.98 ± 0.10 | 1.26 ± 0.12 | **3.52** ± 0.31 | 2.79 ± 0.08 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| HRR_P_I_SAMECENTER | 12752.3 ± 1227.0 | 13149.0 ± 217.1 | 10698.0 ± 576.4 | 3758.9 ± 104.3 | 0.97 ± 0.09 | 1.19 ± 0.13 | **3.39** ± 0.34 | 2.85 ± 0.17 | 2.0e-16 / 3.4e-16 | 1.9e-16 / 4.3e-16 |
| HRR_D_I_SAMECENTER | 26151.5 ± 737.5 | 30202.0 ± 789.3 | 18165.2 ± 821.0 | 7535.1 ± 238.8 | 0.87 ± 0.03 | 1.44 ± 0.08 | **3.47** ± 0.15 | 2.41 ± 0.13 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| HRR_F_H_SAMECENTER | 28071.7 ± 903.3 | 32676.7 ± 1320.4 | 19835.5 ± 675.9 | 9944.6 ± 287.9 | 0.86 ± 0.04 | 1.42 ± 0.07 | **2.82** ± 0.12 | 1.99 ± 0.09 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| HRR_G_G_SAMECENTER | 26195.5 ± 2029.2 | 33215.1 ± 1412.2 | 20142.8 ± 427.9 | 9981.8 ± 295.0 | 0.79 ± 0.07 | 1.30 ± 0.10 | **2.62** ± 0.22 | 2.02 ± 0.07 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| HRR_H_F_SAMECENTER | 28064.4 ± 626.1 | 33065.3 ± 638.8 | 19866.4 ± 959.6 | 9429.4 ± 137.5 | 0.85 ± 0.03 | 1.41 ± 0.08 | **2.98** ± 0.08 | 2.11 ± 0.11 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| HRR_I_D_SAMECENTER | 25845.7 ± 637.2 | 30185.6 ± 1332.2 | 18115.9 ± 751.5 | 7383.3 ± 167.0 | 0.86 ± 0.04 | 1.43 ± 0.07 | **3.50** ± 0.12 | 2.45 ± 0.12 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| HRR_J_P_SAMECENTER | 24383.7 ± 958.3 | 28145.5 ± 478.4 | 15326.6 ± 195.6 | 4744.0 ± 190.3 | 0.87 ± 0.04 | 1.59 ± 0.07 | **5.14** ± 0.29 | 3.23 ± 0.14 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |
| HRR_P_J_SAMECENTER | 23292.2 ± 557.7 | 28647.3 ± 1033.5 | 15186.7 ± 213.7 | 4893.8 ± 282.6 | 0.81 ± 0.04 | 1.53 ± 0.04 | **4.76** ± 0.30 | 3.10 ± 0.18 | 2.1e-16 / 7.0e-16 | 1.6e-16 / 4.4e-16 |

##### GCC 15.2.1, float, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 24.0 ± 2.2 | 23.3 ± 0.9 | 22.7 ± 1.0 | 21.9 ± 1.1 | 1.03 ± 0.10 | 1.06 ± 0.11 | **1.10** ± 0.12 | 1.04 ± 0.07 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_S_P_SAMECENTER | 23.0 ± 1.2 | 23.2 ± 1.4 | 22.5 ± 1.7 | 21.8 ± 1.4 | 0.99 ± 0.08 | 1.02 ± 0.10 | **1.05** ± 0.09 | 1.03 ± 0.10 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_D_S_SAMECENTER | 32.9 ± 2.1 | 32.3 ± 2.3 | 32.8 ± 2.0 | 32.4 ± 2.5 | 1.02 ± 0.10 | 1.01 ± 0.09 | **1.02** ± 0.10 | 1.01 ± 0.10 | 7.1e-08 / 5.2e-08 | 7.1e-08 / 5.2e-08 |
| VRR_P_P_SAMECENTER | 39.6 ± 2.3 | 35.7 ± 2.0 | 34.1 ± 3.2 | 33.4 ± 1.7 | 1.11 ± 0.09 | 1.16 ± 0.13 | **1.19** ± 0.09 | 1.02 ± 0.11 | 7.1e-08 / 5.2e-08 | 7.1e-08 / 5.2e-08 |
| VRR_S_D_SAMECENTER | 33.1 ± 2.5 | 32.9 ± 2.4 | 32.8 ± 2.2 | 32.7 ± 2.6 | 1.01 ± 0.10 | 1.01 ± 0.10 | **1.01** ± 0.11 | 1.00 ± 0.11 | 7.1e-08 / 5.2e-08 | 7.1e-08 / 5.2e-08 |
| VRR_D_P_SAMECENTER | 60.8 ± 5.9 | 56.3 ± 3.0 | 52.8 ± 3.4 | 53.7 ± 4.5 | 1.08 ± 0.12 | 1.15 ± 0.13 | **1.13** ± 0.14 | 0.98 ± 0.10 | 6.7e-08 / 3.2e-08 | 6.7e-08 / 3.2e-08 |
| VRR_F_S_SAMECENTER | 48.2 ± 7.1 | 46.3 ± 7.3 | 46.5 ± 6.1 | 44.4 ± 6.1 | 1.04 ± 0.22 | 1.04 ± 0.20 | **1.09** ± 0.22 | 1.05 ± 0.20 | 6.7e-08 / 3.2e-08 | 6.7e-08 / 3.2e-08 |
| VRR_P_D_SAMECENTER | 61.1 ± 5.0 | 53.9 ± 1.7 | 51.9 ± 1.6 | 53.4 ± 8.1 | 1.13 ± 0.10 | 1.18 ± 0.10 | **1.14** ± 0.20 | 0.97 ± 0.15 | 6.7e-08 / 3.2e-08 | 6.7e-08 / 3.2e-08 |
| VRR_S_F_SAMECENTER | 48.8 ± 5.4 | 43.6 ± 5.7 | 45.3 ± 4.5 | 43.3 ± 5.2 | 1.12 ± 0.19 | 1.08 ± 0.16 | **1.13** ± 0.18 | 1.05 ± 0.16 | 6.7e-08 / 3.2e-08 | 6.7e-08 / 3.2e-08 |
| VRR_D_D_SAMECENTER | 113.4 ± 5.2 | 100.5 ± 4.1 | 103.1 ± 2.7 | 99.3 ± 2.2 | 1.13 ± 0.07 | 1.10 ± 0.06 | **1.14** ± 0.06 | 1.04 ± 0.04 | 7.5e-08 / 9.5e-08 | 7.5e-08 / 9.5e-08 |
| VRR_F_P_SAMECENTER | 94.3 ± 5.7 | 93.8 ± 8.7 | 86.9 ± 3.3 | 88.2 ± 8.2 | 1.00 ± 0.11 | 1.09 ± 0.08 | **1.07** ± 0.12 | 0.98 ± 0.10 | 7.5e-08 / 9.5e-08 | 7.5e-08 / 9.5e-08 |
| VRR_G_S_SAMECENTER | 57.6 ± 4.8 | 57.4 ± 6.1 | 56.4 ± 4.2 | 55.6 ± 4.9 | 1.00 ± 0.13 | 1.02 ± 0.11 | **1.04** ± 0.13 | 1.01 ± 0.12 | 7.5e-08 / 9.5e-08 | 7.5e-08 / 9.5e-08 |
| VRR_P_F_SAMECENTER | 96.5 ± 6.9 | 92.9 ± 5.8 | 88.3 ± 5.0 | 86.9 ± 5.6 | 1.04 ± 0.10 | 1.09 ± 0.10 | **1.11** ± 0.11 | 1.02 ± 0.09 | 7.5e-08 / 9.5e-08 | 7.5e-08 / 9.5e-08 |
| VRR_S_G_SAMECENTER | 60.0 ± 3.7 | 61.2 ± 7.0 | 59.2 ± 5.6 | 58.4 ± 7.1 | 0.98 ± 0.13 | 1.01 ± 0.11 | **1.03** ± 0.14 | 1.01 ± 0.16 | 7.5e-08 / 9.5e-08 | 7.5e-08 / 9.5e-08 |
| VRR_D_F_SAMECENTER | 208.2 ± 2.1 | 199.5 ± 6.1 | 178.8 ± 8.3 | 176.3 ± 9.8 | 1.04 ± 0.03 | 1.16 ± 0.06 | **1.18** ± 0.07 | 1.01 ± 0.07 | 8.9e-08 / 3.9e-08 | 8.9e-08 / 3.9e-08 |
| VRR_F_D_SAMECENTER | 207.1 ± 3.9 | 198.8 ± 5.3 | 172.2 ± 12.8 | 178.8 ± 11.2 | 1.04 ± 0.03 | 1.20 ± 0.09 | **1.16** ± 0.08 | 0.96 ± 0.09 | 8.9e-08 / 3.9e-08 | 8.9e-08 / 3.9e-08 |
| VRR_G_P_SAMECENTER | 146.8 ± 7.3 | 136.0 ± 8.3 | 155.1 ± 19.4 | 152.3 ± 15.3 | 1.08 ± 0.08 | 0.95 ± 0.13 | **0.96** ± 0.11 | 1.02 ± 0.16 | 8.9e-08 / 3.9e-08 | 8.9e-08 / 3.9e-08 |
| VRR_H_S_SAMECENTER | 114.2 ± 11.4 | 101.1 ± 11.8 | 103.5 ± 12.8 | 97.4 ± 8.9 | 1.13 ± 0.17 | 1.10 ± 0.18 | **1.17** ± 0.16 | 1.06 ± 0.16 | 8.9e-08 / 3.9e-08 | 8.9e-08 / 3.9e-08 |
| VRR_P_G_SAMECENTER | 153.4 ± 11.3 | 149.5 ± 14.3 | 181.1 ± 55.0 | 176.0 ± 29.3 | 1.03 ± 0.12 | 0.85 ± 0.26 | **0.87** ± 0.16 | 1.03 ± 0.36 | 8.9e-08 / 3.9e-08 | 8.9e-08 / 3.9e-08 |
| VRR_S_H_SAMECENTER | 116.4 ± 9.9 | 97.9 ± 10.4 | 100.4 ± 10.2 | 98.9 ± 7.2 | 1.19 ± 0.16 | 1.16 ± 0.15 | **1.18** ± 0.13 | 1.02 ± 0.13 | 8.9e-08 / 3.9e-08 | 8.9e-08 / 3.9e-08 |
| VRR_D_G_SAMECENTER | 457.3 ± 9.5 | 415.9 ± 8.3 | 401.1 ± 3.6 | 391.8 ± 6.5 | 1.10 ± 0.03 | 1.14 ± 0.03 | **1.17** ± 0.03 | 1.02 ± 0.02 | 1.3e-07 / 8.9e-08 | 1.3e-07 / 1.2e-07 |
| VRR_F_F_SAMECENTER | 532.4 ± 13.0 | 494.3 ± 6.7 | 462.4 ± 6.3 | 453.0 ± 15.4 | 1.08 ± 0.03 | 1.15 ± 0.03 | **1.18** ± 0.05 | 1.02 ± 0.04 | 1.3e-07 / 8.9e-08 | 1.3e-07 / 1.2e-07 |
| VRR_G_D_SAMECENTER | 451.8 ± 9.1 | 422.9 ± 6.8 | 396.3 ± 5.1 | 391.8 ± 5.0 | 1.07 ± 0.03 | 1.14 ± 0.03 | **1.15** ± 0.03 | 1.01 ± 0.02 | 1.3e-07 / 8.9e-08 | 1.3e-07 / 1.2e-07 |
| VRR_H_P_SAMECENTER | 302.0 ± 4.4 | 292.1 ± 4.2 | 267.0 ± 3.0 | 270.5 ± 2.4 | 1.03 ± 0.02 | 1.13 ± 0.02 | **1.12** ± 0.02 | 0.99 ± 0.01 | 1.3e-07 / 8.9e-08 | 1.3e-07 / 1.2e-07 |
| VRR_I_S_SAMECENTER | 181.5 ± 4.6 | 174.0 ± 0.8 | 174.7 ± 1.9 | 168.1 ± 2.2 | 1.04 ± 0.03 | 1.04 ± 0.03 | **1.08** ± 0.03 | 1.04 ± 0.02 | 1.3e-07 / 8.9e-08 | 1.3e-07 / 1.2e-07 |
| VRR_P_H_SAMECENTER | 312.0 ± 4.2 | 285.2 ± 4.2 | 280.5 ± 10.8 | 274.9 ± 7.2 | 1.09 ± 0.02 | 1.11 ± 0.05 | **1.13** ± 0.03 | 1.02 ± 0.05 | 1.3e-07 / 8.9e-08 | 1.3e-07 / 1.2e-07 |
| VRR_S_I_SAMECENTER | 178.2 ± 2.8 | 172.3 ± 1.3 | 173.0 ± 2.0 | 168.3 ± 1.8 | 1.03 ± 0.02 | 1.03 ± 0.02 | **1.06** ± 0.02 | 1.03 ± 0.02 | 1.3e-07 / 8.9e-08 | 1.3e-07 / 1.2e-07 |
| VRR_D_H_SAMECENTER | 812.7 ± 9.9 | 802.1 ± 10.1 | 782.1 ± 12.1 | 774.1 ± 5.0 | 1.01 ± 0.02 | 1.04 ± 0.02 | **1.05** ± 0.01 | 1.01 ± 0.02 | 7.3e-08 / 1.5e-07 | 9.5e-08 / 1.5e-07 |
| VRR_F_G_SAMECENTER | 972.2 ± 9.3 | 943.3 ± 10.0 | 896.0 ± 10.6 | 884.5 ± 22.2 | 1.03 ± 0.01 | 1.09 ± 0.02 | **1.10** ± 0.03 | 1.01 ± 0.03 | 7.3e-08 / 1.5e-07 | 9.5e-08 / 1.5e-07 |
| VRR_G_F_SAMECENTER | 1033.3 ± 120.3 | 946.8 ± 9.2 | 885.6 ± 15.6 | 876.2 ± 13.3 | 1.09 ± 0.13 | 1.17 ± 0.14 | **1.18** ± 0.14 | 1.01 ± 0.02 | 7.3e-08 / 1.5e-07 | 9.5e-08 / 1.5e-07 |
| VRR_H_D_SAMECENTER | 825.4 ± 10.1 | 790.7 ± 12.3 | 774.7 ± 20.0 | 762.6 ± 16.5 | 1.04 ± 0.02 | 1.07 ± 0.03 | **1.08** ± 0.03 | 1.02 ± 0.03 | 7.3e-08 / 1.5e-07 | 9.5e-08 / 1.5e-07 |
| VRR_I_P_SAMECENTER | 547.5 ± 9.0 | 507.3 ± 8.6 | 477.8 ± 5.1 | 463.7 ± 3.4 | 1.08 ± 0.03 | 1.15 ± 0.02 | **1.18** ± 0.02 | 1.03 ± 0.01 | 7.3e-08 / 1.5e-07 | 9.5e-08 / 1.5e-07 |
| VRR_J_S_SAMECENTER | 431.5 ± 25.1 | 429.6 ± 18.6 | 328.3 ± 21.5 | 307.5 ± 20.2 | 1.00 ± 0.07 | 1.31 ± 0.12 | **1.40** ± 0.12 | 1.07 ± 0.10 | 1.2e-07 / 1.2e-07 | 1.2e-07 / 1.5e-07 |
| VRR_P_I_SAMECENTER | 539.0 ± 5.5 | 521.3 ± 13.9 | 472.1 ± 11.1 | 461.8 ± 9.6 | 1.03 ± 0.03 | 1.14 ± 0.03 | **1.17** ± 0.03 | 1.02 ± 0.03 | 7.3e-08 / 1.5e-07 | 9.5e-08 / 1.5e-07 |
| VRR_S_J_SAMECENTER | 424.8 ± 19.0 | 427.9 ± 17.5 | 326.3 ± 7.6 | 305.5 ± 11.9 | 0.99 ± 0.06 | 1.30 ± 0.07 | **1.39** ± 0.08 | 1.07 ± 0.05 | 1.2e-07 / 1.2e-07 | 1.2e-07 / 1.5e-07 |
| VRR_D_I_SAMECENTER | 1353.3 ± 14.0 | 1299.6 ± 12.1 | 1292.9 ± 3.6 | 1287.5 ± 5.1 | 1.04 ± 0.01 | 1.05 ± 0.01 | **1.05** ± 0.01 | 1.00 ± 0.00 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.2e-07 |
| VRR_F_H_SAMECENTER | 1607.8 ± 9.7 | 1534.5 ± 33.3 | 1672.0 ± 37.5 | 1672.7 ± 29.0 | 1.05 ± 0.02 | 0.96 ± 0.02 | **0.96** ± 0.02 | 1.00 ± 0.03 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.2e-07 |
| VRR_G_G_SAMECENTER | 1685.3 ± 10.0 | 1589.1 ± 23.4 | 1614.5 ± 18.7 | 1616.3 ± 9.5 | 1.06 ± 0.02 | 1.04 ± 0.01 | **1.04** ± 0.01 | 1.00 ± 0.01 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.2e-07 |
| VRR_H_F_SAMECENTER | 1645.4 ± 51.3 | 1502.1 ± 18.5 | 1557.7 ± 21.1 | 1562.4 ± 15.9 | 1.10 ± 0.04 | 1.06 ± 0.04 | **1.05** ± 0.03 | 1.00 ± 0.02 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.2e-07 |
| VRR_I_D_SAMECENTER | 1351.3 ± 18.5 | 1320.3 ± 26.4 | 1299.6 ± 34.5 | 1293.6 ± 25.0 | 1.02 ± 0.02 | 1.04 ± 0.03 | **1.04** ± 0.02 | 1.00 ± 0.03 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.2e-07 |
| VRR_J_P_SAMECENTER | 922.1 ± 10.3 | 904.8 ± 10.5 | 883.8 ± 5.7 | 876.2 ± 9.1 | 1.02 ± 0.02 | 1.04 ± 0.01 | **1.05** ± 0.02 | 1.01 ± 0.01 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.2e-07 |
| VRR_K_S_SAMECENTER | 710.2 ± 19.3 | 703.1 ± 14.2 | 459.3 ± 4.3 | 463.4 ± 8.9 | 1.01 ± 0.03 | 1.55 ± 0.04 | **1.53** ± 0.05 | 0.99 ± 0.02 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 9.0e-08 |
| VRR_P_J_SAMECENTER | 977.4 ± 17.2 | 958.6 ± 28.2 | 912.9 ± 35.2 | 895.3 ± 8.1 | 1.02 ± 0.03 | 1.07 ± 0.05 | **1.09** ± 0.02 | 1.02 ± 0.04 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.2e-07 |
| VRR_S_K_SAMECENTER | 715.4 ± 20.0 | 701.6 ± 12.6 | 460.6 ± 3.4 | 465.6 ± 9.1 | 1.02 ± 0.03 | 1.55 ± 0.04 | **1.54** ± 0.05 | 0.99 ± 0.02 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 9.0e-08 |
| HRR_P_P_SAMECENTER | 52.5 ± 0.8 | 52.5 ± 1.1 | 57.8 ± 0.8 | 48.4 ± 2.2 | 1.00 ± 0.03 | 0.91 ± 0.02 | **1.08** ± 0.05 | 1.19 ± 0.06 | 7.1e-08 / 5.2e-08 | 7.1e-08 / 6.3e-08 |
| HRR_D_P_SAMECENTER | 90.9 ± 3.6 | 85.3 ± 3.3 | 97.6 ± 3.4 | 81.7 ± 2.2 | 1.07 ± 0.06 | 0.93 ± 0.05 | **1.11** ± 0.05 | 1.19 ± 0.05 | 6.7e-08 / 3.2e-08 | 7.6e-08 / 3.9e-08 |
| HRR_P_D_SAMECENTER | 91.1 ± 3.1 | 87.7 ± 2.3 | 98.9 ± 4.7 | 80.4 ± 2.2 | 1.04 ± 0.04 | 0.92 ± 0.05 | **1.13** ± 0.05 | 1.23 ± 0.07 | 6.7e-08 / 3.2e-08 | 7.6e-08 / 3.9e-08 |
| HRR_D_D_SAMECENTER | 155.0 ± 6.6 | 151.2 ± 1.5 | 152.6 ± 3.1 | 122.7 ± 3.4 | 1.03 ± 0.05 | 1.02 ± 0.05 | **1.26** ± 0.06 | 1.24 ± 0.04 | 7.5e-08 / 9.5e-08 | 1.1e-07 / 6.2e-08 |
| HRR_F_P_SAMECENTER | 148.7 ± 12.6 | 136.9 ± 1.9 | 138.1 ± 4.5 | 107.4 ± 3.1 | 1.09 ± 0.09 | 1.08 ± 0.10 | **1.38** ± 0.12 | 1.29 ± 0.06 | 7.5e-08 / 9.5e-08 | 1.1e-07 / 6.2e-08 |
| HRR_P_F_SAMECENTER | 143.5 ± 1.1 | 138.2 ± 3.2 | 139.6 ± 2.5 | 106.5 ± 2.4 | 1.04 ± 0.03 | 1.03 ± 0.02 | **1.35** ± 0.03 | 1.31 ± 0.04 | 7.5e-08 / 9.5e-08 | 1.1e-07 / 6.2e-08 |
| HRR_D_F_SAMECENTER | 311.5 ± 13.4 | 296.1 ± 17.6 | 272.0 ± 2.2 | 214.6 ± 21.1 | 1.05 ± 0.08 | 1.15 ± 0.05 | **1.45** ± 0.16 | 1.27 ± 0.13 | 8.9e-08 / 3.9e-08 | 9.4e-08 / 1.0e-07 |
| HRR_F_D_SAMECENTER | 298.7 ± 5.3 | 290.4 ± 11.5 | 275.6 ± 11.1 | 199.3 ± 6.9 | 1.03 ± 0.04 | 1.08 ± 0.05 | **1.50** ± 0.06 | 1.38 ± 0.07 | 8.9e-08 / 3.9e-08 | 9.4e-08 / 1.0e-07 |
| HRR_G_P_SAMECENTER | 237.3 ± 7.3 | 241.3 ± 6.6 | 227.5 ± 5.2 | 177.3 ± 12.8 | 0.98 ± 0.04 | 1.04 ± 0.04 | **1.34** ± 0.10 | 1.28 ± 0.10 | 8.9e-08 / 3.9e-08 | 9.4e-08 / 1.0e-07 |
| HRR_P_G_SAMECENTER | 236.0 ± 6.3 | 242.9 ± 10.0 | 232.6 ± 4.0 | 198.3 ± 15.9 | 0.97 ± 0.05 | 1.01 ± 0.03 | **1.19** ± 0.10 | 1.17 ± 0.10 | 8.9e-08 / 3.9e-08 | 9.4e-08 / 1.0e-07 |
| HRR_D_G_SAMECENTER | 583.4 ± 23.7 | 594.2 ± 21.2 | 557.0 ± 20.7 | 373.4 ± 2.6 | 0.98 ± 0.05 | 1.05 ± 0.06 | **1.56** ± 0.06 | 1.49 ± 0.06 | 1.3e-07 / 8.9e-08 | 1.0e-07 / 8.9e-08 |
| HRR_F_F_SAMECENTER | 637.2 ± 9.4 | 635.4 ± 6.1 | 627.0 ± 42.1 | 446.3 ± 9.2 | 1.00 ± 0.02 | 1.02 ± 0.07 | **1.43** ± 0.04 | 1.41 ± 0.10 | 1.3e-07 / 8.9e-08 | 1.0e-07 / 8.9e-08 |
| HRR_G_D_SAMECENTER | 594.6 ± 9.8 | 591.2 ± 12.6 | 538.1 ± 8.9 | 382.5 ± 6.7 | 1.01 ± 0.03 | 1.11 ± 0.03 | **1.55** ± 0.04 | 1.41 ± 0.03 | 1.3e-07 / 8.9e-08 | 1.0e-07 / 8.9e-08 |
| HRR_H_P_SAMECENTER | 427.2 ± 5.5 | 420.0 ± 11.2 | 379.9 ± 1.7 | 264.5 ± 12.5 | 1.02 ± 0.03 | 1.12 ± 0.02 | **1.62** ± 0.08 | 1.44 ± 0.07 | 1.3e-07 / 8.9e-08 | 1.0e-07 / 8.9e-08 |
| HRR_P_H_SAMECENTER | 424.1 ± 8.6 | 437.8 ± 16.5 | 386.0 ± 12.3 | 274.1 ± 12.4 | 0.97 ± 0.04 | 1.10 ± 0.04 | **1.55** ± 0.08 | 1.41 ± 0.08 | 1.3e-07 / 8.9e-08 | 1.0e-07 / 8.9e-08 |
| HRR_D_H_SAMECENTER | 1029.4 ± 16.5 | 1034.5 ± 18.9 | 942.2 ± 9.5 | 660.6 ± 20.3 | 1.00 ± 0.02 | 1.09 ± 0.02 | **1.56** ± 0.05 | 1.43 ± 0.05 | 1.2e-07 / 1.2e-07 | 9.2e-08 / 2.2e-07 |
| HRR_F_G_SAMECENTER | 1152.4 ± 20.5 | 1172.1 ± 19.3 | 1343.0 ± 16.9 | 800.0 ± 25.0 | 0.98 ± 0.02 | 0.86 ± 0.02 | **1.44** ± 0.05 | 1.68 ± 0.06 | 1.2e-07 / 1.2e-07 | 9.2e-08 / 2.2e-07 |
| HRR_G_F_SAMECENTER | 1159.4 ± 39.3 | 1175.2 ± 33.9 | 1246.6 ± 16.9 | 817.2 ± 31.4 | 0.99 ± 0.04 | 0.93 ± 0.03 | **1.42** ± 0.07 | 1.53 ± 0.06 | 1.2e-07 / 1.2e-07 | 9.2e-08 / 2.2e-07 |
| HRR_H_D_SAMECENTER | 1029.6 ± 18.4 | 1022.6 ± 23.7 | 930.9 ± 15.5 | 668.4 ± 23.8 | 1.01 ± 0.03 | 1.11 ± 0.03 | **1.54** ± 0.06 | 1.39 ± 0.05 | 1.2e-07 / 1.2e-07 | 9.2e-08 / 2.2e-07 |
| HRR_I_P_SAMECENTER | 818.4 ± 23.3 | 832.6 ± 20.3 | 662.8 ± 81.5 | 419.4 ± 18.8 | 0.98 ± 0.04 | 1.23 ± 0.16 | **1.95** ± 0.10 | 1.58 ± 0.21 | 1.2e-07 / 1.2e-07 | 9.2e-08 / 2.2e-07 |
| HRR_P_I_SAMECENTER | 826.4 ± 16.2 | 819.7 ± 18.0 | 653.9 ± 39.3 | 423.1 ± 2.8 | 1.01 ± 0.03 | 1.26 ± 0.08 | **1.95** ± 0.04 | 1.55 ± 0.09 | 1.2e-07 / 1.2e-07 | 9.2e-08 / 2.2e-07 |
| HRR_D_I_SAMECENTER | 1552.1 ± 15.4 | 1456.6 ± 10.0 | 1368.8 ± 19.0 | 1010.8 ± 18.5 | 1.07 ± 0.01 | 1.13 ± 0.02 | **1.54** ± 0.03 | 1.35 ± 0.03 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.8e-07 |
| HRR_F_H_SAMECENTER | 2634.1 ± 139.8 | 2502.0 ± 187.7 | 1679.4 ± 135.6 | 1316.3 ± 40.7 | 1.05 ± 0.10 | 1.57 ± 0.15 | **2.00** ± 0.12 | 1.28 ± 0.11 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.8e-07 |
| HRR_G_G_SAMECENTER | 2665.9 ± 17.7 | 2440.2 ± 36.1 | 1716.7 ± 125.5 | 1378.4 ± 37.5 | 1.09 ± 0.02 | 1.55 ± 0.11 | **1.93** ± 0.05 | 1.25 ± 0.10 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.8e-07 |
| HRR_H_F_SAMECENTER | 2503.7 ± 165.8 | 2193.6 ± 43.7 | 1540.6 ± 32.7 | 1291.1 ± 38.9 | 1.14 ± 0.08 | 1.63 ± 0.11 | **1.94** ± 0.14 | 1.19 ± 0.04 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.8e-07 |
| HRR_I_D_SAMECENTER | 1562.7 ± 20.9 | 1483.5 ± 11.3 | 1365.0 ± 31.6 | 1016.3 ± 23.7 | 1.05 ± 0.02 | 1.14 ± 0.03 | **1.54** ± 0.04 | 1.34 ± 0.04 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.8e-07 |
| HRR_J_P_SAMECENTER | 1200.6 ± 12.9 | 1176.7 ± 8.3 | 989.6 ± 17.7 | 816.6 ± 21.4 | 1.02 ± 0.01 | 1.21 ± 0.03 | **1.47** ± 0.04 | 1.21 ± 0.04 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.8e-07 |
| HRR_P_J_SAMECENTER | 1205.7 ± 14.3 | 1170.3 ± 36.2 | 1010.8 ± 36.8 | 823.5 ± 14.9 | 1.03 ± 0.03 | 1.19 ± 0.05 | **1.46** ± 0.03 | 1.23 ± 0.05 | 7.7e-08 / 2.2e-07 | 9.5e-08 / 2.8e-07 |

##### GCC 15.2.1, float, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 47.6 ± 1.0 | 49.5 ± 1.9 | 47.7 ± 0.7 | 37.3 ± 0.6 | 0.96 ± 0.04 | 1.00 ± 0.03 | **1.27** ± 0.03 | 1.28 ± 0.03 | 3.9e-08 / 3.8e-08 | 6.1e-08 / 7.5e-08 |
| VRR_S_P_SAMECENTER | 47.5 ± 0.9 | 47.8 ± 1.1 | 47.7 ± 1.3 | 37.5 ± 0.4 | 0.99 ± 0.03 | 1.00 ± 0.03 | **1.27** ± 0.03 | 1.27 ± 0.04 | 3.9e-08 / 3.8e-08 | 6.1e-08 / 7.5e-08 |
| VRR_D_S_SAMECENTER | 72.3 ± 7.7 | 71.6 ± 7.4 | 71.4 ± 6.8 | 63.3 ± 4.0 | 1.01 ± 0.15 | 1.01 ± 0.14 | **1.14** ± 0.14 | 1.13 ± 0.13 | 9.2e-08 / 6.9e-08 | 8.6e-08 / 1.2e-07 |
| VRR_P_P_SAMECENTER | 83.5 ± 5.7 | 77.9 ± 5.9 | 79.3 ± 4.8 | 69.9 ± 5.9 | 1.07 ± 0.11 | 1.05 ± 0.10 | **1.19** ± 0.13 | 1.13 ± 0.12 | 9.2e-08 / 6.9e-08 | 8.6e-08 / 1.2e-07 |
| VRR_S_D_SAMECENTER | 72.9 ± 6.1 | 72.7 ± 6.0 | 76.2 ± 11.8 | 64.4 ± 3.0 | 1.00 ± 0.12 | 0.96 ± 0.17 | **1.13** ± 0.11 | 1.18 ± 0.19 | 9.2e-08 / 6.9e-08 | 8.6e-08 / 1.2e-07 |
| VRR_D_P_SAMECENTER | 137.4 ± 7.6 | 145.3 ± 9.6 | 145.9 ± 10.3 | 90.7 ± 4.3 | 0.95 ± 0.08 | 0.94 ± 0.08 | **1.52** ± 0.11 | 1.61 ± 0.14 | 5.5e-08 / 1.1e-07 | 9.7e-08 / 8.5e-08 |
| VRR_F_S_SAMECENTER | 109.8 ± 2.1 | 108.1 ± 7.1 | 108.3 ± 5.5 | 94.8 ± 12.0 | 1.02 ± 0.07 | 1.01 ± 0.05 | **1.16** ± 0.15 | 1.14 ± 0.16 | 5.5e-08 / 1.1e-07 | 9.7e-08 / 8.5e-08 |
| VRR_P_D_SAMECENTER | 133.9 ± 6.8 | 140.9 ± 8.3 | 139.7 ± 9.2 | 87.8 ± 3.2 | 0.95 ± 0.07 | 0.96 ± 0.08 | **1.52** ± 0.09 | 1.59 ± 0.12 | 5.5e-08 / 1.1e-07 | 9.7e-08 / 8.5e-08 |
| VRR_S_F_SAMECENTER | 107.4 ± 4.9 | 105.4 ± 7.8 | 107.2 ± 5.9 | 88.2 ± 1.9 | 1.02 ± 0.09 | 1.00 ± 0.07 | **1.22** ± 0.06 | 1.22 ± 0.07 | 5.5e-08 / 1.1e-07 | 9.7e-08 / 8.5e-08 |
| VRR_D_D_SAMECENTER | 266.2 ± 24.1 | 264.5 ± 22.3 | 256.7 ± 12.7 | 161.5 ± 3.7 | 1.01 ± 0.12 | 1.04 ± 0.11 | **1.65** ± 0.15 | 1.59 ± 0.09 | 7.1e-08 / 1.5e-07 | 1.5e-07 / 1.4e-07 |
| VRR_F_P_SAMECENTER | 221.7 ± 14.4 | 228.4 ± 18.1 | 224.4 ± 13.9 | 144.1 ± 3.0 | 0.97 ± 0.10 | 0.99 ± 0.09 | **1.54** ± 0.11 | 1.56 ± 0.10 | 7.1e-08 / 1.5e-07 | 1.5e-07 / 1.4e-07 |
| VRR_G_S_SAMECENTER | 151.6 ± 11.5 | 141.2 ± 3.1 | 134.1 ± 5.0 | 115.5 ± 3.4 | 1.07 ± 0.09 | 1.13 ± 0.10 | **1.31** ± 0.11 | 1.16 ± 0.06 | 7.1e-08 / 1.5e-07 | 1.5e-07 / 1.4e-07 |
| VRR_P_F_SAMECENTER | 242.4 ± 22.8 | 238.5 ± 18.3 | 232.0 ± 17.1 | 145.1 ± 3.3 | 1.02 ± 0.12 | 1.04 ± 0.13 | **1.67** ± 0.16 | 1.60 ± 0.12 | 7.1e-08 / 1.5e-07 | 1.5e-07 / 1.4e-07 |
| VRR_S_G_SAMECENTER | 153.8 ± 11.5 | 143.9 ± 12.7 | 134.4 ± 5.4 | 120.4 ± 4.7 | 1.07 ± 0.12 | 1.14 ± 0.10 | **1.28** ± 0.11 | 1.12 ± 0.06 | 7.1e-08 / 1.5e-07 | 1.5e-07 / 1.4e-07 |
| VRR_D_F_SAMECENTER | 536.9 ± 24.1 | 529.1 ± 18.2 | 563.8 ± 30.7 | 252.5 ± 34.8 | 1.01 ± 0.06 | 0.95 ± 0.07 | **2.13** ± 0.31 | 2.23 ± 0.33 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| VRR_F_D_SAMECENTER | 528.7 ± 27.6 | 526.6 ± 25.4 | 562.2 ± 34.9 | 234.1 ± 3.4 | 1.00 ± 0.07 | 0.94 ± 0.08 | **2.26** ± 0.12 | 2.40 ± 0.15 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| VRR_G_P_SAMECENTER | 383.9 ± 22.3 | 396.8 ± 35.1 | 413.8 ± 27.6 | 209.1 ± 11.9 | 0.97 ± 0.10 | 0.93 ± 0.08 | **1.84** ± 0.15 | 1.98 ± 0.17 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| VRR_H_S_SAMECENTER | 234.7 ± 18.0 | 223.3 ± 16.9 | 223.2 ± 13.3 | 143.0 ± 3.6 | 1.05 ± 0.11 | 1.05 ± 0.10 | **1.64** ± 0.13 | 1.56 ± 0.10 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| VRR_P_G_SAMECENTER | 377.5 ± 37.2 | 370.4 ± 32.7 | 398.4 ± 45.1 | 212.9 ± 20.1 | 1.02 ± 0.13 | 0.95 ± 0.14 | **1.77** ± 0.24 | 1.87 ± 0.28 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| VRR_S_H_SAMECENTER | 236.4 ± 14.7 | 221.3 ± 10.3 | 220.5 ± 8.9 | 142.1 ± 1.7 | 1.07 ± 0.08 | 1.07 ± 0.08 | **1.66** ± 0.11 | 1.55 ± 0.07 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| VRR_D_G_SAMECENTER | 970.1 ± 32.3 | 999.2 ± 45.3 | 950.2 ± 31.8 | 462.0 ± 6.3 | 0.97 ± 0.05 | 1.02 ± 0.05 | **2.10** ± 0.08 | 2.06 ± 0.07 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| VRR_F_F_SAMECENTER | 1111.6 ± 40.0 | 1141.9 ± 49.7 | 1092.5 ± 66.9 | 528.6 ± 8.8 | 0.97 ± 0.05 | 1.02 ± 0.07 | **2.10** ± 0.08 | 2.07 ± 0.13 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| VRR_G_D_SAMECENTER | 967.4 ± 25.4 | 998.9 ± 23.6 | 949.6 ± 22.5 | 455.6 ± 7.3 | 0.97 ± 0.03 | 1.02 ± 0.04 | **2.12** ± 0.07 | 2.08 ± 0.06 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| VRR_H_P_SAMECENTER | 687.2 ± 9.4 | 705.2 ± 12.2 | 643.8 ± 10.1 | 326.9 ± 3.8 | 0.97 ± 0.02 | 1.07 ± 0.02 | **2.10** ± 0.04 | 1.97 ± 0.04 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| VRR_I_S_SAMECENTER | 383.1 ± 12.5 | 400.5 ± 11.8 | 379.9 ± 12.7 | 251.0 ± 7.2 | 0.96 ± 0.04 | 1.01 ± 0.05 | **1.53** ± 0.07 | 1.51 ± 0.07 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| VRR_P_H_SAMECENTER | 720.0 ± 23.9 | 725.0 ± 6.9 | 680.1 ± 40.1 | 332.2 ± 2.5 | 0.99 ± 0.03 | 1.06 ± 0.07 | **2.17** ± 0.07 | 2.05 ± 0.12 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| VRR_S_I_SAMECENTER | 379.5 ± 7.2 | 392.3 ± 7.0 | 374.0 ± 4.0 | 253.0 ± 8.1 | 0.97 ± 0.03 | 1.01 ± 0.02 | **1.50** ± 0.06 | 1.48 ± 0.05 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| VRR_D_H_SAMECENTER | 1714.8 ± 38.5 | 1722.5 ± 35.1 | 1702.8 ± 40.5 | 729.9 ± 16.8 | 1.00 ± 0.03 | 1.01 ± 0.03 | **2.35** ± 0.08 | 2.33 ± 0.08 | 9.1e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| VRR_F_G_SAMECENTER | 1991.2 ± 45.6 | 2057.7 ± 176.7 | 1961.7 ± 59.8 | 871.3 ± 21.3 | 0.97 ± 0.09 | 1.02 ± 0.04 | **2.29** ± 0.08 | 2.25 ± 0.09 | 9.1e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| VRR_G_F_SAMECENTER | 2026.3 ± 162.3 | 1935.4 ± 31.8 | 1955.2 ± 141.6 | 878.7 ± 15.2 | 1.05 ± 0.09 | 1.04 ± 0.11 | **2.31** ± 0.19 | 2.23 ± 0.17 | 9.1e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| VRR_H_D_SAMECENTER | 1706.6 ± 42.6 | 1727.6 ± 53.5 | 1711.8 ± 48.3 | 754.5 ± 32.7 | 0.99 ± 0.04 | 1.00 ± 0.04 | **2.26** ± 0.11 | 2.27 ± 0.12 | 9.1e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| VRR_I_P_SAMECENTER | 1167.8 ± 38.9 | 1182.0 ± 37.7 | 1164.5 ± 23.1 | 499.1 ± 13.2 | 0.99 ± 0.05 | 1.00 ± 0.04 | **2.34** ± 0.10 | 2.33 ± 0.08 | 9.1e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| VRR_J_S_SAMECENTER | 842.4 ± 62.4 | 853.1 ± 60.0 | 709.8 ± 74.2 | 441.4 ± 9.2 | 0.99 ± 0.10 | 1.19 ± 0.15 | **1.91** ± 0.15 | 1.61 ± 0.17 | 9.8e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| VRR_P_I_SAMECENTER | 1216.9 ± 28.2 | 1250.1 ± 38.8 | 1166.3 ± 67.5 | 505.1 ± 21.8 | 0.97 ± 0.04 | 1.04 ± 0.07 | **2.41** ± 0.12 | 2.31 ± 0.17 | 9.1e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| VRR_S_J_SAMECENTER | 821.0 ± 21.5 | 833.8 ± 21.2 | 672.2 ± 10.2 | 438.5 ± 12.6 | 0.98 ± 0.04 | 1.22 ± 0.04 | **1.87** ± 0.07 | 1.53 ± 0.05 | 9.8e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| VRR_D_I_SAMECENTER | 2772.2 ± 26.9 | 2775.8 ± 49.3 | 2670.3 ± 70.3 | 1127.4 ± 79.9 | 1.00 ± 0.02 | 1.04 ± 0.03 | **2.46** ± 0.18 | 2.37 ± 0.18 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| VRR_F_H_SAMECENTER | 3364.0 ± 271.1 | 3162.1 ± 31.6 | 3337.1 ± 17.5 | 1380.0 ± 22.2 | 1.06 ± 0.09 | 1.01 ± 0.08 | **2.44** ± 0.20 | 2.42 ± 0.04 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| VRR_G_G_SAMECENTER | 3300.8 ± 26.6 | 3281.0 ± 33.0 | 3233.2 ± 26.9 | 1455.4 ± 41.8 | 1.01 ± 0.01 | 1.02 ± 0.01 | **2.27** ± 0.07 | 2.22 ± 0.07 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| VRR_H_F_SAMECENTER | 3173.9 ± 55.6 | 3129.0 ± 42.3 | 3104.0 ± 43.1 | 1363.8 ± 13.2 | 1.01 ± 0.02 | 1.02 ± 0.02 | **2.33** ± 0.05 | 2.28 ± 0.04 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| VRR_I_D_SAMECENTER | 2721.5 ± 45.4 | 2760.5 ± 45.9 | 2643.4 ± 28.1 | 1087.3 ± 21.4 | 0.99 ± 0.02 | 1.03 ± 0.02 | **2.50** ± 0.06 | 2.43 ± 0.05 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| VRR_J_P_SAMECENTER | 2045.6 ± 91.7 | 2058.7 ± 80.2 | 1936.4 ± 20.7 | 845.6 ± 18.1 | 0.99 ± 0.06 | 1.06 ± 0.05 | **2.42** ± 0.12 | 2.29 ± 0.05 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| VRR_K_S_SAMECENTER | 1402.9 ± 21.8 | 1432.5 ± 19.5 | 976.1 ± 8.1 | 622.0 ± 7.3 | 0.98 ± 0.02 | 1.44 ± 0.03 | **2.26** ± 0.04 | 1.57 ± 0.02 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| VRR_P_J_SAMECENTER | 2201.7 ± 224.1 | 2189.8 ± 126.9 | 2018.4 ± 108.5 | 875.3 ± 32.0 | 1.01 ± 0.12 | 1.09 ± 0.13 | **2.52** ± 0.27 | 2.31 ± 0.15 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| VRR_S_K_SAMECENTER | 1430.9 ± 42.2 | 1480.7 ± 71.6 | 995.2 ± 36.6 | 619.3 ± 16.1 | 0.97 ± 0.05 | 1.44 ± 0.07 | **2.31** ± 0.09 | 1.61 ± 0.07 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| HRR_P_P_SAMECENTER | 93.2 ± 5.0 | 91.9 ± 4.7 | 108.7 ± 7.2 | 69.5 ± 3.8 | 1.01 ± 0.08 | 0.86 ± 0.07 | **1.34** ± 0.10 | 1.56 ± 0.13 | 9.2e-08 / 6.9e-08 | 8.6e-08 / 1.2e-07 |
| HRR_D_P_SAMECENTER | 152.8 ± 6.9 | 149.0 ± 7.7 | 141.1 ± 4.8 | 88.5 ± 5.0 | 1.03 ± 0.07 | 1.08 ± 0.06 | **1.73** ± 0.13 | 1.59 ± 0.11 | 5.5e-08 / 1.1e-07 | 9.7e-08 / 8.5e-08 |
| HRR_P_D_SAMECENTER | 150.0 ± 7.7 | 146.8 ± 9.7 | 136.8 ± 5.9 | 88.1 ± 3.1 | 1.02 ± 0.09 | 1.10 ± 0.07 | **1.70** ± 0.11 | 1.55 ± 0.09 | 5.5e-08 / 1.1e-07 | 9.7e-08 / 8.5e-08 |
| HRR_D_D_SAMECENTER | 235.7 ± 9.0 | 225.3 ± 5.0 | 221.6 ± 3.3 | 158.3 ± 9.4 | 1.05 ± 0.05 | 1.06 ± 0.04 | **1.49** ± 0.10 | 1.40 ± 0.09 | 7.1e-08 / 1.5e-07 | 1.5e-07 / 1.4e-07 |
| HRR_F_P_SAMECENTER | 222.7 ± 7.9 | 213.4 ± 4.2 | 208.7 ± 3.8 | 138.5 ± 2.1 | 1.04 ± 0.04 | 1.07 ± 0.04 | **1.61** ± 0.06 | 1.51 ± 0.04 | 7.1e-08 / 1.5e-07 | 1.5e-07 / 1.4e-07 |
| HRR_P_F_SAMECENTER | 225.8 ± 6.9 | 216.9 ± 7.7 | 213.0 ± 7.7 | 143.4 ± 7.7 | 1.04 ± 0.05 | 1.06 ± 0.05 | **1.58** ± 0.10 | 1.49 ± 0.10 | 7.1e-08 / 1.5e-07 | 1.5e-07 / 1.4e-07 |
| HRR_D_F_SAMECENTER | 440.7 ± 21.5 | 429.5 ± 18.1 | 384.0 ± 10.1 | 250.1 ± 25.4 | 1.03 ± 0.07 | 1.15 ± 0.06 | **1.76** ± 0.20 | 1.54 ± 0.16 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| HRR_F_D_SAMECENTER | 436.8 ± 15.7 | 436.7 ± 30.0 | 383.4 ± 5.5 | 235.2 ± 8.5 | 1.00 ± 0.08 | 1.14 ± 0.04 | **1.86** ± 0.09 | 1.63 ± 0.06 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| HRR_G_P_SAMECENTER | 362.1 ± 10.9 | 364.4 ± 9.4 | 335.1 ± 8.3 | 223.2 ± 26.6 | 0.99 ± 0.04 | 1.08 ± 0.04 | **1.62** ± 0.20 | 1.50 ± 0.18 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| HRR_P_G_SAMECENTER | 372.3 ± 13.0 | 374.9 ± 14.0 | 334.9 ± 9.4 | 232.4 ± 16.2 | 0.99 ± 0.05 | 1.11 ± 0.05 | **1.60** ± 0.12 | 1.44 ± 0.11 | 1.2e-07 / 1.5e-07 | 1.1e-07 / 1.2e-07 |
| HRR_D_G_SAMECENTER | 797.0 ± 14.8 | 800.9 ± 30.4 | 750.3 ± 10.1 | 458.2 ± 6.8 | 1.00 ± 0.04 | 1.06 ± 0.02 | **1.74** ± 0.04 | 1.64 ± 0.03 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| HRR_F_F_SAMECENTER | 873.3 ± 23.5 | 857.7 ± 17.4 | 833.8 ± 39.6 | 527.9 ± 5.9 | 1.02 ± 0.03 | 1.05 ± 0.06 | **1.65** ± 0.05 | 1.58 ± 0.08 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| HRR_G_D_SAMECENTER | 810.4 ± 8.4 | 798.9 ± 9.9 | 749.6 ± 11.2 | 453.4 ± 7.8 | 1.01 ± 0.02 | 1.08 ± 0.02 | **1.79** ± 0.04 | 1.65 ± 0.04 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| HRR_H_P_SAMECENTER | 658.1 ± 23.9 | 655.5 ± 30.4 | 577.9 ± 7.2 | 325.2 ± 4.3 | 1.00 ± 0.06 | 1.14 ± 0.04 | **2.02** ± 0.08 | 1.78 ± 0.03 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| HRR_P_H_SAMECENTER | 617.6 ± 13.8 | 626.6 ± 20.5 | 582.1 ± 11.4 | 340.6 ± 22.5 | 0.99 ± 0.04 | 1.06 ± 0.03 | **1.81** ± 0.13 | 1.71 ± 0.12 | 8.3e-08 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| HRR_D_H_SAMECENTER | 1421.2 ± 20.3 | 1443.8 ± 28.2 | 1250.7 ± 7.5 | 732.1 ± 12.8 | 0.98 ± 0.02 | 1.14 ± 0.02 | **1.94** ± 0.04 | 1.71 ± 0.03 | 9.8e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| HRR_F_G_SAMECENTER | 1546.6 ± 15.5 | 1580.2 ± 36.3 | 1649.5 ± 16.9 | 865.3 ± 28.6 | 0.98 ± 0.02 | 0.94 ± 0.01 | **1.79** ± 0.06 | 1.91 ± 0.07 | 9.8e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| HRR_G_F_SAMECENTER | 1565.3 ± 44.8 | 1575.8 ± 37.1 | 1571.0 ± 32.9 | 876.8 ± 25.3 | 0.99 ± 0.04 | 1.00 ± 0.04 | **1.79** ± 0.07 | 1.79 ± 0.06 | 9.8e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| HRR_H_D_SAMECENTER | 1421.1 ± 30.3 | 1423.3 ± 30.2 | 1238.5 ± 17.0 | 743.0 ± 27.9 | 1.00 ± 0.03 | 1.15 ± 0.03 | **1.91** ± 0.08 | 1.67 ± 0.07 | 9.8e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| HRR_I_P_SAMECENTER | 1218.8 ± 39.2 | 1228.7 ± 37.0 | 966.6 ± 28.1 | 494.3 ± 15.0 | 0.99 ± 0.04 | 1.26 ± 0.05 | **2.47** ± 0.11 | 1.96 ± 0.08 | 9.8e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| HRR_P_I_SAMECENTER | 1217.9 ± 17.7 | 1237.6 ± 27.3 | 964.2 ± 20.8 | 505.5 ± 14.0 | 0.98 ± 0.03 | 1.26 ± 0.03 | **2.41** ± 0.08 | 1.91 ± 0.07 | 9.8e-08 / 1.8e-07 | 1.3e-07 / 2.1e-07 |
| HRR_D_I_SAMECENTER | 2235.8 ± 45.7 | 2222.3 ± 34.3 | 1840.0 ± 20.0 | 1079.4 ± 21.6 | 1.01 ± 0.03 | 1.22 ± 0.03 | **2.07** ± 0.06 | 1.70 ± 0.04 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| HRR_F_H_SAMECENTER | 3274.3 ± 116.1 | 3231.6 ± 186.3 | 2175.3 ± 114.4 | 1398.0 ± 29.4 | 1.01 ± 0.07 | 1.51 ± 0.10 | **2.34** ± 0.10 | 1.56 ± 0.09 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| HRR_G_G_SAMECENTER | 3310.0 ± 33.3 | 3192.0 ± 28.4 | 2208.5 ± 124.8 | 1457.6 ± 45.7 | 1.04 ± 0.01 | 1.50 ± 0.09 | **2.27** ± 0.07 | 1.52 ± 0.10 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| HRR_H_F_SAMECENTER | 3177.4 ± 152.1 | 2956.8 ± 27.1 | 2008.4 ± 17.3 | 1366.6 ± 21.2 | 1.07 ± 0.05 | 1.58 ± 0.08 | **2.33** ± 0.12 | 1.47 ± 0.03 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| HRR_I_D_SAMECENTER | 2256.6 ± 71.8 | 2251.4 ± 60.3 | 1836.3 ± 26.0 | 1094.0 ± 29.5 | 1.00 ± 0.04 | 1.23 ± 0.04 | **2.06** ± 0.09 | 1.68 ± 0.05 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| HRR_J_P_SAMECENTER | 1886.5 ± 13.6 | 1934.6 ± 40.7 | 1476.6 ± 15.9 | 857.2 ± 24.4 | 0.98 ± 0.02 | 1.28 ± 0.02 | **2.20** ± 0.06 | 1.72 ± 0.05 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |
| HRR_P_J_SAMECENTER | 1907.1 ± 14.7 | 1917.5 ± 14.8 | 1502.9 ± 70.5 | 856.2 ± 4.9 | 0.99 ± 0.01 | 1.27 ± 0.06 | **2.23** ± 0.02 | 1.76 ± 0.08 | 1.5e-07 / 2.8e-07 | 1.3e-07 / 3.4e-07 |

##### GCC 15.2.1, float, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 334.2 ± 13.4 | 336.7 ± 22.5 | 337.0 ± 12.3 | 107.4 ± 10.2 | 0.99 ± 0.08 | 0.99 ± 0.05 | **3.11** ± 0.32 | 3.14 ± 0.32 | 7.9e-08 / 1.0e-07 | 1.1e-07 / 8.7e-08 |
| VRR_S_P_SAMECENTER | 335.7 ± 17.3 | 340.8 ± 25.3 | 327.0 ± 9.8 | 104.6 ± 12.7 | 0.99 ± 0.09 | 1.03 ± 0.06 | **3.21** ± 0.42 | 3.13 ± 0.39 | 7.9e-08 / 1.0e-07 | 1.1e-07 / 8.7e-08 |
| VRR_D_S_SAMECENTER | 603.2 ± 21.3 | 591.5 ± 28.9 | 642.3 ± 67.5 | 291.1 ± 26.3 | 1.02 ± 0.06 | 0.94 ± 0.10 | **2.07** ± 0.20 | 2.21 ± 0.31 | 1.9e-07 / 1.7e-07 | 1.1e-07 / 1.1e-07 |
| VRR_P_P_SAMECENTER | 715.7 ± 95.7 | 734.4 ± 59.1 | 787.5 ± 129.3 | 330.3 ± 38.0 | 0.97 ± 0.15 | 0.91 ± 0.19 | **2.17** ± 0.38 | 2.38 ± 0.48 | 1.9e-07 / 1.7e-07 | 1.1e-07 / 1.1e-07 |
| VRR_S_D_SAMECENTER | 613.2 ± 56.9 | 621.5 ± 55.4 | 654.6 ± 20.7 | 296.7 ± 47.4 | 0.99 ± 0.13 | 0.94 ± 0.09 | **2.07** ± 0.38 | 2.21 ± 0.36 | 1.9e-07 / 1.7e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_P_SAMECENTER | 1212.7 ± 123.6 | 1369.3 ± 188.0 | 1527.9 ± 122.4 | 412.4 ± 10.4 | 0.89 ± 0.15 | 0.79 ± 0.10 | **2.94** ± 0.31 | 3.70 ± 0.31 | 1.0e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| VRR_F_S_SAMECENTER | 1095.5 ± 85.5 | 1115.7 ± 86.4 | 1171.0 ± 92.0 | 391.8 ± 18.8 | 0.98 ± 0.11 | 0.94 ± 0.10 | **2.80** ± 0.26 | 2.99 ± 0.28 | 1.0e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| VRR_P_D_SAMECENTER | 1123.1 ± 36.5 | 1150.6 ± 61.4 | 1484.0 ± 78.4 | 414.8 ± 15.6 | 0.98 ± 0.06 | 0.76 ± 0.05 | **2.71** ± 0.13 | 3.58 ± 0.23 | 1.0e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| VRR_S_F_SAMECENTER | 1105.0 ± 132.4 | 1119.0 ± 87.2 | 1198.0 ± 34.7 | 391.2 ± 18.3 | 0.99 ± 0.14 | 0.92 ± 0.11 | **2.82** ± 0.36 | 3.06 ± 0.17 | 1.0e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_D_SAMECENTER | 1839.1 ± 217.2 | 2089.6 ± 196.5 | 2109.3 ± 135.8 | 687.0 ± 27.6 | 0.88 ± 0.13 | 0.87 ± 0.12 | **2.68** ± 0.33 | 3.07 ± 0.23 | 1.3e-07 / 2.2e-07 | 1.6e-07 / 1.6e-07 |
| VRR_F_P_SAMECENTER | 1672.5 ± 370.1 | 1667.3 ± 164.8 | 1871.2 ± 217.6 | 683.0 ± 20.7 | 1.00 ± 0.24 | 0.89 ± 0.22 | **2.45** ± 0.55 | 2.74 ± 0.33 | 1.3e-07 / 2.2e-07 | 1.6e-07 / 1.6e-07 |
| VRR_G_S_SAMECENTER | 1554.1 ± 242.0 | 1468.6 ± 134.8 | 1621.4 ± 161.9 | 570.9 ± 48.6 | 1.06 ± 0.19 | 0.96 ± 0.18 | **2.72** ± 0.48 | 2.84 ± 0.37 | 1.3e-07 / 2.2e-07 | 1.6e-07 / 1.6e-07 |
| VRR_P_F_SAMECENTER | 1665.5 ± 190.7 | 1636.6 ± 201.0 | 2009.6 ± 159.9 | 679.6 ± 18.1 | 1.02 ± 0.17 | 0.83 ± 0.12 | **2.45** ± 0.29 | 2.96 ± 0.25 | 1.3e-07 / 2.2e-07 | 1.6e-07 / 1.6e-07 |
| VRR_S_G_SAMECENTER | 1476.0 ± 197.2 | 1441.2 ± 148.5 | 1606.5 ± 44.9 | 570.0 ± 26.3 | 1.02 ± 0.17 | 0.92 ± 0.13 | **2.59** ± 0.37 | 2.82 ± 0.15 | 1.3e-07 / 2.2e-07 | 1.6e-07 / 1.6e-07 |
| VRR_D_F_SAMECENTER | 4087.0 ± 190.1 | 3753.9 ± 68.7 | 3419.8 ± 447.4 | 873.3 ± 28.1 | 1.09 ± 0.05 | 1.20 ± 0.17 | **4.68** ± 0.26 | 3.92 ± 0.53 | 8.2e-08 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| VRR_F_D_SAMECENTER | 4085.5 ± 349.3 | 3776.8 ± 254.7 | 3117.1 ± 253.6 | 880.9 ± 24.1 | 1.08 ± 0.12 | 1.31 ± 0.15 | **4.64** ± 0.42 | 3.54 ± 0.30 | 8.2e-08 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| VRR_G_P_SAMECENTER | 2515.6 ± 241.3 | 2738.7 ± 87.0 | 2355.7 ± 210.3 | 738.2 ± 12.8 | 0.92 ± 0.09 | 1.07 ± 0.14 | **3.41** ± 0.33 | 3.19 ± 0.29 | 8.2e-08 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| VRR_H_S_SAMECENTER | 1911.5 ± 247.7 | 2000.8 ± 208.4 | 2071.4 ± 294.5 | 644.2 ± 21.6 | 0.96 ± 0.16 | 0.92 ± 0.18 | **2.97** ± 0.40 | 3.22 ± 0.47 | 1.2e-07 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| VRR_P_G_SAMECENTER | 2622.6 ± 361.6 | 2503.8 ± 243.2 | 2296.1 ± 289.6 | 747.8 ± 60.7 | 1.05 ± 0.18 | 1.14 ± 0.21 | **3.51** ± 0.56 | 3.07 ± 0.46 | 8.2e-08 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| VRR_S_H_SAMECENTER | 1893.9 ± 337.7 | 1926.8 ± 179.8 | 1912.1 ± 294.6 | 650.9 ± 26.4 | 0.98 ± 0.20 | 0.99 ± 0.23 | **2.91** ± 0.53 | 2.94 ± 0.47 | 1.2e-07 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| VRR_D_G_SAMECENTER | 9688.9 ± 710.6 | 9499.6 ± 391.8 | 6926.7 ± 356.3 | 1571.1 ± 31.3 | 1.02 ± 0.09 | 1.40 ± 0.13 | **6.17** ± 0.47 | 4.41 ± 0.24 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| VRR_F_F_SAMECENTER | 9596.1 ± 670.2 | 10642.5 ± 469.3 | 7063.1 ± 542.9 | 1631.4 ± 34.3 | 0.90 ± 0.07 | 1.36 ± 0.14 | **5.88** ± 0.43 | 4.33 ± 0.35 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| VRR_G_D_SAMECENTER | 8907.2 ± 697.2 | 9545.4 ± 700.1 | 6976.4 ± 132.0 | 1563.5 ± 36.3 | 0.93 ± 0.10 | 1.28 ± 0.10 | **5.70** ± 0.47 | 4.46 ± 0.13 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| VRR_H_P_SAMECENTER | 5539.9 ± 489.4 | 5463.4 ± 468.4 | 3770.9 ± 189.4 | 1362.6 ± 62.4 | 1.01 ± 0.12 | 1.47 ± 0.15 | **4.07** ± 0.40 | 2.77 ± 0.19 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| VRR_I_S_SAMECENTER | 2320.5 ± 207.1 | 2682.4 ± 377.3 | 2157.3 ± 185.3 | 1120.3 ± 46.0 | 0.87 ± 0.14 | 1.08 ± 0.13 | **2.07** ± 0.20 | 1.93 ± 0.18 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| VRR_P_H_SAMECENTER | 5437.5 ± 326.1 | 5392.1 ± 245.1 | 3789.7 ± 125.6 | 1410.4 ± 17.9 | 1.01 ± 0.08 | 1.43 ± 0.10 | **3.86** ± 0.24 | 2.69 ± 0.10 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| VRR_S_I_SAMECENTER | 2306.1 ± 113.1 | 2597.3 ± 246.7 | 2160.9 ± 136.8 | 1125.5 ± 36.9 | 0.89 ± 0.09 | 1.07 ± 0.09 | **2.05** ± 0.12 | 1.92 ± 0.14 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| VRR_D_H_SAMECENTER | 14832.5 ± 557.0 | 14922.6 ± 679.1 | 9072.4 ± 459.2 | 1910.0 ± 37.0 | 0.99 ± 0.06 | 1.63 ± 0.10 | **7.77** ± 0.33 | 4.75 ± 0.26 | 1.1e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| VRR_F_G_SAMECENTER | 16297.4 ± 168.4 | 16095.7 ± 625.9 | 8146.2 ± 335.8 | 1979.6 ± 37.1 | 1.01 ± 0.04 | 2.00 ± 0.09 | **8.23** ± 0.18 | 4.11 ± 0.19 | 1.1e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| VRR_G_F_SAMECENTER | 16723.4 ± 435.1 | 16318.3 ± 242.9 | 8452.4 ± 355.3 | 1989.5 ± 31.4 | 1.02 ± 0.03 | 1.98 ± 0.10 | **8.41** ± 0.26 | 4.25 ± 0.19 | 1.1e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| VRR_H_D_SAMECENTER | 14783.0 ± 666.4 | 14834.5 ± 737.6 | 9378.9 ± 275.6 | 1956.6 ± 47.5 | 1.00 ± 0.07 | 1.58 ± 0.08 | **7.56** ± 0.39 | 4.79 ± 0.18 | 1.1e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| VRR_I_P_SAMECENTER | 10517.2 ± 414.9 | 10241.6 ± 576.4 | 8101.4 ± 484.2 | 1652.9 ± 37.6 | 1.03 ± 0.07 | 1.30 ± 0.09 | **6.36** ± 0.29 | 4.90 ± 0.31 | 1.1e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| VRR_J_S_SAMECENTER | 4734.9 ± 459.4 | 4569.1 ± 111.1 | 3844.4 ± 170.2 | 1314.1 ± 24.5 | 1.04 ± 0.10 | 1.23 ± 0.13 | **3.60** ± 0.36 | 2.93 ± 0.14 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| VRR_P_I_SAMECENTER | 10919.3 ± 857.4 | 11678.7 ± 794.6 | 8143.5 ± 269.4 | 1680.3 ± 19.5 | 0.93 ± 0.10 | 1.34 ± 0.11 | **6.50** ± 0.52 | 4.85 ± 0.17 | 1.1e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| VRR_S_J_SAMECENTER | 4711.2 ± 401.2 | 4512.9 ± 473.4 | 3806.6 ± 159.1 | 1320.7 ± 36.7 | 1.04 ± 0.14 | 1.24 ± 0.12 | **3.57** ± 0.32 | 2.88 ± 0.14 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| VRR_D_I_SAMECENTER | 21185.1 ± 185.9 | 21146.8 ± 313.1 | 11814.4 ± 754.4 | 2167.5 ± 77.2 | 1.00 ± 0.02 | 1.79 ± 0.12 | **9.77** ± 0.36 | 5.45 ± 0.40 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| VRR_F_H_SAMECENTER | 23277.6 ± 516.8 | 23049.1 ± 519.4 | 13020.5 ± 542.4 | 2475.9 ± 70.8 | 1.01 ± 0.03 | 1.79 ± 0.08 | **9.40** ± 0.34 | 5.26 ± 0.27 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| VRR_G_G_SAMECENTER | 23994.3 ± 335.1 | 24645.9 ± 162.2 | 13464.6 ± 1204.6 | 2553.6 ± 60.5 | 0.97 ± 0.02 | 1.78 ± 0.16 | **9.40** ± 0.26 | 5.27 ± 0.49 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| VRR_H_F_SAMECENTER | 23223.0 ± 419.4 | 23217.0 ± 426.2 | 13686.9 ± 928.3 | 2406.3 ± 69.5 | 1.00 ± 0.03 | 1.70 ± 0.12 | **9.65** ± 0.33 | 5.69 ± 0.42 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| VRR_I_D_SAMECENTER | 21048.6 ± 188.6 | 20856.9 ± 261.8 | 11959.5 ± 733.7 | 2167.6 ± 31.6 | 1.01 ± 0.02 | 1.76 ± 0.11 | **9.71** ± 0.17 | 5.52 ± 0.35 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| VRR_J_P_SAMECENTER | 16628.8 ± 551.9 | 17190.4 ± 533.1 | 11920.3 ± 486.3 | 1927.5 ± 32.7 | 0.97 ± 0.04 | 1.39 ± 0.07 | **8.63** ± 0.32 | 6.18 ± 0.27 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| VRR_K_S_SAMECENTER | 7913.4 ± 260.6 | 9037.5 ± 491.0 | 5900.6 ± 137.2 | 1606.8 ± 41.6 | 0.88 ± 0.06 | 1.34 ± 0.05 | **4.92** ± 0.21 | 3.67 ± 0.13 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| VRR_P_J_SAMECENTER | 17615.4 ± 400.2 | 17760.7 ± 637.4 | 11773.9 ± 299.7 | 1934.4 ± 32.9 | 0.99 ± 0.04 | 1.50 ± 0.05 | **9.11** ± 0.26 | 6.09 ± 0.19 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| VRR_S_K_SAMECENTER | 8088.9 ± 397.2 | 9003.0 ± 419.0 | 6058.9 ± 227.1 | 1614.6 ± 38.9 | 0.90 ± 0.06 | 1.34 ± 0.08 | **5.01** ± 0.27 | 3.75 ± 0.17 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| HRR_P_P_SAMECENTER | 654.4 ± 25.3 | 651.0 ± 33.8 | 719.0 ± 39.9 | 334.0 ± 35.3 | 1.01 ± 0.07 | 0.91 ± 0.06 | **1.96** ± 0.22 | 2.15 ± 0.26 | 1.9e-07 / 1.7e-07 | 1.1e-07 / 1.1e-07 |
| HRR_D_P_SAMECENTER | 1148.6 ± 102.6 | 1135.5 ± 73.3 | 1040.3 ± 61.5 | 411.2 ± 17.4 | 1.01 ± 0.11 | 1.10 ± 0.12 | **2.79** ± 0.28 | 2.53 ± 0.18 | 1.0e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| HRR_P_D_SAMECENTER | 1180.8 ± 61.5 | 1185.2 ± 138.9 | 1025.9 ± 66.5 | 408.7 ± 24.8 | 1.00 ± 0.13 | 1.15 ± 0.10 | **2.89** ± 0.23 | 2.51 ± 0.22 | 1.0e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| HRR_D_D_SAMECENTER | 1642.8 ± 207.2 | 1531.9 ± 183.8 | 1507.9 ± 92.7 | 680.2 ± 29.4 | 1.07 ± 0.19 | 1.09 ± 0.15 | **2.42** ± 0.32 | 2.22 ± 0.17 | 1.3e-07 / 2.2e-07 | 1.6e-07 / 1.6e-07 |
| HRR_F_P_SAMECENTER | 1604.7 ± 157.7 | 1606.0 ± 113.3 | 1597.4 ± 88.7 | 684.6 ± 16.5 | 1.00 ± 0.12 | 1.00 ± 0.11 | **2.34** ± 0.24 | 2.33 ± 0.14 | 1.3e-07 / 2.2e-07 | 1.6e-07 / 1.6e-07 |
| HRR_P_F_SAMECENTER | 1519.0 ± 208.7 | 1464.1 ± 185.5 | 1511.2 ± 120.2 | 663.3 ± 25.7 | 1.04 ± 0.19 | 1.01 ± 0.16 | **2.29** ± 0.33 | 2.28 ± 0.20 | 1.3e-07 / 2.2e-07 | 1.6e-07 / 1.6e-07 |
| HRR_D_F_SAMECENTER | 2524.2 ± 186.0 | 2485.5 ± 250.0 | 2424.4 ± 204.4 | 850.9 ± 30.9 | 1.02 ± 0.13 | 1.04 ± 0.12 | **2.97** ± 0.24 | 2.85 ± 0.26 | 1.2e-07 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| HRR_F_D_SAMECENTER | 2309.3 ± 176.1 | 2451.9 ± 220.0 | 2500.7 ± 342.6 | 873.7 ± 47.8 | 0.94 ± 0.11 | 0.92 ± 0.14 | **2.64** ± 0.25 | 2.86 ± 0.42 | 1.2e-07 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| HRR_G_P_SAMECENTER | 2246.1 ± 239.2 | 2273.2 ± 158.3 | 2285.9 ± 152.3 | 757.9 ± 9.2 | 0.99 ± 0.13 | 0.98 ± 0.12 | **2.96** ± 0.32 | 3.02 ± 0.20 | 1.2e-07 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| HRR_P_G_SAMECENTER | 2181.6 ± 220.0 | 2257.5 ± 120.5 | 2313.0 ± 231.2 | 769.1 ± 45.2 | 0.97 ± 0.11 | 0.94 ± 0.13 | **2.84** ± 0.33 | 3.01 ± 0.35 | 1.2e-07 / 1.9e-07 | 1.1e-07 / 1.5e-07 |
| HRR_D_G_SAMECENTER | 3452.4 ± 236.5 | 3566.0 ± 194.4 | 3409.1 ± 100.7 | 1546.5 ± 14.1 | 0.97 ± 0.08 | 1.01 ± 0.08 | **2.23** ± 0.15 | 2.20 ± 0.07 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| HRR_F_F_SAMECENTER | 3410.9 ± 149.1 | 3424.9 ± 146.1 | 3345.9 ± 186.2 | 1589.6 ± 97.5 | 1.00 ± 0.06 | 1.02 ± 0.07 | **2.15** ± 0.16 | 2.10 ± 0.17 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| HRR_G_D_SAMECENTER | 3363.0 ± 189.0 | 3556.0 ± 192.0 | 3417.0 ± 275.5 | 1510.5 ± 52.8 | 0.95 ± 0.07 | 0.98 ± 0.10 | **2.23** ± 0.15 | 2.26 ± 0.20 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| HRR_H_P_SAMECENTER | 3367.1 ± 201.9 | 3368.7 ± 305.8 | 3193.5 ± 85.8 | 1365.3 ± 31.3 | 1.00 ± 0.11 | 1.05 ± 0.07 | **2.47** ± 0.16 | 2.34 ± 0.08 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| HRR_P_H_SAMECENTER | 3299.7 ± 252.2 | 3319.4 ± 236.3 | 3147.3 ± 117.5 | 1312.8 ± 38.2 | 0.99 ± 0.10 | 1.05 ± 0.09 | **2.51** ± 0.21 | 2.40 ± 0.11 | 1.1e-07 / 2.7e-07 | 9.5e-08 / 2.0e-07 |
| HRR_D_H_SAMECENTER | 5406.6 ± 404.6 | 6066.4 ± 377.5 | 4814.2 ± 145.4 | 1913.9 ± 23.4 | 0.89 ± 0.09 | 1.12 ± 0.09 | **2.82** ± 0.21 | 2.52 ± 0.08 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| HRR_F_G_SAMECENTER | 5634.0 ± 394.4 | 5932.9 ± 263.4 | 5345.6 ± 232.1 | 1975.5 ± 11.0 | 0.95 ± 0.08 | 1.05 ± 0.09 | **2.85** ± 0.20 | 2.71 ± 0.12 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| HRR_G_F_SAMECENTER | 5667.1 ± 424.1 | 5995.3 ± 289.2 | 5205.5 ± 48.6 | 1995.6 ± 23.0 | 0.95 ± 0.08 | 1.09 ± 0.08 | **2.84** ± 0.22 | 2.61 ± 0.04 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| HRR_H_D_SAMECENTER | 5323.5 ± 186.9 | 5430.5 ± 247.2 | 4905.3 ± 184.5 | 1942.2 ± 68.6 | 0.98 ± 0.06 | 1.09 ± 0.06 | **2.74** ± 0.14 | 2.53 ± 0.13 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| HRR_I_P_SAMECENTER | 5226.2 ± 318.6 | 5274.3 ± 169.4 | 4620.4 ± 168.0 | 1640.1 ± 70.2 | 0.99 ± 0.07 | 1.13 ± 0.08 | **3.19** ± 0.24 | 2.82 ± 0.16 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| HRR_P_I_SAMECENTER | 5219.0 ± 292.4 | 5549.0 ± 249.9 | 4569.4 ± 286.6 | 1628.5 ± 22.7 | 0.94 ± 0.07 | 1.14 ± 0.10 | **3.20** ± 0.19 | 2.81 ± 0.18 | 1.2e-07 / 2.6e-07 | 1.2e-07 / 2.6e-07 |
| HRR_D_I_SAMECENTER | 9156.4 ± 190.9 | 10343.7 ± 202.6 | 7091.2 ± 303.0 | 2187.4 ± 51.7 | 0.89 ± 0.03 | 1.29 ± 0.06 | **4.19** ± 0.13 | 3.24 ± 0.16 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| HRR_F_H_SAMECENTER | 9786.3 ± 162.9 | 11370.7 ± 372.5 | 7350.2 ± 305.2 | 2473.3 ± 21.7 | 0.86 ± 0.03 | 1.33 ± 0.06 | **3.96** ± 0.07 | 2.97 ± 0.13 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| HRR_G_G_SAMECENTER | 10142.5 ± 267.3 | 11390.4 ± 276.2 | 7227.6 ± 172.8 | 2481.7 ± 63.0 | 0.89 ± 0.03 | 1.40 ± 0.05 | **4.09** ± 0.15 | 2.91 ± 0.10 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| HRR_H_F_SAMECENTER | 10024.2 ± 229.5 | 11261.2 ± 347.2 | 7036.3 ± 134.7 | 2444.4 ± 28.7 | 0.89 ± 0.03 | 1.42 ± 0.04 | **4.10** ± 0.11 | 2.88 ± 0.06 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| HRR_I_D_SAMECENTER | 9463.6 ± 504.5 | 10901.8 ± 345.7 | 7086.2 ± 126.4 | 2194.1 ± 78.0 | 0.87 ± 0.05 | 1.34 ± 0.08 | **4.31** ± 0.28 | 3.23 ± 0.13 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| HRR_J_P_SAMECENTER | 8913.5 ± 272.9 | 9777.6 ± 311.5 | 6561.9 ± 141.5 | 1923.5 ± 67.5 | 0.91 ± 0.04 | 1.36 ± 0.05 | **4.63** ± 0.22 | 3.41 ± 0.14 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |
| HRR_P_J_SAMECENTER | 9087.6 ± 452.1 | 10069.9 ± 399.4 | 6956.6 ± 637.4 | 1929.2 ± 73.1 | 0.90 ± 0.06 | 1.31 ± 0.14 | **4.71** ± 0.29 | 3.61 ± 0.36 | 2.3e-07 / 4.7e-07 | 1.3e-07 / 2.9e-07 |

#### clang 22.1.8

##### clang 22.1.8, double, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 44.1 ± 3.5 | 43.6 ± 3.7 | 45.5 ± 0.7 | 45.6 ± 2.4 | 1.01 ± 0.12 | 0.97 ± 0.08 | **0.97** ± 0.09 | 1.00 ± 0.06 | 5.9e-17 / 5.4e-17 | 5.9e-17 / 5.4e-17 |
| VRR_S_P_SAMECENTER | 44.9 ± 4.1 | 43.9 ± 3.1 | 43.8 ± 3.3 | 42.6 ± 3.1 | 1.02 ± 0.12 | 1.03 ± 0.12 | **1.05** ± 0.12 | 1.03 ± 0.11 | 5.9e-17 / 5.4e-17 | 5.9e-17 / 5.4e-17 |
| VRR_D_S_SAMECENTER | 66.6 ± 5.9 | 70.4 ± 6.7 | 64.4 ± 7.0 | 64.1 ± 7.8 | 0.95 ± 0.12 | 1.03 ± 0.15 | **1.04** ± 0.16 | 1.00 ± 0.16 | 9.5e-17 / 8.9e-17 | 9.5e-17 / 8.9e-17 |
| VRR_P_P_SAMECENTER | 75.9 ± 5.6 | 75.9 ± 4.2 | 77.9 ± 4.5 | 75.4 ± 4.3 | 1.00 ± 0.09 | 0.97 ± 0.09 | **1.01** ± 0.09 | 1.03 ± 0.08 | 9.5e-17 / 8.9e-17 | 9.5e-17 / 8.9e-17 |
| VRR_S_D_SAMECENTER | 65.3 ± 7.5 | 71.8 ± 5.6 | 66.3 ± 5.8 | 65.0 ± 5.5 | 0.91 ± 0.13 | 0.98 ± 0.14 | **1.00** ± 0.14 | 1.02 ± 0.12 | 9.5e-17 / 8.9e-17 | 9.5e-17 / 8.9e-17 |
| VRR_D_P_SAMECENTER | 104.9 ± 11.1 | 101.5 ± 7.0 | 101.2 ± 9.0 | 102.6 ± 11.0 | 1.03 ± 0.13 | 1.04 ± 0.14 | **1.02** ± 0.15 | 0.99 ± 0.14 | 1.1e-16 / 6.7e-17 | 1.1e-16 / 6.7e-17 |
| VRR_F_S_SAMECENTER | 124.9 ± 10.6 | 126.5 ± 9.3 | 130.3 ± 18.4 | 114.5 ± 7.6 | 0.99 ± 0.11 | 0.96 ± 0.16 | **1.09** ± 0.12 | 1.14 ± 0.18 | 1.1e-16 / 6.7e-17 | 1.1e-16 / 6.7e-17 |
| VRR_P_D_SAMECENTER | 104.4 ± 10.9 | 110.0 ± 19.7 | 105.2 ± 9.3 | 112.7 ± 5.1 | 0.95 ± 0.20 | 0.99 ± 0.14 | **0.93** ± 0.11 | 0.93 ± 0.09 | 1.1e-16 / 6.7e-17 | 1.1e-16 / 6.7e-17 |
| VRR_S_F_SAMECENTER | 131.6 ± 23.1 | 123.2 ± 4.6 | 124.9 ± 13.7 | 112.9 ± 11.9 | 1.07 ± 0.19 | 1.05 ± 0.22 | **1.17** ± 0.24 | 1.11 ± 0.17 | 1.1e-16 / 6.7e-17 | 1.1e-16 / 6.7e-17 |
| VRR_D_D_SAMECENTER | 212.2 ± 8.0 | 210.9 ± 7.1 | 218.4 ± 7.5 | 209.3 ± 8.7 | 1.01 ± 0.05 | 0.97 ± 0.05 | **1.01** ± 0.06 | 1.04 ± 0.06 | 2.1e-16 / 2.3e-16 | 2.1e-16 / 2.3e-16 |
| VRR_F_P_SAMECENTER | 172.6 ± 11.0 | 176.2 ± 21.2 | 171.1 ± 15.5 | 168.0 ± 15.3 | 0.98 ± 0.13 | 1.01 ± 0.11 | **1.03** ± 0.11 | 1.02 ± 0.13 | 2.1e-16 / 2.3e-16 | 2.1e-16 / 2.3e-16 |
| VRR_G_S_SAMECENTER | 113.3 ± 14.0 | 109.3 ± 10.1 | 103.9 ± 13.6 | 107.1 ± 10.3 | 1.04 ± 0.16 | 1.09 ± 0.20 | **1.06** ± 0.17 | 0.97 ± 0.16 | 2.1e-16 / 2.3e-16 | 2.1e-16 / 2.3e-16 |
| VRR_P_F_SAMECENTER | 177.2 ± 11.5 | 186.1 ± 50.1 | 186.4 ± 54.0 | 173.9 ± 15.9 | 0.95 ± 0.26 | 0.95 ± 0.28 | **1.02** ± 0.11 | 1.07 ± 0.33 | 2.1e-16 / 2.3e-16 | 2.1e-16 / 2.3e-16 |
| VRR_S_G_SAMECENTER | 116.1 ± 13.2 | 123.2 ± 20.4 | 116.7 ± 14.1 | 108.3 ± 10.7 | 0.94 ± 0.19 | 0.99 ± 0.16 | **1.07** ± 0.16 | 1.08 ± 0.17 | 2.1e-16 / 2.3e-16 | 2.1e-16 / 2.3e-16 |
| VRR_D_F_SAMECENTER | 1003.2 ± 39.1 | 1000.1 ± 17.2 | 957.7 ± 19.2 | 955.5 ± 24.3 | 1.00 ± 0.04 | 1.05 ± 0.05 | **1.05** ± 0.05 | 1.00 ± 0.03 | 3.1e-16 / 1.4e-16 | 3.1e-16 / 1.4e-16 |
| VRR_F_D_SAMECENTER | 986.3 ± 24.6 | 1005.0 ± 59.3 | 959.2 ± 20.4 | 945.7 ± 36.2 | 0.98 ± 0.06 | 1.03 ± 0.03 | **1.04** ± 0.05 | 1.01 ± 0.04 | 3.1e-16 / 1.4e-16 | 3.1e-16 / 1.4e-16 |
| VRR_G_P_SAMECENTER | 390.2 ± 16.9 | 376.0 ± 6.4 | 370.5 ± 18.2 | 378.8 ± 15.9 | 1.04 ± 0.05 | 1.05 ± 0.07 | **1.03** ± 0.06 | 0.98 ± 0.06 | 3.1e-16 / 1.4e-16 | 3.1e-16 / 1.4e-16 |
| VRR_H_S_SAMECENTER | 208.1 ± 35.1 | 189.7 ± 20.9 | 190.2 ± 24.7 | 174.8 ± 15.7 | 1.10 ± 0.22 | 1.09 ± 0.23 | **1.19** ± 0.23 | 1.09 ± 0.17 | 3.1e-16 / 1.4e-16 | 3.1e-16 / 1.4e-16 |
| VRR_P_G_SAMECENTER | 399.2 ± 10.4 | 383.0 ± 3.2 | 381.0 ± 29.2 | 378.5 ± 27.1 | 1.04 ± 0.03 | 1.05 ± 0.08 | **1.05** ± 0.08 | 1.01 ± 0.11 | 3.1e-16 / 1.4e-16 | 3.1e-16 / 1.4e-16 |
| VRR_S_H_SAMECENTER | 209.4 ± 30.0 | 184.7 ± 7.8 | 187.1 ± 13.5 | 174.9 ± 12.0 | 1.13 ± 0.17 | 1.12 ± 0.18 | **1.20** ± 0.19 | 1.07 ± 0.11 | 3.1e-16 / 1.4e-16 | 3.1e-16 / 1.4e-16 |
| VRR_D_G_SAMECENTER | 2266.4 ± 109.2 | 2158.1 ± 63.2 | 2290.1 ± 54.0 | 2278.5 ± 41.5 | 1.05 ± 0.06 | 0.99 ± 0.05 | **0.99** ± 0.05 | 1.01 ± 0.03 | 2.6e-16 / 4.2e-16 | 2.6e-16 / 4.2e-16 |
| VRR_F_F_SAMECENTER | 2752.4 ± 181.9 | 2717.2 ± 106.2 | 2812.5 ± 35.4 | 2782.9 ± 34.7 | 1.01 ± 0.08 | 0.98 ± 0.07 | **0.99** ± 0.07 | 1.01 ± 0.02 | 2.6e-16 / 4.2e-16 | 2.6e-16 / 4.2e-16 |
| VRR_G_D_SAMECENTER | 2334.5 ± 239.8 | 2218.7 ± 225.1 | 2302.8 ± 22.1 | 2264.1 ± 20.6 | 1.05 ± 0.15 | 1.01 ± 0.10 | **1.03** ± 0.11 | 1.02 ± 0.01 | 2.6e-16 / 4.2e-16 | 2.6e-16 / 4.2e-16 |
| VRR_H_P_SAMECENTER | 1328.7 ± 150.8 | 1300.4 ± 159.5 | 1139.1 ± 19.9 | 1124.3 ± 19.5 | 1.02 ± 0.17 | 1.17 ± 0.13 | **1.18** ± 0.14 | 1.01 ± 0.02 | 2.6e-16 / 4.2e-16 | 2.6e-16 / 4.2e-16 |
| VRR_I_S_SAMECENTER | 384.0 ± 38.6 | 412.7 ± 15.2 | 404.5 ± 24.3 | 393.9 ± 50.6 | 0.93 ± 0.10 | 0.95 ± 0.11 | **0.97** ± 0.16 | 1.03 ± 0.15 | 2.6e-16 / 4.2e-16 | 2.6e-16 / 4.2e-16 |
| VRR_P_H_SAMECENTER | 1302.5 ± 186.3 | 1285.3 ± 107.6 | 1170.0 ± 23.8 | 1131.5 ± 24.0 | 1.01 ± 0.17 | 1.11 ± 0.16 | **1.15** ± 0.17 | 1.03 ± 0.03 | 2.6e-16 / 4.2e-16 | 2.6e-16 / 4.2e-16 |
| VRR_S_I_SAMECENTER | 395.5 ± 59.4 | 404.1 ± 100.0 | 396.6 ± 29.7 | 400.2 ± 77.3 | 0.98 ± 0.28 | 1.00 ± 0.17 | **0.99** ± 0.24 | 0.99 ± 0.21 | 2.6e-16 / 4.2e-16 | 2.6e-16 / 4.2e-16 |
| VRR_D_H_SAMECENTER | 4349.1 ± 104.8 | 4308.7 ± 126.2 | 4154.7 ± 92.2 | 4108.2 ± 147.5 | 1.01 ± 0.04 | 1.05 ± 0.03 | **1.06** ± 0.05 | 1.01 ± 0.04 | 1.8e-16 / 3.6e-16 | 2.2e-16 / 2.1e-16 |
| VRR_F_G_SAMECENTER | 5474.9 ± 148.0 | 5179.2 ± 310.3 | 4885.4 ± 254.7 | 5025.6 ± 237.2 | 1.06 ± 0.07 | 1.12 ± 0.07 | **1.09** ± 0.06 | 0.97 ± 0.07 | 1.8e-16 / 3.6e-16 | 2.2e-16 / 2.1e-16 |
| VRR_G_F_SAMECENTER | 5450.9 ± 139.3 | 5201.3 ± 27.1 | 4712.3 ± 230.2 | 4852.2 ± 315.7 | 1.05 ± 0.03 | 1.16 ± 0.06 | **1.12** ± 0.08 | 0.97 ± 0.08 | 1.8e-16 / 3.6e-16 | 2.2e-16 / 2.1e-16 |
| VRR_H_D_SAMECENTER | 4455.1 ± 337.5 | 4242.1 ± 57.6 | 3775.3 ± 315.0 | 3644.3 ± 267.2 | 1.05 ± 0.08 | 1.18 ± 0.13 | **1.22** ± 0.13 | 1.04 ± 0.12 | 1.8e-16 / 3.6e-16 | 2.2e-16 / 2.1e-16 |
| VRR_I_P_SAMECENTER | 2501.6 ± 123.7 | 2558.1 ± 200.5 | 1835.5 ± 248.7 | 1782.4 ± 137.9 | 0.98 ± 0.09 | 1.36 ± 0.20 | **1.40** ± 0.13 | 1.03 ± 0.16 | 1.8e-16 / 3.6e-16 | 2.2e-16 / 2.1e-16 |
| VRR_J_S_SAMECENTER | 856.0 ± 180.6 | 815.7 ± 105.7 | 708.5 ± 163.0 | 615.6 ± 95.2 | 1.05 ± 0.26 | 1.21 ± 0.38 | **1.39** ± 0.36 | 1.15 ± 0.32 | 1.9e-16 / 5.0e-16 | 1.9e-16 / 2.1e-16 |
| VRR_P_I_SAMECENTER | 2532.0 ± 281.6 | 2478.6 ± 56.9 | 1954.4 ± 98.0 | 2049.7 ± 201.4 | 1.02 ± 0.12 | 1.30 ± 0.16 | **1.24** ± 0.18 | 0.95 ± 0.11 | 1.8e-16 / 3.6e-16 | 2.2e-16 / 2.1e-16 |
| VRR_S_J_SAMECENTER | 792.8 ± 139.6 | 761.7 ± 118.5 | 646.2 ± 161.9 | 592.5 ± 102.6 | 1.04 ± 0.24 | 1.23 ± 0.38 | **1.34** ± 0.33 | 1.09 ± 0.33 | 1.9e-16 / 5.0e-16 | 1.9e-16 / 2.1e-16 |
| VRR_D_I_SAMECENTER | 6952.5 ± 421.8 | 6750.0 ± 378.1 | 6635.0 ± 320.8 | 6684.9 ± 373.3 | 1.03 ± 0.09 | 1.05 ± 0.08 | **1.04** ± 0.09 | 0.99 ± 0.07 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 3.6e-16 |
| VRR_F_H_SAMECENTER | 8624.5 ± 490.7 | 8365.4 ± 129.7 | 9679.3 ± 351.7 | 9508.6 ± 236.3 | 1.03 ± 0.06 | 0.89 ± 0.06 | **0.91** ± 0.06 | 1.02 ± 0.04 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 3.6e-16 |
| VRR_G_G_SAMECENTER | 9383.6 ± 287.2 | 9178.6 ± 308.9 | 9147.2 ± 377.2 | 8988.7 ± 118.8 | 1.02 ± 0.05 | 1.03 ± 0.05 | **1.04** ± 0.03 | 1.02 ± 0.04 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 3.6e-16 |
| VRR_H_F_SAMECENTER | 8701.8 ± 383.6 | 8507.7 ± 334.4 | 8268.4 ± 433.6 | 8022.0 ± 372.7 | 1.02 ± 0.06 | 1.05 ± 0.07 | **1.08** ± 0.07 | 1.03 ± 0.07 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 3.6e-16 |
| VRR_I_D_SAMECENTER | 6733.5 ± 287.1 | 6805.6 ± 253.2 | 6344.3 ± 302.6 | 6401.5 ± 157.7 | 0.99 ± 0.06 | 1.06 ± 0.07 | **1.05** ± 0.05 | 0.99 ± 0.05 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 3.6e-16 |
| VRR_J_P_SAMECENTER | 4416.8 ± 305.2 | 4392.6 ± 173.6 | 3196.5 ± 116.9 | 3433.1 ± 333.6 | 1.01 ± 0.08 | 1.38 ± 0.11 | **1.29** ± 0.15 | 0.93 ± 0.10 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 3.6e-16 |
| VRR_K_S_SAMECENTER | 1929.9 ± 241.2 | 1881.9 ± 208.6 | 798.3 ± 38.6 | 832.9 ± 86.5 | 1.03 ± 0.17 | 2.42 ± 0.32 | **2.32** ± 0.38 | 0.96 ± 0.11 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 5.6e-16 |
| VRR_P_J_SAMECENTER | 4386.6 ± 154.2 | 4155.4 ± 319.1 | 3394.6 ± 182.5 | 3586.2 ± 461.7 | 1.06 ± 0.09 | 1.29 ± 0.08 | **1.22** ± 0.16 | 0.95 ± 0.13 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 3.6e-16 |
| VRR_S_K_SAMECENTER | 1904.3 ± 173.9 | 2035.8 ± 151.5 | 840.9 ± 72.6 | 840.3 ± 46.2 | 0.94 ± 0.11 | 2.26 ± 0.28 | **2.27** ± 0.24 | 1.00 ± 0.10 | 2.0e-16 / 4.2e-16 | 1.6e-16 / 5.6e-16 |
| HRR_P_P_SAMECENTER | 115.2 ± 3.4 | 115.6 ± 21.3 | 112.2 ± 4.0 | 97.4 ± 1.5 | 1.00 ± 0.19 | 1.03 ± 0.05 | **1.18** ± 0.04 | 1.15 ± 0.04 | 9.5e-17 / 8.9e-17 | 9.6e-17 / 8.9e-17 |
| HRR_D_P_SAMECENTER | 266.0 ± 14.0 | 270.6 ± 19.1 | 174.5 ± 5.3 | 165.7 ± 57.9 | 0.98 ± 0.09 | 1.52 ± 0.09 | **1.61** ± 0.57 | 1.05 ± 0.37 | 1.1e-16 / 6.7e-17 | 1.2e-16 / 9.5e-17 |
| HRR_P_D_SAMECENTER | 268.8 ± 19.5 | 268.0 ± 9.8 | 176.1 ± 5.5 | 138.0 ± 2.5 | 1.00 ± 0.08 | 1.53 ± 0.12 | **1.95** ± 0.15 | 1.28 ± 0.05 | 1.1e-16 / 6.7e-17 | 1.2e-16 / 9.5e-17 |
| HRR_D_D_SAMECENTER | 510.7 ± 64.0 | 492.3 ± 37.0 | 366.2 ± 14.5 | 288.5 ± 38.5 | 1.04 ± 0.15 | 1.39 ± 0.18 | **1.77** ± 0.32 | 1.27 ± 0.18 | 2.1e-16 / 2.3e-16 | 2.2e-16 / 1.2e-16 |
| HRR_F_P_SAMECENTER | 448.7 ± 39.5 | 412.6 ± 16.5 | 306.3 ± 47.2 | 249.1 ± 54.7 | 1.09 ± 0.11 | 1.46 ± 0.26 | **1.80** ± 0.43 | 1.23 ± 0.33 | 2.1e-16 / 2.3e-16 | 2.2e-16 / 1.2e-16 |
| HRR_P_F_SAMECENTER | 403.9 ± 32.4 | 416.3 ± 36.1 | 288.7 ± 8.9 | 225.1 ± 7.8 | 0.97 ± 0.11 | 1.40 ± 0.12 | **1.79** ± 0.16 | 1.28 ± 0.06 | 2.1e-16 / 2.3e-16 | 2.2e-16 / 1.2e-16 |
| HRR_D_F_SAMECENTER | 1188.4 ± 56.7 | 1182.8 ± 42.2 | 1140.0 ± 62.2 | 1082.4 ± 16.2 | 1.00 ± 0.06 | 1.04 ± 0.08 | **1.10** ± 0.05 | 1.05 ± 0.06 | 3.1e-16 / 1.4e-16 | 1.5e-16 / 1.2e-16 |
| HRR_F_D_SAMECENTER | 1209.8 ± 50.5 | 1140.8 ± 30.4 | 1168.3 ± 68.6 | 1082.1 ± 19.5 | 1.06 ± 0.05 | 1.04 ± 0.07 | **1.12** ± 0.05 | 1.08 ± 0.07 | 3.1e-16 / 1.4e-16 | 1.5e-16 / 1.2e-16 |
| HRR_G_P_SAMECENTER | 725.6 ± 31.6 | 702.2 ± 19.5 | 582.6 ± 13.6 | 475.4 ± 49.3 | 1.03 ± 0.05 | 1.25 ± 0.06 | **1.53** ± 0.17 | 1.23 ± 0.13 | 3.1e-16 / 1.4e-16 | 1.5e-16 / 1.2e-16 |
| HRR_P_G_SAMECENTER | 742.7 ± 77.3 | 703.6 ± 31.4 | 604.1 ± 27.5 | 443.6 ± 14.9 | 1.06 ± 0.12 | 1.23 ± 0.14 | **1.67** ± 0.18 | 1.36 ± 0.08 | 3.1e-16 / 1.4e-16 | 1.5e-16 / 1.2e-16 |
| HRR_D_G_SAMECENTER | 2536.5 ± 85.8 | 2423.4 ± 7.3 | 2475.2 ± 146.5 | 2245.8 ± 57.8 | 1.05 ± 0.04 | 1.02 ± 0.07 | **1.13** ± 0.05 | 1.10 ± 0.07 | 2.6e-16 / 4.2e-16 | 2.2e-16 / 2.1e-16 |
| HRR_F_F_SAMECENTER | 2942.2 ± 81.4 | 2945.6 ± 70.9 | 2692.1 ± 32.4 | 2815.2 ± 38.5 | 1.00 ± 0.04 | 1.09 ± 0.03 | **1.05** ± 0.03 | 0.96 ± 0.02 | 2.6e-16 / 4.2e-16 | 2.2e-16 / 2.1e-16 |
| HRR_G_D_SAMECENTER | 2499.9 ± 65.7 | 2511.3 ± 106.8 | 2341.6 ± 71.7 | 2368.3 ± 72.1 | 1.00 ± 0.05 | 1.07 ± 0.04 | **1.06** ± 0.04 | 0.99 ± 0.04 | 2.6e-16 / 4.2e-16 | 2.2e-16 / 2.1e-16 |
| HRR_H_P_SAMECENTER | 1531.5 ± 70.7 | 1555.6 ± 128.8 | 1452.1 ± 91.0 | 1191.2 ± 40.9 | 0.98 ± 0.09 | 1.05 ± 0.08 | **1.29** ± 0.07 | 1.22 ± 0.09 | 2.6e-16 / 4.2e-16 | 2.2e-16 / 2.1e-16 |
| HRR_P_H_SAMECENTER | 1559.8 ± 75.4 | 1542.8 ± 116.8 | 1440.4 ± 95.0 | 1195.1 ± 20.4 | 1.01 ± 0.09 | 1.08 ± 0.09 | **1.31** ± 0.07 | 1.21 ± 0.08 | 2.6e-16 / 4.2e-16 | 2.2e-16 / 2.1e-16 |
| HRR_D_H_SAMECENTER | 4467.1 ± 135.5 | 4597.2 ± 231.0 | 4155.9 ± 143.7 | 3867.1 ± 64.5 | 0.97 ± 0.06 | 1.07 ± 0.05 | **1.16** ± 0.04 | 1.07 ± 0.04 | 1.9e-16 / 5.0e-16 | 1.9e-16 / 2.7e-16 |
| HRR_F_G_SAMECENTER | 5473.3 ± 141.9 | 5407.0 ± 136.9 | 5015.5 ± 137.2 | 4810.3 ± 67.9 | 1.01 ± 0.04 | 1.09 ± 0.04 | **1.14** ± 0.03 | 1.04 ± 0.03 | 1.9e-16 / 5.0e-16 | 1.9e-16 / 2.7e-16 |
| HRR_G_F_SAMECENTER | 5669.6 ± 25.1 | 5429.1 ± 125.3 | 5030.8 ± 128.1 | 4870.9 ± 73.6 | 1.04 ± 0.02 | 1.13 ± 0.03 | **1.16** ± 0.02 | 1.03 ± 0.03 | 1.9e-16 / 5.0e-16 | 1.9e-16 / 2.7e-16 |
| HRR_H_D_SAMECENTER | 4502.4 ± 138.2 | 4442.7 ± 68.2 | 3964.5 ± 31.0 | 3762.1 ± 113.3 | 1.01 ± 0.03 | 1.14 ± 0.04 | **1.20** ± 0.05 | 1.05 ± 0.03 | 1.9e-16 / 5.0e-16 | 1.9e-16 / 2.7e-16 |
| HRR_I_P_SAMECENTER | 2752.6 ± 98.5 | 2694.1 ± 110.7 | 2294.8 ± 35.7 | 1874.6 ± 30.1 | 1.02 ± 0.06 | 1.20 ± 0.05 | **1.47** ± 0.06 | 1.22 ± 0.03 | 1.9e-16 / 5.0e-16 | 1.9e-16 / 2.7e-16 |
| HRR_P_I_SAMECENTER | 2872.5 ± 103.4 | 2873.3 ± 105.2 | 2375.0 ± 112.2 | 1904.0 ± 61.2 | 1.00 ± 0.05 | 1.21 ± 0.07 | **1.51** ± 0.07 | 1.25 ± 0.07 | 1.9e-16 / 5.0e-16 | 1.9e-16 / 2.7e-16 |
| HRR_D_I_SAMECENTER | 7380.6 ± 311.4 | 7461.3 ± 132.8 | 5872.8 ± 135.4 | 4908.7 ± 171.2 | 0.99 ± 0.05 | 1.26 ± 0.06 | **1.50** ± 0.08 | 1.20 ± 0.05 | 2.0e-16 / 4.2e-16 | 2.9e-16 / 3.6e-16 |
| HRR_F_H_SAMECENTER | 9254.5 ± 289.1 | 9274.2 ± 222.3 | 7889.0 ± 249.0 | 7347.4 ± 97.0 | 1.00 ± 0.04 | 1.17 ± 0.05 | **1.26** ± 0.04 | 1.07 ± 0.04 | 2.0e-16 / 4.2e-16 | 2.9e-16 / 3.6e-16 |
| HRR_G_G_SAMECENTER | 9806.8 ± 243.3 | 9887.7 ± 431.4 | 8536.5 ± 276.0 | 7221.3 ± 146.7 | 0.99 ± 0.05 | 1.15 ± 0.05 | **1.36** ± 0.04 | 1.18 ± 0.05 | 2.0e-16 / 4.2e-16 | 2.9e-16 / 3.6e-16 |
| HRR_H_F_SAMECENTER | 9270.5 ± 279.9 | 9229.6 ± 227.1 | 7862.3 ± 234.3 | 6624.9 ± 84.8 | 1.00 ± 0.04 | 1.18 ± 0.05 | **1.40** ± 0.05 | 1.19 ± 0.04 | 2.0e-16 / 4.2e-16 | 2.9e-16 / 3.6e-16 |
| HRR_I_D_SAMECENTER | 7530.1 ± 121.4 | 7527.8 ± 139.4 | 5952.2 ± 199.7 | 4611.6 ± 147.1 | 1.00 ± 0.02 | 1.27 ± 0.05 | **1.63** ± 0.06 | 1.29 ± 0.06 | 2.0e-16 / 4.2e-16 | 2.9e-16 / 3.6e-16 |
| HRR_J_P_SAMECENTER | 4787.4 ± 179.4 | 4842.5 ± 205.8 | 3639.4 ± 238.5 | 2161.1 ± 16.1 | 0.99 ± 0.06 | 1.32 ± 0.10 | **2.22** ± 0.08 | 1.68 ± 0.11 | 2.0e-16 / 4.2e-16 | 2.9e-16 / 3.6e-16 |
| HRR_P_J_SAMECENTER | 4872.7 ± 124.9 | 4893.1 ± 264.2 | 3532.4 ± 126.7 | 2096.6 ± 54.9 | 1.00 ± 0.06 | 1.38 ± 0.06 | **2.32** ± 0.09 | 1.68 ± 0.07 | 2.0e-16 / 4.2e-16 | 2.9e-16 / 3.6e-16 |

##### clang 22.1.8, double, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 94.3 ± 0.8 | 89.3 ± 5.3 | 90.5 ± 0.8 | 66.4 ± 2.3 | 1.06 ± 0.06 | 1.04 ± 0.01 | **1.42** ± 0.05 | 1.36 ± 0.05 | 8.3e-17 / 7.0e-17 | 1.1e-16 / 1.1e-16 |
| VRR_S_P_SAMECENTER | 90.7 ± 6.5 | 88.5 ± 7.4 | 88.1 ± 8.0 | 66.3 ± 2.5 | 1.02 ± 0.11 | 1.03 ± 0.12 | **1.37** ± 0.11 | 1.33 ± 0.13 | 8.3e-17 / 7.0e-17 | 1.1e-16 / 1.1e-16 |
| VRR_D_S_SAMECENTER | 135.2 ± 13.1 | 139.6 ± 13.6 | 132.4 ± 14.2 | 121.7 ± 4.3 | 0.97 ± 0.13 | 1.02 ± 0.15 | **1.11** ± 0.11 | 1.09 ± 0.12 | 1.2e-16 / 2.1e-16 | 1.6e-16 / 1.7e-16 |
| VRR_P_P_SAMECENTER | 160.3 ± 9.2 | 161.5 ± 7.2 | 164.8 ± 5.5 | 141.0 ± 3.5 | 0.99 ± 0.07 | 0.97 ± 0.06 | **1.14** ± 0.07 | 1.17 ± 0.05 | 1.2e-16 / 2.1e-16 | 1.6e-16 / 1.7e-16 |
| VRR_S_D_SAMECENTER | 136.8 ± 10.4 | 146.1 ± 7.9 | 140.4 ± 10.8 | 121.8 ± 3.3 | 0.94 ± 0.09 | 0.97 ± 0.11 | **1.12** ± 0.09 | 1.15 ± 0.09 | 1.2e-16 / 2.1e-16 | 1.6e-16 / 1.7e-16 |
| VRR_D_P_SAMECENTER | 283.0 ± 24.5 | 285.0 ± 10.5 | 285.7 ± 14.4 | 182.2 ± 4.2 | 0.99 ± 0.09 | 0.99 ± 0.10 | **1.55** ± 0.14 | 1.57 ± 0.09 | 1.5e-16 / 1.5e-16 | 1.3e-16 / 1.9e-16 |
| VRR_F_S_SAMECENTER | 250.9 ± 25.3 | 236.8 ± 7.2 | 235.8 ± 17.9 | 155.7 ± 14.9 | 1.06 ± 0.11 | 1.06 ± 0.13 | **1.61** ± 0.22 | 1.51 ± 0.18 | 1.2e-16 / 1.5e-16 | 1.3e-16 / 1.9e-16 |
| VRR_P_D_SAMECENTER | 295.7 ± 24.6 | 296.0 ± 27.4 | 295.3 ± 25.8 | 188.1 ± 4.7 | 1.00 ± 0.12 | 1.00 ± 0.12 | **1.57** ± 0.14 | 1.57 ± 0.14 | 1.5e-16 / 1.5e-16 | 1.3e-16 / 1.9e-16 |
| VRR_S_F_SAMECENTER | 240.7 ± 18.6 | 227.5 ± 14.9 | 224.3 ± 15.8 | 148.5 ± 5.1 | 1.06 ± 0.11 | 1.07 ± 0.11 | **1.62** ± 0.14 | 1.51 ± 0.12 | 1.2e-16 / 1.5e-16 | 1.3e-16 / 1.9e-16 |
| VRR_D_D_SAMECENTER | 659.7 ± 47.5 | 623.6 ± 24.8 | 639.0 ± 23.1 | 398.2 ± 32.1 | 1.06 ± 0.09 | 1.03 ± 0.08 | **1.66** ± 0.18 | 1.60 ± 0.14 | 1.5e-16 / 2.6e-16 | 2.1e-16 / 2.2e-16 |
| VRR_F_P_SAMECENTER | 529.5 ± 28.4 | 554.7 ± 52.6 | 536.1 ± 21.5 | 326.1 ± 8.1 | 0.95 ± 0.10 | 0.99 ± 0.07 | **1.62** ± 0.10 | 1.64 ± 0.08 | 1.5e-16 / 2.6e-16 | 2.1e-16 / 2.2e-16 |
| VRR_G_S_SAMECENTER | 246.9 ± 14.2 | 253.0 ± 16.7 | 245.3 ± 17.0 | 235.7 ± 5.7 | 0.98 ± 0.09 | 1.01 ± 0.09 | **1.05** ± 0.07 | 1.04 ± 0.08 | 1.5e-16 / 2.6e-16 | 2.1e-16 / 2.2e-16 |
| VRR_P_F_SAMECENTER | 507.9 ± 23.3 | 530.6 ± 39.1 | 523.9 ± 41.7 | 315.1 ± 7.9 | 0.96 ± 0.08 | 0.97 ± 0.09 | **1.61** ± 0.08 | 1.66 ± 0.14 | 1.5e-16 / 2.6e-16 | 2.1e-16 / 2.2e-16 |
| VRR_S_G_SAMECENTER | 259.0 ± 20.0 | 282.4 ± 22.3 | 259.9 ± 32.1 | 240.9 ± 21.4 | 0.92 ± 0.10 | 1.00 ± 0.15 | **1.08** ± 0.13 | 1.08 ± 0.16 | 1.5e-16 / 2.6e-16 | 2.1e-16 / 2.2e-16 |
| VRR_D_F_SAMECENTER | 2027.1 ± 101.5 | 1993.5 ± 35.8 | 1951.3 ± 65.9 | 1160.9 ± 8.9 | 1.02 ± 0.05 | 1.04 ± 0.06 | **1.75** ± 0.09 | 1.68 ± 0.06 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| VRR_F_D_SAMECENTER | 2010.4 ± 88.4 | 1993.6 ± 13.6 | 1961.3 ± 61.9 | 1207.6 ± 75.4 | 1.01 ± 0.04 | 1.03 ± 0.06 | **1.66** ± 0.13 | 1.62 ± 0.11 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| VRR_G_P_SAMECENTER | 971.7 ± 21.2 | 1003.0 ± 30.1 | 1014.1 ± 33.4 | 557.4 ± 9.3 | 0.97 ± 0.04 | 0.96 ± 0.04 | **1.74** ± 0.05 | 1.82 ± 0.07 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| VRR_H_S_SAMECENTER | 474.6 ± 34.4 | 436.8 ± 12.5 | 447.9 ± 26.2 | 312.8 ± 8.8 | 1.09 ± 0.08 | 1.06 ± 0.10 | **1.52** ± 0.12 | 1.43 ± 0.09 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| VRR_P_G_SAMECENTER | 1003.6 ± 48.5 | 1039.2 ± 61.3 | 1052.9 ± 70.5 | 565.6 ± 13.8 | 0.97 ± 0.07 | 0.95 ± 0.08 | **1.77** ± 0.10 | 1.86 ± 0.13 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| VRR_S_H_SAMECENTER | 467.2 ± 60.5 | 435.9 ± 35.6 | 443.5 ± 45.3 | 311.6 ± 9.9 | 1.07 ± 0.16 | 1.05 ± 0.17 | **1.50** ± 0.20 | 1.42 ± 0.15 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| VRR_D_G_SAMECENTER | 4504.6 ± 317.2 | 4534.1 ± 124.6 | 4625.9 ± 27.7 | 2452.3 ± 39.3 | 0.99 ± 0.08 | 0.97 ± 0.07 | **1.84** ± 0.13 | 1.89 ± 0.03 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| VRR_F_F_SAMECENTER | 5341.4 ± 381.9 | 5270.4 ± 228.8 | 5764.1 ± 67.0 | 3055.1 ± 55.8 | 1.01 ± 0.08 | 0.93 ± 0.07 | **1.75** ± 0.13 | 1.89 ± 0.04 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| VRR_G_D_SAMECENTER | 4388.9 ± 509.0 | 4583.6 ± 439.6 | 4654.2 ± 49.4 | 2518.1 ± 44.3 | 0.96 ± 0.14 | 0.94 ± 0.11 | **1.74** ± 0.20 | 1.85 ± 0.04 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| VRR_H_P_SAMECENTER | 2635.3 ± 252.9 | 2716.1 ± 152.3 | 2282.6 ± 28.5 | 1335.9 ± 17.8 | 0.97 ± 0.11 | 1.15 ± 0.11 | **1.97** ± 0.19 | 1.71 ± 0.03 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| VRR_I_S_SAMECENTER | 928.9 ± 82.0 | 865.8 ± 13.4 | 826.9 ± 39.1 | 528.1 ± 40.4 | 1.07 ± 0.10 | 1.12 ± 0.11 | **1.76** ± 0.21 | 1.57 ± 0.14 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| VRR_P_H_SAMECENTER | 2736.8 ± 321.8 | 2699.1 ± 118.3 | 2358.4 ± 44.4 | 1371.7 ± 11.5 | 1.01 ± 0.13 | 1.16 ± 0.14 | **2.00** ± 0.24 | 1.72 ± 0.04 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| VRR_S_I_SAMECENTER | 882.1 ± 73.4 | 824.8 ± 98.6 | 815.3 ± 54.9 | 507.0 ± 20.1 | 1.07 ± 0.16 | 1.08 ± 0.12 | **1.74** ± 0.16 | 1.61 ± 0.13 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| VRR_D_H_SAMECENTER | 8086.6 ± 410.8 | 8047.3 ± 237.9 | 8098.8 ± 379.8 | 4111.5 ± 112.7 | 1.00 ± 0.06 | 1.00 ± 0.07 | **1.97** ± 0.11 | 1.97 ± 0.11 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| VRR_F_G_SAMECENTER | 10406.5 ± 374.4 | 10280.5 ± 444.7 | 9449.5 ± 280.5 | 5028.3 ± 126.0 | 1.01 ± 0.06 | 1.10 ± 0.05 | **2.07** ± 0.09 | 1.88 ± 0.07 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| VRR_G_F_SAMECENTER | 10255.5 ± 406.2 | 10011.6 ± 115.0 | 8974.4 ± 423.1 | 5095.5 ± 79.3 | 1.02 ± 0.04 | 1.14 ± 0.07 | **2.01** ± 0.09 | 1.76 ± 0.09 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| VRR_H_D_SAMECENTER | 8333.4 ± 233.9 | 8302.3 ± 249.0 | 7362.1 ± 618.0 | 4134.9 ± 248.3 | 1.00 ± 0.04 | 1.13 ± 0.10 | **2.02** ± 0.13 | 1.78 ± 0.18 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| VRR_I_P_SAMECENTER | 4725.7 ± 168.3 | 4731.1 ± 156.4 | 3952.5 ± 431.9 | 2049.3 ± 64.8 | 1.00 ± 0.05 | 1.20 ± 0.14 | **2.31** ± 0.11 | 1.93 ± 0.22 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| VRR_J_S_SAMECENTER | 1790.7 ± 268.5 | 1807.3 ± 231.0 | 1481.3 ± 199.2 | 710.1 ± 34.8 | 0.99 ± 0.20 | 1.21 ± 0.24 | **2.52** ± 0.40 | 2.09 ± 0.30 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| VRR_P_I_SAMECENTER | 4664.9 ± 282.7 | 4718.8 ± 117.8 | 4125.4 ± 200.8 | 2055.8 ± 95.1 | 0.99 ± 0.06 | 1.13 ± 0.09 | **2.27** ± 0.17 | 2.01 ± 0.13 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| VRR_S_J_SAMECENTER | 1738.2 ± 275.1 | 1774.2 ± 267.4 | 1450.7 ± 226.9 | 694.6 ± 27.7 | 0.98 ± 0.21 | 1.20 ± 0.27 | **2.50** ± 0.41 | 2.09 ± 0.34 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| VRR_D_I_SAMECENTER | 13190.4 ± 572.6 | 13157.7 ± 354.9 | 11985.3 ± 339.4 | 5019.2 ± 178.6 | 1.00 ± 0.05 | 1.10 ± 0.06 | **2.63** ± 0.15 | 2.39 ± 0.11 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| VRR_F_H_SAMECENTER | 17186.0 ± 785.5 | 16983.2 ± 634.9 | 18535.1 ± 565.9 | 7929.5 ± 155.6 | 1.01 ± 0.06 | 0.93 ± 0.05 | **2.17** ± 0.11 | 2.34 ± 0.08 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| VRR_G_G_SAMECENTER | 18265.7 ± 411.5 | 18274.5 ± 317.0 | 17045.4 ± 123.0 | 7595.6 ± 117.6 | 1.00 ± 0.03 | 1.07 ± 0.03 | **2.40** ± 0.07 | 2.24 ± 0.04 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| VRR_H_F_SAMECENTER | 17091.5 ± 419.0 | 17047.0 ± 397.3 | 15214.8 ± 336.9 | 7460.9 ± 157.8 | 1.00 ± 0.03 | 1.12 ± 0.04 | **2.29** ± 0.07 | 2.04 ± 0.06 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| VRR_I_D_SAMECENTER | 12891.5 ± 321.9 | 13081.6 ± 161.0 | 11284.3 ± 429.6 | 4797.3 ± 200.6 | 0.99 ± 0.03 | 1.14 ± 0.05 | **2.69** ± 0.13 | 2.35 ± 0.13 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| VRR_J_P_SAMECENTER | 8426.5 ± 512.9 | 8193.4 ± 543.5 | 6260.4 ± 130.9 | 2333.2 ± 148.2 | 1.03 ± 0.09 | 1.35 ± 0.09 | **3.61** ± 0.32 | 2.68 ± 0.18 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| VRR_K_S_SAMECENTER | 3918.9 ± 462.2 | 3858.1 ± 325.7 | 2006.3 ± 76.8 | 1083.7 ± 40.8 | 1.02 ± 0.15 | 1.95 ± 0.24 | **3.62** ± 0.45 | 1.85 ± 0.10 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| VRR_P_J_SAMECENTER | 8344.5 ± 186.3 | 8059.0 ± 422.7 | 6531.9 ± 277.0 | 2377.5 ± 165.9 | 1.04 ± 0.06 | 1.28 ± 0.06 | **3.51** ± 0.26 | 2.75 ± 0.22 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| VRR_S_K_SAMECENTER | 3982.4 ± 314.4 | 4206.3 ± 276.9 | 2024.8 ± 47.2 | 1082.4 ± 60.3 | 0.95 ± 0.10 | 1.97 ± 0.16 | **3.68** ± 0.36 | 1.87 ± 0.11 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| HRR_P_P_SAMECENTER | 193.7 ± 4.4 | 191.0 ± 7.8 | 181.9 ± 4.5 | 135.8 ± 2.0 | 1.01 ± 0.05 | 1.06 ± 0.04 | **1.43** ± 0.04 | 1.34 ± 0.04 | 1.2e-16 / 2.1e-16 | 1.6e-16 / 1.7e-16 |
| HRR_D_P_SAMECENTER | 388.9 ± 17.6 | 397.7 ± 24.4 | 262.2 ± 14.1 | 188.8 ± 2.8 | 0.98 ± 0.07 | 1.48 ± 0.10 | **2.06** ± 0.10 | 1.39 ± 0.08 | 1.2e-16 / 1.5e-16 | 1.3e-16 / 1.9e-16 |
| HRR_P_D_SAMECENTER | 392.9 ± 20.7 | 379.8 ± 13.8 | 263.4 ± 17.9 | 186.7 ± 3.2 | 1.03 ± 0.07 | 1.49 ± 0.13 | **2.11** ± 0.12 | 1.41 ± 0.10 | 1.2e-16 / 1.5e-16 | 1.3e-16 / 1.9e-16 |
| HRR_D_D_SAMECENTER | 631.1 ± 16.5 | 652.8 ± 46.5 | 515.3 ± 13.8 | 386.6 ± 13.1 | 0.97 ± 0.07 | 1.22 ± 0.05 | **1.63** ± 0.07 | 1.33 ± 0.06 | 1.5e-16 / 2.6e-16 | 2.1e-16 / 2.2e-16 |
| HRR_F_P_SAMECENTER | 562.9 ± 23.6 | 547.5 ± 16.5 | 432.7 ± 10.9 | 338.8 ± 24.8 | 1.03 ± 0.05 | 1.30 ± 0.06 | **1.66** ± 0.14 | 1.28 ± 0.10 | 1.5e-16 / 2.6e-16 | 2.1e-16 / 2.2e-16 |
| HRR_P_F_SAMECENTER | 555.4 ± 30.9 | 557.6 ± 31.0 | 456.2 ± 47.6 | 330.0 ± 13.5 | 1.00 ± 0.08 | 1.22 ± 0.14 | **1.68** ± 0.12 | 1.38 ± 0.15 | 1.5e-16 / 2.6e-16 | 2.1e-16 / 2.2e-16 |
| HRR_D_F_SAMECENTER | 1452.3 ± 50.2 | 1426.3 ± 47.2 | 1430.3 ± 58.2 | 1161.2 ± 15.3 | 1.02 ± 0.05 | 1.02 ± 0.05 | **1.25** ± 0.05 | 1.23 ± 0.05 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| HRR_F_D_SAMECENTER | 1503.5 ± 54.6 | 1439.3 ± 13.9 | 1338.9 ± 60.0 | 1157.9 ± 15.0 | 1.04 ± 0.04 | 1.12 ± 0.06 | **1.30** ± 0.05 | 1.16 ± 0.05 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| HRR_G_P_SAMECENTER | 1006.7 ± 37.6 | 969.7 ± 16.8 | 864.6 ± 80.7 | 568.1 ± 16.5 | 1.04 ± 0.04 | 1.16 ± 0.12 | **1.77** ± 0.08 | 1.52 ± 0.15 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| HRR_P_G_SAMECENTER | 1045.1 ± 31.0 | 994.0 ± 21.6 | 875.9 ± 96.2 | 577.5 ± 19.1 | 1.05 ± 0.04 | 1.19 ± 0.14 | **1.81** ± 0.08 | 1.52 ± 0.17 | 1.5e-16 / 2.1e-16 | 1.8e-16 / 2.6e-16 |
| HRR_D_G_SAMECENTER | 2989.1 ± 76.0 | 2867.1 ± 51.4 | 2603.0 ± 9.6 | 2385.4 ± 30.9 | 1.04 ± 0.03 | 1.15 ± 0.03 | **1.25** ± 0.04 | 1.09 ± 0.01 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| HRR_F_F_SAMECENTER | 3428.2 ± 46.8 | 3399.5 ± 38.6 | 3102.8 ± 115.4 | 3024.7 ± 55.6 | 1.01 ± 0.02 | 1.10 ± 0.04 | **1.13** ± 0.03 | 1.03 ± 0.04 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| HRR_G_D_SAMECENTER | 2980.6 ± 113.3 | 2959.5 ± 76.3 | 2718.1 ± 151.9 | 2502.6 ± 67.1 | 1.01 ± 0.05 | 1.10 ± 0.07 | **1.19** ± 0.06 | 1.09 ± 0.07 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| HRR_H_P_SAMECENTER | 2059.3 ± 86.9 | 1998.1 ± 28.3 | 1826.8 ± 87.1 | 1341.7 ± 26.2 | 1.03 ± 0.05 | 1.13 ± 0.07 | **1.53** ± 0.07 | 1.36 ± 0.07 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| HRR_P_H_SAMECENTER | 2077.8 ± 57.4 | 1993.1 ± 59.1 | 1780.8 ± 7.4 | 1333.6 ± 17.6 | 1.04 ± 0.04 | 1.17 ± 0.03 | **1.56** ± 0.05 | 1.34 ± 0.02 | 2.1e-16 / 2.9e-16 | 1.5e-16 / 3.7e-16 |
| HRR_D_H_SAMECENTER | 5629.2 ± 350.4 | 5585.8 ± 256.7 | 4730.2 ± 160.1 | 4105.7 ± 149.0 | 1.01 ± 0.08 | 1.19 ± 0.08 | **1.37** ± 0.10 | 1.15 ± 0.06 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| HRR_F_G_SAMECENTER | 6556.7 ± 364.6 | 6413.3 ± 250.5 | 5645.4 ± 185.7 | 5067.4 ± 115.1 | 1.02 ± 0.07 | 1.16 ± 0.08 | **1.29** ± 0.08 | 1.11 ± 0.04 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| HRR_G_F_SAMECENTER | 6619.2 ± 298.0 | 6420.4 ± 252.5 | 5689.2 ± 159.4 | 5158.5 ± 54.5 | 1.03 ± 0.06 | 1.16 ± 0.06 | **1.28** ± 0.06 | 1.10 ± 0.03 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| HRR_H_D_SAMECENTER | 5540.6 ± 242.1 | 5450.3 ± 201.3 | 4703.8 ± 268.7 | 4008.1 ± 128.9 | 1.02 ± 0.06 | 1.18 ± 0.08 | **1.38** ± 0.07 | 1.17 ± 0.08 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| HRR_I_P_SAMECENTER | 3792.4 ± 126.5 | 3811.1 ± 169.4 | 3005.9 ± 67.3 | 2057.3 ± 37.4 | 1.00 ± 0.06 | 1.26 ± 0.05 | **1.84** ± 0.07 | 1.46 ± 0.04 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| HRR_P_I_SAMECENTER | 3907.6 ± 118.9 | 3875.6 ± 154.4 | 3026.2 ± 62.5 | 2059.8 ± 64.8 | 1.01 ± 0.05 | 1.29 ± 0.05 | **1.90** ± 0.08 | 1.47 ± 0.06 | 2.2e-16 / 2.1e-16 | 1.7e-16 / 2.9e-16 |
| HRR_D_I_SAMECENTER | 9391.7 ± 681.4 | 9490.2 ± 327.2 | 6908.3 ± 44.3 | 5192.4 ± 81.0 | 0.99 ± 0.08 | 1.36 ± 0.10 | **1.81** ± 0.13 | 1.33 ± 0.02 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| HRR_F_H_SAMECENTER | 11398.1 ± 552.4 | 11609.4 ± 708.3 | 9004.3 ± 429.0 | 7594.6 ± 158.9 | 0.98 ± 0.08 | 1.27 ± 0.09 | **1.50** ± 0.08 | 1.19 ± 0.06 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| HRR_G_G_SAMECENTER | 11968.0 ± 671.9 | 11887.3 ± 461.7 | 9646.5 ± 366.2 | 7536.2 ± 263.6 | 1.01 ± 0.07 | 1.24 ± 0.08 | **1.59** ± 0.11 | 1.28 ± 0.07 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| HRR_H_F_SAMECENTER | 11435.7 ± 517.5 | 11408.1 ± 627.7 | 8922.7 ± 331.5 | 6888.9 ± 174.5 | 1.00 ± 0.07 | 1.28 ± 0.08 | **1.66** ± 0.09 | 1.30 ± 0.06 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| HRR_I_D_SAMECENTER | 9867.2 ± 214.7 | 9861.7 ± 235.8 | 7049.0 ± 154.6 | 4955.8 ± 238.1 | 1.00 ± 0.03 | 1.40 ± 0.04 | **1.99** ± 0.11 | 1.42 ± 0.08 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| HRR_J_P_SAMECENTER | 6812.8 ± 321.8 | 6808.1 ± 492.7 | 4731.9 ± 276.6 | 2385.1 ± 137.8 | 1.00 ± 0.09 | 1.44 ± 0.11 | **2.86** ± 0.21 | 1.98 ± 0.16 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |
| HRR_P_J_SAMECENTER | 7096.9 ± 337.0 | 6932.8 ± 336.6 | 4644.6 ± 167.1 | 2317.5 ± 97.2 | 1.02 ± 0.07 | 1.53 ± 0.09 | **3.06** ± 0.19 | 2.00 ± 0.11 | 1.6e-16 / 3.6e-16 | 2.1e-16 / 4.4e-16 |

##### clang 22.1.8, double, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 1039.8 ± 98.2 | 1030.7 ± 76.9 | 964.1 ± 99.4 | 249.5 ± 9.8 | 1.01 ± 0.12 | 1.08 ± 0.15 | **4.17** ± 0.43 | 3.86 ± 0.43 | 1.9e-16 / 2.7e-16 | 1.7e-16 / 2.9e-16 |
| VRR_S_P_SAMECENTER | 1012.0 ± 61.6 | 936.6 ± 79.7 | 897.9 ± 74.0 | 246.2 ± 8.8 | 1.08 ± 0.11 | 1.13 ± 0.12 | **4.11** ± 0.29 | 3.65 ± 0.33 | 1.9e-16 / 2.7e-16 | 1.7e-16 / 2.9e-16 |
| VRR_D_S_SAMECENTER | 1732.4 ± 114.4 | 1784.8 ± 121.2 | 1761.9 ± 100.6 | 683.6 ± 23.8 | 0.97 ± 0.09 | 0.98 ± 0.09 | **2.53** ± 0.19 | 2.58 ± 0.17 | 2.3e-16 / 2.2e-16 | 2.3e-16 / 2.7e-16 |
| VRR_P_P_SAMECENTER | 2305.4 ± 52.7 | 2070.6 ± 59.1 | 2048.9 ± 120.6 | 742.3 ± 26.4 | 1.11 ± 0.04 | 1.13 ± 0.07 | **3.11** ± 0.13 | 2.76 ± 0.19 | 2.3e-16 / 2.2e-16 | 2.3e-16 / 2.7e-16 |
| VRR_S_D_SAMECENTER | 1770.4 ± 105.7 | 1746.4 ± 97.4 | 1735.1 ± 103.0 | 690.6 ± 27.3 | 1.01 ± 0.08 | 1.02 ± 0.09 | **2.56** ± 0.18 | 2.51 ± 0.18 | 2.3e-16 / 2.2e-16 | 2.3e-16 / 2.7e-16 |
| VRR_D_P_SAMECENTER | 3578.9 ± 210.1 | 3610.7 ± 257.9 | 3283.7 ± 121.0 | 911.4 ± 45.8 | 0.99 ± 0.09 | 1.09 ± 0.08 | **3.93** ± 0.30 | 3.60 ± 0.22 | 1.8e-16 / 2.4e-16 | 1.8e-16 / 2.0e-16 |
| VRR_F_S_SAMECENTER | 2704.8 ± 99.1 | 2700.5 ± 42.2 | 2667.5 ± 74.1 | 794.1 ± 47.9 | 1.00 ± 0.04 | 1.01 ± 0.05 | **3.41** ± 0.24 | 3.36 ± 0.22 | 1.8e-16 / 2.4e-16 | 1.8e-16 / 2.0e-16 |
| VRR_P_D_SAMECENTER | 3602.8 ± 109.9 | 3519.7 ± 119.5 | 3224.2 ± 138.1 | 892.1 ± 50.3 | 1.02 ± 0.05 | 1.12 ± 0.06 | **4.04** ± 0.26 | 3.61 ± 0.26 | 1.8e-16 / 2.4e-16 | 1.8e-16 / 2.0e-16 |
| VRR_S_F_SAMECENTER | 2780.3 ± 168.6 | 2740.4 ± 71.7 | 2721.8 ± 87.0 | 805.6 ± 62.3 | 1.01 ± 0.07 | 1.02 ± 0.07 | **3.45** ± 0.34 | 3.38 ± 0.28 | 1.8e-16 / 2.4e-16 | 1.8e-16 / 2.0e-16 |
| VRR_D_D_SAMECENTER | 6370.2 ± 282.4 | 5626.6 ± 561.6 | 5369.9 ± 422.0 | 1659.6 ± 70.9 | 1.13 ± 0.12 | 1.19 ± 0.11 | **3.84** ± 0.24 | 3.24 ± 0.29 | 1.8e-16 / 3.0e-16 | 1.8e-16 / 2.9e-16 |
| VRR_F_P_SAMECENTER | 4825.1 ± 376.1 | 4784.4 ± 278.2 | 4817.8 ± 99.4 | 1535.7 ± 49.1 | 1.01 ± 0.10 | 1.00 ± 0.08 | **3.14** ± 0.26 | 3.14 ± 0.12 | 1.8e-16 / 3.0e-16 | 1.8e-16 / 2.9e-16 |
| VRR_G_S_SAMECENTER | 3421.5 ± 140.7 | 3627.3 ± 190.1 | 3376.2 ± 103.4 | 1379.2 ± 46.7 | 0.94 ± 0.06 | 1.01 ± 0.05 | **2.48** ± 0.13 | 2.45 ± 0.11 | 1.8e-16 / 3.0e-16 | 1.8e-16 / 2.9e-16 |
| VRR_P_F_SAMECENTER | 5123.7 ± 258.9 | 5206.5 ± 217.2 | 4702.9 ± 269.3 | 1570.3 ± 30.1 | 0.98 ± 0.06 | 1.09 ± 0.08 | **3.26** ± 0.18 | 3.00 ± 0.18 | 1.8e-16 / 3.0e-16 | 1.8e-16 / 2.9e-16 |
| VRR_S_G_SAMECENTER | 3467.9 ± 144.3 | 3673.7 ± 152.8 | 3391.3 ± 108.4 | 1383.0 ± 35.1 | 0.94 ± 0.06 | 1.02 ± 0.05 | **2.51** ± 0.12 | 2.45 ± 0.10 | 1.8e-16 / 3.0e-16 | 1.8e-16 / 2.9e-16 |
| VRR_D_F_SAMECENTER | 16940.8 ± 578.4 | 16603.6 ± 714.8 | 7470.9 ± 570.7 | 2250.5 ± 72.8 | 1.02 ± 0.06 | 2.27 ± 0.19 | **7.53** ± 0.35 | 3.32 ± 0.28 | 2.3e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| VRR_F_D_SAMECENTER | 15811.4 ± 416.3 | 15642.3 ± 1154.6 | 7567.0 ± 186.3 | 2287.7 ± 54.6 | 1.01 ± 0.08 | 2.09 ± 0.08 | **6.91** ± 0.25 | 3.31 ± 0.11 | 2.3e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| VRR_G_P_SAMECENTER | 8452.5 ± 861.8 | 9762.5 ± 360.5 | 5303.5 ± 227.0 | 1630.7 ± 41.3 | 0.87 ± 0.09 | 1.59 ± 0.18 | **5.18** ± 0.54 | 3.25 ± 0.16 | 2.3e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| VRR_H_S_SAMECENTER | 4613.4 ± 188.9 | 4509.0 ± 328.2 | 4782.4 ± 279.9 | 1305.5 ± 45.2 | 1.02 ± 0.09 | 0.96 ± 0.07 | **3.53** ± 0.19 | 3.66 ± 0.25 | 1.5e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| VRR_P_G_SAMECENTER | 8637.9 ± 982.1 | 10950.4 ± 518.1 | 5300.7 ± 367.4 | 1691.6 ± 52.7 | 0.79 ± 0.10 | 1.63 ± 0.22 | **5.11** ± 0.60 | 3.13 ± 0.24 | 2.3e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| VRR_S_H_SAMECENTER | 4552.9 ± 132.3 | 4461.4 ± 254.5 | 4738.0 ± 274.3 | 1343.6 ± 46.4 | 1.02 ± 0.07 | 0.96 ± 0.06 | **3.39** ± 0.15 | 3.53 ± 0.24 | 1.5e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| VRR_D_G_SAMECENTER | 30176.0 ± 3512.2 | 32181.9 ± 479.7 | 13533.0 ± 745.0 | 4370.8 ± 61.4 | 0.94 ± 0.11 | 2.23 ± 0.29 | **6.90** ± 0.81 | 3.10 ± 0.18 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| VRR_F_F_SAMECENTER | 36559.9 ± 739.9 | 35544.5 ± 1419.7 | 14565.2 ± 460.1 | 4997.2 ± 52.3 | 1.03 ± 0.05 | 2.51 ± 0.09 | **7.32** ± 0.17 | 2.91 ± 0.10 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| VRR_G_D_SAMECENTER | 28097.0 ± 4468.7 | 30948.6 ± 1283.4 | 13241.6 ± 563.9 | 4458.9 ± 55.2 | 0.91 ± 0.15 | 2.12 ± 0.35 | **6.30** ± 1.01 | 2.97 ± 0.13 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| VRR_H_P_SAMECENTER | 21162.4 ± 573.9 | 20825.2 ± 1461.1 | 8321.9 ± 129.6 | 3308.2 ± 59.9 | 1.02 ± 0.08 | 2.54 ± 0.08 | **6.40** ± 0.21 | 2.52 ± 0.06 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| VRR_I_S_SAMECENTER | 7135.0 ± 528.7 | 6887.8 ± 148.5 | 6118.0 ± 112.6 | 2402.1 ± 75.2 | 1.04 ± 0.08 | 1.17 ± 0.09 | **2.97** ± 0.24 | 2.55 ± 0.09 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| VRR_P_H_SAMECENTER | 21949.2 ± 720.6 | 20653.9 ± 1188.8 | 8893.7 ± 752.4 | 3282.0 ± 74.7 | 1.06 ± 0.07 | 2.47 ± 0.22 | **6.69** ± 0.27 | 2.71 ± 0.24 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| VRR_S_I_SAMECENTER | 7118.7 ± 263.1 | 6901.5 ± 381.4 | 6201.1 ± 191.5 | 2396.7 ± 72.7 | 1.03 ± 0.07 | 1.15 ± 0.06 | **2.97** ± 0.14 | 2.59 ± 0.11 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| VRR_D_H_SAMECENTER | 48003.9 ± 2851.0 | 47405.4 ± 1323.9 | 20532.6 ± 1506.6 | 6037.4 ± 111.5 | 1.01 ± 0.07 | 2.34 ± 0.22 | **7.95** ± 0.49 | 3.40 ± 0.26 | 2.2e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| VRR_F_G_SAMECENTER | 60436.8 ± 3120.4 | 61450.7 ± 3069.5 | 20865.7 ± 1412.1 | 7050.2 ± 90.5 | 0.98 ± 0.07 | 2.90 ± 0.25 | **8.57** ± 0.46 | 2.96 ± 0.20 | 2.2e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| VRR_G_F_SAMECENTER | 59008.1 ± 2325.3 | 60185.0 ± 2015.2 | 19953.2 ± 609.7 | 6908.3 ± 82.4 | 0.98 ± 0.05 | 2.96 ± 0.15 | **8.54** ± 0.35 | 2.89 ± 0.09 | 2.2e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| VRR_H_D_SAMECENTER | 49652.7 ± 1863.1 | 48382.6 ± 1404.3 | 21965.1 ± 1854.3 | 5913.7 ± 124.6 | 1.03 ± 0.05 | 2.26 ± 0.21 | **8.40** ± 0.36 | 3.71 ± 0.32 | 2.2e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| VRR_I_P_SAMECENTER | 31954.3 ± 988.3 | 32214.5 ± 693.3 | 16578.2 ± 1236.4 | 3983.1 ± 71.5 | 0.99 ± 0.04 | 1.93 ± 0.16 | **8.02** ± 0.29 | 4.16 ± 0.32 | 2.2e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| VRR_J_S_SAMECENTER | 12785.4 ± 1242.4 | 12928.8 ± 1236.3 | 9441.6 ± 225.1 | 2463.8 ± 109.0 | 0.99 ± 0.13 | 1.35 ± 0.14 | **5.19** ± 0.55 | 3.83 ± 0.19 | 2.3e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| VRR_P_I_SAMECENTER | 30643.9 ± 2082.5 | 30913.4 ± 944.5 | 16529.4 ± 488.3 | 4034.7 ± 60.3 | 0.99 ± 0.07 | 1.85 ± 0.14 | **7.60** ± 0.53 | 4.10 ± 0.14 | 2.2e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| VRR_S_J_SAMECENTER | 11904.6 ± 1510.5 | 13396.6 ± 1723.3 | 9392.9 ± 225.8 | 2487.2 ± 108.7 | 0.89 ± 0.16 | 1.27 ± 0.16 | **4.79** ± 0.64 | 3.78 ± 0.19 | 2.3e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| VRR_D_I_SAMECENTER | 74508.0 ± 2472.1 | 74351.3 ± 1043.2 | 28613.9 ± 1546.7 | 7489.0 ± 157.8 | 1.00 ± 0.04 | 2.60 ± 0.17 | **9.95** ± 0.39 | 3.82 ± 0.22 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| VRR_F_H_SAMECENTER | 96707.7 ± 5565.3 | 95710.5 ± 3898.1 | 34661.8 ± 2129.6 | 10420.6 ± 247.9 | 1.01 ± 0.07 | 2.79 ± 0.23 | **9.28** ± 0.58 | 3.33 ± 0.22 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| VRR_G_G_SAMECENTER | 99383.6 ± 4410.4 | 100968.9 ± 2039.5 | 39803.8 ± 4167.1 | 10280.5 ± 180.3 | 0.98 ± 0.05 | 2.50 ± 0.28 | **9.67** ± 0.46 | 3.87 ± 0.41 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| VRR_H_F_SAMECENTER | 95011.7 ± 2614.9 | 93797.5 ± 2069.6 | 33701.2 ± 1517.3 | 10184.5 ± 299.4 | 1.01 ± 0.04 | 2.82 ± 0.15 | **9.33** ± 0.38 | 3.31 ± 0.18 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| VRR_I_D_SAMECENTER | 71266.6 ± 1456.4 | 73216.4 ± 1718.8 | 28598.0 ± 1258.6 | 7180.4 ± 240.6 | 0.97 ± 0.03 | 2.49 ± 0.12 | **9.93** ± 0.39 | 3.98 ± 0.22 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| VRR_J_P_SAMECENTER | 49651.8 ± 2154.0 | 48326.2 ± 2943.8 | 27520.0 ± 2257.2 | 4721.8 ± 166.0 | 1.03 ± 0.08 | 1.80 ± 0.17 | **10.52** ± 0.59 | 5.83 ± 0.52 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| VRR_K_S_SAMECENTER | 26657.5 ± 1904.8 | 26912.1 ± 670.2 | 14094.3 ± 572.5 | 3413.3 ± 129.6 | 0.99 ± 0.07 | 1.89 ± 0.16 | **7.81** ± 0.63 | 4.13 ± 0.23 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| VRR_P_J_SAMECENTER | 49072.2 ± 900.6 | 47820.9 ± 1648.9 | 25252.0 ± 541.4 | 4770.8 ± 114.6 | 1.03 ± 0.04 | 1.94 ± 0.05 | **10.29** ± 0.31 | 5.29 ± 0.17 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| VRR_S_K_SAMECENTER | 27528.8 ± 1922.6 | 28595.2 ± 1531.4 | 14464.5 ± 625.1 | 3386.6 ± 142.8 | 0.96 ± 0.08 | 1.90 ± 0.16 | **8.13** ± 0.66 | 4.27 ± 0.26 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| HRR_P_P_SAMECENTER | 1905.2 ± 95.5 | 1845.9 ± 86.0 | 2190.5 ± 67.2 | 706.8 ± 29.9 | 1.03 ± 0.07 | 0.87 ± 0.05 | **2.70** ± 0.18 | 3.10 ± 0.16 | 2.3e-16 / 2.2e-16 | 2.3e-16 / 2.7e-16 |
| HRR_D_P_SAMECENTER | 2923.8 ± 77.9 | 2908.4 ± 59.6 | 2528.3 ± 160.4 | 924.2 ± 47.3 | 1.01 ± 0.03 | 1.16 ± 0.08 | **3.16** ± 0.18 | 2.74 ± 0.22 | 1.8e-16 / 2.4e-16 | 1.8e-16 / 2.0e-16 |
| HRR_P_D_SAMECENTER | 2981.3 ± 97.9 | 2903.2 ± 86.6 | 2429.1 ± 91.8 | 938.7 ± 36.6 | 1.03 ± 0.05 | 1.23 ± 0.06 | **3.18** ± 0.16 | 2.59 ± 0.14 | 1.8e-16 / 2.4e-16 | 1.8e-16 / 2.0e-16 |
| HRR_D_D_SAMECENTER | 3929.3 ± 101.9 | 3881.7 ± 133.6 | 3245.5 ± 77.1 | 1577.6 ± 63.5 | 1.01 ± 0.04 | 1.21 ± 0.04 | **2.49** ± 0.12 | 2.06 ± 0.10 | 1.8e-16 / 3.0e-16 | 1.8e-16 / 2.9e-16 |
| HRR_F_P_SAMECENTER | 3853.0 ± 29.0 | 3723.4 ± 132.3 | 3289.6 ± 300.0 | 1510.8 ± 41.1 | 1.03 ± 0.04 | 1.17 ± 0.11 | **2.55** ± 0.07 | 2.18 ± 0.21 | 1.8e-16 / 3.0e-16 | 1.8e-16 / 2.9e-16 |
| HRR_P_F_SAMECENTER | 3986.8 ± 93.2 | 3865.0 ± 132.3 | 3336.0 ± 145.6 | 1539.3 ± 48.3 | 1.03 ± 0.04 | 1.20 ± 0.06 | **2.59** ± 0.10 | 2.17 ± 0.12 | 1.8e-16 / 3.0e-16 | 1.8e-16 / 2.9e-16 |
| HRR_D_F_SAMECENTER | 5838.8 ± 170.5 | 5771.4 ± 206.2 | 5105.9 ± 113.7 | 2185.1 ± 36.5 | 1.01 ± 0.05 | 1.14 ± 0.04 | **2.67** ± 0.09 | 2.34 ± 0.07 | 1.5e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| HRR_F_D_SAMECENTER | 5825.8 ± 109.8 | 5789.2 ± 187.9 | 5117.9 ± 310.3 | 2239.9 ± 78.1 | 1.01 ± 0.04 | 1.14 ± 0.07 | **2.60** ± 0.10 | 2.28 ± 0.16 | 1.5e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| HRR_G_P_SAMECENTER | 5389.5 ± 278.2 | 5367.9 ± 207.1 | 4711.6 ± 383.3 | 1716.4 ± 117.6 | 1.00 ± 0.06 | 1.14 ± 0.11 | **3.14** ± 0.27 | 2.74 ± 0.29 | 1.5e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| HRR_P_G_SAMECENTER | 5497.0 ± 327.4 | 5400.6 ± 174.1 | 4522.1 ± 181.5 | 1757.0 ± 56.7 | 1.02 ± 0.07 | 1.22 ± 0.09 | **3.13** ± 0.21 | 2.57 ± 0.13 | 1.5e-16 / 2.2e-16 | 2.4e-16 / 1.8e-16 |
| HRR_D_G_SAMECENTER | 9523.2 ± 563.1 | 9866.5 ± 203.4 | 7884.2 ± 232.6 | 4313.7 ± 40.2 | 0.97 ± 0.06 | 1.21 ± 0.08 | **2.21** ± 0.13 | 1.83 ± 0.06 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| HRR_F_F_SAMECENTER | 10651.9 ± 648.5 | 10130.1 ± 355.4 | 8052.8 ± 223.0 | 4870.2 ± 137.5 | 1.05 ± 0.07 | 1.32 ± 0.09 | **2.19** ± 0.15 | 1.65 ± 0.07 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| HRR_G_D_SAMECENTER | 9701.9 ± 535.3 | 10001.4 ± 771.3 | 7701.7 ± 228.9 | 4425.6 ± 71.0 | 0.97 ± 0.09 | 1.26 ± 0.08 | **2.19** ± 0.13 | 1.74 ± 0.06 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| HRR_H_P_SAMECENTER | 8876.3 ± 436.8 | 8672.0 ± 201.3 | 6747.0 ± 212.5 | 3159.7 ± 67.4 | 1.02 ± 0.06 | 1.32 ± 0.08 | **2.81** ± 0.15 | 2.14 ± 0.08 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| HRR_P_H_SAMECENTER | 8967.1 ± 634.1 | 9320.1 ± 417.2 | 6795.1 ± 291.9 | 3197.7 ± 67.7 | 0.96 ± 0.08 | 1.32 ± 0.11 | **2.80** ± 0.21 | 2.12 ± 0.10 | 3.5e-16 / 4.5e-16 | 1.8e-16 / 3.0e-16 |
| HRR_D_H_SAMECENTER | 17423.9 ± 1241.3 | 17465.6 ± 1282.2 | 12126.1 ± 251.9 | 6044.3 ± 144.0 | 1.00 ± 0.10 | 1.44 ± 0.11 | **2.88** ± 0.22 | 2.01 ± 0.06 | 2.3e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| HRR_F_G_SAMECENTER | 17296.1 ± 926.9 | 19539.3 ± 802.5 | 13049.1 ± 205.1 | 7053.4 ± 98.2 | 0.89 ± 0.06 | 1.33 ± 0.07 | **2.45** ± 0.14 | 1.85 ± 0.04 | 2.3e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| HRR_G_F_SAMECENTER | 18762.5 ± 1058.2 | 18580.7 ± 835.1 | 13000.1 ± 293.0 | 7114.1 ± 64.9 | 1.01 ± 0.07 | 1.44 ± 0.09 | **2.64** ± 0.15 | 1.83 ± 0.04 | 2.3e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| HRR_H_D_SAMECENTER | 17798.3 ± 1434.2 | 16713.7 ± 827.9 | 11893.0 ± 559.2 | 5930.2 ± 130.9 | 1.06 ± 0.10 | 1.50 ± 0.14 | **3.00** ± 0.25 | 2.01 ± 0.10 | 2.3e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| HRR_I_P_SAMECENTER | 16087.6 ± 459.7 | 16519.1 ± 1008.9 | 10375.2 ± 196.0 | 3989.4 ± 87.5 | 0.97 ± 0.07 | 1.55 ± 0.05 | **4.03** ± 0.15 | 2.60 ± 0.08 | 2.3e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| HRR_P_I_SAMECENTER | 15598.4 ± 506.8 | 14774.6 ± 752.8 | 10412.8 ± 332.8 | 3960.1 ± 69.1 | 1.06 ± 0.06 | 1.50 ± 0.07 | **3.94** ± 0.15 | 2.63 ± 0.10 | 2.3e-16 / 4.9e-16 | 3.0e-16 / 1.9e-16 |
| HRR_D_I_SAMECENTER | 33343.4 ± 3698.0 | 32102.4 ± 2375.3 | 18493.6 ± 349.0 | 7497.6 ± 148.8 | 1.04 ± 0.14 | 1.80 ± 0.20 | **4.45** ± 0.50 | 2.47 ± 0.07 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| HRR_F_H_SAMECENTER | 36174.5 ± 2279.1 | 34770.7 ± 2188.3 | 20419.7 ± 302.4 | 10035.2 ± 55.4 | 1.04 ± 0.09 | 1.77 ± 0.11 | **3.60** ± 0.23 | 2.03 ± 0.03 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| HRR_G_G_SAMECENTER | 35531.7 ± 3724.5 | 34446.9 ± 2380.7 | 20950.1 ± 590.4 | 10071.8 ± 356.2 | 1.03 ± 0.13 | 1.70 ± 0.18 | **3.53** ± 0.39 | 2.08 ± 0.09 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| HRR_H_F_SAMECENTER | 35482.1 ± 2325.0 | 33653.7 ± 2803.0 | 20574.7 ± 452.7 | 9321.3 ± 76.4 | 1.05 ± 0.11 | 1.72 ± 0.12 | **3.81** ± 0.25 | 2.21 ± 0.05 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| HRR_I_D_SAMECENTER | 35627.2 ± 1235.1 | 34725.3 ± 661.8 | 18386.1 ± 591.0 | 7366.9 ± 120.6 | 1.03 ± 0.04 | 1.94 ± 0.09 | **4.84** ± 0.19 | 2.50 ± 0.09 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| HRR_J_P_SAMECENTER | 30513.3 ± 1326.2 | 28960.6 ± 2155.4 | 16146.5 ± 365.5 | 4675.3 ± 208.9 | 1.05 ± 0.09 | 1.89 ± 0.09 | **6.53** ± 0.41 | 3.45 ± 0.17 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |
| HRR_P_J_SAMECENTER | 30920.4 ± 1567.2 | 29138.8 ± 1127.0 | 15935.8 ± 307.6 | 4696.4 ± 67.1 | 1.06 ± 0.07 | 1.94 ± 0.11 | **6.58** ± 0.35 | 3.39 ± 0.08 | 2.7e-16 / 6.5e-16 | 1.8e-16 / 4.4e-16 |

##### clang 22.1.8, float, nprim = 1

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 22.2 ± 0.9 | 21.9 ± 0.8 | 21.8 ± 0.8 | 21.8 ± 0.7 | 1.01 ± 0.06 | 1.02 ± 0.06 | **1.02** ± 0.05 | 1.00 ± 0.05 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_S_P_SAMECENTER | 21.6 ± 1.5 | 21.4 ± 1.3 | 21.3 ± 1.2 | 21.4 ± 1.1 | 1.01 ± 0.09 | 1.02 ± 0.09 | **1.01** ± 0.09 | 0.99 ± 0.08 | 3.2e-08 / 3.2e-08 | 3.2e-08 / 3.2e-08 |
| VRR_D_S_SAMECENTER | 34.1 ± 2.9 | 37.6 ± 2.9 | 32.5 ± 2.8 | 33.1 ± 3.1 | 0.91 ± 0.10 | 1.05 ± 0.13 | **1.03** ± 0.13 | 0.98 ± 0.12 | 4.8e-08 / 4.6e-08 | 4.8e-08 / 4.6e-08 |
| VRR_P_P_SAMECENTER | 42.3 ± 4.9 | 40.8 ± 3.1 | 40.4 ± 1.8 | 40.5 ± 1.1 | 1.04 ± 0.14 | 1.05 ± 0.13 | **1.04** ± 0.12 | 1.00 ± 0.05 | 4.8e-08 / 4.6e-08 | 4.8e-08 / 4.6e-08 |
| VRR_S_D_SAMECENTER | 34.9 ± 1.9 | 37.6 ± 2.5 | 33.6 ± 1.9 | 33.5 ± 2.2 | 0.93 ± 0.08 | 1.04 ± 0.08 | **1.04** ± 0.09 | 1.00 ± 0.09 | 4.8e-08 / 4.6e-08 | 4.8e-08 / 4.6e-08 |
| VRR_D_P_SAMECENTER | 51.8 ± 2.1 | 52.9 ± 3.4 | 53.7 ± 3.3 | 55.0 ± 4.2 | 0.98 ± 0.07 | 0.96 ± 0.07 | **0.94** ± 0.08 | 0.98 ± 0.10 | 9.3e-08 / 9.5e-08 | 9.3e-08 / 9.5e-08 |
| VRR_F_S_SAMECENTER | 64.6 ± 1.4 | 59.8 ± 1.2 | 60.4 ± 1.4 | 62.9 ± 1.0 | 1.08 ± 0.03 | 1.07 ± 0.03 | **1.03** ± 0.03 | 0.96 ± 0.03 | 9.3e-08 / 9.5e-08 | 9.3e-08 / 9.5e-08 |
| VRR_P_D_SAMECENTER | 53.0 ± 1.8 | 53.2 ± 1.1 | 55.6 ± 4.7 | 57.7 ± 2.3 | 1.00 ± 0.04 | 0.95 ± 0.09 | **0.92** ± 0.05 | 0.96 ± 0.09 | 9.3e-08 / 9.5e-08 | 9.3e-08 / 9.5e-08 |
| VRR_S_F_SAMECENTER | 69.4 ± 9.5 | 60.9 ± 3.4 | 60.4 ± 3.1 | 64.2 ± 4.2 | 1.14 ± 0.17 | 1.15 ± 0.17 | **1.08** ± 0.16 | 0.94 ± 0.08 | 9.3e-08 / 9.5e-08 | 9.3e-08 / 9.5e-08 |
| VRR_D_D_SAMECENTER | 106.7 ± 3.3 | 97.4 ± 1.9 | 99.8 ± 2.1 | 101.4 ± 1.9 | 1.10 ± 0.04 | 1.07 ± 0.04 | **1.05** ± 0.04 | 0.98 ± 0.03 | 7.5e-08 / 6.4e-08 | 7.5e-08 / 6.4e-08 |
| VRR_F_P_SAMECENTER | 96.0 ± 1.6 | 90.7 ± 3.9 | 89.4 ± 2.7 | 93.4 ± 5.9 | 1.06 ± 0.05 | 1.07 ± 0.04 | **1.03** ± 0.07 | 0.96 ± 0.07 | 7.5e-08 / 6.4e-08 | 7.5e-08 / 6.4e-08 |
| VRR_G_S_SAMECENTER | 63.5 ± 5.9 | 62.9 ± 11.9 | 59.0 ± 8.0 | 62.6 ± 12.6 | 1.01 ± 0.21 | 1.08 ± 0.18 | **1.01** ± 0.22 | 0.94 ± 0.23 | 7.5e-08 / 6.4e-08 | 7.5e-08 / 6.4e-08 |
| VRR_P_F_SAMECENTER | 92.6 ± 1.8 | 90.3 ± 8.0 | 89.5 ± 7.0 | 94.4 ± 7.8 | 1.03 ± 0.09 | 1.04 ± 0.08 | **0.98** ± 0.08 | 0.95 ± 0.11 | 7.5e-08 / 6.4e-08 | 7.5e-08 / 6.4e-08 |
| VRR_S_G_SAMECENTER | 63.7 ± 5.3 | 63.0 ± 11.0 | 60.8 ± 4.1 | 60.4 ± 4.5 | 1.01 ± 0.20 | 1.05 ± 0.11 | **1.06** ± 0.12 | 1.01 ± 0.10 | 7.5e-08 / 6.4e-08 | 7.5e-08 / 6.4e-08 |
| VRR_D_F_SAMECENTER | 214.6 ± 4.9 | 197.6 ± 5.4 | 198.2 ± 25.0 | 194.6 ± 14.4 | 1.09 ± 0.04 | 1.08 ± 0.14 | **1.10** ± 0.09 | 1.02 ± 0.15 | 8.9e-08 / 4.4e-08 | 8.9e-08 / 4.4e-08 |
| VRR_F_D_SAMECENTER | 223.1 ± 7.8 | 195.5 ± 2.6 | 197.5 ± 15.7 | 195.9 ± 16.6 | 1.14 ± 0.04 | 1.13 ± 0.10 | **1.14** ± 0.10 | 1.01 ± 0.12 | 8.9e-08 / 4.4e-08 | 8.9e-08 / 4.4e-08 |
| VRR_G_P_SAMECENTER | 151.5 ± 11.5 | 144.7 ± 12.0 | 159.0 ± 18.9 | 156.8 ± 17.3 | 1.05 ± 0.12 | 0.95 ± 0.13 | **0.97** ± 0.13 | 1.01 ± 0.16 | 8.9e-08 / 4.4e-08 | 8.9e-08 / 4.4e-08 |
| VRR_H_S_SAMECENTER | 102.3 ± 9.4 | 118.8 ± 19.1 | 110.3 ± 18.8 | 98.1 ± 10.9 | 0.86 ± 0.16 | 0.93 ± 0.18 | **1.04** ± 0.15 | 1.12 ± 0.23 | 8.9e-08 / 4.4e-08 | 8.9e-08 / 4.4e-08 |
| VRR_P_G_SAMECENTER | 145.3 ± 2.8 | 135.5 ± 1.6 | 151.7 ± 11.7 | 146.3 ± 10.4 | 1.07 ± 0.02 | 0.96 ± 0.08 | **0.99** ± 0.07 | 1.04 ± 0.11 | 8.9e-08 / 4.4e-08 | 8.9e-08 / 4.4e-08 |
| VRR_S_H_SAMECENTER | 111.3 ± 12.3 | 121.4 ± 12.8 | 111.8 ± 15.6 | 103.5 ± 12.6 | 0.92 ± 0.14 | 1.00 ± 0.18 | **1.08** ± 0.18 | 1.08 ± 0.20 | 8.9e-08 / 4.4e-08 | 8.9e-08 / 4.4e-08 |
| VRR_D_G_SAMECENTER | 460.1 ± 20.6 | 447.8 ± 11.6 | 374.1 ± 21.2 | 374.8 ± 17.5 | 1.03 ± 0.05 | 1.23 ± 0.09 | **1.23** ± 0.08 | 1.00 ± 0.07 | 1.3e-07 / 9.7e-08 | 1.3e-07 / 9.7e-08 |
| VRR_F_F_SAMECENTER | 505.5 ± 2.4 | 500.5 ± 6.9 | 435.2 ± 9.2 | 424.8 ± 7.7 | 1.01 ± 0.01 | 1.16 ± 0.03 | **1.19** ± 0.02 | 1.02 ± 0.03 | 1.3e-07 / 9.7e-08 | 1.3e-07 / 9.7e-08 |
| VRR_G_D_SAMECENTER | 464.1 ± 17.8 | 455.7 ± 7.4 | 377.6 ± 13.1 | 367.3 ± 13.5 | 1.02 ± 0.04 | 1.23 ± 0.06 | **1.26** ± 0.07 | 1.03 ± 0.05 | 1.3e-07 / 9.7e-08 | 1.3e-07 / 9.7e-08 |
| VRR_H_P_SAMECENTER | 355.2 ± 19.2 | 322.3 ± 10.6 | 253.1 ± 13.0 | 252.5 ± 8.9 | 1.10 ± 0.07 | 1.40 ± 0.10 | **1.41** ± 0.09 | 1.00 ± 0.06 | 1.3e-07 / 9.7e-08 | 1.3e-07 / 9.7e-08 |
| VRR_I_S_SAMECENTER | 198.1 ± 53.8 | 176.3 ± 18.6 | 233.8 ± 43.1 | 204.7 ± 48.5 | 1.12 ± 0.33 | 0.85 ± 0.28 | **0.97** ± 0.35 | 1.14 ± 0.34 | 1.3e-07 / 9.7e-08 | 1.3e-07 / 9.7e-08 |
| VRR_P_H_SAMECENTER | 367.3 ± 23.7 | 319.5 ± 7.9 | 249.4 ± 19.9 | 246.8 ± 12.0 | 1.15 ± 0.08 | 1.47 ± 0.15 | **1.49** ± 0.12 | 1.01 ± 0.09 | 1.3e-07 / 9.7e-08 | 1.3e-07 / 9.7e-08 |
| VRR_S_I_SAMECENTER | 198.5 ± 22.8 | 174.8 ± 19.9 | 241.5 ± 45.8 | 200.6 ± 29.1 | 1.14 ± 0.18 | 0.82 ± 0.18 | **0.99** ± 0.18 | 1.20 ± 0.29 | 1.3e-07 / 9.7e-08 | 1.3e-07 / 9.7e-08 |
| VRR_D_H_SAMECENTER | 865.9 ± 47.5 | 815.5 ± 23.5 | 791.8 ± 64.9 | 755.7 ± 26.2 | 1.06 ± 0.07 | 1.09 ± 0.11 | **1.15** ± 0.07 | 1.05 ± 0.09 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_F_G_SAMECENTER | 983.5 ± 38.1 | 977.3 ± 33.3 | 905.5 ± 41.9 | 908.3 ± 48.2 | 1.01 ± 0.05 | 1.09 ± 0.07 | **1.08** ± 0.07 | 1.00 ± 0.07 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_G_F_SAMECENTER | 984.2 ± 39.9 | 975.8 ± 13.2 | 914.9 ± 39.5 | 894.9 ± 23.1 | 1.01 ± 0.04 | 1.08 ± 0.06 | **1.10** ± 0.05 | 1.02 ± 0.05 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_H_D_SAMECENTER | 815.5 ± 16.1 | 823.5 ± 25.2 | 762.1 ± 7.4 | 798.5 ± 59.3 | 0.99 ± 0.04 | 1.07 ± 0.02 | **1.02** ± 0.08 | 0.95 ± 0.07 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_I_P_SAMECENTER | 566.6 ± 54.1 | 552.5 ± 39.9 | 555.2 ± 34.7 | 585.1 ± 70.8 | 1.03 ± 0.12 | 1.02 ± 0.12 | **0.97** ± 0.15 | 0.95 ± 0.13 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_J_S_SAMECENTER | 458.3 ± 33.3 | 496.4 ± 17.4 | 362.8 ± 25.5 | 372.3 ± 14.8 | 0.92 ± 0.07 | 1.26 ± 0.13 | **1.23** ± 0.10 | 0.97 ± 0.08 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_P_I_SAMECENTER | 598.1 ± 55.1 | 548.2 ± 27.9 | 564.6 ± 32.0 | 597.7 ± 74.7 | 1.09 ± 0.11 | 1.06 ± 0.11 | **1.00** ± 0.16 | 0.94 ± 0.13 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_S_J_SAMECENTER | 437.0 ± 46.5 | 471.9 ± 72.3 | 330.2 ± 45.1 | 352.0 ± 56.2 | 0.93 ± 0.17 | 1.32 ± 0.23 | **1.24** ± 0.24 | 0.94 ± 0.20 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.5e-07 |
| VRR_D_I_SAMECENTER | 1439.8 ± 66.2 | 1485.7 ± 91.8 | 1467.8 ± 119.4 | 1424.9 ± 95.4 | 0.97 ± 0.07 | 0.98 ± 0.09 | **1.01** ± 0.08 | 1.03 ± 0.11 | 7.7e-08 / 1.5e-07 | 8.1e-08 / 1.5e-07 |
| VRR_F_H_SAMECENTER | 1682.8 ± 33.7 | 1650.3 ± 103.2 | 1855.9 ± 74.6 | 1825.8 ± 108.9 | 1.02 ± 0.07 | 0.91 ± 0.04 | **0.92** ± 0.06 | 1.02 ± 0.07 | 7.7e-08 / 1.5e-07 | 8.1e-08 / 1.5e-07 |
| VRR_G_G_SAMECENTER | 1763.7 ± 86.7 | 1720.1 ± 63.2 | 1722.9 ± 88.7 | 1713.9 ± 96.1 | 1.03 ± 0.06 | 1.02 ± 0.07 | **1.03** ± 0.08 | 1.01 ± 0.08 | 7.7e-08 / 1.5e-07 | 8.1e-08 / 1.5e-07 |
| VRR_H_F_SAMECENTER | 1617.4 ± 63.7 | 1682.7 ± 63.3 | 1681.9 ± 65.2 | 1675.9 ± 40.2 | 0.96 ± 0.05 | 0.96 ± 0.05 | **0.97** ± 0.04 | 1.00 ± 0.05 | 7.7e-08 / 1.5e-07 | 8.1e-08 / 1.5e-07 |
| VRR_I_D_SAMECENTER | 1496.1 ± 71.1 | 1528.5 ± 193.1 | 1448.2 ± 60.2 | 1377.8 ± 36.9 | 0.98 ± 0.13 | 1.03 ± 0.07 | **1.09** ± 0.06 | 1.05 ± 0.05 | 7.7e-08 / 1.5e-07 | 8.1e-08 / 1.5e-07 |
| VRR_J_P_SAMECENTER | 1148.2 ± 82.7 | 1054.3 ± 65.2 | 1117.1 ± 57.3 | 1165.1 ± 70.9 | 1.09 ± 0.10 | 1.03 ± 0.09 | **0.99** ± 0.09 | 0.96 ± 0.08 | 7.7e-08 / 1.5e-07 | 8.1e-08 / 1.5e-07 |
| VRR_K_S_SAMECENTER | 906.0 ± 75.4 | 978.4 ± 47.7 | 396.4 ± 17.2 | 407.2 ± 18.1 | 0.93 ± 0.09 | 2.29 ± 0.21 | **2.22** ± 0.21 | 0.97 ± 0.06 | 7.7e-08 / 1.5e-07 | 9.2e-08 / 8.7e-08 |
| VRR_P_J_SAMECENTER | 1116.4 ± 89.1 | 1066.8 ± 76.9 | 1161.6 ± 100.7 | 1059.5 ± 153.7 | 1.05 ± 0.11 | 0.96 ± 0.11 | **1.05** ± 0.17 | 1.10 ± 0.19 | 7.7e-08 / 1.5e-07 | 8.1e-08 / 1.5e-07 |
| VRR_S_K_SAMECENTER | 894.0 ± 68.7 | 943.4 ± 46.8 | 382.4 ± 14.7 | 398.0 ± 21.2 | 0.95 ± 0.09 | 2.34 ± 0.20 | **2.25** ± 0.21 | 0.96 ± 0.06 | 7.7e-08 / 1.5e-07 | 9.2e-08 / 8.7e-08 |
| HRR_P_P_SAMECENTER | 55.4 ± 1.9 | 54.1 ± 2.9 | 52.8 ± 0.7 | 48.1 ± 2.7 | 1.02 ± 0.07 | 1.05 ± 0.04 | **1.15** ± 0.08 | 1.10 ± 0.06 | 4.8e-08 / 4.6e-08 | 4.8e-08 / 4.6e-08 |
| HRR_D_P_SAMECENTER | 134.1 ± 6.7 | 129.8 ± 7.4 | 118.9 ± 4.0 | 83.1 ± 2.6 | 1.03 ± 0.08 | 1.13 ± 0.07 | **1.61** ± 0.09 | 1.43 ± 0.07 | 9.3e-08 / 9.5e-08 | 7.6e-08 / 3.1e-08 |
| HRR_P_D_SAMECENTER | 131.2 ± 5.5 | 129.5 ± 4.0 | 120.9 ± 2.7 | 81.6 ± 3.3 | 1.01 ± 0.05 | 1.08 ± 0.05 | **1.61** ± 0.09 | 1.48 ± 0.07 | 9.3e-08 / 9.5e-08 | 7.6e-08 / 3.1e-08 |
| HRR_D_D_SAMECENTER | 213.7 ± 5.7 | 219.6 ± 7.1 | 177.7 ± 19.3 | 136.4 ± 2.1 | 0.97 ± 0.04 | 1.20 ± 0.13 | **1.57** ± 0.05 | 1.30 ± 0.14 | 7.5e-08 / 6.4e-08 | 8.0e-08 / 7.6e-08 |
| HRR_F_P_SAMECENTER | 194.4 ± 11.8 | 195.2 ± 7.1 | 149.9 ± 10.9 | 119.4 ± 5.6 | 1.00 ± 0.07 | 1.30 ± 0.12 | **1.63** ± 0.12 | 1.26 ± 0.11 | 7.5e-08 / 6.4e-08 | 8.0e-08 / 7.6e-08 |
| HRR_P_F_SAMECENTER | 201.7 ± 6.8 | 198.7 ± 12.6 | 156.6 ± 10.8 | 119.3 ± 1.6 | 1.01 ± 0.07 | 1.29 ± 0.10 | **1.69** ± 0.06 | 1.31 ± 0.09 | 7.5e-08 / 6.4e-08 | 8.0e-08 / 7.6e-08 |
| HRR_D_F_SAMECENTER | 348.9 ± 6.6 | 340.6 ± 8.3 | 285.0 ± 10.9 | 226.0 ± 15.3 | 1.02 ± 0.03 | 1.22 ± 0.05 | **1.54** ± 0.11 | 1.26 ± 0.10 | 8.9e-08 / 4.4e-08 | 7.6e-08 / 1.0e-07 |
| HRR_F_D_SAMECENTER | 354.3 ± 7.4 | 353.3 ± 10.7 | 291.1 ± 10.4 | 222.2 ± 4.6 | 1.00 ± 0.04 | 1.22 ± 0.05 | **1.59** ± 0.05 | 1.31 ± 0.05 | 8.9e-08 / 4.4e-08 | 7.6e-08 / 1.0e-07 |
| HRR_G_P_SAMECENTER | 282.9 ± 16.9 | 283.5 ± 13.7 | 271.2 ± 24.3 | 170.8 ± 3.4 | 1.00 ± 0.08 | 1.04 ± 0.11 | **1.66** ± 0.10 | 1.59 ± 0.15 | 8.9e-08 / 4.4e-08 | 7.6e-08 / 1.0e-07 |
| HRR_P_G_SAMECENTER | 263.8 ± 8.8 | 274.7 ± 5.6 | 230.7 ± 3.6 | 189.9 ± 31.5 | 0.96 ± 0.04 | 1.14 ± 0.04 | **1.39** ± 0.24 | 1.21 ± 0.20 | 8.9e-08 / 4.4e-08 | 7.6e-08 / 1.0e-07 |
| HRR_D_G_SAMECENTER | 646.7 ± 44.1 | 622.4 ± 19.9 | 557.6 ± 5.2 | 399.2 ± 20.4 | 1.04 ± 0.08 | 1.16 ± 0.08 | **1.62** ± 0.14 | 1.40 ± 0.07 | 1.3e-07 / 9.7e-08 | 1.0e-07 / 1.2e-07 |
| HRR_F_F_SAMECENTER | 657.4 ± 27.4 | 659.8 ± 27.0 | 674.4 ± 72.9 | 491.6 ± 34.7 | 1.00 ± 0.06 | 0.97 ± 0.11 | **1.34** ± 0.11 | 1.37 ± 0.18 | 1.3e-07 / 9.7e-08 | 1.0e-07 / 1.2e-07 |
| HRR_G_D_SAMECENTER | 643.6 ± 14.9 | 630.8 ± 27.7 | 567.6 ± 6.7 | 386.6 ± 6.7 | 1.02 ± 0.05 | 1.13 ± 0.03 | **1.66** ± 0.05 | 1.47 ± 0.03 | 1.3e-07 / 9.7e-08 | 1.0e-07 / 1.2e-07 |
| HRR_H_P_SAMECENTER | 488.0 ± 35.0 | 474.8 ± 35.4 | 401.3 ± 16.2 | 286.7 ± 26.3 | 1.03 ± 0.11 | 1.22 ± 0.10 | **1.70** ± 0.20 | 1.40 ± 0.14 | 1.3e-07 / 9.7e-08 | 1.0e-07 / 1.2e-07 |
| HRR_P_H_SAMECENTER | 450.3 ± 7.3 | 439.7 ± 20.2 | 403.3 ± 14.0 | 275.2 ± 16.5 | 1.02 ± 0.05 | 1.12 ± 0.04 | **1.64** ± 0.10 | 1.47 ± 0.10 | 1.3e-07 / 9.7e-08 | 1.0e-07 / 1.2e-07 |
| HRR_D_H_SAMECENTER | 1047.1 ± 78.8 | 1018.1 ± 82.7 | 937.1 ± 8.3 | 668.6 ± 12.9 | 1.03 ± 0.11 | 1.12 ± 0.08 | **1.57** ± 0.12 | 1.40 ± 0.03 | 1.2e-07 / 1.5e-07 | 9.5e-08 / 5.2e-08 |
| HRR_F_G_SAMECENTER | 1121.7 ± 67.4 | 1097.0 ± 66.2 | 1086.3 ± 16.0 | 829.9 ± 7.5 | 1.02 ± 0.09 | 1.03 ± 0.06 | **1.35** ± 0.08 | 1.31 ± 0.02 | 1.2e-07 / 1.5e-07 | 9.5e-08 / 5.2e-08 |
| HRR_G_F_SAMECENTER | 1139.8 ± 71.3 | 1137.1 ± 55.0 | 1096.3 ± 21.5 | 833.9 ± 36.2 | 1.00 ± 0.08 | 1.04 ± 0.07 | **1.37** ± 0.10 | 1.31 ± 0.06 | 1.2e-07 / 1.5e-07 | 9.5e-08 / 5.2e-08 |
| HRR_H_D_SAMECENTER | 1036.9 ± 66.8 | 1012.3 ± 70.3 | 935.8 ± 11.3 | 675.9 ± 30.9 | 1.02 ± 0.10 | 1.11 ± 0.07 | **1.53** ± 0.12 | 1.38 ± 0.07 | 1.2e-07 / 1.5e-07 | 9.5e-08 / 5.2e-08 |
| HRR_I_P_SAMECENTER | 897.5 ± 32.1 | 795.9 ± 47.1 | 657.6 ± 22.1 | 416.4 ± 19.5 | 1.13 ± 0.08 | 1.36 ± 0.07 | **2.16** ± 0.13 | 1.58 ± 0.09 | 1.2e-07 / 1.5e-07 | 9.5e-08 / 5.2e-08 |
| HRR_P_I_SAMECENTER | 939.1 ± 23.5 | 809.1 ± 64.1 | 645.8 ± 14.9 | 417.3 ± 12.8 | 1.16 ± 0.10 | 1.45 ± 0.05 | **2.25** ± 0.09 | 1.55 ± 0.06 | 1.2e-07 / 1.5e-07 | 9.5e-08 / 5.2e-08 |
| HRR_D_I_SAMECENTER | 1801.1 ± 112.2 | 1854.2 ± 38.5 | 1283.3 ± 12.1 | 920.7 ± 5.7 | 0.97 ± 0.06 | 1.40 ± 0.09 | **1.96** ± 0.12 | 1.39 ± 0.02 | 7.7e-08 / 1.5e-07 | 8.0e-08 / 9.5e-08 |
| HRR_F_H_SAMECENTER | 2060.4 ± 115.7 | 2078.7 ± 66.2 | 1539.7 ± 62.3 | 1273.5 ± 35.2 | 0.99 ± 0.06 | 1.34 ± 0.09 | **1.62** ± 0.10 | 1.21 ± 0.06 | 7.7e-08 / 1.5e-07 | 8.0e-08 / 9.5e-08 |
| HRR_G_G_SAMECENTER | 2321.9 ± 642.5 | 2063.8 ± 149.0 | 1642.0 ± 119.0 | 1832.3 ± 50.0 | 1.13 ± 0.32 | 1.41 ± 0.40 | **1.27** ± 0.35 | 0.90 ± 0.07 | 7.7e-08 / 1.5e-07 | 8.0e-08 / 9.5e-08 |
| HRR_H_F_SAMECENTER | 2074.8 ± 79.7 | 1979.5 ± 135.5 | 1512.6 ± 28.2 | 1196.2 ± 14.9 | 1.05 ± 0.08 | 1.37 ± 0.06 | **1.73** ± 0.07 | 1.26 ± 0.03 | 7.7e-08 / 1.5e-07 | 8.0e-08 / 9.5e-08 |
| HRR_I_D_SAMECENTER | 1782.4 ± 89.6 | 1822.0 ± 99.3 | 1293.5 ± 32.5 | 915.3 ± 16.2 | 0.98 ± 0.07 | 1.38 ± 0.08 | **1.95** ± 0.10 | 1.41 ± 0.04 | 7.7e-08 / 1.5e-07 | 8.0e-08 / 9.5e-08 |
| HRR_J_P_SAMECENTER | 1496.4 ± 49.5 | 1469.2 ± 120.6 | 945.0 ± 5.3 | 675.9 ± 6.7 | 1.02 ± 0.09 | 1.58 ± 0.05 | **2.21** ± 0.08 | 1.40 ± 0.02 | 7.7e-08 / 1.5e-07 | 8.0e-08 / 9.5e-08 |
| HRR_P_J_SAMECENTER | 1502.5 ± 77.2 | 1499.7 ± 130.3 | 946.2 ± 12.3 | 853.6 ± 36.4 | 1.00 ± 0.10 | 1.59 ± 0.08 | **1.76** ± 0.12 | 1.11 ± 0.05 | 7.7e-08 / 1.5e-07 | 8.0e-08 / 9.5e-08 |

##### clang 22.1.8, float, nprim = 2

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 47.2 ± 0.4 | 47.1 ± 0.5 | 47.3 ± 0.5 | 36.7 ± 0.8 | 1.00 ± 0.01 | 1.00 ± 0.01 | **1.29** ± 0.03 | 1.29 ± 0.03 | 3.9e-08 / 3.8e-08 | 6.1e-08 / 7.5e-08 |
| VRR_S_P_SAMECENTER | 45.1 ± 4.0 | 45.7 ± 4.4 | 46.3 ± 4.9 | 36.6 ± 0.5 | 0.99 ± 0.13 | 0.98 ± 0.13 | **1.23** ± 0.11 | 1.26 ± 0.13 | 3.9e-08 / 3.8e-08 | 6.1e-08 / 7.5e-08 |
| VRR_D_S_SAMECENTER | 72.3 ± 6.6 | 74.6 ± 7.6 | 69.1 ± 7.2 | 60.2 ± 3.7 | 0.97 ± 0.13 | 1.05 ± 0.15 | **1.20** ± 0.13 | 1.15 ± 0.14 | 7.4e-08 / 1.1e-07 | 7.0e-08 / 1.2e-07 |
| VRR_P_P_SAMECENTER | 92.4 ± 3.5 | 88.8 ± 4.0 | 87.9 ± 3.8 | 67.0 ± 3.5 | 1.04 ± 0.06 | 1.05 ± 0.06 | **1.38** ± 0.09 | 1.31 ± 0.09 | 7.4e-08 / 1.1e-07 | 7.0e-08 / 1.2e-07 |
| VRR_S_D_SAMECENTER | 74.3 ± 4.1 | 74.8 ± 4.7 | 69.5 ± 4.3 | 60.0 ± 2.1 | 0.99 ± 0.08 | 1.07 ± 0.09 | **1.24** ± 0.08 | 1.16 ± 0.08 | 7.4e-08 / 1.1e-07 | 7.0e-08 / 1.2e-07 |
| VRR_D_P_SAMECENTER | 134.4 ± 10.4 | 142.6 ± 10.8 | 139.1 ± 8.7 | 94.3 ± 1.6 | 0.94 ± 0.10 | 0.97 ± 0.10 | **1.42** ± 0.11 | 1.47 ± 0.10 | 8.9e-08 / 1.1e-07 | 9.7e-08 / 1.0e-07 |
| VRR_F_S_SAMECENTER | 126.3 ± 4.4 | 124.6 ± 3.9 | 123.2 ± 3.4 | 71.9 ± 4.8 | 1.01 ± 0.05 | 1.03 ± 0.05 | **1.76** ± 0.13 | 1.71 ± 0.12 | 8.9e-08 / 1.1e-07 | 9.7e-08 / 1.0e-07 |
| VRR_P_D_SAMECENTER | 134.3 ± 6.4 | 136.1 ± 6.9 | 137.4 ± 5.5 | 96.2 ± 2.8 | 0.99 ± 0.07 | 0.98 ± 0.06 | **1.40** ± 0.08 | 1.43 ± 0.07 | 8.9e-08 / 1.1e-07 | 9.7e-08 / 1.0e-07 |
| VRR_S_F_SAMECENTER | 125.2 ± 5.9 | 124.7 ± 8.0 | 124.2 ± 7.3 | 70.4 ± 4.1 | 1.00 ± 0.08 | 1.01 ± 0.08 | **1.78** ± 0.13 | 1.76 ± 0.15 | 8.9e-08 / 1.1e-07 | 9.7e-08 / 1.0e-07 |
| VRR_D_D_SAMECENTER | 267.8 ± 22.0 | 265.8 ± 16.8 | 264.7 ± 18.1 | 174.1 ± 3.6 | 1.01 ± 0.10 | 1.01 ± 0.11 | **1.54** ± 0.13 | 1.52 ± 0.11 | 7.5e-08 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_F_P_SAMECENTER | 230.8 ± 17.7 | 231.5 ± 18.9 | 233.6 ± 17.6 | 160.8 ± 3.6 | 1.00 ± 0.11 | 0.99 ± 0.11 | **1.44** ± 0.11 | 1.45 ± 0.11 | 7.5e-08 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_G_S_SAMECENTER | 137.0 ± 8.3 | 139.9 ± 9.2 | 138.5 ± 6.4 | 116.6 ± 11.3 | 0.98 ± 0.09 | 0.99 ± 0.08 | **1.18** ± 0.13 | 1.19 ± 0.13 | 7.1e-08 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_P_F_SAMECENTER | 239.7 ± 16.0 | 240.6 ± 21.0 | 240.4 ± 20.0 | 159.5 ± 2.3 | 1.00 ± 0.11 | 1.00 ± 0.11 | **1.50** ± 0.10 | 1.51 ± 0.13 | 7.5e-08 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_S_G_SAMECENTER | 134.5 ± 7.9 | 141.1 ± 19.5 | 130.8 ± 7.9 | 110.4 ± 2.0 | 0.95 ± 0.14 | 1.03 ± 0.09 | **1.22** ± 0.08 | 1.18 ± 0.08 | 7.1e-08 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| VRR_D_F_SAMECENTER | 524.6 ± 23.1 | 514.4 ± 18.0 | 533.7 ± 44.9 | 262.5 ± 8.3 | 1.02 ± 0.06 | 0.98 ± 0.09 | **2.00** ± 0.11 | 2.03 ± 0.18 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| VRR_F_D_SAMECENTER | 528.1 ± 41.0 | 507.2 ± 33.8 | 535.3 ± 39.0 | 266.1 ± 3.8 | 1.04 ± 0.11 | 0.99 ± 0.11 | **1.98** ± 0.16 | 2.01 ± 0.15 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| VRR_G_P_SAMECENTER | 397.9 ± 42.8 | 383.0 ± 36.6 | 412.0 ± 39.1 | 226.9 ± 17.2 | 1.04 ± 0.15 | 0.97 ± 0.14 | **1.75** ± 0.23 | 1.82 ± 0.22 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| VRR_H_S_SAMECENTER | 219.6 ± 12.9 | 242.6 ± 13.7 | 238.4 ± 22.6 | 150.0 ± 11.5 | 0.91 ± 0.07 | 0.92 ± 0.10 | **1.46** ± 0.14 | 1.59 ± 0.19 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| VRR_P_G_SAMECENTER | 364.9 ± 24.4 | 365.0 ± 17.2 | 384.1 ± 13.2 | 214.9 ± 1.3 | 1.00 ± 0.08 | 0.95 ± 0.07 | **1.70** ± 0.11 | 1.79 ± 0.06 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| VRR_S_H_SAMECENTER | 236.0 ± 20.9 | 260.7 ± 30.1 | 245.1 ± 20.9 | 147.4 ± 5.2 | 0.91 ± 0.13 | 0.96 ± 0.12 | **1.60** ± 0.15 | 1.66 ± 0.15 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| VRR_D_G_SAMECENTER | 1059.5 ± 86.1 | 1115.1 ± 24.8 | 887.6 ± 30.5 | 471.3 ± 13.8 | 0.95 ± 0.08 | 1.19 ± 0.11 | **2.25** ± 0.19 | 1.88 ± 0.08 | 7.7e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| VRR_F_F_SAMECENTER | 1284.3 ± 25.4 | 1238.2 ± 53.1 | 1032.6 ± 17.4 | 534.8 ± 11.8 | 1.04 ± 0.05 | 1.24 ± 0.03 | **2.40** ± 0.07 | 1.93 ± 0.05 | 7.7e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| VRR_G_D_SAMECENTER | 1107.7 ± 47.2 | 1141.7 ± 30.2 | 906.3 ± 20.9 | 467.3 ± 15.2 | 0.97 ± 0.05 | 1.22 ± 0.06 | **2.37** ± 0.13 | 1.94 ± 0.08 | 7.7e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| VRR_H_P_SAMECENTER | 880.1 ± 23.4 | 867.3 ± 28.9 | 652.9 ± 43.5 | 324.4 ± 10.5 | 1.01 ± 0.04 | 1.35 ± 0.10 | **2.71** ± 0.11 | 2.01 ± 0.15 | 7.7e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| VRR_I_S_SAMECENTER | 434.7 ± 59.7 | 434.8 ± 53.1 | 436.3 ± 54.4 | 233.2 ± 5.3 | 1.00 ± 0.18 | 1.00 ± 0.18 | **1.86** ± 0.26 | 1.87 ± 0.24 | 8.2e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| VRR_P_H_SAMECENTER | 876.7 ± 61.4 | 837.7 ± 36.4 | 630.5 ± 40.0 | 334.5 ± 20.3 | 1.05 ± 0.09 | 1.39 ± 0.13 | **2.62** ± 0.24 | 1.89 ± 0.17 | 7.7e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| VRR_S_I_SAMECENTER | 427.5 ± 35.6 | 424.4 ± 42.1 | 443.0 ± 64.5 | 231.8 ± 6.5 | 1.01 ± 0.13 | 0.97 ± 0.16 | **1.84** ± 0.16 | 1.91 ± 0.28 | 8.2e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| VRR_D_H_SAMECENTER | 2005.2 ± 42.1 | 1945.1 ± 51.1 | 1899.8 ± 87.4 | 747.6 ± 23.1 | 1.03 ± 0.03 | 1.06 ± 0.05 | **2.68** ± 0.10 | 2.54 ± 0.14 | 9.8e-08 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| VRR_F_G_SAMECENTER | 2159.3 ± 63.5 | 2109.0 ± 53.9 | 2097.0 ± 100.2 | 889.2 ± 9.5 | 1.02 ± 0.04 | 1.03 ± 0.06 | **2.43** ± 0.08 | 2.36 ± 0.12 | 9.8e-08 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| VRR_G_F_SAMECENTER | 2183.4 ± 104.7 | 2162.4 ± 49.6 | 2144.0 ± 45.0 | 888.4 ± 15.3 | 1.01 ± 0.05 | 1.02 ± 0.05 | **2.46** ± 0.13 | 2.41 ± 0.07 | 9.8e-08 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| VRR_H_D_SAMECENTER | 1793.4 ± 34.4 | 1854.5 ± 64.9 | 1856.6 ± 61.8 | 734.0 ± 17.0 | 0.97 ± 0.04 | 0.97 ± 0.04 | **2.44** ± 0.07 | 2.53 ± 0.10 | 9.8e-08 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| VRR_I_P_SAMECENTER | 1350.7 ± 93.5 | 1389.5 ± 79.9 | 1353.3 ± 88.2 | 472.6 ± 17.7 | 0.97 ± 0.09 | 1.00 ± 0.09 | **2.86** ± 0.23 | 2.86 ± 0.22 | 9.8e-08 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| VRR_J_S_SAMECENTER | 979.2 ± 77.2 | 1030.7 ± 30.7 | 768.5 ± 13.9 | 330.2 ± 6.1 | 0.95 ± 0.08 | 1.27 ± 0.10 | **2.97** ± 0.24 | 2.33 ± 0.06 | 1.2e-07 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| VRR_P_I_SAMECENTER | 1441.2 ± 82.4 | 1405.4 ± 44.2 | 1396.3 ± 86.1 | 477.8 ± 21.9 | 1.03 ± 0.07 | 1.03 ± 0.09 | **3.02** ± 0.22 | 2.92 ± 0.22 | 9.8e-08 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| VRR_S_J_SAMECENTER | 927.0 ± 94.1 | 957.5 ± 115.0 | 699.1 ± 81.1 | 324.0 ± 10.0 | 0.97 ± 0.15 | 1.33 ± 0.20 | **2.86** ± 0.30 | 2.16 ± 0.26 | 1.2e-07 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| VRR_D_I_SAMECENTER | 3185.3 ± 101.8 | 3260.7 ± 104.2 | 2940.5 ± 233.7 | 1049.0 ± 15.7 | 0.98 ± 0.04 | 1.08 ± 0.09 | **3.04** ± 0.11 | 2.80 ± 0.23 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_F_H_SAMECENTER | 3719.8 ± 68.8 | 3584.3 ± 99.1 | 3594.1 ± 147.4 | 1384.1 ± 9.7 | 1.04 ± 0.03 | 1.03 ± 0.05 | **2.69** ± 0.05 | 2.60 ± 0.11 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_G_G_SAMECENTER | 3815.0 ± 192.1 | 3850.2 ± 426.9 | 3516.2 ± 115.4 | 1419.2 ± 21.4 | 0.99 ± 0.12 | 1.08 ± 0.07 | **2.69** ± 0.14 | 2.48 ± 0.09 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_H_F_SAMECENTER | 3436.7 ± 280.7 | 3742.8 ± 409.0 | 3342.7 ± 162.4 | 1325.2 ± 22.4 | 0.92 ± 0.13 | 1.03 ± 0.10 | **2.59** ± 0.22 | 2.52 ± 0.13 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_I_D_SAMECENTER | 3347.1 ± 102.0 | 3299.7 ± 250.1 | 3043.6 ± 113.7 | 1061.8 ± 16.0 | 1.01 ± 0.08 | 1.10 ± 0.05 | **3.15** ± 0.11 | 2.87 ± 0.12 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_J_P_SAMECENTER | 2648.3 ± 50.7 | 2383.0 ± 82.9 | 2169.0 ± 90.6 | 738.1 ± 10.1 | 1.11 ± 0.04 | 1.22 ± 0.06 | **3.59** ± 0.08 | 2.94 ± 0.13 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_K_S_SAMECENTER | 1854.6 ± 191.6 | 1939.2 ± 126.9 | 877.7 ± 36.9 | 487.5 ± 9.3 | 0.96 ± 0.12 | 2.11 ± 0.24 | **3.80** ± 0.40 | 1.80 ± 0.08 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_P_J_SAMECENTER | 2680.5 ± 209.3 | 2533.3 ± 70.7 | 2272.9 ± 105.7 | 734.8 ± 13.5 | 1.06 ± 0.09 | 1.18 ± 0.11 | **3.65** ± 0.29 | 3.09 ± 0.15 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| VRR_S_K_SAMECENTER | 1793.1 ± 125.5 | 1840.6 ± 85.6 | 843.0 ± 38.1 | 494.3 ± 8.9 | 0.97 ± 0.08 | 2.13 ± 0.18 | **3.63** ± 0.26 | 1.71 ± 0.08 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| HRR_P_P_SAMECENTER | 99.3 ± 5.7 | 95.6 ± 5.3 | 86.6 ± 5.3 | 66.8 ± 3.2 | 1.04 ± 0.08 | 1.15 ± 0.10 | **1.49** ± 0.11 | 1.30 ± 0.10 | 7.4e-08 / 1.1e-07 | 7.0e-08 / 1.2e-07 |
| HRR_D_P_SAMECENTER | 190.2 ± 7.9 | 194.0 ± 7.4 | 163.2 ± 4.9 | 91.7 ± 4.5 | 0.98 ± 0.06 | 1.17 ± 0.06 | **2.07** ± 0.13 | 1.78 ± 0.10 | 8.9e-08 / 1.1e-07 | 9.7e-08 / 1.0e-07 |
| HRR_P_D_SAMECENTER | 194.9 ± 4.3 | 190.6 ± 8.1 | 162.3 ± 6.0 | 94.4 ± 2.7 | 1.02 ± 0.05 | 1.20 ± 0.05 | **2.07** ± 0.07 | 1.72 ± 0.08 | 8.9e-08 / 1.1e-07 | 9.7e-08 / 1.0e-07 |
| HRR_D_D_SAMECENTER | 303.0 ± 15.4 | 307.7 ± 9.1 | 238.7 ± 3.0 | 169.3 ± 5.5 | 0.98 ± 0.06 | 1.27 ± 0.07 | **1.79** ± 0.11 | 1.41 ± 0.05 | 7.1e-08 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| HRR_F_P_SAMECENTER | 286.3 ± 18.3 | 279.7 ± 13.3 | 216.5 ± 5.3 | 147.8 ± 1.2 | 1.02 ± 0.08 | 1.32 ± 0.09 | **1.94** ± 0.13 | 1.46 ± 0.04 | 7.1e-08 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| HRR_P_F_SAMECENTER | 270.4 ± 5.4 | 265.8 ± 10.0 | 225.2 ± 10.2 | 150.8 ± 5.6 | 1.02 ± 0.04 | 1.20 ± 0.06 | **1.79** ± 0.08 | 1.49 ± 0.09 | 7.1e-08 / 1.6e-07 | 1.2e-07 / 1.6e-07 |
| HRR_D_F_SAMECENTER | 474.9 ± 17.1 | 476.2 ± 12.0 | 401.0 ± 22.4 | 273.1 ± 10.4 | 1.00 ± 0.04 | 1.18 ± 0.08 | **1.74** ± 0.09 | 1.47 ± 0.10 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| HRR_F_D_SAMECENTER | 476.6 ± 11.0 | 478.9 ± 19.1 | 395.1 ± 11.2 | 265.8 ± 8.1 | 1.00 ± 0.05 | 1.21 ± 0.04 | **1.79** ± 0.07 | 1.49 ± 0.06 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| HRR_G_P_SAMECENTER | 408.2 ± 18.2 | 417.9 ± 21.1 | 350.1 ± 14.2 | 219.4 ± 28.4 | 0.98 ± 0.07 | 1.17 ± 0.07 | **1.86** ± 0.25 | 1.60 ± 0.22 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| HRR_P_G_SAMECENTER | 392.6 ± 17.8 | 403.9 ± 8.7 | 335.0 ± 7.7 | 223.1 ± 31.9 | 0.97 ± 0.05 | 1.17 ± 0.06 | **1.76** ± 0.26 | 1.50 ± 0.22 | 1.1e-07 / 1.5e-07 | 9.0e-08 / 1.2e-07 |
| HRR_D_G_SAMECENTER | 898.3 ± 81.5 | 880.2 ± 29.4 | 767.2 ± 19.3 | 488.1 ± 11.8 | 1.02 ± 0.10 | 1.17 ± 0.11 | **1.84** ± 0.17 | 1.57 ± 0.05 | 8.2e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| HRR_F_F_SAMECENTER | 884.3 ± 50.8 | 896.0 ± 42.7 | 841.4 ± 9.8 | 561.3 ± 11.3 | 0.99 ± 0.07 | 1.05 ± 0.06 | **1.58** ± 0.10 | 1.50 ± 0.03 | 8.2e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| HRR_G_D_SAMECENTER | 867.3 ± 38.3 | 876.3 ± 51.8 | 767.3 ± 14.2 | 482.5 ± 12.8 | 0.99 ± 0.07 | 1.13 ± 0.05 | **1.80** ± 0.09 | 1.59 ± 0.05 | 8.2e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| HRR_H_P_SAMECENTER | 711.4 ± 31.3 | 716.0 ± 34.6 | 589.9 ± 14.6 | 339.2 ± 4.3 | 0.99 ± 0.06 | 1.21 ± 0.06 | **2.10** ± 0.10 | 1.74 ± 0.05 | 8.2e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| HRR_P_H_SAMECENTER | 706.7 ± 62.1 | 717.4 ± 34.0 | 588.4 ± 11.8 | 334.3 ± 2.0 | 0.99 ± 0.10 | 1.20 ± 0.11 | **2.11** ± 0.19 | 1.76 ± 0.04 | 8.2e-08 / 2.1e-07 | 1.3e-07 / 2.2e-07 |
| HRR_D_H_SAMECENTER | 1491.9 ± 141.3 | 1500.9 ± 127.6 | 1251.9 ± 18.5 | 747.9 ± 8.5 | 0.99 ± 0.13 | 1.19 ± 0.11 | **1.99** ± 0.19 | 1.67 ± 0.03 | 1.2e-07 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| HRR_F_G_SAMECENTER | 1553.9 ± 136.2 | 1576.9 ± 134.2 | 1394.1 ± 21.4 | 929.4 ± 12.5 | 0.99 ± 0.12 | 1.11 ± 0.10 | **1.67** ± 0.15 | 1.50 ± 0.03 | 1.2e-07 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| HRR_G_F_SAMECENTER | 1608.7 ± 141.0 | 1645.0 ± 109.2 | 1407.6 ± 21.7 | 931.4 ± 26.4 | 0.98 ± 0.11 | 1.14 ± 0.10 | **1.73** ± 0.16 | 1.51 ± 0.05 | 1.2e-07 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| HRR_H_D_SAMECENTER | 1506.4 ± 155.6 | 1501.8 ± 130.8 | 1248.2 ± 19.0 | 751.4 ± 15.6 | 1.00 ± 0.14 | 1.21 ± 0.13 | **2.00** ± 0.21 | 1.66 ± 0.04 | 1.2e-07 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| HRR_I_P_SAMECENTER | 1372.3 ± 63.5 | 1265.5 ± 67.6 | 972.4 ± 25.6 | 507.1 ± 17.2 | 1.08 ± 0.08 | 1.41 ± 0.08 | **2.71** ± 0.16 | 1.92 ± 0.08 | 1.2e-07 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| HRR_P_I_SAMECENTER | 1432.9 ± 67.8 | 1316.9 ± 101.3 | 954.5 ± 19.8 | 496.3 ± 13.6 | 1.09 ± 0.10 | 1.50 ± 0.08 | **2.89** ± 0.16 | 1.92 ± 0.07 | 1.2e-07 / 2.1e-07 | 7.3e-08 / 1.7e-07 |
| HRR_D_I_SAMECENTER | 2745.5 ± 250.5 | 2906.8 ± 113.8 | 1724.8 ± 31.4 | 1040.1 ± 16.4 | 0.94 ± 0.09 | 1.59 ± 0.15 | **2.64** ± 0.24 | 1.66 ± 0.04 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| HRR_F_H_SAMECENTER | 3039.3 ± 229.1 | 3040.3 ± 118.4 | 1970.7 ± 48.1 | 1365.7 ± 31.1 | 1.00 ± 0.08 | 1.54 ± 0.12 | **2.23** ± 0.18 | 1.44 ± 0.05 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| HRR_G_G_SAMECENTER | 3267.0 ± 834.1 | 2992.2 ± 307.9 | 2131.6 ± 168.6 | 1942.9 ± 45.9 | 1.09 ± 0.30 | 1.53 ± 0.41 | **1.68** ± 0.43 | 1.10 ± 0.09 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| HRR_H_F_SAMECENTER | 3020.1 ± 156.4 | 2885.0 ± 278.0 | 1946.2 ± 31.7 | 1289.6 ± 10.2 | 1.05 ± 0.11 | 1.55 ± 0.08 | **2.34** ± 0.12 | 1.51 ± 0.03 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| HRR_I_D_SAMECENTER | 2728.5 ± 213.0 | 2805.2 ± 200.6 | 1744.0 ± 37.3 | 1042.2 ± 31.2 | 0.97 ± 0.10 | 1.56 ± 0.13 | **2.62** ± 0.22 | 1.67 ± 0.06 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| HRR_J_P_SAMECENTER | 2424.7 ± 105.9 | 2391.1 ± 243.7 | 1394.0 ± 6.5 | 795.9 ± 17.3 | 1.01 ± 0.11 | 1.74 ± 0.08 | **3.05** ± 0.15 | 1.75 ± 0.04 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |
| HRR_P_J_SAMECENTER | 2418.3 ± 116.1 | 2409.8 ± 257.0 | 1400.0 ± 19.9 | 940.9 ± 36.6 | 1.00 ± 0.12 | 1.73 ± 0.09 | **2.57** ± 0.16 | 1.49 ± 0.06 | 1.7e-07 / 2.8e-07 | 9.5e-08 / 3.6e-07 |

##### clang 22.1.8, float, nprim = 10

| kernel | original (µs) | round 1 (µs) | round 2 (µs) | round 3 (µs) | round 1 × | round 2 × | round 3 × | round 3 / round 2 × | error original | error round 3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S_SAMECENTER | 370.8 ± 51.5 | 354.7 ± 28.7 | 311.8 ± 21.9 | 102.6 ± 14.4 | 1.05 ± 0.17 | 1.19 ± 0.19 | **3.62** ± 0.71 | 3.04 ± 0.48 | 7.9e-08 / 1.0e-07 | 1.0e-07 / 1.1e-07 |
| VRR_S_P_SAMECENTER | 356.2 ± 22.9 | 341.1 ± 18.9 | 329.7 ± 40.5 | 105.6 ± 7.2 | 1.04 ± 0.09 | 1.08 ± 0.15 | **3.37** ± 0.32 | 3.12 ± 0.44 | 7.9e-08 / 1.0e-07 | 1.0e-07 / 1.1e-07 |
| VRR_D_S_SAMECENTER | 633.1 ± 35.7 | 635.6 ± 67.0 | 634.6 ± 66.4 | 271.8 ± 19.0 | 1.00 ± 0.12 | 1.00 ± 0.12 | **2.33** ± 0.21 | 2.33 ± 0.29 | 1.2e-07 / 1.8e-07 | 1.3e-07 / 1.4e-07 |
| VRR_P_P_SAMECENTER | 848.0 ± 100.9 | 792.4 ± 67.8 | 804.6 ± 87.3 | 323.4 ± 31.6 | 1.07 ± 0.16 | 1.05 ± 0.17 | **2.62** ± 0.40 | 2.49 ± 0.36 | 9.5e-08 / 1.8e-07 | 1.3e-07 / 1.4e-07 |
| VRR_S_D_SAMECENTER | 653.0 ± 78.1 | 646.2 ± 78.9 | 622.9 ± 36.5 | 263.4 ± 28.8 | 1.01 ± 0.17 | 1.05 ± 0.14 | **2.48** ± 0.40 | 2.36 ± 0.29 | 1.2e-07 / 1.8e-07 | 1.3e-07 / 1.4e-07 |
| VRR_D_P_SAMECENTER | 1275.4 ± 100.4 | 1385.6 ± 239.0 | 1411.1 ± 140.8 | 407.8 ± 9.0 | 0.92 ± 0.17 | 0.90 ± 0.11 | **3.13** ± 0.26 | 3.46 ± 0.35 | 1.0e-07 / 1.6e-07 | 1.1e-07 / 1.1e-07 |
| VRR_F_S_SAMECENTER | 1180.9 ± 143.1 | 1173.3 ± 122.3 | 1196.5 ± 99.2 | 367.8 ± 11.5 | 1.01 ± 0.16 | 0.99 ± 0.14 | **3.21** ± 0.40 | 3.25 ± 0.29 | 1.0e-07 / 1.6e-07 | 1.1e-07 / 1.1e-07 |
| VRR_P_D_SAMECENTER | 1220.9 ± 75.8 | 1298.9 ± 214.5 | 1283.7 ± 146.8 | 409.3 ± 6.9 | 0.94 ± 0.17 | 0.95 ± 0.12 | **2.98** ± 0.19 | 3.14 ± 0.36 | 1.0e-07 / 1.6e-07 | 1.1e-07 / 1.1e-07 |
| VRR_S_F_SAMECENTER | 1205.1 ± 60.8 | 1197.7 ± 85.5 | 1184.5 ± 35.9 | 365.8 ± 18.4 | 1.01 ± 0.09 | 1.02 ± 0.06 | **3.29** ± 0.23 | 3.24 ± 0.19 | 1.0e-07 / 1.6e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_D_SAMECENTER | 1740.3 ± 180.2 | 1927.0 ± 289.4 | 2382.3 ± 103.5 | 681.0 ± 21.9 | 0.90 ± 0.16 | 0.73 ± 0.08 | **2.56** ± 0.28 | 3.50 ± 0.19 | 1.3e-07 / 1.9e-07 | 9.6e-08 / 1.7e-07 |
| VRR_F_P_SAMECENTER | 1597.5 ± 192.0 | 1717.7 ± 268.8 | 1703.2 ± 280.9 | 664.3 ± 26.1 | 0.93 ± 0.18 | 0.94 ± 0.19 | **2.40** ± 0.30 | 2.56 ± 0.43 | 1.3e-07 / 1.9e-07 | 9.6e-08 / 1.7e-07 |
| VRR_G_S_SAMECENTER | 1539.6 ± 124.6 | 1189.7 ± 103.2 | 1511.0 ± 138.2 | 575.5 ± 15.5 | 1.29 ± 0.15 | 1.02 ± 0.12 | **2.68** ± 0.23 | 2.63 ± 0.25 | 1.3e-07 / 1.9e-07 | 9.6e-08 / 1.7e-07 |
| VRR_P_F_SAMECENTER | 1730.0 ± 207.8 | 1967.6 ± 293.7 | 1912.6 ± 287.7 | 687.6 ± 38.6 | 0.88 ± 0.17 | 0.90 ± 0.17 | **2.52** ± 0.33 | 2.78 ± 0.45 | 1.3e-07 / 1.9e-07 | 9.6e-08 / 1.7e-07 |
| VRR_S_G_SAMECENTER | 1458.0 ± 117.0 | 1240.0 ± 225.3 | 1522.5 ± 164.9 | 564.9 ± 5.8 | 1.18 ± 0.23 | 0.96 ± 0.13 | **2.58** ± 0.21 | 2.70 ± 0.29 | 1.3e-07 / 1.9e-07 | 9.6e-08 / 1.7e-07 |
| VRR_D_F_SAMECENTER | 4358.9 ± 408.8 | 4112.9 ± 344.6 | 3283.5 ± 162.1 | 800.6 ± 23.3 | 1.06 ± 0.13 | 1.33 ± 0.14 | **5.44** ± 0.53 | 4.10 ± 0.24 | 7.5e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| VRR_F_D_SAMECENTER | 3983.5 ± 453.4 | 3939.8 ± 467.5 | 3331.9 ± 196.3 | 815.6 ± 49.5 | 1.01 ± 0.17 | 1.20 ± 0.15 | **4.88** ± 0.63 | 4.09 ± 0.35 | 7.5e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| VRR_G_P_SAMECENTER | 2790.8 ± 336.3 | 2711.2 ± 364.1 | 2449.6 ± 115.5 | 706.6 ± 14.4 | 1.03 ± 0.19 | 1.14 ± 0.15 | **3.95** ± 0.48 | 3.47 ± 0.18 | 7.5e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| VRR_H_S_SAMECENTER | 2068.2 ± 212.4 | 2272.9 ± 202.5 | 2199.9 ± 271.9 | 612.9 ± 16.1 | 0.91 ± 0.12 | 0.94 ± 0.15 | **3.37** ± 0.36 | 3.59 ± 0.45 | 9.4e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| VRR_P_G_SAMECENTER | 2684.3 ± 409.4 | 2481.9 ± 252.8 | 2420.3 ± 51.3 | 700.4 ± 34.7 | 1.08 ± 0.20 | 1.11 ± 0.17 | **3.83** ± 0.61 | 3.46 ± 0.19 | 7.5e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| VRR_S_H_SAMECENTER | 2285.8 ± 187.8 | 2414.3 ± 334.8 | 2376.0 ± 341.0 | 603.5 ± 26.8 | 0.95 ± 0.15 | 0.96 ± 0.16 | **3.79** ± 0.35 | 3.94 ± 0.59 | 9.4e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| VRR_D_G_SAMECENTER | 8594.2 ± 1203.8 | 9917.7 ± 371.3 | 7028.7 ± 219.8 | 1375.2 ± 45.7 | 0.87 ± 0.13 | 1.22 ± 0.18 | **6.25** ± 0.90 | 5.11 ± 0.23 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| VRR_F_F_SAMECENTER | 11028.3 ± 235.7 | 11076.1 ± 169.4 | 7198.8 ± 461.7 | 1445.5 ± 35.1 | 1.00 ± 0.03 | 1.53 ± 0.10 | **7.63** ± 0.25 | 4.98 ± 0.34 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| VRR_G_D_SAMECENTER | 8916.4 ± 901.4 | 9912.6 ± 729.4 | 7146.5 ± 555.8 | 1366.4 ± 32.2 | 0.90 ± 0.11 | 1.25 ± 0.16 | **6.53** ± 0.68 | 5.23 ± 0.42 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| VRR_H_P_SAMECENTER | 6780.5 ± 327.1 | 6642.6 ± 361.0 | 3829.1 ± 239.5 | 1137.9 ± 45.3 | 1.02 ± 0.07 | 1.77 ± 0.14 | **5.96** ± 0.37 | 3.37 ± 0.25 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| VRR_I_S_SAMECENTER | 2545.2 ± 145.1 | 2689.2 ± 243.3 | 2291.2 ± 172.3 | 889.8 ± 36.6 | 0.95 ± 0.10 | 1.11 ± 0.10 | **2.86** ± 0.20 | 2.57 ± 0.22 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| VRR_P_H_SAMECENTER | 6745.9 ± 503.0 | 6603.7 ± 248.3 | 3940.6 ± 138.0 | 1178.9 ± 39.5 | 1.02 ± 0.09 | 1.71 ± 0.14 | **5.72** ± 0.47 | 3.34 ± 0.16 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| VRR_S_I_SAMECENTER | 2642.8 ± 196.9 | 2697.2 ± 132.3 | 2314.2 ± 230.0 | 873.9 ± 37.9 | 0.98 ± 0.09 | 1.14 ± 0.14 | **3.02** ± 0.26 | 2.65 ± 0.29 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| VRR_D_H_SAMECENTER | 16190.8 ± 544.0 | 15747.5 ± 645.3 | 10387.7 ± 656.3 | 1750.0 ± 65.0 | 1.03 ± 0.05 | 1.56 ± 0.11 | **9.25** ± 0.46 | 5.94 ± 0.43 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| VRR_F_G_SAMECENTER | 17058.9 ± 878.7 | 16363.7 ± 871.5 | 8284.6 ± 250.0 | 1836.6 ± 41.2 | 1.04 ± 0.08 | 2.06 ± 0.12 | **9.29** ± 0.52 | 4.51 ± 0.17 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| VRR_G_F_SAMECENTER | 17121.7 ± 449.9 | 16764.6 ± 729.8 | 8102.6 ± 408.0 | 1829.3 ± 58.6 | 1.02 ± 0.05 | 2.11 ± 0.12 | **9.36** ± 0.39 | 4.43 ± 0.26 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| VRR_H_D_SAMECENTER | 15287.2 ± 743.8 | 15194.4 ± 385.0 | 10562.9 ± 1125.7 | 1714.9 ± 34.1 | 1.01 ± 0.06 | 1.45 ± 0.17 | **8.91** ± 0.47 | 6.16 ± 0.67 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| VRR_I_P_SAMECENTER | 11310.3 ± 535.0 | 10415.7 ± 544.2 | 8778.7 ± 605.7 | 1356.1 ± 50.5 | 1.09 ± 0.08 | 1.29 ± 0.11 | **8.34** ± 0.50 | 6.47 ± 0.51 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| VRR_J_S_SAMECENTER | 5865.5 ± 316.7 | 6068.4 ± 185.9 | 4359.6 ± 179.6 | 1052.8 ± 34.1 | 0.97 ± 0.06 | 1.35 ± 0.09 | **5.57** ± 0.35 | 4.14 ± 0.22 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| VRR_P_I_SAMECENTER | 11910.5 ± 1012.5 | 12191.8 ± 573.6 | 8724.9 ± 605.5 | 1366.9 ± 54.8 | 0.98 ± 0.09 | 1.37 ± 0.15 | **8.71** ± 0.82 | 6.38 ± 0.51 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| VRR_S_J_SAMECENTER | 5895.1 ± 889.3 | 5913.2 ± 584.2 | 4421.0 ± 188.9 | 1008.3 ± 32.3 | 1.00 ± 0.18 | 1.33 ± 0.21 | **5.85** ± 0.90 | 4.38 ± 0.23 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| VRR_D_I_SAMECENTER | 22898.1 ± 742.8 | 23446.0 ± 967.7 | 13211.1 ± 367.7 | 2238.7 ± 32.5 | 0.98 ± 0.05 | 1.73 ± 0.07 | **10.23** ± 0.36 | 5.90 ± 0.19 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| VRR_F_H_SAMECENTER | 26098.7 ± 988.9 | 25332.5 ± 1121.9 | 13582.0 ± 373.0 | 2549.6 ± 54.5 | 1.03 ± 0.06 | 1.92 ± 0.09 | **10.24** ± 0.45 | 5.33 ± 0.19 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| VRR_G_G_SAMECENTER | 26480.8 ± 1316.5 | 26618.6 ± 1783.8 | 14176.1 ± 1015.0 | 2570.8 ± 44.5 | 0.99 ± 0.08 | 1.87 ± 0.16 | **10.30** ± 0.54 | 5.51 ± 0.41 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| VRR_H_F_SAMECENTER | 23638.3 ± 1269.6 | 24774.9 ± 664.3 | 13752.7 ± 307.5 | 2510.8 ± 34.8 | 0.95 ± 0.06 | 1.72 ± 0.10 | **9.41** ± 0.52 | 5.48 ± 0.14 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| VRR_I_D_SAMECENTER | 23724.1 ± 1350.3 | 23684.9 ± 307.7 | 11869.7 ± 764.9 | 2214.5 ± 28.5 | 1.00 ± 0.06 | 2.00 ± 0.17 | **10.71** ± 0.63 | 5.36 ± 0.35 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| VRR_J_P_SAMECENTER | 19969.4 ± 459.6 | 18808.2 ± 442.7 | 12858.2 ± 335.0 | 2036.9 ± 112.1 | 1.06 ± 0.03 | 1.55 ± 0.05 | **9.80** ± 0.58 | 6.31 ± 0.38 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| VRR_K_S_SAMECENTER | 11614.5 ± 945.3 | 11774.3 ± 419.9 | 6002.8 ± 253.6 | 1510.2 ± 70.9 | 0.99 ± 0.09 | 1.93 ± 0.18 | **7.69** ± 0.72 | 3.97 ± 0.25 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| VRR_P_J_SAMECENTER | 20067.7 ± 804.4 | 19733.0 ± 582.5 | 12727.9 ± 163.8 | 2022.2 ± 34.1 | 1.02 ± 0.05 | 1.58 ± 0.07 | **9.92** ± 0.43 | 6.29 ± 0.13 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| VRR_S_K_SAMECENTER | 11165.9 ± 1021.7 | 10703.4 ± 736.8 | 6063.0 ± 266.8 | 1460.5 ± 41.5 | 1.04 ± 0.12 | 1.84 ± 0.19 | **7.64** ± 0.73 | 4.15 ± 0.22 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| HRR_P_P_SAMECENTER | 676.2 ± 19.6 | 688.3 ± 28.6 | 676.7 ± 46.0 | 304.6 ± 27.9 | 0.98 ± 0.05 | 1.00 ± 0.07 | **2.22** ± 0.21 | 2.22 ± 0.25 | 1.2e-07 / 1.8e-07 | 1.3e-07 / 1.4e-07 |
| HRR_D_P_SAMECENTER | 1279.6 ± 112.1 | 1241.8 ± 135.3 | 905.0 ± 48.9 | 409.1 ± 12.9 | 1.03 ± 0.14 | 1.41 ± 0.15 | **3.13** ± 0.29 | 2.21 ± 0.14 | 1.0e-07 / 1.6e-07 | 1.1e-07 / 1.1e-07 |
| HRR_P_D_SAMECENTER | 1263.4 ± 119.3 | 1307.7 ± 210.2 | 932.7 ± 63.3 | 413.0 ± 17.8 | 0.97 ± 0.18 | 1.35 ± 0.16 | **3.06** ± 0.32 | 2.26 ± 0.18 | 1.0e-07 / 1.6e-07 | 1.1e-07 / 1.1e-07 |
| HRR_D_D_SAMECENTER | 1757.7 ± 179.6 | 1790.7 ± 148.5 | 1731.6 ± 116.4 | 632.9 ± 39.6 | 0.98 ± 0.13 | 1.02 ± 0.12 | **2.78** ± 0.33 | 2.74 ± 0.25 | 1.3e-07 / 1.9e-07 | 9.6e-08 / 1.7e-07 |
| HRR_F_P_SAMECENTER | 1689.1 ± 194.5 | 1694.9 ± 139.9 | 1730.2 ± 79.7 | 632.8 ± 25.3 | 1.00 ± 0.14 | 0.98 ± 0.12 | **2.67** ± 0.33 | 2.73 ± 0.17 | 1.3e-07 / 1.9e-07 | 9.6e-08 / 1.7e-07 |
| HRR_P_F_SAMECENTER | 1726.1 ± 188.3 | 1647.7 ± 116.2 | 1743.6 ± 105.4 | 635.5 ± 17.6 | 1.05 ± 0.14 | 0.99 ± 0.12 | **2.72** ± 0.31 | 2.74 ± 0.18 | 1.3e-07 / 1.9e-07 | 9.6e-08 / 1.7e-07 |
| HRR_D_F_SAMECENTER | 2420.5 ± 267.1 | 2622.6 ± 219.3 | 2322.3 ± 155.6 | 832.7 ± 36.2 | 0.92 ± 0.13 | 1.04 ± 0.13 | **2.91** ± 0.34 | 2.79 ± 0.22 | 9.4e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| HRR_F_D_SAMECENTER | 2413.2 ± 215.0 | 2662.3 ± 169.9 | 2308.9 ± 217.1 | 788.2 ± 45.3 | 0.91 ± 0.10 | 1.05 ± 0.14 | **3.06** ± 0.32 | 2.93 ± 0.32 | 9.4e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| HRR_G_P_SAMECENTER | 2367.9 ± 329.3 | 2600.0 ± 190.9 | 2214.8 ± 146.8 | 684.9 ± 22.0 | 0.91 ± 0.14 | 1.07 ± 0.16 | **3.46** ± 0.49 | 3.23 ± 0.24 | 9.4e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| HRR_P_G_SAMECENTER | 2244.8 ± 221.5 | 2405.6 ± 255.9 | 2102.3 ± 199.1 | 686.1 ± 36.9 | 0.93 ± 0.14 | 1.07 ± 0.15 | **3.27** ± 0.37 | 3.06 ± 0.33 | 9.4e-08 / 1.9e-07 | 1.7e-07 / 1.5e-07 |
| HRR_D_G_SAMECENTER | 3893.6 ± 373.5 | 4550.4 ± 581.5 | 3336.6 ± 109.1 | 1338.1 ± 54.1 | 0.86 ± 0.14 | 1.17 ± 0.12 | **2.91** ± 0.30 | 2.49 ± 0.13 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| HRR_F_F_SAMECENTER | 3906.1 ± 335.5 | 4505.7 ± 174.4 | 3369.9 ± 98.1 | 1428.3 ± 30.2 | 0.87 ± 0.08 | 1.16 ± 0.11 | **2.73** ± 0.24 | 2.36 ± 0.08 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| HRR_G_D_SAMECENTER | 3676.9 ± 216.7 | 3912.0 ± 429.3 | 3277.5 ± 137.9 | 1289.2 ± 87.0 | 0.94 ± 0.12 | 1.12 ± 0.08 | **2.85** ± 0.26 | 2.54 ± 0.20 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| HRR_H_P_SAMECENTER | 3716.9 ± 309.5 | 4465.7 ± 422.0 | 2993.6 ± 105.5 | 1122.3 ± 30.9 | 0.83 ± 0.10 | 1.24 ± 0.11 | **3.31** ± 0.29 | 2.67 ± 0.12 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| HRR_P_H_SAMECENTER | 3569.7 ± 135.9 | 3565.8 ± 185.0 | 2955.2 ± 99.6 | 1087.1 ± 65.0 | 1.00 ± 0.06 | 1.21 ± 0.06 | **3.28** ± 0.23 | 2.72 ± 0.19 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.9e-07 |
| HRR_D_H_SAMECENTER | 6380.8 ± 744.9 | 6772.8 ± 649.6 | 5117.0 ± 161.5 | 1616.6 ± 44.7 | 0.94 ± 0.14 | 1.25 ± 0.15 | **3.95** ± 0.47 | 3.17 ± 0.13 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| HRR_F_G_SAMECENTER | 5910.1 ± 519.8 | 6603.0 ± 588.6 | 5198.3 ± 143.2 | 1796.2 ± 36.3 | 0.90 ± 0.11 | 1.14 ± 0.10 | **3.29** ± 0.30 | 2.89 ± 0.10 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| HRR_G_F_SAMECENTER | 6362.5 ± 530.7 | 6630.7 ± 507.7 | 5109.0 ± 168.9 | 1760.2 ± 28.6 | 0.96 ± 0.11 | 1.25 ± 0.11 | **3.61** ± 0.31 | 2.90 ± 0.11 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| HRR_H_D_SAMECENTER | 6065.7 ± 698.8 | 6326.8 ± 513.2 | 4971.3 ± 123.6 | 1600.7 ± 52.8 | 0.96 ± 0.14 | 1.22 ± 0.14 | **3.79** ± 0.45 | 3.11 ± 0.13 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| HRR_I_P_SAMECENTER | 6239.1 ± 606.1 | 5889.3 ± 299.7 | 4755.8 ± 142.3 | 1282.4 ± 79.3 | 1.06 ± 0.12 | 1.31 ± 0.13 | **4.87** ± 0.56 | 3.71 ± 0.25 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| HRR_P_I_SAMECENTER | 6265.7 ± 273.1 | 6029.9 ± 328.1 | 4676.0 ± 182.7 | 1287.4 ± 85.4 | 1.04 ± 0.07 | 1.34 ± 0.08 | **4.87** ± 0.39 | 3.63 ± 0.28 | 1.3e-07 / 2.6e-07 | 1.5e-07 / 1.9e-07 |
| HRR_D_I_SAMECENTER | 12470.3 ± 1356.4 | 12797.1 ± 365.7 | 7015.0 ± 362.5 | 2183.8 ± 8.8 | 0.97 ± 0.11 | 1.78 ± 0.21 | **5.71** ± 0.62 | 3.21 ± 0.17 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| HRR_F_H_SAMECENTER | 12828.5 ± 1295.7 | 12960.4 ± 236.7 | 7187.1 ± 209.3 | 2484.6 ± 66.7 | 0.99 ± 0.10 | 1.78 ± 0.19 | **5.16** ± 0.54 | 2.89 ± 0.11 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| HRR_G_G_SAMECENTER | 12597.1 ± 2452.2 | 12928.5 ± 1523.9 | 7655.1 ± 407.8 | 3053.7 ± 83.9 | 0.97 ± 0.22 | 1.65 ± 0.33 | **4.13** ± 0.81 | 2.51 ± 0.15 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| HRR_H_F_SAMECENTER | 12709.1 ± 1165.7 | 12342.0 ± 1548.0 | 7101.9 ± 183.6 | 2453.9 ± 91.8 | 1.03 ± 0.16 | 1.79 ± 0.17 | **5.18** ± 0.51 | 2.89 ± 0.13 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| HRR_I_D_SAMECENTER | 11814.4 ± 699.4 | 12463.8 ± 942.2 | 7287.0 ± 406.1 | 2147.2 ± 61.5 | 0.95 ± 0.09 | 1.62 ± 0.13 | **5.50** ± 0.36 | 3.39 ± 0.21 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| HRR_J_P_SAMECENTER | 11934.0 ± 512.9 | 12288.2 ± 1097.6 | 6633.8 ± 132.8 | 1985.4 ± 29.2 | 0.97 ± 0.10 | 1.80 ± 0.09 | **6.01** ± 0.27 | 3.34 ± 0.08 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |
| HRR_P_J_SAMECENTER | 11927.7 ± 209.1 | 11358.4 ± 1348.0 | 6507.9 ± 141.2 | 2152.6 ± 30.7 | 1.05 ± 0.13 | 1.83 ± 0.05 | **5.54** ± 0.13 | 3.02 ± 0.08 | 2.3e-07 / 3.1e-07 | 1.8e-07 / 3.5e-07 |

## Appendix A. Prompts and console output

Every prompt since round 2 was concluded and all text I printed to the console, in order. Tool calls and their output (shell commands, compiler and benchmark output, file edits) are not included; the raw session log has them. Notes:

* The session log does not record every message: many short progress messages are missing from it. Messages the log has are taken from it; the others are copied from the conversation itself. All are numbered.
* Two responses (during prompts 1 and 7) were stopped by a safety classifier; their text was withheld and is not reproduced.
* Question dialogs, their answers and plan approvals are noted in brackets.
* Automatic messages (background-task notifications, a “Tool loaded.” notice) are not prompts and are not reproduced.
* During prompt 7 the session's context filled up and was continued from an automatic summary. The summary is not reproduced; the messages before and after it are.
* The first version of this report was written during prompt 7, expanded and committed during prompt 8, extended during prompt 11 (section 7.1, the `main.py` examples) and prompt 12 (section 4.8, code review), then committed and pushed. This appendix runs up to that commit; the final reply to prompt 12 came after it and is not included.

### Prompt 1 (2026-12-01 20:41:22 UTC)

> /plan Let this conclude round 2 of optimizations. I have added a paper in the papers/ directory. This paper is about performing molecular integrals directly in the pure (solid harmonic) basis rather than the Cartesian basis as we have been doing. Please:
> - read over the paper, explain the relevant equations and how they are derived
> - give a plan for the implementation of 3c1e nuclear-attraction-type integrals (the same integrals we have already implemented) in the solid harmonic basis. The resulting kernels should require the same inputs as the Cartesian counterparts.

#### Console output for prompt 1

**[1]** I'll start by reading the paper.

*[This response was stopped by a safety classifier; its text was withheld and is not reproduced.]*

**[2]** I've read the paper (pp. 1–10 hold the method; the rest are proofs and references). Next, the parts of the generator that fix the kernel inputs and output conventions.

**[3]** The seed integral `scaled_boys_N` is the Obara–Saika auxiliary integral (2π/p)·K·F_N(T), and the recurrences only use PA, PB = PA + AB, PG and 1/(2p). Checking whether either repo already has anything on pure functions, and how the bench harness sizes kernels:

**[4]** I have enough to design this. Two conventions have to match what Q-Chem expects from the pure kernels, and I can't infer them from the code:

*[Question dialog (pure-component convention, mixed pure/Cartesian pairs); interrupted by the user.]*

### Prompt 2 (2026-12-01 20:53:36 UTC)

> Q-Chem uses "Eq.(15) in Schlegel & Frisch, Int. J. Quantum Chem. 54, 83 (1995)" to construct the purecart matrices. If this answers the first question about conventions, I can answer the next.

#### Console output for prompt 2

**[1]** That fixes the coefficients and normalization. Schlegel & Frisch's Eq. 15 gives the real solid-harmonic coefficients in terms of individually normalized Cartesian functions, and I'll reproduce it exactly in the generator. It doesn't fix the order of the 2l+1 components, so I've added that to the remaining question:

*[Question dialog (mixed pairs, order of the m components); interrupted by the user.]*

### Prompt 3 (2026-12-01 21:10:48 UTC)

> I have modified some directories. I have made a pure directory to which I moved the paper. I also added saved armadillo matrices in CSV format containing Q-Chem's purecart matrices for L=2 (d) and L=3 (f). Hopefully this clarifies the second question.

#### Console output for prompt 3

**[1]** The matrices settle the ordering. Rows are m = −l, …, 0, …, +l (d: xy, yz, z²−(x²+y²)/2, xz, √3/2(x²−y²)). Columns follow the same Cartesian order as our kernels (xx, xy, xz, yy, yz, zz; f: xxx, xxy, …, zzz).

They also show the matrices act on *individually normalized* Cartesian functions: the d_xy column has coefficient 1, not √3. That leaves two points to settle:

*[Question dialog answered by the user: Cartesian normalization → "Host rescales components"; mixed pairs → "Per-shell flags (Recommended)".]*

**[2]** Both answers are clear:
- **Normalization:** the generated transform will be Q-Chem's purecart matrix times the per-component normalization factors √((2l−1)!!/((2i−1)!!(2j−1)!!(2k−1)!!)).
- **Shell choice:** pure or Cartesian is chosen per shell.

The CSVs give the m order (−l…+l) and confirm the Cartesian column order matches ours. Writing the plan, including the explanation of the paper:

**[3]** The paper's method fits our same-center kernels exactly, but not the different-center ones. So the plan uses the paper's scheme for same-center kernels and keeps our Cartesian recurrences plus an in-kernel conversion to pure for the rest.

**What the paper does.** It treats angular momentum as a differential operator. Hobson's theorem says a solid harmonic of ∇, applied to a function of r², equals 2^l times the same solid harmonic of r times the l-th derivative with respect to r² (Eq. 10). So a solid-harmonic Gaussian equals that operator applied to an s-type Gaussian, divided by (2α)^l (Eq. 12).

For two-center integrals, the s-type integral depends only on the distance between the two centers. The angular part then becomes a factor that doesn't depend on the exponents (Eqs. 16, 46–58), so only a few s-type scalars need contracting over primitives. That separation is where the paper's 1–3 orders of magnitude come from. Products of two functions on the same center are first expanded into single solid harmonics times powers of r² (Eqs. 35–43).

**Different centers: the paper's speedup doesn't carry over.** For our integrals, the s-type integral depends on A−B and on P−G, and P moves with the exponents. The angular factors therefore change for every primitive and grid point. I estimate the closed form costs far more per grid point than the current recurrence (about 81 × 250 terms vs 3437 operations for G|G). So for these kernels the plan keeps the current Cartesian recurrences and builds Q-Chem's Cartesian-to-pure conversion into the kernel. It is applied once per contracted shell pair (or per primitive in the untiled path), and pure outputs also mean fewer stores.

**Same center (A = B): the paper's scheme applies fully.** Then P = A for every primitive, so P−G is the same for all of them. Using only the paper's tools, I derived this, where s = |PG|², tpi = 1/(2p) and L = la+lb−2k:

  out = (−1)^{la+lb} · Σ_k H_L(PG) · Σ_prims Σ_b (k!/b!)·(2·tpi)^{k−b}·s^b·scaled_boys_{L+b}

- **Inputs:** it uses exactly the kernels' current inputs, and the highest Boys order needed is la+lb, as now.
- **Work per primitive:** a handful of positive-term scalars, about 35 operations for G|G instead of 805.
- **Angular part:** the H_L(PG) terms and their combination run once per grid point, not per primitive.

I checked by hand that it reproduces the existing recurrence for s|s, p|s and p|p.

It works for any pair of polynomials, so it covers mixed pure/Cartesian pairs too. It could even speed up the Cartesian same-center kernels, which were round 2's weakest group.

**How I applied your answers:**
- **Component order:** from your matrices, m = −l … +l, and the Cartesian columns already match our order.
- **Normalization:** since Q-Chem rescales each Cartesian component today, the generated conversion is purecart × diag(√((2l−1)!!/((2i−1)!!(2j−1)!!(2k−1)!!))).
- **Pure or Cartesian:** chosen per shell, with a pure flag for A and for B.

One assumption needs your check against Q-Chem: that p shells stay in x, y, z order. The plan includes a validation against one pure integral batch from Q-Chem for this and the normalization.

The full plan, with files, tests and benchmarks, is in the plan file.

*[Plan approval requested; interrupted by the user.]*

### Prompt 4 (2026-12-01 21:24:50 UTC)

> Let us wait to make any changes to the different center kernels. The way these kernels are used, the integrals are first contracted with matrix quantities, and the resulting matrices are transformed cart->pure, so I now wonder if including the purecart transformations in the kernels themselves would actually give a speedup versus performing the transformation on the matrix.

#### Console output for prompt 4

**[1]** You're right, and that changes the plan for the better. Here is a quick count, per shell pair and grid point (G|G, Cartesian 15 / pure 9 components):
- **Conversion inside the kernel:** a two-stage transform costs roughly 15×nnz + 9×nnz ≈ 600 multiply-adds (nnz ≈ 25 nonzeros in the g matrix).
- **Contraction saved downstream:** 225 − 81 = 144 multiply-adds per contraction pass (×2 if both μν and νμ are used).
- **Conversion on the contracted matrices:** happens once per basis function per grid point, not once per shell pair, so it is negligible by comparison.

So the in-kernel conversion would cost several times more arithmetic than it saves. It could only win if your contraction step is limited by memory traffic (pure outputs are 2.8× smaller for G|G), and that would have to be measured inside Q-Chem.

The important point for the plan: the paper's same-center scheme is a faster *algorithm*, and it can produce **Cartesian** outputs just as well. Products of two monomials decompose the same way. So the same-center kernels can stay drop-in replacements for your current host flow. I'm rewriting the plan around that:

**[2]** I agree: putting the cart→pure conversion inside the kernels shouldn't be a speedup in your setup.

**In-kernel conversion vs converting the contracted matrices.** Per shell pair and grid point:

| | G\|G | D\|D |
|---|---|---|
| Cost of converting inside the kernel | ~600 multiply-adds | ~90 |
| Contraction work it saves in Q-Chem, per contraction pass | 144 | 11 |

Converting the contracted matrices happens once per basis function per grid point, not once per shell pair, so it costs almost nothing in comparison. The in-kernel version could only win if your contraction step is limited by memory traffic (pure outputs are 2.8× smaller for G|G), and that would have to be measured inside Q-Chem. I've left it out of the plan.

**The revised plan targets the same-center kernels only.** The paper's scheme is a faster *algorithm* for them, and it can produce the existing Cartesian outputs. The kernels stay drop-in replacements: same inputs, same outputs, same host flow, and no changes to the different-center kernels.

- **Why it applies:** with A = B, every primitive shares the same P = A. Each output then splits into two parts:
  - an exponent-dependent part: a few Boys-function combinations summed over primitives;
  - an angular part that depends only on the grid point and is computed once after the primitive loop. This is exactly the separation the paper exploits.
- **Per primitive:** about 35 operations for G|G same-center instead of the current ~750.
- **Once per grid point:** the angular part, about 700 operations.
- **Expected effect:** roughly even at 1 primitive, about 2× faster at 2, and about 7× at 10. These numbers come from my own counts and need confirming with the generator's cost model.
- **Fallback:** if any kernel turns out slower at small nprim, the kernel switches back to the current method below a primitive-count threshold, the same way tiling does now.

The plan file also covers the paper's equations and how they are derived, the derivation of our same-center formula (checked by hand for s|s, p|s and p|p), the files to change, and the tests and benchmarks.

*[Plan approval requested; interrupted by the user.]*

### Prompt 5 (2026-12-01 21:30:28 UTC)

> Thank you very much. Let us save this plan for now. I have added a second paper as well to pure/ (Hu). I wonder if the strategies in this paper could be useful to us in any way. Could you also read through this paper and assess whether or not the methods used within could give us any appreciable speedup while working within the constraints of the code generator?

#### Console output for prompt 5

**[1]** Hu et al. offer no speedup beyond the saved plan, and for the different-center kernels their method would be roughly 3–4× slower than what we have. I'll append the reasoning to the plan file so it's saved with it.

**[2]** The plan is saved at `~/.claude/plans/indexed-sleeping-squid-of-a423bf3f-eb7c-47ed-a20c-2d6d2c5a16f6.md`, with this assessment added as an appendix. I can also copy it into the repo or `pure/` once we're out of plan mode.

My assessment of Hu et al.: it gives nothing beyond the saved plan, but it independently confirms the same-center formula. For our different-center kernels their method would be roughly 3–4× slower than what we have now.

**What the paper does.** It uses the same building block as Golze (Hobson's theorem), but a different route, which the authors call "vector coupling":
1. Each orbital's solid harmonic is moved to the Gaussian product center P with the solid-harmonic addition theorem (Eqs. 7–8).
2. The two harmonics, now on the same center, are multiplied together using Gaunt / Wigner 3j coefficients (Eq. 12).
3. Each resulting term's nuclear-attraction integral is a solid harmonic of (c − P) times a derivative, with respect to the combined exponent, of a Boys function (Eq. 13).

**Same-center kernels.** With A = B the shift in step 1 does nothing, and their Eqs. 12–13 become exactly the scheme in the saved plan. Their Eq. 13 is the same per-primitive formula I derived by hand. Their coefficient method is a valid alternative to the plan's polynomial decomposition, but the decomposition is simpler for Cartesian outputs.

**Different-center kernels.** This is essentially the route I had already estimated and set aside. The shift coefficients could be computed once per primitive, outside the grid loop, which is cheap. But P changes with every primitive, so for every primitive and grid point we'd still need the angular and Boys-function terms plus a long sum for every output. Rough counts per primitive and grid point:

| | Hu's route | current kernel |
|---|---|---|
| G\|G (pure outputs) | ~14,000 | 3,437 |
| D\|P | ~600 | ~200 |

These are my hand estimates; I haven't generated any code.

**On their speedup claim.** Their "up to four orders of magnitude" comes from a scaling table compared against a textbook Cartesian scheme, not from timings. The table also leaves out the step that combines the precomputed coefficients with the per-center terms for every output. In our kernels the center is the grid point, so that step is exactly the work that dominates.

If you'd like the estimates confirmed, a small prototype run through the generator's operation counter would do it.

### Prompt 6 (2026-12-01 21:35:22 UTC)

> Thank you for this assessment. Before we continue with the original plan, can you do a quick literature search for other potential methods for computing molecular integrals in the pure (solid harmonic) basis? I wonder if there are any other schemes we could implement, especially those which would give speedups to the different center kernels.

#### Console output for prompt 6

**[1]** I'm reading the last relevant paper, Asadchev & Valeev's 2025 CPU/SIMD McMurchie–Davidson implementation, then I'll summarize.

**[2]** The literature search is done. I'm adding a summary to the saved plan so it stays with it, then reporting.

**[3]** I didn't find a published scheme, pure-basis or otherwise, that should speed up our different-center kernels. The literature backs the Obara–Saika / Head-Gordon–Pople approach the generator already uses. The per-grid-point costs below are my own estimates against our current kernels, not timings.

**1. Solid-harmonic (Hobson-theorem) schemes:** Golze 2017, Giese & York 2008, Dunlap's work from 1990–2005, Hu & Dunlap 2013, and Hu et al. 2024.
- All of them save work by splitting off an angular part that doesn't depend on the Gaussian exponents.
- That split exists for two-center integrals and for two functions on the same center, which is the same-center plan.
- It doesn't exist for different-center integrals at a grid point, because P changes with every primitive.

**2. McMurchie–Davidson with the conversion to pure folded in:** Reine, Tellgren & Helgaker 2007, Neese's SHARK in ORCA, and Asadchev & Valeev's LibintX ([2307.03452](https://arxiv.org/pdf/2307.03452) and [2405.01834](https://arxiv.org/html/2405.01834v2) on GPUs, [2506.12501](https://arxiv.org/html/2506.12501v1) on CPUs). The CPU paper reports up to 30× over Libint.
- Their big point-charge speedups come from summing over all charges before the expensive contraction step. That gives a nuclear-attraction matrix, but SNK needs a separate value at every grid point, so the trick doesn't apply.
- They vectorize across shell pairs; we vectorize across grid points, which suits our problem better.
- Without that trick, each grid point needs a dense product: about 27,000 flops for G|G pure outputs vs 3,437 operations for our current kernel, and about 1,800 vs 379 for D|D.

**3. Rys quadrature:** [Samu & Kállay 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5440237) is the most thorough comparison for three-center integrals.
- Obara–Saika with Ahlrichs' simplification was the most cost-effective in most cases.
- Rys was close in flop count and best for a few shell combinations, but slower in wall time because of the cost of computing its roots and weights.
- For us, the kernel would have to compute those roots and weights itself for every grid point, on top of the Boys values Q-Chem already supplies. It is plausible only as an extra candidate for the highest L.

**4. Ahlrichs' simplification:** it needs a Gaussian basis function on the third center. Ours is a point charge with no angular momentum, so there is nothing to simplify.

**Conclusion:** our large different-center kernels already run at 37–51% of the CPU's peak FMA throughput, so I wouldn't expect any of these to give an appreciable speedup. The only low-priority option is adding Rys or McMurchie–Davidson as extra candidates that the generator's cost model chooses between. I'd expect them to win at most for a few of the highest-L kernels.

I've added this survey to the saved plan file, next to the same-center plan and the Hu assessment. That plan remains the recommended next step.

Other sources:
- [Golze et al. 2017 (arXiv)](https://ar5iv.arxiv.org/html/1701.06588)
- [Hu et al. 2024 (arXiv 2404.16245)](https://arxiv.org/pdf/2404.16245v1)
- [Sharma & Beylkin, periodic two-center integrals](https://arxiv.org/pdf/2010.05400)
- [Fundamentals of Molecular Integrals Evaluation](https://arxiv.org/pdf/2007.12057)
- [TeraChem f-orbital paper](https://arxiv.org/pdf/2406.14920)
- [Spherical to Cartesian transformation for solid harmonics revisited](https://arxiv.org/html/2412.16733v1)
- [Laqua dissertation (sn-LinK)](https://edoc.ub.uni-muenchen.de/30648/1/Laqua_Henryk_Sebastian.pdf)

### Prompt 7 (2026-12-01 21:47:33 UTC)

> Thank you. Let us proceed with the plan!

#### Console output for prompt 7

*[Plan approved by the user.]*

**[1]** Starting implementation. First I'm reading the parts of `codegen.py` the new same-center path will reuse: the tile machinery, the HRR-step writer and the CSE helper.

**[2]** The tile machinery fits: the finish step can follow `write_hrr_step`, reading primitive 0's PG for the tile. Next I'm checking that HRR kernels emit their outputs in the same order as VRR kernels, so both same-center entry points can share one finish step.

*[This response was stopped by a safety classifier; its text was withheld and is not reproduced.]*

**[3]** I'll pick up from where the output was cut off. The HRR kernels emit their outputs in the same order as the VRR kernels, so both same-center entry points can share one finish step.

While working out the per-primitive step, I found a simpler and exactly equivalent form of the same-center formula. Solving the existing same-center Obara–Saika recursion in closed form gives:

out(x^e) = (−1)^D Σ_i (Δ^i x^e)(PG) · Γ_{D,i}, with Γ_{D,i} = Σ_prim ratio·(tpi/2)^i/i!·Σ_j C(i,j)(−1)^j·scaled_boys_{D−2i+j}

- The radial part Γ still depends on the exponents and is the only thing contracted over primitives.
- The angular part, the Laplacian powers Δ^i x^e at PG, doesn't depend on the exponents and runs once per grid point.
- This is the same separation the paper exploits, but it is an exact polynomial identity with the existing recurrence. No Fischer or Gaunt decomposition is needed, and every coefficient in the angular part is positive.

I checked it by hand against OS for s|s, p|s and p|p. I'll implement this form, with an exact rational-arithmetic check against the generator's own recurrence for every degree.

**[4]** That file write was cut short. I'm rewriting it in full:

**[5]** The closed form equals the existing same-center recurrence exactly, in rational arithmetic, up to degree 7. The unrolled reference gets very slow beyond that, so for the higher degrees I'll check against the generator's faster DAG form of the same recurrence:

**[6]** The closed form matches the existing recurrence exactly for every same-center shell pair up to LA+LB = 8, all 3,239 integrals, including the SP/SPD multishells. Next I'm comparing operation counts with the generator's cost model: per primitive and for the once-per-grid-point finish step, against the current same-center bodies.

**[7]** For the large kernels, the new scheme does far fewer operations than the current same-center code. G|G: 20 operations per primitive (vs 805) plus 465 once per grid point. That is 0.60× the current count at nprim = 1, 0.31× at 2 and 0.08× at 10.

The smallest kernels (D ≤ 3) cost slightly more at nprim = 1 (1.06–1.16×), so a runtime switch on nprim may be needed there. Measurement will decide. Now wiring `method='shg'` into the generator:

**[8]** Generating a few same-center kernels with the new method, then compiling them warning-free with both compilers:

**[9]** The generated P|P kernel reproduces the expected same-center result: [xx] = PGx²·sb₂ + tpi·(sb₀ − sb₁). One detail to check is how the code printer writes the 1/2 coefficient. A double literal like `1.0/2.0` would promote the float kernels to double arithmetic:

**[10]** Rationals print as double literals (`(1.0/2.0)`), which would promote the float kernels to double. I'll avoid them: the per-primitive factor becomes a scalar `htpi = 1/(4p)`, declared as `T(0.25)/v_p[prim]`.

**[11]** All the generated kernels compile warning-free with both compilers. Next, the regression suite. I'm adding two `shg` variants (default tiles, and minimal tiles to exercise the full-tile and overlapping-tile paths). The bench scripts will apply `method='shg'` only to same-center kernels; different-center kernels keep their defaults.

**[12]** Running the regression suite with both compilers in the background, kept off the timing core:

**[13]** While the regression suite runs, I'm generating and building the same-center benchmark: all same-center VRR and HRR kernels with LA+LB ≤ 8; variants `orig`, `ng1`, `ng` (round 2) and `ng_shg`.

**[14]** Waiting for the regression suite and the build:

**[15]** The clang run didn't start: the same shell-grouping mistake as last time, which left the log variable unset for the second command. GCC's run is still going. Starting clang separately:

**[16]** 36 failures: every same-center kernel with `shg` (9 kernels × 2 precisions × 2 variants), with relative error 1.4. The exact check passed for these same shell pairs, so the generated formula isn't the problem.

The likely cause is the test inputs. The regression harness draws P−G independently for every primitive. For a real same-center pair P = A for every primitive, so P−G is identical, and the `shg` kernels rely on that by using primitive 0's value. Checking the input generator:

**[17]** Confirmed: `make_inputs` draws P−G independently for every primitive, which can't happen for a real same-center pair (P = A). I'll give the input generators a same-center flag that uses one P−G for all primitives. The sweep's physical inputs need the same check:

**[18]** The physical inputs have the same problem: they place B 2.5 bohr from A even for same-center kernels, so P differs between primitives. The Cartesian same-center kernels never noticed, because the reference used the same inputs, but those inputs aren't a real same-center pair.

I'll fix all three places for same-center kernels: P−G shared across primitives in the random test inputs, B = A in the physical inputs, and shared P−G in the timing inputs. That is the physical situation, and the Cartesian kernels' timings don't depend on these values.

**[19]** Rerunning the regression suite with both compilers, this time as two separate background commands:

**[20]** While those run, I'm rebuilding the sweep binaries with the corrected inputs. This is build only, nothing is timed until the machine is idle:

**[21]** Clang passes all 770 checks (11 generator settings × 70 cases), including every `shg` same-center kernel. GCC is still compiling:

**[22]** Both compilers pass all 770 checks, and no warnings come from the new generator's code. The machine is idle, so starting the same-center timing run: 73 kernels, 4 variants, 128,000 points, 5 repeats with layouts, CPU 5.

**[23]** While the timing runs I'll keep the machine otherwise idle. When it finishes, the per-kernel results by nprim will show whether the small kernels need a fallback to the current method at small nprim.

**[24]** The table helper expects all four kernel groups; this run only has the same-center ones. A direct analysis instead:

**[25]** The scheme pays off, and is exact, but needs a fallback for small VRR kernels at nprim = 1:

| | nprim 1 | nprim 2 | nprim 10 |
|---|---|---|---|
| VRR same-center vs round 2, GCC | 0.93× | 1.73–1.79× | 3.0–3.6× |
| VRR same-center vs round 2, clang | 1.00–1.03× | 1.74–1.87× | 3.3–4.0× |
| HRR same-center vs round 2, GCC | 1.24–1.34× | 1.40–1.64× | 2.2–2.7× |
| HRR same-center vs round 2, clang | 1.19–1.33× | 1.31–1.56× | 2.3–2.8× |

At nprim = 10 that is about 5× faster than your original for VRR same-center kernels. Accuracy is equal or slightly better than the original (worst 5.8e-16 double, 3.6e-7 float), and no kernel is flagged.

At nprim = 1 the small VRR same-center kernels (LA+LB ≤ 6) lose, by up to 0.55×. That's the tile-plus-finish overhead without enough primitives to amortize it. From LA+LB ≥ 7 `shg` wins even at nprim = 1.

So, as planned, VRR same-center kernels will contain both bodies and switch at run time: the round 2 code below `SNK_SHG_MIN_NPRIM` primitives, `shg` from there on. The generator sets the default from the operation counts: 1 where `shg` is at most 0.75× the current cost at nprim = 1 (LA+LB ≥ 7), 2 elsewhere. HRR same-center kernels use `shg` at every nprim. Checking the nprim = 2 cases individually before implementing:

**[26]** The fallback can be simple:
- **nprim ≥ 2:** `shg` never loses to round 2 (worst 1.02–1.04×).
- **nprim = 1:** it loses for the small VRR same-center kernels, and with GCC even for K|S same-center (0.72×).

So VRR same-center kernels will use `shg` from 2 primitives on (`SNK_SHG_MIN_NPRIM` = 2) and the round 2 code below that. HRR same-center kernels use `shg` always: at nprim = 1 they are 1.2–1.3× faster on average, worst case 0.88×. Implementing the dual-body VRR kernel:

**[27]** Implementing it. `generate_vrr` gets an internal option to emit its normal kernel as a static helper inside another file. A same-center VRR kernel then contains that helper (the round 2 body), the `shg` body in its own non-inlined function, and a small public function that dispatches on nprim. `method='auto'` will select `shg` for same-center kernels when tiling is on, since the measurements show it never loses with the fallback.

**[28]** `method='auto'` now selects `shg` for same-center kernels, so the sweep's `ng` variant becomes round 3. As the round 2 baseline I'm adding `ng2`, generated from the committed round 2 generator (`06e78a7`), the same way `orig` and `ng1` come from git. The regression suite gets a variant that forces the fallback path (`shg_min_nprim=4` with its 3 primitives). Quick generation and compile test first:

**[29]** Everything compiles warning-free. The fallback kernel, the `shg` kernel and the dispatch are all in place, and kernels generated with tiling switched off keep the plain recurrence. Starting the two regression runs as separate background commands:

**[30]** While those run, I'm checking that the different-center kernels are unchanged: generating all of them with both the round 2 and current generators and comparing the files byte for byte.

**[31]** All 73 different-center kernels are byte-identical to round 2, so their round 2 timings still hold and only the same-center kernels need new timings. Waiting for the regression suite:

**[32]** Both compilers pass all 840 checks (12 settings × 70 cases), including the forced fallback path, with no warnings from generated code. Building and then timing the final same-center sweep: `orig`, `ng1`, `ng2` (round 2) and `ng` (current), 5 repeats.

**[33]** While the sweep runs I'll update the documentation, which is light work that stays off the timing core. First the generator's option descriptions in `codegen.py` and `README.md`:

**[34]** Waiting for the same-center sweep to finish:

**[35]** The final same-center results are clean:

| same-center, all 72 kernels | nprim 1 | nprim 2 | nprim 10 |
|---|---|---|---|
| vs round 2, GCC (double / float) | 1.08 / 1.13 | 1.59 / 1.71 | 2.65 / 3.17 |
| vs round 2, clang | 1.08 / 1.12 | 1.55 / 1.76 | 2.88 / 3.46 |
| vs your original, GCC | 1.16 / 1.25 | 1.67 / 1.85 | 3.94 / 3.71 |
| vs your original, clang | 1.23 / 1.28 | 1.77 / 2.05 | 4.37 / 4.45 |

- **Peak:** VRR same-center kernels at nprim = 10 reach 5–5.4× over your original (up to about 10× for individual kernels).
- **Slowdowns:** no kernel is significantly slower than either your original or round 2. The nprim = 1 fallback removed all of the earlier losses.
- **Accuracy:** equal or better (worst 6.1e-16 double, 3.6e-7 float).

Writing the summaries:

**[36]** The summaries are written. Next the round 3 report. As with round 2, it ends with your prompts and my console output since round 2 was concluded, so I'm checking what the session log recorded for those turns:

**[37]** The log has your prompts and the longer messages, but again misses many short progress messages. As for round 2, I'll fill those in from the conversation and mark the two responses that a safety classifier withheld.

First a round 3 section in `bench/README.md`:

**[38]** Next the round 3 report. A build script computes every number from the data (the round 2 approach), including an operation-count table for the same-center kernels from the generator's cost model:

**[39]** Writing the reconstructed console output for the round 3 turns. Messages the log recorded are pulled from it exactly by timestamp, and the rest are copied from the conversation:

**[40]** Now the report builder, which assembles the text sections, the computed tables, the per-kernel results and this appendix:

**[41]** Both checks pass: all 146 kernels are byte-identical to the timed ones and compile warning-free. Copying the report into the repo:

**[42]** Last, updating my notes for future sessions: round 3's state, and the fact about Q-Chem's flow that ruled out converting to pure functions inside the kernels.

**[43]** The same-center kernels now use the paper's separation, and they are 2.6–3.5× faster than round 2 at 10 primitives and 1.6–1.8× at 2. Outputs, inputs and the host flow are unchanged, and no kernel got slower. Nothing is committed yet; the different-center kernels and your local `snk_integral_codegen` folder are untouched.

**What the generator does now.** For a same-center pair every primitive has P = A, so each integral splits into a few exponent-dependent scalars per grid point and an angular part that depends only on P − G:

  [x^e] = (−1)^D Σᵢ (Δⁱxᵉ)(PG) · Γ_{D,i},  Γ_{D,i} = Σ_prim ratio·(tpi/2)ⁱ/i!·Σⱼ C(i,j)(−1)ʲ·F_{D−2i+j}

- **Per primitive:** only the Γ's are accumulated; for G|G that's 20 operations instead of 805.
- **Once per grid point:** the angular part, 465 operations for G|G.
- **Exactness:** this is the closed form of the same-center recurrence the generator already used, so it's an exact identity rather than an approximation. It matched the existing recurrence exactly, in rational arithmetic, for all 3,239 same-center integrals up to LA+LB = 8, including SP/SPD.
- **Single primitive:** small VRR kernels were slower with the new scheme at nprim = 1 (down to 0.55×). So VRR same-center kernels keep the round 2 code for calls with fewer than 2 primitives, adjustable with `SNK_SHG_MIN_NPRIM`. HRR same-center kernels use the new scheme always.
- **Selection:** `method='auto'` picks it for same-center kernels; it's also available explicitly as `method='shg'`.

**Results** (72 same-center kernels, S|S excluded, 128,000 points, 5 repeats; double / float):

| | nprim 1 | nprim 2 | nprim 10 |
|---|---|---|---|
| vs round 2, GCC | 1.08 / 1.13 | 1.59 / 1.71 | 2.65 / 3.17 |
| vs round 2, clang | 1.08 / 1.12 | 1.55 / 1.76 | 2.88 / 3.46 |
| vs your original, GCC | 1.16 / 1.25 | 1.67 / 1.85 | 3.94 / 3.71 |
| vs your original, clang | 1.23 / 1.28 | 1.77 / 2.05 | 4.37 / 4.45 |

- **Best individual kernels:** up to 9.8× (GCC) and 10.7× (clang) over your original.
- **Slowdowns:** no kernel is significantly slower than your original or round 2.
- **Accuracy:** at the original's level, and no kernel is flagged as less accurate. I said "equal or better" earlier; that was slightly too strong, because with clang the worst float error on physical inputs is 3.6e-7 vs 3.1e-7.
- **Regression and compile checks:** all 840 regression checks pass with both compilers, and all 146 kernels compile warning-free with `-O3 -Wall -Werror`.
- **Different-center kernels:** byte-identical to round 2 (all 73 checked), so their round 2 numbers still apply.

**Two things to know:**
- **Assumption:** the new kernels read P − G from the first primitive and assume all primitives of a same-center call share it, which holds when A = B. Please confirm Q-Chem only calls the same-center kernels for pairs with exactly A = B.
- **Test inputs fixed:** the test and benchmark inputs had been giving same-center kernels a different P − G for every primitive, which no real same-center pair produces. The old kernels accepted that because the reference used the same inputs. Same-center inputs are now physically consistent, with B = A and one P − G for all primitives.

The write-up is `bench/ROUND3_REPORT.md`, which covers the paper, the derivation, the conversion-to-pure and Hu/literature assessments, results for every kernel, and your prompts with my console output. Raw data is in `bench/results/zen5/round3/`.

Should I commit and push this as round 3?

### Prompt 8 (2026-12-01 23:04:14 UTC)

> Yes, thank you. Please write a report as detailed as the round 2 report, including a summary of the paper, your own derivations, a summary of changes to the generator, speedups for every kernel, and an appendix with prompts and responses. This may be committed and pushed as round 3.

#### Console output for prompt 8

**[1]** I'll expand the round 3 report to round 2's level of detail, then commit and push. First I'm checking what the session log has for the end of the last turn and for this prompt, for the appendix:

**[2]** Status: I'm expanding the round 3 report to round 2's level of detail. Round 2 had a "where does the time go" section, so I'm first running a short test of a suspected bottleneck in the largest same-center kernels. They now run at only about 6% of arithmetic peak in double, which suggests that writing their 225 outputs, with power-of-two output strides, dominates. The test compares batch size 128 with batch sizes 120 and 136, whose output strides are not powers of two:

**[3]** Status: the batch-size test is still running in the background. Meanwhile I'm collecting the report's numbers: timing precision, the lowest and highest speedups, and how the kernels round 2 reported as slower than the original fare now. All of round 2's significantly slower kernels were same-center kernels, so round 3 should fix them; checking:

**[4]** Confirmed, and the effect is large. In double precision the large same-center kernels run about 3× faster when the batch size is 120 or 136 instead of 128. Examples, ns per grid point at nprim = 2, GCC:

| batch size | VRR G\|G same-center | HRR G\|G same-center |
|---|---|---|
| 128 | 56.6 | 57.5 |
| 120 | 19.7 | 19.3 |

With 128 points the 225 output arrays are exactly 1 KB apart, so they compete for a handful of L1 cache sets. The round 2 kernels are hit the same way, and float is barely affected. This goes into the report's analysis section. Next, saving that data and measuring compile time and code size of the same-center kernels (round 2 vs round 3), which the round 2 report also listed:

**[5]** Compile time and code size are about the same as round 2 (all 73 same-center kernels: GCC 107 s vs 100 s total, clang 30 s vs 30 s, `.text` slightly smaller), even though VRR kernels now carry both bodies. To write an accurate summary of each paper, I'm extracting their abstracts and section headings as text:

**[6]** I have what I need for the paper summaries. One thing to fix before writing: the appendix draft includes two progress messages I wrote into the reconstruction file but never actually printed ("The report builds…" and "The report reads correctly…"). Removing them so the appendix contains only real console output:

**[7]** Now the report text itself. First checking a few details of the generator changes so section 4 describes them exactly:

**[8]** Writing the expanded report template: the text sections, with placeholders the build script fills from the data.

**[9]** Before the build script, verifying a few statements the template makes about the tooling (layout variation, line counts):

**[10]** Now the build script that fills the template from the data:

**[11]** Most sections read correctly. Fixes needed:
- The plan excerpts in sections 2.3 and 8 still say "the plan" and mention a decomposition in `shg.py` that the final code doesn't use.
- The batch-size text overstates the effect: the kernels with few outputs (D|D, K|S) are unaffected, and float gains nothing.
- Two sentences in 6.3 and 6.6 need to match the tables exactly.

Locating the plan wording:

**[12]** The clang HRR G|G float case at nprim = 1 is real: about 0.89x of round 2 in both runs (1832 vs 1642 µs, and 1839 vs 1622 µs), though still faster than the original. The report will say so instead of calling it noise. Applying the corrections:

**[13]** Checking two numbers I wrote into the new text before trusting them: the GCC ratio for the same HRR G|G case, and the round 2 gains at other batch sizes:

**[14]** Fixing a small notation slip (the number of radial scalars is ⌊D/2⌋ + 1, not D/2 + 1), then adding this turn's messages to the appendix source:

**[15]** Building the final report and copying it into the repo. The round 3 section of `bench/README.md` also gets the batch-size finding:

**[16]** Report and README are in place. Committing round 3 to `experimental/codegen-optimizations` and pushing:

**[17]** Round 3 is committed and pushed to `experimental/codegen-optimizations` as commit `ed7cf3a`. The full report is `bench/ROUND3_REPORT.md`, about 290 KB.

**What the report covers:**
- **The papers:**
  - **Golze et al.:** the problem it addresses, Hobson's theorem, solid-harmonic Gaussians as operators, the two-center and three-index schemes, and its reported speedups.
  - **Hu et al.:** a summary of their vector-coupling method.
  - **Fit with our kernels:** why the separation works for same-center kernels and not for different-center ones.
- **My derivations:**
  - the paper's route via Hobson's theorem, worked through step by step;
  - a full proof by induction of the closed form the generator uses;
  - a worked example showing the two routes agree only through the Boys recursion. That is why the generator uses the closed form: it matches the old kernels for any input values.
  - the split into separate x, y and z factors, hand-checked examples (p|s, p|p, f|s), and excerpts of the generated code.
- **Changes to the generator:** `shg.py`, the `codegen.py` functions, how a generated kernel is laid out, the interface assumptions, and the test and benchmark changes.
- **Speedups for every kernel:**
  - overview tables of round 3 vs your original and vs round 2 for all 72 same-center kernels, both compilers;
  - per-configuration tables with times, standard deviations, round 1/2/3 speedups and errors;
  - group and per-LA+LB tables, plus sections on where the gains come from, the 1-primitive cutoff, and accuracy.
- **Appendix:** your 8 prompts since round 2 and my console output.

**New in the expanded version:**
- **Batch size:** in double precision, the same-center kernels with many outputs (F|F up to G|G) run 1.4–3× faster with 120 or 136 points per batch than with 128.
  - With 128 points the output arrays are exactly 1 KB apart, which points to cache conflicts between them. I didn't investigate the mechanism further.
  - D|D, K|S and float kernels are unaffected.
  - The round 2 kernels have the same problem. Different-center kernels weren't tested.
  - If Q-Chem uses 128-point batches, trying a batch size of 120 in double may be worthwhile.
- **One case where round 3 is slower than round 2:** clang, HRR G|G same-center, float, 1 primitive runs at about 0.89× of round 2 in both runs, though still faster than your original. It doesn't meet the "significantly slower" threshold, so the summary of no regressions stands, but I had called it noise earlier and it isn't. I didn't add a special case for it.
- **Compile time and code size:** about the same as round 2.

**Two things to know:**
- **Appendix correction:** the earlier draft of the appendix had two progress messages that I never actually printed. I removed them, so the appendix now contains only real output.
- **Commit message:** the rounds 1 and 2 commits start with "[EXPERIMENTAL, TEMPORARY]", but this one doesn't. Adding it would need an amend and a force-push, which I'll only do if you want it.

Still open from before: please confirm Q-Chem only calls the same-center kernels when A = B exactly. The new kernels read P − G from the first primitive only.

### Prompt 9 (2026-12-01 23:40:14 UTC)

> I see this in the README: "'shg' (same-center kernels only) separates the integrals into a radial part that depends on the exponents (a few scalars per grid point, accumulated over the primitives) and an angular part that does not (evaluated once per grid point after the primitive loop), following the solid-harmonic Gaussian scheme of Golze et al., J. Chem. Phys. 146, 034105 (2017); see shg.py and bench/ROUND3_REPORT.md. The outputs are the same Cartesian integrals." So the SHG code outputs cartesian integrals (L+1)(L+2)/2 instead of pure integrals (2L+1)? Is the point that for same-center cases, it is better to do the integrals in the pure basis regardless of whether or not the actual shells involved are pure/cartesian?

#### Console output for prompt 9

**[1]** Yes, the `shg` kernels still output Cartesian integrals: (LA+1)(LA+2)/2 × (LB+1)(LB+2)/2 per block, the same values in the same order as before. But no, the point isn't that the pure basis is better. The speedup comes from an idea in the paper that doesn't depend on the basis at all.

**Where the speedup comes from.** For a same-center pair, every primitive has the same P − G. Each integral then splits into two parts:
- **Radial part:** depends on the exponents, but is just a few numbers per grid point.
- **Angular part:** a polynomial in P − G that is the same for every primitive.

So the kernel sums only the few radial numbers over the primitives, then builds the angular part once per grid point. The old recurrence ran in full for every primitive. Golze et al. present this in the pure basis because pure functions were their target, but the split holds for Cartesian functions too. The kernels use the Cartesian version, which I proved exactly equal to the old recurrence (report section 3.3). They contain no solid harmonics at all.

What the kernel computes for G|G, per grid point:

| quantity | count |
|---|---|
| Cartesian outputs (15 × 15) | 225 |
| pure outputs, if they were wanted (9 × 9) | 81 |
| distinct values among the 225 | 45 |
| numbers summed over primitives (the radial part) | 5 |

So the work in the primitive loop isn't on Cartesian or pure integrals but on those 5 numbers. Whether your shells are pure or Cartesian doesn't affect the kernel: it gives the host the same Cartesian outputs as before, and the host converts the contracted matrices to pure as it does now.

The name `shg` credits the paper rather than describing the output, so the README sentence can easily be misread. I can reword it to say plainly that no pure integrals are computed, if you'd like.

One related point: these kernels now spend most of their time writing outputs, so emitting fewer values could speed them up. That could mean 81 pure outputs, or only the 45 distinct values. Either would change how the host reads the outputs, so I've left it as an open option (report section 7).

### Prompt 10 (2026-12-01 23:43:24 UTC)

> For all kernels: are repeated values recomputed or only computed once and assigned? You say for instance that there are only 45 distinct values among the 225 total. Do we only compute these 45 and then assign to the 225 integral buffer slots, or do we actually compute each one? Is it possible to design the code generator so that we do not recompute any non-distinct values?

#### Console output for prompt 10

**[1]** I'll answer from the generated code itself rather than from memory, checking three kinds of kernels: the new same-center kernels, the round 2 body they fall back to for one primitive, and the different-center kernels.

**[2]** No values are recomputed in any kernel. Every repeated value is computed once, stored in a temporary, and that temporary is written into each slot that needs it. What is repeated is the store, not the arithmetic.

I checked all 146 kernels the current generator produces, loop by loop:

| kernels | output loops | loops with repeated values | repeated values recomputed |
|---|---|---|---|
| same-center | 191 | 84 | 0 |
| different-center | 101 | 0 | 0 |

- **Same-center:** for G|G the finish step computes 45 values and makes 225 stores. The 465 operations I quoted for G|G count each of the 45 once. In code it looks like `integral_1[g] = s_u_0_1_1_0;` … `integral_3[g] = s_u_0_1_1_0;`.
- **Single-primitive fallback (round 2 body):** the same holds, because the generator merges identical expressions. P|P computes 6 values for its 9 outputs:
  ```c++
  const T x2 = PGy[g]*x1;   // x·y value, computed once
  { const T r = x2; ... integral_1[g] = r; }   // (x|y)
  { const T r = x2; ... integral_3[g] = r; }   // (y|x)
  ```
- **Different-center:** no two outputs are equal, because with A ≠ B the integral for (x|y) differs from (y|x). Intermediate values shared between outputs are already computed once by the round 2 machinery.

So nothing is left to remove on the arithmetic side. Avoiding the duplicate stores as well is possible, but it changes what the host receives:

- **What the change would be:** the kernel writes only the distinct values (45 for G|G) to a compact array. The generator also emits a small fixed table mapping each Cartesian pair (a, b) to its value. The host's contraction then reads `out[map[a][b]]` instead of `out[a][b]`. That's a host-code change, so it would be an optional generator setting with today's layout as the default.
- **Why it might pay off:** stores are now what limits the large same-center kernels in double (report sections 6.9 and 7). Writing 45 values instead of 225 is 5× fewer stores for G|G, and it would probably also avoid most of the 128-point batch-size penalty. I haven't measured either effect.
- **Cost:** a moderate generator change plus regression and timing runs, mostly reusing the existing tooling.

Do you want me to add it as an optional output layout and measure it, or leave it until you've decided how the host would use it?

### Prompt 11 (2026-12-01 23:48:16 UTC)

> Thank you. Let's just save this in the round 3 document as a future direction. Can you update main.py to also reflect all of our changes? I would like examples detailing the use of each of the options for each type of kernel, with comments.

#### Console output for prompt 11

**[1]** I'll start by reading `main.py` and the generator's current option signatures:

**[2]** The repo's `multishells.py` lists only single shells. The generator still supports multishells (SP, SPD) through an extra `v_ratios` argument, and the tests add those entries at run time. Checking where that argument goes in the signature, so the examples can describe it correctly:

**[3]** Writing the new `main.py`. Plain `python main.py` keeps the two original examples, so the README's Usage section stays correct. `--all` runs every example, each into its own directory, because different options generate kernels with the same name:

**[4]** The generator creates `dname` with `mkdir(exist_ok=True)` but not `parents=True`, so nested example directories like `SNK_EXAMPLES/vrr_diff_methods/dag` would fail. The README says `dname` "will be created if it does not exist", so letting the generator create parent directories too is a small fix in line with that. Applying it:

**[5]** Running every example in a scratch directory, then compiling everything it generates with both compilers and `-Wall -Werror`:

**[6]** All 16 examples ran in 15 s, and plain `python main.py` still produces the two original kernels. Compiling everything generated, and checking that each example's comment matches its generated code (fallback present or absent, the threshold macro, tile size, untiled structure, `v_ratios` argument):

**[7]** Many files fail, but this time I added `-Wextra`, which is stricter than the `-Wall -Werror` used in every earlier check. Looking at the actual diagnostics before drawing conclusions:

**[8]** With the `-Wall -Werror` standard used for every earlier check, all 32 generated files compile cleanly under both compilers. The extra `-Wextra` warnings are only unused parameters in internal helper functions, which all share one signature. The original generator's kernels already fail `-Wall` with unused variables, so nothing here is a regression.

The checks confirm each example's comment matches its code:
- **Same-center VRR:** contains the fallback and the `SNK_SHG_MIN_NPRIM` value given (2, 1 or 4).
- **Explicit recurrence or untiled:** no `shg` part.
- **Same-center HRR:** `shg` with no HRR step, unless a recurrence method is forced.
- **Tile size:** `tile32k` sets 32768.
- **Multishells:** take `v_ratios` before `nprim`.

One example is pointless as written: `greedy_min_live=16` on F|D produces exactly the default kernel, because F|D is above both thresholds. Finding a kernel where the threshold actually matters:

**[9]** For D|P (different center) the threshold changes the generated order, so the example will use it. Applying that and three comment refinements, so that comments describing measured behaviour say "on average" where the data does:

**[10]** The README paragraph landed between the usage code block and the sentence explaining it ("where `MSA`, `MSB` are…"). Moving it after that explanation, then getting the session-log timestamps for the appendix:

**[11]** Now the future direction in the round 3 report (section 7), plus the `main.py` examples and the directory fix in its list of changes. Rebuilding the report with this session's later prompts added to the appendix:

**[12]** One number in the new section is off: "2.5–5x for the other large kernels" is wrong at the low end. K|S has 45 outputs that are all distinct, so there is nothing to save there, and J|P is 2.4x. Correcting it:

**[13]** I've saved the idea of storing each distinct value only once as a future direction in the round 3 report, and rewritten `main.py` with commented examples of every option for every kernel type. Nothing is committed yet.

**Round 3 report:** new section 7.1, "Storing each distinct value once", with:
- the check showing no value is computed twice in any of the 146 kernels;
- the proposed optional layout (distinct values only, plus a map the host uses to find each pair's value);
- the expected reduction in stores: 5× for G|G, 4.7× for H|F, 3.6× for F|F, 2.4× for J|P, and none for K|S, whose outputs are all distinct. None of this is measured.

The report's list of changes now also covers `main.py` and the directory fix below. The appendix now runs through this prompt.

**`main.py`:**
- **Usage:** `python main.py` still generates the two original examples, so the README's Usage section stays correct. `--list` lists the examples, `--all` runs every one, and `python main.py NAME` runs one. Each example writes into its own folder under `SNK_EXAMPLES/`, because several produce the same kernel with different options.
- **Header comments:** what each kernel type computes, the kernel arguments (including `v_ratios` for multishells), a summary of every generator option, and the compile-time macros.
- **16 examples, by kernel type:**
  - **VRR, different center:** each `method` (`auto`, `dag`, `hgp`, `cse`), each `store_order`, `greedy_min_live`, and tiling (`None`, 32 KB).
  - **VRR, same center:** the default `shg` kernel, `shg_min_nprim` set to 1 and 4, the older recurrence kernels (tiled and untiled), and explicit `shg` with the greedy statement order.
  - **HRR, different center:** the default, `method` and `hrr_method` choices, store order, untiled, and the case where no kernel is written because a shell has L = 0.
  - **HRR, same center:** the default `shg` kernel, and the base integrals plus HRR step instead.
  - **Multishells:** SP and SPD, which `multishells.py` doesn't list, so the example adds them.

All examples generate in about 15 s. The 30 generated files compile with `-Wall -Werror` under GCC and clang, and I checked that each comment matches the code it produces.

**Two other changes:**
- **`codegen.py`:** the output directory is now created together with any missing parent folders, which the nested example folders need. The README already said the directory "will be created if it does not exist". The generated code is unchanged.
- **`README.md`:** a short paragraph in Usage points to the examples.

The changed files are `main.py`, `codegen.py`, `README.md` and `bench/ROUND3_REPORT.md`. Should I commit and push them?

### Prompt 12 (2026-12-02 00:02:33 UTC)

> Thank you. Please review the codebase so far for any code which is unused, redundant, or unnecessarily long/complex. Then, upon confirmation of function and performance, please review the round 3 document once more and commit/push the changes. This may conclude round 3.

#### Console output for prompt 12

**[1]** I'll start with an inventory of the code, then read each file looking for unused, redundant or overly complex code.

**[2]** Lint findings are minor: a few `f`-strings with no placeholders, three unused locals, and one unused import. Only two definitions are never referenced: `MULTISHELLS_LMAX` (original file) and `shg.check_against_os` (the verification routine, which has no entry point). Now reading the code itself for redundancy and complexity, starting with `codegen.py`:

**[3]** Findings in `codegen.py` so far:
- `write_hrr_step` and `write_shg_finish` are nearly duplicate functions.
- The `SNK_NOINLINE` macro block and the four prototype strings are written out in two or three places.
- `is_grid_dependent` is a one-line wrapper.
- `greedy_order` keeps a heap it never uses as one: it scans the whole list each step and re-heapifies.
- `write_prim_kernel` takes `LAmax`/`LBmax`, which it never uses.
- `generate_vrr` has an if/else whose branches end in the same call, and an import inside the function.

Now `recurrences.py`:

**[4]** `recurrences.py` mixes your original code with code added in the rounds. Findings:
- **Our code:** `build_HGP_dag` computes `LA`/`LB` and never uses them.
- **Your original code, harmless:**
  - `do_VRR_multishell` and `do_HRR_multishell` repeat the six-level loop of `vrr_targets_multishell`.
  - `get_hrr_blist` has two near-identical branches.
  - `HRR_ltr`/`HRR_rtl` duplicate their whole body for the same-center case.
  - Two error messages are wrong: one says "expects 10 arguments" while checking 13, and one names the wrong function.

Next the bench scripts and the remaining small files:

**[5]** Two bench findings so far:
- **`bench.py`:** the round 1 timing harness, fully superseded by `sweep.py`, and its docs are out of date (they say the default `store_order` is `'end'`).
- **`opcount.py`:** knows nothing about `shg`. Its `auto` column, documented as "what the generator picks by default", still reports the old recurrence for same-center kernels.

Checking which shared helpers `bench.py` alone uses, and whether it still runs at all:

**[6]** `bench.py` no longer works with its default settings: its stride-padding variant can't find the buffer pointers that round 2 removed. It's superseded by `sweep.py`, so I'll delete it. No shared helper becomes unused as a result. Checking the bench scripts for functions duplicated between files:

**[7]** Review complete. Before changing anything, I'm saving a snapshot of the current generator, so every cleanup can be checked against the timed code by comparing generated output byte for byte:

**[8]** `MULTISHELLS_LMAX` is in your original `multishells.py`, a public module that outside code may import, so I'll leave it. Now the `codegen.py` cleanups:

**[9]** `codegen.py` is lint-clean and down from 887 to 835 lines. Next `recurrences.py`: simplifications that leave every generated expression unchanged, plus the two wrong error messages:

**[10]** `recurrences.py` is down from 493 to 403 lines. Next `codestrings.py`, which spells out every argument list three times (template, float, double). Checking its tail before turning it into one table:

**[11]** The table version reproduces the original argument lists exactly. The only differences are four comment fixes in the generated headers: `v_PAy`, `v_PAz`, `ABy` and `ABz` had been described as "(Px - Ax)" and "(Ax - Bx)". `codestrings.py` goes from 86 to 40 lines.

Next:
- **`shg.py`:** give the exact verification a command-line entry point (`python shg.py`), so it isn't dead code.
- **Bench tools:** remove the broken `bench.py`; let `sweep.py` reuse the shared generation script instead of its own copy; teach `opcount.py` about `shg`.

Checking how `sweep.py` names its source directories first, since the generation script may be part of that hash:

**[12]** This turned up a real bug. `sweep.py` decides when to regenerate kernels by hashing the generator files, and exports past generators from git, using a hard-coded list of four files that doesn't include `shg.py`. So an edit to `shg.py` alone would silently reuse stale kernels, and a round 3 commit could not be exported as a comparison variant. Fixing it with one shared file list and one export function, which skips files a commit doesn't have:

**[13]** Next `opcount.py`. So that it can't drift from the generator, it will get its `shg` expressions from the same helper `generate_shg` uses. I'm adding that helper now:

**[14]** All files are lint-clean, and the code is down from 3,139 to 2,835 lines. Now confirming function and performance. Starting the two long checks in the background on separate cores:
- the full regression suite, under both compilers;
- the new `python shg.py` exact verification.

**[15]** While those run: comparing the code the cleaned-up generator produces against the timed round 3 kernels, and against the pre-cleanup snapshot across a grid of non-default options. That grid is every option `main.py` demonstrates, applied to every kernel with LA+LB ≤ 5, plus the SP/SPD multishells. Doc comments are ignored in the comparison because four of them were deliberately corrected:

**[16]** Function check, first part: all 2,064 generated files across 14 option settings are identical before and after the cleanup, apart from the four corrected doc comments. All 146 default kernels are identical to the ones timed for round 3. Compiled code and performance are therefore unchanged by construction.

The exact `shg` check runs in 2 s via `python shg.py`. Its count (3,219) differs from the 3,239 in the report because my earlier check used a slightly different set of multishell pairs. I'm adding SP|SPD so the runner covers both orders of every multishell pair it tests, and will cite the runner's count. Then testing `opcount.py` and the `main.py` examples:

**[17]** `opcount.py` now reports what the generator actually builds: for example, VRR G|G same-center shows 20 operations per primitive plus 465 once per grid point. All 32 files the `main.py` examples generate compile without warnings under both compilers. While the regression runs finish, updating the docs for the removed `bench.py` and the new `python shg.py` check:

**[18]** While the regression runs finish, updating the round 3 report: the exact-check count, the renamed finish-step function, the `python shg.py` entry point, and a new subsection 4.8 recording this review and its verification. The `codegen.py` line counts in section 4 will now be computed from git at build time rather than typed in:

**[19]** With clang, all 840 regression checks pass with no warnings. Continuing the report edits:

**[20]** While the GCC regression finishes, re-reading the report's text sections for anything stale after this round's later changes:

**[21]** Two small fixes in those sections: one over-long line, and "`common.make_inputs`" refers to a C++ function inside `common.py`, not a Python function, so I'm rewording it:

**[22]** The GCC regression is still compiling (GCC takes longer than clang). Once it finishes, a short timing run with the cleaned-up `sweep.py` will serve as the performance check. That run also exercises the new git export, since it rebuilds the round 2 generator from commit `06e78a7`.

**[23]** The GCC regression is on cores 12–17 and their SMT siblings. The timing run pins to CPU 5, on another CCD, so I can start it now with its build jobs on cores 18–23 and siblings:

**[24]** While both runs proceed, adding this turn's messages so far to the appendix source:

**[25]** Checking that the report builds with the new placeholders while the runs finish (with a temporary timing table):

**[26]** Two wording fixes from the test build: a line that ran on into the next sentence, and a bullet that just says "`python shg.py`;" without saying what it confirms:

**[27]** Both background runs are still going: the GCC regression and the timing sweep, which has to compile the original generator's large kernels. I'll continue as soon as they report.

**[28]** Waiting for the GCC regression run and the timing sweep to finish. I'll resume when they report.

**[29]** Both runs are still in progress: the GCC regression suite, and the timing sweep, which has to compile the original generator's large kernels first. I'll pick up as soon as they finish.

**[30]** The timing sweep finished, and the git export worked: the three old generators were exported without `shg.py`, as intended. The GCC regression has printed no results yet, so checking that it's alive before comparing timings:

**[31]** The cleaned-up `sweep.py` reproduces the report's timings: every case is within 0.94–1.04 of the report run, inside the usual run-to-run variation, with the same speedups over the original. Since compiled code is identical, this mainly confirms the bench tooling. Writing that table into the report:

**[32]** Archiving those timings with the other round 3 data and citing the file in the report:

**[33]** There's an untracked `.main.py.swp`, a vim swap file, which suggests `main.py` is open in an editor. I won't commit the swap file. Checking that `main.py` on disk is still the version I tested, unchanged since the snapshot at the start of this review:

**[34]** `main.py` on disk is exactly the tested version. The swap file is from a vim session opened after my last edit, presumably yours, so I'll leave it alone and keep it out of the commit.

Only the GCC regression is still running: it compiles the original generator's kernels in a single translation unit, which takes GCC a while. I'll finish the report and commit once it passes.

**[35]** With GCC, all 840 regression checks also pass with no warnings, so function and performance are both confirmed. Before building the final report, checking how the session log recorded this turn's interruptions (a "Tool loaded." message and the background-task notifications), so the appendix describes them correctly:

**[36]** The log records the background-task notifications as automatic events, and doesn't record the "Tool loaded." message at all. The appendix will say in its notes that such automatic messages are not prompts. Building the final report, then a last read-through before committing:

**[37]** The report reads correctly. Committing the conclusion of round 3 (without the editor's swap file) and pushing:
