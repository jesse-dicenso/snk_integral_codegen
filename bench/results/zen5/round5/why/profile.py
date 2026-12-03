"""Static profile of the hot bodies (double, GCC): python profile.py DIFF_WORK (a sweep.py work
directory of a different-center PURE run with --cart-variants ng); prints a Markdown table."""
import glob, re, subprocess, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loops import loops
BD = glob.glob(os.path.join(sys.argv[1], "build", "g++-*"))[0] + "/"
# (label, object, function-name regex): the hot body of each kernel, double
rows = []
for p in ("D_P", "F_D", "G_G", "K_S"):
    for label, obj, pat in [(f"{p} PURE one primitive", f"{BD}pure__PURE_{p}.o", r"PURE_[A-Z]+_[A-Z]+_one<double, \d+>|void pure::PURE_[A-Z]+_[A-Z]+<double>\("),
                            (f"{p} VRR (untiled)", f"{BD}ng__VRR_{p}.o", r"VRR_[A-Z]+_[A-Z]+_prim<double, true, 0, 0>|void ng::VRR_[A-Z]+_[A-Z]+<double>\("),
                            (f"{p} PURE per primitive", f"{BD}pure__PURE_{p}.o", r"PURE_[A-Z]+_[A-Z]+_prim<double, true>"),
                            (f"{p} PURE finish", f"{BD}pure__PURE_{p}.o", r"PURE_\w+_fin<double, \d+>"),
                            (f"{p} HRR per primitive", f"{BD}ng__HRR_{p}.o", r"HRR_\w+_prim<double, true"),
                            (f"{p} HRR step", f"{BD}ng__HRR_{p}.o", r"HRR_\w+_hrr<double")]:
        try:
            ls = [r for r in loops(obj) if re.search(pat, r[0])]
        except subprocess.CalledProcessError:     # object not built (e.g. no HRR kernel for K|S)
            continue
        if not ls:
            continue
        f, size, c = max(ls, key=lambda r: r[2]["zmm"])
        rows.append((label, c))
print("| body (double, GCC) | vector instructions | FMA | mul | add/sub | loads | stores | spill loads | spill stores | broadcast scalars from the stack |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for label, c in rows:
    print(f"| {label} | {c['zmm']} | {c['fma']} | {c['mul']} | {c['add']} | {c['ld']} | {c['st']} | {c['spill_ld']} | {c['spill_st']} | {c['stack_bcast']} |")
