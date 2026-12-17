//
//   Timing and correctness harness of bench/grid_suite.py (EXPERIMENTAL, see bench/README.md).
//
//   grid_suite.py writes one small .cpp per (shell pair, center) that defines a `Case` struct (sizes,
//   kernel names, a switch over the kernels) and calls grid_main<Case>. Every kernel of the pair gets
//   the same shell-pair data (exponents, contraction coefficients, centers) and the same grid.
//
//   Timing: the grid is processed in chunks of a few batches whose inputs fit in half the L2 cache.
//   For each chunk the Boys values and P - G are computed first (not timed), then the kernel calls are
//   timed, so kernels read cached inputs as in a host that evaluates the Boys function right before.
//
#ifndef SNK_GRID_HARNESS_H
#define SNK_GRID_HARNESS_H
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <limits>
#include <new>
#include <string>
#include <type_traits>
#include <vector>
#if defined(__x86_64__)
#include <immintrin.h>
#endif

// ---- storage: 64-byte aligned, shifted by a seeded multiple of 64 bytes (as sweep.py) so that the
//      relative placement of the buffers differs between instances
static unsigned g_layout_seed = 0, g_alloc_count = 0;
template <typename T> struct Buf {
  void* block; T* ptr; std::size_t n;
  explicit Buf(std::size_t n_) : n(n_) {
    const std::size_t off = 64 * ((g_layout_seed * 37u + g_alloc_count++ * 11u) % 63u);
    if (posix_memalign(&block, 4096, n * sizeof(T) + off + 64)) throw std::bad_alloc();
    ptr = (T*)((char*)block + off);
    std::memset((void*)ptr, 0, n * sizeof(T));
  }
  ~Buf() { std::free(block); }
  Buf(const Buf&) = delete; Buf& operator=(const Buf&) = delete;
  T& operator[](std::size_t i) { return ptr[i]; }
};

template <typename T> struct Ptrs { const T *boys, *p, *PGx, *PGy, *PGz, *PAx, *PAy, *PAz, *ratios; T ABx, ABy, ABz; };

// ---- grid
struct Grid { std::vector<double> x, y, z; std::size_t n; };
inline Grid read_grid(const char* fname) {   // first line: number of points; then x y z w per line
  std::FILE* f = std::fopen(fname, "r");
  if (!f) { std::fprintf(stderr, "cannot open %s\n", fname); std::exit(2); }
  Grid g; long n = 0;
  if (std::fscanf(f, "%ld", &n) != 1 || n <= 0) { std::fprintf(stderr, "bad grid header\n"); std::exit(2); }
  g.n = (std::size_t)n; g.x.resize(n); g.y.resize(n); g.z.resize(n);
  for (long i = 0; i < n; ++i) {
    double w;
    if (std::fscanf(f, "%lf %lf %lf %lf", &g.x[i], &g.y[i], &g.z[i], &w) != 4) { std::fprintf(stderr, "grid file ends at point %ld of %ld\n", i, n); std::exit(2); }
  }
  std::fclose(f);
  return g;
}

// ---- Boys functions F_0..F_N(T): Taylor expansion of F_N around a table point + downward recursion for
//      T < TMAX, large-T form of F_0 + upward recursion (stable there) otherwise
struct Boys {
  static constexpr double TMAX = 40.0, INVDT = 16.0;
  static const int NT = 7;       // Taylor terms; |T - T0| <= 1/32
  int N; std::vector<double> tab;
  static void exact(int Nmax, long double T, long double* F) {    // series + downward recursion
    const long double eT = std::exp(-T);
    const int Ntop = Nmax + 12;
    long double term = 1.0L / (2*Ntop + 1), sum = term;
    for (int k = 1; k < 100000; ++k) { term *= 2*T / (2*Ntop + 2*k + 1); sum += term; if (term < 1e-22L*sum) break; }
    long double f = eT * sum;
    for (int n = Ntop - 1; n >= 0; --n) { f = (2*T*f + eT) / (2*n + 1); if (n <= Nmax) F[n] = f; }
  }
  explicit Boys(int N_) : N(N_) {
    const int nt = (int)(TMAX * INVDT) + 2;
    tab.resize((std::size_t)nt * NT);
    std::vector<long double> F(N + NT);
    for (int i = 0; i < nt; ++i) {
      exact(N + NT - 1, i / (long double)INVDT, F.data());
      long double c = 1;
      for (int k = 0; k < NT; ++k) { tab[(std::size_t)i*NT + k] = (double)(F[N + k] * c); c *= -1.0L / (k + 1); }   // (-1)^k F_{N+k} / k!
    }
  }
  inline void eval(double T, double* F) const {
    const double eT = std::exp(-T);
    if (T < TMAX) {
      const int i = (int)(T * INVDT + 0.5);
      const double d = T - i / INVDT, *c = &tab[(std::size_t)i*NT];
      double s = c[NT-1];
      for (int k = NT - 2; k >= 0; --k) s = s * d + c[k];
      F[N] = s;
      for (int n = N - 1; n >= 0; --n) F[n] = (2*T*F[n+1] + eT) / (2*n + 1);
    } else {
      const double h = 0.5 / T;
      F[0] = 0.5 * std::sqrt(3.14159265358979323846 / T);
      for (int n = 0; n < N; ++n) F[n+1] = ((2*n + 1)*F[n] - eT) * h;
    }
  }
};

// ---- shell pair: the same for every kernel. A: a mid-chain carbon of the C16 alkane, B: a hydrogen bound
//      to it (positions recovered from the grid's atomic shells); same center: B = A. nprim = 1, 2, 10, 30:
//      1 x 1, 2 x 1, 5 x 2, 5 x 6 primitives. Coefficients: one set per member of an SP shell (s, p); other
//      shells use the second set.
static const double CENTER_A[3] = {1.180121853100, -0.851646759669, 0.0};
static const double CENTER_B[3] = {1.166905203881, -2.052137732843, 1.696948786229};
static const double EXP_A[5] = {0.75, 1.9, 0.35, 5.0, 0.15}, EXP_B[6] = {0.3, 1.2, 0.15, 0.6, 2.5, 5.0};
static const double COEF_A[2][5] = {{0.45, -0.12, 0.62, -0.09, 0.18}, {0.48, 0.31, 0.36, 0.11, 0.07}};
static const double COEF_B[2][6] = {{0.70, 0.35, 0.21, 0.48, -0.10, -0.07}, {0.55, 0.52, 0.16, 0.44, 0.27, 0.12}};

struct ShellPair {
  int nprim; std::vector<double> p, Px, Py, Pz, pref, ratios; double AB[3], mid[3]; const double *A;
  ShellPair(int nprim_, int nLA, int nLB, bool same) : nprim(nprim_), A(CENTER_A) {
    const double* B = same ? CENTER_A : CENTER_B;
    const int nB = nprim == 30 ? 6 : nprim == 10 ? 2 : 1, nA = nprim / nB;
    if (nA * nB != nprim || nA > 5) { std::fprintf(stderr, "unsupported nprim %d\n", nprim); std::exit(2); }
    double R2 = 0;
    for (int c = 0; c < 3; ++c) { AB[c] = A[c] - B[c]; mid[c] = 0.5*(A[c] + B[c]); R2 += AB[c]*AB[c]; }
    for (int i = 0; i < nA; ++i) for (int j = 0; j < nB; ++j) {
      const double a = EXP_A[i], b = EXP_B[j], q = a + b;
      p.push_back(q);
      Px.push_back((a*A[0] + b*B[0])/q); Py.push_back((a*A[1] + b*B[1])/q); Pz.push_back((a*A[2] + b*B[2])/q);
      auto coef = [&](int iLA, int iLB) { return COEF_A[nLA > 1 ? iLA : 1][i] * COEF_B[nLB > 1 ? iLB : 1][j]; };
      const double last = coef(nLA - 1, nLB - 1);
      pref.push_back(2*3.14159265358979323846/q * std::exp(-a*b/q*R2) * last);   // scaled Boys: last block's coefficients
      for (int iLA = 0; iLA < nLA; ++iLA) for (int iLB = 0; iLB < nLB; ++iLB)
        if (iLA*nLB + iLB < nLA*nLB - 1) ratios.push_back(coef(iLA, iLB) / last);
    }
    if (same) for (int k = 0; k < nprim; ++k) { Px[k] = A[0]; Py[k] = A[1]; Pz[k] = A[2]; }   // exactly P = A
  }
};

// inputs of a chunk of up to M batches of gb points (batch s at offset s * the size of a full batch)
template <typename T> struct Inputs {
  int nprim, Nmax, gb, M; std::size_t nbo, npg;
  Buf<T> boys, PGx, PGy, PGz, p, PAx, PAy, PAz, ratios; T AB[3];
  std::vector<int> nb; int nbatch; std::size_t npts;
  Inputs(const ShellPair& sp, int Nmax_, int gb_, int M_)
    : nprim(sp.nprim), Nmax(Nmax_), gb(gb_), M(M_), nbo((std::size_t)nprim*(Nmax+1)*gb), npg((std::size_t)nprim*gb),
      boys(M*nbo), PGx(M*npg), PGy(M*npg), PGz(M*npg), p(nprim), PAx(nprim), PAy(nprim), PAz(nprim),
      ratios(sp.ratios.size() + 1), nb(M), nbatch(0), npts(0) {
    for (int k = 0; k < nprim; ++k) {
      p[k] = T(sp.p[k]); PAx[k] = T(sp.Px[k] - sp.A[0]); PAy[k] = T(sp.Py[k] - sp.A[1]); PAz[k] = T(sp.Pz[k] - sp.A[2]);
    }
    for (std::size_t i = 0; i < sp.ratios.size(); ++i) ratios[i] = T(sp.ratios[i]);
    for (int c = 0; c < 3; ++c) AB[c] = T(sp.AB[c]);
  }
  static void boys_values(const Boys&, double t, long double* F, int N) {    // reference inputs
    if (t < 50) { Boys::exact(N, t, F); return; }
    const long double eT = std::exp(-(long double)t);
    F[0] = 0.5L * std::sqrt(3.14159265358979323846264338327950288L / t);
    for (int n = 0; n < N; ++n) F[n+1] = ((2*n + 1)*F[n] - eT) / (2*(long double)t);
  }
  static void boys_values(const Boys& bf, double t, double* F, int) { bf.eval(t, F); }
  typedef typename std::conditional<std::is_same<T, long double>::value, long double, double>::type W;
  void fill(const ShellPair& sp, const Boys& bf, const Grid& g, std::size_t g0) {    // grid points from g0 on
    W F[32];
    nbatch = 0; npts = 0;
    for (int s = 0; s < M && g0 + (std::size_t)s*gb < g.n; ++s) {
      const std::size_t b0 = g0 + (std::size_t)s*gb;
      const int n = (int)std::min<std::size_t>(gb, g.n - b0);      // the last batch of the grid is smaller
      T *bo = &boys[s*nbo], *x = &PGx[s*npg], *y = &PGy[s*npg], *z = &PGz[s*npg];
      for (int k = 0; k < nprim; ++k) for (int i = 0; i < n; ++i) {
        const double dx = sp.Px[k] - g.x[b0+i], dy = sp.Py[k] - g.y[b0+i], dz = sp.Pz[k] - g.z[b0+i];
        x[k*n + i] = T(dx); y[k*n + i] = T(dy); z[k*n + i] = T(dz);
        boys_values(bf, sp.p[k]*(dx*dx + dy*dy + dz*dz), F, Nmax);
        for (int m = 0; m <= Nmax; ++m) bo[((std::size_t)k*(Nmax+1) + m)*n + i] = T(sp.pref[k]*F[m]);
      }
      nb[s] = n; ++nbatch; npts += n;
    }
  }
  Ptrs<T> ptrs(int s) {
    Ptrs<T> q = { &boys[s*nbo], p.ptr, &PGx[s*npg], &PGy[s*npg], &PGz[s*npg], PAx.ptr, PAy.ptr, PAz.ptr, ratios.ptr, AB[0], AB[1], AB[2] };
    return q;
  }
};

inline double now_ns() { return std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

// batches for the correctness check: the first one, and the one whose points are closest to a distance of
// 1.5 bohr from the pair (the first batch sits on a chain-end atom, far from the pair)
inline std::size_t near_batch(const Grid& g, const ShellPair& sp, int gb) {
  std::size_t best = 0; double bd = 1e300;
  for (std::size_t b = 0; b + gb <= g.n; b += gb) {
    double s = 0;
    for (int i = 0; i < gb; ++i)
      s += std::fabs(std::sqrt(std::pow(g.x[b+i]-sp.mid[0], 2) + std::pow(g.y[b+i]-sp.mid[1], 2) + std::pow(g.z[b+i]-sp.mid[2], 2)) - 1.5);
    if (s < bd) { bd = s; best = b; }
  }
  return best;
}

// reference: the original VRR kernel in long double (Case::reference, compiled without fast-math) on inputs
// from unrounded Boys values; PURE kernels are compared with its exact transform. An FP64 reference is not
// enough there: far from the pair the pure integrals are many orders of magnitude smaller than the
// cartesian ones, so the transform cancels. "ORIG_VRR+T" is the original kernel in precision T followed
// by the exact transform: what a host gets without the PURE kernel, the yardstick for its error.
template <typename Case, typename T> void check(const Grid& g, const Boys& bf, int nprim, int gb, const char* tname) {
  const ShellPair sp(nprim, Case::NLA, Case::NLB, Case::SAME);
  const std::size_t where[2] = {0, near_batch(g, sp, gb)};
  Inputs<long double> inl(sp, Case::NMAX, gb, 1); Inputs<T> in(sp, Case::NMAX, gb, 1);
  const std::size_t nc = (std::size_t)Case::NCI*gb, np = (std::size_t)Case::NPURE*gb, nba = (std::size_t)std::max(Case::NBASE, 1)*gb;
  Buf<T> out(nc), base(nba);
  std::vector<long double> rl(nc), rp(np), ol(nc), op(np);
  for (int w = 0; w < 2; ++w) {
    inl.fill(sp, bf, g, where[w]); in.fill(sp, bf, g, where[w]);
    Case::reference(rl.data(), inl.ptrs(0), nprim, gb);
    Case::to_pure(rl.data(), rp.data(), gb);
    auto report = [&](const char* name, const long double* o, const std::vector<long double>& r) {
      long double e = 0, m = 0; bool finite = true;
      for (std::size_t i = 0; i < r.size(); ++i) {
        if (!std::isfinite(o[i])) finite = false;
        e = std::max(e, std::fabs(o[i] - r[i])); m = std::max(m, std::fabs(r[i]));
      }
      std::printf("CHECK\t%s\t%d\t%d\t%s\t%s\t%.3e\t%.3e\n", tname, nprim, gb, name, w == 0 ? "first" : "near",
                  finite && m > 0 ? (double)(e/m) : INFINITY, (double)m);
    };
    for (int k = 0; k < Case::NK; ++k) {
      for (std::size_t i = 0; i < nc; ++i) out[i] = std::numeric_limits<T>::quiet_NaN();
      for (std::size_t i = 0; i < nba; ++i) base[i] = std::numeric_limits<T>::quiet_NaN();
      Case::template call<T>(k, out.ptr, base.ptr, in.ptrs(0), nprim, gb);
      for (std::size_t i = 0; i < nc; ++i) ol[i] = out[i];
      report(Case::name(k), ol.data(), Case::is_pure(k) ? rp : rl);
      if (k == Case::REF) { Case::to_pure(ol.data(), op.data(), gb); report("ORIG_VRR+T", op.data(), rp); }
    }
  }
}

template <typename Case, typename T> void timing(const Grid& g, const Boys& bf, int nprim, int gb, int inst, double min_ns, const char* tname) {
  const ShellPair sp(nprim, Case::NLA, Case::NLB, Case::SAME);
  const std::size_t in_bytes = (std::size_t)nprim*(Case::NMAX + 4)*gb*sizeof(T);
  const int M = (int)std::max<std::size_t>(1, std::min<std::size_t>(64, (512u << 10) / in_bytes));   // half of a 1 MB L2
  Inputs<T> in(sp, Case::NMAX, gb, M);
  Buf<T> out((std::size_t)Case::NCI*gb), base((std::size_t)std::max(Case::NBASE, 1)*gb);
  const std::size_t step = (std::size_t)M*gb;
  for (int j = 0; j < Case::NK; ++j) {
    const int k = (j + inst) % Case::NK;
    auto sweep = [&](int reps) {
      const double a = now_ns();
      for (int r = 0; r < reps; ++r)
        for (int s = 0; s < in.nbatch; ++s) {
          Case::template call<T>(k, out.ptr, base.ptr, in.ptrs(s), nprim, in.nb[s]);
          asm volatile("" ::: "memory");
        }
      return now_ns() - a;
    };
    // warm-up (not counted); also sets how often each chunk is swept so that >= min_ns are timed
    in.fill(sp, bf, g, 0);
    sweep(2);
    const double est = sweep(3) / (3.0 * in.npts) * g.n;
    const int reps = (int)std::min(100000.0, std::max(1.0, std::ceil(min_ns / est)));
    double t = 0; std::size_t pts = 0;
    for (std::size_t g0 = 0; g0 < g.n; g0 += step) {
      in.fill(sp, bf, g, g0);
      t += sweep(reps); pts += in.npts;
    }
    std::printf("TIME\t%s\t%d\t%d\t%s\t%d\t%zu\t%d\t%.0f\n", tname, nprim, gb, Case::name(k), inst, pts, reps, t);
  }
  std::fflush(stdout);
}

// largest relative error of the Boys values against the long double series (T < 200; values > 1e-30)
inline double boys_error(int N) {
  const Boys bf(N); double F[32], worst = 0; long double X[32];
  for (int i = 0; i < 40000; ++i) {
    const double T = i * 0.00497;
    bf.eval(T, F); Boys::exact(N, T, X);
    for (int n = 0; n <= N; ++n) worst = std::max(worst, (double)std::fabs((F[n] - X[n]) / X[n]));
  }
  return worst;
}

// usage: exe check|time|boys gridfile nprim_list gb_list instance min_ms
template <typename Case> int grid_main(int argc, char** argv) {
  if (argc > 1 && !std::strcmp(argv[1], "boys")) { for (int N = 1; N <= 12; ++N) std::printf("N=%d %.2e\n", N, boys_error(N)); return 0; }
  if (argc < 7) { std::fprintf(stderr, "usage: check|time grid nprims gbs instance min_ms\n"); return 2; }
#if defined(__x86_64__)
  _mm_setcsr(_mm_getcsr() | 0x8040);    // FTZ + DAZ, as linking with -ffast-math does
#endif
  auto ints = [](char* p) { std::vector<int> v; while (*p) { v.push_back((int)std::strtol(p, &p, 10)); if (*p == ',') ++p; } return v; };
  const bool chk = !std::strcmp(argv[1], "check");
  const std::vector<int> nprims = ints(argv[3]), gbs = ints(argv[4]);
  const int inst = std::atoi(argv[5]); const double min_ns = 1e6 * std::atof(argv[6]);
  g_layout_seed = (unsigned)inst;
  const Grid g = read_grid(argv[2]);
  const Boys bf(Case::NMAX);
  volatile char* pad = (volatile char*)__builtin_alloca(64 * ((inst * 23u) % 64u) + 64); pad[0] = 0;   // stack offset
  for (int gb : gbs) for (int n : nprims) {
    if (chk) { check<Case, double>(g, bf, n, gb, "FP64"); check<Case, float>(g, bf, n, gb, "FP32"); }
    else { timing<Case, double>(g, bf, n, gb, inst, min_ns, "FP64"); timing<Case, float>(g, bf, n, gb, inst, min_ns, "FP32"); }
  }
  return 0;
}
#endif
