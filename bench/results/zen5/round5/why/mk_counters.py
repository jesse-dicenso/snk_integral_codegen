"""Builds a perf_event_open harness: per kernel (PURE / round 4 VRR / HRR, built objects of the
timing runs), nprim and gb_size: cycles, instructions, L1D read misses per grid point (double).
python mk_counters.py G:G:0,F:D:0,G:G:1 DIFF_WORK SAME_WORK OUT_DIR
  DIFF_WORK / SAME_WORK: sweep.py work directories of a different-center and a same-center PURE run
  (sweep.py --kinds PURE --variants pure --cart-variants ng); writes OUT_DIR/counters.cpp and the list of
  kernel objects OUT_DIR/counters.objs; build: g++ -std=c++11 -O2 -march=native counters.cpp $(cat counters.objs)"""
import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
from common import kernel_sizes
DIFF, SAME, W = (os.path.abspath(a) + "/" for a in sys.argv[2:5])
pairs = [p.split(":") for p in sys.argv[1].split(",")]          # A:B:sc
entries = []   # (label, ns, kind, A, B, sc, header, obj)
for A, B, sc in pairs:
    sc = sc == "1"
    work = SAME if sc else DIFF
    bdir = glob.glob(work + "/build/g++-*")[0]
    sfx = "_SAMECENTER" if sc else ""
    for v, kind in (("pure", "PURE"), ("ng", "VRR"), ("ng", "HRR")):
        fn = f"{kind}_{A}_{B}{sfx}"
        obj = f"{bdir}/{v}__{fn}.o"
        if not os.path.exists(obj):
            continue
        hdr = glob.glob(f"{work}/src/{v}-*/{fn}.h")[0]
        entries.append((f"{kind} {A}|{B}{' same' if sc else ''}", v, kind, A, B, sc, hdr, obj, fn))
src = [f'#include "{DIFF}sweep_inputs.h"', "#include <cstdio>", "#include <cstring>", "#include <unistd.h>",
       "#include <sys/ioctl.h>", "#include <sys/syscall.h>", "#include <linux/perf_event.h>",
       "unsigned g_layout_seed = 0, g_alloc_count = 0;"]
for e in entries:
    src.append(f'namespace {e[1]} {{\n#include "{e[6]}"\n}}\n#undef SNK_{e[8]}')
src.append(r'''
static int ev_open(unsigned type, unsigned long long config, int group) {
  perf_event_attr a; std::memset(&a, 0, sizeof(a));
  a.size = sizeof(a); a.type = type; a.config = config; a.disabled = group < 0; a.exclude_kernel = 1; a.exclude_hv = 1;
  a.read_format = PERF_FORMAT_GROUP;
  return (int)syscall(__NR_perf_event_open, &a, 0, -1, group, 0);
}
struct Counters { long long v[4]; };
template <typename F> Counters measure(F f) {
  static int g = -1, e1, e2, e3;
  if (g < 0) {
    g = ev_open(PERF_TYPE_HARDWARE, PERF_COUNT_HW_CPU_CYCLES, -1);
    e1 = ev_open(PERF_TYPE_HARDWARE, PERF_COUNT_HW_INSTRUCTIONS, g);
    e2 = ev_open(PERF_TYPE_HW_CACHE, PERF_COUNT_HW_CACHE_L1D | (PERF_COUNT_HW_CACHE_OP_READ << 8) | (PERF_COUNT_HW_CACHE_RESULT_MISS << 16), g);
    e3 = ev_open(PERF_TYPE_HW_CACHE, PERF_COUNT_HW_CACHE_L1D | (PERF_COUNT_HW_CACHE_OP_READ << 8) | (PERF_COUNT_HW_CACHE_RESULT_ACCESS << 16), g);
    if (g < 0 || e1 < 0 || e2 < 0 || e3 < 0) std::printf("perf_event_open failed: %d %d %d %d\n", g, e1, e2, e3);
  }
  ioctl(g, PERF_EVENT_IOC_RESET, PERF_IOC_FLAG_GROUP);
  ioctl(g, PERF_EVENT_IOC_ENABLE, PERF_IOC_FLAG_GROUP);
  f();
  ioctl(g, PERF_EVENT_IOC_DISABLE, PERF_IOC_FLAG_GROUP);
  long long buf[5]; if (read(g, buf, sizeof(buf)) < 0) buf[0] = 0;
  Counters c; for (int i = 0; i < 4; ++i) c.v[i] = buf[1 + i];
  return c;
}
''')
src.append("int main() {")
src.append("  typedef double T; const int gbs[2] = {128, 120}; const int nprims[3] = {1, 2, 10};")
for e in entries:
    label, v, kind, A, B, sc, hdr, obj, fn = e
    nci, nbase, Nmax, nrat = kernel_sizes(kind, A, B, sc)
    nout = max(nci, kernel_sizes("VRR", A, B, sc)[0])
    call = f"{v}::{fn}<T>(out.data(), " + ("base.data(), " if kind == "HRR" else "") + \
           "q.boys, in.p.data(), q.PGx, q.PGy, q.PGz, " + ("" if sc else "in.PAx.data(), in.PAy.data(), in.PAz.data(), in.ABx, in.ABy, in.ABz, ") + "np, gb)"
    src.append(f'''  for (int gi = 0; gi < 2; ++gi) for (int ni = 0; ni < 3; ++ni) {{
    const int gb = gbs[gi], np = nprims[ni], nsub = 128000 / gb;
    Inputs<T> in = make_phys_inputs<T>(np, gb, {Nmax}, {nrat}, 5u, 2.5, {'true' if sc else 'false'});
    avec<T> out((size_t){nout}*gb), base((size_t){max(nbase, 1)}*gb);
    const size_t nbo = (size_t)np*({Nmax}+1)*gb, npg = (size_t)np*gb;
    avec<T> boys(nsub*nbo), PGx(nsub*npg), PGy(nsub*npg), PGz(nsub*npg);
    for (int s = 0; s < nsub; ++s) {{ std::copy(in.boys.begin(), in.boys.end(), boys.begin() + s*nbo);
      std::copy(in.PGx.begin(), in.PGx.end(), PGx.begin() + s*npg); std::copy(in.PGy.begin(), in.PGy.end(), PGy.begin() + s*npg);
      std::copy(in.PGz.begin(), in.PGz.end(), PGz.begin() + s*npg); }}
    struct {{ const T *boys, *PGx, *PGy, *PGz; }} q;
    auto run = [&]() {{ for (int s = 0; s < nsub; ++s) {{ q.boys = &boys[s*nbo]; q.PGx = &PGx[s*npg]; q.PGy = &PGy[s*npg]; q.PGz = &PGz[s*npg];
      {call}; asm volatile("" ::: "memory"); }} }};
    run();
    Counters best; best.v[0] = -1;
    for (int r = 0; r < 5; ++r) {{ Counters c = measure(run); if (best.v[0] < 0 || c.v[0] < best.v[0]) best = c; }}
    const double pts = (double)nsub*gb;
    std::printf("%-22s gb %3d nprim %2d  cycles/pt %8.1f  IPC %5.2f  L1D miss/pt %7.2f  L1D acc/pt %8.1f\\n", "{label}", gb, np,
                best.v[0]/pts, (double)best.v[1]/best.v[0], best.v[2]/pts, best.v[3]/pts);
  }}''')
src.append("}")
open(W + "counters.cpp", "w").write("\n".join(src) + "\n")
objs = [e[7] for e in entries]
open(W + "counters.objs", "w").write(" ".join(objs))
print(len(entries), "kernels")
