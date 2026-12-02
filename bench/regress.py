#
#   Check the new generator's kernels against the original generator's (EXPERIMENTAL, see bench/README.md)
#
#   python bench/regress.py --cxx g++
#
#   70 cases (35 kernels x float/double) x 16 generator settings: VRR/HRR, same/different center,
#   S..G shells and the SP / SPD multishells (with contraction coefficient ratios).
#   Output buffers are pre-filled with NaN so unwritten entries fail. Exit code = number of failures.
#   (bench/sweep.py checks every kernel up to LA + LB = 8 against a long double reference.)
#

import argparse
import os
import subprocess
import sys
import tempfile

from common import (REPO_DIR, CPP_INPUTS, export_original_generator, generate_async, kernel_name,
                    kernel_sizes, has_hrr, kernel_call)

KERNELS = [("VRR", a, b, bool(sc)) for a, b, sc in [
               ("S","S",0), ("P","S",0), ("S","P",0), ("P","P",0), ("D","P",0), ("P","D",0), ("D","D",0),
               ("F","P",0), ("D","F",0), ("G","D",0), ("D","G",0), ("SP","SP",0), ("SPD","P",0), ("P","SPD",0),
               ("SPD","SPD",0), ("D","P",1), ("P","D",1), ("SP","SP",1), ("D","D",1), ("SPD","SP",1)]] + \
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
    if any(p.wait() != 0 for p in procs):
        sys.exit("regress.py: kernel generation failed")

    cpp = os.path.join(work, "regress.cpp")
    with open(cpp, "w") as f:
        for v in ["orig"] + list(VARIANTS):
            f.write(f"namespace {v} {{\n")
            for k in kernels:
                if v == "orig" and k in BROKEN_ORIGINAL:
                    continue
                f.write(f'#include "{v}/{kernel_name(*k)}.C"\n')
            f.write("}\n")
        f.write(CPP_INPUTS)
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
        f.write("int main() {\n")
        for t in tests:
            f.write(f"  {t}();\n")
        f.write('  std::printf("%d failures\\n", nfail);\n  return nfail;\n}\n')

    exe = os.path.join(work, "regress")
    subprocess.check_call([args.cxx] + args.flags.split() + [f"-I{work}", cpp, "-o", exe])
    sys.exit(subprocess.call([exe]))

if __name__ == "__main__":
    main()
