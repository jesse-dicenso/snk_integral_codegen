#
#   Frame rotation for the different-center Cartesian kernels (option frame_rotation of codegen.generate_vrr /
#   generate_hrr; EXPERIMENTAL). python frame.py --check verifies the constructions (see the end).
#
#   For a different-center pair P - A = -(b/p) AB is parallel to AB for every primitive pair. In the frame
#   r' = Q r, Q = Ry(-theta) Rz(-phi) (rows e1 = (cth cphi, cth sphi, -sth), e2 = (-sphi, cphi, 0), e3 = n =
#   AB/|AB|), AB' = (0, 0, R), R = |AB|, and PA' = (0, 0, a) with a = n.PA. Since P_p - P_0 is parallel to AB
#   too, the offset t = G' - P' of a grid point has the same transverse components (tx, ty) for every
#   primitive; only tz = tz_0 - (a_p - a_0) changes. (From the round 5 PURE kernels, method 'sep'.)
#
#   Per primitive (transverse separation, delta = 1/(4p)):
#       [e]' = sum_{j1,j2} X_{ex,j1}(tx) X_{ey,j2}(ty) delta^J Z^(ex+ey-2J)_J(ez),   J = j1 + j2
#       Z^(n)_J(ez) = Z^(n)_{J-1}(ez) - Z^(n+1)_{J-1}(ez),   Z^(n)_0 = W^(n)(ez) = [0,0,ez]^(n) (1-D OS along z),
#       X_{n,j}(w) = n! / ((n-2j)! j!) w^(n-2j)
#   so per primitive only the 1-D triangle W, the differences Z and delta^J are needed (accumulated as
#   delta^J Z^(n)_J(ez) per (LA, LB) block). Then, exponent-independent:
#       z-HRR    H(n,J; az, bz+1) = H(n,J; az+1, bz) + R H(n,J; az, bz)     (the x, y steps are relabelings)
#       transverse expansion with tx, ty -> the Cartesian integrals (a'|b')' in the frame
#       back-rotation to the original frame: (r - A)^a = (Q^T (r' - A'))^a, Q^T = Rz(phi) Ry(theta), on each
#                shell index in two block-diagonal stages: u = Ry(theta) r' (blocks of equal y power), then
#                r = Rz(phi) u (blocks of equal z power); a degree-n block is (n+1) x (n+1), its entries are
#                polynomials in cos / sin, computed per call (in double)
#
#   Kernels: HRR_<A>_<B>_FR (tiled: per tile the coords (tx, ty, tz_0) of primitive 0, the accumulated values
#   of every primitive, then the finish once per grid point) and VRR_<A>_<B>_FR (fused: everything per
#   primitive, with the coords of the primitive's own P - G, summed into the outputs). Both assume physical
#   inputs (P - A parallel to AB); the tiled kernel also P - G_p = P - G_0 + (PA_p - PA_0).
#
#   Everything is exact (SymPy integers; the rotation entries are per-call symbols).
#

from math import comb, factorial

from sympy import Add, Symbol, sympify

from recurrences import _Dag, tpi_times

SHELLS = "SPDFGHIJKLMNO"

def cart_list(l):
    """Cartesian components of a shell, in the kernels' order"""
    return [(lx, ly, l - lx - ly) for lx in range(l, -1, -1) for ly in range(l - lx, -1, -1)]

def blocks(vLA, vLB):
    """(index, la, lb, ratio index or None) of every (LA, LB) block, in output order"""
    nA, nB = len(vLA), len(vLB)
    return [(iA * nB + iB, la, lb, None if (iA == nA - 1 and iB == nB - 1) else iA * nB + iB)
            for iA, la in enumerate(vLA) for iB, lb in enumerate(vLB)]

def assemble(vLA, vLB, per_block):
    """outputs in kernel order (iLA, a, iLB, b) from per_block[block][(a, b)]"""
    out, nB = [], len(vLB)
    for iA, la in enumerate(vLA):
        for a in cart_list(la):
            for iB, lb in enumerate(vLB):
                out += [per_block[iA * nB + iB][(a, b)] for b in cart_list(lb)]
    return out

def lincomb(dag, key, terms):
    """sum of c * x over terms (c an integer or a per-call symbol), equal integers grouped"""
    groups, other = {}, []
    for c, x in terms:
        if c == 0 or x == 0:
            continue
        c = sympify(c)
        if not c.is_number:
            other.append(c * x)
            continue
        groups.setdefault(abs(c), []).append(x if c > 0 else -x)
    parts = []
    for a, xs in sorted(groups.items(), key=lambda t: (t[0] != 1, str(t[0]))):
        s = Add(*xs)
        if a != 1 and len(xs) > 1:
            s = dag.add(('lcs', key, a), s)          # one multiply per group
        parts.append(s if a == 1 else a * s)
    return dag.add(key, Add(*parts, *other))

#####################################
#   The frame and its inputs        #
#####################################
#   per-call scalars (members of the kernel's frame struct, set by the setup from AB in double):
#       zy_n0..2 = n, zy_qx0..2 = -e1, zy_qy0..1 = -e2[:2], zy_qz0..2 = -n, zy_r = |AB|,
#       ry<L>_<m>_<k> / rz<L>_<a>_<m>: the entries of the two rotation stages for shells of angular momentum L
#   per-primitive scalars: zy_pa = n.PA, zy_dpa = zy_pa - zy_pa0 (PRIM_SCALARS; zy_pa0 = n.PA of primitive 0, a
#   member set by the kernel)
#   grid values: PG<c>[g] (the primitive's P - G), fx[g], fy[g], fz[g] (the tile's G' - P'_0, tiled kernels)

PG = [Symbol(f"PG{c}[g]") for c in "xyz"]
FCOORD = [Symbol(f"f{c}[g]") for c in "xyz"]

def coords_exprs():
    """G' - P' from P - G (of one primitive): [x', y', z']"""
    s = Symbol
    return [s("zy_qx0") * PG[0] + s("zy_qx1") * PG[1] + s("zy_qx2") * PG[2],
            s("zy_qy0") * PG[0] + s("zy_qy1") * PG[1],
            s("zy_qz0") * PG[0] + s("zy_qz1") * PG[1] + s("zy_qz2") * PG[2]]

def boys(m):
    return Symbol(f"scaled_boys_{m}[g]")

def pt_fn(dag, tiled):
    """i -> G' - P' of this primitive, component i: tiled kernels from the tile's coords (z shifted per
    primitive), fused ones from the primitive's own P - G"""
    t0 = FCOORD if tiled else coords_exprs()
    shift = [0, 0, Symbol("zy_dpa") if tiled else 0]
    def pt(i):
        e = t0[i] - shift[i]
        if e.is_Symbol:
            return e
        hit = dag.get(('pt', i))
        return hit if hit is not None else dag.add(('pt', i), e)
    return pt

def sep_prim(dag, pt):
    """key (n, J, ez) -> delta^J Z^(n)_J(ez), from the 1-D OS recurrence along z"""
    a, tz, htpi = Symbol("zy_pa"), pt(2), Symbol("htpi")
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

def sep_post(dag, acc, la, lb, tx, ty, xfirst, tag=()):
    """{(a, b): (a|b)'} from acc((n, J, ez)): z-HRR on the accumulated values, then the transverse
    expansion as nested sums (inner sum over y if xfirst, else over x)"""
    R = Symbol("zy_r")
    def H(n, J, az, bz):
        if bz == 0:
            return acc((n, J, az))
        k = ('hz',) + tag + (n, J, az, bz)
        hit = dag.get(k)
        if hit is not None:
            return hit
        return dag.add(k, H(n, J, az + 1, bz - 1) + R * H(n, J, az, bz - 1))
    def power(w, c, k):
        if k <= 1:
            return 1 if k == 0 else w
        hit = dag.get(('pw', c, k))
        return hit if hit is not None else dag.add(('pw', c, k), power(w, c, k - 1) * w)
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

#####################################
#   Back-rotation                   #
#####################################

def _expand(f1, i, f2, j):
    """(f1)^i (f2)^j for linear forms f = {(X-power, Z-power): {(pc, ps): coef}} -> {(X, Z): {(pc, ps): coef}}"""
    out = {(0, 0): {(0, 0): 1}}
    for f, n in ((f1, i), (f2, j)):
        for _ in range(n):
            nxt = {}
            for e1, p1 in out.items():
                for e2, p2 in f.items():
                    e = (e1[0] + e2[0], e1[1] + e2[1])
                    acc = nxt.setdefault(e, {})
                    for m1, c1 in p1.items():
                        for m2, c2 in p2.items():
                            m = (m1[0] + m2[0], m1[1] + m2[1])
                            acc[m] = acc.get(m, 0) + c1 * c2
            out = nxt
    return {e: {m: c for m, c in p.items() if c != 0} for e, p in out.items()}

C, S, NS = {(1, 0): 1}, {(0, 1): 1}, {(0, 1): -1}

def rotation_entries(l):
    """
    {('ry', m, k): poly, ('rz', a, m): poly} (indices into cart_list(l)), poly {(pc, ps): int}:
      u^m = sum_k ry[m][k] r'^k,  u = Ry(theta) r': u_x = c x' + s z', u_y = y', u_z = -s x' + c z' (c, s of theta)
      r^a = sum_m rz[a][m] u^m,   r = Rz(phi) u:  x = c u_x - s u_y, y = s u_x + c u_y, z = u_z   (c, s of phi)
    """
    cl = cart_list(l)
    idx = {e: i for i, e in enumerate(cl)}
    out = {}
    for mi, (mx, my, mz) in enumerate(cl):          # Ry: (c x' + s z')^mx (-s x' + c z')^mz y'^my
        for (kx, kz), poly in _expand({(1, 0): C, (0, 1): S}, mx, {(1, 0): NS, (0, 1): C}, mz).items():
            if poly:
                out[('ry', mi, idx[(kx, my, kz)])] = poly
    for ai, (ax, ay, az) in enumerate(cl):          # Rz: (c u_x - s u_y)^ax (s u_x + c u_y)^ay u_z^az
        for (ux, uy), poly in _expand({(1, 0): C, (0, 1): NS}, ax, {(1, 0): S, (0, 1): C}, ay).items():
            if poly:
                out[('rz', ai, idx[(ux, uy, az)])] = poly
    return out

def _entry(l, kind, i, j, poly):
    """an entry as a number (constant polynomial) or its per-call symbol"""
    if set(poly) == {(0, 0)}:
        return poly[(0, 0)]
    return Symbol(f"{kind}{l}_{i}_{j}")

def rotate_index(dag, vec, l, key):
    """the back-rotation of one shell index: vec[k] (frame monomials, cart_list order) -> original frame"""
    if l == 0:
        return list(vec)
    ent = rotation_entries(l)
    n = len(vec)
    u = [lincomb(dag, key + ('u', m), [(_entry(l, 'ry', m, k, ent[('ry', m, k)]), vec[k]) for k in range(n) if ('ry', m, k) in ent])
         for m in range(n)]
    return [lincomb(dag, key + ('r', a), [(_entry(l, 'rz', a, m, ent[('rz', a, m)]), u[m]) for m in range(n) if ('rz', a, m) in ent])
            for a in range(n)]

def back_rotation(dag, cart, la, lb, tag=()):
    """{(a, b): (a|b)} in the original frame from cart[(a', b')] in the frame (shell B's index first)"""
    ca, cb = cart_list(la), cart_list(lb)
    half = {a: rotate_index(dag, [cart[(a, b)] for b in cb], lb, ('rb',) + tag + (a,)) for a in ca}
    out = {}
    for j, b in enumerate(cb):
        col = rotate_index(dag, [half[a][j] for a in ca], la, ('ra',) + tag + (b,))
        for i, a in enumerate(ca):
            out[(a, b)] = col[i]
    return out

#####################################
#   Kernel bodies                   #
#####################################

class Body:
    """raw DAG of a body: assignments [(Symbol, expr)] (dead ones dropped) and outputs"""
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
    def count(self):
        from codegen import count_ops
        return count_ops(self.assignments, self.outputs)[0]

def _post(dag, vLA, vLB, accf, tx, ty, xfirst):
    """the Cartesian integrals in kernel order after the contraction; accf(block, key) -> accumulated value"""
    per_block = {}
    for b, la, lb, _ in blocks(vLA, vLB):
        cart = sep_post(dag, lambda k, b=b: accf(b, k), la, lb, tx, ty, xfirst, tag=(b,))
        per_block[b] = back_rotation(dag, cart, la, lb, tag=(b,))
    return assemble(vLA, vLB, per_block)

def tiled_bodies(vLA, vLB):
    """
    HRR_<A>_<B>_FR: {'prim': Body (per primitive: the accumulated values, ratios not applied), 'ratio': ratio
    index of each accumulated value, 'fin': Body (from base_integral_<k>[g], fx[g], fy[g]), 'coords': Body (fx,
    fy, fz of primitive 0 from P - G), 'xfirst': transverse sum order}; the cheaper transverse order
    """
    vLA, vLB = tuple(vLA), tuple(vLB)
    best = None
    for xfirst in (True, False):
        used, index = [], {}
        def accf(b, key):
            if (b, key) not in index:
                index[(b, key)] = len(used)
                used.append((b, key))
            return Symbol(f"base_integral_{index[(b, key)]}[g]")
        dag = _Dag(prefix="t")
        fin = Body(dag.assignments, _post(dag, vLA, vLB, accf, FCOORD[0], FCOORD[1], xfirst))
        if best is None or fin.count() < best[0].count():
            best = (fin, used, xfirst)
    fin, used, xfirst = best
    dag = _Dag(prefix="r")
    val = sep_prim(dag, pt_fn(dag, True))
    ratio = {b: r for b, _, _, r in blocks(vLA, vLB)}
    prim = Body(dag.assignments, [val(key) for _, key in used])
    return {'prim': prim, 'ratio': [ratio[b] for b, _ in used], 'fin': fin, 'coords': Body([], coords_exprs()),
            'xfirst': xfirst}

def fused_body(vLA, vLB):
    """VRR_<A>_<B>_FR: Body of one primitive's Cartesian integrals (kernel order, ratios not applied), everything
    from the primitive's own inputs; the cheaper transverse order"""
    vLA, vLB = tuple(vLA), tuple(vLB)
    best = None
    for xfirst in (True, False):
        dag = _Dag(prefix="f")
        pt = pt_fn(dag, False)
        val = sep_prim(dag, pt)
        body = Body(dag.assignments, _post(dag, vLA, vLB, lambda b, k: val(k), pt(0), pt(1), xfirst))
        if best is None or body.count() < best.count():
            best = body
    return best

#####################################
#   Per-call setup (C++)            #
#####################################

# per-primitive scalars: name -> (C++ definition, frame members and scalars it needs)
PRIM_SCALARS = {
    "zy_pa": ("fr.zy_n0*v_PAx[prim] + fr.zy_n1*v_PAy[prim] + fr.zy_n2*v_PAz[prim]", ["zy_n0", "zy_n1", "zy_n2"]),
    "zy_dpa": ("zy_pa - fr.zy_pa0", ["zy_pa", "zy_pa0"]),
}
FRAME_DEFS = {"zy_n0": "sth*cphi", "zy_n1": "sth*sphi", "zy_n2": "cth",
              "zy_qx0": "-cth*cphi", "zy_qx1": "-cth*sphi", "zy_qx2": "sth", "zy_qy0": "sphi", "zy_qy1": "-cphi",
              "zy_qz0": "-sth*cphi", "zy_qz1": "-sth*sphi", "zy_qz2": "-cth", "zy_r": "nab"}

def is_member(name):
    """zy_pa0 (n.PA of primitive 0) is set by the kernel after the setup"""
    return name in FRAME_DEFS or name == "zy_pa0" or name.startswith(("ry", "rz"))

def members_of(names):
    """frame struct members needed by a body that uses names (directly or through PRIM_SCALARS)"""
    out = set()
    for n in names:
        if is_member(n):
            out.add(n)
        elif n in PRIM_SCALARS:
            out |= {d for d in PRIM_SCALARS[n][1] if is_member(d)}
    return out

def prim_scalar_lines(names):
    """C++ declarations of the per-primitive scalars in names (and the ones they depend on), in order"""
    lines, done = [], set()
    def need(n):
        if n in done:
            return
        done.add(n)
        for d in PRIM_SCALARS[n][1]:
            if d in PRIM_SCALARS:
                need(d)
        lines.append(f"const T {n} = {PRIM_SCALARS[n][0]};")
    for n in sorted(names):
        if n in PRIM_SCALARS:
            need(n)
    return lines

def _poly_c(poly, c, s):
    """C++ (double) of sum coef c^pc s^ps, with power arrays c[], s[]"""
    terms = []
    for (pc, ps), k in sorted(poly.items()):
        f = [f"{c}[{pc}]"] if pc else []
        f += [f"{s}[{ps}]"] if ps else []
        terms.append(("*".join(f) if k == 1 else "-" + "*".join(f) if k == -1 else f"{k}.0" + "".join("*" + x for x in f)) if f else f"{k}.0")
    return " + ".join(t if t else "1.0" for t in terms).replace("+ -", "- ")

def setup_lines(members):
    """C++ lines (double) defining fr.<name> for every member, from ABx, ABy, ABz"""
    L = ["const double dABx = ABx, dABy = ABy, dABz = ABz;",
         "const double rho = SNK_SQRT(dABx*dABx + dABy*dABy);",
         "const double nab = SNK_SQRT(rho*rho + dABz*dABz);",
         "const double cphi = rho > 0 ? dABx/rho : 1.0, sphi = rho > 0 ? dABy/rho : 0.0;",
         "const double cth = nab > 0 ? dABz/nab : 1.0, sth = nab > 0 ? rho/nab : 0.0;",
         "(void)nab; (void)cphi; (void)sphi; (void)cth; (void)sth;"]
    defs = dict(FRAME_DEFS)
    ls = sorted({int(n[2:].split("_")[0]) for n in members if n.startswith(("ry", "rz"))})
    if ls:
        p = max(ls)
        L.append(f"double ct[{p + 1}], st[{p + 1}], cf[{p + 1}], sf[{p + 1}];")
        L.append("ct[0] = st[0] = cf[0] = sf[0] = 1.0;")
        L.append(f"for (int k = 1; k <= {p}; ++k) {{ ct[k] = ct[k-1]*cth; st[k] = st[k-1]*sth; cf[k] = cf[k-1]*cphi; sf[k] = sf[k-1]*sphi; }}")
    for l in ls:
        for (kind, i, j), poly in rotation_entries(l).items():
            defs[f"{kind}{l}_{i}_{j}"] = _poly_c(poly, "ct" if kind == "ry" else "cf", "st" if kind == "ry" else "sf")
    members = sorted(n for n in members if n != "zy_pa0")
    missing = [n for n in members if n not in defs]
    assert not missing, missing
    return L + [f"fr.{n} = T({defs[n]});" for n in members]

#####################################
#   Checks                          #
#####################################

def evaluate(assignments, outputs, values):
    """evaluate a DAG with numbers (mpmath) for the symbols in values (by name)"""
    vals = dict(values)
    def ev(e):
        if e.is_Symbol:
            return vals[e.name]
        if e.is_Integer:
            return int(e)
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

def _dec(t, d):
    t = list(t); t[d] -= 1; return tuple(t)

def os_reference(la, lb, sb, tpi, PA, PB, PGv):
    """{(a, b): [a|b]} by the two-center OS recurrence, one primitive"""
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
    return {(a, b): I(a, b, 0) for a in cart_list(la) for b in cart_list(lb)}

def frame_values(AB, ls):
    """the per-call scalars as numbers (mpmath), as the C++ setup computes them"""
    import mpmath as mp
    ABx, ABy, ABz = AB
    rho = mp.sqrt(ABx**2 + ABy**2)
    nab = mp.sqrt(rho**2 + ABz**2)
    cphi, sphi = (ABx / rho, ABy / rho) if rho > 0 else (mp.mpf(1), mp.mpf(0))
    cth, sth = (ABz / nab, rho / nab) if nab > 0 else (mp.mpf(1), mp.mpf(0))
    env = {"sth": sth, "cth": cth, "sphi": sphi, "cphi": cphi, "nab": nab}
    v = {n: eval(d, {}, env) for n, d in FRAME_DEFS.items()}
    for l in set(ls):
        for (kind, i, j), poly in rotation_entries(l).items():
            c, s = (cth, sth) if kind == "ry" else (cphi, sphi)
            v[f"{kind}{l}_{i}_{j}"] = sum(k * c**pc * s**ps for (pc, ps), k in poly.items())
    return v

def check_kernel(vLA, vLB, nprim=3, seed=0):
    """
    max relative error (50-digit arithmetic, about 1e-45 if exact) of the fused body (summed over the
    primitives) and of the tiled bodies (coords of primitive 0, accumulation, finish) against the OS
    recurrence, for random physically consistent inputs (P_p - A = -t_p AB, P - G_p = P - G_0 + PA_p - PA_0)
    """
    import mpmath as mp
    import random
    mp.mp.dps = 50
    vLA, vLB = tuple(vLA), tuple(vLB)
    rng = random.Random(seed + 100 * sum(vLA) + sum(vLB))
    AB = [mp.mpf(rng.uniform(-2, 2)) for _ in range(3)]
    fv = frame_values(AB, list(vLA) + list(vLB))
    D = max(vLA) + max(vLB)
    bl = blocks(vLA, vLB)
    ratios = [mp.mpf(rng.uniform(0.2, 2.0)) for _ in bl[:-1]] + [mp.mpf(1)]
    PG0 = [mp.mpf(rng.uniform(-2, 2)) for _ in range(3)]
    prims, PA0 = [], None
    for _ in range(nprim):
        t = mp.mpf(rng.uniform(0.05, 0.95))
        PA = [-t * AB[i] for i in range(3)]
        PA0 = PA0 or PA
        prims.append(([mp.mpf(rng.uniform(-1, 1)) for _ in range(D + 1)], mp.mpf(rng.uniform(0.05, 1.0)), PA,
                      [PG0[i] + PA[i] - PA0[i] for i in range(3)]))
    def values(p):
        sb, tpi, PA, PGv = p
        v = {f"scaled_boys_{n}[g]": x for n, x in enumerate(sb)}
        v.update({"tpi": tpi, "htpi": tpi / 2})
        v.update({f"tpi_{c}": c * tpi for c in range(2, 2 * D + 2)})
        v.update({f"PG{c}[g]": PGv[i] for i, c in enumerate("xyz")})
        pa = fv["zy_n0"] * PA[0] + fv["zy_n1"] * PA[1] + fv["zy_n2"] * PA[2]
        pa0 = fv["zy_n0"] * PA0[0] + fv["zy_n1"] * PA0[1] + fv["zy_n2"] * PA0[2]
        v.update({"zy_pa": pa, "zy_dpa": pa - pa0})
        v.update(fv)
        return v
    # reference: sum over the primitives of OS, times the block ratios, in kernel order
    out_ratio = assemble(vLA, vLB, {b: {k: ratios[b] for k in [(a, c) for a in cart_list(la) for c in cart_list(lb)]}
                                    for b, la, lb, _ in bl})
    ref = None
    for sb, tpi, PA, PGv in prims:
        PB = [PA[i] + AB[i] for i in range(3)]
        r = assemble(vLA, vLB, {b: os_reference(la, lb, sb, tpi, PA, PB, PGv) for b, la, lb, _ in bl})
        ref = r if ref is None else [x + y for x, y in zip(ref, r)]
    ref = [x * w for x, w in zip(ref, out_ratio)]
    scale = max(abs(x) for x in ref)
    fb = fused_body(vLA, vLB)
    got = None
    for p in prims:
        g = evaluate(fb.assignments, fb.outputs, values(p))
        got = g if got is None else [x + y for x, y in zip(got, g)]
    errs = [max(abs(g * w - r) for g, w, r in zip(got, out_ratio, ref)) / scale]
    tb = tiled_bodies(vLA, vLB)
    v0 = values(prims[0])
    co = {FCOORD[i].name: x for i, x in enumerate(evaluate([], tb['coords'].outputs, v0))}
    acc = None
    for p in prims:
        a = evaluate(tb['prim'].assignments, tb['prim'].outputs, {**values(p), **co})
        acc = a if acc is None else [x + y for x, y in zip(acc, a)]
    vals = {**v0, **co, **{f"base_integral_{k}[g]": x * ratios[-1 if r is None else r] for k, (x, r) in enumerate(zip(acc, tb['ratio']))}}
    got = evaluate(tb['fin'].assignments, tb['fin'].outputs, vals)
    errs.append(max(abs(g - r) for g, r in zip(got, ref)) / scale)
    return max(errs)

def _pairs(lmax):
    pairs = [((a,), (L - a,)) for L in range(lmax + 1) for a in range(L, -1, -1)]
    pairs += [((0, 1), (0, 1)), ((0, 1, 2), (1,)), ((1,), (0, 1, 2)), ((0, 1, 2), (0, 1)), ((0, 1, 2), (0, 1, 2)),
              ((1,), (0, 0)), ((0, 1), (0, 0)), ((2,), (0, 0)), ((4,), (0, 0)), ((0, 0), (0, 0))]
    return pairs

if __name__ == "__main__":
    import argparse
    import time
    ap = argparse.ArgumentParser(description="exact checks of the frame-rotation kernels")
    ap.add_argument("--check", action="store_true", help="fused and tiled bodies of every pair against OS (50 digits)")
    ap.add_argument("--lmax", type=int, default=8, help="LA + LB <= lmax, both orders (default 8)")
    a = ap.parse_args()
    if a.check:
        worst, t0 = 0.0, time.time()
        for vLA, vLB in _pairs(a.lmax):
            e = check_kernel(vLA, vLB)
            worst = max(worst, e)
            print(f"{''.join(SHELLS[x] for x in vLA)}|{''.join(SHELLS[x] for x in vLB):8s} {float(e):.0e}", flush=True)
        print(f"worst relative error (50 digits): {float(worst):.1e}  ({time.time() - t0:.0f} s)")
        raise SystemExit(0 if worst < 1e-35 else 1)
