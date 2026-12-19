#
#   C++ dispatch code for the generated kernels (EXPERIMENTAL, see bench/README.md, "Kernel dispatch")
#
#   python switch_gen.py -o switch_case.C
#       the kernel-id function get_kernel_id_opt() with the kernel selection rules, get_kernel_id_specific() for a kernel
#       chosen by the caller (enum class KERNEL), then the switch body for the ids of both
#
#   Kernel id (uint32_t), from bit 0:
#     bits  0-1   multishell flags: bit 0 = shell B is a multishell (SP, SS), bit 1 = shell A
#     bit   2     1 = HRR kernel, 0 = VRR kernel
#     bit   3     1 = frame rotation (FR_*, different centers only), 0 = the Obara-Saika kernels
#     bit   4     1 = same center, 0 = different centers
#     bits  5-17  L mask of shell B: bit L set for every L in the (multi)shell (S = 1, P = 10, SP = 11, ...;
#                 SS is the S mask with its multishell flag)
#     bits 18-30  L mask of shell A
#   LA >= LB (the highest L of each multishell). The switch has one case per (pair, center, kernel) for
#   different centers with LA + LB <= --lmax-diff and the same center with LA + LB <= --lmax-same: VRR, HRR and
#   FR (for both values of the HRR bit) for different centers, VRR and HRR for the same center; a pair without
#   an OS HRR kernel (LB = 0) takes the VRR kernel for both values of the HRR bit. S|S-type pairs (S|S, S|SS, SS|S,
#   SS|SS: contract_SS) have a label for every value of the flag bits and the general kernel is the default; their
#   calls are left to the host (placeholder comments). get_kernel_id_opt() returns UINT32_MAX for shells and pairs
#   without a case.
#
#   The OS HRR cases size the base buffer with resize() (the kernels keep their base integrals on the stack and
#   do not use it); the FR kernels take the argument too but never use it.
#

import argparse
import sys

LETTERS = "SPDFGHIJKLMNO"
MULTI = {"SS": (0, 0), "SP": (0, 1)}
BITS = {"ms_B": 0, "ms_A": 1, "hrr": 2, "fr": 3, "same": 4, "mask_B": 5, "mask_A": 18}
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

def kernel_id(A, B, same, hrr, fr):
    return ((A in MULTI) << BITS["ms_A"] | (B in MULTI) << BITS["ms_B"] | hrr << BITS["hrr"] | fr << BITS["fr"]
            | same << BITS["same"] | mask(B) << BITS["mask_B"] | mask(A) << BITS["mask_A"])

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

def kernel_name(kind, A, B, same):
    """VRR_A_B, HRR_A_B (+ _SAMECENTER), FR_A_B (different centers)"""
    return f"{kind}_{A}_{B}" + ("_SAMECENTER" if same else "")

def call(kind, A, B, same):
    """the lines of a case; HRR and FR kernels have the HRR argument list"""
    args = ["integrals"] + (["m_base_integrals.data()"] if kind != "VRR" else []) + ["boys", "zeta", "PGx", "PGy", "PGz"]
    if not same:
        args += ["PAx", "PAy", "PAz", "ABx", "ABy", "ABz"]
    if A in MULTI or B in MULTI:
        args.append("lcrs")
    args += ["nprim", "gb_size"]
    line = f"{kernel_name(kind, A, B, same)}<T>({', '.join(args)});" + ("   // base_integrals not used" if kind == "FR" else "")
    return ([f"m_base_integrals.resize({n_hrr_base(A, B, same)}*gb_size);"] if kind == "HRR" else []) + [line]

def switch_cases(lmax_diff=8, lmax_same=12):
    """[(label ids, (kind, A, B, same), body lines)] of every case group, and the switch text"""
    groups = []
    lit = lambda v: "0b" + format(v, f"0{NBITS}b")
    # S|S, S|SS, SS|S, SS|SS: every value of the flag bits (one kernel for all, not generated)
    text = ["switch (KERNEL_ID) {", "    // S-S"]
    for same in (False, True):
        where = "same centers" if same else "different centers"
        for fr in ((False,) if same else (False, True)):
            for h in (False, True):
                for A in ("S", "SS"):
                    for B in ("S", "SS"):
                        kind = "FR" if fr else "HRR" if h else "VRR"
                        text.append(f"    case {lit(kernel_id(A, B, same, h, fr))} : // {A}-{B}, {where}, {kind}")
    text += ["        // contract_SS (not generated): insert the call here", "        break;", ""]
    for A, B, centers in pairs(lmax_diff, lmax_same):
        text.append(f"    // {A}-{B}")
        for same in centers:
            where = "same centers" if same else "different centers"
            kinds = [("VRR", False, [False] if has_hrr(A, B) else [False, True])]
            if has_hrr(A, B):
                kinds.append(("HRR", False, [True]))
            if not same:        # the FR bit selects the FR kernel for both values of the HRR bit
                kinds.append(("FR", True, [False, True]))
            for kind, fr, hrr_bits in kinds:
                ids = [kernel_id(A, B, same, h, fr) for h in hrr_bits]
                body = call(kind, A, B, same)
                groups.append((ids, (kind, A, B, same), body))
                text += [f"    case {lit(i)} : // {where}, {kind}" + (" (VRR/HRR bit ignored)" if len(ids) > 1 else "") for i in ids]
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

ID_FUNCTION = r"""// Kernel id for the switch below, with the kernel choice of the grid suite (bench/SIMPLIFICATION_REPORT.md, section 7;
// C16 alkane grid, Threadripper 9960X, GCC 15.2, batches of 128 and 192 points: kernels within about 10% of each other
// count as equal, cases with nprim > 1 for two shells with L >= 2 as rare).
//   vla, vlb      : the L of every function of shell A / B (e.g. D = {2}, SP = {0, 1}, SS = {0, 0})
//   LAmax, LBmax  : the largest L in vla / vlb (LAmax >= LBmax, as in production)
//   nprim         : number of primitive pairs of the call
//   same_center   : A and B on the same atom
// Returns UINT32_MAX (no case: the switch goes to default, the general kernel) for shells or pairs the switch
// does not have. Bit 3: the frame-rotation (FR) kernel, different centers only.
uint32_t get_kernel_id_opt(const std::vector<unsigned>& vla, const std::vector<unsigned>& vlb,
                           unsigned LAmax, unsigned LBmax, size_t nprim, bool same_center)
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
    bool fr = false, hrr = false;
    if (!same_center) {
        // FR (frame rotation) from nprim_fr primitives on; below: VRR (HRR for LB >= 2 at nprim >= 2)
        const size_t nprim_fr = (vlb.size() == 1 && LBmax == 0) ? 3         // X|S
                              : LBmax <= 1 ? 4                              // X|P, X|SP, X|SS
                              : 10;                                         // LB >= 2 (rare with nprim > 1)
        if (nprim >= nprim_fr) fr = hrr = true;
        else hrr = nprim >= 2 && LBmax >= 2;
    } else {
        // VRR at one primitive, HRR from two primitives on (X|S, X|SS: VRR)
        hrr = nprim >= 2;
    }
    if (fr) bits |= 1u << 3;                                                // FR kernel
    if (hrr && (fr || LBmax > 0)) bits |= 1u << 2;                          // HRR kernel (and FR)
    return bits;
}
"""

SELECT_FUNCTION = r"""// Kernel id of a given kernel for the switch below (no selection rules: for timing a specific kernel).
//   vla, vlb      : the L of every function of shell A / B, as in get_kernel_id_opt() (max(vla) >= max(vlb))
//   same_center   : A and B on the same atom
//   kernel        : the kernel to run; FR = frame rotation
// Returns UINT32_MAX for GENERAL (the switch goes to default, the general kernel) and 0 if the switch has no such
// kernel: HRR for X|S and X|SS, FR for the same center, shells or pairs outside the switch. 0 is not a label either,
// so the switch would run the general kernel for it: check for 0 before the switch. S|S types: VRR only (contract_SS).
enum class KERNEL { VRR, HRR, FR, GENERAL };

uint32_t get_kernel_id_specific(const std::vector<unsigned>& vla, const std::vector<unsigned>& vlb,
                                bool same_center, KERNEL kernel)
{
    if (kernel == KERNEL::GENERAL) return UINT32_MAX;
    if (vla.empty() || vlb.empty() || vla.size() > 2 || vlb.size() > 2) return 0;           // multishells: SP and SS only
    unsigned LAmax = 0, LBmax = 0;
    for (unsigned l : vla) if (l > LAmax) LAmax = l;
    for (unsigned l : vlb) if (l > LBmax) LBmax = l;
    if (LAmax > @LMAXS@ || LAmax < LBmax) return 0;                                         // the switch has LA >= LB
    const unsigned L = LAmax + LBmax;
    if (L > @LMAXS@ || (L > @LMAXD@ && !same_center)) return 0;
    if (vla.size() == 2 && !(LAmax <= 1 && (vla[0] == 0 || vla[1] == 0))) return 0;
    if (vlb.size() == 2 && !(LBmax <= 1 && (vlb[0] == 0 || vlb[1] == 0))) return 0;
    if (kernel == KERNEL::HRR && LBmax == 0) return 0;                      // X|S, X|SS: nothing to transfer to B
    if (kernel == KERNEL::FR && (same_center || L == 0)) return 0;          // A = B has no axis; S|S: contract_SS

    uint32_t bits = 0;
    if (vlb.size() == 2) bits |= 1u << 0;                                   // B is a multishell
    if (vla.size() == 2) bits |= 1u << 1;                                   // A is a multishell
    if (kernel != KERNEL::VRR) bits |= 1u << 2;                             // HRR and FR
    if (kernel == KERNEL::FR) bits |= 1u << 3;                              // FR
    if (same_center) bits |= 1u << 4;
    for (unsigned l : vlb) bits |= 1u << (5 + l);                           // L mask of B
    for (unsigned l : vla) bits |= 1u << (18 + l);                          // L mask of A
    return bits;
}
"""

def id_function(lmax_diff=8, lmax_same=12):
    """C++ text of get_kernel_id_opt() with the rules of bench/SIMPLIFICATION_REPORT.md, section 7 (for every batch size)"""
    return ID_FUNCTION.replace("@LMAXD@", str(lmax_diff)).replace("@LMAXS@", str(lmax_same))

def select_function(lmax_diff=8, lmax_same=12):
    """C++ text of enum class KERNEL and get_kernel_id_specific(): the id of the kernel the caller names"""
    return SELECT_FUNCTION.replace("@LMAXD@", str(lmax_diff)).replace("@LMAXS@", str(lmax_same))

def main():
    ap = argparse.ArgumentParser(description="kernel-id functions and switch body for the generated kernels (see the top of this file)")
    ap.add_argument("-o", "--output", default=None, help="output file (default: stdout)")
    ap.add_argument("--lmax-diff", type=int, default=8)
    ap.add_argument("--lmax-same", type=int, default=12)
    args = ap.parse_args()
    _, text = switch_cases(args.lmax_diff, args.lmax_same)
    text = "\n".join([id_function(args.lmax_diff, args.lmax_same), select_function(args.lmax_diff, args.lmax_same), text])
    if args.output:
        with open(args.output, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)

if __name__ == "__main__":
    main()
