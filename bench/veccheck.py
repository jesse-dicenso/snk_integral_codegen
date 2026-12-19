#
#   Vectorization check of generated kernels (EXPERIMENTAL, see bench/README.md): every grid loop (every
#   'for (int g = ...)' loop of a kernel file) must be vectorized by GCC at -O3 -march=native, without -ffast-math
#   and without OpenMP flags.
#
#   python bench/veccheck.py DIR_OR_FILE [...] [--cxx g++] [--flags "-std=c++11 -O3 -march=native"] [--jobs N]
#
#   Each kernel .C is compiled on its own with -fopt-info-vec-optimized-missed; every message is assigned to the
#   grid loop whose source lines contain it (GCC reports a loop at its 'for' or at a statement of its body, once
#   per instantiation and inlined copy). A loop passes if it has at least one "loop vectorized" message and no
#   "couldn't vectorize loop" message. Also counted from the object: scalar floating-point arithmetic instructions
#   (v{add,sub,mul,div,fmadd,...}s{s,d}: per-call / per-primitive setup and vectorized loops' remainders) and
#   packed ones. Exit code = number of kernels with a grid loop that is not vectorized.
#

import argparse
import concurrent.futures as cf
import os
import re
import subprocess
import sys
import tempfile

GRID_LOOP = re.compile(r"\bfor \(int g = ")
MSG = re.compile(r":(\d+):\d+: (optimized|missed): (.*)")
SCALAR = re.compile(r"\bv(add|sub|mul|div|f[n]?m(add|sub)\d+)s[sd]\b")
PACKED = re.compile(r"\bv(add|sub|mul|div|f[n]?m(add|sub)\d+)p[sd]\b")

def grid_loops(lines):
    """[(first line, last line, text)] of the grid loops (1-based), the body found by brace matching"""
    out = []
    for i, line in enumerate(lines):
        if not GRID_LOOP.search(line):
            continue
        depth, j, opened = 0, i, False
        while True:
            for ch in lines[j]:
                if ch == "{":
                    depth += 1
                    opened = True
                elif ch == "}":
                    depth -= 1
            if (opened and depth <= 0) or (not opened and lines[j].rstrip().endswith(";")):
                break
            j += 1
        out.append((i + 1, j + 1, line.strip()))
    return out

def check(path, cxx, flags):
    """{'loops': [(line, text, vectorized, missed, reasons)], 'scalar': n, 'packed': n, 'error': str or None}"""
    with open(path) as f:
        loops = grid_loops(f.read().split("\n"))
    with tempfile.TemporaryDirectory() as tmp:
        log, obj = os.path.join(tmp, "vec.log"), os.path.join(tmp, "k.o")
        r = subprocess.run([cxx] + flags.split() + [f"-fopt-info-vec-optimized-missed={log}", "-I", os.path.dirname(path),
                            "-c", path, "-o", obj], capture_output=True, text=True)
        if r.returncode != 0:
            return {"loops": [], "scalar": 0, "packed": 0, "error": r.stderr[-2000:]}
        msgs = []
        base = os.path.basename(path)
        with open(log) as f:
            for line in f:
                if base in line:
                    m = MSG.search(line)
                    if m:
                        msgs.append((int(m.group(1)), m.group(2), m.group(3).strip()))
        asm = subprocess.run(["objdump", "-d", "--no-show-raw-insn", obj], capture_output=True, text=True).stdout
    res = []
    for a, b, text in loops:
        inside = [(k, t) for ln, k, t in msgs if a <= ln <= b]
        vec = sum(1 for k, t in inside if k == "optimized" and t.startswith("loop vectorized"))
        missed = sum(1 for k, t in inside if k == "missed" and t.startswith("couldn't vectorize loop"))
        reasons = sorted({t for k, t in inside if k == "missed" and t.startswith("not vectorized")})
        res.append((a, text, vec, missed, reasons))
    return {"loops": res, "scalar": len(SCALAR.findall(asm)), "packed": len(PACKED.findall(asm)), "error": None}

def main():
    ap = argparse.ArgumentParser(description="vectorization check of generated kernels (see the top of this file)")
    ap.add_argument("paths", nargs="+", help="kernel .C files or directories holding them")
    ap.add_argument("--cxx", default="g++")
    ap.add_argument("--flags", default="-std=c++11 -O3 -march=native")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 4))
    ap.add_argument("--tsv", default=None, help="write one row per kernel and grid loop to this file")
    ap.add_argument("-v", "--verbose", action="store_true", help="every kernel, not only the failing ones")
    args = ap.parse_args()
    files = []
    for p in args.paths:
        files += sorted(os.path.join(p, f) for f in os.listdir(p) if f.endswith(".C")) if os.path.isdir(p) else [p]
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        results = list(ex.map(lambda f: (f, check(f, args.cxx, args.flags)), files))
    bad, nloops, rows = 0, 0, []
    for f, r in results:
        name = os.path.basename(f)[:-2]
        if r["error"]:
            bad += 1
            print(f"{name}: COMPILE ERROR\n{r['error']}")
            continue
        fails = [l for l in r["loops"] if l[2] == 0 or l[3] > 0]
        nloops += len(r["loops"])
        bad += bool(fails)
        for line, text, vec, missed, reasons in r["loops"]:
            rows.append([name, str(line), text, str(vec), str(missed), "yes" if vec and not missed else "NO", "; ".join(reasons),
                         str(r["scalar"]), str(r["packed"])])
        if fails or args.verbose:
            print(f"{name}: {len(r['loops'])} grid loops, {len(fails)} not vectorized; scalar / packed FP arithmetic "
                  f"instructions {r['scalar']} / {r['packed']}")
            for line, text, vec, missed, reasons in fails:
                print(f"    line {line}: {text[:70]}  vectorized {vec}, couldn't {missed}: {'; '.join(reasons)[:300]}")
    if args.tsv:
        with open(args.tsv, "w") as f:
            f.write("kernel\tline\tloop\tvectorized\tcouldnt_vectorize\tok\treasons\tscalar_fp\tpacked_fp\n")
            f.writelines("\t".join(r) + "\n" for r in rows)
    print(f"{len(files)} kernels, {nloops} grid loops: {bad} kernels with a grid loop that is not vectorized "
          f"({args.cxx} {args.flags})")
    sys.exit(bad)

if __name__ == "__main__":
    main()
