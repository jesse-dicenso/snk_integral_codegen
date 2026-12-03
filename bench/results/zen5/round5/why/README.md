# Why the PURE kernels gain little or lose (round 5, section 6.6 of ROUND5_REPORT.md)

| file | content |
| --- | --- |
| `counters_gcc_double.txt` | cycles, IPC, L1D read misses and accesses per grid point (`perf_event_open`), PURE / round 4 VRR / HRR kernels, GCC, double, 128- and 120-point batches, nprim = 1, 2, 10 |
| `mk_counters.py` | writes the counter harness for the built objects of a `sweep.py` PURE run (usage in its docstring) |
| `static_profile.md`, `profile.py`, `loops.py` | static profile of the hot loops from `objdump` (vector instructions, FMAs, loads, stores, stack spills and stack broadcasts per iteration) |
| `setup_cost.txt` | per-call setup of the PURE kernels (frame, cos / sin of m phi, B(theta) polynomials), ns per call |
| `tile_bytes_test.txt` | the counters with `SNK_TILE_BYTES` = 16, 32 and 64 KB |
