#
#   Full sweep: every VRR / HRR kernel (same and different center) with LA + LB <= --lmax, timed
#   against the original generator (EXPERIMENTAL, see bench/README.md).
#
#   python bench/sweep.py --variants orig,ng --cxx g++,clang++ --cpu 5 --out /path/to/workdir
#
#   Phases (all run by default, each one is cached / skipped when already done):
#     gen    generate every variant's kernels, one subprocess per kernel (--jobs in parallel)
#     build  compile every variant's kernel as its own translation unit (as in production, so the
#            timing harness cannot inline a kernel into its caller), plus a long double reference
#            TU and one timing harness per kernel, for each compiler in --cxx
#     run    run the timing binaries one at a time, pinned with taskset to the hardware thread --cpu
#
#   Build and run never overlap, so compilation cannot disturb the timings. Each binary checks every
#   variant on one batch of --gb points against a long double reference (computed by --ref-variant,
#   compiled without fast-math) with NaN-prefilled outputs, then times each variant on --points grid
#   points (default 128064) in sub-batches of --gb (default 192; rounds 1-4 used 128) with distinct inputs per sub-batch
#   (one warm-up pass, one timed pass). This is repeated --repeats times (default 5), each in a
#   separate run with a different code / data layout. Results: <out>/results_<compiler>.tsv;
#   bench/summarize.py reports mean and standard deviation over the repeats.
#

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import time

from common import (GENERATOR_FILES, REPO_DIR, export_generator, generate_command, has_hrr, kernel_name, kernel_sizes,
                    pure_transform_cpp)

# variant -> (generator source: git commit or None for the working tree, generator kwargs)
VARIANTS = {
    "orig":       ("f15df00", {}),                                       # original generator (main)
    "ng1":        ("6443db9", {}),                                       # round 1 (recurrence DAG)
    "ng2":        ("06e78a7", {}),                                       # round 2 (as committed)
    "ng3":        ("5333338", {}),                                       # round 3 (as committed)
    "ng":         (None, {}),                                            # working tree, defaults
    "ng_alg":     (None, {"store_order": "end", "tile_bytes": None}),    # round 2 recurrences only
    "ng_untiled": (None, {"tile_bytes": None}),                          # + statement order, no tiling
    "ng_greedy":  (None, {"store_order": "greedy"}),                     # greedy order for every body
    "ng_shg":     (None, {"method": "shg"}),                             # same-center kernels: method 'shg'
    "ng_path":    (None, {"path_search": True}),                         # searched recursion paths (round 4)
    "ng_nopath":  (None, {"path_search": False}),                        # round 3 paths (round 4 default: stored plans)
    "ng_hrrorder": (None, {"hrr_store_order": "auto"}),                  # HRR step ordered by the store_order rule
    "ng_end":     (None, {"store_order": "end"}),
    "ng_asap":    (None, {"store_order": "asap"}),
    "ng_cse":     (None, {"method": "cse"}),
    "ng_dag":     (None, {"method": "dag"}),
    "ng_tile8k":  (None, {"tile_bytes": 8192}),
    "ng_tile32k": (None, {"tile_bytes": 32768}),
    # PURE kernels (round 5, --kinds PURE); their binaries also time the Cartesian VRR / HRR kernels of
    # --cart-variants on the same pair
    "pure":       (None, {}),                                            # defaults
    "pure_ops":   (None, {"frame": "ops"}),                              # frames chosen by operation count only
    "pure_r5":    (None, {"method": "hgp,path"}),                        # the round 5 prototype's structures (no 'sep')
    "pure_hgp":   (None, {"method": "hgp"}),
    "pure_sep":   (None, {"method": "sep"}),
    "pure_orig":  (None, {"frame": "orig"}),
    "pure_z":     (None, {"frame": "z"}),
    "pure_zy":    (None, {"frame": "zy"}),
}

def is_pure_variant(v):
    return v.startswith("pure")

SHELLS = "SPDFGHIJK"   # multishells.py naming: J = 7, K = 8

DEFAULT_FLAGS = "-std=c++11 -O3 -march=native -ffast-math -fopenmp-simd"   # as in the paper (GCC 15.2.1)
REF_FLAGS = "-std=c++11 -O1"

INPUTS_H = r'''
#ifndef SWEEP_INPUTS_H
#define SWEEP_INPUTS_H
#include <vector>
#include <random>
#include <new>
#include <cstdlib>
#include <cstddef>
#include <cmath>
// 64-byte aligned storage (one cache line / one 512-bit vector). Each allocation is shifted by a
// multiple of 64 bytes (< 4 KB) chosen from the layout seed, so that the relative placement of the
// buffers (and their L1 set mapping) differs between layouts.
extern unsigned g_layout_seed;
extern unsigned g_alloc_count;
template <typename T> struct AlignedAlloc {
  typedef T value_type;
  AlignedAlloc() {}
  template <typename U> AlignedAlloc(const AlignedAlloc<U>&) {}
  T* allocate(std::size_t n) {
    const std::size_t off = 64 + 64 * ((g_layout_seed * 37u + g_alloc_count++ * 11u) % 63u);
    void* p = 0; if (posix_memalign(&p, 4096, n*sizeof(T) + off + 64)) throw std::bad_alloc();
    char* q = (char*)p + off; ((void**)q)[-1] = p;    // remember the block for free()
    return (T*)q;
  }
  void deallocate(T* p, std::size_t) { std::free(((void**)p)[-1]); }
};
template <typename T, typename U> bool operator==(const AlignedAlloc<T>&, const AlignedAlloc<U>&) { return true; }
template <typename T, typename U> bool operator!=(const AlignedAlloc<T>&, const AlignedAlloc<U>&) { return false; }
template <typename T> using avec = std::vector<T, AlignedAlloc<T> >;

template <typename T> struct Inputs {
  avec<T> boys, p, PGx, PGy, PGz, PAx, PAy, PAz, ratios; T ABx, ABy, ABz;
};
// random values in realistic ranges (same as bench/common.py)
template <typename T> Inputs<T> make_inputs(int nprim, int gb, int Nmax, int nrat, unsigned seed, bool same_center = false) {
  std::mt19937 rng(seed); std::uniform_real_distribution<double> u(0, 1);
  Inputs<T> in;
  in.boys.resize((std::size_t)nprim*(Nmax+1)*gb); in.p.resize(nprim);
  in.PGx.resize((std::size_t)nprim*gb); in.PGy = in.PGx; in.PGz = in.PGx;
  in.PAx.resize(nprim); in.PAy = in.PAx; in.PAz = in.PAx;
  in.ratios.resize((std::size_t)nprim*(nrat > 0 ? nrat : 1));
  for (auto& x : in.boys) x = T(0.1 + 0.9*u(rng));
  for (auto& x : in.p) x = T(0.5 + 5*u(rng));
  for (auto* v : {&in.PGx, &in.PGy, &in.PGz}) for (auto& x : *v) x = T(4*u(rng) - 2);
  if (same_center)   // A = B: P = A for every primitive, so all primitives share P - G
    for (auto* v : {&in.PGx, &in.PGy, &in.PGz})
      for (int k = 1; k < nprim; ++k) for (int g = 0; g < gb; ++g) (*v)[(std::size_t)k*gb + g] = (*v)[g];
  for (auto* v : {&in.PAx, &in.PAy, &in.PAz}) for (auto& x : *v) x = T(2*u(rng) - 1);
  for (auto& x : in.ratios) x = T(0.2 + 1.8*u(rng));
  in.ABx = T(0.7); in.ABy = T(-0.4); in.ABz = T(0.3);
  return in;
}
// as make_inputs, but geometrically consistent (PURE kernels): P - A = -t AB per primitive, P - G of
// primitive k = P - G of primitive 0 + (P_k - P_0)
template <typename T> Inputs<T> make_consistent_inputs(int nprim, int gb, int Nmax, int nrat, unsigned seed, bool same_center = false) {
  Inputs<T> in = make_inputs<T>(nprim, gb, Nmax, nrat, seed, same_center);
  std::mt19937 rng(seed + 99); std::uniform_real_distribution<double> u(0, 1);
  for (int k = 0; k < nprim; ++k) {
    const double t = same_center ? 0.0 : 0.05 + 0.9*u(rng);
    in.PAx[k] = T(-t*in.ABx); in.PAy[k] = T(-t*in.ABy); in.PAz[k] = T(-t*in.ABz);
  }
  for (int k = 1; k < nprim; ++k) for (int g = 0; g < gb; ++g) {
    const std::size_t d = (std::size_t)k*gb + g;
    in.PGx[d] = in.PGx[g] + (in.PAx[k] - in.PAx[0]);
    in.PGy[d] = in.PGy[g] + (in.PAy[k] - in.PAy[0]);
    in.PGz[d] = in.PGz[g] + (in.PAz[k] - in.PAz[0]);
  }
  return in;
}
template <typename U, typename T> avec<U> convert_vec(const avec<T>& v) { return avec<U>(v.begin(), v.end()); }
template <typename U, typename T> Inputs<U> convert(const Inputs<T>& in) {
  Inputs<U> o;
  o.boys = convert_vec<U>(in.boys); o.p = convert_vec<U>(in.p);
  o.PGx = convert_vec<U>(in.PGx); o.PGy = convert_vec<U>(in.PGy); o.PGz = convert_vec<U>(in.PGz);
  o.PAx = convert_vec<U>(in.PAx); o.PAy = convert_vec<U>(in.PAy); o.PAz = convert_vec<U>(in.PAz);
  o.ratios = convert_vec<U>(in.ratios); o.ABx = in.ABx; o.ABy = in.ABy; o.ABz = in.ABz;
  return o;
}

// Boys functions F_0..F_Nmax(T) in long double: series + downward recursion for T < 50,
// asymptotic F_0 + upward recursion (stable there) for T >= 50
inline void boys_ld(int Nmax, long double T, long double* F) {
  const long double eT = std::exp(-T);
  if (T < 50) {
    const int Ntop = Nmax + 12;               // start a little higher; downward recursion is stable
    long double term = 1.0L / (2*Ntop + 1), sum = term;
    for (int k = 1; k < 100000; ++k) { term *= 2*T / (2*Ntop + 2*k + 1); sum += term; if (term < 1e-22L*sum) break; }
    long double f = eT * sum;
    for (int n = Ntop - 1; n >= 0; --n) { f = (2*T*f + eT) / (2*n + 1); if (n <= Nmax) F[n] = f; }
  } else {
    F[0] = 0.5L * std::sqrt(3.14159265358979323846264338327950288L / T);
    for (int n = 0; n < Nmax; ++n) F[n+1] = ((2*n + 1)*F[n] - eT) / (2*T);
  }
}

// Physically consistent inputs: shells on A = 0 and B = A - AB (|AB| = ab_len), random exponents
// 0.1..20 per primitive, grid points in a box around the pair; P = (aA + bB)/p, PA = P - A,
// PG = P - G, scaled_boys_N = 2 pi / p exp(-ab/p |AB|^2) F_N(p |PG|^2) (contraction ratios random)
template <typename T> Inputs<T> make_phys_inputs(int nprim, int gb, int Nmax, int nrat, unsigned seed, double ab_len,
                                                 bool same_center = false) {
  if (same_center) ab_len = 0;   // A = B, so P = A for every primitive
  std::mt19937 rng(seed); std::uniform_real_distribution<double> u(0, 1);
  Inputs<T> in;
  in.boys.resize((std::size_t)nprim*(Nmax+1)*gb); in.p.resize(nprim);
  in.PGx.resize((std::size_t)nprim*gb); in.PGy = in.PGx; in.PGz = in.PGx;
  in.PAx.resize(nprim); in.PAy = in.PAx; in.PAz = in.PAx;
  in.ratios.resize((std::size_t)nprim*(nrat > 0 ? nrat : 1));
  for (auto& x : in.ratios) x = T(0.2 + 1.8*u(rng));
  const double ux = 0.48, uy = -0.6, uz = 0.64;          // unit vector
  const double AB[3] = {ab_len*ux, ab_len*uy, ab_len*uz};
  in.ABx = T(AB[0]); in.ABy = T(AB[1]); in.ABz = T(AB[2]);
  const double B[3] = {-(double)in.ABx, -(double)in.ABy, -(double)in.ABz};   // A = 0
  std::vector<double> G((std::size_t)3*gb);
  for (auto& x : G) x = -2.5 + 5.0*u(rng);
  for (int g = 0; g < gb; ++g) for (int c = 0; c < 3; ++c) G[3*g + c] += 0.5*B[c];
  std::vector<long double> F(Nmax + 1);
  for (int k = 0; k < nprim; ++k) {
    const double a = std::pow(10.0, -1.0 + 2.3*u(rng)), b = std::pow(10.0, -1.0 + 2.3*u(rng)), p = a + b;
    const double P[3] = {b*B[0]/p, b*B[1]/p, b*B[2]/p};
    in.p[k] = T(p); in.PAx[k] = T(P[0]); in.PAy[k] = T(P[1]); in.PAz[k] = T(P[2]);
    const long double pref = 2*3.14159265358979323846L/p * std::exp(-(long double)a*b/p*(AB[0]*AB[0] + AB[1]*AB[1] + AB[2]*AB[2]));
    for (int g = 0; g < gb; ++g) {
      const double d[3] = {P[0] - G[3*g], P[1] - G[3*g+1], P[2] - G[3*g+2]};
      in.PGx[(std::size_t)k*gb + g] = T(d[0]); in.PGy[(std::size_t)k*gb + g] = T(d[1]); in.PGz[(std::size_t)k*gb + g] = T(d[2]);
      boys_ld(Nmax, (long double)p*(d[0]*d[0] + d[1]*d[1] + d[2]*d[2]), F.data());
      for (int n = 0; n <= Nmax; ++n) in.boys[((std::size_t)k*(Nmax+1) + n)*gb + g] = T(pref*F[n]);
    }
  }
  return in;
}
#endif
'''

def all_kernels(lmax, kinds, centers):
    out = []
    for kind in kinds:
        for sc in centers:
            for LA in range(lmax + 1):
                for LB in range(lmax + 1 - LA):
                    if kind == "HRR" and (LA == 0 or LB == 0):
                        continue
                    if kind == "PURE" and LA + LB == 0:
                        continue
                    out.append((kind, SHELLS[LA], SHELLS[LB], sc))
    return out

def call_expr(ns, kernel, out, base, inp, ptrs=False):
    """C++ call of a generated kernel; out / base are pointers, inp an Inputs<> lvalue (or a Ptrs<> if ptrs)"""
    kind, A, B, sc = kernel
    nrat = kernel_sizes(*kernel)[3]
    d = "" if ptrs else ".data()"
    s = f"{ns}::{kernel_name(*kernel)}<T>({out}, "
    if kind == "HRR":
        s += f"{base}, "
    s += f"{inp}.boys{d}, {inp}.p{d}, {inp}.PGx{d}, {inp}.PGy{d}, {inp}.PGz{d}, "
    if not sc:
        s += f"{inp}.PAx{d}, {inp}.PAy{d}, {inp}.PAz{d}, {inp}.ABx, {inp}.ABy, {inp}.ABz, "
    if nrat > 0:
        s += f"{inp}.ratios{d}, "
    return s + "nprim, gb)"

def file_hash(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
    return h.hexdigest()[:12]

def generator_dir(work, variant):
    """directory holding this variant's generator sources (exported from git, or the working tree)"""
    commit, _ = VARIANTS[variant]
    if commit is None:
        return REPO_DIR
    d = os.path.join(work, "generators", commit)
    if not os.path.exists(os.path.join(d, ".ok")):
        export_generator(commit, d)
        open(os.path.join(d, ".ok"), "w").close()
    return d

def variant_src_dir(work, variant):
    """generated sources live in a directory keyed by the generator's content and kwargs"""
    gdir = generator_dir(work, variant)
    parts = []
    for fname in GENERATOR_FILES:
        path = os.path.join(gdir, fname)
        if os.path.exists(path):
            with open(path, "rb") as f:
                parts.append(fname.encode() + f.read())
    key = file_hash(*parts, json.dumps(VARIANTS[variant][1], sort_keys=True))
    return gdir, os.path.join(work, "src", f"{variant}-{key}")

def cost_order(kernel):
    kind, A, B, sc = kernel
    return -(SHELLS.index(A) + SHELLS.index(B)) * 2 - (0 if sc else 1)

def run_pool(tasks, jobs, label):
    """tasks: list of (description, argv, cwd or None). Runs in parallel, exits on failure."""
    if not tasks:
        return
    t0, done = time.time(), 0
    with cf.ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = {ex.submit(subprocess.run, argv, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True): desc
                for desc, argv, cwd in tasks}
        for fut in cf.as_completed(futs):
            r = fut.result()
            done += 1
            if r.returncode != 0:
                ex.shutdown(cancel_futures=True)
                sys.exit(f"sweep.py: {label} failed for {futs[fut]}:\n{r.stdout[-4000:]}")
            if done % 25 == 0 or done == len(tasks):
                print(f"  {label}: {done}/{len(tasks)} ({time.time() - t0:.0f} s)", flush=True)

def companions(kernel):
    """the Cartesian kernels timed with a PURE kernel (VRR, and HRR if the pair has an HRR)"""
    _, A, B, sc = kernel
    return [(kind, A, B, sc) for kind in ("VRR", "HRR") if has_hrr(kind, A, B)]

def gen_pairs(variants, cart_variants, ref_variant, kernels):
    """{variant: [kernels]} to generate: VRR / HRR kernels with the Cartesian variants and the reference,
    PURE kernels with the pure variants, plus their Cartesian companions and reference VRR kernel"""
    out = {}
    for k in kernels:
        if k[0] == "PURE":
            for v in variants:
                if is_pure_variant(v):
                    out.setdefault(v, []).append(k)
            for cv in cart_variants:
                out.setdefault(cv, []).extend(companions(k))
            out.setdefault(ref_variant, []).append(("VRR",) + k[1:])
        else:
            for v in [v for v in variants if not is_pure_variant(v)] + [ref_variant]:
                out.setdefault(v, []).append(k)
    return {v: sorted(set(ks)) for v, ks in out.items()}

def phase_gen(work, pairs, jobs):
    tasks = []
    for v, kernels in sorted(pairs.items()):
        gdir, sdir = variant_src_dir(work, v)
        os.makedirs(sdir, exist_ok=True)
        for k in sorted(kernels, key=cost_order):
            fn = kernel_name(*k)
            if os.path.exists(os.path.join(sdir, fn + ".ok")):
                continue
            # generate, then stamp (a killed run leaves no stamp and is regenerated)
            gen = " ".join(shlex.quote(a) for a in generate_command(gdir, sdir, [k], VARIANTS[v][1]))
            argv = ["sh", "-c", f"{gen} && touch {shlex.quote(os.path.join(sdir, fn + '.ok'))}"]
            tasks.append((f"{v} {fn}", argv, None))
    # the original generator is by far the slowest: start the expensive kernels first
    tasks.sort(key=lambda t: 0 if t[0].startswith("orig") else 1)
    print(f"gen: {len(tasks)} kernels to generate", flush=True)
    run_pool(tasks, jobs, "gen")
    for v, kernels in pairs.items():
        sdir = variant_src_dir(work, v)[1]
        for k in kernels:
            if k[0] != "PURE":
                fix_undeclared_PA(os.path.join(sdir, kernel_name(*k) + ".C"))

def fix_undeclared_PA(path):
    """
    The original generator emits `const T PBx = PAx + ABx;` without declaring PAx when LAmax == 0
    (different-center VRR S|X kernels), which does not compile. Patch the generated source minimally
    (PAx -> v_PAx[prim]) so the original algorithm can still be timed. Idempotent.
    """
    with open(path) as f:
        src = f.read()
    if "const T PBx = PAx + ABx;" not in src or "const T PAx" in src:
        return
    for c in "xyz":
        src = src.replace(f"const T PB{c} = PA{c} + AB{c};", f"const T PB{c} = v_PA{c}[prim] + AB{c};  // patched by bench/sweep.py")
    with open(path, "w") as f:
        f.write(src)

def write_if_changed(path, text):
    if os.path.exists(path):
        with open(path) as f:
            if f.read() == text:
                return False
    with open(path, "w") as f:
        f.write(text)
    return True

def phase_build(work, variants, kernels, cxx, flags, ref_variant, jobs, cart_variants=()):
    tag = f"{os.path.basename(cxx)}-{file_hash(cxx, flags, REF_FLAGS)}"
    bdir = os.path.join(work, "build", tag)
    os.makedirs(bdir, exist_ok=True)
    write_if_changed(os.path.join(bdir, "flags.txt"), f"{cxx} {flags}\nref: {cxx} {REF_FLAGS}\n")
    write_if_changed(os.path.join(work, "sweep_inputs.h"), INPUTS_H)
    srcdirs = {v: variant_src_dir(work, v)[1] for v in set(variants) | {ref_variant} | set(cart_variants)}
    compile_tasks, link_tasks, exes = [], [], []
    for k in sorted(kernels, key=cost_order):
        fn = kernel_name(*k)
        kind, A, B, sc = k
        nci, nbase, Nmax, nrat = kernel_sizes(*k)
        objs = []
        if kind == "PURE":
            entries = [(v, k) for v in variants if is_pure_variant(v)] + [(cv, c) for cv in cart_variants for c in companions(k)]
        else:
            entries = [(v, k) for v in variants if not is_pure_variant(v)]
        # one TU per variant (namespace-wrapped so the variants can be linked together)
        for v, kk in entries:
            src = os.path.join(srcdirs[v], kernel_name(*kk) + ".C")
            cpp = os.path.join(bdir, f"{v}__{kernel_name(*kk)}.cpp")
            obj = cpp[:-4] + ".o"
            write_if_changed(cpp, f'namespace {v} {{\n#include "{src}"\n}}\n')
            objs.append(obj)
            if not (os.path.exists(obj) and os.path.getmtime(obj) >= max(os.path.getmtime(src), os.path.getmtime(cpp))):
                compile_tasks.append((f"{v} {fn}", [cxx] + flags.split() + ["-c", cpp, "-o", obj], None))
        # long double reference (PURE kernels: the reference VRR kernel, transformed exactly)
        if kind == "PURE":
            kv = ("VRR",) + k[1:]
            src = os.path.join(srcdirs[ref_variant], kernel_name(*kv) + ".C")
            cpp = os.path.join(bdir, f"ref__{fn}.cpp")
            write_if_changed(cpp, f'#include "{work}/sweep_inputs.h"\nnamespace ref {{\n#include "{src}"\n}}\n'
                                  + pure_transform_cpp(A, B, "to_pure") +
                                  f"typedef long double T;\n"
                                  f"void ref_call(Inputs<T>& in, T* out, T* pout, int nprim, int gb) {{ {call_expr('ref', kv, 'out', 'base', 'in')}; "
                                  f"to_pure(out, pout, gb); }}\n")
        else:
            src = os.path.join(srcdirs[ref_variant], fn + ".C")
            cpp = os.path.join(bdir, f"ref__{fn}.cpp")
            write_if_changed(cpp, f'#include "{work}/sweep_inputs.h"\nnamespace ref {{\n#include "{src}"\n}}\n'
                                  f"typedef long double T;\n"
                                  f"void ref_call(Inputs<T>& in, T* out, T* base, int nprim, int gb) {{ {call_expr('ref', k, 'out', 'base', 'in')}; }}\n")
        obj = cpp[:-4] + ".o"
        objs.append(obj)
        if not (os.path.exists(obj) and os.path.getmtime(obj) >= max(os.path.getmtime(src), os.path.getmtime(cpp))):
            compile_tasks.append((f"ref {fn}", [cxx] + REF_FLAGS.split() + ["-c", cpp, "-o", obj], None))
        # timing harness
        cpp = os.path.join(bdir, f"bench__{fn}.cpp")
        exe = os.path.join(bdir, f"bench__{fn}")
        changed = write_if_changed(cpp, harness_source(work, k, entries, srcdirs))
        hobj = cpp[:-4] + ".o"
        if changed or not os.path.exists(hobj):
            compile_tasks.append((f"harness {fn}", [cxx] + flags.split() + ["-c", cpp, "-o", hobj], None))
        link_tasks.append((f"link {fn}", [cxx] + flags.split() + [hobj] + objs + ["-o", exe], None))
        exes.append((k, exe, [cxx] + flags.split(), hobj, objs))
    print(f"build [{cxx}]: {len(compile_tasks)} translation units to compile ({bdir})", flush=True)
    run_pool(compile_tasks, jobs, f"compile {os.path.basename(cxx)}")
    run_pool(link_tasks, jobs, f"link {os.path.basename(cxx)}")
    return tag, exes

def harness_source(work, kernel, entries, srcdirs):
    """
    timing / accuracy harness of one kernel. entries: [(variant, kernel)], usually the kernel itself
    with every variant; a PURE kernel also has its Cartesian companions (named '<variant>:VRR' / ':HRR'
    in the results), checked against the Cartesian reference, the PURE variants against its exact
    transform to pure functions
    """
    kind, A, B, sc = kernel
    fn = kernel_name(*kernel)
    npure = kernel_sizes(*kernel)[0] if kind == "PURE" else 0
    nci = kernel_sizes("VRR", A, B, sc)[0] if kind == "PURE" else kernel_sizes(*kernel)[0]
    nbase = max([kernel_sizes(*kk)[1] for _, kk in entries] + [0])
    Nmax, nrat = kernel_sizes(*kernel)[2:]
    nv = len(entries)
    names = [v if kk == kernel else f"{v}:{kk[0]}" for v, kk in entries]
    s = [f'#include "{work}/sweep_inputs.h"', "#include <chrono>", "#include <cstdio>", "#include <cmath>",
         "#include <algorithm>", "#include <limits>"]
    for v, kk in entries:
        f = kernel_name(*kk)
        s.append(f'namespace {v} {{\n#include "{os.path.join(srcdirs[v], f + ".h")}"\n}}\n#undef SNK_{f}')
    s.append("void ref_call(Inputs<long double>& in, long double* out, long double* pout, int nprim, int gb);")
    s.append(f"static const char* NAMES[{nv}] = {{" + ", ".join(f'"{n}"' for n in names) + "};")
    s.append(f"static const bool IS_PURE[{nv}] = {{" + ", ".join("true" if kk[0] == "PURE" else "false" for _, kk in entries) + "};")
    s.append(f"static const bool PURE_KERNEL = {'true' if kind == 'PURE' else 'false'};")
    # PURE binaries: the Cartesian companions are checked after an exact transform to pure functions
    # (the accuracy a host that transforms the Cartesian integrals gets)
    s.append(pure_transform_cpp(A, B, "to_pure_h") if kind == "PURE" else
             "static void to_pure_h(const long double*, long double*, int) {}")
    s.append(f"static const bool SAME_CENTER = {'true' if sc else 'false'};")
    s.append(r"""
template <typename T> struct Ptrs { const T *boys, *p, *PGx, *PGy, *PGz, *PAx, *PAy, *PAz, *ratios; T ABx, ABy, ABz; };
template <typename T> Ptrs<T> ptrs_of(const Inputs<T>& in) {
  Ptrs<T> q = { in.boys.data(), in.p.data(), in.PGx.data(), in.PGy.data(), in.PGz.data(),
                in.PAx.data(), in.PAy.data(), in.PAz.data(), in.ratios.data(), in.ABx, in.ABy, in.ABz };
  return q;
}
// xorshift64: fast filling of the (large) timing inputs
struct FastRng {
  unsigned long long s;
  explicit FastRng(unsigned long long seed) : s(seed * 0x9E3779B97F4A7C15ull + 1) {}
  double u() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (double)(s >> 11) * (1.0 / 9007199254740992.0); }
};""")
    s.append("template <typename T> void call(int k, T* out, T* base, const Ptrs<T>& in, int nprim, int gb) {")
    s.append("  switch (k) {")
    for i, (v, kk) in enumerate(entries):
        s.append(f"    case {i}: {call_expr(v, kk, 'out', 'base', 'in', ptrs=True)}; break;")
    s.append("  }\n}")
    s.append(r'''
static double now_ns() { return std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
template <typename T> void run(const char* tname, int nprim, int gb, int nsub, int rep, int passes) {
  const int NV = %(nv)d, NCI = %(nci)d, NPURE = %(npure)d, NBASE = %(nbase)d, NMAX = %(Nmax)d;
  avec<T> out((std::size_t)std::max(NCI, NPURE)*gb), base((std::size_t)std::max(NBASE, 1)*gb);
  // accuracy, on one batch of gb points: max |out - ref| / max |ref| against the long double reference
  // (same T-rounded inputs), outputs pre-filled with NaN; on random inputs and on physically consistent
  // ones (|AB| = 2.5 bohr, or $SNK_AB_LEN). PURE binaries: the random inputs are geometrically
  // consistent (P - A parallel to AB, as the PURE kernels assume), and the PURE variants are checked
  // against the exact transform of the reference
  double err[NV], errp[NV];
  Inputs<T> in = PURE_KERNEL ? make_consistent_inputs<T>(nprim, gb, NMAX, %(nrat)d, 1000u + nprim, SAME_CENTER)
                             : make_inputs<T>(nprim, gb, NMAX, %(nrat)d, 1000u + nprim, SAME_CENTER);
  const char* abenv = std::getenv("SNK_AB_LEN");   // |AB| (bohr) of the physical inputs, default 2.5
  Inputs<T> inp = make_phys_inputs<T>(nprim, gb, NMAX, %(nrat)d, 2000u + nprim, abenv ? std::atof(abenv) : 2.5, SAME_CENTER);
  for (int set = 0; set < 2; ++set) {
    Inputs<T>& x = set == 0 ? in : inp;
    Inputs<long double> xl = convert<long double>(x);
    avec<long double> ref((std::size_t)NCI*gb), refp((std::size_t)std::max(std::max(NPURE, NBASE), 1)*gb, 0.0L);   // pure reference, or the reference's HRR base buffer
    ref_call(xl, ref.data(), refp.data(), nprim, gb);
    long double refmax = 0, refmaxp = 0;
    for (std::size_t i = 0; i < ref.size(); ++i) refmax = std::max(refmax, std::fabs(ref[i]));
    for (std::size_t i = 0; i < (std::size_t)NPURE*gb; ++i) refmaxp = std::max(refmaxp, std::fabs(refp[i]));
    for (int k = 0; k < NV; ++k) {
      std::fill(out.begin(), out.end(), std::numeric_limits<T>::quiet_NaN());
      std::fill(base.begin(), base.end(), std::numeric_limits<T>::quiet_NaN());
      call<T>(k, out.data(), base.data(), ptrs_of(x), nprim, gb);
      long double e = 0; bool finite = true;
      if (PURE_KERNEL && !IS_PURE[k]) {   // Cartesian companion: exact transform, then against the pure reference
        avec<long double> cl((std::size_t)NCI*gb), pl((std::size_t)NPURE*gb);
        for (std::size_t i = 0; i < cl.size(); ++i) { if (!std::isfinite(out[i])) finite = false; cl[i] = out[i]; }
        to_pure_h(cl.data(), pl.data(), gb);
        for (std::size_t i = 0; i < pl.size(); ++i) e = std::max(e, std::fabs(pl[i] - refp[i]));
        (set == 0 ? err : errp)[k] = finite ? (double)(e/refmaxp) : INFINITY;
        continue;
      }
      const avec<long double>& r = IS_PURE[k] ? refp : ref;
      const std::size_t nout = (std::size_t)(IS_PURE[k] ? NPURE : NCI)*gb;
      for (std::size_t i = 0; i < nout; ++i) { if (!std::isfinite(out[i])) finite = false; e = std::max(e, std::fabs((long double)out[i] - r[i])); }
      (set == 0 ? err : errp)[k] = finite ? (double)(e/(IS_PURE[k] ? refmaxp : refmax)) : INFINITY;
    }
  }
  // timing: nsub sub-batches of gb points, each with its own grid inputs (Boys values, P - G); the
  // per-primitive scalars are shared; the output buffers are reused (consumed per sub-batch in the
  // host code). Per variant one warm-up pass, then `passes` timed passes over all nsub*gb points
  // (longer timings with the same input footprint). The variant order rotates with the repeat index.
  const std::size_t nbo = (std::size_t)nprim*(NMAX + 1)*gb, npg = (std::size_t)nprim*gb;
  avec<T> boys(nsub*nbo), PGx(nsub*npg), PGy(nsub*npg), PGz(nsub*npg);
  FastRng rng(7777u + 131u*nprim + rep);
  for (std::size_t i = 0; i < boys.size(); ++i) boys[i] = T(0.1 + 0.9*rng.u());
  for (std::size_t i = 0; i < PGx.size(); ++i) { PGx[i] = T(4*rng.u() - 2); PGy[i] = T(4*rng.u() - 2); PGz[i] = T(4*rng.u() - 2); }
  if (SAME_CENTER)   // A = B: all primitives share P - G
    for (int s = 0; s < nsub; ++s) for (int k = 1; k < nprim; ++k) for (int g = 0; g < gb; ++g) {
      const std::size_t d = s*npg + (std::size_t)k*gb + g, o = s*npg + g;
      PGx[d] = PGx[o]; PGy[d] = PGy[o]; PGz[d] = PGz[o];
    }
  Ptrs<T> q = ptrs_of(in);
  double tns[NV];
  for (int j = 0; j < NV; ++j) {
    const int k = (j + rep) %% NV;
    for (int pass = 0; pass < 2; ++pass) {
      const double a = now_ns();
      for (int r = 0; r < (pass == 0 ? 1 : passes); ++r)
        for (int s = 0; s < nsub; ++s) {
          q.boys = &boys[s*nbo]; q.PGx = &PGx[s*npg]; q.PGy = &PGy[s*npg]; q.PGz = &PGz[s*npg];
          call<T>(k, out.data(), base.data(), q, nprim, gb);
          asm volatile("" ::: "memory");
        }
      tns[k] = now_ns() - a;   // pass 0 (warm-up) is overwritten
    }
  }
  for (int k = 0; k < NV; ++k)
    std::printf("%(fn)s\t%%s\t%%d\t%%d\t%%d\t%%s\t%%d\t%%.0f\t%%.3e\t%%.3e\n", tname, nprim, gb, nsub*gb*passes, NAMES[k], rep, tns[k], err[k], errp[k]);
  std::fflush(stdout);
}
unsigned g_layout_seed = 0, g_alloc_count = 0;
template <typename F> void with_stack_offset(unsigned bytes, F f) {
  volatile char* pad = (volatile char*)__builtin_alloca(bytes + 64); pad[0] = 0;   // shifts every frame below
  f();
  pad[bytes] = 0;
}
int main(int argc, char** argv) {
  // usage: bench nprim_list gb points repeat [passes]   (nprim_list comma separated; points: distinct
  // grid points, in sub-batches of gb; repeat: index of this run, also the layout seed; passes: timed
  // passes over the points, default 1)
  std::vector<int> nprims;
  for (char* p = argv[1]; *p; ) { nprims.push_back((int)std::strtol(p, &p, 10)); if (*p == ',') ++p; }
  const int gb = std::atoi(argv[2]), nsub = std::max(1, std::atoi(argv[3]) / gb), rep = std::atoi(argv[4]);
  const int passes = argc > 5 ? std::max(1, std::atoi(argv[5])) : 1;
  g_layout_seed = (unsigned)rep;
  with_stack_offset(64 * ((g_layout_seed * 23u) %% 64u), [&]() {
    for (int nprim : nprims) {
      run<double>("double", nprim, gb, nsub, rep, passes);
      run<float>("float", nprim, gb, nsub, rep, passes);
    }
  });
}
''' % dict(nv=nv, nci=nci, npure=npure, nbase=nbase, Nmax=Nmax, nrat=nrat, fn=fn))
    return "\n".join(s) + "\n"

PAD_BYTES = [16 * m for m in (1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233)]   # 16 B .. 3.7 KB

def padding_objects(work, cxx):
    """objects holding only a block of nops of each size in PAD_BYTES (static function: no symbol clashes)"""
    pdir = os.path.join(work, "pads", os.path.basename(cxx))
    os.makedirs(pdir, exist_ok=True)
    out = []
    for n in PAD_BYTES:
        obj = os.path.join(pdir, f"pad{n}.o")
        if not os.path.exists(obj):
            src = os.path.join(pdir, f"pad{n}.cpp")
            with open(src, "w") as f:
                f.write(f'__attribute__((used)) static void snk_pad() {{ asm volatile(".skip {n - 1}, 0x90"); }}\n')
            subprocess.check_call([cxx, "-O0", "-c", src, "-o", obj])
        out.append(obj)
    return out

def phase_run(work, tag, exes, cxx, flags, cpu, nprims, gb, points, repeats, fixed_layout=False, passes=1, suffix=""):
    """
    Each binary runs `repeats` times, each run timing every variant once on `points` grid points
    (sub-batches of gb), relinked with different padding in front of each variant's code (code
    alignment; a new file, so also new physical pages) and with a different seed for the heap buffer
    and stack offsets: the speed of these very large loop bodies depends on code and data placement
    (up to 2.5x seen on Zen 5 for byte-identical executables, 10-20% from code alignment alone).
    summarize.py reports the mean and standard deviation over the repeats.
    fixed_layout: every repeat runs the plain build itself (same file, so the same page-cache pages)
    with the same heap / stack offsets and inputs, to measure run-to-run noise without layout changes
    (the physical pages of the data still change from run to run).
    """
    results = os.path.join(work, f"results_{tag}{suffix}.tsv")
    tmpdir = os.path.join(work, "run_tmp")
    os.makedirs(tmpdir, exist_ok=True)
    pads = padding_objects(work, cxx)
    with open(results, "w") as res:
        res.write(f"# cxx: {cxx}  flags: {flags}  cpu: {cpu}  nprim: {nprims}  gb: {gb}  points: {points}  repeats: {repeats}"
                  + (f"  passes: {passes}" if passes > 1 else "") + ("  layout: fixed" if fixed_layout else "") + "\n")
        res.write("kernel\ttype\tnprim\tgb\tpoints\tvariant\trepeat\tns_total\trelerr\trelerr_phys\n")
        t0 = time.time()
        for i, (k, exe, link, hobj, objs) in enumerate(exes):
            for rep in range(repeats):
                if fixed_layout:
                    out = subprocess.check_output(["taskset", "-c", str(cpu), exe, nprims, str(gb), str(points), "0", str(passes)], text=True)
                    res.write(out)
                    continue
                # relink with padding in front of every object: shifts each variant's code by a
                # different multiple of 16 bytes (repeat 0 = the plain build); new file = new pages
                tmp = os.path.join(tmpdir, f"{os.path.basename(exe)}.{rep}")
                if rep == 0:
                    shutil.copyfile(exe, tmp)
                    shutil.copymode(exe, tmp)
                else:
                    order = [hobj]
                    for j, o in enumerate(objs):
                        order += [pads[(rep * 7 + j * 5) % len(pads)], o]
                    subprocess.check_call(link + order + ["-o", tmp])
                out = subprocess.check_output(["taskset", "-c", str(cpu), tmp, nprims, str(gb), str(points), str(rep), str(passes)], text=True)
                os.remove(tmp)
                res.write(out)
            res.flush()
            if (i + 1) % 10 == 0 or i + 1 == len(exes):
                print(f"  run [{os.path.basename(cxx)}]: {i + 1}/{len(exes)} ({time.time() - t0:.0f} s)", flush=True)
    print(f"results: {results}", flush=True)
    return results

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variants", default="orig,ng", help=f"first is the baseline; from {','.join(VARIANTS)}")
    ap.add_argument("--ref-variant", default="ng1", help="variant whose long double instantiation is the accuracy reference")
    ap.add_argument("--cart-variants", default="ng", help="PURE kernels: Cartesian variants whose VRR / HRR kernels are timed with them")
    ap.add_argument("--lmax", type=int, default=8, help="all kernels with LA + LB <= lmax")
    ap.add_argument("--kinds", default="VRR,HRR")
    ap.add_argument("--centers", default="0,1", help="0 = different center, 1 = same center")
    ap.add_argument("--kernels", default=None, help="explicit list KIND:A:B:sc,... (overrides --lmax/--kinds/--centers)")
    ap.add_argument("--cxx", default="g++", help="comma separated compilers")
    ap.add_argument("--flags", default=DEFAULT_FLAGS)
    ap.add_argument("--cpu", type=int, default=5, help="hardware thread for taskset")
    ap.add_argument("--nprim", default="1,2,10")
    ap.add_argument("--gb", type=int, default=192, help="grid points per kernel call (sub-batch); 192 since round 5 (rounds 1-4: "
                    "128, the paper's value): a multiple of 64 points (whole vectors and tiles in float and double) that is not a "
                    "power of two (output arrays spread over more L1 sets); see ROUND5_REPORT.md")
    ap.add_argument("--points", type=int, default=128064, help="grid points per timing (in sub-batches of --gb; 667 x 192)")
    ap.add_argument("--repeats", type=int, default=5, help="independent timings (separate runs, different code/data layouts)")
    ap.add_argument("--fixed-layout", action="store_true", help="repeat with the same binary, offsets and inputs (run-to-run noise only)")
    ap.add_argument("--passes", type=int, default=1, help="timed passes over the --points grid points (longer timings, same inputs)")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 4))
    ap.add_argument("--phases", default="gen,build,run")
    ap.add_argument("--suffix", default="", help="appended to the results file name (e.g. _gb120), so that runs with other "
                    "settings in the same work directory do not overwrite each other")
    ap.add_argument("--out", required=True, help="work directory (reused between runs)")
    args = ap.parse_args()

    variants = args.variants.split(",")
    for v in variants + [args.ref_variant]:
        if v not in VARIANTS:
            sys.exit(f"sweep.py: unknown variant '{v}'")
    if args.kernels:
        kernels = [(k.split(":")[0].upper(), k.split(":")[1], k.split(":")[2], k.split(":")[3] == "1") for k in args.kernels.split(",")]
    else:
        kernels = all_kernels(args.lmax, args.kinds.split(","), [c == "1" for c in args.centers.split(",")])
    work = os.path.abspath(args.out)
    os.makedirs(work, exist_ok=True)
    phases = args.phases.split(",")
    print(f"work dir: {work}\n{len(kernels)} kernels, variants {variants}", flush=True)

    cart_variants = args.cart_variants.split(",") if any(k[0] == "PURE" for k in kernels) else []
    if "gen" in phases:
        phase_gen(work, gen_pairs(variants, cart_variants, args.ref_variant, kernels), args.jobs)
    builds = []
    for cxx in args.cxx.split(","):
        if "build" in phases or "run" in phases:
            builds.append((cxx,) + phase_build(work, variants, kernels, cxx, args.flags, args.ref_variant,
                                               args.jobs if "build" in phases else 1, cart_variants))
    if "run" in phases:
        for cxx, tag, exes in builds:
            phase_run(work, tag, exes, cxx, args.flags, args.cpu, args.nprim, args.gb, args.points, args.repeats,
                      args.fixed_layout, args.passes, args.suffix)

if __name__ == "__main__":
    main()
