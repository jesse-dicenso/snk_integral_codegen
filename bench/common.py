#
#   Shared helpers for the benchmark / regression scripts (EXPERIMENTAL, see bench/README.md)
#

import json
import os
import subprocess
import sys

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(BENCH_DIR)
sys.path.insert(0, REPO_DIR)

# Commit holding the original generator (before the DAG / templated-body changes)
ORIGINAL_COMMIT = "f15df00"
GENERATOR_FILES = ("codegen.py", "recurrences.py", "codestrings.py", "multishells.py", "shg.py", "pathsearch.py", "frame.py")

# Extra multishells used by the tests, injected into both generators
EXTRA_MULTISHELLS = {"SP": (0, 1), "SS": (0, 0), "SPD": (0, 1, 2)}

def multishell(name):
    from multishells import MULTISHELLS
    return EXTRA_MULTISHELLS.get(name) or MULTISHELLS[name]

def export_generator(commit, dest):
    """Write the generator at a git commit into dest (the GENERATOR_FILES that commit has)."""
    os.makedirs(dest, exist_ok=True)
    for fname in GENERATOR_FILES:
        if subprocess.run(["git", "-C", REPO_DIR, "cat-file", "-e", f"{commit}:{fname}"],
                          stderr=subprocess.DEVNULL).returncode != 0:
            continue    # e.g. shg.py before round 3
        src = subprocess.check_output(["git", "-C", REPO_DIR, "show", f"{commit}:{fname}"])
        with open(os.path.join(dest, fname), "wb") as f:
            f.write(src)
    return dest

def export_original_generator(dest):
    """Write the original generator (at ORIGINAL_COMMIT) into dest."""
    return export_generator(ORIGINAL_COMMIT, dest)

_GEN_SCRIPT = r'''
import sys, json, inspect
gen_dir, out_dir, spec = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
sys.path.insert(0, gen_dir)
import multishells
multishells.MULTISHELLS.update({k: tuple(v) for k, v in spec["extra"].items()})
import codegen
for kind, A, B, sc, kw in spec["kernels"]:
    base, _, alt = kind.partition("_")            # VRR, HRR, VRR_FR, HRR_FR, VRR_SHG, HRR_SHG
    f = {"VRR": codegen.generate_vrr, "HRR": codegen.generate_hrr}[base]
    accepted = inspect.signature(f).parameters   # e.g. hrr_method only exists for generate_hrr (and older generators)
    kw = {k: v for k, v in kw.items() if k in accepted}
    if alt:
        kw[{"FR": "frame_rotation", "SHG": "shg"}[alt]] = True
    f(A, B, sc, out_dir, False, **kw)
'''

def generate_command(gen_dir, out_dir, kernels, kwargs):
    """argv generating kernels [(kind, A, B, same_center), ...] with the generator in gen_dir."""
    spec = {"extra": EXTRA_MULTISHELLS,
            "kernels": [(k, a, b, bool(sc), kwargs) for (k, a, b, sc) in kernels]}
    return [sys.executable, "-c", _GEN_SCRIPT, gen_dir, out_dir, json.dumps(spec)]

def generate_async(gen_dir, out_dir, kernels, kwargs):
    """Start a subprocess generating kernels with the generator in gen_dir (see generate_command)."""
    os.makedirs(out_dir, exist_ok=True)
    return subprocess.Popen(generate_command(gen_dir, out_dir, kernels, kwargs))

#   kernel kinds: VRR, HRR (both centers), VRR_FR, HRR_FR (frame rotation, different centers), VRR_SHG, HRR_SHG
#   (solid-harmonic separation, same center)

def kernel_name(kind, A, B, sc):
    base, _, alt = kind.partition("_")
    return f"{base}_{A}_{B}" + ("_SAMECENTER" if sc else "") + (f"_{alt}" if alt else "")

def hrr_signature(kind):
    """kernels with the HRR argument list (base_integrals after integrals)"""
    return kind.startswith("HRR")

def kernel_sizes(kind, A, B, sc):
    """(number of cartesian integrals, number of HRR base integrals (0 for VRR), Nmax, number of ratios)"""
    vLA, vLB = multishell(A), multishell(B)
    nci = sum((x+1)*(x+2)*(y+1)*(y+2)//4 for x in vLA for y in vLB)
    nbase = 0
    if kind == "HRR":                   # the OS HRR kernels' base integrals (the others do not use the buffer)
        nbase = sum(sum((L+1)*(L+2)//2 for L in ([x+y] if sc else range(max(x, y), x+y+1)))
                    for x in vLA for y in vLB)
    return nci, nbase, max(vLA) + max(vLB), len(vLA)*len(vLB) - 1

def has_hrr(kind, A, B, sc=None):
    """whether the kernel exists: OS HRR kernels need LA, LB > 0; FR kernels different centers, SHG kernels the same
    center (sc None: not checked)"""
    if kind.endswith("_FR") and sc:
        return False
    if kind.endswith("_SHG") and sc is not None and not sc:
        return False
    return kind != "HRR" or (max(multishell(A)) > 0 and max(multishell(B)) > 0)

def parse_kernels(text):
    """'VRR:D:D:0,HRR:G:F:0' -> [('VRR','D','D',False), ('HRR','G','F',False)]"""
    out = []
    for item in text.split(","):
        kind, A, B, sc = item.strip().split(":")
        out.append((kind.upper(), A, B, sc == "1"))
    return out

def kernel_call(ns, kind, A, B, sc, out, base, inputs="in."):
    """C++ call expression of a generated kernel with the harness's buffers."""
    nrat = kernel_sizes(kind, A, B, sc)[3]
    i = inputs
    s = f"{ns}::{kernel_name(kind, A, B, sc)}<T>({out}.data(), "
    if hrr_signature(kind):
        s += f"{base}.data(), "
    s += f"{i}boys.data(), {i}p.data(), {i}PGx.data(), {i}PGy.data(), {i}PGz.data(), "
    if not sc:
        s += f"{i}PAx.data(), {i}PAy.data(), {i}PAz.data(), {i}ABx, {i}ABy, {i}ABz, "
    if nrat > 0:
        s += f"{i}ratios.data(), "
    return s + "nprim, gb)"

# C++ inputs struct shared by the harnesses: random values in realistic ranges
CPP_INPUTS = r'''
#include <vector>
#include <random>
#include <chrono>
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <cstdlib>
template <typename T> struct Inputs {
  std::vector<T> boys, p, PGx, PGy, PGz, PAx, PAy, PAz, ratios; T ABx, ABy, ABz;
};
template <typename T> Inputs<T> make_inputs(int nprim, int gb, int Nmax, int nrat, unsigned seed, bool same_center = false) {
  std::mt19937 rng(seed); std::uniform_real_distribution<double> u(0, 1);
  Inputs<T> in;
  in.boys.resize((size_t)nprim*(Nmax+1)*gb); in.p.resize(nprim);
  in.PGx.resize((size_t)nprim*gb); in.PGy = in.PGx; in.PGz = in.PGx;
  in.PAx.resize(nprim); in.PAy = in.PAx; in.PAz = in.PAx;
  in.ratios.resize((size_t)nprim*(nrat > 0 ? nrat : 1));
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
// as make_inputs, but geometrically consistent (as physical inputs are): P - A = -t AB per primitive (0 < t < 1), P - G of primitive k = P - G of primitive 0 +
// (P_k - P_0); Boys values, exponents and ratios random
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
'''
