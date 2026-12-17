#
#   Check the new generator's kernels against the original generator's (EXPERIMENTAL, see bench/README.md)
#
#   python bench/regress.py --cxx g++
#
#   86 cases (43 kernels x float/double) x 16 generator settings: VRR/HRR, same/different center,
#   S..G shells and the SP / SPD / SS multishells (with contraction coefficient ratios); and 116 PURE cases
#   (29 kernels x float/double x nprim 1, 3) x 11 settings against the long double VRR kernel with an
#   exact transform to pure functions.
#   Output buffers are pre-filled with NaN so unwritten entries fail. Exit code = number of failures.
#   (bench/sweep.py checks every kernel up to LA + LB = 8 against a long double reference.)
#

import argparse
import concurrent.futures as cf
import os
import subprocess
import sys
import tempfile

from common import (REPO_DIR, CPP_INPUTS, export_original_generator, generate_async, kernel_name,
                    kernel_sizes, has_hrr, kernel_call, pure_transform_cpp)

KERNELS = [("VRR", a, b, bool(sc)) for a, b, sc in [
               ("S","S",0), ("P","S",0), ("S","P",0), ("P","P",0), ("D","P",0), ("P","D",0), ("D","D",0),
               ("F","P",0), ("D","F",0), ("G","D",0), ("D","G",0), ("SP","SP",0), ("SPD","P",0), ("P","SPD",0),
               ("SPD","SPD",0), ("D","P",1), ("P","D",1), ("SP","SP",1), ("D","D",1), ("SPD","SP",1),
               ("P","SS",0), ("SP","SS",0), ("D","SS",0), ("G","SS",0), ("P","SS",1), ("SP","SS",1), ("D","SS",1),
               ("F","SS",1)]] + \
          [("HRR", a, b, bool(sc)) for a, b, sc in [
               ("P","P",0), ("D","P",0), ("P","D",0), ("F","D",0), ("D","F",0), ("G","F",0), ("F","G",0),
               ("SP","P",0), ("SPD","SP",0), ("P","SPD",0), ("SPD","SPD",0), ("D","D",1), ("SP","SP",1),
               ("P","SPD",1), ("SPD","D",1)]]

# kwargs a generator function does not take (hrr_method for VRR kernels) are dropped (common.py).
# Tests run with nprim = 3 and gb_size = 37: tiled VRR kernels take the tiled path, tiles of up to
# 64 points cover the small-batch path, 'ng_tile_min' (8 / 16 point tiles) the full-tile path with an
# overlapping last tile; the untiled kernels cover the code VRR kernels use for nprim < 3.
VARIANTS = {"ng_default": {},
            "ng_untiled_end": {"store_order": "end", "tile_bytes": None},
            "ng_cse": {"method": "cse", "hrr_method": "cse", "tile_bytes": None},
            "ng_dag_asap": {"method": "dag", "store_order": "asap", "hrr_method": "dag"},
            "ng_hgp_end": {"method": "hgp", "store_order": "end", "hrr_method": "dag"},
            "ng_hgp_untiled": {"method": "hgp", "hrr_method": "cse", "tile_bytes": None},
            "ng_tile_min": {"tile_bytes": 64, "method": "dag", "store_order": "asap"},
            "ng_tile_min_hgp": {"tile_bytes": 64, "method": "hgp"},
            "ng_greedy": {"store_order": "greedy", "hrr_method": "dag"},
            "ng_shg": {"method": "shg"},                      # same-center kernels only (defaults elsewhere)
            "ng_shg_tile_min": {"method": "shg", "tile_bytes": 64},
            "ng_shg_fallback": {"shg_min_nprim": 4},          # same-center VRR: nprim = 3 takes the recurrence kernel
            "ng_nopath": {"path_search": False},              # round 3 paths (the default uses stored plans)
            "ng_path": {"path_search": True},                 # searched recursion paths (different center)
            "ng_path_tile_min": {"path_search": True, "tile_bytes": 64},
            "ng_path_untiled": {"path_search": True, "tile_bytes": None, "store_order": "end"}}

# PURE kernels (round 5): checked against the default VRR kernel instantiated in long double, transformed
# exactly to pure functions, on geometrically consistent inputs (P - A parallel to AB), nprim = 1 and 3.
PURE_KERNELS = [("PURE", a, b, bool(sc)) for a, b, sc in [
               ("P","S",0), ("S","P",0), ("P","P",0), ("D","S",0), ("D","P",0), ("P","D",0), ("D","D",0), ("F","D",0),
               ("G","D",0), ("D","G",0), ("G","G",0), ("SP","SP",0), ("SPD","P",0), ("P","SPD",0), ("SPD","SPD",0),
               ("P","P",1), ("D","P",1), ("P","D",1), ("D","D",1), ("F","F",1), ("G","G",1), ("SP","SP",1), ("SPD","SP",1),
               ("SP","SS",0), ("D","SS",0), ("P","SS",1), ("SP","SS",1), ("D","SS",1), ("G","SS",1)]]
PURE_VARIANTS = {"pure_default": {},
                 "pure_orig": {"frame": "orig"}, "pure_z": {"frame": "z"}, "pure_zy": {"frame": "zy"},
                 "pure_hgp": {"method": "hgp"}, "pure_sep": {"method": "sep"}, "pure_path": {"method": "path"},
                 "pure_nopath": {"path_search": False},
                 "pure_tile_min": {"tile_bytes": 64}, "pure_greedy": {"store_order": "greedy"},
                 "pure_end": {"store_order": "end", "frame": "z"}}

# The original generator emits `PBx = PAx + ABx` without declaring PAx when LAmax == 0, so these
# do not compile; they are checked against the new generator's unrolled 'cse' path instead.
BROKEN_ORIGINAL = {("VRR", "S", "P", False)}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cxx", default="g++")
    ap.add_argument("--flags", default="-std=c++11 -O2 -fopenmp-simd -Wall -Wno-unused-variable")
    ap.add_argument("--out", default=None, help="work directory (default: a new temp dir)")
    args = ap.parse_args()

    work = args.out or tempfile.mkdtemp(prefix="snk_regress_")
    print(f"work dir: {work}", flush=True)
    kernels = [k for k in KERNELS if has_hrr(k[0], k[1], k[2])]
    orig_gen = export_original_generator(os.path.join(work, "_orig_generator"))
    procs = [generate_async(orig_gen, os.path.join(work, "orig"), [k for k in kernels if k not in BROKEN_ORIGINAL], {})]
    for v, kw in VARIANTS.items():
        procs.append(generate_async(REPO_DIR, os.path.join(work, v), kernels, kw))
    pure_refs = sorted({("VRR", a, b, sc) for _, a, b, sc in PURE_KERNELS})
    procs.append(generate_async(REPO_DIR, os.path.join(work, "pref"), pure_refs, {}))
    for v, kw in PURE_VARIANTS.items():
        procs.append(generate_async(REPO_DIR, os.path.join(work, v), PURE_KERNELS, kw))
    if any(p.wait() != 0 for p in procs):
        sys.exit("regress.py: kernel generation failed")

    # one translation unit per variant (compiled in parallel; the kernels are instantiated explicitly
    # for float and double), the tests see their declarations; the long double reference of the PURE
    # kernels is included as source
    units = {v: [k for k in kernels if not (v == "orig" and k in BROKEN_ORIGINAL)] for v in ["orig"] + list(VARIANTS)}
    units.update({v: PURE_KERNELS for v in PURE_VARIANTS})
    tus = []
    for v, ks in units.items():
        tu = os.path.join(work, f"tu_{v}.cpp")
        with open(tu, "w") as f:
            f.write(f"namespace {v} {{\n" + "".join(f'#include "{v}/{kernel_name(*k)}.C"\n' for k in ks) + "}\n")
        tus.append(tu)
    cpp = os.path.join(work, "regress.cpp")
    with open(cpp, "w") as f:
        for v, ks in units.items():
            f.write(f"namespace {v} {{\n")
            for k in ks:
                f.write(f'#include "{v}/{kernel_name(*k)}.h"\n#undef SNK_{kernel_name(*k)}\n')
            f.write("}\n")
        f.write("namespace pref {\n" + "".join(f'#include "pref/{kernel_name(*k)}.C"\n' for k in pure_refs) + "}\n")
        f.write(CPP_INPUTS)
        for A, B in sorted({(k[1], k[2]) for k in PURE_KERNELS}):
            f.write(pure_transform_cpp(A, B, f"to_pure_{A}_{B}"))
        f.write(r'''
int nfail = 0;
template <typename T> void check(const char* name, const char* var, const std::vector<T>& ref, const std::vector<T>& out, double tol) {
  double e = 0, mx = 0; bool finite = true;
  for (size_t i = 0; i < ref.size(); ++i) { if (!std::isfinite(out[i])) finite = false; e = std::max(e, (double)std::fabs(out[i] - ref[i])); mx = std::max(mx, (double)std::fabs(ref[i])); }
  bool ok = finite && (e <= tol*mx);
  if (!ok) ++nfail;
  std::printf("%-4s %-24s %-6s %-14s relerr %.2e%s\n", ok ? "ok" : "FAIL", name, sizeof(T) == 8 ? "double" : "float", var, mx > 0 ? e/mx : e, ok ? "" : "  <<<");
}
''')
        tests = []
        for T, tol in (("double", 1e-12), ("float", 2e-5)):
            for k in kernels:
                kind, A, B, sc = k
                fn = kernel_name(*k)
                nci, nbase, Nmax, nrat = kernel_sizes(*k)
                ref_ns = "ng_cse" if k in BROKEN_ORIGINAL else "orig"
                tests.append(f"test_{T}_{fn}")
                f.write(f"void test_{T}_{fn}() {{\n  typedef {T} T; const int nprim = 3, gb = 37;  // odd gb_size exercises the SIMD remainder\n")
                f.write(f"  Inputs<T> in = make_inputs<T>(nprim, gb, {Nmax}, {nrat}, 7, {'true' if sc else 'false'});\n")
                f.write(f"  std::vector<T> ref((size_t){nci}*gb, T(NAN)), out((size_t){nci}*gb, T(NAN));\n")
                f.write(f"  std::vector<T> bref((size_t){max(nbase, 1)}*gb, T(NAN)), bout((size_t){max(nbase, 1)}*gb, T(NAN));\n")
                f.write(f"  {kernel_call(ref_ns, kind, A, B, sc, 'ref', 'bref')};\n")
                for v in VARIANTS:
                    f.write("  std::fill(out.begin(), out.end(), T(NAN)); std::fill(bout.begin(), bout.end(), T(NAN));\n")
                    f.write(f"  {kernel_call(v, kind, A, B, sc, 'out', 'bout')};\n")
                    f.write(f'  check<T>("{fn}", "{v}", ref, out, {tol});\n')
                f.write("}\n")
        for T, tol in (("double", 1e-12), ("float", 1e-5)):
            for k in PURE_KERNELS:
                kind, A, B, sc = k
                fn = kernel_name(*k)
                npure, _, Nmax, nrat = kernel_sizes(*k)
                nci = kernel_sizes("VRR", A, B, sc)[0]
                for nprim in (1, 3):
                    tests.append(f"test_{T}_{fn}_{nprim}")
                    f.write(f"void test_{T}_{fn}_{nprim}() {{\n  typedef {T} T; const int nprim = {nprim}, gb = 37;\n")
                    f.write(f"  Inputs<T> in = make_consistent_inputs<T>(nprim, gb, {Nmax}, {nrat}, 11, {'true' if sc else 'false'});\n")
                    f.write("  Inputs<long double> xl; xl.ABx = in.ABx; xl.ABy = in.ABy; xl.ABz = in.ABz;\n")
                    for vec in ("boys", "p", "PGx", "PGy", "PGz", "PAx", "PAy", "PAz", "ratios"):
                        f.write(f"  for (auto x : in.{vec}) xl.{vec}.push_back(x);\n")
                    f.write(f"  std::vector<long double> cref((size_t){nci}*gb), pref_((size_t){npure}*gb), dummy(1);\n")
                    f.write(f"  {{ typedef long double T; Inputs<T>& in = xl; std::vector<T>& out = cref; std::vector<T>& b = dummy; {kernel_call('pref', 'VRR', A, B, sc, 'out', 'b')}; }}\n")
                    f.write(f"  to_pure_{A}_{B}(cref.data(), pref_.data(), gb);\n")
                    f.write(f"  std::vector<T> ref((size_t){npure}*gb), out((size_t){npure}*gb, T(NAN)), bout(1);\n")
                    f.write("  for (size_t i = 0; i < ref.size(); ++i) ref[i] = T(pref_[i]);\n")
                    for v in PURE_VARIANTS:
                        f.write("  std::fill(out.begin(), out.end(), T(NAN));\n")
                        f.write(f"  {kernel_call(v, kind, A, B, sc, 'out', 'bout')};\n")
                        f.write(f'  check<T>("{fn} n={nprim}", "{v}", ref, out, {tol});\n')
                    f.write("}\n")
        f.write("int main() {\n")
        for t in tests:
            f.write(f"  {t}();\n")
        f.write('  std::printf("%d failures\\n", nfail);\n  return nfail;\n}\n')

    exe = os.path.join(work, "regress")
    objs = [tu[:-4] + ".o" for tu in tus + [cpp]]
    with cf.ThreadPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 4)) as ex:
        rs = list(ex.map(lambda t: subprocess.run([args.cxx] + args.flags.split() + [f"-I{work}", "-c", t[0], "-o", t[1]]),
                         zip(tus + [cpp], objs)))
    if any(r.returncode != 0 for r in rs):
        sys.exit("regress.py: compilation failed")
    subprocess.check_call([args.cxx] + args.flags.split() + objs + ["-o", exe])
    sys.exit(subprocess.call([exe]))

if __name__ == "__main__":
    main()
