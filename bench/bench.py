#
#   Time generated kernels: original generator vs the new one (EXPERIMENTAL, see bench/README.md)
#
#   python bench/bench.py --cxx g++ --kernels VRR:F:F:0,HRR:G:F:0
#
#   Variants (each a C++ namespace in one binary, timed round-robin):
#     orig          original generator (commit common.ORIGINAL_COMMIT)
#     ng            new generator, defaults (method='auto', store_order='end')
#     ng_asap       new generator, store_order='asap'
#     ng_cse        new generator, method='cse' (new code structure, original expressions)
#     <any>_pad     same, with every integral buffer's stride padded by --pad-bytes
#                   (tests the cache-set conflicts seen at power-of-two gb_size)
#

import argparse
import os
import re
import subprocess
import sys
import tempfile

from common import (REPO_DIR, CPP_INPUTS, export_original_generator, generate_async, kernel_name,
                    kernel_sizes, parse_kernels, kernel_call)

NEW_GEN_KWARGS = {"ng": {}, "ng_asap": {"store_order": "asap"}, "ng_cse": {"method": "cse"}}

DEFAULT_KERNELS = "VRR:D:P:0,VRR:D:D:0,VRR:F:D:0,VRR:F:F:0,VRR:G:D:0,HRR:F:F:0,HRR:G:F:0,HRR:G:G:0,VRR:D:D:1,VRR:F:F:1"

def pad_kernel_source(path):
    """Pad the stride of every integral / base integral buffer: &buf[i*gb_size] -> &buf[i*LD]"""
    with open(path) as f:
        src = f.read()
    new, n = re.subn(r"= &(out|integrals|base_integrals)\[(\d+)\*gb_size\]",
                     r"= &\1[\2*(gb_size + SNK_PAD_BYTES/(int)sizeof(T))]", src)
    if n == 0:
        raise RuntimeError(f"bench.py: found no buffer pointers to pad in {path}")
    with open(path, "w") as f:
        f.write(new)

def write_harness(path, kernel, variants, gbs, nprim):
    kind, A, B, sc = kernel
    fn = kernel_name(*kernel)
    nci, nbase, Nmax, nrat = kernel_sizes(*kernel)
    with open(path, "w") as f:
        f.write("#ifndef SNK_PAD_BYTES\n#define SNK_PAD_BYTES 64\n#endif\n")
        for v in variants:
            f.write(f'namespace {v} {{\n#include "{v}/{fn}.C"\n}}\n')
        f.write(CPP_INPUTS)
        f.write("template <typename T> void run(int nprim, int gb, int reps, const char* tname) {\n")
        f.write(f"  Inputs<T> in = make_inputs<T>(nprim, gb, {Nmax}, {nrat}, 42);\n")
        f.write("  const int padmax = SNK_PAD_BYTES/(int)sizeof(T);\n")
        f.write(f"  std::vector<T> ref((size_t){nci}*gb), out((size_t){nci}*(gb + padmax)), base((size_t){max(nbase, 1)}*(gb + padmax));\n")
        f.write(f"  {kernel_call(variants[0], kind, A, B, sc, 'out', 'base')}; for (size_t i = 0; i < ref.size(); ++i) ref[i] = out[i];\n")
        nv = len(variants)
        f.write(f"  const char* names[{nv}] = {{" + ", ".join(f'"{v}"' for v in variants) + "};\n")
        f.write(f"  double best[{nv}], err[{nv}];\n")
        for k, v in enumerate(variants):
            ld = "gb + padmax" if v.endswith("_pad") else "gb"
            f.write(f"  {kernel_call(v, kind, A, B, sc, 'out', 'base')};\n")
            f.write(f"  {{ const int ld = {ld}; double e = 0, mx = 0;\n")
            f.write(f"    for (int i = 0; i < {nci}; ++i) for (int g = 0; g < gb; ++g) {{ e = std::max(e, (double)std::fabs(out[(size_t)i*ld + g] - ref[(size_t)i*gb + g])); mx = std::max(mx, (double)std::fabs(ref[(size_t)i*gb + g])); }}\n")
            f.write(f"    err[{k}] = e/mx; best[{k}] = 1e30; }}\n")
        f.write(f"  for (int w = 0; w < 3*reps; ++w) {kernel_call(variants[0], kind, A, B, sc, 'out', 'base')};  // warm-up (clock ramp)\n")
        f.write("  for (int t = 0; t < 15; ++t) {  // round-robin, keep each variant's fastest round\n")
        for k, v in enumerate(variants):
            f.write("    { auto a = std::chrono::steady_clock::now();\n")
            f.write(f"      for (int r = 0; r < reps; ++r) {{ {kernel_call(v, kind, A, B, sc, 'out', 'base')}; asm volatile(\"\" ::: \"memory\"); }}\n")
            f.write(f"      auto b = std::chrono::steady_clock::now(); best[{k}] = std::min(best[{k}], std::chrono::duration<double, std::nano>(b - a).count()/reps); }}\n")
        f.write("  }\n")
        f.write(f"  for (int k = 0; k < {nv}; ++k) std::printf(\"{fn:<22} %-6s gb=%4d %-14s %10.0f ns/call  %5.2fx vs {variants[0]}  relerr %.1e\\n\", tname, gb, names[k], best[k], best[0]/best[k], err[k]);\n")
        f.write("}\n")
        f.write("int main(int argc, char** argv) {\n")
        f.write(f"  const int nprim = {nprim}; const int reps = argc > 1 ? atoi(argv[1]) : 50;\n")
        f.write("  for (int gb : {" + ", ".join(str(g) for g in gbs) + "}) { run<double>(nprim, gb, reps, \"double\"); run<float>(nprim, gb, reps, \"float\"); }\n}\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kernels", default=DEFAULT_KERNELS, help="comma list of KIND:A:B:samecenter, e.g. VRR:F:F:0")
    ap.add_argument("--variants", default="orig,ng,ng_asap,ng_pad", help="first variant is the baseline")
    ap.add_argument("--cxx", default="g++")
    ap.add_argument("--flags", default="-std=c++11 -O3 -march=native -fopenmp-simd")
    ap.add_argument("--gb", default="128,192,256", help="grid batch sizes")
    ap.add_argument("--nprim", type=int, default=9)
    ap.add_argument("--reps", type=int, default=50, help="calls per timing round")
    ap.add_argument("--pad-bytes", type=int, default=64, help="stride padding for *_pad variants")
    ap.add_argument("--out", default=None, help="work directory (default: a new temp dir)")
    ap.add_argument("--cpu", type=int, default=None, help="run the timing binaries pinned to this hardware thread (taskset)")
    args = ap.parse_args()

    kernels = parse_kernels(args.kernels)
    variants = args.variants.split(",")
    for v in variants:
        if v != "orig" and v.removesuffix("_pad") not in NEW_GEN_KWARGS:
            sys.exit(f"bench.py: unknown variant '{v}'")
    gbs = [int(g) for g in args.gb.split(",")]
    work = args.out or tempfile.mkdtemp(prefix="snk_bench_")
    print(f"work dir: {work}", flush=True)

    # generate every variant's kernels (one process per variant)
    orig_gen = export_original_generator(os.path.join(work, "_orig_generator"))
    procs = []
    for v in variants:
        if v == "orig":
            procs.append(generate_async(orig_gen, os.path.join(work, "src", v), kernels, {}))
        else:
            procs.append(generate_async(REPO_DIR, os.path.join(work, "src", v), kernels, NEW_GEN_KWARGS[v.removesuffix("_pad")]))
    if any(p.wait() != 0 for p in procs):
        sys.exit("bench.py: kernel generation failed")
    for v in variants:
        if v.endswith("_pad"):
            for k in kernels:
                pad_kernel_source(os.path.join(work, "src", v, kernel_name(*k) + ".C"))

    # one binary per kernel, compiled in parallel
    builds = []
    for k in kernels:
        cpp = os.path.join(work, "src", f"bench_{kernel_name(*k)}.cpp")
        write_harness(cpp, k, variants, gbs, args.nprim)
        exe = os.path.join(work, f"bench_{kernel_name(*k)}")
        cmd = [args.cxx] + args.flags.split() + [f"-DSNK_PAD_BYTES={args.pad_bytes}", f"-I{os.path.join(work, 'src')}", cpp, "-o", exe]
        builds.append((k, exe, subprocess.Popen(cmd, stderr=subprocess.PIPE, text=True)))
    for k, exe, p in builds:
        _, err = p.communicate()
        if p.returncode != 0:
            sys.exit(f"bench.py: compile failed for {kernel_name(*k)}:\n{err}")

    # run one at a time
    results = os.path.join(work, "results.txt")
    with open(results, "w") as res:
        res.write(f"# cxx: {args.cxx}  flags: {args.flags}  nprim: {args.nprim}  pad: {args.pad_bytes} B\n")
        for k, exe, _ in builds:
            pin = ["taskset", "-c", str(args.cpu)] if args.cpu is not None else []
            out = subprocess.check_output(pin + [exe, str(args.reps)], text=True)
            print(out, end="", flush=True)
            res.write(out)
    print(f"results: {results}")

if __name__ == "__main__":
    main()
