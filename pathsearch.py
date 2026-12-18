#
#   Searched recursion paths for the VRR and HRR kernels (stored plans in paths/; EXPERIMENTAL, round 4)
#
#   The integrals of a different-center shell pair form an AND/OR graph (recurrences.rr_rules):
#   every intermediate can be built by an OS step on A or on B or by an HRR step, at any auxiliary
#   index m, and m = 0 intermediates can be contracted (accumulated over the primitives). Only the
#   HRR does not depend on the exponents, so after the contraction only HRR steps remain. A plan
#   picks one rule per node; its cost per grid point (model: count_ops of each rule alone) is
#
#       C(nprim) = nprim * (per-primitive ops + ratio multiplies) + (nprim - 1) * accumulators
#                  + post-contraction ops
#
#   VRR kernels contract their final integrals (family 'vrr': one plan serves every nprim); HRR
#   kernels contract any set of intermediates and finish with the HRR (family 'hrr': the plan with
#   the smallest worst-case excess over HRR_NPRIMS). Seeds reproduce today's kernels ('dag', 'hgp':
#   VRR kernels; 'hrrk': HRR kernels); a local search with exact incremental cost (reference counts)
#   and iterated perturbation improves them; an exact ILP (scipy.optimize.milp) checks small kernels.
#   Searched plans are stored in paths/; generation reads them (a pair without a plan keeps the
#   recurrences of codegen.py).
#
#   python pathsearch.py --search [--kernels G:G,SP:SP] [--ilp-lmax 4]   search, store, compare
#   python pathsearch.py --check [--kernels ...]                          exact check of the stored plans
#

import argparse
import json
import os
import random
import time
from collections import defaultdict

from sympy import Symbol

import codegen
import recurrences as R

ZERO = (0, 0, 0)
SHELLS = "SPDFGHIJKLMNO"
CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paths")
MODEL_VERSION = 1
HRR_NPRIMS = (2, 4, 10, 30)

#####################################
#   Graph and costs                 #
#####################################

def block_dirs(vLA, vLB, post_dir='natural'):
    """HRR direction after the contraction per (LA, LB) block: 'natural' = A -> B for LA >= LB, else B -> A"""
    return {iA*len(vLB) + iB: (('ab' if LA >= LB else 'ba') if post_dir == 'natural' else post_dir)
            for iA, LA in enumerate(vLA) for iB, LB in enumerate(vLB)}

def has_ratio(vLA, vLB):
    """blocks whose contributions are scaled by a contraction ratio (all but the last block)"""
    last = len(vLA)*len(vLB) - 1
    return {k: k != last for k in range(last + 1)}

class RuleChildren:
    """children[(node, key)] from the rules, without building the whole graph (for stored plans)"""
    def __init__(self, vLA, vLB, family, post_dir):
        self.dirs, self.post_hrr = block_dirs(vLA, vLB, post_dir), family == 'hrr'

    def rules(self, v):
        return R.rr_rules(v, self.dirs[v[1]] if v[0] == 'q' else 'ab', self.post_hrr)

    def __getitem__(self, vk):
        for k, ch in self.rules(vk[0]):
            if k == vk[1]:
                return ch
        raise KeyError(vk)

_rule_cost_memo = {}

def rule_cost(node, key, children):
    """operations of one rule, per grid point, as codegen.count_ops counts the printed expression"""
    sig = (key[0], len(children))
    if sig not in _rule_cost_memo:
        expr = R.rr_expr(node, key, [Symbol(f"c{j}[g]") for j in range(len(children))])
        _rule_cost_memo[sig] = codegen.count_ops([], [expr])[0]
    return _rule_cost_memo[sig]

class Graph:
    """all nodes reachable from the targets of (vLA, vLB) with every rule of the family"""
    def __init__(self, vLA, vLB, family, post_dir='natural'):
        self.vLA, self.vLB, self.family, self.post_dir = tuple(vLA), tuple(vLB), family, post_dir
        rc = RuleChildren(vLA, vLB, family, post_dir)
        self.has_ratio = has_ratio(vLA, vLB)
        self.targets = R.rr_targets(self.vLA, self.vLB)
        self.rules = {}
        stack = list(self.targets)
        while stack:
            v = stack.pop()
            if v not in self.rules:
                self.rules[v] = rc.rules(v)
                stack.extend(c for _, ch in self.rules[v] for c in ch)
        self.children = {(v, k): ch for v, rs in self.rules.items() for k, ch in rs}
        self.cost = {(v, k): (0 if k == ('ACC',) else rule_cost(v, k, ch)) for (v, k), ch in self.children.items()}
        self.nodes = sorted((v for v, rs in self.rules.items() if rs), key=lambda v: (v[0], v[1], v[2:]))

    def weight(self, v, key, nprim):
        """cost of node v under rule key at nprim primitives"""
        if v[0] == 'p':
            return nprim * self.cost[(v, key)]
        if key == ('ACC',):
            return (nprim - 1) + (nprim if self.has_ratio[v[1]] else 0)
        return self.cost[(v, key)]

#####################################
#   Seeds: today's kernels          #
#####################################

def tree_policy(g, nprim):
    """for every node the rule with the lowest cost of its subtree, ignoring sharing"""
    memo, pol = {}, {}
    def dp(v):
        if v not in memo:
            if not g.rules[v]:
                memo[v] = 0
            else:
                memo[v], pol[v] = min((g.weight(v, k, nprim) + sum(dp(x) for x in ch), k) for k, ch in g.rules[v])
        return memo[v]
    for v in g.nodes:
        dp(v)
    return pol

def seed_policy(g, kind, nprim=1):
    """
    A rule for every non-leaf node as today's kernels choose it: 'dag', 'hgp' (VRR kernel methods)
    or 'hrrk' (HRR kernel). Nodes the seed does not use get the tree_policy rule.
    """
    first_B = max(g.vLB) <= max(g.vLA)
    dirs = block_dirs(g.vLA, g.vLB, g.post_dir)
    pol = {}
    for v in g.nodes:
        if v[0] == 'q':
            _, k, a, b = v
            if kind != 'hrrk' or sum(b if dirs[k] == 'ab' else a) == 0:
                key = ('ACC',)
            else:
                key = ('H', R.choose_axis(b, ZERO)) if dirs[k] == 'ab' else ('HB', R.choose_axis(a, ZERO))
        else:
            _, a, b, m = v
            if kind == 'hgp' and sum(b) > 0:
                key = ('H', R.choose_axis(b, ZERO))
            elif kind in ('hgp', 'hrrk') and sum(b) == 0:
                key = ('VA', R.choose_axis(a, ZERO))
            elif kind == 'hrrk' and sum(a) == 0:
                key = ('VB', R.choose_axis(b, ZERO))
            else:      # the two-center DAG of build_VRR_dag
                on_B = (sum(b) > 0) if first_B else (sum(a) == 0)
                key = ('VB', R.choose_axis(b, a)) if on_B else ('VA', R.choose_axis(a, b))
        pol[v] = key if (v, key) in g.children else g.rules[v][0][0]
    probe = Search(g, nprim, pol)
    fill = tree_policy(g, nprim)
    for v in g.nodes:
        if probe.ref[v] == 0:
            pol[v] = fill[v]
    return pol

#####################################
#   Local search                    #
#####################################

class Search:
    """
    Plan state with reference counts; total is the model cost at nprim. A node that a move newly
    needs takes the rule that is cheapest given the nodes already in use (unused children estimated
    by their cheapest rule); these choices are logged so that a rejected move is undone exactly.
    """
    def __init__(self, g, nprim, policy):
        self.g, self.n = g, nprim
        self.est = {v: min(g.weight(v, k, nprim) for k, _ in rs) for v, rs in g.rules.items() if rs}
        self.load(policy)

    def load(self, policy):
        self.pol, self.ref, self.total, self.log = dict(policy), defaultdict(int), 0, None
        for t in self.g.targets:
            self.total += self._inc(t)

    def _pick(self, v):
        return min(self.g.rules[v], key=lambda kc: self.g.weight(v, kc[0], self.n) +
                   sum(self.est.get(x, 0) for x in kc[1] if self.ref[x] == 0))[0]

    def _inc(self, v):
        self.ref[v] += 1
        if self.ref[v] != 1 or not self.g.rules[v]:
            return 0
        if self.log is not None:            # inside a move: sharing-aware rule choice
            key = self._pick(v)
            if key != self.pol[v]:
                self.log.append((v, self.pol[v]))
                self.pol[v] = key
        key = self.pol[v]
        return self.g.weight(v, key, self.n) + sum(self._inc(c) for c in self.g.children[(v, key)])

    def _dec(self, v):
        self.ref[v] -= 1
        if self.ref[v] != 0 or not self.g.rules[v]:
            return 0
        key = self.pol[v]
        return -self.g.weight(v, key, self.n) + sum(self._dec(c) for c in self.g.children[(v, key)])

    def change(self, v, key):
        """switch the rule of a used node; returns (cost change, undo record)"""
        old = self.pol[v]
        d = self.g.weight(v, key, self.n) - self.g.weight(v, old, self.n)
        self.pol[v], self.log = key, []
        d += sum(self._inc(c) for c in self.g.children[(v, key)])
        rec, self.log = (v, key, old, self.log), None
        d += sum(self._dec(c) for c in self.g.children[(v, old)])
        self.total += d
        return d, rec

    def undo(self, rec):
        v, key, old, log = rec
        d = self.g.weight(v, old, self.n) - self.g.weight(v, key, self.n)
        d += sum(self._inc(c) for c in self.g.children[(v, old)])
        d += sum(self._dec(c) for c in self.g.children[(v, key)])
        for node, p in reversed(log):
            self.pol[node] = p
        self.pol[v] = old
        self.total += d

    def used(self):
        return [v for v in self.g.nodes if self.ref[v] > 0]

    def descend(self):
        """first-improvement local search until no single rule change lowers the cost"""
        improved = True
        while improved:
            improved = False
            for v in self.used():
                if self.ref[v] == 0:
                    continue
                for key, _ in self.g.rules[v]:
                    if key != self.pol[v]:
                        d, rec = self.change(v, key)
                        if d < -1e-9:
                            improved = True
                            break
                        self.undo(rec)

    def iterate(self, rounds=20, kick=8, seed=1):
        """iterated local search: random kicks, descend, keep the best (deterministic)"""
        rng = random.Random(seed)
        self.descend()
        best, best_pol = self.total, dict(self.pol)
        for _ in range(rounds):
            used = self.used()
            for v in rng.sample(used, min(kick, len(used))):
                if self.ref[v] > 0:
                    self.change(v, rng.choice(self.g.rules[v])[0])
            self.descend()
            if self.total < best - 1e-9:
                best, best_pol = self.total, dict(self.pol)
            else:
                self.load(best_pol)
        return best, best_pol

#####################################
#   Exact ILP (small kernels)       #
#####################################

def ilp(g, nprim, time_limit=120):
    """min-cost plan: binary x_v (node used), y_vr (rule chosen); returns (cost, policy, status)"""
    import numpy as np
    from scipy.optimize import milp, LinearConstraint, Bounds
    from scipy.sparse import lil_matrix
    nodes = sorted(g.rules, key=str)
    ix = {v: k for k, v in enumerate(nodes)}
    ys = list(g.children)
    nx, ny = len(nodes), len(ys)
    c = np.zeros(nx + ny)
    nonleaf = [v for v in nodes if g.rules[v]]
    eq = lil_matrix((len(nonleaf), nx + ny))
    row = {v: r for r, v in enumerate(nonleaf)}
    for v in nonleaf:
        eq[row[v], ix[v]] = -1
    ge = lil_matrix((sum(len(ch) for ch in g.children.values()), nx + ny))
    r = 0
    for j, (v, k) in enumerate(ys):
        c[nx + j] = g.weight(v, k, nprim)
        eq[row[v], nx + j] = 1
        for ch in g.children[(v, k)]:
            ge[r, ix[ch]], ge[r, nx + j] = 1, -1
            r += 1
    lo = np.zeros(nx + ny)
    lo[[ix[t] for t in g.targets]] = 1
    res = milp(c, constraints=[LinearConstraint(eq.tocsr(), 0, 0), LinearConstraint(ge.tocsr(), 0, np.inf)],
               integrality=np.ones(nx + ny), bounds=Bounds(lo, np.ones(nx + ny)), options={"time_limit": time_limit})
    if res.x is None:
        return None, None, res.status
    pol = {v: k for j, (v, k) in enumerate(ys) if res.x[nx + j] > 0.5}
    for v in nonleaf:
        pol.setdefault(v, g.rules[v][0][0])
    return res.fun, pol, res.status

#####################################
#   Counts and search               #
#####################################

def real_counts(vLA, vLB, policy, children):
    """operations of the generated expressions (dag_cse + count_ops) and accumulators of a plan"""
    pre_a, acc, post_a, outputs = R.build_RR_dag(vLA, vLB, policy, children)
    ratio = has_ratio(vLA, vLB)
    return {"pre": codegen.count_ops(*codegen.dag_cse(pre_a, [val for val, _ in acc]))[0], "acc": len(acc),
            "ratio": sum(ratio[n[1]] for _, n in acc), "post": codegen.count_ops(*codegen.dag_cse(post_a, outputs))[0]}

def total(c, nprim):
    return nprim * (c["pre"] + c["ratio"]) + (nprim - 1) * c["acc"] + c["post"]

def search(vLA, vLB, family, rounds=20):
    """the searched plan of a family: {'post_dir', 'policy' (used nodes), 'counts', 'seconds'}"""
    t0 = time.time()
    vLA, vLB = tuple(vLA), tuple(vLB)
    if family == 'vrr':
        runs = [('natural', s, 1) for s in ('dag', 'hgp')]
    else:
        dirs = ['natural'] + (['ab'] if any(LA < LB for LA in vLA for LB in vLB) else [])
        runs = [(d, s, n) for d in dirs for s in ('dag', 'hgp', 'hrrk') for n in HRR_NPRIMS]
    graphs, cands = {}, []
    for d, s, n in runs:
        if d not in graphs:
            graphs[d] = Graph(vLA, vLB, family, d)
        g = graphs[d]
        _, pol = Search(g, n, seed_policy(g, s, n)).iterate(rounds)
        used = {v: pol[v] for v in Search(g, n, pol).used()}
        cands.append({"post_dir": d, "policy": used, "counts": real_counts(vLA, vLB, used, g.children)})
    nps = (1,) if family == 'vrr' else HRR_NPRIMS
    best_n = {n: min(total(c["counts"], n) for c in cands) for n in nps}
    best = min(cands, key=lambda c: max((total(c["counts"], n) + 1) / (best_n[n] + 1) for n in nps))
    best["seconds"] = round(time.time() - t0, 1)
    return best

#####################################
#   Stored plans                    #
#####################################

def letters(v):
    return "".join(SHELLS[L] for L in v)

def plan_path(family, vLA, vLB):
    return os.path.join(CACHE_DIR, f"{family.upper()}_{letters(vLA)}_{letters(vLB)}.json")

def _enc(x):
    return [_enc(y) for y in x] if isinstance(x, tuple) else x

def _dec(x):
    return tuple(_dec(y) for y in x) if isinstance(x, list) else x

def save_plan(family, vLA, vLB, plan):
    os.makedirs(CACHE_DIR, exist_ok=True)
    data = {"version": MODEL_VERSION, "family": family, "vLA": list(vLA), "vLB": list(vLB),
            "post_dir": plan["post_dir"], "counts": plan["counts"], "search_seconds": plan["seconds"],
            "policy": [[_enc(v), _enc(k)] for v, k in sorted(plan["policy"].items(), key=str)]}
    with open(plan_path(family, vLA, vLB), "w") as f:
        json.dump(data, f, separators=(",", ":"))
        f.write("\n")

def get_plan(family, vLA, vLB, search_missing=True):
    """
    the stored plan of a kernel; if it is missing (or from another model version), a new search, or
    None with search_missing=False
    """
    path = plan_path(family, vLA, vLB)
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
        if data.get("version") == MODEL_VERSION:
            return {"post_dir": data["post_dir"], "counts": data["counts"], "seconds": data["search_seconds"],
                    "policy": {_dec(v): _dec(k) for v, k in data["policy"]}}
    return search(vLA, vLB, family) if search_missing else None

def plan_dag(family, vLA, vLB, search_missing=False):
    """
    build_RR_dag of the kernel's plan: (pre assignments, acc, post assignments, outputs); None if
    no plan is stored (unless search_missing: then a new search, as --search does)
    """
    vLA, vLB = tuple(vLA), tuple(vLB)
    plan = get_plan(family, vLA, vLB, search_missing)
    if plan is None:
        return None
    return R.build_RR_dag(vLA, vLB, plan["policy"], RuleChildren(vLA, vLB, family, plan["post_dir"]))

#####################################
#   Exact check                     #
#####################################

def check_plan(family, vLA, vLB, trials=2, seed=3):
    """
    Exact rational check of a kernel's plan: the per-primitive DAG for 2 primitives with different
    inputs, contracted with ratios, then the post DAG, against the sum of the per-primitive OS
    references (build_VRR_dag). Two primitives catch exponent-dependent steps after the contraction.
    """
    from sympy import Rational
    rng = random.Random(seed)
    vLA, vLB = tuple(vLA), tuple(vLB)
    targets = R.vrr_targets_multishell(vLA, vLB)
    ref_nodes, ref_out = R.build_VRR_dag(targets, False)
    plan = plan_dag(family, vLA, vLB)
    if plan is None:
        return None
    pre_a, acc, post_a, outputs = plan
    Nmax = max(vLA) + max(vLB)
    rnd = lambda: Rational(rng.randint(-99, 99), rng.randint(1, 99))
    blocks = [t[1] for t in R.rr_targets(vLA, vLB)]
    for _ in range(trials):
        AB = [rnd() for _ in range(3)]
        ratios = {k: (rnd() if r else Rational(1)) for k, r in has_ratio(vLA, vLB).items()}
        accsum, want = [Rational(0)] * len(acc), [Rational(0)] * len(targets)
        for _prim in range(2):
            tpi = Rational(rng.randint(1, 97), rng.randint(1, 97))
            val = {Symbol('tpi'): tpi}
            val.update({Symbol(f"tpi_{c}"): c * tpi for c in range(2, 2 * Nmax + 2)})
            val.update({Symbol(f"scaled_boys_{n}[g]"): rnd() for n in range(Nmax + 1)})
            for c, ab in zip("xyz", AB):
                pa = rnd()
                val.update({Symbol(f"PG{c}[g]"): rnd(), Symbol(f"PA{c}"): pa, Symbol(f"PB{c}"): pa + ab, Symbol(f"AB{c}"): ab})
            for s, e in ref_nodes + pre_a:
                val[s] = e.xreplace(val)
            for i, o in enumerate(ref_out):
                want[i] += ratios[blocks[i]] * o.xreplace(val)
            for j, (v, node) in enumerate(acc):
                accsum[j] += ratios[node[1]] * v.xreplace(val)
        pv = {Symbol(f"base_integral_{j}[g]"): x for j, x in enumerate(accsum)}
        pv.update({Symbol(f"AB{c}"): ab for c, ab in zip("xyz", AB)})
        for s, e in post_a:
            pv[s] = e.xreplace(pv)
        for i, o in enumerate(outputs):
            assert o.xreplace(pv) == want[i], (family, vLA, vLB, i)
    return len(targets)

#####################################
#   Command line                    #
#####################################

def kernel_pairs(lmax, kernels=None):
    if kernels:
        return [tuple(tuple(SHELLS.index(c) for c in s) for s in k.split(":")) for k in kernels.split(",")]
    return [((a,), (b,)) for a in range(lmax + 1) for b in range(lmax + 1 - a)]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--search", action="store_true", help="search and store the plans (paths/)")
    ap.add_argument("--check", action="store_true", help="exact check of the plans")
    ap.add_argument("--lmax", type=int, default=8)
    ap.add_argument("--kernels", default=None, help="e.g. G:G,SP:SP (default: every pair with LA + LB <= lmax)")
    ap.add_argument("--rounds", type=int, default=20)
    ap.add_argument("--ilp-lmax", type=int, default=0, help="with --search: also the ILP optimum for LA + LB <= this")
    args = ap.parse_args()
    for vLA, vLB in kernel_pairs(args.lmax, args.kernels):
        for family in ('vrr', 'hrr'):
            if family == 'hrr' and (max(vLA) == 0 or max(vLB) == 0):
                continue
            name = f"{family.upper()} {letters(vLA)}|{letters(vLB)}"
            line = [f"{name:12}"]
            if args.search:
                plan = search(vLA, vLB, family, args.rounds)
                save_plan(family, vLA, vLB, plan)
                c = plan["counts"]
                line.append(f"plan {c}  search {plan['seconds']} s")
                if max(vLA) + max(vLB) <= args.ilp_lmax:
                    g = Graph(vLA, vLB, family, plan["post_dir"])
                    for n in ((1,) if family == 'vrr' else HRR_NPRIMS):
                        opt, _, st = ilp(g, n, 120)
                        line.append(f"n={n}: model {Search(g, n, plan['policy']).total:.0f} vs ILP {opt}{'' if st == 0 else ' (limit)'}")
            if args.check:
                line.append("no stored plan" if check_plan(family, vLA, vLB) is None else "exact")
            print("  ".join(line), flush=True)

if __name__ == "__main__":
    main()
