#
#   C++ dispatch code for the generated kernels (EXPERIMENTAL, see bench/README.md, "Kernel dispatch")
#
#   python switch_gen.py -o switch_case.C [--gb 192]
#       the kernel-id function snk_kernel_id() with the selection rules for batches of --gb points, then the
#       switch body (VRR, HRR and PURE cases)
#
#   Kernel id (uint32_t), from bit 0:
#     bits  0-1   multishell flags: bit 0 = shell B is a multishell (SP, SS), bit 1 = shell A
#     bit   2     1 = HRR kernel, 0 = VRR kernel
#     bit   3     1 = PURE kernel (pure integrals, (2LA+1)(2LB+1) per block; the VRR/HRR bit is ignored)
#     bit   4     1 = same center, 0 = different centers
#     bits  5-17  L mask of shell B: bit L set for every L in the (multi)shell (S = 1, P = 10, SP = 11, ...;
#                 SS is the S mask with its multishell flag)
#     bits 18-30  L mask of shell A
#   LA >= LB (the highest L of each multishell). The switch has one case per (pair, center, kernel) for
#   different centers with LA + LB <= --lmax-diff and the same center with LA + LB <= --lmax-same; a pair
#   without an HRR kernel (LB = 0) takes the VRR kernel for both values of the HRR bit, and a PURE case takes
#   both values too. S|S-type pairs (S|S, S|SS, SS|S, SS|SS: contract_SS) have a label for every value of the
#   flag bits and the general kernel is the default; their calls are left to the host (placeholder comments). snk_kernel_id() returns UINT32_MAX for shells and pairs without a case.
#
#   The HRR cases size the base buffer with resize(): the kernels overwrite it (assign on the first
#   primitive), and with the default tiling they keep the base integrals on the stack and do not use it.
#

import argparse
import sys

LETTERS = "SPDFGHIJKLMNO"
MULTI = {"SS": (0, 0), "SP": (0, 1)}
BITS = {"ms_B": 0, "ms_A": 1, "hrr": 2, "pure": 3, "same": 4, "mask_B": 5, "mask_A": 18}
NBITS = 31

def shells(name):
    return MULTI.get(name) or (LETTERS.index(name),)

def lmax(name):
    return max(shells(name))

def mask(name):
    m = 0
    for L in shells(name):
        m |= 1 << L
    return m

def kernel_id(A, B, same, hrr, pure, bits=BITS):
    return ((A in MULTI) << bits["ms_A"] | (B in MULTI) << bits["ms_B"] | int(hrr) << bits["hrr"]
            | (int(pure) << bits["pure"] if "pure" in bits else 0) | int(same) << bits["same"]
            | mask(B) << bits["mask_B"] | mask(A) << bits["mask_A"])

def n_hrr_base(A, B, same):
    """HRR base integrals ([LA+LB|0] blocks; different centers: L = max(LA, LB) .. LA + LB) per grid point"""
    n = 0
    for x in shells(A):
        for y in shells(B):
            n += sum((L+1)*(L+2)//2 for L in ([x+y] if same else range(max(x, y), x+y+1)))
    return n

def shell_order():
    """S, SS, P, SP, D, F, ... (the order of switch_case.C)"""
    out = []
    for L, c in enumerate(LETTERS):
        out += [c] + (["SS"] if L == 0 else ["SP"] if L == 1 else [])
    return out

def pairs(lmax_diff, lmax_same):
    """[(A, B, centers)] in the order of switch_case.C: the pairs with both centers first, then the
    same-center-only ones; S|S-type pairs (LA + LB = 0) are not included"""
    sh = shell_order()
    both, same_only = [], []
    for A in sh:
        for B in sh:
            la, lb = lmax(A), lmax(B)
            if lb > la or la + lb == 0:
                continue
            if la + lb <= lmax_diff:
                both.append((A, B, (False, True)))
            elif la + lb <= lmax_same:
                same_only.append((A, B, (True,)))
    return both + same_only

def has_hrr(A, B):
    return lmax(A) > 0 and lmax(B) > 0

def call(prefix, kind, A, B, same, nbase=None):
    args = ["integrals"] + (["m_base_integrals.data()"] if kind == "HRR" else []) + ["boys", "zeta", "PGx", "PGy", "PGz"]
    if not same:
        args += ["PAx", "PAy", "PAz", "ABx", "ABy", "ABz"]
    if A in MULTI or B in MULTI:
        args.append("lcrs")
    args += ["nprim", "gb_size"]
    name = f"{prefix}{kind}_{A}_{B}" + ("_SAMECENTER" if same else "")
    lines = []
    if kind == "HRR":
        lines.append(f"m_base_integrals.resize({nbase}*gb_size);")
    lines.append(f"{name}<T>({', '.join(args)});")
    return lines

def switch_cases(lmax_diff=8, lmax_same=12, pure=True, prefix="OS_", bits=BITS, nbits=NBITS):
    """[(label ids, comment per label, body lines)] of every case group, and the switch text"""
    groups = []
    lit = lambda v: "0b" + format(v, f"0{nbits}b")
    # S|S, S|SS, SS|S, SS|SS: every value of the flag bits (one kernel for all, not generated)
    text = ["switch (KERNEL_ID) {", "    // S-S"]
    for same in (False, True):
        where = "same centers" if same else "different centers"
        for p in ((False, True) if pure else (False,)):
            for h in (False, True):
                for A in ("S", "SS"):
                    for B in ("S", "SS"):
                        kind = "PURE (VRR/HRR bit ignored)" if p else "HRR" if h else "VRR"
                        text.append(f"    case {lit(kernel_id(A, B, same, h, p, bits))} : // {A}-{B}, {where}, {kind}")
    text += ["        // contract_SS (not generated): insert the call here", "        break;", ""]
    for A, B, centers in pairs(lmax_diff, lmax_same):
        text.append(f"    // {A}-{B}")
        for same in centers:
            where = "same centers" if same else "different centers"
            kinds = [("VRR", [False] if has_hrr(A, B) else [False, True])]
            if has_hrr(A, B):
                kinds.append(("HRR", [True]))
            if pure:
                kinds.append(("PURE", [False, True]))
            for kind, hrr_bits in kinds:
                ids = [kernel_id(A, B, same, h, kind == "PURE", bits) for h in hrr_bits]
                comments = [f"{where}, {kind}" + (" (VRR/HRR bit ignored)" if len(hrr_bits) > 1 else "") for _ in ids]
                body = call(prefix, "VRR" if kind == "VRR" else kind, A, B, same, n_hrr_base(A, B, same))
                groups.append((ids, (kind, A, B, same), body))
                for i, c in zip(ids, comments):
                    text.append(f"    case {lit(i)} : // {c}")
                text += [f"        {l}" for l in body] + ["        break;"]
        text.append("")
    text += ["    default:", "        // general kernel (not generated): insert the call here", "        break;",
             "} // switch KERNEL_ID", ""]
    return groups, "\n".join(text)

#####################################
#                                   #
#   Kernel-id function              #
#                                   #
#####################################

ID_FUNCTION = r"""// Kernel id for the switch below, with the kernel choice of the grid suite (bench/README.md, "Rules";
// C16 alkane grid, Threadripper 9960X, GCC 15.2, batches of @GB@ points).
//   vla, vlb      : the L of every function of shell A / B (e.g. D = {2}, SP = {0, 1}, SS = {0, 0})
//   LAmax, LBmax  : the largest L in vla / vlb (LAmax >= LBmax, as in production)
//   nprim         : number of primitive pairs of the call (3 to 9 take the choice measured for 10 and 30)
//   same_center   : A and B on the same atom
//   both_pure     : both shells are pure (spherical); only then can the PURE kernel be chosen
// Returns UINT32_MAX (no case: the switch goes to default, the general Cartesian kernel) for shells or
// pairs the switch does not have. Otherwise bit 3 says whether the integrals are pure (contract them with
// the pure F into the pure G); test id != UINT32_MAX first.
uint32_t snk_kernel_id(const std::vector<unsigned>& vla, const std::vector<unsigned>& vlb,
                       unsigned LAmax, unsigned LBmax, size_t nprim, bool same_center, bool both_pure)
{
    const unsigned L = LAmax + LBmax;
    if (vla.empty() || vlb.empty() || vla.size() > 2 || vlb.size() > 2) return UINT32_MAX;   // multishells: SP and SS only
    if (L > @LMAXS@ || (L > @LMAXD@ && !same_center)) return UINT32_MAX;
    if (LAmax < LBmax) return UINT32_MAX;                                   // the switch has LA >= LB
    if (vla.size() == 2 && !(LAmax <= 1 && (vla[0] == 0 || vla[1] == 0))) return UINT32_MAX;
    if (vlb.size() == 2 && !(LBmax <= 1 && (vlb[0] == 0 || vlb[1] == 0))) return UINT32_MAX;

    uint32_t bits = 0;
    if (vlb.size() == 2) bits |= 1u << 0;                                   // B is a multishell
    if (vla.size() == 2) bits |= 1u << 1;                                   // A is a multishell
    if (same_center) bits |= 1u << 4;
    for (unsigned l : vlb) bits |= 1u << (5 + l);                           // L mask of B
    for (unsigned l : vla) bits |= 1u << (18 + l);                          // L mask of A
    if (L == 0) return bits;                                                // S|S types: contract_SS

    // kernel choice: VRR unless set below
    const bool ss = vlb.size() == 2 && LBmax == 0;                          // X|SS
    const bool one = vlb.size() == 1;                                       // B a single shell (I|P, not I|SP)
    auto is = [&](unsigned a, unsigned b) { return one && LAmax == a && LBmax == b; };
    bool pure = false, hrr = false;
    if (both_pure && ss) {                                                  // X|SS
        if (!same_center) pure = nprim >= 3;
        else if (nprim == 1) pure = LAmax >= @SS_SAME_1@;
        else pure = LAmax >= 2;
    } else if (!same_center) {
        if (both_pure && nprim >= 3) pure = true;
        else if (both_pure && nprim == 2 && ((LBmax == 0 && LAmax >= 4) || is(6, 1) || is(6, 2) || is(4, 4) || is(5, 2))) pure = true;
        else if (nprim == 1) hrr = LBmax >= 3 || is(4, 2);
        else if (nprim == 2) hrr = LBmax >= 2 && LAmax >= 3;
        else hrr = LAmax >= 2 && LBmax >= 1;
    } else if (both_pure) {
        if (nprim == 1) pure = @SAME_PURE_1@;
        else pure = @SAME_PURE_N@;
    } else {
        hrr = nprim == 1 && LBmax >= 1 && @SAME_CART_1@;
    }
    if (pure) bits |= 1u << 3;                                              // PURE kernel
    else if (hrr && LBmax > 0) bits |= 1u << 2;                             // HRR kernel
    return bits;
}
"""

def id_function(gb=192, lmax_diff=8, lmax_same=12):
    """C++ text of snk_kernel_id() with the rules of bench/README.md for batches of gb points"""
    p64 = gb in (128, 192)      # sizes with the footnote rules (1), (2) and (4)
    sub = {"@GB@": str(gb), "@LMAXD@": str(lmax_diff), "@LMAXS@": str(lmax_same),
           "@SS_SAME_1@": "3" if p64 else "5",
           "@SAME_PURE_1@": "!(is(3, 2) || is(4, 2) || is(4, 3))" if p64 else
                            "(L >= 8 && !is(5, 3)) || (LBmax <= 1 && LAmax >= 5)",
           "@SAME_PURE_N@": "!is(3, 2)" if gb == 128 else
                            "!(is(3, 2) || is(4, 2) || is(4, 3) || is(5, 2) || is(5, 3) || is(6, 2))",
           "@SAME_CART_1@": "L >= 8" if p64 else "L >= 10 && !(vlb.size() == 2 && LBmax == 1)"}
    s = ID_FUNCTION
    for k, v in sub.items():
        s = s.replace(k, v)
    return s

def main():
    ap = argparse.ArgumentParser(description="kernel-id function and switch body for the generated kernels (see the top of this file)")
    ap.add_argument("-o", "--output", default=None, help="output file (default: stdout)")
    ap.add_argument("--gb", type=int, default=192, help="grid batch size the kernel choice is for (112, 128, 144, 160, 176, 192)")
    ap.add_argument("--lmax-diff", type=int, default=8)
    ap.add_argument("--lmax-same", type=int, default=12)
    ap.add_argument("--no-pure", action="store_true", help="no PURE cases")
    ap.add_argument("--prefix", default="OS_", help="prefix of the kernel names (default OS_, e.g. OS_VRR_D_P)")
    args = ap.parse_args()
    _, text = switch_cases(args.lmax_diff, args.lmax_same, not args.no_pure, args.prefix)
    text = id_function(args.gb, args.lmax_diff, args.lmax_same) + "\n" + text
    if args.output:
        with open(args.output, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)

if __name__ == "__main__":
    main()
