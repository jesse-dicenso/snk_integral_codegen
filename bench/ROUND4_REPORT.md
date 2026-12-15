# Round 4 of agentic optimizations: report

> **Experimental.** Everything described here lives on the `experimental/codegen-optimizations`
> branch and may be rewritten, squashed or dropped before anything is merged into `main`. Validate
> the generated kernels in the host code before using them in production.

* **What:** the fourth round of optimizations of the SNK integral code generator made by an AI coding
  agent (Claude Code, model Claude Opus 5.5), at the request of and directed by the repository
  owner: searched recursion paths for the different-center kernels. Every intermediate may be built by
  VRR on A, VRR on B or HRR, and an HRR kernel may contract any set of intermediates; a search picks the
  combination with the fewest operations. Previous rounds: round 3 `ed7cf3a` + `5333338`.
* **Date:** 2026-12-02.
* **Machine:** AMD Ryzen Threadripper 9960X (Zen 5), boost off (4.2 GHz); GCC 15.2.1 and clang 22.1.8.
* **Scope:** the 73 different-center kernels with LA + LB <= 8 (45 VRR, 28 HRR), float and double,
  nprim = 1, 2, 10; VRR S|S (no recurrence) is left out of the results, so 72 are reported.
  Same-center kernels are unchanged (the option does not apply to them).
* **Decisions of the user:** a new method separate from VRR and HRR, gated after the search phase;
  after the gate, the searched paths go into the existing VRR and HRR kernels instead, behind an input
  option, so that the round 3 kernels can still be generated; generation and compile times are tracked;
  finally, the path search is the default, as it never makes a worse choice (by operation count).

Contents: [1. Summary](#1-summary) · [2. The question and prior work](#2-the-question-and-prior-work) ·
[3. The model](#3-the-model) · [4. The search](#4-the-search) · [5. The gate](#5-the-gate) ·
[6. Changes made in round 4](#6-changes-made-in-round-4) · [7. Verification](#7-verification) ·
[8. Benchmark methodology](#8-benchmark-methodology) · [9. Results](#9-results) ·
[10. Generation and compile cost](#10-generation-and-compile-cost) ·
[11. Discussion and next steps](#11-discussion-and-next-steps) ·
[12. Results for every kernel](#12-results-for-every-kernel) ·
[Appendix A](#appendix-a-prompts-and-console-output)

## 1. Summary

* **Path search is the default** (`path_search='auto'` for `generate_vrr` / `generate_hrr`,
  different-center kernels): the plans stored in `paths/` are used wherever they have fewer
  operations. `path_search=False` gives the round 3 kernels byte for byte. The new default kernels are
  exactly the path-search kernels timed below.
* **Speed, round 4 (path search) vs round 3**, geometric mean over the kernels, mean of 5 timings
  of 128,000 grid points (double / float):

  | | nprim = 1 | nprim = 2 | nprim = 10 |
  | --- | --- | --- | --- |
  | GCC, VRR kernels | 1.05 / 1.04 | 1.04 / 1.03 | 1.05 / 1.03 |
  | GCC, HRR kernels | 1.19 / 1.14 | 1.17 / 1.16 | 1.10 / 1.09 |
  | clang, VRR kernels | 1.04 / 1.05 | 1.03 / 1.04 | 1.04 / 1.06 |
  | clang, HRR kernels | 1.18 / 1.17 | 1.16 / 1.18 | 1.14 / 1.15 |

  Largest single gains: GCC 2.49x (HRR_G_G double nprim = 1), clang 2.01x (HRR_G_G double nprim = 1).
* **Round 4 vs the original generator, all 144 kernels** (default settings; geometric mean, double /
  float at nprim = 1, 2, 10): GCC 1.61 / 1.70, 1.93 / 2.05, 3.03 / 2.86; clang 1.65 / 1.71, 1.98 / 2.17, 3.21 / 3.26. Every kernel is listed in section 12.4, with the
  fastest round 4 option per kernel.
* **The HRR step must be ordered for the searched paths to pay off.** The searched HRR step is a DAG
  with many temporaries; in the original statement order some kernels were slower at nprim = 1. It is
  now ordered like the other bodies (section 9.3). Ordering alone (round 3 paths, new option
  `hrr_store_order`, off by default) gives up to about 12% at nprim = 1–2 and almost nothing at
  nprim = 10; the searched paths add 5–15% at every nprim.
* **Operations:** median 3.9% fewer for the VRR kernels, 3.5% (nprim = 2) and
  3.1% (nprim = 10) fewer for the HRR kernels, up to 10%; never more than round 3 (the
  searched path is used only where it is cheaper).
* **No regressions against the original:** kernels significantly slower than the original:
  0 (GCC), 0 (clang). Significantly slower than round 3 (speedup + 2 sd < 0.95):
  1 (GCC), 2 (clang), all VRR kernels (section 9.5).
* **Exact and accurate:** every stored plan is checked exactly in rational arithmetic (two primitives,
  contraction ratios); `regress.py` passes all 1,120 checks with GCC and clang without warnings;
  kernels more than 10x less accurate than the original: 0 (GCC), 0 (clang).
* **Generation and compile cost:** the one-off search for the 85 stored plans took
  62 CPU-minutes (median 3.9 s per plan); with the stored plans, generating the 73 kernels takes
  65 s instead of 48 s; the kernels compile 6–14% faster and are 7–8% smaller (section 10).
* **The gate** (section 5): mixing VRR and HRR freely, with a free choice of what to contract, saves only
  0–4% beyond the best fixed structure; the best plans keep today's two shapes (contract the final
  integrals at nprim = 1, the base integrals at nprim >= 2). Most of the savings come from better
  per-intermediate choices, which is why they went into the existing kernels.

## 2. The question and prior work

The user's question: integral construction is a pathfinding problem in which the final integrals
should be built by a carefully chosen combination of VRR and HRR steps; can this choice be automated
to minimize the number of operations, and eventually the run time?

Until round 3 each different-center kernel used one fixed structure:

* **VRR kernels:** per primitive, the two-center OS recurrence (`dag`) or OS on A followed by the HRR
  inside the primitive loop (`hgp`, Head-Gordon–Pople per primitive), then accumulation of the final
  integrals.
* **HRR kernels:** per primitive the base integrals [e|0] (|e| = LA .. LA+LB) are accumulated; the HRR
  runs once per grid point after the primitive loop (late contraction).

Inside each structure a local rule (`recurrences.choose_axis`) picked the axis of every step.

Prior work on choosing recursion paths (revised on 2026-12-15, after the round: more references and a
more careful statement of what is new). Treating the recurrences as a graph of shared intermediates
and searching it for a cheap path is an established idea, not one of this project:

* **PRISM** (Gill & Pople, IJQC 40, 753 (1991); Johnson, Gill & Pople, CPL 206, 239 (1993), for
  electrostatic potentials, i.e. our integrals): chooses early or late contraction by the degree of
  contraction.
* **Tree-search problem:** Johnson, Gill & Pople, IJQC 40, 809 (1991), and Cisneros, JCC 14, 452
  (1993): exact and approximate solutions for the one-center McMurchie–Davidson recurrence (up to 11%
  fewer FLOPs). Ryu, Kim & Lee, JCC 14, 30 (1993): a systematic tree search for the recurrence over
  Cartesian Gaussians. For the HRR step: Ryu, Lee & Lindh, CPL 185, 562 (1991), and Johnson, Gill &
  Pople, CPL 206, 229 (1993), (m0|n0) to (ab|cd). The full texts of these papers were not read.
* **Liu, Furlani & Kong**, JPCA 120, 10264 (2016), read in full, and parts of their open-source
  generator `cppints` (github.com/murfreesboro/cppints): a search for the recurrence path with the
  fewest intermediates, for ERIs, nuclear attraction and other integrals.
  * *Method:* the choice is made per shell quartet (which shell to reduce). VRR: greedy over the levels
    (L, m), exhaustive within a level. HRR: a separate stage; every fixed direction is tried and the
    best one kept, because the two HRR directions form a cycle. The HRR follows the VRR (HGP), so what
    is contracted follows from that split. Intermediates that nothing needs are then removed (19–33% of
    them for (FF|FF) to (HH|HH)).
  * *Overlap with this generator:* `cppints` has an `ESP` mode with a loop over grid points, i.e. our
    integrals. It reduces the axis with the smallest nonzero index (`determineDirection`, in the code
    but not in the paper); `choose_axis` (round 2) first minimizes the number of tpi terms, then uses
    the same rule. Our DAG also leaves out intermediates that nothing needs.
  * *Different in round 4:* the choice is made per integral, VRR and HRR are chosen together, the
    contracted set is part of the search, and the cost is the operation count at a given nprim. The HRR
    cycle is avoided by allowing only A → B before the contraction and one direction per block after it
    (section 3).
  * Not done: an operation count or timing of the `cppints` `ESP` kernels as a baseline.
* **Palethorpe, Stocks & Barca**, JCTC 20, 10424 (2024), arXiv 2407.21445 (EXESS): the
  generator builds a DAG of the recursive intermediates with tree-search heuristics and orders it by a
  topological sort with a priority queue, for HGP and McMurchie–Davidson ERI kernels on GPUs.
* **Barca & Loos; Barca, Loos & Gill** (JCTC 2016–17): no single path is optimal; early/late choices.
* **Libint**'s compiler builds a DAG in which every integral appears once (`DirectedGraph`) and picks
  the recurrence of each vertex by local rules (`Tactic`), without a global search.
* **Others:** RECURSUM (arXiv 2604.18585) generates code from one Obara–Saika / HRR DAG for ERIs and
  one-electron integrals, including nuclear attraction; FusionRCG (arXiv 2605.10312) orders ERI recurrence
  graphs to limit live values; Asadchev & Valeev (arXiv 2210.03192) use multi-quantal recurrences.

So the recurrence DAG (round 1), the smallest-index axis rule (part of round 2's `choose_axis`), leaving
out unused intermediates and the search for a cheap path are not new. What round 4 combines is a choice
among VRR on A, VRR on B and HRR for every intermediate (at any auxiliary index), the choice of which
intermediates to contract, and an operation count per grid point for 3c1e integrals. We did not find
this combination in the work above, but the search was not exhaustive and not every paper was read in
full (in particular the tree-search papers of 1991–93), so this is not a claim of novelty. The free mix
itself saves only 0–4% beyond the best fixed structure (section 5).

## 3. The model

(`recurrences.py`, section "Searched recursion paths".)

* **Nodes:**
  * `('p', a, b, m)`: the per-primitive auxiliary integral [a|b]^(m) (shared by the blocks of a
    multishell, which share their exponents);
  * `('q', k, a, b)`: the contracted integral [a|b] of (LA, LB) block k, after the primitive loop.
* **Rules** (alternative ways to build a node; a plan picks one per node in use):
  * `('VA', i)` / `('VB', i)`: two-center OS step on A / on B along axis i,
    [a+1_i|b]^(m) = PA_i [a|b]^(m) − PG_i [a|b]^(m+1) + a_i tpi ([a−1_i|b]^(m) − [a−1_i|b]^(m+1)) +
    b_i tpi ([a|b−1_i]^(m) − [a|b−1_i]^(m+1)), and the same on B with PB;
  * `('H', i)`: HRR A → B, [a|b+1_i] = [a+1_i|b] + AB_i [a|b], at any m (it comes from
    (r − B) = (r − A) + (A − B) in the integrand, so it holds for every auxiliary index), before and
    after the contraction;
  * `('HB', i)`: HRR B → A, after the contraction only (as the round 3 HRR kernels with LA < LB);
  * `('ACC',)`: the contracted node is the accumulated per-primitive [a|b]^(0), times the block's
    contraction ratio.
* **Only the HRR may follow the contraction:** PA, PB, PG and tpi depend on the exponents, AB does
  not. So after the contraction only HRR steps remain, which the model enforces by construction.
* **Acyclic:** before the contraction the HRR runs A → B only, so |b| never grows and, for constant
  |b|, only VRR on A applies (|a| decreases); after it one direction per block.
* **Cost of a plan,** per grid point, with the generator's cost conventions (`codegen.count_ops` of
  each rule's expression):

      C(nprim) = nprim · (per-primitive ops + ratio multiplies) + (nprim − 1) · contracted values
                 + post-contraction ops

  The final counts always come from the real pipeline (`dag_cse` + `count_ops` of the whole plan).
* **Two families:**
  * `'vrr'` (VRR kernels): the final integrals are the contracted values; the cost is per primitive,
    so one plan serves every nprim;
  * `'hrr'` (HRR kernels): any set of contracted values, then the HRR; one plan for the nprim range
    the host uses HRR kernels for.

## 4. The search

(`pathsearch.py`; the model it searches is in `recurrences.py`, section 3.)

### 4.1 Overview

```text
for a kernel (vLA, vLB) and a family ('vrr' or 'hrr'):
    build the AND/OR graph from the targets                         Graph
    for each seed (today's kernels) and design nprim:
        plan = seed rules (+ tree-cost rules for unused nodes)      seed_policy, tree_policy
        local search with exact incremental cost                    Search.descend
        20 rounds of random kicks + local search, keep the best     Search.iterate
        count the plan with the generator's pipeline                real_counts (dag_cse + count_ops)
    keep the plan that is best over the family's nprim range        search
store it in paths/<FAMILY>_<A>_<B>.json                             save_plan
```

At generation time `codegen.vrr_kernel_exprs` / `hrr_kernel_exprs` load the stored plan
(`plan_dag`), turn it into expressions (`recurrences.build_RR_dag`) and keep it only where it has fewer
operations than the round 3 paths (section 4.8).

### 4.2 The graph

`Graph(vLA, vLB, family, post_dir)` starts from the targets (`rr_targets`: one contracted node
`('q', block, a, b)` per output, in output order) and follows every rule of every node
(`rr_rules`) until it reaches the leaves `('p', 0, 0, m)` = `scaled_boys_m`. It stores

* `rules[node]`: the candidate rules `(key, children)`;
* `children[(node, key)]`: the children of a rule;
* `cost[(node, key)]`: the operations of the rule's expression, counted by `codegen.count_ops` on the
  expression with symbolic children (memoized by rule kind and number of children: an OS step costs 3,
  6 or 9 operations depending on which terms vanish, an HRR step 2);
* `weight(node, key, nprim)`: the cost at nprim primitives: nprim × cost for per-primitive nodes,
  (nprim − 1) accumulations (+ nprim ratio multiplies for multishell blocks) for a contracted node
  (`ACC`), the cost itself for an HRR step after the contraction.

Sizes: G|G has 6460 non-leaf nodes in the HRR family; building the graph takes a few seconds.

### 4.3 Plan state and exact incremental cost

A plan assigns a rule to every node (`pol`); the nodes **in use** are those reachable from the
targets through the chosen rules. `Search` keeps a reference count per node (the number of chosen
rules of nodes in use that point to it, +1 for a target) and the total cost of the nodes in use:

```text
inc(v):  ref[v] += 1
         if ref[v] became 1 and v is not a leaf:          # v enters the plan
             total += weight(v, pol[v]); inc(c) for every child c of pol[v]
dec(v):  ref[v] -= 1
         if ref[v] became 0 and v is not a leaf:          # v leaves the plan
             total -= weight(v, pol[v]); dec(c) for every child c of pol[v]
```

So the cost of a plan counts every node once, however many parents share it, which is what makes
the problem a search over a DAG rather than a tree.

### 4.4 Moves, sharing-aware choices and exact undo

A move switches the rule of one node in use, `change(v, new)`:

```text
delta = weight(v, new) − weight(v, old); pol[v] = new
for c in children(v, new): delta += inc(c)      # nodes that enter take the rule that is cheapest
                                                # given the nodes already in use (logged)
for c in children(v, old): delta += dec(c)      # nodes no longer needed leave, recursively
```

A node that a move newly brings into the plan does not keep a fixed rule: it takes the rule with the
lowest `weight + Σ (cheapest rule of each child not yet in use)`, i.e. the rule that best reuses what
is already computed. These choices are logged, and `undo` restores reference counts, rules and cost
exactly (checked with 3,000 random moves and undos against a fresh recount). This sharing-aware choice
improved the savings found for the large kernels compared with a fixed rule for new nodes (G|G at
nprim = 1: 5.1% → 7.1% fewer operations; G|F: 2.9–3.8% → 4.2–4.5%).

### 4.5 Local search and iterated perturbation

```text
descend():  repeat until no move improves:
                for every node v in use, for every other rule r of v:
                    if change(v, r) lowers the cost: keep it, go to the next node
                    else: undo
iterate():  descend(); best = plan
            20 rounds: change 8 random nodes in use to random rules (kick), descend(),
                       keep the plan if it beats best, else return to best
```

The random generator has a fixed seed, so the search is deterministic.

### 4.6 Seeds

`seed_policy(g, kind, nprim)` expresses today's kernels as plans: `'dag'` (two-center OS, smaller
shell first, `choose_axis` per node), `'hgp'` (OS on A, HRR inside the primitive loop) and `'hrrk'`
(the HRR kernel: base integrals [e|0] by OS on A, HRR after the contraction; for LA < LB blocks [0|e] by
OS on B and HRR B → A). Nodes the seed does not use get `tree_policy`'s rule: the cheapest rule if
sharing is ignored (bottom-up). The seeds reproduce today's operation counts exactly (G|G: `dag`
7217, `hgp` 3437, HRR step 1894); the HRR kernels' base part comes out 0–1% lower with the same rules
(G|G 1542 vs 1555), from the order in which the values reach the common-subexpression elimination.

### 4.7 Families and selection

* `'vrr'` (VRR kernels): only the final integrals are contracted, so the cost is per primitive and
  one plan serves every nprim; searched at nprim = 1 from the `dag` and `hgp` seeds.
* `'hrr'` (HRR kernels): any contracted set, then the HRR after the contraction (A → B for LA >= LB
  blocks, B → A otherwise; for kernels with LA < LB also A → B everywhere). Searched from all three
  seeds at nprim = 2, 4, 10 and 30; the plan kept is the one with the smallest worst-case excess over
  the best plan at each of these nprim.
* The candidates are compared by the real pipeline's counts (`dag_cse` + `count_ops`, accumulation
  included), not by the model costs.

### 4.8 In the generator: never a worse choice

* `vrr_kernel_exprs`: the stored plan is one more candidate next to `dag` and `hgp`; `cheapest()`
  keeps the one with the fewest operations (ties keep the round 3 candidate).
* `hrr_kernel_exprs`: the plan (and, when it contracts exactly round 3's base integrals, its base part
  with round 3's unrolled HRR step) replaces round 3's kernel only if it is cheaper at every nprim of
  2, 4, 10, 30, and, for untiled kernels, has at most as many contracted values as the host's
  `base_integrals` buffer holds.
* With path search, the HRR step is ordered like the other bodies (section 9.3).
* `path_search='auto'` (default) uses only stored plans: kernels without a plan (LA + LB > 8, other
  multishells) keep the round 3 paths, so generation never starts a search. `True` searches a missing
  plan during generation; `False` gives the round 3 kernels byte for byte.

### 4.9 Exact ILP

For checking: binary variables x_v (node in use) and y_vr (rule r chosen for v), minimize
Σ weight · y subject to x_t = 1 for the targets, Σ_r y_vr = x_v for every non-leaf node, and
x_c >= y_vr for every child c of rule r. Solved with `scipy.optimize.milp` (HiGHS); practical up to
about LA + LB = 4 (section 5).

### 4.10 Stored plans and exact check

`paths/<FAMILY>_<A>_<B>.json` holds the rule of every node in use, the HRR direction, the counts, the
search time and a model version (a plan from another version is ignored). `check_plan` evaluates a
plan for two primitives with different random rational inputs, contracts with random ratios, runs the
part after the contraction and compares with the sum of the per-primitive OS references
(`build_VRR_dag`) exactly; two primitives catch any exponent-dependent step after the contraction.

### 4.11 Worked example: D|P

* **VRR kernel** (136 operations per primitive, round 3: 142 with `hgp`): the three "diagonal" integrals
  [x²|x], [y²|y], [z²|z] are built by OS on B from [x²|0]^(0,1) and [x|0]^(0,1) (one step each); the
  other 15 by HRR from [d|0] and [f|0]. Building [x³|0], [y³|0], [z³|0] is then unnecessary (7 of the
  10 f-type base integrals are computed), and one HRR [x³|0] + AB_x [x²|0] per diagonal integral is
  replaced by a cheaper OS step.
* **HRR kernel** (106 per primitive + 30 after the contraction; round 3: 106 + 36, 16 contracted values
  in both): the same idea after the contraction. The plan contracts the 6 d-type and 7 f-type base
  integrals plus the 3 diagonal values [x²|x], [y²|y], [z²|z] (built per primitive by OS on B), and the
  HRR step then needs 15 steps instead of 18.

## 5. The gate

The first phase built the model and the search without generating code, and searched freely: one
plan per nprim, any structure (the planned new kernel kind). Against today's best kernel (the better
of the VRR and HRR kernels at each nprim), fewer operations:

| | nprim 1 | nprim 2 | nprim 10 |
| --- | --- | --- | --- |
| median, all 44 kernels | 4.2% | 3.8% | 3.2% |
| median, LA+LB >= 6 | 4.2% | 4.5% | 4.4% |
| best | 10.1% | 9.9% | 9.8% |
| worst (negative: more operations) | -1.4% | -0.1% | +0.0% |

Exact (ILP) optimum vs search for the small kernels (model costs; "search" is the plan's count in
the generator's pipeline):

| kernel | nprim | today, VRR kernel | today, HRR kernel | search | vs today's best | search (model) | exact optimum (model) | solver |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P\|S | 1 | 9 | - | 9 | 1.000 | 9 | 9 | optimal |
| P\|S | 2 | 21 | - | 21 | 1.000 | 21 | 21 | optimal |
| P\|S | 10 | 117 | - | 117 | 1.000 | 117 | 117 | optimal |
| S\|P | 1 | 9 | - | 9 | 1.000 | 9 | 9 | optimal |
| S\|P | 2 | 21 | - | 21 | 1.000 | 21 | 21 | optimal |
| S\|P | 10 | 117 | - | 117 | 1.000 | 117 | 117 | optimal |
| D\|S | 1 | 41 | - | 41 | 1.000 | 45 | 45 | optimal |
| D\|S | 2 | 88 | - | 88 | 1.000 | 96 | 96 | optimal |
| D\|S | 10 | 464 | - | 464 | 1.000 | 504 | 504 | optimal |
| P\|P | 1 | 50 | 59 | 50 | 1.000 | 54 | 54 | optimal |
| P\|P | 2 | 109 | 109 | 103 | 0.945 | 111 | 111 | optimal |
| P\|P | 10 | 581 | 509 | 503 | 0.988 | 543 | 543 | optimal |
| S\|D | 1 | 41 | - | 41 | 1.000 | 45 | 45 | optimal |
| S\|D | 2 | 88 | - | 88 | 1.000 | 96 | 96 | optimal |
| S\|D | 10 | 464 | - | 464 | 1.000 | 504 | 504 | optimal |
| D\|P | 1 | 142 | 142 | 136 | 0.958 | 144 | 144 | optimal |
| D\|P | 2 | 302 | 264 | 258 | 0.977 | 274 | 274 | optimal |
| D\|P | 10 | 1582 | 1240 | 1234 | 0.995 | 1314 | 1314 | optimal |
| F\|S | 1 | 100 | - | 100 | 1.000 | 108 | 108 | optimal |
| F\|S | 2 | 210 | - | 210 | 1.000 | 226 | 226 | optimal |
| F\|S | 10 | 1090 | - | 1090 | 1.000 | 1170 | 1170 | optimal |
| P\|D | 1 | 145 | 149 | 142 | 0.979 | 144 | 144 | optimal |
| P\|D | 2 | 308 | 271 | 265 | 0.978 | 274 | 274 | optimal |
| P\|D | 10 | 1612 | 1247 | 1241 | 0.995 | 1314 | 1314 | optimal |
| S\|F | 1 | 100 | - | 100 | 1.000 | 108 | 108 | optimal |
| S\|F | 2 | 210 | - | 210 | 1.000 | 226 | 226 | optimal |
| S\|F | 10 | 1090 | - | 1090 | 1.000 | 1170 | 1170 | optimal |
| D\|D | 1 | 379 | 381 | 356 | 0.939 | 371 | 369 | time limit |
| D\|D | 2 | 794 | 635 | 607 | 0.956 | 637 | 637 | optimal |
| D\|D | 10 | 4114 | 2667 | 2583 | 0.969 | 2733 | 2733 | optimal |
| F\|P | 1 | 275 | 276 | 264 | 0.960 | 279 | 279 | optimal |
| F\|P | 2 | 580 | 517 | 499 | 0.965 | 529 | 529 | optimal |
| F\|P | 10 | 3020 | 2445 | 2379 | 0.973 | 2529 | 2529 | optimal |
| G\|S | 1 | 203 | - | 192 | 0.946 | 207 | 207 | optimal |
| G\|S | 2 | 421 | - | 399 | 0.948 | 429 | 429 | optimal |
| G\|S | 10 | 2165 | - | 2055 | 0.949 | 2205 | 2205 | optimal |
| P\|F | 1 | 303 | 288 | 276 | 0.958 | 279 | 279 | time limit |
| P\|F | 2 | 636 | 529 | 511 | 0.966 | 529 | 529 | time limit |
| P\|F | 10 | 3300 | 2457 | 2391 | 0.973 | 2529 | 2529 | time limit |
| S\|G | 1 | 203 | - | 192 | 0.946 | 207 | 207 | optimal |
| S\|G | 2 | 421 | - | 399 | 0.948 | 429 | 429 | optimal |
| S\|G | 10 | 2165 | - | 2055 | 0.949 | 2205 | 2205 | time limit |

The solver proved optimality in 37 of these 42 cases and stopped at its 3-minute limit in 5. The search
matched the solver in 41: in all 37 proven cases and in 4 of the 5 others. The exception is D|D at
nprim = 1, 0.5% above the solver's best solution (371 vs 369).

**Freely mixing VRR and HRR adds little.** Solving the joint problem exactly (any rule per node,
any contracted set) against the best fixed structure optimized in the same model gave 0–4% at
nprim = 1 (D|P 4%, D|D 3%, F|D >= 2%) and <= 1% at nprim = 10. Inside today's structures, the per-node
heuristics were 4–9% above the optimum for the larger kernels (HRR step of G|G: 947 vs 867
intermediates; one-center VRR of G|G 1659 vs 1533 operations in the simple model).

**The best plans keep today's two shapes** (G|G):

| plan | contracted values | HRR before / after contraction | VRR steps (A + B) | per primitive / once per point |
| --- | --- | --- | --- | --- |
| today, VRR kernel (`hgp`) | 225 | 947 / 0 | 366 + 0 | 3437 / 0 |
| search, best at nprim = 1 | 236 | 839 / 14 | 329 + 12 | 3164 / 28 |
| today, HRR kernel | 145 | 0 / 947 | 366 + 0 | 1542 / 1894 |
| search, best at nprim >= 2 | 145 | 0 / 862 | 325 + 13 | 1472 / 1724 |

At nprim = 1 nothing is summed, so the 11 extra "contracted" values (intermediates from which 14 final
integrals are formed after the loop) cost nothing in the model; the VRR family now contracts exactly
the final integrals. The nprim >= 2 plan contracts 144 base integrals [e|0] and one [h|p] value.

Since the savings come from better choices inside the two shapes, and the host already chooses VRR or
HRR kernels by nprim (and LA, LB for nprim = 1, 2), the user decided to put the searched paths into
the existing kernels behind an option.

The exploratory search per kernel (operations relative to today's best, < 1 is fewer):

| kernel | nprim 1 | nprim 2 | nprim 10 |
| --- | --- | --- | --- |
| P\|S | 1.000 | 1.000 | 1.000 |
| S\|P | 1.000 | 1.000 | 1.000 |
| D\|S | 1.000 | 1.000 | 1.000 |
| P\|P | 1.000 | 0.945 | 0.988 |
| S\|D | 1.000 | 1.000 | 1.000 |
| D\|P | 0.958 | 0.977 | 0.995 |
| F\|S | 1.000 | 1.000 | 1.000 |
| P\|D | 0.979 | 0.978 | 0.995 |
| S\|F | 1.000 | 1.000 | 1.000 |
| D\|D | 0.939 | 0.956 | 0.969 |
| F\|P | 0.960 | 0.965 | 0.973 |
| G\|S | 0.946 | 0.948 | 0.949 |
| P\|F | 0.958 | 0.966 | 0.973 |
| S\|G | 0.946 | 0.948 | 0.949 |
| D\|F | 1.006 | 0.999 | 0.983 |
| F\|D | 0.953 | 0.964 | 0.971 |
| G\|P | 0.956 | 0.960 | 0.963 |
| H\|S | 0.948 | 0.949 | 0.950 |
| P\|G | 0.957 | 0.961 | 0.963 |
| S\|H | 0.953 | 0.954 | 0.955 |
| D\|G | 1.014 | 1.001 | 0.982 |
| F\|F | 0.959 | 0.969 | 0.978 |
| G\|D | 0.958 | 0.967 | 0.970 |
| H\|P | 0.970 | 0.972 | 0.974 |
| I\|S | 0.953 | 0.955 | 0.955 |
| P\|H | 0.965 | 0.967 | 0.969 |
| S\|I | 0.947 | 0.948 | 0.949 |
| D\|H | 1.008 | 0.990 | 0.970 |
| F\|G | 0.968 | 0.967 | 0.966 |
| G\|F | 0.957 | 0.955 | 0.958 |
| H\|D | 0.960 | 0.952 | 0.952 |
| I\|P | 0.959 | 0.961 | 0.960 |
| J\|S | 0.908 | 0.910 | 0.911 |
| P\|I | 0.971 | 0.973 | 0.974 |
| S\|J | 0.922 | 0.923 | 0.925 |
| D\|I | 1.006 | 0.989 | 0.971 |
| F\|H | 0.968 | 0.965 | 0.962 |
| G\|G | 0.929 | 0.935 | 0.947 |
| H\|F | 0.955 | 0.953 | 0.952 |
| I\|D | 0.958 | 0.951 | 0.949 |
| J\|P | 0.930 | 0.931 | 0.930 |
| K\|S | 0.899 | 0.901 | 0.902 |
| P\|J | 0.943 | 0.943 | 0.943 |
| S\|K | 0.909 | 0.911 | 0.912 |

## 6. Changes made in round 4

* **`recurrences.py`:** the model (`rr_rules`, `rr_expr`, `rr_targets`, `build_RR_dag`); the existing
  recurrences are unchanged.
* **`pathsearch.py`** (new): graph and rule costs, seeds, local search, ILP, plan selection, plan
  storage, exact check (`check_plan`), command line (`--search`, `--check`, `--ilp-lmax`).
* **`paths/`** (new): 85 stored plans (every pair with LA + LB <= 8, both families, and the SP / SPD
  multishell pairs of `regress.py`).
* **`codegen.py`:**
  * options `path_search` (`generate_vrr`, `generate_hrr`; default `'auto'`) and `hrr_store_order`
    (`generate_hrr`);
  * `vrr_kernel_exprs` and `hrr_kernel_exprs`: the expressions a VRR / HRR kernel writes, shared by
    the generator, `pathsearch.py` and `bench/opcount.py`;
  * `vrr_cse_exprs` takes further candidates;
  * with `path_search`, the HRR step is ordered by `store_order`'s rule (section 9.3).
* **Bench tools:** `regress.py` (settings `ng_nopath`, `ng_path`, `ng_path_tile_min`, `ng_path_untiled`;
  16 settings, 1,120 checks per compiler); `sweep.py` (variants `ng_path`, `ng_nopath`, `ng_hrrorder`);
  `opcount.py` (method `path`; `auto` is the generator's default; the generator's own expression
  functions).
* **Docs:** `README.md` (both options), `main.py` (examples `vrr_diff_path_search`,
  `hrr_diff_path_search`, `hrr_store_order`; a wrong comment about the HRR step order fixed),
  `bench/README.md`, this report.
* **Review** (user request, before generation and testing): the exploratory code was trimmed to the
  chosen design (unused options and attributes, a linear rule lookup, a seed that never won, and a
  second copy of today's kernel expressions in the search removed).

## 7. Verification

* **Round 3 reproducible:** with `path_search=False` the generator reproduces round 3 byte for byte:
  2,064 files over 14 option settings (every option `main.py` demonstrates, all kernels with
  LA + LB <= 5 and the SP / SPD multishells, defaults for all 146 kernels).
* **The new defaults are the timed kernels:** all 146 kernels generated with the default settings are
  byte-identical to the kernels timed in this report (different-center kernels: the `ng_path` sources
  of the two runs; same-center kernels: round 3's).
* **Exact check of every stored plan** (`python pathsearch.py --check`): the per-primitive part for two
  primitives with different inputs, contracted with random contraction ratios, then the part after the
  contraction, against the sum of the per-primitive OS references in rational arithmetic. Two
  primitives catch any exponent-dependent step after the contraction; a deliberately corrupted HRR step
  (after the contraction, in a single-shell and a multishell kernel) and a corrupted VRR step were
  caught.
* **Never worse in operations:** for all 73 kernels the path-search kernel has no more operations than
  round 3's (VRR at nprim = 1, HRR at nprim = 2 and 10).
* **Regression:** `regress.py` passes all 1,120 checks (16 settings; the default and three more with
  path search, one with `path_search=False`) with GCC and with clang, no warnings; all generated
  kernels compile with `-Wall -Werror`.
* **Accuracy:** section 9.6.

## 8. Benchmark methodology

As in rounds 2 and 3 (`bench/README.md`): 128,000 grid points per timing in 128-point sub-batches
with distinct inputs, 5 repeats with different code and data layouts, CPU 5, boost off, mean ±
sample standard deviation; accuracy on one batch against a long double reference, on random and
physically consistent inputs. Variants: `orig` (original generator), `ng` (round 3 = path search off;
at the time of the runs the default), `ng_path` (path search on = the new default), and for the HRR
kernels `ng_hrrorder` (round 3 paths, HRR step ordered). `sweep.py` now has `ng_nopath` for round 3,
since `ng` follows the default.

Two runs: the first timed all 73 kernels (`results/zen5/round4/sweep_*.tsv.gz`); after the HRR step
order was changed for path-search kernels (section 9.3), the 28 HRR kernels were timed again
(`sweep_hrr_*`). The VRR kernels did not change in between, so the results below take the VRR kernels
from the first run and the HRR kernels from the second; both runs include `orig` and `ng`.

## 9. Results

### 9.1 Operation counts

Path search on vs off (round 3), the generator's own expressions, accumulation included:

| kernels | nprim | median | best | unchanged | worse |
| --- | --- | --- | --- | --- | --- |
| VRR (44) | 1 | 0.961 | 0.899 | 9 | 0 |
| HRR (28) | 2 | 0.965 | 0.931 | 1 | 0 |
| HRR (28) | 10 | 0.969 | 0.930 | 1 | 0 |

Every kernel is listed in section 12.1.

### 9.2 Speedup over round 3 and over the original

GCC, path search vs round 3 (geometric mean [min .. max]):

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.05 [0.79 .. 1.41] | 1.04 [0.90 .. 1.31] | 1.05 [0.93 .. 1.24] | 1.04 [0.91 .. 1.25] | 1.03 [0.90 .. 1.23] | 1.03 [0.73 .. 1.46] |
| HRR | 1.19 [0.91 .. 2.49] | 1.17 [0.98 .. 1.97] | 1.10 [0.95 .. 1.50] | 1.14 [0.95 .. 1.55] | 1.16 [0.97 .. 1.57] | 1.09 [0.96 .. 1.35] |
| all | 1.10 [0.79 .. 2.49] | 1.09 [0.90 .. 1.97] | 1.07 [0.93 .. 1.50] | 1.08 [0.91 .. 1.55] | 1.08 [0.90 .. 1.57] | 1.06 [0.73 .. 1.46] |

clang, path search vs round 3:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.04 [0.93 .. 1.16] | 1.03 [0.88 .. 1.20] | 1.04 [0.94 .. 1.19] | 1.05 [0.88 .. 1.35] | 1.04 [0.85 .. 1.22] | 1.06 [0.94 .. 1.32] |
| HRR | 1.18 [0.93 .. 2.01] | 1.16 [0.99 .. 1.86] | 1.14 [0.96 .. 1.38] | 1.17 [0.98 .. 1.52] | 1.18 [1.00 .. 1.68] | 1.15 [0.99 .. 1.35] |
| all | 1.09 [0.93 .. 2.01] | 1.08 [0.88 .. 1.86] | 1.08 [0.94 .. 1.38] | 1.10 [0.88 .. 1.52] | 1.09 [0.85 .. 1.68] | 1.10 [0.94 .. 1.35] |

GCC, path search vs original:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.51 [1.02 .. 8.18] | 2.46 [1.05 .. 8.69] | 2.47 [0.95 .. 9.32] | 2.57 [0.97 .. 8.54] | 2.50 [0.99 .. 8.52] | 2.43 [0.92 .. 9.54] |
| HRR | 1.86 [1.11 .. 3.70] | 1.92 [1.10 .. 3.26] | 2.13 [1.13 .. 3.81] | 1.96 [1.09 .. 3.53] | 1.97 [1.12 .. 3.17] | 1.89 [0.93 .. 3.17] |
| all | 2.24 [1.02 .. 8.18] | 2.23 [1.05 .. 8.69] | 2.33 [0.95 .. 9.32] | 2.31 [0.97 .. 8.54] | 2.28 [0.99 .. 8.52] | 2.20 [0.92 .. 9.54] |

clang, path search vs original:

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.34 [0.98 .. 6.46] | 2.22 [1.02 .. 6.21] | 2.29 [0.94 .. 6.83] | 2.43 [1.05 .. 6.66] | 2.31 [1.05 .. 6.21] | 2.39 [0.94 .. 6.83] |
| HRR | 2.02 [1.33 .. 2.86] | 2.22 [1.28 .. 3.17] | 2.48 [1.03 .. 4.16] | 2.07 [1.19 .. 2.70] | 2.26 [1.16 .. 2.90] | 2.37 [0.92 .. 3.89] |
| all | 2.21 [0.98 .. 6.46] | 2.22 [1.02 .. 6.21] | 2.36 [0.94 .. 6.83] | 2.28 [1.05 .. 6.66] | 2.29 [1.05 .. 6.21] | 2.38 [0.92 .. 6.83] |

For reference, round 3 vs original in the same runs: GCC

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.40 | 2.35 | 2.35 | 2.47 | 2.41 | 2.35 |
| HRR | 1.56 | 1.64 | 1.93 | 1.71 | 1.70 | 1.73 |
| all | 2.03 | 2.04 | 2.18 | 2.14 | 2.10 | 2.09 |

clang

| kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.25 | 2.16 | 2.19 | 2.30 | 2.23 | 2.26 |
| HRR | 1.72 | 1.92 | 2.17 | 1.76 | 1.91 | 2.06 |
| all | 2.03 | 2.06 | 2.19 | 2.08 | 2.10 | 2.18 |

### 9.3 The HRR step order

In the first run, the path-search HRR kernels were no faster than round 3 at nprim = 1 and some were
slower (clang HRR G|D double 0.83, I|D double 0.85 in a re-run; GCC HRR I|P float 0.88). Their HRR
step, built per intermediate, keeps more values live (peak live values in the `'end'` order: G|D 58 →
92, I|D 110 → 170, I|P 0 → 83), and the HRR step was always emitted in the original `'end'` order,
unlike the per-primitive bodies, which use the greedy order above 32 live values. Ordering the
path-search HRR step by the same rule fixed this. HRR kernels, speedup over round 3 (geometric mean):

| compiler | HRR kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GCC | path search, HRR step in the original order (first run) | 1.00 | 1.05 | 1.07 | 1.03 | 1.05 | 1.07 |
| GCC | round 3 paths, HRR step ordered (`hrr_store_order='auto'`) | 1.10 | 1.07 | 1.03 | 1.08 | 1.05 | 1.01 |
| GCC | **path search, HRR step ordered (final)** | 1.19 | 1.17 | 1.10 | 1.14 | 1.16 | 1.09 |
| clang | path search, HRR step in the original order (first run) | 0.99 | 1.02 | 1.12 | 1.02 | 1.06 | 1.14 |
| clang | round 3 paths, HRR step ordered (`hrr_store_order='auto'`) | 1.11 | 1.08 | 1.02 | 1.12 | 1.08 | 1.01 |
| clang | **path search, HRR step ordered (final)** | 1.18 | 1.16 | 1.14 | 1.17 | 1.18 | 1.15 |

The ordered step alone (round 3 paths) gives up to about 12% at nprim = 1–2 and almost nothing at
nprim = 10, where the step is a small share of the time; the searched paths add 5–15% at every nprim,
and no path-search HRR kernel is significantly slower than the ordered-step variant.
`hrr_store_order='auto'` makes the ordering available without the path search; it is off by default
so that the default kernels stay as in round 3.

### 9.4 By LA + LB

Path search vs round 3, geometric mean per LA + LB. GCC:

| kernels | config | LA+LB = 1 | LA+LB = 2 | LA+LB = 3 | LA+LB = 4 | LA+LB = 5 | LA+LB = 6 | LA+LB = 7 | LA+LB = 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 0.99 | 1.00 | 1.01 | 1.03 | 1.02 | 1.06 | 1.06 | 1.10 |
| VRR | double n=2 | 0.99 | 1.01 | 1.00 | 1.06 | 1.03 | 1.06 | 1.05 | 1.07 |
| VRR | double n=10 | 1.04 | 1.06 | 1.01 | 1.06 | 1.08 | 1.04 | 1.02 | 1.07 |
| VRR | float n=1 | 0.99 | 0.99 | 1.01 | 1.03 | 1.01 | 1.05 | 1.06 | 1.10 |
| VRR | float n=2 | 0.99 | 0.99 | 1.00 | 1.05 | 1.02 | 1.04 | 1.06 | 1.05 |
| VRR | float n=10 | 1.08 | 1.01 | 0.99 | 1.04 | 1.07 | 1.05 | 1.04 | 1.00 |
| HRR | double n=1 |  | 1.04 | 1.01 | 1.02 | 1.06 | 1.16 | 1.21 | 1.46 |
| HRR | double n=2 |  | 1.01 | 1.00 | 1.04 | 1.05 | 1.13 | 1.19 | 1.42 |
| HRR | double n=10 |  | 1.01 | 1.05 | 0.99 | 1.00 | 1.06 | 1.16 | 1.24 |
| HRR | float n=1 |  | 1.03 | 1.00 | 1.02 | 1.13 | 1.16 | 1.16 | 1.25 |
| HRR | float n=2 |  | 1.02 | 0.99 | 1.00 | 1.09 | 1.13 | 1.21 | 1.35 |
| HRR | float n=10 |  | 0.98 | 1.00 | 0.98 | 1.01 | 1.07 | 1.15 | 1.20 |

clang:

| kernels | config | LA+LB = 1 | LA+LB = 2 | LA+LB = 3 | LA+LB = 4 | LA+LB = 5 | LA+LB = 6 | LA+LB = 7 | LA+LB = 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 0.96 | 0.99 | 1.01 | 1.04 | 1.06 | 1.06 | 1.03 | 1.07 |
| VRR | double n=2 | 1.01 | 1.02 | 1.00 | 1.02 | 1.03 | 1.07 | 1.01 | 1.04 |
| VRR | double n=10 | 1.02 | 1.09 | 0.97 | 1.04 | 1.04 | 1.04 | 1.05 | 1.07 |
| VRR | float n=1 | 0.99 | 1.00 | 1.01 | 1.04 | 1.09 | 1.09 | 1.04 | 1.07 |
| VRR | float n=2 | 1.00 | 1.01 | 1.00 | 1.05 | 1.04 | 1.08 | 1.00 | 1.05 |
| VRR | float n=10 | 1.07 | 1.04 | 1.01 | 1.04 | 1.08 | 1.05 | 1.05 | 1.10 |
| HRR | double n=1 |  | 1.04 | 1.00 | 1.03 | 1.04 | 1.13 | 1.22 | 1.42 |
| HRR | double n=2 |  | 0.99 | 1.00 | 1.03 | 1.06 | 1.13 | 1.21 | 1.33 |
| HRR | double n=10 |  | 1.06 | 1.09 | 1.01 | 1.09 | 1.12 | 1.20 | 1.25 |
| HRR | float n=1 |  | 0.98 | 1.00 | 1.04 | 1.14 | 1.13 | 1.26 | 1.31 |
| HRR | float n=2 |  | 1.02 | 1.00 | 1.02 | 1.12 | 1.14 | 1.28 | 1.34 |
| HRR | float n=10 |  | 1.03 | 1.09 | 1.01 | 1.12 | 1.14 | 1.19 | 1.26 |

### 9.5 Kernels slower than round 3

Significantly slower (speedup + 2 sd < 0.95) in the final data:

| compiler | kernel | precision | nprim | path search vs round 3 | round 3 time (µs) | LA >= LB |
| --- | --- | --- | --- | --- | --- | --- |
| GCC | VRR_D_I | float | 10 | 0.73 ± 0.04 | 30424.2 | no |
| clang | VRR_G_F | float | 2 | 0.85 ± 0.05 | 4075.8 | yes |
| clang | VRR_D_I | float | 2 | 0.88 ± 0.03 | 7366.3 | no |

These are VRR kernels, whose data come from the first run. In a re-run of these kernels (5 repeats,
`recheck_*.tsv.gz`), GCC VRR D|I float nprim = 10 (0.73) and clang VRR G|F float nprim = 2 (0.89)
reproduced; clang VRR D|I float nprim = 2 did not (1.03). VRR D|I has fewer operations with the path
search but more live values (peak 180 → 190); it is an LA < LB order, which the host does not use in
production. VRR G|F is used; its path-search body has 4% fewer operations and about the same number
of live values, and only clang float at nprim = 2 is slower (with GCC it is 1.03–1.14x faster). No
kernel is slower than the original.

### 9.6 Accuracy

Max |error| / max |reference| over all integrals and grid points of one 128-point batch, worst over all
72 kernels and nprim = 1, 2, 10. GCC:

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| original | 4.4e-16 (HRR_G_F) | 1.6e-14 (HRR_F_H) | 4.3e-07 (HRR_F_G) | 8.4e-06 (HRR_F_G) |
| round 3 | 5.9e-16 (HRR_F_G) | 2.2e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 6.7e-06 (HRR_F_H) |
| path search | 4.8e-16 (VRR_F_D) | 2.2e-14 (HRR_F_H) | 2.8e-07 (VRR_H_D) | 7.1e-06 (HRR_F_H) |

clang:

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| original | 1.1e-15 (HRR_F_G) | 1.5e-14 (HRR_F_H) | 3.4e-07 (HRR_P_G) | 8.1e-06 (HRR_F_G) |
| round 3 | 7.4e-16 (VRR_D_D) | 8.7e-15 (HRR_F_G) | 4.7e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |
| path search | 5.2e-16 (HRR_F_G) | 8.7e-15 (HRR_F_G) | 2.5e-07 (HRR_D_F) | 7.2e-06 (HRR_F_G) |

### 9.7 Precision of the timings

Median relative standard deviation over the 5 repeats: 2.8% (GCC), 4.4% (clang);
7.1% / 10.6% of the timings vary by more than 10%, 1.2% / 1.5% by more
than 20%.

## 10. Generation and compile cost

* **Search** (one-off, `python pathsearch.py --search`, 30 processes in parallel): 85 plans in
  62 CPU-minutes; median 3.9 s per plan, longest 867 s (HRR F|H). The HRR plans for LA < LB
  take longest (two HRR directions are searched).
* **Generation** of the 73 different-center kernels (sum of per-kernel times): 48 s with the
  path search off, 65 s with it on and stored plans (1.34x); largest: VRR_G_G: 2.7 s off, 3.4 s on. A
  missing plan is searched during generation, which then takes as long as its search.
* **Compile time and code size** (`-O3 -march=native -ffast-math -fopenmp-simd -Wall -Werror`, sum
  of per-kernel compile times, 6 compiles in parallel):

| compiler | path search | compile time, 73 kernels | slowest kernel | `.text` |
| --- | --- | --- | --- | --- |
| GCC | off | 276 s | 25.4 s | 9391 KiB |
| GCC | on | 238 s | 21.9 s | 8770 KiB |
| clang | off | 58 s | 3.7 s | 7386 KiB |
| clang | on | 55 s | 3.3 s | 6793 KiB |

## 11. Discussion and next steps

* **What the path search buys:** a few percent fewer operations for every kernel with something to
  choose, and a measured speedup of a few percent for the VRR kernels and 9–19% for the HRR kernels
  (with the ordered HRR step, which alone gives up to about 12% at nprim = 1–2). The recursion
  structure itself (which values to contract) was already right in round 3.
* **Operation counts do not decide everything:** fewer operations with more live values can be slower
  (VRR D|I, the HRR step before it was ordered). A run-time-aware search (live values, stores) or
  measured selection among a few plans per kernel would address the remaining cases.
* **Default:** the path search is the default (`path_search='auto'`): it never makes a worse choice by
  operation count, no HRR kernel is slower than round 3, and among the VRR kernels only the cases in
  section 9.5 are; per kernel (geometric mean over the 12 configurations) every LA >= LB order is at
  least as fast as round 3 within noise (D|P 0.998), and the kernels slower on average are LA < LB
  orders (D|I 0.96, P|J 0.98, P|I 0.98). A register-pressure guard (no more live values than round 3)
  was considered and rejected: of the 6 VRR kernels whose searched body has more live values, only D|I
  is slower, and the G|F case has no more live values.

## 12. Results for every kernel

### 12.1 Operation counts

| kernel | per primitive, off | per primitive, on | once per point, off | once per point, on | contracted values off / on | ratio n=1 | n=2 | n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 9 | 9 | 0 | 0 | 3 / 3 | 1.000 | 1.000 | 1.000 |
| VRR_S_P | 9 | 9 | 0 | 0 | 3 / 3 | 1.000 | 1.000 | 1.000 |
| VRR_D_S | 41 | 41 | 0 | 0 | 6 / 6 | 1.000 | 1.000 | 1.000 |
| VRR_P_P | 50 | 50 | 0 | 0 | 9 / 9 | 1.000 | 1.000 | 1.000 |
| VRR_S_D | 41 | 41 | 0 | 0 | 6 / 6 | 1.000 | 1.000 | 1.000 |
| VRR_D_P | 142 | 136 | 0 | 0 | 18 / 18 | 0.958 | 0.960 | 0.962 |
| VRR_F_S | 100 | 100 | 0 | 0 | 10 / 10 | 1.000 | 1.000 | 1.000 |
| VRR_P_D | 145 | 145 | 0 | 0 | 18 / 18 | 1.000 | 1.000 | 1.000 |
| VRR_S_F | 100 | 100 | 0 | 0 | 10 / 10 | 1.000 | 1.000 | 1.000 |
| VRR_D_D | 379 | 354 | 0 | 0 | 36 / 36 | 0.934 | 0.937 | 0.939 |
| VRR_F_P | 275 | 264 | 0 | 0 | 30 / 30 | 0.960 | 0.962 | 0.964 |
| VRR_G_S | 203 | 192 | 0 | 0 | 15 / 15 | 0.946 | 0.948 | 0.949 |
| VRR_P_F | 303 | 303 | 0 | 0 | 30 / 30 | 1.000 | 1.000 | 1.000 |
| VRR_S_G | 203 | 192 | 0 | 0 | 15 / 15 | 0.946 | 0.948 | 0.949 |
| VRR_D_F | 804 | 755 | 0 | 0 | 60 / 60 | 0.939 | 0.941 | 0.943 |
| VRR_F_D | 654 | 624 | 0 | 0 | 60 / 60 | 0.954 | 0.956 | 0.958 |
| VRR_G_P | 474 | 453 | 0 | 0 | 45 / 45 | 0.956 | 0.958 | 0.959 |
| VRR_H_S | 363 | 344 | 0 | 0 | 21 / 21 | 0.948 | 0.949 | 0.950 |
| VRR_P_G | 539 | 534 | 0 | 0 | 45 / 45 | 0.991 | 0.991 | 0.991 |
| VRR_S_H | 363 | 350 | 0 | 0 | 21 / 21 | 0.964 | 0.965 | 0.966 |
| VRR_D_G | 1518 | 1368 | 0 | 0 | 90 / 90 | 0.901 | 0.904 | 0.906 |
| VRR_F_F | 1302 | 1243 | 0 | 0 | 100 / 100 | 0.955 | 0.956 | 0.958 |
| VRR_G_D | 1034 | 998 | 0 | 0 | 90 / 90 | 0.965 | 0.967 | 0.968 |
| VRR_H_P | 757 | 736 | 0 | 0 | 63 / 63 | 0.972 | 0.973 | 0.974 |
| VRR_I_S | 580 | 558 | 0 | 0 | 28 / 28 | 0.962 | 0.963 | 0.964 |
| VRR_P_H | 868 | 848 | 0 | 0 | 63 / 63 | 0.977 | 0.978 | 0.978 |
| VRR_S_I | 580 | 558 | 0 | 0 | 28 / 28 | 0.962 | 0.963 | 0.964 |
| VRR_D_H | 2396 | 2339 | 0 | 0 | 126 / 126 | 0.976 | 0.977 | 0.977 |
| VRR_F_G | 2358 | 2164 | 0 | 0 | 150 / 150 | 0.918 | 0.920 | 0.922 |
| VRR_G_F | 1956 | 1872 | 0 | 0 | 150 / 150 | 0.957 | 0.959 | 0.960 |
| VRR_H_D | 1537 | 1484 | 0 | 0 | 126 / 126 | 0.966 | 0.967 | 0.968 |
| VRR_I_P | 1124 | 1087 | 0 | 0 | 84 / 84 | 0.967 | 0.968 | 0.969 |
| VRR_J_S | 882 | 801 | 0 | 0 | 36 / 36 | 0.908 | 0.910 | 0.911 |
| VRR_P_I | 1316 | 1298 | 0 | 0 | 84 / 84 | 0.986 | 0.987 | 0.987 |
| VRR_S_J | 882 | 813 | 0 | 0 | 36 / 36 | 0.922 | 0.923 | 0.925 |
| VRR_D_I | 3452 | 3353 | 0 | 0 | 168 / 168 | 0.971 | 0.972 | 0.973 |
| VRR_F_H | 3972 | 3580 | 0 | 0 | 210 / 210 | 0.901 | 0.904 | 0.906 |
| VRR_G_G | 3437 | 3186 | 0 | 0 | 225 / 225 | 0.927 | 0.929 | 0.931 |
| VRR_H_F | 2792 | 2663 | 0 | 0 | 210 / 210 | 0.954 | 0.955 | 0.957 |
| VRR_I_D | 2171 | 2077 | 0 | 0 | 168 / 168 | 0.957 | 0.958 | 0.960 |
| VRR_J_P | 1615 | 1502 | 0 | 0 | 108 / 108 | 0.930 | 0.932 | 0.934 |
| VRR_K_S | 1290 | 1160 | 0 | 0 | 45 / 45 | 0.899 | 0.901 | 0.902 |
| VRR_P_J | 1883 | 1868 | 0 | 0 | 108 / 108 | 0.992 | 0.992 | 0.992 |
| VRR_S_K | 1290 | 1214 | 0 | 0 | 45 / 45 | 0.941 | 0.942 | 0.943 |
| HRR_P_P | 41 | 41 | 18 | 12 | 9 / 9 | 0.898 | 0.945 | 0.988 |
| HRR_D_P | 106 | 106 | 36 | 30 | 16 / 16 | 0.958 | 0.977 | 0.995 |
| HRR_P_D | 106 | 106 | 43 | 37 | 16 / 16 | 0.960 | 0.978 | 0.995 |
| HRR_D_D | 223 | 216 | 158 | 144 | 31 / 31 | 0.945 | 0.956 | 0.969 |
| HRR_F_P | 216 | 210 | 60 | 54 | 25 / 25 | 0.957 | 0.965 | 0.973 |
| HRR_P_F | 216 | 210 | 72 | 66 | 25 / 25 | 0.958 | 0.966 | 0.973 |
| HRR_D_F | 399 | 389 | 270 | 289 | 46 / 46 | 1.013 | 0.999 | 0.983 |
| HRR_F_D | 399 | 387 | 258 | 242 | 46 / 46 | 0.957 | 0.964 | 0.971 |
| HRR_G_P | 384 | 369 | 90 | 84 | 36 / 36 | 0.956 | 0.960 | 0.963 |
| HRR_P_G | 384 | 369 | 108 | 102 | 36 / 36 | 0.957 | 0.961 | 0.963 |
| HRR_D_G | 652 | 652 | 400 | 400 | 64 / 64 | 1.000 | 1.000 | 1.000 |
| HRR_F_F | 664 | 650 | 638 | 602 | 74 / 74 | 0.962 | 0.969 | 0.978 |
| HRR_G_D | 652 | 631 | 382 | 370 | 64 / 64 | 0.968 | 0.969 | 0.970 |
| HRR_H_P | 631 | 614 | 126 | 120 | 49 / 49 | 0.970 | 0.972 | 0.974 |
| HRR_P_H | 631 | 610 | 151 | 145 | 49 / 49 | 0.965 | 0.967 | 0.969 |
| HRR_D_H | 1018 | 978 | 555 | 607 | 85 / 85 | 1.008 | 0.990 | 0.970 |
| HRR_F_G | 1039 | 1000 | 1070 | 1041 | 100 / 100 | 0.968 | 0.967 | 0.966 |
| HRR_G_F | 1039 | 993 | 928 | 880 | 100 / 100 | 0.952 | 0.955 | 0.958 |
| HRR_H_D | 1018 | 965 | 530 | 510 | 85 / 85 | 0.953 | 0.952 | 0.952 |
| HRR_I_P | 956 | 915 | 168 | 166 | 64 / 64 | 0.962 | 0.961 | 0.960 |
| HRR_P_I | 956 | 930 | 201 | 195 | 64 / 64 | 0.972 | 0.973 | 0.974 |
| HRR_D_I | 1486 | 1429 | 735 | 805 | 109 / 111 | 1.006 | 0.989 | 0.971 |
| HRR_F_H | 1537 | 1471 | 1470 | 1439 | 130 / 130 | 0.968 | 0.965 | 0.962 |
| HRR_G_G | 1555 | 1472 | 1894 | 1724 | 145 / 145 | 0.927 | 0.935 | 0.947 |
| HRR_H_F | 1537 | 1457 | 1272 | 1220 | 130 / 130 | 0.953 | 0.953 | 0.952 |
| HRR_I_D | 1486 | 1404 | 702 | 680 | 109 / 109 | 0.952 | 0.951 | 0.949 |
| HRR_J_P | 1395 | 1292 | 216 | 210 | 81 / 81 | 0.932 | 0.931 | 0.930 |
| HRR_P_J | 1395 | 1310 | 258 | 252 | 81 / 81 | 0.945 | 0.944 | 0.943 |

### 12.2 Speedup overview

Path search vs round 3, every kernel (mean of 5 repeats):

| kernel | GCC d n=1 | GCC d n=2 | GCC d n=10 | GCC f n=1 | GCC f n=2 | GCC f n=10 | clang d n=1 | clang d n=2 | clang d n=10 | clang f n=1 | clang f n=2 | clang f n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 0.98 | 0.99 | 1.07 | 0.99 | 0.99 | 1.05 | 0.93 | 1.00 | 1.02 | 1.00 | 0.99 | 1.08 |
| VRR_S_P | 0.99 | 0.99 | 1.02 | 0.99 | 0.99 | 1.11 | 1.00 | 1.01 | 1.02 | 0.99 | 1.00 | 1.06 |
| VRR_D_S | 0.99 | 0.99 | 1.00 | 1.00 | 0.99 | 1.02 | 0.99 | 1.03 | 1.07 | 0.99 | 1.00 | 1.07 |
| VRR_P_P | 1.02 | 1.03 | 1.19 | 1.00 | 1.00 | 1.06 | 0.97 | 1.00 | 1.04 | 1.01 | 1.00 | 1.01 |
| VRR_S_D | 1.00 | 1.00 | 0.99 | 0.96 | 0.98 | 0.96 | 1.00 | 1.01 | 1.14 | 1.01 | 1.03 | 1.04 |
| VRR_D_P | 1.02 | 1.02 | 1.01 | 1.01 | 0.99 | 0.98 | 1.00 | 1.00 | 0.96 | 1.00 | 1.00 | 0.99 |
| VRR_F_S | 1.00 | 0.99 | 1.07 | 1.03 | 1.01 | 0.95 | 1.02 | 1.00 | 0.96 | 1.02 | 1.00 | 1.07 |
| VRR_P_D | 1.02 | 1.00 | 0.93 | 1.00 | 0.99 | 1.02 | 1.01 | 1.01 | 0.98 | 1.01 | 1.00 | 0.98 |
| VRR_S_F | 0.99 | 1.00 | 1.02 | 1.00 | 0.99 | 1.01 | 1.00 | 1.00 | 0.97 | 1.01 | 0.99 | 1.00 |
| VRR_D_D | 1.05 | 1.16 | 1.05 | 1.05 | 1.12 | 1.05 | 1.05 | 0.95 | 1.19 | 1.09 | 1.12 | 1.13 |
| VRR_F_P | 1.00 | 1.02 | 0.99 | 1.02 | 1.01 | 0.95 | 1.02 | 1.02 | 1.03 | 1.05 | 1.03 | 1.01 |
| VRR_G_S | 1.08 | 1.06 | 1.08 | 1.05 | 1.05 | 1.06 | 1.07 | 1.04 | 0.96 | 1.02 | 1.03 | 0.99 |
| VRR_P_F | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 | 1.01 | 1.00 | 1.00 | 1.01 | 1.01 | 1.01 | 1.01 |
| VRR_S_G | 1.04 | 1.07 | 1.19 | 1.03 | 1.05 | 1.14 | 1.06 | 1.08 | 1.04 | 1.05 | 1.05 | 1.06 |
| VRR_D_F | 0.99 | 0.98 | 1.05 | 0.91 | 0.98 | 1.03 | 1.06 | 1.07 | 1.15 | 0.98 | 1.01 | 1.15 |
| VRR_F_D | 1.04 | 1.05 | 1.10 | 1.04 | 1.05 | 1.11 | 1.16 | 1.10 | 1.15 | 1.35 | 1.12 | 1.14 |
| VRR_G_P | 1.04 | 1.03 | 1.06 | 1.03 | 1.02 | 1.04 | 1.06 | 1.01 | 1.04 | 1.03 | 1.02 | 1.06 |
| VRR_H_S | 1.07 | 1.06 | 1.11 | 1.06 | 1.07 | 1.29 | 1.08 | 1.01 | 1.06 | 1.06 | 1.01 | 1.04 |
| VRR_P_G | 1.03 | 1.01 | 1.04 | 1.03 | 1.01 | 1.01 | 1.00 | 0.94 | 0.96 | 1.07 | 0.99 | 1.00 |
| VRR_S_H | 0.98 | 1.04 | 1.11 | 1.01 | 1.02 | 1.00 | 1.02 | 1.04 | 0.95 | 1.09 | 1.08 | 1.12 |
| VRR_D_G | 1.13 | 1.14 | 1.09 | 1.06 | 1.10 | 1.09 | 1.14 | 1.20 | 1.06 | 1.05 | 1.03 | 1.09 |
| VRR_F_F | 1.10 | 1.06 | 1.10 | 1.02 | 1.06 | 1.03 | 1.00 | 0.95 | 1.08 | 1.15 | 1.22 | 1.08 |
| VRR_G_D | 1.02 | 1.01 | 1.11 | 1.02 | 0.99 | 1.00 | 1.02 | 1.10 | 1.04 | 1.05 | 1.06 | 1.06 |
| VRR_H_P | 1.00 | 0.98 | 0.99 | 1.03 | 1.00 | 1.02 | 1.04 | 1.07 | 0.99 | 1.10 | 1.02 | 1.01 |
| VRR_I_S | 1.05 | 1.04 | 0.99 | 1.05 | 1.05 | 1.05 | 1.04 | 1.04 | 1.01 | 1.08 | 1.06 | 1.04 |
| VRR_P_H | 1.12 | 1.11 | 1.07 | 1.11 | 1.06 | 1.06 | 1.12 | 1.11 | 1.09 | 1.14 | 1.16 | 1.08 |
| VRR_S_I | 1.04 | 1.05 | 0.95 | 1.05 | 1.04 | 1.10 | 1.05 | 1.05 | 1.00 | 1.07 | 1.05 | 1.00 |
| VRR_D_H | 1.09 | 1.06 | 0.97 | 1.08 | 1.13 | 0.97 | 0.93 | 0.93 | 0.99 | 0.94 | 0.96 | 0.98 |
| VRR_F_G | 1.11 | 1.09 | 1.07 | 1.06 | 1.05 | 1.06 | 0.98 | 0.88 | 1.02 | 1.07 | 0.92 | 1.03 |
| VRR_G_F | 1.10 | 1.03 | 0.99 | 1.14 | 1.11 | 1.02 | 1.06 | 0.98 | 1.06 | 0.96 | 0.85 | 1.03 |
| VRR_H_D | 1.06 | 1.03 | 1.04 | 1.05 | 1.05 | 1.01 | 1.08 | 1.06 | 1.14 | 1.08 | 1.07 | 1.17 |
| VRR_I_P | 0.98 | 1.00 | 1.02 | 0.99 | 0.99 | 1.03 | 1.03 | 1.08 | 1.09 | 1.14 | 1.10 | 1.10 |
| VRR_J_S | 1.10 | 1.10 | 1.02 | 1.09 | 1.08 | 1.22 | 1.10 | 1.10 | 1.09 | 1.09 | 1.10 | 1.07 |
| VRR_P_I | 0.97 | 0.98 | 0.96 | 0.97 | 0.97 | 0.99 | 1.00 | 0.99 | 0.94 | 0.99 | 1.00 | 1.03 |
| VRR_S_J | 1.11 | 1.09 | 1.05 | 1.09 | 1.08 | 1.04 | 1.06 | 1.06 | 1.05 | 1.06 | 1.06 | 1.04 |
| VRR_D_I | 1.00 | 0.99 | 1.21 | 1.05 | 1.00 | 0.73 | 0.93 | 0.92 | 1.01 | 0.88 | 0.88 | 0.94 |
| VRR_F_H | 1.41 | 1.31 | 1.24 | 1.25 | 1.23 | 1.46 | 1.11 | 1.10 | 1.13 | 1.14 | 1.11 | 1.32 |
| VRR_G_G | 1.25 | 1.17 | 1.08 | 1.15 | 1.09 | 1.11 | 1.06 | 1.03 | 1.11 | 1.03 | 1.05 | 1.12 |
| VRR_H_F | 1.13 | 1.06 | 0.96 | 1.14 | 0.90 | 0.88 | 1.10 | 1.09 | 1.15 | 1.09 | 1.10 | 1.22 |
| VRR_I_D | 1.04 | 1.05 | 0.99 | 1.04 | 1.03 | 1.00 | 1.10 | 0.98 | 1.01 | 1.11 | 0.99 | 1.06 |
| VRR_J_P | 1.09 | 1.07 | 1.02 | 1.12 | 1.06 | 1.08 | 1.15 | 1.14 | 1.08 | 1.17 | 1.17 | 1.13 |
| VRR_K_S | 1.15 | 1.12 | 1.09 | 1.11 | 1.14 | 1.08 | 1.15 | 1.14 | 1.07 | 1.15 | 1.14 | 1.10 |
| VRR_P_J | 0.79 | 0.90 | 1.02 | 0.98 | 0.99 | 1.11 | 0.97 | 0.97 | 1.01 | 1.01 | 1.00 | 1.01 |
| VRR_S_K | 1.10 | 1.05 | 1.08 | 1.06 | 1.07 | 0.76 | 1.07 | 1.05 | 1.04 | 1.07 | 1.06 | 1.06 |
| HRR_P_P | 1.04 | 1.01 | 1.01 | 1.03 | 1.02 | 0.98 | 1.04 | 0.99 | 1.06 | 0.98 | 1.02 | 1.03 |
| HRR_D_P | 1.01 | 1.00 | 1.06 | 0.99 | 0.99 | 0.99 | 1.00 | 0.99 | 1.12 | 1.00 | 1.00 | 1.06 |
| HRR_P_D | 1.01 | 1.00 | 1.03 | 1.01 | 0.99 | 1.01 | 1.00 | 1.02 | 1.06 | 1.01 | 1.01 | 1.12 |
| HRR_D_D | 1.13 | 1.14 | 1.01 | 1.12 | 1.06 | 0.99 | 0.97 | 1.00 | 0.96 | 1.05 | 1.01 | 0.99 |
| HRR_F_P | 0.93 | 0.98 | 0.96 | 0.95 | 0.97 | 0.96 | 1.08 | 1.04 | 1.05 | 1.04 | 1.04 | 1.05 |
| HRR_P_F | 1.01 | 1.01 | 1.02 | 0.99 | 0.98 | 0.99 | 1.03 | 1.05 | 1.02 | 1.02 | 1.02 | 0.99 |
| HRR_D_F | 1.13 | 1.12 | 1.02 | 1.25 | 1.17 | 1.04 | 1.10 | 1.11 | 1.15 | 1.21 | 1.19 | 1.18 |
| HRR_F_D | 1.06 | 1.09 | 1.00 | 1.21 | 1.14 | 1.01 | 1.04 | 1.07 | 1.13 | 1.33 | 1.24 | 1.20 |
| HRR_G_P | 1.02 | 1.00 | 0.95 | 1.03 | 1.02 | 0.99 | 1.01 | 1.02 | 1.00 | 0.99 | 1.01 | 1.02 |
| HRR_P_G | 1.04 | 1.01 | 1.02 | 1.06 | 1.05 | 1.01 | 1.03 | 1.06 | 1.07 | 1.03 | 1.06 | 1.09 |
| HRR_D_G | 1.27 | 1.20 | 1.04 | 1.13 | 1.10 | 1.03 | 1.21 | 1.13 | 1.05 | 1.10 | 1.08 | 1.03 |
| HRR_F_F | 1.39 | 1.26 | 1.08 | 1.18 | 1.15 | 1.11 | 1.59 | 1.43 | 1.29 | 1.30 | 1.27 | 1.18 |
| HRR_G_D | 1.12 | 1.12 | 1.10 | 1.26 | 1.21 | 1.13 | 0.93 | 1.04 | 1.11 | 1.22 | 1.23 | 1.27 |
| HRR_H_P | 1.03 | 1.05 | 1.05 | 1.05 | 1.07 | 1.05 | 1.02 | 1.05 | 1.02 | 1.03 | 1.07 | 1.10 |
| HRR_P_H | 1.03 | 1.04 | 1.02 | 1.18 | 1.14 | 1.05 | 1.03 | 1.06 | 1.17 | 1.02 | 1.09 | 1.12 |
| HRR_D_H | 1.26 | 1.13 | 1.11 | 1.13 | 1.19 | 1.19 | 1.25 | 1.21 | 1.17 | 1.52 | 1.46 | 1.19 |
| HRR_F_G | 1.71 | 1.54 | 1.19 | 1.35 | 1.38 | 1.17 | 1.21 | 1.22 | 1.08 | 1.14 | 1.20 | 1.17 |
| HRR_G_F | 1.35 | 1.32 | 1.23 | 1.24 | 1.37 | 1.20 | 1.67 | 1.50 | 1.33 | 1.42 | 1.38 | 1.28 |
| HRR_H_D | 1.12 | 1.16 | 1.22 | 1.19 | 1.28 | 1.20 | 1.14 | 1.19 | 1.28 | 1.34 | 1.31 | 1.20 |
| HRR_I_P | 1.06 | 1.06 | 1.13 | 0.98 | 0.99 | 1.06 | 1.06 | 1.08 | 1.16 | 1.07 | 1.19 | 1.11 |
| HRR_P_I | 0.91 | 1.01 | 1.10 | 1.12 | 1.10 | 1.10 | 1.06 | 1.11 | 1.17 | 1.13 | 1.15 | 1.17 |
| HRR_D_I | 1.54 | 1.49 | 1.21 | 1.25 | 1.36 | 1.16 | 1.18 | 1.01 | 1.14 | 1.34 | 1.24 | 1.27 |
| HRR_F_H | 1.79 | 1.64 | 1.38 | 1.26 | 1.52 | 1.35 | 2.00 | 1.86 | 1.38 | 1.30 | 1.35 | 1.29 |
| HRR_G_G | 2.49 | 1.97 | 1.50 | 1.55 | 1.53 | 1.32 | 2.01 | 1.69 | 1.27 | 1.48 | 1.68 | 1.27 |
| HRR_H_F | 1.51 | 1.65 | 1.33 | 1.27 | 1.57 | 1.20 | 1.71 | 1.71 | 1.38 | 1.52 | 1.48 | 1.35 |
| HRR_I_D | 1.16 | 1.15 | 1.15 | 1.16 | 1.18 | 1.14 | 1.05 | 1.04 | 1.17 | 1.17 | 1.13 | 1.17 |
| HRR_J_P | 1.09 | 1.14 | 1.15 | 1.14 | 1.20 | 1.12 | 1.09 | 1.17 | 1.20 | 1.18 | 1.25 | 1.22 |
| HRR_P_J | 1.09 | 1.11 | 1.01 | 1.14 | 1.14 | 1.13 | 1.25 | 1.14 | 1.22 | 1.22 | 1.29 | 1.27 |

(d = double, f = float.)

Path search vs original:

| kernel | GCC d n=1 | GCC d n=2 | GCC d n=10 | GCC f n=1 | GCC f n=2 | GCC f n=10 | clang d n=1 | clang d n=2 | clang d n=10 | clang f n=1 | clang f n=2 | clang f n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 1.06 | 1.07 | 1.01 | 1.05 | 1.06 | 1.14 | 0.98 | 1.09 | 1.01 | 1.11 | 1.09 | 1.16 |
| VRR_S_P | 1.02 | 1.05 | 0.95 | 1.05 | 1.06 | 1.16 | 1.05 | 1.11 | 0.94 | 1.11 | 1.07 | 1.20 |
| VRR_D_S | 1.05 | 1.05 | 1.06 | 0.98 | 1.03 | 1.05 | 1.01 | 1.05 | 1.04 | 1.05 | 1.05 | 1.11 |
| VRR_P_P | 1.24 | 1.30 | 1.10 | 1.26 | 1.30 | 1.16 | 1.18 | 1.19 | 1.11 | 1.27 | 1.16 | 0.94 |
| VRR_S_D | 1.07 | 1.06 | 1.34 | 0.97 | 0.99 | 0.94 | 1.02 | 1.02 | 1.15 | 1.06 | 1.05 | 1.09 |
| VRR_D_P | 1.58 | 1.53 | 1.25 | 1.58 | 1.49 | 1.20 | 2.19 | 1.94 | 1.11 | 2.01 | 1.83 | 1.41 |
| VRR_F_S | 1.12 | 1.12 | 1.09 | 1.12 | 1.13 | 0.92 | 1.13 | 1.18 | 1.23 | 1.17 | 1.15 | 1.16 |
| VRR_P_D | 1.46 | 1.36 | 1.01 | 1.37 | 1.28 | 0.99 | 1.71 | 1.63 | 1.17 | 1.96 | 1.65 | 1.30 |
| VRR_S_F | 1.15 | 1.14 | 1.12 | 1.11 | 1.13 | 1.09 | 1.15 | 1.14 | 1.23 | 1.18 | 1.14 | 1.05 |
| VRR_D_D | 2.55 | 2.44 | 2.37 | 2.55 | 2.32 | 2.12 | 3.34 | 2.46 | 2.89 | 3.23 | 2.90 | 2.84 |
| VRR_F_P | 2.65 | 2.63 | 2.45 | 2.77 | 2.53 | 2.35 | 3.42 | 3.17 | 2.81 | 3.54 | 3.50 | 3.30 |
| VRR_G_S | 1.25 | 1.30 | 1.30 | 1.25 | 1.32 | 1.18 | 1.32 | 1.46 | 1.43 | 1.33 | 1.44 | 1.37 |
| VRR_P_F | 2.06 | 1.97 | 2.11 | 1.93 | 1.91 | 1.89 | 2.22 | 2.11 | 1.87 | 2.28 | 1.95 | 1.76 |
| VRR_S_G | 1.29 | 1.33 | 1.50 | 1.27 | 1.32 | 1.23 | 1.39 | 1.59 | 1.76 | 1.39 | 1.49 | 1.46 |
| VRR_D_F | 2.08 | 2.06 | 2.67 | 2.17 | 2.22 | 2.60 | 2.20 | 1.97 | 3.00 | 2.07 | 1.94 | 2.87 |
| VRR_F_D | 3.03 | 2.80 | 3.46 | 3.27 | 3.18 | 3.28 | 3.55 | 2.95 | 3.77 | 4.31 | 3.37 | 3.75 |
| VRR_G_P | 3.60 | 3.53 | 3.42 | 3.46 | 3.29 | 3.17 | 3.94 | 3.59 | 3.62 | 4.07 | 3.88 | 3.51 |
| VRR_H_S | 1.55 | 1.55 | 1.39 | 1.55 | 1.58 | 1.64 | 1.55 | 1.60 | 1.56 | 1.45 | 1.51 | 1.56 |
| VRR_P_G | 2.00 | 2.04 | 2.75 | 1.97 | 2.03 | 2.29 | 2.14 | 1.98 | 2.78 | 2.37 | 2.13 | 2.43 |
| VRR_S_H | 1.42 | 1.47 | 1.53 | 1.51 | 1.49 | 1.45 | 1.46 | 1.64 | 1.32 | 1.62 | 1.76 | 1.75 |
| VRR_D_G | 2.28 | 2.24 | 2.18 | 2.31 | 2.32 | 2.24 | 2.15 | 1.79 | 2.24 | 1.99 | 1.84 | 2.38 |
| VRR_F_F | 3.18 | 3.22 | 3.48 | 3.35 | 3.19 | 3.02 | 2.72 | 2.34 | 3.06 | 2.88 | 2.70 | 3.04 |
| VRR_G_D | 3.41 | 3.70 | 3.71 | 3.87 | 3.91 | 3.52 | 3.41 | 3.07 | 3.37 | 3.56 | 3.38 | 3.44 |
| VRR_H_P | 4.40 | 3.72 | 3.41 | 4.67 | 4.20 | 4.13 | 4.18 | 3.66 | 3.70 | 4.62 | 4.21 | 4.36 |
| VRR_I_S | 1.88 | 1.88 | 1.83 | 1.84 | 1.84 | 1.94 | 1.68 | 1.75 | 1.61 | 1.80 | 1.94 | 1.98 |
| VRR_P_H | 2.59 | 2.31 | 2.57 | 2.72 | 2.43 | 2.97 | 2.33 | 2.20 | 2.57 | 2.40 | 2.43 | 2.69 |
| VRR_S_I | 1.83 | 1.86 | 1.65 | 1.83 | 1.90 | 2.02 | 1.83 | 1.89 | 1.68 | 1.83 | 1.87 | 1.82 |
| VRR_D_H | 2.65 | 2.78 | 2.33 | 2.73 | 2.78 | 2.38 | 1.99 | 1.91 | 2.19 | 2.07 | 2.08 | 2.32 |
| VRR_F_G | 4.17 | 4.14 | 4.85 | 4.37 | 4.18 | 5.00 | 2.87 | 2.43 | 3.35 | 3.30 | 2.80 | 3.80 |
| VRR_G_F | 5.66 | 5.73 | 6.50 | 6.28 | 6.18 | 7.34 | 4.44 | 3.55 | 4.59 | 4.43 | 3.63 | 5.16 |
| VRR_H_D | 6.09 | 6.26 | 5.91 | 6.36 | 6.56 | 6.14 | 5.45 | 4.54 | 5.11 | 5.05 | 4.47 | 5.38 |
| VRR_I_P | 6.03 | 5.75 | 5.00 | 6.16 | 6.05 | 4.98 | 5.22 | 4.99 | 4.10 | 5.71 | 5.40 | 4.41 |
| VRR_J_S | 2.31 | 2.22 | 2.02 | 2.35 | 2.30 | 2.09 | 2.04 | 2.05 | 1.87 | 2.03 | 2.12 | 1.90 |
| VRR_P_I | 2.54 | 2.36 | 2.19 | 2.62 | 2.59 | 2.37 | 2.20 | 2.12 | 2.11 | 2.33 | 2.30 | 2.38 |
| VRR_S_J | 2.29 | 2.21 | 2.12 | 2.34 | 2.33 | 2.10 | 1.98 | 2.06 | 2.01 | 2.00 | 2.11 | 1.97 |
| VRR_D_I | 3.57 | 3.36 | 3.96 | 4.08 | 3.37 | 3.03 | 2.27 | 2.20 | 2.49 | 2.31 | 2.25 | 2.48 |
| VRR_F_H | 5.31 | 4.77 | 5.56 | 4.96 | 4.72 | 5.86 | 3.36 | 3.07 | 3.27 | 3.43 | 3.22 | 4.14 |
| VRR_G_G | 6.74 | 6.05 | 6.48 | 7.02 | 6.28 | 7.26 | 4.50 | 4.29 | 4.44 | 4.62 | 4.38 | 4.80 |
| VRR_H_F | 7.82 | 7.06 | 7.62 | 7.97 | 6.30 | 7.53 | 5.97 | 5.44 | 6.27 | 6.11 | 5.76 | 6.83 |
| VRR_I_D | 8.18 | 8.69 | 9.32 | 8.54 | 8.52 | 9.54 | 6.46 | 6.21 | 6.83 | 6.66 | 5.61 | 6.82 |
| VRR_J_P | 7.48 | 6.99 | 5.82 | 8.12 | 7.48 | 6.37 | 5.83 | 5.43 | 4.80 | 6.39 | 6.21 | 5.53 |
| VRR_K_S | 2.84 | 2.44 | 2.35 | 2.90 | 2.59 | 2.40 | 2.36 | 2.17 | 2.22 | 2.47 | 2.29 | 2.15 |
| VRR_P_J | 2.89 | 3.21 | 3.40 | 3.93 | 3.72 | 3.62 | 2.53 | 2.35 | 2.49 | 2.77 | 2.66 | 2.75 |
| VRR_S_K | 2.67 | 2.27 | 2.38 | 2.77 | 2.42 | 1.67 | 2.22 | 1.98 | 2.19 | 2.33 | 2.18 | 2.19 |
| HRR_P_P | 1.14 | 1.10 | 1.13 | 1.09 | 1.14 | 0.99 | 1.64 | 1.43 | 1.03 | 1.30 | 1.25 | 1.05 |
| HRR_D_P | 1.11 | 1.15 | 1.21 | 1.12 | 1.12 | 0.93 | 1.43 | 1.33 | 1.25 | 1.34 | 1.26 | 1.06 |
| HRR_P_D | 1.18 | 1.18 | 1.13 | 1.24 | 1.14 | 0.96 | 1.33 | 1.28 | 1.14 | 1.19 | 1.16 | 0.92 |
| HRR_D_D | 2.12 | 2.03 | 1.70 | 1.82 | 1.95 | 1.58 | 2.12 | 2.38 | 1.99 | 1.89 | 2.12 | 1.74 |
| HRR_F_P | 1.34 | 1.45 | 1.34 | 1.22 | 1.30 | 1.18 | 2.18 | 2.29 | 1.98 | 2.19 | 2.28 | 1.85 |
| HRR_P_F | 1.46 | 1.46 | 1.41 | 1.27 | 1.31 | 1.12 | 2.13 | 2.10 | 1.90 | 1.98 | 2.19 | 1.71 |
| HRR_D_F | 1.59 | 1.75 | 2.45 | 1.73 | 1.81 | 1.70 | 2.00 | 2.40 | 3.13 | 1.94 | 2.26 | 2.49 |
| HRR_F_D | 1.51 | 1.72 | 2.46 | 1.72 | 1.81 | 1.69 | 1.82 | 2.18 | 2.96 | 2.29 | 2.43 | 2.52 |
| HRR_G_P | 1.49 | 1.57 | 1.76 | 1.67 | 1.73 | 1.56 | 2.09 | 2.30 | 2.41 | 1.98 | 2.25 | 2.42 |
| HRR_P_G | 1.49 | 1.57 | 1.88 | 1.67 | 1.66 | 1.60 | 1.93 | 2.21 | 2.46 | 2.14 | 2.40 | 2.48 |
| HRR_D_G | 1.67 | 1.81 | 2.27 | 1.71 | 1.85 | 2.16 | 2.00 | 2.19 | 2.52 | 2.00 | 2.22 | 2.51 |
| HRR_F_F | 1.87 | 1.94 | 2.13 | 1.77 | 1.95 | 1.74 | 2.40 | 2.64 | 2.65 | 2.00 | 2.33 | 2.24 |
| HRR_G_D | 1.51 | 1.74 | 2.44 | 1.84 | 1.94 | 2.24 | 1.86 | 2.29 | 2.77 | 2.22 | 2.63 | 3.21 |
| HRR_H_P | 1.55 | 1.73 | 2.44 | 1.82 | 1.91 | 1.88 | 1.69 | 1.99 | 2.75 | 2.21 | 2.51 | 2.71 |
| HRR_P_H | 1.57 | 1.74 | 2.48 | 1.77 | 1.91 | 1.89 | 1.90 | 2.31 | 3.23 | 2.17 | 2.46 | 2.73 |
| HRR_D_H | 1.86 | 1.79 | 1.99 | 1.74 | 1.79 | 2.10 | 2.31 | 2.52 | 2.76 | 2.26 | 2.55 | 2.53 |
| HRR_F_G | 3.32 | 2.97 | 2.58 | 2.83 | 2.68 | 2.35 | 2.04 | 2.35 | 2.66 | 1.96 | 2.26 | 2.67 |
| HRR_G_F | 3.05 | 2.92 | 2.72 | 3.26 | 3.08 | 2.47 | 2.36 | 2.61 | 2.85 | 2.11 | 2.52 | 2.99 |
| HRR_H_D | 1.77 | 1.88 | 2.09 | 1.84 | 2.00 | 2.08 | 1.88 | 2.30 | 2.69 | 2.33 | 2.56 | 2.58 |
| HRR_I_P | 1.59 | 1.82 | 2.33 | 2.03 | 2.13 | 2.25 | 1.79 | 2.17 | 2.68 | 2.39 | 2.66 | 2.98 |
| HRR_P_I | 1.70 | 1.89 | 2.32 | 2.81 | 2.59 | 2.38 | 1.99 | 2.29 | 2.69 | 2.03 | 2.38 | 2.95 |
| HRR_D_I | 3.21 | 2.93 | 2.59 | 3.28 | 2.95 | 2.59 | 2.15 | 2.01 | 2.64 | 2.36 | 2.23 | 2.76 |
| HRR_F_H | 3.48 | 3.07 | 3.45 | 2.94 | 2.67 | 3.09 | 2.86 | 3.04 | 3.81 | 2.57 | 2.80 | 3.70 |
| HRR_G_G | 3.70 | 3.26 | 3.81 | 2.93 | 2.69 | 3.17 | 2.83 | 3.17 | 4.16 | 2.70 | 2.71 | 3.42 |
| HRR_H_F | 2.77 | 3.13 | 3.21 | 3.42 | 3.17 | 2.94 | 2.80 | 3.07 | 3.96 | 2.70 | 2.90 | 3.89 |
| HRR_I_D | 2.61 | 2.46 | 2.57 | 3.53 | 2.96 | 2.54 | 1.93 | 2.18 | 2.65 | 2.23 | 2.39 | 2.79 |
| HRR_J_P | 1.78 | 1.96 | 2.21 | 2.10 | 2.19 | 2.29 | 1.81 | 2.22 | 2.58 | 2.42 | 2.48 | 2.49 |
| HRR_P_J | 1.97 | 2.12 | 2.17 | 1.93 | 2.09 | 2.29 | 2.29 | 2.17 | 2.55 | 2.11 | 2.49 | 2.57 |

(d = double, f = float.)

### 12.3 Per kernel and configuration

Times for 128,000 grid points in microseconds, mean ± sample standard deviation over 5 repeats;
"×" columns are speedups over the original (± sd), the last speedup column path search over round 3.
Errors: max |error| / max |reference| on one batch, random / physical inputs. VRR kernels from the
first run, HRR kernels from the second (section 8).

#### GCC 15.2.1

##### GCC 15.2.1, double, nprim = 1

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 52.0 ± 3.9 | 48.1 ± 3.8 | 49.0 ± 4.1 | 1.08 ± 0.12 | **1.06** ± 0.12 | 0.98 ± 0.11 | 1.2e-16 / 8.3e-17 | 1.2e-16 / 8.3e-17 |
| VRR_S_P | 46.9 ± 4.5 | 45.9 ± 3.4 | 46.2 ± 3.4 | 1.02 ± 0.12 | **1.02** ± 0.12 | 0.99 ± 0.10 | 9.6e-17 / 1.6e-16 | 9.6e-17 / 1.6e-16 |
| VRR_D_S | 72.4 ± 2.1 | 68.3 ± 1.1 | 68.9 ± 1.9 | 1.06 ± 0.04 | **1.05** ± 0.04 | 0.99 ± 0.03 | 1.1e-16 / 1.5e-16 | 9.6e-17 / 1.6e-16 |
| VRR_P_P | 93.9 ± 8.7 | 77.5 ± 5.3 | 75.8 ± 6.2 | 1.21 ± 0.14 | **1.24** ± 0.15 | 1.02 ± 0.11 | 1.1e-16 / 1.6e-16 | 1.1e-16 / 1.6e-16 |
| VRR_S_D | 68.7 ± 7.9 | 64.2 ± 7.0 | 64.4 ± 6.0 | 1.07 ± 0.17 | **1.07** ± 0.16 | 1.00 ± 0.14 | 1.9e-16 / 2.7e-16 | 1.9e-16 / 2.7e-16 |
| VRR_D_P | 301.2 ± 8.3 | 193.4 ± 7.3 | 190.1 ± 8.6 | 1.56 ± 0.07 | **1.58** ± 0.08 | 1.02 ± 0.06 | 1.1e-16 / 1.8e-16 | 1.1e-16 / 3.0e-16 |
| VRR_F_S | 157.3 ± 8.5 | 139.6 ± 6.8 | 140.1 ± 7.6 | 1.13 ± 0.08 | **1.12** ± 0.09 | 1.00 ± 0.07 | 1.1e-16 / 1.8e-16 | 1.0e-16 / 1.3e-16 |
| VRR_P_D | 303.0 ± 40.6 | 212.5 ± 12.7 | 207.8 ± 10.3 | 1.43 ± 0.21 | **1.46** ± 0.21 | 1.02 ± 0.08 | 1.4e-16 / 3.0e-16 | 1.1e-16 / 3.6e-16 |
| VRR_S_F | 159.6 ± 14.2 | 137.8 ± 6.8 | 139.0 ± 6.1 | 1.16 ± 0.12 | **1.15** ± 0.11 | 0.99 ± 0.07 | 1.0e-16 / 3.7e-16 | 1.2e-16 / 3.7e-16 |
| VRR_D_D | 1201.5 ± 89.2 | 495.6 ± 14.2 | 470.9 ± 15.5 | 2.42 ± 0.19 | **2.55** ± 0.21 | 1.05 ± 0.05 | 2.4e-16 / 3.1e-16 | 1.6e-16 / 3.1e-16 |
| VRR_F_P | 990.2 ± 54.6 | 375.0 ± 11.1 | 374.1 ± 14.1 | 2.64 ± 0.17 | **2.65** ± 0.18 | 1.00 ± 0.05 | 1.5e-16 / 2.0e-16 | 1.2e-16 / 1.9e-16 |
| VRR_G_S | 353.9 ± 8.5 | 304.3 ± 24.1 | 282.4 ± 15.5 | 1.16 ± 0.10 | **1.25** ± 0.08 | 1.08 ± 0.10 | 1.4e-16 / 1.7e-16 | 1.4e-16 / 2.8e-16 |
| VRR_P_F | 870.4 ± 65.5 | 419.6 ± 18.2 | 421.9 ± 20.6 | 2.07 ± 0.18 | **2.06** ± 0.19 | 0.99 ± 0.06 | 2.1e-16 / 3.2e-16 | 1.8e-16 / 4.9e-16 |
| VRR_S_G | 344.0 ± 4.3 | 277.6 ± 2.7 | 267.1 ± 1.2 | 1.24 ± 0.02 | **1.29** ± 0.02 | 1.04 ± 0.01 | 1.4e-16 / 4.1e-16 | 1.4e-16 / 4.3e-16 |
| VRR_D_F | 3005.1 ± 79.3 | 1424.3 ± 106.7 | 1443.6 ± 34.0 | 2.11 ± 0.17 | **2.08** ± 0.07 | 0.99 ± 0.08 | 1.9e-16 / 3.5e-16 | 2.2e-16 / 3.7e-16 |
| VRR_F_D | 3240.7 ± 122.1 | 1110.5 ± 32.1 | 1071.1 ± 50.5 | 2.92 ± 0.14 | **3.03** ± 0.18 | 1.04 ± 0.06 | 2.3e-16 / 2.7e-16 | 1.7e-16 / 2.9e-16 |
| VRR_G_P | 2434.6 ± 93.7 | 700.8 ± 32.2 | 675.4 ± 7.0 | 3.47 ± 0.21 | **3.60** ± 0.14 | 1.04 ± 0.05 | 1.2e-16 / 3.1e-16 | 1.4e-16 / 2.4e-16 |
| VRR_H_S | 759.2 ± 23.5 | 521.0 ± 3.7 | 489.0 ± 5.0 | 1.46 ± 0.05 | **1.55** ± 0.05 | 1.07 ± 0.01 | 1.4e-16 / 2.4e-16 | 1.4e-16 / 4.0e-16 |
| VRR_P_G | 2036.2 ± 95.4 | 1052.4 ± 29.7 | 1019.4 ± 23.8 | 1.93 ± 0.11 | **2.00** ± 0.10 | 1.03 ± 0.04 | 4.0e-16 / 3.5e-16 | 1.7e-16 / 4.7e-16 |
| VRR_S_H | 771.8 ± 16.1 | 531.1 ± 20.5 | 543.6 ± 37.7 | 1.45 ± 0.06 | **1.42** ± 0.10 | 0.98 ± 0.08 | 1.7e-16 / 4.4e-16 | 1.7e-16 / 4.5e-16 |
| VRR_D_G | 6147.6 ± 84.0 | 3041.8 ± 91.9 | 2692.0 ± 39.3 | 2.02 ± 0.07 | **2.28** ± 0.05 | 1.13 ± 0.04 | 1.4e-16 / 5.1e-16 | 1.4e-16 / 5.3e-16 |
| VRR_F_F | 8392.8 ± 905.5 | 2908.5 ± 66.5 | 2642.5 ± 60.8 | 2.89 ± 0.32 | **3.18** ± 0.35 | 1.10 ± 0.04 | 1.5e-16 / 2.7e-16 | 1.3e-16 / 4.5e-16 |
| VRR_G_D | 7144.6 ± 125.8 | 2133.2 ± 34.1 | 2092.7 ± 24.2 | 3.35 ± 0.08 | **3.41** ± 0.07 | 1.02 ± 0.02 | 1.2e-16 / 3.1e-16 | 1.5e-16 / 3.1e-16 |
| VRR_H_P | 5351.1 ± 159.4 | 1212.2 ± 47.4 | 1216.7 ± 44.7 | 4.41 ± 0.22 | **4.40** ± 0.21 | 1.00 ± 0.05 | 1.6e-16 / 3.3e-16 | 1.7e-16 / 3.3e-16 |
| VRR_I_S | 1480.0 ± 51.3 | 830.7 ± 17.9 | 789.3 ± 14.0 | 1.78 ± 0.07 | **1.88** ± 0.07 | 1.05 ± 0.03 | 1.8e-16 / 2.1e-16 | 1.6e-16 / 4.0e-16 |
| VRR_P_H | 3979.1 ± 81.7 | 1723.4 ± 91.4 | 1536.6 ± 61.5 | 2.31 ± 0.13 | **2.59** ± 0.12 | 1.12 ± 0.07 | 2.3e-16 / 3.3e-16 | 1.8e-16 / 4.9e-16 |
| VRR_S_I | 1471.7 ± 34.8 | 833.8 ± 20.7 | 804.3 ± 19.1 | 1.77 ± 0.06 | **1.83** ± 0.06 | 1.04 ± 0.04 | 1.4e-16 / 5.4e-16 | 1.4e-16 / 4.5e-16 |
| VRR_D_H | 13198.2 ± 129.0 | 5436.6 ± 241.2 | 4979.2 ± 279.7 | 2.43 ± 0.11 | **2.65** ± 0.15 | 1.09 ± 0.08 | 2.6e-16 / 3.7e-16 | 2.3e-16 / 5.2e-16 |
| VRR_F_G | 20469.7 ± 106.5 | 5428.0 ± 270.9 | 4903.4 ± 257.3 | 3.77 ± 0.19 | **4.17** ± 0.22 | 1.11 ± 0.08 | 2.2e-16 / 4.0e-16 | 3.0e-16 / 6.9e-16 |
| VRR_G_F | 23626.0 ± 112.8 | 4583.2 ± 371.7 | 4172.7 ± 244.1 | 5.15 ± 0.42 | **5.66** ± 0.33 | 1.10 ± 0.11 | 3.1e-16 / 5.3e-16 | 3.4e-16 / 4.9e-16 |
| VRR_H_D | 19250.7 ± 162.8 | 3344.2 ± 147.0 | 3158.8 ± 19.3 | 5.76 ± 0.26 | **6.09** ± 0.06 | 1.06 ± 0.05 | 2.5e-16 / 3.9e-16 | 3.1e-16 / 3.0e-16 |
| VRR_I_P | 12498.1 ± 95.2 | 2034.7 ± 52.2 | 2072.6 ± 37.9 | 6.14 ± 0.16 | **6.03** ± 0.12 | 0.98 ± 0.03 | 2.0e-16 / 4.1e-16 | 1.7e-16 / 4.1e-16 |
| VRR_J_S | 2792.5 ± 61.7 | 1326.7 ± 20.6 | 1207.7 ± 9.7 | 2.10 ± 0.06 | **2.31** ± 0.05 | 1.10 ± 0.02 | 1.2e-16 / 2.4e-16 | 1.6e-16 / 4.5e-16 |
| VRR_P_I | 6863.1 ± 136.3 | 2623.1 ± 102.9 | 2701.5 ± 68.2 | 2.62 ± 0.12 | **2.54** ± 0.08 | 0.97 ± 0.05 | 1.5e-16 / 4.0e-16 | 1.6e-16 / 5.5e-16 |
| VRR_S_J | 2791.7 ± 87.0 | 1353.4 ± 50.4 | 1217.9 ± 10.2 | 2.06 ± 0.10 | **2.29** ± 0.07 | 1.11 ± 0.04 | 1.5e-16 / 5.0e-16 | 1.5e-16 / 5.0e-16 |
| VRR_D_I | 26313.7 ± 272.0 | 7398.6 ± 478.9 | 7373.7 ± 345.0 | 3.56 ± 0.23 | **3.57** ± 0.17 | 1.00 ± 0.08 | 1.9e-16 / 5.3e-16 | 9.4e-17 / 4.5e-16 |
| VRR_F_H | 44020.4 ± 11810.8 | 11696.1 ± 2249.3 | 8284.9 ± 93.6 | 3.76 ± 1.24 | **5.31** ± 1.43 | 1.41 ± 0.27 | 2.1e-16 / 4.5e-16 | 2.0e-16 / 1.2e-15 |
| VRR_G_G | 48434.8 ± 1363.2 | 8988.6 ± 326.4 | 7188.9 ± 125.8 | 5.39 ± 0.25 | **6.74** ± 0.22 | 1.25 ± 0.05 | 1.9e-16 / 7.2e-16 | 2.8e-16 / 1.0e-15 |
| VRR_H_F | 44269.3 ± 352.4 | 6425.1 ± 82.6 | 5663.5 ± 60.6 | 6.89 ± 0.10 | **7.82** ± 0.10 | 1.13 ± 0.02 | 2.3e-16 / 4.1e-16 | 1.6e-16 / 5.6e-16 |
| VRR_I_D | 37369.6 ± 219.8 | 4770.3 ± 349.5 | 4568.4 ± 392.9 | 7.83 ± 0.58 | **8.18** ± 0.71 | 1.04 ± 0.12 | 2.4e-16 / 6.2e-16 | 2.1e-16 / 4.6e-16 |
| VRR_J_P | 21049.2 ± 84.1 | 3073.9 ± 19.1 | 2814.4 ± 62.5 | 6.85 ± 0.05 | **7.48** ± 0.17 | 1.09 ± 0.03 | 1.7e-16 / 2.6e-16 | 2.0e-16 / 5.1e-16 |
| VRR_K_S | 4915.7 ± 118.9 | 1986.8 ± 111.6 | 1731.9 ± 33.8 | 2.47 ± 0.15 | **2.84** ± 0.09 | 1.15 ± 0.07 | 1.6e-16 / 3.6e-16 | 1.6e-16 / 3.6e-16 |
| VRR_P_J | 14180.7 ± 137.7 | 3875.5 ± 252.8 | 4913.3 ± 2565.4 | 3.66 ± 0.24 | **2.89** ± 1.51 | 0.79 ± 0.42 | 2.0e-16 / 3.9e-16 | 2.0e-16 / 4.4e-16 |
| VRR_S_K | 4849.8 ± 121.2 | 1996.6 ± 96.1 | 1818.1 ± 19.7 | 2.43 ± 0.13 | **2.67** ± 0.07 | 1.10 ± 0.05 | 2.0e-16 / 4.6e-16 | 2.0e-16 / 4.6e-16 |
| HRR_P_P | 126.1 ± 4.4 | 115.4 ± 4.4 | 110.6 ± 6.5 | 1.09 ± 0.06 | **1.14** ± 0.08 | 1.04 ± 0.07 | 1.1e-16 / 1.1e-16 | 1.1e-16 / 1.6e-16 |
| HRR_D_P | 273.4 ± 4.6 | 248.2 ± 5.1 | 245.8 ± 6.2 | 1.10 ± 0.03 | **1.11** ± 0.03 | 1.01 ± 0.03 | 1.4e-16 / 3.0e-16 | 1.1e-16 / 3.0e-16 |
| HRR_P_D | 290.5 ± 16.4 | 249.1 ± 2.2 | 247.1 ± 3.8 | 1.17 ± 0.07 | **1.18** ± 0.07 | 1.01 ± 0.02 | 1.0e-16 / 6.8e-16 | 1.8e-16 / 5.0e-16 |
| HRR_D_D | 1236.2 ± 111.1 | 661.9 ± 24.5 | 584.3 ± 8.8 | 1.87 ± 0.18 | **2.12** ± 0.19 | 1.13 ± 0.05 | 2.0e-16 / 5.1e-16 | 2.0e-16 / 2.5e-16 |
| HRR_F_P | 715.1 ± 19.8 | 496.2 ± 11.0 | 534.3 ± 95.6 | 1.44 ± 0.05 | **1.34** ± 0.24 | 0.93 ± 0.17 | 1.2e-16 / 1.8e-16 | 1.2e-16 / 1.6e-16 |
| HRR_P_F | 738.2 ± 65.2 | 510.1 ± 24.0 | 507.1 ± 25.9 | 1.45 ± 0.14 | **1.46** ± 0.15 | 1.01 ± 0.07 | 2.1e-16 / 1.3e-15 | 1.7e-16 / 5.1e-16 |
| HRR_D_F | 2285.8 ± 83.6 | 1620.7 ± 100.6 | 1439.2 ± 79.1 | 1.41 ± 0.10 | **1.59** ± 0.10 | 1.13 ± 0.09 | 2.1e-16 / 4.0e-15 | 1.9e-16 / 2.1e-15 |
| HRR_F_D | 2260.0 ± 35.2 | 1584.4 ± 27.8 | 1498.1 ± 70.2 | 1.43 ± 0.03 | **1.51** ± 0.07 | 1.06 ± 0.05 | 1.7e-16 / 3.0e-16 | 1.9e-16 / 2.9e-16 |
| HRR_G_P | 1562.5 ± 58.1 | 1071.9 ± 27.3 | 1050.8 ± 40.0 | 1.46 ± 0.07 | **1.49** ± 0.08 | 1.02 ± 0.05 | 1.6e-16 / 2.1e-16 | 1.4e-16 / 2.4e-16 |
| HRR_P_G | 1565.4 ± 37.1 | 1093.4 ± 70.4 | 1049.9 ± 76.6 | 1.43 ± 0.10 | **1.49** ± 0.11 | 1.04 ± 0.10 | 2.4e-16 / 1.2e-15 | 1.7e-16 / 6.3e-16 |
| HRR_D_G | 4604.9 ± 34.9 | 3499.7 ± 70.0 | 2756.4 ± 110.0 | 1.32 ± 0.03 | **1.67** ± 0.07 | 1.27 ± 0.06 | 1.7e-16 / 4.2e-15 | 2.4e-16 / 2.0e-15 |
| HRR_F_F | 5640.3 ± 79.5 | 4189.4 ± 124.4 | 3022.6 ± 125.3 | 1.35 ± 0.04 | **1.87** ± 0.08 | 1.39 ± 0.07 | 1.3e-16 / 4.7e-16 | 1.3e-16 / 4.5e-16 |
| HRR_G_D | 4553.9 ± 38.8 | 3371.1 ± 40.1 | 3006.2 ± 155.0 | 1.35 ± 0.02 | **1.51** ± 0.08 | 1.12 ± 0.06 | 1.5e-16 / 3.7e-16 | 1.3e-16 / 2.9e-16 |
| HRR_H_P | 2888.0 ± 140.5 | 1924.1 ± 48.3 | 1867.0 ± 57.6 | 1.50 ± 0.08 | **1.55** ± 0.09 | 1.03 ± 0.04 | 2.0e-16 / 3.3e-16 | 1.7e-16 / 3.7e-16 |
| HRR_P_H | 3167.0 ± 43.2 | 2079.6 ± 100.3 | 2011.5 ± 70.9 | 1.52 ± 0.08 | **1.57** ± 0.06 | 1.03 ± 0.06 | 1.8e-16 / 1.2e-15 | 1.8e-16 / 9.3e-16 |
| HRR_D_H | 8247.4 ± 77.9 | 5558.0 ± 613.7 | 4424.3 ± 1059.6 | 1.48 ± 0.16 | **1.86** ± 0.45 | 1.26 ± 0.33 | 1.7e-16 / 4.4e-15 | 2.0e-16 / 3.6e-15 |
| HRR_F_G | 14002.8 ± 239.3 | 7234.9 ± 605.9 | 4219.6 ± 254.3 | 1.94 ± 0.17 | **3.32** ± 0.21 | 1.71 ± 0.18 | 2.3e-16 / 1.3e-14 | 2.2e-16 / 1.0e-14 |
| HRR_G_F | 15042.7 ± 607.6 | 6668.5 ± 275.7 | 4931.5 ± 130.5 | 2.26 ± 0.13 | **3.05** ± 0.15 | 1.35 ± 0.07 | 4.4e-16 / 5.8e-16 | 2.8e-16 / 3.9e-16 |
| HRR_H_D | 8261.1 ± 109.8 | 5201.5 ± 209.9 | 4662.7 ± 195.3 | 1.59 ± 0.07 | **1.77** ± 0.08 | 1.12 ± 0.06 | 2.5e-16 / 4.0e-16 | 2.5e-16 / 4.0e-16 |
| HRR_I_P | 4973.1 ± 121.7 | 3326.0 ± 286.1 | 3127.3 ± 138.1 | 1.50 ± 0.13 | **1.59** ± 0.08 | 1.06 ± 0.10 | 2.9e-16 / 3.2e-16 | 1.7e-16 / 4.0e-16 |
| HRR_P_I | 5517.4 ± 89.5 | 2947.4 ± 104.0 | 3240.3 ± 413.2 | 1.87 ± 0.07 | **1.70** ± 0.22 | 0.91 ± 0.12 | 1.5e-16 / 1.2e-15 | 2.0e-16 / 1.2e-15 |
| HRR_D_I | 17989.5 ± 223.6 | 8640.7 ± 1215.4 | 5610.3 ± 232.7 | 2.08 ± 0.29 | **3.21** ± 0.14 | 1.54 ± 0.23 | 2.1e-16 / 3.9e-15 | 1.9e-16 / 3.5e-15 |
| HRR_F_H | 22653.5 ± 393.4 | 11640.8 ± 255.3 | 6509.1 ± 85.9 | 1.95 ± 0.05 | **3.48** ± 0.08 | 1.79 ± 0.05 | 3.0e-16 / 1.6e-14 | 2.1e-16 / 2.2e-14 |
| HRR_G_G | 24858.1 ± 152.0 | 16749.4 ± 5034.5 | 6716.4 ± 136.2 | 1.48 ± 0.45 | **3.70** ± 0.08 | 2.49 ± 0.75 | 1.9e-16 / 9.4e-16 | 2.8e-16 / 8.5e-16 |
| HRR_H_F | 23137.4 ± 513.8 | 12585.3 ± 380.7 | 8343.5 ± 272.0 | 1.84 ± 0.07 | **2.77** ± 0.11 | 1.51 ± 0.07 | 1.6e-16 / 5.7e-16 | 2.3e-16 / 4.5e-16 |
| HRR_I_D | 18152.2 ± 176.0 | 8096.1 ± 381.2 | 6965.8 ± 332.3 | 2.24 ± 0.11 | **2.61** ± 0.13 | 1.16 ± 0.08 | 2.1e-16 / 4.5e-16 | 2.1e-16 / 4.6e-16 |
| HRR_J_P | 8024.0 ± 323.5 | 4922.8 ± 304.9 | 4513.7 ± 216.4 | 1.63 ± 0.12 | **1.78** ± 0.11 | 1.09 ± 0.09 | 2.8e-16 / 3.1e-16 | 2.0e-16 / 5.1e-16 |
| HRR_P_J | 8412.3 ± 250.8 | 4679.6 ± 325.2 | 4279.7 ± 116.4 | 1.80 ± 0.14 | **1.97** ± 0.08 | 1.09 ± 0.08 | 2.1e-16 / 7.8e-16 | 2.0e-16 / 5.3e-16 |

##### GCC 15.2.1, double, nprim = 2

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 108.3 ± 6.9 | 100.8 ± 6.2 | 101.4 ± 6.0 | 1.07 ± 0.09 | **1.07** ± 0.09 | 0.99 ± 0.08 | 1.3e-16 / 9.2e-17 | 1.3e-16 / 9.2e-17 |
| VRR_S_P | 101.6 ± 8.8 | 95.4 ± 8.1 | 96.6 ± 7.5 | 1.07 ± 0.13 | **1.05** ± 0.12 | 0.99 ± 0.11 | 1.3e-16 / 1.9e-16 | 1.3e-16 / 1.9e-16 |
| VRR_D_S | 152.8 ± 2.4 | 143.7 ± 1.3 | 145.0 ± 0.8 | 1.06 ± 0.02 | **1.05** ± 0.02 | 0.99 ± 0.01 | 2.9e-16 / 1.3e-16 | 2.9e-16 / 1.5e-16 |
| VRR_P_P | 211.8 ± 9.1 | 167.5 ± 13.0 | 163.2 ± 10.9 | 1.26 ± 0.11 | **1.30** ± 0.10 | 1.03 ± 0.10 | 1.3e-16 / 2.3e-16 | 1.7e-16 / 2.5e-16 |
| VRR_S_D | 144.0 ± 11.1 | 135.6 ± 11.5 | 135.8 ± 11.8 | 1.06 ± 0.12 | **1.06** ± 0.12 | 1.00 ± 0.12 | 1.8e-16 / 2.0e-16 | 1.8e-16 / 2.0e-16 |
| VRR_D_P | 618.5 ± 29.8 | 410.9 ± 19.5 | 404.7 ± 19.2 | 1.51 ± 0.10 | **1.53** ± 0.10 | 1.02 ± 0.07 | 1.2e-16 / 2.9e-16 | 1.9e-16 / 3.0e-16 |
| VRR_F_S | 325.7 ± 17.6 | 285.7 ± 18.1 | 289.5 ± 15.7 | 1.14 ± 0.09 | **1.12** ± 0.09 | 0.99 ± 0.08 | 2.6e-16 / 1.6e-16 | 2.6e-16 / 1.6e-16 |
| VRR_P_D | 590.7 ± 43.7 | 434.8 ± 18.2 | 434.5 ± 17.9 | 1.36 ± 0.12 | **1.36** ± 0.12 | 1.00 ± 0.06 | 2.1e-16 / 3.0e-16 | 1.2e-16 / 2.6e-16 |
| VRR_S_F | 325.6 ± 18.1 | 286.1 ± 16.0 | 286.7 ± 14.8 | 1.14 ± 0.09 | **1.14** ± 0.09 | 1.00 ± 0.08 | 1.5e-16 / 2.8e-16 | 1.5e-16 / 2.8e-16 |
| VRR_D_D | 2487.2 ± 137.1 | 1178.1 ± 63.5 | 1019.6 ± 47.3 | 2.11 ± 0.16 | **2.44** ± 0.18 | 1.16 ± 0.08 | 1.6e-16 / 3.2e-16 | 1.6e-16 / 3.8e-16 |
| VRR_F_P | 2058.1 ± 131.1 | 802.0 ± 17.6 | 783.8 ± 15.6 | 2.57 ± 0.17 | **2.63** ± 0.18 | 1.02 ± 0.03 | 1.2e-16 / 3.0e-16 | 1.2e-16 / 3.1e-16 |
| VRR_G_S | 737.3 ± 26.0 | 600.9 ± 34.7 | 566.0 ± 28.8 | 1.23 ± 0.08 | **1.30** ± 0.08 | 1.06 ± 0.08 | 1.3e-16 / 2.0e-16 | 1.8e-16 / 2.4e-16 |
| VRR_P_F | 1791.5 ± 107.9 | 911.1 ± 37.2 | 908.8 ± 41.3 | 1.97 ± 0.14 | **1.97** ± 0.15 | 1.00 ± 0.06 | 1.7e-16 / 2.7e-16 | 1.5e-16 / 2.9e-16 |
| VRR_S_G | 715.1 ± 11.5 | 575.0 ± 10.6 | 537.9 ± 8.5 | 1.24 ± 0.03 | **1.33** ± 0.03 | 1.07 ± 0.03 | 1.7e-16 / 2.8e-16 | 2.4e-16 / 3.1e-16 |
| VRR_D_F | 6105.3 ± 80.5 | 2898.4 ± 73.9 | 2956.5 ± 61.2 | 2.11 ± 0.06 | **2.06** ± 0.05 | 0.98 ± 0.03 | 1.5e-16 / 4.0e-16 | 1.7e-16 / 6.4e-16 |
| VRR_F_D | 6450.1 ± 233.1 | 2413.1 ± 81.8 | 2299.8 ± 105.0 | 2.67 ± 0.13 | **2.80** ± 0.16 | 1.05 ± 0.06 | 1.9e-16 / 4.0e-16 | 2.8e-16 / 5.8e-16 |
| VRR_G_P | 5099.6 ± 152.3 | 1488.7 ± 19.2 | 1444.6 ± 18.3 | 3.43 ± 0.11 | **3.53** ± 0.11 | 1.03 ± 0.02 | 2.3e-16 / 2.8e-16 | 2.0e-16 / 4.0e-16 |
| VRR_H_S | 1554.5 ± 39.0 | 1070.5 ± 11.1 | 1006.0 ± 8.7 | 1.45 ± 0.04 | **1.55** ± 0.04 | 1.06 ± 0.01 | 2.6e-16 / 2.9e-16 | 1.9e-16 / 3.6e-16 |
| VRR_P_G | 4026.5 ± 183.7 | 1997.3 ± 52.0 | 1976.6 ± 59.5 | 2.02 ± 0.11 | **2.04** ± 0.11 | 1.01 ± 0.04 | 1.5e-16 / 2.9e-16 | 1.1e-16 / 3.8e-16 |
| VRR_S_H | 1530.5 ± 27.6 | 1083.6 ± 20.1 | 1038.0 ± 20.3 | 1.41 ± 0.04 | **1.47** ± 0.04 | 1.04 ± 0.03 | 1.5e-16 / 4.0e-16 | 1.5e-16 / 3.9e-16 |
| VRR_D_G | 12008.5 ± 440.3 | 6096.9 ± 371.1 | 5363.9 ± 91.7 | 1.97 ± 0.14 | **2.24** ± 0.09 | 1.14 ± 0.07 | 1.8e-16 / 5.0e-16 | 1.7e-16 / 6.0e-16 |
| VRR_F_F | 17036.5 ± 1582.7 | 5601.5 ± 52.6 | 5284.0 ± 93.1 | 3.04 ± 0.28 | **3.22** ± 0.30 | 1.06 ± 0.02 | 2.1e-16 / 5.4e-16 | 1.4e-16 / 9.1e-16 |
| VRR_G_D | 15655.2 ± 1352.5 | 4280.9 ± 13.1 | 4233.0 ± 24.6 | 3.66 ± 0.32 | **3.70** ± 0.32 | 1.01 ± 0.01 | 1.9e-16 / 4.0e-16 | 1.6e-16 / 1.0e-15 |
| VRR_H_P | 9925.0 ± 159.2 | 2626.2 ± 157.8 | 2669.6 ± 171.0 | 3.78 ± 0.23 | **3.72** ± 0.25 | 0.98 ± 0.09 | 1.9e-16 / 3.8e-16 | 1.6e-16 / 4.4e-16 |
| VRR_I_S | 3071.9 ± 102.5 | 1703.9 ± 16.2 | 1633.3 ± 19.0 | 1.80 ± 0.06 | **1.88** ± 0.07 | 1.04 ± 0.02 | 2.2e-16 / 2.3e-16 | 1.7e-16 / 2.6e-16 |
| VRR_P_H | 7261.8 ± 186.7 | 3489.5 ± 136.6 | 3148.3 ± 102.0 | 2.08 ± 0.10 | **2.31** ± 0.10 | 1.11 ± 0.06 | 2.0e-16 / 3.8e-16 | 1.6e-16 / 3.8e-16 |
| VRR_S_I | 3051.1 ± 30.7 | 1725.5 ± 13.0 | 1637.9 ± 11.1 | 1.77 ± 0.02 | **1.86** ± 0.02 | 1.05 ± 0.01 | 1.7e-16 / 3.8e-16 | 1.7e-16 / 3.2e-16 |
| VRR_D_H | 26795.7 ± 102.0 | 10189.5 ± 183.1 | 9629.5 ± 267.2 | 2.63 ± 0.05 | **2.78** ± 0.08 | 1.06 ± 0.03 | 1.5e-16 / 5.7e-16 | 1.8e-16 / 5.1e-16 |
| VRR_F_G | 39278.3 ± 85.1 | 10333.5 ± 121.6 | 9496.5 ± 131.3 | 3.80 ± 0.05 | **4.14** ± 0.06 | 1.09 ± 0.02 | 2.1e-16 / 6.7e-16 | 1.6e-16 / 1.2e-15 |
| VRR_G_F | 47247.1 ± 175.1 | 8511.2 ± 119.4 | 8238.6 ± 571.8 | 5.55 ± 0.08 | **5.73** ± 0.40 | 1.03 ± 0.07 | 2.2e-16 / 1.1e-15 | 1.9e-16 / 1.1e-15 |
| VRR_H_D | 40119.5 ± 235.9 | 6621.4 ± 112.7 | 6408.0 ± 176.3 | 6.06 ± 0.11 | **6.26** ± 0.18 | 1.03 ± 0.03 | 1.3e-16 / 8.9e-16 | 2.3e-16 / 1.0e-15 |
| VRR_I_P | 24336.4 ± 37.0 | 4253.5 ± 99.8 | 4234.5 ± 117.1 | 5.72 ± 0.13 | **5.75** ± 0.16 | 1.00 ± 0.04 | 1.6e-16 / 5.3e-16 | 1.2e-16 / 4.4e-16 |
| VRR_J_S | 5541.9 ± 154.1 | 2733.5 ± 59.0 | 2496.3 ± 45.4 | 2.03 ± 0.07 | **2.22** ± 0.07 | 1.10 ± 0.03 | 1.6e-16 / 4.8e-16 | 1.6e-16 / 2.9e-16 |
| VRR_P_I | 12745.3 ± 277.1 | 5311.6 ± 131.3 | 5397.6 ± 133.9 | 2.40 ± 0.08 | **2.36** ± 0.08 | 0.98 ± 0.03 | 2.2e-16 / 5.7e-16 | 1.5e-16 / 4.2e-16 |
| VRR_S_J | 5550.3 ± 149.3 | 2744.1 ± 67.6 | 2514.3 ± 50.1 | 2.02 ± 0.07 | **2.21** ± 0.07 | 1.09 ± 0.03 | 1.5e-16 / 5.5e-16 | 1.6e-16 / 3.9e-16 |
| VRR_D_I | 49682.9 ± 100.1 | 14682.0 ± 367.2 | 14783.4 ± 405.4 | 3.38 ± 0.08 | **3.36** ± 0.09 | 0.99 ± 0.04 | 2.1e-16 / 5.2e-16 | 2.1e-16 / 5.0e-16 |
| VRR_F_H | 81564.0 ± 11475.7 | 22409.6 ± 2185.0 | 17110.0 ± 138.9 | 3.64 ± 0.62 | **4.77** ± 0.67 | 1.31 ± 0.13 | 4.1e-16 / 6.4e-16 | 1.6e-16 / 1.3e-15 |
| VRR_G_G | 90857.7 ± 1273.4 | 17533.8 ± 386.8 | 15006.0 ± 474.5 | 5.18 ± 0.14 | **6.05** ± 0.21 | 1.17 ± 0.05 | 2.1e-16 / 9.0e-16 | 3.1e-16 / 1.4e-15 |
| VRR_H_F | 87578.4 ± 194.6 | 13159.7 ± 222.1 | 12407.4 ± 409.6 | 6.66 ± 0.11 | **7.06** ± 0.23 | 1.06 ± 0.04 | 3.1e-16 / 1.4e-15 | 1.8e-16 / 1.8e-15 |
| VRR_I_D | 78092.8 ± 6750.5 | 9400.3 ± 191.7 | 8983.8 ± 125.2 | 8.31 ± 0.74 | **8.69** ± 0.76 | 1.05 ± 0.03 | 2.2e-16 / 1.1e-15 | 2.9e-16 / 1.0e-15 |
| VRR_J_P | 41060.7 ± 101.8 | 6265.9 ± 120.8 | 5876.5 ± 146.3 | 6.55 ± 0.13 | **6.99** ± 0.17 | 1.07 ± 0.03 | 2.3e-16 / 6.6e-16 | 1.6e-16 / 6.0e-16 |
| VRR_K_S | 9003.1 ± 184.3 | 4128.6 ± 53.0 | 3690.9 ± 85.4 | 2.18 ± 0.05 | **2.44** ± 0.08 | 1.12 ± 0.03 | 1.9e-16 / 3.9e-16 | 1.9e-16 / 3.3e-16 |
| VRR_P_J | 27106.5 ± 101.4 | 7631.3 ± 235.5 | 8440.5 ± 1729.3 | 3.55 ± 0.11 | **3.21** ± 0.66 | 0.90 ± 0.19 | 2.7e-16 / 5.9e-16 | 2.3e-16 / 4.1e-16 |
| VRR_S_K | 8860.6 ± 258.2 | 4113.8 ± 41.3 | 3904.0 ± 52.6 | 2.15 ± 0.07 | **2.27** ± 0.07 | 1.05 ± 0.02 | 1.8e-16 / 4.4e-16 | 3.2e-16 / 4.5e-16 |
| HRR_P_P | 223.0 ± 10.9 | 204.1 ± 7.4 | 201.9 ± 9.4 | 1.09 ± 0.07 | **1.10** ± 0.07 | 1.01 ± 0.06 | 2.1e-16 / 2.5e-16 | 1.7e-16 / 2.5e-16 |
| HRR_D_P | 471.4 ± 6.8 | 407.9 ± 8.9 | 409.2 ± 10.7 | 1.16 ± 0.03 | **1.15** ± 0.03 | 1.00 ± 0.03 | 2.3e-16 / 2.7e-16 | 1.9e-16 / 3.0e-16 |
| HRR_P_D | 476.7 ± 23.7 | 403.8 ± 1.3 | 404.7 ± 4.9 | 1.18 ± 0.06 | **1.18** ± 0.06 | 1.00 ± 0.01 | 2.0e-16 / 6.2e-16 | 1.2e-16 / 4.6e-16 |
| HRR_D_D | 1929.0 ± 66.8 | 1083.5 ± 128.3 | 951.1 ± 48.7 | 1.78 ± 0.22 | **2.03** ± 0.13 | 1.14 ± 0.15 | 1.6e-16 / 6.2e-16 | 1.2e-16 / 5.0e-16 |
| HRR_F_P | 1224.1 ± 40.7 | 826.3 ± 26.1 | 842.7 ± 18.2 | 1.48 ± 0.07 | **1.45** ± 0.06 | 0.98 ± 0.04 | 1.6e-16 / 3.9e-16 | 1.2e-16 / 3.1e-16 |
| HRR_P_F | 1215.2 ± 35.1 | 837.4 ± 31.3 | 830.0 ± 37.2 | 1.45 ± 0.07 | **1.46** ± 0.08 | 1.01 ± 0.06 | 2.3e-16 / 4.8e-16 | 1.3e-16 / 3.2e-16 |
| HRR_D_F | 3569.0 ± 98.9 | 2287.6 ± 67.7 | 2038.4 ± 73.3 | 1.56 ± 0.06 | **1.75** ± 0.08 | 1.12 ± 0.05 | 3.0e-16 / 1.1e-15 | 1.7e-16 / 9.9e-16 |
| HRR_F_D | 3581.4 ± 169.9 | 2276.9 ± 29.3 | 2088.2 ± 66.1 | 1.57 ± 0.08 | **1.72** ± 0.10 | 1.09 ± 0.04 | 1.7e-16 / 7.6e-16 | 2.1e-16 / 6.8e-16 |
| HRR_G_P | 2603.4 ± 48.2 | 1664.9 ± 27.1 | 1662.9 ± 41.1 | 1.56 ± 0.04 | **1.57** ± 0.05 | 1.00 ± 0.03 | 2.3e-16 / 6.1e-16 | 2.7e-16 / 3.2e-16 |
| HRR_P_G | 2631.0 ± 106.5 | 1693.4 ± 51.1 | 1675.3 ± 47.4 | 1.55 ± 0.08 | **1.57** ± 0.08 | 1.01 ± 0.04 | 2.2e-16 / 6.8e-16 | 1.3e-16 / 3.8e-16 |
| HRR_D_G | 6910.0 ± 82.8 | 4595.2 ± 80.4 | 3815.7 ± 146.8 | 1.50 ± 0.03 | **1.81** ± 0.07 | 1.20 ± 0.05 | 2.3e-16 / 1.2e-15 | 2.8e-16 / 9.7e-16 |
| HRR_F_F | 8122.6 ± 117.3 | 5278.8 ± 228.7 | 4178.6 ± 202.6 | 1.54 ± 0.07 | **1.94** ± 0.10 | 1.26 ± 0.08 | 1.6e-16 / 1.2e-15 | 1.7e-16 / 1.4e-15 |
| HRR_G_D | 6805.6 ± 55.9 | 4387.6 ± 56.0 | 3904.0 ± 226.7 | 1.55 ± 0.02 | **1.74** ± 0.10 | 1.12 ± 0.07 | 1.6e-16 / 1.1e-15 | 2.4e-16 / 1.1e-15 |
| HRR_H_P | 4884.5 ± 50.5 | 2953.3 ± 74.0 | 2820.5 ± 62.6 | 1.65 ± 0.04 | **1.73** ± 0.04 | 1.05 ± 0.04 | 1.6e-16 / 5.9e-16 | 1.6e-16 / 4.3e-16 |
| HRR_P_H | 5155.1 ± 138.3 | 3075.4 ± 92.0 | 2964.2 ± 68.7 | 1.68 ± 0.07 | **1.74** ± 0.06 | 1.04 ± 0.04 | 4.1e-16 / 5.0e-16 | 1.4e-16 / 3.1e-16 |
| HRR_D_H | 11981.2 ± 146.0 | 7545.5 ± 112.3 | 6696.3 ± 1116.3 | 1.59 ± 0.03 | **1.79** ± 0.30 | 1.13 ± 0.19 | 2.1e-16 / 1.2e-15 | 1.9e-16 / 8.6e-16 |
| HRR_F_G | 18339.8 ± 302.8 | 9505.5 ± 64.4 | 6185.0 ± 166.3 | 1.93 ± 0.03 | **2.97** ± 0.09 | 1.54 ± 0.04 | 2.5e-16 / 4.4e-15 | 2.1e-16 / 2.3e-15 |
| HRR_G_F | 19454.3 ± 425.0 | 8823.5 ± 114.0 | 6669.9 ± 133.0 | 2.20 ± 0.06 | **2.92** ± 0.09 | 1.32 ± 0.03 | 2.9e-16 / 2.0e-15 | 2.6e-16 / 1.4e-15 |
| HRR_H_D | 12020.7 ± 163.0 | 7445.7 ± 275.7 | 6396.2 ± 409.4 | 1.61 ± 0.06 | **1.88** ± 0.12 | 1.16 ± 0.09 | 2.0e-16 / 1.3e-15 | 1.9e-16 / 9.5e-16 |
| HRR_I_P | 8254.6 ± 129.2 | 4811.3 ± 204.7 | 4540.5 ± 164.2 | 1.72 ± 0.08 | **1.82** ± 0.07 | 1.06 ± 0.06 | 2.5e-16 / 7.2e-16 | 1.3e-16 / 6.3e-16 |
| HRR_P_I | 8764.1 ± 72.2 | 4697.5 ± 219.5 | 4649.0 ± 165.5 | 1.87 ± 0.09 | **1.89** ± 0.07 | 1.01 ± 0.06 | 2.3e-16 / 7.5e-16 | 1.5e-16 / 4.2e-16 |
| HRR_D_I | 24369.5 ± 207.8 | 12404.2 ± 1176.6 | 8309.3 ± 168.5 | 1.96 ± 0.19 | **2.93** ± 0.06 | 1.49 ± 0.14 | 3.1e-16 / 9.4e-16 | 2.4e-16 / 9.2e-16 |
| HRR_F_H | 29718.5 ± 181.5 | 15879.3 ± 179.1 | 9681.0 ± 104.6 | 1.87 ± 0.02 | **3.07** ± 0.04 | 1.64 ± 0.03 | 3.5e-16 / 2.5e-15 | 2.6e-16 / 2.7e-15 |
| HRR_G_G | 32530.2 ± 251.3 | 19662.3 ± 2429.9 | 9985.6 ± 180.0 | 1.65 ± 0.20 | **3.26** ± 0.06 | 1.97 ± 0.25 | 1.7e-16 / 2.3e-15 | 1.7e-16 / 1.8e-15 |
| HRR_H_F | 30327.5 ± 331.0 | 15970.6 ± 139.0 | 9688.3 ± 238.8 | 1.90 ± 0.03 | **3.13** ± 0.08 | 1.65 ± 0.04 | 2.0e-16 / 2.2e-15 | 2.0e-16 / 1.6e-15 |
| HRR_I_D | 24765.1 ± 240.8 | 11548.1 ± 454.1 | 10065.2 ± 325.7 | 2.14 ± 0.09 | **2.46** ± 0.08 | 1.15 ± 0.06 | 2.1e-16 / 1.1e-15 | 2.1e-16 / 1.1e-15 |
| HRR_J_P | 13400.4 ± 155.3 | 7796.3 ± 97.9 | 6833.4 ± 109.7 | 1.72 ± 0.03 | **1.96** ± 0.04 | 1.14 ± 0.02 | 2.4e-16 / 5.1e-16 | 1.9e-16 / 4.6e-16 |
| HRR_P_J | 14060.4 ± 222.2 | 7385.6 ± 61.4 | 6635.4 ± 178.4 | 1.90 ± 0.03 | **2.12** ± 0.07 | 1.11 ± 0.03 | 2.5e-16 / 6.2e-16 | 2.0e-16 / 4.1e-16 |

##### GCC 15.2.1, double, nprim = 10

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 1058.4 ± 87.5 | 1118.9 ± 61.8 | 1048.3 ± 38.6 | 0.95 ± 0.09 | **1.01** ± 0.09 | 1.07 ± 0.07 | 2.5e-16 / 2.9e-16 | 2.5e-16 / 2.9e-16 |
| VRR_S_P | 1047.2 ± 65.5 | 1116.8 ± 44.3 | 1098.6 ± 61.8 | 0.94 ± 0.07 | **0.95** ± 0.08 | 1.02 ± 0.07 | 2.7e-16 / 2.5e-16 | 2.7e-16 / 2.5e-16 |
| VRR_D_S | 2102.6 ± 271.9 | 1985.6 ± 187.9 | 1979.1 ± 181.4 | 1.06 ± 0.17 | **1.06** ± 0.17 | 1.00 ± 0.13 | 2.2e-16 / 3.7e-16 | 2.2e-16 / 3.7e-16 |
| VRR_P_P | 2342.2 ± 114.3 | 2550.5 ± 251.0 | 2135.7 ± 195.0 | 0.92 ± 0.10 | **1.10** ± 0.11 | 1.19 ± 0.16 | 4.1e-16 / 3.0e-16 | 2.7e-16 / 4.5e-16 |
| VRR_S_D | 2084.4 ± 129.1 | 1549.0 ± 124.1 | 1557.6 ± 239.0 | 1.35 ± 0.14 | **1.34** ± 0.22 | 0.99 ± 0.17 | 3.8e-16 / 2.2e-16 | 3.8e-16 / 2.2e-16 |
| VRR_D_P | 3926.0 ± 334.8 | 3175.7 ± 266.5 | 3151.9 ± 191.6 | 1.24 ± 0.15 | **1.25** ± 0.13 | 1.01 ± 0.10 | 2.1e-16 / 3.4e-16 | 2.1e-16 / 4.1e-16 |
| VRR_F_S | 2567.1 ± 290.0 | 2503.7 ± 306.2 | 2348.5 ± 238.8 | 1.03 ± 0.17 | **1.09** ± 0.17 | 1.07 ± 0.17 | 2.7e-16 / 2.5e-16 | 2.7e-16 / 2.2e-16 |
| VRR_P_D | 3456.0 ± 178.3 | 3179.0 ± 297.7 | 3412.5 ± 543.9 | 1.09 ± 0.12 | **1.01** ± 0.17 | 0.93 ± 0.17 | 1.9e-16 / 3.0e-16 | 2.4e-16 / 2.9e-16 |
| VRR_S_F | 2760.7 ± 353.3 | 2513.5 ± 225.4 | 2455.4 ± 187.7 | 1.10 ± 0.17 | **1.12** ± 0.17 | 1.02 ± 0.12 | 2.6e-16 / 3.0e-16 | 3.4e-16 / 3.0e-16 |
| VRR_D_D | 14415.6 ± 646.7 | 6375.8 ± 104.3 | 6093.8 ± 172.5 | 2.26 ± 0.11 | **2.37** ± 0.13 | 1.05 ± 0.03 | 2.7e-16 / 3.8e-16 | 3.8e-16 / 3.8e-16 |
| VRR_F_P | 12547.4 ± 946.6 | 5060.2 ± 321.0 | 5131.2 ± 125.5 | 2.48 ± 0.24 | **2.45** ± 0.19 | 0.99 ± 0.07 | 2.7e-16 / 3.6e-16 | 2.0e-16 / 2.8e-16 |
| VRR_G_S | 4643.6 ± 221.8 | 3858.8 ± 649.6 | 3562.0 ± 488.1 | 1.20 ± 0.21 | **1.30** ± 0.19 | 1.08 ± 0.24 | 2.4e-16 / 2.4e-16 | 2.5e-16 / 3.5e-16 |
| VRR_P_F | 11524.4 ± 491.8 | 5453.8 ± 79.3 | 5451.1 ± 102.4 | 2.11 ± 0.10 | **2.11** ± 0.10 | 1.00 ± 0.02 | 3.4e-16 / 3.2e-16 | 2.7e-16 / 3.2e-16 |
| VRR_S_G | 5037.0 ± 609.9 | 4015.0 ± 969.8 | 3362.4 ± 215.5 | 1.25 ± 0.34 | **1.50** ± 0.21 | 1.19 ± 0.30 | 3.8e-16 / 3.2e-16 | 2.9e-16 / 3.1e-16 |
| VRR_D_F | 36081.9 ± 1183.3 | 14139.3 ± 247.1 | 13519.2 ± 247.8 | 2.55 ± 0.09 | **2.67** ± 0.10 | 1.05 ± 0.03 | 2.8e-16 / 4.7e-16 | 4.3e-16 / 3.7e-16 |
| VRR_F_D | 38957.1 ± 1187.4 | 12415.8 ± 321.3 | 11249.7 ± 367.2 | 3.14 ± 0.13 | **3.46** ± 0.15 | 1.10 ± 0.05 | 2.9e-16 / 3.9e-16 | 4.8e-16 / 5.1e-16 |
| VRR_G_P | 30920.1 ± 1615.2 | 9582.8 ± 394.5 | 9051.6 ± 484.1 | 3.23 ± 0.21 | **3.42** ± 0.26 | 1.06 ± 0.07 | 2.7e-16 / 4.6e-16 | 2.7e-16 / 3.4e-16 |
| VRR_H_S | 8518.2 ± 345.8 | 6811.6 ± 431.5 | 6144.6 ± 263.1 | 1.25 ± 0.09 | **1.39** ± 0.08 | 1.11 ± 0.08 | 2.5e-16 / 2.1e-16 | 3.2e-16 / 2.8e-16 |
| VRR_P_G | 26765.4 ± 308.5 | 10147.0 ± 314.5 | 9717.6 ± 200.6 | 2.64 ± 0.09 | **2.75** ± 0.07 | 1.04 ± 0.04 | 3.2e-16 / 4.0e-16 | 3.5e-16 / 4.0e-16 |
| VRR_S_H | 9371.4 ± 150.8 | 6766.1 ± 168.3 | 6109.4 ± 526.5 | 1.39 ± 0.04 | **1.53** ± 0.13 | 1.11 ± 0.10 | 3.4e-16 / 4.4e-16 | 3.4e-16 / 4.0e-16 |
| VRR_D_G | 66832.4 ± 1675.4 | 33440.6 ± 2435.8 | 30625.2 ± 1701.1 | 2.00 ± 0.15 | **2.18** ± 0.13 | 1.09 ± 0.10 | 2.2e-16 / 4.0e-16 | 2.4e-16 / 3.5e-16 |
| VRR_F_F | 95076.2 ± 9913.6 | 30025.7 ± 1342.8 | 27335.1 ± 485.5 | 3.17 ± 0.36 | **3.48** ± 0.37 | 1.10 ± 0.05 | 1.9e-16 / 5.8e-16 | 2.1e-16 / 3.2e-16 |
| VRR_G_D | 86751.0 ± 14380.2 | 26002.7 ± 2162.8 | 23356.8 ± 659.5 | 3.34 ± 0.62 | **3.71** ± 0.62 | 1.11 ± 0.10 | 1.5e-16 / 5.5e-16 | 2.9e-16 / 4.4e-16 |
| VRR_H_P | 51248.4 ± 1092.4 | 14852.5 ± 166.9 | 15038.1 ± 496.7 | 3.45 ± 0.08 | **3.41** ± 0.13 | 0.99 ± 0.03 | 2.1e-16 / 4.1e-16 | 2.2e-16 / 4.0e-16 |
| VRR_I_S | 17887.7 ± 909.6 | 9684.0 ± 167.4 | 9751.5 ± 385.7 | 1.85 ± 0.10 | **1.83** ± 0.12 | 0.99 ± 0.04 | 1.9e-16 / 2.1e-16 | 2.1e-16 / 2.3e-16 |
| VRR_P_H | 41369.5 ± 838.2 | 17239.5 ± 840.4 | 16106.3 ± 376.3 | 2.40 ± 0.13 | **2.57** ± 0.08 | 1.07 ± 0.06 | 2.6e-16 / 5.0e-16 | 1.7e-16 / 4.3e-16 |
| VRR_S_I | 17488.8 ± 1189.1 | 10027.8 ± 320.6 | 10572.3 ± 641.8 | 1.74 ± 0.13 | **1.65** ± 0.15 | 0.95 ± 0.07 | 1.5e-16 / 3.6e-16 | 1.6e-16 / 3.8e-16 |
| VRR_D_H | 144590.0 ± 1608.8 | 60081.7 ± 1671.1 | 62075.1 ± 1503.9 | 2.41 ± 0.07 | **2.33** ± 0.06 | 0.97 ± 0.04 | 2.8e-16 / 3.7e-16 | 3.1e-16 / 4.8e-16 |
| VRR_F_G | 199855.8 ± 1853.5 | 44250.1 ± 2147.7 | 41218.2 ± 3096.7 | 4.52 ± 0.22 | **4.85** ± 0.37 | 1.07 ± 0.10 | 1.5e-16 / 6.9e-16 | 3.9e-16 / 3.6e-16 |
| VRR_G_F | 246136.4 ± 1326.2 | 37524.7 ± 704.7 | 37853.8 ± 3568.6 | 6.56 ± 0.13 | **6.50** ± 0.61 | 0.99 ± 0.10 | 2.2e-16 / 4.3e-16 | 2.6e-16 / 4.6e-16 |
| VRR_H_D | 215790.9 ± 1392.2 | 38097.9 ± 1158.8 | 36482.0 ± 1686.9 | 5.66 ± 0.18 | **5.91** ± 0.28 | 1.04 ± 0.06 | 2.3e-16 / 5.9e-16 | 2.0e-16 / 5.7e-16 |
| VRR_I_P | 125700.2 ± 1228.2 | 25676.6 ± 2584.0 | 25137.1 ± 757.8 | 4.90 ± 0.49 | **5.00** ± 0.16 | 1.02 ± 0.11 | 1.7e-16 / 5.0e-16 | 2.5e-16 / 4.0e-16 |
| VRR_J_S | 30306.2 ± 1862.0 | 15354.4 ± 222.9 | 15032.6 ± 1259.8 | 1.97 ± 0.12 | **2.02** ± 0.21 | 1.02 ± 0.09 | 1.6e-16 / 2.5e-16 | 2.4e-16 / 2.1e-16 |
| VRR_P_I | 68912.3 ± 1491.3 | 30250.7 ± 1336.1 | 31465.5 ± 2796.1 | 2.28 ± 0.11 | **2.19** ± 0.20 | 0.96 ± 0.10 | 2.4e-16 / 3.8e-16 | 2.1e-16 / 6.6e-16 |
| VRR_S_J | 31332.2 ± 1145.5 | 15522.1 ± 390.4 | 14779.4 ± 110.0 | 2.02 ± 0.09 | **2.12** ± 0.08 | 1.05 ± 0.03 | 1.7e-16 / 4.3e-16 | 1.7e-16 / 4.8e-16 |
| VRR_D_I | 249144.0 ± 344.5 | 76129.2 ± 9795.1 | 62941.5 ± 972.8 | 3.27 ± 0.42 | **3.96** ± 0.06 | 1.21 ± 0.16 | 2.5e-16 / 4.8e-16 | 3.3e-16 / 5.0e-16 |
| VRR_F_H | 395146.3 ± 12085.9 | 87939.3 ± 10520.7 | 71093.0 ± 6556.4 | 4.49 ± 0.55 | **5.56** ± 0.54 | 1.24 ± 0.19 | 1.8e-16 / 5.2e-16 | 3.7e-16 / 4.6e-16 |
| VRR_G_G | 440056.6 ± 1093.2 | 73651.1 ± 3063.3 | 67918.8 ± 2222.2 | 5.97 ± 0.25 | **6.48** ± 0.21 | 1.08 ± 0.06 | 2.7e-16 / 5.2e-16 | 2.7e-16 / 4.8e-16 |
| VRR_H_F | 444720.6 ± 1690.7 | 55974.2 ± 2642.9 | 58353.2 ± 3305.4 | 7.95 ± 0.38 | **7.62** ± 0.43 | 0.96 ± 0.07 | 1.8e-16 / 6.6e-16 | 2.8e-16 / 7.3e-16 |
| VRR_I_D | 415562.7 ± 59081.1 | 44317.0 ± 2939.0 | 44610.8 ± 1686.8 | 9.38 ± 1.47 | **9.32** ± 1.37 | 0.99 ± 0.08 | 1.3e-16 / 6.2e-16 | 3.4e-16 / 7.1e-16 |
| VRR_J_P | 209203.3 ± 353.3 | 36783.4 ± 3330.0 | 35920.2 ± 1450.4 | 5.69 ± 0.51 | **5.82** ± 0.24 | 1.02 ± 0.10 | 3.8e-16 / 4.4e-16 | 2.3e-16 / 4.6e-16 |
| VRR_K_S | 49249.9 ± 750.1 | 22956.5 ± 225.3 | 21000.6 ± 229.8 | 2.15 ± 0.04 | **2.35** ± 0.04 | 1.09 ± 0.02 | 1.7e-16 / 3.2e-16 | 2.9e-16 / 3.2e-16 |
| VRR_P_J | 144328.5 ± 951.7 | 43080.8 ± 3222.6 | 42426.6 ± 732.3 | 3.35 ± 0.25 | **3.40** ± 0.06 | 1.02 ± 0.08 | 2.1e-16 / 4.3e-16 | 2.1e-16 / 4.1e-16 |
| VRR_S_K | 51146.8 ± 1112.5 | 23091.4 ± 699.7 | 21462.1 ± 341.5 | 2.21 ± 0.08 | **2.38** ± 0.06 | 1.08 ± 0.04 | 1.7e-16 / 6.1e-16 | 1.7e-16 / 5.1e-16 |
| HRR_P_P | 2248.5 ± 148.6 | 1992.8 ± 96.9 | 1982.0 ± 277.4 | 1.13 ± 0.09 | **1.13** ± 0.18 | 1.01 ± 0.15 | 2.4e-16 / 5.9e-16 | 2.7e-16 / 4.0e-16 |
| HRR_D_P | 3523.5 ± 165.0 | 3095.5 ± 246.6 | 2917.6 ± 241.3 | 1.14 ± 0.11 | **1.21** ± 0.11 | 1.06 ± 0.12 | 2.2e-16 / 5.3e-16 | 2.1e-16 / 4.6e-16 |
| HRR_P_D | 3337.1 ± 214.0 | 3053.7 ± 223.0 | 2960.3 ± 114.3 | 1.09 ± 0.11 | **1.13** ± 0.08 | 1.03 ± 0.09 | 4.4e-16 / 1.5e-15 | 2.4e-16 / 1.3e-15 |
| HRR_D_D | 9664.0 ± 203.1 | 5745.2 ± 99.9 | 5698.8 ± 67.5 | 1.68 ± 0.05 | **1.70** ± 0.04 | 1.01 ± 0.02 | 3.0e-16 / 4.8e-16 | 3.0e-16 / 6.0e-16 |
| HRR_F_P | 6945.6 ± 235.8 | 4947.8 ± 74.4 | 5171.1 ± 59.0 | 1.40 ± 0.05 | **1.34** ± 0.05 | 0.96 ± 0.02 | 2.6e-16 / 6.7e-16 | 2.6e-16 / 6.0e-16 |
| HRR_P_F | 6788.1 ± 337.4 | 4924.2 ± 175.9 | 4825.9 ± 125.1 | 1.38 ± 0.08 | **1.41** ± 0.08 | 1.02 ± 0.05 | 3.3e-16 / 1.1e-15 | 2.9e-16 / 8.2e-16 |
| HRR_D_F | 21154.0 ± 1317.1 | 8828.8 ± 146.3 | 8634.9 ± 199.0 | 2.40 ± 0.15 | **2.45** ± 0.16 | 1.02 ± 0.03 | 4.2e-16 / 3.3e-15 | 4.1e-16 / 1.8e-15 |
| HRR_F_D | 21363.9 ± 540.8 | 8707.5 ± 79.6 | 8680.5 ± 145.3 | 2.45 ± 0.07 | **2.46** ± 0.07 | 1.00 ± 0.02 | 3.4e-16 / 8.7e-16 | 3.4e-16 / 5.5e-16 |
| HRR_G_P | 14675.1 ± 369.0 | 7897.2 ± 97.4 | 8317.7 ± 254.6 | 1.86 ± 0.05 | **1.76** ± 0.07 | 0.95 ± 0.03 | 2.7e-16 / 7.8e-16 | 2.7e-16 / 5.1e-16 |
| HRR_P_G | 14773.7 ± 418.6 | 8024.4 ± 213.4 | 7863.5 ± 229.2 | 1.84 ± 0.07 | **1.88** ± 0.08 | 1.02 ± 0.04 | 3.0e-16 / 1.1e-15 | 3.5e-16 / 6.4e-16 |
| HRR_D_G | 33167.4 ± 810.2 | 15208.1 ± 226.8 | 14580.7 ± 342.8 | 2.18 ± 0.06 | **2.27** ± 0.08 | 1.04 ± 0.03 | 3.5e-16 / 1.7e-15 | 2.3e-16 / 2.1e-15 |
| HRR_F_F | 36848.7 ± 841.7 | 18629.7 ± 1553.0 | 17260.0 ± 1507.5 | 1.98 ± 0.17 | **2.13** ± 0.19 | 1.08 ± 0.13 | 1.9e-16 / 7.9e-16 | 2.1e-16 / 6.1e-16 |
| HRR_G_D | 33737.7 ± 662.0 | 15280.0 ± 384.7 | 13846.6 ± 381.7 | 2.21 ± 0.07 | **2.44** ± 0.08 | 1.10 ± 0.04 | 3.0e-16 / 7.8e-16 | 2.3e-16 / 1.1e-15 |
| HRR_H_P | 29823.9 ± 1213.9 | 12814.0 ± 160.2 | 12210.0 ± 306.5 | 2.33 ± 0.10 | **2.44** ± 0.12 | 1.05 ± 0.03 | 2.3e-16 / 7.5e-16 | 2.2e-16 / 4.3e-16 |
| HRR_P_H | 31896.1 ± 1446.8 | 13165.4 ± 340.6 | 12848.0 ± 267.7 | 2.42 ± 0.13 | **2.48** ± 0.12 | 1.02 ± 0.03 | 2.2e-16 / 8.6e-16 | 1.7e-16 / 5.8e-16 |
| HRR_D_H | 51981.1 ± 1017.2 | 29017.5 ± 2879.4 | 26151.1 ± 2100.3 | 1.79 ± 0.18 | **1.99** ± 0.16 | 1.11 ± 0.14 | 3.6e-16 / 1.6e-15 | 2.7e-16 / 1.3e-15 |
| HRR_F_G | 63672.5 ± 1045.5 | 29514.1 ± 2403.8 | 24726.1 ± 1492.9 | 2.16 ± 0.18 | **2.58** ± 0.16 | 1.19 ± 0.12 | 4.0e-16 / 4.9e-15 | 4.0e-16 / 4.2e-15 |
| HRR_G_F | 66337.6 ± 1564.6 | 29953.6 ± 2860.4 | 24381.5 ± 989.5 | 2.21 ± 0.22 | **2.72** ± 0.13 | 1.23 ± 0.13 | 2.2e-16 / 8.6e-16 | 2.2e-16 / 9.6e-16 |
| HRR_H_D | 49304.2 ± 1211.7 | 28726.9 ± 3318.9 | 23615.0 ± 1626.4 | 1.72 ± 0.20 | **2.09** ± 0.15 | 1.22 ± 0.16 | 3.1e-16 / 1.1e-15 | 2.0e-16 / 7.2e-16 |
| HRR_I_P | 42624.4 ± 589.8 | 20728.3 ± 478.9 | 18327.1 ± 483.0 | 2.06 ± 0.06 | **2.33** ± 0.07 | 1.13 ± 0.04 | 2.5e-16 / 7.9e-16 | 2.5e-16 / 5.6e-16 |
| HRR_P_I | 44009.0 ± 1204.6 | 20778.5 ± 474.4 | 18970.0 ± 263.8 | 2.12 ± 0.08 | **2.32** ± 0.07 | 1.10 ± 0.03 | 3.5e-16 / 7.2e-16 | 2.1e-16 / 6.6e-16 |
| HRR_D_I | 86668.2 ± 988.8 | 40619.2 ± 5886.2 | 33436.3 ± 1891.6 | 2.13 ± 0.31 | **2.59** ± 0.15 | 1.21 ± 0.19 | 2.5e-16 / 1.7e-15 | 2.3e-16 / 8.1e-16 |
| HRR_F_H | 98328.4 ± 1390.4 | 39328.6 ± 2746.1 | 28483.2 ± 2586.0 | 2.50 ± 0.18 | **3.45** ± 0.32 | 1.38 ± 0.16 | 2.3e-16 / 3.5e-15 | 2.5e-16 / 2.4e-15 |
| HRR_G_G | 107075.3 ± 1102.6 | 42196.1 ± 3384.6 | 28128.3 ± 639.9 | 2.54 ± 0.21 | **3.81** ± 0.10 | 1.50 ± 0.13 | 1.9e-16 / 8.8e-16 | 1.2e-16 / 9.9e-16 |
| HRR_H_F | 98490.4 ± 975.0 | 40693.4 ± 2413.6 | 30656.9 ± 1723.6 | 2.42 ± 0.15 | **3.21** ± 0.18 | 1.33 ± 0.11 | 3.5e-16 / 1.4e-15 | 2.3e-16 / 8.4e-16 |
| HRR_I_D | 85871.8 ± 323.3 | 38515.0 ± 2277.7 | 33448.2 ± 823.2 | 2.23 ± 0.13 | **2.57** ± 0.06 | 1.15 ± 0.07 | 2.1e-16 / 1.2e-15 | 2.6e-16 / 1.1e-15 |
| HRR_J_P | 67753.6 ± 1657.0 | 35082.3 ± 2990.3 | 30604.6 ± 2185.9 | 1.93 ± 0.17 | **2.21** ± 0.17 | 1.15 ± 0.13 | 2.1e-16 / 7.4e-16 | 2.3e-16 / 4.6e-16 |
| HRR_P_J | 68496.2 ± 725.2 | 32019.1 ± 1443.9 | 31548.9 ± 2568.4 | 2.14 ± 0.10 | **2.17** ± 0.18 | 1.01 ± 0.09 | 2.1e-16 / 1.1e-15 | 2.1e-16 / 4.1e-16 |

##### GCC 15.2.1, float, nprim = 1

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 25.8 ± 1.4 | 24.4 ± 1.2 | 24.6 ± 0.9 | 1.06 ± 0.08 | **1.05** ± 0.07 | 0.99 ± 0.06 | 4.3e-08 / 2.0e-08 | 4.3e-08 / 2.0e-08 |
| VRR_S_P | 24.8 ± 1.9 | 23.2 ± 1.1 | 23.5 ± 1.0 | 1.07 ± 0.10 | **1.05** ± 0.09 | 0.99 ± 0.06 | 4.7e-08 / 7.9e-08 | 4.7e-08 / 7.9e-08 |
| VRR_D_S | 34.1 ± 1.6 | 34.7 ± 1.6 | 34.7 ± 1.5 | 0.98 ± 0.06 | **0.98** ± 0.06 | 1.00 ± 0.06 | 5.8e-08 / 4.3e-08 | 8.6e-08 / 4.3e-08 |
| VRR_P_P | 48.3 ± 3.3 | 38.6 ± 1.8 | 38.4 ± 1.9 | 1.25 ± 0.10 | **1.26** ± 0.11 | 1.00 ± 0.07 | 6.2e-08 / 1.5e-07 | 5.5e-08 / 8.2e-08 |
| VRR_S_D | 32.7 ± 2.3 | 32.3 ± 2.0 | 33.6 ± 2.4 | 1.01 ± 0.09 | **0.97** ± 0.10 | 0.96 ± 0.09 | 8.3e-08 / 1.5e-07 | 6.3e-08 / 9.1e-08 |
| VRR_D_P | 149.1 ± 2.4 | 94.7 ± 1.5 | 94.1 ± 0.7 | 1.57 ± 0.04 | **1.58** ± 0.03 | 1.01 ± 0.02 | 6.9e-08 / 1.4e-07 | 7.3e-08 / 9.2e-08 |
| VRR_F_S | 80.3 ± 3.3 | 73.6 ± 4.3 | 71.6 ± 2.0 | 1.09 ± 0.08 | **1.12** ± 0.06 | 1.03 ± 0.07 | 6.0e-08 / 7.0e-08 | 5.9e-08 / 7.0e-08 |
| VRR_P_D | 143.9 ± 9.3 | 104.5 ± 2.0 | 105.0 ± 2.0 | 1.38 ± 0.09 | **1.37** ± 0.09 | 1.00 ± 0.03 | 6.9e-08 / 1.9e-07 | 7.5e-08 / 1.1e-07 |
| VRR_S_F | 78.4 ± 1.7 | 70.6 ± 2.4 | 70.6 ± 2.0 | 1.11 ± 0.04 | **1.11** ± 0.04 | 1.00 ± 0.04 | 1.1e-07 / 1.5e-07 | 1.1e-07 / 1.5e-07 |
| VRR_D_D | 607.3 ± 20.8 | 251.0 ± 1.2 | 238.5 ± 3.6 | 2.42 ± 0.08 | **2.55** ± 0.10 | 1.05 ± 0.02 | 8.4e-08 / 1.4e-07 | 1.2e-07 / 1.3e-07 |
| VRR_F_P | 514.3 ± 41.0 | 189.3 ± 1.9 | 185.8 ± 2.5 | 2.72 ± 0.22 | **2.77** ± 0.22 | 1.02 ± 0.02 | 6.9e-08 / 8.3e-08 | 6.1e-08 / 7.9e-08 |
| VRR_G_S | 173.2 ± 2.9 | 145.1 ± 5.3 | 138.9 ± 5.2 | 1.19 ± 0.05 | **1.25** ± 0.05 | 1.05 ± 0.06 | 7.5e-08 / 9.1e-08 | 6.1e-08 / 9.1e-08 |
| VRR_P_F | 435.4 ± 22.7 | 225.7 ± 17.7 | 225.5 ± 14.3 | 1.93 ± 0.18 | **1.93** ± 0.16 | 1.00 ± 0.10 | 8.3e-08 / 1.6e-07 | 9.8e-08 / 2.0e-07 |
| VRR_S_G | 171.2 ± 1.1 | 139.3 ± 1.2 | 135.0 ± 2.8 | 1.23 ± 0.01 | **1.27** ± 0.03 | 1.03 ± 0.02 | 9.3e-08 / 1.7e-07 | 6.4e-08 / 2.1e-07 |
| VRR_D_F | 1486.9 ± 32.9 | 625.9 ± 5.4 | 684.5 ± 15.2 | 2.38 ± 0.06 | **2.17** ± 0.07 | 0.91 ± 0.02 | 1.1e-07 / 2.7e-07 | 1.2e-07 / 1.7e-07 |
| VRR_F_D | 1609.7 ± 33.0 | 508.9 ± 14.3 | 491.6 ± 30.7 | 3.16 ± 0.11 | **3.27** ± 0.22 | 1.04 ± 0.07 | 1.0e-07 / 1.3e-07 | 1.0e-07 / 1.2e-07 |
| VRR_G_P | 1174.8 ± 28.6 | 351.4 ± 7.0 | 339.8 ± 2.9 | 3.34 ± 0.11 | **3.46** ± 0.09 | 1.03 ± 0.02 | 8.2e-08 / 6.1e-08 | 8.2e-08 / 1.7e-07 |
| VRR_H_S | 381.9 ± 6.0 | 260.3 ± 1.3 | 246.0 ± 0.9 | 1.47 ± 0.02 | **1.55** ± 0.02 | 1.06 ± 0.01 | 6.0e-08 / 1.2e-07 | 6.0e-08 / 7.1e-08 |
| VRR_P_G | 970.8 ± 38.2 | 506.9 ± 9.8 | 492.0 ± 7.0 | 1.92 ± 0.08 | **1.97** ± 0.08 | 1.03 ± 0.02 | 8.7e-08 / 2.5e-07 | 1.3e-07 / 1.5e-07 |
| VRR_S_H | 394.7 ± 3.7 | 264.5 ± 2.0 | 261.4 ± 1.9 | 1.49 ± 0.02 | **1.51** ± 0.02 | 1.01 ± 0.01 | 1.2e-07 / 2.2e-07 | 1.2e-07 / 2.8e-07 |
| VRR_D_G | 3072.1 ± 69.2 | 1404.4 ± 13.6 | 1327.8 ± 20.9 | 2.19 ± 0.05 | **2.31** ± 0.06 | 1.06 ± 0.02 | 1.2e-07 / 2.8e-07 | 7.5e-08 / 2.3e-07 |
| VRR_F_F | 4349.6 ± 108.4 | 1324.0 ± 8.4 | 1300.2 ± 11.1 | 3.29 ± 0.08 | **3.35** ± 0.09 | 1.02 ± 0.01 | 1.0e-07 / 1.9e-07 | 1.0e-07 / 2.3e-07 |
| VRR_G_D | 3984.0 ± 312.3 | 1051.4 ± 12.1 | 1028.9 ± 10.1 | 3.79 ± 0.30 | **3.87** ± 0.31 | 1.02 ± 0.02 | 8.1e-08 / 1.1e-07 | 1.3e-07 / 1.6e-07 |
| VRR_H_P | 2607.4 ± 44.1 | 573.7 ± 11.4 | 558.3 ± 9.3 | 4.54 ± 0.12 | **4.67** ± 0.11 | 1.03 ± 0.03 | 1.1e-07 / 1.1e-07 | 7.5e-08 / 1.3e-07 |
| VRR_I_S | 720.0 ± 31.6 | 410.7 ± 5.0 | 392.1 ± 4.4 | 1.75 ± 0.08 | **1.84** ± 0.08 | 1.05 ± 0.02 | 1.1e-07 / 7.7e-08 | 8.5e-08 / 8.3e-08 |
| VRR_P_H | 2005.2 ± 39.2 | 814.1 ± 33.0 | 735.9 ± 12.1 | 2.46 ± 0.11 | **2.72** ± 0.07 | 1.11 ± 0.05 | 1.6e-07 / 2.6e-07 | 1.1e-07 / 3.0e-07 |
| VRR_S_I | 725.4 ± 28.7 | 416.0 ± 4.4 | 396.3 ± 4.6 | 1.74 ± 0.07 | **1.83** ± 0.08 | 1.05 ± 0.02 | 1.3e-07 / 2.9e-07 | 7.2e-08 / 3.3e-07 |
| VRR_D_H | 6632.0 ± 29.0 | 2621.5 ± 12.9 | 2430.2 ± 13.5 | 2.53 ± 0.02 | **2.73** ± 0.02 | 1.08 ± 0.01 | 1.1e-07 / 2.8e-07 | 1.1e-07 / 2.2e-07 |
| VRR_F_G | 10243.7 ± 267.8 | 2484.5 ± 24.3 | 2345.5 ± 23.5 | 4.12 ± 0.12 | **4.37** ± 0.12 | 1.06 ± 0.01 | 1.3e-07 / 2.5e-07 | 1.7e-07 / 2.7e-07 |
| VRR_G_F | 12548.8 ± 1364.1 | 2278.9 ± 322.8 | 1999.8 ± 12.5 | 5.51 ± 0.98 | **6.28** ± 0.68 | 1.14 ± 0.16 | 1.2e-07 / 1.8e-07 | 1.3e-07 / 2.9e-07 |
| VRR_H_D | 9825.7 ± 399.7 | 1617.0 ± 13.4 | 1545.1 ± 18.1 | 6.08 ± 0.25 | **6.36** ± 0.27 | 1.05 ± 0.01 | 1.6e-07 / 1.8e-07 | 1.1e-07 / 1.4e-07 |
| VRR_I_P | 6193.1 ± 12.6 | 991.1 ± 15.2 | 1006.1 ± 14.3 | 6.25 ± 0.10 | **6.16** ± 0.09 | 0.99 ± 0.02 | 1.2e-07 / 1.7e-07 | 8.3e-08 / 1.3e-07 |
| VRR_J_S | 1415.5 ± 38.8 | 657.2 ± 3.0 | 601.7 ± 5.4 | 2.15 ± 0.06 | **2.35** ± 0.07 | 1.09 ± 0.01 | 7.2e-08 / 1.5e-07 | 7.8e-08 / 9.7e-08 |
| VRR_P_I | 3439.3 ± 112.5 | 1266.9 ± 14.9 | 1310.9 ± 3.7 | 2.71 ± 0.09 | **2.62** ± 0.09 | 0.97 ± 0.01 | 1.3e-07 / 2.6e-07 | 8.1e-08 / 3.4e-07 |
| VRR_S_J | 1423.4 ± 40.4 | 659.4 ± 4.3 | 607.6 ± 4.6 | 2.16 ± 0.06 | **2.34** ± 0.07 | 1.09 ± 0.01 | 9.0e-08 / 3.2e-07 | 6.5e-08 / 3.2e-07 |
| VRR_D_I | 14217.5 ± 2379.6 | 3644.6 ± 33.2 | 3484.4 ± 16.2 | 3.90 ± 0.65 | **4.08** ± 0.68 | 1.05 ± 0.01 | 1.1e-07 / 2.8e-07 | 9.5e-08 / 2.1e-07 |
| VRR_F_H | 19930.2 ± 683.8 | 5027.7 ± 37.6 | 4016.3 ± 45.7 | 3.96 ± 0.14 | **4.96** ± 0.18 | 1.25 ± 0.02 | 1.2e-07 / 3.2e-07 | 8.4e-08 / 4.9e-07 |
| VRR_G_G | 24130.9 ± 25.0 | 3935.1 ± 58.5 | 3435.1 ± 34.4 | 6.13 ± 0.09 | **7.02** ± 0.07 | 1.15 ± 0.02 | 9.0e-08 / 2.7e-07 | 9.3e-08 / 5.1e-07 |
| VRR_H_F | 22359.4 ± 34.6 | 3206.7 ± 48.7 | 2806.7 ± 36.8 | 6.97 ± 0.11 | **7.97** ± 0.11 | 1.14 ± 0.02 | 9.6e-08 / 1.4e-07 | 9.2e-08 / 2.3e-07 |
| VRR_I_D | 18873.1 ± 89.0 | 2307.2 ± 103.8 | 2209.0 ± 17.9 | 8.18 ± 0.37 | **8.54** ± 0.08 | 1.04 ± 0.05 | 8.8e-08 / 1.9e-07 | 9.3e-08 / 1.4e-07 |
| VRR_J_P | 10712.0 ± 338.7 | 1482.4 ± 12.5 | 1319.1 ± 22.1 | 7.23 ± 0.24 | **8.12** ± 0.29 | 1.12 ± 0.02 | 7.1e-08 / 1.3e-07 | 7.8e-08 / 1.1e-07 |
| VRR_K_S | 2492.4 ± 57.7 | 956.2 ± 20.8 | 860.9 ± 5.8 | 2.61 ± 0.08 | **2.90** ± 0.07 | 1.11 ± 0.03 | 7.0e-08 / 1.2e-07 | 7.5e-08 / 1.2e-07 |
| VRR_P_J | 7266.2 ± 432.0 | 1812.8 ± 24.0 | 1846.9 ± 22.1 | 4.01 ± 0.24 | **3.93** ± 0.24 | 0.98 ± 0.02 | 1.1e-07 / 2.6e-07 | 9.4e-08 / 3.4e-07 |
| VRR_S_K | 2488.1 ± 27.4 | 949.7 ± 15.4 | 897.6 ± 13.2 | 2.62 ± 0.05 | **2.77** ± 0.05 | 1.06 ± 0.02 | 7.6e-08 / 3.6e-07 | 4.9e-08 / 3.6e-07 |
| HRR_P_P | 72.5 ± 1.0 | 68.8 ± 2.7 | 66.7 ± 2.3 | 1.05 ± 0.04 | **1.09** ± 0.04 | 1.03 ± 0.05 | 7.5e-08 / 4.7e-08 | 5.6e-08 / 5.9e-08 |
| HRR_D_P | 142.1 ± 1.2 | 126.6 ± 1.7 | 127.4 ± 3.7 | 1.12 ± 0.02 | **1.12** ± 0.03 | 0.99 ± 0.03 | 7.3e-08 / 9.2e-08 | 7.3e-08 / 9.2e-08 |
| HRR_P_D | 157.6 ± 7.7 | 129.0 ± 2.5 | 127.5 ± 2.5 | 1.22 ± 0.06 | **1.24** ± 0.07 | 1.01 ± 0.03 | 1.0e-07 / 4.4e-07 | 1.5e-07 / 2.8e-07 |
| HRR_D_D | 547.6 ± 10.0 | 337.4 ± 34.7 | 300.1 ± 20.2 | 1.62 ± 0.17 | **1.82** ± 0.13 | 1.12 ± 0.14 | 8.8e-08 / 1.4e-07 | 8.8e-08 / 1.3e-07 |
| HRR_F_P | 317.0 ± 3.6 | 248.7 ± 3.2 | 260.9 ± 17.1 | 1.27 ± 0.02 | **1.22** ± 0.08 | 0.95 ± 0.06 | 1.1e-07 / 7.9e-08 | 5.5e-08 / 7.9e-08 |
| HRR_P_F | 320.0 ± 8.8 | 249.2 ± 2.4 | 252.7 ± 7.7 | 1.28 ± 0.04 | **1.27** ± 0.05 | 0.99 ± 0.03 | 1.1e-07 / 4.7e-07 | 1.2e-07 / 4.3e-07 |
| HRR_D_F | 990.2 ± 34.2 | 716.1 ± 48.7 | 574.0 ± 46.2 | 1.38 ± 0.11 | **1.73** ± 0.15 | 1.25 ± 0.13 | 1.3e-07 / 1.7e-06 | 1.3e-07 / 1.4e-06 |
| HRR_F_D | 919.3 ± 18.8 | 648.6 ± 11.6 | 535.1 ± 18.5 | 1.42 ± 0.04 | **1.72** ± 0.07 | 1.21 ± 0.05 | 1.1e-07 / 1.1e-07 | 1.1e-07 / 1.3e-07 |
| HRR_G_P | 698.4 ± 16.7 | 429.8 ± 7.0 | 418.9 ± 10.2 | 1.63 ± 0.05 | **1.67** ± 0.06 | 1.03 ± 0.03 | 8.2e-08 / 1.3e-07 | 8.2e-08 / 1.7e-07 |
| HRR_P_G | 694.9 ± 24.7 | 440.8 ± 13.1 | 416.0 ± 6.9 | 1.58 ± 0.07 | **1.67** ± 0.07 | 1.06 ± 0.04 | 1.3e-07 / 6.0e-07 | 1.3e-07 / 4.7e-07 |
| HRR_D_G | 1789.6 ± 38.1 | 1188.0 ± 42.8 | 1048.0 ± 68.2 | 1.51 ± 0.06 | **1.71** ± 0.12 | 1.13 ± 0.08 | 2.2e-07 / 2.2e-06 | 1.7e-07 / 1.4e-06 |
| HRR_F_F | 1989.3 ± 22.6 | 1324.5 ± 16.4 | 1121.9 ± 60.2 | 1.50 ± 0.03 | **1.77** ± 0.10 | 1.18 ± 0.06 | 6.2e-08 / 2.0e-07 | 6.7e-08 / 2.3e-07 |
| HRR_G_D | 1665.2 ± 32.7 | 1140.9 ± 32.9 | 904.1 ± 29.9 | 1.46 ± 0.05 | **1.84** ± 0.07 | 1.26 ± 0.06 | 1.3e-07 / 1.9e-07 | 5.9e-08 / 1.6e-07 |
| HRR_H_P | 1283.9 ± 32.8 | 738.8 ± 27.2 | 703.8 ± 31.1 | 1.74 ± 0.08 | **1.82** ± 0.09 | 1.05 ± 0.06 | 8.3e-08 / 1.3e-07 | 7.5e-08 / 9.8e-08 |
| HRR_P_H | 1253.9 ± 45.6 | 835.7 ± 18.2 | 710.3 ± 27.9 | 1.50 ± 0.06 | **1.77** ± 0.09 | 1.18 ± 0.05 | 1.8e-07 / 5.8e-07 | 1.1e-07 / 4.0e-07 |
| HRR_D_H | 2950.0 ± 38.4 | 1920.4 ± 15.4 | 1698.3 ± 22.1 | 1.54 ± 0.02 | **1.74** ± 0.03 | 1.13 ± 0.02 | 1.0e-07 / 2.2e-06 | 1.2e-07 / 1.5e-06 |
| HRR_F_G | 5660.2 ± 78.4 | 2701.4 ± 33.9 | 2002.0 ± 45.2 | 2.10 ± 0.04 | **2.83** ± 0.07 | 1.35 ± 0.03 | 1.4e-07 / 8.4e-06 | 1.3e-07 / 5.5e-06 |
| HRR_G_F | 5914.2 ± 52.2 | 2249.2 ± 27.3 | 1816.8 ± 21.0 | 2.63 ± 0.04 | **3.26** ± 0.05 | 1.24 ± 0.02 | 2.7e-07 / 2.5e-07 | 1.7e-07 / 2.6e-07 |
| HRR_H_D | 2829.9 ± 24.6 | 1828.1 ± 57.3 | 1535.7 ± 53.1 | 1.55 ± 0.05 | **1.84** ± 0.07 | 1.19 ± 0.06 | 1.0e-07 / 1.7e-07 | 9.7e-08 / 1.3e-07 |
| HRR_I_P | 2366.9 ± 548.6 | 1148.4 ± 34.4 | 1167.9 ± 172.8 | 2.06 ± 0.48 | **2.03** ± 0.56 | 0.98 ± 0.15 | 1.1e-07 / 1.3e-07 | 8.6e-08 / 1.1e-07 |
| HRR_P_I | 3225.4 ± 1559.0 | 1281.0 ± 30.5 | 1148.4 ± 62.2 | 2.52 ± 1.22 | **2.81** ± 1.37 | 1.12 ± 0.07 | 9.0e-08 / 5.0e-07 | 8.1e-08 / 5.1e-07 |
| HRR_D_I | 7776.2 ± 49.4 | 2968.2 ± 59.5 | 2367.3 ± 24.9 | 2.62 ± 0.06 | **3.28** ± 0.04 | 1.25 ± 0.03 | 1.1e-07 / 2.0e-06 | 1.2e-07 / 1.7e-06 |
| HRR_F_H | 8856.1 ± 92.0 | 3803.7 ± 110.5 | 3009.2 ± 31.7 | 2.33 ± 0.07 | **2.94** ± 0.04 | 1.26 ± 0.04 | 1.2e-07 / 6.8e-06 | 8.8e-08 / 7.1e-06 |
| HRR_G_G | 9533.8 ± 250.5 | 5029.9 ± 88.1 | 3251.4 ± 35.2 | 1.90 ± 0.06 | **2.93** ± 0.08 | 1.55 ± 0.03 | 1.0e-07 / 4.1e-07 | 1.4e-07 / 7.8e-07 |
| HRR_H_F | 10161.9 ± 2608.4 | 3790.2 ± 242.9 | 2974.2 ± 675.4 | 2.68 ± 0.71 | **3.42** ± 1.17 | 1.27 ± 0.30 | 9.1e-08 / 2.6e-07 | 1.2e-07 / 3.5e-07 |
| HRR_I_D | 7946.8 ± 123.9 | 2596.9 ± 44.3 | 2248.1 ± 84.1 | 3.06 ± 0.07 | **3.53** ± 0.14 | 1.16 ± 0.05 | 8.4e-08 / 2.0e-07 | 1.4e-07 / 1.4e-07 |
| HRR_J_P | 3209.8 ± 59.5 | 1747.6 ± 16.2 | 1530.6 ± 23.2 | 1.84 ± 0.04 | **2.10** ± 0.05 | 1.14 ± 0.02 | 9.4e-08 / 2.1e-07 | 9.4e-08 / 1.1e-07 |
| HRR_P_J | 3225.6 ± 28.2 | 1913.8 ± 38.6 | 1673.5 ± 32.8 | 1.69 ± 0.04 | **1.93** ± 0.04 | 1.14 ± 0.03 | 1.1e-07 / 5.1e-07 | 6.1e-08 / 4.1e-07 |

##### GCC 15.2.1, float, nprim = 2

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 54.5 ± 3.8 | 50.7 ± 2.8 | 51.2 ± 2.8 | 1.08 ± 0.10 | **1.06** ± 0.09 | 0.99 ± 0.08 | 6.0e-08 / 5.2e-08 | 6.0e-08 / 5.2e-08 |
| VRR_S_P | 51.9 ± 6.0 | 48.4 ± 3.7 | 48.9 ± 3.9 | 1.07 ± 0.15 | **1.06** ± 0.15 | 0.99 ± 0.11 | 6.3e-08 / 5.7e-08 | 6.3e-08 / 5.7e-08 |
| VRR_D_S | 79.5 ± 2.5 | 76.3 ± 2.3 | 76.9 ± 2.3 | 1.04 ± 0.05 | **1.03** ± 0.05 | 0.99 ± 0.04 | 8.7e-08 / 5.3e-08 | 9.2e-08 / 6.8e-08 |
| VRR_P_P | 113.1 ± 9.5 | 87.6 ± 6.3 | 87.3 ± 6.2 | 1.29 ± 0.14 | **1.30** ± 0.14 | 1.00 ± 0.10 | 8.1e-08 / 8.6e-08 | 8.8e-08 / 1.0e-07 |
| VRR_S_D | 74.7 ± 5.9 | 73.8 ± 6.2 | 75.2 ± 3.7 | 1.01 ± 0.12 | **0.99** ± 0.09 | 0.98 ± 0.10 | 8.2e-08 / 6.8e-08 | 5.5e-08 / 8.0e-08 |
| VRR_D_P | 307.6 ± 3.8 | 204.2 ± 5.4 | 206.1 ± 4.0 | 1.51 ± 0.04 | **1.49** ± 0.03 | 0.99 ± 0.03 | 8.2e-08 / 9.9e-08 | 9.9e-08 / 1.1e-07 |
| VRR_F_S | 166.9 ± 6.6 | 148.8 ± 6.2 | 147.2 ± 5.5 | 1.12 ± 0.06 | **1.13** ± 0.06 | 1.01 ± 0.06 | 1.3e-07 / 9.3e-08 | 1.3e-07 / 9.6e-08 |
| VRR_P_D | 282.2 ± 13.5 | 218.3 ± 6.8 | 220.9 ± 7.2 | 1.29 ± 0.07 | **1.28** ± 0.07 | 0.99 ± 0.04 | 9.3e-08 / 1.5e-07 | 7.4e-08 / 1.5e-07 |
| VRR_S_F | 166.4 ± 6.0 | 145.8 ± 5.2 | 147.3 ± 6.3 | 1.14 ± 0.06 | **1.13** ± 0.06 | 0.99 ± 0.06 | 8.1e-08 / 1.1e-07 | 8.1e-08 / 1.1e-07 |
| VRR_D_D | 1191.5 ± 44.9 | 576.2 ± 15.6 | 513.3 ± 10.1 | 2.07 ± 0.10 | **2.32** ± 0.10 | 1.12 ± 0.04 | 7.6e-08 / 1.8e-07 | 5.3e-08 / 3.7e-07 |
| VRR_F_P | 1010.2 ± 40.4 | 405.2 ± 8.9 | 399.9 ± 6.7 | 2.49 ± 0.11 | **2.53** ± 0.11 | 1.01 ± 0.03 | 1.3e-07 / 1.7e-07 | 7.2e-08 / 2.3e-07 |
| VRR_G_S | 362.3 ± 6.6 | 288.6 ± 10.6 | 274.5 ± 8.5 | 1.26 ± 0.05 | **1.32** ± 0.05 | 1.05 ± 0.05 | 9.1e-08 / 1.3e-07 | 9.1e-08 / 1.3e-07 |
| VRR_P_F | 888.6 ± 67.8 | 466.6 ± 12.9 | 465.0 ± 14.6 | 1.90 ± 0.15 | **1.91** ± 0.16 | 1.00 ± 0.04 | 7.4e-08 / 1.5e-07 | 7.8e-08 / 1.7e-07 |
| VRR_S_G | 355.9 ± 4.1 | 283.4 ± 1.5 | 268.8 ± 3.4 | 1.26 ± 0.02 | **1.32** ± 0.02 | 1.05 ± 0.01 | 9.2e-08 / 8.2e-08 | 5.7e-08 / 1.1e-07 |
| VRR_D_F | 3073.4 ± 75.3 | 1359.4 ± 52.1 | 1384.3 ± 46.9 | 2.26 ± 0.10 | **2.22** ± 0.09 | 0.98 ± 0.05 | 1.1e-07 / 2.2e-07 | 7.6e-08 / 3.5e-07 |
| VRR_F_D | 3332.7 ± 41.4 | 1101.7 ± 27.0 | 1046.6 ± 23.4 | 3.02 ± 0.08 | **3.18** ± 0.08 | 1.05 ± 0.03 | 1.4e-07 / 1.9e-07 | 7.8e-08 / 5.4e-07 |
| VRR_G_P | 2413.9 ± 60.9 | 749.8 ± 8.0 | 734.1 ± 8.3 | 3.22 ± 0.09 | **3.29** ± 0.09 | 1.02 ± 0.02 | 1.3e-07 / 1.2e-07 | 8.5e-08 / 2.4e-07 |
| VRR_H_S | 795.3 ± 27.0 | 538.5 ± 6.3 | 504.7 ± 4.4 | 1.48 ± 0.05 | **1.58** ± 0.06 | 1.07 ± 0.02 | 7.2e-08 / 1.3e-07 | 7.8e-08 / 1.5e-07 |
| VRR_P_G | 1970.1 ± 48.0 | 980.5 ± 19.4 | 971.6 ± 14.2 | 2.01 ± 0.06 | **2.03** ± 0.06 | 1.01 ± 0.02 | 1.1e-07 / 1.9e-07 | 1.1e-07 / 1.6e-07 |
| VRR_S_H | 785.1 ± 22.9 | 535.8 ± 1.6 | 527.0 ± 4.9 | 1.47 ± 0.04 | **1.49** ± 0.05 | 1.02 ± 0.01 | 8.7e-08 / 1.0e-07 | 8.6e-08 / 1.1e-07 |
| VRR_D_G | 6127.4 ± 124.2 | 2906.3 ± 31.5 | 2645.8 ± 18.0 | 2.11 ± 0.05 | **2.32** ± 0.05 | 1.10 ± 0.01 | 8.6e-08 / 2.4e-07 | 8.0e-08 / 3.5e-07 |
| VRR_F_F | 8347.7 ± 409.8 | 2765.7 ± 184.8 | 2615.0 ± 34.8 | 3.02 ± 0.25 | **3.19** ± 0.16 | 1.06 ± 0.07 | 1.3e-07 / 2.8e-07 | 7.7e-08 / 6.4e-07 |
| VRR_G_D | 8233.3 ± 304.1 | 2085.7 ± 40.7 | 2107.3 ± 118.4 | 3.95 ± 0.16 | **3.91** ± 0.26 | 0.99 ± 0.06 | 1.1e-07 / 2.3e-07 | 7.7e-08 / 5.0e-07 |
| VRR_H_P | 5015.3 ± 44.1 | 1195.6 ± 11.7 | 1193.8 ± 8.7 | 4.19 ± 0.06 | **4.20** ± 0.05 | 1.00 ± 0.01 | 8.5e-08 / 2.0e-07 | 8.5e-08 / 2.6e-07 |
| VRR_I_S | 1504.7 ± 31.1 | 860.9 ± 8.7 | 818.1 ± 10.6 | 1.75 ± 0.04 | **1.84** ± 0.04 | 1.05 ± 0.02 | 1.2e-07 / 1.5e-07 | 1.0e-07 / 2.1e-07 |
| VRR_P_H | 3750.8 ± 41.1 | 1629.5 ± 40.2 | 1543.5 ± 113.4 | 2.30 ± 0.06 | **2.43** ± 0.18 | 1.06 ± 0.08 | 1.4e-07 / 1.6e-07 | 1.8e-07 / 1.7e-07 |
| VRR_S_I | 1584.4 ± 57.6 | 866.1 ± 8.8 | 833.8 ± 10.0 | 1.83 ± 0.07 | **1.90** ± 0.07 | 1.04 ± 0.02 | 1.5e-07 / 1.5e-07 | 1.8e-07 / 1.1e-07 |
| VRR_D_H | 13413.1 ± 24.4 | 5457.2 ± 763.2 | 4822.9 ± 111.9 | 2.46 ± 0.34 | **2.78** ± 0.06 | 1.13 ± 0.16 | 7.3e-08 / 2.6e-07 | 1.3e-07 / 2.6e-07 |
| VRR_F_G | 19667.0 ± 245.4 | 4930.6 ± 94.6 | 4709.7 ± 61.3 | 3.99 ± 0.09 | **4.18** ± 0.08 | 1.05 ± 0.02 | 1.3e-07 / 3.4e-07 | 1.1e-07 / 7.2e-07 |
| VRR_G_F | 24335.5 ± 1369.4 | 4368.2 ± 382.1 | 3937.4 ± 39.1 | 5.57 ± 0.58 | **6.18** ± 0.35 | 1.11 ± 0.10 | 1.3e-07 / 4.3e-07 | 1.4e-07 / 7.4e-07 |
| VRR_H_D | 20185.2 ± 454.8 | 3221.7 ± 31.8 | 3079.2 ± 48.1 | 6.27 ± 0.15 | **6.56** ± 0.18 | 1.05 ± 0.02 | 8.8e-08 / 3.4e-07 | 9.7e-08 / 7.1e-07 |
| VRR_I_P | 12170.9 ± 31.1 | 1996.1 ± 27.2 | 2010.7 ± 26.4 | 6.10 ± 0.08 | **6.05** ± 0.08 | 0.99 ± 0.02 | 9.1e-08 / 2.2e-07 | 1.2e-07 / 3.5e-07 |
| VRR_J_S | 2850.4 ± 74.1 | 1344.1 ± 9.5 | 1240.1 ± 6.5 | 2.12 ± 0.06 | **2.30** ± 0.06 | 1.08 ± 0.01 | 1.1e-07 / 2.1e-07 | 1.1e-07 / 1.6e-07 |
| VRR_P_I | 6756.5 ± 74.4 | 2539.1 ± 40.1 | 2605.5 ± 36.3 | 2.66 ± 0.05 | **2.59** ± 0.05 | 0.97 ± 0.02 | 7.8e-08 / 2.0e-07 | 1.3e-07 / 2.9e-07 |
| VRR_S_J | 2891.2 ± 23.1 | 1347.2 ± 10.6 | 1242.3 ± 8.4 | 2.15 ± 0.02 | **2.33** ± 0.02 | 1.08 ± 0.01 | 1.0e-07 / 1.1e-07 | 1.0e-07 / 1.7e-07 |
| VRR_D_I | 25805.9 ± 2226.0 | 7670.6 ± 114.0 | 7651.7 ± 333.3 | 3.36 ± 0.29 | **3.37** ± 0.33 | 1.00 ± 0.05 | 1.1e-07 / 3.7e-07 | 1.0e-07 / 2.3e-07 |
| VRR_F_H | 39003.8 ± 1389.5 | 10173.3 ± 305.2 | 8260.1 ± 59.7 | 3.83 ± 0.18 | **4.72** ± 0.17 | 1.23 ± 0.04 | 1.2e-07 / 4.9e-07 | 9.0e-08 / 8.2e-07 |
| VRR_G_G | 45301.4 ± 43.5 | 7822.3 ± 207.8 | 7208.6 ± 55.6 | 5.79 ± 0.15 | **6.28** ± 0.05 | 1.09 ± 0.03 | 1.6e-07 / 7.3e-07 | 8.7e-08 / 7.5e-07 |
| VRR_H_F | 44023.6 ± 65.7 | 6282.5 ± 63.9 | 6986.5 ± 1967.5 | 7.01 ± 0.07 | **6.30** ± 1.77 | 0.90 ± 0.25 | 1.2e-07 / 8.0e-07 | 1.0e-07 / 8.1e-07 |
| VRR_I_D | 37838.6 ± 107.5 | 4584.2 ± 76.6 | 4440.8 ± 37.0 | 8.25 ± 0.14 | **8.52** ± 0.07 | 1.03 ± 0.02 | 9.6e-08 / 4.4e-07 | 9.6e-08 / 4.9e-07 |
| VRR_J_P | 20791.5 ± 290.8 | 2950.2 ± 17.0 | 2780.2 ± 20.7 | 7.05 ± 0.11 | **7.48** ± 0.12 | 1.06 ± 0.01 | 6.8e-08 / 2.4e-07 | 8.9e-08 / 2.2e-07 |
| VRR_K_S | 4509.8 ± 124.2 | 1988.7 ± 17.1 | 1741.5 ± 7.1 | 2.27 ± 0.07 | **2.59** ± 0.07 | 1.14 ± 0.01 | 1.3e-07 / 2.8e-07 | 7.2e-08 / 1.9e-07 |
| VRR_P_J | 13695.4 ± 342.5 | 3641.3 ± 38.8 | 3681.2 ± 34.8 | 3.76 ± 0.10 | **3.72** ± 0.10 | 0.99 ± 0.01 | 1.1e-07 / 1.7e-07 | 1.1e-07 / 2.2e-07 |
| VRR_S_K | 4493.7 ± 65.6 | 1985.4 ± 17.5 | 1859.5 ± 14.1 | 2.26 ± 0.04 | **2.42** ± 0.04 | 1.07 ± 0.01 | 1.4e-07 / 1.6e-07 | 1.1e-07 / 1.6e-07 |
| HRR_P_P | 124.5 ± 2.4 | 112.0 ± 5.5 | 109.6 ± 6.0 | 1.11 ± 0.06 | **1.14** ± 0.07 | 1.02 ± 0.07 | 6.8e-08 / 1.3e-07 | 1.2e-07 / 1.1e-07 |
| HRR_D_P | 233.7 ± 2.4 | 205.1 ± 2.2 | 208.0 ± 1.8 | 1.14 ± 0.02 | **1.12** ± 0.02 | 0.99 ± 0.01 | 1.4e-07 / 1.3e-07 | 1.4e-07 / 1.4e-07 |
| HRR_P_D | 241.9 ± 4.4 | 208.9 ± 3.0 | 211.4 ± 2.7 | 1.16 ± 0.03 | **1.14** ± 0.03 | 0.99 ± 0.02 | 1.2e-07 / 2.6e-07 | 7.5e-08 / 1.9e-07 |
| HRR_D_D | 893.3 ± 9.3 | 484.2 ± 24.6 | 458.6 ± 13.4 | 1.84 ± 0.10 | **1.95** ± 0.06 | 1.06 ± 0.06 | 9.4e-08 / 2.7e-07 | 7.2e-08 / 3.5e-07 |
| HRR_F_P | 553.8 ± 36.0 | 412.4 ± 8.4 | 426.6 ± 26.1 | 1.34 ± 0.09 | **1.30** ± 0.12 | 0.97 ± 0.06 | 1.1e-07 / 2.0e-07 | 6.1e-08 / 2.7e-07 |
| HRR_P_F | 552.4 ± 22.7 | 412.2 ± 2.7 | 421.8 ± 21.1 | 1.34 ± 0.06 | **1.31** ± 0.08 | 0.98 ± 0.05 | 1.1e-07 / 2.3e-07 | 7.8e-08 / 2.0e-07 |
| HRR_D_F | 1573.0 ± 16.8 | 1014.2 ± 50.1 | 868.5 ± 48.8 | 1.55 ± 0.08 | **1.81** ± 0.10 | 1.17 ± 0.09 | 1.3e-07 / 5.9e-07 | 1.2e-07 / 6.5e-07 |
| HRR_F_D | 1538.0 ± 62.4 | 970.6 ± 20.0 | 850.3 ± 53.7 | 1.58 ± 0.07 | **1.81** ± 0.14 | 1.14 ± 0.08 | 8.5e-08 / 3.3e-07 | 7.3e-08 / 4.7e-07 |
| HRR_G_P | 1238.8 ± 107.1 | 729.0 ± 16.5 | 717.6 ± 8.7 | 1.70 ± 0.15 | **1.73** ± 0.15 | 1.02 ± 0.03 | 1.1e-07 / 2.4e-07 | 7.6e-08 / 2.4e-07 |
| HRR_P_G | 1179.3 ± 42.9 | 740.5 ± 14.1 | 708.4 ± 17.7 | 1.59 ± 0.07 | **1.66** ± 0.07 | 1.05 ± 0.03 | 9.9e-08 / 1.9e-07 | 1.1e-07 / 1.9e-07 |
| HRR_D_G | 2905.1 ± 42.8 | 1732.5 ± 24.7 | 1571.4 ± 29.5 | 1.68 ± 0.03 | **1.85** ± 0.04 | 1.10 ± 0.03 | 2.1e-07 / 5.0e-07 | 2.3e-07 / 5.5e-07 |
| HRR_F_F | 3261.5 ± 52.9 | 1918.2 ± 9.2 | 1672.8 ± 85.6 | 1.70 ± 0.03 | **1.95** ± 0.10 | 1.15 ± 0.06 | 9.9e-08 / 5.6e-07 | 8.9e-08 / 6.3e-07 |
| HRR_G_D | 2783.0 ± 39.4 | 1737.1 ± 35.9 | 1436.1 ± 30.9 | 1.60 ± 0.04 | **1.94** ± 0.05 | 1.21 ± 0.04 | 1.1e-07 / 4.9e-07 | 9.6e-08 / 4.7e-07 |
| HRR_H_P | 2236.7 ± 97.5 | 1256.5 ± 24.2 | 1171.6 ± 15.2 | 1.78 ± 0.08 | **1.91** ± 0.09 | 1.07 ± 0.02 | 1.3e-07 / 2.8e-07 | 9.5e-08 / 2.6e-07 |
| HRR_P_H | 2236.7 ± 37.3 | 1333.7 ± 19.2 | 1173.2 ± 37.4 | 1.68 ± 0.04 | **1.91** ± 0.07 | 1.14 ± 0.04 | 1.3e-07 / 2.4e-07 | 1.8e-07 / 1.7e-07 |
| HRR_D_H | 4839.6 ± 69.2 | 3214.2 ± 11.9 | 2700.9 ± 34.1 | 1.51 ± 0.02 | **1.79** ± 0.03 | 1.19 ± 0.02 | 1.6e-07 / 6.2e-07 | 1.6e-07 / 4.7e-07 |
| HRR_F_G | 7917.7 ± 149.9 | 4061.1 ± 41.9 | 2950.6 ± 26.1 | 1.95 ± 0.04 | **2.68** ± 0.06 | 1.38 ± 0.02 | 1.6e-07 / 1.5e-06 | 1.6e-07 / 1.7e-06 |
| HRR_G_F | 8153.0 ± 115.2 | 3614.6 ± 31.3 | 2643.6 ± 30.9 | 2.26 ± 0.04 | **3.08** ± 0.06 | 1.37 ± 0.02 | 2.3e-07 / 7.7e-07 | 1.0e-07 / 9.4e-07 |
| HRR_H_D | 4653.0 ± 83.6 | 2966.2 ± 42.5 | 2326.1 ± 66.9 | 1.57 ± 0.04 | **2.00** ± 0.07 | 1.28 ± 0.04 | 1.4e-07 / 7.3e-07 | 8.8e-08 / 5.3e-07 |
| HRR_I_P | 4093.4 ± 607.2 | 1907.6 ± 40.9 | 1921.4 ± 226.4 | 2.15 ± 0.32 | **2.13** ± 0.40 | 0.99 ± 0.12 | 1.3e-07 / 3.1e-07 | 1.3e-07 / 3.5e-07 |
| HRR_P_I | 4980.9 ± 1753.4 | 2116.2 ± 21.7 | 1924.0 ± 26.1 | 2.35 ± 0.83 | **2.59** ± 0.91 | 1.10 ± 0.02 | 1.3e-07 / 2.4e-07 | 1.3e-07 / 2.9e-07 |
| HRR_D_I | 10902.8 ± 48.4 | 5022.5 ± 383.6 | 3697.1 ± 14.6 | 2.17 ± 0.17 | **2.95** ± 0.02 | 1.36 ± 0.10 | 1.8e-07 / 5.4e-07 | 1.2e-07 / 4.8e-07 |
| HRR_F_H | 12178.1 ± 138.8 | 6931.4 ± 912.2 | 4558.0 ± 82.6 | 1.76 ± 0.23 | **2.67** ± 0.06 | 1.52 ± 0.20 | 2.1e-07 / 1.6e-06 | 1.4e-07 / 1.3e-06 |
| HRR_G_G | 12952.5 ± 371.9 | 7361.9 ± 29.6 | 4813.9 ± 91.4 | 1.76 ± 0.05 | **2.69** ± 0.09 | 1.53 ± 0.03 | 1.2e-07 / 1.0e-06 | 8.1e-08 / 1.2e-06 |
| HRR_H_F | 13605.5 ± 2579.7 | 6738.0 ± 1240.8 | 4294.8 ± 790.0 | 2.02 ± 0.53 | **3.17** ± 0.84 | 1.57 ± 0.41 | 1.3e-07 / 1.8e-06 | 9.5e-08 / 1.2e-06 |
| HRR_I_D | 11203.2 ± 137.0 | 4461.1 ± 84.1 | 3780.9 ± 54.2 | 2.51 ± 0.06 | **2.96** ± 0.06 | 1.18 ± 0.03 | 9.9e-08 / 7.1e-07 | 9.6e-08 / 6.4e-07 |
| HRR_J_P | 6062.9 ± 132.7 | 3315.6 ± 19.3 | 2763.5 ± 22.6 | 1.83 ± 0.04 | **2.19** ± 0.05 | 1.20 ± 0.01 | 9.5e-08 / 2.8e-07 | 6.8e-08 / 2.2e-07 |
| HRR_P_J | 5994.6 ± 125.0 | 3262.8 ± 14.3 | 2867.6 ± 42.0 | 1.84 ± 0.04 | **2.09** ± 0.05 | 1.14 ± 0.02 | 1.7e-07 / 2.6e-07 | 1.2e-07 / 2.2e-07 |

##### GCC 15.2.1, float, nprim = 10

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 404.5 ± 70.4 | 374.8 ± 49.4 | 355.8 ± 48.2 | 1.08 ± 0.24 | **1.14** ± 0.25 | 1.05 ± 0.20 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 1.7e-07 |
| VRR_S_P | 393.8 ± 53.3 | 379.5 ± 101.8 | 340.5 ± 52.4 | 1.04 ± 0.31 | **1.16** ± 0.24 | 1.11 ± 0.34 | 1.4e-07 / 1.3e-07 | 1.4e-07 / 1.3e-07 |
| VRR_D_S | 722.7 ± 97.4 | 703.4 ± 122.8 | 686.8 ± 96.5 | 1.03 ± 0.23 | **1.05** ± 0.20 | 1.02 ± 0.23 | 1.9e-07 / 1.7e-07 | 1.1e-07 / 1.7e-07 |
| VRR_P_P | 929.2 ± 164.7 | 847.8 ± 122.2 | 799.9 ± 112.0 | 1.10 ± 0.25 | **1.16** ± 0.26 | 1.06 ± 0.21 | 1.6e-07 / 1.7e-07 | 1.6e-07 / 2.4e-07 |
| VRR_S_D | 656.2 ± 103.9 | 671.2 ± 79.8 | 699.8 ± 169.0 | 0.98 ± 0.19 | **0.94** ± 0.27 | 0.96 ± 0.26 | 1.6e-07 / 1.4e-07 | 1.6e-07 / 1.4e-07 |
| VRR_D_P | 1687.5 ± 14.2 | 1371.0 ± 133.3 | 1400.5 ± 184.2 | 1.23 ± 0.12 | **1.20** ± 0.16 | 0.98 ± 0.16 | 1.3e-07 / 2.1e-07 | 1.5e-07 / 2.0e-07 |
| VRR_F_S | 1165.6 ± 106.0 | 1197.4 ± 161.5 | 1260.7 ± 173.3 | 0.97 ± 0.16 | **0.92** ± 0.15 | 0.95 ± 0.18 | 1.4e-07 / 1.2e-07 | 1.4e-07 / 1.2e-07 |
| VRR_P_D | 1535.2 ± 67.2 | 1594.2 ± 155.8 | 1555.9 ± 141.7 | 0.96 ± 0.10 | **0.99** ± 0.10 | 1.02 ± 0.14 | 1.2e-07 / 2.7e-07 | 1.3e-07 / 2.5e-07 |
| VRR_S_F | 1249.6 ± 136.2 | 1157.8 ± 142.2 | 1143.6 ± 166.1 | 1.08 ± 0.18 | **1.09** ± 0.20 | 1.01 ± 0.19 | 1.5e-07 / 1.1e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_D | 6160.2 ± 242.9 | 3036.6 ± 99.5 | 2899.0 ± 79.9 | 2.03 ± 0.10 | **2.12** ± 0.10 | 1.05 ± 0.04 | 1.4e-07 / 2.0e-07 | 1.4e-07 / 2.2e-07 |
| VRR_F_P | 5560.5 ± 531.6 | 2235.6 ± 126.9 | 2362.0 ± 155.7 | 2.49 ± 0.28 | **2.35** ± 0.27 | 0.95 ± 0.08 | 2.0e-07 / 2.0e-07 | 1.1e-07 / 1.9e-07 |
| VRR_G_S | 1979.9 ± 56.5 | 1784.4 ± 226.0 | 1676.1 ± 117.9 | 1.11 ± 0.14 | **1.18** ± 0.09 | 1.06 ± 0.15 | 1.1e-07 / 1.5e-07 | 1.4e-07 / 1.5e-07 |
| VRR_P_F | 4646.7 ± 434.1 | 2471.2 ± 71.2 | 2454.8 ± 101.2 | 1.88 ± 0.18 | **1.89** ± 0.19 | 1.01 ± 0.05 | 1.7e-07 / 1.9e-07 | 1.4e-07 / 1.3e-07 |
| VRR_S_G | 2047.5 ± 98.6 | 1887.1 ± 143.7 | 1658.6 ± 143.3 | 1.09 ± 0.10 | **1.23** ± 0.12 | 1.14 ± 0.13 | 1.8e-07 / 1.4e-07 | 1.7e-07 / 1.3e-07 |
| VRR_D_F | 16117.4 ± 442.8 | 6406.8 ± 185.4 | 6208.5 ± 92.7 | 2.52 ± 0.10 | **2.60** ± 0.08 | 1.03 ± 0.03 | 2.2e-07 / 1.9e-07 | 2.4e-07 / 2.2e-07 |
| VRR_F_D | 16935.0 ± 666.6 | 5710.4 ± 267.7 | 5167.3 ± 200.9 | 2.97 ± 0.18 | **3.28** ± 0.18 | 1.11 ± 0.07 | 2.3e-07 / 2.1e-07 | 2.2e-07 / 2.1e-07 |
| VRR_G_P | 13006.9 ± 347.2 | 4275.1 ± 151.4 | 4106.5 ± 85.3 | 3.04 ± 0.13 | **3.17** ± 0.11 | 1.04 ± 0.04 | 2.2e-07 / 1.7e-07 | 1.4e-07 / 1.7e-07 |
| VRR_H_S | 4401.9 ± 496.2 | 3459.9 ± 374.0 | 2689.0 ± 64.7 | 1.27 ± 0.20 | **1.64** ± 0.19 | 1.29 ± 0.14 | 1.7e-07 / 1.9e-07 | 9.1e-08 / 9.0e-08 |
| VRR_P_G | 10428.0 ± 765.5 | 4600.1 ± 80.3 | 4547.4 ± 144.0 | 2.27 ± 0.17 | **2.29** ± 0.18 | 1.01 ± 0.04 | 2.2e-07 / 1.7e-07 | 2.2e-07 / 2.2e-07 |
| VRR_S_H | 4292.5 ± 504.8 | 2962.3 ± 83.9 | 2968.3 ± 157.2 | 1.45 ± 0.18 | **1.45** ± 0.19 | 1.00 ± 0.06 | 2.9e-07 / 1.4e-07 | 2.0e-07 / 1.4e-07 |
| VRR_D_G | 33957.7 ± 296.7 | 16503.0 ± 820.8 | 15166.5 ± 835.6 | 2.06 ± 0.10 | **2.24** ± 0.12 | 1.09 ± 0.08 | 1.2e-07 / 2.0e-07 | 1.1e-07 / 2.6e-07 |
| VRR_F_F | 42892.9 ± 1063.4 | 14621.6 ± 475.7 | 14194.5 ± 789.5 | 2.93 ± 0.12 | **3.02** ± 0.18 | 1.03 ± 0.07 | 1.8e-07 / 3.3e-07 | 1.4e-07 / 2.5e-07 |
| VRR_G_D | 43162.6 ± 4182.2 | 12300.7 ± 478.1 | 12255.9 ± 1055.7 | 3.51 ± 0.37 | **3.52** ± 0.46 | 1.00 ± 0.09 | 1.3e-07 / 2.4e-07 | 1.2e-07 / 3.0e-07 |
| VRR_H_P | 26984.6 ± 515.2 | 6634.1 ± 98.1 | 6527.1 ± 270.8 | 4.07 ± 0.10 | **4.13** ± 0.19 | 1.02 ± 0.04 | 1.6e-07 / 2.2e-07 | 1.1e-07 / 2.7e-07 |
| VRR_I_S | 8607.3 ± 312.8 | 4650.3 ± 198.1 | 4443.5 ± 135.2 | 1.85 ± 0.10 | **1.94** ± 0.09 | 1.05 ± 0.05 | 1.0e-07 / 1.1e-07 | 1.0e-07 / 1.3e-07 |
| VRR_P_H | 21956.5 ± 796.6 | 7830.0 ± 339.8 | 7392.7 ± 155.2 | 2.80 ± 0.16 | **2.97** ± 0.12 | 1.06 ± 0.05 | 1.3e-07 / 1.5e-07 | 1.2e-07 / 3.0e-07 |
| VRR_S_I | 9275.5 ± 594.4 | 5063.6 ± 452.9 | 4586.0 ± 186.3 | 1.83 ± 0.20 | **2.02** ± 0.15 | 1.10 ± 0.11 | 1.3e-07 / 1.7e-07 | 1.2e-07 / 1.4e-07 |
| VRR_D_H | 72057.5 ± 270.2 | 29458.0 ± 449.1 | 30269.0 ± 320.8 | 2.45 ± 0.04 | **2.38** ± 0.03 | 0.97 ± 0.02 | 1.7e-07 / 2.2e-07 | 1.6e-07 / 2.0e-07 |
| VRR_F_G | 99685.5 ± 160.7 | 21104.0 ± 1860.5 | 19955.5 ± 953.9 | 4.72 ± 0.42 | **5.00** ± 0.24 | 1.06 ± 0.11 | 1.6e-07 / 2.4e-07 | 1.4e-07 / 3.1e-07 |
| VRR_G_F | 124257.8 ± 1050.6 | 17349.2 ± 561.8 | 16938.9 ± 602.2 | 7.16 ± 0.24 | **7.34** ± 0.27 | 1.02 ± 0.05 | 1.3e-07 / 3.2e-07 | 1.3e-07 / 3.2e-07 |
| VRR_H_D | 108159.8 ± 612.9 | 17791.0 ± 829.3 | 17615.4 ± 491.1 | 6.08 ± 0.29 | **6.14** ± 0.17 | 1.01 ± 0.05 | 1.5e-07 / 3.5e-07 | 2.8e-07 / 3.6e-07 |
| VRR_I_P | 63475.4 ± 636.7 | 13113.2 ± 825.9 | 12745.4 ± 544.0 | 4.84 ± 0.31 | **4.98** ± 0.22 | 1.03 ± 0.08 | 9.5e-08 / 2.4e-07 | 6.7e-08 / 2.9e-07 |
| VRR_J_S | 13768.0 ± 379.9 | 8022.2 ± 1635.8 | 6585.8 ± 84.3 | 1.72 ± 0.35 | **2.09** ± 0.06 | 1.22 ± 0.25 | 8.9e-08 / 1.6e-07 | 8.9e-08 / 1.6e-07 |
| VRR_P_I | 36561.6 ± 328.9 | 15249.8 ± 714.0 | 15439.4 ± 798.6 | 2.40 ± 0.11 | **2.37** ± 0.12 | 0.99 ± 0.07 | 1.3e-07 / 2.1e-07 | 1.9e-07 / 2.1e-07 |
| VRR_S_J | 14638.5 ± 554.2 | 7217.7 ± 74.7 | 6966.4 ± 290.3 | 2.03 ± 0.08 | **2.10** ± 0.12 | 1.04 ± 0.04 | 1.8e-07 / 1.7e-07 | 1.8e-07 / 2.0e-07 |
| VRR_D_I | 125925.6 ± 2376.6 | 30424.2 ± 1617.2 | 41591.7 ± 746.9 | 4.14 ± 0.23 | **3.03** ± 0.08 | 0.73 ± 0.04 | 8.6e-08 / 2.1e-07 | 1.2e-07 / 3.5e-07 |
| VRR_F_H | 199652.0 ± 8028.8 | 49777.7 ± 1386.5 | 34094.9 ± 1930.2 | 4.01 ± 0.20 | **5.86** ± 0.41 | 1.46 ± 0.09 | 9.1e-08 / 2.7e-07 | 1.4e-07 / 2.5e-07 |
| VRR_G_G | 220453.2 ± 300.8 | 33668.8 ± 1997.1 | 30355.3 ± 1631.8 | 6.55 ± 0.39 | **7.26** ± 0.39 | 1.11 ± 0.09 | 1.3e-07 / 3.0e-07 | 1.3e-07 / 3.5e-07 |
| VRR_H_F | 223909.4 ± 581.5 | 26289.9 ± 845.8 | 29744.2 ± 2975.4 | 8.52 ± 0.27 | **7.53** ± 0.75 | 0.88 ± 0.09 | 7.1e-08 / 3.3e-07 | 1.3e-07 / 4.2e-07 |
| VRR_I_D | 195310.3 ± 590.0 | 20395.0 ± 635.7 | 20477.4 ± 1838.1 | 9.58 ± 0.30 | **9.54** ± 0.86 | 1.00 ± 0.09 | 9.7e-08 / 4.1e-07 | 2.2e-07 / 4.9e-07 |
| VRR_J_P | 105675.9 ± 203.6 | 17852.0 ± 657.6 | 16582.7 ± 307.8 | 5.92 ± 0.22 | **6.37** ± 0.12 | 1.08 ± 0.04 | 1.9e-07 / 2.7e-07 | 1.9e-07 / 3.1e-07 |
| VRR_K_S | 23405.1 ± 659.1 | 10577.3 ± 118.7 | 9771.5 ± 316.0 | 2.21 ± 0.07 | **2.40** ± 0.10 | 1.08 ± 0.04 | 1.2e-07 / 1.8e-07 | 1.2e-07 / 2.4e-07 |
| VRR_P_J | 71309.9 ± 324.4 | 21903.1 ± 1508.1 | 19725.5 ± 679.1 | 3.26 ± 0.22 | **3.62** ± 0.13 | 1.11 ± 0.09 | 8.9e-08 / 1.8e-07 | 8.6e-08 / 3.1e-07 |
| VRR_S_K | 23351.3 ± 975.0 | 10693.8 ± 185.6 | 13982.8 ± 8921.3 | 2.18 ± 0.10 | **1.67** ± 1.07 | 0.76 ± 0.49 | 1.1e-07 / 1.4e-07 | 1.0e-07 / 1.6e-07 |
| HRR_P_P | 866.1 ± 124.1 | 856.4 ± 91.6 | 875.0 ± 96.2 | 1.01 ± 0.18 | **0.99** ± 0.18 | 0.98 ± 0.15 | 1.4e-07 / 2.7e-07 | 1.6e-07 / 1.7e-07 |
| HRR_D_P | 1339.2 ± 105.0 | 1422.5 ± 86.4 | 1442.6 ± 140.0 | 0.94 ± 0.09 | **0.93** ± 0.12 | 0.99 ± 0.11 | 1.6e-07 / 2.1e-07 | 1.5e-07 / 1.8e-07 |
| HRR_P_D | 1333.7 ± 137.5 | 1406.4 ± 81.0 | 1392.5 ± 72.8 | 0.95 ± 0.11 | **0.96** ± 0.11 | 1.01 ± 0.08 | 1.4e-07 / 6.4e-07 | 1.3e-07 / 4.7e-07 |
| HRR_D_D | 3951.5 ± 279.4 | 2463.5 ± 36.8 | 2493.5 ± 44.7 | 1.60 ± 0.12 | **1.58** ± 0.12 | 0.99 ± 0.02 | 1.5e-07 / 2.3e-07 | 1.7e-07 / 2.0e-07 |
| HRR_F_P | 2761.2 ± 414.6 | 2229.3 ± 100.3 | 2330.8 ± 79.7 | 1.24 ± 0.19 | **1.18** ± 0.18 | 0.96 ± 0.05 | 1.5e-07 / 3.8e-07 | 1.6e-07 / 3.8e-07 |
| HRR_P_F | 2697.4 ± 355.3 | 2393.4 ± 50.6 | 2412.6 ± 117.9 | 1.13 ± 0.15 | **1.12** ± 0.16 | 0.99 ± 0.05 | 2.1e-07 / 7.3e-07 | 1.5e-07 / 4.2e-07 |
| HRR_D_F | 6673.0 ± 148.7 | 4082.7 ± 85.0 | 3925.5 ± 65.7 | 1.63 ± 0.05 | **1.70** ± 0.05 | 1.04 ± 0.03 | 4.0e-07 / 1.9e-06 | 2.6e-07 / 9.2e-07 |
| HRR_F_D | 6825.0 ± 265.5 | 4081.7 ± 127.3 | 4049.0 ± 111.5 | 1.67 ± 0.08 | **1.69** ± 0.08 | 1.01 ± 0.04 | 1.7e-07 / 5.8e-07 | 1.6e-07 / 3.0e-07 |
| HRR_G_P | 5913.4 ± 746.9 | 3736.7 ± 90.4 | 3782.9 ± 80.9 | 1.58 ± 0.20 | **1.56** ± 0.20 | 0.99 ± 0.03 | 1.5e-07 / 4.2e-07 | 1.4e-07 / 2.4e-07 |
| HRR_P_G | 5836.8 ± 278.1 | 3677.2 ± 172.6 | 3641.9 ± 85.2 | 1.59 ± 0.11 | **1.60** ± 0.09 | 1.01 ± 0.05 | 2.7e-07 / 5.7e-07 | 2.2e-07 / 2.4e-07 |
| HRR_D_G | 14326.2 ± 364.8 | 6872.9 ± 132.8 | 6640.5 ± 147.2 | 2.08 ± 0.07 | **2.16** ± 0.07 | 1.03 ± 0.03 | 2.7e-07 / 9.9e-07 | 2.0e-07 / 8.9e-07 |
| HRR_F_F | 15594.1 ± 765.4 | 9950.7 ± 238.6 | 8980.8 ± 386.0 | 1.57 ± 0.09 | **1.74** ± 0.11 | 1.11 ± 0.05 | 1.3e-07 / 6.7e-07 | 8.6e-08 / 3.1e-07 |
| HRR_G_D | 13675.9 ± 405.2 | 6879.3 ± 215.6 | 6096.7 ± 99.4 | 1.99 ± 0.09 | **2.24** ± 0.08 | 1.13 ± 0.04 | 1.4e-07 / 8.3e-07 | 1.5e-07 / 4.2e-07 |
| HRR_H_P | 10538.9 ± 292.3 | 5896.5 ± 141.3 | 5617.6 ± 88.8 | 1.79 ± 0.07 | **1.88** ± 0.06 | 1.05 ± 0.03 | 9.7e-08 / 5.2e-07 | 1.1e-07 / 2.7e-07 |
| HRR_P_H | 10955.7 ± 329.9 | 6088.4 ± 93.8 | 5809.0 ± 102.8 | 1.80 ± 0.06 | **1.89** ± 0.07 | 1.05 ± 0.02 | 1.6e-07 / 5.2e-07 | 1.2e-07 / 3.0e-07 |
| HRR_D_H | 25224.3 ± 968.6 | 14223.3 ± 490.2 | 12002.0 ± 669.0 | 1.77 ± 0.09 | **2.10** ± 0.14 | 1.19 ± 0.08 | 2.6e-07 / 9.5e-07 | 2.4e-07 / 7.0e-07 |
| HRR_F_G | 28959.9 ± 1113.1 | 14462.1 ± 416.9 | 12339.6 ± 614.3 | 2.00 ± 0.10 | **2.35** ± 0.15 | 1.17 ± 0.07 | 4.3e-07 / 2.8e-06 | 2.5e-07 / 2.6e-06 |
| HRR_G_F | 29829.7 ± 991.8 | 14449.7 ± 925.6 | 12090.2 ± 555.0 | 2.06 ± 0.15 | **2.47** ± 0.14 | 1.20 ± 0.09 | 1.1e-07 / 8.6e-07 | 7.6e-08 / 4.0e-07 |
| HRR_H_D | 23511.8 ± 1684.3 | 13628.6 ± 1151.4 | 11317.6 ± 773.1 | 1.73 ± 0.19 | **2.08** ± 0.21 | 1.20 ± 0.13 | 8.2e-08 / 7.8e-07 | 8.7e-08 / 4.6e-07 |
| HRR_I_P | 19761.6 ± 804.3 | 9343.2 ± 258.3 | 8773.5 ± 585.9 | 2.12 ± 0.10 | **2.25** ± 0.18 | 1.06 ± 0.08 | 7.6e-08 / 5.2e-07 | 8.4e-08 / 4.0e-07 |
| HRR_P_I | 20956.3 ± 1624.6 | 9690.2 ± 226.6 | 8807.2 ± 221.9 | 2.16 ± 0.18 | **2.38** ± 0.19 | 1.10 ± 0.04 | 2.5e-07 / 5.3e-07 | 1.9e-07 / 3.7e-07 |
| HRR_D_I | 41119.6 ± 397.3 | 18399.4 ± 662.8 | 15872.9 ± 451.6 | 2.23 ± 0.08 | **2.59** ± 0.08 | 1.16 ± 0.05 | 1.1e-07 / 6.8e-07 | 8.0e-08 / 5.8e-07 |
| HRR_F_H | 43944.1 ± 326.7 | 19126.6 ± 1838.6 | 14202.9 ± 1156.6 | 2.30 ± 0.22 | **3.09** ± 0.25 | 1.35 ± 0.17 | 1.8e-07 / 2.3e-06 | 1.6e-07 / 1.9e-06 |
| HRR_G_G | 45290.5 ± 741.0 | 18875.4 ± 486.3 | 14300.5 ± 706.2 | 2.40 ± 0.07 | **3.17** ± 0.16 | 1.32 ± 0.07 | 8.3e-08 / 5.5e-07 | 1.1e-07 / 4.6e-07 |
| HRR_H_F | 44324.7 ± 2375.0 | 18008.7 ± 540.1 | 15053.4 ± 1047.2 | 2.46 ± 0.15 | **2.94** ± 0.26 | 1.20 ± 0.09 | 1.6e-07 / 8.6e-07 | 1.6e-07 / 5.4e-07 |
| HRR_I_D | 41203.9 ± 484.3 | 18516.8 ± 872.7 | 16233.6 ± 823.4 | 2.23 ± 0.11 | **2.54** ± 0.13 | 1.14 ± 0.08 | 1.1e-07 / 6.9e-07 | 1.6e-07 / 8.7e-07 |
| HRR_J_P | 32997.8 ± 1175.7 | 16134.3 ± 221.2 | 14405.0 ± 283.7 | 2.05 ± 0.08 | **2.29** ± 0.09 | 1.12 ± 0.03 | 1.3e-07 / 5.9e-07 | 1.9e-07 / 3.6e-07 |
| HRR_P_J | 32874.3 ± 696.6 | 16166.3 ± 382.6 | 14325.1 ± 493.9 | 2.03 ± 0.06 | **2.29** ± 0.09 | 1.13 ± 0.05 | 1.4e-07 / 3.5e-07 | 8.6e-08 / 3.1e-07 |

#### clang 22.1.8

##### clang 22.1.8, double, nprim = 1

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 51.1 ± 4.6 | 48.1 ± 3.6 | 51.9 ± 6.5 | 1.06 ± 0.12 | **0.98** ± 0.15 | 0.93 ± 0.14 | 1.2e-16 / 7.7e-17 | 1.2e-16 / 7.7e-17 |
| VRR_S_P | 48.8 ± 4.4 | 46.6 ± 3.5 | 46.7 ± 3.8 | 1.05 ± 0.12 | **1.05** ± 0.13 | 1.00 ± 0.11 | 9.6e-17 / 1.4e-16 | 9.6e-17 / 1.4e-16 |
| VRR_D_S | 71.2 ± 0.7 | 69.8 ± 0.5 | 70.8 ± 2.4 | 1.02 ± 0.01 | **1.01** ± 0.04 | 0.99 ± 0.03 | 9.6e-17 / 1.3e-16 | 9.6e-17 / 1.3e-16 |
| VRR_P_P | 96.3 ± 4.2 | 79.4 ± 4.7 | 81.5 ± 2.6 | 1.21 ± 0.09 | **1.18** ± 0.06 | 0.97 ± 0.07 | 1.1e-16 / 2.0e-16 | 1.1e-16 / 2.0e-16 |
| VRR_S_D | 65.7 ± 6.3 | 64.6 ± 6.5 | 64.6 ± 6.2 | 1.02 ± 0.14 | **1.02** ± 0.14 | 1.00 ± 0.14 | 1.9e-16 / 2.4e-16 | 1.9e-16 / 2.4e-16 |
| VRR_D_P | 389.2 ± 121.4 | 177.9 ± 8.6 | 177.4 ± 8.0 | 2.19 ± 0.69 | **2.19** ± 0.69 | 1.00 ± 0.07 | 1.1e-16 / 1.9e-16 | 1.1e-16 / 1.9e-16 |
| VRR_F_S | 148.6 ± 8.9 | 133.2 ± 5.9 | 131.0 ± 6.8 | 1.12 ± 0.08 | **1.13** ± 0.09 | 1.02 ± 0.07 | 1.2e-16 / 1.8e-16 | 1.2e-16 / 1.8e-16 |
| VRR_P_D | 326.1 ± 51.8 | 191.9 ± 8.6 | 190.9 ± 7.3 | 1.70 ± 0.28 | **1.71** ± 0.28 | 1.01 ± 0.06 | 1.4e-16 / 2.3e-16 | 1.4e-16 / 2.3e-16 |
| VRR_S_F | 147.6 ± 8.4 | 128.1 ± 6.2 | 128.2 ± 6.5 | 1.15 ± 0.09 | **1.15** ± 0.09 | 1.00 ± 0.07 | 1.1e-16 / 3.1e-16 | 1.2e-16 / 2.9e-16 |
| VRR_D_D | 1479.9 ± 89.1 | 465.8 ± 25.8 | 442.6 ± 20.9 | 3.18 ± 0.26 | **3.34** ± 0.26 | 1.05 ± 0.08 | 2.1e-16 / 3.3e-16 | 1.6e-16 / 2.0e-16 |
| VRR_F_P | 1179.6 ± 44.5 | 352.2 ± 14.3 | 344.8 ± 15.1 | 3.35 ± 0.19 | **3.42** ± 0.20 | 1.02 ± 0.06 | 1.8e-16 / 2.2e-16 | 1.2e-16 / 2.2e-16 |
| VRR_G_S | 334.3 ± 10.3 | 270.5 ± 17.0 | 253.4 ± 12.5 | 1.24 ± 0.09 | **1.32** ± 0.08 | 1.07 ± 0.09 | 1.0e-16 / 2.4e-16 | 1.4e-16 / 2.4e-16 |
| VRR_P_F | 950.6 ± 153.0 | 430.2 ± 44.5 | 428.2 ± 46.6 | 2.21 ± 0.42 | **2.22** ± 0.43 | 1.00 ± 0.15 | 1.4e-16 / 5.1e-16 | 1.8e-16 / 3.8e-16 |
| VRR_S_G | 339.4 ± 13.1 | 258.0 ± 6.4 | 243.8 ± 9.5 | 1.32 ± 0.06 | **1.39** ± 0.08 | 1.06 ± 0.05 | 1.4e-16 / 4.6e-16 | 1.4e-16 / 3.7e-16 |
| VRR_D_F | 3321.7 ± 129.5 | 1602.9 ± 48.7 | 1511.3 ± 107.2 | 2.07 ± 0.10 | **2.20** ± 0.18 | 1.06 ± 0.08 | 2.8e-16 / 4.4e-16 | 2.2e-16 / 2.9e-16 |
| VRR_F_D | 3552.9 ± 352.0 | 1160.4 ± 79.5 | 1001.7 ± 88.3 | 3.06 ± 0.37 | **3.55** ± 0.47 | 1.16 ± 0.13 | 1.7e-16 / 2.8e-16 | 2.3e-16 / 1.7e-16 |
| VRR_G_P | 2404.2 ± 167.4 | 647.1 ± 25.9 | 610.6 ± 28.9 | 3.72 ± 0.30 | **3.94** ± 0.33 | 1.06 ± 0.07 | 1.4e-16 / 2.0e-16 | 1.4e-16 / 1.7e-16 |
| VRR_H_S | 685.6 ± 59.1 | 476.3 ± 2.7 | 443.1 ± 12.8 | 1.44 ± 0.12 | **1.55** ± 0.14 | 1.08 ± 0.03 | 1.0e-16 / 1.8e-16 | 1.1e-16 / 1.8e-16 |
| VRR_P_G | 1964.8 ± 274.9 | 920.3 ± 86.8 | 918.2 ± 119.0 | 2.14 ± 0.36 | **2.14** ± 0.41 | 1.00 ± 0.16 | 3.1e-16 / 4.8e-16 | 2.2e-16 / 4.4e-16 |
| VRR_S_H | 681.6 ± 40.1 | 474.0 ± 2.4 | 465.8 ± 17.4 | 1.44 ± 0.08 | **1.46** ± 0.10 | 1.02 ± 0.04 | 2.9e-16 / 4.0e-16 | 1.7e-16 / 4.0e-16 |
| VRR_D_G | 6066.3 ± 298.0 | 3236.4 ± 189.6 | 2826.8 ± 122.9 | 1.87 ± 0.14 | **2.15** ± 0.14 | 1.14 ± 0.08 | 1.9e-16 / 5.4e-16 | 1.4e-16 / 3.3e-16 |
| VRR_F_F | 7602.1 ± 304.1 | 2783.7 ± 70.8 | 2794.1 ± 198.3 | 2.73 ± 0.13 | **2.72** ± 0.22 | 1.00 ± 0.08 | 1.2e-16 / 3.5e-16 | 1.3e-16 / 2.7e-16 |
| VRR_G_D | 6774.8 ± 503.7 | 2025.4 ± 128.1 | 1988.8 ± 47.0 | 3.34 ± 0.33 | **3.41** ± 0.27 | 1.02 ± 0.07 | 1.4e-16 / 3.8e-16 | 1.3e-16 / 2.1e-16 |
| VRR_H_P | 4749.7 ± 292.4 | 1183.0 ± 121.1 | 1137.6 ± 97.8 | 4.01 ± 0.48 | **4.18** ± 0.44 | 1.04 ± 0.14 | 1.6e-16 / 2.0e-16 | 2.2e-16 / 1.7e-16 |
| VRR_I_S | 1187.1 ± 41.3 | 733.3 ± 9.7 | 704.7 ± 5.2 | 1.62 ± 0.06 | **1.68** ± 0.06 | 1.04 ± 0.02 | 2.9e-16 / 1.7e-16 | 1.9e-16 / 1.7e-16 |
| VRR_P_H | 3359.5 ± 243.5 | 1616.1 ± 118.5 | 1443.2 ± 75.0 | 2.08 ± 0.21 | **2.33** ± 0.21 | 1.12 ± 0.10 | 1.3e-16 / 4.7e-16 | 1.2e-16 / 3.7e-16 |
| VRR_S_I | 1304.8 ± 131.1 | 747.5 ± 9.3 | 712.0 ± 2.0 | 1.75 ± 0.18 | **1.83** ± 0.18 | 1.05 ± 0.01 | 1.2e-16 / 4.9e-16 | 1.4e-16 / 4.9e-16 |
| VRR_D_H | 11518.8 ± 147.1 | 5348.8 ± 487.6 | 5778.9 ± 292.1 | 2.15 ± 0.20 | **1.99** ± 0.10 | 0.93 ± 0.10 | 2.7e-16 / 5.3e-16 | 2.6e-16 / 4.1e-16 |
| VRR_F_G | 15163.4 ± 44.9 | 5170.0 ± 384.8 | 5286.0 ± 500.4 | 2.93 ± 0.22 | **2.87** ± 0.27 | 0.98 ± 0.12 | 2.4e-16 / 5.5e-16 | 4.5e-16 / 3.4e-16 |
| VRR_G_F | 17391.3 ± 203.9 | 4141.4 ± 482.1 | 3919.5 ± 130.1 | 4.20 ± 0.49 | **4.44** ± 0.16 | 1.06 ± 0.13 | 3.1e-16 / 3.5e-16 | 3.5e-16 / 2.8e-16 |
| VRR_H_D | 15936.8 ± 150.5 | 3168.4 ± 58.0 | 2926.1 ± 63.2 | 5.03 ± 0.10 | **5.45** ± 0.13 | 1.08 ± 0.03 | 2.0e-16 / 3.3e-16 | 2.8e-16 / 2.9e-16 |
| VRR_I_P | 9817.5 ± 60.1 | 1944.4 ± 128.9 | 1882.5 ± 74.6 | 5.05 ± 0.34 | **5.22** ± 0.21 | 1.03 ± 0.08 | 2.3e-16 / 2.9e-16 | 2.3e-16 / 1.9e-16 |
| VRR_J_S | 2206.3 ± 148.1 | 1187.1 ± 5.8 | 1081.3 ± 22.8 | 1.86 ± 0.13 | **2.04** ± 0.14 | 1.10 ± 0.02 | 1.5e-16 / 3.4e-16 | 1.4e-16 / 2.5e-16 |
| VRR_P_I | 5698.6 ± 111.4 | 2595.8 ± 116.4 | 2591.9 ± 145.7 | 2.20 ± 0.11 | **2.20** ± 0.13 | 1.00 ± 0.07 | 2.9e-16 / 5.6e-16 | 1.7e-16 / 4.6e-16 |
| VRR_S_J | 2224.0 ± 99.3 | 1187.5 ± 34.9 | 1122.6 ± 12.7 | 1.87 ± 0.10 | **1.98** ± 0.09 | 1.06 ± 0.03 | 1.6e-16 / 5.2e-16 | 1.5e-16 / 5.2e-16 |
| VRR_D_I | 18751.5 ± 179.9 | 7689.7 ± 688.0 | 8265.9 ± 200.4 | 2.44 ± 0.22 | **2.27** ± 0.06 | 0.93 ± 0.09 | 3.0e-16 / 6.0e-16 | 3.0e-16 / 4.4e-16 |
| VRR_F_H | 26745.4 ± 273.7 | 8874.7 ± 611.1 | 7968.0 ± 558.9 | 3.01 ± 0.21 | **3.36** ± 0.24 | 1.11 ± 0.11 | 2.9e-16 / 5.4e-16 | 2.0e-16 / 5.7e-16 |
| VRR_G_G | 32247.8 ± 276.2 | 7585.6 ± 320.8 | 7171.5 ± 518.3 | 4.25 ± 0.18 | **4.50** ± 0.33 | 1.06 ± 0.09 | 2.0e-16 / 4.4e-16 | 2.0e-16 / 6.0e-16 |
| VRR_H_F | 34015.2 ± 294.6 | 6278.3 ± 487.2 | 5696.2 ± 330.5 | 5.42 ± 0.42 | **5.97** ± 0.35 | 1.10 ± 0.11 | 2.1e-16 / 3.3e-16 | 2.2e-16 / 3.6e-16 |
| VRR_I_D | 28530.5 ± 232.5 | 4871.7 ± 449.0 | 4418.0 ± 374.0 | 5.86 ± 0.54 | **6.46** ± 0.55 | 1.10 ± 0.14 | 2.1e-16 / 4.3e-16 | 2.4e-16 / 2.3e-16 |
| VRR_J_P | 15592.3 ± 214.6 | 3078.8 ± 281.4 | 2672.6 ± 199.4 | 5.06 ± 0.47 | **5.83** ± 0.44 | 1.15 ± 0.14 | 1.7e-16 / 3.3e-16 | 2.5e-16 / 2.8e-16 |
| VRR_K_S | 3522.3 ± 71.4 | 1711.9 ± 42.7 | 1493.5 ± 11.6 | 2.06 ± 0.07 | **2.36** ± 0.05 | 1.15 ± 0.03 | 1.8e-16 / 2.4e-16 | 2.4e-16 / 2.4e-16 |
| VRR_P_J | 10165.2 ± 58.6 | 3906.2 ± 392.5 | 4023.4 ± 307.7 | 2.60 ± 0.26 | **2.53** ± 0.19 | 0.97 ± 0.12 | 2.0e-16 / 6.5e-16 | 2.0e-16 / 4.2e-16 |
| VRR_S_K | 3580.8 ± 192.7 | 1724.3 ± 50.1 | 1614.6 ± 17.5 | 2.08 ± 0.13 | **2.22** ± 0.12 | 1.07 ± 0.03 | 3.2e-16 / 5.7e-16 | 2.5e-16 / 5.4e-16 |
| HRR_P_P | 186.1 ± 7.4 | 118.3 ± 5.2 | 113.7 ± 4.5 | 1.57 ± 0.09 | **1.64** ± 0.09 | 1.04 ± 0.06 | 1.1e-16 / 9.3e-17 | 1.1e-16 / 1.3e-16 |
| HRR_D_P | 338.4 ± 5.8 | 237.0 ± 7.2 | 237.0 ± 5.5 | 1.43 ± 0.05 | **1.43** ± 0.04 | 1.00 ± 0.04 | 1.4e-16 / 1.9e-16 | 1.1e-16 / 1.9e-16 |
| HRR_P_D | 315.9 ± 1.9 | 238.0 ± 3.2 | 237.5 ± 5.1 | 1.33 ± 0.02 | **1.33** ± 0.03 | 1.00 ± 0.03 | 1.4e-16 / 5.6e-16 | 1.8e-16 / 4.7e-16 |
| HRR_D_D | 1272.5 ± 123.5 | 582.5 ± 23.1 | 601.2 ± 70.3 | 2.18 ± 0.23 | **2.12** ± 0.32 | 0.97 ± 0.12 | 2.2e-16 / 2.9e-16 | 2.0e-16 / 2.0e-16 |
| HRR_F_P | 1029.7 ± 168.1 | 508.9 ± 44.9 | 472.1 ± 18.1 | 2.02 ± 0.38 | **2.18** ± 0.37 | 1.08 ± 0.10 | 1.4e-16 / 2.7e-16 | 1.2e-16 / 2.2e-16 |
| HRR_P_F | 988.5 ± 108.0 | 480.6 ± 17.5 | 465.0 ± 15.3 | 2.06 ± 0.24 | **2.13** ± 0.24 | 1.03 ± 0.05 | 2.2e-16 / 6.9e-16 | 1.7e-16 / 4.9e-16 |
| HRR_D_F | 2898.9 ± 188.8 | 1599.5 ± 25.7 | 1449.4 ± 64.6 | 1.81 ± 0.12 | **2.00** ± 0.16 | 1.10 ± 0.05 | 2.8e-16 / 2.6e-15 | 3.2e-16 / 1.6e-15 |
| HRR_F_D | 2762.8 ± 220.5 | 1580.3 ± 58.3 | 1520.7 ± 49.1 | 1.75 ± 0.15 | **1.82** ± 0.16 | 1.04 ± 0.05 | 1.7e-16 / 4.3e-16 | 1.8e-16 / 2.8e-16 |
| HRR_G_P | 1898.4 ± 133.3 | 916.4 ± 9.6 | 910.4 ± 5.9 | 2.07 ± 0.15 | **2.09** ± 0.15 | 1.01 ± 0.01 | 1.4e-16 / 1.7e-16 | 1.4e-16 / 1.7e-16 |
| HRR_P_G | 1885.0 ± 87.3 | 999.7 ± 59.3 | 974.9 ± 40.6 | 1.89 ± 0.14 | **1.93** ± 0.12 | 1.03 ± 0.07 | 3.1e-16 / 6.7e-16 | 2.2e-16 / 5.2e-16 |
| HRR_D_G | 4888.1 ± 550.3 | 2950.3 ± 34.8 | 2445.6 ± 120.0 | 1.66 ± 0.19 | **2.00** ± 0.25 | 1.21 ± 0.06 | 1.4e-16 / 2.6e-15 | 1.5e-16 / 2.5e-15 |
| HRR_F_F | 6327.9 ± 114.5 | 4176.6 ± 104.0 | 2634.8 ± 33.3 | 1.52 ± 0.05 | **2.40** ± 0.05 | 1.59 ± 0.04 | 1.9e-16 / 7.1e-16 | 1.9e-16 / 2.7e-16 |
| HRR_G_D | 5341.3 ± 230.4 | 2675.1 ± 43.1 | 2869.6 ± 202.1 | 2.00 ± 0.09 | **1.86** ± 0.15 | 0.93 ± 0.07 | 1.9e-16 / 3.3e-16 | 1.3e-16 / 2.1e-16 |
| HRR_H_P | 3207.9 ± 104.0 | 1934.5 ± 49.6 | 1901.2 ± 48.1 | 1.66 ± 0.07 | **1.69** ± 0.07 | 1.02 ± 0.04 | 2.3e-16 / 2.5e-16 | 2.2e-16 / 1.7e-16 |
| HRR_P_H | 3605.5 ± 223.1 | 1945.5 ± 39.1 | 1897.9 ± 36.3 | 1.85 ± 0.12 | **1.90** ± 0.12 | 1.03 ± 0.03 | 1.8e-16 / 8.7e-16 | 1.2e-16 / 4.8e-16 |
| HRR_D_H | 9030.8 ± 693.2 | 4883.0 ± 338.2 | 3905.5 ± 172.4 | 1.85 ± 0.19 | **2.31** ± 0.20 | 1.25 ± 0.10 | 2.5e-16 / 2.7e-15 | 2.5e-16 / 2.8e-15 |
| HRR_F_G | 9995.3 ± 729.7 | 5944.5 ± 392.6 | 4909.8 ± 193.4 | 1.68 ± 0.17 | **2.04** ± 0.17 | 1.21 ± 0.09 | 2.5e-16 / 1.1e-14 | 2.7e-16 / 8.7e-15 |
| HRR_G_F | 10523.5 ± 528.4 | 7467.4 ± 168.9 | 4458.3 ± 300.3 | 1.41 ± 0.08 | **2.36** ± 0.20 | 1.67 ± 0.12 | 3.3e-16 / 5.4e-16 | 3.8e-16 / 2.8e-16 |
| HRR_H_D | 8774.6 ± 151.7 | 5299.3 ± 426.7 | 4657.0 ± 281.1 | 1.66 ± 0.14 | **1.88** ± 0.12 | 1.14 ± 0.11 | 2.5e-16 / 3.6e-16 | 3.5e-16 / 1.9e-16 |
| HRR_I_P | 5339.5 ± 197.5 | 3172.0 ± 211.8 | 2979.4 ± 164.8 | 1.68 ± 0.13 | **1.79** ± 0.12 | 1.06 ± 0.09 | 2.2e-16 / 2.8e-16 | 1.9e-16 / 1.9e-16 |
| HRR_P_I | 5733.4 ± 345.2 | 3054.8 ± 145.7 | 2875.8 ± 175.5 | 1.88 ± 0.14 | **1.99** ± 0.17 | 1.06 ± 0.08 | 2.0e-16 / 8.2e-16 | 2.0e-16 / 4.6e-16 |
| HRR_D_I | 13147.3 ± 338.7 | 7231.0 ± 312.1 | 6124.3 ± 246.5 | 1.82 ± 0.09 | **2.15** ± 0.10 | 1.18 ± 0.07 | 3.0e-16 / 4.6e-15 | 1.9e-16 / 1.8e-15 |
| HRR_F_H | 16076.9 ± 993.6 | 11233.6 ± 1238.4 | 5614.4 ± 82.5 | 1.43 ± 0.18 | **2.86** ± 0.18 | 2.00 ± 0.22 | 2.9e-16 / 1.5e-14 | 2.1e-16 / 7.9e-15 |
| HRR_G_G | 16446.5 ± 1120.1 | 11706.3 ± 414.2 | 5812.0 ± 89.7 | 1.40 ± 0.11 | **2.83** ± 0.20 | 2.01 ± 0.08 | 2.0e-16 / 9.4e-16 | 2.3e-16 / 6.0e-16 |
| HRR_H_F | 17628.3 ± 816.0 | 10719.2 ± 551.0 | 6285.0 ± 320.6 | 1.64 ± 0.11 | **2.80** ± 0.19 | 1.71 ± 0.12 | 2.3e-16 / 4.7e-16 | 2.4e-16 / 3.8e-16 |
| HRR_I_D | 13552.3 ± 563.8 | 7384.4 ± 192.3 | 7012.5 ± 699.2 | 1.84 ± 0.09 | **1.93** ± 0.21 | 1.05 ± 0.11 | 2.4e-16 / 3.1e-16 | 2.3e-16 / 2.3e-16 |
| HRR_J_P | 8224.3 ± 469.3 | 4965.4 ± 108.4 | 4535.0 ± 122.2 | 1.66 ± 0.10 | **1.81** ± 0.11 | 1.09 ± 0.04 | 2.8e-16 / 2.8e-16 | 2.5e-16 / 2.8e-16 |
| HRR_P_J | 8970.1 ± 723.7 | 4901.5 ± 488.4 | 3924.9 ± 195.9 | 1.83 ± 0.23 | **2.29** ± 0.22 | 1.25 ± 0.14 | 4.0e-16 / 7.6e-16 | 2.0e-16 / 4.8e-16 |

##### clang 22.1.8, double, nprim = 2

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 106.7 ± 10.2 | 98.1 ± 6.6 | 98.3 ± 6.9 | 1.09 ± 0.13 | **1.09** ± 0.13 | 1.00 ± 0.10 | 1.3e-16 / 1.0e-16 | 1.2e-16 / 1.1e-16 |
| VRR_S_P | 106.4 ± 7.4 | 96.7 ± 5.2 | 95.4 ± 5.5 | 1.10 ± 0.10 | **1.11** ± 0.10 | 1.01 ± 0.08 | 1.3e-16 / 1.7e-16 | 1.3e-16 / 1.9e-16 |
| VRR_D_S | 146.2 ± 3.0 | 143.5 ± 1.9 | 138.9 ± 8.9 | 1.02 ± 0.03 | **1.05** ± 0.07 | 1.03 ± 0.07 | 1.5e-16 / 1.4e-16 | 1.6e-16 / 1.4e-16 |
| VRR_P_P | 200.2 ± 10.2 | 167.7 ± 12.6 | 167.8 ± 10.4 | 1.19 ± 0.11 | **1.19** ± 0.10 | 1.00 ± 0.10 | 1.2e-16 / 2.5e-16 | 1.7e-16 / 1.8e-16 |
| VRR_S_D | 143.8 ± 9.3 | 142.3 ± 11.3 | 140.3 ± 9.0 | 1.01 ± 0.10 | **1.02** ± 0.09 | 1.01 ± 0.10 | 1.5e-16 / 2.3e-16 | 1.5e-16 / 2.3e-16 |
| VRR_D_P | 742.0 ± 179.2 | 384.3 ± 22.2 | 383.4 ± 21.1 | 1.93 ± 0.48 | **1.94** ± 0.48 | 1.00 ± 0.08 | 1.2e-16 / 2.4e-16 | 1.4e-16 / 2.8e-16 |
| VRR_F_S | 307.9 ± 16.3 | 260.6 ± 13.3 | 261.5 ± 14.8 | 1.18 ± 0.09 | **1.18** ± 0.09 | 1.00 ± 0.08 | 1.9e-16 / 1.5e-16 | 2.0e-16 / 2.8e-16 |
| VRR_P_D | 673.5 ± 57.2 | 415.9 ± 20.6 | 412.4 ± 19.2 | 1.62 ± 0.16 | **1.63** ± 0.16 | 1.01 ± 0.07 | 1.6e-16 / 2.7e-16 | 1.7e-16 / 2.4e-16 |
| VRR_S_F | 314.6 ± 16.1 | 275.3 ± 14.6 | 275.2 ± 15.0 | 1.14 ± 0.08 | **1.14** ± 0.09 | 1.00 ± 0.08 | 1.5e-16 / 2.3e-16 | 2.6e-16 / 2.3e-16 |
| VRR_D_D | 3138.2 ± 189.0 | 1209.5 ± 98.3 | 1273.4 ± 72.7 | 2.59 ± 0.26 | **2.46** ± 0.20 | 0.95 ± 0.09 | 1.3e-16 / 2.7e-16 | 1.2e-16 / 4.4e-16 |
| VRR_F_P | 2512.7 ± 166.3 | 808.5 ± 41.8 | 792.2 ± 38.9 | 3.11 ± 0.26 | **3.17** ± 0.26 | 1.02 ± 0.07 | 1.3e-16 / 2.9e-16 | 1.2e-16 / 2.6e-16 |
| VRR_G_S | 750.2 ± 38.8 | 535.9 ± 30.7 | 515.3 ± 23.5 | 1.40 ± 0.11 | **1.46** ± 0.10 | 1.04 ± 0.08 | 1.8e-16 / 2.8e-16 | 1.4e-16 / 2.8e-16 |
| VRR_P_F | 2007.5 ± 413.8 | 957.6 ± 66.9 | 953.0 ± 67.1 | 2.10 ± 0.46 | **2.11** ± 0.46 | 1.00 ± 0.10 | 1.8e-16 / 2.8e-16 | 1.7e-16 / 2.8e-16 |
| VRR_S_G | 776.0 ± 77.8 | 528.5 ± 8.8 | 488.6 ± 14.6 | 1.47 ± 0.15 | **1.59** ± 0.17 | 1.08 ± 0.04 | 2.2e-16 / 2.1e-16 | 1.8e-16 / 2.7e-16 |
| VRR_D_F | 6959.2 ± 320.8 | 3768.5 ± 178.1 | 3532.8 ± 386.6 | 1.85 ± 0.12 | **1.97** ± 0.23 | 1.07 ± 0.13 | 1.9e-16 / 4.4e-16 | 2.1e-16 / 5.9e-16 |
| VRR_F_D | 7334.0 ± 673.2 | 2732.6 ± 147.0 | 2482.4 ± 83.5 | 2.68 ± 0.29 | **2.95** ± 0.29 | 1.10 ± 0.07 | 1.6e-16 / 3.2e-16 | 2.5e-16 / 5.6e-16 |
| VRR_G_P | 5190.9 ± 351.5 | 1460.9 ± 60.6 | 1444.0 ± 75.2 | 3.55 ± 0.28 | **3.59** ± 0.31 | 1.01 ± 0.07 | 2.6e-16 / 3.2e-16 | 2.3e-16 / 3.9e-16 |
| VRR_H_S | 1516.0 ± 62.1 | 957.9 ± 14.3 | 945.5 ± 31.8 | 1.58 ± 0.07 | **1.60** ± 0.09 | 1.01 ± 0.04 | 2.8e-16 / 2.0e-16 | 1.6e-16 / 2.1e-16 |
| VRR_P_G | 4115.3 ± 527.1 | 1959.5 ± 148.9 | 2076.4 ± 210.8 | 2.10 ± 0.31 | **1.98** ± 0.32 | 0.94 ± 0.12 | 1.1e-16 / 2.3e-16 | 1.3e-16 / 2.6e-16 |
| VRR_S_H | 1480.4 ± 121.7 | 943.2 ± 17.9 | 904.8 ± 16.4 | 1.57 ± 0.13 | **1.64** ± 0.14 | 1.04 ± 0.03 | 1.0e-16 / 2.6e-16 | 1.2e-16 / 2.6e-16 |
| VRR_D_G | 12588.6 ± 916.8 | 8459.8 ± 795.7 | 7052.0 ± 354.8 | 1.49 ± 0.18 | **1.79** ± 0.16 | 1.20 ± 0.13 | 2.0e-16 / 5.0e-16 | 1.8e-16 / 5.5e-16 |
| VRR_F_F | 15696.2 ± 695.7 | 6383.8 ± 139.5 | 6701.3 ± 295.9 | 2.46 ± 0.12 | **2.34** ± 0.15 | 0.95 ± 0.05 | 1.8e-16 / 4.8e-16 | 1.6e-16 / 8.1e-16 |
| VRR_G_D | 14316.2 ± 1029.1 | 5105.3 ± 312.1 | 4659.2 ± 169.8 | 2.80 ± 0.26 | **3.07** ± 0.25 | 1.10 ± 0.08 | 1.3e-16 / 4.2e-16 | 2.1e-16 / 5.8e-16 |
| VRR_H_P | 9551.2 ± 629.6 | 2781.1 ± 181.3 | 2607.6 ± 70.5 | 3.43 ± 0.32 | **3.66** ± 0.26 | 1.07 ± 0.08 | 2.6e-16 / 3.8e-16 | 2.0e-16 / 4.7e-16 |
| VRR_I_S | 2545.7 ± 88.4 | 1511.6 ± 15.1 | 1452.8 ± 13.9 | 1.68 ± 0.06 | **1.75** ± 0.06 | 1.04 ± 0.01 | 2.3e-16 / 3.1e-16 | 1.7e-16 / 2.3e-16 |
| VRR_P_H | 7079.7 ± 437.2 | 3578.7 ± 282.4 | 3214.4 ± 202.3 | 1.98 ± 0.20 | **2.20** ± 0.19 | 1.11 ± 0.11 | 2.0e-16 / 3.4e-16 | 1.5e-16 / 2.8e-16 |
| VRR_S_I | 2774.3 ± 187.1 | 1536.9 ± 25.9 | 1467.3 ± 31.5 | 1.81 ± 0.13 | **1.89** ± 0.13 | 1.05 ± 0.03 | 1.7e-16 / 3.0e-16 | 1.6e-16 / 3.0e-16 |
| VRR_D_H | 23137.2 ± 210.2 | 11299.5 ± 664.4 | 12090.0 ± 315.8 | 2.05 ± 0.12 | **1.91** ± 0.05 | 0.93 ± 0.06 | 1.6e-16 / 3.7e-16 | 1.8e-16 / 3.2e-16 |
| VRR_F_G | 30926.6 ± 126.6 | 11157.4 ± 415.9 | 12724.8 ± 497.2 | 2.77 ± 0.10 | **2.43** ± 0.10 | 0.88 ± 0.05 | 2.1e-16 / 5.0e-16 | 1.9e-16 / 1.4e-15 |
| VRR_G_F | 35088.7 ± 536.9 | 9720.5 ± 1098.7 | 9893.8 ± 219.2 | 3.61 ± 0.41 | **3.55** ± 0.10 | 0.98 ± 0.11 | 2.2e-16 / 8.3e-16 | 2.8e-16 / 1.3e-15 |
| VRR_H_D | 32425.1 ± 419.5 | 7575.7 ± 224.2 | 7147.8 ± 317.7 | 4.28 ± 0.14 | **4.54** ± 0.21 | 1.06 ± 0.06 | 1.5e-16 / 5.9e-16 | 1.9e-16 / 8.5e-16 |
| VRR_I_P | 19957.8 ± 61.7 | 4317.0 ± 215.3 | 3996.7 ± 147.9 | 4.62 ± 0.23 | **4.99** ± 0.19 | 1.08 ± 0.07 | 1.3e-16 / 5.4e-16 | 1.3e-16 / 5.3e-16 |
| VRR_J_S | 4563.4 ± 271.7 | 2453.0 ± 20.3 | 2223.0 ± 17.4 | 1.86 ± 0.11 | **2.05** ± 0.12 | 1.10 ± 0.01 | 2.8e-16 / 2.7e-16 | 1.2e-16 / 3.1e-16 |
| VRR_P_I | 11398.4 ± 803.9 | 5334.7 ± 272.6 | 5372.0 ± 294.1 | 2.14 ± 0.19 | **2.12** ± 0.19 | 0.99 ± 0.07 | 2.3e-16 / 3.3e-16 | 2.3e-16 / 4.7e-16 |
| VRR_S_J | 4703.8 ± 199.0 | 2421.5 ± 31.3 | 2278.2 ± 23.5 | 1.94 ± 0.09 | **2.06** ± 0.09 | 1.06 ± 0.02 | 2.4e-16 / 3.2e-16 | 2.0e-16 / 3.7e-16 |
| VRR_D_I | 37943.9 ± 347.5 | 15803.8 ± 271.8 | 17251.9 ± 573.0 | 2.40 ± 0.05 | **2.20** ± 0.08 | 0.92 ± 0.03 | 1.9e-16 / 5.6e-16 | 1.9e-16 / 6.5e-16 |
| VRR_F_H | 54257.9 ± 410.0 | 19408.6 ± 1138.9 | 17692.5 ± 629.7 | 2.80 ± 0.17 | **3.07** ± 0.11 | 1.10 ± 0.08 | 2.7e-16 / 7.1e-16 | 1.8e-16 / 1.4e-15 |
| VRR_G_G | 65298.3 ± 266.8 | 15730.8 ± 351.5 | 15227.8 ± 714.8 | 4.15 ± 0.09 | **4.29** ± 0.20 | 1.03 ± 0.05 | 2.1e-16 / 1.1e-15 | 2.4e-16 / 1.7e-15 |
| VRR_H_F | 69048.7 ± 420.8 | 13797.8 ± 183.8 | 12692.5 ± 266.9 | 5.00 ± 0.07 | **5.44** ± 0.12 | 1.09 ± 0.03 | 2.5e-16 / 1.4e-15 | 2.3e-16 / 1.7e-15 |
| VRR_I_D | 61686.2 ± 5827.3 | 9746.6 ± 398.3 | 9930.3 ± 803.4 | 6.33 ± 0.65 | **6.21** ± 0.77 | 0.98 ± 0.09 | 1.8e-16 / 7.0e-16 | 2.7e-16 / 1.2e-15 |
| VRR_J_P | 31836.9 ± 430.5 | 6674.0 ± 327.1 | 5866.0 ± 197.9 | 4.77 ± 0.24 | **5.43** ± 0.20 | 1.14 ± 0.07 | 2.3e-16 / 4.8e-16 | 2.5e-16 / 4.9e-16 |
| VRR_K_S | 7133.7 ± 192.5 | 3748.3 ± 39.7 | 3282.6 ± 89.0 | 1.90 ± 0.06 | **2.17** ± 0.08 | 1.14 ± 0.03 | 1.4e-16 / 4.0e-16 | 1.4e-16 / 2.6e-16 |
| VRR_P_J | 20448.8 ± 355.4 | 8409.1 ± 366.8 | 8701.9 ± 615.9 | 2.43 ± 0.11 | **2.35** ± 0.17 | 0.97 ± 0.08 | 3.0e-16 / 5.6e-16 | 2.2e-16 / 3.8e-16 |
| VRR_S_K | 7111.3 ± 394.9 | 3776.3 ± 254.9 | 3597.7 ± 152.3 | 1.88 ± 0.16 | **1.98** ± 0.14 | 1.05 ± 0.08 | 2.3e-16 / 3.1e-16 | 2.4e-16 / 4.9e-16 |
| HRR_P_P | 288.6 ± 22.0 | 199.1 ± 12.4 | 201.5 ± 12.3 | 1.45 ± 0.14 | **1.43** ± 0.14 | 0.99 ± 0.09 | 1.3e-16 / 2.7e-16 | 1.7e-16 / 1.9e-16 |
| HRR_D_P | 525.0 ± 10.1 | 390.3 ± 9.4 | 394.5 ± 14.2 | 1.35 ± 0.04 | **1.33** ± 0.05 | 0.99 ± 0.04 | 1.4e-16 / 3.3e-16 | 1.4e-16 / 2.8e-16 |
| HRR_P_D | 500.4 ± 13.7 | 397.2 ± 2.3 | 391.2 ± 6.9 | 1.26 ± 0.04 | **1.28** ± 0.04 | 1.02 ± 0.02 | 2.0e-16 / 6.6e-16 | 1.7e-16 / 4.0e-16 |
| HRR_D_D | 2221.7 ± 200.1 | 933.9 ± 21.5 | 932.1 ± 32.9 | 2.38 ± 0.22 | **2.38** ± 0.23 | 1.00 ± 0.04 | 1.5e-16 / 7.3e-16 | 1.9e-16 / 5.0e-16 |
| HRR_F_P | 1732.2 ± 306.3 | 790.4 ± 22.7 | 757.3 ± 12.6 | 2.19 ± 0.39 | **2.29** ± 0.41 | 1.04 ± 0.03 | 1.5e-16 / 5.0e-16 | 1.2e-16 / 2.6e-16 |
| HRR_P_F | 1665.2 ± 156.9 | 828.2 ± 32.9 | 791.8 ± 30.0 | 2.01 ± 0.21 | **2.10** ± 0.21 | 1.05 ± 0.06 | 2.3e-16 / 5.2e-16 | 1.7e-16 / 2.8e-16 |
| HRR_D_F | 4839.6 ± 251.6 | 2236.7 ± 43.7 | 2013.0 ± 68.9 | 2.16 ± 0.12 | **2.40** ± 0.15 | 1.11 ± 0.04 | 3.9e-16 / 1.4e-15 | 2.4e-16 / 8.4e-16 |
| HRR_F_D | 4573.9 ± 444.0 | 2241.9 ± 73.2 | 2095.8 ± 55.6 | 2.04 ± 0.21 | **2.18** ± 0.22 | 1.07 ± 0.05 | 2.2e-16 / 7.8e-16 | 1.6e-16 / 6.3e-16 |
| HRR_G_P | 3392.5 ± 300.5 | 1506.4 ± 6.8 | 1477.0 ± 14.2 | 2.25 ± 0.20 | **2.30** ± 0.20 | 1.02 ± 0.01 | 2.3e-16 / 4.2e-16 | 2.3e-16 / 3.9e-16 |
| HRR_P_G | 3361.4 ± 228.1 | 1613.6 ± 59.9 | 1520.7 ± 37.8 | 2.08 ± 0.16 | **2.21** ± 0.16 | 1.06 ± 0.05 | 1.7e-16 / 4.0e-16 | 1.3e-16 / 2.6e-16 |
| HRR_D_G | 7842.3 ± 1016.0 | 4049.2 ± 41.6 | 3584.3 ± 133.3 | 1.94 ± 0.25 | **2.19** ± 0.29 | 1.13 ± 0.04 | 2.8e-16 / 9.6e-16 | 2.8e-16 / 1.1e-15 |
| HRR_F_F | 9987.5 ± 242.7 | 5415.1 ± 296.0 | 3788.0 ± 68.7 | 1.84 ± 0.11 | **2.64** ± 0.08 | 1.43 ± 0.08 | 1.6e-16 / 1.2e-15 | 2.4e-16 / 8.1e-16 |
| HRR_G_D | 8491.5 ± 466.8 | 3852.6 ± 29.0 | 3715.0 ± 254.5 | 2.20 ± 0.12 | **2.29** ± 0.20 | 1.04 ± 0.07 | 1.5e-16 / 7.4e-16 | 2.2e-16 / 7.6e-16 |
| HRR_H_P | 5557.2 ± 145.5 | 2920.1 ± 81.0 | 2786.9 ± 53.1 | 1.90 ± 0.07 | **1.99** ± 0.06 | 1.05 ± 0.04 | 1.6e-16 / 6.8e-16 | 2.8e-16 / 4.7e-16 |
| HRR_P_H | 6356.9 ± 521.4 | 2918.9 ± 101.3 | 2752.5 ± 70.0 | 2.18 ± 0.19 | **2.31** ± 0.20 | 1.06 ± 0.05 | 2.1e-16 / 4.5e-16 | 1.5e-16 / 2.8e-16 |
| HRR_D_H | 14089.2 ± 1449.9 | 6743.3 ± 74.8 | 5581.8 ± 91.8 | 2.09 ± 0.22 | **2.52** ± 0.26 | 1.21 ± 0.02 | 1.9e-16 / 1.9e-15 | 2.8e-16 / 7.3e-16 |
| HRR_F_G | 15640.7 ± 1477.7 | 8155.3 ± 84.6 | 6664.4 ± 155.1 | 1.92 ± 0.18 | **2.35** ± 0.23 | 1.22 ± 0.03 | 2.4e-16 / 3.0e-15 | 2.5e-16 / 1.8e-15 |
| HRR_G_F | 15995.4 ± 851.2 | 9170.7 ± 155.2 | 6126.1 ± 253.5 | 1.74 ± 0.10 | **2.61** ± 0.18 | 1.50 ± 0.07 | 2.2e-16 / 2.2e-15 | 2.1e-16 / 1.2e-15 |
| HRR_H_D | 13456.8 ± 274.2 | 6955.0 ± 129.8 | 5854.6 ± 68.6 | 1.93 ± 0.05 | **2.30** ± 0.05 | 1.19 ± 0.03 | 2.8e-16 / 1.1e-15 | 1.8e-16 / 7.6e-16 |
| HRR_I_P | 9341.2 ± 486.2 | 4653.1 ± 166.7 | 4299.6 ± 165.7 | 2.01 ± 0.13 | **2.17** ± 0.14 | 1.08 ± 0.06 | 1.3e-16 / 6.2e-16 | 1.6e-16 / 5.7e-16 |
| HRR_P_I | 9688.3 ± 920.8 | 4681.7 ± 183.1 | 4226.1 ± 192.1 | 2.07 ± 0.21 | **2.29** ± 0.24 | 1.11 ± 0.07 | 2.3e-16 / 4.2e-16 | 2.3e-16 / 4.7e-16 |
| HRR_D_I | 20929.6 ± 800.9 | 10515.4 ± 207.1 | 10432.2 ± 2959.1 | 1.99 ± 0.09 | **2.01** ± 0.57 | 1.01 ± 0.29 | 3.7e-16 / 7.4e-16 | 2.6e-16 / 7.3e-16 |
| HRR_F_H | 25183.5 ± 1854.2 | 15395.2 ± 4750.5 | 8277.7 ± 103.0 | 1.64 ± 0.52 | **3.04** ± 0.23 | 1.86 ± 0.57 | 4.1e-16 / 1.8e-15 | 4.1e-16 / 1.9e-15 |
| HRR_G_G | 28752.6 ± 5492.2 | 15323.5 ± 1229.0 | 9065.5 ± 135.2 | 1.88 ± 0.39 | **3.17** ± 0.61 | 1.69 ± 0.14 | 2.4e-16 / 2.5e-15 | 2.4e-16 / 2.1e-15 |
| HRR_H_F | 27219.2 ± 1466.1 | 15139.9 ± 3864.0 | 8872.9 ± 590.5 | 1.80 ± 0.47 | **3.07** ± 0.26 | 1.71 ± 0.45 | 2.6e-16 / 2.7e-15 | 2.5e-16 / 2.4e-15 |
| HRR_I_D | 21073.3 ± 1241.0 | 9991.3 ± 127.3 | 9649.3 ± 1250.9 | 2.11 ± 0.13 | **2.18** ± 0.31 | 1.04 ± 0.13 | 1.6e-16 / 1.7e-15 | 2.7e-16 / 1.4e-15 |
| HRR_J_P | 14431.0 ± 1047.7 | 7622.9 ± 219.1 | 6510.3 ± 170.0 | 1.89 ± 0.15 | **2.22** ± 0.17 | 1.17 ± 0.05 | 2.1e-16 / 6.0e-16 | 2.5e-16 / 4.9e-16 |
| HRR_P_J | 15047.8 ± 1168.2 | 7886.6 ± 598.0 | 6933.5 ± 2172.5 | 1.91 ± 0.21 | **2.17** ± 0.70 | 1.14 ± 0.37 | 2.5e-16 / 5.0e-16 | 2.0e-16 / 3.8e-16 |

##### clang 22.1.8, double, nprim = 10

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 1086.7 ± 81.8 | 1107.1 ± 63.6 | 1080.8 ± 56.0 | 0.98 ± 0.09 | **1.01** ± 0.09 | 1.02 ± 0.08 | 2.5e-16 / 3.1e-16 | 1.5e-16 / 2.0e-16 |
| VRR_S_P | 1043.9 ± 88.9 | 1127.8 ± 68.7 | 1110.1 ± 53.9 | 0.93 ± 0.10 | **0.94** ± 0.09 | 1.02 ± 0.08 | 2.7e-16 / 2.7e-16 | 1.9e-16 / 2.1e-16 |
| VRR_D_S | 1602.6 ± 113.7 | 1657.4 ± 285.2 | 1547.9 ± 260.4 | 0.97 ± 0.18 | **1.04** ± 0.19 | 1.07 ± 0.26 | 3.3e-16 / 3.4e-16 | 2.2e-16 / 2.7e-16 |
| VRR_P_P | 2366.9 ± 107.7 | 2231.0 ± 189.2 | 2136.4 ± 298.1 | 1.06 ± 0.10 | **1.11** ± 0.16 | 1.04 ± 0.17 | 2.4e-16 / 2.9e-16 | 2.2e-16 / 2.6e-16 |
| VRR_S_D | 1726.4 ± 187.2 | 1721.0 ± 200.1 | 1506.3 ± 116.0 | 1.00 ± 0.16 | **1.15** ± 0.15 | 1.14 ± 0.16 | 2.2e-16 / 2.7e-16 | 2.2e-16 / 1.6e-16 |
| VRR_D_P | 4588.0 ± 1026.5 | 3971.9 ± 121.2 | 4117.2 ± 316.6 | 1.16 ± 0.26 | **1.11** ± 0.26 | 0.96 ± 0.08 | 2.4e-16 / 3.8e-16 | 3.7e-16 / 2.7e-16 |
| VRR_F_S | 2845.5 ± 470.2 | 2230.7 ± 255.1 | 2318.1 ± 457.0 | 1.28 ± 0.26 | **1.23** ± 0.32 | 0.96 ± 0.22 | 2.2e-16 / 4.1e-16 | 2.2e-16 / 2.0e-16 |
| VRR_P_D | 4807.3 ± 240.4 | 4051.0 ± 190.6 | 4119.5 ± 288.0 | 1.19 ± 0.08 | **1.17** ± 0.10 | 0.98 ± 0.08 | 1.9e-16 / 3.6e-16 | 1.9e-16 / 2.1e-16 |
| VRR_S_F | 2858.0 ± 243.7 | 2254.3 ± 211.6 | 2317.8 ± 347.7 | 1.27 ± 0.16 | **1.23** ± 0.21 | 0.97 ± 0.17 | 2.6e-16 / 3.4e-16 | 3.2e-16 / 2.2e-16 |
| VRR_D_D | 18000.9 ± 1291.3 | 7429.5 ± 184.6 | 6224.3 ± 79.1 | 2.42 ± 0.18 | **2.89** ± 0.21 | 1.19 ± 0.03 | 3.1e-16 / 4.5e-16 | 2.3e-16 / 3.3e-16 |
| VRR_F_P | 14244.2 ± 1265.4 | 5236.8 ± 105.0 | 5076.8 ± 188.1 | 2.72 ± 0.25 | **2.81** ± 0.27 | 1.03 ± 0.04 | 3.7e-16 / 4.8e-16 | 2.1e-16 / 3.2e-16 |
| VRR_G_S | 4795.9 ± 385.4 | 3231.5 ± 322.1 | 3359.6 ± 340.1 | 1.48 ± 0.19 | **1.43** ± 0.18 | 0.96 ± 0.14 | 3.1e-16 / 3.1e-16 | 2.5e-16 / 2.3e-16 |
| VRR_P_F | 12007.5 ± 1908.4 | 6461.3 ± 196.1 | 6425.3 ± 168.6 | 1.86 ± 0.30 | **1.87** ± 0.30 | 1.01 ± 0.04 | 3.1e-16 / 2.6e-16 | 3.2e-16 / 3.1e-16 |
| VRR_S_G | 5275.4 ± 806.2 | 3126.4 ± 102.0 | 2997.8 ± 65.2 | 1.69 ± 0.26 | **1.76** ± 0.27 | 1.04 ± 0.04 | 3.6e-16 / 3.5e-16 | 3.8e-16 / 2.1e-16 |
| VRR_D_F | 40072.3 ± 1126.5 | 15348.2 ± 304.8 | 13361.4 ± 232.7 | 2.61 ± 0.09 | **3.00** ± 0.10 | 1.15 ± 0.03 | 4.4e-16 / 4.7e-16 | 4.7e-16 / 4.6e-16 |
| VRR_F_D | 40447.6 ± 3690.1 | 12284.0 ± 601.2 | 10728.2 ± 272.5 | 3.29 ± 0.34 | **3.77** ± 0.36 | 1.15 ± 0.06 | 3.1e-16 / 5.8e-16 | 3.7e-16 / 3.8e-16 |
| VRR_G_P | 31513.2 ± 2250.3 | 9014.5 ± 123.5 | 8693.5 ± 259.6 | 3.50 ± 0.25 | **3.62** ± 0.28 | 1.04 ± 0.03 | 3.8e-16 / 3.1e-16 | 4.2e-16 / 2.8e-16 |
| VRR_H_S | 9832.7 ± 318.2 | 6663.4 ± 230.9 | 6316.0 ± 113.6 | 1.48 ± 0.07 | **1.56** ± 0.06 | 1.06 ± 0.04 | 3.0e-16 / 4.1e-16 | 3.0e-16 / 4.1e-16 |
| VRR_P_G | 27225.4 ± 2278.2 | 9359.7 ± 257.1 | 9797.4 ± 263.1 | 2.91 ± 0.26 | **2.78** ± 0.24 | 0.96 ± 0.04 | 3.2e-16 / 2.9e-16 | 3.0e-16 / 4.0e-16 |
| VRR_S_H | 9016.6 ± 672.0 | 6443.3 ± 149.6 | 6818.1 ± 244.4 | 1.40 ± 0.11 | **1.32** ± 0.11 | 0.95 ± 0.04 | 3.4e-16 / 2.9e-16 | 3.4e-16 / 2.5e-16 |
| VRR_D_G | 72762.7 ± 3649.0 | 34435.3 ± 1055.6 | 32461.5 ± 1253.9 | 2.11 ± 0.12 | **2.24** ± 0.14 | 1.06 ± 0.05 | 2.8e-16 / 3.4e-16 | 3.6e-16 / 3.0e-16 |
| VRR_F_F | 85107.0 ± 4070.6 | 30000.7 ± 1474.0 | 27844.6 ± 866.0 | 2.84 ± 0.19 | **3.06** ± 0.17 | 1.08 ± 0.06 | 2.1e-16 / 4.7e-16 | 1.8e-16 / 4.6e-16 |
| VRR_G_D | 80311.0 ± 5522.4 | 24671.8 ± 1415.8 | 23828.5 ± 1711.4 | 3.26 ± 0.29 | **3.37** ± 0.34 | 1.04 ± 0.10 | 2.4e-16 / 4.8e-16 | 3.2e-16 / 4.6e-16 |
| VRR_H_P | 53671.6 ± 2858.9 | 14361.5 ± 508.3 | 14497.7 ± 517.0 | 3.74 ± 0.24 | **3.70** ± 0.24 | 0.99 ± 0.05 | 2.1e-16 / 4.0e-16 | 2.5e-16 / 4.3e-16 |
| VRR_I_S | 15042.2 ± 342.9 | 9444.5 ± 158.4 | 9370.7 ± 146.3 | 1.59 ± 0.05 | **1.61** ± 0.04 | 1.01 ± 0.02 | 2.6e-16 / 4.3e-16 | 1.9e-16 / 2.4e-16 |
| VRR_P_H | 41521.8 ± 2069.9 | 17568.7 ± 166.0 | 16182.7 ± 593.6 | 2.36 ± 0.12 | **2.57** ± 0.16 | 1.09 ± 0.04 | 2.3e-16 / 3.6e-16 | 1.6e-16 / 4.7e-16 |
| VRR_S_I | 16076.9 ± 979.0 | 9576.9 ± 182.2 | 9558.5 ± 448.1 | 1.68 ± 0.11 | **1.68** ± 0.13 | 1.00 ± 0.05 | 2.5e-16 / 3.8e-16 | 2.2e-16 / 3.4e-16 |
| VRR_D_H | 124994.4 ± 1618.1 | 56406.5 ± 2707.9 | 57133.1 ± 2403.6 | 2.22 ± 0.11 | **2.19** ± 0.10 | 0.99 ± 0.06 | 2.6e-16 / 4.2e-16 | 2.4e-16 / 5.4e-16 |
| VRR_F_G | 167484.3 ± 1305.7 | 51160.0 ± 2205.6 | 49947.6 ± 2475.4 | 3.27 ± 0.14 | **3.35** ± 0.17 | 1.02 ± 0.07 | 1.8e-16 / 4.8e-16 | 4.7e-16 / 3.2e-16 |
| VRR_G_F | 186688.2 ± 2993.0 | 43070.1 ± 1680.0 | 40707.1 ± 1576.7 | 4.33 ± 0.18 | **4.59** ± 0.19 | 1.06 ± 0.06 | 2.2e-16 / 6.7e-16 | 2.9e-16 / 5.1e-16 |
| VRR_H_D | 170251.9 ± 1604.5 | 38147.2 ± 2443.9 | 33330.0 ± 1054.0 | 4.46 ± 0.29 | **5.11** ± 0.17 | 1.14 ± 0.08 | 1.7e-16 / 6.2e-16 | 2.9e-16 / 5.6e-16 |
| VRR_I_P | 107107.9 ± 697.0 | 28483.5 ± 2429.3 | 26097.4 ± 1451.2 | 3.76 ± 0.32 | **4.10** ± 0.23 | 1.09 ± 0.11 | 2.5e-16 / 4.4e-16 | 2.9e-16 / 3.4e-16 |
| VRR_J_S | 26341.1 ± 717.2 | 15292.6 ± 374.3 | 14087.7 ± 647.9 | 1.72 ± 0.06 | **1.87** ± 0.10 | 1.09 ± 0.06 | 1.7e-16 / 2.8e-16 | 1.6e-16 / 2.8e-16 |
| VRR_P_I | 66738.0 ± 3861.7 | 29788.1 ± 1168.5 | 31651.9 ± 2186.8 | 2.24 ± 0.16 | **2.11** ± 0.19 | 0.94 ± 0.07 | 2.7e-16 / 2.4e-16 | 3.1e-16 / 3.3e-16 |
| VRR_S_J | 28386.8 ± 1478.5 | 14798.5 ± 391.6 | 14113.1 ± 449.6 | 1.92 ± 0.11 | **2.01** ± 0.12 | 1.05 ± 0.04 | 4.3e-16 / 2.5e-16 | 4.3e-16 / 3.1e-16 |
| VRR_D_I | 200595.3 ± 2980.2 | 81692.7 ± 4013.5 | 80648.6 ± 1523.8 | 2.46 ± 0.13 | **2.49** ± 0.06 | 1.01 ± 0.05 | 2.5e-16 / 2.9e-16 | 3.3e-16 / 3.4e-16 |
| VRR_F_H | 282680.6 ± 2707.1 | 98177.2 ± 4896.4 | 86509.1 ± 12364.6 | 2.88 ± 0.15 | **3.27** ± 0.47 | 1.13 ± 0.17 | 1.6e-16 / 5.6e-16 | 1.8e-16 / 4.6e-16 |
| VRR_G_G | 338781.2 ± 1389.4 | 84351.5 ± 3412.8 | 76296.1 ± 5068.5 | 4.02 ± 0.16 | **4.44** ± 0.30 | 1.11 ± 0.09 | 1.7e-16 / 5.1e-16 | 4.4e-16 / 6.7e-16 |
| VRR_H_F | 357226.3 ± 2565.9 | 65500.8 ± 2351.7 | 56991.0 ± 1386.9 | 5.45 ± 0.20 | **6.27** ± 0.16 | 1.15 ± 0.05 | 3.4e-16 / 5.8e-16 | 2.3e-16 / 8.6e-16 |
| VRR_I_D | 332988.5 ± 52294.3 | 49199.1 ± 2198.8 | 48778.1 ± 2180.1 | 6.77 ± 1.11 | **6.83** ± 1.11 | 1.01 ± 0.06 | 2.4e-16 / 9.5e-16 | 4.2e-16 / 8.0e-16 |
| VRR_J_P | 168426.0 ± 2186.0 | 37732.1 ± 1583.6 | 35065.0 ± 1331.0 | 4.46 ± 0.20 | **4.80** ± 0.19 | 1.08 ± 0.06 | 2.4e-16 / 5.8e-16 | 3.5e-16 / 5.1e-16 |
| VRR_K_S | 44990.1 ± 1496.4 | 21647.4 ± 585.3 | 20257.8 ± 501.8 | 2.08 ± 0.09 | **2.22** ± 0.09 | 1.07 ± 0.04 | 3.6e-16 / 2.6e-16 | 2.5e-16 / 2.5e-16 |
| VRR_P_J | 109594.9 ± 915.9 | 44550.3 ± 402.9 | 44071.0 ± 1211.4 | 2.46 ± 0.03 | **2.49** ± 0.07 | 1.01 ± 0.03 | 1.7e-16 / 2.7e-16 | 1.6e-16 / 6.5e-16 |
| VRR_S_K | 46267.0 ± 2294.6 | 21975.5 ± 335.9 | 21138.0 ± 489.9 | 2.11 ± 0.11 | **2.19** ± 0.12 | 1.04 ± 0.03 | 2.5e-16 / 4.0e-16 | 1.6e-16 / 4.3e-16 |
| HRR_P_P | 2133.9 ± 44.8 | 2198.7 ± 178.8 | 2080.8 ± 78.6 | 0.97 ± 0.08 | **1.03** ± 0.04 | 1.06 ± 0.09 | 3.8e-16 / 5.8e-16 | 2.2e-16 / 3.5e-16 |
| HRR_D_P | 3387.9 ± 118.0 | 3014.2 ± 376.4 | 2703.3 ± 129.7 | 1.12 ± 0.15 | **1.25** ± 0.07 | 1.12 ± 0.15 | 2.5e-16 / 4.4e-16 | 3.7e-16 / 5.4e-16 |
| HRR_P_D | 3435.9 ± 172.1 | 3181.1 ± 267.9 | 3003.8 ± 681.8 | 1.08 ± 0.11 | **1.14** ± 0.27 | 1.06 ± 0.26 | 3.6e-16 / 1.7e-15 | 1.9e-16 / 7.2e-16 |
| HRR_D_D | 11260.7 ± 632.0 | 5440.7 ± 106.1 | 5671.5 ± 102.3 | 2.07 ± 0.12 | **1.99** ± 0.12 | 0.96 ± 0.03 | 4.3e-16 / 7.0e-16 | 2.6e-16 / 5.6e-16 |
| HRR_F_P | 8930.1 ± 1145.2 | 4707.1 ± 327.3 | 4504.4 ± 185.7 | 1.90 ± 0.28 | **1.98** ± 0.27 | 1.05 ± 0.08 | 3.3e-16 / 7.5e-16 | 1.9e-16 / 3.7e-16 |
| HRR_P_F | 8746.2 ± 962.5 | 4687.1 ± 301.4 | 4613.5 ± 347.0 | 1.87 ± 0.24 | **1.90** ± 0.25 | 1.02 ± 0.10 | 5.7e-16 / 9.7e-16 | 3.2e-16 / 5.4e-16 |
| HRR_D_F | 25534.4 ± 1178.1 | 9378.7 ± 256.1 | 8160.5 ± 96.3 | 2.72 ± 0.15 | **3.13** ± 0.15 | 1.15 ± 0.03 | 5.0e-16 / 3.7e-15 | 3.7e-16 / 1.7e-15 |
| HRR_F_D | 24754.7 ± 2066.5 | 9422.1 ± 208.3 | 8360.8 ± 93.6 | 2.63 ± 0.23 | **2.96** ± 0.25 | 1.13 ± 0.03 | 5.3e-16 / 1.3e-15 | 4.5e-16 / 5.1e-16 |
| HRR_G_P | 18125.0 ± 1786.2 | 7486.9 ± 386.7 | 7510.8 ± 145.6 | 2.42 ± 0.27 | **2.41** ± 0.24 | 1.00 ± 0.05 | 4.0e-16 / 7.6e-16 | 4.2e-16 / 5.0e-16 |
| HRR_P_G | 18150.7 ± 1410.8 | 7911.7 ± 44.1 | 7369.4 ± 165.0 | 2.29 ± 0.18 | **2.46** ± 0.20 | 1.07 ± 0.02 | 3.4e-16 / 1.0e-15 | 3.0e-16 / 6.6e-16 |
| HRR_D_G | 37496.5 ± 4233.0 | 15573.3 ± 92.4 | 14878.1 ± 496.7 | 2.41 ± 0.27 | **2.52** ± 0.30 | 1.05 ± 0.04 | 3.5e-16 / 2.8e-15 | 3.5e-16 / 1.8e-15 |
| HRR_F_F | 44294.7 ± 903.7 | 21667.8 ± 1222.5 | 16736.9 ± 146.3 | 2.04 ± 0.12 | **2.65** ± 0.06 | 1.29 ± 0.07 | 1.9e-16 / 8.3e-16 | 2.4e-16 / 6.7e-16 |
| HRR_G_D | 38754.0 ± 2606.0 | 15503.8 ± 343.4 | 14012.3 ± 632.0 | 2.50 ± 0.18 | **2.77** ± 0.22 | 1.11 ± 0.06 | 2.6e-16 / 1.1e-15 | 2.8e-16 / 1.1e-15 |
| HRR_H_P | 32779.6 ± 1387.3 | 12171.7 ± 90.2 | 11921.0 ± 588.2 | 2.69 ± 0.12 | **2.75** ± 0.18 | 1.02 ± 0.05 | 2.5e-16 / 9.2e-16 | 2.5e-16 / 4.3e-16 |
| HRR_P_H | 36989.0 ± 2288.6 | 13392.8 ± 371.3 | 11455.9 ± 656.8 | 2.76 ± 0.19 | **3.23** ± 0.27 | 1.17 ± 0.07 | 3.1e-16 / 1.2e-15 | 2.2e-16 / 4.7e-16 |
| HRR_D_H | 63919.5 ± 6844.3 | 27129.2 ± 1145.9 | 23130.7 ± 1068.6 | 2.36 ± 0.27 | **2.76** ± 0.32 | 1.17 ± 0.07 | 6.2e-16 / 1.7e-15 | 3.7e-16 / 1.4e-15 |
| HRR_F_G | 69395.9 ± 6921.9 | 28200.1 ± 1056.9 | 26059.3 ± 1445.3 | 2.46 ± 0.26 | **2.66** ± 0.30 | 1.08 ± 0.07 | 1.1e-15 / 6.0e-15 | 5.2e-16 / 5.7e-15 |
| HRR_G_F | 68755.3 ± 5527.3 | 32010.6 ± 2747.4 | 24151.9 ± 1623.1 | 2.15 ± 0.25 | **2.85** ± 0.30 | 1.33 ± 0.14 | 1.7e-16 / 1.0e-15 | 2.1e-16 / 7.2e-16 |
| HRR_H_D | 60482.4 ± 820.5 | 28865.6 ± 1078.5 | 22470.1 ± 1149.1 | 2.10 ± 0.08 | **2.69** ± 0.14 | 1.28 ± 0.08 | 1.2e-16 / 1.3e-15 | 2.4e-16 / 6.1e-16 |
| HRR_I_P | 46816.7 ± 3367.8 | 20265.0 ± 409.7 | 17494.4 ± 453.1 | 2.31 ± 0.17 | **2.68** ± 0.20 | 1.16 ± 0.04 | 2.5e-16 / 7.1e-16 | 1.6e-16 / 5.4e-16 |
| HRR_P_I | 48097.6 ± 4577.8 | 20927.2 ± 849.7 | 17892.2 ± 679.8 | 2.30 ± 0.24 | **2.69** ± 0.28 | 1.17 ± 0.07 | 4.9e-16 / 6.0e-16 | 3.1e-16 / 4.4e-16 |
| HRR_D_I | 93044.9 ± 4364.7 | 40235.8 ± 1294.5 | 35295.2 ± 3505.2 | 2.31 ± 0.13 | **2.64** ± 0.29 | 1.14 ± 0.12 | 3.7e-16 / 1.5e-15 | 2.0e-16 / 1.2e-15 |
| HRR_F_H | 110173.3 ± 8606.9 | 39778.4 ± 4641.1 | 28885.8 ± 1227.8 | 2.77 ± 0.39 | **3.81** ± 0.34 | 1.38 ± 0.17 | 5.1e-16 / 4.7e-15 | 2.4e-16 / 3.3e-15 |
| HRR_G_G | 134543.0 ± 44599.9 | 41145.3 ± 682.8 | 32375.7 ± 1702.8 | 3.27 ± 1.09 | **4.16** ± 1.39 | 1.27 ± 0.07 | 2.8e-16 / 1.2e-15 | 2.8e-16 / 9.1e-16 |
| HRR_H_F | 114882.0 ± 6488.7 | 40092.2 ± 3618.1 | 29045.5 ± 1687.3 | 2.87 ± 0.31 | **3.96** ± 0.32 | 1.38 ± 0.15 | 2.3e-16 / 1.1e-15 | 3.2e-16 / 9.4e-16 |
| HRR_I_D | 92015.7 ± 6773.1 | 40672.1 ± 1635.1 | 34682.7 ± 1702.6 | 2.26 ± 0.19 | **2.65** ± 0.23 | 1.17 ± 0.07 | 3.1e-16 / 1.4e-15 | 3.1e-16 / 8.3e-16 |
| HRR_J_P | 72733.8 ± 5280.5 | 33832.5 ± 808.0 | 28238.4 ± 2264.3 | 2.15 ± 0.16 | **2.58** ± 0.28 | 1.20 ± 0.10 | 3.5e-16 / 1.0e-15 | 3.5e-16 / 6.1e-16 |
| HRR_P_J | 73905.9 ± 5419.6 | 35243.3 ± 1497.5 | 28958.8 ± 2677.5 | 2.10 ± 0.18 | **2.55** ± 0.30 | 1.22 ± 0.12 | 3.1e-16 / 8.1e-16 | 1.6e-16 / 6.5e-16 |

##### clang 22.1.8, float, nprim = 1

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 26.2 ± 1.4 | 23.5 ± 1.3 | 23.6 ± 1.3 | 1.11 ± 0.08 | **1.11** ± 0.08 | 1.00 ± 0.08 | 4.3e-08 / 2.0e-08 | 4.3e-08 / 2.0e-08 |
| VRR_S_P | 25.9 ± 2.3 | 23.2 ± 1.3 | 23.4 ± 1.5 | 1.12 ± 0.12 | **1.11** ± 0.12 | 0.99 ± 0.08 | 4.7e-08 / 7.9e-08 | 4.7e-08 / 7.9e-08 |
| VRR_D_S | 34.7 ± 1.3 | 32.7 ± 0.9 | 33.0 ± 1.1 | 1.06 ± 0.05 | **1.05** ± 0.05 | 0.99 ± 0.04 | 8.6e-08 / 4.5e-08 | 8.6e-08 / 4.5e-08 |
| VRR_P_P | 54.8 ± 2.1 | 43.6 ± 3.4 | 43.1 ± 3.7 | 1.26 ± 0.11 | **1.27** ± 0.12 | 1.01 ± 0.12 | 5.2e-08 / 8.0e-08 | 5.5e-08 / 8.0e-08 |
| VRR_S_D | 34.7 ± 1.3 | 33.1 ± 1.0 | 32.7 ± 0.9 | 1.05 ± 0.05 | **1.06** ± 0.05 | 1.01 ± 0.04 | 6.3e-08 / 9.1e-08 | 6.3e-08 / 9.1e-08 |
| VRR_D_P | 187.5 ± 32.5 | 93.9 ± 5.2 | 93.4 ± 5.3 | 2.00 ± 0.36 | **2.01** ± 0.37 | 1.00 ± 0.08 | 8.3e-08 / 8.8e-08 | 6.5e-08 / 8.4e-08 |
| VRR_F_S | 76.1 ± 1.9 | 66.2 ± 3.7 | 64.9 ± 2.6 | 1.15 ± 0.07 | **1.17** ± 0.06 | 1.02 ± 0.07 | 6.6e-08 / 4.9e-08 | 6.6e-08 / 4.9e-08 |
| VRR_P_D | 193.7 ± 37.0 | 99.8 ± 6.4 | 99.0 ± 5.9 | 1.94 ± 0.39 | **1.96** ± 0.39 | 1.01 ± 0.09 | 6.9e-08 / 1.8e-07 | 7.5e-08 / 1.6e-07 |
| VRR_S_F | 75.7 ± 1.8 | 64.9 ± 1.4 | 64.4 ± 1.7 | 1.17 ± 0.04 | **1.18** ± 0.04 | 1.01 ± 0.04 | 9.3e-08 / 1.8e-07 | 9.3e-08 / 1.8e-07 |
| VRR_D_D | 727.6 ± 73.5 | 244.6 ± 29.5 | 225.1 ± 5.0 | 2.98 ± 0.47 | **3.23** ± 0.33 | 1.09 ± 0.13 | 1.0e-07 / 1.6e-07 | 8.4e-08 / 1.3e-07 |
| VRR_F_P | 609.4 ± 31.6 | 180.7 ± 4.4 | 172.1 ± 2.8 | 3.37 ± 0.19 | **3.54** ± 0.19 | 1.05 ± 0.03 | 1.1e-07 / 8.5e-08 | 7.6e-08 / 7.3e-08 |
| VRR_G_S | 176.4 ± 10.6 | 134.5 ± 7.1 | 132.3 ± 12.3 | 1.31 ± 0.10 | **1.33** ± 0.15 | 1.02 ± 0.11 | 5.7e-08 / 6.2e-08 | 5.7e-08 / 4.3e-08 |
| VRR_P_F | 535.7 ± 24.7 | 236.4 ± 23.9 | 235.2 ± 23.8 | 2.27 ± 0.25 | **2.28** ± 0.25 | 1.01 ± 0.14 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 2.6e-07 |
| VRR_S_G | 172.2 ± 3.9 | 129.8 ± 2.9 | 123.6 ± 2.3 | 1.33 ± 0.04 | **1.39** ± 0.04 | 1.05 ± 0.03 | 9.6e-08 / 3.0e-07 | 1.1e-07 / 3.0e-07 |
| VRR_D_F | 1626.1 ± 76.6 | 771.6 ± 18.2 | 785.7 ± 12.0 | 2.11 ± 0.11 | **2.07** ± 0.10 | 0.98 ± 0.03 | 9.6e-08 / 1.8e-07 | 2.1e-07 / 1.9e-07 |
| VRR_F_D | 1713.7 ± 79.8 | 537.7 ± 107.1 | 397.8 ± 7.1 | 3.19 ± 0.65 | **4.31** ± 0.21 | 1.35 ± 0.27 | 8.4e-08 / 1.4e-07 | 1.3e-07 / 1.0e-07 |
| VRR_G_P | 1260.6 ± 89.8 | 320.5 ± 6.1 | 309.8 ± 3.8 | 3.93 ± 0.29 | **4.07** ± 0.29 | 1.03 ± 0.02 | 8.0e-08 / 7.8e-08 | 8.5e-08 / 6.8e-08 |
| VRR_H_S | 327.1 ± 11.8 | 240.2 ± 2.0 | 226.2 ± 12.5 | 1.36 ± 0.05 | **1.45** ± 0.10 | 1.06 ± 0.06 | 5.7e-08 / 4.3e-08 | 7.1e-08 / 5.2e-08 |
| VRR_P_G | 940.4 ± 97.3 | 424.0 ± 47.2 | 396.1 ± 10.6 | 2.22 ± 0.34 | **2.37** ± 0.25 | 1.07 ± 0.12 | 1.1e-07 / 2.5e-07 | 1.3e-07 / 2.3e-07 |
| VRR_S_H | 364.3 ± 38.1 | 246.3 ± 7.0 | 225.1 ± 1.0 | 1.48 ± 0.16 | **1.62** ± 0.17 | 1.09 ± 0.03 | 1.2e-07 / 2.9e-07 | 1.2e-07 / 2.9e-07 |
| VRR_D_G | 3122.3 ± 231.4 | 1646.7 ± 44.6 | 1567.2 ± 72.5 | 1.90 ± 0.15 | **1.99** ± 0.17 | 1.05 ± 0.06 | 1.3e-07 / 2.9e-07 | 7.4e-08 / 2.1e-07 |
| VRR_F_F | 3723.9 ± 187.5 | 1487.1 ± 78.4 | 1292.4 ± 66.5 | 2.50 ± 0.18 | **2.88** ± 0.21 | 1.15 ± 0.08 | 1.7e-07 / 1.9e-07 | 1.0e-07 / 1.6e-07 |
| VRR_G_D | 3683.0 ± 200.4 | 1081.5 ± 53.8 | 1034.7 ± 56.4 | 3.41 ± 0.25 | **3.56** ± 0.27 | 1.05 ± 0.08 | 7.9e-08 / 1.1e-07 | 9.0e-08 / 1.0e-07 |
| VRR_H_P | 2510.3 ± 122.3 | 596.6 ± 71.4 | 542.8 ± 44.0 | 4.21 ± 0.54 | **4.62** ± 0.44 | 1.10 ± 0.16 | 8.5e-08 / 9.0e-08 | 9.0e-08 / 8.8e-08 |
| VRR_I_S | 632.3 ± 17.7 | 377.7 ± 2.4 | 350.5 ± 1.7 | 1.67 ± 0.05 | **1.80** ± 0.05 | 1.08 ± 0.01 | 1.1e-07 / 4.3e-08 | 1.1e-07 / 5.7e-08 |
| VRR_P_H | 1691.8 ± 164.7 | 805.6 ± 74.1 | 704.9 ± 64.2 | 2.10 ± 0.28 | **2.40** ± 0.32 | 1.14 ± 0.15 | 1.1e-07 / 2.7e-07 | 8.1e-08 / 3.0e-07 |
| VRR_S_I | 653.0 ± 25.9 | 382.5 ± 5.4 | 357.6 ± 2.2 | 1.71 ± 0.07 | **1.83** ± 0.07 | 1.07 ± 0.02 | 1.2e-07 / 3.4e-07 | 6.3e-08 / 3.4e-07 |
| VRR_D_H | 5756.6 ± 18.1 | 2601.8 ± 169.5 | 2779.3 ± 131.9 | 2.21 ± 0.14 | **2.07** ± 0.10 | 0.94 ± 0.08 | 1.3e-07 / 2.9e-07 | 1.6e-07 / 2.7e-07 |
| VRR_F_G | 7934.1 ± 74.1 | 2567.1 ± 75.0 | 2405.3 ± 393.8 | 3.09 ± 0.09 | **3.30** ± 0.54 | 1.07 ± 0.18 | 1.5e-07 / 2.1e-07 | 2.3e-07 / 3.0e-07 |
| VRR_G_F | 8641.5 ± 33.3 | 1878.0 ± 48.4 | 1950.0 ± 50.7 | 4.60 ± 0.12 | **4.43** ± 0.12 | 0.96 ± 0.04 | 1.4e-07 / 1.9e-07 | 1.3e-07 / 1.8e-07 |
| VRR_H_D | 7753.2 ± 46.9 | 1656.1 ± 65.7 | 1534.5 ± 36.3 | 4.68 ± 0.19 | **5.05** ± 0.12 | 1.08 ± 0.05 | 1.2e-07 / 1.3e-07 | 1.2e-07 / 1.0e-07 |
| VRR_I_P | 4950.3 ± 37.1 | 985.3 ± 71.2 | 867.7 ± 61.6 | 5.02 ± 0.36 | **5.71** ± 0.41 | 1.14 ± 0.12 | 1.1e-07 / 9.6e-08 | 1.0e-07 / 7.8e-08 |
| VRR_J_S | 1083.1 ± 79.5 | 583.8 ± 3.7 | 533.4 ± 4.6 | 1.86 ± 0.14 | **2.03** ± 0.15 | 1.09 ± 0.01 | 7.8e-08 / 9.4e-08 | 1.1e-07 / 6.7e-08 |
| VRR_P_I | 2862.0 ± 137.4 | 1215.4 ± 78.7 | 1225.9 ± 63.3 | 2.35 ± 0.19 | **2.33** ± 0.16 | 0.99 ± 0.08 | 1.2e-07 / 2.7e-07 | 1.0e-07 / 2.5e-07 |
| VRR_S_J | 1133.1 ± 44.0 | 602.7 ± 17.4 | 567.8 ± 2.8 | 1.88 ± 0.09 | **2.00** ± 0.08 | 1.06 ± 0.03 | 1.4e-07 / 3.2e-07 | 1.1e-07 / 3.2e-07 |
| VRR_D_I | 9299.2 ± 9.0 | 3554.5 ± 67.4 | 4029.8 ± 257.2 | 2.62 ± 0.05 | **2.31** ± 0.15 | 0.88 ± 0.06 | 9.3e-08 / 3.0e-07 | 1.1e-07 / 2.8e-07 |
| VRR_F_H | 13360.1 ± 119.4 | 4444.0 ± 400.0 | 3891.4 ± 274.5 | 3.01 ± 0.27 | **3.43** ± 0.24 | 1.14 ± 0.13 | 1.5e-07 / 2.9e-07 | 1.5e-07 / 3.4e-07 |
| VRR_G_G | 16245.1 ± 72.9 | 3622.6 ± 110.9 | 3519.5 ± 129.1 | 4.48 ± 0.14 | **4.62** ± 0.17 | 1.03 ± 0.05 | 8.7e-08 / 1.9e-07 | 1.1e-07 / 3.3e-07 |
| VRR_H_F | 16520.0 ± 276.6 | 2939.4 ± 109.0 | 2702.3 ± 71.7 | 5.62 ± 0.23 | **6.11** ± 0.19 | 1.09 ± 0.05 | 1.0e-07 / 2.3e-07 | 1.1e-07 / 1.5e-07 |
| VRR_I_D | 13684.8 ± 103.4 | 2288.1 ± 103.6 | 2053.4 ± 94.1 | 5.98 ± 0.27 | **6.66** ± 0.31 | 1.11 ± 0.07 | 1.4e-07 / 1.8e-07 | 8.4e-08 / 2.0e-07 |
| VRR_J_P | 8022.5 ± 284.1 | 1475.0 ± 73.3 | 1256.2 ± 40.7 | 5.44 ± 0.33 | **6.39** ± 0.31 | 1.17 ± 0.07 | 7.2e-08 / 1.1e-07 | 1.0e-07 / 1.1e-07 |
| VRR_K_S | 1874.6 ± 53.8 | 868.5 ± 13.6 | 758.4 ± 5.1 | 2.16 ± 0.07 | **2.47** ± 0.07 | 1.15 ± 0.02 | 5.5e-08 / 1.3e-07 | 9.3e-08 / 5.2e-08 |
| VRR_P_J | 5204.0 ± 20.1 | 1888.6 ± 84.2 | 1876.7 ± 87.1 | 2.76 ± 0.12 | **2.77** ± 0.13 | 1.01 ± 0.06 | 6.1e-08 / 3.5e-07 | 1.2e-07 / 3.5e-07 |
| VRR_S_K | 1887.4 ± 35.6 | 870.7 ± 13.8 | 811.6 ± 12.0 | 2.17 ± 0.05 | **2.33** ± 0.06 | 1.07 ± 0.02 | 7.6e-08 / 3.7e-07 | 1.3e-07 / 3.7e-07 |
| HRR_P_P | 88.7 ± 3.1 | 66.5 ± 1.0 | 68.0 ± 0.6 | 1.33 ± 0.05 | **1.30** ± 0.05 | 0.98 ± 0.02 | 9.9e-08 / 5.6e-08 | 6.1e-08 / 5.9e-08 |
| HRR_D_P | 174.5 ± 2.4 | 130.2 ± 3.8 | 130.5 ± 2.3 | 1.34 ± 0.04 | **1.34** ± 0.03 | 1.00 ± 0.03 | 7.3e-08 / 8.1e-08 | 6.5e-08 / 8.4e-08 |
| HRR_P_D | 153.3 ± 2.5 | 129.3 ± 1.6 | 128.6 ± 1.8 | 1.19 ± 0.02 | **1.19** ± 0.03 | 1.01 ± 0.02 | 7.6e-08 / 6.1e-07 | 1.0e-07 / 4.0e-07 |
| HRR_D_D | 551.0 ± 54.5 | 304.9 ± 20.8 | 290.9 ± 19.4 | 1.81 ± 0.22 | **1.89** ± 0.23 | 1.05 ± 0.10 | 7.4e-08 / 1.4e-07 | 8.4e-08 / 1.3e-07 |
| HRR_F_P | 515.8 ± 6.8 | 245.7 ± 8.1 | 235.9 ± 3.6 | 2.10 ± 0.07 | **2.19** ± 0.04 | 1.04 ± 0.04 | 6.9e-08 / 6.6e-08 | 7.6e-08 / 7.3e-08 |
| HRR_P_F | 468.7 ± 46.0 | 242.1 ± 9.7 | 236.6 ± 10.4 | 1.94 ± 0.21 | **1.98** ± 0.21 | 1.02 ± 0.06 | 1.5e-07 / 6.2e-07 | 1.2e-07 / 4.3e-07 |
| HRR_D_F | 1276.6 ± 54.8 | 799.1 ± 14.0 | 658.1 ± 29.7 | 1.60 ± 0.07 | **1.94** ± 0.12 | 1.21 ± 0.06 | 1.3e-07 / 2.4e-06 | 1.3e-07 / 1.6e-06 |
| HRR_F_D | 1174.6 ± 78.6 | 685.4 ± 17.5 | 513.6 ± 15.4 | 1.71 ± 0.12 | **2.29** ± 0.17 | 1.33 ± 0.05 | 1.4e-07 / 1.0e-07 | 1.3e-07 / 1.0e-07 |
| HRR_G_P | 878.3 ± 62.8 | 442.1 ± 32.1 | 444.5 ± 41.0 | 1.99 ± 0.20 | **1.98** ± 0.23 | 0.99 ± 0.12 | 9.3e-08 / 7.3e-08 | 9.3e-08 / 6.8e-08 |
| HRR_P_G | 861.6 ± 66.4 | 416.8 ± 10.4 | 403.1 ± 40.7 | 2.07 ± 0.17 | **2.14** ± 0.27 | 1.03 ± 0.11 | 1.3e-07 / 7.8e-07 | 1.3e-07 / 3.7e-07 |
| HRR_D_G | 2326.4 ± 167.2 | 1280.5 ± 34.1 | 1163.3 ± 66.7 | 1.82 ± 0.14 | **2.00** ± 0.18 | 1.10 ± 0.07 | 1.5e-07 / 2.9e-06 | 9.0e-08 / 1.9e-06 |
| HRR_F_F | 2624.0 ± 261.6 | 1707.6 ± 99.1 | 1310.6 ± 37.6 | 1.54 ± 0.18 | **2.00** ± 0.21 | 1.30 ± 0.08 | 1.0e-07 / 1.6e-07 | 5.8e-08 / 1.6e-07 |
| HRR_G_D | 2026.1 ± 173.1 | 1114.3 ± 14.0 | 913.4 ± 63.6 | 1.82 ± 0.16 | **2.22** ± 0.24 | 1.22 ± 0.09 | 8.3e-08 / 1.4e-07 | 9.0e-08 / 1.0e-07 |
| HRR_H_P | 1508.3 ± 89.2 | 700.5 ± 38.8 | 682.3 ± 42.5 | 2.15 ± 0.17 | **2.21** ± 0.19 | 1.03 ± 0.09 | 8.0e-08 / 1.1e-07 | 9.0e-08 / 8.8e-08 |
| HRR_P_H | 1546.7 ± 97.8 | 730.1 ± 18.6 | 712.3 ± 9.5 | 2.12 ± 0.14 | **2.17** ± 0.14 | 1.02 ± 0.03 | 1.8e-07 / 6.0e-07 | 8.1e-08 / 4.0e-07 |
| HRR_D_H | 3856.9 ± 290.8 | 2604.2 ± 1022.2 | 1709.4 ± 31.4 | 1.48 ± 0.59 | **2.26** ± 0.18 | 1.52 ± 0.60 | 1.9e-07 / 2.5e-06 | 1.3e-07 / 1.6e-06 |
| HRR_F_G | 4592.7 ± 361.8 | 2664.6 ± 17.8 | 2347.3 ± 16.9 | 1.72 ± 0.14 | **1.96** ± 0.15 | 1.14 ± 0.01 | 2.7e-07 / 8.1e-06 | 1.5e-07 / 7.2e-06 |
| HRR_G_F | 4436.5 ± 468.2 | 2986.8 ± 51.0 | 2102.5 ± 67.7 | 1.49 ± 0.16 | **2.11** ± 0.23 | 1.42 ± 0.05 | 3.2e-07 / 2.0e-07 | 1.6e-07 / 1.2e-07 |
| HRR_H_D | 3281.2 ± 128.2 | 1893.0 ± 27.1 | 1409.5 ± 30.7 | 1.73 ± 0.07 | **2.33** ± 0.10 | 1.34 ± 0.04 | 1.8e-07 / 1.6e-07 | 1.2e-07 / 1.0e-07 |
| HRR_I_P | 2548.3 ± 161.6 | 1140.5 ± 55.9 | 1065.6 ± 49.4 | 2.23 ± 0.18 | **2.39** ± 0.19 | 1.07 ± 0.07 | 9.6e-08 / 6.6e-08 | 1.6e-07 / 7.8e-08 |
| HRR_P_I | 2391.9 ± 152.7 | 1336.3 ± 25.2 | 1178.7 ± 11.9 | 1.79 ± 0.12 | **2.03** ± 0.13 | 1.13 ± 0.02 | 1.7e-07 / 5.5e-07 | 1.0e-07 / 4.2e-07 |
| HRR_D_I | 5768.3 ± 648.2 | 3269.4 ± 633.5 | 2443.7 ± 47.2 | 1.76 ± 0.40 | **2.36** ± 0.27 | 1.34 ± 0.26 | 1.0e-07 / 1.9e-06 | 1.1e-07 / 1.9e-06 |
| HRR_F_H | 6976.6 ± 649.7 | 3542.7 ± 30.3 | 2719.4 ± 17.8 | 1.97 ± 0.18 | **2.57** ± 0.24 | 1.30 ± 0.01 | 1.1e-07 / 6.9e-06 | 1.4e-07 / 6.2e-06 |
| HRR_G_G | 7336.5 ± 778.6 | 4010.0 ± 70.8 | 2712.5 ± 54.0 | 1.83 ± 0.20 | **2.70** ± 0.29 | 1.48 ± 0.04 | 1.2e-07 / 3.1e-07 | 1.1e-07 / 3.1e-07 |
| HRR_H_F | 6232.0 ± 209.0 | 3498.4 ± 13.9 | 2308.6 ± 47.0 | 1.78 ± 0.06 | **2.70** ± 0.11 | 1.52 ± 0.03 | 1.1e-07 / 2.2e-07 | 1.1e-07 / 2.2e-07 |
| HRR_I_D | 5027.4 ± 210.4 | 2644.8 ± 30.1 | 2254.9 ± 30.0 | 1.90 ± 0.08 | **2.23** ± 0.10 | 1.17 ± 0.02 | 8.8e-08 / 1.5e-07 | 1.1e-07 / 2.0e-07 |
| HRR_J_P | 3596.3 ± 201.3 | 1759.8 ± 22.5 | 1486.9 ± 15.2 | 2.04 ± 0.12 | **2.42** ± 0.14 | 1.18 ± 0.02 | 1.1e-07 / 9.0e-08 | 1.0e-07 / 1.1e-07 |
| HRR_P_J | 3606.4 ± 232.6 | 2094.4 ± 21.9 | 1712.1 ± 151.4 | 1.72 ± 0.11 | **2.11** ± 0.23 | 1.22 ± 0.11 | 9.2e-08 / 4.6e-07 | 1.2e-07 / 4.2e-07 |

##### clang 22.1.8, float, nprim = 2

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 54.1 ± 5.4 | 49.4 ± 3.6 | 49.7 ± 3.9 | 1.10 ± 0.14 | **1.09** ± 0.14 | 0.99 ± 0.11 | 6.0e-08 / 5.2e-08 | 5.1e-08 / 7.8e-08 |
| VRR_S_P | 53.2 ± 4.5 | 49.4 ± 3.8 | 49.6 ± 3.8 | 1.08 ± 0.12 | **1.07** ± 0.12 | 1.00 ± 0.11 | 6.3e-08 / 5.7e-08 | 5.6e-08 / 7.4e-08 |
| VRR_D_S | 75.7 ± 5.4 | 72.2 ± 5.3 | 71.9 ± 5.4 | 1.05 ± 0.11 | **1.05** ± 0.11 | 1.00 ± 0.11 | 1.1e-07 / 8.0e-08 | 7.4e-08 / 8.3e-08 |
| VRR_P_P | 109.0 ± 4.7 | 94.6 ± 10.7 | 94.2 ± 11.1 | 1.15 ± 0.14 | **1.16** ± 0.15 | 1.00 ± 0.16 | 8.1e-08 / 1.1e-07 | 6.4e-08 / 9.7e-08 |
| VRR_S_D | 73.5 ± 6.9 | 72.4 ± 5.6 | 70.2 ± 5.3 | 1.02 ± 0.12 | **1.05** ± 0.13 | 1.03 ± 0.11 | 9.2e-08 / 7.9e-08 | 9.2e-08 / 7.4e-08 |
| VRR_D_P | 354.8 ± 40.3 | 194.3 ± 7.7 | 193.7 ± 5.4 | 1.83 ± 0.22 | **1.83** ± 0.21 | 1.00 ± 0.05 | 6.8e-08 / 1.1e-07 | 7.7e-08 / 1.3e-07 |
| VRR_F_S | 153.2 ± 6.9 | 133.1 ± 5.9 | 133.2 ± 5.9 | 1.15 ± 0.07 | **1.15** ± 0.07 | 1.00 ± 0.06 | 1.3e-07 / 7.9e-08 | 1.2e-07 / 1.1e-07 |
| VRR_P_D | 348.0 ± 31.2 | 211.1 ± 12.7 | 210.8 ± 13.1 | 1.65 ± 0.18 | **1.65** ± 0.18 | 1.00 ± 0.09 | 8.5e-08 / 1.8e-07 | 8.4e-08 / 1.5e-07 |
| VRR_S_F | 160.6 ± 9.0 | 139.5 ± 6.5 | 140.4 ± 6.7 | 1.15 ± 0.08 | **1.14** ± 0.08 | 0.99 ± 0.07 | 1.0e-07 / 1.0e-07 | 1.0e-07 / 1.5e-07 |
| VRR_D_D | 1532.7 ± 161.0 | 591.4 ± 27.7 | 529.3 ± 49.8 | 2.59 ± 0.30 | **2.90** ± 0.41 | 1.12 ± 0.12 | 8.2e-08 / 1.9e-07 | 8.3e-08 / 2.3e-07 |
| VRR_F_P | 1283.2 ± 154.0 | 376.4 ± 14.2 | 366.6 ± 12.8 | 3.41 ± 0.43 | **3.50** ± 0.44 | 1.03 ± 0.05 | 8.2e-08 / 1.5e-07 | 9.3e-08 / 2.0e-07 |
| VRR_G_S | 374.0 ± 18.1 | 267.8 ± 11.7 | 259.6 ± 16.0 | 1.40 ± 0.09 | **1.44** ± 0.11 | 1.03 ± 0.08 | 9.1e-08 / 1.2e-07 | 6.9e-08 / 1.4e-07 |
| VRR_P_F | 1084.6 ± 64.6 | 559.9 ± 64.4 | 555.8 ± 66.5 | 1.94 ± 0.25 | **1.95** ± 0.26 | 1.01 ± 0.17 | 7.4e-08 / 1.2e-07 | 7.4e-08 / 1.6e-07 |
| VRR_S_G | 372.9 ± 13.7 | 263.0 ± 2.9 | 249.6 ± 4.8 | 1.42 ± 0.05 | **1.49** ± 0.06 | 1.05 ± 0.02 | 7.7e-08 / 1.0e-07 | 7.8e-08 / 9.8e-08 |
| VRR_D_F | 3352.6 ± 163.0 | 1738.7 ± 42.7 | 1726.0 ± 70.2 | 1.93 ± 0.11 | **1.94** ± 0.12 | 1.01 ± 0.05 | 1.1e-07 / 1.7e-07 | 1.0e-07 / 3.8e-07 |
| VRR_F_D | 3631.7 ± 191.2 | 1207.6 ± 148.4 | 1078.3 ± 38.7 | 3.01 ± 0.40 | **3.37** ± 0.21 | 1.12 ± 0.14 | 1.4e-07 / 1.8e-07 | 1.4e-07 / 2.7e-07 |
| VRR_G_P | 2575.0 ± 150.5 | 678.8 ± 17.9 | 663.8 ± 21.7 | 3.79 ± 0.24 | **3.88** ± 0.26 | 1.02 ± 0.04 | 1.2e-07 / 1.5e-07 | 1.4e-07 / 1.4e-07 |
| VRR_H_S | 698.2 ± 34.3 | 464.7 ± 3.9 | 461.0 ± 14.2 | 1.50 ± 0.07 | **1.51** ± 0.09 | 1.01 ± 0.03 | 1.0e-07 / 1.4e-07 | 1.1e-07 / 9.9e-08 |
| VRR_P_G | 1931.8 ± 167.3 | 894.5 ± 89.1 | 905.2 ± 47.0 | 2.16 ± 0.29 | **2.13** ± 0.22 | 0.99 ± 0.11 | 1.2e-07 / 1.4e-07 | 1.1e-07 / 1.8e-07 |
| VRR_S_H | 776.4 ± 53.3 | 473.3 ± 4.2 | 440.0 ± 2.0 | 1.64 ± 0.11 | **1.76** ± 0.12 | 1.08 ± 0.01 | 8.6e-08 / 1.0e-07 | 8.6e-08 / 1.1e-07 |
| VRR_D_G | 6523.1 ± 545.8 | 3649.6 ± 75.4 | 3547.7 ± 180.5 | 1.79 ± 0.15 | **1.84** ± 0.18 | 1.03 ± 0.06 | 1.7e-07 / 2.3e-07 | 6.9e-08 / 3.3e-07 |
| VRR_F_F | 7652.2 ± 417.0 | 3463.4 ± 275.1 | 2829.7 ± 385.8 | 2.21 ± 0.21 | **2.70** ± 0.40 | 1.22 ± 0.19 | 9.9e-08 / 2.7e-07 | 9.4e-08 / 5.5e-07 |
| VRR_G_D | 7420.0 ± 391.5 | 2326.5 ± 130.0 | 2193.3 ± 104.8 | 3.19 ± 0.25 | **3.38** ± 0.24 | 1.06 ± 0.08 | 1.1e-07 / 3.1e-07 | 9.5e-08 / 4.5e-07 |
| VRR_H_P | 5066.2 ± 254.1 | 1233.5 ± 109.5 | 1204.6 ± 105.9 | 4.11 ± 0.42 | **4.21** ± 0.43 | 1.02 ± 0.13 | 9.3e-08 / 2.1e-07 | 1.3e-07 / 3.0e-07 |
| VRR_I_S | 1383.7 ± 33.3 | 755.2 ± 4.3 | 714.8 ± 6.1 | 1.83 ± 0.05 | **1.94** ± 0.05 | 1.06 ± 0.01 | 1.2e-07 / 1.5e-07 | 1.2e-07 / 1.8e-07 |
| VRR_P_H | 3555.8 ± 291.7 | 1693.8 ± 152.7 | 1461.3 ± 112.9 | 2.10 ± 0.26 | **2.43** ± 0.27 | 1.16 ± 0.14 | 1.2e-07 / 1.6e-07 | 1.4e-07 / 1.6e-07 |
| VRR_S_I | 1356.2 ± 30.7 | 759.8 ± 9.5 | 724.9 ± 8.9 | 1.78 ± 0.05 | **1.87** ± 0.05 | 1.05 ± 0.02 | 1.2e-07 / 1.2e-07 | 1.4e-07 / 1.1e-07 |
| VRR_D_H | 11841.3 ± 437.1 | 5462.6 ± 347.0 | 5690.1 ± 240.2 | 2.17 ± 0.16 | **2.08** ± 0.12 | 0.96 ± 0.07 | 7.8e-08 / 2.2e-07 | 1.2e-07 / 2.9e-07 |
| VRR_F_G | 16019.4 ± 187.2 | 5293.4 ± 180.9 | 5725.5 ± 714.5 | 3.03 ± 0.11 | **2.80** ± 0.35 | 0.92 ± 0.12 | 9.5e-08 / 3.6e-07 | 1.0e-07 / 6.2e-07 |
| VRR_G_F | 17489.1 ± 205.4 | 4075.8 ± 159.7 | 4822.0 ± 184.3 | 4.29 ± 0.18 | **3.63** ± 0.15 | 0.85 ± 0.05 | 7.4e-08 / 6.3e-07 | 1.2e-07 / 6.8e-07 |
| VRR_H_D | 15833.9 ± 144.2 | 3789.0 ± 387.1 | 3540.2 ± 64.4 | 4.18 ± 0.43 | **4.47** ± 0.09 | 1.07 ± 0.11 | 9.8e-08 / 3.7e-07 | 1.1e-07 / 4.5e-07 |
| VRR_I_P | 10034.4 ± 115.4 | 2048.9 ± 251.8 | 1859.8 ± 108.1 | 4.90 ± 0.60 | **5.40** ± 0.32 | 1.10 ± 0.15 | 1.2e-07 / 2.3e-07 | 8.6e-08 / 2.8e-07 |
| VRR_J_S | 2299.6 ± 125.9 | 1193.0 ± 9.2 | 1086.6 ± 8.3 | 1.93 ± 0.11 | **2.12** ± 0.12 | 1.10 ± 0.01 | 1.1e-07 / 1.7e-07 | 1.1e-07 / 1.7e-07 |
| VRR_P_I | 5798.5 ± 341.2 | 2537.1 ± 189.6 | 2525.4 ± 133.1 | 2.29 ± 0.22 | **2.30** ± 0.18 | 1.00 ± 0.09 | 8.1e-08 / 1.6e-07 | 8.0e-08 / 1.9e-07 |
| VRR_S_J | 2416.4 ± 73.4 | 1219.5 ± 23.0 | 1145.4 ± 4.0 | 1.98 ± 0.07 | **2.11** ± 0.06 | 1.06 ± 0.02 | 9.5e-08 / 1.5e-07 | 7.2e-08 / 1.1e-07 |
| VRR_D_I | 18840.9 ± 146.8 | 7366.3 ± 117.7 | 8363.5 ± 277.8 | 2.56 ± 0.05 | **2.25** ± 0.08 | 0.88 ± 0.03 | 1.5e-07 / 2.8e-07 | 1.1e-07 / 2.7e-07 |
| VRR_F_H | 27565.8 ± 1389.9 | 9526.6 ± 442.4 | 8568.8 ± 284.6 | 2.89 ± 0.20 | **3.22** ± 0.19 | 1.11 ± 0.06 | 1.4e-07 / 3.7e-07 | 1.1e-07 / 8.8e-07 |
| VRR_G_G | 32901.3 ± 121.0 | 7865.0 ± 237.9 | 7513.9 ± 263.8 | 4.18 ± 0.13 | **4.38** ± 0.15 | 1.05 ± 0.05 | 1.6e-07 / 5.5e-07 | 9.7e-08 / 6.8e-07 |
| VRR_H_F | 33423.8 ± 498.8 | 6392.7 ± 402.5 | 5801.7 ± 173.1 | 5.23 ± 0.34 | **5.76** ± 0.19 | 1.10 ± 0.08 | 1.1e-07 / 1.1e-06 | 1.1e-07 / 1.1e-06 |
| VRR_I_D | 27501.5 ± 159.3 | 4848.6 ± 56.4 | 4903.1 ± 283.8 | 5.67 ± 0.07 | **5.61** ± 0.33 | 0.99 ± 0.06 | 1.1e-07 / 7.0e-07 | 1.7e-07 / 4.5e-07 |
| VRR_J_P | 16105.1 ± 364.8 | 3036.2 ± 90.7 | 2592.1 ± 55.7 | 5.30 ± 0.20 | **6.21** ± 0.19 | 1.17 ± 0.04 | 8.5e-08 / 3.6e-07 | 1.5e-07 / 2.2e-07 |
| VRR_K_S | 3582.7 ± 75.4 | 1781.2 ± 20.3 | 1564.3 ± 13.9 | 2.01 ± 0.05 | **2.29** ± 0.05 | 1.14 ± 0.02 | 1.7e-07 / 1.7e-07 | 1.7e-07 / 1.8e-07 |
| VRR_P_J | 10475.4 ± 27.4 | 3925.0 ± 161.2 | 3934.1 ± 111.4 | 2.67 ± 0.11 | **2.66** ± 0.08 | 1.00 ± 0.05 | 1.0e-07 / 2.1e-07 | 1.7e-07 / 2.2e-07 |
| VRR_S_K | 3660.5 ± 63.1 | 1770.9 ± 41.3 | 1678.1 ± 44.7 | 2.07 ± 0.06 | **2.18** ± 0.07 | 1.06 ± 0.04 | 1.4e-07 / 1.5e-07 | 1.4e-07 / 1.1e-07 |
| HRR_P_P | 136.8 ± 4.9 | 112.2 ± 7.7 | 109.8 ± 7.3 | 1.22 ± 0.09 | **1.25** ± 0.09 | 1.02 ± 0.10 | 6.8e-08 / 1.3e-07 | 9.8e-08 / 1.1e-07 |
| HRR_D_P | 262.5 ± 17.4 | 208.3 ± 7.1 | 208.1 ± 4.6 | 1.26 ± 0.09 | **1.26** ± 0.09 | 1.00 ± 0.04 | 1.4e-07 / 1.4e-07 | 7.7e-08 / 1.3e-07 |
| HRR_P_D | 237.4 ± 9.8 | 206.7 ± 2.5 | 205.1 ± 2.4 | 1.15 ± 0.05 | **1.16** ± 0.05 | 1.01 ± 0.02 | 1.2e-07 / 3.5e-07 | 1.2e-07 / 2.4e-07 |
| HRR_D_D | 957.8 ± 151.1 | 457.3 ± 26.3 | 451.5 ± 22.2 | 2.09 ± 0.35 | **2.12** ± 0.35 | 1.01 ± 0.08 | 7.4e-08 / 2.7e-07 | 1.0e-07 / 2.5e-07 |
| HRR_F_P | 890.5 ± 42.7 | 405.4 ± 19.6 | 390.0 ± 12.9 | 2.20 ± 0.15 | **2.28** ± 0.13 | 1.04 ± 0.06 | 1.1e-07 / 2.1e-07 | 7.4e-08 / 1.7e-07 |
| HRR_P_F | 842.9 ± 102.6 | 392.2 ± 6.4 | 385.4 ± 4.9 | 2.15 ± 0.26 | **2.19** ± 0.27 | 1.02 ± 0.02 | 7.4e-08 / 2.9e-07 | 7.4e-08 / 1.6e-07 |
| HRR_D_F | 2088.1 ± 55.5 | 1099.9 ± 16.9 | 922.6 ± 19.0 | 1.90 ± 0.06 | **2.26** ± 0.08 | 1.19 ± 0.03 | 1.6e-07 / 6.3e-07 | 1.3e-07 / 4.1e-07 |
| HRR_F_D | 1966.2 ± 178.5 | 1002.5 ± 25.1 | 809.2 ± 12.3 | 1.96 ± 0.18 | **2.43** ± 0.22 | 1.24 ± 0.04 | 1.3e-07 / 4.2e-07 | 1.4e-07 / 3.1e-07 |
| HRR_G_P | 1587.2 ± 80.4 | 710.9 ± 36.2 | 706.9 ± 43.1 | 2.23 ± 0.16 | **2.25** ± 0.18 | 1.01 ± 0.08 | 1.4e-07 / 1.7e-07 | 1.3e-07 / 1.4e-07 |
| HRR_P_G | 1586.5 ± 137.8 | 702.0 ± 13.7 | 660.4 ± 23.8 | 2.26 ± 0.20 | **2.40** ± 0.23 | 1.06 ± 0.04 | 1.8e-07 / 2.2e-07 | 1.1e-07 / 1.8e-07 |
| HRR_D_G | 3736.7 ± 271.1 | 1821.2 ± 40.5 | 1686.1 ± 65.4 | 2.05 ± 0.16 | **2.22** ± 0.18 | 1.08 ± 0.05 | 1.7e-07 / 6.1e-07 | 1.7e-07 / 5.2e-07 |
| HRR_F_F | 4279.6 ± 463.2 | 2328.5 ± 71.3 | 1834.7 ± 34.8 | 1.84 ± 0.21 | **2.33** ± 0.26 | 1.27 ± 0.05 | 9.4e-08 / 7.6e-07 | 8.0e-08 / 6.4e-07 |
| HRR_G_D | 3560.7 ± 345.3 | 1663.1 ± 21.9 | 1355.2 ± 18.1 | 2.14 ± 0.21 | **2.63** ± 0.26 | 1.23 ± 0.02 | 1.0e-07 / 5.9e-07 | 7.7e-08 / 5.9e-07 |
| HRR_H_P | 2750.5 ± 228.8 | 1177.8 ± 36.4 | 1096.3 ± 28.5 | 2.34 ± 0.21 | **2.51** ± 0.22 | 1.07 ± 0.04 | 1.3e-07 / 2.5e-07 | 1.0e-07 / 3.0e-07 |
| HRR_P_H | 2792.0 ± 205.9 | 1233.8 ± 47.6 | 1133.3 ± 18.5 | 2.26 ± 0.19 | **2.46** ± 0.19 | 1.09 ± 0.05 | 1.3e-07 / 2.8e-07 | 9.8e-08 / 1.6e-07 |
| HRR_D_H | 6301.7 ± 447.1 | 3608.6 ± 1049.3 | 2474.3 ± 34.7 | 1.75 ± 0.52 | **2.55** ± 0.18 | 1.46 ± 0.42 | 1.1e-07 / 4.1e-07 | 1.2e-07 / 5.2e-07 |
| HRR_F_G | 7211.8 ± 393.2 | 3847.7 ± 34.3 | 3198.1 ± 16.5 | 1.87 ± 0.10 | **2.26** ± 0.12 | 1.20 ± 0.01 | 1.3e-07 / 9.2e-07 | 1.0e-07 / 9.5e-07 |
| HRR_G_F | 7350.2 ± 797.0 | 4040.0 ± 180.3 | 2918.3 ± 41.3 | 1.82 ± 0.21 | **2.52** ± 0.28 | 1.38 ± 0.06 | 2.1e-07 / 9.0e-07 | 2.2e-07 / 8.3e-07 |
| HRR_H_D | 5700.1 ± 146.4 | 2911.9 ± 36.1 | 2229.7 ± 17.0 | 1.96 ± 0.06 | **2.56** ± 0.07 | 1.31 ± 0.02 | 1.4e-07 / 5.4e-07 | 1.7e-07 / 4.0e-07 |
| HRR_I_P | 4630.3 ± 409.3 | 2066.7 ± 255.3 | 1741.4 ± 68.5 | 2.24 ± 0.34 | **2.66** ± 0.26 | 1.19 ± 0.15 | 1.3e-07 / 2.5e-07 | 1.3e-07 / 3.1e-07 |
| HRR_P_I | 4373.3 ± 326.9 | 2112.5 ± 43.0 | 1840.3 ± 26.1 | 2.07 ± 0.16 | **2.38** ± 0.18 | 1.15 ± 0.03 | 1.3e-07 / 2.2e-07 | 8.2e-08 / 1.9e-07 |
| HRR_D_I | 9350.6 ± 1007.6 | 5187.5 ± 1304.7 | 4184.1 ± 722.7 | 1.80 ± 0.49 | **2.23** ± 0.45 | 1.24 ± 0.38 | 1.6e-07 / 4.0e-07 | 2.1e-07 / 6.5e-07 |
| HRR_F_H | 11139.8 ± 727.5 | 5365.4 ± 73.2 | 3980.2 ± 39.4 | 2.08 ± 0.14 | **2.80** ± 0.18 | 1.35 ± 0.02 | 1.7e-07 / 1.0e-06 | 2.1e-07 / 1.5e-06 |
| HRR_G_G | 11767.1 ± 1234.5 | 7278.6 ± 2816.8 | 4339.2 ± 27.6 | 1.62 ± 0.65 | **2.71** ± 0.29 | 1.68 ± 0.65 | 1.2e-07 / 1.1e-06 | 1.6e-07 / 9.0e-07 |
| HRR_H_F | 10322.8 ± 256.0 | 5283.3 ± 50.9 | 3559.6 ± 67.7 | 1.95 ± 0.05 | **2.90** ± 0.09 | 1.48 ± 0.03 | 1.5e-07 / 1.3e-06 | 2.0e-07 / 9.5e-07 |
| HRR_I_D | 8780.2 ± 394.2 | 4160.2 ± 42.7 | 3672.5 ± 23.1 | 2.11 ± 0.10 | **2.39** ± 0.11 | 1.13 ± 0.01 | 1.7e-07 / 5.8e-07 | 1.7e-07 / 6.4e-07 |
| HRR_J_P | 6443.2 ± 355.2 | 3232.9 ± 36.2 | 2593.9 ± 22.6 | 1.99 ± 0.11 | **2.48** ± 0.14 | 1.25 ± 0.02 | 1.5e-07 / 2.7e-07 | 1.5e-07 / 2.2e-07 |
| HRR_P_J | 6743.0 ± 681.4 | 3507.9 ± 102.3 | 2709.7 ± 285.1 | 1.92 ± 0.20 | **2.49** ± 0.36 | 1.29 ± 0.14 | 1.5e-07 / 2.0e-07 | 1.7e-07 / 2.2e-07 |

##### clang 22.1.8, float, nprim = 10

| kernel | original (µs) | round 3 (µs) | path search (µs) | round 3 × | path search × | path search / round 3 × | error original | error path search |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 397.6 ± 42.2 | 369.4 ± 82.2 | 342.6 ± 81.8 | 1.08 ± 0.27 | **1.16** ± 0.30 | 1.08 ± 0.35 | 1.2e-07 / 1.7e-07 | 1.2e-07 / 1.1e-07 |
| VRR_S_P | 414.8 ± 72.8 | 366.3 ± 79.6 | 344.3 ± 44.7 | 1.13 ± 0.32 | **1.20** ± 0.26 | 1.06 ± 0.27 | 1.4e-07 / 1.3e-07 | 1.1e-07 / 7.9e-08 |
| VRR_D_S | 704.0 ± 95.0 | 678.8 ± 106.1 | 633.0 ± 59.4 | 1.04 ± 0.21 | **1.11** ± 0.18 | 1.07 ± 0.20 | 1.4e-07 / 1.7e-07 | 1.4e-07 / 1.3e-07 |
| VRR_P_P | 871.4 ± 89.1 | 936.2 ± 233.7 | 929.4 ± 147.1 | 0.93 ± 0.25 | **0.94** ± 0.18 | 1.01 ± 0.30 | 1.6e-07 / 1.7e-07 | 1.2e-07 / 1.5e-07 |
| VRR_S_D | 657.3 ± 52.6 | 628.2 ± 107.6 | 605.6 ± 40.4 | 1.05 ± 0.20 | **1.09** ± 0.11 | 1.04 ± 0.19 | 1.2e-07 / 1.7e-07 | 1.1e-07 / 1.1e-07 |
| VRR_D_P | 1959.9 ± 222.0 | 1373.8 ± 153.3 | 1390.8 ± 78.4 | 1.43 ± 0.23 | **1.41** ± 0.18 | 0.99 ± 0.12 | 1.3e-07 / 1.9e-07 | 1.3e-07 / 1.4e-07 |
| VRR_F_S | 1223.0 ± 110.8 | 1127.7 ± 164.8 | 1053.3 ± 166.7 | 1.08 ± 0.19 | **1.16** ± 0.21 | 1.07 ± 0.23 | 1.5e-07 / 1.3e-07 | 1.2e-07 / 8.6e-08 |
| VRR_P_D | 2009.7 ± 103.0 | 1510.1 ± 259.1 | 1540.5 ± 453.5 | 1.33 ± 0.24 | **1.30** ± 0.39 | 0.98 ± 0.33 | 1.4e-07 / 1.4e-07 | 1.2e-07 / 1.1e-07 |
| VRR_S_F | 1114.4 ± 125.5 | 1069.1 ± 144.3 | 1065.5 ± 128.8 | 1.04 ± 0.18 | **1.05** ± 0.17 | 1.00 ± 0.18 | 1.4e-07 / 1.2e-07 | 1.4e-07 / 1.3e-07 |
| VRR_D_D | 8490.1 ± 1177.4 | 3380.6 ± 174.9 | 2989.4 ± 84.7 | 2.51 ± 0.37 | **2.84** ± 0.40 | 1.13 ± 0.07 | 2.2e-07 / 1.9e-07 | 1.3e-07 / 2.0e-07 |
| VRR_F_P | 6880.3 ± 1154.4 | 2109.2 ± 82.4 | 2086.0 ± 94.0 | 3.26 ± 0.56 | **3.30** ± 0.57 | 1.01 ± 0.06 | 1.6e-07 / 2.1e-07 | 1.4e-07 / 2.0e-07 |
| VRR_G_S | 2088.9 ± 93.4 | 1506.6 ± 53.3 | 1523.6 ± 131.4 | 1.39 ± 0.08 | **1.37** ± 0.13 | 0.99 ± 0.09 | 1.7e-07 / 1.7e-07 | 1.6e-07 / 1.6e-07 |
| VRR_P_F | 5638.5 ± 434.8 | 3221.2 ± 399.4 | 3200.0 ± 370.5 | 1.75 ± 0.26 | **1.76** ± 0.25 | 1.01 ± 0.17 | 2.2e-07 / 1.7e-07 | 2.2e-07 / 1.6e-07 |
| VRR_S_G | 2143.1 ± 114.9 | 1553.7 ± 76.0 | 1471.6 ± 136.7 | 1.38 ± 0.10 | **1.46** ± 0.16 | 1.06 ± 0.11 | 2.7e-07 / 1.1e-07 | 1.5e-07 / 1.1e-07 |
| VRR_D_F | 18372.4 ± 714.6 | 7367.9 ± 207.2 | 6403.8 ± 77.9 | 2.49 ± 0.12 | **2.87** ± 0.12 | 1.15 ± 0.04 | 1.7e-07 / 2.7e-07 | 1.9e-07 / 2.5e-07 |
| VRR_F_D | 19495.4 ± 1228.3 | 5906.3 ± 204.8 | 5203.7 ± 184.5 | 3.30 ± 0.24 | **3.75** ± 0.27 | 1.14 ± 0.06 | 2.4e-07 / 2.7e-07 | 1.6e-07 / 3.3e-07 |
| VRR_G_P | 13840.6 ± 842.6 | 4200.5 ± 99.3 | 3944.8 ± 95.7 | 3.29 ± 0.22 | **3.51** ± 0.23 | 1.06 ± 0.04 | 1.9e-07 / 2.2e-07 | 1.8e-07 / 1.8e-07 |
| VRR_H_S | 3867.9 ± 291.0 | 2571.7 ± 121.6 | 2484.5 ± 98.7 | 1.50 ± 0.13 | **1.56** ± 0.13 | 1.04 ± 0.06 | 2.0e-07 / 1.3e-07 | 2.0e-07 / 1.2e-07 |
| VRR_P_G | 10951.3 ± 664.9 | 4510.7 ± 53.3 | 4512.8 ± 156.3 | 2.43 ± 0.15 | **2.43** ± 0.17 | 1.00 ± 0.04 | 2.4e-07 / 1.7e-07 | 2.4e-07 / 1.7e-07 |
| VRR_S_H | 4262.8 ± 342.0 | 2733.1 ± 113.0 | 2431.7 ± 211.0 | 1.56 ± 0.14 | **1.75** ± 0.21 | 1.12 ± 0.11 | 1.9e-07 / 1.8e-07 | 2.2e-07 / 1.0e-07 |
| VRR_D_G | 36988.4 ± 2992.6 | 16984.1 ± 560.8 | 15573.8 ± 552.1 | 2.18 ± 0.19 | **2.38** ± 0.21 | 1.09 ± 0.05 | 1.4e-07 / 2.0e-07 | 1.3e-07 / 1.8e-07 |
| VRR_F_F | 41641.1 ± 2769.4 | 14787.1 ± 488.9 | 13675.7 ± 556.5 | 2.82 ± 0.21 | **3.04** ± 0.24 | 1.08 ± 0.06 | 1.8e-07 / 2.9e-07 | 1.4e-07 / 3.0e-07 |
| VRR_G_D | 39600.7 ± 2448.2 | 12163.7 ± 850.2 | 11523.1 ± 388.9 | 3.26 ± 0.30 | **3.44** ± 0.24 | 1.06 ± 0.08 | 1.2e-07 / 3.2e-07 | 1.1e-07 / 2.8e-07 |
| VRR_H_P | 27761.4 ± 1879.1 | 6454.1 ± 111.8 | 6366.5 ± 201.9 | 4.30 ± 0.30 | **4.36** ± 0.33 | 1.01 ± 0.04 | 1.7e-07 / 2.3e-07 | 1.1e-07 / 2.8e-07 |
| VRR_I_S | 7694.3 ± 410.6 | 4024.8 ± 41.2 | 3888.1 ± 123.8 | 1.91 ± 0.10 | **1.98** ± 0.12 | 1.04 ± 0.03 | 1.5e-07 / 1.6e-07 | 1.5e-07 / 1.7e-07 |
| VRR_P_H | 20737.4 ± 1299.1 | 8280.4 ± 337.9 | 7699.4 ± 249.3 | 2.50 ± 0.19 | **2.69** ± 0.19 | 1.08 ± 0.06 | 1.1e-07 / 1.7e-07 | 1.2e-07 / 1.9e-07 |
| VRR_S_I | 7182.9 ± 663.9 | 3959.6 ± 86.5 | 3945.3 ± 77.9 | 1.81 ± 0.17 | **1.82** ± 0.17 | 1.00 ± 0.03 | 1.6e-07 / 2.9e-07 | 1.6e-07 / 1.5e-07 |
| VRR_D_H | 63138.8 ± 1234.9 | 26780.1 ± 224.5 | 27272.0 ± 353.5 | 2.36 ± 0.05 | **2.32** ± 0.05 | 0.98 ± 0.02 | 1.9e-07 / 2.6e-07 | 1.9e-07 / 2.5e-07 |
| VRR_F_G | 86889.8 ± 798.5 | 23568.5 ± 1089.5 | 22891.9 ± 1087.2 | 3.69 ± 0.17 | **3.80** ± 0.18 | 1.03 ± 0.07 | 1.5e-07 / 2.7e-07 | 2.4e-07 / 3.3e-07 |
| VRR_G_F | 93531.0 ± 1504.3 | 18617.8 ± 245.7 | 18136.4 ± 636.2 | 5.02 ± 0.10 | **5.16** ± 0.20 | 1.03 ± 0.04 | 2.0e-07 / 3.2e-07 | 1.6e-07 / 3.3e-07 |
| VRR_H_D | 83539.5 ± 557.8 | 18118.1 ± 581.7 | 15515.7 ± 306.8 | 4.61 ± 0.15 | **5.38** ± 0.11 | 1.17 ± 0.04 | 1.5e-07 / 3.0e-07 | 2.2e-07 / 3.3e-07 |
| VRR_I_P | 54160.5 ± 991.9 | 13529.4 ± 413.8 | 12286.3 ± 232.2 | 4.00 ± 0.14 | **4.41** ± 0.12 | 1.10 ± 0.04 | 8.0e-08 / 3.9e-07 | 1.3e-07 / 2.2e-07 |
| VRR_J_S | 12534.5 ± 554.8 | 7053.0 ± 85.7 | 6608.9 ± 346.5 | 1.78 ± 0.08 | **1.90** ± 0.13 | 1.07 ± 0.06 | 1.1e-07 / 1.5e-07 | 1.1e-07 / 1.4e-07 |
| VRR_P_I | 33904.1 ± 1862.5 | 14757.3 ± 380.5 | 14264.9 ± 261.0 | 2.30 ± 0.14 | **2.38** ± 0.14 | 1.03 ± 0.03 | 1.5e-07 / 2.1e-07 | 1.8e-07 / 2.9e-07 |
| VRR_S_J | 13325.9 ± 563.6 | 7021.5 ± 565.0 | 6760.1 ± 335.5 | 1.90 ± 0.17 | **1.97** ± 0.13 | 1.04 ± 0.10 | 2.0e-07 / 1.7e-07 | 2.0e-07 / 1.9e-07 |
| VRR_D_I | 101316.9 ± 780.0 | 38261.4 ± 808.5 | 40867.1 ± 706.0 | 2.65 ± 0.06 | **2.48** ± 0.05 | 0.94 ± 0.03 | 9.4e-08 / 2.4e-07 | 1.3e-07 / 2.1e-07 |
| VRR_F_H | 144870.2 ± 7508.9 | 46308.2 ± 2549.8 | 35008.8 ± 1117.0 | 3.13 ± 0.24 | **4.14** ± 0.25 | 1.32 ± 0.08 | 1.5e-07 / 2.8e-07 | 1.4e-07 / 3.5e-07 |
| VRR_G_G | 172817.1 ± 1095.0 | 40309.4 ± 3170.5 | 35976.0 ± 1700.7 | 4.29 ± 0.34 | **4.80** ± 0.23 | 1.12 ± 0.10 | 1.3e-07 / 2.6e-07 | 1.4e-07 / 3.2e-07 |
| VRR_H_F | 173689.9 ± 2815.0 | 30950.5 ± 662.7 | 25432.9 ± 820.5 | 5.61 ± 0.15 | **6.83** ± 0.25 | 1.22 ± 0.05 | 8.1e-08 / 5.1e-07 | 1.3e-07 / 4.3e-07 |
| VRR_I_D | 142883.9 ± 619.4 | 22218.7 ± 1209.7 | 20943.6 ± 340.4 | 6.43 ± 0.35 | **6.82** ± 0.11 | 1.06 ± 0.06 | 1.1e-07 / 4.0e-07 | 1.5e-07 / 5.1e-07 |
| VRR_J_P | 85472.9 ± 1641.1 | 17423.7 ± 242.4 | 15466.1 ± 353.4 | 4.91 ± 0.12 | **5.53** ± 0.16 | 1.13 ± 0.03 | 1.1e-07 / 3.0e-07 | 1.3e-07 / 3.1e-07 |
| VRR_K_S | 19938.2 ± 888.6 | 10225.6 ± 218.8 | 9289.8 ± 202.6 | 1.95 ± 0.10 | **2.15** ± 0.11 | 1.10 ± 0.03 | 2.4e-07 / 2.7e-07 | 2.4e-07 / 2.1e-07 |
| VRR_P_J | 56734.6 ± 455.9 | 20800.8 ± 654.9 | 20621.7 ± 445.3 | 2.73 ± 0.09 | **2.75** ± 0.06 | 1.01 ± 0.04 | 8.5e-08 / 1.2e-07 | 8.6e-08 / 1.5e-07 |
| VRR_S_K | 20834.9 ± 954.8 | 10059.1 ± 109.2 | 9528.4 ± 204.6 | 2.07 ± 0.10 | **2.19** ± 0.11 | 1.06 ± 0.03 | 1.1e-07 / 2.0e-07 | 1.1e-07 / 1.2e-07 |
| HRR_P_P | 890.6 ± 124.2 | 873.6 ± 100.3 | 850.3 ± 93.6 | 1.02 ± 0.18 | **1.05** ± 0.19 | 1.03 ± 0.16 | 1.7e-07 / 2.4e-07 | 1.2e-07 / 1.7e-07 |
| HRR_D_P | 1460.4 ± 339.8 | 1454.1 ± 131.6 | 1373.9 ± 78.5 | 1.00 ± 0.25 | **1.06** ± 0.25 | 1.06 ± 0.11 | 1.6e-07 / 2.1e-07 | 1.3e-07 / 1.9e-07 |
| HRR_P_D | 1274.6 ± 130.4 | 1560.3 ± 197.6 | 1392.5 ± 57.5 | 0.82 ± 0.13 | **0.92** ± 0.10 | 1.12 ± 0.15 | 1.7e-07 / 5.8e-07 | 1.2e-07 / 6.0e-07 |
| HRR_D_D | 4273.1 ± 699.7 | 2439.5 ± 40.9 | 2457.2 ± 58.2 | 1.75 ± 0.29 | **1.74** ± 0.29 | 0.99 ± 0.03 | 2.0e-07 / 3.9e-07 | 1.5e-07 / 2.1e-07 |
| HRR_F_P | 4027.3 ± 193.3 | 2275.1 ± 188.4 | 2175.2 ± 260.9 | 1.77 ± 0.17 | **1.85** ± 0.24 | 1.05 ± 0.15 | 1.5e-07 / 4.2e-07 | 1.1e-07 / 3.5e-07 |
| HRR_P_F | 3935.1 ± 657.8 | 2285.6 ± 106.2 | 2302.1 ± 125.7 | 1.72 ± 0.30 | **1.71** ± 0.30 | 0.99 ± 0.07 | 3.3e-07 / 4.7e-07 | 2.2e-07 / 4.8e-07 |
| HRR_D_F | 9603.5 ± 453.5 | 4548.9 ± 100.8 | 3851.2 ± 105.5 | 2.11 ± 0.11 | **2.49** ± 0.14 | 1.18 ± 0.04 | 2.5e-07 / 1.3e-06 | 2.5e-07 / 1.1e-06 |
| HRR_F_D | 9416.2 ± 568.2 | 4499.2 ± 114.3 | 3740.9 ± 83.8 | 2.09 ± 0.14 | **2.52** ± 0.16 | 1.20 ± 0.04 | 2.3e-07 / 7.4e-07 | 2.1e-07 / 3.9e-07 |
| HRR_G_P | 8267.4 ± 63.9 | 3480.0 ± 116.7 | 3418.1 ± 117.9 | 2.38 ± 0.08 | **2.42** ± 0.09 | 1.02 ± 0.05 | 1.9e-07 / 3.5e-07 | 1.8e-07 / 2.6e-07 |
| HRR_P_G | 8157.9 ± 621.1 | 3596.0 ± 90.4 | 3288.5 ± 89.1 | 2.27 ± 0.18 | **2.48** ± 0.20 | 1.09 ± 0.04 | 3.4e-07 / 6.3e-07 | 2.4e-07 / 4.3e-07 |
| HRR_D_G | 18234.4 ± 940.6 | 7467.8 ± 163.1 | 7275.8 ± 191.5 | 2.44 ± 0.14 | **2.51** ± 0.15 | 1.03 ± 0.04 | 3.0e-07 / 2.5e-06 | 2.2e-07 / 1.4e-06 |
| HRR_F_F | 20945.4 ± 2307.4 | 11041.3 ± 400.6 | 9359.4 ± 371.3 | 1.90 ± 0.22 | **2.24** ± 0.26 | 1.18 ± 0.06 | 1.6e-07 / 5.9e-07 | 9.2e-08 / 5.7e-07 |
| HRR_G_D | 19257.5 ± 2294.4 | 7613.4 ± 45.7 | 5996.8 ± 128.1 | 2.53 ± 0.30 | **3.21** ± 0.39 | 1.27 ± 0.03 | 2.2e-07 / 4.8e-07 | 1.5e-07 / 4.8e-07 |
| HRR_H_P | 14291.8 ± 1034.7 | 5822.9 ± 186.5 | 5275.9 ± 136.5 | 2.45 ± 0.19 | **2.71** ± 0.21 | 1.10 ± 0.05 | 1.4e-07 / 6.3e-07 | 1.1e-07 / 2.8e-07 |
| HRR_P_H | 14308.9 ± 812.9 | 5873.9 ± 156.5 | 5244.3 ± 99.6 | 2.44 ± 0.15 | **2.73** ± 0.16 | 1.12 ± 0.04 | 2.4e-07 / 8.6e-07 | 1.2e-07 / 3.3e-07 |
| HRR_D_H | 30462.0 ± 2704.0 | 14263.6 ± 1114.1 | 12033.0 ± 546.5 | 2.14 ± 0.25 | **2.53** ± 0.25 | 1.19 ± 0.11 | 2.9e-07 / 1.2e-06 | 2.2e-07 / 5.1e-07 |
| HRR_F_G | 34249.7 ± 1368.7 | 15012.2 ± 522.5 | 12827.7 ± 352.0 | 2.28 ± 0.12 | **2.67** ± 0.13 | 1.17 ± 0.05 | 2.6e-07 / 3.2e-06 | 2.1e-07 / 1.4e-06 |
| HRR_G_F | 35993.5 ± 3191.7 | 15429.6 ± 631.9 | 12039.3 ± 290.5 | 2.33 ± 0.23 | **2.99** ± 0.27 | 1.28 ± 0.06 | 1.8e-07 / 6.1e-07 | 1.2e-07 / 4.2e-07 |
| HRR_H_D | 29487.7 ± 1235.6 | 13720.3 ± 243.3 | 11448.4 ± 565.8 | 2.15 ± 0.10 | **2.58** ± 0.17 | 1.20 ± 0.06 | 1.7e-07 / 8.3e-07 | 1.4e-07 / 4.1e-07 |
| HRR_I_P | 24911.1 ± 2222.7 | 9274.3 ± 397.0 | 8371.5 ± 393.9 | 2.69 ± 0.27 | **2.98** ± 0.30 | 1.11 ± 0.07 | 1.3e-07 / 4.7e-07 | 1.2e-07 / 3.3e-07 |
| HRR_P_I | 23571.4 ± 1866.3 | 9369.7 ± 338.5 | 7985.6 ± 154.4 | 2.52 ± 0.22 | **2.95** ± 0.24 | 1.17 ± 0.05 | 3.0e-07 / 4.2e-07 | 1.8e-07 / 2.4e-07 |
| HRR_D_I | 44053.5 ± 4287.9 | 20345.6 ± 2115.2 | 15976.2 ± 762.1 | 2.17 ± 0.31 | **2.76** ± 0.30 | 1.27 ± 0.15 | 1.4e-07 / 8.0e-07 | 1.0e-07 / 4.6e-07 |
| HRR_F_H | 51255.3 ± 516.2 | 17886.4 ± 437.2 | 13845.5 ± 343.8 | 2.87 ± 0.08 | **3.70** ± 0.10 | 1.29 ± 0.05 | 1.4e-07 / 2.8e-06 | 1.2e-07 / 1.4e-06 |
| HRR_G_G | 53886.0 ± 6182.9 | 20097.9 ± 1769.2 | 15775.2 ± 751.0 | 2.68 ± 0.39 | **3.42** ± 0.42 | 1.27 ± 0.13 | 1.6e-07 / 3.8e-07 | 8.3e-08 / 5.4e-07 |
| HRR_H_F | 49285.4 ± 1143.4 | 17061.0 ± 335.8 | 12656.0 ± 267.1 | 2.89 ± 0.09 | **3.89** ± 0.12 | 1.35 ± 0.04 | 2.1e-07 / 5.1e-07 | 7.4e-08 / 6.2e-07 |
| HRR_I_D | 44692.1 ± 1664.6 | 18816.9 ± 572.3 | 16043.3 ± 615.5 | 2.38 ± 0.11 | **2.79** ± 0.15 | 1.17 ± 0.06 | 2.2e-07 / 6.3e-07 | 1.0e-07 / 6.8e-07 |
| HRR_J_P | 34382.6 ± 1826.4 | 16884.6 ± 707.3 | 13803.5 ± 783.2 | 2.04 ± 0.14 | **2.49** ± 0.19 | 1.22 ± 0.09 | 2.6e-07 / 9.5e-07 | 1.3e-07 / 3.1e-07 |
| HRR_P_J | 35414.4 ± 2316.9 | 17468.4 ± 581.8 | 13756.0 ± 462.7 | 2.03 ± 0.15 | **2.57** ± 0.19 | 1.27 ± 0.06 | 1.4e-07 / 4.3e-07 | 8.6e-08 / 2.1e-07 |

### 12.4 Round 4 vs the original generator, every kernel

Speedup over the original of the round 4 default and of the fastest round 4 option per kernel and
configuration. Round 4 options: different-center kernels: path search on (default) or off (round 3),
and for HRR kernels also round 3 paths with the ordered step (`hrr_store_order='auto'`); same-center
kernels: unchanged since round 3 (data from the round 3 run, `results/zen5/round3/`). The fastest is
the option with the lowest mean time in the run; picking the lowest of noisy means favours the faster
option slightly. Geometric means:

| compiler | round 4 | kernels | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GCC | default | VRR (44) | 2.51 [1.02 .. 8.18] | 2.46 [1.05 .. 8.69] | 2.47 [0.95 .. 9.32] | 2.57 [0.97 .. 8.54] | 2.50 [0.99 .. 8.52] | 2.43 [0.92 .. 9.54] |
| GCC | default | HRR (28) | 1.86 [1.11 .. 3.70] | 1.92 [1.10 .. 3.26] | 2.13 [1.13 .. 3.81] | 1.96 [1.09 .. 3.53] | 1.97 [1.12 .. 3.17] | 1.89 [0.93 .. 3.17] |
| GCC | default | VRR same-center (44) | 1.06 [0.90 .. 1.48] | 1.74 [1.06 .. 2.80] | 4.94 [2.20 .. 9.64] | 1.12 [0.87 .. 1.54] | 1.83 [1.13 .. 2.52] | 4.29 [2.05 .. 9.77] |
| GCC | default | HRR same-center (28) | 1.35 [1.06 .. 1.98] | 1.56 [1.15 .. 2.43] | 2.76 [2.06 .. 5.14] | 1.49 [1.08 .. 2.00] | 1.87 [1.34 .. 2.47] | 2.95 [1.96 .. 4.71] |
| GCC | default | all (144) | 1.61 [0.90 .. 8.18] | 1.93 [1.05 .. 8.69] | 3.03 [0.95 .. 9.64] | 1.70 [0.87 .. 8.54] | 2.05 [0.99 .. 8.52] | 2.86 [0.92 .. 9.77] |
| GCC | fastest option | VRR (44) | 2.53 [1.02 .. 8.18] | 2.47 [1.06 .. 8.69] | 2.48 [0.95 .. 9.38] | 2.59 [0.98 .. 8.54] | 2.51 [1.01 .. 8.52] | 2.49 [0.97 .. 9.58] |
| GCC | fastest option | HRR (28) | 1.87 [1.11 .. 3.70] | 1.92 [1.10 .. 3.26] | 2.14 [1.14 .. 3.81] | 1.96 [1.09 .. 3.53] | 1.98 [1.14 .. 3.17] | 1.90 [0.96 .. 3.17] |
| GCC | fastest option | VRR same-center (44) | 1.06 [0.90 .. 1.48] | 1.74 [1.06 .. 2.80] | 4.94 [2.20 .. 9.64] | 1.12 [0.87 .. 1.54] | 1.83 [1.13 .. 2.52] | 4.29 [2.05 .. 9.77] |
| GCC | fastest option | HRR same-center (28) | 1.35 [1.06 .. 1.98] | 1.56 [1.15 .. 2.43] | 2.76 [2.06 .. 5.14] | 1.49 [1.08 .. 2.00] | 1.87 [1.34 .. 2.47] | 2.95 [1.96 .. 4.71] |
| GCC | fastest option | all (144) | 1.62 [0.90 .. 8.18] | 1.93 [1.06 .. 8.69] | 3.04 [0.95 .. 9.64] | 1.71 [0.87 .. 8.54] | 2.06 [1.01 .. 8.52] | 2.88 [0.96 .. 9.77] |
| clang | default | VRR (44) | 2.34 [0.98 .. 6.46] | 2.22 [1.02 .. 6.21] | 2.29 [0.94 .. 6.83] | 2.43 [1.05 .. 6.66] | 2.31 [1.05 .. 6.21] | 2.39 [0.94 .. 6.83] |
| clang | default | HRR (28) | 2.02 [1.33 .. 2.86] | 2.22 [1.28 .. 3.17] | 2.48 [1.03 .. 4.16] | 2.07 [1.19 .. 2.70] | 2.26 [1.16 .. 2.90] | 2.37 [0.92 .. 3.89] |
| clang | default | VRR same-center (44) | 1.12 [0.91 .. 2.32] | 1.87 [1.05 .. 3.68] | 5.37 [2.48 .. 10.52] | 1.10 [0.92 .. 2.25] | 2.07 [1.18 .. 3.80] | 5.06 [2.33 .. 10.71] |
| clang | default | HRR same-center (28) | 1.42 [1.05 .. 2.32] | 1.63 [1.13 .. 3.06] | 3.16 [2.19 .. 6.58] | 1.63 [1.15 .. 2.25] | 2.03 [1.49 .. 3.05] | 3.64 [2.22 .. 6.01] |
| clang | default | all (144) | 1.65 [0.91 .. 6.46] | 1.98 [1.02 .. 6.21] | 3.21 [0.94 .. 10.52] | 1.71 [0.92 .. 6.66] | 2.17 [1.05 .. 6.21] | 3.26 [0.92 .. 10.71] |
| clang | fastest option | VRR (44) | 2.35 [1.02 .. 6.46] | 2.25 [1.02 .. 6.33] | 2.31 [0.94 .. 6.83] | 2.44 [1.06 .. 6.66] | 2.33 [1.05 .. 6.21] | 2.40 [0.94 .. 6.83] |
| clang | fastest option | HRR (28) | 2.03 [1.33 .. 2.86] | 2.23 [1.28 .. 3.17] | 2.49 [1.03 .. 4.16] | 2.08 [1.19 .. 2.70] | 2.26 [1.16 .. 2.90] | 2.38 [0.92 .. 3.89] |
| clang | fastest option | VRR same-center (44) | 1.12 [0.91 .. 2.32] | 1.87 [1.05 .. 3.68] | 5.37 [2.48 .. 10.52] | 1.10 [0.92 .. 2.25] | 2.07 [1.18 .. 3.80] | 5.06 [2.33 .. 10.71] |
| clang | fastest option | HRR same-center (28) | 1.42 [1.05 .. 2.32] | 1.63 [1.13 .. 3.06] | 3.16 [2.19 .. 6.58] | 1.63 [1.15 .. 2.25] | 2.03 [1.49 .. 3.05] | 3.64 [2.22 .. 6.01] |
| clang | fastest option | all (144) | 1.65 [0.91 .. 6.46] | 1.99 [1.02 .. 6.33] | 3.22 [0.94 .. 10.52] | 1.71 [0.92 .. 6.66] | 2.18 [1.05 .. 6.21] | 3.26 [0.92 .. 10.71] |

Which option was the fastest (number of kernel × configuration cases):

| compiler | path search (default) | path search off (round 3) | round 3 paths, ordered HRR step |
| --- | --- | --- | --- |
| GCC | 334 | 82 | 16 |
| clang | 349 | 64 | 19 |

(different-center kernels; 72 kernels x 6 configurations per compiler.)

Every kernel, fastest round 4 option vs original (the default vs original in section 12.2 for
different-center kernels):

| kernel | GCC d n=1 | GCC d n=2 | GCC d n=10 | GCC f n=1 | GCC f n=2 | GCC f n=10 | clang d n=1 | clang d n=2 | clang d n=10 | clang f n=1 | clang f n=2 | clang f n=10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR_P_S | 1.08* | 1.07* | 1.01 | 1.06* | 1.08* | 1.14 | 1.06* | 1.09* | 1.01 | 1.11* | 1.10* | 1.16 |
| VRR_S_P | 1.02* | 1.07* | 0.95 | 1.07* | 1.07* | 1.16 | 1.05* | 1.11 | 0.94 | 1.12* | 1.08* | 1.20 |
| VRR_D_S | 1.06* | 1.06* | 1.06 | 0.98* | 1.04* | 1.05 | 1.02* | 1.05 | 1.04 | 1.06* | 1.05 | 1.11 |
| VRR_P_P | 1.24 | 1.30 | 1.10 | 1.26 | 1.30 | 1.16 | 1.21* | 1.19* | 1.11 | 1.27 | 1.16 | 0.94 |
| VRR_S_D | 1.07* | 1.06* | 1.35* | 1.01* | 1.01* | 0.98* | 1.02* | 1.02 | 1.15 | 1.06 | 1.05 | 1.09 |
| VRR_D_P | 1.58 | 1.53 | 1.25 | 1.58 | 1.51* | 1.23* | 2.19 | 1.94 | 1.16* | 2.01 | 1.83 | 1.43* |
| VRR_F_S | 1.13* | 1.14* | 1.09 | 1.12 | 1.13 | 0.97* | 1.13 | 1.18* | 1.28* | 1.17 | 1.15* | 1.16 |
| VRR_P_D | 1.46 | 1.36 | 1.09* | 1.38* | 1.29* | 0.99 | 1.71 | 1.63 | 1.19* | 1.96 | 1.65 | 1.33* |
| VRR_S_F | 1.16* | 1.14* | 1.12 | 1.11 | 1.14* | 1.09 | 1.15* | 1.14 | 1.27* | 1.18 | 1.15* | 1.05 |
| VRR_D_D | 2.55 | 2.44 | 2.37 | 2.55 | 2.32 | 2.12 | 3.34 | 2.59* | 2.89 | 3.23 | 2.90 | 2.84 |
| VRR_F_P | 2.65 | 2.63 | 2.48* | 2.77 | 2.53 | 2.49* | 3.42 | 3.17 | 2.81 | 3.54 | 3.50 | 3.30 |
| VRR_G_S | 1.25 | 1.30 | 1.30 | 1.25 | 1.32 | 1.18 | 1.32 | 1.46 | 1.48* | 1.33 | 1.44 | 1.39* |
| VRR_P_F | 2.07* | 1.97 | 2.11 | 1.93 | 1.91 | 1.89 | 2.22 | 2.11 | 1.87 | 2.28 | 1.95 | 1.76 |
| VRR_S_G | 1.29 | 1.33 | 1.50 | 1.27 | 1.32 | 1.23 | 1.39 | 1.59 | 1.76 | 1.39 | 1.49 | 1.46 |
| VRR_D_F | 2.11* | 2.11* | 2.67 | 2.38* | 2.26* | 2.60 | 2.20 | 1.97 | 3.00 | 2.11* | 1.94 | 2.87 |
| VRR_F_D | 3.03 | 2.80 | 3.46 | 3.27 | 3.18 | 3.28 | 3.55 | 2.95 | 3.77 | 4.31 | 3.37 | 3.75 |
| VRR_G_P | 3.60 | 3.53 | 3.42 | 3.46 | 3.29 | 3.17 | 3.94 | 3.59 | 3.62 | 4.07 | 3.88 | 3.51 |
| VRR_H_S | 1.55 | 1.55 | 1.39 | 1.55 | 1.58 | 1.64 | 1.55 | 1.60 | 1.56 | 1.45 | 1.51 | 1.56 |
| VRR_P_G | 2.00 | 2.04 | 2.75 | 1.97 | 2.03 | 2.29 | 2.14 | 2.10* | 2.91* | 2.37 | 2.16* | 2.43* |
| VRR_S_H | 1.45* | 1.47 | 1.53 | 1.51 | 1.49 | 1.45* | 1.46 | 1.64 | 1.40* | 1.62 | 1.76 | 1.75 |
| VRR_D_G | 2.28 | 2.24 | 2.18 | 2.31 | 2.32 | 2.24 | 2.15 | 1.79 | 2.24 | 1.99 | 1.84 | 2.38 |
| VRR_F_F | 3.18 | 3.22 | 3.48 | 3.35 | 3.19 | 3.02 | 2.73* | 2.46* | 3.06 | 2.88 | 2.70 | 3.04 |
| VRR_G_D | 3.41 | 3.70 | 3.71 | 3.87 | 3.95* | 3.52 | 3.41 | 3.07 | 3.37 | 3.56 | 3.38 | 3.44 |
| VRR_H_P | 4.41* | 3.78* | 3.45* | 4.67 | 4.20 | 4.13 | 4.18 | 3.66 | 3.74* | 4.62 | 4.21 | 4.36 |
| VRR_I_S | 1.88 | 1.88 | 1.85* | 1.84 | 1.84 | 1.94 | 1.68 | 1.75 | 1.61 | 1.80 | 1.94 | 1.98 |
| VRR_P_H | 2.59 | 2.31 | 2.57 | 2.72 | 2.43 | 2.97 | 2.33 | 2.20 | 2.57 | 2.40 | 2.43 | 2.69 |
| VRR_S_I | 1.83 | 1.86 | 1.74* | 1.83 | 1.90 | 2.02 | 1.83 | 1.89 | 1.68 | 1.83 | 1.87 | 1.82 |
| VRR_D_H | 2.65 | 2.78 | 2.41* | 2.73 | 2.78 | 2.45* | 2.15* | 2.05* | 2.22* | 2.21* | 2.17* | 2.36* |
| VRR_F_G | 4.17 | 4.14 | 4.85 | 4.37 | 4.18 | 5.00 | 2.93* | 2.77* | 3.35 | 3.30 | 3.03* | 3.80 |
| VRR_G_F | 5.66 | 5.73 | 6.56* | 6.28 | 6.18 | 7.34 | 4.44 | 3.61* | 4.59 | 4.60* | 4.29* | 5.16 |
| VRR_H_D | 6.09 | 6.26 | 5.91 | 6.36 | 6.56 | 6.14 | 5.45 | 4.54 | 5.11 | 5.05 | 4.47 | 5.38 |
| VRR_I_P | 6.14* | 5.75 | 5.00 | 6.25* | 6.10* | 4.98 | 5.22 | 4.99 | 4.10 | 5.71 | 5.40 | 4.41 |
| VRR_J_S | 2.31 | 2.22 | 2.02 | 2.35 | 2.30 | 2.09 | 2.04 | 2.05 | 1.87 | 2.03 | 2.12 | 1.90 |
| VRR_P_I | 2.62* | 2.40* | 2.28* | 2.71* | 2.66* | 2.40* | 2.20 | 2.14* | 2.24* | 2.35* | 2.30 | 2.38 |
| VRR_S_J | 2.29 | 2.21 | 2.12 | 2.34 | 2.33 | 2.10 | 1.98 | 2.06 | 2.01 | 2.00 | 2.11 | 1.97 |
| VRR_D_I | 3.57 | 3.38* | 3.96 | 4.08 | 3.37 | 4.14* | 2.44* | 2.40* | 2.49 | 2.62* | 2.56* | 2.65* |
| VRR_F_H | 5.31 | 4.77 | 5.56 | 4.96 | 4.72 | 5.86 | 3.36 | 3.07 | 3.27 | 3.43 | 3.22 | 4.14 |
| VRR_G_G | 6.74 | 6.05 | 6.48 | 7.02 | 6.28 | 7.26 | 4.50 | 4.29 | 4.44 | 4.62 | 4.38 | 4.80 |
| VRR_H_F | 7.82 | 7.06 | 7.95* | 7.97 | 7.01* | 8.52* | 5.97 | 5.44 | 6.27 | 6.11 | 5.76 | 6.83 |
| VRR_I_D | 8.18 | 8.69 | 9.38* | 8.54 | 8.52 | 9.58* | 6.46 | 6.33* | 6.83 | 6.66 | 5.67* | 6.82 |
| VRR_J_P | 7.48 | 6.99 | 5.82 | 8.12 | 7.48 | 6.37 | 5.83 | 5.43 | 4.80 | 6.39 | 6.21 | 5.53 |
| VRR_K_S | 2.84 | 2.44 | 2.35 | 2.90 | 2.59 | 2.40 | 2.36 | 2.17 | 2.22 | 2.47 | 2.29 | 2.15 |
| VRR_P_J | 3.66* | 3.55* | 3.40 | 4.01* | 3.76* | 3.62 | 2.60* | 2.43* | 2.49 | 2.77 | 2.67* | 2.75 |
| VRR_S_K | 2.67 | 2.27 | 2.38 | 2.77 | 2.42 | 2.18* | 2.22 | 1.98 | 2.19 | 2.33 | 2.18 | 2.19 |
| HRR_P_P | 1.14 | 1.10 | 1.16* | 1.09 | 1.14 | 1.04* | 1.64 | 1.45* | 1.03 | 1.34* | 1.25 | 1.05 |
| HRR_D_P | 1.11 | 1.16* | 1.21 | 1.12* | 1.14* | 0.96* | 1.43* | 1.35* | 1.25 | 1.34* | 1.26 | 1.06 |
| HRR_P_D | 1.18 | 1.18* | 1.14* | 1.24 | 1.16* | 0.96 | 1.33 | 1.28 | 1.14 | 1.19* | 1.16 | 0.92 |
| HRR_D_D | 2.12 | 2.03 | 1.70 | 1.82 | 1.95 | 1.62* | 2.18* | 2.39* | 2.07* | 1.89 | 2.12 | 1.79* |
| HRR_F_P | 1.44* | 1.48* | 1.40* | 1.27* | 1.36* | 1.24* | 2.18 | 2.29 | 1.98 | 2.19 | 2.28 | 1.85 |
| HRR_P_F | 1.46 | 1.46 | 1.41 | 1.28* | 1.34* | 1.19* | 2.13 | 2.10 | 1.90 | 1.98 | 2.19 | 1.74* |
| HRR_D_F | 1.59 | 1.75 | 2.45 | 1.73 | 1.81 | 1.70* | 2.00 | 2.40 | 3.13 | 1.98* | 2.26 | 2.49 |
| HRR_F_D | 1.51 | 1.72 | 2.47* | 1.72 | 1.81 | 1.69 | 1.82 | 2.18 | 2.96 | 2.29 | 2.43 | 2.52 |
| HRR_G_P | 1.49 | 1.57 | 1.89* | 1.67 | 1.73 | 1.59* | 2.09 | 2.30 | 2.42* | 1.99* | 2.25 | 2.42 |
| HRR_P_G | 1.49 | 1.57 | 1.88 | 1.67 | 1.66 | 1.61* | 1.93 | 2.21 | 2.46 | 2.14 | 2.40 | 2.48 |
| HRR_D_G | 1.68* | 1.81 | 2.27 | 1.71 | 1.85 | 2.17* | 2.00 | 2.19 | 2.52* | 2.06* | 2.26* | 2.54* |
| HRR_F_F | 1.87 | 1.94 | 2.13 | 1.77 | 1.95 | 1.74 | 2.40 | 2.64 | 2.65 | 2.00 | 2.33 | 2.24 |
| HRR_G_D | 1.51 | 1.74 | 2.44 | 1.84 | 1.94 | 2.24 | 2.00* | 2.29 | 2.77 | 2.22 | 2.63 | 3.21 |
| HRR_H_P | 1.55 | 1.73 | 2.44 | 1.82 | 1.91 | 1.88 | 1.69 | 1.99 | 2.75 | 2.21 | 2.51 | 2.71 |
| HRR_P_H | 1.57 | 1.74 | 2.48 | 1.77 | 1.91 | 1.89 | 1.90 | 2.31 | 3.23 | 2.17 | 2.46 | 2.73 |
| HRR_D_H | 1.86 | 1.79 | 1.99 | 1.74* | 1.79 | 2.10 | 2.31 | 2.52 | 2.76 | 2.26 | 2.55 | 2.53 |
| HRR_F_G | 3.32 | 2.97 | 2.58 | 2.83 | 2.68 | 2.35 | 2.06* | 2.35 | 2.66 | 1.96 | 2.26 | 2.67 |
| HRR_G_F | 3.05 | 2.92 | 2.72 | 3.26 | 3.08 | 2.47 | 2.36 | 2.61 | 2.85 | 2.11 | 2.52 | 2.99 |
| HRR_H_D | 1.77 | 1.88 | 2.09 | 1.84 | 2.00 | 2.08 | 1.88 | 2.30 | 2.69 | 2.33 | 2.56 | 2.58 |
| HRR_I_P | 1.59 | 1.82 | 2.33 | 2.07* | 2.15* | 2.25 | 1.79 | 2.17 | 2.68 | 2.39 | 2.66 | 2.98 |
| HRR_P_I | 1.87* | 1.89 | 2.32 | 2.81 | 2.59 | 2.38 | 1.99 | 2.29 | 2.69 | 2.08* | 2.38 | 2.95 |
| HRR_D_I | 3.21 | 2.93 | 2.59 | 3.28 | 2.95 | 2.59 | 2.15 | 2.13* | 2.64 | 2.36 | 2.23 | 2.76 |
| HRR_F_H | 3.48 | 3.07 | 3.45 | 2.94 | 2.67 | 3.09 | 2.86 | 3.04 | 3.81 | 2.57 | 2.80 | 3.70 |
| HRR_G_G | 3.70 | 3.26 | 3.81 | 2.93 | 2.69 | 3.17 | 2.83 | 3.17 | 4.16 | 2.70 | 2.71 | 3.42 |
| HRR_H_F | 2.77 | 3.13 | 3.21 | 3.42 | 3.17 | 2.94 | 2.80 | 3.07 | 3.96 | 2.70 | 2.90 | 3.89 |
| HRR_I_D | 2.61 | 2.46 | 2.57 | 3.53 | 2.96 | 2.54 | 1.95* | 2.29* | 2.65 | 2.23 | 2.39 | 2.79 |
| HRR_J_P | 1.78 | 1.96 | 2.21 | 2.10 | 2.19 | 2.29 | 1.81 | 2.22 | 2.58 | 2.42 | 2.48 | 2.49 |
| HRR_P_J | 1.97 | 2.12 | 2.17 | 1.93 | 2.09 | 2.29 | 2.29 | 2.17 | 2.55 | 2.11 | 2.49 | 2.57 |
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

(d = double, f = float; * = the fastest option was not the default.)

### 12.5 Search, generation and compile time per kernel

Search: the one-off search of the stored plans (VRR / HRR plan); generation: the kernel with path
search off / on (stored plans); compile: sum over float and double instantiations in one translation
unit, path search off / on; `.text` in KiB, off / on.

| kernel | search (s) | generation off / on (s) | GCC compile off / on (s) | clang compile off / on (s) | GCC .text off / on | clang .text off / on |
| --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 0.1 | 0.03 / 0.02 | 0.2 / 0.2 | 0.1 / 0.1 | 13 / 14 | 11 / 14 |
| HRR_D_P | 0.6 | 0.06 / 0.06 | 0.3 / 0.3 | 0.1 / 0.1 | 16 / 17 | 13 / 13 |
| HRR_P_D | 3.1 | 0.06 / 0.07 | 0.3 / 0.3 | 0.1 / 0.1 | 16 / 18 | 14 / 14 |
| HRR_D_D | 3.7 | 0.15 / 0.19 | 0.9 / 0.5 | 0.2 / 0.2 | 30 / 29 | 25 / 24 |
| HRR_F_P | 0.7 | 0.10 / 0.12 | 0.4 / 0.4 | 0.2 / 0.2 | 23 / 24 | 19 / 19 |
| HRR_P_F | 9.3 | 0.11 / 0.14 | 0.4 / 0.4 | 0.2 / 0.2 | 24 / 24 | 20 / 20 |
| HRR_D_F | 26.5 | 0.33 / 0.48 | 1.0 / 0.9 | 0.4 / 0.3 | 52 / 46 | 43 / 37 |
| HRR_F_D | 4.8 | 0.27 / 0.36 | 1.0 / 0.8 | 0.3 / 0.3 | 50 / 44 | 40 / 36 |
| HRR_G_P | 2.6 | 0.17 / 0.23 | 0.6 / 0.6 | 0.2 / 0.2 | 33 / 32 | 28 / 27 |
| HRR_P_G | 25.8 | 0.19 / 0.25 | 0.6 / 0.6 | 0.3 / 0.2 | 35 / 33 | 30 / 27 |
| HRR_D_G | 103.3 | 0.54 / 0.78 | 1.8 / 1.5 | 0.5 / 0.5 | 81 / 74 | 68 / 60 |
| HRR_F_F | 16.0 | 0.66 / 0.88 | 2.0 / 1.6 | 0.7 / 0.6 | 85 / 68 | 80 / 65 |
| HRR_G_D | 7.6 | 0.45 / 0.76 | 1.7 / 1.3 | 0.5 / 0.5 | 77 / 65 | 61 / 53 |
| HRR_H_P | 4.7 | 0.28 / 0.40 | 0.9 / 0.9 | 0.3 / 0.3 | 48 / 47 | 42 / 40 |
| HRR_P_H | 69.4 | 0.30 / 0.45 | 1.0 / 0.9 | 0.4 / 0.3 | 52 / 49 | 45 / 41 |
| HRR_D_H | 292.3 | 0.87 / 1.31 | 3.2 / 2.4 | 0.8 / 0.7 | 109 / 91 | 95 / 79 |
| HRR_F_G | 255.2 | 1.36 / 1.95 | 5.5 / 3.3 | 1.0 / 0.9 | 151 / 116 | 123 / 102 |
| HRR_G_F | 24.0 | 1.09 / 1.47 | 4.0 / 2.6 | 1.0 / 0.8 | 133 / 102 | 118 / 94 |
| HRR_H_D | 10.1 | 0.73 / 1.05 | 2.6 / 1.9 | 0.7 / 0.6 | 102 / 80 | 86 / 71 |
| HRR_I_P | 6.9 | 0.42 / 0.65 | 1.3 / 1.3 | 0.5 / 0.5 | 68 / 64 | 58 / 54 |
| HRR_P_I | 197.3 | 0.46 / 0.73 | 1.5 / 1.4 | 0.5 / 0.5 | 73 / 68 | 65 / 57 |
| HRR_D_I | 658.8 | 1.28 / 1.90 | 4.9 / 4.1 | 1.1 / 1.0 | 154 / 127 | 132 / 112 |
| HRR_F_H | 866.8 | 2.08 / 2.83 | 11.0 / 8.6 | 1.5 / 1.2 | 197 / 161 | 166 / 132 |
| HRR_G_G | 117.6 | 2.34 / 2.93 | 19.3 / 5.6 | 1.8 / 1.4 | 237 / 183 | 188 / 146 |
| HRR_H_F | 46.9 | 1.69 / 2.18 | 10.8 / 4.0 | 1.5 / 1.2 | 187 / 140 | 159 / 118 |
| HRR_I_D | 14.5 | 1.08 / 1.54 | 4.3 / 2.9 | 1.0 / 0.9 | 143 / 112 | 120 / 103 |
| HRR_J_P | 8.8 | 0.61 / 0.94 | 1.8 / 1.7 | 0.7 / 0.6 | 89 / 81 | 78 / 69 |
| HRR_P_J | 424.8 | 0.68 / 1.06 | 2.1 / 1.9 | 0.7 / 0.7 | 97 / 86 | 88 / 74 |
| VRR_S_S | 0.0 | 0.00 / 0.00 | 0.1 / 0.1 | 0.1 / 0.1 | 6 / 6 | 5 / 5 |
| VRR_P_S | 0.0 | 0.02 / 0.01 | 0.2 / 0.2 | 0.1 / 0.1 | 15 / 15 | 11 / 11 |
| VRR_S_P | 0.0 | 0.02 / 0.01 | 0.3 / 0.3 | 0.1 / 0.1 | 15 / 15 | 11 / 11 |
| VRR_D_S | 0.0 | 0.03 / 0.02 | 0.3 / 0.3 | 0.2 / 0.2 | 16 / 16 | 17 / 17 |
| VRR_P_P | 0.0 | 0.04 / 0.03 | 0.3 / 0.3 | 0.2 / 0.2 | 17 / 17 | 18 / 18 |
| VRR_S_D | 0.0 | 0.04 / 0.02 | 0.3 / 0.3 | 0.2 / 0.2 | 17 / 17 | 17 / 17 |
| VRR_D_P | 0.2 | 0.07 / 0.06 | 0.4 / 0.5 | 0.2 / 0.2 | 28 / 28 | 26 / 26 |
| VRR_F_S | 0.1 | 0.05 / 0.05 | 0.4 / 0.4 | 0.2 / 0.2 | 22 / 22 | 19 / 19 |
| VRR_P_D | 0.3 | 0.08 / 0.08 | 0.5 / 0.5 | 0.2 / 0.2 | 28 / 28 | 27 / 27 |
| VRR_S_F | 0.1 | 0.07 / 0.06 | 0.4 / 0.4 | 0.2 / 0.2 | 23 / 23 | 19 / 19 |
| VRR_D_D | 0.6 | 0.20 / 0.23 | 1.0 / 1.0 | 0.3 / 0.3 | 60 / 57 | 46 / 43 |
| VRR_F_P | 0.4 | 0.13 / 0.14 | 0.8 / 0.8 | 0.3 / 0.3 | 47 / 45 | 36 / 35 |
| VRR_G_S | 0.1 | 0.08 / 0.09 | 0.5 / 0.5 | 0.2 / 0.2 | 32 / 30 | 27 / 27 |
| VRR_P_F | 1.0 | 0.17 / 0.19 | 0.9 / 0.9 | 0.3 / 0.3 | 51 / 51 | 40 / 40 |
| VRR_S_G | 0.3 | 0.14 / 0.16 | 0.5 / 0.5 | 0.2 / 0.2 | 32 / 31 | 28 / 27 |
| VRR_D_F | 4.0 | 0.43 / 0.57 | 2.2 / 2.2 | 0.6 / 0.6 | 120 / 118 | 94 / 90 |
| VRR_F_D | 2.8 | 0.39 / 0.49 | 1.8 / 1.8 | 0.5 / 0.5 | 98 / 97 | 75 / 69 |
| VRR_G_P | 1.0 | 0.23 / 0.29 | 1.3 / 1.3 | 0.4 / 0.4 | 71 / 70 | 52 / 52 |
| VRR_H_S | 0.2 | 0.15 / 0.19 | 0.8 / 0.8 | 0.3 / 0.3 | 50 / 48 | 43 / 42 |
| VRR_P_G | 2.6 | 0.33 / 0.42 | 1.5 / 1.5 | 0.4 / 0.4 | 83 / 84 | 61 / 62 |
| VRR_S_H | 1.7 | 0.28 / 0.33 | 0.8 / 0.8 | 0.3 / 0.3 | 50 / 50 | 44 / 43 |
| VRR_D_G | 11.0 | 0.79 / 1.06 | 4.9 / 4.5 | 1.3 / 1.2 | 223 / 207 | 176 / 163 |
| VRR_F_F | 6.4 | 0.88 / 1.14 | 4.4 / 4.4 | 1.1 / 1.0 | 202 / 199 | 154 / 146 |
| VRR_G_D | 3.9 | 0.66 / 0.86 | 3.4 / 3.4 | 0.8 / 0.8 | 161 / 158 | 120 / 115 |
| VRR_H_P | 1.4 | 0.40 / 0.54 | 2.1 / 2.2 | 0.6 / 0.6 | 113 / 112 | 85 / 82 |
| VRR_I_S | 0.5 | 0.26 / 0.34 | 1.2 / 1.2 | 0.4 / 0.4 | 73 / 71 | 62 / 59 |
| VRR_P_H | 10.7 | 0.58 / 0.75 | 2.6 / 2.5 | 0.7 / 0.6 | 133 / 128 | 97 / 91 |
| VRR_S_I | 4.8 | 0.47 / 0.57 | 1.2 / 1.2 | 0.4 / 0.4 | 73 / 72 | 62 / 60 |
| VRR_D_H | 34.8 | 1.26 / 1.89 | 11.2 / 11.8 | 2.2 / 2.4 | 361 / 366 | 283 / 287 |
| VRR_F_G | 23.0 | 1.54 / 2.02 | 10.8 / 9.9 | 2.2 / 2.4 | 360 / 342 | 282 / 261 |
| VRR_G_F | 11.3 | 1.39 / 1.84 | 8.3 / 7.7 | 1.8 / 1.9 | 303 / 300 | 227 / 222 |
| VRR_H_D | 5.1 | 0.99 / 1.32 | 6.2 / 6.0 | 1.4 / 1.2 | 239 / 236 | 180 / 166 |
| VRR_I_P | 2.9 | 0.63 / 0.86 | 3.3 / 3.4 | 0.8 / 0.8 | 158 / 159 | 120 / 114 |
| VRR_J_S | 0.7 | 0.43 / 0.57 | 1.8 / 1.7 | 0.6 / 0.5 | 107 / 101 | 82 / 77 |
| VRR_P_I | 22.6 | 0.92 / 1.27 | 4.2 / 4.5 | 1.0 / 1.0 | 191 / 193 | 138 / 136 |
| VRR_S_J | 10.8 | 0.75 / 0.91 | 1.8 / 1.7 | 0.6 / 0.5 | 107 / 100 | 83 / 75 |
| VRR_D_I | 93.7 | 1.93 / 2.78 | 20.1 / 21.9 | 3.1 / 3.2 | 520 / 532 | 398 / 405 |
| VRR_F_H | 89.4 | 2.52 / 3.25 | 25.4 / 21.0 | 3.7 / 3.3 | 624 / 573 | 481 / 430 |
| VRR_G_G | 39.9 | 2.72 / 3.42 | 19.3 / 19.1 | 3.3 / 3.1 | 558 / 516 | 416 / 390 |
| VRR_H_F | 20.6 | 2.16 / 2.73 | 13.9 / 14.1 | 2.7 / 2.4 | 451 / 424 | 341 / 315 |
| VRR_I_D | 9.0 | 1.44 / 1.94 | 10.6 / 9.8 | 2.0 / 2.0 | 341 / 327 | 255 / 232 |
| VRR_J_P | 4.2 | 0.90 / 1.24 | 5.4 / 5.1 | 1.2 / 1.1 | 235 / 217 | 173 / 153 |
| VRR_K_S | 1.0 | 0.66 / 0.91 | 2.7 / 2.4 | 0.8 / 0.7 | 161 / 144 | 120 / 102 |
| VRR_P_J | 50.5 | 1.38 / 1.88 | 8.1 / 7.7 | 1.6 / 1.6 | 280 / 281 | 201 / 203 |
| VRR_S_K | 24.1 | 1.15 / 1.46 | 2.7 / 2.5 | 0.8 / 0.7 | 161 / 149 | 120 / 107 |

## Appendix A. Prompts and console output

Every prompt of round 4 and all text I printed to the console, in order. Tool calls and their output (shell commands, compiler and benchmark output, file edits) are not included; the raw session log has them. Notes:

* The session log does not record every message: most short progress messages of this round are missing from it. Messages the log has are taken from it; the others are copied from the conversation itself. All are numbered.
* Part of one response (during prompt 5) was stopped by a safety classifier; its text was withheld and is not reproduced.
* Question dialogs, their answers, plan approvals and interruptions are noted in brackets. Automatic messages (background-task notifications, “Tool loaded.” notices, session continuation messages) are not prompts and are not reproduced.
* The final reply of the round (after this report was written) is not included.

### Prompt 1 (2026-12-02 00:30:51 UTC)

> /plan Thank you! Let us begin round 4. For round 4, I am interested in the combined application of the VRR and HRR. Currently, the VRR builds on one center, then another. The HRR builds base integrals with the VRR, then transfers angular momentum with the HRR to the other center. In reality, integral optimization is a pathfinding problem in which final integrals should be constructed with a carefully selected combination of the VRR and HRR simultaneously, if this makes sense. I wonder if it is possible to automate this discovery process in a way that minimizes the total number of operations, and eventually minimizes the actual run time. Let this be a new method separate from VRR and HRR. What are some ideas for generating these types of kernels? We will probably need a new method in recurrences.py, as well as a new code generator. If this idea is feasible, please prepare a plan for such an implementation. Feel free to perform a literature search for ideas.

#### Console output for prompt 1

**[1]** I'll begin round 4 by studying the problem in the current code and the literature, then prepare the plan. First, loading the web search tools:

**[2]** The existing plan file is round 3's plan, a different task, so I'll overwrite it. I already know the relevant code well from rounds 1–3, so I'll explore it myself instead of starting agents. Starting with the literature, several searches in parallel:

**[3]** Useful hits. Most relevant to us:
- **Johnson, Gill & Pople (1993):** PRISM for molecular electrostatic potentials, which is exactly our integral type.
- **Their 1991 "one-center McMurchie–Davidson tree-search problem" paper.**
- **A 2016 J. Phys. Chem. A paper:** a search for the recurrence path with the fewest intermediates.
- **Two 2026 preprints on recurrence-graph code generation:** RECURSUM, and FusionRCG, which addresses register pressure.

Reading the key ones for details:

**[4]** Gill's 1994 review is blocked behind an access wall. Searching for the tree-search paper itself, the details of Liu–Furlani–Kong, and Libint's strategy machinery:

**[5]** Fetching two more relevant papers: the Asadchev–Valeev preprint on memory-efficient three-center recursion, and Barca, Loos & Gill on choosing recurrence paths and where to contract:

**[6]** Enough literature for the plan. The search problem is well recognized in the field:
- **Late vs early contraction:** PRISM chose where to contract by contraction degree, including for electrostatic-potential integrals like ours.
- **Searching for optimal paths:** Johnson/Gill/Pople, Cisneros and Liu et al. searched for recurrence paths.
- **No single fixed path wins everywhere:** Barca & Loos reach that conclusion.

None of them combines a per-node mix of VRR and HRR with a choice of where to contract, under an operation-count cost model like ours. That is the opening for round 4.

Now quantifying the starting point. For several different-center kernels: today's VRR-kernel cost per primitive, the HRR kernel's split (per primitive plus once per grid point), and its number of contracted intermediates. Also checking whether SciPy's MILP solver is available for exact optimization. All of this is read-only, with bytecode caching off:

**[7]** Today's split per G|G grid point:

| kernel | per primitive | once per grid point | total, 1 primitive | total, 10 primitives |
|---|---|---|---|---|
| VRR (HGP form) | 3,437 | 0 | 3,437 | 34,370 |
| HRR | 1,555 | 1,894 | 3,449 | 17,444 |

The HRR kernel also contracts 145 intermediates per primitive. SciPy's MILP solver (HiGHS) is available, so small instances can be solved exactly.

To judge feasibility before planning, I'm measuring how far today's per-node heuristic is from optimal on the two halves of the HRR kernel. This is an in-memory computation and writes no files:
- the HRR transfer step, counting intermediates;
- the one-center VRR that builds the base integrals.

**[8]** Within today's two fixed structures, the heuristics are already close to optimal: the HRR step is 4–8% above the exact minimum, and the one-center VRR 3–8% above it.

The real question for round 4 is whether freely mixing rules beats the best fixed structure. That means choosing per node among VRR on A, VRR on B and HRR, at any auxiliary index, and also choosing which intermediates to contract, at 1 and 10 primitives. Solving that joint problem exactly for small and medium kernels, against the two fixed structures optimized in the same model:

**[9]** Early evidence, in a simplified cost model with exact solutions:

| kernel | nprim | best fixed structure | free mix | gain |
|---|---|---|---|---|
| P\|P | 1 | 54 | 54 | 0% |
| P\|P | 10 | 549 | 543 | 1% |
| D\|P | 1 | 150 | 144 | 4% |
| D\|D | 1 | 381 | 369 | 3% |
| D\|D | 10 | 2,739 | 2,733 | 0.2% |
| F\|P | 1 | 285 | 279 | 2% |
| F\|D | 1 | 660 | 649 (not proven optimal) | ≥ 2% |

The exact solver also slows down sharply: D|D took 198 s, and F|D hit the 240 s limit with a 13% gap. The larger kernels are still running in the background. Reading their interim output:

**[10]** Two things are clear. Freely mixing VRR and HRR beats the best fixed structure by only 0–4% at 1 primitive and about 1% at 10, in this model. And exact optimization is only practical for small kernels, so larger ones would need heuristic search.

Most of the measurable headroom (4–9% for the larger kernels) comes from better per-node choices within the existing structures. I'll put this evidence to you before fixing the plan's scope:

*[Question dialog answered by the user: scope → "Full new method, gated (Recommended)"; interface → "VRR arguments, RR_A_B (Recommended)"; nprim → "All: dispatch on nprim (Recommended)".]*

**[11]** Your choices: the full new method with a decision gate after the search phase; VRR arguments with the name `RR_<A>_<B>`; and run-time dispatch on nprim. Now finding every place in the bench tools that depends on the kernel kind (VRR/HRR), since an `RR` kind has to plug into each:

**[12]** I have what I need. Writing the round 4 plan to the plan file, replacing round 3's plan, which is already preserved in the committed round 3 report:

**[13]** The plan is written. The larger-kernel exact solves are still running in the background, and I'll add their results when they finish.

*[Plan approved by the user.]*

**[14]** Plan approved; starting phase 1, the search alone with no C++ yet. First the model in `recurrences.py`: node types, candidate rules, and a builder that turns a plan into the per-primitive part, the contracted values, and the once-per-grid-point HRR part, in the format the existing pipeline consumes:

**[15]** Now `pathsearch.py`, which holds:
- the graph and its rule costs, using the generator's own cost conventions;
- the three seeds reproducing today's structures (`dag`, `hgp`, HRR kernel);
- local search with exact incremental cost, plus iterated perturbation;
- the exact ILP;
- a report comparing against today's kernels.

**[16]** A fix before running: the exact check rebuilt the target list once per target, which is quadratic. Then validating the framework: each seed's counts must equal today's kernels' counts exactly (VRR `dag` and `hgp` per-primitive ops; HRR base and HRR-step ops):

**[17]** The framework reproduces today's kernels: the `dag`, `hgp` and HRR-step seeds match today's counts exactly. The HRR-kernel base part comes out 0–1% lower with the same rules (G|G 1,542 vs 1,555), from the order in which values are visited before common-subexpression elimination. Now running the search on medium kernels to see run times and gains:

**[18]** The search works, and every plan it found passes the exact check (two primitives with different inputs, so any step wrongly placed after contraction would be caught). Gains for medium kernels are modest, as expected: D|D −6.6/−4.4/−3.1% at nprim 1/2/10, F|D −4.4/−3.3/−2.5%, F|F −4.4/−2.5/−1.6%.

One weakness is visible: starting from the `dag` seed, the search gets stuck in poor local optima (F|F at nprim 2: 2,704 vs 1,992 from the `hgp` seed). The cause is that nodes a move newly pulls in inherit the seed's rule, which may be bad. I'm adding a better default for unused nodes, the cheapest rule by a bottom-up cost that ignores sharing, plus a fourth seed made of that rule alone. Then testing on the large kernels, where the plan-mode ILP showed the biggest gaps:

**[19]** The ordering key in `tree_policy` mixed up the two node shapes. It isn't needed anyway, because the recursion memoizes, so I'm removing it:

**[20]** Gains for the large kernels: G|G 5% at every nprim, and G|F 3–4%. The ILP numbers from planning (HRR step 867 vs today's 947 intermediates; one-center VRR −7.6%) show the search is reaching only about half of what is possible.

Its weakness is in how moves are made. A node that a move newly needs keeps a fixed, pre-assigned rule, even when another of its rules could reuse values already computed.

I'm changing this: when a node becomes needed, it picks the rule that is cheapest given what is already computed. Every rule choice made inside a move is recorded, so a rejected move can be undone exactly:

**[21]** Better: G|G now −7.1/−6.5/−5.3% at nprim 1/2/10, G|F −4.3/−4.5/−4.2%, D|D −6.1/−4.4/−3.1%, F|F −4.1/−3.1/−2.2%. All found plans pass the exact check. The G|G HRR part (1,762 operations) is now close to what the exact solver showed is possible for that part (about 1,734).

That puts most kernels right around the 5% gate in the plan. To give you the complete picture at the gate, I'm running the search for all 44 different-center kernels with LA+LB ≤ 8, both shell orders, in parallel. First checking whether the planning-phase solver job is still occupying cores:

**[22]** The planning-phase solver job confirms the trend. For F|D and G|D, free mixing is within 1–2% of the best fixed structure. For F|F the exact solver no longer converges within its time limit (45% gap), so it says little there. It has served its purpose, so I'm stopping it to free those cores for the full search:

**[23]** Running the full search for all 44 different-center kernels, one process per kernel. Each also checks its best plans exactly:

**[24]** The full search is running, about 10 minutes. When it finishes I'll have the gate numbers for every kernel.

**[25]** The full search is done. All 44 kernels pass the exact check, and where the exact optimum could be computed (the small kernels), the search reaches it.

Fewer operations than today's best kernel (the better of the VRR and HRR kernels at each nprim):

| | nprim 1 | nprim 2 | nprim 10 |
|---|---|---|---|
| median, all 44 kernels | 4.2% | 3.8% | 3.2% |
| median, LA+LB ≥ 6 | 4.2% | 4.5% | 4.4% |
| best | 10% (K\|S) | 10% | 10% |

- **Strongest gains:** the high-L kernels with an s or p shell (K|S, J|S, J|P, S|K), at 7–10%, and G|G at 5–7%.
- **Worse than today:** four kernels (D|F, D|G, D|H, D|I) are up to 1.4% worse at nprim = 1. For those, today's fully unrolled HRR step benefits from sharing that a per-intermediate search can't express. The generator could simply keep that step whenever it is cheaper.

That is below the roughly 5% threshold where the approved plan said to stop and check with you before building the generator:

*[Question dialog (how to continue at the gate); the user chose to clarify instead of answering.]*

**[26]** I've stopped at the gate. What would you like to clarify before deciding?

Some things you might want to know:
- what the search actually changes in a kernel;
- why mixing VRR and HRR freely gains so little;
- how the 4% would show up in run time;
- what building the RR generator would involve.

Nothing has been committed for round 4. So far the work consists of the new code in `recurrences.py` (the model) and `pathsearch.py` (the search), plus the results above.

### Prompt 2 (2026-12-02 01:54:41 UTC)

> I have a few questions:
> - What would it mean to merge the path search with the existing kernels? If I understand correctly, the path search implies using both the VRR and HRR to find the optimal recursion pathways to the final integrals. Would there be a need/use for separate VRR/HRR kernels at this point? What would a "path search VRR" kernel look like in contrast to a "path search HRR" kernel or a VRR/HRR kernel without the path search?
> - Are any kernels slower with the path search?
> - What do the results look like for smaller L kernels, especially those which reach the ILP optimum? Which kernels reach the ILP optimum?

#### Console output for prompt 2

**[1]** Good questions. Two of them need numbers I haven't printed yet:
- the exact optimum for all small kernels (LA+LB ≤ 4) at nprim 1, 2 and 10, not just at 1 for LA+LB ≤ 3;
- what the best plans actually consist of at each nprim.

Running both before answering, starting with the exact solves, one process per kernel with a time limit:

**[2]** While that runs, the second analysis: what the best plans contain at each nprim. For D|P, F|D, G|G and K|S, I'm counting the steps of each kind (VRR on A or on B, HRR before and after contraction) and the number of contracted values:

**[3]** The plan composition answers your first question well. I'll summarize it together with the exact-optimum results once those finish; the small-kernel solves are still running with a 3-minute limit each.

**[4]** Answers below; the per-kernel numbers come from the runs just completed.

**1. Merging the path search with the existing kernels**

The two kernels differ in one thing: what gets summed over the primitives.
- **VRR kernel:** sums the final integrals. All recurrence work happens per primitive.
- **HRR kernel:** sums the base integrals [e|0]. The HRR runs once, after the sum.

Inside both, the step for each intermediate (which axis, which shell) is a fixed rule of thumb. The path search uses the same building blocks but chooses freely, per intermediate, among VRR on A, VRR on B and HRR, and also what to sum.

What it finds is that the best plans fall into the same two shapes:

| G\|G | contracted values | HRR before / after contraction | VRR steps (A + B) | per primitive / once per point |
|---|---|---|---|---|
| today, VRR kernel (`hgp`) | 225 | 947 / 0 | 366 + 0 | 3,437 / 0 |
| search, best at nprim = 1 | 236 | 839 / 14 | 329 + 12 | 3,164 / 28 |
| today, HRR kernel | 145 | 0 / 947 | 366 + 0 | 1,542 / 1,894 |
| search, best at nprim ≥ 2 | 145 | 0 / 862 | 325 + 13 | 1,472 / 1,724 |

D|P and F|D look the same: VRR-kernel shape at nprim = 1, HRR-kernel shape from nprim = 2 on. At nprim = 1, "before" and "after" contraction cost the same, since there is nothing to sum, so that small mixture is not a real third shape. Kernels with an s shell have no HRR at all. For K|S the search just picks better VRR axes (257 instead of 294 steps, 10% fewer operations).

So the gain comes from better choices inside each shape, not from a new shape:
- **"Path-search VRR kernel":** today's VRR kernel (same interface, sums the final integrals) with the searched nprim = 1 plan inside.
- **"Path-search HRR kernel":** today's HRR kernel with the searched plan for larger nprim inside. For G|G that means 862 HRR steps after contraction instead of 947, and 338 VRR steps instead of 366, 13 of them on B.
- **Without the search:** today's kernels.

Do separate VRR and HRR kernels still make sense? The two shapes remain the right answers for the two regimes: one primitive vs contracted shells. Keeping two kernels or merging them into one `RR` kernel that switches on nprim only moves where that choice is made. Which is better depends on how Q-Chem chooses between them today. If it calls VRR kernels for nprim = 1 and HRR kernels otherwise, merging adds nothing beyond the better paths. If it uses one kind for everything, the merged kernel would also gain the right shape for each nprim.

**2. Are any kernels slower?**

No timings yet: no kernels have been generated in round 4. In operation counts, four kernels are slightly worse at nprim = 1: D|F +0.6%, D|G +1.4%, D|H +0.8%, D|I +0.6%; D|G is also +0.1% at nprim = 2. All are LA < LB, where today's best at nprim = 1 is the HRR kernel with its fully unrolled HRR step. That step shares partial products across intermediates, which a per-intermediate search can't express. The fix is simple: keep today's step whenever it is cheaper, so no kernel can come out worse in operations.

**3. Small-L kernels and the exact optimum**

Reduction in operations vs today's better kernel:

| kernel | nprim 1 | nprim 2 | nprim 10 | search = exact optimum? |
|---|---|---|---|---|
| P\|S, S\|P, D\|S, S\|D, F\|S, S\|F | 0% | 0% | 0% | yes, all nprim (today is already optimal) |
| P\|P | 0% | 5.5% | 1.2% | yes, all nprim |
| D\|P / P\|D | 4.2% / 2.1% | 2.3% / 2.2% | 0.5% / 0.5% | yes, all nprim |
| F\|P / P\|F | 4.0% / 4.2% | 3.5% / 3.4% | 2.7% / 2.7% | yes; for P\|F the solver hit its 3-minute limit, and the search matched the best it found |
| G\|S / S\|G | 5.4% | 5.2% | 5.1% | yes, all nprim (S\|G nprim 10: solver hit its limit, search matched) |
| D\|D | 6.1% | 4.4% | 3.1% | nprim 2 and 10 yes; nprim 1: 371 vs 369, 0.5% above the best plan the solver found before its time limit |

So the search reaches the exact optimum in 41 of the 42 kernel/nprim cases with LA+LB ≤ 4. These comparisons use the search's simplified cost model. The final counts after common-subexpression elimination can differ by a few operations: for D|D at nprim = 1 the solver's plan gives 354 against the search's 356. For LA+LB ≥ 5 the exact solver no longer finishes, so there is no optimality proof there.

**Two things would help me decide the next step with you:**
1. How does Q-Chem currently choose between the VRR and HRR kernel for a shell pair: by nprim, or always the same kind?
2. Given the above, do you prefer putting the searched paths into the existing VRR/HRR kernels, building the merged `RR` kernel as planned, or stopping the path search here?

### Prompt 3 (2026-12-02 02:21:23 UTC)

> /plan Two more question:
> - If I understand correctly, path search VRR is just allowing the HRR to be used within the VRR kernels, where each primitive integral is fully constructed and then contracted. Then path search HRR is allowing the HRR to be used within the construction of the base integrals (just as in the path search VRR), and then just doing HRR once all primitive quantities are contracted? So the general structure of both kernels is the same as before, just that we allow the HRR to be used where we previously only used the VRR?
> - Why are there more contracted values for (G|G) pathsearch (236 vs 225)? Does "contracted values" mean integrals? Because there should only be 225 cartesian (G|G) integrals.
> With these answered:
> 1) The choice between VRR and HRR is made by nprim and by LA/LB (LA/LB only for nprim=1,2). 
> 2) I welcome your input, but I would imagine incorporating the optimal search paths into the existing VRR/HRR kernels would be best in this case.
>
> We may proceed with the actual generation and benchmarking (opcounts, timings) of the path search kernels as we had done before. Please develop a plan for how this should be done. I think it may be worthwhile to have an input option for whether or not to use the path search; then it should in principle still be possible to generate the old VRR/HRR kernels, if anything just for the sake of comparison.

#### Console output for prompt 3

*[Followed immediately by the next prompt.]*

### Prompt 4 (2026-12-02 02:22:30 UTC)

> /plan Also please track how much longer it takes to generate/compile the path search kernels versus the standard kernels

#### Console output for prompt 4

**[1]** Before planning, let me verify two details behind your questions in the found G|G plans:
- what the 236 "contracted values" at nprim = 1 consist of;
- whether the HRR-kernel-shaped plan contracts only base integrals [e|0], or other values too.

This is an in-memory computation:

**[2]** Both points confirmed in the data, and round 4's direction has changed, so I'll answer your questions here and then rewrite the plan.

**Is the structure the same, with the HRR allowed where only the VRR was used before?** Essentially yes, with two refinements:
- **VRR kernels already use the HRR today.** Their `auto` setting picks between the pure two-center VRR (`dag`) and VRR on A followed by HRR within each primitive (`hgp`); G|G uses the latter, with 947 HRR steps per primitive.
  - **What the path search adds:** a choice per intermediate (VRR on A, VRR on B or HRR, along any axis) instead of one formulation and a fixed axis rule for the whole kernel. It can also use the HRR at higher auxiliary index m.
  - **The structure is unchanged:** each primitive's integrals are fully built, then summed.
- **HRR kernels:** a base integral [e|0] has nothing on B to transfer, so the HRR can't build it.
  - **Per primitive:** the work stays VRR, with better axis choices.
  - **What gets summed:** that set becomes free. For G|G at nprim = 4 it is 144 base integrals plus one other value, [h₂|p] (e = (5,2,0), b = (1,0,0)), which saves HRR steps after contraction.
  - **After contraction:** the HRR gets per-intermediate choices (G|G: 1,756 instead of 1,894 operations).

  So it is the same two-stage kernel, with more freedom in what is summed and how each value is built.

**Why 236 contracted values for G|G?** "Contracted values" are the values summed over primitives, so not only integrals. The nprim = 1 plan sums 211 of the 225 integrals plus 25 intermediates; the remaining 14 integrals are formed from those intermediates by HRR after the sum. With one primitive nothing is actually summed, so my cost model treated these extra values as free, and the search had no reason to prefer exactly the 225 integrals. It is an artifact of the model. In the plan below, a VRR kernel's plan always sums exactly its final integrals, as today.

Now rewriting the plan around your decisions:
- the searched paths go into the existing VRR/HRR kernels;
- an option turns the path search on or off, so the old kernels can still be generated;
- generation and compile times are tracked.

**[3]** The plan is ready for your review.

*[Plan approval requested; interrupted by the user.]*

### Prompt 5 (2026-12-02 02:30:33 UTC)

> All looks good. Just please reanalyze the changed files for code which is redundant, unused, or overly complex before proceeding with generation/testing. You may proceed with "auto" mode.

#### Console output for prompt 5

**[1]** Understood: the plan is approved, with one added first step, reviewing the round 4 code before generation and testing. Adding that step to the plan file, then reading the current `pathsearch.py` in full:

**[2]** Reviewing the round 4 code against the approved design turned up these issues:
- **Outdated names:** `pathsearch.py` still describes a separate `RR` kernel kind.
- **Unused or redundant code:**
  - the before-contraction B→A option (`pre_dir`), never searched;
  - the `post_dir` attribute;
  - `Graph.rules_of`, a wrapper that `build_RR_dag` searches linearly, where the existing child map would do.
- **Unneeded work:** each search reset recomputes estimates that never change.
- **A seed that never wins:** the `tree` seed was never the best start in any run.
- **Duplication:** `today_counts` re-derives today's kernel expressions, which `bench/opcount.py` also does separately.

The cleanup leaves one way to build each kernel's expressions, shared by the generator, the search and `opcount.py`. Starting with the `recurrences.py` part:

*[The rest of this response was stopped by a safety classifier; its text was withheld and is not reproduced.]*

**[3]** My last response was cut off by a safety classifier, so its remaining steps did not run.

**Where things stand:**
- **Done:** the cleanup of the round 4 model in `recurrences.py`. It is lint-clean and matches the approved design: one HRR direction before contraction, a child map passed to `build_RR_dag`, the HRR after contraction optional, and contracted values reported with their node.
- **Not done:** `pathsearch.py` still has the old version, and it no longer fits the new `recurrences.py` interface (the `rr_rules` arguments and `build_RR_dag` both changed). It won't run until it is rewritten.
- Nothing has been committed, and no kernels have been generated or timed yet.

**Remaining steps of the approved plan, in order:**
1. Finish the review by rewriting `pathsearch.py` to the new design: separate VRR and HRR searches, cached plans, and the shared counting functions.
2. Add the `path_search` option to `generate_vrr` / `generate_hrr`, and to the bench tools.
3. Verify:
   - `path_search=False` reproduces round 3's kernels byte for byte;
   - the exact checks;
   - regression with GCC and clang.
4. Benchmark: operation counts, timings, and generation/compile times.

Should I continue with step 1?

### Prompt 6 (2026-12-02 02:36:47 UTC)

> Yes, proceed

#### Console output for prompt 6

**[1]** Continuing with step 1, the rewrite of `pathsearch.py`, and step 2's generator interface, since the two are tied together:
- separate searches for VRR plans (the final integrals summed, one plan for every nprim) and HRR plans (free summed set, chosen to do well over nprim 2–30);
- plans cached as JSON in `paths/`, with on-the-fly search when an entry is missing;
- no full graph build when a stored plan is used;
- the exact check, with an optional comparison against the exact solver.

**[2]** Validating the rewritten search before connecting it to the generator:
- the seeds must still reproduce today's counts;
- random moves and their undo must keep the cost bookkeeping exact;
- a full search, save, load and exact check must work end to end for D|D.

**[3]** All checks pass. The seeds reproduce today's counts exactly, moves and their undo keep the bookkeeping exact, and stored plans load identically and pass the exact check.

Now step 2, the generator. Reading the current `vrr_cse_exprs` and the expression-building part of both generators:

**[4]** Now the generator changes:
- **`vrr_cse_exprs`:** accepts further candidates.
- **New `vrr_kernel_exprs` / `hrr_kernel_exprs`:** build exactly the expressions a VRR/HRR kernel writes, with the searched plan as one more candidate.
  - **Never worse:** the HRR side keeps the searched plan only if it is no worse than today at every design nprim. Where the plan's base set equals today's, it also tries the searched base part with today's HRR step.
  - **Untiled HRR kernels:** these keep their summed values within the host's `base_integrals` buffer.
- **`generate_vrr` / `generate_hrr`:** gain `path_search=False` and use the two functions above.

**[5]** Lint-clean. The first verification: with `path_search=False` the generator must still produce exactly round 3's kernels. Exporting the committed round 3 generator from git, and comparing both across the 14 option settings used in the round 3 review (2,064 files):

**[6]** That comparison ignores doc comments, a leftover from round 3's check. Both sides now carry the corrected comments, so the files should match byte for byte:

**[7]** Byte-identical. Next the bench tools: a `ng_path` variant for `sweep.py`, three `path_search` settings for `regress.py`, and `--path` for `opcount.py`, which will now use the generator's own expression functions instead of its own copy of the logic:

**[8]** Updating the three bench scripts:

**[9]** Now filling the plan store: every pair with LA+LB ≤ 8, plus the SP/SPD multishell pairs the regression tests use, one process per pair. Each plan records how long its search took, for the generation-cost comparison:

**[10]** While the search runs, the documentation:
- `README.md`: the new option;
- `main.py`: examples for VRR and HRR kernels;
- `bench/README.md`: the setting count of the regression tests.

**[11]** The documentation is updated. I'll continue when the plan search finishes:
- check the stored plans exactly;
- run the regression suite with the new settings;
- start the timing sweep (`orig`, `ng` = round 3 without path search, `ng_path`) on all 73 different-center kernels;
- measure generation and compile times.

**[12]** All 84 plans are stored. The searches took 62 CPU-minutes in total: median 4 s per plan, longest 867 s (HRR F|H; the LA < LB HRR searches explore two transfer directions). This is a one-off cost; generation reads the stored plans.

Next, the exact check of every stored plan (rational arithmetic, two primitives, multishell ratios), in parallel:

**[13]** All 84 stored plans pass the exact check. It took under 2 s, which is fast enough that I want to confirm the check really fails on a wrong plan. Corrupting one rule (the HRR step's sign) to see it caught, and timing a large check:

**[14]** The check is genuine: it catches a corrupted HRR step after contraction (in a single-shell and a multishell kernel) and a corrupted VRR step. It is fast because it only evaluates the stored plans.

Starting the regression suite with both compilers in the background: 15 settings, 1,050 checks each. Meanwhile, computing the final operation counts of all 73 different-center kernels with the path search off and on, using the generator's own expressions, so the never-worse selection is included:

**[15]** VRR S|S has no stored plan (the plan list starts at LA+LB = 1), so the generator searched on the fly. Its cost is zero, which made plan selection divide by zero. Making the selection robust to zero cost, and including S|S in the default plan list:

**[16]** Both regression runs started before this fix, and their VRR S|S kernel generated with `path_search` would have hit the same error. Checking their logs:

**[17]** Both regression runs stopped at generation, because of the S|S problem fixed just above, so they need rerunning. One quick last step: summarizing the operation counts already computed with the fix in place.

**[18]** Your usage limit has been reached, so I'm stopping here. Round 4 is roughly halfway: the generator now supports path search and counts operations correctly, but the regression tests have to be rerun and nothing has been timed yet. Nothing is committed.

**Done:**
- **Code review and cleanup** of the round 4 code. Of the search code, only the ILP-optimality check from the earlier gate analysis has not been rerun since the rewrite.
- **`path_search` option** for `generate_vrr` and `generate_hrr` (default `False`):
  - with it off, the output is byte-identical to round 3 (2,064 files over 14 option settings);
  - with it on, the searched path is used only where it has fewer operations; for HRR kernels it must be cheaper at nprim 2, 4, 10 and 30, and untiled kernels keep within the host's buffer.
- **85 stored plans** in `paths/` (1.2 MB of JSON). The one-off search took 62 CPU-minutes in total, median 4 s per plan, longest 867 s (HRR F|H). All plans pass the exact check, and the check does catch deliberately corrupted rules.
- **Operation counts with path search on vs off** (median ratio; 0.96 means 4% fewer operations):

  | kernels | nprim | median ratio | best | worse than off |
  |---|---|---|---|---|
  | 45 VRR | 1 | 0.960 | — | none |
  | 28 HRR | 2 | 0.965 | 0.931 | none |
  | 28 HRR | 10 | 0.969 | 0.930 | none |

  Nine VRR kernels are unchanged, and the minimum VRR ratio is just S|S, which has no operations, so it is omitted from the table. No HRR kernel is unchanged. The never-worse rule held for every kernel.
- **Docs and tools:** `README.md`, `main.py` examples, the `ng_path` sweep variant, 3 new regression settings, and `opcount.py --methods path`.

**Left to do:**
1. Rerun `bench/regress.py` with GCC and clang. Both runs failed at generation on the VRR S|S zero-division bug, which is now fixed.
2. Run the timing sweep: `python bench/sweep.py --centers 0 --variants orig,ng,ng_path --cxx g++,clang++ --cpu 5`.
3. Measure generation and compile time and code size, path search on vs off. The search times are already recorded in each plan file.
4. Write `bench/ROUND4_REPORT.md` and the `bench/README.md` round 4 section, then commit and push when you ask.

**[19]** Continuing with the remaining steps, starting with the two regression runs that had failed at generation:

**[20]** While the regression runs, measuring generation time per kernel for all 73 different-center kernels, with the path search off and on (stored plans). The generated sources are kept for the compile-time and code-size measurement that follows:

**[21]** Generating with stored plans takes 64 s for all 73 kernels against 48 s without path search (1.34×). The largest kernel, VRR G|G, takes 3.4 s against 2.7 s. The one-off search (62 CPU-minutes) comes on top.

Now compile time and `.text` size of the same kernels, GCC and clang, with `-Wall -Werror`, which also checks the path-search kernels compile cleanly:

**[22]** Both measurements show no extra compile cost: the path-search kernels compile slightly faster and are slightly smaller, because they have fewer operations. Both compilers build all 146 files with `-Wall -Werror` and no failures.

| | compile time, 73 kernels | `.text` | slowest kernel |
|---|---|---|---|
| GCC, path search off | 275 s | 9,391 KiB | 25.1 s |
| GCC, path search on | 259 s | 9,051 KiB | 21.7 s |
| clang, path search off | 58 s | 7,386 KiB | 3.7 s |
| clang, path search on | 57 s | 7,059 KiB | 3.3 s |

These were measured while the regression runs were compiling on other cores. The comparison between off and on is fair, but the absolute times are somewhat inflated. Waiting for the regression results before starting the timing sweep, which needs a quiet machine.

**[23]** With clang, all 1,050 regression checks pass (210 of them with path search), with no warnings. Waiting for GCC, which takes longer to compile the original generator's kernels.

**[24]** With GCC, all 1,050 regression checks also pass, including the 210 with path search, with no warnings. The machine is now idle, so starting the timing sweep:
- **kernels:** all 73 different-center kernels (VRR and HRR, LA+LB ≤ 8);
- **variants:** `orig`, `ng` (round 3, path search off) and `ng_path`;
- **settings:** GCC and clang, nprim 1, 2 and 10, 128,000 points, 5 repeats, CPU 5.

**[25]** While the sweep generates and builds, light work only: I'll prepare the round 4 report. Checking how completely the session log recorded this round's prompts and messages, which the appendix will need:

**[26]** The log is missing most of this round's short progress messages; it has 26 texts against roughly 70 printed. As in round 3, I'll take the messages the log has from it and copy the rest from the conversation. Checking the sweep's progress first:

**[27]** Writing the round 4 appendix source in the same format as round 3: prompts by log timestamp, messages from the log where it has them and copied from the conversation otherwise, plus notes for dialogs, approvals and the classifier-withheld part.

**[28]** The appendix source is written. Checking the sweep's progress before writing the report builder:

**[29]** The sweep is compiling the GCC kernels; the original generator's largest kernels take several minutes. Meanwhile I'll write the report builder, reusing the round 2/3 table helpers. Checking their exact output first:

**[30]** The table helpers assume four kernel groups including same-center, so round 4, with VRR and HRR different-center kernels only, will use its own small versions. I'll write the report once the timings are in. The sweep notifies when it finishes, and its build and run phases will take a while.

**[31]** The summary script's `--baseline` flag reads the other way round than intended, so I'll compute the comparisons directly. Path search on vs off, and both vs the original, per group and configuration, plus significant slowdowns and accuracy:

**[32]** The path search speeds the kernels up on average, but a few are measurably slower than round 3. Speedup of path search over round 3 (geometric mean, double / float):

| | VRR | HRR at nprim 1 | HRR at nprim 10 | all |
|---|---|---|---|---|
| GCC | 1.03–1.05 | 1.00 / 1.03 | 1.07 / 1.07 | 1.03–1.06 |
| clang | 1.03–1.06 | 0.99 / 1.02 | 1.12 / 1.14 | 1.02–1.09 |

- **Original and accuracy:** no kernel is slower than the original, and no kernel is flagged for accuracy.
- **Significantly slower than round 3:**
  - GCC: VRR D|I float nprim 10 (0.73) and HRR I|P float nprim 1 (0.88);
  - clang: VRR G|F float nprim 2, VRR D|I float nprim 2, and HRR G|D, F|G and I|D in double at nprim 1 (0.85–0.88).

Fewer operations did not always mean faster code. Before deciding anything, I'm re-timing exactly those kernels to see whether the slowdowns reproduce or were unlucky layouts:

**[33]** While those re-run, the likely explanation is register pressure. For the same kernels I'm comparing operation counts with the peak number of values kept live in the inner loop, as the generator schedules them:

**[34]** The likely cause shows up in the HRR kernels that were slower at nprim = 1:
- **The step after contraction now keeps more values live:** G|D 58 → 92, I|D 110 → 170, I|P 0 → 83.
- **That step is always emitted in the plain `'end'` order:** `generate_hrr` hard-codes it, unlike the per-primitive body, which gets the register-pressure-aware greedy order above 32 live values.
- **Why it hurts:** the searched step is built per intermediate with many temporaries, so the plain order spills more. At nprim = 1 that step is a large share of the time.

This also means the `main.py` comment claiming `store_order` applies to the HRR step is wrong; I'll correct it.

The fix to test is to schedule the searched HRR step with the same `store_order='auto'` rule as the other bodies, only when `path_search` is on, so the default kernels stay byte-identical. First the recheck results, to know which slowdowns are real.

**[35]** Four slowdowns reproduce. Three are in HRR kernels at nprim 1:

| compiler | kernel | precision | nprim | path search vs round 3 |
|---|---|---|---|---|
| GCC | HRR I\|P | float | 1 | 0.88 |
| GCC | VRR D\|I | float | 10 | 0.73 |
| clang | HRR G\|D | double | 1 | 0.83 |
| clang | HRR I\|D | double | 1 | 0.85 |

Three others are borderline (0.89–0.93). Two did not reproduce: clang VRR D|I float nprim 2 and HRR F|G double nprim 1.

That fits the register-pressure explanation for the HRR step. Making the searched HRR step use the same `store_order='auto'` rule as the other bodies, only when `path_search` is on, and correcting the wrong `main.py` comment:

**[36]** With path search off, the output is still byte-identical to round 3. Now timing the 28 HRR kernels again with both compilers, path search on (with the new step order) against off:

**[37]** Running; this covers the 28 HRR kernels with both compilers. I'll compare against the first run when it finishes.

**[38]** A large improvement. With the searched HRR step ordered like the other bodies, the HRR kernels are now on average 8–18% faster than round 3 (up to 2.1×), with no significant slowdown under either compiler. Before, they were 0–14% faster with some slowdowns.

This also suggests that round 3's own HRR step order is suboptimal, so I need to separate the two effects: how much comes from the searched paths and how much from the step order. For that I'm adding an explicit option `hrr_store_order` for the HRR step:
- **Default:** unchanged behaviour. Round 3's `'end'` order without path search (still byte-identical); `store_order`'s rule with path search.
- **Ablation:** a variant with today's paths but an ordered step.

**[39]** Defaults are still byte-identical. Now the final HRR timing run: variants `orig`, `ng` (round 3), `ng_path` (path search) and `ng_hrrorder` (round 3's paths with the ordered HRR step). All 28 different-center HRR kernels, both compilers, 5 repeats. The VRR kernels are unchanged since the first run, so their data stands.

**[40]** While the final HRR run goes, writing the round 4 report builder. It computes every number from the data:
- the two timing runs (VRR from the first run, HRR from the final one);
- operation counts, search, generation and compile times;
- the gate data: the exploratory search, the exact solver comparisons and the plan compositions;
- the appendix.

**[41]** Now the report template: the text sections, with placeholders for every computed number.

**[42]** The template is written. A few statements in it (which variant accounts for the HRR gain, where the remaining slowdowns are) still need checking against the final run. After that run:
- rerun the regression tests (the path-search HRR kernels changed);
- re-measure generation and compile times;
- archive the data and build the report.

**[43]** Final HRR results (speedup over round 3, geometric mean over the 28 HRR kernels):

| | GCC | clang |
|---|---|---|
| path search (final) | 1.09–1.19 | 1.14–1.18 |
| round 3 paths with ordered step | 1.01–1.10 | 1.01–1.12 |
| path search over the ordered step alone | 1.06–1.11 | 1.05–1.15 |

- **What the ordered step contributes:** most at nprim 1–2, almost nothing at nprim 10.
- **What the searched paths contribute:** 5–15% on top, at every nprim.
- **Regressions:** no HRR kernel is significantly slower than round 3, than the original, or than the ordered-step variant; no accuracy flags.

That corrects my template, which credited the step order with most of the gain. Archiving the data in the repo, then rerunning the regression tests (the path-search HRR kernels changed) and re-measuring generation and compile costs:

**[44]** Now re-measuring generation time, compile time and code size with the final code, and archiving them:

**[45]** Generation takes 65 s instead of 48 s. With the ordered HRR step, the path-search kernels now compile 14% faster with GCC (238 vs 276 s) and 6% faster with clang, and are 7–8% smaller.

Correcting the template statements the final data changed: how much of the HRR gain the step order explains, and the discussion section:

**[46]** Adding this round's later messages to the appendix source, then waiting for the regression runs before building the report:

**[47]** With clang, all 1,050 regression checks pass on the final code; GCC is still running. The report draft builds. One structural fix is needed: an appendix message of mine contains `##` headings, which become top-level sections of the report. Converting headings inside appendix messages to bold text, and checking the computed sections:

**[48]** Two corrections:
- **Section 9.5:** the table shows the first run's VRR data, so the text must say which cases reproduced in the re-run. It should also note that clang VRR G|F, unlike D|I, is a shell order the host uses.
- **Summary:** it undersells the compile results (6–14% faster, 7–8% smaller).

Then a look at the gate section and the speed tables:

**[49]** The ILP table is honest, but the sentence under it overstates the result: in 5 of the 42 cases the solver hit its time limit, so optimality is proven in 37 only. Rewording, labelling the "worst" row clearly, and checking the README's file list for the new files:

**[50]** Adding the new files to the README's structure paragraph, and a round 4 section plus file-table entries to `bench/README.md`:

**[51]** Documentation is in place. Waiting for the GCC regression run on the final code, then the final report build.

**[52]** With GCC, all 1,050 regression checks also pass on the final code, with no warnings. Building the final report and copying it into the repo:

**[53]** One last check: the new `main.py` examples (path search for VRR and HRR, and the ordered HRR step) must run and compile:

**[54]** Round 4 is complete: the searched recursion paths are in the VRR and HRR kernels behind a new option. Everything is tested, benchmarked and written up in `bench/ROUND4_REPORT.md`. Nothing is committed yet.

**What was added:**
- **`path_search` option** (off by default) for `generate_vrr` and `generate_hrr`, for different-center kernels.
  - With it off, the generator produces round 3's kernels byte for byte.
  - With it on, each intermediate can be built by VRR on A, VRR on B or HRR, and HRR kernels may contract any set of intermediates. A searched path is used only where it has fewer operations than round 3's.
- **`pathsearch.py`** does the search; the 85 searched plans are stored in `paths/`.
- **`hrr_store_order` option** (off by default) for the order of the HRR step; why it exists is below.

**Results vs round 3** (73 different-center kernels, 5 repeats, both compilers):

| | VRR kernels | HRR kernels |
|---|---|---|
| fewer operations (median) | 3.9% | 3.1–3.5% |
| speedup, GCC | 1.03–1.05× | 1.09–1.19× |
| speedup, clang | 1.03–1.06× | 1.14–1.18× |

- **The HRR step order mattered.** In the first timing run the searched HRR kernels were no faster at nprim = 1, and a few were up to 15% slower. Their final step is built from many small intermediates, and the generator had always emitted that step in its original order. It now uses the same register-aware ordering as the rest of the kernel. That ordering alone, applied to round 3's kernels, gives up to about 12% at nprim 1–2; the searched paths add 5–15% on top at every nprim.
- **No kernel is slower than your original,** and accuracy is unchanged.
- **Three VRR cases are slower than round 3:**
  - D|I float with GCC at nprim 10 (0.73) and with clang at nprim 2 (0.88); D|I is an order the host doesn't use;
  - G|F float with clang at nprim 2 (0.85–0.89), which is a production order. With GCC, G|F is 3–14% faster.

  The first two reproduced in a re-run; clang D|I at nprim 2 did not.

**Verification:**
- Every stored plan passes an exact check in rational arithmetic, which I confirmed catches deliberately broken plans.
- The regression suite passes all 1,050 checks with each compiler, with no warnings.
- All `main.py` examples, including the new ones, generate and compile cleanly.

**Generation and compile cost:**
- The search is a one-off: 62 CPU-minutes for all 85 plans, longest 14 minutes (HRR F|H).
- With the stored plans, generating the 73 kernels takes 65 s instead of 48 s.
- The path-search kernels compile 6–14% faster and are 7–8% smaller.

**Your decisions:**
1. **Defaults:** both options are off, so the default kernels are still round 3's. The results support turning `path_search` on, except for the one G|F float case above; `hrr_store_order='auto'` alone is a smaller step that needs no stored plans.
2. **Commit:** should I commit and push this as round 4? It adds `pathsearch.py`, `paths/` (1.2 MB of plans), the report, the raw results in `bench/results/zen5/round4/`, and the generator, bench and documentation changes.

### Prompt 7 (2026-12-02 04:18:47 UTC)

> These all sound excellent. Please create a round 4 document with detailed notes of the changes made, including how the path search algorithm is structured and how it works. Please also indicate generation and compile times, along with operation counts and timing data for all kernels. Also, please include the overall speedups for each kernel between round 4 and the original kernels (fastest for each kernel). Finally, please create an appendix with all prompts and responses. Then feel free to commit and push to the experimental branch.

#### Console output for prompt 7

**[1]** I'll expand the round 4 report as asked:
- more detail on how the path search algorithm is structured, with a worked example;
- per-kernel generation, search and compile times;
- a per-kernel table of the overall speedup over your original, taking the fastest round 4 option for each kernel. For same-center kernels that is round 3's code, which round 4 left unchanged.

For the worked example, reading a small stored plan (D|P) for each kernel type:

*[The next prompt arrived before this response continued.]*

### Prompt 8 (2026-12-02 04:19:16 UTC)

> Also, we can make pathfinding the default as long as we never make a worse choice.

#### Console output for prompt 8

**[1]** Understood: the path search becomes the default, under a never-worse rule. Today that rule is enforced in operation counts, but the timings showed three VRR cases slower despite fewer operations. I'll check whether a register-pressure guard catches them: keep a searched VRR body only if it needs no more live values than round 3's.

Comparing peak live values (path search on vs off) with the measured speedups for all 44 VRR kernels:

**[2]** A register-pressure guard would not help:
- **Doesn't flag the slow cases:** of the 6 kernels whose searched body needs more live values, only D|I is slower; the other five are 2–10% faster.
- **Can't catch G|F:** its one slow configuration has no more live values than round 3's.

So the generator's never-worse rule stays hardware-independent: a searched path is used only if it has no more operations.

Measured per kernel (geometric mean over 12 configurations), every LA ≥ LB order is at least as fast as round 3, apart from D|P at 0.998, which is within noise. The kernels slower on average are all LA < LB orders (D|I 0.96, P|J 0.98, P|I 0.98), which the host doesn't use. I'll document that.

For the default I'll use `path_search='auto'`:
- **'auto':** use a stored plan when one exists, otherwise round 3's paths. Generation never starts a search, which could take hours for L above 8.
- **True:** also searches plans that are missing.
- **False:** round 3.

**[3]** Implementing the new default:
- **`pathsearch.py`:** looking up a plan can now skip the search when it is missing.
- **Generator:** `path_search` gains the value `'auto'` and becomes the default. The HRR step is ordered whenever path search is on.
- **`opcount.py`:** its `auto` column reports the new default.
- **Bench tools:** a `path_search=False` setting in `regress.py` and `sweep.py` keeps round 3 covered.
- **Docs:** updated to match.

**[4]** With `path_search=False` the output is still byte-identical to round 3. Now the other direction: the new default kernels must be exactly the kernels that were timed. That means the path-search sources of the two timing runs for different-center kernels, and round 3's for same-center kernels:

**[5]** All 146 default kernels are byte-identical to the timed sources. The measured path-search timings are therefore exactly those of the new defaults, and no re-timing is needed.

Starting the regression suite again in the background (now 16 settings, 1,120 checks per compiler, with the default using path search plus an explicit `path_search=False` setting). Meanwhile I'll extend the report:

**[6]** A clean worked example for the report. In D|P, the searched VRR plan:
- builds the three "diagonal" integrals [x²|x], [y²|y] and [z²|z] by VRR on B;
- builds the other 15 by HRR from [d|0] and [f|0];
- so it never needs the [x³|0], [y³|0] and [z³|0] base integrals.

The HRR plan uses the same idea: it contracts 13 base integrals plus those 3 diagonal values, saving 6 operations in the HRR step.

Now rewriting the report's algorithm section in detail (data structures, incremental cost, moves and undo, the search loop, selection, the ILP, the generator integration, the worked example), and updating everything the new default changes:

**[7]** One claim in the new text overstates: the sharing-aware choice did not "roughly double" the savings. For G|G at nprim = 1 it took them from 5.1% to 7.1%, and for G|F from 2.9–3.8% to 4.2–4.5%. Correcting that, then adding the new tables to the builder:
- overall speedup over the original, for the default and for the fastest round 4 option, over all 144 kernels (same-center kernels from the round 3 run);
- which option was fastest, and how often;
- per-kernel search, generation and compile cost.

**[8]** Now the appendix: adding this round's last two prompts and my replies to them. Looking up their timestamps in the session log:

**[9]** Appending them to the appendix source and building the report:

**[10]** The overall table is complete: 144 kernels, with the same-center kernels from the round 3 run. The path search (the default) was the fastest option in 334 (GCC) and 349 (clang) of the 432 different-center kernel/configuration cases. Using the fastest option instead of the default changes the overall geometric means by at most 0.01. Updating the `bench/README.md` round 4 section for the new default:

**[11]** The report text is in place. Waiting for the two regression runs on the new default before the final build and commit.

**[12]** With clang, all 1,120 regression checks pass under the new default (including the 70 with `path_search=False`), with no warnings. Waiting for GCC.

**[13]** With GCC, all 1,120 regression checks pass as well. Building the final report, copying it into the repo, and committing and pushing round 4:
