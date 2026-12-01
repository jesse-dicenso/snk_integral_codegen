## cxx: clang++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  points: 128000  repeats: 3

Excluded kernels: VRR_S_S, VRR_S_S_SAMECENTER.

Times: mean ± sample standard deviation over 3 repeats, us for 128000 grid points (1000 kernel calls of 128 points).

Precision: median (max) relative standard deviation of the timings over all kernels

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| orig | 3.86% (23.9%) | 4.49% (58.7%) | 4.30% (76.2%) | 3.92% (51.0%) | 4.58% (29.1%) | 5.83% (26.4%) |
| ng1 | 3.30% (20.9%) | 3.75% (17.9%) | 3.93% (19.3%) | 3.89% (19.3%) | 4.06% (19.9%) | 6.42% (30.8%) |
| ng_alg | 3.14% (16.6%) | 2.84% (12.8%) | 3.45% (16.5%) | 4.26% (32.1%) | 3.83% (14.8%) | 5.68% (31.3%) |
| ng_untiled | 3.38% (16.8%) | 3.64% (15.6%) | 3.53% (13.9%) | 4.39% (27.1%) | 4.32% (16.7%) | 4.62% (27.0%) |
| ng | 3.22% (32.2%) | 3.16% (21.0%) | 2.68% (38.1%) | 3.18% (23.0%) | 3.11% (18.7%) | 3.39% (36.9%) |

### ng1 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.55 [0.95 .. 3.00] | 1.51 [0.95 .. 3.22] | 1.40 [0.93 .. 3.16] | 1.65 [0.87 .. 3.63] | 1.56 [0.89 .. 3.13] | 1.46 [0.92 .. 2.76] |
| VRR same-center | 1.00 [0.90 .. 1.16] | 1.00 [0.90 .. 1.09] | 0.99 [0.88 .. 1.11] | 1.02 [0.82 .. 1.21] | 1.00 [0.89 .. 1.09] | 1.01 [0.91 .. 1.19] |
| HRR | 1.17 [0.95 .. 1.57] | 1.22 [0.96 .. 1.63] | 1.18 [0.95 .. 1.56] | 1.26 [1.09 .. 1.72] | 1.27 [1.02 .. 1.76] | 1.23 [0.91 .. 1.58] |
| HRR same-center | 1.00 [0.89 .. 1.06] | 1.01 [0.92 .. 1.06] | 1.03 [0.91 .. 1.19] | 1.01 [0.90 .. 1.12] | 0.99 [0.90 .. 1.07] | 0.97 [0.79 .. 1.07] |
| all | 1.18 [0.89 .. 3.00] | 1.18 [0.90 .. 3.22] | 1.15 [0.88 .. 3.16] | 1.23 [0.82 .. 3.63] | 1.20 [0.89 .. 3.13] | 1.16 [0.79 .. 2.76] |

#### ng1 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.07 | 1.06 | 1.41 | 1.79 | 1.55 | 1.53 | 1.66 | 1.73 |
| VRR | double n=2 |  | 1.09 | 1.03 | 1.35 | 1.61 | 1.52 | 1.57 | 1.61 | 1.72 |
| VRR | double n=10 |  | 0.94 | 1.01 | 1.24 | 1.41 | 1.36 | 1.48 | 1.47 | 1.66 |
| VRR | float n=1 |  | 1.11 | 0.99 | 1.27 | 1.76 | 1.69 | 1.68 | 1.79 | 2.09 |
| VRR | float n=2 |  | 1.11 | 1.00 | 1.23 | 1.61 | 1.58 | 1.59 | 1.71 | 1.95 |
| VRR | float n=10 |  | 1.11 | 1.03 | 1.19 | 1.48 | 1.53 | 1.43 | 1.59 | 1.74 |
| VRR same-center | double n=1 |  | 0.97 | 0.93 | 0.96 | 1.03 | 1.05 | 1.00 | 1.02 | 0.99 |
| VRR same-center | double n=2 |  | 1.03 | 0.99 | 1.04 | 0.99 | 1.01 | 1.01 | 1.00 | 0.98 |
| VRR same-center | double n=10 |  | 0.97 | 1.02 | 1.02 | 1.01 | 0.98 | 1.00 | 0.99 | 0.98 |
| VRR same-center | float n=1 |  | 1.02 | 0.96 | 1.00 | 1.06 | 1.02 | 1.07 | 1.01 | 1.00 |
| VRR same-center | float n=2 |  | 0.99 | 0.99 | 0.97 | 1.00 | 0.98 | 0.99 | 1.00 | 1.01 |
| VRR same-center | float n=10 |  | 0.99 | 1.00 | 1.03 | 1.04 | 0.98 | 1.00 | 1.02 | 1.01 |
| HRR | double n=1 |  |  | 1.10 | 1.00 | 1.45 | 1.38 | 1.16 | 1.08 | 1.09 |
| HRR | double n=2 |  |  | 1.18 | 1.00 | 1.49 | 1.39 | 1.21 | 1.16 | 1.15 |
| HRR | double n=10 |  |  | 0.95 | 0.99 | 1.37 | 1.24 | 1.17 | 1.17 | 1.20 |
| HRR | float n=1 |  |  | 1.18 | 1.12 | 1.59 | 1.38 | 1.24 | 1.21 | 1.17 |
| HRR | float n=2 |  |  | 1.12 | 1.02 | 1.60 | 1.34 | 1.28 | 1.24 | 1.23 |
| HRR | float n=10 |  |  | 0.92 | 0.94 | 1.44 | 1.32 | 1.27 | 1.21 | 1.25 |
| HRR same-center | double n=1 |  |  | 1.02 | 1.01 | 0.99 | 1.04 | 1.02 | 0.99 | 0.97 |
| HRR same-center | double n=2 |  |  | 1.01 | 1.04 | 0.98 | 1.04 | 1.02 | 1.01 | 0.99 |
| HRR same-center | double n=10 |  |  | 1.07 | 1.00 | 1.04 | 1.01 | 1.01 | 1.03 | 1.06 |
| HRR same-center | float n=1 |  |  | 1.07 | 1.07 | 1.00 | 0.98 | 0.98 | 1.04 | 0.99 |
| HRR same-center | float n=2 |  |  | 1.04 | 1.01 | 0.99 | 0.99 | 0.98 | 1.01 | 0.99 |
| HRR same-center | float n=10 |  |  | 1.07 | 1.04 | 1.05 | 0.93 | 0.88 | 0.96 | 0.98 |

### ng_alg vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.81 [1.00 .. 3.26] | 1.85 [1.01 .. 4.27] | 1.73 [0.93 .. 4.67] | 2.03 [1.08 .. 5.01] | 1.98 [1.05 .. 4.65] | 1.81 [0.94 .. 4.47] |
| VRR same-center | 1.03 [0.86 .. 1.45] | 1.03 [0.89 .. 1.50] | 1.01 [0.84 .. 1.34] | 1.05 [0.93 .. 1.60] | 1.03 [0.92 .. 1.61] | 1.01 [0.87 .. 1.54] |
| HRR | 1.29 [0.97 .. 1.72] | 1.44 [1.06 .. 1.92] | 1.46 [0.95 .. 1.87] | 1.44 [1.09 .. 1.85] | 1.55 [1.07 .. 1.96] | 1.56 [0.86 .. 1.87] |
| HRR same-center | 1.05 [0.98 .. 1.13] | 1.07 [0.98 .. 1.23] | 1.10 [0.97 .. 1.45] | 1.10 [0.98 .. 1.34] | 1.09 [0.93 .. 1.40] | 1.05 [0.85 .. 1.46] |
| all | 1.28 [0.86 .. 3.26] | 1.32 [0.89 .. 4.27] | 1.30 [0.84 .. 4.67] | 1.38 [0.93 .. 5.01] | 1.37 [0.92 .. 4.65] | 1.32 [0.85 .. 4.47] |

#### ng_alg vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.07 | 1.07 | 1.55 | 1.94 | 1.83 | 1.85 | 1.99 | 2.22 |
| VRR | double n=2 |  | 1.09 | 1.07 | 1.47 | 1.95 | 1.83 | 2.04 | 2.01 | 2.36 |
| VRR | double n=10 |  | 0.94 | 1.11 | 1.34 | 1.84 | 1.59 | 1.89 | 1.85 | 2.34 |
| VRR | float n=1 |  | 1.13 | 1.14 | 1.40 | 1.94 | 2.09 | 2.08 | 2.37 | 2.83 |
| VRR | float n=2 |  | 1.10 | 1.12 | 1.30 | 1.87 | 1.98 | 2.07 | 2.36 | 2.78 |
| VRR | float n=10 |  | 1.09 | 0.99 | 1.17 | 1.77 | 1.91 | 1.84 | 2.13 | 2.52 |
| VRR same-center | double n=1 |  | 1.01 | 0.99 | 0.98 | 1.02 | 1.03 | 1.04 | 1.01 | 1.10 |
| VRR same-center | double n=2 |  | 1.02 | 1.00 | 1.05 | 0.99 | 1.02 | 1.00 | 1.00 | 1.10 |
| VRR same-center | double n=10 |  | 0.98 | 1.02 | 1.01 | 0.99 | 0.97 | 1.00 | 0.98 | 1.07 |
| VRR same-center | float n=1 |  | 1.01 | 1.00 | 1.04 | 1.07 | 1.05 | 1.06 | 1.01 | 1.10 |
| VRR same-center | float n=2 |  | 1.03 | 1.03 | 1.01 | 1.02 | 1.00 | 0.98 | 1.00 | 1.12 |
| VRR same-center | float n=10 |  | 1.10 | 1.00 | 1.03 | 0.96 | 0.97 | 0.95 | 0.98 | 1.10 |
| HRR | double n=1 |  |  | 1.16 | 1.12 | 1.58 | 1.54 | 1.29 | 1.24 | 1.17 |
| HRR | double n=2 |  |  | 1.20 | 1.11 | 1.78 | 1.71 | 1.45 | 1.40 | 1.33 |
| HRR | double n=10 |  |  | 0.95 | 1.01 | 1.69 | 1.64 | 1.41 | 1.48 | 1.54 |
| HRR | float n=1 |  |  | 1.27 | 1.12 | 1.77 | 1.62 | 1.48 | 1.40 | 1.36 |
| HRR | float n=2 |  |  | 1.14 | 1.14 | 1.83 | 1.70 | 1.60 | 1.54 | 1.53 |
| HRR | float n=10 |  |  | 0.91 | 0.93 | 1.73 | 1.72 | 1.68 | 1.61 | 1.63 |
| HRR same-center | double n=1 |  |  | 1.00 | 1.09 | 1.05 | 1.06 | 1.02 | 1.02 | 1.10 |
| HRR same-center | double n=2 |  |  | 1.02 | 1.08 | 1.02 | 1.05 | 1.01 | 1.03 | 1.17 |
| HRR same-center | double n=10 |  |  | 1.10 | 1.00 | 1.04 | 1.02 | 1.05 | 1.03 | 1.33 |
| HRR same-center | float n=1 |  |  | 1.10 | 1.03 | 1.07 | 1.08 | 1.04 | 1.03 | 1.27 |
| HRR same-center | float n=2 |  |  | 1.05 | 1.01 | 1.05 | 1.02 | 1.02 | 1.00 | 1.33 |
| HRR same-center | float n=10 |  |  | 1.01 | 1.01 | 1.04 | 0.90 | 0.97 | 0.97 | 1.34 |

### ng_untiled vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.29 [0.91 .. 6.40] | 2.18 [0.88 .. 6.66] | 2.01 [1.01 .. 5.93] | 2.30 [0.87 .. 7.62] | 2.19 [0.86 .. 6.36] | 2.03 [1.01 .. 4.75] |
| VRR same-center | 1.06 [0.86 .. 2.14] | 1.04 [0.89 .. 1.90] | 1.02 [0.85 .. 1.61] | 1.08 [0.92 .. 2.34] | 1.04 [0.92 .. 2.17] | 1.05 [0.88 .. 2.05] |
| HRR | 1.31 [0.94 .. 1.72] | 1.43 [0.87 .. 1.79] | 1.56 [0.93 .. 1.92] | 1.42 [0.92 .. 1.83] | 1.54 [0.87 .. 2.03] | 1.62 [0.96 .. 2.08] |
| HRR same-center | 1.08 [0.99 .. 1.29] | 1.09 [0.99 .. 1.40] | 1.13 [0.96 .. 1.62] | 1.15 [0.93 .. 1.67] | 1.15 [0.90 .. 1.81] | 1.15 [0.91 .. 1.95] |
| all | 1.40 [0.86 .. 6.40] | 1.40 [0.87 .. 6.66] | 1.39 [0.85 .. 5.93] | 1.45 [0.87 .. 7.62] | 1.44 [0.86 .. 6.36] | 1.42 [0.88 .. 4.75] |

#### ng_untiled vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 0.99 | 0.93 | 1.55 | 2.17 | 2.17 | 2.45 | 2.97 | 3.54 |
| VRR | double n=2 |  | 1.03 | 0.90 | 1.39 | 2.09 | 2.11 | 2.40 | 2.73 | 3.34 |
| VRR | double n=10 |  | 1.01 | 1.10 | 1.46 | 2.02 | 1.87 | 2.11 | 2.30 | 2.95 |
| VRR | float n=1 |  | 1.08 | 0.93 | 1.27 | 2.09 | 2.28 | 2.40 | 3.07 | 3.77 |
| VRR | float n=2 |  | 1.03 | 0.91 | 1.21 | 1.99 | 2.20 | 2.31 | 2.98 | 3.48 |
| VRR | float n=10 |  | 1.11 | 1.07 | 1.23 | 1.93 | 2.22 | 2.03 | 2.50 | 2.91 |
| VRR same-center | double n=1 |  | 1.00 | 0.99 | 1.01 | 1.03 | 1.04 | 1.04 | 1.01 | 1.21 |
| VRR same-center | double n=2 |  | 1.02 | 1.01 | 1.05 | 0.99 | 1.02 | 1.01 | 1.00 | 1.16 |
| VRR same-center | double n=10 |  | 1.01 | 1.04 | 1.01 | 0.99 | 0.98 | 1.01 | 0.99 | 1.12 |
| VRR same-center | float n=1 |  | 1.02 | 1.06 | 1.06 | 1.07 | 1.06 | 1.06 | 1.01 | 1.20 |
| VRR same-center | float n=2 |  | 1.03 | 1.03 | 1.00 | 1.02 | 1.00 | 0.97 | 1.01 | 1.20 |
| VRR same-center | float n=10 |  | 1.17 | 1.10 | 1.11 | 0.99 | 1.00 | 0.96 | 1.00 | 1.18 |
| HRR | double n=1 |  |  | 0.97 | 0.94 | 1.51 | 1.40 | 1.35 | 1.36 | 1.28 |
| HRR | double n=2 |  |  | 0.94 | 0.90 | 1.61 | 1.58 | 1.50 | 1.52 | 1.45 |
| HRR | double n=10 |  |  | 0.93 | 1.11 | 1.74 | 1.80 | 1.58 | 1.58 | 1.61 |
| HRR | float n=1 |  |  | 0.92 | 0.99 | 1.72 | 1.46 | 1.50 | 1.50 | 1.39 |
| HRR | float n=2 |  |  | 0.87 | 0.93 | 1.76 | 1.63 | 1.64 | 1.65 | 1.58 |
| HRR | float n=10 |  |  | 1.05 | 0.96 | 1.80 | 1.89 | 1.78 | 1.64 | 1.61 |
| HRR same-center | double n=1 |  |  | 1.00 | 1.07 | 1.06 | 1.05 | 1.02 | 1.02 | 1.20 |
| HRR same-center | double n=2 |  |  | 1.01 | 1.08 | 1.04 | 1.05 | 1.01 | 1.03 | 1.28 |
| HRR same-center | double n=10 |  |  | 1.11 | 1.02 | 1.05 | 1.03 | 1.01 | 1.04 | 1.47 |
| HRR same-center | float n=1 |  |  | 1.09 | 1.04 | 1.08 | 1.08 | 1.04 | 1.02 | 1.51 |
| HRR same-center | float n=2 |  |  | 1.03 | 1.01 | 1.05 | 1.03 | 1.02 | 1.00 | 1.65 |
| HRR same-center | float n=10 |  |  | 1.12 | 1.05 | 1.06 | 0.94 | 0.99 | 0.98 | 1.78 |

### ng vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.27 [0.87 .. 6.33] | 2.16 [0.89 .. 6.44] | 2.28 [0.98 .. 7.69] | 2.28 [0.87 .. 8.12] | 2.19 [0.85 .. 6.18] | 2.32 [1.02 .. 6.53] |
| VRR same-center | 1.05 [0.85 .. 2.18] | 1.03 [0.88 .. 1.88] | 1.62 [0.96 .. 3.13] | 1.07 [0.91 .. 2.39] | 1.03 [0.91 .. 2.15] | 1.30 [0.87 .. 2.12] |
| HRR | 1.73 [1.20 .. 2.17] | 1.92 [1.21 .. 2.33] | 2.16 [1.11 .. 2.90] | 1.82 [1.26 .. 2.15] | 1.95 [1.12 .. 2.38] | 2.06 [0.91 .. 2.84] |
| HRR same-center | 1.19 [1.00 .. 1.55] | 1.22 [1.02 .. 1.46] | 1.37 [0.91 .. 1.97] | 1.22 [0.99 .. 1.60] | 1.28 [1.02 .. 1.77] | 1.31 [1.02 .. 1.90] |
| all | 1.50 [0.85 .. 6.33] | 1.51 [0.88 .. 6.44] | 1.84 [0.91 .. 7.69] | 1.53 [0.87 .. 8.12] | 1.53 [0.85 .. 6.18] | 1.70 [0.87 .. 6.53] |

#### ng vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.03 | 0.91 | 1.55 | 2.14 | 2.15 | 2.39 | 2.98 | 3.54 |
| VRR | double n=2 |  | 1.04 | 0.89 | 1.38 | 2.08 | 2.09 | 2.34 | 2.72 | 3.30 |
| VRR | double n=10 |  | 1.00 | 1.14 | 1.27 | 2.06 | 2.29 | 2.66 | 2.79 | 3.47 |
| VRR | float n=1 |  | 1.06 | 0.92 | 1.24 | 2.14 | 2.23 | 2.37 | 3.01 | 3.82 |
| VRR | float n=2 |  | 1.03 | 0.90 | 1.21 | 2.00 | 2.19 | 2.30 | 2.95 | 3.53 |
| VRR | float n=10 |  | 1.10 | 1.08 | 1.27 | 1.99 | 2.53 | 2.54 | 2.95 | 3.57 |
| VRR same-center | double n=1 |  | 1.00 | 0.98 | 0.96 | 1.05 | 1.05 | 1.02 | 1.01 | 1.20 |
| VRR same-center | double n=2 |  | 0.99 | 1.01 | 1.01 | 1.02 | 1.02 | 1.01 | 0.99 | 1.13 |
| VRR same-center | double n=10 |  | 1.10 | 1.05 | 1.01 | 1.10 | 1.55 | 1.95 | 2.04 | 2.25 |
| VRR same-center | float n=1 |  | 1.01 | 1.03 | 1.03 | 1.09 | 1.01 | 1.08 | 1.00 | 1.19 |
| VRR same-center | float n=2 |  | 1.03 | 1.05 | 0.99 | 0.99 | 0.99 | 0.99 | 1.00 | 1.17 |
| VRR same-center | float n=10 |  | 1.21 | 1.12 | 1.04 | 0.98 | 1.06 | 1.32 | 1.50 | 1.79 |
| HRR | double n=1 |  |  | 1.49 | 1.36 | 1.99 | 1.96 | 1.75 | 1.73 | 1.63 |
| HRR | double n=2 |  |  | 1.40 | 1.24 | 2.19 | 2.19 | 2.03 | 1.97 | 1.86 |
| HRR | double n=10 |  |  | 1.15 | 1.14 | 1.95 | 2.51 | 2.50 | 2.34 | 2.30 |
| HRR | float n=1 |  |  | 1.38 | 1.42 | 2.04 | 1.83 | 1.87 | 1.79 | 1.90 |
| HRR | float n=2 |  |  | 1.25 | 1.26 | 2.12 | 2.01 | 2.11 | 2.01 | 2.03 |
| HRR | float n=10 |  |  | 1.06 | 0.93 | 1.80 | 2.16 | 2.30 | 2.33 | 2.45 |
| HRR same-center | double n=1 |  |  | 1.01 | 1.55 | 1.38 | 1.13 | 1.07 | 1.13 | 1.22 |
| HRR same-center | double n=2 |  |  | 1.02 | 1.46 | 1.21 | 1.12 | 1.14 | 1.21 | 1.34 |
| HRR same-center | double n=10 |  |  | 0.91 | 1.11 | 1.08 | 1.18 | 1.32 | 1.47 | 1.82 |
| HRR same-center | float n=1 |  |  | 1.06 | 1.07 | 1.33 | 1.14 | 1.10 | 1.20 | 1.41 |
| HRR same-center | float n=2 |  |  | 1.08 | 1.15 | 1.21 | 1.15 | 1.13 | 1.29 | 1.58 |
| HRR same-center | float n=10 |  |  | 1.12 | 1.53 | 1.05 | 1.06 | 1.17 | 1.28 | 1.74 |

### Accuracy: max over kernels of max|err| / max|ref| (long double reference, one batch)

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| orig | 1.1e-15 (HRR_F_G) | 1.5e-14 (HRR_F_H) | 3.4e-07 (HRR_P_G) | 8.1e-06 (HRR_F_G) |
| ng1 | 8.8e-16 (HRR_D_H) | 1.4e-14 (HRR_F_G) | 3.9e-07 (HRR_G_F) | 8.0e-06 (HRR_F_G) |
| ng_alg | 5.1e-16 (VRR_D_F) | 8.7e-15 (HRR_F_G) | 2.6e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |
| ng_untiled | 6.2e-16 (HRR_D_H) | 8.7e-15 (HRR_F_G) | 4.7e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |
| ng | 7.4e-16 (VRR_D_D) | 8.7e-15 (HRR_F_G) | 4.7e-07 (HRR_D_F) | 7.6e-06 (HRR_F_G) |

Kernels more than 10x less accurate than orig (and above 1e-14 double / 1e-6 float): none

### Fastest variant per kernel (time relative to orig; ties within 3% listed)

| kernel | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | ng (1.49x) | ng (1.40x) | ng (1.15x) | ng (1.38x) | ng (1.25x) | ng, ng_untiled (1.06x) |
| HRR_D_P | ng (1.41x) | ng (1.28x) | ng_untiled, ng (1.13x) | ng (1.59x) | ng (1.43x) | ng_alg, orig (1.01x) |
| HRR_P_D | ng (1.32x) | ng (1.21x) | ng (1.17x) | ng (1.26x) | ng (1.12x) | orig, ng1 (1.00x) |
| HRR_D_D | ng (1.79x) | ng (2.17x) | ng (1.88x) | ng (2.02x) | ng (2.13x) | ng (1.88x) |
| HRR_F_P | ng (2.03x) | ng (2.09x) | ng (1.91x) | ng (2.15x) | ng (2.27x) | ng_untiled, ng, ng_alg (1.92x) |
| HRR_P_F | ng (2.17x) | ng (2.33x) | ng (2.07x) | ng (1.95x) | ng (1.97x) | ng_untiled (1.71x) |
| HRR_D_F | ng (1.91x) | ng (2.25x) | ng (2.68x) | ng, ng_alg (1.68x) | ng (1.93x) | ng (2.05x) |
| HRR_F_D | ng (1.97x) | ng (2.23x) | ng (2.86x) | ng, ng_alg (1.53x) | ng (1.76x) | ng (2.02x) |
| HRR_G_P | ng (1.93x) | ng (2.13x) | ng (2.14x) | ng (2.12x) | ng (2.25x) | ng (2.28x) |
| HRR_P_G | ng (2.03x) | ng (2.15x) | ng (2.40x) | ng (2.03x) | ng (2.14x) | ng (2.30x) |
| HRR_D_G | ng (1.84x) | ng (2.22x) | ng (2.82x) | ng (2.02x) | ng (2.30x) | ng (2.68x) |
| HRR_F_F | ng (1.45x) | ng (1.76x) | ng (2.00x) | ng (1.49x) | ng (1.71x) | ng (1.63x) |
| HRR_G_D | ng (1.94x) | ng (2.10x) | ng (2.50x) | ng (1.74x) | ng (2.06x) | ng (2.40x) |
| HRR_H_P | ng (1.61x) | ng (1.84x) | ng (2.47x) | ng (2.14x) | ng (2.38x) | ng (2.52x) |
| HRR_P_H | ng (1.99x) | ng (2.25x) | ng (2.80x) | ng (2.06x) | ng (2.20x) | ng (2.40x) |
| HRR_D_H | ng (1.87x) | ng (2.02x) | ng (2.47x) | ng (1.89x) | ng (2.10x) | ng (2.30x) |
| HRR_F_G | ng (1.79x) | ng (2.02x) | ng (2.68x) | ng (1.77x) | ng (1.91x) | ng (2.39x) |
| HRR_G_F | ng (1.46x) | ng (1.78x) | ng (2.07x) | ng (1.45x) | ng (1.82x) | ng (2.18x) |
| HRR_H_D | ng (1.80x) | ng (2.08x) | ng (2.31x) | ng (1.81x) | ng (1.97x) | ng (2.10x) |
| HRR_I_P | ng (1.60x) | ng (1.91x) | ng (2.28x) | ng (1.94x) | ng (2.09x) | ng (2.40x) |
| HRR_P_I | ng (1.89x) | ng (2.01x) | ng (2.27x) | ng (1.94x) | ng (2.22x) | ng (2.63x) |
| HRR_D_I | ng (1.86x) | ng (1.98x) | ng (2.19x) | ng (1.95x) | ng (2.04x) | ng (2.31x) |
| HRR_F_H | ng (1.20x) | ng (1.55x) | ng (2.54x) | ng (1.84x) | ng (1.97x) | ng (2.66x) |
| HRR_G_G | ng (1.42x) | ng (1.70x) | ng (2.21x) | ng (1.94x) | ng (2.07x) | ng (2.84x) |
| HRR_H_F | ng (1.63x) | ng (1.99x) | ng (2.90x) | ng (1.75x) | ng (1.92x) | ng (2.76x) |
| HRR_I_D | ng (1.90x) | ng (2.09x) | ng (2.24x) | ng (1.96x) | ng (2.18x) | ng (2.45x) |
| HRR_J_P | ng (1.63x) | ng (1.83x) | ng (2.06x) | ng (2.01x) | ng (2.01x) | ng (2.03x) |
| HRR_P_J | ng (1.90x) | ng (1.95x) | ng (2.06x) | ng (1.88x) | ng (2.04x) | ng (2.21x) |
| HRR_P_P_SAMECENTER | ng1, ng, orig, ng_untiled, ng_alg (1.02x) | ng_alg, ng, ng_untiled, ng1, orig (1.02x) | ng_untiled, ng_alg (1.11x) | ng_alg, ng_untiled, ng1 (1.10x) | ng, ng_alg (1.08x) | ng, ng_untiled (1.12x) |
| HRR_D_P_SAMECENTER | ng (1.55x) | ng (1.46x) | ng (1.13x) | ng1, ng_untiled (1.09x) | ng (1.11x) | ng (1.52x) |
| HRR_P_D_SAMECENTER | ng (1.55x) | ng (1.46x) | ng (1.10x) | ng (1.13x) | ng (1.18x) | ng (1.53x) |
| HRR_D_D_SAMECENTER | ng (1.33x) | ng (1.16x) | ng, ng_untiled (1.09x) | ng (1.21x) | ng (1.21x) | ng, ng_untiled, ng_alg (1.09x) |
| HRR_F_P_SAMECENTER | ng (1.43x) | ng (1.24x) | ng1, ng (1.08x) | ng (1.40x) | ng (1.21x) | ng1, ng_untiled, ng_alg (1.07x) |
| HRR_P_F_SAMECENTER | ng (1.39x) | ng (1.24x) | ng (1.07x) | ng (1.38x) | ng (1.20x) | ng1, ng_untiled, ng, ng_alg (1.04x) |
| HRR_D_F_SAMECENTER | ng, ng_untiled, ng_alg (1.05x) | ng (1.08x) | ng (1.15x) | ng (1.20x) | ng (1.15x) | ng (1.10x) |
| HRR_F_D_SAMECENTER | ng_alg, ng1, ng_untiled, ng (1.07x) | ng (1.12x) | ng (1.20x) | ng (1.21x) | ng (1.22x) | ng (1.07x) |
| HRR_G_P_SAMECENTER | ng (1.26x) | ng (1.19x) | ng (1.19x) | ng_untiled, ng, ng_alg (1.04x) | ng (1.09x) | ng, orig (1.03x) |
| HRR_P_G_SAMECENTER | ng (1.15x) | ng (1.08x) | ng (1.17x) | ng (1.12x) | ng (1.15x) | ng, ng1 (1.05x) |
| HRR_D_G_SAMECENTER | ng (1.13x) | ng (1.15x) | ng (1.40x) | ng, ng_alg, ng_untiled (1.06x) | ng (1.10x) | ng (1.12x) |
| HRR_F_F_SAMECENTER | ng_alg, orig, ng, ng1, ng_untiled (1.01x) | ng (1.14x) | ng (1.31x) | orig, ng, ng_untiled, ng_alg, ng1 (1.00x) | ng, orig (1.02x) | ng (1.07x) |
| HRR_G_D_SAMECENTER | ng, orig, ng1, ng_untiled (1.02x) | ng (1.09x) | ng (1.21x) | ng (1.15x) | ng (1.18x) | ng (1.17x) |
| HRR_H_P_SAMECENTER | ng, ng_alg, ng_untiled (1.08x) | ng (1.20x) | ng (1.33x) | ng (1.15x) | ng (1.15x) | ng (1.27x) |
| HRR_P_H_SAMECENTER | ng (1.12x) | ng (1.13x) | ng (1.33x) | ng (1.15x) | ng (1.21x) | ng (1.24x) |
| HRR_D_H_SAMECENTER | ng (1.14x) | ng (1.23x) | ng (1.48x) | ng (1.09x) | ng (1.17x) | ng (1.20x) |
| HRR_F_G_SAMECENTER | ng (1.10x) | ng (1.18x) | ng (1.46x) | ng (1.08x) | ng (1.21x) | ng (1.27x) |
| HRR_G_F_SAMECENTER | ng (1.07x) | ng (1.11x) | ng (1.24x) | ng (1.10x) | ng (1.23x) | ng (1.31x) |
| HRR_H_D_SAMECENTER | ng (1.05x) | ng (1.13x) | ng (1.54x) | ng (1.17x) | ng (1.28x) | ng (1.31x) |
| HRR_I_P_SAMECENTER | ng (1.19x) | ng (1.26x) | ng (1.51x) | ng (1.38x) | ng (1.39x) | ng (1.28x) |
| HRR_P_I_SAMECENTER | ng (1.26x) | ng (1.36x) | ng (1.63x) | ng (1.43x) | ng (1.52x) | ng (1.35x) |
| HRR_D_I_SAMECENTER | ng, ng_untiled (1.19x) | ng (1.29x) | ng (1.84x) | ng_untiled (1.56x) | ng_untiled (1.73x) | ng_untiled (1.95x) |
| HRR_F_H_SAMECENTER | ng (1.18x) | ng (1.27x) | ng (1.66x) | ng_untiled (1.43x) | ng_untiled (1.61x) | ng_untiled (1.74x) |
| HRR_G_G_SAMECENTER | ng, ng_untiled (1.15x) | ng, ng_untiled (1.28x) | ng (1.75x) | ng_untiled (1.41x) | ng_untiled (1.55x) | ng_untiled (1.78x) |
| HRR_H_F_SAMECENTER | ng, ng_untiled (1.23x) | ng (1.30x) | ng (1.67x) | ng_untiled (1.42x) | ng_untiled (1.59x) | ng_untiled, ng (1.68x) |
| HRR_I_D_SAMECENTER | ng_untiled (1.25x) | ng, ng_untiled (1.34x) | ng (1.96x) | ng_untiled (1.46x) | ng_untiled (1.58x) | ng_untiled, ng (1.70x) |
| HRR_J_P_SAMECENTER | ng_untiled, ng (1.29x) | ng (1.44x) | ng (1.95x) | ng_untiled (1.67x) | ng_untiled, ng (1.81x) | ng (1.90x) |
| HRR_P_J_SAMECENTER | ng (1.34x) | ng (1.46x) | ng (1.97x) | ng_untiled (1.62x) | ng_untiled (1.72x) | ng_untiled (1.81x) |
| VRR_P_S | ng1, ng_alg (1.08x) | ng_alg, ng1 (1.10x) | ng_untiled, orig (1.01x) | ng_alg, ng1 (1.12x) | ng1, ng_alg (1.11x) | ng1, ng_untiled, ng (1.18x) |
| VRR_S_P | ng_alg, ng1, ng (1.07x) | ng1, ng_alg (1.09x) | ng, ng_untiled, orig (1.02x) | ng_alg, ng_untiled, ng1 (1.15x) | ng1, ng_alg (1.12x) | ng_untiled, ng, ng_alg, ng1 (1.06x) |
| VRR_D_S | ng_alg, orig (1.02x) | ng_alg (1.04x) | ng_alg (1.12x) | ng_alg (1.11x) | ng_alg (1.05x) | ng, ng1, ng_untiled, ng_alg, orig (1.02x) |
| VRR_P_P | ng1, ng_alg (1.24x) | ng_alg, ng1 (1.17x) | ng (1.34x) | ng_alg, ng1 (1.23x) | ng_alg (1.24x) | ng, ng_untiled (1.13x) |
| VRR_S_D | ng1, ng_alg, orig (1.02x) | ng_alg, orig, ng1 (1.01x) | ng_alg (1.07x) | ng_alg (1.08x) | ng_alg (1.07x) | ng, ng_untiled, ng1 (1.10x) |
| VRR_D_P | ng, ng_untiled, ng_alg (2.64x) | ng_alg (2.30x) | ng_untiled (1.87x) | ng_alg (1.70x) | ng_alg (1.61x) | ng, ng1 (1.36x) |
| VRR_F_S | ng, ng_untiled, ng_alg (1.16x) | ng_alg (1.13x) | ng_alg (1.41x) | ng_alg, ng_untiled, ng (1.16x) | ng_alg (1.09x) | ng, ng_untiled (1.20x) |
| VRR_P_D | ng_alg, ng_untiled, ng1 (1.73x) | ng1, ng_alg (1.57x) | ng_untiled (1.56x) | ng1, ng_alg (1.62x) | ng1 (1.51x) | ng1 (1.43x) |
| VRR_S_F | ng_alg, ng, ng_untiled (1.13x) | ng_alg, ng_untiled, ng (1.14x) | ng, ng_untiled (1.24x) | ng_alg (1.22x) | ng_alg (1.13x) | ng (1.17x) |
| VRR_D_D | ng_untiled (3.37x) | ng_untiled, ng (2.72x) | ng (2.52x) | ng (3.24x) | ng (2.57x) | ng (2.65x) |
| VRR_F_P | ng_untiled, ng (3.28x) | ng, ng_untiled (2.91x) | ng_untiled, ng (2.46x) | ng_untiled, ng (3.46x) | ng, ng_untiled (3.27x) | ng, ng_untiled (2.93x) |
| VRR_G_S | ng (1.37x) | ng_untiled, ng, ng_alg (1.56x) | ng, ng_untiled, ng_alg (1.76x) | ng_alg, ng_untiled, ng (1.33x) | ng_untiled, ng, ng_alg (1.35x) | ng, ng_untiled (1.38x) |
| VRR_P_F | ng_untiled, ng (2.45x) | ng, ng_untiled (2.18x) | ng_untiled (1.94x) | ng_untiled, ng (2.34x) | ng_alg (2.14x) | ng_alg (2.19x) |
| VRR_S_G | ng, ng_untiled, ng_alg (1.35x) | ng, ng_untiled, ng_alg (1.50x) | ng, ng_alg (1.82x) | ng_alg, ng, ng_untiled (1.31x) | ng, ng_untiled, ng_alg (1.40x) | ng, ng_untiled (1.43x) |
| VRR_D_F | ng_untiled (2.19x) | ng_untiled (2.00x) | ng (2.50x) | ng, ng_alg (2.29x) | ng (2.01x) | ng (2.63x) |
| VRR_F_D | ng_untiled, ng (3.17x) | ng_untiled, ng (2.75x) | ng (3.64x) | ng_untiled (3.45x) | ng_untiled (3.04x) | ng (3.56x) |
| VRR_G_P | ng_untiled, ng (3.96x) | ng_untiled, ng (3.59x) | ng (3.38x) | ng_untiled, ng (3.80x) | ng, ng_untiled (3.63x) | ng_untiled (3.32x) |
| VRR_H_S | ng, ng_alg, ng_untiled (1.40x) | ng_alg, ng_untiled, ng (1.51x) | ng_untiled (1.59x) | ng, ng_alg, ng_untiled (1.38x) | ng_alg, ng_untiled, ng (1.52x) | ng_alg, ng_untiled (1.70x) |
| VRR_P_G | ng (1.97x) | ng, ng_untiled (1.96x) | ng (2.31x) | ng_untiled, ng_alg, ng (2.20x) | ng_untiled (2.16x) | ng (2.64x) |
| VRR_S_H | ng_alg, ng_untiled (1.46x) | ng_alg (1.63x) | ng_alg (1.78x) | ng_untiled, ng, ng_alg (1.62x) | ng_alg, ng_untiled (1.78x) | ng_alg, ng_untiled (2.18x) |
| VRR_D_G | ng_untiled (2.11x) | ng_untiled (1.80x) | ng (2.02x) | ng, ng_untiled (1.83x) | ng_untiled, ng (1.68x) | ng (2.01x) |
| VRR_F_F | ng_untiled, ng (2.87x) | ng_untiled, ng (2.48x) | ng (2.85x) | ng_untiled (2.93x) | ng_untiled, ng (2.58x) | ng (3.03x) |
| VRR_G_D | ng (3.56x) | ng, ng_untiled (3.07x) | ng (3.45x) | ng_untiled (3.52x) | ng, ng_untiled (3.19x) | ng (3.51x) |
| VRR_H_P | ng_untiled, ng (4.15x) | ng_untiled, ng (5.13x) | ng (6.29x) | ng (4.33x) | ng, ng_untiled (4.08x) | ng (4.23x) |
| VRR_I_S | ng, ng_untiled (1.70x) | ng_alg, ng_untiled, ng (1.75x) | ng_alg, ng_untiled (1.90x) | ng_untiled, ng, ng_alg (1.67x) | ng_untiled, ng, ng_alg (1.79x) | ng_untiled, ng (1.81x) |
| VRR_P_H | ng_untiled, ng (2.20x) | ng_untiled, ng (2.09x) | ng (2.47x) | ng_untiled, ng (2.02x) | ng_untiled, ng (2.03x) | ng (2.55x) |
| VRR_S_I | ng_untiled, ng_alg, ng (1.66x) | ng_alg, ng, ng_untiled (1.83x) | ng_untiled, ng (1.76x) | ng_untiled, ng, ng_alg (1.76x) | ng_untiled, ng (1.78x) | ng, ng_untiled (1.67x) |
| VRR_D_H | ng (2.41x) | ng, ng_untiled (2.09x) | ng (2.19x) | ng_untiled (2.27x) | ng_untiled (2.11x) | ng (2.32x) |
| VRR_F_G | ng_untiled (3.15x) | ng_untiled, ng (2.83x) | ng (3.34x) | ng_untiled, ng (3.24x) | ng_untiled, ng (3.12x) | ng (3.57x) |
| VRR_G_F | ng, ng_untiled (4.43x) | ng_untiled, ng (3.58x) | ng (4.54x) | ng_untiled, ng (4.54x) | ng, ng_untiled (4.16x) | ng (5.00x) |
| VRR_H_D | ng, ng_untiled (5.12x) | ng, ng_untiled (4.38x) | ng (4.28x) | ng, ng_untiled (5.00x) | ng, ng_untiled (4.61x) | ng (4.67x) |
| VRR_I_P | ng, ng_untiled (5.01x) | ng_untiled, ng (4.47x) | ng (3.65x) | ng_untiled (5.15x) | ng_untiled (4.99x) | ng (3.89x) |
| VRR_J_S | ng_untiled, ng (1.80x) | ng_untiled, ng (1.79x) | ng (1.64x) | ng_untiled, ng (1.91x) | ng_untiled, ng (1.98x) | ng_untiled (2.03x) |
| VRR_P_I | ng_untiled, ng (2.33x) | ng_untiled, ng (2.23x) | ng (2.35x) | ng (2.64x) | ng (2.58x) | ng (2.32x) |
| VRR_S_J | ng_untiled, ng (1.89x) | ng_untiled, ng (1.92x) | ng_untiled (1.94x) | ng, ng_untiled (1.93x) | ng_untiled, ng (2.01x) | ng_untiled, ng (1.83x) |
| VRR_D_I | ng_untiled, ng (2.58x) | ng (2.44x) | ng (2.57x) | ng, ng_untiled (2.62x) | ng, ng_untiled (2.65x) | ng (2.94x) |
| VRR_F_H | ng_untiled (3.16x) | ng, ng_untiled (2.86x) | ng (2.83x) | ng (3.19x) | ng (2.98x) | ng (3.11x) |
| VRR_G_G | ng, ng_untiled (4.64x) | ng_untiled, ng (4.66x) | ng (5.18x) | ng_untiled, ng (6.47x) | ng_untiled, ng (5.05x) | ng (4.90x) |
| VRR_H_F | ng (5.90x) | ng_untiled (5.33x) | ng (5.24x) | ng (8.12x) | ng_untiled, ng (6.36x) | ng (6.09x) |
| VRR_I_D | ng_untiled, ng (6.40x) | ng_untiled (6.66x) | ng (7.69x) | ng, ng_untiled (6.05x) | ng (5.76x) | ng (6.53x) |
| VRR_J_P | ng_untiled, ng (5.40x) | ng_untiled, ng (4.96x) | ng (4.82x) | ng_untiled (5.35x) | ng_untiled, ng (5.13x) | ng (4.72x) |
| VRR_K_S | ng_untiled, ng (2.18x) | ng_untiled, ng (1.95x) | ng (2.03x) | ng_untiled, ng (2.24x) | ng_untiled, ng (2.14x) | ng_untiled, ng (2.07x) |
| VRR_P_J | ng_untiled (2.86x) | ng_untiled (2.56x) | ng (2.42x) | ng (2.74x) | ng, ng_untiled (2.72x) | ng (2.65x) |
| VRR_S_K | ng, ng_untiled (2.01x) | ng_untiled, ng (1.90x) | ng (2.01x) | ng (2.14x) | ng, ng_untiled (2.07x) | ng (2.05x) |
| VRR_P_S_SAMECENTER | ng_alg, ng_untiled, ng, ng1, orig (1.02x) | ng_untiled, ng_alg, ng1, ng (1.05x) | ng (1.15x) | ng1, ng_untiled, orig, ng_alg, ng (1.01x) | ng1, orig, ng, ng_alg, ng_untiled (1.00x) | ng, ng_untiled (1.26x) |
| VRR_S_P_SAMECENTER | orig, ng, ng_untiled, ng_alg (1.00x) | ng1, ng_alg, orig (1.03x) | ng (1.05x) | ng_untiled, ng1, ng, ng_alg (1.04x) | ng, ng_untiled, ng_alg (1.07x) | ng (1.16x) |
| VRR_D_S_SAMECENTER | orig, ng, ng_untiled, ng_alg (1.00x) | ng_untiled, ng, orig (1.01x) | ng, ng_untiled (1.05x) | ng, ng_untiled, ng_alg (1.03x) | ng, ng_alg, ng_untiled (1.05x) | ng_untiled, ng (1.09x) |
| VRR_P_P_SAMECENTER | orig, ng_untiled, ng_alg, ng (1.00x) | ng1, ng_alg, ng, ng_untiled (1.05x) | ng1, ng_alg, ng_untiled, ng (1.07x) | ng_untiled (1.14x) | ng, ng_alg, ng1, ng_untiled (1.04x) | ng (1.16x) |
| VRR_S_D_SAMECENTER | orig, ng_alg, ng_untiled (1.00x) | ng, ng_untiled, orig, ng_alg (1.01x) | ng, ng_untiled, ng_alg (1.05x) | ng_alg, ng, ng_untiled (1.03x) | ng, ng_untiled, ng_alg (1.05x) | ng, ng_untiled (1.11x) |
| VRR_D_P_SAMECENTER | orig, ng_untiled (1.00x) | ng_alg, ng_untiled, orig, ng1 (1.02x) | ng, ng1 (1.04x) | ng_untiled (1.05x) | orig, ng_untiled, ng_alg (1.00x) | ng_untiled (1.15x) |
| VRR_F_S_SAMECENTER | orig, ng1 (1.00x) | ng_alg, ng_untiled, ng1 (1.12x) | ng_alg, ng_untiled, ng1, ng, orig (1.02x) | ng, ng_untiled, ng_alg, ng1 (1.10x) | ng_alg, ng1, ng, ng_untiled (1.03x) | ng, ng_untiled (1.10x) |
| VRR_P_D_SAMECENTER | ng_untiled, ng_alg, ng (1.04x) | orig, ng_alg, ng_untiled, ng1 (1.00x) | ng1, ng_untiled, orig (1.02x) | ng_alg, ng_untiled (1.07x) | orig, ng_untiled (1.00x) | ng_untiled (1.18x) |
| VRR_S_F_SAMECENTER | ng_untiled, ng_alg (1.06x) | ng_alg, ng_untiled, ng1, ng (1.09x) | ng_untiled, ng, ng_alg, ng1, orig (1.03x) | ng1, ng, ng_alg, ng_untiled (1.07x) | ng_alg, ng, ng_untiled, ng1 (1.05x) | ng, ng_untiled (1.05x) |
| VRR_D_D_SAMECENTER | ng1 (1.06x) | ng_alg, ng_untiled, ng, ng1 (1.07x) | ng (1.26x) | ng1, ng (1.10x) | ng_alg, ng1, ng_untiled, orig (1.02x) | ng_untiled, orig (1.01x) |
| VRR_F_P_SAMECENTER | ng, ng1 (1.07x) | ng1, ng, orig, ng_untiled (1.00x) | ng (1.16x) | ng_alg, ng_untiled (1.14x) | ng_alg, ng_untiled, ng, orig, ng1 (1.02x) | orig, ng1 (1.00x) |
| VRR_G_S_SAMECENTER | ng_untiled, orig, ng, ng_alg (1.01x) | orig, ng (1.00x) | ng, orig, ng_alg, ng_untiled (1.00x) | ng (1.12x) | ng, ng_alg, ng_untiled, ng1, orig (1.03x) | ng1 (1.15x) |
| VRR_P_F_SAMECENTER | ng1, ng, ng_untiled (1.07x) | orig, ng, ng_alg (1.00x) | ng (1.08x) | ng_untiled, ng_alg, ng (1.11x) | ng_alg, ng_untiled (1.05x) | ng_untiled, orig, ng_alg (1.02x) |
| VRR_S_G_SAMECENTER | ng, ng_untiled (1.11x) | ng, ng_untiled, ng_alg (1.05x) | orig, ng, ng1 (1.00x) | ng (1.12x) | ng, ng_untiled, ng_alg, orig, ng1 (1.02x) | ng1 (1.18x) |
| VRR_D_F_SAMECENTER | ng_alg, ng, orig, ng_untiled (1.01x) | ng, ng_untiled, orig, ng_alg, ng1 (1.01x) | ng (2.15x) | ng1, ng_untiled, ng_alg (1.08x) | ng1, ng_alg, ng_untiled (1.03x) | ng (1.25x) |
| VRR_F_D_SAMECENTER | orig, ng_untiled, ng, ng_alg (1.00x) | ng_untiled, orig, ng, ng_alg (1.01x) | ng (2.10x) | ng1 (1.14x) | ng1, ng_untiled, ng_alg, ng, orig (1.03x) | ng, ng_untiled (1.21x) |
| VRR_G_P_SAMECENTER | ng_untiled (1.07x) | ng_alg, orig, ng, ng_untiled (1.00x) | ng (1.70x) | ng_untiled, ng1, ng, ng_alg (1.09x) | ng, ng1, ng_untiled, ng_alg (1.04x) | ng, orig (1.02x) |
| VRR_H_S_SAMECENTER | ng1 (1.16x) | ng1, ng_alg, ng_untiled (1.09x) | ng, ng_untiled, ng_alg, orig (1.03x) | ng_alg, ng_untiled (1.05x) | orig, ng_alg (1.00x) | orig, ng1 (1.00x) |
| VRR_P_G_SAMECENTER | ng (1.07x) | ng_untiled, ng, ng_alg, orig (1.01x) | ng (1.79x) | ng_untiled, ng_alg, ng1 (1.08x) | ng_untiled, ng_alg, ng1, orig, ng (1.01x) | ng_untiled, ng, ng_alg, ng1 (1.03x) |
| VRR_S_H_SAMECENTER | ng, ng1 (1.15x) | ng1, ng, ng_alg (1.09x) | ng1, ng_alg, ng_untiled, orig (1.02x) | orig, ng_untiled (1.00x) | orig (1.00x) | orig, ng1 (1.00x) |
| VRR_D_G_SAMECENTER | ng1, ng_untiled, ng_alg, ng, orig (1.02x) | orig, ng_untiled, ng1 (1.00x) | ng (2.60x) | ng_untiled, ng_alg, ng (1.10x) | orig (1.00x) | ng (1.41x) |
| VRR_F_F_SAMECENTER | orig, ng_untiled, ng (1.00x) | orig, ng1 (1.00x) | ng (2.45x) | ng_alg, ng_untiled, orig, ng1 (1.02x) | ng_untiled, ng, ng_alg (1.07x) | ng (1.52x) |
| VRR_G_D_SAMECENTER | ng, orig (1.02x) | ng, orig, ng_untiled, ng_alg (1.02x) | ng (2.18x) | orig, ng (1.00x) | orig (1.00x) | ng (1.35x) |
| VRR_H_P_SAMECENTER | ng1 (1.03x) | ng1, orig (1.00x) | ng (2.49x) | ng, ng1 (1.12x) | ng1 (1.05x) | ng (1.71x) |
| VRR_I_S_SAMECENTER | ng_alg (1.23x) | ng_alg, ng_untiled, ng (1.13x) | ng (1.12x) | ng_untiled, ng, ng_alg (1.14x) | orig, ng_alg, ng1 (1.00x) | orig (1.00x) |
| VRR_P_H_SAMECENTER | ng1, ng_alg, ng_untiled (1.04x) | ng_untiled, orig, ng_alg, ng (1.01x) | ng (2.51x) | ng1, ng (1.21x) | ng (1.13x) | ng (1.86x) |
| VRR_S_I_SAMECENTER | ng_alg, ng_untiled (1.14x) | ng, ng_untiled, ng1, ng_alg (1.09x) | ng (1.11x) | ng_untiled, ng_alg, ng (1.12x) | orig (1.00x) | orig (1.00x) |
| VRR_D_H_SAMECENTER | ng_alg, ng, ng_untiled (1.06x) | ng_alg, ng, ng_untiled (1.05x) | ng (2.25x) | ng1, ng_alg, ng, ng_untiled (1.04x) | ng, ng1, ng_untiled, orig, ng_alg (1.02x) | ng (1.45x) |
| VRR_F_G_SAMECENTER | ng_alg, ng_untiled, ng (1.05x) | ng1, orig, ng, ng_untiled, ng_alg (1.00x) | ng (2.96x) | ng_untiled, ng_alg, orig (1.02x) | ng_untiled, ng_alg, orig, ng (1.01x) | ng (1.88x) |
| VRR_G_F_SAMECENTER | ng_untiled, ng_alg (1.11x) | ng_untiled, ng_alg (1.12x) | ng (3.13x) | ng1, ng_untiled, ng_alg (1.04x) | ng1, ng_untiled, ng_alg (1.05x) | ng (2.12x) |
| VRR_H_D_SAMECENTER | ng1, ng_alg, ng_untiled, ng (1.04x) | ng_untiled, ng_alg, ng (1.03x) | ng (2.27x) | ng, ng1, ng_untiled, ng_alg (1.07x) | ng, ng_alg, ng_untiled, ng1 (1.05x) | ng (1.54x) |
| VRR_I_P_SAMECENTER | orig, ng_untiled, ng_alg, ng1 (1.00x) | ng_untiled, ng_alg, ng1, orig (1.02x) | ng (1.99x) | ng1 (1.11x) | ng1, orig (1.02x) | ng (1.36x) |
| VRR_J_S_SAMECENTER | ng1, orig (1.02x) | orig, ng1 (1.00x) | ng (1.30x) | orig, ng (1.00x) | ng, orig, ng_untiled (1.00x) | ng (1.35x) |
| VRR_P_I_SAMECENTER | ng (1.07x) | ng_alg, ng, orig, ng_untiled (1.01x) | ng (1.74x) | ng_alg, ng1, ng_untiled (1.06x) | ng1, orig, ng_alg, ng_untiled, ng (1.01x) | ng (1.26x) |
| VRR_S_J_SAMECENTER | ng1 (1.08x) | ng1, orig (1.00x) | ng (1.39x) | orig, ng (1.00x) | ng_untiled, ng_alg, orig, ng (1.02x) | ng (1.26x) |
| VRR_D_I_SAMECENTER | ng_untiled, ng1, orig (1.03x) | orig, ng_untiled, ng_alg, ng1 (1.00x) | ng (2.35x) | orig, ng1, ng_untiled, ng, ng_alg (1.00x) | ng1, orig, ng_untiled, ng_alg, ng (1.02x) | ng (1.99x) |
| VRR_F_H_SAMECENTER | ng1, orig, ng, ng_alg, ng_untiled (1.01x) | orig, ng1, ng_alg, ng_untiled, ng (1.00x) | ng (2.86x) | ng1, ng_alg, ng_untiled (1.04x) | ng1, ng_untiled, ng_alg (1.05x) | ng (2.00x) |
| VRR_G_G_SAMECENTER | ng_untiled, ng, ng_alg, ng1, orig (1.03x) | orig, ng_untiled, ng_alg, ng1 (1.00x) | ng (2.62x) | orig, ng1, ng_alg, ng_untiled, ng (1.00x) | ng1, orig, ng_untiled, ng_alg, ng (1.01x) | ng (1.62x) |
| VRR_H_F_SAMECENTER | ng1, ng, ng_alg, ng_untiled, orig (1.02x) | ng_alg, ng_untiled, orig, ng, ng1 (1.00x) | ng (2.80x) | ng1, ng_untiled, orig, ng_alg, ng (1.01x) | ng1, ng_untiled, ng_alg, orig (1.02x) | ng (1.61x) |
| VRR_I_D_SAMECENTER | ng_untiled, ng, ng_alg (1.05x) | ng_alg, ng_untiled, orig (1.01x) | ng (2.55x) | ng1, ng_alg, ng_untiled (1.04x) | ng1 (1.07x) | ng (1.96x) |
| VRR_J_P_SAMECENTER | ng_untiled, ng_alg (1.05x) | ng_untiled, ng_alg, ng1, orig (1.03x) | ng (1.91x) | ng1, ng_untiled, ng_alg, orig (1.02x) | ng_untiled, ng1, ng_alg, ng (1.03x) | ng (1.51x) |
| VRR_K_S_SAMECENTER | ng, ng_untiled (2.18x) | ng_untiled (1.90x) | ng (1.80x) | ng, ng_untiled (2.39x) | ng_untiled, ng (2.15x) | ng_untiled (2.05x) |
| VRR_P_J_SAMECENTER | ng_untiled, ng_alg, ng1 (1.07x) | ng_untiled, ng_alg, ng1 (1.10x) | ng (1.88x) | orig, ng1 (1.00x) | orig, ng1, ng_alg, ng_untiled (1.00x) | ng (1.52x) |
| VRR_S_K_SAMECENTER | ng, ng_untiled (2.18x) | ng, ng_untiled (1.88x) | ng (1.80x) | ng, ng_untiled (2.32x) | ng_untiled, ng (2.17x) | ng_untiled, ng (2.04x) |

### Per kernel: double, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 181.2 ± 2.9 | 164.5 ± 9.8 | 155.6 ± 10.1 | 186.3 ± 7.5 | 121.9 ± 6.8 | 1.10 ± 0.07 | 1.16 ± 0.08 | 0.97 ± 0.04 | 1.49 ± 0.09 |
| HRR_D_P | 342.1 ± 10.2 | 360.0 ± 47.8 | 315.9 ± 6.1 | 364.2 ± 20.4 | 242.9 ± 9.8 | 0.95 ± 0.13 | 1.08 ± 0.04 | 0.94 ± 0.06 | 1.41 ± 0.07 |
| HRR_P_D | 323.5 ± 9.5 | 306.3 ± 8.3 | 279.3 ± 6.9 | 341.6 ± 24.3 | 244.7 ± 5.2 | 1.06 ± 0.04 | 1.16 ± 0.04 | 0.95 ± 0.07 | 1.32 ± 0.05 |
| HRR_D_D | 1145.5 ± 23.7 | 840.3 ± 4.4 | 780.1 ± 11.9 | 846.5 ± 84.8 | 638.8 ± 111.9 | 1.36 ± 0.03 | 1.47 ± 0.04 | 1.35 ± 0.14 | 1.79 ± 0.32 |
| HRR_F_P | 1010.7 ± 138.4 | 712.6 ± 17.1 | 646.4 ± 2.0 | 681.6 ± 44.9 | 498.4 ± 52.6 | 1.42 ± 0.20 | 1.56 ± 0.21 | 1.48 ± 0.23 | 2.03 ± 0.35 |
| HRR_P_F | 1068.1 ± 94.4 | 678.2 ± 20.0 | 622.0 ± 4.3 | 620.3 ± 20.5 | 492.0 ± 31.7 | 1.57 ± 0.15 | 1.72 ± 0.15 | 1.72 ± 0.16 | 2.17 ± 0.24 |
| HRR_D_F | 3047.1 ± 63.9 | 2162.7 ± 138.0 | 2125.9 ± 90.0 | 2221.1 ± 63.3 | 1599.0 ± 11.9 | 1.41 ± 0.09 | 1.43 ± 0.07 | 1.37 ± 0.05 | 1.91 ± 0.04 |
| HRR_F_D | 2991.9 ± 135.5 | 2190.9 ± 88.7 | 2000.2 ± 132.2 | 2135.5 ± 80.2 | 1518.7 ± 84.1 | 1.37 ± 0.08 | 1.50 ± 0.12 | 1.40 ± 0.08 | 1.97 ± 0.14 |
| HRR_G_P | 1904.3 ± 154.1 | 1359.0 ± 39.1 | 1177.1 ± 41.0 | 1348.7 ± 152.9 | 987.4 ± 53.3 | 1.40 ± 0.12 | 1.62 ± 0.14 | 1.41 ± 0.20 | 1.93 ± 0.19 |
| HRR_P_G | 1916.1 ± 145.0 | 1421.4 ± 77.9 | 1192.9 ± 11.5 | 1340.0 ± 97.2 | 944.6 ± 11.1 | 1.35 ± 0.13 | 1.61 ± 0.12 | 1.43 ± 0.15 | 2.03 ± 0.16 |
| HRR_D_G | 5469.8 ± 143.0 | 4587.0 ± 128.4 | 4248.0 ± 171.7 | 4027.5 ± 69.6 | 2966.0 ± 28.4 | 1.19 ± 0.05 | 1.29 ± 0.06 | 1.36 ± 0.04 | 1.84 ± 0.05 |
| HRR_F_F | 5969.9 ± 449.3 | 5449.1 ± 274.3 | 6028.4 ± 56.3 | 5257.7 ± 499.0 | 4129.7 ± 29.9 | 1.10 ± 0.10 | 0.99 ± 0.08 | 1.14 ± 0.14 | 1.45 ± 0.11 |
| HRR_G_D | 5258.6 ± 260.8 | 4603.4 ± 110.2 | 4175.5 ± 41.4 | 3912.5 ± 154.4 | 2716.0 ± 124.6 | 1.14 ± 0.06 | 1.26 ± 0.06 | 1.34 ± 0.09 | 1.94 ± 0.13 |
| HRR_H_P | 3130.2 ± 52.4 | 2797.9 ± 24.4 | 2264.0 ± 93.0 | 2319.6 ± 135.2 | 1948.1 ± 59.8 | 1.12 ± 0.02 | 1.38 ± 0.06 | 1.35 ± 0.08 | 1.61 ± 0.06 |
| HRR_P_H | 3779.8 ± 144.0 | 2977.4 ± 115.3 | 2383.0 ± 11.9 | 2369.1 ± 171.2 | 1897.6 ± 88.0 | 1.27 ± 0.07 | 1.59 ± 0.06 | 1.60 ± 0.13 | 1.99 ± 0.12 |
| HRR_D_H | 8798.1 ± 1134.8 | 7965.3 ± 214.9 | 6974.8 ± 319.3 | 6013.9 ± 475.9 | 4701.1 ± 15.8 | 1.10 ± 0.15 | 1.26 ± 0.17 | 1.46 ± 0.22 | 1.87 ± 0.24 |
| HRR_F_G | 10343.0 ± 980.6 | 9204.0 ± 344.0 | 8076.4 ± 485.0 | 7250.2 ± 653.6 | 5793.5 ± 135.7 | 1.12 ± 0.11 | 1.28 ± 0.14 | 1.43 ± 0.19 | 1.79 ± 0.17 |
| HRR_G_F | 10557.3 ± 540.6 | 10079.9 ± 348.9 | 10327.5 ± 288.0 | 9648.5 ± 643.5 | 7231.9 ± 90.1 | 1.05 ± 0.06 | 1.02 ± 0.06 | 1.09 ± 0.09 | 1.46 ± 0.08 |
| HRR_H_D | 9034.9 ± 339.5 | 8266.1 ± 624.9 | 7235.7 ± 249.9 | 6435.4 ± 315.4 | 5005.9 ± 92.9 | 1.09 ± 0.09 | 1.25 ± 0.06 | 1.40 ± 0.09 | 1.80 ± 0.08 |
| HRR_I_P | 5066.1 ± 127.2 | 4783.4 ± 9.6 | 3637.7 ± 115.6 | 3383.4 ± 182.4 | 3163.7 ± 143.6 | 1.06 ± 0.03 | 1.39 ± 0.06 | 1.50 ± 0.09 | 1.60 ± 0.08 |
| HRR_P_I | 5534.0 ± 378.0 | 5211.3 ± 82.0 | 4399.7 ± 135.0 | 4119.6 ± 84.5 | 2927.4 ± 246.1 | 1.06 ± 0.07 | 1.26 ± 0.09 | 1.34 ± 0.10 | 1.89 ± 0.20 |
| HRR_D_I | 13135.3 ± 186.4 | 11699.1 ± 389.2 | 10369.8 ± 135.3 | 9470.7 ± 158.7 | 7067.1 ± 87.5 | 1.12 ± 0.04 | 1.27 ± 0.02 | 1.39 ± 0.03 | 1.86 ± 0.03 |
| HRR_F_H | 15030.0 ± 217.1 | 14653.8 ± 430.5 | 14625.2 ± 333.9 | 14355.1 ± 810.5 | 12568.3 ± 4049.6 | 1.03 ± 0.03 | 1.03 ± 0.03 | 1.05 ± 0.06 | 1.20 ± 0.39 |
| HRR_G_G | 17182.8 ± 1287.5 | 14646.9 ± 316.5 | 17683.9 ± 442.0 | 15766.3 ± 416.8 | 12123.2 ± 99.1 | 1.17 ± 0.09 | 0.97 ± 0.08 | 1.09 ± 0.09 | 1.42 ± 0.11 |
| HRR_H_F | 17509.0 ± 299.4 | 16042.7 ± 461.8 | 16193.8 ± 441.8 | 14175.3 ± 1296.2 | 10716.5 ± 302.3 | 1.09 ± 0.04 | 1.08 ± 0.03 | 1.24 ± 0.11 | 1.63 ± 0.05 |
| HRR_I_D | 13840.1 ± 625.6 | 12958.5 ± 325.8 | 11209.2 ± 711.9 | 10109.1 ± 273.7 | 7286.2 ± 93.2 | 1.07 ± 0.06 | 1.23 ± 0.10 | 1.37 ± 0.07 | 1.90 ± 0.09 |
| HRR_J_P | 8037.3 ± 309.5 | 7313.9 ± 121.3 | 6035.0 ± 109.8 | 5398.7 ± 305.2 | 4919.9 ± 202.6 | 1.10 ± 0.05 | 1.33 ± 0.06 | 1.49 ± 0.10 | 1.63 ± 0.09 |
| HRR_P_J | 8717.5 ± 756.0 | 8245.9 ± 536.6 | 6685.3 ± 469.8 | 6123.2 ± 300.8 | 4592.4 ± 132.0 | 1.06 ± 0.11 | 1.30 ± 0.15 | 1.42 ± 0.14 | 1.90 ± 0.17 |
| HRR_P_P_SAMECENTER | 107.1 ± 6.1 | 104.9 ± 5.3 | 107.7 ± 5.2 | 107.4 ± 5.2 | 105.8 ± 2.6 | 1.02 ± 0.08 | 1.00 ± 0.07 | 1.00 ± 0.08 | 1.01 ± 0.06 |
| HRR_D_P_SAMECENTER | 258.2 ± 24.8 | 264.5 ± 32.6 | 238.7 ± 7.4 | 239.2 ± 4.8 | 166.7 ± 3.8 | 0.98 ± 0.15 | 1.08 ± 0.11 | 1.08 ± 0.11 | 1.55 ± 0.15 |
| HRR_P_D_SAMECENTER | 264.0 ± 8.1 | 251.3 ± 6.2 | 240.3 ± 3.5 | 248.1 ± 9.9 | 170.1 ± 5.4 | 1.05 ± 0.04 | 1.10 ± 0.04 | 1.06 ± 0.05 | 1.55 ± 0.07 |
| HRR_D_D_SAMECENTER | 464.0 ± 20.8 | 483.3 ± 32.7 | 423.4 ± 4.9 | 416.4 ± 4.2 | 350.0 ± 5.4 | 0.96 ± 0.08 | 1.10 ± 0.05 | 1.11 ± 0.05 | 1.33 ± 0.06 |
| HRR_F_P_SAMECENTER | 405.1 ± 9.2 | 398.6 ± 5.8 | 389.9 ± 2.6 | 386.6 ± 4.0 | 283.0 ± 1.6 | 1.02 ± 0.03 | 1.04 ± 0.02 | 1.05 ± 0.03 | 1.43 ± 0.03 |
| HRR_P_F_SAMECENTER | 402.0 ± 20.3 | 404.3 ± 9.8 | 393.6 ± 21.3 | 392.5 ± 20.9 | 289.0 ± 17.3 | 0.99 ± 0.06 | 1.02 ± 0.08 | 1.02 ± 0.08 | 1.39 ± 0.11 |
| HRR_D_F_SAMECENTER | 1184.9 ± 64.2 | 1167.9 ± 11.8 | 1132.2 ± 16.0 | 1128.4 ± 8.2 | 1124.0 ± 17.0 | 1.01 ± 0.06 | 1.05 ± 0.06 | 1.05 ± 0.06 | 1.05 ± 0.06 |
| HRR_F_D_SAMECENTER | 1212.8 ± 75.9 | 1139.5 ± 32.2 | 1136.8 ± 16.7 | 1141.5 ± 20.9 | 1141.8 ± 85.7 | 1.06 ± 0.07 | 1.07 ± 0.07 | 1.06 ± 0.07 | 1.06 ± 0.10 |
| HRR_G_P_SAMECENTER | 732.1 ± 54.2 | 689.3 ± 13.3 | 685.0 ± 28.2 | 690.1 ± 17.2 | 583.2 ± 10.2 | 1.06 ± 0.08 | 1.07 ± 0.09 | 1.06 ± 0.08 | 1.26 ± 0.10 |
| HRR_P_G_SAMECENTER | 711.6 ± 26.5 | 687.5 ± 11.1 | 680.1 ± 18.8 | 682.2 ± 19.1 | 620.0 ± 31.4 | 1.04 ± 0.04 | 1.05 ± 0.05 | 1.04 ± 0.05 | 1.15 ± 0.07 |
| HRR_D_G_SAMECENTER | 2584.9 ± 126.6 | 2441.6 ± 32.0 | 2507.2 ± 25.6 | 2499.8 ± 28.0 | 2296.3 ± 33.9 | 1.06 ± 0.05 | 1.03 ± 0.05 | 1.03 ± 0.05 | 1.13 ± 0.06 |
| HRR_F_F_SAMECENTER | 2889.6 ± 52.2 | 2901.8 ± 14.7 | 2873.2 ± 17.2 | 2909.1 ± 18.2 | 2896.6 ± 156.7 | 1.00 ± 0.02 | 1.01 ± 0.02 | 0.99 ± 0.02 | 1.00 ± 0.06 |
| HRR_G_D_SAMECENTER | 2431.3 ± 22.8 | 2442.7 ± 5.9 | 2466.5 ± 3.8 | 2444.3 ± 20.9 | 2390.1 ± 178.9 | 1.00 ± 0.01 | 0.99 ± 0.01 | 0.99 ± 0.01 | 1.02 ± 0.08 |
| HRR_H_P_SAMECENTER | 1548.7 ± 16.0 | 1535.4 ± 48.0 | 1472.8 ± 29.5 | 1476.7 ± 25.8 | 1438.8 ± 79.5 | 1.01 ± 0.03 | 1.05 ± 0.02 | 1.05 ± 0.02 | 1.08 ± 0.06 |
| HRR_P_H_SAMECENTER | 1563.8 ± 110.1 | 1535.8 ± 50.1 | 1529.3 ± 40.9 | 1512.2 ± 26.0 | 1398.8 ± 20.6 | 1.02 ± 0.08 | 1.02 ± 0.08 | 1.03 ± 0.07 | 1.12 ± 0.08 |
| HRR_D_H_SAMECENTER | 4517.9 ± 179.0 | 4628.9 ± 177.7 | 4556.4 ± 96.3 | 4550.3 ± 143.4 | 3951.2 ± 180.9 | 0.98 ± 0.05 | 0.99 ± 0.04 | 0.99 ± 0.05 | 1.14 ± 0.07 |
| HRR_F_G_SAMECENTER | 5612.6 ± 224.7 | 5605.3 ± 101.0 | 5509.7 ± 104.9 | 5498.7 ± 161.7 | 5101.0 ± 214.1 | 1.00 ± 0.04 | 1.02 ± 0.05 | 1.02 ± 0.05 | 1.10 ± 0.06 |
| HRR_G_F_SAMECENTER | 5380.4 ± 26.1 | 5433.1 ± 269.9 | 5314.0 ± 43.5 | 5313.9 ± 3.5 | 5022.9 ± 99.8 | 0.99 ± 0.05 | 1.01 ± 0.01 | 1.01 ± 0.00 | 1.07 ± 0.02 |
| HRR_H_D_SAMECENTER | 4349.5 ± 151.8 | 4417.1 ± 130.4 | 4419.8 ± 99.0 | 4384.9 ± 157.1 | 4137.7 ± 103.9 | 0.98 ± 0.05 | 0.98 ± 0.04 | 0.99 ± 0.05 | 1.05 ± 0.05 |
| HRR_I_P_SAMECENTER | 2779.7 ± 43.9 | 2772.7 ± 122.6 | 2662.6 ± 74.7 | 2713.3 ± 44.8 | 2342.6 ± 158.9 | 1.00 ± 0.05 | 1.04 ± 0.03 | 1.02 ± 0.02 | 1.19 ± 0.08 |
| HRR_P_I_SAMECENTER | 2952.7 ± 144.2 | 2920.2 ± 58.7 | 2715.7 ± 106.9 | 2726.8 ± 97.1 | 2349.6 ± 90.9 | 1.01 ± 0.05 | 1.09 ± 0.07 | 1.08 ± 0.07 | 1.26 ± 0.08 |
| HRR_D_I_SAMECENTER | 7135.9 ± 318.3 | 7393.5 ± 291.2 | 6601.8 ± 67.7 | 6152.3 ± 89.4 | 5978.0 ± 35.9 | 0.97 ± 0.06 | 1.08 ± 0.05 | 1.16 ± 0.05 | 1.19 ± 0.05 |
| HRR_F_H_SAMECENTER | 9105.2 ± 384.7 | 9194.0 ± 375.9 | 8507.5 ± 224.8 | 7969.5 ± 74.0 | 7715.7 ± 87.5 | 0.99 ± 0.06 | 1.07 ± 0.05 | 1.14 ± 0.05 | 1.18 ± 0.05 |
| HRR_G_G_SAMECENTER | 9708.9 ± 350.1 | 9920.6 ± 181.0 | 8901.4 ± 241.8 | 8559.8 ± 66.9 | 8447.9 ± 288.8 | 0.98 ± 0.04 | 1.09 ± 0.05 | 1.13 ± 0.04 | 1.15 ± 0.06 |
| HRR_H_F_SAMECENTER | 9204.8 ± 235.4 | 9400.2 ± 362.6 | 8523.1 ± 235.5 | 7647.8 ± 369.7 | 7470.4 ± 361.4 | 0.98 ± 0.05 | 1.08 ± 0.04 | 1.20 ± 0.07 | 1.23 ± 0.07 |
| HRR_I_D_SAMECENTER | 7431.2 ± 21.8 | 7435.7 ± 84.0 | 6606.7 ± 45.3 | 5967.7 ± 284.1 | 6194.8 ± 171.3 | 1.00 ± 0.01 | 1.12 ± 0.01 | 1.25 ± 0.06 | 1.20 ± 0.03 |
| HRR_J_P_SAMECENTER | 4700.4 ± 121.7 | 4778.9 ± 81.9 | 4161.6 ± 75.3 | 3645.2 ± 36.6 | 3658.7 ± 185.6 | 0.98 ± 0.03 | 1.13 ± 0.04 | 1.29 ± 0.04 | 1.28 ± 0.07 |
| HRR_P_J_SAMECENTER | 4572.3 ± 70.6 | 5117.6 ± 219.8 | 4158.8 ± 43.7 | 3626.1 ± 42.0 | 3411.0 ± 43.1 | 0.89 ± 0.04 | 1.10 ± 0.02 | 1.26 ± 0.02 | 1.34 ± 0.03 |
| VRR_P_S | 52.0 ± 5.5 | 48.3 ± 3.9 | 48.7 ± 3.5 | 51.1 ± 5.4 | 51.3 ± 5.4 | 1.08 ± 0.14 | 1.07 ± 0.14 | 1.02 ± 0.15 | 1.01 ± 0.15 |
| VRR_S_P | 48.0 ± 3.3 | 45.2 ± 1.0 | 44.9 ± 1.0 | 49.4 ± 6.5 | 45.4 ± 1.0 | 1.06 ± 0.08 | 1.07 ± 0.08 | 0.97 ± 0.14 | 1.06 ± 0.08 |
| VRR_D_S | 63.3 ± 7.9 | 66.9 ± 8.0 | 62.4 ± 6.9 | 67.4 ± 8.1 | 67.2 ± 8.4 | 0.95 ± 0.16 | 1.02 ± 0.17 | 0.94 ± 0.16 | 0.94 ± 0.17 |
| VRR_P_P | 94.5 ± 1.6 | 76.2 ± 6.8 | 78.3 ± 9.0 | 104.0 ± 2.0 | 109.1 ± 8.2 | 1.24 ± 0.11 | 1.21 ± 0.14 | 0.91 ± 0.02 | 0.87 ± 0.07 |
| VRR_S_D | 57.5 ± 1.0 | 56.3 ± 0.4 | 57.2 ± 2.1 | 61.0 ± 1.2 | 62.0 ± 0.8 | 1.02 ± 0.02 | 1.00 ± 0.04 | 0.94 ± 0.03 | 0.93 ± 0.02 |
| VRR_D_P | 462.0 ± 70.4 | 188.9 ± 6.1 | 178.6 ± 6.4 | 177.3 ± 4.9 | 175.3 ± 5.8 | 2.45 ± 0.38 | 2.59 ± 0.40 | 2.61 ± 0.40 | 2.64 ± 0.41 |
| VRR_F_S | 148.0 ± 6.9 | 148.1 ± 6.6 | 129.0 ± 5.2 | 128.1 ± 6.1 | 127.9 ± 6.7 | 1.00 ± 0.06 | 1.15 ± 0.07 | 1.16 ± 0.08 | 1.16 ± 0.08 |
| VRR_P_D | 326.1 ± 69.5 | 191.0 ± 6.9 | 189.0 ± 7.4 | 189.8 ± 10.9 | 195.2 ± 6.5 | 1.71 ± 0.37 | 1.73 ± 0.37 | 1.72 ± 0.38 | 1.67 ± 0.36 |
| VRR_S_F | 141.4 ± 1.0 | 148.6 ± 5.7 | 125.1 ± 4.9 | 126.1 ± 4.0 | 126.0 ± 3.7 | 0.95 ± 0.04 | 1.13 ± 0.04 | 1.12 ± 0.04 | 1.12 ± 0.03 |
| VRR_D_D | 1485.5 ± 153.5 | 643.3 ± 55.5 | 628.6 ± 56.1 | 441.5 ± 15.0 | 471.8 ± 63.7 | 2.31 ± 0.31 | 2.36 ± 0.32 | 3.37 ± 0.37 | 3.15 ± 0.54 |
| VRR_F_P | 1106.2 ± 15.0 | 405.6 ± 8.4 | 349.9 ± 7.4 | 337.2 ± 2.1 | 341.1 ± 2.5 | 2.73 ± 0.07 | 3.16 ± 0.08 | 3.28 ± 0.05 | 3.24 ± 0.05 |
| VRR_G_S | 344.2 ± 18.4 | 309.5 ± 7.7 | 264.9 ± 21.3 | 259.1 ± 13.1 | 251.1 ± 0.6 | 1.11 ± 0.07 | 1.30 ± 0.13 | 1.33 ± 0.10 | 1.37 ± 0.07 |
| VRR_P_F | 983.5 ± 138.1 | 417.2 ± 35.6 | 459.0 ± 28.5 | 400.8 ± 36.1 | 411.6 ± 50.7 | 2.36 ± 0.39 | 2.14 ± 0.33 | 2.45 ± 0.41 | 2.39 ± 0.45 |
| VRR_S_G | 348.4 ± 13.5 | 316.1 ± 5.2 | 262.6 ± 11.2 | 260.5 ± 8.9 | 257.4 ± 11.2 | 1.10 ± 0.05 | 1.33 ± 0.08 | 1.34 ± 0.07 | 1.35 ± 0.08 |
| VRR_D_F | 3325.7 ± 87.5 | 2228.7 ± 67.1 | 2025.4 ± 71.6 | 1520.0 ± 82.6 | 1624.4 ± 29.0 | 1.49 ± 0.06 | 1.64 ± 0.07 | 2.19 ± 0.13 | 2.05 ± 0.07 |
| VRR_F_D | 3738.5 ± 117.9 | 1915.2 ± 52.3 | 1710.7 ± 184.6 | 1179.1 ± 83.0 | 1201.6 ± 101.3 | 1.95 ± 0.08 | 2.19 ± 0.25 | 3.17 ± 0.24 | 3.11 ± 0.28 |
| VRR_G_P | 2479.6 ± 158.0 | 1124.2 ± 124.4 | 847.8 ± 18.0 | 626.8 ± 6.9 | 628.0 ± 1.5 | 2.21 ± 0.28 | 2.92 ± 0.20 | 3.96 ± 0.26 | 3.95 ± 0.25 |
| VRR_H_S | 657.7 ± 32.8 | 606.1 ± 20.2 | 470.7 ± 8.2 | 472.1 ± 1.1 | 468.9 ± 2.1 | 1.09 ± 0.07 | 1.40 ± 0.07 | 1.39 ± 0.07 | 1.40 ± 0.07 |
| VRR_P_G | 1713.4 ± 272.9 | 993.4 ± 9.5 | 959.8 ± 17.3 | 900.9 ± 103.4 | 869.1 ± 113.1 | 1.72 ± 0.28 | 1.79 ± 0.29 | 1.90 ± 0.37 | 1.97 ± 0.41 |
| VRR_S_H | 684.4 ± 45.2 | 597.9 ± 4.6 | 469.9 ± 3.6 | 476.1 ± 0.7 | 484.4 ± 7.2 | 1.14 ± 0.08 | 1.46 ± 0.10 | 1.44 ± 0.10 | 1.41 ± 0.10 |
| VRR_D_G | 6096.1 ± 99.0 | 4337.1 ± 154.4 | 4121.8 ± 316.3 | 2894.2 ± 13.5 | 3313.6 ± 7.2 | 1.41 ± 0.05 | 1.48 ± 0.12 | 2.11 ± 0.04 | 1.84 ± 0.03 |
| VRR_F_F | 7628.6 ± 200.6 | 5115.7 ± 40.1 | 4296.1 ± 71.6 | 2656.7 ± 107.7 | 2716.9 ± 165.3 | 1.49 ± 0.04 | 1.78 ± 0.06 | 2.87 ± 0.14 | 2.81 ± 0.19 |
| VRR_G_D | 7247.1 ± 633.8 | 3635.7 ± 110.7 | 3394.2 ± 240.7 | 2104.6 ± 19.6 | 2036.0 ± 47.4 | 1.99 ± 0.18 | 2.14 ± 0.24 | 3.44 ± 0.30 | 3.56 ± 0.32 |
| VRR_H_P | 4748.3 ± 411.2 | 2153.7 ± 26.1 | 1798.6 ± 34.5 | 1143.4 ± 148.3 | 1170.4 ± 142.7 | 2.20 ± 0.19 | 2.64 ± 0.23 | 4.15 ± 0.65 | 4.06 ± 0.61 |
| VRR_I_S | 1228.9 ± 50.2 | 1057.4 ± 29.0 | 763.2 ± 44.3 | 724.3 ± 3.8 | 724.2 ± 1.3 | 1.16 ± 0.06 | 1.61 ± 0.11 | 1.70 ± 0.07 | 1.70 ± 0.07 |
| VRR_P_H | 3471.7 ± 160.2 | 2175.0 ± 64.9 | 1862.1 ± 68.1 | 1578.0 ± 114.7 | 1607.3 ± 147.2 | 1.60 ± 0.09 | 1.86 ± 0.11 | 2.20 ± 0.19 | 2.16 ± 0.22 |
| VRR_S_I | 1225.7 ± 57.0 | 1053.5 ± 13.6 | 744.0 ± 10.7 | 737.8 ± 5.8 | 753.5 ± 24.0 | 1.16 ± 0.06 | 1.65 ± 0.08 | 1.66 ± 0.08 | 1.63 ± 0.09 |
| VRR_D_H | 11553.5 ± 151.8 | 6954.0 ± 125.3 | 6765.4 ± 262.5 | 5023.0 ± 379.3 | 4791.6 ± 531.2 | 1.66 ± 0.04 | 1.71 ± 0.07 | 2.30 ± 0.18 | 2.41 ± 0.27 |
| VRR_F_G | 15357.4 ± 305.5 | 11910.2 ± 231.7 | 8530.4 ± 520.5 | 4874.8 ± 186.9 | 5162.0 ± 145.0 | 1.29 ± 0.04 | 1.80 ± 0.12 | 3.15 ± 0.14 | 2.98 ± 0.10 |
| VRR_G_F | 17347.1 ± 336.1 | 9173.1 ± 593.6 | 8141.2 ± 412.5 | 4032.0 ± 292.4 | 3918.3 ± 274.8 | 1.89 ± 0.13 | 2.13 ± 0.12 | 4.30 ± 0.32 | 4.43 ± 0.32 |
| VRR_H_D | 15963.9 ± 143.1 | 6343.5 ± 193.1 | 5699.5 ± 207.9 | 3201.6 ± 133.5 | 3116.3 ± 220.1 | 2.52 ± 0.08 | 2.80 ± 0.11 | 4.99 ± 0.21 | 5.12 ± 0.36 |
| VRR_I_P | 9838.5 ± 43.1 | 3650.0 ± 140.2 | 3401.1 ± 241.1 | 2009.9 ± 46.7 | 1964.4 ± 172.8 | 2.70 ± 0.10 | 2.89 ± 0.21 | 4.89 ± 0.12 | 5.01 ± 0.44 |
| VRR_J_S | 2120.3 ± 79.8 | 1871.0 ± 45.1 | 1306.6 ± 52.3 | 1176.1 ± 6.2 | 1180.4 ± 9.8 | 1.13 ± 0.05 | 1.62 ± 0.09 | 1.80 ± 0.07 | 1.80 ± 0.07 |
| VRR_P_I | 6045.5 ± 405.1 | 3708.7 ± 104.9 | 3474.0 ± 188.9 | 2595.0 ± 86.3 | 2645.8 ± 146.2 | 1.63 ± 0.12 | 1.74 ± 0.15 | 2.33 ± 0.17 | 2.28 ± 0.20 |
| VRR_S_J | 2170.3 ± 75.3 | 1904.2 ± 100.3 | 1306.1 ± 9.1 | 1150.9 ± 3.0 | 1166.6 ± 7.5 | 1.14 ± 0.07 | 1.66 ± 0.06 | 1.89 ± 0.07 | 1.86 ± 0.07 |
| VRR_D_I | 18957.9 ± 582.4 | 10846.0 ± 683.7 | 10643.3 ± 479.6 | 7353.5 ± 254.8 | 7404.7 ± 416.4 | 1.75 ± 0.12 | 1.78 ± 0.10 | 2.58 ± 0.12 | 2.56 ± 0.16 |
| VRR_F_H | 26833.7 ± 317.3 | 19077.1 ± 375.5 | 14004.9 ± 926.8 | 8482.7 ± 1142.0 | 8741.6 ± 328.2 | 1.41 ± 0.03 | 1.92 ± 0.13 | 3.16 ± 0.43 | 3.07 ± 0.12 |
| VRR_G_G | 32323.9 ± 486.1 | 21557.4 ± 442.9 | 14014.7 ± 99.1 | 6997.6 ± 118.6 | 6962.1 ± 241.8 | 1.50 ± 0.04 | 2.31 ± 0.04 | 4.62 ± 0.10 | 4.64 ± 0.18 |
| VRR_H_F | 33771.5 ± 136.2 | 15669.8 ± 129.9 | 12284.9 ± 332.2 | 6268.1 ± 214.6 | 5722.8 ± 87.7 | 2.16 ± 0.02 | 2.75 ± 0.08 | 5.39 ± 0.19 | 5.90 ± 0.09 |
| VRR_I_D | 28506.1 ± 91.1 | 9501.3 ± 641.3 | 9163.3 ± 207.4 | 4456.8 ± 215.2 | 4502.4 ± 82.9 | 3.00 ± 0.20 | 3.11 ± 0.07 | 6.40 ± 0.31 | 6.33 ± 0.12 |
| VRR_J_P | 15799.3 ± 119.1 | 5704.2 ± 429.1 | 4851.2 ± 136.3 | 2924.2 ± 58.4 | 2957.0 ± 87.8 | 2.77 ± 0.21 | 3.26 ± 0.09 | 5.40 ± 0.12 | 5.34 ± 0.16 |
| VRR_K_S | 3694.7 ± 73.6 | 3294.0 ± 138.0 | 2068.6 ± 20.2 | 1692.5 ± 27.7 | 1702.1 ± 35.3 | 1.12 ± 0.05 | 1.79 ± 0.04 | 2.18 ± 0.06 | 2.17 ± 0.06 |
| VRR_P_J | 10275.2 ± 309.7 | 6102.5 ± 363.6 | 5545.2 ± 164.4 | 3596.8 ± 182.9 | 3729.3 ± 80.8 | 1.68 ± 0.11 | 1.85 ± 0.08 | 2.86 ± 0.17 | 2.76 ± 0.10 |
| VRR_S_K | 3432.8 ± 47.2 | 3099.2 ± 76.1 | 1866.9 ± 107.0 | 1707.1 ± 67.7 | 1704.3 ± 39.9 | 1.11 ± 0.03 | 1.84 ± 0.11 | 2.01 ± 0.08 | 2.01 ± 0.05 |
| VRR_P_S_SAMECENTER | 45.8 ± 1.8 | 45.4 ± 1.1 | 44.9 ± 1.8 | 45.1 ± 1.4 | 45.3 ± 1.4 | 1.01 ± 0.05 | 1.02 ± 0.06 | 1.01 ± 0.05 | 1.01 ± 0.05 |
| VRR_S_P_SAMECENTER | 42.1 ± 4.4 | 45.4 ± 9.5 | 42.5 ± 5.4 | 42.3 ± 4.8 | 42.3 ± 5.0 | 0.93 ± 0.22 | 0.99 ± 0.16 | 0.99 ± 0.15 | 0.99 ± 0.16 |
| VRR_D_S_SAMECENTER | 69.5 ± 0.9 | 76.3 ± 2.7 | 69.9 ± 0.9 | 69.7 ± 0.8 | 69.6 ± 1.0 | 0.91 ± 0.03 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.00 ± 0.02 |
| VRR_P_P_SAMECENTER | 75.1 ± 6.3 | 78.6 ± 7.6 | 76.0 ± 8.5 | 75.1 ± 9.2 | 76.1 ± 9.3 | 0.96 ± 0.12 | 0.99 ± 0.14 | 1.00 ± 0.15 | 0.99 ± 0.15 |
| VRR_S_D_SAMECENTER | 61.4 ± 6.7 | 66.3 ± 6.8 | 61.8 ± 6.3 | 62.3 ± 5.5 | 65.1 ± 6.9 | 0.93 ± 0.14 | 0.99 ± 0.15 | 0.98 ± 0.14 | 0.94 ± 0.14 |
| VRR_D_P_SAMECENTER | 105.1 ± 7.0 | 112.6 ± 10.6 | 114.1 ± 11.7 | 105.2 ± 2.5 | 109.0 ± 1.9 | 0.93 ± 0.11 | 0.92 ± 0.11 | 1.00 ± 0.07 | 0.96 ± 0.07 |
| VRR_F_S_SAMECENTER | 106.5 ± 15.7 | 109.3 ± 15.4 | 114.0 ± 2.7 | 115.0 ± 0.8 | 122.0 ± 11.8 | 0.97 ± 0.20 | 0.93 ± 0.14 | 0.93 ± 0.14 | 0.87 ± 0.15 |
| VRR_P_D_SAMECENTER | 101.7 ± 10.2 | 100.8 ± 11.8 | 99.1 ± 11.2 | 97.4 ± 10.6 | 100.1 ± 10.5 | 1.01 ± 0.16 | 1.03 ± 0.16 | 1.04 ± 0.16 | 1.02 ± 0.15 |
| VRR_S_F_SAMECENTER | 121.5 ± 6.9 | 132.1 ± 24.9 | 115.9 ± 2.0 | 114.9 ± 2.5 | 123.2 ± 12.5 | 0.92 ± 0.18 | 1.05 ± 0.06 | 1.06 ± 0.06 | 0.99 ± 0.11 |
| VRR_D_D_SAMECENTER | 217.4 ± 7.6 | 205.3 ± 2.6 | 217.5 ± 2.6 | 216.4 ± 2.4 | 214.9 ± 7.6 | 1.06 ± 0.04 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.01 ± 0.05 |
| VRR_F_P_SAMECENTER | 166.3 ± 7.5 | 157.5 ± 3.5 | 165.4 ± 4.8 | 165.3 ± 4.9 | 156.0 ± 3.8 | 1.06 ± 0.05 | 1.01 ± 0.05 | 1.01 ± 0.05 | 1.07 ± 0.05 |
| VRR_G_S_SAMECENTER | 96.6 ± 1.9 | 99.7 ± 2.7 | 97.9 ± 2.4 | 95.8 ± 1.0 | 96.9 ± 3.2 | 0.97 ± 0.03 | 0.99 ± 0.03 | 1.01 ± 0.02 | 1.00 ± 0.04 |
| VRR_P_F_SAMECENTER | 172.2 ± 8.7 | 161.2 ± 9.7 | 167.4 ± 3.8 | 164.3 ± 2.3 | 162.4 ± 4.9 | 1.07 ± 0.08 | 1.03 ± 0.06 | 1.05 ± 0.06 | 1.06 ± 0.06 |
| VRR_S_G_SAMECENTER | 105.2 ± 15.3 | 102.9 ± 4.9 | 97.7 ± 2.5 | 96.0 ± 1.7 | 94.5 ± 2.0 | 1.02 ± 0.16 | 1.08 ± 0.16 | 1.10 ± 0.16 | 1.11 ± 0.16 |
| VRR_D_F_SAMECENTER | 966.1 ± 14.3 | 981.4 ± 17.3 | 952.8 ± 40.6 | 969.3 ± 4.1 | 954.7 ± 12.9 | 0.98 ± 0.02 | 1.01 ± 0.05 | 1.00 ± 0.02 | 1.01 ± 0.02 |
| VRR_F_D_SAMECENTER | 966.6 ± 15.1 | 1000.9 ± 27.9 | 987.2 ± 12.7 | 977.9 ± 2.5 | 980.4 ± 10.2 | 0.97 ± 0.03 | 0.98 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.02 |
| VRR_G_P_SAMECENTER | 393.7 ± 9.3 | 381.7 ± 6.9 | 380.3 ± 15.3 | 366.9 ± 9.4 | 393.6 ± 7.2 | 1.03 ± 0.03 | 1.04 ± 0.05 | 1.07 ± 0.04 | 1.00 ± 0.03 |
| VRR_H_S_SAMECENTER | 202.5 ± 34.9 | 175.1 ± 16.8 | 189.1 ± 30.0 | 189.9 ± 28.6 | 187.4 ± 26.1 | 1.16 ± 0.23 | 1.07 ± 0.25 | 1.07 ± 0.24 | 1.08 ± 0.24 |
| VRR_P_G_SAMECENTER | 406.1 ± 12.9 | 391.1 ± 17.2 | 401.6 ± 5.6 | 390.8 ± 7.3 | 378.1 ± 1.3 | 1.04 ± 0.06 | 1.01 ± 0.04 | 1.04 ± 0.04 | 1.07 ± 0.03 |
| VRR_S_H_SAMECENTER | 213.0 ± 47.1 | 185.7 ± 17.6 | 195.5 ± 32.4 | 195.9 ± 32.8 | 185.3 ± 23.9 | 1.15 ± 0.28 | 1.09 ± 0.30 | 1.09 ± 0.30 | 1.15 ± 0.29 |
| VRR_D_G_SAMECENTER | 2239.0 ± 227.0 | 2193.2 ± 37.7 | 2220.6 ± 30.5 | 2202.2 ± 26.1 | 2220.9 ± 42.2 | 1.02 ± 0.10 | 1.01 ± 0.10 | 1.02 ± 0.10 | 1.01 ± 0.10 |
| VRR_F_F_SAMECENTER | 2611.1 ± 131.7 | 2708.1 ± 59.2 | 2691.9 ± 35.5 | 2615.1 ± 88.0 | 2679.7 ± 19.4 | 0.96 ± 0.05 | 0.97 ± 0.05 | 1.00 ± 0.06 | 0.97 ± 0.05 |
| VRR_G_D_SAMECENTER | 2308.2 ± 61.2 | 2423.3 ± 82.8 | 2374.5 ± 202.7 | 2350.4 ± 245.6 | 2273.3 ± 139.4 | 0.95 ± 0.04 | 0.97 ± 0.09 | 0.98 ± 0.11 | 1.02 ± 0.07 |
| VRR_H_P_SAMECENTER | 1245.7 ± 72.4 | 1205.3 ± 69.5 | 1308.4 ± 166.3 | 1305.4 ± 158.3 | 1301.3 ± 97.1 | 1.03 ± 0.08 | 0.95 ± 0.13 | 0.95 ± 0.13 | 0.96 ± 0.09 |
| VRR_I_S_SAMECENTER | 385.9 ± 10.2 | 387.0 ± 73.0 | 313.3 ± 7.5 | 329.4 ± 35.6 | 330.1 ± 30.7 | 1.00 ± 0.19 | 1.23 ± 0.04 | 1.17 ± 0.13 | 1.17 ± 0.11 |
| VRR_P_H_SAMECENTER | 1273.4 ± 92.6 | 1221.1 ± 54.6 | 1250.9 ± 120.9 | 1255.6 ± 116.2 | 1301.3 ± 141.4 | 1.04 ± 0.09 | 1.02 ± 0.12 | 1.01 ± 0.12 | 0.98 ± 0.13 |
| VRR_S_I_SAMECENTER | 368.3 ± 42.0 | 372.5 ± 61.9 | 322.1 ± 23.9 | 322.3 ± 25.6 | 340.3 ± 51.7 | 0.99 ± 0.20 | 1.14 ± 0.16 | 1.14 ± 0.16 | 1.08 ± 0.21 |
| VRR_D_H_SAMECENTER | 4280.5 ± 74.4 | 4305.0 ± 8.2 | 4030.6 ± 152.0 | 4124.0 ± 157.7 | 4067.4 ± 190.0 | 0.99 ± 0.02 | 1.06 ± 0.04 | 1.04 ± 0.04 | 1.05 ± 0.05 |
| VRR_F_G_SAMECENTER | 5472.1 ± 117.4 | 5408.2 ± 194.3 | 5216.2 ± 353.9 | 5247.0 ± 137.4 | 5316.0 ± 152.9 | 1.01 ± 0.04 | 1.05 ± 0.07 | 1.04 ± 0.04 | 1.03 ± 0.04 |
| VRR_G_F_SAMECENTER | 5642.6 ± 161.0 | 5285.0 ± 193.6 | 5086.7 ± 174.5 | 5077.2 ± 220.2 | 5276.5 ± 131.2 | 1.07 ± 0.05 | 1.11 ± 0.05 | 1.11 ± 0.06 | 1.07 ± 0.04 |
| VRR_H_D_SAMECENTER | 4410.0 ± 65.4 | 4258.5 ± 27.9 | 4283.1 ± 107.5 | 4287.8 ± 73.2 | 4316.2 ± 94.8 | 1.04 ± 0.02 | 1.03 ± 0.03 | 1.03 ± 0.02 | 1.02 ± 0.03 |
| VRR_I_P_SAMECENTER | 2428.7 ± 19.7 | 2479.7 ± 86.5 | 2471.5 ± 78.3 | 2437.3 ± 9.8 | 2502.6 ± 27.9 | 0.98 ± 0.04 | 0.98 ± 0.03 | 1.00 ± 0.01 | 0.97 ± 0.01 |
| VRR_J_S_SAMECENTER | 788.4 ± 188.1 | 776.8 ± 158.7 | 917.9 ± 90.9 | 916.1 ± 78.0 | 922.3 ± 44.5 | 1.02 ± 0.32 | 0.86 ± 0.22 | 0.86 ± 0.22 | 0.85 ± 0.21 |
| VRR_P_I_SAMECENTER | 2457.5 ± 130.1 | 2611.6 ± 99.3 | 2415.7 ± 78.7 | 2399.6 ± 68.9 | 2306.1 ± 184.3 | 0.94 ± 0.06 | 1.02 ± 0.06 | 1.02 ± 0.06 | 1.07 ± 0.10 |
| VRR_S_J_SAMECENTER | 911.5 ± 48.8 | 841.1 ± 107.6 | 925.4 ± 41.5 | 925.2 ± 31.7 | 912.3 ± 34.5 | 1.08 ± 0.15 | 0.98 ± 0.07 | 0.99 ± 0.06 | 1.00 ± 0.07 |
| VRR_D_I_SAMECENTER | 6816.3 ± 247.6 | 6775.4 ± 366.6 | 6850.7 ± 435.4 | 6645.1 ± 73.2 | 6873.1 ± 154.3 | 1.01 ± 0.07 | 0.99 ± 0.07 | 1.03 ± 0.04 | 0.99 ± 0.04 |
| VRR_F_H_SAMECENTER | 8403.2 ± 371.6 | 8359.5 ± 359.5 | 8562.9 ± 339.1 | 8595.6 ± 186.7 | 8416.1 ± 130.2 | 1.01 ± 0.06 | 0.98 ± 0.06 | 0.98 ± 0.05 | 1.00 ± 0.05 |
| VRR_G_G_SAMECENTER | 9024.7 ± 200.3 | 8947.9 ± 245.6 | 8936.2 ± 295.2 | 8801.1 ± 60.7 | 8932.8 ± 186.3 | 1.01 ± 0.04 | 1.01 ± 0.04 | 1.03 ± 0.02 | 1.01 ± 0.03 |
| VRR_H_F_SAMECENTER | 8534.2 ± 199.8 | 8368.7 ± 460.4 | 8378.2 ± 294.1 | 8517.4 ± 370.5 | 8373.0 ± 328.8 | 1.02 ± 0.06 | 1.02 ± 0.04 | 1.00 ± 0.05 | 1.02 ± 0.05 |
| VRR_I_D_SAMECENTER | 6750.9 ± 142.6 | 6743.8 ± 383.9 | 6578.9 ± 193.5 | 6437.3 ± 209.3 | 6560.3 ± 253.9 | 1.00 ± 0.06 | 1.03 ± 0.04 | 1.05 ± 0.04 | 1.03 ± 0.05 |
| VRR_J_P_SAMECENTER | 4355.0 ± 121.1 | 4530.6 ± 184.3 | 4158.6 ± 35.5 | 4132.6 ± 73.5 | 4280.9 ± 142.5 | 0.96 ± 0.05 | 1.05 ± 0.03 | 1.05 ± 0.03 | 1.02 ± 0.04 |
| VRR_K_S_SAMECENTER | 1838.9 ± 107.1 | 2041.7 ± 180.2 | 1294.3 ± 107.6 | 861.4 ± 102.4 | 844.3 ± 83.4 | 0.90 ± 0.10 | 1.42 ± 0.14 | 2.13 ± 0.28 | 2.18 ± 0.25 |
| VRR_P_J_SAMECENTER | 4321.4 ± 106.0 | 4057.5 ± 131.9 | 4036.4 ± 138.3 | 4036.3 ± 149.3 | 4259.8 ± 124.5 | 1.07 ± 0.04 | 1.07 ± 0.05 | 1.07 ± 0.05 | 1.01 ± 0.04 |
| VRR_S_K_SAMECENTER | 1748.7 ± 143.8 | 1906.5 ± 77.1 | 1207.1 ± 99.9 | 816.7 ± 33.8 | 803.2 ± 30.7 | 0.92 ± 0.08 | 1.45 ± 0.17 | 2.14 ± 0.20 | 2.18 ± 0.20 |

### Per kernel: double, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 290.5 ± 16.1 | 246.5 ± 4.1 | 242.5 ± 11.6 | 309.8 ± 10.2 | 208.2 ± 11.1 | 1.18 ± 0.07 | 1.20 ± 0.09 | 0.94 ± 0.06 | 1.40 ± 0.11 |
| HRR_D_P | 518.2 ± 11.1 | 537.3 ± 35.6 | 487.9 ± 24.0 | 595.4 ± 22.0 | 406.1 ± 10.0 | 0.96 ± 0.07 | 1.06 ± 0.06 | 0.87 ± 0.04 | 1.28 ± 0.04 |
| HRR_P_D | 543.1 ± 41.8 | 526.1 ± 46.4 | 465.6 ± 39.8 | 586.4 ± 49.7 | 450.4 ± 38.4 | 1.03 ± 0.12 | 1.17 ± 0.13 | 0.93 ± 0.11 | 1.21 ± 0.14 |
| HRR_D_D | 2056.1 ± 77.2 | 1435.6 ± 81.0 | 1209.9 ± 33.0 | 1346.5 ± 112.9 | 947.1 ± 16.3 | 1.43 ± 0.10 | 1.70 ± 0.08 | 1.53 ± 0.14 | 2.17 ± 0.09 |
| HRR_F_P | 1698.3 ± 201.9 | 1190.4 ± 76.2 | 984.6 ± 22.5 | 1098.8 ± 46.7 | 813.4 ± 41.6 | 1.43 ± 0.19 | 1.72 ± 0.21 | 1.55 ± 0.20 | 2.09 ± 0.27 |
| HRR_P_F | 1805.9 ± 135.2 | 1107.3 ± 37.3 | 941.7 ± 37.2 | 1030.3 ± 93.1 | 775.8 ± 23.5 | 1.63 ± 0.13 | 1.92 ± 0.16 | 1.75 ± 0.21 | 2.33 ± 0.19 |
| HRR_D_F | 5136.1 ± 23.5 | 3561.4 ± 328.3 | 3240.6 ± 135.4 | 3213.4 ± 86.6 | 2286.1 ± 39.9 | 1.44 ± 0.13 | 1.58 ± 0.07 | 1.60 ± 0.04 | 2.25 ± 0.04 |
| HRR_F_D | 4854.1 ± 262.2 | 3493.1 ± 60.4 | 2937.2 ± 155.0 | 3120.2 ± 248.8 | 2177.1 ± 67.9 | 1.39 ± 0.08 | 1.65 ± 0.12 | 1.56 ± 0.15 | 2.23 ± 0.14 |
| HRR_G_P | 3360.8 ± 352.4 | 2451.5 ± 76.8 | 1858.4 ± 54.9 | 2109.8 ± 200.7 | 1579.6 ± 51.1 | 1.37 ± 0.15 | 1.81 ± 0.20 | 1.59 ± 0.23 | 2.13 ± 0.23 |
| HRR_P_G | 3409.6 ± 364.3 | 2534.6 ± 138.1 | 1873.1 ± 54.4 | 2145.7 ± 76.2 | 1586.9 ± 30.3 | 1.35 ± 0.16 | 1.82 ± 0.20 | 1.59 ± 0.18 | 2.15 ± 0.23 |
| HRR_D_G | 8952.4 ± 54.6 | 6898.9 ± 105.3 | 6015.6 ± 152.8 | 5910.4 ± 217.9 | 4025.2 ± 56.6 | 1.30 ± 0.02 | 1.49 ± 0.04 | 1.51 ± 0.06 | 2.22 ± 0.03 |
| HRR_F_F | 9349.9 ± 999.2 | 8140.0 ± 520.7 | 7915.9 ± 164.9 | 7243.3 ± 652.9 | 5322.6 ± 56.1 | 1.15 ± 0.14 | 1.18 ± 0.13 | 1.29 ± 0.18 | 1.76 ± 0.19 |
| HRR_G_D | 8271.2 ± 533.1 | 6791.7 ± 121.1 | 5879.7 ± 30.8 | 5658.9 ± 143.2 | 3931.3 ± 143.5 | 1.22 ± 0.08 | 1.41 ± 0.09 | 1.46 ± 0.10 | 2.10 ± 0.16 |
| HRR_H_P | 5446.7 ± 138.0 | 4931.2 ± 93.4 | 3694.8 ± 136.8 | 3663.0 ± 135.5 | 2953.3 ± 111.9 | 1.10 ± 0.03 | 1.47 ± 0.07 | 1.49 ± 0.07 | 1.84 ± 0.08 |
| HRR_P_H | 6612.1 ± 225.1 | 5121.9 ± 501.9 | 3699.3 ± 47.4 | 3699.0 ± 298.3 | 2940.1 ± 73.8 | 1.29 ± 0.13 | 1.79 ± 0.07 | 1.79 ± 0.16 | 2.25 ± 0.10 |
| HRR_D_H | 13833.0 ± 2035.7 | 11788.6 ± 546.6 | 9899.6 ± 418.8 | 8733.3 ± 840.7 | 6837.9 ± 57.9 | 1.17 ± 0.18 | 1.40 ± 0.21 | 1.58 ± 0.28 | 2.02 ± 0.30 |
| HRR_F_G | 16539.9 ± 1789.3 | 13465.2 ± 592.9 | 11298.2 ± 446.7 | 10207.1 ± 885.5 | 8189.5 ± 111.8 | 1.23 ± 0.14 | 1.46 ± 0.17 | 1.62 ± 0.22 | 2.02 ± 0.22 |
| HRR_G_F | 16333.4 ± 1218.7 | 14047.8 ± 475.5 | 13363.1 ± 235.0 | 12943.9 ± 798.6 | 9176.4 ± 99.3 | 1.16 ± 0.10 | 1.22 ± 0.09 | 1.26 ± 0.12 | 1.78 ± 0.13 |
| HRR_H_D | 14122.3 ± 412.9 | 11715.5 ± 666.8 | 9952.2 ± 262.2 | 8911.0 ± 462.2 | 6801.8 ± 117.3 | 1.21 ± 0.08 | 1.42 ± 0.06 | 1.58 ± 0.09 | 2.08 ± 0.07 |
| HRR_I_P | 8968.0 ± 301.8 | 8041.2 ± 53.3 | 5753.5 ± 227.5 | 5460.5 ± 347.8 | 4687.5 ± 149.4 | 1.12 ± 0.04 | 1.56 ± 0.08 | 1.64 ± 0.12 | 1.91 ± 0.09 |
| HRR_P_I | 9123.2 ± 683.0 | 8427.3 ± 251.5 | 6586.5 ± 152.6 | 6309.6 ± 146.5 | 4534.0 ± 244.5 | 1.08 ± 0.09 | 1.39 ± 0.11 | 1.45 ± 0.11 | 2.01 ± 0.19 |
| HRR_D_I | 20716.0 ± 88.1 | 18110.3 ± 955.7 | 14847.0 ± 130.8 | 13584.1 ± 407.7 | 10471.1 ± 102.8 | 1.14 ± 0.06 | 1.40 ± 0.01 | 1.53 ± 0.05 | 1.98 ± 0.02 |
| HRR_F_H | 23861.6 ± 223.6 | 21946.3 ± 581.4 | 19224.5 ± 515.8 | 19454.8 ± 813.3 | 15347.5 ± 3008.7 | 1.09 ± 0.03 | 1.24 ± 0.04 | 1.23 ± 0.05 | 1.55 ± 0.31 |
| HRR_G_G | 27028.3 ± 2759.4 | 21932.8 ± 353.7 | 23082.9 ± 629.0 | 20869.3 ± 529.1 | 15939.7 ± 1768.5 | 1.23 ± 0.13 | 1.17 ± 0.12 | 1.30 ± 0.14 | 1.70 ± 0.26 |
| HRR_H_F | 26451.2 ± 867.3 | 22052.5 ± 573.1 | 21023.6 ± 430.8 | 18429.6 ± 1544.6 | 13294.0 ± 72.1 | 1.20 ± 0.05 | 1.26 ± 0.05 | 1.44 ± 0.13 | 1.99 ± 0.07 |
| HRR_I_D | 21523.6 ± 1422.0 | 19278.6 ± 1136.2 | 15856.9 ± 1016.7 | 14320.1 ± 655.9 | 10294.8 ± 221.6 | 1.12 ± 0.10 | 1.36 ± 0.12 | 1.50 ± 0.12 | 2.09 ± 0.15 |
| HRR_J_P | 13968.3 ± 507.7 | 12182.3 ± 189.5 | 9533.1 ± 57.2 | 8499.2 ± 427.9 | 7621.2 ± 229.5 | 1.15 ± 0.05 | 1.47 ± 0.05 | 1.64 ± 0.10 | 1.83 ± 0.09 |
| HRR_P_J | 14722.8 ± 1406.5 | 13226.4 ± 466.4 | 10222.2 ± 176.4 | 9397.9 ± 498.1 | 7561.2 ± 117.0 | 1.11 ± 0.11 | 1.44 ± 0.14 | 1.57 ± 0.17 | 1.95 ± 0.19 |
| HRR_P_P_SAMECENTER | 182.8 ± 15.2 | 181.6 ± 12.8 | 178.7 ± 22.2 | 181.4 ± 28.3 | 179.4 ± 7.9 | 1.01 ± 0.11 | 1.02 ± 0.15 | 1.01 ± 0.18 | 1.02 ± 0.10 |
| HRR_D_P_SAMECENTER | 378.7 ± 26.8 | 359.0 ± 13.9 | 354.1 ± 17.4 | 351.0 ± 14.9 | 259.3 ± 16.1 | 1.05 ± 0.09 | 1.07 ± 0.09 | 1.08 ± 0.09 | 1.46 ± 0.14 |
| HRR_P_D_SAMECENTER | 379.4 ± 14.2 | 367.4 ± 5.8 | 350.5 ± 15.2 | 350.7 ± 12.7 | 260.0 ± 10.9 | 1.03 ± 0.04 | 1.08 ± 0.06 | 1.08 ± 0.06 | 1.46 ± 0.08 |
| HRR_D_D_SAMECENTER | 619.0 ± 15.3 | 652.1 ± 41.3 | 610.0 ± 11.8 | 593.1 ± 14.3 | 534.3 ± 6.9 | 0.95 ± 0.06 | 1.01 ± 0.03 | 1.04 ± 0.04 | 1.16 ± 0.03 |
| HRR_F_P_SAMECENTER | 562.3 ± 24.5 | 547.4 ± 36.7 | 544.6 ± 4.0 | 537.1 ± 13.0 | 453.2 ± 7.5 | 1.03 ± 0.08 | 1.03 ± 0.05 | 1.05 ± 0.05 | 1.24 ± 0.06 |
| HRR_P_F_SAMECENTER | 550.3 ± 21.1 | 567.6 ± 22.4 | 549.8 ± 30.5 | 537.2 ± 28.3 | 444.3 ± 8.3 | 0.97 ± 0.05 | 1.00 ± 0.07 | 1.02 ± 0.07 | 1.24 ± 0.05 |
| HRR_D_F_SAMECENTER | 1468.5 ± 74.3 | 1443.9 ± 45.1 | 1403.7 ± 49.8 | 1402.9 ± 41.8 | 1361.7 ± 24.8 | 1.02 ± 0.06 | 1.05 ± 0.06 | 1.05 ± 0.06 | 1.08 ± 0.06 |
| HRR_F_D_SAMECENTER | 1492.2 ± 51.1 | 1415.2 ± 10.1 | 1421.6 ± 35.9 | 1414.1 ± 16.9 | 1328.4 ± 31.5 | 1.05 ± 0.04 | 1.05 ± 0.04 | 1.06 ± 0.04 | 1.12 ± 0.05 |
| HRR_G_P_SAMECENTER | 1037.4 ± 89.2 | 985.8 ± 34.5 | 983.0 ± 49.4 | 983.7 ± 45.0 | 872.4 ± 71.2 | 1.05 ± 0.10 | 1.06 ± 0.11 | 1.05 ± 0.10 | 1.19 ± 0.14 |
| HRR_P_G_SAMECENTER | 1007.0 ± 28.8 | 986.1 ± 37.5 | 971.8 ± 19.1 | 973.3 ± 23.2 | 936.3 ± 59.2 | 1.02 ± 0.05 | 1.04 ± 0.04 | 1.03 ± 0.04 | 1.08 ± 0.07 |
| HRR_D_G_SAMECENTER | 3113.0 ± 158.5 | 2926.9 ± 56.3 | 3041.7 ± 52.3 | 3037.0 ± 77.3 | 2718.6 ± 167.6 | 1.06 ± 0.06 | 1.02 ± 0.05 | 1.02 ± 0.06 | 1.15 ± 0.09 |
| HRR_F_F_SAMECENTER | 3448.8 ± 52.4 | 3403.2 ± 29.8 | 3397.6 ± 13.4 | 3441.9 ± 24.1 | 3014.9 ± 17.7 | 1.01 ± 0.02 | 1.02 ± 0.02 | 1.00 ± 0.02 | 1.14 ± 0.02 |
| HRR_G_D_SAMECENTER | 2911.8 ± 23.0 | 2914.2 ± 72.1 | 2951.6 ± 78.2 | 2950.6 ± 85.5 | 2661.1 ± 37.3 | 1.00 ± 0.03 | 0.99 ± 0.03 | 0.99 ± 0.03 | 1.09 ± 0.02 |
| HRR_H_P_SAMECENTER | 2108.0 ± 58.0 | 2021.9 ± 24.2 | 1995.4 ± 26.6 | 1996.4 ± 19.9 | 1762.2 ± 15.7 | 1.04 ± 0.03 | 1.06 ± 0.03 | 1.06 ± 0.03 | 1.20 ± 0.03 |
| HRR_P_H_SAMECENTER | 2014.7 ± 57.3 | 2035.1 ± 57.8 | 2056.0 ± 87.2 | 2037.6 ± 90.1 | 1782.0 ± 12.3 | 0.99 ± 0.04 | 0.98 ± 0.05 | 0.99 ± 0.05 | 1.13 ± 0.03 |
| HRR_D_H_SAMECENTER | 5685.3 ± 335.0 | 5642.6 ± 263.5 | 5612.9 ± 220.8 | 5617.1 ± 255.3 | 4633.0 ± 163.9 | 1.01 ± 0.08 | 1.01 ± 0.07 | 1.01 ± 0.08 | 1.23 ± 0.08 |
| HRR_F_G_SAMECENTER | 6724.4 ± 391.4 | 6542.2 ± 315.1 | 6539.7 ± 331.5 | 6519.6 ± 308.1 | 5718.9 ± 70.7 | 1.03 ± 0.08 | 1.03 ± 0.08 | 1.03 ± 0.08 | 1.18 ± 0.07 |
| HRR_G_F_SAMECENTER | 6265.7 ± 95.2 | 6176.8 ± 3.0 | 6124.7 ± 57.9 | 6119.8 ± 41.4 | 5646.5 ± 90.4 | 1.01 ± 0.02 | 1.02 ± 0.02 | 1.02 ± 0.02 | 1.11 ± 0.02 |
| HRR_H_D_SAMECENTER | 5409.8 ± 460.9 | 5404.6 ± 313.2 | 5396.2 ± 310.9 | 5371.3 ± 361.9 | 4773.9 ± 149.9 | 1.00 ± 0.10 | 1.00 ± 0.10 | 1.01 ± 0.11 | 1.13 ± 0.10 |
| HRR_I_P_SAMECENTER | 3915.1 ± 197.7 | 3890.9 ± 201.9 | 3728.2 ± 94.1 | 3742.1 ± 81.7 | 3102.0 ± 232.1 | 1.01 ± 0.07 | 1.05 ± 0.06 | 1.05 ± 0.06 | 1.26 ± 0.11 |
| HRR_P_I_SAMECENTER | 4107.7 ± 8.8 | 4058.2 ± 154.8 | 3788.8 ± 76.3 | 3792.6 ± 104.4 | 3023.8 ± 42.9 | 1.01 ± 0.04 | 1.08 ± 0.02 | 1.08 ± 0.03 | 1.36 ± 0.02 |
| HRR_D_I_SAMECENTER | 9102.3 ± 732.9 | 9287.2 ± 201.1 | 7842.4 ± 219.7 | 7366.8 ± 100.3 | 7061.7 ± 25.4 | 0.98 ± 0.08 | 1.16 ± 0.10 | 1.24 ± 0.10 | 1.29 ± 0.10 |
| HRR_F_H_SAMECENTER | 11193.9 ± 603.5 | 11356.4 ± 546.2 | 9957.5 ± 269.3 | 9172.2 ± 139.4 | 8833.1 ± 130.7 | 0.99 ± 0.07 | 1.12 ± 0.07 | 1.22 ± 0.07 | 1.27 ± 0.07 |
| HRR_G_G_SAMECENTER | 12203.7 ± 173.5 | 12041.4 ± 130.2 | 10624.8 ± 30.1 | 9782.9 ± 119.2 | 9508.5 ± 280.5 | 1.01 ± 0.02 | 1.15 ± 0.02 | 1.25 ± 0.02 | 1.28 ± 0.04 |
| HRR_H_F_SAMECENTER | 11300.0 ± 585.5 | 11324.0 ± 477.8 | 9809.0 ± 315.9 | 9259.3 ± 89.1 | 8699.4 ± 144.5 | 1.00 ± 0.07 | 1.15 ± 0.07 | 1.22 ± 0.06 | 1.30 ± 0.07 |
| HRR_I_D_SAMECENTER | 9815.8 ± 152.6 | 9678.0 ± 180.4 | 7965.0 ± 63.4 | 7466.8 ± 71.1 | 7352.5 ± 316.4 | 1.01 ± 0.02 | 1.23 ± 0.02 | 1.31 ± 0.02 | 1.34 ± 0.06 |
| HRR_J_P_SAMECENTER | 6809.8 ± 334.3 | 6843.0 ± 427.1 | 5592.1 ± 62.7 | 4875.8 ± 167.3 | 4732.2 ± 154.8 | 1.00 ± 0.08 | 1.22 ± 0.06 | 1.40 ± 0.08 | 1.44 ± 0.08 |
| HRR_P_J_SAMECENTER | 6605.9 ± 79.7 | 7181.1 ± 140.2 | 5539.1 ± 180.1 | 4839.4 ± 49.1 | 4517.6 ± 134.5 | 0.92 ± 0.02 | 1.19 ± 0.04 | 1.37 ± 0.02 | 1.46 ± 0.05 |
| VRR_P_S | 106.3 ± 9.9 | 97.1 ± 7.2 | 97.0 ± 7.5 | 102.8 ± 9.5 | 102.6 ± 8.6 | 1.09 ± 0.13 | 1.10 ± 0.13 | 1.03 ± 0.14 | 1.04 ± 0.13 |
| VRR_S_P | 106.9 ± 10.3 | 97.9 ± 6.6 | 98.9 ± 8.1 | 103.7 ± 9.3 | 103.4 ± 8.7 | 1.09 ± 0.13 | 1.08 ± 0.14 | 1.03 ± 0.14 | 1.03 ± 0.13 |
| VRR_D_S | 131.3 ± 15.3 | 138.7 ± 12.3 | 126.4 ± 16.2 | 143.3 ± 14.6 | 147.2 ± 12.9 | 0.95 ± 0.14 | 1.04 ± 0.18 | 0.92 ± 0.14 | 0.89 ± 0.13 |
| VRR_P_P | 200.0 ± 1.1 | 171.4 ± 4.4 | 171.3 ± 6.7 | 217.5 ± 3.9 | 223.8 ± 3.9 | 1.17 ± 0.03 | 1.17 ± 0.05 | 0.92 ± 0.02 | 0.89 ± 0.02 |
| VRR_S_D | 118.1 ± 1.9 | 120.4 ± 2.7 | 117.2 ± 1.2 | 134.4 ± 5.7 | 132.9 ± 2.6 | 0.98 ± 0.03 | 1.01 ± 0.02 | 0.88 ± 0.04 | 0.89 ± 0.02 |
| VRR_D_P | 869.4 ± 102.2 | 392.5 ± 4.4 | 377.9 ± 9.6 | 410.7 ± 29.0 | 414.9 ± 28.1 | 2.21 ± 0.26 | 2.30 ± 0.28 | 2.12 ± 0.29 | 2.10 ± 0.28 |
| VRR_F_S | 299.0 ± 16.8 | 300.8 ± 16.8 | 264.1 ± 14.8 | 273.3 ± 17.8 | 273.9 ± 18.5 | 0.99 ± 0.08 | 1.13 ± 0.09 | 1.09 ± 0.09 | 1.09 ± 0.10 |
| VRR_P_D | 642.2 ± 102.8 | 408.8 ± 14.1 | 413.4 ± 10.1 | 444.0 ± 21.8 | 449.9 ± 32.3 | 1.57 ± 0.26 | 1.55 ± 0.25 | 1.45 ± 0.24 | 1.43 ± 0.25 |
| VRR_S_F | 291.0 ± 2.5 | 299.6 ± 9.7 | 254.3 ± 4.8 | 258.7 ± 5.7 | 259.0 ± 3.5 | 0.97 ± 0.03 | 1.14 ± 0.02 | 1.12 ± 0.03 | 1.12 ± 0.02 |
| VRR_D_D | 3115.3 ± 428.1 | 1784.0 ± 265.6 | 1419.4 ± 130.7 | 1145.4 ± 27.4 | 1178.4 ± 8.9 | 1.75 ± 0.35 | 2.19 ± 0.36 | 2.72 ± 0.38 | 2.64 ± 0.36 |
| VRR_F_P | 2202.2 ± 33.6 | 1006.2 ± 46.3 | 833.5 ± 19.2 | 757.4 ± 35.3 | 756.5 ± 30.4 | 2.19 ± 0.11 | 2.64 ± 0.07 | 2.91 ± 0.14 | 2.91 ± 0.13 |
| VRR_G_S | 795.6 ± 62.7 | 680.2 ± 21.6 | 515.5 ± 6.0 | 510.2 ± 4.4 | 512.7 ± 6.2 | 1.17 ± 0.10 | 1.54 ± 0.12 | 1.56 ± 0.12 | 1.55 ± 0.12 |
| VRR_P_F | 2114.0 ± 299.7 | 1038.3 ± 126.4 | 1000.9 ± 83.9 | 986.7 ± 44.6 | 971.2 ± 34.6 | 2.04 ± 0.38 | 2.11 ± 0.35 | 2.14 ± 0.32 | 2.18 ± 0.32 |
| VRR_S_G | 798.3 ± 52.6 | 672.5 ± 24.9 | 537.4 ± 36.7 | 531.4 ± 29.6 | 531.0 ± 23.8 | 1.19 ± 0.09 | 1.49 ± 0.14 | 1.50 ± 0.13 | 1.50 ± 0.12 |
| VRR_D_F | 7025.2 ± 349.0 | 4671.2 ± 164.4 | 4260.5 ± 53.8 | 3516.2 ± 124.8 | 3735.2 ± 157.2 | 1.50 ± 0.09 | 1.65 ± 0.08 | 2.00 ± 0.12 | 1.88 ± 0.12 |
| VRR_F_D | 7906.2 ± 366.0 | 4376.7 ± 266.9 | 3435.7 ± 207.2 | 2874.8 ± 122.6 | 2925.7 ± 76.7 | 1.81 ± 0.14 | 2.30 ± 0.17 | 2.75 ± 0.17 | 2.70 ± 0.14 |
| VRR_G_P | 5206.2 ± 282.4 | 2307.1 ± 171.5 | 2044.5 ± 6.0 | 1451.6 ± 16.1 | 1454.5 ± 36.5 | 2.26 ± 0.21 | 2.55 ± 0.14 | 3.59 ± 0.20 | 3.58 ± 0.21 |
| VRR_H_S | 1424.4 ± 104.7 | 1262.6 ± 21.6 | 940.9 ± 9.1 | 951.3 ± 6.9 | 962.2 ± 10.1 | 1.13 ± 0.09 | 1.51 ± 0.11 | 1.50 ± 0.11 | 1.48 ± 0.11 |
| VRR_P_G | 3573.0 ± 476.6 | 2374.4 ± 103.4 | 2241.9 ± 47.4 | 1874.5 ± 119.3 | 1824.8 ± 159.9 | 1.50 ± 0.21 | 1.59 ± 0.22 | 1.91 ± 0.28 | 1.96 ± 0.31 |
| VRR_S_H | 1526.5 ± 95.3 | 1277.7 ± 13.6 | 934.2 ± 5.8 | 974.3 ± 1.5 | 968.9 ± 4.6 | 1.19 ± 0.08 | 1.63 ± 0.10 | 1.57 ± 0.10 | 1.58 ± 0.10 |
| VRR_D_G | 12738.7 ± 197.6 | 8954.3 ± 444.3 | 8037.3 ± 636.2 | 7076.7 ± 419.4 | 8167.5 ± 152.7 | 1.42 ± 0.07 | 1.58 ± 0.13 | 1.80 ± 0.11 | 1.56 ± 0.04 |
| VRR_F_F | 15898.0 ± 139.3 | 11235.6 ± 491.7 | 8204.8 ± 187.2 | 6406.2 ± 97.1 | 6446.7 ± 210.1 | 1.41 ± 0.06 | 1.94 ± 0.05 | 2.48 ± 0.04 | 2.47 ± 0.08 |
| VRR_G_D | 15274.8 ± 1319.0 | 7866.9 ± 135.6 | 6069.8 ± 181.2 | 5044.5 ± 111.7 | 4973.2 ± 194.0 | 1.94 ± 0.17 | 2.52 ± 0.23 | 3.03 ± 0.27 | 3.07 ± 0.29 |
| VRR_H_P | 13904.7 ± 8163.6 | 4603.3 ± 131.2 | 4092.1 ± 71.7 | 2710.8 ± 192.9 | 2776.4 ± 212.3 | 3.02 ± 1.78 | 3.40 ± 2.00 | 5.13 ± 3.03 | 5.01 ± 2.97 |
| VRR_I_S | 2624.9 ± 105.2 | 2370.1 ± 53.6 | 1495.8 ± 6.3 | 1507.3 ± 12.0 | 1527.5 ± 19.9 | 1.11 ± 0.05 | 1.75 ± 0.07 | 1.74 ± 0.07 | 1.72 ± 0.07 |
| VRR_P_H | 7406.2 ± 123.0 | 4841.6 ± 338.2 | 4179.9 ± 147.1 | 3537.1 ± 91.2 | 3570.5 ± 132.3 | 1.53 ± 0.11 | 1.77 ± 0.07 | 2.09 ± 0.06 | 2.07 ± 0.08 |
| VRR_S_I | 2754.4 ± 69.1 | 2340.0 ± 147.1 | 1503.8 ± 42.1 | 1529.2 ± 8.3 | 1517.5 ± 13.4 | 1.18 ± 0.08 | 1.83 ± 0.07 | 1.80 ± 0.05 | 1.82 ± 0.05 |
| VRR_D_H | 23109.6 ± 42.4 | 14483.6 ± 369.5 | 14023.8 ± 349.6 | 11363.3 ± 755.7 | 11033.9 ± 421.4 | 1.60 ± 0.04 | 1.65 ± 0.04 | 2.03 ± 0.14 | 2.09 ± 0.08 |
| VRR_F_G | 30959.9 ± 326.3 | 24951.5 ± 605.5 | 16048.5 ± 461.1 | 10958.1 ± 535.7 | 11197.0 ± 437.7 | 1.24 ± 0.03 | 1.93 ± 0.06 | 2.83 ± 0.14 | 2.77 ± 0.11 |
| VRR_G_F | 35259.3 ± 580.4 | 19994.8 ± 1006.2 | 15288.9 ± 1041.6 | 9843.8 ± 862.9 | 9854.5 ± 1055.4 | 1.76 ± 0.09 | 2.31 ± 0.16 | 3.58 ± 0.32 | 3.58 ± 0.39 |
| VRR_H_D | 32296.6 ± 359.1 | 13373.6 ± 527.1 | 9730.8 ± 253.0 | 7425.0 ± 311.2 | 7375.0 ± 296.9 | 2.41 ± 0.10 | 3.32 ± 0.09 | 4.35 ± 0.19 | 4.38 ± 0.18 |
| VRR_I_P | 19942.2 ± 114.9 | 7215.8 ± 66.3 | 6991.5 ± 384.6 | 4459.9 ± 201.4 | 4475.0 ± 310.3 | 2.76 ± 0.03 | 2.85 ± 0.16 | 4.47 ± 0.20 | 4.46 ± 0.31 |
| VRR_J_S | 4346.8 ± 186.8 | 4190.6 ± 331.2 | 3081.9 ± 133.7 | 2421.9 ± 43.6 | 2444.2 ± 21.8 | 1.04 ± 0.09 | 1.41 ± 0.09 | 1.79 ± 0.08 | 1.78 ± 0.08 |
| VRR_P_I | 12187.3 ± 159.9 | 7403.6 ± 39.7 | 7117.4 ± 160.6 | 5465.2 ± 234.2 | 5588.6 ± 249.4 | 1.65 ± 0.02 | 1.71 ± 0.04 | 2.23 ± 0.10 | 2.18 ± 0.10 |
| VRR_S_J | 4605.7 ± 133.5 | 4083.6 ± 66.7 | 2936.9 ± 49.6 | 2398.7 ± 6.3 | 2421.6 ± 36.6 | 1.13 ± 0.04 | 1.57 ± 0.05 | 1.92 ± 0.06 | 1.90 ± 0.06 |
| VRR_D_I | 38371.6 ± 287.6 | 21902.0 ± 693.1 | 21425.6 ± 399.2 | 16483.5 ± 626.9 | 15751.8 ± 389.7 | 1.75 ± 0.06 | 1.79 ± 0.04 | 2.33 ± 0.09 | 2.44 ± 0.06 |
| VRR_F_H | 54567.8 ± 558.7 | 39349.1 ± 347.7 | 25618.7 ± 1683.7 | 19441.8 ± 1999.0 | 19074.4 ± 1191.3 | 1.39 ± 0.02 | 2.13 ± 0.14 | 2.81 ± 0.29 | 2.86 ± 0.18 |
| VRR_G_G | 74360.1 ± 15064.7 | 45607.0 ± 523.9 | 25463.5 ± 251.1 | 15947.5 ± 274.0 | 15959.4 ± 257.5 | 1.63 ± 0.33 | 2.92 ± 0.59 | 4.66 ± 0.95 | 4.66 ± 0.95 |
| VRR_H_F | 68581.8 ± 87.5 | 34123.6 ± 146.2 | 22427.4 ± 96.0 | 12859.2 ± 433.5 | 13428.0 ± 447.7 | 2.01 ± 0.01 | 3.06 ± 0.01 | 5.33 ± 0.18 | 5.11 ± 0.17 |
| VRR_I_D | 65312.3 ± 13633.9 | 20264.3 ± 505.9 | 15283.2 ± 596.3 | 9802.2 ± 561.6 | 10137.2 ± 1011.3 | 3.22 ± 0.68 | 4.27 ± 0.91 | 6.66 ± 1.44 | 6.44 ± 1.49 |
| VRR_J_P | 32503.9 ± 666.9 | 11437.9 ± 324.2 | 10008.1 ± 117.9 | 6552.0 ± 126.4 | 6715.4 ± 93.6 | 2.84 ± 0.10 | 3.25 ± 0.08 | 4.96 ± 0.14 | 4.84 ± 0.12 |
| VRR_K_S | 7202.6 ± 111.7 | 7085.1 ± 317.6 | 4631.4 ± 48.9 | 3689.6 ± 39.3 | 3756.4 ± 54.5 | 1.02 ± 0.05 | 1.56 ± 0.03 | 1.95 ± 0.04 | 1.92 ± 0.04 |
| VRR_P_J | 20657.1 ± 106.4 | 11919.0 ± 239.4 | 10859.9 ± 558.0 | 8064.9 ± 466.1 | 8446.0 ± 374.0 | 1.73 ± 0.04 | 1.90 ± 0.10 | 2.56 ± 0.15 | 2.45 ± 0.11 |
| VRR_S_K | 6958.1 ± 121.6 | 6876.1 ± 349.0 | 4282.8 ± 211.2 | 3656.3 ± 71.4 | 3684.4 ± 118.4 | 1.01 ± 0.05 | 1.62 ± 0.09 | 1.90 ± 0.05 | 1.89 ± 0.07 |
| VRR_P_S_SAMECENTER | 93.5 ± 0.9 | 91.2 ± 1.1 | 90.9 ± 1.5 | 89.4 ± 1.1 | 92.1 ± 4.0 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.05 ± 0.02 | 1.02 ± 0.04 |
| VRR_S_P_SAMECENTER | 87.8 ± 8.6 | 85.5 ± 9.5 | 86.8 ± 4.0 | 88.4 ± 0.5 | 90.5 ± 2.4 | 1.03 ± 0.15 | 1.01 ± 0.11 | 0.99 ± 0.10 | 0.97 ± 0.10 |
| VRR_D_S_SAMECENTER | 144.3 ± 1.5 | 150.0 ± 2.3 | 148.7 ± 7.6 | 143.5 ± 0.9 | 144.0 ± 1.2 | 0.96 ± 0.02 | 0.97 ± 0.05 | 1.01 ± 0.01 | 1.00 ± 0.01 |
| VRR_P_P_SAMECENTER | 170.5 ± 19.4 | 163.1 ± 12.7 | 165.0 ± 14.3 | 167.4 ± 11.5 | 166.0 ± 14.6 | 1.05 ± 0.14 | 1.03 ± 0.15 | 1.02 ± 0.14 | 1.03 ± 0.15 |
| VRR_S_D_SAMECENTER | 135.5 ± 13.8 | 140.6 ± 14.3 | 136.1 ± 10.3 | 134.1 ± 13.1 | 133.7 ± 13.7 | 0.96 ± 0.14 | 1.00 ± 0.13 | 1.01 ± 0.14 | 1.01 ± 0.15 |
| VRR_D_P_SAMECENTER | 293.0 ± 6.5 | 294.3 ± 11.9 | 288.6 ± 9.0 | 289.1 ± 8.4 | 302.0 ± 7.9 | 1.00 ± 0.05 | 1.02 ± 0.04 | 1.01 ± 0.04 | 0.97 ± 0.03 |
| VRR_F_S_SAMECENTER | 245.2 ± 22.1 | 224.6 ± 9.9 | 219.9 ± 6.8 | 221.7 ± 9.8 | 226.5 ± 16.1 | 1.09 ± 0.11 | 1.12 ± 0.11 | 1.11 ± 0.11 | 1.08 ± 0.12 |
| VRR_P_D_SAMECENTER | 269.4 ± 29.1 | 273.7 ± 30.9 | 270.2 ± 25.9 | 271.0 ± 24.1 | 293.5 ± 61.5 | 0.98 ± 0.15 | 1.00 ± 0.14 | 0.99 ± 0.14 | 0.92 ± 0.22 |
| VRR_S_F_SAMECENTER | 246.7 ± 29.1 | 229.8 ± 12.5 | 226.1 ± 10.3 | 229.7 ± 14.5 | 230.7 ± 11.6 | 1.07 ± 0.14 | 1.09 ± 0.14 | 1.07 ± 0.14 | 1.07 ± 0.14 |
| VRR_D_D_SAMECENTER | 665.2 ± 38.9 | 625.4 ± 13.5 | 621.7 ± 27.6 | 623.8 ± 8.0 | 625.1 ± 17.6 | 1.06 ± 0.07 | 1.07 ± 0.08 | 1.07 ± 0.06 | 1.06 ± 0.07 |
| VRR_F_P_SAMECENTER | 491.3 ± 32.8 | 490.1 ± 24.7 | 509.5 ± 35.0 | 492.2 ± 26.5 | 490.7 ± 21.8 | 1.00 ± 0.08 | 0.96 ± 0.09 | 1.00 ± 0.09 | 1.00 ± 0.08 |
| VRR_G_S_SAMECENTER | 248.2 ± 10.4 | 258.6 ± 7.8 | 262.5 ± 22.0 | 262.8 ± 23.6 | 249.2 ± 10.3 | 0.96 ± 0.05 | 0.95 ± 0.09 | 0.94 ± 0.09 | 1.00 ± 0.06 |
| VRR_P_F_SAMECENTER | 539.5 ± 48.8 | 556.8 ± 41.0 | 554.0 ± 48.8 | 583.5 ± 29.9 | 541.1 ± 41.6 | 0.97 ± 0.11 | 0.97 ± 0.12 | 0.92 ± 0.10 | 1.00 ± 0.12 |
| VRR_S_G_SAMECENTER | 253.1 ± 21.6 | 263.5 ± 25.1 | 247.9 ± 1.5 | 243.1 ± 2.9 | 241.8 ± 5.3 | 0.96 ± 0.12 | 1.02 ± 0.09 | 1.04 ± 0.09 | 1.05 ± 0.09 |
| VRR_D_F_SAMECENTER | 1973.6 ± 44.8 | 2004.8 ± 21.5 | 1977.8 ± 21.1 | 1971.4 ± 23.8 | 1957.8 ± 44.2 | 0.98 ± 0.02 | 1.00 ± 0.03 | 1.00 ± 0.03 | 1.01 ± 0.03 |
| VRR_F_D_SAMECENTER | 1949.3 ± 27.4 | 1997.3 ± 39.5 | 1957.3 ± 15.6 | 1937.3 ± 7.2 | 1953.9 ± 33.2 | 0.98 ± 0.02 | 1.00 ± 0.02 | 1.01 ± 0.01 | 1.00 ± 0.02 |
| VRR_G_P_SAMECENTER | 983.5 ± 39.2 | 1049.8 ± 53.0 | 983.3 ± 23.7 | 992.8 ± 19.6 | 987.3 ± 34.9 | 0.94 ± 0.06 | 1.00 ± 0.05 | 0.99 ± 0.04 | 1.00 ± 0.05 |
| VRR_H_S_SAMECENTER | 494.1 ± 54.6 | 451.5 ± 27.8 | 460.8 ± 29.1 | 463.9 ± 32.3 | 471.4 ± 47.4 | 1.09 ± 0.14 | 1.07 ± 0.14 | 1.06 ± 0.14 | 1.05 ± 0.16 |
| VRR_P_G_SAMECENTER | 1037.0 ± 76.1 | 1055.9 ± 22.0 | 1036.9 ± 41.7 | 1023.9 ± 45.0 | 1024.6 ± 39.5 | 0.98 ± 0.07 | 1.00 ± 0.08 | 1.01 ± 0.09 | 1.01 ± 0.08 |
| VRR_S_H_SAMECENTER | 470.0 ± 24.0 | 432.6 ± 17.8 | 445.3 ± 14.4 | 445.6 ± 15.5 | 434.5 ± 11.2 | 1.09 ± 0.07 | 1.06 ± 0.06 | 1.05 ± 0.07 | 1.08 ± 0.06 |
| VRR_D_G_SAMECENTER | 4476.3 ± 425.2 | 4609.8 ± 57.3 | 4747.4 ± 223.9 | 4582.4 ± 69.3 | 4677.8 ± 202.8 | 0.97 ± 0.09 | 0.94 ± 0.10 | 0.98 ± 0.09 | 0.96 ± 0.10 |
| VRR_F_F_SAMECENTER | 5128.5 ± 399.5 | 5203.2 ± 179.8 | 5366.8 ± 112.4 | 5395.8 ± 168.9 | 5320.2 ± 165.6 | 0.99 ± 0.08 | 0.96 ± 0.08 | 0.95 ± 0.08 | 0.96 ± 0.08 |
| VRR_G_D_SAMECENTER | 4788.2 ± 163.3 | 4943.6 ± 191.8 | 4820.6 ± 394.5 | 4819.5 ± 385.4 | 4687.6 ± 248.1 | 0.97 ± 0.05 | 0.99 ± 0.09 | 0.99 ± 0.09 | 1.02 ± 0.06 |
| VRR_H_P_SAMECENTER | 2604.0 ± 125.7 | 2591.9 ± 106.1 | 2762.4 ± 231.3 | 2736.3 ± 227.5 | 2722.2 ± 187.3 | 1.00 ± 0.06 | 0.94 ± 0.09 | 0.95 ± 0.09 | 0.96 ± 0.08 |
| VRR_I_S_SAMECENTER | 913.2 ± 16.4 | 853.1 ± 69.7 | 804.7 ± 13.8 | 805.5 ± 27.7 | 816.7 ± 38.8 | 1.07 ± 0.09 | 1.13 ± 0.03 | 1.13 ± 0.04 | 1.12 ± 0.06 |
| VRR_P_H_SAMECENTER | 2688.3 ± 150.6 | 2764.7 ± 198.6 | 2698.9 ± 137.4 | 2662.2 ± 192.4 | 2717.9 ± 191.2 | 0.97 ± 0.09 | 1.00 ± 0.08 | 1.01 ± 0.09 | 0.99 ± 0.09 |
| VRR_S_I_SAMECENTER | 867.1 ± 87.8 | 800.2 ± 82.0 | 807.1 ± 44.7 | 795.3 ± 46.7 | 794.7 ± 47.7 | 1.08 ± 0.16 | 1.07 ± 0.12 | 1.09 ± 0.13 | 1.09 ± 0.13 |
| VRR_D_H_SAMECENTER | 8098.8 ± 241.4 | 8011.4 ± 42.3 | 7726.6 ± 149.9 | 7876.6 ± 148.8 | 7818.4 ± 78.9 | 1.01 ± 0.03 | 1.05 ± 0.04 | 1.03 ± 0.04 | 1.04 ± 0.03 |
| VRR_F_G_SAMECENTER | 10371.8 ± 265.1 | 10340.1 ± 294.5 | 10546.7 ± 253.0 | 10446.8 ± 270.5 | 10392.6 ± 486.9 | 1.00 ± 0.04 | 0.98 ± 0.03 | 0.99 ± 0.04 | 1.00 ± 0.05 |
| VRR_G_F_SAMECENTER | 10839.1 ± 857.2 | 10270.4 ± 483.3 | 9771.1 ± 195.8 | 9712.7 ± 123.6 | 10386.7 ± 370.7 | 1.06 ± 0.10 | 1.11 ± 0.09 | 1.12 ± 0.09 | 1.04 ± 0.09 |
| VRR_H_D_SAMECENTER | 8284.8 ± 139.7 | 8289.3 ± 39.0 | 8041.7 ± 169.4 | 8014.1 ± 178.1 | 8154.5 ± 164.4 | 1.00 ± 0.02 | 1.03 ± 0.03 | 1.03 ± 0.03 | 1.02 ± 0.03 |
| VRR_I_P_SAMECENTER | 4736.5 ± 128.8 | 4685.6 ± 99.4 | 4639.5 ± 20.9 | 4633.6 ± 19.0 | 4802.5 ± 25.2 | 1.01 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.03 | 0.99 ± 0.03 |
| VRR_J_S_SAMECENTER | 1707.3 ± 321.7 | 1728.8 ± 310.2 | 1923.6 ± 151.5 | 1908.7 ± 133.3 | 1938.5 ± 76.3 | 0.99 ± 0.26 | 0.89 ± 0.18 | 0.89 ± 0.18 | 0.88 ± 0.17 |
| VRR_P_I_SAMECENTER | 4583.4 ± 62.9 | 4726.6 ± 64.2 | 4537.4 ± 23.0 | 4600.8 ± 65.5 | 4562.3 ± 191.8 | 0.97 ± 0.02 | 1.01 ± 0.01 | 1.00 ± 0.02 | 1.00 ± 0.04 |
| VRR_S_J_SAMECENTER | 1843.4 ± 190.4 | 1842.2 ± 218.4 | 1958.5 ± 30.9 | 1941.3 ± 17.1 | 1929.5 ± 4.6 | 1.00 ± 0.16 | 0.94 ± 0.10 | 0.95 ± 0.10 | 0.96 ± 0.10 |
| VRR_D_I_SAMECENTER | 13242.7 ± 531.7 | 13384.0 ± 926.7 | 13378.8 ± 420.9 | 13296.9 ± 375.2 | 13692.5 ± 251.7 | 0.99 ± 0.08 | 0.99 ± 0.05 | 1.00 ± 0.05 | 0.97 ± 0.04 |
| VRR_F_H_SAMECENTER | 16929.8 ± 496.6 | 16988.3 ± 362.7 | 17086.6 ± 174.4 | 17235.8 ± 380.3 | 17365.5 ± 324.1 | 1.00 ± 0.04 | 0.99 ± 0.03 | 0.98 ± 0.04 | 0.97 ± 0.03 |
| VRR_G_G_SAMECENTER | 17979.9 ± 195.0 | 18393.9 ± 579.6 | 18372.1 ± 724.4 | 18369.1 ± 888.2 | 18733.5 ± 606.9 | 0.98 ± 0.03 | 0.98 ± 0.04 | 0.98 ± 0.05 | 0.96 ± 0.03 |
| VRR_H_F_SAMECENTER | 17034.5 ± 1103.9 | 17173.4 ± 818.0 | 16965.2 ± 340.1 | 17031.1 ± 303.0 | 17107.9 ± 733.6 | 0.99 ± 0.08 | 1.00 ± 0.07 | 1.00 ± 0.07 | 1.00 ± 0.08 |
| VRR_I_D_SAMECENTER | 13241.9 ± 62.2 | 13887.5 ± 760.5 | 13050.3 ± 301.5 | 13088.7 ± 438.3 | 13673.9 ± 419.7 | 0.95 ± 0.05 | 1.01 ± 0.02 | 1.01 ± 0.03 | 0.97 ± 0.03 |
| VRR_J_P_SAMECENTER | 8504.0 ± 119.7 | 8406.1 ± 73.1 | 8299.0 ± 310.3 | 8280.3 ± 303.1 | 8686.9 ± 221.8 | 1.01 ± 0.02 | 1.02 ± 0.04 | 1.03 ± 0.04 | 0.98 ± 0.03 |
| VRR_K_S_SAMECENTER | 3875.5 ± 157.2 | 4105.6 ± 394.0 | 2592.1 ± 182.2 | 2036.5 ± 94.5 | 2166.2 ± 213.9 | 0.94 ± 0.10 | 1.50 ± 0.12 | 1.90 ± 0.12 | 1.79 ± 0.19 |
| VRR_P_J_SAMECENTER | 8601.3 ± 236.7 | 8051.7 ± 109.5 | 7886.6 ± 270.2 | 7840.3 ± 277.7 | 8351.9 ± 188.3 | 1.07 ± 0.03 | 1.09 ± 0.05 | 1.10 ± 0.05 | 1.03 ± 0.04 |
| VRR_S_K_SAMECENTER | 3644.0 ± 469.9 | 4027.6 ± 515.2 | 2589.7 ± 90.2 | 1947.9 ± 81.8 | 1936.6 ± 123.4 | 0.90 ± 0.16 | 1.41 ± 0.19 | 1.87 ± 0.25 | 1.88 ± 0.27 |

### Per kernel: double, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 2232.6 ± 57.6 | 2360.6 ± 167.1 | 2340.1 ± 234.0 | 2398.3 ± 130.7 | 1943.6 ± 70.0 | 0.95 ± 0.07 | 0.95 ± 0.10 | 0.93 ± 0.06 | 1.15 ± 0.05 |
| HRR_D_P | 3485.0 ± 199.5 | 3499.3 ± 137.5 | 3448.1 ± 123.7 | 3080.2 ± 209.7 | 3140.8 ± 147.9 | 1.00 ± 0.07 | 1.01 ± 0.07 | 1.13 ± 0.10 | 1.11 ± 0.08 |
| HRR_P_D | 3561.6 ± 155.2 | 3596.1 ± 302.2 | 3527.0 ± 71.7 | 3253.8 ± 277.7 | 3042.3 ± 68.1 | 0.99 ± 0.09 | 1.01 ± 0.05 | 1.09 ± 0.10 | 1.17 ± 0.06 |
| HRR_D_D | 10425.0 ± 98.3 | 7961.7 ± 412.0 | 6809.7 ± 106.6 | 5983.4 ± 153.3 | 5555.0 ± 110.2 | 1.31 ± 0.07 | 1.53 ± 0.03 | 1.74 ± 0.05 | 1.88 ± 0.04 |
| HRR_F_P | 9009.2 ± 691.4 | 7175.4 ± 474.1 | 5280.6 ± 449.1 | 5355.5 ± 151.6 | 4728.6 ± 35.3 | 1.26 ± 0.13 | 1.71 ± 0.20 | 1.68 ± 0.14 | 1.91 ± 0.15 |
| HRR_P_F | 9211.3 ± 600.4 | 5900.8 ± 95.8 | 4942.2 ± 189.2 | 5124.8 ± 271.0 | 4453.9 ± 92.7 | 1.56 ± 0.10 | 1.86 ± 0.14 | 1.80 ± 0.15 | 2.07 ± 0.14 |
| HRR_D_F | 25991.2 ± 1725.0 | 19589.1 ± 1230.6 | 15918.9 ± 562.1 | 14798.2 ± 830.8 | 9703.1 ± 237.7 | 1.33 ± 0.12 | 1.63 ± 0.12 | 1.76 ± 0.15 | 2.68 ± 0.19 |
| HRR_F_D | 27040.7 ± 519.0 | 20972.2 ± 394.5 | 14454.2 ± 301.2 | 14068.4 ± 1238.7 | 9439.3 ± 145.5 | 1.29 ± 0.03 | 1.87 ± 0.05 | 1.92 ± 0.17 | 2.86 ± 0.07 |
| HRR_G_P | 17588.2 ± 1464.6 | 15955.6 ± 491.1 | 11898.6 ± 597.2 | 10102.9 ± 822.5 | 8203.0 ± 520.5 | 1.10 ± 0.10 | 1.48 ± 0.14 | 1.74 ± 0.20 | 2.14 ± 0.22 |
| HRR_P_G | 18472.8 ± 2101.0 | 14705.1 ± 859.8 | 11501.5 ± 408.0 | 10436.1 ± 483.2 | 7681.2 ± 84.0 | 1.26 ± 0.16 | 1.61 ± 0.19 | 1.77 ± 0.22 | 2.40 ± 0.27 |
| HRR_D_G | 43058.6 ± 1536.3 | 32423.4 ± 1169.8 | 29672.4 ± 710.7 | 26498.7 ± 197.2 | 15263.2 ± 292.0 | 1.33 ± 0.07 | 1.45 ± 0.06 | 1.62 ± 0.06 | 2.82 ± 0.11 |
| HRR_F_F | 42434.1 ± 4073.6 | 36528.4 ± 1476.6 | 32500.3 ± 756.6 | 28952.7 ± 2842.5 | 21222.4 ± 579.3 | 1.16 ± 0.12 | 1.31 ± 0.13 | 1.47 ± 0.20 | 2.00 ± 0.20 |
| HRR_G_D | 38538.6 ± 2283.1 | 31982.4 ± 780.5 | 28574.8 ± 748.2 | 24707.1 ± 789.7 | 15391.5 ± 99.5 | 1.20 ± 0.08 | 1.35 ± 0.09 | 1.56 ± 0.10 | 2.50 ± 0.15 |
| HRR_H_P | 30751.9 ± 2526.7 | 30512.1 ± 658.6 | 24655.5 ± 1293.7 | 20089.8 ± 219.4 | 12453.5 ± 287.9 | 1.01 ± 0.09 | 1.25 ± 0.12 | 1.53 ± 0.13 | 2.47 ± 0.21 |
| HRR_P_H | 36801.9 ± 1042.2 | 31643.8 ± 1948.1 | 20891.4 ± 3010.4 | 21460.9 ± 1340.8 | 13122.3 ± 306.3 | 1.16 ± 0.08 | 1.76 ± 0.26 | 1.71 ± 0.12 | 2.80 ± 0.10 |
| HRR_D_H | 63136.0 ± 9363.0 | 54344.4 ± 2845.1 | 43883.9 ± 2325.2 | 40278.6 ± 1537.1 | 25583.1 ± 1010.3 | 1.16 ± 0.18 | 1.44 ± 0.23 | 1.57 ± 0.24 | 2.47 ± 0.38 |
| HRR_F_G | 73809.9 ± 8060.7 | 56759.0 ± 3455.1 | 45811.4 ± 2354.1 | 43171.3 ± 3532.4 | 27570.5 ± 837.6 | 1.30 ± 0.16 | 1.61 ± 0.19 | 1.71 ± 0.23 | 2.68 ± 0.30 |
| HRR_G_F | 71103.0 ± 6404.8 | 58389.4 ± 2942.5 | 48316.7 ± 1061.4 | 50927.5 ± 1672.7 | 34417.0 ± 2544.9 | 1.22 ± 0.13 | 1.47 ± 0.14 | 1.40 ± 0.13 | 2.07 ± 0.24 |
| HRR_H_D | 64316.8 ± 3324.0 | 52098.3 ± 3704.2 | 42301.0 ± 1172.9 | 37273.1 ± 450.9 | 27783.9 ± 1407.5 | 1.23 ± 0.11 | 1.52 ± 0.09 | 1.73 ± 0.09 | 2.31 ± 0.17 |
| HRR_I_P | 46778.0 ± 3693.9 | 42837.7 ± 827.2 | 31496.8 ± 1701.5 | 29095.4 ± 1694.5 | 20521.4 ± 733.2 | 1.09 ± 0.09 | 1.49 ± 0.14 | 1.61 ± 0.16 | 2.28 ± 0.20 |
| HRR_P_I | 45346.0 ± 4459.3 | 42800.6 ± 2741.9 | 32770.5 ± 795.4 | 30581.5 ± 763.3 | 20003.3 ± 454.5 | 1.06 ± 0.12 | 1.38 ± 0.14 | 1.48 ± 0.15 | 2.27 ± 0.23 |
| HRR_D_I | 89944.3 ± 2440.8 | 77338.4 ± 5805.4 | 57904.2 ± 935.3 | 56841.8 ± 573.3 | 41128.2 ± 2101.4 | 1.16 ± 0.09 | 1.55 ± 0.05 | 1.58 ± 0.05 | 2.19 ± 0.13 |
| HRR_F_H | 104831.2 ± 1484.4 | 91009.0 ± 2492.1 | 62715.7 ± 1004.0 | 71203.5 ± 470.0 | 41338.4 ± 3587.3 | 1.15 ± 0.04 | 1.67 ± 0.04 | 1.47 ± 0.02 | 2.54 ± 0.22 |
| HRR_G_G | 116897.7 ± 11316.0 | 90073.3 ± 1501.7 | 75507.3 ± 2339.9 | 74490.1 ± 1442.5 | 52856.5 ± 20121.6 | 1.30 ± 0.13 | 1.55 ± 0.16 | 1.57 ± 0.15 | 2.21 ± 0.87 |
| HRR_H_F | 113737.3 ± 3904.0 | 85466.6 ± 1535.6 | 71075.3 ± 1126.2 | 65827.1 ± 4279.2 | 39174.1 ± 1184.8 | 1.33 ± 0.05 | 1.60 ± 0.06 | 1.73 ± 0.13 | 2.90 ± 0.13 |
| HRR_I_D | 93541.3 ± 7753.1 | 79928.9 ± 3307.9 | 58289.3 ± 2474.6 | 55607.9 ± 2449.3 | 41852.1 ± 1638.4 | 1.17 ± 0.11 | 1.60 ± 0.15 | 1.68 ± 0.16 | 2.24 ± 0.20 |
| HRR_J_P | 70394.8 ± 2017.7 | 61621.1 ± 555.8 | 50189.1 ± 517.1 | 43283.3 ± 646.9 | 34223.7 ± 1068.6 | 1.14 ± 0.03 | 1.40 ± 0.04 | 1.63 ± 0.05 | 2.06 ± 0.09 |
| HRR_P_J | 72657.0 ± 5914.0 | 63975.3 ± 1456.2 | 50651.5 ± 2966.4 | 44535.0 ± 806.8 | 35259.8 ± 2336.5 | 1.14 ± 0.10 | 1.43 ± 0.14 | 1.63 ± 0.14 | 2.06 ± 0.22 |
| HRR_P_P_SAMECENTER | 1942.7 ± 44.8 | 1822.2 ± 100.8 | 1773.2 ± 78.5 | 1757.0 ± 69.1 | 2142.2 ± 16.6 | 1.07 ± 0.06 | 1.10 ± 0.05 | 1.11 ± 0.05 | 0.91 ± 0.02 |
| HRR_D_P_SAMECENTER | 2905.0 ± 125.3 | 2893.0 ± 40.5 | 2911.2 ± 53.1 | 2830.9 ± 61.4 | 2576.9 ± 86.7 | 1.00 ± 0.05 | 1.00 ± 0.05 | 1.03 ± 0.05 | 1.13 ± 0.06 |
| HRR_P_D_SAMECENTER | 2899.9 ± 99.1 | 2935.3 ± 60.6 | 2905.3 ± 59.9 | 2876.1 ± 72.8 | 2637.4 ± 63.2 | 0.99 ± 0.04 | 1.00 ± 0.04 | 1.01 ± 0.04 | 1.10 ± 0.05 |
| HRR_D_D_SAMECENTER | 3937.2 ± 60.1 | 3885.5 ± 6.0 | 3737.8 ± 58.6 | 3711.1 ± 31.5 | 3603.5 ± 45.7 | 1.01 ± 0.02 | 1.05 ± 0.02 | 1.06 ± 0.02 | 1.09 ± 0.02 |
| HRR_F_P_SAMECENTER | 3873.4 ± 85.7 | 3583.2 ± 81.8 | 3741.0 ± 62.9 | 3698.2 ± 32.2 | 3595.8 ± 71.4 | 1.08 ± 0.03 | 1.04 ± 0.03 | 1.05 ± 0.02 | 1.08 ± 0.03 |
| HRR_P_F_SAMECENTER | 3829.3 ± 53.7 | 3733.0 ± 109.4 | 3719.3 ± 168.7 | 3709.1 ± 132.4 | 3562.8 ± 38.6 | 1.03 ± 0.03 | 1.03 ± 0.05 | 1.03 ± 0.04 | 1.07 ± 0.02 |
| HRR_D_F_SAMECENTER | 5623.3 ± 120.4 | 5600.9 ± 150.5 | 5577.3 ± 130.2 | 5482.0 ± 199.1 | 4910.0 ± 89.3 | 1.00 ± 0.03 | 1.01 ± 0.03 | 1.03 ± 0.04 | 1.15 ± 0.03 |
| HRR_F_D_SAMECENTER | 5873.4 ± 112.8 | 5663.8 ± 235.1 | 5624.7 ± 437.1 | 5527.7 ± 193.3 | 4911.5 ± 107.6 | 1.04 ± 0.05 | 1.04 ± 0.08 | 1.06 ± 0.04 | 1.20 ± 0.03 |
| HRR_G_P_SAMECENTER | 5281.4 ± 134.6 | 5301.5 ± 237.6 | 5174.1 ± 162.5 | 5120.3 ± 127.0 | 4448.3 ± 36.9 | 1.00 ± 0.05 | 1.02 ± 0.04 | 1.03 ± 0.04 | 1.19 ± 0.03 |
| HRR_P_G_SAMECENTER | 5229.1 ± 104.6 | 5270.9 ± 150.7 | 5232.1 ± 97.5 | 5155.5 ± 189.0 | 4456.2 ± 58.3 | 0.99 ± 0.03 | 1.00 ± 0.03 | 1.01 ± 0.04 | 1.17 ± 0.03 |
| HRR_D_G_SAMECENTER | 10387.8 ± 429.0 | 10083.0 ± 363.6 | 9227.9 ± 457.2 | 9779.3 ± 300.6 | 7413.5 ± 144.4 | 1.03 ± 0.06 | 1.13 ± 0.07 | 1.06 ± 0.05 | 1.40 ± 0.06 |
| HRR_F_F_SAMECENTER | 10852.6 ± 375.4 | 9798.0 ± 238.9 | 10456.7 ± 188.5 | 10573.9 ± 121.7 | 8293.6 ± 376.3 | 1.11 ± 0.05 | 1.04 ± 0.04 | 1.03 ± 0.04 | 1.31 ± 0.07 |
| HRR_G_D_SAMECENTER | 9308.3 ± 309.1 | 9747.8 ± 527.6 | 9324.7 ± 513.5 | 9475.1 ± 642.6 | 7661.6 ± 286.2 | 0.95 ± 0.06 | 1.00 ± 0.06 | 0.98 ± 0.07 | 1.21 ± 0.06 |
| HRR_H_P_SAMECENTER | 9037.7 ± 499.1 | 8940.9 ± 236.4 | 8425.2 ± 272.5 | 8708.7 ± 99.6 | 6781.1 ± 88.1 | 1.01 ± 0.06 | 1.07 ± 0.07 | 1.04 ± 0.06 | 1.33 ± 0.08 |
| HRR_P_H_SAMECENTER | 8479.2 ± 185.6 | 9043.5 ± 600.8 | 8500.4 ± 652.8 | 8801.4 ± 772.1 | 6371.1 ± 365.8 | 0.94 ± 0.07 | 1.00 ± 0.08 | 0.96 ± 0.09 | 1.33 ± 0.08 |
| HRR_D_H_SAMECENTER | 17676.5 ± 1451.9 | 17795.9 ± 1334.9 | 17226.8 ± 1244.7 | 17015.4 ± 1871.3 | 11982.3 ± 177.6 | 0.99 ± 0.11 | 1.03 ± 0.11 | 1.04 ± 0.14 | 1.48 ± 0.12 |
| HRR_F_G_SAMECENTER | 19203.4 ± 1889.5 | 19013.4 ± 1385.0 | 19507.0 ± 560.8 | 19292.8 ± 1392.4 | 13185.4 ± 345.6 | 1.01 ± 0.12 | 0.98 ± 0.10 | 1.00 ± 0.12 | 1.46 ± 0.15 |
| HRR_G_F_SAMECENTER | 16311.8 ± 364.0 | 17892.5 ± 460.4 | 16787.7 ± 1041.7 | 15710.0 ± 657.6 | 13144.9 ± 491.3 | 0.91 ± 0.03 | 0.97 ± 0.06 | 1.04 ± 0.05 | 1.24 ± 0.05 |
| HRR_H_D_SAMECENTER | 18397.0 ± 1539.6 | 16020.3 ± 1669.4 | 16323.1 ± 2060.6 | 17606.8 ± 1859.6 | 11974.7 ± 287.5 | 1.15 ± 0.15 | 1.13 ± 0.17 | 1.04 ± 0.14 | 1.54 ± 0.13 |
| HRR_I_P_SAMECENTER | 15940.0 ± 992.5 | 15372.9 ± 659.5 | 15619.2 ± 855.8 | 15384.6 ± 390.2 | 10530.5 ± 173.4 | 1.04 ± 0.08 | 1.02 ± 0.08 | 1.04 ± 0.07 | 1.51 ± 0.10 |
| HRR_P_I_SAMECENTER | 17054.3 ± 247.8 | 15558.7 ± 541.2 | 15753.1 ± 413.6 | 15891.5 ± 1114.0 | 10463.1 ± 290.2 | 1.10 ± 0.04 | 1.08 ± 0.03 | 1.07 ± 0.08 | 1.63 ± 0.05 |
| HRR_D_I_SAMECENTER | 33457.2 ± 5127.3 | 32129.1 ± 1593.4 | 23772.6 ± 863.1 | 23307.5 ± 863.4 | 18145.0 ± 296.2 | 1.04 ± 0.17 | 1.41 ± 0.22 | 1.44 ± 0.23 | 1.84 ± 0.28 |
| HRR_F_H_SAMECENTER | 34406.2 ± 3366.9 | 35235.7 ± 1855.4 | 28578.8 ± 503.0 | 24807.5 ± 247.1 | 20677.3 ± 270.8 | 0.98 ± 0.11 | 1.20 ± 0.12 | 1.39 ± 0.14 | 1.66 ± 0.16 |
| HRR_G_G_SAMECENTER | 37571.5 ± 1131.0 | 36406.3 ± 1257.3 | 29894.0 ± 1099.8 | 25900.6 ± 840.1 | 21487.8 ± 696.1 | 1.03 ± 0.05 | 1.26 ± 0.06 | 1.45 ± 0.06 | 1.75 ± 0.08 |
| HRR_H_F_SAMECENTER | 35140.9 ± 3385.4 | 33975.7 ± 1982.7 | 27944.8 ± 664.9 | 24640.9 ± 1113.5 | 21021.0 ± 611.3 | 1.03 ± 0.12 | 1.26 ± 0.12 | 1.43 ± 0.15 | 1.67 ± 0.17 |
| HRR_I_D_SAMECENTER | 36738.3 ± 360.4 | 33904.8 ± 1094.0 | 26519.1 ± 897.2 | 22617.5 ± 1032.2 | 18729.2 ± 433.2 | 1.08 ± 0.04 | 1.39 ± 0.05 | 1.62 ± 0.08 | 1.96 ± 0.05 |
| HRR_J_P_SAMECENTER | 31279.8 ± 1970.2 | 26329.9 ± 2519.7 | 22776.1 ± 1606.5 | 20777.5 ± 2240.3 | 16046.4 ± 76.1 | 1.19 ± 0.14 | 1.37 ± 0.13 | 1.51 ± 0.19 | 1.95 ± 0.12 |
| HRR_P_J_SAMECENTER | 30033.8 ± 1026.0 | 28844.2 ± 1040.7 | 20667.3 ± 1151.7 | 20572.4 ± 1391.6 | 15281.4 ± 805.7 | 1.04 ± 0.05 | 1.45 ± 0.09 | 1.46 ± 0.11 | 1.97 ± 0.12 |
| VRR_P_S | 984.0 ± 6.9 | 1057.7 ± 19.1 | 1056.4 ± 14.4 | 969.8 ± 8.7 | 1006.6 ± 30.8 | 0.93 ± 0.02 | 0.93 ± 0.01 | 1.01 ± 0.01 | 0.98 ± 0.03 |
| VRR_S_P | 991.6 ± 13.9 | 1046.3 ± 6.1 | 1055.7 ± 12.7 | 986.4 ± 20.3 | 968.4 ± 7.0 | 0.95 ± 0.01 | 0.94 ± 0.02 | 1.01 ± 0.02 | 1.02 ± 0.02 |
| VRR_D_S | 1622.2 ± 125.8 | 1553.8 ± 99.1 | 1448.5 ± 79.0 | 1518.3 ± 95.2 | 1518.6 ± 99.7 | 1.04 ± 0.10 | 1.12 ± 0.11 | 1.07 ± 0.11 | 1.07 ± 0.11 |
| VRR_P_P | 2327.1 ± 139.5 | 2208.8 ± 166.6 | 2058.1 ± 246.1 | 1906.1 ± 211.0 | 1731.4 ± 166.0 | 1.05 ± 0.10 | 1.13 ± 0.15 | 1.22 ± 0.15 | 1.34 ± 0.15 |
| VRR_S_D | 1507.4 ± 27.5 | 1624.8 ± 247.8 | 1404.8 ± 28.1 | 1461.0 ± 15.1 | 1447.8 ± 11.8 | 0.93 ± 0.14 | 1.07 ± 0.03 | 1.03 ± 0.02 | 1.04 ± 0.02 |
| VRR_D_P | 5052.9 ± 314.3 | 3317.5 ± 349.8 | 3442.6 ± 420.5 | 2701.7 ± 220.0 | 3737.0 ± 25.4 | 1.52 ± 0.19 | 1.47 ± 0.20 | 1.87 ± 0.19 | 1.35 ± 0.08 |
| VRR_F_S | 2971.1 ± 480.3 | 2707.3 ± 352.7 | 2113.0 ± 93.6 | 2394.1 ± 245.0 | 2411.0 ± 281.5 | 1.10 ± 0.23 | 1.41 ± 0.24 | 1.24 ± 0.24 | 1.23 ± 0.25 |
| VRR_P_D | 4771.4 ± 366.2 | 3537.5 ± 410.3 | 3609.7 ± 577.4 | 3055.3 ± 177.9 | 3778.3 ± 153.6 | 1.35 ± 0.19 | 1.32 ± 0.23 | 1.56 ± 0.15 | 1.26 ± 0.11 |
| VRR_S_F | 2883.1 ± 346.3 | 2718.6 ± 152.4 | 2421.1 ± 316.2 | 2330.9 ± 231.7 | 2326.1 ± 121.7 | 1.06 ± 0.14 | 1.19 ± 0.21 | 1.24 ± 0.19 | 1.24 ± 0.16 |
| VRR_D_D | 18690.8 ± 1555.1 | 13129.9 ± 2222.4 | 10348.5 ± 460.3 | 8049.1 ± 431.6 | 7431.7 ± 254.7 | 1.42 ± 0.27 | 1.81 ± 0.17 | 2.32 ± 0.23 | 2.52 ± 0.23 |
| VRR_F_P | 12669.6 ± 129.2 | 7656.7 ± 480.8 | 5964.9 ± 573.0 | 5142.5 ± 548.9 | 5192.0 ± 107.8 | 1.65 ± 0.11 | 2.12 ± 0.21 | 2.46 ± 0.26 | 2.44 ± 0.06 |
| VRR_G_S | 5365.5 ± 591.3 | 4603.0 ± 144.1 | 3108.5 ± 129.2 | 3058.0 ± 65.4 | 3047.1 ± 77.5 | 1.17 ± 0.13 | 1.73 ± 0.20 | 1.75 ± 0.20 | 1.76 ± 0.20 |
| VRR_P_F | 11835.2 ± 1972.8 | 7830.0 ± 500.2 | 6515.9 ± 1077.3 | 6110.1 ± 661.8 | 6347.4 ± 71.1 | 1.51 ± 0.27 | 1.82 ± 0.43 | 1.94 ± 0.39 | 1.86 ± 0.31 |
| VRR_S_G | 5503.5 ± 207.7 | 4140.2 ± 171.7 | 3104.9 ± 91.8 | 3159.7 ± 87.3 | 3018.7 ± 122.7 | 1.33 ± 0.07 | 1.77 ± 0.08 | 1.74 ± 0.08 | 1.82 ± 0.10 |
| VRR_D_F | 39804.8 ± 2390.0 | 28327.0 ± 876.0 | 29266.7 ± 1027.7 | 23926.8 ± 424.7 | 15912.1 ± 302.7 | 1.41 ± 0.09 | 1.36 ± 0.09 | 1.66 ± 0.10 | 2.50 ± 0.16 |
| VRR_F_D | 43482.9 ± 1456.4 | 29368.6 ± 2270.7 | 21674.4 ± 3311.5 | 21044.6 ± 1216.3 | 11936.9 ± 248.0 | 1.48 ± 0.12 | 2.01 ± 0.31 | 2.07 ± 0.14 | 3.64 ± 0.14 |
| VRR_G_P | 31509.3 ± 2971.4 | 18577.5 ± 1040.1 | 17158.9 ± 1542.4 | 11235.2 ± 578.9 | 9329.9 ± 130.9 | 1.70 ± 0.19 | 1.84 ± 0.24 | 2.80 ± 0.30 | 3.38 ± 0.32 |
| VRR_H_S | 8878.6 ± 955.5 | 7426.5 ± 383.7 | 5884.0 ± 325.1 | 5570.2 ± 128.0 | 6450.7 ± 169.9 | 1.20 ± 0.14 | 1.51 ± 0.18 | 1.59 ± 0.18 | 1.38 ± 0.15 |
| VRR_P_G | 21861.0 ± 3056.8 | 18221.2 ± 914.0 | 18411.3 ± 1319.2 | 13309.3 ± 652.4 | 9474.1 ± 79.6 | 1.20 ± 0.18 | 1.19 ± 0.19 | 1.64 ± 0.24 | 2.31 ± 0.32 |
| VRR_S_H | 9670.0 ± 804.4 | 7764.9 ± 597.3 | 5418.0 ± 302.2 | 5716.3 ± 168.5 | 6469.3 ± 114.3 | 1.25 ± 0.14 | 1.78 ± 0.18 | 1.69 ± 0.15 | 1.49 ± 0.13 |
| VRR_D_G | 73307.5 ± 1157.4 | 54579.0 ± 2543.7 | 48832.8 ± 2911.9 | 47490.4 ± 3461.9 | 36290.6 ± 300.9 | 1.34 ± 0.07 | 1.50 ± 0.09 | 1.54 ± 0.12 | 2.02 ± 0.04 |
| VRR_F_F | 85473.0 ± 1065.4 | 68797.9 ± 2835.3 | 47827.6 ± 427.0 | 44896.5 ± 1465.3 | 29949.0 ± 1358.5 | 1.24 ± 0.05 | 1.79 ± 0.03 | 1.90 ± 0.07 | 2.85 ± 0.13 |
| VRR_G_D | 84635.3 ± 5040.5 | 49849.0 ± 1248.2 | 38174.0 ± 1227.5 | 36104.4 ± 554.7 | 24565.6 ± 1693.1 | 1.70 ± 0.11 | 2.22 ± 0.15 | 2.34 ± 0.14 | 3.45 ± 0.31 |
| VRR_H_P | 90710.0 ± 69096.4 | 29233.0 ± 1042.0 | 31309.6 ± 1239.8 | 19506.6 ± 1351.9 | 14420.6 ± 661.6 | 3.10 ± 2.37 | 2.90 ± 2.21 | 4.65 ± 3.56 | 6.29 ± 4.80 |
| VRR_I_S | 16723.5 ± 1308.7 | 15055.3 ± 517.2 | 8816.7 ± 475.0 | 8862.7 ± 336.0 | 9431.7 ± 118.1 | 1.11 ± 0.09 | 1.90 ± 0.18 | 1.89 ± 0.16 | 1.77 ± 0.14 |
| VRR_P_H | 43883.9 ± 1190.8 | 31301.8 ± 789.4 | 28038.5 ± 852.6 | 25197.4 ± 495.1 | 17738.5 ± 350.6 | 1.40 ± 0.05 | 1.57 ± 0.06 | 1.74 ± 0.06 | 2.47 ± 0.08 |
| VRR_S_I | 16525.1 ± 660.1 | 14605.0 ± 959.6 | 9976.7 ± 422.3 | 9411.5 ± 683.9 | 9636.2 ± 125.6 | 1.13 ± 0.09 | 1.66 ± 0.10 | 1.76 ± 0.15 | 1.71 ± 0.07 |
| VRR_D_H | 124466.2 ± 252.8 | 83176.1 ± 2554.0 | 82647.7 ± 1338.8 | 72016.7 ± 985.3 | 56890.1 ± 377.3 | 1.50 ± 0.05 | 1.51 ± 0.02 | 1.73 ± 0.02 | 2.19 ± 0.02 |
| VRR_F_G | 168902.5 ± 573.8 | 141680.7 ± 3418.8 | 85655.5 ± 491.5 | 71315.9 ± 1990.5 | 50614.0 ± 1332.0 | 1.19 ± 0.03 | 1.97 ± 0.01 | 2.37 ± 0.07 | 3.34 ± 0.09 |
| VRR_G_F | 187555.9 ± 2782.6 | 114511.9 ± 6336.1 | 79338.1 ± 3027.4 | 64190.2 ± 5451.6 | 41346.6 ± 1031.1 | 1.64 ± 0.09 | 2.36 ± 0.10 | 2.92 ± 0.25 | 4.54 ± 0.13 |
| VRR_H_D | 170381.3 ± 2421.2 | 79794.7 ± 2413.1 | 52741.4 ± 831.9 | 50365.2 ± 1443.0 | 39780.5 ± 2805.3 | 2.14 ± 0.07 | 3.23 ± 0.07 | 3.38 ± 0.11 | 4.28 ± 0.31 |
| VRR_I_P | 107057.3 ± 505.6 | 46912.0 ± 928.4 | 46404.2 ± 1717.9 | 32490.1 ± 113.4 | 29364.3 ± 44.3 | 2.28 ± 0.05 | 2.31 ± 0.09 | 3.30 ± 0.02 | 3.65 ± 0.02 |
| VRR_J_S | 25655.9 ± 1224.1 | 26999.8 ± 1312.8 | 20430.1 ± 1261.2 | 16562.4 ± 413.1 | 15664.2 ± 600.7 | 0.95 ± 0.06 | 1.26 ± 0.10 | 1.55 ± 0.08 | 1.64 ± 0.10 |
| VRR_P_I | 70648.6 ± 797.3 | 46271.5 ± 974.5 | 47146.5 ± 1054.2 | 36567.6 ± 213.3 | 30109.0 ± 2033.4 | 1.53 ± 0.04 | 1.50 ± 0.04 | 1.93 ± 0.02 | 2.35 ± 0.16 |
| VRR_S_J | 28207.4 ± 2136.3 | 27162.1 ± 1145.6 | 20184.3 ± 287.9 | 14570.1 ± 825.1 | 15144.2 ± 248.7 | 1.04 ± 0.09 | 1.40 ± 0.11 | 1.94 ± 0.18 | 1.86 ± 0.14 |
| VRR_D_I | 203944.9 ± 3216.1 | 124815.3 ± 3385.5 | 117175.0 ± 2792.0 | 94757.2 ± 4520.4 | 79459.6 ± 6885.3 | 1.63 ± 0.05 | 1.74 ± 0.05 | 2.15 ± 0.11 | 2.57 ± 0.23 |
| VRR_F_H | 286121.5 ± 3882.4 | 209321.7 ± 3024.8 | 123801.9 ± 3659.5 | 114626.8 ± 7989.3 | 101039.0 ± 11226.3 | 1.37 ± 0.03 | 2.31 ± 0.08 | 2.50 ± 0.18 | 2.83 ± 0.32 |
| VRR_G_G | 419277.7 ± 137117.4 | 243438.1 ± 339.2 | 122320.2 ± 1839.5 | 94771.1 ± 2907.8 | 80972.3 ± 3565.3 | 1.72 ± 0.56 | 3.43 ± 1.12 | 4.42 ± 1.45 | 5.18 ± 1.71 |
| VRR_H_F | 354600.3 ± 2731.2 | 189561.2 ± 1041.8 | 111218.8 ± 1835.5 | 75152.7 ± 1332.1 | 67609.6 ± 1543.0 | 1.87 ± 0.02 | 3.19 ± 0.06 | 4.72 ± 0.09 | 5.24 ± 0.13 |
| VRR_I_D | 367939.2 ± 125599.2 | 116432.8 ± 1844.9 | 78816.6 ± 4492.1 | 62050.2 ± 2222.4 | 47832.2 ± 2537.7 | 3.16 ± 1.08 | 4.67 ± 1.62 | 5.93 ± 2.04 | 7.69 ± 2.66 |
| VRR_J_P | 170962.5 ± 853.4 | 67425.1 ± 1780.4 | 60485.2 ± 1497.5 | 44296.6 ± 823.7 | 35491.9 ± 756.1 | 2.54 ± 0.07 | 2.83 ± 0.07 | 3.86 ± 0.07 | 4.82 ± 0.11 |
| VRR_K_S | 44977.9 ± 1737.5 | 44968.0 ± 738.4 | 31653.3 ± 240.3 | 25777.0 ± 1625.2 | 22206.7 ± 309.0 | 1.00 ± 0.04 | 1.42 ± 0.06 | 1.74 ± 0.13 | 2.03 ± 0.08 |
| VRR_P_J | 111006.4 ± 985.5 | 69345.8 ± 892.2 | 62473.7 ± 2641.1 | 50022.1 ± 1191.4 | 45883.3 ± 1979.3 | 1.60 ± 0.03 | 1.78 ± 0.08 | 2.22 ± 0.06 | 2.42 ± 0.11 |
| VRR_S_K | 44511.6 ± 1674.2 | 43766.8 ± 2570.7 | 30456.1 ± 3150.7 | 25813.4 ± 1393.7 | 22139.0 ± 830.2 | 1.02 ± 0.07 | 1.46 ± 0.16 | 1.72 ± 0.11 | 2.01 ± 0.11 |
| VRR_P_S_SAMECENTER | 995.2 ± 99.2 | 1017.1 ± 94.5 | 984.9 ± 107.6 | 971.1 ± 109.2 | 862.0 ± 11.4 | 0.98 ± 0.13 | 1.01 ± 0.15 | 1.02 ± 0.15 | 1.15 ± 0.12 |
| VRR_S_P_SAMECENTER | 969.5 ± 97.6 | 1004.7 ± 67.6 | 1019.1 ± 19.5 | 971.6 ± 93.8 | 919.6 ± 72.3 | 0.96 ± 0.12 | 0.95 ± 0.10 | 1.00 ± 0.14 | 1.05 ± 0.13 |
| VRR_D_S_SAMECENTER | 1765.2 ± 148.9 | 1777.2 ± 120.8 | 1816.1 ± 152.3 | 1719.9 ± 73.5 | 1687.2 ± 52.9 | 0.99 ± 0.11 | 0.97 ± 0.12 | 1.03 ± 0.10 | 1.05 ± 0.09 |
| VRR_P_P_SAMECENTER | 2194.4 ± 126.4 | 2047.6 ± 138.1 | 2060.0 ± 136.0 | 2062.2 ± 121.9 | 2097.8 ± 86.8 | 1.07 ± 0.10 | 1.07 ± 0.09 | 1.06 ± 0.09 | 1.05 ± 0.07 |
| VRR_S_D_SAMECENTER | 1771.7 ± 117.2 | 1785.1 ± 132.2 | 1714.8 ± 66.5 | 1714.0 ± 54.7 | 1694.9 ± 60.1 | 0.99 ± 0.10 | 1.03 ± 0.08 | 1.03 ± 0.08 | 1.05 ± 0.08 |
| VRR_D_P_SAMECENTER | 3553.6 ± 243.5 | 3506.1 ± 195.3 | 3577.5 ± 150.5 | 3572.6 ± 143.8 | 3426.3 ± 140.3 | 1.01 ± 0.09 | 0.99 ± 0.08 | 0.99 ± 0.08 | 1.04 ± 0.08 |
| VRR_F_S_SAMECENTER | 2763.4 ± 123.2 | 2733.6 ± 34.5 | 2706.6 ± 54.5 | 2708.1 ± 22.8 | 2734.4 ± 56.8 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.02 ± 0.05 | 1.01 ± 0.05 |
| VRR_P_D_SAMECENTER | 3537.3 ± 165.7 | 3463.1 ± 83.5 | 3568.2 ± 115.0 | 3503.6 ± 109.4 | 3699.3 ± 367.6 | 1.02 ± 0.05 | 0.99 ± 0.06 | 1.01 ± 0.06 | 0.96 ± 0.11 |
| VRR_S_F_SAMECENTER | 2723.6 ± 105.8 | 2675.1 ± 50.3 | 2659.2 ± 72.8 | 2656.4 ± 52.9 | 2656.9 ± 54.1 | 1.02 ± 0.04 | 1.02 ± 0.05 | 1.03 ± 0.04 | 1.03 ± 0.04 |
| VRR_D_D_SAMECENTER | 6301.7 ± 201.1 | 5697.4 ± 365.2 | 6243.9 ± 352.9 | 6241.2 ± 361.1 | 4992.8 ± 195.2 | 1.11 ± 0.08 | 1.01 ± 0.07 | 1.01 ± 0.07 | 1.26 ± 0.06 |
| VRR_F_P_SAMECENTER | 4949.3 ± 640.9 | 4965.6 ± 638.5 | 4935.9 ± 574.5 | 4896.6 ± 679.1 | 4266.1 ± 111.3 | 1.00 ± 0.18 | 1.00 ± 0.17 | 1.01 ± 0.19 | 1.16 ± 0.15 |
| VRR_G_S_SAMECENTER | 3446.5 ± 143.6 | 3571.5 ± 262.5 | 3523.0 ± 189.2 | 3529.0 ± 73.7 | 3430.8 ± 134.6 | 0.96 ± 0.08 | 0.98 ± 0.07 | 0.98 ± 0.05 | 1.00 ± 0.06 |
| VRR_P_F_SAMECENTER | 5007.6 ± 84.0 | 5087.1 ± 56.2 | 5107.9 ± 93.2 | 5188.5 ± 108.1 | 4634.4 ± 112.0 | 0.98 ± 0.02 | 0.98 ± 0.02 | 0.97 ± 0.03 | 1.08 ± 0.03 |
| VRR_S_G_SAMECENTER | 3416.5 ± 114.0 | 3488.7 ± 163.8 | 3530.6 ± 149.1 | 3537.4 ± 40.5 | 3426.9 ± 147.6 | 0.98 ± 0.06 | 0.97 ± 0.05 | 0.97 ± 0.03 | 1.00 ± 0.05 |
| VRR_D_F_SAMECENTER | 16620.8 ± 857.5 | 15942.6 ± 1162.3 | 18330.0 ± 266.9 | 18175.0 ± 162.8 | 7719.8 ± 124.7 | 1.04 ± 0.09 | 0.91 ± 0.05 | 0.91 ± 0.05 | 2.15 ± 0.12 |
| VRR_F_D_SAMECENTER | 16123.7 ± 337.4 | 15331.7 ± 179.6 | 16245.4 ± 505.2 | 16032.6 ± 470.6 | 7676.4 ± 406.2 | 1.05 ± 0.03 | 0.99 ± 0.04 | 1.01 ± 0.04 | 2.10 ± 0.12 |
| VRR_G_P_SAMECENTER | 8724.3 ± 381.0 | 9409.8 ± 488.1 | 10392.1 ± 226.2 | 10158.3 ± 483.0 | 5134.7 ± 131.1 | 0.93 ± 0.06 | 0.84 ± 0.04 | 0.86 ± 0.06 | 1.70 ± 0.09 |
| VRR_H_S_SAMECENTER | 4543.0 ± 67.4 | 4569.4 ± 71.8 | 4543.0 ± 55.4 | 4519.6 ± 111.6 | 4416.6 ± 9.2 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.01 ± 0.03 | 1.03 ± 0.02 |
| VRR_P_G_SAMECENTER | 9298.7 ± 296.8 | 10597.7 ± 366.6 | 8704.1 ± 242.5 | 8470.2 ± 351.3 | 5201.7 ± 374.4 | 0.88 ± 0.04 | 1.07 ± 0.05 | 1.10 ± 0.06 | 1.79 ± 0.14 |
| VRR_S_H_SAMECENTER | 4336.4 ± 83.8 | 4246.2 ± 145.6 | 4282.6 ± 211.3 | 4299.4 ± 164.6 | 4383.7 ± 59.9 | 1.02 ± 0.04 | 1.01 ± 0.05 | 1.01 ± 0.04 | 0.99 ± 0.02 |
| VRR_D_G_SAMECENTER | 32928.6 ± 290.8 | 32893.5 ± 293.9 | 32985.4 ± 250.6 | 32729.9 ± 556.6 | 12666.9 ± 106.4 | 1.00 ± 0.01 | 1.00 ± 0.01 | 1.01 ± 0.02 | 2.60 ± 0.03 |
| VRR_F_F_SAMECENTER | 36628.9 ± 494.1 | 36523.5 ± 1434.7 | 36841.5 ± 724.2 | 36732.3 ± 559.4 | 14961.4 ± 1043.0 | 1.00 ± 0.04 | 0.99 ± 0.02 | 1.00 ± 0.02 | 2.45 ± 0.17 |
| VRR_G_D_SAMECENTER | 28684.1 ± 2619.4 | 31872.4 ± 718.9 | 33359.6 ± 546.9 | 33576.8 ± 472.8 | 13185.3 ± 158.9 | 0.90 ± 0.08 | 0.86 ± 0.08 | 0.85 ± 0.08 | 2.18 ± 0.20 |
| VRR_H_P_SAMECENTER | 21423.1 ± 476.7 | 20987.1 ± 969.8 | 19930.9 ± 1066.0 | 20304.4 ± 632.0 | 8601.2 ± 181.1 | 1.02 ± 0.05 | 1.07 ± 0.06 | 1.06 ± 0.04 | 2.49 ± 0.08 |
| VRR_I_S_SAMECENTER | 7065.0 ± 419.4 | 6829.0 ± 507.3 | 6841.7 ± 128.4 | 6892.7 ± 830.2 | 6327.6 ± 205.1 | 1.03 ± 0.10 | 1.03 ± 0.06 | 1.02 ± 0.14 | 1.12 ± 0.08 |
| VRR_P_H_SAMECENTER | 21645.7 ± 288.6 | 21471.9 ± 522.2 | 21154.3 ± 372.3 | 20593.8 ± 477.3 | 8611.5 ± 122.0 | 1.01 ± 0.03 | 1.02 ± 0.02 | 1.05 ± 0.03 | 2.51 ± 0.05 |
| VRR_S_I_SAMECENTER | 6897.9 ± 295.2 | 6674.9 ± 133.6 | 6881.4 ± 441.3 | 6421.1 ± 634.7 | 6214.8 ± 208.3 | 1.03 ± 0.05 | 1.00 ± 0.08 | 1.07 ± 0.12 | 1.11 ± 0.06 |
| VRR_D_H_SAMECENTER | 50109.5 ± 1308.5 | 48005.0 ± 525.3 | 48500.0 ± 898.3 | 48707.9 ± 716.1 | 22303.3 ± 1121.1 | 1.04 ± 0.03 | 1.03 ± 0.03 | 1.03 ± 0.03 | 2.25 ± 0.13 |
| VRR_F_G_SAMECENTER | 60934.9 ± 833.7 | 62262.5 ± 2401.1 | 62936.1 ± 1465.8 | 62545.5 ± 1817.3 | 20567.7 ± 1022.2 | 0.98 ± 0.04 | 0.97 ± 0.03 | 0.97 ± 0.03 | 2.96 ± 0.15 |
| VRR_G_F_SAMECENTER | 64802.9 ± 3668.7 | 62465.9 ± 1701.7 | 60552.8 ± 516.5 | 60611.2 ± 594.1 | 20714.4 ± 605.4 | 1.04 ± 0.07 | 1.07 ± 0.06 | 1.07 ± 0.06 | 3.13 ± 0.20 |
| VRR_H_D_SAMECENTER | 48640.8 ± 1056.2 | 48715.9 ± 1482.6 | 47738.6 ± 416.1 | 47507.1 ± 191.4 | 21447.3 ± 1906.4 | 1.00 ± 0.04 | 1.02 ± 0.02 | 1.02 ± 0.02 | 2.27 ± 0.21 |
| VRR_I_P_SAMECENTER | 31065.5 ± 1508.0 | 32240.7 ± 712.7 | 32028.2 ± 499.3 | 32140.4 ± 168.3 | 15628.3 ± 221.3 | 0.96 ± 0.05 | 0.97 ± 0.05 | 0.97 ± 0.05 | 1.99 ± 0.10 |
| VRR_J_S_SAMECENTER | 12051.9 ± 1025.6 | 12124.6 ± 2341.8 | 13132.1 ± 1785.1 | 12573.9 ± 848.3 | 9291.1 ± 230.5 | 0.99 ± 0.21 | 0.92 ± 0.15 | 0.96 ± 0.10 | 1.30 ± 0.11 |
| VRR_P_I_SAMECENTER | 29893.8 ± 1952.0 | 31180.9 ± 497.8 | 31428.8 ± 1603.8 | 31969.1 ± 1016.4 | 17144.5 ± 1414.1 | 0.96 ± 0.06 | 0.95 ± 0.08 | 0.94 ± 0.07 | 1.74 ± 0.18 |
| VRR_S_J_SAMECENTER | 13085.3 ± 811.4 | 13297.3 ± 2288.4 | 14354.5 ± 414.0 | 13467.3 ± 841.7 | 9404.6 ± 447.8 | 0.98 ± 0.18 | 0.91 ± 0.06 | 0.97 ± 0.09 | 1.39 ± 0.11 |
| VRR_D_I_SAMECENTER | 73911.8 ± 3145.3 | 73970.4 ± 4104.4 | 74643.4 ± 2794.0 | 74465.3 ± 2685.0 | 31446.4 ± 1953.7 | 1.00 ± 0.07 | 0.99 ± 0.06 | 0.99 ± 0.06 | 2.35 ± 0.18 |
| VRR_F_H_SAMECENTER | 97927.8 ± 5837.8 | 95600.2 ± 2949.2 | 95324.1 ± 1131.5 | 95097.6 ± 1148.6 | 34245.5 ± 1797.9 | 1.02 ± 0.07 | 1.03 ± 0.06 | 1.03 ± 0.06 | 2.86 ± 0.23 |
| VRR_G_G_SAMECENTER | 98623.3 ± 1837.5 | 101836.4 ± 2167.1 | 99544.4 ± 2730.2 | 99688.0 ± 3007.0 | 37602.4 ± 2875.0 | 0.97 ± 0.03 | 0.99 ± 0.03 | 0.99 ± 0.04 | 2.62 ± 0.21 |
| VRR_H_F_SAMECENTER | 95761.5 ± 7422.5 | 96280.4 ± 4218.7 | 93832.0 ± 1915.1 | 93515.5 ± 1969.2 | 34253.5 ± 1585.1 | 0.99 ± 0.09 | 1.02 ± 0.08 | 1.02 ± 0.08 | 2.80 ± 0.25 |
| VRR_I_D_SAMECENTER | 72308.9 ± 678.1 | 78214.1 ± 8018.8 | 72808.6 ± 757.5 | 72600.7 ± 813.5 | 28385.5 ± 1677.6 | 0.92 ± 0.10 | 0.99 ± 0.01 | 1.00 ± 0.01 | 2.55 ± 0.15 |
| VRR_J_P_SAMECENTER | 49262.2 ± 461.9 | 47367.1 ± 488.9 | 48659.0 ± 1800.2 | 48357.3 ± 1982.2 | 25813.3 ± 1964.1 | 1.04 ± 0.01 | 1.01 ± 0.04 | 1.02 ± 0.04 | 1.91 ± 0.15 |
| VRR_K_S_SAMECENTER | 26139.9 ± 1342.1 | 29424.8 ± 1106.7 | 20063.2 ± 1471.6 | 16646.0 ± 1282.0 | 14539.8 ± 277.0 | 0.89 ± 0.06 | 1.30 ± 0.12 | 1.57 ± 0.15 | 1.80 ± 0.10 |
| VRR_P_J_SAMECENTER | 51009.7 ± 779.5 | 49004.9 ± 62.6 | 47935.5 ± 670.8 | 47837.2 ± 648.3 | 27163.6 ± 2455.4 | 1.04 ± 0.02 | 1.06 ± 0.02 | 1.07 ± 0.02 | 1.88 ± 0.17 |
| VRR_S_K_SAMECENTER | 26364.9 ± 3173.2 | 28636.7 ± 1968.0 | 19735.7 ± 1094.8 | 16396.6 ± 839.1 | 14681.4 ± 228.8 | 0.92 ± 0.13 | 1.34 ± 0.18 | 1.61 ± 0.21 | 1.80 ± 0.22 |

### Per kernel: float, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 90.7 ± 7.4 | 76.7 ± 3.0 | 71.6 ± 1.1 | 98.8 ± 4.2 | 65.7 ± 0.4 | 1.18 ± 0.11 | 1.27 ± 0.11 | 0.92 ± 0.08 | 1.38 ± 0.11 |
| HRR_D_P | 205.3 ± 37.4 | 182.3 ± 25.5 | 177.7 ± 29.6 | 206.1 ± 55.8 | 129.3 ± 0.5 | 1.13 ± 0.26 | 1.16 ± 0.29 | 1.00 ± 0.32 | 1.59 ± 0.29 |
| HRR_P_D | 166.7 ± 18.3 | 151.0 ± 9.7 | 152.6 ± 18.9 | 170.3 ± 11.6 | 131.9 ± 1.8 | 1.10 ± 0.14 | 1.09 ± 0.18 | 0.98 ± 0.13 | 1.26 ± 0.14 |
| HRR_D_D | 594.1 ± 15.4 | 346.1 ± 12.5 | 321.5 ± 13.8 | 371.6 ± 23.8 | 294.3 ± 9.1 | 1.72 ± 0.08 | 1.85 ± 0.09 | 1.60 ± 0.11 | 2.02 ± 0.08 |
| HRR_F_P | 518.3 ± 4.8 | 326.9 ± 5.2 | 291.5 ± 2.0 | 283.4 ± 1.8 | 241.1 ± 24.0 | 1.59 ± 0.03 | 1.78 ± 0.02 | 1.83 ± 0.02 | 2.15 ± 0.22 |
| HRR_P_F | 454.2 ± 21.5 | 310.1 ± 5.0 | 270.4 ± 1.3 | 260.9 ± 4.5 | 232.8 ± 9.3 | 1.46 ± 0.07 | 1.68 ± 0.08 | 1.74 ± 0.09 | 1.95 ± 0.12 |
| HRR_D_F | 1338.6 ± 71.9 | 958.5 ± 25.7 | 807.1 ± 34.7 | 951.0 ± 46.4 | 796.6 ± 29.8 | 1.40 ± 0.08 | 1.66 ± 0.11 | 1.41 ± 0.10 | 1.68 ± 0.11 |
| HRR_F_D | 1177.9 ± 59.4 | 918.5 ± 51.9 | 779.9 ± 55.1 | 796.0 ± 52.6 | 767.9 ± 176.5 | 1.28 ± 0.10 | 1.51 ± 0.13 | 1.48 ± 0.12 | 1.53 ± 0.36 |
| HRR_G_P | 843.3 ± 35.4 | 591.9 ± 3.6 | 511.6 ± 2.0 | 558.6 ± 6.9 | 397.8 ± 14.3 | 1.42 ± 0.06 | 1.65 ± 0.07 | 1.51 ± 0.07 | 2.12 ± 0.12 |
| HRR_P_G | 832.3 ± 17.4 | 593.8 ± 31.1 | 493.6 ± 27.7 | 569.9 ± 16.2 | 409.6 ± 7.6 | 1.40 ± 0.08 | 1.69 ± 0.10 | 1.46 ± 0.05 | 2.03 ± 0.06 |
| HRR_D_G | 2569.5 ± 132.8 | 1837.5 ± 139.1 | 1702.7 ± 48.8 | 1592.1 ± 165.1 | 1272.9 ± 14.4 | 1.40 ± 0.13 | 1.51 ± 0.09 | 1.61 ± 0.19 | 2.02 ± 0.11 |
| HRR_F_F | 2422.6 ± 236.9 | 2112.6 ± 185.5 | 2069.1 ± 139.5 | 2033.1 ± 151.7 | 1621.3 ± 167.6 | 1.15 ± 0.15 | 1.17 ± 0.14 | 1.19 ± 0.15 | 1.49 ± 0.21 |
| HRR_G_D | 1933.2 ± 171.1 | 1673.4 ± 152.5 | 1393.5 ± 86.4 | 1451.9 ± 129.1 | 1110.3 ± 36.9 | 1.16 ± 0.15 | 1.39 ± 0.15 | 1.33 ± 0.17 | 1.74 ± 0.16 |
| HRR_H_P | 1589.2 ± 48.4 | 1334.0 ± 22.8 | 956.1 ± 9.3 | 892.3 ± 19.8 | 742.3 ± 52.9 | 1.19 ± 0.04 | 1.66 ± 0.05 | 1.78 ± 0.07 | 2.14 ± 0.17 |
| HRR_P_H | 1533.2 ± 100.1 | 1148.0 ± 86.6 | 879.3 ± 25.1 | 922.8 ± 34.7 | 745.3 ± 28.3 | 1.34 ± 0.13 | 1.74 ± 0.12 | 1.66 ± 0.13 | 2.06 ± 0.16 |
| HRR_D_H | 4068.5 ± 326.0 | 3418.4 ± 356.3 | 3098.5 ± 138.6 | 2730.9 ± 343.8 | 2148.5 ± 8.3 | 1.19 ± 0.16 | 1.31 ± 0.12 | 1.49 ± 0.22 | 1.89 ± 0.15 |
| HRR_F_G | 4702.5 ± 343.2 | 4032.3 ± 263.4 | 3590.7 ± 170.3 | 3400.9 ± 253.2 | 2662.6 ± 64.8 | 1.17 ± 0.11 | 1.31 ± 0.11 | 1.38 ± 0.14 | 1.77 ± 0.14 |
| HRR_G_F | 4310.5 ± 303.4 | 3477.4 ± 427.0 | 3584.0 ± 259.7 | 3628.6 ± 563.0 | 2974.1 ± 30.1 | 1.24 ± 0.18 | 1.20 ± 0.12 | 1.19 ± 0.20 | 1.45 ± 0.10 |
| HRR_H_D | 3381.5 ± 47.3 | 2675.7 ± 36.9 | 2417.2 ± 37.7 | 2070.5 ± 187.3 | 1863.9 ± 15.2 | 1.26 ± 0.02 | 1.40 ± 0.03 | 1.63 ± 0.15 | 1.81 ± 0.03 |
| HRR_I_P | 2283.7 ± 40.6 | 1981.0 ± 103.5 | 1579.6 ± 15.6 | 1450.7 ± 68.2 | 1175.0 ± 64.2 | 1.15 ± 0.06 | 1.45 ± 0.03 | 1.57 ± 0.08 | 1.94 ± 0.11 |
| HRR_P_I | 2658.3 ± 219.1 | 2074.9 ± 120.9 | 1460.0 ± 136.1 | 1456.2 ± 99.4 | 1373.6 ± 37.5 | 1.28 ± 0.13 | 1.82 ± 0.23 | 1.83 ± 0.20 | 1.94 ± 0.17 |
| HRR_D_I | 5870.8 ± 459.7 | 5329.3 ± 309.5 | 4310.4 ± 224.8 | 4282.2 ± 309.9 | 3017.1 ± 31.3 | 1.10 ± 0.11 | 1.36 ± 0.13 | 1.37 ± 0.15 | 1.95 ± 0.15 |
| HRR_F_H | 6489.2 ± 218.8 | 5782.7 ± 74.6 | 4897.4 ± 83.0 | 5388.2 ± 254.5 | 3526.7 ± 39.9 | 1.12 ± 0.04 | 1.33 ± 0.05 | 1.20 ± 0.07 | 1.84 ± 0.07 |
| HRR_G_G | 7768.4 ± 497.5 | 6167.1 ± 478.0 | 6473.7 ± 629.0 | 6323.1 ± 465.1 | 4004.4 ± 32.0 | 1.26 ± 0.13 | 1.20 ± 0.14 | 1.23 ± 0.12 | 1.94 ± 0.13 |
| HRR_H_F | 6114.9 ± 19.6 | 5596.6 ± 440.5 | 5621.4 ± 45.0 | 5680.2 ± 1325.4 | 3499.8 ± 23.1 | 1.09 ± 0.09 | 1.09 ± 0.01 | 1.08 ± 0.25 | 1.75 ± 0.01 |
| HRR_I_D | 5198.6 ± 97.2 | 4197.1 ± 231.7 | 3483.7 ± 286.2 | 3208.1 ± 340.1 | 2656.4 ± 44.3 | 1.24 ± 0.07 | 1.49 ± 0.13 | 1.62 ± 0.17 | 1.96 ± 0.05 |
| HRR_J_P | 3651.6 ± 37.7 | 3015.3 ± 76.6 | 2279.7 ± 68.7 | 2178.9 ± 186.0 | 1818.1 ± 71.1 | 1.21 ± 0.03 | 1.60 ± 0.05 | 1.68 ± 0.14 | 2.01 ± 0.08 |
| HRR_P_J | 3803.4 ± 153.2 | 3177.5 ± 171.4 | 2436.1 ± 38.6 | 2276.0 ± 106.6 | 2022.3 ± 64.0 | 1.20 ± 0.08 | 1.56 ± 0.07 | 1.67 ± 0.10 | 1.88 ± 0.10 |
| HRR_P_P_SAMECENTER | 56.2 ± 2.4 | 52.5 ± 0.6 | 51.0 ± 1.1 | 51.3 ± 1.0 | 52.9 ± 0.5 | 1.07 ± 0.05 | 1.10 ± 0.05 | 1.09 ± 0.05 | 1.06 ± 0.05 |
| HRR_D_P_SAMECENTER | 131.2 ± 2.8 | 120.8 ± 2.7 | 126.0 ± 3.7 | 124.3 ± 5.3 | 128.8 ± 8.4 | 1.09 ± 0.03 | 1.04 ± 0.04 | 1.06 ± 0.05 | 1.02 ± 0.07 |
| HRR_P_D_SAMECENTER | 131.6 ± 1.7 | 124.6 ± 3.9 | 130.0 ± 8.7 | 128.9 ± 11.0 | 116.7 ± 5.3 | 1.06 ± 0.04 | 1.01 ± 0.07 | 1.02 ± 0.09 | 1.13 ± 0.05 |
| HRR_D_D_SAMECENTER | 215.0 ± 6.5 | 223.6 ± 9.8 | 184.4 ± 4.4 | 184.1 ± 8.4 | 177.5 ± 7.9 | 0.96 ± 0.05 | 1.17 ± 0.05 | 1.17 ± 0.06 | 1.21 ± 0.07 |
| HRR_F_P_SAMECENTER | 210.3 ± 11.1 | 209.0 ± 21.9 | 203.7 ± 20.1 | 201.1 ± 22.6 | 149.7 ± 5.2 | 1.01 ± 0.12 | 1.03 ± 0.12 | 1.05 ± 0.13 | 1.40 ± 0.09 |
| HRR_P_F_SAMECENTER | 210.8 ± 19.2 | 204.1 ± 22.6 | 205.3 ± 20.9 | 204.5 ± 16.7 | 152.6 ± 4.1 | 1.03 ± 0.15 | 1.03 ± 0.14 | 1.03 ± 0.13 | 1.38 ± 0.13 |
| HRR_D_F_SAMECENTER | 349.3 ± 11.0 | 350.2 ± 17.3 | 308.3 ± 9.0 | 309.3 ± 10.7 | 291.0 ± 12.0 | 1.00 ± 0.06 | 1.13 ± 0.05 | 1.13 ± 0.05 | 1.20 ± 0.06 |
| HRR_F_D_SAMECENTER | 347.1 ± 2.2 | 344.8 ± 12.1 | 313.0 ± 6.0 | 311.9 ± 7.7 | 286.3 ± 4.3 | 1.01 ± 0.04 | 1.11 ± 0.02 | 1.11 ± 0.03 | 1.21 ± 0.02 |
| HRR_G_P_SAMECENTER | 273.5 ± 12.3 | 286.6 ± 10.3 | 266.4 ± 14.9 | 264.2 ± 18.3 | 264.6 ± 50.2 | 0.95 ± 0.05 | 1.03 ± 0.07 | 1.04 ± 0.09 | 1.03 ± 0.20 |
| HRR_P_G_SAMECENTER | 270.0 ± 10.8 | 278.7 ± 3.7 | 259.4 ± 1.4 | 257.4 ± 1.8 | 240.8 ± 10.8 | 0.97 ± 0.04 | 1.04 ± 0.04 | 1.05 ± 0.04 | 1.12 ± 0.07 |
| HRR_D_G_SAMECENTER | 620.1 ± 31.5 | 672.3 ± 24.4 | 585.3 ± 9.2 | 585.7 ± 20.6 | 582.8 ± 29.4 | 0.92 ± 0.06 | 1.06 ± 0.06 | 1.06 ± 0.07 | 1.06 ± 0.08 |
| HRR_F_F_SAMECENTER | 627.6 ± 26.9 | 643.3 ± 32.7 | 639.6 ± 28.3 | 632.8 ± 29.3 | 631.9 ± 8.5 | 0.98 ± 0.06 | 0.98 ± 0.06 | 0.99 ± 0.06 | 0.99 ± 0.04 |
| HRR_G_D_SAMECENTER | 651.5 ± 8.0 | 652.2 ± 33.5 | 606.7 ± 29.5 | 608.5 ± 25.1 | 568.2 ± 19.1 | 1.00 ± 0.05 | 1.07 ± 0.05 | 1.07 ± 0.05 | 1.15 ± 0.04 |
| HRR_H_P_SAMECENTER | 466.5 ± 8.6 | 452.6 ± 8.6 | 442.6 ± 5.8 | 447.4 ± 9.0 | 405.7 ± 13.0 | 1.03 ± 0.03 | 1.05 ± 0.02 | 1.04 ± 0.03 | 1.15 ± 0.04 |
| HRR_P_H_SAMECENTER | 452.4 ± 8.5 | 472.7 ± 12.9 | 429.4 ± 3.7 | 433.2 ± 5.8 | 393.7 ± 1.1 | 0.96 ± 0.03 | 1.05 ± 0.02 | 1.04 ± 0.02 | 1.15 ± 0.02 |
| HRR_D_H_SAMECENTER | 1019.5 ± 74.8 | 1000.4 ± 76.0 | 1041.9 ± 78.9 | 1094.2 ± 136.5 | 934.6 ± 5.5 | 1.02 ± 0.11 | 0.98 ± 0.10 | 0.93 ± 0.13 | 1.09 ± 0.08 |
| HRR_F_G_SAMECENTER | 1170.6 ± 76.6 | 1158.7 ± 75.1 | 1133.9 ± 74.5 | 1134.2 ± 67.4 | 1079.5 ± 10.3 | 1.01 ± 0.09 | 1.03 ± 0.10 | 1.03 ± 0.09 | 1.08 ± 0.07 |
| HRR_G_F_SAMECENTER | 1191.5 ± 10.7 | 1214.8 ± 21.3 | 1201.4 ± 22.7 | 1197.6 ± 26.6 | 1086.2 ± 11.6 | 0.98 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.02 | 1.10 ± 0.02 |
| HRR_H_D_SAMECENTER | 1087.2 ± 13.4 | 1065.4 ± 33.5 | 1091.5 ± 46.2 | 1091.9 ± 43.8 | 928.3 ± 11.5 | 1.02 ± 0.03 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.17 ± 0.02 |
| HRR_I_P_SAMECENTER | 888.8 ± 23.9 | 794.0 ± 70.3 | 819.5 ± 14.0 | 819.3 ± 21.4 | 645.0 ± 19.4 | 1.12 ± 0.10 | 1.08 ± 0.03 | 1.08 ± 0.04 | 1.38 ± 0.06 |
| HRR_P_I_SAMECENTER | 935.5 ± 55.1 | 863.1 ± 38.7 | 838.9 ± 26.0 | 839.1 ± 17.9 | 653.9 ± 34.5 | 1.08 ± 0.08 | 1.12 ± 0.07 | 1.11 ± 0.07 | 1.43 ± 0.11 |
| HRR_D_I_SAMECENTER | 1863.4 ± 57.5 | 1849.3 ± 19.3 | 1415.9 ± 103.3 | 1190.7 ± 27.5 | 1281.3 ± 11.3 | 1.01 ± 0.03 | 1.32 ± 0.10 | 1.56 ± 0.06 | 1.45 ± 0.05 |
| HRR_F_H_SAMECENTER | 2025.5 ± 122.3 | 2022.4 ± 162.7 | 1709.9 ± 122.3 | 1415.0 ± 47.9 | 1518.6 ± 18.4 | 1.00 ± 0.10 | 1.18 ± 0.11 | 1.43 ± 0.10 | 1.33 ± 0.08 |
| HRR_G_G_SAMECENTER | 2070.9 ± 179.0 | 2038.0 ± 143.6 | 1708.4 ± 78.9 | 1466.1 ± 10.7 | 1596.1 ± 46.9 | 1.02 ± 0.11 | 1.21 ± 0.12 | 1.41 ± 0.12 | 1.30 ± 0.12 |
| HRR_H_F_SAMECENTER | 2022.0 ± 147.7 | 2009.2 ± 94.9 | 1656.4 ± 95.7 | 1419.1 ± 29.4 | 1546.2 ± 26.7 | 1.01 ± 0.09 | 1.22 ± 0.11 | 1.42 ± 0.11 | 1.31 ± 0.10 |
| HRR_I_D_SAMECENTER | 1769.7 ± 23.4 | 1850.4 ± 19.4 | 1366.3 ± 77.3 | 1213.3 ± 4.6 | 1269.9 ± 29.4 | 0.96 ± 0.02 | 1.30 ± 0.08 | 1.46 ± 0.02 | 1.39 ± 0.04 |
| HRR_J_P_SAMECENTER | 1515.2 ± 24.7 | 1441.4 ± 126.4 | 1166.3 ± 63.8 | 907.6 ± 11.0 | 944.8 ± 18.0 | 1.05 ± 0.09 | 1.30 ± 0.07 | 1.67 ± 0.03 | 1.60 ± 0.04 |
| HRR_P_J_SAMECENTER | 1459.1 ± 18.7 | 1616.1 ± 47.2 | 1090.9 ± 26.0 | 900.1 ± 9.1 | 948.1 ± 8.2 | 0.90 ± 0.03 | 1.34 ± 0.04 | 1.62 ± 0.03 | 1.54 ± 0.02 |
| VRR_P_S | 27.2 ± 2.7 | 24.5 ± 1.8 | 24.4 ± 1.9 | 25.9 ± 2.4 | 26.0 ± 2.4 | 1.11 ± 0.14 | 1.12 ± 0.14 | 1.05 ± 0.14 | 1.05 ± 0.14 |
| VRR_S_P | 26.5 ± 1.4 | 23.7 ± 1.3 | 23.1 ± 1.4 | 23.7 ± 1.5 | 24.7 ± 1.3 | 1.12 ± 0.08 | 1.15 ± 0.09 | 1.12 ± 0.09 | 1.07 ± 0.08 |
| VRR_D_S | 34.6 ± 0.5 | 36.9 ± 1.4 | 31.2 ± 2.5 | 35.3 ± 2.7 | 36.5 ± 1.8 | 0.94 ± 0.04 | 1.11 ± 0.09 | 0.98 ± 0.08 | 0.95 ± 0.05 |
| VRR_P_P | 54.2 ± 0.7 | 44.7 ± 3.9 | 43.9 ± 5.0 | 62.0 ± 2.2 | 62.1 ± 1.4 | 1.21 ± 0.11 | 1.23 ± 0.14 | 0.87 ± 0.03 | 0.87 ± 0.02 |
| VRR_S_D | 31.3 ± 0.0 | 36.1 ± 1.6 | 29.0 ± 0.2 | 33.0 ± 0.2 | 33.2 ± 0.2 | 0.87 ± 0.04 | 1.08 ± 0.01 | 0.95 ± 0.01 | 0.94 ± 0.00 |
| VRR_D_P | 155.6 ± 34.4 | 98.9 ± 2.5 | 91.6 ± 5.1 | 118.1 ± 1.8 | 121.2 ± 9.8 | 1.57 ± 0.35 | 1.70 ± 0.39 | 1.32 ± 0.29 | 1.28 ± 0.30 |
| VRR_F_S | 74.3 ± 1.2 | 73.9 ± 1.3 | 64.3 ± 2.3 | 65.7 ± 1.9 | 66.2 ± 1.1 | 1.01 ± 0.02 | 1.16 ± 0.04 | 1.13 ± 0.04 | 1.12 ± 0.03 |
| VRR_P_D | 154.5 ± 39.2 | 95.5 ± 0.5 | 96.8 ± 1.4 | 103.3 ± 4.8 | 110.2 ± 12.3 | 1.62 ± 0.41 | 1.59 ± 0.41 | 1.50 ± 0.39 | 1.40 ± 0.39 |
| VRR_S_F | 76.9 ± 2.7 | 75.8 ± 1.1 | 63.0 ± 0.9 | 66.3 ± 2.1 | 65.4 ± 1.6 | 1.01 ± 0.04 | 1.22 ± 0.05 | 1.16 ± 0.05 | 1.18 ± 0.05 |
| VRR_D_D | 767.2 ± 33.3 | 294.7 ± 0.1 | 326.4 ± 16.6 | 271.9 ± 32.8 | 236.6 ± 16.7 | 2.60 ± 0.11 | 2.35 ± 0.16 | 2.82 ± 0.36 | 3.24 ± 0.27 |
| VRR_F_P | 607.2 ± 43.5 | 229.2 ± 4.9 | 193.9 ± 10.3 | 175.3 ± 0.8 | 177.0 ± 0.6 | 2.65 ± 0.20 | 3.13 ± 0.28 | 3.46 ± 0.25 | 3.43 ± 0.25 |
| VRR_G_S | 171.2 ± 10.6 | 156.0 ± 1.1 | 128.9 ± 4.0 | 129.0 ± 2.3 | 129.4 ± 2.6 | 1.10 ± 0.07 | 1.33 ± 0.09 | 1.33 ± 0.09 | 1.32 ± 0.09 |
| VRR_P_F | 546.2 ± 16.3 | 260.6 ± 16.3 | 257.3 ± 28.9 | 232.9 ± 18.9 | 233.7 ± 14.8 | 2.10 ± 0.15 | 2.12 ± 0.25 | 2.34 ± 0.20 | 2.34 ± 0.16 |
| VRR_S_G | 168.9 ± 4.9 | 158.3 ± 3.5 | 128.9 ± 2.4 | 129.5 ± 1.4 | 129.2 ± 0.6 | 1.07 ± 0.04 | 1.31 ± 0.05 | 1.30 ± 0.04 | 1.31 ± 0.04 |
| VRR_D_F | 1817.3 ± 51.5 | 972.3 ± 33.4 | 815.4 ± 77.6 | 820.5 ± 37.0 | 793.4 ± 14.7 | 1.87 ± 0.08 | 2.23 ± 0.22 | 2.21 ± 0.12 | 2.29 ± 0.08 |
| VRR_F_D | 1690.7 ± 133.5 | 834.2 ± 119.4 | 686.8 ± 4.4 | 490.7 ± 68.3 | 562.6 ± 124.7 | 2.03 ± 0.33 | 2.46 ± 0.19 | 3.45 ± 0.55 | 3.00 ± 0.71 |
| VRR_G_P | 1222.4 ± 124.3 | 525.7 ± 48.2 | 379.7 ± 9.0 | 322.0 ± 4.0 | 322.0 ± 4.2 | 2.33 ± 0.32 | 3.22 ± 0.34 | 3.80 ± 0.39 | 3.80 ± 0.39 |
| VRR_H_S | 327.5 ± 6.2 | 303.0 ± 2.9 | 238.9 ± 2.0 | 239.2 ± 0.8 | 237.0 ± 2.4 | 1.08 ± 0.02 | 1.37 ± 0.03 | 1.37 ± 0.03 | 1.38 ± 0.03 |
| VRR_P_G | 1036.4 ± 42.8 | 541.6 ± 37.4 | 476.7 ± 36.6 | 470.1 ± 47.1 | 481.4 ± 29.2 | 1.91 ± 0.15 | 2.17 ± 0.19 | 2.20 ± 0.24 | 2.15 ± 0.16 |
| VRR_S_H | 388.1 ± 12.7 | 305.4 ± 3.1 | 243.1 ± 3.1 | 239.0 ± 1.1 | 242.6 ± 5.4 | 1.27 ± 0.04 | 1.60 ± 0.06 | 1.62 ± 0.05 | 1.60 ± 0.06 |
| VRR_D_G | 2928.7 ± 285.9 | 1889.9 ± 90.7 | 1727.4 ± 150.7 | 1645.9 ± 27.1 | 1600.8 ± 49.8 | 1.55 ± 0.17 | 1.70 ± 0.22 | 1.78 ± 0.18 | 1.83 ± 0.19 |
| VRR_F_F | 3943.2 ± 107.3 | 2409.5 ± 48.9 | 1820.4 ± 46.7 | 1344.1 ± 16.3 | 1437.0 ± 11.8 | 1.64 ± 0.06 | 2.17 ± 0.08 | 2.93 ± 0.09 | 2.74 ± 0.08 |
| VRR_G_D | 3722.7 ± 342.7 | 1596.3 ± 150.8 | 1358.1 ± 110.4 | 1058.9 ± 40.4 | 1097.3 ± 48.7 | 2.33 ± 0.31 | 2.74 ± 0.34 | 3.52 ± 0.35 | 3.39 ± 0.35 |
| VRR_H_P | 2496.0 ± 141.6 | 990.2 ± 78.6 | 778.3 ± 32.0 | 594.9 ± 93.2 | 575.9 ± 42.3 | 2.52 ± 0.25 | 3.21 ± 0.22 | 4.20 ± 0.70 | 4.33 ± 0.40 |
| VRR_I_S | 622.4 ± 12.2 | 545.7 ± 5.4 | 381.6 ± 5.6 | 372.3 ± 0.9 | 378.5 ± 2.4 | 1.14 ± 0.03 | 1.63 ± 0.04 | 1.67 ± 0.03 | 1.64 ± 0.03 |
| VRR_P_H | 1604.2 ± 23.3 | 900.9 ± 22.7 | 866.4 ± 26.3 | 792.4 ± 80.3 | 814.0 ± 68.8 | 1.78 ± 0.05 | 1.85 ± 0.06 | 2.02 ± 0.21 | 1.97 ± 0.17 |
| VRR_S_I | 659.1 ± 7.7 | 536.7 ± 3.2 | 378.3 ± 4.0 | 375.5 ± 2.2 | 378.2 ± 1.1 | 1.23 ± 0.02 | 1.74 ± 0.03 | 1.76 ± 0.02 | 1.74 ± 0.02 |
| VRR_D_H | 5780.5 ± 36.1 | 3353.5 ± 118.7 | 3048.8 ± 215.8 | 2550.4 ± 132.1 | 2756.9 ± 63.3 | 1.72 ± 0.06 | 1.90 ± 0.13 | 2.27 ± 0.12 | 2.10 ± 0.05 |
| VRR_F_G | 7910.5 ± 26.5 | 5352.5 ± 217.4 | 3261.2 ± 93.5 | 2443.8 ± 150.3 | 2500.5 ± 158.3 | 1.48 ± 0.06 | 2.43 ± 0.07 | 3.24 ± 0.20 | 3.16 ± 0.20 |
| VRR_G_F | 8667.2 ± 47.0 | 4246.7 ± 25.8 | 3063.2 ± 122.0 | 1910.1 ± 100.9 | 1918.8 ± 115.5 | 2.04 ± 0.02 | 2.83 ± 0.11 | 4.54 ± 0.24 | 4.52 ± 0.27 |
| VRR_H_D | 7710.6 ± 50.5 | 2857.8 ± 223.2 | 2309.0 ± 31.0 | 1550.1 ± 44.3 | 1543.4 ± 62.8 | 2.70 ± 0.21 | 3.34 ± 0.05 | 4.97 ± 0.15 | 5.00 ± 0.21 |
| VRR_I_P | 4910.5 ± 38.0 | 1644.4 ± 65.6 | 1297.4 ± 64.1 | 953.9 ± 45.8 | 1056.1 ± 16.4 | 2.99 ± 0.12 | 3.78 ± 0.19 | 5.15 ± 0.25 | 4.65 ± 0.08 |
| VRR_J_S | 1121.4 ± 54.9 | 943.7 ± 51.4 | 676.9 ± 41.8 | 587.7 ± 5.3 | 588.3 ± 7.3 | 1.19 ± 0.09 | 1.66 ± 0.13 | 1.91 ± 0.09 | 1.91 ± 0.10 |
| VRR_P_I | 3025.8 ± 93.4 | 1716.1 ± 63.7 | 1460.2 ± 13.1 | 1204.4 ± 69.9 | 1146.4 ± 37.4 | 1.76 ± 0.09 | 2.07 ± 0.07 | 2.51 ± 0.17 | 2.64 ± 0.12 |
| VRR_S_J | 1154.5 ± 22.5 | 954.4 ± 21.7 | 665.2 ± 17.4 | 599.6 ± 7.9 | 598.4 ± 14.7 | 1.21 ± 0.04 | 1.74 ± 0.06 | 1.93 ± 0.05 | 1.93 ± 0.06 |
| VRR_D_I | 9339.9 ± 51.9 | 4854.4 ± 72.4 | 4851.2 ± 208.1 | 3628.1 ± 195.3 | 3559.2 ± 101.7 | 1.92 ± 0.03 | 1.93 ± 0.08 | 2.57 ± 0.14 | 2.62 ± 0.08 |
| VRR_F_H | 13387.6 ± 59.1 | 8423.7 ± 294.9 | 5614.4 ± 402.8 | 4333.7 ± 308.5 | 4196.8 ± 165.4 | 1.59 ± 0.06 | 2.38 ± 0.17 | 3.09 ± 0.22 | 3.19 ± 0.13 |
| VRR_G_G | 22990.1 ± 11710.1 | 9868.2 ± 109.7 | 5448.2 ± 125.9 | 3551.1 ± 133.5 | 3573.9 ± 38.4 | 2.33 ± 1.19 | 4.22 ± 2.15 | 6.47 ± 3.31 | 6.43 ± 3.28 |
| VRR_H_F | 23184.3 ± 11823.5 | 6378.8 ± 17.3 | 4623.5 ± 26.9 | 3043.2 ± 50.8 | 2854.8 ± 27.4 | 3.63 ± 1.85 | 5.01 ± 2.56 | 7.62 ± 3.89 | 8.12 ± 4.14 |
| VRR_I_D | 13689.4 ± 62.6 | 4314.3 ± 129.4 | 3450.0 ± 37.0 | 2307.5 ± 13.8 | 2262.9 ± 47.8 | 3.17 ± 0.10 | 3.97 ± 0.05 | 5.93 ± 0.04 | 6.05 ± 0.13 |
| VRR_J_P | 7795.3 ± 144.5 | 2450.2 ± 59.6 | 2104.4 ± 9.8 | 1457.8 ± 16.4 | 1555.0 ± 141.8 | 3.18 ± 0.10 | 3.70 ± 0.07 | 5.35 ± 0.12 | 5.01 ± 0.47 |
| VRR_K_S | 1946.6 ± 67.1 | 1509.4 ± 54.3 | 990.0 ± 16.7 | 869.4 ± 12.1 | 877.3 ± 29.3 | 1.29 ± 0.06 | 1.97 ± 0.08 | 2.24 ± 0.08 | 2.22 ± 0.11 |
| VRR_P_J | 5183.4 ± 85.2 | 2645.9 ± 24.4 | 2255.5 ± 171.6 | 1958.6 ± 58.7 | 1891.2 ± 11.9 | 1.96 ± 0.04 | 2.30 ± 0.18 | 2.65 ± 0.09 | 2.74 ± 0.05 |
| VRR_S_K | 1831.4 ± 58.9 | 1598.2 ± 81.8 | 1024.5 ± 43.4 | 882.2 ± 51.6 | 854.6 ± 8.1 | 1.15 ± 0.07 | 1.79 ± 0.10 | 2.08 ± 0.14 | 2.14 ± 0.07 |
| VRR_P_S_SAMECENTER | 21.6 ± 1.5 | 21.3 ± 0.9 | 21.7 ± 1.2 | 21.5 ± 1.1 | 21.8 ± 1.0 | 1.01 ± 0.08 | 1.00 ± 0.09 | 1.00 ± 0.09 | 0.99 ± 0.08 |
| VRR_S_P_SAMECENTER | 21.6 ± 2.3 | 21.0 ± 1.8 | 21.2 ± 1.3 | 20.8 ± 1.6 | 21.0 ± 1.7 | 1.03 ± 0.14 | 1.02 ± 0.12 | 1.04 ± 0.14 | 1.03 ± 0.14 |
| VRR_D_S_SAMECENTER | 34.8 ± 0.5 | 37.4 ± 3.3 | 34.3 ± 0.7 | 34.1 ± 0.4 | 33.7 ± 0.5 | 0.93 ± 0.08 | 1.01 ± 0.03 | 1.02 ± 0.02 | 1.03 ± 0.02 |
| VRR_P_P_SAMECENTER | 41.4 ± 2.9 | 39.7 ± 1.0 | 44.0 ± 14.1 | 36.5 ± 4.1 | 39.8 ± 2.7 | 1.04 ± 0.08 | 0.94 ± 0.31 | 1.14 ± 0.15 | 1.04 ± 0.10 |
| VRR_S_D_SAMECENTER | 34.3 ± 2.9 | 37.2 ± 6.0 | 33.2 ± 2.9 | 33.7 ± 3.4 | 33.4 ± 3.2 | 0.92 ± 0.17 | 1.03 ± 0.13 | 1.02 ± 0.14 | 1.03 ± 0.13 |
| VRR_D_P_SAMECENTER | 56.4 ± 6.6 | 68.5 ± 2.4 | 60.6 ± 12.9 | 53.6 ± 3.6 | 60.1 ± 8.4 | 0.82 ± 0.10 | 0.93 ± 0.23 | 1.05 ± 0.14 | 0.94 ± 0.17 |
| VRR_F_S_SAMECENTER | 65.0 ± 1.1 | 60.1 ± 2.4 | 59.8 ± 2.2 | 59.2 ± 2.5 | 59.0 ± 2.2 | 1.08 ± 0.05 | 1.09 ± 0.04 | 1.10 ± 0.05 | 1.10 ± 0.04 |
| VRR_P_D_SAMECENTER | 54.9 ± 7.7 | 53.4 ± 3.2 | 51.4 ± 2.5 | 52.8 ± 3.3 | 53.9 ± 1.6 | 1.03 ± 0.16 | 1.07 ± 0.16 | 1.04 ± 0.16 | 1.02 ± 0.15 |
| VRR_S_F_SAMECENTER | 65.2 ± 2.6 | 60.7 ± 3.5 | 61.3 ± 3.0 | 61.4 ± 3.6 | 61.2 ± 3.0 | 1.07 ± 0.07 | 1.06 ± 0.07 | 1.06 ± 0.08 | 1.06 ± 0.07 |
| VRR_D_D_SAMECENTER | 106.4 ± 2.2 | 96.5 ± 2.8 | 100.4 ± 0.9 | 100.2 ± 0.1 | 97.7 ± 1.8 | 1.10 ± 0.04 | 1.06 ± 0.02 | 1.06 ± 0.02 | 1.09 ± 0.03 |
| VRR_F_P_SAMECENTER | 93.6 ± 2.4 | 90.2 ± 3.2 | 82.2 ± 2.1 | 82.5 ± 1.6 | 89.4 ± 6.6 | 1.04 ± 0.05 | 1.14 ± 0.04 | 1.13 ± 0.04 | 1.05 ± 0.08 |
| VRR_G_S_SAMECENTER | 59.0 ± 1.0 | 55.4 ± 2.1 | 59.5 ± 3.2 | 58.5 ± 3.2 | 52.8 ± 0.6 | 1.07 ± 0.04 | 0.99 ± 0.06 | 1.01 ± 0.06 | 1.12 ± 0.02 |
| VRR_P_F_SAMECENTER | 90.0 ± 1.0 | 84.8 ± 0.7 | 81.5 ± 2.1 | 81.2 ± 2.1 | 83.6 ± 2.9 | 1.06 ± 0.01 | 1.10 ± 0.03 | 1.11 ± 0.03 | 1.08 ± 0.04 |
| VRR_S_G_SAMECENTER | 59.9 ± 1.0 | 58.2 ± 4.8 | 57.2 ± 3.3 | 56.9 ± 2.9 | 53.6 ± 0.9 | 1.03 ± 0.09 | 1.05 ± 0.06 | 1.05 ± 0.06 | 1.12 ± 0.03 |
| VRR_D_F_SAMECENTER | 214.1 ± 9.0 | 199.0 ± 7.6 | 201.5 ± 4.2 | 199.5 ± 4.3 | 205.1 ± 10.2 | 1.08 ± 0.06 | 1.06 ± 0.05 | 1.07 ± 0.05 | 1.04 ± 0.07 |
| VRR_F_D_SAMECENTER | 221.8 ± 8.7 | 194.7 ± 3.3 | 202.1 ± 1.1 | 202.8 ± 0.2 | 206.9 ± 4.0 | 1.14 ± 0.05 | 1.10 ± 0.04 | 1.09 ± 0.04 | 1.07 ± 0.05 |
| VRR_G_P_SAMECENTER | 144.4 ± 1.7 | 133.7 ± 1.9 | 135.9 ± 5.0 | 132.6 ± 1.3 | 134.1 ± 1.9 | 1.08 ± 0.02 | 1.06 ± 0.04 | 1.09 ± 0.02 | 1.08 ± 0.02 |
| VRR_H_S_SAMECENTER | 102.7 ± 8.1 | 112.9 ± 11.4 | 97.9 ± 3.8 | 99.3 ± 5.9 | 108.2 ± 11.9 | 0.91 ± 0.12 | 1.05 ± 0.09 | 1.04 ± 0.10 | 0.95 ± 0.13 |
| VRR_P_G_SAMECENTER | 148.0 ± 9.0 | 139.2 ± 9.9 | 137.6 ± 8.4 | 137.0 ± 6.9 | 142.8 ± 10.1 | 1.06 ± 0.10 | 1.08 ± 0.09 | 1.08 ± 0.08 | 1.04 ± 0.10 |
| VRR_S_H_SAMECENTER | 110.4 ± 17.2 | 122.8 ± 12.1 | 114.3 ± 17.0 | 112.1 ± 14.9 | 121.7 ± 12.0 | 0.90 ± 0.17 | 0.97 ± 0.21 | 0.99 ± 0.20 | 0.91 ± 0.17 |
| VRR_D_G_SAMECENTER | 479.6 ± 22.4 | 455.3 ± 22.5 | 440.0 ± 22.9 | 437.7 ± 14.7 | 446.6 ± 12.8 | 1.05 ± 0.07 | 1.09 ± 0.08 | 1.10 ± 0.06 | 1.07 ± 0.06 |
| VRR_F_F_SAMECENTER | 507.7 ± 4.4 | 512.8 ± 2.3 | 498.6 ± 6.9 | 498.9 ± 5.6 | 515.8 ± 20.6 | 0.99 ± 0.01 | 1.02 ± 0.02 | 1.02 ± 0.01 | 0.98 ± 0.04 |
| VRR_G_D_SAMECENTER | 451.4 ± 21.0 | 475.7 ± 42.7 | 475.1 ± 38.6 | 469.7 ± 47.1 | 460.3 ± 53.0 | 0.95 ± 0.10 | 0.95 ± 0.09 | 0.96 ± 0.11 | 0.98 ± 0.12 |
| VRR_H_P_SAMECENTER | 339.0 ± 6.7 | 307.7 ± 2.3 | 347.9 ± 69.6 | 346.6 ± 72.9 | 303.8 ± 3.7 | 1.10 ± 0.02 | 0.97 ± 0.20 | 0.98 ± 0.21 | 1.12 ± 0.03 |
| VRR_I_S_SAMECENTER | 184.0 ± 15.0 | 166.7 ± 6.4 | 164.3 ± 12.0 | 161.1 ± 11.8 | 163.5 ± 13.0 | 1.10 ± 0.10 | 1.12 ± 0.12 | 1.14 ± 0.13 | 1.13 ± 0.13 |
| VRR_P_H_SAMECENTER | 387.6 ± 49.3 | 319.7 ± 10.5 | 340.4 ± 61.8 | 340.3 ± 58.1 | 322.1 ± 15.0 | 1.21 ± 0.16 | 1.14 ± 0.25 | 1.14 ± 0.24 | 1.20 ± 0.16 |
| VRR_S_I_SAMECENTER | 185.3 ± 17.1 | 170.9 ± 13.2 | 165.6 ± 10.7 | 164.9 ± 8.4 | 166.5 ± 12.6 | 1.08 ± 0.13 | 1.12 ± 0.13 | 1.12 ± 0.12 | 1.11 ± 0.13 |
| VRR_D_H_SAMECENTER | 840.5 ± 33.8 | 809.5 ± 19.4 | 811.0 ± 29.3 | 817.0 ± 21.3 | 812.7 ± 26.7 | 1.04 ± 0.05 | 1.04 ± 0.06 | 1.03 ± 0.05 | 1.03 ± 0.05 |
| VRR_F_G_SAMECENTER | 968.8 ± 21.7 | 997.5 ± 82.2 | 953.3 ± 27.5 | 951.0 ± 29.3 | 1004.9 ± 25.0 | 0.97 ± 0.08 | 1.02 ± 0.04 | 1.02 ± 0.04 | 0.96 ± 0.03 |
| VRR_G_F_SAMECENTER | 990.1 ± 7.0 | 951.9 ± 18.3 | 955.1 ± 21.8 | 953.3 ± 21.8 | 1017.1 ± 89.0 | 1.04 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.02 | 0.97 ± 0.09 |
| VRR_H_D_SAMECENTER | 862.0 ± 63.6 | 816.5 ± 36.3 | 819.0 ± 22.3 | 816.8 ± 14.4 | 802.5 ± 30.4 | 1.06 ± 0.09 | 1.05 ± 0.08 | 1.06 ± 0.08 | 1.07 ± 0.09 |
| VRR_I_P_SAMECENTER | 571.9 ± 21.9 | 517.0 ± 18.5 | 568.9 ± 5.2 | 572.9 ± 6.5 | 567.7 ± 32.8 | 1.11 ± 0.06 | 1.01 ± 0.04 | 1.00 ± 0.04 | 1.01 ± 0.07 |
| VRR_J_S_SAMECENTER | 442.4 ± 31.7 | 488.7 ± 14.0 | 475.0 ± 8.9 | 479.2 ± 14.8 | 455.5 ± 22.5 | 0.91 ± 0.07 | 0.93 ± 0.07 | 0.92 ± 0.07 | 0.97 ± 0.08 |
| VRR_P_I_SAMECENTER | 571.3 ± 19.6 | 548.2 ± 43.8 | 540.9 ± 42.3 | 549.2 ± 42.3 | 565.4 ± 23.1 | 1.04 ± 0.09 | 1.06 ± 0.09 | 1.04 ± 0.09 | 1.01 ± 0.05 |
| VRR_S_J_SAMECENTER | 421.0 ± 48.6 | 445.0 ± 85.7 | 438.0 ± 78.6 | 440.8 ± 78.2 | 430.2 ± 29.4 | 0.95 ± 0.21 | 0.96 ± 0.21 | 0.96 ± 0.20 | 0.98 ± 0.13 |
| VRR_D_I_SAMECENTER | 1487.2 ± 9.3 | 1494.4 ± 56.0 | 1512.0 ± 102.0 | 1502.2 ± 99.1 | 1504.9 ± 50.1 | 1.00 ± 0.04 | 0.98 ± 0.07 | 0.99 ± 0.07 | 0.99 ± 0.03 |
| VRR_F_H_SAMECENTER | 1663.8 ± 19.2 | 1597.2 ± 33.5 | 1605.2 ± 42.7 | 1608.5 ± 37.6 | 1675.7 ± 70.8 | 1.04 ± 0.02 | 1.04 ± 0.03 | 1.03 ± 0.03 | 0.99 ± 0.04 |
| VRR_G_G_SAMECENTER | 1754.5 ± 75.4 | 1759.8 ± 72.1 | 1765.2 ± 35.5 | 1766.1 ± 33.4 | 1779.0 ± 72.2 | 1.00 ± 0.06 | 0.99 ± 0.05 | 0.99 ± 0.05 | 0.99 ± 0.06 |
| VRR_H_F_SAMECENTER | 1642.7 ± 57.7 | 1627.3 ± 78.7 | 1646.9 ± 105.4 | 1636.7 ± 108.3 | 1674.0 ± 93.7 | 1.01 ± 0.06 | 1.00 ± 0.07 | 1.00 ± 0.08 | 0.98 ± 0.06 |
| VRR_I_D_SAMECENTER | 1508.9 ± 44.6 | 1455.1 ± 57.0 | 1465.4 ± 22.5 | 1481.7 ± 19.2 | 1510.3 ± 25.8 | 1.04 ± 0.05 | 1.03 ± 0.03 | 1.02 ± 0.03 | 1.00 ± 0.03 |
| VRR_J_P_SAMECENTER | 1062.4 ± 114.8 | 1043.2 ± 9.7 | 1060.6 ± 53.0 | 1049.5 ± 49.8 | 1079.8 ± 28.5 | 1.02 ± 0.11 | 1.00 ± 0.12 | 1.01 ± 0.12 | 0.98 ± 0.11 |
| VRR_K_S_SAMECENTER | 908.2 ± 105.8 | 1014.1 ± 145.4 | 581.2 ± 30.7 | 388.7 ± 11.2 | 380.4 ± 6.0 | 0.90 ± 0.17 | 1.56 ± 0.20 | 2.34 ± 0.28 | 2.39 ± 0.28 |
| VRR_P_J_SAMECENTER | 1118.0 ± 126.2 | 1120.5 ± 34.3 | 1189.1 ± 91.6 | 1180.3 ± 90.9 | 1171.0 ± 76.5 | 1.00 ± 0.12 | 0.94 ± 0.13 | 0.95 ± 0.13 | 0.95 ± 0.12 |
| VRR_S_K_SAMECENTER | 928.3 ± 105.3 | 929.2 ± 95.1 | 579.2 ± 95.1 | 404.5 ± 27.1 | 400.5 ± 20.8 | 1.00 ± 0.15 | 1.60 ± 0.32 | 2.29 ± 0.30 | 2.32 ± 0.29 |

### Per kernel: float, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 139.5 ± 5.9 | 124.6 ± 6.9 | 122.4 ± 7.6 | 160.8 ± 7.0 | 111.6 ± 7.5 | 1.12 ± 0.08 | 1.14 ± 0.09 | 0.87 ± 0.05 | 1.25 ± 0.10 |
| HRR_D_P | 297.4 ± 48.1 | 292.6 ± 58.1 | 248.1 ± 22.8 | 307.1 ± 34.9 | 208.7 ± 0.6 | 1.02 ± 0.26 | 1.20 ± 0.22 | 0.97 ± 0.19 | 1.43 ± 0.23 |
| HRR_P_D | 239.9 ± 14.0 | 233.1 ± 14.3 | 223.2 ± 15.5 | 270.6 ± 17.5 | 214.9 ± 6.8 | 1.03 ± 0.09 | 1.07 ± 0.10 | 0.89 ± 0.08 | 1.12 ± 0.07 |
| HRR_D_D | 984.6 ± 30.2 | 559.4 ± 21.7 | 546.7 ± 55.7 | 590.4 ± 32.0 | 462.5 ± 25.5 | 1.76 ± 0.09 | 1.80 ± 0.19 | 1.67 ± 0.10 | 2.13 ± 0.13 |
| HRR_F_P | 894.4 ± 28.2 | 560.2 ± 38.2 | 456.9 ± 9.8 | 467.4 ± 12.6 | 393.7 ± 27.8 | 1.60 ± 0.12 | 1.96 ± 0.07 | 1.91 ± 0.08 | 2.27 ± 0.18 |
| HRR_P_F | 764.9 ± 50.4 | 524.4 ± 7.5 | 440.8 ± 14.5 | 447.3 ± 11.6 | 387.5 ± 6.4 | 1.46 ± 0.10 | 1.74 ± 0.13 | 1.71 ± 0.12 | 1.97 ± 0.13 |
| HRR_D_F | 2148.3 ± 107.1 | 1537.1 ± 30.0 | 1227.4 ± 22.5 | 1307.2 ± 62.3 | 1113.9 ± 13.2 | 1.40 ± 0.07 | 1.75 ± 0.09 | 1.64 ± 0.11 | 1.93 ± 0.10 |
| HRR_F_D | 1885.9 ± 207.9 | 1518.7 ± 87.0 | 1235.0 ± 35.5 | 1196.1 ± 92.8 | 1068.6 ± 168.3 | 1.24 ± 0.15 | 1.53 ± 0.17 | 1.58 ± 0.21 | 1.76 ± 0.34 |
| HRR_G_P | 1532.1 ± 41.2 | 1118.7 ± 29.6 | 882.4 ± 62.1 | 919.2 ± 57.9 | 681.3 ± 14.8 | 1.37 ± 0.05 | 1.74 ± 0.13 | 1.67 ± 0.11 | 2.25 ± 0.08 |
| HRR_P_G | 1497.2 ± 135.1 | 1089.6 ± 72.1 | 837.6 ± 44.1 | 927.3 ± 50.8 | 699.2 ± 2.8 | 1.37 ± 0.15 | 1.79 ± 0.19 | 1.61 ± 0.17 | 2.14 ± 0.19 |
| HRR_D_G | 4141.2 ± 256.7 | 2823.9 ± 240.8 | 2529.7 ± 49.5 | 2348.0 ± 198.8 | 1802.8 ± 21.4 | 1.47 ± 0.15 | 1.64 ± 0.11 | 1.76 ± 0.19 | 2.30 ± 0.14 |
| HRR_F_F | 3932.4 ± 283.4 | 3279.2 ± 362.0 | 2922.5 ± 168.5 | 3091.5 ± 222.3 | 2305.8 ± 149.9 | 1.20 ± 0.16 | 1.35 ± 0.12 | 1.27 ± 0.13 | 1.71 ± 0.17 |
| HRR_G_D | 3377.9 ± 298.9 | 2713.9 ± 211.4 | 2164.2 ± 128.7 | 2292.3 ± 190.0 | 1640.1 ± 17.4 | 1.24 ± 0.15 | 1.56 ± 0.17 | 1.47 ± 0.18 | 2.06 ± 0.18 |
| HRR_H_P | 2913.0 ± 98.5 | 2357.6 ± 88.1 | 1623.5 ± 19.8 | 1437.4 ± 28.0 | 1224.8 ± 26.1 | 1.24 ± 0.06 | 1.79 ± 0.06 | 2.03 ± 0.08 | 2.38 ± 0.10 |
| HRR_P_H | 2707.8 ± 276.0 | 2163.8 ± 218.5 | 1569.8 ± 52.9 | 1530.9 ± 66.0 | 1232.7 ± 30.2 | 1.25 ± 0.18 | 1.72 ± 0.19 | 1.77 ± 0.20 | 2.20 ± 0.23 |
| HRR_D_H | 6561.9 ± 570.1 | 5266.7 ± 441.6 | 4502.6 ± 163.5 | 4081.4 ± 453.1 | 3130.5 ± 55.1 | 1.25 ± 0.15 | 1.46 ± 0.14 | 1.61 ± 0.23 | 2.10 ± 0.19 |
| HRR_F_G | 7328.0 ± 468.1 | 6129.3 ± 425.0 | 5022.0 ± 226.2 | 4750.1 ± 354.2 | 3840.2 ± 47.3 | 1.20 ± 0.11 | 1.46 ± 0.11 | 1.54 ± 0.15 | 1.91 ± 0.12 |
| HRR_G_F | 7197.8 ± 489.1 | 5640.0 ± 710.0 | 5000.1 ± 308.3 | 5127.1 ± 721.6 | 3947.9 ± 86.7 | 1.28 ± 0.18 | 1.44 ± 0.13 | 1.40 ± 0.22 | 1.82 ± 0.13 |
| HRR_H_D | 5719.7 ± 110.3 | 4525.2 ± 56.0 | 3888.2 ± 96.1 | 3380.9 ± 348.9 | 2902.9 ± 35.3 | 1.26 ± 0.03 | 1.47 ± 0.05 | 1.69 ± 0.18 | 1.97 ± 0.04 |
| HRR_I_P | 4104.2 ± 141.4 | 3516.1 ± 231.8 | 2613.7 ± 5.8 | 2390.5 ± 161.2 | 1962.7 ± 87.5 | 1.17 ± 0.09 | 1.57 ± 0.05 | 1.72 ± 0.13 | 2.09 ± 0.12 |
| HRR_P_I | 4705.1 ± 284.1 | 3707.7 ± 148.4 | 2473.9 ± 256.6 | 2366.3 ± 212.4 | 2123.7 ± 85.2 | 1.27 ± 0.09 | 1.90 ± 0.23 | 1.99 ± 0.22 | 2.22 ± 0.16 |
| HRR_D_I | 9495.8 ± 988.5 | 8093.3 ± 679.0 | 6286.5 ± 383.9 | 6223.5 ± 472.8 | 4644.9 ± 56.6 | 1.17 ± 0.16 | 1.51 ± 0.18 | 1.53 ± 0.20 | 2.04 ± 0.21 |
| HRR_F_H | 10552.1 ± 41.7 | 8983.4 ± 113.7 | 7058.1 ± 169.4 | 7657.4 ± 273.1 | 5363.4 ± 46.5 | 1.17 ± 0.02 | 1.50 ± 0.04 | 1.38 ± 0.05 | 1.97 ± 0.02 |
| HRR_G_G | 12428.9 ± 947.1 | 9432.7 ± 562.1 | 8986.0 ± 813.7 | 8696.8 ± 688.3 | 6010.5 ± 50.1 | 1.32 ± 0.13 | 1.38 ± 0.16 | 1.43 ± 0.16 | 2.07 ± 0.16 |
| HRR_H_F | 10151.1 ± 141.8 | 8949.4 ± 642.6 | 7949.5 ± 88.9 | 7610.6 ± 1269.5 | 5288.9 ± 26.6 | 1.13 ± 0.08 | 1.28 ± 0.02 | 1.33 ± 0.22 | 1.92 ± 0.03 |
| HRR_I_D | 9091.6 ± 179.7 | 6947.1 ± 303.1 | 5477.0 ± 362.3 | 5088.8 ± 581.2 | 4170.6 ± 63.2 | 1.31 ± 0.06 | 1.66 ± 0.11 | 1.79 ± 0.21 | 2.18 ± 0.05 |
| HRR_J_P | 6760.3 ± 35.8 | 5313.5 ± 122.7 | 3913.5 ± 152.4 | 3645.6 ± 259.0 | 3368.9 ± 212.1 | 1.27 ± 0.03 | 1.73 ± 0.07 | 1.85 ± 0.13 | 2.01 ± 0.13 |
| HRR_P_J | 6967.6 ± 292.3 | 5565.5 ± 431.4 | 4085.5 ± 117.7 | 3819.9 ± 205.3 | 3413.9 ± 61.4 | 1.25 ± 0.11 | 1.71 ± 0.09 | 1.82 ± 0.12 | 2.04 ± 0.09 |
| HRR_P_P_SAMECENTER | 96.3 ± 4.7 | 92.5 ± 5.2 | 91.4 ± 4.7 | 93.8 ± 7.3 | 89.2 ± 13.0 | 1.04 ± 0.08 | 1.05 ± 0.07 | 1.03 ± 0.09 | 1.08 ± 0.17 |
| HRR_D_P_SAMECENTER | 192.3 ± 11.8 | 189.6 ± 5.1 | 187.3 ± 7.0 | 187.3 ± 6.6 | 172.7 ± 8.5 | 1.01 ± 0.07 | 1.03 ± 0.07 | 1.03 ± 0.07 | 1.11 ± 0.09 |
| HRR_P_D_SAMECENTER | 191.4 ± 6.1 | 190.7 ± 2.4 | 191.7 ± 3.7 | 192.2 ± 2.6 | 162.3 ± 7.3 | 1.00 ± 0.03 | 1.00 ± 0.04 | 1.00 ± 0.03 | 1.18 ± 0.06 |
| HRR_D_D_SAMECENTER | 289.4 ± 8.2 | 299.5 ± 3.2 | 263.9 ± 7.0 | 264.9 ± 6.2 | 239.5 ± 1.7 | 0.97 ± 0.03 | 1.10 ± 0.04 | 1.09 ± 0.04 | 1.21 ± 0.04 |
| HRR_F_P_SAMECENTER | 266.3 ± 12.0 | 267.6 ± 14.3 | 263.1 ± 9.1 | 263.6 ± 8.3 | 219.5 ± 5.3 | 0.99 ± 0.07 | 1.01 ± 0.06 | 1.01 ± 0.06 | 1.21 ± 0.06 |
| HRR_P_F_SAMECENTER | 268.0 ± 6.8 | 265.9 ± 12.3 | 258.0 ± 10.5 | 258.3 ± 7.6 | 224.1 ± 7.9 | 1.01 ± 0.05 | 1.04 ± 0.05 | 1.04 ± 0.04 | 1.20 ± 0.05 |
| HRR_D_F_SAMECENTER | 482.7 ± 7.4 | 476.8 ± 9.5 | 444.0 ± 4.8 | 445.1 ± 2.4 | 419.4 ± 24.4 | 1.01 ± 0.03 | 1.09 ± 0.02 | 1.08 ± 0.02 | 1.15 ± 0.07 |
| HRR_F_D_SAMECENTER | 490.3 ± 19.2 | 489.6 ± 19.7 | 458.9 ± 20.3 | 455.2 ± 16.8 | 401.3 ± 12.8 | 1.00 ± 0.06 | 1.07 ± 0.06 | 1.08 ± 0.06 | 1.22 ± 0.06 |
| HRR_G_P_SAMECENTER | 408.1 ± 11.6 | 416.4 ± 12.6 | 412.6 ± 19.6 | 410.1 ± 17.3 | 374.3 ± 61.7 | 0.98 ± 0.04 | 0.99 ± 0.05 | 1.00 ± 0.05 | 1.09 ± 0.18 |
| HRR_P_G_SAMECENTER | 394.5 ± 13.3 | 413.1 ± 6.9 | 415.7 ± 6.2 | 409.0 ± 21.1 | 342.9 ± 3.2 | 0.95 ± 0.04 | 0.95 ± 0.04 | 0.96 ± 0.06 | 1.15 ± 0.04 |
| HRR_D_G_SAMECENTER | 856.4 ± 41.8 | 921.1 ± 54.1 | 849.1 ± 18.7 | 840.5 ± 29.3 | 779.3 ± 11.1 | 0.93 ± 0.07 | 1.01 ± 0.05 | 1.02 ± 0.06 | 1.10 ± 0.06 |
| HRR_F_F_SAMECENTER | 854.5 ± 58.6 | 886.7 ± 49.7 | 879.6 ± 41.5 | 876.6 ± 49.9 | 840.8 ± 7.4 | 0.96 ± 0.09 | 0.97 ± 0.08 | 0.97 ± 0.09 | 1.02 ± 0.07 |
| HRR_G_D_SAMECENTER | 905.6 ± 25.2 | 891.2 ± 21.1 | 837.0 ± 2.5 | 850.2 ± 8.7 | 767.4 ± 2.7 | 1.02 ± 0.04 | 1.08 ± 0.03 | 1.07 ± 0.03 | 1.18 ± 0.03 |
| HRR_H_P_SAMECENTER | 693.1 ± 31.6 | 704.2 ± 14.2 | 700.9 ± 30.4 | 708.3 ± 38.5 | 600.1 ± 4.7 | 0.98 ± 0.05 | 0.99 ± 0.06 | 0.98 ± 0.07 | 1.15 ± 0.05 |
| HRR_P_H_SAMECENTER | 716.5 ± 63.4 | 724.3 ± 33.7 | 680.2 ± 23.0 | 681.8 ± 23.0 | 591.0 ± 14.5 | 0.99 ± 0.10 | 1.05 ± 0.10 | 1.05 ± 0.10 | 1.21 ± 0.11 |
| HRR_D_H_SAMECENTER | 1464.7 ± 137.0 | 1493.6 ± 126.6 | 1571.4 ± 139.6 | 1635.9 ± 209.0 | 1251.1 ± 20.3 | 0.98 ± 0.12 | 0.93 ± 0.12 | 0.90 ± 0.14 | 1.17 ± 0.11 |
| HRR_F_G_SAMECENTER | 1685.0 ± 155.3 | 1720.3 ± 153.8 | 1703.4 ± 150.0 | 1695.6 ± 154.0 | 1397.9 ± 14.2 | 0.98 ± 0.13 | 0.99 ± 0.13 | 0.99 ± 0.13 | 1.21 ± 0.11 |
| HRR_G_F_SAMECENTER | 1731.9 ± 39.9 | 1775.8 ± 46.3 | 1774.6 ± 45.7 | 1771.4 ± 43.3 | 1412.7 ± 18.9 | 0.98 ± 0.03 | 0.98 ± 0.03 | 0.98 ± 0.03 | 1.23 ± 0.03 |
| HRR_H_D_SAMECENTER | 1600.7 ± 15.7 | 1580.0 ± 50.7 | 1637.3 ± 76.4 | 1642.5 ± 83.3 | 1252.3 ± 11.6 | 1.01 ± 0.03 | 0.98 ± 0.05 | 0.97 ± 0.05 | 1.28 ± 0.02 |
| HRR_I_P_SAMECENTER | 1371.1 ± 65.8 | 1280.7 ± 103.7 | 1302.2 ± 31.6 | 1299.0 ± 22.9 | 988.5 ± 22.9 | 1.07 ± 0.10 | 1.05 ± 0.06 | 1.06 ± 0.05 | 1.39 ± 0.07 |
| HRR_P_I_SAMECENTER | 1436.5 ± 87.9 | 1363.5 ± 28.7 | 1308.3 ± 47.5 | 1305.9 ± 43.3 | 948.1 ± 12.5 | 1.05 ± 0.07 | 1.10 ± 0.08 | 1.10 ± 0.08 | 1.52 ± 0.09 |
| HRR_D_I_SAMECENTER | 2868.2 ± 176.1 | 2888.7 ± 109.4 | 2051.1 ± 175.9 | 1658.3 ± 67.0 | 1754.4 ± 37.4 | 0.99 ± 0.07 | 1.40 ± 0.15 | 1.73 ± 0.13 | 1.63 ± 0.11 |
| HRR_F_H_SAMECENTER | 3005.7 ± 323.5 | 3041.4 ± 315.9 | 2396.5 ± 280.4 | 1872.6 ± 15.3 | 1977.2 ± 23.1 | 0.99 ± 0.15 | 1.25 ± 0.20 | 1.61 ± 0.17 | 1.52 ± 0.16 |
| HRR_G_G_SAMECENTER | 3056.8 ± 280.7 | 2930.8 ± 207.2 | 2363.2 ± 183.6 | 1966.5 ± 21.0 | 2060.4 ± 49.9 | 1.04 ± 0.12 | 1.29 ± 0.16 | 1.55 ± 0.14 | 1.48 ± 0.14 |
| HRR_H_F_SAMECENTER | 2985.8 ± 238.9 | 2882.3 ± 288.4 | 2286.5 ± 221.2 | 1881.8 ± 53.4 | 2011.6 ± 25.7 | 1.04 ± 0.13 | 1.31 ± 0.16 | 1.59 ± 0.13 | 1.48 ± 0.12 |
| HRR_I_D_SAMECENTER | 2616.1 ± 50.9 | 2770.8 ± 97.6 | 1922.8 ± 159.4 | 1652.2 ± 27.4 | 1711.5 ± 24.7 | 0.94 ± 0.04 | 1.36 ± 0.12 | 1.58 ± 0.04 | 1.53 ± 0.04 |
| HRR_J_P_SAMECENTER | 2456.1 ± 70.0 | 2376.9 ± 260.4 | 1771.1 ± 107.6 | 1353.3 ± 34.9 | 1385.1 ± 6.4 | 1.03 ± 0.12 | 1.39 ± 0.09 | 1.81 ± 0.07 | 1.77 ± 0.05 |
| HRR_P_J_SAMECENTER | 2310.0 ± 7.0 | 2565.1 ± 40.2 | 1780.1 ± 54.0 | 1346.3 ± 2.2 | 1388.3 ± 20.0 | 0.90 ± 0.01 | 1.30 ± 0.04 | 1.72 ± 0.01 | 1.66 ± 0.02 |
| VRR_P_S | 54.8 ± 7.2 | 49.5 ± 5.1 | 49.8 ± 4.9 | 53.4 ± 5.6 | 53.3 ± 5.3 | 1.11 ± 0.18 | 1.10 ± 0.18 | 1.03 ± 0.17 | 1.03 ± 0.17 |
| VRR_S_P | 55.1 ± 5.7 | 49.2 ± 3.7 | 49.9 ± 4.3 | 53.7 ± 5.9 | 53.6 ± 5.2 | 1.12 ± 0.14 | 1.10 ± 0.15 | 1.03 ± 0.16 | 1.03 ± 0.15 |
| VRR_D_S | 68.7 ± 5.7 | 72.7 ± 1.9 | 65.4 ± 5.8 | 74.2 ± 6.0 | 74.0 ± 5.1 | 0.95 ± 0.08 | 1.05 ± 0.13 | 0.93 ± 0.11 | 0.93 ± 0.10 |
| VRR_P_P | 114.0 ± 6.5 | 95.6 ± 7.1 | 92.2 ± 9.4 | 132.7 ± 13.0 | 134.5 ± 17.5 | 1.19 ± 0.11 | 1.24 ± 0.14 | 0.86 ± 0.10 | 0.85 ± 0.12 |
| VRR_S_D | 64.1 ± 1.2 | 71.9 ± 1.1 | 60.1 ± 0.1 | 68.8 ± 0.4 | 68.1 ± 0.5 | 0.89 ± 0.02 | 1.07 ± 0.02 | 0.93 ± 0.02 | 0.94 ± 0.02 |
| VRR_D_P | 312.1 ± 55.8 | 201.1 ± 5.9 | 193.9 ± 17.7 | 222.1 ± 21.0 | 224.9 ± 21.7 | 1.55 ± 0.28 | 1.61 ± 0.32 | 1.41 ± 0.28 | 1.39 ± 0.28 |
| VRR_F_S | 152.4 ± 5.6 | 153.3 ± 6.2 | 139.5 ± 2.8 | 145.3 ± 1.8 | 144.0 ± 2.1 | 0.99 ± 0.05 | 1.09 ± 0.05 | 1.05 ± 0.04 | 1.06 ± 0.04 |
| VRR_P_D | 300.9 ± 61.5 | 199.2 ± 4.3 | 208.1 ± 6.3 | 224.5 ± 9.8 | 221.9 ± 7.2 | 1.51 ± 0.31 | 1.45 ± 0.30 | 1.34 ± 0.28 | 1.36 ± 0.28 |
| VRR_S_F | 147.8 ± 1.1 | 151.7 ± 1.5 | 131.1 ± 1.2 | 138.3 ± 5.0 | 136.6 ± 3.3 | 0.97 ± 0.01 | 1.13 ± 0.01 | 1.07 ± 0.04 | 1.08 ± 0.03 |
| VRR_D_D | 1641.5 ± 17.8 | 789.1 ± 13.0 | 742.4 ± 15.4 | 675.1 ± 57.0 | 638.0 ± 41.0 | 2.08 ± 0.04 | 2.21 ± 0.05 | 2.43 ± 0.21 | 2.57 ± 0.17 |
| VRR_F_P | 1219.7 ± 42.0 | 531.0 ± 24.5 | 471.8 ± 27.5 | 372.7 ± 15.4 | 372.5 ± 14.2 | 2.30 ± 0.13 | 2.59 ± 0.17 | 3.27 ± 0.18 | 3.27 ± 0.17 |
| VRR_G_S | 348.2 ± 22.3 | 329.0 ± 19.4 | 261.1 ± 6.1 | 258.2 ± 2.1 | 258.3 ± 2.1 | 1.06 ± 0.09 | 1.33 ± 0.09 | 1.35 ± 0.09 | 1.35 ± 0.09 |
| VRR_P_F | 1118.0 ± 18.7 | 579.0 ± 48.1 | 522.3 ± 35.4 | 541.2 ± 19.9 | 551.5 ± 20.2 | 1.93 ± 0.16 | 2.14 ± 0.15 | 2.07 ± 0.08 | 2.03 ± 0.08 |
| VRR_S_G | 367.1 ± 21.6 | 332.3 ± 11.9 | 264.3 ± 7.0 | 263.0 ± 11.1 | 262.2 ± 9.9 | 1.10 ± 0.08 | 1.39 ± 0.09 | 1.40 ± 0.10 | 1.40 ± 0.10 |
| VRR_D_F | 3598.5 ± 61.6 | 2138.7 ± 93.0 | 1874.1 ± 94.4 | 1887.8 ± 141.3 | 1787.4 ± 89.3 | 1.68 ± 0.08 | 1.92 ± 0.10 | 1.91 ± 0.15 | 2.01 ± 0.11 |
| VRR_F_D | 3587.6 ± 208.2 | 1873.3 ± 172.5 | 1375.9 ± 34.5 | 1180.7 ± 86.2 | 1272.3 ± 165.5 | 1.92 ± 0.21 | 2.61 ± 0.16 | 3.04 ± 0.28 | 2.82 ± 0.40 |
| VRR_G_P | 2507.2 ± 169.0 | 1225.3 ± 47.5 | 977.7 ± 25.0 | 699.6 ± 26.4 | 691.1 ± 15.4 | 2.05 ± 0.16 | 2.56 ± 0.18 | 3.58 ± 0.28 | 3.63 ± 0.26 |
| VRR_H_S | 713.1 ± 21.2 | 630.8 ± 5.8 | 469.1 ± 4.9 | 480.6 ± 3.7 | 481.9 ± 4.8 | 1.13 ± 0.04 | 1.52 ± 0.05 | 1.48 ± 0.05 | 1.48 ± 0.05 |
| VRR_P_G | 2072.3 ± 107.0 | 1262.7 ± 51.9 | 1190.2 ± 22.9 | 959.0 ± 67.9 | 989.7 ± 46.7 | 1.64 ± 0.11 | 1.74 ± 0.10 | 2.16 ± 0.19 | 2.09 ± 0.15 |
| VRR_S_H | 837.6 ± 28.1 | 657.1 ± 9.7 | 471.7 ± 7.8 | 485.1 ± 4.4 | 488.6 ± 4.8 | 1.27 ± 0.05 | 1.78 ± 0.07 | 1.73 ± 0.06 | 1.71 ± 0.06 |
| VRR_D_G | 6132.9 ± 604.4 | 4083.7 ± 162.9 | 3861.4 ± 256.4 | 3652.1 ± 73.4 | 3712.2 ± 102.6 | 1.50 ± 0.16 | 1.59 ± 0.19 | 1.68 ± 0.17 | 1.65 ± 0.17 |
| VRR_F_F | 8143.1 ± 302.7 | 5287.1 ± 86.1 | 3578.4 ± 107.5 | 3160.0 ± 144.1 | 3213.4 ± 212.2 | 1.54 ± 0.06 | 2.28 ± 0.11 | 2.58 ± 0.15 | 2.53 ± 0.19 |
| VRR_G_D | 7621.6 ± 823.9 | 3595.2 ± 180.9 | 2554.4 ± 204.6 | 2393.9 ± 145.6 | 2386.4 ± 187.3 | 2.12 ± 0.25 | 2.98 ± 0.40 | 3.18 ± 0.39 | 3.19 ± 0.43 |
| VRR_H_P | 5002.1 ± 335.2 | 2130.9 ± 139.5 | 1774.7 ± 44.6 | 1256.5 ± 166.4 | 1225.8 ± 21.4 | 2.35 ± 0.22 | 2.82 ± 0.20 | 3.98 ± 0.59 | 4.08 ± 0.28 |
| VRR_I_S | 1362.5 ± 14.0 | 1202.6 ± 33.7 | 764.6 ± 19.1 | 760.3 ± 0.8 | 761.2 ± 2.6 | 1.13 ± 0.03 | 1.78 ± 0.05 | 1.79 ± 0.02 | 1.79 ± 0.02 |
| VRR_P_H | 3344.9 ± 99.4 | 1957.3 ± 90.3 | 1887.6 ± 71.0 | 1650.0 ± 100.1 | 1692.5 ± 104.0 | 1.71 ± 0.09 | 1.77 ± 0.08 | 2.03 ± 0.14 | 1.98 ± 0.13 |
| VRR_S_I | 1345.6 ± 24.3 | 1183.0 ± 16.9 | 790.6 ± 10.1 | 757.5 ± 1.6 | 759.2 ± 10.6 | 1.14 ± 0.03 | 1.70 ± 0.04 | 1.78 ± 0.03 | 1.77 ± 0.04 |
| VRR_D_H | 11724.0 ± 183.2 | 6825.5 ± 206.5 | 6383.3 ± 318.0 | 5560.0 ± 145.9 | 5749.4 ± 33.8 | 1.72 ± 0.06 | 1.84 ± 0.10 | 2.11 ± 0.06 | 2.04 ± 0.03 |
| VRR_F_G | 15976.4 ± 79.8 | 11224.8 ± 193.8 | 6606.8 ± 300.9 | 5123.8 ± 379.3 | 5237.2 ± 140.7 | 1.42 ± 0.03 | 2.42 ± 0.11 | 3.12 ± 0.23 | 3.05 ± 0.08 |
| VRR_G_F | 17510.1 ± 179.8 | 9326.4 ± 408.6 | 6022.2 ± 32.1 | 4252.7 ± 257.5 | 4206.4 ± 221.1 | 1.88 ± 0.08 | 2.91 ± 0.03 | 4.12 ± 0.25 | 4.16 ± 0.22 |
| VRR_H_D | 15683.8 ± 83.4 | 6075.3 ± 63.3 | 4021.3 ± 66.8 | 3404.9 ± 200.2 | 3403.0 ± 253.7 | 2.58 ± 0.03 | 3.90 ± 0.07 | 4.61 ± 0.27 | 4.61 ± 0.34 |
| VRR_I_P | 9919.7 ± 62.7 | 3282.0 ± 73.7 | 2804.9 ± 44.1 | 1987.1 ± 131.3 | 2097.7 ± 90.7 | 3.02 ± 0.07 | 3.54 ± 0.06 | 4.99 ± 0.33 | 4.73 ± 0.21 |
| VRR_J_S | 2355.7 ± 85.6 | 2124.3 ± 158.2 | 1432.5 ± 23.9 | 1189.4 ± 9.7 | 1190.7 ± 14.6 | 1.11 ± 0.09 | 1.64 ± 0.07 | 1.98 ± 0.07 | 1.98 ± 0.08 |
| VRR_P_I | 6018.3 ± 47.4 | 3584.7 ± 25.8 | 3031.0 ± 44.4 | 2431.3 ± 104.5 | 2329.4 ± 38.4 | 1.68 ± 0.02 | 1.99 ± 0.03 | 2.48 ± 0.11 | 2.58 ± 0.05 |
| VRR_S_J | 2431.6 ± 37.7 | 2201.9 ± 88.9 | 1484.3 ± 45.5 | 1208.2 ± 15.5 | 1211.1 ± 24.0 | 1.10 ± 0.05 | 1.64 ± 0.06 | 2.01 ± 0.04 | 2.01 ± 0.05 |
| VRR_D_I | 19268.2 ± 813.3 | 9736.3 ± 288.9 | 9781.6 ± 448.7 | 7464.7 ± 383.8 | 7270.0 ± 182.5 | 1.98 ± 0.10 | 1.97 ± 0.12 | 2.58 ± 0.17 | 2.65 ± 0.13 |
| VRR_F_H | 27153.2 ± 338.6 | 17058.8 ± 302.5 | 11178.2 ± 337.8 | 10194.8 ± 1223.7 | 9115.6 ± 263.6 | 1.59 ± 0.03 | 2.43 ± 0.08 | 2.66 ± 0.32 | 2.98 ± 0.09 |
| VRR_G_G | 39649.4 ± 11484.9 | 20583.1 ± 326.2 | 9904.1 ± 336.4 | 7846.1 ± 226.4 | 7926.5 ± 308.0 | 1.93 ± 0.56 | 4.00 ± 1.17 | 5.05 ± 1.47 | 5.00 ± 1.46 |
| VRR_H_F | 39738.8 ± 11570.9 | 14076.5 ± 82.1 | 8539.2 ± 62.2 | 6252.0 ± 64.8 | 6426.6 ± 571.6 | 2.82 ± 0.82 | 4.65 ± 1.36 | 6.36 ± 1.85 | 6.18 ± 1.88 |
| VRR_I_D | 27636.3 ± 46.2 | 9086.9 ± 553.9 | 5981.6 ± 97.2 | 4943.2 ± 113.5 | 4795.2 ± 167.2 | 3.04 ± 0.19 | 4.62 ± 0.08 | 5.59 ± 0.13 | 5.76 ± 0.20 |
| VRR_J_P | 15729.1 ± 196.9 | 5017.6 ± 25.1 | 4327.2 ± 86.4 | 3066.3 ± 30.8 | 3099.5 ± 168.0 | 3.13 ± 0.04 | 3.63 ± 0.09 | 5.13 ± 0.08 | 5.07 ± 0.28 |
| VRR_K_S | 3793.9 ± 62.8 | 3272.3 ± 84.3 | 2134.1 ± 101.4 | 1776.6 ± 45.1 | 1782.6 ± 41.4 | 1.16 ± 0.04 | 1.78 ± 0.09 | 2.14 ± 0.06 | 2.13 ± 0.06 |
| VRR_P_J | 10647.5 ± 301.0 | 5500.0 ± 6.9 | 4722.3 ± 242.4 | 3925.2 ± 66.9 | 3910.4 ± 53.0 | 1.94 ± 0.05 | 2.25 ± 0.13 | 2.71 ± 0.09 | 2.72 ± 0.09 |
| VRR_S_K | 3665.5 ± 88.3 | 3358.2 ± 160.2 | 2184.1 ± 83.9 | 1787.2 ± 56.8 | 1774.8 ± 22.1 | 1.09 ± 0.06 | 1.68 ± 0.08 | 2.05 ± 0.08 | 2.07 ± 0.06 |
| VRR_P_S_SAMECENTER | 46.8 ± 1.8 | 46.8 ± 1.4 | 47.0 ± 1.1 | 47.0 ± 0.5 | 46.9 ± 1.3 | 1.00 ± 0.05 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.00 ± 0.05 |
| VRR_S_P_SAMECENTER | 47.6 ± 1.1 | 48.8 ± 4.4 | 45.0 ± 5.8 | 44.9 ± 5.5 | 44.7 ± 5.5 | 0.98 ± 0.09 | 1.06 ± 0.14 | 1.06 ± 0.13 | 1.07 ± 0.13 |
| VRR_D_S_SAMECENTER | 77.7 ± 0.6 | 79.2 ± 3.0 | 74.4 ± 0.9 | 74.4 ± 0.9 | 74.3 ± 1.3 | 0.98 ± 0.04 | 1.04 ± 0.02 | 1.04 ± 0.01 | 1.05 ± 0.02 |
| VRR_P_P_SAMECENTER | 91.8 ± 7.3 | 90.7 ± 5.2 | 90.6 ± 5.2 | 90.9 ± 4.4 | 88.4 ± 4.6 | 1.01 ± 0.10 | 1.01 ± 0.10 | 1.01 ± 0.09 | 1.04 ± 0.10 |
| VRR_S_D_SAMECENTER | 73.0 ± 7.5 | 73.7 ± 9.4 | 71.3 ± 9.7 | 69.9 ± 8.3 | 69.3 ± 8.7 | 0.99 ± 0.16 | 1.02 ± 0.17 | 1.04 ± 0.16 | 1.05 ± 0.17 |
| VRR_D_P_SAMECENTER | 137.3 ± 8.4 | 150.9 ± 10.9 | 139.0 ± 6.3 | 138.5 ± 5.7 | 144.8 ± 4.4 | 0.91 ± 0.09 | 0.99 ± 0.08 | 0.99 ± 0.07 | 0.95 ± 0.06 |
| VRR_F_S_SAMECENTER | 128.1 ± 5.9 | 124.8 ± 4.5 | 124.3 ± 5.4 | 125.6 ± 3.9 | 125.5 ± 4.9 | 1.03 ± 0.06 | 1.03 ± 0.07 | 1.02 ± 0.06 | 1.02 ± 0.06 |
| VRR_P_D_SAMECENTER | 143.2 ± 25.6 | 153.4 ± 19.0 | 147.6 ± 18.7 | 147.5 ± 18.7 | 153.1 ± 20.7 | 0.93 ± 0.20 | 0.97 ± 0.21 | 0.97 ± 0.21 | 0.94 ± 0.21 |
| VRR_S_F_SAMECENTER | 127.1 ± 5.0 | 123.0 ± 4.3 | 121.2 ± 4.5 | 122.8 ± 5.3 | 122.0 ± 5.2 | 1.03 ± 0.05 | 1.05 ± 0.06 | 1.04 ± 0.06 | 1.04 ± 0.06 |
| VRR_D_D_SAMECENTER | 272.8 ± 26.5 | 270.5 ± 26.3 | 268.5 ± 16.6 | 272.5 ± 18.3 | 289.9 ± 54.2 | 1.01 ± 0.14 | 1.02 ± 0.12 | 1.00 ± 0.12 | 0.94 ± 0.20 |
| VRR_F_P_SAMECENTER | 231.8 ± 17.0 | 231.9 ± 20.6 | 227.4 ± 20.1 | 228.5 ± 19.6 | 231.7 ± 19.5 | 1.00 ± 0.12 | 1.02 ± 0.12 | 1.01 ± 0.11 | 1.00 ± 0.11 |
| VRR_G_S_SAMECENTER | 136.0 ± 6.5 | 134.8 ± 3.7 | 132.5 ± 4.0 | 133.6 ± 3.0 | 132.5 ± 2.3 | 1.01 ± 0.06 | 1.03 ± 0.06 | 1.02 ± 0.05 | 1.03 ± 0.05 |
| VRR_P_F_SAMECENTER | 239.3 ± 39.3 | 246.5 ± 49.1 | 228.6 ± 31.9 | 231.2 ± 33.1 | 248.2 ± 44.3 | 0.97 ± 0.25 | 1.05 ± 0.23 | 1.04 ± 0.23 | 0.96 ± 0.23 |
| VRR_S_G_SAMECENTER | 134.9 ± 5.9 | 135.3 ± 6.8 | 133.1 ± 8.6 | 132.0 ± 7.0 | 131.9 ± 5.8 | 1.00 ± 0.07 | 1.01 ± 0.08 | 1.02 ± 0.07 | 1.02 ± 0.06 |
| VRR_D_F_SAMECENTER | 550.4 ± 34.8 | 532.0 ± 47.8 | 538.2 ± 33.3 | 542.0 ± 39.7 | 550.2 ± 45.2 | 1.03 ± 0.11 | 1.02 ± 0.09 | 1.02 ± 0.10 | 1.00 ± 0.10 |
| VRR_F_D_SAMECENTER | 528.3 ± 13.1 | 513.2 ± 7.4 | 520.0 ± 19.8 | 518.7 ± 17.5 | 520.6 ± 9.9 | 1.03 ± 0.03 | 1.02 ± 0.05 | 1.02 ± 0.04 | 1.01 ± 0.03 |
| VRR_G_P_SAMECENTER | 366.5 ± 18.0 | 353.7 ± 23.2 | 354.8 ± 15.0 | 354.5 ± 16.6 | 353.7 ± 16.7 | 1.04 ± 0.08 | 1.03 ± 0.07 | 1.03 ± 0.07 | 1.04 ± 0.07 |
| VRR_H_S_SAMECENTER | 228.5 ± 11.2 | 248.7 ± 12.7 | 231.9 ± 4.9 | 236.1 ± 5.6 | 235.5 ± 3.5 | 0.92 ± 0.07 | 0.99 ± 0.05 | 0.97 ± 0.05 | 0.97 ± 0.05 |
| VRR_P_G_SAMECENTER | 380.4 ± 14.6 | 380.3 ± 6.7 | 378.5 ± 11.6 | 376.5 ± 13.9 | 384.1 ± 16.9 | 1.00 ± 0.04 | 1.01 ± 0.05 | 1.01 ± 0.05 | 0.99 ± 0.06 |
| VRR_S_H_SAMECENTER | 219.9 ± 19.3 | 246.7 ± 22.2 | 227.6 ± 13.5 | 227.2 ± 14.7 | 238.2 ± 28.5 | 0.89 ± 0.11 | 0.97 ± 0.10 | 0.97 ± 0.11 | 0.92 ± 0.14 |
| VRR_D_G_SAMECENTER | 1114.0 ± 93.7 | 1185.8 ± 43.5 | 1189.6 ± 37.9 | 1183.2 ± 48.7 | 1180.8 ± 33.2 | 0.94 ± 0.09 | 0.94 ± 0.08 | 0.94 ± 0.09 | 0.94 ± 0.08 |
| VRR_F_F_SAMECENTER | 1305.0 ± 19.1 | 1293.2 ± 55.9 | 1225.7 ± 16.0 | 1220.5 ± 17.1 | 1220.7 ± 16.9 | 1.01 ± 0.05 | 1.06 ± 0.02 | 1.07 ± 0.02 | 1.07 ± 0.02 |
| VRR_G_D_SAMECENTER | 1115.1 ± 88.3 | 1178.7 ± 53.5 | 1178.3 ± 61.3 | 1186.5 ± 49.9 | 1177.9 ± 63.8 | 0.95 ± 0.09 | 0.95 ± 0.09 | 0.94 ± 0.08 | 0.95 ± 0.09 |
| VRR_H_P_SAMECENTER | 844.8 ± 16.9 | 807.4 ± 28.6 | 879.4 ± 82.3 | 879.7 ± 83.2 | 846.3 ± 32.6 | 1.05 ± 0.04 | 0.96 ± 0.09 | 0.96 ± 0.09 | 1.00 ± 0.04 |
| VRR_I_S_SAMECENTER | 391.7 ± 17.5 | 397.6 ± 10.9 | 397.1 ± 18.8 | 404.8 ± 23.1 | 407.8 ± 22.4 | 0.99 ± 0.05 | 0.99 ± 0.06 | 0.97 ± 0.07 | 0.96 ± 0.07 |
| VRR_P_H_SAMECENTER | 918.1 ± 64.7 | 840.8 ± 25.5 | 902.2 ± 85.2 | 902.3 ± 85.4 | 813.7 ± 33.1 | 1.09 ± 0.08 | 1.02 ± 0.12 | 1.02 ± 0.12 | 1.13 ± 0.09 |
| VRR_S_I_SAMECENTER | 414.5 ± 20.5 | 441.3 ± 50.1 | 449.2 ± 62.6 | 450.7 ± 65.5 | 457.0 ± 61.6 | 0.94 ± 0.12 | 0.92 ± 0.14 | 0.92 ± 0.14 | 0.91 ± 0.13 |
| VRR_D_H_SAMECENTER | 1940.1 ± 43.6 | 1922.1 ± 67.4 | 1943.0 ± 62.1 | 1935.9 ± 71.0 | 1907.6 ± 85.3 | 1.01 ± 0.04 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.02 ± 0.05 |
| VRR_F_G_SAMECENTER | 2180.7 ± 107.7 | 2226.2 ± 97.5 | 2167.5 ± 90.7 | 2156.3 ± 101.2 | 2210.5 ± 64.0 | 0.98 ± 0.06 | 1.01 ± 0.07 | 1.01 ± 0.07 | 0.99 ± 0.06 |
| VRR_G_F_SAMECENTER | 2239.5 ± 66.0 | 2126.9 ± 32.1 | 2132.7 ± 63.0 | 2130.6 ± 62.9 | 2218.2 ± 143.7 | 1.05 ± 0.03 | 1.05 ± 0.04 | 1.05 ± 0.04 | 1.01 ± 0.07 |
| VRR_H_D_SAMECENTER | 1959.2 ± 139.1 | 1907.3 ± 113.7 | 1900.8 ± 86.0 | 1906.9 ± 74.6 | 1863.4 ± 87.4 | 1.03 ± 0.10 | 1.03 ± 0.09 | 1.03 ± 0.08 | 1.05 ± 0.09 |
| VRR_I_P_SAMECENTER | 1368.1 ± 11.8 | 1343.7 ± 68.4 | 1386.1 ± 44.8 | 1388.3 ± 54.9 | 1418.2 ± 32.2 | 1.02 ± 0.05 | 0.99 ± 0.03 | 0.99 ± 0.04 | 0.96 ± 0.02 |
| VRR_J_S_SAMECENTER | 950.7 ± 69.4 | 996.6 ± 37.1 | 982.2 ± 27.5 | 970.0 ± 25.4 | 949.2 ± 31.3 | 0.95 ± 0.08 | 0.97 ± 0.08 | 0.98 ± 0.08 | 1.00 ± 0.08 |
| VRR_P_I_SAMECENTER | 1406.8 ± 18.9 | 1398.6 ± 47.8 | 1421.8 ± 62.5 | 1425.3 ± 82.0 | 1427.9 ± 25.3 | 1.01 ± 0.04 | 0.99 ± 0.05 | 0.99 ± 0.06 | 0.99 ± 0.02 |
| VRR_S_J_SAMECENTER | 920.2 ± 67.6 | 938.8 ± 146.9 | 919.1 ± 135.6 | 905.8 ± 128.4 | 932.6 ± 37.5 | 0.98 ± 0.17 | 1.00 ± 0.17 | 1.02 ± 0.16 | 0.99 ± 0.08 |
| VRR_D_I_SAMECENTER | 3344.5 ± 44.0 | 3284.7 ± 51.1 | 3345.1 ± 174.5 | 3345.0 ± 175.5 | 3345.5 ± 143.0 | 1.02 ± 0.02 | 1.00 ± 0.05 | 1.00 ± 0.05 | 1.00 ± 0.04 |
| VRR_F_H_SAMECENTER | 3646.6 ± 30.1 | 3472.0 ± 101.6 | 3533.4 ± 51.0 | 3481.1 ± 84.6 | 3673.0 ± 305.6 | 1.05 ± 0.03 | 1.03 ± 0.02 | 1.05 ± 0.03 | 0.99 ± 0.08 |
| VRR_G_G_SAMECENTER | 3774.7 ± 251.0 | 3731.9 ± 100.4 | 3776.3 ± 125.0 | 3775.4 ± 133.9 | 3792.7 ± 213.4 | 1.01 ± 0.07 | 1.00 ± 0.07 | 1.00 ± 0.08 | 1.00 ± 0.09 |
| VRR_H_F_SAMECENTER | 3605.0 ± 181.3 | 3542.3 ± 146.1 | 3566.2 ± 176.4 | 3560.6 ± 174.0 | 3654.5 ± 224.7 | 1.02 ± 0.07 | 1.01 ± 0.07 | 1.01 ± 0.07 | 0.99 ± 0.08 |
| VRR_I_D_SAMECENTER | 3341.1 ± 149.5 | 3122.1 ± 113.2 | 3263.3 ± 59.3 | 3265.1 ± 69.4 | 3380.7 ± 125.1 | 1.07 ± 0.06 | 1.02 ± 0.05 | 1.02 ± 0.05 | 0.99 ± 0.06 |
| VRR_J_P_SAMECENTER | 2506.6 ± 284.8 | 2448.5 ± 58.4 | 2468.9 ± 73.5 | 2427.1 ± 96.1 | 2498.8 ± 82.2 | 1.02 ± 0.12 | 1.02 ± 0.12 | 1.03 ± 0.12 | 1.00 ± 0.12 |
| VRR_K_S_SAMECENTER | 1826.0 ± 185.9 | 1941.4 ± 201.7 | 1152.1 ± 32.6 | 850.4 ± 43.6 | 854.0 ± 30.8 | 0.94 ± 0.14 | 1.58 ± 0.17 | 2.15 ± 0.24 | 2.14 ± 0.23 |
| VRR_P_J_SAMECENTER | 2588.5 ± 291.6 | 2631.1 ± 71.1 | 2642.9 ± 194.0 | 2647.8 ± 198.8 | 2703.9 ± 87.0 | 0.98 ± 0.11 | 0.98 ± 0.13 | 0.98 ± 0.13 | 0.96 ± 0.11 |
| VRR_S_K_SAMECENTER | 1874.9 ± 219.9 | 1896.9 ± 201.5 | 1166.5 ± 145.0 | 863.6 ± 34.6 | 870.1 ± 50.8 | 0.99 ± 0.16 | 1.61 ± 0.27 | 2.17 ± 0.27 | 2.15 ± 0.28 |

### Per kernel: float, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 876.5 ± 138.8 | 955.4 ± 184.1 | 962.8 ± 172.1 | 833.9 ± 7.9 | 826.7 ± 7.6 | 0.92 ± 0.23 | 0.91 ± 0.22 | 1.05 ± 0.17 | 1.06 ± 0.17 |
| HRR_D_P | 1380.0 ± 107.2 | 1517.1 ± 225.1 | 1361.6 ± 144.4 | 1443.9 ± 122.4 | 1430.8 ± 88.5 | 0.91 ± 0.15 | 1.01 ± 0.13 | 0.96 ± 0.11 | 0.96 ± 0.10 |
| HRR_P_D | 1236.3 ± 45.1 | 1270.8 ± 148.0 | 1443.9 ± 232.4 | 1285.2 ± 75.9 | 1366.0 ± 67.6 | 0.97 ± 0.12 | 0.86 ± 0.14 | 0.96 ± 0.07 | 0.91 ± 0.06 |
| HRR_D_D | 4380.5 ± 174.2 | 2769.9 ± 132.5 | 2618.9 ± 257.6 | 2450.2 ± 79.0 | 2333.5 ± 89.4 | 1.58 ± 0.10 | 1.67 ± 0.18 | 1.79 ± 0.09 | 1.88 ± 0.10 |
| HRR_F_P | 3905.7 ± 322.5 | 2708.0 ± 311.5 | 2088.3 ± 287.8 | 2035.1 ± 29.5 | 2047.3 ± 46.8 | 1.44 ± 0.20 | 1.87 ± 0.30 | 1.92 ± 0.16 | 1.91 ± 0.16 |
| HRR_P_F | 3416.3 ± 127.6 | 2634.5 ± 296.7 | 2078.0 ± 143.0 | 2003.2 ± 33.5 | 2105.2 ± 98.0 | 1.30 ± 0.15 | 1.64 ± 0.13 | 1.71 ± 0.07 | 1.62 ± 0.10 |
| HRR_D_F | 9512.8 ± 293.1 | 6977.3 ± 234.3 | 5351.2 ± 177.0 | 4833.2 ± 188.3 | 4648.8 ± 193.2 | 1.36 ± 0.06 | 1.78 ± 0.08 | 1.97 ± 0.10 | 2.05 ± 0.11 |
| HRR_F_D | 8979.2 ± 1276.4 | 6978.6 ± 323.5 | 5763.9 ± 261.4 | 4758.1 ± 264.2 | 4453.1 ± 287.7 | 1.29 ± 0.19 | 1.56 ± 0.23 | 1.89 ± 0.29 | 2.02 ± 0.31 |
| HRR_G_P | 7795.9 ± 672.5 | 5748.8 ± 283.4 | 4443.3 ± 146.9 | 4121.5 ± 179.7 | 3418.4 ± 95.7 | 1.36 ± 0.13 | 1.75 ± 0.16 | 1.89 ± 0.18 | 2.28 ± 0.21 |
| HRR_P_G | 7954.3 ± 1012.0 | 6140.7 ± 530.3 | 4449.4 ± 356.2 | 4415.8 ± 500.0 | 3453.1 ± 33.0 | 1.30 ± 0.20 | 1.79 ± 0.27 | 1.80 ± 0.31 | 2.30 ± 0.29 |
| HRR_D_G | 20333.1 ± 698.3 | 13655.1 ± 1300.4 | 11067.3 ± 290.1 | 10391.6 ± 564.9 | 7581.7 ± 187.1 | 1.49 ± 0.15 | 1.84 ± 0.08 | 1.96 ± 0.13 | 2.68 ± 0.11 |
| HRR_F_F | 18163.8 ± 1112.5 | 16581.3 ± 1956.7 | 13549.2 ± 367.1 | 13039.3 ± 774.2 | 11120.5 ± 570.4 | 1.10 ± 0.15 | 1.34 ± 0.09 | 1.39 ± 0.12 | 1.63 ± 0.13 |
| HRR_G_D | 18115.4 ± 768.8 | 13059.3 ± 1573.6 | 10137.0 ± 683.3 | 10427.4 ± 850.4 | 7559.0 ± 65.8 | 1.39 ± 0.18 | 1.79 ± 0.14 | 1.74 ± 0.16 | 2.40 ± 0.10 |
| HRR_H_P | 14993.8 ± 294.4 | 12392.9 ± 843.6 | 8411.5 ± 224.8 | 7196.4 ± 354.2 | 5939.7 ± 194.8 | 1.21 ± 0.09 | 1.78 ± 0.06 | 2.08 ± 0.11 | 2.52 ± 0.10 |
| HRR_P_H | 14026.2 ± 1680.0 | 11749.2 ± 1789.1 | 8188.0 ± 278.6 | 7758.9 ± 227.3 | 5834.6 ± 126.7 | 1.19 ± 0.23 | 1.71 ± 0.21 | 1.81 ± 0.22 | 2.40 ± 0.29 |
| HRR_D_H | 30933.4 ± 1737.3 | 24920.8 ± 772.1 | 20634.3 ± 1438.9 | 20266.1 ± 1117.3 | 13461.1 ± 358.7 | 1.24 ± 0.08 | 1.50 ± 0.13 | 1.53 ± 0.12 | 2.30 ± 0.14 |
| HRR_F_G | 34585.0 ± 1414.9 | 28449.7 ± 363.6 | 20877.0 ± 948.5 | 20812.1 ± 1347.8 | 14485.9 ± 65.1 | 1.22 ± 0.05 | 1.66 ± 0.10 | 1.66 ± 0.13 | 2.39 ± 0.10 |
| HRR_G_F | 35541.7 ± 1788.8 | 27833.9 ± 1267.1 | 20422.7 ± 1379.5 | 22205.6 ± 1267.5 | 16284.4 ± 853.0 | 1.28 ± 0.09 | 1.74 ± 0.15 | 1.60 ± 0.12 | 2.18 ± 0.16 |
| HRR_H_D | 28273.2 ± 739.7 | 24330.8 ± 578.6 | 20547.8 ± 1345.5 | 19017.2 ± 351.8 | 13458.2 ± 297.7 | 1.16 ± 0.04 | 1.38 ± 0.10 | 1.49 ± 0.05 | 2.10 ± 0.07 |
| HRR_I_P | 22333.6 ± 1326.8 | 19317.7 ± 2413.2 | 14005.9 ± 1220.1 | 12937.1 ± 2009.4 | 9318.5 ± 486.2 | 1.16 ± 0.16 | 1.59 ± 0.17 | 1.73 ± 0.29 | 2.40 ± 0.19 |
| HRR_P_I | 24211.9 ± 1206.4 | 20204.4 ± 358.3 | 13153.1 ± 963.9 | 12851.3 ± 990.1 | 9190.8 ± 268.4 | 1.20 ± 0.06 | 1.84 ± 0.16 | 1.88 ± 0.17 | 2.63 ± 0.15 |
| HRR_D_I | 45162.0 ± 5018.0 | 37416.8 ± 2617.1 | 27263.6 ± 1046.6 | 29365.7 ± 703.4 | 19542.3 ± 597.1 | 1.21 ± 0.16 | 1.66 ± 0.19 | 1.54 ± 0.17 | 2.31 ± 0.27 |
| HRR_F_H | 49403.3 ± 654.6 | 39913.9 ± 881.2 | 29457.8 ± 973.0 | 33510.6 ± 1232.8 | 18555.5 ± 1842.2 | 1.24 ± 0.03 | 1.68 ± 0.06 | 1.47 ± 0.06 | 2.66 ± 0.27 |
| HRR_G_G | 56024.5 ± 4483.3 | 42219.9 ± 2198.4 | 33643.7 ± 3012.1 | 34015.6 ± 2690.1 | 19721.8 ± 647.1 | 1.33 ± 0.13 | 1.67 ± 0.20 | 1.65 ± 0.19 | 2.84 ± 0.25 |
| HRR_H_F | 48189.1 ± 526.2 | 41276.2 ± 968.5 | 31988.9 ± 1275.1 | 31706.9 ± 1901.0 | 17490.8 ± 659.5 | 1.17 ± 0.03 | 1.51 ± 0.06 | 1.52 ± 0.09 | 2.76 ± 0.11 |
| HRR_I_D | 46061.9 ± 676.0 | 35495.0 ± 1209.5 | 25921.9 ± 1040.2 | 27165.6 ± 1961.0 | 18805.0 ± 473.6 | 1.30 ± 0.05 | 1.78 ± 0.08 | 1.70 ± 0.12 | 2.45 ± 0.07 |
| HRR_J_P | 36123.7 ± 1076.9 | 28184.3 ± 677.0 | 23543.5 ± 426.9 | 21310.8 ± 1080.8 | 17777.3 ± 1005.1 | 1.28 ± 0.05 | 1.53 ± 0.05 | 1.70 ± 0.10 | 2.03 ± 0.13 |
| HRR_P_J | 37095.9 ± 1292.2 | 30257.1 ± 2636.4 | 23236.5 ± 658.1 | 21772.7 ± 610.4 | 16807.5 ± 467.4 | 1.23 ± 0.12 | 1.60 ± 0.07 | 1.70 ± 0.08 | 2.21 ± 0.10 |
| HRR_P_P_SAMECENTER | 733.6 ± 152.9 | 688.2 ± 76.1 | 724.6 ± 92.3 | 657.0 ± 17.0 | 654.7 ± 38.8 | 1.07 ± 0.25 | 1.01 ± 0.25 | 1.12 ± 0.23 | 1.12 ± 0.24 |
| HRR_D_P_SAMECENTER | 1330.1 ± 137.2 | 1264.6 ± 143.1 | 1314.8 ± 38.8 | 1255.5 ± 47.4 | 874.7 ± 45.6 | 1.05 ± 0.16 | 1.01 ± 0.11 | 1.06 ± 0.12 | 1.52 ± 0.18 |
| HRR_P_D_SAMECENTER | 1343.2 ± 170.9 | 1303.5 ± 152.6 | 1333.8 ± 86.4 | 1292.4 ± 26.7 | 876.1 ± 22.9 | 1.03 ± 0.18 | 1.01 ± 0.14 | 1.04 ± 0.13 | 1.53 ± 0.20 |
| HRR_D_D_SAMECENTER | 1832.6 ± 149.5 | 1759.7 ± 138.5 | 1722.9 ± 48.8 | 1710.5 ± 86.5 | 1681.7 ± 42.4 | 1.04 ± 0.12 | 1.06 ± 0.09 | 1.07 ± 0.10 | 1.09 ± 0.09 |
| HRR_F_P_SAMECENTER | 1757.5 ± 160.6 | 1642.2 ± 102.7 | 1672.5 ± 46.0 | 1651.9 ± 95.2 | 1704.4 ± 64.8 | 1.07 ± 0.12 | 1.05 ± 0.10 | 1.06 ± 0.11 | 1.03 ± 0.10 |
| HRR_P_F_SAMECENTER | 1721.4 ± 187.8 | 1658.9 ± 105.5 | 1688.3 ± 95.8 | 1664.9 ± 103.4 | 1684.3 ± 47.8 | 1.04 ± 0.13 | 1.02 ± 0.13 | 1.03 ± 0.13 | 1.02 ± 0.12 |
| HRR_D_F_SAMECENTER | 2218.5 ± 97.2 | 2639.8 ± 368.9 | 2432.5 ± 269.2 | 2358.8 ± 212.1 | 2016.0 ± 58.8 | 0.84 ± 0.12 | 0.91 ± 0.11 | 0.94 ± 0.09 | 1.10 ± 0.06 |
| HRR_F_D_SAMECENTER | 2378.0 ± 199.5 | 2409.0 ± 230.2 | 2456.6 ± 256.9 | 2596.7 ± 290.2 | 2225.0 ± 230.7 | 0.99 ± 0.13 | 0.97 ± 0.13 | 0.92 ± 0.13 | 1.07 ± 0.14 |
| HRR_G_P_SAMECENTER | 2081.7 ± 231.1 | 2354.0 ± 73.0 | 2454.8 ± 353.9 | 2279.4 ± 301.6 | 2028.3 ± 102.1 | 0.88 ± 0.10 | 0.85 ± 0.15 | 0.91 ± 0.16 | 1.03 ± 0.13 |
| HRR_P_G_SAMECENTER | 2177.4 ± 111.8 | 2099.5 ± 77.7 | 2475.4 ± 173.6 | 2155.6 ± 164.3 | 2078.5 ± 191.2 | 1.04 ± 0.07 | 0.88 ± 0.08 | 1.01 ± 0.09 | 1.05 ± 0.11 |
| HRR_D_G_SAMECENTER | 3506.2 ± 165.3 | 4320.5 ± 494.2 | 3692.2 ± 259.9 | 3659.4 ± 236.5 | 3128.4 ± 105.0 | 0.81 ± 0.10 | 0.95 ± 0.08 | 0.96 ± 0.08 | 1.12 ± 0.06 |
| HRR_F_F_SAMECENTER | 3421.1 ± 231.6 | 4310.4 ± 472.4 | 3625.7 ± 266.4 | 3515.6 ± 227.8 | 3184.8 ± 47.3 | 0.79 ± 0.10 | 0.94 ± 0.09 | 0.97 ± 0.09 | 1.07 ± 0.07 |
| HRR_G_D_SAMECENTER | 3761.7 ± 107.9 | 3868.1 ± 288.0 | 3816.1 ± 76.7 | 3789.6 ± 53.3 | 3203.6 ± 55.0 | 0.97 ± 0.08 | 0.99 ± 0.03 | 0.99 ± 0.03 | 1.17 ± 0.04 |
| HRR_H_P_SAMECENTER | 3711.6 ± 635.0 | 4433.7 ± 241.3 | 3871.0 ± 93.7 | 3830.5 ± 149.9 | 2917.0 ± 52.9 | 0.84 ± 0.15 | 0.96 ± 0.17 | 0.97 ± 0.17 | 1.27 ± 0.22 |
| HRR_P_H_SAMECENTER | 3504.7 ± 148.7 | 3530.6 ± 341.6 | 3467.6 ± 15.4 | 3308.6 ± 96.0 | 2835.1 ± 76.1 | 0.99 ± 0.10 | 1.01 ± 0.04 | 1.06 ± 0.05 | 1.24 ± 0.06 |
| HRR_D_H_SAMECENTER | 5936.3 ± 572.7 | 6473.1 ± 551.7 | 6398.0 ± 416.4 | 6371.7 ± 537.0 | 4947.5 ± 177.9 | 0.92 ± 0.12 | 0.93 ± 0.11 | 0.93 ± 0.12 | 1.20 ± 0.12 |
| HRR_F_G_SAMECENTER | 6306.3 ± 797.6 | 6680.5 ± 783.3 | 6615.1 ± 803.6 | 6672.3 ± 546.9 | 4983.5 ± 148.9 | 0.94 ± 0.16 | 0.95 ± 0.17 | 0.95 ± 0.14 | 1.27 ± 0.16 |
| HRR_G_F_SAMECENTER | 6594.4 ± 356.3 | 6970.4 ± 52.7 | 7266.9 ± 214.6 | 7048.2 ± 94.1 | 5044.9 ± 16.9 | 0.95 ± 0.05 | 0.91 ± 0.06 | 0.94 ± 0.05 | 1.31 ± 0.07 |
| HRR_H_D_SAMECENTER | 6453.7 ± 181.2 | 6641.2 ± 438.9 | 6784.8 ± 133.0 | 6671.4 ± 59.3 | 4934.1 ± 148.2 | 0.97 ± 0.07 | 0.95 ± 0.03 | 0.97 ± 0.03 | 1.31 ± 0.05 |
| HRR_I_P_SAMECENTER | 6024.6 ± 357.6 | 6007.9 ± 449.0 | 5822.0 ± 140.6 | 5832.7 ± 91.9 | 4722.0 ± 240.3 | 1.00 ± 0.10 | 1.03 ± 0.07 | 1.03 ± 0.06 | 1.28 ± 0.10 |
| HRR_P_I_SAMECENTER | 6305.2 ± 307.3 | 6251.7 ± 127.3 | 5963.0 ± 246.0 | 5844.0 ± 214.6 | 4684.5 ± 221.4 | 1.01 ± 0.05 | 1.06 ± 0.07 | 1.08 ± 0.07 | 1.35 ± 0.09 |
| HRR_D_I_SAMECENTER | 13048.2 ± 847.3 | 13302.4 ± 585.9 | 8943.2 ± 535.0 | 6708.4 ± 302.0 | 7026.4 ± 388.7 | 0.98 ± 0.08 | 1.46 ± 0.13 | 1.95 ± 0.15 | 1.86 ± 0.16 |
| HRR_F_H_SAMECENTER | 12474.7 ± 2132.2 | 12914.1 ± 1791.8 | 9596.7 ± 1558.2 | 7174.9 ± 321.7 | 7624.9 ± 330.2 | 0.97 ± 0.21 | 1.30 ± 0.31 | 1.74 ± 0.31 | 1.64 ± 0.29 |
| HRR_G_G_SAMECENTER | 12628.0 ± 976.7 | 12419.6 ± 376.0 | 9016.2 ± 922.4 | 7079.2 ± 159.7 | 7414.1 ± 260.4 | 1.02 ± 0.08 | 1.40 ± 0.18 | 1.78 ± 0.14 | 1.70 ± 0.14 |
| HRR_H_F_SAMECENTER | 11852.6 ± 1024.9 | 11905.0 ± 1226.9 | 9342.1 ± 768.2 | 7070.2 ± 504.5 | 7139.1 ± 264.3 | 1.00 ± 0.13 | 1.27 ± 0.15 | 1.68 ± 0.19 | 1.66 ± 0.16 |
| HRR_I_D_SAMECENTER | 11239.8 ± 460.7 | 12442.1 ± 669.7 | 8559.7 ± 706.0 | 6611.3 ± 191.2 | 6697.4 ± 200.9 | 0.90 ± 0.06 | 1.31 ± 0.12 | 1.70 ± 0.09 | 1.68 ± 0.09 |
| HRR_J_P_SAMECENTER | 11733.2 ± 133.8 | 11733.5 ± 1241.5 | 8357.5 ± 575.3 | 6561.7 ± 108.3 | 6168.3 ± 153.0 | 1.00 ± 0.11 | 1.40 ± 0.10 | 1.79 ± 0.04 | 1.90 ± 0.05 |
| HRR_P_J_SAMECENTER | 11599.0 ± 72.8 | 11596.7 ± 10.7 | 9205.0 ± 415.1 | 6419.2 ± 90.9 | 6704.2 ± 396.1 | 1.00 ± 0.01 | 1.26 ± 0.06 | 1.81 ± 0.03 | 1.73 ± 0.10 |
| VRR_P_S | 389.5 ± 86.5 | 329.3 ± 61.7 | 343.6 ± 78.9 | 333.5 ± 2.0 | 337.1 ± 2.4 | 1.18 ± 0.34 | 1.13 ± 0.36 | 1.17 ± 0.26 | 1.16 ± 0.26 |
| VRR_S_P | 392.8 ± 43.1 | 379.2 ± 67.0 | 373.7 ± 72.4 | 369.3 ± 27.3 | 371.7 ± 11.2 | 1.04 ± 0.22 | 1.05 ± 0.23 | 1.06 ± 0.14 | 1.06 ± 0.12 |
| VRR_D_S | 639.0 ± 114.0 | 628.3 ± 133.9 | 633.0 ± 28.8 | 631.8 ± 28.6 | 623.7 ± 36.9 | 1.02 ± 0.28 | 1.01 ± 0.19 | 1.01 ± 0.19 | 1.02 ± 0.19 |
| VRR_P_P | 882.8 ± 173.5 | 881.5 ± 199.0 | 937.4 ± 113.9 | 785.0 ± 11.2 | 781.4 ± 12.1 | 1.00 ± 0.30 | 0.94 ± 0.22 | 1.12 ± 0.22 | 1.13 ± 0.22 |
| VRR_S_D | 671.5 ± 108.7 | 623.7 ± 121.9 | 655.0 ± 111.4 | 623.5 ± 36.2 | 609.1 ± 30.7 | 1.08 ± 0.27 | 1.03 ± 0.24 | 1.08 ± 0.19 | 1.10 ± 0.19 |
| VRR_D_P | 1760.9 ± 204.1 | 1312.7 ± 104.8 | 1454.7 ± 150.3 | 1382.5 ± 63.4 | 1295.3 ± 65.2 | 1.34 ± 0.19 | 1.21 ± 0.19 | 1.27 ± 0.16 | 1.36 ± 0.17 |
| VRR_F_S | 1077.8 ± 69.4 | 1044.0 ± 67.5 | 1003.2 ± 128.9 | 920.2 ± 34.8 | 897.8 ± 37.2 | 1.03 ± 0.09 | 1.07 ± 0.15 | 1.17 ± 0.09 | 1.20 ± 0.09 |
| VRR_P_D | 1796.3 ± 339.9 | 1257.4 ± 32.0 | 1355.1 ± 54.0 | 1337.4 ± 29.2 | 1321.0 ± 39.6 | 1.43 ± 0.27 | 1.33 ± 0.26 | 1.34 ± 0.26 | 1.36 ± 0.26 |
| VRR_S_F | 1043.8 ± 55.0 | 1043.1 ± 59.4 | 976.3 ± 161.7 | 925.0 ± 73.3 | 894.5 ± 52.3 | 1.00 ± 0.08 | 1.07 ± 0.19 | 1.13 ± 0.11 | 1.17 ± 0.09 |
| VRR_D_D | 8700.8 ± 356.1 | 4860.7 ± 127.6 | 4142.5 ± 136.3 | 3797.8 ± 337.9 | 3287.1 ± 140.1 | 1.79 ± 0.09 | 2.10 ± 0.11 | 2.29 ± 0.22 | 2.65 ± 0.16 |
| VRR_F_P | 6190.2 ± 104.4 | 3416.2 ± 316.2 | 2842.7 ± 116.2 | 2136.0 ± 93.7 | 2111.4 ± 45.7 | 1.81 ± 0.17 | 2.18 ± 0.10 | 2.90 ± 0.14 | 2.93 ± 0.08 |
| VRR_G_S | 1979.3 ± 155.4 | 1874.6 ± 183.0 | 1512.1 ± 44.9 | 1460.9 ± 50.3 | 1435.6 ± 23.2 | 1.06 ± 0.13 | 1.31 ± 0.11 | 1.35 ± 0.12 | 1.38 ± 0.11 |
| VRR_P_F | 6468.9 ± 328.7 | 3436.2 ± 414.0 | 2958.1 ± 120.9 | 3072.0 ± 159.1 | 3160.6 ± 169.4 | 1.88 ± 0.25 | 2.19 ± 0.14 | 2.11 ± 0.15 | 2.05 ± 0.15 |
| VRR_S_G | 2034.4 ± 158.9 | 1861.8 ± 102.1 | 1550.3 ± 161.7 | 1433.6 ± 7.6 | 1421.5 ± 14.7 | 1.09 ± 0.10 | 1.31 ± 0.17 | 1.42 ± 0.11 | 1.43 ± 0.11 |
| VRR_D_F | 19629.4 ± 203.7 | 12650.8 ± 838.6 | 11931.2 ± 976.6 | 11434.7 ± 1214.5 | 7455.3 ± 341.6 | 1.55 ± 0.10 | 1.65 ± 0.14 | 1.72 ± 0.18 | 2.63 ± 0.12 |
| VRR_F_D | 20294.7 ± 1246.2 | 12036.7 ± 877.0 | 8512.2 ± 73.0 | 7842.8 ± 277.9 | 5699.9 ± 320.0 | 1.69 ± 0.16 | 2.38 ± 0.15 | 2.59 ± 0.18 | 3.56 ± 0.30 |
| VRR_G_P | 13151.8 ± 1071.3 | 7100.7 ± 221.7 | 6023.5 ± 131.6 | 3965.1 ± 82.1 | 4145.7 ± 87.5 | 1.85 ± 0.16 | 2.18 ± 0.18 | 3.32 ± 0.28 | 3.17 ± 0.27 |
| VRR_H_S | 4210.8 ± 534.7 | 3373.7 ± 26.3 | 2481.9 ± 97.6 | 2529.8 ± 5.6 | 2578.5 ± 30.9 | 1.25 ± 0.16 | 1.70 ± 0.23 | 1.66 ± 0.21 | 1.63 ± 0.21 |
| VRR_P_G | 11617.5 ± 660.2 | 8036.5 ± 546.6 | 7512.3 ± 487.9 | 5095.2 ± 487.1 | 4408.1 ± 108.5 | 1.45 ± 0.13 | 1.55 ± 0.13 | 2.28 ± 0.25 | 2.64 ± 0.16 |
| VRR_S_H | 5499.7 ± 154.3 | 3796.3 ± 283.9 | 2517.5 ± 151.7 | 2570.7 ± 25.4 | 2700.3 ± 128.2 | 1.45 ± 0.12 | 2.18 ± 0.15 | 2.14 ± 0.06 | 2.04 ± 0.11 |
| VRR_D_G | 35354.5 ± 2863.4 | 26040.0 ± 852.6 | 25118.8 ± 1553.0 | 23732.4 ± 814.8 | 17576.0 ± 389.7 | 1.36 ± 0.12 | 1.41 ± 0.14 | 1.49 ± 0.13 | 2.01 ± 0.17 |
| VRR_F_F | 44396.5 ± 1330.3 | 31425.8 ± 1030.6 | 21363.2 ± 558.0 | 23502.3 ± 1347.5 | 14656.3 ± 547.6 | 1.41 ± 0.06 | 2.08 ± 0.08 | 1.89 ± 0.12 | 3.03 ± 0.15 |
| VRR_G_D | 41634.6 ± 4949.6 | 22454.5 ± 1172.8 | 17706.4 ± 793.5 | 16234.8 ± 1077.8 | 11867.0 ± 159.3 | 1.85 ± 0.24 | 2.35 ± 0.30 | 2.56 ± 0.35 | 3.51 ± 0.42 |
| VRR_H_P | 27485.6 ± 1629.1 | 12772.2 ± 814.7 | 11591.3 ± 248.4 | 8115.2 ± 881.2 | 6497.5 ± 187.7 | 2.15 ± 0.19 | 2.37 ± 0.15 | 3.39 ± 0.42 | 4.23 ± 0.28 |
| VRR_I_S | 7253.2 ± 336.2 | 6894.4 ± 367.7 | 4132.0 ± 315.5 | 3998.5 ± 51.7 | 4060.9 ± 48.7 | 1.05 ± 0.07 | 1.76 ± 0.16 | 1.81 ± 0.09 | 1.79 ± 0.09 |
| VRR_P_H | 20111.3 ± 1312.0 | 12185.9 ± 807.7 | 12175.3 ± 692.4 | 10360.3 ± 253.6 | 7884.9 ± 294.2 | 1.65 ± 0.15 | 1.65 ± 0.14 | 1.94 ± 0.14 | 2.55 ± 0.19 |
| VRR_S_I | 6779.0 ± 150.7 | 7376.6 ± 418.3 | 4470.1 ± 191.5 | 4095.4 ± 125.7 | 4063.3 ± 182.9 | 0.92 ± 0.06 | 1.52 ± 0.07 | 1.66 ± 0.06 | 1.67 ± 0.08 |
| VRR_D_H | 63314.6 ± 247.8 | 38913.5 ± 999.6 | 36604.1 ± 771.2 | 34727.9 ± 788.1 | 27237.2 ± 553.2 | 1.63 ± 0.04 | 1.73 ± 0.04 | 1.82 ± 0.04 | 2.32 ± 0.05 |
| VRR_F_G | 86478.7 ± 628.8 | 63844.7 ± 244.4 | 38601.0 ± 1961.1 | 32251.1 ± 2429.1 | 24193.9 ± 496.4 | 1.35 ± 0.01 | 2.24 ± 0.11 | 2.68 ± 0.20 | 3.57 ± 0.08 |
| VRR_G_F | 93650.0 ± 1129.9 | 53306.2 ± 3998.7 | 34594.8 ± 690.8 | 28131.4 ± 2167.2 | 18717.9 ± 543.2 | 1.76 ± 0.13 | 2.71 ± 0.06 | 3.33 ± 0.26 | 5.00 ± 0.16 |
| VRR_H_D | 83059.9 ± 370.4 | 36884.8 ± 2213.1 | 22695.1 ± 1200.8 | 23770.5 ± 993.1 | 17794.7 ± 270.6 | 2.25 ± 0.14 | 3.66 ± 0.19 | 3.49 ± 0.15 | 4.67 ± 0.07 |
| VRR_I_P | 53135.8 ± 485.8 | 19727.7 ± 742.8 | 20150.0 ± 327.0 | 15310.9 ± 264.7 | 13658.1 ± 571.0 | 2.69 ± 0.10 | 2.64 ± 0.05 | 3.47 ± 0.07 | 3.89 ± 0.17 |
| VRR_J_S | 13127.1 ± 751.3 | 12232.0 ± 212.3 | 8375.5 ± 6.3 | 6477.0 ± 299.5 | 7362.7 ± 211.2 | 1.07 ± 0.06 | 1.57 ± 0.09 | 2.03 ± 0.15 | 1.78 ± 0.11 |
| VRR_P_I | 35039.7 ± 1257.4 | 22349.1 ± 1257.5 | 20328.0 ± 1374.7 | 16960.0 ± 1176.1 | 15080.9 ± 753.4 | 1.57 ± 0.10 | 1.72 ± 0.13 | 2.07 ± 0.16 | 2.32 ± 0.14 |
| VRR_S_J | 13248.2 ± 382.5 | 12862.0 ± 628.0 | 8703.9 ± 241.7 | 7225.6 ± 358.8 | 7283.9 ± 555.1 | 1.03 ± 0.06 | 1.52 ± 0.06 | 1.83 ± 0.11 | 1.82 ± 0.15 |
| VRR_D_I | 101464.2 ± 799.5 | 53449.8 ± 3095.9 | 53288.6 ± 4119.5 | 43578.2 ± 2269.8 | 34540.8 ± 625.3 | 1.90 ± 0.11 | 1.90 ± 0.15 | 2.33 ± 0.12 | 2.94 ± 0.06 |
| VRR_F_H | 143405.6 ± 1857.2 | 92270.6 ± 446.0 | 60109.7 ± 762.1 | 54776.5 ± 2037.8 | 46108.5 ± 2250.3 | 1.55 ± 0.02 | 2.39 ± 0.04 | 2.62 ± 0.10 | 3.11 ± 0.16 |
| VRR_G_G | 180859.0 ± 11558.5 | 111857.3 ± 2220.3 | 51236.8 ± 934.3 | 47520.7 ± 2481.4 | 36885.2 ± 3966.7 | 1.62 ± 0.11 | 3.53 ± 0.23 | 3.81 ± 0.31 | 4.90 ± 0.61 |
| VRR_H_F | 179101.6 ± 11326.9 | 81771.5 ± 730.8 | 45220.1 ± 443.1 | 37702.1 ± 284.0 | 29415.4 ± 1090.2 | 2.19 ± 0.14 | 3.96 ± 0.25 | 4.75 ± 0.30 | 6.09 ± 0.45 |
| VRR_I_D | 144281.9 ± 1528.3 | 52204.6 ± 3815.0 | 32295.5 ± 864.7 | 31826.5 ± 497.0 | 22110.9 ± 848.9 | 2.76 ± 0.20 | 4.47 ± 0.13 | 4.53 ± 0.09 | 6.53 ± 0.26 |
| VRR_J_P | 83793.6 ± 639.0 | 31421.4 ± 937.7 | 27099.9 ± 646.8 | 23218.6 ± 420.1 | 17747.7 ± 557.2 | 2.67 ± 0.08 | 3.09 ± 0.08 | 3.61 ± 0.07 | 4.72 ± 0.15 |
| VRR_K_S | 21156.4 ± 349.8 | 19748.5 ± 1404.9 | 12708.7 ± 1313.9 | 10204.4 ± 374.6 | 10310.3 ± 338.5 | 1.07 ± 0.08 | 1.66 ± 0.17 | 2.07 ± 0.08 | 2.05 ± 0.08 |
| VRR_P_J | 56781.3 ± 252.5 | 33694.1 ± 378.3 | 28763.1 ± 286.9 | 26696.0 ± 483.2 | 21435.3 ± 186.9 | 1.69 ± 0.02 | 1.97 ± 0.02 | 2.13 ± 0.04 | 2.65 ± 0.03 |
| VRR_S_K | 20669.1 ± 251.6 | 19534.7 ± 104.4 | 14305.3 ± 471.7 | 11077.1 ± 235.6 | 10097.7 ± 583.0 | 1.06 ± 0.01 | 1.44 ± 0.05 | 1.87 ± 0.05 | 2.05 ± 0.12 |
| VRR_P_S_SAMECENTER | 388.8 ± 89.6 | 385.6 ± 75.1 | 346.7 ± 58.8 | 312.2 ± 2.8 | 309.8 ± 3.7 | 1.01 ± 0.30 | 1.12 ± 0.32 | 1.25 ± 0.29 | 1.26 ± 0.29 |
| VRR_S_P_SAMECENTER | 356.7 ± 26.4 | 370.1 ± 52.0 | 327.7 ± 46.4 | 322.2 ± 40.9 | 307.9 ± 17.6 | 0.96 ± 0.15 | 1.09 ± 0.17 | 1.11 ± 0.16 | 1.16 ± 0.11 |
| VRR_D_S_SAMECENTER | 671.9 ± 97.0 | 704.7 ± 125.7 | 689.1 ± 123.7 | 616.2 ± 8.9 | 616.3 ± 11.3 | 0.95 ± 0.22 | 0.97 ± 0.22 | 1.09 ± 0.16 | 1.09 ± 0.16 |
| VRR_P_P_SAMECENTER | 926.6 ± 171.4 | 878.1 ± 123.7 | 891.3 ± 65.9 | 831.9 ± 66.8 | 801.8 ± 40.4 | 1.06 ± 0.25 | 1.04 ± 0.21 | 1.11 ± 0.22 | 1.16 ± 0.22 |
| VRR_S_D_SAMECENTER | 642.0 ± 148.7 | 651.8 ± 92.0 | 659.0 ± 108.5 | 593.2 ± 37.2 | 578.8 ± 38.7 | 0.98 ± 0.27 | 0.97 ± 0.28 | 1.08 ± 0.26 | 1.11 ± 0.27 |
| VRR_D_P_SAMECENTER | 1447.3 ± 96.5 | 1352.5 ± 83.0 | 1366.2 ± 171.2 | 1257.7 ± 105.2 | 1435.7 ± 32.6 | 1.07 ± 0.10 | 1.06 ± 0.15 | 1.15 ± 0.12 | 1.01 ± 0.07 |
| VRR_F_S_SAMECENTER | 1225.8 ± 215.9 | 1195.4 ± 135.7 | 1217.7 ± 41.6 | 1134.1 ± 60.7 | 1115.0 ± 66.6 | 1.03 ± 0.21 | 1.01 ± 0.18 | 1.08 ± 0.20 | 1.10 ± 0.20 |
| VRR_P_D_SAMECENTER | 1412.7 ± 134.7 | 1363.9 ± 192.9 | 1313.6 ± 163.8 | 1199.3 ± 134.2 | 1395.6 ± 12.1 | 1.04 ± 0.18 | 1.08 ± 0.17 | 1.18 ± 0.17 | 1.01 ± 0.10 |
| VRR_S_F_SAMECENTER | 1226.3 ± 154.0 | 1261.9 ± 172.3 | 1251.8 ± 99.8 | 1183.2 ± 83.3 | 1171.4 ± 90.2 | 0.97 ± 0.18 | 0.98 ± 0.15 | 1.04 ± 0.15 | 1.05 ± 0.15 |
| VRR_D_D_SAMECENTER | 1924.0 ± 179.6 | 2029.4 ± 216.9 | 1988.7 ± 196.3 | 1904.1 ± 128.6 | 2101.3 ± 71.2 | 0.95 ± 0.13 | 0.97 ± 0.13 | 1.01 ± 0.12 | 0.92 ± 0.09 |
| VRR_F_P_SAMECENTER | 1604.1 ± 200.2 | 1642.3 ± 206.1 | 1826.0 ± 51.1 | 1774.3 ± 55.6 | 1833.4 ± 102.9 | 0.98 ± 0.17 | 0.88 ± 0.11 | 0.90 ± 0.12 | 0.87 ± 0.12 |
| VRR_G_S_SAMECENTER | 1492.2 ± 70.3 | 1297.7 ± 210.4 | 1537.2 ± 228.2 | 1478.8 ± 183.1 | 1456.5 ± 152.3 | 1.15 ± 0.19 | 0.97 ± 0.15 | 1.01 ± 0.13 | 1.02 ± 0.12 |
| VRR_P_F_SAMECENTER | 1820.9 ± 481.5 | 1929.2 ± 593.8 | 1831.2 ± 572.9 | 1785.8 ± 482.3 | 1841.9 ± 680.2 | 0.94 ± 0.38 | 0.99 ± 0.41 | 1.02 ± 0.39 | 0.99 ± 0.45 |
| VRR_S_G_SAMECENTER | 1546.0 ± 167.4 | 1306.9 ± 179.0 | 1561.6 ± 90.8 | 1517.0 ± 149.6 | 1415.4 ± 19.7 | 1.18 ± 0.21 | 0.99 ± 0.12 | 1.02 ± 0.15 | 1.09 ± 0.12 |
| VRR_D_F_SAMECENTER | 4040.9 ± 345.7 | 4005.0 ± 86.6 | 4067.1 ± 320.5 | 3945.4 ± 266.2 | 3233.3 ± 97.2 | 1.01 ± 0.09 | 0.99 ± 0.12 | 1.02 ± 0.11 | 1.25 ± 0.11 |
| VRR_F_D_SAMECENTER | 4062.6 ± 782.1 | 4162.9 ± 652.7 | 3799.4 ± 175.0 | 3446.5 ± 111.2 | 3370.2 ± 114.6 | 0.98 ± 0.24 | 1.07 ± 0.21 | 1.18 ± 0.23 | 1.21 ± 0.24 |
| VRR_G_P_SAMECENTER | 2416.7 ± 356.2 | 2648.8 ± 429.4 | 2689.1 ± 250.1 | 2531.0 ± 219.7 | 2363.2 ± 101.7 | 0.91 ± 0.20 | 0.90 ± 0.16 | 0.95 ± 0.16 | 1.02 ± 0.16 |
| VRR_H_S_SAMECENTER | 2104.5 ± 68.4 | 2158.9 ± 128.3 | 2279.8 ± 96.9 | 2255.5 ± 53.9 | 2248.2 ± 81.3 | 0.97 ± 0.07 | 0.92 ± 0.05 | 0.93 ± 0.04 | 0.94 ± 0.05 |
| VRR_P_G_SAMECENTER | 2353.1 ± 196.8 | 2344.2 ± 252.5 | 2342.5 ± 210.3 | 2282.2 ± 201.1 | 2341.4 ± 43.7 | 1.00 ± 0.14 | 1.00 ± 0.12 | 1.03 ± 0.13 | 1.00 ± 0.09 |
| VRR_S_H_SAMECENTER | 2045.7 ± 342.3 | 2050.6 ± 236.9 | 2151.9 ± 235.4 | 2219.9 ± 263.6 | 2123.7 ± 275.6 | 1.00 ± 0.20 | 0.95 ± 0.19 | 0.92 ± 0.19 | 0.96 ± 0.20 |
| VRR_D_G_SAMECENTER | 9953.2 ± 284.8 | 10068.5 ± 455.2 | 10163.8 ± 691.9 | 9965.6 ± 561.0 | 7081.1 ± 195.2 | 0.99 ± 0.05 | 0.98 ± 0.07 | 1.00 ± 0.06 | 1.41 ± 0.06 |
| VRR_F_F_SAMECENTER | 11126.6 ± 278.9 | 11157.9 ± 236.0 | 11344.6 ± 791.1 | 10855.5 ± 741.0 | 7327.2 ± 241.1 | 1.00 ± 0.03 | 0.98 ± 0.07 | 1.02 ± 0.07 | 1.52 ± 0.06 |
| VRR_G_D_SAMECENTER | 9902.3 ± 434.4 | 9330.5 ± 365.0 | 10249.8 ± 327.9 | 10466.4 ± 122.9 | 7338.5 ± 369.5 | 1.06 ± 0.06 | 0.97 ± 0.05 | 0.95 ± 0.04 | 1.35 ± 0.09 |
| VRR_H_P_SAMECENTER | 6465.6 ± 192.5 | 6354.4 ± 182.1 | 6797.7 ± 372.0 | 6878.9 ± 317.3 | 3778.7 ± 226.9 | 1.02 ± 0.04 | 0.95 ± 0.06 | 0.94 ± 0.05 | 1.71 ± 0.11 |
| VRR_I_S_SAMECENTER | 2388.2 ± 225.7 | 2463.8 ± 73.7 | 2679.5 ± 279.8 | 2717.8 ± 251.6 | 2698.9 ± 211.1 | 0.97 ± 0.10 | 0.89 ± 0.13 | 0.88 ± 0.12 | 0.88 ± 0.11 |
| VRR_P_H_SAMECENTER | 7014.7 ± 313.7 | 6424.6 ± 430.4 | 7026.2 ± 269.5 | 6783.9 ± 402.9 | 3773.8 ± 187.4 | 1.09 ± 0.09 | 1.00 ± 0.06 | 1.03 ± 0.08 | 1.86 ± 0.12 |
| VRR_S_I_SAMECENTER | 2621.9 ± 86.4 | 2859.2 ± 178.7 | 3001.2 ± 376.6 | 2924.9 ± 350.0 | 3005.4 ± 141.0 | 0.92 ± 0.06 | 0.87 ± 0.11 | 0.90 ± 0.11 | 0.87 ± 0.05 |
| VRR_D_H_SAMECENTER | 15652.4 ± 546.2 | 15803.7 ± 599.3 | 16158.4 ± 352.0 | 15727.7 ± 830.2 | 10780.3 ± 371.7 | 0.99 ± 0.05 | 0.97 ± 0.04 | 1.00 ± 0.06 | 1.45 ± 0.07 |
| VRR_F_G_SAMECENTER | 17283.5 ± 555.1 | 17026.8 ± 440.4 | 17414.1 ± 421.2 | 17145.8 ± 780.3 | 9191.2 ± 1339.5 | 1.02 ± 0.04 | 0.99 ± 0.04 | 1.01 ± 0.06 | 1.88 ± 0.28 |
| VRR_G_F_SAMECENTER | 17096.9 ± 328.9 | 17056.0 ± 326.7 | 17224.1 ± 1344.7 | 17497.3 ± 958.6 | 8053.6 ± 97.5 | 1.00 ± 0.03 | 0.99 ± 0.08 | 0.98 ± 0.06 | 2.12 ± 0.05 |
| VRR_H_D_SAMECENTER | 15961.4 ± 367.7 | 15767.0 ± 783.3 | 15532.6 ± 1129.9 | 15765.7 ± 780.5 | 10378.1 ± 589.1 | 1.01 ± 0.06 | 1.03 ± 0.08 | 1.01 ± 0.06 | 1.54 ± 0.09 |
| VRR_I_P_SAMECENTER | 11975.1 ± 83.9 | 10087.6 ± 723.2 | 12310.5 ± 607.1 | 11835.3 ± 694.5 | 8819.8 ± 154.6 | 1.19 ± 0.09 | 0.97 ± 0.05 | 1.01 ± 0.06 | 1.36 ± 0.03 |
| VRR_J_S_SAMECENTER | 5784.4 ± 346.7 | 5794.1 ± 415.6 | 5849.5 ± 561.0 | 5543.9 ± 380.6 | 4290.0 ± 98.2 | 1.00 ± 0.09 | 0.99 ± 0.11 | 1.04 ± 0.10 | 1.35 ± 0.09 |
| VRR_P_I_SAMECENTER | 11223.3 ± 197.9 | 12278.5 ± 179.6 | 12498.8 ± 498.6 | 12463.9 ± 535.2 | 8930.0 ± 250.3 | 0.91 ± 0.02 | 0.90 ± 0.04 | 0.90 ± 0.04 | 1.26 ± 0.04 |
| VRR_S_J_SAMECENTER | 5604.5 ± 441.3 | 5377.0 ± 473.5 | 5441.1 ± 653.1 | 5448.8 ± 228.9 | 4436.9 ± 124.4 | 1.04 ± 0.12 | 1.03 ± 0.15 | 1.03 ± 0.09 | 1.26 ± 0.11 |
| VRR_D_I_SAMECENTER | 23701.3 ± 350.3 | 23535.2 ± 927.0 | 23410.6 ± 631.4 | 23258.5 ± 547.3 | 11906.9 ± 221.9 | 1.01 ± 0.04 | 1.01 ± 0.03 | 1.02 ± 0.03 | 1.99 ± 0.05 |
| VRR_F_H_SAMECENTER | 25614.1 ± 470.9 | 24760.7 ± 1137.2 | 24591.4 ± 380.0 | 24230.0 ± 675.1 | 12835.0 ± 364.0 | 1.03 ± 0.05 | 1.04 ± 0.03 | 1.06 ± 0.04 | 2.00 ± 0.07 |
| VRR_G_G_SAMECENTER | 26033.1 ± 1362.3 | 26173.3 ± 724.7 | 26266.4 ± 531.4 | 26145.1 ± 419.1 | 16042.0 ± 618.6 | 0.99 ± 0.06 | 0.99 ± 0.06 | 1.00 ± 0.05 | 1.62 ± 0.11 |
| VRR_H_F_SAMECENTER | 25508.6 ± 1660.6 | 25146.1 ± 1060.2 | 25063.2 ± 806.7 | 24869.4 ± 824.4 | 15887.5 ± 2289.7 | 1.01 ± 0.08 | 1.02 ± 0.07 | 1.03 ± 0.07 | 1.61 ± 0.25 |
| VRR_I_D_SAMECENTER | 23731.0 ± 719.8 | 22805.0 ± 659.6 | 23425.7 ± 729.4 | 23308.3 ± 659.5 | 12100.1 ± 927.9 | 1.04 ± 0.04 | 1.01 ± 0.04 | 1.02 ± 0.04 | 1.96 ± 0.16 |
| VRR_J_P_SAMECENTER | 19270.6 ± 1551.9 | 19269.2 ± 579.0 | 19280.6 ± 789.5 | 19255.3 ± 719.5 | 12789.2 ± 105.9 | 1.00 ± 0.09 | 1.00 ± 0.09 | 1.00 ± 0.09 | 1.51 ± 0.12 |
| VRR_K_S_SAMECENTER | 11944.4 ± 1092.3 | 11435.8 ± 745.2 | 7764.4 ± 207.1 | 5820.4 ± 351.2 | 6016.2 ± 390.9 | 1.04 ± 0.12 | 1.54 ± 0.15 | 2.05 ± 0.22 | 1.99 ± 0.22 |
| VRR_P_J_SAMECENTER | 19234.1 ± 1789.4 | 20443.5 ± 171.5 | 20156.9 ± 892.1 | 20214.8 ± 764.2 | 12657.4 ± 317.6 | 0.94 ± 0.09 | 0.95 ± 0.10 | 0.95 ± 0.10 | 1.52 ± 0.15 |
| VRR_S_K_SAMECENTER | 12203.0 ± 649.3 | 11610.2 ± 778.4 | 8203.0 ± 485.3 | 5973.2 ± 102.8 | 6079.6 ± 401.1 | 1.05 ± 0.09 | 1.49 ± 0.12 | 2.04 ± 0.11 | 2.01 ± 0.17 |

