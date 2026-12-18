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
#   double) and <dname>/<KERNEL>.h (its declaration).
#
#   Kernel types and their names (A, B = MSA, MSB):
#
#       VRR_A_B             different center: the integrals (a b | 1/|r - G|) at every grid point G,
#                           by the vertical (Obara-Saika) recurrence for every primitive pair, summed
#                           over the primitive pairs.
#       VRR_A_B_SAMECENTER  the same for a shell pair on one center (A = B).
#       HRR_A_B             different center: base integrals [LA+LB|0] (and lower) summed over the
#                           primitive pairs, then the horizontal recurrence once per grid point.
#       HRR_A_B_SAMECENTER  the same for A = B. Only generated if both shells have L > 0.
#
#   The options below change how a kernel computes, never its interface:
#
#       VRR kernels:  integrals, v_scaled_boys, v_p, v_PGx, v_PGy, v_PGz,
#                     [different center: v_PAx, v_PAy, v_PAz, ABx, ABy, ABz,]
#                     [multishells: v_ratios,] nprim, gb_size
#       HRR kernels:  the same with base_integrals after integrals (not used: the kernels accumulate in an
#                     on-stack tile)
#
#   Options of generate_vrr / generate_hrr (keyword arguments; README.md has the full description):
#
#       method            'auto' | 'cse' | 'dag' | 'hgp' | 'shg': how the per-primitive part is built
#       hrr_method        (generate_hrr only) 'auto' | 'cse' | 'dag': the final HRR step
#       store_order       'auto' | 'end' | 'greedy': statement order in the grid loop
#       greedy_min_live   threshold of store_order='auto' (default 32)
#       tile_bytes        scratch tile size in bytes (default 16384)
#       shg_min_nprim     (generate_vrr only, same center) nprim below which the recurrence is used
#                         instead of 'shg' (default 2)
#
#   Compile-time macros of the generated code (override with -D..., no regeneration needed):
#
#       SNK_TILE_BYTES      tile budget in bytes (default: the generator's tile_bytes)
#       SNK_TILE_MAX        grid points per tile, upper bound (default 64)
#       SNK_TILE_MIN_NPRIM  VRR kernels: fewer primitives skip the tile (default 3)
#       SNK_TILE_MIN_BYTES  VRR kernels: untiled if the output buffer is no larger (default SNK_TILE_BYTES)
#       SNK_SHG_MIN_NPRIM   same-center VRR kernels: fewer primitives use the recurrence instead of 'shg'
#

import sys
import codegen

OUT = "SNK_EXAMPLES"

def default_examples(dname="SNK_CODEGEN"):
    # a (D|P) same center VRR kernel and a (G|F) different center HRR kernel
    codegen.generate_vrr(MSA="D", MSB="P", same_center=True, dname=dname, verbose=True)
    codegen.generate_hrr(MSA="G", MSB="F", same_center=False, dname=dname, verbose=False)

def vrr_diff(d):
    # Defaults: method='auto' builds the 'dag' and 'hgp' forms of the recurrence and the recursion plan
    # stored in paths/ (pathsearch.py), counts their operations per grid point and keeps the cheapest
    # (verbose=True prints the counts); store_order='auto'; tiled with a 16 KB scratch tile (used for
    # calls with >= 3 primitives whose output buffer is larger than the tile budget).
    codegen.generate_vrr("F", "D", same_center=False, dname=d + "/auto", verbose=True)
    # one formulation of the per-primitive recurrence ('cse' is slow to generate for high L), still
    # against the stored plan
    codegen.generate_vrr("F", "D", same_center=False, dname=d + "/hgp", verbose=True, method="hgp")
    codegen.generate_vrr("D", "P", same_center=False, dname=d + "/cse", verbose=True, method="cse")

def statement_order_and_tiles(d):
    # store_order: 'end' (all temporaries, then all stores), 'greedy' (register-pressure-aware),
    # 'auto' (greedy only above greedy_min_live live values, e.g. 16 for AVX2 / SSE); tile_bytes: the
    # scratch tile budget (also -DSNK_TILE_BYTES=... at compile time)
    codegen.generate_vrr("F", "D", same_center=False, dname=d + "/greedy", store_order="greedy")
    codegen.generate_vrr("D", "P", same_center=False, dname=d + "/live16", greedy_min_live=16)
    codegen.generate_vrr("F", "D", same_center=False, dname=d + "/tile32k", tile_bytes=32768)

def vrr_same(d):
    # Defaults: 'shg' (P - G is the same for every primitive when A = B: a few exponent-dependent scalars
    # per primitive, the angular part once per grid point; shg.py); the kernel also contains the
    # recurrence and uses it for fewer than SNK_SHG_MIN_NPRIM primitives (shg_min_nprim). Call it only
    # for pairs with A = B.
    codegen.generate_vrr("F", "D", same_center=True, dname=d + "/auto", verbose=True)
    codegen.generate_vrr("F", "D", same_center=True, dname=d + "/min4", shg_min_nprim=4)
    # the recurrence only
    codegen.generate_vrr("F", "D", same_center=True, dname=d + "/dag", verbose=True, method="dag")

def hrr(d):
    # Defaults: base integrals (or the stored plan's contracted values where cheaper) accumulated in an
    # on-stack tile, then the HRR step (the cheaper of 'cse' and 'dag'); same center: 'shg'.
    codegen.generate_hrr("F", "D", same_center=False, dname=d + "/auto", verbose=True)
    codegen.generate_hrr("F", "D", same_center=False, dname=d + "/hrr_dag", verbose=True, hrr_method="dag")
    codegen.generate_hrr("F", "D", same_center=True, dname=d + "/same", verbose=True)
    # no kernel for an s shell (nothing for the HRR to do): use generate_vrr
    codegen.generate_hrr("G", "S", same_center=False, dname=d + "/none", verbose=True)

def multishells(d):
    # A multishell groups shells that share their exponents (SP of Pople basis sets, SS of larger
    # cc-pVXZ sets). multishells.py lists the single shells and SP, SS; add others to MULTISHELLS (name
    # -> angular momenta, a repeated L allowed). The kernels compute every (LA, LB) block and take
    # v_ratios (contraction coefficient ratios of the other blocks to the last one) before nprim.
    codegen.MULTISHELLS["SPD"] = (0, 1, 2)
    codegen.generate_vrr("SP", "SP", same_center=False, dname=d, verbose=True)
    codegen.generate_vrr("SPD", "P", same_center=True, dname=d, verbose=True)
    codegen.generate_hrr("SPD", "SP", same_center=False, dname=d, verbose=True)
    codegen.generate_vrr("D", "SS", same_center=False, dname=d, verbose=True)

EXAMPLES = {f.__name__: f for f in (vrr_diff, statement_order_and_tiles, vrr_same, hrr, multishells)}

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
