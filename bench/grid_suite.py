#
#   Every kernel on a real molecular grid: integrals per second per (LA, LB, nprim, precision, center,
#   kernel type), to choose the fastest kernel of each case (EXPERIMENTAL, see bench/README.md).
#
#   python bench/grid_suite.py --gb 128,192                 the final kernels against the original and the previous
#                                                           ones, into bench/results/zen5/simplified/gb<N>/
#   python bench/grid_suite.py --types methods --gb 192 --work bench/grid_work/simp_methods \
#                              --results bench/results/zen5/simplified/methods      every generator option forced
#   python bench/grid_suite.py --kernels D:SP:0,G:G:1 --work /tmp/w --results /tmp/r     a few pairs
#
#   Phases (--phases, each cached in the work directory where possible):
#     gen    generate the kernels of --types (TYPES below: the working tree's VRR / HRR / HRR_FR, the original
#            generator's (ORIG_*, common.ORIGINAL_COMMIT), the previous generator's (PREV_*, PREV_COMMIT) and the
#            working tree's kernels with one generator option forced), one subprocess per kernel
#     build  compile one translation unit per kernel, link one executable per (pair, center, instance);
#            instances differ in code padding, heap and stack offsets
#     check  every kernel against ORIG_VRR in long double on the first grid batch and on one near the pair
#     run    one instance per CPU of --cpus, all at the same time, each running every executable
#     csv    run<i>.csv, average.csv (mean, standard deviation), check.csv, fastest.csv
#   bench/grid_table.py draws the tables.
#
#   Pairs: LA >= LB without S|S; multishells SP (SP|S, SP|P, SP|SP, D|SP, ...; L = 1 for the limits) and SS
#   (P|SS, SP|SS, D|SS, ...: two S functions with the same exponents, different contraction coefficients).
#   check and run merge their rows into the work directory's check.tsv / times_<i>.tsv (the pairs run replace
#   their old rows), so a few pairs can be added with --kernels and csv then writes every pair.
#   integrals/s = nprim * (cartesian integrals of the pair) * (grid points) / (time in the kernel calls).
#

import argparse
import concurrent.futures as cf
import csv
import os
import shlex
import statistics
import subprocess
import sys
import time

from common import BENCH_DIR, generate_command, has_hrr, kernel_name, kernel_sizes, multishell
from sweep import DEFAULT_FLAGS, VARIANTS, call_expr, file_hash, padding_objects, run_pool, variant_src_dir, write_if_changed

GRID = os.path.join(BENCH_DIR, "grid_c16_50-194.txt")
HARNESS = os.path.join(BENCH_DIR, "grid_harness.h")
HARNESS_FLAGS = "-std=c++14 -O3 -march=native"     # no -ffast-math: the checks need NaN
REF_FLAGS = "-std=c++14 -O1"                        # long double reference of the checks
LETTERS = "SPDFGHIJKLMNO"
# kernel type in the results -> (sweep.py variant, generator kind)
ALL_TYPES = {
    "VRR": ("ng", "VRR"), "HRR": ("ng", "HRR"), "HRR_FR": ("ng", "HRR_FR"),                 # working tree, defaults
    "ORIG_VRR": ("orig", "VRR"), "ORIG_HRR": ("orig", "HRR"),                               # original generator
    "PREV_VRR": ("prev", "VRR"), "PREV_HRR": ("prev", "HRR"),                               # previous generator (sweep.py)
    # one option forced (the defaults choose per kernel: 'auto')
    "VRR_CSE": ("ng_cse", "VRR"), "VRR_DAG": ("ng_dag", "VRR"), "VRR_HGP": ("ng_hgp", "VRR"),
    "VRR_END": ("ng_end", "VRR"), "VRR_GREEDY": ("ng_greedy", "VRR"),
    "HRR_CSE": ("ng_cse", "HRR"), "HRR_DAG": ("ng_dag", "HRR"),                             # method: the base integrals
    "HRR_STEP_CSE": ("ng_hrr_cse", "HRR"), "HRR_STEP_DAG": ("ng_hrr_dag", "HRR"),           # hrr_method: the HRR step
    "HRR_END": ("ng_end", "HRR"), "HRR_GREEDY": ("ng_greedy", "HRR"),
    "HRR_FR_END": ("ng_end", "HRR_FR"), "HRR_FR_GREEDY": ("ng_greedy", "HRR_FR"),
}
# kernels of earlier generators rely on '#pragma omp simd', which GCC ignores without OpenMP flags (not used since
# round 2 of frame_rotation): their sources get 'GCC ivdep' instead, the same assertion, so that they are vectorized
# as they were in their rounds (see codegen.SIMD_MACRO)
PRAGMA_SWAP = ("orig", "prev")
TYPE_SETS = {"main": "VRR,HRR,HRR_FR,ORIG_VRR,ORIG_HRR,PREV_VRR,PREV_HRR",
             "methods": "VRR,HRR,HRR_FR,ORIG_VRR," + ",".join(t for t, (v, _) in ALL_TYPES.items() if v.startswith("ng_"))}
TYPES = {}          # the types of this run (--types)
KEYS = ["LA", "LB", "nprim", "precision", "center", "kernel"]
CENTER = {False: "different", True: "same"}

def all_pairs(lmax, same):
    """(A, B, same) with LA >= LB, 1 <= LA + LB <= lmax, in the order of the tables"""
    out = []
    for la in range(1, lmax + 1):
        for A in (["P", "SP"] if la == 1 else [LETTERS[la]]):
            for lb in range(la + 1):
                for B in (["P", "SP"] if lb == 1 else ["S", "SS"] if lb == 0 else [LETTERS[lb]]):
                    if la + lb <= lmax and (A, B) != ("P", "SP"):
                        out.append((A, B, same))
    return out

def entries(pair):
    """[(type, (kind, A, B, same))] of the kernels of a pair ('hgp' is 'dag' for the same center: not repeated)"""
    A, B, sc = pair
    return [(t, (kind, A, B, sc)) for t, (v, kind) in TYPES.items() if has_hrr(kind, A, B, sc) and not (sc and v == "ng_hgp")]

def pair_name(pair):
    return f"{pair[0]}_{pair[1]}" + ("_SAMECENTER" if pair[2] else "")

def cost(kernel):
    """rough generation / compile cost, to start the expensive kernels first"""
    kind, A, B, sc = kernel
    n = kernel_sizes("VRR", A, B, sc)[0]
    return n * n * (1 if sc else 10) * (1 if kind == "VRR" else 0.2)

source_dir = variant_src_dir

def phase_gen(work, pairs, jobs):
    tasks = []
    for pair in pairs:
        for t, k in entries(pair):
            gdir, sdir = source_dir(work, TYPES[t][0])
            os.makedirs(sdir, exist_ok=True)
            stamp = os.path.join(sdir, kernel_name(*k) + ".ok")
            if not os.path.exists(stamp):
                gen = " ".join(shlex.quote(a) for a in generate_command(gdir, sdir, [k], VARIANTS[TYPES[t][0]][1]))
                if TYPES[t][0] in PRAGMA_SWAP:
                    src = shlex.quote(os.path.join(sdir, kernel_name(*k) + ".C"))
                    gen += f" && sed -i 's/#pragma omp simd/#pragma GCC ivdep/' {src}"
                tasks.append((cost(k), f"{t} {kernel_name(*k)}", ["sh", "-c", f"{gen} && touch {shlex.quote(stamp)}"], None))
    tasks.sort(key=lambda x: -x[0])
    print(f"gen: {len(tasks)} kernels to generate", flush=True)
    run_pool([t[1:] for t in tasks], jobs, "gen")

def case_source(work, pair):
    """the harness translation unit of a pair (see grid_harness.h)"""
    A, B, sc = pair
    ents = entries(pair)
    nci, _, Nmax, _ = kernel_sizes("VRR", A, B, sc)
    nbase = max([kernel_sizes(*k)[1] for _, k in ents])
    s = [f'#include "{HARNESS}"']
    for t, k in ents:
        v, f = TYPES[t][0], kernel_name(*k)
        s.append(f'namespace {v} {{\n#include "{os.path.join(source_dir(work, v)[1], f + ".h")}"\n}}\n#undef SNK_{f}')
    names = [t for t, _ in ents]
    s.append("void ref_call(long double* out, const Ptrs<long double>& in, int nprim, int gb);")
    s.append("struct Case {")
    s.append(f"  static const int NK = {len(ents)}, NMAX = {Nmax}, NCI = {nci}, "
             f"NBASE = {nbase}, NLA = {len(multishell(A))}, NLB = {len(multishell(B))};")
    s.append(f"  static const bool SAME = {'true' if sc else 'false'};")
    s.append("  static const char* name(int k) { static const char* n[] = {" + ", ".join(f'"{n}"' for n in names) + "}; return n[k]; }")
    s.append("  static void reference(long double* out, const Ptrs<long double>& in, int nprim, int gb) { ref_call(out, in, nprim, gb); }")
    s.append("  template <typename T> static void call(int k, T* out, T* base, const Ptrs<T>& in, int nprim, int gb) {\n    switch (k) {")
    for i, (t, k) in enumerate(ents):
        s.append(f"      case {i}: {call_expr(TYPES[t][0], k, 'out', 'base', 'in', ptrs=True)}; break;")
    s.append("    }\n  }\n};")
    s.append("const int Case::NK, Case::NMAX, Case::NCI, Case::NBASE, Case::NLA, Case::NLB; const bool Case::SAME;")
    s.append("int main(int argc, char** argv) { return grid_main<Case>(argc, argv); }")
    return "\n".join(s) + "\n"

def ref_source(work, pair):
    """the original VRR kernel in long double"""
    k = ("VRR",) + pair
    src = os.path.join(source_dir(work, "orig")[1], kernel_name(*k) + ".C")
    with open(src) as f:
        body = f.read()
    body = body[:body.index(f"template void {kernel_name(*k)}<float>")].replace(f'#include "{kernel_name(*k)}.h"', "")
    return (f'#include "{HARNESS}"\nnamespace ref {{\n{body}\n}}\ntypedef long double T;\n'
            f"void ref_call(T* out, const Ptrs<T>& in, int nprim, int gb) {{ {call_expr('ref', k, 'out', '', 'in', ptrs=True)}; }}\n")

def phase_build(work, pairs, cxx, flags, ninst, jobs):
    """returns {pair: [executable of each instance]}"""
    bdir = os.path.join(work, "build", f"{os.path.basename(cxx)}-{file_hash(cxx, flags, HARNESS_FLAGS, REF_FLAGS)}")
    os.makedirs(bdir, exist_ok=True)
    pads = padding_objects(work, cxx)
    mtime = lambda p: os.path.getmtime(p) if os.path.exists(p) else 0
    compile_tasks, exes, links = [], {}, []
    for pair in pairs:
        objs = []
        for t, k in entries(pair):
            v = TYPES[t][0]
            src = os.path.join(source_dir(work, v)[1], kernel_name(*k) + ".C")
            cpp = os.path.join(bdir, f"{v}__{kernel_name(*k)}.cpp")
            obj = cpp[:-4] + ".o"
            write_if_changed(cpp, f'namespace {v} {{\n#include "{src}"\n}}\n')
            objs.append(obj)
            if mtime(obj) < max(mtime(src), mtime(cpp)) or not os.path.exists(obj):
                compile_tasks.append((cost(k) * (3 if v == "orig" else 1), f"{t} {kernel_name(*k)}",
                                      [cxx] + flags.split() + ["-c", cpp, "-o", obj], None))
        hcpp = os.path.join(bdir, f"grid__{pair_name(pair)}.cpp")
        hobj = hcpp[:-4] + ".o"
        write_if_changed(hcpp, case_source(work, pair))
        if not os.path.exists(hobj) or mtime(hobj) < max(mtime(hcpp), mtime(HARNESS)):
            compile_tasks.append((0, f"harness {pair_name(pair)}", [cxx] + HARNESS_FLAGS.split() + ["-c", hcpp, "-o", hobj], None))
        rcpp = os.path.join(bdir, f"ref__{pair_name(pair)}.cpp")
        robj = rcpp[:-4] + ".o"
        write_if_changed(rcpp, ref_source(work, pair))
        if not os.path.exists(robj) or mtime(robj) < max(mtime(rcpp), mtime(HARNESS)):
            compile_tasks.append((cost(("VRR",) + pair), f"reference {pair_name(pair)}", [cxx] + REF_FLAGS.split() + ["-c", rcpp, "-o", robj], None))
        exes[pair] = []
        for r in range(1, ninst + 1):
            exe = os.path.join(bdir, f"inst{r}", pair_name(pair))
            os.makedirs(os.path.dirname(exe), exist_ok=True)
            order = [hobj]                          # padding shifts every kernel by its own multiple of 16 bytes
            for j, o in enumerate(objs):
                order += [pads[(r * 7 + j * 5) % len(pads)], o]
            order.append(robj)                      # last: does not move the kernels
            links.append((exe, [hobj, robj] + objs, [cxx] + flags.split() + order + ["-o", exe]))
            exes[pair].append(exe)
    compile_tasks.sort(key=lambda x: -x[0])
    print(f"build: {len(compile_tasks)} files to compile", flush=True)
    run_pool([t[1:] for t in compile_tasks], jobs, "compile")
    run_pool([(f"link {e}", cmd, None) for e, deps, cmd in links if not os.path.exists(e) or mtime(e) < max(map(mtime, deps))], jobs, "link")
    return exes

def run_exe(exe, mode, args, inst, cpu=None):
    argv = (["taskset", "-c", str(cpu)] if cpu is not None else []) + [exe, mode, args.grid, args.nprim, args.gb, str(inst), str(args.min_ms)]
    r = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        sys.exit(f"grid_suite.py: {' '.join(argv)} failed ({r.returncode}):\n{r.stdout[-3000:]}")
    return [line.split("\t") for line in r.stdout.splitlines()]

def merge_tsv(path, header, rows, pairs):
    """write header + rows into path, keeping the rows of the old file whose (LA, LB, center) is not in pairs"""
    run = {(p[0], p[1], CENTER[p[2]]) for p in pairs}
    old = []
    if os.path.exists(path):
        with open(path) as f:
            if f.readline() == header:
                old = [l for l in f if tuple(l.split("\t")[:3]) not in run]
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(header)
        f.writelines(old)
        f.writelines("\t".join(r) + "\n" for r in rows)
    os.replace(tmp, path)

def phase_check(work, exes, args):
    """work/check.tsv: one row per (pair, precision, nprim, gb, kernel, batch)"""
    rows = []
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        for pair, out in zip(exes, ex.map(lambda p: run_exe(exes[p][0], "check", args, 1), exes)):
            rows += [[pair[0], pair[1], CENTER[pair[2]]] + x[1:] for x in out if x[0] == "CHECK"]
    err = {tuple(r[:8]): float(r[8]) for r in rows}
    bad, out = 0, []
    for r in rows:
        # at most 10x the error of the original kernel in the same precision
        orig = err[tuple(r[:6] + ["ORIG_VRR", r[7]])]
        limit = max(1e-11 if r[3] == "FP64" else 1e-4, 10 * orig)
        ok = float(r[8]) <= limit
        out.append(r + [f"{limit:.1e}", "yes" if ok else "NO"])
        if not ok:
            bad += 1
            print(f"  CHECK FAILED: ({r[0]}|{r[1]}) {r[2]} {r[6]} {r[3]} nprim={r[4]} gb={r[5]} {r[7]} batch: error {r[8]} > {limit:.1e}", flush=True)
    merge_tsv(os.path.join(work, "check.tsv"), "LA\tLB\tcenter\tprecision\tnprim\tgb\tkernel\tbatch\terror\tmax_ref\tlimit\tok\n", out, list(exes))
    print(f"check: {len(rows)} comparisons, {bad} failed", flush=True)

def phase_run(work, exes, args):
    """all instances at the same time, one per CPU; merged into work/times_<i>.tsv"""
    t0 = time.time()
    order = list(exes)
    def instance(i, cpu):
        tmp = os.path.join(work, f"times_{i}.new.tmp")
        header = "LA\tLB\tcenter\tprecision\tnprim\tgb\tkernel\tinstance\tpoints\treps\tns\n"
        with open(tmp, "w") as f:
            for n, pair in enumerate(order):
                for x in run_exe(exes[pair][i - 1], "time", args, i, cpu):
                    if x[0] == "TIME":
                        f.write("\t".join([pair[0], pair[1], CENTER[pair[2]]] + x[1:]) + "\n")
                f.flush()
                if i == 1 and ((n + 1) % 10 == 0 or n + 1 == len(order)):
                    print(f"  run: {n + 1}/{len(order)} pairs ({time.time() - t0:.0f} s)", flush=True)
        with open(tmp) as f:
            rows = [l.rstrip("\n").split("\t") for l in f]
        merge_tsv(os.path.join(work, f"times_{i}.tsv"), header, rows, order)
        os.remove(tmp)
    cpus = [int(c) for c in args.cpus.split(",")]
    with cf.ThreadPoolExecutor(max_workers=len(cpus)) as ex:
        for fut in [ex.submit(instance, i + 1, c) for i, c in enumerate(cpus)]:
            fut.result()

def read_tsv(path):
    with open(path) as f:
        return list(csv.DictReader(f, delimiter="\t"))

def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def fastest_rows(avg):
    """
    avg: {key (KEYS): (mean, sd)}. The fastest kernel per case; margin = fastest / runner-up - 1; clear: the
    difference exceeds the two standard deviations added in quadrature
    """
    cases = {}
    for k, v in avg.items():
        cases.setdefault(k[:5], []).append((v[0], v[1], k[5]))
    out = []
    for case, ks in cases.items():
        (m1, s1, n1), (m2, s2, n2) = sorted(ks, reverse=True)[:2]
        out.append(list(case) + [n1, f"{m1:.6g}", n2, f"{m1 / m2 - 1:.3f}", "yes" if m1 - m2 > (s1*s1 + s2*s2) ** 0.5 else "no"])
    return out

def phase_csv(work, pairs, args):
    ninst = len(args.cpus.split(","))
    checks = read_tsv(os.path.join(work, "check.tsv"))
    failed = {(r["LA"], r["LB"], r["nprim"], r["precision"], r["center"], r["kernel"], r["gb"]) for r in checks if r["ok"] != "yes"}
    runs = [read_tsv(os.path.join(work, f"times_{i}.tsv")) for i in range(1, ninst + 1)]
    for gb in args.gb.split(","):
        rdir = os.path.join(args.results, f"gb{gb}")
        os.makedirs(rdir, exist_ok=True)
        ips = []
        for rows in runs:
            d = {}
            for r in rows:
                key = tuple(r[c] for c in KEYS)
                if r["gb"] == gb and key + (gb,) not in failed:
                    ncart = kernel_sizes("VRR", r["LA"], r["LB"], False)[0]
                    d[key] = int(r["nprim"]) * ncart * int(r["points"]) * int(r["reps"]) / (float(r["ns"]) * 1e-9)
            ips.append(d)
        keys = [(A, B, n, prec, CENTER[sc], t) for (A, B, sc) in pairs for n in args.nprim.split(",")
                for prec in ("FP64", "FP32") for t, _ in entries((A, B, sc))]
        keys = [k for k in keys if k + (gb,) not in failed]
        missing = [k for d in ips for k in keys if k not in d]
        if missing:
            sys.exit(f"grid_suite.py: {len(missing)} results missing, e.g. {missing[0]}")
        for i, d in enumerate(ips):
            write_csv(os.path.join(rdir, f"run{i + 1}.csv"), KEYS + ["integrals_per_second"], [list(k) + [f"{d[k]:.6g}"] for k in keys])
        avg = {k: (statistics.mean(d[k] for d in ips), statistics.stdev(d[k] for d in ips) if ninst > 1 else 0.0) for k in keys}
        write_csv(os.path.join(rdir, "average.csv"), KEYS + ["integrals_per_second_mean", "integrals_per_second_sd"],
                  [list(k) + [f"{avg[k][0]:.6g}", f"{avg[k][1]:.3g}"] for k in keys])
        write_csv(os.path.join(rdir, "fastest.csv"), KEYS[:5] + ["fastest", "integrals_per_second", "runner_up", "margin", "clear"],
                  fastest_rows(avg))
        cols = ["LA", "LB", "nprim", "precision", "center", "kernel", "batch", "error", "max_ref", "limit", "ok"]
        write_csv(os.path.join(rdir, "check.csv"), cols, [[r[c] for c in cols] for r in checks if r["gb"] == gb])
        print(f"csv: {rdir} ({len(keys)} rows per run)", flush=True)

def main():
    ap = argparse.ArgumentParser(description="Every kernel on a molecular grid, integrals per second (see the top of this file)")
    ap.add_argument("--gb", default="112,128,144,160,176,192", help="grid batch sizes")
    ap.add_argument("--nprim", default="1,2,10,30", help="from 1, 2, 10, 30 (the shell pairs of grid_harness.h)")
    ap.add_argument("--cpus", default="2,8,14,20", help="one run per CPU, all at the same time (default: one core on each of the four CCDs)")
    ap.add_argument("--lmax-diff", type=int, default=8)
    ap.add_argument("--lmax-same", type=int, default=12)
    ap.add_argument("--kernels", default=None, help="pairs A:B:same,... instead of all, e.g. D:SP:0,G:G:1")
    ap.add_argument("--min-ms", type=float, default=50, help="shortest timing of a kernel; shorter ones repeat their calls (default 50)")
    ap.add_argument("--cxx", default="g++")
    ap.add_argument("--flags", default=DEFAULT_FLAGS)
    ap.add_argument("--grid", default=GRID)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 4))
    ap.add_argument("--phases", default="gen,build,check,run,csv")
    ap.add_argument("--types", default="main", help=f"kernel types (comma list from {', '.join(ALL_TYPES)}) or a set: "
                    + "; ".join(f"{k} = {v}" for k, v in TYPE_SETS.items()))
    ap.add_argument("--work", default=os.path.join(BENCH_DIR, "grid_work", "simp"), help="work directory (sources, objects, raw timings)")
    ap.add_argument("--results", default=os.path.join(BENCH_DIR, "results", "zen5", "simplified"))
    args = ap.parse_args()
    TYPES.update((t, ALL_TYPES[t]) for t in TYPE_SETS.get(args.types, args.types).split(","))
    args.work, args.results, args.grid = map(os.path.abspath, (args.work, args.results, args.grid))
    if args.kernels:
        pairs = [(a, b, s == "1") for a, b, s in (k.split(":") for k in args.kernels.split(","))]
    else:
        pairs = all_pairs(args.lmax_diff, False) + all_pairs(args.lmax_same, True)
    phases = args.phases.split(",")
    os.makedirs(args.work, exist_ok=True)
    print(f"{len(pairs)} pairs, {sum(len(entries(p)) for p in pairs)} kernels; work dir {args.work}", flush=True)
    if "gen" in phases:
        phase_gen(args.work, pairs, args.jobs)
    if set(phases) & {"build", "check", "run"}:
        exes = phase_build(args.work, pairs, args.cxx, args.flags, len(args.cpus.split(",")), args.jobs)
    if "check" in phases:
        phase_check(args.work, exes, args)
    if "run" in phases:
        phase_run(args.work, exes, args)
    if "csv" in phases:
        phase_csv(args.work, pairs, args)

if __name__ == "__main__":
    main()
