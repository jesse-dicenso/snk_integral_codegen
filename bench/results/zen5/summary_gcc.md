## cxx: g++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  points: 128000  repeats: 5

Excluded kernels: VRR_S_S, VRR_S_S_SAMECENTER.

Times: mean ± sample standard deviation over 5 repeats, us for 128000 grid points (1000 kernel calls of 128 points).

Precision: median (max) relative standard deviation of the timings over all kernels

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| orig | 2.33% (20.1%) | 2.42% (12.2%) | 3.48% (20.9%) | 2.44% (68.1%) | 2.65% (40.8%) | 4.98% (22.6%) |
| ng1 | 2.10% (77.3%) | 2.03% (43.6%) | 3.41% (45.0%) | 2.05% (21.7%) | 2.35% (38.7%) | 4.54% (57.5%) |
| ng_alg | 2.08% (29.7%) | 2.30% (15.5%) | 3.60% (13.7%) | 1.93% (23.2%) | 2.14% (15.5%) | 5.15% (22.5%) |
| ng_untiled | 2.74% (22.5%) | 2.86% (18.4%) | 4.03% (18.4%) | 1.74% (58.2%) | 2.72% (31.1%) | 4.95% (24.6%) |
| ng_greedy | 4.28% (43.7%) | 3.16% (23.9%) | 3.89% (42.7%) | 2.11% (16.9%) | 2.26% (45.2%) | 4.38% (32.7%) |
| ng | 3.05% (55.4%) | 3.16% (27.9%) | 3.85% (20.5%) | 1.98% (18.7%) | 2.23% (24.2%) | 4.49% (55.1%) |

### ng1 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.49 [0.70 .. 3.47] | 1.49 [0.83 .. 3.69] | 1.42 [0.84 .. 3.62] | 1.72 [0.94 .. 4.56] | 1.62 [0.96 .. 3.89] | 1.50 [0.90 .. 3.34] |
| VRR same-center | 1.01 [0.94 .. 1.13] | 0.99 [0.94 .. 1.04] | 0.98 [0.84 .. 1.15] | 1.05 [0.94 .. 1.16] | 0.99 [0.89 .. 1.06] | 0.99 [0.84 .. 1.13] |
| HRR | 1.05 [0.93 .. 1.33] | 1.05 [0.94 .. 1.28] | 1.00 [0.90 .. 1.17] | 1.15 [0.94 .. 1.78] | 1.12 [0.93 .. 1.56] | 1.03 [0.90 .. 1.16] |
| HRR same-center | 1.01 [0.85 .. 1.15] | 1.00 [0.87 .. 1.08] | 0.97 [0.81 .. 1.12] | 1.02 [0.96 .. 1.12] | 1.01 [0.97 .. 1.07] | 0.97 [0.87 .. 1.10] |
| all | 1.15 [0.70 .. 3.47] | 1.14 [0.83 .. 3.69] | 1.10 [0.81 .. 3.62] | 1.23 [0.94 .. 4.56] | 1.18 [0.89 .. 3.89] | 1.13 [0.84 .. 3.34] |

#### ng1 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.04 | 1.09 | 1.17 | 1.37 | 1.43 | 1.39 | 1.77 | 1.93 |
| VRR | double n=2 |  | 1.07 | 1.10 | 1.18 | 1.34 | 1.41 | 1.43 | 1.79 | 1.92 |
| VRR | double n=10 |  | 0.96 | 1.11 | 1.14 | 1.26 | 1.34 | 1.37 | 1.70 | 1.82 |
| VRR | float n=1 |  | 1.04 | 1.10 | 1.17 | 1.37 | 1.50 | 1.98 | 2.20 | 2.35 |
| VRR | float n=2 |  | 1.07 | 1.08 | 1.17 | 1.31 | 1.50 | 1.75 | 2.04 | 2.15 |
| VRR | float n=10 |  | 1.09 | 1.06 | 1.09 | 1.30 | 1.43 | 1.56 | 1.81 | 1.90 |
| VRR same-center | double n=1 |  | 0.95 | 1.01 | 1.07 | 1.01 | 1.04 | 1.01 | 0.98 | 1.00 |
| VRR same-center | double n=2 |  | 0.99 | 0.98 | 0.99 | 1.01 | 1.00 | 0.99 | 0.98 | 0.99 |
| VRR same-center | double n=10 |  | 0.98 | 0.97 | 0.94 | 1.02 | 1.00 | 0.96 | 0.99 | 0.97 |
| VRR same-center | float n=1 |  | 1.01 | 1.05 | 1.03 | 1.05 | 1.07 | 1.07 | 1.03 | 1.04 |
| VRR same-center | float n=2 |  | 0.99 | 1.00 | 0.96 | 0.99 | 1.02 | 0.98 | 0.99 | 1.00 |
| VRR same-center | float n=10 |  | 1.02 | 0.99 | 0.93 | 0.99 | 1.00 | 1.02 | 1.02 | 0.97 |
| HRR | double n=1 |  |  | 1.08 | 0.98 | 1.12 | 0.99 | 0.96 | 1.05 | 1.14 |
| HRR | double n=2 |  |  | 1.12 | 1.04 | 1.15 | 0.98 | 0.98 | 1.04 | 1.09 |
| HRR | double n=10 |  |  | 1.01 | 1.00 | 1.11 | 1.00 | 1.01 | 0.96 | 1.00 |
| HRR | float n=1 |  |  | 1.19 | 1.05 | 1.13 | 0.99 | 1.04 | 1.20 | 1.32 |
| HRR | float n=2 |  |  | 1.22 | 1.07 | 1.12 | 0.96 | 1.05 | 1.14 | 1.25 |
| HRR | float n=10 |  |  | 1.13 | 1.02 | 1.08 | 0.96 | 1.00 | 1.03 | 1.06 |
| HRR same-center | double n=1 |  |  | 0.98 | 1.15 | 1.01 | 1.01 | 1.02 | 1.03 | 0.96 |
| HRR same-center | double n=2 |  |  | 1.00 | 1.08 | 0.99 | 1.00 | 1.01 | 1.02 | 0.95 |
| HRR same-center | double n=10 |  |  | 0.98 | 0.99 | 0.97 | 0.99 | 1.05 | 1.05 | 0.84 |
| HRR same-center | float n=1 |  |  | 1.00 | 1.05 | 1.03 | 1.01 | 1.00 | 0.99 | 1.06 |
| HRR same-center | float n=2 |  |  | 1.01 | 1.01 | 1.04 | 1.01 | 1.00 | 0.99 | 1.01 |
| HRR same-center | float n=10 |  |  | 0.99 | 1.00 | 1.05 | 1.01 | 1.00 | 0.98 | 0.89 |

### ng_alg vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.00 [1.01 .. 4.52] | 1.99 [1.04 .. 4.78] | 1.80 [0.92 .. 4.53] | 2.41 [0.98 .. 7.56] | 2.29 [1.01 .. 7.50] | 2.03 [0.96 .. 6.34] |
| VRR same-center | 1.03 [0.95 .. 1.30] | 1.00 [0.88 .. 1.22] | 0.98 [0.82 .. 1.16] | 1.06 [0.94 .. 1.29] | 1.00 [0.90 .. 1.27] | 0.98 [0.76 .. 1.14] |
| HRR | 1.20 [0.96 .. 1.49] | 1.25 [1.02 .. 1.48] | 1.20 [1.01 .. 1.36] | 1.42 [1.02 .. 2.04] | 1.45 [1.08 .. 1.87] | 1.31 [1.05 .. 1.55] |
| HRR same-center | 1.02 [0.92 .. 1.14] | 1.02 [0.96 .. 1.12] | 1.01 [0.92 .. 1.10] | 1.04 [0.97 .. 1.30] | 1.04 [0.93 .. 1.27] | 1.02 [0.90 .. 1.21] |
| all | 1.30 [0.92 .. 4.52] | 1.29 [0.88 .. 4.78] | 1.23 [0.82 .. 4.53] | 1.43 [0.94 .. 7.56] | 1.40 [0.90 .. 7.50] | 1.31 [0.76 .. 6.34] |

#### ng_alg vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.05 | 1.10 | 1.28 | 1.74 | 1.86 | 1.97 | 2.56 | 3.16 |
| VRR | double n=2 |  | 1.06 | 1.11 | 1.28 | 1.65 | 1.84 | 2.01 | 2.63 | 3.06 |
| VRR | double n=10 |  | 0.98 | 1.04 | 1.21 | 1.53 | 1.61 | 1.79 | 2.39 | 2.73 |
| VRR | float n=1 |  | 1.05 | 1.12 | 1.28 | 1.70 | 2.05 | 2.76 | 3.46 | 4.39 |
| VRR | float n=2 |  | 1.06 | 1.08 | 1.25 | 1.63 | 2.00 | 2.53 | 3.33 | 4.04 |
| VRR | float n=10 |  | 1.08 | 1.02 | 1.14 | 1.53 | 1.84 | 2.10 | 2.81 | 3.45 |
| VRR same-center | double n=1 |  | 0.97 | 1.02 | 1.11 | 1.02 | 1.04 | 1.02 | 0.99 | 1.06 |
| VRR same-center | double n=2 |  | 1.00 | 1.00 | 0.97 | 1.03 | 1.01 | 1.00 | 0.97 | 1.03 |
| VRR same-center | double n=10 |  | 0.97 | 1.04 | 0.92 | 1.01 | 0.96 | 0.97 | 0.96 | 1.02 |
| VRR same-center | float n=1 |  | 0.97 | 1.05 | 1.04 | 1.09 | 1.06 | 1.05 | 1.04 | 1.08 |
| VRR same-center | float n=2 |  | 0.98 | 1.00 | 0.96 | 1.01 | 1.01 | 0.98 | 1.00 | 1.05 |
| VRR same-center | float n=10 |  | 1.04 | 0.95 | 0.86 | 0.97 | 1.00 | 0.93 | 1.02 | 1.04 |
| HRR | double n=1 |  |  | 1.13 | 1.04 | 1.27 | 1.18 | 1.10 | 1.19 | 1.33 |
| HRR | double n=2 |  |  | 1.15 | 1.09 | 1.35 | 1.21 | 1.17 | 1.25 | 1.34 |
| HRR | double n=10 |  |  | 1.17 | 1.08 | 1.25 | 1.21 | 1.19 | 1.15 | 1.26 |
| HRR | float n=1 |  |  | 1.18 | 1.08 | 1.28 | 1.25 | 1.31 | 1.53 | 1.78 |
| HRR | float n=2 |  |  | 1.22 | 1.12 | 1.34 | 1.26 | 1.37 | 1.54 | 1.76 |
| HRR | float n=10 |  |  | 1.08 | 1.05 | 1.21 | 1.26 | 1.30 | 1.36 | 1.48 |
| HRR same-center | double n=1 |  |  | 0.97 | 1.12 | 0.99 | 1.01 | 1.04 | 1.03 | 1.01 |
| HRR same-center | double n=2 |  |  | 0.97 | 1.09 | 0.99 | 1.00 | 1.01 | 1.03 | 1.04 |
| HRR same-center | double n=10 |  |  | 1.03 | 0.99 | 0.99 | 0.98 | 0.97 | 1.04 | 1.04 |
| HRR same-center | float n=1 |  |  | 0.99 | 1.05 | 1.00 | 1.01 | 1.00 | 0.99 | 1.15 |
| HRR same-center | float n=2 |  |  | 1.02 | 1.01 | 1.00 | 1.00 | 1.00 | 0.98 | 1.17 |
| HRR same-center | float n=10 |  |  | 1.00 | 0.98 | 1.04 | 0.96 | 0.96 | 0.98 | 1.16 |

### ng_untiled vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.39 [0.95 .. 7.76] | 2.33 [1.00 .. 7.64] | 2.01 [0.88 .. 6.54] | 2.49 [1.01 .. 8.41] | 2.41 [1.04 .. 8.17] | 2.13 [0.99 .. 6.87] |
| VRR same-center | 1.03 [0.86 .. 1.44] | 1.00 [0.82 .. 1.40] | 1.00 [0.85 .. 1.15] | 1.09 [0.86 .. 1.54] | 1.02 [0.88 .. 1.41] | 1.01 [0.74 .. 1.28] |
| HRR | 1.32 [1.00 .. 1.70] | 1.39 [1.06 .. 1.70] | 1.34 [1.05 .. 1.56] | 1.45 [1.01 .. 2.15] | 1.51 [1.07 .. 1.99] | 1.41 [1.04 .. 1.67] |
| HRR same-center | 1.04 [0.90 .. 1.18] | 1.04 [0.96 .. 1.22] | 1.05 [0.98 .. 1.23] | 1.09 [0.97 .. 1.48] | 1.09 [0.97 .. 1.40] | 1.08 [0.92 .. 1.27] |
| all | 1.40 [0.86 .. 7.76] | 1.39 [0.82 .. 7.64] | 1.33 [0.85 .. 6.54] | 1.48 [0.86 .. 8.41] | 1.45 [0.88 .. 8.17] | 1.37 [0.74 .. 6.87] |

#### ng_untiled vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.05 | 1.08 | 1.29 | 1.82 | 2.09 | 2.49 | 3.45 | 4.42 |
| VRR | double n=2 |  | 1.07 | 1.09 | 1.27 | 1.74 | 2.04 | 2.43 | 3.44 | 4.12 |
| VRR | double n=10 |  | 0.96 | 1.00 | 1.18 | 1.67 | 1.78 | 1.96 | 2.84 | 3.42 |
| VRR | float n=1 |  | 1.05 | 1.11 | 1.27 | 1.79 | 2.14 | 2.92 | 3.67 | 4.49 |
| VRR | float n=2 |  | 1.07 | 1.11 | 1.25 | 1.71 | 2.10 | 2.70 | 3.60 | 4.29 |
| VRR | float n=10 |  | 1.08 | 1.03 | 1.11 | 1.62 | 1.98 | 2.30 | 3.00 | 3.63 |
| VRR same-center | double n=1 |  | 0.96 | 0.95 | 1.08 | 1.00 | 1.03 | 0.99 | 1.04 | 1.10 |
| VRR same-center | double n=2 |  | 1.00 | 0.99 | 0.97 | 1.01 | 0.98 | 0.98 | 0.98 | 1.06 |
| VRR same-center | double n=10 |  | 0.97 | 1.04 | 0.92 | 1.00 | 0.99 | 1.07 | 1.02 | 0.99 |
| VRR same-center | float n=1 |  | 0.97 | 1.06 | 1.01 | 1.09 | 1.04 | 1.12 | 1.14 | 1.13 |
| VRR same-center | float n=2 |  | 0.99 | 1.01 | 0.95 | 1.01 | 0.96 | 1.02 | 1.05 | 1.10 |
| VRR same-center | float n=10 |  | 1.00 | 0.96 | 0.84 | 0.99 | 0.94 | 1.05 | 1.07 | 1.07 |
| HRR | double n=1 |  |  | 1.11 | 1.03 | 1.24 | 1.17 | 1.23 | 1.41 | 1.56 |
| HRR | double n=2 |  |  | 1.14 | 1.08 | 1.32 | 1.25 | 1.35 | 1.48 | 1.62 |
| HRR | double n=10 |  |  | 1.14 | 1.06 | 1.29 | 1.47 | 1.36 | 1.28 | 1.48 |
| HRR | float n=1 |  |  | 1.18 | 1.07 | 1.28 | 1.19 | 1.37 | 1.62 | 1.83 |
| HRR | float n=2 |  |  | 1.22 | 1.12 | 1.33 | 1.26 | 1.49 | 1.65 | 1.85 |
| HRR | float n=10 |  |  | 1.12 | 1.04 | 1.31 | 1.42 | 1.55 | 1.42 | 1.53 |
| HRR same-center | double n=1 |  |  | 0.97 | 1.13 | 0.95 | 1.00 | 1.04 | 1.05 | 1.06 |
| HRR same-center | double n=2 |  |  | 0.98 | 1.07 | 0.98 | 1.00 | 1.03 | 1.06 | 1.09 |
| HRR same-center | double n=10 |  |  | 1.06 | 0.99 | 0.99 | 0.99 | 1.16 | 1.06 | 1.06 |
| HRR same-center | float n=1 |  |  | 1.00 | 1.05 | 1.00 | 1.01 | 1.02 | 1.09 | 1.28 |
| HRR same-center | float n=2 |  |  | 1.02 | 1.01 | 1.00 | 1.01 | 1.01 | 1.09 | 1.29 |
| HRR same-center | float n=10 |  |  | 0.98 | 0.96 | 1.01 | 0.95 | 1.08 | 1.09 | 1.23 |

### ng_greedy vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.37 [0.86 .. 8.02] | 2.30 [0.91 .. 7.94] | 2.37 [1.01 .. 8.13] | 2.50 [0.93 .. 8.38] | 2.37 [0.94 .. 8.01] | 2.36 [0.92 .. 8.85] |
| VRR same-center | 0.97 [0.61 .. 1.45] | 0.97 [0.76 .. 1.42] | 1.62 [0.87 .. 3.43] | 1.04 [0.71 .. 1.54] | 0.99 [0.79 .. 1.44] | 1.21 [0.74 .. 1.98] |
| HRR | 1.56 [1.09 .. 2.20] | 1.62 [1.07 .. 2.20] | 1.93 [1.08 .. 2.58] | 1.70 [1.08 .. 2.97] | 1.69 [1.13 .. 2.47] | 1.73 [0.89 .. 2.58] |
| HRR same-center | 1.04 [0.90 .. 1.20] | 1.09 [0.97 .. 1.26] | 1.26 [1.04 .. 1.61] | 1.12 [0.86 .. 1.66] | 1.15 [0.87 .. 1.61] | 1.11 [0.92 .. 1.41] |
| all | 1.42 [0.61 .. 8.02] | 1.43 [0.76 .. 7.94] | 1.79 [0.87 .. 8.13] | 1.52 [0.71 .. 8.38] | 1.48 [0.79 .. 8.01] | 1.56 [0.74 .. 8.85] |

#### ng_greedy vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 0.95 | 0.98 | 1.28 | 1.82 | 2.12 | 2.52 | 3.40 | 4.40 |
| VRR | double n=2 |  | 1.00 | 0.97 | 1.23 | 1.75 | 2.05 | 2.48 | 3.41 | 4.10 |
| VRR | double n=10 |  | 1.01 | 1.10 | 1.22 | 1.83 | 2.27 | 2.43 | 3.41 | 4.18 |
| VRR | float n=1 |  | 1.02 | 1.02 | 1.24 | 1.78 | 2.17 | 2.94 | 3.68 | 4.64 |
| VRR | float n=2 |  | 1.00 | 0.97 | 1.19 | 1.70 | 2.13 | 2.68 | 3.61 | 4.21 |
| VRR | float n=10 |  | 1.01 | 0.99 | 1.13 | 1.67 | 2.15 | 2.62 | 3.45 | 4.48 |
| VRR same-center | double n=1 |  | 0.99 | 0.91 | 0.84 | 0.81 | 0.94 | 0.99 | 1.03 | 1.09 |
| VRR same-center | double n=2 |  | 0.98 | 0.95 | 0.89 | 0.87 | 0.93 | 0.99 | 0.99 | 1.06 |
| VRR same-center | double n=10 |  | 0.95 | 1.02 | 0.92 | 1.28 | 1.58 | 1.88 | 2.15 | 2.23 |
| VRR same-center | float n=1 |  | 1.04 | 0.96 | 0.87 | 0.92 | 0.96 | 1.12 | 1.15 | 1.13 |
| VRR same-center | float n=2 |  | 1.02 | 0.95 | 0.87 | 0.85 | 0.93 | 1.03 | 1.07 | 1.10 |
| VRR same-center | float n=10 |  | 1.03 | 0.92 | 0.84 | 0.92 | 1.11 | 1.30 | 1.51 | 1.56 |
| HRR | double n=1 |  |  | 1.09 | 1.13 | 1.59 | 1.41 | 1.38 | 1.74 | 1.89 |
| HRR | double n=2 |  |  | 1.07 | 1.13 | 1.58 | 1.52 | 1.58 | 1.82 | 1.85 |
| HRR | double n=10 |  |  | 1.08 | 1.10 | 1.52 | 2.07 | 2.21 | 2.05 | 2.25 |
| HRR | float n=1 |  |  | 1.08 | 1.16 | 1.41 | 1.52 | 1.57 | 1.90 | 2.25 |
| HRR | float n=2 |  |  | 1.13 | 1.17 | 1.51 | 1.59 | 1.73 | 1.80 | 2.03 |
| HRR | float n=10 |  |  | 0.92 | 0.89 | 1.28 | 1.60 | 1.90 | 1.96 | 2.27 |
| HRR same-center | double n=1 |  |  | 0.90 | 1.18 | 1.06 | 1.05 | 1.00 | 1.08 | 1.03 |
| HRR same-center | double n=2 |  |  | 0.97 | 1.20 | 1.14 | 1.06 | 1.04 | 1.12 | 1.10 |
| HRR same-center | double n=10 |  |  | 1.04 | 1.10 | 1.20 | 1.11 | 1.24 | 1.30 | 1.45 |
| HRR same-center | float n=1 |  |  | 0.89 | 0.95 | 1.02 | 1.07 | 1.09 | 1.09 | 1.34 |
| HRR same-center | float n=2 |  |  | 0.87 | 1.09 | 1.06 | 1.12 | 1.08 | 1.12 | 1.38 |
| HRR same-center | float n=10 |  |  | 0.92 | 1.10 | 1.01 | 0.95 | 1.03 | 1.11 | 1.36 |

### ng vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.40 [1.01 .. 8.08] | 2.34 [1.05 .. 8.14] | 2.33 [0.96 .. 8.59] | 2.51 [0.96 .. 8.36] | 2.42 [1.03 .. 8.30] | 2.36 [1.03 .. 8.99] |
| VRR same-center | 1.05 [0.88 .. 1.49] | 1.01 [0.82 .. 1.42] | 1.64 [0.94 .. 3.45] | 1.10 [0.88 .. 1.56] | 1.04 [0.90 .. 1.44] | 1.23 [0.75 .. 2.00] |
| HRR | 1.57 [1.08 .. 2.24] | 1.62 [1.08 .. 2.22] | 1.93 [1.10 .. 2.57] | 1.70 [1.07 .. 2.78] | 1.68 [1.13 .. 2.31] | 1.72 [0.89 .. 2.57] |
| HRR same-center | 1.07 [0.92 .. 1.21] | 1.10 [0.99 .. 1.27] | 1.26 [1.06 .. 1.63] | 1.11 [0.85 .. 1.63] | 1.15 [0.85 .. 1.60] | 1.14 [0.95 .. 1.42] |
| all | 1.46 [0.88 .. 8.08] | 1.45 [0.82 .. 8.14] | 1.79 [0.94 .. 8.59] | 1.54 [0.85 .. 8.36] | 1.51 [0.85 .. 8.30] | 1.58 [0.75 .. 8.99] |

#### ng vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.04 | 1.09 | 1.29 | 1.83 | 2.11 | 2.54 | 3.51 | 4.28 |
| VRR | double n=2 |  | 1.06 | 1.11 | 1.28 | 1.76 | 2.07 | 2.48 | 3.44 | 4.03 |
| VRR | double n=10 |  | 0.98 | 0.99 | 1.14 | 1.72 | 2.26 | 2.48 | 3.41 | 4.25 |
| VRR | float n=1 |  | 1.05 | 1.10 | 1.27 | 1.78 | 2.17 | 2.92 | 3.67 | 4.59 |
| VRR | float n=2 |  | 1.07 | 1.09 | 1.26 | 1.71 | 2.13 | 2.70 | 3.61 | 4.34 |
| VRR | float n=10 |  | 1.17 | 1.13 | 1.11 | 1.60 | 2.06 | 2.63 | 3.39 | 4.49 |
| VRR same-center | double n=1 |  | 0.98 | 1.00 | 1.12 | 1.02 | 1.04 | 1.00 | 1.05 | 1.11 |
| VRR same-center | double n=2 |  | 0.99 | 1.01 | 0.97 | 1.03 | 0.99 | 0.99 | 0.99 | 1.06 |
| VRR same-center | double n=10 |  | 1.00 | 1.00 | 1.01 | 1.14 | 1.66 | 1.93 | 2.20 | 2.20 |
| VRR same-center | float n=1 |  | 1.03 | 1.07 | 1.03 | 1.10 | 1.05 | 1.12 | 1.15 | 1.13 |
| VRR same-center | float n=2 |  | 1.01 | 1.03 | 0.96 | 1.03 | 0.98 | 1.03 | 1.06 | 1.11 |
| VRR same-center | float n=10 |  | 1.13 | 1.00 | 0.85 | 0.90 | 1.08 | 1.31 | 1.51 | 1.60 |
| HRR | double n=1 |  |  | 1.08 | 1.13 | 1.55 | 1.43 | 1.40 | 1.77 | 1.88 |
| HRR | double n=2 |  |  | 1.08 | 1.13 | 1.58 | 1.54 | 1.57 | 1.84 | 1.83 |
| HRR | double n=10 |  |  | 1.10 | 1.16 | 1.45 | 2.02 | 2.22 | 2.06 | 2.27 |
| HRR | float n=1 |  |  | 1.07 | 1.19 | 1.40 | 1.50 | 1.57 | 1.90 | 2.25 |
| HRR | float n=2 |  |  | 1.13 | 1.17 | 1.49 | 1.58 | 1.73 | 1.83 | 1.97 |
| HRR | float n=10 |  |  | 0.99 | 0.92 | 1.26 | 1.64 | 1.90 | 1.97 | 2.19 |
| HRR same-center | double n=1 |  |  | 0.96 | 1.19 | 1.11 | 1.06 | 1.01 | 1.10 | 1.05 |
| HRR same-center | double n=2 |  |  | 0.99 | 1.19 | 1.15 | 1.08 | 1.04 | 1.13 | 1.11 |
| HRR same-center | double n=10 |  |  | 1.06 | 1.14 | 1.22 | 1.14 | 1.24 | 1.29 | 1.44 |
| HRR same-center | float n=1 |  |  | 0.90 | 0.94 | 1.03 | 1.07 | 1.09 | 1.08 | 1.33 |
| HRR same-center | float n=2 |  |  | 0.85 | 1.10 | 1.07 | 1.12 | 1.08 | 1.12 | 1.36 |
| HRR same-center | float n=10 |  |  | 0.95 | 1.19 | 1.08 | 1.01 | 1.05 | 1.15 | 1.34 |

### Accuracy: max over kernels of max|err| / max|ref| (long double reference, one batch)

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| orig | 4.4e-16 (HRR_G_F) | 1.6e-14 (HRR_F_H) | 4.3e-07 (HRR_F_G) | 8.4e-06 (HRR_F_G) |
| ng1 | 4.6e-16 (HRR_D_F) | 1.8e-14 (HRR_F_G) | 3.4e-07 (HRR_D_F) | 7.4e-06 (HRR_F_H) |
| ng_alg | 5.9e-16 (HRR_F_G) | 1.8e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 7.3e-06 (HRR_F_H) |
| ng_untiled | 5.9e-16 (HRR_F_G) | 2.2e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 6.7e-06 (HRR_F_H) |
| ng_greedy | 5.9e-16 (HRR_F_G) | 2.2e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 6.7e-06 (HRR_F_H) |
| ng | 5.9e-16 (HRR_F_G) | 2.2e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 6.7e-06 (HRR_F_H) |

Kernels more than 10x less accurate than orig (and above 1e-14 double / 1e-6 float): none

### Fastest variant per kernel (time relative to orig; ties within 3% listed)

| kernel | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | ng_alg, ng_untiled (1.13x) | ng_alg, ng_untiled, ng1 (1.15x) | ng_alg, ng_untiled (1.17x) | ng1, ng_untiled, ng_alg (1.19x) | ng1, ng_untiled, ng_alg (1.22x) | ng1, ng_untiled (1.13x) |
| HRR_D_P | ng_greedy, ng (1.12x) | ng, ng_greedy (1.15x) | ng_alg, ng (1.16x) | ng (1.15x) | ng, ng_greedy (1.13x) | ng_alg, ng_untiled, ng1 (1.05x) |
| HRR_P_D | ng_greedy, ng (1.14x) | ng_greedy, ng, ng_alg (1.14x) | ng (1.18x) | ng, ng_greedy (1.23x) | ng_greedy, ng (1.22x) | ng_alg, ng_untiled (1.05x) |
| HRR_D_D | ng_greedy, ng (1.87x) | ng, ng_greedy (1.79x) | ng, ng_greedy (1.73x) | ng_greedy, ng (1.76x) | ng_greedy, ng (1.87x) | ng, ng_untiled, ng_greedy (1.56x) |
| HRR_F_P | ng_greedy, ng (1.47x) | ng, ng_greedy (1.52x) | ng_greedy (1.44x) | ng_greedy, ng (1.31x) | ng_greedy, ng (1.37x) | ng_greedy, ng, ng_alg, ng_untiled (1.21x) |
| HRR_P_F | ng_greedy (1.46x) | ng, ng_greedy (1.45x) | ng_greedy (1.41x) | ng, ng_greedy (1.23x) | ng_greedy, ng (1.35x) | ng_untiled (1.24x) |
| HRR_D_F | ng, ng_greedy (1.34x) | ng (1.49x) | ng_greedy, ng (2.20x) | ng_greedy (1.47x) | ng_greedy, ng (1.56x) | ng, ng_greedy (1.70x) |
| HRR_F_D | ng, ng_greedy (1.42x) | ng, ng_greedy (1.56x) | ng_greedy, ng (2.41x) | ng_greedy, ng (1.44x) | ng_greedy, ng (1.54x) | ng, ng_greedy (1.68x) |
| HRR_G_P | ng, ng_greedy (1.54x) | ng, ng_greedy (1.60x) | ng_greedy (1.84x) | ng_greedy, ng (1.63x) | ng, ng_greedy (1.68x) | ng (1.59x) |
| HRR_P_G | ng, ng_greedy (1.44x) | ng, ng_greedy (1.52x) | ng_greedy, ng (1.87x) | ng_greedy, ng (1.55x) | ng, ng_greedy (1.57x) | ng, ng_greedy (1.60x) |
| HRR_D_G | ng, ng_greedy (1.31x) | ng_greedy, ng (1.51x) | ng_greedy, ng (2.15x) | ng_greedy, ng (1.56x) | ng, ng_greedy (1.78x) | ng_greedy, ng (2.21x) |
| HRR_F_F | ng, ng_greedy (1.36x) | ng, ng_greedy (1.57x) | ng (2.14x) | ng_greedy, ng (1.52x) | ng_greedy, ng (1.72x) | ng, ng_greedy (1.69x) |
| HRR_G_D | ng, ng_greedy (1.34x) | ng_greedy, ng (1.53x) | ng_greedy (2.25x) | ng, ng_greedy (1.50x) | ng, ng_greedy (1.68x) | ng_greedy, ng (2.10x) |
| HRR_H_P | ng, ng_greedy (1.44x) | ng_greedy, ng (1.63x) | ng, ng_greedy (2.39x) | ng_greedy, ng (1.75x) | ng_greedy, ng (1.83x) | ng, ng_greedy (1.82x) |
| HRR_P_H | ng, ng_greedy (1.56x) | ng, ng_greedy (1.66x) | ng, ng_greedy (2.37x) | ng, ng_greedy (1.54x) | ng_greedy, ng (1.66x) | ng, ng_greedy (1.77x) |
| HRR_D_H | ng, ng_greedy (1.57x) | ng_greedy, ng (1.66x) | ng_greedy (1.93x) | ng_greedy, ng (1.56x) | ng, ng_greedy (1.52x) | ng_greedy (1.85x) |
| HRR_F_G | ng (2.00x) | ng (1.95x) | ng (2.19x) | ng, ng_greedy (2.28x) | ng_greedy, ng (2.03x) | ng (2.04x) |
| HRR_G_F | ng, ng_greedy (2.24x) | ng, ng_greedy (2.22x) | ng, ng_greedy (2.33x) | ng, ng_greedy (2.72x) | ng (2.31x) | ng, ng_greedy (2.05x) |
| HRR_H_D | ng (1.58x) | ng, ng_greedy (1.61x) | ng_greedy, ng (1.86x) | ng_greedy, ng (1.56x) | ng_greedy, ng (1.57x) | ng, ng_greedy (1.85x) |
| HRR_I_P | ng, ng_untiled (1.49x) | ng, ng_greedy (1.73x) | ng, ng_greedy (2.04x) | ng, ng_greedy (1.86x) | ng, ng_greedy (1.95x) | ng_greedy, ng (2.08x) |
| HRR_P_I | ng, ng_greedy (1.88x) | ng_greedy, ng (1.94x) | ng, ng_greedy (2.15x) | ng_greedy, ng (1.70x) | ng (1.74x) | ng, ng_greedy (2.02x) |
| HRR_D_I | ng, ng_greedy (2.22x) | ng_greedy, ng (2.02x) | ng_greedy, ng (2.20x) | ng, ng_greedy (2.61x) | ng_greedy (2.24x) | ng_greedy (2.25x) |
| HRR_F_H | ng_greedy, ng (1.93x) | ng_greedy (1.84x) | ng_greedy, ng (2.53x) | ng, ng_greedy (2.36x) | ng_greedy, ng (1.96x) | ng_greedy (2.58x) |
| HRR_G_G | ng, ng_greedy (1.74x) | ng, ng_greedy (1.74x) | ng_greedy, ng (2.58x) | ng (2.39x) | ng, ng_greedy (2.13x) | ng, ng_greedy (2.57x) |
| HRR_H_F | ng_greedy (1.86x) | ng_greedy (1.87x) | ng, ng_greedy (2.45x) | ng, ng_greedy (2.30x) | ng, ng_greedy (1.98x) | ng_greedy, ng (2.40x) |
| HRR_I_D | ng_greedy, ng (2.17x) | ng_greedy, ng (2.04x) | ng (2.12x) | ng_greedy (2.97x) | ng_greedy (2.47x) | ng_greedy (2.28x) |
| HRR_J_P | ng, ng_greedy (1.63x) | ng, ng_greedy (1.71x) | ng_greedy, ng (2.00x) | ng_greedy, ng (1.86x) | ng_greedy (1.82x) | ng (1.97x) |
| HRR_P_J | ng, ng_greedy (1.86x) | ng (1.87x) | ng (2.17x) | ng, ng_greedy (1.68x) | ng, ng_greedy (1.83x) | ng, ng_greedy (2.08x) |
| HRR_P_P_SAMECENTER | orig, ng1, ng_untiled, ng_alg (1.00x) | ng1, orig, ng, ng_untiled (1.00x) | ng, ng_untiled, ng_greedy, ng_alg (1.06x) | ng1, orig, ng_untiled, ng_alg (1.00x) | ng_untiled, ng_alg, ng1, orig (1.02x) | orig, ng_alg, ng1, ng_untiled (1.00x) |
| HRR_D_P_SAMECENTER | ng, ng_greedy (1.21x) | ng, ng_greedy (1.21x) | ng (1.18x) | ng_alg, ng1, ng_untiled (1.06x) | ng, ng_greedy (1.09x) | ng (1.19x) |
| HRR_P_D_SAMECENTER | ng_greedy, ng, ng1, ng_untiled, ng_alg (1.17x) | ng_greedy, ng (1.21x) | ng, ng_greedy (1.10x) | ng_untiled, ng_alg, ng1 (1.06x) | ng, ng_greedy (1.11x) | ng (1.20x) |
| HRR_D_D_SAMECENTER | ng (1.09x) | ng, ng_greedy (1.13x) | ng_greedy, ng (1.14x) | ng, ng_untiled, ng1, ng_alg, orig, ng_greedy (1.01x) | ng, ng_greedy (1.05x) | ng1, ng (1.10x) |
| HRR_F_P_SAMECENTER | ng (1.09x) | ng, ng_greedy (1.18x) | ng, ng_greedy (1.24x) | ng, ng1, ng_greedy (1.06x) | ng_greedy, ng1, ng (1.07x) | ng, ng1 (1.09x) |
| HRR_P_F_SAMECENTER | ng (1.13x) | ng, ng_greedy (1.15x) | ng (1.30x) | ng1, ng, ng_greedy, orig, ng_untiled (1.03x) | ng, ng_greedy (1.10x) | ng, ng_alg (1.06x) |
| HRR_D_F_SAMECENTER | ng1, ng_alg, orig, ng_untiled (1.01x) | ng, ng_greedy, ng1 (1.04x) | ng, ng_greedy (1.10x) | ng, ng_greedy (1.13x) | ng, ng_greedy (1.15x) | ng, orig (1.03x) |
| HRR_F_D_SAMECENTER | ng1, ng_untiled, ng_alg, orig (1.03x) | ng, ng_greedy (1.06x) | ng, ng_greedy (1.13x) | ng_greedy, ng (1.12x) | ng_greedy, ng (1.14x) | ng, ng1, orig, ng_alg, ng_untiled (1.00x) |
| HRR_G_P_SAMECENTER | ng, ng_greedy (1.11x) | ng, ng_greedy (1.10x) | ng, ng_greedy (1.17x) | ng_greedy, ng (1.04x) | ng_greedy, ng (1.10x) | ng1 (1.05x) |
| HRR_P_G_SAMECENTER | ng, ng_greedy (1.18x) | ng (1.12x) | ng (1.16x) | ng, ng_greedy, orig (1.02x) | ng_greedy, ng (1.10x) | ng (1.06x) |
| HRR_D_G_SAMECENTER | ng_alg, ng_untiled, ng1 (1.06x) | ng_untiled, ng_alg, ng, ng1 (1.04x) | ng_greedy, ng (1.25x) | ng_greedy, ng (1.06x) | ng, ng_greedy (1.05x) | ng, ng_untiled, ng_greedy (1.05x) |
| HRR_F_F_SAMECENTER | ng_alg, ng_untiled (1.07x) | ng_alg, ng, ng_untiled, ng_greedy, ng1, orig (1.03x) | ng_greedy, ng (1.22x) | ng_greedy, ng (1.05x) | ng, ng_greedy, ng_untiled (1.06x) | ng_untiled, ng (1.04x) |
| HRR_G_D_SAMECENTER | ng1, ng_untiled, ng_alg, orig (1.01x) | ng, ng_greedy, ng_untiled, ng1, orig (1.03x) | ng_greedy, ng (1.23x) | ng, ng_greedy (1.10x) | ng, ng_greedy (1.08x) | ng_untiled, ng (1.05x) |
| HRR_H_P_SAMECENTER | ng_untiled, ng, ng_greedy, ng1 (1.05x) | ng, ng_greedy (1.08x) | ng, ng_greedy (1.31x) | ng_greedy, ng (1.12x) | ng_greedy, ng (1.12x) | ng_untiled, ng (1.11x) |
| HRR_P_H_SAMECENTER | ng_untiled, ng_alg (1.04x) | ng, ng_greedy (1.07x) | ng, ng_greedy (1.22x) | ng, ng_greedy (1.14x) | ng, ng_greedy (1.10x) | ng_untiled (1.15x) |
| HRR_D_H_SAMECENTER | ng, ng_greedy, ng_untiled (1.07x) | ng_greedy, ng, ng_untiled (1.11x) | ng_greedy (1.26x) | ng_greedy, ng (1.10x) | ng_greedy, ng (1.14x) | ng (1.16x) |
| HRR_F_G_SAMECENTER | ng, ng_greedy, ng_untiled, ng_alg, ng1 (1.05x) | ng, ng_greedy, ng_untiled (1.08x) | ng_greedy, ng (1.32x) | ng_untiled (1.10x) | ng_untiled (1.12x) | ng, ng_untiled (1.09x) |
| HRR_G_F_SAMECENTER | ng, ng_untiled, ng_greedy, ng1, ng_alg (1.04x) | ng, ng_greedy (1.07x) | ng, ng_greedy (1.35x) | ng_untiled (1.10x) | ng_untiled (1.11x) | ng_untiled, ng (1.18x) |
| HRR_H_D_SAMECENTER | ng, ng_greedy (1.09x) | ng, ng_greedy (1.11x) | ng, ng_greedy (1.30x) | ng_greedy, ng, ng_untiled (1.10x) | ng, ng_greedy (1.14x) | ng (1.14x) |
| HRR_I_P_SAMECENTER | ng (1.17x) | ng, ng_greedy (1.22x) | ng_greedy, ng (1.32x) | ng_greedy, ng (1.32x) | ng_greedy, ng (1.29x) | ng, ng_greedy (1.16x) |
| HRR_P_I_SAMECENTER | ng, ng_greedy (1.17x) | ng_greedy, ng (1.21x) | ng, ng_greedy (1.29x) | ng_greedy, ng (1.31x) | ng_greedy, ng (1.29x) | ng, ng_greedy (1.16x) |
| HRR_D_I_SAMECENTER | ng, ng_greedy, ng_untiled (1.11x) | ng, ng_greedy (1.16x) | ng_greedy, ng (1.45x) | ng_untiled (1.20x) | ng_untiled, ng_greedy, ng (1.27x) | ng_greedy, ng (1.28x) |
| HRR_F_H_SAMECENTER | orig (1.00x) | ng, ng_greedy, orig, ng_untiled (1.02x) | ng_greedy, ng (1.40x) | ng_greedy (1.66x) | ng_greedy (1.59x) | ng_greedy, ng (1.38x) |
| HRR_G_G_SAMECENTER | ng_untiled, orig (1.02x) | ng_untiled, ng, orig, ng_greedy (1.01x) | ng_greedy, ng (1.37x) | ng_greedy, ng (1.63x) | ng_greedy, ng (1.61x) | ng, ng_greedy (1.42x) |
| HRR_H_F_SAMECENTER | orig, ng_untiled (1.00x) | ng_untiled, orig, ng_alg, ng (1.01x) | ng_greedy, ng (1.39x) | ng_greedy, ng (1.54x) | ng, ng_greedy (1.48x) | ng_greedy, ng (1.37x) |
| HRR_I_D_SAMECENTER | ng_untiled, ng, ng_greedy (1.10x) | ng, ng_greedy, ng_untiled (1.13x) | ng_greedy, ng (1.44x) | ng_untiled (1.23x) | ng_untiled, ng_greedy, ng (1.24x) | ng, ng_greedy (1.31x) |
| HRR_J_P_SAMECENTER | ng, ng_untiled (1.18x) | ng, ng_greedy (1.27x) | ng, ng_greedy (1.63x) | ng, ng_untiled, ng_greedy (1.21x) | ng, ng_greedy, ng_untiled (1.27x) | ng, ng_greedy (1.39x) |
| HRR_P_J_SAMECENTER | ng_untiled, ng (1.18x) | ng_untiled, ng_greedy, ng (1.22x) | ng_greedy, ng (1.50x) | ng, ng_greedy, ng_untiled (1.21x) | ng_greedy, ng, ng_untiled (1.29x) | ng_greedy (1.39x) |
| VRR_P_S | ng_untiled, ng_alg, ng1, ng (1.05x) | ng1, ng_untiled, ng_alg, ng (1.07x) | ng_greedy, orig, ng (1.01x) | ng_untiled, ng_alg, ng, ng1 (1.05x) | ng_untiled, ng, ng1, ng_alg (1.06x) | ng (1.19x) |
| VRR_S_P | ng_untiled, ng_alg, ng1, ng (1.05x) | ng1, ng_untiled, ng, ng_alg (1.08x) | ng_greedy, orig, ng_alg (1.01x) | ng, ng_untiled, ng1, ng_alg (1.07x) | ng1, ng_untiled, ng, ng_alg (1.08x) | ng (1.15x) |
| VRR_D_S | ng_alg, ng_untiled, ng1 (1.08x) | ng, ng_alg, ng1 (1.05x) | ng_greedy (1.05x) | ng1, ng_untiled, orig (1.02x) | ng_untiled, ng (1.06x) | ng (1.10x) |
| VRR_P_P | ng, ng1, ng_alg, ng_untiled (1.25x) | ng_alg, ng1, ng_untiled, ng (1.26x) | ng1 (1.32x) | ng_alg, ng, ng1 (1.37x) | ng_untiled, ng1, ng_alg, ng (1.22x) | ng, ng1 (1.20x) |
| VRR_S_D | ng (1.04x) | ng, ng_alg, ng_untiled, ng1 (1.05x) | ng_alg (1.10x) | ng_alg, ng, ng_untiled (1.04x) | ng_untiled, ng, ng_alg (1.04x) | ng (1.08x) |
| VRR_D_P | ng_untiled, ng_alg, ng (1.55x) | ng, ng_alg (1.52x) | ng, ng_greedy (1.31x) | ng_alg, ng, ng_untiled (1.55x) | ng_alg, ng, ng_untiled (1.50x) | ng_untiled, ng_alg, ng1 (1.34x) |
| VRR_F_S | ng_greedy, ng_alg, ng, ng_untiled (1.13x) | ng_greedy, ng_untiled, ng, ng_alg (1.17x) | ng_alg (1.35x) | ng_greedy, ng_untiled, ng_alg, ng (1.15x) | ng, ng_greedy, ng_untiled, ng_alg (1.13x) | ng_alg, ng_greedy (1.10x) |
| VRR_P_D | ng_untiled, ng, ng_alg, ng1, ng_greedy (1.44x) | ng_alg, ng1, ng, ng_untiled (1.35x) | ng1, ng_untiled, ng_alg, ng_greedy (1.15x) | ng1, ng_untiled, ng_alg (1.37x) | ng1, ng_untiled, ng_alg, ng (1.33x) | ng_greedy, ng1 (1.15x) |
| VRR_S_F | ng_untiled, ng, ng_alg, ng_greedy (1.12x) | ng_untiled, ng, ng_alg, ng_greedy (1.14x) | ng_greedy (1.25x) | ng_greedy, ng (1.14x) | ng, ng_greedy (1.14x) | ng (1.10x) |
| VRR_D_D | ng_greedy, ng, ng_untiled (2.46x) | ng_greedy, ng, ng_untiled (2.13x) | ng, ng_greedy (2.40x) | ng_greedy, ng_untiled, ng (2.42x) | ng_greedy, ng, ng_untiled (2.06x) | ng, ng_greedy (2.05x) |
| VRR_F_P | ng_greedy, ng, ng_untiled (2.63x) | ng, ng_greedy, ng_untiled (2.60x) | ng_untiled, ng, ng_greedy (2.54x) | ng_untiled, ng_greedy, ng (2.55x) | ng_greedy, ng, ng_untiled (2.43x) | ng_greedy, ng (2.31x) |
| VRR_G_S | ng_untiled, ng, ng_alg, ng_greedy (1.26x) | ng_alg, ng_untiled, ng (1.27x) | ng_greedy (1.29x) | ng_untiled, ng_alg, ng, ng_greedy (1.24x) | ng_alg, ng_untiled, ng (1.27x) | ng_alg, ng_greedy (1.24x) |
| VRR_P_F | ng, ng_greedy, ng_untiled (2.03x) | ng_greedy, ng, ng_untiled (1.95x) | ng_greedy, ng (2.06x) | ng, ng_greedy (2.00x) | ng_greedy, ng, ng_untiled (1.89x) | ng_untiled, ng (1.84x) |
| VRR_S_G | ng_untiled, ng, ng_alg, ng_greedy (1.25x) | ng_alg, ng_untiled, ng, ng_greedy (1.27x) | ng_greedy (1.32x) | ng_untiled, ng_alg, ng, ng_greedy (1.24x) | ng_untiled, ng_alg, ng, ng_greedy (1.27x) | ng_untiled, ng_alg, ng_greedy (1.30x) |
| VRR_D_F | ng_greedy, ng (2.19x) | ng, ng_greedy (2.08x) | ng, ng_greedy (2.71x) | ng, ng_greedy (2.40x) | ng, ng_greedy (2.27x) | ng, ng_greedy (2.51x) |
| VRR_F_D | ng_greedy, ng (2.99x) | ng_greedy, ng, ng_untiled (2.68x) | ng_greedy (3.13x) | ng, ng_greedy, ng_untiled (3.22x) | ng, ng_greedy (3.04x) | ng, ng_greedy (3.09x) |
| VRR_G_P | ng_greedy, ng, ng_untiled (3.44x) | ng, ng_greedy, ng_untiled (3.46x) | ng, ng_greedy (3.22x) | ng, ng_greedy, ng_untiled (3.32x) | ng, ng_untiled, ng_greedy (3.22x) | ng_untiled (3.11x) |
| VRR_H_S | ng_alg, ng, ng_untiled, ng_greedy (1.40x) | ng_alg, ng, ng_untiled, ng_greedy (1.41x) | ng_alg, ng_greedy, ng_untiled (1.40x) | ng_untiled, ng_alg, ng, ng_greedy (1.42x) | ng_alg, ng_greedy, ng_untiled, ng (1.46x) | ng_greedy, ng_alg, ng_untiled (1.34x) |
| VRR_P_G | ng_alg, ng_greedy, ng_untiled, ng (1.96x) | ng, ng_greedy, ng_untiled (1.99x) | ng, ng_greedy (2.74x) | ng_greedy, ng, ng_untiled, ng_alg (1.93x) | ng, ng_untiled, ng_greedy (1.98x) | ng_greedy, ng (2.29x) |
| VRR_S_H | ng_greedy, ng_alg, ng, ng_untiled (1.50x) | ng_alg, ng, ng_untiled, ng_greedy (1.45x) | ng_greedy, ng_untiled, ng, ng_alg (1.36x) | ng_greedy, ng_alg, ng_untiled, ng (1.52x) | ng_greedy, ng, ng_alg, ng_untiled (1.48x) | ng_alg (1.44x) |
| VRR_D_G | ng_untiled, ng, ng_greedy (2.04x) | ng, ng_greedy, ng_untiled (2.00x) | ng_greedy, ng (2.03x) | ng_greedy, ng, ng_untiled (3.00x) | ng, ng_untiled, ng_alg, ng_greedy (2.44x) | ng_greedy, ng (2.17x) |
| VRR_F_F | ng_greedy, ng, ng_untiled (2.91x) | ng, ng_greedy, ng_untiled (3.07x) | ng (3.10x) | ng_alg (3.46x) | ng_alg (3.09x) | ng, ng_greedy (2.97x) |
| VRR_G_D | ng, ng_greedy, ng_untiled (3.39x) | ng, ng_greedy, ng_untiled (3.56x) | ng_greedy, ng (3.24x) | ng_alg (3.93x) | ng, ng_untiled (3.85x) | ng_greedy, ng (3.58x) |
| VRR_H_P | ng (4.50x) | ng_greedy, ng (3.87x) | ng_greedy, ng (3.40x) | ng_greedy, ng, ng_untiled (6.51x) | ng_greedy, ng, ng_untiled (5.21x) | ng, ng_greedy (4.28x) |
| VRR_I_S | ng, ng_greedy, ng_untiled (1.82x) | ng_greedy, ng, ng_untiled (1.80x) | ng, ng_greedy (1.93x) | ng_greedy, ng_untiled, ng (1.81x) | ng_untiled, ng, ng_greedy (1.77x) | ng_untiled, ng_greedy (1.87x) |
| VRR_P_H | ng_greedy, ng, ng_untiled (2.32x) | ng_greedy, ng, ng_untiled (2.10x) | ng, ng_greedy (2.53x) | ng_greedy, ng_untiled, ng (2.44x) | ng_greedy, ng_untiled, ng (2.33x) | ng, ng_greedy (2.81x) |
| VRR_S_I | ng, ng_greedy, ng_untiled (1.79x) | ng_greedy, ng, ng_untiled (1.80x) | ng_greedy, ng_untiled (1.82x) | ng_greedy, ng, ng_untiled (1.77x) | ng_untiled, ng, ng_greedy (1.81x) | ng_untiled, ng, ng_greedy (1.80x) |
| VRR_D_H | ng, ng_greedy, ng_untiled (2.49x) | ng_greedy, ng_untiled, ng (2.68x) | ng_greedy, ng, ng_untiled (2.38x) | ng1 (2.82x) | ng1, ng_greedy, ng, ng_untiled, ng_alg (2.67x) | ng, ng_untiled (2.45x) |
| VRR_F_G | ng, ng_greedy, ng_untiled (3.87x) | ng_greedy, ng_untiled, ng (3.80x) | ng, ng_greedy (4.62x) | ng_untiled, ng_greedy, ng (4.23x) | ng_untiled, ng_alg, ng, ng_greedy (3.93x) | ng_greedy (4.89x) |
| VRR_G_F | ng, ng_untiled (5.64x) | ng, ng_untiled (5.64x) | ng (6.85x) | ng, ng_greedy, ng_untiled, ng_alg (5.54x) | ng, ng_greedy, ng_untiled, ng_alg (5.70x) | ng (7.26x) |
| VRR_H_D | ng_greedy, ng, ng_untiled (5.89x) | ng, ng_untiled, ng_greedy (6.17x) | ng (5.83x) | ng_untiled, ng_greedy, ng (5.96x) | ng_greedy, ng_untiled, ng (6.21x) | ng_greedy (6.09x) |
| VRR_I_P | ng, ng_greedy (6.12x) | ng_greedy, ng_untiled, ng (5.75x) | ng, ng_greedy (4.91x) | ng_greedy, ng_untiled, ng (6.32x) | ng_greedy, ng, ng_untiled (6.15x) | ng_greedy, ng (5.03x) |
| VRR_J_S | ng, ng_untiled, ng_greedy (2.10x) | ng, ng_greedy, ng_untiled (2.05x) | ng_greedy (2.02x) | ng_greedy, ng_untiled, ng (2.14x) | ng_untiled, ng_greedy, ng (2.10x) | ng, ng_greedy, ng_untiled (1.96x) |
| VRR_P_I | ng, ng_greedy, ng_untiled (2.64x) | ng, ng_greedy, ng_untiled (2.42x) | ng_greedy (2.28x) | ng, ng_greedy, ng_untiled (3.29x) | ng_greedy, ng, ng_untiled (2.87x) | ng, ng_greedy (2.43x) |
| VRR_S_J | ng_untiled, ng, ng_greedy (2.12x) | ng_untiled, ng_greedy, ng (2.09x) | ng_greedy, ng (2.05x) | ng_greedy, ng_untiled, ng (2.16x) | ng_greedy, ng, ng_untiled (2.15x) | ng_untiled, ng_greedy, ng (2.00x) |
| VRR_D_I | ng, ng_greedy, ng_untiled (3.77x) | ng_untiled, ng (3.36x) | ng (3.34x) | ng_alg (3.90x) | ng_untiled, ng_alg, ng (3.28x) | ng, ng_greedy (4.10x) |
| VRR_F_H | ng_untiled (3.75x) | ng_untiled, ng_greedy (3.67x) | ng (4.24x) | ng_alg (4.30x) | ng_alg, ng_untiled (4.02x) | ng, ng_greedy (3.99x) |
| VRR_G_G | ng_untiled (5.70x) | ng_untiled, ng_greedy (5.12x) | ng_greedy (6.14x) | ng_greedy, ng (6.13x) | ng_greedy, ng (5.87x) | ng_greedy (6.80x) |
| VRR_H_F | ng_greedy, ng, ng_untiled (6.86x) | ng, ng_greedy, ng_untiled (6.72x) | ng_greedy (7.98x) | ng_greedy, ng_untiled, ng (7.07x) | ng, ng_untiled (7.05x) | ng (8.69x) |
| VRR_I_D | ng, ng_greedy (8.08x) | ng, ng_greedy (8.14x) | ng (8.59x) | ng_untiled, ng_greedy, ng (8.41x) | ng, ng_untiled (8.30x) | ng, ng_greedy (8.99x) |
| VRR_J_P | ng, ng_greedy, ng_untiled (6.97x) | ng_greedy, ng_untiled, ng (6.45x) | ng (5.56x) | ng, ng_untiled, ng_greedy (7.17x) | ng_greedy, ng, ng_untiled (6.99x) | ng_greedy, ng (5.92x) |
| VRR_K_S | ng_untiled, ng, ng_greedy (2.54x) | ng_greedy, ng_untiled (2.19x) | ng_greedy, ng (2.13x) | ng_greedy, ng, ng_untiled (2.65x) | ng, ng_greedy, ng_untiled (2.31x) | ng_greedy, ng (2.17x) |
| VRR_P_J | ng, ng_greedy (3.74x) | ng_untiled (3.54x) | ng_greedy, ng (3.29x) | ng_untiled, ng_greedy, ng (3.89x) | ng_greedy, ng_untiled, ng (3.71x) | ng, ng_greedy (3.28x) |
| VRR_S_K | ng, ng_untiled (2.53x) | ng, ng_greedy, ng_untiled (2.17x) | ng, ng_greedy (2.16x) | ng_greedy, ng_untiled, ng (2.66x) | ng_greedy, ng_untiled, ng (2.31x) | ng, ng_greedy (2.15x) |
| VRR_P_S_SAMECENTER | ng_greedy, orig, ng (1.01x) | ng_untiled, orig, ng_alg, ng1, ng (1.00x) | ng, orig (1.02x) | ng_greedy, ng, orig (1.03x) | ng_greedy, ng1, orig, ng, ng_untiled, ng_alg (1.00x) | ng (1.12x) |
| VRR_S_P_SAMECENTER | orig, ng_untiled (1.00x) | ng_untiled, ng_alg, orig, ng_greedy, ng, ng1 (1.00x) | orig, ng (1.00x) | ng, ng_greedy, ng1 (1.05x) | ng_greedy, ng (1.03x) | ng (1.13x) |
| VRR_D_S_SAMECENTER | ng_alg, ng1, orig (1.02x) | ng1, ng, ng_alg, orig, ng_untiled (1.01x) | ng_alg, ng_untiled, ng_greedy (1.05x) | ng_untiled, ng1, ng_alg, ng, ng_greedy (1.05x) | ng, ng_untiled, orig, ng_alg, ng_greedy (1.01x) | ng, orig, ng1 (1.01x) |
| VRR_P_P_SAMECENTER | ng_alg, ng1, ng (1.04x) | ng, orig, ng_alg, ng_untiled (1.01x) | ng_untiled, ng_alg, ng_greedy (1.04x) | ng (1.16x) | ng, ng1 (1.06x) | orig, ng, ng1, ng_untiled (1.00x) |
| VRR_S_D_SAMECENTER | ng, ng_untiled, ng1, ng_alg, orig, ng_greedy (1.02x) | orig, ng, ng_untiled, ng_alg, ng1, ng_greedy (1.00x) | ng_untiled, ng_alg, ng_greedy (1.04x) | ng1, ng_untiled, ng_alg, ng, orig (1.03x) | ng_untiled, ng_alg, ng, ng1, orig (1.01x) | ng, orig, ng1 (1.00x) |
| VRR_D_P_SAMECENTER | ng1, ng_alg, ng (1.05x) | orig (1.00x) | orig, ng (1.00x) | ng, ng_alg (1.06x) | orig (1.00x) | orig (1.00x) |
| VRR_F_S_SAMECENTER | ng_alg (1.18x) | ng, ng_untiled, ng_alg (1.07x) | orig, ng1, ng_alg, ng_untiled (1.00x) | ng1, ng_untiled (1.08x) | ng, ng1, orig, ng_alg, ng_untiled (1.02x) | orig, ng_alg, ng1 (1.00x) |
| VRR_P_D_SAMECENTER | ng, orig, ng_alg, ng1 (1.00x) | orig (1.00x) | ng (1.15x) | ng_alg, orig (1.02x) | orig (1.00x) | orig (1.00x) |
| VRR_S_F_SAMECENTER | ng (1.31x) | ng (1.10x) | orig (1.00x) | ng1, ng, ng_alg (1.10x) | orig, ng_untiled, ng_alg, ng1, ng (1.00x) | orig (1.00x) |
| VRR_D_D_SAMECENTER | ng, ng1, ng_alg (1.04x) | ng1, ng_alg, orig, ng_untiled (1.01x) | ng_greedy (1.42x) | ng_alg, ng1 (1.11x) | ng_alg, ng1, ng_untiled, orig (1.01x) | orig, ng_untiled, ng_alg (1.00x) |
| VRR_F_P_SAMECENTER | ng, ng_alg, orig (1.03x) | ng_alg, ng_untiled (1.06x) | ng_greedy (1.28x) | ng, ng_untiled, ng_alg (1.14x) | ng, orig, ng_untiled, ng1 (1.01x) | orig, ng_untiled (1.00x) |
| VRR_G_S_SAMECENTER | ng1, ng, ng_untiled, ng_alg (1.04x) | ng, ng_alg (1.07x) | ng_greedy (1.18x) | ng (1.06x) | ng (1.08x) | ng1 (1.08x) |
| VRR_P_F_SAMECENTER | ng_alg, ng1, ng_untiled (1.03x) | ng_untiled, ng, ng_alg (1.05x) | ng_greedy (1.37x) | ng_untiled, ng_alg, ng (1.16x) | ng_alg, ng, ng_untiled, orig (1.02x) | ng_untiled, ng_alg, ng1 (1.04x) |
| VRR_S_G_SAMECENTER | ng_alg, ng, orig, ng1 (1.02x) | ng (1.06x) | ng_greedy (1.16x) | ng, ng_alg, ng_untiled (1.09x) | ng (1.09x) | ng1, orig, ng_alg (1.01x) |
| VRR_D_F_SAMECENTER | ng_greedy, ng, ng_untiled, ng1, ng_alg, orig (1.03x) | orig, ng1, ng_alg (1.00x) | ng (2.31x) | ng_untiled, ng_greedy, ng (1.15x) | ng_alg, ng1, orig, ng_untiled (1.02x) | ng_greedy (1.30x) |
| VRR_F_D_SAMECENTER | ng_untiled, ng_alg, ng (1.04x) | orig, ng1, ng_alg, ng_untiled (1.00x) | ng, ng_greedy (2.18x) | ng, ng_greedy, ng_untiled (1.14x) | ng1, ng_alg, orig, ng_greedy, ng (1.01x) | ng (1.41x) |
| VRR_G_P_SAMECENTER | orig, ng1 (1.00x) | ng_alg, orig, ng1 (1.01x) | ng (1.88x) | ng1, ng_alg, orig (1.02x) | orig, ng1, ng_alg (1.00x) | ng, ng_greedy (1.06x) |
| VRR_H_S_SAMECENTER | ng (1.13x) | ng, ng_alg (1.05x) | ng (1.10x) | ng1, ng_untiled (1.15x) | ng1, ng (1.06x) | ng_greedy, orig, ng1 (1.01x) |
| VRR_P_G_SAMECENTER | ng1, ng, ng_alg, ng_untiled (1.03x) | orig, ng_alg, ng1 (1.00x) | ng (1.85x) | ng_alg (1.09x) | ng_alg, ng1, orig (1.03x) | ng_alg (1.08x) |
| VRR_S_H_SAMECENTER | ng_alg, ng_untiled, ng, ng1 (1.15x) | ng, ng_alg (1.08x) | ng (1.07x) | ng1, ng, ng_untiled (1.13x) | ng1, ng (1.05x) | ng_greedy, orig (1.02x) |
| VRR_D_G_SAMECENTER | ng1, orig, ng_alg, ng_untiled (1.00x) | ng1, orig, ng_alg (1.01x) | ng (2.52x) | ng, ng_greedy, ng_untiled (1.18x) | ng, ng_greedy, ng_untiled, orig (1.02x) | ng, ng_greedy (1.36x) |
| VRR_F_F_SAMECENTER | ng_alg, ng1, orig (1.01x) | ng_alg, orig, ng1 (1.00x) | ng, ng_greedy (2.74x) | ng, ng_greedy, ng_untiled (1.23x) | ng, ng_greedy, ng_untiled (1.03x) | ng_greedy, ng (1.41x) |
| VRR_G_D_SAMECENTER | ng_alg, ng1, orig (1.01x) | ng_alg, orig, ng1 (1.01x) | ng_greedy, ng (2.40x) | ng, ng_greedy, ng_untiled (1.12x) | ng_greedy, ng, orig (1.01x) | ng, ng_greedy (1.26x) |
| VRR_H_P_SAMECENTER | ng, ng_alg, ng_untiled, ng_greedy, ng1 (1.06x) | ng_untiled, ng_greedy, ng, ng_alg, orig (1.03x) | ng, ng_greedy (1.93x) | ng, ng_greedy, ng_untiled (1.12x) | ng, ng_greedy (1.04x) | ng, ng_greedy (1.47x) |
| VRR_I_S_SAMECENTER | ng, ng_greedy, ng_alg, ng1, ng_untiled (1.04x) | ng, ng_greedy, ng_untiled (1.06x) | ng (1.19x) | ng_untiled, ng1, ng_greedy, ng, ng_alg (1.05x) | ng_greedy, ng_untiled, ng, ng_alg (1.04x) | ng_untiled, ng (1.20x) |
| VRR_P_H_SAMECENTER | ng_alg, ng, ng1, ng_untiled, ng_greedy, orig (1.02x) | orig, ng_alg, ng1, ng, ng_greedy, ng_untiled (1.00x) | ng_greedy, ng (2.31x) | ng_untiled, ng, ng_greedy (1.16x) | ng, ng_greedy, ng_untiled (1.08x) | ng, ng_greedy (1.51x) |
| VRR_S_I_SAMECENTER | ng_alg, ng, ng_greedy, ng_untiled, ng1, orig (1.03x) | ng, ng_untiled, ng_greedy (1.07x) | ng, ng_untiled (1.15x) | ng_untiled, ng_greedy, ng, ng1, ng_alg (1.03x) | ng_greedy, ng, ng_untiled, orig (1.02x) | ng_untiled, ng (1.11x) |
| VRR_D_H_SAMECENTER | orig, ng_alg, ng1 (1.00x) | orig, ng1, ng_alg (1.00x) | ng_greedy, ng (2.86x) | ng_untiled, ng_greedy, ng_alg, ng (1.06x) | ng_greedy, ng, ng_untiled, orig, ng1, ng_alg (1.02x) | ng (1.68x) |
| VRR_F_G_SAMECENTER | ng1, ng_alg (1.04x) | orig, ng1 (1.00x) | ng, ng_greedy (3.45x) | ng, ng_untiled, ng_greedy (1.10x) | ng_greedy, ng_untiled, ng, orig, ng1, ng_alg (1.01x) | ng, ng_greedy (1.98x) |
| VRR_G_F_SAMECENTER | orig (1.00x) | orig (1.00x) | ng (3.40x) | ng, ng_untiled, ng_greedy (1.13x) | ng, ng_greedy, ng1 (1.03x) | ng, ng_greedy (2.00x) |
| VRR_H_D_SAMECENTER | ng_alg, orig (1.03x) | orig, ng1 (1.00x) | ng (2.57x) | ng_untiled, ng_greedy, ng (1.10x) | orig, ng_alg, ng1, ng_greedy, ng_untiled (1.00x) | ng_greedy (1.58x) |
| VRR_I_P_SAMECENTER | ng_untiled, ng (1.11x) | ng_untiled, ng, ng_greedy (1.07x) | ng, ng_greedy (1.95x) | ng_greedy, ng_untiled, ng (1.13x) | ng_greedy, ng, ng_untiled (1.04x) | ng, ng_greedy (1.36x) |
| VRR_J_S_SAMECENTER | ng, ng_greedy (1.32x) | ng, ng_greedy (1.21x) | ng, ng_greedy (1.26x) | ng, ng_greedy, ng_untiled (1.32x) | ng_greedy, ng, ng_untiled (1.21x) | ng_greedy, ng_untiled (1.25x) |
| VRR_P_I_SAMECENTER | orig, ng_untiled, ng, ng_alg, ng_greedy (1.00x) | orig, ng1, ng_alg (1.00x) | ng, ng_greedy (1.96x) | ng_untiled, ng, ng_greedy (1.10x) | ng, ng_greedy, ng_untiled (1.06x) | ng, ng_greedy (1.36x) |
| VRR_S_J_SAMECENTER | ng, ng_greedy (1.30x) | ng_greedy, ng_untiled, ng (1.21x) | ng, ng_greedy (1.33x) | ng_greedy, ng (1.33x) | ng_greedy, ng_untiled, ng (1.20x) | ng_untiled, ng (1.27x) |
| VRR_D_I_SAMECENTER | ng1, ng_alg, orig, ng_untiled, ng (1.01x) | orig, ng1, ng_alg (1.00x) | ng_greedy (2.76x) | ng_alg, ng1, ng, ng_greedy, ng_untiled (1.03x) | ng, ng_untiled, ng_greedy (1.04x) | ng (1.88x) |
| VRR_F_H_SAMECENTER | ng_alg, ng1, orig (1.02x) | ng1, ng_alg, orig (1.01x) | ng_greedy (3.03x) | ng1, ng_alg (1.06x) | ng1, ng_alg (1.06x) | ng_greedy (1.74x) |
| VRR_G_G_SAMECENTER | ng, orig, ng_untiled, ng_alg, ng_greedy, ng1 (1.00x) | orig, ng_alg, ng1 (1.00x) | ng (2.89x) | ng1, ng_alg, ng_untiled, ng_greedy, ng (1.06x) | ng, ng_untiled, ng_greedy, ng1, orig (1.02x) | ng (1.72x) |
| VRR_H_F_SAMECENTER | ng, ng_untiled, ng_greedy (1.06x) | orig, ng1, ng, ng_greedy, ng_untiled, ng_alg (1.00x) | ng_greedy (2.88x) | ng1 (1.08x) | ng, ng_untiled, ng1, ng_greedy, orig, ng_alg (1.02x) | ng (1.65x) |
| VRR_I_D_SAMECENTER | ng, ng_untiled, ng_greedy (1.06x) | ng_greedy, ng, ng_untiled, orig (1.03x) | ng_greedy, ng (2.81x) | ng_untiled, ng_greedy, ng, ng_alg, ng1 (1.05x) | ng_untiled, ng_greedy, ng (1.05x) | ng_greedy, ng (1.83x) |
| VRR_J_P_SAMECENTER | ng_untiled, ng, ng_greedy (1.10x) | ng_untiled, ng_greedy, ng (1.09x) | ng_greedy, ng (1.84x) | ng_untiled, ng_greedy, ng, ng1, ng_alg (1.05x) | ng, ng_untiled, ng_greedy, orig, ng_alg, ng1 (1.01x) | ng, ng_greedy (1.52x) |
| VRR_K_S_SAMECENTER | ng, ng_greedy (1.49x) | ng, ng_greedy, ng_untiled (1.42x) | ng, ng_greedy (1.46x) | ng, ng_greedy, ng_untiled (1.56x) | ng_greedy, ng, ng_untiled (1.43x) | ng, ng_greedy (1.35x) |
| VRR_P_J_SAMECENTER | ng, ng_untiled (1.07x) | ng_greedy, ng, ng_untiled (1.05x) | ng, ng_greedy (1.88x) | ng, ng_greedy, ng_untiled (1.09x) | ng_untiled, ng_greedy, ng (1.07x) | ng_greedy, ng (1.54x) |
| VRR_S_K_SAMECENTER | ng, ng_greedy (1.46x) | ng, ng_untiled, ng_greedy (1.41x) | ng, ng_greedy (1.53x) | ng, ng_greedy, ng_untiled (1.54x) | ng_greedy, ng, ng_untiled (1.44x) | ng (1.39x) |

### Per kernel: double, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 126.1 ± 6.7 | 116.3 ± 7.6 | 112.0 ± 6.1 | 113.7 ± 5.4 | 115.7 ± 5.0 | 116.7 ± 3.8 | 1.08 ± 0.09 | 1.13 ± 0.09 | 1.11 ± 0.08 | 1.09 ± 0.08 | 1.08 ± 0.07 |
| HRR_D_P | 273.3 ± 4.1 | 290.7 ± 3.6 | 272.0 ± 1.9 | 272.1 ± 5.0 | 244.9 ± 1.3 | 244.9 ± 1.3 | 0.94 ± 0.02 | 1.00 ± 0.02 | 1.00 ± 0.02 | 1.12 ± 0.02 | 1.12 ± 0.02 |
| HRR_P_D | 281.9 ± 1.9 | 276.3 ± 3.2 | 262.3 ± 5.5 | 266.3 ± 4.1 | 246.4 ± 2.1 | 246.6 ± 1.6 | 1.02 ± 0.01 | 1.07 ± 0.02 | 1.06 ± 0.02 | 1.14 ± 0.01 | 1.14 ± 0.01 |
| HRR_D_D | 1200.8 ± 40.8 | 904.6 ± 18.0 | 806.0 ± 13.0 | 837.0 ± 84.9 | 643.4 ± 19.3 | 650.8 ± 34.7 | 1.33 ± 0.05 | 1.49 ± 0.06 | 1.43 ± 0.15 | 1.87 ± 0.08 | 1.85 ± 0.12 |
| HRR_F_P | 710.8 ± 22.2 | 685.3 ± 3.5 | 615.4 ± 9.4 | 631.1 ± 12.3 | 484.9 ± 6.8 | 496.5 ± 11.2 | 1.04 ± 0.03 | 1.15 ± 0.04 | 1.13 ± 0.04 | 1.47 ± 0.05 | 1.43 ± 0.06 |
| HRR_P_F | 727.8 ± 42.8 | 706.4 ± 2.9 | 618.1 ± 7.6 | 620.1 ± 7.1 | 497.4 ± 6.8 | 516.4 ± 22.5 | 1.03 ± 0.06 | 1.18 ± 0.07 | 1.17 ± 0.07 | 1.46 ± 0.09 | 1.41 ± 0.10 |
| HRR_D_F | 2224.0 ± 43.7 | 2325.5 ± 8.3 | 2075.3 ± 19.7 | 2077.3 ± 55.8 | 1660.6 ± 82.8 | 1660.3 ± 60.7 | 0.96 ± 0.02 | 1.07 ± 0.02 | 1.07 ± 0.04 | 1.34 ± 0.07 | 1.34 ± 0.06 |
| HRR_F_D | 2271.6 ± 50.3 | 2275.6 ± 20.3 | 2008.5 ± 17.6 | 2063.8 ± 86.4 | 1620.0 ± 74.6 | 1601.7 ± 71.4 | 1.00 ± 0.02 | 1.13 ± 0.03 | 1.10 ± 0.05 | 1.40 ± 0.07 | 1.42 ± 0.07 |
| HRR_G_P | 1556.1 ± 72.7 | 1544.8 ± 45.4 | 1215.9 ± 11.4 | 1227.3 ± 46.2 | 1028.8 ± 39.0 | 1012.5 ± 46.5 | 1.01 ± 0.06 | 1.28 ± 0.06 | 1.27 ± 0.08 | 1.51 ± 0.09 | 1.54 ± 0.10 |
| HRR_P_G | 1561.9 ± 30.7 | 1583.2 ± 6.8 | 1265.8 ± 5.6 | 1259.3 ± 35.1 | 1110.4 ± 99.4 | 1085.9 ± 72.0 | 0.99 ± 0.02 | 1.23 ± 0.02 | 1.24 ± 0.04 | 1.41 ± 0.13 | 1.44 ± 0.10 |
| HRR_D_G | 4618.4 ± 46.9 | 4860.9 ± 58.4 | 4558.6 ± 180.1 | 3757.8 ± 68.0 | 3588.7 ± 170.9 | 3535.5 ± 64.7 | 0.95 ± 0.01 | 1.01 ± 0.04 | 1.23 ± 0.03 | 1.29 ± 0.06 | 1.31 ± 0.03 |
| HRR_F_F | 5682.0 ± 105.5 | 6028.5 ± 81.3 | 5890.8 ± 115.9 | 4902.8 ± 103.4 | 4183.7 ± 88.0 | 4163.0 ± 112.1 | 0.94 ± 0.02 | 0.96 ± 0.03 | 1.16 ± 0.03 | 1.36 ± 0.04 | 1.36 ± 0.04 |
| HRR_G_D | 4536.1 ± 51.2 | 4683.2 ± 169.8 | 4158.7 ± 122.2 | 3605.9 ± 117.1 | 3434.7 ± 21.0 | 3392.2 ± 25.6 | 0.97 ± 0.04 | 1.09 ± 0.03 | 1.26 ± 0.04 | 1.32 ± 0.02 | 1.34 ± 0.02 |
| HRR_H_P | 2858.6 ± 68.3 | 2963.6 ± 48.6 | 2315.7 ± 22.6 | 2308.3 ± 138.3 | 2006.4 ± 83.8 | 1979.0 ± 51.7 | 0.96 ± 0.03 | 1.23 ± 0.03 | 1.24 ± 0.08 | 1.42 ± 0.07 | 1.44 ± 0.05 |
| HRR_P_H | 3087.4 ± 28.9 | 3120.5 ± 61.7 | 2487.1 ± 28.0 | 2406.5 ± 60.4 | 1996.0 ± 90.3 | 1980.3 ± 103.5 | 0.99 ± 0.02 | 1.24 ± 0.02 | 1.28 ± 0.03 | 1.55 ± 0.07 | 1.56 ± 0.08 |
| HRR_D_H | 8203.2 ± 99.0 | 8508.8 ± 140.0 | 7647.7 ± 127.4 | 6696.9 ± 201.0 | 5248.8 ± 236.0 | 5219.5 ± 199.7 | 0.96 ± 0.02 | 1.07 ± 0.02 | 1.22 ± 0.04 | 1.56 ± 0.07 | 1.57 ± 0.06 |
| HRR_F_G | 14402.3 ± 291.5 | 11987.0 ± 271.2 | 11137.3 ± 235.7 | 9440.3 ± 199.2 | 7465.5 ± 768.0 | 7184.8 ± 223.2 | 1.20 ± 0.04 | 1.29 ± 0.04 | 1.53 ± 0.04 | 1.93 ± 0.20 | 2.00 ± 0.07 |
| HRR_G_F | 15002.8 ± 213.2 | 11292.6 ± 209.7 | 10865.2 ± 256.2 | 9059.4 ± 151.6 | 6839.5 ± 187.8 | 6684.9 ± 238.8 | 1.33 ± 0.03 | 1.38 ± 0.04 | 1.66 ± 0.04 | 2.19 ± 0.07 | 2.24 ± 0.09 |
| HRR_H_D | 8265.0 ± 61.5 | 8598.2 ± 233.0 | 7936.9 ± 213.5 | 6733.3 ± 150.6 | 5409.1 ± 312.7 | 5246.1 ± 168.2 | 0.96 ± 0.03 | 1.04 ± 0.03 | 1.23 ± 0.03 | 1.53 ± 0.09 | 1.58 ± 0.05 |
| HRR_I_P | 4901.6 ± 31.1 | 5278.7 ± 259.1 | 4094.4 ± 162.2 | 3377.1 ± 222.1 | 3393.5 ± 300.1 | 3291.2 ± 168.8 | 0.93 ± 0.05 | 1.20 ± 0.05 | 1.45 ± 0.10 | 1.44 ± 0.13 | 1.49 ± 0.08 |
| HRR_P_I | 5420.4 ± 52.4 | 5493.7 ± 25.5 | 4519.5 ± 98.3 | 3751.9 ± 39.1 | 2891.7 ± 89.9 | 2879.6 ± 86.8 | 0.99 ± 0.01 | 1.20 ± 0.03 | 1.44 ± 0.02 | 1.87 ± 0.06 | 1.88 ± 0.06 |
| HRR_D_I | 18034.1 ± 209.1 | 15270.3 ± 241.0 | 13085.4 ± 475.0 | 11203.8 ± 283.5 | 8202.4 ± 210.9 | 8139.0 ± 173.6 | 1.18 ± 0.02 | 1.38 ± 0.05 | 1.61 ± 0.04 | 2.20 ± 0.06 | 2.22 ± 0.05 |
| HRR_F_H | 22548.7 ± 693.7 | 18486.3 ± 444.0 | 16291.2 ± 457.9 | 14095.9 ± 401.0 | 11658.9 ± 364.0 | 11701.3 ± 299.1 | 1.22 ± 0.05 | 1.38 ± 0.06 | 1.60 ± 0.07 | 1.93 ± 0.08 | 1.93 ± 0.08 |
| HRR_G_G | 24861.4 ± 274.5 | 21360.2 ± 559.3 | 18521.8 ± 313.7 | 15583.4 ± 344.6 | 14647.6 ± 641.1 | 14308.2 ± 129.7 | 1.16 ± 0.03 | 1.34 ± 0.03 | 1.60 ± 0.04 | 1.70 ± 0.08 | 1.74 ± 0.02 |
| HRR_H_F | 22887.0 ± 342.3 | 18881.4 ± 171.6 | 16361.6 ± 132.1 | 13961.6 ± 120.9 | 12275.7 ± 109.9 | 13546.6 ± 2723.3 | 1.21 ± 0.02 | 1.40 ± 0.02 | 1.64 ± 0.03 | 1.86 ± 0.03 | 1.69 ± 0.34 |
| HRR_I_D | 18362.7 ± 281.3 | 14049.0 ± 248.3 | 12588.7 ± 264.1 | 10806.5 ± 222.0 | 8472.0 ± 355.3 | 8576.4 ± 225.5 | 1.31 ± 0.03 | 1.46 ± 0.04 | 1.70 ± 0.04 | 2.17 ± 0.10 | 2.14 ± 0.07 |
| HRR_J_P | 7959.1 ± 153.7 | 7826.6 ± 76.0 | 6705.3 ± 77.9 | 5689.7 ± 69.8 | 4873.9 ± 184.0 | 4873.9 ± 193.0 | 1.02 ± 0.02 | 1.19 ± 0.03 | 1.40 ± 0.03 | 1.63 ± 0.07 | 1.63 ± 0.07 |
| HRR_P_J | 8341.1 ± 79.7 | 8875.8 ± 134.3 | 6929.2 ± 97.6 | 5833.2 ± 98.9 | 4537.5 ± 148.8 | 4476.7 ± 86.0 | 0.94 ± 0.02 | 1.20 ± 0.02 | 1.43 ± 0.03 | 1.84 ± 0.06 | 1.86 ± 0.04 |
| HRR_P_P_SAMECENTER | 101.2 ± 5.5 | 103.5 ± 2.9 | 104.1 ± 4.5 | 103.8 ± 4.4 | 112.8 ± 11.3 | 105.4 ± 4.2 | 0.98 ± 0.06 | 0.97 ± 0.07 | 0.97 ± 0.07 | 0.90 ± 0.10 | 0.96 ± 0.06 |
| HRR_D_P_SAMECENTER | 189.2 ± 5.1 | 164.4 ± 7.1 | 169.9 ± 10.8 | 167.8 ± 5.0 | 158.3 ± 9.0 | 155.7 ± 6.6 | 1.15 ± 0.06 | 1.11 ± 0.08 | 1.13 ± 0.05 | 1.20 ± 0.07 | 1.21 ± 0.06 |
| HRR_P_D_SAMECENTER | 190.6 ± 5.8 | 165.6 ± 5.0 | 167.9 ± 4.8 | 167.0 ± 4.5 | 163.4 ± 6.6 | 164.6 ± 4.1 | 1.15 ± 0.05 | 1.14 ± 0.05 | 1.14 ± 0.05 | 1.17 ± 0.06 | 1.16 ± 0.05 |
| HRR_D_D_SAMECENTER | 380.9 ± 9.2 | 377.7 ± 5.2 | 379.4 ± 4.5 | 393.1 ± 32.1 | 369.3 ± 69.5 | 348.9 ± 31.5 | 1.01 ± 0.03 | 1.00 ± 0.03 | 0.97 ± 0.08 | 1.03 ± 0.20 | 1.09 ± 0.10 |
| HRR_F_P_SAMECENTER | 295.7 ± 2.8 | 292.6 ± 3.4 | 296.9 ± 5.4 | 328.0 ± 73.8 | 280.0 ± 14.0 | 270.1 ± 3.7 | 1.01 ± 0.02 | 1.00 ± 0.02 | 0.90 ± 0.20 | 1.06 ± 0.05 | 1.09 ± 0.02 |
| HRR_P_F_SAMECENTER | 300.8 ± 15.2 | 293.3 ± 3.1 | 306.9 ± 27.0 | 302.7 ± 14.7 | 278.6 ± 8.3 | 266.2 ± 3.0 | 1.03 ± 0.05 | 0.98 ± 0.10 | 0.99 ± 0.07 | 1.08 ± 0.06 | 1.13 ± 0.06 |
| HRR_D_F_SAMECENTER | 1133.3 ± 13.7 | 1120.6 ± 19.8 | 1125.2 ± 20.3 | 1149.0 ± 23.6 | 1185.9 ± 61.5 | 1175.8 ± 61.4 | 1.01 ± 0.02 | 1.01 ± 0.02 | 0.99 ± 0.02 | 0.96 ± 0.05 | 0.96 ± 0.05 |
| HRR_F_D_SAMECENTER | 1145.7 ± 23.4 | 1113.4 ± 18.5 | 1128.9 ± 19.7 | 1124.7 ± 35.7 | 1162.5 ± 68.9 | 1171.5 ± 58.2 | 1.03 ± 0.03 | 1.01 ± 0.03 | 1.02 ± 0.04 | 0.99 ± 0.06 | 0.98 ± 0.05 |
| HRR_G_P_SAMECENTER | 682.5 ± 25.3 | 693.7 ± 11.0 | 678.7 ± 10.7 | 698.1 ± 41.5 | 622.0 ± 68.4 | 612.4 ± 69.6 | 0.98 ± 0.04 | 1.01 ± 0.04 | 0.98 ± 0.07 | 1.10 ± 0.13 | 1.11 ± 0.13 |
| HRR_P_G_SAMECENTER | 693.6 ± 16.8 | 684.3 ± 13.9 | 674.0 ± 10.3 | 683.7 ± 13.3 | 600.6 ± 37.8 | 586.9 ± 16.6 | 1.01 ± 0.03 | 1.03 ± 0.03 | 1.01 ± 0.03 | 1.15 ± 0.08 | 1.18 ± 0.04 |
| HRR_D_G_SAMECENTER | 2409.7 ± 12.6 | 2340.6 ± 22.1 | 2277.8 ± 25.4 | 2330.5 ± 81.9 | 2440.8 ± 73.9 | 2356.4 ± 49.9 | 1.03 ± 0.01 | 1.06 ± 0.01 | 1.03 ± 0.04 | 0.99 ± 0.03 | 1.02 ± 0.02 |
| HRR_F_F_SAMECENTER | 2850.8 ± 18.6 | 2776.7 ± 75.5 | 2666.2 ± 32.3 | 2730.8 ± 26.1 | 2805.5 ± 44.9 | 2780.1 ± 85.5 | 1.03 ± 0.03 | 1.07 ± 0.01 | 1.04 ± 0.01 | 1.02 ± 0.02 | 1.03 ± 0.03 |
| HRR_G_D_SAMECENTER | 2330.5 ± 16.7 | 2297.8 ± 25.3 | 2312.4 ± 31.4 | 2302.3 ± 26.0 | 2414.5 ± 119.0 | 2414.1 ± 119.9 | 1.01 ± 0.01 | 1.01 ± 0.02 | 1.01 ± 0.01 | 0.97 ± 0.05 | 0.97 ± 0.05 |
| HRR_H_P_SAMECENTER | 1445.6 ± 6.0 | 1400.5 ± 12.9 | 1427.1 ± 18.0 | 1377.2 ± 28.1 | 1397.9 ± 77.5 | 1395.3 ± 59.4 | 1.03 ± 0.01 | 1.01 ± 0.01 | 1.05 ± 0.02 | 1.03 ± 0.06 | 1.04 ± 0.04 |
| HRR_P_H_SAMECENTER | 1476.0 ± 13.0 | 1507.3 ± 151.4 | 1428.5 ± 64.3 | 1415.9 ± 47.0 | 1498.5 ± 113.4 | 1466.2 ± 77.4 | 0.98 ± 0.10 | 1.03 ± 0.05 | 1.04 ± 0.04 | 0.98 ± 0.08 | 1.01 ± 0.05 |
| HRR_D_H_SAMECENTER | 4414.8 ± 88.7 | 4361.2 ± 112.4 | 4285.3 ± 106.7 | 4216.1 ± 140.4 | 4195.4 ± 193.9 | 4129.7 ± 78.1 | 1.01 ± 0.03 | 1.03 ± 0.03 | 1.05 ± 0.04 | 1.05 ± 0.05 | 1.07 ± 0.03 |
| HRR_F_G_SAMECENTER | 5368.5 ± 61.2 | 5232.1 ± 110.9 | 5218.4 ± 60.4 | 5210.6 ± 61.8 | 5153.3 ± 183.4 | 5095.4 ± 220.6 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.04 ± 0.04 | 1.05 ± 0.05 |
| HRR_G_F_SAMECENTER | 5290.4 ± 86.2 | 5140.9 ± 117.2 | 5220.9 ± 126.7 | 5114.4 ± 49.2 | 5135.8 ± 165.7 | 5070.5 ± 154.2 | 1.03 ± 0.03 | 1.01 ± 0.03 | 1.03 ± 0.02 | 1.03 ± 0.04 | 1.04 ± 0.04 |
| HRR_H_D_SAMECENTER | 4450.1 ± 54.3 | 4266.5 ± 101.3 | 4261.1 ± 88.6 | 4265.5 ± 190.8 | 4162.6 ± 234.3 | 4073.9 ± 132.1 | 1.04 ± 0.03 | 1.04 ± 0.03 | 1.04 ± 0.05 | 1.07 ± 0.06 | 1.09 ± 0.04 |
| HRR_I_P_SAMECENTER | 2721.3 ± 83.9 | 2660.3 ± 68.7 | 2629.2 ± 87.4 | 2497.0 ± 64.4 | 2405.8 ± 210.4 | 2320.3 ± 58.2 | 1.02 ± 0.04 | 1.04 ± 0.05 | 1.09 ± 0.04 | 1.13 ± 0.10 | 1.17 ± 0.05 |
| HRR_P_I_SAMECENTER | 2773.6 ± 79.1 | 2699.5 ± 46.1 | 2708.7 ± 70.2 | 2621.7 ± 183.9 | 2448.2 ± 246.2 | 2378.6 ± 77.0 | 1.03 ± 0.03 | 1.02 ± 0.04 | 1.06 ± 0.08 | 1.13 ± 0.12 | 1.17 ± 0.05 |
| HRR_D_I_SAMECENTER | 6818.2 ± 102.9 | 6741.2 ± 187.1 | 6611.9 ± 138.5 | 6302.7 ± 89.4 | 6225.7 ± 237.9 | 6145.5 ± 198.8 | 1.01 ± 0.03 | 1.03 ± 0.03 | 1.08 ± 0.02 | 1.10 ± 0.04 | 1.11 ± 0.04 |
| HRR_F_H_SAMECENTER | 7487.6 ± 217.3 | 8807.3 ± 424.1 | 8155.2 ± 86.3 | 7827.2 ± 85.3 | 7970.9 ± 230.8 | 7841.5 ± 140.0 | 0.85 ± 0.05 | 0.92 ± 0.03 | 0.96 ± 0.03 | 0.94 ± 0.04 | 0.95 ± 0.03 |
| HRR_G_G_SAMECENTER | 8386.8 ± 453.4 | 9118.9 ± 465.7 | 8535.3 ± 154.2 | 8187.9 ± 94.0 | 8736.1 ± 515.0 | 8655.7 ± 553.9 | 0.92 ± 0.07 | 0.98 ± 0.06 | 1.02 ± 0.06 | 0.96 ± 0.08 | 0.97 ± 0.08 |
| HRR_H_F_SAMECENTER | 7503.6 ± 159.1 | 8440.2 ± 266.4 | 7895.6 ± 93.2 | 7612.5 ± 93.7 | 8313.8 ± 528.8 | 8191.3 ± 542.8 | 0.89 ± 0.03 | 0.95 ± 0.02 | 0.99 ± 0.02 | 0.90 ± 0.06 | 0.92 ± 0.06 |
| HRR_I_D_SAMECENTER | 6731.4 ± 44.0 | 6612.6 ± 208.1 | 6446.8 ± 26.4 | 6145.0 ± 35.4 | 6244.5 ± 221.7 | 6153.9 ± 89.7 | 1.02 ± 0.03 | 1.04 ± 0.01 | 1.10 ± 0.01 | 1.08 ± 0.04 | 1.09 ± 0.02 |
| HRR_J_P_SAMECENTER | 4215.5 ± 48.5 | 4271.1 ± 160.0 | 3895.6 ± 46.7 | 3678.4 ± 39.4 | 3713.5 ± 187.2 | 3577.6 ± 118.8 | 0.99 ± 0.04 | 1.08 ± 0.02 | 1.15 ± 0.02 | 1.14 ± 0.06 | 1.18 ± 0.04 |
| HRR_P_J_SAMECENTER | 4324.0 ± 10.7 | 4210.7 ± 183.4 | 3992.4 ± 50.7 | 3665.8 ± 28.0 | 3812.1 ± 203.9 | 3755.3 ± 108.9 | 1.03 ± 0.04 | 1.08 ± 0.01 | 1.18 ± 0.01 | 1.13 ± 0.06 | 1.15 ± 0.03 |
| VRR_P_S | 50.8 ± 4.9 | 48.7 ± 4.1 | 48.7 ± 3.6 | 48.5 ± 3.9 | 51.0 ± 5.1 | 49.0 ± 4.2 | 1.04 ± 0.13 | 1.04 ± 0.13 | 1.05 ± 0.13 | 1.00 ± 0.14 | 1.04 ± 0.13 |
| VRR_S_P | 52.4 ± 4.3 | 50.2 ± 3.3 | 49.9 ± 2.9 | 49.7 ± 3.4 | 58.0 ± 6.9 | 50.7 ± 3.5 | 1.04 ± 0.11 | 1.05 ± 0.11 | 1.05 ± 0.11 | 0.90 ± 0.13 | 1.03 ± 0.11 |
| VRR_D_S | 66.7 ± 7.2 | 62.8 ± 6.6 | 61.5 ± 6.4 | 61.5 ± 6.8 | 77.4 ± 24.5 | 66.1 ± 13.9 | 1.06 ± 0.16 | 1.08 ± 0.16 | 1.08 ± 0.17 | 0.86 ± 0.29 | 1.01 ± 0.24 |
| VRR_P_P | 92.5 ± 9.1 | 74.9 ± 8.4 | 76.0 ± 7.7 | 76.3 ± 5.9 | 80.2 ± 8.1 | 74.3 ± 7.6 | 1.23 ± 0.18 | 1.22 ± 0.17 | 1.21 ± 0.15 | 1.15 ± 0.16 | 1.25 ± 0.18 |
| VRR_S_D | 65.3 ± 6.8 | 66.9 ± 6.6 | 64.7 ± 6.1 | 68.6 ± 14.7 | 68.1 ± 7.2 | 62.5 ± 7.3 | 0.98 ± 0.14 | 1.01 ± 0.14 | 0.95 ± 0.23 | 0.96 ± 0.14 | 1.04 ± 0.16 |
| VRR_D_P | 298.4 ± 12.7 | 210.3 ± 10.0 | 196.3 ± 6.1 | 192.9 ± 6.3 | 199.1 ± 6.9 | 196.8 ± 6.0 | 1.42 ± 0.09 | 1.52 ± 0.08 | 1.55 ± 0.08 | 1.50 ± 0.08 | 1.52 ± 0.08 |
| VRR_F_S | 151.8 ± 1.8 | 154.8 ± 2.7 | 134.8 ± 1.6 | 136.8 ± 5.2 | 134.1 ± 1.3 | 134.8 ± 1.4 | 0.98 ± 0.02 | 1.13 ± 0.02 | 1.11 ± 0.04 | 1.13 ± 0.02 | 1.13 ± 0.02 |
| VRR_P_D | 294.1 ± 39.3 | 205.3 ± 9.8 | 204.9 ± 9.8 | 204.6 ± 9.9 | 205.3 ± 11.6 | 204.6 ± 10.7 | 1.43 ± 0.20 | 1.44 ± 0.20 | 1.44 ± 0.20 | 1.43 ± 0.21 | 1.44 ± 0.21 |
| VRR_S_F | 151.0 ± 1.4 | 159.0 ± 6.0 | 136.2 ± 2.3 | 134.6 ± 1.6 | 137.6 ± 7.9 | 135.8 ± 3.3 | 0.95 ± 0.04 | 1.11 ± 0.02 | 1.12 ± 0.02 | 1.10 ± 0.06 | 1.11 ± 0.03 |
| VRR_D_D | 1215.3 ± 60.3 | 827.5 ± 19.1 | 556.7 ± 8.4 | 505.0 ± 6.1 | 494.4 ± 5.6 | 497.4 ± 3.7 | 1.47 ± 0.08 | 2.18 ± 0.11 | 2.41 ± 0.12 | 2.46 ± 0.13 | 2.44 ± 0.12 |
| VRR_F_P | 976.8 ± 74.5 | 471.9 ± 7.2 | 396.0 ± 6.0 | 376.1 ± 23.5 | 371.8 ± 12.7 | 375.0 ± 11.0 | 2.07 ± 0.16 | 2.47 ± 0.19 | 2.60 ± 0.26 | 2.63 ± 0.22 | 2.61 ± 0.21 |
| VRR_G_S | 345.8 ± 3.1 | 364.0 ± 3.8 | 277.4 ± 3.5 | 275.6 ± 2.1 | 279.7 ± 2.7 | 276.0 ± 1.6 | 0.95 ± 0.01 | 1.25 ± 0.02 | 1.26 ± 0.01 | 1.24 ± 0.02 | 1.25 ± 0.01 |
| VRR_P_F | 852.7 ± 65.6 | 473.5 ± 5.4 | 448.2 ± 6.3 | 423.5 ± 19.7 | 421.9 ± 12.5 | 419.3 ± 16.0 | 1.80 ± 0.14 | 1.90 ± 0.15 | 2.01 ± 0.18 | 2.02 ± 0.17 | 2.03 ± 0.17 |
| VRR_S_G | 343.1 ± 4.1 | 363.3 ± 1.9 | 275.4 ± 4.8 | 273.5 ± 1.3 | 276.9 ± 1.3 | 274.4 ± 1.3 | 0.94 ± 0.01 | 1.25 ± 0.03 | 1.25 ± 0.02 | 1.24 ± 0.02 | 1.25 ± 0.02 |
| VRR_D_F | 2979.4 ± 99.5 | 2033.8 ± 16.0 | 1727.5 ± 9.8 | 1400.1 ± 20.4 | 1358.7 ± 24.0 | 1371.8 ± 27.4 | 1.46 ± 0.05 | 1.72 ± 0.06 | 2.13 ± 0.08 | 2.19 ± 0.08 | 2.17 ± 0.08 |
| VRR_F_D | 3215.3 ± 89.5 | 2040.5 ± 24.4 | 1556.7 ± 23.2 | 1113.1 ± 29.6 | 1074.3 ± 28.5 | 1084.4 ± 36.3 | 1.58 ± 0.05 | 2.07 ± 0.07 | 2.89 ± 0.11 | 2.99 ± 0.12 | 2.96 ± 0.13 |
| VRR_G_P | 2414.0 ± 105.4 | 1134.3 ± 9.2 | 833.7 ± 13.8 | 708.5 ± 19.9 | 701.2 ± 17.2 | 704.2 ± 25.4 | 2.13 ± 0.09 | 2.90 ± 0.14 | 3.41 ± 0.18 | 3.44 ± 0.17 | 3.43 ± 0.19 |
| VRR_H_S | 740.8 ± 10.5 | 756.5 ± 12.9 | 528.5 ± 19.1 | 532.7 ± 20.5 | 539.7 ± 33.7 | 529.3 ± 17.7 | 0.98 ± 0.02 | 1.40 ± 0.05 | 1.39 ± 0.06 | 1.37 ± 0.09 | 1.40 ± 0.05 |
| VRR_P_G | 2021.5 ± 79.1 | 1170.7 ± 8.7 | 1033.7 ± 14.8 | 1044.2 ± 21.2 | 1041.4 ± 33.2 | 1047.3 ± 27.5 | 1.73 ± 0.07 | 1.96 ± 0.08 | 1.94 ± 0.09 | 1.94 ± 0.10 | 1.93 ± 0.09 |
| VRR_S_H | 770.2 ± 17.4 | 744.5 ± 2.9 | 520.3 ± 2.3 | 524.8 ± 11.3 | 514.9 ± 2.4 | 521.6 ± 1.2 | 1.03 ± 0.02 | 1.48 ± 0.03 | 1.47 ± 0.05 | 1.50 ± 0.03 | 1.48 ± 0.03 |
| VRR_D_G | 6132.3 ± 162.1 | 4177.5 ± 53.7 | 3539.7 ± 54.8 | 3005.6 ± 22.4 | 3016.6 ± 25.3 | 3007.9 ± 25.8 | 1.47 ± 0.04 | 1.73 ± 0.05 | 2.04 ± 0.06 | 2.03 ± 0.06 | 2.04 ± 0.06 |
| VRR_F_F | 8398.9 ± 866.2 | 5720.6 ± 87.3 | 3973.3 ± 99.8 | 2927.8 ± 91.4 | 2890.0 ± 22.7 | 2902.9 ± 35.7 | 1.47 ± 0.15 | 2.11 ± 0.22 | 2.87 ± 0.31 | 2.91 ± 0.30 | 2.89 ± 0.30 |
| VRR_G_D | 7211.2 ± 200.1 | 4139.1 ± 66.1 | 3221.2 ± 59.5 | 2162.0 ± 30.7 | 2131.5 ± 58.7 | 2129.0 ± 40.4 | 1.74 ± 0.06 | 2.24 ± 0.07 | 3.34 ± 0.10 | 3.38 ± 0.13 | 3.39 ± 0.11 |
| VRR_H_P | 5372.3 ± 169.2 | 2397.3 ± 45.4 | 1913.5 ± 21.3 | 1278.5 ± 100.3 | 1244.5 ± 66.6 | 1194.5 ± 33.1 | 2.24 ± 0.08 | 2.81 ± 0.09 | 4.20 ± 0.36 | 4.32 ± 0.27 | 4.50 ± 0.19 |
| VRR_I_S | 1503.4 ± 80.2 | 1402.5 ± 25.0 | 901.6 ± 8.2 | 828.4 ± 12.3 | 827.4 ± 15.6 | 825.1 ± 13.0 | 1.07 ± 0.06 | 1.67 ± 0.09 | 1.81 ± 0.10 | 1.82 ± 0.10 | 1.82 ± 0.10 |
| VRR_P_H | 3972.5 ± 104.8 | 2481.9 ± 49.0 | 2182.4 ± 51.8 | 1758.8 ± 112.0 | 1710.6 ± 97.6 | 1714.2 ± 95.0 | 1.60 ± 0.05 | 1.82 ± 0.06 | 2.26 ± 0.16 | 2.32 ± 0.15 | 2.32 ± 0.14 |
| VRR_S_I | 1482.4 ± 51.7 | 2130.3 ± 1647.3 | 893.7 ± 9.0 | 830.5 ± 21.1 | 828.4 ± 12.8 | 826.2 ± 10.9 | 0.70 ± 0.54 | 1.66 ± 0.06 | 1.79 ± 0.08 | 1.79 ± 0.07 | 1.79 ± 0.07 |
| VRR_D_H | 13109.3 ± 49.2 | 6789.8 ± 161.8 | 6542.1 ± 94.8 | 5408.2 ± 201.4 | 5316.3 ± 71.8 | 5266.6 ± 70.7 | 1.93 ± 0.05 | 2.00 ± 0.03 | 2.42 ± 0.09 | 2.47 ± 0.03 | 2.49 ± 0.03 |
| VRR_F_G | 20412.1 ± 170.0 | 11707.0 ± 89.1 | 6976.2 ± 267.4 | 5300.1 ± 100.2 | 5278.6 ± 75.1 | 5268.8 ± 31.3 | 1.74 ± 0.02 | 2.93 ± 0.11 | 3.85 ± 0.08 | 3.87 ± 0.06 | 3.87 ± 0.04 |
| VRR_G_F | 24889.3 ± 2943.8 | 11617.7 ± 659.5 | 6874.7 ± 252.1 | 4419.9 ± 79.4 | 5457.6 ± 2385.0 | 4409.2 ± 21.7 | 2.14 ± 0.28 | 3.62 ± 0.45 | 5.63 ± 0.67 | 4.56 ± 2.06 | 5.64 ± 0.67 |
| VRR_H_D | 19167.2 ± 117.4 | 6890.9 ± 149.8 | 5337.3 ± 141.7 | 3284.9 ± 11.3 | 3256.9 ± 26.3 | 3257.0 ± 27.0 | 2.78 ± 0.06 | 3.59 ± 0.10 | 5.83 ± 0.04 | 5.89 ± 0.06 | 5.89 ± 0.06 |
| VRR_I_P | 12427.7 ± 26.3 | 4460.8 ± 43.7 | 3313.5 ± 17.9 | 2174.8 ± 249.5 | 2032.8 ± 74.7 | 2029.4 ± 82.6 | 2.79 ± 0.03 | 3.75 ± 0.02 | 5.71 ± 0.66 | 6.11 ± 0.22 | 6.12 ± 0.25 |
| VRR_J_S | 2780.3 ± 45.0 | 2605.6 ± 60.8 | 1507.2 ± 15.1 | 1334.6 ± 32.6 | 1347.7 ± 42.3 | 1327.1 ± 20.7 | 1.07 ± 0.03 | 1.84 ± 0.04 | 2.08 ± 0.06 | 2.06 ± 0.07 | 2.10 ± 0.05 |
| VRR_P_I | 6817.0 ± 117.3 | 4462.8 ± 87.8 | 3627.7 ± 49.8 | 2616.1 ± 35.9 | 2596.4 ± 66.7 | 2586.5 ± 65.8 | 1.53 ± 0.04 | 1.88 ± 0.04 | 2.61 ± 0.06 | 2.63 ± 0.08 | 2.64 ± 0.08 |
| VRR_S_J | 2797.5 ± 60.5 | 2638.0 ± 87.9 | 1504.0 ± 9.3 | 1320.6 ± 13.2 | 1333.3 ± 49.6 | 1325.2 ± 22.4 | 1.06 ± 0.04 | 1.86 ± 0.04 | 2.12 ± 0.05 | 2.10 ± 0.09 | 2.11 ± 0.06 |
| VRR_D_I | 26424.3 ± 511.3 | 10868.2 ± 117.5 | 9824.2 ± 52.0 | 7158.1 ± 453.2 | 7029.5 ± 148.9 | 7015.8 ± 112.5 | 2.43 ± 0.05 | 2.69 ± 0.05 | 3.69 ± 0.24 | 3.76 ± 0.11 | 3.77 ± 0.09 |
| VRR_F_H | 38767.3 ± 69.7 | 19454.3 ± 346.1 | 14622.3 ± 4344.3 | 10342.0 ± 795.4 | 10726.7 ± 123.6 | 11311.8 ± 1341.1 | 1.99 ± 0.04 | 2.65 ± 0.79 | 3.75 ± 0.29 | 3.61 ± 0.04 | 3.43 ± 0.41 |
| VRR_G_G | 47993.6 ± 408.3 | 33260.6 ± 9864.8 | 12015.8 ± 221.7 | 8426.3 ± 516.7 | 9037.7 ± 334.7 | 11874.3 ± 6577.7 | 1.44 ± 0.43 | 3.99 ± 0.08 | 5.70 ± 0.35 | 5.31 ± 0.20 | 4.04 ± 2.24 |
| VRR_H_F | 44278.2 ± 21.0 | 19875.9 ± 344.8 | 10866.0 ± 247.1 | 6630.0 ± 407.0 | 6459.1 ± 82.5 | 6478.4 ± 121.0 | 2.23 ± 0.04 | 4.07 ± 0.09 | 6.68 ± 0.41 | 6.86 ± 0.09 | 6.83 ± 0.13 |
| VRR_I_D | 37158.3 ± 106.1 | 10714.7 ± 223.2 | 8221.5 ± 215.2 | 4786.4 ± 340.5 | 4633.4 ± 71.7 | 4600.0 ± 74.3 | 3.47 ± 0.07 | 4.52 ± 0.12 | 7.76 ± 0.55 | 8.02 ± 0.13 | 8.08 ± 0.13 |
| VRR_J_P | 20976.2 ± 109.8 | 7333.1 ± 54.6 | 4995.0 ± 137.6 | 3060.2 ± 76.7 | 3041.4 ± 97.4 | 3007.6 ± 42.0 | 2.86 ± 0.03 | 4.20 ± 0.12 | 6.85 ± 0.18 | 6.90 ± 0.22 | 6.97 ± 0.10 |
| VRR_K_S | 4923.0 ± 122.1 | 4528.7 ± 132.6 | 2114.4 ± 38.2 | 1934.6 ± 36.8 | 1971.1 ± 131.0 | 1935.1 ± 63.9 | 1.09 ± 0.04 | 2.33 ± 0.07 | 2.54 ± 0.08 | 2.50 ± 0.18 | 2.54 ± 0.11 |
| VRR_P_J | 14063.1 ± 99.3 | 7233.2 ± 340.4 | 5197.8 ± 42.9 | 3917.9 ± 281.6 | 3795.5 ± 145.0 | 3758.9 ± 108.6 | 1.94 ± 0.09 | 2.71 ± 0.03 | 3.59 ± 0.26 | 3.71 ± 0.14 | 3.74 ± 0.11 |
| VRR_S_K | 4869.4 ± 149.6 | 4277.5 ± 117.5 | 2166.4 ± 71.8 | 1951.9 ± 60.7 | 1981.6 ± 162.7 | 1922.0 ± 18.7 | 1.14 ± 0.05 | 2.25 ± 0.10 | 2.49 ± 0.11 | 2.46 ± 0.22 | 2.53 ± 0.08 |
| VRR_P_S_SAMECENTER | 42.1 ± 4.7 | 43.4 ± 3.9 | 43.4 ± 3.2 | 44.3 ± 6.2 | 41.8 ± 4.6 | 42.2 ± 4.3 | 0.97 ± 0.14 | 0.97 ± 0.13 | 0.95 ± 0.17 | 1.01 ± 0.16 | 1.00 ± 0.15 |
| VRR_S_P_SAMECENTER | 43.9 ± 2.6 | 46.8 ± 3.4 | 45.5 ± 0.6 | 45.2 ± 1.3 | 45.3 ± 0.7 | 45.8 ± 0.7 | 0.94 ± 0.09 | 0.97 ± 0.06 | 0.97 ± 0.06 | 0.97 ± 0.06 | 0.96 ± 0.06 |
| VRR_D_S_SAMECENTER | 61.6 ± 6.3 | 61.5 ± 6.3 | 60.6 ± 6.5 | 71.8 ± 13.4 | 66.0 ± 8.4 | 63.1 ± 6.9 | 1.00 ± 0.14 | 1.02 ± 0.15 | 0.86 ± 0.18 | 0.93 ± 0.15 | 0.98 ± 0.15 |
| VRR_P_P_SAMECENTER | 75.8 ± 3.6 | 74.1 ± 9.2 | 72.7 ± 8.5 | 77.3 ± 3.2 | 92.2 ± 5.2 | 74.7 ± 3.6 | 1.02 ± 0.14 | 1.04 ± 0.13 | 0.98 ± 0.06 | 0.82 ± 0.06 | 1.02 ± 0.07 |
| VRR_S_D_SAMECENTER | 64.4 ± 7.2 | 63.3 ± 6.8 | 63.6 ± 7.4 | 63.1 ± 7.2 | 64.8 ± 8.1 | 63.1 ± 7.2 | 1.02 ± 0.16 | 1.01 ± 0.16 | 1.02 ± 0.16 | 0.99 ± 0.17 | 1.02 ± 0.16 |
| VRR_D_P_SAMECENTER | 108.1 ± 6.4 | 103.4 ± 12.8 | 103.9 ± 12.0 | 109.6 ± 9.6 | 116.9 ± 16.2 | 104.8 ± 12.6 | 1.05 ± 0.14 | 1.04 ± 0.14 | 0.99 ± 0.10 | 0.92 ± 0.14 | 1.03 ± 0.14 |
| VRR_F_S_SAMECENTER | 94.2 ± 6.3 | 83.5 ± 11.7 | 79.6 ± 9.4 | 84.6 ± 10.7 | 108.6 ± 37.5 | 82.3 ± 14.3 | 1.13 ± 0.18 | 1.18 ± 0.16 | 1.11 ± 0.16 | 0.87 ± 0.31 | 1.15 ± 0.21 |
| VRR_P_D_SAMECENTER | 104.4 ± 10.0 | 105.6 ± 10.3 | 105.6 ± 10.2 | 107.8 ± 7.6 | 162.8 ± 67.5 | 104.0 ± 10.4 | 0.99 ± 0.14 | 0.99 ± 0.13 | 0.97 ± 0.12 | 0.64 ± 0.27 | 1.00 ± 0.14 |
| VRR_S_F_SAMECENTER | 89.9 ± 4.9 | 80.3 ± 9.7 | 71.2 ± 3.0 | 71.4 ± 2.6 | 90.9 ± 4.2 | 68.5 ± 1.9 | 1.12 ± 0.15 | 1.26 ± 0.09 | 1.26 ± 0.08 | 0.99 ± 0.07 | 1.31 ± 0.08 |
| VRR_D_D_SAMECENTER | 210.0 ± 6.3 | 204.3 ± 3.6 | 206.0 ± 4.8 | 209.2 ± 9.3 | 219.8 ± 26.1 | 202.8 ± 6.5 | 1.03 ± 0.04 | 1.02 ± 0.04 | 1.00 ± 0.05 | 0.96 ± 0.12 | 1.04 ± 0.05 |
| VRR_F_P_SAMECENTER | 168.9 ± 6.6 | 178.1 ± 12.3 | 164.3 ± 4.8 | 172.6 ± 11.2 | 178.2 ± 7.2 | 164.1 ± 5.8 | 0.95 ± 0.08 | 1.03 ± 0.05 | 0.98 ± 0.07 | 0.95 ± 0.05 | 1.03 ± 0.05 |
| VRR_G_S_SAMECENTER | 112.2 ± 22.6 | 108.2 ± 11.5 | 109.7 ± 13.0 | 109.2 ± 12.2 | 170.0 ± 32.9 | 108.5 ± 11.5 | 1.04 ± 0.24 | 1.02 ± 0.24 | 1.03 ± 0.24 | 0.66 ± 0.18 | 1.03 ± 0.24 |
| VRR_P_F_SAMECENTER | 171.9 ± 7.0 | 166.6 ± 7.6 | 166.1 ± 6.7 | 167.3 ± 8.6 | 183.2 ± 13.7 | 175.0 ± 10.3 | 1.03 ± 0.06 | 1.03 ± 0.06 | 1.03 ± 0.07 | 0.94 ± 0.08 | 0.98 ± 0.07 |
| VRR_S_G_SAMECENTER | 109.0 ± 4.7 | 109.6 ± 5.6 | 107.0 ± 2.7 | 112.2 ± 10.7 | 180.1 ± 43.7 | 109.0 ± 11.0 | 1.00 ± 0.07 | 1.02 ± 0.05 | 0.97 ± 0.10 | 0.61 ± 0.15 | 1.00 ± 0.11 |
| VRR_D_F_SAMECENTER | 966.9 ± 7.4 | 956.2 ± 15.3 | 957.2 ± 10.6 | 943.5 ± 13.7 | 941.1 ± 17.8 | 941.6 ± 18.7 | 1.01 ± 0.02 | 1.01 ± 0.01 | 1.02 ± 0.02 | 1.03 ± 0.02 | 1.03 ± 0.02 |
| VRR_F_D_SAMECENTER | 954.4 ± 28.9 | 946.5 ± 9.4 | 932.5 ± 10.3 | 918.7 ± 18.0 | 948.6 ± 34.2 | 940.1 ± 28.1 | 1.01 ± 0.03 | 1.02 ± 0.03 | 1.04 ± 0.04 | 1.01 ± 0.05 | 1.02 ± 0.04 |
| VRR_G_P_SAMECENTER | 370.9 ± 7.8 | 375.0 ± 5.0 | 385.1 ± 13.7 | 394.5 ± 28.2 | 396.4 ± 31.2 | 393.1 ± 26.5 | 0.99 ± 0.02 | 0.96 ± 0.04 | 0.94 ± 0.07 | 0.94 ± 0.08 | 0.94 ± 0.07 |
| VRR_H_S_SAMECENTER | 208.9 ± 32.8 | 195.1 ± 31.9 | 195.9 ± 37.5 | 196.4 ± 31.4 | 246.8 ± 53.1 | 184.7 ± 24.9 | 1.07 ± 0.24 | 1.07 ± 0.26 | 1.06 ± 0.24 | 0.85 ± 0.23 | 1.13 ± 0.23 |
| VRR_P_G_SAMECENTER | 381.2 ± 12.9 | 369.3 ± 6.3 | 375.1 ± 4.5 | 378.8 ± 16.7 | 382.8 ± 22.8 | 373.4 ± 20.8 | 1.03 ± 0.04 | 1.02 ± 0.04 | 1.01 ± 0.06 | 1.00 ± 0.07 | 1.02 ± 0.07 |
| VRR_S_H_SAMECENTER | 210.2 ± 34.5 | 186.3 ± 21.7 | 182.1 ± 16.8 | 184.9 ± 16.4 | 253.4 ± 67.0 | 185.5 ± 18.4 | 1.13 ± 0.23 | 1.15 ± 0.22 | 1.14 ± 0.21 | 0.83 ± 0.26 | 1.13 ± 0.22 |
| VRR_D_G_SAMECENTER | 2144.0 ± 35.6 | 2136.7 ± 30.2 | 2168.4 ± 66.3 | 2194.3 ± 48.2 | 2205.7 ± 39.8 | 2205.8 ± 30.8 | 1.00 ± 0.02 | 0.99 ± 0.03 | 0.98 ± 0.03 | 0.97 ± 0.02 | 0.97 ± 0.02 |
| VRR_F_F_SAMECENTER | 2564.3 ± 82.1 | 2555.3 ± 56.2 | 2532.4 ± 64.3 | 2699.2 ± 43.5 | 2734.5 ± 54.2 | 2705.1 ± 54.6 | 1.00 ± 0.04 | 1.01 ± 0.04 | 0.95 ± 0.03 | 0.94 ± 0.04 | 0.95 ± 0.04 |
| VRR_G_D_SAMECENTER | 2132.0 ± 15.4 | 2122.5 ± 26.3 | 2121.0 ± 18.4 | 2212.9 ± 33.8 | 2204.8 ± 19.9 | 2198.4 ± 20.2 | 1.00 ± 0.01 | 1.01 ± 0.01 | 0.96 ± 0.02 | 0.97 ± 0.01 | 0.97 ± 0.01 |
| VRR_H_P_SAMECENTER | 1176.3 ± 65.3 | 1138.2 ± 25.0 | 1113.4 ± 8.9 | 1135.2 ± 29.9 | 1136.1 ± 73.5 | 1111.6 ± 19.8 | 1.03 ± 0.06 | 1.06 ± 0.06 | 1.04 ± 0.06 | 1.04 ± 0.09 | 1.06 ± 0.06 |
| VRR_I_S_SAMECENTER | 345.8 ± 5.4 | 341.7 ± 7.6 | 340.0 ± 10.6 | 342.2 ± 19.8 | 334.9 ± 2.7 | 333.9 ± 3.6 | 1.01 ± 0.03 | 1.02 ± 0.04 | 1.01 ± 0.06 | 1.03 ± 0.02 | 1.04 ± 0.02 |
| VRR_P_H_SAMECENTER | 1141.6 ± 9.2 | 1129.5 ± 17.0 | 1114.1 ± 3.7 | 1133.0 ± 33.6 | 1139.3 ± 4.7 | 1128.0 ± 17.4 | 1.01 ± 0.02 | 1.02 ± 0.01 | 1.01 ± 0.03 | 1.00 ± 0.01 | 1.01 ± 0.02 |
| VRR_S_I_SAMECENTER | 354.8 ± 24.4 | 354.5 ± 24.8 | 346.1 ± 24.8 | 353.8 ± 28.9 | 352.1 ± 27.1 | 346.2 ± 30.1 | 1.00 ± 0.10 | 1.03 ± 0.10 | 1.00 ± 0.11 | 1.01 ± 0.10 | 1.02 ± 0.11 |
| VRR_D_H_SAMECENTER | 3632.2 ± 74.3 | 3643.4 ± 44.0 | 3636.0 ± 66.0 | 4067.8 ± 88.4 | 4164.9 ± 208.3 | 4115.6 ± 102.8 | 1.00 ± 0.02 | 1.00 ± 0.03 | 0.89 ± 0.03 | 0.87 ± 0.05 | 0.88 ± 0.03 |
| VRR_F_G_SAMECENTER | 4720.8 ± 134.5 | 4556.4 ± 97.9 | 4609.9 ± 149.2 | 4937.4 ± 155.0 | 5074.4 ± 364.1 | 4921.9 ± 186.4 | 1.04 ± 0.04 | 1.02 ± 0.04 | 0.96 ± 0.04 | 0.93 ± 0.07 | 0.96 ± 0.05 |
| VRR_G_F_SAMECENTER | 4486.6 ± 89.8 | 4662.0 ± 286.4 | 4666.8 ± 355.1 | 4845.5 ± 84.8 | 4831.9 ± 93.8 | 4840.2 ± 92.8 | 0.96 ± 0.06 | 0.96 ± 0.08 | 0.93 ± 0.02 | 0.93 ± 0.03 | 0.93 ± 0.03 |
| VRR_H_D_SAMECENTER | 3741.8 ± 152.6 | 3768.9 ± 338.7 | 3635.7 ± 106.0 | 3813.7 ± 61.4 | 3899.3 ± 194.3 | 3839.7 ± 100.3 | 0.99 ± 0.10 | 1.03 ± 0.05 | 0.98 ± 0.04 | 0.96 ± 0.06 | 0.97 ± 0.05 |
| VRR_I_P_SAMECENTER | 2040.1 ± 25.5 | 2056.9 ± 37.8 | 2002.2 ± 20.0 | 1837.7 ± 40.7 | 1914.5 ± 172.1 | 1875.7 ± 88.2 | 0.99 ± 0.02 | 1.02 ± 0.02 | 1.11 ± 0.03 | 1.07 ± 0.10 | 1.09 ± 0.05 |
| VRR_J_S_SAMECENTER | 870.3 ± 88.4 | 901.2 ± 81.2 | 896.4 ± 67.8 | 701.6 ± 57.4 | 676.1 ± 65.7 | 657.8 ± 52.1 | 0.97 ± 0.13 | 0.97 ± 0.12 | 1.24 ± 0.16 | 1.29 ± 0.18 | 1.32 ± 0.17 |
| VRR_P_I_SAMECENTER | 2036.5 ± 18.0 | 2135.1 ± 277.8 | 2065.9 ± 102.5 | 2038.9 ± 45.8 | 2096.6 ± 84.4 | 2043.6 ± 26.7 | 0.95 ± 0.12 | 0.99 ± 0.05 | 1.00 ± 0.02 | 0.97 ± 0.04 | 1.00 ± 0.02 |
| VRR_S_J_SAMECENTER | 851.5 ± 62.7 | 901.4 ± 67.3 | 895.4 ± 69.2 | 687.9 ± 42.2 | 657.5 ± 52.5 | 655.9 ± 66.0 | 0.94 ± 0.10 | 0.95 ± 0.10 | 1.24 ± 0.12 | 1.30 ± 0.14 | 1.30 ± 0.16 |
| VRR_D_I_SAMECENTER | 6060.2 ± 262.0 | 5971.7 ± 173.5 | 6016.9 ± 353.5 | 6080.5 ± 60.7 | 6197.9 ± 249.8 | 6093.9 ± 65.6 | 1.01 ± 0.05 | 1.01 ± 0.07 | 1.00 ± 0.04 | 0.98 ± 0.06 | 0.99 ± 0.04 |
| VRR_F_H_SAMECENTER | 7906.4 ± 231.3 | 7897.5 ± 88.3 | 7780.5 ± 50.2 | 8757.4 ± 48.0 | 8822.2 ± 175.5 | 8749.6 ± 48.0 | 1.00 ± 0.03 | 1.02 ± 0.03 | 0.90 ± 0.03 | 0.90 ± 0.03 | 0.90 ± 0.03 |
| VRR_G_G_SAMECENTER | 8452.7 ± 203.6 | 8608.0 ± 263.6 | 8484.1 ± 345.7 | 8462.0 ± 196.2 | 8532.1 ± 323.5 | 8423.1 ± 185.1 | 0.98 ± 0.04 | 1.00 ± 0.05 | 1.00 ± 0.03 | 0.99 ± 0.04 | 1.00 ± 0.03 |
| VRR_H_F_SAMECENTER | 7940.2 ± 426.4 | 7916.8 ± 157.8 | 7968.2 ± 337.5 | 7514.4 ± 128.4 | 7667.9 ± 410.5 | 7468.7 ± 119.9 | 1.00 ± 0.06 | 1.00 ± 0.07 | 1.06 ± 0.06 | 1.04 ± 0.08 | 1.06 ± 0.06 |
| VRR_I_D_SAMECENTER | 6061.4 ± 134.6 | 6027.2 ± 115.7 | 6170.8 ± 409.8 | 5757.2 ± 96.7 | 5839.3 ± 312.2 | 5723.0 ± 122.4 | 1.01 ± 0.03 | 0.98 ± 0.07 | 1.05 ± 0.03 | 1.04 ± 0.06 | 1.06 ± 0.03 |
| VRR_J_P_SAMECENTER | 3552.1 ± 109.2 | 3630.5 ± 90.7 | 3653.0 ± 20.8 | 3234.2 ± 69.6 | 3273.8 ± 191.4 | 3238.1 ± 114.2 | 0.98 ± 0.04 | 0.97 ± 0.03 | 1.10 ± 0.04 | 1.08 ± 0.07 | 1.10 ± 0.05 |
| VRR_K_S_SAMECENTER | 1393.7 ± 4.1 | 1396.6 ± 14.5 | 1073.0 ± 25.2 | 967.4 ± 58.9 | 958.5 ± 81.3 | 933.2 ± 45.1 | 1.00 ± 0.01 | 1.30 ± 0.03 | 1.44 ± 0.09 | 1.45 ± 0.12 | 1.49 ± 0.07 |
| VRR_P_J_SAMECENTER | 3477.9 ± 59.3 | 3476.4 ± 67.7 | 3483.2 ± 71.2 | 3273.3 ± 54.2 | 3392.5 ± 355.5 | 3255.7 ± 61.5 | 1.00 ± 0.03 | 1.00 ± 0.03 | 1.06 ± 0.03 | 1.03 ± 0.11 | 1.07 ± 0.03 |
| VRR_S_K_SAMECENTER | 1378.2 ± 9.4 | 1372.2 ± 9.4 | 1066.3 ± 26.0 | 980.4 ± 97.6 | 955.4 ± 39.1 | 942.4 ± 35.8 | 1.00 ± 0.01 | 1.29 ± 0.03 | 1.41 ± 0.14 | 1.44 ± 0.06 | 1.46 ± 0.06 |

### Per kernel: double, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 225.6 ± 14.6 | 201.3 ± 11.3 | 196.4 ± 13.7 | 198.5 ± 11.7 | 210.2 ± 11.0 | 207.9 ± 11.4 | 1.12 ± 0.10 | 1.15 ± 0.11 | 1.14 ± 0.10 | 1.07 ± 0.09 | 1.08 ± 0.09 |
| HRR_D_P | 469.9 ± 16.3 | 466.7 ± 9.4 | 438.2 ± 10.2 | 441.9 ± 9.9 | 420.5 ± 5.5 | 409.7 ± 5.1 | 1.01 ± 0.04 | 1.07 ± 0.04 | 1.06 ± 0.04 | 1.12 ± 0.04 | 1.15 ± 0.04 |
| HRR_P_D | 475.4 ± 14.0 | 446.7 ± 3.3 | 428.7 ± 5.7 | 432.6 ± 7.2 | 417.4 ± 4.5 | 424.7 ± 10.9 | 1.06 ± 0.03 | 1.11 ± 0.04 | 1.10 ± 0.04 | 1.14 ± 0.04 | 1.12 ± 0.04 |
| HRR_D_D | 1925.0 ± 27.6 | 1508.3 ± 31.8 | 1298.9 ± 48.3 | 1350.3 ± 118.3 | 1076.9 ± 82.7 | 1076.4 ± 73.6 | 1.28 ± 0.03 | 1.48 ± 0.06 | 1.43 ± 0.13 | 1.79 ± 0.14 | 1.79 ± 0.13 |
| HRR_F_P | 1255.8 ± 57.2 | 1115.6 ± 6.2 | 956.4 ± 15.6 | 971.3 ± 13.3 | 827.5 ± 49.5 | 824.6 ± 15.0 | 1.13 ± 0.05 | 1.31 ± 0.06 | 1.29 ± 0.06 | 1.52 ± 0.11 | 1.52 ± 0.07 |
| HRR_P_F | 1206.9 ± 19.8 | 1128.9 ± 27.8 | 945.9 ± 16.7 | 960.4 ± 27.4 | 834.8 ± 60.1 | 833.0 ± 28.4 | 1.07 ± 0.03 | 1.28 ± 0.03 | 1.26 ± 0.04 | 1.45 ± 0.11 | 1.45 ± 0.05 |
| HRR_D_F | 3508.1 ± 123.6 | 3607.0 ± 70.8 | 3056.2 ± 45.9 | 2972.0 ± 93.4 | 2436.2 ± 305.1 | 2355.7 ± 89.9 | 0.97 ± 0.04 | 1.15 ± 0.04 | 1.18 ± 0.06 | 1.44 ± 0.19 | 1.49 ± 0.08 |
| HRR_F_D | 3558.9 ± 82.2 | 3541.2 ± 49.5 | 3037.3 ± 45.4 | 2973.4 ± 170.6 | 2302.9 ± 48.4 | 2282.5 ± 81.7 | 1.00 ± 0.03 | 1.17 ± 0.03 | 1.20 ± 0.07 | 1.55 ± 0.05 | 1.56 ± 0.07 |
| HRR_G_P | 2586.2 ± 72.9 | 2635.6 ± 39.7 | 2028.8 ± 23.7 | 1931.2 ± 98.5 | 1630.8 ± 31.0 | 1621.1 ± 34.0 | 0.98 ± 0.03 | 1.27 ± 0.04 | 1.34 ± 0.08 | 1.59 ± 0.05 | 1.60 ± 0.06 |
| HRR_P_G | 2574.9 ± 61.6 | 2659.6 ± 30.3 | 2063.2 ± 15.9 | 1965.0 ± 79.1 | 1694.2 ± 68.1 | 1689.1 ± 75.9 | 0.97 ± 0.03 | 1.25 ± 0.03 | 1.31 ± 0.06 | 1.52 ± 0.07 | 1.52 ± 0.08 |
| HRR_D_G | 6855.5 ± 65.0 | 7078.6 ± 43.5 | 6200.2 ± 45.4 | 5131.9 ± 156.7 | 4541.1 ± 95.0 | 4549.5 ± 74.8 | 0.97 ± 0.01 | 1.11 ± 0.01 | 1.34 ± 0.04 | 1.51 ± 0.03 | 1.51 ± 0.03 |
| HRR_F_F | 8208.0 ± 95.4 | 8639.2 ± 232.7 | 8047.9 ± 84.7 | 6474.4 ± 124.1 | 5236.6 ± 76.4 | 5221.8 ± 185.0 | 0.95 ± 0.03 | 1.02 ± 0.02 | 1.27 ± 0.03 | 1.57 ± 0.03 | 1.57 ± 0.06 |
| HRR_G_D | 6797.3 ± 77.4 | 6893.0 ± 126.2 | 5921.7 ± 75.6 | 5021.9 ± 112.8 | 4444.1 ± 97.6 | 4567.7 ± 399.9 | 0.99 ± 0.02 | 1.15 ± 0.02 | 1.35 ± 0.03 | 1.53 ± 0.04 | 1.49 ± 0.13 |
| HRR_H_P | 4929.1 ± 79.2 | 4866.2 ± 78.7 | 3760.7 ± 59.8 | 3515.6 ± 115.6 | 3019.8 ± 49.2 | 3023.1 ± 59.7 | 1.01 ± 0.02 | 1.31 ± 0.03 | 1.40 ± 0.05 | 1.63 ± 0.04 | 1.63 ± 0.04 |
| HRR_P_H | 5029.8 ± 40.6 | 5076.0 ± 41.0 | 3874.5 ± 32.7 | 3645.0 ± 82.3 | 3041.1 ± 93.5 | 3025.7 ± 96.7 | 0.99 ± 0.01 | 1.30 ± 0.02 | 1.38 ± 0.03 | 1.65 ± 0.05 | 1.66 ± 0.05 |
| HRR_D_H | 12160.2 ± 339.6 | 12651.3 ± 479.4 | 10793.4 ± 298.5 | 9164.2 ± 223.1 | 7328.6 ± 139.7 | 7357.0 ± 171.1 | 0.96 ± 0.05 | 1.13 ± 0.04 | 1.33 ± 0.05 | 1.66 ± 0.06 | 1.65 ± 0.06 |
| HRR_F_G | 18777.3 ± 862.2 | 16418.7 ± 302.2 | 14492.5 ± 106.2 | 11936.1 ± 140.2 | 10197.1 ± 1540.4 | 9641.4 ± 192.5 | 1.14 ± 0.06 | 1.30 ± 0.06 | 1.57 ± 0.07 | 1.84 ± 0.29 | 1.95 ± 0.10 |
| HRR_G_F | 19454.7 ± 385.0 | 15848.5 ± 252.2 | 14213.9 ± 60.6 | 11443.8 ± 125.9 | 8826.5 ± 110.3 | 8752.0 ± 122.8 | 1.23 ± 0.03 | 1.37 ± 0.03 | 1.70 ± 0.04 | 2.20 ± 0.05 | 2.22 ± 0.05 |
| HRR_H_D | 12006.5 ± 74.9 | 12319.8 ± 256.0 | 10989.9 ± 461.8 | 9185.5 ± 211.2 | 7529.7 ± 239.5 | 7465.6 ± 197.5 | 0.97 ± 0.02 | 1.09 ± 0.05 | 1.31 ± 0.03 | 1.59 ± 0.05 | 1.61 ± 0.04 |
| HRR_I_P | 8379.7 ± 75.2 | 8594.0 ± 124.7 | 6309.7 ± 110.0 | 5687.5 ± 1047.2 | 4858.6 ± 201.7 | 4847.5 ± 203.0 | 0.98 ± 0.02 | 1.33 ± 0.03 | 1.47 ± 0.27 | 1.72 ± 0.07 | 1.73 ± 0.07 |
| HRR_P_I | 8960.2 ± 139.2 | 9093.3 ± 116.8 | 6764.5 ± 83.6 | 5860.7 ± 241.8 | 4627.4 ± 134.7 | 4663.4 ± 152.0 | 0.99 ± 0.02 | 1.32 ± 0.03 | 1.53 ± 0.07 | 1.94 ± 0.06 | 1.92 ± 0.07 |
| HRR_D_I | 24377.7 ± 225.8 | 21437.2 ± 258.7 | 17662.5 ± 417.6 | 14807.8 ± 187.1 | 12082.5 ± 572.9 | 12409.7 ± 800.7 | 1.14 ± 0.02 | 1.38 ± 0.04 | 1.65 ± 0.03 | 2.02 ± 0.10 | 1.96 ± 0.13 |
| HRR_F_H | 29290.0 ± 602.9 | 25541.1 ± 416.2 | 21785.5 ± 311.2 | 17977.0 ± 103.4 | 15925.3 ± 95.3 | 17007.3 ± 2172.0 | 1.15 ± 0.03 | 1.34 ± 0.03 | 1.63 ± 0.03 | 1.84 ± 0.04 | 1.72 ± 0.22 |
| HRR_G_G | 32534.8 ± 229.5 | 29654.3 ± 1076.6 | 25045.0 ± 672.5 | 19842.4 ± 250.9 | 18847.2 ± 594.9 | 18740.5 ± 366.0 | 1.10 ± 0.04 | 1.30 ± 0.04 | 1.64 ± 0.02 | 1.73 ± 0.06 | 1.74 ± 0.04 |
| HRR_H_F | 30520.9 ± 614.7 | 26466.2 ± 608.1 | 22278.6 ± 661.8 | 18762.7 ± 771.3 | 16355.6 ± 468.2 | 17037.0 ± 1418.0 | 1.15 ± 0.04 | 1.37 ± 0.05 | 1.63 ± 0.07 | 1.87 ± 0.07 | 1.79 ± 0.15 |
| HRR_I_D | 24700.0 ± 248.7 | 20351.0 ± 273.1 | 17098.7 ± 183.6 | 14915.2 ± 723.1 | 12114.9 ± 579.2 | 12224.1 ± 257.6 | 1.21 ± 0.02 | 1.44 ± 0.02 | 1.66 ± 0.08 | 2.04 ± 0.10 | 2.02 ± 0.05 |
| HRR_J_P | 13396.0 ± 107.7 | 13440.9 ± 198.9 | 10484.4 ± 491.8 | 8646.5 ± 120.6 | 7878.1 ± 159.2 | 7847.9 ± 131.0 | 1.00 ± 0.02 | 1.28 ± 0.06 | 1.55 ± 0.02 | 1.70 ± 0.04 | 1.71 ± 0.03 |
| HRR_P_J | 13878.7 ± 137.0 | 14757.7 ± 453.4 | 10790.7 ± 412.2 | 8832.8 ± 29.8 | 7797.4 ± 896.5 | 7416.2 ± 105.7 | 0.94 ± 0.03 | 1.29 ± 0.05 | 1.57 ± 0.02 | 1.78 ± 0.21 | 1.87 ± 0.03 |
| HRR_P_P_SAMECENTER | 178.2 ± 10.7 | 177.6 ± 8.1 | 183.6 ± 9.2 | 182.7 ± 8.5 | 184.6 ± 9.7 | 179.6 ± 8.4 | 1.00 ± 0.08 | 0.97 ± 0.08 | 0.98 ± 0.07 | 0.97 ± 0.08 | 0.99 ± 0.08 |
| HRR_D_P_SAMECENTER | 318.2 ± 16.1 | 293.7 ± 16.6 | 290.0 ± 12.3 | 294.5 ± 14.6 | 265.0 ± 21.0 | 262.5 ± 13.5 | 1.08 ± 0.08 | 1.10 ± 0.07 | 1.08 ± 0.08 | 1.20 ± 0.11 | 1.21 ± 0.09 |
| HRR_P_D_SAMECENTER | 310.2 ± 9.2 | 290.7 ± 12.4 | 288.6 ± 11.2 | 293.3 ± 10.0 | 257.2 ± 13.8 | 263.4 ± 8.4 | 1.07 ± 0.06 | 1.07 ± 0.05 | 1.06 ± 0.05 | 1.21 ± 0.07 | 1.18 ± 0.05 |
| HRR_D_D_SAMECENTER | 568.1 ± 9.3 | 585.7 ± 13.6 | 581.7 ± 7.5 | 584.9 ± 19.0 | 506.2 ± 11.6 | 504.3 ± 14.5 | 0.97 ± 0.03 | 0.98 ± 0.02 | 0.97 ± 0.04 | 1.12 ± 0.03 | 1.13 ± 0.04 |
| HRR_F_P_SAMECENTER | 497.5 ± 22.1 | 496.9 ± 24.3 | 496.6 ± 27.6 | 495.3 ± 24.8 | 423.5 ± 17.7 | 422.7 ± 12.1 | 1.00 ± 0.07 | 1.00 ± 0.07 | 1.00 ± 0.07 | 1.17 ± 0.07 | 1.18 ± 0.06 |
| HRR_P_F_SAMECENTER | 487.0 ± 19.0 | 494.0 ± 17.4 | 492.0 ± 19.8 | 504.7 ± 27.7 | 429.2 ± 17.4 | 425.2 ± 10.1 | 0.99 ± 0.05 | 0.99 ± 0.06 | 0.96 ± 0.06 | 1.13 ± 0.06 | 1.15 ± 0.05 |
| HRR_D_F_SAMECENTER | 1415.8 ± 29.5 | 1394.9 ± 32.7 | 1397.5 ± 45.2 | 1424.5 ± 51.2 | 1373.0 ± 55.3 | 1355.7 ± 42.6 | 1.01 ± 0.03 | 1.01 ± 0.04 | 0.99 ± 0.04 | 1.03 ± 0.05 | 1.04 ± 0.04 |
| HRR_F_D_SAMECENTER | 1423.3 ± 41.0 | 1402.0 ± 25.8 | 1393.9 ± 21.8 | 1386.4 ± 39.7 | 1347.8 ± 42.5 | 1345.9 ± 49.3 | 1.02 ± 0.03 | 1.02 ± 0.03 | 1.03 ± 0.04 | 1.06 ± 0.05 | 1.06 ± 0.05 |
| HRR_G_P_SAMECENTER | 993.3 ± 67.3 | 1000.2 ± 52.4 | 1006.1 ± 77.6 | 1011.2 ± 80.5 | 922.8 ± 72.2 | 905.8 ± 73.4 | 0.99 ± 0.09 | 0.99 ± 0.10 | 0.98 ± 0.10 | 1.08 ± 0.11 | 1.10 ± 0.12 |
| HRR_P_G_SAMECENTER | 967.0 ± 34.2 | 977.4 ± 37.0 | 970.5 ± 43.7 | 981.6 ± 29.6 | 892.3 ± 92.4 | 865.7 ± 89.4 | 0.99 ± 0.05 | 1.00 ± 0.06 | 0.99 ± 0.05 | 1.08 ± 0.12 | 1.12 ± 0.12 |
| HRR_D_G_SAMECENTER | 2894.9 ± 69.4 | 2849.4 ± 88.4 | 2817.6 ± 97.2 | 2776.3 ± 73.2 | 2896.8 ± 166.6 | 2846.9 ± 139.0 | 1.02 ± 0.04 | 1.03 ± 0.04 | 1.04 ± 0.04 | 1.00 ± 0.06 | 1.02 ± 0.06 |
| HRR_F_F_SAMECENTER | 3282.0 ± 44.4 | 3252.5 ± 98.2 | 3189.0 ± 31.6 | 3216.3 ± 95.1 | 3241.9 ± 164.0 | 3209.5 ± 157.2 | 1.01 ± 0.03 | 1.03 ± 0.02 | 1.02 ± 0.03 | 1.01 ± 0.05 | 1.02 ± 0.05 |
| HRR_G_D_SAMECENTER | 2805.5 ± 55.9 | 2769.8 ± 50.3 | 2829.8 ± 55.5 | 2763.3 ± 46.8 | 2728.5 ± 150.0 | 2725.7 ± 134.2 | 1.01 ± 0.03 | 0.99 ± 0.03 | 1.02 ± 0.03 | 1.03 ± 0.06 | 1.03 ± 0.05 |
| HRR_H_P_SAMECENTER | 1894.0 ± 34.6 | 1868.8 ± 23.0 | 1918.8 ± 45.1 | 1836.5 ± 81.4 | 1761.8 ± 37.0 | 1754.9 ± 29.3 | 1.01 ± 0.02 | 0.99 ± 0.03 | 1.03 ± 0.05 | 1.08 ± 0.03 | 1.08 ± 0.03 |
| HRR_P_H_SAMECENTER | 1922.3 ± 28.2 | 1891.7 ± 28.3 | 1921.9 ± 30.8 | 1861.8 ± 42.1 | 1804.2 ± 88.7 | 1789.2 ± 85.7 | 1.02 ± 0.02 | 1.00 ± 0.02 | 1.03 ± 0.03 | 1.07 ± 0.05 | 1.07 ± 0.05 |
| HRR_D_H_SAMECENTER | 5357.6 ± 137.4 | 5258.3 ± 65.1 | 5204.3 ± 121.0 | 4983.3 ± 72.1 | 4840.9 ± 139.2 | 4841.5 ± 87.4 | 1.02 ± 0.03 | 1.03 ± 0.04 | 1.08 ± 0.03 | 1.11 ± 0.04 | 1.11 ± 0.03 |
| HRR_F_G_SAMECENTER | 6337.1 ± 83.2 | 6160.6 ± 156.7 | 6129.0 ± 124.3 | 6053.4 ± 116.6 | 5972.7 ± 497.7 | 5884.7 ± 250.7 | 1.03 ± 0.03 | 1.03 ± 0.02 | 1.05 ± 0.02 | 1.06 ± 0.09 | 1.08 ± 0.05 |
| HRR_G_F_SAMECENTER | 6179.6 ± 50.2 | 6139.4 ± 76.1 | 6084.7 ± 77.9 | 6061.1 ± 258.9 | 5883.5 ± 119.9 | 5769.8 ± 139.8 | 1.01 ± 0.01 | 1.02 ± 0.02 | 1.02 ± 0.04 | 1.05 ± 0.02 | 1.07 ± 0.03 |
| HRR_H_D_SAMECENTER | 5345.5 ± 108.0 | 5191.9 ± 125.8 | 5156.1 ± 132.9 | 5029.3 ± 105.8 | 4801.9 ± 99.5 | 4795.3 ± 118.2 | 1.03 ± 0.03 | 1.04 ± 0.03 | 1.06 ± 0.03 | 1.11 ± 0.03 | 1.11 ± 0.04 |
| HRR_I_P_SAMECENTER | 3673.5 ± 120.2 | 3621.4 ± 93.1 | 3588.4 ± 137.8 | 3404.4 ± 132.6 | 3035.7 ± 104.3 | 3020.6 ± 73.1 | 1.01 ± 0.04 | 1.02 ± 0.05 | 1.08 ± 0.05 | 1.21 ± 0.06 | 1.22 ± 0.05 |
| HRR_P_I_SAMECENTER | 3637.5 ± 105.7 | 3596.9 ± 87.1 | 3577.1 ± 98.7 | 3346.2 ± 47.7 | 3016.6 ± 50.1 | 3047.4 ± 59.7 | 1.01 ± 0.04 | 1.02 ± 0.04 | 1.09 ± 0.04 | 1.21 ± 0.04 | 1.19 ± 0.04 |
| HRR_D_I_SAMECENTER | 8361.1 ± 56.0 | 8333.6 ± 34.3 | 7811.0 ± 36.6 | 7509.7 ± 37.3 | 7259.1 ± 131.6 | 7224.1 ± 98.2 | 1.00 ± 0.01 | 1.07 ± 0.01 | 1.11 ± 0.01 | 1.15 ± 0.02 | 1.16 ± 0.02 |
| HRR_F_H_SAMECENTER | 9103.7 ± 287.2 | 10503.2 ± 490.4 | 9503.8 ± 119.0 | 9170.0 ± 11.7 | 8972.1 ± 120.2 | 8943.5 ± 120.8 | 0.87 ± 0.05 | 0.96 ± 0.03 | 0.99 ± 0.03 | 1.01 ± 0.03 | 1.02 ± 0.03 |
| HRR_G_G_SAMECENTER | 9860.4 ± 420.0 | 11102.4 ± 534.3 | 10301.3 ± 450.6 | 9728.7 ± 496.4 | 9999.2 ± 612.7 | 9808.8 ± 529.0 | 0.89 ± 0.06 | 0.96 ± 0.06 | 1.01 ± 0.07 | 0.99 ± 0.07 | 1.01 ± 0.07 |
| HRR_H_F_SAMECENTER | 9298.8 ± 358.2 | 10320.9 ± 185.4 | 9324.8 ± 131.3 | 9172.5 ± 468.4 | 9480.9 ± 622.5 | 9434.0 ± 530.1 | 0.90 ± 0.04 | 1.00 ± 0.04 | 1.01 ± 0.06 | 0.98 ± 0.07 | 0.99 ± 0.07 |
| HRR_I_D_SAMECENTER | 8358.2 ± 100.9 | 8290.4 ± 99.9 | 7961.1 ± 386.8 | 7475.8 ± 174.9 | 7385.8 ± 287.9 | 7379.4 ± 207.2 | 1.01 ± 0.02 | 1.05 ± 0.05 | 1.12 ± 0.03 | 1.13 ± 0.05 | 1.13 ± 0.03 |
| HRR_J_P_SAMECENTER | 5995.3 ± 377.8 | 6123.0 ± 362.3 | 5356.8 ± 254.6 | 4975.2 ± 187.4 | 4771.1 ± 147.3 | 4738.8 ± 199.1 | 0.98 ± 0.08 | 1.12 ± 0.09 | 1.21 ± 0.09 | 1.26 ± 0.09 | 1.27 ± 0.10 |
| HRR_P_J_SAMECENTER | 5931.9 ± 70.8 | 5883.5 ± 69.4 | 5319.8 ± 54.1 | 4874.4 ± 48.0 | 4918.7 ± 158.6 | 4920.6 ± 160.1 | 1.01 ± 0.02 | 1.12 ± 0.02 | 1.22 ± 0.02 | 1.21 ± 0.04 | 1.21 ± 0.04 |
| VRR_P_S | 104.1 ± 8.6 | 97.4 ± 7.0 | 98.5 ± 7.2 | 97.6 ± 7.0 | 104.4 ± 8.2 | 99.3 ± 5.9 | 1.07 ± 0.12 | 1.06 ± 0.12 | 1.07 ± 0.12 | 1.00 ± 0.11 | 1.05 ± 0.11 |
| VRR_S_P | 111.3 ± 1.4 | 103.6 ± 1.2 | 105.7 ± 5.4 | 103.9 ± 0.8 | 111.1 ± 1.2 | 104.2 ± 1.4 | 1.08 ± 0.02 | 1.05 ± 0.06 | 1.07 ± 0.02 | 1.00 ± 0.02 | 1.07 ± 0.02 |
| VRR_D_S | 140.1 ± 12.8 | 135.1 ± 11.8 | 134.7 ± 11.3 | 140.7 ± 15.9 | 151.1 ± 14.9 | 133.7 ± 12.0 | 1.04 ± 0.13 | 1.04 ± 0.13 | 1.00 ± 0.14 | 0.93 ± 0.12 | 1.05 ± 0.13 |
| VRR_P_P | 206.9 ± 20.3 | 165.3 ± 13.3 | 164.7 ± 13.9 | 166.1 ± 11.3 | 191.5 ± 16.9 | 166.6 ± 13.8 | 1.25 ± 0.16 | 1.26 ± 0.16 | 1.25 ± 0.15 | 1.08 ± 0.14 | 1.24 ± 0.16 |
| VRR_S_D | 140.9 ± 13.2 | 138.4 ± 12.7 | 135.1 ± 14.0 | 136.5 ± 14.0 | 154.9 ± 12.1 | 134.8 ± 13.4 | 1.02 ± 0.13 | 1.04 ± 0.15 | 1.03 ± 0.14 | 0.91 ± 0.11 | 1.05 ± 0.14 |
| VRR_D_P | 612.5 ± 16.0 | 422.3 ± 19.1 | 405.1 ± 18.0 | 416.5 ± 11.8 | 455.6 ± 28.0 | 403.9 ± 18.6 | 1.45 ± 0.08 | 1.51 ± 0.08 | 1.47 ± 0.06 | 1.34 ± 0.09 | 1.52 ± 0.08 |
| VRR_F_S | 317.6 ± 10.4 | 314.0 ± 3.7 | 273.7 ± 3.7 | 272.2 ± 2.2 | 272.2 ± 3.0 | 273.5 ± 1.9 | 1.01 ± 0.04 | 1.16 ± 0.04 | 1.17 ± 0.04 | 1.17 ± 0.04 | 1.16 ± 0.04 |
| VRR_P_D | 574.3 ± 33.2 | 425.7 ± 18.2 | 424.5 ± 18.0 | 429.7 ± 19.8 | 446.8 ± 23.6 | 428.9 ± 15.8 | 1.35 ± 0.10 | 1.35 ± 0.10 | 1.34 ± 0.10 | 1.29 ± 0.10 | 1.34 ± 0.09 |
| VRR_S_F | 310.4 ± 2.1 | 317.1 ± 2.5 | 274.2 ± 1.7 | 272.1 ± 1.7 | 274.3 ± 9.7 | 273.0 ± 1.3 | 0.98 ± 0.01 | 1.13 ± 0.01 | 1.14 ± 0.01 | 1.13 ± 0.04 | 1.14 ± 0.01 |
| VRR_D_D | 2508.2 ± 113.7 | 1789.8 ± 41.1 | 1347.8 ± 20.9 | 1205.7 ± 49.9 | 1176.5 ± 45.3 | 1177.4 ± 44.5 | 1.40 ± 0.07 | 1.86 ± 0.09 | 2.08 ± 0.13 | 2.13 ± 0.13 | 2.13 ± 0.13 |
| VRR_F_P | 2058.8 ± 119.8 | 1005.0 ± 10.2 | 848.9 ± 10.5 | 803.2 ± 12.2 | 793.7 ± 18.1 | 791.2 ± 19.2 | 2.05 ± 0.12 | 2.43 ± 0.14 | 2.56 ± 0.15 | 2.59 ± 0.16 | 2.60 ± 0.16 |
| VRR_G_S | 707.4 ± 14.0 | 739.1 ± 12.3 | 556.6 ± 4.7 | 569.7 ± 13.3 | 581.2 ± 16.8 | 570.1 ± 9.1 | 0.96 ± 0.02 | 1.27 ± 0.03 | 1.24 ± 0.04 | 1.22 ± 0.04 | 1.24 ± 0.03 |
| VRR_P_F | 1736.8 ± 102.1 | 1039.3 ± 9.4 | 1042.4 ± 9.9 | 902.5 ± 32.6 | 890.6 ± 29.9 | 891.3 ± 36.5 | 1.67 ± 0.10 | 1.67 ± 0.10 | 1.92 ± 0.13 | 1.95 ± 0.13 | 1.95 ± 0.14 |
| VRR_S_G | 705.7 ± 11.2 | 738.6 ± 12.6 | 553.8 ± 5.4 | 557.5 ± 5.0 | 566.3 ± 5.8 | 560.6 ± 5.4 | 0.96 ± 0.02 | 1.27 ± 0.02 | 1.27 ± 0.02 | 1.25 ± 0.02 | 1.26 ± 0.02 |
| VRR_D_F | 6022.6 ± 73.8 | 4041.2 ± 82.5 | 3369.5 ± 56.7 | 3006.6 ± 137.6 | 2930.4 ± 70.6 | 2889.8 ± 30.7 | 1.49 ± 0.04 | 1.79 ± 0.04 | 2.00 ± 0.09 | 2.06 ± 0.06 | 2.08 ± 0.03 |
| VRR_F_D | 6416.4 ± 176.0 | 4128.0 ± 212.2 | 3090.0 ± 60.0 | 2432.4 ± 98.5 | 2396.3 ± 120.0 | 2399.1 ± 90.7 | 1.55 ± 0.09 | 2.08 ± 0.07 | 2.64 ± 0.13 | 2.68 ± 0.15 | 2.67 ± 0.12 |
| VRR_G_P | 5115.8 ± 68.7 | 2370.0 ± 62.9 | 1770.0 ± 42.1 | 1503.9 ± 18.4 | 1485.0 ± 26.3 | 1480.2 ± 16.5 | 2.16 ± 0.06 | 2.89 ± 0.08 | 3.40 ± 0.06 | 3.45 ± 0.08 | 3.46 ± 0.06 |
| VRR_H_S | 1518.1 ± 14.7 | 1554.6 ± 15.7 | 1079.4 ± 35.7 | 1087.3 ± 29.7 | 1104.1 ± 56.3 | 1079.5 ± 29.8 | 0.98 ± 0.01 | 1.41 ± 0.05 | 1.40 ± 0.04 | 1.37 ± 0.07 | 1.41 ± 0.04 |
| VRR_P_G | 3983.3 ± 116.8 | 2475.5 ± 31.1 | 2216.6 ± 30.7 | 2021.0 ± 37.5 | 2013.2 ± 76.3 | 2001.9 ± 57.5 | 1.61 ± 0.05 | 1.80 ± 0.06 | 1.97 ± 0.07 | 1.98 ± 0.09 | 1.99 ± 0.08 |
| VRR_S_H | 1533.6 ± 48.1 | 1538.6 ± 25.3 | 1058.3 ± 11.0 | 1067.7 ± 13.0 | 1070.8 ± 9.4 | 1063.8 ± 10.6 | 1.00 ± 0.04 | 1.45 ± 0.05 | 1.44 ± 0.05 | 1.43 ± 0.05 | 1.44 ± 0.05 |
| VRR_D_G | 11966.1 ± 301.7 | 7928.6 ± 86.4 | 6815.4 ± 48.2 | 6030.2 ± 33.9 | 5974.1 ± 58.6 | 5972.2 ± 30.0 | 1.51 ± 0.04 | 1.76 ± 0.05 | 1.98 ± 0.05 | 2.00 ± 0.05 | 2.00 ± 0.05 |
| VRR_F_F | 17257.2 ± 1632.8 | 10927.3 ± 68.5 | 7294.9 ± 303.0 | 5744.5 ± 164.6 | 5653.3 ± 59.8 | 5630.0 ± 37.6 | 1.58 ± 0.15 | 2.37 ± 0.24 | 3.00 ± 0.30 | 3.05 ± 0.29 | 3.07 ± 0.29 |
| VRR_G_D | 15107.7 ± 915.8 | 7946.7 ± 282.2 | 6041.8 ± 211.8 | 4369.5 ± 128.4 | 4269.7 ± 79.7 | 4249.5 ± 53.0 | 1.90 ± 0.13 | 2.50 ± 0.18 | 3.46 ± 0.23 | 3.54 ± 0.22 | 3.56 ± 0.22 |
| VRR_H_P | 9930.3 ± 200.2 | 4663.6 ± 63.2 | 3633.3 ± 30.3 | 2645.3 ± 76.9 | 2563.5 ± 76.7 | 2572.0 ± 81.7 | 2.13 ± 0.05 | 2.73 ± 0.06 | 3.75 ± 0.13 | 3.87 ± 0.14 | 3.86 ± 0.15 |
| VRR_I_S | 3065.4 ± 68.6 | 2981.0 ± 54.1 | 1874.8 ± 48.2 | 1709.6 ± 14.5 | 1703.5 ± 18.3 | 1705.8 ± 19.8 | 1.03 ± 0.03 | 1.64 ± 0.06 | 1.79 ± 0.04 | 1.80 ± 0.04 | 1.80 ± 0.05 |
| VRR_P_H | 7357.3 ± 179.3 | 4860.7 ± 42.5 | 4228.2 ± 24.9 | 3582.0 ± 168.1 | 3501.8 ± 177.0 | 3508.1 ± 140.8 | 1.51 ± 0.04 | 1.74 ± 0.04 | 2.05 ± 0.11 | 2.10 ± 0.12 | 2.10 ± 0.10 |
| VRR_S_I | 3081.1 ± 64.8 | 3698.3 ± 1612.8 | 1875.9 ± 55.7 | 1734.5 ± 42.4 | 1710.9 ± 27.8 | 1713.8 ± 31.0 | 0.83 ± 0.36 | 1.64 ± 0.06 | 1.78 ± 0.06 | 1.80 ± 0.05 | 1.80 ± 0.05 |
| VRR_D_H | 27167.5 ± 490.9 | 13062.4 ± 421.3 | 12461.3 ± 202.7 | 10200.3 ± 182.4 | 10156.1 ± 176.9 | 10451.7 ± 759.2 | 2.08 ± 0.08 | 2.18 ± 0.05 | 2.66 ± 0.07 | 2.68 ± 0.07 | 2.60 ± 0.19 |
| VRR_F_G | 39308.8 ± 200.5 | 22802.0 ± 86.9 | 13420.4 ± 127.8 | 10384.1 ± 123.6 | 10334.7 ± 141.2 | 10538.0 ± 520.4 | 1.72 ± 0.01 | 2.93 ± 0.03 | 3.79 ± 0.05 | 3.80 ± 0.06 | 3.73 ± 0.19 |
| VRR_G_F | 48596.7 ± 2987.9 | 22694.1 ± 942.0 | 13170.1 ± 243.3 | 8875.1 ± 397.8 | 9770.0 ± 2336.6 | 8620.5 ± 79.2 | 2.14 ± 0.16 | 3.69 ± 0.24 | 5.48 ± 0.42 | 4.97 ± 1.23 | 5.64 ± 0.35 |
| VRR_H_D | 40384.4 ± 498.1 | 13148.7 ± 473.5 | 9857.5 ± 282.1 | 6622.7 ± 69.4 | 6644.4 ± 171.3 | 6545.0 ± 85.3 | 3.07 ± 0.12 | 4.10 ± 0.13 | 6.10 ± 0.10 | 6.08 ± 0.17 | 6.17 ± 0.11 |
| VRR_I_P | 24484.3 ± 260.4 | 8602.7 ± 62.3 | 6304.4 ± 65.0 | 4265.3 ± 113.1 | 4259.2 ± 86.4 | 4294.9 ± 67.0 | 2.85 ± 0.04 | 3.88 ± 0.06 | 5.74 ± 0.16 | 5.75 ± 0.13 | 5.70 ± 0.11 |
| VRR_J_S | 5589.9 ± 96.6 | 5485.1 ± 68.4 | 3216.6 ± 165.8 | 2752.1 ± 73.7 | 2732.4 ± 57.0 | 2724.6 ± 42.3 | 1.02 ± 0.02 | 1.74 ± 0.09 | 2.03 ± 0.06 | 2.05 ± 0.06 | 2.05 ± 0.05 |
| VRR_P_I | 12823.7 ± 354.5 | 8537.2 ± 79.2 | 6604.3 ± 94.8 | 5349.2 ± 94.5 | 5312.0 ± 125.0 | 5291.2 ± 115.7 | 1.50 ± 0.04 | 1.94 ± 0.06 | 2.40 ± 0.08 | 2.41 ± 0.09 | 2.42 ± 0.09 |
| VRR_S_J | 5657.8 ± 105.9 | 5485.0 ± 45.5 | 3147.5 ± 33.5 | 2702.7 ± 11.2 | 2712.4 ± 28.0 | 2733.5 ± 36.6 | 1.03 ± 0.02 | 1.80 ± 0.04 | 2.09 ± 0.04 | 2.09 ± 0.04 | 2.07 ± 0.05 |
| VRR_D_I | 50161.2 ± 716.1 | 20586.3 ± 809.1 | 18552.4 ± 113.2 | 14931.0 ± 415.9 | 15512.3 ± 1155.7 | 15210.8 ± 937.8 | 2.44 ± 0.10 | 2.70 ± 0.04 | 3.36 ± 0.11 | 3.23 ± 0.25 | 3.30 ± 0.21 |
| VRR_F_H | 76697.7 ± 131.2 | 36362.7 ± 205.2 | 26639.2 ± 4018.6 | 20881.9 ± 964.7 | 21234.3 ± 267.1 | 21795.1 ± 1563.8 | 2.11 ± 0.01 | 2.88 ± 0.43 | 3.67 ± 0.17 | 3.61 ± 0.05 | 3.52 ± 0.25 |
| VRR_G_G | 90737.8 ± 592.8 | 60792.9 ± 12041.4 | 24088.0 ± 539.2 | 17722.8 ± 433.7 | 18041.4 ± 443.3 | 20476.6 ± 5712.2 | 1.49 ± 0.30 | 3.77 ± 0.09 | 5.12 ± 0.13 | 5.03 ± 0.13 | 4.43 ± 1.24 |
| VRR_H_F | 87923.1 ± 550.1 | 41787.8 ± 11078.9 | 21300.2 ± 817.2 | 13301.0 ± 558.8 | 13110.4 ± 388.2 | 13085.5 ± 254.3 | 2.10 ± 0.56 | 4.13 ± 0.16 | 6.61 ± 0.28 | 6.71 ± 0.20 | 6.72 ± 0.14 |
| VRR_I_D | 75844.5 ± 790.2 | 20562.2 ± 546.9 | 15857.9 ± 659.9 | 9931.7 ± 622.1 | 9554.8 ± 285.4 | 9316.8 ± 185.9 | 3.69 ± 0.11 | 4.78 ± 0.21 | 7.64 ± 0.48 | 7.94 ± 0.25 | 8.14 ± 0.18 |
| VRR_J_P | 41081.2 ± 119.8 | 14074.2 ± 235.8 | 9751.9 ± 121.3 | 6382.3 ± 201.4 | 6368.0 ± 257.0 | 6461.8 ± 476.1 | 2.92 ± 0.05 | 4.21 ± 0.05 | 6.44 ± 0.20 | 6.45 ± 0.26 | 6.36 ± 0.47 |
| VRR_K_S | 9007.0 ± 272.0 | 9042.2 ± 139.1 | 4770.0 ± 56.9 | 4127.2 ± 30.7 | 4108.6 ± 58.7 | 4285.9 ± 351.1 | 1.00 ± 0.03 | 1.89 ± 0.06 | 2.18 ± 0.07 | 2.19 ± 0.07 | 2.10 ± 0.18 |
| VRR_P_J | 27543.9 ± 535.8 | 13725.2 ± 55.5 | 10035.3 ± 164.3 | 7776.2 ± 263.6 | 8039.0 ± 365.2 | 8111.1 ± 771.6 | 2.01 ± 0.04 | 2.74 ± 0.07 | 3.54 ± 0.14 | 3.43 ± 0.17 | 3.40 ± 0.33 |
| VRR_S_K | 8953.9 ± 371.9 | 8952.9 ± 115.7 | 4795.0 ± 64.6 | 4126.8 ± 63.8 | 4121.8 ± 43.8 | 4118.4 ± 24.0 | 1.00 ± 0.04 | 1.87 ± 0.08 | 2.17 ± 0.10 | 2.17 ± 0.09 | 2.17 ± 0.09 |
| VRR_P_S_SAMECENTER | 87.7 ± 7.9 | 88.1 ± 7.5 | 87.7 ± 6.2 | 87.4 ± 7.2 | 90.2 ± 8.7 | 89.9 ± 6.8 | 1.00 ± 0.12 | 1.00 ± 0.11 | 1.00 ± 0.12 | 0.97 ± 0.13 | 0.98 ± 0.11 |
| VRR_S_P_SAMECENTER | 88.4 ± 8.1 | 88.9 ± 5.9 | 88.3 ± 6.8 | 88.0 ± 7.8 | 88.7 ± 7.9 | 88.8 ± 7.3 | 0.99 ± 0.11 | 1.00 ± 0.12 | 1.00 ± 0.13 | 1.00 ± 0.13 | 1.00 ± 0.12 |
| VRR_D_S_SAMECENTER | 134.8 ± 13.3 | 133.3 ± 12.2 | 134.1 ± 13.2 | 135.5 ± 12.3 | 140.4 ± 15.0 | 133.7 ± 10.6 | 1.01 ± 0.14 | 1.01 ± 0.14 | 1.00 ± 0.13 | 0.96 ± 0.14 | 1.01 ± 0.13 |
| VRR_P_P_SAMECENTER | 155.6 ± 13.2 | 163.2 ± 22.0 | 156.4 ± 10.3 | 156.7 ± 11.6 | 172.4 ± 12.3 | 153.5 ± 11.7 | 0.95 ± 0.15 | 0.99 ± 0.11 | 0.99 ± 0.11 | 0.90 ± 0.10 | 1.01 ± 0.12 |
| VRR_S_D_SAMECENTER | 138.0 ± 10.7 | 139.4 ± 11.0 | 139.3 ± 10.4 | 139.1 ± 11.1 | 141.5 ± 13.6 | 138.1 ± 11.7 | 0.99 ± 0.11 | 0.99 ± 0.11 | 0.99 ± 0.11 | 0.98 ± 0.12 | 1.00 ± 0.12 |
| VRR_D_P_SAMECENTER | 263.0 ± 21.6 | 272.2 ± 28.0 | 292.8 ± 45.5 | 291.3 ± 37.7 | 327.2 ± 41.4 | 307.3 ± 49.3 | 0.97 ± 0.13 | 0.90 ± 0.16 | 0.90 ± 0.14 | 0.80 ± 0.12 | 0.86 ± 0.15 |
| VRR_F_S_SAMECENTER | 215.9 ± 8.4 | 208.2 ± 11.0 | 203.9 ± 13.8 | 203.9 ± 12.0 | 215.6 ± 13.3 | 201.6 ± 13.7 | 1.04 ± 0.07 | 1.06 ± 0.08 | 1.06 ± 0.07 | 1.00 ± 0.07 | 1.07 ± 0.08 |
| VRR_P_D_SAMECENTER | 255.6 ± 15.6 | 272.9 ± 14.8 | 290.3 ± 27.8 | 289.4 ± 15.3 | 334.7 ± 29.4 | 291.9 ± 14.8 | 0.94 ± 0.08 | 0.88 ± 0.10 | 0.88 ± 0.07 | 0.76 ± 0.08 | 0.88 ± 0.07 |
| VRR_S_F_SAMECENTER | 197.8 ± 9.7 | 193.0 ± 12.3 | 186.1 ± 6.4 | 186.8 ± 5.7 | 196.8 ± 7.4 | 180.5 ± 6.9 | 1.02 ± 0.08 | 1.06 ± 0.06 | 1.06 ± 0.06 | 1.01 ± 0.06 | 1.10 ± 0.07 |
| VRR_D_D_SAMECENTER | 664.7 ± 25.8 | 661.3 ± 27.9 | 662.9 ± 23.1 | 677.6 ± 35.5 | 739.5 ± 27.9 | 684.1 ± 29.0 | 1.01 ± 0.06 | 1.00 ± 0.05 | 0.98 ± 0.06 | 0.90 ± 0.05 | 0.97 ± 0.06 |
| VRR_F_P_SAMECENTER | 525.1 ± 30.7 | 511.8 ± 15.7 | 494.0 ± 18.9 | 504.0 ± 30.2 | 570.3 ± 30.7 | 511.4 ± 28.4 | 1.03 ± 0.07 | 1.06 ± 0.07 | 1.04 ± 0.09 | 0.92 ± 0.07 | 1.03 ± 0.08 |
| VRR_G_S_SAMECENTER | 275.9 ± 27.3 | 271.1 ± 16.6 | 266.5 ± 17.2 | 268.4 ± 18.9 | 348.3 ± 42.3 | 259.0 ± 21.8 | 1.02 ± 0.12 | 1.04 ± 0.12 | 1.03 ± 0.12 | 0.79 ± 0.12 | 1.07 ± 0.14 |
| VRR_P_F_SAMECENTER | 573.1 ± 56.3 | 577.3 ± 69.4 | 554.8 ± 58.9 | 546.2 ± 59.6 | 607.5 ± 66.6 | 550.0 ± 57.8 | 0.99 ± 0.15 | 1.03 ± 0.15 | 1.05 ± 0.15 | 0.94 ± 0.14 | 1.04 ± 0.15 |
| VRR_S_G_SAMECENTER | 281.0 ± 20.2 | 281.5 ± 28.6 | 274.1 ± 20.3 | 297.2 ± 45.3 | 353.2 ± 15.6 | 264.5 ± 17.3 | 1.00 ± 0.12 | 1.03 ± 0.11 | 0.95 ± 0.16 | 0.80 ± 0.07 | 1.06 ± 0.10 |
| VRR_D_F_SAMECENTER | 1897.9 ± 27.4 | 1917.4 ± 21.8 | 1940.3 ± 29.8 | 1982.6 ± 30.5 | 1970.7 ± 62.2 | 1968.1 ± 58.5 | 0.99 ± 0.02 | 0.98 ± 0.02 | 0.96 ± 0.02 | 0.96 ± 0.03 | 0.96 ± 0.03 |
| VRR_F_D_SAMECENTER | 1882.5 ± 26.4 | 1906.7 ± 27.8 | 1913.0 ± 33.7 | 1924.0 ± 75.5 | 1964.7 ± 88.0 | 1954.4 ± 84.7 | 0.99 ± 0.02 | 0.98 ± 0.02 | 0.98 ± 0.04 | 0.96 ± 0.04 | 0.96 ± 0.04 |
| VRR_G_P_SAMECENTER | 1039.6 ± 31.3 | 1045.2 ± 40.9 | 1024.3 ± 45.6 | 1063.2 ± 33.5 | 1087.5 ± 61.1 | 1080.7 ± 52.9 | 0.99 ± 0.05 | 1.01 ± 0.05 | 0.98 ± 0.04 | 0.96 ± 0.06 | 0.96 ± 0.06 |
| VRR_H_S_SAMECENTER | 462.2 ± 56.2 | 452.3 ± 59.6 | 451.9 ± 43.5 | 461.2 ± 30.0 | 527.5 ± 69.6 | 438.8 ± 30.1 | 1.02 ± 0.18 | 1.02 ± 0.16 | 1.00 ± 0.14 | 0.88 ± 0.16 | 1.05 ± 0.15 |
| VRR_P_G_SAMECENTER | 975.4 ± 37.8 | 998.9 ± 51.8 | 989.5 ± 55.6 | 1043.3 ± 74.8 | 1050.8 ± 87.3 | 1049.0 ± 77.0 | 0.98 ± 0.06 | 0.99 ± 0.07 | 0.93 ± 0.08 | 0.93 ± 0.09 | 0.93 ± 0.08 |
| VRR_S_H_SAMECENTER | 457.9 ± 45.3 | 440.7 ± 33.0 | 436.5 ± 32.7 | 445.7 ± 31.0 | 515.7 ± 78.0 | 425.6 ± 32.8 | 1.04 ± 0.13 | 1.05 ± 0.13 | 1.03 ± 0.12 | 0.89 ± 0.16 | 1.08 ± 0.14 |
| VRR_D_G_SAMECENTER | 4264.6 ± 44.6 | 4212.1 ± 55.8 | 4307.1 ± 98.0 | 4530.5 ± 58.7 | 4484.1 ± 67.3 | 4486.6 ± 28.8 | 1.01 ± 0.02 | 0.99 ± 0.02 | 0.94 ± 0.02 | 0.95 ± 0.02 | 0.95 ± 0.01 |
| VRR_F_F_SAMECENTER | 5083.6 ± 23.2 | 5105.6 ± 69.5 | 5066.1 ± 50.2 | 5588.9 ± 88.0 | 5581.1 ± 95.1 | 5564.3 ± 111.3 | 1.00 ± 0.01 | 1.00 ± 0.01 | 0.91 ± 0.01 | 0.91 ± 0.02 | 0.91 ± 0.02 |
| VRR_G_D_SAMECENTER | 4292.6 ± 64.3 | 4311.6 ± 41.6 | 4269.9 ± 33.1 | 4531.9 ± 31.9 | 4480.0 ± 70.2 | 4490.0 ± 44.3 | 1.00 ± 0.02 | 1.01 ± 0.02 | 0.95 ± 0.02 | 0.96 ± 0.02 | 0.96 ± 0.02 |
| VRR_H_P_SAMECENTER | 2286.6 ± 85.7 | 2301.6 ± 23.3 | 2270.3 ± 35.0 | 2224.3 ± 47.0 | 2238.1 ± 59.0 | 2238.5 ± 61.6 | 0.99 ± 0.04 | 1.01 ± 0.04 | 1.03 ± 0.04 | 1.02 ± 0.05 | 1.02 ± 0.05 |
| VRR_I_S_SAMECENTER | 810.3 ± 40.6 | 836.1 ± 31.2 | 819.1 ± 31.8 | 783.5 ± 33.4 | 762.2 ± 25.5 | 761.0 ± 33.7 | 0.97 ± 0.06 | 0.99 ± 0.06 | 1.03 ± 0.07 | 1.06 ± 0.06 | 1.06 ± 0.07 |
| VRR_P_H_SAMECENTER | 2285.1 ± 45.0 | 2315.2 ± 40.3 | 2300.1 ± 37.6 | 2344.5 ± 39.7 | 2340.9 ± 59.9 | 2329.3 ± 40.0 | 0.99 ± 0.03 | 0.99 ± 0.03 | 0.97 ± 0.03 | 0.98 ± 0.03 | 0.98 ± 0.03 |
| VRR_S_I_SAMECENTER | 790.7 ± 20.9 | 796.9 ± 24.7 | 772.7 ± 31.5 | 746.1 ± 33.6 | 748.0 ± 40.9 | 740.7 ± 35.3 | 0.99 ± 0.04 | 1.02 ± 0.05 | 1.06 ± 0.06 | 1.06 ± 0.06 | 1.07 ± 0.06 |
| VRR_D_H_SAMECENTER | 6940.2 ± 172.8 | 7091.2 ± 71.2 | 7132.5 ± 144.0 | 8431.7 ± 129.4 | 8511.2 ± 184.7 | 8480.4 ± 163.4 | 0.98 ± 0.03 | 0.97 ± 0.03 | 0.82 ± 0.02 | 0.82 ± 0.03 | 0.82 ± 0.03 |
| VRR_F_G_SAMECENTER | 9091.4 ± 132.2 | 9246.1 ± 294.4 | 9439.9 ± 313.6 | 9861.3 ± 254.3 | 9846.5 ± 252.7 | 9886.2 ± 298.1 | 0.98 ± 0.03 | 0.96 ± 0.03 | 0.92 ± 0.03 | 0.92 ± 0.03 | 0.92 ± 0.03 |
| VRR_G_F_SAMECENTER | 8926.7 ± 145.6 | 9208.9 ± 110.8 | 9227.9 ± 131.9 | 9934.5 ± 130.4 | 9890.8 ± 148.0 | 9885.3 ± 135.4 | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.90 ± 0.02 | 0.90 ± 0.02 | 0.90 ± 0.02 |
| VRR_H_D_SAMECENTER | 6991.8 ± 206.7 | 7166.5 ± 145.4 | 7325.0 ± 162.9 | 7772.7 ± 179.8 | 7782.8 ± 174.6 | 7787.4 ± 162.6 | 0.98 ± 0.03 | 0.95 ± 0.04 | 0.90 ± 0.03 | 0.90 ± 0.03 | 0.90 ± 0.03 |
| VRR_I_P_SAMECENTER | 3987.7 ± 49.4 | 4041.4 ± 31.7 | 3983.0 ± 33.9 | 3729.4 ± 89.9 | 3768.9 ± 97.2 | 3757.0 ± 59.5 | 0.99 ± 0.01 | 1.00 ± 0.02 | 1.07 ± 0.03 | 1.06 ± 0.03 | 1.06 ± 0.02 |
| VRR_J_S_SAMECENTER | 1730.0 ± 126.8 | 1754.0 ± 80.6 | 1799.4 ± 145.0 | 1487.6 ± 75.2 | 1434.0 ± 62.4 | 1430.9 ± 60.3 | 0.99 ± 0.09 | 0.96 ± 0.10 | 1.16 ± 0.10 | 1.21 ± 0.10 | 1.21 ± 0.10 |
| VRR_P_I_SAMECENTER | 3920.5 ± 37.6 | 3945.5 ± 45.2 | 3947.2 ± 40.1 | 4090.6 ± 98.1 | 4099.1 ± 89.8 | 4079.7 ± 74.7 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.96 ± 0.02 | 0.96 ± 0.02 | 0.96 ± 0.02 |
| VRR_S_J_SAMECENTER | 1743.0 ± 160.4 | 1773.8 ± 90.8 | 1765.8 ± 97.8 | 1461.6 ± 81.5 | 1439.7 ± 65.8 | 1477.4 ± 145.0 | 0.98 ± 0.10 | 0.99 ± 0.11 | 1.19 ± 0.13 | 1.21 ± 0.12 | 1.18 ± 0.16 |
| VRR_D_I_SAMECENTER | 11810.6 ± 481.2 | 11899.8 ± 251.9 | 12099.3 ± 386.3 | 12379.3 ± 104.4 | 12332.4 ± 96.5 | 12305.2 ± 70.9 | 0.99 ± 0.05 | 0.98 ± 0.05 | 0.95 ± 0.04 | 0.96 ± 0.04 | 0.96 ± 0.04 |
| VRR_F_H_SAMECENTER | 15863.4 ± 416.3 | 15753.7 ± 240.5 | 15790.2 ± 202.4 | 18678.8 ± 107.3 | 18644.1 ± 120.3 | 18775.3 ± 379.6 | 1.01 ± 0.03 | 1.00 ± 0.03 | 0.85 ± 0.02 | 0.85 ± 0.02 | 0.84 ± 0.03 |
| VRR_G_G_SAMECENTER | 16558.5 ± 297.0 | 16730.9 ± 249.9 | 16632.4 ± 356.3 | 17804.8 ± 786.9 | 17719.8 ± 544.8 | 17537.3 ± 250.3 | 0.99 ± 0.02 | 1.00 ± 0.03 | 0.93 ± 0.04 | 0.93 ± 0.03 | 0.94 ± 0.02 |
| VRR_H_F_SAMECENTER | 15399.5 ± 233.7 | 15469.0 ± 207.9 | 15834.3 ± 552.6 | 15616.5 ± 209.3 | 15553.3 ± 207.5 | 15550.8 ± 179.5 | 1.00 ± 0.02 | 0.97 ± 0.04 | 0.99 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.02 |
| VRR_I_D_SAMECENTER | 11670.3 ± 125.5 | 12075.4 ± 251.8 | 11997.6 ± 225.1 | 11540.6 ± 593.4 | 11343.4 ± 241.8 | 11375.3 ± 226.4 | 0.97 ± 0.02 | 0.97 ± 0.02 | 1.01 ± 0.05 | 1.03 ± 0.02 | 1.03 ± 0.02 |
| VRR_J_P_SAMECENTER | 7033.6 ± 112.3 | 7080.4 ± 133.6 | 7168.7 ± 137.5 | 6439.0 ± 101.2 | 6594.1 ± 371.9 | 6597.0 ± 393.0 | 0.99 ± 0.02 | 0.98 ± 0.02 | 1.09 ± 0.02 | 1.07 ± 0.06 | 1.07 ± 0.07 |
| VRR_K_S_SAMECENTER | 3005.0 ± 19.5 | 3034.9 ± 54.0 | 2499.7 ± 80.7 | 2153.2 ± 55.4 | 2118.8 ± 41.1 | 2110.3 ± 34.3 | 0.99 ± 0.02 | 1.20 ± 0.04 | 1.40 ± 0.04 | 1.42 ± 0.03 | 1.42 ± 0.02 |
| VRR_P_J_SAMECENTER | 6773.7 ± 147.5 | 6758.0 ± 96.9 | 6786.9 ± 78.1 | 6502.2 ± 101.9 | 6468.0 ± 73.8 | 6470.5 ± 81.2 | 1.00 ± 0.03 | 1.00 ± 0.02 | 1.04 ± 0.03 | 1.05 ± 0.03 | 1.05 ± 0.03 |
| VRR_S_K_SAMECENTER | 2995.4 ± 91.8 | 3028.1 ± 112.1 | 2460.2 ± 82.2 | 2139.8 ± 36.9 | 2144.0 ± 36.0 | 2121.7 ± 46.2 | 0.99 ± 0.05 | 1.22 ± 0.06 | 1.40 ± 0.05 | 1.40 ± 0.05 | 1.41 ± 0.05 |

### Per kernel: double, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 2162.6 ± 77.4 | 2131.1 ± 135.5 | 1851.4 ± 186.0 | 1894.6 ± 186.6 | 1994.1 ± 59.3 | 1965.9 ± 60.3 | 1.01 ± 0.07 | 1.17 ± 0.12 | 1.14 ± 0.12 | 1.08 ± 0.05 | 1.10 ± 0.05 |
| HRR_D_P | 3462.6 ± 164.2 | 3430.3 ± 73.9 | 2980.0 ± 228.2 | 3256.2 ± 256.4 | 3113.6 ± 153.0 | 3005.9 ± 164.2 | 1.01 ± 0.05 | 1.16 ± 0.10 | 1.06 ± 0.10 | 1.11 ± 0.08 | 1.15 ± 0.08 |
| HRR_P_D | 3370.8 ± 171.2 | 3376.4 ± 96.3 | 3337.4 ± 221.1 | 3198.7 ± 428.8 | 3071.4 ± 109.8 | 2863.2 ± 106.9 | 1.00 ± 0.06 | 1.01 ± 0.08 | 1.05 ± 0.15 | 1.10 ± 0.07 | 1.18 ± 0.07 |
| HRR_D_D | 9750.5 ± 250.0 | 8318.9 ± 241.9 | 7156.2 ± 447.7 | 6248.6 ± 285.5 | 5660.6 ± 137.2 | 5650.1 ± 144.2 | 1.17 ± 0.05 | 1.36 ± 0.09 | 1.56 ± 0.08 | 1.72 ± 0.06 | 1.73 ± 0.06 |
| HRR_F_P | 6843.6 ± 113.8 | 5938.2 ± 150.7 | 5451.5 ± 168.0 | 5435.3 ± 225.4 | 4737.0 ± 234.2 | 4970.0 ± 141.6 | 1.15 ± 0.03 | 1.26 ± 0.04 | 1.26 ± 0.06 | 1.44 ± 0.08 | 1.38 ± 0.05 |
| HRR_P_F | 6534.8 ± 118.4 | 6505.8 ± 309.1 | 5772.4 ± 132.9 | 6013.2 ± 168.6 | 4620.8 ± 150.9 | 5096.4 ± 161.9 | 1.00 ± 0.05 | 1.13 ± 0.03 | 1.09 ± 0.04 | 1.41 ± 0.05 | 1.28 ± 0.05 |
| HRR_D_F | 19318.0 ± 1547.1 | 19907.5 ± 1442.9 | 16188.5 ± 1085.1 | 13233.4 ± 1484.1 | 8797.4 ± 166.4 | 9033.1 ± 277.9 | 0.97 ± 0.10 | 1.19 ± 0.12 | 1.46 ± 0.20 | 2.20 ± 0.18 | 2.14 ± 0.18 |
| HRR_F_D | 21287.6 ± 1314.3 | 20849.9 ± 776.0 | 18117.9 ± 593.0 | 13776.5 ± 499.1 | 8838.0 ± 212.9 | 8920.5 ± 319.5 | 1.02 ± 0.07 | 1.17 ± 0.08 | 1.55 ± 0.11 | 2.41 ± 0.16 | 2.39 ± 0.17 |
| HRR_G_P | 14342.4 ± 280.4 | 14094.2 ± 766.6 | 11304.3 ± 380.0 | 9869.6 ± 500.3 | 7785.7 ± 230.2 | 8038.4 ± 532.5 | 1.02 ± 0.06 | 1.27 ± 0.05 | 1.45 ± 0.08 | 1.84 ± 0.07 | 1.78 ± 0.12 |
| HRR_P_G | 14830.1 ± 519.4 | 14892.0 ± 240.1 | 12443.5 ± 693.4 | 10376.6 ± 582.3 | 7935.4 ± 254.1 | 8105.5 ± 217.8 | 1.00 ± 0.04 | 1.19 ± 0.08 | 1.43 ± 0.09 | 1.87 ± 0.09 | 1.83 ± 0.08 |
| HRR_D_G | 32864.7 ± 629.5 | 34173.5 ± 258.8 | 30205.6 ± 688.0 | 26429.2 ± 797.0 | 15264.9 ± 310.0 | 15406.5 ± 452.0 | 0.96 ± 0.02 | 1.09 ± 0.03 | 1.24 ± 0.04 | 2.15 ± 0.06 | 2.13 ± 0.07 |
| HRR_F_F | 37787.6 ± 1030.0 | 38843.1 ± 417.0 | 34589.9 ± 1084.3 | 27972.6 ± 707.7 | 19340.7 ± 2536.4 | 17628.8 ± 236.9 | 0.97 ± 0.03 | 1.09 ± 0.05 | 1.35 ± 0.05 | 1.95 ± 0.26 | 2.14 ± 0.07 |
| HRR_G_D | 34114.0 ± 517.3 | 34855.2 ± 1091.3 | 28830.8 ± 341.7 | 26391.7 ± 1342.3 | 15141.8 ± 405.6 | 16329.8 ± 1641.4 | 0.98 ± 0.03 | 1.18 ± 0.02 | 1.29 ± 0.07 | 2.25 ± 0.07 | 2.09 ± 0.21 |
| HRR_H_P | 30570.7 ± 520.5 | 29569.0 ± 1763.2 | 24278.3 ± 343.0 | 21906.4 ± 1144.7 | 12942.1 ± 288.4 | 12775.9 ± 180.8 | 1.03 ± 0.06 | 1.26 ± 0.03 | 1.40 ± 0.08 | 2.36 ± 0.07 | 2.39 ± 0.05 |
| HRR_P_H | 31856.6 ± 1659.0 | 29380.0 ± 2331.6 | 24020.1 ± 502.7 | 20794.7 ± 1004.8 | 13669.5 ± 606.7 | 13443.5 ± 341.2 | 1.08 ± 0.10 | 1.33 ± 0.07 | 1.53 ± 0.11 | 2.33 ± 0.16 | 2.37 ± 0.14 |
| HRR_D_H | 52800.1 ± 757.6 | 54911.5 ± 1078.7 | 47041.3 ± 929.9 | 43292.3 ± 1031.6 | 27422.1 ± 1688.3 | 28393.4 ± 2385.3 | 0.96 ± 0.02 | 1.12 ± 0.03 | 1.22 ± 0.03 | 1.93 ± 0.12 | 1.86 ± 0.16 |
| HRR_F_G | 64477.7 ± 733.2 | 63859.9 ± 1894.3 | 56079.5 ± 1374.7 | 48047.8 ± 2011.3 | 31198.8 ± 3269.5 | 29413.2 ± 1809.9 | 1.01 ± 0.03 | 1.15 ± 0.03 | 1.34 ± 0.06 | 2.07 ± 0.22 | 2.19 ± 0.14 |
| HRR_G_F | 65832.2 ± 1490.2 | 63777.5 ± 914.8 | 55520.3 ± 1550.6 | 47981.0 ± 1212.4 | 28817.6 ± 1333.2 | 28194.3 ± 843.9 | 1.03 ± 0.03 | 1.19 ± 0.04 | 1.37 ± 0.05 | 2.28 ± 0.12 | 2.33 ± 0.09 |
| HRR_H_D | 49566.7 ± 929.5 | 54075.1 ± 728.9 | 46988.2 ± 756.8 | 42609.2 ± 704.6 | 26660.3 ± 853.5 | 27286.4 ± 2052.3 | 0.92 ± 0.02 | 1.05 ± 0.03 | 1.16 ± 0.03 | 1.86 ± 0.07 | 1.82 ± 0.14 |
| HRR_I_P | 42622.8 ± 1444.0 | 47397.3 ± 721.5 | 35056.5 ± 1486.0 | 33898.6 ± 6233.1 | 21038.3 ± 182.6 | 20877.6 ± 293.7 | 0.90 ± 0.03 | 1.22 ± 0.07 | 1.26 ± 0.24 | 2.03 ± 0.07 | 2.04 ± 0.07 |
| HRR_P_I | 44133.9 ± 953.5 | 47174.6 ± 926.9 | 36871.4 ± 1518.3 | 32889.8 ± 1010.6 | 20603.8 ± 366.8 | 20505.6 ± 511.0 | 0.94 ± 0.03 | 1.20 ± 0.06 | 1.34 ± 0.05 | 2.14 ± 0.06 | 2.15 ± 0.07 |
| HRR_D_I | 86499.9 ± 614.8 | 84451.9 ± 404.4 | 67164.2 ± 604.3 | 57510.8 ± 840.4 | 39276.2 ± 2406.4 | 39720.5 ± 2603.5 | 1.02 ± 0.01 | 1.29 ± 0.01 | 1.50 ± 0.02 | 2.20 ± 0.14 | 2.18 ± 0.14 |
| HRR_F_H | 97761.8 ± 914.0 | 96937.1 ± 911.0 | 80307.0 ± 1019.8 | 68789.7 ± 641.7 | 38601.1 ± 2589.3 | 39484.7 ± 4807.5 | 1.01 ± 0.01 | 1.22 ± 0.02 | 1.42 ± 0.02 | 2.53 ± 0.17 | 2.48 ± 0.30 |
| HRR_G_G | 107312.9 ± 1409.8 | 108858.2 ± 1942.7 | 92874.0 ± 2073.3 | 72042.1 ± 569.8 | 41603.1 ± 1484.2 | 41820.1 ± 1231.4 | 0.99 ± 0.02 | 1.16 ± 0.03 | 1.49 ± 0.02 | 2.58 ± 0.10 | 2.57 ± 0.08 |
| HRR_H_F | 99060.0 ± 704.8 | 98255.8 ± 2224.3 | 82937.5 ± 1733.8 | 68449.6 ± 400.2 | 40694.0 ± 2401.5 | 40444.8 ± 2346.3 | 1.01 ± 0.02 | 1.19 ± 0.03 | 1.45 ± 0.01 | 2.43 ± 0.14 | 2.45 ± 0.14 |
| HRR_I_D | 85766.2 ± 847.6 | 82256.7 ± 517.6 | 66248.6 ± 621.6 | 56847.4 ± 636.8 | 42375.9 ± 3058.0 | 40370.2 ± 1149.2 | 1.04 ± 0.01 | 1.29 ± 0.02 | 1.51 ± 0.02 | 2.02 ± 0.15 | 2.12 ± 0.06 |
| HRR_J_P | 67701.4 ± 848.1 | 69667.2 ± 631.9 | 50725.2 ± 751.8 | 46063.3 ± 340.2 | 33862.7 ± 1890.0 | 34493.0 ± 3470.8 | 0.97 ± 0.02 | 1.33 ± 0.03 | 1.47 ± 0.02 | 2.00 ± 0.11 | 1.96 ± 0.20 |
| HRR_P_J | 68332.4 ± 974.2 | 70378.5 ± 219.9 | 51293.5 ± 781.9 | 45496.3 ± 940.7 | 33426.2 ± 2132.9 | 31498.4 ± 878.9 | 0.97 ± 0.01 | 1.33 ± 0.03 | 1.50 ± 0.04 | 2.04 ± 0.13 | 2.17 ± 0.07 |
| HRR_P_P_SAMECENTER | 1797.7 ± 134.6 | 1843.7 ± 124.9 | 1737.7 ± 152.5 | 1703.2 ± 74.1 | 1730.9 ± 96.1 | 1693.0 ± 100.6 | 0.98 ± 0.10 | 1.03 ± 0.12 | 1.06 ± 0.09 | 1.04 ± 0.10 | 1.06 ± 0.10 |
| HRR_D_P_SAMECENTER | 2769.2 ± 176.6 | 2815.3 ± 165.0 | 2801.1 ± 128.9 | 2806.6 ± 120.4 | 2500.3 ± 155.1 | 2355.2 ± 73.2 | 0.98 ± 0.09 | 0.99 ± 0.08 | 0.99 ± 0.08 | 1.11 ± 0.10 | 1.18 ± 0.08 |
| HRR_P_D_SAMECENTER | 2720.0 ± 93.8 | 2705.4 ± 114.6 | 2755.5 ± 98.5 | 2727.3 ± 93.7 | 2499.7 ± 159.7 | 2472.1 ± 169.2 | 1.01 ± 0.05 | 0.99 ± 0.05 | 1.00 ± 0.05 | 1.09 ± 0.08 | 1.10 ± 0.08 |
| HRR_D_D_SAMECENTER | 3482.9 ± 35.4 | 3622.9 ± 82.9 | 3505.1 ± 65.5 | 3535.4 ± 51.4 | 3055.0 ± 93.3 | 3080.1 ± 49.1 | 0.96 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.02 | 1.14 ± 0.04 | 1.13 ± 0.02 |
| HRR_F_P_SAMECENTER | 3517.1 ± 135.1 | 3619.7 ± 116.2 | 3540.7 ± 150.4 | 3569.7 ± 164.8 | 2878.8 ± 132.8 | 2827.1 ± 145.5 | 0.97 ± 0.05 | 0.99 ± 0.06 | 0.99 ± 0.06 | 1.22 ± 0.07 | 1.24 ± 0.08 |
| HRR_P_F_SAMECENTER | 3509.6 ± 136.9 | 3562.4 ± 193.4 | 3620.3 ± 235.8 | 3514.1 ± 224.7 | 2827.3 ± 105.5 | 2704.8 ± 64.2 | 0.99 ± 0.07 | 0.97 ± 0.07 | 1.00 ± 0.07 | 1.24 ± 0.07 | 1.30 ± 0.06 |
| HRR_D_F_SAMECENTER | 5406.2 ± 226.6 | 5398.0 ± 185.3 | 5476.2 ± 224.4 | 5509.7 ± 236.1 | 4983.4 ± 128.1 | 4932.9 ± 176.3 | 1.00 ± 0.05 | 0.99 ± 0.06 | 0.98 ± 0.06 | 1.08 ± 0.05 | 1.10 ± 0.06 |
| HRR_F_D_SAMECENTER | 5486.1 ± 401.6 | 5453.0 ± 303.7 | 5501.0 ± 269.3 | 5503.8 ± 259.8 | 4965.8 ± 117.2 | 4873.5 ± 75.2 | 1.01 ± 0.09 | 1.00 ± 0.09 | 1.00 ± 0.09 | 1.10 ± 0.08 | 1.13 ± 0.08 |
| HRR_G_P_SAMECENTER | 5057.0 ± 174.1 | 5139.4 ± 205.9 | 5207.1 ± 182.5 | 5125.2 ± 264.7 | 4407.3 ± 101.5 | 4307.6 ± 126.4 | 0.98 ± 0.05 | 0.97 ± 0.05 | 0.99 ± 0.06 | 1.15 ± 0.05 | 1.17 ± 0.05 |
| HRR_P_G_SAMECENTER | 5015.4 ± 162.3 | 5084.2 ± 186.5 | 5113.8 ± 150.3 | 5094.8 ± 153.9 | 4486.5 ± 177.7 | 4334.8 ± 132.7 | 0.99 ± 0.05 | 0.98 ± 0.04 | 0.98 ± 0.04 | 1.12 ± 0.06 | 1.16 ± 0.05 |
| HRR_D_G_SAMECENTER | 9437.8 ± 529.0 | 9186.7 ± 311.1 | 9036.0 ± 151.0 | 8115.1 ± 313.2 | 7522.2 ± 226.9 | 7611.7 ± 185.8 | 1.03 ± 0.07 | 1.04 ± 0.06 | 1.16 ± 0.08 | 1.25 ± 0.08 | 1.24 ± 0.08 |
| HRR_F_F_SAMECENTER | 9669.4 ± 360.5 | 8667.6 ± 208.3 | 10267.0 ± 305.0 | 8744.7 ± 438.2 | 7957.6 ± 312.4 | 8090.6 ± 196.5 | 1.12 ± 0.05 | 0.94 ± 0.04 | 1.11 ± 0.07 | 1.22 ± 0.07 | 1.20 ± 0.05 |
| HRR_G_D_SAMECENTER | 9405.6 ± 297.7 | 9119.5 ± 439.0 | 9920.4 ± 230.5 | 8147.7 ± 310.3 | 7649.1 ± 227.2 | 7734.3 ± 295.3 | 1.03 ± 0.06 | 0.95 ± 0.04 | 1.15 ± 0.06 | 1.23 ± 0.05 | 1.22 ± 0.06 |
| HRR_H_P_SAMECENTER | 8523.1 ± 113.7 | 7833.2 ± 68.4 | 8726.5 ± 201.6 | 6903.2 ± 277.9 | 6651.7 ± 565.8 | 6528.3 ± 379.5 | 1.09 ± 0.02 | 0.98 ± 0.03 | 1.23 ± 0.05 | 1.28 ± 0.11 | 1.31 ± 0.08 |
| HRR_P_H_SAMECENTER | 8189.2 ± 465.3 | 8165.4 ± 289.8 | 8687.8 ± 550.0 | 7018.1 ± 185.4 | 6818.9 ± 341.7 | 6693.8 ± 328.0 | 1.00 ± 0.07 | 0.94 ± 0.08 | 1.17 ± 0.07 | 1.20 ± 0.09 | 1.22 ± 0.09 |
| HRR_D_H_SAMECENTER | 15363.1 ± 1233.0 | 15846.9 ± 422.0 | 14750.0 ± 825.5 | 14265.6 ± 358.5 | 12157.1 ± 311.6 | 12688.0 ± 776.0 | 0.97 ± 0.08 | 1.04 ± 0.10 | 1.08 ± 0.09 | 1.26 ± 0.11 | 1.21 ± 0.12 |
| HRR_F_G_SAMECENTER | 17491.3 ± 433.7 | 16053.7 ± 1249.3 | 15933.5 ± 1532.9 | 15590.5 ± 830.9 | 13216.2 ± 259.7 | 13311.1 ± 433.3 | 1.09 ± 0.09 | 1.10 ± 0.11 | 1.12 ± 0.07 | 1.32 ± 0.04 | 1.31 ± 0.05 |
| HRR_G_F_SAMECENTER | 17461.2 ± 284.6 | 15548.4 ± 1392.5 | 16694.0 ± 483.1 | 16606.9 ± 359.8 | 13060.1 ± 304.2 | 12928.6 ± 76.8 | 1.12 ± 0.10 | 1.05 ± 0.03 | 1.05 ± 0.03 | 1.34 ± 0.04 | 1.35 ± 0.02 |
| HRR_H_D_SAMECENTER | 15672.8 ± 1270.9 | 15035.9 ± 1469.2 | 14350.8 ± 505.1 | 14558.6 ± 344.8 | 12374.2 ± 500.6 | 12072.3 ± 332.2 | 1.04 ± 0.13 | 1.09 ± 0.10 | 1.08 ± 0.09 | 1.27 ± 0.11 | 1.30 ± 0.11 |
| HRR_I_P_SAMECENTER | 13702.6 ± 1143.0 | 13310.5 ± 691.7 | 14690.7 ± 1115.1 | 12994.6 ± 1203.2 | 10419.0 ± 230.2 | 10665.5 ± 778.2 | 1.03 ± 0.10 | 0.93 ± 0.11 | 1.05 ± 0.13 | 1.32 ± 0.11 | 1.28 ± 0.14 |
| HRR_P_I_SAMECENTER | 13278.6 ± 1173.4 | 12861.2 ± 450.5 | 13106.4 ± 385.4 | 13421.1 ± 740.5 | 10403.2 ± 423.8 | 10326.7 ± 221.4 | 1.03 ± 0.10 | 1.01 ± 0.09 | 0.99 ± 0.10 | 1.28 ± 0.12 | 1.29 ± 0.12 |
| HRR_D_I_SAMECENTER | 25865.5 ± 672.1 | 29873.8 ± 692.2 | 24737.1 ± 1259.4 | 25081.5 ± 982.7 | 17829.6 ± 415.0 | 17949.5 ± 551.3 | 0.87 ± 0.03 | 1.05 ± 0.06 | 1.03 ± 0.05 | 1.45 ± 0.05 | 1.44 ± 0.06 |
| HRR_F_H_SAMECENTER | 27528.5 ± 698.7 | 34032.6 ± 1133.2 | 25202.9 ± 1186.1 | 26878.5 ± 721.9 | 19600.8 ± 495.4 | 20058.8 ± 778.4 | 0.81 ± 0.03 | 1.09 ± 0.06 | 1.02 ± 0.04 | 1.40 ± 0.05 | 1.37 ± 0.06 |
| HRR_G_G_SAMECENTER | 28050.4 ± 1272.4 | 33138.9 ± 1233.0 | 30353.5 ± 1579.4 | 26692.2 ± 651.5 | 20517.3 ± 594.9 | 20654.3 ± 971.0 | 0.85 ± 0.05 | 0.92 ± 0.06 | 1.05 ± 0.05 | 1.37 ± 0.07 | 1.36 ± 0.09 |
| HRR_H_F_SAMECENTER | 27628.2 ± 458.1 | 33550.5 ± 734.9 | 25072.1 ± 1398.9 | 26146.2 ± 1297.0 | 19857.4 ± 555.0 | 20043.6 ± 806.9 | 0.82 ± 0.02 | 1.10 ± 0.06 | 1.06 ± 0.06 | 1.39 ± 0.05 | 1.38 ± 0.06 |
| HRR_I_D_SAMECENTER | 26071.0 ± 384.8 | 31615.0 ± 585.3 | 25266.3 ± 1769.4 | 24041.5 ± 703.3 | 18118.0 ± 659.3 | 18360.3 ± 646.1 | 0.82 ± 0.02 | 1.03 ± 0.07 | 1.08 ± 0.04 | 1.44 ± 0.06 | 1.42 ± 0.05 |
| HRR_J_P_SAMECENTER | 24788.1 ± 498.1 | 28555.9 ± 679.7 | 22478.9 ± 836.5 | 22212.0 ± 1633.9 | 15400.7 ± 338.9 | 15213.3 ± 462.1 | 0.87 ± 0.03 | 1.10 ± 0.05 | 1.12 ± 0.09 | 1.61 ± 0.05 | 1.63 ± 0.06 |
| HRR_P_J_SAMECENTER | 23282.3 ± 246.8 | 27941.2 ± 838.4 | 22758.9 ± 816.9 | 21820.7 ± 988.5 | 15481.0 ± 355.1 | 15535.9 ± 288.4 | 0.83 ± 0.03 | 1.02 ± 0.04 | 1.07 ± 0.05 | 1.50 ± 0.04 | 1.50 ± 0.03 |
| VRR_P_S | 1009.8 ± 16.2 | 1080.5 ± 57.5 | 1057.2 ± 40.1 | 1066.8 ± 66.5 | 1003.9 ± 19.1 | 1028.9 ± 16.2 | 0.93 ± 0.05 | 0.96 ± 0.04 | 0.95 ± 0.06 | 1.01 ± 0.03 | 0.98 ± 0.02 |
| VRR_S_P | 1034.6 ± 30.4 | 1059.1 ± 30.7 | 1037.1 ± 14.5 | 1073.4 ± 66.9 | 1026.4 ± 60.4 | 1059.4 ± 38.5 | 0.98 ± 0.04 | 1.00 ± 0.03 | 0.96 ± 0.07 | 1.01 ± 0.07 | 0.98 ± 0.05 |
| VRR_D_S | 1688.2 ± 155.4 | 1729.7 ± 215.9 | 1830.5 ± 250.3 | 1917.6 ± 226.0 | 1606.5 ± 114.1 | 1761.4 ± 80.3 | 0.98 ± 0.15 | 0.92 ± 0.15 | 0.88 ± 0.13 | 1.05 ± 0.12 | 0.96 ± 0.10 |
| VRR_P_P | 2218.2 ± 131.6 | 1684.0 ± 181.8 | 2004.9 ± 44.8 | 2055.1 ± 99.7 | 1745.5 ± 133.3 | 2269.8 ± 150.9 | 1.32 ± 0.16 | 1.11 ± 0.07 | 1.08 ± 0.08 | 1.27 ± 0.12 | 0.98 ± 0.09 |
| VRR_S_D | 1596.8 ± 171.6 | 1511.8 ± 90.7 | 1447.3 ± 17.8 | 1506.4 ± 106.2 | 1584.3 ± 90.9 | 1529.9 ± 127.5 | 1.06 ± 0.13 | 1.10 ± 0.12 | 1.06 ± 0.14 | 1.01 ± 0.12 | 1.04 ± 0.14 |
| VRR_D_P | 3943.4 ± 302.6 | 3234.9 ± 387.8 | 3142.1 ± 410.6 | 3146.7 ± 341.5 | 3107.2 ± 129.0 | 3017.5 ± 127.9 | 1.22 ± 0.17 | 1.26 ± 0.19 | 1.25 ± 0.17 | 1.27 ± 0.11 | 1.31 ± 0.11 |
| VRR_F_S | 2872.7 ± 600.0 | 2419.6 ± 226.3 | 2124.1 ± 47.2 | 2384.6 ± 254.7 | 2286.9 ± 181.0 | 2566.8 ± 295.2 | 1.19 ± 0.27 | 1.35 ± 0.28 | 1.20 ± 0.28 | 1.26 ± 0.28 | 1.12 ± 0.27 |
| VRR_P_D | 3480.8 ± 98.7 | 3030.9 ± 198.6 | 3085.8 ± 400.2 | 3082.1 ± 433.1 | 3088.7 ± 177.3 | 3295.0 ± 265.7 | 1.15 ± 0.08 | 1.13 ± 0.15 | 1.13 ± 0.16 | 1.13 ± 0.07 | 1.06 ± 0.09 |
| VRR_S_F | 2606.3 ± 365.1 | 2548.8 ± 307.3 | 2336.6 ± 285.1 | 2325.0 ± 280.7 | 2092.0 ± 169.0 | 2364.2 ± 285.9 | 1.02 ± 0.19 | 1.12 ± 0.21 | 1.12 ± 0.21 | 1.25 ± 0.20 | 1.10 ± 0.20 |
| VRR_D_D | 15003.2 ± 857.6 | 11681.3 ± 485.8 | 9610.9 ± 112.5 | 8119.7 ± 594.8 | 6303.2 ± 125.4 | 6263.5 ± 108.4 | 1.28 ± 0.09 | 1.56 ± 0.09 | 1.85 ± 0.17 | 2.38 ± 0.14 | 2.40 ± 0.14 |
| VRR_F_P | 12651.1 ± 852.4 | 6931.2 ± 106.1 | 5946.7 ± 343.8 | 4990.2 ± 236.6 | 5119.3 ± 105.1 | 5107.5 ± 176.4 | 1.83 ± 0.13 | 2.13 ± 0.19 | 2.54 ± 0.21 | 2.47 ± 0.17 | 2.48 ± 0.19 |
| VRR_G_S | 4471.2 ± 451.2 | 4284.5 ± 278.4 | 3632.7 ± 396.2 | 3714.9 ± 487.4 | 3461.5 ± 91.5 | 4301.4 ± 374.0 | 1.04 ± 0.13 | 1.23 ± 0.18 | 1.20 ± 0.20 | 1.29 ± 0.13 | 1.04 ± 0.14 |
| VRR_P_F | 11122.2 ± 371.2 | 7154.9 ± 201.4 | 6613.7 ± 214.7 | 5762.8 ± 460.1 | 5406.7 ± 117.5 | 5408.4 ± 158.8 | 1.55 ± 0.07 | 1.68 ± 0.08 | 1.93 ± 0.17 | 2.06 ± 0.08 | 2.06 ± 0.09 |
| VRR_S_G | 4361.8 ± 233.9 | 5167.8 ± 685.4 | 3529.5 ± 327.2 | 3617.2 ± 590.8 | 3314.5 ± 74.7 | 3681.9 ± 324.8 | 0.84 ± 0.12 | 1.24 ± 0.13 | 1.21 ± 0.21 | 1.32 ± 0.08 | 1.18 ± 0.12 |
| VRR_D_F | 37705.2 ± 1988.5 | 24802.7 ± 575.3 | 24507.7 ± 439.6 | 21877.4 ± 1109.8 | 14031.9 ± 276.3 | 13909.6 ± 268.1 | 1.52 ± 0.09 | 1.54 ± 0.09 | 1.72 ± 0.13 | 2.69 ± 0.15 | 2.71 ± 0.15 |
| VRR_F_D | 39267.8 ± 730.9 | 27743.0 ± 1069.0 | 21764.7 ± 864.1 | 19796.1 ± 865.4 | 12562.9 ± 277.2 | 12948.4 ± 569.7 | 1.42 ± 0.06 | 1.80 ± 0.08 | 1.98 ± 0.09 | 3.13 ± 0.09 | 3.03 ± 0.14 |
| VRR_G_P | 30401.1 ± 1519.6 | 15879.4 ± 714.3 | 14366.3 ± 1417.3 | 12470.5 ± 510.1 | 9473.4 ± 321.1 | 9454.0 ± 231.7 | 1.91 ± 0.13 | 2.12 ± 0.23 | 2.44 ± 0.16 | 3.21 ± 0.19 | 3.22 ± 0.18 |
| VRR_H_S | 8916.6 ± 454.7 | 8902.3 ± 427.4 | 6366.3 ± 272.3 | 6482.8 ± 225.0 | 6466.5 ± 174.0 | 6576.4 ± 196.5 | 1.00 ± 0.07 | 1.40 ± 0.09 | 1.38 ± 0.08 | 1.38 ± 0.08 | 1.36 ± 0.08 |
| VRR_P_G | 27369.6 ± 1815.8 | 19324.3 ± 950.8 | 17046.4 ± 753.5 | 13244.8 ± 414.3 | 9996.9 ± 78.4 | 9972.2 ± 119.3 | 1.42 ± 0.12 | 1.61 ± 0.13 | 2.07 ± 0.15 | 2.74 ± 0.18 | 2.74 ± 0.19 |
| VRR_S_H | 9298.1 ± 408.2 | 9320.3 ± 435.7 | 6931.5 ± 262.4 | 6902.7 ± 294.0 | 6824.7 ± 426.1 | 6908.0 ± 605.8 | 1.00 ± 0.06 | 1.34 ± 0.08 | 1.35 ± 0.08 | 1.36 ± 0.10 | 1.35 ± 0.13 |
| VRR_D_G | 67454.6 ± 723.3 | 47588.9 ± 1348.4 | 42821.2 ± 226.8 | 41640.0 ± 673.7 | 33251.6 ± 2240.0 | 34008.8 ± 1742.8 | 1.42 ± 0.04 | 1.58 ± 0.02 | 1.62 ± 0.03 | 2.03 ± 0.14 | 1.98 ± 0.10 |
| VRR_F_F | 94821.1 ± 10475.9 | 61762.8 ± 1667.0 | 44197.9 ± 253.2 | 39063.0 ± 321.5 | 35638.0 ± 15217.8 | 30625.6 ± 1751.8 | 1.54 ± 0.17 | 2.15 ± 0.24 | 2.43 ± 0.27 | 2.66 ± 1.17 | 3.10 ± 0.39 |
| VRR_G_D | 81889.1 ± 11260.7 | 46310.9 ± 1958.2 | 38845.9 ± 406.7 | 33218.2 ± 620.0 | 25251.3 ± 1404.7 | 25340.2 ± 2291.6 | 1.77 ± 0.25 | 2.11 ± 0.29 | 2.47 ± 0.34 | 3.24 ± 0.48 | 3.23 ± 0.53 |
| VRR_H_P | 50977.2 ± 2029.6 | 31533.1 ± 549.1 | 25570.1 ± 655.9 | 23587.6 ± 952.2 | 14984.3 ± 585.2 | 15191.5 ± 360.1 | 1.62 ± 0.07 | 1.99 ± 0.09 | 2.16 ± 0.12 | 3.40 ± 0.19 | 3.36 ± 0.16 |
| VRR_I_S | 18793.1 ± 1031.3 | 17241.3 ± 572.1 | 12065.8 ± 422.3 | 10152.3 ± 284.6 | 9966.0 ± 301.5 | 9734.1 ± 230.7 | 1.09 ± 0.07 | 1.56 ± 0.10 | 1.85 ± 0.11 | 1.89 ± 0.12 | 1.93 ± 0.12 |
| VRR_P_H | 42864.1 ± 1217.3 | 32570.8 ± 684.9 | 26456.4 ± 959.8 | 26951.6 ± 904.3 | 17288.7 ± 825.3 | 16967.7 ± 406.5 | 1.32 ± 0.05 | 1.62 ± 0.07 | 1.59 ± 0.07 | 2.48 ± 0.14 | 2.53 ± 0.09 |
| VRR_S_I | 18024.0 ± 418.7 | 17411.4 ± 1604.1 | 11041.1 ± 625.2 | 10092.9 ± 132.8 | 9887.2 ± 139.6 | 10198.2 ± 443.0 | 1.04 ± 0.10 | 1.63 ± 0.10 | 1.79 ± 0.05 | 1.82 ± 0.05 | 1.77 ± 0.09 |
| VRR_D_H | 146621.7 ± 1003.7 | 69891.9 ± 524.9 | 68506.3 ± 630.1 | 62048.3 ± 901.5 | 61613.8 ± 1870.9 | 61954.7 ± 2068.2 | 2.10 ± 0.02 | 2.14 ± 0.02 | 2.36 ± 0.04 | 2.38 ± 0.07 | 2.37 ± 0.08 |
| VRR_F_G | 200242.3 ± 1868.5 | 118816.4 ± 1002.4 | 75571.2 ± 1031.8 | 63540.5 ± 782.5 | 44299.7 ± 3793.4 | 43331.0 ± 1922.4 | 1.69 ± 0.02 | 2.65 ± 0.04 | 3.15 ± 0.05 | 4.52 ± 0.39 | 4.62 ± 0.21 |
| VRR_G_F | 248013.1 ± 3629.8 | 118146.2 ± 1193.6 | 71930.6 ± 1415.2 | 54099.5 ± 712.1 | 37432.5 ± 1936.7 | 36199.2 ± 759.6 | 2.10 ± 0.04 | 3.45 ± 0.08 | 4.58 ± 0.09 | 6.63 ± 0.36 | 6.85 ± 0.18 |
| VRR_H_D | 216034.5 ± 1948.1 | 70796.0 ± 418.0 | 57350.1 ± 1012.2 | 45747.0 ± 1303.8 | 38554.8 ± 2045.6 | 37086.5 ± 1494.6 | 3.05 ± 0.03 | 3.77 ± 0.07 | 4.72 ± 0.14 | 5.60 ± 0.30 | 5.83 ± 0.24 |
| VRR_I_P | 126304.6 ± 982.3 | 53115.2 ± 1046.3 | 40802.8 ± 412.5 | 33046.1 ± 1346.4 | 26064.9 ± 2327.5 | 25728.2 ± 1127.0 | 2.38 ± 0.05 | 3.10 ± 0.04 | 3.82 ± 0.16 | 4.85 ± 0.43 | 4.91 ± 0.22 |
| VRR_J_S | 31595.1 ± 789.5 | 33078.9 ± 1434.2 | 18922.8 ± 588.7 | 16386.4 ± 487.0 | 15663.8 ± 473.2 | 16599.0 ± 2698.4 | 0.96 ± 0.05 | 1.67 ± 0.07 | 1.93 ± 0.07 | 2.02 ± 0.08 | 1.90 ± 0.31 |
| VRR_P_I | 72631.7 ± 1770.6 | 52360.1 ± 607.3 | 42036.6 ± 1780.1 | 39287.3 ± 1266.0 | 31799.1 ± 2171.9 | 32982.7 ± 2482.1 | 1.39 ± 0.04 | 1.73 ± 0.08 | 1.85 ± 0.07 | 2.28 ± 0.17 | 2.20 ± 0.17 |
| VRR_S_J | 31848.3 ± 1435.9 | 32746.2 ± 222.1 | 19644.6 ± 932.1 | 16726.8 ± 727.1 | 15563.9 ± 521.0 | 15808.5 ± 249.2 | 0.97 ± 0.04 | 1.62 ± 0.11 | 1.90 ± 0.12 | 2.05 ± 0.11 | 2.01 ± 0.10 |
| VRR_D_I | 248909.6 ± 376.6 | 104869.9 ± 2441.8 | 97491.1 ± 1058.8 | 86798.8 ± 566.1 | 84078.1 ± 16832.4 | 74588.6 ± 11128.0 | 2.37 ± 0.06 | 2.55 ± 0.03 | 2.87 ± 0.02 | 2.96 ± 0.59 | 3.34 ± 0.50 |
| VRR_F_H | 390212.2 ± 821.3 | 179202.1 ± 665.1 | 140719.7 ± 5870.9 | 116933.1 ± 1284.1 | 94927.0 ± 16790.2 | 92049.3 ± 12266.5 | 2.18 ± 0.01 | 2.77 ± 0.12 | 3.34 ± 0.04 | 4.11 ± 0.73 | 4.24 ± 0.56 |
| VRR_G_G | 439873.3 ± 499.4 | 287999.5 ± 22627.5 | 135193.9 ± 3279.1 | 98398.9 ± 862.2 | 71617.4 ± 2666.8 | 74362.0 ± 3377.0 | 1.53 ± 0.12 | 3.25 ± 0.08 | 4.47 ± 0.04 | 6.14 ± 0.23 | 5.92 ± 0.27 |
| VRR_H_F | 445140.4 ± 1177.8 | 226015.9 ± 101801.6 | 116927.8 ± 4829.9 | 78292.4 ± 1311.9 | 55774.2 ± 1443.3 | 58435.3 ± 2159.3 | 1.97 ± 0.89 | 3.81 ± 0.16 | 5.69 ± 0.10 | 7.98 ± 0.21 | 7.62 ± 0.28 |
| VRR_I_D | 390500.8 ± 1489.4 | 107925.3 ± 2181.0 | 86197.4 ± 1653.5 | 59706.6 ± 578.3 | 48005.5 ± 6653.5 | 45444.8 ± 3168.0 | 3.62 ± 0.07 | 4.53 ± 0.09 | 6.54 ± 0.07 | 8.13 ± 1.13 | 8.59 ± 0.60 |
| VRR_J_P | 209361.2 ± 632.5 | 78306.2 ± 749.7 | 58143.1 ± 389.4 | 44770.8 ± 622.4 | 38998.8 ± 1001.2 | 37672.5 ± 1088.4 | 2.67 ± 0.03 | 3.60 ± 0.03 | 4.68 ± 0.07 | 5.37 ± 0.14 | 5.56 ± 0.16 |
| VRR_K_S | 48657.4 ± 1948.4 | 54266.8 ± 964.0 | 31618.4 ± 1882.2 | 28180.0 ± 842.3 | 22829.9 ± 291.4 | 23040.6 ± 425.0 | 0.90 ± 0.04 | 1.54 ± 0.11 | 1.73 ± 0.09 | 2.13 ± 0.09 | 2.11 ± 0.09 |
| VRR_P_J | 144868.3 ± 702.4 | 77300.4 ± 661.1 | 57846.9 ± 724.2 | 51215.7 ± 1066.3 | 43986.4 ± 2474.4 | 43989.9 ± 3166.4 | 1.87 ± 0.02 | 2.50 ± 0.03 | 2.83 ± 0.06 | 3.29 ± 0.19 | 3.29 ± 0.24 |
| VRR_S_K | 49740.5 ± 2536.1 | 56125.1 ± 976.4 | 32025.6 ± 1749.7 | 28364.3 ± 1364.5 | 23184.1 ± 458.6 | 23075.0 ± 592.7 | 0.89 ± 0.05 | 1.55 ± 0.12 | 1.75 ± 0.12 | 2.15 ± 0.12 | 2.16 ± 0.12 |
| VRR_P_S_SAMECENTER | 940.1 ± 101.1 | 956.5 ± 100.5 | 959.6 ± 84.6 | 961.6 ± 94.1 | 987.3 ± 89.1 | 921.3 ± 87.1 | 0.98 ± 0.15 | 0.98 ± 0.14 | 0.98 ± 0.14 | 0.95 ± 0.13 | 1.02 ± 0.15 |
| VRR_S_P_SAMECENTER | 892.8 ± 63.0 | 919.7 ± 72.1 | 921.9 ± 80.4 | 922.5 ± 77.9 | 943.2 ± 97.8 | 911.2 ± 86.9 | 0.97 ± 0.10 | 0.97 ± 0.11 | 0.97 ± 0.11 | 0.95 ± 0.12 | 0.98 ± 0.12 |
| VRR_D_S_SAMECENTER | 1676.5 ± 114.3 | 1650.5 ± 75.4 | 1592.3 ± 85.2 | 1603.1 ± 85.5 | 1620.2 ± 100.6 | 1654.5 ± 88.1 | 1.02 ± 0.08 | 1.05 ± 0.09 | 1.05 ± 0.09 | 1.03 ± 0.10 | 1.01 ± 0.09 |
| VRR_P_P_SAMECENTER | 2055.2 ± 180.3 | 2273.8 ± 44.5 | 1982.0 ± 195.5 | 1979.7 ± 193.8 | 2005.4 ± 203.9 | 2054.5 ± 167.5 | 0.90 ± 0.08 | 1.04 ± 0.14 | 1.04 ± 0.14 | 1.02 ± 0.14 | 1.00 ± 0.12 |
| VRR_S_D_SAMECENTER | 1654.6 ± 76.3 | 1647.6 ± 83.5 | 1595.8 ± 88.3 | 1592.4 ± 102.4 | 1638.3 ± 62.1 | 1659.4 ± 78.1 | 1.00 ± 0.07 | 1.04 ± 0.07 | 1.04 ± 0.08 | 1.01 ± 0.06 | 1.00 ± 0.07 |
| VRR_D_P_SAMECENTER | 2926.3 ± 322.9 | 3251.6 ± 229.5 | 3249.7 ± 267.6 | 3179.7 ± 207.3 | 3356.9 ± 337.3 | 2929.7 ± 62.9 | 0.90 ± 0.12 | 0.90 ± 0.12 | 0.92 ± 0.12 | 0.87 ± 0.13 | 1.00 ± 0.11 |
| VRR_F_S_SAMECENTER | 2550.0 ± 141.8 | 2559.5 ± 85.8 | 2574.7 ± 82.2 | 2622.8 ± 71.7 | 2689.7 ± 90.4 | 2637.1 ± 167.6 | 1.00 ± 0.06 | 0.99 ± 0.06 | 0.97 ± 0.06 | 0.95 ± 0.06 | 0.97 ± 0.08 |
| VRR_P_D_SAMECENTER | 2999.2 ± 357.8 | 3344.6 ± 253.5 | 3619.8 ± 114.6 | 3510.0 ± 215.9 | 3214.6 ± 602.8 | 2608.0 ± 155.3 | 0.90 ± 0.13 | 0.83 ± 0.10 | 0.85 ± 0.11 | 0.93 ± 0.21 | 1.15 ± 0.15 |
| VRR_S_F_SAMECENTER | 2447.6 ± 202.9 | 2544.4 ± 150.7 | 2559.6 ± 158.6 | 2610.1 ± 149.8 | 2692.1 ± 148.6 | 2592.4 ± 139.3 | 0.96 ± 0.10 | 0.96 ± 0.10 | 0.94 ± 0.09 | 0.91 ± 0.09 | 0.94 ± 0.09 |
| VRR_D_D_SAMECENTER | 5869.9 ± 271.1 | 5993.1 ± 287.7 | 6055.4 ± 220.8 | 6101.4 ± 310.0 | 4142.3 ± 102.9 | 4754.9 ± 335.4 | 0.98 ± 0.07 | 0.97 ± 0.06 | 0.96 ± 0.07 | 1.42 ± 0.07 | 1.23 ± 0.10 |
| VRR_F_P_SAMECENTER | 5204.9 ± 353.0 | 5032.9 ± 366.8 | 5188.2 ± 246.8 | 5154.6 ± 377.6 | 4079.4 ± 63.3 | 4229.9 ± 109.8 | 1.03 ± 0.10 | 1.00 ± 0.08 | 1.01 ± 0.10 | 1.28 ± 0.09 | 1.23 ± 0.09 |
| VRR_G_S_SAMECENTER | 3276.2 ± 154.3 | 3227.9 ± 166.5 | 3258.6 ± 132.7 | 3304.8 ± 137.6 | 2780.4 ± 298.0 | 3269.3 ± 184.6 | 1.01 ± 0.07 | 1.01 ± 0.06 | 0.99 ± 0.06 | 1.18 ± 0.14 | 1.00 ± 0.07 |
| VRR_P_F_SAMECENTER | 5377.7 ± 279.1 | 5147.7 ± 409.7 | 5142.4 ± 370.5 | 5167.0 ± 346.4 | 3924.1 ± 146.3 | 4358.1 ± 267.2 | 1.04 ± 0.10 | 1.05 ± 0.09 | 1.04 ± 0.09 | 1.37 ± 0.09 | 1.23 ± 0.10 |
| VRR_S_G_SAMECENTER | 3395.4 ± 123.4 | 3291.0 ± 140.3 | 3331.3 ± 75.4 | 3326.5 ± 78.7 | 2932.4 ± 345.1 | 3347.8 ± 106.3 | 1.03 ± 0.06 | 1.02 ± 0.04 | 1.02 ± 0.04 | 1.16 ± 0.14 | 1.01 ± 0.05 |
| VRR_D_F_SAMECENTER | 16749.7 ± 925.3 | 14624.5 ± 1222.2 | 17197.4 ± 901.1 | 15244.0 ± 1584.6 | 7652.1 ± 743.4 | 7263.5 ± 544.0 | 1.15 ± 0.11 | 0.97 ± 0.07 | 1.10 ± 0.13 | 2.19 ± 0.24 | 2.31 ± 0.21 |
| VRR_F_D_SAMECENTER | 14873.3 ± 567.9 | 14758.8 ± 683.1 | 16846.4 ± 736.4 | 16069.6 ± 949.7 | 6952.0 ± 507.0 | 6824.1 ± 178.9 | 1.01 ± 0.06 | 0.88 ± 0.05 | 0.93 ± 0.07 | 2.14 ± 0.18 | 2.18 ± 0.10 |
| VRR_G_P_SAMECENTER | 8757.6 ± 670.0 | 9258.4 ± 533.6 | 9484.1 ± 653.2 | 9367.7 ± 443.5 | 4887.3 ± 328.1 | 4663.4 ± 173.6 | 0.95 ± 0.09 | 0.92 ± 0.10 | 0.93 ± 0.08 | 1.79 ± 0.18 | 1.88 ± 0.16 |
| VRR_H_S_SAMECENTER | 4241.1 ± 393.3 | 4235.5 ± 322.3 | 4237.3 ± 331.4 | 4303.6 ± 307.1 | 4106.2 ± 123.7 | 3855.3 ± 111.1 | 1.00 ± 0.12 | 1.00 ± 0.12 | 0.99 ± 0.12 | 1.03 ± 0.10 | 1.10 ± 0.11 |
| VRR_P_G_SAMECENTER | 9116.3 ± 428.3 | 9591.6 ± 615.7 | 9152.7 ± 688.2 | 8811.9 ± 728.3 | 5154.1 ± 758.8 | 4923.1 ± 484.2 | 0.95 ± 0.08 | 1.00 ± 0.09 | 1.03 ± 0.10 | 1.77 ± 0.27 | 1.85 ± 0.20 |
| VRR_S_H_SAMECENTER | 4102.3 ± 511.4 | 4214.8 ± 351.0 | 4162.6 ± 350.0 | 4181.9 ± 369.2 | 4111.1 ± 145.9 | 3837.5 ± 303.8 | 0.97 ± 0.15 | 0.99 ± 0.15 | 0.98 ± 0.15 | 1.00 ± 0.13 | 1.07 ± 0.16 |
| VRR_D_G_SAMECENTER | 32182.5 ± 783.1 | 29986.0 ± 602.6 | 30234.5 ± 827.2 | 28655.5 ± 1452.2 | 13411.1 ± 785.0 | 12777.7 ± 334.0 | 1.07 ± 0.03 | 1.06 ± 0.04 | 1.12 ± 0.06 | 2.40 ± 0.15 | 2.52 ± 0.09 |
| VRR_F_F_SAMECENTER | 35456.6 ± 612.9 | 34919.1 ± 1713.5 | 35975.4 ± 800.3 | 35654.3 ± 587.0 | 13019.9 ± 335.7 | 12916.9 ± 185.8 | 1.02 ± 0.05 | 0.99 ± 0.03 | 0.99 ± 0.02 | 2.72 ± 0.08 | 2.74 ± 0.06 |
| VRR_G_D_SAMECENTER | 30977.8 ± 634.1 | 31775.8 ± 613.1 | 29654.0 ± 430.8 | 30700.1 ± 478.2 | 12928.2 ± 435.9 | 13160.9 ± 1064.8 | 0.97 ± 0.03 | 1.04 ± 0.03 | 1.01 ± 0.03 | 2.40 ± 0.09 | 2.35 ± 0.20 |
| VRR_H_P_SAMECENTER | 16209.5 ± 1037.8 | 19245.8 ± 659.9 | 19680.5 ± 643.5 | 16366.2 ± 719.5 | 8571.9 ± 527.6 | 8384.9 ± 305.3 | 0.84 ± 0.06 | 0.82 ± 0.06 | 0.99 ± 0.08 | 1.89 ± 0.17 | 1.93 ± 0.14 |
| VRR_I_S_SAMECENTER | 6512.4 ± 442.0 | 6845.2 ± 377.1 | 6764.1 ± 281.8 | 5839.3 ± 266.9 | 5628.6 ± 183.1 | 5457.0 ± 543.8 | 0.95 ± 0.08 | 0.96 ± 0.08 | 1.12 ± 0.09 | 1.16 ± 0.09 | 1.19 ± 0.14 |
| VRR_P_H_SAMECENTER | 19157.5 ± 709.3 | 19245.3 ± 379.2 | 19747.0 ± 536.9 | 16691.5 ± 622.9 | 8302.4 ± 204.4 | 8322.9 ± 192.4 | 1.00 ± 0.04 | 0.97 ± 0.04 | 1.15 ± 0.06 | 2.31 ± 0.10 | 2.30 ± 0.10 |
| VRR_S_I_SAMECENTER | 6227.1 ± 856.1 | 6806.0 ± 217.8 | 6534.6 ± 283.9 | 5522.5 ± 470.3 | 5865.7 ± 243.7 | 5428.6 ± 352.3 | 0.91 ± 0.13 | 0.95 ± 0.14 | 1.13 ± 0.18 | 1.06 ± 0.15 | 1.15 ± 0.17 |
| VRR_D_H_SAMECENTER | 48311.6 ± 788.2 | 47683.6 ± 1203.9 | 49235.1 ± 891.2 | 51565.7 ± 761.1 | 16909.1 ± 581.3 | 16983.4 ± 396.6 | 1.01 ± 0.03 | 0.98 ± 0.02 | 0.94 ± 0.02 | 2.86 ± 0.11 | 2.84 ± 0.08 |
| VRR_F_G_SAMECENTER | 60983.4 ± 897.5 | 61778.2 ± 1029.0 | 62424.0 ± 865.7 | 61162.1 ± 1062.7 | 17802.7 ± 198.0 | 17700.7 ± 520.8 | 0.99 ± 0.02 | 0.98 ± 0.02 | 1.00 ± 0.02 | 3.43 ± 0.06 | 3.45 ± 0.11 |
| VRR_G_F_SAMECENTER | 60346.1 ± 637.7 | 62535.5 ± 418.4 | 63003.5 ± 875.0 | 60873.8 ± 977.6 | 18404.6 ± 974.9 | 17742.8 ± 356.6 | 0.96 ± 0.01 | 0.96 ± 0.02 | 0.99 ± 0.02 | 3.28 ± 0.18 | 3.40 ± 0.08 |
| VRR_H_D_SAMECENTER | 47592.8 ± 2234.2 | 47212.6 ± 2143.9 | 51123.6 ± 1970.5 | 48369.4 ± 1029.5 | 19560.9 ± 2542.5 | 18497.0 ± 3798.2 | 1.01 ± 0.07 | 0.93 ± 0.06 | 0.98 ± 0.05 | 2.43 ± 0.34 | 2.57 ± 0.54 |
| VRR_I_P_SAMECENTER | 29632.1 ± 1416.0 | 30704.6 ± 931.2 | 31076.1 ± 1133.9 | 28799.7 ± 882.2 | 15638.7 ± 1235.6 | 15184.2 ± 397.1 | 0.97 ± 0.05 | 0.95 ± 0.06 | 1.03 ± 0.06 | 1.89 ± 0.17 | 1.95 ± 0.11 |
| VRR_J_S_SAMECENTER | 10891.2 ± 400.2 | 10784.9 ± 642.2 | 11589.6 ± 738.1 | 10215.1 ± 513.6 | 8876.0 ± 851.2 | 8622.0 ± 1031.0 | 1.01 ± 0.07 | 0.94 ± 0.07 | 1.07 ± 0.07 | 1.23 ± 0.13 | 1.26 ± 0.16 |
| VRR_P_I_SAMECENTER | 29982.1 ± 621.7 | 29746.9 ± 1273.4 | 31146.1 ± 696.2 | 27515.4 ± 428.3 | 15435.4 ± 715.1 | 15290.5 ± 844.3 | 1.01 ± 0.05 | 0.96 ± 0.03 | 1.09 ± 0.03 | 1.94 ± 0.10 | 1.96 ± 0.12 |
| VRR_S_J_SAMECENTER | 10900.8 ± 274.4 | 11608.2 ± 1175.8 | 11571.4 ± 871.3 | 10274.6 ± 331.4 | 8336.7 ± 1078.9 | 8217.3 ± 441.8 | 0.94 ± 0.10 | 0.94 ± 0.07 | 1.06 ± 0.04 | 1.31 ± 0.17 | 1.33 ± 0.08 |
| VRR_D_I_SAMECENTER | 68983.3 ± 2702.8 | 69628.2 ± 2412.7 | 71103.7 ± 2561.1 | 72277.9 ± 714.4 | 25038.3 ± 625.1 | 27146.3 ± 2003.3 | 0.99 ± 0.05 | 0.97 ± 0.05 | 0.95 ± 0.04 | 2.76 ± 0.13 | 2.54 ± 0.21 |
| VRR_F_H_SAMECENTER | 89974.3 ± 3992.8 | 90112.8 ± 4047.7 | 88973.6 ± 4176.3 | 106353.5 ± 1811.7 | 29701.6 ± 1151.1 | 31188.5 ± 3819.9 | 1.00 ± 0.06 | 1.01 ± 0.07 | 0.85 ± 0.04 | 3.03 ± 0.18 | 2.88 ± 0.38 |
| VRR_G_G_SAMECENTER | 95918.4 ± 2816.4 | 97788.3 ± 2226.5 | 96482.1 ± 3418.9 | 100819.3 ± 1400.2 | 34726.3 ± 2917.2 | 33185.7 ± 3124.8 | 0.98 ± 0.04 | 0.99 ± 0.05 | 0.95 ± 0.03 | 2.76 ± 0.25 | 2.89 ± 0.29 |
| VRR_H_F_SAMECENTER | 88827.3 ± 2509.9 | 89487.1 ± 1573.0 | 89511.5 ± 2531.7 | 91497.9 ± 1270.1 | 30863.3 ± 2761.4 | 33028.5 ± 3654.6 | 0.99 ± 0.03 | 0.99 ± 0.04 | 0.97 ± 0.03 | 2.88 ± 0.27 | 2.69 ± 0.31 |
| VRR_I_D_SAMECENTER | 69970.4 ± 803.2 | 72035.4 ± 905.6 | 71666.1 ± 647.1 | 68690.3 ± 1293.4 | 24929.9 ± 571.3 | 25237.8 ± 993.4 | 0.97 ± 0.02 | 0.98 ± 0.01 | 1.02 ± 0.02 | 2.81 ± 0.07 | 2.77 ± 0.11 |
| VRR_J_P_SAMECENTER | 45806.9 ± 851.7 | 45512.0 ± 745.9 | 46204.7 ± 655.9 | 43032.0 ± 869.2 | 24958.3 ± 692.7 | 25195.9 ± 1736.0 | 1.01 ± 0.02 | 0.99 ± 0.02 | 1.06 ± 0.03 | 1.84 ± 0.06 | 1.82 ± 0.13 |
| VRR_K_S_SAMECENTER | 19921.7 ± 392.2 | 22586.3 ± 1220.5 | 17643.8 ± 1213.0 | 19309.2 ± 274.2 | 13644.3 ± 637.5 | 13627.5 ± 424.4 | 0.88 ± 0.05 | 1.13 ± 0.08 | 1.03 ± 0.03 | 1.46 ± 0.07 | 1.46 ± 0.05 |
| VRR_P_J_SAMECENTER | 43969.7 ± 301.2 | 43797.1 ± 438.4 | 44763.6 ± 546.7 | 43328.3 ± 466.1 | 23716.1 ± 734.4 | 23396.2 ± 591.7 | 1.00 ± 0.01 | 0.98 ± 0.01 | 1.01 ± 0.01 | 1.85 ± 0.06 | 1.88 ± 0.05 |
| VRR_S_K_SAMECENTER | 19953.9 ± 651.1 | 22655.6 ± 731.1 | 17192.6 ± 661.6 | 19300.4 ± 492.8 | 13401.6 ± 639.9 | 13057.8 ± 166.2 | 0.88 ± 0.04 | 1.16 ± 0.06 | 1.03 ± 0.04 | 1.49 ± 0.09 | 1.53 ± 0.05 |

### Per kernel: float, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 73.1 ± 1.7 | 61.5 ± 4.1 | 62.2 ± 1.8 | 62.2 ± 1.4 | 67.8 ± 3.2 | 68.2 ± 3.4 | 1.19 ± 0.08 | 1.18 ± 0.04 | 1.18 ± 0.04 | 1.08 ± 0.06 | 1.07 ± 0.06 |
| HRR_D_P | 145.6 ± 7.2 | 144.1 ± 1.9 | 142.0 ± 8.1 | 143.8 ± 8.1 | 130.6 ± 0.7 | 126.4 ± 0.6 | 1.01 ± 0.05 | 1.02 ± 0.08 | 1.01 ± 0.08 | 1.11 ± 0.06 | 1.15 ± 0.06 |
| HRR_P_D | 156.9 ± 9.9 | 143.0 ± 10.3 | 138.5 ± 8.8 | 139.3 ± 8.7 | 129.3 ± 1.3 | 127.8 ± 1.2 | 1.10 ± 0.10 | 1.13 ± 0.10 | 1.13 ± 0.10 | 1.21 ± 0.08 | 1.23 ± 0.08 |
| HRR_D_D | 552.9 ± 16.2 | 410.7 ± 16.4 | 356.9 ± 26.3 | 356.8 ± 28.9 | 314.1 ± 11.1 | 315.7 ± 19.1 | 1.35 ± 0.07 | 1.55 ± 0.12 | 1.55 ± 0.13 | 1.76 ± 0.08 | 1.75 ± 0.12 |
| HRR_F_P | 316.8 ± 3.4 | 314.2 ± 6.5 | 277.9 ± 3.6 | 276.8 ± 5.0 | 241.5 ± 2.7 | 248.0 ± 2.8 | 1.01 ± 0.02 | 1.14 ± 0.02 | 1.14 ± 0.02 | 1.31 ± 0.02 | 1.28 ± 0.02 |
| HRR_P_F | 317.5 ± 3.3 | 299.7 ± 3.1 | 267.6 ± 1.6 | 267.2 ± 2.7 | 262.8 ± 29.0 | 257.5 ± 9.5 | 1.06 ± 0.02 | 1.19 ± 0.01 | 1.19 ± 0.02 | 1.21 ± 0.13 | 1.23 ± 0.05 |
| HRR_D_F | 988.3 ± 39.1 | 1005.5 ± 28.3 | 827.3 ± 47.1 | 918.9 ± 32.7 | 670.9 ± 23.5 | 692.0 ± 34.2 | 0.98 ± 0.05 | 1.19 ± 0.08 | 1.08 ± 0.06 | 1.47 ± 0.08 | 1.43 ± 0.09 |
| HRR_F_D | 923.4 ± 13.0 | 977.5 ± 8.9 | 788.1 ± 16.7 | 896.3 ± 32.7 | 642.8 ± 10.9 | 651.1 ± 5.9 | 0.94 ± 0.02 | 1.17 ± 0.03 | 1.03 ± 0.04 | 1.44 ± 0.03 | 1.42 ± 0.02 |
| HRR_G_P | 687.1 ± 19.5 | 676.6 ± 10.0 | 525.4 ± 2.1 | 514.3 ± 17.1 | 421.3 ± 3.3 | 424.3 ± 3.6 | 1.02 ± 0.03 | 1.31 ± 0.04 | 1.34 ± 0.06 | 1.63 ± 0.05 | 1.62 ± 0.05 |
| HRR_P_G | 681.7 ± 22.8 | 663.0 ± 19.9 | 516.1 ± 11.8 | 510.9 ± 8.9 | 438.6 ± 11.9 | 439.5 ± 8.0 | 1.03 ± 0.05 | 1.32 ± 0.05 | 1.33 ± 0.05 | 1.55 ± 0.07 | 1.55 ± 0.06 |
| HRR_D_G | 1873.6 ± 134.2 | 1647.3 ± 10.6 | 1441.0 ± 11.7 | 1335.7 ± 16.5 | 1199.5 ± 32.8 | 1203.4 ± 27.3 | 1.14 ± 0.08 | 1.30 ± 0.09 | 1.40 ± 0.10 | 1.56 ± 0.12 | 1.56 ± 0.12 |
| HRR_F_F | 1993.2 ± 19.7 | 1974.9 ± 24.7 | 1544.5 ± 30.1 | 1516.8 ± 25.3 | 1307.3 ± 13.4 | 1310.7 ± 9.0 | 1.01 ± 0.02 | 1.29 ± 0.03 | 1.31 ± 0.03 | 1.52 ± 0.02 | 1.52 ± 0.02 |
| HRR_G_D | 1711.0 ± 30.0 | 1629.7 ± 29.0 | 1346.1 ± 37.4 | 1260.1 ± 48.5 | 1158.3 ± 62.4 | 1137.1 ± 33.9 | 1.05 ± 0.03 | 1.27 ± 0.04 | 1.36 ± 0.06 | 1.48 ± 0.08 | 1.50 ± 0.05 |
| HRR_H_P | 1270.2 ± 47.4 | 1301.3 ± 34.8 | 937.6 ± 13.2 | 928.4 ± 19.6 | 727.7 ± 49.7 | 729.8 ± 48.1 | 0.98 ± 0.04 | 1.35 ± 0.05 | 1.37 ± 0.06 | 1.75 ± 0.14 | 1.74 ± 0.13 |
| HRR_P_H | 1284.5 ± 63.7 | 1244.7 ± 27.5 | 943.9 ± 61.3 | 901.1 ± 6.9 | 833.8 ± 44.1 | 832.6 ± 39.4 | 1.03 ± 0.06 | 1.36 ± 0.11 | 1.43 ± 0.07 | 1.54 ± 0.11 | 1.54 ± 0.11 |
| HRR_D_H | 2983.7 ± 11.7 | 2787.5 ± 12.5 | 2325.7 ± 24.5 | 2276.4 ± 28.9 | 1918.6 ± 33.4 | 1920.9 ± 33.7 | 1.07 ± 0.01 | 1.28 ± 0.01 | 1.31 ± 0.02 | 1.56 ± 0.03 | 1.55 ± 0.03 |
| HRR_F_G | 6157.5 ± 665.9 | 3945.0 ± 42.4 | 3388.1 ± 40.1 | 3179.0 ± 27.0 | 2711.3 ± 38.5 | 2701.1 ± 44.8 | 1.56 ± 0.17 | 1.82 ± 0.20 | 1.94 ± 0.21 | 2.27 ± 0.25 | 2.28 ± 0.25 |
| HRR_G_F | 6141.9 ± 403.9 | 3762.8 ± 118.3 | 3078.3 ± 30.9 | 2860.7 ± 31.5 | 2258.0 ± 38.1 | 2255.0 ± 23.2 | 1.63 ± 0.12 | 2.00 ± 0.13 | 2.15 ± 0.14 | 2.72 ± 0.18 | 2.72 ± 0.18 |
| HRR_H_D | 2847.0 ± 49.4 | 2764.3 ± 77.0 | 2135.1 ± 15.4 | 2110.9 ± 23.7 | 1824.4 ± 40.9 | 1826.3 ± 39.4 | 1.03 ± 0.03 | 1.33 ± 0.03 | 1.35 ± 0.03 | 1.56 ± 0.04 | 1.56 ± 0.04 |
| HRR_I_P | 2144.4 ± 36.6 | 2158.2 ± 36.5 | 1506.2 ± 18.5 | 1378.1 ± 10.9 | 1151.4 ± 39.3 | 1150.3 ± 32.3 | 0.99 ± 0.02 | 1.42 ± 0.03 | 1.56 ± 0.03 | 1.86 ± 0.07 | 1.86 ± 0.06 |
| HRR_P_I | 2121.7 ± 35.5 | 1947.3 ± 15.6 | 1477.6 ± 9.4 | 1330.6 ± 11.0 | 1245.6 ± 21.6 | 1271.1 ± 27.9 | 1.09 ± 0.02 | 1.44 ± 0.03 | 1.59 ± 0.03 | 1.70 ± 0.04 | 1.67 ± 0.05 |
| HRR_D_I | 7733.0 ± 40.9 | 5505.0 ± 51.2 | 4272.9 ± 39.2 | 4165.1 ± 47.0 | 3015.8 ± 47.8 | 2960.6 ± 46.3 | 1.40 ± 0.02 | 1.81 ± 0.02 | 1.86 ± 0.02 | 2.56 ± 0.04 | 2.61 ± 0.04 |
| HRR_F_H | 8888.4 ± 95.0 | 6768.6 ± 1469.0 | 4696.7 ± 50.5 | 4603.7 ± 43.6 | 3807.4 ± 217.4 | 3763.2 ± 76.3 | 1.31 ± 0.29 | 1.89 ± 0.03 | 1.93 ± 0.03 | 2.33 ± 0.14 | 2.36 ± 0.05 |
| HRR_G_G | 12110.7 ± 3571.6 | 6814.1 ± 119.5 | 5942.4 ± 88.3 | 5790.0 ± 53.6 | 5267.5 ± 590.6 | 5064.6 ± 159.2 | 1.78 ± 0.53 | 2.04 ± 0.60 | 2.09 ± 0.62 | 2.30 ± 0.73 | 2.39 ± 0.71 |
| HRR_H_F | 8630.0 ± 70.0 | 6166.6 ± 227.3 | 4499.4 ± 24.4 | 4464.3 ± 34.2 | 3766.7 ± 150.2 | 3758.1 ± 224.8 | 1.40 ± 0.05 | 1.92 ± 0.02 | 1.93 ± 0.02 | 2.29 ± 0.09 | 2.30 ± 0.14 |
| HRR_I_D | 7830.3 ± 67.0 | 4919.0 ± 107.0 | 3973.0 ± 76.7 | 3802.2 ± 138.4 | 2640.3 ± 45.5 | 2820.1 ± 392.7 | 1.59 ± 0.04 | 1.97 ± 0.04 | 2.06 ± 0.08 | 2.97 ± 0.06 | 2.78 ± 0.39 |
| HRR_J_P | 3245.3 ± 49.5 | 3410.9 ± 45.5 | 2302.1 ± 241.7 | 2115.9 ± 22.7 | 1743.3 ± 8.1 | 1773.6 ± 24.3 | 0.95 ± 0.02 | 1.41 ± 0.15 | 1.53 ± 0.03 | 1.86 ± 0.03 | 1.83 ± 0.04 |
| HRR_P_J | 3250.7 ± 23.9 | 3174.9 ± 28.9 | 2173.8 ± 27.7 | 2129.8 ± 22.1 | 1947.9 ± 50.2 | 1930.7 ± 28.8 | 1.02 ± 0.01 | 1.50 ± 0.02 | 1.53 ± 0.02 | 1.67 ± 0.04 | 1.68 ± 0.03 |
| HRR_P_P_SAMECENTER | 52.4 ± 0.6 | 52.3 ± 1.1 | 52.8 ± 1.3 | 52.4 ± 0.9 | 58.6 ± 1.3 | 58.0 ± 1.6 | 1.00 ± 0.02 | 0.99 ± 0.03 | 1.00 ± 0.02 | 0.89 ± 0.02 | 0.90 ± 0.03 |
| HRR_D_P_SAMECENTER | 93.0 ± 7.7 | 88.8 ± 5.9 | 88.0 ± 5.4 | 89.5 ± 5.2 | 97.6 ± 2.1 | 96.9 ± 2.0 | 1.05 ± 0.11 | 1.06 ± 0.11 | 1.04 ± 0.11 | 0.95 ± 0.08 | 0.96 ± 0.08 |
| HRR_P_D_SAMECENTER | 93.0 ± 4.3 | 89.1 ± 4.9 | 88.8 ± 5.0 | 87.6 ± 4.7 | 98.1 ± 2.2 | 101.1 ± 8.3 | 1.04 ± 0.08 | 1.05 ± 0.08 | 1.06 ± 0.08 | 0.95 ± 0.05 | 0.92 ± 0.09 |
| HRR_D_D_SAMECENTER | 154.0 ± 6.2 | 153.2 ± 3.6 | 153.5 ± 2.5 | 152.4 ± 3.8 | 154.6 ± 5.2 | 152.0 ± 2.8 | 1.01 ± 0.05 | 1.00 ± 0.04 | 1.01 ± 0.05 | 1.00 ± 0.05 | 1.01 ± 0.04 |
| HRR_F_P_SAMECENTER | 145.1 ± 2.6 | 138.8 ± 2.2 | 145.9 ± 1.9 | 146.3 ± 3.8 | 138.8 ± 3.2 | 136.6 ± 2.5 | 1.05 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.03 | 1.05 ± 0.03 | 1.06 ± 0.03 |
| HRR_P_F_SAMECENTER | 142.1 ± 2.5 | 138.2 ± 2.0 | 143.5 ± 3.3 | 142.1 ± 1.3 | 139.5 ± 5.0 | 138.7 ± 3.4 | 1.03 ± 0.02 | 0.99 ± 0.03 | 1.00 ± 0.02 | 1.02 ± 0.04 | 1.02 ± 0.03 |
| HRR_D_F_SAMECENTER | 310.9 ± 16.9 | 293.1 ± 14.5 | 289.1 ± 11.2 | 292.5 ± 13.1 | 277.5 ± 8.6 | 274.7 ± 7.3 | 1.06 ± 0.08 | 1.08 ± 0.07 | 1.06 ± 0.07 | 1.12 ± 0.07 | 1.13 ± 0.07 |
| HRR_F_D_SAMECENTER | 299.8 ± 11.7 | 287.5 ± 9.1 | 285.6 ± 9.3 | 285.5 ± 7.9 | 267.4 ± 5.8 | 268.6 ± 4.9 | 1.04 ± 0.05 | 1.05 ± 0.05 | 1.05 ± 0.05 | 1.12 ± 0.05 | 1.12 ± 0.05 |
| HRR_G_P_SAMECENTER | 235.0 ± 7.6 | 244.6 ± 13.4 | 243.1 ± 10.8 | 240.2 ± 12.4 | 225.3 ± 3.2 | 227.9 ± 2.6 | 0.96 ± 0.06 | 0.97 ± 0.05 | 0.98 ± 0.06 | 1.04 ± 0.04 | 1.03 ± 0.04 |
| HRR_P_G_SAMECENTER | 232.6 ± 9.8 | 236.4 ± 10.6 | 240.6 ± 11.7 | 240.5 ± 11.9 | 229.2 ± 6.0 | 228.3 ± 1.6 | 0.98 ± 0.06 | 0.97 ± 0.06 | 0.97 ± 0.06 | 1.01 ± 0.05 | 1.02 ± 0.04 |
| HRR_D_G_SAMECENTER | 583.9 ± 9.3 | 585.8 ± 14.2 | 589.7 ± 10.5 | 579.0 ± 16.6 | 552.4 ± 23.8 | 553.7 ± 23.0 | 1.00 ± 0.03 | 0.99 ± 0.02 | 1.01 ± 0.03 | 1.06 ± 0.05 | 1.05 ± 0.05 |
| HRR_F_F_SAMECENTER | 643.2 ± 26.2 | 637.0 ± 27.6 | 644.1 ± 20.1 | 634.4 ± 24.7 | 611.8 ± 11.5 | 613.4 ± 14.6 | 1.01 ± 0.06 | 1.00 ± 0.05 | 1.01 ± 0.06 | 1.05 ± 0.05 | 1.05 ± 0.05 |
| HRR_G_D_SAMECENTER | 593.3 ± 14.5 | 584.9 ± 17.2 | 590.5 ± 26.1 | 582.9 ± 15.7 | 539.1 ± 18.6 | 537.1 ± 18.6 | 1.01 ± 0.04 | 1.00 ± 0.05 | 1.02 ± 0.04 | 1.10 ± 0.05 | 1.10 ± 0.05 |
| HRR_H_P_SAMECENTER | 430.6 ± 10.5 | 435.0 ± 14.5 | 435.9 ± 18.6 | 430.1 ± 14.4 | 383.8 ± 7.6 | 387.7 ± 10.2 | 0.99 ± 0.04 | 0.99 ± 0.05 | 1.00 ± 0.04 | 1.12 ± 0.04 | 1.11 ± 0.04 |
| HRR_P_H_SAMECENTER | 427.2 ± 11.9 | 423.8 ± 12.8 | 422.9 ± 12.4 | 406.1 ± 14.6 | 378.3 ± 5.6 | 376.2 ± 6.2 | 1.01 ± 0.04 | 1.01 ± 0.04 | 1.05 ± 0.05 | 1.13 ± 0.04 | 1.14 ± 0.04 |
| HRR_D_H_SAMECENTER | 1026.0 ± 8.6 | 1029.4 ± 26.8 | 1030.7 ± 16.8 | 995.5 ± 91.8 | 928.6 ± 16.4 | 930.7 ± 16.0 | 1.00 ± 0.03 | 1.00 ± 0.02 | 1.03 ± 0.10 | 1.10 ± 0.02 | 1.10 ± 0.02 |
| HRR_F_G_SAMECENTER | 1155.9 ± 30.5 | 1184.8 ± 18.3 | 1182.3 ± 32.1 | 1049.4 ± 25.9 | 1340.2 ± 8.5 | 1355.4 ± 21.0 | 0.98 ± 0.03 | 0.98 ± 0.04 | 1.10 ± 0.04 | 0.86 ± 0.02 | 0.85 ± 0.03 |
| HRR_G_F_SAMECENTER | 1152.6 ± 26.2 | 1169.3 ± 28.8 | 1178.3 ± 28.3 | 1047.2 ± 15.6 | 1246.6 ± 25.4 | 1245.0 ± 15.1 | 0.99 ± 0.03 | 0.98 ± 0.03 | 1.10 ± 0.03 | 0.92 ± 0.03 | 0.93 ± 0.02 |
| HRR_H_D_SAMECENTER | 1025.9 ± 17.4 | 1037.9 ± 18.2 | 1017.4 ± 19.1 | 943.6 ± 16.6 | 933.0 ± 16.7 | 933.9 ± 17.7 | 0.99 ± 0.02 | 1.01 ± 0.03 | 1.09 ± 0.03 | 1.10 ± 0.03 | 1.10 ± 0.03 |
| HRR_I_P_SAMECENTER | 827.4 ± 20.0 | 844.7 ± 23.0 | 835.7 ± 25.1 | 751.2 ± 22.0 | 629.0 ± 17.6 | 634.6 ± 18.5 | 0.98 ± 0.04 | 0.99 ± 0.04 | 1.10 ± 0.04 | 1.32 ± 0.05 | 1.30 ± 0.05 |
| HRR_P_I_SAMECENTER | 824.4 ± 18.0 | 813.2 ± 19.5 | 821.5 ± 22.6 | 741.0 ± 11.0 | 631.2 ± 16.9 | 633.5 ± 16.0 | 1.01 ± 0.03 | 1.00 ± 0.04 | 1.11 ± 0.03 | 1.31 ± 0.05 | 1.30 ± 0.04 |
| HRR_D_I_SAMECENTER | 1552.7 ± 13.1 | 1463.4 ± 26.7 | 1438.2 ± 24.0 | 1294.2 ± 21.2 | 1366.6 ± 32.7 | 1383.9 ± 38.7 | 1.06 ± 0.02 | 1.08 ± 0.02 | 1.20 ± 0.02 | 1.14 ± 0.03 | 1.12 ± 0.03 |
| HRR_F_H_SAMECENTER | 2778.3 ± 64.6 | 2665.0 ± 175.2 | 2138.6 ± 44.5 | 1874.4 ± 19.3 | 1668.9 ± 134.1 | 1818.7 ± 258.0 | 1.04 ± 0.07 | 1.30 ± 0.04 | 1.48 ± 0.04 | 1.66 ± 0.14 | 1.53 ± 0.22 |
| HRR_G_G_SAMECENTER | 2709.2 ± 107.9 | 2484.8 ± 40.1 | 2089.8 ± 25.9 | 1989.8 ± 54.0 | 1657.6 ± 116.1 | 1663.9 ± 116.4 | 1.09 ± 0.05 | 1.30 ± 0.05 | 1.36 ± 0.07 | 1.63 ± 0.13 | 1.63 ± 0.13 |
| HRR_H_F_SAMECENTER | 2476.2 ± 143.2 | 2211.1 ± 23.1 | 2162.4 ± 54.9 | 1889.0 ± 22.3 | 1609.5 ± 125.8 | 1615.6 ± 142.0 | 1.12 ± 0.07 | 1.15 ± 0.07 | 1.31 ± 0.08 | 1.54 ± 0.15 | 1.53 ± 0.16 |
| HRR_I_D_SAMECENTER | 1584.9 ± 27.7 | 1502.0 ± 33.4 | 1459.8 ± 34.8 | 1286.8 ± 22.0 | 1371.6 ± 37.8 | 1376.0 ± 36.5 | 1.06 ± 0.03 | 1.09 ± 0.03 | 1.23 ± 0.03 | 1.16 ± 0.04 | 1.15 ± 0.04 |
| HRR_J_P_SAMECENTER | 1198.8 ± 14.3 | 1171.2 ± 11.2 | 1126.0 ± 10.4 | 995.3 ± 14.0 | 999.4 ± 12.8 | 994.6 ± 9.8 | 1.02 ± 0.02 | 1.06 ± 0.02 | 1.20 ± 0.02 | 1.20 ± 0.02 | 1.21 ± 0.02 |
| HRR_P_J_SAMECENTER | 1207.5 ± 8.9 | 1145.2 ± 13.1 | 1125.0 ± 5.7 | 1003.9 ± 3.8 | 1001.1 ± 13.5 | 999.2 ± 14.0 | 1.05 ± 0.01 | 1.07 ± 0.01 | 1.20 ± 0.01 | 1.21 ± 0.02 | 1.21 ± 0.02 |
| VRR_P_S | 25.8 ± 1.4 | 25.0 ± 1.6 | 24.6 ± 1.1 | 24.6 ± 1.1 | 25.6 ± 1.6 | 24.9 ± 1.2 | 1.03 ± 0.09 | 1.05 ± 0.07 | 1.05 ± 0.07 | 1.01 ± 0.08 | 1.04 ± 0.08 |
| VRR_S_P | 26.1 ± 0.8 | 24.9 ± 0.5 | 25.0 ± 0.6 | 24.8 ± 0.5 | 25.3 ± 1.2 | 24.4 ± 0.9 | 1.05 ± 0.04 | 1.04 ± 0.04 | 1.05 ± 0.04 | 1.03 ± 0.06 | 1.07 ± 0.05 |
| VRR_D_S | 32.6 ± 2.6 | 32.0 ± 2.6 | 33.3 ± 3.0 | 32.4 ± 2.9 | 35.0 ± 2.0 | 33.8 ± 4.6 | 1.02 ± 0.12 | 0.98 ± 0.12 | 1.01 ± 0.12 | 0.93 ± 0.09 | 0.96 ± 0.15 |
| VRR_P_P | 52.2 ± 5.1 | 38.8 ± 3.2 | 38.0 ± 1.3 | 39.5 ± 1.9 | 43.1 ± 1.9 | 38.5 ± 1.6 | 1.35 ± 0.17 | 1.37 ± 0.14 | 1.32 ± 0.14 | 1.21 ± 0.13 | 1.35 ± 0.14 |
| VRR_S_D | 33.7 ± 2.7 | 35.0 ± 2.1 | 32.6 ± 2.3 | 33.2 ± 2.8 | 35.8 ± 1.7 | 33.1 ± 1.8 | 0.96 ± 0.10 | 1.04 ± 0.11 | 1.02 ± 0.12 | 0.94 ± 0.09 | 1.02 ± 0.10 |
| VRR_D_P | 145.9 ± 1.3 | 101.4 ± 0.9 | 94.3 ± 1.8 | 96.7 ± 2.4 | 103.2 ± 6.4 | 94.7 ± 0.9 | 1.44 ± 0.02 | 1.55 ± 0.03 | 1.51 ± 0.04 | 1.41 ± 0.09 | 1.54 ± 0.02 |
| VRR_F_S | 78.3 ± 3.6 | 79.0 ± 1.9 | 68.8 ± 0.8 | 68.6 ± 0.7 | 68.3 ± 0.7 | 68.8 ± 0.5 | 0.99 ± 0.05 | 1.14 ± 0.05 | 1.14 ± 0.05 | 1.15 ± 0.05 | 1.14 ± 0.05 |
| VRR_P_D | 138.7 ± 6.5 | 101.4 ± 1.1 | 101.8 ± 1.1 | 101.6 ± 1.2 | 107.3 ± 6.7 | 104.9 ± 1.9 | 1.37 ± 0.07 | 1.36 ± 0.07 | 1.37 ± 0.07 | 1.29 ± 0.10 | 1.32 ± 0.07 |
| VRR_S_F | 77.1 ± 0.4 | 78.9 ± 1.3 | 70.0 ± 1.5 | 70.5 ± 2.0 | 67.8 ± 0.5 | 68.4 ± 0.9 | 0.98 ± 0.02 | 1.10 ± 0.02 | 1.09 ± 0.03 | 1.14 ± 0.01 | 1.13 ± 0.02 |
| VRR_D_D | 609.7 ± 33.2 | 417.8 ± 2.3 | 299.4 ± 4.3 | 252.7 ± 2.4 | 251.7 ± 1.5 | 256.0 ± 8.2 | 1.46 ± 0.08 | 2.04 ± 0.11 | 2.41 ± 0.13 | 2.42 ± 0.13 | 2.38 ± 0.15 |
| VRR_F_P | 481.5 ± 19.1 | 236.9 ± 3.5 | 200.5 ± 2.7 | 188.6 ± 2.5 | 191.2 ± 2.5 | 191.8 ± 3.8 | 2.03 ± 0.09 | 2.40 ± 0.10 | 2.55 ± 0.11 | 2.52 ± 0.11 | 2.51 ± 0.11 |
| VRR_G_S | 170.7 ± 0.9 | 181.8 ± 1.0 | 138.4 ± 0.7 | 138.1 ± 0.9 | 140.8 ± 0.9 | 140.2 ± 2.3 | 0.94 ± 0.01 | 1.23 ± 0.01 | 1.24 ± 0.01 | 1.21 ± 0.01 | 1.22 ± 0.02 |
| VRR_P_F | 433.7 ± 34.4 | 239.8 ± 1.1 | 228.2 ± 0.5 | 223.9 ± 10.9 | 217.5 ± 9.2 | 216.8 ± 7.5 | 1.81 ± 0.14 | 1.90 ± 0.15 | 1.94 ± 0.18 | 1.99 ± 0.18 | 2.00 ± 0.17 |
| VRR_S_G | 171.5 ± 0.2 | 181.2 ± 0.3 | 139.3 ± 1.6 | 138.8 ± 0.7 | 140.5 ± 0.9 | 139.6 ± 0.7 | 0.95 ± 0.00 | 1.23 ± 0.01 | 1.24 ± 0.01 | 1.22 ± 0.01 | 1.23 ± 0.01 |
| VRR_D_F | 1480.5 ± 25.3 | 830.1 ± 2.2 | 677.7 ± 8.4 | 664.1 ± 14.5 | 621.5 ± 7.2 | 615.7 ± 10.6 | 1.78 ± 0.03 | 2.18 ± 0.05 | 2.23 ± 0.06 | 2.38 ± 0.05 | 2.40 ± 0.06 |
| VRR_F_D | 1614.3 ± 56.5 | 894.6 ± 14.0 | 563.6 ± 10.6 | 512.6 ± 9.6 | 503.5 ± 8.2 | 501.6 ± 4.5 | 1.80 ± 0.07 | 2.86 ± 0.11 | 3.15 ± 0.13 | 3.21 ± 0.12 | 3.22 ± 0.12 |
| VRR_G_P | 1158.4 ± 29.6 | 580.4 ± 6.5 | 396.1 ± 4.8 | 352.8 ± 8.1 | 350.9 ± 3.5 | 348.7 ± 2.0 | 2.00 ± 0.06 | 2.92 ± 0.08 | 3.28 ± 0.11 | 3.30 ± 0.09 | 3.32 ± 0.09 |
| VRR_H_S | 372.5 ± 9.1 | 372.4 ± 4.6 | 263.9 ± 4.7 | 263.1 ± 4.5 | 264.8 ± 6.8 | 264.0 ± 3.8 | 1.00 ± 0.03 | 1.41 ± 0.04 | 1.42 ± 0.04 | 1.41 ± 0.05 | 1.41 ± 0.04 |
| VRR_P_G | 985.3 ± 17.6 | 576.3 ± 6.1 | 519.0 ± 7.5 | 514.0 ± 11.6 | 509.3 ± 11.1 | 512.7 ± 11.2 | 1.71 ± 0.04 | 1.90 ± 0.04 | 1.92 ± 0.06 | 1.93 ± 0.05 | 1.92 ± 0.05 |
| VRR_S_H | 395.0 ± 3.5 | 375.9 ± 4.5 | 260.2 ± 1.2 | 260.7 ± 1.0 | 259.8 ± 2.4 | 266.1 ± 5.6 | 1.05 ± 0.02 | 1.52 ± 0.02 | 1.52 ± 0.01 | 1.52 ± 0.02 | 1.48 ± 0.03 |
| VRR_D_G | 4253.3 ± 2648.1 | 1462.0 ± 18.9 | 1496.4 ± 85.2 | 1421.7 ± 22.1 | 1416.0 ± 14.4 | 1421.1 ± 28.9 | 2.91 ± 1.81 | 2.84 ± 1.78 | 2.99 ± 1.86 | 3.00 ± 1.87 | 2.99 ± 1.86 |
| VRR_F_F | 4363.6 ± 113.3 | 2247.2 ± 29.7 | 1260.1 ± 9.7 | 1333.8 ± 21.5 | 1336.9 ± 28.3 | 1350.9 ± 23.9 | 1.94 ± 0.06 | 3.46 ± 0.09 | 3.27 ± 0.10 | 3.26 ± 0.11 | 3.23 ± 0.10 |
| VRR_G_D | 3915.6 ± 358.2 | 1451.0 ± 14.4 | 997.5 ± 12.5 | 1040.5 ± 10.3 | 1031.4 ± 13.4 | 1047.8 ± 7.3 | 2.70 ± 0.25 | 3.93 ± 0.36 | 3.76 ± 0.35 | 3.80 ± 0.35 | 3.74 ± 0.34 |
| VRR_H_P | 3736.5 ± 2543.9 | 1039.2 ± 11.1 | 704.2 ± 3.6 | 586.0 ± 10.0 | 573.8 ± 7.7 | 579.2 ± 7.6 | 3.60 ± 2.45 | 5.31 ± 3.61 | 6.38 ± 4.34 | 6.51 ± 4.43 | 6.45 ± 4.39 |
| VRR_I_S | 742.5 ± 19.9 | 707.2 ± 14.3 | 456.4 ± 6.5 | 411.0 ± 6.0 | 411.0 ± 1.4 | 412.0 ± 4.1 | 1.05 ± 0.04 | 1.63 ± 0.05 | 1.81 ± 0.06 | 1.81 ± 0.05 | 1.80 ± 0.05 |
| VRR_P_H | 2006.3 ± 32.3 | 993.0 ± 8.8 | 878.0 ± 8.8 | 824.3 ± 24.2 | 820.8 ± 20.7 | 824.4 ± 21.4 | 2.02 ± 0.04 | 2.29 ± 0.04 | 2.43 ± 0.08 | 2.44 ± 0.07 | 2.43 ± 0.07 |
| VRR_S_I | 729.4 ± 21.5 | 705.4 ± 16.0 | 455.5 ± 4.4 | 417.8 ± 3.4 | 411.6 ± 7.1 | 413.6 ± 4.1 | 1.03 ± 0.04 | 1.60 ± 0.05 | 1.75 ± 0.05 | 1.77 ± 0.06 | 1.76 ± 0.05 |
| VRR_D_H | 6615.9 ± 27.4 | 2344.0 ± 42.2 | 2510.9 ± 43.6 | 2612.2 ± 26.9 | 2603.8 ± 33.8 | 2625.9 ± 12.9 | 2.82 ± 0.05 | 2.63 ± 0.05 | 2.53 ± 0.03 | 2.54 ± 0.03 | 2.52 ± 0.02 |
| VRR_F_G | 10375.5 ± 476.4 | 4834.0 ± 320.9 | 2589.7 ± 36.6 | 2451.8 ± 39.3 | 2452.7 ± 32.9 | 2466.1 ± 23.6 | 2.15 ± 0.17 | 4.01 ± 0.19 | 4.23 ± 0.21 | 4.23 ± 0.20 | 4.21 ± 0.20 |
| VRR_G_F | 11791.4 ± 28.4 | 5272.0 ± 25.9 | 2163.1 ± 42.1 | 2147.6 ± 29.4 | 2139.9 ± 9.3 | 2128.1 ± 25.2 | 2.24 ± 0.01 | 5.45 ± 0.11 | 5.49 ± 0.08 | 5.51 ± 0.03 | 5.54 ± 0.07 |
| VRR_H_D | 9587.3 ± 21.7 | 2451.6 ± 56.5 | 1660.7 ± 35.2 | 1609.7 ± 14.4 | 1616.2 ± 3.8 | 1616.5 ± 11.7 | 3.91 ± 0.09 | 5.77 ± 0.12 | 5.96 ± 0.05 | 5.93 ± 0.02 | 5.93 ± 0.04 |
| VRR_I_P | 6210.5 ± 28.6 | 1693.4 ± 13.7 | 1096.5 ± 14.4 | 986.3 ± 12.8 | 983.4 ± 12.1 | 986.7 ± 11.9 | 3.67 ± 0.03 | 5.66 ± 0.08 | 6.30 ± 0.09 | 6.32 ± 0.08 | 6.29 ± 0.08 |
| VRR_J_S | 1398.7 ± 56.4 | 1309.9 ± 37.9 | 749.0 ± 14.4 | 655.3 ± 5.7 | 654.9 ± 7.4 | 655.9 ± 3.1 | 1.07 ± 0.05 | 1.87 ± 0.08 | 2.13 ± 0.09 | 2.14 ± 0.09 | 2.13 ± 0.09 |
| VRR_P_I | 4119.0 ± 1452.3 | 1731.2 ± 58.6 | 1310.4 ± 24.5 | 1253.2 ± 8.7 | 1251.6 ± 20.7 | 1251.2 ± 16.9 | 2.38 ± 0.84 | 3.14 ± 1.11 | 3.29 ± 1.16 | 3.29 ± 1.16 | 3.29 ± 1.16 |
| VRR_S_J | 1418.3 ± 53.4 | 1272.5 ± 40.1 | 756.0 ± 11.5 | 662.1 ± 8.5 | 658.1 ± 4.8 | 662.1 ± 6.6 | 1.11 ± 0.05 | 1.88 ± 0.08 | 2.14 ± 0.09 | 2.16 ± 0.08 | 2.14 ± 0.08 |
| VRR_D_I | 13156.6 ± 76.0 | 4013.0 ± 93.7 | 3370.4 ± 48.8 | 3616.1 ± 25.0 | 3617.8 ± 22.9 | 3617.2 ± 21.6 | 3.28 ± 0.08 | 3.90 ± 0.06 | 3.64 ± 0.03 | 3.64 ± 0.03 | 3.64 ± 0.03 |
| VRR_F_H | 19511.2 ± 42.9 | 8034.0 ± 51.3 | 4541.1 ± 62.1 | 5012.9 ± 27.3 | 5009.6 ± 19.5 | 5473.5 ± 1021.7 | 2.43 ± 0.02 | 4.30 ± 0.06 | 3.89 ± 0.02 | 3.89 ± 0.02 | 3.56 ± 0.67 |
| VRR_G_G | 24152.3 ± 66.3 | 12756.1 ± 38.1 | 4060.1 ± 56.5 | 5369.2 ± 3126.2 | 3940.3 ± 47.7 | 3948.5 ± 54.0 | 1.89 ± 0.01 | 5.95 ± 0.08 | 4.50 ± 2.62 | 6.13 ± 0.08 | 6.12 ± 0.09 |
| VRR_H_F | 22375.9 ± 40.5 | 8812.9 ± 1537.4 | 3443.5 ± 77.4 | 3165.3 ± 22.2 | 3165.1 ± 30.5 | 3174.5 ± 25.7 | 2.54 ± 0.44 | 6.50 ± 0.15 | 7.07 ± 0.05 | 7.07 ± 0.07 | 7.05 ± 0.06 |
| VRR_I_D | 18864.1 ± 122.9 | 4138.6 ± 99.4 | 2495.3 ± 55.9 | 2242.8 ± 32.0 | 2249.8 ± 35.0 | 2257.7 ± 37.3 | 4.56 ± 0.11 | 7.56 ± 0.18 | 8.41 ± 0.13 | 8.38 ± 0.14 | 8.36 ± 0.15 |
| VRR_J_P | 10565.4 ± 16.6 | 2802.4 ± 18.5 | 1696.9 ± 25.5 | 1478.3 ± 26.6 | 1478.9 ± 22.6 | 1473.4 ± 28.5 | 3.77 ± 0.03 | 6.23 ± 0.09 | 7.15 ± 0.13 | 7.14 ± 0.11 | 7.17 ± 0.14 |
| VRR_K_S | 2521.2 ± 50.6 | 2317.9 ± 64.9 | 1053.1 ± 23.9 | 957.8 ± 8.1 | 951.3 ± 12.4 | 956.9 ± 17.1 | 1.09 ± 0.04 | 2.39 ± 0.07 | 2.63 ± 0.06 | 2.65 ± 0.06 | 2.63 ± 0.07 |
| VRR_P_J | 7062.9 ± 30.3 | 2829.3 ± 32.1 | 2072.8 ± 481.4 | 1818.0 ± 25.6 | 1826.3 ± 22.0 | 1826.6 ± 31.9 | 2.50 ± 0.03 | 3.41 ± 0.79 | 3.89 ± 0.06 | 3.87 ± 0.05 | 3.87 ± 0.07 |
| VRR_S_K | 2527.1 ± 40.0 | 2100.6 ± 27.1 | 1049.1 ± 21.6 | 950.6 ± 13.5 | 949.5 ± 20.7 | 959.9 ± 13.2 | 1.20 ± 0.02 | 2.41 ± 0.06 | 2.66 ± 0.06 | 2.66 ± 0.07 | 2.63 ± 0.06 |
| VRR_P_S_SAMECENTER | 20.9 ± 1.6 | 21.2 ± 1.6 | 22.2 ± 0.5 | 22.1 ± 0.3 | 20.3 ± 1.1 | 20.8 ± 1.5 | 0.99 ± 0.11 | 0.94 ± 0.07 | 0.95 ± 0.07 | 1.03 ± 0.10 | 1.00 ± 0.10 |
| VRR_S_P_SAMECENTER | 22.6 ± 1.0 | 22.0 ± 1.9 | 22.8 ± 1.1 | 22.6 ± 1.2 | 21.7 ± 1.9 | 21.5 ± 1.7 | 1.03 ± 0.10 | 0.99 ± 0.06 | 1.00 ± 0.07 | 1.04 ± 0.10 | 1.05 ± 0.10 |
| VRR_D_S_SAMECENTER | 33.7 ± 2.0 | 32.5 ± 2.0 | 32.6 ± 1.8 | 32.2 ± 2.2 | 33.0 ± 2.1 | 32.8 ± 2.2 | 1.04 ± 0.09 | 1.04 ± 0.08 | 1.05 ± 0.09 | 1.02 ± 0.09 | 1.03 ± 0.09 |
| VRR_P_P_SAMECENTER | 41.1 ± 2.5 | 37.4 ± 2.4 | 37.7 ± 0.9 | 36.7 ± 2.3 | 47.4 ± 5.1 | 35.5 ± 2.3 | 1.10 ± 0.10 | 1.09 ± 0.07 | 1.12 ± 0.10 | 0.87 ± 0.11 | 1.16 ± 0.10 |
| VRR_S_D_SAMECENTER | 33.9 ± 2.5 | 33.0 ± 2.5 | 33.1 ± 2.8 | 33.1 ± 2.7 | 34.1 ± 2.8 | 33.2 ± 2.7 | 1.03 ± 0.11 | 1.02 ± 0.12 | 1.02 ± 0.11 | 0.99 ± 0.11 | 1.02 ± 0.11 |
| VRR_D_P_SAMECENTER | 54.5 ± 4.2 | 54.1 ± 5.2 | 52.9 ± 3.6 | 54.0 ± 4.3 | 62.0 ± 7.2 | 51.5 ± 2.4 | 1.01 ± 0.13 | 1.03 ± 0.11 | 1.01 ± 0.11 | 0.88 ± 0.12 | 1.06 ± 0.10 |
| VRR_F_S_SAMECENTER | 50.2 ± 4.3 | 46.4 ± 5.7 | 48.7 ± 5.3 | 47.7 ± 6.1 | 55.5 ± 6.0 | 48.4 ± 3.0 | 1.08 ± 0.16 | 1.03 ± 0.14 | 1.05 ± 0.16 | 0.91 ± 0.12 | 1.04 ± 0.11 |
| VRR_P_D_SAMECENTER | 54.5 ± 3.8 | 57.7 ± 4.2 | 53.4 ± 3.1 | 60.2 ± 5.4 | 69.5 ± 7.5 | 58.1 ± 9.9 | 0.94 ± 0.10 | 1.02 ± 0.09 | 0.91 ± 0.10 | 0.78 ± 0.10 | 0.94 ± 0.17 |
| VRR_S_F_SAMECENTER | 48.7 ± 3.3 | 44.2 ± 2.5 | 45.3 ± 2.7 | 45.7 ± 2.3 | 54.3 ± 6.9 | 44.6 ± 0.7 | 1.10 ± 0.10 | 1.07 ± 0.10 | 1.06 ± 0.09 | 0.90 ± 0.13 | 1.09 ± 0.08 |
| VRR_D_D_SAMECENTER | 108.7 ± 6.0 | 99.4 ± 1.7 | 98.2 ± 2.0 | 102.2 ± 9.6 | 102.1 ± 5.6 | 101.5 ± 5.5 | 1.09 ± 0.06 | 1.11 ± 0.07 | 1.06 ± 0.12 | 1.06 ± 0.08 | 1.07 ± 0.08 |
| VRR_F_P_SAMECENTER | 97.1 ± 11.6 | 87.6 ± 6.9 | 85.3 ± 2.4 | 85.1 ± 2.2 | 92.9 ± 8.6 | 84.9 ± 1.7 | 1.11 ± 0.16 | 1.14 ± 0.14 | 1.14 ± 0.14 | 1.04 ± 0.16 | 1.14 ± 0.14 |
| VRR_G_S_SAMECENTER | 60.6 ± 5.5 | 60.2 ± 3.3 | 60.3 ± 6.9 | 60.3 ± 5.9 | 85.5 ± 10.5 | 57.4 ± 4.2 | 1.01 ± 0.11 | 1.00 ± 0.15 | 1.00 ± 0.13 | 0.71 ± 0.11 | 1.06 ± 0.12 |
| VRR_P_F_SAMECENTER | 96.1 ± 9.7 | 94.2 ± 5.8 | 83.7 ± 2.2 | 83.1 ± 1.7 | 86.1 ± 4.2 | 84.7 ± 2.8 | 1.02 ± 0.12 | 1.15 ± 0.12 | 1.16 ± 0.12 | 1.12 ± 0.12 | 1.13 ± 0.12 |
| VRR_S_G_SAMECENTER | 59.4 ± 3.8 | 58.9 ± 1.8 | 55.0 ± 1.2 | 55.7 ± 1.8 | 81.2 ± 3.0 | 54.6 ± 1.7 | 1.01 ± 0.07 | 1.08 ± 0.07 | 1.07 ± 0.08 | 0.73 ± 0.05 | 1.09 ± 0.08 |
| VRR_D_F_SAMECENTER | 209.8 ± 4.8 | 202.7 ± 6.7 | 201.9 ± 5.9 | 182.1 ± 14.1 | 186.5 ± 15.0 | 186.9 ± 13.5 | 1.04 ± 0.04 | 1.04 ± 0.04 | 1.15 ± 0.09 | 1.12 ± 0.09 | 1.12 ± 0.09 |
| VRR_F_D_SAMECENTER | 210.7 ± 5.9 | 202.8 ± 7.6 | 203.4 ± 9.6 | 188.9 ± 23.9 | 188.3 ± 23.2 | 184.0 ± 22.3 | 1.04 ± 0.05 | 1.04 ± 0.06 | 1.12 ± 0.14 | 1.12 ± 0.14 | 1.14 ± 0.14 |
| VRR_G_P_SAMECENTER | 144.6 ± 2.3 | 141.3 ± 6.0 | 143.2 ± 7.2 | 167.2 ± 21.6 | 162.5 ± 27.5 | 164.5 ± 25.7 | 1.02 ± 0.05 | 1.01 ± 0.05 | 0.86 ± 0.11 | 0.89 ± 0.15 | 0.88 ± 0.14 |
| VRR_H_S_SAMECENTER | 109.0 ± 4.9 | 94.8 ± 7.5 | 98.3 ± 9.3 | 97.4 ± 9.1 | 131.3 ± 10.5 | 97.7 ± 5.3 | 1.15 ± 0.10 | 1.11 ± 0.12 | 1.12 ± 0.12 | 0.83 ± 0.08 | 1.12 ± 0.08 |
| VRR_P_G_SAMECENTER | 148.6 ± 9.0 | 141.5 ± 9.1 | 136.6 ± 4.6 | 160.3 ± 13.3 | 146.8 ± 15.5 | 154.2 ± 16.4 | 1.05 ± 0.09 | 1.09 ± 0.08 | 0.93 ± 0.10 | 1.01 ± 0.12 | 0.96 ± 0.12 |
| VRR_S_H_SAMECENTER | 114.6 ± 15.2 | 101.1 ± 13.6 | 105.1 ± 18.5 | 103.8 ± 17.8 | 136.4 ± 12.6 | 103.5 ± 11.7 | 1.13 ± 0.21 | 1.09 ± 0.24 | 1.10 ± 0.24 | 0.84 ± 0.14 | 1.11 ± 0.19 |
| VRR_D_G_SAMECENTER | 455.0 ± 4.5 | 414.0 ± 4.6 | 432.3 ± 6.3 | 392.3 ± 6.1 | 387.6 ± 8.8 | 386.9 ± 12.9 | 1.10 ± 0.02 | 1.05 ± 0.02 | 1.16 ± 0.02 | 1.17 ± 0.03 | 1.18 ± 0.04 |
| VRR_F_F_SAMECENTER | 566.4 ± 86.0 | 490.1 ± 8.6 | 486.6 ± 8.1 | 465.4 ± 8.0 | 460.8 ± 10.1 | 460.2 ± 7.3 | 1.16 ± 0.18 | 1.16 ± 0.18 | 1.22 ± 0.19 | 1.23 ± 0.19 | 1.23 ± 0.19 |
| VRR_G_D_SAMECENTER | 445.8 ± 5.3 | 425.8 ± 6.2 | 423.9 ± 5.6 | 402.6 ± 4.5 | 397.1 ± 6.9 | 396.8 ± 7.3 | 1.05 ± 0.02 | 1.05 ± 0.02 | 1.11 ± 0.02 | 1.12 ± 0.02 | 1.12 ± 0.02 |
| VRR_H_P_SAMECENTER | 303.8 ± 4.4 | 287.6 ± 3.6 | 300.8 ± 11.5 | 272.5 ± 3.8 | 271.9 ± 2.2 | 271.0 ± 5.5 | 1.06 ± 0.02 | 1.01 ± 0.04 | 1.11 ± 0.02 | 1.12 ± 0.02 | 1.12 ± 0.03 |
| VRR_I_S_SAMECENTER | 183.6 ± 4.8 | 175.6 ± 1.5 | 178.7 ± 2.3 | 174.6 ± 1.9 | 175.9 ± 2.0 | 177.0 ± 5.0 | 1.05 ± 0.03 | 1.03 ± 0.03 | 1.05 ± 0.03 | 1.04 ± 0.03 | 1.04 ± 0.04 |
| VRR_P_H_SAMECENTER | 313.1 ± 4.1 | 287.9 ± 3.2 | 301.2 ± 3.5 | 270.7 ± 3.0 | 273.4 ± 4.1 | 272.9 ± 2.1 | 1.09 ± 0.02 | 1.04 ± 0.02 | 1.16 ± 0.02 | 1.15 ± 0.02 | 1.15 ± 0.02 |
| VRR_S_I_SAMECENTER | 181.8 ± 5.1 | 177.6 ± 5.1 | 177.8 ± 3.5 | 175.7 ± 4.2 | 176.2 ± 5.1 | 176.3 ± 3.8 | 1.02 ± 0.04 | 1.02 ± 0.04 | 1.03 ± 0.04 | 1.03 ± 0.04 | 1.03 ± 0.04 |
| VRR_D_H_SAMECENTER | 812.1 ± 13.2 | 793.4 ± 15.0 | 775.5 ± 16.3 | 766.3 ± 10.1 | 773.6 ± 13.2 | 776.8 ± 13.6 | 1.02 ± 0.03 | 1.05 ± 0.03 | 1.06 ± 0.02 | 1.05 ± 0.02 | 1.05 ± 0.02 |
| VRR_F_G_SAMECENTER | 982.3 ± 17.2 | 941.8 ± 21.6 | 939.3 ± 18.2 | 893.1 ± 20.1 | 898.4 ± 12.3 | 892.0 ± 19.6 | 1.04 ± 0.03 | 1.05 ± 0.03 | 1.10 ± 0.03 | 1.09 ± 0.02 | 1.10 ± 0.03 |
| VRR_G_F_SAMECENTER | 982.3 ± 13.2 | 943.3 ± 12.1 | 932.5 ± 8.0 | 873.5 ± 14.0 | 878.8 ± 8.3 | 868.0 ± 21.7 | 1.04 ± 0.02 | 1.05 ± 0.02 | 1.12 ± 0.02 | 1.12 ± 0.02 | 1.13 ± 0.03 |
| VRR_H_D_SAMECENTER | 832.0 ± 8.1 | 796.6 ± 7.8 | 786.9 ± 4.3 | 757.9 ± 10.6 | 769.2 ± 4.6 | 775.9 ± 14.9 | 1.04 ± 0.01 | 1.06 ± 0.01 | 1.10 ± 0.02 | 1.08 ± 0.01 | 1.07 ± 0.02 |
| VRR_I_P_SAMECENTER | 532.1 ± 7.3 | 514.2 ± 5.4 | 506.6 ± 7.0 | 473.4 ± 7.4 | 469.5 ± 6.7 | 477.6 ± 5.7 | 1.03 ± 0.02 | 1.05 ± 0.02 | 1.12 ± 0.02 | 1.13 ± 0.02 | 1.11 ± 0.02 |
| VRR_J_S_SAMECENTER | 423.1 ± 25.2 | 431.6 ± 15.5 | 423.7 ± 20.8 | 330.3 ± 13.1 | 321.3 ± 13.1 | 321.0 ± 11.1 | 0.98 ± 0.07 | 1.00 ± 0.08 | 1.28 ± 0.09 | 1.32 ± 0.09 | 1.32 ± 0.09 |
| VRR_P_I_SAMECENTER | 541.8 ± 12.6 | 511.4 ± 7.7 | 517.8 ± 8.3 | 491.9 ± 36.2 | 493.8 ± 43.4 | 492.7 ± 47.9 | 1.06 ± 0.03 | 1.05 ± 0.03 | 1.10 ± 0.08 | 1.10 ± 0.10 | 1.10 ± 0.11 |
| VRR_S_J_SAMECENTER | 434.4 ± 26.8 | 430.4 ± 20.9 | 423.6 ± 20.5 | 340.6 ± 15.0 | 326.0 ± 16.8 | 327.5 ± 20.0 | 1.01 ± 0.08 | 1.03 ± 0.08 | 1.28 ± 0.10 | 1.33 ± 0.11 | 1.33 ± 0.12 |
| VRR_D_I_SAMECENTER | 1345.1 ± 18.5 | 1312.7 ± 17.5 | 1303.5 ± 16.2 | 1321.4 ± 27.9 | 1320.2 ± 26.7 | 1318.1 ± 21.3 | 1.02 ± 0.02 | 1.03 ± 0.02 | 1.02 ± 0.03 | 1.02 ± 0.02 | 1.02 ± 0.02 |
| VRR_F_H_SAMECENTER | 1598.8 ± 9.9 | 1508.8 ± 18.5 | 1551.6 ± 13.1 | 1658.7 ± 26.1 | 1653.1 ± 22.4 | 1658.6 ± 23.8 | 1.06 ± 0.01 | 1.03 ± 0.01 | 0.96 ± 0.02 | 0.97 ± 0.01 | 0.96 ± 0.02 |
| VRR_G_G_SAMECENTER | 1702.9 ± 32.2 | 1609.4 ± 21.2 | 1632.4 ± 23.9 | 1634.8 ± 22.4 | 1636.2 ± 20.5 | 1637.2 ± 19.3 | 1.06 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.02 |
| VRR_H_F_SAMECENTER | 1606.7 ± 18.7 | 1488.1 ± 25.5 | 1551.3 ± 22.1 | 1562.8 ± 25.9 | 1561.0 ± 28.5 | 1561.5 ± 19.6 | 1.08 ± 0.02 | 1.04 ± 0.02 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.03 ± 0.02 |
| VRR_I_D_SAMECENTER | 1355.1 ± 17.7 | 1320.1 ± 20.4 | 1307.2 ± 15.9 | 1293.8 ± 9.7 | 1301.1 ± 11.6 | 1303.5 ± 20.3 | 1.03 ± 0.02 | 1.04 ± 0.02 | 1.05 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.02 |
| VRR_J_P_SAMECENTER | 922.7 ± 9.6 | 902.2 ± 13.7 | 902.7 ± 13.6 | 878.6 ± 18.2 | 891.4 ± 27.9 | 896.6 ± 23.1 | 1.02 ± 0.02 | 1.02 ± 0.02 | 1.05 ± 0.02 | 1.04 ± 0.03 | 1.03 ± 0.03 |
| VRR_K_S_SAMECENTER | 716.3 ± 18.1 | 712.5 ± 34.6 | 569.6 ± 39.2 | 465.9 ± 3.2 | 464.4 ± 8.0 | 460.0 ± 6.0 | 1.01 ± 0.06 | 1.26 ± 0.09 | 1.54 ± 0.04 | 1.54 ± 0.05 | 1.56 ± 0.04 |
| VRR_P_J_SAMECENTER | 978.2 ± 8.7 | 945.8 ± 9.7 | 1000.2 ± 10.3 | 901.4 ± 14.0 | 896.9 ± 8.8 | 896.6 ± 8.2 | 1.03 ± 0.01 | 0.98 ± 0.01 | 1.09 ± 0.02 | 1.09 ± 0.01 | 1.09 ± 0.01 |
| VRR_S_K_SAMECENTER | 711.5 ± 10.9 | 705.4 ± 12.2 | 551.9 ± 6.7 | 466.2 ± 5.7 | 463.0 ± 5.4 | 462.2 ± 7.8 | 1.01 ± 0.02 | 1.29 ± 0.03 | 1.53 ± 0.03 | 1.54 ± 0.03 | 1.54 ± 0.04 |

### Per kernel: float, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 130.2 ± 7.4 | 106.4 ± 3.8 | 106.9 ± 5.2 | 106.7 ± 4.5 | 115.6 ± 4.5 | 114.9 ± 5.2 | 1.22 ± 0.08 | 1.22 ± 0.09 | 1.22 ± 0.09 | 1.13 ± 0.08 | 1.13 ± 0.08 |
| HRR_D_P | 237.9 ± 4.5 | 230.1 ± 3.8 | 220.1 ± 5.5 | 221.8 ± 6.1 | 211.4 ± 2.5 | 210.0 ± 5.8 | 1.03 ± 0.03 | 1.08 ± 0.03 | 1.07 ± 0.04 | 1.13 ± 0.03 | 1.13 ± 0.04 |
| HRR_P_D | 256.6 ± 17.6 | 230.2 ± 5.1 | 220.7 ± 6.1 | 220.8 ± 6.7 | 210.5 ± 2.3 | 210.8 ± 2.8 | 1.11 ± 0.08 | 1.16 ± 0.09 | 1.16 ± 0.09 | 1.22 ± 0.08 | 1.22 ± 0.09 |
| HRR_D_D | 889.3 ± 23.3 | 697.6 ± 18.9 | 579.0 ± 27.2 | 584.3 ± 42.5 | 476.5 ± 8.1 | 480.3 ± 6.7 | 1.27 ± 0.05 | 1.54 ± 0.08 | 1.52 ± 0.12 | 1.87 ± 0.06 | 1.85 ± 0.05 |
| HRR_F_P | 552.0 ± 24.1 | 533.3 ± 7.2 | 449.6 ± 6.7 | 452.8 ± 8.1 | 403.1 ± 6.4 | 409.3 ± 5.7 | 1.04 ± 0.05 | 1.23 ± 0.06 | 1.22 ± 0.06 | 1.37 ± 0.06 | 1.35 ± 0.06 |
| HRR_P_F | 559.0 ± 22.7 | 522.6 ± 7.8 | 437.4 ± 12.3 | 438.9 ± 12.5 | 415.1 ± 15.9 | 426.3 ± 14.3 | 1.07 ± 0.05 | 1.28 ± 0.06 | 1.27 ± 0.06 | 1.35 ± 0.08 | 1.31 ± 0.07 |
| HRR_D_F | 1542.2 ± 34.7 | 1605.1 ± 35.8 | 1295.7 ± 47.2 | 1323.4 ± 41.0 | 985.6 ± 22.8 | 1000.4 ± 31.8 | 0.96 ± 0.03 | 1.19 ± 0.05 | 1.17 ± 0.04 | 1.56 ± 0.05 | 1.54 ± 0.06 |
| HRR_F_D | 1480.8 ± 34.3 | 1592.9 ± 44.4 | 1276.0 ± 45.9 | 1302.4 ± 64.0 | 959.0 ± 10.0 | 968.2 ± 11.6 | 0.93 ± 0.03 | 1.16 ± 0.05 | 1.14 ± 0.06 | 1.54 ± 0.04 | 1.53 ± 0.04 |
| HRR_G_P | 1204.9 ± 13.8 | 1239.1 ± 15.7 | 883.9 ± 14.3 | 874.6 ± 14.9 | 719.1 ± 4.8 | 718.7 ± 5.7 | 0.97 ± 0.02 | 1.36 ± 0.03 | 1.38 ± 0.03 | 1.68 ± 0.02 | 1.68 ± 0.02 |
| HRR_P_G | 1162.8 ± 35.6 | 1188.4 ± 19.0 | 859.5 ± 9.4 | 846.4 ± 13.7 | 739.3 ± 5.7 | 738.8 ± 6.1 | 0.98 ± 0.03 | 1.35 ± 0.04 | 1.37 ± 0.05 | 1.57 ± 0.05 | 1.57 ± 0.05 |
| HRR_D_G | 3066.3 ± 193.9 | 2730.5 ± 45.1 | 2210.5 ± 45.9 | 1991.7 ± 27.8 | 1718.6 ± 44.9 | 1718.6 ± 33.0 | 1.12 ± 0.07 | 1.39 ± 0.09 | 1.54 ± 0.10 | 1.78 ± 0.12 | 1.78 ± 0.12 |
| HRR_F_F | 3293.6 ± 57.1 | 3116.3 ± 34.8 | 2489.1 ± 61.8 | 2228.1 ± 48.5 | 1916.4 ± 29.5 | 1928.2 ± 45.5 | 1.06 ± 0.02 | 1.32 ± 0.04 | 1.48 ± 0.04 | 1.72 ± 0.04 | 1.71 ± 0.05 |
| HRR_G_D | 2854.9 ± 40.6 | 2711.8 ± 35.5 | 2131.3 ± 32.1 | 1940.1 ± 67.8 | 1713.0 ± 17.1 | 1701.2 ± 25.6 | 1.05 ± 0.02 | 1.34 ± 0.03 | 1.47 ± 0.06 | 1.67 ± 0.03 | 1.68 ± 0.03 |
| HRR_H_P | 2241.0 ± 96.5 | 2198.2 ± 38.2 | 1602.8 ± 24.1 | 1504.1 ± 32.6 | 1227.9 ± 25.5 | 1229.4 ± 29.9 | 1.02 ± 0.05 | 1.40 ± 0.06 | 1.49 ± 0.07 | 1.83 ± 0.09 | 1.82 ± 0.09 |
| HRR_P_H | 2223.6 ± 33.2 | 2193.0 ± 36.0 | 1599.5 ± 28.6 | 1511.7 ± 56.6 | 1341.6 ± 45.7 | 1342.5 ± 38.7 | 1.01 ± 0.02 | 1.39 ± 0.03 | 1.47 ± 0.06 | 1.66 ± 0.06 | 1.66 ± 0.05 |
| HRR_D_H | 4893.0 ± 78.1 | 4539.4 ± 46.7 | 3593.8 ± 51.1 | 3505.2 ± 32.6 | 3223.5 ± 24.6 | 3222.5 ± 24.9 | 1.08 ± 0.02 | 1.36 ± 0.03 | 1.40 ± 0.03 | 1.52 ± 0.03 | 1.52 ± 0.03 |
| HRR_F_G | 8163.9 ± 420.7 | 6360.5 ± 886.9 | 4796.7 ± 84.2 | 4486.1 ± 53.4 | 4028.5 ± 15.5 | 4041.9 ± 26.8 | 1.28 ± 0.19 | 1.70 ± 0.09 | 1.82 ± 0.10 | 2.03 ± 0.10 | 2.02 ± 0.10 |
| HRR_G_F | 8296.6 ± 311.1 | 5747.7 ± 142.6 | 4510.2 ± 58.2 | 4172.4 ± 69.0 | 3877.8 ± 633.0 | 3591.6 ± 40.8 | 1.44 ± 0.06 | 1.84 ± 0.07 | 1.99 ± 0.08 | 2.14 ± 0.36 | 2.31 ± 0.09 |
| HRR_H_D | 4682.5 ± 48.2 | 4508.6 ± 105.5 | 3396.3 ± 73.7 | 3247.2 ± 62.3 | 2989.8 ± 48.8 | 3001.5 ± 80.9 | 1.04 ± 0.03 | 1.38 ± 0.03 | 1.44 ± 0.03 | 1.57 ± 0.03 | 1.56 ± 0.05 |
| HRR_I_P | 3758.1 ± 57.2 | 3689.6 ± 50.0 | 2500.9 ± 24.0 | 2263.7 ± 61.8 | 1925.4 ± 50.2 | 1923.8 ± 36.0 | 1.02 ± 0.02 | 1.50 ± 0.03 | 1.66 ± 0.05 | 1.95 ± 0.06 | 1.95 ± 0.05 |
| HRR_P_I | 3723.8 ± 23.7 | 3598.4 ± 31.0 | 2445.8 ± 15.7 | 2252.9 ± 17.7 | 2234.8 ± 274.1 | 2145.8 ± 15.7 | 1.03 ± 0.01 | 1.52 ± 0.01 | 1.65 ± 0.02 | 1.67 ± 0.20 | 1.74 ± 0.02 |
| HRR_D_I | 10940.5 ± 184.3 | 8344.4 ± 66.8 | 6153.5 ± 40.7 | 5904.7 ± 45.9 | 4888.8 ± 23.5 | 5188.0 ± 676.5 | 1.31 ± 0.02 | 1.78 ± 0.03 | 1.85 ± 0.03 | 2.24 ± 0.04 | 2.11 ± 0.28 |
| HRR_F_H | 12180.9 ± 126.4 | 9880.4 ± 1466.9 | 6899.8 ± 67.4 | 6611.5 ± 125.5 | 6230.3 ± 84.6 | 6241.0 ± 105.7 | 1.23 ± 0.18 | 1.77 ± 0.03 | 1.84 ± 0.04 | 1.96 ± 0.03 | 1.95 ± 0.04 |
| HRR_G_G | 15669.4 ± 3619.9 | 10042.9 ± 125.3 | 8384.8 ± 67.7 | 8050.5 ± 247.8 | 7547.8 ± 488.3 | 7365.9 ± 49.6 | 1.56 ± 0.36 | 1.87 ± 0.43 | 1.95 ± 0.45 | 2.08 ± 0.50 | 2.13 ± 0.49 |
| HRR_H_F | 12252.2 ± 157.1 | 9157.5 ± 266.9 | 6696.9 ± 69.8 | 6375.1 ± 48.2 | 6289.0 ± 348.2 | 6186.4 ± 89.4 | 1.34 ± 0.04 | 1.83 ± 0.03 | 1.92 ± 0.03 | 1.95 ± 0.11 | 1.98 ± 0.04 |
| HRR_I_D | 11130.9 ± 57.9 | 7716.9 ± 95.8 | 5964.5 ± 357.4 | 5658.0 ± 308.0 | 4500.5 ± 41.4 | 5406.3 ± 1310.5 | 1.44 ± 0.02 | 1.87 ± 0.11 | 1.97 ± 0.11 | 2.47 ± 0.03 | 2.06 ± 0.50 |
| HRR_J_P | 6008.4 ± 80.1 | 6096.4 ± 108.5 | 3822.3 ± 354.1 | 3472.2 ± 42.5 | 3306.6 ± 33.0 | 3418.7 ± 249.0 | 0.99 ± 0.02 | 1.57 ± 0.15 | 1.73 ± 0.03 | 1.82 ± 0.03 | 1.76 ± 0.13 |
| HRR_P_J | 6003.9 ± 97.3 | 5930.9 ± 55.1 | 3620.8 ± 31.4 | 3519.6 ± 26.4 | 3319.7 ± 103.8 | 3277.7 ± 46.0 | 1.01 ± 0.02 | 1.66 ± 0.03 | 1.71 ± 0.03 | 1.81 ± 0.06 | 1.83 ± 0.04 |
| HRR_P_P_SAMECENTER | 92.3 ± 5.4 | 91.3 ± 5.7 | 90.6 ± 4.3 | 90.2 ± 4.2 | 106.7 ± 5.2 | 109.2 ± 5.9 | 1.01 ± 0.09 | 1.02 ± 0.08 | 1.02 ± 0.08 | 0.87 ± 0.07 | 0.85 ± 0.07 |
| HRR_D_P_SAMECENTER | 154.5 ± 7.0 | 149.8 ± 5.1 | 154.3 ± 6.0 | 155.9 ± 5.3 | 142.0 ± 3.6 | 141.7 ± 6.0 | 1.03 ± 0.06 | 1.00 ± 0.06 | 0.99 ± 0.06 | 1.09 ± 0.06 | 1.09 ± 0.07 |
| HRR_P_D_SAMECENTER | 155.4 ± 5.1 | 156.9 ± 10.4 | 151.9 ± 6.5 | 150.9 ± 5.1 | 141.8 ± 5.7 | 140.0 ± 5.9 | 0.99 ± 0.07 | 1.02 ± 0.05 | 1.03 ± 0.05 | 1.10 ± 0.06 | 1.11 ± 0.06 |
| HRR_D_D_SAMECENTER | 233.7 ± 3.9 | 230.1 ± 10.3 | 235.3 ± 9.9 | 235.4 ± 11.0 | 224.4 ± 4.8 | 221.5 ± 5.8 | 1.02 ± 0.05 | 0.99 ± 0.04 | 0.99 ± 0.05 | 1.04 ± 0.03 | 1.05 ± 0.03 |
| HRR_F_P_SAMECENTER | 224.1 ± 7.0 | 210.7 ± 4.8 | 225.4 ± 8.7 | 222.9 ± 7.8 | 209.9 ± 8.5 | 211.1 ± 7.2 | 1.06 ± 0.04 | 0.99 ± 0.05 | 1.01 ± 0.05 | 1.07 ± 0.05 | 1.06 ± 0.05 |
| HRR_P_F_SAMECENTER | 226.7 ± 8.6 | 214.9 ± 6.5 | 225.7 ± 10.4 | 227.7 ± 13.5 | 210.8 ± 5.0 | 207.0 ± 4.7 | 1.05 ± 0.05 | 1.00 ± 0.06 | 1.00 ± 0.07 | 1.08 ± 0.05 | 1.10 ± 0.05 |
| HRR_D_F_SAMECENTER | 441.9 ± 21.2 | 434.7 ± 17.3 | 421.4 ± 14.8 | 423.9 ± 13.9 | 384.4 ± 4.5 | 384.0 ± 8.8 | 1.02 ± 0.06 | 1.05 ± 0.06 | 1.04 ± 0.06 | 1.15 ± 0.06 | 1.15 ± 0.06 |
| HRR_F_D_SAMECENTER | 436.2 ± 9.9 | 420.4 ± 9.6 | 411.1 ± 8.1 | 413.8 ± 12.7 | 383.7 ± 8.4 | 384.2 ± 14.1 | 1.04 ± 0.03 | 1.06 ± 0.03 | 1.05 ± 0.04 | 1.14 ± 0.04 | 1.14 ± 0.05 |
| HRR_G_P_SAMECENTER | 371.5 ± 15.4 | 371.0 ± 10.5 | 400.2 ± 61.8 | 376.1 ± 10.6 | 338.4 ± 8.8 | 338.4 ± 10.1 | 1.00 ± 0.05 | 0.93 ± 0.15 | 0.99 ± 0.05 | 1.10 ± 0.05 | 1.10 ± 0.06 |
| HRR_P_G_SAMECENTER | 363.6 ± 14.4 | 367.1 ± 13.8 | 372.6 ± 13.3 | 376.7 ± 12.2 | 331.1 ± 4.9 | 333.9 ± 6.7 | 0.99 ± 0.05 | 0.98 ± 0.05 | 0.97 ± 0.05 | 1.10 ± 0.05 | 1.09 ± 0.05 |
| HRR_D_G_SAMECENTER | 794.0 ± 8.0 | 801.7 ± 10.9 | 811.9 ± 13.7 | 789.9 ± 8.6 | 758.3 ± 8.8 | 755.9 ± 7.6 | 0.99 ± 0.02 | 0.98 ± 0.02 | 1.01 ± 0.01 | 1.05 ± 0.02 | 1.05 ± 0.01 |
| HRR_F_F_SAMECENTER | 872.0 ± 46.2 | 854.0 ± 17.8 | 860.0 ± 15.3 | 844.2 ± 18.4 | 821.1 ± 15.9 | 820.4 ± 18.8 | 1.02 ± 0.06 | 1.01 ± 0.06 | 1.03 ± 0.06 | 1.06 ± 0.06 | 1.06 ± 0.06 |
| HRR_G_D_SAMECENTER | 809.4 ± 20.6 | 797.6 ± 13.0 | 809.6 ± 27.7 | 793.1 ± 10.3 | 751.9 ± 8.8 | 748.9 ± 4.7 | 1.01 ± 0.03 | 1.00 ± 0.04 | 1.02 ± 0.03 | 1.08 ± 0.03 | 1.08 ± 0.03 |
| HRR_H_P_SAMECENTER | 642.6 ± 15.5 | 643.6 ± 17.4 | 645.4 ± 16.9 | 641.3 ± 18.2 | 576.3 ± 8.9 | 578.6 ± 5.9 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.12 ± 0.03 | 1.11 ± 0.03 |
| HRR_P_H_SAMECENTER | 628.5 ± 9.0 | 637.9 ± 24.6 | 636.0 ± 11.2 | 623.2 ± 10.1 | 575.0 ± 7.2 | 573.0 ± 5.6 | 0.99 ± 0.04 | 0.99 ± 0.02 | 1.01 ± 0.02 | 1.09 ± 0.02 | 1.10 ± 0.02 |
| HRR_D_H_SAMECENTER | 1443.1 ± 39.4 | 1457.1 ± 24.1 | 1465.7 ± 25.8 | 1385.0 ± 61.1 | 1261.7 ± 17.0 | 1264.1 ± 16.5 | 0.99 ± 0.03 | 0.98 ± 0.03 | 1.04 ± 0.05 | 1.14 ± 0.03 | 1.14 ± 0.03 |
| HRR_F_G_SAMECENTER | 1560.1 ± 28.4 | 1601.7 ± 12.9 | 1595.8 ± 26.5 | 1398.3 ± 27.3 | 1661.9 ± 10.7 | 1665.1 ± 20.0 | 0.97 ± 0.02 | 0.98 ± 0.02 | 1.12 ± 0.03 | 0.94 ± 0.02 | 0.94 ± 0.02 |
| HRR_G_F_SAMECENTER | 1569.7 ± 39.8 | 1597.7 ± 36.5 | 1613.6 ± 49.3 | 1419.8 ± 19.7 | 1603.7 ± 23.0 | 1593.1 ± 16.9 | 0.98 ± 0.03 | 0.97 ± 0.04 | 1.11 ± 0.03 | 0.98 ± 0.03 | 0.99 ± 0.03 |
| HRR_H_D_SAMECENTER | 1441.3 ± 8.4 | 1446.3 ± 19.4 | 1446.5 ± 23.1 | 1317.5 ± 47.3 | 1266.8 ± 23.7 | 1265.3 ± 25.6 | 1.00 ± 0.01 | 1.00 ± 0.02 | 1.09 ± 0.04 | 1.14 ± 0.02 | 1.14 ± 0.02 |
| HRR_I_P_SAMECENTER | 1239.9 ± 34.1 | 1259.4 ± 27.7 | 1278.4 ± 19.3 | 1146.5 ± 40.8 | 962.5 ± 16.2 | 970.9 ± 17.5 | 0.98 ± 0.03 | 0.97 ± 0.03 | 1.08 ± 0.05 | 1.29 ± 0.04 | 1.28 ± 0.04 |
| HRR_P_I_SAMECENTER | 1246.0 ± 54.1 | 1244.4 ± 42.9 | 1254.2 ± 33.7 | 1138.6 ± 33.3 | 963.0 ± 14.5 | 966.1 ± 16.9 | 1.00 ± 0.06 | 0.99 ± 0.05 | 1.09 ± 0.06 | 1.29 ± 0.06 | 1.29 ± 0.06 |
| HRR_D_I_SAMECENTER | 2301.4 ± 171.7 | 2244.2 ± 22.5 | 1993.8 ± 23.2 | 1813.6 ± 15.4 | 1852.6 ± 25.7 | 1863.8 ± 39.9 | 1.03 ± 0.08 | 1.15 ± 0.09 | 1.27 ± 0.10 | 1.24 ± 0.09 | 1.23 ± 0.10 |
| HRR_F_H_SAMECENTER | 3413.8 ± 123.6 | 3375.1 ± 174.2 | 2702.7 ± 69.9 | 2436.9 ± 28.9 | 2147.6 ± 136.3 | 2289.4 ± 258.2 | 1.01 ± 0.06 | 1.26 ± 0.06 | 1.40 ± 0.05 | 1.59 ± 0.12 | 1.49 ± 0.18 |
| HRR_G_G_SAMECENTER | 3465.1 ± 225.0 | 3238.0 ± 67.2 | 2731.7 ± 44.8 | 2551.4 ± 35.7 | 2154.4 ± 95.0 | 2162.7 ± 101.6 | 1.07 ± 0.07 | 1.27 ± 0.08 | 1.36 ± 0.09 | 1.61 ± 0.13 | 1.60 ± 0.13 |
| HRR_H_F_SAMECENTER | 3097.7 ± 82.7 | 3040.6 ± 188.2 | 2703.0 ± 64.9 | 2426.8 ± 8.6 | 2098.9 ± 121.1 | 2096.8 ± 133.6 | 1.02 ± 0.07 | 1.15 ± 0.04 | 1.28 ± 0.03 | 1.48 ± 0.09 | 1.48 ± 0.10 |
| HRR_I_D_SAMECENTER | 2245.3 ± 33.8 | 2242.2 ± 37.9 | 2009.6 ± 30.9 | 1807.8 ± 21.2 | 1848.7 ± 28.7 | 1850.3 ± 32.6 | 1.00 ± 0.02 | 1.12 ± 0.02 | 1.24 ± 0.02 | 1.21 ± 0.03 | 1.21 ± 0.03 |
| HRR_J_P_SAMECENTER | 1887.4 ± 22.1 | 1947.9 ± 49.5 | 1667.0 ± 26.9 | 1526.6 ± 21.0 | 1485.9 ± 7.6 | 1484.7 ± 10.8 | 0.97 ± 0.03 | 1.13 ± 0.02 | 1.24 ± 0.02 | 1.27 ± 0.02 | 1.27 ± 0.02 |
| HRR_P_J_SAMECENTER | 1915.8 ± 16.8 | 1920.3 ± 30.1 | 1672.8 ± 12.6 | 1515.0 ± 16.8 | 1484.6 ± 16.4 | 1488.8 ± 25.6 | 1.00 ± 0.02 | 1.15 ± 0.01 | 1.26 ± 0.02 | 1.29 ± 0.02 | 1.29 ± 0.02 |
| VRR_P_S | 53.5 ± 4.4 | 50.4 ± 4.1 | 50.5 ± 3.4 | 50.2 ± 3.1 | 53.6 ± 4.6 | 50.3 ± 2.9 | 1.06 ± 0.12 | 1.06 ± 0.11 | 1.06 ± 0.11 | 1.00 ± 0.12 | 1.06 ± 0.11 |
| VRR_S_P | 56.7 ± 0.8 | 52.4 ± 0.6 | 53.5 ± 1.7 | 52.5 ± 0.7 | 56.6 ± 0.8 | 52.7 ± 0.7 | 1.08 ± 0.02 | 1.06 ± 0.04 | 1.08 ± 0.02 | 1.00 ± 0.02 | 1.08 ± 0.02 |
| VRR_D_S | 72.4 ± 7.1 | 70.2 ± 5.8 | 70.4 ± 6.7 | 68.1 ± 7.1 | 76.7 ± 6.4 | 69.0 ± 7.2 | 1.03 ± 0.13 | 1.03 ± 0.14 | 1.06 ± 0.15 | 0.94 ± 0.12 | 1.05 ± 0.15 |
| VRR_P_P | 107.7 ± 5.8 | 88.7 ± 4.6 | 88.9 ± 6.1 | 88.5 ± 6.5 | 105.8 ± 4.4 | 89.5 ± 5.0 | 1.21 ± 0.09 | 1.21 ± 0.11 | 1.22 ± 0.11 | 1.02 ± 0.07 | 1.20 ± 0.09 |
| VRR_S_D | 72.9 ± 5.2 | 73.0 ± 4.2 | 71.9 ± 5.6 | 69.9 ± 5.8 | 77.3 ± 6.5 | 71.1 ± 6.6 | 1.00 ± 0.09 | 1.01 ± 0.11 | 1.04 ± 0.11 | 0.94 ± 0.10 | 1.03 ± 0.12 |
| VRR_D_P | 303.0 ± 7.4 | 211.4 ± 5.5 | 201.7 ± 7.3 | 203.6 ± 9.4 | 228.6 ± 9.7 | 203.2 ± 7.8 | 1.43 ± 0.05 | 1.50 ± 0.07 | 1.49 ± 0.08 | 1.33 ± 0.06 | 1.49 ± 0.07 |
| VRR_F_S | 160.2 ± 1.1 | 162.5 ± 1.7 | 143.1 ± 1.3 | 142.9 ± 1.9 | 142.9 ± 1.6 | 142.1 ± 1.0 | 0.99 ± 0.01 | 1.12 ± 0.01 | 1.12 ± 0.02 | 1.12 ± 0.01 | 1.13 ± 0.01 |
| VRR_P_D | 278.1 ± 7.6 | 209.6 ± 6.4 | 213.5 ± 5.3 | 210.4 ± 4.9 | 230.8 ± 16.2 | 214.0 ± 3.9 | 1.33 ± 0.05 | 1.30 ± 0.05 | 1.32 ± 0.05 | 1.20 ± 0.09 | 1.30 ± 0.04 |
| VRR_S_F | 160.3 ± 1.9 | 162.0 ± 0.7 | 145.4 ± 3.5 | 146.6 ± 4.4 | 143.1 ± 1.2 | 140.6 ± 0.4 | 0.99 ± 0.01 | 1.10 ± 0.03 | 1.09 ± 0.04 | 1.12 ± 0.02 | 1.14 ± 0.01 |
| VRR_D_D | 1213.0 ± 58.1 | 900.1 ± 39.3 | 675.1 ± 34.6 | 604.7 ± 40.2 | 589.2 ± 41.4 | 595.1 ± 38.0 | 1.35 ± 0.09 | 1.80 ± 0.13 | 2.01 ± 0.16 | 2.06 ± 0.18 | 2.04 ± 0.16 |
| VRR_F_P | 978.8 ± 26.8 | 501.3 ± 9.2 | 425.2 ± 7.6 | 407.2 ± 9.3 | 402.9 ± 8.7 | 405.9 ± 8.9 | 1.95 ± 0.06 | 2.30 ± 0.08 | 2.40 ± 0.09 | 2.43 ± 0.08 | 2.41 ± 0.08 |
| VRR_G_S | 353.6 ± 2.4 | 367.6 ± 3.9 | 278.5 ± 2.4 | 279.2 ± 3.1 | 289.5 ± 6.1 | 283.9 ± 0.9 | 0.96 ± 0.01 | 1.27 ± 0.01 | 1.27 ± 0.02 | 1.22 ± 0.03 | 1.25 ± 0.01 |
| VRR_P_F | 862.8 ± 34.5 | 548.8 ± 23.1 | 501.7 ± 13.0 | 464.6 ± 25.4 | 456.1 ± 17.6 | 458.2 ± 22.4 | 1.57 ± 0.09 | 1.72 ± 0.08 | 1.86 ± 0.13 | 1.89 ± 0.11 | 1.88 ± 0.12 |
| VRR_S_G | 356.2 ± 3.8 | 365.9 ± 2.6 | 280.0 ± 1.9 | 279.9 ± 1.5 | 286.6 ± 1.3 | 283.1 ± 3.8 | 0.97 ± 0.01 | 1.27 ± 0.02 | 1.27 ± 0.02 | 1.24 ± 0.01 | 1.26 ± 0.02 |
| VRR_D_F | 3054.2 ± 50.7 | 1773.5 ± 56.9 | 1416.8 ± 49.6 | 1414.7 ± 44.0 | 1363.9 ± 81.5 | 1343.2 ± 32.4 | 1.72 ± 0.06 | 2.16 ± 0.08 | 2.16 ± 0.08 | 2.24 ± 0.14 | 2.27 ± 0.07 |
| VRR_F_D | 3339.0 ± 20.6 | 1835.3 ± 44.5 | 1261.5 ± 26.7 | 1139.6 ± 15.3 | 1100.0 ± 9.1 | 1098.0 ± 10.2 | 1.82 ± 0.05 | 2.65 ± 0.06 | 2.93 ± 0.04 | 3.04 ± 0.03 | 3.04 ± 0.03 |
| VRR_G_P | 2418.9 ± 33.3 | 1145.6 ± 24.9 | 837.7 ± 16.0 | 751.8 ± 8.2 | 753.0 ± 4.5 | 750.9 ± 5.3 | 2.11 ± 0.05 | 2.89 ± 0.07 | 3.22 ± 0.06 | 3.21 ± 0.05 | 3.22 ± 0.05 |
| VRR_H_S | 786.7 ± 46.6 | 766.4 ± 10.6 | 537.0 ± 8.0 | 542.1 ± 10.1 | 540.3 ± 15.1 | 543.2 ± 10.2 | 1.03 ± 0.06 | 1.46 ± 0.09 | 1.45 ± 0.09 | 1.46 ± 0.10 | 1.45 ± 0.09 |
| VRR_P_G | 1965.5 ± 64.4 | 1219.8 ± 70.6 | 1088.6 ± 58.2 | 992.1 ± 31.1 | 993.8 ± 34.6 | 990.6 ± 34.6 | 1.61 ± 0.11 | 1.81 ± 0.11 | 1.98 ± 0.09 | 1.98 ± 0.09 | 1.98 ± 0.09 |
| VRR_S_H | 786.2 ± 22.2 | 766.6 ± 5.2 | 535.4 ± 4.2 | 541.1 ± 4.5 | 530.5 ± 1.4 | 535.2 ± 4.5 | 1.03 ± 0.03 | 1.47 ± 0.04 | 1.45 ± 0.04 | 1.48 ± 0.04 | 1.47 ± 0.04 |
| VRR_D_G | 7158.9 ± 2428.0 | 3345.6 ± 64.8 | 2958.5 ± 25.0 | 2954.4 ± 77.8 | 2972.9 ± 92.2 | 2937.6 ± 76.9 | 2.14 ± 0.73 | 2.42 ± 0.82 | 2.42 ± 0.82 | 2.41 ± 0.82 | 2.44 ± 0.83 |
| VRR_F_F | 8156.8 ± 206.2 | 4662.3 ± 42.0 | 2639.0 ± 11.4 | 2754.2 ± 177.3 | 2739.8 ± 126.5 | 2728.5 ± 65.5 | 1.75 ± 0.05 | 3.09 ± 0.08 | 2.96 ± 0.20 | 2.98 ± 0.16 | 2.99 ± 0.10 |
| VRR_G_D | 7988.1 ± 446.6 | 3291.4 ± 48.5 | 2204.6 ± 37.9 | 2114.6 ± 26.5 | 2171.9 ± 296.3 | 2076.4 ± 39.2 | 2.43 ± 0.14 | 3.62 ± 0.21 | 3.78 ± 0.22 | 3.68 ± 0.54 | 3.85 ± 0.23 |
| VRR_H_P | 6191.5 ± 2527.3 | 2119.9 ± 33.4 | 1421.6 ± 26.1 | 1206.0 ± 14.7 | 1189.1 ± 7.8 | 1197.4 ± 11.0 | 2.92 ± 1.19 | 4.36 ± 1.78 | 5.13 ± 2.10 | 5.21 ± 2.13 | 5.17 ± 2.11 |
| VRR_I_S | 1508.1 ± 19.9 | 1482.1 ± 24.3 | 927.1 ± 5.6 | 851.4 ± 6.7 | 858.5 ± 5.5 | 856.1 ± 6.0 | 1.02 ± 0.02 | 1.63 ± 0.02 | 1.77 ± 0.03 | 1.76 ± 0.03 | 1.76 ± 0.03 |
| VRR_P_H | 3786.6 ± 95.0 | 2104.1 ± 44.9 | 1826.2 ± 37.9 | 1629.7 ± 29.9 | 1623.9 ± 29.0 | 1665.6 ± 86.4 | 1.80 ± 0.06 | 2.07 ± 0.07 | 2.32 ± 0.07 | 2.33 ± 0.07 | 2.27 ± 0.13 |
| VRR_S_I | 1542.0 ± 20.5 | 1508.8 ± 16.3 | 932.8 ± 4.8 | 851.3 ± 4.4 | 863.2 ± 7.8 | 858.8 ± 3.4 | 1.02 ± 0.02 | 1.65 ± 0.02 | 1.81 ± 0.03 | 1.79 ± 0.03 | 1.80 ± 0.02 |
| VRR_D_H | 13417.0 ± 87.9 | 5033.8 ± 84.6 | 5093.0 ± 51.3 | 5054.9 ± 73.4 | 5041.8 ± 82.2 | 5048.6 ± 61.9 | 2.67 ± 0.05 | 2.63 ± 0.03 | 2.65 ± 0.04 | 2.66 ± 0.05 | 2.66 ± 0.04 |
| VRR_F_G | 19745.3 ± 420.3 | 10129.0 ± 361.2 | 5048.8 ± 85.8 | 5025.6 ± 275.7 | 5072.2 ± 193.8 | 5063.1 ± 338.3 | 1.95 ± 0.08 | 3.91 ± 0.11 | 3.93 ± 0.23 | 3.89 ± 0.17 | 3.90 ± 0.27 |
| VRR_G_F | 23599.0 ± 55.4 | 10668.3 ± 40.7 | 4209.0 ± 69.4 | 4157.8 ± 53.5 | 4142.1 ± 45.3 | 4138.5 ± 47.9 | 2.21 ± 0.01 | 5.61 ± 0.09 | 5.68 ± 0.07 | 5.70 ± 0.06 | 5.70 ± 0.07 |
| VRR_H_D | 20088.9 ± 158.5 | 5167.9 ± 136.9 | 3457.3 ± 56.4 | 3264.1 ± 74.0 | 3233.2 ± 35.2 | 3265.1 ± 86.7 | 3.89 ± 0.11 | 5.81 ± 0.11 | 6.15 ± 0.15 | 6.21 ± 0.08 | 6.15 ± 0.17 |
| VRR_I_P | 12173.0 ± 28.2 | 3611.8 ± 35.4 | 2292.9 ± 34.3 | 2019.1 ± 18.8 | 1978.6 ± 35.0 | 1991.1 ± 35.1 | 3.37 ± 0.03 | 5.31 ± 0.08 | 6.03 ± 0.06 | 6.15 ± 0.11 | 6.11 ± 0.11 |
| VRR_J_S | 2813.0 ± 19.2 | 2738.9 ± 30.8 | 1566.3 ± 31.1 | 1342.7 ± 5.5 | 1345.0 ± 2.8 | 1349.4 ± 3.2 | 1.03 ± 0.01 | 1.80 ± 0.04 | 2.10 ± 0.02 | 2.09 ± 0.01 | 2.08 ± 0.02 |
| VRR_P_I | 7323.8 ± 1339.3 | 3789.5 ± 116.8 | 2845.2 ± 50.0 | 2567.4 ± 16.2 | 2552.6 ± 23.1 | 2552.9 ± 20.1 | 1.93 ± 0.36 | 2.57 ± 0.47 | 2.85 ± 0.52 | 2.87 ± 0.53 | 2.87 ± 0.53 |
| VRR_S_J | 2904.1 ± 51.6 | 2862.1 ± 45.8 | 1568.5 ± 18.5 | 1356.7 ± 7.3 | 1349.1 ± 7.4 | 1351.9 ± 8.3 | 1.01 ± 0.02 | 1.85 ± 0.04 | 2.14 ± 0.04 | 2.15 ± 0.04 | 2.15 ± 0.04 |
| VRR_D_I | 24846.3 ± 54.1 | 8542.1 ± 385.1 | 7643.6 ± 260.0 | 7582.5 ± 35.9 | 9657.6 ± 4369.8 | 7750.2 ± 425.6 | 2.91 ± 0.13 | 3.25 ± 0.11 | 3.28 ± 0.02 | 2.57 ± 1.16 | 3.21 ± 0.18 |
| VRR_F_H | 38610.5 ± 752.3 | 16399.7 ± 439.3 | 9613.5 ± 145.8 | 9652.4 ± 331.4 | 10015.3 ± 67.0 | 10412.8 ± 971.0 | 2.35 ± 0.08 | 4.02 ± 0.10 | 4.00 ± 0.16 | 3.86 ± 0.08 | 3.71 ± 0.35 |
| VRR_G_G | 45348.8 ± 95.3 | 26272.2 ± 1018.4 | 8047.4 ± 122.0 | 9213.9 ± 2861.9 | 7729.5 ± 68.0 | 7737.5 ± 80.8 | 1.73 ± 0.07 | 5.64 ± 0.09 | 4.92 ± 1.53 | 5.87 ± 0.05 | 5.86 ± 0.06 |
| VRR_H_F | 44251.6 ± 206.8 | 17197.2 ± 1611.0 | 6497.6 ± 85.7 | 6311.7 ± 84.6 | 6787.4 ± 1210.1 | 6277.7 ± 81.0 | 2.57 ± 0.24 | 6.81 ± 0.10 | 7.01 ± 0.10 | 6.52 ± 1.16 | 7.05 ± 0.10 |
| VRR_I_D | 37745.5 ± 56.7 | 10312.5 ± 3987.1 | 5035.7 ± 52.9 | 4619.0 ± 190.7 | 4713.4 ± 331.5 | 4546.0 ± 42.8 | 3.66 ± 1.42 | 7.50 ± 0.08 | 8.17 ± 0.34 | 8.01 ± 0.56 | 8.30 ± 0.08 |
| VRR_J_P | 20633.5 ± 37.8 | 5749.3 ± 48.2 | 3462.4 ± 31.3 | 3006.4 ± 22.6 | 2949.9 ± 38.2 | 2952.0 ± 38.2 | 3.59 ± 0.03 | 5.96 ± 0.05 | 6.86 ± 0.05 | 6.99 ± 0.09 | 6.99 ± 0.09 |
| VRR_K_S | 4569.6 ± 63.7 | 4467.2 ± 46.8 | 2203.4 ± 22.9 | 2009.8 ± 56.8 | 1978.6 ± 11.6 | 1974.9 ± 17.1 | 1.02 ± 0.02 | 2.07 ± 0.04 | 2.27 ± 0.07 | 2.31 ± 0.03 | 2.31 ± 0.04 |
| VRR_P_J | 13563.9 ± 34.7 | 5890.3 ± 53.9 | 4217.6 ± 580.2 | 3676.8 ± 96.5 | 3660.8 ± 74.5 | 3761.9 ± 167.1 | 2.30 ± 0.02 | 3.22 ± 0.44 | 3.69 ± 0.10 | 3.71 ± 0.08 | 3.61 ± 0.16 |
| VRR_S_K | 4571.8 ± 93.6 | 4376.4 ± 21.8 | 2363.2 ± 154.3 | 1987.7 ± 17.2 | 1981.0 ± 16.7 | 1995.2 ± 6.1 | 1.04 ± 0.02 | 1.93 ± 0.13 | 2.30 ± 0.05 | 2.31 ± 0.05 | 2.29 ± 0.05 |
| VRR_P_S_SAMECENTER | 45.5 ± 3.9 | 45.4 ± 3.6 | 46.5 ± 3.6 | 46.1 ± 4.2 | 45.3 ± 3.6 | 46.0 ± 3.9 | 1.00 ± 0.12 | 0.98 ± 0.11 | 0.99 ± 0.12 | 1.00 ± 0.12 | 0.99 ± 0.12 |
| VRR_S_P_SAMECENTER | 45.8 ± 4.0 | 46.9 ± 2.7 | 46.3 ± 3.8 | 46.4 ± 4.2 | 44.3 ± 3.9 | 44.6 ± 4.6 | 0.98 ± 0.10 | 0.99 ± 0.12 | 0.99 ± 0.13 | 1.03 ± 0.13 | 1.03 ± 0.14 |
| VRR_D_S_SAMECENTER | 68.7 ± 6.3 | 71.3 ± 7.3 | 69.9 ± 6.2 | 68.5 ± 5.9 | 70.0 ± 6.7 | 68.0 ± 6.6 | 0.96 ± 0.13 | 0.98 ± 0.13 | 1.00 ± 0.13 | 0.98 ± 0.13 | 1.01 ± 0.13 |
| VRR_P_P_SAMECENTER | 87.2 ± 5.7 | 83.8 ± 8.4 | 87.1 ± 7.9 | 85.9 ± 5.9 | 97.7 ± 6.2 | 82.3 ± 6.0 | 1.04 ± 0.12 | 1.00 ± 0.11 | 1.01 ± 0.10 | 0.89 ± 0.08 | 1.06 ± 0.10 |
| VRR_S_D_SAMECENTER | 73.7 ± 6.5 | 73.2 ± 5.9 | 72.8 ± 5.0 | 72.7 ± 6.4 | 75.0 ± 5.7 | 72.9 ± 5.9 | 1.01 ± 0.12 | 1.01 ± 0.11 | 1.01 ± 0.13 | 0.98 ± 0.11 | 1.01 ± 0.12 |
| VRR_D_P_SAMECENTER | 131.0 ± 8.0 | 146.9 ± 21.4 | 146.1 ± 14.2 | 146.5 ± 15.2 | 158.1 ± 12.9 | 145.5 ± 13.3 | 0.89 ± 0.14 | 0.90 ± 0.10 | 0.89 ± 0.11 | 0.83 ± 0.08 | 0.90 ± 0.10 |
| VRR_F_S_SAMECENTER | 114.7 ± 7.4 | 113.1 ± 3.9 | 115.0 ± 3.5 | 116.1 ± 7.2 | 124.3 ± 9.2 | 112.8 ± 5.5 | 1.01 ± 0.07 | 1.00 ± 0.07 | 0.99 ± 0.09 | 0.92 ± 0.09 | 1.02 ± 0.08 |
| VRR_P_D_SAMECENTER | 132.1 ± 6.1 | 137.8 ± 9.3 | 137.9 ± 9.3 | 140.5 ± 9.9 | 161.6 ± 13.5 | 140.5 ± 8.7 | 0.96 ± 0.08 | 0.96 ± 0.08 | 0.94 ± 0.08 | 0.82 ± 0.08 | 0.94 ± 0.07 |
| VRR_S_F_SAMECENTER | 101.6 ± 2.9 | 103.2 ± 1.9 | 102.8 ± 2.9 | 102.4 ± 2.8 | 109.3 ± 5.2 | 104.1 ± 2.6 | 0.98 ± 0.03 | 0.99 ± 0.04 | 0.99 ± 0.04 | 0.93 ± 0.05 | 0.98 ± 0.04 |
| VRR_D_D_SAMECENTER | 284.7 ± 28.5 | 283.2 ± 20.3 | 282.8 ± 24.3 | 284.6 ± 23.8 | 305.9 ± 19.6 | 291.4 ± 32.1 | 1.01 ± 0.12 | 1.01 ± 0.13 | 1.00 ± 0.13 | 0.93 ± 0.11 | 0.98 ± 0.15 |
| VRR_F_P_SAMECENTER | 233.5 ± 21.6 | 236.4 ± 19.1 | 237.7 ± 17.7 | 235.9 ± 19.0 | 267.1 ± 18.8 | 230.2 ± 15.4 | 0.99 ± 0.12 | 0.98 ± 0.12 | 0.99 ± 0.12 | 0.87 ± 0.10 | 1.01 ± 0.12 |
| VRR_G_S_SAMECENTER | 145.5 ± 6.6 | 147.2 ± 6.3 | 143.1 ± 6.5 | 143.3 ± 7.5 | 183.1 ± 5.7 | 135.1 ± 8.4 | 0.99 ± 0.06 | 1.02 ± 0.07 | 1.02 ± 0.07 | 0.79 ± 0.04 | 1.08 ± 0.08 |
| VRR_P_F_SAMECENTER | 233.3 ± 21.1 | 242.0 ± 22.6 | 229.7 ± 19.4 | 230.1 ± 20.0 | 267.4 ± 31.4 | 229.7 ± 23.9 | 0.96 ± 0.13 | 1.02 ± 0.13 | 1.01 ± 0.13 | 0.87 ± 0.13 | 1.02 ± 0.14 |
| VRR_S_G_SAMECENTER | 145.4 ± 11.0 | 141.3 ± 4.8 | 139.2 ± 4.2 | 138.7 ± 3.8 | 180.0 ± 8.3 | 133.2 ± 9.6 | 1.03 ± 0.09 | 1.04 ± 0.09 | 1.05 ± 0.08 | 0.81 ± 0.07 | 1.09 ± 0.11 |
| VRR_D_F_SAMECENTER | 537.3 ± 30.1 | 528.3 ± 20.0 | 526.6 ± 19.7 | 540.7 ± 37.0 | 547.9 ± 38.4 | 551.2 ± 37.5 | 1.02 ± 0.07 | 1.02 ± 0.07 | 0.99 ± 0.09 | 0.98 ± 0.09 | 0.97 ± 0.09 |
| VRR_F_D_SAMECENTER | 531.3 ± 35.3 | 527.9 ± 27.5 | 530.4 ± 24.4 | 548.6 ± 25.2 | 536.1 ± 23.6 | 540.0 ± 21.6 | 1.01 ± 0.08 | 1.00 ± 0.08 | 0.97 ± 0.08 | 0.99 ± 0.08 | 0.98 ± 0.08 |
| VRR_G_P_SAMECENTER | 369.4 ± 34.5 | 375.2 ± 37.0 | 376.0 ± 30.5 | 412.9 ± 30.3 | 401.7 ± 33.9 | 401.8 ± 36.0 | 0.98 ± 0.13 | 0.98 ± 0.12 | 0.89 ± 0.11 | 0.92 ± 0.12 | 0.92 ± 0.12 |
| VRR_H_S_SAMECENTER | 241.6 ± 31.0 | 228.5 ± 29.0 | 239.2 ± 33.9 | 237.7 ± 33.7 | 275.7 ± 27.7 | 229.1 ± 22.5 | 1.06 ± 0.19 | 1.01 ± 0.19 | 1.02 ± 0.19 | 0.88 ± 0.14 | 1.05 ± 0.17 |
| VRR_P_G_SAMECENTER | 371.4 ± 11.2 | 363.6 ± 15.2 | 362.2 ± 14.5 | 421.9 ± 21.5 | 401.2 ± 16.9 | 404.0 ± 15.8 | 1.02 ± 0.05 | 1.03 ± 0.05 | 0.88 ± 0.05 | 0.93 ± 0.05 | 0.92 ± 0.05 |
| VRR_S_H_SAMECENTER | 233.1 ± 8.4 | 222.7 ± 13.5 | 232.4 ± 13.9 | 231.4 ± 14.8 | 267.6 ± 12.1 | 224.9 ± 10.5 | 1.05 ± 0.07 | 1.00 ± 0.07 | 1.01 ± 0.07 | 0.87 ± 0.05 | 1.04 ± 0.06 |
| VRR_D_G_SAMECENTER | 970.8 ± 24.8 | 992.5 ± 35.1 | 995.7 ± 35.1 | 956.7 ± 18.2 | 954.1 ± 16.4 | 950.7 ± 19.7 | 0.98 ± 0.04 | 0.97 ± 0.04 | 1.01 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.03 |
| VRR_F_F_SAMECENTER | 1113.7 ± 26.8 | 1138.2 ± 29.8 | 1116.8 ± 21.3 | 1086.0 ± 59.8 | 1078.4 ± 59.4 | 1077.5 ± 53.6 | 0.98 ± 0.03 | 1.00 ± 0.03 | 1.03 ± 0.06 | 1.03 ± 0.06 | 1.03 ± 0.06 |
| VRR_G_D_SAMECENTER | 963.6 ± 25.0 | 999.2 ± 26.7 | 999.0 ± 20.4 | 988.1 ± 48.7 | 954.9 ± 49.5 | 956.6 ± 43.7 | 0.96 ± 0.04 | 0.96 ± 0.03 | 0.98 ± 0.05 | 1.01 ± 0.06 | 1.01 ± 0.05 |
| VRR_H_P_SAMECENTER | 709.2 ± 23.8 | 709.6 ± 11.8 | 722.3 ± 9.5 | 707.1 ± 38.0 | 683.6 ± 33.2 | 680.6 ± 27.3 | 1.00 ± 0.04 | 0.98 ± 0.04 | 1.00 ± 0.06 | 1.04 ± 0.06 | 1.04 ± 0.05 |
| VRR_I_S_SAMECENTER | 384.8 ± 6.5 | 387.3 ± 5.1 | 381.5 ± 4.8 | 371.4 ± 7.1 | 371.2 ± 4.8 | 371.6 ± 4.9 | 0.99 ± 0.02 | 1.01 ± 0.02 | 1.04 ± 0.03 | 1.04 ± 0.02 | 1.04 ± 0.02 |
| VRR_P_H_SAMECENTER | 729.6 ± 26.2 | 746.4 ± 33.6 | 789.8 ± 26.8 | 687.1 ± 26.5 | 674.7 ± 30.6 | 673.8 ± 27.9 | 0.98 ± 0.06 | 0.92 ± 0.05 | 1.06 ± 0.06 | 1.08 ± 0.06 | 1.08 ± 0.06 |
| VRR_S_I_SAMECENTER | 378.4 ± 11.2 | 394.2 ± 6.8 | 383.8 ± 8.4 | 374.4 ± 10.0 | 369.9 ± 3.9 | 372.2 ± 3.4 | 0.96 ± 0.03 | 0.99 ± 0.04 | 1.01 ± 0.04 | 1.02 ± 0.03 | 1.02 ± 0.03 |
| VRR_D_H_SAMECENTER | 1708.5 ± 30.3 | 1713.9 ± 30.2 | 1726.2 ± 24.7 | 1699.0 ± 42.7 | 1677.9 ± 37.8 | 1678.8 ± 32.2 | 1.00 ± 0.02 | 0.99 ± 0.02 | 1.01 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.03 |
| VRR_F_G_SAMECENTER | 1958.2 ± 40.9 | 1963.8 ± 34.6 | 1982.4 ± 40.5 | 1933.9 ± 58.4 | 1932.0 ± 72.3 | 1944.0 ± 69.2 | 1.00 ± 0.03 | 0.99 ± 0.03 | 1.01 ± 0.04 | 1.01 ± 0.04 | 1.01 ± 0.04 |
| VRR_G_F_SAMECENTER | 1989.4 ± 70.3 | 1974.8 ± 55.3 | 2008.9 ± 60.1 | 2001.1 ± 134.2 | 1929.2 ± 76.9 | 1929.0 ± 77.5 | 1.01 ± 0.05 | 0.99 ± 0.05 | 0.99 ± 0.08 | 1.03 ± 0.05 | 1.03 ± 0.06 |
| VRR_H_D_SAMECENTER | 1688.0 ± 52.4 | 1705.6 ± 59.4 | 1691.0 ± 64.0 | 1728.0 ± 55.2 | 1712.7 ± 47.3 | 1756.8 ± 103.6 | 0.99 ± 0.05 | 1.00 ± 0.05 | 0.98 ± 0.04 | 0.99 ± 0.04 | 0.96 ± 0.06 |
| VRR_I_P_SAMECENTER | 1225.4 ± 47.2 | 1239.7 ± 34.7 | 1238.5 ± 39.9 | 1194.9 ± 31.7 | 1182.1 ± 24.8 | 1186.3 ± 22.9 | 0.99 ± 0.05 | 0.99 ± 0.05 | 1.03 ± 0.05 | 1.04 ± 0.05 | 1.03 ± 0.04 |
| VRR_J_S_SAMECENTER | 830.8 ± 24.9 | 826.7 ± 26.8 | 823.4 ± 22.6 | 698.3 ± 23.3 | 685.1 ± 22.8 | 688.5 ± 19.6 | 1.01 ± 0.04 | 1.01 ± 0.04 | 1.19 ± 0.05 | 1.21 ± 0.05 | 1.21 ± 0.05 |
| VRR_P_I_SAMECENTER | 1218.5 ± 19.3 | 1245.5 ± 22.4 | 1215.3 ± 16.4 | 1166.3 ± 41.4 | 1150.3 ± 45.4 | 1146.1 ± 34.3 | 0.98 ± 0.02 | 1.00 ± 0.02 | 1.04 ± 0.04 | 1.06 ± 0.05 | 1.06 ± 0.04 |
| VRR_S_J_SAMECENTER | 819.5 ± 46.1 | 829.8 ± 44.3 | 819.0 ± 42.3 | 693.8 ± 34.8 | 681.0 ± 39.5 | 695.6 ± 50.0 | 0.99 ± 0.08 | 1.00 ± 0.08 | 1.18 ± 0.09 | 1.20 ± 0.10 | 1.18 ± 0.11 |
| VRR_D_I_SAMECENTER | 2779.2 ± 52.8 | 2766.9 ± 54.8 | 2810.5 ± 51.6 | 2683.0 ± 54.0 | 2692.1 ± 36.1 | 2682.9 ± 26.7 | 1.00 ± 0.03 | 0.99 ± 0.03 | 1.04 ± 0.03 | 1.03 ± 0.02 | 1.04 ± 0.02 |
| VRR_F_H_SAMECENTER | 3351.3 ± 350.3 | 3172.1 ± 58.9 | 3198.7 ± 66.5 | 3348.2 ± 33.6 | 3379.3 ± 76.8 | 3351.4 ± 37.7 | 1.06 ± 0.11 | 1.05 ± 0.11 | 1.00 ± 0.11 | 0.99 ± 0.11 | 1.00 ± 0.11 |
| VRR_G_G_SAMECENTER | 3311.0 ± 85.8 | 3310.4 ± 77.9 | 3347.4 ± 73.8 | 3243.8 ± 39.1 | 3271.2 ± 72.2 | 3233.4 ± 15.9 | 1.00 ± 0.04 | 0.99 ± 0.03 | 1.02 ± 0.03 | 1.01 ± 0.03 | 1.02 ± 0.03 |
| VRR_H_F_SAMECENTER | 3186.2 ± 17.6 | 3137.3 ± 34.7 | 3186.3 ± 22.5 | 3115.6 ± 44.5 | 3141.5 ± 88.4 | 3113.4 ± 52.8 | 1.02 ± 0.01 | 1.00 ± 0.01 | 1.02 ± 0.02 | 1.01 ± 0.03 | 1.02 ± 0.02 |
| VRR_I_D_SAMECENTER | 2789.8 ± 31.8 | 2802.9 ± 36.4 | 2791.0 ± 18.5 | 2665.8 ± 40.5 | 2671.3 ± 33.2 | 2678.3 ± 24.0 | 1.00 ± 0.02 | 1.00 ± 0.01 | 1.05 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.02 |
| VRR_J_P_SAMECENTER | 2028.1 ± 28.5 | 2062.8 ± 33.9 | 2060.7 ± 30.7 | 2010.1 ± 13.0 | 2020.2 ± 79.8 | 2009.7 ± 39.1 | 0.98 ± 0.02 | 0.98 ± 0.02 | 1.01 ± 0.02 | 1.00 ± 0.04 | 1.01 ± 0.02 |
| VRR_K_S_SAMECENTER | 1387.5 ± 42.4 | 1428.4 ± 53.5 | 1098.8 ± 26.4 | 987.8 ± 11.2 | 972.6 ± 8.7 | 979.1 ± 12.5 | 0.97 ± 0.05 | 1.26 ± 0.05 | 1.40 ± 0.05 | 1.43 ± 0.05 | 1.42 ± 0.05 |
| VRR_P_J_SAMECENTER | 2125.6 ± 63.9 | 2147.4 ± 59.9 | 2192.2 ± 59.7 | 1982.5 ± 45.9 | 1983.5 ± 50.9 | 1988.4 ± 54.8 | 0.99 ± 0.04 | 0.97 ± 0.04 | 1.07 ± 0.04 | 1.07 ± 0.04 | 1.07 ± 0.04 |
| VRR_S_K_SAMECENTER | 1410.5 ± 32.9 | 1491.2 ± 110.6 | 1114.0 ± 19.5 | 998.3 ± 22.3 | 977.0 ± 16.7 | 982.9 ± 18.8 | 0.95 ± 0.07 | 1.27 ± 0.04 | 1.41 ± 0.05 | 1.44 ± 0.04 | 1.44 ± 0.04 |

### Per kernel: float, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 803.9 ± 108.7 | 712.7 ± 101.1 | 743.5 ± 118.9 | 718.6 ± 68.8 | 873.9 ± 103.7 | 814.9 ± 43.8 | 1.13 ± 0.22 | 1.08 ± 0.23 | 1.12 ± 0.19 | 0.92 ± 0.17 | 0.99 ± 0.14 |
| HRR_D_P | 1299.4 ± 113.4 | 1251.6 ± 85.4 | 1237.6 ± 153.9 | 1240.1 ± 99.4 | 1440.6 ± 43.1 | 1375.3 ± 56.9 | 1.04 ± 0.11 | 1.05 ± 0.16 | 1.05 ± 0.12 | 0.90 ± 0.08 | 0.94 ± 0.09 |
| HRR_P_D | 1278.6 ± 91.2 | 1276.5 ± 150.9 | 1214.0 ± 147.2 | 1230.2 ± 91.6 | 1440.7 ± 93.4 | 1441.1 ± 184.4 | 1.00 ± 0.14 | 1.05 ± 0.15 | 1.04 ± 0.11 | 0.89 ± 0.09 | 0.89 ± 0.13 |
| HRR_D_D | 3776.2 ± 51.5 | 3258.3 ± 121.8 | 2861.8 ± 108.4 | 2464.8 ± 222.4 | 2479.9 ± 98.8 | 2427.1 ± 80.4 | 1.16 ± 0.05 | 1.32 ± 0.05 | 1.53 ± 0.14 | 1.52 ± 0.06 | 1.56 ± 0.06 |
| HRR_F_P | 2633.3 ± 196.9 | 2418.1 ± 103.5 | 2237.5 ± 166.2 | 2243.3 ± 242.2 | 2184.4 ± 93.0 | 2200.3 ± 118.9 | 1.09 ± 0.09 | 1.18 ± 0.12 | 1.17 ± 0.15 | 1.21 ± 0.10 | 1.20 ± 0.11 |
| HRR_P_F | 2563.1 ± 230.8 | 2543.2 ± 195.9 | 2252.7 ± 199.0 | 2060.8 ± 226.5 | 2244.3 ± 136.2 | 2405.2 ± 116.3 | 1.01 ± 0.12 | 1.14 ± 0.14 | 1.24 ± 0.18 | 1.14 ± 0.12 | 1.07 ± 0.11 |
| HRR_D_F | 6839.7 ± 468.2 | 6872.1 ± 282.5 | 5966.1 ± 367.2 | 5119.7 ± 290.3 | 4106.2 ± 110.1 | 4034.0 ± 163.2 | 1.00 ± 0.08 | 1.15 ± 0.11 | 1.34 ± 0.12 | 1.67 ± 0.12 | 1.70 ± 0.13 |
| HRR_F_D | 6779.6 ± 184.3 | 6826.3 ± 214.3 | 5584.9 ± 258.2 | 4842.3 ± 238.4 | 4105.7 ± 170.3 | 4027.8 ± 120.6 | 0.99 ± 0.04 | 1.21 ± 0.07 | 1.40 ± 0.08 | 1.65 ± 0.08 | 1.68 ± 0.07 |
| HRR_G_P | 5717.8 ± 386.2 | 6319.5 ± 93.9 | 4256.2 ± 132.3 | 3966.0 ± 250.1 | 3771.9 ± 90.2 | 3589.5 ± 124.1 | 0.90 ± 0.06 | 1.34 ± 0.10 | 1.44 ± 0.13 | 1.52 ± 0.11 | 1.59 ± 0.12 |
| HRR_P_G | 5862.8 ± 421.8 | 6243.6 ± 164.6 | 4294.9 ± 195.0 | 3874.2 ± 142.4 | 3752.2 ± 137.1 | 3665.7 ± 102.6 | 0.94 ± 0.07 | 1.37 ± 0.12 | 1.51 ± 0.12 | 1.56 ± 0.13 | 1.60 ± 0.12 |
| HRR_D_G | 14948.1 ± 1237.7 | 13914.9 ± 341.8 | 11018.7 ± 482.1 | 9164.9 ± 145.5 | 6769.0 ± 96.2 | 6800.3 ± 107.1 | 1.07 ± 0.09 | 1.36 ± 0.13 | 1.63 ± 0.14 | 2.21 ± 0.19 | 2.20 ± 0.19 |
| HRR_F_F | 16168.2 ± 591.8 | 16830.7 ± 398.6 | 13251.6 ± 415.0 | 10733.9 ± 533.7 | 9647.9 ± 353.2 | 9590.7 ± 748.8 | 0.96 ± 0.04 | 1.22 ± 0.06 | 1.51 ± 0.09 | 1.68 ± 0.09 | 1.69 ± 0.15 |
| HRR_G_D | 14125.5 ± 421.5 | 13797.9 ± 660.3 | 10787.1 ± 691.9 | 9340.3 ± 638.0 | 6733.1 ± 117.9 | 6756.3 ± 71.1 | 1.02 ± 0.06 | 1.31 ± 0.09 | 1.51 ± 0.11 | 2.10 ± 0.07 | 2.09 ± 0.07 |
| HRR_H_P | 10625.1 ± 489.0 | 10779.9 ± 512.1 | 8037.3 ± 178.5 | 6845.8 ± 230.5 | 5893.3 ± 195.9 | 5849.1 ± 126.8 | 0.99 ± 0.07 | 1.32 ± 0.07 | 1.55 ± 0.09 | 1.80 ± 0.10 | 1.82 ± 0.09 |
| HRR_P_H | 10800.1 ± 409.3 | 10974.5 ± 248.1 | 8409.8 ± 240.6 | 7053.6 ± 375.0 | 6184.1 ± 291.1 | 6108.8 ± 233.2 | 0.98 ± 0.04 | 1.28 ± 0.06 | 1.53 ± 0.10 | 1.75 ± 0.11 | 1.77 ± 0.10 |
| HRR_D_H | 25195.1 ± 422.9 | 23055.8 ± 1114.5 | 18835.7 ± 1182.6 | 20077.2 ± 479.5 | 13633.2 ± 554.2 | 14061.7 ± 942.6 | 1.09 ± 0.06 | 1.34 ± 0.09 | 1.25 ± 0.04 | 1.85 ± 0.08 | 1.79 ± 0.12 |
| HRR_F_G | 29547.9 ± 536.0 | 29214.9 ± 5030.9 | 21890.8 ± 345.3 | 21294.5 ± 705.9 | 14982.4 ± 628.7 | 14504.2 ± 506.6 | 1.01 ± 0.18 | 1.35 ± 0.03 | 1.39 ± 0.05 | 1.97 ± 0.09 | 2.04 ± 0.08 |
| HRR_G_F | 29840.9 ± 406.3 | 26261.5 ± 687.9 | 21909.9 ± 902.8 | 21506.2 ± 1768.9 | 14791.4 ± 665.0 | 14556.4 ± 426.0 | 1.14 ± 0.03 | 1.36 ± 0.06 | 1.39 ± 0.12 | 2.02 ± 0.09 | 2.05 ± 0.07 |
| HRR_H_D | 24477.4 ± 481.4 | 24407.0 ± 1093.3 | 20166.3 ± 1492.4 | 18294.7 ± 830.3 | 13288.5 ± 552.1 | 13226.6 ± 826.4 | 1.00 ± 0.05 | 1.21 ± 0.09 | 1.34 ± 0.07 | 1.84 ± 0.08 | 1.85 ± 0.12 |
| HRR_I_P | 19649.4 ± 535.1 | 19802.3 ± 666.0 | 13485.3 ± 528.7 | 12573.7 ± 372.5 | 9440.2 ± 318.6 | 9519.3 ± 163.3 | 0.99 ± 0.04 | 1.46 ± 0.07 | 1.56 ± 0.06 | 2.08 ± 0.09 | 2.06 ± 0.07 |
| HRR_P_I | 19350.1 ± 634.7 | 20636.3 ± 1287.6 | 13338.1 ± 704.8 | 11970.2 ± 332.3 | 9644.8 ± 318.4 | 9597.4 ± 418.7 | 0.94 ± 0.07 | 1.45 ± 0.09 | 1.62 ± 0.07 | 2.01 ± 0.09 | 2.02 ± 0.11 |
| HRR_D_I | 41195.8 ± 464.5 | 37545.7 ± 600.2 | 27635.2 ± 636.2 | 26976.8 ± 686.0 | 18290.9 ± 357.2 | 18913.9 ± 1570.9 | 1.10 ± 0.02 | 1.49 ± 0.04 | 1.53 ± 0.04 | 2.25 ± 0.05 | 2.18 ± 0.18 |
| HRR_F_H | 44384.2 ± 522.3 | 41562.0 ± 1648.7 | 30836.7 ± 415.5 | 30530.7 ± 732.4 | 17188.0 ± 1165.4 | 17804.0 ± 1423.5 | 1.07 ± 0.04 | 1.44 ± 0.03 | 1.45 ± 0.04 | 2.58 ± 0.18 | 2.49 ± 0.20 |
| HRR_G_G | 48228.9 ± 3316.8 | 42846.5 ± 863.9 | 33246.6 ± 601.6 | 32292.7 ± 948.5 | 19109.2 ± 618.7 | 18788.7 ± 682.1 | 1.13 ± 0.08 | 1.45 ± 0.10 | 1.49 ± 0.11 | 2.52 ± 0.19 | 2.57 ± 0.20 |
| HRR_H_F | 43473.3 ± 839.2 | 41025.2 ± 917.9 | 30747.1 ± 635.3 | 30323.3 ± 498.0 | 18138.4 ± 1652.8 | 18153.0 ± 1254.5 | 1.06 ± 0.03 | 1.41 ± 0.04 | 1.43 ± 0.04 | 2.40 ± 0.22 | 2.39 ± 0.17 |
| HRR_I_D | 41557.3 ± 477.5 | 37146.3 ± 612.3 | 26883.4 ± 465.0 | 26535.7 ± 474.0 | 18208.6 ± 709.8 | 23904.9 ± 11601.8 | 1.12 ± 0.02 | 1.55 ± 0.03 | 1.57 ± 0.03 | 2.28 ± 0.09 | 1.74 ± 0.84 |
| HRR_J_P | 32259.6 ± 1264.3 | 32563.9 ± 271.5 | 21607.9 ± 541.1 | 20474.9 ± 565.6 | 17163.7 ± 746.0 | 16343.8 ± 738.5 | 0.99 ± 0.04 | 1.49 ± 0.07 | 1.58 ± 0.08 | 1.88 ± 0.11 | 1.97 ± 0.12 |
| HRR_P_J | 33062.7 ± 767.7 | 33002.0 ± 633.3 | 21581.6 ± 525.6 | 19830.3 ± 389.2 | 16061.8 ± 458.9 | 15889.9 ± 615.4 | 1.00 ± 0.03 | 1.53 ± 0.05 | 1.67 ± 0.05 | 2.06 ± 0.08 | 2.08 ± 0.09 |
| HRR_P_P_SAMECENTER | 665.7 ± 93.7 | 670.0 ± 92.5 | 667.4 ± 65.0 | 677.2 ± 90.1 | 721.7 ± 89.9 | 697.4 ± 30.7 | 0.99 ± 0.20 | 1.00 ± 0.17 | 0.98 ± 0.19 | 0.92 ± 0.17 | 0.95 ± 0.14 |
| HRR_D_P_SAMECENTER | 1168.3 ± 122.9 | 1158.9 ± 142.3 | 1232.0 ± 141.9 | 1244.0 ± 105.6 | 1092.5 ± 110.2 | 984.4 ± 62.5 | 1.01 ± 0.16 | 0.95 ± 0.15 | 0.94 ± 0.13 | 1.07 ± 0.16 | 1.19 ± 0.15 |
| HRR_P_D_SAMECENTER | 1189.1 ± 184.4 | 1202.6 ± 108.3 | 1176.9 ± 73.8 | 1202.3 ± 121.1 | 1051.6 ± 71.4 | 994.8 ± 56.8 | 0.99 ± 0.18 | 1.01 ± 0.17 | 0.99 ± 0.18 | 1.13 ± 0.19 | 1.20 ± 0.20 |
| HRR_D_D_SAMECENTER | 1560.5 ± 63.4 | 1416.3 ± 98.3 | 1516.8 ± 195.2 | 1550.9 ± 141.4 | 1488.9 ± 145.5 | 1436.5 ± 51.2 | 1.10 ± 0.09 | 1.03 ± 0.14 | 1.01 ± 0.10 | 1.05 ± 0.11 | 1.09 ± 0.06 |
| HRR_F_P_SAMECENTER | 1562.9 ± 148.3 | 1467.5 ± 99.2 | 1497.3 ± 109.1 | 1521.5 ± 107.2 | 1542.8 ± 124.6 | 1439.5 ± 62.5 | 1.07 ± 0.12 | 1.04 ± 0.12 | 1.03 ± 0.12 | 1.01 ± 0.13 | 1.09 ± 0.11 |
| HRR_P_F_SAMECENTER | 1538.5 ± 84.6 | 1556.7 ± 208.8 | 1479.6 ± 130.7 | 1530.2 ± 142.6 | 1602.8 ± 161.2 | 1449.5 ± 106.6 | 0.99 ± 0.14 | 1.04 ± 0.11 | 1.01 ± 0.11 | 0.96 ± 0.11 | 1.06 ± 0.10 |
| HRR_D_F_SAMECENTER | 2207.8 ± 165.8 | 2219.3 ± 95.5 | 2245.2 ± 231.7 | 2411.8 ± 254.2 | 2319.1 ± 166.3 | 2153.0 ± 120.7 | 0.99 ± 0.09 | 0.98 ± 0.13 | 0.92 ± 0.12 | 0.95 ± 0.10 | 1.03 ± 0.10 |
| HRR_F_D_SAMECENTER | 2185.8 ± 146.5 | 2185.3 ± 136.4 | 2196.5 ± 266.4 | 2228.4 ± 219.5 | 2338.3 ± 283.1 | 2175.1 ± 128.2 | 1.00 ± 0.09 | 1.00 ± 0.14 | 0.98 ± 0.12 | 0.93 ± 0.13 | 1.00 ± 0.09 |
| HRR_G_P_SAMECENTER | 2048.7 ± 139.9 | 1945.5 ± 183.2 | 2167.2 ± 290.6 | 2161.3 ± 262.1 | 2168.5 ± 116.6 | 2128.1 ± 106.3 | 1.05 ± 0.12 | 0.95 ± 0.14 | 0.95 ± 0.13 | 0.94 ± 0.08 | 0.96 ± 0.08 |
| HRR_P_G_SAMECENTER | 2144.3 ± 206.0 | 2146.8 ± 197.8 | 2300.4 ± 201.2 | 2222.9 ± 264.6 | 2220.5 ± 94.3 | 2029.4 ± 86.4 | 1.00 ± 0.13 | 0.93 ± 0.12 | 0.96 ± 0.15 | 0.97 ± 0.10 | 1.06 ± 0.11 |
| HRR_D_G_SAMECENTER | 3352.7 ± 129.2 | 3398.7 ± 198.8 | 3722.8 ± 264.5 | 3214.9 ± 170.9 | 3272.1 ± 130.1 | 3179.7 ± 87.4 | 0.99 ± 0.07 | 0.90 ± 0.07 | 1.04 ± 0.07 | 1.02 ± 0.06 | 1.05 ± 0.05 |
| HRR_F_F_SAMECENTER | 3373.7 ± 225.5 | 3493.4 ± 233.2 | 3507.2 ± 214.8 | 3251.2 ± 64.8 | 3373.9 ± 190.5 | 3341.1 ± 164.2 | 0.97 ± 0.09 | 0.96 ± 0.09 | 1.04 ± 0.07 | 1.00 ± 0.09 | 1.01 ± 0.08 |
| HRR_G_D_SAMECENTER | 3291.7 ± 248.0 | 3330.2 ± 110.6 | 3402.3 ± 104.9 | 3130.9 ± 108.1 | 3255.7 ± 163.3 | 3195.5 ± 81.4 | 0.99 ± 0.08 | 0.97 ± 0.08 | 1.05 ± 0.09 | 1.01 ± 0.09 | 1.03 ± 0.08 |
| HRR_H_P_SAMECENTER | 3309.7 ± 313.3 | 3226.3 ± 253.0 | 3397.5 ± 278.1 | 2986.7 ± 157.7 | 3170.7 ± 143.0 | 3047.3 ± 108.7 | 1.03 ± 0.13 | 0.97 ± 0.12 | 1.11 ± 0.12 | 1.04 ± 0.11 | 1.09 ± 0.11 |
| HRR_P_H_SAMECENTER | 3237.7 ± 165.9 | 3177.3 ± 186.0 | 3161.5 ± 187.7 | 2813.1 ± 177.8 | 3078.1 ± 164.8 | 3014.6 ± 144.6 | 1.02 ± 0.08 | 1.02 ± 0.08 | 1.15 ± 0.09 | 1.05 ± 0.08 | 1.07 ± 0.08 |
| HRR_D_H_SAMECENTER | 5604.2 ± 271.1 | 5727.6 ± 313.2 | 5794.7 ± 214.5 | 5083.1 ± 158.2 | 5045.1 ± 316.1 | 4832.7 ± 178.6 | 0.98 ± 0.07 | 0.97 ± 0.06 | 1.10 ± 0.06 | 1.11 ± 0.09 | 1.16 ± 0.07 |
| HRR_F_G_SAMECENTER | 5643.8 ± 262.4 | 5869.3 ± 218.8 | 5602.2 ± 152.1 | 5311.7 ± 497.1 | 5442.2 ± 666.3 | 5165.0 ± 200.5 | 0.96 ± 0.06 | 1.01 ± 0.05 | 1.06 ± 0.11 | 1.04 ± 0.14 | 1.09 ± 0.07 |
| HRR_G_F_SAMECENTER | 5763.5 ± 227.6 | 5913.6 ± 349.2 | 5506.4 ± 251.5 | 4878.6 ± 237.9 | 5062.5 ± 150.2 | 4989.7 ± 117.7 | 0.97 ± 0.07 | 1.05 ± 0.06 | 1.18 ± 0.07 | 1.14 ± 0.06 | 1.16 ± 0.05 |
| HRR_H_D_SAMECENTER | 5353.9 ± 273.9 | 5392.5 ± 255.8 | 5426.7 ± 138.4 | 4901.9 ± 179.1 | 4844.6 ± 201.3 | 4686.2 ± 127.8 | 0.99 ± 0.07 | 0.99 ± 0.06 | 1.09 ± 0.07 | 1.11 ± 0.07 | 1.14 ± 0.07 |
| HRR_I_P_SAMECENTER | 5227.5 ± 233.1 | 5358.3 ± 347.0 | 5479.2 ± 243.2 | 4811.0 ± 173.1 | 4560.6 ± 191.9 | 4491.2 ± 126.1 | 0.98 ± 0.08 | 0.95 ± 0.06 | 1.09 ± 0.06 | 1.15 ± 0.07 | 1.16 ± 0.06 |
| HRR_P_I_SAMECENTER | 5247.6 ± 45.7 | 5382.7 ± 158.8 | 5551.1 ± 206.7 | 5216.6 ± 362.5 | 4645.6 ± 150.0 | 4522.0 ± 112.2 | 0.97 ± 0.03 | 0.95 ± 0.04 | 1.01 ± 0.07 | 1.13 ± 0.04 | 1.16 ± 0.03 |
| HRR_D_I_SAMECENTER | 8938.7 ± 268.0 | 10270.3 ± 70.9 | 7652.0 ± 191.6 | 7356.7 ± 152.0 | 6995.0 ± 271.2 | 7184.4 ± 286.6 | 0.87 ± 0.03 | 1.17 ± 0.05 | 1.22 ± 0.04 | 1.28 ± 0.06 | 1.24 ± 0.06 |
| HRR_F_H_SAMECENTER | 10099.9 ± 521.1 | 11289.9 ± 441.7 | 8369.5 ± 285.3 | 7987.0 ± 280.0 | 7331.4 ± 387.5 | 7409.7 ± 503.9 | 0.89 ± 0.06 | 1.21 ± 0.07 | 1.26 ± 0.08 | 1.38 ± 0.10 | 1.36 ± 0.12 |
| HRR_G_G_SAMECENTER | 10175.1 ± 520.7 | 11025.7 ± 579.6 | 9429.9 ± 393.5 | 8269.9 ± 340.2 | 7208.2 ± 288.2 | 7156.3 ± 313.4 | 0.92 ± 0.07 | 1.08 ± 0.07 | 1.23 ± 0.08 | 1.41 ± 0.09 | 1.42 ± 0.10 |
| HRR_H_F_SAMECENTER | 9616.1 ± 44.4 | 10883.9 ± 346.1 | 8674.2 ± 604.1 | 8135.1 ± 225.6 | 7038.4 ± 133.3 | 7043.5 ± 132.5 | 0.88 ± 0.03 | 1.11 ± 0.08 | 1.18 ± 0.03 | 1.37 ± 0.03 | 1.37 ± 0.03 |
| HRR_I_D_SAMECENTER | 9062.6 ± 483.3 | 10209.6 ± 577.5 | 7821.6 ± 271.5 | 7146.3 ± 263.2 | 6946.0 ± 266.0 | 6923.7 ± 130.5 | 0.89 ± 0.07 | 1.16 ± 0.07 | 1.27 ± 0.08 | 1.30 ± 0.09 | 1.31 ± 0.07 |
| HRR_J_P_SAMECENTER | 8915.3 ± 398.5 | 10104.7 ± 228.3 | 7489.7 ± 403.7 | 7224.1 ± 198.7 | 6453.8 ± 165.9 | 6420.0 ± 58.9 | 0.88 ± 0.04 | 1.19 ± 0.08 | 1.23 ± 0.06 | 1.38 ± 0.07 | 1.39 ± 0.06 |
| HRR_P_J_SAMECENTER | 8959.7 ± 161.4 | 10035.7 ± 300.0 | 7405.1 ± 328.1 | 7215.6 ± 295.1 | 6422.8 ± 92.3 | 6752.6 ± 491.5 | 0.89 ± 0.03 | 1.21 ± 0.06 | 1.24 ± 0.06 | 1.39 ± 0.03 | 1.33 ± 0.10 |
| VRR_P_S | 394.3 ± 68.2 | 357.0 ± 40.4 | 365.4 ± 81.2 | 367.3 ± 90.3 | 387.4 ± 72.0 | 331.4 ± 24.7 | 1.10 ± 0.23 | 1.08 ± 0.30 | 1.07 ± 0.32 | 1.02 ± 0.26 | 1.19 ± 0.22 |
| VRR_S_P | 384.2 ± 74.8 | 355.1 ± 78.5 | 354.6 ± 68.1 | 351.8 ± 48.6 | 379.6 ± 26.9 | 333.9 ± 7.8 | 1.08 ± 0.32 | 1.08 ± 0.30 | 1.09 ± 0.26 | 1.01 ± 0.21 | 1.15 ± 0.23 |
| VRR_D_S | 647.6 ± 91.5 | 628.1 ± 97.6 | 646.7 ± 115.0 | 655.5 ± 86.1 | 679.9 ± 101.3 | 587.7 ± 55.2 | 1.03 ± 0.22 | 1.00 ± 0.23 | 0.99 ± 0.19 | 0.95 ± 0.20 | 1.10 ± 0.19 |
| VRR_P_P | 898.4 ± 148.2 | 770.8 ± 132.3 | 814.3 ± 67.6 | 809.9 ± 131.1 | 818.9 ± 98.6 | 751.6 ± 111.6 | 1.17 ± 0.28 | 1.10 ± 0.20 | 1.11 ± 0.26 | 1.10 ± 0.22 | 1.20 ± 0.27 |
| VRR_S_D | 636.7 ± 105.9 | 636.7 ± 103.0 | 664.1 ± 108.0 | 640.3 ± 41.6 | 692.4 ± 94.3 | 588.8 ± 35.1 | 1.00 ± 0.23 | 0.96 ± 0.22 | 0.99 ± 0.18 | 0.92 ± 0.20 | 1.08 ± 0.19 |
| VRR_D_P | 1761.7 ± 118.9 | 1334.6 ± 86.1 | 1333.6 ± 111.2 | 1315.1 ± 62.9 | 1393.1 ± 39.0 | 1387.6 ± 64.2 | 1.32 ± 0.12 | 1.32 ± 0.14 | 1.34 ± 0.11 | 1.26 ± 0.09 | 1.27 ± 0.10 |
| VRR_F_S | 1104.4 ± 96.0 | 1138.0 ± 85.3 | 1007.8 ± 153.3 | 1097.1 ± 214.3 | 1031.5 ± 112.3 | 1063.1 ± 123.4 | 0.97 ± 0.11 | 1.10 ± 0.19 | 1.01 ± 0.22 | 1.07 ± 0.15 | 1.04 ± 0.15 |
| VRR_P_D | 1502.7 ± 43.0 | 1310.6 ± 19.0 | 1358.3 ± 103.1 | 1395.0 ± 69.7 | 1309.6 ± 49.0 | 1435.0 ± 52.4 | 1.15 ± 0.04 | 1.11 ± 0.09 | 1.08 ± 0.06 | 1.15 ± 0.05 | 1.05 ± 0.05 |
| VRR_S_F | 1137.3 ± 145.1 | 1187.3 ± 110.4 | 1095.2 ± 96.8 | 1103.6 ± 77.3 | 1076.9 ± 165.4 | 1037.1 ± 156.6 | 0.96 ± 0.15 | 1.04 ± 0.16 | 1.03 ± 0.15 | 1.06 ± 0.21 | 1.10 ± 0.22 |
| VRR_D_D | 6112.1 ± 257.4 | 4668.2 ± 345.7 | 3834.7 ± 276.1 | 3347.9 ± 189.8 | 3008.4 ± 100.4 | 2986.9 ± 82.7 | 1.31 ± 0.11 | 1.59 ± 0.13 | 1.83 ± 0.13 | 2.03 ± 0.11 | 2.05 ± 0.10 |
| VRR_F_P | 4964.6 ± 303.5 | 2695.8 ± 94.7 | 2336.8 ± 120.5 | 2216.9 ± 56.6 | 2148.8 ± 45.9 | 2150.2 ± 46.7 | 1.84 ± 0.13 | 2.12 ± 0.17 | 2.24 ± 0.15 | 2.31 ± 0.15 | 2.31 ± 0.15 |
| VRR_G_S | 2023.4 ± 131.3 | 1974.6 ± 84.0 | 1637.9 ± 139.2 | 1748.8 ± 376.9 | 1655.9 ± 51.4 | 1959.7 ± 241.2 | 1.02 ± 0.08 | 1.24 ± 0.13 | 1.16 ± 0.26 | 1.22 ± 0.09 | 1.03 ± 0.14 |
| VRR_P_F | 4339.1 ± 233.4 | 2969.2 ± 81.7 | 2766.2 ± 232.3 | 2358.8 ± 131.3 | 2447.3 ± 149.6 | 2370.6 ± 126.5 | 1.46 ± 0.09 | 1.57 ± 0.16 | 1.84 ± 0.14 | 1.77 ± 0.14 | 1.83 ± 0.14 |
| VRR_S_G | 2025.7 ± 128.4 | 1960.0 ± 81.2 | 1582.9 ± 108.1 | 1562.4 ± 38.8 | 1590.6 ± 53.2 | 1733.1 ± 97.4 | 1.03 ± 0.08 | 1.28 ± 0.12 | 1.30 ± 0.09 | 1.27 ± 0.09 | 1.17 ± 0.10 |
| VRR_D_F | 16183.8 ± 331.7 | 9729.9 ± 505.9 | 8160.9 ± 336.7 | 7609.1 ± 320.0 | 6460.5 ± 249.0 | 6440.4 ± 141.5 | 1.66 ± 0.09 | 1.98 ± 0.09 | 2.13 ± 0.10 | 2.51 ± 0.11 | 2.51 ± 0.08 |
| VRR_F_D | 17300.0 ± 551.6 | 10606.3 ± 704.1 | 7821.1 ± 455.2 | 7342.1 ± 230.6 | 5636.0 ± 162.4 | 5603.8 ± 142.2 | 1.63 ± 0.12 | 2.21 ± 0.15 | 2.36 ± 0.11 | 3.07 ± 0.13 | 3.09 ± 0.13 |
| VRR_G_P | 12980.9 ± 520.9 | 6314.9 ± 343.0 | 4865.9 ± 372.7 | 4176.0 ± 179.1 | 4318.4 ± 183.4 | 4492.5 ± 316.5 | 2.06 ± 0.14 | 2.67 ± 0.23 | 3.11 ± 0.18 | 3.01 ± 0.18 | 2.89 ± 0.23 |
| VRR_H_S | 3991.1 ± 298.1 | 4020.1 ± 101.8 | 3011.2 ± 177.3 | 3048.9 ± 189.5 | 2969.2 ± 58.6 | 3368.9 ± 237.8 | 0.99 ± 0.08 | 1.33 ± 0.13 | 1.31 ± 0.13 | 1.34 ± 0.10 | 1.18 ± 0.12 |
| VRR_P_G | 10577.1 ± 806.0 | 6892.9 ± 660.2 | 5971.5 ± 526.3 | 5031.4 ± 314.2 | 4621.5 ± 135.3 | 4632.2 ± 162.9 | 1.53 ± 0.19 | 1.77 ± 0.21 | 2.10 ± 0.21 | 2.29 ± 0.19 | 2.28 ± 0.19 |
| VRR_S_H | 4066.4 ± 169.7 | 3971.5 ± 90.2 | 2832.8 ± 140.7 | 2920.5 ± 251.5 | 2964.3 ± 118.3 | 3208.5 ± 392.4 | 1.02 ± 0.05 | 1.44 ± 0.09 | 1.39 ± 0.13 | 1.37 ± 0.08 | 1.27 ± 0.16 |
| VRR_D_G | 34957.3 ± 2422.9 | 22346.1 ± 950.2 | 18691.7 ± 897.9 | 18935.0 ± 580.5 | 16078.2 ± 373.2 | 16211.7 ± 351.9 | 1.56 ± 0.13 | 1.87 ± 0.16 | 1.85 ± 0.14 | 2.17 ± 0.16 | 2.16 ± 0.16 |
| VRR_F_F | 42793.0 ± 393.4 | 29015.6 ± 864.2 | 17983.6 ± 732.8 | 18086.0 ± 425.2 | 14719.8 ± 499.5 | 14428.3 ± 272.9 | 1.47 ± 0.05 | 2.38 ± 0.10 | 2.37 ± 0.06 | 2.91 ± 0.10 | 2.97 ± 0.06 |
| VRR_G_D | 43589.1 ± 4010.8 | 22060.8 ± 653.9 | 16752.3 ± 841.1 | 15456.6 ± 263.3 | 12167.3 ± 508.2 | 12377.5 ± 657.5 | 1.98 ± 0.19 | 2.60 ± 0.27 | 2.82 ± 0.26 | 3.58 ± 0.36 | 3.52 ± 0.37 |
| VRR_H_P | 28336.2 ± 2482.3 | 11488.3 ± 246.2 | 8861.8 ± 442.1 | 7751.7 ± 413.3 | 6780.7 ± 362.8 | 6618.4 ± 248.1 | 2.47 ± 0.22 | 3.20 ± 0.32 | 3.66 ± 0.37 | 4.18 ± 0.43 | 4.28 ± 0.41 |
| VRR_I_S | 8502.3 ± 294.1 | 7782.4 ± 215.9 | 5099.0 ± 189.4 | 4538.5 ± 110.9 | 4635.6 ± 139.2 | 4698.9 ± 230.0 | 1.09 ± 0.05 | 1.67 ± 0.08 | 1.87 ± 0.08 | 1.83 ± 0.08 | 1.81 ± 0.11 |
| VRR_P_H | 21488.5 ± 1164.3 | 12636.3 ± 416.1 | 10960.1 ± 564.7 | 9659.8 ± 404.1 | 7844.7 ± 309.0 | 7646.9 ± 287.0 | 1.70 ± 0.11 | 1.96 ± 0.15 | 2.22 ± 0.15 | 2.74 ± 0.18 | 2.81 ± 0.19 |
| VRR_S_I | 8326.9 ± 443.2 | 7766.8 ± 327.3 | 5653.5 ± 622.4 | 4618.7 ± 173.6 | 4654.4 ± 55.2 | 4636.7 ± 68.2 | 1.07 ± 0.07 | 1.47 ± 0.18 | 1.80 ± 0.12 | 1.79 ± 0.10 | 1.80 ± 0.10 |
| VRR_D_H | 72330.6 ± 906.2 | 31846.8 ± 981.2 | 30965.1 ± 1247.4 | 30018.2 ± 908.9 | 34969.1 ± 11436.1 | 29471.8 ± 405.6 | 2.27 ± 0.08 | 2.34 ± 0.10 | 2.41 ± 0.08 | 2.07 ± 0.68 | 2.45 ± 0.05 |
| VRR_F_G | 100281.1 ± 737.9 | 57414.1 ± 614.3 | 30009.0 ± 953.7 | 30181.1 ± 392.8 | 20492.4 ± 777.9 | 21568.4 ± 1890.2 | 1.75 ± 0.02 | 3.34 ± 0.11 | 3.32 ± 0.05 | 4.89 ± 0.19 | 4.65 ± 0.41 |
| VRR_G_F | 123762.3 ± 927.3 | 58135.3 ± 879.4 | 25543.0 ± 736.0 | 25695.0 ± 302.4 | 17633.1 ± 1011.7 | 17035.9 ± 777.3 | 2.13 ± 0.04 | 4.85 ± 0.14 | 4.82 ± 0.07 | 7.02 ± 0.41 | 7.26 ± 0.34 |
| VRR_H_D | 108409.0 ± 809.9 | 32449.4 ± 612.5 | 22231.1 ± 1159.3 | 21527.5 ± 468.4 | 17814.2 ± 564.3 | 23410.0 ± 12888.2 | 3.34 ± 0.07 | 4.88 ± 0.26 | 5.04 ± 0.12 | 6.09 ± 0.20 | 4.63 ± 2.55 |
| VRR_I_P | 64058.0 ± 970.8 | 22620.6 ± 777.3 | 15940.1 ± 368.2 | 15005.8 ± 519.7 | 12731.6 ± 747.8 | 13095.1 ± 809.6 | 2.83 ± 0.11 | 4.02 ± 0.11 | 4.27 ± 0.16 | 5.03 ± 0.31 | 4.89 ± 0.31 |
| VRR_J_S | 14190.4 ± 189.2 | 14804.6 ± 310.4 | 8775.1 ± 374.8 | 7385.5 ± 282.0 | 7301.6 ± 234.8 | 7246.8 ± 97.9 | 0.96 ± 0.02 | 1.62 ± 0.07 | 1.92 ± 0.08 | 1.94 ± 0.07 | 1.96 ± 0.04 |
| VRR_P_I | 36426.6 ± 1563.5 | 23728.8 ± 618.8 | 19066.4 ± 379.3 | 17780.5 ± 608.6 | 15127.1 ± 361.5 | 15002.5 ± 407.8 | 1.54 ± 0.08 | 1.91 ± 0.09 | 2.05 ± 0.11 | 2.41 ± 0.12 | 2.43 ± 0.12 |
| VRR_S_J | 14402.9 ± 605.7 | 14933.7 ± 293.8 | 8485.2 ± 214.3 | 7205.3 ± 204.0 | 7276.3 ± 82.2 | 7351.0 ± 156.4 | 0.96 ± 0.04 | 1.70 ± 0.08 | 2.00 ± 0.10 | 1.98 ± 0.09 | 1.96 ± 0.09 |
| VRR_D_I | 125412.6 ± 393.6 | 49287.6 ± 3319.5 | 45518.6 ± 2421.4 | 44194.1 ± 677.4 | 30620.1 ± 1659.6 | 30587.4 ± 795.6 | 2.54 ± 0.17 | 2.76 ± 0.15 | 2.84 ± 0.04 | 4.10 ± 0.22 | 4.10 ± 0.11 |
| VRR_F_H | 196133.0 ± 567.8 | 87708.0 ± 491.6 | 54976.7 ± 843.7 | 52979.8 ± 2851.4 | 49310.1 ± 1029.4 | 49163.9 ± 749.8 | 2.24 ± 0.01 | 3.57 ± 0.06 | 3.70 ± 0.20 | 3.98 ± 0.08 | 3.99 ± 0.06 |
| VRR_G_G | 221023.4 ± 522.5 | 140616.8 ± 8236.4 | 45507.7 ± 783.5 | 46491.6 ± 3088.4 | 32522.7 ± 1634.4 | 33861.8 ± 1541.2 | 1.57 ± 0.09 | 4.86 ± 0.08 | 4.75 ± 0.32 | 6.80 ± 0.34 | 6.53 ± 0.30 |
| VRR_H_F | 225300.8 ± 868.6 | 87810.0 ± 1559.5 | 38442.0 ± 1041.2 | 37892.1 ± 584.3 | 27071.9 ± 1608.5 | 25925.5 ± 1317.1 | 2.57 ± 0.05 | 5.86 ± 0.16 | 5.95 ± 0.09 | 8.32 ± 0.50 | 8.69 ± 0.44 |
| VRR_I_D | 195467.3 ± 232.3 | 66849.6 ± 38431.0 | 30841.2 ± 473.2 | 28463.4 ± 405.4 | 22079.3 ± 1552.5 | 21731.6 ± 1558.9 | 2.92 ± 1.68 | 6.34 ± 0.10 | 6.87 ± 0.10 | 8.85 ± 0.62 | 8.99 ± 0.65 |
| VRR_J_P | 105363.8 ± 268.3 | 36154.8 ± 932.7 | 22884.7 ± 475.8 | 21478.1 ± 261.7 | 17795.2 ± 501.6 | 17852.9 ± 553.7 | 2.91 ± 0.08 | 4.60 ± 0.10 | 4.91 ± 0.06 | 5.92 ± 0.17 | 5.90 ± 0.18 |
| VRR_K_S | 23410.8 ± 514.2 | 25324.7 ± 759.6 | 13219.0 ± 437.6 | 11906.6 ± 688.7 | 10784.2 ± 381.8 | 10863.0 ± 475.9 | 0.92 ± 0.03 | 1.77 ± 0.07 | 1.97 ± 0.12 | 2.17 ± 0.09 | 2.16 ± 0.11 |
| VRR_P_J | 71623.1 ± 553.2 | 36690.4 ± 418.7 | 26458.9 ± 652.0 | 24321.6 ± 490.6 | 22151.8 ± 872.5 | 21829.4 ± 658.1 | 1.95 ± 0.03 | 2.71 ± 0.07 | 2.94 ± 0.06 | 3.23 ± 0.13 | 3.28 ± 0.10 |
| VRR_S_K | 23005.4 ± 558.6 | 25570.9 ± 587.5 | 13171.9 ± 349.9 | 12310.6 ± 679.9 | 10800.5 ± 327.1 | 10713.2 ± 217.1 | 0.90 ± 0.03 | 1.75 ± 0.06 | 1.87 ± 0.11 | 2.13 ± 0.08 | 2.15 ± 0.07 |
| VRR_P_S_SAMECENTER | 349.2 ± 69.9 | 330.4 ± 44.9 | 332.3 ± 61.8 | 344.0 ± 63.0 | 337.4 ± 63.1 | 310.6 ± 5.6 | 1.06 ± 0.26 | 1.05 ± 0.29 | 1.02 ± 0.28 | 1.04 ± 0.28 | 1.12 ± 0.23 |
| VRR_S_P_SAMECENTER | 350.6 ± 76.5 | 354.8 ± 52.8 | 337.5 ± 62.3 | 353.6 ± 78.4 | 340.6 ± 57.4 | 310.9 ± 9.4 | 0.99 ± 0.26 | 1.04 ± 0.30 | 0.99 ± 0.31 | 1.03 ± 0.28 | 1.13 ± 0.25 |
| VRR_D_S_SAMECENTER | 624.0 ± 75.0 | 637.3 ± 94.7 | 658.6 ± 87.4 | 670.6 ± 88.4 | 687.0 ± 78.6 | 620.4 ± 27.7 | 0.98 ± 0.19 | 0.95 ± 0.17 | 0.93 ± 0.17 | 0.91 ± 0.15 | 1.01 ± 0.13 |
| VRR_P_P_SAMECENTER | 788.6 ± 118.1 | 793.4 ± 144.3 | 840.7 ± 137.2 | 796.5 ± 41.5 | 842.2 ± 115.9 | 790.4 ± 60.6 | 0.99 ± 0.23 | 0.94 ± 0.21 | 0.99 ± 0.16 | 0.94 ± 0.19 | 1.00 ± 0.17 |
| VRR_S_D_SAMECENTER | 642.2 ± 90.0 | 644.2 ± 117.0 | 668.4 ± 82.4 | 663.2 ± 74.4 | 702.5 ± 77.2 | 640.0 ± 43.2 | 1.00 ± 0.23 | 0.96 ± 0.18 | 0.97 ± 0.17 | 0.91 ± 0.16 | 1.00 ± 0.16 |
| VRR_D_P_SAMECENTER | 1127.1 ± 63.0 | 1338.6 ± 160.6 | 1482.0 ± 129.0 | 1474.5 ± 121.2 | 1438.0 ± 102.3 | 1481.4 ± 59.6 | 0.84 ± 0.11 | 0.76 ± 0.08 | 0.76 ± 0.08 | 0.78 ± 0.07 | 0.76 ± 0.05 |
| VRR_F_S_SAMECENTER | 1141.2 ± 125.6 | 1166.2 ± 111.2 | 1149.5 ± 55.7 | 1177.6 ± 89.6 | 1208.4 ± 153.4 | 1189.4 ± 84.8 | 0.98 ± 0.14 | 0.99 ± 0.12 | 0.97 ± 0.13 | 0.94 ± 0.16 | 0.96 ± 0.13 |
| VRR_P_D_SAMECENTER | 1075.9 ± 155.3 | 1157.2 ± 175.0 | 1378.7 ± 172.8 | 1448.4 ± 204.2 | 1444.7 ± 158.2 | 1433.9 ± 114.7 | 0.93 ± 0.19 | 0.78 ± 0.15 | 0.74 ± 0.15 | 0.74 ± 0.13 | 0.75 ± 0.12 |
| VRR_S_F_SAMECENTER | 1118.8 ± 120.8 | 1158.6 ± 88.6 | 1190.8 ± 153.7 | 1247.8 ± 176.7 | 1257.3 ± 145.3 | 1188.8 ± 98.4 | 0.97 ± 0.13 | 0.94 ± 0.16 | 0.90 ± 0.16 | 0.89 ± 0.14 | 0.94 ± 0.13 |
| VRR_D_D_SAMECENTER | 1768.1 ± 196.6 | 1915.7 ± 194.9 | 1817.7 ± 283.7 | 1788.6 ± 219.7 | 1925.9 ± 84.8 | 1952.4 ± 60.9 | 0.92 ± 0.14 | 0.97 ± 0.19 | 0.99 ± 0.16 | 0.92 ± 0.11 | 0.91 ± 0.10 |
| VRR_F_P_SAMECENTER | 1590.9 ± 86.6 | 1707.1 ± 38.3 | 1789.6 ± 212.5 | 1619.9 ± 91.3 | 1902.0 ± 96.1 | 1862.2 ± 126.8 | 0.93 ± 0.05 | 0.89 ± 0.12 | 0.98 ± 0.08 | 0.84 ± 0.06 | 0.85 ± 0.07 |
| VRR_G_S_SAMECENTER | 1425.7 ± 136.1 | 1317.9 ± 74.8 | 1425.7 ± 92.3 | 1407.9 ± 60.3 | 1448.0 ± 103.3 | 1492.3 ± 141.3 | 1.08 ± 0.12 | 1.00 ± 0.12 | 1.01 ± 0.11 | 0.98 ± 0.12 | 0.96 ± 0.13 |
| VRR_P_F_SAMECENTER | 1622.9 ± 276.0 | 1602.9 ± 271.7 | 1581.1 ± 187.1 | 1562.2 ± 165.2 | 1830.3 ± 130.9 | 1888.0 ± 151.0 | 1.01 ± 0.24 | 1.03 ± 0.21 | 1.04 ± 0.21 | 0.89 ± 0.16 | 0.86 ± 0.16 |
| VRR_S_G_SAMECENTER | 1381.5 ± 101.8 | 1371.3 ± 37.1 | 1409.6 ± 107.9 | 1449.2 ± 102.5 | 1427.2 ± 73.0 | 1455.7 ± 138.1 | 1.01 ± 0.08 | 0.98 ± 0.10 | 0.95 ± 0.10 | 0.97 ± 0.09 | 0.95 ± 0.11 |
| VRR_D_F_SAMECENTER | 4163.1 ± 240.0 | 3692.7 ± 160.6 | 3767.4 ± 172.4 | 3906.0 ± 225.7 | 3211.2 ± 318.9 | 3371.2 ± 325.7 | 1.13 ± 0.08 | 1.11 ± 0.08 | 1.07 ± 0.09 | 1.30 ± 0.15 | 1.23 ± 0.14 |
| VRR_F_D_SAMECENTER | 4074.3 ± 287.0 | 3792.9 ± 285.9 | 3945.4 ± 58.8 | 4201.6 ± 230.7 | 3051.5 ± 307.3 | 2887.6 ± 99.3 | 1.07 ± 0.11 | 1.03 ± 0.07 | 0.97 ± 0.09 | 1.34 ± 0.16 | 1.41 ± 0.11 |
| VRR_G_P_SAMECENTER | 2326.1 ± 54.3 | 2624.1 ± 220.8 | 2425.2 ± 177.2 | 2618.7 ± 132.6 | 2233.7 ± 82.7 | 2193.0 ± 35.4 | 0.89 ± 0.08 | 0.96 ± 0.07 | 0.89 ± 0.05 | 1.04 ± 0.05 | 1.06 ± 0.03 |
| VRR_H_S_SAMECENTER | 2100.3 ± 475.1 | 2101.3 ± 444.5 | 2297.8 ± 517.6 | 2240.3 ± 518.7 | 2082.8 ± 445.0 | 2162.5 ± 417.8 | 1.00 ± 0.31 | 0.91 ± 0.29 | 0.94 ± 0.30 | 1.01 ± 0.31 | 0.97 ± 0.29 |
| VRR_P_G_SAMECENTER | 2478.0 ± 172.2 | 2560.6 ± 279.8 | 2296.8 ± 155.1 | 2770.1 ± 204.6 | 2391.0 ± 279.4 | 2801.3 ± 323.0 | 0.97 ± 0.13 | 1.08 ± 0.10 | 0.89 ± 0.09 | 1.04 ± 0.14 | 0.88 ± 0.12 |
| VRR_S_H_SAMECENTER | 1814.1 ± 219.4 | 1850.2 ± 184.8 | 1928.4 ± 225.3 | 2055.1 ± 308.8 | 1780.6 ± 166.5 | 1858.7 ± 249.2 | 0.98 ± 0.15 | 0.94 ± 0.16 | 0.88 ± 0.17 | 1.02 ± 0.16 | 0.98 ± 0.18 |
| VRR_D_G_SAMECENTER | 9783.7 ± 270.4 | 9333.8 ± 443.7 | 9511.3 ± 315.7 | 9673.4 ± 440.6 | 7339.6 ± 373.6 | 7177.1 ± 540.1 | 1.05 ± 0.06 | 1.03 ± 0.04 | 1.01 ± 0.05 | 1.33 ± 0.08 | 1.36 ± 0.11 |
| VRR_F_F_SAMECENTER | 10529.9 ± 644.7 | 9851.0 ± 695.6 | 10531.8 ± 606.7 | 11055.9 ± 340.8 | 7469.3 ± 258.0 | 7662.5 ± 406.9 | 1.07 ± 0.10 | 1.00 ± 0.08 | 0.95 ± 0.07 | 1.41 ± 0.10 | 1.37 ± 0.11 |
| VRR_G_D_SAMECENTER | 8897.5 ± 478.4 | 9678.4 ± 601.9 | 9333.7 ± 652.6 | 10071.6 ± 486.1 | 7232.3 ± 325.1 | 7083.4 ± 370.5 | 0.92 ± 0.08 | 0.95 ± 0.08 | 0.88 ± 0.06 | 1.23 ± 0.09 | 1.26 ± 0.09 |
| VRR_H_P_SAMECENTER | 5497.0 ± 351.0 | 5246.9 ± 241.0 | 5970.8 ± 450.7 | 4957.2 ± 303.2 | 3770.8 ± 143.2 | 3739.2 ± 113.1 | 1.05 ± 0.08 | 0.92 ± 0.09 | 1.11 ± 0.10 | 1.46 ± 0.11 | 1.47 ± 0.10 |
| VRR_I_S_SAMECENTER | 2419.8 ± 425.2 | 2279.6 ± 291.6 | 2601.1 ± 355.9 | 2017.3 ± 102.0 | 2096.1 ± 107.5 | 2069.6 ± 109.5 | 1.06 ± 0.23 | 0.93 ± 0.21 | 1.20 ± 0.22 | 1.15 ± 0.21 | 1.17 ± 0.21 |
| VRR_P_H_SAMECENTER | 5633.3 ± 225.7 | 5396.5 ± 239.5 | 6424.8 ± 212.9 | 5049.2 ± 103.9 | 3737.4 ± 138.6 | 3724.2 ± 193.2 | 1.04 ± 0.06 | 0.88 ± 0.05 | 1.12 ± 0.05 | 1.51 ± 0.08 | 1.51 ± 0.10 |
| VRR_S_I_SAMECENTER | 2251.7 ± 119.4 | 2364.5 ± 139.3 | 2692.9 ± 339.6 | 2033.3 ± 93.6 | 2142.2 ± 131.8 | 2075.0 ± 75.4 | 0.95 ± 0.08 | 0.84 ± 0.11 | 1.11 ± 0.08 | 1.05 ± 0.09 | 1.09 ± 0.07 |
| VRR_D_H_SAMECENTER | 15228.7 ± 369.3 | 14997.4 ± 220.8 | 14826.3 ± 448.6 | 14951.4 ± 596.2 | 9399.8 ± 526.0 | 9090.2 ± 314.8 | 1.02 ± 0.03 | 1.03 ± 0.04 | 1.02 ± 0.05 | 1.62 ± 0.10 | 1.68 ± 0.07 |
| VRR_F_G_SAMECENTER | 16019.2 ± 317.0 | 15756.8 ± 203.5 | 15837.7 ± 592.9 | 16117.8 ± 569.8 | 8104.2 ± 151.9 | 8075.1 ± 131.6 | 1.02 ± 0.02 | 1.01 ± 0.04 | 0.99 ± 0.04 | 1.98 ± 0.05 | 1.98 ± 0.05 |
| VRR_G_F_SAMECENTER | 16514.5 ± 617.5 | 16284.8 ± 435.3 | 16324.0 ± 550.7 | 15937.2 ± 256.3 | 8464.8 ± 489.9 | 8246.9 ± 555.6 | 1.01 ± 0.05 | 1.01 ± 0.05 | 1.04 ± 0.04 | 1.95 ± 0.13 | 2.00 ± 0.15 |
| VRR_H_D_SAMECENTER | 14537.2 ± 155.5 | 14500.0 ± 251.7 | 13898.9 ± 449.4 | 14785.3 ± 552.3 | 9223.4 ± 183.6 | 9748.0 ± 718.7 | 1.00 ± 0.02 | 1.05 ± 0.04 | 0.98 ± 0.04 | 1.58 ± 0.04 | 1.49 ± 0.11 |
| VRR_I_P_SAMECENTER | 10755.0 ± 316.6 | 10484.3 ± 570.6 | 10579.0 ± 228.7 | 10625.4 ± 621.3 | 7987.6 ± 347.4 | 7891.0 ± 233.5 | 1.03 ± 0.06 | 1.02 ± 0.04 | 1.01 ± 0.07 | 1.35 ± 0.07 | 1.36 ± 0.06 |
| VRR_J_S_SAMECENTER | 4946.5 ± 214.4 | 4592.1 ± 370.4 | 4701.8 ± 366.0 | 3974.9 ± 221.3 | 3972.8 ± 644.1 | 4151.2 ± 534.9 | 1.08 ± 0.10 | 1.05 ± 0.09 | 1.24 ± 0.09 | 1.25 ± 0.21 | 1.19 ± 0.16 |
| VRR_P_I_SAMECENTER | 10841.2 ± 340.9 | 11498.1 ± 397.9 | 11173.8 ± 665.9 | 10587.5 ± 656.3 | 8093.2 ± 251.7 | 7986.5 ± 378.1 | 0.94 ± 0.04 | 0.97 ± 0.07 | 1.02 ± 0.07 | 1.34 ± 0.06 | 1.36 ± 0.08 |
| VRR_S_J_SAMECENTER | 4809.3 ± 450.1 | 4479.7 ± 230.0 | 4687.2 ± 258.4 | 3796.9 ± 244.9 | 4030.5 ± 601.6 | 3908.9 ± 398.4 | 1.07 ± 0.11 | 1.03 ± 0.11 | 1.27 ± 0.14 | 1.19 ± 0.21 | 1.23 ± 0.17 |
| VRR_D_I_SAMECENTER | 21242.9 ± 437.6 | 21220.2 ± 576.4 | 21266.2 ± 351.7 | 20413.6 ± 311.9 | 12809.9 ± 1572.4 | 11305.7 ± 308.1 | 1.00 ± 0.03 | 1.00 ± 0.03 | 1.04 ± 0.03 | 1.66 ± 0.21 | 1.88 ± 0.06 |
| VRR_F_H_SAMECENTER | 23128.2 ± 596.1 | 23218.3 ± 488.2 | 22676.7 ± 560.3 | 23318.2 ± 151.5 | 13289.9 ± 1501.1 | 13965.1 ± 1458.1 | 1.00 ± 0.03 | 1.02 ± 0.04 | 0.99 ± 0.03 | 1.74 ± 0.20 | 1.66 ± 0.18 |
| VRR_G_G_SAMECENTER | 23398.7 ± 625.2 | 23794.7 ± 278.3 | 23258.5 ± 382.9 | 22690.1 ± 387.8 | 14151.9 ± 1720.6 | 13572.2 ± 1083.3 | 0.98 ± 0.03 | 1.01 ± 0.03 | 1.03 ± 0.03 | 1.65 ± 0.21 | 1.72 ± 0.15 |
| VRR_H_F_SAMECENTER | 23229.6 ± 297.0 | 23078.3 ± 234.9 | 22948.1 ± 481.7 | 22182.7 ± 335.7 | 14665.0 ± 1838.0 | 14068.0 ± 1513.0 | 1.01 ± 0.02 | 1.01 ± 0.02 | 1.05 ± 0.02 | 1.58 ± 0.20 | 1.65 ± 0.18 |
| VRR_I_D_SAMECENTER | 21193.1 ± 250.5 | 21153.6 ± 204.8 | 20978.5 ± 428.9 | 20075.6 ± 445.5 | 11586.0 ± 857.2 | 11677.9 ± 983.2 | 1.00 ± 0.02 | 1.01 ± 0.02 | 1.06 ± 0.03 | 1.83 ± 0.14 | 1.81 ± 0.15 |
| VRR_J_P_SAMECENTER | 16987.9 ± 460.0 | 17484.1 ± 608.1 | 16280.2 ± 563.0 | 16971.7 ± 491.5 | 11437.6 ± 330.3 | 11192.6 ± 352.1 | 0.97 ± 0.04 | 1.04 ± 0.05 | 1.00 ± 0.04 | 1.49 ± 0.06 | 1.52 ± 0.06 |
| VRR_K_S_SAMECENTER | 7646.1 ± 226.0 | 8488.1 ± 485.3 | 6836.3 ± 68.0 | 6343.0 ± 396.4 | 5816.0 ± 239.6 | 5649.9 ± 215.3 | 0.90 ± 0.06 | 1.12 ± 0.03 | 1.21 ± 0.08 | 1.31 ± 0.07 | 1.35 ± 0.07 |
| VRR_P_J_SAMECENTER | 17972.7 ± 273.4 | 18213.3 ± 197.6 | 16955.9 ± 152.1 | 17201.9 ± 348.0 | 11642.5 ± 367.4 | 11698.4 ± 637.5 | 0.99 ± 0.02 | 1.06 ± 0.02 | 1.04 ± 0.03 | 1.54 ± 0.05 | 1.54 ± 0.09 |
| VRR_S_K_SAMECENTER | 7911.6 ± 477.7 | 8755.0 ± 511.5 | 6963.8 ± 181.2 | 6162.2 ± 89.6 | 5883.0 ± 294.4 | 5705.8 ± 205.4 | 0.90 ± 0.08 | 1.14 ± 0.07 | 1.28 ± 0.08 | 1.34 ± 0.11 | 1.39 ± 0.10 |

