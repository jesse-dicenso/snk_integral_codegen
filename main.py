#
#   Examples for the SNK integral code generator (codegen.py)
#
#   python main.py              the two default examples (same-center VRR D|P, different-center HRR G|F)
#                               into SNK_CODEGEN/
#   python main.py --list       list the examples below
#   python main.py --all        run every example, each into its own directory SNK_EXAMPLES/<example>/
#   python main.py NAME [NAME]  run only the named examples
#
#   Every generator call writes <dname>/<KERNEL>.C (the kernel, a template instantiated for float and
#   double) and <dname>/<KERNEL>.h (its declaration). Several examples generate the same kernel with
#   different options, which is why each example gets its own directory.
#
#   Kernel types and their names (A, B = MSA, MSB):
#
#       VRR_A_B             different center: the integrals (a b | 1/|r - G|) at every grid point G,
#                           by the vertical (Obara-Saika) recurrence for every primitive pair, summed
#                           over the primitive pairs.
#       VRR_A_B_SAMECENTER  the same for a shell pair on one center (A = B).
#       HRR_A_B             different center: base integrals [LA+LB|0] (and lower) summed over the
#                           primitive pairs, then the horizontal recurrence once per contracted pair.
#       HRR_A_B_SAMECENTER  the same for A = B. Only generated if both shells have L > 0 (for an
#                           s shell there is no HRR to do; use the VRR kernel).
#       PURE_A_B[_SAMECENTER]  (generate_pure, round 5) the same integrals over real solid harmonics
#                           (pure functions; Racah normalization, m = -l..l, p shells x, y, z):
#                           (2LA+1)(2LB+1) per block instead of the Cartesian set. VRR arguments; one
#                           kernel for every nprim (pure.py, README.md).
#
#   The options below change how a kernel computes, never its interface: for a given kernel type all
#   variants take the same arguments and write the same integrals in the same order.
#
#       VRR kernels:  integrals, v_scaled_boys, v_p, v_PGx, v_PGy, v_PGz,
#                     [different center: v_PAx, v_PAy, v_PAz, ABx, ABy, ABz,]
#                     [multishells: v_ratios,] nprim, gb_size
#       HRR kernels:  the same with base_integrals after integrals (a scratch buffer; tiled and
#                     same-center 'shg' kernels do not use it)
#
#   Options of generate_vrr / generate_hrr (keyword arguments; README.md has the full description):
#
#       method            'auto' | 'cse' | 'dag' | 'hgp' | 'shg': how the per-primitive part is built
#       hrr_method        (generate_hrr only) 'auto' | 'cse' | 'dag': the final HRR step
#       store_order       'auto' | 'end' | 'asap' | 'greedy': statement order in the grid loop
#       greedy_min_live   threshold of store_order='auto' (default 32)
#       tile_bytes        scratch tile size in bytes (default 16384), or None for no tiling
#       shg_min_nprim     (generate_vrr only, same center) nprim below which the recurrence is used
#                         instead of 'shg' (default 2)
#       path_search       (different center) also consider the searched recursion paths of
#                         pathsearch.py: 'auto' (default) the plans stored in paths/, True also
#                         search missing plans, False the round 3 paths
#       hrr_store_order   (generate_hrr only) order of the HRR step (default: store_order's rule
#                         with path search, the original order without)
#
#   Options of generate_pure (and store_order, greedy_min_live, tile_bytes (required), path_search):
#
#       method            (different center) 'auto' | 'hgp' | 'sep' | 'path', or a comma list: the
#                         per-primitive structure in the pair frame
#       frame             (different center) 'auto' | 'ops' | 'orig' | 'z' | 'zy': the pair frame
#
#   Compile-time macros of the generated code (override with -D..., no regeneration needed):
#
#       SNK_TILE_BYTES      tile budget in bytes (default: the generator's tile_bytes)
#       SNK_TILE_MAX        grid points per tile, upper bound (default 64)
#       SNK_TILE_MIN_NPRIM  VRR recurrence kernels: fewer primitives skip the tile (default 3)
#       SNK_TILE_MIN_BYTES  VRR recurrence kernels: untiled if the output buffer is no larger
#                           (default SNK_TILE_BYTES)
#       SNK_SHG_MIN_NPRIM   same-center VRR kernels: fewer primitives use the recurrence instead of
#                           'shg' (default: the generator's shg_min_nprim)
#

import sys
import codegen

OUT = "SNK_EXAMPLES"

########################################
#   The default examples (as before)   #
########################################

def default_examples(dname="SNK_CODEGEN"):
    # Generate a (D|P) same center VRR kernel. With the default options this is a method 'shg'
    # kernel (see below) that falls back to the recurrence for calls with a single primitive.
    codegen.generate_vrr(MSA="D", MSB="P", same_center=True, dname=dname, verbose=True)

    # Generate a (G|F) different center HRR kernel (base integrals by the recurrence DAG, accumulated
    # in an on-stack tile, then the HRR step).
    codegen.generate_hrr(MSA="G", MSB="F", same_center=False, dname=dname, verbose=False)

########################################
#   VRR kernels, different center      #
########################################

def vrr_diff_auto(d):
    # Defaults: method='auto' builds the 'dag' and 'hgp' forms of the recurrence and, with
    # path_search='auto', the stored searched path, counts their operations per grid point and keeps
    # the cheapest (verbose=True prints the counts);
    # store_order='auto'; tiled with a 16 KB scratch tile (used for calls with >= 3 primitives whose
    # output buffer is larger than the tile budget).
    codegen.generate_vrr("F", "D", same_center=False, dname=d, verbose=True)

def vrr_diff_methods(d):
    # Force one formulation of the per-primitive recurrence, e.g. to compare them:
    # 'dag' - one temporary per distinct recurrence intermediate (Obara-Saika on both shells)
    codegen.generate_vrr("F", "D", same_center=False, dname=d + "/dag", verbose=True, method="dag")
    # 'hgp' - Obara-Saika on center A only, then the horizontal recurrence A -> B inside the grid
    #         loop (Head-Gordon-Pople per primitive); usually the cheapest for large kernels
    codegen.generate_vrr("F", "D", same_center=False, dname=d + "/hgp", verbose=True, method="hgp")
    # 'cse' - every integral fully unrolled, then common-subexpression elimination (the original
    #         generator's approach). Many more operations, and slow to generate for high L, so a
    #         small kernel here.
    codegen.generate_vrr("D", "P", same_center=False, dname=d + "/cse", verbose=True, method="cse")
    # ('shg' is for same-center kernels only and raises ValueError here.)

def vrr_diff_store_order(d):
    # Statement order inside the grid loop (the arithmetic is the same):
    # 'end'    - all temporaries first, then all stores (the original order)
    # 'asap'   - each integral stored right after the last temporary it needs
    # 'greedy' - register-pressure-aware schedule (about half the live values of 'end')
    # 'auto'   - (default) 'greedy' only if 'end' keeps more than greedy_min_live values live
    for order in ("end", "asap", "greedy"):
        codegen.generate_vrr("F", "D", same_center=False, dname=f"{d}/{order}", store_order=order)

def vrr_diff_greedy_min_live(d):
    # store_order='auto' with a lower threshold, e.g. for a target with 16 vector registers (AVX2 /
    # SSE; the default 32 matches AVX-512, NEON and SVE and was measured on Zen 5). It only matters
    # for kernels whose 'end' order keeps between 16 and 32 values live, such as D|P (F|D is above
    # both thresholds and gets the greedy order either way).
    codegen.generate_vrr("D", "P", same_center=False, dname=d, store_order="auto", greedy_min_live=16)

def vrr_diff_tiling(d):
    # tile_bytes=None: no tile; every primitive accumulates straight into the output buffer (the
    # original loop structure).
    codegen.generate_vrr("F", "D", same_center=False, dname=d + "/untiled", tile_bytes=None)
    # A larger tile budget, e.g. for a CPU with a larger L1 data cache. The generated code reads it
    # from SNK_TILE_BYTES, so it can also be changed at compile time (-DSNK_TILE_BYTES=32768)
    # without regenerating; SNK_TILE_MIN_NPRIM, SNK_TILE_MIN_BYTES and SNK_TILE_MAX likewise.
    codegen.generate_vrr("F", "D", same_center=False, dname=d + "/tile32k", tile_bytes=32768)

def vrr_diff_path_search(d):
    # path_search (default 'auto'): the recursion path found by pathsearch.py competes with 'dag' and
    # 'hgp'. In the searched path every intermediate is built by whichever of VRR on A, VRR on B or
    # HRR (at any auxiliary index) makes the whole kernel cheapest; it is used only if it has fewer
    # operations. The plan comes from paths/VRR_<A>_<B>.json; path_search=True also searches a
    # missing plan, path_search=False gives the round 3 kernel.
    codegen.generate_vrr("G", "F", same_center=False, dname=d + "/default", verbose=True)
    codegen.generate_vrr("G", "F", same_center=False, dname=d + "/round3", verbose=True, path_search=False)

########################################
#   VRR kernels, same center (A = B)   #
########################################

def vrr_same_auto(d):
    # Defaults: method='auto' selects 'shg' for same-center kernels (when tiling is on). Because
    # P - G is the same for every primitive when A = B, each integral separates into a few
    # exponent-dependent scalars (accumulated over the primitives in the tile) and a polynomial in
    # P - G that is evaluated once per grid point after the primitive loop (shg.py,
    # bench/ROUND3_REPORT.md). The kernel also contains the recurrence and uses it for calls with
    # fewer than SNK_SHG_MIN_NPRIM (default 2) primitives, where it is faster for small kernels.
    # The kernel reads P - G from the first primitive only: call it only for pairs with A = B.
    codegen.generate_vrr("F", "D", same_center=True, dname=d, verbose=True)

def vrr_same_shg_min_nprim(d):
    # shg_min_nprim sets the default of SNK_SHG_MIN_NPRIM in the generated file (it can also be
    # overridden at compile time):
    # 1 - always 'shg', also for a single primitive (on Zen 5 faster on average for LA + LB >= 7,
    #     slower for smaller kernels)
    codegen.generate_vrr("F", "D", same_center=True, dname=d + "/always_shg", shg_min_nprim=1)
    # 4 - the recurrence for 1..3 primitives, 'shg' from 4 on
    codegen.generate_vrr("F", "D", same_center=True, dname=d + "/min4", shg_min_nprim=4)

def vrr_same_recurrence(d):
    # The same-center recurrence without 'shg' (the round 2 kernels):
    # an explicit recurrence method keeps tiling but does not use 'shg'
    # ('hgp' is the same as 'dag' for same-center kernels)
    codegen.generate_vrr("F", "D", same_center=True, dname=d + "/dag", verbose=True, method="dag")
    codegen.generate_vrr("F", "D", same_center=True, dname=d + "/cse", verbose=True, method="cse")
    # untiled: method='auto' then picks the cheaper of 'cse' and 'dag' ('shg' needs the tile, so
    # method='shg' with tile_bytes=None raises ValueError)
    codegen.generate_vrr("F", "D", same_center=True, dname=d + "/untiled", verbose=True, tile_bytes=None)

def vrr_same_explicit_shg(d):
    # method='shg' explicitly (the same as 'auto' for a same-center kernel), here with the greedy
    # statement order for both the per-primitive part and the once-per-grid-point part.
    codegen.generate_vrr("G", "G", same_center=True, dname=d, verbose=True, method="shg", store_order="greedy")

########################################
#   HRR kernels, different center      #
########################################

def hrr_diff_auto(d):
    # Defaults: the contracted values (round 3: the base integrals [LA+LB|0] .. [LA|0] by the
    # recurrence DAG; with the default path_search='auto' the stored searched plan when it is
    # cheaper) accumulated over the primitives in an on-stack tile, then the HRR step (the cheapest of
    # 'cse', 'dag' and the plan's, ordered by store_order) once per tile; base_integrals is not used.
    codegen.generate_hrr("F", "D", same_center=False, dname=d, verbose=True)

def hrr_diff_methods(d):
    # method: the base integrals ('dag' or 'cse'; 'hgp' is the same as 'dag' for base integrals)
    codegen.generate_hrr("F", "D", same_center=False, dname=d + "/base_cse", verbose=True, method="cse")
    # hrr_method: the HRR step, fully unrolled + CSE ('cse', the original) or one temporary per HRR
    # intermediate ('dag')
    codegen.generate_hrr("F", "D", same_center=False, dname=d + "/hrr_cse", verbose=True, hrr_method="cse")
    codegen.generate_hrr("F", "D", same_center=False, dname=d + "/hrr_dag", verbose=True, hrr_method="dag")

def hrr_diff_store_order_and_tiling(d):
    # store_order / greedy_min_live apply to the base integrals; the HRR step keeps the original
    # statement order unless hrr_store_order is given (with path_search=True it follows store_order).
    codegen.generate_hrr("F", "D", same_center=False, dname=d + "/greedy", store_order="greedy")
    codegen.generate_hrr("F", "D", same_center=False, dname=d + "/step_greedy", hrr_store_order="greedy")
    # Untiled: the base integrals are accumulated in the base_integrals buffer, then one HRR pass
    # over the whole grid batch (the original structure).
    codegen.generate_hrr("F", "D", same_center=False, dname=d + "/untiled", tile_bytes=None)

def hrr_diff_skipped(d):
    # No kernel for an s shell: with LA = 0 or LB = 0 there is nothing for the HRR to do, the
    # generator prints a note (verbose) and writes nothing; use generate_vrr for these pairs.
    codegen.generate_hrr("G", "S", same_center=False, dname=d, verbose=True)

def hrr_diff_path_search(d):
    # path_search=True: the searched plan chooses which intermediates are contracted (mostly the
    # base integrals [e|0]) and how each intermediate is built, per primitive and in the HRR step
    # after the contraction; it is used only if it is cheaper than the round 3 kernel at nprim = 2, 4,
    # 10 and 30. The plan comes from paths/HRR_<A>_<B>.json (default path_search='auto'). Untiled
    # kernels keep at most as many contracted values as the host's base_integrals buffer holds. With
    # path search the HRR step is ordered like the other bodies (hrr_store_order).
    codegen.generate_hrr("G", "F", same_center=False, dname=d + "/default", verbose=True)
    codegen.generate_hrr("G", "F", same_center=False, dname=d + "/round3", verbose=True, path_search=False)

########################################
#   HRR kernels, same center (A = B)   #
########################################

def hrr_same_auto(d):
    # Defaults: method='auto' selects 'shg' (as for VRR, but used for every nprim: on Zen 5 it was
    # faster on average than the recurrence for HRR kernels also with a single primitive). There is no HRR step and
    # base_integrals is not used; the outputs are the same Cartesian integrals. hrr_method does not
    # apply. Reads P - G from the first primitive only: call it only for pairs with A = B.
    codegen.generate_hrr("F", "D", same_center=True, dname=d, verbose=True)

def hrr_same_recurrence(d):
    # Base integrals + HRR step instead of 'shg' (the round 2 kernels): give an explicit recurrence
    # method (tiled), or switch tiling off (untiled; method 'auto' then picks 'cse' or 'dag').
    # hrr_method applies to these.
    codegen.generate_hrr("F", "D", same_center=True, dname=d + "/dag", verbose=True, method="dag", hrr_method="dag")
    codegen.generate_hrr("F", "D", same_center=True, dname=d + "/untiled", verbose=True, tile_bytes=None)

########################################
#   Multishells (e.g. SP, SPD)         #
########################################

def multishells(d):
    # A multishell groups shells that share their exponents (e.g. the SP shells of Pople basis
    # sets, the SS shells of larger cc-pVXZ sets: two S functions with different coefficients).
    # multishells.py lists the single shells and SP, SS; add others to MULTISHELLS (name ->
    # angular momenta, a repeated L allowed) before generating. The kernels compute every (LA, LB)
    # block of the pair and take one extra argument, v_ratios (ratios of the contraction coefficients
    # of the other blocks to the last one, per primitive pair), before nprim. Every option above applies.
    codegen.MULTISHELLS["SPD"] = (0, 1, 2)
    codegen.generate_vrr("SP", "SP", same_center=False, dname=d, verbose=True)
    codegen.generate_vrr("SPD", "P", same_center=True, dname=d, verbose=True)     # 'shg'
    codegen.generate_hrr("SPD", "SP", same_center=False, dname=d, verbose=True)
    codegen.generate_hrr("SPD", "SPD", same_center=True, dname=d, verbose=True)   # 'shg'
    codegen.generate_vrr("D", "SS", same_center=False, dname=d, verbose=True)
    codegen.generate_vrr("G", "SS", same_center=True, dname=d, verbose=True)      # 'shg'

########################################
#   Pure kernels (round 5)             #
########################################

def pure_diff(d):
    # Integrals over real solid harmonics directly (generate_pure): (2LA+1)(2LB+1) outputs (G|G: 81
    # instead of 225), same arguments as the VRR kernel, one kernel for every nprim. Per pair the
    # generator tries every frame and per-primitive structure (pure.py) and keeps the one with the
    # fewest operations: for one primitive (fused body) and for the contracted case (tiled body,
    # chosen at nprim = 2, 4, 10, 30). The kernels assume P - A parallel to AB (true for any
    # physical pair).
    codegen.generate_pure("G", "G", same_center=False, dname=d, verbose=True)
    codegen.generate_pure("D", "P", same_center=False, dname=d, verbose=True)

def pure_diff_options(d):
    # method / frame fix the structure: 'sep' (transverse separation, frame 'zy': per primitive only
    # a 1-D recurrence along AB), 'hgp' (Obara-Saika on A + HRR in the frame, the round 5
    # prototype), 'path' (the stored round 4 VRR plan in the frame); frames 'orig' (no rotation),
    # 'z' (AB in the xz plane), 'zy' (AB along z).
    codegen.generate_pure("F", "D", same_center=False, dname=d + "/sep", verbose=True, method="sep")
    codegen.generate_pure("F", "D", same_center=False, dname=d + "/hgp_zy", verbose=True, method="hgp", frame="zy")
    codegen.generate_pure("F", "D", same_center=False, dname=d + "/orig", verbose=True, frame="orig")

def pure_same(d):
    # Same center: round 3's 'shg' accumulators per primitive, and per grid point the Gaunt form
    # (la ma|lb mb) = sum_LM G S_LM(P - G) rho_L.
    codegen.generate_pure("G", "G", same_center=True, dname=d, verbose=True)
    codegen.MULTISHELLS["SPD"] = (0, 1, 2)
    codegen.generate_pure("SPD", "SPD", same_center=True, dname=d, verbose=True)

EXAMPLES = {f.__name__: f for f in (
    vrr_diff_auto, vrr_diff_methods, vrr_diff_store_order, vrr_diff_greedy_min_live, vrr_diff_tiling, vrr_diff_path_search,
    vrr_same_auto, vrr_same_shg_min_nprim, vrr_same_recurrence, vrr_same_explicit_shg,
    hrr_diff_auto, hrr_diff_methods, hrr_diff_store_order_and_tiling, hrr_diff_skipped, hrr_diff_path_search,
    hrr_same_auto, hrr_same_recurrence,
    multishells, pure_diff, pure_diff_options, pure_same)}

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        default_examples()
    elif args == ["--list"]:
        for name, f in EXAMPLES.items():
            print(name)
    else:
        names = list(EXAMPLES) if args == ["--all"] else args
        for name in names:
            if name not in EXAMPLES:
                sys.exit(f"main.py: unknown example '{name}' (python main.py --list)")
            print(f"=== {name} -> {OUT}/{name}")
            EXAMPLES[name](f"{OUT}/{name}")
