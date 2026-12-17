#
#   Kernels over pure functions (real solid harmonics): the expression DAGs of codegen.generate_pure
#   (EXPERIMENTAL, round 5). python pure.py --check verifies every construction (see the end).
#
#   Output functions: real solid harmonics S_lm in Racah normalization (Helgaker, Jorgensen & Olsen,
#   Molecular Electronic-Structure Theory, Eqs. 6.4.47-6.4.52), m = -l..l, except that p shells keep
#   the Cartesian order x, y, z (= S_11, S_1-1, S_10). This is Q-Chem's convention: its purecart
#   matrices (rows m = -l..l, acting on individually normalized Cartesian functions) are these S_lm
#   on the kernels' monomials, up to the normalization of x^l that the host applies anyway
#   (check_purecart). Outputs of a (multi)shell pair: (iLA, ma, iLB, mb), ma slow within a block.
#
#   Different centers. P - A = -(b/p) AB is parallel to AB for every primitive pair, so in a frame
#   with AB along a coordinate axis most components of P - A and of AB vanish:
#       frame 'zy'  : r' = Q (r - A), Q = Ry(-theta) Rz(-phi): AB' = (0, 0, |AB|), PA' = (0, 0, n.PA)
#       frame 'z'   : Q = Rz(-phi): AB' = (rho, 0, ABz), PA' = (cphi PAx + sphi PAy, 0, PAz)
#       frame 'orig': Q = 1
#   and, since P_p - P_0 is parallel to AB too, the components of G' - P' perpendicular to AB are
#   the same for every primitive: the tiled kernels compute G' - P'_0 once per tile ("coords") and
#   only shift the parallel component per primitive (one operation instead of 13 in 'zy').
#   Per-primitive structures (method):
#       'hgp' : OS recurrence on A in the frame up to [e|0]' (LA <= |e| <= LA+LB), contracted, then
#               the HRR in the frame (steps along axes with AB'_i = 0 are relabelings).
#       'sep' : (frame 'zy') transverse separation. With PA' = (0, 0, a), t = G' - P', delta = 1/(4p):
#                   [e]^(0) = sum_{j1,j2} X_{ex,j1}(tx) X_{ey,j2}(ty) delta^J Z^(ex+ey-2J)_J(ez),  J = j1+j2
#                   Z^(n)_J(ez) = sum_l C(J,l) (-1)^l W^(n+l)(ez),  W^(n)(ez) = [0,0,ez]^(n) (1-D OS),
#                   X_{n,j}(w) = n! / ((n-2j)! j!) w^(n-2j)
#               (the moment representation: for fixed Boys variable t the x and y moments are those of
#               a Gaussian with mean t*t_x and variance (1-t)/(2p), and L[t^n (1-t)^J f] = d^J of the
#               Boys index). tx, ty do not depend on the primitive, so per primitive only the 1-D OS
#               triangle W, the differences Z and delta^J are needed; the accumulated
#               delta^J Z^(n)_J(ez) get the z-only HRR and the transverse factors after the contraction.
#       'path': the stored round 4 VRR plan (pathsearch.py) in the frame; accumulates the (a|b)'.
#   After the contraction: projection of both shells onto a basis of their harmonic space (frame
#   'zy': cheap bases with 1-3 terms per function, cheap_basis; 'z': the S_lm scaled to integers;
#   'orig': the S_lm) and the back-rotation W = D_z(phi) B(theta), B(theta) = D_y(theta) T_h^-1
#   (block-diagonal by y parity), 'z': W = D_z(phi) Lambda^-1. The rotation by phi of both indices
#   can be done jointly with the angles (|ma| -+ |mb|) phi (4 operations less per 2x2 block).
#
#   Same center (A = B): round 3's closed form (shg.py) with real Gaunt coefficients,
#       (la ma|lb mb) = sum_{L,M} G^{LM}_{ma mb} S_LM(u) rho_L,  u = P - G,
#       rho_L = sum_i c_{k,L,i}/i! s^(k-i) A_i,  k = (la+lb-L)/2,  s = u.u,
#       c_{k,L,i} = prod_{j<i} 2(k-j)(2(k-j)+2L+1)            (Lap^i (r^2k S_L) = c r^(2(k-i)) S_L),
#   A_i the round 3 accumulators (sign (-1)^D included); the S_LM(u) are evaluated as N_LM P_LM(u)
#   with rational recurrences for the P_LM and N_LM folded into G.
#
#   Everything here is exact (SymPy numbers, Fractions); numeric constants that are not integers are
#   named per-call constants kc<i> (printed as T(value)), so float kernels never compute in double.
#

from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb, factorial, gcd

from sympy import Add, Rational, S, Symbol, sqrt, sympify

from recurrences import _Dag, tpi_times

SHELLS = "SPDFGHIJKLMNO"
FRAMES = ('orig', 'z', 'zy')
# frame='auto': the frames considered for the two bodies. Measured on Zen 5 (round 5, every pair with
# LA >= LB, LA + LB <= 8, GCC 15 and clang 22, float and double): the tiled bodies in frame 'zy' were
# within 1-3% of the fastest frame (geometric mean) and never slower than the Cartesian kernels at
# nprim = 10, while the choice by operation count over all frames was 7-9% off (small pairs, where
# it picks 'orig' / 'z' tiles with more accumulated values). For the fused body (one primitive) no
# frame was consistently better than the operation count (GCC preferred the count, clang 'orig').
AUTO_FRAMES = {'fused': FRAMES, 'tiled': ('zy',)}
METHODS = ('hgp', 'sep', 'path')
NPRIMS = (2, 4, 10, 30)          # tiled bodies: chosen by the worst ratio to the best over these nprim

def _lcm(a, b):
    return a * b // gcd(a, b)

def cart_list(l):
    """Cartesian components of a shell, in the kernels' order"""
    return [(lx, ly, l - lx - ly) for lx in range(l, -1, -1) for ly in range(l - lx, -1, -1)]

def ncart(l):
    return (l + 1) * (l + 2) // 2

def out_order(l):
    """m of the output functions of a shell, in output order (p shells: x, y, z)"""
    return [1, -1, 0] if l == 1 else list(range(-l, l + 1))

def _dec(t, d):
    t = list(t); t[d] -= 1; return tuple(t)

def _inc(t, d):
    t = list(t); t[d] += 1; return tuple(t)

#####################################
#   Polynomials and harmonics       #
#####################################
#   polynomial: dict {(i, j, k): coefficient} for x^i y^j z^k

def pmul(p, q):
    out = {}
    for e1, v1 in p.items():
        for e2, v2 in q.items():
            e = (e1[0] + e2[0], e1[1] + e2[1], e1[2] + e2[2])
            out[e] = out.get(e, 0) + v1 * v2
    return {e: v for e, v in out.items() if v != 0}

R2 = {(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): 1}

@lru_cache(maxsize=None)
def solid_harmonic(l, m):
    """(N, P) with S_lm = N * P: N a SymPy number, P {(i, j, k): Fraction} (HJO Eqs. 6.4.47-6.4.52)"""
    am = abs(m)
    N = sqrt(Rational(2 * factorial(l + am) * factorial(l - am), 2 if m == 0 else 1)) / (2**am * factorial(l))
    w0 = 0 if m >= 0 else 1
    P = {}
    for t in range((l - am) // 2 + 1):
        for u in range(t + 1):
            for w in range(w0, am + 1, 2):
                c = (-1)**(t + (w - w0) // 2) * Fraction(comb(l, t) * comb(l - t, am + t) * comb(t, u) * comb(am, w), 4**t)
                e = (2*t + am - 2*u - w, 2*u + w, l - 2*t - am)
                P[e] = P.get(e, 0) + c
    return N, {e: c for e, c in P.items() if c != 0}

def harmonic_poly(l, m):
    """S_lm as {monomial: SymPy number}"""
    N, P = solid_harmonic(l, m)
    return {e: N * Rational(c.numerator, c.denominator) for e, c in P.items()}

def pure_matrix(l):
    """C ((2l+1) x ncart(l), SymPy numbers): output function k = sum_c C[k][c] x^c (output order)"""
    idx = {c: k for k, c in enumerate(cart_list(l))}
    rows = []
    for m in out_order(l):
        row = [S.Zero] * ncart(l)
        for e, v in harmonic_poly(l, m).items():
            row[idx[e]] = v
        rows.append(row)
    return rows

def _nullspace(rows, ncols):
    """exact nullspace basis of a matrix (list of dict rows {col: Fraction})"""
    A = [[Fraction(r.get(c, 0)) for c in range(ncols)] for r in rows]
    piv_cols, row = [], 0
    for col in range(ncols):
        p = next((rr for rr in range(row, len(A)) if A[rr][col] != 0), None)
        if p is None:
            continue
        A[row], A[p] = A[p], A[row]
        pv = A[row][col]
        A[row] = [v / pv for v in A[row]]
        for rr in range(len(A)):
            if rr != row and A[rr][col] != 0:
                f = A[rr][col]
                A[rr] = [a - f * b for a, b in zip(A[rr], A[row])]
        piv_cols.append(col)
        row += 1
        if row == len(A):
            break
    basis = []
    for fc in (c for c in range(ncols) if c not in piv_cols):
        vec = [Fraction(0)] * ncols
        vec[fc] = Fraction(1)
        for k, pc in enumerate(piv_cols):
            vec[pc] = -A[k][fc]
        basis.append(vec)
    return basis

class _Echelon:
    """incremental exact rank: add(v) -> True if v is independent of the vectors added before"""
    def __init__(self):
        self.rows = []          # (pivot column, row normalized to 1 at the pivot)
    def add(self, v):
        v = [Fraction(x) for x in v]
        for pc, r in self.rows:
            if v[pc] != 0:
                f = v[pc]
                v = [a - f * b for a, b in zip(v, r)]
        pc = next((c for c, x in enumerate(v) if x != 0), None)
        if pc is None:
            return False
        self.rows.append((pc, [x / v[pc] for x in v]))
        return True

def _harmonic_with_support(supp):
    """harmonic polynomial with exactly the monomials supp (all coefficients nonzero), or None"""
    cols = {e: k for k, e in enumerate(supp)}
    rows = {}
    for e, k in cols.items():
        for d in range(3):
            if e[d] >= 2:
                t = _dec(_dec(e, d), d)
                rows.setdefault(t, {})[k] = rows.get(t, {}).get(k, 0) + e[d] * (e[d] - 1)
    ns = _nullspace(list(rows.values()), len(supp)) if rows else [[Fraction(1)] * len(supp)]
    for vec in ns:
        if all(v != 0 for v in vec):
            return {supp[k]: vec[k] for k in range(len(supp))}
    return None

def _poly_cost(p):
    """operations of sum_c p[c] X_c with the overall scale free: per group of equal |coefficient|
    (|g| - 1) additions, and a multiply-add per group but one"""
    groups = {}
    for v in p.values():
        groups[abs(v)] = groups.get(abs(v), 0) + 1
    return sum(n - 1 for n in groups.values()) + 2 * (len(groups) - 1)

@lru_cache(maxsize=None)
def cheap_basis(l):
    """
    A basis of the harmonic polynomials of degree l, made of polynomials with few terms (integer
    coefficients, gcd 1; the scale is free, the back-rotation absorbs it), each with definite parity
    in x, y and z, chosen greedily by evaluation cost (optimal for the candidate set: the independent
    sets of a vector configuration form a matroid). Grouped by parity class (x, y, z parities).
    """
    classes = {}
    for e in cart_list(l):
        classes.setdefault((e[0] % 2, e[1] % 2, e[2] % 2), []).append(e)
    out = []
    for key, mons in sorted(classes.items()):
        lower = [e for e in cart_list(l - 2) if (e[0] % 2, e[1] % 2, e[2] % 2) == key] if l >= 2 else []
        dim = len(mons) - len(lower)
        if dim == 0:
            continue
        cands = []
        for size in range(1, len(mons) + 1):
            for supp in combinations(mons, size):
                h = _harmonic_with_support(list(supp))
                if h is None:
                    continue
                den = 1
                for v in h.values():
                    den = _lcm(den, v.denominator)
                g = 0
                for v in h.values():
                    g = gcd(g, int(v * den))
                h = {e: Fraction(int(v * den) // g) for e, v in h.items()}
                cands.append((_poly_cost(h), size, sorted(h.items()), h))
            if size >= 2 and len(cands) >= dim:      # stop once the candidates so far span the class
                ech = _Echelon()
                if sum(ech.add([c[3].get(e, 0) for e in mons]) for c in cands) == dim:
                    break
        cands.sort(key=lambda t: (t[0], t[1], t[2]))
        ech, chosen = _Echelon(), []
        for _, _, _, h in cands:
            if ech.add([h.get(e, 0) for e in mons]):
                chosen.append(h)
                if len(chosen) == dim:
                    break
        assert len(chosen) == dim, (l, key)
        out += chosen
    return tuple(out)

@lru_cache(maxsize=None)
def scaled_standard_basis(l):
    """[(lambda_m, poly)]: poly = lambda_m S_lm with integer coefficients (gcd 1), m = -l..l"""
    out = []
    for m in range(-l, l + 1):
        N, P = solid_harmonic(l, m)
        den = 1
        for v in P.values():
            den = _lcm(den, v.denominator)
        g = 0
        for v in P.values():
            g = gcd(g, int(v * den))
        ints = {e: Fraction(int(v * den) // g) for e, v in P.items()}
        out.append((Rational(den, g) / N, ints))
    return tuple(out)

def _subst_ry(P):
    """P(Ry(theta) v) for P in (x, y, z): {(ex, ey, ez, pc, ps): Fraction}, x -> cX + sZ, y -> Y,
    z -> -sX + cZ (c = cos theta, s = sin theta)"""
    def power(base, n):
        out = {(0, 0, 0, 0, 0): Fraction(1)}
        for _ in range(n):
            nxt = {}
            for k1, v1 in out.items():
                for k2, v2 in base.items():
                    k = tuple(a + b for a, b in zip(k1, k2))
                    nxt[k] = nxt.get(k, 0) + v1 * v2
            out = nxt
        return out
    xs = {(1, 0, 0, 1, 0): Fraction(1), (0, 0, 1, 0, 1): Fraction(1)}
    ys = {(0, 1, 0, 0, 0): Fraction(1)}
    zs = {(1, 0, 0, 0, 1): Fraction(-1), (0, 0, 1, 1, 0): Fraction(1)}
    res = {}
    for (i, j, k), c in P.items():
        for k1, v1 in power(xs, i).items():
            for k2, v2 in power(ys, j).items():
                for k3, v3 in power(zs, k).items():
                    key = tuple(a + b + d for a, b, d in zip(k1, k2, k3))
                    res[key] = res.get(key, 0) + c * v1 * v2 * v3
    return res

def _reduce_cs(poly):
    """c^a s^b with b >= 2 -> c^a s^(b-2) (1 - c^2) until b <= 1 (on c^2 + s^2 = 1)"""
    out = dict(poly)
    while True:
        hi = [k for k, v in out.items() if k[1] >= 2 and v != 0]
        if not hi:
            return {k: v for k, v in out.items() if v != 0}
        a, b = max(hi, key=lambda k: k[1])
        v = out.pop((a, b))
        out[(a, b - 2)] = out.get((a, b - 2), 0) + v
        out[(a + 2, b - 2)] = out.get((a + 2, b - 2), 0) - v

@lru_cache(maxsize=None)
def rb_polys(l):
    """
    B(theta) of frame 'zy', S_lm(Ry(theta) v) = sum_k B[m][k] h_k(v) (h = cheap_basis(l)):
    {(i, k): (N_lm, {(pc, ps): Fraction})} with i = m + l, entry = N_lm * sum coef cos^pc sin^ps.
    """
    polys = cheap_basis(l)
    cl = cart_list(l)
    n = 2 * l + 1
    H = [[p.get(e, 0) for p in polys] for e in cl]          # ncart x n
    ech, piv = _Echelon(), []
    for r in range(len(cl)):
        if ech.add(H[r]):
            piv.append(r)
        if len(piv) == n:
            break
    # exact inverse of H[piv] (n x n): Hinv[k][j]
    M = [[Fraction(H[r][c]) for c in range(n)] + [Fraction(int(j == q)) for q in range(n)] for j, r in enumerate(piv)]
    for col in range(n):
        p = next(rr for rr in range(col, n) if M[rr][col] != 0)
        M[col], M[p] = M[p], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for rr in range(n):
            if rr != col and M[rr][col] != 0:
                f = M[rr][col]
                M[rr] = [a - f * b for a, b in zip(M[rr], M[col])]
    Hinv = [row[n:] for row in M]          # inverse of H[piv] (rows: basis function k, columns: pivot j)
    out = {}
    for i, m in enumerate(range(-l, l + 1)):
        N, P = solid_harmonic(l, m)
        coeff = {}
        for (ex, ey, ez, pc, ps), v in _subst_ry(P).items():
            coeff.setdefault((ex, ey, ez), {})
            coeff[(ex, ey, ez)][(pc, ps)] = coeff[(ex, ey, ez)].get((pc, ps), 0) + v
        for k in range(n):
            # sum_k B_mk h_k = S_lm o Ry on the pivot monomials: B_mk = sum_j Hinv[k][j] coeff(piv_j)
            poly = {}
            for j, r in enumerate(piv):
                w = Hinv[k][j]
                if w == 0:
                    continue
                for cs, v in coeff.get(cl[r], {}).items():
                    poly[cs] = poly.get(cs, 0) + w * v
            poly = _reduce_cs(poly)
            if poly:
                out[(i, k)] = (N, poly)
    return out

@lru_cache(maxsize=None)
def gaunt(la, lb):
    """
    {(ma, mb): [((L, M), G)]} with S_la,ma S_lb,mb = sum G r^(la+lb-L) S_LM (real Gaunt
    coefficients of the Fischer decomposition), exact SymPy numbers
    """
    D = la + lb
    terms, cols = [], []
    for L in range(D % 2, D + 1, 2):
        if L < abs(la - lb):
            continue
        rk = {(0, 0, 0): 1}
        for _ in range((D - L) // 2):
            rk = pmul(rk, R2)
        for M in range(-L, L + 1):
            terms.append((L, M))
            cols.append(pmul(rk, solid_harmonic(L, M)[1]))
    # exact solve per parity class of the monomials (every column has a definite parity)
    cl = cart_list(D)
    par = lambda e: (e[0] % 2, e[1] % 2, e[2] % 2)
    out = {}
    for ma in range(-la, la + 1):
        for mb in range(-lb, lb + 1):
            Na, Pa = solid_harmonic(la, ma)
            Nb, Pb = solid_harmonic(lb, mb)
            prod = pmul(Pa, Pb)
            key = par(next(iter(prod)))
            mons = [e for e in cl if par(e) == key]
            js = [j for j, c in enumerate(cols) if par(next(iter(c))) == key]
            A = [[Fraction(cols[j].get(e, 0)) for j in js] + [Fraction(prod.get(e, 0))] for e in mons]
            nj = len(js)
            row = 0
            pivs = []
            for col in range(nj):
                p = next((rr for rr in range(row, len(A)) if A[rr][col] != 0), None)
                assert p is not None
                A[row], A[p] = A[p], A[row]
                pv = A[row][col]
                A[row] = [v / pv for v in A[row]]
                for rr in range(len(A)):
                    if rr != row and A[rr][col] != 0:
                        f = A[rr][col]
                        A[rr] = [a - f * b for a, b in zip(A[rr], A[row])]
                pivs.append(col)
                row += 1
            assert all(r[-1] == 0 for r in A[row:]), "not in the span"
            res = []
            for k, col in enumerate(pivs):
                g = A[k][-1]
                if g != 0:
                    L, M = terms[js[col]]
                    res.append(((L, M), (Na * Nb * Rational(g.numerator, g.denominator) / solid_harmonic(L, M)[0])))
            out[(ma, mb)] = sorted(res)
    return out

@lru_cache(maxsize=None)
def monic_harmonics(Lmax):
    """
    Recurrences for Q_LM = S_LM / sigma_LM with one multiplication less than the Racah recurrence:
        Q_00 = 1, Q_11 = x, Q_1-1 = y,
        Q_{l+1, l+1} = x Q_ll - y Q_{l,-l},  Q_{l+1,-l-1} = y Q_ll + x Q_{l,-l}           (l >= 1)
        Q_{l+1, m}   = z Q_lm - beta_lm r^2 Q_{l-1,m}                               (|m| <= l)
    returns (sigma {(L, M): SymPy number}, beta {(l, m): SymPy number})
    """
    sigma = {(0, 0): S.One}
    beta = {}
    for l in range(Lmax):
        d = 1 if l == 0 else 0
        f = sqrt(Rational(2**d * (2 * l + 1), 2 * l + 2))
        sigma[(l + 1, l + 1)] = f * sigma[(l, l)]
        sigma[(l + 1, -l - 1)] = f * sigma[(l, l)]
        for m in range(-l, l + 1):
            a = Rational(2 * l + 1) / sqrt(Rational((l + m + 1) * (l - m + 1)))
            sigma[(l + 1, m)] = a * sigma[(l, m)]
            if abs(m) <= l - 1:
                b = sqrt(Rational((l + m) * (l - m), (l + m + 1) * (l - m + 1)))
                beta[(l, m)] = sympify(b * sigma[(l - 1, m)] / (a * sigma[(l, m)]))
    return sigma, beta

#####################################
#   DAG helpers                     #
#####################################

class Consts:
    """non-integer numeric coefficients -> named constants kc<i> (one table per kernel)"""
    def __init__(self):
        self.syms, self.values = {}, {}
    def __call__(self, c):
        c = sympify(c)
        if c.is_Integer:
            return c
        if c not in self.syms:
            s = Symbol(f"kc{len(self.syms)}")
            self.syms[c] = s
            self.values[s.name] = c
        return self.syms[c]

def lincomb(dag, key, terms, consts):
    """sum of c * x over terms (c a number or a symbolic scalar), equal |numbers| grouped"""
    groups, other = {}, []
    for c, x in terms:
        if c == 0 or x == 0:
            continue
        c = sympify(c)
        if not c.is_number:                      # a symbolic scalar (per-call or per-primitive)
            other.append(c * x)
            continue
        groups.setdefault(abs(c), []).append(x if c > 0 else -x)
    parts = []
    for a, xs in sorted(groups.items(), key=lambda t: (t[0] != 1, str(t[0]))):
        s = Add(*xs)
        if a == 1:
            parts.append(s)
            continue
        if len(xs) > 1:
            s = dag.add(('lcs', key, a), s)          # one multiply per group (no distribution)
        parts.append(consts(a) * s)
    return dag.add(key, Add(*parts, *other))

def sym(name):
    return Symbol(name)

#####################################
#   Frames and their inputs         #
#####################################
#   Per-call scalars (the kernel's setup computes them from AB, in double, see setup_values):
#     zy: zy_n0..2 = n (rows of Q: e1 = (cth cphi, cth sphi, -sth), e2 = (-sphi, cphi, 0), e3 = n),
#         zy_qx0..2 = -e1, zy_qy0..1 = -e2[:2], zy_qz0..2 = -n, zy_r = |AB|
#     z : z_c, z_s = cphi, sphi, z_abx = rho, z_abz = ABz
#     rotation: rb<l>_<i>_<k> (B(theta)), cz<m>, sz<m> (cos, sin m phi), hc<k>, hs<k> (halves, joint
#     rotation), wz<l>_<i>_<j> ('z': D_z Lambda^-1 entries)
#   Per-primitive scalars (prim kernels, from v_PA and the frame):
#     zy: zy_pa = n.PA, zy_pb = zy_pa + |AB|, zy_dpa = n.(PA - PA_prim0)
#     z : z_pax = cphi PAx + sphi PAy, PAz, z_pbx = z_pax + rho, z_pbz = PAz + ABz,
#         z_dpax, z_dpaz (shifts against primitive 0)
#     orig: PAx.., PBx = PAx + ABx ..
#   Grid values: PG<c>[g] (primitive's P - G), fx[g], fy[g], fz[g] (tiled 'z'/'zy': G' - P'_0 of the
#   tile, written by the coords body).

PG = [Symbol(f"PG{c}[g]") for c in "xyz"]
FCOORD = [Symbol(f"f{c}[g]") for c in "xyz"]

def coords_exprs(frame):
    """G' - P' from P - G (of one primitive) in the frame: [x', y', z'] expressions"""
    if frame == 'orig':
        return [-PG[0], -PG[1], -PG[2]]
    if frame == 'z':
        return [sym("z_qx0") * PG[0] + sym("z_qx1") * PG[1], sym("z_qy0") * PG[0] + sym("z_qy1") * PG[1], -PG[2]]
    return [sym("zy_qx0") * PG[0] + sym("zy_qx1") * PG[1] + sym("zy_qx2") * PG[2],
            sym("zy_qy0") * PG[0] + sym("zy_qy1") * PG[1],
            sym("zy_qz0") * PG[0] + sym("zy_qz1") * PG[1] + sym("zy_qz2") * PG[2]]

def coords_used(frame, method):
    """which components of the tile's G' - P'_0 the tiled bodies need (in the coords tile)"""
    return [] if frame == 'orig' else [0, 1, 2]

class FrameIn:
    """inputs of the per-primitive recurrences in a frame; tiled: G' - P' from the coords tile"""
    def __init__(self, frame, tiled):
        self.frame, self.tiled = frame, tiled
        if frame == 'orig':
            self.PA = [sym(f"PA{c}") for c in "xyz"]
            self.PB = [sym(f"PB{c}") for c in "xyz"]
            self.AB = [sym(f"AB{c}") for c in "xyz"]
            self.shift = [0, 0, 0]
        elif frame == 'z':
            self.PA = [sym("z_pax"), 0, sym("PAz")]
            self.PB = [sym("z_pbx"), 0, sym("z_pbz")]
            self.AB = [sym("z_abx"), 0, sym("z_abz")]
            self.shift = [sym("z_dpax"), 0, sym("z_dpaz")] if tiled else [0, 0, 0]
        else:
            self.PA = [0, 0, sym("zy_pa")]
            self.PB = [0, 0, sym("zy_pb")]
            self.AB = [0, 0, sym("zy_r")]
            self.shift = [0, 0, sym("zy_dpa")] if tiled else [0, 0, 0]
        self.t0 = (FCOORD if (tiled and frame != 'orig') else coords_exprs(frame))

    def pt_fn(self, dag):
        """i -> G' - P' of this primitive, component i (a node, built on first use; inputs and their
        negations are used as they are)"""
        def pt(i):
            e = self.t0[i] - self.shift[i]
            if e.is_Symbol or (e.is_Mul and len(e.args) == 2 and e.args[0] == -1 and e.args[1].is_Symbol):
                return e
            hit = dag.get(('pt', i))
            return hit if hit is not None else dag.add(('pt', i), e)
        return pt

    def transverse(self, dag):
        """the primitive-independent tx, ty of frame 'zy' (after the contraction)"""
        pt = self.pt_fn(dag)
        return pt(0), pt(1)

def boys(m):
    return Symbol(f"scaled_boys_{m}[g]")

#####################################
#   Per-primitive structures        #
#####################################

def _axis_key(e, PA, variant):
    def key(i):
        local = (0 if PA[i] == 0 else 2) + (3 if e[i] >= 2 else 0)
        return [(local, e[i], i), (local, -e[i], i), (local, e[i], (i + 1) % 3),
                (local, e[i], 2 - i), (local, -e[i], 2 - i), (local, e[i], (i + 2) % 3)][variant]
    return key

def os_on_A(dag, fin, pt, variant):
    """node(e) -> [e|0]^(0): the OS recurrence on A in the frame (the axis of every step by cost)"""
    def node(e, m):
        if min(e) < 0:
            return S.Zero
        if sum(e) == 0:
            return boys(m)
        hit = dag.get(('os', e, m))
        if hit is not None:
            return hit
        i = min((d for d in range(3) if e[d] > 0), key=_axis_key(e, fin.PA, variant))
        e1 = _dec(e, i)
        expr = pt(i) * node(e1, m + 1)
        if fin.PA[i] != 0:
            expr += fin.PA[i] * node(e1, m)
        if e1[i] > 0:
            e2 = _dec(e1, i)
            d = dag.get(('d', e2, m))              # the difference is shared by several parents
            if d is None:
                d = dag.add(('d', e2, m), node(e2, m) - node(e2, m + 1))
            expr += tpi_times(e1[i]) * d
        return dag.add(('os', e, m), expr)
    return lambda e: node(e, 0)

def sep_prim(dag, fin, pt):
    """node((n, J, ez)) -> delta^J Z^(n)_J(ez) (method 'sep', frame 'zy')"""
    a, tz = fin.PA[2], pt(2)
    htpi = Symbol('htpi')
    def W(n, ez):
        if ez == 0:
            return boys(n)
        hit = dag.get(('w', n, ez))
        if hit is not None:
            return hit
        expr = a * W(n, ez - 1) + tz * W(n + 1, ez - 1)
        if ez >= 2:
            expr += tpi_times(ez - 1) * Z(n, 1, ez - 2)
        return dag.add(('w', n, ez), expr)
    def Z(n, J, ez):
        if J == 0:
            return W(n, ez)
        hit = dag.get(('z', n, J, ez))
        if hit is not None:
            return hit
        return dag.add(('z', n, J, ez), Z(n, J - 1, ez) - Z(n + 1, J - 1, ez))
    return lambda k: Z(*k) if k[1] == 0 else htpi**k[1] * Z(*k)

def plan_prim(dag, fin, pt, vLA, vLB, plan):
    """{(block, a, b): (a|b)'} of the stored round 4 VRR plan (pathsearch.plan_dag), in the frame"""
    pre, acc, _, _ = plan
    sub = {Symbol(f"P{w}{c}"): v for w, vals in (("A", fin.PA), ("B", fin.PB)) for c, v in zip("xyz", vals)}
    sub.update({Symbol(f"AB{c}"): v for c, v in zip("xyz", fin.AB)})
    sub.update({PG[i]: -pt(i) for i in range(3)})
    for s, e in pre:
        sub[s] = dag.add(('plan', s), e.xreplace(sub))
    return {(n[1], n[2], n[3]): sympify(v).xreplace(sub) for v, n in acc}

#####################################
#   After the contraction           #
#####################################

def hrr_frame(dag, AB, base, la, lb, variant, tag=()):
    """{(a, b): (a|b)'} by the HRR A -> B in the frame from base(e) = [e|0]'"""
    def key(b):
        def k(i):
            free = AB[i] == 0
            return [(not free, b[i] > 1, b[i], i), (not free, b[i], i), (not free, -b[i], 2 - i)][variant]
        return k
    def h(a, b):
        if sum(b) == 0:
            return base(a)
        hit = dag.get(('h',) + tag + (a, b))
        if hit is not None:
            return hit
        i = min((d for d in range(3) if b[d] > 0), key=key(b))
        b1 = _dec(b, i)
        expr = h(_inc(a, i), b1)
        if AB[i] != 0:
            expr += AB[i] * h(a, b1)
        return dag.add(('h',) + tag + (a, b), expr)
    return {(a, b): h(a, b) for a in cart_list(la) for b in cart_list(lb)}

def sep_post(dag, R, acc, la, lb, tx, ty, xfirst, tag=()):
    """{(a, b): (a|b)'} (method 'sep') from acc((n, J, ez)): z-HRR on the accumulators, then the
    transverse expansion as nested sums (inner sum over y if xfirst, else over x)"""
    def H(n, J, az, bz):
        if bz == 0:
            return acc((n, J, az))
        k = ('hz',) + tag + (n, J, az, bz)
        hit = dag.get(k)
        if hit is not None:
            return hit
        return dag.add(k, H(n, J, az + 1, bz - 1) + R * H(n, J, az, bz - 1))
    def power(w, c, k):
        if k == 0:
            return S.One
        if k == 1:
            return w
        hit = dag.get(('pw', c, k))
        if hit is not None:
            return hit
        return dag.add(('pw', c, k), power(w, c, k - 1) * w)
    def X(n, j, w, c):            # coefficient times power, one node per (coefficient, power)
        coef, k = factorial(n) // (factorial(n - 2 * j) * factorial(j)), n - 2 * j
        if coef == 1 or k == 0:
            return coef * power(w, c, k)
        hit = dag.get(('cpw', c, coef, k))
        return hit if hit is not None else dag.add(('cpw', c, coef, k), coef * power(w, c, k))
    (w1, c1), (w2, c2) = ((tx, 'x'), (ty, 'y')) if xfirst else ((ty, 'y'), (tx, 'x'))
    def V(s2, r, j1, az, bz):          # sum_j2 X_{s2,j2}(w2) H_{r + s2 - 2 j2, j1 + j2}(az, bz)
        k = ('v',) + tag + (s2, r, j1, az, bz)
        hit = dag.get(k)
        if hit is not None:
            return hit
        return dag.add(k, Add(*[X(s2, j2, w2, c2) * H(r + s2 - 2 * j2, j1 + j2, az, bz) for j2 in range(s2 // 2 + 1)]))
    def T(s1, s2, az, bz):             # sum_j1 X_{s1,j1}(w1) V(s2, s1 - 2 j1, j1, az, bz)
        k = ('t',) + tag + (s1, s2, az, bz)
        hit = dag.get(k)
        if hit is not None:
            return hit
        return dag.add(k, Add(*[X(s1, j1, w1, c1) * V(s2, s1 - 2 * j1, j1, az, bz) for j1 in range(s1 // 2 + 1)]))
    out = {}
    for a in cart_list(la):
        for b in cart_list(lb):
            sx, sy = a[0] + b[0], a[1] + b[1]
            out[(a, b)] = T(sx, sy, a[2], b[2]) if xfirst else T(sy, sx, a[2], b[2])
    return out

def proj_basis(frame, l):
    """polynomials the projection computes: {monomial: SymPy number} per basis function"""
    if frame == 'zy':
        return [{e: Rational(v.numerator, v.denominator) for e, v in p.items()} for p in cheap_basis(l)]
    if frame == 'z':
        return [{e: Rational(v.numerator, v.denominator) for e, v in p.items()} for _, p in scaled_standard_basis(l)]
    return [harmonic_poly(l, m) for m in range(-l, l + 1)]

def _rotate_rows(frame, l):
    """per output row i (m = i - l) of W or B: [(scalar symbol, basis index)] ('zy': B(theta))"""
    n = 2 * l + 1
    if frame == 'zy':
        nz = rb_polys(l)
        def entry(i, k):         # entries that do not depend on theta are numbers
            N, poly = nz[(i, k)]
            if set(poly) == {(0, 0)}:
                c = poly[(0, 0)]
                return N * Rational(c.numerator, c.denominator)
            return Symbol(f"rb{l}_{i}_{k}")
        return [[(entry(i, k), k) for k in range(n) if (i, k) in nz] for i in range(n)]
    rows = []
    for i, m in enumerate(range(-l, l + 1)):
        j = l - m
        rows.append([(Symbol(f"wz{l}_{i}_{i}"), i)] + ([(Symbol(f"wz{l}_{i}_{j}"), j)] if m != 0 else []))
    return rows

def proj_rot(dag, frame, la, lb, cart, order, joint, consts, tag=()):
    """
    pure integrals [ma][mb] (m = -l..l) of one block from cart[(a, b)] = (a|b)' in the frame:
    projection (order 'B': shell B first, 'A': shell A first), back-rotation (joint: the phi rotation
    of both indices at once, frame 'zy')
    """
    pa, pb = proj_basis(frame, la), proj_basis(frame, lb)
    na, nb = len(pa), len(pb)
    ca, cb = cart_list(la), cart_list(lb)
    Y = [[None] * nb for _ in range(na)]
    if order == 'B':
        X = {a: [lincomb(dag, ('pb',) + tag + (a, k), [(c, cart[(a, b)]) for b, c in sorted(pb[k].items())], consts)
                 for k in range(nb)] for a in ca}
        for j in range(na):
            for k in range(nb):
                Y[j][k] = lincomb(dag, ('pab',) + tag + (j, k), [(c, X[a][k]) for a, c in sorted(pa[j].items())], consts)
    else:
        X = {b: [lincomb(dag, ('pa',) + tag + (b, j), [(c, cart[(a, b)]) for a, c in sorted(pa[j].items())], consts)
                 for j in range(na)] for b in cb}
        for j in range(na):
            for k in range(nb):
                Y[j][k] = lincomb(dag, ('pba',) + tag + (j, k), [(c, X[b][j]) for b, c in sorted(pb[k].items())], consts)
    if frame == 'orig':
        return Y
    ra, rbr = _rotate_rows(frame, la), _rotate_rows(frame, lb)
    def mat(rows, vec, key):
        return [lincomb(dag, key + (i,), [(s, vec[k]) for s, k in row], consts) for i, row in enumerate(rows)]
    # B (theta) / W ('z') on shell B (rows of Y), then on shell A (columns)
    U = [mat(rbr, Y[j], ('rb',) + tag + (j,)) for j in range(na)]
    V = [[None] * (2 * lb + 1) for _ in range(2 * la + 1)]
    for k in range(2 * lb + 1):
        col = mat(ra, [U[j][k] for j in range(na)], ('ra',) + tag + (k,))
        for i in range(2 * la + 1):
            V[i][k] = col[i]
    if frame == 'z':
        return V
    cz = lambda m: Symbol(f"cz{m}")
    szs = lambda m: Symbol(f"sz{m}")
    def dz_vec(vec, l, key):            # D_z(phi) on one index
        out = []
        for i, m in enumerate(range(-l, l + 1)):
            am = abs(m)
            if m == 0:
                out.append(vec[i])
            elif m > 0:
                out.append(dag.add(key + (i,), cz(am) * vec[am + l] - szs(am) * vec[l - am]))
            else:
                out.append(dag.add(key + (i,), szs(am) * vec[am + l] + cz(am) * vec[l - am]))
        return out
    if not joint:
        Wb = [dz_vec(V[i], lb, ('dzb',) + tag + (i,)) for i in range(2 * la + 1)]
        out = [[None] * (2 * lb + 1) for _ in range(2 * la + 1)]
        for k in range(2 * lb + 1):
            col = dz_vec([Wb[i][k] for i in range(2 * la + 1)], la, ('dza',) + tag + (k,))
            for i in range(2 * la + 1):
                out[i][k] = col[i]
        return out
    out = [[None] * (2 * lb + 1) for _ in range(2 * la + 1)]
    hc = lambda k: Symbol(f"hc{abs(k)}")
    hs = lambda k: (Symbol(f"hs{k}") if k > 0 else (-Symbol(f"hs{-k}") if k < 0 else S.Zero))
    out[la][lb] = V[la][lb]
    for a in range(1, la + 1):          # one index m = 0: the other rotates alone
        out[la + a][lb] = dag.add(('jz', tag, a, 0, 1), cz(a) * V[la + a][lb] - szs(a) * V[la - a][lb])
        out[la - a][lb] = dag.add(('jz', tag, a, 0, -1), szs(a) * V[la + a][lb] + cz(a) * V[la - a][lb])
    for b in range(1, lb + 1):
        out[la][lb + b] = dag.add(('jz', tag, 0, b, 1), cz(b) * V[la][lb + b] - szs(b) * V[la][lb - b])
        out[la][lb - b] = dag.add(('jz', tag, 0, b, -1), szs(b) * V[la][lb + b] + cz(b) * V[la][lb - b])
    for a in range(1, la + 1):
        for b in range(1, lb + 1):
            p, q, r, t = V[la + a][lb + b], V[la + a][lb - b], V[la - a][lb + b], V[la - a][lb - b]
            k = ('jz', tag, a, b)
            A_, B_ = dag.add(k + ('A',), p + t), dag.add(k + ('B',), q - r)
            C_, E_ = dag.add(k + ('C',), p - t), dag.add(k + ('E',), q + r)
            d, s = a - b, a + b
            X1 = dag.add(k + ('X1',), hc(d) * A_ + hs(d) * B_)
            Y1 = dag.add(k + ('Y1',), hc(d) * B_ - hs(d) * A_)
            X2 = dag.add(k + ('X2',), hc(s) * C_ - hs(s) * E_)
            Y2 = dag.add(k + ('Y2',), hc(s) * E_ + hs(s) * C_)
            out[la + a][lb + b] = dag.add(k + (1, 1), X1 + X2)
            out[la + a][lb - b] = dag.add(k + (1, -1), Y1 + Y2)
            out[la - a][lb + b] = dag.add(k + (-1, 1), Y2 - Y1)
            out[la - a][lb - b] = dag.add(k + (-1, -1), X1 - X2)
    return out

#####################################
#   Kernel bodies                   #
#####################################

def blocks(vLA, vLB):
    """(index, la, lb, ratio symbol or None) of every block, in output order"""
    nA, nB = len(vLA), len(vLB)
    return [(iA * nB + iB, la, lb, None if (iA == nA - 1 and iB == nB - 1) else Symbol(f"ratio_{iA * nB + iB}"))
            for iA, la in enumerate(vLA) for iB, lb in enumerate(vLB)]

def assemble(vLA, vLB, per_block):
    """outputs in kernel order from per_block[b][i][k] (i, k: m + l)"""
    out = []
    nB = len(vLB)
    for iA, la in enumerate(vLA):
        for ma in out_order(la):
            for iB, lb in enumerate(vLB):
                for mb in out_order(lb):
                    out.append(per_block[iA * nB + iB][ma + la][mb + lb])
    return out

class Body:
    """raw DAG of a body: assignments [(Symbol, expr)] (dead ones dropped) and outputs; count() is
    codegen.count_ops of it (before CSE)"""
    def __init__(self, assignments, outputs):
        live = set()
        for o in outputs:
            live |= sympify(o).free_symbols
        kept = []
        for s, e in reversed(assignments):
            if s in live:
                kept.append((s, e))
                live |= e.free_symbols
        self.assignments, self.outputs = kept[::-1], list(outputs)
        self._count = None
    def count(self):
        if self._count is None:
            from codegen import count_ops
            self._count = count_ops(self.assignments, self.outputs)[0]
        return self._count
    def cse_count(self):
        """count_ops after codegen.dag_cse (what the kernel will contain)"""
        from codegen import count_ops, dag_cse
        return count_ops(*dag_cse(self.assignments, self.outputs))[0]

def _post_values(dag, frame, method, vLA, vLB, accf, fin, post_v, consts):
    """the pure integrals (kernel order) after the contraction; accf(block, key) -> accumulated value"""
    hv, order, joint, xfirst = post_v
    per_block = {}
    for b, la, lb, _ in blocks(vLA, vLB):
        if method == 'hgp':
            cart = hrr_frame(dag, fin.AB, lambda e, b=b: accf(b, e), la, lb, hv, tag=(b,))
        elif method == 'sep':
            tx, ty = fin.transverse(dag)
            cart = sep_post(dag, fin.AB[2], lambda k, b=b: accf(b, k), la, lb, tx, ty, xfirst, tag=(b,))
        else:
            cart = {(a, bb): accf(b, (a, bb)) for a in cart_list(la) for bb in cart_list(lb)}
        per_block[b] = proj_rot(dag, frame, la, lb, cart, order, joint, consts, tag=(b,))
    return assemble(vLA, vLB, per_block)

def _prim_value_fn(dag, frame, method, vLA, vLB, fin, prim_v, plan):
    """accf(block, key) -> per-primitive value (ratio not applied) of an accumulated quantity"""
    pt = fin.pt_fn(dag)
    if method == 'hgp':
        f = os_on_A(dag, fin, pt, prim_v)
        return lambda b, e: f(e)
    if method == 'sep':
        f = sep_prim(dag, fin, pt)
        return lambda b, k: f(k)
    vals = plan_prim(dag, fin, pt, vLA, vLB, plan)
    return lambda b, k: vals[(b,) + k]

def post_variants(frame, method):
    """(HRR axis heuristic, projection order, joint phi rotation, transverse sum order)"""
    hvs = range(3) if method == 'hgp' else [0]
    joints = [False, True] if frame == 'zy' else [False]
    xf = [True, False] if method == 'sep' else [True]
    return [(hv, o, j, x) for hv in hvs for o in ('B', 'A') for j in joints for x in xf]

def prim_variants(method):
    """axis heuristics of the OS recurrence ('hgp')"""
    return range(6) if method == 'hgp' else [0]

def build_post(frame, method, vLA, vLB, post_v):
    """(fin Body, used, coords Body or None, consts): the step after the contraction (from
    base_integral_<k>[g], k = index in used = [(block, key)]) and the tile's coords body"""
    consts = Consts()
    used, index = [], {}
    def accf(b, key):
        if (b, key) not in index:
            index[(b, key)] = len(used)
            used.append((b, key))
        return Symbol(f"base_integral_{index[(b, key)]}[g]")
    dag = _Dag(prefix="t")
    outs = _post_values(dag, frame, method, vLA, vLB, accf, FrameIn(frame, tiled=True), post_v, consts)
    coords = None
    if frame != 'orig':
        ex = coords_exprs(frame)
        coords = Body([], [ex[i] for i in coords_used(frame, method)])
    return Body(dag.assignments, outs), used, coords, consts

def build_prim(frame, method, vLA, vLB, used, prim_v, plan=None):
    """per-primitive Body of the tiled kernel: the values in used, times the block ratios"""
    dag = _Dag(prefix="r")
    val = _prim_value_fn(dag, frame, method, vLA, vLB, FrameIn(frame, tiled=True), prim_v, plan)
    ratios = {b: r for b, _, _, r in blocks(vLA, vLB)}
    accs = []
    for b, key in used:
        v = val(b, key)
        accs.append(v if ratios[b] is None else ratios[b] * v)
    return Body(dag.assignments, accs)

def build_fused(frame, method, vLA, vLB, prim_v, post_v, plan=None):
    """(Body, consts): single primitive, everything in one grid loop"""
    consts = Consts()
    dag = _Dag(prefix="f")
    fin = FrameIn(frame, tiled=False)
    val = _prim_value_fn(dag, frame, method, vLA, vLB, fin, prim_v, plan)
    outs = _post_values(dag, frame, method, vLA, vLB, val, fin, post_v, consts)
    return Body(dag.assignments, _apply_ratios(vLA, vLB, outs)), consts

def _apply_ratios(vLA, vLB, outs):
    """outputs of the blocks with a contraction ratio (all but the last block) times it"""
    ratios = {b: r for b, _, _, r in blocks(vLA, vLB)}
    scale, nB = [], len(vLB)
    for iA, la in enumerate(vLA):
        for _ in out_order(la):
            for iB, lb in enumerate(vLB):
                scale += [ratios[iA * nB + iB]] * (2 * lb + 1)
    return [o if r is None else r * o for o, r in zip(outs, scale)]

#####################################
#   Same center                     #
#####################################

def build_same_center(vLA, vLB, fused, form='gaunt'):
    """
    same-center kernel: per-primitive accumulators (shg.prim_targets, round 3) and the finish,
    form 'gaunt' (the Gaunt form) or 'proj' (round 3's Cartesian finish, shg.finish_dag, then the
    projection onto the S_lm). Returns (Body of the accumulators with the ratios, fin Body, consts),
    or (Body, consts) if fused.
    """
    import shg
    consts = Consts()
    prim, ratio_idx, offsets = shg.prim_targets(vLA, vLB)
    prim = [e if r is None else Symbol(f"ratio_{r}") * e for e, r in zip(prim, ratio_idx)]
    dag = _Dag(prefix="f" if fused else "t")
    acc = (lambda k: prim[k]) if fused else (lambda k: Symbol(f"base_integral_{k}[g]"))
    if form == 'proj':
        cart_assign, cart_out = shg.finish_dag(vLA, vLB, acc)
        per_block, i = {}, 0
        nB = len(vLB)
        cart = {b: {} for b, _, _, _ in blocks(vLA, vLB)}
        for iA, la in enumerate(vLA):          # vrr_targets_multishell order: iLA, a, iLB, b
            for a in cart_list(la):
                for iB, lb in enumerate(vLB):
                    for bb in cart_list(lb):
                        cart[iA * nB + iB][(a, bb)] = cart_out[i]
                        i += 1
        for b, la, lb, _ in blocks(vLA, vLB):
            per_block[b] = proj_rot(dag, 'orig', la, lb, cart[b], 'B', False, consts, tag=(b,))
        outs = assemble(vLA, vLB, per_block)
        body = Body(list(cart_assign) + dag.assignments, outs)
        return (body, consts) if fused else (Body([], prim), body, consts)
    u = PG
    Dmax = max(la + lb for la in vLA for lb in vLB)
    sigma, beta = monic_harmonics(Dmax)
    r2 = dag.add(('r2',), u[0] * u[0] + u[1] * u[1] + u[2] * u[2]) if Dmax >= 2 else None
    Q = {(0, 0): S.One}
    for l in range(Dmax):
        if l == 0:
            Q[(1, 1)], Q[(1, -1)] = u[0], u[1]
        else:
            Q[(l + 1, l + 1)] = dag.add(('Q', l + 1, l + 1), u[0] * Q[(l, l)] - u[1] * Q[(l, -l)])
            Q[(l + 1, -l - 1)] = dag.add(('Q', l + 1, -l - 1), u[1] * Q[(l, l)] + u[0] * Q[(l, -l)])
        for m in range(-l, l + 1):
            terms = [(1, u[2] * Q[(l, m)])]
            if abs(m) <= l - 1:
                x = Q[(l - 1, m)]
                terms.append((-beta[(l, m)], r2 if x == 1 else dag.add(('r2Q', l - 1, m), r2 * x)))
            Q[(l + 1, m)] = lincomb(dag, ('Q', l + 1, m), terms, consts)
    spow = [S.One, r2]
    for k in range(2, Dmax // 2 + 1):
        spow.append(dag.add(('s', k), spow[-1] * r2))
    per_block = {}
    for (b, la, lb, _), off in zip(blocks(vLA, vLB), offsets):
        D = la + lb
        rho = {}
        for L in range(D % 2, D + 1, 2):
            if L < abs(la - lb):
                continue
            k = (D - L) // 2
            terms = []
            for i in range(k + 1):
                c = 1
                for j in range(i):
                    c *= 2 * (k - j) * (2 * (k - j) + 2 * L + 1)
                x = acc(off + i)
                if k - i > 0:
                    x = dag.add(('sa', b, k - i, i), spow[k - i] * x)
                terms.append((Rational(c, factorial(i)), x))
            rho[L] = lincomb(dag, ('rho', b, L), terms, consts)
        G = gaunt(la, lb)
        Z = {}
        res = [[None] * (2 * lb + 1) for _ in range(2 * la + 1)]
        for ma in range(-la, la + 1):
            for mb in range(-lb, lb + 1):
                key = ('o', b) + ((min(ma, mb), max(ma, mb)) if la == lb else (ma, mb))
                hit = dag.get(key)
                if hit is None:
                    terms = []
                    for (L, M), g in G[(ma, mb)]:
                        if (L, M) not in Z:
                            Z[(L, M)] = rho[L] if Q[(L, M)] == 1 else dag.add(('Z', b, L, M), Q[(L, M)] * rho[L])
                        terms.append((g * sigma[(L, M)], Z[(L, M)]))
                    hit = lincomb(dag, key, terms, consts)
                res[ma + la][mb + lb] = hit
        per_block[b] = res
    outs = assemble(vLA, vLB, per_block)
    if fused:
        return Body(dag.assignments, outs), consts
    return Body([], prim), Body(dag.assignments, outs), consts

#####################################
#   Candidates and selection        #
#####################################

def methods_for(frame, method):
    """the methods of a frame: 'auto' = all, or a comma separated list ('sep' only in frame 'zy')"""
    ms = list(METHODS) if method == 'auto' else method.split(',')
    return [m for m in ms if m != 'sep' or frame == 'zy']

def _tot(c, n):
    return n * c['pre'] + (n - 1) * c['acc'] + c['post']

class PureKernel:
    """
    The bodies of a PURE kernel:
      fused : (Body, consts)                          one primitive, straight into the integrals
      prim  : Body                                    per primitive: the accumulated values (x ratios)
      fin   : (Body, consts)                          after the contraction, from base_integral_<k>[g]
      coords: Body or None                            G' - P'_0 of a tile (frames 'z', 'zy')
      frames: frames of the two structures; fused_choice / tiled_choice: (frame, method);
      info  : {(frame, method): counts} of every candidate
    """

def select(vLA, vLB, same_center, method='auto', frame='auto', path_search='auto', verbose=False):
    """
    Different centers: every (frame, method) candidate with its cheapest variants (operation counts
    of the raw DAGs: post-contraction variants first, then the OS axis heuristics); the fused body
    (nprim = 1) is the candidate with the fewest operations, the tiled bodies the candidate with the
    smallest worst ratio to the best over NPRIMS (round 4's rule for the HRR kernels), among the
    frames AUTO_FRAMES (frame 'auto', measured), all frames (frame 'ops') or the given frame.
    """
    vLA, vLB = tuple(vLA), tuple(vLB)
    k = PureKernel()
    k.same_center, k.vLA, k.vLB = same_center, vLA, vLB
    if same_center:
        # the Gaunt form or the Cartesian finish + projection, whichever has fewer operations (per body)
        forms = ('gaunt', 'proj')
        fused = {f: build_same_center(vLA, vLB, True, f) for f in forms}
        tiled = {f: build_same_center(vLA, vLB, False, f) for f in forms}
        ff = min(forms, key=lambda f: fused[f][0].cse_count())
        ft = min(forms, key=lambda f: tiled[f][1].cse_count())
        k.fused = fused[ff]
        prim, fin, consts = tiled[ft]
        k.prim, k.fin, k.coords = prim, (fin, consts), None
        k.frames, k.fused_choice, k.tiled_choice = (), ('-', ff), ('-', ft)
        k.info = {('-', f): {'fused': fused[f][0].cse_count(), 'pre': prim.count(), 'acc': len(prim.outputs),
                             'post': tiled[f][1].cse_count()} for f in forms}
        k.counts = {'fused': fused[ff][0].cse_count(), 'pre': prim.count(), 'acc': len(prim.outputs), 'post': fin.cse_count()}
        return k
    if frame not in FRAMES + ('auto', 'ops'):
        raise ValueError(f"pure: unknown frame '{frame}' (expected 'auto', 'ops' or one of {FRAMES}).")
    if method != 'auto' and not set(method.split(',')) <= set(METHODS):
        raise ValueError(f"pure: unknown method '{method}' (expected 'auto' or a comma list from {METHODS}).")
    if frame == 'auto':
        fused_frames, tiled_frames = AUTO_FRAMES['fused'], AUTO_FRAMES['tiled']
    else:
        fused_frames = tiled_frames = FRAMES if frame == 'ops' else (frame,)
    frames = [f for f in FRAMES if f in fused_frames + tiled_frames]
    plan = None
    if path_search and (method == 'auto' or 'path' in method.split(',')):
        import pathsearch
        plan = pathsearch.plan_dag('vrr', vLA, vLB, search_missing=path_search is True)
    nratio = lambda used: sum(1 for b, _ in used if blocks(vLA, vLB)[b][3] is not None)
    cands = []
    for fr in frames:
        for me in methods_for(fr, method):
            if me == 'path' and plan is None:
                continue
            posts = [(v,) + build_post(fr, me, vLA, vLB, v) for v in post_variants(fr, me)]
            pv_q, fin, used, coords, consts = min(posts, key=lambda t: t[1].count())
            prims = [(v, build_prim(fr, me, vLA, vLB, used, v, plan)) for v in prim_variants(me)]
            pv_p, prim = min(prims, key=lambda t: t[1].count())
            fused = build_fused(fr, me, vLA, vLB, pv_p, pv_q, plan)
            c = {'pre': prim.count() + nratio(used), 'acc': len(used),
                 'post': fin.count() + (coords.count() if coords is not None else 0), 'fused': fused[0].count()}
            cands.append({'frame': fr, 'method': me, 'prim': prim, 'fin': (fin, consts), 'coords': coords,
                          'used': used, 'fused': fused, 'counts': c, 'variants': (pv_p, pv_q)})
            if verbose:
                print(f"  pure candidate {fr}/{me}: one primitive {c['fused']}; per primitive {c['pre']}, "
                      f"{c['acc']} accumulated, {c['post']} after the contraction")
    if not cands:
        raise ValueError(f"pure: no candidate for method '{method}' and frame '{frame}'.")
    cf = [c for c in cands if c['frame'] in fused_frames]
    ct = [c for c in cands if c['frame'] in tiled_frames]
    if not cf or not ct:
        raise ValueError(f"pure: no candidate for method '{method}' and frame '{frame}'.")
    kf = min(cf, key=lambda c: c['counts']['fused'])
    best = {n: min(_tot(c['counts'], n) for c in ct) for n in NPRIMS}
    kt = min(ct, key=lambda c: max(_tot(c['counts'], n) / best[n] for n in NPRIMS))
    k.fused = kf['fused']
    k.prim, k.fin, k.coords, k.used = kt['prim'], kt['fin'], kt['coords'], kt['used']
    k.fused_choice, k.tiled_choice = (kf['frame'], kf['method']), (kt['frame'], kt['method'])
    k.frames = tuple(sorted({kf['frame'], kt['frame']}))
    k.info = {(c['frame'], c['method']): c['counts'] for c in cands}
    k.counts = {'fused': kf['counts']['fused'], 'pre': kt['counts']['pre'], 'acc': kt['counts']['acc'],
                'post': kt['counts']['post']}
    if verbose:
        print(f"  pure: one primitive {kf['frame']}/{kf['method']}, tiled {kt['frame']}/{kt['method']}")
    return k

#####################################
#   Per-call setup                  #
#####################################

def _f(x):
    """double literal of an exact SymPy number"""
    return repr(float(sympify(x).evalf(30)))

def setup_lines(names, ls):
    """
    C++ lines (in double) defining fr.<name> for every per-call scalar in names, from ABx, ABy, ABz;
    ls: the angular momenta of the rotated shells
    """
    L = ["const double dABx = ABx, dABy = ABy, dABz = ABz;",
         "const double rho = SNK_SQRT(dABx*dABx + dABy*dABy);",
         "const double nab = SNK_SQRT(rho*rho + dABz*dABz);",
         "const double cphi = rho > 0 ? dABx/rho : 1.0, sphi = rho > 0 ? dABy/rho : 0.0;",
         "const double cth = nab > 0 ? dABz/nab : 1.0, sth = nab > 0 ? rho/nab : 0.0;",
         "(void)rho; (void)nab; (void)cphi; (void)sphi; (void)cth; (void)sth;"]
    defs = {"zy_n0": "sth*cphi", "zy_n1": "sth*sphi", "zy_n2": "cth",
            "zy_qx0": "-cth*cphi", "zy_qx1": "-cth*sphi", "zy_qx2": "sth", "zy_qy0": "sphi", "zy_qy1": "-cphi",
            "zy_qz0": "-sth*cphi", "zy_qz1": "-sth*sphi", "zy_qz2": "-cth", "zy_r": "nab",
            "z_c": "cphi", "z_s": "sphi", "z_qx0": "-cphi", "z_qx1": "-sphi", "z_qy0": "sphi", "z_qy1": "-cphi",
            "z_abx": "rho", "z_abz": "dABz", "ABx": "dABx", "ABy": "dABy", "ABz": "dABz"}
    lmax = max(list(ls) + [0])
    mmax = 2 * lmax
    L.append(f"double cz[{mmax + 2}], sz[{mmax + 2}];")
    L.append("cz[0] = 1.0; sz[0] = 0.0;")
    L.append(f"for (int m = 1; m <= {mmax}; ++m) {{ cz[m] = cz[m-1]*cphi - sz[m-1]*sphi; sz[m] = sz[m-1]*cphi + cz[m-1]*sphi; }}")
    for m in range(0, mmax + 1):
        defs[f"cz{m}"], defs[f"sz{m}"] = f"cz[{m}]", f"sz[{m}]"
        defs[f"hc{m}"], defs[f"hs{m}"] = f"0.5*cz[{m}]", f"0.5*sz[{m}]"
    L.append(f"double cp[{2 * lmax + 3}];")
    L.append("cp[0] = 1.0;")
    L.append(f"for (int k = 1; k <= {2 * lmax + 2}; ++k) cp[k] = cp[k-1]*cth;")
    for l in sorted(set(ls)):
        for (i, k), (N, poly) in rb_polys(l).items():
            terms = [f"{_f(N * Rational(cf.numerator, cf.denominator))}*cp[{a}]" + ("*sth" if b == 1 else "")
                     for (a, b), cf in sorted(poly.items())]
            defs[f"rb{l}_{i}_{k}"] = " + ".join(terms)
        lam = [x for x, _ in scaled_standard_basis(l)]
        for i, m in enumerate(range(-l, l + 1)):
            am = abs(m)
            ip, im = am + l, l - am
            if m == 0:
                defs[f"wz{l}_{i}_{i}"] = _f(1 / lam[i])
            elif m > 0:
                defs[f"wz{l}_{i}_{ip}"] = f"cz[{am}]*{_f(1 / lam[ip])}"
                defs[f"wz{l}_{i}_{im}"] = f"-sz[{am}]*{_f(1 / lam[im])}"
            else:
                defs[f"wz{l}_{i}_{ip}"] = f"sz[{am}]*{_f(1 / lam[ip])}"
                defs[f"wz{l}_{i}_{im}"] = f"cz[{am}]*{_f(1 / lam[im])}"
    missing = sorted(n for n in names if n not in defs)
    assert not missing, missing
    for n in sorted(names):
        L.append(f"fr.{n} = T({defs[n]});")
    return L

def setup_values(names, ls, AB):
    """the per-call scalars as numbers (mpmath, for the checks), as the C++ setup computes them"""
    import mpmath as mp
    ABx, ABy, ABz = (mp.mpf(x) for x in AB)
    rho = mp.sqrt(ABx**2 + ABy**2)
    nab = mp.sqrt(rho**2 + ABz**2)
    cphi, sphi = (ABx / rho, ABy / rho) if rho > 0 else (mp.mpf(1), mp.mpf(0))
    cth, sth = (ABz / nab, rho / nab) if nab > 0 else (mp.mpf(1), mp.mpf(0))
    v = {"zy_n0": sth * cphi, "zy_n1": sth * sphi, "zy_n2": cth, "zy_qx0": -cth * cphi, "zy_qx1": -cth * sphi,
         "zy_qx2": sth, "zy_qy0": sphi, "zy_qy1": -cphi, "zy_qz0": -sth * cphi, "zy_qz1": -sth * sphi,
         "zy_qz2": -cth, "zy_r": nab, "z_c": cphi, "z_s": sphi, "z_qx0": -cphi, "z_qx1": -sphi, "z_qy0": sphi,
         "z_qy1": -cphi, "z_abx": rho, "z_abz": ABz}
    lmax = max(list(ls) + [0])
    cz, sz = [mp.mpf(1)], [mp.mpf(0)]
    for m in range(1, 2 * lmax + 1):
        cz.append(cz[-1] * cphi - sz[-1] * sphi)
        sz.append(sz[-1] * cphi + cz[-2] * sphi)
    for m in range(2 * lmax + 1):
        v[f"cz{m}"], v[f"sz{m}"], v[f"hc{m}"], v[f"hs{m}"] = cz[m], sz[m], cz[m] / 2, sz[m] / 2
    for l in set(ls):
        for (i, k), (N, poly) in rb_polys(l).items():
            v[f"rb{l}_{i}_{k}"] = sum(mp.mpf(N.evalf(60)) * mp.mpf(cf.numerator) / cf.denominator * cth**a * sth**b
                                      for (a, b), cf in poly.items())
        lam = [mp.mpf(x.evalf(60)) for x, _ in scaled_standard_basis(l)]
        for i, m in enumerate(range(-l, l + 1)):
            am = abs(m)
            ip, im = am + l, l - am
            if m == 0:
                v[f"wz{l}_{i}_{i}"] = 1 / lam[i]
            elif m > 0:
                v[f"wz{l}_{i}_{ip}"], v[f"wz{l}_{i}_{im}"] = cz[am] / lam[ip], -sz[am] / lam[im]
            else:
                v[f"wz{l}_{i}_{ip}"], v[f"wz{l}_{i}_{im}"] = sz[am] / lam[ip], cz[am] / lam[im]
    return {n: v[n] for n in names}

# per-primitive scalars: name -> (C++ definition, dependencies); 'fr.' members are per-call scalars
PRIM_SCALARS = {
    "zy_pa": ("fr.zy_n0*v_PAx[prim] + fr.zy_n1*v_PAy[prim] + fr.zy_n2*v_PAz[prim]", ["zy_n0", "zy_n1", "zy_n2"]),
    "zy_pb": ("zy_pa + fr.zy_r", ["zy_pa", "zy_r"]),
    "zy_dpa": ("zy_pa - (fr.zy_n0*v_PAx[0] + fr.zy_n1*v_PAy[0] + fr.zy_n2*v_PAz[0])", ["zy_pa", "zy_n0", "zy_n1", "zy_n2"]),
    "z_pax": ("fr.z_c*v_PAx[prim] + fr.z_s*v_PAy[prim]", ["z_c", "z_s"]),
    "PAz": ("v_PAz[prim]", []),
    "PAx": ("v_PAx[prim]", []),
    "PAy": ("v_PAy[prim]", []),
    "z_pbx": ("z_pax + fr.z_abx", ["z_pax", "z_abx"]),
    "z_pbz": ("PAz + fr.z_abz", ["PAz", "z_abz"]),
    "z_dpax": ("z_pax - (fr.z_c*v_PAx[0] + fr.z_s*v_PAy[0])", ["z_pax", "z_c", "z_s"]),
    "z_dpaz": ("PAz - v_PAz[0]", ["PAz"]),
    "PBx": ("v_PAx[prim] + fr.ABx", ["ABx"]),
    "PBy": ("v_PAy[prim] + fr.ABy", ["ABy"]),
    "PBz": ("v_PAz[prim] + fr.ABz", ["ABz"]),
}

#####################################
#   Checks                          #
#####################################

def evaluate(assignments, outputs, values):
    """evaluate a DAG with numbers (mpmath or Fraction) for the symbols in values (by name)"""
    vals = dict(values)
    def ev(e):
        if e.is_Symbol:
            return vals[e.name]
        if e.is_Integer:
            return int(e)
        if e.is_Rational:
            return Fraction(int(e.p), int(e.q))
        if e.is_Add:
            r = 0
            for t in e.args:
                r = r + ev(t)
            return r
        if e.is_Mul:
            r = 1
            for t in e.args:
                r = r * ev(t)
            return r
        if e.is_Pow and e.exp.is_Integer and e.exp > 0:
            return ev(e.base) ** int(e.exp)
        raise ValueError(f"evaluate: unexpected {e}")
    for s, e in assignments:
        vals[s.name] = ev(e)
    return [ev(sympify(o)) for o in outputs]

def os_reference(la, lb, sb, tpi, PA, PB, PGv):
    """Cartesian [a|b] (kernel order) by the two-center OS recurrence, one primitive"""
    memo = {}
    def I(a, b, m):
        if min(a) < 0 or min(b) < 0:
            return 0
        if sum(a) + sum(b) == 0:
            return sb[m]
        key = (a, b, m)
        if key in memo:
            return memo[key]
        if sum(a) > 0:
            i = next(d for d in range(3) if a[d] > 0)
            a1 = _dec(a, i)
            v = PA[i] * I(a1, b, m) - PGv[i] * I(a1, b, m + 1)
            if a1[i] > 0:
                v += a1[i] * tpi * (I(_dec(a1, i), b, m) - I(_dec(a1, i), b, m + 1))
            if b[i] > 0:
                v += b[i] * tpi * (I(a1, _dec(b, i), m) - I(a1, _dec(b, i), m + 1))
        else:
            i = next(d for d in range(3) if b[d] > 0)
            b1 = _dec(b, i)
            v = PB[i] * I(a, b1, m) - PGv[i] * I(a, b1, m + 1)
            if b1[i] > 0:
                v += b1[i] * tpi * (I(a, _dec(b1, i), m) - I(a, _dec(b1, i), m + 1))
        memo[key] = v
        return v
    return [[I(a, b, 0) for b in cart_list(lb)] for a in cart_list(la)]

def reference(vLA, vLB, prims, AB):
    """pure integrals (kernel order) of a (multi)shell pair: sum over primitives of OS + transform;
    prims: [(sb list, tpi, PA (3), PG (3), ratios list)]"""
    import mpmath as mp
    out = None
    for sb, tpi, PA, PGv, ratios in prims:
        PB = [PA[i] + AB[i] for i in range(3)]
        res = []
        carts = {(la, lb): os_reference(la, lb, sb, tpi, PA, PB, PGv) for la in vLA for lb in vLB}
        for iA, la in enumerate(vLA):
            Ca = [[mp.mpf(x.evalf(60)) for x in row] for row in pure_matrix(la)]
            for ia in range(2 * la + 1):
                for iB, lb in enumerate(vLB):
                    Cb = [[mp.mpf(x.evalf(60)) for x in row] for row in pure_matrix(lb)]
                    cart = carts[(la, lb)]
                    r = ratios[iA * len(vLB) + iB]
                    for ib in range(2 * lb + 1):
                        res.append(r * sum(Ca[ia][p] * Cb[ib][q] * cart[p][q]
                                           for p in range(ncart(la)) for q in range(ncart(lb))))
        out = res if out is None else [x + y for x, y in zip(out, res)]
    return out

def random_prims(vLA, vLB, nprim, rng, AB, same_center):
    """physically consistent random inputs: PA = -t AB, PG_p = PG_0 + PA_p - PA_0; Boys values,
    tpi and contraction ratios random (the identities hold for any values)"""
    import mpmath as mp
    D = max(vLA) + max(vLB)
    nb = len(vLA) * len(vLB)
    PG0 = [mp.mpf(rng.uniform(-2, 2)) for _ in range(3)]
    prims = []
    PA0 = None
    for p in range(nprim):
        t = mp.mpf(0) if same_center else mp.mpf(rng.uniform(0.05, 0.95))
        PA = [-t * AB[i] for i in range(3)]
        if PA0 is None:
            PA0 = PA
        PGv = [PG0[i] + PA[i] - PA0[i] for i in range(3)]
        sb = [mp.mpf(rng.uniform(-1, 1)) for _ in range(D + 1)]
        tpi = mp.mpf(rng.uniform(0.05, 1.0))
        ratios = [mp.mpf(rng.uniform(0.2, 2.0)) for _ in range(nb - 1)] + [mp.mpf(1)]
        prims.append((sb, tpi, PA, PGv, ratios))
    return prims

def _values_prim(prim, PA0, fv, AB):
    """values of the per-primitive symbols (and the per-call ones in fv) of one primitive"""
    sb, tpi, PA, PGv, ratios = prim
    v = {f"scaled_boys_{n}[g]": x for n, x in enumerate(sb)}
    v["tpi"], v["htpi"] = tpi, tpi / 2
    for c in range(2, 2 * len(sb) + 2):
        v[f"tpi_{c}"] = c * tpi
    for i, c in enumerate("xyz"):
        v[f"PG{c}[g]"], v[f"PA{c}"], v[f"PB{c}"], v[f"AB{c}"] = PGv[i], PA[i], PA[i] + AB[i], AB[i]
    for r, x in enumerate(ratios[:-1]):
        v[f"ratio_{r}"] = x
    if "zy_n0" in fv:
        pa = fv["zy_n0"] * PA[0] + fv["zy_n1"] * PA[1] + fv["zy_n2"] * PA[2]
        pa0 = fv["zy_n0"] * PA0[0] + fv["zy_n1"] * PA0[1] + fv["zy_n2"] * PA0[2]
        v.update({"zy_pa": pa, "zy_pb": pa + fv["zy_r"], "zy_dpa": pa - pa0})
    if "z_c" in fv:
        pax = fv["z_c"] * PA[0] + fv["z_s"] * PA[1]
        pax0 = fv["z_c"] * PA0[0] + fv["z_s"] * PA0[1]
        v.update({"z_pax": pax, "z_pbx": pax + fv["z_abx"], "z_pbz": PA[2] + fv["z_abz"],
                  "z_dpax": pax - pax0, "z_dpaz": PA[2] - PA0[2]})
    v.update(fv)
    return v

ALL_FRAME_NAMES = ["zy_n0", "zy_n1", "zy_n2", "zy_qx0", "zy_qx1", "zy_qx2", "zy_qy0", "zy_qy1", "zy_qz0", "zy_qz1",
                   "zy_qz2", "zy_r", "z_c", "z_s", "z_qx0", "z_qx1", "z_qy0", "z_qy1", "z_abx", "z_abz"]

def _const_values(consts):
    import mpmath as mp
    return {n: mp.mpf(c.evalf(60)) for n, c in consts.values.items()}

def _rot_names(ls):
    names = []
    for m in range(2 * max(ls) + 1):
        names += [f"cz{m}", f"sz{m}", f"hc{m}", f"hs{m}"]
    for l in set(ls):
        names += [f"rb{l}_{i}_{k}" for (i, k) in rb_polys(l)]
        for i in range(2 * l + 1):
            names += [f"wz{l}_{i}_{j}" for j in {i, 2 * l - i}]
    return names

def check_kernel(vLA, vLB, same_center, frame=None, method=None, nprim=3, seed=0):
    """
    max relative error, against OS + the Racah transform in 50-digit arithmetic (about 1e-45 if
    the construction is exact), of the fused body (one primitive; last post-contraction variant)
    and of the tiled bodies (nprim primitives; first variant) of one candidate, random physical
    geometry; None if the candidate does not exist ('path' without a stored plan)
    """
    import mpmath as mp
    import random
    mp.mp.dps = 50
    vLA, vLB = tuple(vLA), tuple(vLB)
    rng = random.Random(seed + 100 * sum(vLA) + sum(vLB))
    AB = [mp.mpf(0)] * 3 if same_center else [mp.mpf(rng.uniform(-2, 2)) for _ in range(3)]
    prims = random_prims(vLA, vLB, nprim, rng, AB, same_center)
    ls = list(vLA) + list(vLB)
    fv = {} if same_center else setup_values(ALL_FRAME_NAMES + _rot_names(ls), ls, AB)
    if same_center:
        fused, fconsts = build_same_center(vLA, vLB, True, method or 'gaunt')
        prim, fin, tconsts = build_same_center(vLA, vLB, False, method or 'gaunt')
        coords = None
    else:
        plan = None
        if method == 'path':
            import pathsearch
            plan = pathsearch.plan_dag('vrr', vLA, vLB, search_missing=False)
            if plan is None:
                return None
        qvs = post_variants(frame, method)
        fused, fconsts = build_fused(frame, method, vLA, vLB, prim_variants(method)[-1], qvs[-1], plan)
        fin, used, coords, tconsts = build_post(frame, method, vLA, vLB, qvs[0])
        prim = build_prim(frame, method, vLA, vLB, used, prim_variants(method)[0], plan)
    PA0 = prims[0][2]
    v0 = _values_prim(prims[0], PA0, fv, AB)
    errs = []
    # fused: one primitive
    got = evaluate(fused.assignments, fused.outputs, {**v0, **_const_values(fconsts)})
    ref = reference(vLA, vLB, prims[:1], AB)
    errs.append(max(abs(g - r) for g, r in zip(got, ref)) / max(abs(x) for x in ref))
    # tiled: coords of primitive 0, accumulation, finish
    fco = {}
    if coords is not None:
        fco = {FCOORD[i].name: x for i, x in zip(coords_used(frame, method), evaluate([], coords.outputs, v0))}
    accs = None
    for p in prims:
        a = evaluate(prim.assignments, prim.outputs, {**_values_prim(p, PA0, fv, AB), **fco})
        accs = a if accs is None else [x + y for x, y in zip(accs, a)]
    vals = {**v0, **fco, **_const_values(tconsts)}
    vals.update({f"base_integral_{i}[g]": x for i, x in enumerate(accs)})
    got = evaluate(fin.assignments, fin.outputs, vals)
    ref = reference(vLA, vLB, prims, AB)
    errs.append(max(abs(g - r) for g, r in zip(got, ref)) / max(abs(x) for x in ref))
    return max(errs)

def check_purecart(csv_dir):
    """Q-Chem's purecart matrices (rows m = -l..l on normalized Cartesians, columns in the kernels'
    order) times N_c / N_(x^l) must equal the Racah S_lm (to the CSV's 16 digits)"""
    import csv
    import os
    out = []
    for l, name in ((2, "d"), (3, "f")):
        path = os.path.join(csv_dir, f"purecart_{name}.csv")
        if not os.path.exists(path):
            continue
        with open(path) as fh:
            rows = [[float(x) for x in r] for r in csv.reader(fh) if r]
        dfact = lambda n: 1 if n <= 0 else n * dfact(n - 2)
        worst = 0.0
        for k, m in enumerate(range(-l, l + 1)):
            S_ = harmonic_poly(l, m)
            for c, e in enumerate(cart_list(l)):
                rel = (dfact(2 * l - 1) / (dfact(2 * e[0] - 1) * dfact(2 * e[1] - 1) * dfact(2 * e[2] - 1))) ** 0.5
                worst = max(worst, abs(rows[k][c] * rel - float(S_.get(e, 0))))
        out.append((name, worst))
    return out

def _pairs(lmax):
    pairs = [((a,), (b,)) for L in range(1, lmax + 1) for a in range(L, -1, -1) for b in [L - a]]
    pairs += [((0, 1), (0, 1)), ((0, 1, 2), (1,)), ((1,), (0, 1, 2)), ((0, 1, 2), (0, 1)), ((0, 1, 2), (0, 1, 2))]
    pairs += [((1,), (0, 0)), ((0, 1), (0, 0)), ((2,), (0, 0)), ((4,), (0, 0))]    # SS multishells
    return pairs

if __name__ == "__main__":
    import argparse
    import os
    import time
    ap = argparse.ArgumentParser(description="checks of the pure-function kernels (round 5)")
    ap.add_argument("--check", action="store_true", help="every pair, frame and method against OS + transform")
    ap.add_argument("--lmax", type=int, default=8, help="LA + LB <= lmax (default 8)")
    ap.add_argument("--purecart", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pure"),
                    help="directory with Q-Chem's purecart_d.csv / purecart_f.csv")
    a = ap.parse_args()
    for name, err in check_purecart(a.purecart):
        print(f"purecart_{name}.csv vs Racah S_lm (x N_c / N_x^l): max |difference| {err:.1e}")
    if a.check:
        worst = 0.0
        t0 = time.time()
        for vLA, vLB in _pairs(a.lmax):
            name = "".join(SHELLS[x] for x in vLA) + "|" + "".join(SHELLS[x] for x in vLB)
            row = []
            for fr in FRAMES:
                for me in METHODS:
                    if me == 'sep' and fr != 'zy':
                        continue
                    e = check_kernel(vLA, vLB, False, fr, me)
                    if e is None:
                        continue
                    worst = max(worst, e)
                    row.append(f"{fr}/{me} {float(e):.0e}")
            for form in ('gaunt', 'proj'):
                e = check_kernel(vLA, vLB, True, None, form)
                worst = max(worst, e)
                row.append(f"same/{form} {float(e):.0e}")
            print(f"{name:10s} " + "  ".join(row), flush=True)
        print(f"worst relative error (50 digits): {float(worst):.1e}  ({time.time() - t0:.0f} s)")
        raise SystemExit(0 if worst < 1e-35 else 1)
