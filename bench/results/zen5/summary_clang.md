## cxx: clang++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  points: 128000  repeats: 5

Excluded kernels: VRR_S_S, VRR_S_S_SAMECENTER.

Times: mean ± sample standard deviation over 5 repeats, us for 128000 grid points (1000 kernel calls of 128 points).

Precision: median (max) relative standard deviation of the timings over all kernels

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| orig | 4.45% (33.0%) | 4.88% (40.3%) | 4.94% (60.8%) | 4.86% (15.9%) | 5.52% (16.2%) | 7.04% (20.9%) |
| ng1 | 3.82% (31.9%) | 3.76% (14.6%) | 4.06% (17.9%) | 4.89% (35.9%) | 4.32% (22.6%) | 6.34% (20.2%) |
| ng_alg | 3.77% (22.5%) | 3.56% (11.6%) | 3.91% (17.9%) | 4.23% (21.0%) | 4.59% (13.5%) | 6.84% (24.8%) |
| ng_untiled | 5.28% (26.6%) | 3.91% (12.2%) | 4.32% (17.7%) | 4.46% (18.1%) | 4.70% (13.0%) | 5.71% (19.4%) |
| ng_greedy | 5.10% (24.5%) | 4.22% (18.7%) | 3.11% (14.3%) | 3.60% (19.2%) | 3.44% (24.8%) | 4.70% (20.4%) |
| ng | 4.16% (40.5%) | 3.73% (19.7%) | 3.57% (36.3%) | 3.37% (49.1%) | 3.28% (25.5%) | 4.25% (16.3%) |

### ng1 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.53 [0.97 .. 3.11] | 1.49 [0.98 .. 2.91] | 1.37 [0.87 .. 2.52] | 1.62 [0.97 .. 3.28] | 1.55 [0.96 .. 3.10] | 1.47 [0.99 .. 2.79] |
| VRR same-center | 1.00 [0.90 .. 1.14] | 1.00 [0.91 .. 1.10] | 0.99 [0.86 .. 1.16] | 1.02 [0.86 .. 1.17] | 1.00 [0.91 .. 1.12] | 1.02 [0.89 .. 1.29] |
| HRR | 1.17 [0.97 .. 1.48] | 1.22 [1.03 .. 1.53] | 1.19 [0.97 .. 1.45] | 1.25 [1.03 .. 1.57] | 1.28 [1.01 .. 1.60] | 1.26 [0.90 .. 1.59] |
| HRR same-center | 1.00 [0.96 .. 1.06] | 1.01 [0.98 .. 1.05] | 1.03 [0.91 .. 1.14] | 1.02 [0.96 .. 1.15] | 1.00 [0.94 .. 1.09] | 0.97 [0.81 .. 1.12] |
| all | 1.17 [0.90 .. 3.11] | 1.18 [0.91 .. 2.91] | 1.14 [0.86 .. 2.52] | 1.22 [0.86 .. 3.28] | 1.20 [0.91 .. 3.10] | 1.18 [0.81 .. 2.79] |

#### ng1 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.01 | 1.08 | 1.34 | 1.80 | 1.59 | 1.51 | 1.60 | 1.76 |
| VRR | double n=2 |  | 1.12 | 1.05 | 1.32 | 1.60 | 1.53 | 1.46 | 1.60 | 1.69 |
| VRR | double n=10 |  | 0.93 | 1.03 | 1.23 | 1.43 | 1.37 | 1.33 | 1.51 | 1.60 |
| VRR | float n=1 |  | 1.12 | 1.08 | 1.34 | 1.71 | 1.62 | 1.69 | 1.75 | 1.89 |
| VRR | float n=2 |  | 1.10 | 1.02 | 1.29 | 1.62 | 1.54 | 1.61 | 1.70 | 1.83 |
| VRR | float n=10 |  | 1.15 | 1.06 | 1.25 | 1.49 | 1.46 | 1.49 | 1.58 | 1.72 |
| VRR same-center | double n=1 |  | 1.02 | 0.95 | 0.96 | 0.98 | 1.05 | 1.02 | 1.01 | 1.00 |
| VRR same-center | double n=2 |  | 0.99 | 0.98 | 1.03 | 0.96 | 0.99 | 1.01 | 1.01 | 1.00 |
| VRR same-center | double n=10 |  | 1.00 | 1.01 | 1.02 | 1.01 | 0.96 | 1.00 | 0.97 | 0.99 |
| VRR same-center | float n=1 |  | 1.02 | 0.99 | 1.05 | 1.07 | 1.00 | 1.07 | 0.99 | 1.01 |
| VRR same-center | float n=2 |  | 1.00 | 1.00 | 0.99 | 1.00 | 0.98 | 1.01 | 0.99 | 1.04 |
| VRR same-center | float n=10 |  | 0.98 | 0.99 | 1.07 | 1.04 | 0.97 | 1.01 | 1.01 | 1.04 |
| HRR | double n=1 |  |  | 1.14 | 1.00 | 1.43 | 1.31 | 1.18 | 1.10 | 1.09 |
| HRR | double n=2 |  |  | 1.12 | 1.04 | 1.50 | 1.32 | 1.24 | 1.17 | 1.16 |
| HRR | double n=10 |  |  | 0.97 | 1.00 | 1.37 | 1.22 | 1.20 | 1.18 | 1.21 |
| HRR | float n=1 |  |  | 1.12 | 1.05 | 1.51 | 1.45 | 1.23 | 1.19 | 1.18 |
| HRR | float n=2 |  |  | 1.11 | 1.01 | 1.53 | 1.44 | 1.26 | 1.24 | 1.24 |
| HRR | float n=10 |  |  | 0.90 | 0.94 | 1.45 | 1.41 | 1.28 | 1.25 | 1.25 |
| HRR same-center | double n=1 |  |  | 1.05 | 0.99 | 0.99 | 1.02 | 1.00 | 1.00 | 0.98 |
| HRR same-center | double n=2 |  |  | 0.98 | 1.02 | 0.99 | 1.03 | 1.02 | 1.03 | 1.01 |
| HRR same-center | double n=10 |  |  | 1.03 | 1.01 | 1.04 | 1.01 | 1.02 | 1.03 | 1.06 |
| HRR same-center | float n=1 |  |  | 1.03 | 1.04 | 1.00 | 1.00 | 1.00 | 1.04 | 1.02 |
| HRR same-center | float n=2 |  |  | 1.03 | 1.03 | 0.98 | 1.00 | 0.98 | 1.00 | 1.02 |
| HRR same-center | float n=10 |  |  | 1.04 | 0.99 | 1.03 | 0.95 | 0.90 | 0.97 | 1.00 |

### ng_alg vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.79 [0.99 .. 3.32] | 1.82 [0.99 .. 3.72] | 1.67 [0.92 .. 3.80] | 2.01 [1.07 .. 4.11] | 1.98 [1.05 .. 4.67] | 1.83 [0.94 .. 4.56] |
| VRR same-center | 1.03 [0.93 .. 1.52] | 1.02 [0.93 .. 1.56] | 1.00 [0.83 .. 1.43] | 1.06 [0.87 .. 1.63] | 1.03 [0.92 .. 1.56] | 1.01 [0.85 .. 1.49] |
| HRR | 1.27 [0.93 .. 1.60] | 1.42 [1.11 .. 1.80] | 1.45 [0.96 .. 1.75] | 1.44 [1.06 .. 1.84] | 1.55 [1.07 .. 1.97] | 1.58 [0.95 .. 2.00] |
| HRR same-center | 1.05 [0.98 .. 1.21] | 1.07 [0.96 .. 1.37] | 1.11 [0.95 .. 1.57] | 1.10 [0.93 .. 1.37] | 1.10 [0.94 .. 1.43] | 1.08 [0.90 .. 1.47] |
| all | 1.28 [0.93 .. 3.32] | 1.31 [0.93 .. 3.72] | 1.28 [0.83 .. 3.80] | 1.38 [0.87 .. 4.11] | 1.38 [0.92 .. 4.67] | 1.34 [0.85 .. 4.56] |

#### ng_alg vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.04 | 1.06 | 1.45 | 2.01 | 1.85 | 1.78 | 1.95 | 2.23 |
| VRR | double n=2 |  | 1.11 | 1.06 | 1.42 | 1.89 | 1.82 | 1.89 | 2.03 | 2.33 |
| VRR | double n=10 |  | 0.93 | 1.09 | 1.27 | 1.73 | 1.55 | 1.71 | 1.91 | 2.23 |
| VRR | float n=1 |  | 1.16 | 1.14 | 1.48 | 1.98 | 2.00 | 2.14 | 2.33 | 2.66 |
| VRR | float n=2 |  | 1.11 | 1.08 | 1.41 | 1.94 | 1.95 | 2.13 | 2.32 | 2.67 |
| VRR | float n=10 |  | 1.14 | 1.02 | 1.24 | 1.76 | 1.87 | 1.91 | 2.10 | 2.52 |
| VRR same-center | double n=1 |  | 1.02 | 0.99 | 1.03 | 0.98 | 1.02 | 1.07 | 0.99 | 1.10 |
| VRR same-center | double n=2 |  | 1.04 | 1.00 | 1.04 | 0.98 | 1.01 | 1.01 | 0.99 | 1.09 |
| VRR same-center | double n=10 |  | 1.06 | 1.02 | 1.00 | 1.01 | 0.96 | 0.99 | 0.95 | 1.07 |
| VRR same-center | float n=1 |  | 1.02 | 1.06 | 1.06 | 1.07 | 1.06 | 1.08 | 1.00 | 1.13 |
| VRR same-center | float n=2 |  | 0.99 | 1.05 | 1.01 | 1.01 | 1.00 | 0.99 | 1.00 | 1.14 |
| VRR same-center | float n=10 |  | 1.07 | 1.01 | 1.03 | 0.94 | 0.99 | 0.96 | 0.98 | 1.11 |
| HRR | double n=1 |  |  | 1.15 | 1.13 | 1.58 | 1.44 | 1.30 | 1.24 | 1.15 |
| HRR | double n=2 |  |  | 1.15 | 1.12 | 1.75 | 1.60 | 1.47 | 1.41 | 1.33 |
| HRR | double n=10 |  |  | 0.96 | 1.01 | 1.65 | 1.60 | 1.41 | 1.45 | 1.54 |
| HRR | float n=1 |  |  | 1.06 | 1.14 | 1.71 | 1.68 | 1.48 | 1.38 | 1.37 |
| HRR | float n=2 |  |  | 1.12 | 1.07 | 1.86 | 1.74 | 1.56 | 1.57 | 1.54 |
| HRR | float n=10 |  |  | 0.95 | 1.01 | 1.76 | 1.79 | 1.63 | 1.63 | 1.63 |
| HRR same-center | double n=1 |  |  | 1.08 | 1.06 | 1.04 | 1.03 | 1.00 | 1.01 | 1.12 |
| HRR same-center | double n=2 |  |  | 1.02 | 1.08 | 1.01 | 1.04 | 1.01 | 1.03 | 1.21 |
| HRR same-center | double n=10 |  |  | 1.08 | 1.01 | 1.05 | 1.03 | 1.04 | 1.04 | 1.35 |
| HRR same-center | float n=1 |  |  | 1.05 | 1.02 | 1.07 | 1.09 | 1.02 | 1.03 | 1.29 |
| HRR same-center | float n=2 |  |  | 1.07 | 1.00 | 1.04 | 1.05 | 1.01 | 1.00 | 1.35 |
| HRR same-center | float n=10 |  |  | 1.04 | 1.05 | 1.01 | 0.93 | 1.00 | 0.98 | 1.38 |

### ng_untiled vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.26 [0.95 .. 6.26] | 2.18 [0.95 .. 6.01] | 1.94 [0.94 .. 5.07] | 2.32 [1.04 .. 6.17] | 2.24 [1.05 .. 5.86] | 2.01 [0.96 .. 4.69] |
| VRR same-center | 1.09 [0.93 .. 2.29] | 1.09 [0.91 .. 2.02] | 1.09 [0.90 .. 1.65] | 1.10 [0.82 .. 2.22] | 1.10 [0.89 .. 2.09] | 1.08 [0.86 .. 2.00] |
| HRR | 1.33 [1.05 .. 1.62] | 1.48 [1.11 .. 1.81] | 1.55 [0.93 .. 1.88] | 1.46 [1.09 .. 1.76] | 1.59 [1.07 .. 1.96] | 1.62 [0.94 .. 2.03] |
| HRR same-center | 1.07 [0.96 .. 1.37] | 1.11 [0.97 .. 1.50] | 1.20 [1.00 .. 1.54] | 1.18 [0.98 .. 1.67] | 1.21 [0.98 .. 1.80] | 1.23 [0.87 .. 1.91] |
| all | 1.41 [0.93 .. 6.26] | 1.43 [0.91 .. 6.01] | 1.42 [0.90 .. 5.07] | 1.48 [0.82 .. 6.17] | 1.50 [0.89 .. 5.86] | 1.45 [0.86 .. 4.69] |

#### ng_untiled vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.05 | 1.05 | 1.47 | 2.15 | 2.16 | 2.36 | 2.84 | 3.47 |
| VRR | double n=2 |  | 1.10 | 1.04 | 1.43 | 2.03 | 2.12 | 2.23 | 2.79 | 3.30 |
| VRR | double n=10 |  | 0.94 | 1.08 | 1.27 | 1.98 | 1.85 | 1.92 | 2.40 | 2.85 |
| VRR | float n=1 |  | 1.15 | 1.12 | 1.49 | 2.05 | 2.20 | 2.42 | 3.01 | 3.57 |
| VRR | float n=2 |  | 1.11 | 1.08 | 1.40 | 2.04 | 2.17 | 2.33 | 2.94 | 3.38 |
| VRR | float n=10 |  | 1.12 | 1.03 | 1.28 | 1.92 | 2.12 | 2.01 | 2.45 | 2.89 |
| VRR same-center | double n=1 |  | 1.02 | 0.97 | 1.00 | 0.99 | 1.02 | 1.04 | 1.17 | 1.29 |
| VRR same-center | double n=2 |  | 1.04 | 1.01 | 1.03 | 0.98 | 0.98 | 1.05 | 1.15 | 1.28 |
| VRR same-center | double n=10 |  | 1.06 | 1.01 | 1.01 | 1.00 | 1.04 | 1.10 | 1.07 | 1.25 |
| VRR same-center | float n=1 |  | 1.02 | 1.06 | 1.07 | 1.07 | 1.00 | 1.16 | 1.09 | 1.21 |
| VRR same-center | float n=2 |  | 0.99 | 1.05 | 1.02 | 1.00 | 0.95 | 1.20 | 1.07 | 1.30 |
| VRR same-center | float n=10 |  | 1.05 | 1.02 | 1.04 | 0.93 | 0.95 | 1.18 | 1.06 | 1.25 |
| HRR | double n=1 |  |  | 1.15 | 1.13 | 1.52 | 1.37 | 1.37 | 1.35 | 1.27 |
| HRR | double n=2 |  |  | 1.15 | 1.12 | 1.68 | 1.53 | 1.54 | 1.50 | 1.47 |
| HRR | double n=10 |  |  | 0.93 | 1.00 | 1.72 | 1.76 | 1.59 | 1.53 | 1.65 |
| HRR | float n=1 |  |  | 1.09 | 1.12 | 1.69 | 1.54 | 1.43 | 1.50 | 1.47 |
| HRR | float n=2 |  |  | 1.12 | 1.09 | 1.80 | 1.71 | 1.55 | 1.68 | 1.64 |
| HRR | float n=10 |  |  | 0.94 | 0.97 | 1.79 | 1.93 | 1.69 | 1.69 | 1.63 |
| HRR same-center | double n=1 |  |  | 1.08 | 1.02 | 1.05 | 1.02 | 0.98 | 1.05 | 1.21 |
| HRR same-center | double n=2 |  |  | 1.02 | 1.08 | 1.01 | 1.04 | 1.01 | 1.10 | 1.31 |
| HRR same-center | double n=10 |  |  | 1.06 | 1.01 | 1.04 | 1.03 | 1.19 | 1.22 | 1.48 |
| HRR same-center | float n=1 |  |  | 1.07 | 1.00 | 1.06 | 1.08 | 1.03 | 1.16 | 1.54 |
| HRR same-center | float n=2 |  |  | 1.06 | 0.99 | 1.05 | 1.05 | 1.09 | 1.17 | 1.69 |
| HRR same-center | float n=10 |  |  | 1.03 | 1.06 | 1.00 | 0.90 | 1.18 | 1.20 | 1.81 |

### ng_greedy vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.22 [0.82 .. 6.26] | 2.11 [0.85 .. 5.96] | 2.25 [1.00 .. 6.30] | 2.24 [0.87 .. 5.99] | 2.18 [0.87 .. 5.69] | 2.27 [0.95 .. 6.49] |
| VRR same-center | 1.00 [0.60 .. 2.31] | 1.03 [0.70 .. 2.03] | 1.62 [0.95 .. 3.02] | 1.01 [0.60 .. 2.25] | 1.04 [0.69 .. 2.09] | 1.29 [0.82 .. 2.11] |
| HRR | 1.71 [1.28 .. 2.05] | 1.91 [1.22 .. 2.21] | 2.17 [1.06 .. 2.86] | 1.80 [1.21 .. 2.31] | 1.95 [1.11 .. 2.39] | 2.04 [0.85 .. 2.95] |
| HRR same-center | 1.15 [0.92 .. 1.44] | 1.23 [1.02 .. 1.58] | 1.38 [0.88 .. 2.01] | 1.21 [0.96 .. 1.61] | 1.29 [1.07 .. 1.76] | 1.28 [0.95 .. 1.86] |
| all | 1.46 [0.60 .. 6.26] | 1.50 [0.70 .. 5.96] | 1.84 [0.88 .. 6.30] | 1.50 [0.60 .. 5.99] | 1.54 [0.69 .. 5.69] | 1.68 [0.82 .. 6.49] |

#### ng_greedy vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.01 | 0.87 | 1.43 | 2.16 | 2.14 | 2.30 | 2.91 | 3.46 |
| VRR | double n=2 |  | 1.02 | 0.88 | 1.34 | 2.04 | 2.09 | 2.15 | 2.78 | 3.22 |
| VRR | double n=10 |  | 1.02 | 1.10 | 1.26 | 2.01 | 2.37 | 2.41 | 2.91 | 3.39 |
| VRR | float n=1 |  | 1.07 | 0.91 | 1.36 | 2.06 | 2.19 | 2.37 | 2.97 | 3.54 |
| VRR | float n=2 |  | 1.03 | 0.91 | 1.29 | 2.05 | 2.14 | 2.32 | 2.92 | 3.38 |
| VRR | float n=10 |  | 1.00 | 0.99 | 1.30 | 1.99 | 2.37 | 2.53 | 2.97 | 3.52 |
| VRR same-center | double n=1 |  | 1.00 | 0.90 | 0.78 | 0.71 | 0.95 | 1.02 | 1.16 | 1.27 |
| VRR same-center | double n=2 |  | 1.01 | 0.93 | 0.89 | 0.82 | 0.93 | 1.05 | 1.15 | 1.27 |
| VRR same-center | double n=10 |  | 1.06 | 0.98 | 1.03 | 1.13 | 1.55 | 1.93 | 2.04 | 2.27 |
| VRR same-center | float n=1 |  | 1.02 | 0.93 | 0.81 | 0.74 | 0.95 | 1.14 | 1.11 | 1.21 |
| VRR same-center | float n=2 |  | 0.98 | 0.96 | 0.86 | 0.78 | 0.91 | 1.19 | 1.08 | 1.29 |
| VRR same-center | float n=10 |  | 1.06 | 0.99 | 0.96 | 0.88 | 1.15 | 1.43 | 1.52 | 1.81 |
| HRR | double n=1 |  |  | 1.50 | 1.34 | 1.97 | 1.84 | 1.75 | 1.71 | 1.67 |
| HRR | double n=2 |  |  | 1.38 | 1.28 | 2.14 | 2.07 | 2.02 | 1.97 | 1.93 |
| HRR | double n=10 |  |  | 1.06 | 1.09 | 1.91 | 2.45 | 2.53 | 2.30 | 2.46 |
| HRR | float n=1 |  |  | 1.33 | 1.32 | 1.93 | 1.96 | 1.85 | 1.76 | 1.91 |
| HRR | float n=2 |  |  | 1.24 | 1.18 | 2.10 | 2.18 | 2.06 | 2.01 | 2.03 |
| HRR | float n=10 |  |  | 0.94 | 0.86 | 1.74 | 2.25 | 2.19 | 2.36 | 2.47 |
| HRR same-center | double n=1 |  |  | 1.02 | 1.43 | 1.36 | 1.01 | 1.05 | 1.11 | 1.22 |
| HRR same-center | double n=2 |  |  | 1.02 | 1.48 | 1.19 | 1.12 | 1.12 | 1.23 | 1.36 |
| HRR same-center | double n=10 |  |  | 0.88 | 1.10 | 1.09 | 1.17 | 1.30 | 1.53 | 1.85 |
| HRR same-center | float n=1 |  |  | 1.03 | 1.04 | 1.29 | 1.15 | 1.09 | 1.18 | 1.45 |
| HRR same-center | float n=2 |  |  | 1.15 | 1.13 | 1.23 | 1.19 | 1.14 | 1.26 | 1.63 |
| HRR same-center | float n=10 |  |  | 1.02 | 1.48 | 0.96 | 1.05 | 1.15 | 1.25 | 1.77 |

### ng vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.26 [1.02 .. 6.39] | 2.16 [0.99 .. 5.90] | 2.21 [0.95 .. 5.91] | 2.28 [1.04 .. 5.96] | 2.23 [1.03 .. 5.70] | 2.33 [1.06 .. 6.33] |
| VRR same-center | 1.09 [0.92 .. 2.36] | 1.09 [0.92 .. 2.08] | 1.62 [0.96 .. 3.06] | 1.09 [0.78 .. 2.23] | 1.09 [0.90 .. 2.09] | 1.32 [0.79 .. 2.09] |
| HRR | 1.72 [1.30 .. 2.03] | 1.93 [1.27 .. 2.24] | 2.16 [0.97 .. 2.88] | 1.80 [1.23 .. 2.29] | 1.96 [1.13 .. 2.37] | 2.06 [0.84 .. 2.94] |
| HRR same-center | 1.17 [0.95 .. 1.54] | 1.24 [1.04 .. 1.59] | 1.40 [0.86 .. 2.07] | 1.23 [1.01 .. 1.62] | 1.30 [1.07 .. 1.76] | 1.31 [0.97 .. 1.90] |
| all | 1.51 [0.92 .. 6.39] | 1.54 [0.92 .. 5.90] | 1.83 [0.86 .. 5.91] | 1.54 [0.78 .. 5.96] | 1.57 [0.90 .. 5.70] | 1.71 [0.79 .. 6.33] |

#### ng vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.03 | 1.09 | 1.48 | 2.16 | 2.08 | 2.31 | 2.93 | 3.51 |
| VRR | double n=2 |  | 1.09 | 1.06 | 1.42 | 2.05 | 2.07 | 2.15 | 2.79 | 3.25 |
| VRR | double n=10 |  | 0.96 | 1.12 | 1.23 | 1.95 | 2.36 | 2.43 | 2.89 | 3.24 |
| VRR | float n=1 |  | 1.12 | 1.11 | 1.49 | 2.04 | 2.18 | 2.37 | 2.97 | 3.45 |
| VRR | float n=2 |  | 1.11 | 1.06 | 1.40 | 2.03 | 2.17 | 2.32 | 2.92 | 3.35 |
| VRR | float n=10 |  | 1.23 | 1.10 | 1.32 | 1.97 | 2.42 | 2.54 | 2.99 | 3.55 |
| VRR same-center | double n=1 |  | 1.00 | 0.99 | 0.97 | 1.02 | 1.03 | 1.02 | 1.18 | 1.29 |
| VRR same-center | double n=2 |  | 1.04 | 1.00 | 1.00 | 0.99 | 1.00 | 1.05 | 1.15 | 1.28 |
| VRR same-center | double n=10 |  | 1.08 | 1.03 | 1.07 | 1.07 | 1.55 | 1.94 | 2.05 | 2.30 |
| VRR same-center | float n=1 |  | 1.01 | 1.05 | 1.01 | 1.07 | 0.99 | 1.16 | 1.10 | 1.20 |
| VRR same-center | float n=2 |  | 0.98 | 1.05 | 1.00 | 1.00 | 0.95 | 1.18 | 1.08 | 1.29 |
| VRR same-center | float n=10 |  | 1.14 | 1.08 | 1.02 | 0.94 | 1.10 | 1.43 | 1.54 | 1.81 |
| HRR | double n=1 |  |  | 1.50 | 1.37 | 1.97 | 1.85 | 1.77 | 1.73 | 1.67 |
| HRR | double n=2 |  |  | 1.37 | 1.33 | 2.16 | 2.10 | 2.06 | 1.97 | 1.93 |
| HRR | double n=10 |  |  | 0.97 | 1.13 | 1.82 | 2.48 | 2.52 | 2.33 | 2.45 |
| HRR | float n=1 |  |  | 1.32 | 1.35 | 1.88 | 1.96 | 1.82 | 1.77 | 1.93 |
| HRR | float n=2 |  |  | 1.22 | 1.20 | 2.07 | 2.17 | 2.05 | 2.04 | 2.08 |
| HRR | float n=10 |  |  | 1.01 | 0.87 | 1.70 | 2.30 | 2.24 | 2.35 | 2.52 |
| HRR same-center | double n=1 |  |  | 1.02 | 1.52 | 1.37 | 1.03 | 1.05 | 1.13 | 1.24 |
| HRR same-center | double n=2 |  |  | 1.04 | 1.49 | 1.24 | 1.14 | 1.12 | 1.24 | 1.35 |
| HRR same-center | double n=10 |  |  | 0.86 | 1.15 | 1.18 | 1.13 | 1.30 | 1.53 | 1.85 |
| HRR same-center | float n=1 |  |  | 1.06 | 1.10 | 1.34 | 1.19 | 1.09 | 1.18 | 1.44 |
| HRR same-center | float n=2 |  |  | 1.14 | 1.16 | 1.26 | 1.21 | 1.15 | 1.26 | 1.63 |
| HRR same-center | float n=10 |  |  | 1.04 | 1.48 | 0.97 | 1.05 | 1.18 | 1.28 | 1.83 |

### Accuracy: max over kernels of max|err| / max|ref| (long double reference, one batch)

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| orig | 1.1e-15 (HRR_F_G) | 1.5e-14 (HRR_F_H) | 3.4e-07 (HRR_P_G) | 8.1e-06 (HRR_F_G) |
| ng1 | 8.8e-16 (HRR_D_H) | 1.4e-14 (HRR_F_G) | 3.9e-07 (HRR_G_F) | 8.0e-06 (HRR_F_G) |
| ng_alg | 5.1e-16 (VRR_D_F) | 8.7e-15 (HRR_F_G) | 2.6e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |
| ng_untiled | 6.2e-16 (HRR_D_H) | 8.7e-15 (HRR_F_G) | 4.7e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |
| ng_greedy | 7.4e-16 (VRR_D_D) | 8.7e-15 (HRR_F_G) | 4.7e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |
| ng | 7.4e-16 (VRR_D_D) | 8.7e-15 (HRR_F_G) | 4.7e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |

Kernels more than 10x less accurate than orig (and above 1e-14 double / 1e-6 float): none

### Fastest variant per kernel (time relative to orig; ties within 3% listed)

| kernel | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | ng_greedy, ng (1.50x) | ng_greedy, ng (1.38x) | ng_greedy (1.06x) | ng_greedy, ng (1.33x) | ng_greedy, ng (1.24x) | ng, orig (1.01x) |
| HRR_D_P | ng, ng_greedy (1.43x) | ng (1.39x) | ng (1.13x) | ng, ng_greedy (1.48x) | ng, ng_greedy (1.27x) | ng_alg, ng_untiled (1.04x) |
| HRR_P_D | ng, ng_greedy (1.30x) | ng (1.27x) | ng (1.13x) | ng, ng_greedy (1.23x) | ng, ng_greedy (1.13x) | orig, ng_alg (1.00x) |
| HRR_D_D | ng, ng_greedy (1.92x) | ng, ng_greedy (2.19x) | ng, ng_greedy (1.96x) | ng, ng_greedy (1.76x) | ng_greedy, ng (1.84x) | ng, ng_greedy (1.62x) |
| HRR_F_P | ng_greedy, ng (1.98x) | ng, ng_greedy (2.24x) | ng_greedy (1.98x) | ng_greedy (2.09x) | ng_greedy, ng (2.30x) | ng_alg, ng_untiled (1.89x) |
| HRR_P_F | ng_greedy, ng (2.05x) | ng, ng_greedy (2.06x) | ng_greedy (1.81x) | ng_greedy (1.98x) | ng_greedy, ng (2.18x) | ng_untiled (1.98x) |
| HRR_D_F | ng, ng_greedy (1.77x) | ng, ng_greedy (2.07x) | ng, ng_greedy (2.59x) | ng_greedy, ng (1.69x) | ng_greedy, ng (1.98x) | ng, ng_greedy (2.16x) |
| HRR_F_D | ng, ng_greedy (1.90x) | ng, ng_greedy (2.21x) | ng, ng_greedy (2.88x) | ng, ng_greedy (1.82x) | ng_greedy, ng (2.13x) | ng, ng_greedy (2.27x) |
| HRR_G_P | ng_greedy, ng (1.94x) | ng, ng_greedy (2.19x) | ng, ng_greedy (2.46x) | ng, ng_greedy (2.21x) | ng, ng_greedy (2.32x) | ng (2.45x) |
| HRR_P_G | ng, ng_greedy (1.79x) | ng, ng_greedy (1.94x) | ng, ng_greedy (2.05x) | ng, ng_greedy (2.20x) | ng, ng_greedy (2.33x) | ng (2.33x) |
| HRR_D_G | ng, ng_greedy (1.78x) | ng, ng_greedy (2.07x) | ng_greedy, ng (2.68x) | ng_greedy, ng (1.88x) | ng_greedy, ng (2.13x) | ng (2.49x) |
| HRR_F_F | ng_greedy, ng (1.52x) | ng, ng_greedy (1.87x) | ng, ng_greedy (2.09x) | ng_greedy (1.42x) | ng_greedy, ng (1.68x) | ng, ng_greedy (1.67x) |
| HRR_G_D | ng, ng_greedy (1.85x) | ng (2.06x) | ng, ng_greedy (2.41x) | ng, ng_greedy (1.76x) | ng, ng_greedy (2.05x) | ng, ng_greedy (2.42x) |
| HRR_H_P | ng, ng_greedy (1.78x) | ng, ng_greedy (2.09x) | ng_greedy, ng (2.81x) | ng_greedy, ng (2.31x) | ng_greedy, ng (2.39x) | ng, ng_greedy (2.38x) |
| HRR_P_H | ng, ng_greedy (1.93x) | ng, ng_greedy (2.21x) | ng_greedy, ng (2.78x) | ng_greedy, ng (2.00x) | ng_greedy, ng (2.15x) | ng, ng_greedy (2.33x) |
| HRR_D_H | ng, ng_greedy (1.85x) | ng, ng_greedy (2.07x) | ng_greedy, ng (2.50x) | ng, ng_greedy (1.92x) | ng_greedy, ng (2.17x) | ng_greedy, ng (2.39x) |
| HRR_F_G | ng_greedy, ng (1.83x) | ng, ng_greedy (2.00x) | ng (2.60x) | ng, ng_greedy (1.84x) | ng (2.09x) | ng (2.55x) |
| HRR_G_F | ng, ng_greedy (1.48x) | ng_greedy, ng (1.80x) | ng (2.19x) | ng_greedy, ng (1.38x) | ng_greedy (1.75x) | ng_greedy, ng (2.09x) |
| HRR_H_D | ng, ng_greedy (1.71x) | ng_greedy (2.03x) | ng (2.31x) | ng, ng_greedy (1.73x) | ng, ng_greedy (1.97x) | ng_greedy, ng (2.13x) |
| HRR_I_P | ng, ng_greedy (1.65x) | ng_greedy, ng (1.96x) | ng, ng_greedy (2.27x) | ng, ng_greedy (2.01x) | ng, ng_greedy (2.19x) | ng_greedy, ng (2.57x) |
| HRR_P_I | ng, ng_greedy (1.89x) | ng, ng_greedy (2.05x) | ng_greedy, ng (2.23x) | ng, ng_greedy (1.81x) | ng, ng_greedy (2.18x) | ng_greedy, ng (2.55x) |
| HRR_D_I | ng, ng_greedy (1.83x) | ng, ng_greedy (1.97x) | ng, ng_greedy (2.35x) | ng, ng_greedy (2.07x) | ng, ng_greedy (2.19x) | ng_greedy, ng (2.47x) |
| HRR_F_H | ng, ng_greedy (1.50x) | ng_greedy, ng (1.79x) | ng_greedy (2.75x) | ng_greedy, ng (2.12x) | ng_greedy, ng (2.25x) | ng_greedy, ng (2.95x) |
| HRR_G_G | ng_greedy, ng (1.37x) | ng, ng_greedy (1.78x) | ng_greedy, ng (2.77x) | ng (1.93x) | ng (2.07x) | ng (2.92x) |
| HRR_H_F | ng, ng_greedy (1.59x) | ng_greedy, ng (1.93x) | ng_greedy, ng (2.81x) | ng_greedy, ng (1.83x) | ng_greedy, ng (2.03x) | ng_greedy, ng (2.95x) |
| HRR_I_D | ng_greedy, ng (1.87x) | ng, ng_greedy (2.16x) | ng, ng_greedy (2.36x) | ng (1.91x) | ng (2.07x) | ng (2.37x) |
| HRR_J_P | ng_greedy, ng (1.74x) | ng, ng_greedy (1.99x) | ng, ng_greedy (2.17x) | ng_greedy, ng (2.07x) | ng, ng_greedy (2.11x) | ng (2.11x) |
| HRR_P_J | ng_greedy, ng (1.88x) | ng, ng_greedy (1.94x) | ng_greedy (2.21x) | ng_greedy, ng (1.67x) | ng_greedy, ng (1.86x) | ng, ng_greedy (2.06x) |
| HRR_P_P_SAMECENTER | ng_untiled, ng_alg, ng1 (1.08x) | ng, ng_untiled, ng_alg, ng_greedy (1.04x) | ng_alg, ng_untiled (1.08x) | ng_untiled, ng, ng_alg (1.07x) | ng_greedy, ng (1.15x) | ng1, ng_alg, ng, ng_untiled, ng_greedy (1.04x) |
| HRR_D_P_SAMECENTER | ng (1.54x) | ng, ng_greedy (1.49x) | ng (1.15x) | ng (1.09x) | ng (1.14x) | ng, ng_greedy (1.51x) |
| HRR_P_D_SAMECENTER | ng (1.51x) | ng_greedy, ng (1.48x) | ng (1.15x) | ng_greedy, ng (1.13x) | ng_greedy, ng (1.18x) | ng_greedy, ng (1.49x) |
| HRR_D_D_SAMECENTER | ng, ng_greedy (1.33x) | ng (1.21x) | ng (1.22x) | ng_greedy, ng (1.37x) | ng, ng_greedy (1.24x) | ng1, orig, ng_alg (1.00x) |
| HRR_F_P_SAMECENTER | ng_greedy, ng (1.39x) | ng_greedy, ng (1.22x) | ng (1.15x) | ng (1.32x) | ng, ng_greedy (1.27x) | ng1, ng_untiled, ng_alg (1.05x) |
| HRR_P_F_SAMECENTER | ng, ng_greedy (1.39x) | ng (1.31x) | ng (1.17x) | ng (1.33x) | ng (1.27x) | ng1 (1.03x) |
| HRR_D_F_SAMECENTER | ng_alg, ng_untiled, orig (1.03x) | ng, ng_greedy, ng_alg (1.06x) | ng_greedy, ng (1.12x) | ng, ng_greedy (1.22x) | ng, ng_greedy (1.29x) | ng (1.07x) |
| HRR_F_D_SAMECENTER | ng_alg, ng1, ng (1.06x) | ng1, ng, ng_greedy, ng_alg, ng_untiled (1.05x) | ng_greedy, ng (1.17x) | ng (1.23x) | ng, ng_greedy (1.20x) | ng, ng_greedy (1.04x) |
| HRR_G_P_SAMECENTER | ng, ng1, ng_untiled, ng_alg, ng_greedy (1.03x) | ng (1.22x) | ng_greedy (1.19x) | ng, ng_greedy (1.16x) | ng, ng_greedy (1.18x) | ng_greedy, ng (1.13x) |
| HRR_P_G_SAMECENTER | ng, ng_greedy (1.11x) | ng, ng_greedy (1.24x) | ng_greedy (1.21x) | ng, ng_greedy (1.15x) | ng, ng_greedy (1.18x) | ng_greedy, ng (1.03x) |
| HRR_D_G_SAMECENTER | ng, ng_greedy (1.08x) | ng_greedy, ng (1.15x) | ng_greedy, ng (1.31x) | ng_greedy, ng (1.08x) | ng_greedy, ng (1.12x) | ng_untiled (1.18x) |
| HRR_F_F_SAMECENTER | ng_greedy, ng, orig, ng1, ng_alg (1.02x) | ng, ng_greedy (1.14x) | ng_greedy, ng (1.31x) | ng, ng_greedy, orig, ng_alg, ng1, ng_untiled (1.01x) | ng, ng_greedy, ng_untiled (1.07x) | ng, ng_untiled (1.17x) |
| HRR_G_D_SAMECENTER | ng, ng_greedy (1.06x) | ng_greedy, ng (1.09x) | ng, ng_greedy (1.25x) | ng_untiled, ng, ng_greedy, ng_alg (1.11x) | ng, ng_greedy (1.16x) | ng, ng_untiled (1.13x) |
| HRR_H_P_SAMECENTER | ng, ng_greedy (1.05x) | ng_greedy, ng (1.10x) | ng_greedy, ng (1.35x) | ng, ng_greedy (1.17x) | ng, ng_greedy (1.20x) | ng, ng_greedy (1.23x) |
| HRR_P_H_SAMECENTER | ng, ng_greedy (1.07x) | ng, ng_greedy (1.14x) | ng, ng_greedy (1.30x) | ng_greedy, ng (1.11x) | ng, ng_greedy (1.20x) | ng, ng_untiled, ng_greedy (1.28x) |
| HRR_D_H_SAMECENTER | ng, ng_greedy (1.12x) | ng_greedy, ng (1.23x) | ng, ng_greedy (1.49x) | ng_untiled, ng (1.11x) | ng_greedy, ng (1.18x) | ng, ng_greedy, ng_untiled (1.23x) |
| HRR_F_G_SAMECENTER | ng, ng_greedy (1.13x) | ng, ng_greedy (1.22x) | ng, ng_greedy (1.49x) | ng_untiled, ng (1.13x) | ng_greedy, ng, ng_untiled (1.19x) | ng, ng_greedy (1.26x) |
| HRR_G_F_SAMECENTER | ng, ng_greedy (1.12x) | ng, ng_greedy (1.20x) | ng_greedy, ng (1.48x) | ng_untiled, ng_greedy, ng (1.10x) | ng, ng_greedy (1.23x) | ng, ng_greedy (1.34x) |
| HRR_H_D_SAMECENTER | ng (1.11x) | ng, ng_greedy (1.22x) | ng, ng_greedy (1.67x) | ng_greedy, ng, ng_untiled (1.09x) | ng_greedy, ng (1.19x) | ng, ng_greedy (1.22x) |
| HRR_I_P_SAMECENTER | ng, ng_greedy (1.13x) | ng, ng_greedy (1.26x) | ng, ng_greedy (1.51x) | ng_greedy, ng (1.33x) | ng_greedy, ng (1.35x) | ng (1.30x) |
| HRR_P_I_SAMECENTER | ng (1.17x) | ng, ng_greedy (1.29x) | ng, ng_greedy (1.59x) | ng, ng_greedy (1.46x) | ng, ng_greedy (1.50x) | ng, ng_greedy (1.35x) |
| HRR_D_I_SAMECENTER | ng, ng_greedy, ng_untiled (1.21x) | ng_greedy, ng (1.33x) | ng, ng_greedy (1.88x) | ng_untiled (1.51x) | ng_untiled (1.67x) | ng, ng_untiled (1.88x) |
| HRR_F_H_SAMECENTER | ng, ng_untiled, ng_greedy (1.16x) | ng_greedy, ng, ng_untiled (1.25x) | ng_greedy, ng (1.78x) | ng_untiled (1.46x) | ng_untiled (1.61x) | ng (1.83x) |
| HRR_G_G_SAMECENTER | ng, ng_greedy (1.19x) | ng, ng_greedy (1.32x) | ng_greedy, ng (1.86x) | ng_untiled (1.47x) | ng_untiled (1.62x) | ng_untiled (1.80x) |
| HRR_H_F_SAMECENTER | ng, ng_greedy, ng_untiled (1.19x) | ng_greedy, ng, ng_untiled (1.30x) | ng, ng_greedy (1.80x) | ng_untiled (1.49x) | ng_untiled (1.65x) | ng (1.84x) |
| HRR_I_D_SAMECENTER | ng, ng_greedy (1.22x) | ng_greedy, ng (1.33x) | ng, ng_greedy (1.77x) | ng_untiled (1.52x) | ng_untiled, ng_greedy (1.72x) | ng_untiled, ng, ng_greedy (1.91x) |
| HRR_J_P_SAMECENTER | ng, ng_untiled, ng_greedy (1.31x) | ng_greedy, ng (1.43x) | ng_greedy, ng (1.93x) | ng_untiled (1.67x) | ng_untiled, ng_greedy, ng (1.78x) | ng_greedy, ng (1.85x) |
| HRR_P_J_SAMECENTER | ng, ng_greedy, ng_untiled (1.39x) | ng, ng_greedy (1.59x) | ng, ng_greedy (2.07x) | ng_untiled (1.65x) | ng_untiled, ng_greedy, ng (1.80x) | ng_untiled, ng (1.90x) |
| VRR_P_S | ng_untiled, ng, ng_alg (1.05x) | ng1, ng_alg, ng_untiled (1.15x) | ng_greedy (1.03x) | ng_alg, ng_untiled (1.18x) | ng_untiled, ng, ng1, ng_alg (1.11x) | ng (1.23x) |
| VRR_S_P | ng_untiled, ng_alg (1.05x) | ng1, ng, ng_alg, ng_untiled (1.10x) | ng_greedy, orig (1.00x) | ng_untiled, ng_alg, ng (1.14x) | ng_untiled, ng_alg, ng, ng1 (1.10x) | ng (1.22x) |
| VRR_D_S | ng, orig (1.03x) | ng_alg, orig, ng1, ng_untiled, ng (1.00x) | ng_alg (1.16x) | ng_alg, ng_untiled (1.08x) | ng_alg, ng_untiled, ng (1.05x) | ng (1.12x) |
| VRR_P_P | ng1, ng_untiled, ng (1.26x) | ng1, ng_alg, ng, ng_untiled (1.19x) | ng_greedy, ng (1.20x) | ng1, ng_alg (1.30x) | ng1, ng_alg (1.16x) | ng1, ng, ng_greedy (1.06x) |
| VRR_S_D | ng_alg, ng, ng1, orig (1.02x) | ng, orig (1.02x) | ng (1.11x) | ng, ng_alg (1.08x) | ng_alg, ng_untiled, ng (1.06x) | ng, ng_untiled (1.12x) |
| VRR_D_P | ng_alg, ng_untiled, ng (2.30x) | ng_untiled, ng_alg, ng (2.04x) | ng1, ng_untiled (1.41x) | ng_untiled, ng, ng_alg (2.14x) | ng_alg, ng_untiled, ng (1.97x) | ng, ng1, ng_greedy (1.59x) |
| VRR_F_S | ng, ng_untiled, ng_greedy (1.14x) | ng_untiled, ng, ng_alg, ng_greedy (1.13x) | ng (1.26x) | ng, ng_untiled, ng_alg (1.17x) | ng, ng_alg, ng_untiled (1.13x) | ng_alg, ng (1.17x) |
| VRR_P_D | ng_alg, ng, ng_untiled, ng1 (1.63x) | ng1, ng, ng_alg, ng_untiled (1.55x) | ng1, ng_greedy (1.33x) | ng_alg, ng, ng1, ng_untiled (1.69x) | ng_alg, ng1, ng_untiled, ng (1.58x) | ng, ng1, ng_untiled, ng_greedy (1.46x) |
| VRR_S_F | ng, ng_alg, ng_untiled (1.15x) | ng_untiled, ng_alg, ng, ng_greedy (1.16x) | ng_alg, ng_greedy, ng_untiled, ng (1.28x) | ng, ng_untiled, ng_alg (1.19x) | ng_alg, ng, ng_untiled (1.13x) | ng_greedy (1.16x) |
| VRR_D_D | ng_greedy, ng (3.17x) | ng_untiled, ng, ng_greedy (2.41x) | ng, ng_greedy (2.23x) | ng_greedy, ng, ng_untiled (2.83x) | ng_untiled, ng, ng_greedy (2.68x) | ng_greedy, ng (2.55x) |
| VRR_F_P | ng_greedy, ng, ng_untiled (3.62x) | ng, ng_greedy, ng_untiled (3.26x) | ng_untiled, ng_greedy, ng (2.80x) | ng_untiled, ng, ng_greedy (3.35x) | ng_untiled, ng_greedy, ng (3.27x) | ng_untiled, ng_greedy, ng (3.09x) |
| VRR_G_S | ng_greedy, ng_untiled, ng, ng_alg (1.28x) | ng, ng_alg, ng_greedy, ng_untiled (1.44x) | ng_greedy, ng_untiled (1.63x) | ng_untiled, ng_alg, ng_greedy, ng (1.32x) | ng_greedy, ng_untiled, ng_alg (1.39x) | ng_greedy, ng_alg, ng (1.40x) |
| VRR_P_F | ng_untiled, ng_alg, ng (2.40x) | ng_untiled, ng_alg, ng, ng_greedy (2.17x) | ng_untiled (1.96x) | ng_alg (2.47x) | ng_alg (2.30x) | ng_alg, ng (2.07x) |
| VRR_S_G | ng_alg, ng, ng_untiled, ng_greedy (1.38x) | ng_greedy, ng, ng_alg, ng_untiled (1.49x) | ng_greedy (1.83x) | ng_greedy, ng_untiled, ng, ng_alg (1.32x) | ng_greedy, ng_untiled, ng_alg, ng (1.42x) | ng_greedy, ng_untiled (1.43x) |
| VRR_D_F | ng_untiled (2.16x) | ng_untiled (1.91x) | ng, ng_greedy (2.49x) | ng_greedy, ng, ng_alg (2.06x) | ng, ng_greedy (1.86x) | ng, ng_greedy (2.44x) |
| VRR_F_D | ng_untiled, ng, ng_greedy (3.02x) | ng_untiled, ng, ng_greedy (2.63x) | ng_greedy, ng (3.40x) | ng_untiled (3.58x) | ng_untiled (3.09x) | ng (3.77x) |
| VRR_G_P | ng_greedy, ng, ng_untiled (3.78x) | ng_greedy, ng, ng_untiled (3.58x) | ng, ng_greedy (3.47x) | ng_untiled, ng_greedy, ng (3.94x) | ng_greedy, ng_untiled, ng (3.73x) | ng, ng_greedy, ng_untiled (3.41x) |
| VRR_H_S | ng_greedy, ng_untiled, ng_alg, ng (1.47x) | ng_alg, ng_untiled, ng, ng_greedy (1.60x) | ng_alg (1.59x) | ng_greedy, ng_untiled, ng_alg, ng (1.40x) | ng_alg, ng_untiled, ng (1.53x) | ng_alg, ng_untiled (1.66x) |
| VRR_P_G | ng, ng_greedy (2.08x) | ng_untiled, ng_greedy, ng (2.01x) | ng, ng_greedy (2.74x) | ng, ng_greedy (2.21x) | ng_greedy, ng (2.26x) | ng, ng_greedy (2.32x) |
| VRR_S_H | ng, ng_alg, ng_greedy, ng_untiled (1.42x) | ng_untiled, ng, ng_alg (1.58x) | ng_untiled (1.69x) | ng_greedy, ng_untiled, ng, ng_alg (1.45x) | ng_alg, ng_untiled, ng (1.61x) | ng_alg (1.87x) |
| VRR_D_G | ng_untiled (2.11x) | ng_untiled (1.91x) | ng (2.20x) | ng_untiled (2.01x) | ng_untiled, ng, ng_greedy (1.91x) | ng, ng_greedy (2.21x) |
| VRR_F_F | ng_untiled, ng_greedy, ng (2.89x) | ng_greedy, ng_untiled, ng (2.56x) | ng, ng_greedy (2.88x) | ng_untiled, ng_greedy, ng (2.75x) | ng_untiled, ng_greedy, ng (2.37x) | ng_greedy, ng (2.88x) |
| VRR_G_D | ng_greedy, ng (3.27x) | ng_untiled, ng, ng_greedy (2.82x) | ng_greedy, ng (3.33x) | ng_untiled, ng, ng_greedy (3.47x) | ng, ng_greedy, ng_untiled (3.09x) | ng, ng_greedy (3.12x) |
| VRR_H_P | ng_untiled, ng (3.93x) | ng_untiled, ng (3.37x) | ng_greedy (3.65x) | ng_untiled (4.02x) | ng_untiled, ng_greedy, ng (3.81x) | ng, ng_greedy (4.07x) |
| VRR_I_S | ng_greedy, ng_untiled, ng (1.60x) | ng_alg, ng_untiled, ng, ng_greedy (1.69x) | ng_untiled, ng_alg (1.78x) | ng_alg, ng_greedy, ng, ng_untiled (1.68x) | ng_alg, ng_greedy, ng_untiled, ng (1.82x) | ng_greedy, ng, ng_alg, ng_untiled (1.82x) |
| VRR_P_H | ng_untiled, ng, ng_greedy (2.06x) | ng_untiled, ng, ng_greedy (1.95x) | ng_greedy, ng (2.33x) | ng_untiled, ng_greedy (2.23x) | ng, ng_untiled, ng_greedy (2.17x) | ng, ng_greedy (2.62x) |
| VRR_S_I | ng_untiled, ng, ng_alg, ng_greedy (1.65x) | ng_alg, ng_greedy, ng_untiled, ng (1.82x) | ng_untiled (1.80x) | ng_alg, ng_untiled, ng_greedy, ng (1.74x) | ng_greedy, ng_untiled, ng, ng_alg (1.81x) | ng_greedy, ng, ng_untiled (1.82x) |
| VRR_D_H | ng_greedy, ng (2.28x) | ng_untiled, ng_greedy, ng (2.57x) | ng_greedy (3.10x) | ng_untiled (2.26x) | ng_untiled, ng_greedy, ng (2.14x) | ng_greedy, ng (2.29x) |
| VRR_F_G | ng_untiled, ng_greedy, ng (3.05x) | ng, ng_greedy, ng_untiled (2.90x) | ng, ng_greedy (3.32x) | ng_untiled, ng, ng_greedy (3.12x) | ng, ng_greedy (3.13x) | ng, ng_greedy (3.67x) |
| VRR_G_F | ng, ng_greedy (4.37x) | ng_greedy, ng, ng_untiled (3.62x) | ng, ng_greedy (4.40x) | ng_untiled, ng, ng_greedy (4.47x) | ng_untiled (4.14x) | ng_greedy, ng (4.99x) |
| VRR_H_D | ng, ng_greedy, ng_untiled (5.11x) | ng_untiled, ng_greedy, ng (4.32x) | ng (4.62x) | ng_untiled, ng, ng_greedy (4.87x) | ng_untiled, ng_greedy, ng (4.52x) | ng, ng_greedy (4.77x) |
| VRR_I_P | ng, ng_greedy (5.18x) | ng_greedy, ng, ng_untiled (4.56x) | ng_greedy, ng (3.82x) | ng_untiled (5.33x) | ng_untiled (5.20x) | ng, ng_greedy (4.15x) |
| VRR_J_S | ng_greedy, ng, ng_untiled (1.72x) | ng_untiled, ng, ng_greedy (1.79x) | ng_greedy, ng (1.73x) | ng_greedy, ng, ng_untiled (1.91x) | ng_greedy, ng_untiled, ng (1.98x) | ng, ng_untiled, ng_greedy (1.82x) |
| VRR_P_I | ng, ng_greedy (2.23x) | ng_untiled, ng, ng_greedy (2.17x) | ng_greedy (2.30x) | ng_untiled, ng, ng_greedy (2.43x) | ng_greedy, ng, ng_untiled (2.34x) | ng, ng_greedy (2.23x) |
| VRR_S_J | ng, ng_untiled, ng_greedy (1.78x) | ng_untiled, ng, ng_greedy (1.87x) | ng_untiled, ng_greedy (1.77x) | ng_greedy, ng, ng_untiled (1.83x) | ng, ng_greedy, ng_untiled (1.96x) | ng, ng_greedy, ng_untiled (1.94x) |
| VRR_D_I | ng_untiled, ng, ng_greedy (2.54x) | ng_greedy, ng, ng_untiled (2.41x) | ng_greedy, ng (2.63x) | ng, ng_greedy (2.67x) | ng, ng_untiled (2.70x) | ng (2.99x) |
| VRR_F_H | ng_untiled, ng, ng_greedy (3.05x) | ng_untiled, ng, ng_greedy (2.83x) | ng_greedy (2.98x) | ng_greedy (3.20x) | ng_greedy, ng_untiled (2.93x) | ng, ng_greedy (3.24x) |
| VRR_G_G | ng, ng_greedy (4.59x) | ng, ng_untiled, ng_greedy (4.14x) | ng_greedy (4.18x) | ng_untiled, ng, ng_greedy (4.54x) | ng, ng_greedy, ng_untiled (4.11x) | ng_greedy (4.83x) |
| VRR_H_F | ng_untiled, ng (5.67x) | ng, ng_greedy, ng_untiled (5.66x) | ng_greedy (6.30x) | ng_untiled, ng_greedy, ng (5.58x) | ng_untiled, ng_greedy, ng (5.21x) | ng (5.78x) |
| VRR_I_D | ng, ng_greedy, ng_untiled (6.39x) | ng_untiled, ng_greedy, ng (6.01x) | ng_greedy (6.22x) | ng_untiled (6.17x) | ng_untiled, ng (5.86x) | ng_greedy, ng (6.49x) |
| VRR_J_P | ng, ng_greedy (5.43x) | ng_untiled, ng_greedy, ng (4.93x) | ng_greedy, ng (4.55x) | ng_untiled (5.37x) | ng, ng_greedy (5.40x) | ng_greedy, ng (5.00x) |
| VRR_K_S | ng_untiled, ng (2.18x) | ng_untiled (2.02x) | ng_greedy, ng (2.10x) | ng_untiled, ng (2.37x) | ng_untiled, ng, ng_greedy (2.16x) | ng_greedy, ng, ng_untiled (2.00x) |
| VRR_P_J | ng_untiled, ng, ng_greedy (2.77x) | ng_untiled (2.67x) | ng_greedy, ng (2.46x) | ng, ng_greedy, ng_untiled (2.76x) | ng_greedy, ng, ng_untiled (2.71x) | ng (2.69x) |
| VRR_S_K | ng, ng_untiled, ng_greedy (2.05x) | ng_untiled, ng, ng_greedy (1.86x) | ng, ng_greedy (1.96x) | ng_untiled, ng, ng_greedy (2.21x) | ng_untiled, ng, ng_greedy (2.08x) | ng, ng_greedy (2.08x) |
| VRR_P_S_SAMECENTER | ng_alg, ng, ng_untiled, ng_greedy, ng1 (1.04x) | ng_untiled, ng_greedy, ng_alg, ng (1.04x) | ng, ng_greedy, ng_alg, ng_untiled (1.06x) | ng_greedy, ng_alg, ng_untiled, ng1, orig, ng (1.02x) | ng1, orig, ng_untiled, ng_alg, ng_greedy, ng (1.00x) | ng (1.12x) |
| VRR_S_P_SAMECENTER | ng1, orig, ng_untiled, ng_alg (1.01x) | ng_alg, ng, ng_untiled, ng1 (1.04x) | ng, ng_untiled, ng_greedy, ng_alg (1.10x) | ng1, ng_alg, ng_untiled, ng_greedy, ng, orig (1.02x) | orig, ng_alg, ng_untiled, ng1, ng, ng_greedy (1.00x) | ng (1.16x) |
| VRR_D_S_SAMECENTER | ng_alg, ng, ng_untiled, orig (1.01x) | ng, ng_alg, ng_untiled, orig (1.02x) | ng, ng_greedy, orig, ng_untiled, ng_alg (1.01x) | ng_alg, ng_untiled, ng, orig, ng_greedy (1.02x) | ng, ng_alg, ng_untiled (1.05x) | ng (1.04x) |
| VRR_P_P_SAMECENTER | orig, ng1, ng_untiled, ng (1.00x) | ng1, orig, ng_untiled, ng (1.01x) | ng1, ng, ng_alg (1.10x) | ng_alg, ng_untiled, ng (1.14x) | ng_untiled, ng_alg, ng1 (1.08x) | ng (1.11x) |
| VRR_S_D_SAMECENTER | ng_alg, orig, ng (1.01x) | ng, ng_untiled, ng_alg, orig, ng_greedy (1.01x) | orig, ng_greedy, ng, ng_alg, ng_untiled, ng1 (1.00x) | ng_alg, ng_untiled, ng (1.04x) | ng_untiled, ng_alg, ng (1.05x) | ng (1.10x) |
| VRR_D_P_SAMECENTER | ng_alg, ng_untiled, orig (1.01x) | orig, ng_alg, ng_untiled, ng1 (1.00x) | ng (1.13x) | ng_untiled, ng1, orig (1.03x) | orig, ng, ng_alg, ng_untiled (1.00x) | ng1 (1.14x) |
| VRR_F_S_SAMECENTER | ng_alg, ng_untiled (1.05x) | ng_alg, ng_untiled, ng1 (1.10x) | ng_greedy, ng (1.05x) | ng_untiled, ng_alg, ng, ng1 (1.17x) | ng_untiled, ng_alg, ng1, ng, ng_greedy (1.07x) | ng, ng_untiled (1.07x) |
| VRR_P_D_SAMECENTER | ng_untiled, ng_alg (1.03x) | orig, ng_alg, ng1 (1.00x) | ng (1.09x) | ng_alg, ng_untiled, orig (1.02x) | orig, ng_alg, ng_untiled, ng1 (1.00x) | ng1 (1.14x) |
| VRR_S_F_SAMECENTER | ng_alg (1.06x) | ng_untiled, ng_alg, ng1 (1.07x) | ng_greedy, ng_untiled, ng, ng1, ng_alg (1.05x) | ng, ng_untiled, ng_alg, ng1 (1.07x) | ng_untiled, ng, ng_alg, ng_greedy (1.04x) | ng, ng_alg (1.06x) |
| VRR_D_D_SAMECENTER | ng1, orig, ng_untiled (1.01x) | ng_alg, ng1, ng_untiled, ng (1.04x) | ng_greedy, ng1 (1.18x) | ng1, ng_alg, ng, ng_untiled (1.07x) | ng1, ng_alg, ng (1.04x) | orig (1.00x) |
| VRR_F_P_SAMECENTER | ng, ng1, orig (1.02x) | orig, ng_alg, ng1, ng_untiled (1.00x) | ng_greedy (1.27x) | ng_untiled, ng_alg (1.15x) | ng_alg, orig, ng, ng1, ng_untiled (1.01x) | orig (1.00x) |
| VRR_G_S_SAMECENTER | ng (1.06x) | orig, ng (1.00x) | ng_greedy (1.08x) | ng (1.09x) | ng, ng1, ng_alg, ng_untiled, orig (1.01x) | ng1 (1.16x) |
| VRR_P_F_SAMECENTER | ng, ng1, orig (1.03x) | orig (1.00x) | ng (1.12x) | ng_alg, ng_untiled, ng1 (1.10x) | orig, ng_untiled, ng_alg, ng1 (1.00x) | orig (1.00x) |
| VRR_S_G_SAMECENTER | orig, ng, ng_untiled, ng_alg (1.00x) | orig, ng_untiled, ng, ng_alg (1.00x) | ng_greedy (1.05x) | ng, ng1 (1.11x) | ng, ng_alg, ng_untiled, orig, ng1 (1.01x) | ng1 (1.29x) |
| VRR_D_F_SAMECENTER | ng_greedy, ng, ng_untiled, ng_alg, orig (1.03x) | ng, orig, ng_alg, ng_untiled, ng_greedy, ng1 (1.01x) | ng (2.23x) | ng, ng_untiled, ng_greedy (1.14x) | ng1, ng_alg (1.04x) | ng_greedy, ng (1.38x) |
| VRR_F_D_SAMECENTER | ng_untiled, ng, ng_greedy, ng_alg, orig, ng1 (1.02x) | ng_alg, orig, ng, ng_untiled, ng1, ng_greedy (1.01x) | ng, ng_greedy (2.28x) | ng_greedy, ng, ng1, ng_untiled, ng_alg (1.13x) | ng1, orig, ng_alg (1.02x) | ng, ng_greedy (1.13x) |
| VRR_G_P_SAMECENTER | ng_alg (1.08x) | orig, ng_alg (1.00x) | ng, ng_greedy (1.67x) | ng_alg, ng1 (1.06x) | ng1, ng_alg, orig (1.02x) | ng_greedy (1.19x) |
| VRR_H_S_SAMECENTER | ng1 (1.13x) | ng1, ng (1.06x) | ng1, ng_greedy, orig, ng_untiled, ng_alg (1.00x) | ng_alg, ng_untiled, orig (1.02x) | orig, ng_untiled, ng_alg (1.00x) | ng_greedy (1.08x) |
| VRR_P_G_SAMECENTER | ng, ng_untiled (1.05x) | orig, ng_alg (1.00x) | ng, ng_greedy (1.73x) | ng_alg (1.07x) | ng_alg, ng1, orig (1.01x) | ng (1.16x) |
| VRR_S_H_SAMECENTER | ng1 (1.14x) | ng1, ng, ng_alg (1.06x) | ng_greedy, ng_alg, ng_untiled, orig (1.03x) | ng_alg, ng_untiled, orig (1.00x) | orig (1.00x) | ng_greedy, orig (1.03x) |
| VRR_D_G_SAMECENTER | orig, ng1, ng_alg, ng_untiled (1.00x) | orig (1.00x) | ng_greedy, ng (2.34x) | ng, ng_untiled, ng_greedy (1.31x) | ng_greedy, ng, ng_untiled (1.26x) | ng_greedy, ng (1.42x) |
| VRR_F_F_SAMECENTER | ng_alg, ng1 (1.03x) | ng1, orig, ng_alg (1.00x) | ng, ng_greedy (2.46x) | ng_greedy, ng, ng_untiled (1.20x) | ng, ng_untiled, ng_greedy (1.27x) | ng, ng_greedy (1.60x) |
| VRR_G_D_SAMECENTER | ng_alg (1.06x) | orig, ng_untiled, ng, ng_greedy, ng1 (1.00x) | ng, ng_greedy (2.25x) | ng_untiled, ng_greedy, ng (1.22x) | ng_greedy, ng, ng_untiled (1.19x) | ng, ng_greedy (1.25x) |
| VRR_H_P_SAMECENTER | ng_untiled, ng, ng_greedy (1.23x) | ng, ng_greedy, ng_untiled (1.23x) | ng, ng_greedy (2.56x) | ng_greedy, ng, ng_untiled (1.56x) | ng_untiled, ng, ng_greedy (1.42x) | ng, ng_greedy (1.87x) |
| VRR_I_S_SAMECENTER | ng_alg (1.22x) | ng_alg, ng_untiled, ng_greedy, ng, ng1 (1.12x) | ng_untiled (1.29x) | ng1, ng_alg (1.12x) | orig, ng1, ng_untiled, ng_alg (1.00x) | ng_greedy, ng (1.16x) |
| VRR_P_H_SAMECENTER | ng_untiled, ng (1.05x) | ng_untiled, ng, ng_greedy (1.11x) | ng_greedy, ng (2.44x) | ng, ng_untiled (1.50x) | ng_untiled, ng_greedy (1.41x) | ng, ng_greedy (1.87x) |
| VRR_S_I_SAMECENTER | ng_alg (1.16x) | ng, ng_untiled, ng_greedy (1.07x) | ng_untiled (1.22x) | ng_alg (1.15x) | orig, ng1 (1.00x) | ng_greedy (1.11x) |
| VRR_D_H_SAMECENTER | ng_untiled, ng (1.05x) | ng_untiled, ng, ng_alg (1.04x) | ng_greedy (2.59x) | ng_untiled, ng_greedy (1.11x) | ng_greedy, ng, ng_untiled (1.07x) | ng (1.59x) |
| VRR_F_G_SAMECENTER | ng, ng_untiled, ng_greedy (1.13x) | ng_untiled, ng, ng_greedy (1.10x) | ng, ng_greedy (3.06x) | ng_untiled, ng_greedy, ng (1.12x) | ng_untiled, ng_greedy, ng (1.05x) | ng_greedy, ng (2.11x) |
| VRR_G_F_SAMECENTER | ng_greedy, ng_untiled, ng (1.14x) | ng_untiled, ng, ng_greedy (1.13x) | ng_greedy, ng (2.96x) | ng_greedy, ng_untiled, ng (1.07x) | ng, ng_greedy, ng_untiled (1.04x) | ng_greedy (2.08x) |
| VRR_H_D_SAMECENTER | ng, ng_greedy, ng_untiled (1.14x) | ng, ng_greedy, ng_untiled (1.17x) | ng, ng_greedy (2.42x) | ng, ng_untiled, ng_greedy (1.06x) | ng_alg, orig, ng, ng_greedy, ng1, ng_untiled (1.00x) | ng (1.52x) |
| VRR_I_P_SAMECENTER | ng, ng_untiled, ng_greedy (1.41x) | ng_untiled, ng, ng_greedy (1.25x) | ng_greedy, ng (1.92x) | orig, ng, ng_greedy (1.00x) | orig, ng_greedy, ng (1.00x) | ng, ng_greedy (1.30x) |
| VRR_J_S_SAMECENTER | ng, ng_greedy (1.18x) | ng_greedy, ng (1.23x) | ng, ng_greedy (1.25x) | ng, ng_greedy (1.16x) | ng, ng_untiled, ng_greedy (1.19x) | ng (1.37x) |
| VRR_P_I_SAMECENTER | ng_untiled (1.27x) | ng_untiled (1.18x) | ng (1.95x) | ng1, ng_alg, ng_untiled, ng_greedy (1.12x) | ng_untiled, ng_greedy, ng, ng1 (1.06x) | ng, ng_greedy (1.34x) |
| VRR_S_J_SAMECENTER | ng_greedy, ng (1.17x) | ng, ng_greedy (1.22x) | ng, ng_greedy (1.26x) | ng_greedy, ng (1.32x) | ng, ng_greedy, ng_untiled (1.33x) | ng_untiled, ng (1.38x) |
| VRR_D_I_SAMECENTER | ng_untiled (1.07x) | ng_untiled, ng, ng_greedy (1.08x) | ng (2.54x) | ng_untiled, ng1, orig, ng_alg, ng, ng_greedy (1.00x) | ng_untiled, ng, ng_greedy (1.09x) | ng_greedy, ng (1.82x) |
| VRR_F_H_SAMECENTER | ng_alg, orig, ng1 (1.01x) | orig, ng_alg, ng1 (1.00x) | ng_greedy (2.83x) | orig, ng_alg, ng1 (1.00x) | ng, ng_greedy, ng_alg, ng1 (1.08x) | ng, ng_greedy (1.90x) |
| VRR_G_G_SAMECENTER | orig, ng_untiled, ng_alg, ng, ng1 (1.00x) | ng, ng_untiled, ng_greedy (1.05x) | ng_greedy, ng (2.82x) | ng_greedy, ng, ng_untiled, ng1 (1.04x) | ng_untiled, ng_greedy, ng (1.11x) | ng (1.84x) |
| VRR_H_F_SAMECENTER | ng, ng_greedy, ng_untiled (1.06x) | ng, ng_greedy, ng_untiled (1.11x) | ng (2.85x) | ng1, ng, ng_greedy, ng_alg, orig (1.02x) | ng, ng_greedy (1.10x) | ng_greedy (1.87x) |
| VRR_I_D_SAMECENTER | ng_untiled (1.21x) | ng_untiled (1.22x) | ng, ng_greedy (2.59x) | ng_untiled, ng1, orig (1.02x) | ng_untiled, ng_greedy, ng1, ng (1.08x) | ng (2.09x) |
| VRR_J_P_SAMECENTER | ng, ng_greedy (1.36x) | ng, ng_greedy, ng_untiled (1.32x) | ng_greedy, ng (1.87x) | ng_untiled, ng_alg, ng1 (1.11x) | ng_untiled, ng, ng_greedy (1.27x) | ng, ng_greedy (1.60x) |
| VRR_K_S_SAMECENTER | ng, ng_greedy, ng_untiled (2.36x) | ng, ng_greedy, ng_untiled (2.08x) | ng, ng_greedy (1.92x) | ng_greedy, ng_untiled, ng (2.23x) | ng_greedy, ng_untiled, ng (2.09x) | ng_untiled, ng_greedy (2.00x) |
| VRR_P_J_SAMECENTER | ng, ng_untiled, ng_greedy (1.22x) | ng_untiled, ng, ng_greedy (1.27x) | ng, ng_greedy (1.91x) | ng_untiled, ng1, ng_alg (1.13x) | ng_untiled, ng_greedy, ng (1.28x) | ng_greedy, ng (1.64x) |
| VRR_S_K_SAMECENTER | ng, ng_untiled, ng_greedy (2.25x) | ng_untiled, ng_greedy, ng (1.96x) | ng, ng_greedy (1.91x) | ng_greedy, ng, ng_untiled (2.25x) | ng_greedy, ng_untiled, ng (2.07x) | ng_greedy, ng_untiled (1.95x) |

### Per kernel: double, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 181.5 ± 4.9 | 159.4 ± 3.5 | 158.2 ± 10.6 | 157.6 ± 9.9 | 121.2 ± 3.6 | 121.2 ± 2.2 | 1.14 ± 0.04 | 1.15 ± 0.08 | 1.15 ± 0.08 | 1.50 ± 0.06 | 1.50 ± 0.05 |
| HRR_D_P | 344.6 ± 12.9 | 353.6 ± 28.5 | 316.2 ± 7.3 | 316.1 ± 6.4 | 245.6 ± 6.7 | 240.2 ± 6.5 | 0.97 ± 0.09 | 1.09 ± 0.05 | 1.09 ± 0.05 | 1.40 ± 0.06 | 1.43 ± 0.07 |
| HRR_P_D | 327.2 ± 8.4 | 319.0 ± 18.6 | 280.7 ± 6.2 | 280.3 ± 4.6 | 256.6 ± 10.8 | 251.0 ± 9.8 | 1.03 ± 0.07 | 1.17 ± 0.04 | 1.17 ± 0.04 | 1.28 ± 0.06 | 1.30 ± 0.06 |
| HRR_D_D | 1209.1 ± 93.1 | 859.9 ± 61.6 | 775.1 ± 6.8 | 825.4 ± 79.2 | 639.0 ± 87.9 | 630.2 ± 86.5 | 1.41 ± 0.15 | 1.56 ± 0.12 | 1.46 ± 0.18 | 1.89 ± 0.30 | 1.92 ± 0.30 |
| HRR_F_P | 1041.5 ± 114.6 | 705.4 ± 9.1 | 649.1 ± 9.9 | 677.2 ± 51.2 | 526.6 ± 69.7 | 530.1 ± 63.9 | 1.48 ± 0.16 | 1.60 ± 0.18 | 1.54 ± 0.21 | 1.98 ± 0.34 | 1.96 ± 0.32 |
| HRR_P_F | 965.0 ± 138.3 | 679.2 ± 21.8 | 615.4 ± 9.7 | 620.1 ± 16.2 | 471.1 ± 8.8 | 476.4 ± 8.8 | 1.42 ± 0.21 | 1.57 ± 0.23 | 1.56 ± 0.23 | 2.05 ± 0.30 | 2.03 ± 0.29 |
| HRR_D_F | 2819.7 ± 228.8 | 2190.9 ± 133.4 | 2116.1 ± 176.8 | 2110.5 ± 88.3 | 1595.4 ± 15.9 | 1588.7 ± 30.8 | 1.29 ± 0.13 | 1.33 ± 0.16 | 1.34 ± 0.12 | 1.77 ± 0.14 | 1.77 ± 0.15 |
| HRR_F_D | 2820.1 ± 125.2 | 2188.1 ± 93.6 | 1976.2 ± 91.2 | 2081.9 ± 105.2 | 1496.0 ± 13.7 | 1485.8 ± 14.1 | 1.29 ± 0.08 | 1.43 ± 0.09 | 1.35 ± 0.09 | 1.89 ± 0.09 | 1.90 ± 0.09 |
| HRR_G_P | 1888.6 ± 166.6 | 1386.1 ± 97.8 | 1204.4 ± 39.5 | 1323.2 ± 113.9 | 974.4 ± 46.5 | 976.7 ± 48.8 | 1.36 ± 0.15 | 1.57 ± 0.15 | 1.43 ± 0.18 | 1.94 ± 0.19 | 1.93 ± 0.20 |
| HRR_P_G | 1810.3 ± 86.8 | 1388.8 ± 14.3 | 1258.4 ± 42.7 | 1311.6 ± 107.4 | 1014.2 ± 62.2 | 1009.9 ± 57.1 | 1.30 ± 0.06 | 1.44 ± 0.08 | 1.38 ± 0.13 | 1.78 ± 0.14 | 1.79 ± 0.13 |
| HRR_D_G | 5286.9 ± 78.0 | 4605.0 ± 181.5 | 4280.5 ± 107.0 | 4102.4 ± 84.4 | 3015.4 ± 96.8 | 2973.0 ± 83.4 | 1.15 ± 0.05 | 1.24 ± 0.04 | 1.29 ± 0.03 | 1.75 ± 0.06 | 1.78 ± 0.06 |
| HRR_F_F | 6378.2 ± 324.0 | 5464.1 ± 141.2 | 6061.0 ± 321.6 | 5469.9 ± 387.8 | 4186.7 ± 43.2 | 4198.0 ± 114.7 | 1.17 ± 0.07 | 1.05 ± 0.08 | 1.17 ± 0.10 | 1.52 ± 0.08 | 1.52 ± 0.09 |
| HRR_G_D | 5155.5 ± 374.0 | 4645.8 ± 167.8 | 4213.7 ± 168.2 | 4007.2 ± 73.4 | 2848.5 ± 145.2 | 2790.4 ± 102.9 | 1.11 ± 0.09 | 1.22 ± 0.10 | 1.29 ± 0.10 | 1.81 ± 0.16 | 1.85 ± 0.15 |
| HRR_H_P | 3473.8 ± 158.3 | 2726.8 ± 167.4 | 2262.2 ± 163.0 | 2138.2 ± 141.0 | 1969.9 ± 67.9 | 1954.6 ± 49.5 | 1.27 ± 0.10 | 1.54 ± 0.13 | 1.62 ± 0.13 | 1.76 ± 0.10 | 1.78 ± 0.09 |
| HRR_P_H | 3613.5 ± 92.2 | 3030.4 ± 118.0 | 2420.1 ± 76.1 | 2326.1 ± 141.4 | 1892.1 ± 104.9 | 1871.4 ± 83.2 | 1.19 ± 0.06 | 1.49 ± 0.06 | 1.55 ± 0.10 | 1.91 ± 0.12 | 1.93 ± 0.10 |
| HRR_D_H | 8689.5 ± 712.3 | 7630.5 ± 137.0 | 6720.8 ± 197.7 | 6160.1 ± 356.6 | 4738.5 ± 35.5 | 4703.9 ± 27.6 | 1.14 ± 0.10 | 1.29 ± 0.11 | 1.41 ± 0.14 | 1.83 ± 0.15 | 1.85 ± 0.15 |
| HRR_F_G | 10554.3 ± 612.8 | 9097.2 ± 380.6 | 8151.6 ± 464.7 | 7282.5 ± 776.4 | 5779.8 ± 49.4 | 5802.3 ± 102.2 | 1.16 ± 0.08 | 1.29 ± 0.11 | 1.45 ± 0.18 | 1.83 ± 0.11 | 1.82 ± 0.11 |
| HRR_G_F | 10882.9 ± 924.1 | 9850.1 ± 280.4 | 10833.2 ± 644.8 | 9576.2 ± 620.5 | 7364.6 ± 140.6 | 7340.2 ± 159.0 | 1.10 ± 0.10 | 1.00 ± 0.10 | 1.14 ± 0.12 | 1.48 ± 0.13 | 1.48 ± 0.13 |
| HRR_H_D | 8794.9 ± 293.3 | 8218.4 ± 412.3 | 7325.6 ± 220.1 | 6707.8 ± 241.6 | 5191.4 ± 172.3 | 5155.7 ± 115.3 | 1.07 ± 0.06 | 1.20 ± 0.05 | 1.31 ± 0.06 | 1.69 ± 0.08 | 1.71 ± 0.07 |
| HRR_I_P | 5286.8 ± 224.0 | 4770.1 ± 172.9 | 3951.6 ± 111.7 | 3649.9 ± 186.3 | 3284.6 ± 319.3 | 3210.5 ± 224.8 | 1.11 ± 0.06 | 1.34 ± 0.07 | 1.45 ± 0.10 | 1.61 ± 0.17 | 1.65 ± 0.13 |
| HRR_P_I | 5628.6 ± 415.5 | 5364.4 ± 277.8 | 4276.2 ± 92.4 | 4120.6 ± 136.8 | 3027.9 ± 118.2 | 2983.1 ± 126.2 | 1.05 ± 0.09 | 1.32 ± 0.10 | 1.37 ± 0.11 | 1.86 ± 0.16 | 1.89 ± 0.16 |
| HRR_D_I | 12824.5 ± 233.7 | 12128.8 ± 243.4 | 10285.7 ± 348.2 | 9582.1 ± 604.0 | 7100.6 ± 223.5 | 6992.6 ± 73.7 | 1.06 ± 0.03 | 1.25 ± 0.05 | 1.34 ± 0.09 | 1.81 ± 0.07 | 1.83 ± 0.04 |
| HRR_F_H | 15576.1 ± 650.0 | 14355.5 ± 787.1 | 15947.2 ± 655.1 | 13826.0 ± 1164.7 | 10487.9 ± 176.6 | 10396.3 ± 217.2 | 1.09 ± 0.07 | 0.98 ± 0.06 | 1.13 ± 0.11 | 1.49 ± 0.07 | 1.50 ± 0.07 |
| HRR_G_G | 16385.9 ± 1094.9 | 15066.1 ± 451.8 | 17560.1 ± 398.2 | 15597.3 ± 873.3 | 11990.6 ± 467.6 | 12076.7 ± 294.0 | 1.09 ± 0.08 | 0.93 ± 0.07 | 1.05 ± 0.09 | 1.37 ± 0.11 | 1.36 ± 0.10 |
| HRR_H_F | 16839.6 ± 777.1 | 15493.3 ± 425.0 | 15736.0 ± 603.6 | 14637.4 ± 783.8 | 10610.2 ± 274.6 | 10571.8 ± 215.0 | 1.09 ± 0.06 | 1.07 ± 0.06 | 1.15 ± 0.08 | 1.59 ± 0.08 | 1.59 ± 0.08 |
| HRR_I_D | 13668.0 ± 321.0 | 12705.4 ± 285.8 | 11029.1 ± 219.0 | 10304.0 ± 189.9 | 7292.1 ± 71.0 | 7344.5 ± 127.5 | 1.08 ± 0.03 | 1.24 ± 0.04 | 1.33 ± 0.04 | 1.87 ± 0.05 | 1.86 ± 0.05 |
| HRR_J_P | 8347.8 ± 569.9 | 7336.6 ± 356.5 | 6125.3 ± 212.4 | 5378.1 ± 189.6 | 4794.8 ± 149.7 | 4824.9 ± 136.1 | 1.14 ± 0.10 | 1.36 ± 0.10 | 1.55 ± 0.12 | 1.74 ± 0.13 | 1.73 ± 0.13 |
| HRR_P_J | 8767.6 ± 895.9 | 8154.8 ± 198.2 | 6853.6 ± 206.6 | 6031.1 ± 555.1 | 4673.4 ± 195.6 | 4694.2 ± 148.7 | 1.08 ± 0.11 | 1.28 ± 0.14 | 1.45 ± 0.20 | 1.88 ± 0.21 | 1.87 ± 0.20 |
| HRR_P_P_SAMECENTER | 111.4 ± 13.5 | 105.8 ± 5.3 | 103.3 ± 4.1 | 103.2 ± 4.4 | 109.2 ± 3.0 | 109.4 ± 3.2 | 1.05 ± 0.14 | 1.08 ± 0.14 | 1.08 ± 0.14 | 1.02 ± 0.13 | 1.02 ± 0.13 |
| HRR_D_P_SAMECENTER | 263.0 ± 15.0 | 261.6 ± 17.5 | 251.1 ± 16.6 | 275.1 ± 48.7 | 184.4 ± 30.7 | 171.1 ± 2.8 | 1.01 ± 0.09 | 1.05 ± 0.09 | 0.96 ± 0.18 | 1.43 ± 0.25 | 1.54 ± 0.09 |
| HRR_P_D_SAMECENTER | 258.0 ± 12.9 | 263.3 ± 13.5 | 240.1 ± 7.2 | 238.1 ± 6.7 | 179.3 ± 23.1 | 171.1 ± 6.3 | 0.98 ± 0.07 | 1.07 ± 0.06 | 1.08 ± 0.06 | 1.44 ± 0.20 | 1.51 ± 0.09 |
| HRR_D_D_SAMECENTER | 463.5 ± 13.9 | 470.7 ± 8.2 | 422.3 ± 12.2 | 428.2 ± 11.4 | 353.1 ± 12.9 | 349.6 ± 8.2 | 0.98 ± 0.03 | 1.10 ± 0.05 | 1.08 ± 0.04 | 1.31 ± 0.06 | 1.33 ± 0.05 |
| HRR_F_P_SAMECENTER | 404.2 ± 16.5 | 406.0 ± 14.1 | 386.9 ± 7.5 | 387.3 ± 9.2 | 291.0 ± 14.9 | 291.7 ± 13.6 | 1.00 ± 0.05 | 1.04 ± 0.05 | 1.04 ± 0.05 | 1.39 ± 0.09 | 1.39 ± 0.09 |
| HRR_P_F_SAMECENTER | 417.3 ± 47.6 | 423.7 ± 40.9 | 423.6 ± 41.0 | 409.8 ± 33.8 | 303.0 ± 40.0 | 301.1 ± 46.9 | 0.98 ± 0.15 | 0.99 ± 0.15 | 1.02 ± 0.14 | 1.38 ± 0.24 | 1.39 ± 0.27 |
| HRR_D_F_SAMECENTER | 1157.4 ± 25.2 | 1174.6 ± 34.6 | 1126.3 ± 15.2 | 1139.8 ± 52.6 | 1252.4 ± 70.7 | 1215.0 ± 75.6 | 0.99 ± 0.04 | 1.03 ± 0.03 | 1.02 ± 0.05 | 0.92 ± 0.06 | 0.95 ± 0.06 |
| HRR_F_D_SAMECENTER | 1189.9 ± 34.5 | 1120.8 ± 13.9 | 1120.5 ± 3.8 | 1162.9 ± 79.3 | 1159.3 ± 71.2 | 1142.3 ± 58.6 | 1.06 ± 0.03 | 1.06 ± 0.03 | 1.02 ± 0.08 | 1.03 ± 0.07 | 1.04 ± 0.06 |
| HRR_G_P_SAMECENTER | 701.1 ± 36.6 | 689.5 ± 14.2 | 690.5 ± 9.8 | 690.4 ± 32.9 | 691.0 ± 62.1 | 679.3 ± 62.7 | 1.02 ± 0.06 | 1.02 ± 0.05 | 1.02 ± 0.07 | 1.01 ± 0.11 | 1.03 ± 0.11 |
| HRR_P_G_SAMECENTER | 699.1 ± 20.8 | 688.7 ± 8.8 | 693.0 ± 19.3 | 680.3 ± 7.7 | 645.0 ± 77.8 | 628.6 ± 73.1 | 1.02 ± 0.03 | 1.01 ± 0.04 | 1.03 ± 0.03 | 1.08 ± 0.13 | 1.11 ± 0.13 |
| HRR_D_G_SAMECENTER | 2494.7 ± 52.0 | 2496.8 ± 138.9 | 2501.2 ± 68.5 | 2493.7 ± 102.2 | 2368.5 ± 169.0 | 2317.2 ± 153.9 | 1.00 ± 0.06 | 1.00 ± 0.03 | 1.00 ± 0.05 | 1.05 ± 0.08 | 1.08 ± 0.07 |
| HRR_F_F_SAMECENTER | 2874.8 ± 41.5 | 2882.4 ± 22.1 | 2891.0 ± 12.9 | 2960.0 ± 36.3 | 2821.2 ± 191.6 | 2842.4 ± 115.8 | 1.00 ± 0.02 | 0.99 ± 0.02 | 0.97 ± 0.02 | 1.02 ± 0.07 | 1.01 ± 0.04 |
| HRR_G_D_SAMECENTER | 2437.0 ± 44.6 | 2458.6 ± 17.4 | 2451.4 ± 41.5 | 2465.9 ± 91.9 | 2299.1 ± 110.0 | 2296.6 ± 35.9 | 0.99 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.04 | 1.06 ± 0.05 | 1.06 ± 0.03 |
| HRR_H_P_SAMECENTER | 1488.1 ± 19.2 | 1478.7 ± 45.5 | 1466.0 ± 17.2 | 1523.5 ± 80.2 | 1421.0 ± 49.7 | 1413.2 ± 61.2 | 1.01 ± 0.03 | 1.02 ± 0.02 | 0.98 ± 0.05 | 1.05 ± 0.04 | 1.05 ± 0.05 |
| HRR_P_H_SAMECENTER | 1523.8 ± 36.1 | 1484.9 ± 17.8 | 1511.0 ± 12.5 | 1562.1 ± 92.7 | 1446.3 ± 79.4 | 1421.1 ± 75.1 | 1.03 ± 0.03 | 1.01 ± 0.03 | 0.98 ± 0.06 | 1.05 ± 0.06 | 1.07 ± 0.06 |
| HRR_D_H_SAMECENTER | 4479.4 ± 124.6 | 4538.4 ± 86.1 | 4549.8 ± 90.4 | 4273.0 ± 87.6 | 4043.9 ± 239.6 | 4001.8 ± 107.1 | 0.99 ± 0.03 | 0.98 ± 0.03 | 1.05 ± 0.04 | 1.11 ± 0.07 | 1.12 ± 0.04 |
| HRR_F_G_SAMECENTER | 5708.1 ± 91.1 | 5531.3 ± 116.0 | 5554.3 ± 45.1 | 5362.2 ± 74.6 | 5136.0 ± 173.5 | 5038.6 ± 168.4 | 1.03 ± 0.03 | 1.03 ± 0.02 | 1.06 ± 0.02 | 1.11 ± 0.04 | 1.13 ± 0.04 |
| HRR_G_F_SAMECENTER | 5616.1 ± 64.2 | 5458.4 ± 63.5 | 5460.4 ± 50.2 | 5230.8 ± 152.6 | 5063.7 ± 192.4 | 4992.8 ± 174.8 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.07 ± 0.03 | 1.11 ± 0.04 | 1.12 ± 0.04 |
| HRR_H_D_SAMECENTER | 4534.8 ± 62.0 | 4494.9 ± 76.8 | 4469.3 ± 71.6 | 4302.8 ± 66.4 | 4201.4 ± 355.0 | 4070.1 ± 105.3 | 1.01 ± 0.02 | 1.01 ± 0.02 | 1.05 ± 0.02 | 1.08 ± 0.09 | 1.11 ± 0.03 |
| HRR_I_P_SAMECENTER | 2691.1 ± 62.3 | 2678.3 ± 86.0 | 2741.7 ± 65.8 | 2620.8 ± 47.8 | 2413.2 ± 231.2 | 2374.9 ± 118.5 | 1.00 ± 0.04 | 0.98 ± 0.03 | 1.03 ± 0.03 | 1.12 ± 0.11 | 1.13 ± 0.06 |
| HRR_P_I_SAMECENTER | 2768.3 ± 123.3 | 2872.9 ± 196.9 | 2725.5 ± 30.1 | 2617.3 ± 95.1 | 2467.4 ± 146.2 | 2376.1 ± 76.6 | 0.96 ± 0.08 | 1.02 ± 0.05 | 1.06 ± 0.06 | 1.12 ± 0.08 | 1.17 ± 0.06 |
| HRR_D_I_SAMECENTER | 7360.0 ± 220.7 | 7424.0 ± 83.5 | 6707.9 ± 125.2 | 6236.5 ± 76.4 | 6183.9 ± 313.1 | 6107.6 ± 299.7 | 0.99 ± 0.03 | 1.10 ± 0.04 | 1.18 ± 0.04 | 1.19 ± 0.07 | 1.21 ± 0.07 |
| HRR_F_H_SAMECENTER | 9282.7 ± 96.2 | 9468.5 ± 234.7 | 8550.3 ± 59.6 | 8058.5 ± 168.2 | 8110.8 ± 413.4 | 7995.8 ± 275.8 | 0.98 ± 0.03 | 1.09 ± 0.01 | 1.15 ± 0.03 | 1.14 ± 0.06 | 1.16 ± 0.04 |
| HRR_G_G_SAMECENTER | 9937.6 ± 154.4 | 9972.1 ± 132.9 | 8936.6 ± 161.5 | 8599.0 ± 42.2 | 8410.5 ± 156.5 | 8331.5 ± 62.3 | 1.00 ± 0.02 | 1.11 ± 0.03 | 1.16 ± 0.02 | 1.18 ± 0.03 | 1.19 ± 0.02 |
| HRR_H_F_SAMECENTER | 9313.2 ± 75.5 | 9481.1 ± 142.4 | 8514.9 ± 150.4 | 8003.6 ± 57.2 | 7903.8 ± 289.7 | 7814.8 ± 259.2 | 0.98 ± 0.02 | 1.09 ± 0.02 | 1.16 ± 0.01 | 1.18 ± 0.04 | 1.19 ± 0.04 |
| HRR_I_D_SAMECENTER | 7161.3 ± 196.2 | 7352.1 ± 193.5 | 6550.9 ± 171.1 | 6144.4 ± 66.8 | 6004.6 ± 223.7 | 5853.4 ± 157.9 | 0.97 ± 0.04 | 1.09 ± 0.04 | 1.17 ± 0.03 | 1.19 ± 0.06 | 1.22 ± 0.05 |
| HRR_J_P_SAMECENTER | 4656.9 ± 137.7 | 4867.4 ± 211.2 | 4118.3 ± 38.2 | 3563.1 ± 81.8 | 3596.8 ± 249.9 | 3547.5 ± 215.8 | 0.96 ± 0.05 | 1.13 ± 0.04 | 1.31 ± 0.05 | 1.29 ± 0.10 | 1.31 ± 0.09 |
| HRR_P_J_SAMECENTER | 4966.2 ± 53.3 | 4967.3 ± 170.3 | 4098.2 ± 150.9 | 3634.6 ± 44.6 | 3597.7 ± 297.0 | 3567.6 ± 188.6 | 1.00 ± 0.04 | 1.21 ± 0.05 | 1.37 ± 0.02 | 1.38 ± 0.11 | 1.39 ± 0.08 |
| VRR_P_S | 48.1 ± 3.6 | 47.3 ± 3.7 | 46.2 ± 2.6 | 45.7 ± 3.0 | 47.4 ± 3.6 | 45.7 ± 3.0 | 1.02 ± 0.11 | 1.04 ± 0.10 | 1.05 ± 0.11 | 1.02 ± 0.11 | 1.05 ± 0.11 |
| VRR_S_P | 47.9 ± 3.4 | 47.5 ± 3.8 | 45.8 ± 2.8 | 45.7 ± 2.8 | 47.5 ± 4.0 | 47.2 ± 3.6 | 1.01 ± 0.11 | 1.05 ± 0.10 | 1.05 ± 0.10 | 1.01 ± 0.11 | 1.02 ± 0.11 |
| VRR_D_S | 65.8 ± 6.6 | 66.9 ± 5.8 | 66.6 ± 5.5 | 67.0 ± 6.1 | 80.0 ± 15.6 | 63.9 ± 6.3 | 0.98 ± 0.13 | 0.99 ± 0.13 | 0.98 ± 0.13 | 0.82 ± 0.18 | 1.03 ± 0.15 |
| VRR_P_P | 95.7 ± 2.1 | 76.3 ± 5.4 | 81.1 ± 16.9 | 77.6 ± 8.7 | 112.4 ± 6.9 | 78.1 ± 6.9 | 1.26 ± 0.09 | 1.18 ± 0.25 | 1.23 ± 0.14 | 0.85 ± 0.06 | 1.23 ± 0.11 |
| VRR_S_D | 67.7 ± 5.9 | 67.3 ± 6.7 | 66.1 ± 5.6 | 71.0 ± 12.3 | 73.0 ± 6.0 | 66.3 ± 5.8 | 1.01 ± 0.13 | 1.02 ± 0.12 | 0.95 ± 0.19 | 0.93 ± 0.11 | 1.02 ± 0.13 |
| VRR_D_P | 404.2 ± 133.6 | 190.7 ± 5.3 | 175.6 ± 7.7 | 176.2 ± 7.4 | 183.8 ± 12.1 | 178.4 ± 6.8 | 2.12 ± 0.70 | 2.30 ± 0.77 | 2.29 ± 0.76 | 2.20 ± 0.74 | 2.27 ± 0.75 |
| VRR_F_S | 145.0 ± 5.8 | 149.5 ± 8.1 | 138.8 ± 31.2 | 128.9 ± 8.6 | 129.4 ± 6.8 | 127.1 ± 6.2 | 0.97 ± 0.07 | 1.04 ± 0.24 | 1.12 ± 0.09 | 1.12 ± 0.07 | 1.14 ± 0.07 |
| VRR_P_D | 312.2 ± 50.3 | 194.6 ± 6.9 | 191.1 ± 4.5 | 192.5 ± 3.5 | 198.6 ± 13.8 | 192.2 ± 5.9 | 1.60 ± 0.26 | 1.63 ± 0.27 | 1.62 ± 0.26 | 1.57 ± 0.28 | 1.62 ± 0.27 |
| VRR_S_F | 142.3 ± 1.1 | 146.2 ± 1.1 | 125.5 ± 4.1 | 125.9 ± 4.2 | 130.5 ± 3.4 | 124.2 ± 1.4 | 0.97 ± 0.01 | 1.13 ± 0.04 | 1.13 ± 0.04 | 1.09 ± 0.03 | 1.15 ± 0.02 |
| VRR_D_D | 1397.0 ± 149.4 | 615.4 ± 33.4 | 577.2 ± 40.2 | 457.1 ± 67.3 | 440.6 ± 22.4 | 441.7 ± 28.0 | 2.27 ± 0.27 | 2.42 ± 0.31 | 3.06 ± 0.56 | 3.17 ± 0.38 | 3.16 ± 0.39 |
| VRR_F_P | 1233.8 ± 58.0 | 412.8 ± 4.8 | 371.7 ± 20.0 | 343.1 ± 8.2 | 340.5 ± 1.3 | 342.5 ± 1.7 | 2.99 ± 0.14 | 3.32 ± 0.24 | 3.60 ± 0.19 | 3.62 ± 0.17 | 3.60 ± 0.17 |
| VRR_G_S | 322.8 ± 2.4 | 304.2 ± 1.1 | 255.8 ± 6.8 | 254.0 ± 2.8 | 253.1 ± 2.6 | 254.6 ± 3.1 | 1.06 ± 0.01 | 1.26 ± 0.03 | 1.27 ± 0.02 | 1.28 ± 0.02 | 1.27 ± 0.02 |
| VRR_P_F | 962.0 ± 145.5 | 416.8 ± 21.8 | 406.8 ± 14.8 | 400.1 ± 27.3 | 413.1 ± 41.6 | 411.0 ± 48.3 | 2.31 ± 0.37 | 2.36 ± 0.37 | 2.40 ± 0.40 | 2.33 ± 0.42 | 2.34 ± 0.45 |
| VRR_S_G | 360.1 ± 23.0 | 319.7 ± 11.1 | 260.5 ± 11.1 | 261.7 ± 13.9 | 261.9 ± 20.7 | 261.2 ± 14.5 | 1.13 ± 0.08 | 1.38 ± 0.11 | 1.38 ± 0.11 | 1.37 ± 0.14 | 1.38 ± 0.12 |
| VRR_D_F | 3258.9 ± 126.2 | 2238.9 ± 87.2 | 2010.0 ± 220.2 | 1508.5 ± 122.5 | 1617.6 ± 52.9 | 1954.3 ± 791.0 | 1.46 ± 0.08 | 1.62 ± 0.19 | 2.16 ± 0.19 | 2.01 ± 0.10 | 1.67 ± 0.68 |
| VRR_F_D | 3568.3 ± 382.4 | 1919.2 ± 28.0 | 1678.4 ± 126.3 | 1180.9 ± 53.2 | 1191.8 ± 71.6 | 1184.7 ± 60.3 | 1.86 ± 0.20 | 2.13 ± 0.28 | 3.02 ± 0.35 | 2.99 ± 0.37 | 3.01 ± 0.36 |
| VRR_G_P | 2458.2 ± 75.7 | 1017.2 ± 64.0 | 858.8 ± 51.6 | 657.4 ± 41.4 | 651.1 ± 27.7 | 653.3 ± 25.3 | 2.42 ± 0.17 | 2.86 ± 0.19 | 3.74 ± 0.26 | 3.78 ± 0.20 | 3.76 ± 0.19 |
| VRR_H_S | 689.0 ± 55.4 | 601.4 ± 5.2 | 473.9 ± 3.7 | 473.4 ± 2.8 | 470.3 ± 2.1 | 477.8 ± 3.1 | 1.15 ± 0.09 | 1.45 ± 0.12 | 1.46 ± 0.12 | 1.47 ± 0.12 | 1.44 ± 0.12 |
| VRR_P_G | 1921.6 ± 255.4 | 1013.9 ± 48.5 | 963.6 ± 33.0 | 958.4 ± 78.5 | 946.0 ± 97.6 | 925.7 ± 87.0 | 1.90 ± 0.27 | 1.99 ± 0.27 | 2.00 ± 0.31 | 2.03 ± 0.34 | 2.08 ± 0.34 |
| VRR_S_H | 678.5 ± 47.9 | 599.4 ± 9.1 | 477.8 ± 7.8 | 481.6 ± 8.0 | 479.8 ± 4.5 | 476.5 ± 4.6 | 1.13 ± 0.08 | 1.42 ± 0.10 | 1.41 ± 0.10 | 1.41 ± 0.10 | 1.42 ± 0.10 |
| VRR_D_G | 6206.5 ± 140.4 | 4382.0 ± 181.4 | 4012.2 ± 279.0 | 2936.5 ± 99.7 | 3316.0 ± 43.1 | 3300.7 ± 36.3 | 1.42 ± 0.07 | 1.55 ± 0.11 | 2.11 ± 0.09 | 1.87 ± 0.05 | 1.88 ± 0.05 |
| VRR_F_F | 7803.7 ± 261.0 | 5151.7 ± 68.5 | 4411.2 ± 163.7 | 2701.6 ± 70.9 | 2754.7 ± 151.3 | 2769.7 ± 161.6 | 1.51 ± 0.05 | 1.77 ± 0.09 | 2.89 ± 0.12 | 2.83 ± 0.18 | 2.82 ± 0.19 |
| VRR_G_D | 6781.9 ± 506.9 | 3585.3 ± 65.3 | 3487.2 ± 138.6 | 2172.0 ± 88.4 | 2073.6 ± 128.3 | 2080.9 ± 123.6 | 1.89 ± 0.15 | 1.94 ± 0.16 | 3.12 ± 0.27 | 3.27 ± 0.32 | 3.26 ± 0.31 |
| VRR_H_P | 4597.8 ± 171.3 | 2251.4 ± 67.5 | 1828.8 ± 130.0 | 1171.0 ± 139.6 | 1209.3 ± 112.1 | 1198.6 ± 128.1 | 2.04 ± 0.10 | 2.51 ± 0.20 | 3.93 ± 0.49 | 3.80 ± 0.38 | 3.84 ± 0.43 |
| VRR_I_S | 1201.8 ± 136.3 | 1057.5 ± 39.8 | 783.9 ± 75.7 | 752.0 ± 28.4 | 751.2 ± 22.5 | 758.4 ± 23.7 | 1.14 ± 0.14 | 1.53 ± 0.23 | 1.60 ± 0.19 | 1.60 ± 0.19 | 1.58 ± 0.19 |
| VRR_P_H | 3304.5 ± 356.0 | 2049.3 ± 66.1 | 1979.2 ± 84.8 | 1601.2 ± 42.1 | 1644.6 ± 76.8 | 1636.3 ± 63.3 | 1.61 ± 0.18 | 1.67 ± 0.19 | 2.06 ± 0.23 | 2.01 ± 0.24 | 2.02 ± 0.23 |
| VRR_S_I | 1248.5 ± 65.0 | 1067.1 ± 22.4 | 760.1 ± 18.5 | 756.3 ± 19.2 | 768.9 ± 28.0 | 759.1 ± 26.9 | 1.17 ± 0.07 | 1.64 ± 0.09 | 1.65 ± 0.10 | 1.62 ± 0.10 | 1.64 ± 0.10 |
| VRR_D_H | 11469.3 ± 71.9 | 7403.1 ± 620.9 | 6853.5 ± 290.0 | 5234.8 ± 696.9 | 5035.5 ± 512.7 | 5051.4 ± 511.3 | 1.55 ± 0.13 | 1.67 ± 0.07 | 2.19 ± 0.29 | 2.28 ± 0.23 | 2.27 ± 0.23 |
| VRR_F_G | 15182.2 ± 72.0 | 12012.5 ± 289.7 | 8218.5 ± 363.1 | 4981.7 ± 328.6 | 4986.9 ± 123.4 | 4991.8 ± 95.6 | 1.26 ± 0.03 | 1.85 ± 0.08 | 3.05 ± 0.20 | 3.04 ± 0.08 | 3.04 ± 0.06 |
| VRR_G_F | 17260.6 ± 136.7 | 9288.3 ± 116.3 | 8047.0 ± 301.8 | 4253.2 ± 326.8 | 4032.6 ± 225.8 | 3945.9 ± 292.3 | 1.86 ± 0.03 | 2.14 ± 0.08 | 4.06 ± 0.31 | 4.28 ± 0.24 | 4.37 ± 0.33 |
| VRR_H_D | 15905.6 ± 187.6 | 6133.8 ± 320.9 | 5705.4 ± 237.6 | 3155.3 ± 50.1 | 3111.9 ± 80.9 | 3111.2 ± 97.0 | 2.59 ± 0.14 | 2.79 ± 0.12 | 5.04 ± 0.10 | 5.11 ± 0.15 | 5.11 ± 0.17 |
| VRR_I_P | 9846.3 ± 41.3 | 3684.6 ± 172.1 | 3345.2 ± 153.9 | 2033.9 ± 132.6 | 1925.4 ± 82.2 | 1902.1 ± 88.0 | 2.67 ± 0.13 | 2.94 ± 0.14 | 4.84 ± 0.32 | 5.11 ± 0.22 | 5.18 ± 0.24 |
| VRR_J_S | 2041.9 ± 81.6 | 1861.7 ± 68.7 | 1322.8 ± 57.0 | 1187.3 ± 8.5 | 1184.8 ± 10.8 | 1184.9 ± 9.4 | 1.10 ± 0.06 | 1.54 ± 0.09 | 1.72 ± 0.07 | 1.72 ± 0.07 | 1.72 ± 0.07 |
| VRR_P_I | 5619.4 ± 284.0 | 3904.3 ± 194.7 | 3588.0 ± 154.0 | 2648.1 ± 368.3 | 2557.5 ± 181.4 | 2523.5 ± 176.8 | 1.44 ± 0.10 | 1.57 ± 0.10 | 2.12 ± 0.31 | 2.20 ± 0.19 | 2.23 ± 0.19 |
| VRR_S_J | 2098.4 ± 84.4 | 1909.2 ± 72.6 | 1327.9 ± 50.1 | 1182.2 ± 29.7 | 1184.5 ± 37.3 | 1179.2 ± 25.9 | 1.10 ± 0.06 | 1.58 ± 0.09 | 1.78 ± 0.08 | 1.77 ± 0.09 | 1.78 ± 0.08 |
| VRR_D_I | 18720.2 ± 227.6 | 11375.9 ± 227.6 | 10719.5 ± 180.8 | 7372.8 ± 415.0 | 7487.1 ± 357.2 | 7404.6 ± 402.8 | 1.65 ± 0.04 | 1.75 ± 0.04 | 2.54 ± 0.15 | 2.50 ± 0.12 | 2.53 ± 0.14 |
| VRR_F_H | 26640.9 ± 147.0 | 19180.4 ± 397.6 | 14193.4 ± 156.3 | 8741.6 ± 735.9 | 8817.2 ± 1136.4 | 8796.2 ± 1067.0 | 1.39 ± 0.03 | 1.88 ± 0.02 | 3.05 ± 0.26 | 3.02 ± 0.39 | 3.03 ± 0.37 |
| VRR_G_G | 32145.8 ± 220.6 | 20979.8 ± 426.9 | 13995.2 ± 241.9 | 7421.0 ± 444.5 | 7121.8 ± 337.2 | 6996.5 ± 219.4 | 1.53 ± 0.03 | 2.30 ± 0.04 | 4.33 ± 0.26 | 4.51 ± 0.22 | 4.59 ± 0.15 |
| VRR_H_F | 34034.3 ± 153.6 | 15235.5 ± 392.7 | 11864.1 ± 609.5 | 5999.8 ± 394.5 | 6238.4 ± 305.8 | 6161.3 ± 317.3 | 2.23 ± 0.06 | 2.87 ± 0.15 | 5.67 ± 0.37 | 5.46 ± 0.27 | 5.52 ± 0.29 |
| VRR_I_D | 28657.0 ± 267.1 | 9206.2 ± 618.9 | 9050.7 ± 536.8 | 4579.0 ± 279.2 | 4578.3 ± 189.2 | 4486.9 ± 128.2 | 3.11 ± 0.21 | 3.17 ± 0.19 | 6.26 ± 0.39 | 6.26 ± 0.27 | 6.39 ± 0.19 |
| VRR_J_P | 15584.7 ± 220.7 | 5523.1 ± 164.1 | 4907.6 ± 200.7 | 3071.8 ± 342.8 | 2900.2 ± 132.8 | 2867.5 ± 133.3 | 2.82 ± 0.09 | 3.18 ± 0.14 | 5.07 ± 0.57 | 5.37 ± 0.26 | 5.43 ± 0.26 |
| VRR_K_S | 3705.2 ± 211.1 | 3150.0 ± 94.6 | 2006.1 ± 58.5 | 1701.3 ± 30.4 | 1755.1 ± 97.4 | 1716.5 ± 33.8 | 1.18 ± 0.08 | 1.85 ± 0.12 | 2.18 ± 0.13 | 2.11 ± 0.17 | 2.16 ± 0.13 |
| VRR_P_J | 10189.3 ± 37.3 | 5940.6 ± 137.7 | 5464.5 ± 321.4 | 3675.5 ± 351.9 | 3761.3 ± 191.7 | 3748.5 ± 123.5 | 1.72 ± 0.04 | 1.86 ± 0.11 | 2.77 ± 0.27 | 2.71 ± 0.14 | 2.72 ± 0.09 |
| VRR_S_K | 3477.0 ± 90.8 | 3015.4 ± 109.9 | 1929.3 ± 69.8 | 1720.1 ± 15.9 | 1737.3 ± 59.3 | 1696.7 ± 18.6 | 1.15 ± 0.05 | 1.80 ± 0.08 | 2.02 ± 0.06 | 2.00 ± 0.09 | 2.05 ± 0.06 |
| VRR_P_S_SAMECENTER | 45.2 ± 5.2 | 43.7 ± 4.4 | 43.4 ± 3.4 | 43.6 ± 3.7 | 43.7 ± 3.9 | 43.6 ± 3.6 | 1.03 ± 0.16 | 1.04 ± 0.15 | 1.04 ± 0.15 | 1.04 ± 0.15 | 1.04 ± 0.15 |
| VRR_S_P_SAMECENTER | 43.7 ± 3.1 | 43.4 ± 3.3 | 44.0 ± 3.9 | 43.7 ± 3.6 | 45.4 ± 0.9 | 45.5 ± 0.8 | 1.01 ± 0.11 | 0.99 ± 0.11 | 1.00 ± 0.11 | 0.96 ± 0.07 | 0.96 ± 0.07 |
| VRR_D_S_SAMECENTER | 67.1 ± 4.9 | 72.9 ± 6.3 | 66.6 ± 5.9 | 66.8 ± 5.3 | 70.8 ± 8.0 | 66.6 ± 5.2 | 0.92 ± 0.10 | 1.01 ± 0.12 | 1.00 ± 0.11 | 0.95 ± 0.13 | 1.01 ± 0.11 |
| VRR_P_P_SAMECENTER | 75.5 ± 3.6 | 76.0 ± 2.9 | 78.3 ± 7.4 | 76.5 ± 3.6 | 93.5 ± 1.4 | 77.3 ± 3.9 | 0.99 ± 0.06 | 0.96 ± 0.10 | 0.99 ± 0.07 | 0.81 ± 0.04 | 0.98 ± 0.07 |
| VRR_S_D_SAMECENTER | 65.1 ± 5.6 | 70.3 ± 6.2 | 64.6 ± 7.1 | 70.2 ± 12.5 | 67.6 ± 6.5 | 66.2 ± 7.6 | 0.93 ± 0.11 | 1.01 ± 0.14 | 0.93 ± 0.18 | 0.96 ± 0.12 | 0.98 ± 0.14 |
| VRR_D_P_SAMECENTER | 101.8 ± 10.6 | 106.7 ± 10.3 | 100.6 ± 10.4 | 101.5 ± 8.3 | 152.5 ± 22.2 | 103.7 ± 9.9 | 0.95 ± 0.14 | 1.01 ± 0.15 | 1.00 ± 0.13 | 0.67 ± 0.12 | 0.98 ± 0.14 |
| VRR_F_S_SAMECENTER | 119.3 ± 5.6 | 119.8 ± 8.3 | 113.5 ± 3.3 | 115.1 ± 2.2 | 121.1 ± 8.4 | 121.8 ± 11.4 | 1.00 ± 0.08 | 1.05 ± 0.06 | 1.04 ± 0.05 | 0.99 ± 0.08 | 0.98 ± 0.10 |
| VRR_P_D_SAMECENTER | 99.8 ± 11.9 | 111.1 ± 35.5 | 97.8 ± 10.9 | 96.8 ± 10.2 | 161.4 ± 38.4 | 106.5 ± 19.9 | 0.90 ± 0.31 | 1.02 ± 0.17 | 1.03 ± 0.16 | 0.62 ± 0.16 | 0.94 ± 0.21 |
| VRR_S_F_SAMECENTER | 123.0 ± 10.0 | 123.7 ± 10.5 | 116.5 ± 4.8 | 132.0 ± 35.2 | 132.5 ± 29.0 | 127.5 ± 16.9 | 0.99 ± 0.12 | 1.06 ± 0.10 | 0.93 ± 0.26 | 0.93 ± 0.22 | 0.96 ± 0.15 |
| VRR_D_D_SAMECENTER | 209.2 ± 7.4 | 206.8 ± 11.0 | 218.2 ± 11.8 | 210.3 ± 7.3 | 228.1 ± 27.2 | 214.1 ± 4.7 | 1.01 ± 0.06 | 0.96 ± 0.06 | 0.99 ± 0.05 | 0.92 ± 0.11 | 0.98 ± 0.04 |
| VRR_F_P_SAMECENTER | 168.0 ± 9.6 | 166.7 ± 10.6 | 171.2 ± 7.9 | 172.0 ± 12.8 | 239.0 ± 50.9 | 164.0 ± 10.5 | 1.01 ± 0.09 | 0.98 ± 0.07 | 0.98 ± 0.09 | 0.70 ± 0.16 | 1.02 ± 0.09 |
| VRR_G_S_SAMECENTER | 102.2 ± 4.0 | 107.2 ± 11.2 | 102.1 ± 5.0 | 101.5 ± 4.7 | 168.1 ± 12.2 | 96.4 ± 2.3 | 0.95 ± 0.11 | 1.00 ± 0.06 | 1.01 ± 0.06 | 0.61 ± 0.05 | 1.06 ± 0.05 |
| VRR_P_F_SAMECENTER | 168.8 ± 10.3 | 168.6 ± 9.5 | 172.0 ± 9.4 | 173.8 ± 9.4 | 214.2 ± 32.5 | 164.1 ± 11.2 | 1.00 ± 0.08 | 0.98 ± 0.08 | 0.97 ± 0.08 | 0.79 ± 0.13 | 1.03 ± 0.09 |
| VRR_S_G_SAMECENTER | 101.8 ± 2.8 | 109.4 ± 16.9 | 103.8 ± 16.0 | 103.3 ± 12.8 | 168.7 ± 16.3 | 102.9 ± 17.4 | 0.93 ± 0.15 | 0.98 ± 0.15 | 0.99 ± 0.12 | 0.60 ± 0.06 | 0.99 ± 0.17 |
| VRR_D_F_SAMECENTER | 978.1 ± 9.8 | 979.8 ± 15.5 | 977.3 ± 1.9 | 956.0 ± 19.7 | 950.1 ± 24.2 | 951.8 ± 24.6 | 1.00 ± 0.02 | 1.00 ± 0.01 | 1.02 ± 0.02 | 1.03 ± 0.03 | 1.03 ± 0.03 |
| VRR_F_D_SAMECENTER | 987.2 ± 2.3 | 989.7 ± 7.7 | 983.3 ± 6.7 | 970.5 ± 12.7 | 977.3 ± 40.1 | 972.4 ± 16.2 | 1.00 ± 0.01 | 1.00 ± 0.01 | 1.02 ± 0.01 | 1.01 ± 0.04 | 1.02 ± 0.02 |
| VRR_G_P_SAMECENTER | 395.0 ± 20.8 | 377.1 ± 7.4 | 365.6 ± 8.1 | 384.0 ± 32.3 | 389.0 ± 35.7 | 382.2 ± 32.3 | 1.05 ± 0.06 | 1.08 ± 0.06 | 1.03 ± 0.10 | 1.02 ± 0.11 | 1.03 ± 0.10 |
| VRR_H_S_SAMECENTER | 208.0 ± 15.9 | 184.2 ± 7.2 | 203.6 ± 9.2 | 207.8 ± 13.1 | 252.3 ± 44.8 | 201.4 ± 21.9 | 1.13 ± 0.10 | 1.02 ± 0.09 | 1.00 ± 0.10 | 0.82 ± 0.16 | 1.03 ± 0.14 |
| VRR_P_G_SAMECENTER | 414.5 ± 30.2 | 416.3 ± 58.8 | 410.4 ± 43.4 | 400.0 ± 21.6 | 408.6 ± 45.9 | 396.5 ± 40.4 | 1.00 ± 0.16 | 1.01 ± 0.13 | 1.04 ± 0.09 | 1.01 ± 0.14 | 1.05 ± 0.13 |
| VRR_S_H_SAMECENTER | 196.3 ± 22.7 | 172.8 ± 9.3 | 193.6 ± 28.0 | 197.7 ± 20.6 | 241.1 ± 40.4 | 187.3 ± 18.7 | 1.14 ± 0.15 | 1.01 ± 0.19 | 0.99 ± 0.15 | 0.81 ± 0.17 | 1.05 ± 0.16 |
| VRR_D_G_SAMECENTER | 2212.7 ± 190.7 | 2216.8 ± 168.8 | 2253.9 ± 161.9 | 2256.3 ± 19.5 | 2290.3 ± 36.2 | 2291.9 ± 32.3 | 1.00 ± 0.11 | 0.98 ± 0.11 | 0.98 ± 0.08 | 0.97 ± 0.08 | 0.97 ± 0.08 |
| VRR_F_F_SAMECENTER | 2759.4 ± 43.4 | 2720.0 ± 83.9 | 2668.0 ± 38.7 | 2773.2 ± 48.4 | 2813.8 ± 47.0 | 2792.7 ± 28.1 | 1.01 ± 0.04 | 1.03 ± 0.02 | 1.00 ± 0.02 | 0.98 ± 0.02 | 0.99 ± 0.02 |
| VRR_G_D_SAMECENTER | 2283.7 ± 177.5 | 2316.3 ± 186.9 | 2155.6 ± 124.5 | 2262.7 ± 79.8 | 2311.3 ± 33.1 | 2307.2 ± 27.7 | 0.99 ± 0.11 | 1.06 ± 0.10 | 1.01 ± 0.09 | 0.99 ± 0.08 | 0.99 ± 0.08 |
| VRR_H_P_SAMECENTER | 1400.9 ± 155.2 | 1260.6 ± 191.4 | 1329.4 ± 159.0 | 1137.7 ± 8.0 | 1143.3 ± 12.9 | 1139.3 ± 5.2 | 1.11 ± 0.21 | 1.05 ± 0.17 | 1.23 ± 0.14 | 1.23 ± 0.14 | 1.23 ± 0.14 |
| VRR_I_S_SAMECENTER | 396.2 ± 52.9 | 373.2 ± 74.9 | 324.6 ± 38.4 | 386.5 ± 48.0 | 400.5 ± 50.9 | 397.3 ± 52.7 | 1.06 ± 0.26 | 1.22 ± 0.22 | 1.03 ± 0.19 | 0.99 ± 0.18 | 1.00 ± 0.19 |
| VRR_P_H_SAMECENTER | 1207.8 ± 66.0 | 1227.0 ± 79.1 | 1195.5 ± 37.9 | 1147.2 ± 34.9 | 1183.0 ± 44.8 | 1161.3 ± 8.7 | 0.98 ± 0.08 | 1.01 ± 0.06 | 1.05 ± 0.07 | 1.02 ± 0.07 | 1.04 ± 0.06 |
| VRR_S_I_SAMECENTER | 373.0 ± 66.2 | 386.6 ± 84.8 | 322.9 ± 27.2 | 375.9 ± 51.3 | 379.7 ± 54.0 | 384.9 ± 62.9 | 0.96 ± 0.27 | 1.16 ± 0.23 | 0.99 ± 0.22 | 0.98 ± 0.22 | 0.97 ± 0.23 |
| VRR_D_H_SAMECENTER | 4294.7 ± 213.0 | 4392.8 ± 437.9 | 4299.6 ± 93.2 | 4088.2 ± 227.3 | 4229.0 ± 180.3 | 4150.1 ± 176.1 | 0.98 ± 0.11 | 1.00 ± 0.05 | 1.05 ± 0.08 | 1.02 ± 0.07 | 1.03 ± 0.07 |
| VRR_F_G_SAMECENTER | 5476.9 ± 80.2 | 5200.7 ± 209.8 | 5179.4 ± 219.4 | 4892.1 ± 192.9 | 4944.3 ± 441.3 | 4829.8 ± 409.4 | 1.05 ± 0.05 | 1.06 ± 0.05 | 1.12 ± 0.05 | 1.11 ± 0.10 | 1.13 ± 0.10 |
| VRR_G_F_SAMECENTER | 5466.2 ± 125.9 | 5339.2 ± 129.5 | 5337.2 ± 190.6 | 4784.2 ± 231.0 | 4777.3 ± 181.4 | 4786.0 ± 196.1 | 1.02 ± 0.03 | 1.02 ± 0.04 | 1.14 ± 0.06 | 1.14 ± 0.05 | 1.14 ± 0.05 |
| VRR_H_D_SAMECENTER | 4241.3 ± 195.3 | 4254.5 ± 65.4 | 4219.0 ± 32.4 | 3795.9 ± 228.5 | 3718.1 ± 191.4 | 3712.8 ± 179.1 | 1.00 ± 0.05 | 1.01 ± 0.05 | 1.12 ± 0.08 | 1.14 ± 0.08 | 1.14 ± 0.08 |
| VRR_I_P_SAMECENTER | 2550.2 ± 127.2 | 2499.4 ± 130.8 | 2511.4 ± 155.1 | 1823.8 ± 198.9 | 1856.3 ± 170.0 | 1803.0 ± 131.1 | 1.02 ± 0.07 | 1.02 ± 0.08 | 1.40 ± 0.17 | 1.37 ± 0.14 | 1.41 ± 0.12 |
| VRR_J_S_SAMECENTER | 846.2 ± 165.0 | 819.4 ± 144.3 | 905.4 ± 52.5 | 744.0 ± 117.2 | 725.4 ± 162.3 | 715.2 ± 179.2 | 1.03 ± 0.27 | 0.93 ± 0.19 | 1.14 ± 0.29 | 1.17 ± 0.35 | 1.18 ± 0.38 |
| VRR_P_I_SAMECENTER | 2469.3 ± 104.8 | 2590.8 ± 207.3 | 2489.1 ± 199.3 | 1951.7 ± 117.2 | 2090.5 ± 267.8 | 2032.0 ± 196.7 | 0.95 ± 0.09 | 0.99 ± 0.09 | 1.27 ± 0.09 | 1.18 ± 0.16 | 1.22 ± 0.13 |
| VRR_S_J_SAMECENTER | 836.8 ± 157.4 | 812.4 ± 133.2 | 902.0 ± 60.4 | 740.0 ± 100.0 | 713.1 ± 174.7 | 716.5 ± 178.6 | 1.03 ± 0.26 | 0.93 ± 0.19 | 1.13 ± 0.26 | 1.17 ± 0.36 | 1.17 ± 0.36 |
| VRR_D_I_SAMECENTER | 6664.8 ± 172.7 | 6674.8 ± 205.4 | 6754.8 ± 352.4 | 6238.7 ± 358.1 | 6575.5 ± 366.3 | 6515.1 ± 417.7 | 1.00 ± 0.04 | 0.99 ± 0.06 | 1.07 ± 0.07 | 1.01 ± 0.06 | 1.02 ± 0.07 |
| VRR_F_H_SAMECENTER | 8642.1 ± 197.8 | 8732.8 ± 396.9 | 8570.2 ± 283.6 | 9321.2 ± 300.0 | 9514.9 ± 296.7 | 9421.5 ± 132.3 | 0.99 ± 0.05 | 1.01 ± 0.04 | 0.93 ± 0.04 | 0.91 ± 0.04 | 0.92 ± 0.02 |
| VRR_G_G_SAMECENTER | 9037.8 ± 207.7 | 9265.5 ± 304.6 | 9111.5 ± 202.9 | 9079.2 ± 413.2 | 9321.2 ± 190.7 | 9141.4 ± 345.7 | 0.98 ± 0.04 | 0.99 ± 0.03 | 1.00 ± 0.05 | 0.97 ± 0.03 | 0.99 ± 0.04 |
| VRR_H_F_SAMECENTER | 8577.0 ± 331.5 | 8462.2 ± 413.7 | 8357.1 ± 180.7 | 8137.4 ± 677.2 | 8071.0 ± 378.5 | 8063.4 ± 329.8 | 1.01 ± 0.06 | 1.03 ± 0.05 | 1.05 ± 0.10 | 1.06 ± 0.06 | 1.06 ± 0.06 |
| VRR_I_D_SAMECENTER | 6796.2 ± 171.7 | 6779.9 ± 192.3 | 6711.7 ± 252.3 | 5617.4 ± 383.3 | 6101.2 ± 448.9 | 5953.2 ± 453.9 | 1.00 ± 0.04 | 1.01 ± 0.05 | 1.21 ± 0.09 | 1.11 ± 0.09 | 1.14 ± 0.09 |
| VRR_J_P_SAMECENTER | 4249.2 ± 185.2 | 4355.5 ± 259.9 | 4148.5 ± 80.7 | 3238.3 ± 92.9 | 3140.4 ± 99.1 | 3121.7 ± 104.8 | 0.98 ± 0.07 | 1.02 ± 0.05 | 1.31 ± 0.07 | 1.35 ± 0.07 | 1.36 ± 0.07 |
| VRR_K_S_SAMECENTER | 1913.9 ± 194.6 | 1863.6 ± 115.2 | 1262.8 ± 53.5 | 834.6 ± 91.8 | 828.4 ± 93.4 | 811.3 ± 86.2 | 1.03 ± 0.12 | 1.52 ± 0.17 | 2.29 ± 0.34 | 2.31 ± 0.35 | 2.36 ± 0.35 |
| VRR_P_J_SAMECENTER | 4095.4 ± 331.3 | 4186.7 ± 81.4 | 4224.1 ± 194.0 | 3411.5 ± 148.1 | 3438.2 ± 209.3 | 3355.4 ± 175.7 | 0.98 ± 0.08 | 0.97 ± 0.09 | 1.20 ± 0.11 | 1.19 ± 0.12 | 1.22 ± 0.12 |
| VRR_S_K_SAMECENTER | 1888.8 ± 171.2 | 1894.5 ± 131.0 | 1243.5 ± 57.9 | 843.1 ± 101.4 | 852.0 ± 128.5 | 838.0 ± 104.0 | 1.00 ± 0.11 | 1.52 ± 0.15 | 2.24 ± 0.34 | 2.22 ± 0.39 | 2.25 ± 0.35 |

### Per kernel: double, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 284.3 ± 9.3 | 252.8 ± 6.0 | 247.9 ± 6.0 | 247.1 ± 7.5 | 206.5 ± 12.7 | 207.1 ± 11.1 | 1.12 ± 0.05 | 1.15 ± 0.05 | 1.15 ± 0.05 | 1.38 ± 0.10 | 1.37 ± 0.09 |
| HRR_D_P | 540.7 ± 15.7 | 515.2 ± 12.7 | 487.3 ± 13.1 | 488.8 ± 14.1 | 403.7 ± 12.3 | 390.2 ± 8.1 | 1.05 ± 0.04 | 1.11 ± 0.04 | 1.11 ± 0.05 | 1.34 ± 0.06 | 1.39 ± 0.05 |
| HRR_P_D | 510.4 ± 17.8 | 495.8 ± 11.3 | 447.5 ± 6.3 | 447.4 ± 9.4 | 419.7 ± 13.6 | 401.6 ± 11.2 | 1.03 ± 0.04 | 1.14 ± 0.04 | 1.14 ± 0.05 | 1.22 ± 0.06 | 1.27 ± 0.06 |
| HRR_D_D | 2134.5 ± 215.1 | 1402.3 ± 37.5 | 1224.2 ± 52.1 | 1345.8 ± 136.7 | 979.9 ± 78.3 | 974.7 ± 79.9 | 1.52 ± 0.16 | 1.74 ± 0.19 | 1.59 ± 0.23 | 2.18 ± 0.28 | 2.19 ± 0.28 |
| HRR_F_P | 1740.0 ± 232.7 | 1136.8 ± 27.7 | 966.5 ± 21.8 | 960.1 ± 17.6 | 792.0 ± 21.1 | 778.4 ± 22.0 | 1.53 ± 0.21 | 1.80 ± 0.24 | 1.81 ± 0.24 | 2.20 ± 0.30 | 2.24 ± 0.31 |
| HRR_P_F | 1650.5 ± 250.9 | 1130.6 ± 82.9 | 962.7 ± 23.2 | 995.4 ± 106.2 | 807.4 ± 3.7 | 801.9 ± 14.6 | 1.46 ± 0.25 | 1.71 ± 0.26 | 1.66 ± 0.31 | 2.04 ± 0.31 | 2.06 ± 0.32 |
| HRR_D_F | 4612.4 ± 478.2 | 3518.8 ± 219.3 | 3114.1 ± 220.2 | 3032.6 ± 158.5 | 2258.4 ± 42.8 | 2230.9 ± 47.9 | 1.31 ± 0.16 | 1.48 ± 0.19 | 1.52 ± 0.18 | 2.04 ± 0.22 | 2.07 ± 0.22 |
| HRR_F_D | 4672.5 ± 292.7 | 3521.5 ± 103.8 | 2977.2 ± 238.4 | 3121.1 ± 226.7 | 2150.3 ± 34.0 | 2116.2 ± 20.8 | 1.33 ± 0.09 | 1.57 ± 0.16 | 1.50 ± 0.14 | 2.17 ± 0.14 | 2.21 ± 0.14 |
| HRR_G_P | 3430.0 ± 445.0 | 2481.3 ± 120.7 | 1927.1 ± 126.7 | 2104.2 ± 143.5 | 1596.3 ± 65.4 | 1568.1 ± 53.4 | 1.38 ± 0.19 | 1.78 ± 0.26 | 1.63 ± 0.24 | 2.15 ± 0.29 | 2.19 ± 0.29 |
| HRR_P_G | 3159.3 ± 284.7 | 2484.8 ± 113.9 | 2013.0 ± 41.1 | 2151.6 ± 180.2 | 1647.2 ± 69.1 | 1627.9 ± 77.0 | 1.27 ± 0.13 | 1.57 ± 0.15 | 1.47 ± 0.18 | 1.92 ± 0.19 | 1.94 ± 0.20 |
| HRR_D_G | 8688.6 ± 75.2 | 6940.5 ± 213.0 | 6094.0 ± 179.2 | 5915.8 ± 53.5 | 4272.1 ± 272.9 | 4193.9 ± 144.5 | 1.25 ± 0.04 | 1.43 ± 0.04 | 1.47 ± 0.02 | 2.03 ± 0.13 | 2.07 ± 0.07 |
| HRR_F_F | 9950.0 ± 370.7 | 8030.3 ± 269.9 | 7847.9 ± 337.7 | 7493.2 ± 544.7 | 5361.6 ± 206.7 | 5320.9 ± 36.6 | 1.24 ± 0.06 | 1.27 ± 0.07 | 1.33 ± 0.11 | 1.86 ± 0.10 | 1.87 ± 0.07 |
| HRR_G_D | 8201.4 ± 578.8 | 6890.6 ± 231.2 | 5902.0 ± 255.2 | 5691.9 ± 127.4 | 4100.5 ± 280.1 | 3976.8 ± 116.9 | 1.19 ± 0.09 | 1.39 ± 0.12 | 1.44 ± 0.11 | 2.00 ± 0.20 | 2.06 ± 0.16 |
| HRR_H_P | 6172.3 ± 486.9 | 4756.1 ± 401.3 | 3830.0 ± 405.3 | 3560.9 ± 387.6 | 3031.8 ± 117.9 | 2958.9 ± 50.5 | 1.30 ± 0.15 | 1.61 ± 0.21 | 1.73 ± 0.23 | 2.04 ± 0.18 | 2.09 ± 0.17 |
| HRR_P_H | 6413.0 ± 168.5 | 5156.6 ± 331.2 | 3808.1 ± 167.8 | 3640.3 ± 179.9 | 2903.7 ± 72.8 | 2899.7 ± 68.9 | 1.24 ± 0.09 | 1.68 ± 0.09 | 1.76 ± 0.10 | 2.21 ± 0.08 | 2.21 ± 0.08 |
| HRR_D_H | 13813.3 ± 1415.3 | 11794.8 ± 535.6 | 9585.1 ± 191.7 | 9018.6 ± 572.7 | 6751.9 ± 58.2 | 6685.5 ± 59.2 | 1.17 ± 0.13 | 1.44 ± 0.15 | 1.53 ± 0.18 | 2.05 ± 0.21 | 2.07 ± 0.21 |
| HRR_F_G | 16570.6 ± 1097.4 | 13104.2 ± 463.7 | 11197.5 ± 597.1 | 10434.6 ± 972.0 | 8282.9 ± 184.7 | 8281.1 ± 137.3 | 1.26 ± 0.09 | 1.48 ± 0.13 | 1.59 ± 0.18 | 2.00 ± 0.14 | 2.00 ± 0.14 |
| HRR_G_F | 16588.1 ± 1557.7 | 13991.2 ± 273.0 | 13916.7 ± 479.3 | 12551.9 ± 705.7 | 9230.9 ± 104.1 | 9258.5 ± 116.4 | 1.19 ± 0.11 | 1.19 ± 0.12 | 1.32 ± 0.14 | 1.80 ± 0.17 | 1.79 ± 0.17 |
| HRR_H_D | 13862.2 ± 660.3 | 12450.3 ± 373.3 | 10418.3 ± 519.3 | 9428.3 ± 166.5 | 6823.1 ± 105.4 | 7093.6 ± 599.8 | 1.11 ± 0.06 | 1.33 ± 0.09 | 1.47 ± 0.07 | 2.03 ± 0.10 | 1.95 ± 0.19 |
| HRR_I_P | 9267.1 ± 452.5 | 7903.2 ± 189.5 | 5969.8 ± 109.7 | 5734.0 ± 147.7 | 4733.0 ± 218.1 | 4736.7 ± 230.7 | 1.17 ± 0.06 | 1.55 ± 0.08 | 1.62 ± 0.09 | 1.96 ± 0.13 | 1.96 ± 0.13 |
| HRR_P_I | 9540.5 ± 894.8 | 8717.3 ± 387.8 | 6436.0 ± 134.4 | 6279.5 ± 69.6 | 4729.8 ± 311.5 | 4663.8 ± 249.6 | 1.09 ± 0.11 | 1.48 ± 0.14 | 1.52 ± 0.14 | 2.02 ± 0.23 | 2.05 ± 0.22 |
| HRR_D_I | 20397.5 ± 529.6 | 18157.7 ± 838.3 | 14717.9 ± 373.0 | 13624.5 ± 804.6 | 10404.6 ± 104.3 | 10354.6 ± 131.5 | 1.12 ± 0.06 | 1.39 ± 0.05 | 1.50 ± 0.10 | 1.96 ± 0.05 | 1.97 ± 0.06 |
| HRR_F_H | 24636.1 ± 609.7 | 21276.2 ± 1320.5 | 21243.0 ± 586.6 | 19076.0 ± 1491.9 | 13791.2 ± 584.5 | 14193.6 ± 1066.4 | 1.16 ± 0.08 | 1.16 ± 0.04 | 1.29 ± 0.11 | 1.79 ± 0.09 | 1.74 ± 0.14 |
| HRR_G_G | 26387.2 ± 1625.4 | 22639.8 ± 940.6 | 22371.3 ± 521.5 | 20366.8 ± 1293.5 | 14812.9 ± 113.3 | 14791.1 ± 197.5 | 1.17 ± 0.09 | 1.18 ± 0.08 | 1.30 ± 0.11 | 1.78 ± 0.11 | 1.78 ± 0.11 |
| HRR_H_F | 26067.6 ± 1572.9 | 22408.2 ± 483.2 | 20815.4 ± 804.4 | 19132.0 ± 955.2 | 13477.2 ± 216.8 | 13484.5 ± 228.3 | 1.16 ± 0.07 | 1.25 ± 0.09 | 1.36 ± 0.11 | 1.93 ± 0.12 | 1.93 ± 0.12 |
| HRR_I_D | 21795.3 ± 985.4 | 18968.0 ± 681.8 | 15215.2 ± 257.9 | 14109.1 ± 461.1 | 10122.0 ± 168.8 | 10107.1 ± 127.6 | 1.15 ± 0.07 | 1.43 ± 0.07 | 1.54 ± 0.09 | 2.15 ± 0.10 | 2.16 ± 0.10 |
| HRR_J_P | 14867.0 ± 820.1 | 12175.6 ± 710.2 | 9857.1 ± 370.2 | 8724.7 ± 480.6 | 7554.7 ± 203.1 | 7470.4 ± 199.1 | 1.22 ± 0.10 | 1.51 ± 0.10 | 1.70 ± 0.13 | 1.97 ± 0.12 | 1.99 ± 0.12 |
| HRR_P_J | 14888.5 ± 1894.2 | 13169.8 ± 471.3 | 10390.7 ± 356.7 | 9157.1 ± 664.3 | 7722.6 ± 193.3 | 7684.9 ± 187.1 | 1.13 ± 0.15 | 1.43 ± 0.19 | 1.63 ± 0.24 | 1.93 ± 0.25 | 1.94 ± 0.25 |
| HRR_P_P_SAMECENTER | 186.2 ± 6.0 | 189.4 ± 13.7 | 182.5 ± 3.6 | 181.8 ± 1.9 | 182.6 ± 5.5 | 179.8 ± 5.5 | 0.98 ± 0.08 | 1.02 ± 0.04 | 1.02 ± 0.03 | 1.02 ± 0.05 | 1.04 ± 0.05 |
| HRR_D_P_SAMECENTER | 385.2 ± 9.4 | 378.7 ± 12.6 | 357.6 ± 10.4 | 356.3 ± 8.1 | 258.9 ± 15.6 | 258.4 ± 15.8 | 1.02 ± 0.04 | 1.08 ± 0.04 | 1.08 ± 0.04 | 1.49 ± 0.10 | 1.49 ± 0.10 |
| HRR_P_D_SAMECENTER | 385.3 ± 18.4 | 375.9 ± 11.1 | 355.9 ± 14.5 | 356.3 ± 14.1 | 260.3 ± 16.3 | 260.4 ± 14.3 | 1.03 ± 0.06 | 1.08 ± 0.07 | 1.08 ± 0.07 | 1.48 ± 0.12 | 1.48 ± 0.11 |
| HRR_D_D_SAMECENTER | 622.8 ± 30.4 | 633.5 ± 24.6 | 593.7 ± 15.1 | 594.4 ± 13.9 | 547.7 ± 25.8 | 515.5 ± 9.0 | 0.98 ± 0.06 | 1.05 ± 0.06 | 1.05 ± 0.06 | 1.14 ± 0.08 | 1.21 ± 0.06 |
| HRR_F_P_SAMECENTER | 551.5 ± 20.3 | 554.2 ± 16.7 | 539.1 ± 12.5 | 544.7 ± 21.2 | 452.9 ± 13.3 | 455.2 ± 55.0 | 1.00 ± 0.05 | 1.02 ± 0.04 | 1.01 ± 0.05 | 1.22 ± 0.06 | 1.21 ± 0.15 |
| HRR_P_F_SAMECENTER | 558.2 ± 34.8 | 568.7 ± 33.8 | 582.1 ± 47.5 | 573.5 ± 20.9 | 463.3 ± 14.1 | 427.7 ± 9.8 | 0.98 ± 0.08 | 0.96 ± 0.10 | 0.97 ± 0.07 | 1.20 ± 0.08 | 1.31 ± 0.09 |
| HRR_D_F_SAMECENTER | 1472.3 ± 43.4 | 1469.1 ± 41.2 | 1417.7 ± 6.4 | 1441.1 ± 55.3 | 1402.4 ± 98.5 | 1387.6 ± 93.1 | 1.00 ± 0.04 | 1.04 ± 0.03 | 1.02 ± 0.05 | 1.05 ± 0.08 | 1.06 ± 0.08 |
| HRR_F_D_SAMECENTER | 1451.5 ± 46.0 | 1383.2 ± 22.9 | 1394.2 ± 18.2 | 1396.2 ± 25.6 | 1392.1 ± 76.0 | 1384.9 ± 88.4 | 1.05 ± 0.04 | 1.04 ± 0.04 | 1.04 ± 0.04 | 1.04 ± 0.07 | 1.05 ± 0.07 |
| HRR_G_P_SAMECENTER | 996.2 ± 62.3 | 968.2 ± 30.3 | 965.2 ± 28.0 | 970.0 ± 38.2 | 847.3 ± 29.3 | 815.9 ± 9.5 | 1.03 ± 0.07 | 1.03 ± 0.07 | 1.03 ± 0.08 | 1.18 ± 0.08 | 1.22 ± 0.08 |
| HRR_P_G_SAMECENTER | 1038.6 ± 64.6 | 986.6 ± 22.6 | 974.4 ± 23.0 | 975.9 ± 33.6 | 859.3 ± 48.3 | 834.2 ± 51.5 | 1.05 ± 0.07 | 1.07 ± 0.07 | 1.06 ± 0.08 | 1.21 ± 0.10 | 1.24 ± 0.11 |
| HRR_D_G_SAMECENTER | 3013.7 ± 106.7 | 2924.2 ± 103.3 | 2962.0 ± 77.9 | 2959.0 ± 173.9 | 2609.6 ± 16.3 | 2636.3 ± 21.9 | 1.03 ± 0.05 | 1.02 ± 0.04 | 1.02 ± 0.07 | 1.15 ± 0.04 | 1.14 ± 0.04 |
| HRR_F_F_SAMECENTER | 3431.0 ± 61.0 | 3410.7 ± 41.5 | 3410.4 ± 53.4 | 3442.4 ± 75.4 | 3016.0 ± 33.7 | 3009.2 ± 32.9 | 1.01 ± 0.02 | 1.01 ± 0.02 | 1.00 ± 0.03 | 1.14 ± 0.02 | 1.14 ± 0.02 |
| HRR_G_D_SAMECENTER | 2935.6 ± 74.2 | 2918.8 ± 37.6 | 2933.1 ± 44.2 | 2888.6 ± 90.5 | 2692.3 ± 145.9 | 2709.6 ± 167.2 | 1.01 ± 0.03 | 1.00 ± 0.03 | 1.02 ± 0.04 | 1.09 ± 0.07 | 1.08 ± 0.07 |
| HRR_H_P_SAMECENTER | 1954.9 ± 37.4 | 1901.2 ± 44.5 | 1919.2 ± 55.4 | 1930.0 ± 82.0 | 1779.8 ± 97.9 | 1785.3 ± 85.3 | 1.03 ± 0.03 | 1.02 ± 0.04 | 1.01 ± 0.05 | 1.10 ± 0.06 | 1.09 ± 0.06 |
| HRR_P_H_SAMECENTER | 2048.7 ± 55.5 | 2011.6 ± 70.2 | 2068.2 ± 56.4 | 2019.8 ± 104.8 | 1804.2 ± 74.1 | 1792.0 ± 64.3 | 1.02 ± 0.04 | 0.99 ± 0.04 | 1.01 ± 0.06 | 1.14 ± 0.06 | 1.14 ± 0.05 |
| HRR_D_H_SAMECENTER | 5725.1 ± 278.9 | 5641.5 ± 190.9 | 5672.0 ± 200.0 | 5193.4 ± 126.1 | 4658.0 ± 136.1 | 4661.3 ± 90.2 | 1.01 ± 0.06 | 1.01 ± 0.06 | 1.10 ± 0.06 | 1.23 ± 0.07 | 1.23 ± 0.06 |
| HRR_F_G_SAMECENTER | 6945.6 ± 109.1 | 6624.2 ± 82.5 | 6628.0 ± 78.4 | 6273.1 ± 145.8 | 5716.4 ± 220.1 | 5685.5 ± 208.2 | 1.05 ± 0.02 | 1.05 ± 0.02 | 1.11 ± 0.03 | 1.22 ± 0.05 | 1.22 ± 0.05 |
| HRR_G_F_SAMECENTER | 6800.1 ± 35.5 | 6547.3 ± 88.4 | 6498.8 ± 72.8 | 6151.9 ± 63.0 | 5727.7 ± 188.3 | 5654.2 ± 165.4 | 1.04 ± 0.02 | 1.05 ± 0.01 | 1.11 ± 0.01 | 1.19 ± 0.04 | 1.20 ± 0.04 |
| HRR_H_D_SAMECENTER | 5757.2 ± 112.9 | 5613.5 ± 44.2 | 5600.6 ± 65.3 | 5229.5 ± 68.2 | 4770.9 ± 195.1 | 4736.2 ± 144.7 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.10 ± 0.03 | 1.21 ± 0.05 | 1.22 ± 0.04 |
| HRR_I_P_SAMECENTER | 3834.8 ± 143.7 | 3763.5 ± 91.1 | 3833.5 ± 96.9 | 3501.5 ± 46.8 | 3074.4 ± 85.1 | 3036.2 ± 71.7 | 1.02 ± 0.05 | 1.00 ± 0.05 | 1.10 ± 0.04 | 1.25 ± 0.06 | 1.26 ± 0.06 |
| HRR_P_I_SAMECENTER | 3950.7 ± 175.1 | 3901.9 ± 83.1 | 3813.8 ± 208.5 | 3546.8 ± 101.3 | 3066.6 ± 82.6 | 3058.3 ± 91.1 | 1.01 ± 0.05 | 1.04 ± 0.07 | 1.11 ± 0.06 | 1.29 ± 0.07 | 1.29 ± 0.07 |
| HRR_D_I_SAMECENTER | 9640.6 ± 488.9 | 9527.7 ± 252.2 | 8092.7 ± 134.0 | 7529.5 ± 81.4 | 7223.8 ± 296.2 | 7234.9 ± 247.1 | 1.01 ± 0.06 | 1.19 ± 0.06 | 1.28 ± 0.07 | 1.33 ± 0.09 | 1.33 ± 0.08 |
| HRR_F_H_SAMECENTER | 11295.5 ± 538.5 | 11371.2 ± 445.9 | 9858.4 ± 273.4 | 9243.0 ± 238.5 | 9009.5 ± 280.4 | 9070.4 ± 292.9 | 0.99 ± 0.06 | 1.15 ± 0.06 | 1.22 ± 0.07 | 1.25 ± 0.07 | 1.25 ± 0.07 |
| HRR_G_G_SAMECENTER | 12373.3 ± 149.5 | 12217.1 ± 182.3 | 10613.6 ± 215.5 | 9920.0 ± 158.5 | 9425.2 ± 134.3 | 9356.4 ± 136.8 | 1.01 ± 0.02 | 1.17 ± 0.03 | 1.25 ± 0.02 | 1.31 ± 0.02 | 1.32 ± 0.03 |
| HRR_H_F_SAMECENTER | 11627.3 ± 23.6 | 11716.9 ± 191.9 | 9916.2 ± 83.6 | 9139.0 ± 73.4 | 8944.0 ± 257.6 | 8949.1 ± 277.9 | 0.99 ± 0.02 | 1.17 ± 0.01 | 1.27 ± 0.01 | 1.30 ± 0.04 | 1.30 ± 0.04 |
| HRR_I_D_SAMECENTER | 9263.5 ± 577.0 | 9434.0 ± 350.8 | 7865.5 ± 254.3 | 7332.4 ± 55.5 | 6976.1 ± 101.4 | 6999.2 ± 129.2 | 0.98 ± 0.07 | 1.18 ± 0.08 | 1.26 ± 0.08 | 1.33 ± 0.08 | 1.32 ± 0.09 |
| HRR_J_P_SAMECENTER | 6768.1 ± 303.1 | 6805.3 ± 293.8 | 5403.8 ± 220.5 | 4881.4 ± 109.1 | 4729.0 ± 193.1 | 4864.4 ± 274.7 | 0.99 ± 0.06 | 1.25 ± 0.08 | 1.39 ± 0.07 | 1.43 ± 0.09 | 1.39 ± 0.10 |
| HRR_P_J_SAMECENTER | 7393.3 ± 181.6 | 7012.0 ± 327.1 | 5415.0 ± 282.5 | 4914.5 ± 92.2 | 4670.4 ± 200.7 | 4653.8 ± 202.3 | 1.05 ± 0.06 | 1.37 ± 0.08 | 1.50 ± 0.05 | 1.58 ± 0.08 | 1.59 ± 0.08 |
| VRR_P_S | 111.8 ± 1.1 | 97.6 ± 6.5 | 97.7 ± 6.1 | 100.0 ± 5.3 | 108.9 ± 1.3 | 102.2 ± 0.8 | 1.15 ± 0.08 | 1.14 ± 0.07 | 1.12 ± 0.06 | 1.03 ± 0.02 | 1.09 ± 0.01 |
| VRR_S_P | 105.5 ± 12.9 | 96.3 ± 8.2 | 97.5 ± 6.4 | 97.6 ± 6.2 | 103.8 ± 7.4 | 96.4 ± 5.9 | 1.10 ± 0.16 | 1.08 ± 0.15 | 1.08 ± 0.15 | 1.02 ± 0.14 | 1.10 ± 0.15 |
| VRR_D_S | 138.2 ± 11.5 | 138.4 ± 11.5 | 137.8 ± 11.4 | 138.5 ± 10.3 | 154.9 ± 10.8 | 139.0 ± 10.8 | 1.00 ± 0.12 | 1.00 ± 0.12 | 1.00 ± 0.11 | 0.89 ± 0.10 | 0.99 ± 0.11 |
| VRR_P_P | 196.5 ± 7.7 | 164.6 ± 12.3 | 164.9 ± 11.4 | 167.6 ± 12.8 | 222.7 ± 12.0 | 165.1 ± 12.8 | 1.19 ± 0.10 | 1.19 ± 0.09 | 1.17 ± 0.10 | 0.88 ± 0.06 | 1.19 ± 0.10 |
| VRR_S_D | 133.2 ± 12.0 | 136.4 ± 9.4 | 135.1 ± 12.2 | 140.3 ± 11.0 | 156.1 ± 10.6 | 130.9 ± 12.3 | 0.98 ± 0.11 | 0.99 ± 0.13 | 0.95 ± 0.11 | 0.85 ± 0.10 | 1.02 ± 0.13 |
| VRR_D_P | 777.5 ± 225.8 | 396.9 ± 19.1 | 381.7 ± 18.3 | 381.2 ± 21.6 | 427.3 ± 38.3 | 383.6 ± 20.0 | 1.96 ± 0.58 | 2.04 ± 0.60 | 2.04 ± 0.60 | 1.82 ± 0.55 | 2.03 ± 0.60 |
| VRR_F_S | 297.5 ± 16.6 | 302.9 ± 14.0 | 264.0 ± 14.3 | 262.4 ± 13.4 | 268.1 ± 16.4 | 262.9 ± 11.4 | 0.98 ± 0.07 | 1.13 ± 0.09 | 1.13 ± 0.09 | 1.11 ± 0.09 | 1.13 ± 0.08 |
| VRR_P_D | 640.2 ± 39.0 | 412.6 ± 20.9 | 414.4 ± 15.9 | 414.8 ± 15.8 | 451.4 ± 44.6 | 413.6 ± 22.1 | 1.55 ± 0.12 | 1.55 ± 0.11 | 1.54 ± 0.11 | 1.42 ± 0.16 | 1.55 ± 0.13 |
| VRR_S_F | 297.9 ± 1.9 | 296.6 ± 1.6 | 257.4 ± 6.2 | 257.4 ± 2.4 | 264.1 ± 5.1 | 258.7 ± 3.2 | 1.00 ± 0.01 | 1.16 ± 0.03 | 1.16 ± 0.01 | 1.13 ± 0.02 | 1.15 ± 0.02 |
| VRR_D_D | 2882.1 ± 324.9 | 1671.1 ± 121.8 | 1391.8 ± 81.7 | 1193.8 ± 34.1 | 1198.7 ± 72.0 | 1198.3 ± 70.9 | 1.72 ± 0.23 | 2.07 ± 0.26 | 2.41 ± 0.28 | 2.40 ± 0.31 | 2.41 ± 0.31 |
| VRR_F_P | 2537.6 ± 214.5 | 1064.7 ± 140.1 | 994.5 ± 92.8 | 790.1 ± 23.2 | 786.1 ± 35.1 | 779.5 ± 33.4 | 2.38 ± 0.37 | 2.55 ± 0.32 | 3.21 ± 0.29 | 3.23 ± 0.31 | 3.26 ± 0.31 |
| VRR_G_S | 745.5 ± 20.1 | 682.9 ± 39.8 | 517.8 ± 3.5 | 527.7 ± 28.4 | 525.2 ± 16.0 | 516.5 ± 6.3 | 1.09 ± 0.07 | 1.44 ± 0.04 | 1.41 ± 0.08 | 1.42 ± 0.06 | 1.44 ± 0.04 |
| VRR_P_F | 2014.5 ± 321.8 | 1011.9 ± 75.2 | 932.0 ± 27.0 | 930.5 ± 23.2 | 935.2 ± 42.6 | 932.4 ± 38.0 | 1.99 ± 0.35 | 2.16 ± 0.35 | 2.17 ± 0.35 | 2.15 ± 0.36 | 2.16 ± 0.36 |
| VRR_S_G | 791.4 ± 32.6 | 677.1 ± 25.5 | 536.8 ± 31.7 | 538.3 ± 33.0 | 531.7 ± 35.5 | 533.1 ± 25.0 | 1.17 ± 0.07 | 1.47 ± 0.11 | 1.47 ± 0.11 | 1.49 ± 0.12 | 1.48 ± 0.09 |
| VRR_D_F | 6796.2 ± 275.3 | 4638.3 ± 207.1 | 4225.9 ± 254.6 | 3555.6 ± 183.1 | 3684.4 ± 118.3 | 4018.9 ± 791.8 | 1.47 ± 0.09 | 1.61 ± 0.12 | 1.91 ± 0.13 | 1.84 ± 0.10 | 1.69 ± 0.34 |
| VRR_F_D | 7350.5 ± 817.2 | 4279.7 ± 118.4 | 3439.9 ± 163.1 | 2790.9 ± 175.7 | 2836.3 ± 205.1 | 2805.4 ± 198.3 | 1.72 ± 0.20 | 2.14 ± 0.26 | 2.63 ± 0.34 | 2.59 ± 0.34 | 2.62 ± 0.35 |
| VRR_G_P | 5207.5 ± 82.3 | 2163.7 ± 124.2 | 2228.2 ± 182.5 | 1476.8 ± 58.7 | 1455.6 ± 86.3 | 1456.1 ± 62.8 | 2.41 ± 0.14 | 2.34 ± 0.19 | 3.53 ± 0.15 | 3.58 ± 0.22 | 3.58 ± 0.16 |
| VRR_H_S | 1533.5 ± 163.7 | 1318.4 ± 59.9 | 956.7 ± 24.2 | 956.7 ± 25.1 | 962.2 ± 5.4 | 960.4 ± 23.7 | 1.16 ± 0.13 | 1.60 ± 0.18 | 1.60 ± 0.18 | 1.59 ± 0.17 | 1.60 ± 0.17 |
| VRR_P_G | 4027.2 ± 374.7 | 2500.0 ± 189.2 | 2210.2 ± 80.4 | 2004.8 ± 146.4 | 2019.7 ± 190.5 | 2022.7 ± 197.2 | 1.61 ± 0.19 | 1.82 ± 0.18 | 2.01 ± 0.24 | 1.99 ± 0.26 | 1.99 ± 0.27 |
| VRR_S_H | 1487.2 ± 176.9 | 1306.3 ± 56.1 | 962.2 ± 43.3 | 943.7 ± 21.9 | 978.8 ± 19.8 | 946.4 ± 19.9 | 1.14 ± 0.14 | 1.55 ± 0.20 | 1.58 ± 0.19 | 1.52 ± 0.18 | 1.57 ± 0.19 |
| VRR_D_G | 13101.4 ± 488.7 | 9156.1 ± 397.4 | 7788.1 ± 691.6 | 6859.8 ± 362.5 | 8090.7 ± 278.7 | 8136.8 ± 283.4 | 1.43 ± 0.08 | 1.68 ± 0.16 | 1.91 ± 0.12 | 1.62 ± 0.08 | 1.61 ± 0.08 |
| VRR_F_F | 16199.0 ± 703.0 | 11260.3 ± 211.6 | 8444.6 ± 272.9 | 6357.2 ± 236.4 | 6334.1 ± 183.6 | 6461.1 ± 416.9 | 1.44 ± 0.07 | 1.92 ± 0.10 | 2.55 ± 0.15 | 2.56 ± 0.13 | 2.51 ± 0.19 |
| VRR_G_D | 14282.1 ± 997.0 | 7951.6 ± 176.4 | 6081.6 ± 200.6 | 5063.6 ± 129.7 | 5200.0 ± 148.2 | 5188.4 ± 155.8 | 1.80 ± 0.13 | 2.35 ± 0.18 | 2.82 ± 0.21 | 2.75 ± 0.21 | 2.75 ± 0.21 |
| VRR_H_P | 9229.2 ± 514.9 | 4781.5 ± 166.8 | 4028.4 ± 186.0 | 2734.9 ± 255.0 | 2861.3 ± 176.4 | 2796.3 ± 234.8 | 1.93 ± 0.13 | 2.29 ± 0.17 | 3.37 ± 0.37 | 3.23 ± 0.27 | 3.30 ± 0.33 |
| VRR_I_S | 2576.1 ± 192.7 | 2352.9 ± 108.6 | 1526.7 ± 50.9 | 1531.0 ± 34.0 | 1540.9 ± 36.6 | 1536.5 ± 44.3 | 1.09 ± 0.10 | 1.69 ± 0.14 | 1.68 ± 0.13 | 1.67 ± 0.13 | 1.68 ± 0.13 |
| VRR_P_H | 6887.6 ± 900.8 | 4360.2 ± 292.9 | 4251.1 ± 156.2 | 3524.6 ± 69.0 | 3623.5 ± 145.2 | 3602.1 ± 162.9 | 1.58 ± 0.23 | 1.62 ± 0.22 | 1.95 ± 0.26 | 1.90 ± 0.26 | 1.91 ± 0.26 |
| VRR_S_I | 2761.5 ± 177.1 | 2437.9 ± 158.3 | 1518.0 ± 13.3 | 1542.5 ± 33.3 | 1539.0 ± 40.3 | 1543.3 ± 45.3 | 1.13 ± 0.10 | 1.82 ± 0.12 | 1.79 ± 0.12 | 1.79 ± 0.12 | 1.79 ± 0.13 |
| VRR_D_H | 28583.8 ± 11531.1 | 14868.9 ± 839.4 | 14605.9 ± 600.1 | 11115.8 ± 598.6 | 11127.4 ± 684.6 | 11205.4 ± 870.5 | 1.92 ± 0.78 | 1.96 ± 0.79 | 2.57 ± 1.05 | 2.57 ± 1.05 | 2.55 ± 1.05 |
| VRR_F_G | 31019.0 ± 199.2 | 24792.4 ± 511.8 | 15440.4 ± 253.5 | 10934.2 ± 666.6 | 10730.0 ± 153.7 | 10690.8 ± 148.3 | 1.25 ± 0.03 | 2.01 ± 0.04 | 2.84 ± 0.17 | 2.89 ± 0.05 | 2.90 ± 0.04 |
| VRR_G_F | 35300.0 ± 655.2 | 20120.0 ± 928.9 | 14830.3 ± 230.2 | 9854.8 ± 814.4 | 9757.2 ± 1211.1 | 9762.2 ± 1231.5 | 1.75 ± 0.09 | 2.38 ± 0.06 | 3.58 ± 0.30 | 3.62 ± 0.45 | 3.62 ± 0.46 |
| VRR_H_D | 32460.1 ± 473.6 | 13232.0 ± 432.0 | 9771.7 ± 309.5 | 7513.2 ± 234.1 | 7563.8 ± 354.0 | 7573.4 ± 348.5 | 2.45 ± 0.09 | 3.32 ± 0.12 | 4.32 ± 0.15 | 4.29 ± 0.21 | 4.29 ± 0.21 |
| VRR_I_P | 20137.1 ± 122.1 | 7550.5 ± 277.6 | 7090.0 ± 276.1 | 4446.2 ± 254.3 | 4419.4 ± 202.0 | 4421.9 ± 185.0 | 2.67 ± 0.10 | 2.84 ± 0.11 | 4.53 ± 0.26 | 4.56 ± 0.21 | 4.55 ± 0.19 |
| VRR_J_S | 4325.2 ± 114.4 | 4084.1 ± 112.2 | 3016.7 ± 54.9 | 2419.6 ± 31.6 | 2458.7 ± 48.0 | 2453.3 ± 32.2 | 1.06 ± 0.04 | 1.43 ± 0.05 | 1.79 ± 0.05 | 1.76 ± 0.06 | 1.76 ± 0.05 |
| VRR_P_I | 11529.6 ± 793.1 | 8104.6 ± 445.2 | 7352.2 ± 325.8 | 5304.3 ± 255.4 | 5459.1 ± 265.5 | 5410.0 ± 271.3 | 1.42 ± 0.13 | 1.57 ± 0.13 | 2.17 ± 0.18 | 2.11 ± 0.18 | 2.13 ± 0.18 |
| VRR_S_J | 4513.9 ± 137.8 | 4349.3 ± 163.1 | 3119.4 ± 138.8 | 2417.2 ± 15.4 | 2441.1 ± 21.2 | 2424.1 ± 28.2 | 1.04 ± 0.05 | 1.45 ± 0.08 | 1.87 ± 0.06 | 1.85 ± 0.06 | 1.86 ± 0.06 |
| VRR_D_I | 38142.6 ± 515.9 | 22741.3 ± 533.8 | 22201.1 ± 801.1 | 16008.6 ± 507.0 | 15806.9 ± 344.3 | 15945.0 ± 609.8 | 1.68 ± 0.05 | 1.72 ± 0.07 | 2.38 ± 0.08 | 2.41 ± 0.06 | 2.39 ± 0.10 |
| VRR_F_H | 54381.4 ± 678.0 | 39429.6 ± 704.9 | 25589.5 ± 302.6 | 19204.5 ± 888.2 | 19441.1 ± 1672.0 | 19439.0 ± 1828.1 | 1.38 ± 0.03 | 2.13 ± 0.04 | 2.83 ± 0.14 | 2.80 ± 0.24 | 2.80 ± 0.27 |
| VRR_G_G | 65194.4 ± 157.3 | 44705.8 ± 537.2 | 24628.0 ± 645.0 | 15799.8 ± 314.3 | 15855.7 ± 424.9 | 15740.5 ± 368.3 | 1.46 ± 0.02 | 2.65 ± 0.07 | 4.13 ± 0.08 | 4.11 ± 0.11 | 4.14 ± 0.10 |
| VRR_H_F | 75657.6 ± 15324.9 | 34164.6 ± 830.1 | 21538.0 ± 879.0 | 13561.3 ± 349.5 | 13503.9 ± 940.1 | 13360.2 ± 767.5 | 2.21 ± 0.45 | 3.51 ± 0.73 | 5.58 ± 1.14 | 5.60 ± 1.20 | 5.66 ± 1.19 |
| VRR_I_D | 58164.9 ± 496.6 | 19981.3 ± 500.6 | 15650.1 ± 1018.1 | 9674.7 ± 426.6 | 9754.4 ± 333.9 | 9850.9 ± 308.1 | 2.91 ± 0.08 | 3.72 ± 0.24 | 6.01 ± 0.27 | 5.96 ± 0.21 | 5.90 ± 0.19 |
| VRR_J_P | 31898.0 ± 452.2 | 11584.4 ± 423.5 | 9982.7 ± 212.0 | 6466.0 ± 413.5 | 6474.0 ± 330.6 | 6515.5 ± 247.7 | 2.75 ± 0.11 | 3.20 ± 0.08 | 4.93 ± 0.32 | 4.93 ± 0.26 | 4.90 ± 0.20 |
| VRR_K_S | 7418.8 ± 529.5 | 6754.4 ± 220.3 | 4415.5 ± 139.7 | 3672.6 ± 85.9 | 3784.2 ± 88.9 | 3814.3 ± 83.2 | 1.10 ± 0.09 | 1.68 ± 0.13 | 2.02 ± 0.15 | 1.96 ± 0.15 | 1.95 ± 0.15 |
| VRR_P_J | 20596.7 ± 64.9 | 12186.3 ± 433.8 | 10944.8 ± 382.0 | 7707.5 ± 461.8 | 9144.1 ± 1711.5 | 8304.0 ± 395.9 | 1.69 ± 0.06 | 1.88 ± 0.07 | 2.67 ± 0.16 | 2.25 ± 0.42 | 2.48 ± 0.12 |
| VRR_S_K | 6830.0 ± 304.1 | 6678.4 ± 146.7 | 4361.5 ± 184.1 | 3680.8 ± 69.3 | 3731.7 ± 73.9 | 3716.7 ± 35.4 | 1.02 ± 0.05 | 1.57 ± 0.10 | 1.86 ± 0.09 | 1.83 ± 0.09 | 1.84 ± 0.08 |
| VRR_P_S_SAMECENTER | 90.5 ± 7.0 | 94.2 ± 4.5 | 87.3 ± 6.7 | 87.0 ± 6.9 | 87.0 ± 6.8 | 87.5 ± 6.2 | 0.96 ± 0.09 | 1.04 ± 0.11 | 1.04 ± 0.11 | 1.04 ± 0.11 | 1.03 ± 0.11 |
| VRR_S_P_SAMECENTER | 93.6 ± 0.7 | 91.1 ± 0.9 | 89.9 ± 1.0 | 90.6 ± 2.0 | 94.9 ± 11.4 | 89.9 ± 1.1 | 1.03 ± 0.01 | 1.04 ± 0.01 | 1.03 ± 0.02 | 0.99 ± 0.12 | 1.04 ± 0.01 |
| VRR_D_S_SAMECENTER | 140.9 ± 8.8 | 145.7 ± 9.9 | 138.7 ± 8.6 | 138.9 ± 7.7 | 144.5 ± 10.0 | 138.2 ± 8.2 | 0.97 ± 0.09 | 1.02 ± 0.09 | 1.01 ± 0.08 | 0.98 ± 0.09 | 1.02 ± 0.09 |
| VRR_P_P_SAMECENTER | 162.2 ± 9.7 | 160.6 ± 7.8 | 165.7 ± 11.5 | 162.7 ± 9.3 | 194.6 ± 8.4 | 165.2 ± 8.2 | 1.01 ± 0.08 | 0.98 ± 0.09 | 1.00 ± 0.08 | 0.83 ± 0.06 | 0.98 ± 0.08 |
| VRR_S_D_SAMECENTER | 137.0 ± 10.9 | 141.7 ± 11.6 | 135.8 ± 12.6 | 135.5 ± 10.7 | 139.1 ± 11.0 | 135.4 ± 11.7 | 0.97 ± 0.11 | 1.01 ± 0.12 | 1.01 ± 0.11 | 0.98 ± 0.11 | 1.01 ± 0.12 |
| VRR_D_P_SAMECENTER | 278.1 ± 22.2 | 282.0 ± 19.2 | 279.1 ± 18.1 | 280.9 ± 19.0 | 354.2 ± 45.6 | 288.8 ± 19.6 | 0.99 ± 0.10 | 1.00 ± 0.10 | 0.99 ± 0.10 | 0.79 ± 0.12 | 0.96 ± 0.10 |
| VRR_F_S_SAMECENTER | 245.4 ± 22.9 | 226.8 ± 12.5 | 222.3 ± 8.1 | 225.1 ± 5.7 | 237.9 ± 17.0 | 229.3 ± 16.8 | 1.08 ± 0.12 | 1.10 ± 0.11 | 1.09 ± 0.11 | 1.03 ± 0.12 | 1.07 ± 0.13 |
| VRR_P_D_SAMECENTER | 271.9 ± 29.4 | 275.1 ± 30.9 | 274.8 ± 31.9 | 285.0 ± 25.8 | 351.4 ± 36.4 | 286.6 ± 22.0 | 0.99 ± 0.15 | 0.99 ± 0.16 | 0.95 ± 0.13 | 0.77 ± 0.12 | 0.95 ± 0.13 |
| VRR_S_F_SAMECENTER | 242.0 ± 23.0 | 229.1 ± 9.6 | 226.5 ± 7.5 | 225.5 ± 8.4 | 239.7 ± 18.3 | 232.5 ± 16.4 | 1.06 ± 0.11 | 1.07 ± 0.11 | 1.07 ± 0.11 | 1.01 ± 0.12 | 1.04 ± 0.12 |
| VRR_D_D_SAMECENTER | 629.6 ± 35.6 | 610.1 ± 37.8 | 607.6 ± 11.5 | 613.1 ± 13.8 | 665.4 ± 33.7 | 613.6 ± 3.8 | 1.03 ± 0.09 | 1.04 ± 0.06 | 1.03 ± 0.06 | 0.95 ± 0.07 | 1.03 ± 0.06 |
| VRR_F_P_SAMECENTER | 484.9 ± 22.3 | 493.0 ± 27.3 | 491.5 ± 29.3 | 498.5 ± 25.1 | 547.1 ± 42.4 | 500.0 ± 31.1 | 0.98 ± 0.07 | 0.99 ± 0.07 | 0.97 ± 0.07 | 0.89 ± 0.08 | 0.97 ± 0.07 |
| VRR_G_S_SAMECENTER | 242.1 ± 3.8 | 265.6 ± 31.2 | 254.7 ± 13.8 | 251.0 ± 7.1 | 345.5 ± 18.4 | 245.2 ± 4.3 | 0.91 ± 0.11 | 0.95 ± 0.05 | 0.96 ± 0.03 | 0.70 ± 0.04 | 0.99 ± 0.02 |
| VRR_P_F_SAMECENTER | 504.5 ± 56.2 | 527.0 ± 46.0 | 522.5 ± 58.9 | 523.5 ± 53.2 | 575.6 ± 57.5 | 521.1 ± 50.1 | 0.96 ± 0.14 | 0.97 ± 0.15 | 0.96 ± 0.15 | 0.88 ± 0.13 | 0.97 ± 0.14 |
| VRR_S_G_SAMECENTER | 243.9 ± 9.0 | 259.7 ± 17.6 | 247.6 ± 7.0 | 245.6 ± 5.8 | 342.6 ± 36.0 | 246.1 ± 11.1 | 0.94 ± 0.07 | 0.99 ± 0.05 | 0.99 ± 0.04 | 0.71 ± 0.08 | 0.99 ± 0.06 |
| VRR_D_F_SAMECENTER | 1966.9 ± 33.3 | 1981.3 ± 8.6 | 1967.2 ± 13.9 | 1969.3 ± 36.6 | 1978.6 ± 83.8 | 1940.4 ± 58.6 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.00 ± 0.03 | 0.99 ± 0.05 | 1.01 ± 0.04 |
| VRR_F_D_SAMECENTER | 1952.6 ± 2.6 | 1981.1 ± 16.4 | 1942.6 ± 17.9 | 1969.7 ± 55.6 | 1996.6 ± 106.2 | 1953.0 ± 50.5 | 0.99 ± 0.01 | 1.01 ± 0.01 | 0.99 ± 0.03 | 0.98 ± 0.05 | 1.00 ± 0.03 |
| VRR_G_P_SAMECENTER | 996.7 ± 90.3 | 1037.2 ± 100.6 | 1004.6 ± 70.4 | 1057.7 ± 111.9 | 1067.6 ± 121.9 | 1086.9 ± 146.5 | 0.96 ± 0.13 | 0.99 ± 0.11 | 0.94 ± 0.13 | 0.93 ± 0.14 | 0.92 ± 0.15 |
| VRR_H_S_SAMECENTER | 455.1 ± 46.9 | 427.8 ± 29.5 | 441.0 ± 36.0 | 450.4 ± 24.9 | 534.0 ± 53.1 | 433.5 ± 33.1 | 1.06 ± 0.13 | 1.03 ± 0.14 | 1.01 ± 0.12 | 0.85 ± 0.12 | 1.05 ± 0.13 |
| VRR_P_G_SAMECENTER | 964.3 ± 32.9 | 1057.7 ± 124.4 | 985.1 ± 42.1 | 1042.3 ± 47.8 | 1024.2 ± 65.0 | 1015.6 ± 55.4 | 0.91 ± 0.11 | 0.98 ± 0.05 | 0.93 ± 0.05 | 0.94 ± 0.07 | 0.95 ± 0.06 |
| VRR_S_H_SAMECENTER | 454.9 ± 51.3 | 429.5 ± 37.6 | 440.8 ± 45.3 | 446.9 ± 36.1 | 515.8 ± 64.8 | 433.8 ± 39.9 | 1.06 ± 0.15 | 1.03 ± 0.16 | 1.02 ± 0.14 | 0.88 ± 0.15 | 1.05 ± 0.15 |
| VRR_D_G_SAMECENTER | 4450.9 ± 223.4 | 4646.2 ± 328.9 | 4683.8 ± 311.6 | 4608.3 ± 54.1 | 4653.6 ± 53.4 | 4676.8 ± 20.4 | 0.96 ± 0.08 | 0.95 ± 0.08 | 0.97 ± 0.05 | 0.96 ± 0.05 | 0.95 ± 0.05 |
| VRR_F_F_SAMECENTER | 5338.5 ± 36.0 | 5333.8 ± 283.8 | 5415.2 ± 217.7 | 5841.9 ± 51.8 | 5860.6 ± 112.9 | 5801.6 ± 49.1 | 1.00 ± 0.05 | 0.99 ± 0.04 | 0.91 ± 0.01 | 0.91 ± 0.02 | 0.92 ± 0.01 |
| VRR_G_D_SAMECENTER | 4596.2 ± 420.5 | 4730.1 ± 293.4 | 4765.2 ± 397.4 | 4633.2 ± 17.8 | 4652.6 ± 62.4 | 4648.0 ± 55.1 | 0.97 ± 0.11 | 0.96 ± 0.12 | 0.99 ± 0.09 | 0.99 ± 0.09 | 0.99 ± 0.09 |
| VRR_H_P_SAMECENTER | 2811.2 ± 198.9 | 2560.7 ± 180.6 | 2733.6 ± 250.6 | 2322.9 ± 14.2 | 2289.8 ± 25.5 | 2278.4 ± 12.3 | 1.10 ± 0.11 | 1.03 ± 0.12 | 1.21 ± 0.09 | 1.23 ± 0.09 | 1.23 ± 0.09 |
| VRR_I_S_SAMECENTER | 888.5 ± 69.5 | 815.8 ± 58.9 | 792.4 ± 10.8 | 796.9 ± 27.3 | 798.0 ± 38.8 | 798.2 ± 45.4 | 1.09 ± 0.12 | 1.12 ± 0.09 | 1.11 ± 0.10 | 1.11 ± 0.10 | 1.11 ± 0.11 |
| VRR_P_H_SAMECENTER | 2579.4 ± 162.1 | 2645.9 ± 241.8 | 2596.6 ± 165.2 | 2324.4 ± 42.6 | 2344.3 ± 14.8 | 2335.2 ± 9.0 | 0.97 ± 0.11 | 0.99 ± 0.09 | 1.11 ± 0.07 | 1.10 ± 0.07 | 1.10 ± 0.07 |
| VRR_S_I_SAMECENTER | 872.6 ± 101.2 | 861.1 ± 86.5 | 849.6 ± 51.8 | 822.5 ± 56.6 | 823.4 ± 55.8 | 817.1 ± 66.2 | 1.01 ± 0.16 | 1.03 ± 0.13 | 1.06 ± 0.14 | 1.06 ± 0.14 | 1.07 ± 0.15 |
| VRR_D_H_SAMECENTER | 8250.8 ± 203.3 | 8156.7 ± 353.7 | 8077.5 ± 289.5 | 7910.6 ± 497.8 | 8172.8 ± 555.8 | 8005.0 ± 430.6 | 1.01 ± 0.05 | 1.02 ± 0.04 | 1.04 ± 0.07 | 1.01 ± 0.07 | 1.03 ± 0.06 |
| VRR_F_G_SAMECENTER | 10546.8 ± 266.3 | 10442.4 ± 241.4 | 10456.6 ± 369.3 | 9605.2 ± 438.7 | 9673.3 ± 317.3 | 9637.8 ± 251.1 | 1.01 ± 0.03 | 1.01 ± 0.04 | 1.10 ± 0.06 | 1.09 ± 0.05 | 1.09 ± 0.04 |
| VRR_G_F_SAMECENTER | 10209.0 ± 237.0 | 10116.0 ± 278.0 | 10178.4 ± 418.7 | 9021.6 ± 260.7 | 9075.4 ± 280.3 | 9038.8 ± 288.7 | 1.01 ± 0.04 | 1.00 ± 0.05 | 1.13 ± 0.04 | 1.12 ± 0.04 | 1.13 ± 0.04 |
| VRR_H_D_SAMECENTER | 8338.8 ± 280.2 | 8083.0 ± 163.5 | 7899.8 ± 121.1 | 7305.5 ± 536.0 | 7156.8 ± 308.6 | 7110.9 ± 288.3 | 1.03 ± 0.04 | 1.06 ± 0.04 | 1.14 ± 0.09 | 1.17 ± 0.06 | 1.17 ± 0.06 |
| VRR_I_P_SAMECENTER | 4870.8 ± 266.7 | 4906.6 ± 184.2 | 4835.8 ± 199.9 | 3910.4 ± 267.3 | 3983.8 ± 236.8 | 3969.4 ± 241.5 | 0.99 ± 0.07 | 1.01 ± 0.07 | 1.25 ± 0.11 | 1.22 ± 0.10 | 1.23 ± 0.10 |
| VRR_J_S_SAMECENTER | 1847.8 ± 285.1 | 1849.5 ± 239.7 | 1986.5 ± 60.3 | 1577.6 ± 125.6 | 1497.2 ± 215.3 | 1497.7 ± 212.8 | 1.00 ± 0.20 | 0.93 ± 0.15 | 1.17 ± 0.20 | 1.23 ± 0.26 | 1.23 ± 0.26 |
| VRR_P_I_SAMECENTER | 4751.6 ± 238.0 | 4757.5 ± 160.7 | 4781.5 ± 368.9 | 4039.5 ± 214.4 | 4185.8 ± 224.5 | 4191.8 ± 230.3 | 1.00 ± 0.06 | 0.99 ± 0.09 | 1.18 ± 0.09 | 1.14 ± 0.08 | 1.13 ± 0.08 |
| VRR_S_J_SAMECENTER | 1866.3 ± 316.6 | 1866.4 ± 273.1 | 1984.2 ± 152.9 | 1595.1 ± 194.8 | 1530.7 ± 254.1 | 1528.1 ± 260.9 | 1.00 ± 0.22 | 0.94 ± 0.18 | 1.17 ± 0.24 | 1.22 ± 0.29 | 1.22 ± 0.29 |
| VRR_D_I_SAMECENTER | 12898.8 ± 197.8 | 13199.4 ± 208.2 | 13185.4 ± 277.6 | 11902.5 ± 175.5 | 11968.6 ± 225.7 | 11952.6 ± 224.5 | 0.98 ± 0.02 | 0.98 ± 0.03 | 1.08 ± 0.02 | 1.08 ± 0.03 | 1.08 ± 0.03 |
| VRR_F_H_SAMECENTER | 17153.4 ± 525.0 | 17403.5 ± 329.2 | 17257.3 ± 393.4 | 18327.3 ± 218.2 | 18459.8 ± 123.8 | 18620.0 ± 490.1 | 0.99 ± 0.04 | 0.99 ± 0.04 | 0.94 ± 0.03 | 0.93 ± 0.03 | 0.92 ± 0.04 |
| VRR_G_G_SAMECENTER | 18143.3 ± 280.9 | 18331.6 ± 534.7 | 18358.5 ± 516.2 | 17306.7 ± 729.0 | 17309.0 ± 394.3 | 17224.5 ± 557.4 | 0.99 ± 0.03 | 0.99 ± 0.03 | 1.05 ± 0.05 | 1.05 ± 0.03 | 1.05 ± 0.04 |
| VRR_H_F_SAMECENTER | 16844.3 ± 470.7 | 16979.2 ± 363.4 | 17055.2 ± 513.6 | 15536.2 ± 537.3 | 15252.7 ± 345.3 | 15124.6 ± 225.7 | 0.99 ± 0.03 | 0.99 ± 0.04 | 1.08 ± 0.05 | 1.10 ± 0.04 | 1.11 ± 0.04 |
| VRR_I_D_SAMECENTER | 13316.4 ± 220.2 | 13453.7 ± 297.7 | 13465.5 ± 590.8 | 10921.4 ± 491.1 | 11288.7 ± 604.6 | 11273.4 ± 638.8 | 0.99 ± 0.03 | 0.99 ± 0.05 | 1.22 ± 0.06 | 1.18 ± 0.07 | 1.18 ± 0.07 |
| VRR_J_P_SAMECENTER | 8170.1 ± 415.7 | 8276.4 ± 290.0 | 8101.8 ± 121.1 | 6290.5 ± 223.8 | 6248.1 ± 124.5 | 6205.0 ± 120.4 | 0.99 ± 0.06 | 1.01 ± 0.05 | 1.30 ± 0.08 | 1.31 ± 0.07 | 1.32 ± 0.07 |
| VRR_K_S_SAMECENTER | 4122.1 ± 369.4 | 3832.2 ± 269.5 | 2645.7 ± 107.4 | 2038.1 ± 137.8 | 2028.9 ± 171.3 | 1979.4 ± 136.0 | 1.08 ± 0.12 | 1.56 ± 0.15 | 2.02 ± 0.23 | 2.03 ± 0.25 | 2.08 ± 0.24 |
| VRR_P_J_SAMECENTER | 8079.4 ± 612.5 | 8387.2 ± 166.1 | 8214.1 ± 258.5 | 6378.4 ± 280.7 | 6482.1 ± 290.1 | 6460.1 ± 276.6 | 0.96 ± 0.08 | 0.98 ± 0.08 | 1.27 ± 0.11 | 1.25 ± 0.11 | 1.25 ± 0.11 |
| VRR_S_K_SAMECENTER | 3991.3 ± 263.4 | 3969.4 ± 247.2 | 2706.6 ± 145.6 | 2040.8 ± 123.6 | 2042.6 ± 146.9 | 2050.8 ± 78.0 | 1.01 ± 0.09 | 1.47 ± 0.13 | 1.96 ± 0.18 | 1.95 ± 0.19 | 1.95 ± 0.15 |

### Per kernel: double, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 2168.3 ± 105.2 | 2235.9 ± 165.7 | 2262.7 ± 145.6 | 2322.7 ± 142.0 | 2041.1 ± 131.0 | 2239.2 ± 95.7 | 0.97 ± 0.09 | 0.96 ± 0.08 | 0.93 ± 0.07 | 1.06 ± 0.09 | 0.97 ± 0.06 |
| HRR_D_P | 3501.5 ± 46.9 | 3551.1 ± 154.3 | 3507.1 ± 59.6 | 3490.6 ± 139.6 | 3231.6 ± 131.4 | 3094.7 ± 248.7 | 0.99 ± 0.04 | 1.00 ± 0.02 | 1.00 ± 0.04 | 1.08 ± 0.05 | 1.13 ± 0.09 |
| HRR_P_D | 3333.2 ± 163.2 | 3292.0 ± 132.0 | 3259.6 ± 149.1 | 3337.0 ± 291.6 | 3059.7 ± 104.5 | 2941.6 ± 177.0 | 1.01 ± 0.06 | 1.02 ± 0.07 | 1.00 ± 0.10 | 1.09 ± 0.07 | 1.13 ± 0.09 |
| HRR_D_D | 10785.0 ± 712.8 | 7450.8 ± 411.8 | 6685.6 ± 304.2 | 6018.9 ± 393.5 | 5513.3 ± 118.5 | 5498.8 ± 167.7 | 1.45 ± 0.12 | 1.61 ± 0.13 | 1.79 ± 0.17 | 1.96 ± 0.14 | 1.96 ± 0.14 |
| HRR_F_P | 8993.2 ± 1043.4 | 6415.4 ± 131.2 | 5302.3 ± 222.0 | 5268.5 ± 212.4 | 4547.2 ± 165.2 | 5107.8 ± 1149.1 | 1.40 ± 0.17 | 1.70 ± 0.21 | 1.71 ± 0.21 | 1.98 ± 0.24 | 1.76 ± 0.45 |
| HRR_P_F | 8476.0 ± 1026.7 | 6643.0 ± 463.4 | 5173.3 ± 194.6 | 5095.8 ± 357.4 | 4692.9 ± 164.7 | 4872.7 ± 125.8 | 1.28 ± 0.18 | 1.64 ± 0.21 | 1.66 ± 0.23 | 1.81 ± 0.23 | 1.74 ± 0.22 |
| HRR_D_F | 24844.9 ± 2792.0 | 19642.6 ± 674.6 | 14769.7 ± 1203.6 | 14351.4 ± 547.3 | 9691.4 ± 231.5 | 9601.6 ± 363.0 | 1.26 ± 0.15 | 1.68 ± 0.23 | 1.73 ± 0.21 | 2.56 ± 0.29 | 2.59 ± 0.31 |
| HRR_F_D | 26398.7 ± 2039.5 | 19962.0 ± 455.5 | 15111.2 ± 819.7 | 14285.2 ± 938.3 | 9239.1 ± 177.0 | 9180.4 ± 243.2 | 1.32 ± 0.11 | 1.75 ± 0.16 | 1.85 ± 0.19 | 2.86 ± 0.23 | 2.88 ± 0.23 |
| HRR_G_P | 18845.2 ± 1881.4 | 15802.4 ± 729.9 | 11687.7 ± 949.7 | 10027.7 ± 786.4 | 7849.7 ± 356.9 | 7669.5 ± 340.7 | 1.19 ± 0.13 | 1.61 ± 0.21 | 1.88 ± 0.24 | 2.40 ± 0.26 | 2.46 ± 0.27 |
| HRR_P_G | 16609.3 ± 2200.6 | 14720.5 ± 845.9 | 12013.2 ± 786.7 | 10471.2 ± 958.4 | 8115.7 ± 370.5 | 8085.2 ± 372.3 | 1.13 ± 0.16 | 1.38 ± 0.20 | 1.59 ± 0.26 | 2.05 ± 0.29 | 2.05 ± 0.29 |
| HRR_D_G | 41965.2 ± 850.2 | 32301.9 ± 684.2 | 30092.7 ± 1110.6 | 26127.6 ± 605.8 | 15673.5 ± 247.8 | 15700.1 ± 490.3 | 1.30 ± 0.04 | 1.39 ± 0.06 | 1.61 ± 0.05 | 2.68 ± 0.07 | 2.67 ± 0.10 |
| HRR_F_F | 44588.7 ± 1251.7 | 36200.7 ± 791.3 | 31373.6 ± 1610.4 | 29057.2 ± 2046.1 | 21424.2 ± 852.1 | 21364.4 ± 395.4 | 1.23 ± 0.04 | 1.42 ± 0.08 | 1.53 ± 0.12 | 2.08 ± 0.10 | 2.09 ± 0.07 |
| HRR_G_D | 37914.6 ± 2215.8 | 31124.8 ± 1966.8 | 28411.2 ± 552.8 | 25190.3 ± 554.4 | 15888.7 ± 410.0 | 15727.7 ± 596.9 | 1.22 ± 0.10 | 1.33 ± 0.08 | 1.51 ± 0.09 | 2.39 ± 0.15 | 2.41 ± 0.17 |
| HRR_H_P | 35457.4 ± 2740.6 | 32185.4 ± 1585.4 | 24742.3 ± 1273.4 | 21772.4 ± 1871.3 | 12609.2 ± 96.8 | 12660.8 ± 347.1 | 1.10 ± 0.10 | 1.43 ± 0.13 | 1.63 ± 0.19 | 2.81 ± 0.22 | 2.80 ± 0.23 |
| HRR_P_H | 36658.8 ± 1538.7 | 31255.4 ± 2816.5 | 24704.1 ± 1547.8 | 21965.4 ± 790.1 | 13182.8 ± 408.7 | 13501.9 ± 223.4 | 1.17 ± 0.12 | 1.48 ± 0.11 | 1.67 ± 0.09 | 2.78 ± 0.15 | 2.72 ± 0.12 |
| HRR_D_H | 63680.0 ± 6236.1 | 53261.8 ± 3037.1 | 43114.0 ± 447.3 | 40784.2 ± 1856.3 | 25432.3 ± 511.6 | 26061.0 ± 501.8 | 1.20 ± 0.14 | 1.48 ± 0.15 | 1.56 ± 0.17 | 2.50 ± 0.25 | 2.44 ± 0.24 |
| HRR_F_G | 72518.9 ± 4991.2 | 55036.1 ± 2415.3 | 45814.3 ± 1553.3 | 44231.3 ± 3310.5 | 28870.8 ± 686.3 | 27866.5 ± 1073.3 | 1.32 ± 0.11 | 1.58 ± 0.12 | 1.64 ± 0.17 | 2.51 ± 0.18 | 2.60 ± 0.21 |
| HRR_G_F | 71697.1 ± 6448.5 | 54884.0 ± 1104.7 | 47986.1 ± 900.3 | 50032.6 ± 871.1 | 34157.3 ± 2468.8 | 32771.4 ± 1889.9 | 1.31 ± 0.12 | 1.49 ± 0.14 | 1.43 ± 0.13 | 2.10 ± 0.24 | 2.19 ± 0.23 |
| HRR_H_D | 62144.6 ± 3439.3 | 56073.2 ± 2221.6 | 45861.9 ± 3204.9 | 39202.1 ± 1151.8 | 28277.7 ± 746.5 | 26921.3 ± 501.7 | 1.11 ± 0.08 | 1.36 ± 0.12 | 1.59 ± 0.10 | 2.20 ± 0.13 | 2.31 ± 0.13 |
| HRR_I_P | 46640.2 ± 2004.5 | 42724.1 ± 767.2 | 32460.5 ± 1451.0 | 31087.1 ± 2110.2 | 20633.2 ± 462.8 | 20558.9 ± 542.4 | 1.09 ± 0.05 | 1.44 ± 0.09 | 1.50 ± 0.12 | 2.26 ± 0.11 | 2.27 ± 0.11 |
| HRR_P_I | 46368.0 ± 4938.7 | 43831.5 ± 1448.9 | 34572.1 ± 645.2 | 31170.2 ± 443.5 | 20755.8 ± 726.9 | 20912.0 ± 504.6 | 1.06 ± 0.12 | 1.34 ± 0.15 | 1.49 ± 0.16 | 2.23 ± 0.25 | 2.22 ± 0.24 |
| HRR_D_I | 89466.6 ± 2565.2 | 77658.9 ± 5792.5 | 57085.4 ± 1985.6 | 55297.0 ± 2214.4 | 38534.3 ± 1487.0 | 38132.1 ± 519.8 | 1.15 ± 0.09 | 1.57 ± 0.07 | 1.62 ± 0.08 | 2.32 ± 0.11 | 2.35 ± 0.07 |
| HRR_F_H | 104773.0 ± 6351.7 | 83094.2 ± 3769.8 | 70541.1 ± 2463.1 | 65454.3 ± 2808.4 | 38034.2 ± 596.4 | 39282.4 ± 2386.0 | 1.26 ± 0.10 | 1.49 ± 0.10 | 1.60 ± 0.12 | 2.75 ± 0.17 | 2.67 ± 0.23 |
| HRR_G_G | 113329.8 ± 8446.2 | 91503.0 ± 2286.7 | 72454.9 ± 2872.1 | 71709.6 ± 3574.5 | 40928.0 ± 1000.8 | 41360.0 ± 1260.7 | 1.24 ± 0.10 | 1.56 ± 0.13 | 1.58 ± 0.14 | 2.77 ± 0.22 | 2.74 ± 0.22 |
| HRR_H_F | 108541.7 ± 8229.0 | 87611.1 ± 3095.2 | 69989.1 ± 3593.7 | 67860.3 ± 2943.2 | 38659.1 ± 1544.6 | 38686.0 ± 1530.9 | 1.24 ± 0.10 | 1.55 ± 0.14 | 1.60 ± 0.14 | 2.81 ± 0.24 | 2.81 ± 0.24 |
| HRR_I_D | 95372.5 ± 4886.2 | 78417.8 ± 3470.7 | 57139.0 ± 1662.2 | 55387.2 ± 1458.4 | 40825.7 ± 1630.7 | 40344.9 ± 1487.5 | 1.22 ± 0.08 | 1.67 ± 0.10 | 1.72 ± 0.10 | 2.34 ± 0.15 | 2.36 ± 0.15 |
| HRR_J_P | 73820.4 ± 4195.7 | 61950.8 ± 3434.7 | 50088.6 ± 880.2 | 42579.6 ± 622.6 | 34589.6 ± 1287.1 | 34053.5 ± 1216.9 | 1.19 ± 0.09 | 1.47 ± 0.09 | 1.73 ± 0.10 | 2.13 ± 0.14 | 2.17 ± 0.15 |
| HRR_P_J | 73261.9 ± 7393.1 | 63589.6 ± 2295.9 | 49575.2 ± 489.7 | 43469.0 ± 1605.9 | 33146.7 ± 505.2 | 34375.0 ± 2173.4 | 1.15 ± 0.12 | 1.48 ± 0.15 | 1.69 ± 0.18 | 2.21 ± 0.23 | 2.13 ± 0.25 |
| HRR_P_P_SAMECENTER | 1843.1 ± 77.4 | 1794.6 ± 74.4 | 1707.2 ± 32.3 | 1734.5 ± 63.0 | 2103.7 ± 11.7 | 2141.3 ± 23.1 | 1.03 ± 0.06 | 1.08 ± 0.05 | 1.06 ± 0.06 | 0.88 ± 0.04 | 0.86 ± 0.04 |
| HRR_D_P_SAMECENTER | 2853.6 ± 116.7 | 2813.8 ± 63.5 | 2799.5 ± 87.7 | 2816.8 ± 114.1 | 2601.7 ± 115.0 | 2481.3 ± 129.7 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.01 ± 0.06 | 1.10 ± 0.07 | 1.15 ± 0.08 |
| HRR_P_D_SAMECENTER | 2850.9 ± 139.4 | 2849.3 ± 95.7 | 2820.8 ± 65.0 | 2804.2 ± 51.4 | 2571.5 ± 60.9 | 2479.0 ± 79.0 | 1.00 ± 0.06 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.11 ± 0.06 | 1.15 ± 0.07 |
| HRR_D_D_SAMECENTER | 3977.8 ± 75.7 | 3926.5 ± 83.6 | 3721.4 ± 66.3 | 3754.4 ± 31.4 | 3626.6 ± 49.6 | 3253.4 ± 69.0 | 1.01 ± 0.03 | 1.07 ± 0.03 | 1.06 ± 0.02 | 1.10 ± 0.03 | 1.22 ± 0.03 |
| HRR_F_P_SAMECENTER | 3856.9 ± 85.0 | 3675.5 ± 76.9 | 3735.9 ± 71.8 | 3756.1 ± 57.8 | 3552.2 ± 72.9 | 3348.6 ± 160.1 | 1.05 ± 0.03 | 1.03 ± 0.03 | 1.03 ± 0.03 | 1.09 ± 0.03 | 1.15 ± 0.06 |
| HRR_P_F_SAMECENTER | 3887.3 ± 109.6 | 3719.6 ± 25.9 | 3744.5 ± 61.5 | 3762.8 ± 41.8 | 3546.0 ± 57.7 | 3321.5 ± 194.5 | 1.05 ± 0.03 | 1.04 ± 0.03 | 1.03 ± 0.03 | 1.10 ± 0.04 | 1.17 ± 0.08 |
| HRR_D_F_SAMECENTER | 5639.8 ± 81.2 | 5638.7 ± 164.8 | 5605.2 ± 232.5 | 5658.2 ± 262.2 | 5019.2 ± 82.9 | 5150.4 ± 113.9 | 1.00 ± 0.03 | 1.01 ± 0.04 | 1.00 ± 0.05 | 1.12 ± 0.02 | 1.10 ± 0.03 |
| HRR_F_D_SAMECENTER | 5639.9 ± 137.7 | 5617.4 ± 99.6 | 5499.2 ± 177.6 | 5487.1 ± 184.2 | 4804.9 ± 106.5 | 4921.5 ± 124.0 | 1.00 ± 0.03 | 1.03 ± 0.04 | 1.03 ± 0.04 | 1.17 ± 0.04 | 1.15 ± 0.04 |
| HRR_G_P_SAMECENTER | 5283.2 ± 295.1 | 5149.2 ± 112.3 | 5049.3 ± 102.2 | 5056.4 ± 126.3 | 4443.5 ± 72.1 | 4658.6 ± 170.0 | 1.03 ± 0.06 | 1.05 ± 0.06 | 1.04 ± 0.06 | 1.19 ± 0.07 | 1.13 ± 0.08 |
| HRR_P_G_SAMECENTER | 5303.0 ± 275.3 | 5220.5 ± 204.2 | 5094.2 ± 148.5 | 5078.4 ± 203.0 | 4375.6 ± 87.3 | 4548.1 ± 161.1 | 1.02 ± 0.07 | 1.04 ± 0.06 | 1.04 ± 0.07 | 1.21 ± 0.07 | 1.17 ± 0.07 |
| HRR_D_G_SAMECENTER | 10163.9 ± 389.8 | 10230.3 ± 604.2 | 9469.6 ± 596.5 | 8071.4 ± 570.8 | 7776.5 ± 196.3 | 7814.4 ± 160.2 | 0.99 ± 0.07 | 1.07 ± 0.08 | 1.26 ± 0.10 | 1.31 ± 0.06 | 1.30 ± 0.06 |
| HRR_F_F_SAMECENTER | 10611.3 ± 249.0 | 9518.5 ± 70.2 | 10026.0 ± 346.5 | 8791.0 ± 377.7 | 8109.9 ± 356.7 | 8216.1 ± 352.7 | 1.11 ± 0.03 | 1.06 ± 0.04 | 1.21 ± 0.06 | 1.31 ± 0.07 | 1.29 ± 0.06 |
| HRR_G_D_SAMECENTER | 9371.3 ± 268.1 | 9285.8 ± 235.1 | 9064.0 ± 371.1 | 8681.5 ± 111.1 | 7487.2 ± 242.3 | 7473.5 ± 130.8 | 1.01 ± 0.04 | 1.03 ± 0.05 | 1.08 ± 0.03 | 1.25 ± 0.05 | 1.25 ± 0.04 |
| HRR_H_P_SAMECENTER | 9025.1 ± 322.4 | 8410.4 ± 741.2 | 8312.2 ± 300.8 | 7390.8 ± 430.9 | 6699.7 ± 205.4 | 6717.7 ± 273.8 | 1.07 ± 0.10 | 1.09 ± 0.06 | 1.22 ± 0.08 | 1.35 ± 0.06 | 1.34 ± 0.07 |
| HRR_P_H_SAMECENTER | 8542.7 ± 356.0 | 9420.3 ± 260.6 | 9038.4 ± 366.0 | 7237.5 ± 197.0 | 6759.6 ± 105.8 | 6587.0 ± 203.4 | 0.91 ± 0.05 | 0.95 ± 0.05 | 1.18 ± 0.06 | 1.26 ± 0.06 | 1.30 ± 0.07 |
| HRR_D_H_SAMECENTER | 17653.3 ± 1339.4 | 17838.8 ± 587.1 | 17594.3 ± 414.1 | 14371.9 ± 287.8 | 11968.0 ± 48.9 | 11824.2 ± 164.2 | 0.99 ± 0.08 | 1.00 ± 0.08 | 1.23 ± 0.10 | 1.48 ± 0.11 | 1.49 ± 0.12 |
| HRR_F_G_SAMECENTER | 19577.3 ± 969.7 | 18306.1 ± 484.1 | 18366.0 ± 755.9 | 16613.3 ± 488.1 | 13163.5 ± 359.9 | 13137.3 ± 304.2 | 1.07 ± 0.06 | 1.07 ± 0.07 | 1.18 ± 0.07 | 1.49 ± 0.08 | 1.49 ± 0.08 |
| HRR_G_F_SAMECENTER | 19391.6 ± 827.5 | 19737.9 ± 379.9 | 18637.5 ± 859.7 | 15349.0 ± 866.4 | 13090.2 ± 220.0 | 13208.3 ± 355.8 | 0.98 ± 0.05 | 1.04 ± 0.07 | 1.26 ± 0.09 | 1.48 ± 0.07 | 1.47 ± 0.07 |
| HRR_H_D_SAMECENTER | 19808.1 ± 282.4 | 17357.7 ± 357.3 | 18390.0 ± 361.4 | 15060.0 ± 683.5 | 12029.0 ± 212.2 | 11860.1 ± 146.1 | 1.14 ± 0.03 | 1.08 ± 0.03 | 1.32 ± 0.06 | 1.65 ± 0.04 | 1.67 ± 0.03 |
| HRR_I_P_SAMECENTER | 15660.4 ± 1125.4 | 16288.3 ± 982.2 | 16521.2 ± 753.4 | 13521.0 ± 646.7 | 10403.8 ± 122.2 | 10399.5 ± 292.2 | 0.96 ± 0.09 | 0.95 ± 0.08 | 1.16 ± 0.10 | 1.51 ± 0.11 | 1.51 ± 0.12 |
| HRR_P_I_SAMECENTER | 16404.2 ± 1082.4 | 15252.9 ± 271.7 | 14862.9 ± 777.6 | 14011.5 ± 246.7 | 10434.8 ± 137.1 | 10325.1 ± 286.4 | 1.08 ± 0.07 | 1.10 ± 0.09 | 1.17 ± 0.08 | 1.57 ± 0.11 | 1.59 ± 0.11 |
| HRR_D_I_SAMECENTER | 35133.3 ± 1597.6 | 31789.5 ± 1974.6 | 25534.2 ± 956.5 | 23061.0 ± 1506.5 | 18854.0 ± 792.9 | 18711.8 ± 805.6 | 1.11 ± 0.09 | 1.38 ± 0.08 | 1.52 ± 0.12 | 1.86 ± 0.12 | 1.88 ± 0.12 |
| HRR_F_H_SAMECENTER | 36423.3 ± 2766.9 | 35343.4 ± 1424.2 | 28789.8 ± 952.3 | 24780.8 ± 698.5 | 20473.4 ± 778.9 | 20705.9 ± 182.5 | 1.03 ± 0.09 | 1.27 ± 0.10 | 1.47 ± 0.12 | 1.78 ± 0.15 | 1.76 ± 0.13 |
| HRR_G_G_SAMECENTER | 38999.9 ± 1375.6 | 38167.5 ± 436.1 | 30783.5 ± 410.8 | 26685.4 ± 1555.5 | 20998.8 ± 470.0 | 21333.1 ± 432.9 | 1.02 ± 0.04 | 1.27 ± 0.05 | 1.46 ± 0.10 | 1.86 ± 0.08 | 1.83 ± 0.07 |
| HRR_H_F_SAMECENTER | 37114.9 ± 825.8 | 34886.8 ± 2190.8 | 27521.7 ± 1555.6 | 25370.0 ± 939.8 | 20818.3 ± 488.7 | 20639.1 ± 754.0 | 1.06 ± 0.07 | 1.35 ± 0.08 | 1.46 ± 0.06 | 1.78 ± 0.06 | 1.80 ± 0.08 |
| HRR_I_D_SAMECENTER | 32204.8 ± 2657.6 | 32863.5 ± 1132.8 | 26925.1 ± 961.3 | 22373.9 ± 1251.8 | 18614.1 ± 507.7 | 18228.6 ± 735.0 | 0.98 ± 0.09 | 1.20 ± 0.11 | 1.44 ± 0.14 | 1.73 ± 0.15 | 1.77 ± 0.16 |
| HRR_J_P_SAMECENTER | 31136.5 ± 1505.1 | 28463.2 ± 1806.3 | 21105.6 ± 895.3 | 20815.0 ± 2242.1 | 16174.3 ± 181.0 | 16371.3 ± 505.5 | 1.09 ± 0.09 | 1.48 ± 0.09 | 1.50 ± 0.18 | 1.93 ± 0.10 | 1.90 ± 0.11 |
| HRR_P_J_SAMECENTER | 33161.7 ± 1152.6 | 29545.1 ± 893.2 | 21120.5 ± 1592.3 | 21514.0 ± 755.3 | 16477.9 ± 366.8 | 16021.9 ± 166.9 | 1.12 ± 0.05 | 1.57 ± 0.13 | 1.54 ± 0.08 | 2.01 ± 0.08 | 2.07 ± 0.08 |
| VRR_P_S | 1011.0 ± 63.9 | 1089.5 ± 48.6 | 1074.8 ± 45.0 | 1070.4 ± 39.6 | 978.3 ± 8.0 | 1044.2 ± 11.0 | 0.93 ± 0.07 | 0.94 ± 0.07 | 0.94 ± 0.07 | 1.03 ± 0.07 | 0.97 ± 0.06 |
| VRR_S_P | 998.0 ± 18.1 | 1078.7 ± 55.9 | 1086.5 ± 60.0 | 1064.4 ± 22.5 | 994.8 ± 36.4 | 1053.2 ± 12.1 | 0.93 ± 0.05 | 0.92 ± 0.05 | 0.94 ± 0.03 | 1.00 ± 0.04 | 0.95 ± 0.02 |
| VRR_D_S | 1600.5 ± 195.4 | 1478.1 ± 114.0 | 1378.7 ± 22.8 | 1490.7 ± 263.5 | 1542.4 ± 221.0 | 1484.7 ± 233.7 | 1.08 ± 0.16 | 1.16 ± 0.14 | 1.07 ± 0.23 | 1.04 ± 0.20 | 1.08 ± 0.21 |
| VRR_P_P | 2267.0 ± 170.3 | 1956.5 ± 350.4 | 1984.3 ± 355.7 | 2038.1 ± 234.6 | 1894.1 ± 252.5 | 1940.0 ± 169.4 | 1.16 ± 0.23 | 1.14 ± 0.22 | 1.11 ± 0.15 | 1.20 ± 0.18 | 1.17 ± 0.13 |
| VRR_S_D | 1587.1 ± 115.0 | 1830.6 ± 280.4 | 1613.3 ± 224.4 | 1489.1 ± 99.3 | 1488.9 ± 85.1 | 1427.8 ± 115.7 | 0.87 ± 0.15 | 0.98 ± 0.15 | 1.07 ± 0.10 | 1.07 ± 0.10 | 1.11 ± 0.12 |
| VRR_D_P | 4873.4 ± 938.7 | 3453.2 ± 436.4 | 3558.5 ± 474.1 | 3518.2 ± 445.5 | 3718.5 ± 106.5 | 3965.6 ± 181.9 | 1.41 ± 0.33 | 1.37 ± 0.32 | 1.39 ± 0.32 | 1.31 ± 0.26 | 1.23 ± 0.24 |
| VRR_F_S | 2761.8 ± 313.2 | 2483.1 ± 341.9 | 2365.4 ± 382.8 | 2336.3 ± 327.3 | 2343.5 ± 198.1 | 2197.9 ± 211.5 | 1.11 ± 0.20 | 1.17 ± 0.23 | 1.18 ± 0.21 | 1.18 ± 0.17 | 1.26 ± 0.19 |
| VRR_P_D | 4741.1 ± 161.8 | 3552.9 ± 299.5 | 3744.4 ± 234.7 | 3763.2 ± 241.4 | 3655.8 ± 113.9 | 4003.1 ± 148.9 | 1.33 ± 0.12 | 1.27 ± 0.09 | 1.26 ± 0.09 | 1.30 ± 0.06 | 1.18 ± 0.06 |
| VRR_S_F | 2920.8 ± 254.9 | 2633.0 ± 449.3 | 2285.6 ± 278.5 | 2309.6 ± 261.8 | 2288.3 ± 181.6 | 2326.2 ± 243.5 | 1.11 ± 0.21 | 1.28 ± 0.19 | 1.26 ± 0.18 | 1.28 ± 0.15 | 1.26 ± 0.17 |
| VRR_D_D | 16423.6 ± 1955.0 | 11770.4 ± 833.6 | 9970.9 ± 1065.7 | 8116.7 ± 452.9 | 7437.8 ± 253.2 | 7354.2 ± 239.3 | 1.40 ± 0.19 | 1.65 ± 0.26 | 2.02 ± 0.27 | 2.21 ± 0.27 | 2.23 ± 0.28 |
| VRR_F_P | 14294.8 ± 737.0 | 7872.7 ± 1043.7 | 7237.3 ± 767.6 | 5107.3 ± 331.9 | 5173.4 ± 69.2 | 5228.3 ± 33.6 | 1.82 ± 0.26 | 1.98 ± 0.23 | 2.80 ± 0.23 | 2.76 ± 0.15 | 2.73 ± 0.14 |
| VRR_G_S | 4976.5 ± 763.1 | 4433.9 ± 285.5 | 3219.4 ± 232.8 | 3123.3 ± 220.6 | 3050.1 ± 97.6 | 3218.3 ± 254.3 | 1.12 ± 0.19 | 1.55 ± 0.26 | 1.59 ± 0.27 | 1.63 ± 0.26 | 1.55 ± 0.27 |
| VRR_P_F | 11545.5 ± 2008.0 | 7202.4 ± 822.3 | 6509.0 ± 449.5 | 5899.8 ± 83.1 | 6420.9 ± 209.1 | 6442.7 ± 161.3 | 1.60 ± 0.33 | 1.77 ± 0.33 | 1.96 ± 0.34 | 1.80 ± 0.32 | 1.79 ± 0.31 |
| VRR_S_G | 5527.0 ± 287.9 | 4225.9 ± 226.2 | 3188.6 ± 116.9 | 3226.6 ± 190.2 | 3015.4 ± 62.3 | 3281.0 ± 179.1 | 1.31 ± 0.10 | 1.73 ± 0.11 | 1.71 ± 0.13 | 1.83 ± 0.10 | 1.68 ± 0.13 |
| VRR_D_F | 38250.1 ± 1598.9 | 28432.7 ± 1142.4 | 29171.0 ± 1182.5 | 23789.6 ± 1353.8 | 15408.8 ± 591.3 | 15360.6 ± 552.6 | 1.35 ± 0.08 | 1.31 ± 0.08 | 1.61 ± 0.11 | 2.48 ± 0.14 | 2.49 ± 0.14 |
| VRR_F_D | 41019.2 ± 4415.4 | 28960.3 ± 996.4 | 23655.2 ± 2767.0 | 20214.0 ± 1232.1 | 12078.1 ± 385.3 | 12132.4 ± 351.2 | 1.42 ± 0.16 | 1.73 ± 0.28 | 2.03 ± 0.25 | 3.40 ± 0.38 | 3.38 ± 0.38 |
| VRR_G_P | 31562.9 ± 1298.3 | 16886.7 ± 1528.9 | 18087.5 ± 1512.5 | 11636.2 ± 1452.9 | 9103.2 ± 217.6 | 9100.1 ± 339.9 | 1.87 ± 0.19 | 1.75 ± 0.16 | 2.71 ± 0.36 | 3.47 ± 0.16 | 3.47 ± 0.19 |
| VRR_H_S | 9526.0 ± 1524.9 | 8212.4 ± 966.6 | 6003.5 ± 121.4 | 6311.4 ± 642.9 | 6355.8 ± 46.7 | 6580.5 ± 159.6 | 1.16 ± 0.23 | 1.59 ± 0.26 | 1.51 ± 0.29 | 1.50 ± 0.24 | 1.45 ± 0.23 |
| VRR_P_G | 25525.8 ± 1702.4 | 18688.2 ± 1646.8 | 18252.4 ± 656.8 | 14427.2 ± 748.5 | 9355.9 ± 353.5 | 9324.1 ± 258.2 | 1.37 ± 0.15 | 1.40 ± 0.11 | 1.77 ± 0.15 | 2.73 ± 0.21 | 2.74 ± 0.20 |
| VRR_S_H | 9639.2 ± 990.6 | 8222.3 ± 418.4 | 6061.7 ± 514.4 | 5714.1 ± 136.2 | 6448.9 ± 87.3 | 6531.2 ± 142.8 | 1.17 ± 0.13 | 1.59 ± 0.21 | 1.69 ± 0.18 | 1.49 ± 0.15 | 1.48 ± 0.16 |
| VRR_D_G | 75220.5 ± 2738.2 | 54726.0 ± 1617.8 | 47765.7 ± 2863.7 | 46126.7 ± 2229.5 | 37650.4 ± 2147.9 | 34157.6 ± 1315.6 | 1.37 ± 0.06 | 1.57 ± 0.11 | 1.63 ± 0.10 | 2.00 ± 0.14 | 2.20 ± 0.12 |
| VRR_F_F | 86875.4 ± 2637.4 | 68788.8 ± 1935.1 | 49029.7 ± 780.4 | 43432.2 ± 1603.1 | 30862.2 ± 2209.5 | 30161.0 ± 1639.5 | 1.26 ± 0.05 | 1.77 ± 0.06 | 2.00 ± 0.10 | 2.81 ± 0.22 | 2.88 ± 0.18 |
| VRR_G_D | 80363.7 ± 5325.4 | 50740.1 ± 1426.2 | 39161.4 ± 1055.4 | 35976.9 ± 1640.7 | 24154.9 ± 600.2 | 24351.9 ± 981.9 | 1.58 ± 0.11 | 2.05 ± 0.15 | 2.23 ± 0.18 | 3.33 ± 0.24 | 3.30 ± 0.26 |
| VRR_H_P | 51401.3 ± 4204.9 | 30849.1 ± 1164.8 | 29198.0 ± 1987.3 | 20920.5 ± 848.9 | 14084.3 ± 401.3 | 14597.0 ± 966.8 | 1.67 ± 0.15 | 1.76 ± 0.19 | 2.46 ± 0.22 | 3.65 ± 0.32 | 3.52 ± 0.37 |
| VRR_I_S | 16182.1 ± 1187.6 | 14568.7 ± 994.2 | 9302.5 ± 632.0 | 9080.9 ± 290.8 | 9396.8 ± 67.9 | 9486.7 ± 85.0 | 1.11 ± 0.11 | 1.74 ± 0.17 | 1.78 ± 0.14 | 1.72 ± 0.13 | 1.71 ± 0.13 |
| VRR_P_H | 40450.6 ± 4217.1 | 29690.4 ± 1266.7 | 28179.5 ± 990.7 | 24607.8 ± 1643.1 | 17330.9 ± 137.5 | 17565.7 ± 729.7 | 1.36 ± 0.15 | 1.44 ± 0.16 | 1.64 ± 0.20 | 2.33 ± 0.24 | 2.30 ± 0.26 |
| VRR_S_I | 16278.6 ± 999.1 | 15074.0 ± 1366.3 | 9546.0 ± 548.7 | 9036.0 ± 323.7 | 9516.3 ± 172.8 | 9458.6 ± 118.1 | 1.08 ± 0.12 | 1.71 ± 0.14 | 1.80 ± 0.13 | 1.71 ± 0.11 | 1.72 ± 0.11 |
| VRR_D_H | 171992.9 ± 104594.9 | 82079.0 ± 3965.3 | 83485.1 ± 4256.7 | 68367.6 ± 3487.9 | 55443.6 ± 1097.2 | 57144.8 ± 1954.7 | 2.10 ± 1.28 | 2.06 ± 1.26 | 2.52 ± 1.54 | 3.10 ± 1.89 | 3.01 ± 1.83 |
| VRR_F_G | 168373.9 ± 840.8 | 136404.2 ± 6025.8 | 85511.6 ± 3004.0 | 70479.1 ± 3323.6 | 51224.2 ± 1874.6 | 50683.6 ± 1544.9 | 1.23 ± 0.05 | 1.97 ± 0.07 | 2.39 ± 0.11 | 3.29 ± 0.12 | 3.32 ± 0.10 |
| VRR_G_F | 187077.6 ± 2820.7 | 112554.3 ± 5051.3 | 79536.4 ± 786.2 | 64339.2 ± 4817.2 | 42957.8 ± 2440.3 | 42557.7 ± 1469.7 | 1.66 ± 0.08 | 2.35 ± 0.04 | 2.91 ± 0.22 | 4.35 ± 0.26 | 4.40 ± 0.17 |
| VRR_H_D | 170070.8 ± 3345.0 | 78849.3 ± 3219.3 | 53406.6 ± 2833.9 | 51029.9 ± 1048.2 | 39222.0 ± 1328.1 | 36842.3 ± 1310.8 | 2.16 ± 0.10 | 3.18 ± 0.18 | 3.33 ± 0.09 | 4.34 ± 0.17 | 4.62 ± 0.19 |
| VRR_I_P | 108092.9 ± 935.6 | 47026.6 ± 1831.9 | 44896.2 ± 1043.1 | 31538.7 ± 1463.5 | 28307.5 ± 2140.4 | 28350.4 ± 1750.9 | 2.30 ± 0.09 | 2.41 ± 0.06 | 3.43 ± 0.16 | 3.82 ± 0.29 | 3.81 ± 0.24 |
| VRR_J_S | 26416.8 ± 964.0 | 26156.4 ± 1324.3 | 20155.3 ± 991.7 | 15986.9 ± 455.4 | 15247.4 ± 570.6 | 15508.1 ± 491.8 | 1.01 ± 0.06 | 1.31 ± 0.08 | 1.65 ± 0.08 | 1.73 ± 0.09 | 1.70 ± 0.08 |
| VRR_P_I | 67939.4 ± 4021.8 | 48684.0 ± 2517.3 | 48335.6 ± 1535.0 | 36650.1 ± 1246.8 | 29484.5 ± 699.4 | 31463.8 ± 2141.6 | 1.40 ± 0.11 | 1.41 ± 0.09 | 1.85 ± 0.13 | 2.30 ± 0.15 | 2.16 ± 0.19 |
| VRR_S_J | 26453.0 ± 663.9 | 29621.8 ± 1526.8 | 20510.5 ± 1910.7 | 14930.2 ± 478.3 | 15063.3 ± 243.9 | 15415.9 ± 755.3 | 0.89 ± 0.05 | 1.29 ± 0.12 | 1.77 ± 0.07 | 1.76 ± 0.05 | 1.72 ± 0.09 |
| VRR_D_I | 201057.2 ± 4979.3 | 126002.6 ± 4180.5 | 124416.1 ± 5669.5 | 96168.2 ± 2262.8 | 76355.6 ± 5025.4 | 77377.0 ± 4946.9 | 1.60 ± 0.07 | 1.62 ± 0.08 | 2.09 ± 0.07 | 2.63 ± 0.19 | 2.60 ± 0.18 |
| VRR_F_H | 284492.0 ± 4985.4 | 208300.4 ± 1345.6 | 125199.8 ± 1471.2 | 112304.5 ± 10368.7 | 95550.7 ± 4749.4 | 100021.0 ± 6669.1 | 1.37 ± 0.03 | 2.27 ± 0.05 | 2.53 ± 0.24 | 2.98 ± 0.16 | 2.84 ± 0.20 |
| VRR_G_G | 338228.2 ± 1271.2 | 243556.1 ± 2639.2 | 122583.1 ± 2978.1 | 94669.8 ± 4271.5 | 80849.8 ± 3788.6 | 83915.2 ± 2943.9 | 1.39 ± 0.02 | 2.76 ± 0.07 | 3.57 ± 0.16 | 4.18 ± 0.20 | 4.03 ± 0.14 |
| VRR_H_F | 417236.6 ± 138109.2 | 190246.0 ± 1318.2 | 110429.2 ± 2493.5 | 82346.2 ± 3901.0 | 66220.2 ± 2419.2 | 70594.8 ± 3028.5 | 2.19 ± 0.73 | 3.78 ± 1.25 | 5.07 ± 1.69 | 6.30 ± 2.10 | 5.91 ± 1.97 |
| VRR_I_D | 298660.9 ± 2874.7 | 118548.0 ± 4044.6 | 78558.3 ± 2229.5 | 60923.6 ± 1227.1 | 48032.0 ± 2780.0 | 57815.6 ± 20994.1 | 2.52 ± 0.09 | 3.80 ± 0.11 | 4.90 ± 0.11 | 6.22 ± 0.36 | 5.17 ± 1.88 |
| VRR_J_P | 167804.7 ± 1533.2 | 68571.0 ± 1292.0 | 60737.6 ± 879.6 | 44095.0 ± 2557.1 | 36887.5 ± 1693.4 | 37261.7 ± 1568.0 | 2.45 ± 0.05 | 2.76 ± 0.05 | 3.81 ± 0.22 | 4.55 ± 0.21 | 4.50 ± 0.19 |
| VRR_K_S | 46146.1 ± 2277.8 | 42225.1 ± 1929.0 | 31483.8 ± 1130.3 | 23869.3 ± 803.3 | 22026.7 ± 624.6 | 22413.9 ± 970.1 | 1.09 ± 0.07 | 1.47 ± 0.09 | 1.93 ± 0.12 | 2.10 ± 0.12 | 2.06 ± 0.14 |
| VRR_P_J | 110990.3 ± 770.5 | 70313.9 ± 2304.4 | 63309.9 ± 2094.6 | 50569.9 ± 1530.0 | 45128.5 ± 1217.9 | 45964.5 ± 456.1 | 1.58 ± 0.05 | 1.75 ± 0.06 | 2.19 ± 0.07 | 2.46 ± 0.07 | 2.41 ± 0.03 |
| VRR_S_K | 42181.3 ± 4400.7 | 43746.5 ± 1382.0 | 32058.4 ± 479.8 | 26038.2 ± 2105.1 | 21734.9 ± 523.1 | 21564.8 ± 1165.4 | 0.96 ± 0.11 | 1.32 ± 0.14 | 1.62 ± 0.21 | 1.94 ± 0.21 | 1.96 ± 0.23 |
| VRR_P_S_SAMECENTER | 1003.9 ± 101.5 | 1032.7 ± 62.3 | 962.7 ± 86.0 | 976.5 ± 83.0 | 962.3 ± 91.9 | 949.5 ± 96.2 | 0.97 ± 0.11 | 1.04 ± 0.14 | 1.03 ± 0.14 | 1.04 ± 0.15 | 1.06 ± 0.15 |
| VRR_S_P_SAMECENTER | 1018.6 ± 94.2 | 997.2 ± 107.9 | 945.6 ± 104.9 | 926.0 ± 93.9 | 940.9 ± 89.6 | 924.5 ± 98.2 | 1.02 ± 0.15 | 1.08 ± 0.16 | 1.10 ± 0.15 | 1.08 ± 0.14 | 1.10 ± 0.16 |
| VRR_D_S_SAMECENTER | 1765.1 ± 150.3 | 1834.9 ± 117.4 | 1778.5 ± 92.3 | 1777.0 ± 106.4 | 1757.5 ± 111.5 | 1754.6 ± 113.1 | 0.96 ± 0.10 | 0.99 ± 0.10 | 0.99 ± 0.10 | 1.00 ± 0.11 | 1.01 ± 0.11 |
| VRR_P_P_SAMECENTER | 2238.8 ± 134.2 | 2028.4 ± 101.7 | 2074.3 ± 109.0 | 2134.7 ± 122.7 | 2364.1 ± 126.4 | 2069.1 ± 124.7 | 1.10 ± 0.09 | 1.08 ± 0.09 | 1.05 ± 0.09 | 0.95 ± 0.08 | 1.08 ± 0.09 |
| VRR_S_D_SAMECENTER | 1650.8 ± 45.9 | 1689.7 ± 22.6 | 1680.3 ± 34.4 | 1682.1 ± 74.0 | 1664.7 ± 51.8 | 1668.5 ± 31.9 | 0.98 ± 0.03 | 0.98 ± 0.03 | 0.98 ± 0.05 | 0.99 ± 0.04 | 0.99 ± 0.03 |
| VRR_D_P_SAMECENTER | 3629.2 ± 267.0 | 3570.4 ± 368.1 | 3693.1 ± 251.8 | 3677.5 ± 280.9 | 3542.1 ± 62.3 | 3216.8 ± 93.0 | 1.02 ± 0.13 | 0.98 ± 0.10 | 0.99 ± 0.10 | 1.02 ± 0.08 | 1.13 ± 0.09 |
| VRR_F_S_SAMECENTER | 2713.4 ± 130.8 | 2688.8 ± 34.0 | 2679.6 ± 50.0 | 2658.2 ± 54.0 | 2575.8 ± 80.5 | 2650.9 ± 39.3 | 1.01 ± 0.05 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.05 ± 0.06 | 1.02 ± 0.05 |
| VRR_P_D_SAMECENTER | 3527.8 ± 186.8 | 3430.1 ± 206.8 | 3586.0 ± 167.9 | 3586.1 ± 136.9 | 3603.9 ± 186.0 | 3243.8 ± 114.1 | 1.03 ± 0.08 | 0.98 ± 0.07 | 0.98 ± 0.06 | 0.98 ± 0.07 | 1.09 ± 0.07 |
| VRR_S_F_SAMECENTER | 2753.1 ± 97.9 | 2692.6 ± 99.0 | 2708.6 ± 85.5 | 2653.8 ± 60.8 | 2630.4 ± 47.0 | 2664.4 ± 59.1 | 1.02 ± 0.05 | 1.02 ± 0.05 | 1.04 ± 0.04 | 1.05 ± 0.04 | 1.03 ± 0.04 |
| VRR_D_D_SAMECENTER | 5925.8 ± 210.9 | 5105.1 ± 179.1 | 5840.8 ± 290.6 | 5944.8 ± 223.1 | 5007.9 ± 296.8 | 5533.0 ± 329.9 | 1.16 ± 0.06 | 1.01 ± 0.06 | 1.00 ± 0.05 | 1.18 ± 0.08 | 1.07 ± 0.07 |
| VRR_F_P_SAMECENTER | 5377.0 ± 357.2 | 5199.8 ± 285.7 | 5155.7 ± 368.8 | 5144.6 ± 261.5 | 4245.1 ± 94.7 | 4726.5 ± 218.7 | 1.03 ± 0.09 | 1.04 ± 0.10 | 1.05 ± 0.09 | 1.27 ± 0.09 | 1.14 ± 0.09 |
| VRR_G_S_SAMECENTER | 3434.2 ± 113.5 | 3676.6 ± 153.1 | 3450.7 ± 89.3 | 3431.1 ± 98.5 | 3166.5 ± 141.3 | 3409.8 ± 105.2 | 0.93 ± 0.05 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.08 ± 0.06 | 1.01 ± 0.05 |
| VRR_P_F_SAMECENTER | 5126.0 ± 407.4 | 5069.2 ± 409.9 | 5126.3 ± 406.6 | 5166.9 ± 436.1 | 4843.7 ± 214.1 | 4567.6 ± 311.5 | 1.01 ± 0.11 | 1.00 ± 0.11 | 0.99 ± 0.12 | 1.06 ± 0.10 | 1.12 ± 0.12 |
| VRR_S_G_SAMECENTER | 3461.3 ± 99.2 | 3731.0 ± 189.0 | 3495.9 ± 112.8 | 3496.7 ± 102.0 | 3293.4 ± 218.1 | 3449.3 ± 154.3 | 0.93 ± 0.05 | 0.99 ± 0.04 | 0.99 ± 0.04 | 1.05 ± 0.08 | 1.00 ± 0.05 |
| VRR_D_F_SAMECENTER | 16769.6 ± 1569.5 | 16032.6 ± 799.5 | 18108.3 ± 358.7 | 13715.7 ± 715.7 | 7864.3 ± 936.4 | 7523.5 ± 339.7 | 1.05 ± 0.11 | 0.93 ± 0.09 | 1.22 ± 0.13 | 2.13 ± 0.32 | 2.23 ± 0.23 |
| VRR_F_D_SAMECENTER | 16602.7 ± 710.5 | 16212.1 ± 1020.7 | 16019.8 ± 348.1 | 16208.6 ± 911.9 | 7351.0 ± 285.9 | 7277.2 ± 203.4 | 1.02 ± 0.08 | 1.04 ± 0.05 | 1.02 ± 0.07 | 2.26 ± 0.13 | 2.28 ± 0.12 |
| VRR_G_P_SAMECENTER | 8535.9 ± 803.0 | 9895.5 ± 675.2 | 10317.0 ± 398.1 | 9450.3 ± 1085.7 | 5141.7 ± 153.4 | 5100.5 ± 74.5 | 0.86 ± 0.10 | 0.83 ± 0.08 | 0.90 ± 0.13 | 1.66 ± 0.16 | 1.67 ± 0.16 |
| VRR_H_S_SAMECENTER | 4376.1 ± 120.2 | 4374.5 ± 186.0 | 4414.1 ± 267.8 | 4412.2 ± 151.6 | 4375.8 ± 35.1 | 4570.8 ± 64.0 | 1.00 ± 0.05 | 0.99 ± 0.07 | 0.99 ± 0.04 | 1.00 ± 0.03 | 0.96 ± 0.03 |
| VRR_P_G_SAMECENTER | 9081.0 ± 567.1 | 10578.2 ± 415.0 | 9556.5 ± 765.8 | 8310.3 ± 520.0 | 5365.4 ± 133.4 | 5248.9 ± 159.2 | 0.86 ± 0.06 | 0.95 ± 0.10 | 1.09 ± 0.10 | 1.69 ± 0.11 | 1.73 ± 0.12 |
| VRR_S_H_SAMECENTER | 4489.7 ± 248.8 | 4496.2 ± 233.2 | 4383.9 ± 273.3 | 4391.6 ± 310.4 | 4361.3 ± 56.7 | 4574.1 ± 44.2 | 1.00 ± 0.08 | 1.02 ± 0.09 | 1.02 ± 0.09 | 1.03 ± 0.06 | 0.98 ± 0.06 |
| VRR_D_G_SAMECENTER | 31251.7 ± 3353.3 | 32533.8 ± 915.8 | 33325.3 ± 1255.9 | 31950.3 ± 225.9 | 13358.4 ± 224.0 | 13532.2 ± 305.0 | 0.96 ± 0.11 | 0.94 ± 0.11 | 0.98 ± 0.11 | 2.34 ± 0.25 | 2.31 ± 0.25 |
| VRR_F_F_SAMECENTER | 35208.0 ± 866.3 | 35685.0 ± 670.5 | 36239.3 ± 1208.2 | 37871.6 ± 538.5 | 14629.5 ± 449.4 | 14336.9 ± 273.5 | 0.99 ± 0.03 | 0.97 ± 0.04 | 0.93 ± 0.03 | 2.41 ± 0.09 | 2.46 ± 0.08 |
| VRR_G_D_SAMECENTER | 28961.8 ± 3716.3 | 31325.2 ± 1042.2 | 33492.0 ± 781.7 | 31128.3 ± 793.9 | 13094.7 ± 327.5 | 12854.6 ± 493.7 | 0.92 ± 0.12 | 0.86 ± 0.11 | 0.93 ± 0.12 | 2.21 ± 0.29 | 2.25 ± 0.30 |
| VRR_H_P_SAMECENTER | 21247.8 ± 1531.6 | 21295.5 ± 918.3 | 19764.6 ± 864.1 | 17639.5 ± 689.0 | 8443.8 ± 160.1 | 8313.4 ± 186.0 | 1.00 ± 0.08 | 1.08 ± 0.09 | 1.20 ± 0.10 | 2.52 ± 0.19 | 2.56 ± 0.19 |
| VRR_I_S_SAMECENTER | 7059.5 ± 227.1 | 6876.7 ± 220.2 | 6690.2 ± 441.5 | 5455.5 ± 180.0 | 6127.3 ± 157.8 | 6044.8 ± 145.2 | 1.03 ± 0.05 | 1.06 ± 0.08 | 1.29 ± 0.06 | 1.15 ± 0.05 | 1.17 ± 0.05 |
| VRR_P_H_SAMECENTER | 21463.1 ± 908.7 | 19903.7 ± 1311.1 | 20406.2 ± 836.5 | 18358.0 ± 1210.2 | 8779.5 ± 834.0 | 9034.7 ± 936.2 | 1.08 ± 0.08 | 1.05 ± 0.06 | 1.17 ± 0.09 | 2.44 ± 0.25 | 2.38 ± 0.27 |
| VRR_S_I_SAMECENTER | 7134.6 ± 103.6 | 7015.2 ± 221.5 | 7096.1 ± 304.3 | 5825.1 ± 236.2 | 6232.1 ± 142.5 | 6169.7 ± 169.4 | 1.02 ± 0.04 | 1.01 ± 0.05 | 1.22 ± 0.05 | 1.14 ± 0.03 | 1.16 ± 0.04 |
| VRR_D_H_SAMECENTER | 49648.3 ± 1077.6 | 48743.1 ± 1870.2 | 49138.7 ± 1495.3 | 48490.1 ± 2707.0 | 19160.5 ± 1855.8 | 20158.2 ± 1718.8 | 1.02 ± 0.04 | 1.01 ± 0.04 | 1.02 ± 0.06 | 2.59 ± 0.26 | 2.46 ± 0.22 |
| VRR_F_G_SAMECENTER | 62105.6 ± 636.0 | 62377.6 ± 1412.8 | 63907.9 ± 1727.8 | 57391.8 ± 2018.3 | 20585.1 ± 1167.5 | 20272.8 ± 963.0 | 1.00 ± 0.02 | 0.97 ± 0.03 | 1.08 ± 0.04 | 3.02 ± 0.17 | 3.06 ± 0.15 |
| VRR_G_F_SAMECENTER | 58891.5 ± 2244.9 | 60243.0 ± 2459.6 | 59850.4 ± 1356.7 | 52982.1 ± 1300.8 | 19906.8 ± 261.1 | 20290.5 ± 1099.4 | 0.98 ± 0.05 | 0.98 ± 0.04 | 1.11 ± 0.05 | 2.96 ± 0.12 | 2.90 ± 0.19 |
| VRR_H_D_SAMECENTER | 50850.8 ± 1398.1 | 50071.3 ± 979.5 | 48755.9 ± 1009.7 | 46158.6 ± 2458.0 | 21317.3 ± 1531.9 | 21038.8 ± 879.8 | 1.02 ± 0.03 | 1.04 ± 0.04 | 1.10 ± 0.07 | 2.39 ± 0.18 | 2.42 ± 0.12 |
| VRR_I_P_SAMECENTER | 30424.3 ± 1949.6 | 31791.7 ± 830.2 | 31872.3 ± 702.3 | 27944.3 ± 1489.4 | 15826.7 ± 551.8 | 16143.8 ± 373.5 | 0.96 ± 0.07 | 0.95 ± 0.06 | 1.09 ± 0.09 | 1.92 ± 0.14 | 1.88 ± 0.13 |
| VRR_J_S_SAMECENTER | 11563.4 ± 1398.6 | 13454.8 ± 1346.0 | 13996.2 ± 582.2 | 11495.4 ± 847.5 | 9458.8 ± 363.2 | 9231.4 ± 104.8 | 0.86 ± 0.13 | 0.83 ± 0.11 | 1.01 ± 0.14 | 1.22 ± 0.16 | 1.25 ± 0.15 |
| VRR_P_I_SAMECENTER | 31404.8 ± 1214.0 | 30088.2 ± 692.3 | 31620.6 ± 977.5 | 29282.5 ± 760.6 | 16920.9 ± 1040.0 | 16123.3 ± 197.1 | 1.04 ± 0.05 | 0.99 ± 0.05 | 1.07 ± 0.05 | 1.86 ± 0.13 | 1.95 ± 0.08 |
| VRR_S_J_SAMECENTER | 11680.5 ± 1400.1 | 13046.4 ± 1506.5 | 14081.9 ± 1034.1 | 10994.7 ± 649.2 | 9283.7 ± 227.7 | 9281.4 ± 246.1 | 0.90 ± 0.15 | 0.83 ± 0.12 | 1.06 ± 0.14 | 1.26 ± 0.15 | 1.26 ± 0.15 |
| VRR_D_I_SAMECENTER | 73610.6 ± 1576.7 | 74794.8 ± 2963.1 | 74461.2 ± 2183.3 | 63083.4 ± 507.3 | 31015.9 ± 2286.6 | 28986.6 ± 1200.4 | 0.98 ± 0.04 | 0.99 ± 0.04 | 1.17 ± 0.03 | 2.37 ± 0.18 | 2.54 ± 0.12 |
| VRR_F_H_SAMECENTER | 96280.5 ± 4227.6 | 96533.7 ± 2083.5 | 96737.1 ± 2407.3 | 97154.2 ± 2253.7 | 34013.0 ± 2413.9 | 35505.6 ± 1496.5 | 1.00 ± 0.05 | 1.00 ± 0.05 | 0.99 ± 0.05 | 2.83 ± 0.24 | 2.71 ± 0.17 |
| VRR_G_G_SAMECENTER | 101639.1 ± 1880.0 | 103046.8 ± 1450.8 | 103051.5 ± 1249.3 | 91758.4 ± 2857.8 | 36085.2 ± 3005.7 | 36341.4 ± 1551.2 | 0.99 ± 0.02 | 0.99 ± 0.02 | 1.11 ± 0.04 | 2.82 ± 0.24 | 2.80 ± 0.13 |
| VRR_H_F_SAMECENTER | 94524.5 ± 2440.4 | 95651.2 ± 892.7 | 95313.7 ± 3107.4 | 79901.7 ± 1236.0 | 35457.1 ± 2844.7 | 33193.6 ± 1271.5 | 0.99 ± 0.03 | 0.99 ± 0.04 | 1.18 ± 0.04 | 2.67 ± 0.22 | 2.85 ± 0.13 |
| VRR_I_D_SAMECENTER | 73811.0 ± 1646.0 | 74906.8 ± 1705.6 | 74707.2 ± 3493.9 | 59761.8 ± 1637.3 | 29209.2 ± 2263.1 | 28496.9 ± 2808.9 | 0.99 ± 0.03 | 0.99 ± 0.05 | 1.24 ± 0.04 | 2.53 ± 0.20 | 2.59 ± 0.26 |
| VRR_J_P_SAMECENTER | 48278.7 ± 1518.9 | 48340.3 ± 1321.8 | 47685.5 ± 577.4 | 39343.9 ± 1055.1 | 25759.0 ± 1222.4 | 26145.0 ± 1292.5 | 1.00 ± 0.04 | 1.01 ± 0.03 | 1.23 ± 0.05 | 1.87 ± 0.11 | 1.85 ± 0.11 |
| VRR_K_S_SAMECENTER | 27171.7 ± 2520.8 | 27089.7 ± 1364.0 | 19016.6 ± 1540.6 | 16508.7 ± 684.0 | 14254.1 ± 348.9 | 14127.3 ± 589.2 | 1.00 ± 0.11 | 1.43 ± 0.18 | 1.65 ± 0.17 | 1.91 ± 0.18 | 1.92 ± 0.20 |
| VRR_P_J_SAMECENTER | 48516.8 ± 2381.9 | 49511.2 ± 1650.1 | 48544.9 ± 1035.5 | 39325.4 ± 566.8 | 26026.9 ± 2092.4 | 25444.9 ± 761.2 | 0.98 ± 0.06 | 1.00 ± 0.05 | 1.23 ± 0.06 | 1.86 ± 0.18 | 1.91 ± 0.11 |
| VRR_S_K_SAMECENTER | 26632.9 ± 1104.6 | 28188.4 ± 996.8 | 20320.5 ± 978.4 | 16343.3 ± 1175.2 | 14014.1 ± 359.7 | 13957.9 ± 400.0 | 0.94 ± 0.05 | 1.31 ± 0.08 | 1.63 ± 0.14 | 1.90 ± 0.09 | 1.91 ± 0.10 |

### Per kernel: float, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 90.6 ± 4.2 | 80.6 ± 3.5 | 85.8 ± 8.9 | 83.4 ± 5.4 | 68.0 ± 0.9 | 68.5 ± 1.1 | 1.12 ± 0.07 | 1.06 ± 0.12 | 1.09 ± 0.09 | 1.33 ± 0.06 | 1.32 ± 0.06 |
| HRR_D_P | 192.6 ± 24.6 | 181.0 ± 15.8 | 165.1 ± 7.1 | 169.4 ± 13.3 | 132.8 ± 1.3 | 130.0 ± 1.1 | 1.06 ± 0.16 | 1.17 ± 0.16 | 1.14 ± 0.17 | 1.45 ± 0.19 | 1.48 ± 0.19 |
| HRR_P_D | 162.2 ± 8.3 | 157.9 ± 13.2 | 146.8 ± 4.1 | 146.3 ± 4.6 | 134.4 ± 1.5 | 131.5 ± 0.7 | 1.03 ± 0.10 | 1.10 ± 0.06 | 1.11 ± 0.07 | 1.21 ± 0.06 | 1.23 ± 0.06 |
| HRR_D_D | 536.4 ± 62.2 | 353.7 ± 5.5 | 327.2 ± 13.7 | 339.7 ± 26.3 | 308.3 ± 33.9 | 304.6 ± 33.0 | 1.52 ± 0.18 | 1.64 ± 0.20 | 1.58 ± 0.22 | 1.74 ± 0.28 | 1.76 ± 0.28 |
| HRR_F_P | 528.8 ± 5.8 | 336.0 ± 15.0 | 306.7 ± 19.6 | 300.6 ± 10.7 | 252.5 ± 22.1 | 262.6 ± 25.1 | 1.57 ± 0.07 | 1.72 ± 0.11 | 1.76 ± 0.07 | 2.09 ± 0.18 | 2.01 ± 0.19 |
| HRR_P_F | 484.9 ± 25.3 | 333.1 ± 30.9 | 276.1 ± 10.0 | 276.6 ± 7.9 | 244.5 ± 18.6 | 259.1 ± 28.6 | 1.46 ± 0.15 | 1.76 ± 0.11 | 1.75 ± 0.10 | 1.98 ± 0.18 | 1.87 ± 0.23 |
| HRR_D_F | 1356.3 ± 17.0 | 995.3 ± 22.6 | 875.9 ± 32.2 | 936.6 ± 16.9 | 802.6 ± 23.4 | 819.1 ± 24.9 | 1.36 ± 0.04 | 1.55 ± 0.06 | 1.45 ± 0.03 | 1.69 ± 0.05 | 1.66 ± 0.05 |
| HRR_F_D | 1234.9 ± 67.4 | 894.8 ± 26.1 | 764.5 ± 17.1 | 841.0 ± 67.7 | 681.6 ± 8.7 | 678.5 ± 6.9 | 1.38 ± 0.09 | 1.62 ± 0.10 | 1.47 ± 0.14 | 1.81 ± 0.10 | 1.82 ± 0.10 |
| HRR_G_P | 917.9 ± 53.0 | 613.3 ± 37.0 | 526.7 ± 23.5 | 568.4 ± 43.6 | 418.6 ± 26.0 | 416.2 ± 30.0 | 1.50 ± 0.12 | 1.74 ± 0.13 | 1.61 ± 0.15 | 2.19 ± 0.19 | 2.21 ± 0.20 |
| HRR_P_G | 911.5 ± 59.8 | 584.1 ± 12.4 | 494.6 ± 10.6 | 563.4 ± 43.8 | 417.3 ± 7.6 | 413.8 ± 6.2 | 1.56 ± 0.11 | 1.84 ± 0.13 | 1.62 ± 0.16 | 2.18 ± 0.15 | 2.20 ± 0.15 |
| HRR_D_G | 2400.6 ± 126.5 | 1764.6 ± 95.5 | 1672.2 ± 52.1 | 1799.7 ± 62.6 | 1276.8 ± 16.1 | 1299.9 ± 40.0 | 1.36 ± 0.10 | 1.44 ± 0.09 | 1.33 ± 0.08 | 1.88 ± 0.10 | 1.85 ± 0.11 |
| HRR_F_F | 2437.8 ± 266.8 | 2044.5 ± 177.1 | 1985.1 ± 141.7 | 2005.8 ± 162.6 | 1718.4 ± 161.6 | 1788.3 ± 47.2 | 1.19 ± 0.17 | 1.23 ± 0.16 | 1.22 ± 0.17 | 1.42 ± 0.20 | 1.36 ± 0.15 |
| HRR_G_D | 1978.2 ± 118.7 | 1703.3 ± 94.7 | 1409.5 ± 80.6 | 1424.9 ± 80.6 | 1129.3 ± 17.4 | 1121.1 ± 17.1 | 1.16 ± 0.09 | 1.40 ± 0.12 | 1.39 ± 0.11 | 1.75 ± 0.11 | 1.76 ± 0.11 |
| HRR_H_P | 1614.0 ± 101.6 | 1278.8 ± 21.6 | 940.1 ± 34.0 | 951.8 ± 67.9 | 698.3 ± 31.0 | 705.3 ± 39.7 | 1.26 ± 0.08 | 1.72 ± 0.12 | 1.70 ± 0.16 | 2.31 ± 0.18 | 2.29 ± 0.19 |
| HRR_P_H | 1470.9 ± 83.8 | 1219.7 ± 44.0 | 868.8 ± 9.7 | 925.1 ± 59.6 | 736.1 ± 13.7 | 739.6 ± 11.8 | 1.21 ± 0.08 | 1.69 ± 0.10 | 1.59 ± 0.14 | 2.00 ± 0.12 | 1.99 ± 0.12 |
| HRR_D_H | 4082.8 ± 350.2 | 3525.0 ± 181.9 | 2999.0 ± 275.2 | 2611.2 ± 336.0 | 2132.1 ± 15.5 | 2130.5 ± 18.7 | 1.16 ± 0.12 | 1.36 ± 0.17 | 1.56 ± 0.24 | 1.91 ± 0.16 | 1.92 ± 0.17 |
| HRR_F_G | 4959.0 ± 277.9 | 4017.7 ± 449.9 | 3761.9 ± 235.3 | 3588.0 ± 254.5 | 2750.9 ± 151.0 | 2694.0 ± 47.8 | 1.23 ± 0.15 | 1.32 ± 0.11 | 1.38 ± 0.12 | 1.80 ± 0.14 | 1.84 ± 0.11 |
| HRR_G_F | 4127.4 ± 151.9 | 3535.4 ± 303.1 | 3396.5 ± 249.0 | 3390.2 ± 137.2 | 3000.5 ± 34.4 | 3025.8 ± 92.2 | 1.17 ± 0.11 | 1.22 ± 0.10 | 1.22 ± 0.07 | 1.38 ± 0.05 | 1.36 ± 0.07 |
| HRR_H_D | 3275.5 ± 75.5 | 2680.7 ± 64.9 | 2374.4 ± 168.9 | 1992.6 ± 180.4 | 1900.5 ± 30.2 | 1896.8 ± 38.9 | 1.22 ± 0.04 | 1.38 ± 0.10 | 1.64 ± 0.15 | 1.72 ± 0.05 | 1.73 ± 0.05 |
| HRR_I_P | 2371.8 ± 213.4 | 2011.3 ± 80.5 | 1560.7 ± 53.6 | 1425.0 ± 71.7 | 1180.7 ± 64.2 | 1180.2 ± 62.5 | 1.18 ± 0.12 | 1.52 ± 0.15 | 1.66 ± 0.17 | 2.01 ± 0.21 | 2.01 ± 0.21 |
| HRR_P_I | 2409.8 ± 190.8 | 2022.8 ± 60.4 | 1561.7 ± 79.6 | 1498.8 ± 30.7 | 1328.8 ± 40.7 | 1328.2 ± 36.2 | 1.19 ± 0.10 | 1.54 ± 0.15 | 1.61 ± 0.13 | 1.81 ± 0.15 | 1.81 ± 0.15 |
| HRR_D_I | 6202.1 ± 603.2 | 5048.0 ± 737.4 | 4378.4 ± 202.6 | 4118.2 ± 392.3 | 3026.2 ± 121.2 | 3003.1 ± 25.5 | 1.23 ± 0.22 | 1.42 ± 0.15 | 1.51 ± 0.21 | 2.05 ± 0.22 | 2.07 ± 0.20 |
| HRR_F_H | 7560.7 ± 641.2 | 6692.5 ± 98.8 | 5826.1 ± 270.1 | 5328.7 ± 635.4 | 3565.3 ± 29.5 | 3572.1 ± 28.6 | 1.13 ± 0.10 | 1.30 ± 0.13 | 1.42 ± 0.21 | 2.12 ± 0.18 | 2.12 ± 0.18 |
| HRR_G_G | 7789.7 ± 475.9 | 6304.4 ± 422.2 | 6411.4 ± 449.6 | 6183.5 ± 342.2 | 4234.7 ± 450.5 | 4033.8 ± 59.6 | 1.24 ± 0.11 | 1.21 ± 0.11 | 1.26 ± 0.10 | 1.84 ± 0.23 | 1.93 ± 0.12 |
| HRR_H_F | 6429.0 ± 460.4 | 5524.1 ± 344.8 | 5439.7 ± 344.8 | 5115.0 ± 224.3 | 3506.0 ± 29.9 | 3516.4 ± 23.7 | 1.16 ± 0.11 | 1.18 ± 0.11 | 1.26 ± 0.11 | 1.83 ± 0.13 | 1.83 ± 0.13 |
| HRR_I_D | 5127.5 ± 230.2 | 4403.2 ± 168.5 | 3509.8 ± 216.9 | 3234.5 ± 336.6 | 2802.1 ± 254.6 | 2686.0 ± 33.5 | 1.16 ± 0.07 | 1.46 ± 0.11 | 1.59 ± 0.18 | 1.83 ± 0.19 | 1.91 ± 0.09 |
| HRR_J_P | 3679.0 ± 57.7 | 3009.2 ± 132.1 | 2329.8 ± 66.6 | 2193.2 ± 108.4 | 1780.3 ± 16.7 | 1788.4 ± 24.5 | 1.22 ± 0.06 | 1.58 ± 0.05 | 1.68 ± 0.09 | 2.07 ± 0.04 | 2.06 ± 0.04 |
| HRR_P_J | 3513.0 ± 325.9 | 3152.6 ± 97.2 | 2380.8 ± 79.3 | 2176.1 ± 89.6 | 2098.2 ± 34.8 | 2105.7 ± 15.3 | 1.11 ± 0.11 | 1.48 ± 0.15 | 1.61 ± 0.16 | 1.67 ± 0.16 | 1.67 ± 0.16 |
| HRR_P_P_SAMECENTER | 55.5 ± 2.3 | 53.9 ± 3.7 | 53.0 ± 1.2 | 51.8 ± 0.4 | 53.9 ± 1.2 | 52.6 ± 2.0 | 1.03 ± 0.08 | 1.05 ± 0.05 | 1.07 ± 0.04 | 1.03 ± 0.05 | 1.06 ± 0.06 |
| HRR_D_P_SAMECENTER | 128.9 ± 3.5 | 124.8 ± 3.0 | 125.8 ± 3.5 | 126.9 ± 4.7 | 134.7 ± 10.8 | 118.0 ± 3.2 | 1.03 ± 0.04 | 1.02 ± 0.04 | 1.02 ± 0.05 | 0.96 ± 0.08 | 1.09 ± 0.04 |
| HRR_P_D_SAMECENTER | 129.8 ± 1.9 | 123.1 ± 2.9 | 128.5 ± 7.0 | 132.9 ± 17.8 | 115.3 ± 1.6 | 117.8 ± 3.5 | 1.05 ± 0.03 | 1.01 ± 0.06 | 0.98 ± 0.13 | 1.13 ± 0.02 | 1.10 ± 0.04 |
| HRR_D_D_SAMECENTER | 232.0 ± 10.2 | 237.4 ± 17.8 | 201.9 ± 12.9 | 200.9 ± 11.9 | 169.7 ± 2.9 | 170.4 ± 2.3 | 0.98 ± 0.09 | 1.15 ± 0.09 | 1.15 ± 0.08 | 1.37 ± 0.06 | 1.36 ± 0.06 |
| HRR_F_P_SAMECENTER | 193.2 ± 5.8 | 194.9 ± 3.9 | 184.2 ± 4.9 | 193.7 ± 7.1 | 157.7 ± 18.8 | 146.9 ± 1.8 | 0.99 ± 0.04 | 1.05 ± 0.04 | 1.00 ± 0.05 | 1.23 ± 0.15 | 1.32 ± 0.04 |
| HRR_P_F_SAMECENTER | 198.0 ± 13.0 | 194.1 ± 15.2 | 195.8 ± 14.8 | 193.8 ± 16.1 | 153.2 ± 3.0 | 148.5 ± 2.7 | 1.02 ± 0.10 | 1.01 ± 0.10 | 1.02 ± 0.11 | 1.29 ± 0.09 | 1.33 ± 0.09 |
| HRR_D_F_SAMECENTER | 353.0 ± 16.8 | 346.5 ± 13.4 | 309.6 ± 11.8 | 311.5 ± 14.0 | 293.7 ± 19.3 | 288.8 ± 21.7 | 1.02 ± 0.06 | 1.14 ± 0.07 | 1.13 ± 0.07 | 1.20 ± 0.10 | 1.22 ± 0.11 |
| HRR_F_D_SAMECENTER | 349.8 ± 7.7 | 339.2 ± 5.0 | 317.0 ± 20.8 | 315.3 ± 20.0 | 307.9 ± 50.3 | 284.4 ± 5.1 | 1.03 ± 0.03 | 1.10 ± 0.08 | 1.11 ± 0.07 | 1.14 ± 0.19 | 1.23 ± 0.03 |
| HRR_G_P_SAMECENTER | 280.0 ± 11.2 | 285.1 ± 14.6 | 260.5 ± 10.0 | 267.4 ± 16.4 | 244.2 ± 10.6 | 240.4 ± 13.9 | 0.98 ± 0.06 | 1.07 ± 0.06 | 1.05 ± 0.08 | 1.15 ± 0.07 | 1.16 ± 0.08 |
| HRR_P_G_SAMECENTER | 269.4 ± 5.1 | 281.8 ± 11.7 | 259.8 ± 6.1 | 258.0 ± 8.0 | 237.5 ± 7.1 | 235.0 ± 7.6 | 0.96 ± 0.04 | 1.04 ± 0.03 | 1.04 ± 0.04 | 1.13 ± 0.04 | 1.15 ± 0.04 |
| HRR_D_G_SAMECENTER | 621.1 ± 19.3 | 635.2 ± 8.9 | 602.2 ± 10.7 | 603.3 ± 23.5 | 576.8 ± 19.9 | 578.9 ± 22.1 | 0.98 ± 0.03 | 1.03 ± 0.04 | 1.03 ± 0.05 | 1.08 ± 0.05 | 1.07 ± 0.05 |
| HRR_F_F_SAMECENTER | 639.2 ± 15.7 | 642.6 ± 16.1 | 641.8 ± 9.3 | 646.9 ± 30.3 | 636.2 ± 6.9 | 631.2 ± 4.3 | 0.99 ± 0.03 | 1.00 ± 0.03 | 0.99 ± 0.05 | 1.00 ± 0.03 | 1.01 ± 0.03 |
| HRR_G_D_SAMECENTER | 647.6 ± 29.1 | 628.2 ± 17.4 | 597.2 ± 18.0 | 584.4 ± 17.2 | 591.4 ± 26.5 | 588.6 ± 25.6 | 1.03 ± 0.05 | 1.08 ± 0.06 | 1.11 ± 0.06 | 1.10 ± 0.07 | 1.10 ± 0.07 |
| HRR_H_P_SAMECENTER | 477.6 ± 26.1 | 476.7 ± 24.4 | 449.4 ± 33.6 | 457.0 ± 26.7 | 410.9 ± 19.2 | 409.1 ± 14.5 | 1.00 ± 0.08 | 1.06 ± 0.10 | 1.05 ± 0.08 | 1.16 ± 0.08 | 1.17 ± 0.08 |
| HRR_P_H_SAMECENTER | 455.4 ± 17.6 | 446.7 ± 23.0 | 491.0 ± 90.7 | 454.0 ± 45.7 | 409.6 ± 20.0 | 411.5 ± 17.6 | 1.02 ± 0.07 | 0.93 ± 0.18 | 1.00 ± 0.11 | 1.11 ± 0.07 | 1.11 ± 0.06 |
| HRR_D_H_SAMECENTER | 1039.9 ± 84.0 | 1011.2 ± 86.8 | 1056.0 ± 93.3 | 937.0 ± 66.4 | 967.9 ± 41.3 | 958.1 ± 36.1 | 1.03 ± 0.12 | 0.98 ± 0.12 | 1.11 ± 0.12 | 1.07 ± 0.10 | 1.09 ± 0.10 |
| HRR_F_G_SAMECENTER | 1207.7 ± 85.8 | 1214.1 ± 105.5 | 1159.5 ± 78.5 | 1071.7 ± 81.3 | 1106.4 ± 26.9 | 1098.8 ± 11.9 | 0.99 ± 0.11 | 1.04 ± 0.10 | 1.13 ± 0.12 | 1.09 ± 0.08 | 1.10 ± 0.08 |
| HRR_G_F_SAMECENTER | 1197.8 ± 15.3 | 1178.2 ± 45.1 | 1186.6 ± 21.5 | 1089.4 ± 11.6 | 1096.6 ± 18.8 | 1097.0 ± 19.3 | 1.02 ± 0.04 | 1.01 ± 0.02 | 1.10 ± 0.02 | 1.09 ± 0.02 | 1.09 ± 0.02 |
| HRR_H_D_SAMECENTER | 1031.6 ± 83.2 | 1015.3 ± 67.5 | 1025.0 ± 57.4 | 953.4 ± 57.7 | 943.5 ± 16.0 | 948.0 ± 16.1 | 1.02 ± 0.11 | 1.01 ± 0.10 | 1.08 ± 0.11 | 1.09 ± 0.09 | 1.09 ± 0.09 |
| HRR_I_P_SAMECENTER | 855.3 ± 53.5 | 842.2 ± 48.3 | 808.6 ± 19.6 | 709.4 ± 30.0 | 642.4 ± 7.8 | 643.2 ± 9.6 | 1.02 ± 0.09 | 1.06 ± 0.07 | 1.21 ± 0.09 | 1.33 ± 0.08 | 1.33 ± 0.09 |
| HRR_P_I_SAMECENTER | 930.8 ± 48.9 | 807.9 ± 61.7 | 836.2 ± 24.5 | 695.4 ± 37.1 | 643.7 ± 10.6 | 637.9 ± 7.7 | 1.15 ± 0.11 | 1.11 ± 0.07 | 1.34 ± 0.10 | 1.45 ± 0.08 | 1.46 ± 0.08 |
| HRR_D_I_SAMECENTER | 1836.2 ± 154.6 | 1850.3 ± 112.9 | 1394.4 ± 42.0 | 1216.9 ± 49.2 | 1319.5 ± 46.5 | 1330.5 ± 47.6 | 0.99 ± 0.10 | 1.32 ± 0.12 | 1.51 ± 0.14 | 1.39 ± 0.13 | 1.38 ± 0.13 |
| HRR_F_H_SAMECENTER | 2060.1 ± 115.2 | 2107.0 ± 103.2 | 1719.7 ± 91.0 | 1414.9 ± 30.1 | 1524.4 ± 34.8 | 1527.5 ± 30.2 | 0.98 ± 0.07 | 1.20 ± 0.09 | 1.46 ± 0.09 | 1.35 ± 0.08 | 1.35 ± 0.08 |
| HRR_G_G_SAMECENTER | 2198.8 ± 252.8 | 2114.8 ± 107.0 | 1772.1 ± 60.2 | 1497.4 ± 35.6 | 1599.8 ± 42.0 | 1600.1 ± 42.1 | 1.04 ± 0.13 | 1.24 ± 0.15 | 1.47 ± 0.17 | 1.37 ± 0.16 | 1.37 ± 0.16 |
| HRR_H_F_SAMECENTER | 2126.5 ± 52.0 | 2096.4 ± 51.3 | 1680.1 ± 34.7 | 1422.6 ± 18.7 | 1517.5 ± 18.3 | 1511.7 ± 20.1 | 1.01 ± 0.04 | 1.27 ± 0.04 | 1.49 ± 0.04 | 1.40 ± 0.04 | 1.41 ± 0.04 |
| HRR_I_D_SAMECENTER | 1905.7 ± 104.6 | 1870.2 ± 117.0 | 1434.6 ± 57.0 | 1250.2 ± 27.7 | 1313.3 ± 20.2 | 1325.6 ± 38.5 | 1.02 ± 0.08 | 1.33 ± 0.09 | 1.52 ± 0.09 | 1.45 ± 0.08 | 1.44 ± 0.09 |
| HRR_J_P_SAMECENTER | 1536.8 ± 74.7 | 1448.3 ± 87.6 | 1151.2 ± 58.0 | 919.9 ± 23.4 | 952.0 ± 7.4 | 949.7 ± 8.3 | 1.06 ± 0.08 | 1.33 ± 0.09 | 1.67 ± 0.09 | 1.61 ± 0.08 | 1.62 ± 0.08 |
| HRR_P_J_SAMECENTER | 1487.8 ± 101.6 | 1457.9 ± 116.9 | 1084.9 ± 12.9 | 900.9 ± 19.6 | 953.4 ± 9.4 | 956.3 ± 9.9 | 1.02 ± 0.11 | 1.37 ± 0.10 | 1.65 ± 0.12 | 1.56 ± 0.11 | 1.56 ± 0.11 |
| VRR_P_S | 27.7 ± 1.3 | 24.4 ± 1.5 | 23.5 ± 1.1 | 23.9 ± 1.4 | 25.8 ± 1.8 | 24.8 ± 1.4 | 1.13 ± 0.09 | 1.18 ± 0.08 | 1.16 ± 0.09 | 1.07 ± 0.09 | 1.11 ± 0.08 |
| VRR_S_P | 26.7 ± 1.9 | 24.2 ± 1.5 | 23.5 ± 1.0 | 23.5 ± 1.0 | 24.8 ± 1.4 | 23.5 ± 1.0 | 1.10 ± 0.11 | 1.14 ± 0.09 | 1.14 ± 0.10 | 1.08 ± 0.10 | 1.13 ± 0.10 |
| VRR_D_S | 35.0 ± 2.2 | 36.0 ± 3.9 | 32.4 ± 2.1 | 32.6 ± 2.2 | 37.7 ± 1.9 | 33.5 ± 3.5 | 0.97 ± 0.12 | 1.08 ± 0.10 | 1.08 ± 0.10 | 0.93 ± 0.08 | 1.04 ± 0.13 |
| VRR_P_P | 53.8 ± 1.2 | 41.3 ± 2.7 | 42.2 ± 3.9 | 42.6 ± 3.7 | 62.2 ± 2.1 | 44.0 ± 6.0 | 1.30 ± 0.09 | 1.27 ± 0.12 | 1.26 ± 0.11 | 0.87 ± 0.04 | 1.22 ± 0.17 |
| VRR_S_D | 34.5 ± 1.8 | 34.4 ± 2.1 | 32.3 ± 1.8 | 33.3 ± 3.1 | 37.1 ± 2.2 | 32.1 ± 2.0 | 1.01 ± 0.08 | 1.07 ± 0.08 | 1.04 ± 0.11 | 0.93 ± 0.07 | 1.08 ± 0.09 |
| VRR_D_P | 192.2 ± 9.8 | 102.0 ± 9.1 | 91.6 ± 5.7 | 89.7 ± 2.3 | 109.4 ± 11.9 | 91.1 ± 1.6 | 1.88 ± 0.19 | 2.10 ± 0.17 | 2.14 ± 0.12 | 1.76 ± 0.21 | 2.11 ± 0.11 |
| VRR_F_S | 75.0 ± 1.3 | 74.7 ± 1.3 | 65.7 ± 2.1 | 65.3 ± 2.0 | 67.3 ± 2.9 | 64.3 ± 1.8 | 1.00 ± 0.03 | 1.14 ± 0.04 | 1.15 ± 0.04 | 1.11 ± 0.05 | 1.17 ± 0.04 |
| VRR_P_D | 162.7 ± 21.9 | 96.9 ± 1.5 | 96.1 ± 1.1 | 97.2 ± 2.6 | 106.3 ± 4.8 | 96.4 ± 1.2 | 1.68 ± 0.23 | 1.69 ± 0.23 | 1.67 ± 0.23 | 1.53 ± 0.22 | 1.69 ± 0.23 |
| VRR_S_F | 75.3 ± 1.2 | 74.5 ± 1.5 | 63.5 ± 0.5 | 63.4 ± 0.8 | 66.0 ± 0.6 | 63.2 ± 0.5 | 1.01 ± 0.03 | 1.19 ± 0.02 | 1.19 ± 0.02 | 1.14 ± 0.02 | 1.19 ± 0.02 |
| VRR_D_D | 751.5 ± 21.5 | 331.5 ± 45.2 | 328.7 ± 29.5 | 268.7 ± 27.6 | 265.1 ± 19.7 | 265.2 ± 19.1 | 2.27 ± 0.32 | 2.29 ± 0.22 | 2.80 ± 0.30 | 2.83 ± 0.23 | 2.83 ± 0.22 |
| VRR_F_P | 594.9 ± 25.2 | 231.6 ± 15.4 | 190.9 ± 7.9 | 177.5 ± 4.3 | 177.8 ± 1.2 | 177.6 ± 1.2 | 2.57 ± 0.20 | 3.12 ± 0.18 | 3.35 ± 0.16 | 3.35 ± 0.14 | 3.35 ± 0.14 |
| VRR_G_S | 171.4 ± 3.9 | 159.9 ± 1.3 | 129.6 ± 1.6 | 129.5 ± 1.1 | 130.6 ± 3.2 | 132.2 ± 2.9 | 1.07 ± 0.03 | 1.32 ± 0.03 | 1.32 ± 0.03 | 1.31 ± 0.04 | 1.30 ± 0.04 |
| VRR_P_F | 525.4 ± 34.9 | 242.2 ± 19.5 | 212.8 ± 11.3 | 235.1 ± 26.3 | 235.9 ± 24.8 | 238.3 ± 25.6 | 2.17 ± 0.23 | 2.47 ± 0.21 | 2.23 ± 0.29 | 2.23 ± 0.28 | 2.20 ± 0.28 |
| VRR_S_G | 172.6 ± 8.5 | 159.5 ± 0.8 | 132.8 ± 8.0 | 132.0 ± 7.8 | 130.4 ± 4.2 | 132.7 ± 9.2 | 1.08 ± 0.05 | 1.30 ± 0.10 | 1.31 ± 0.10 | 1.32 ± 0.08 | 1.30 ± 0.11 |
| VRR_D_F | 1587.8 ± 45.0 | 996.4 ± 49.3 | 791.8 ± 48.2 | 796.3 ± 48.2 | 772.1 ± 18.6 | 772.8 ± 26.3 | 1.59 ± 0.09 | 2.01 ± 0.13 | 1.99 ± 0.13 | 2.06 ± 0.08 | 2.05 ± 0.09 |
| VRR_F_D | 1804.5 ± 146.9 | 870.4 ± 93.5 | 715.4 ± 26.6 | 504.3 ± 46.9 | 589.0 ± 92.5 | 588.5 ± 93.1 | 2.07 ± 0.28 | 2.52 ± 0.23 | 3.58 ± 0.44 | 3.06 ± 0.54 | 3.07 ± 0.55 |
| VRR_G_P | 1282.4 ± 85.1 | 517.9 ± 39.1 | 394.0 ± 40.7 | 325.5 ± 8.1 | 326.8 ± 16.4 | 326.8 ± 17.9 | 2.48 ± 0.25 | 3.26 ± 0.40 | 3.94 ± 0.28 | 3.92 ± 0.33 | 3.92 ± 0.34 |
| VRR_H_S | 335.1 ± 16.6 | 304.4 ± 2.5 | 240.5 ± 2.4 | 240.4 ± 3.8 | 240.2 ± 6.0 | 242.6 ± 4.0 | 1.10 ± 0.06 | 1.39 ± 0.07 | 1.39 ± 0.07 | 1.40 ± 0.08 | 1.38 ± 0.07 |
| VRR_P_G | 907.8 ± 97.6 | 510.3 ± 36.4 | 467.7 ± 43.3 | 448.1 ± 21.5 | 413.1 ± 38.3 | 410.1 ± 37.1 | 1.78 ± 0.23 | 1.94 ± 0.28 | 2.03 ± 0.24 | 2.20 ± 0.31 | 2.21 ± 0.31 |
| VRR_S_H | 349.4 ± 19.0 | 307.4 ± 2.3 | 246.1 ± 2.3 | 244.5 ± 0.6 | 241.1 ± 1.0 | 244.7 ± 2.0 | 1.14 ± 0.06 | 1.42 ± 0.08 | 1.43 ± 0.08 | 1.45 ± 0.08 | 1.43 ± 0.08 |
| VRR_D_G | 3151.1 ± 111.1 | 1901.7 ± 89.6 | 1669.9 ± 109.3 | 1568.9 ± 68.8 | 1632.0 ± 13.2 | 1623.9 ± 12.3 | 1.66 ± 0.10 | 1.89 ± 0.14 | 2.01 ± 0.11 | 1.93 ± 0.07 | 1.94 ± 0.07 |
| VRR_F_F | 3863.7 ± 206.2 | 2374.5 ± 112.5 | 1744.7 ± 89.6 | 1404.1 ± 95.5 | 1423.9 ± 42.6 | 1428.9 ± 47.8 | 1.63 ± 0.12 | 2.21 ± 0.16 | 2.75 ± 0.24 | 2.71 ± 0.17 | 2.70 ± 0.17 |
| VRR_G_D | 3641.4 ± 462.4 | 1717.4 ± 112.3 | 1276.1 ± 93.5 | 1048.6 ± 34.2 | 1078.5 ± 17.8 | 1074.8 ± 21.3 | 2.12 ± 0.30 | 2.85 ± 0.42 | 3.47 ± 0.46 | 3.38 ± 0.43 | 3.39 ± 0.44 |
| VRR_H_P | 2485.1 ± 67.7 | 996.8 ± 42.2 | 826.5 ± 61.4 | 617.7 ± 34.5 | 638.0 ± 57.9 | 641.6 ± 55.6 | 2.49 ± 0.13 | 3.01 ± 0.24 | 4.02 ± 0.25 | 3.89 ± 0.37 | 3.87 ± 0.35 |
| VRR_I_S | 634.0 ± 76.2 | 541.3 ± 10.0 | 377.3 ± 3.9 | 384.8 ± 13.5 | 383.1 ± 5.2 | 383.6 ± 6.9 | 1.17 ± 0.14 | 1.68 ± 0.20 | 1.65 ± 0.21 | 1.65 ± 0.20 | 1.65 ± 0.20 |
| VRR_P_H | 1735.2 ± 108.7 | 903.6 ± 46.9 | 881.3 ± 35.7 | 776.5 ± 46.6 | 799.4 ± 42.5 | 802.7 ± 48.4 | 1.92 ± 0.16 | 1.97 ± 0.15 | 2.23 ± 0.19 | 2.17 ± 0.18 | 2.16 ± 0.19 |
| VRR_S_I | 656.0 ± 35.9 | 537.1 ± 11.6 | 377.6 ± 4.1 | 379.9 ± 5.4 | 383.4 ± 5.5 | 383.5 ± 7.5 | 1.22 ± 0.07 | 1.74 ± 0.10 | 1.73 ± 0.10 | 1.71 ± 0.10 | 1.71 ± 0.10 |
| VRR_D_H | 5772.1 ± 20.3 | 3355.4 ± 258.5 | 2949.5 ± 328.5 | 2553.7 ± 159.2 | 2638.0 ± 211.2 | 2650.7 ± 184.3 | 1.72 ± 0.13 | 1.96 ± 0.22 | 2.26 ± 0.14 | 2.19 ± 0.18 | 2.18 ± 0.15 |
| VRR_F_G | 7970.1 ± 59.5 | 5447.8 ± 252.3 | 3405.5 ± 139.0 | 2554.5 ± 90.3 | 2566.7 ± 114.6 | 2556.4 ± 99.6 | 1.46 ± 0.07 | 2.34 ± 0.10 | 3.12 ± 0.11 | 3.11 ± 0.14 | 3.12 ± 0.12 |
| VRR_G_F | 8740.7 ± 115.1 | 4110.2 ± 162.1 | 2993.3 ± 64.9 | 1956.5 ± 110.5 | 1986.6 ± 45.6 | 1984.2 ± 49.1 | 2.13 ± 0.09 | 2.92 ± 0.07 | 4.47 ± 0.26 | 4.40 ± 0.12 | 4.41 ± 0.12 |
| VRR_H_D | 7749.4 ± 28.3 | 2967.3 ± 93.9 | 2310.4 ± 76.7 | 1590.7 ± 50.2 | 1617.1 ± 24.4 | 1614.4 ± 24.1 | 2.61 ± 0.08 | 3.35 ± 0.11 | 4.87 ± 0.15 | 4.79 ± 0.07 | 4.80 ± 0.07 |
| VRR_I_P | 4944.4 ± 40.9 | 2010.8 ± 721.4 | 1365.3 ± 54.0 | 926.8 ± 65.9 | 986.2 ± 84.8 | 982.7 ± 87.2 | 2.46 ± 0.88 | 3.62 ± 0.15 | 5.33 ± 0.38 | 5.01 ± 0.43 | 5.03 ± 0.45 |
| VRR_J_S | 1119.4 ± 38.8 | 929.6 ± 23.3 | 706.7 ± 32.2 | 595.0 ± 14.4 | 586.3 ± 3.2 | 587.1 ± 5.9 | 1.20 ± 0.05 | 1.58 ± 0.09 | 1.88 ± 0.08 | 1.91 ± 0.07 | 1.91 ± 0.07 |
| VRR_P_I | 2842.4 ± 91.7 | 1612.7 ± 114.2 | 1357.7 ± 115.3 | 1169.6 ± 42.1 | 1175.1 ± 104.8 | 1174.0 ± 101.3 | 1.76 ± 0.14 | 2.09 ± 0.19 | 2.43 ± 0.12 | 2.42 ± 0.23 | 2.42 ± 0.22 |
| VRR_S_J | 1098.4 ± 31.5 | 920.2 ± 17.8 | 677.9 ± 24.8 | 605.0 ± 9.3 | 598.6 ± 4.1 | 599.6 ± 3.1 | 1.19 ± 0.04 | 1.62 ± 0.08 | 1.82 ± 0.06 | 1.83 ± 0.05 | 1.83 ± 0.05 |
| VRR_D_I | 9326.6 ± 29.6 | 4875.7 ± 92.6 | 4798.1 ± 161.5 | 3606.6 ± 151.3 | 3506.0 ± 23.6 | 3499.5 ± 29.2 | 1.91 ± 0.04 | 1.94 ± 0.07 | 2.59 ± 0.11 | 2.66 ± 0.02 | 2.67 ± 0.02 |
| VRR_F_H | 13401.6 ± 125.0 | 8380.4 ± 266.8 | 5672.3 ± 282.1 | 4416.1 ± 240.9 | 4191.8 ± 163.3 | 5427.0 ± 2666.8 | 1.60 ± 0.05 | 2.36 ± 0.12 | 3.03 ± 0.17 | 3.20 ± 0.13 | 2.47 ± 1.21 |
| VRR_G_G | 16252.2 ± 101.5 | 11740.5 ± 3038.9 | 5522.3 ± 117.6 | 3582.6 ± 36.1 | 3672.3 ± 155.8 | 3670.6 ± 147.5 | 1.38 ± 0.36 | 2.94 ± 0.07 | 4.54 ± 0.05 | 4.43 ± 0.19 | 4.43 ± 0.18 |
| VRR_H_F | 16514.1 ± 108.9 | 6565.5 ± 203.8 | 4401.2 ± 210.6 | 2961.4 ± 87.8 | 2983.4 ± 172.7 | 2991.1 ± 178.5 | 2.52 ± 0.08 | 3.75 ± 0.18 | 5.58 ± 0.17 | 5.54 ± 0.32 | 5.52 ± 0.33 |
| VRR_I_D | 13696.8 ± 63.5 | 4177.7 ± 97.9 | 3333.5 ± 168.6 | 2220.4 ± 105.2 | 2287.5 ± 59.0 | 2296.7 ± 51.4 | 3.28 ± 0.08 | 4.11 ± 0.21 | 6.17 ± 0.29 | 5.99 ± 0.16 | 5.96 ± 0.14 |
| VRR_J_P | 7784.0 ± 164.8 | 2610.3 ± 114.2 | 2117.4 ± 116.2 | 1449.7 ± 13.0 | 1502.6 ± 25.1 | 1499.9 ± 29.9 | 2.98 ± 0.14 | 3.68 ± 0.22 | 5.37 ± 0.12 | 5.18 ± 0.14 | 5.19 ± 0.15 |
| VRR_K_S | 2055.1 ± 326.9 | 1567.3 ± 38.9 | 1048.1 ± 25.5 | 865.7 ± 10.4 | 893.1 ± 14.8 | 891.1 ± 10.3 | 1.31 ± 0.21 | 1.96 ± 0.32 | 2.37 ± 0.38 | 2.30 ± 0.37 | 2.31 ± 0.37 |
| VRR_P_J | 5201.5 ± 45.9 | 2582.8 ± 174.0 | 2325.2 ± 77.6 | 1927.8 ± 78.8 | 1895.1 ± 82.3 | 1884.0 ± 91.0 | 2.01 ± 0.14 | 2.24 ± 0.08 | 2.70 ± 0.11 | 2.74 ± 0.12 | 2.76 ± 0.14 |
| VRR_S_K | 1870.1 ± 42.1 | 1647.2 ± 73.3 | 939.2 ± 48.9 | 846.1 ± 19.0 | 870.6 ± 12.8 | 865.3 ± 20.0 | 1.14 ± 0.06 | 1.99 ± 0.11 | 2.21 ± 0.07 | 2.15 ± 0.06 | 2.16 ± 0.07 |
| VRR_P_S_SAMECENTER | 22.1 ± 1.5 | 21.7 ± 1.3 | 21.7 ± 1.4 | 21.7 ± 1.3 | 21.7 ± 1.1 | 22.1 ± 1.1 | 1.02 ± 0.09 | 1.02 ± 0.09 | 1.02 ± 0.09 | 1.02 ± 0.08 | 1.00 ± 0.08 |
| VRR_S_P_SAMECENTER | 22.3 ± 1.0 | 21.8 ± 0.6 | 21.9 ± 0.4 | 21.9 ± 0.8 | 21.9 ± 0.3 | 22.0 ± 0.6 | 1.02 ± 0.05 | 1.02 ± 0.05 | 1.02 ± 0.06 | 1.02 ± 0.05 | 1.01 ± 0.05 |
| VRR_D_S_SAMECENTER | 34.5 ± 1.5 | 36.9 ± 2.5 | 33.7 ± 1.7 | 33.8 ± 2.1 | 34.7 ± 2.1 | 33.9 ± 2.0 | 0.94 ± 0.07 | 1.02 ± 0.07 | 1.02 ± 0.08 | 0.99 ± 0.07 | 1.02 ± 0.07 |
| VRR_P_P_SAMECENTER | 44.8 ± 0.5 | 40.6 ± 1.6 | 39.4 ± 1.2 | 39.5 ± 2.0 | 54.5 ± 1.1 | 40.1 ± 1.5 | 1.10 ± 0.04 | 1.14 ± 0.04 | 1.13 ± 0.06 | 0.82 ± 0.02 | 1.12 ± 0.04 |
| VRR_S_D_SAMECENTER | 34.1 ± 2.5 | 35.9 ± 2.8 | 33.0 ± 2.5 | 33.0 ± 2.2 | 34.1 ± 2.9 | 33.3 ± 2.7 | 0.95 ± 0.10 | 1.04 ± 0.11 | 1.03 ± 0.10 | 1.00 ± 0.11 | 1.02 ± 0.11 |
| VRR_D_P_SAMECENTER | 55.0 ± 7.1 | 54.2 ± 6.2 | 55.5 ± 11.6 | 53.4 ± 6.0 | 91.8 ± 17.6 | 61.1 ± 20.1 | 1.01 ± 0.17 | 0.99 ± 0.24 | 1.03 ± 0.18 | 0.60 ± 0.14 | 0.90 ± 0.32 |
| VRR_F_S_SAMECENTER | 68.8 ± 9.2 | 59.7 ± 2.1 | 59.2 ± 2.3 | 59.0 ± 2.4 | 61.3 ± 1.8 | 59.4 ± 1.9 | 1.15 ± 0.16 | 1.16 ± 0.16 | 1.17 ± 0.16 | 1.12 ± 0.15 | 1.16 ± 0.16 |
| VRR_P_D_SAMECENTER | 52.0 ± 2.7 | 52.4 ± 2.6 | 50.8 ± 2.0 | 51.0 ± 2.2 | 82.9 ± 7.6 | 54.7 ± 2.9 | 0.99 ± 0.07 | 1.02 ± 0.07 | 1.02 ± 0.07 | 0.63 ± 0.07 | 0.95 ± 0.07 |
| VRR_S_F_SAMECENTER | 63.3 ± 1.7 | 59.8 ± 1.9 | 59.5 ± 2.6 | 59.3 ± 2.4 | 61.2 ± 3.4 | 59.2 ± 2.5 | 1.06 ± 0.04 | 1.06 ± 0.05 | 1.07 ± 0.05 | 1.03 ± 0.06 | 1.07 ± 0.05 |
| VRR_D_D_SAMECENTER | 107.6 ± 3.8 | 100.9 ± 4.9 | 101.3 ± 3.6 | 101.6 ± 3.4 | 129.2 ± 22.1 | 101.6 ± 4.3 | 1.07 ± 0.06 | 1.06 ± 0.05 | 1.06 ± 0.05 | 0.83 ± 0.15 | 1.06 ± 0.06 |
| VRR_F_P_SAMECENTER | 94.8 ± 2.1 | 86.5 ± 1.9 | 82.4 ± 1.4 | 82.2 ± 1.4 | 107.7 ± 12.5 | 87.9 ± 2.5 | 1.10 ± 0.03 | 1.15 ± 0.03 | 1.15 ± 0.03 | 0.88 ± 0.10 | 1.08 ± 0.04 |
| VRR_G_S_SAMECENTER | 62.8 ± 1.7 | 61.4 ± 7.5 | 61.8 ± 3.3 | 61.7 ± 5.5 | 98.4 ± 2.9 | 57.7 ± 4.7 | 1.02 ± 0.13 | 1.02 ± 0.06 | 1.02 ± 0.10 | 0.64 ± 0.03 | 1.09 ± 0.09 |
| VRR_P_F_SAMECENTER | 94.3 ± 4.8 | 87.3 ± 4.0 | 85.7 ± 5.2 | 86.9 ± 6.8 | 123.9 ± 22.2 | 92.6 ± 8.5 | 1.08 ± 0.07 | 1.10 ± 0.09 | 1.09 ± 0.10 | 0.76 ± 0.14 | 1.02 ± 0.11 |
| VRR_S_G_SAMECENTER | 61.1 ± 2.3 | 55.4 ± 3.8 | 58.4 ± 3.2 | 58.9 ± 4.3 | 95.6 ± 3.8 | 55.3 ± 2.9 | 1.10 ± 0.09 | 1.05 ± 0.07 | 1.04 ± 0.09 | 0.64 ± 0.03 | 1.11 ± 0.07 |
| VRR_D_F_SAMECENTER | 215.7 ± 5.1 | 196.2 ± 3.8 | 197.9 ± 2.5 | 189.0 ± 14.1 | 189.2 ± 11.1 | 188.4 ± 9.9 | 1.10 ± 0.03 | 1.09 ± 0.03 | 1.14 ± 0.09 | 1.14 ± 0.07 | 1.14 ± 0.07 |
| VRR_F_D_SAMECENTER | 218.5 ± 4.8 | 195.9 ± 4.9 | 198.8 ± 4.4 | 196.9 ± 23.2 | 193.2 ± 21.4 | 195.3 ± 21.2 | 1.12 ± 0.04 | 1.10 ± 0.03 | 1.11 ± 0.13 | 1.13 ± 0.13 | 1.12 ± 0.12 |
| VRR_G_P_SAMECENTER | 146.3 ± 3.7 | 141.7 ± 8.7 | 137.9 ± 8.9 | 175.2 ± 31.4 | 159.4 ± 25.3 | 160.7 ± 22.9 | 1.03 ± 0.07 | 1.06 ± 0.07 | 0.84 ± 0.15 | 0.92 ± 0.15 | 0.91 ± 0.13 |
| VRR_H_S_SAMECENTER | 109.1 ± 3.2 | 121.6 ± 2.6 | 106.6 ± 5.9 | 107.2 ± 6.0 | 134.3 ± 3.2 | 116.2 ± 4.8 | 0.90 ± 0.03 | 1.02 ± 0.06 | 1.02 ± 0.06 | 0.81 ± 0.03 | 0.94 ± 0.05 |
| VRR_P_G_SAMECENTER | 144.8 ± 2.1 | 139.9 ± 9.4 | 135.4 ± 2.4 | 153.0 ± 8.4 | 148.8 ± 11.4 | 155.0 ± 19.5 | 1.04 ± 0.07 | 1.07 ± 0.02 | 0.95 ± 0.05 | 0.97 ± 0.08 | 0.93 ± 0.12 |
| VRR_S_H_SAMECENTER | 100.6 ± 4.9 | 116.7 ± 13.7 | 100.2 ± 9.1 | 100.5 ± 9.4 | 129.7 ± 8.8 | 109.3 ± 9.9 | 0.86 ± 0.11 | 1.00 ± 0.10 | 1.00 ± 0.11 | 0.78 ± 0.06 | 0.92 ± 0.09 |
| VRR_D_G_SAMECENTER | 473.8 ± 11.5 | 489.0 ± 66.3 | 443.3 ± 13.5 | 364.0 ± 6.7 | 365.4 ± 6.8 | 361.1 ± 4.3 | 0.97 ± 0.13 | 1.07 ± 0.04 | 1.30 ± 0.04 | 1.30 ± 0.04 | 1.31 ± 0.04 |
| VRR_F_F_SAMECENTER | 521.2 ± 37.2 | 507.6 ± 6.1 | 506.2 ± 2.7 | 443.9 ± 10.2 | 433.4 ± 2.8 | 436.8 ± 10.0 | 1.03 ± 0.07 | 1.03 ± 0.07 | 1.17 ± 0.09 | 1.20 ± 0.09 | 1.19 ± 0.09 |
| VRR_G_D_SAMECENTER | 452.0 ± 12.6 | 447.6 ± 11.9 | 484.1 ± 85.2 | 370.2 ± 8.1 | 371.9 ± 7.2 | 372.2 ± 8.0 | 1.01 ± 0.04 | 0.93 ± 0.17 | 1.22 ± 0.04 | 1.22 ± 0.04 | 1.21 ± 0.04 |
| VRR_H_P_SAMECENTER | 373.8 ± 46.6 | 325.6 ± 37.3 | 337.5 ± 43.3 | 242.3 ± 14.9 | 239.7 ± 13.3 | 240.3 ± 12.8 | 1.15 ± 0.19 | 1.11 ± 0.20 | 1.54 ± 0.21 | 1.56 ± 0.21 | 1.56 ± 0.21 |
| VRR_I_S_SAMECENTER | 192.5 ± 26.3 | 171.9 ± 15.0 | 174.4 ± 13.8 | 232.9 ± 42.2 | 246.4 ± 46.2 | 241.3 ± 47.1 | 1.12 ± 0.18 | 1.10 ± 0.17 | 0.83 ± 0.19 | 0.78 ± 0.18 | 0.80 ± 0.19 |
| VRR_P_H_SAMECENTER | 364.2 ± 30.0 | 312.1 ± 8.3 | 309.3 ± 13.2 | 248.2 ± 17.8 | 261.1 ± 45.8 | 242.5 ± 12.5 | 1.17 ± 0.10 | 1.18 ± 0.11 | 1.47 ± 0.16 | 1.40 ± 0.27 | 1.50 ± 0.15 |
| VRR_S_I_SAMECENTER | 205.2 ± 32.5 | 190.1 ± 20.7 | 178.5 ± 15.4 | 251.0 ± 9.2 | 261.8 ± 11.6 | 263.0 ± 9.9 | 1.08 ± 0.21 | 1.15 ± 0.21 | 0.82 ± 0.13 | 0.78 ± 0.13 | 0.78 ± 0.13 |
| VRR_D_H_SAMECENTER | 846.3 ± 41.9 | 821.0 ± 41.1 | 814.2 ± 20.5 | 764.1 ± 25.5 | 772.1 ± 28.3 | 794.6 ± 68.8 | 1.03 ± 0.07 | 1.04 ± 0.06 | 1.11 ± 0.07 | 1.10 ± 0.07 | 1.07 ± 0.11 |
| VRR_F_G_SAMECENTER | 1004.6 ± 28.9 | 1006.1 ± 53.0 | 957.9 ± 29.6 | 896.3 ± 23.4 | 902.5 ± 13.8 | 913.6 ± 41.3 | 1.00 ± 0.06 | 1.05 ± 0.04 | 1.12 ± 0.04 | 1.11 ± 0.04 | 1.10 ± 0.06 |
| VRR_G_F_SAMECENTER | 972.6 ± 44.3 | 1004.4 ± 28.9 | 999.5 ± 31.9 | 909.7 ± 36.4 | 908.1 ± 31.3 | 911.3 ± 35.9 | 0.97 ± 0.05 | 0.97 ± 0.05 | 1.07 ± 0.06 | 1.07 ± 0.06 | 1.07 ± 0.06 |
| VRR_H_D_SAMECENTER | 814.7 ± 29.2 | 819.1 ± 34.9 | 810.2 ± 12.9 | 776.9 ± 32.1 | 779.2 ± 41.7 | 766.7 ± 43.9 | 0.99 ± 0.06 | 1.01 ± 0.04 | 1.05 ± 0.06 | 1.05 ± 0.07 | 1.06 ± 0.07 |
| VRR_I_P_SAMECENTER | 558.1 ± 47.9 | 586.2 ± 47.0 | 588.6 ± 51.1 | 575.8 ± 51.4 | 567.6 ± 45.4 | 561.2 ± 46.1 | 0.95 ± 0.11 | 0.95 ± 0.12 | 0.97 ± 0.12 | 0.98 ± 0.12 | 0.99 ± 0.12 |
| VRR_J_S_SAMECENTER | 425.0 ± 30.8 | 495.6 ± 16.7 | 490.1 ± 10.0 | 404.9 ± 12.5 | 369.9 ± 11.8 | 367.7 ± 11.9 | 0.86 ± 0.07 | 0.87 ± 0.07 | 1.05 ± 0.08 | 1.15 ± 0.09 | 1.16 ± 0.09 |
| VRR_P_I_SAMECENTER | 615.7 ± 55.0 | 549.4 ± 35.1 | 549.5 ± 50.6 | 555.3 ± 29.7 | 565.5 ± 18.7 | 569.7 ± 20.3 | 1.12 ± 0.12 | 1.12 ± 0.14 | 1.11 ± 0.12 | 1.09 ± 0.10 | 1.08 ± 0.10 |
| VRR_S_J_SAMECENTER | 433.8 ± 47.7 | 438.2 ± 73.7 | 425.1 ± 71.3 | 351.9 ± 62.2 | 327.8 ± 56.7 | 329.0 ± 54.7 | 0.99 ± 0.20 | 1.02 ± 0.20 | 1.23 ± 0.26 | 1.32 ± 0.27 | 1.32 ± 0.26 |
| VRR_D_I_SAMECENTER | 1453.2 ± 43.2 | 1448.3 ± 17.8 | 1457.0 ± 51.2 | 1447.9 ± 35.1 | 1473.0 ± 26.4 | 1469.0 ± 31.1 | 1.00 ± 0.03 | 1.00 ± 0.05 | 1.00 ± 0.04 | 0.99 ± 0.03 | 0.99 ± 0.04 |
| VRR_F_H_SAMECENTER | 1682.1 ± 93.3 | 1710.3 ± 36.7 | 1689.4 ± 55.5 | 1886.9 ± 43.1 | 1839.2 ± 82.5 | 1851.7 ± 79.2 | 0.98 ± 0.06 | 1.00 ± 0.06 | 0.89 ± 0.05 | 0.91 ± 0.07 | 0.91 ± 0.06 |
| VRR_G_G_SAMECENTER | 1759.1 ± 81.2 | 1702.9 ± 126.1 | 1756.4 ± 126.7 | 1702.6 ± 55.4 | 1697.6 ± 33.6 | 1698.3 ± 33.1 | 1.03 ± 0.09 | 1.00 ± 0.09 | 1.03 ± 0.06 | 1.04 ± 0.05 | 1.04 ± 0.05 |
| VRR_H_F_SAMECENTER | 1672.4 ± 70.3 | 1643.2 ± 74.7 | 1671.7 ± 45.3 | 1706.9 ± 81.2 | 1663.6 ± 76.9 | 1662.3 ± 75.4 | 1.02 ± 0.06 | 1.00 ± 0.05 | 0.98 ± 0.06 | 1.01 ± 0.06 | 1.01 ± 0.06 |
| VRR_I_D_SAMECENTER | 1480.1 ± 31.0 | 1457.5 ± 38.6 | 1509.3 ± 25.3 | 1456.9 ± 23.8 | 1510.7 ± 71.6 | 1520.9 ± 63.6 | 1.02 ± 0.03 | 0.98 ± 0.03 | 1.02 ± 0.03 | 0.98 ± 0.05 | 0.97 ± 0.05 |
| VRR_J_P_SAMECENTER | 1158.4 ± 54.7 | 1055.2 ± 25.6 | 1054.3 ± 27.4 | 1039.0 ± 45.4 | 1084.1 ± 67.1 | 1078.6 ± 66.5 | 1.10 ± 0.06 | 1.10 ± 0.06 | 1.11 ± 0.07 | 1.07 ± 0.08 | 1.07 ± 0.08 |
| VRR_K_S_SAMECENTER | 879.7 ± 65.3 | 942.4 ± 102.1 | 574.8 ± 16.4 | 396.5 ± 14.4 | 394.2 ± 15.0 | 397.1 ± 19.4 | 0.93 ± 0.12 | 1.53 ± 0.12 | 2.22 ± 0.18 | 2.23 ± 0.19 | 2.22 ± 0.20 |
| VRR_P_J_SAMECENTER | 1166.8 ± 23.7 | 1037.0 ± 42.7 | 1046.2 ± 68.3 | 1034.3 ± 42.2 | 1073.6 ± 55.9 | 1078.6 ± 53.5 | 1.13 ± 0.05 | 1.12 ± 0.08 | 1.13 ± 0.05 | 1.09 ± 0.06 | 1.08 ± 0.06 |
| VRR_S_K_SAMECENTER | 880.2 ± 50.6 | 949.5 ± 60.6 | 540.6 ± 51.3 | 398.8 ± 23.8 | 390.9 ± 17.2 | 394.7 ± 14.9 | 0.93 ± 0.08 | 1.63 ± 0.18 | 2.21 ± 0.18 | 2.25 ± 0.16 | 2.23 ± 0.15 |

### Per kernel: float, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 142.0 ± 6.1 | 127.7 ± 5.9 | 126.9 ± 6.7 | 126.7 ± 6.5 | 114.5 ± 6.8 | 116.5 ± 6.8 | 1.11 ± 0.07 | 1.12 ± 0.08 | 1.12 ± 0.08 | 1.24 ± 0.09 | 1.22 ± 0.09 |
| HRR_D_P | 263.2 ± 7.2 | 259.9 ± 8.3 | 245.5 ± 10.9 | 239.7 ± 8.9 | 210.7 ± 1.8 | 206.5 ± 1.6 | 1.01 ± 0.04 | 1.07 ± 0.06 | 1.10 ± 0.05 | 1.25 ± 0.04 | 1.27 ± 0.04 |
| HRR_P_D | 237.4 ± 5.2 | 234.1 ± 3.1 | 222.1 ± 8.2 | 221.1 ± 6.3 | 214.5 ± 5.1 | 209.2 ± 3.4 | 1.01 ± 0.03 | 1.07 ± 0.05 | 1.07 ± 0.04 | 1.11 ± 0.04 | 1.13 ± 0.03 |
| HRR_D_D | 870.6 ± 141.1 | 600.4 ± 35.0 | 520.2 ± 24.1 | 568.5 ± 44.4 | 473.5 ± 26.4 | 473.5 ± 25.5 | 1.45 ± 0.25 | 1.67 ± 0.28 | 1.53 ± 0.28 | 1.84 ± 0.32 | 1.84 ± 0.31 |
| HRR_F_P | 890.9 ± 34.6 | 556.6 ± 25.1 | 454.4 ± 12.5 | 455.9 ± 10.6 | 387.7 ± 7.8 | 397.5 ± 11.2 | 1.60 ± 0.10 | 1.96 ± 0.09 | 1.95 ± 0.09 | 2.30 ± 0.10 | 2.24 ± 0.11 |
| HRR_P_F | 855.3 ± 68.7 | 559.0 ± 46.5 | 438.2 ± 14.0 | 436.2 ± 16.9 | 391.8 ± 14.7 | 399.5 ± 12.1 | 1.53 ± 0.18 | 1.95 ± 0.17 | 1.96 ± 0.17 | 2.18 ± 0.19 | 2.14 ± 0.18 |
| HRR_D_F | 2187.4 ± 130.8 | 1602.2 ± 44.6 | 1393.5 ± 64.9 | 1351.2 ± 66.9 | 1104.8 ± 25.7 | 1120.9 ± 17.3 | 1.37 ± 0.09 | 1.57 ± 0.12 | 1.62 ± 0.13 | 1.98 ± 0.13 | 1.95 ± 0.12 |
| HRR_F_D | 2110.2 ± 191.9 | 1558.0 ± 39.2 | 1266.8 ± 48.9 | 1306.5 ± 125.2 | 992.9 ± 19.1 | 995.0 ± 19.5 | 1.35 ± 0.13 | 1.67 ± 0.16 | 1.62 ± 0.21 | 2.13 ± 0.20 | 2.12 ± 0.20 |
| HRR_G_P | 1623.8 ± 117.8 | 1094.5 ± 26.3 | 904.8 ± 78.6 | 911.1 ± 77.2 | 702.5 ± 31.9 | 700.1 ± 30.3 | 1.48 ± 0.11 | 1.79 ± 0.20 | 1.78 ± 0.20 | 2.31 ± 0.20 | 2.32 ± 0.20 |
| HRR_P_G | 1624.9 ± 103.2 | 1038.2 ± 18.1 | 824.4 ± 39.1 | 895.4 ± 43.8 | 702.6 ± 14.1 | 698.8 ± 11.4 | 1.57 ± 0.10 | 1.97 ± 0.16 | 1.81 ± 0.15 | 2.31 ± 0.15 | 2.33 ± 0.15 |
| HRR_D_G | 3887.7 ± 236.1 | 2775.7 ± 143.2 | 2538.5 ± 133.2 | 2735.0 ± 118.6 | 1828.5 ± 25.7 | 1829.2 ± 34.2 | 1.40 ± 0.11 | 1.53 ± 0.12 | 1.42 ± 0.11 | 2.13 ± 0.13 | 2.13 ± 0.14 |
| HRR_F_F | 3932.8 ± 355.2 | 3168.8 ± 246.5 | 2898.2 ± 231.4 | 2935.5 ± 184.6 | 2336.9 ± 64.6 | 2387.6 ± 38.0 | 1.24 ± 0.15 | 1.36 ± 0.16 | 1.34 ± 0.15 | 1.68 ± 0.16 | 1.65 ± 0.15 |
| HRR_G_D | 3433.3 ± 251.7 | 2747.1 ± 144.2 | 2187.6 ± 137.8 | 2225.1 ± 150.8 | 1679.6 ± 21.3 | 1672.0 ± 15.0 | 1.25 ± 0.11 | 1.57 ± 0.15 | 1.54 ± 0.15 | 2.04 ± 0.15 | 2.05 ± 0.15 |
| HRR_H_P | 2845.5 ± 107.8 | 2293.0 ± 86.6 | 1681.9 ± 82.8 | 1599.8 ± 91.2 | 1191.1 ± 38.3 | 1201.7 ± 40.9 | 1.24 ± 0.07 | 1.69 ± 0.11 | 1.78 ± 0.12 | 2.39 ± 0.12 | 2.37 ± 0.12 |
| HRR_P_H | 2613.0 ± 170.6 | 2176.7 ± 54.6 | 1546.3 ± 74.2 | 1527.5 ± 116.6 | 1217.0 ± 21.1 | 1238.4 ± 49.0 | 1.20 ± 0.08 | 1.69 ± 0.14 | 1.71 ± 0.17 | 2.15 ± 0.15 | 2.11 ± 0.16 |
| HRR_D_H | 6611.7 ± 590.0 | 5404.1 ± 219.4 | 4383.4 ± 319.0 | 3921.8 ± 470.3 | 3051.1 ± 13.6 | 3072.0 ± 56.3 | 1.22 ± 0.12 | 1.51 ± 0.17 | 1.69 ± 0.25 | 2.17 ± 0.19 | 2.15 ± 0.20 |
| HRR_F_G | 8042.8 ± 681.7 | 6102.4 ± 585.7 | 5222.7 ± 350.5 | 4999.6 ± 337.2 | 4322.4 ± 1073.0 | 3844.8 ± 39.6 | 1.32 ± 0.17 | 1.54 ± 0.17 | 1.61 ± 0.17 | 1.86 ± 0.49 | 2.09 ± 0.18 |
| HRR_G_F | 6936.6 ± 398.8 | 5700.5 ± 509.2 | 4723.3 ± 253.0 | 4819.7 ± 208.9 | 3966.0 ± 60.0 | 4088.8 ± 284.9 | 1.22 ± 0.13 | 1.47 ± 0.12 | 1.44 ± 0.10 | 1.75 ± 0.10 | 1.70 ± 0.15 |
| HRR_H_D | 5766.6 ± 330.6 | 4577.8 ± 151.7 | 3808.0 ± 336.0 | 3255.0 ± 299.3 | 2935.2 ± 29.2 | 2930.6 ± 28.3 | 1.26 ± 0.08 | 1.51 ± 0.16 | 1.77 ± 0.19 | 1.96 ± 0.11 | 1.97 ± 0.11 |
| HRR_I_P | 4313.1 ± 411.0 | 3561.5 ± 143.3 | 2552.4 ± 115.9 | 2404.6 ± 160.8 | 1970.9 ± 58.7 | 1970.1 ± 61.2 | 1.21 ± 0.13 | 1.69 ± 0.18 | 1.79 ± 0.21 | 2.19 ± 0.22 | 2.19 ± 0.22 |
| HRR_P_I | 4585.5 ± 603.9 | 3692.0 ± 117.5 | 2631.6 ± 161.4 | 2485.1 ± 110.6 | 2113.7 ± 65.0 | 2106.0 ± 59.5 | 1.24 ± 0.17 | 1.74 ± 0.25 | 1.85 ± 0.26 | 2.17 ± 0.29 | 2.18 ± 0.29 |
| HRR_D_I | 10162.2 ± 971.6 | 7756.1 ± 873.6 | 6419.5 ± 309.7 | 6054.9 ± 547.7 | 4769.7 ± 267.1 | 4640.7 ± 72.3 | 1.31 ± 0.19 | 1.58 ± 0.17 | 1.68 ± 0.22 | 2.13 ± 0.24 | 2.19 ± 0.21 |
| HRR_F_H | 12105.4 ± 966.0 | 10130.0 ± 95.9 | 8098.2 ± 268.9 | 7462.1 ± 920.9 | 5383.2 ± 20.7 | 5394.1 ± 32.1 | 1.20 ± 0.10 | 1.49 ± 0.13 | 1.62 ± 0.24 | 2.25 ± 0.18 | 2.24 ± 0.18 |
| HRR_G_G | 12489.2 ± 741.4 | 9731.9 ± 545.3 | 8875.2 ± 562.0 | 8576.3 ± 496.2 | 6691.2 ± 1455.1 | 6021.0 ± 150.3 | 1.28 ± 0.10 | 1.41 ± 0.12 | 1.46 ± 0.12 | 1.87 ± 0.42 | 2.07 ± 0.13 |
| HRR_H_F | 10767.0 ± 788.4 | 8905.5 ± 447.1 | 7828.4 ± 522.1 | 7284.9 ± 429.8 | 5306.2 ± 38.7 | 5348.4 ± 40.0 | 1.21 ± 0.11 | 1.38 ± 0.14 | 1.48 ± 0.14 | 2.03 ± 0.15 | 2.01 ± 0.15 |
| HRR_I_D | 8776.3 ± 396.4 | 7184.9 ± 234.5 | 5448.4 ± 281.0 | 5071.5 ± 517.5 | 4359.1 ± 279.6 | 4231.6 ± 77.9 | 1.22 ± 0.07 | 1.61 ± 0.11 | 1.73 ± 0.19 | 2.01 ± 0.16 | 2.07 ± 0.10 |
| HRR_J_P | 6813.7 ± 151.1 | 5370.9 ± 273.0 | 3967.6 ± 75.0 | 3771.3 ± 225.1 | 3239.0 ± 25.8 | 3228.2 ± 23.2 | 1.27 ± 0.07 | 1.72 ± 0.05 | 1.81 ± 0.12 | 2.10 ± 0.05 | 2.11 ± 0.05 |
| HRR_P_J | 6448.1 ± 638.8 | 5517.9 ± 255.7 | 4047.2 ± 120.9 | 3635.1 ± 162.6 | 3463.6 ± 36.1 | 3482.8 ± 21.5 | 1.17 ± 0.13 | 1.59 ± 0.16 | 1.77 ± 0.19 | 1.86 ± 0.19 | 1.85 ± 0.18 |
| HRR_P_P_SAMECENTER | 97.3 ± 2.9 | 94.9 ± 3.9 | 91.1 ± 4.4 | 91.5 ± 3.4 | 84.6 ± 2.9 | 85.6 ± 3.7 | 1.03 ± 0.05 | 1.07 ± 0.06 | 1.06 ± 0.05 | 1.15 ± 0.05 | 1.14 ± 0.06 |
| HRR_D_P_SAMECENTER | 189.2 ± 5.1 | 184.5 ± 9.9 | 188.4 ± 6.7 | 190.6 ± 4.2 | 174.9 ± 18.7 | 165.4 ± 6.3 | 1.03 ± 0.06 | 1.00 ± 0.04 | 0.99 ± 0.03 | 1.08 ± 0.12 | 1.14 ± 0.05 |
| HRR_P_D_SAMECENTER | 192.1 ± 7.1 | 184.9 ± 5.5 | 192.9 ± 6.9 | 196.0 ± 12.5 | 162.7 ± 7.2 | 164.4 ± 5.1 | 1.04 ± 0.05 | 1.00 ± 0.05 | 0.98 ± 0.07 | 1.18 ± 0.07 | 1.17 ± 0.06 |
| HRR_D_D_SAMECENTER | 295.0 ± 11.4 | 315.5 ± 18.1 | 266.7 ± 7.1 | 263.1 ± 6.7 | 240.9 ± 5.0 | 237.7 ± 4.0 | 0.94 ± 0.06 | 1.11 ± 0.05 | 1.12 ± 0.05 | 1.22 ± 0.05 | 1.24 ± 0.05 |
| HRR_F_P_SAMECENTER | 271.9 ± 23.1 | 271.2 ± 17.3 | 271.1 ± 16.3 | 270.7 ± 13.9 | 218.0 ± 1.7 | 214.3 ± 1.3 | 1.00 ± 0.11 | 1.00 ± 0.10 | 1.00 ± 0.10 | 1.25 ± 0.11 | 1.27 ± 0.11 |
| HRR_P_F_SAMECENTER | 276.5 ± 14.1 | 272.8 ± 18.3 | 272.9 ± 17.6 | 271.9 ± 16.6 | 224.9 ± 3.2 | 218.2 ± 4.4 | 1.01 ± 0.09 | 1.01 ± 0.08 | 1.02 ± 0.08 | 1.23 ± 0.07 | 1.27 ± 0.07 |
| HRR_D_F_SAMECENTER | 505.5 ± 18.1 | 491.1 ± 26.3 | 453.1 ± 14.6 | 457.3 ± 18.5 | 400.4 ± 18.4 | 392.8 ± 11.8 | 1.03 ± 0.07 | 1.12 ± 0.05 | 1.11 ± 0.06 | 1.26 ± 0.07 | 1.29 ± 0.06 |
| HRR_F_D_SAMECENTER | 477.7 ± 14.5 | 475.1 ± 7.6 | 449.9 ± 14.0 | 447.9 ± 10.3 | 403.1 ± 13.5 | 397.2 ± 8.5 | 1.01 ± 0.03 | 1.06 ± 0.05 | 1.07 ± 0.04 | 1.19 ± 0.05 | 1.20 ± 0.04 |
| HRR_G_P_SAMECENTER | 408.2 ± 16.0 | 418.9 ± 20.9 | 395.6 ± 15.7 | 397.5 ± 19.0 | 349.9 ± 18.4 | 347.2 ± 21.5 | 0.97 ± 0.06 | 1.03 ± 0.06 | 1.03 ± 0.06 | 1.17 ± 0.08 | 1.18 ± 0.09 |
| HRR_P_G_SAMECENTER | 396.9 ± 9.5 | 406.9 ± 7.9 | 397.6 ± 11.3 | 393.8 ± 13.6 | 344.4 ± 10.9 | 337.3 ± 8.9 | 0.98 ± 0.03 | 1.00 ± 0.04 | 1.01 ± 0.04 | 1.15 ± 0.05 | 1.18 ± 0.04 |
| HRR_D_G_SAMECENTER | 860.5 ± 51.1 | 883.4 ± 8.4 | 858.9 ± 75.9 | 793.7 ± 9.1 | 765.4 ± 11.0 | 769.6 ± 11.7 | 0.97 ± 0.06 | 1.00 ± 0.11 | 1.08 ± 0.07 | 1.12 ± 0.07 | 1.12 ± 0.07 |
| HRR_F_F_SAMECENTER | 895.9 ± 19.9 | 914.5 ± 19.8 | 945.8 ± 69.2 | 852.5 ± 26.9 | 840.3 ± 12.8 | 835.1 ± 6.7 | 0.98 ± 0.03 | 0.95 ± 0.07 | 1.05 ± 0.04 | 1.07 ± 0.03 | 1.07 ± 0.03 |
| HRR_G_D_SAMECENTER | 889.4 ± 33.7 | 908.4 ± 37.7 | 838.3 ± 20.9 | 802.9 ± 33.7 | 777.5 ± 26.2 | 769.7 ± 19.4 | 0.98 ± 0.06 | 1.06 ± 0.05 | 1.11 ± 0.06 | 1.14 ± 0.06 | 1.16 ± 0.05 |
| HRR_H_P_SAMECENTER | 710.3 ± 21.8 | 734.6 ± 13.9 | 683.5 ± 19.9 | 642.6 ± 24.0 | 597.8 ± 11.6 | 591.4 ± 11.5 | 0.97 ± 0.03 | 1.04 ± 0.04 | 1.11 ± 0.05 | 1.19 ± 0.04 | 1.20 ± 0.04 |
| HRR_P_H_SAMECENTER | 705.4 ± 33.8 | 692.1 ± 21.7 | 701.6 ± 60.4 | 635.9 ± 26.1 | 587.0 ± 14.0 | 586.2 ± 10.3 | 1.02 ± 0.06 | 1.01 ± 0.10 | 1.11 ± 0.07 | 1.20 ± 0.06 | 1.20 ± 0.06 |
| HRR_D_H_SAMECENTER | 1490.4 ± 161.4 | 1514.2 ± 159.9 | 1584.2 ± 121.7 | 1304.8 ± 104.1 | 1262.3 ± 14.6 | 1271.1 ± 6.0 | 0.98 ± 0.15 | 0.94 ± 0.12 | 1.14 ± 0.15 | 1.18 ± 0.13 | 1.17 ± 0.13 |
| HRR_F_G_SAMECENTER | 1695.1 ± 143.2 | 1709.1 ± 127.4 | 1682.7 ± 121.6 | 1461.4 ± 104.3 | 1418.8 ± 22.9 | 1419.4 ± 18.2 | 0.99 ± 0.11 | 1.01 ± 0.11 | 1.16 ± 0.13 | 1.19 ± 0.10 | 1.19 ± 0.10 |
| HRR_G_F_SAMECENTER | 1723.8 ± 33.3 | 1759.5 ± 65.0 | 1771.8 ± 44.2 | 1519.9 ± 31.3 | 1413.2 ± 24.3 | 1407.1 ± 19.7 | 0.98 ± 0.04 | 0.97 ± 0.03 | 1.13 ± 0.03 | 1.22 ± 0.03 | 1.23 ± 0.03 |
| HRR_H_D_SAMECENTER | 1501.8 ± 154.0 | 1523.7 ± 121.4 | 1545.7 ± 96.6 | 1359.4 ± 90.3 | 1256.9 ± 27.4 | 1281.5 ± 41.4 | 0.99 ± 0.13 | 0.97 ± 0.12 | 1.10 ± 0.13 | 1.19 ± 0.13 | 1.17 ± 0.13 |
| HRR_I_P_SAMECENTER | 1309.9 ± 52.3 | 1351.5 ± 93.9 | 1281.0 ± 26.6 | 1087.8 ± 43.6 | 970.5 ± 14.6 | 973.9 ± 13.2 | 0.97 ± 0.08 | 1.02 ± 0.05 | 1.20 ± 0.07 | 1.35 ± 0.06 | 1.35 ± 0.06 |
| HRR_P_I_SAMECENTER | 1427.8 ± 92.5 | 1315.3 ± 99.6 | 1317.0 ± 51.7 | 1093.5 ± 72.9 | 971.9 ± 38.2 | 953.3 ± 10.2 | 1.09 ± 0.11 | 1.08 ± 0.08 | 1.31 ± 0.12 | 1.47 ± 0.11 | 1.50 ± 0.10 |
| HRR_D_I_SAMECENTER | 2781.0 ± 304.6 | 2828.2 ± 258.5 | 2003.7 ± 129.9 | 1666.8 ± 63.6 | 1752.3 ± 53.8 | 1758.4 ± 62.1 | 0.98 ± 0.14 | 1.39 ± 0.18 | 1.67 ± 0.19 | 1.59 ± 0.18 | 1.58 ± 0.18 |
| HRR_F_H_SAMECENTER | 3050.5 ± 226.7 | 3132.3 ± 157.0 | 2448.0 ± 92.1 | 1894.6 ± 38.1 | 1982.9 ± 32.3 | 1980.6 ± 32.9 | 0.97 ± 0.09 | 1.25 ± 0.10 | 1.61 ± 0.12 | 1.54 ± 0.12 | 1.54 ± 0.12 |
| HRR_G_G_SAMECENTER | 3144.0 ± 356.2 | 3040.0 ± 198.4 | 2370.0 ± 111.4 | 1943.0 ± 14.2 | 2047.1 ± 31.8 | 2033.5 ± 40.5 | 1.03 ± 0.14 | 1.33 ± 0.16 | 1.62 ± 0.18 | 1.54 ± 0.18 | 1.55 ± 0.18 |
| HRR_H_F_SAMECENTER | 3126.3 ± 49.2 | 3082.3 ± 72.3 | 2420.5 ± 33.5 | 1894.1 ± 37.8 | 1969.2 ± 28.7 | 1986.6 ± 29.1 | 1.01 ± 0.03 | 1.29 ± 0.03 | 1.65 ± 0.04 | 1.59 ± 0.03 | 1.57 ± 0.03 |
| HRR_I_D_SAMECENTER | 2899.7 ± 182.1 | 2840.9 ± 209.9 | 2034.1 ± 121.3 | 1690.4 ± 15.8 | 1736.2 ± 29.0 | 1750.9 ± 44.2 | 1.02 ± 0.10 | 1.43 ± 0.12 | 1.72 ± 0.11 | 1.67 ± 0.11 | 1.66 ± 0.11 |
| HRR_J_P_SAMECENTER | 2456.7 ± 74.6 | 2362.8 ± 235.1 | 1757.9 ± 107.6 | 1382.6 ± 51.0 | 1401.7 ± 9.0 | 1404.8 ± 15.6 | 1.04 ± 0.11 | 1.40 ± 0.10 | 1.78 ± 0.08 | 1.75 ± 0.05 | 1.75 ± 0.06 |
| HRR_P_J_SAMECENTER | 2466.3 ± 171.5 | 2338.8 ± 245.4 | 1748.2 ± 38.7 | 1371.4 ± 84.3 | 1399.1 ± 12.1 | 1404.0 ± 1.0 | 1.05 ± 0.13 | 1.41 ± 0.10 | 1.80 ± 0.17 | 1.76 ± 0.12 | 1.76 ± 0.12 |
| VRR_P_S | 56.7 ± 4.5 | 51.2 ± 3.1 | 51.2 ± 3.1 | 51.1 ± 3.1 | 54.7 ± 3.9 | 51.1 ± 3.0 | 1.11 ± 0.11 | 1.11 ± 0.11 | 1.11 ± 0.11 | 1.04 ± 0.11 | 1.11 ± 0.11 |
| VRR_S_P | 55.0 ± 5.7 | 50.0 ± 4.0 | 49.9 ± 4.2 | 49.8 ± 4.0 | 53.9 ± 5.1 | 50.0 ± 4.1 | 1.10 ± 0.14 | 1.10 ± 0.15 | 1.10 ± 0.14 | 1.02 ± 0.14 | 1.10 ± 0.15 |
| VRR_D_S | 72.1 ± 6.7 | 75.2 ± 2.6 | 68.3 ± 6.7 | 68.6 ± 7.0 | 77.1 ± 6.8 | 69.2 ± 6.6 | 0.96 ± 0.10 | 1.05 ± 0.14 | 1.05 ± 0.15 | 0.94 ± 0.12 | 1.04 ± 0.14 |
| VRR_P_P | 108.2 ± 2.9 | 93.3 ± 3.7 | 95.1 ± 5.2 | 96.2 ± 6.0 | 123.7 ± 1.9 | 97.3 ± 5.9 | 1.16 ± 0.06 | 1.14 ± 0.07 | 1.12 ± 0.08 | 0.87 ± 0.03 | 1.11 ± 0.07 |
| VRR_S_D | 70.1 ± 7.2 | 72.8 ± 6.8 | 66.4 ± 7.6 | 66.5 ± 7.1 | 75.8 ± 7.2 | 67.7 ± 7.3 | 0.96 ± 0.13 | 1.06 ± 0.16 | 1.05 ± 0.16 | 0.92 ± 0.13 | 1.03 ± 0.15 |
| VRR_D_P | 378.9 ± 15.4 | 209.5 ± 6.9 | 192.3 ± 6.8 | 192.7 ± 5.1 | 224.9 ± 19.1 | 197.7 ± 10.9 | 1.81 ± 0.09 | 1.97 ± 0.11 | 1.97 ± 0.10 | 1.68 ± 0.16 | 1.92 ± 0.13 |
| VRR_F_S | 152.7 ± 1.9 | 151.8 ± 1.5 | 135.7 ± 5.1 | 136.2 ± 4.8 | 142.6 ± 5.7 | 135.6 ± 4.8 | 1.01 ± 0.02 | 1.12 ± 0.04 | 1.12 ± 0.04 | 1.07 ± 0.04 | 1.13 ± 0.04 |
| VRR_P_D | 319.1 ± 35.4 | 202.7 ± 6.9 | 202.6 ± 6.1 | 202.8 ± 6.3 | 226.3 ± 8.2 | 204.0 ± 7.6 | 1.57 ± 0.18 | 1.58 ± 0.18 | 1.57 ± 0.18 | 1.41 ± 0.16 | 1.56 ± 0.18 |
| VRR_S_F | 150.2 ± 2.5 | 155.5 ± 6.4 | 132.8 ± 0.6 | 134.4 ± 2.9 | 138.9 ± 2.0 | 133.5 ± 0.7 | 0.97 ± 0.04 | 1.13 ± 0.02 | 1.12 ± 0.03 | 1.08 ± 0.02 | 1.13 ± 0.02 |
| VRR_D_D | 1616.8 ± 111.0 | 800.6 ± 29.6 | 687.6 ± 78.5 | 604.0 ± 29.7 | 616.7 ± 24.8 | 612.1 ± 30.7 | 2.02 ± 0.16 | 2.35 ± 0.31 | 2.68 ± 0.23 | 2.62 ± 0.21 | 2.64 ± 0.22 |
| VRR_F_P | 1205.6 ± 108.8 | 508.5 ± 45.8 | 461.3 ± 46.1 | 369.1 ± 13.0 | 370.7 ± 8.6 | 370.7 ± 11.1 | 2.37 ± 0.30 | 2.61 ± 0.35 | 3.27 ± 0.32 | 3.25 ± 0.30 | 3.25 ± 0.31 |
| VRR_G_S | 360.1 ± 8.5 | 332.6 ± 5.2 | 261.6 ± 3.1 | 261.4 ± 1.3 | 259.5 ± 1.8 | 269.0 ± 14.7 | 1.08 ± 0.03 | 1.38 ± 0.04 | 1.38 ± 0.03 | 1.39 ± 0.03 | 1.34 ± 0.08 |
| VRR_P_F | 1046.5 ± 105.3 | 530.1 ± 59.8 | 455.3 ± 14.2 | 497.1 ± 39.2 | 489.3 ± 40.1 | 491.3 ± 37.8 | 1.97 ± 0.30 | 2.30 ± 0.24 | 2.11 ± 0.27 | 2.14 ± 0.28 | 2.13 ± 0.27 |
| VRR_S_G | 375.2 ± 14.2 | 343.6 ± 17.7 | 267.6 ± 11.9 | 266.1 ± 7.6 | 264.9 ± 8.0 | 267.9 ± 11.9 | 1.09 ± 0.07 | 1.40 ± 0.08 | 1.41 ± 0.07 | 1.42 ± 0.07 | 1.40 ± 0.08 |
| VRR_D_F | 3244.2 ± 103.8 | 2290.8 ± 128.5 | 1821.8 ± 67.6 | 1829.8 ± 110.8 | 1746.4 ± 24.2 | 1745.1 ± 24.8 | 1.42 ± 0.09 | 1.78 ± 0.09 | 1.77 ± 0.12 | 1.86 ± 0.06 | 1.86 ± 0.07 |
| VRR_F_D | 3752.7 ± 271.8 | 1960.9 ± 199.3 | 1455.0 ± 83.1 | 1214.9 ± 74.4 | 1336.0 ± 131.4 | 1333.5 ± 130.3 | 1.91 ± 0.24 | 2.58 ± 0.24 | 3.09 ± 0.29 | 2.81 ± 0.34 | 2.81 ± 0.34 |
| VRR_G_P | 2589.3 ± 175.1 | 1162.6 ± 51.7 | 938.2 ± 25.7 | 695.3 ± 32.7 | 693.6 ± 40.3 | 698.6 ± 43.6 | 2.23 ± 0.18 | 2.76 ± 0.20 | 3.72 ± 0.31 | 3.73 ± 0.33 | 3.71 ± 0.34 |
| VRR_H_S | 711.2 ± 34.0 | 627.9 ± 15.4 | 463.5 ± 2.4 | 465.9 ± 3.9 | 488.5 ± 12.9 | 466.3 ± 4.2 | 1.13 ± 0.06 | 1.53 ± 0.07 | 1.53 ± 0.07 | 1.46 ± 0.08 | 1.53 ± 0.07 |
| VRR_P_G | 1962.8 ± 127.4 | 1184.0 ± 126.6 | 1128.9 ± 90.1 | 923.0 ± 70.2 | 870.0 ± 80.1 | 870.2 ± 79.2 | 1.66 ± 0.21 | 1.74 ± 0.18 | 2.13 ± 0.21 | 2.26 ± 0.25 | 2.26 ± 0.25 |
| VRR_S_H | 753.2 ± 66.8 | 647.2 ± 20.8 | 469.1 ± 5.4 | 471.2 ± 4.3 | 495.3 ± 10.7 | 474.8 ± 6.7 | 1.16 ± 0.11 | 1.61 ± 0.14 | 1.60 ± 0.14 | 1.52 ± 0.14 | 1.59 ± 0.14 |
| VRR_D_G | 6659.9 ± 369.5 | 3975.0 ± 149.8 | 3798.6 ± 199.8 | 3485.6 ± 81.3 | 3560.3 ± 38.0 | 3555.4 ± 33.6 | 1.68 ± 0.11 | 1.75 ± 0.13 | 1.91 ± 0.11 | 1.87 ± 0.11 | 1.87 ± 0.11 |
| VRR_F_F | 7842.9 ± 475.9 | 5289.3 ± 151.8 | 3480.4 ± 85.7 | 3314.3 ± 166.7 | 3329.8 ± 199.4 | 3342.9 ± 207.3 | 1.48 ± 0.10 | 2.25 ± 0.15 | 2.37 ± 0.19 | 2.36 ± 0.20 | 2.35 ± 0.20 |
| VRR_G_D | 7278.7 ± 747.7 | 3791.5 ± 178.9 | 2464.8 ± 116.5 | 2380.7 ± 57.2 | 2354.9 ± 85.7 | 2351.8 ± 83.2 | 1.92 ± 0.22 | 2.95 ± 0.33 | 3.06 ± 0.32 | 3.09 ± 0.34 | 3.09 ± 0.34 |
| VRR_H_P | 4916.8 ± 147.1 | 2076.7 ± 155.5 | 1832.1 ± 44.3 | 1290.6 ± 101.1 | 1300.9 ± 58.4 | 1302.5 ± 61.2 | 2.37 ± 0.19 | 2.68 ± 0.10 | 3.81 ± 0.32 | 3.78 ± 0.20 | 3.77 ± 0.21 |
| VRR_I_S | 1382.9 ± 76.9 | 1181.5 ± 29.8 | 761.0 ± 6.4 | 773.7 ± 14.0 | 771.3 ± 15.6 | 775.1 ± 14.6 | 1.17 ± 0.07 | 1.82 ± 0.10 | 1.79 ± 0.10 | 1.79 ± 0.11 | 1.78 ± 0.10 |
| VRR_P_H | 3566.8 ± 187.0 | 1948.9 ± 90.8 | 1848.0 ± 65.9 | 1644.2 ± 83.7 | 1650.9 ± 100.9 | 1644.1 ± 110.9 | 1.83 ± 0.13 | 1.93 ± 0.12 | 2.17 ± 0.16 | 2.16 ± 0.17 | 2.17 ± 0.19 |
| VRR_S_I | 1381.7 ± 57.5 | 1169.6 ± 28.6 | 766.8 ± 9.5 | 764.2 ± 8.8 | 762.8 ± 18.6 | 764.6 ± 16.3 | 1.18 ± 0.06 | 1.80 ± 0.08 | 1.81 ± 0.08 | 1.81 ± 0.09 | 1.81 ± 0.08 |
| VRR_D_H | 11618.3 ± 83.4 | 6759.4 ± 262.1 | 6228.5 ± 492.9 | 5417.0 ± 255.0 | 5475.9 ± 369.7 | 5486.6 ± 367.0 | 1.72 ± 0.07 | 1.87 ± 0.15 | 2.14 ± 0.10 | 2.12 ± 0.14 | 2.12 ± 0.14 |
| VRR_F_G | 16281.3 ± 402.0 | 11409.0 ± 263.4 | 7002.9 ± 334.3 | 5462.5 ± 332.0 | 5219.9 ± 158.2 | 5197.2 ± 152.9 | 1.43 ± 0.05 | 2.32 ± 0.12 | 2.98 ± 0.20 | 3.12 ± 0.12 | 3.13 ± 0.12 |
| VRR_G_F | 17565.5 ± 221.8 | 9215.9 ± 200.3 | 5986.2 ± 155.5 | 4242.8 ± 223.2 | 4426.8 ± 280.3 | 4380.1 ± 227.2 | 1.91 ± 0.05 | 2.93 ± 0.08 | 4.14 ± 0.22 | 3.97 ± 0.26 | 4.01 ± 0.21 |
| VRR_H_D | 15807.4 ± 180.2 | 6203.0 ± 62.0 | 4013.8 ± 111.5 | 3496.3 ± 84.8 | 3563.6 ± 80.6 | 3577.0 ± 93.6 | 2.55 ± 0.04 | 3.94 ± 0.12 | 4.52 ± 0.12 | 4.44 ± 0.11 | 4.42 ± 0.13 |
| VRR_I_P | 10065.1 ± 99.7 | 3804.2 ± 859.0 | 2893.9 ± 89.9 | 1935.8 ± 102.4 | 2025.6 ± 159.5 | 2018.5 ± 160.7 | 2.65 ± 0.60 | 3.48 ± 0.11 | 5.20 ± 0.28 | 4.97 ± 0.39 | 4.99 ± 0.40 |
| VRR_J_S | 2385.3 ± 133.2 | 2112.7 ± 72.7 | 1522.2 ± 72.4 | 1203.4 ± 8.0 | 1202.1 ± 6.2 | 1207.2 ± 9.0 | 1.13 ± 0.07 | 1.57 ± 0.11 | 1.98 ± 0.11 | 1.98 ± 0.11 | 1.98 ± 0.11 |
| VRR_P_I | 5676.4 ± 311.6 | 3396.3 ± 187.1 | 2931.6 ± 199.4 | 2450.5 ± 62.1 | 2431.0 ± 173.3 | 2434.4 ± 151.7 | 1.67 ± 0.13 | 1.94 ± 0.17 | 2.32 ± 0.14 | 2.34 ± 0.21 | 2.33 ± 0.19 |
| VRR_S_J | 2373.9 ± 91.6 | 2043.9 ± 56.0 | 1490.8 ± 80.0 | 1219.5 ± 27.3 | 1213.4 ± 11.2 | 1211.4 ± 6.9 | 1.16 ± 0.05 | 1.59 ± 0.11 | 1.95 ± 0.09 | 1.96 ± 0.08 | 1.96 ± 0.08 |
| VRR_D_I | 19512.9 ± 1471.0 | 9789.0 ± 154.2 | 9669.9 ± 469.2 | 7423.3 ± 408.7 | 7463.5 ± 642.0 | 7234.8 ± 66.2 | 1.99 ± 0.15 | 2.02 ± 0.18 | 2.63 ± 0.25 | 2.61 ± 0.30 | 2.70 ± 0.20 |
| VRR_F_H | 27320.1 ± 417.5 | 17038.8 ± 252.5 | 12284.3 ± 1658.3 | 9505.6 ± 283.3 | 9320.8 ± 325.2 | 10423.6 ± 2655.3 | 1.60 ± 0.03 | 2.22 ± 0.30 | 2.87 ± 0.10 | 2.93 ± 0.11 | 2.62 ± 0.67 |
| VRR_G_G | 33007.9 ± 55.2 | 23590.8 ± 3230.1 | 10251.6 ± 408.0 | 8165.4 ± 311.0 | 8060.9 ± 306.0 | 8031.8 ± 285.6 | 1.40 ± 0.19 | 3.22 ± 0.13 | 4.04 ± 0.15 | 4.09 ± 0.16 | 4.11 ± 0.15 |
| VRR_H_F | 33466.9 ± 282.8 | 14209.3 ± 177.1 | 8229.5 ± 446.4 | 6424.8 ± 249.2 | 6523.0 ± 233.8 | 6559.4 ± 264.9 | 2.36 ± 0.04 | 4.07 ± 0.22 | 5.21 ± 0.21 | 5.13 ± 0.19 | 5.10 ± 0.21 |
| VRR_I_D | 27548.6 ± 189.0 | 8950.2 ± 181.5 | 5896.4 ± 225.2 | 4703.2 ± 150.5 | 4844.3 ± 162.8 | 4831.2 ± 161.1 | 3.08 ± 0.07 | 4.67 ± 0.18 | 5.86 ± 0.19 | 5.69 ± 0.20 | 5.70 ± 0.19 |
| VRR_J_P | 16257.1 ± 1262.0 | 5239.0 ± 217.4 | 4355.5 ± 142.5 | 3165.4 ± 244.1 | 3009.8 ± 38.5 | 3008.4 ± 48.2 | 3.10 ± 0.27 | 3.73 ± 0.31 | 5.14 ± 0.56 | 5.40 ± 0.42 | 5.40 ± 0.43 |
| VRR_K_S | 3833.1 ± 428.1 | 3428.8 ± 96.3 | 2194.7 ± 68.2 | 1775.2 ± 20.7 | 1806.0 ± 32.6 | 1805.3 ± 29.1 | 1.12 ± 0.13 | 1.75 ± 0.20 | 2.16 ± 0.24 | 2.12 ± 0.24 | 2.12 ± 0.24 |
| VRR_P_J | 10527.1 ± 79.0 | 5366.1 ± 266.3 | 4878.0 ± 142.6 | 3932.7 ± 177.4 | 3886.9 ± 118.8 | 3890.2 ± 123.3 | 1.96 ± 0.10 | 2.16 ± 0.07 | 2.68 ± 0.12 | 2.71 ± 0.09 | 2.71 ± 0.09 |
| VRR_S_K | 3606.5 ± 47.1 | 3451.8 ± 140.0 | 2008.7 ± 90.6 | 1732.8 ± 36.2 | 1768.1 ± 13.9 | 1767.1 ± 14.0 | 1.04 ± 0.04 | 1.80 ± 0.08 | 2.08 ± 0.05 | 2.04 ± 0.03 | 2.04 ± 0.03 |
| VRR_P_S_SAMECENTER | 45.6 ± 3.7 | 45.4 ± 3.9 | 45.7 ± 4.0 | 45.6 ± 4.2 | 45.8 ± 4.1 | 45.9 ± 3.4 | 1.00 ± 0.12 | 1.00 ± 0.12 | 1.00 ± 0.12 | 1.00 ± 0.12 | 0.99 ± 0.11 |
| VRR_S_P_SAMECENTER | 47.2 ± 0.7 | 47.8 ± 0.5 | 47.6 ± 0.3 | 47.8 ± 0.7 | 48.4 ± 2.3 | 48.3 ± 1.7 | 0.99 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.02 | 0.97 ± 0.05 | 0.98 ± 0.04 |
| VRR_D_S_SAMECENTER | 74.8 ± 4.5 | 77.2 ± 4.3 | 72.2 ± 4.9 | 72.6 ± 4.2 | 73.8 ± 5.2 | 71.4 ± 5.3 | 0.97 ± 0.08 | 1.04 ± 0.09 | 1.03 ± 0.09 | 1.01 ± 0.09 | 1.05 ± 0.10 |
| VRR_P_P_SAMECENTER | 91.8 ± 3.5 | 86.5 ± 5.5 | 85.6 ± 5.1 | 85.3 ± 4.7 | 107.2 ± 2.9 | 88.1 ± 3.9 | 1.06 ± 0.08 | 1.07 ± 0.08 | 1.08 ± 0.07 | 0.86 ± 0.04 | 1.04 ± 0.06 |
| VRR_S_D_SAMECENTER | 72.6 ± 6.1 | 73.7 ± 4.5 | 69.1 ± 6.2 | 68.9 ± 6.0 | 71.1 ± 6.9 | 69.3 ± 6.1 | 0.99 ± 0.10 | 1.05 ± 0.13 | 1.05 ± 0.13 | 1.02 ± 0.13 | 1.05 ± 0.13 |
| VRR_D_P_SAMECENTER | 135.7 ± 11.5 | 146.1 ± 16.5 | 138.1 ± 9.3 | 138.5 ± 10.0 | 184.6 ± 13.0 | 137.7 ± 7.6 | 0.93 ± 0.13 | 0.98 ± 0.11 | 0.98 ± 0.11 | 0.74 ± 0.08 | 0.99 ± 0.10 |
| VRR_F_S_SAMECENTER | 131.3 ± 8.0 | 124.9 ± 6.2 | 124.8 ± 8.1 | 123.3 ± 5.7 | 125.4 ± 6.4 | 125.2 ± 6.2 | 1.05 ± 0.08 | 1.05 ± 0.09 | 1.07 ± 0.08 | 1.05 ± 0.08 | 1.05 ± 0.08 |
| VRR_P_D_SAMECENTER | 131.9 ± 11.9 | 135.2 ± 12.1 | 133.4 ± 7.4 | 133.7 ± 6.6 | 191.3 ± 19.1 | 140.3 ± 13.9 | 0.98 ± 0.12 | 0.99 ± 0.10 | 0.99 ± 0.10 | 0.69 ± 0.09 | 0.94 ± 0.13 |
| VRR_S_F_SAMECENTER | 128.1 ± 6.5 | 127.4 ± 12.4 | 124.5 ± 4.1 | 122.9 ± 4.5 | 124.8 ± 6.8 | 123.2 ± 6.1 | 1.01 ± 0.11 | 1.03 ± 0.06 | 1.04 ± 0.07 | 1.03 ± 0.08 | 1.04 ± 0.07 |
| VRR_D_D_SAMECENTER | 281.8 ± 14.6 | 271.3 ± 20.1 | 272.7 ± 15.3 | 279.9 ± 19.7 | 319.1 ± 23.2 | 275.3 ± 19.4 | 1.04 ± 0.09 | 1.03 ± 0.08 | 1.01 ± 0.09 | 0.88 ± 0.08 | 1.02 ± 0.09 |
| VRR_F_P_SAMECENTER | 216.5 ± 12.6 | 218.8 ± 12.0 | 213.7 ± 11.2 | 218.9 ± 10.9 | 259.8 ± 20.0 | 216.9 ± 11.3 | 0.99 ± 0.08 | 1.01 ± 0.08 | 0.99 ± 0.08 | 0.83 ± 0.08 | 1.00 ± 0.08 |
| VRR_G_S_SAMECENTER | 132.7 ± 3.7 | 131.5 ± 4.1 | 131.6 ± 3.2 | 132.3 ± 1.6 | 189.9 ± 4.6 | 131.5 ± 3.5 | 1.01 ± 0.04 | 1.01 ± 0.04 | 1.00 ± 0.03 | 0.70 ± 0.03 | 1.01 ± 0.04 |
| VRR_P_F_SAMECENTER | 233.6 ± 18.9 | 240.0 ± 20.5 | 234.0 ± 17.9 | 233.9 ± 19.0 | 294.8 ± 35.1 | 240.9 ± 23.2 | 0.97 ± 0.11 | 1.00 ± 0.11 | 1.00 ± 0.11 | 0.79 ± 0.11 | 0.97 ± 0.12 |
| VRR_S_G_SAMECENTER | 136.7 ± 7.5 | 137.9 ± 10.1 | 135.1 ± 5.8 | 136.2 ± 6.6 | 193.0 ± 8.8 | 134.9 ± 6.7 | 0.99 ± 0.09 | 1.01 ± 0.07 | 1.00 ± 0.07 | 0.71 ± 0.05 | 1.01 ± 0.07 |
| VRR_D_F_SAMECENTER | 557.5 ± 38.1 | 537.9 ± 20.4 | 540.2 ± 19.8 | 560.2 ± 38.3 | 561.6 ± 37.1 | 558.8 ± 37.7 | 1.04 ± 0.08 | 1.03 ± 0.08 | 1.00 ± 0.10 | 0.99 ± 0.09 | 1.00 ± 0.10 |
| VRR_F_D_SAMECENTER | 514.5 ± 8.6 | 505.4 ± 7.3 | 515.2 ± 10.0 | 540.3 ± 33.9 | 533.2 ± 28.9 | 532.1 ± 31.1 | 1.02 ± 0.02 | 1.00 ± 0.03 | 0.95 ± 0.06 | 0.96 ± 0.05 | 0.97 ± 0.06 |
| VRR_G_P_SAMECENTER | 389.3 ± 43.1 | 382.8 ± 46.2 | 386.1 ± 48.0 | 438.1 ± 49.3 | 426.8 ± 48.5 | 431.8 ± 50.7 | 1.02 ± 0.17 | 1.01 ± 0.17 | 0.89 ± 0.14 | 0.91 ± 0.14 | 0.90 ± 0.15 |
| VRR_H_S_SAMECENTER | 229.5 ± 11.6 | 249.9 ± 7.9 | 234.1 ± 9.9 | 232.1 ± 12.8 | 269.2 ± 11.5 | 242.4 ± 13.2 | 0.92 ± 0.05 | 0.98 ± 0.06 | 0.99 ± 0.07 | 0.85 ± 0.06 | 0.95 ± 0.07 |
| VRR_P_G_SAMECENTER | 367.6 ± 16.8 | 366.4 ± 11.5 | 365.5 ± 19.6 | 397.1 ± 19.6 | 388.6 ± 24.0 | 387.6 ± 22.4 | 1.00 ± 0.06 | 1.01 ± 0.07 | 0.93 ± 0.06 | 0.95 ± 0.07 | 0.95 ± 0.07 |
| VRR_S_H_SAMECENTER | 218.1 ± 8.3 | 239.5 ± 8.1 | 229.8 ± 12.5 | 226.7 ± 8.9 | 265.0 ± 17.8 | 233.8 ± 11.8 | 0.91 ± 0.05 | 0.95 ± 0.06 | 0.96 ± 0.05 | 0.82 ± 0.06 | 0.93 ± 0.06 |
| VRR_D_G_SAMECENTER | 1152.5 ± 96.2 | 1163.7 ± 63.9 | 1162.8 ± 51.7 | 925.8 ± 30.1 | 915.2 ± 32.1 | 920.0 ± 27.4 | 0.99 ± 0.10 | 0.99 ± 0.09 | 1.24 ± 0.11 | 1.26 ± 0.11 | 1.25 ± 0.11 |
| VRR_F_F_SAMECENTER | 1338.8 ± 65.3 | 1270.1 ± 39.1 | 1268.6 ± 25.7 | 1054.9 ± 26.5 | 1055.3 ± 24.0 | 1052.2 ± 25.2 | 1.05 ± 0.06 | 1.06 ± 0.06 | 1.27 ± 0.07 | 1.27 ± 0.07 | 1.27 ± 0.07 |
| VRR_G_D_SAMECENTER | 1088.5 ± 73.0 | 1144.5 ± 42.5 | 1160.3 ± 47.3 | 934.9 ± 32.7 | 912.4 ± 32.5 | 916.7 ± 41.9 | 0.95 ± 0.07 | 0.94 ± 0.07 | 1.16 ± 0.09 | 1.19 ± 0.09 | 1.19 ± 0.10 |
| VRR_H_P_SAMECENTER | 894.9 ± 112.0 | 844.2 ± 66.1 | 891.0 ± 105.4 | 628.7 ± 76.4 | 632.4 ± 74.7 | 630.1 ± 73.5 | 1.06 ± 0.16 | 1.00 ± 0.17 | 1.42 ± 0.25 | 1.41 ± 0.24 | 1.42 ± 0.24 |
| VRR_I_S_SAMECENTER | 407.5 ± 15.9 | 410.9 ± 29.1 | 418.0 ± 30.4 | 414.7 ± 51.1 | 424.8 ± 56.9 | 424.5 ± 55.0 | 0.99 ± 0.08 | 0.97 ± 0.08 | 0.98 ± 0.13 | 0.96 ± 0.13 | 0.96 ± 0.13 |
| VRR_P_H_SAMECENTER | 881.5 ± 66.4 | 822.4 ± 22.7 | 894.0 ± 40.4 | 624.0 ± 36.3 | 624.8 ± 32.0 | 668.3 ± 84.2 | 1.07 ± 0.09 | 0.99 ± 0.09 | 1.41 ± 0.13 | 1.41 ± 0.13 | 1.32 ± 0.19 |
| VRR_S_I_SAMECENTER | 424.7 ± 37.6 | 429.6 ± 16.8 | 438.1 ± 11.4 | 442.5 ± 17.6 | 452.3 ± 19.7 | 452.2 ± 21.1 | 0.99 ± 0.10 | 0.97 ± 0.09 | 0.96 ± 0.09 | 0.94 ± 0.09 | 0.94 ± 0.09 |
| VRR_D_H_SAMECENTER | 2004.0 ± 55.7 | 1944.1 ± 63.2 | 1975.4 ± 47.2 | 1918.2 ± 58.4 | 1868.9 ± 59.2 | 1882.4 ± 74.4 | 1.03 ± 0.04 | 1.01 ± 0.04 | 1.04 ± 0.04 | 1.07 ± 0.05 | 1.06 ± 0.05 |
| VRR_F_G_SAMECENTER | 2183.2 ± 41.8 | 2219.3 ± 174.4 | 2159.2 ± 55.6 | 2082.3 ± 88.1 | 2101.5 ± 112.8 | 2117.3 ± 119.3 | 0.98 ± 0.08 | 1.01 ± 0.03 | 1.05 ± 0.05 | 1.04 ± 0.06 | 1.03 ± 0.06 |
| VRR_G_F_SAMECENTER | 2184.5 ± 88.1 | 2192.5 ± 78.7 | 2190.5 ± 73.5 | 2144.7 ± 48.3 | 2108.3 ± 41.7 | 2104.7 ± 42.6 | 1.00 ± 0.05 | 1.00 ± 0.05 | 1.02 ± 0.05 | 1.04 ± 0.05 | 1.04 ± 0.05 |
| VRR_H_D_SAMECENTER | 1842.9 ± 61.2 | 1874.1 ± 45.8 | 1836.1 ± 105.6 | 1874.5 ± 92.9 | 1861.5 ± 95.4 | 1859.3 ± 88.5 | 0.98 ± 0.04 | 1.00 ± 0.07 | 0.98 ± 0.06 | 0.99 ± 0.06 | 0.99 ± 0.06 |
| VRR_I_P_SAMECENTER | 1355.5 ± 107.3 | 1425.1 ± 88.2 | 1437.4 ± 40.0 | 1424.6 ± 91.9 | 1377.3 ± 80.1 | 1379.0 ± 79.7 | 0.95 ± 0.10 | 0.94 ± 0.08 | 0.95 ± 0.10 | 0.98 ± 0.10 | 0.98 ± 0.10 |
| VRR_J_S_SAMECENTER | 931.0 ± 77.8 | 1015.6 ± 48.2 | 1011.1 ± 27.7 | 801.1 ± 36.5 | 802.2 ± 54.2 | 785.4 ± 30.8 | 0.92 ± 0.09 | 0.92 ± 0.08 | 1.16 ± 0.11 | 1.16 ± 0.12 | 1.19 ± 0.11 |
| VRR_P_I_SAMECENTER | 1459.1 ± 57.1 | 1404.1 ± 38.1 | 1424.2 ± 73.6 | 1372.9 ± 65.0 | 1388.2 ± 40.9 | 1389.4 ± 44.1 | 1.04 ± 0.05 | 1.02 ± 0.07 | 1.06 ± 0.07 | 1.05 ± 0.05 | 1.05 ± 0.05 |
| VRR_S_J_SAMECENTER | 965.8 ± 102.6 | 936.0 ± 120.8 | 912.1 ± 112.7 | 738.5 ± 96.2 | 727.9 ± 76.1 | 726.6 ± 84.3 | 1.03 ± 0.17 | 1.06 ± 0.17 | 1.31 ± 0.22 | 1.33 ± 0.20 | 1.33 ± 0.21 |
| VRR_D_I_SAMECENTER | 3218.8 ± 130.8 | 3253.1 ± 151.7 | 3242.9 ± 108.3 | 2943.2 ± 138.7 | 3002.4 ± 118.9 | 3000.0 ± 115.2 | 0.99 ± 0.06 | 0.99 ± 0.05 | 1.09 ± 0.07 | 1.07 ± 0.06 | 1.07 ± 0.06 |
| VRR_F_H_SAMECENTER | 3798.1 ± 354.4 | 3576.0 ± 24.0 | 3572.9 ± 129.2 | 3667.0 ± 125.3 | 3538.0 ± 146.9 | 3529.3 ± 139.6 | 1.06 ± 0.10 | 1.06 ± 0.11 | 1.04 ± 0.10 | 1.07 ± 0.11 | 1.08 ± 0.11 |
| VRR_G_G_SAMECENTER | 3806.9 ± 90.7 | 3666.3 ± 254.6 | 3768.2 ± 274.7 | 3421.6 ± 149.8 | 3444.1 ± 79.2 | 3447.1 ± 68.8 | 1.04 ± 0.08 | 1.01 ± 0.08 | 1.11 ± 0.06 | 1.11 ± 0.04 | 1.10 ± 0.03 |
| VRR_H_F_SAMECENTER | 3627.9 ± 131.5 | 3520.1 ± 139.1 | 3594.2 ± 146.1 | 3396.5 ± 122.7 | 3298.0 ± 156.9 | 3294.0 ± 154.5 | 1.03 ± 0.06 | 1.01 ± 0.05 | 1.07 ± 0.05 | 1.10 ± 0.07 | 1.10 ± 0.07 |
| VRR_I_D_SAMECENTER | 3300.5 ± 16.0 | 3122.0 ± 43.8 | 3294.3 ± 47.9 | 3055.0 ± 43.8 | 3101.4 ± 39.0 | 3124.0 ± 56.6 | 1.06 ± 0.02 | 1.00 ± 0.02 | 1.08 ± 0.02 | 1.06 ± 0.01 | 1.06 ± 0.02 |
| VRR_J_P_SAMECENTER | 2699.9 ± 127.0 | 2417.6 ± 50.1 | 2358.2 ± 45.7 | 2128.2 ± 54.8 | 2150.5 ± 101.0 | 2147.2 ± 98.4 | 1.12 ± 0.06 | 1.14 ± 0.06 | 1.27 ± 0.07 | 1.26 ± 0.08 | 1.26 ± 0.08 |
| VRR_K_S_SAMECENTER | 1800.6 ± 105.0 | 1852.6 ± 147.0 | 1184.3 ± 22.6 | 860.9 ± 37.7 | 859.9 ± 23.4 | 863.3 ± 22.0 | 0.97 ± 0.10 | 1.52 ± 0.09 | 2.09 ± 0.15 | 2.09 ± 0.13 | 2.09 ± 0.13 |
| VRR_P_J_SAMECENTER | 2742.9 ± 62.1 | 2480.6 ± 103.7 | 2458.7 ± 151.8 | 2137.8 ± 148.3 | 2194.6 ± 164.8 | 2196.2 ± 158.0 | 1.11 ± 0.05 | 1.12 ± 0.07 | 1.28 ± 0.09 | 1.25 ± 0.10 | 1.25 ± 0.09 |
| VRR_S_K_SAMECENTER | 1784.5 ± 91.5 | 1835.4 ± 97.3 | 1143.7 ± 74.9 | 861.3 ± 39.8 | 860.2 ± 30.0 | 863.0 ± 25.9 | 0.97 ± 0.07 | 1.56 ± 0.13 | 2.07 ± 0.14 | 2.07 ± 0.13 | 2.07 ± 0.12 |

### Per kernel: float, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 818.3 ± 76.1 | 912.3 ± 164.0 | 857.2 ± 152.7 | 869.9 ± 160.6 | 874.0 ± 62.6 | 812.4 ± 37.2 | 0.90 ± 0.18 | 0.95 ± 0.19 | 0.94 ± 0.19 | 0.94 ± 0.11 | 1.01 ± 0.10 |
| HRR_D_P | 1299.2 ± 133.0 | 1402.6 ± 222.3 | 1248.3 ± 104.3 | 1284.4 ± 60.7 | 1476.0 ± 98.6 | 1430.9 ± 163.8 | 0.93 ± 0.17 | 1.04 ± 0.14 | 1.01 ± 0.11 | 0.88 ± 0.11 | 0.91 ± 0.14 |
| HRR_P_D | 1232.5 ± 134.2 | 1280.1 ± 141.3 | 1256.6 ± 145.4 | 1316.5 ± 143.2 | 1453.1 ± 79.5 | 1474.7 ± 133.8 | 0.96 ± 0.15 | 0.98 ± 0.16 | 0.94 ± 0.14 | 0.85 ± 0.10 | 0.84 ± 0.12 |
| HRR_D_D | 3918.8 ± 586.8 | 2791.6 ± 121.9 | 2508.6 ± 325.6 | 2504.0 ± 108.5 | 2482.7 ± 129.4 | 2421.7 ± 98.9 | 1.40 ± 0.22 | 1.56 ± 0.31 | 1.57 ± 0.24 | 1.58 ± 0.25 | 1.62 ± 0.25 |
| HRR_F_P | 3962.4 ± 237.7 | 2924.2 ± 349.4 | 2092.3 ± 212.9 | 2136.0 ± 155.2 | 2193.0 ± 162.9 | 2220.7 ± 150.6 | 1.36 ± 0.18 | 1.89 ± 0.22 | 1.86 ± 0.17 | 1.81 ± 0.17 | 1.78 ± 0.16 |
| HRR_P_F | 3947.6 ± 456.6 | 2487.5 ± 100.2 | 2141.4 ± 285.9 | 1989.4 ± 57.2 | 2144.6 ± 99.4 | 2331.2 ± 285.3 | 1.59 ± 0.19 | 1.84 ± 0.33 | 1.98 ± 0.24 | 1.84 ± 0.23 | 1.69 ± 0.29 |
| HRR_D_F | 10048.5 ± 803.5 | 7256.7 ± 447.5 | 6026.6 ± 575.3 | 5250.9 ± 239.8 | 4693.6 ± 189.7 | 4644.6 ± 99.1 | 1.38 ± 0.14 | 1.67 ± 0.21 | 1.91 ± 0.18 | 2.14 ± 0.19 | 2.16 ± 0.18 |
| HRR_F_D | 10016.7 ± 670.4 | 7415.1 ± 348.1 | 5998.2 ± 430.9 | 5598.3 ± 177.9 | 4444.2 ± 152.2 | 4413.5 ± 111.1 | 1.35 ± 0.11 | 1.67 ± 0.16 | 1.79 ± 0.13 | 2.25 ± 0.17 | 2.27 ± 0.16 |
| HRR_G_P | 8496.1 ± 923.4 | 5996.0 ± 259.0 | 4598.9 ± 613.1 | 4250.1 ± 213.0 | 3609.3 ± 207.1 | 3471.8 ± 114.8 | 1.42 ± 0.17 | 1.85 ± 0.32 | 2.00 ± 0.24 | 2.35 ± 0.29 | 2.45 ± 0.28 |
| HRR_P_G | 8387.9 ± 816.5 | 5689.4 ± 311.8 | 4195.2 ± 376.8 | 4127.5 ± 233.2 | 3712.4 ± 101.8 | 3596.0 ± 110.6 | 1.47 ± 0.16 | 2.00 ± 0.26 | 2.03 ± 0.23 | 2.26 ± 0.23 | 2.33 ± 0.24 |
| HRR_D_G | 18673.3 ± 1726.7 | 13222.7 ± 759.5 | 10856.1 ± 952.1 | 11737.5 ± 878.7 | 7756.4 ± 222.2 | 7507.1 ± 165.3 | 1.41 ± 0.15 | 1.72 ± 0.22 | 1.59 ± 0.19 | 2.41 ± 0.23 | 2.49 ± 0.24 |
| HRR_F_F | 18979.8 ± 1303.8 | 15385.8 ± 768.3 | 13574.3 ± 1161.8 | 13228.4 ± 662.3 | 11459.0 ± 371.4 | 11357.8 ± 397.6 | 1.23 ± 0.10 | 1.40 ± 0.15 | 1.43 ± 0.12 | 1.66 ± 0.13 | 1.67 ± 0.13 |
| HRR_G_D | 18699.5 ± 778.1 | 13348.2 ± 800.0 | 10598.4 ± 1223.3 | 10383.4 ± 558.3 | 7856.3 ± 263.9 | 7714.4 ± 124.5 | 1.40 ± 0.10 | 1.76 ± 0.22 | 1.80 ± 0.12 | 2.38 ± 0.13 | 2.42 ± 0.11 |
| HRR_H_P | 14198.2 ± 554.0 | 12043.8 ± 825.9 | 8727.0 ± 501.0 | 7659.7 ± 82.7 | 6083.7 ± 147.2 | 5963.8 ± 112.5 | 1.18 ± 0.09 | 1.63 ± 0.11 | 1.85 ± 0.08 | 2.33 ± 0.11 | 2.38 ± 0.10 |
| HRR_P_H | 13476.1 ± 995.5 | 11099.1 ± 167.3 | 8096.6 ± 808.7 | 7352.9 ± 349.9 | 5895.5 ± 45.8 | 5776.7 ± 86.0 | 1.21 ± 0.09 | 1.66 ± 0.21 | 1.83 ± 0.16 | 2.29 ± 0.17 | 2.33 ± 0.18 |
| HRR_D_H | 32185.0 ± 2991.6 | 25392.9 ± 1610.5 | 21186.6 ± 1960.3 | 19915.8 ± 866.1 | 13460.3 ± 337.3 | 13848.4 ± 669.7 | 1.27 ± 0.14 | 1.52 ± 0.20 | 1.62 ± 0.17 | 2.39 ± 0.23 | 2.32 ± 0.24 |
| HRR_F_G | 38208.2 ± 4781.2 | 28358.0 ± 1987.2 | 21803.7 ± 1965.7 | 22053.5 ± 1272.6 | 15474.2 ± 1207.1 | 15011.9 ± 379.9 | 1.35 ± 0.19 | 1.75 ± 0.27 | 1.73 ± 0.24 | 2.47 ± 0.36 | 2.55 ± 0.32 |
| HRR_G_F | 34251.3 ± 1646.3 | 28210.6 ± 2119.0 | 19756.9 ± 1272.8 | 21969.5 ± 1068.7 | 16403.0 ± 539.7 | 16457.7 ± 1014.1 | 1.21 ± 0.11 | 1.73 ± 0.14 | 1.56 ± 0.11 | 2.09 ± 0.12 | 2.08 ± 0.16 |
| HRR_H_D | 29086.0 ± 1196.6 | 23895.9 ± 969.9 | 20206.6 ± 2136.8 | 18372.6 ± 857.1 | 13659.6 ± 368.1 | 13688.8 ± 273.2 | 1.22 ± 0.07 | 1.44 ± 0.16 | 1.58 ± 0.10 | 2.13 ± 0.10 | 2.12 ± 0.10 |
| HRR_I_P | 23476.9 ± 2286.9 | 19210.1 ± 782.5 | 13774.6 ± 485.1 | 12725.4 ± 987.0 | 9152.4 ± 312.5 | 9207.9 ± 279.6 | 1.22 ± 0.13 | 1.70 ± 0.18 | 1.84 ± 0.23 | 2.57 ± 0.26 | 2.55 ± 0.26 |
| HRR_P_I | 24370.3 ± 2737.9 | 19923.1 ± 1009.4 | 14855.8 ± 853.7 | 13318.9 ± 896.8 | 9554.6 ± 244.2 | 9589.0 ± 407.5 | 1.22 ± 0.15 | 1.64 ± 0.21 | 1.83 ± 0.24 | 2.55 ± 0.29 | 2.54 ± 0.31 |
| HRR_D_I | 47691.2 ± 3328.2 | 36062.4 ± 3603.4 | 27667.6 ± 1164.1 | 28797.2 ± 1455.3 | 19333.8 ± 925.2 | 19456.8 ± 414.2 | 1.32 ± 0.16 | 1.72 ± 0.14 | 1.66 ± 0.14 | 2.47 ± 0.21 | 2.45 ± 0.18 |
| HRR_F_H | 53346.3 ± 4823.6 | 43712.7 ± 850.0 | 32536.4 ± 1316.9 | 33494.6 ± 2475.0 | 18102.1 ± 1262.3 | 18155.2 ± 958.8 | 1.22 ± 0.11 | 1.64 ± 0.16 | 1.59 ± 0.19 | 2.95 ± 0.34 | 2.94 ± 0.31 |
| HRR_G_G | 56943.2 ± 2740.6 | 42334.3 ± 1983.2 | 33173.6 ± 1668.4 | 35380.7 ± 2419.9 | 20230.9 ± 2171.6 | 19478.7 ± 457.7 | 1.35 ± 0.09 | 1.72 ± 0.12 | 1.61 ± 0.13 | 2.81 ± 0.33 | 2.92 ± 0.16 |
| HRR_H_F | 51066.4 ± 3897.7 | 41413.9 ± 1778.5 | 31351.9 ± 1579.3 | 32350.8 ± 1599.8 | 17294.0 ± 241.4 | 17392.6 ± 398.0 | 1.23 ± 0.11 | 1.63 ± 0.15 | 1.58 ± 0.14 | 2.95 ± 0.23 | 2.94 ± 0.23 |
| HRR_I_D | 44211.9 ± 1449.7 | 35694.4 ± 1256.3 | 26210.3 ± 1048.1 | 26917.8 ± 1712.1 | 19626.3 ± 1106.3 | 18648.5 ± 430.0 | 1.24 ± 0.06 | 1.69 ± 0.09 | 1.64 ± 0.12 | 2.25 ± 0.15 | 2.37 ± 0.10 |
| HRR_J_P | 35807.2 ± 761.7 | 29239.1 ± 2101.0 | 22987.5 ± 361.5 | 21403.8 ± 1251.2 | 17834.6 ± 1275.4 | 16997.9 ± 193.4 | 1.22 ± 0.09 | 1.56 ± 0.04 | 1.67 ± 0.10 | 2.01 ± 0.15 | 2.11 ± 0.05 |
| HRR_P_J | 34976.1 ± 3013.5 | 29268.8 ± 2082.1 | 23431.5 ± 584.8 | 21407.7 ± 732.7 | 17005.0 ± 168.6 | 16949.6 ± 569.1 | 1.19 ± 0.13 | 1.49 ± 0.13 | 1.63 ± 0.15 | 2.06 ± 0.18 | 2.06 ± 0.19 |
| HRR_P_P_SAMECENTER | 696.5 ± 108.2 | 669.0 ± 57.0 | 671.0 ± 84.7 | 673.9 ± 70.5 | 683.4 ± 53.7 | 671.2 ± 3.9 | 1.04 ± 0.18 | 1.04 ± 0.21 | 1.03 ± 0.19 | 1.02 ± 0.18 | 1.04 ± 0.16 |
| HRR_D_P_SAMECENTER | 1299.7 ± 114.5 | 1302.9 ± 169.2 | 1239.0 ± 57.3 | 1227.6 ± 63.7 | 876.5 ± 109.9 | 861.0 ± 61.4 | 1.00 ± 0.16 | 1.05 ± 0.10 | 1.06 ± 0.11 | 1.48 ± 0.23 | 1.51 ± 0.17 |
| HRR_P_D_SAMECENTER | 1315.4 ± 153.7 | 1325.6 ± 89.7 | 1250.2 ± 92.5 | 1250.0 ± 121.8 | 884.7 ± 79.6 | 909.6 ± 46.0 | 0.99 ± 0.13 | 1.05 ± 0.15 | 1.05 ± 0.16 | 1.49 ± 0.22 | 1.45 ± 0.18 |
| HRR_D_D_SAMECENTER | 1641.8 ± 68.1 | 1636.4 ± 95.9 | 1660.0 ± 171.6 | 1708.6 ± 157.6 | 1729.7 ± 89.9 | 1694.2 ± 84.9 | 1.00 ± 0.07 | 0.99 ± 0.11 | 0.96 ± 0.10 | 0.95 ± 0.06 | 0.97 ± 0.06 |
| HRR_F_P_SAMECENTER | 1712.7 ± 113.9 | 1635.6 ± 80.3 | 1651.8 ± 122.9 | 1641.4 ± 117.8 | 1743.9 ± 124.0 | 1747.0 ± 95.0 | 1.05 ± 0.09 | 1.04 ± 0.10 | 1.04 ± 0.10 | 0.98 ± 0.10 | 0.98 ± 0.08 |
| HRR_P_F_SAMECENTER | 1653.3 ± 83.0 | 1600.2 ± 110.1 | 1668.0 ± 155.8 | 1667.3 ± 145.6 | 1732.5 ± 100.7 | 1697.1 ± 76.2 | 1.03 ± 0.09 | 0.99 ± 0.11 | 0.99 ± 0.10 | 0.95 ± 0.07 | 0.97 ± 0.07 |
| HRR_D_F_SAMECENTER | 2312.5 ± 426.8 | 2354.4 ± 164.3 | 2470.3 ± 233.0 | 2651.9 ± 330.2 | 2228.7 ± 208.9 | 2156.6 ± 73.0 | 0.98 ± 0.19 | 0.94 ± 0.19 | 0.87 ± 0.19 | 1.04 ± 0.21 | 1.07 ± 0.20 |
| HRR_F_D_SAMECENTER | 2236.8 ± 196.9 | 2426.6 ± 158.6 | 2491.6 ± 266.0 | 2535.2 ± 286.8 | 2204.6 ± 210.5 | 2154.7 ± 121.2 | 0.92 ± 0.10 | 0.90 ± 0.12 | 0.88 ± 0.13 | 1.01 ± 0.13 | 1.04 ± 0.11 |
| HRR_G_P_SAMECENTER | 2271.9 ± 345.9 | 2321.2 ± 320.0 | 2314.4 ± 235.5 | 2336.2 ± 400.8 | 2013.9 ± 141.2 | 2073.6 ± 123.1 | 0.98 ± 0.20 | 0.98 ± 0.18 | 0.97 ± 0.22 | 1.13 ± 0.19 | 1.10 ± 0.18 |
| HRR_P_G_SAMECENTER | 2128.8 ± 139.1 | 2313.8 ± 136.2 | 2334.7 ± 257.9 | 2430.2 ± 202.6 | 2061.6 ± 101.0 | 2111.3 ± 93.3 | 0.92 ± 0.08 | 0.91 ± 0.12 | 0.88 ± 0.09 | 1.03 ± 0.08 | 1.01 ± 0.08 |
| HRR_D_G_SAMECENTER | 3712.1 ± 347.9 | 4494.3 ± 220.9 | 3668.0 ± 174.7 | 3136.3 ± 211.0 | 3354.1 ± 219.6 | 3288.8 ± 163.2 | 0.83 ± 0.09 | 1.01 ± 0.11 | 1.18 ± 0.14 | 1.11 ± 0.13 | 1.13 ± 0.12 |
| HRR_F_F_SAMECENTER | 3772.6 ± 184.9 | 4644.0 ± 69.3 | 3941.5 ± 226.7 | 3263.7 ± 138.8 | 3346.5 ± 116.3 | 3235.0 ± 35.4 | 0.81 ± 0.04 | 0.96 ± 0.07 | 1.16 ± 0.08 | 1.13 ± 0.07 | 1.17 ± 0.06 |
| HRR_G_D_SAMECENTER | 3545.3 ± 188.2 | 3676.8 ± 170.6 | 3618.9 ± 151.1 | 3150.2 ± 183.4 | 3266.2 ± 170.3 | 3142.1 ± 79.8 | 0.96 ± 0.07 | 0.98 ± 0.07 | 1.13 ± 0.09 | 1.09 ± 0.08 | 1.13 ± 0.07 |
| HRR_H_P_SAMECENTER | 3535.5 ± 162.5 | 4254.8 ± 179.9 | 3417.1 ± 242.1 | 3010.2 ± 134.7 | 2926.1 ± 102.7 | 2882.3 ± 66.6 | 0.83 ± 0.05 | 1.03 ± 0.09 | 1.17 ± 0.08 | 1.21 ± 0.07 | 1.23 ± 0.06 |
| HRR_P_H_SAMECENTER | 3693.7 ± 245.9 | 3442.2 ± 236.9 | 3575.2 ± 117.9 | 2905.4 ± 124.9 | 2975.7 ± 147.4 | 2891.9 ± 147.8 | 1.07 ± 0.10 | 1.03 ± 0.08 | 1.27 ± 0.10 | 1.24 ± 0.10 | 1.28 ± 0.11 |
| HRR_D_H_SAMECENTER | 6090.0 ± 836.6 | 6421.7 ± 679.9 | 6437.8 ± 679.6 | 5007.4 ± 399.9 | 4963.9 ± 191.8 | 4945.1 ± 218.2 | 0.95 ± 0.16 | 0.95 ± 0.16 | 1.22 ± 0.19 | 1.23 ± 0.18 | 1.23 ± 0.18 |
| HRR_F_G_SAMECENTER | 6354.6 ± 627.3 | 6574.3 ± 494.8 | 6613.4 ± 541.0 | 5277.2 ± 310.2 | 5154.5 ± 116.7 | 5049.7 ± 96.5 | 0.97 ± 0.12 | 0.96 ± 0.12 | 1.20 ± 0.14 | 1.23 ± 0.12 | 1.26 ± 0.13 |
| HRR_G_F_SAMECENTER | 6807.0 ± 90.4 | 6851.5 ± 233.1 | 7202.8 ± 318.8 | 5488.5 ± 175.8 | 5228.1 ± 166.0 | 5083.5 ± 83.2 | 0.99 ± 0.04 | 0.95 ± 0.04 | 1.24 ± 0.04 | 1.30 ± 0.04 | 1.34 ± 0.03 |
| HRR_H_D_SAMECENTER | 5883.9 ± 734.0 | 6194.0 ± 562.6 | 6141.2 ± 451.6 | 5024.0 ± 376.9 | 4886.0 ± 134.9 | 4835.3 ± 122.6 | 0.95 ± 0.15 | 0.96 ± 0.14 | 1.17 ± 0.17 | 1.20 ± 0.15 | 1.22 ± 0.15 |
| HRR_I_P_SAMECENTER | 5945.5 ± 311.7 | 6181.6 ± 524.3 | 5839.8 ± 340.7 | 5158.0 ± 83.2 | 4777.8 ± 423.4 | 4558.0 ± 109.9 | 0.96 ± 0.10 | 1.02 ± 0.08 | 1.15 ± 0.06 | 1.24 ± 0.13 | 1.30 ± 0.08 |
| HRR_P_I_SAMECENTER | 6149.4 ± 448.5 | 6033.7 ± 354.7 | 5733.8 ± 235.6 | 5011.0 ± 299.4 | 4679.8 ± 156.3 | 4561.7 ± 116.0 | 1.02 ± 0.10 | 1.07 ± 0.09 | 1.23 ± 0.12 | 1.31 ± 0.11 | 1.35 ± 0.10 |
| HRR_D_I_SAMECENTER | 12580.9 ± 1335.8 | 13015.9 ± 1501.2 | 8874.2 ± 875.3 | 6881.0 ± 521.7 | 7241.7 ± 329.3 | 6699.1 ± 120.7 | 0.97 ± 0.15 | 1.42 ± 0.21 | 1.83 ± 0.24 | 1.74 ± 0.20 | 1.88 ± 0.20 |
| HRR_F_H_SAMECENTER | 12734.0 ± 1300.1 | 13482.5 ± 473.2 | 10096.8 ± 551.0 | 7411.7 ± 220.4 | 7194.9 ± 406.2 | 6949.4 ± 161.8 | 0.94 ± 0.10 | 1.26 ± 0.15 | 1.72 ± 0.18 | 1.77 ± 0.21 | 1.83 ± 0.19 |
| HRR_G_G_SAMECENTER | 12621.8 ± 1216.7 | 12966.9 ± 1059.1 | 8963.2 ± 628.5 | 7015.5 ± 344.5 | 7452.8 ± 189.3 | 7608.9 ± 360.2 | 0.97 ± 0.12 | 1.41 ± 0.17 | 1.80 ± 0.19 | 1.69 ± 0.17 | 1.66 ± 0.18 |
| HRR_H_F_SAMECENTER | 12765.0 ± 345.9 | 13285.9 ± 239.3 | 9757.4 ± 344.1 | 7403.8 ± 434.7 | 7492.5 ± 390.8 | 6955.2 ± 194.6 | 0.96 ± 0.03 | 1.31 ± 0.06 | 1.72 ± 0.11 | 1.70 ± 0.10 | 1.84 ± 0.07 |
| HRR_I_D_SAMECENTER | 12861.5 ± 899.1 | 13084.5 ± 914.1 | 8827.0 ± 414.6 | 6741.0 ± 297.7 | 6929.5 ± 80.7 | 6754.5 ± 137.2 | 0.98 ± 0.10 | 1.46 ± 0.12 | 1.91 ± 0.16 | 1.86 ± 0.13 | 1.90 ± 0.14 |
| HRR_J_P_SAMECENTER | 12242.9 ± 457.1 | 11568.3 ± 1144.1 | 8324.6 ± 658.3 | 6889.7 ± 322.8 | 6623.2 ± 297.8 | 6794.5 ± 279.0 | 1.06 ± 0.11 | 1.47 ± 0.13 | 1.78 ± 0.11 | 1.85 ± 0.11 | 1.80 ± 0.10 |
| HRR_P_J_SAMECENTER | 12223.7 ± 685.8 | 10924.9 ± 974.8 | 8868.6 ± 321.6 | 6423.7 ± 314.5 | 6758.9 ± 112.1 | 6503.4 ± 315.7 | 1.12 ± 0.12 | 1.38 ± 0.09 | 1.90 ± 0.14 | 1.81 ± 0.11 | 1.88 ± 0.14 |
| VRR_P_S | 373.9 ± 78.2 | 320.5 ± 39.9 | 330.9 ± 64.4 | 334.5 ± 47.8 | 378.0 ± 38.8 | 303.5 ± 18.6 | 1.17 ± 0.28 | 1.13 ± 0.32 | 1.12 ± 0.28 | 0.99 ± 0.23 | 1.23 ± 0.27 |
| VRR_S_P | 381.9 ± 68.4 | 335.6 ± 51.0 | 330.9 ± 42.9 | 341.4 ± 66.4 | 377.8 ± 66.1 | 312.1 ± 29.3 | 1.14 ± 0.27 | 1.15 ± 0.26 | 1.12 ± 0.30 | 1.01 ± 0.25 | 1.22 ± 0.25 |
| VRR_D_S | 643.8 ± 102.0 | 613.2 ± 82.2 | 607.5 ± 31.9 | 617.6 ± 78.7 | 667.3 ± 82.4 | 575.3 ± 32.8 | 1.05 ± 0.22 | 1.06 ± 0.18 | 1.04 ± 0.21 | 0.96 ± 0.19 | 1.12 ± 0.19 |
| VRR_P_P | 837.7 ± 78.4 | 789.1 ± 79.3 | 889.2 ± 125.4 | 875.7 ± 140.7 | 805.4 ± 24.4 | 791.7 ± 113.7 | 1.06 ± 0.15 | 0.94 ± 0.16 | 0.96 ± 0.18 | 1.04 ± 0.10 | 1.06 ± 0.18 |
| VRR_S_D | 634.5 ± 90.8 | 601.4 ± 101.2 | 602.6 ± 116.7 | 576.6 ± 36.3 | 665.2 ± 97.9 | 568.2 ± 36.7 | 1.06 ± 0.23 | 1.05 ± 0.25 | 1.10 ± 0.17 | 0.95 ± 0.20 | 1.12 ± 0.18 |
| VRR_D_P | 2086.3 ± 88.6 | 1325.0 ± 93.5 | 1436.6 ± 109.6 | 1368.4 ± 111.0 | 1340.8 ± 159.2 | 1311.1 ± 55.2 | 1.57 ± 0.13 | 1.45 ± 0.13 | 1.52 ± 0.14 | 1.56 ± 0.20 | 1.59 ± 0.10 |
| VRR_F_S | 1135.0 ± 109.7 | 1077.9 ± 102.0 | 974.0 ± 111.1 | 1003.6 ± 173.8 | 1026.3 ± 143.0 | 976.0 ± 138.9 | 1.05 ± 0.14 | 1.17 ± 0.17 | 1.13 ± 0.22 | 1.11 ± 0.19 | 1.16 ± 0.20 |
| VRR_P_D | 1903.7 ± 106.3 | 1316.2 ± 55.8 | 1373.3 ± 96.0 | 1329.1 ± 132.2 | 1340.6 ± 67.4 | 1303.7 ± 97.1 | 1.45 ± 0.10 | 1.39 ± 0.12 | 1.43 ± 0.16 | 1.42 ± 0.11 | 1.46 ± 0.14 |
| VRR_S_F | 1056.5 ± 68.2 | 1037.4 ± 105.9 | 1043.4 ± 228.8 | 974.3 ± 117.5 | 912.6 ± 43.6 | 943.7 ± 76.5 | 1.02 ± 0.12 | 1.01 ± 0.23 | 1.08 ± 0.15 | 1.16 ± 0.09 | 1.12 ± 0.12 |
| VRR_D_D | 8535.4 ± 903.4 | 4919.2 ± 324.0 | 4059.9 ± 724.3 | 3539.0 ± 431.3 | 3345.2 ± 207.6 | 3351.4 ± 196.6 | 1.74 ± 0.22 | 2.10 ± 0.44 | 2.41 ± 0.39 | 2.55 ± 0.31 | 2.55 ± 0.31 |
| VRR_F_P | 6262.1 ± 896.5 | 3019.5 ± 360.6 | 3106.9 ± 769.1 | 2028.2 ± 64.8 | 2040.2 ± 48.1 | 2063.2 ± 74.9 | 2.07 ± 0.39 | 2.02 ± 0.58 | 3.09 ± 0.45 | 3.07 ± 0.45 | 3.04 ± 0.45 |
| VRR_G_S | 2028.7 ± 115.1 | 1868.4 ± 100.1 | 1451.9 ± 39.9 | 1576.0 ± 164.6 | 1449.6 ± 25.5 | 1477.4 ± 46.4 | 1.09 ± 0.08 | 1.40 ± 0.09 | 1.29 ± 0.15 | 1.40 ± 0.08 | 1.37 ± 0.09 |
| VRR_P_F | 5480.1 ± 870.6 | 3024.5 ± 338.2 | 2652.0 ± 192.3 | 2771.1 ± 203.2 | 2745.0 ± 197.1 | 2724.3 ± 240.9 | 1.81 ± 0.35 | 2.07 ± 0.36 | 1.98 ± 0.35 | 2.00 ± 0.35 | 2.01 ± 0.37 |
| VRR_S_G | 2138.0 ± 162.5 | 2037.8 ± 148.5 | 1569.1 ± 44.0 | 1535.6 ± 106.6 | 1495.2 ± 106.0 | 1546.0 ± 91.4 | 1.05 ± 0.11 | 1.36 ± 0.11 | 1.39 ± 0.14 | 1.43 ± 0.15 | 1.38 ± 0.13 |
| VRR_D_F | 17788.4 ± 577.4 | 13465.3 ± 952.9 | 11187.0 ± 160.8 | 10952.9 ± 421.1 | 7391.5 ± 335.3 | 7296.9 ± 191.5 | 1.32 ± 0.10 | 1.59 ± 0.06 | 1.62 ± 0.08 | 2.41 ± 0.13 | 2.44 ± 0.10 |
| VRR_F_D | 21064.5 ± 1494.5 | 11814.2 ± 850.1 | 8653.5 ± 858.8 | 7948.9 ± 279.0 | 5864.3 ± 271.7 | 5586.3 ± 91.2 | 1.78 ± 0.18 | 2.43 ± 0.30 | 2.65 ± 0.21 | 3.59 ± 0.30 | 3.77 ± 0.27 |
| VRR_G_P | 14163.4 ± 1233.5 | 7276.2 ± 273.7 | 6009.7 ± 162.4 | 4211.3 ± 265.7 | 4206.8 ± 153.2 | 4158.5 ± 92.2 | 1.95 ± 0.18 | 2.36 ± 0.21 | 3.36 ± 0.36 | 3.37 ± 0.32 | 3.41 ± 0.31 |
| VRR_H_S | 4066.3 ± 499.3 | 3476.1 ± 183.0 | 2453.2 ± 116.3 | 2470.8 ± 119.5 | 2636.1 ± 163.6 | 2585.7 ± 177.0 | 1.17 ± 0.16 | 1.66 ± 0.22 | 1.65 ± 0.22 | 1.54 ± 0.21 | 1.57 ± 0.22 |
| VRR_P_G | 10485.6 ± 980.6 | 7107.0 ± 639.9 | 7018.1 ± 326.8 | 4990.5 ± 244.2 | 4531.5 ± 104.3 | 4515.9 ± 136.4 | 1.48 ± 0.19 | 1.49 ± 0.16 | 2.10 ± 0.22 | 2.31 ± 0.22 | 2.32 ± 0.23 |
| VRR_S_H | 4518.0 ± 746.9 | 3691.2 ± 193.3 | 2416.8 ± 56.8 | 2499.2 ± 83.4 | 2650.8 ± 94.2 | 2578.5 ± 84.9 | 1.22 ± 0.21 | 1.87 ± 0.31 | 1.81 ± 0.30 | 1.70 ± 0.29 | 1.75 ± 0.30 |
| VRR_D_G | 38021.0 ± 2159.9 | 24170.8 ± 578.8 | 24354.1 ± 1629.8 | 23874.2 ± 826.3 | 17274.6 ± 525.1 | 17194.6 ± 252.1 | 1.57 ± 0.10 | 1.56 ± 0.14 | 1.59 ± 0.11 | 2.20 ± 0.14 | 2.21 ± 0.13 |
| VRR_F_F | 42911.6 ± 2613.3 | 31401.8 ± 914.0 | 20991.6 ± 971.4 | 24241.3 ± 571.4 | 14887.8 ± 575.9 | 14952.4 ± 748.8 | 1.37 ± 0.09 | 2.04 ± 0.16 | 1.77 ± 0.12 | 2.88 ± 0.21 | 2.87 ± 0.23 |
| VRR_G_D | 38956.4 ± 3831.7 | 22676.4 ± 1276.5 | 17652.5 ± 797.5 | 16818.9 ± 595.6 | 12720.0 ± 621.4 | 12489.4 ± 407.8 | 1.72 ± 0.19 | 2.21 ± 0.24 | 2.32 ± 0.24 | 3.06 ± 0.34 | 3.12 ± 0.32 |
| VRR_H_P | 26843.3 ± 1159.3 | 12420.1 ± 1299.7 | 11259.3 ± 287.8 | 8714.6 ± 746.8 | 6761.0 ± 211.9 | 6593.4 ± 142.9 | 2.16 ± 0.24 | 2.38 ± 0.12 | 3.08 ± 0.30 | 3.97 ± 0.21 | 4.07 ± 0.20 |
| VRR_I_S | 7555.2 ± 608.1 | 7003.2 ± 577.2 | 4190.4 ± 228.3 | 4215.7 ± 210.0 | 4141.2 ± 144.1 | 4169.7 ± 78.3 | 1.08 ± 0.12 | 1.80 ± 0.18 | 1.79 ± 0.17 | 1.82 ± 0.16 | 1.81 ± 0.15 |
| VRR_P_H | 20936.3 ± 2165.0 | 11965.6 ± 1439.4 | 11555.8 ± 492.8 | 10265.8 ± 980.3 | 8126.0 ± 191.8 | 8004.9 ± 254.7 | 1.75 ± 0.28 | 1.81 ± 0.20 | 2.04 ± 0.29 | 2.58 ± 0.27 | 2.62 ± 0.28 |
| VRR_S_I | 7284.8 ± 233.9 | 6688.8 ± 533.4 | 4238.0 ± 325.7 | 4031.5 ± 95.8 | 4001.9 ± 123.6 | 4025.2 ± 146.2 | 1.09 ± 0.09 | 1.72 ± 0.14 | 1.81 ± 0.07 | 1.82 ± 0.08 | 1.81 ± 0.09 |
| VRR_D_H | 62846.9 ± 919.2 | 38064.8 ± 1178.8 | 36206.8 ± 1469.8 | 34038.5 ± 1766.6 | 27406.3 ± 652.5 | 27444.6 ± 831.3 | 1.65 ± 0.06 | 1.74 ± 0.07 | 1.85 ± 0.10 | 2.29 ± 0.06 | 2.29 ± 0.08 |
| VRR_F_G | 87583.3 ± 574.6 | 64668.1 ± 514.4 | 39737.5 ± 1948.5 | 33093.3 ± 1259.8 | 24462.0 ± 628.7 | 23869.6 ± 1008.5 | 1.35 ± 0.01 | 2.20 ± 0.11 | 2.65 ± 0.10 | 3.58 ± 0.09 | 3.67 ± 0.16 |
| VRR_G_F | 93812.7 ± 1280.3 | 54111.7 ± 2676.0 | 34255.2 ± 731.0 | 28161.0 ± 1320.1 | 18796.1 ± 297.0 | 19250.3 ± 1208.6 | 1.73 ± 0.09 | 2.74 ± 0.07 | 3.33 ± 0.16 | 4.99 ± 0.10 | 4.87 ± 0.31 |
| VRR_H_D | 83697.8 ± 1703.1 | 36163.7 ± 620.8 | 22192.6 ± 823.4 | 24372.8 ± 948.9 | 17590.8 ± 586.7 | 17540.2 ± 453.3 | 2.31 ± 0.06 | 3.77 ± 0.16 | 3.43 ± 0.15 | 4.76 ± 0.19 | 4.77 ± 0.16 |
| VRR_I_P | 54538.8 ± 982.9 | 20904.2 ± 1378.5 | 20205.7 ± 1051.7 | 15259.9 ± 1019.4 | 13370.5 ± 493.0 | 13148.1 ± 559.8 | 2.61 ± 0.18 | 2.70 ± 0.15 | 3.57 ± 0.25 | 4.08 ± 0.17 | 4.15 ± 0.19 |
| VRR_J_S | 12818.2 ± 1060.3 | 12987.0 ± 297.6 | 8799.8 ± 307.3 | 7123.0 ± 162.8 | 7159.3 ± 155.9 | 7034.8 ± 157.4 | 0.99 ± 0.08 | 1.46 ± 0.13 | 1.80 ± 0.15 | 1.79 ± 0.15 | 1.82 ± 0.16 |
| VRR_P_I | 32946.5 ± 1816.4 | 21430.6 ± 1685.4 | 20481.9 ± 1913.8 | 17461.4 ± 690.0 | 14836.2 ± 188.1 | 14743.3 ± 544.5 | 1.54 ± 0.15 | 1.61 ± 0.17 | 1.89 ± 0.13 | 2.22 ± 0.13 | 2.23 ± 0.15 |
| VRR_S_J | 13274.9 ± 564.5 | 12042.4 ± 443.4 | 8853.9 ± 466.0 | 6965.1 ± 184.4 | 6963.5 ± 178.0 | 6837.4 ± 63.9 | 1.10 ± 0.06 | 1.50 ± 0.10 | 1.91 ± 0.10 | 1.91 ± 0.09 | 1.94 ± 0.08 |
| VRR_D_I | 107608.2 ± 13316.9 | 54312.7 ± 1607.5 | 53182.7 ± 3761.2 | 43787.4 ± 2587.4 | 37115.7 ± 1041.2 | 35994.1 ± 1377.2 | 1.98 ± 0.25 | 2.02 ± 0.29 | 2.46 ± 0.34 | 2.90 ± 0.37 | 2.99 ± 0.39 |
| VRR_F_H | 143576.1 ± 2881.3 | 92318.3 ± 1064.7 | 68975.4 ± 13372.0 | 54875.3 ± 3168.8 | 45080.2 ± 2419.7 | 44342.6 ± 2386.1 | 1.56 ± 0.04 | 2.08 ± 0.41 | 2.62 ± 0.16 | 3.18 ± 0.18 | 3.24 ± 0.19 |
| VRR_G_G | 172900.2 ± 1046.5 | 123008.3 ± 20562.8 | 52984.7 ± 3011.3 | 50174.2 ± 2792.8 | 35809.0 ± 2717.5 | 38340.8 ± 2910.3 | 1.41 ± 0.24 | 3.26 ± 0.19 | 3.45 ± 0.19 | 4.83 ± 0.37 | 4.51 ± 0.34 |
| VRR_H_F | 175263.1 ± 1963.1 | 80993.3 ± 385.3 | 43939.9 ± 3157.2 | 39482.9 ± 1841.2 | 31284.5 ± 464.9 | 30327.4 ± 1089.7 | 2.16 ± 0.03 | 3.99 ± 0.29 | 4.44 ± 0.21 | 5.60 ± 0.10 | 5.78 ± 0.22 |
| VRR_I_D | 144823.5 ± 2082.9 | 52592.0 ± 2007.0 | 31771.1 ± 822.2 | 30855.4 ± 695.0 | 22326.3 ± 603.1 | 22862.8 ± 865.9 | 2.75 ± 0.11 | 4.56 ± 0.13 | 4.69 ± 0.13 | 6.49 ± 0.20 | 6.33 ± 0.26 |
| VRR_J_P | 88932.8 ± 10805.5 | 31887.5 ± 750.6 | 27385.9 ± 710.9 | 23081.2 ± 409.6 | 17774.4 ± 282.3 | 17780.6 ± 328.3 | 2.79 ± 0.35 | 3.25 ± 0.40 | 3.85 ± 0.47 | 5.00 ± 0.61 | 5.00 ± 0.61 |
| VRR_K_S | 20818.6 ± 1220.4 | 20999.6 ± 1418.7 | 13133.3 ± 252.7 | 10696.8 ± 588.6 | 10405.8 ± 326.0 | 10418.7 ± 220.2 | 0.99 ± 0.09 | 1.59 ± 0.10 | 1.95 ± 0.16 | 2.00 ± 0.13 | 2.00 ± 0.12 |
| VRR_P_J | 57189.3 ± 253.2 | 32374.2 ± 874.6 | 30354.1 ± 1269.3 | 27134.6 ± 1251.8 | 22857.4 ± 3505.8 | 21268.7 ± 451.9 | 1.77 ± 0.05 | 1.88 ± 0.08 | 2.11 ± 0.10 | 2.50 ± 0.38 | 2.69 ± 0.06 |
| VRR_S_K | 20923.7 ± 796.9 | 20029.7 ± 400.3 | 12386.3 ± 650.9 | 10869.8 ± 291.6 | 10109.2 ± 343.2 | 10042.0 ± 269.2 | 1.04 ± 0.04 | 1.69 ± 0.11 | 1.92 ± 0.09 | 2.07 ± 0.11 | 2.08 ± 0.10 |
| VRR_P_S_SAMECENTER | 339.4 ± 41.1 | 357.6 ± 52.6 | 322.9 ± 41.6 | 330.4 ± 61.5 | 331.2 ± 67.4 | 302.5 ± 15.3 | 0.95 ± 0.18 | 1.05 ± 0.19 | 1.03 ± 0.23 | 1.02 ± 0.24 | 1.12 ± 0.15 |
| VRR_S_P_SAMECENTER | 358.9 ± 64.8 | 354.3 ± 57.5 | 327.1 ± 48.8 | 332.8 ± 58.6 | 326.5 ± 46.2 | 310.4 ± 9.8 | 1.01 ± 0.25 | 1.10 ± 0.26 | 1.08 ± 0.27 | 1.10 ± 0.25 | 1.16 ± 0.21 |
| VRR_D_S_SAMECENTER | 615.8 ± 38.4 | 632.9 ± 40.1 | 636.8 ± 72.5 | 610.8 ± 45.2 | 639.1 ± 75.8 | 592.1 ± 23.8 | 0.97 ± 0.09 | 0.97 ± 0.13 | 1.01 ± 0.10 | 0.96 ± 0.13 | 1.04 ± 0.08 |
| VRR_P_P_SAMECENTER | 832.5 ± 80.4 | 862.1 ± 174.6 | 813.7 ± 136.5 | 823.7 ± 124.0 | 865.5 ± 123.8 | 749.3 ± 58.3 | 0.97 ± 0.22 | 1.02 ± 0.20 | 1.01 ± 0.18 | 0.96 ± 0.17 | 1.11 ± 0.14 |
| VRR_S_D_SAMECENTER | 668.5 ± 79.1 | 652.4 ± 75.1 | 641.5 ± 105.7 | 650.7 ± 89.3 | 644.6 ± 84.5 | 606.7 ± 38.2 | 1.02 ± 0.17 | 1.04 ± 0.21 | 1.03 ± 0.19 | 1.04 ± 0.18 | 1.10 ± 0.15 |
| VRR_D_P_SAMECENTER | 1351.9 ± 200.2 | 1188.5 ± 166.0 | 1339.3 ± 117.6 | 1290.5 ± 140.0 | 1448.8 ± 37.9 | 1321.0 ± 45.0 | 1.14 ± 0.23 | 1.01 ± 0.17 | 1.05 ± 0.19 | 0.93 ± 0.14 | 1.02 ± 0.16 |
| VRR_F_S_SAMECENTER | 1190.6 ± 136.7 | 1171.5 ± 191.9 | 1151.3 ± 101.7 | 1135.9 ± 104.6 | 1152.7 ± 122.9 | 1111.2 ± 101.8 | 1.02 ± 0.20 | 1.03 ± 0.15 | 1.05 ± 0.15 | 1.03 ± 0.16 | 1.07 ± 0.16 |
| VRR_P_D_SAMECENTER | 1323.0 ± 111.4 | 1163.5 ± 127.2 | 1255.5 ± 136.2 | 1243.5 ± 132.8 | 1489.1 ± 160.1 | 1403.4 ± 76.8 | 1.14 ± 0.16 | 1.05 ± 0.14 | 1.06 ± 0.14 | 0.89 ± 0.12 | 0.94 ± 0.09 |
| VRR_S_F_SAMECENTER | 1208.0 ± 153.7 | 1199.6 ± 174.9 | 1165.2 ± 52.7 | 1184.0 ± 139.7 | 1196.2 ± 164.6 | 1135.0 ± 115.7 | 1.01 ± 0.19 | 1.04 ± 0.14 | 1.02 ± 0.18 | 1.01 ± 0.19 | 1.06 ± 0.17 |
| VRR_D_D_SAMECENTER | 1778.0 ± 138.3 | 1916.9 ± 239.5 | 1988.3 ± 209.6 | 2060.8 ± 304.6 | 2181.4 ± 174.3 | 2245.8 ± 84.8 | 0.93 ± 0.14 | 0.89 ± 0.12 | 0.86 ± 0.14 | 0.82 ± 0.09 | 0.79 ± 0.07 |
| VRR_F_P_SAMECENTER | 1476.0 ± 93.9 | 1535.8 ± 62.6 | 1643.8 ± 163.8 | 1656.3 ± 136.1 | 1761.2 ± 75.9 | 1553.0 ± 99.7 | 0.96 ± 0.07 | 0.90 ± 0.11 | 0.89 ± 0.09 | 0.84 ± 0.06 | 0.95 ± 0.09 |
| VRR_G_S_SAMECENTER | 1526.6 ± 113.6 | 1315.9 ± 111.0 | 1502.6 ± 99.9 | 1505.8 ± 175.0 | 1541.7 ± 158.2 | 1506.8 ± 116.1 | 1.16 ± 0.13 | 1.02 ± 0.10 | 1.01 ± 0.14 | 0.99 ± 0.13 | 1.01 ± 0.11 |
| VRR_P_F_SAMECENTER | 1575.5 ± 160.5 | 1729.3 ± 217.6 | 1784.5 ± 309.3 | 1774.7 ± 294.7 | 1918.9 ± 259.7 | 1668.3 ± 272.1 | 0.91 ± 0.15 | 0.88 ± 0.18 | 0.89 ± 0.17 | 0.82 ± 0.14 | 0.94 ± 0.18 |
| VRR_S_G_SAMECENTER | 1497.8 ± 126.2 | 1157.3 ± 51.8 | 1484.3 ± 111.9 | 1488.1 ± 136.1 | 1535.3 ± 163.6 | 1444.5 ± 92.3 | 1.29 ± 0.12 | 1.01 ± 0.11 | 1.01 ± 0.13 | 0.98 ± 0.13 | 1.04 ± 0.11 |
| VRR_D_F_SAMECENTER | 4398.7 ± 394.6 | 4255.2 ± 226.7 | 4036.1 ± 402.6 | 4292.3 ± 384.3 | 3179.1 ± 223.4 | 3191.7 ± 133.0 | 1.03 ± 0.11 | 1.09 ± 0.15 | 1.02 ± 0.13 | 1.38 ± 0.16 | 1.38 ± 0.14 |
| VRR_F_D_SAMECENTER | 3688.7 ± 154.7 | 3892.8 ± 267.2 | 3663.4 ± 340.9 | 4109.0 ± 277.0 | 3278.8 ± 213.8 | 3260.3 ± 149.5 | 0.95 ± 0.08 | 1.01 ± 0.10 | 0.90 ± 0.07 | 1.12 ± 0.09 | 1.13 ± 0.07 |
| VRR_G_P_SAMECENTER | 2922.0 ± 353.2 | 2839.8 ± 297.9 | 2936.1 ± 261.3 | 2875.4 ± 237.4 | 2451.7 ± 125.3 | 2561.1 ± 390.6 | 1.03 ± 0.16 | 1.00 ± 0.15 | 1.02 ± 0.15 | 1.19 ± 0.16 | 1.14 ± 0.22 |
| VRR_H_S_SAMECENTER | 1960.5 ± 217.4 | 2055.4 ± 164.5 | 2162.8 ± 236.7 | 2175.8 ± 282.7 | 1810.6 ± 167.4 | 2129.5 ± 266.7 | 0.95 ± 0.13 | 0.91 ± 0.14 | 0.90 ± 0.15 | 1.08 ± 0.16 | 0.92 ± 0.15 |
| VRR_P_G_SAMECENTER | 2679.7 ± 94.7 | 2687.9 ± 383.5 | 2471.0 ± 187.2 | 2655.7 ± 125.8 | 2422.4 ± 134.1 | 2309.0 ± 163.1 | 1.00 ± 0.15 | 1.08 ± 0.09 | 1.01 ± 0.06 | 1.11 ± 0.07 | 1.16 ± 0.09 |
| VRR_S_H_SAMECENTER | 1893.1 ± 292.2 | 2118.2 ± 191.2 | 2117.3 ± 196.4 | 2138.8 ± 242.5 | 1841.3 ± 174.8 | 2083.9 ± 258.0 | 0.89 ± 0.16 | 0.89 ± 0.16 | 0.89 ± 0.17 | 1.03 ± 0.19 | 0.91 ± 0.18 |
| VRR_D_G_SAMECENTER | 10028.5 ± 139.4 | 9872.3 ± 384.9 | 10038.6 ± 489.0 | 8304.7 ± 493.1 | 7086.1 ± 308.8 | 7086.5 ± 231.1 | 1.02 ± 0.04 | 1.00 ± 0.05 | 1.21 ± 0.07 | 1.42 ± 0.06 | 1.42 ± 0.05 |
| VRR_F_F_SAMECENTER | 11751.2 ± 354.2 | 11080.4 ± 381.4 | 11374.9 ± 628.7 | 10463.4 ± 303.2 | 7452.7 ± 514.9 | 7336.8 ± 330.3 | 1.06 ± 0.05 | 1.03 ± 0.07 | 1.12 ± 0.05 | 1.58 ± 0.12 | 1.60 ± 0.09 |
| VRR_G_D_SAMECENTER | 9118.1 ± 522.8 | 9521.8 ± 462.7 | 9761.4 ± 624.9 | 8538.6 ± 334.6 | 7431.9 ± 649.9 | 7321.0 ± 682.0 | 0.96 ± 0.07 | 0.93 ± 0.08 | 1.07 ± 0.07 | 1.23 ± 0.13 | 1.25 ± 0.14 |
| VRR_H_P_SAMECENTER | 6691.6 ± 430.0 | 6914.7 ± 236.0 | 6740.6 ± 439.1 | 5306.4 ± 606.8 | 3625.5 ± 153.4 | 3585.6 ± 104.3 | 0.97 ± 0.07 | 0.99 ± 0.09 | 1.26 ± 0.17 | 1.85 ± 0.14 | 1.87 ± 0.13 |
| VRR_I_S_SAMECENTER | 2586.7 ± 119.3 | 2638.8 ± 292.8 | 2856.8 ± 306.9 | 2323.4 ± 249.3 | 2230.6 ± 238.1 | 2235.1 ± 234.4 | 0.98 ± 0.12 | 0.91 ± 0.11 | 1.11 ± 0.13 | 1.16 ± 0.13 | 1.16 ± 0.13 |
| VRR_P_H_SAMECENTER | 7024.0 ± 644.6 | 6098.3 ± 339.9 | 6804.8 ± 321.7 | 4753.4 ± 224.9 | 3782.7 ± 222.4 | 3751.2 ± 185.5 | 1.15 ± 0.12 | 1.03 ± 0.11 | 1.48 ± 0.15 | 1.86 ± 0.20 | 1.87 ± 0.20 |
| VRR_S_I_SAMECENTER | 2630.6 ± 210.6 | 2825.7 ± 268.2 | 3109.4 ± 284.3 | 2456.3 ± 282.9 | 2367.2 ± 276.0 | 2447.3 ± 247.7 | 0.93 ± 0.12 | 0.85 ± 0.10 | 1.07 ± 0.15 | 1.11 ± 0.16 | 1.07 ± 0.14 |
| VRR_D_H_SAMECENTER | 15986.9 ± 338.5 | 15861.4 ± 415.0 | 16421.9 ± 441.0 | 16338.5 ± 382.4 | 10344.8 ± 499.7 | 10040.1 ± 531.7 | 1.01 ± 0.03 | 0.97 ± 0.03 | 0.98 ± 0.03 | 1.55 ± 0.08 | 1.59 ± 0.09 |
| VRR_F_G_SAMECENTER | 16898.1 ± 816.0 | 16784.4 ± 238.9 | 17184.4 ± 633.7 | 16697.2 ± 209.4 | 8013.4 ± 253.6 | 8242.4 ± 453.8 | 1.01 ± 0.05 | 0.98 ± 0.06 | 1.01 ± 0.05 | 2.11 ± 0.12 | 2.05 ± 0.15 |
| VRR_G_F_SAMECENTER | 17128.1 ± 420.9 | 16778.3 ± 1098.4 | 17452.8 ± 656.0 | 17430.1 ± 447.8 | 8225.7 ± 324.0 | 8829.8 ± 442.2 | 1.02 ± 0.07 | 0.98 ± 0.04 | 0.98 ± 0.03 | 2.08 ± 0.10 | 1.94 ± 0.11 |
| VRR_H_D_SAMECENTER | 15680.5 ± 427.2 | 15380.4 ± 364.7 | 15354.0 ± 519.7 | 16096.1 ± 383.8 | 11279.3 ± 447.0 | 10299.2 ± 598.9 | 1.02 ± 0.04 | 1.02 ± 0.04 | 0.97 ± 0.04 | 1.39 ± 0.07 | 1.52 ± 0.10 |
| VRR_I_P_SAMECENTER | 11528.6 ± 502.8 | 10647.9 ± 812.4 | 11822.5 ± 271.4 | 11871.1 ± 398.8 | 8946.7 ± 350.3 | 8843.5 ± 649.8 | 1.08 ± 0.10 | 0.98 ± 0.05 | 0.97 ± 0.05 | 1.29 ± 0.08 | 1.30 ± 0.11 |
| VRR_J_S_SAMECENTER | 5821.2 ± 295.0 | 5930.6 ± 265.5 | 6090.8 ± 433.5 | 4625.6 ± 238.8 | 4406.8 ± 145.5 | 4243.1 ± 158.7 | 0.98 ± 0.07 | 0.96 ± 0.08 | 1.26 ± 0.09 | 1.32 ± 0.08 | 1.37 ± 0.09 |
| VRR_P_I_SAMECENTER | 11473.6 ± 235.3 | 12321.0 ± 401.7 | 12599.1 ± 298.9 | 11614.5 ± 250.5 | 8605.3 ± 409.7 | 8539.5 ± 583.4 | 0.93 ± 0.04 | 0.91 ± 0.03 | 0.99 ± 0.03 | 1.33 ± 0.07 | 1.34 ± 0.10 |
| VRR_S_J_SAMECENTER | 5823.2 ± 417.1 | 5696.2 ± 149.1 | 5563.8 ± 489.4 | 4221.6 ± 169.6 | 4360.3 ± 161.7 | 4331.8 ± 247.5 | 1.02 ± 0.08 | 1.05 ± 0.12 | 1.38 ± 0.11 | 1.34 ± 0.11 | 1.34 ± 0.12 |
| VRR_D_I_SAMECENTER | 23260.2 ± 1059.6 | 23355.6 ± 669.8 | 22989.5 ± 405.6 | 21938.0 ± 788.7 | 12747.2 ± 812.3 | 12892.9 ± 934.2 | 1.00 ± 0.05 | 1.01 ± 0.05 | 1.06 ± 0.06 | 1.82 ± 0.14 | 1.80 ± 0.15 |
| VRR_F_H_SAMECENTER | 25391.2 ± 1195.9 | 25412.7 ± 470.6 | 25159.3 ± 1205.8 | 24588.4 ± 696.5 | 13689.6 ± 596.9 | 13345.7 ± 480.1 | 1.00 ± 0.05 | 1.01 ± 0.07 | 1.03 ± 0.06 | 1.85 ± 0.12 | 1.90 ± 0.11 |
| VRR_G_G_SAMECENTER | 26126.3 ± 537.7 | 25423.4 ± 922.7 | 25907.8 ± 1345.4 | 24049.6 ± 484.2 | 15077.7 ± 539.5 | 14218.0 ± 787.1 | 1.03 ± 0.04 | 1.01 ± 0.06 | 1.09 ± 0.03 | 1.73 ± 0.07 | 1.84 ± 0.11 |
| VRR_H_F_SAMECENTER | 25697.3 ± 837.7 | 25383.8 ± 661.9 | 25694.3 ± 857.9 | 23762.0 ± 432.7 | 13756.5 ± 696.0 | 14530.6 ± 905.5 | 1.01 ± 0.04 | 1.00 ± 0.05 | 1.08 ± 0.04 | 1.87 ± 0.11 | 1.77 ± 0.12 |
| VRR_I_D_SAMECENTER | 23881.2 ± 441.1 | 22703.5 ± 491.5 | 23448.0 ± 586.6 | 21859.3 ± 521.2 | 12073.6 ± 1110.5 | 11429.9 ± 300.1 | 1.05 ± 0.03 | 1.02 ± 0.03 | 1.09 ± 0.03 | 1.98 ± 0.19 | 2.09 ± 0.07 |
| VRR_J_P_SAMECENTER | 19826.4 ± 534.7 | 18420.4 ± 515.3 | 18525.4 ± 584.7 | 17050.9 ± 341.2 | 12595.5 ± 381.9 | 12380.0 ± 581.3 | 1.08 ± 0.04 | 1.07 ± 0.04 | 1.16 ± 0.04 | 1.57 ± 0.06 | 1.60 ± 0.09 |
| VRR_K_S_SAMECENTER | 11784.9 ± 923.3 | 11039.2 ± 952.1 | 7908.0 ± 378.4 | 5899.6 ± 418.9 | 6068.3 ± 239.8 | 6362.5 ± 303.4 | 1.07 ± 0.12 | 1.49 ± 0.14 | 2.00 ± 0.21 | 1.94 ± 0.17 | 1.85 ± 0.17 |
| VRR_P_J_SAMECENTER | 20476.5 ± 358.1 | 19345.8 ± 827.2 | 19438.7 ± 735.6 | 17337.6 ± 835.5 | 12492.2 ± 393.6 | 12578.1 ± 574.2 | 1.06 ± 0.05 | 1.05 ± 0.04 | 1.18 ± 0.06 | 1.64 ± 0.06 | 1.63 ± 0.08 |
| VRR_S_K_SAMECENTER | 11667.5 ± 523.1 | 11141.2 ± 621.5 | 7888.5 ± 378.1 | 6023.7 ± 561.9 | 5982.9 ± 164.4 | 6246.9 ± 425.1 | 1.05 ± 0.07 | 1.48 ± 0.10 | 1.94 ± 0.20 | 1.95 ± 0.10 | 1.87 ± 0.15 |

