## cxx: g++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  points: 128000  repeats: 3

Times: mean ± sample standard deviation over 3 repeats, us for 128000 grid points (1000 kernel calls of 128 points).

Precision: median (max) relative standard deviation of the timings over all kernels

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| orig | 2.42% (23.1%) | 2.22% (15.8%) | 2.74% (26.3%) | 1.91% (20.9%) | 2.29% (12.2%) | 3.77% (28.0%) |
| ng1 | 2.42% (44.4%) | 1.83% (21.8%) | 2.86% (16.6%) | 1.78% (16.5%) | 1.87% (17.0%) | 3.95% (31.9%) |
| ng_alg | 1.88% (18.6%) | 1.88% (15.9%) | 3.21% (18.6%) | 1.84% (32.6%) | 2.15% (24.6%) | 4.78% (30.0%) |
| ng_untiled | 1.77% (65.0%) | 1.91% (38.4%) | 3.62% (24.0%) | 1.71% (70.5%) | 1.93% (45.3%) | 3.89% (27.2%) |
| ng_greedy | 2.10% (23.7%) | 2.31% (14.9%) | 3.14% (20.0%) | 1.93% (69.0%) | 1.46% (43.7%) | 3.43% (16.4%) |
| ng | 2.19% (16.5%) | 2.16% (39.5%) | 3.16% (61.3%) | 2.05% (23.8%) | 1.63% (33.4%) | 3.19% (32.4%) |

### ng1 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.49 [0.94 .. 3.94] | 1.50 [0.96 .. 3.98] | 1.42 [0.82 .. 3.73] | 1.67 [0.94 .. 4.63] | 1.60 [0.96 .. 4.48] | 1.49 [0.92 .. 3.99] |
| VRR same-center | 1.01 [0.92 .. 1.20] | 1.00 [0.95 .. 1.05] | 0.99 [0.90 .. 1.09] | 1.06 [1.00 .. 1.25] | 1.00 [0.91 .. 1.10] | 0.97 [0.78 .. 1.15] |
| HRR | 1.05 [0.93 .. 1.32] | 1.04 [0.94 .. 1.26] | 1.01 [0.91 .. 1.21] | 1.15 [0.94 .. 1.66] | 1.12 [0.96 .. 1.47] | 1.03 [0.95 .. 1.16] |
| HRR same-center | 1.01 [0.79 .. 1.23] | 0.99 [0.83 .. 1.09] | 0.97 [0.80 .. 1.18] | 1.02 [0.93 .. 1.14] | 1.01 [0.95 .. 1.07] | 0.96 [0.86 .. 1.04] |
| all | 1.15 [0.79 .. 3.94] | 1.14 [0.83 .. 3.98] | 1.11 [0.80 .. 3.73] | 1.23 [0.93 .. 4.63] | 1.18 [0.91 .. 4.48] | 1.12 [0.78 .. 3.99] |

#### ng1 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 0.96 | 1.03 | 1.09 | 1.15 | 1.39 | 1.37 | 1.48 | 1.77 | 1.99 |
| VRR | double n=2 | 1.01 | 1.08 | 1.09 | 1.17 | 1.36 | 1.38 | 1.49 | 1.79 | 2.00 |
| VRR | double n=10 | 0.99 | 0.97 | 1.07 | 1.05 | 1.30 | 1.30 | 1.38 | 1.67 | 1.95 |
| VRR | float n=1 | 0.98 | 1.07 | 1.06 | 1.18 | 1.36 | 1.52 | 1.78 | 2.21 | 2.34 |
| VRR | float n=2 | 1.02 | 1.08 | 1.09 | 1.17 | 1.33 | 1.48 | 1.69 | 2.04 | 2.18 |
| VRR | float n=10 | 0.98 | 0.99 | 1.06 | 1.08 | 1.34 | 1.46 | 1.55 | 1.79 | 1.96 |
| VRR same-center | double n=1 | 0.96 | 0.99 | 0.99 | 1.12 | 1.00 | 1.02 | 1.01 | 0.98 | 0.99 |
| VRR same-center | double n=2 | 1.00 | 1.01 | 0.99 | 1.00 | 1.02 | 0.99 | 0.99 | 0.98 | 0.99 |
| VRR same-center | double n=10 | 0.96 | 0.91 | 0.98 | 0.99 | 1.01 | 0.98 | 1.00 | 1.01 | 0.99 |
| VRR same-center | float n=1 | 1.02 | 1.01 | 1.05 | 1.12 | 1.03 | 1.12 | 1.05 | 1.03 | 1.04 |
| VRR same-center | float n=2 | 1.00 | 1.00 | 1.03 | 0.99 | 1.02 | 1.02 | 0.98 | 1.00 | 0.99 |
| VRR same-center | float n=10 | 1.00 | 0.98 | 1.00 | 0.91 | 0.95 | 1.00 | 0.93 | 1.03 | 0.98 |
| HRR | double n=1 |  |  | 1.08 | 0.99 | 1.12 | 1.00 | 0.97 | 1.05 | 1.14 |
| HRR | double n=2 |  |  | 1.10 | 1.04 | 1.15 | 0.98 | 0.98 | 1.04 | 1.09 |
| HRR | double n=10 |  |  | 1.04 | 0.99 | 1.14 | 1.02 | 1.00 | 0.98 | 0.99 |
| HRR | float n=1 |  |  | 1.23 | 1.03 | 1.14 | 1.00 | 1.05 | 1.21 | 1.30 |
| HRR | float n=2 |  |  | 1.19 | 1.03 | 1.13 | 0.97 | 1.05 | 1.17 | 1.24 |
| HRR | float n=10 |  |  | 1.12 | 1.00 | 1.07 | 0.99 | 1.00 | 1.04 | 1.06 |
| HRR same-center | double n=1 |  |  | 0.95 | 1.20 | 0.98 | 1.03 | 1.02 | 1.02 | 0.94 |
| HRR same-center | double n=2 |  |  | 1.01 | 1.08 | 0.95 | 1.01 | 1.02 | 1.01 | 0.94 |
| HRR same-center | double n=10 |  |  | 0.96 | 0.99 | 0.96 | 1.00 | 1.09 | 1.03 | 0.84 |
| HRR same-center | float n=1 |  |  | 1.00 | 1.05 | 1.04 | 0.99 | 1.01 | 0.98 | 1.07 |
| HRR same-center | float n=2 |  |  | 1.02 | 1.02 | 1.03 | 1.02 | 1.00 | 0.98 | 1.00 |
| HRR same-center | float n=10 |  |  | 1.00 | 1.02 | 1.01 | 0.98 | 0.98 | 0.96 | 0.89 |

### ng_alg vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.98 [0.95 .. 5.32] | 1.97 [1.02 .. 4.84] | 1.78 [0.96 .. 4.32] | 2.33 [0.94 .. 7.61] | 2.24 [1.02 .. 7.47] | 1.99 [0.97 .. 6.29] |
| VRR same-center | 1.03 [0.93 .. 1.30] | 1.01 [0.93 .. 1.22] | 0.99 [0.83 .. 1.26] | 1.06 [0.97 .. 1.29] | 1.01 [0.91 .. 1.26] | 0.97 [0.75 .. 1.12] |
| HRR | 1.20 [0.97 .. 1.47] | 1.25 [1.02 .. 1.49] | 1.22 [1.00 .. 1.45] | 1.40 [1.04 .. 2.02] | 1.44 [1.06 .. 1.95] | 1.29 [0.98 .. 1.55] |
| HRR same-center | 1.03 [0.90 .. 1.22] | 1.02 [0.95 .. 1.12] | 1.03 [0.95 .. 1.16] | 1.03 [0.91 .. 1.28] | 1.03 [0.97 .. 1.22] | 0.99 [0.86 .. 1.21] |
| all | 1.30 [0.90 .. 5.32] | 1.29 [0.93 .. 4.84] | 1.24 [0.83 .. 4.32] | 1.42 [0.91 .. 7.61] | 1.39 [0.91 .. 7.47] | 1.28 [0.75 .. 6.29] |

#### ng_alg vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 0.95 | 1.04 | 1.10 | 1.28 | 1.76 | 1.88 | 1.98 | 2.52 | 3.27 |
| VRR | double n=2 | 1.02 | 1.07 | 1.09 | 1.28 | 1.66 | 1.85 | 2.05 | 2.61 | 3.07 |
| VRR | double n=10 | 0.96 | 0.99 | 1.08 | 1.13 | 1.59 | 1.63 | 1.80 | 2.34 | 2.79 |
| VRR | float n=1 | 0.94 | 1.06 | 1.08 | 1.28 | 1.68 | 2.07 | 2.50 | 3.49 | 4.43 |
| VRR | float n=2 | 1.02 | 1.06 | 1.10 | 1.26 | 1.65 | 1.99 | 2.43 | 3.32 | 4.03 |
| VRR | float n=10 | 1.01 | 1.00 | 1.03 | 1.08 | 1.58 | 1.84 | 2.10 | 2.80 | 3.47 |
| VRR same-center | double n=1 | 0.94 | 1.00 | 0.97 | 1.13 | 1.02 | 1.03 | 1.01 | 0.99 | 1.06 |
| VRR same-center | double n=2 | 1.00 | 1.00 | 1.00 | 1.01 | 1.04 | 1.00 | 0.99 | 0.98 | 1.03 |
| VRR same-center | double n=10 | 0.92 | 0.89 | 1.07 | 0.95 | 0.99 | 0.96 | 1.00 | 0.98 | 1.04 |
| VRR same-center | float n=1 | 0.97 | 0.98 | 1.06 | 1.08 | 1.06 | 1.11 | 1.03 | 1.04 | 1.08 |
| VRR same-center | float n=2 | 1.02 | 1.02 | 1.02 | 0.98 | 1.03 | 1.01 | 0.98 | 1.00 | 1.04 |
| VRR same-center | float n=10 | 1.01 | 0.97 | 0.94 | 0.85 | 0.96 | 1.01 | 0.89 | 1.02 | 1.03 |
| HRR | double n=1 |  |  | 1.06 | 1.04 | 1.26 | 1.19 | 1.13 | 1.19 | 1.34 |
| HRR | double n=2 |  |  | 1.09 | 1.07 | 1.37 | 1.19 | 1.18 | 1.25 | 1.36 |
| HRR | double n=10 |  |  | 1.15 | 1.03 | 1.27 | 1.32 | 1.18 | 1.17 | 1.26 |
| HRR | float n=1 |  |  | 1.15 | 1.06 | 1.26 | 1.26 | 1.33 | 1.51 | 1.66 |
| HRR | float n=2 |  |  | 1.18 | 1.09 | 1.35 | 1.28 | 1.37 | 1.54 | 1.70 |
| HRR | float n=10 |  |  | 1.10 | 0.99 | 1.23 | 1.26 | 1.27 | 1.34 | 1.45 |
| HRR same-center | double n=1 |  |  | 0.93 | 1.18 | 0.97 | 1.03 | 1.05 | 1.04 | 1.01 |
| HRR same-center | double n=2 |  |  | 0.96 | 1.09 | 0.96 | 1.01 | 1.01 | 1.03 | 1.04 |
| HRR same-center | double n=10 |  |  | 1.10 | 0.97 | 0.97 | 0.98 | 1.02 | 1.04 | 1.07 |
| HRR same-center | float n=1 |  |  | 1.01 | 1.06 | 1.02 | 0.99 | 1.00 | 0.99 | 1.13 |
| HRR same-center | float n=2 |  |  | 1.02 | 1.01 | 1.00 | 1.02 | 0.99 | 0.98 | 1.15 |
| HRR same-center | float n=10 |  |  | 0.93 | 0.99 | 0.94 | 0.92 | 0.94 | 0.95 | 1.13 |

### ng_untiled vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.33 [0.95 .. 9.28] | 2.28 [1.02 .. 8.53] | 2.00 [0.97 .. 6.58] | 2.40 [0.99 .. 7.78] | 2.36 [1.03 .. 7.79] | 2.16 [1.00 .. 6.81] |
| VRR same-center | 1.05 [0.89 .. 1.51] | 1.01 [0.82 .. 1.41] | 1.03 [0.84 .. 1.28] | 1.09 [0.89 .. 1.51] | 1.03 [0.88 .. 1.43] | 1.02 [0.83 .. 1.33] |
| HRR | 1.33 [1.03 .. 1.68] | 1.40 [1.06 .. 1.73] | 1.36 [1.06 .. 1.55] | 1.43 [1.01 .. 2.12] | 1.49 [1.08 .. 2.02] | 1.41 [1.02 .. 1.70] |
| HRR same-center | 1.06 [0.94 .. 1.23] | 1.05 [0.96 .. 1.21] | 1.07 [0.95 .. 1.24] | 1.10 [0.91 .. 1.35] | 1.09 [0.98 .. 1.31] | 1.09 [0.91 .. 1.27] |
| all | 1.41 [0.89 .. 9.28] | 1.39 [0.82 .. 8.53] | 1.34 [0.84 .. 6.58] | 1.47 [0.89 .. 7.78] | 1.44 [0.88 .. 7.79] | 1.39 [0.83 .. 6.81] |

#### ng_untiled vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.01 | 0.98 | 1.08 | 1.29 | 1.85 | 2.12 | 2.52 | 3.47 | 4.18 |
| VRR | double n=2 | 1.02 | 1.07 | 1.10 | 1.27 | 1.77 | 2.05 | 2.50 | 3.43 | 3.90 |
| VRR | double n=10 | 1.06 | 0.99 | 1.09 | 1.11 | 1.76 | 1.78 | 1.99 | 2.79 | 3.42 |
| VRR | float n=1 | 0.99 | 1.08 | 1.11 | 1.28 | 1.78 | 2.17 | 2.46 | 3.68 | 4.59 |
| VRR | float n=2 | 1.06 | 1.07 | 1.11 | 1.26 | 1.74 | 2.11 | 2.49 | 3.66 | 4.34 |
| VRR | float n=10 | 1.00 | 1.17 | 1.16 | 1.16 | 1.69 | 1.99 | 2.28 | 3.07 | 3.68 |
| VRR same-center | double n=1 | 1.02 | 1.00 | 0.97 | 1.14 | 1.03 | 1.04 | 1.02 | 1.05 | 1.11 |
| VRR same-center | double n=2 | 0.97 | 1.01 | 1.00 | 1.01 | 1.04 | 0.98 | 0.98 | 0.98 | 1.06 |
| VRR same-center | double n=10 | 1.03 | 0.92 | 1.07 | 0.97 | 1.00 | 0.98 | 1.12 | 1.05 | 1.01 |
| VRR same-center | float n=1 | 0.99 | 0.99 | 1.05 | 1.07 | 1.07 | 1.08 | 1.10 | 1.14 | 1.13 |
| VRR same-center | float n=2 | 1.04 | 1.03 | 1.02 | 0.97 | 1.04 | 0.96 | 1.03 | 1.05 | 1.09 |
| VRR same-center | float n=10 | 1.01 | 1.09 | 1.05 | 0.91 | 0.99 | 0.96 | 1.03 | 1.05 | 1.08 |
| HRR | double n=1 |  |  | 1.09 | 1.04 | 1.24 | 1.18 | 1.26 | 1.42 | 1.58 |
| HRR | double n=2 |  |  | 1.13 | 1.08 | 1.34 | 1.25 | 1.36 | 1.49 | 1.65 |
| HRR | double n=10 |  |  | 1.19 | 1.07 | 1.31 | 1.51 | 1.34 | 1.32 | 1.49 |
| HRR | float n=1 |  |  | 1.18 | 1.05 | 1.26 | 1.18 | 1.38 | 1.62 | 1.75 |
| HRR | float n=2 |  |  | 1.19 | 1.10 | 1.34 | 1.25 | 1.48 | 1.65 | 1.80 |
| HRR | float n=10 |  |  | 1.22 | 1.05 | 1.28 | 1.42 | 1.52 | 1.44 | 1.51 |
| HRR same-center | double n=1 |  |  | 0.95 | 1.19 | 1.01 | 1.03 | 1.05 | 1.07 | 1.06 |
| HRR same-center | double n=2 |  |  | 0.98 | 1.08 | 0.98 | 1.01 | 1.04 | 1.07 | 1.10 |
| HRR same-center | double n=10 |  |  | 1.06 | 0.97 | 0.97 | 0.99 | 1.19 | 1.10 | 1.08 |
| HRR same-center | float n=1 |  |  | 1.00 | 1.06 | 1.01 | 0.99 | 1.03 | 1.11 | 1.26 |
| HRR same-center | float n=2 |  |  | 1.01 | 1.02 | 1.00 | 1.02 | 1.01 | 1.09 | 1.27 |
| HRR same-center | float n=10 |  |  | 1.02 | 1.06 | 0.98 | 0.98 | 1.08 | 1.11 | 1.24 |

### ng_greedy vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.37 [0.97 .. 9.32] | 2.27 [0.92 .. 8.60] | 2.38 [1.03 .. 7.99] | 2.39 [0.92 .. 8.44] | 2.33 [0.94 .. 8.26] | 2.38 [0.98 .. 9.09] |
| VRR same-center | 1.00 [0.67 .. 1.53] | 0.97 [0.80 .. 1.42] | 1.68 [0.97 .. 3.50] | 1.05 [0.70 .. 1.54] | 1.00 [0.84 .. 1.45] | 1.24 [0.80 .. 1.99] |
| HRR | 1.59 [1.08 .. 2.23] | 1.63 [1.08 .. 2.19] | 1.98 [1.07 .. 2.58] | 1.68 [1.09 .. 3.06] | 1.68 [1.09 .. 2.53] | 1.73 [0.88 .. 2.50] |
| HRR same-center | 1.08 [0.87 .. 1.29] | 1.11 [0.93 .. 1.23] | 1.28 [1.04 .. 1.59] | 1.11 [0.87 .. 1.56] | 1.15 [0.88 .. 1.52] | 1.13 [0.91 .. 1.40] |
| all | 1.45 [0.67 .. 9.32] | 1.43 [0.80 .. 8.60] | 1.83 [0.97 .. 7.99] | 1.50 [0.70 .. 8.44] | 1.47 [0.84 .. 8.26] | 1.59 [0.80 .. 9.09] |

#### ng_greedy vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.06 | 0.99 | 1.02 | 1.30 | 1.83 | 2.16 | 2.53 | 3.49 | 4.47 |
| VRR | double n=2 | 1.02 | 1.01 | 0.96 | 1.23 | 1.77 | 2.06 | 2.51 | 3.40 | 4.14 |
| VRR | double n=10 | 1.06 | 1.04 | 1.15 | 1.19 | 1.87 | 2.32 | 2.53 | 3.44 | 4.31 |
| VRR | float n=1 | 1.02 | 1.03 | 1.00 | 1.26 | 1.78 | 2.20 | 2.66 | 3.44 | 4.65 |
| VRR | float n=2 | 1.04 | 1.01 | 0.97 | 1.22 | 1.73 | 2.15 | 2.62 | 3.51 | 4.33 |
| VRR | float n=10 | 0.98 | 1.12 | 1.09 | 1.19 | 1.78 | 2.12 | 2.60 | 3.60 | 4.53 |
| VRR same-center | double n=1 | 1.07 | 0.99 | 0.90 | 0.97 | 0.84 | 0.95 | 1.02 | 1.06 | 1.12 |
| VRR same-center | double n=2 | 0.99 | 0.99 | 0.93 | 0.94 | 0.89 | 0.92 | 0.98 | 0.98 | 1.06 |
| VRR same-center | double n=10 | 1.11 | 0.99 | 1.05 | 1.10 | 1.26 | 1.58 | 1.99 | 2.33 | 2.26 |
| VRR same-center | float n=1 | 1.04 | 1.04 | 0.97 | 0.92 | 0.88 | 1.00 | 1.10 | 1.16 | 1.13 |
| VRR same-center | float n=2 | 1.02 | 1.02 | 0.95 | 0.89 | 0.87 | 0.93 | 1.04 | 1.07 | 1.10 |
| VRR same-center | float n=10 | 1.00 | 1.12 | 1.06 | 0.91 | 0.93 | 1.10 | 1.26 | 1.52 | 1.62 |
| HRR | double n=1 |  |  | 1.08 | 1.14 | 1.57 | 1.47 | 1.45 | 1.76 | 1.92 |
| HRR | double n=2 |  |  | 1.08 | 1.15 | 1.68 | 1.54 | 1.60 | 1.78 | 1.85 |
| HRR | double n=10 |  |  | 1.14 | 1.09 | 1.51 | 2.16 | 2.30 | 2.12 | 2.30 |
| HRR | float n=1 |  |  | 1.11 | 1.12 | 1.46 | 1.48 | 1.55 | 1.89 | 2.19 |
| HRR | float n=2 |  |  | 1.09 | 1.13 | 1.53 | 1.59 | 1.70 | 1.85 | 1.98 |
| HRR | float n=10 |  |  | 1.02 | 0.91 | 1.33 | 1.61 | 1.86 | 1.97 | 2.20 |
| HRR same-center | double n=1 |  |  | 0.90 | 1.22 | 1.10 | 1.08 | 1.03 | 1.13 | 1.04 |
| HRR same-center | double n=2 |  |  | 0.96 | 1.23 | 1.14 | 1.13 | 1.04 | 1.14 | 1.09 |
| HRR same-center | double n=10 |  |  | 1.08 | 1.10 | 1.20 | 1.13 | 1.27 | 1.33 | 1.45 |
| HRR same-center | float n=1 |  |  | 0.89 | 0.94 | 1.02 | 1.07 | 1.10 | 1.10 | 1.31 |
| HRR same-center | float n=2 |  |  | 0.88 | 1.09 | 1.06 | 1.13 | 1.07 | 1.13 | 1.34 |
| HRR same-center | float n=10 |  |  | 0.96 | 1.19 | 1.08 | 0.97 | 1.04 | 1.13 | 1.36 |

### ng vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.39 [1.03 .. 9.35] | 2.31 [1.03 .. 8.62] | 2.29 [0.94 .. 8.82] | 2.44 [0.99 .. 8.36] | 2.38 [1.03 .. 8.18] | 2.37 [0.97 .. 9.16] |
| VRR same-center | 1.06 [0.91 .. 1.53] | 1.01 [0.82 .. 1.42] | 1.66 [0.98 .. 3.51] | 1.10 [0.92 .. 1.54] | 1.04 [0.92 .. 1.45] | 1.25 [0.80 .. 2.09] |
| HRR | 1.58 [1.06 .. 2.23] | 1.62 [1.08 .. 2.20] | 1.98 [1.10 .. 2.61] | 1.67 [1.10 .. 3.05] | 1.67 [1.09 .. 2.53] | 1.74 [0.94 .. 2.46] |
| HRR same-center | 1.08 [0.87 .. 1.29] | 1.11 [0.93 .. 1.25] | 1.29 [1.09 .. 1.57] | 1.10 [0.86 .. 1.52] | 1.14 [0.85 .. 1.49] | 1.16 [0.95 .. 1.40] |
| all | 1.48 [0.87 .. 9.35] | 1.45 [0.82 .. 8.62] | 1.81 [0.94 .. 8.82] | 1.52 [0.86 .. 8.36] | 1.50 [0.85 .. 8.18] | 1.60 [0.80 .. 9.16] |

#### ng vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.08 | 1.03 | 1.10 | 1.29 | 1.84 | 2.15 | 2.53 | 3.48 | 4.57 |
| VRR | double n=2 | 1.03 | 1.07 | 1.09 | 1.27 | 1.79 | 2.06 | 2.43 | 3.43 | 4.19 |
| VRR | double n=10 | 1.04 | 0.98 | 1.04 | 1.09 | 1.80 | 2.29 | 2.51 | 3.10 | 4.47 |
| VRR | float n=1 | 1.06 | 1.06 | 1.10 | 1.26 | 1.79 | 2.19 | 2.66 | 3.68 | 4.64 |
| VRR | float n=2 | 1.05 | 1.07 | 1.09 | 1.25 | 1.74 | 2.14 | 2.61 | 3.67 | 4.33 |
| VRR | float n=10 | 0.97 | 1.22 | 1.14 | 1.11 | 1.68 | 2.14 | 2.61 | 3.60 | 4.48 |
| VRR same-center | double n=1 | 1.06 | 0.98 | 1.01 | 1.17 | 1.03 | 1.04 | 1.02 | 1.07 | 1.12 |
| VRR same-center | double n=2 | 1.00 | 0.99 | 1.00 | 1.02 | 1.07 | 0.98 | 0.98 | 0.99 | 1.06 |
| VRR same-center | double n=10 | 1.13 | 1.00 | 1.03 | 1.07 | 1.12 | 1.58 | 1.97 | 2.34 | 2.26 |
| VRR same-center | float n=1 | 1.06 | 1.05 | 1.07 | 1.10 | 1.02 | 1.08 | 1.10 | 1.16 | 1.13 |
| VRR same-center | float n=2 | 0.99 | 1.00 | 1.03 | 0.99 | 1.06 | 0.99 | 1.04 | 1.07 | 1.10 |
| VRR same-center | float n=10 | 1.00 | 1.12 | 1.09 | 0.90 | 0.95 | 1.15 | 1.27 | 1.55 | 1.61 |
| HRR | double n=1 |  |  | 1.06 | 1.13 | 1.52 | 1.46 | 1.45 | 1.76 | 1.89 |
| HRR | double n=2 |  |  | 1.08 | 1.14 | 1.64 | 1.54 | 1.58 | 1.80 | 1.82 |
| HRR | double n=10 |  |  | 1.16 | 1.14 | 1.49 | 2.16 | 2.30 | 2.11 | 2.32 |
| HRR | float n=1 |  |  | 1.10 | 1.14 | 1.40 | 1.51 | 1.55 | 1.88 | 2.15 |
| HRR | float n=2 |  |  | 1.09 | 1.12 | 1.49 | 1.60 | 1.71 | 1.81 | 1.95 |
| HRR | float n=10 |  |  | 1.08 | 0.98 | 1.29 | 1.66 | 1.88 | 1.98 | 2.18 |
| HRR same-center | double n=1 |  |  | 0.95 | 1.24 | 1.11 | 1.09 | 1.02 | 1.12 | 1.04 |
| HRR same-center | double n=2 |  |  | 0.98 | 1.24 | 1.13 | 1.14 | 1.03 | 1.15 | 1.09 |
| HRR same-center | double n=10 |  |  | 1.11 | 1.16 | 1.24 | 1.15 | 1.27 | 1.35 | 1.45 |
| HRR same-center | float n=1 |  |  | 0.90 | 0.94 | 1.04 | 1.06 | 1.10 | 1.08 | 1.28 |
| HRR same-center | float n=2 |  |  | 0.85 | 1.10 | 1.07 | 1.13 | 1.08 | 1.11 | 1.32 |
| HRR same-center | float n=10 |  |  | 0.96 | 1.29 | 1.10 | 1.01 | 1.05 | 1.15 | 1.36 |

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
| HRR_P_P | ng_untiled, ng1, ng_greedy, ng_alg, ng (1.09x) | ng_untiled, ng1 (1.13x) | ng_untiled, ng (1.19x) | ng1 (1.23x) | ng_untiled, ng1, ng_alg (1.19x) | ng_untiled (1.22x) |
| HRR_D_P | ng_greedy, ng (1.17x) | ng_greedy, ng (1.15x) | ng, ng_greedy (1.10x) | ng, ng_greedy (1.12x) | ng, ng_greedy (1.12x) | ng_untiled, orig, ng1 (1.02x) |
| HRR_P_D | ng_greedy, ng (1.12x) | ng_greedy, ng (1.15x) | ng (1.18x) | ng, ng_greedy (1.16x) | ng_greedy, ng, ng_alg, ng_untiled (1.16x) | ng_untiled (1.08x) |
| HRR_D_D | ng_greedy, ng (1.83x) | ng_greedy, ng (1.91x) | ng, ng_greedy (1.74x) | ng_greedy (1.73x) | ng_greedy, ng (1.86x) | ng_greedy, ng (1.57x) |
| HRR_F_P | ng_greedy (1.46x) | ng_greedy (1.59x) | ng_greedy, ng (1.39x) | ng_greedy (1.35x) | ng_greedy, ng (1.38x) | ng_greedy (1.20x) |
| HRR_P_F | ng_greedy (1.44x) | ng_greedy, ng (1.55x) | ng_greedy (1.41x) | ng_greedy (1.34x) | ng_greedy (1.41x) | ng, ng_greedy, ng_untiled, ng_alg (1.25x) |
| HRR_D_F | ng, ng_greedy (1.40x) | ng, ng_greedy (1.51x) | ng_greedy, ng (2.49x) | ng (1.46x) | ng (1.62x) | ng (1.71x) |
| HRR_F_D | ng, ng_greedy (1.42x) | ng_greedy, ng (1.50x) | ng_greedy, ng (2.44x) | ng_greedy, ng (1.44x) | ng, ng_greedy (1.54x) | ng, ng_greedy (1.69x) |
| HRR_G_P | ng_greedy, ng (1.51x) | ng_greedy, ng (1.57x) | ng, ng_greedy (1.91x) | ng, ng_greedy (1.64x) | ng, ng_greedy (1.66x) | ng, ng_greedy (1.60x) |
| HRR_P_G | ng_greedy, ng (1.56x) | ng_greedy, ng (1.57x) | ng, ng_greedy (1.94x) | ng, ng_greedy (1.54x) | ng_greedy, ng (1.59x) | ng (1.63x) |
| HRR_D_G | ng_greedy, ng (1.35x) | ng, ng_greedy (1.50x) | ng, ng_greedy (2.23x) | ng, ng_greedy (1.50x) | ng, ng_greedy (1.68x) | ng, ng_greedy (2.05x) |
| HRR_F_F | ng_greedy, ng (1.40x) | ng_greedy, ng (1.56x) | ng, ng_greedy (2.11x) | ng, ng_greedy (1.55x) | ng, ng_greedy (1.74x) | ng, ng_greedy (1.70x) |
| HRR_G_D | ng, ng_greedy (1.35x) | ng_greedy, ng (1.55x) | ng, ng_greedy (2.23x) | ng, ng_greedy (1.47x) | ng_greedy, ng (1.66x) | ng, ng_greedy (1.96x) |
| HRR_H_P | ng, ng_greedy (1.53x) | ng_greedy (1.66x) | ng_greedy, ng (2.44x) | ng_greedy, ng (1.72x) | ng, ng_greedy (1.75x) | ng_greedy, ng (1.84x) |
| HRR_P_H | ng_greedy, ng (1.67x) | ng_greedy, ng (1.75x) | ng_greedy, ng (2.58x) | ng_greedy, ng (1.57x) | ng_greedy, ng (1.72x) | ng, ng_greedy (1.89x) |
| HRR_D_H | ng, ng_greedy (1.58x) | ng, ng_greedy (1.62x) | ng, ng_greedy (2.01x) | ng_greedy (1.56x) | ng_greedy, ng (1.52x) | ng, ng_greedy (1.81x) |
| HRR_F_G | ng_greedy, ng (2.04x) | ng (1.95x) | ng, ng_greedy (2.24x) | ng_greedy, ng (2.12x) | ng_greedy, ng (1.92x) | ng_greedy, ng (2.00x) |
| HRR_G_F | ng, ng_greedy (2.13x) | ng, ng_greedy (2.20x) | ng_greedy (2.42x) | ng_greedy, ng (2.71x) | ng, ng_greedy (2.30x) | ng_greedy, ng (2.11x) |
| HRR_H_D | ng, ng_greedy (1.57x) | ng_greedy, ng (1.55x) | ng_greedy (1.97x) | ng_greedy, ng (1.51x) | ng, ng_greedy (1.56x) | ng, ng_greedy (1.78x) |
| HRR_I_P | ng_untiled, ng, ng_greedy (1.50x) | ng, ng_greedy (1.71x) | ng (2.07x) | ng_greedy, ng (1.84x) | ng, ng_greedy (1.98x) | ng, ng_greedy (2.15x) |
| HRR_P_I | ng_greedy, ng (1.87x) | ng_greedy, ng (1.88x) | ng, ng_greedy (2.18x) | ng, ng_greedy (1.86x) | ng_greedy (1.93x) | ng_greedy, ng (2.13x) |
| HRR_D_I | ng_greedy, ng (2.23x) | ng, ng_greedy (2.06x) | ng (2.25x) | ng_greedy (2.57x) | ng_greedy (2.23x) | ng_greedy (2.15x) |
| HRR_F_H | ng, ng_greedy (1.97x) | ng_greedy (1.91x) | ng, ng_greedy (2.57x) | ng_greedy, ng (2.39x) | ng (2.02x) | ng_greedy (2.50x) |
| HRR_G_G | ng_greedy, ng (1.76x) | ng (1.78x) | ng, ng_greedy (2.61x) | ng_greedy, ng (1.86x) | ng (1.76x) | ng (2.46x) |
| HRR_H_F | ng_greedy (1.90x) | ng_greedy (1.90x) | ng, ng_greedy (2.51x) | ng, ng_greedy (2.33x) | ng_greedy, ng (1.97x) | ng (2.40x) |
| HRR_I_D | ng, ng_greedy (2.15x) | ng (2.06x) | ng (2.34x) | ng_greedy, ng (3.06x) | ng, ng_greedy (2.53x) | ng_greedy, ng (2.28x) |
| HRR_J_P | ng, ng_greedy (1.64x) | ng_greedy, ng (1.70x) | ng_greedy (2.14x) | ng_greedy, ng (1.84x) | ng_greedy, ng (1.83x) | ng (1.96x) |
| HRR_P_J | ng_greedy, ng (1.88x) | ng_greedy, ng (1.87x) | ng_greedy, ng (2.06x) | ng, ng_greedy (1.66x) | ng_greedy, ng (1.87x) | ng, ng_greedy (2.06x) |
| HRR_P_P_SAMECENTER | orig (1.00x) | ng1, orig, ng_untiled, ng (1.01x) | ng, ng_alg, ng_greedy (1.11x) | ng_alg, ng_untiled, orig, ng1 (1.01x) | ng1, ng_alg, ng_untiled, orig (1.02x) | ng_untiled, orig, ng1 (1.02x) |
| HRR_D_P_SAMECENTER | ng, ng1 (1.19x) | ng, ng_greedy (1.25x) | ng (1.20x) | ng_alg, ng_untiled, ng1 (1.06x) | ng_greedy, ng (1.11x) | ng (1.31x) |
| HRR_P_D_SAMECENTER | ng_greedy, ng (1.29x) | ng, ng_greedy (1.23x) | ng_greedy (1.16x) | ng_untiled, ng_alg, ng1 (1.08x) | ng, ng_greedy (1.09x) | ng (1.28x) |
| HRR_D_D_SAMECENTER | ng, ng_greedy (1.14x) | ng, ng_greedy (1.11x) | ng_greedy, ng (1.17x) | ng1, ng_alg, ng_untiled, ng (1.06x) | ng, ng_greedy, ng1 (1.06x) | ng, ng_greedy (1.12x) |
| HRR_F_P_SAMECENTER | ng, ng_greedy (1.08x) | ng, ng_greedy (1.20x) | ng (1.39x) | ng, ng1, ng_greedy (1.07x) | ng, ng_greedy (1.09x) | ng_greedy, ng, ng1 (1.05x) |
| HRR_P_F_SAMECENTER | ng, ng_greedy (1.11x) | ng_greedy (1.15x) | ng_greedy, ng (1.20x) | ng1, ng, orig, ng_greedy, ng_alg, ng_untiled (1.01x) | ng, ng_greedy (1.07x) | ng (1.12x) |
| HRR_D_F_SAMECENTER | ng1 (1.03x) | ng, ng_greedy (1.09x) | ng, ng_greedy (1.09x) | ng, ng_greedy (1.14x) | ng_greedy, ng (1.15x) | ng, ng_greedy, ng_untiled (1.08x) |
| HRR_F_D_SAMECENTER | ng1, ng_alg, ng_untiled, ng (1.05x) | ng, ng_greedy (1.10x) | ng (1.11x) | ng_greedy, ng (1.13x) | ng, ng_greedy (1.15x) | ng (1.03x) |
| HRR_G_P_SAMECENTER | ng, ng_greedy (1.23x) | ng, ng_greedy (1.21x) | ng (1.28x) | ng_greedy, ng, orig, ng_untiled (1.01x) | ng, ng_greedy (1.16x) | orig, ng1 (1.00x) |
| HRR_P_G_SAMECENTER | ng, ng_greedy (1.20x) | ng, ng_greedy (1.18x) | ng_greedy, ng (1.14x) | ng_greedy, orig, ng (1.00x) | ng_greedy, ng (1.08x) | orig, ng1 (1.00x) |
| HRR_D_G_SAMECENTER | ng_alg, ng_untiled (1.05x) | ng_untiled, ng_greedy, ng, ng1, ng_alg (1.04x) | ng_greedy, ng (1.34x) | ng, ng_greedy (1.07x) | ng, ng_greedy (1.06x) | ng_untiled, ng_greedy, ng (1.04x) |
| HRR_F_F_SAMECENTER | ng_alg (1.06x) | ng_alg, ng_untiled, ng1, ng_greedy, ng (1.04x) | ng_greedy, ng (1.21x) | ng, ng_greedy, ng_untiled, ng_alg (1.04x) | ng, ng_greedy (1.05x) | ng, ng_greedy, ng_untiled (1.06x) |
| HRR_G_D_SAMECENTER | ng1, ng_greedy, ng_untiled, ng_alg, orig, ng (1.02x) | ng_greedy, ng, ng_untiled, ng1 (1.04x) | ng, ng_greedy (1.31x) | ng, ng_greedy (1.13x) | ng, ng_greedy (1.07x) | ng, ng_untiled, ng_greedy (1.04x) |
| HRR_H_P_SAMECENTER | ng_untiled (1.08x) | ng_greedy, ng, ng_untiled (1.08x) | ng_greedy, ng (1.27x) | ng_greedy, ng (1.17x) | ng_greedy, ng (1.11x) | ng_untiled (1.14x) |
| HRR_P_H_SAMECENTER | ng_alg, ng_untiled, ng_greedy (1.10x) | ng_untiled, ng_greedy, ng, ng_alg (1.04x) | ng_greedy, ng, ng_untiled (1.26x) | ng_greedy, ng (1.10x) | ng_greedy, ng (1.10x) | ng_untiled (1.13x) |
| HRR_D_H_SAMECENTER | ng_greedy, ng, ng_untiled (1.08x) | ng_greedy, ng, ng_untiled (1.13x) | ng, ng_greedy (1.34x) | ng, ng_greedy, ng_untiled (1.10x) | ng, ng_greedy (1.14x) | ng, ng_greedy (1.16x) |
| HRR_F_G_SAMECENTER | ng, ng_greedy (1.09x) | ng, ng_greedy (1.12x) | ng, ng_greedy (1.29x) | ng_untiled (1.11x) | ng_untiled (1.07x) | ng_untiled, ng (1.15x) |
| HRR_G_F_SAMECENTER | ng, ng_greedy, ng_untiled (1.07x) | ng_greedy, ng (1.10x) | ng_greedy, ng (1.30x) | ng_untiled (1.12x) | ng_untiled (1.11x) | ng_untiled, ng_greedy, ng (1.11x) |
| HRR_H_D_SAMECENTER | ng_greedy, ng (1.11x) | ng, ng_greedy (1.13x) | ng_greedy, ng (1.39x) | ng, ng_greedy, ng_untiled (1.11x) | ng_greedy, ng (1.16x) | ng_greedy, ng, ng_untiled (1.20x) |
| HRR_I_P_SAMECENTER | ng_greedy, ng (1.16x) | ng, ng_greedy (1.18x) | ng, ng_greedy (1.38x) | ng_greedy, ng (1.29x) | ng_greedy, ng (1.26x) | ng, ng_greedy (1.16x) |
| HRR_P_I_SAMECENTER | ng_greedy, ng (1.26x) | ng_greedy, ng (1.22x) | ng, ng_greedy (1.40x) | ng, ng_greedy (1.36x) | ng, ng_greedy (1.29x) | ng (1.20x) |
| HRR_D_I_SAMECENTER | ng_greedy, ng, ng_untiled (1.11x) | ng_greedy, ng (1.17x) | ng_greedy, ng (1.49x) | ng_untiled (1.21x) | ng_untiled, ng, ng_greedy (1.25x) | ng_greedy, ng (1.38x) |
| HRR_F_H_SAMECENTER | orig (1.00x) | orig, ng_untiled (1.00x) | ng, ng_greedy (1.32x) | ng, ng_greedy (1.52x) | ng, ng_greedy (1.49x) | ng, ng_greedy (1.37x) |
| HRR_G_G_SAMECENTER | orig, ng_untiled (1.00x) | ng_untiled, orig (1.02x) | ng, ng_greedy (1.38x) | ng_greedy (1.56x) | ng_greedy (1.52x) | ng_greedy, ng (1.36x) |
| HRR_H_F_SAMECENTER | ng_untiled, orig, ng_greedy, ng (1.01x) | ng_untiled, ng (1.06x) | ng_greedy, ng (1.46x) | ng, ng_greedy (1.52x) | ng_greedy, ng (1.48x) | ng_greedy, ng (1.40x) |
| HRR_I_D_SAMECENTER | ng, ng_greedy, ng_untiled (1.11x) | ng_greedy, ng, ng_untiled (1.16x) | ng_greedy, ng (1.52x) | ng_untiled (1.23x) | ng_untiled, ng (1.24x) | ng (1.34x) |
| HRR_J_P_SAMECENTER | ng, ng_greedy, ng_untiled (1.19x) | ng, ng_greedy (1.24x) | ng_greedy, ng (1.59x) | ng_greedy, ng, ng_untiled (1.21x) | ng_greedy, ng, ng_untiled (1.26x) | ng_greedy, ng (1.38x) |
| HRR_P_J_SAMECENTER | ng_untiled, ng, ng_greedy (1.20x) | ng_untiled, ng_greedy (1.21x) | ng, ng_greedy (1.47x) | ng_greedy, ng_untiled, ng (1.19x) | ng, ng_greedy, ng_untiled (1.28x) | ng, ng_greedy (1.40x) |
| VRR_S_S | ng, ng_greedy (1.08x) | ng, ng_alg, ng_greedy, ng_untiled, ng1 (1.03x) | ng_greedy, ng_untiled, ng (1.06x) | ng (1.06x) | ng_untiled, ng, ng_greedy (1.06x) | ng_alg, orig, ng_untiled (1.01x) |
| VRR_P_S | ng_alg, ng1, ng (1.05x) | ng1, ng_untiled, ng, ng_alg (1.08x) | ng_greedy (1.05x) | ng_untiled, ng, ng1, ng_alg (1.11x) | ng, ng1, ng_untiled, ng_alg (1.09x) | ng (1.20x) |
| VRR_S_P | ng_alg, ng, ng1 (1.03x) | ng1, ng_untiled, ng_alg, ng (1.07x) | ng_greedy, orig (1.03x) | ng1, ng_untiled, ng_alg, ng (1.05x) | ng1, ng, ng_untiled, ng_alg (1.07x) | ng (1.24x) |
| VRR_D_S | ng1, ng, ng_untiled, ng_alg (1.06x) | ng_untiled, ng, ng_alg (1.04x) | ng_greedy (1.12x) | ng_untiled (1.06x) | ng_untiled, ng1, ng, ng_alg (1.03x) | ng, ng_untiled (1.15x) |
| VRR_P_P | ng1 (1.26x) | ng1, ng_untiled, ng_alg, ng (1.23x) | ng1 (1.31x) | ng (1.30x) | ng_untiled, ng_alg, ng, ng1 (1.25x) | ng_untiled, ng (1.23x) |
| VRR_S_D | ng_alg, ng (1.07x) | ng_untiled, ng_alg, ng, ng1 (1.05x) | ng_alg, ng1, ng_untiled (1.16x) | ng, ng_alg, ng_untiled (1.04x) | ng_alg, ng_untiled, ng1, ng (1.05x) | ng_untiled (1.13x) |
| VRR_D_P | ng_greedy, ng (1.56x) | ng_alg, ng, ng_untiled (1.49x) | ng (1.17x) | ng_alg, ng_untiled, ng (1.56x) | ng_alg, ng_untiled, ng (1.48x) | ng, ng_untiled, ng_greedy (1.28x) |
| VRR_F_S | ng_alg, ng_untiled, ng, ng_greedy (1.13x) | ng_untiled, ng, ng_greedy, ng_alg (1.13x) | ng_alg, ng_greedy (1.25x) | ng_alg, ng_untiled, ng_greedy, ng (1.15x) | ng_untiled, ng, ng_alg, ng_greedy (1.17x) | ng_greedy (1.14x) |
| VRR_P_D | ng_untiled, ng, ng_greedy, ng_alg (1.44x) | ng_alg, ng1, ng_untiled, ng (1.39x) | ng_greedy (1.20x) | ng_untiled, ng_alg, ng1, ng_greedy, ng (1.35x) | ng_untiled, ng_alg, ng1, ng (1.32x) | ng_greedy, ng1 (1.20x) |
| VRR_S_F | ng_greedy, ng_untiled, ng, ng_alg (1.14x) | ng_greedy, ng_untiled, ng, ng_alg (1.16x) | ng_greedy (1.21x) | ng_greedy, ng_untiled, ng_alg, ng (1.13x) | ng_greedy, ng, ng_alg (1.13x) | ng_untiled, ng_greedy (1.19x) |
| VRR_D_D | ng, ng_untiled, ng_greedy (2.61x) | ng, ng_greedy, ng_untiled (2.28x) | ng_greedy, ng (2.37x) | ng_untiled, ng_greedy, ng (2.46x) | ng_greedy, ng_untiled, ng (2.13x) | ng, ng_greedy (2.20x) |
| VRR_F_P | ng, ng_greedy, ng_untiled (2.65x) | ng, ng_greedy, ng_untiled (2.64x) | ng, ng_untiled (2.49x) | ng_untiled, ng, ng_greedy (2.59x) | ng, ng_untiled, ng_greedy (2.54x) | ng_greedy, ng, ng_untiled (2.71x) |
| VRR_G_S | ng_untiled, ng_alg, ng_greedy (1.26x) | ng_alg, ng, ng_untiled (1.28x) | ng_greedy (1.36x) | ng, ng_alg, ng_untiled, ng_greedy (1.24x) | ng_alg, ng_untiled, ng (1.27x) | ng_greedy, ng_alg (1.25x) |
| VRR_P_F | ng_greedy, ng, ng_untiled (2.07x) | ng_greedy, ng, ng_untiled (1.92x) | ng, ng_greedy (1.99x) | ng, ng_greedy, ng_untiled (1.94x) | ng_greedy, ng, ng_untiled (1.92x) | ng_untiled, ng_greedy, ng (1.91x) |
| VRR_S_G | ng, ng_untiled, ng_alg (1.22x) | ng, ng_alg, ng_untiled (1.27x) | ng_greedy, ng_alg, ng_untiled (1.52x) | ng, ng_alg, ng_untiled, ng_greedy (1.22x) | ng_alg, ng_untiled, ng, ng_greedy (1.27x) | ng_untiled, ng_greedy (1.30x) |
| VRR_D_F | ng_greedy, ng (2.22x) | ng, ng_greedy, ng_untiled (2.13x) | ng_greedy, ng (2.68x) | ng, ng_greedy (2.39x) | ng_greedy, ng (2.28x) | ng_greedy, ng (2.46x) |
| VRR_F_D | ng, ng_greedy (3.06x) | ng_greedy, ng_untiled, ng (2.61x) | ng_greedy, ng (3.06x) | ng_greedy, ng, ng_untiled (3.28x) | ng_greedy, ng, ng_untiled (3.03x) | ng, ng_greedy (3.07x) |
| VRR_G_P | ng_untiled, ng, ng_greedy (3.53x) | ng_greedy, ng_untiled, ng (3.44x) | ng_greedy, ng (3.52x) | ng_untiled, ng_greedy, ng (3.33x) | ng_untiled, ng_greedy, ng (3.24x) | ng (3.26x) |
| VRR_H_S | ng_greedy, ng, ng_alg, ng_untiled (1.45x) | ng, ng_untiled, ng_greedy, ng_alg (1.44x) | ng_greedy, ng_alg (1.32x) | ng_alg, ng_untiled, ng_greedy, ng (1.49x) | ng_greedy, ng_alg, ng, ng_untiled (1.47x) | ng_alg (1.39x) |
| VRR_P_G | ng_greedy, ng, ng_untiled, ng_alg (1.97x) | ng, ng_greedy, ng_untiled (1.97x) | ng, ng_greedy (2.83x) | ng, ng_untiled, ng_greedy, ng_alg (1.94x) | ng_greedy, ng, ng_untiled (2.05x) | ng, ng_greedy (2.25x) |
| VRR_S_H | ng_greedy, ng_alg, ng_untiled, ng (1.49x) | ng_alg, ng_greedy, ng_untiled, ng (1.44x) | ng, ng_greedy (1.46x) | ng_greedy, ng_untiled, ng_alg, ng (1.52x) | ng_greedy, ng, ng_untiled, ng_alg (1.46x) | ng_alg (1.46x) |
| VRR_D_G | ng, ng_untiled, ng_greedy (2.06x) | ng, ng_greedy, ng_untiled (2.02x) | ng_greedy (2.01x) | ng_greedy, ng (2.19x) | ng_greedy, ng, ng_alg (2.25x) | ng, ng_greedy (2.17x) |
| VRR_F_F | ng, ng_untiled, ng_greedy (2.82x) | ng_greedy, ng, ng_untiled (3.10x) | ng_greedy (3.47x) | ng_alg (3.43x) | ng_alg, ng_untiled, ng_greedy, ng (3.12x) | ng_greedy, ng (3.04x) |
| VRR_G_D | ng_greedy, ng, ng_untiled (3.42x) | ng, ng_untiled (3.64x) | ng, ng_greedy (3.47x) | ng_alg (3.75x) | ng_greedy, ng, ng_untiled (3.87x) | ng, ng_greedy (3.49x) |
| VRR_H_P | ng, ng_greedy, ng_untiled (4.49x) | ng_greedy, ng_untiled (3.88x) | ng, ng_greedy (3.51x) | ng_greedy, ng, ng_untiled (4.57x) | ng, ng_greedy, ng_untiled (4.24x) | ng (4.17x) |
| VRR_I_S | ng_untiled, ng, ng_greedy (1.81x) | ng_untiled, ng_greedy, ng (1.82x) | ng, ng_greedy (1.81x) | ng_greedy, ng, ng_untiled (1.83x) | ng_untiled, ng, ng_greedy (1.77x) | ng_untiled, ng (1.84x) |
| VRR_P_H | ng, ng_greedy, ng_untiled (2.30x) | ng, ng_untiled, ng_greedy (2.20x) | ng, ng_greedy (2.43x) | ng, ng_greedy, ng_untiled (2.46x) | ng, ng_untiled, ng_greedy (2.31x) | ng (2.79x) |
| VRR_S_I | ng_untiled, ng_greedy, ng (1.81x) | ng, ng_greedy, ng_untiled (1.83x) | ng_untiled, ng, ng_greedy (1.91x) | ng_untiled, ng, ng_greedy (1.83x) | ng_untiled, ng_greedy, ng (1.85x) | ng_untiled, ng_greedy (1.91x) |
| VRR_D_H | ng_greedy, ng, ng_untiled (2.51x) | ng, ng_greedy, ng_untiled (2.63x) | ng, ng_greedy, ng_untiled (2.36x) | ng1 (2.83x) | ng1, ng, ng_untiled (2.74x) | ng_greedy, ng, ng_untiled (2.50x) |
| VRR_F_G | ng, ng_greedy, ng_untiled (3.83x) | ng_greedy, ng_untiled, ng (3.81x) | ng_greedy, ng (4.79x) | ng_untiled, ng_greedy, ng (4.70x) | ng_untiled, ng, ng_greedy, ng_alg (4.28x) | ng, ng_greedy (4.94x) |
| VRR_G_F | ng_greedy, ng (5.40x) | ng_untiled, ng (5.50x) | ng_greedy (6.89x) | ng_alg, ng_greedy, ng_untiled, ng (6.07x) | ng, ng_untiled, ng_greedy, ng_alg (6.29x) | ng_greedy, ng (8.00x) |
| VRR_H_D | ng_untiled, ng_greedy, ng (5.90x) | ng, ng_untiled (6.05x) | ng, ng_greedy (5.75x) | ng_untiled, ng, ng_alg (5.99x) | ng, ng_untiled (6.27x) | ng, ng_greedy (6.13x) |
| VRR_I_P | ng_untiled, ng, ng_greedy (6.19x) | ng, ng_untiled, ng_greedy (5.84x) | ng_greedy, ng (4.97x) | ng_greedy, ng, ng_untiled (6.32x) | ng_greedy, ng, ng_untiled (6.12x) | ng_greedy, ng (4.88x) |
| VRR_J_S | ng_untiled, ng, ng_greedy (2.08x) | ng, ng_untiled, ng_greedy (2.04x) | ng_greedy, ng (1.96x) | ng, ng_greedy, ng_untiled (2.14x) | ng_untiled, ng_greedy, ng (2.06x) | ng_untiled, ng, ng_greedy (1.96x) |
| VRR_P_I | ng_greedy, ng_untiled, ng (2.63x) | ng_untiled, ng_greedy, ng (2.43x) | ng_greedy (2.24x) | ng, ng_untiled, ng_greedy (2.73x) | ng, ng_greedy, ng_untiled (2.67x) | ng, ng_greedy (2.55x) |
| VRR_S_J | ng_greedy, ng_untiled, ng (2.15x) | ng_untiled, ng, ng_greedy (2.04x) | ng_greedy (2.06x) | ng_untiled, ng, ng_greedy (2.17x) | ng, ng_untiled, ng_greedy (2.14x) | ng_untiled, ng, ng_greedy (2.04x) |
| VRR_D_I | ng, ng_untiled (3.82x) | ng, ng_untiled (3.42x) | ng (3.44x) | ng_alg (3.85x) | ng_alg, ng (3.33x) | ng (4.33x) |
| VRR_F_H | ng, ng_greedy (3.66x) | ng, ng_greedy (3.64x) | ng (4.67x) | ng_alg (4.12x) | ng_untiled, ng_alg (3.97x) | ng_greedy (3.94x) |
| VRR_G_G | ng_untiled (5.94x) | ng_untiled (5.87x) | ng_greedy, ng (7.23x) | ng, ng_greedy, ng_untiled (6.16x) | ng_greedy, ng_untiled, ng, ng_alg (5.88x) | ng_greedy, ng (6.58x) |
| VRR_H_F | ng_greedy, ng (6.91x) | ng, ng_greedy (6.75x) | ng_greedy (7.99x) | ng_greedy, ng_untiled, ng (7.15x) | ng_greedy, ng, ng_untiled (7.13x) | ng (8.70x) |
| VRR_I_D | ng, ng_greedy, ng_untiled (9.35x) | ng, ng_greedy, ng_untiled (8.62x) | ng (8.82x) | ng_greedy, ng (8.44x) | ng_greedy, ng (8.26x) | ng, ng_greedy (9.16x) |
| VRR_J_P | ng_untiled, ng, ng_greedy (7.04x) | ng (6.22x) | ng_greedy, ng (5.68x) | ng_greedy, ng, ng_untiled (7.12x) | ng, ng_greedy, ng_untiled (7.01x) | ng (6.17x) |
| VRR_K_S | ng_untiled, ng_greedy, ng (2.57x) | ng_untiled, ng_greedy (2.16x) | ng_greedy, ng (2.26x) | ng_untiled, ng_greedy, ng (2.62x) | ng, ng_greedy, ng_untiled (2.30x) | ng, ng_greedy (2.22x) |
| VRR_P_J | ng, ng_untiled, ng_greedy (3.84x) | ng, ng_greedy (3.52x) | ng (3.39x) | ng_untiled, ng, ng_greedy, ng_alg (3.92x) | ng_untiled, ng_greedy, ng (3.71x) | ng_greedy (3.28x) |
| VRR_S_K | ng, ng_greedy (2.56x) | ng_greedy, ng (2.18x) | ng, ng_greedy (2.26x) | ng_greedy, ng, ng_untiled (2.63x) | ng_untiled, ng, ng_greedy (2.28x) | ng_greedy (2.33x) |
| VRR_S_S_SAMECENTER | ng_greedy, ng (1.07x) | ng, orig, ng1, ng_alg, ng_greedy, ng_untiled (1.00x) | ng, ng_greedy (1.13x) | ng, ng_greedy (1.06x) | ng_untiled, ng_alg, ng_greedy (1.04x) | ng_untiled, ng_alg, ng, orig, ng_greedy, ng1 (1.01x) |
| VRR_P_S_SAMECENTER | orig, ng1, ng_untiled, ng_greedy, ng_alg, ng (1.00x) | ng1, ng_untiled, ng_alg, orig, ng_greedy, ng (1.01x) | ng, orig, ng_greedy (1.00x) | ng, ng_greedy, ng1 (1.05x) | ng_untiled, ng_alg, ng_greedy (1.06x) | ng, ng_greedy, ng_untiled (1.07x) |
| VRR_S_P_SAMECENTER | ng_alg, orig, ng_untiled, ng1, ng, ng_greedy (1.00x) | ng1, ng_untiled, ng_alg, orig, ng_greedy, ng (1.01x) | orig, ng, ng_greedy (1.00x) | ng, ng_greedy (1.05x) | ng, ng_greedy, orig, ng1, ng_untiled, ng_alg (1.00x) | ng, ng_greedy (1.17x) |
| VRR_D_S_SAMECENTER | orig, ng (1.00x) | ng_untiled, ng_alg, orig, ng (1.00x) | ng_untiled, ng_alg, ng_greedy (1.06x) | ng_alg, ng_untiled, ng, ng1, ng_greedy, orig (1.02x) | ng, ng1, ng_untiled, orig, ng_alg, ng_greedy (1.01x) | ng_untiled, ng, ng_greedy (1.08x) |
| VRR_P_P_SAMECENTER | ng (1.04x) | ng (1.03x) | ng_alg (1.11x) | ng (1.19x) | ng1, ng (1.09x) | ng, ng_greedy (1.10x) |
| VRR_S_D_SAMECENTER | ng, ng1, orig (1.02x) | ng1, ng_untiled, orig, ng, ng_alg (1.01x) | ng_untiled, ng_alg, ng_greedy, ng1 (1.06x) | ng_alg, ng_untiled, ng, ng1, ng_greedy, orig (1.02x) | ng_alg, ng, ng_untiled, ng1, orig, ng_greedy (1.01x) | ng (1.08x) |
| VRR_D_P_SAMECENTER | ng, ng_untiled, ng_alg, ng1 (1.13x) | orig, ng1 (1.00x) | ng_greedy (1.19x) | ng1, ng, ng_untiled (1.06x) | orig (1.00x) | orig (1.00x) |
| VRR_F_S_SAMECENTER | ng (1.25x) | ng (1.12x) | ng_untiled, ng1, ng, orig (1.02x) | ng1 (1.12x) | ng1, orig, ng, ng_alg, ng_untiled (1.01x) | ng, orig, ng_greedy (1.00x) |
| VRR_P_D_SAMECENTER | ng1, ng, ng_untiled (1.04x) | orig (1.00x) | ng_greedy, ng (1.27x) | ng, ng1 (1.14x) | ng1, ng_alg, ng (1.07x) | orig (1.00x) |
| VRR_S_F_SAMECENTER | ng (1.27x) | ng (1.12x) | ng1, orig, ng_untiled, ng, ng_alg (1.02x) | ng, ng1, ng_alg (1.18x) | orig, ng, ng1, ng_untiled (1.00x) | ng_untiled (1.05x) |
| VRR_D_D_SAMECENTER | ng_alg, ng_untiled, ng, ng1 (1.06x) | ng_alg, ng1, ng_untiled, ng, orig (1.02x) | ng_greedy (1.42x) | ng_untiled, ng_alg, ng1 (1.16x) | ng_untiled, ng1, orig, ng, ng_alg (1.00x) | ng_untiled, orig (1.03x) |
| VRR_F_P_SAMECENTER | ng, ng1, ng_untiled, ng_alg, orig (1.03x) | ng, ng_alg, ng_untiled (1.06x) | ng_greedy (1.28x) | ng_untiled, ng_alg (1.07x) | ng, ng_alg, ng_untiled, orig (1.03x) | orig, ng_untiled, ng_alg (1.00x) |
| VRR_G_S_SAMECENTER | ng_untiled, ng, ng_alg (1.05x) | ng (1.14x) | ng_greedy (1.18x) | ng_untiled, ng (1.04x) | ng (1.15x) | orig, ng, ng_untiled (1.00x) |
| VRR_P_F_SAMECENTER | ng_untiled, ng1, ng_alg (1.05x) | ng_alg, ng_untiled, ng (1.06x) | ng_greedy (1.30x) | ng_untiled, ng_alg, ng1, ng_greedy (1.06x) | ng, ng_untiled, ng_alg, orig, ng1 (1.02x) | orig, ng_alg, ng_untiled, ng1 (1.00x) |
| VRR_S_G_SAMECENTER | ng, orig (1.03x) | ng (1.10x) | ng_greedy (1.12x) | ng_untiled, ng, ng_alg (1.04x) | ng (1.14x) | ng_greedy, ng, orig (1.02x) |
| VRR_D_F_SAMECENTER | ng_untiled, ng, ng_greedy, ng1, ng_alg (1.04x) | orig (1.00x) | ng_greedy (2.38x) | ng, ng_greedy (1.15x) | ng1, ng_alg, orig (1.01x) | ng (1.49x) |
| VRR_F_D_SAMECENTER | ng_alg, ng_untiled, ng_greedy, ng (1.03x) | orig, ng_alg, ng_untiled (1.00x) | ng (2.05x) | ng_greedy, ng_untiled (1.19x) | ng_alg, orig, ng1 (1.00x) | ng_greedy (1.36x) |
| VRR_G_P_SAMECENTER | orig, ng, ng_untiled (1.00x) | orig, ng_alg, ng1 (1.00x) | ng_greedy (1.83x) | ng1, ng_alg (1.10x) | ng_alg, ng1, orig (1.02x) | ng (1.05x) |
| VRR_H_S_SAMECENTER | ng (1.10x) | ng, ng1, ng_alg, ng_untiled (1.04x) | ng (1.11x) | ng_untiled, ng1, ng_alg (1.26x) | ng, ng1 (1.05x) | ng, orig (1.02x) |
| VRR_P_G_SAMECENTER | ng_alg, ng_greedy, ng1, ng_untiled, orig, ng (1.03x) | ng_alg, orig (1.01x) | ng (1.83x) | ng1, ng_alg (1.04x) | ng1, ng_alg (1.05x) | ng, ng_greedy (1.21x) |
| VRR_S_H_SAMECENTER | ng_untiled, ng_alg, ng (1.15x) | ng, ng1 (1.05x) | ng (1.11x) | ng_untiled, ng1, ng_alg, ng (1.21x) | ng, ng1 (1.08x) | ng_greedy, orig, ng (1.02x) |
| VRR_D_G_SAMECENTER | ng_alg, ng1 (1.04x) | ng1, orig, ng_alg (1.01x) | ng_greedy (2.53x) | ng, ng_untiled, ng_greedy (1.16x) | ng, ng_untiled, ng_greedy (1.04x) | ng, ng_greedy (1.34x) |
| VRR_F_F_SAMECENTER | ng_alg, orig (1.01x) | orig, ng_alg, ng1 (1.00x) | ng_greedy (2.66x) | ng_greedy, ng, ng_untiled (1.14x) | ng_greedy, ng, ng_untiled (1.03x) | ng (1.48x) |
| VRR_G_D_SAMECENTER | ng1, orig (1.02x) | orig, ng1, ng_alg (1.00x) | ng_greedy, ng (2.51x) | ng_greedy, ng_untiled, ng (1.17x) | ng_greedy, ng, orig (1.02x) | ng, ng_greedy (1.30x) |
| VRR_H_P_SAMECENTER | ng, ng_greedy, ng_alg, ng_untiled (1.05x) | ng_untiled, ng_greedy, ng, orig, ng_alg (1.02x) | ng, ng_greedy (2.36x) | ng_greedy, ng_untiled, ng (1.11x) | ng_greedy, ng, ng_untiled (1.07x) | ng_greedy (1.42x) |
| VRR_I_S_SAMECENTER | ng, ng_untiled, ng_greedy, ng_alg, ng1 (1.08x) | ng, ng_greedy, ng_untiled (1.08x) | ng (1.22x) | ng_untiled, ng, ng_greedy, ng1, ng_alg, orig (1.03x) | ng_greedy, ng, ng_untiled, ng_alg, orig (1.03x) | ng_greedy, ng (1.04x) |
| VRR_P_H_SAMECENTER | ng_greedy, ng_untiled, ng, ng_alg (1.04x) | orig, ng1, ng_alg, ng_untiled (1.00x) | ng_greedy, ng (2.25x) | ng, ng_untiled, ng_greedy (1.13x) | ng_greedy, ng, ng_untiled (1.08x) | ng, ng_greedy (1.45x) |
| VRR_S_I_SAMECENTER | ng_untiled, ng, ng_greedy (1.08x) | ng_untiled, ng, ng_greedy (1.06x) | ng_untiled (1.21x) | ng1, ng, ng_greedy, ng_untiled (1.03x) | ng_greedy, ng_untiled, ng, orig, ng_alg (1.02x) | ng_greedy, ng, ng_untiled (1.04x) |
| VRR_D_H_SAMECENTER | ng_alg, ng1 (1.04x) | orig, ng1 (1.00x) | ng, ng_greedy (2.79x) | ng_untiled, ng_greedy, ng, ng_alg (1.06x) | ng_untiled, ng, ng_greedy, orig, ng1, ng_alg (1.01x) | ng_greedy, ng (1.54x) |
| VRR_F_G_SAMECENTER | orig (1.00x) | orig, ng1, ng_alg (1.00x) | ng, ng_greedy (3.51x) | ng, ng_greedy, ng_untiled (1.11x) | ng_greedy, ng_untiled, ng, orig, ng1, ng_alg (1.01x) | ng (2.06x) |
| VRR_G_F_SAMECENTER | orig (1.00x) | orig (1.00x) | ng_greedy, ng (3.31x) | ng_greedy, ng, ng_untiled (1.12x) | ng_untiled, ng, ng_greedy (1.04x) | ng (2.09x) |
| VRR_H_D_SAMECENTER | ng_alg, orig (1.02x) | orig, ng1 (1.00x) | ng_greedy (2.84x) | ng_untiled, ng, ng_greedy (1.10x) | ng_alg, orig, ng1, ng, ng_greedy, ng_untiled (1.01x) | ng, ng_greedy (1.62x) |
| VRR_I_P_SAMECENTER | ng_untiled, ng, ng_greedy (1.13x) | ng_untiled, ng, ng_greedy (1.07x) | ng, ng_greedy (2.08x) | ng_greedy, ng, ng_untiled (1.14x) | ng_greedy, ng, ng_alg, ng1, ng_untiled, orig (1.02x) | ng, ng_greedy (1.36x) |
| VRR_J_S_SAMECENTER | ng, ng_greedy (1.33x) | ng_greedy, ng (1.23x) | ng, ng_greedy (1.59x) | ng, ng_greedy (1.34x) | ng, ng_greedy, ng_untiled (1.21x) | ng (1.38x) |
| VRR_P_I_SAMECENTER | ng_untiled, ng, ng_greedy, ng1 (1.08x) | ng_alg, orig, ng1 (1.00x) | ng_greedy (1.93x) | ng_greedy, ng, ng_untiled (1.16x) | ng, ng_greedy, ng_untiled (1.06x) | ng (1.37x) |
| VRR_S_J_SAMECENTER | ng (1.33x) | ng (1.22x) | ng (1.64x) | ng, ng_greedy (1.35x) | ng_greedy, ng (1.24x) | ng_greedy, ng (1.28x) |
| VRR_D_I_SAMECENTER | ng1, ng_alg (1.04x) | orig (1.00x) | ng_greedy, ng (2.59x) | ng_untiled, ng_alg, ng_greedy, ng1, ng (1.04x) | ng_untiled, ng_greedy, ng, ng1 (1.03x) | ng_greedy, ng (1.89x) |
| VRR_F_H_SAMECENTER | orig, ng_alg, ng1 (1.00x) | ng_alg, orig, ng1 (1.01x) | ng (2.92x) | ng1, ng_alg (1.04x) | ng1, ng_alg, orig (1.03x) | ng_greedy (1.78x) |
| VRR_G_G_SAMECENTER | ng, ng_greedy, ng_untiled, orig, ng_alg (1.01x) | orig, ng_alg, ng1 (1.00x) | ng (3.07x) | ng1, ng_untiled, ng, ng_greedy, ng_alg (1.06x) | ng, ng_untiled, ng_greedy, ng1, orig (1.02x) | ng_greedy, ng (1.68x) |
| VRR_H_F_SAMECENTER | ng, ng_greedy, ng_untiled (1.04x) | orig, ng1, ng_untiled, ng_greedy, ng, ng_alg (1.00x) | ng_greedy, ng (2.94x) | ng1 (1.08x) | ng, ng_greedy, ng_untiled, ng1, orig (1.02x) | ng_greedy, ng (1.79x) |
| VRR_I_D_SAMECENTER | ng_untiled, ng, ng_greedy (1.07x) | ng_untiled, ng, ng_greedy (1.05x) | ng_greedy, ng (2.79x) | ng, ng_greedy, ng_untiled, ng_alg, ng1 (1.06x) | ng, ng_greedy, ng_untiled (1.03x) | ng (1.89x) |
| VRR_J_P_SAMECENTER | ng_greedy, ng_untiled, ng (1.10x) | ng_greedy, ng, ng_untiled (1.08x) | ng_greedy (1.94x) | ng_greedy, ng1, ng_untiled, ng, ng_alg (1.05x) | ng_greedy, ng_untiled, ng (1.04x) | ng_greedy, ng (1.46x) |
| VRR_K_S_SAMECENTER | ng, ng_greedy, ng_untiled (1.53x) | ng, ng_greedy, ng_untiled (1.42x) | ng_greedy, ng (1.66x) | ng_greedy, ng, ng_untiled (1.54x) | ng, ng_greedy, ng_untiled (1.45x) | ng, ng_greedy (1.40x) |
| VRR_P_J_SAMECENTER | ng, ng_greedy, ng_untiled (1.13x) | ng, ng_untiled, ng_greedy (1.06x) | ng (1.81x) | ng, ng_greedy, ng_untiled (1.10x) | ng_greedy, ng_untiled, ng (1.06x) | ng_greedy, ng (1.52x) |
| VRR_S_K_SAMECENTER | ng_greedy, ng, ng_untiled (1.50x) | ng_greedy, ng, ng_untiled (1.42x) | ng, ng_greedy (1.65x) | ng_greedy, ng, ng_untiled (1.53x) | ng, ng_greedy (1.43x) | ng_greedy (1.39x) |

### Per kernel: double, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 128.7 ± 8.6 | 118.6 ± 10.5 | 120.9 ± 9.9 | 118.5 ± 10.2 | 119.2 ± 7.0 | 121.5 ± 6.7 | 1.08 ± 0.12 | 1.06 ± 0.11 | 1.09 ± 0.12 | 1.08 ± 0.10 | 1.06 ± 0.09 |
| HRR_D_P | 286.5 ± 16.5 | 295.3 ± 18.2 | 277.5 ± 10.4 | 278.9 ± 13.5 | 244.5 ± 2.7 | 248.3 ± 2.9 | 0.97 ± 0.08 | 1.03 ± 0.07 | 1.03 ± 0.08 | 1.17 ± 0.07 | 1.15 ± 0.07 |
| HRR_P_D | 277.2 ± 1.9 | 272.2 ± 3.4 | 263.5 ± 3.7 | 262.9 ± 4.8 | 248.4 ± 4.3 | 249.4 ± 0.8 | 1.02 ± 0.01 | 1.05 ± 0.02 | 1.05 ± 0.02 | 1.12 ± 0.02 | 1.11 ± 0.01 |
| HRR_D_D | 1187.6 ± 6.2 | 898.6 ± 12.5 | 808.9 ± 9.9 | 857.9 ± 64.3 | 648.2 ± 15.4 | 649.2 ± 16.6 | 1.32 ± 0.02 | 1.47 ± 0.02 | 1.38 ± 0.10 | 1.83 ± 0.04 | 1.83 ± 0.05 |
| HRR_F_P | 720.9 ± 24.4 | 692.2 ± 7.4 | 614.9 ± 10.0 | 613.5 ± 8.7 | 494.3 ± 4.5 | 509.8 ± 15.1 | 1.04 ± 0.04 | 1.17 ± 0.04 | 1.18 ± 0.04 | 1.46 ± 0.05 | 1.41 ± 0.06 |
| HRR_P_F | 720.3 ± 29.7 | 704.6 ± 9.1 | 616.3 ± 8.1 | 618.4 ± 10.4 | 500.6 ± 7.6 | 526.0 ± 8.9 | 1.02 ± 0.04 | 1.17 ± 0.05 | 1.16 ± 0.05 | 1.44 ± 0.06 | 1.37 ± 0.06 |
| HRR_D_F | 2286.4 ± 110.6 | 2353.9 ± 40.3 | 2073.9 ± 18.9 | 2099.3 ± 60.6 | 1634.5 ± 77.3 | 1629.7 ± 82.4 | 0.97 ± 0.05 | 1.10 ± 0.05 | 1.09 ± 0.06 | 1.40 ± 0.09 | 1.40 ± 0.10 |
| HRR_F_D | 2297.7 ± 122.6 | 2306.7 ± 42.0 | 2007.9 ± 11.5 | 2058.3 ± 76.0 | 1636.5 ± 68.0 | 1623.7 ± 66.2 | 1.00 ± 0.06 | 1.14 ± 0.06 | 1.12 ± 0.07 | 1.40 ± 0.09 | 1.42 ± 0.10 |
| HRR_G_P | 1569.2 ± 56.0 | 1543.9 ± 5.3 | 1224.8 ± 10.2 | 1231.9 ± 35.3 | 1037.0 ± 50.6 | 1054.6 ± 58.1 | 1.02 ± 0.04 | 1.28 ± 0.05 | 1.27 ± 0.06 | 1.51 ± 0.09 | 1.49 ± 0.10 |
| HRR_P_G | 1596.6 ± 30.2 | 1599.3 ± 37.7 | 1298.6 ± 58.0 | 1268.7 ± 7.1 | 1026.4 ± 10.4 | 1026.8 ± 11.0 | 1.00 ± 0.03 | 1.23 ± 0.06 | 1.26 ± 0.02 | 1.56 ± 0.03 | 1.56 ± 0.03 |
| HRR_D_G | 4671.6 ± 14.4 | 4847.7 ± 82.3 | 4410.1 ± 64.7 | 3757.2 ± 49.8 | 3466.2 ± 56.5 | 3472.0 ± 51.4 | 0.96 ± 0.02 | 1.06 ± 0.02 | 1.24 ± 0.02 | 1.35 ± 0.02 | 1.35 ± 0.02 |
| HRR_F_F | 5720.0 ± 194.2 | 6043.9 ± 19.8 | 5874.2 ± 41.5 | 4905.7 ± 61.0 | 4099.6 ± 101.8 | 4131.8 ± 72.1 | 0.95 ± 0.03 | 0.97 ± 0.03 | 1.17 ± 0.04 | 1.40 ± 0.06 | 1.38 ± 0.05 |
| HRR_G_D | 4524.7 ± 56.3 | 4720.4 ± 98.5 | 4189.7 ± 72.7 | 3598.4 ± 18.7 | 3349.5 ± 49.4 | 3343.7 ± 71.1 | 0.96 ± 0.02 | 1.08 ± 0.02 | 1.26 ± 0.02 | 1.35 ± 0.03 | 1.35 ± 0.03 |
| HRR_H_P | 2935.7 ± 70.0 | 2970.0 ± 14.4 | 2343.9 ± 30.1 | 2246.3 ± 64.9 | 1926.6 ± 70.2 | 1923.5 ± 60.3 | 0.99 ± 0.02 | 1.25 ± 0.03 | 1.31 ± 0.05 | 1.52 ± 0.07 | 1.53 ± 0.06 |
| HRR_P_H | 3233.3 ± 72.2 | 3260.4 ± 139.3 | 2467.8 ± 30.7 | 2451.1 ± 23.8 | 1937.8 ± 104.7 | 1954.3 ± 110.1 | 0.99 ± 0.05 | 1.31 ± 0.03 | 1.32 ± 0.03 | 1.67 ± 0.10 | 1.65 ± 0.10 |
| HRR_D_H | 8441.5 ± 183.3 | 8632.0 ± 125.9 | 7709.3 ± 73.3 | 6710.9 ± 41.7 | 5393.2 ± 154.2 | 5328.0 ± 201.1 | 0.98 ± 0.03 | 1.09 ± 0.03 | 1.26 ± 0.03 | 1.57 ± 0.06 | 1.58 ± 0.07 |
| HRR_F_G | 14190.7 ± 159.8 | 11893.8 ± 296.1 | 11119.1 ± 271.7 | 9297.5 ± 181.9 | 6955.4 ± 78.4 | 6983.2 ± 96.6 | 1.19 ± 0.03 | 1.28 ± 0.03 | 1.53 ± 0.03 | 2.04 ± 0.03 | 2.03 ± 0.04 |
| HRR_G_F | 14866.8 ± 159.3 | 11309.6 ± 231.2 | 10790.2 ± 274.8 | 9003.3 ± 128.6 | 7011.9 ± 224.2 | 6977.2 ± 100.5 | 1.31 ± 0.03 | 1.38 ± 0.04 | 1.65 ± 0.03 | 2.12 ± 0.07 | 2.13 ± 0.04 |
| HRR_H_D | 8131.1 ± 99.9 | 8406.4 ± 122.3 | 7740.7 ± 96.3 | 6635.8 ± 57.0 | 5197.6 ± 156.6 | 5164.6 ± 150.1 | 0.97 ± 0.02 | 1.05 ± 0.02 | 1.23 ± 0.02 | 1.56 ± 0.05 | 1.57 ± 0.05 |
| HRR_I_P | 4914.0 ± 74.5 | 5284.2 ± 146.6 | 4141.1 ± 217.5 | 3273.9 ± 74.4 | 3290.6 ± 182.5 | 3274.2 ± 161.4 | 0.93 ± 0.03 | 1.19 ± 0.06 | 1.50 ± 0.04 | 1.49 ± 0.09 | 1.50 ± 0.08 |
| HRR_P_I | 5453.2 ± 70.2 | 5692.4 ± 334.7 | 4716.6 ± 293.4 | 3827.5 ± 19.2 | 2922.5 ± 122.2 | 2933.7 ± 146.6 | 0.96 ± 0.06 | 1.16 ± 0.07 | 1.42 ± 0.02 | 1.87 ± 0.08 | 1.86 ± 0.10 |
| HRR_D_I | 17907.6 ± 90.7 | 14903.7 ± 73.7 | 12818.0 ± 161.3 | 11045.9 ± 297.4 | 8012.9 ± 78.8 | 8013.1 ± 129.6 | 1.20 ± 0.01 | 1.40 ± 0.02 | 1.62 ± 0.04 | 2.23 ± 0.02 | 2.23 ± 0.04 |
| HRR_F_H | 22539.8 ± 488.2 | 17964.3 ± 50.7 | 16141.9 ± 16.0 | 13792.0 ± 38.7 | 11471.4 ± 169.3 | 11434.2 ± 96.8 | 1.25 ± 0.03 | 1.40 ± 0.03 | 1.63 ± 0.04 | 1.96 ± 0.05 | 1.97 ± 0.05 |
| HRR_G_G | 24865.4 ± 326.9 | 22105.0 ± 659.4 | 18229.8 ± 525.3 | 15444.1 ± 242.1 | 14162.3 ± 126.5 | 14418.9 ± 442.8 | 1.12 ± 0.04 | 1.36 ± 0.04 | 1.61 ± 0.03 | 1.76 ± 0.03 | 1.72 ± 0.06 |
| HRR_H_F | 23072.7 ± 484.7 | 18931.0 ± 620.0 | 16381.5 ± 204.8 | 13905.5 ± 46.1 | 12163.7 ± 285.6 | 13445.2 ± 1943.6 | 1.22 ± 0.05 | 1.41 ± 0.03 | 1.66 ± 0.04 | 1.90 ± 0.06 | 1.72 ± 0.25 |
| HRR_I_D | 18203.7 ± 224.3 | 14170.9 ± 50.0 | 12620.6 ± 207.6 | 10860.1 ± 173.0 | 8511.4 ± 434.3 | 8454.8 ± 376.8 | 1.28 ± 0.02 | 1.44 ± 0.03 | 1.68 ± 0.03 | 2.14 ± 0.11 | 2.15 ± 0.10 |
| HRR_J_P | 7881.1 ± 366.7 | 7897.6 ± 196.0 | 6655.4 ± 43.1 | 5592.6 ± 110.0 | 4832.1 ± 191.8 | 4809.9 ± 187.8 | 1.00 ± 0.05 | 1.18 ± 0.06 | 1.41 ± 0.07 | 1.63 ± 0.10 | 1.64 ± 0.10 |
| HRR_P_J | 8424.9 ± 149.8 | 8901.8 ± 86.8 | 6952.5 ± 28.7 | 5795.8 ± 48.4 | 4480.9 ± 53.9 | 4492.8 ± 66.2 | 0.95 ± 0.02 | 1.21 ± 0.02 | 1.45 ± 0.03 | 1.88 ± 0.04 | 1.88 ± 0.04 |
| HRR_P_P_SAMECENTER | 95.7 ± 1.7 | 100.3 ± 5.7 | 103.0 ± 3.6 | 101.1 ± 5.5 | 106.2 ± 2.4 | 100.5 ± 1.1 | 0.95 ± 0.06 | 0.93 ± 0.04 | 0.95 ± 0.05 | 0.90 ± 0.03 | 0.95 ± 0.02 |
| HRR_D_P_SAMECENTER | 188.9 ± 4.0 | 162.3 ± 5.2 | 165.8 ± 8.0 | 164.4 ± 5.0 | 163.7 ± 4.2 | 158.2 ± 6.5 | 1.16 ± 0.04 | 1.14 ± 0.06 | 1.15 ± 0.04 | 1.15 ± 0.04 | 1.19 ± 0.06 |
| HRR_P_D_SAMECENTER | 197.1 ± 16.4 | 160.4 ± 3.7 | 161.2 ± 1.0 | 160.8 ± 0.8 | 152.7 ± 1.9 | 153.3 ± 3.4 | 1.23 ± 0.11 | 1.22 ± 0.10 | 1.23 ± 0.10 | 1.29 ± 0.11 | 1.29 ± 0.11 |
| HRR_D_D_SAMECENTER | 376.9 ± 6.2 | 400.7 ± 45.9 | 382.0 ± 6.8 | 375.6 ± 3.4 | 334.5 ± 2.7 | 330.4 ± 1.9 | 0.94 ± 0.11 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.13 ± 0.02 | 1.14 ± 0.02 |
| HRR_F_P_SAMECENTER | 290.9 ± 0.6 | 293.8 ± 4.2 | 307.6 ± 22.7 | 292.8 ± 4.4 | 274.8 ± 3.5 | 270.4 ± 2.1 | 0.99 ± 0.01 | 0.95 ± 0.07 | 0.99 ± 0.02 | 1.06 ± 0.01 | 1.08 ± 0.01 |
| HRR_P_F_SAMECENTER | 305.6 ± 22.6 | 302.8 ± 10.8 | 307.8 ± 16.2 | 296.4 ± 2.7 | 275.8 ± 0.6 | 275.3 ± 3.2 | 1.01 ± 0.08 | 0.99 ± 0.09 | 1.03 ± 0.08 | 1.11 ± 0.08 | 1.11 ± 0.08 |
| HRR_D_F_SAMECENTER | 1158.1 ± 51.3 | 1123.3 ± 18.2 | 1166.4 ± 28.6 | 1166.0 ± 32.3 | 1250.9 ± 40.0 | 1247.6 ± 34.3 | 1.03 ± 0.05 | 0.99 ± 0.05 | 0.99 ± 0.05 | 0.93 ± 0.05 | 0.93 ± 0.05 |
| HRR_F_D_SAMECENTER | 1188.5 ± 50.4 | 1131.1 ± 4.4 | 1132.9 ± 18.9 | 1147.0 ± 25.8 | 1171.4 ± 72.5 | 1159.0 ± 74.8 | 1.05 ± 0.04 | 1.05 ± 0.05 | 1.04 ± 0.05 | 1.01 ± 0.08 | 1.03 ± 0.08 |
| HRR_G_P_SAMECENTER | 711.7 ± 64.2 | 687.1 ± 16.6 | 674.9 ± 6.7 | 677.2 ± 5.0 | 578.3 ± 3.1 | 577.7 ± 14.0 | 1.04 ± 0.10 | 1.05 ± 0.10 | 1.05 ± 0.10 | 1.23 ± 0.11 | 1.23 ± 0.12 |
| HRR_P_G_SAMECENTER | 693.3 ± 29.1 | 691.1 ± 22.7 | 676.7 ± 14.7 | 675.9 ± 10.2 | 579.7 ± 6.3 | 579.4 ± 3.0 | 1.00 ± 0.05 | 1.02 ± 0.05 | 1.03 ± 0.05 | 1.20 ± 0.05 | 1.20 ± 0.05 |
| HRR_D_G_SAMECENTER | 2428.1 ± 73.8 | 2395.5 ± 50.2 | 2302.7 ± 18.5 | 2306.1 ± 2.9 | 2377.5 ± 18.1 | 2384.7 ± 26.0 | 1.01 ± 0.04 | 1.05 ± 0.03 | 1.05 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.03 |
| HRR_F_F_SAMECENTER | 2812.5 ± 35.4 | 2748.0 ± 36.1 | 2645.3 ± 22.6 | 2725.4 ± 25.9 | 2768.5 ± 28.6 | 2783.6 ± 23.7 | 1.02 ± 0.02 | 1.06 ± 0.02 | 1.03 ± 0.02 | 1.02 ± 0.02 | 1.01 ± 0.02 |
| HRR_G_D_SAMECENTER | 2340.1 ± 6.9 | 2301.7 ± 16.5 | 2315.5 ± 41.4 | 2310.3 ± 25.2 | 2305.3 ± 11.6 | 2347.5 ± 22.8 | 1.02 ± 0.01 | 1.01 ± 0.02 | 1.01 ± 0.01 | 1.02 ± 0.01 | 1.00 ± 0.01 |
| HRR_H_P_SAMECENTER | 1456.2 ± 4.5 | 1463.4 ± 118.0 | 1429.8 ± 9.6 | 1354.4 ± 11.4 | 1407.5 ± 84.8 | 1406.7 ± 60.7 | 1.00 ± 0.08 | 1.02 ± 0.01 | 1.08 ± 0.01 | 1.03 ± 0.06 | 1.04 ± 0.04 |
| HRR_P_H_SAMECENTER | 1514.0 ± 80.5 | 1450.8 ± 11.1 | 1381.4 ± 10.1 | 1393.5 ± 13.9 | 1413.7 ± 41.4 | 1423.0 ± 55.0 | 1.04 ± 0.06 | 1.10 ± 0.06 | 1.09 ± 0.06 | 1.07 ± 0.07 | 1.06 ± 0.07 |
| HRR_D_H_SAMECENTER | 4412.3 ± 85.9 | 4334.3 ± 80.6 | 4259.5 ± 114.5 | 4139.2 ± 74.6 | 4083.4 ± 98.2 | 4100.3 ± 73.7 | 1.02 ± 0.03 | 1.04 ± 0.03 | 1.07 ± 0.03 | 1.08 ± 0.03 | 1.08 ± 0.03 |
| HRR_F_G_SAMECENTER | 5380.2 ± 150.6 | 5327.7 ± 111.7 | 5244.3 ± 68.4 | 5216.2 ± 28.9 | 4940.0 ± 45.3 | 4933.6 ± 38.6 | 1.01 ± 0.04 | 1.03 ± 0.03 | 1.03 ± 0.03 | 1.09 ± 0.03 | 1.09 ± 0.03 |
| HRR_G_F_SAMECENTER | 5304.7 ± 144.0 | 5211.1 ± 61.5 | 5175.3 ± 93.8 | 5092.7 ± 60.2 | 4980.0 ± 61.7 | 4970.0 ± 90.6 | 1.02 ± 0.03 | 1.03 ± 0.03 | 1.04 ± 0.03 | 1.07 ± 0.03 | 1.07 ± 0.03 |
| HRR_H_D_SAMECENTER | 4445.0 ± 76.5 | 4383.6 ± 133.9 | 4297.0 ± 81.4 | 4151.5 ± 46.3 | 4013.7 ± 80.4 | 4039.9 ± 130.2 | 1.01 ± 0.04 | 1.03 ± 0.03 | 1.07 ± 0.02 | 1.11 ± 0.03 | 1.10 ± 0.04 |
| HRR_I_P_SAMECENTER | 2747.0 ± 106.2 | 2722.1 ± 57.5 | 2663.7 ± 109.2 | 2543.3 ± 89.4 | 2362.2 ± 56.7 | 2370.4 ± 51.7 | 1.01 ± 0.04 | 1.03 ± 0.06 | 1.08 ± 0.06 | 1.16 ± 0.05 | 1.16 ± 0.05 |
| HRR_P_I_SAMECENTER | 2884.1 ± 279.1 | 2762.1 ± 76.1 | 2717.0 ± 102.6 | 2556.4 ± 45.0 | 2284.5 ± 82.7 | 2300.4 ± 91.5 | 1.04 ± 0.11 | 1.06 ± 0.11 | 1.13 ± 0.11 | 1.26 ± 0.13 | 1.25 ± 0.13 |
| HRR_D_I_SAMECENTER | 6771.6 ± 66.1 | 6718.2 ± 195.6 | 6584.1 ± 138.4 | 6266.6 ± 61.9 | 6127.8 ± 186.3 | 6160.3 ± 157.2 | 1.01 ± 0.03 | 1.03 ± 0.02 | 1.08 ± 0.02 | 1.11 ± 0.04 | 1.10 ± 0.03 |
| HRR_F_H_SAMECENTER | 7297.8 ± 278.5 | 9266.0 ± 158.4 | 8076.5 ± 52.8 | 7728.4 ± 97.5 | 8213.2 ± 680.8 | 8196.7 ± 704.5 | 0.79 ± 0.03 | 0.90 ± 0.03 | 0.94 ± 0.04 | 0.89 ± 0.08 | 0.89 ± 0.08 |
| HRR_G_G_SAMECENTER | 8111.2 ± 390.8 | 9500.5 ± 218.3 | 8473.7 ± 160.6 | 8213.4 ± 160.3 | 9315.9 ± 861.3 | 9320.0 ± 852.4 | 0.85 ± 0.05 | 0.96 ± 0.05 | 0.99 ± 0.05 | 0.87 ± 0.09 | 0.87 ± 0.09 |
| HRR_H_F_SAMECENTER | 7674.3 ± 86.2 | 8199.4 ± 134.2 | 7878.0 ± 82.6 | 7605.0 ± 143.3 | 7770.3 ± 47.6 | 7796.7 ± 66.5 | 0.94 ± 0.02 | 0.97 ± 0.01 | 1.01 ± 0.02 | 0.99 ± 0.01 | 0.98 ± 0.01 |
| HRR_I_D_SAMECENTER | 6741.7 ± 46.8 | 6625.7 ± 193.1 | 6449.8 ± 67.7 | 6172.2 ± 35.8 | 6091.2 ± 37.1 | 6052.8 ± 74.4 | 1.02 ± 0.03 | 1.05 ± 0.01 | 1.09 ± 0.01 | 1.11 ± 0.01 | 1.11 ± 0.02 |
| HRR_J_P_SAMECENTER | 4225.2 ± 27.0 | 4286.1 ± 267.7 | 3841.5 ± 41.0 | 3631.4 ± 32.2 | 3550.5 ± 68.2 | 3545.2 ± 34.8 | 0.99 ± 0.06 | 1.10 ± 0.01 | 1.16 ± 0.01 | 1.19 ± 0.02 | 1.19 ± 0.01 |
| HRR_P_J_SAMECENTER | 4382.7 ± 131.4 | 4273.9 ± 256.2 | 4012.8 ± 75.1 | 3662.0 ± 44.7 | 3720.7 ± 162.7 | 3710.7 ± 150.9 | 1.03 ± 0.07 | 1.09 ± 0.04 | 1.20 ± 0.04 | 1.18 ± 0.06 | 1.18 ± 0.06 |
| VRR_S_S | 8.8 ± 0.8 | 9.1 ± 0.7 | 9.2 ± 0.7 | 8.7 ± 0.2 | 8.3 ± 0.4 | 8.2 ± 0.2 | 0.96 ± 0.11 | 0.95 ± 0.11 | 1.01 ± 0.09 | 1.06 ± 0.11 | 1.08 ± 0.10 |
| VRR_P_S | 51.2 ± 5.1 | 49.3 ± 2.3 | 48.6 ± 3.5 | 51.0 ± 6.4 | 51.6 ± 5.0 | 49.3 ± 3.3 | 1.04 ± 0.11 | 1.05 ± 0.13 | 1.00 ± 0.16 | 0.99 ± 0.14 | 1.04 ± 0.12 |
| VRR_S_P | 48.1 ± 5.0 | 46.7 ± 3.5 | 46.6 ± 3.7 | 50.3 ± 5.2 | 48.4 ± 4.8 | 46.7 ± 3.7 | 1.03 ± 0.13 | 1.03 ± 0.14 | 0.95 ± 0.14 | 0.99 ± 0.14 | 1.03 ± 0.14 |
| VRR_D_S | 68.3 ± 6.9 | 64.6 ± 7.5 | 66.2 ± 2.3 | 66.2 ± 9.0 | 70.0 ± 8.1 | 65.6 ± 9.4 | 1.06 ± 0.16 | 1.03 ± 0.11 | 1.03 ± 0.17 | 0.98 ± 0.15 | 1.04 ± 0.18 |
| VRR_P_P | 94.8 ± 2.8 | 75.0 ± 5.5 | 78.1 ± 7.3 | 80.2 ± 5.3 | 84.3 ± 8.2 | 78.5 ± 7.8 | 1.26 ± 0.10 | 1.21 ± 0.12 | 1.18 ± 0.09 | 1.12 ± 0.11 | 1.21 ± 0.13 |
| VRR_S_D | 64.6 ± 9.2 | 67.1 ± 7.8 | 60.6 ± 8.3 | 62.5 ± 7.3 | 66.8 ± 9.1 | 61.2 ± 7.7 | 0.96 ± 0.18 | 1.07 ± 0.21 | 1.03 ± 0.19 | 0.97 ± 0.19 | 1.05 ± 0.20 |
| VRR_D_P | 289.7 ± 3.7 | 214.3 ± 24.4 | 193.5 ± 9.7 | 193.0 ± 8.1 | 185.9 ± 9.0 | 190.7 ± 8.8 | 1.35 ± 0.15 | 1.50 ± 0.08 | 1.50 ± 0.07 | 1.56 ± 0.08 | 1.52 ± 0.07 |
| VRR_F_S | 156.6 ± 8.7 | 158.9 ± 8.8 | 138.1 ± 8.8 | 138.1 ± 8.3 | 140.1 ± 7.1 | 138.7 ± 7.8 | 0.99 ± 0.08 | 1.13 ± 0.10 | 1.13 ± 0.09 | 1.12 ± 0.08 | 1.13 ± 0.09 |
| VRR_P_D | 299.1 ± 26.6 | 218.0 ± 27.0 | 212.2 ± 15.4 | 207.6 ± 8.9 | 210.2 ± 9.8 | 209.6 ± 9.1 | 1.37 ± 0.21 | 1.41 ± 0.16 | 1.44 ± 0.14 | 1.42 ± 0.14 | 1.43 ± 0.14 |
| VRR_S_F | 151.7 ± 1.9 | 157.7 ± 3.8 | 133.7 ± 1.2 | 133.1 ± 0.6 | 133.0 ± 1.5 | 133.6 ± 1.2 | 0.96 ± 0.03 | 1.13 ± 0.02 | 1.14 ± 0.02 | 1.14 ± 0.02 | 1.14 ± 0.02 |
| VRR_D_D | 1280.3 ± 152.9 | 845.9 ± 14.4 | 566.6 ± 13.6 | 495.1 ± 9.2 | 496.4 ± 5.7 | 491.2 ± 4.5 | 1.51 ± 0.18 | 2.26 ± 0.28 | 2.59 ± 0.31 | 2.58 ± 0.31 | 2.61 ± 0.31 |
| VRR_F_P | 974.1 ± 64.2 | 467.2 ± 3.2 | 393.8 ± 3.9 | 369.2 ± 2.7 | 369.1 ± 3.1 | 367.2 ± 3.3 | 2.09 ± 0.14 | 2.47 ± 0.16 | 2.64 ± 0.18 | 2.64 ± 0.18 | 2.65 ± 0.18 |
| VRR_G_S | 345.4 ± 3.3 | 365.5 ± 3.5 | 274.0 ± 2.7 | 273.3 ± 2.0 | 278.6 ± 2.3 | 282.8 ± 15.3 | 0.95 ± 0.01 | 1.26 ± 0.02 | 1.26 ± 0.02 | 1.24 ± 0.02 | 1.22 ± 0.07 |
| VRR_P_F | 874.8 ± 76.7 | 467.8 ± 3.7 | 446.6 ± 3.0 | 428.1 ± 11.4 | 422.6 ± 14.2 | 423.4 ± 15.3 | 1.87 ± 0.16 | 1.96 ± 0.17 | 2.04 ± 0.19 | 2.07 ± 0.19 | 2.07 ± 0.20 |
| VRR_S_G | 348.6 ± 9.5 | 369.5 ± 13.1 | 285.9 ± 19.9 | 285.6 ± 21.0 | 297.5 ± 16.3 | 285.6 ± 20.3 | 0.94 ± 0.04 | 1.22 ± 0.09 | 1.22 ± 0.10 | 1.17 ± 0.07 | 1.22 ± 0.09 |
| VRR_D_F | 3035.1 ± 159.9 | 2019.7 ± 12.3 | 1729.3 ± 9.3 | 1413.2 ± 31.0 | 1365.1 ± 22.7 | 1368.7 ± 31.4 | 1.50 ± 0.08 | 1.76 ± 0.09 | 2.15 ± 0.12 | 2.22 ± 0.12 | 2.22 ± 0.13 |
| VRR_F_D | 3283.9 ± 176.5 | 2061.6 ± 26.1 | 1557.6 ± 11.9 | 1115.6 ± 12.4 | 1077.4 ± 18.3 | 1073.4 ± 19.7 | 1.59 ± 0.09 | 2.11 ± 0.11 | 2.94 ± 0.16 | 3.05 ± 0.17 | 3.06 ± 0.17 |
| VRR_G_P | 2422.2 ± 76.7 | 1529.1 ± 679.5 | 839.1 ± 21.2 | 685.7 ± 14.3 | 689.4 ± 3.4 | 687.1 ± 6.4 | 1.58 ± 0.71 | 2.89 ± 0.12 | 3.53 ± 0.13 | 3.51 ± 0.11 | 3.53 ± 0.12 |
| VRR_H_S | 747.3 ± 8.0 | 749.3 ± 5.3 | 518.9 ± 1.1 | 522.1 ± 2.8 | 514.2 ± 2.8 | 518.6 ± 5.2 | 1.00 ± 0.01 | 1.44 ± 0.02 | 1.43 ± 0.02 | 1.45 ± 0.02 | 1.44 ± 0.02 |
| VRR_P_G | 2048.3 ± 37.8 | 1188.3 ± 44.3 | 1047.6 ± 65.4 | 1045.1 ± 10.4 | 1038.6 ± 16.5 | 1038.9 ± 22.8 | 1.72 ± 0.07 | 1.96 ± 0.13 | 1.96 ± 0.04 | 1.97 ± 0.05 | 1.97 ± 0.06 |
| VRR_S_H | 761.4 ± 10.4 | 745.8 ± 10.4 | 512.8 ± 0.1 | 518.3 ± 9.2 | 512.5 ± 3.3 | 520.7 ± 5.4 | 1.02 ± 0.02 | 1.48 ± 0.02 | 1.47 ± 0.03 | 1.49 ± 0.02 | 1.46 ± 0.03 |
| VRR_D_G | 6236.0 ± 92.9 | 4067.8 ± 15.3 | 3556.8 ± 6.1 | 3030.8 ± 32.7 | 3037.6 ± 34.5 | 3023.8 ± 21.7 | 1.53 ± 0.02 | 1.75 ± 0.03 | 2.06 ± 0.04 | 2.05 ± 0.04 | 2.06 ± 0.03 |
| VRR_F_F | 8099.3 ± 343.5 | 5895.7 ± 217.5 | 3910.1 ± 14.9 | 2886.7 ± 29.4 | 2893.8 ± 23.5 | 2876.0 ± 20.7 | 1.37 ± 0.08 | 2.07 ± 0.09 | 2.81 ± 0.12 | 2.80 ± 0.12 | 2.82 ± 0.12 |
| VRR_G_D | 7179.2 ± 269.4 | 4043.3 ± 22.2 | 3142.1 ± 36.5 | 2134.0 ± 27.9 | 2100.6 ± 28.1 | 2114.5 ± 18.3 | 1.78 ± 0.07 | 2.28 ± 0.09 | 3.36 ± 0.13 | 3.42 ± 0.14 | 3.40 ± 0.13 |
| VRR_H_P | 5411.9 ± 138.0 | 2377.9 ± 26.7 | 1905.1 ± 4.6 | 1233.9 ± 46.6 | 1209.1 ± 26.3 | 1205.9 ± 44.9 | 2.28 ± 0.06 | 2.84 ± 0.07 | 4.39 ± 0.20 | 4.48 ± 0.15 | 4.49 ± 0.20 |
| VRR_I_S | 1480.4 ± 19.9 | 1401.4 ± 9.8 | 891.8 ± 7.4 | 816.5 ± 1.9 | 818.0 ± 1.6 | 817.6 ± 4.0 | 1.06 ± 0.02 | 1.66 ± 0.03 | 1.81 ± 0.02 | 1.81 ± 0.02 | 1.81 ± 0.03 |
| VRR_P_H | 3976.3 ± 123.8 | 2493.3 ± 19.2 | 2165.5 ± 27.2 | 1745.9 ± 67.0 | 1738.4 ± 81.6 | 1729.4 ± 76.4 | 1.59 ± 0.05 | 1.84 ± 0.06 | 2.28 ± 0.11 | 2.29 ± 0.13 | 2.30 ± 0.12 |
| VRR_S_I | 1480.6 ± 38.5 | 1388.5 ± 20.1 | 888.8 ± 7.9 | 817.2 ± 4.4 | 821.1 ± 3.0 | 822.0 ± 8.2 | 1.07 ± 0.03 | 1.67 ± 0.05 | 1.81 ± 0.05 | 1.80 ± 0.05 | 1.80 ± 0.05 |
| VRR_D_H | 13246.2 ± 212.1 | 6839.5 ± 52.1 | 6616.2 ± 74.0 | 5300.1 ± 96.2 | 5277.6 ± 67.9 | 5283.8 ± 79.8 | 1.94 ± 0.03 | 2.00 ± 0.04 | 2.50 ± 0.06 | 2.51 ± 0.05 | 2.51 ± 0.06 |
| VRR_F_G | 20424.6 ± 174.9 | 11876.7 ± 183.9 | 7193.3 ± 273.3 | 5410.6 ± 151.2 | 5341.5 ± 97.7 | 5335.8 ± 77.6 | 1.72 ± 0.03 | 2.84 ± 0.11 | 3.77 ± 0.11 | 3.82 ± 0.08 | 3.83 ± 0.06 |
| VRR_G_F | 23591.9 ± 73.2 | 11404.3 ± 668.3 | 7050.9 ± 491.9 | 4509.4 ± 202.5 | 4371.8 ± 5.4 | 4393.6 ± 22.9 | 2.07 ± 0.12 | 3.35 ± 0.23 | 5.23 ± 0.24 | 5.40 ± 0.02 | 5.37 ± 0.03 |
| VRR_H_D | 19258.2 ± 320.6 | 6770.3 ± 243.7 | 5192.2 ± 121.0 | 3265.7 ± 49.0 | 3276.3 ± 38.4 | 3278.3 ± 17.7 | 2.84 ± 0.11 | 3.71 ± 0.11 | 5.90 ± 0.13 | 5.88 ± 0.12 | 5.87 ± 0.10 |
| VRR_I_P | 12492.1 ± 110.0 | 4417.8 ± 20.1 | 3386.8 ± 110.8 | 2017.6 ± 89.2 | 2045.0 ± 65.8 | 2042.7 ± 63.1 | 2.83 ± 0.03 | 3.69 ± 0.12 | 6.19 ± 0.28 | 6.11 ± 0.20 | 6.12 ± 0.20 |
| VRR_J_S | 2749.6 ± 57.5 | 2601.1 ± 103.5 | 1497.5 ± 21.2 | 1320.1 ± 8.5 | 1326.9 ± 21.8 | 1324.9 ± 16.6 | 1.06 ± 0.05 | 1.84 ± 0.05 | 2.08 ± 0.05 | 2.07 ± 0.06 | 2.08 ± 0.05 |
| VRR_P_I | 6825.2 ± 126.0 | 4448.3 ± 24.4 | 3691.0 ± 172.6 | 2601.8 ± 32.9 | 2598.0 ± 26.5 | 2606.0 ± 61.9 | 1.53 ± 0.03 | 1.85 ± 0.09 | 2.62 ± 0.06 | 2.63 ± 0.06 | 2.62 ± 0.08 |
| VRR_S_J | 2813.7 ± 70.4 | 2635.4 ± 38.2 | 1506.7 ± 10.6 | 1314.4 ± 2.5 | 1306.8 ± 3.3 | 1316.9 ± 10.5 | 1.07 ± 0.03 | 1.87 ± 0.05 | 2.14 ± 0.05 | 2.15 ± 0.05 | 2.14 ± 0.06 |
| VRR_D_I | 26337.3 ± 367.9 | 11163.6 ± 249.0 | 9981.2 ± 101.5 | 7013.8 ± 30.3 | 8150.5 ± 1932.1 | 6892.2 ± 100.8 | 2.36 ± 0.06 | 2.64 ± 0.05 | 3.76 ± 0.05 | 3.23 ± 0.77 | 3.82 ± 0.08 |
| VRR_F_H | 38758.2 ± 129.5 | 19286.0 ± 120.3 | 12432.9 ± 746.9 | 15304.3 ± 9312.4 | 10616.1 ± 49.9 | 10590.4 ± 69.1 | 2.01 ± 0.01 | 3.12 ± 0.19 | 2.53 ± 1.54 | 3.65 ± 0.02 | 3.66 ± 0.03 |
| VRR_G_G | 47909.5 ± 104.6 | 28828.9 ± 406.4 | 11990.9 ± 371.2 | 8070.5 ± 120.7 | 8937.7 ± 758.2 | 8561.6 ± 247.2 | 1.66 ± 0.02 | 4.00 ± 0.12 | 5.94 ± 0.09 | 5.36 ± 0.45 | 5.60 ± 0.16 |
| VRR_H_F | 44170.9 ± 42.9 | 19838.8 ± 235.9 | 10880.4 ± 300.3 | 10197.2 ± 6626.1 | 6393.3 ± 52.6 | 6509.5 ± 78.3 | 2.23 ± 0.03 | 4.06 ± 0.11 | 4.33 ± 2.81 | 6.91 ± 0.06 | 6.79 ± 0.08 |
| VRR_I_D | 42829.4 ± 9902.0 | 10869.2 ± 403.1 | 8045.4 ± 173.2 | 4617.7 ± 26.3 | 4596.6 ± 67.7 | 4580.7 ± 44.3 | 3.94 ± 0.92 | 5.32 ± 1.24 | 9.28 ± 2.15 | 9.32 ± 2.16 | 9.35 ± 2.16 |
| VRR_J_P | 21092.0 ± 261.7 | 7367.3 ± 60.5 | 4785.7 ± 29.3 | 2997.9 ± 55.4 | 3024.5 ± 48.2 | 3001.9 ± 34.8 | 2.86 ± 0.04 | 4.41 ± 0.06 | 7.04 ± 0.16 | 6.97 ± 0.14 | 7.03 ± 0.12 |
| VRR_K_S | 4925.5 ± 133.5 | 4551.0 ± 216.7 | 2110.7 ± 27.0 | 1914.7 ± 32.0 | 1918.9 ± 41.1 | 1931.8 ± 41.6 | 1.08 ± 0.06 | 2.33 ± 0.07 | 2.57 ± 0.08 | 2.57 ± 0.09 | 2.55 ± 0.09 |
| VRR_P_J | 14302.3 ± 325.2 | 7033.7 ± 17.8 | 5205.8 ± 97.4 | 3729.4 ± 81.8 | 3730.4 ± 63.1 | 3722.3 ± 47.9 | 2.03 ± 0.05 | 2.75 ± 0.08 | 3.84 ± 0.12 | 3.83 ± 0.11 | 3.84 ± 0.10 |
| VRR_S_K | 4920.6 ± 110.9 | 4383.7 ± 222.9 | 2281.0 ± 187.9 | 1989.5 ± 81.8 | 1923.1 ± 9.3 | 1918.4 ± 14.3 | 1.12 ± 0.06 | 2.16 ± 0.18 | 2.47 ± 0.12 | 2.56 ± 0.06 | 2.56 ± 0.06 |
| VRR_S_S_SAMECENTER | 8.7 ± 0.7 | 9.1 ± 1.5 | 9.3 ± 1.1 | 8.6 ± 0.4 | 8.2 ± 0.4 | 8.3 ± 0.7 | 0.96 ± 0.18 | 0.94 ± 0.14 | 1.02 ± 0.10 | 1.07 ± 0.11 | 1.06 ± 0.12 |
| VRR_P_S_SAMECENTER | 44.8 ± 0.8 | 44.9 ± 1.0 | 45.2 ± 1.0 | 45.1 ± 0.5 | 45.2 ± 1.3 | 45.5 ± 0.4 | 1.00 ± 0.03 | 0.99 ± 0.03 | 0.99 ± 0.02 | 0.99 ± 0.03 | 0.99 ± 0.02 |
| VRR_S_P_SAMECENTER | 44.7 ± 0.8 | 45.1 ± 0.8 | 44.6 ± 0.4 | 44.8 ± 0.8 | 45.6 ± 0.8 | 45.4 ± 0.6 | 0.99 ± 0.03 | 1.00 ± 0.02 | 1.00 ± 0.03 | 0.98 ± 0.02 | 0.98 ± 0.02 |
| VRR_D_S_SAMECENTER | 65.8 ± 6.8 | 67.9 ± 1.8 | 68.3 ± 1.6 | 68.3 ± 1.3 | 69.6 ± 1.8 | 67.5 ± 1.7 | 0.97 ± 0.10 | 0.96 ± 0.10 | 0.96 ± 0.10 | 0.94 ± 0.10 | 0.97 ± 0.10 |
| VRR_P_P_SAMECENTER | 65.1 ± 7.4 | 65.2 ± 6.8 | 66.4 ± 5.6 | 65.1 ± 6.7 | 82.7 ± 5.8 | 62.4 ± 6.2 | 1.00 ± 0.15 | 0.98 ± 0.14 | 1.00 ± 0.15 | 0.79 ± 0.11 | 1.04 ± 0.16 |
| VRR_S_D_SAMECENTER | 66.3 ± 5.6 | 65.1 ± 6.8 | 68.9 ± 11.3 | 70.6 ± 3.1 | 67.2 ± 7.5 | 65.0 ± 7.4 | 1.02 ± 0.14 | 0.96 ± 0.18 | 0.94 ± 0.09 | 0.99 ± 0.14 | 1.02 ± 0.15 |
| VRR_D_P_SAMECENTER | 114.8 ± 14.2 | 102.7 ± 9.5 | 102.2 ± 14.4 | 101.6 ± 14.0 | 110.5 ± 13.6 | 101.4 ± 9.2 | 1.12 ± 0.17 | 1.12 ± 0.21 | 1.13 ± 0.21 | 1.04 ± 0.18 | 1.13 ± 0.17 |
| VRR_F_S_SAMECENTER | 95.3 ± 2.5 | 79.4 ± 11.6 | 80.8 ± 8.4 | 79.2 ± 9.5 | 93.9 ± 3.6 | 75.9 ± 9.9 | 1.20 ± 0.18 | 1.18 ± 0.13 | 1.20 ± 0.15 | 1.01 ± 0.05 | 1.25 ± 0.17 |
| VRR_P_D_SAMECENTER | 102.7 ± 15.0 | 98.6 ± 12.3 | 101.6 ± 11.9 | 100.9 ± 11.6 | 125.2 ± 21.9 | 99.6 ± 9.8 | 1.04 ± 0.20 | 1.01 ± 0.19 | 1.02 ± 0.19 | 0.82 ± 0.19 | 1.03 ± 0.18 |
| VRR_S_F_SAMECENTER | 93.2 ± 5.9 | 82.3 ± 5.8 | 76.0 ± 10.1 | 76.5 ± 10.4 | 90.3 ± 6.8 | 73.4 ± 11.0 | 1.13 ± 0.11 | 1.23 ± 0.18 | 1.22 ± 0.18 | 1.03 ± 0.10 | 1.27 ± 0.21 |
| VRR_D_D_SAMECENTER | 215.0 ± 16.6 | 208.5 ± 6.2 | 203.5 ± 9.3 | 204.2 ± 7.3 | 213.0 ± 6.5 | 205.8 ± 13.4 | 1.03 ± 0.09 | 1.06 ± 0.09 | 1.05 ± 0.09 | 1.01 ± 0.08 | 1.04 ± 0.11 |
| VRR_F_P_SAMECENTER | 174.8 ± 13.5 | 172.3 ± 16.1 | 172.4 ± 12.1 | 172.3 ± 15.9 | 181.3 ± 17.6 | 170.0 ± 15.3 | 1.01 ± 0.12 | 1.01 ± 0.11 | 1.01 ± 0.12 | 0.96 ± 0.12 | 1.03 ± 0.12 |
| VRR_G_S_SAMECENTER | 109.0 ± 16.1 | 109.4 ± 10.7 | 107.1 ± 1.6 | 104.1 ± 1.8 | 161.6 ± 16.6 | 104.2 ± 1.7 | 1.00 ± 0.18 | 1.02 ± 0.15 | 1.05 ± 0.16 | 0.67 ± 0.12 | 1.05 ± 0.16 |
| VRR_P_F_SAMECENTER | 165.3 ± 4.1 | 158.3 ± 6.1 | 160.0 ± 2.8 | 157.0 ± 0.5 | 168.6 ± 7.0 | 167.2 ± 2.5 | 1.04 ± 0.05 | 1.03 ± 0.03 | 1.05 ± 0.03 | 0.98 ± 0.05 | 0.99 ± 0.03 |
| VRR_S_G_SAMECENTER | 105.9 ± 11.5 | 113.9 ± 14.2 | 107.6 ± 2.5 | 106.4 ± 1.7 | 159.2 ± 21.3 | 103.0 ± 0.3 | 0.93 ± 0.15 | 0.98 ± 0.11 | 0.99 ± 0.11 | 0.67 ± 0.11 | 1.03 ± 0.11 |
| VRR_D_F_SAMECENTER | 980.2 ± 13.5 | 967.3 ± 8.7 | 972.4 ± 2.2 | 944.5 ± 18.0 | 951.0 ± 21.2 | 945.3 ± 22.9 | 1.01 ± 0.02 | 1.01 ± 0.01 | 1.04 ± 0.02 | 1.03 ± 0.03 | 1.04 ± 0.03 |
| VRR_F_D_SAMECENTER | 959.2 ± 25.5 | 981.2 ± 21.1 | 927.5 ± 8.4 | 930.2 ± 28.9 | 949.3 ± 20.6 | 950.8 ± 25.8 | 0.98 ± 0.03 | 1.03 ± 0.03 | 1.03 ± 0.04 | 1.01 ± 0.03 | 1.01 ± 0.04 |
| VRR_G_P_SAMECENTER | 371.5 ± 8.2 | 386.1 ± 15.8 | 383.9 ± 5.9 | 379.4 ± 19.0 | 383.7 ± 7.9 | 377.6 ± 11.9 | 0.96 ± 0.04 | 0.97 ± 0.03 | 0.98 ± 0.05 | 0.97 ± 0.03 | 0.98 ± 0.04 |
| VRR_H_S_SAMECENTER | 208.6 ± 46.5 | 201.4 ± 22.5 | 204.9 ± 38.1 | 200.4 ± 38.4 | 245.5 ± 56.0 | 189.6 ± 31.4 | 1.04 ± 0.26 | 1.02 ± 0.30 | 1.04 ± 0.31 | 0.85 ± 0.27 | 1.10 ± 0.31 |
| VRR_P_G_SAMECENTER | 386.1 ± 2.3 | 384.7 ± 17.0 | 375.7 ± 4.3 | 385.7 ± 29.9 | 380.0 ± 23.9 | 386.6 ± 24.7 | 1.00 ± 0.04 | 1.03 ± 0.01 | 1.00 ± 0.08 | 1.02 ± 0.06 | 1.00 ± 0.06 |
| VRR_S_H_SAMECENTER | 200.4 ± 35.8 | 180.1 ± 34.6 | 174.4 ± 23.4 | 173.6 ± 22.8 | 240.0 ± 55.3 | 175.0 ± 21.0 | 1.11 ± 0.29 | 1.15 ± 0.26 | 1.15 ± 0.26 | 0.84 ± 0.24 | 1.15 ± 0.25 |
| VRR_D_G_SAMECENTER | 2205.3 ± 132.4 | 2128.4 ± 25.9 | 2121.2 ± 14.0 | 2213.1 ± 24.2 | 2227.3 ± 28.6 | 2200.8 ± 49.3 | 1.04 ± 0.06 | 1.04 ± 0.06 | 1.00 ± 0.06 | 0.99 ± 0.06 | 1.00 ± 0.06 |
| VRR_F_F_SAMECENTER | 2532.5 ± 21.4 | 2582.1 ± 105.8 | 2502.7 ± 24.9 | 2683.1 ± 19.7 | 2707.4 ± 11.1 | 2704.7 ± 5.8 | 0.98 ± 0.04 | 1.01 ± 0.01 | 0.94 ± 0.01 | 0.94 ± 0.01 | 0.94 ± 0.01 |
| VRR_G_D_SAMECENTER | 2127.0 ± 18.1 | 2087.7 ± 28.8 | 2151.2 ± 104.7 | 2204.7 ± 39.7 | 2193.2 ± 16.7 | 2177.8 ± 37.3 | 1.02 ± 0.02 | 0.99 ± 0.05 | 0.96 ± 0.02 | 0.97 ± 0.01 | 0.98 ± 0.02 |
| VRR_H_P_SAMECENTER | 1154.1 ± 7.5 | 1145.8 ± 31.1 | 1116.9 ± 14.2 | 1120.6 ± 11.4 | 1103.5 ± 17.6 | 1102.4 ± 5.9 | 1.01 ± 0.03 | 1.03 ± 0.01 | 1.03 ± 0.01 | 1.05 ± 0.02 | 1.05 ± 0.01 |
| VRR_I_S_SAMECENTER | 358.6 ± 24.0 | 336.9 ± 5.4 | 335.8 ± 5.8 | 333.0 ± 4.3 | 333.5 ± 4.0 | 330.7 ± 3.9 | 1.06 ± 0.07 | 1.07 ± 0.07 | 1.08 ± 0.07 | 1.08 ± 0.07 | 1.08 ± 0.07 |
| VRR_P_H_SAMECENTER | 1167.1 ± 28.7 | 1207.5 ± 148.9 | 1155.5 ± 19.1 | 1127.4 ± 9.0 | 1123.9 ± 8.8 | 1134.5 ± 4.7 | 0.97 ± 0.12 | 1.01 ± 0.03 | 1.04 ± 0.03 | 1.04 ± 0.03 | 1.03 ± 0.03 |
| VRR_S_I_SAMECENTER | 360.9 ± 22.1 | 358.9 ± 19.6 | 382.2 ± 45.1 | 334.9 ± 3.8 | 336.0 ± 2.1 | 335.7 ± 3.8 | 1.01 ± 0.08 | 0.94 ± 0.13 | 1.08 ± 0.07 | 1.07 ± 0.07 | 1.07 ± 0.07 |
| VRR_D_H_SAMECENTER | 3789.9 ± 410.4 | 3687.6 ± 41.9 | 3646.1 ± 40.3 | 4086.4 ± 62.4 | 4100.9 ± 73.4 | 4094.7 ± 52.1 | 1.03 ± 0.11 | 1.04 ± 0.11 | 0.93 ± 0.10 | 0.92 ± 0.10 | 0.93 ± 0.10 |
| VRR_F_G_SAMECENTER | 4659.3 ± 25.2 | 4846.1 ± 551.8 | 4847.7 ± 261.0 | 4911.3 ± 160.0 | 4887.6 ± 142.3 | 4890.0 ± 108.4 | 0.96 ± 0.11 | 0.96 ± 0.05 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.95 ± 0.02 |
| VRR_G_F_SAMECENTER | 4527.0 ± 79.1 | 4788.4 ± 400.9 | 4852.3 ± 496.2 | 4877.7 ± 8.2 | 4881.6 ± 9.8 | 4861.3 ± 15.9 | 0.95 ± 0.08 | 0.93 ± 0.10 | 0.93 ± 0.02 | 0.93 ± 0.02 | 0.93 ± 0.02 |
| VRR_H_D_SAMECENTER | 3614.2 ± 62.5 | 3913.3 ± 496.3 | 3542.6 ± 55.7 | 3772.8 ± 95.0 | 3785.5 ± 108.7 | 3789.0 ± 88.0 | 0.92 ± 0.12 | 1.02 ± 0.02 | 0.96 ± 0.03 | 0.95 ± 0.03 | 0.95 ± 0.03 |
| VRR_I_P_SAMECENTER | 2043.2 ± 10.5 | 2036.2 ± 31.4 | 2141.4 ± 175.9 | 1801.7 ± 64.8 | 1838.7 ± 64.7 | 1829.7 ± 69.6 | 1.00 ± 0.02 | 0.95 ± 0.08 | 1.13 ± 0.04 | 1.11 ± 0.04 | 1.12 ± 0.04 |
| VRR_J_S_SAMECENTER | 887.8 ± 96.5 | 911.1 ± 78.7 | 890.3 ± 79.9 | 713.7 ± 94.3 | 673.7 ± 74.6 | 667.6 ± 63.1 | 0.97 ± 0.14 | 1.00 ± 0.14 | 1.24 ± 0.21 | 1.32 ± 0.20 | 1.33 ± 0.19 |
| VRR_P_I_SAMECENTER | 2207.0 ± 310.3 | 2077.0 ± 106.4 | 2101.2 ± 93.3 | 2038.6 ± 32.4 | 2053.3 ± 15.5 | 2049.7 ± 19.1 | 1.06 ± 0.16 | 1.05 ± 0.15 | 1.08 ± 0.15 | 1.07 ± 0.15 | 1.08 ± 0.15 |
| VRR_S_J_SAMECENTER | 885.0 ± 123.7 | 907.8 ± 74.1 | 895.0 ± 80.1 | 739.8 ± 121.3 | 705.9 ± 130.4 | 664.4 ± 67.4 | 0.97 ± 0.16 | 0.99 ± 0.16 | 1.20 ± 0.26 | 1.25 ± 0.29 | 1.33 ± 0.23 |
| VRR_D_I_SAMECENTER | 5962.1 ± 13.8 | 5752.7 ± 33.1 | 5883.7 ± 259.8 | 6181.0 ± 283.7 | 6086.2 ± 114.1 | 6059.5 ± 76.3 | 1.04 ± 0.01 | 1.01 ± 0.04 | 0.96 ± 0.04 | 0.98 ± 0.02 | 0.98 ± 0.01 |
| VRR_F_H_SAMECENTER | 8002.7 ± 182.3 | 8220.3 ± 529.0 | 8091.3 ± 334.8 | 8990.7 ± 224.2 | 8860.1 ± 216.6 | 8818.6 ± 255.8 | 0.97 ± 0.07 | 0.99 ± 0.05 | 0.89 ± 0.03 | 0.90 ± 0.03 | 0.91 ± 0.03 |
| VRR_G_G_SAMECENTER | 8422.3 ± 191.5 | 8647.8 ± 112.1 | 8567.1 ± 637.9 | 8379.9 ± 75.8 | 8379.7 ± 82.5 | 8348.6 ± 97.3 | 0.97 ± 0.03 | 0.98 ± 0.08 | 1.01 ± 0.02 | 1.01 ± 0.02 | 1.01 ± 0.03 |
| VRR_H_F_SAMECENTER | 7935.2 ± 215.1 | 7940.1 ± 221.5 | 7959.4 ± 381.2 | 7654.8 ± 351.7 | 7609.6 ± 298.7 | 7601.5 ± 255.4 | 1.00 ± 0.04 | 1.00 ± 0.05 | 1.04 ± 0.06 | 1.04 ± 0.05 | 1.04 ± 0.05 |
| VRR_I_D_SAMECENTER | 6039.2 ± 135.4 | 6332.5 ± 499.2 | 6037.5 ± 146.7 | 5653.7 ± 117.3 | 5676.7 ± 102.9 | 5657.1 ± 132.2 | 0.95 ± 0.08 | 1.00 ± 0.03 | 1.07 ± 0.03 | 1.06 ± 0.03 | 1.07 ± 0.03 |
| VRR_J_P_SAMECENTER | 3534.7 ± 75.5 | 3635.8 ± 53.2 | 3743.8 ± 313.3 | 3220.8 ± 42.4 | 3209.8 ± 45.3 | 3247.6 ± 54.6 | 0.97 ± 0.03 | 0.94 ± 0.08 | 1.10 ± 0.03 | 1.10 ± 0.03 | 1.09 ± 0.03 |
| VRR_K_S_SAMECENTER | 1399.1 ± 10.7 | 1396.0 ± 46.6 | 1100.2 ± 30.8 | 928.8 ± 21.5 | 915.3 ± 9.4 | 911.8 ± 12.0 | 1.00 ± 0.03 | 1.27 ± 0.04 | 1.51 ± 0.04 | 1.53 ± 0.02 | 1.53 ± 0.02 |
| VRR_P_J_SAMECENTER | 3671.6 ± 252.6 | 3539.9 ± 121.1 | 3458.6 ± 71.0 | 3281.3 ± 49.6 | 3279.6 ± 32.2 | 3262.1 ± 33.3 | 1.04 ± 0.08 | 1.06 ± 0.08 | 1.12 ± 0.08 | 1.12 ± 0.08 | 1.13 ± 0.08 |
| VRR_S_K_SAMECENTER | 1381.5 ± 6.3 | 1379.6 ± 21.7 | 1059.2 ± 10.9 | 920.4 ± 13.4 | 919.0 ± 25.6 | 920.0 ± 19.7 | 1.00 ± 0.02 | 1.30 ± 0.01 | 1.50 ± 0.02 | 1.50 ± 0.04 | 1.50 ± 0.03 |

### Per kernel: double, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 224.1 ± 5.5 | 203.2 ± 4.6 | 205.1 ± 15.4 | 199.0 ± 12.5 | 207.8 ± 10.8 | 207.1 ± 10.1 | 1.10 ± 0.04 | 1.09 ± 0.09 | 1.13 ± 0.08 | 1.08 ± 0.06 | 1.08 ± 0.06 |
| HRR_D_P | 468.9 ± 3.6 | 460.6 ± 7.6 | 437.5 ± 5.3 | 440.8 ± 9.8 | 406.8 ± 4.2 | 412.1 ± 5.3 | 1.02 ± 0.02 | 1.07 ± 0.02 | 1.06 ± 0.03 | 1.15 ± 0.01 | 1.14 ± 0.02 |
| HRR_P_D | 477.1 ± 9.9 | 453.1 ± 12.2 | 445.1 ± 15.9 | 433.3 ± 6.4 | 414.4 ± 9.2 | 416.1 ± 15.3 | 1.05 ± 0.04 | 1.07 ± 0.04 | 1.10 ± 0.03 | 1.15 ± 0.03 | 1.15 ± 0.05 |
| HRR_D_D | 1901.3 ± 65.8 | 1506.2 ± 17.4 | 1278.4 ± 8.9 | 1371.0 ± 126.1 | 994.4 ± 13.6 | 1005.3 ± 33.2 | 1.26 ± 0.05 | 1.49 ± 0.05 | 1.39 ± 0.14 | 1.91 ± 0.07 | 1.89 ± 0.09 |
| HRR_F_P | 1255.9 ± 26.9 | 1133.3 ± 7.3 | 960.8 ± 10.5 | 957.8 ± 3.1 | 788.6 ± 5.3 | 816.0 ± 10.8 | 1.11 ± 0.02 | 1.31 ± 0.03 | 1.31 ± 0.03 | 1.59 ± 0.04 | 1.54 ± 0.04 |
| HRR_P_F | 1255.0 ± 48.0 | 1140.8 ± 19.0 | 954.6 ± 7.0 | 958.7 ± 6.7 | 809.4 ± 10.6 | 826.2 ± 11.3 | 1.10 ± 0.05 | 1.31 ± 0.05 | 1.31 ± 0.05 | 1.55 ± 0.06 | 1.52 ± 0.06 |
| HRR_D_F | 3475.4 ± 29.5 | 3610.9 ± 6.7 | 3040.1 ± 28.2 | 3001.6 ± 104.3 | 2304.5 ± 94.3 | 2301.1 ± 66.5 | 0.96 ± 0.01 | 1.14 ± 0.01 | 1.16 ± 0.04 | 1.51 ± 0.06 | 1.51 ± 0.05 |
| HRR_F_D | 3488.9 ± 39.8 | 3543.5 ± 199.1 | 3105.5 ± 120.0 | 2936.4 ± 56.7 | 2324.3 ± 69.4 | 2327.9 ± 80.7 | 0.98 ± 0.06 | 1.12 ± 0.05 | 1.19 ± 0.03 | 1.50 ± 0.05 | 1.50 ± 0.05 |
| HRR_G_P | 2600.2 ± 54.0 | 2650.6 ± 67.1 | 2059.4 ± 20.6 | 1944.0 ± 69.3 | 1651.2 ± 39.5 | 1655.9 ± 31.9 | 0.98 ± 0.03 | 1.26 ± 0.03 | 1.34 ± 0.06 | 1.57 ± 0.05 | 1.57 ± 0.04 |
| HRR_P_G | 2571.3 ± 48.3 | 2639.5 ± 16.5 | 2048.3 ± 16.8 | 1963.6 ± 84.1 | 1633.9 ± 13.1 | 1639.9 ± 9.3 | 0.97 ± 0.02 | 1.26 ± 0.03 | 1.31 ± 0.06 | 1.57 ± 0.03 | 1.57 ± 0.03 |
| HRR_D_G | 6885.4 ± 57.3 | 7110.6 ± 77.4 | 6221.0 ± 37.2 | 5164.4 ± 68.0 | 4604.2 ± 25.0 | 4601.8 ± 20.6 | 0.97 ± 0.01 | 1.11 ± 0.01 | 1.33 ± 0.02 | 1.50 ± 0.01 | 1.50 ± 0.01 |
| HRR_F_F | 8162.5 ± 90.5 | 8465.9 ± 212.2 | 8006.6 ± 163.5 | 6442.3 ± 245.5 | 5247.9 ± 89.7 | 5257.8 ± 83.5 | 0.96 ± 0.03 | 1.02 ± 0.02 | 1.27 ± 0.05 | 1.56 ± 0.03 | 1.55 ± 0.03 |
| HRR_G_D | 6820.7 ± 84.0 | 6938.6 ± 74.0 | 5969.2 ± 70.9 | 5032.4 ± 109.9 | 4389.8 ± 80.1 | 4398.6 ± 49.1 | 0.98 ± 0.02 | 1.14 ± 0.02 | 1.36 ± 0.03 | 1.55 ± 0.03 | 1.55 ± 0.03 |
| HRR_H_P | 4941.8 ± 108.2 | 4887.3 ± 68.2 | 3764.2 ± 27.4 | 3473.8 ± 109.7 | 2972.3 ± 79.1 | 3118.7 ± 243.3 | 1.01 ± 0.03 | 1.31 ± 0.03 | 1.42 ± 0.05 | 1.66 ± 0.06 | 1.58 ± 0.13 |
| HRR_P_H | 5212.1 ± 158.0 | 5375.4 ± 267.2 | 3909.4 ± 84.2 | 3638.7 ± 56.7 | 2981.0 ± 104.4 | 3014.3 ± 144.4 | 0.97 ± 0.06 | 1.33 ± 0.05 | 1.43 ± 0.05 | 1.75 ± 0.08 | 1.73 ± 0.10 |
| HRR_D_H | 12044.1 ± 122.7 | 12599.9 ± 196.1 | 10679.9 ± 51.3 | 9138.6 ± 79.4 | 7505.9 ± 204.1 | 7415.5 ± 170.4 | 0.96 ± 0.02 | 1.13 ± 0.01 | 1.32 ± 0.02 | 1.60 ± 0.05 | 1.62 ± 0.04 |
| HRR_F_G | 18498.2 ± 452.2 | 16473.8 ± 400.0 | 14697.7 ± 201.3 | 11954.9 ± 118.2 | 10230.1 ± 1414.5 | 9466.5 ± 204.9 | 1.12 ± 0.04 | 1.26 ± 0.04 | 1.55 ± 0.04 | 1.81 ± 0.25 | 1.95 ± 0.06 |
| HRR_G_F | 19520.3 ± 573.6 | 15688.2 ± 96.3 | 13973.1 ± 303.2 | 11258.2 ± 365.5 | 8926.9 ± 132.9 | 8870.3 ± 139.9 | 1.24 ± 0.04 | 1.40 ± 0.05 | 1.73 ± 0.08 | 2.19 ± 0.07 | 2.20 ± 0.07 |
| HRR_H_D | 11921.9 ± 134.9 | 12254.3 ± 148.5 | 10792.9 ± 176.3 | 9198.4 ± 106.5 | 7674.2 ± 386.7 | 7726.3 ± 255.1 | 0.97 ± 0.02 | 1.10 ± 0.02 | 1.30 ± 0.02 | 1.55 ± 0.08 | 1.54 ± 0.05 |
| HRR_I_P | 8322.0 ± 90.3 | 8499.7 ± 70.9 | 6236.3 ± 79.6 | 5241.3 ± 28.7 | 4882.4 ± 186.9 | 4858.9 ± 178.1 | 0.98 ± 0.01 | 1.33 ± 0.02 | 1.59 ± 0.02 | 1.70 ± 0.07 | 1.71 ± 0.07 |
| HRR_P_I | 8734.4 ± 168.6 | 9024.3 ± 22.9 | 6749.3 ± 66.5 | 5737.5 ± 40.2 | 4645.8 ± 105.2 | 4704.7 ± 180.7 | 0.97 ± 0.02 | 1.29 ± 0.03 | 1.52 ± 0.03 | 1.88 ± 0.06 | 1.86 ± 0.08 |
| HRR_D_I | 24383.5 ± 190.5 | 21243.9 ± 388.2 | 17599.5 ± 65.5 | 14727.8 ± 221.7 | 11878.8 ± 130.5 | 11829.0 ± 142.3 | 1.15 ± 0.02 | 1.39 ± 0.01 | 1.66 ± 0.03 | 2.05 ± 0.03 | 2.06 ± 0.03 |
| HRR_F_H | 30200.9 ± 1232.4 | 25286.2 ± 9.0 | 21823.1 ± 194.6 | 17934.8 ± 125.5 | 15830.3 ± 109.8 | 17916.5 ± 3637.1 | 1.19 ± 0.05 | 1.38 ± 0.06 | 1.68 ± 0.07 | 1.91 ± 0.08 | 1.69 ± 0.35 |
| HRR_G_G | 33207.3 ± 1088.0 | 31728.7 ± 1723.8 | 24510.0 ± 572.1 | 19700.1 ± 193.9 | 20021.5 ± 2474.4 | 18700.9 ± 276.2 | 1.05 ± 0.07 | 1.35 ± 0.05 | 1.69 ± 0.06 | 1.66 ± 0.21 | 1.78 ± 0.06 |
| HRR_H_F | 30465.5 ± 402.2 | 26911.0 ± 669.9 | 22262.3 ± 415.0 | 18369.1 ± 148.5 | 16014.5 ± 121.3 | 18782.1 ± 4748.1 | 1.13 ± 0.03 | 1.37 ± 0.03 | 1.66 ± 0.03 | 1.90 ± 0.03 | 1.62 ± 0.41 |
| HRR_I_D | 24550.3 ± 134.2 | 20336.9 ± 347.2 | 17215.6 ± 183.1 | 14409.9 ± 200.4 | 12844.5 ± 1917.4 | 11922.0 ± 465.0 | 1.21 ± 0.02 | 1.43 ± 0.02 | 1.70 ± 0.03 | 1.91 ± 0.29 | 2.06 ± 0.08 |
| HRR_J_P | 13384.2 ± 357.2 | 13377.7 ± 87.5 | 10207.4 ± 59.0 | 8547.5 ± 118.2 | 7855.9 ± 183.8 | 7902.2 ± 147.4 | 1.00 ± 0.03 | 1.31 ± 0.04 | 1.57 ± 0.05 | 1.70 ± 0.06 | 1.69 ± 0.06 |
| HRR_P_J | 13717.7 ± 64.8 | 14517.1 ± 97.7 | 10652.5 ± 60.9 | 8718.1 ± 193.7 | 7317.6 ± 69.0 | 7323.6 ± 66.4 | 0.94 ± 0.01 | 1.29 ± 0.01 | 1.57 ± 0.04 | 1.87 ± 0.02 | 1.87 ± 0.02 |
| HRR_P_P_SAMECENTER | 172.4 ± 10.8 | 171.5 ± 13.0 | 178.8 ± 9.5 | 175.9 ± 11.2 | 179.0 ± 5.2 | 176.5 ± 7.8 | 1.01 ± 0.10 | 0.96 ± 0.08 | 0.98 ± 0.09 | 0.96 ± 0.07 | 0.98 ± 0.07 |
| HRR_D_P_SAMECENTER | 317.3 ± 15.6 | 289.9 ± 15.8 | 291.4 ± 13.8 | 289.8 ± 11.6 | 257.7 ± 10.3 | 253.3 ± 11.0 | 1.09 ± 0.08 | 1.09 ± 0.07 | 1.10 ± 0.07 | 1.23 ± 0.08 | 1.25 ± 0.08 |
| HRR_P_D_SAMECENTER | 315.8 ± 13.1 | 296.4 ± 11.6 | 288.5 ± 8.3 | 294.7 ± 8.6 | 256.9 ± 12.5 | 256.3 ± 9.1 | 1.07 ± 0.06 | 1.09 ± 0.06 | 1.07 ± 0.05 | 1.23 ± 0.08 | 1.23 ± 0.07 |
| HRR_D_D_SAMECENTER | 564.4 ± 9.8 | 613.7 ± 38.8 | 592.2 ± 27.8 | 589.6 ± 12.4 | 512.3 ± 7.3 | 507.2 ± 11.5 | 0.92 ± 0.06 | 0.95 ± 0.05 | 0.96 ± 0.03 | 1.10 ± 0.02 | 1.11 ± 0.03 |
| HRR_F_P_SAMECENTER | 507.6 ± 27.2 | 521.5 ± 54.1 | 518.4 ± 39.1 | 507.5 ± 33.1 | 432.1 ± 14.3 | 423.5 ± 9.0 | 0.97 ± 0.11 | 0.98 ± 0.09 | 1.00 ± 0.08 | 1.17 ± 0.07 | 1.20 ± 0.07 |
| HRR_P_F_SAMECENTER | 494.0 ± 20.1 | 523.4 ± 4.1 | 518.3 ± 19.4 | 507.9 ± 22.9 | 429.0 ± 22.0 | 452.0 ± 24.2 | 0.94 ± 0.04 | 0.95 ± 0.05 | 0.97 ± 0.06 | 1.15 ± 0.08 | 1.09 ± 0.07 |
| HRR_D_F_SAMECENTER | 1439.2 ± 43.4 | 1426.4 ± 37.7 | 1465.8 ± 39.3 | 1456.5 ± 43.4 | 1339.2 ± 10.1 | 1325.4 ± 15.7 | 1.01 ± 0.04 | 0.98 ± 0.04 | 0.99 ± 0.04 | 1.07 ± 0.03 | 1.09 ± 0.04 |
| HRR_F_D_SAMECENTER | 1450.7 ± 48.4 | 1416.5 ± 38.1 | 1425.3 ± 87.8 | 1423.4 ± 97.3 | 1346.9 ± 21.0 | 1315.3 ± 27.9 | 1.02 ± 0.04 | 1.02 ± 0.07 | 1.02 ± 0.08 | 1.08 ± 0.04 | 1.10 ± 0.04 |
| HRR_G_P_SAMECENTER | 1011.6 ± 99.2 | 1017.5 ± 78.1 | 999.1 ± 76.0 | 1013.1 ± 82.0 | 836.0 ± 28.2 | 833.7 ± 29.9 | 0.99 ± 0.12 | 1.01 ± 0.13 | 1.00 ± 0.13 | 1.21 ± 0.13 | 1.21 ± 0.13 |
| HRR_P_G_SAMECENTER | 993.8 ± 73.2 | 984.6 ± 44.3 | 958.7 ± 22.8 | 967.9 ± 36.4 | 850.2 ± 1.4 | 842.9 ± 8.6 | 1.01 ± 0.09 | 1.04 ± 0.08 | 1.03 ± 0.08 | 1.17 ± 0.09 | 1.18 ± 0.09 |
| HRR_D_G_SAMECENTER | 2858.0 ± 83.0 | 2799.0 ± 77.0 | 2820.0 ± 65.1 | 2755.2 ± 106.0 | 2777.3 ± 75.9 | 2793.8 ± 51.2 | 1.02 ± 0.04 | 1.01 ± 0.04 | 1.04 ± 0.05 | 1.03 ± 0.04 | 1.02 ± 0.04 |
| HRR_F_F_SAMECENTER | 3234.5 ± 43.3 | 3181.8 ± 3.5 | 3113.6 ± 4.4 | 3146.4 ± 28.1 | 3199.2 ± 152.0 | 3205.9 ± 150.7 | 1.02 ± 0.01 | 1.04 ± 0.01 | 1.03 ± 0.02 | 1.01 ± 0.05 | 1.01 ± 0.05 |
| HRR_G_D_SAMECENTER | 2777.5 ± 39.6 | 2743.8 ± 34.9 | 2806.8 ± 11.2 | 2727.3 ± 30.4 | 2676.6 ± 15.3 | 2698.2 ± 26.7 | 1.01 ± 0.02 | 0.99 ± 0.01 | 1.02 ± 0.02 | 1.04 ± 0.02 | 1.03 ± 0.02 |
| HRR_H_P_SAMECENTER | 1913.6 ± 54.2 | 1883.2 ± 113.6 | 1937.8 ± 47.9 | 1810.6 ± 49.6 | 1767.7 ± 16.4 | 1774.0 ± 52.0 | 1.02 ± 0.07 | 0.99 ± 0.04 | 1.06 ± 0.04 | 1.08 ± 0.03 | 1.08 ± 0.04 |
| HRR_P_H_SAMECENTER | 1894.4 ± 21.5 | 1876.4 ± 8.9 | 1865.0 ± 19.9 | 1818.9 ± 20.8 | 1820.4 ± 85.3 | 1836.9 ± 85.0 | 1.01 ± 0.01 | 1.02 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.05 | 1.03 ± 0.05 |
| HRR_D_H_SAMECENTER | 5507.3 ± 103.0 | 5239.2 ± 154.5 | 5158.5 ± 189.2 | 4997.9 ± 152.2 | 4855.0 ± 147.4 | 4861.6 ± 138.9 | 1.05 ± 0.04 | 1.07 ± 0.04 | 1.10 ± 0.04 | 1.13 ± 0.04 | 1.13 ± 0.04 |
| HRR_F_G_SAMECENTER | 6341.2 ± 212.7 | 6181.7 ± 213.0 | 6147.5 ± 175.8 | 6045.7 ± 74.5 | 5653.8 ± 28.7 | 5639.9 ± 36.7 | 1.03 ± 0.05 | 1.03 ± 0.05 | 1.05 ± 0.04 | 1.12 ± 0.04 | 1.12 ± 0.04 |
| HRR_G_F_SAMECENTER | 6244.3 ± 120.4 | 6191.1 ± 35.0 | 6086.7 ± 72.0 | 5924.0 ± 31.2 | 5674.5 ± 78.7 | 5675.1 ± 96.4 | 1.01 ± 0.02 | 1.03 ± 0.02 | 1.05 ± 0.02 | 1.10 ± 0.03 | 1.10 ± 0.03 |
| HRR_H_D_SAMECENTER | 5328.5 ± 114.5 | 5307.4 ± 171.0 | 5194.6 ± 106.4 | 4957.1 ± 58.2 | 4748.1 ± 69.6 | 4721.1 ± 138.8 | 1.00 ± 0.04 | 1.03 ± 0.03 | 1.07 ± 0.03 | 1.12 ± 0.03 | 1.13 ± 0.04 |
| HRR_I_P_SAMECENTER | 3587.4 ± 106.0 | 3664.9 ± 108.4 | 3584.2 ± 53.6 | 3366.5 ± 58.8 | 3078.1 ± 52.9 | 3031.6 ± 47.0 | 0.98 ± 0.04 | 1.00 ± 0.03 | 1.07 ± 0.04 | 1.17 ± 0.04 | 1.18 ± 0.04 |
| HRR_P_I_SAMECENTER | 3668.4 ± 178.6 | 3668.7 ± 110.4 | 3639.7 ± 124.0 | 3473.4 ± 36.0 | 3012.8 ± 72.0 | 3032.4 ± 131.6 | 1.00 ± 0.06 | 1.01 ± 0.06 | 1.06 ± 0.05 | 1.22 ± 0.07 | 1.21 ± 0.08 |
| HRR_D_I_SAMECENTER | 8459.2 ± 90.1 | 8393.2 ± 103.5 | 7899.4 ± 71.8 | 7476.9 ± 86.9 | 7235.1 ± 190.4 | 7308.1 ± 158.0 | 1.01 ± 0.02 | 1.07 ± 0.01 | 1.13 ± 0.02 | 1.17 ± 0.03 | 1.16 ± 0.03 |
| HRR_F_H_SAMECENTER | 9169.1 ± 262.7 | 11093.6 ± 20.2 | 9511.9 ± 35.7 | 9174.0 ± 124.9 | 9488.6 ± 757.2 | 9455.9 ± 684.0 | 0.83 ± 0.02 | 0.96 ± 0.03 | 1.00 ± 0.03 | 0.97 ± 0.08 | 0.97 ± 0.08 |
| HRR_G_G_SAMECENTER | 9635.9 ± 268.2 | 11165.7 ± 143.2 | 10029.0 ± 137.4 | 9460.5 ± 131.8 | 10380.3 ± 641.6 | 10397.6 ± 708.7 | 0.86 ± 0.03 | 0.96 ± 0.03 | 1.02 ± 0.03 | 0.93 ± 0.06 | 0.93 ± 0.07 |
| HRR_H_F_SAMECENTER | 9271.7 ± 138.1 | 10071.3 ± 176.7 | 9208.2 ± 76.8 | 8749.7 ± 152.6 | 9041.0 ± 179.0 | 8988.5 ± 87.3 | 0.92 ± 0.02 | 1.01 ± 0.02 | 1.06 ± 0.02 | 1.03 ± 0.03 | 1.03 ± 0.02 |
| HRR_I_D_SAMECENTER | 8409.1 ± 40.7 | 8359.4 ± 49.4 | 7794.2 ± 37.4 | 7401.7 ± 33.9 | 7242.7 ± 15.9 | 7281.0 ± 55.0 | 1.01 ± 0.01 | 1.08 ± 0.01 | 1.14 ± 0.01 | 1.16 ± 0.01 | 1.15 ± 0.01 |
| HRR_J_P_SAMECENTER | 5846.6 ± 36.0 | 5960.1 ± 9.8 | 5209.3 ± 21.4 | 4925.6 ± 42.8 | 4740.2 ± 52.3 | 4707.7 ± 95.2 | 0.98 ± 0.01 | 1.12 ± 0.01 | 1.19 ± 0.01 | 1.23 ± 0.02 | 1.24 ± 0.03 |
| HRR_P_J_SAMECENTER | 5921.7 ± 73.2 | 5915.0 ± 89.6 | 5345.8 ± 32.9 | 4900.1 ± 57.9 | 4925.9 ± 155.4 | 5075.5 ± 272.9 | 1.00 ± 0.02 | 1.11 ± 0.02 | 1.21 ± 0.02 | 1.20 ± 0.04 | 1.17 ± 0.06 |
| VRR_S_S | 19.7 ± 0.3 | 19.4 ± 0.1 | 19.2 ± 0.7 | 19.3 ± 0.4 | 19.3 ± 0.0 | 19.1 ± 0.4 | 1.01 ± 0.02 | 1.02 ± 0.04 | 1.02 ± 0.03 | 1.02 ± 0.02 | 1.03 ± 0.03 |
| VRR_P_S | 112.0 ± 0.7 | 103.5 ± 0.7 | 104.9 ± 3.0 | 103.5 ± 0.8 | 111.1 ± 0.3 | 103.6 ± 1.0 | 1.08 ± 0.01 | 1.07 ± 0.03 | 1.08 ± 0.01 | 1.01 ± 0.01 | 1.08 ± 0.01 |
| VRR_S_P | 99.8 ± 9.0 | 93.3 ± 6.9 | 93.9 ± 7.3 | 93.5 ± 7.7 | 99.4 ± 9.0 | 94.4 ± 7.8 | 1.07 ± 0.13 | 1.06 ± 0.13 | 1.07 ± 0.13 | 1.00 ± 0.13 | 1.06 ± 0.13 |
| VRR_D_S | 151.3 ± 1.5 | 150.1 ± 5.9 | 146.0 ± 3.2 | 145.1 ± 1.0 | 165.2 ± 3.0 | 145.9 ± 2.0 | 1.01 ± 0.04 | 1.04 ± 0.03 | 1.04 ± 0.01 | 0.92 ± 0.02 | 1.04 ± 0.02 |
| VRR_P_P | 208.7 ± 6.3 | 169.4 ± 2.7 | 173.8 ± 1.5 | 172.3 ± 1.9 | 201.6 ± 4.8 | 174.1 ± 0.9 | 1.23 ± 0.04 | 1.20 ± 0.04 | 1.21 ± 0.04 | 1.04 ± 0.04 | 1.20 ± 0.04 |
| VRR_S_D | 143.9 ± 17.2 | 138.8 ± 17.1 | 137.1 ± 18.1 | 136.7 ± 17.5 | 154.5 ± 20.6 | 138.8 ± 16.0 | 1.04 ± 0.18 | 1.05 ± 0.19 | 1.05 ± 0.18 | 0.93 ± 0.17 | 1.04 ± 0.17 |
| VRR_D_P | 610.7 ± 10.0 | 437.4 ± 30.0 | 409.3 ± 23.1 | 412.5 ± 25.3 | 451.5 ± 3.3 | 411.4 ± 24.9 | 1.40 ± 0.10 | 1.49 ± 0.09 | 1.48 ± 0.09 | 1.35 ± 0.02 | 1.48 ± 0.09 |
| VRR_F_S | 330.1 ± 16.0 | 334.0 ± 15.6 | 293.8 ± 15.4 | 291.8 ± 16.3 | 293.1 ± 18.5 | 292.8 ± 18.2 | 0.99 ± 0.07 | 1.12 ± 0.08 | 1.13 ± 0.08 | 1.13 ± 0.09 | 1.13 ± 0.09 |
| VRR_P_D | 597.0 ± 7.1 | 431.1 ± 17.9 | 430.9 ± 16.9 | 437.5 ± 12.4 | 465.3 ± 30.3 | 438.4 ± 13.7 | 1.38 ± 0.06 | 1.39 ± 0.06 | 1.36 ± 0.04 | 1.28 ± 0.08 | 1.36 ± 0.05 |
| VRR_S_F | 313.6 ± 3.4 | 317.9 ± 4.2 | 275.5 ± 5.0 | 273.3 ± 2.5 | 269.3 ± 4.2 | 273.4 ± 1.6 | 0.99 ± 0.02 | 1.14 ± 0.02 | 1.15 ± 0.02 | 1.16 ± 0.02 | 1.15 ± 0.01 |
| VRR_D_D | 2629.1 ± 163.4 | 1779.0 ± 32.7 | 1347.2 ± 17.8 | 1188.6 ± 20.4 | 1157.9 ± 17.2 | 1155.7 ± 19.0 | 1.48 ± 0.10 | 1.95 ± 0.12 | 2.21 ± 0.14 | 2.27 ± 0.15 | 2.28 ± 0.15 |
| VRR_F_P | 2068.1 ± 155.5 | 1003.6 ± 17.9 | 843.3 ± 15.7 | 791.5 ± 10.2 | 784.6 ± 7.7 | 783.0 ± 12.9 | 2.06 ± 0.16 | 2.45 ± 0.19 | 2.61 ± 0.20 | 2.64 ± 0.20 | 2.64 ± 0.20 |
| VRR_G_S | 703.9 ± 4.7 | 730.6 ± 1.8 | 551.2 ± 2.9 | 558.6 ± 10.0 | 570.5 ± 2.4 | 557.5 ± 3.1 | 0.96 ± 0.01 | 1.28 ± 0.01 | 1.26 ± 0.02 | 1.23 ± 0.01 | 1.26 ± 0.01 |
| VRR_P_F | 1728.9 ± 81.6 | 1061.9 ± 13.7 | 1056.0 ± 8.3 | 912.4 ± 48.5 | 901.3 ± 54.4 | 909.1 ± 43.0 | 1.63 ± 0.08 | 1.64 ± 0.08 | 1.89 ± 0.13 | 1.92 ± 0.15 | 1.90 ± 0.13 |
| VRR_S_G | 719.1 ± 29.3 | 749.5 ± 21.7 | 569.8 ± 35.6 | 573.1 ± 37.0 | 587.6 ± 32.7 | 567.5 ± 23.0 | 0.96 ± 0.05 | 1.26 ± 0.09 | 1.25 ± 0.10 | 1.22 ± 0.08 | 1.27 ± 0.07 |
| VRR_D_F | 6033.5 ± 181.0 | 4016.8 ± 20.5 | 3344.9 ± 13.4 | 2912.5 ± 49.2 | 2840.6 ± 50.0 | 2834.3 ± 78.9 | 1.50 ± 0.05 | 1.80 ± 0.05 | 2.07 ± 0.07 | 2.12 ± 0.07 | 2.13 ± 0.09 |
| VRR_F_D | 6380.3 ± 53.5 | 4011.0 ± 94.1 | 3112.2 ± 60.5 | 2456.9 ± 39.9 | 2444.5 ± 48.9 | 2469.0 ± 98.9 | 1.59 ± 0.04 | 2.05 ± 0.04 | 2.60 ± 0.05 | 2.61 ± 0.06 | 2.58 ± 0.11 |
| VRR_G_P | 5096.7 ± 99.0 | 2727.6 ± 594.0 | 1769.3 ± 20.3 | 1488.9 ± 17.8 | 1482.6 ± 21.2 | 1489.8 ± 13.6 | 1.87 ± 0.41 | 2.88 ± 0.06 | 3.42 ± 0.08 | 3.44 ± 0.08 | 3.42 ± 0.07 |
| VRR_H_S | 1529.6 ± 32.3 | 1549.5 ± 13.4 | 1068.5 ± 3.5 | 1064.0 ± 8.0 | 1065.4 ± 4.8 | 1062.0 ± 1.6 | 0.99 ± 0.02 | 1.43 ± 0.03 | 1.44 ± 0.03 | 1.44 ± 0.03 | 1.44 ± 0.03 |
| VRR_P_G | 3993.4 ± 187.4 | 2514.7 ± 49.6 | 2216.0 ± 30.1 | 2038.7 ± 32.4 | 2034.6 ± 52.4 | 2031.1 ± 34.9 | 1.59 ± 0.08 | 1.80 ± 0.09 | 1.96 ± 0.10 | 1.96 ± 0.11 | 1.97 ± 0.10 |
| VRR_S_H | 1520.8 ± 6.2 | 1513.1 ± 7.4 | 1053.8 ± 4.7 | 1060.4 ± 10.2 | 1057.3 ± 4.4 | 1062.3 ± 6.2 | 1.01 ± 0.01 | 1.44 ± 0.01 | 1.43 ± 0.01 | 1.44 ± 0.01 | 1.43 ± 0.01 |
| VRR_D_G | 11920.1 ± 261.0 | 7893.2 ± 30.4 | 6789.5 ± 87.6 | 6003.3 ± 36.7 | 5935.3 ± 77.2 | 5900.2 ± 41.6 | 1.51 ± 0.03 | 1.76 ± 0.04 | 1.99 ± 0.05 | 2.01 ± 0.05 | 2.02 ± 0.05 |
| VRR_F_F | 17387.4 ± 227.4 | 10915.3 ± 81.8 | 7289.7 ± 268.1 | 5649.1 ± 91.5 | 5601.5 ± 79.2 | 5628.9 ± 89.1 | 1.59 ± 0.02 | 2.39 ± 0.09 | 3.08 ± 0.06 | 3.10 ± 0.06 | 3.09 ± 0.06 |
| VRR_G_D | 15615.3 ± 1288.4 | 7851.9 ± 32.6 | 5867.2 ± 37.4 | 4339.1 ± 23.4 | 4422.0 ± 219.7 | 4286.0 ± 18.7 | 1.99 ± 0.16 | 2.66 ± 0.22 | 3.60 ± 0.30 | 3.53 ± 0.34 | 3.64 ± 0.30 |
| VRR_H_P | 10069.6 ± 177.5 | 4793.8 ± 153.4 | 3757.4 ± 56.6 | 2658.8 ± 56.4 | 2597.6 ± 80.8 | 3384.5 ± 1336.8 | 2.10 ± 0.08 | 2.68 ± 0.06 | 3.79 ± 0.10 | 3.88 ± 0.14 | 2.98 ± 1.18 |
| VRR_I_S | 3114.2 ± 144.7 | 2948.9 ± 81.5 | 1854.5 ± 18.8 | 1710.4 ± 15.9 | 1712.7 ± 21.0 | 1714.4 ± 26.9 | 1.06 ± 0.06 | 1.68 ± 0.08 | 1.82 ± 0.09 | 1.82 ± 0.09 | 1.82 ± 0.09 |
| VRR_P_H | 7732.1 ± 435.9 | 5144.6 ± 75.4 | 4308.6 ± 78.6 | 3509.5 ± 116.1 | 3515.0 ± 106.5 | 3508.3 ± 157.1 | 1.50 ± 0.09 | 1.79 ± 0.11 | 2.20 ± 0.14 | 2.20 ± 0.14 | 2.20 ± 0.16 |
| VRR_S_I | 3100.2 ± 123.6 | 2973.0 ± 61.5 | 1828.7 ± 11.7 | 1698.8 ± 9.6 | 1694.6 ± 7.1 | 1691.7 ± 2.4 | 1.04 ± 0.05 | 1.70 ± 0.07 | 1.82 ± 0.07 | 1.83 ± 0.07 | 1.83 ± 0.07 |
| VRR_D_H | 26828.1 ± 92.0 | 12792.0 ± 13.6 | 12451.0 ± 135.2 | 10289.5 ± 169.5 | 10221.3 ± 209.6 | 10212.2 ± 157.8 | 2.10 ± 0.01 | 2.15 ± 0.02 | 2.61 ± 0.04 | 2.62 ± 0.05 | 2.63 ± 0.04 |
| VRR_F_G | 39234.7 ± 133.8 | 22819.3 ± 233.9 | 13598.7 ± 242.6 | 10335.3 ± 170.0 | 10308.7 ± 152.1 | 10339.1 ± 158.7 | 1.72 ± 0.02 | 2.89 ± 0.05 | 3.80 ± 0.06 | 3.81 ± 0.06 | 3.79 ± 0.06 |
| VRR_G_F | 47292.1 ± 168.3 | 22301.6 ± 937.2 | 12963.6 ± 204.8 | 8603.0 ± 115.1 | 8924.2 ± 677.9 | 8717.5 ± 274.4 | 2.12 ± 0.09 | 3.65 ± 0.06 | 5.50 ± 0.08 | 5.30 ± 0.40 | 5.42 ± 0.17 |
| VRR_H_D | 40075.2 ± 135.9 | 12776.7 ± 179.2 | 9701.8 ± 97.4 | 6758.9 ± 274.2 | 6954.6 ± 676.0 | 6621.0 ± 118.9 | 3.14 ± 0.05 | 4.13 ± 0.04 | 5.93 ± 0.24 | 5.76 ± 0.56 | 6.05 ± 0.11 |
| VRR_I_P | 24884.9 ± 740.9 | 8595.2 ± 35.9 | 6308.4 ± 31.6 | 4282.6 ± 56.9 | 4303.0 ± 70.8 | 4263.4 ± 83.2 | 2.90 ± 0.09 | 3.94 ± 0.12 | 5.81 ± 0.19 | 5.78 ± 0.20 | 5.84 ± 0.21 |
| VRR_J_S | 5509.7 ± 157.0 | 5456.1 ± 42.0 | 3176.5 ± 93.4 | 2697.9 ± 23.0 | 2709.1 ± 6.6 | 2695.2 ± 20.7 | 1.01 ± 0.03 | 1.73 ± 0.07 | 2.04 ± 0.06 | 2.03 ± 0.06 | 2.04 ± 0.06 |
| VRR_P_I | 12957.8 ± 200.7 | 8590.7 ± 46.7 | 6670.3 ± 117.7 | 5326.1 ± 140.5 | 5350.4 ± 181.4 | 5368.8 ± 175.4 | 1.51 ± 0.02 | 1.94 ± 0.05 | 2.43 ± 0.07 | 2.42 ± 0.09 | 2.41 ± 0.09 |
| VRR_S_J | 5533.6 ± 79.2 | 5551.3 ± 113.1 | 3157.0 ± 73.0 | 2708.9 ± 18.0 | 2719.5 ± 7.9 | 2709.0 ± 27.6 | 1.00 ± 0.02 | 1.75 ± 0.05 | 2.04 ± 0.03 | 2.03 ± 0.03 | 2.04 ± 0.04 |
| VRR_D_I | 49787.5 ± 302.7 | 19881.1 ± 138.5 | 18487.0 ± 137.6 | 14760.1 ± 440.0 | 15854.7 ± 1722.4 | 14572.7 ± 403.4 | 2.50 ± 0.02 | 2.69 ± 0.03 | 3.37 ± 0.10 | 3.14 ± 0.34 | 3.42 ± 0.10 |
| VRR_F_H | 76645.0 ± 106.5 | 36239.5 ± 26.0 | 25165.8 ± 612.0 | 25412.2 ± 8183.5 | 21165.7 ± 597.5 | 21043.2 ± 279.4 | 2.11 ± 0.00 | 3.05 ± 0.07 | 3.02 ± 0.97 | 3.62 ± 0.10 | 3.64 ± 0.05 |
| VRR_G_G | 100091.8 ± 15796.5 | 55399.1 ± 88.4 | 24636.8 ± 781.2 | 17058.5 ± 308.1 | 18040.8 ± 472.0 | 17799.5 ± 178.8 | 1.81 ± 0.29 | 4.06 ± 0.65 | 5.87 ± 0.93 | 5.55 ± 0.89 | 5.62 ± 0.89 |
| VRR_H_F | 87843.6 ± 484.0 | 36630.9 ± 173.8 | 21261.1 ± 156.0 | 16683.4 ± 6405.2 | 13013.2 ± 152.4 | 13006.8 ± 205.6 | 2.40 ± 0.02 | 4.13 ± 0.04 | 5.27 ± 2.02 | 6.75 ± 0.09 | 6.75 ± 0.11 |
| VRR_I_D | 80656.3 ± 9531.2 | 20261.6 ± 108.8 | 16660.7 ± 2655.5 | 9451.3 ± 277.5 | 9376.0 ± 260.4 | 9358.2 ± 198.5 | 3.98 ± 0.47 | 4.84 ± 0.96 | 8.53 ± 1.04 | 8.60 ± 1.04 | 8.62 ± 1.03 |
| VRR_J_P | 41452.8 ± 361.7 | 14170.2 ± 663.4 | 10340.3 ± 1086.5 | 7047.1 ± 1248.1 | 6908.0 ± 1030.7 | 6661.8 ± 814.0 | 2.93 ± 0.14 | 4.01 ± 0.42 | 5.88 ± 1.04 | 6.00 ± 0.90 | 6.22 ± 0.76 |
| VRR_K_S | 8961.7 ± 267.7 | 9261.5 ± 671.4 | 5060.4 ± 376.7 | 4145.7 ± 54.8 | 4169.8 ± 72.0 | 4366.6 ± 236.7 | 0.97 ± 0.08 | 1.77 ± 0.14 | 2.16 ± 0.07 | 2.15 ± 0.07 | 2.05 ± 0.13 |
| VRR_P_J | 27197.7 ± 150.2 | 13628.6 ± 69.4 | 9952.2 ± 74.4 | 9166.4 ± 2338.8 | 7753.6 ± 243.0 | 7718.1 ± 282.7 | 2.00 ± 0.01 | 2.73 ± 0.03 | 2.97 ± 0.76 | 3.51 ± 0.11 | 3.52 ± 0.13 |
| VRR_S_K | 8961.5 ± 322.0 | 8900.3 ± 24.0 | 4799.4 ± 95.4 | 4325.8 ± 347.7 | 4113.2 ± 20.3 | 4126.8 ± 36.6 | 1.01 ± 0.04 | 1.87 ± 0.08 | 2.07 ± 0.18 | 2.18 ± 0.08 | 2.17 ± 0.08 |
| VRR_S_S_SAMECENTER | 20.1 ± 0.1 | 20.1 ± 0.7 | 20.1 ± 0.7 | 20.7 ± 0.7 | 20.3 ± 0.4 | 20.1 ± 0.3 | 1.00 ± 0.04 | 1.00 ± 0.04 | 0.97 ± 0.03 | 0.99 ± 0.02 | 1.00 ± 0.02 |
| VRR_P_S_SAMECENTER | 85.1 ± 10.5 | 84.2 ± 9.8 | 84.9 ± 9.3 | 84.4 ± 10.3 | 86.2 ± 9.2 | 86.4 ± 7.9 | 1.01 ± 0.17 | 1.00 ± 0.16 | 1.01 ± 0.17 | 0.99 ± 0.16 | 0.99 ± 0.15 |
| VRR_S_P_SAMECENTER | 91.7 ± 1.2 | 90.6 ± 1.5 | 91.2 ± 1.1 | 90.9 ± 0.9 | 92.1 ± 2.1 | 92.5 ± 2.3 | 1.01 ± 0.02 | 1.01 ± 0.02 | 1.01 ± 0.02 | 1.00 ± 0.03 | 0.99 ± 0.03 |
| VRR_D_S_SAMECENTER | 142.9 ± 2.2 | 149.2 ± 13.4 | 142.8 ± 2.7 | 142.4 ± 0.8 | 151.3 ± 0.7 | 145.5 ± 0.8 | 0.96 ± 0.09 | 1.00 ± 0.02 | 1.00 ± 0.02 | 0.94 ± 0.02 | 0.98 ± 0.02 |
| VRR_P_P_SAMECENTER | 151.9 ± 13.7 | 152.5 ± 13.5 | 152.2 ± 10.9 | 151.8 ± 12.6 | 168.8 ± 10.4 | 147.1 ± 14.5 | 1.00 ± 0.13 | 1.00 ± 0.12 | 1.00 ± 0.12 | 0.90 ± 0.10 | 1.03 ± 0.14 |
| VRR_S_D_SAMECENTER | 137.4 ± 12.6 | 136.0 ± 15.3 | 139.0 ± 15.6 | 137.0 ± 12.4 | 144.3 ± 12.6 | 137.5 ± 14.9 | 1.01 ± 0.15 | 0.99 ± 0.14 | 1.00 ± 0.13 | 0.95 ± 0.12 | 1.00 ± 0.14 |
| VRR_D_P_SAMECENTER | 311.6 ± 18.3 | 317.0 ± 37.2 | 323.0 ± 15.7 | 332.6 ± 7.8 | 347.8 ± 16.2 | 327.5 ± 16.6 | 0.98 ± 0.13 | 0.96 ± 0.07 | 0.94 ± 0.06 | 0.90 ± 0.07 | 0.95 ± 0.07 |
| VRR_F_S_SAMECENTER | 209.9 ± 16.4 | 203.4 ± 21.0 | 194.5 ± 20.8 | 194.0 ± 21.3 | 202.0 ± 19.5 | 187.8 ± 24.4 | 1.03 ± 0.13 | 1.08 ± 0.14 | 1.08 ± 0.15 | 1.04 ± 0.13 | 1.12 ± 0.17 |
| VRR_P_D_SAMECENTER | 262.5 ± 7.2 | 275.3 ± 4.0 | 283.1 ± 17.3 | 279.8 ± 19.9 | 326.3 ± 12.4 | 292.0 ± 8.9 | 0.95 ± 0.03 | 0.93 ± 0.06 | 0.94 ± 0.07 | 0.80 ± 0.04 | 0.90 ± 0.04 |
| VRR_S_F_SAMECENTER | 205.7 ± 13.4 | 195.7 ± 16.1 | 190.7 ± 18.3 | 191.2 ± 16.6 | 199.0 ± 14.6 | 184.4 ± 19.5 | 1.05 ± 0.11 | 1.08 ± 0.13 | 1.08 ± 0.12 | 1.03 ± 0.10 | 1.12 ± 0.14 |
| VRR_D_D_SAMECENTER | 709.7 ± 64.6 | 696.4 ± 52.4 | 696.2 ± 68.7 | 702.6 ± 77.3 | 753.9 ± 46.1 | 705.0 ± 62.2 | 1.02 ± 0.12 | 1.02 ± 0.14 | 1.01 ± 0.14 | 0.94 ± 0.10 | 1.01 ± 0.13 |
| VRR_F_P_SAMECENTER | 566.1 ± 70.5 | 551.0 ± 75.6 | 533.5 ± 54.2 | 538.7 ± 71.4 | 604.1 ± 80.8 | 532.2 ± 62.8 | 1.03 ± 0.19 | 1.06 ± 0.17 | 1.05 ± 0.19 | 0.94 ± 0.17 | 1.06 ± 0.18 |
| VRR_G_S_SAMECENTER | 284.2 ± 22.9 | 277.5 ± 13.6 | 274.5 ± 12.3 | 272.7 ± 6.4 | 346.2 ± 37.5 | 249.8 ± 12.5 | 1.02 ± 0.10 | 1.04 ± 0.10 | 1.04 ± 0.09 | 0.82 ± 0.11 | 1.14 ± 0.11 |
| VRR_P_F_SAMECENTER | 528.8 ± 59.4 | 526.0 ± 35.6 | 497.0 ± 26.5 | 499.4 ± 36.3 | 558.1 ± 51.6 | 504.0 ± 37.5 | 1.01 ± 0.13 | 1.06 ± 0.13 | 1.06 ± 0.14 | 0.95 ± 0.14 | 1.05 ± 0.14 |
| VRR_S_G_SAMECENTER | 269.4 ± 29.9 | 263.5 ± 22.5 | 259.0 ± 14.2 | 259.4 ± 10.7 | 331.9 ± 31.6 | 244.0 ± 9.5 | 1.02 ± 0.14 | 1.04 ± 0.13 | 1.04 ± 0.12 | 0.81 ± 0.12 | 1.10 ± 0.13 |
| VRR_D_F_SAMECENTER | 1882.6 ± 15.5 | 1949.7 ± 56.8 | 1939.3 ± 20.9 | 1971.7 ± 35.9 | 1970.3 ± 36.8 | 1987.4 ± 51.4 | 0.97 ± 0.03 | 0.97 ± 0.01 | 0.95 ± 0.02 | 0.96 ± 0.02 | 0.95 ± 0.03 |
| VRR_F_D_SAMECENTER | 1892.7 ± 42.4 | 1949.7 ± 44.5 | 1917.9 ± 34.8 | 1937.3 ± 83.2 | 1976.0 ± 59.7 | 1978.1 ± 63.9 | 0.97 ± 0.03 | 0.99 ± 0.03 | 0.98 ± 0.05 | 0.96 ± 0.04 | 0.96 ± 0.04 |
| VRR_G_P_SAMECENTER | 985.6 ± 31.5 | 999.0 ± 23.3 | 987.2 ± 23.7 | 1038.3 ± 70.8 | 1052.1 ± 59.9 | 1050.0 ± 63.5 | 0.99 ± 0.04 | 1.00 ± 0.04 | 0.95 ± 0.07 | 0.94 ± 0.06 | 0.94 ± 0.06 |
| VRR_H_S_SAMECENTER | 456.1 ± 48.4 | 442.5 ± 40.0 | 447.3 ± 45.1 | 450.5 ± 45.7 | 522.0 ± 76.9 | 439.1 ± 36.0 | 1.03 ± 0.14 | 1.02 ± 0.15 | 1.01 ± 0.15 | 0.87 ± 0.16 | 1.04 ± 0.14 |
| VRR_P_G_SAMECENTER | 1022.3 ± 65.5 | 1046.7 ± 70.2 | 1015.9 ± 77.2 | 1081.4 ± 51.3 | 1075.2 ± 51.9 | 1082.7 ± 53.8 | 0.98 ± 0.09 | 1.01 ± 0.10 | 0.95 ± 0.08 | 0.95 ± 0.08 | 0.94 ± 0.08 |
| VRR_S_H_SAMECENTER | 457.1 ± 47.8 | 444.8 ± 37.8 | 447.5 ± 40.2 | 450.1 ± 40.0 | 521.5 ± 73.9 | 433.4 ± 33.8 | 1.03 ± 0.14 | 1.02 ± 0.14 | 1.02 ± 0.14 | 0.88 ± 0.15 | 1.05 ± 0.14 |
| VRR_D_G_SAMECENTER | 4237.5 ± 10.6 | 4190.2 ± 17.5 | 4281.7 ± 94.4 | 4531.1 ± 111.8 | 4488.8 ± 74.8 | 4500.8 ± 58.5 | 1.01 ± 0.00 | 0.99 ± 0.02 | 0.94 ± 0.02 | 0.94 ± 0.02 | 0.94 ± 0.01 |
| VRR_F_F_SAMECENTER | 5018.4 ± 19.0 | 5067.3 ± 118.2 | 5055.9 ± 78.3 | 5611.4 ± 234.6 | 5603.6 ± 129.0 | 5584.0 ± 83.4 | 0.99 ± 0.02 | 0.99 ± 0.02 | 0.89 ± 0.04 | 0.90 ± 0.02 | 0.90 ± 0.01 |
| VRR_G_D_SAMECENTER | 4210.8 ± 56.1 | 4273.0 ± 30.3 | 4282.1 ± 27.2 | 4486.4 ± 45.6 | 4449.4 ± 84.3 | 4429.9 ± 73.8 | 0.99 ± 0.01 | 0.98 ± 0.01 | 0.94 ± 0.02 | 0.95 ± 0.02 | 0.95 ± 0.02 |
| VRR_H_P_SAMECENTER | 2261.7 ± 30.2 | 2310.0 ± 31.4 | 2288.1 ± 11.2 | 2228.1 ± 29.5 | 2238.7 ± 27.6 | 2245.9 ± 37.4 | 0.98 ± 0.02 | 0.99 ± 0.01 | 1.02 ± 0.02 | 1.01 ± 0.02 | 1.01 ± 0.02 |
| VRR_I_S_SAMECENTER | 807.3 ± 35.5 | 809.6 ± 31.6 | 798.4 ± 28.8 | 758.7 ± 12.6 | 752.5 ± 6.4 | 750.3 ± 8.4 | 1.00 ± 0.06 | 1.01 ± 0.06 | 1.06 ± 0.05 | 1.07 ± 0.05 | 1.08 ± 0.05 |
| VRR_P_H_SAMECENTER | 2276.2 ± 34.3 | 2290.9 ± 24.5 | 2322.2 ± 37.8 | 2337.9 ± 3.0 | 2388.4 ± 108.9 | 2371.2 ± 77.7 | 0.99 ± 0.02 | 0.98 ± 0.02 | 0.97 ± 0.01 | 0.95 ± 0.05 | 0.96 ± 0.03 |
| VRR_S_I_SAMECENTER | 784.9 ± 30.9 | 810.3 ± 32.8 | 774.2 ± 30.3 | 742.1 ± 21.0 | 748.2 ± 22.9 | 746.8 ± 10.3 | 0.97 ± 0.05 | 1.01 ± 0.06 | 1.06 ± 0.05 | 1.05 ± 0.05 | 1.05 ± 0.04 |
| VRR_D_H_SAMECENTER | 6950.2 ± 62.2 | 7084.1 ± 136.0 | 7219.1 ± 81.9 | 8467.3 ± 152.5 | 8506.4 ± 143.9 | 8505.3 ± 150.9 | 0.98 ± 0.02 | 0.96 ± 0.01 | 0.82 ± 0.02 | 0.82 ± 0.02 | 0.82 ± 0.02 |
| VRR_F_G_SAMECENTER | 8999.9 ± 349.6 | 9082.9 ± 279.6 | 9236.8 ± 259.3 | 9825.5 ± 204.5 | 9771.5 ± 218.1 | 9780.6 ± 212.4 | 0.99 ± 0.05 | 0.97 ± 0.05 | 0.92 ± 0.04 | 0.92 ± 0.04 | 0.92 ± 0.04 |
| VRR_G_F_SAMECENTER | 8862.0 ± 248.8 | 9270.4 ± 61.6 | 9234.2 ± 114.2 | 9914.3 ± 199.9 | 9897.4 ± 222.9 | 9890.1 ± 193.4 | 0.96 ± 0.03 | 0.96 ± 0.03 | 0.89 ± 0.03 | 0.90 ± 0.03 | 0.90 ± 0.03 |
| VRR_H_D_SAMECENTER | 6940.0 ± 190.8 | 7059.6 ± 227.7 | 7281.6 ± 179.3 | 7723.3 ± 221.3 | 7742.2 ± 257.1 | 7755.9 ± 265.1 | 0.98 ± 0.04 | 0.95 ± 0.04 | 0.90 ± 0.04 | 0.90 ± 0.04 | 0.89 ± 0.04 |
| VRR_I_P_SAMECENTER | 3955.5 ± 93.2 | 4033.1 ± 77.1 | 4040.7 ± 49.2 | 3702.4 ± 52.0 | 3731.6 ± 102.3 | 3715.0 ± 100.2 | 0.98 ± 0.03 | 0.98 ± 0.03 | 1.07 ± 0.03 | 1.06 ± 0.04 | 1.06 ± 0.04 |
| VRR_J_S_SAMECENTER | 1745.3 ± 122.9 | 1733.5 ± 112.5 | 1758.3 ± 134.5 | 1478.9 ± 125.4 | 1422.4 ± 120.4 | 1451.4 ± 129.9 | 1.01 ± 0.10 | 0.99 ± 0.10 | 1.18 ± 0.13 | 1.23 ± 0.14 | 1.20 ± 0.14 |
| VRR_P_I_SAMECENTER | 3952.9 ± 103.8 | 3994.2 ± 55.2 | 3952.0 ± 24.9 | 4077.0 ± 68.1 | 4127.4 ± 54.2 | 4121.8 ± 49.5 | 0.99 ± 0.03 | 1.00 ± 0.03 | 0.97 ± 0.03 | 0.96 ± 0.03 | 0.96 ± 0.03 |
| VRR_S_J_SAMECENTER | 1771.8 ± 108.8 | 1817.4 ± 114.6 | 1776.9 ± 111.9 | 1543.6 ± 139.0 | 1505.1 ± 151.2 | 1450.4 ± 72.0 | 0.97 ± 0.09 | 1.00 ± 0.09 | 1.15 ± 0.13 | 1.18 ± 0.14 | 1.22 ± 0.10 |
| VRR_D_I_SAMECENTER | 11785.0 ± 221.8 | 12248.3 ± 949.5 | 12270.2 ± 713.3 | 13090.3 ± 794.1 | 12681.3 ± 181.7 | 12534.5 ± 73.7 | 0.96 ± 0.08 | 0.96 ± 0.06 | 0.90 ± 0.06 | 0.93 ± 0.02 | 0.94 ± 0.02 |
| VRR_F_H_SAMECENTER | 15926.3 ± 276.4 | 15986.2 ± 130.9 | 15837.2 ± 258.1 | 18656.7 ± 398.7 | 18526.9 ± 262.4 | 18560.9 ± 270.4 | 1.00 ± 0.02 | 1.01 ± 0.02 | 0.85 ± 0.02 | 0.86 ± 0.02 | 0.86 ± 0.02 |
| VRR_G_G_SAMECENTER | 16659.2 ± 512.8 | 17024.3 ± 308.2 | 16754.0 ± 427.0 | 17361.1 ± 173.9 | 17445.5 ± 304.6 | 17482.0 ± 82.8 | 0.98 ± 0.03 | 0.99 ± 0.04 | 0.96 ± 0.03 | 0.95 ± 0.03 | 0.95 ± 0.03 |
| VRR_H_F_SAMECENTER | 15419.5 ± 460.8 | 15456.1 ± 273.8 | 15872.4 ± 456.6 | 15527.5 ± 241.4 | 15767.0 ± 225.9 | 15805.9 ± 285.7 | 1.00 ± 0.03 | 0.97 ± 0.04 | 0.99 ± 0.03 | 0.98 ± 0.03 | 0.98 ± 0.03 |
| VRR_I_D_SAMECENTER | 11937.4 ± 229.3 | 12163.0 ± 332.9 | 12275.5 ± 551.1 | 11367.5 ± 250.5 | 11678.8 ± 378.1 | 11581.4 ± 115.2 | 0.98 ± 0.03 | 0.97 ± 0.05 | 1.05 ± 0.03 | 1.02 ± 0.04 | 1.03 ± 0.02 |
| VRR_J_P_SAMECENTER | 6939.8 ± 126.8 | 6908.7 ± 99.0 | 7210.6 ± 174.9 | 6470.3 ± 30.6 | 6442.0 ± 40.2 | 6466.0 ± 101.7 | 1.00 ± 0.02 | 0.96 ± 0.03 | 1.07 ± 0.02 | 1.08 ± 0.02 | 1.07 ± 0.03 |
| VRR_K_S_SAMECENTER | 3034.6 ± 66.1 | 3026.0 ± 25.5 | 2478.4 ± 17.9 | 2149.8 ± 55.8 | 2141.2 ± 20.6 | 2140.4 ± 82.6 | 1.00 ± 0.02 | 1.22 ± 0.03 | 1.41 ± 0.05 | 1.42 ± 0.03 | 1.42 ± 0.06 |
| VRR_P_J_SAMECENTER | 6825.5 ± 37.5 | 6730.2 ± 22.7 | 6857.9 ± 82.4 | 6506.9 ± 65.0 | 6531.1 ± 149.0 | 6457.4 ± 124.9 | 1.01 ± 0.01 | 1.00 ± 0.01 | 1.05 ± 0.01 | 1.05 ± 0.02 | 1.06 ± 0.02 |
| VRR_S_K_SAMECENTER | 3007.2 ± 0.7 | 3006.5 ± 15.2 | 2541.9 ± 137.5 | 2154.3 ± 40.5 | 2118.9 ± 27.6 | 2140.9 ± 43.8 | 1.00 ± 0.01 | 1.18 ± 0.06 | 1.40 ± 0.03 | 1.42 ± 0.02 | 1.40 ± 0.03 |

### Per kernel: double, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 2276.0 ± 60.2 | 2191.6 ± 130.3 | 1978.3 ± 233.6 | 1905.4 ± 234.8 | 2002.1 ± 82.3 | 1959.9 ± 62.6 | 1.04 ± 0.07 | 1.15 ± 0.14 | 1.19 ± 0.15 | 1.14 ± 0.06 | 1.16 ± 0.05 |
| HRR_D_P | 3468.2 ± 415.9 | 3510.2 ± 241.5 | 3466.0 ± 118.5 | 3271.4 ± 52.9 | 3255.3 ± 38.8 | 3162.1 ± 105.2 | 0.99 ± 0.14 | 1.00 ± 0.12 | 1.06 ± 0.13 | 1.07 ± 0.13 | 1.10 ± 0.14 |
| HRR_P_D | 3459.7 ± 263.2 | 3507.7 ± 265.1 | 3261.9 ± 360.4 | 3183.8 ± 182.0 | 3075.2 ± 97.6 | 2944.4 ± 220.3 | 0.99 ± 0.11 | 1.06 ± 0.14 | 1.09 ± 0.10 | 1.13 ± 0.09 | 1.18 ± 0.13 |
| HRR_D_D | 9804.7 ± 341.7 | 8106.9 ± 282.9 | 6778.9 ± 141.2 | 6398.0 ± 586.0 | 5644.2 ± 105.5 | 5640.7 ± 142.2 | 1.21 ± 0.06 | 1.45 ± 0.06 | 1.53 ± 0.15 | 1.74 ± 0.07 | 1.74 ± 0.07 |
| HRR_F_P | 6812.8 ± 163.8 | 6088.2 ± 219.3 | 5521.3 ± 224.3 | 5572.1 ± 327.8 | 4903.1 ± 96.5 | 4917.3 ± 88.1 | 1.12 ± 0.05 | 1.23 ± 0.06 | 1.22 ± 0.08 | 1.39 ± 0.04 | 1.39 ± 0.04 |
| HRR_P_F | 7004.7 ± 158.4 | 6329.4 ± 545.5 | 6059.4 ± 242.2 | 5798.3 ± 312.2 | 4957.3 ± 274.9 | 5135.6 ± 54.1 | 1.11 ± 0.10 | 1.16 ± 0.05 | 1.21 ± 0.07 | 1.41 ± 0.08 | 1.36 ± 0.03 |
| HRR_D_F | 22087.8 ± 1458.0 | 23017.7 ± 1015.9 | 16119.5 ± 1378.4 | 14416.8 ± 160.0 | 8878.1 ± 107.0 | 9019.7 ± 86.2 | 0.96 ± 0.08 | 1.37 ± 0.15 | 1.53 ± 0.10 | 2.49 ± 0.17 | 2.45 ± 0.16 |
| HRR_F_D | 21584.7 ± 892.3 | 21293.2 ± 910.2 | 17679.6 ± 726.2 | 13937.4 ± 1364.8 | 8851.0 ± 85.9 | 8926.0 ± 163.0 | 1.01 ± 0.06 | 1.22 ± 0.07 | 1.55 ± 0.16 | 2.44 ± 0.10 | 2.42 ± 0.11 |
| HRR_G_P | 14819.8 ± 179.6 | 12812.0 ± 150.6 | 10814.4 ± 243.5 | 9826.4 ± 283.6 | 7897.4 ± 125.4 | 7774.1 ± 120.6 | 1.16 ± 0.02 | 1.37 ± 0.04 | 1.51 ± 0.05 | 1.88 ± 0.04 | 1.91 ± 0.04 |
| HRR_P_G | 15258.8 ± 216.0 | 15578.5 ± 345.3 | 11591.7 ± 206.5 | 10522.8 ± 133.0 | 8002.6 ± 89.7 | 7860.2 ± 130.8 | 0.98 ± 0.03 | 1.32 ± 0.03 | 1.45 ± 0.03 | 1.91 ± 0.03 | 1.94 ± 0.04 |
| HRR_D_G | 34020.5 ± 1054.7 | 33155.4 ± 1358.6 | 30333.9 ± 931.8 | 26304.7 ± 660.9 | 15238.8 ± 276.4 | 15235.5 ± 262.1 | 1.03 ± 0.05 | 1.12 ± 0.05 | 1.29 ± 0.05 | 2.23 ± 0.08 | 2.23 ± 0.08 |
| HRR_F_F | 36350.9 ± 650.2 | 39237.0 ± 590.9 | 34897.0 ± 504.1 | 28420.4 ± 199.8 | 17397.9 ± 481.2 | 17214.1 ± 536.9 | 0.93 ± 0.02 | 1.04 ± 0.02 | 1.28 ± 0.02 | 2.09 ± 0.07 | 2.11 ± 0.08 |
| HRR_G_D | 33859.3 ± 457.8 | 36094.3 ± 332.2 | 29115.5 ± 672.7 | 26494.4 ± 1240.7 | 15329.2 ± 195.1 | 15210.5 ± 287.8 | 0.94 ± 0.02 | 1.16 ± 0.03 | 1.28 ± 0.06 | 2.21 ± 0.04 | 2.23 ± 0.05 |
| HRR_H_P | 31183.6 ± 1440.2 | 30659.1 ± 714.7 | 24557.1 ± 982.5 | 22282.4 ± 934.8 | 12786.9 ± 117.1 | 12942.4 ± 139.3 | 1.02 ± 0.05 | 1.27 ± 0.08 | 1.40 ± 0.09 | 2.44 ± 0.11 | 2.41 ± 0.11 |
| HRR_P_H | 33478.2 ± 1473.4 | 30319.6 ± 2804.2 | 24847.8 ± 852.4 | 22721.7 ± 1294.7 | 12998.8 ± 197.9 | 13256.8 ± 333.7 | 1.10 ± 0.11 | 1.35 ± 0.08 | 1.47 ± 0.11 | 2.58 ± 0.12 | 2.53 ± 0.13 |
| HRR_D_H | 53561.7 ± 1011.0 | 55329.7 ± 821.3 | 47195.5 ± 921.9 | 42914.1 ± 777.9 | 26824.7 ± 371.8 | 26682.7 ± 189.6 | 0.97 ± 0.02 | 1.13 ± 0.03 | 1.25 ± 0.03 | 2.00 ± 0.05 | 2.01 ± 0.04 |
| HRR_F_G | 65790.3 ± 1043.9 | 63995.7 ± 1421.9 | 56275.0 ± 1251.8 | 48182.5 ± 883.1 | 29956.7 ± 979.3 | 29406.7 ± 2294.8 | 1.03 ± 0.03 | 1.17 ± 0.03 | 1.37 ± 0.03 | 2.20 ± 0.08 | 2.24 ± 0.18 |
| HRR_G_F | 66912.0 ± 955.8 | 64004.3 ± 1167.1 | 54648.1 ± 1249.1 | 47988.7 ± 1454.2 | 27617.3 ± 969.4 | 29106.3 ± 2321.4 | 1.05 ± 0.02 | 1.22 ± 0.03 | 1.39 ± 0.05 | 2.42 ± 0.09 | 2.30 ± 0.19 |
| HRR_H_D | 50721.3 ± 413.9 | 54053.4 ± 551.4 | 47360.8 ± 378.5 | 43266.1 ± 718.2 | 25810.1 ± 293.6 | 27091.1 ± 2189.0 | 0.94 ± 0.01 | 1.07 ± 0.01 | 1.17 ± 0.02 | 1.97 ± 0.03 | 1.87 ± 0.15 |
| HRR_I_P | 43021.1 ± 955.2 | 47042.1 ± 758.2 | 35567.3 ± 648.8 | 31600.8 ± 853.4 | 21560.8 ± 1203.6 | 20780.8 ± 266.2 | 0.91 ± 0.03 | 1.21 ± 0.03 | 1.36 ± 0.05 | 2.00 ± 0.12 | 2.07 ± 0.05 |
| HRR_P_I | 45212.5 ± 1575.3 | 45932.7 ± 756.6 | 36946.8 ± 901.1 | 32738.3 ± 183.6 | 21034.9 ± 260.6 | 20712.0 ± 324.0 | 0.98 ± 0.04 | 1.22 ± 0.05 | 1.38 ± 0.05 | 2.15 ± 0.08 | 2.18 ± 0.08 |
| HRR_D_I | 87583.1 ± 1055.0 | 83985.7 ± 354.1 | 66793.3 ± 1341.1 | 56983.6 ± 406.5 | 40662.2 ± 3098.8 | 38898.1 ± 1732.5 | 1.04 ± 0.01 | 1.31 ± 0.03 | 1.54 ± 0.02 | 2.15 ± 0.17 | 2.25 ± 0.10 |
| HRR_F_H | 99321.9 ± 1403.7 | 97647.5 ± 2795.7 | 81140.6 ± 1576.0 | 68662.3 ± 658.5 | 39481.6 ± 2089.5 | 38703.7 ± 2889.8 | 1.02 ± 0.03 | 1.22 ± 0.03 | 1.45 ± 0.02 | 2.52 ± 0.14 | 2.57 ± 0.20 |
| HRR_G_G | 108940.1 ± 1151.7 | 116813.5 ± 13392.6 | 92422.5 ± 2011.9 | 72063.7 ± 450.6 | 42834.7 ± 3608.8 | 41676.7 ± 1268.9 | 0.93 ± 0.11 | 1.18 ± 0.03 | 1.51 ± 0.02 | 2.54 ± 0.22 | 2.61 ± 0.08 |
| HRR_H_F | 99885.1 ± 1457.6 | 101311.5 ± 3807.3 | 82244.5 ± 598.7 | 68830.4 ± 1070.9 | 40028.8 ± 4086.9 | 39865.0 ± 2936.0 | 0.99 ± 0.04 | 1.21 ± 0.02 | 1.45 ± 0.03 | 2.50 ± 0.26 | 2.51 ± 0.19 |
| HRR_I_D | 86548.5 ± 793.9 | 82874.6 ± 1758.8 | 66742.3 ± 179.8 | 57383.9 ± 443.1 | 38901.4 ± 1385.7 | 36987.3 ± 1701.5 | 1.04 ± 0.02 | 1.30 ± 0.01 | 1.51 ± 0.02 | 2.22 ± 0.08 | 2.34 ± 0.11 |
| HRR_J_P | 67762.6 ± 1845.6 | 69416.6 ± 698.3 | 50384.8 ± 919.9 | 45692.4 ± 817.8 | 31635.0 ± 1261.6 | 33861.5 ± 2927.6 | 0.98 ± 0.03 | 1.34 ± 0.04 | 1.48 ± 0.05 | 2.14 ± 0.10 | 2.00 ± 0.18 |
| HRR_P_J | 65990.9 ± 1443.8 | 69878.0 ± 783.8 | 51299.3 ± 855.5 | 45176.5 ± 1251.2 | 32070.8 ± 2868.4 | 32746.1 ± 1707.8 | 0.94 ± 0.02 | 1.29 ± 0.04 | 1.46 ± 0.05 | 2.06 ± 0.19 | 2.02 ± 0.11 |
| HRR_P_P_SAMECENTER | 1814.8 ± 172.3 | 1888.6 ± 124.2 | 1654.6 ± 21.6 | 1709.0 ± 124.8 | 1685.4 ± 32.4 | 1639.0 ± 50.3 | 0.96 ± 0.11 | 1.10 ± 0.11 | 1.06 ± 0.13 | 1.08 ± 0.10 | 1.11 ± 0.11 |
| HRR_D_P_SAMECENTER | 2856.3 ± 151.1 | 2819.6 ± 46.0 | 2877.1 ± 29.2 | 2865.4 ± 29.2 | 2740.8 ± 121.4 | 2387.0 ± 58.2 | 1.01 ± 0.06 | 0.99 ± 0.05 | 1.00 ± 0.05 | 1.04 ± 0.07 | 1.20 ± 0.07 |
| HRR_P_D_SAMECENTER | 2738.1 ± 141.9 | 2857.8 ± 55.5 | 2889.7 ± 74.7 | 2875.1 ± 47.2 | 2353.6 ± 85.5 | 2436.7 ± 56.4 | 0.96 ± 0.05 | 0.95 ± 0.05 | 0.95 ± 0.05 | 1.16 ± 0.07 | 1.12 ± 0.06 |
| HRR_D_D_SAMECENTER | 3620.5 ± 92.6 | 3807.1 ± 100.4 | 3728.7 ± 163.5 | 3740.2 ± 190.9 | 3102.8 ± 95.8 | 3121.2 ± 9.1 | 0.95 ± 0.03 | 0.97 ± 0.05 | 0.97 ± 0.06 | 1.17 ± 0.05 | 1.16 ± 0.03 |
| HRR_F_P_SAMECENTER | 3577.9 ± 173.7 | 3752.1 ± 44.0 | 3760.8 ± 94.7 | 3710.2 ± 113.6 | 2888.7 ± 44.0 | 2569.1 ± 38.3 | 0.95 ± 0.05 | 0.95 ± 0.05 | 0.96 ± 0.06 | 1.24 ± 0.06 | 1.39 ± 0.07 |
| HRR_P_F_SAMECENTER | 3471.0 ± 79.7 | 3596.8 ± 125.1 | 3533.7 ± 116.3 | 3527.8 ± 73.5 | 2886.1 ± 242.5 | 2932.2 ± 144.9 | 0.97 ± 0.04 | 0.98 ± 0.04 | 0.98 ± 0.03 | 1.20 ± 0.10 | 1.18 ± 0.06 |
| HRR_D_F_SAMECENTER | 5485.5 ± 303.9 | 5394.8 ± 370.3 | 5558.9 ± 447.4 | 5523.1 ± 419.5 | 5098.2 ± 93.1 | 5026.2 ± 37.5 | 1.02 ± 0.09 | 0.99 ± 0.10 | 0.99 ± 0.09 | 1.08 ± 0.06 | 1.09 ± 0.06 |
| HRR_F_D_SAMECENTER | 5381.2 ± 28.7 | 5327.3 ± 80.9 | 5463.9 ± 88.8 | 5455.4 ± 15.3 | 5007.3 ± 145.0 | 4847.1 ± 207.7 | 1.01 ± 0.02 | 0.98 ± 0.02 | 0.99 ± 0.01 | 1.07 ± 0.03 | 1.11 ± 0.05 |
| HRR_G_P_SAMECENTER | 5351.0 ± 461.0 | 5405.3 ± 637.3 | 5391.9 ± 544.1 | 5336.3 ± 573.2 | 4358.6 ± 33.0 | 4189.8 ± 121.4 | 0.99 ± 0.14 | 0.99 ± 0.13 | 1.00 ± 0.14 | 1.23 ± 0.11 | 1.28 ± 0.12 |
| HRR_P_G_SAMECENTER | 4953.4 ± 280.0 | 5055.6 ± 368.1 | 5089.2 ± 253.2 | 4997.6 ± 345.5 | 4343.1 ± 27.1 | 4355.9 ± 40.2 | 0.98 ± 0.09 | 0.97 ± 0.07 | 0.99 ± 0.09 | 1.14 ± 0.06 | 1.14 ± 0.07 |
| HRR_D_G_SAMECENTER | 10124.2 ± 89.8 | 9067.7 ± 516.7 | 9930.8 ± 886.6 | 8322.9 ± 320.0 | 7564.6 ± 155.6 | 7730.9 ± 180.2 | 1.12 ± 0.06 | 1.02 ± 0.09 | 1.22 ± 0.05 | 1.34 ± 0.03 | 1.31 ± 0.03 |
| HRR_F_F_SAMECENTER | 9676.4 ± 67.7 | 9618.6 ± 57.4 | 9906.1 ± 97.2 | 8562.7 ± 229.5 | 7990.2 ± 178.7 | 8001.7 ± 45.5 | 1.01 ± 0.01 | 0.98 ± 0.01 | 1.13 ± 0.03 | 1.21 ± 0.03 | 1.21 ± 0.01 |
| HRR_G_D_SAMECENTER | 9977.4 ± 107.9 | 8745.5 ± 117.4 | 9294.9 ± 587.3 | 8345.8 ± 200.2 | 7783.8 ± 269.0 | 7642.4 ± 105.2 | 1.14 ± 0.02 | 1.07 ± 0.07 | 1.20 ± 0.03 | 1.28 ± 0.05 | 1.31 ± 0.02 |
| HRR_H_P_SAMECENTER | 8615.9 ± 140.4 | 8011.5 ± 158.5 | 8834.1 ± 217.4 | 7373.8 ± 404.6 | 6786.6 ± 66.8 | 6883.5 ± 174.0 | 1.08 ± 0.03 | 0.98 ± 0.03 | 1.17 ± 0.07 | 1.27 ± 0.02 | 1.25 ± 0.04 |
| HRR_P_H_SAMECENTER | 8563.4 ± 42.7 | 7841.9 ± 104.7 | 8264.3 ± 102.5 | 6919.8 ± 23.1 | 6769.9 ± 98.3 | 6788.3 ± 33.6 | 1.09 ± 0.02 | 1.04 ± 0.01 | 1.24 ± 0.01 | 1.26 ± 0.02 | 1.26 ± 0.01 |
| HRR_D_H_SAMECENTER | 16395.8 ± 498.8 | 13932.2 ± 781.1 | 14864.0 ± 728.3 | 14113.7 ± 351.7 | 12539.3 ± 615.9 | 12258.9 ± 29.7 | 1.18 ± 0.08 | 1.10 ± 0.06 | 1.16 ± 0.05 | 1.31 ± 0.08 | 1.34 ± 0.04 |
| HRR_F_G_SAMECENTER | 16460.5 ± 715.1 | 17925.0 ± 842.0 | 16378.0 ± 1685.9 | 15238.9 ± 706.6 | 12904.2 ± 165.5 | 12747.6 ± 112.8 | 0.92 ± 0.06 | 1.01 ± 0.11 | 1.08 ± 0.07 | 1.28 ± 0.06 | 1.29 ± 0.06 |
| HRR_G_F_SAMECENTER | 16883.2 ± 672.4 | 16069.9 ± 1447.5 | 14608.9 ± 153.3 | 17163.2 ± 424.8 | 12962.1 ± 144.2 | 13001.6 ± 334.2 | 1.05 ± 0.10 | 1.16 ± 0.05 | 0.98 ± 0.05 | 1.30 ± 0.05 | 1.30 ± 0.06 |
| HRR_H_D_SAMECENTER | 16581.9 ± 339.5 | 16389.7 ± 530.3 | 15931.8 ± 446.4 | 14027.5 ± 182.8 | 11893.6 ± 127.2 | 11978.2 ± 154.2 | 1.01 ± 0.04 | 1.04 ± 0.04 | 1.18 ± 0.03 | 1.39 ± 0.03 | 1.38 ± 0.03 |
| HRR_I_P_SAMECENTER | 14296.0 ± 510.3 | 13900.4 ± 456.0 | 15048.9 ± 482.1 | 12469.7 ± 616.1 | 10666.0 ± 682.8 | 10393.3 ± 322.9 | 1.03 ± 0.05 | 0.95 ± 0.05 | 1.15 ± 0.07 | 1.34 ± 0.10 | 1.38 ± 0.07 |
| HRR_P_I_SAMECENTER | 14223.0 ± 514.6 | 13767.7 ± 316.8 | 14025.9 ± 587.5 | 13709.7 ± 1323.8 | 10283.9 ± 38.1 | 10153.4 ± 217.6 | 1.03 ± 0.04 | 1.01 ± 0.06 | 1.04 ± 0.11 | 1.38 ± 0.05 | 1.40 ± 0.06 |
| HRR_D_I_SAMECENTER | 26651.3 ± 805.4 | 30715.0 ± 775.9 | 24325.9 ± 369.3 | 23616.6 ± 1578.4 | 17909.2 ± 189.3 | 17973.4 ± 147.5 | 0.87 ± 0.03 | 1.10 ± 0.04 | 1.13 ± 0.08 | 1.49 ± 0.05 | 1.48 ± 0.05 |
| HRR_F_H_SAMECENTER | 27063.8 ± 120.1 | 33216.7 ± 1168.0 | 25686.4 ± 548.2 | 26234.5 ± 458.1 | 20585.9 ± 1552.3 | 20564.1 ± 1077.3 | 0.81 ± 0.03 | 1.05 ± 0.02 | 1.03 ± 0.02 | 1.31 ± 0.10 | 1.32 ± 0.07 |
| HRR_G_G_SAMECENTER | 29539.7 ± 553.9 | 34973.9 ± 332.5 | 30126.9 ± 341.8 | 26484.0 ± 1243.0 | 21493.3 ± 1223.2 | 21437.2 ± 1292.6 | 0.84 ± 0.02 | 0.98 ± 0.02 | 1.12 ± 0.06 | 1.37 ± 0.08 | 1.38 ± 0.09 |
| HRR_H_F_SAMECENTER | 28195.1 ± 531.9 | 32409.5 ± 732.6 | 25590.9 ± 1408.3 | 26323.5 ± 618.9 | 19368.8 ± 458.2 | 19424.0 ± 312.7 | 0.87 ± 0.03 | 1.10 ± 0.06 | 1.07 ± 0.03 | 1.46 ± 0.04 | 1.45 ± 0.04 |
| HRR_I_D_SAMECENTER | 27242.1 ± 533.7 | 31922.7 ± 777.8 | 24362.8 ± 1949.5 | 24109.2 ± 1035.0 | 17929.5 ± 605.4 | 18387.5 ± 489.5 | 0.85 ± 0.03 | 1.12 ± 0.09 | 1.13 ± 0.05 | 1.52 ± 0.06 | 1.48 ± 0.05 |
| HRR_J_P_SAMECENTER | 24027.2 ± 327.9 | 28641.1 ± 810.4 | 21351.9 ± 779.0 | 22600.1 ± 74.2 | 15142.8 ± 263.0 | 15303.9 ± 477.8 | 0.84 ± 0.03 | 1.13 ± 0.04 | 1.06 ± 0.01 | 1.59 ± 0.04 | 1.57 ± 0.05 |
| HRR_P_J_SAMECENTER | 22984.7 ± 553.1 | 28741.0 ± 566.3 | 21863.1 ± 896.3 | 21782.0 ± 709.0 | 15844.2 ± 922.3 | 15643.8 ± 595.7 | 0.80 ± 0.02 | 1.05 ± 0.05 | 1.06 ± 0.04 | 1.45 ± 0.09 | 1.47 ± 0.07 |
| VRR_S_S | 110.4 ± 9.9 | 111.9 ± 12.1 | 114.6 ± 17.9 | 104.5 ± 0.9 | 104.3 ± 1.3 | 106.4 ± 2.4 | 0.99 ± 0.14 | 0.96 ± 0.17 | 1.06 ± 0.10 | 1.06 ± 0.10 | 1.04 ± 0.10 |
| VRR_P_S | 1045.1 ± 93.9 | 1036.4 ± 6.0 | 1039.7 ± 19.0 | 1033.0 ± 14.9 | 992.2 ± 7.5 | 1027.9 ± 10.1 | 1.01 ± 0.09 | 1.01 ± 0.09 | 1.01 ± 0.09 | 1.05 ± 0.09 | 1.02 ± 0.09 |
| VRR_S_P | 1017.4 ± 34.8 | 1093.7 ± 70.3 | 1050.0 ± 27.3 | 1052.7 ± 31.0 | 990.7 ± 6.4 | 1087.2 ± 37.2 | 0.93 ± 0.07 | 0.97 ± 0.04 | 0.97 ± 0.04 | 1.03 ± 0.04 | 0.94 ± 0.05 |
| VRR_D_S | 1683.5 ± 195.3 | 2046.5 ± 162.2 | 1680.4 ± 157.8 | 1653.1 ± 174.8 | 1500.6 ± 16.6 | 1731.8 ± 180.8 | 0.82 ± 0.12 | 1.00 ± 0.15 | 1.02 ± 0.16 | 1.12 ± 0.13 | 0.97 ± 0.15 |
| VRR_P_P | 2330.2 ± 37.0 | 1782.7 ± 171.1 | 2146.6 ± 93.6 | 2083.6 ± 99.3 | 1857.1 ± 78.6 | 2237.6 ± 282.2 | 1.31 ± 0.13 | 1.09 ± 0.05 | 1.12 ± 0.06 | 1.25 ± 0.06 | 1.04 ± 0.13 |
| VRR_S_D | 1763.1 ± 188.1 | 1530.0 ± 114.2 | 1514.3 ± 141.3 | 1541.1 ± 112.0 | 1612.0 ± 125.6 | 1571.8 ± 136.7 | 1.15 ± 0.15 | 1.16 ± 0.16 | 1.14 ± 0.15 | 1.09 ± 0.14 | 1.12 ± 0.15 |
| VRR_D_P | 3776.2 ± 236.6 | 3439.1 ± 390.2 | 3351.4 ± 459.2 | 3344.0 ± 476.0 | 3351.0 ± 118.3 | 3215.3 ± 272.4 | 1.10 ± 0.14 | 1.13 ± 0.17 | 1.13 ± 0.18 | 1.13 ± 0.08 | 1.17 ± 0.12 |
| VRR_F_S | 2693.2 ± 258.5 | 2741.1 ± 456.2 | 2150.5 ± 112.8 | 2279.1 ± 375.2 | 2172.6 ± 234.5 | 2509.9 ± 406.1 | 0.98 ± 0.19 | 1.25 ± 0.14 | 1.18 ± 0.23 | 1.24 ± 0.18 | 1.07 ± 0.20 |
| VRR_P_D | 3628.8 ± 194.4 | 3266.0 ± 369.1 | 3402.7 ± 570.2 | 3428.6 ± 444.8 | 3025.9 ± 148.0 | 3297.6 ± 138.0 | 1.11 ± 0.14 | 1.07 ± 0.19 | 1.06 ± 0.15 | 1.20 ± 0.09 | 1.10 ± 0.07 |
| VRR_S_F | 2543.4 ± 279.3 | 2498.3 ± 299.7 | 2339.1 ± 435.6 | 2381.7 ± 469.4 | 2100.2 ± 201.3 | 2455.0 ± 260.9 | 1.02 ± 0.17 | 1.09 ± 0.24 | 1.07 ± 0.24 | 1.21 ± 0.18 | 1.04 ± 0.16 |
| VRR_D_D | 15285.4 ± 409.8 | 12047.7 ± 523.9 | 9728.4 ± 203.9 | 8212.9 ± 782.7 | 6457.3 ± 71.7 | 6458.5 ± 47.7 | 1.27 ± 0.06 | 1.57 ± 0.05 | 1.86 ± 0.18 | 2.37 ± 0.07 | 2.37 ± 0.07 |
| VRR_F_P | 12333.3 ± 862.5 | 6964.5 ± 152.2 | 5274.3 ± 325.6 | 4961.4 ± 359.2 | 5199.6 ± 327.8 | 4958.1 ± 149.1 | 1.77 ± 0.13 | 2.34 ± 0.22 | 2.49 ± 0.25 | 2.37 ± 0.22 | 2.49 ± 0.19 |
| VRR_G_S | 4664.7 ± 548.6 | 4130.0 ± 122.5 | 3800.0 ± 612.3 | 3577.8 ± 317.9 | 3438.0 ± 98.9 | 3987.9 ± 1008.0 | 1.13 ± 0.14 | 1.23 ± 0.24 | 1.30 ± 0.19 | 1.36 ± 0.16 | 1.17 ± 0.33 |
| VRR_P_F | 10825.8 ± 275.7 | 7567.8 ± 142.1 | 7289.3 ± 440.3 | 5737.8 ± 567.8 | 5524.0 ± 219.0 | 5452.2 ± 234.2 | 1.43 ± 0.05 | 1.49 ± 0.10 | 1.89 ± 0.19 | 1.96 ± 0.09 | 1.99 ± 0.10 |
| VRR_S_G | 4985.2 ± 690.4 | 4806.1 ± 200.0 | 3300.5 ± 40.3 | 3317.4 ± 149.6 | 3275.1 ± 29.1 | 3601.2 ± 297.9 | 1.04 ± 0.15 | 1.51 ± 0.21 | 1.50 ± 0.22 | 1.52 ± 0.21 | 1.38 ± 0.22 |
| VRR_D_F | 38071.9 ± 1034.6 | 25085.8 ± 429.5 | 24505.4 ± 480.0 | 21369.1 ± 1656.0 | 14213.7 ± 138.0 | 14292.6 ± 267.1 | 1.52 ± 0.05 | 1.55 ± 0.05 | 1.78 ± 0.15 | 2.68 ± 0.08 | 2.66 ± 0.09 |
| VRR_F_D | 37689.7 ± 1174.4 | 27218.8 ± 1104.4 | 21217.5 ± 2574.8 | 20298.2 ± 444.4 | 12322.7 ± 128.7 | 12686.6 ± 243.7 | 1.38 ± 0.07 | 1.78 ± 0.22 | 1.86 ± 0.07 | 3.06 ± 0.10 | 2.97 ± 0.11 |
| VRR_G_P | 33039.8 ± 2519.6 | 18493.6 ± 818.2 | 14445.1 ± 1371.8 | 11739.8 ± 493.5 | 9387.8 ± 255.6 | 9605.0 ± 284.3 | 1.79 ± 0.16 | 2.29 ± 0.28 | 2.81 ± 0.25 | 3.52 ± 0.28 | 3.44 ± 0.28 |
| VRR_H_S | 8311.4 ± 372.2 | 9558.7 ± 118.1 | 6421.9 ± 187.3 | 6611.7 ± 297.2 | 6277.3 ± 189.0 | 6501.7 ± 416.1 | 0.87 ± 0.04 | 1.29 ± 0.07 | 1.26 ± 0.08 | 1.32 ± 0.07 | 1.28 ± 0.10 |
| VRR_P_G | 27853.2 ± 811.5 | 19782.9 ± 261.4 | 17166.3 ± 839.0 | 14149.5 ± 1722.9 | 9845.7 ± 78.5 | 9836.5 ± 328.1 | 1.41 ± 0.05 | 1.62 ± 0.09 | 1.97 ± 0.25 | 2.83 ± 0.09 | 2.83 ± 0.13 |
| VRR_S_H | 9462.1 ± 219.9 | 8833.0 ± 261.8 | 6767.7 ± 524.2 | 6862.1 ± 442.7 | 6549.8 ± 233.4 | 6485.1 ± 529.9 | 1.07 ± 0.04 | 1.40 ± 0.11 | 1.38 ± 0.09 | 1.44 ± 0.06 | 1.46 ± 0.12 |
| VRR_D_G | 68108.7 ± 1825.6 | 48511.0 ± 310.7 | 42628.3 ± 939.4 | 41443.9 ± 325.4 | 33838.5 ± 2435.9 | 35548.7 ± 2394.8 | 1.40 ± 0.04 | 1.60 ± 0.06 | 1.64 ± 0.05 | 2.01 ± 0.15 | 1.92 ± 0.14 |
| VRR_F_F | 100114.0 ± 1297.6 | 63071.0 ± 539.2 | 44331.9 ± 95.0 | 39411.9 ± 324.1 | 28842.3 ± 908.5 | 30635.3 ± 1917.0 | 1.59 ± 0.02 | 2.26 ± 0.03 | 2.54 ± 0.04 | 3.47 ± 0.12 | 3.27 ± 0.21 |
| VRR_G_D | 87810.3 ± 12662.7 | 46739.3 ± 437.7 | 39049.5 ± 102.2 | 33676.9 ± 568.6 | 25575.9 ± 1387.1 | 25332.2 ± 1365.8 | 1.88 ± 0.27 | 2.25 ± 0.32 | 2.61 ± 0.38 | 3.43 ± 0.53 | 3.47 ± 0.53 |
| VRR_H_P | 51764.0 ± 361.3 | 33186.5 ± 1184.0 | 25876.9 ± 325.8 | 23788.1 ± 348.1 | 15105.4 ± 509.3 | 14755.1 ± 207.7 | 1.56 ± 0.06 | 2.00 ± 0.03 | 2.18 ± 0.04 | 3.43 ± 0.12 | 3.51 ± 0.06 |
| VRR_I_S | 17496.0 ± 401.2 | 16988.8 ± 307.3 | 12127.9 ± 448.1 | 10151.6 ± 737.6 | 9838.7 ± 281.2 | 9667.8 ± 98.8 | 1.03 ± 0.03 | 1.44 ± 0.06 | 1.72 ± 0.13 | 1.78 ± 0.07 | 1.81 ± 0.05 |
| VRR_P_H | 42072.2 ± 465.1 | 32479.4 ± 153.7 | 28227.1 ± 633.8 | 26706.9 ± 2083.3 | 17513.5 ± 336.5 | 17333.6 ± 505.2 | 1.30 ± 0.02 | 1.49 ± 0.04 | 1.58 ± 0.12 | 2.40 ± 0.05 | 2.43 ± 0.08 |
| VRR_S_I | 18842.1 ± 511.2 | 16898.8 ± 375.9 | 10933.8 ± 139.6 | 9889.1 ± 243.1 | 10066.8 ± 293.9 | 10039.5 ± 85.1 | 1.11 ± 0.04 | 1.72 ± 0.05 | 1.91 ± 0.07 | 1.87 ± 0.07 | 1.88 ± 0.05 |
| VRR_D_H | 144257.7 ± 1112.6 | 70290.5 ± 867.2 | 68474.9 ± 575.7 | 62537.2 ± 382.4 | 61123.7 ± 2340.3 | 61052.3 ± 1393.3 | 2.05 ± 0.03 | 2.11 ± 0.02 | 2.31 ± 0.02 | 2.36 ± 0.09 | 2.36 ± 0.06 |
| VRR_F_G | 200891.0 ± 805.4 | 118984.1 ± 320.3 | 75038.9 ± 47.1 | 64066.1 ± 619.7 | 41945.3 ± 1411.8 | 42222.6 ± 2333.4 | 1.69 ± 0.01 | 2.68 ± 0.01 | 3.14 ± 0.03 | 4.79 ± 0.16 | 4.76 ± 0.26 |
| VRR_G_F | 246545.8 ± 820.8 | 118647.1 ± 759.3 | 72346.7 ± 750.1 | 54582.6 ± 412.3 | 35790.7 ± 1121.1 | 54741.2 ± 33565.8 | 2.08 ± 0.01 | 3.41 ± 0.04 | 4.52 ± 0.04 | 6.89 ± 0.22 | 4.50 ± 2.76 |
| VRR_H_D | 217107.1 ± 235.6 | 71536.1 ± 318.8 | 57306.2 ± 1187.7 | 45943.8 ± 768.2 | 38792.3 ± 1003.4 | 37745.1 ± 858.4 | 3.03 ± 0.01 | 3.79 ± 0.08 | 4.73 ± 0.08 | 5.60 ± 0.14 | 5.75 ± 0.13 |
| VRR_I_P | 126429.2 ± 731.4 | 53421.3 ± 807.3 | 40363.4 ± 1458.3 | 33061.7 ± 902.8 | 25413.6 ± 1400.8 | 25564.2 ± 1619.8 | 2.37 ± 0.04 | 3.13 ± 0.11 | 3.82 ± 0.11 | 4.97 ± 0.28 | 4.95 ± 0.31 |
| VRR_J_S | 29875.5 ± 1000.0 | 32552.7 ± 2117.8 | 19150.2 ± 920.1 | 16565.6 ± 823.4 | 15258.7 ± 277.9 | 15667.0 ± 139.5 | 0.92 ± 0.07 | 1.56 ± 0.09 | 1.80 ± 0.11 | 1.96 ± 0.07 | 1.91 ± 0.07 |
| VRR_P_I | 69719.5 ± 1264.7 | 52598.4 ± 741.8 | 42947.6 ± 604.1 | 39433.9 ± 929.1 | 31183.5 ± 1398.0 | 32265.3 ± 1741.9 | 1.33 ± 0.03 | 1.62 ± 0.04 | 1.77 ± 0.05 | 2.24 ± 0.11 | 2.16 ± 0.12 |
| VRR_S_J | 32123.1 ± 368.9 | 33367.0 ± 659.8 | 20428.7 ± 537.1 | 16532.5 ± 614.2 | 15595.2 ± 124.5 | 22466.2 ± 11157.0 | 0.96 ± 0.02 | 1.57 ± 0.05 | 1.94 ± 0.08 | 2.06 ± 0.03 | 1.43 ± 0.71 |
| VRR_D_I | 249099.2 ± 284.6 | 102388.0 ± 1502.3 | 96978.9 ± 1181.8 | 86344.4 ± 991.7 | 81746.7 ± 16338.3 | 72480.0 ± 11817.1 | 2.43 ± 0.04 | 2.57 ± 0.03 | 2.88 ± 0.03 | 3.05 ± 0.61 | 3.44 ± 0.56 |
| VRR_F_H | 389936.9 ± 824.6 | 178797.7 ± 583.1 | 139860.4 ± 7355.8 | 123008.4 ± 8170.1 | 94764.5 ± 11458.4 | 83483.9 ± 14120.3 | 2.18 ± 0.01 | 2.79 ± 0.15 | 3.17 ± 0.21 | 4.11 ± 0.50 | 4.67 ± 0.79 |
| VRR_G_G | 519232.6 ± 136691.4 | 277733.9 ± 481.6 | 133859.0 ± 3226.6 | 97698.1 ± 1305.5 | 71813.4 ± 3243.2 | 73315.2 ± 3848.0 | 1.87 ± 0.49 | 3.88 ± 1.03 | 5.31 ± 1.40 | 7.23 ± 1.93 | 7.08 ± 1.90 |
| VRR_H_F | 446098.3 ± 3535.2 | 180451.4 ± 1081.3 | 115375.6 ± 2799.2 | 81171.7 ± 6737.7 | 55809.7 ± 2886.8 | 58991.6 ± 3475.2 | 2.47 ± 0.02 | 3.87 ± 0.10 | 5.50 ± 0.46 | 7.99 ± 0.42 | 7.56 ± 0.45 |
| VRR_I_D | 394057.2 ± 9180.8 | 105540.0 ± 1464.3 | 91131.7 ± 15306.7 | 59914.9 ± 1094.2 | 49617.1 ± 8770.7 | 44696.7 ± 1995.3 | 3.73 ± 0.10 | 4.32 ± 0.73 | 6.58 ± 0.19 | 7.94 ± 1.42 | 8.82 ± 0.44 |
| VRR_J_P | 209639.3 ± 416.3 | 77038.9 ± 897.4 | 58125.8 ± 1094.5 | 44751.2 ± 1196.2 | 36907.5 ± 1904.0 | 37637.0 ± 1495.3 | 2.72 ± 0.03 | 3.61 ± 0.07 | 4.68 ± 0.13 | 5.68 ± 0.29 | 5.57 ± 0.22 |
| VRR_K_S | 50957.3 ± 686.2 | 54562.6 ± 1994.9 | 33752.5 ± 1651.3 | 28302.9 ± 411.4 | 22589.2 ± 210.6 | 22938.2 ± 266.2 | 0.93 ± 0.04 | 1.51 ± 0.08 | 1.80 ± 0.04 | 2.26 ± 0.04 | 2.22 ± 0.04 |
| VRR_P_J | 144700.5 ± 440.9 | 76572.3 ± 723.0 | 57440.2 ± 317.7 | 59961.4 ± 14375.1 | 46803.0 ± 1457.1 | 42742.4 ± 1607.7 | 1.89 ± 0.02 | 2.52 ± 0.02 | 2.41 ± 0.58 | 3.09 ± 0.10 | 3.39 ± 0.13 |
| VRR_S_K | 51703.6 ± 2026.5 | 56125.4 ± 489.8 | 31674.2 ± 1011.0 | 28535.9 ± 1297.3 | 22959.3 ± 699.5 | 22898.5 ± 413.1 | 0.92 ± 0.04 | 1.63 ± 0.08 | 1.81 ± 0.11 | 2.25 ± 0.11 | 2.26 ± 0.10 |
| VRR_S_S_SAMECENTER | 120.9 ± 26.3 | 125.5 ± 19.7 | 131.2 ± 22.7 | 117.1 ± 7.7 | 108.9 ± 2.8 | 106.5 ± 1.1 | 0.96 ± 0.26 | 0.92 ± 0.26 | 1.03 ± 0.23 | 1.11 ± 0.24 | 1.13 ± 0.25 |
| VRR_P_S_SAMECENTER | 937.4 ± 98.6 | 1029.4 ± 84.8 | 1079.7 ± 8.0 | 1013.9 ± 62.3 | 941.5 ± 98.5 | 936.1 ± 97.0 | 0.91 ± 0.12 | 0.87 ± 0.09 | 0.92 ± 0.11 | 1.00 ± 0.15 | 1.00 ± 0.15 |
| VRR_S_P_SAMECENTER | 926.0 ± 105.0 | 1015.9 ± 95.6 | 1022.4 ± 91.6 | 1009.6 ± 87.2 | 947.3 ± 83.0 | 930.9 ± 91.7 | 0.91 ± 0.13 | 0.91 ± 0.13 | 0.92 ± 0.13 | 0.98 ± 0.14 | 0.99 ± 0.15 |
| VRR_D_S_SAMECENTER | 1748.4 ± 55.3 | 1719.2 ± 63.4 | 1648.8 ± 117.4 | 1647.0 ± 96.3 | 1689.0 ± 139.0 | 1697.4 ± 92.8 | 1.02 ± 0.05 | 1.06 ± 0.08 | 1.06 ± 0.07 | 1.04 ± 0.09 | 1.03 ± 0.07 |
| VRR_P_P_SAMECENTER | 2094.6 ± 202.8 | 2300.9 ± 45.2 | 1878.9 ± 90.6 | 1936.9 ± 159.3 | 1952.7 ± 152.6 | 2010.4 ± 155.2 | 0.91 ± 0.09 | 1.11 ± 0.12 | 1.08 ± 0.14 | 1.07 ± 0.13 | 1.04 ± 0.13 |
| VRR_S_D_SAMECENTER | 1728.2 ± 45.3 | 1681.5 ± 69.0 | 1647.2 ± 100.8 | 1635.1 ± 85.1 | 1672.5 ± 64.7 | 1700.2 ± 81.9 | 1.03 ± 0.05 | 1.05 ± 0.07 | 1.06 ± 0.06 | 1.03 ± 0.05 | 1.02 ± 0.06 |
| VRR_D_P_SAMECENTER | 3266.2 ± 332.5 | 3332.4 ± 263.3 | 3393.2 ± 322.5 | 3356.3 ± 351.9 | 2747.9 ± 378.3 | 3115.6 ± 122.7 | 0.98 ± 0.13 | 0.96 ± 0.13 | 0.97 ± 0.14 | 1.19 ± 0.20 | 1.05 ± 0.11 |
| VRR_F_S_SAMECENTER | 2618.5 ± 196.5 | 2557.6 ± 217.3 | 2662.1 ± 150.6 | 2557.2 ± 91.3 | 2656.0 ± 93.6 | 2597.5 ± 136.3 | 1.02 ± 0.12 | 0.98 ± 0.09 | 1.02 ± 0.09 | 0.99 ± 0.08 | 1.01 ± 0.09 |
| VRR_P_D_SAMECENTER | 3057.8 ± 277.1 | 3320.8 ± 240.4 | 3541.2 ± 186.2 | 3413.7 ± 275.8 | 2411.5 ± 277.3 | 2435.6 ± 258.7 | 0.92 ± 0.11 | 0.86 ± 0.09 | 0.90 ± 0.11 | 1.27 ± 0.19 | 1.26 ± 0.18 |
| VRR_S_F_SAMECENTER | 2537.0 ± 74.0 | 2486.4 ± 104.4 | 2557.7 ± 130.1 | 2541.8 ± 144.6 | 2618.5 ± 151.0 | 2544.6 ± 189.5 | 1.02 ± 0.05 | 0.99 ± 0.06 | 1.00 ± 0.06 | 0.97 ± 0.06 | 1.00 ± 0.08 |
| VRR_D_D_SAMECENTER | 6015.8 ± 370.8 | 6080.6 ± 413.6 | 6191.6 ± 469.5 | 6081.3 ± 276.3 | 4226.1 ± 130.4 | 4727.3 ± 109.1 | 0.99 ± 0.09 | 0.97 ± 0.09 | 0.99 ± 0.08 | 1.42 ± 0.10 | 1.27 ± 0.08 |
| VRR_F_P_SAMECENTER | 4958.4 ± 349.4 | 5051.1 ± 231.6 | 5023.6 ± 359.1 | 5014.2 ± 343.9 | 3867.2 ± 80.0 | 4228.2 ± 204.9 | 0.98 ± 0.08 | 0.99 ± 0.10 | 0.99 ± 0.10 | 1.28 ± 0.09 | 1.17 ± 0.10 |
| VRR_G_S_SAMECENTER | 3373.3 ± 332.4 | 3229.7 ± 288.4 | 3403.2 ± 269.2 | 3364.9 ± 298.5 | 2848.0 ± 336.7 | 3406.9 ± 222.5 | 1.04 ± 0.14 | 0.99 ± 0.13 | 1.00 ± 0.13 | 1.18 ± 0.18 | 0.99 ± 0.12 |
| VRR_P_F_SAMECENTER | 5127.5 ± 358.5 | 5050.4 ± 563.6 | 4948.8 ± 411.9 | 4960.7 ± 310.3 | 3931.0 ± 149.3 | 4249.7 ± 397.5 | 1.02 ± 0.13 | 1.04 ± 0.11 | 1.03 ± 0.10 | 1.30 ± 0.10 | 1.21 ± 0.14 |
| VRR_S_G_SAMECENTER | 3266.9 ± 179.4 | 3239.3 ± 149.9 | 3313.6 ± 213.3 | 3283.1 ± 229.2 | 2918.2 ± 314.2 | 3316.8 ± 142.3 | 1.01 ± 0.07 | 0.99 ± 0.08 | 1.00 ± 0.09 | 1.12 ± 0.14 | 0.98 ± 0.07 |
| VRR_D_F_SAMECENTER | 15676.9 ± 1532.4 | 16277.3 ± 1772.9 | 16547.6 ± 942.8 | 15220.5 ± 1369.2 | 6587.0 ± 117.8 | 7458.6 ± 494.9 | 0.96 ± 0.14 | 0.95 ± 0.11 | 1.03 ± 0.14 | 2.38 ± 0.24 | 2.10 ± 0.25 |
| VRR_F_D_SAMECENTER | 15691.8 ± 1578.9 | 14397.8 ± 1099.1 | 16325.0 ± 957.0 | 17244.2 ± 1438.1 | 7908.6 ± 233.9 | 7653.4 ± 610.4 | 1.09 ± 0.14 | 0.96 ± 0.11 | 0.91 ± 0.12 | 1.98 ± 0.21 | 2.05 ± 0.26 |
| VRR_G_P_SAMECENTER | 8611.9 ± 237.1 | 9587.8 ± 257.6 | 10387.4 ± 156.7 | 9431.5 ± 308.5 | 4704.4 ± 68.7 | 5424.9 ± 643.5 | 0.90 ± 0.03 | 0.83 ± 0.03 | 0.91 ± 0.04 | 1.83 ± 0.06 | 1.59 ± 0.19 |
| VRR_H_S_SAMECENTER | 4281.9 ± 325.3 | 4290.2 ± 285.8 | 4293.9 ± 285.6 | 4241.1 ± 297.6 | 4119.6 ± 128.7 | 3848.1 ± 348.3 | 1.00 ± 0.10 | 1.00 ± 0.10 | 1.01 ± 0.10 | 1.04 ± 0.09 | 1.11 ± 0.13 |
| VRR_P_G_SAMECENTER | 8858.0 ± 732.4 | 9429.3 ± 804.8 | 8720.6 ± 504.0 | 8527.2 ± 974.7 | 5523.8 ± 688.5 | 4831.4 ± 144.7 | 0.94 ± 0.11 | 1.02 ± 0.10 | 1.04 ± 0.15 | 1.60 ± 0.24 | 1.83 ± 0.16 |
| VRR_S_H_SAMECENTER | 4248.0 ± 313.6 | 4269.7 ± 288.3 | 4253.2 ± 219.1 | 4252.6 ± 156.2 | 3941.6 ± 260.2 | 3816.4 ± 464.6 | 0.99 ± 0.10 | 1.00 ± 0.09 | 1.00 ± 0.08 | 1.08 ± 0.11 | 1.11 ± 0.16 |
| VRR_D_G_SAMECENTER | 31884.9 ± 159.6 | 30941.2 ± 464.8 | 30237.6 ± 1207.6 | 29284.1 ± 1481.0 | 12605.1 ± 448.3 | 13082.9 ± 551.8 | 1.03 ± 0.02 | 1.05 ± 0.04 | 1.09 ± 0.06 | 2.53 ± 0.09 | 2.44 ± 0.10 |
| VRR_F_F_SAMECENTER | 33730.4 ± 2134.6 | 35573.0 ± 640.3 | 36204.3 ± 997.2 | 36126.4 ± 830.8 | 12666.0 ± 285.4 | 13622.0 ± 1580.1 | 0.95 ± 0.06 | 0.93 ± 0.06 | 0.93 ± 0.06 | 2.66 ± 0.18 | 2.48 ± 0.33 |
| VRR_G_D_SAMECENTER | 32184.6 ± 118.1 | 30855.0 ± 1421.2 | 30672.2 ± 1125.0 | 30550.7 ± 671.5 | 12803.0 ± 169.0 | 12820.9 ± 225.6 | 1.04 ± 0.05 | 1.05 ± 0.04 | 1.05 ± 0.02 | 2.51 ± 0.03 | 2.51 ± 0.05 |
| VRR_H_P_SAMECENTER | 19676.1 ± 588.4 | 19230.2 ± 1436.0 | 19796.5 ± 418.2 | 15424.6 ± 732.7 | 8394.0 ± 202.0 | 8323.7 ± 96.0 | 1.02 ± 0.08 | 0.99 ± 0.04 | 1.28 ± 0.07 | 2.34 ± 0.09 | 2.36 ± 0.08 |
| VRR_I_S_SAMECENTER | 6616.7 ± 324.8 | 6862.1 ± 242.1 | 6622.1 ± 259.0 | 5667.0 ± 128.9 | 5642.7 ± 356.4 | 5414.3 ± 158.7 | 0.96 ± 0.06 | 1.00 ± 0.06 | 1.17 ± 0.06 | 1.17 ± 0.09 | 1.22 ± 0.07 |
| VRR_P_H_SAMECENTER | 19377.1 ± 326.1 | 19180.5 ± 1046.9 | 19865.6 ± 175.6 | 16395.8 ± 470.3 | 8596.4 ± 261.2 | 8660.5 ± 88.9 | 1.01 ± 0.06 | 0.98 ± 0.02 | 1.18 ± 0.04 | 2.25 ± 0.08 | 2.24 ± 0.04 |
| VRR_S_I_SAMECENTER | 6597.9 ± 301.4 | 6754.0 ± 229.1 | 6572.7 ± 226.2 | 5461.7 ± 209.5 | 5684.0 ± 314.4 | 5691.2 ± 278.0 | 0.98 ± 0.06 | 1.00 ± 0.06 | 1.21 ± 0.07 | 1.16 ± 0.08 | 1.16 ± 0.08 |
| VRR_D_H_SAMECENTER | 47664.8 ± 970.1 | 48845.1 ± 598.0 | 50054.1 ± 792.5 | 51582.5 ± 522.5 | 17412.9 ± 108.3 | 17053.9 ± 340.1 | 0.98 ± 0.02 | 0.95 ± 0.02 | 0.92 ± 0.02 | 2.74 ± 0.06 | 2.79 ± 0.08 |
| VRR_F_G_SAMECENTER | 61801.9 ± 2157.7 | 62310.2 ± 1784.3 | 62896.3 ± 1626.1 | 61230.4 ± 999.7 | 17673.8 ± 668.3 | 17582.8 ± 293.9 | 0.99 ± 0.04 | 0.98 ± 0.04 | 1.01 ± 0.04 | 3.50 ± 0.18 | 3.51 ± 0.14 |
| VRR_G_F_SAMECENTER | 58730.5 ± 2449.0 | 62152.1 ± 1627.1 | 61756.3 ± 1445.1 | 59952.4 ± 920.2 | 17736.7 ± 492.3 | 17771.3 ± 318.2 | 0.94 ± 0.05 | 0.95 ± 0.05 | 0.98 ± 0.04 | 3.31 ± 0.17 | 3.30 ± 0.15 |
| VRR_H_D_SAMECENTER | 48814.8 ± 400.3 | 49802.3 ± 236.8 | 50948.1 ± 1780.4 | 48701.5 ± 609.4 | 17161.4 ± 340.9 | 18033.3 ± 1813.2 | 0.98 ± 0.01 | 0.96 ± 0.03 | 1.00 ± 0.01 | 2.84 ± 0.06 | 2.71 ± 0.27 |
| VRR_I_P_SAMECENTER | 31287.9 ± 523.9 | 30743.2 ± 494.7 | 30811.9 ± 364.5 | 27507.2 ± 833.4 | 15517.9 ± 169.8 | 15067.2 ± 424.2 | 1.02 ± 0.02 | 1.02 ± 0.02 | 1.14 ± 0.04 | 2.02 ± 0.04 | 2.08 ± 0.07 |
| VRR_J_S_SAMECENTER | 12502.6 ± 576.9 | 11425.4 ± 1049.7 | 12155.8 ± 645.3 | 10535.6 ± 893.9 | 7963.9 ± 330.2 | 7848.8 ± 211.0 | 1.09 ± 0.11 | 1.03 ± 0.07 | 1.19 ± 0.11 | 1.57 ± 0.10 | 1.59 ± 0.09 |
| VRR_P_I_SAMECENTER | 30060.1 ± 228.7 | 29770.6 ± 1613.2 | 31440.7 ± 290.4 | 28175.2 ± 1673.2 | 15548.7 ± 431.6 | 16026.3 ± 901.5 | 1.01 ± 0.06 | 0.96 ± 0.01 | 1.07 ± 0.06 | 1.93 ± 0.06 | 1.88 ± 0.11 |
| VRR_S_J_SAMECENTER | 12696.0 ± 531.7 | 11736.7 ± 617.0 | 12411.0 ± 514.8 | 11185.6 ± 189.4 | 8138.4 ± 550.4 | 7732.8 ± 129.4 | 1.08 ± 0.07 | 1.02 ± 0.06 | 1.14 ± 0.05 | 1.56 ± 0.12 | 1.64 ± 0.07 |
| VRR_D_I_SAMECENTER | 69516.7 ± 601.1 | 69752.0 ± 1032.7 | 71408.6 ± 1209.3 | 71324.8 ± 357.2 | 26869.8 ± 1804.9 | 27603.5 ± 1291.4 | 1.00 ± 0.02 | 0.97 ± 0.02 | 0.97 ± 0.01 | 2.59 ± 0.18 | 2.52 ± 0.12 |
| VRR_F_H_SAMECENTER | 88858.2 ± 3105.1 | 89903.2 ± 2297.6 | 88057.6 ± 2358.3 | 105357.5 ± 323.5 | 32165.4 ± 4085.9 | 30457.8 ± 485.6 | 0.99 ± 0.04 | 1.01 ± 0.04 | 0.84 ± 0.03 | 2.76 ± 0.36 | 2.92 ± 0.11 |
| VRR_G_G_SAMECENTER | 95689.6 ± 1193.8 | 97850.2 ± 2485.0 | 96096.7 ± 1876.4 | 100314.3 ± 679.6 | 32886.8 ± 2586.5 | 31195.8 ± 304.4 | 0.98 ± 0.03 | 1.00 ± 0.02 | 0.95 ± 0.01 | 2.91 ± 0.23 | 3.07 ± 0.05 |
| VRR_H_F_SAMECENTER | 86522.1 ± 2221.7 | 86663.2 ± 2627.5 | 86718.0 ± 2792.5 | 90415.1 ± 1114.2 | 29435.1 ± 722.5 | 29561.6 ± 492.2 | 1.00 ± 0.04 | 1.00 ± 0.04 | 0.96 ± 0.03 | 2.94 ± 0.10 | 2.93 ± 0.09 |
| VRR_I_D_SAMECENTER | 71193.6 ± 56.2 | 72510.5 ± 521.3 | 72834.6 ± 294.4 | 67576.4 ± 1441.4 | 25486.2 ± 1089.4 | 25805.7 ± 1243.5 | 0.98 ± 0.01 | 0.98 ± 0.00 | 1.05 ± 0.02 | 2.79 ± 0.12 | 2.76 ± 0.13 |
| VRR_J_P_SAMECENTER | 45370.9 ± 675.3 | 45446.6 ± 1087.5 | 46102.2 ± 586.3 | 43368.5 ± 1000.8 | 23376.2 ± 45.2 | 25550.9 ± 2534.1 | 1.00 ± 0.03 | 0.98 ± 0.02 | 1.05 ± 0.03 | 1.94 ± 0.03 | 1.78 ± 0.18 |
| VRR_K_S_SAMECENTER | 21357.7 ± 1108.6 | 21821.0 ± 1414.8 | 16996.9 ± 1135.8 | 18529.4 ± 1231.0 | 12837.4 ± 1234.7 | 13151.1 ± 162.9 | 0.98 ± 0.08 | 1.26 ± 0.11 | 1.15 ± 0.10 | 1.66 ± 0.18 | 1.62 ± 0.09 |
| VRR_P_J_SAMECENTER | 43708.6 ± 797.1 | 43068.6 ± 784.1 | 44302.6 ± 717.9 | 43544.2 ± 274.0 | 25160.0 ± 1181.5 | 24193.9 ± 1432.4 | 1.01 ± 0.03 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.74 ± 0.09 | 1.81 ± 0.11 |
| VRR_S_K_SAMECENTER | 21441.7 ± 877.9 | 22035.5 ± 1166.4 | 18042.4 ± 1033.0 | 18523.4 ± 1182.7 | 13146.0 ± 720.2 | 12971.5 ± 128.8 | 0.97 ± 0.07 | 1.19 ± 0.08 | 1.16 ± 0.09 | 1.63 ± 0.11 | 1.65 ± 0.07 |

### Per kernel: float, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 71.6 ± 2.5 | 58.4 ± 1.4 | 62.1 ± 1.3 | 60.5 ± 0.8 | 64.6 ± 0.6 | 65.1 ± 1.0 | 1.23 ± 0.05 | 1.15 ± 0.05 | 1.18 ± 0.04 | 1.11 ± 0.04 | 1.10 ± 0.04 |
| HRR_D_P | 142.3 ± 2.1 | 143.4 ± 2.5 | 137.1 ± 1.7 | 141.2 ± 2.4 | 131.0 ± 2.2 | 127.6 ± 1.6 | 0.99 ± 0.02 | 1.04 ± 0.02 | 1.01 ± 0.02 | 1.09 ± 0.02 | 1.12 ± 0.02 |
| HRR_P_D | 151.2 ± 3.2 | 141.5 ± 5.0 | 139.1 ± 6.2 | 137.3 ± 5.2 | 130.8 ± 2.2 | 130.7 ± 2.6 | 1.07 ± 0.04 | 1.09 ± 0.05 | 1.10 ± 0.05 | 1.16 ± 0.03 | 1.16 ± 0.03 |
| HRR_D_D | 565.0 ± 12.2 | 404.8 ± 6.4 | 364.4 ± 11.7 | 367.3 ± 13.6 | 325.9 ± 19.4 | 336.2 ± 33.5 | 1.40 ± 0.04 | 1.55 ± 0.06 | 1.54 ± 0.07 | 1.73 ± 0.11 | 1.68 ± 0.17 |
| HRR_F_P | 324.1 ± 3.8 | 314.8 ± 4.4 | 282.3 ± 4.2 | 281.9 ± 5.9 | 239.5 ± 1.3 | 247.0 ± 2.6 | 1.03 ± 0.02 | 1.15 ± 0.02 | 1.15 ± 0.03 | 1.35 ± 0.02 | 1.31 ± 0.02 |
| HRR_P_F | 327.2 ± 11.0 | 316.7 ± 12.9 | 287.9 ± 23.3 | 292.3 ± 25.2 | 244.3 ± 1.1 | 260.9 ± 17.1 | 1.03 ± 0.05 | 1.14 ± 0.10 | 1.12 ± 0.10 | 1.34 ± 0.05 | 1.25 ± 0.09 |
| HRR_D_F | 972.2 ± 11.7 | 977.4 ± 5.9 | 801.8 ± 0.7 | 903.6 ± 23.3 | 725.3 ± 43.6 | 667.8 ± 15.4 | 0.99 ± 0.01 | 1.21 ± 0.01 | 1.08 ± 0.03 | 1.34 ± 0.08 | 1.46 ± 0.04 |
| HRR_F_D | 922.3 ± 22.2 | 982.9 ± 17.5 | 786.8 ± 23.4 | 906.5 ± 21.2 | 642.4 ± 5.6 | 646.7 ± 4.0 | 0.94 ± 0.03 | 1.17 ± 0.04 | 1.02 ± 0.03 | 1.44 ± 0.04 | 1.43 ± 0.04 |
| HRR_G_P | 698.4 ± 13.3 | 677.6 ± 5.4 | 531.5 ± 7.7 | 523.9 ± 8.0 | 429.3 ± 11.4 | 426.0 ± 9.7 | 1.03 ± 0.02 | 1.31 ± 0.03 | 1.33 ± 0.03 | 1.63 ± 0.05 | 1.64 ± 0.05 |
| HRR_P_G | 673.0 ± 7.5 | 656.7 ± 6.9 | 504.3 ± 1.5 | 507.0 ± 14.3 | 436.2 ± 7.3 | 436.1 ± 9.1 | 1.02 ± 0.02 | 1.33 ± 0.02 | 1.33 ± 0.04 | 1.54 ± 0.03 | 1.54 ± 0.04 |
| HRR_D_G | 1802.8 ± 34.6 | 1670.1 ± 20.3 | 1452.7 ± 35.9 | 1338.6 ± 25.9 | 1233.2 ± 71.7 | 1204.0 ± 44.0 | 1.08 ± 0.02 | 1.24 ± 0.04 | 1.35 ± 0.04 | 1.46 ± 0.09 | 1.50 ± 0.06 |
| HRR_F_F | 2037.2 ± 33.1 | 1989.2 ± 49.6 | 1548.1 ± 57.9 | 1522.2 ± 39.8 | 1320.4 ± 38.0 | 1316.2 ± 43.1 | 1.02 ± 0.03 | 1.32 ± 0.05 | 1.34 ± 0.04 | 1.54 ± 0.05 | 1.55 ± 0.06 |
| HRR_G_D | 1727.5 ± 41.1 | 1644.5 ± 30.3 | 1337.0 ± 25.0 | 1261.1 ± 20.8 | 1173.8 ± 10.6 | 1173.0 ± 18.8 | 1.05 ± 0.03 | 1.29 ± 0.04 | 1.37 ± 0.04 | 1.47 ± 0.04 | 1.47 ± 0.04 |
| HRR_H_P | 1294.3 ± 29.7 | 1273.5 ± 10.7 | 932.4 ± 1.8 | 922.3 ± 6.4 | 752.5 ± 35.1 | 753.0 ± 38.8 | 1.02 ± 0.02 | 1.39 ± 0.03 | 1.40 ± 0.03 | 1.72 ± 0.09 | 1.72 ± 0.10 |
| HRR_P_H | 1318.9 ± 64.8 | 1235.2 ± 15.5 | 924.6 ± 18.9 | 908.1 ± 9.5 | 842.0 ± 43.4 | 851.2 ± 48.2 | 1.07 ± 0.05 | 1.43 ± 0.08 | 1.45 ± 0.07 | 1.57 ± 0.11 | 1.55 ± 0.12 |
| HRR_D_H | 2981.1 ± 21.7 | 2770.3 ± 6.7 | 2317.3 ± 10.7 | 2234.8 ± 38.8 | 1912.9 ± 26.5 | 1970.9 ± 72.8 | 1.08 ± 0.01 | 1.29 ± 0.01 | 1.33 ± 0.03 | 1.56 ± 0.02 | 1.51 ± 0.06 |
| HRR_F_G | 5727.2 ± 16.3 | 3952.8 ± 43.4 | 3416.8 ± 77.0 | 3164.1 ± 32.0 | 2704.5 ± 29.4 | 2707.6 ± 10.3 | 1.45 ± 0.02 | 1.68 ± 0.04 | 1.81 ± 0.02 | 2.12 ± 0.02 | 2.12 ± 0.01 |
| HRR_G_F | 6060.1 ± 56.9 | 3666.4 ± 24.1 | 3058.3 ± 37.0 | 2857.7 ± 42.2 | 2239.5 ± 31.0 | 2260.2 ± 34.1 | 1.65 ± 0.02 | 1.98 ± 0.03 | 2.12 ± 0.04 | 2.71 ± 0.05 | 2.68 ± 0.05 |
| HRR_H_D | 2800.6 ± 6.4 | 2716.7 ± 57.2 | 2156.9 ± 52.1 | 2116.7 ± 21.4 | 1860.2 ± 55.8 | 1860.5 ± 52.7 | 1.03 ± 0.02 | 1.30 ± 0.03 | 1.32 ± 0.01 | 1.51 ± 0.05 | 1.51 ± 0.04 |
| HRR_I_P | 2111.2 ± 42.5 | 2169.5 ± 21.9 | 1506.7 ± 11.6 | 1377.9 ± 12.7 | 1145.4 ± 9.7 | 1153.3 ± 21.2 | 0.97 ± 0.02 | 1.40 ± 0.03 | 1.53 ± 0.03 | 1.84 ± 0.04 | 1.83 ± 0.05 |
| HRR_P_I | 2342.0 ± 386.8 | 1925.6 ± 19.4 | 1532.9 ± 81.4 | 1327.8 ± 18.3 | 1266.1 ± 40.9 | 1262.5 ± 29.7 | 1.22 ± 0.20 | 1.53 ± 0.27 | 1.76 ± 0.29 | 1.85 ± 0.31 | 1.86 ± 0.31 |
| HRR_D_I | 7729.7 ± 94.5 | 5475.6 ± 19.5 | 4296.3 ± 8.7 | 4154.1 ± 28.4 | 3012.7 ± 73.0 | 3412.8 ± 740.3 | 1.41 ± 0.02 | 1.80 ± 0.02 | 1.86 ± 0.03 | 2.57 ± 0.07 | 2.26 ± 0.49 |
| HRR_F_H | 8752.0 ± 51.7 | 6037.1 ± 28.2 | 4709.9 ± 54.5 | 4741.5 ± 247.7 | 3667.3 ± 31.6 | 3708.7 ± 49.2 | 1.45 ± 0.01 | 1.86 ± 0.02 | 1.85 ± 0.10 | 2.39 ± 0.02 | 2.36 ± 0.03 |
| HRR_G_G | 9482.5 ± 391.7 | 6757.5 ± 62.5 | 5982.3 ± 58.4 | 5788.1 ± 115.1 | 5100.1 ± 124.3 | 5133.2 ± 107.0 | 1.40 ± 0.06 | 1.59 ± 0.07 | 1.64 ± 0.08 | 1.86 ± 0.09 | 1.85 ± 0.09 |
| HRR_H_F | 8599.4 ± 134.6 | 6303.0 ± 36.0 | 5559.2 ± 1810.9 | 4587.4 ± 261.8 | 3758.5 ± 161.0 | 3684.6 ± 104.7 | 1.36 ± 0.02 | 1.55 ± 0.50 | 1.87 ± 0.11 | 2.29 ± 0.10 | 2.33 ± 0.08 |
| HRR_I_D | 7919.6 ± 27.0 | 4760.5 ± 49.1 | 3912.9 ± 81.1 | 3832.2 ± 74.4 | 2589.3 ± 77.5 | 2594.2 ± 86.5 | 1.66 ± 0.02 | 2.02 ± 0.04 | 2.07 ± 0.04 | 3.06 ± 0.09 | 3.05 ± 0.10 |
| HRR_J_P | 3194.2 ± 55.9 | 3370.7 ± 24.2 | 2218.7 ± 29.9 | 2101.4 ± 15.9 | 1736.2 ± 26.6 | 1764.8 ± 28.0 | 0.95 ± 0.02 | 1.44 ± 0.03 | 1.52 ± 0.03 | 1.84 ± 0.04 | 1.81 ± 0.04 |
| HRR_P_J | 3198.0 ± 9.4 | 3149.2 ± 33.0 | 2197.4 ± 81.2 | 2103.6 ± 30.2 | 1926.3 ± 4.8 | 1922.2 ± 7.9 | 1.02 ± 0.01 | 1.46 ± 0.05 | 1.52 ± 0.02 | 1.66 ± 0.01 | 1.66 ± 0.01 |
| HRR_P_P_SAMECENTER | 52.1 ± 1.0 | 52.4 ± 1.5 | 51.4 ± 1.4 | 52.0 ± 1.4 | 58.3 ± 2.1 | 57.7 ± 1.5 | 1.00 ± 0.03 | 1.01 ± 0.03 | 1.00 ± 0.03 | 0.89 ± 0.04 | 0.90 ± 0.03 |
| HRR_D_P_SAMECENTER | 90.5 ± 3.8 | 87.0 ± 5.4 | 85.6 ± 3.0 | 86.0 ± 4.0 | 95.7 ± 5.4 | 96.4 ± 2.5 | 1.04 ± 0.08 | 1.06 ± 0.06 | 1.05 ± 0.07 | 0.95 ± 0.07 | 0.94 ± 0.05 |
| HRR_P_D_SAMECENTER | 91.1 ± 4.0 | 86.2 ± 3.8 | 85.4 ± 4.4 | 84.5 ± 4.2 | 97.6 ± 2.1 | 97.4 ± 2.8 | 1.06 ± 0.07 | 1.07 ± 0.07 | 1.08 ± 0.07 | 0.93 ± 0.05 | 0.94 ± 0.05 |
| HRR_D_D_SAMECENTER | 159.0 ± 12.0 | 150.7 ± 3.2 | 151.2 ± 3.9 | 151.2 ± 3.4 | 156.2 ± 4.2 | 154.6 ± 6.8 | 1.06 ± 0.08 | 1.05 ± 0.08 | 1.05 ± 0.08 | 1.02 ± 0.08 | 1.03 ± 0.09 |
| HRR_F_P_SAMECENTER | 146.1 ± 0.1 | 137.6 ± 3.3 | 143.7 ± 2.6 | 145.2 ± 2.1 | 138.3 ± 2.5 | 135.9 ± 2.1 | 1.06 ± 0.03 | 1.02 ± 0.02 | 1.01 ± 0.01 | 1.06 ± 0.02 | 1.07 ± 0.02 |
| HRR_P_F_SAMECENTER | 141.1 ± 2.7 | 140.1 ± 0.7 | 142.2 ± 1.9 | 142.9 ± 1.9 | 142.2 ± 2.3 | 140.5 ± 3.3 | 1.01 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.03 | 1.00 ± 0.03 |
| HRR_D_F_SAMECENTER | 309.3 ± 15.1 | 294.7 ± 11.3 | 295.3 ± 7.2 | 295.3 ± 9.6 | 274.3 ± 5.2 | 272.5 ± 6.5 | 1.05 ± 0.07 | 1.05 ± 0.06 | 1.05 ± 0.06 | 1.13 ± 0.06 | 1.14 ± 0.06 |
| HRR_F_D_SAMECENTER | 312.3 ± 21.8 | 307.0 ± 19.6 | 303.8 ± 18.8 | 302.7 ± 24.1 | 275.7 ± 8.1 | 277.7 ± 6.9 | 1.02 ± 0.10 | 1.03 ± 0.10 | 1.03 ± 0.11 | 1.13 ± 0.09 | 1.12 ± 0.08 |
| HRR_G_P_SAMECENTER | 232.5 ± 4.3 | 238.9 ± 13.3 | 237.3 ± 14.6 | 236.6 ± 14.2 | 230.2 ± 2.9 | 231.3 ± 2.6 | 0.97 ± 0.06 | 0.98 ± 0.06 | 0.98 ± 0.06 | 1.01 ± 0.02 | 1.01 ± 0.02 |
| HRR_P_G_SAMECENTER | 226.6 ± 8.6 | 243.2 ± 15.9 | 248.4 ± 15.9 | 248.6 ± 19.9 | 226.2 ± 5.1 | 227.5 ± 4.6 | 0.93 ± 0.07 | 0.91 ± 0.07 | 0.91 ± 0.08 | 1.00 ± 0.04 | 1.00 ± 0.04 |
| HRR_D_G_SAMECENTER | 576.7 ± 12.2 | 585.5 ± 12.4 | 583.9 ± 4.1 | 571.5 ± 11.3 | 542.6 ± 17.1 | 540.6 ± 12.2 | 0.98 ± 0.03 | 0.99 ± 0.02 | 1.01 ± 0.03 | 1.06 ± 0.04 | 1.07 ± 0.03 |
| HRR_F_F_SAMECENTER | 637.5 ± 8.3 | 636.8 ± 21.8 | 628.2 ± 1.8 | 620.1 ± 4.0 | 618.9 ± 3.8 | 615.9 ± 3.7 | 1.00 ± 0.04 | 1.01 ± 0.01 | 1.03 ± 0.01 | 1.03 ± 0.01 | 1.04 ± 0.01 |
| HRR_G_D_SAMECENTER | 604.8 ± 16.2 | 580.8 ± 17.2 | 587.9 ± 15.2 | 571.4 ± 7.3 | 536.4 ± 5.6 | 535.8 ± 3.4 | 1.04 ± 0.04 | 1.03 ± 0.04 | 1.06 ± 0.03 | 1.13 ± 0.03 | 1.13 ± 0.03 |
| HRR_H_P_SAMECENTER | 439.2 ± 16.2 | 435.8 ± 29.0 | 438.8 ± 18.5 | 418.6 ± 19.8 | 375.3 ± 2.7 | 378.6 ± 5.3 | 1.01 ± 0.08 | 1.00 ± 0.06 | 1.05 ± 0.06 | 1.17 ± 0.04 | 1.16 ± 0.05 |
| HRR_P_H_SAMECENTER | 422.3 ± 3.0 | 411.8 ± 17.0 | 427.7 ± 5.2 | 414.4 ± 14.2 | 383.6 ± 7.7 | 384.2 ± 3.3 | 1.03 ± 0.04 | 0.99 ± 0.01 | 1.02 ± 0.04 | 1.10 ± 0.02 | 1.10 ± 0.01 |
| HRR_D_H_SAMECENTER | 1035.3 ± 15.9 | 1034.9 ± 18.0 | 1039.2 ± 20.4 | 951.6 ± 27.0 | 938.4 ± 12.4 | 937.2 ± 18.2 | 1.00 ± 0.02 | 1.00 ± 0.02 | 1.09 ± 0.04 | 1.10 ± 0.02 | 1.10 ± 0.03 |
| HRR_F_G_SAMECENTER | 1149.6 ± 24.4 | 1174.3 ± 8.0 | 1181.2 ± 1.3 | 1033.5 ± 7.5 | 1322.1 ± 4.1 | 1329.9 ± 11.8 | 0.98 ± 0.02 | 0.97 ± 0.02 | 1.11 ± 0.02 | 0.87 ± 0.02 | 0.86 ± 0.02 |
| HRR_G_F_SAMECENTER | 1144.6 ± 32.1 | 1154.6 ± 23.3 | 1163.3 ± 26.1 | 1024.4 ± 3.1 | 1215.0 ± 10.0 | 1313.5 ± 125.2 | 0.99 ± 0.03 | 0.98 ± 0.04 | 1.12 ± 0.03 | 0.94 ± 0.03 | 0.87 ± 0.09 |
| HRR_H_D_SAMECENTER | 1033.3 ± 32.0 | 1040.8 ± 28.4 | 1029.3 ± 15.4 | 937.8 ± 33.0 | 934.9 ± 10.0 | 928.6 ± 11.7 | 0.99 ± 0.04 | 1.00 ± 0.03 | 1.10 ± 0.05 | 1.11 ± 0.04 | 1.11 ± 0.04 |
| HRR_I_P_SAMECENTER | 816.2 ± 27.0 | 829.8 ± 22.0 | 837.1 ± 30.3 | 740.2 ± 10.2 | 633.9 ± 21.1 | 639.8 ± 15.6 | 0.98 ± 0.04 | 0.98 ± 0.05 | 1.10 ± 0.04 | 1.29 ± 0.06 | 1.28 ± 0.05 |
| HRR_P_I_SAMECENTER | 841.9 ± 17.9 | 884.7 ± 114.8 | 833.8 ± 28.5 | 732.6 ± 9.8 | 626.9 ± 12.4 | 618.0 ± 8.9 | 0.95 ± 0.13 | 1.01 ± 0.04 | 1.15 ± 0.03 | 1.34 ± 0.04 | 1.36 ± 0.03 |
| HRR_D_I_SAMECENTER | 1560.1 ± 13.0 | 1476.3 ± 10.3 | 1437.6 ± 17.2 | 1289.6 ± 41.0 | 1361.4 ± 27.4 | 1365.6 ± 27.4 | 1.06 ± 0.01 | 1.09 ± 0.02 | 1.21 ± 0.04 | 1.15 ± 0.02 | 1.14 ± 0.02 |
| HRR_F_H_SAMECENTER | 2517.2 ± 11.6 | 2425.1 ± 166.6 | 2108.8 ± 70.9 | 1881.8 ± 36.7 | 1654.2 ± 153.8 | 1652.8 ± 157.6 | 1.04 ± 0.07 | 1.19 ± 0.04 | 1.34 ± 0.03 | 1.52 ± 0.14 | 1.52 ± 0.15 |
| HRR_G_G_SAMECENTER | 2658.4 ± 6.8 | 2339.3 ± 36.8 | 2082.4 ± 19.3 | 1972.1 ± 13.1 | 1709.3 ± 129.8 | 1904.2 ± 266.1 | 1.14 ± 0.02 | 1.28 ± 0.01 | 1.35 ± 0.01 | 1.56 ± 0.12 | 1.40 ± 0.20 |
| HRR_H_F_SAMECENTER | 2450.4 ± 83.5 | 2150.1 ± 7.5 | 2131.4 ± 15.9 | 1864.8 ± 17.0 | 1613.0 ± 131.7 | 1612.3 ± 123.2 | 1.14 ± 0.04 | 1.15 ± 0.04 | 1.31 ± 0.05 | 1.52 ± 0.13 | 1.52 ± 0.13 |
| HRR_I_D_SAMECENTER | 1559.7 ± 13.1 | 1467.4 ± 12.6 | 1431.5 ± 2.0 | 1272.1 ± 12.4 | 1375.4 ± 12.7 | 1447.4 ± 137.2 | 1.06 ± 0.01 | 1.09 ± 0.01 | 1.23 ± 0.02 | 1.13 ± 0.01 | 1.08 ± 0.10 |
| HRR_J_P_SAMECENTER | 1187.4 ± 2.7 | 1168.0 ± 6.4 | 1121.3 ± 5.4 | 994.1 ± 2.7 | 985.3 ± 9.1 | 990.7 ± 21.4 | 1.02 ± 0.01 | 1.06 ± 0.01 | 1.19 ± 0.00 | 1.21 ± 0.01 | 1.20 ± 0.03 |
| HRR_P_J_SAMECENTER | 1196.4 ± 1.7 | 1149.5 ± 5.2 | 1131.4 ± 2.4 | 1006.4 ± 15.1 | 1002.1 ± 26.6 | 1007.2 ± 21.0 | 1.04 ± 0.00 | 1.06 ± 0.00 | 1.19 ± 0.02 | 1.19 ± 0.03 | 1.19 ± 0.02 |
| VRR_S_S | 4.9 ± 0.3 | 5.0 ± 0.3 | 5.2 ± 0.3 | 5.0 ± 0.2 | 4.8 ± 0.1 | 4.7 ± 0.1 | 0.98 ± 0.09 | 0.94 ± 0.08 | 0.99 ± 0.07 | 1.02 ± 0.06 | 1.06 ± 0.07 |
| VRR_P_S | 26.9 ± 0.3 | 24.5 ± 1.3 | 24.7 ± 0.9 | 24.2 ± 1.2 | 25.3 ± 1.5 | 24.4 ± 1.0 | 1.10 ± 0.06 | 1.09 ± 0.04 | 1.11 ± 0.06 | 1.06 ± 0.06 | 1.10 ± 0.04 |
| VRR_S_P | 24.6 ± 1.1 | 23.5 ± 1.2 | 23.9 ± 1.0 | 23.6 ± 1.2 | 24.8 ± 1.4 | 24.1 ± 0.7 | 1.05 ± 0.07 | 1.03 ± 0.06 | 1.04 ± 0.07 | 0.99 ± 0.07 | 1.02 ± 0.06 |
| VRR_D_S | 34.7 ± 0.4 | 34.7 ± 0.5 | 33.7 ± 2.4 | 32.8 ± 2.8 | 37.6 ± 1.2 | 35.0 ± 0.7 | 1.00 ± 0.02 | 1.03 ± 0.08 | 1.06 ± 0.09 | 0.92 ± 0.03 | 0.99 ± 0.02 |
| VRR_P_P | 48.9 ± 6.9 | 39.6 ± 2.9 | 40.8 ± 4.5 | 39.5 ± 3.8 | 41.9 ± 1.4 | 37.7 ± 1.3 | 1.24 ± 0.20 | 1.20 ± 0.21 | 1.24 ± 0.21 | 1.17 ± 0.17 | 1.30 ± 0.19 |
| VRR_S_D | 33.1 ± 3.9 | 34.0 ± 2.2 | 32.0 ± 2.5 | 32.0 ± 3.8 | 36.2 ± 3.4 | 31.8 ± 2.2 | 0.97 ± 0.13 | 1.03 ± 0.15 | 1.03 ± 0.17 | 0.92 ± 0.14 | 1.04 ± 0.14 |
| VRR_D_P | 148.6 ± 2.0 | 100.9 ± 0.5 | 95.5 ± 1.1 | 96.1 ± 1.1 | 101.5 ± 6.2 | 98.0 ± 3.5 | 1.47 ± 0.02 | 1.56 ± 0.03 | 1.55 ± 0.03 | 1.46 ± 0.09 | 1.52 ± 0.06 |
| VRR_F_S | 81.2 ± 2.7 | 81.9 ± 2.1 | 70.4 ± 2.7 | 70.4 ± 2.4 | 70.9 ± 2.6 | 71.3 ± 2.6 | 0.99 ± 0.04 | 1.15 ± 0.06 | 1.15 ± 0.06 | 1.15 ± 0.06 | 1.14 ± 0.06 |
| VRR_P_D | 137.5 ± 5.1 | 102.6 ± 1.1 | 102.4 ± 1.5 | 102.2 ± 1.5 | 103.1 ± 2.1 | 105.0 ± 2.9 | 1.34 ± 0.05 | 1.34 ± 0.05 | 1.35 ± 0.05 | 1.33 ± 0.06 | 1.31 ± 0.06 |
| VRR_S_F | 76.7 ± 0.4 | 77.9 ± 1.1 | 68.6 ± 1.5 | 68.3 ± 1.6 | 67.9 ± 0.2 | 69.0 ± 1.6 | 0.98 ± 0.02 | 1.12 ± 0.02 | 1.12 ± 0.03 | 1.13 ± 0.01 | 1.11 ± 0.03 |
| VRR_D_D | 634.9 ± 27.0 | 438.4 ± 19.0 | 323.0 ± 46.7 | 257.7 ± 7.9 | 259.1 ± 5.8 | 259.9 ± 9.1 | 1.45 ± 0.09 | 1.97 ± 0.30 | 2.46 ± 0.13 | 2.45 ± 0.12 | 2.44 ± 0.13 |
| VRR_F_P | 488.6 ± 16.4 | 236.1 ± 1.2 | 199.9 ± 1.9 | 188.5 ± 1.3 | 189.9 ± 0.7 | 189.3 ± 0.3 | 2.07 ± 0.07 | 2.44 ± 0.08 | 2.59 ± 0.09 | 2.57 ± 0.09 | 2.58 ± 0.09 |
| VRR_G_S | 171.2 ± 3.3 | 181.4 ± 1.4 | 138.2 ± 1.4 | 138.8 ± 0.9 | 140.1 ± 1.0 | 137.9 ± 1.1 | 0.94 ± 0.02 | 1.24 ± 0.03 | 1.23 ± 0.02 | 1.22 ± 0.03 | 1.24 ± 0.03 |
| VRR_P_F | 421.3 ± 12.9 | 241.4 ± 3.0 | 227.2 ± 1.5 | 223.4 ± 10.4 | 218.5 ± 10.1 | 217.2 ± 8.8 | 1.75 ± 0.06 | 1.85 ± 0.06 | 1.89 ± 0.11 | 1.93 ± 0.11 | 1.94 ± 0.10 |
| VRR_S_G | 171.7 ± 0.5 | 182.6 ± 3.1 | 141.7 ± 4.0 | 141.8 ± 5.1 | 143.1 ± 3.7 | 141.1 ± 2.7 | 0.94 ± 0.02 | 1.21 ± 0.03 | 1.21 ± 0.04 | 1.20 ± 0.03 | 1.22 ± 0.02 |
| VRR_D_F | 1498.6 ± 32.3 | 827.2 ± 16.7 | 696.2 ± 21.9 | 667.9 ± 15.7 | 627.8 ± 18.6 | 626.2 ± 15.8 | 1.81 ± 0.05 | 2.15 ± 0.08 | 2.24 ± 0.07 | 2.39 ± 0.09 | 2.39 ± 0.08 |
| VRR_F_D | 1624.6 ± 40.7 | 893.6 ± 8.7 | 559.5 ± 10.2 | 504.9 ± 7.7 | 495.6 ± 5.0 | 502.2 ± 13.0 | 1.82 ± 0.05 | 2.90 ± 0.09 | 3.22 ± 0.09 | 3.28 ± 0.09 | 3.23 ± 0.12 |
| VRR_G_P | 1152.8 ± 26.0 | 576.7 ± 2.9 | 393.1 ± 0.5 | 346.3 ± 3.9 | 347.5 ± 3.1 | 350.7 ± 8.1 | 2.00 ± 0.05 | 2.93 ± 0.07 | 3.33 ± 0.08 | 3.32 ± 0.08 | 3.29 ± 0.11 |
| VRR_H_S | 387.9 ± 7.6 | 376.6 ± 8.8 | 260.3 ± 2.9 | 260.5 ± 2.0 | 261.8 ± 1.3 | 262.8 ± 0.7 | 1.03 ± 0.03 | 1.49 ± 0.03 | 1.49 ± 0.03 | 1.48 ± 0.03 | 1.48 ± 0.03 |
| VRR_P_G | 987.4 ± 37.7 | 574.1 ± 5.8 | 518.1 ± 11.7 | 510.8 ± 3.9 | 513.1 ± 5.8 | 508.8 ± 5.8 | 1.72 ± 0.07 | 1.91 ± 0.08 | 1.93 ± 0.08 | 1.92 ± 0.08 | 1.94 ± 0.08 |
| VRR_S_H | 393.4 ± 4.7 | 371.8 ± 1.6 | 259.3 ± 1.2 | 258.7 ± 1.3 | 258.6 ± 1.2 | 263.1 ± 1.7 | 1.06 ± 0.01 | 1.52 ± 0.02 | 1.52 ± 0.02 | 1.52 ± 0.02 | 1.50 ± 0.02 |
| VRR_D_G | 3075.3 ± 28.8 | 1477.8 ± 14.5 | 1469.8 ± 11.1 | 2397.6 ± 1690.6 | 1405.5 ± 3.5 | 1412.7 ± 18.9 | 2.08 ± 0.03 | 2.09 ± 0.03 | 1.28 ± 0.90 | 2.19 ± 0.02 | 2.18 ± 0.04 |
| VRR_F_F | 4324.6 ± 9.8 | 2249.4 ± 14.7 | 1262.3 ± 29.9 | 1341.7 ± 12.2 | 1338.8 ± 18.9 | 1335.9 ± 4.0 | 1.92 ± 0.01 | 3.43 ± 0.08 | 3.22 ± 0.03 | 3.23 ± 0.05 | 3.24 ± 0.01 |
| VRR_G_D | 3788.2 ± 21.0 | 1468.3 ± 7.9 | 1010.9 ± 19.7 | 1042.9 ± 25.4 | 1043.4 ± 11.9 | 1056.0 ± 7.9 | 2.58 ± 0.02 | 3.75 ± 0.08 | 3.63 ± 0.09 | 3.63 ± 0.05 | 3.59 ± 0.03 |
| VRR_H_P | 2621.8 ± 6.1 | 1042.7 ± 3.7 | 705.6 ± 11.6 | 587.3 ± 4.3 | 573.3 ± 8.1 | 576.8 ± 6.6 | 2.51 ± 0.01 | 3.72 ± 0.06 | 4.46 ± 0.03 | 4.57 ± 0.07 | 4.55 ± 0.05 |
| VRR_I_S | 743.4 ± 5.0 | 715.6 ± 10.9 | 457.1 ± 3.8 | 412.2 ± 3.4 | 406.9 ± 0.6 | 409.0 ± 3.5 | 1.04 ± 0.02 | 1.63 ± 0.02 | 1.80 ± 0.02 | 1.83 ± 0.01 | 1.82 ± 0.02 |
| VRR_P_H | 2001.6 ± 41.8 | 997.9 ± 6.3 | 884.6 ± 19.1 | 819.9 ± 40.1 | 816.6 ± 38.1 | 813.7 ± 36.7 | 2.01 ± 0.04 | 2.26 ± 0.07 | 2.44 ± 0.13 | 2.45 ± 0.13 | 2.46 ± 0.12 |
| VRR_S_I | 750.0 ± 20.9 | 710.2 ± 12.7 | 455.9 ± 5.5 | 410.5 ± 2.4 | 421.3 ± 17.3 | 412.1 ± 3.3 | 1.06 ± 0.03 | 1.64 ± 0.05 | 1.83 ± 0.05 | 1.78 ± 0.09 | 1.82 ± 0.05 |
| VRR_D_H | 6624.2 ± 9.9 | 2344.2 ± 41.7 | 2533.7 ± 46.4 | 2642.4 ± 12.9 | 2770.2 ± 265.4 | 2633.1 ± 25.0 | 2.83 ± 0.05 | 2.61 ± 0.05 | 2.51 ± 0.01 | 2.39 ± 0.23 | 2.52 ± 0.02 |
| VRR_F_G | 11680.7 ± 2187.0 | 4897.6 ± 242.0 | 2599.7 ± 58.4 | 2484.5 ± 12.4 | 2484.7 ± 34.4 | 2502.1 ± 7.1 | 2.38 ± 0.46 | 4.49 ± 0.85 | 4.70 ± 0.88 | 4.70 ± 0.88 | 4.67 ± 0.87 |
| VRR_G_F | 12972.0 ± 2090.3 | 5248.4 ± 23.9 | 2135.4 ± 44.5 | 2142.2 ± 23.4 | 2140.5 ± 10.5 | 2145.1 ± 17.3 | 2.47 ± 0.40 | 6.07 ± 0.99 | 6.06 ± 0.98 | 6.06 ± 0.98 | 6.05 ± 0.98 |
| VRR_H_D | 9618.0 ± 32.5 | 2448.5 ± 55.0 | 1648.8 ± 31.9 | 1606.9 ± 4.1 | 2664.7 ± 1838.4 | 1608.2 ± 16.7 | 3.93 ± 0.09 | 5.83 ± 0.11 | 5.99 ± 0.03 | 3.61 ± 2.49 | 5.98 ± 0.07 |
| VRR_I_P | 6194.6 ± 12.1 | 1706.9 ± 8.5 | 1089.7 ± 8.4 | 987.7 ± 9.6 | 979.9 ± 14.1 | 981.6 ± 13.0 | 3.63 ± 0.02 | 5.68 ± 0.05 | 6.27 ± 0.06 | 6.32 ± 0.09 | 6.31 ± 0.08 |
| VRR_J_S | 1410.6 ± 59.1 | 1299.5 ± 41.6 | 745.1 ± 10.9 | 667.2 ± 10.9 | 660.0 ± 11.2 | 658.9 ± 7.6 | 1.09 ± 0.06 | 1.89 ± 0.08 | 2.11 ± 0.10 | 2.14 ± 0.10 | 2.14 ± 0.09 |
| VRR_P_I | 3438.7 ± 53.7 | 1717.1 ± 4.4 | 1317.3 ± 6.9 | 1261.9 ± 3.9 | 1265.0 ± 6.5 | 1260.4 ± 19.7 | 2.00 ± 0.03 | 2.61 ± 0.04 | 2.72 ± 0.04 | 2.72 ± 0.04 | 2.73 ± 0.06 |
| VRR_S_J | 1419.5 ± 71.2 | 1272.8 ± 47.8 | 748.0 ± 7.7 | 653.0 ± 3.2 | 657.8 ± 9.5 | 656.3 ± 2.4 | 1.12 ± 0.07 | 1.90 ± 0.10 | 2.17 ± 0.11 | 2.16 ± 0.11 | 2.16 ± 0.11 |
| VRR_D_I | 13074.2 ± 27.1 | 4003.5 ± 81.7 | 3399.4 ± 45.4 | 3611.3 ± 17.1 | 3600.8 ± 33.0 | 3599.2 ± 7.1 | 3.27 ± 0.07 | 3.85 ± 0.05 | 3.62 ± 0.02 | 3.63 ± 0.03 | 3.63 ± 0.01 |
| VRR_F_H | 19487.5 ± 52.1 | 8016.3 ± 8.7 | 4733.1 ± 277.0 | 4986.2 ± 44.3 | 4959.2 ± 31.7 | 4959.5 ± 43.3 | 2.43 ± 0.01 | 4.12 ± 0.24 | 3.91 ± 0.04 | 3.93 ± 0.03 | 3.93 ± 0.04 |
| VRR_G_G | 24131.3 ± 8.0 | 13034.6 ± 480.6 | 4050.6 ± 86.9 | 3932.9 ± 59.3 | 3922.6 ± 50.7 | 3915.7 ± 60.5 | 1.85 ± 0.07 | 5.96 ± 0.13 | 6.14 ± 0.09 | 6.15 ± 0.08 | 6.16 ± 0.10 |
| VRR_H_F | 22413.7 ± 76.1 | 8955.1 ± 1479.8 | 3394.9 ± 58.1 | 3165.7 ± 22.8 | 3135.4 ± 11.0 | 3166.7 ± 40.0 | 2.50 ± 0.41 | 6.60 ± 0.12 | 7.08 ± 0.06 | 7.15 ± 0.03 | 7.08 ± 0.09 |
| VRR_I_D | 18828.2 ± 17.6 | 4070.5 ± 133.6 | 2473.8 ± 30.0 | 2419.9 ± 349.9 | 2232.0 ± 25.3 | 2252.5 ± 13.8 | 4.63 ± 0.15 | 7.61 ± 0.09 | 7.78 ± 1.12 | 8.44 ± 0.10 | 8.36 ± 0.05 |
| VRR_J_P | 10542.2 ± 34.5 | 2819.7 ± 16.1 | 1708.5 ± 8.9 | 1490.7 ± 0.4 | 1480.2 ± 4.3 | 1481.3 ± 6.1 | 3.74 ± 0.02 | 6.17 ± 0.04 | 7.07 ± 0.02 | 7.12 ± 0.03 | 7.12 ± 0.04 |
| VRR_K_S | 2482.6 ± 38.9 | 2261.6 ± 67.7 | 1028.1 ± 19.0 | 946.5 ± 20.2 | 947.0 ± 16.8 | 951.9 ± 15.7 | 1.10 ± 0.04 | 2.41 ± 0.06 | 2.62 ± 0.07 | 2.62 ± 0.06 | 2.61 ± 0.06 |
| VRR_P_J | 7054.8 ± 32.4 | 2793.5 ± 17.8 | 1842.7 ± 16.3 | 1800.6 ± 29.9 | 1815.2 ± 14.0 | 1806.1 ± 22.4 | 2.53 ± 0.02 | 3.83 ± 0.04 | 3.92 ± 0.07 | 3.89 ± 0.03 | 3.91 ± 0.05 |
| VRR_S_K | 2538.4 ± 12.1 | 2106.0 ± 5.0 | 1055.2 ± 6.8 | 979.9 ± 22.5 | 963.4 ± 4.6 | 964.8 ± 2.7 | 1.21 ± 0.01 | 2.41 ± 0.02 | 2.59 ± 0.06 | 2.63 ± 0.02 | 2.63 ± 0.01 |
| VRR_S_S_SAMECENTER | 4.6 ± 0.4 | 4.5 ± 0.4 | 4.7 ± 0.4 | 4.6 ± 0.3 | 4.4 ± 0.2 | 4.3 ± 0.2 | 1.02 ± 0.13 | 0.97 ± 0.11 | 0.99 ± 0.11 | 1.04 ± 0.10 | 1.06 ± 0.10 |
| VRR_P_S_SAMECENTER | 21.2 ± 2.0 | 20.8 ± 1.3 | 21.9 ± 0.3 | 21.8 ± 0.6 | 20.5 ± 0.4 | 20.3 ± 0.2 | 1.02 ± 0.11 | 0.97 ± 0.09 | 0.98 ± 0.09 | 1.03 ± 0.10 | 1.05 ± 0.10 |
| VRR_S_P_SAMECENTER | 22.5 ± 0.7 | 22.4 ± 0.6 | 22.6 ± 0.7 | 22.4 ± 1.2 | 21.7 ± 1.6 | 21.5 ± 1.5 | 1.01 ± 0.04 | 1.00 ± 0.04 | 1.00 ± 0.06 | 1.04 ± 0.08 | 1.05 ± 0.08 |
| VRR_D_S_SAMECENTER | 34.5 ± 1.2 | 34.1 ± 1.6 | 33.8 ± 1.4 | 33.8 ± 1.6 | 34.3 ± 1.9 | 34.0 ± 1.7 | 1.01 ± 0.06 | 1.02 ± 0.06 | 1.02 ± 0.06 | 1.01 ± 0.07 | 1.02 ± 0.06 |
| VRR_P_P_SAMECENTER | 37.8 ± 2.5 | 33.3 ± 2.8 | 33.5 ± 2.5 | 33.7 ± 2.5 | 42.2 ± 0.9 | 31.7 ± 1.3 | 1.14 ± 0.12 | 1.13 ± 0.11 | 1.12 ± 0.11 | 0.90 ± 0.06 | 1.19 ± 0.09 |
| VRR_S_D_SAMECENTER | 34.5 ± 3.0 | 34.0 ± 2.8 | 33.7 ± 2.6 | 33.9 ± 2.7 | 34.3 ± 2.1 | 34.0 ± 2.9 | 1.01 ± 0.12 | 1.02 ± 0.12 | 1.02 ± 0.12 | 1.00 ± 0.11 | 1.01 ± 0.13 |
| VRR_D_P_SAMECENTER | 53.0 ± 2.8 | 49.8 ± 2.2 | 51.8 ± 0.5 | 50.9 ± 2.0 | 58.9 ± 3.9 | 50.6 ± 2.8 | 1.06 ± 0.07 | 1.02 ± 0.06 | 1.04 ± 0.07 | 0.90 ± 0.08 | 1.05 ± 0.08 |
| VRR_F_S_SAMECENTER | 45.6 ± 6.0 | 40.9 ± 2.6 | 43.4 ± 6.3 | 45.0 ± 8.5 | 49.4 ± 10.2 | 43.2 ± 6.7 | 1.12 ± 0.16 | 1.05 ± 0.20 | 1.01 ± 0.23 | 0.92 ± 0.23 | 1.06 ± 0.22 |
| VRR_P_D_SAMECENTER | 62.7 ± 2.1 | 56.0 ± 3.5 | 57.8 ± 7.2 | 57.2 ± 5.8 | 63.3 ± 5.3 | 55.1 ± 6.2 | 1.12 ± 0.08 | 1.08 ± 0.14 | 1.10 ± 0.12 | 0.99 ± 0.09 | 1.14 ± 0.13 |
| VRR_S_F_SAMECENTER | 50.1 ± 10.5 | 42.5 ± 3.6 | 42.7 ± 4.3 | 44.0 ± 4.2 | 57.4 ± 10.4 | 42.3 ± 2.9 | 1.18 ± 0.27 | 1.17 ± 0.27 | 1.14 ± 0.26 | 0.87 ± 0.24 | 1.18 ± 0.26 |
| VRR_D_D_SAMECENTER | 109.5 ± 8.2 | 96.8 ± 1.0 | 94.8 ± 1.1 | 94.8 ± 1.0 | 101.1 ± 6.6 | 104.3 ± 2.2 | 1.13 ± 0.09 | 1.16 ± 0.09 | 1.16 ± 0.09 | 1.08 ± 0.11 | 1.05 ± 0.08 |
| VRR_F_P_SAMECENTER | 91.5 ± 3.5 | 90.4 ± 6.5 | 85.7 ± 5.6 | 85.3 ± 5.3 | 96.5 ± 13.6 | 90.3 ± 7.0 | 1.01 ± 0.08 | 1.07 ± 0.08 | 1.07 ± 0.08 | 0.95 ± 0.14 | 1.01 ± 0.09 |
| VRR_G_S_SAMECENTER | 57.3 ± 5.6 | 57.0 ± 4.4 | 56.6 ± 2.1 | 54.9 ± 0.5 | 80.3 ± 1.6 | 55.6 ± 2.2 | 1.01 ± 0.13 | 1.01 ± 0.11 | 1.04 ± 0.10 | 0.71 ± 0.07 | 1.03 ± 0.11 |
| VRR_P_F_SAMECENTER | 91.5 ± 4.6 | 88.9 ± 9.5 | 86.9 ± 7.2 | 86.6 ± 6.6 | 89.1 ± 1.8 | 92.2 ± 5.7 | 1.03 ± 0.12 | 1.05 ± 0.10 | 1.06 ± 0.10 | 1.03 ± 0.06 | 0.99 ± 0.08 |
| VRR_S_G_SAMECENTER | 56.5 ± 4.4 | 56.6 ± 4.3 | 55.7 ± 1.1 | 54.5 ± 1.2 | 80.2 ± 1.2 | 54.7 ± 3.4 | 1.00 ± 0.11 | 1.01 ± 0.08 | 1.04 ± 0.08 | 0.70 ± 0.06 | 1.03 ± 0.10 |
| VRR_D_F_SAMECENTER | 210.7 ± 2.1 | 196.8 ± 3.6 | 197.9 ± 1.8 | 190.8 ± 17.6 | 185.2 ± 11.2 | 183.8 ± 11.1 | 1.07 ± 0.02 | 1.06 ± 0.01 | 1.10 ± 0.10 | 1.14 ± 0.07 | 1.15 ± 0.07 |
| VRR_F_D_SAMECENTER | 226.1 ± 23.4 | 211.2 ± 5.9 | 209.5 ± 9.1 | 195.5 ± 29.0 | 190.2 ± 32.4 | 196.8 ± 25.2 | 1.07 ± 0.11 | 1.08 ± 0.12 | 1.16 ± 0.21 | 1.19 ± 0.24 | 1.15 ± 0.19 |
| VRR_G_P_SAMECENTER | 146.0 ± 6.3 | 133.1 ± 1.7 | 133.7 ± 2.2 | 163.3 ± 22.3 | 152.9 ± 27.1 | 159.5 ± 37.9 | 1.10 ± 0.05 | 1.09 ± 0.05 | 0.89 ± 0.13 | 0.96 ± 0.17 | 0.92 ± 0.22 |
| VRR_H_S_SAMECENTER | 112.0 ± 1.6 | 89.4 ± 2.9 | 90.0 ± 1.8 | 88.7 ± 1.6 | 127.8 ± 11.4 | 99.3 ± 5.3 | 1.25 ± 0.04 | 1.25 ± 0.03 | 1.26 ± 0.03 | 0.88 ± 0.08 | 1.13 ± 0.06 |
| VRR_P_G_SAMECENTER | 145.9 ± 1.7 | 140.3 ± 8.6 | 143.8 ± 5.9 | 159.9 ± 6.0 | 151.2 ± 11.0 | 149.3 ± 11.2 | 1.04 ± 0.07 | 1.01 ± 0.04 | 0.91 ± 0.04 | 0.97 ± 0.07 | 0.98 ± 0.07 |
| VRR_S_H_SAMECENTER | 119.6 ± 15.3 | 98.9 ± 5.8 | 99.2 ± 4.7 | 98.8 ± 3.6 | 128.8 ± 6.4 | 99.5 ± 7.4 | 1.21 ± 0.17 | 1.21 ± 0.16 | 1.21 ± 0.16 | 0.93 ± 0.13 | 1.20 ± 0.18 |
| VRR_D_G_SAMECENTER | 453.9 ± 6.7 | 414.0 ± 10.5 | 431.9 ± 7.0 | 391.8 ± 1.1 | 392.4 ± 12.5 | 391.2 ± 3.6 | 1.10 ± 0.03 | 1.05 ± 0.02 | 1.16 ± 0.02 | 1.16 ± 0.04 | 1.16 ± 0.02 |
| VRR_F_F_SAMECENTER | 522.4 ± 1.5 | 492.5 ± 2.3 | 485.4 ± 5.7 | 464.3 ± 4.4 | 459.3 ± 1.8 | 464.2 ± 2.1 | 1.06 ± 0.01 | 1.08 ± 0.01 | 1.12 ± 0.01 | 1.14 ± 0.01 | 1.13 ± 0.01 |
| VRR_G_D_SAMECENTER | 465.8 ± 8.0 | 447.9 ± 34.4 | 469.2 ± 77.0 | 403.7 ± 7.0 | 396.5 ± 10.8 | 405.2 ± 8.1 | 1.04 ± 0.08 | 0.99 ± 0.16 | 1.15 ± 0.03 | 1.17 ± 0.04 | 1.15 ± 0.03 |
| VRR_H_P_SAMECENTER | 309.2 ± 15.1 | 302.2 ± 15.7 | 295.3 ± 4.4 | 279.8 ± 16.9 | 278.4 ± 12.6 | 279.9 ± 14.8 | 1.02 ± 0.07 | 1.05 ± 0.05 | 1.11 ± 0.09 | 1.11 ± 0.07 | 1.10 ± 0.08 |
| VRR_I_S_SAMECENTER | 177.9 ± 3.4 | 175.0 ± 1.7 | 175.7 ± 1.9 | 172.8 ± 1.7 | 174.8 ± 2.1 | 173.6 ± 0.8 | 1.02 ± 0.02 | 1.01 ± 0.02 | 1.03 ± 0.02 | 1.02 ± 0.02 | 1.03 ± 0.02 |
| VRR_P_H_SAMECENTER | 309.7 ± 4.4 | 285.3 ± 6.4 | 300.9 ± 1.6 | 276.6 ± 4.8 | 276.7 ± 4.4 | 275.1 ± 7.5 | 1.09 ± 0.03 | 1.03 ± 0.02 | 1.12 ± 0.02 | 1.12 ± 0.02 | 1.13 ± 0.03 |
| VRR_S_I_SAMECENTER | 177.7 ± 1.7 | 172.5 ± 0.6 | 179.5 ± 4.4 | 175.8 ± 3.4 | 173.8 ± 1.5 | 173.8 ± 1.5 | 1.03 ± 0.01 | 0.99 ± 0.03 | 1.01 ± 0.02 | 1.02 ± 0.01 | 1.02 ± 0.01 |
| VRR_D_H_SAMECENTER | 809.7 ± 8.0 | 787.1 ± 8.8 | 782.1 ± 19.1 | 761.0 ± 8.9 | 775.5 ± 8.8 | 777.8 ± 15.9 | 1.03 ± 0.02 | 1.04 ± 0.03 | 1.06 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.02 |
| VRR_F_G_SAMECENTER | 976.8 ± 14.5 | 943.4 ± 7.4 | 928.7 ± 10.0 | 890.1 ± 12.2 | 887.7 ± 4.8 | 883.2 ± 3.5 | 1.04 ± 0.02 | 1.05 ± 0.02 | 1.10 ± 0.02 | 1.10 ± 0.02 | 1.11 ± 0.02 |
| VRR_G_F_SAMECENTER | 982.0 ± 23.0 | 938.6 ± 19.9 | 937.8 ± 5.9 | 885.7 ± 11.1 | 879.3 ± 22.6 | 883.8 ± 16.3 | 1.05 ± 0.03 | 1.05 ± 0.03 | 1.11 ± 0.03 | 1.12 ± 0.04 | 1.11 ± 0.03 |
| VRR_H_D_SAMECENTER | 828.1 ± 10.7 | 791.5 ± 7.8 | 779.8 ± 2.4 | 750.3 ± 9.8 | 770.7 ± 9.5 | 761.8 ± 17.6 | 1.05 ± 0.02 | 1.06 ± 0.01 | 1.10 ± 0.02 | 1.07 ± 0.02 | 1.09 ± 0.03 |
| VRR_I_P_SAMECENTER | 532.8 ± 11.3 | 514.0 ± 7.0 | 503.0 ± 4.6 | 477.3 ± 6.6 | 466.1 ± 4.7 | 475.2 ± 9.0 | 1.04 ± 0.03 | 1.06 ± 0.02 | 1.12 ± 0.03 | 1.14 ± 0.03 | 1.12 ± 0.03 |
| VRR_J_S_SAMECENTER | 433.4 ± 25.6 | 434.2 ± 23.5 | 426.0 ± 18.6 | 336.1 ± 31.3 | 326.4 ± 21.6 | 322.8 ± 23.5 | 1.00 ± 0.08 | 1.02 ± 0.07 | 1.29 ± 0.14 | 1.33 ± 0.12 | 1.34 ± 0.13 |
| VRR_P_I_SAMECENTER | 546.9 ± 21.5 | 520.9 ± 9.3 | 521.8 ± 16.5 | 478.3 ± 5.8 | 471.7 ± 12.8 | 475.1 ± 8.5 | 1.05 ± 0.05 | 1.05 ± 0.05 | 1.14 ± 0.05 | 1.16 ± 0.06 | 1.15 ± 0.05 |
| VRR_S_J_SAMECENTER | 435.0 ± 11.6 | 432.3 ± 19.9 | 425.6 ± 15.3 | 360.4 ± 47.8 | 325.3 ± 10.8 | 323.1 ± 6.6 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.21 ± 0.16 | 1.34 ± 0.06 | 1.35 ± 0.05 |
| VRR_D_I_SAMECENTER | 1360.6 ± 7.4 | 1311.1 ± 12.3 | 1306.6 ± 19.7 | 1303.0 ± 10.7 | 1307.7 ± 14.8 | 1317.7 ± 14.3 | 1.04 ± 0.01 | 1.04 ± 0.02 | 1.04 ± 0.01 | 1.04 ± 0.01 | 1.03 ± 0.01 |
| VRR_F_H_SAMECENTER | 1591.5 ± 13.3 | 1526.2 ± 48.0 | 1544.1 ± 17.6 | 1644.0 ± 27.7 | 1642.2 ± 24.8 | 1646.4 ± 20.9 | 1.04 ± 0.03 | 1.03 ± 0.01 | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.97 ± 0.01 |
| VRR_G_G_SAMECENTER | 1679.9 ± 8.2 | 1582.6 ± 1.0 | 1613.8 ± 7.2 | 1605.9 ± 12.1 | 1609.5 ± 8.6 | 1608.1 ± 6.9 | 1.06 ± 0.01 | 1.04 ± 0.01 | 1.05 ± 0.01 | 1.04 ± 0.01 | 1.04 ± 0.01 |
| VRR_H_F_SAMECENTER | 1617.2 ± 7.3 | 1497.3 ± 11.4 | 1551.6 ± 7.5 | 1568.9 ± 9.0 | 1561.6 ± 12.5 | 1559.7 ± 15.8 | 1.08 ± 0.01 | 1.04 ± 0.01 | 1.03 ± 0.01 | 1.04 ± 0.01 | 1.04 ± 0.01 |
| VRR_I_D_SAMECENTER | 1360.2 ± 4.9 | 1326.8 ± 13.2 | 1311.7 ± 7.5 | 1291.7 ± 10.7 | 1290.0 ± 8.1 | 1289.2 ± 5.6 | 1.03 ± 0.01 | 1.04 ± 0.01 | 1.05 ± 0.01 | 1.05 ± 0.01 | 1.06 ± 0.01 |
| VRR_J_P_SAMECENTER | 936.1 ± 4.5 | 897.7 ± 6.7 | 909.2 ± 13.2 | 898.8 ± 12.9 | 894.2 ± 6.8 | 901.6 ± 9.4 | 1.04 ± 0.01 | 1.03 ± 0.02 | 1.04 ± 0.02 | 1.05 ± 0.01 | 1.04 ± 0.01 |
| VRR_K_S_SAMECENTER | 704.6 ± 11.7 | 695.1 ± 6.2 | 548.9 ± 4.2 | 467.0 ± 5.5 | 457.8 ± 2.3 | 458.9 ± 5.1 | 1.01 ± 0.02 | 1.28 ± 0.02 | 1.51 ± 0.03 | 1.54 ± 0.03 | 1.54 ± 0.03 |
| VRR_P_J_SAMECENTER | 971.8 ± 2.4 | 939.8 ± 9.2 | 1003.3 ± 8.6 | 894.6 ± 6.4 | 890.3 ± 18.5 | 883.8 ± 11.4 | 1.03 ± 0.01 | 0.97 ± 0.01 | 1.09 ± 0.01 | 1.09 ± 0.02 | 1.10 ± 0.01 |
| VRR_S_K_SAMECENTER | 712.2 ± 4.7 | 703.6 ± 5.5 | 554.1 ± 9.1 | 470.9 ± 9.4 | 464.4 ± 13.5 | 465.2 ± 14.7 | 1.01 ± 0.01 | 1.29 ± 0.02 | 1.51 ± 0.03 | 1.53 ± 0.05 | 1.53 ± 0.05 |

### Per kernel: float, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 127.6 ± 1.1 | 107.0 ± 6.8 | 107.7 ± 3.4 | 106.8 ± 5.3 | 117.1 ± 5.7 | 117.5 ± 6.4 | 1.19 ± 0.08 | 1.18 ± 0.04 | 1.19 ± 0.06 | 1.09 ± 0.05 | 1.09 ± 0.06 |
| HRR_D_P | 231.5 ± 1.4 | 229.6 ± 4.4 | 218.6 ± 5.3 | 215.0 ± 2.8 | 210.1 ± 1.2 | 206.5 ± 2.8 | 1.01 ± 0.02 | 1.06 ± 0.03 | 1.08 ± 0.02 | 1.10 ± 0.01 | 1.12 ± 0.02 |
| HRR_P_D | 243.2 ± 3.9 | 229.4 ± 5.8 | 216.3 ± 4.1 | 216.5 ± 3.6 | 210.3 ± 1.7 | 216.3 ± 7.1 | 1.06 ± 0.03 | 1.12 ± 0.03 | 1.12 ± 0.03 | 1.16 ± 0.02 | 1.12 ± 0.04 |
| HRR_D_D | 900.4 ± 17.6 | 682.7 ± 12.5 | 568.6 ± 8.7 | 601.2 ± 39.6 | 484.9 ± 4.6 | 491.9 ± 14.7 | 1.32 ± 0.04 | 1.58 ± 0.04 | 1.50 ± 0.10 | 1.86 ± 0.04 | 1.83 ± 0.07 |
| HRR_F_P | 551.8 ± 16.9 | 548.0 ± 41.5 | 457.2 ± 10.5 | 449.9 ± 0.9 | 399.8 ± 1.5 | 411.7 ± 3.1 | 1.01 ± 0.08 | 1.21 ± 0.05 | 1.23 ± 0.04 | 1.38 ± 0.04 | 1.34 ± 0.04 |
| HRR_P_F | 573.7 ± 22.0 | 523.5 ± 5.8 | 445.9 ± 6.3 | 440.5 ± 2.0 | 407.8 ± 12.3 | 422.6 ± 8.7 | 1.10 ± 0.04 | 1.29 ± 0.05 | 1.30 ± 0.05 | 1.41 ± 0.07 | 1.36 ± 0.06 |
| HRR_D_F | 1589.3 ± 73.0 | 1621.5 ± 73.4 | 1311.5 ± 92.3 | 1352.5 ± 66.3 | 1023.2 ± 43.3 | 981.1 ± 9.5 | 0.98 ± 0.06 | 1.21 ± 0.10 | 1.18 ± 0.08 | 1.55 ± 0.10 | 1.62 ± 0.08 |
| HRR_F_D | 1478.5 ± 50.0 | 1540.0 ± 34.8 | 1225.6 ± 14.2 | 1288.0 ± 21.5 | 961.3 ± 8.0 | 957.3 ± 11.5 | 0.96 ± 0.04 | 1.21 ± 0.04 | 1.15 ± 0.04 | 1.54 ± 0.05 | 1.54 ± 0.06 |
| HRR_G_P | 1206.1 ± 54.7 | 1245.5 ± 17.3 | 889.2 ± 6.4 | 908.8 ± 35.2 | 727.0 ± 4.3 | 726.4 ± 1.6 | 0.97 ± 0.05 | 1.36 ± 0.06 | 1.33 ± 0.08 | 1.66 ± 0.08 | 1.66 ± 0.08 |
| HRR_P_G | 1170.6 ± 11.4 | 1181.2 ± 6.6 | 858.1 ± 7.0 | 854.0 ± 9.4 | 734.0 ± 5.6 | 735.3 ± 2.9 | 0.99 ± 0.01 | 1.36 ± 0.02 | 1.37 ± 0.02 | 1.59 ± 0.02 | 1.59 ± 0.02 |
| HRR_D_G | 2932.0 ± 75.5 | 2742.6 ± 48.6 | 2218.7 ± 59.0 | 2005.8 ± 76.1 | 1774.9 ± 20.3 | 1740.2 ± 34.9 | 1.07 ± 0.03 | 1.32 ± 0.05 | 1.46 ± 0.07 | 1.65 ± 0.05 | 1.68 ± 0.06 |
| HRR_F_F | 3336.6 ± 91.9 | 3142.3 ± 23.6 | 2509.8 ± 39.5 | 2276.1 ± 54.6 | 1942.4 ± 29.5 | 1922.1 ± 36.9 | 1.06 ± 0.03 | 1.33 ± 0.04 | 1.47 ± 0.05 | 1.72 ± 0.05 | 1.74 ± 0.06 |
| HRR_G_D | 2859.1 ± 69.9 | 2667.2 ± 53.3 | 2099.7 ± 31.1 | 1947.8 ± 54.4 | 1722.7 ± 23.7 | 1727.2 ± 25.5 | 1.07 ± 0.03 | 1.36 ± 0.04 | 1.47 ± 0.05 | 1.66 ± 0.05 | 1.66 ± 0.05 |
| HRR_H_P | 2212.4 ± 105.1 | 2204.5 ± 19.7 | 1594.7 ± 15.9 | 1485.5 ± 22.1 | 1262.5 ± 34.7 | 1261.6 ± 49.3 | 1.00 ± 0.05 | 1.39 ± 0.07 | 1.49 ± 0.07 | 1.75 ± 0.10 | 1.75 ± 0.11 |
| HRR_P_H | 2366.1 ± 87.9 | 2224.3 ± 95.7 | 1628.2 ± 63.5 | 1556.9 ± 37.7 | 1373.2 ± 52.0 | 1380.6 ± 48.9 | 1.06 ± 0.06 | 1.45 ± 0.08 | 1.52 ± 0.07 | 1.72 ± 0.09 | 1.71 ± 0.09 |
| HRR_D_H | 4880.6 ± 74.4 | 4555.8 ± 57.1 | 3609.5 ± 42.2 | 3506.5 ± 70.7 | 3205.6 ± 9.5 | 3227.5 ± 29.2 | 1.07 ± 0.02 | 1.35 ± 0.03 | 1.39 ± 0.04 | 1.52 ± 0.02 | 1.51 ± 0.03 |
| HRR_F_G | 7814.4 ± 134.6 | 5894.6 ± 53.2 | 4873.5 ± 56.5 | 4500.9 ± 82.4 | 4066.4 ± 26.9 | 4072.1 ± 30.1 | 1.33 ± 0.03 | 1.60 ± 0.03 | 1.74 ± 0.04 | 1.92 ± 0.04 | 1.92 ± 0.04 |
| HRR_G_F | 8245.6 ± 80.6 | 5610.8 ± 5.1 | 4584.5 ± 243.0 | 4202.7 ± 106.6 | 3600.7 ± 36.5 | 3587.6 ± 19.0 | 1.47 ± 0.01 | 1.80 ± 0.10 | 1.96 ± 0.05 | 2.29 ± 0.03 | 2.30 ± 0.03 |
| HRR_H_D | 4676.1 ± 60.7 | 4415.0 ± 82.7 | 3366.3 ± 96.7 | 3274.5 ± 40.9 | 3010.7 ± 63.3 | 2998.0 ± 95.6 | 1.06 ± 0.02 | 1.39 ± 0.04 | 1.43 ± 0.03 | 1.55 ± 0.04 | 1.56 ± 0.05 |
| HRR_I_P | 3778.4 ± 88.7 | 3715.4 ± 66.3 | 2520.4 ± 61.1 | 2274.8 ± 58.2 | 1907.2 ± 9.6 | 1905.2 ± 9.6 | 1.02 ± 0.03 | 1.50 ± 0.05 | 1.66 ± 0.06 | 1.98 ± 0.05 | 1.98 ± 0.05 |
| HRR_P_I | 4076.2 ± 467.5 | 3622.3 ± 14.7 | 2467.9 ± 12.9 | 2259.6 ± 39.9 | 2108.6 ± 13.9 | 2399.6 ± 439.5 | 1.13 ± 0.13 | 1.65 ± 0.19 | 1.80 ± 0.21 | 1.93 ± 0.22 | 1.70 ± 0.37 |
| HRR_D_I | 10892.9 ± 95.9 | 8339.1 ± 83.8 | 6136.0 ± 52.7 | 5901.1 ± 68.7 | 4890.5 ± 20.3 | 6090.0 ± 2031.6 | 1.31 ± 0.02 | 1.78 ± 0.02 | 1.85 ± 0.03 | 2.23 ± 0.02 | 1.79 ± 0.60 |
| HRR_F_H | 12201.9 ± 105.4 | 9087.6 ± 103.2 | 6876.1 ± 67.6 | 7159.3 ± 38.6 | 6258.1 ± 44.1 | 6034.1 ± 46.8 | 1.34 ± 0.02 | 1.77 ± 0.02 | 1.70 ± 0.02 | 1.95 ± 0.02 | 2.02 ± 0.02 |
| HRR_G_G | 12979.5 ± 299.3 | 10062.2 ± 37.7 | 8516.4 ± 13.2 | 7878.6 ± 48.4 | 8055.5 ± 1060.9 | 7354.8 ± 45.9 | 1.29 ± 0.03 | 1.52 ± 0.04 | 1.65 ± 0.04 | 1.61 ± 0.22 | 1.76 ± 0.04 |
| HRR_H_F | 12107.5 ± 130.2 | 9220.0 ± 48.9 | 7503.2 ± 1533.1 | 6469.7 ± 227.1 | 6155.5 ± 55.4 | 6195.5 ± 94.5 | 1.31 ± 0.02 | 1.61 ± 0.33 | 1.87 ± 0.07 | 1.97 ± 0.03 | 1.95 ± 0.04 |
| HRR_I_D | 11290.4 ± 91.9 | 7670.5 ± 106.5 | 5793.7 ± 31.3 | 5594.0 ± 105.2 | 4462.0 ± 79.2 | 4458.3 ± 31.9 | 1.47 ± 0.02 | 1.95 ± 0.02 | 2.02 ± 0.04 | 2.53 ± 0.05 | 2.53 ± 0.03 |
| HRR_J_P | 5995.2 ± 127.3 | 6037.5 ± 142.7 | 3666.1 ± 78.3 | 3439.4 ± 43.3 | 3277.4 ± 33.5 | 3309.2 ± 38.8 | 0.99 ± 0.03 | 1.64 ± 0.05 | 1.74 ± 0.04 | 1.83 ± 0.04 | 1.81 ± 0.04 |
| HRR_P_J | 6034.2 ± 265.1 | 5833.1 ± 64.3 | 3596.1 ± 22.3 | 3416.6 ± 35.4 | 3231.3 ± 11.0 | 3271.5 ± 58.7 | 1.03 ± 0.05 | 1.68 ± 0.07 | 1.77 ± 0.08 | 1.87 ± 0.08 | 1.84 ± 0.09 |
| HRR_P_P_SAMECENTER | 89.9 ± 6.9 | 88.2 ± 7.1 | 88.3 ± 6.2 | 88.8 ± 6.5 | 101.7 ± 8.3 | 105.4 ± 8.0 | 1.02 ± 0.11 | 1.02 ± 0.11 | 1.01 ± 0.11 | 0.88 ± 0.10 | 0.85 ± 0.09 |
| HRR_D_P_SAMECENTER | 154.2 ± 2.6 | 149.4 ± 3.3 | 150.4 ± 5.0 | 151.9 ± 3.8 | 139.0 ± 2.0 | 139.1 ± 4.5 | 1.03 ± 0.03 | 1.03 ± 0.04 | 1.02 ± 0.03 | 1.11 ± 0.02 | 1.11 ± 0.04 |
| HRR_P_D_SAMECENTER | 151.2 ± 3.7 | 150.8 ± 3.2 | 150.7 ± 0.9 | 147.4 ± 1.8 | 140.3 ± 5.8 | 138.7 ± 6.2 | 1.00 ± 0.03 | 1.00 ± 0.03 | 1.03 ± 0.03 | 1.08 ± 0.05 | 1.09 ± 0.06 |
| HRR_D_D_SAMECENTER | 238.3 ± 13.9 | 230.0 ± 17.6 | 236.2 ± 15.6 | 237.5 ± 18.4 | 226.7 ± 8.2 | 225.6 ± 5.9 | 1.04 ± 0.10 | 1.01 ± 0.09 | 1.00 ± 0.10 | 1.05 ± 0.07 | 1.06 ± 0.07 |
| HRR_F_P_SAMECENTER | 227.7 ± 11.3 | 219.4 ± 18.1 | 228.1 ± 14.0 | 228.1 ± 14.0 | 209.9 ± 7.7 | 209.2 ± 7.6 | 1.04 ± 0.10 | 1.00 ± 0.08 | 1.00 ± 0.08 | 1.08 ± 0.07 | 1.09 ± 0.07 |
| HRR_P_F_SAMECENTER | 227.3 ± 6.9 | 223.7 ± 3.8 | 230.0 ± 7.4 | 229.7 ± 6.3 | 217.9 ± 6.7 | 213.3 ± 6.4 | 1.02 ± 0.04 | 0.99 ± 0.04 | 0.99 ± 0.04 | 1.04 ± 0.05 | 1.07 ± 0.05 |
| HRR_D_F_SAMECENTER | 437.2 ± 16.5 | 425.3 ± 7.9 | 411.0 ± 8.8 | 414.7 ± 5.5 | 381.4 ± 2.3 | 381.9 ± 6.1 | 1.03 ± 0.04 | 1.06 ± 0.05 | 1.05 ± 0.04 | 1.15 ± 0.04 | 1.14 ± 0.05 |
| HRR_F_D_SAMECENTER | 442.5 ± 25.1 | 424.9 ± 15.8 | 417.6 ± 12.6 | 421.1 ± 23.0 | 388.7 ± 12.5 | 386.1 ± 11.8 | 1.04 ± 0.07 | 1.06 ± 0.07 | 1.05 ± 0.08 | 1.14 ± 0.07 | 1.15 ± 0.07 |
| HRR_G_P_SAMECENTER | 391.3 ± 31.7 | 389.8 ± 42.6 | 396.0 ± 41.0 | 397.4 ± 44.8 | 339.3 ± 5.6 | 338.2 ± 1.9 | 1.00 ± 0.14 | 0.99 ± 0.13 | 0.98 ± 0.14 | 1.15 ± 0.10 | 1.16 ± 0.09 |
| HRR_P_G_SAMECENTER | 359.0 ± 5.9 | 363.1 ± 9.1 | 363.9 ± 6.4 | 364.9 ± 5.3 | 333.2 ± 6.2 | 336.2 ± 6.5 | 0.99 ± 0.03 | 0.99 ± 0.02 | 0.98 ± 0.02 | 1.08 ± 0.03 | 1.07 ± 0.03 |
| HRR_D_G_SAMECENTER | 800.8 ± 2.3 | 808.1 ± 8.6 | 821.6 ± 3.8 | 801.6 ± 6.7 | 760.1 ± 1.4 | 754.1 ± 5.2 | 0.99 ± 0.01 | 0.97 ± 0.01 | 1.00 ± 0.01 | 1.05 ± 0.00 | 1.06 ± 0.01 |
| HRR_F_F_SAMECENTER | 869.2 ± 23.5 | 863.0 ± 13.8 | 866.9 ± 23.0 | 850.8 ± 19.2 | 834.2 ± 3.2 | 824.2 ± 11.6 | 1.01 ± 0.03 | 1.00 ± 0.04 | 1.02 ± 0.04 | 1.04 ± 0.03 | 1.05 ± 0.03 |
| HRR_G_D_SAMECENTER | 816.3 ± 15.3 | 799.5 ± 10.2 | 815.8 ± 11.9 | 807.9 ± 7.9 | 761.8 ± 9.3 | 761.1 ± 9.1 | 1.02 ± 0.02 | 1.00 ± 0.02 | 1.01 ± 0.02 | 1.07 ± 0.02 | 1.07 ± 0.02 |
| HRR_H_P_SAMECENTER | 638.3 ± 15.6 | 643.7 ± 27.2 | 652.7 ± 24.1 | 631.8 ± 21.4 | 577.1 ± 7.9 | 579.7 ± 10.4 | 0.99 ± 0.05 | 0.98 ± 0.04 | 1.01 ± 0.04 | 1.11 ± 0.03 | 1.10 ± 0.03 |
| HRR_P_H_SAMECENTER | 633.1 ± 9.3 | 624.9 ± 16.4 | 643.9 ± 10.3 | 623.0 ± 14.2 | 574.8 ± 7.3 | 575.9 ± 7.2 | 1.01 ± 0.03 | 0.98 ± 0.02 | 1.02 ± 0.03 | 1.10 ± 0.02 | 1.10 ± 0.02 |
| HRR_D_H_SAMECENTER | 1455.3 ± 34.0 | 1457.0 ± 19.7 | 1468.8 ± 14.2 | 1342.4 ± 30.5 | 1283.9 ± 4.7 | 1277.8 ± 6.6 | 1.00 ± 0.03 | 0.99 ± 0.03 | 1.08 ± 0.04 | 1.13 ± 0.03 | 1.14 ± 0.03 |
| HRR_F_G_SAMECENTER | 1579.7 ± 65.8 | 1605.7 ± 50.0 | 1621.6 ± 29.7 | 1471.1 ± 26.7 | 1655.2 ± 29.6 | 1659.6 ± 17.0 | 0.98 ± 0.05 | 0.97 ± 0.04 | 1.07 ± 0.05 | 0.95 ± 0.04 | 0.95 ± 0.04 |
| HRR_G_F_SAMECENTER | 1575.5 ± 21.0 | 1593.4 ± 15.2 | 1618.9 ± 13.8 | 1415.8 ± 14.2 | 1580.4 ± 12.5 | 1670.0 ± 109.5 | 0.99 ± 0.02 | 0.97 ± 0.02 | 1.11 ± 0.02 | 1.00 ± 0.02 | 0.94 ± 0.06 |
| HRR_H_D_SAMECENTER | 1460.9 ± 32.6 | 1465.9 ± 22.0 | 1470.6 ± 12.8 | 1323.5 ± 15.8 | 1256.4 ± 10.6 | 1259.1 ± 8.3 | 1.00 ± 0.03 | 0.99 ± 0.02 | 1.10 ± 0.03 | 1.16 ± 0.03 | 1.16 ± 0.03 |
| HRR_I_P_SAMECENTER | 1209.5 ± 31.0 | 1224.9 ± 14.3 | 1253.1 ± 16.2 | 1118.6 ± 11.9 | 958.8 ± 10.8 | 968.1 ± 12.1 | 0.99 ± 0.03 | 0.97 ± 0.03 | 1.08 ± 0.03 | 1.26 ± 0.04 | 1.25 ± 0.04 |
| HRR_P_I_SAMECENTER | 1237.4 ± 17.3 | 1302.9 ± 124.0 | 1258.0 ± 29.7 | 1130.8 ± 9.1 | 963.5 ± 10.6 | 962.5 ± 8.0 | 0.95 ± 0.09 | 0.98 ± 0.03 | 1.09 ± 0.02 | 1.28 ± 0.02 | 1.29 ± 0.02 |
| HRR_D_I_SAMECENTER | 2289.9 ± 28.6 | 2313.1 ± 24.8 | 2045.1 ± 28.5 | 1827.1 ± 20.9 | 1869.7 ± 24.3 | 1861.9 ± 28.7 | 0.99 ± 0.02 | 1.12 ± 0.02 | 1.25 ± 0.02 | 1.22 ± 0.02 | 1.23 ± 0.02 |
| HRR_F_H_SAMECENTER | 3197.4 ± 33.6 | 3225.0 ± 119.2 | 2726.1 ± 89.0 | 2460.3 ± 36.2 | 2142.1 ± 190.2 | 2139.3 ± 176.1 | 0.99 ± 0.04 | 1.17 ± 0.04 | 1.30 ± 0.02 | 1.49 ± 0.13 | 1.49 ± 0.12 |
| HRR_G_G_SAMECENTER | 3325.7 ± 40.1 | 3102.6 ± 34.3 | 2715.0 ± 5.9 | 2530.8 ± 11.3 | 2193.4 ± 125.1 | 2512.8 ± 432.6 | 1.07 ± 0.02 | 1.22 ± 0.01 | 1.31 ± 0.02 | 1.52 ± 0.09 | 1.32 ± 0.23 |
| HRR_H_F_SAMECENTER | 3125.8 ± 54.3 | 3155.4 ± 324.2 | 2719.0 ± 14.2 | 2440.5 ± 26.0 | 2115.4 ± 118.3 | 2121.3 ± 114.1 | 0.99 ± 0.10 | 1.15 ± 0.02 | 1.28 ± 0.03 | 1.48 ± 0.09 | 1.47 ± 0.08 |
| HRR_I_D_SAMECENTER | 2258.2 ± 42.4 | 2267.8 ± 35.4 | 2016.9 ± 21.7 | 1817.0 ± 29.7 | 1876.2 ± 18.7 | 1864.8 ± 6.6 | 1.00 ± 0.02 | 1.12 ± 0.02 | 1.24 ± 0.03 | 1.20 ± 0.03 | 1.21 ± 0.02 |
| HRR_J_P_SAMECENTER | 1880.1 ± 18.9 | 1931.8 ± 29.5 | 1671.1 ± 10.6 | 1525.8 ± 8.7 | 1492.3 ± 11.3 | 1500.4 ± 27.7 | 0.97 ± 0.02 | 1.13 ± 0.01 | 1.23 ± 0.01 | 1.26 ± 0.02 | 1.25 ± 0.03 |
| HRR_P_J_SAMECENTER | 1914.5 ± 53.7 | 1909.1 ± 63.4 | 1683.0 ± 33.5 | 1525.1 ± 9.8 | 1504.5 ± 29.1 | 1499.6 ± 16.1 | 1.00 ± 0.04 | 1.14 ± 0.04 | 1.26 ± 0.04 | 1.27 ± 0.04 | 1.28 ± 0.04 |
| VRR_S_S | 10.0 ± 0.5 | 9.8 ± 0.3 | 9.8 ± 0.5 | 9.4 ± 0.1 | 9.6 ± 0.2 | 9.5 ± 0.3 | 1.02 ± 0.06 | 1.02 ± 0.07 | 1.06 ± 0.05 | 1.04 ± 0.06 | 1.05 ± 0.06 |
| VRR_P_S | 58.4 ± 1.5 | 53.8 ± 0.7 | 55.2 ± 2.1 | 53.9 ± 0.6 | 57.4 ± 0.9 | 53.8 ± 0.7 | 1.08 ± 0.03 | 1.06 ± 0.05 | 1.08 ± 0.03 | 1.02 ± 0.03 | 1.09 ± 0.03 |
| VRR_S_P | 51.1 ± 5.0 | 47.8 ± 3.5 | 48.6 ± 3.5 | 48.4 ± 3.4 | 50.6 ± 4.1 | 48.3 ± 3.4 | 1.07 ± 0.13 | 1.05 ± 0.13 | 1.06 ± 0.13 | 1.01 ± 0.13 | 1.06 ± 0.13 |
| VRR_D_S | 78.8 ± 0.8 | 76.7 ± 0.7 | 77.3 ± 2.3 | 76.2 ± 0.9 | 83.4 ± 0.4 | 76.8 ± 0.8 | 1.03 ± 0.01 | 1.02 ± 0.03 | 1.03 ± 0.02 | 0.94 ± 0.01 | 1.03 ± 0.02 |
| VRR_P_P | 108.8 ± 7.5 | 89.2 ± 4.4 | 88.0 ± 2.5 | 87.2 ± 2.7 | 107.1 ± 0.9 | 88.9 ± 2.1 | 1.22 ± 0.10 | 1.24 ± 0.09 | 1.25 ± 0.09 | 1.02 ± 0.07 | 1.22 ± 0.09 |
| VRR_S_D | 75.8 ± 9.3 | 72.6 ± 7.1 | 72.1 ± 8.3 | 72.3 ± 6.0 | 80.0 ± 8.0 | 73.6 ± 6.1 | 1.04 ± 0.16 | 1.05 ± 0.18 | 1.05 ± 0.16 | 0.95 ± 0.15 | 1.03 ± 0.15 |
| VRR_D_P | 300.2 ± 6.0 | 211.8 ± 2.7 | 203.2 ± 4.0 | 204.1 ± 4.6 | 222.9 ± 10.5 | 208.2 ± 1.8 | 1.42 ± 0.03 | 1.48 ± 0.04 | 1.47 ± 0.04 | 1.35 ± 0.07 | 1.44 ± 0.03 |
| VRR_F_S | 167.2 ± 7.8 | 163.8 ± 6.6 | 143.7 ± 7.6 | 143.3 ± 7.6 | 145.0 ± 10.5 | 143.3 ± 8.0 | 1.02 ± 0.06 | 1.16 ± 0.08 | 1.17 ± 0.08 | 1.15 ± 0.10 | 1.17 ± 0.08 |
| VRR_P_D | 280.1 ± 5.7 | 216.4 ± 7.6 | 214.1 ± 5.5 | 211.9 ± 4.3 | 223.9 ± 7.4 | 216.9 ± 3.3 | 1.29 ± 0.05 | 1.31 ± 0.04 | 1.32 ± 0.04 | 1.25 ± 0.05 | 1.29 ± 0.03 |
| VRR_S_F | 160.2 ± 1.1 | 162.8 ± 2.6 | 144.7 ± 0.9 | 145.8 ± 3.9 | 141.2 ± 1.9 | 141.5 ± 2.9 | 0.98 ± 0.02 | 1.11 ± 0.01 | 1.10 ± 0.03 | 1.13 ± 0.02 | 1.13 ± 0.02 |
| VRR_D_D | 1227.5 ± 65.6 | 919.4 ± 85.7 | 693.6 ± 65.2 | 582.4 ± 13.1 | 575.9 ± 11.2 | 591.2 ± 32.0 | 1.34 ± 0.14 | 1.77 ± 0.19 | 2.11 ± 0.12 | 2.13 ± 0.12 | 2.08 ± 0.16 |
| VRR_F_P | 1023.4 ± 73.7 | 497.2 ± 4.2 | 419.8 ± 1.1 | 407.3 ± 0.7 | 407.5 ± 6.0 | 402.4 ± 4.4 | 2.06 ± 0.15 | 2.44 ± 0.18 | 2.51 ± 0.18 | 2.51 ± 0.18 | 2.54 ± 0.19 |
| VRR_G_S | 353.0 ± 5.2 | 367.7 ± 3.6 | 277.7 ± 1.5 | 280.4 ± 4.0 | 288.8 ± 3.6 | 281.1 ± 3.5 | 0.96 ± 0.02 | 1.27 ± 0.02 | 1.26 ± 0.03 | 1.22 ± 0.02 | 1.26 ± 0.02 |
| VRR_P_F | 874.6 ± 73.0 | 539.8 ± 6.7 | 501.9 ± 7.9 | 465.3 ± 12.3 | 454.6 ± 13.8 | 458.8 ± 15.2 | 1.62 ± 0.14 | 1.74 ± 0.15 | 1.88 ± 0.16 | 1.92 ± 0.17 | 1.91 ± 0.17 |
| VRR_S_G | 354.8 ± 1.5 | 364.9 ± 2.4 | 279.6 ± 1.1 | 279.7 ± 4.3 | 285.0 ± 3.2 | 283.5 ± 4.3 | 0.97 ± 0.01 | 1.27 ± 0.01 | 1.27 ± 0.02 | 1.24 ± 0.01 | 1.25 ± 0.02 |
| VRR_D_F | 3029.8 ± 69.1 | 1749.2 ± 35.5 | 1417.0 ± 78.2 | 1383.6 ± 34.1 | 1327.0 ± 39.9 | 1327.8 ± 38.6 | 1.73 ± 0.05 | 2.14 ± 0.13 | 2.19 ± 0.07 | 2.28 ± 0.09 | 2.28 ± 0.08 |
| VRR_F_D | 3326.8 ± 136.9 | 1816.6 ± 29.9 | 1256.3 ± 17.6 | 1126.0 ± 5.6 | 1098.4 ± 12.8 | 1110.2 ± 15.4 | 1.83 ± 0.08 | 2.65 ± 0.12 | 2.95 ± 0.12 | 3.03 ± 0.13 | 3.00 ± 0.13 |
| VRR_G_P | 2415.5 ± 62.3 | 1182.3 ± 48.9 | 842.8 ± 19.4 | 744.8 ± 8.2 | 744.8 ± 10.0 | 751.1 ± 6.6 | 2.04 ± 0.10 | 2.87 ± 0.10 | 3.24 ± 0.09 | 3.24 ± 0.09 | 3.22 ± 0.09 |
| VRR_H_S | 785.8 ± 33.2 | 772.6 ± 6.9 | 536.3 ± 5.0 | 539.1 ± 6.7 | 533.6 ± 3.2 | 536.7 ± 1.7 | 1.02 ± 0.04 | 1.47 ± 0.06 | 1.46 ± 0.06 | 1.47 ± 0.06 | 1.46 ± 0.06 |
| VRR_P_G | 1987.3 ± 42.9 | 1251.5 ± 23.4 | 1097.4 ± 32.4 | 980.5 ± 19.5 | 968.7 ± 12.9 | 973.9 ± 11.0 | 1.59 ± 0.05 | 1.81 ± 0.07 | 2.03 ± 0.06 | 2.05 ± 0.05 | 2.04 ± 0.05 |
| VRR_S_H | 769.6 ± 6.7 | 759.9 ± 2.0 | 535.6 ± 1.0 | 534.8 ± 2.1 | 528.7 ± 4.2 | 533.1 ± 1.9 | 1.01 ± 0.01 | 1.44 ± 0.01 | 1.44 ± 0.01 | 1.46 ± 0.02 | 1.44 ± 0.01 |
| VRR_D_G | 6491.8 ± 764.6 | 3290.9 ± 25.1 | 2955.3 ± 48.2 | 3939.2 ± 1784.1 | 2880.5 ± 15.1 | 2891.4 ± 13.8 | 1.97 ± 0.23 | 2.20 ± 0.26 | 1.65 ± 0.77 | 2.25 ± 0.27 | 2.25 ± 0.26 |
| VRR_F_F | 8177.6 ± 91.6 | 4671.0 ± 93.8 | 2625.2 ± 42.1 | 2671.4 ± 34.0 | 2686.4 ± 39.2 | 2701.7 ± 40.1 | 1.75 ± 0.04 | 3.12 ± 0.06 | 3.06 ± 0.05 | 3.04 ± 0.06 | 3.03 ± 0.06 |
| VRR_G_D | 8043.8 ± 693.5 | 3319.3 ± 65.0 | 2231.3 ± 56.5 | 2112.4 ± 22.6 | 2077.2 ± 18.8 | 2090.3 ± 20.6 | 2.42 ± 0.21 | 3.60 ± 0.32 | 3.81 ± 0.33 | 3.87 ± 0.34 | 3.85 ± 0.33 |
| VRR_H_P | 5092.8 ± 75.3 | 2121.8 ± 10.8 | 1426.3 ± 4.1 | 1226.6 ± 24.0 | 1202.1 ± 12.1 | 1201.0 ± 13.1 | 2.40 ± 0.04 | 3.57 ± 0.05 | 4.15 ± 0.10 | 4.24 ± 0.08 | 4.24 ± 0.08 |
| VRR_I_S | 1503.6 ± 46.6 | 1491.8 ± 26.3 | 922.5 ± 10.0 | 850.9 ± 7.5 | 855.1 ± 8.4 | 855.0 ± 8.5 | 1.01 ± 0.04 | 1.63 ± 0.05 | 1.77 ± 0.06 | 1.76 ± 0.06 | 1.76 ± 0.06 |
| VRR_P_H | 3727.0 ± 79.1 | 2078.1 ± 9.6 | 1825.3 ± 29.5 | 1623.0 ± 54.4 | 1625.6 ± 79.6 | 1614.0 ± 81.2 | 1.79 ± 0.04 | 2.04 ± 0.05 | 2.30 ± 0.09 | 2.29 ± 0.12 | 2.31 ± 0.13 |
| VRR_S_I | 1585.1 ± 24.0 | 1491.9 ± 14.9 | 922.4 ± 4.2 | 856.1 ± 2.5 | 856.9 ± 4.7 | 863.9 ± 9.1 | 1.06 ± 0.02 | 1.72 ± 0.03 | 1.85 ± 0.03 | 1.85 ± 0.03 | 1.83 ± 0.03 |
| VRR_D_H | 13838.3 ± 387.4 | 5042.7 ± 12.4 | 5901.8 ± 1450.6 | 5074.4 ± 73.3 | 5261.3 ± 413.0 | 5069.8 ± 71.3 | 2.74 ± 0.08 | 2.34 ± 0.58 | 2.73 ± 0.09 | 2.63 ± 0.22 | 2.73 ± 0.09 |
| VRR_F_G | 20877.4 ± 1784.9 | 11375.0 ± 1933.0 | 4979.6 ± 50.0 | 4873.1 ± 79.7 | 4935.8 ± 67.5 | 4919.0 ± 91.6 | 1.84 ± 0.35 | 4.19 ± 0.36 | 4.28 ± 0.37 | 4.23 ± 0.37 | 4.24 ± 0.37 |
| VRR_G_F | 26121.5 ± 2340.5 | 10576.5 ± 31.0 | 4259.9 ± 91.9 | 4163.7 ± 49.6 | 4208.8 ± 151.6 | 4156.1 ± 71.5 | 2.47 ± 0.22 | 6.13 ± 0.57 | 6.27 ± 0.57 | 6.21 ± 0.60 | 6.29 ± 0.57 |
| VRR_H_D | 20041.7 ± 55.1 | 5165.5 ± 103.9 | 3399.0 ± 31.3 | 3220.0 ± 26.5 | 4282.2 ± 1869.7 | 3198.6 ± 15.3 | 3.88 ± 0.08 | 5.90 ± 0.06 | 6.22 ± 0.05 | 4.68 ± 2.04 | 6.27 ± 0.03 |
| VRR_I_P | 12147.3 ± 39.9 | 3575.7 ± 77.2 | 2286.7 ± 44.4 | 2033.9 ± 13.1 | 1985.2 ± 0.8 | 2000.7 ± 11.0 | 3.40 ± 0.07 | 5.31 ± 0.10 | 5.97 ± 0.04 | 6.12 ± 0.02 | 6.07 ± 0.04 |
| VRR_J_S | 2768.8 ± 63.6 | 2723.6 ± 26.8 | 1544.1 ± 27.6 | 1342.4 ± 1.3 | 1342.7 ± 6.4 | 1347.2 ± 5.5 | 1.02 ± 0.03 | 1.79 ± 0.05 | 2.06 ± 0.05 | 2.06 ± 0.05 | 2.06 ± 0.05 |
| VRR_P_I | 6811.3 ± 76.3 | 3785.6 ± 43.7 | 2847.7 ± 11.9 | 2564.6 ± 32.6 | 2550.8 ± 46.5 | 2547.6 ± 44.9 | 1.80 ± 0.03 | 2.39 ± 0.03 | 2.66 ± 0.05 | 2.67 ± 0.06 | 2.67 ± 0.06 |
| VRR_S_J | 2878.9 ± 26.2 | 2841.7 ± 39.5 | 1562.7 ± 12.7 | 1346.2 ± 3.3 | 1347.9 ± 2.9 | 1344.6 ± 5.7 | 1.01 ± 0.02 | 1.84 ± 0.02 | 2.14 ± 0.02 | 2.14 ± 0.02 | 2.14 ± 0.02 |
| VRR_D_I | 24774.6 ± 77.7 | 8574.3 ± 228.1 | 7435.6 ± 152.7 | 7679.6 ± 227.1 | 7931.5 ± 752.5 | 7546.3 ± 27.1 | 2.89 ± 0.08 | 3.33 ± 0.07 | 3.23 ± 0.10 | 3.12 ± 0.30 | 3.28 ± 0.02 |
| VRR_F_H | 38291.2 ± 182.3 | 17234.2 ± 1746.6 | 9662.2 ± 237.3 | 9643.3 ± 231.5 | 10218.0 ± 478.2 | 10515.5 ± 543.9 | 2.22 ± 0.23 | 3.96 ± 0.10 | 3.97 ± 0.10 | 3.75 ± 0.18 | 3.64 ± 0.19 |
| VRR_G_G | 45294.1 ± 130.6 | 25902.9 ± 381.9 | 7917.1 ± 209.9 | 7725.4 ± 239.8 | 7708.4 ± 259.5 | 7815.6 ± 474.5 | 1.75 ± 0.03 | 5.72 ± 0.15 | 5.86 ± 0.18 | 5.88 ± 0.20 | 5.80 ± 0.35 |
| VRR_H_F | 44068.5 ± 23.7 | 17058.5 ± 1459.7 | 6388.6 ± 94.8 | 6212.0 ± 38.9 | 6178.0 ± 29.1 | 6184.9 ± 9.5 | 2.58 ± 0.22 | 6.90 ± 0.10 | 7.09 ± 0.04 | 7.13 ± 0.03 | 7.13 ± 0.01 |
| VRR_I_D | 37751.4 ± 7.5 | 8430.2 ± 332.6 | 5051.2 ± 44.5 | 4845.2 ± 262.3 | 4568.0 ± 53.5 | 4613.6 ± 65.5 | 4.48 ± 0.18 | 7.47 ± 0.07 | 7.79 ± 0.42 | 8.26 ± 0.10 | 8.18 ± 0.12 |
| VRR_J_P | 20631.6 ± 39.1 | 5738.3 ± 67.3 | 3481.1 ± 29.3 | 3019.9 ± 32.2 | 2942.5 ± 9.0 | 2941.8 ± 12.7 | 3.60 ± 0.04 | 5.93 ± 0.05 | 6.83 ± 0.07 | 7.01 ± 0.03 | 7.01 ± 0.03 |
| VRR_K_S | 4525.3 ± 31.3 | 4430.5 ± 35.5 | 2210.2 ± 19.7 | 1987.7 ± 9.9 | 1974.3 ± 16.4 | 1970.4 ± 9.2 | 1.02 ± 0.01 | 2.05 ± 0.02 | 2.28 ± 0.02 | 2.29 ± 0.02 | 2.30 ± 0.02 |
| VRR_P_J | 13572.1 ± 47.2 | 5863.8 ± 45.2 | 4669.0 ± 640.2 | 3661.3 ± 54.1 | 3680.7 ± 42.4 | 3695.1 ± 24.1 | 2.31 ± 0.02 | 2.91 ± 0.40 | 3.71 ± 0.06 | 3.69 ± 0.04 | 3.67 ± 0.03 |
| VRR_S_K | 4459.7 ± 41.2 | 4365.5 ± 36.9 | 2190.1 ± 24.6 | 1959.5 ± 20.0 | 1982.8 ± 23.4 | 1975.4 ± 12.2 | 1.02 ± 0.01 | 2.04 ± 0.03 | 2.28 ± 0.03 | 2.25 ± 0.03 | 2.26 ± 0.03 |
| VRR_S_S_SAMECENTER | 9.4 ± 0.3 | 9.5 ± 0.5 | 9.2 ± 0.4 | 9.1 ± 0.1 | 9.2 ± 0.2 | 9.5 ± 0.4 | 1.00 ± 0.06 | 1.02 ± 0.05 | 1.04 ± 0.03 | 1.02 ± 0.04 | 0.99 ± 0.05 |
| VRR_P_S_SAMECENTER | 47.1 ± 0.4 | 46.9 ± 0.5 | 44.6 ± 4.9 | 44.4 ± 5.4 | 45.1 ± 3.9 | 47.1 ± 0.2 | 1.00 ± 0.01 | 1.06 ± 0.12 | 1.06 ± 0.13 | 1.04 ± 0.09 | 1.00 ± 0.01 |
| VRR_S_P_SAMECENTER | 47.6 ± 0.7 | 47.9 ± 0.5 | 48.4 ± 1.4 | 47.9 ± 1.6 | 47.5 ± 0.3 | 47.5 ± 0.6 | 0.99 ± 0.02 | 0.98 ± 0.03 | 0.99 ± 0.04 | 1.00 ± 0.02 | 1.00 ± 0.02 |
| VRR_D_S_SAMECENTER | 76.5 ± 1.0 | 75.8 ± 1.0 | 76.7 ± 3.6 | 75.9 ± 0.8 | 77.6 ± 0.5 | 75.4 ± 0.5 | 1.01 ± 0.02 | 1.00 ± 0.05 | 1.01 ± 0.02 | 0.99 ± 0.01 | 1.01 ± 0.02 |
| VRR_P_P_SAMECENTER | 85.3 ± 5.7 | 78.5 ± 5.8 | 82.0 ± 4.2 | 81.6 ± 5.9 | 96.3 ± 7.9 | 80.5 ± 5.9 | 1.09 ± 0.11 | 1.04 ± 0.09 | 1.05 ± 0.10 | 0.89 ± 0.09 | 1.06 ± 0.10 |
| VRR_S_D_SAMECENTER | 71.7 ± 7.5 | 71.5 ± 6.8 | 70.9 ± 7.1 | 71.3 ± 7.5 | 72.9 ± 7.4 | 71.2 ± 7.6 | 1.00 ± 0.14 | 1.01 ± 0.15 | 1.01 ± 0.15 | 0.98 ± 0.14 | 1.01 ± 0.15 |
| VRR_D_P_SAMECENTER | 132.6 ± 11.8 | 145.1 ± 18.1 | 146.2 ± 15.0 | 149.9 ± 21.1 | 155.1 ± 12.1 | 144.9 ± 19.3 | 0.91 ± 0.14 | 0.91 ± 0.12 | 0.88 ± 0.15 | 0.85 ± 0.10 | 0.92 ± 0.15 |
| VRR_F_S_SAMECENTER | 109.8 ± 4.0 | 109.2 ± 5.2 | 110.9 ± 3.4 | 111.0 ± 3.4 | 119.5 ± 2.6 | 110.8 ± 2.3 | 1.01 ± 0.06 | 0.99 ± 0.05 | 0.99 ± 0.05 | 0.92 ± 0.04 | 0.99 ± 0.04 |
| VRR_P_D_SAMECENTER | 147.6 ± 16.0 | 138.3 ± 10.2 | 140.2 ± 9.6 | 143.7 ± 8.7 | 166.0 ± 24.3 | 141.3 ± 13.3 | 1.07 ± 0.14 | 1.05 ± 0.13 | 1.03 ± 0.13 | 0.89 ± 0.16 | 1.04 ± 0.15 |
| VRR_S_F_SAMECENTER | 111.7 ± 5.4 | 113.2 ± 8.6 | 115.9 ± 6.3 | 114.1 ± 7.6 | 125.5 ± 1.8 | 112.5 ± 6.9 | 0.99 ± 0.09 | 0.96 ± 0.07 | 0.98 ± 0.08 | 0.89 ± 0.05 | 0.99 ± 0.08 |
| VRR_D_D_SAMECENTER | 274.5 ± 25.7 | 274.3 ± 18.8 | 278.8 ± 21.4 | 273.5 ± 21.2 | 303.8 ± 30.5 | 276.0 ± 18.5 | 1.00 ± 0.12 | 0.98 ± 0.12 | 1.00 ± 0.12 | 0.90 ± 0.12 | 0.99 ± 0.11 |
| VRR_F_P_SAMECENTER | 248.6 ± 3.0 | 252.1 ± 3.9 | 246.5 ± 9.6 | 247.5 ± 10.1 | 285.1 ± 16.9 | 241.9 ± 3.4 | 0.99 ± 0.02 | 1.01 ± 0.04 | 1.00 ± 0.04 | 0.87 ± 0.05 | 1.03 ± 0.02 |
| VRR_G_S_SAMECENTER | 148.4 ± 16.0 | 135.1 ± 2.0 | 136.7 ± 4.2 | 134.4 ± 2.4 | 176.9 ± 4.0 | 129.2 ± 0.4 | 1.10 ± 0.12 | 1.09 ± 0.12 | 1.10 ± 0.12 | 0.84 ± 0.09 | 1.15 ± 0.12 |
| VRR_P_F_SAMECENTER | 217.8 ± 4.9 | 219.4 ± 14.3 | 217.4 ± 6.3 | 215.4 ± 4.5 | 245.3 ± 2.9 | 214.4 ± 4.2 | 0.99 ± 0.07 | 1.00 ± 0.04 | 1.01 ± 0.03 | 0.89 ± 0.02 | 1.02 ± 0.03 |
| VRR_S_G_SAMECENTER | 150.9 ± 13.2 | 145.3 ± 11.2 | 141.9 ± 9.8 | 142.2 ± 9.1 | 177.2 ± 4.5 | 132.3 ± 6.8 | 1.04 ± 0.12 | 1.06 ± 0.12 | 1.06 ± 0.12 | 0.85 ± 0.08 | 1.14 ± 0.12 |
| VRR_D_F_SAMECENTER | 505.8 ± 11.5 | 502.5 ± 3.6 | 503.0 ± 1.5 | 520.4 ± 11.5 | 521.4 ± 20.2 | 523.3 ± 20.4 | 1.01 ± 0.02 | 1.01 ± 0.02 | 0.97 ± 0.03 | 0.97 ± 0.04 | 0.97 ± 0.04 |
| VRR_F_D_SAMECENTER | 535.6 ± 40.1 | 541.6 ± 46.4 | 533.9 ± 34.1 | 573.9 ± 54.7 | 565.2 ± 56.3 | 570.7 ± 47.9 | 0.99 ± 0.11 | 1.00 ± 0.10 | 0.93 ± 0.11 | 0.95 ± 0.12 | 0.94 ± 0.11 |
| VRR_G_P_SAMECENTER | 380.1 ± 28.6 | 379.7 ± 34.2 | 373.7 ± 33.2 | 409.9 ± 25.0 | 399.6 ± 20.6 | 401.0 ± 17.5 | 1.00 ± 0.12 | 1.02 ± 0.12 | 0.93 ± 0.09 | 0.95 ± 0.09 | 0.95 ± 0.08 |
| VRR_H_S_SAMECENTER | 229.7 ± 3.9 | 225.4 ± 4.6 | 234.4 ± 5.3 | 233.0 ± 6.5 | 268.1 ± 3.7 | 219.2 ± 12.6 | 1.02 ± 0.03 | 0.98 ± 0.03 | 0.99 ± 0.03 | 0.86 ± 0.02 | 1.05 ± 0.06 |
| VRR_P_G_SAMECENTER | 406.6 ± 29.3 | 387.1 ± 14.6 | 392.6 ± 16.8 | 439.9 ± 3.7 | 426.5 ± 7.3 | 427.3 ± 2.9 | 1.05 ± 0.09 | 1.04 ± 0.09 | 0.92 ± 0.07 | 0.95 ± 0.07 | 0.95 ± 0.07 |
| VRR_S_H_SAMECENTER | 241.7 ± 21.0 | 228.2 ± 17.7 | 236.9 ± 18.8 | 234.0 ± 20.3 | 267.0 ± 14.4 | 222.9 ± 7.9 | 1.06 ± 0.12 | 1.02 ± 0.12 | 1.03 ± 0.13 | 0.91 ± 0.09 | 1.08 ± 0.10 |
| VRR_D_G_SAMECENTER | 989.7 ± 17.8 | 1025.0 ± 30.8 | 1025.1 ± 25.6 | 958.3 ± 19.0 | 963.7 ± 6.4 | 955.0 ± 32.2 | 0.97 ± 0.03 | 0.97 ± 0.03 | 1.03 ± 0.03 | 1.03 ± 0.02 | 1.04 ± 0.04 |
| VRR_F_F_SAMECENTER | 1105.7 ± 27.0 | 1132.2 ± 29.7 | 1108.1 ± 22.7 | 1083.8 ± 20.5 | 1069.7 ± 13.7 | 1073.3 ± 8.4 | 0.98 ± 0.04 | 1.00 ± 0.03 | 1.02 ± 0.03 | 1.03 ± 0.03 | 1.03 ± 0.03 |
| VRR_G_D_SAMECENTER | 970.8 ± 27.9 | 1006.9 ± 45.6 | 995.1 ± 33.6 | 977.0 ± 39.0 | 947.3 ± 34.2 | 954.1 ± 40.7 | 0.96 ± 0.05 | 0.98 ± 0.04 | 0.99 ± 0.05 | 1.02 ± 0.05 | 1.02 ± 0.05 |
| VRR_H_P_SAMECENTER | 698.2 ± 8.9 | 715.4 ± 7.0 | 719.4 ± 9.8 | 659.1 ± 24.9 | 650.0 ± 10.8 | 651.8 ± 11.8 | 0.98 ± 0.02 | 0.97 ± 0.02 | 1.06 ± 0.04 | 1.07 ± 0.02 | 1.07 ± 0.02 |
| VRR_I_S_SAMECENTER | 379.5 ± 10.6 | 390.4 ± 2.9 | 378.9 ± 2.6 | 374.9 ± 5.8 | 369.8 ± 1.8 | 373.1 ± 7.5 | 0.97 ± 0.03 | 1.00 ± 0.03 | 1.01 ± 0.03 | 1.03 ± 0.03 | 1.02 ± 0.04 |
| VRR_P_H_SAMECENTER | 719.0 ± 14.4 | 719.9 ± 27.0 | 768.8 ± 16.3 | 678.4 ± 27.3 | 663.4 ± 20.3 | 665.4 ± 17.1 | 1.00 ± 0.04 | 0.94 ± 0.03 | 1.06 ± 0.05 | 1.08 ± 0.04 | 1.08 ± 0.04 |
| VRR_S_I_SAMECENTER | 391.6 ± 26.6 | 402.3 ± 20.0 | 393.8 ± 16.1 | 386.3 ± 27.8 | 382.7 ± 20.2 | 388.6 ± 20.1 | 0.97 ± 0.08 | 0.99 ± 0.08 | 1.01 ± 0.10 | 1.02 ± 0.09 | 1.01 ± 0.09 |
| VRR_D_H_SAMECENTER | 1682.2 ± 88.1 | 1700.8 ± 104.2 | 1707.8 ± 95.4 | 1663.0 ± 44.8 | 1676.3 ± 46.2 | 1672.3 ± 39.7 | 0.99 ± 0.08 | 0.99 ± 0.08 | 1.01 ± 0.06 | 1.00 ± 0.06 | 1.01 ± 0.06 |
| VRR_F_G_SAMECENTER | 1988.5 ± 50.1 | 2000.9 ± 20.3 | 2015.3 ± 85.8 | 1962.7 ± 22.5 | 1961.7 ± 34.9 | 1966.4 ± 26.3 | 0.99 ± 0.03 | 0.99 ± 0.05 | 1.01 ± 0.03 | 1.01 ± 0.03 | 1.01 ± 0.03 |
| VRR_G_F_SAMECENTER | 1974.1 ± 3.0 | 1958.2 ± 26.0 | 1995.6 ± 8.9 | 1890.6 ± 55.5 | 1905.0 ± 65.1 | 1900.3 ± 56.9 | 1.01 ± 0.01 | 0.99 ± 0.00 | 1.04 ± 0.03 | 1.04 ± 0.04 | 1.04 ± 0.03 |
| VRR_H_D_SAMECENTER | 1726.1 ± 41.6 | 1729.7 ± 49.3 | 1717.3 ± 42.0 | 1765.9 ± 8.8 | 1739.4 ± 8.8 | 1736.3 ± 29.4 | 1.00 ± 0.04 | 1.01 ± 0.03 | 0.98 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.03 |
| VRR_I_P_SAMECENTER | 1180.6 ± 11.5 | 1172.1 ± 9.9 | 1170.9 ± 16.9 | 1177.7 ± 15.1 | 1159.3 ± 22.3 | 1166.1 ± 25.5 | 1.01 ± 0.01 | 1.01 ± 0.02 | 1.00 ± 0.02 | 1.02 ± 0.02 | 1.01 ± 0.02 |
| VRR_J_S_SAMECENTER | 832.5 ± 16.8 | 839.8 ± 12.3 | 828.1 ± 14.1 | 705.2 ± 30.5 | 688.9 ± 18.6 | 685.6 ± 19.8 | 0.99 ± 0.02 | 1.01 ± 0.03 | 1.18 ± 0.06 | 1.21 ± 0.04 | 1.21 ± 0.04 |
| VRR_P_I_SAMECENTER | 1229.8 ± 58.5 | 1262.9 ± 50.6 | 1248.0 ± 84.9 | 1187.5 ± 63.3 | 1167.6 ± 64.4 | 1164.2 ± 73.0 | 0.97 ± 0.06 | 0.99 ± 0.08 | 1.04 ± 0.07 | 1.05 ± 0.08 | 1.06 ± 0.08 |
| VRR_S_J_SAMECENTER | 821.7 ± 15.3 | 819.6 ± 32.8 | 809.5 ± 28.3 | 707.5 ± 58.0 | 662.6 ± 15.4 | 664.4 ± 11.1 | 1.00 ± 0.04 | 1.02 ± 0.04 | 1.16 ± 0.10 | 1.24 ± 0.04 | 1.24 ± 0.03 |
| VRR_D_I_SAMECENTER | 2734.4 ± 16.6 | 2720.5 ± 18.8 | 2753.0 ± 10.5 | 2644.4 ± 21.8 | 2653.3 ± 31.2 | 2654.0 ± 26.7 | 1.01 ± 0.01 | 0.99 ± 0.01 | 1.03 ± 0.01 | 1.03 ± 0.01 | 1.03 ± 0.01 |
| VRR_F_H_SAMECENTER | 3213.4 ± 100.2 | 3131.6 ± 92.1 | 3182.7 ± 81.0 | 3405.6 ± 82.5 | 3384.7 ± 43.1 | 3337.9 ± 9.8 | 1.03 ± 0.04 | 1.01 ± 0.04 | 0.94 ± 0.04 | 0.95 ± 0.03 | 0.96 ± 0.03 |
| VRR_G_G_SAMECENTER | 3333.6 ± 38.1 | 3333.0 ± 49.5 | 3439.3 ± 140.7 | 3279.7 ± 14.0 | 3287.5 ± 19.7 | 3276.7 ± 15.4 | 1.00 ± 0.02 | 0.97 ± 0.04 | 1.02 ± 0.01 | 1.01 ± 0.01 | 1.02 ± 0.01 |
| VRR_H_F_SAMECENTER | 3200.6 ± 79.6 | 3169.4 ± 67.5 | 3327.1 ± 205.9 | 3150.3 ± 54.7 | 3141.2 ± 64.7 | 3135.3 ± 60.4 | 1.01 ± 0.03 | 0.96 ± 0.06 | 1.02 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.03 |
| VRR_I_D_SAMECENTER | 2694.6 ± 59.7 | 2721.0 ± 71.1 | 2726.0 ± 43.8 | 2623.9 ± 35.3 | 2619.8 ± 41.2 | 2606.0 ± 54.0 | 0.99 ± 0.03 | 0.99 ± 0.03 | 1.03 ± 0.03 | 1.03 ± 0.03 | 1.03 ± 0.03 |
| VRR_J_P_SAMECENTER | 2084.1 ± 7.6 | 2117.6 ± 15.9 | 2126.5 ± 3.3 | 2013.3 ± 56.5 | 2011.3 ± 50.9 | 2017.8 ± 48.5 | 0.98 ± 0.01 | 0.98 ± 0.00 | 1.04 ± 0.03 | 1.04 ± 0.03 | 1.03 ± 0.03 |
| VRR_K_S_SAMECENTER | 1417.0 ± 27.3 | 1472.0 ± 28.5 | 1123.1 ± 28.9 | 991.9 ± 23.7 | 977.7 ± 10.2 | 976.0 ± 8.6 | 0.96 ± 0.03 | 1.26 ± 0.04 | 1.43 ± 0.04 | 1.45 ± 0.03 | 1.45 ± 0.03 |
| VRR_P_J_SAMECENTER | 2093.1 ± 77.8 | 2134.2 ± 66.8 | 2175.2 ± 67.9 | 1970.6 ± 39.3 | 1969.5 ± 64.8 | 1971.8 ± 50.7 | 0.98 ± 0.05 | 0.96 ± 0.05 | 1.06 ± 0.04 | 1.06 ± 0.05 | 1.06 ± 0.05 |
| VRR_S_K_SAMECENTER | 1387.4 ± 46.8 | 1410.4 ± 27.3 | 1097.5 ± 25.1 | 1080.7 ± 184.2 | 968.1 ± 10.6 | 967.3 ± 6.2 | 0.98 ± 0.04 | 1.26 ± 0.05 | 1.28 ± 0.22 | 1.43 ± 0.05 | 1.43 ± 0.05 |

### Per kernel: float, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 825.2 ± 154.9 | 735.3 ± 177.4 | 753.1 ± 142.6 | 674.3 ± 1.9 | 812.7 ± 7.3 | 764.1 ± 44.0 | 1.12 ± 0.34 | 1.10 ± 0.29 | 1.22 ± 0.23 | 1.02 ± 0.19 | 1.08 ± 0.21 |
| HRR_D_P | 1252.0 ± 115.7 | 1257.6 ± 140.8 | 1274.2 ± 98.3 | 1232.2 ± 14.7 | 1421.6 ± 57.7 | 1331.7 ± 38.1 | 1.00 ± 0.14 | 0.98 ± 0.12 | 1.02 ± 0.09 | 0.88 ± 0.09 | 0.94 ± 0.09 |
| HRR_P_D | 1364.6 ± 93.2 | 1345.3 ± 142.5 | 1357.3 ± 153.0 | 1258.7 ± 65.7 | 1466.3 ± 44.7 | 1341.2 ± 42.6 | 1.01 ± 0.13 | 1.01 ± 0.13 | 1.08 ± 0.09 | 0.93 ± 0.07 | 1.02 ± 0.08 |
| HRR_D_D | 3810.0 ± 177.9 | 3308.7 ± 342.7 | 2781.4 ± 208.1 | 2536.0 ± 181.9 | 2423.7 ± 79.5 | 2455.0 ± 118.5 | 1.15 ± 0.13 | 1.37 ± 0.12 | 1.50 ± 0.13 | 1.57 ± 0.09 | 1.55 ± 0.10 |
| HRR_F_P | 2537.2 ± 90.6 | 2459.6 ± 196.1 | 2324.6 ± 130.0 | 2235.3 ± 237.5 | 2110.2 ± 11.1 | 2313.2 ± 247.0 | 1.03 ± 0.09 | 1.09 ± 0.07 | 1.14 ± 0.13 | 1.20 ± 0.04 | 1.10 ± 0.12 |
| HRR_P_F | 2766.2 ± 321.6 | 2690.1 ± 187.0 | 2245.4 ± 240.7 | 2244.0 ± 185.7 | 2222.5 ± 83.3 | 2216.5 ± 18.6 | 1.03 ± 0.14 | 1.23 ± 0.19 | 1.23 ± 0.18 | 1.24 ± 0.15 | 1.25 ± 0.15 |
| HRR_D_F | 6893.8 ± 486.4 | 7094.7 ± 385.9 | 5881.6 ± 614.2 | 5080.1 ± 392.8 | 4196.4 ± 244.7 | 4042.9 ± 97.5 | 0.97 ± 0.09 | 1.17 ± 0.15 | 1.36 ± 0.14 | 1.64 ± 0.15 | 1.71 ± 0.13 |
| HRR_F_D | 6864.5 ± 243.0 | 6619.3 ± 112.4 | 5569.0 ± 77.9 | 4902.1 ± 160.5 | 4116.0 ± 90.6 | 4050.7 ± 56.7 | 1.04 ± 0.04 | 1.23 ± 0.05 | 1.40 ± 0.07 | 1.67 ± 0.07 | 1.69 ± 0.06 |
| HRR_G_P | 5837.9 ± 277.1 | 5991.2 ± 143.6 | 4528.2 ± 102.4 | 3987.3 ± 74.3 | 3732.8 ± 111.9 | 3658.6 ± 128.2 | 0.97 ± 0.05 | 1.29 ± 0.07 | 1.46 ± 0.07 | 1.56 ± 0.09 | 1.60 ± 0.09 |
| HRR_P_G | 5765.1 ± 183.9 | 5830.1 ± 109.5 | 4305.2 ± 96.7 | 3898.7 ± 173.7 | 3659.3 ± 181.2 | 3530.8 ± 134.1 | 0.99 ± 0.04 | 1.34 ± 0.05 | 1.48 ± 0.08 | 1.58 ± 0.09 | 1.63 ± 0.08 |
| HRR_D_G | 14043.7 ± 363.5 | 13725.5 ± 697.0 | 11407.4 ± 109.4 | 9389.2 ± 539.3 | 6935.4 ± 169.8 | 6850.7 ± 193.3 | 1.02 ± 0.06 | 1.23 ± 0.03 | 1.50 ± 0.09 | 2.02 ± 0.07 | 2.05 ± 0.08 |
| HRR_F_F | 16059.8 ± 449.6 | 16897.2 ± 706.2 | 13560.9 ± 634.8 | 10991.1 ± 621.8 | 9613.9 ± 180.3 | 9436.7 ± 237.9 | 0.95 ± 0.05 | 1.18 ± 0.06 | 1.46 ± 0.09 | 1.67 ± 0.06 | 1.70 ± 0.06 |
| HRR_G_D | 13483.6 ± 561.0 | 14011.2 ± 497.0 | 10626.5 ± 285.8 | 9438.7 ± 211.6 | 6961.1 ± 100.7 | 6881.7 ± 175.6 | 0.96 ± 0.05 | 1.27 ± 0.06 | 1.43 ± 0.07 | 1.94 ± 0.09 | 1.96 ± 0.10 |
| HRR_H_P | 10792.4 ± 445.2 | 10579.0 ± 186.9 | 8168.3 ± 511.5 | 6685.0 ± 201.4 | 5856.8 ± 118.4 | 5869.4 ± 57.4 | 1.02 ± 0.05 | 1.32 ± 0.10 | 1.61 ± 0.08 | 1.84 ± 0.08 | 1.84 ± 0.08 |
| HRR_P_H | 11304.4 ± 637.0 | 10575.5 ± 368.4 | 8338.8 ± 602.7 | 7076.4 ± 376.5 | 6100.1 ± 46.4 | 5970.5 ± 177.8 | 1.07 ± 0.07 | 1.36 ± 0.12 | 1.60 ± 0.12 | 1.85 ± 0.11 | 1.89 ± 0.12 |
| HRR_D_H | 24877.4 ± 318.1 | 23786.4 ± 1095.5 | 19363.4 ± 594.5 | 19845.3 ± 698.9 | 14107.3 ± 242.8 | 13770.8 ± 326.5 | 1.05 ± 0.05 | 1.28 ± 0.04 | 1.25 ± 0.05 | 1.76 ± 0.04 | 1.81 ± 0.05 |
| HRR_F_G | 28965.5 ± 539.4 | 26908.1 ± 538.8 | 22870.6 ± 743.2 | 21804.9 ± 712.4 | 14489.9 ± 135.2 | 14595.6 ± 339.1 | 1.08 ± 0.03 | 1.27 ± 0.05 | 1.33 ± 0.05 | 2.00 ± 0.04 | 1.98 ± 0.06 |
| HRR_G_F | 29851.5 ± 218.3 | 25838.9 ± 744.9 | 22233.0 ± 1999.9 | 20620.9 ± 1003.2 | 14124.7 ± 202.6 | 14246.4 ± 231.6 | 1.16 ± 0.03 | 1.34 ± 0.12 | 1.45 ± 0.07 | 2.11 ± 0.03 | 2.10 ± 0.04 |
| HRR_H_D | 24046.8 ± 1429.1 | 23624.0 ± 1241.2 | 19550.1 ± 912.1 | 18120.4 ± 839.5 | 13852.1 ± 443.3 | 13535.6 ± 42.3 | 1.02 ± 0.08 | 1.23 ± 0.09 | 1.33 ± 0.10 | 1.74 ± 0.12 | 1.78 ± 0.11 |
| HRR_I_P | 19899.3 ± 288.0 | 20259.6 ± 804.6 | 13628.5 ± 772.0 | 12263.9 ± 525.8 | 9358.1 ± 80.4 | 9258.6 ± 189.6 | 0.98 ± 0.04 | 1.46 ± 0.09 | 1.62 ± 0.07 | 2.13 ± 0.04 | 2.15 ± 0.05 |
| HRR_P_I | 20401.6 ± 1934.2 | 21034.7 ± 1507.6 | 13797.5 ± 516.0 | 11993.5 ± 417.0 | 9575.3 ± 324.2 | 9695.5 ± 581.0 | 0.97 ± 0.12 | 1.48 ± 0.15 | 1.70 ± 0.17 | 2.13 ± 0.21 | 2.10 ± 0.24 |
| HRR_D_I | 41666.3 ± 459.2 | 37369.0 ± 169.4 | 27535.5 ± 452.5 | 26427.2 ± 303.3 | 19337.4 ± 546.9 | 23079.7 ± 7471.0 | 1.11 ± 0.01 | 1.51 ± 0.03 | 1.58 ± 0.03 | 2.15 ± 0.07 | 1.81 ± 0.58 |
| HRR_F_H | 43209.6 ± 556.6 | 40506.4 ± 1074.1 | 30564.2 ± 198.3 | 31701.5 ± 1974.3 | 17255.1 ± 723.2 | 18020.1 ± 1723.5 | 1.07 ± 0.03 | 1.41 ± 0.02 | 1.36 ± 0.09 | 2.50 ± 0.11 | 2.40 ± 0.23 |
| HRR_G_G | 45133.5 ± 1447.9 | 43528.1 ± 1310.7 | 33761.9 ± 305.2 | 32799.8 ± 358.9 | 19770.3 ± 1317.6 | 18364.5 ± 457.8 | 1.04 ± 0.05 | 1.34 ± 0.04 | 1.38 ± 0.05 | 2.28 ± 0.17 | 2.46 ± 0.10 |
| HRR_H_F | 43407.5 ± 555.7 | 40360.4 ± 579.4 | 31326.7 ± 1159.7 | 30286.9 ± 594.0 | 18931.1 ± 1984.0 | 18102.2 ± 1452.3 | 1.08 ± 0.02 | 1.39 ± 0.05 | 1.43 ± 0.03 | 2.29 ± 0.24 | 2.40 ± 0.19 |
| HRR_I_D | 41036.1 ± 344.3 | 36607.1 ± 673.4 | 27262.6 ± 893.6 | 26076.2 ± 280.0 | 17968.1 ± 497.2 | 18164.5 ± 509.3 | 1.12 ± 0.02 | 1.51 ± 0.05 | 1.57 ± 0.02 | 2.28 ± 0.07 | 2.26 ± 0.07 |
| HRR_J_P | 32711.1 ± 696.0 | 33068.8 ± 499.5 | 21915.6 ± 771.2 | 20311.7 ± 61.9 | 17189.9 ± 1324.3 | 16667.0 ± 473.8 | 0.99 ± 0.03 | 1.49 ± 0.06 | 1.61 ± 0.03 | 1.90 ± 0.15 | 1.96 ± 0.07 |
| HRR_P_J | 32635.3 ± 150.3 | 31798.9 ± 855.6 | 21105.2 ± 318.0 | 20031.6 ± 327.7 | 16123.9 ± 309.4 | 15847.2 ± 298.6 | 1.03 ± 0.03 | 1.55 ± 0.02 | 1.63 ± 0.03 | 2.02 ± 0.04 | 2.06 ± 0.04 |
| HRR_P_P_SAMECENTER | 649.5 ± 134.9 | 652.2 ± 67.5 | 701.9 ± 90.9 | 636.4 ± 35.6 | 678.5 ± 20.5 | 673.1 ± 22.4 | 1.00 ± 0.23 | 0.93 ± 0.23 | 1.02 ± 0.22 | 0.96 ± 0.20 | 0.96 ± 0.20 |
| HRR_D_P_SAMECENTER | 1232.0 ± 140.3 | 1197.1 ± 243.2 | 1246.4 ± 115.0 | 1168.4 ± 95.6 | 1050.6 ± 71.6 | 943.8 ± 37.9 | 1.03 ± 0.24 | 0.99 ± 0.14 | 1.05 ± 0.15 | 1.17 ± 0.16 | 1.31 ± 0.16 |
| HRR_P_D_SAMECENTER | 1236.7 ± 148.6 | 1232.0 ± 142.1 | 1248.8 ± 201.7 | 1167.4 ± 73.6 | 1022.9 ± 26.2 | 963.8 ± 42.4 | 1.00 ± 0.17 | 0.99 ± 0.20 | 1.06 ± 0.14 | 1.21 ± 0.15 | 1.28 ± 0.16 |
| HRR_D_D_SAMECENTER | 1603.1 ± 194.7 | 1607.1 ± 93.9 | 1717.8 ± 109.3 | 1671.4 ± 79.7 | 1441.8 ± 41.2 | 1426.2 ± 6.5 | 1.00 ± 0.13 | 0.93 ± 0.13 | 0.96 ± 0.13 | 1.11 ± 0.14 | 1.12 ± 0.14 |
| HRR_F_P_SAMECENTER | 1515.8 ± 50.5 | 1477.3 ± 93.7 | 1622.0 ± 234.1 | 1527.0 ± 145.9 | 1442.1 ± 18.5 | 1445.9 ± 38.7 | 1.03 ± 0.07 | 0.93 ± 0.14 | 0.99 ± 0.10 | 1.05 ± 0.04 | 1.05 ± 0.04 |
| HRR_P_F_SAMECENTER | 1536.7 ± 222.9 | 1546.1 ± 208.1 | 1599.3 ± 159.7 | 1546.7 ± 125.5 | 1432.3 ± 25.4 | 1366.9 ± 12.6 | 0.99 ± 0.20 | 0.96 ± 0.17 | 0.99 ± 0.17 | 1.07 ± 0.16 | 1.12 ± 0.16 |
| HRR_D_F_SAMECENTER | 2336.9 ± 275.4 | 2304.0 ± 282.4 | 2254.3 ± 191.0 | 2218.5 ± 200.3 | 2186.2 ± 208.1 | 2154.4 ± 290.1 | 1.01 ± 0.17 | 1.04 ± 0.15 | 1.05 ± 0.16 | 1.07 ± 0.16 | 1.08 ± 0.19 |
| HRR_F_D_SAMECENTER | 2126.7 ± 261.7 | 2265.3 ± 211.7 | 2311.0 ± 188.4 | 2129.8 ± 280.9 | 2179.0 ± 110.3 | 2061.9 ± 30.3 | 0.94 ± 0.15 | 0.92 ± 0.14 | 1.00 ± 0.18 | 0.98 ± 0.13 | 1.03 ± 0.13 |
| HRR_G_P_SAMECENTER | 2000.2 ± 176.7 | 2037.3 ± 209.7 | 2314.9 ± 209.9 | 2205.0 ± 93.3 | 2208.4 ± 166.7 | 2098.2 ± 146.5 | 0.98 ± 0.13 | 0.86 ± 0.11 | 0.91 ± 0.09 | 0.91 ± 0.11 | 0.95 ± 0.11 |
| HRR_P_G_SAMECENTER | 1950.5 ± 64.3 | 1997.3 ± 202.1 | 2239.7 ± 109.7 | 2025.9 ± 128.2 | 2104.7 ± 61.7 | 2029.4 ± 25.1 | 0.98 ± 0.10 | 0.87 ± 0.05 | 0.96 ± 0.07 | 0.93 ± 0.04 | 0.96 ± 0.03 |
| HRR_D_G_SAMECENTER | 3256.6 ± 48.3 | 3454.7 ± 102.3 | 3691.0 ± 340.2 | 3126.1 ± 178.1 | 3160.0 ± 144.0 | 3207.8 ± 116.0 | 0.94 ± 0.03 | 0.88 ± 0.08 | 1.04 ± 0.06 | 1.03 ± 0.05 | 1.02 ± 0.04 |
| HRR_F_F_SAMECENTER | 3534.2 ± 36.6 | 3562.3 ± 84.5 | 3661.7 ± 76.2 | 3397.4 ± 26.9 | 3352.8 ± 176.7 | 3323.5 ± 97.3 | 0.99 ± 0.03 | 0.97 ± 0.02 | 1.04 ± 0.01 | 1.05 ± 0.06 | 1.06 ± 0.03 |
| HRR_G_D_SAMECENTER | 3386.5 ± 32.9 | 3525.5 ± 138.5 | 3579.2 ± 130.0 | 3274.9 ± 126.7 | 3332.7 ± 129.2 | 3257.2 ± 109.6 | 0.96 ± 0.04 | 0.95 ± 0.04 | 1.03 ± 0.04 | 1.02 ± 0.04 | 1.04 ± 0.04 |
| HRR_H_P_SAMECENTER | 3213.9 ± 24.3 | 3181.0 ± 138.0 | 3505.5 ± 172.2 | 2824.7 ± 217.4 | 3073.1 ± 214.1 | 2973.6 ± 45.1 | 1.01 ± 0.04 | 0.92 ± 0.05 | 1.14 ± 0.09 | 1.05 ± 0.07 | 1.08 ± 0.02 |
| HRR_P_H_SAMECENTER | 3208.3 ± 162.5 | 3160.3 ± 141.2 | 3296.5 ± 87.9 | 2841.2 ± 111.3 | 3109.8 ± 136.9 | 3010.0 ± 97.8 | 1.02 ± 0.07 | 0.97 ± 0.06 | 1.13 ± 0.07 | 1.03 ± 0.07 | 1.07 ± 0.06 |
| HRR_D_H_SAMECENTER | 5603.1 ± 666.2 | 5731.8 ± 375.1 | 5486.0 ± 80.1 | 4986.2 ± 185.2 | 4907.3 ± 245.7 | 4829.0 ± 205.3 | 0.98 ± 0.13 | 1.02 ± 0.12 | 1.12 ± 0.14 | 1.14 ± 0.15 | 1.16 ± 0.15 |
| HRR_F_G_SAMECENTER | 5700.7 ± 663.3 | 6102.4 ± 160.1 | 5869.7 ± 249.0 | 4969.2 ± 41.9 | 5164.1 ± 227.0 | 5036.3 ± 176.3 | 0.93 ± 0.11 | 0.97 ± 0.12 | 1.15 ± 0.13 | 1.10 ± 0.14 | 1.13 ± 0.14 |
| HRR_G_F_SAMECENTER | 5511.5 ± 97.0 | 6166.5 ± 264.6 | 5626.4 ± 162.7 | 4957.7 ± 177.2 | 5067.0 ± 130.8 | 5100.6 ± 87.9 | 0.89 ± 0.04 | 0.98 ± 0.03 | 1.11 ± 0.04 | 1.09 ± 0.03 | 1.08 ± 0.03 |
| HRR_H_D_SAMECENTER | 5738.0 ± 684.9 | 5498.7 ± 205.7 | 5732.4 ± 546.3 | 4829.2 ± 163.4 | 4779.5 ± 199.2 | 4799.0 ± 153.9 | 1.04 ± 0.13 | 1.00 ± 0.15 | 1.19 ± 0.15 | 1.20 ± 0.15 | 1.20 ± 0.15 |
| HRR_I_P_SAMECENTER | 5128.6 ± 233.5 | 5268.7 ± 360.1 | 5969.2 ± 911.3 | 4787.3 ± 179.6 | 4548.3 ± 97.4 | 4419.8 ± 121.0 | 0.97 ± 0.08 | 0.86 ± 0.14 | 1.07 ± 0.06 | 1.13 ± 0.06 | 1.16 ± 0.06 |
| HRR_P_I_SAMECENTER | 5179.6 ± 166.2 | 5415.6 ± 334.5 | 5750.8 ± 60.2 | 4999.9 ± 269.8 | 4547.9 ± 28.3 | 4321.6 ± 48.7 | 0.96 ± 0.07 | 0.90 ± 0.03 | 1.04 ± 0.07 | 1.14 ± 0.04 | 1.20 ± 0.04 |
| HRR_D_I_SAMECENTER | 9523.2 ± 229.4 | 10625.3 ± 304.6 | 8067.7 ± 177.9 | 7492.5 ± 129.5 | 6888.4 ± 113.3 | 7040.1 ± 318.9 | 0.90 ± 0.03 | 1.18 ± 0.04 | 1.27 ± 0.04 | 1.38 ± 0.04 | 1.35 ± 0.07 |
| HRR_F_H_SAMECENTER | 9988.2 ± 281.4 | 11197.8 ± 127.6 | 8966.9 ± 300.0 | 8224.1 ± 170.3 | 7440.0 ± 225.2 | 7276.1 ± 363.4 | 0.89 ± 0.03 | 1.11 ± 0.05 | 1.21 ± 0.04 | 1.34 ± 0.06 | 1.37 ± 0.08 |
| HRR_G_G_SAMECENTER | 9952.1 ± 350.8 | 11075.9 ± 267.3 | 9844.1 ± 416.5 | 8159.7 ± 312.8 | 7310.5 ± 261.2 | 7528.4 ± 425.2 | 0.90 ± 0.04 | 1.01 ± 0.06 | 1.22 ± 0.06 | 1.36 ± 0.07 | 1.32 ± 0.09 |
| HRR_H_F_SAMECENTER | 9784.1 ± 172.4 | 11375.8 ± 884.7 | 8957.2 ± 574.9 | 8189.5 ± 176.7 | 6983.3 ± 117.6 | 7013.6 ± 281.6 | 0.86 ± 0.07 | 1.09 ± 0.07 | 1.19 ± 0.03 | 1.40 ± 0.03 | 1.40 ± 0.06 |
| HRR_I_D_SAMECENTER | 9289.9 ± 232.1 | 10144.5 ± 161.7 | 8398.0 ± 378.1 | 7303.9 ± 268.9 | 7274.4 ± 300.6 | 6923.7 ± 234.2 | 0.92 ± 0.03 | 1.11 ± 0.06 | 1.27 ± 0.06 | 1.28 ± 0.06 | 1.34 ± 0.06 |
| HRR_J_P_SAMECENTER | 8956.9 ± 60.3 | 10412.3 ± 294.0 | 7380.3 ± 359.3 | 7129.5 ± 46.9 | 6488.8 ± 84.0 | 6570.1 ± 159.4 | 0.86 ± 0.02 | 1.21 ± 0.06 | 1.26 ± 0.01 | 1.38 ± 0.02 | 1.36 ± 0.03 |
| HRR_P_J_SAMECENTER | 9032.8 ± 382.1 | 9990.8 ± 358.2 | 7525.9 ± 87.5 | 7164.5 ± 340.2 | 6592.8 ± 239.9 | 6430.7 ± 206.2 | 0.90 ± 0.05 | 1.20 ± 0.05 | 1.26 ± 0.08 | 1.37 ± 0.08 | 1.40 ± 0.07 |
| VRR_S_S | 53.2 ± 1.0 | 54.1 ± 0.4 | 52.5 ± 0.9 | 53.4 ± 0.6 | 54.4 ± 0.7 | 54.6 ± 1.2 | 0.98 ± 0.02 | 1.01 ± 0.02 | 1.00 ± 0.02 | 0.98 ± 0.02 | 0.97 ± 0.03 |
| VRR_P_S | 394.1 ± 34.5 | 414.9 ± 97.5 | 406.7 ± 102.6 | 341.4 ± 30.1 | 357.9 ± 29.7 | 328.9 ± 33.1 | 0.95 ± 0.24 | 0.97 ± 0.26 | 1.15 ± 0.14 | 1.10 ± 0.13 | 1.20 ± 0.16 |
| VRR_S_P | 406.2 ± 89.8 | 390.4 ± 57.9 | 393.2 ± 117.8 | 342.7 ± 18.8 | 358.1 ± 25.3 | 326.9 ± 25.8 | 1.04 ± 0.28 | 1.03 ± 0.38 | 1.19 ± 0.27 | 1.13 ± 0.26 | 1.24 ± 0.29 |
| VRR_D_S | 691.8 ± 155.7 | 674.2 ± 93.1 | 682.2 ± 140.9 | 608.1 ± 15.2 | 650.7 ± 8.3 | 602.4 ± 6.8 | 1.03 ± 0.27 | 1.01 ± 0.31 | 1.14 ± 0.26 | 1.06 ± 0.24 | 1.15 ± 0.26 |
| VRR_P_P | 879.7 ± 145.1 | 821.3 ± 163.0 | 824.7 ± 158.3 | 714.5 ± 38.5 | 757.2 ± 7.9 | 723.2 ± 3.5 | 1.07 ± 0.28 | 1.07 ± 0.27 | 1.23 ± 0.21 | 1.16 ± 0.19 | 1.22 ± 0.20 |
| VRR_S_D | 680.9 ± 149.3 | 634.5 ± 137.9 | 673.4 ± 93.3 | 604.2 ± 1.5 | 649.9 ± 9.7 | 640.5 ± 42.9 | 1.07 ± 0.33 | 1.01 ± 0.26 | 1.13 ± 0.25 | 1.05 ± 0.23 | 1.06 ± 0.24 |
| VRR_D_P | 1683.1 ± 35.6 | 1379.8 ± 99.8 | 1391.0 ± 80.7 | 1338.9 ± 35.7 | 1340.3 ± 18.5 | 1314.7 ± 89.8 | 1.22 ± 0.09 | 1.21 ± 0.07 | 1.26 ± 0.04 | 1.26 ± 0.03 | 1.28 ± 0.09 |
| VRR_F_S | 1122.4 ± 168.9 | 1076.9 ± 133.0 | 1091.8 ± 170.3 | 1049.9 ± 128.5 | 983.6 ± 115.9 | 1062.8 ± 87.6 | 1.04 ± 0.20 | 1.03 ± 0.22 | 1.07 ± 0.21 | 1.14 ± 0.22 | 1.06 ± 0.18 |
| VRR_P_D | 1550.1 ± 48.9 | 1320.6 ± 126.2 | 1409.8 ± 139.4 | 1351.2 ± 64.6 | 1293.9 ± 85.8 | 1491.3 ± 137.8 | 1.17 ± 0.12 | 1.10 ± 0.11 | 1.15 ± 0.07 | 1.20 ± 0.09 | 1.04 ± 0.10 |
| VRR_S_F | 1090.4 ± 83.2 | 1182.4 ± 59.1 | 1112.8 ± 4.4 | 919.6 ± 64.2 | 925.0 ± 51.3 | 999.7 ± 28.5 | 0.92 ± 0.08 | 0.98 ± 0.07 | 1.19 ± 0.12 | 1.18 ± 0.11 | 1.09 ± 0.09 |
| VRR_D_D | 6457.3 ± 451.4 | 4697.7 ± 343.6 | 4042.8 ± 757.2 | 3301.5 ± 169.8 | 2992.9 ± 47.6 | 2937.4 ± 31.8 | 1.37 ± 0.14 | 1.60 ± 0.32 | 1.96 ± 0.17 | 2.16 ± 0.15 | 2.20 ± 0.16 |
| VRR_F_P | 5684.8 ± 807.9 | 2638.5 ± 35.2 | 2306.1 ± 125.0 | 2122.3 ± 43.2 | 2099.4 ± 32.7 | 2107.1 ± 45.1 | 2.15 ± 0.31 | 2.47 ± 0.37 | 2.68 ± 0.38 | 2.71 ± 0.39 | 2.70 ± 0.39 |
| VRR_G_S | 1948.7 ± 41.2 | 1974.9 ± 46.2 | 1566.6 ± 62.7 | 1839.1 ± 499.8 | 1553.2 ± 10.9 | 1891.7 ± 258.6 | 0.99 ± 0.03 | 1.24 ± 0.06 | 1.06 ± 0.29 | 1.25 ± 0.03 | 1.03 ± 0.14 |
| VRR_P_F | 4565.8 ± 500.0 | 3059.0 ± 109.0 | 2801.9 ± 129.4 | 2389.1 ± 137.6 | 2419.6 ± 152.3 | 2438.8 ± 108.2 | 1.49 ± 0.17 | 1.63 ± 0.19 | 1.91 ± 0.24 | 1.89 ± 0.24 | 1.87 ± 0.22 |
| VRR_S_G | 2046.7 ± 117.5 | 2058.6 ± 95.6 | 1633.5 ± 155.8 | 1571.7 ± 94.7 | 1595.6 ± 107.5 | 1747.6 ± 98.6 | 0.99 ± 0.07 | 1.25 ± 0.14 | 1.30 ± 0.11 | 1.28 ± 0.11 | 1.17 ± 0.09 |
| VRR_D_F | 15710.9 ± 225.7 | 9972.3 ± 134.4 | 8576.5 ± 334.7 | 7666.8 ± 447.1 | 6379.9 ± 131.4 | 6420.9 ± 289.6 | 1.58 ± 0.03 | 1.83 ± 0.08 | 2.05 ± 0.12 | 2.46 ± 0.06 | 2.45 ± 0.12 |
| VRR_F_D | 17316.7 ± 371.8 | 10604.5 ± 372.1 | 8174.3 ± 500.7 | 7174.6 ± 67.4 | 5687.1 ± 221.4 | 5632.7 ± 145.4 | 1.63 ± 0.07 | 2.12 ± 0.14 | 2.41 ± 0.06 | 3.04 ± 0.14 | 3.07 ± 0.10 |
| VRR_G_P | 13497.6 ± 496.7 | 6054.5 ± 336.3 | 4729.0 ± 152.2 | 4292.6 ± 242.0 | 4590.6 ± 395.9 | 4142.2 ± 1.4 | 2.23 ± 0.15 | 2.85 ± 0.14 | 3.14 ± 0.21 | 2.94 ± 0.28 | 3.26 ± 0.12 |
| VRR_H_S | 4015.4 ± 67.3 | 3916.3 ± 34.4 | 2879.1 ± 60.8 | 2972.8 ± 278.1 | 3010.0 ± 128.2 | 3134.9 ± 345.0 | 1.03 ± 0.02 | 1.39 ± 0.04 | 1.35 ± 0.13 | 1.33 ± 0.06 | 1.28 ± 0.14 |
| VRR_P_G | 10541.2 ± 450.9 | 6996.0 ± 273.8 | 6134.7 ± 395.6 | 4922.9 ± 337.2 | 4680.4 ± 224.5 | 4678.4 ± 199.7 | 1.51 ± 0.09 | 1.72 ± 0.13 | 2.14 ± 0.17 | 2.25 ± 0.14 | 2.25 ± 0.14 |
| VRR_S_H | 4167.6 ± 298.7 | 3868.7 ± 51.1 | 2851.8 ± 35.6 | 3036.6 ± 207.8 | 3052.0 ± 67.9 | 3057.8 ± 55.0 | 1.08 ± 0.08 | 1.46 ± 0.11 | 1.37 ± 0.14 | 1.37 ± 0.10 | 1.36 ± 0.10 |
| VRR_D_G | 34367.0 ± 729.3 | 21794.3 ± 105.2 | 19529.2 ± 586.3 | 19790.5 ± 2080.8 | 16059.5 ± 743.7 | 15851.7 ± 366.0 | 1.58 ± 0.03 | 1.76 ± 0.06 | 1.74 ± 0.19 | 2.14 ± 0.11 | 2.17 ± 0.07 |
| VRR_F_F | 43279.4 ± 614.8 | 29579.1 ± 1149.7 | 17986.8 ± 444.9 | 17909.2 ± 297.0 | 14228.5 ± 97.2 | 14575.4 ± 442.5 | 1.46 ± 0.06 | 2.41 ± 0.07 | 2.42 ± 0.05 | 3.04 ± 0.05 | 2.97 ± 0.10 |
| VRR_G_D | 42147.5 ± 1333.5 | 22336.0 ± 321.6 | 17070.8 ± 689.5 | 15268.4 ± 381.8 | 12277.4 ± 605.5 | 12078.7 ± 436.2 | 1.89 ± 0.07 | 2.47 ± 0.13 | 2.76 ± 0.11 | 3.43 ± 0.20 | 3.49 ± 0.17 |
| VRR_H_P | 27581.8 ± 412.7 | 11256.8 ± 234.9 | 8748.1 ± 143.8 | 7792.6 ± 138.9 | 6894.4 ± 378.0 | 6615.7 ± 157.5 | 2.45 ± 0.06 | 3.15 ± 0.07 | 3.54 ± 0.08 | 4.00 ± 0.23 | 4.17 ± 0.12 |
| VRR_I_S | 8286.5 ± 61.7 | 7862.4 ± 438.2 | 5033.2 ± 328.0 | 4496.8 ± 127.0 | 4650.5 ± 164.6 | 4628.4 ± 285.1 | 1.05 ± 0.06 | 1.65 ± 0.11 | 1.84 ± 0.05 | 1.78 ± 0.06 | 1.79 ± 0.11 |
| VRR_P_H | 21469.0 ± 288.1 | 12742.6 ± 163.9 | 11067.7 ± 314.6 | 9750.1 ± 243.0 | 7921.9 ± 311.4 | 7684.0 ± 67.2 | 1.68 ± 0.03 | 1.94 ± 0.06 | 2.20 ± 0.06 | 2.71 ± 0.11 | 2.79 ± 0.04 |
| VRR_S_I | 8825.9 ± 547.7 | 7813.8 ± 84.3 | 5121.9 ± 269.9 | 4624.3 ± 68.5 | 4747.4 ± 107.3 | 5015.7 ± 242.6 | 1.13 ± 0.07 | 1.72 ± 0.14 | 1.91 ± 0.12 | 1.86 ± 0.12 | 1.76 ± 0.14 |
| VRR_D_H | 72859.8 ± 631.9 | 32379.8 ± 339.1 | 37462.4 ± 10829.0 | 29708.5 ± 602.3 | 29131.3 ± 150.6 | 29278.4 ± 141.7 | 2.25 ± 0.03 | 1.94 ± 0.56 | 2.45 ± 0.05 | 2.50 ± 0.03 | 2.49 ± 0.02 |
| VRR_F_G | 101049.7 ± 1593.6 | 68208.3 ± 17874.6 | 29386.1 ± 686.7 | 30003.5 ± 938.0 | 20712.1 ± 584.8 | 20465.8 ± 546.7 | 1.48 ± 0.39 | 3.44 ± 0.10 | 3.37 ± 0.12 | 4.88 ± 0.16 | 4.94 ± 0.15 |
| VRR_G_F | 138225.9 ± 22591.3 | 58688.1 ± 624.4 | 26202.3 ± 134.6 | 25575.9 ± 336.5 | 17277.4 ± 741.5 | 17567.5 ± 987.9 | 2.36 ± 0.39 | 5.28 ± 0.86 | 5.40 ± 0.89 | 8.00 ± 1.35 | 7.87 ± 1.36 |
| VRR_H_D | 108251.5 ± 853.4 | 31901.3 ± 549.7 | 22406.9 ± 628.4 | 21286.9 ± 249.4 | 17703.0 ± 296.1 | 17655.6 ± 95.6 | 3.39 ± 0.06 | 4.83 ± 0.14 | 5.09 ± 0.07 | 6.11 ± 0.11 | 6.13 ± 0.06 |
| VRR_I_P | 63428.1 ± 373.1 | 23251.2 ± 239.1 | 16256.1 ± 924.1 | 15177.1 ± 730.3 | 12990.8 ± 325.4 | 13174.2 ± 780.6 | 2.73 ± 0.03 | 3.90 ± 0.22 | 4.18 ± 0.20 | 4.88 ± 0.13 | 4.81 ± 0.29 |
| VRR_J_S | 14179.9 ± 356.8 | 14824.2 ± 169.0 | 8713.9 ± 322.2 | 7241.9 ± 204.8 | 7420.9 ± 355.6 | 7342.6 ± 367.4 | 0.96 ± 0.03 | 1.63 ± 0.07 | 1.96 ± 0.07 | 1.91 ± 0.10 | 1.93 ± 0.11 |
| VRR_P_I | 37354.2 ± 800.9 | 23889.6 ± 575.9 | 18935.0 ± 345.1 | 17698.9 ± 295.3 | 14824.0 ± 518.0 | 14657.9 ± 386.7 | 1.56 ± 0.05 | 1.97 ± 0.06 | 2.11 ± 0.06 | 2.52 ± 0.10 | 2.55 ± 0.09 |
| VRR_S_J | 14787.8 ± 569.6 | 15010.9 ± 279.3 | 8392.5 ± 314.3 | 7257.9 ± 176.9 | 7421.6 ± 301.1 | 7406.0 ± 95.9 | 0.99 ± 0.04 | 1.76 ± 0.09 | 2.04 ± 0.09 | 1.99 ± 0.11 | 2.00 ± 0.08 |
| VRR_D_I | 125277.1 ± 816.4 | 50901.1 ± 3187.1 | 44441.4 ± 498.3 | 43880.0 ± 412.4 | 30463.3 ± 129.6 | 28945.4 ± 558.6 | 2.46 ± 0.15 | 2.82 ± 0.04 | 2.85 ± 0.03 | 4.11 ± 0.03 | 4.33 ± 0.09 |
| VRR_F_H | 196569.0 ± 1642.2 | 96585.9 ± 15474.2 | 55210.7 ± 1005.6 | 52697.8 ± 2346.9 | 49934.4 ± 2632.4 | 58486.2 ± 15127.7 | 2.04 ± 0.33 | 3.56 ± 0.07 | 3.73 ± 0.17 | 3.94 ± 0.21 | 3.36 ± 0.87 |
| VRR_G_G | 220946.4 ± 602.1 | 135934.5 ± 614.8 | 46444.3 ± 593.0 | 45287.4 ± 389.3 | 33557.6 ± 2424.1 | 33857.5 ± 1002.7 | 1.63 ± 0.01 | 4.76 ± 0.06 | 4.88 ± 0.04 | 6.58 ± 0.48 | 6.53 ± 0.19 |
| VRR_H_F | 225177.3 ± 1097.8 | 88082.1 ± 1590.7 | 37553.4 ± 537.6 | 37347.9 ± 402.6 | 27033.8 ± 1859.6 | 25891.9 ± 1539.1 | 2.56 ± 0.05 | 6.00 ± 0.09 | 6.03 ± 0.07 | 8.33 ± 0.57 | 8.70 ± 0.52 |
| VRR_I_D | 195184.6 ± 435.0 | 48885.8 ± 2964.1 | 31053.0 ± 237.2 | 28668.9 ± 160.6 | 21473.1 ± 801.5 | 21309.7 ± 764.0 | 3.99 ± 0.24 | 6.29 ± 0.05 | 6.81 ± 0.04 | 9.09 ± 0.34 | 9.16 ± 0.33 |
| VRR_J_P | 105575.3 ± 59.8 | 36092.9 ± 588.8 | 22893.0 ± 119.4 | 21230.9 ± 180.9 | 17761.5 ± 826.9 | 17115.8 ± 289.1 | 2.93 ± 0.05 | 4.61 ± 0.02 | 4.97 ± 0.04 | 5.94 ± 0.28 | 6.17 ± 0.10 |
| VRR_K_S | 23781.6 ± 841.7 | 25344.5 ± 498.7 | 13140.0 ± 294.5 | 12480.9 ± 842.4 | 10758.7 ± 357.4 | 10719.6 ± 324.8 | 0.94 ± 0.04 | 1.81 ± 0.08 | 1.91 ± 0.15 | 2.21 ± 0.11 | 2.22 ± 0.10 |
| VRR_P_J | 71246.9 ± 440.0 | 36675.8 ± 274.3 | 28188.1 ± 2959.0 | 23955.3 ± 267.1 | 21695.4 ± 1931.1 | 22543.0 ± 164.4 | 1.94 ± 0.02 | 2.53 ± 0.27 | 2.97 ± 0.04 | 3.28 ± 0.29 | 3.16 ± 0.03 |
| VRR_S_K | 24670.6 ± 1642.9 | 25985.3 ± 584.1 | 12957.1 ± 77.5 | 12021.5 ± 261.0 | 10610.6 ± 177.5 | 11026.5 ± 489.7 | 0.95 ± 0.07 | 1.90 ± 0.13 | 2.05 ± 0.14 | 2.33 ± 0.16 | 2.24 ± 0.18 |
| VRR_S_S_SAMECENTER | 55.4 ± 0.4 | 55.6 ± 0.6 | 55.0 ± 0.8 | 54.7 ± 0.3 | 55.6 ± 0.3 | 55.2 ± 0.4 | 1.00 ± 0.01 | 1.01 ± 0.02 | 1.01 ± 0.01 | 1.00 ± 0.01 | 1.00 ± 0.01 |
| VRR_P_S_SAMECENTER | 336.8 ± 35.6 | 348.7 ± 43.0 | 361.2 ± 85.1 | 320.6 ± 5.4 | 314.8 ± 1.3 | 313.6 ± 8.2 | 0.97 ± 0.16 | 0.93 ± 0.24 | 1.05 ± 0.11 | 1.07 ± 0.11 | 1.07 ± 0.12 |
| VRR_S_P_SAMECENTER | 370.1 ± 76.5 | 372.1 ± 88.7 | 364.9 ± 62.4 | 328.7 ± 7.8 | 316.9 ± 5.8 | 316.4 ± 6.7 | 0.99 ± 0.31 | 1.01 ± 0.27 | 1.13 ± 0.23 | 1.17 ± 0.24 | 1.17 ± 0.24 |
| VRR_D_S_SAMECENTER | 646.7 ± 128.0 | 651.6 ± 131.7 | 657.1 ± 69.7 | 596.7 ± 29.0 | 611.9 ± 27.3 | 601.5 ± 28.2 | 0.99 ± 0.28 | 0.98 ± 0.22 | 1.08 ± 0.22 | 1.06 ± 0.21 | 1.08 ± 0.22 |
| VRR_P_P_SAMECENTER | 793.0 ± 221.7 | 791.2 ± 137.9 | 898.4 ± 210.3 | 776.4 ± 36.0 | 734.3 ± 29.1 | 719.9 ± 34.8 | 1.00 ± 0.33 | 0.88 ± 0.32 | 1.02 ± 0.29 | 1.08 ± 0.30 | 1.10 ± 0.31 |
| VRR_S_D_SAMECENTER | 645.7 ± 142.1 | 646.7 ± 74.7 | 682.8 ± 93.3 | 621.5 ± 9.1 | 619.1 ± 21.6 | 597.3 ± 33.9 | 1.00 ± 0.25 | 0.95 ± 0.24 | 1.04 ± 0.23 | 1.04 ± 0.23 | 1.08 ± 0.25 |
| VRR_D_P_SAMECENTER | 1150.3 ± 138.9 | 1343.0 ± 109.7 | 1484.2 ± 242.1 | 1391.5 ± 92.0 | 1328.3 ± 5.2 | 1437.8 ± 58.5 | 0.86 ± 0.12 | 0.78 ± 0.16 | 0.83 ± 0.11 | 0.87 ± 0.10 | 0.80 ± 0.10 |
| VRR_F_S_SAMECENTER | 1071.3 ± 54.6 | 1163.0 ± 149.9 | 1196.6 ± 145.8 | 1117.8 ± 53.9 | 1078.1 ± 63.4 | 1066.4 ± 76.1 | 0.92 ± 0.13 | 0.90 ± 0.12 | 0.96 ± 0.07 | 0.99 ± 0.08 | 1.00 ± 0.09 |
| VRR_P_D_SAMECENTER | 1116.2 ± 278.5 | 1288.8 ± 411.2 | 1453.0 ± 232.4 | 1332.5 ± 151.4 | 1398.5 ± 130.0 | 1374.5 ± 88.0 | 0.87 ± 0.35 | 0.77 ± 0.23 | 0.84 ± 0.23 | 0.80 ± 0.21 | 0.81 ± 0.21 |
| VRR_S_F_SAMECENTER | 1045.8 ± 64.0 | 1061.4 ± 188.3 | 1054.4 ± 146.1 | 994.0 ± 119.2 | 1065.5 ± 71.4 | 1061.2 ± 81.5 | 0.99 ± 0.18 | 0.99 ± 0.15 | 1.05 ± 0.14 | 0.98 ± 0.09 | 0.99 ± 0.10 |
| VRR_D_D_SAMECENTER | 1813.9 ± 180.8 | 1921.2 ± 161.3 | 1832.5 ± 285.3 | 1765.8 ± 266.9 | 1875.0 ± 56.4 | 1899.8 ± 38.5 | 0.94 ± 0.12 | 0.99 ± 0.18 | 1.03 ± 0.19 | 0.97 ± 0.10 | 0.95 ± 0.10 |
| VRR_F_P_SAMECENTER | 1790.5 ± 51.7 | 1955.0 ± 97.2 | 1836.7 ± 118.3 | 1829.0 ± 118.8 | 2028.1 ± 259.0 | 1845.0 ± 132.0 | 0.92 ± 0.05 | 0.97 ± 0.07 | 0.98 ± 0.07 | 0.88 ± 0.12 | 0.97 ± 0.07 |
| VRR_G_S_SAMECENTER | 1391.7 ± 47.6 | 1471.2 ± 194.6 | 1503.8 ± 124.7 | 1420.7 ± 106.2 | 1477.6 ± 132.9 | 1397.1 ± 52.2 | 0.95 ± 0.13 | 0.93 ± 0.08 | 0.98 ± 0.08 | 0.94 ± 0.09 | 1.00 ± 0.05 |
| VRR_P_F_SAMECENTER | 1522.3 ± 84.2 | 1551.7 ± 35.7 | 1540.7 ± 143.8 | 1540.9 ± 139.1 | 1791.4 ± 155.4 | 1839.3 ± 216.0 | 0.98 ± 0.06 | 0.99 ± 0.11 | 0.99 ± 0.10 | 0.85 ± 0.09 | 0.83 ± 0.11 |
| VRR_S_G_SAMECENTER | 1442.2 ± 239.1 | 1476.6 ± 248.5 | 1558.3 ± 153.7 | 1472.1 ± 91.4 | 1416.0 ± 12.0 | 1427.1 ± 70.8 | 0.98 ± 0.23 | 0.93 ± 0.18 | 0.98 ± 0.17 | 1.02 ± 0.17 | 1.01 ± 0.17 |
| VRR_D_F_SAMECENTER | 4110.8 ± 296.9 | 3589.1 ± 123.4 | 3774.9 ± 425.6 | 3645.9 ± 227.9 | 3382.9 ± 82.2 | 2751.8 ± 58.4 | 1.15 ± 0.09 | 1.09 ± 0.15 | 1.13 ± 0.11 | 1.22 ± 0.09 | 1.49 ± 0.11 |
| VRR_F_D_SAMECENTER | 4168.2 ± 707.4 | 3953.1 ± 496.5 | 3821.6 ± 354.0 | 4162.7 ± 502.1 | 3074.5 ± 505.0 | 3391.9 ± 103.6 | 1.05 ± 0.22 | 1.09 ± 0.21 | 1.00 ± 0.21 | 1.36 ± 0.32 | 1.23 ± 0.21 |
| VRR_G_P_SAMECENTER | 2432.4 ± 147.5 | 2655.8 ± 238.4 | 2491.5 ± 274.0 | 2588.8 ± 143.3 | 2608.6 ± 34.6 | 2326.1 ± 242.9 | 0.92 ± 0.10 | 0.98 ± 0.12 | 0.94 ± 0.08 | 0.93 ± 0.06 | 1.05 ± 0.13 |
| VRR_H_S_SAMECENTER | 1916.9 ± 127.2 | 2158.3 ± 163.8 | 2103.4 ± 163.6 | 2217.2 ± 161.3 | 1979.2 ± 89.2 | 1887.9 ± 163.2 | 0.89 ± 0.09 | 0.91 ± 0.09 | 0.86 ± 0.09 | 0.97 ± 0.08 | 1.02 ± 0.11 |
| VRR_P_G_SAMECENTER | 2648.7 ± 366.1 | 2548.0 ± 43.6 | 2371.0 ± 32.8 | 2852.3 ± 245.2 | 2218.6 ± 175.0 | 2186.4 ± 52.7 | 1.04 ± 0.14 | 1.12 ± 0.16 | 0.93 ± 0.15 | 1.19 ± 0.19 | 1.21 ± 0.17 |
| VRR_S_H_SAMECENTER | 1746.9 ± 175.2 | 1838.2 ± 187.5 | 1998.3 ± 230.1 | 1910.2 ± 230.4 | 1708.2 ± 173.1 | 1753.4 ± 243.3 | 0.95 ± 0.14 | 0.87 ± 0.13 | 0.91 ± 0.14 | 1.02 ± 0.15 | 1.00 ± 0.17 |
| VRR_D_G_SAMECENTER | 9271.8 ± 288.2 | 9254.4 ± 152.3 | 8857.5 ± 534.0 | 9388.7 ± 430.5 | 7077.3 ± 58.4 | 6910.8 ± 186.3 | 1.00 ± 0.04 | 1.05 ± 0.07 | 0.99 ± 0.05 | 1.31 ± 0.04 | 1.34 ± 0.06 |
| VRR_F_F_SAMECENTER | 10586.8 ± 908.3 | 10567.0 ± 329.6 | 11064.0 ± 434.6 | 10514.1 ± 110.7 | 7618.6 ± 425.7 | 7155.8 ± 20.3 | 1.00 ± 0.09 | 0.96 ± 0.09 | 1.01 ± 0.09 | 1.39 ± 0.14 | 1.48 ± 0.13 |
| VRR_G_D_SAMECENTER | 9155.4 ± 935.0 | 9882.1 ± 443.2 | 9177.4 ± 270.5 | 9681.2 ± 572.4 | 7141.4 ± 105.3 | 7033.5 ± 105.4 | 0.93 ± 0.10 | 1.00 ± 0.11 | 0.95 ± 0.11 | 1.28 ± 0.13 | 1.30 ± 0.13 |
| VRR_H_P_SAMECENTER | 5186.0 ± 571.6 | 5277.8 ± 312.0 | 5978.9 ± 305.8 | 4656.8 ± 117.6 | 3658.9 ± 138.2 | 3791.4 ± 104.6 | 0.98 ± 0.12 | 0.87 ± 0.11 | 1.11 ± 0.13 | 1.42 ± 0.17 | 1.37 ± 0.16 |
| VRR_I_S_SAMECENTER | 2300.7 ± 321.5 | 2621.2 ± 246.2 | 3085.9 ± 384.8 | 2270.4 ± 290.4 | 2202.0 ± 217.1 | 2222.0 ± 240.5 | 0.88 ± 0.15 | 0.75 ± 0.14 | 1.01 ± 0.19 | 1.04 ± 0.18 | 1.04 ± 0.18 |
| VRR_P_H_SAMECENTER | 5294.8 ± 176.0 | 5520.9 ± 86.5 | 5925.1 ± 87.5 | 4789.1 ± 169.2 | 3685.0 ± 121.7 | 3648.7 ± 94.8 | 0.96 ± 0.04 | 0.89 ± 0.03 | 1.11 ± 0.05 | 1.44 ± 0.07 | 1.45 ± 0.06 |
| VRR_S_I_SAMECENTER | 2343.5 ± 224.2 | 3002.7 ± 247.4 | 3111.0 ± 468.6 | 2312.7 ± 454.3 | 2252.1 ± 133.7 | 2297.5 ± 209.2 | 0.78 ± 0.10 | 0.75 ± 0.13 | 1.01 ± 0.22 | 1.04 ± 0.12 | 1.02 ± 0.13 |
| VRR_D_H_SAMECENTER | 14546.1 ± 727.6 | 14960.8 ± 529.7 | 15020.8 ± 199.0 | 15006.1 ± 241.6 | 9465.9 ± 250.9 | 9580.0 ± 819.8 | 0.97 ± 0.06 | 0.97 ± 0.05 | 0.97 ± 0.05 | 1.54 ± 0.09 | 1.52 ± 0.15 |
| VRR_F_G_SAMECENTER | 16345.0 ± 469.0 | 16308.6 ± 283.5 | 16212.8 ± 761.9 | 16402.6 ± 102.0 | 8498.7 ± 592.7 | 7926.1 ± 382.1 | 1.00 ± 0.03 | 1.01 ± 0.06 | 1.00 ± 0.03 | 1.92 ± 0.15 | 2.06 ± 0.12 |
| VRR_G_F_SAMECENTER | 16380.7 ± 411.1 | 15942.4 ± 137.4 | 16279.9 ± 310.3 | 15848.4 ± 696.5 | 8242.2 ± 381.2 | 7852.3 ± 88.2 | 1.03 ± 0.03 | 1.01 ± 0.03 | 1.03 ± 0.05 | 1.99 ± 0.10 | 2.09 ± 0.06 |
| VRR_H_D_SAMECENTER | 15315.2 ± 623.4 | 14935.3 ± 567.1 | 14593.4 ± 196.3 | 15087.2 ± 276.5 | 9594.7 ± 531.6 | 9448.9 ± 502.5 | 1.03 ± 0.06 | 1.05 ± 0.04 | 1.02 ± 0.05 | 1.60 ± 0.11 | 1.62 ± 0.11 |
| VRR_I_P_SAMECENTER | 10804.4 ± 127.8 | 10235.5 ± 288.0 | 10780.1 ± 802.8 | 11107.4 ± 535.1 | 8161.4 ± 209.4 | 7969.2 ± 395.2 | 1.06 ± 0.03 | 1.00 ± 0.08 | 0.97 ± 0.05 | 1.32 ± 0.04 | 1.36 ± 0.07 |
| VRR_J_S_SAMECENTER | 4979.2 ± 496.4 | 4417.3 ± 84.9 | 4559.9 ± 209.8 | 3926.0 ± 167.7 | 3709.3 ± 100.2 | 3601.0 ± 165.1 | 1.13 ± 0.11 | 1.09 ± 0.12 | 1.27 ± 0.14 | 1.34 ± 0.14 | 1.38 ± 0.15 |
| VRR_P_I_SAMECENTER | 11001.8 ± 260.3 | 11168.1 ± 660.2 | 10875.4 ± 688.9 | 11003.3 ± 622.9 | 8293.3 ± 98.5 | 8016.1 ± 103.0 | 0.99 ± 0.06 | 1.01 ± 0.07 | 1.00 ± 0.06 | 1.33 ± 0.04 | 1.37 ± 0.04 |
| VRR_S_J_SAMECENTER | 4618.5 ± 289.5 | 4251.4 ± 357.8 | 4408.0 ± 237.1 | 4043.4 ± 470.5 | 3620.4 ± 45.5 | 3684.6 ± 263.7 | 1.09 ± 0.11 | 1.05 ± 0.09 | 1.14 ± 0.15 | 1.28 ± 0.08 | 1.25 ± 0.12 |
| VRR_D_I_SAMECENTER | 21084.1 ± 656.1 | 20865.4 ± 587.8 | 20468.4 ± 570.1 | 19934.0 ± 154.0 | 11172.7 ± 474.5 | 11241.1 ± 513.2 | 1.01 ± 0.04 | 1.03 ± 0.04 | 1.06 ± 0.03 | 1.89 ± 0.10 | 1.88 ± 0.10 |
| VRR_F_H_SAMECENTER | 22896.2 ± 293.3 | 23048.3 ± 488.5 | 22727.5 ± 582.3 | 23376.1 ± 196.1 | 12874.3 ± 503.5 | 13275.0 ± 322.0 | 0.99 ± 0.02 | 1.01 ± 0.03 | 0.98 ± 0.01 | 1.78 ± 0.07 | 1.72 ± 0.05 |
| VRR_G_G_SAMECENTER | 23658.6 ± 480.3 | 24243.8 ± 527.2 | 23812.1 ± 1087.4 | 23074.4 ± 100.1 | 14068.8 ± 2148.6 | 14072.3 ± 1702.1 | 0.98 ± 0.03 | 0.99 ± 0.05 | 1.03 ± 0.02 | 1.68 ± 0.26 | 1.68 ± 0.21 |
| VRR_H_F_SAMECENTER | 23134.5 ± 377.9 | 23187.9 ± 578.1 | 23047.4 ± 780.9 | 22540.7 ± 720.1 | 12904.2 ± 100.0 | 13195.5 ± 331.3 | 1.00 ± 0.03 | 1.00 ± 0.04 | 1.03 ± 0.04 | 1.79 ± 0.03 | 1.75 ± 0.05 |
| VRR_I_D_SAMECENTER | 20652.3 ± 125.0 | 20429.8 ± 208.2 | 20423.6 ± 361.1 | 19900.0 ± 157.5 | 11696.6 ± 839.7 | 10927.3 ± 117.7 | 1.01 ± 0.01 | 1.01 ± 0.02 | 1.04 ± 0.01 | 1.77 ± 0.13 | 1.89 ± 0.02 |
| VRR_J_P_SAMECENTER | 17157.8 ± 801.3 | 17912.0 ± 900.6 | 16889.7 ± 458.5 | 17081.3 ± 627.2 | 11718.1 ± 127.8 | 11807.9 ± 283.3 | 0.96 ± 0.07 | 1.02 ± 0.05 | 1.00 ± 0.06 | 1.46 ± 0.07 | 1.45 ± 0.08 |
| VRR_K_S_SAMECENTER | 7968.0 ± 110.5 | 8476.3 ± 144.1 | 7375.9 ± 419.4 | 5973.0 ± 89.0 | 5748.4 ± 90.7 | 5681.4 ± 52.3 | 0.94 ± 0.02 | 1.08 ± 0.06 | 1.33 ± 0.03 | 1.39 ± 0.03 | 1.40 ± 0.02 |
| VRR_P_J_SAMECENTER | 17567.1 ± 742.4 | 17853.5 ± 763.0 | 17000.8 ± 848.7 | 16936.3 ± 528.5 | 11555.8 ± 297.9 | 11817.2 ± 933.7 | 0.98 ± 0.06 | 1.03 ± 0.07 | 1.04 ± 0.05 | 1.52 ± 0.08 | 1.49 ± 0.13 |
| VRR_S_K_SAMECENTER | 8002.1 ± 572.9 | 8679.7 ± 549.5 | 7576.3 ± 316.3 | 6282.7 ± 175.7 | 5752.3 ± 77.3 | 5948.6 ± 185.2 | 0.92 ± 0.09 | 1.06 ± 0.09 | 1.27 ± 0.10 | 1.39 ± 0.10 | 1.35 ± 0.11 |

