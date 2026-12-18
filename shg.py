#
#   Same-center kernels with an exponent-independent angular part (method='shg')
#
#   For A = B every primitive pair has P = A, so P - G is the same for all primitives. The
#   same-center integral of a Cartesian product x^a x^b = x^e (degree D = |e|) then separates into
#   a radial part that depends on the exponents (contracted over primitives) and an angular part
#   that does not (evaluated once per grid point, after the primitive loop):
#
#       [e] = (-1)^D  sum_{i=0..D/2}  (Lap^i x^e)(PG) * Gamma_{D,i}
#       Gamma_{D,i} = sum_prim ratio * (tpi/2)^i / i! * sum_{j=0..i} C(i,j) (-1)^j scaled_boys_{D-2i+j}
#
#   This is the closed-form solution of the same-center Obara-Saika recurrence (exact, a
#   polynomial identity in scaled_boys, tpi and PG), and it is the Cartesian form of the
#   solid-harmonic Gaussian scheme (Hobson's theorem; Golze et al., J. Chem. Phys. 146, 034105
#   (2017)): the angular factor does not depend on the exponents, so only a few scalars per
#   grid point are contracted. Lap^i x^e is a positive combination of lower monomials; with
#   A_n = n! Gamma_{D,n} it factorizes over the three axes:
#
#       [e] = (-1)^D sum_{i1,i2,i3} A_{i1+i2+i3} X_{I,i1}(PGx) X_{J,i2}(PGy) X_{K,i3}(PGz),
#       X_{n,i}(u) = n! / ((n-2i)! i!) u^(n-2i),       e = (I, J, K)
#
#   which is evaluated as nested partial sums (z, then y, then x).
#

from math import comb, factorial

from sympy import Rational, Symbol

from recurrences import vrr_targets_multishell, vrr_target_blocks

def blocks(vLA, vLB):
    """(LA, LB, D, ratio index or None) for every (LA, LB) block, in output order"""
    nLA, nLB = len(vLA), len(vLB)
    out = []
    for iLA, LA in enumerate(vLA):
        for iLB, LB in enumerate(vLB):
            r = None if (iLA == nLA - 1 and iLB == nLB - 1) else iLA * nLB + iLB
            out.append((LA, LB, LA + LB, r))
    return out

def radial_exprs(D):
    """
    per-primitive A_n = n! Gamma_{D,n} (sign (-1)^D included, ratio not), n = 0..D//2, in terms
    of htpi = tpi/2 = 1/(4p) (a per-primitive scalar, so that no rational constants are printed)
    """
    htpi = Symbol('htpi')
    sb = lambda n: Symbol(f"scaled_boys_{n}[g]")
    sign = -1 if D % 2 else 1
    return [sign * htpi**n * sum(comb(n, j) * (-1)**j * sb(D - 2*n + j) for j in range(n + 1))
            for n in range(D // 2 + 1)]

def prim_targets(vLA, vLB):
    """(exprs, ratio indices, accumulator offset of every block): the per-primitive accumulators"""
    exprs, ratio_idx, offsets = [], [], []
    for LA, LB, D, r in blocks(vLA, vLB):
        offsets.append(len(exprs))
        e = radial_exprs(D)
        exprs += e
        ratio_idx += [r] * len(e)
    return exprs, ratio_idx, offsets

def _xcoef(n, i):
    return factorial(n) // (factorial(n - 2*i) * factorial(i))

def finish_dag(vLA, vLB, acc=None):
    """
    (assignments, outputs) for the step after the primitive loop: the integrals in
    vrr_targets_multishell() order from the accumulators acc(k) (k as in prim_targets) and PG.
    assignments are (Symbol, expr) DAG nodes in dependency order (see codegen.dag_cse).
    """
    if acc is None:
        acc = lambda k: Symbol(f"base_integral_{k}[g]")
    PG = [Symbol(f"PG{c}[g]") for c in "xyz"]
    assignments, memo = [], {}

    def node(key, expr):
        if key not in memo:
            if expr.is_Symbol or expr.is_Number:
                memo[key] = expr
            else:
                s = Symbol("s_" + "_".join(str(k) for k in key))
                assignments.append((s, expr))
                memo[key] = s
        return memo[key]

    def power(axis, n):
        if n == 0:
            return Rational(1)
        if n == 1:
            return PG[axis]
        key = ("p", axis, n)
        if key not in memo:
            node(key, power(axis, n - 1) * PG[axis])
        return memo[key]

    def xterm(axis, n, i):
        return _xcoef(n, i) * power(axis, n - 2*i)

    def W(b, base, K, m):        # sum_{i3} X_{K,i3}(PGz) A_{m+i3}
        key = ("w", b, K, m)
        if key not in memo:
            node(key, sum(xterm(2, K, i3) * acc(base + m + i3) for i3 in range(K // 2 + 1)))
        return memo[key]

    def V(b, base, J, K, l):     # sum_{i2} X_{J,i2}(PGy) W_{K,l+i2}
        key = ("v", b, J, K, l)
        if key not in memo:
            node(key, sum(xterm(1, J, i2) * W(b, base, K, l + i2) for i2 in range(J // 2 + 1)))
        return memo[key]

    def U(b, base, I, J, K):     # sum_{i1} X_{I,i1}(PGx) V_{J,K,i1}: the integral [I J K]
        key = ("u", b, I, J, K)
        if key not in memo:
            node(key, sum(xterm(0, I, i1) * V(b, base, J, K, i1) for i1 in range(I // 2 + 1)))
        return memo[key]

    _, _, offsets = prim_targets(vLA, vLB)
    outputs = []
    bl = blocks(vLA, vLB)
    for (lax, lay, laz, lbx, lby, lbz), b in zip(vrr_targets_multishell(vLA, vLB), vrr_target_blocks(vLA, vLB)):
        LA, LB = lax + lay + laz, lbx + lby + lbz
        assert bl[b][:2] == (LA, LB)
        outputs.append(U(b, offsets[b], lax + lbx, lay + lby, laz + lbz))
    return assignments, outputs

def fused_dag(vLA, vLB):
    """
    (assignments, outputs) of the fused form: the radial scalars of one primitive (one node each) and the
    angular part on them, i.e. the primitive's integrals in vrr_targets_multishell() order (ratios not applied)
    """
    prim, _, _ = prim_targets(vLA, vLB)
    nodes = [(Symbol(f"q_{k}"), e) for k, e in enumerate(prim)]
    assignments, outputs = finish_dag(vLA, vLB, acc=lambda k: nodes[k][0])
    return nodes + assignments, outputs

def check_against_os(vLA, vLB, trials=2, seed=1, unrolled=False):
    """
    Exact check (rational arithmetic) that the shg form (tiled: accumulators + finish; and fused) equals the
    same-center OS recurrence
    (recurrences.build_VRR_dag, or the unrolled do_VRR_multishell) for random scaled_boys, tpi, PG
    and one primitive. Returns the number of integrals checked; raises AssertionError on a mismatch.
    """
    import random
    from recurrences import do_VRR_multishell, build_VRR_dag
    rng = random.Random(seed)
    if unrolled:
        ref_nodes, ref = [], do_VRR_multishell(vLA, vLB, True)
    else:
        ref_nodes, ref = build_VRR_dag(vrr_targets_multishell(vLA, vLB), True)
    prim, ratio_idx, _ = prim_targets(vLA, vLB)
    assignments, outputs = finish_dag(vLA, vLB)
    fused_nodes, fused_out = fused_dag(vLA, vLB)
    Nmax = max(vLA) + max(vLB)
    for _ in range(trials):
        tpi = Rational(rng.randint(1, 97), rng.randint(1, 97))
        val = {Symbol('tpi'): tpi, Symbol('htpi'): tpi / 2}
        val.update({Symbol(f"tpi_{c}"): c * tpi for c in range(2, 2 * Nmax + 2)})
        for n in range(Nmax + 1):
            val[Symbol(f"scaled_boys_{n}[g]")] = Rational(rng.randint(-99, 99), rng.randint(1, 99))
        for c in "xyz":
            val[Symbol(f"PG{c}[g]")] = Rational(rng.randint(-99, 99), rng.randint(1, 99))
        for s, e in ref_nodes:
            val[s] = e.xreplace(val)
        fval = dict(val)                # the fused form: from the inputs only
        for s, e in fused_nodes:
            fval[s] = e.xreplace(fval)
        # a random contraction ratio per block (the last block's is 1), so that mixed-up blocks fail
        ratio = [Rational(rng.randint(1, 97), rng.randint(1, 97)) for _ in range(len(vLA) * len(vLB) - 1)] + [Rational(1)]
        for k, e in enumerate(prim):
            val[Symbol(f"base_integral_{k}[g]")] = e.xreplace(val) * ratio[-1 if ratio_idx[k] is None else ratio_idx[k]]
        for s, e in assignments:
            val[s] = e.xreplace(val)
        for i, (o, fo, r, b) in enumerate(zip(outputs, fused_out, ref, vrr_target_blocks(vLA, vLB))):
            got, want = o.xreplace(val), r.xreplace(val) * ratio[b]
            assert got == want, (vLA, vLB, i, got, want)
            assert fo.xreplace(fval) * ratio[b] == want, (vLA, vLB, i, "fused")
    return len(outputs)

if __name__ == "__main__":
    # python shg.py [lmax]: the exact check for every single-shell pair with LA + LB <= lmax (default
    # 8) and the SP / SPD / SS multishells
    import sys
    lmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    pairs = [((a,), (b,)) for a in range(lmax + 1) for b in range(lmax + 1 - a)]
    pairs += [((0, 1), (0, 1)), ((0, 1, 2), (1,)), ((1,), (0, 1, 2)), ((0, 1, 2), (0, 1)), ((0, 1), (0, 1, 2)),
              ((0, 1, 2), (0, 1, 2)), ((1,), (0, 0)), ((2,), (0, 0)), ((5,), (0, 0)), ((0, 1), (0, 0)), ((0, 0), (0, 0))]
    n = 0
    for vLA, vLB in pairs:
        n += check_against_os(vLA, vLB)
    print(f"shg: all {n} integrals of {len(pairs)} (multi)shell pairs agree exactly with the OS recurrence (tiled and fused)")
