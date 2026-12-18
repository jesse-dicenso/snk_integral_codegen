#
#   For unrolling the basic recurrence relations
#

from functools import lru_cache

from sympy import Symbol, symbols, S

#######################################################################################################
#                                                                                                     #
#   Vertical Recurrence Relation (VRR):                                                               #
#                                                                                                     #
#   [(i+1)jklmn]^[N] = (PA)_x*[ijklmn]^[N]   + (1/2p)*(i*[(i-1)jklmn]^[N]   + j*[i(j-1)klmn]^[N]  )   #
#                    - (PG)_x*[ijklmn]^[N+1] + (1/2p)*(i*[(i-1)jklmn]^[N+1] + j*[i(j-1)klmn]^[N+1])   #
#                                                                                                     #
#   Begin : [000000]^[N]                                                                              #
#   Target: [(lax)(lbx)(lay)(lby)(laz)(lbz)]^[0]                                                      #
#   Note: for same-center integrals A = B, (PA) = 0 and the first term in the VRR vanishes.           #
#                                                                                                     #
#######################################################################################################

_TPI = Symbol('tpi')                            # 1 / (2p) where p = a + b is the combined Gaussian exponent
_PGS = symbols('PGx[g] PGy[g] PGz[g]')          # (Pi - Gi); P is the combined Gaussian center, G a grid point

def _dec_at(t, q):
    return t[:q] + (t[q] - 1,) + t[q+1:]

@lru_cache(maxsize=None)
def _vrr(idx, N, P):
    """
    fully unrolled [idx]^[N], idx = (lax, lbx, lay, lby, laz, lbz); P = (PAx, PBx, PAy, PBy, PAz, PBz)
    (zeros for same center). Decrements the first nonzero index in that order.
    """
    if min(idx) < 0:
        return 0
    if max(idx) == 0:
        return Symbol(f"scaled_boys_{N}[g]")
    p = next(q for q in range(6) if idx[q] > 0)
    d, o = p // 2, p ^ 1                        # axis; position of the partner shell's index on it
    i1 = _dec_at(idx, p)
    i2, i3 = _dec_at(i1, p), _dec_at(i1, o)
    return P[p]*_vrr(i1, N, P) - _PGS[d]*_vrr(i1, N+1, P) + _TPI*(
        (idx[p]-1)*(_vrr(i2, N, P) - _vrr(i2, N+1, P)) + idx[o]*(_vrr(i3, N, P) - _vrr(i3, N+1, P)))

def do_VRR(lax,lay,laz,lbx,lby,lbz,same_center):
    P = (0,)*6 if same_center else symbols('PAx PBx PAy PBy PAz PBz')
    return _vrr((lax,lbx,lay,lby,laz,lbz), 0, P)

def vrr_targets_multishell(vLA, vLB):
    """(lax,lay,laz,lbx,lby,lbz) of every integral of a (multi)shell pair, in output order"""
    targets = []
    for LA in vLA:
        for lax in range(LA,-1,-1):
            for lay in range(LA-lax,-1,-1):
                laz = LA-lax-lay
                for LB in vLB:
                    for lbx in range(LB,-1,-1):
                        for lby in range(LB-lbx,-1,-1):
                            targets.append((lax,lay,laz,lbx,lby,LB-lbx-lby))
    return targets

def vrr_target_blocks(vLA, vLB):
    """block index iLA*len(vLB) + iLB of every integral, in vrr_targets_multishell order (by position, so that
    a multishell with a repeated L, e.g. SS = (0, 0), keeps its blocks apart)"""
    blocks = []
    for iLA, LA in enumerate(vLA):
        for _ in range((LA+1)*(LA+2)//2):
            for iLB, LB in enumerate(vLB):
                blocks += [iLA*len(vLB) + iLB] * ((LB+1)*(LB+2)//2)
    return blocks

def do_VRR_multishell(vLA,vLB,same_center,verbose=False):
    targets = vrr_targets_multishell(vLA, vLB)
    if verbose:
        print(f"Evaluating VRR ({len(targets)} final integrals).")
    vrr_exprs = []
    for ic, (lax,lay,laz,lbx,lby,lbz) in enumerate(targets, 1):
        vrr_exprs.append(do_VRR(lax,lay,laz,lbx,lby,lbz,same_center))
        if verbose:
            print(f"{ic}/{len(targets)} : Evaluated [{lax},{lay},{laz}|{lbx},{lby},{lbz}]")
    return vrr_exprs

#######################################################################################################
#                                                                                                     #
#   VRR as an explicit recurrence DAG                                                                 #
#                                                                                                     #
#   Same recurrence as VRR above, but every distinct [ijklmn]^[N] is computed exactly once and        #
#   assigned to its own temporary (v0, v1, ...), instead of fully unrolling each target integral      #
#   into one large expression tree.  Because the shared intermediates are explicit, CSE run on top    #
#   only has to find the remaining small redundancies (e.g. PGx*[...]^[N+1] used by several parents). #
#                                                                                                     #
#   The order in which indices are decremented changes how many intermediates the DAG has. Taking     #
#   all indices of the smaller shell first (so the larger shell is built underneath it) is what       #
#   matters most. Within a shell, the axis is chosen per intermediate so that as many of the tpi      #
#   terms as possible vanish (decrementing an axis whose index is 1 drops the (i-1) term); this       #
#   saves 25-45% of the operations at high L compared with a fixed x, y, z order.                     #
#                                                                                                     #
#   For same-center integrals (PA = PB = 0) the fully unrolled + CSE form is usually cheaper;         #
#   codegen (method='auto') builds both and keeps the cheaper one.                                    #
#                                                                                                     #
#######################################################################################################

def tpi_times(c):
    return Symbol('tpi') if c == 1 else Symbol(f'tpi_{c}')   # tpi_c = c*tpi, set per primitive

def choose_axis(x, y):
    """
    Axis to decrement in shell x (y: the partner shell's indices). Fewest tpi terms first: the
    (x_d - 1) term vanishes when x_d == 1 and the partner term when y_d == 0; then the smallest x_d.
    """
    return min((i for i in range(3) if x[i] > 0), key=lambda i: ((x[i] > 1) + (y[i] > 0), x[i], i))

def _dec(t, d):
    t = list(t); t[d] -= 1; return tuple(t)

def _inc(t, d):
    t = list(t); t[d] += 1; return tuple(t)

class _Dag:
    """ordered assignments (Symbol, expr), one temporary per distinct intermediate"""
    def __init__(self, prefix="v"):
        self.assignments, self.memo, self.prefix = [], {}, prefix
    def get(self, key):
        return self.memo.get(key)
    def add(self, key, expr):
        if expr.is_Symbol or expr.is_Number:        # nothing to compute: alias
            self.memo[key] = expr
            return expr
        sym = Symbol(f"{self.prefix}{len(self.assignments)}")
        self.assignments.append((sym, expr))
        self.memo[key] = sym
        return sym

def _vrr_symbols(same_center):
    if same_center:
        PA, PB = (0,0,0), (0,0,0)
    else:
        PA, PB = symbols('PAx PAy PAz'), symbols('PBx PBy PBz')
    return PA, PB, symbols('PGx[g] PGy[g] PGz[g]')

def _vrr_node_fn(dag, PA, PB, PG, first_B):
    """node(a, b, N) for the two-center OS recurrence, decrementing the smaller shell first"""
    def node(a, b, N):
        if min(a) < 0 or min(b) < 0:
            return S.Zero
        if sum(a) + sum(b) == 0:
            return Symbol(f"scaled_boys_{N}[g]")
        key = (a, b, N)
        hit = dag.get(key)
        if hit is not None:
            return hit
        on_B = (sum(b) > 0) if first_B else (sum(a) == 0)
        x, y = (b, a) if on_B else (a, b)            # x: shell decremented, y: partner shell
        d = choose_axis(x, y)
        P = (PB if on_B else PA)[d]
        sub = (lambda xx, yy, NN: node(yy, xx, NN)) if on_B else (lambda xx, yy, NN: node(xx, yy, NN))
        x1 = _dec(x, d)
        expr = P*sub(x1, y, N) - PG[d]*sub(x1, y, N+1)
        if x1[d] > 0:
            x2 = _dec(x1, d)
            expr += tpi_times(x1[d])*(sub(x2, y, N) - sub(x2, y, N+1))
        if y[d] > 0:
            y2 = _dec(y, d)
            expr += tpi_times(y[d])*(sub(x1, y2, N) - sub(x1, y2, N+1))
        return dag.add(key, expr)
    return node

def build_VRR_dag(targets, same_center, verbose=False):
    """
    targets: list of (lax,lay,laz,lbx,lby,lbz)
    returns (assignments, outputs): assignments is an ordered list of (Symbol, expr) where each
    expr only references earlier assignment symbols / scaled_boys_N[g] / PG*[g] / scalars, and
    outputs[i] is the expression (usually a Symbol) for targets[i].
    """
    PA, PB, PG = _vrr_symbols(same_center)
    LA = max(t[0]+t[1]+t[2] for t in targets)
    LB = max(t[3]+t[4]+t[5] for t in targets)
    dag = _Dag()
    node = _vrr_node_fn(dag, PA, PB, PG, first_B=(LB <= LA))   # smaller shell decremented first
    outputs = [node(tuple(t[:3]), tuple(t[3:6]), 0) for t in targets]
    if verbose:
        print(f"VRR DAG: {len(targets)} targets, {len(dag.assignments)} intermediates.")
    return dag.assignments, outputs

#######################################################################################################
#                                                                                                     #
#   Head-Gordon-Pople per primitive (method 'hgp')                                                    #
#                                                                                                     #
#   OS recurrence on center A only, up to [e|0]^[0] with |e| <= LA+LB, followed by the HRR (below)    #
#   inside the grid loop to transfer angular momentum onto shell B:                                   #
#       [a|b+1_i] = [a+1_i|b] + (AB)_i [a|b]                                                          #
#   Every HRR intermediate costs a single FMA, so for different-center integrals with LA+LB >= 4     #
#   this usually needs 20-65% fewer operations than the two-center DAG above (codegen 'auto'          #
#   compares both). The results are the same per-primitive integrals, accumulated as before.          #
#   (Transferring the other way, from B to A, is cheaper when LA < LB but less accurate.)             #
#                                                                                                     #
#######################################################################################################

def build_HGP_dag(targets, verbose=False, on_A=True):
    """
    same interface as build_VRR_dag (different-center only). on_A: build the one-center integrals on
    A and transfer to B (default, for any LA, LB), or on B and transfer to A. Building on B (fewer
    operations when LA < LB) was measured up to 35x less accurate on physically consistent inputs (e.g.
    VRR F|H float: 5.5e-6 vs 7.5e-7 relative to the largest integral; the kernels get PA and AB and
    form PB = PA + AB); building on A keeps the accuracy within ~3x of the pure OS recurrence.
    """
    PA, PB, PG = _vrr_symbols(False)
    AB = symbols('ABx ABy ABz')
    zero = (0, 0, 0)
    dag = _Dag()
    vrr = _vrr_node_fn(dag, PA, PB, PG, first_B=on_A)          # only ever called with one shell empty

    def hrr(a, b):
        if min(a) < 0 or min(b) < 0:
            return S.Zero
        if on_A and sum(b) == 0:
            return vrr(a, zero, 0)
        if (not on_A) and sum(a) == 0:
            return vrr(zero, b, 0)
        key = ('hrr', a, b)
        hit = dag.get(key)
        if hit is not None:
            return hit
        if on_A:
            d = choose_axis(b, zero)
            b1 = _dec(b, d)
            expr = hrr(_inc(a, d), b1) + AB[d]*hrr(a, b1)
        else:
            d = choose_axis(a, zero)
            a1 = _dec(a, d)
            expr = hrr(a1, _inc(b, d)) - AB[d]*hrr(a1, b)
        return dag.add(key, expr)

    outputs = [hrr(tuple(t[:3]), tuple(t[3:6])) for t in targets]
    if verbose:
        print(f"HGP DAG: {len(targets)} targets, {len(dag.assignments)} intermediates.")
    return dag.assignments, outputs

################################################################################################
#                                                                                              #
#   Horizontal Recurrence Relation (HRR):                                                      #
#                                                                                              #
#   [i(j+1)klmn] = [(i+1)jklmn] + (AB)_x*[ijklmn] ("left-to-right," ltr)                       #
#   [(i+1)jklmn] = [i(j+1)klmn] - (AB)_x*[ijklmn] ("right-to-left," rtl)                       #
#                                                                                              #
#   Begin : [(lax+lbx)0(lay+lby)0(laz+lbz)0]^[0] (ltr)                                         #
#           [0(lax+lbx)0(lay+lby)0(laz+lbz)]^[0] (rtl)                                         #
#                                                                                              #
#   Target: [(lax)(lbx)(lay)(lby)(laz)(lbz)]^[0]                                               #
#   Note: for same-center integrals A = B, (AB) = 0 and the second term in the HRR vanishes.   #
#                                                                                              #
################################################################################################

def get_hrr_blist(vLA, vLB, same_center):
    """index of every HRR base integral [L|0] (LA >= LB) or [0|L] (LA < LB); same center: L = LA+LB only"""
    hrr_blist = {}
    idx = 0
    for LA in vLA:
        for LB in vLB:
            for L in ([LA+LB] if same_center else range(max(LA,LB), LA+LB+1)):
                for lx in range(L, -1, -1):
                    for ly in range(L-lx, -1, -1):
                        lz = L-lx-ly
                        lqns = (lx,ly,lz,0,0,0,LA,LB) if (LA>=LB) else (0,0,0,lx,ly,lz,LA,LB) # need LA,LB to keep keys unique
                        hrr_blist[lqns] = idx
                        idx += 1
    return hrr_blist

def _hrr_fn(same_center, hrr_blist):
    """
    fully unrolled HRR, (i,j,k,l,m,n) = (lax, lbx, lay, lby, laz, lbz): left-to-right (from B to A, base
    [L|0]) for LA >= LB, else right-to-left (base [0|L]); the first axis with a nonzero index is moved
    """
    AB = symbols('ABx ABy ABz')
    @lru_cache(maxsize=None)
    def hrr(idx, LA, LB):
        if min(idx) < 0:
            return 0
        frm = 1 if LA >= LB else 0              # positions of the shell the HRR moves from: frm, frm+2, frm+4
        if idx[frm] == 0 and idx[frm+2] == 0 and idx[frm+4] == 0:
            key = (idx[0], idx[2], idx[4], 0, 0, 0) if frm == 1 else (0, 0, 0, idx[1], idx[3], idx[5])
            return Symbol(f"base_integral_{hrr_blist[key + (LA, LB)]}[g]")
        d = next(a for a in range(3) if idx[2*a+frm] > 0)
        q = 2*d + frm
        i1 = _dec_at(idx, q)
        moved = i1[:q^1] + (i1[q^1] + 1,) + i1[(q^1)+1:]
        if frm == 1:
            return hrr(moved, LA, LB) + (0 if same_center else AB[d]*hrr(i1, LA, LB))
        return hrr(moved, LA, LB) - (0 if same_center else AB[d]*hrr(i1, LA, LB))
    return hrr

def build_HRR_dag(vLA, vLB, same_center, hrr_blist, verbose=False):
    """
    The final HRR step as a DAG (one temporary per distinct intermediate, axis chosen per
    intermediate), in the same target order as do_HRR_multishell(). Same interface as build_VRR_dag.
    Intermediates are keyed per (LA, LB) pair, since each pair has its own base integrals.
    """
    AB = symbols('ABx ABy ABz')
    zero = (0, 0, 0)
    dag = _Dag(prefix="h")

    def hrr(a, b, LA, LB):
        if min(a) < 0 or min(b) < 0:
            return S.Zero
        ltr = LA >= LB
        if ltr and sum(b) == 0:
            return Symbol(f"base_integral_{hrr_blist[a + zero + (LA, LB)]}[g]")
        if (not ltr) and sum(a) == 0:
            return Symbol(f"base_integral_{hrr_blist[zero + b + (LA, LB)]}[g]")
        key = (a, b, LA, LB)
        hit = dag.get(key)
        if hit is not None:
            return hit
        if ltr:
            d = choose_axis(b, zero)
            b1 = _dec(b, d)
            expr = hrr(_inc(a, d), b1, LA, LB) + (0 if same_center else AB[d]*hrr(a, b1, LA, LB))
        else:
            d = choose_axis(a, zero)
            a1 = _dec(a, d)
            expr = hrr(a1, _inc(b, d), LA, LB) - (0 if same_center else AB[d]*hrr(a1, b, LA, LB))
        return dag.add(key, expr)

    outputs = [hrr(tuple(t[:3]), tuple(t[3:6]), t[0]+t[1]+t[2], t[3]+t[4]+t[5])
               for t in vrr_targets_multishell(vLA, vLB)]
    if verbose:
        print(f"HRR DAG: {len(outputs)} targets, {len(dag.assignments)} intermediates.")
    return dag.assignments, outputs

def do_HRR_multishell(vLA,vLB,same_center,hrr_blist,verbose=False,unroll_base=True):
    """unroll_base=False skips the unrolled VRR expressions for the base integrals (returns None
    for them), for use with build_VRR_dag()."""
    hrr_bi_exprs = None
    if unroll_base:
        if verbose:
            print(f"Evaluating HRR base integrals via VRR ({len(hrr_blist)} base integrals).")
        hrr_bi_exprs = []
        for bic, (lax,lay,laz,lbx,lby,lbz) in enumerate((lqns[:6] for lqns in hrr_blist), 1):
            hrr_bi_exprs.append(do_VRR(lax,lay,laz,lbx,lby,lbz,same_center))
            if verbose:
                print(f"{bic}/{len(hrr_blist)} : Evaluated [{lax},{lay},{laz}|{lbx},{lby},{lbz}]")

    targets = vrr_targets_multishell(vLA, vLB)
    if verbose:
        print(f"Evaluating HRR ({len(targets)} final integrals).")
    hrr = _hrr_fn(same_center, hrr_blist)
    hrr_exprs = []
    for ic, (lax,lay,laz,lbx,lby,lbz) in enumerate(targets, 1):
        hrr_exprs.append(hrr((lax,lbx,lay,lby,laz,lbz), lax+lay+laz, lbx+lby+lbz))
        if verbose:
            print(f"{ic}/{len(targets)} : Evaluated ({lax},{lay},{laz}|{lbx},{lby},{lbz})")
    return hrr_bi_exprs, hrr_exprs


#######################################################################################################
#                                                                                                     #
#   Searched recursion paths (the stored plans of the VRR / HRR kernels, see pathsearch.py)            #
#                                                                                                     #
#   Every intermediate may be built by any applicable recurrence, and m = 0 intermediates may be      #
#   contracted (accumulated over the primitives); only the HRR, which does not depend on the          #
#   exponents, may run after the contraction. Nodes:                                                  #
#       ('p', a, b, m)   per-primitive auxiliary integral [a|b]^(m) (shared by the blocks of a        #
#                        multishell, which share their exponents)                                     #
#       ('q', k, a, b)   contracted integral [a|b] of (LA, LB) block k, after the primitive loop      #
#   Rules (a plan picks one per node in use):                                                         #
#       ('VA', i), ('VB', i)  two-center OS step on A / on B along axis i (as in _vrr_node_fn)         #
#       ('H', i)              HRR A -> B: [a|b] = [a+1_i|b-1_i] + AB_i [a|b-1_i] (any m; also after   #
#                             the contraction)                                                        #
#       ('HB', i)             HRR B -> A: [a|b] = [a-1_i|b+1_i] - AB_i [a-1_i|b] (after the           #
#                             contraction only, as the HRR kernels with LA < LB)                      #
#       ('ACC',)              contracted node = the accumulated per-primitive [a|b]^(0) (times the    #
#                             block's ratio)                                                          #
#   One HRR direction per part keeps the graph acyclic: |b| (A -> B) or |a| (B -> A) never grows.     #
#                                                                                                     #
#######################################################################################################

_RR_PA, _RR_PB, _RR_PG = _vrr_symbols(False)
_RR_AB = symbols('ABx ABy ABz')

def _vrr_children(x, y, i, mk, m):
    """children of a two-center OS step on shell x (partner y) along axis i; mk(x', y', m') -> node"""
    x1 = _dec(x, i)
    ch = [mk(x1, y, m), mk(x1, y, m + 1)]
    if x1[i] > 0:
        ch += [mk(_dec(x1, i), y, m), mk(_dec(x1, i), y, m + 1)]
    if y[i] > 0:
        ch += [mk(x1, _dec(y, i), m), mk(x1, _dec(y, i), m + 1)]
    return ch

def rr_rules(node, post_dir='ab', post_hrr=True):
    """
    candidate rules of a node: [(rule key, [children])], [] for a leaf scaled_boys_m. post_dir:
    HRR direction after the contraction ('ab' or 'ba'); post_hrr=False: contracted nodes only ACC.
    """
    if node[0] == 'p':
        _, a, b, m = node
        if sum(a) + sum(b) == 0:
            return []
        out = [(('VA', i), _vrr_children(a, b, i, lambda x, y, mm: ('p', x, y, mm), m)) for i in range(3) if a[i] > 0]
        out += [(('VB', i), _vrr_children(b, a, i, lambda x, y, mm: ('p', y, x, mm), m)) for i in range(3) if b[i] > 0]
        out += [(('H', i), [('p', _inc(a, i), _dec(b, i), m), ('p', a, _dec(b, i), m)]) for i in range(3) if b[i] > 0]
        return out
    _, k, a, b = node
    out = [(('ACC',), [('p', a, b, 0)])]
    if post_hrr:
        for i in range(3):
            if post_dir == 'ab' and b[i] > 0:
                out.append((('H', i), [('q', k, _inc(a, i), _dec(b, i)), ('q', k, a, _dec(b, i))]))
            if post_dir == 'ba' and a[i] > 0:
                out.append((('HB', i), [('q', k, _dec(a, i), _inc(b, i)), ('q', k, _dec(a, i), b)]))
    return out

def rr_expr(node, key, c):
    """expression of rule `key` for `node`, given the values c of its children (in rr_rules order)"""
    kind = key[0]
    if kind == 'ACC':
        return c[0]
    i = key[1]
    if kind == 'H':
        return c[0] + _RR_AB[i]*c[1]
    if kind == 'HB':
        return c[0] - _RR_AB[i]*c[1]
    _, a, b, m = node
    x, y = (a, b) if kind == 'VA' else (b, a)
    expr = (_RR_PA if kind == 'VA' else _RR_PB)[i]*c[0] - _RR_PG[i]*c[1]
    j = 2
    if x[i] > 1:
        expr += tpi_times(x[i] - 1)*(c[j] - c[j + 1])
        j += 2
    if y[i] > 0:
        expr += tpi_times(y[i])*(c[j] - c[j + 1])
    return expr

def rr_targets(vLA, vLB):
    """contracted target nodes ('q', block, a, b) in vrr_targets_multishell order; block = iLA*len(vLB) + iLB"""
    out = []
    for t, blk in zip(vrr_targets_multishell(vLA, vLB), vrr_target_blocks(vLA, vLB)):
        out.append(('q', blk, tuple(t[:3]), tuple(t[3:6])))
    return out

def build_RR_dag(vLA, vLB, policy, children):
    """
    The kernel of a plan. policy: node -> rule key; children: (node, key) -> child nodes.
    Returns (pre_assignments, acc, post_assignments, outputs):
      pre_assignments  per-primitive DAG (Symbol, expr), in dependency order
      acc              [(value, contracted node)]: the contracted values, accumulated in this order
                       as base_integral_<k>[g] (value: a pre symbol or scaled_boys_m[g])
      post_assignments the HRR part after the contraction (Symbol, expr), on base_integral_<k>[g]
      outputs          expressions of the targets, in vrr_targets_multishell order
    """
    pre, post = _Dag(prefix="r"), _Dag(prefix="t")
    acc = []

    def value(v):
        dag = pre if v[0] == 'p' else post
        if v[0] == 'p' and sum(v[1]) + sum(v[2]) == 0:
            return Symbol(f"scaled_boys_{v[3]}[g]")
        hit = dag.get(v)
        if hit is not None:
            return hit
        key = policy[v]
        if key == ('ACC',):
            acc.append((value(('p', v[2], v[3], 0)), v))
            return dag.add(v, Symbol(f"base_integral_{len(acc) - 1}[g]"))
        return dag.add(v, rr_expr(v, key, [value(c) for c in children[(v, key)]]))

    outputs = [value(t) for t in rr_targets(vLA, vLB)]
    return pre.assignments, acc, post.assignments, outputs
