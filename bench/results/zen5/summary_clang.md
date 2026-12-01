## cxx: clang++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  points: 128000  repeats: 3

Times: mean ± sample standard deviation over 3 repeats, us for 128000 grid points (1000 kernel calls of 128 points).

Precision: median (max) relative standard deviation of the timings over all kernels

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| orig | 3.97% (30.8%) | 4.77% (31.2%) | 4.03% (37.1%) | 4.26% (35.3%) | 4.84% (25.2%) | 7.11% (40.7%) |
| ng1 | 3.16% (24.5%) | 3.27% (22.7%) | 3.63% (32.7%) | 3.68% (64.5%) | 4.21% (35.0%) | 4.86% (24.4%) |
| ng_alg | 2.93% (30.8%) | 3.35% (18.9%) | 3.04% (26.7%) | 3.73% (25.2%) | 3.68% (21.7%) | 5.36% (36.0%) |
| ng_untiled | 3.24% (26.8%) | 3.01% (13.6%) | 3.48% (10.9%) | 3.45% (27.5%) | 4.06% (22.0%) | 4.70% (25.6%) |
| ng_greedy | 3.81% (32.1%) | 2.95% (16.4%) | 2.81% (22.4%) | 3.05% (27.1%) | 2.85% (50.0%) | 3.30% (17.5%) |
| ng | 3.48% (26.1%) | 3.08% (16.0%) | 2.58% (15.4%) | 2.82% (23.0%) | 2.72% (22.5%) | 3.08% (18.4%) |

### ng1 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.55 [0.96 .. 3.12] | 1.49 [0.97 .. 3.12] | 1.36 [0.89 .. 3.02] | 1.59 [0.96 .. 3.14] | 1.53 [0.93 .. 3.10] | 1.46 [0.98 .. 2.71] |
| VRR same-center | 1.01 [0.83 .. 1.16] | 1.01 [0.91 .. 1.13] | 1.00 [0.88 .. 1.10] | 1.02 [0.81 .. 1.16] | 1.00 [0.88 .. 1.12] | 1.01 [0.85 .. 1.26] |
| HRR | 1.18 [1.01 .. 1.64] | 1.23 [0.99 .. 1.73] | 1.18 [0.91 .. 1.48] | 1.26 [1.02 .. 1.67] | 1.28 [1.01 .. 1.73] | 1.25 [0.89 .. 1.68] |
| HRR same-center | 1.01 [0.92 .. 1.09] | 1.02 [0.94 .. 1.07] | 1.03 [0.94 .. 1.11] | 1.00 [0.92 .. 1.16] | 0.99 [0.90 .. 1.12] | 0.95 [0.79 .. 1.09] |
| all | 1.18 [0.83 .. 3.12] | 1.18 [0.91 .. 3.12] | 1.14 [0.88 .. 3.02] | 1.21 [0.81 .. 3.14] | 1.19 [0.88 .. 3.10] | 1.16 [0.79 .. 2.71] |

#### ng1 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.03 | 1.02 | 1.07 | 1.44 | 1.82 | 1.59 | 1.54 | 1.64 | 1.77 |
| VRR | double n=2 | 1.02 | 1.07 | 1.05 | 1.37 | 1.65 | 1.53 | 1.50 | 1.60 | 1.67 |
| VRR | double n=10 | 0.94 | 0.98 | 1.05 | 1.22 | 1.42 | 1.36 | 1.38 | 1.47 | 1.57 |
| VRR | float n=1 | 0.99 | 1.13 | 1.09 | 1.31 | 1.73 | 1.66 | 1.64 | 1.81 | 1.82 |
| VRR | float n=2 | 1.04 | 1.12 | 1.03 | 1.27 | 1.59 | 1.60 | 1.56 | 1.72 | 1.79 |
| VRR | float n=10 | 1.00 | 1.07 | 1.08 | 1.21 | 1.54 | 1.55 | 1.44 | 1.57 | 1.72 |
| VRR same-center | double n=1 | 1.02 | 1.02 | 0.90 | 1.00 | 1.00 | 1.06 | 1.04 | 1.02 | 1.00 |
| VRR same-center | double n=2 | 1.02 | 1.06 | 0.98 | 1.06 | 0.99 | 0.99 | 1.03 | 1.00 | 0.99 |
| VRR same-center | double n=10 | 0.97 | 1.01 | 1.03 | 1.00 | 1.03 | 0.97 | 1.03 | 1.00 | 0.97 |
| VRR same-center | float n=1 | 1.02 | 0.96 | 1.01 | 0.98 | 1.01 | 1.05 | 1.10 | 1.00 | 0.99 |
| VRR same-center | float n=2 | 1.02 | 0.99 | 0.98 | 0.97 | 0.97 | 0.98 | 1.02 | 1.00 | 1.02 |
| VRR same-center | float n=10 | 1.02 | 0.97 | 0.96 | 1.02 | 1.06 | 0.96 | 1.01 | 1.00 | 1.03 |
| HRR | double n=1 |  |  | 1.12 | 1.03 | 1.56 | 1.32 | 1.16 | 1.09 | 1.09 |
| HRR | double n=2 |  |  | 1.13 | 1.02 | 1.68 | 1.32 | 1.24 | 1.16 | 1.15 |
| HRR | double n=10 |  |  | 0.97 | 0.93 | 1.47 | 1.18 | 1.19 | 1.17 | 1.19 |
| HRR | float n=1 |  |  | 1.10 | 1.03 | 1.53 | 1.47 | 1.32 | 1.19 | 1.16 |
| HRR | float n=2 |  |  | 1.09 | 1.01 | 1.56 | 1.45 | 1.35 | 1.22 | 1.21 |
| HRR | float n=10 |  |  | 0.94 | 0.94 | 1.39 | 1.43 | 1.35 | 1.22 | 1.23 |
| HRR same-center | double n=1 |  |  | 1.00 | 1.06 | 1.01 | 1.04 | 1.02 | 1.00 | 0.97 |
| HRR same-center | double n=2 |  |  | 1.01 | 1.06 | 1.00 | 1.02 | 1.03 | 1.02 | 0.99 |
| HRR same-center | double n=10 |  |  | 1.06 | 1.02 | 1.03 | 0.99 | 1.05 | 1.02 | 1.03 |
| HRR same-center | float n=1 |  |  | 1.02 | 1.03 | 1.00 | 1.01 | 1.00 | 1.04 | 0.97 |
| HRR same-center | float n=2 |  |  | 1.02 | 1.00 | 0.99 | 0.99 | 0.99 | 1.00 | 0.96 |
| HRR same-center | float n=10 |  |  | 1.00 | 1.04 | 1.01 | 0.90 | 0.90 | 0.97 | 0.96 |

### ng_alg vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.80 [0.87 .. 3.46] | 1.81 [0.94 .. 3.61] | 1.67 [0.96 .. 3.70] | 1.96 [0.97 .. 3.93] | 1.95 [1.01 .. 4.66] | 1.78 [0.91 .. 4.48] |
| VRR same-center | 1.03 [0.87 .. 1.43] | 1.03 [0.89 .. 1.44] | 1.00 [0.81 .. 1.26] | 1.07 [0.87 .. 1.75] | 1.03 [0.92 .. 1.66] | 1.00 [0.84 .. 1.48] |
| HRR | 1.28 [0.93 .. 1.76] | 1.42 [1.07 .. 1.94] | 1.42 [0.93 .. 1.75] | 1.46 [1.06 .. 2.21] | 1.57 [1.06 .. 1.99] | 1.57 [0.90 .. 2.13] |
| HRR same-center | 1.06 [1.00 .. 1.21] | 1.08 [1.01 .. 1.36] | 1.10 [0.96 .. 1.64] | 1.10 [0.97 .. 1.30] | 1.08 [0.92 .. 1.37] | 1.04 [0.82 .. 1.44] |
| all | 1.28 [0.87 .. 3.46] | 1.31 [0.89 .. 3.61] | 1.28 [0.81 .. 3.70] | 1.38 [0.87 .. 3.93] | 1.37 [0.92 .. 4.66] | 1.31 [0.82 .. 4.48] |

#### ng_alg vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.01 | 0.96 | 1.05 | 1.59 | 2.04 | 1.94 | 1.81 | 1.96 | 2.27 |
| VRR | double n=2 | 0.94 | 1.07 | 1.06 | 1.47 | 1.92 | 1.93 | 1.91 | 2.01 | 2.34 |
| VRR | double n=10 | 0.96 | 0.98 | 1.11 | 1.27 | 1.74 | 1.64 | 1.71 | 1.88 | 2.26 |
| VRR | float n=1 | 0.97 | 1.14 | 1.15 | 1.42 | 1.99 | 2.07 | 2.05 | 2.35 | 2.63 |
| VRR | float n=2 | 1.01 | 1.10 | 1.09 | 1.37 | 1.93 | 2.00 | 2.08 | 2.35 | 2.66 |
| VRR | float n=10 | 1.01 | 1.06 | 0.96 | 1.17 | 1.82 | 1.89 | 1.85 | 2.10 | 2.53 |
| VRR same-center | double n=1 | 1.01 | 1.01 | 0.98 | 1.03 | 1.00 | 1.02 | 1.05 | 1.01 | 1.10 |
| VRR same-center | double n=2 | 1.03 | 1.07 | 1.01 | 1.07 | 0.98 | 1.00 | 1.03 | 1.00 | 1.09 |
| VRR same-center | double n=10 | 1.00 | 0.99 | 1.03 | 1.00 | 1.01 | 0.97 | 1.00 | 0.96 | 1.05 |
| VRR same-center | float n=1 | 1.06 | 0.99 | 1.09 | 1.05 | 1.06 | 1.05 | 1.09 | 1.01 | 1.12 |
| VRR same-center | float n=2 | 1.02 | 1.00 | 1.04 | 0.99 | 1.02 | 0.99 | 1.01 | 1.01 | 1.13 |
| VRR same-center | float n=10 | 1.02 | 1.05 | 0.99 | 1.01 | 0.97 | 0.95 | 0.96 | 0.98 | 1.09 |
| HRR | double n=1 |  |  | 1.18 | 1.12 | 1.68 | 1.47 | 1.29 | 1.23 | 1.15 |
| HRR | double n=2 |  |  | 1.13 | 1.10 | 1.91 | 1.60 | 1.45 | 1.40 | 1.32 |
| HRR | double n=10 |  |  | 0.95 | 0.95 | 1.72 | 1.53 | 1.35 | 1.44 | 1.53 |
| HRR | float n=1 |  |  | 1.07 | 1.08 | 1.70 | 1.69 | 1.60 | 1.43 | 1.38 |
| HRR | float n=2 |  |  | 1.06 | 1.10 | 1.76 | 1.74 | 1.70 | 1.58 | 1.54 |
| HRR | float n=10 |  |  | 0.90 | 1.05 | 1.53 | 1.75 | 1.71 | 1.63 | 1.64 |
| HRR same-center | double n=1 |  |  | 1.00 | 1.14 | 1.06 | 1.04 | 1.02 | 1.03 | 1.10 |
| HRR same-center | double n=2 |  |  | 1.02 | 1.11 | 1.03 | 1.04 | 1.02 | 1.05 | 1.19 |
| HRR same-center | double n=10 |  |  | 1.12 | 1.02 | 1.04 | 1.02 | 1.05 | 1.02 | 1.33 |
| HRR same-center | float n=1 |  |  | 1.06 | 0.99 | 1.09 | 1.10 | 1.04 | 1.03 | 1.25 |
| HRR same-center | float n=2 |  |  | 1.06 | 1.00 | 1.07 | 1.05 | 1.01 | 0.99 | 1.30 |
| HRR same-center | float n=10 |  |  | 1.04 | 1.02 | 0.98 | 0.89 | 0.95 | 0.97 | 1.34 |

### ng_untiled vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.28 [0.97 .. 6.36] | 2.18 [0.96 .. 5.66] | 1.93 [0.97 .. 4.76] | 2.27 [1.01 .. 5.98] | 2.19 [1.06 .. 5.59] | 2.00 [1.02 .. 4.54] |
| VRR same-center | 1.10 [0.88 .. 2.11] | 1.10 [0.91 .. 1.87] | 1.09 [0.90 .. 1.53] | 1.10 [0.76 .. 2.41] | 1.10 [0.86 .. 2.26] | 1.10 [0.82 .. 2.06] |
| HRR | 1.35 [1.08 .. 1.76] | 1.49 [1.08 .. 1.95] | 1.55 [0.95 .. 1.84] | 1.46 [1.06 .. 2.13] | 1.58 [1.06 .. 2.16] | 1.63 [1.00 .. 2.20] |
| HRR same-center | 1.08 [0.97 .. 1.33] | 1.11 [1.01 .. 1.47] | 1.20 [1.01 .. 1.53] | 1.17 [0.98 .. 1.60] | 1.20 [0.99 .. 1.71] | 1.22 [0.85 .. 1.90] |
| all | 1.43 [0.88 .. 6.36] | 1.44 [0.91 .. 5.66] | 1.42 [0.90 .. 4.76] | 1.47 [0.76 .. 5.98] | 1.48 [0.86 .. 5.59] | 1.45 [0.82 .. 4.54] |

#### ng_untiled vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.07 | 1.02 | 1.07 | 1.59 | 2.20 | 2.22 | 2.41 | 2.96 | 3.56 |
| VRR | double n=2 | 1.03 | 1.09 | 1.08 | 1.49 | 2.07 | 2.21 | 2.25 | 2.78 | 3.29 |
| VRR | double n=10 | 1.13 | 0.99 | 1.11 | 1.27 | 1.97 | 1.97 | 1.93 | 2.33 | 2.84 |
| VRR | float n=1 | 1.01 | 1.14 | 1.17 | 1.42 | 2.10 | 2.26 | 2.31 | 3.04 | 3.52 |
| VRR | float n=2 | 1.06 | 1.09 | 1.07 | 1.35 | 1.96 | 2.26 | 2.26 | 2.97 | 3.36 |
| VRR | float n=10 | 1.02 | 1.22 | 1.11 | 1.20 | 1.89 | 2.24 | 2.00 | 2.47 | 2.88 |
| VRR same-center | double n=1 | 1.07 | 1.01 | 1.00 | 1.04 | 1.02 | 1.03 | 1.04 | 1.18 | 1.29 |
| VRR same-center | double n=2 | 1.02 | 1.07 | 1.02 | 1.07 | 1.01 | 1.00 | 1.06 | 1.14 | 1.27 |
| VRR same-center | double n=10 | 1.20 | 1.01 | 1.03 | 1.00 | 1.01 | 1.04 | 1.11 | 1.07 | 1.22 |
| VRR same-center | float n=1 | 1.13 | 0.98 | 1.08 | 1.04 | 1.04 | 1.05 | 1.14 | 1.10 | 1.21 |
| VRR same-center | float n=2 | 1.08 | 1.00 | 1.02 | 0.99 | 1.01 | 0.95 | 1.20 | 1.09 | 1.29 |
| VRR same-center | float n=10 | 1.03 | 1.20 | 1.12 | 1.07 | 1.01 | 0.92 | 1.21 | 1.05 | 1.25 |
| HRR | double n=1 |  |  | 1.20 | 1.12 | 1.64 | 1.34 | 1.35 | 1.38 | 1.30 |
| HRR | double n=2 |  |  | 1.13 | 1.11 | 1.84 | 1.49 | 1.51 | 1.53 | 1.48 |
| HRR | double n=10 |  |  | 0.95 | 0.98 | 1.80 | 1.70 | 1.59 | 1.58 | 1.65 |
| HRR | float n=1 |  |  | 1.08 | 1.09 | 1.67 | 1.53 | 1.52 | 1.45 | 1.49 |
| HRR | float n=2 |  |  | 1.06 | 1.09 | 1.72 | 1.67 | 1.65 | 1.61 | 1.66 |
| HRR | float n=10 |  |  | 1.00 | 1.09 | 1.64 | 1.95 | 1.79 | 1.63 | 1.65 |
| HRR same-center | double n=1 |  |  | 1.01 | 1.13 | 1.07 | 1.04 | 0.98 | 1.08 | 1.20 |
| HRR same-center | double n=2 |  |  | 1.03 | 1.10 | 1.04 | 1.04 | 1.02 | 1.11 | 1.29 |
| HRR same-center | double n=10 |  |  | 1.09 | 1.02 | 1.04 | 1.02 | 1.22 | 1.21 | 1.46 |
| HRR same-center | float n=1 |  |  | 1.07 | 0.99 | 1.08 | 1.09 | 1.04 | 1.14 | 1.49 |
| HRR same-center | float n=2 |  |  | 1.06 | 0.99 | 1.07 | 1.05 | 1.08 | 1.15 | 1.63 |
| HRR same-center | float n=10 |  |  | 1.13 | 1.08 | 1.01 | 0.92 | 1.16 | 1.17 | 1.75 |

### ng_greedy vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.24 [0.86 .. 6.39] | 2.12 [0.90 .. 5.90] | 2.23 [1.02 .. 6.33] | 2.19 [0.88 .. 5.99] | 2.11 [0.89 .. 5.84] | 2.27 [1.01 .. 6.31] |
| VRR same-center | 1.02 [0.60 .. 2.14] | 1.05 [0.71 .. 1.90] | 1.62 [0.97 .. 3.03] | 1.02 [0.57 .. 2.41] | 1.04 [0.69 .. 2.24] | 1.32 [0.86 .. 2.06] |
| HRR | 1.76 [1.30 .. 2.31] | 1.94 [1.24 .. 2.38] | 2.17 [1.04 .. 2.84] | 1.82 [1.15 .. 2.57] | 1.97 [1.10 .. 2.52] | 2.09 [0.91 .. 3.17] |
| HRR same-center | 1.19 [0.99 .. 1.66] | 1.23 [1.03 .. 1.56] | 1.37 [0.88 .. 2.00] | 1.21 [1.02 .. 1.59] | 1.28 [1.06 .. 1.73] | 1.30 [0.95 .. 1.80] |
| all | 1.49 [0.60 .. 6.39] | 1.51 [0.71 .. 5.90] | 1.83 [0.88 .. 6.33] | 1.49 [0.57 .. 5.99] | 1.52 [0.69 .. 5.84] | 1.70 [0.86 .. 6.31] |

#### ng_greedy vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.04 | 1.01 | 0.91 | 1.52 | 2.17 | 2.19 | 2.38 | 2.97 | 3.61 |
| VRR | double n=2 | 1.02 | 1.03 | 0.91 | 1.39 | 2.09 | 2.14 | 2.22 | 2.73 | 3.29 |
| VRR | double n=10 | 1.20 | 1.05 | 1.12 | 1.28 | 2.03 | 2.45 | 2.40 | 2.89 | 3.39 |
| VRR | float n=1 | 1.01 | 1.05 | 0.92 | 1.33 | 2.05 | 2.25 | 2.31 | 2.99 | 3.47 |
| VRR | float n=2 | 1.05 | 1.01 | 0.92 | 1.26 | 1.95 | 2.19 | 2.29 | 2.90 | 3.21 |
| VRR | float n=10 | 1.02 | 1.11 | 1.10 | 1.27 | 1.96 | 2.45 | 2.58 | 2.94 | 3.52 |
| VRR same-center | double n=1 | 1.06 | 0.97 | 0.91 | 0.82 | 0.72 | 0.97 | 1.03 | 1.19 | 1.28 |
| VRR same-center | double n=2 | 1.02 | 1.07 | 0.95 | 0.92 | 0.84 | 0.95 | 1.06 | 1.15 | 1.27 |
| VRR same-center | double n=10 | 1.28 | 1.02 | 1.00 | 1.04 | 1.13 | 1.59 | 1.99 | 2.01 | 2.27 |
| VRR same-center | float n=1 | 1.11 | 1.00 | 0.94 | 0.79 | 0.77 | 0.96 | 1.14 | 1.12 | 1.20 |
| VRR same-center | float n=2 | 1.04 | 0.99 | 0.94 | 0.85 | 0.78 | 0.92 | 1.20 | 1.10 | 1.28 |
| VRR same-center | float n=10 | 1.02 | 1.19 | 1.09 | 1.04 | 0.95 | 1.13 | 1.44 | 1.50 | 1.80 |
| HRR | double n=1 |  |  | 1.50 | 1.34 | 2.18 | 1.87 | 1.80 | 1.74 | 1.70 |
| HRR | double n=2 |  |  | 1.36 | 1.25 | 2.30 | 2.09 | 2.05 | 1.98 | 1.96 |
| HRR | double n=10 |  |  | 1.13 | 1.05 | 2.04 | 2.42 | 2.46 | 2.32 | 2.44 |
| HRR | float n=1 |  |  | 1.31 | 1.24 | 2.02 | 1.92 | 1.94 | 1.79 | 1.93 |
| HRR | float n=2 |  |  | 1.21 | 1.18 | 2.13 | 2.14 | 2.17 | 2.02 | 2.06 |
| HRR | float n=10 |  |  | 1.07 | 0.97 | 1.74 | 2.26 | 2.34 | 2.34 | 2.49 |
| HRR same-center | double n=1 |  |  | 0.99 | 1.64 | 1.40 | 1.09 | 1.07 | 1.15 | 1.22 |
| HRR same-center | double n=2 |  |  | 1.04 | 1.54 | 1.20 | 1.13 | 1.15 | 1.23 | 1.33 |
| HRR same-center | double n=10 |  |  | 0.88 | 1.13 | 1.07 | 1.16 | 1.31 | 1.50 | 1.79 |
| HRR same-center | float n=1 |  |  | 1.02 | 1.08 | 1.28 | 1.21 | 1.11 | 1.17 | 1.38 |
| HRR same-center | float n=2 |  |  | 1.15 | 1.15 | 1.23 | 1.21 | 1.13 | 1.27 | 1.54 |
| HRR same-center | float n=10 |  |  | 1.15 | 1.57 | 0.99 | 1.08 | 1.16 | 1.29 | 1.72 |

### ng vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.29 [1.02 .. 6.39] | 2.15 [1.01 .. 5.84] | 2.21 [0.96 .. 6.03] | 2.25 [1.03 .. 6.05] | 2.17 [1.04 .. 5.85] | 2.31 [1.02 .. 6.72] |
| VRR same-center | 1.10 [0.89 .. 2.13] | 1.10 [0.90 .. 1.92] | 1.63 [0.96 .. 3.13] | 1.10 [0.76 .. 2.42] | 1.09 [0.89 .. 2.21] | 1.33 [0.88 .. 2.02] |
| HRR | 1.76 [1.31 .. 2.30] | 1.94 [1.31 .. 2.40] | 2.18 [1.05 .. 2.81] | 1.82 [1.20 .. 2.60] | 1.96 [1.14 .. 2.54] | 2.10 [0.94 .. 3.13] |
| HRR same-center | 1.19 [0.99 .. 1.63] | 1.24 [1.06 .. 1.55] | 1.38 [0.85 .. 1.98] | 1.23 [1.02 .. 1.59] | 1.29 [1.07 .. 1.73] | 1.32 [0.99 .. 1.82] |
| all | 1.53 [0.89 .. 6.39] | 1.54 [0.90 .. 5.84] | 1.83 [0.85 .. 6.03] | 1.54 [0.76 .. 6.05] | 1.56 [0.89 .. 5.85] | 1.72 [0.88 .. 6.72] |

#### ng vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 | 1.06 | 1.05 | 1.11 | 1.59 | 2.16 | 2.20 | 2.38 | 2.96 | 3.61 |
| VRR | double n=2 | 1.04 | 1.09 | 1.09 | 1.47 | 2.09 | 2.15 | 2.22 | 2.71 | 3.26 |
| VRR | double n=10 | 1.24 | 0.98 | 1.11 | 1.24 | 1.98 | 2.44 | 2.47 | 2.84 | 3.36 |
| VRR | float n=1 | 1.03 | 1.12 | 1.13 | 1.46 | 2.04 | 2.25 | 2.30 | 2.99 | 3.48 |
| VRR | float n=2 | 1.04 | 1.09 | 1.06 | 1.38 | 1.94 | 2.21 | 2.29 | 2.89 | 3.33 |
| VRR | float n=10 | 1.02 | 1.25 | 1.16 | 1.30 | 1.95 | 2.49 | 2.60 | 2.97 | 3.57 |
| VRR same-center | double n=1 | 1.06 | 1.01 | 1.00 | 0.98 | 1.05 | 1.05 | 1.03 | 1.20 | 1.28 |
| VRR same-center | double n=2 | 1.01 | 1.07 | 1.02 | 1.06 | 1.02 | 1.00 | 1.06 | 1.15 | 1.27 |
| VRR same-center | double n=10 | 1.29 | 1.06 | 1.02 | 1.07 | 1.06 | 1.57 | 1.98 | 2.11 | 2.28 |
| VRR same-center | float n=1 | 1.13 | 1.00 | 1.07 | 1.00 | 1.06 | 1.03 | 1.14 | 1.13 | 1.20 |
| VRR same-center | float n=2 | 1.04 | 0.99 | 1.03 | 0.98 | 0.99 | 0.95 | 1.20 | 1.10 | 1.28 |
| VRR same-center | float n=10 | 1.02 | 1.19 | 1.14 | 1.08 | 0.98 | 1.10 | 1.46 | 1.50 | 1.82 |
| HRR | double n=1 |  |  | 1.49 | 1.36 | 2.14 | 1.88 | 1.79 | 1.74 | 1.71 |
| HRR | double n=2 |  |  | 1.36 | 1.31 | 2.31 | 2.10 | 2.05 | 1.95 | 1.95 |
| HRR | double n=10 |  |  | 1.05 | 1.13 | 2.02 | 2.45 | 2.51 | 2.33 | 2.43 |
| HRR | float n=1 |  |  | 1.31 | 1.28 | 1.95 | 1.92 | 1.94 | 1.79 | 1.93 |
| HRR | float n=2 |  |  | 1.19 | 1.20 | 2.08 | 2.18 | 2.18 | 1.97 | 2.03 |
| HRR | float n=10 |  |  | 1.03 | 1.01 | 1.70 | 2.32 | 2.36 | 2.34 | 2.48 |
| HRR same-center | double n=1 |  |  | 0.99 | 1.61 | 1.41 | 1.09 | 1.08 | 1.15 | 1.22 |
| HRR same-center | double n=2 |  |  | 1.06 | 1.53 | 1.27 | 1.15 | 1.15 | 1.23 | 1.33 |
| HRR same-center | double n=10 |  |  | 0.85 | 1.18 | 1.17 | 1.12 | 1.32 | 1.51 | 1.79 |
| HRR same-center | float n=1 |  |  | 1.04 | 1.11 | 1.32 | 1.23 | 1.11 | 1.17 | 1.40 |
| HRR same-center | float n=2 |  |  | 1.10 | 1.18 | 1.24 | 1.22 | 1.13 | 1.27 | 1.58 |
| HRR same-center | float n=10 |  |  | 1.14 | 1.61 | 1.01 | 1.07 | 1.17 | 1.31 | 1.76 |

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
| HRR_P_P | ng_greedy, ng (1.50x) | ng, ng_greedy (1.36x) | ng_greedy (1.13x) | ng, ng_greedy (1.31x) | ng_greedy, ng (1.21x) | ng_greedy (1.07x) |
| HRR_D_P | ng, ng_greedy (1.40x) | ng (1.31x) | ng (1.15x) | ng, ng_greedy (1.37x) | ng, ng_greedy (1.28x) | ng_untiled (1.03x) |
| HRR_P_D | ng, ng_greedy (1.31x) | ng (1.31x) | ng (1.10x) | ng (1.20x) | ng, ng_greedy (1.14x) | ng_untiled (1.15x) |
| HRR_D_D | ng_greedy, ng (2.16x) | ng, ng_greedy (2.40x) | ng, ng_greedy (2.09x) | ng_greedy, ng (1.96x) | ng_greedy, ng (2.22x) | ng, ng_greedy (1.87x) |
| HRR_F_P | ng_greedy (2.08x) | ng_greedy, ng (2.26x) | ng_greedy, ng (2.06x) | ng_greedy (2.16x) | ng_greedy (2.15x) | ng_untiled, ng_greedy (1.68x) |
| HRR_P_F | ng_greedy, ng (2.31x) | ng, ng_greedy (2.29x) | ng_greedy, ng (1.99x) | ng_greedy (1.94x) | ng_greedy, ng (2.03x) | ng_greedy, ng (1.71x) |
| HRR_D_F | ng, ng_greedy (1.77x) | ng, ng_greedy (2.06x) | ng, ng_greedy (2.55x) | ng, ng_greedy, ng_alg (1.62x) | ng, ng_greedy (1.88x) | ng, ng_greedy (2.10x) |
| HRR_F_D | ng, ng_greedy (1.84x) | ng, ng_greedy (2.13x) | ng_greedy, ng (2.84x) | ng_greedy, ng (1.95x) | ng_greedy, ng (2.23x) | ng, ng_greedy (2.33x) |
| HRR_G_P | ng_greedy, ng (2.02x) | ng, ng_greedy (2.18x) | ng, ng_greedy (2.26x) | ng, ng_greedy (2.10x) | ng (2.28x) | ng, ng_greedy (2.39x) |
| HRR_P_G | ng_greedy, ng (1.90x) | ng_greedy, ng (2.02x) | ng_greedy, ng (2.22x) | ng_greedy, ng (2.09x) | ng, ng_greedy (2.37x) | ng (2.48x) |
| HRR_D_G | ng_greedy, ng (1.70x) | ng_greedy, ng (1.97x) | ng, ng_greedy (2.48x) | ng_greedy, ng (1.84x) | ng, ng_greedy (2.09x) | ng, ng_greedy (2.39x) |
| HRR_F_F | ng_greedy, ng (1.55x) | ng_greedy, ng (1.86x) | ng (2.15x) | ng_greedy, ng (1.37x) | ng, ng_greedy (1.64x) | ng_greedy, ng (1.65x) |
| HRR_G_D | ng, ng_greedy (2.00x) | ng, ng_greedy (2.22x) | ng, ng_greedy (2.52x) | ng_greedy, ng (1.99x) | ng_greedy, ng (2.37x) | ng, ng_greedy (2.84x) |
| HRR_H_P | ng, ng_greedy (1.78x) | ng, ng_greedy (2.05x) | ng_greedy, ng (2.84x) | ng, ng_greedy (2.11x) | ng_greedy, ng (2.39x) | ng, ng_greedy (2.63x) |
| HRR_P_H | ng_greedy, ng (2.02x) | ng, ng_greedy (2.21x) | ng_greedy, ng (2.65x) | ng, ng_greedy (2.60x) | ng, ng_greedy (2.54x) | ng, ng_greedy (2.51x) |
| HRR_D_H | ng, ng_greedy (1.74x) | ng, ng_greedy (1.84x) | ng, ng_greedy (2.19x) | ng_greedy, ng (1.80x) | ng_greedy (2.01x) | ng_greedy (2.19x) |
| HRR_F_G | ng, ng_greedy (1.82x) | ng, ng_greedy (2.00x) | ng, ng_greedy (2.61x) | ng, ng_greedy (1.76x) | ng_greedy, ng (1.94x) | ng_greedy, ng (2.41x) |
| HRR_G_F | ng_greedy, ng (1.44x) | ng_greedy (1.75x) | ng_greedy (2.14x) | ng_greedy, ng (1.43x) | ng_greedy, ng (1.77x) | ng, ng_greedy (2.16x) |
| HRR_H_D | ng_greedy, ng (1.83x) | ng_greedy, ng (2.14x) | ng_greedy, ng (2.33x) | ng_greedy, ng (1.82x) | ng_greedy, ng (2.00x) | ng_greedy, ng (2.14x) |
| HRR_I_P | ng_greedy, ng (1.73x) | ng_greedy, ng (2.03x) | ng (2.44x) | ng, ng_greedy (2.32x) | ng, ng_greedy (2.45x) | ng, ng_greedy (2.82x) |
| HRR_P_I | ng, ng_greedy (1.99x) | ng, ng_greedy (2.15x) | ng, ng_greedy (2.42x) | ng, ng_greedy (1.77x) | ng, ng_greedy (2.04x) | ng, ng_greedy (2.49x) |
| HRR_D_I | ng, ng_greedy (1.87x) | ng, ng_greedy (1.98x) | ng (2.43x) | ng_greedy, ng (2.01x) | ng, ng_greedy (2.14x) | ng_greedy, ng (2.43x) |
| HRR_F_H | ng, ng_greedy (1.53x) | ng_greedy, ng (1.88x) | ng, ng_greedy (2.77x) | ng, ng_greedy (2.14x) | ng, ng_greedy (2.30x) | ng_greedy, ng (3.17x) |
| HRR_G_G | ng_greedy, ng (1.39x) | ng_greedy, ng (1.77x) | ng, ng_greedy (2.70x) | ng, ng_greedy (1.88x) | ng_greedy, ng (2.03x) | ng, ng_greedy (2.86x) |
| HRR_H_F | ng_greedy, ng (1.59x) | ng_greedy, ng (1.92x) | ng_greedy, ng (2.79x) | ng, ng_greedy (1.78x) | ng, ng_greedy (1.98x) | ng, ng_greedy (2.85x) |
| HRR_I_D | ng (1.84x) | ng, ng_greedy (2.11x) | ng_greedy (2.33x) | ng_greedy, ng (1.93x) | ng_greedy, ng (2.12x) | ng_greedy (2.34x) |
| HRR_J_P | ng, ng_greedy (1.82x) | ng_greedy, ng (2.01x) | ng_greedy, ng (2.12x) | ng_greedy, ng (2.18x) | ng_greedy (2.16x) | ng, ng_greedy (2.12x) |
| HRR_P_J | ng_greedy, ng (2.07x) | ng_greedy, ng (2.11x) | ng, ng_greedy (2.23x) | ng_greedy, ng (1.66x) | ng, ng_greedy (1.80x) | ng, ng_greedy (1.99x) |
| HRR_P_P_SAMECENTER | ng_untiled, orig, ng_alg, ng1, ng_greedy, ng (1.01x) | ng, ng_greedy (1.06x) | ng_alg, ng_untiled (1.12x) | ng_untiled, ng_alg (1.07x) | ng_greedy (1.15x) | ng_greedy, ng, ng_untiled (1.15x) |
| HRR_D_P_SAMECENTER | ng_greedy, ng (1.62x) | ng_greedy, ng (1.56x) | ng (1.18x) | ng (1.12x) | ng (1.19x) | ng (1.62x) |
| HRR_P_D_SAMECENTER | ng_greedy, ng (1.66x) | ng_greedy, ng (1.53x) | ng (1.19x) | ng_greedy, ng (1.12x) | ng_greedy, ng (1.19x) | ng, ng_greedy (1.60x) |
| HRR_D_D_SAMECENTER | ng_greedy, ng (1.36x) | ng (1.18x) | ng (1.25x) | ng_untiled, ng_greedy, ng_alg, ng (1.15x) | ng, ng_greedy (1.26x) | ng (1.06x) |
| HRR_F_P_SAMECENTER | ng, ng_greedy (1.45x) | ng (1.31x) | ng (1.14x) | ng (1.49x) | ng, ng_greedy (1.28x) | ng_untiled, ng1, orig, ng (1.00x) |
| HRR_P_F_SAMECENTER | ng, ng_greedy (1.43x) | ng (1.31x) | ng (1.11x) | ng (1.35x) | ng_greedy, ng (1.21x) | ng1, ng_greedy, ng_untiled, orig (1.03x) |
| HRR_D_F_SAMECENTER | ng, ng_greedy (1.07x) | ng, ng_untiled, ng_alg, ng_greedy (1.06x) | ng_greedy (1.15x) | ng, ng_greedy (1.30x) | ng_greedy, ng (1.25x) | ng_greedy, ng (1.12x) |
| HRR_F_D_SAMECENTER | ng, ng_greedy (1.09x) | ng, ng_greedy, ng_untiled (1.06x) | ng_greedy (1.17x) | ng, ng_greedy (1.24x) | ng, ng_greedy (1.26x) | ng_greedy, ng (1.06x) |
| HRR_G_P_SAMECENTER | ng, ng_greedy (1.17x) | ng, ng_greedy (1.26x) | ng_greedy, ng (1.17x) | ng, ng_greedy (1.20x) | ng_greedy, ng (1.21x) | ng_greedy, ng (1.06x) |
| HRR_P_G_SAMECENTER | ng_greedy, ng, ng_alg, ng_untiled, ng1 (1.06x) | ng, ng_greedy (1.24x) | ng_greedy (1.17x) | ng, ng_greedy (1.17x) | ng, ng_greedy (1.17x) | ng, ng_greedy (1.11x) |
| HRR_D_G_SAMECENTER | ng_greedy, ng, ng1 (1.04x) | ng_greedy, ng (1.17x) | ng_greedy, ng, ng_untiled (1.34x) | ng, ng_greedy (1.08x) | ng, ng_greedy (1.10x) | ng, ng_greedy (1.12x) |
| HRR_F_F_SAMECENTER | ng, ng_greedy (1.06x) | ng_greedy, ng (1.09x) | ng_greedy, ng (1.33x) | ng, ng_untiled, ng_greedy, ng_alg, orig (1.02x) | ng, ng_untiled, ng_greedy (1.07x) | ng, ng_untiled (1.18x) |
| HRR_G_D_SAMECENTER | ng, ng_greedy (1.07x) | ng, ng_greedy (1.16x) | ng, ng_greedy (1.22x) | ng, ng_greedy, ng_untiled (1.16x) | ng_greedy, ng (1.19x) | ng_untiled, ng, ng_greedy (1.20x) |
| HRR_H_P_SAMECENTER | ng, ng_greedy (1.13x) | ng_greedy, ng (1.19x) | ng, ng_greedy (1.37x) | ng_greedy, ng (1.18x) | ng_greedy, ng (1.14x) | ng, ng_greedy (1.17x) |
| HRR_P_H_SAMECENTER | ng_greedy, ng (1.09x) | ng, ng_greedy (1.16x) | ng (1.37x) | ng_greedy, ng (1.10x) | ng_greedy, ng (1.18x) | ng_untiled (1.25x) |
| HRR_D_H_SAMECENTER | ng_greedy, ng (1.15x) | ng, ng_greedy (1.23x) | ng, ng_greedy (1.50x) | ng_untiled, ng, ng_greedy (1.06x) | ng_greedy, ng (1.10x) | ng, ng_greedy, ng_untiled (1.16x) |
| HRR_F_G_SAMECENTER | ng_greedy, ng (1.13x) | ng_greedy, ng (1.18x) | ng, ng_greedy (1.44x) | ng_untiled, ng, ng_greedy (1.11x) | ng_greedy, ng (1.19x) | ng, ng_greedy (1.27x) |
| HRR_G_F_SAMECENTER | ng, ng_greedy (1.10x) | ng, ng_greedy (1.16x) | ng, ng_greedy (1.42x) | ng_untiled, ng_greedy, ng (1.10x) | ng_greedy, ng (1.22x) | ng, ng_greedy (1.38x) |
| HRR_H_D_SAMECENTER | ng, ng_greedy (1.14x) | ng, ng_greedy (1.22x) | ng_greedy, ng (1.65x) | ng, ng_greedy (1.13x) | ng, ng_greedy (1.22x) | ng, ng_greedy (1.28x) |
| HRR_I_P_SAMECENTER | ng, ng_greedy (1.17x) | ng, ng_greedy (1.28x) | ng_greedy, ng (1.55x) | ng_greedy, ng (1.34x) | ng_greedy, ng (1.46x) | ng, ng_greedy (1.40x) |
| HRR_P_I_SAMECENTER | ng_greedy, ng (1.22x) | ng, ng_greedy (1.32x) | ng, ng_greedy (1.53x) | ng_greedy, ng (1.40x) | ng_greedy, ng (1.49x) | ng, ng_greedy (1.36x) |
| HRR_D_I_SAMECENTER | ng_greedy, ng (1.23x) | ng_greedy, ng (1.31x) | ng_greedy, ng (1.65x) | ng_untiled (1.49x) | ng_untiled (1.64x) | ng, ng_untiled (1.81x) |
| HRR_F_H_SAMECENTER | ng_untiled, ng, ng_greedy (1.14x) | ng_greedy, ng_untiled, ng (1.23x) | ng_greedy, ng (1.70x) | ng_untiled (1.43x) | ng_untiled (1.57x) | ng, ng_untiled (1.74x) |
| HRR_G_G_SAMECENTER | ng, ng_greedy, ng_untiled (1.15x) | ng, ng_greedy, ng_untiled (1.24x) | ng, ng_greedy (1.76x) | ng_untiled (1.43x) | ng_untiled (1.62x) | ng_untiled (1.90x) |
| HRR_H_F_SAMECENTER | ng, ng_greedy, ng_untiled (1.16x) | ng, ng_greedy (1.27x) | ng_greedy, ng (1.67x) | ng_untiled (1.43x) | ng_untiled (1.56x) | ng_greedy (1.74x) |
| HRR_I_D_SAMECENTER | ng, ng_greedy, ng_untiled (1.24x) | ng_greedy, ng (1.36x) | ng_greedy, ng (1.90x) | ng_untiled (1.45x) | ng_untiled (1.58x) | ng_untiled (1.77x) |
| HRR_J_P_SAMECENTER | ng, ng_greedy, ng_untiled (1.30x) | ng_greedy, ng (1.43x) | ng, ng_greedy (1.94x) | ng, ng_greedy, ng_untiled (1.59x) | ng_greedy, ng, ng_untiled (1.73x) | ng, ng_greedy (1.79x) |
| HRR_P_J_SAMECENTER | ng_greedy, ng (1.40x) | ng_greedy, ng (1.56x) | ng_greedy, ng (2.00x) | ng_untiled (1.60x) | ng, ng_untiled (1.71x) | ng (1.82x) |
| VRR_S_S | ng_untiled, ng (1.07x) | ng, ng_untiled, ng1, ng_greedy (1.04x) | ng (1.24x) | ng, ng_greedy, ng_untiled (1.03x) | ng_untiled, ng_greedy, ng, ng1 (1.06x) | ng_untiled, ng_greedy, ng, ng_alg, ng1, orig (1.02x) |
| VRR_P_S | ng, orig (1.03x) | ng_untiled, ng, ng1, ng_alg (1.08x) | ng_greedy, orig (1.02x) | ng_alg, ng_untiled, ng1, ng (1.18x) | ng1 (1.13x) | ng_untiled, ng (1.26x) |
| VRR_S_P | ng, ng_alg, ng_untiled, ng1 (1.07x) | ng_untiled, ng, ng1, ng_alg (1.10x) | ng_greedy (1.09x) | ng_untiled, ng1, ng_alg, ng (1.10x) | ng, ng_alg, ng1, ng_untiled (1.12x) | ng (1.25x) |
| VRR_D_S | ng, orig (1.02x) | ng, orig (1.03x) | ng, ng_untiled, ng_alg (1.10x) | ng, ng_untiled, ng_alg (1.08x) | ng_alg (1.14x) | ng, ng_untiled (1.19x) |
| VRR_P_P | ng (1.28x) | ng_untiled, ng (1.27x) | ng_greedy (1.27x) | ng1, ng_untiled, ng_alg (1.36x) | ng1 (1.15x) | ng_greedy (1.16x) |
| VRR_S_D | ng_untiled, ng, ng1, ng_alg (1.03x) | ng_untiled, ng_alg, ng1, ng, orig (1.02x) | ng, ng_untiled, ng_alg, ng1 (1.09x) | ng_untiled, ng_alg, ng (1.11x) | ng_untiled, ng, ng_alg (1.06x) | ng (1.19x) |
| VRR_D_P | ng, ng_untiled, ng_alg (2.40x) | ng_untiled, ng_alg, ng (2.09x) | ng_untiled, ng1, ng_alg (1.46x) | ng_untiled, ng_alg (2.16x) | ng, ng_alg, ng_untiled (1.96x) | ng_greedy (1.65x) |
| VRR_F_S | ng, ng_untiled, ng_alg, ng_greedy (1.18x) | ng_untiled, ng, ng_alg, ng_greedy (1.14x) | ng, ng_greedy (1.27x) | ng (1.19x) | ng, ng_alg (1.14x) | ng, ng_greedy (1.19x) |
| VRR_P_D | ng_alg, ng, ng_untiled, ng1 (1.90x) | ng1, ng_untiled, ng_alg, ng (1.78x) | ng_greedy, ng1 (1.34x) | ng (1.55x) | ng1, ng_untiled, ng, ng_alg (1.45x) | ng (1.36x) |
| VRR_S_F | ng_untiled, ng_alg, ng_greedy, ng (1.22x) | ng_untiled, ng, ng_alg, ng_greedy (1.15x) | ng, ng_greedy (1.25x) | ng, ng_untiled, ng_alg (1.18x) | ng_untiled, ng_alg, ng (1.13x) | ng (1.13x) |
| VRR_D_D | ng_untiled, ng_greedy, ng (3.31x) | ng_greedy, ng, ng_untiled (2.66x) | ng, ng_greedy (2.23x) | ng_untiled (3.31x) | ng_untiled (2.62x) | ng, ng_greedy (2.45x) |
| VRR_F_P | ng_untiled, ng, ng_greedy (3.72x) | ng_greedy, ng, ng_untiled (3.41x) | ng_untiled, ng, ng_greedy (2.87x) | ng_untiled, ng, ng_greedy (3.32x) | ng_greedy, ng_untiled, ng (3.05x) | ng_greedy, ng, ng_untiled (3.15x) |
| VRR_G_S | ng_greedy, ng, ng_untiled, ng_alg (1.34x) | ng_alg, ng, ng_greedy, ng_untiled (1.46x) | ng_greedy (1.65x) | ng_alg, ng_untiled, ng_greedy, ng (1.30x) | ng, ng_greedy, ng_alg, ng_untiled (1.34x) | ng, ng_greedy (1.36x) |
| VRR_P_F | ng_alg, ng_untiled (2.43x) | ng_alg (2.23x) | ng_greedy, ng_alg, ng, ng_untiled (1.98x) | ng_greedy, ng_alg, ng_untiled, ng (2.12x) | ng_alg (2.15x) | ng_alg, ng, ng_greedy (1.88x) |
| VRR_S_G | ng_greedy, ng, ng_untiled, ng_alg (1.36x) | ng, ng_greedy (1.49x) | ng_greedy, ng (1.68x) | ng_alg, ng_untiled, ng_greedy, ng (1.35x) | ng_greedy, ng_untiled, ng (1.45x) | ng_greedy, ng, ng_untiled (1.50x) |
| VRR_D_F | ng_untiled, ng (2.04x) | ng_untiled (1.82x) | ng, ng_greedy (2.43x) | ng_alg, ng_untiled, ng, ng_greedy (2.14x) | ng_untiled, ng_alg (1.96x) | ng, ng_greedy (2.64x) |
| VRR_F_D | ng_untiled, ng (3.28x) | ng_untiled (2.91x) | ng_greedy, ng (3.68x) | ng_untiled (3.84x) | ng_untiled (3.41x) | ng, ng_greedy (3.89x) |
| VRR_G_P | ng_untiled, ng, ng_greedy (3.89x) | ng_untiled, ng, ng_greedy (3.62x) | ng_greedy, ng (3.58x) | ng, ng_greedy, ng_untiled (3.97x) | ng, ng_greedy, ng_untiled (3.75x) | ng, ng_greedy, ng_untiled (3.34x) |
| VRR_H_S | ng_alg, ng_greedy, ng_untiled, ng (1.52x) | ng_untiled, ng, ng_alg, ng_greedy (1.71x) | ng_alg (1.71x) | ng_greedy, ng_untiled, ng, ng_alg (1.39x) | ng_alg, ng_untiled, ng, ng_greedy (1.58x) | ng_untiled, ng_alg (1.65x) |
| VRR_P_G | ng_alg, ng_greedy, ng, ng_untiled (2.11x) | ng_untiled (2.10x) | ng, ng_greedy (2.82x) | ng_greedy, ng (2.17x) | ng_greedy, ng (2.13x) | ng, ng_greedy (2.34x) |
| VRR_S_H | ng, ng_alg, ng_untiled, ng_greedy (1.49x) | ng_untiled, ng_alg, ng (1.69x) | ng_untiled (1.70x) | ng_greedy, ng_untiled, ng_alg, ng (1.52x) | ng_untiled, ng_alg, ng (1.65x) | ng_untiled (1.93x) |
| VRR_D_G | ng, ng_greedy (1.90x) | ng, ng_greedy, ng_untiled (1.60x) | ng (1.94x) | ng_greedy, ng, ng_untiled (1.68x) | ng_greedy, ng (1.62x) | ng, ng_greedy (1.96x) |
| VRR_F_F | ng_untiled (2.90x) | ng_untiled (2.51x) | ng (2.99x) | ng_untiled (2.97x) | ng_untiled, ng_greedy, ng (2.49x) | ng, ng_greedy (3.03x) |
| VRR_G_D | ng_greedy, ng_untiled, ng (3.63x) | ng_untiled, ng_greedy, ng (3.38x) | ng_greedy (3.68x) | ng, ng_greedy, ng_untiled (3.56x) | ng_greedy, ng (3.39x) | ng_greedy, ng (3.53x) |
| VRR_H_P | ng_untiled (3.92x) | ng_untiled (3.39x) | ng (3.84x) | ng_untiled, ng, ng_greedy (3.83x) | ng_greedy, ng_untiled, ng (3.86x) | ng, ng_greedy (4.29x) |
| VRR_I_S | ng_untiled, ng_greedy, ng, ng_alg (1.70x) | ng_untiled, ng_alg, ng_greedy, ng (1.76x) | ng_untiled (1.77x) | ng_untiled, ng_alg, ng_greedy, ng (1.69x) | ng_alg, ng_untiled, ng, ng_greedy (1.81x) | ng (1.91x) |
| VRR_P_H | ng_untiled, ng_greedy, ng (2.13x) | ng_untiled, ng, ng_greedy (2.04x) | ng, ng_greedy (2.42x) | ng_greedy, ng (2.08x) | ng_greedy, ng (2.05x) | ng, ng_greedy (2.59x) |
| VRR_S_I | ng_greedy, ng_untiled, ng (1.77x) | ng_alg, ng_greedy, ng_untiled, ng (1.84x) | ng_untiled, ng_greedy, ng, ng_alg (1.81x) | ng_alg, ng_greedy, ng, ng_untiled (1.61x) | ng_untiled, ng_greedy, ng, ng_alg (1.74x) | ng, ng_greedy (1.85x) |
| VRR_D_H | ng_untiled (2.15x) | ng_untiled (2.15x) | ng_greedy, ng (2.27x) | ng_untiled, ng_greedy, ng (2.31x) | ng_untiled, ng (2.18x) | ng, ng_greedy (2.35x) |
| VRR_F_G | ng_untiled (3.20x) | ng_untiled (2.89x) | ng, ng_greedy (3.39x) | ng_untiled, ng_greedy, ng (3.36x) | ng_untiled (3.18x) | ng (3.52x) |
| VRR_G_F | ng_greedy, ng (4.52x) | ng, ng_greedy (3.69x) | ng, ng_greedy (4.50x) | ng_untiled (4.68x) | ng_untiled (4.44x) | ng, ng_greedy (5.03x) |
| VRR_H_D | ng, ng_greedy (5.43x) | ng_greedy, ng, ng_untiled (4.57x) | ng, ng_greedy (4.71x) | ng_greedy, ng, ng_untiled (4.88x) | ng_untiled, ng_greedy (4.49x) | ng, ng_greedy (4.73x) |
| VRR_I_P | ng_greedy, ng (5.02x) | ng_greedy, ng_untiled (4.57x) | ng_greedy (4.12x) | ng_untiled (5.23x) | ng_untiled, ng_greedy, ng (5.19x) | ng_greedy, ng (4.20x) |
| VRR_J_S | ng_untiled, ng_greedy, ng (1.88x) | ng_untiled, ng, ng_greedy (1.89x) | ng, ng_greedy (1.70x) | ng_untiled, ng_greedy, ng (1.86x) | ng, ng_untiled, ng_greedy (1.94x) | ng_untiled, ng (1.85x) |
| VRR_P_I | ng_untiled, ng, ng_greedy (2.30x) | ng_untiled, ng_greedy (2.20x) | ng_greedy (2.41x) | ng, ng_greedy, ng_untiled (2.30x) | ng, ng_greedy, ng_untiled (2.20x) | ng, ng_greedy (2.11x) |
| VRR_S_J | ng_untiled, ng_greedy, ng (1.89x) | ng_untiled, ng, ng_greedy (1.92x) | ng_untiled, ng_greedy (1.94x) | ng_untiled, ng_greedy, ng (1.90x) | ng, ng_greedy, ng_untiled (1.97x) | ng_greedy, ng (1.94x) |
| VRR_D_I | ng, ng_greedy (2.70x) | ng_untiled, ng, ng_greedy (2.37x) | ng_greedy (2.54x) | ng_untiled, ng_greedy, ng (2.59x) | ng_untiled (2.59x) | ng_greedy, ng (2.74x) |
| VRR_F_H | ng, ng_greedy (3.75x) | ng_greedy, ng (3.12x) | ng (2.87x) | ng_untiled (3.04x) | ng_untiled (2.94x) | ng, ng_greedy (3.25x) |
| VRR_G_G | ng, ng_greedy (4.58x) | ng_greedy, ng_untiled, ng (4.24x) | ng, ng_greedy (4.28x) | ng, ng_greedy, ng_untiled (4.47x) | ng_untiled, ng, ng_greedy (4.25x) | ng, ng_greedy (4.99x) |
| VRR_H_F | ng_untiled (5.70x) | ng, ng_greedy, ng_untiled (5.09x) | ng_greedy, ng (5.40x) | ng_untiled, ng, ng_greedy (5.62x) | ng_untiled, ng, ng_greedy (5.10x) | ng (5.98x) |
| VRR_I_D | ng, ng_greedy, ng_untiled (6.39x) | ng_greedy, ng (5.90x) | ng_greedy (6.33x) | ng, ng_greedy, ng_untiled (6.05x) | ng, ng_greedy (5.85x) | ng (6.72x) |
| VRR_J_P | ng, ng_untiled, ng_greedy (5.46x) | ng_untiled, ng_greedy, ng (5.55x) | ng_greedy (5.69x) | ng_untiled, ng, ng_greedy (5.37x) | ng, ng_greedy, ng_untiled (5.20x) | ng_greedy, ng (4.80x) |
| VRR_K_S | ng_untiled, ng_greedy, ng (2.12x) | ng_untiled, ng_greedy, ng (1.96x) | ng_greedy, ng (2.10x) | ng_untiled, ng (2.20x) | ng_untiled, ng, ng_greedy (2.08x) | ng, ng_greedy (2.08x) |
| VRR_P_J | ng, ng_greedy, ng_untiled (2.68x) | ng_untiled (2.50x) | ng, ng_greedy (2.51x) | ng_greedy, ng (2.83x) | ng_greedy, ng, ng_untiled (2.74x) | ng_greedy, ng (2.68x) |
| VRR_S_K | ng_greedy, ng, ng_untiled (2.13x) | ng_untiled, ng_greedy (1.93x) | ng, ng_greedy (2.07x) | ng_untiled, ng (2.19x) | ng_untiled, ng, ng_greedy (2.08x) | ng, ng_greedy (2.05x) |
| VRR_S_S_SAMECENTER | ng_untiled, ng_greedy, ng (1.07x) | ng_alg, ng_greedy, ng_untiled, ng1, ng, orig (1.03x) | ng, ng_greedy (1.29x) | ng_untiled, ng, ng_greedy (1.13x) | ng_untiled (1.08x) | ng_untiled, ng_alg, ng_greedy, ng1, ng, orig (1.03x) |
| VRR_P_S_SAMECENTER | ng1, ng_alg, ng_greedy, orig, ng_untiled, ng (1.01x) | ng, ng_untiled, ng_greedy, ng_alg, ng1 (1.12x) | ng (1.13x) | orig, ng, ng1 (1.00x) | ng_untiled, ng_alg, ng1, orig, ng_greedy, ng (1.01x) | ng_untiled, ng, ng_greedy (1.28x) |
| VRR_S_P_SAMECENTER | ng1, ng_alg, ng, ng_untiled, orig (1.03x) | ng_untiled, ng_greedy, ng_alg, ng1, ng (1.04x) | ng1, orig, ng_greedy, ng, ng_untiled (1.00x) | ng_greedy, ng_alg, ng_untiled, ng (1.03x) | orig, ng_alg, ng_untiled, ng_greedy, ng1, ng (1.00x) | ng_untiled, ng_greedy, ng (1.13x) |
| VRR_D_S_SAMECENTER | orig, ng, ng_untiled, ng_alg (1.00x) | ng, ng_untiled, ng_alg (1.04x) | ng_greedy, ng_alg, ng1, ng_untiled, orig, ng (1.02x) | ng, ng_alg, ng_untiled, orig (1.03x) | ng_alg, ng_untiled, ng (1.06x) | ng, ng_greedy, ng_untiled (1.12x) |
| VRR_P_P_SAMECENTER | ng1, orig, ng_alg, ng, ng_untiled (1.00x) | ng_untiled, ng1, orig, ng, ng_alg (1.00x) | ng_untiled, ng_alg, ng, ng1 (1.09x) | ng_alg, ng_untiled (1.19x) | orig, ng_alg, ng1, ng_untiled, ng (1.00x) | ng (1.19x) |
| VRR_S_D_SAMECENTER | ng, ng_untiled, orig (1.02x) | ng, ng_untiled, ng_alg, orig (1.03x) | ng_greedy, orig, ng1, ng_alg, ng_untiled (1.02x) | ng_alg, ng, ng_untiled (1.06x) | ng_alg, ng, ng_untiled (1.07x) | ng_untiled, ng_greedy, ng (1.11x) |
| VRR_D_P_SAMECENTER | ng_untiled, ng_alg (1.05x) | ng1, ng_untiled, orig, ng_alg (1.01x) | ng (1.11x) | ng_alg, ng_untiled, orig (1.02x) | orig (1.00x) | ng_untiled, ng1 (1.03x) |
| VRR_F_S_SAMECENTER | ng_untiled, ng_alg (1.08x) | ng_untiled, ng_alg, ng, ng1 (1.10x) | ng_greedy, ng_untiled (1.06x) | ng_untiled, ng_alg, ng, ng1 (1.08x) | ng, ng_alg, ng_untiled, ng_greedy, ng1, orig (1.03x) | ng, ng_greedy, ng_untiled (1.09x) |
| VRR_P_D_SAMECENTER | ng1 (1.04x) | ng_alg, ng_untiled (1.08x) | ng (1.12x) | ng_alg, ng_untiled, ng1, orig (1.02x) | orig, ng, ng_alg, ng1, ng_untiled (1.00x) | ng, ng_untiled (1.08x) |
| VRR_S_F_SAMECENTER | ng_untiled (1.06x) | ng, ng_untiled, ng_alg (1.14x) | ng_greedy, ng, ng_untiled, ng_alg, ng1, orig (1.03x) | ng_alg, ng1 (1.10x) | ng_untiled, ng_alg, ng, ng_greedy, ng1, orig (1.03x) | ng, ng_greedy (1.16x) |
| VRR_D_D_SAMECENTER | orig (1.00x) | ng_untiled, ng, ng1, ng_alg (1.05x) | ng_greedy (1.29x) | ng1, ng, ng_alg, ng_untiled (1.09x) | ng1, orig, ng_untiled, ng, ng_alg (1.01x) | ng_untiled, orig, ng_alg (1.01x) |
| VRR_F_P_SAMECENTER | ng (1.14x) | ng, ng1, ng_alg, ng_untiled (1.03x) | ng_greedy (1.16x) | ng_alg, ng_untiled (1.16x) | ng_alg, ng_untiled (1.03x) | ng1, orig (1.02x) |
| VRR_G_S_SAMECENTER | ng (1.10x) | ng, orig, ng_untiled (1.01x) | ng_greedy (1.06x) | ng (1.04x) | ng, ng_untiled, orig, ng_alg (1.01x) | ng1 (1.26x) |
| VRR_P_F_SAMECENTER | ng1, ng, ng_untiled (1.03x) | orig, ng (1.00x) | ng, ng_greedy, ng1 (1.07x) | ng_alg, ng_untiled, ng, ng1 (1.09x) | ng_alg, ng_untiled (1.04x) | ng_untiled, orig (1.03x) |
| VRR_S_G_SAMECENTER | ng (1.09x) | ng, ng_untiled (1.04x) | ng_greedy (1.10x) | ng, orig (1.03x) | ng_alg, ng, ng_untiled, orig (1.02x) | ng1 (1.22x) |
| VRR_D_F_SAMECENTER | ng_greedy, ng_untiled, ng (1.04x) | ng, orig, ng_untiled, ng_greedy, ng_alg (1.01x) | ng, ng_greedy (2.24x) | ng_untiled, ng_greedy, ng (1.17x) | ng1, ng_alg (1.03x) | ng_greedy, ng (1.32x) |
| VRR_F_D_SAMECENTER | ng_greedy, ng, ng_untiled, ng1, ng_alg, orig (1.02x) | ng, ng_untiled, ng_alg, orig, ng_greedy, ng1 (1.01x) | ng_greedy, ng (2.10x) | ng_untiled, ng, ng1, ng_greedy (1.13x) | ng1, ng_alg, orig (1.02x) | ng, ng_greedy (1.12x) |
| VRR_G_P_SAMECENTER | ng_alg, ng, ng_greedy, ng1 (1.08x) | orig, ng_alg (1.00x) | ng, ng_greedy (1.79x) | ng1, ng_alg (1.08x) | orig, ng1, ng_alg (1.00x) | ng, ng_greedy (1.15x) |
| VRR_H_S_SAMECENTER | ng1 (1.12x) | ng1, ng, ng_untiled (1.06x) | ng_greedy (1.05x) | ng_alg, ng_untiled (1.04x) | orig (1.00x) | orig (1.00x) |
| VRR_P_G_SAMECENTER | ng, ng1, ng_greedy, ng_alg (1.08x) | orig, ng_alg (1.00x) | ng, ng_greedy (1.87x) | ng1 (1.14x) | ng_alg, ng1, orig (1.03x) | ng (1.31x) |
| VRR_S_H_SAMECENTER | ng1, ng (1.11x) | ng, ng1, ng_untiled, ng_alg (1.05x) | ng_greedy, ng1, ng_untiled, ng_alg, orig (1.02x) | ng_untiled, ng_alg, orig (1.01x) | orig (1.00x) | ng_greedy (1.05x) |
| VRR_D_G_SAMECENTER | ng1, ng_untiled (1.10x) | ng_untiled, ng_greedy, ng1, ng, ng_alg (1.04x) | ng, ng_greedy (2.51x) | ng_greedy, ng (1.26x) | ng_untiled, ng, ng_greedy (1.25x) | ng, ng_greedy (1.45x) |
| VRR_F_F_SAMECENTER | orig, ng1 (1.00x) | ng1, orig, ng_alg (1.01x) | ng_greedy, ng (2.63x) | ng_greedy, ng, ng_untiled (1.26x) | ng_greedy, ng, ng_untiled (1.32x) | ng, ng_greedy (1.54x) |
| VRR_G_D_SAMECENTER | ng1, ng_untiled, ng, ng_greedy (1.04x) | ng, ng_greedy, ng_untiled, ng1, orig (1.02x) | ng, ng_greedy (2.18x) | ng_untiled, ng, ng_greedy (1.26x) | ng, ng_greedy, ng_untiled (1.21x) | ng (1.38x) |
| VRR_H_P_SAMECENTER | ng, ng_untiled, ng_greedy (1.10x) | ng, ng_greedy, ng_untiled (1.13x) | ng_greedy, ng (2.59x) | ng_untiled (1.39x) | ng_greedy, ng, ng_untiled (1.33x) | ng_greedy, ng (1.76x) |
| VRR_I_S_SAMECENTER | ng_alg (1.14x) | ng_greedy, ng_untiled, ng_alg, ng (1.18x) | ng_untiled (1.27x) | ng1 (1.16x) | ng_alg, ng1, orig (1.02x) | ng, ng_greedy, ng_untiled (1.21x) |
| VRR_P_H_SAMECENTER | ng_untiled, ng, ng_greedy (1.06x) | ng_greedy, ng_untiled, ng (1.07x) | ng_greedy, ng (2.55x) | ng, ng_untiled, ng_greedy (1.45x) | ng, ng_untiled, ng_greedy (1.41x) | ng_greedy, ng (1.86x) |
| VRR_S_I_SAMECENTER | ng_alg (1.24x) | ng, ng_greedy, ng_untiled, ng_alg, ng1 (1.15x) | ng_untiled (1.31x) | ng_alg, ng1 (1.17x) | ng_untiled, ng_alg, ng, orig (1.02x) | ng (1.20x) |
| VRR_D_H_SAMECENTER | ng_greedy, ng, ng_untiled (1.10x) | ng, ng_greedy, ng_untiled (1.09x) | ng (2.65x) | ng_greedy, ng, ng_untiled (1.18x) | ng, ng_greedy, ng_untiled (1.10x) | ng_greedy, ng (1.59x) |
| VRR_F_G_SAMECENTER | ng, ng_untiled, ng_greedy (1.11x) | ng, ng_greedy, ng_untiled (1.10x) | ng (3.13x) | ng, ng_untiled, ng_greedy (1.13x) | ng, ng_greedy, ng_untiled (1.08x) | ng_greedy, ng (1.97x) |
| VRR_G_F_SAMECENTER | ng, ng_greedy, ng_untiled (1.12x) | ng_untiled, ng, ng_greedy (1.12x) | ng (3.01x) | ng_greedy, ng (1.09x) | ng_greedy, ng, ng_untiled (1.06x) | ng_greedy (2.06x) |
| VRR_H_D_SAMECENTER | ng_untiled, ng_greedy, ng (1.16x) | ng_untiled, ng, ng_greedy (1.11x) | ng (2.27x) | ng_untiled, ng_greedy, ng (1.05x) | ng_greedy, ng, ng1, ng_untiled, ng_alg (1.04x) | ng (1.61x) |
| VRR_I_P_SAMECENTER | ng_untiled (1.38x) | ng_untiled (1.25x) | ng (1.78x) | ng, ng_greedy, ng_untiled (1.08x) | ng_greedy, ng, ng_untiled (1.06x) | ng_greedy, ng (1.26x) |
| VRR_J_S_SAMECENTER | ng_untiled, ng (1.19x) | ng_greedy, ng_untiled, ng (1.20x) | ng_greedy, ng (1.44x) | ng_greedy, ng (1.08x) | ng_greedy, ng, ng_untiled (1.15x) | ng, ng_greedy (1.29x) |
| VRR_P_I_SAMECENTER | ng, ng_greedy (1.30x) | ng, ng_greedy, ng_untiled (1.21x) | ng, ng_greedy (2.16x) | ng, ng_alg, ng_untiled (1.19x) | ng, ng_untiled (1.10x) | ng_greedy (1.31x) |
| VRR_S_J_SAMECENTER | ng, ng_greedy (1.36x) | ng, ng_greedy (1.22x) | ng, ng_greedy (1.24x) | ng_greedy, ng (1.30x) | ng_untiled, ng_greedy, ng (1.29x) | ng, ng_untiled, ng_greedy (1.33x) |
| VRR_D_I_SAMECENTER | ng_untiled (1.16x) | ng_untiled, ng_greedy, ng (1.16x) | ng_greedy, ng (2.65x) | ng_untiled (1.07x) | ng_untiled, ng, ng_greedy (1.11x) | ng (1.82x) |
| VRR_F_H_SAMECENTER | ng_alg, orig (1.02x) | orig, ng_alg, ng1 (1.00x) | ng, ng_greedy (2.72x) | orig, ng1, ng_alg (1.00x) | ng_alg, ng1, ng_greedy, ng, orig (1.02x) | ng (1.95x) |
| VRR_G_G_SAMECENTER | ng_alg, ng_untiled, ng, ng_greedy, orig, ng1 (1.01x) | ng, ng_greedy (1.10x) | ng (2.99x) | ng_untiled, ng, ng_greedy, orig, ng1 (1.01x) | ng_untiled, ng (1.10x) | ng (1.79x) |
| VRR_H_F_SAMECENTER | ng_untiled (1.05x) | ng, ng_greedy, ng_untiled (1.10x) | ng_greedy, ng (2.82x) | ng_untiled, ng1, ng_alg, orig (1.02x) | ng_untiled, ng, ng_greedy (1.11x) | ng_greedy (1.92x) |
| VRR_I_D_SAMECENTER | ng_untiled (1.18x) | ng_untiled (1.21x) | ng_greedy, ng (2.64x) | ng_greedy, orig, ng, ng_untiled, ng1 (1.00x) | ng_untiled, ng_greedy, ng (1.07x) | ng, ng_greedy (2.00x) |
| VRR_J_P_SAMECENTER | ng, ng_greedy, ng_untiled (1.26x) | ng_untiled, ng_greedy, ng (1.28x) | ng (1.85x) | ng_greedy, ng, ng_untiled, ng_alg (1.14x) | ng_greedy, ng, ng_untiled (1.29x) | ng, ng_greedy (1.63x) |
| VRR_K_S_SAMECENTER | ng_greedy, ng, ng_untiled (2.12x) | ng, ng_greedy, ng_untiled (1.83x) | ng_greedy (1.82x) | ng, ng_greedy, ng_untiled (2.42x) | ng_untiled, ng_greedy, ng (2.26x) | ng_untiled (2.06x) |
| VRR_P_J_SAMECENTER | ng, ng_greedy, ng_untiled (1.41x) | ng_untiled, ng, ng_greedy (1.35x) | ng, ng_greedy (1.99x) | orig, ng_untiled, ng1 (1.00x) | ng_untiled (1.14x) | ng, ng_greedy (1.56x) |
| VRR_S_K_SAMECENTER | ng_greedy, ng, ng_untiled (2.14x) | ng, ng_greedy, ng_untiled (1.92x) | ng_greedy, ng (1.74x) | ng_greedy, ng, ng_untiled (2.22x) | ng, ng_greedy, ng_untiled (2.14x) | ng, ng_greedy, ng_untiled (2.02x) |

### Per kernel: double, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 184.5 ± 2.6 | 165.0 ± 2.5 | 156.0 ± 9.3 | 153.9 ± 7.6 | 123.2 ± 1.6 | 123.7 ± 1.4 | 1.12 ± 0.02 | 1.18 ± 0.07 | 1.20 ± 0.06 | 1.50 ± 0.03 | 1.49 ± 0.03 |
| HRR_D_P | 336.5 ± 3.7 | 334.7 ± 4.9 | 313.5 ± 1.5 | 311.0 ± 2.1 | 242.4 ± 4.2 | 240.4 ± 1.2 | 1.01 ± 0.02 | 1.07 ± 0.01 | 1.08 ± 0.01 | 1.39 ± 0.03 | 1.40 ± 0.02 |
| HRR_P_D | 321.2 ± 7.5 | 304.8 ± 9.4 | 276.1 ± 1.1 | 279.5 ± 2.9 | 247.1 ± 2.8 | 244.7 ± 4.2 | 1.05 ± 0.04 | 1.16 ± 0.03 | 1.15 ± 0.03 | 1.30 ± 0.03 | 1.31 ± 0.04 |
| HRR_D_D | 1271.1 ± 92.8 | 831.2 ± 8.7 | 767.4 ± 18.9 | 844.7 ± 82.5 | 588.7 ± 18.0 | 598.5 ± 4.3 | 1.53 ± 0.11 | 1.66 ± 0.13 | 1.50 ± 0.18 | 2.16 ± 0.17 | 2.12 ± 0.16 |
| HRR_F_P | 1055.3 ± 170.6 | 693.4 ± 4.3 | 645.7 ± 7.9 | 638.9 ± 7.7 | 507.0 ± 49.0 | 523.0 ± 56.9 | 1.52 ± 0.25 | 1.63 ± 0.26 | 1.65 ± 0.27 | 2.08 ± 0.39 | 2.02 ± 0.39 |
| HRR_P_F | 1085.2 ± 81.0 | 662.2 ± 11.5 | 616.5 ± 14.6 | 615.6 ± 23.3 | 469.9 ± 6.6 | 471.3 ± 5.4 | 1.64 ± 0.13 | 1.76 ± 0.14 | 1.76 ± 0.15 | 2.31 ± 0.18 | 2.30 ± 0.17 |
| HRR_D_F | 2798.4 ± 405.3 | 2308.7 ± 96.9 | 2063.1 ± 163.6 | 2241.4 ± 218.8 | 1597.4 ± 8.1 | 1583.9 ± 13.3 | 1.21 ± 0.18 | 1.36 ± 0.22 | 1.25 ± 0.22 | 1.75 ± 0.25 | 1.77 ± 0.26 |
| HRR_F_D | 2806.9 ± 169.5 | 2137.0 ± 100.0 | 1969.2 ± 64.3 | 2101.9 ± 159.8 | 1540.8 ± 78.5 | 1528.0 ± 83.9 | 1.31 ± 0.10 | 1.43 ± 0.10 | 1.34 ± 0.13 | 1.82 ± 0.14 | 1.84 ± 0.15 |
| HRR_G_P | 1963.4 ± 99.8 | 1362.8 ± 31.4 | 1206.2 ± 26.7 | 1405.4 ± 38.9 | 970.1 ± 48.5 | 978.5 ± 40.7 | 1.44 ± 0.08 | 1.63 ± 0.09 | 1.40 ± 0.08 | 2.02 ± 0.14 | 2.01 ± 0.13 |
| HRR_P_G | 1840.9 ± 75.0 | 1401.3 ± 11.8 | 1239.2 ± 28.4 | 1346.0 ± 99.8 | 968.8 ± 31.1 | 969.1 ± 18.0 | 1.31 ± 0.05 | 1.49 ± 0.07 | 1.37 ± 0.12 | 1.90 ± 0.10 | 1.90 ± 0.09 |
| HRR_D_G | 5004.6 ± 619.2 | 4482.8 ± 63.6 | 4165.2 ± 197.5 | 3953.7 ± 340.8 | 2950.3 ± 130.4 | 2980.8 ± 147.6 | 1.12 ± 0.14 | 1.20 ± 0.16 | 1.27 ± 0.19 | 1.70 ± 0.22 | 1.68 ± 0.22 |
| HRR_F_F | 6370.5 ± 121.4 | 5629.7 ± 198.1 | 6121.5 ± 55.7 | 5574.1 ± 100.3 | 4104.6 ± 110.7 | 4179.0 ± 59.5 | 1.13 ± 0.05 | 1.04 ± 0.02 | 1.14 ± 0.03 | 1.55 ± 0.05 | 1.52 ± 0.04 |
| HRR_G_D | 5460.1 ± 5.3 | 4813.5 ± 1.5 | 4286.5 ± 14.3 | 3983.9 ± 62.0 | 2755.9 ± 90.6 | 2726.2 ± 104.7 | 1.13 ± 0.00 | 1.27 ± 0.00 | 1.37 ± 0.02 | 1.98 ± 0.07 | 2.00 ± 0.08 |
| HRR_H_P | 3336.6 ± 178.4 | 2819.8 ± 80.9 | 2341.2 ± 19.5 | 2290.8 ± 84.8 | 1874.4 ± 7.3 | 1871.5 ± 7.3 | 1.18 ± 0.07 | 1.43 ± 0.08 | 1.46 ± 0.09 | 1.78 ± 0.10 | 1.78 ± 0.10 |
| HRR_P_H | 3717.3 ± 5.2 | 2957.4 ± 188.1 | 2397.5 ± 20.5 | 2370.6 ± 44.5 | 1843.1 ± 90.2 | 1853.7 ± 109.4 | 1.26 ± 0.08 | 1.55 ± 0.01 | 1.57 ± 0.03 | 2.02 ± 0.10 | 2.01 ± 0.12 |
| HRR_D_H | 8219.4 ± 1080.7 | 7986.1 ± 11.9 | 6757.0 ± 52.5 | 5897.9 ± 408.0 | 4723.2 ± 53.9 | 4717.7 ± 54.8 | 1.03 ± 0.14 | 1.22 ± 0.16 | 1.39 ± 0.21 | 1.74 ± 0.23 | 1.74 ± 0.23 |
| HRR_F_G | 10580.8 ± 202.7 | 9233.8 ± 256.7 | 8741.0 ± 117.3 | 7634.6 ± 128.5 | 5918.6 ± 99.1 | 5822.0 ± 45.3 | 1.15 ± 0.04 | 1.21 ± 0.03 | 1.39 ± 0.04 | 1.79 ± 0.05 | 1.82 ± 0.04 |
| HRR_G_F | 10404.3 ± 580.5 | 9738.3 ± 138.4 | 10394.9 ± 297.4 | 9423.8 ± 236.8 | 7246.7 ± 50.0 | 7274.4 ± 0.6 | 1.07 ± 0.06 | 1.00 ± 0.06 | 1.10 ± 0.07 | 1.44 ± 0.08 | 1.43 ± 0.08 |
| HRR_H_D | 9313.3 ± 108.8 | 8224.1 ± 352.4 | 7282.4 ± 510.3 | 6482.3 ± 446.4 | 5084.7 ± 157.1 | 5093.7 ± 172.3 | 1.13 ± 0.05 | 1.28 ± 0.09 | 1.44 ± 0.10 | 1.83 ± 0.06 | 1.83 ± 0.07 |
| HRR_I_P | 5349.3 ± 102.5 | 4838.2 ± 158.7 | 3991.6 ± 412.9 | 3579.5 ± 126.0 | 3100.9 ± 206.3 | 3151.4 ± 182.0 | 1.11 ± 0.04 | 1.34 ± 0.14 | 1.49 ± 0.06 | 1.73 ± 0.12 | 1.70 ± 0.10 |
| HRR_P_I | 5960.7 ± 278.5 | 5527.8 ± 108.9 | 4311.1 ± 88.5 | 4016.5 ± 73.4 | 3022.6 ± 123.7 | 2992.6 ± 109.7 | 1.08 ± 0.05 | 1.38 ± 0.07 | 1.48 ± 0.07 | 1.97 ± 0.12 | 1.99 ± 0.12 |
| HRR_D_I | 13000.7 ± 337.5 | 11969.1 ± 533.4 | 10735.2 ± 309.6 | 9601.8 ± 193.2 | 7014.1 ± 74.4 | 6958.4 ± 53.0 | 1.09 ± 0.06 | 1.21 ± 0.05 | 1.35 ± 0.04 | 1.85 ± 0.05 | 1.87 ± 0.05 |
| HRR_F_H | 15690.2 ± 970.7 | 14439.9 ± 722.9 | 16516.6 ± 1208.5 | 13162.2 ± 1235.4 | 10360.5 ± 124.3 | 10283.7 ± 146.2 | 1.09 ± 0.09 | 0.95 ± 0.09 | 1.19 ± 0.13 | 1.51 ± 0.10 | 1.53 ± 0.10 |
| HRR_G_G | 16349.2 ± 911.9 | 14446.6 ± 268.0 | 17617.8 ± 181.5 | 14966.8 ± 625.7 | 11747.2 ± 259.3 | 11962.1 ± 12.3 | 1.13 ± 0.07 | 0.93 ± 0.05 | 1.09 ± 0.08 | 1.39 ± 0.08 | 1.37 ± 0.08 |
| HRR_H_F | 17460.3 ± 1285.6 | 15808.9 ± 630.1 | 16430.1 ± 1455.1 | 14830.9 ± 1597.1 | 10948.7 ± 462.4 | 10995.6 ± 546.9 | 1.10 ± 0.09 | 1.06 ± 0.12 | 1.18 ± 0.15 | 1.59 ± 0.14 | 1.59 ± 0.14 |
| HRR_I_D | 13285.6 ± 475.6 | 12689.1 ± 419.5 | 11202.4 ± 201.8 | 9869.9 ± 273.4 | 7447.2 ± 101.4 | 7214.9 ± 126.6 | 1.05 ± 0.05 | 1.19 ± 0.05 | 1.35 ± 0.06 | 1.78 ± 0.07 | 1.84 ± 0.07 |
| HRR_J_P | 8598.3 ± 564.7 | 7950.5 ± 861.1 | 6059.7 ± 41.1 | 5455.0 ± 59.9 | 4740.1 ± 17.1 | 4727.0 ± 80.0 | 1.08 ± 0.14 | 1.42 ± 0.09 | 1.58 ± 0.10 | 1.81 ± 0.12 | 1.82 ± 0.12 |
| HRR_P_J | 9365.8 ± 233.4 | 8442.0 ± 137.9 | 6781.8 ± 252.4 | 6421.7 ± 152.1 | 4519.6 ± 167.3 | 4627.2 ± 120.7 | 1.11 ± 0.03 | 1.38 ± 0.06 | 1.46 ± 0.05 | 2.07 ± 0.09 | 2.02 ± 0.07 |
| HRR_P_P_SAMECENTER | 106.5 ± 4.6 | 106.8 ± 2.0 | 106.6 ± 13.1 | 105.2 ± 9.9 | 107.5 ± 2.8 | 107.9 ± 1.3 | 1.00 ± 0.05 | 1.00 ± 0.13 | 1.01 ± 0.10 | 0.99 ± 0.05 | 0.99 ± 0.04 |
| HRR_D_P_SAMECENTER | 279.4 ± 18.5 | 255.9 ± 11.1 | 239.7 ± 11.0 | 245.5 ± 2.7 | 172.2 ± 11.2 | 175.0 ± 11.1 | 1.09 ± 0.09 | 1.17 ± 0.09 | 1.14 ± 0.08 | 1.62 ± 0.15 | 1.60 ± 0.15 |
| HRR_P_D_SAMECENTER | 279.5 ± 24.9 | 272.5 ± 29.8 | 250.9 ± 13.7 | 250.6 ± 10.2 | 168.1 ± 1.5 | 171.7 ± 3.8 | 1.03 ± 0.14 | 1.11 ± 0.12 | 1.12 ± 0.11 | 1.66 ± 0.15 | 1.63 ± 0.15 |
| HRR_D_D_SAMECENTER | 485.9 ± 52.6 | 488.4 ± 36.4 | 436.3 ± 6.4 | 425.2 ± 15.8 | 356.6 ± 18.9 | 364.6 ± 29.1 | 1.00 ± 0.13 | 1.11 ± 0.12 | 1.14 ± 0.13 | 1.36 ± 0.16 | 1.33 ± 0.18 |
| HRR_F_P_SAMECENTER | 408.2 ± 16.9 | 410.9 ± 17.1 | 404.9 ± 7.4 | 402.5 ± 4.4 | 282.9 ± 10.9 | 280.7 ± 7.1 | 0.99 ± 0.06 | 1.01 ± 0.05 | 1.01 ± 0.04 | 1.44 ± 0.08 | 1.45 ± 0.07 |
| HRR_P_F_SAMECENTER | 414.4 ± 46.8 | 400.2 ± 18.9 | 394.7 ± 21.4 | 393.5 ± 24.0 | 296.8 ± 4.0 | 288.9 ± 18.9 | 1.04 ± 0.13 | 1.05 ± 0.13 | 1.05 ± 0.14 | 1.40 ± 0.16 | 1.43 ± 0.19 |
| HRR_D_F_SAMECENTER | 1181.7 ± 29.0 | 1165.5 ± 1.3 | 1138.8 ± 26.4 | 1149.7 ± 35.2 | 1115.6 ± 7.2 | 1102.8 ± 8.2 | 1.01 ± 0.02 | 1.04 ± 0.03 | 1.03 ± 0.04 | 1.06 ± 0.03 | 1.07 ± 0.03 |
| HRR_F_D_SAMECENTER | 1191.5 ± 36.3 | 1142.8 ± 16.0 | 1138.7 ± 16.5 | 1139.1 ± 10.8 | 1100.9 ± 17.1 | 1096.8 ± 6.8 | 1.04 ± 0.03 | 1.05 ± 0.04 | 1.05 ± 0.03 | 1.08 ± 0.04 | 1.09 ± 0.03 |
| HRR_G_P_SAMECENTER | 725.1 ± 50.7 | 689.7 ± 15.6 | 697.5 ± 16.5 | 695.9 ± 15.6 | 622.0 ± 63.3 | 620.7 ± 65.9 | 1.05 ± 0.08 | 1.04 ± 0.08 | 1.04 ± 0.08 | 1.17 ± 0.14 | 1.17 ± 0.15 |
| HRR_P_G_SAMECENTER | 707.7 ± 22.5 | 685.4 ± 4.0 | 678.6 ± 5.3 | 680.4 ± 5.0 | 670.3 ± 80.9 | 673.3 ± 88.0 | 1.03 ± 0.03 | 1.04 ± 0.03 | 1.04 ± 0.03 | 1.06 ± 0.13 | 1.05 ± 0.14 |
| HRR_D_G_SAMECENTER | 2514.2 ± 41.5 | 2446.1 ± 20.5 | 2521.7 ± 14.9 | 2529.6 ± 106.9 | 2424.1 ± 141.1 | 2425.9 ± 162.5 | 1.03 ± 0.02 | 1.00 ± 0.02 | 0.99 ± 0.05 | 1.04 ± 0.06 | 1.04 ± 0.07 |
| HRR_F_F_SAMECENTER | 2870.7 ± 35.6 | 2891.4 ± 62.9 | 2879.7 ± 41.8 | 2906.7 ± 79.9 | 2715.8 ± 114.4 | 2710.5 ± 108.9 | 0.99 ± 0.02 | 1.00 ± 0.02 | 0.99 ± 0.03 | 1.06 ± 0.05 | 1.06 ± 0.04 |
| HRR_G_D_SAMECENTER | 2465.5 ± 61.2 | 2485.5 ± 54.1 | 2465.5 ± 33.9 | 2528.7 ± 66.1 | 2352.1 ± 112.7 | 2314.1 ± 92.2 | 0.99 ± 0.03 | 1.00 ± 0.03 | 0.98 ± 0.04 | 1.05 ± 0.06 | 1.07 ± 0.05 |
| HRR_H_P_SAMECENTER | 1556.4 ± 28.9 | 1499.6 ± 27.6 | 1464.1 ± 6.7 | 1599.8 ± 13.9 | 1381.8 ± 12.4 | 1374.2 ± 10.9 | 1.04 ± 0.03 | 1.06 ± 0.02 | 0.97 ± 0.02 | 1.13 ± 0.02 | 1.13 ± 0.02 |
| HRR_P_H_SAMECENTER | 1587.1 ± 56.0 | 1535.4 ± 68.8 | 1536.6 ± 22.6 | 1639.9 ± 29.8 | 1453.1 ± 101.4 | 1453.2 ± 103.5 | 1.03 ± 0.06 | 1.03 ± 0.04 | 0.97 ± 0.04 | 1.09 ± 0.09 | 1.09 ± 0.09 |
| HRR_D_H_SAMECENTER | 4600.0 ± 107.4 | 4640.7 ± 30.1 | 4608.9 ± 82.4 | 4288.5 ± 75.4 | 4006.8 ± 189.3 | 4015.0 ± 187.5 | 0.99 ± 0.02 | 1.00 ± 0.03 | 1.07 ± 0.03 | 1.15 ± 0.06 | 1.15 ± 0.06 |
| HRR_F_G_SAMECENTER | 5624.9 ± 240.5 | 5643.5 ± 96.2 | 5529.9 ± 122.6 | 5374.9 ± 115.0 | 4996.9 ± 68.9 | 5011.7 ± 50.6 | 1.00 ± 0.05 | 1.02 ± 0.05 | 1.05 ± 0.05 | 1.13 ± 0.05 | 1.12 ± 0.05 |
| HRR_G_F_SAMECENTER | 5577.3 ± 147.6 | 5454.6 ± 165.5 | 5435.5 ± 122.4 | 5250.9 ± 77.5 | 5049.8 ± 190.8 | 5047.9 ± 206.5 | 1.02 ± 0.04 | 1.03 ± 0.04 | 1.06 ± 0.03 | 1.10 ± 0.05 | 1.10 ± 0.05 |
| HRR_H_D_SAMECENTER | 4613.7 ± 77.4 | 4578.1 ± 46.7 | 4522.5 ± 51.2 | 4353.5 ± 68.2 | 4066.3 ± 134.5 | 4048.0 ± 164.9 | 1.01 ± 0.02 | 1.02 ± 0.02 | 1.06 ± 0.02 | 1.13 ± 0.04 | 1.14 ± 0.05 |
| HRR_I_P_SAMECENTER | 2793.9 ± 40.5 | 2837.0 ± 35.5 | 2652.1 ± 57.6 | 2604.1 ± 79.6 | 2403.3 ± 118.9 | 2394.4 ± 139.7 | 0.98 ± 0.02 | 1.05 ± 0.03 | 1.07 ± 0.04 | 1.16 ± 0.06 | 1.17 ± 0.07 |
| HRR_P_I_SAMECENTER | 2851.7 ± 76.5 | 2906.7 ± 85.6 | 2661.2 ± 98.7 | 2500.5 ± 163.2 | 2334.4 ± 62.1 | 2338.3 ± 62.5 | 0.98 ± 0.04 | 1.07 ± 0.05 | 1.14 ± 0.08 | 1.22 ± 0.05 | 1.22 ± 0.05 |
| HRR_D_I_SAMECENTER | 7183.9 ± 310.3 | 7488.6 ± 235.0 | 6678.7 ± 53.9 | 6177.8 ± 44.6 | 5857.8 ± 33.0 | 5879.6 ± 51.8 | 0.96 ± 0.05 | 1.08 ± 0.05 | 1.16 ± 0.05 | 1.23 ± 0.05 | 1.22 ± 0.05 |
| HRR_F_H_SAMECENTER | 9140.1 ± 347.5 | 9245.5 ± 214.8 | 8421.6 ± 93.4 | 7985.9 ± 68.4 | 8068.0 ± 323.5 | 8050.3 ± 337.4 | 0.99 ± 0.04 | 1.09 ± 0.04 | 1.14 ± 0.04 | 1.13 ± 0.06 | 1.14 ± 0.06 |
| HRR_G_G_SAMECENTER | 9870.8 ± 300.8 | 9956.1 ± 99.0 | 9158.5 ± 168.2 | 8650.2 ± 47.2 | 8552.1 ± 224.5 | 8549.5 ± 228.2 | 0.99 ± 0.03 | 1.08 ± 0.04 | 1.14 ± 0.04 | 1.15 ± 0.05 | 1.15 ± 0.05 |
| HRR_H_F_SAMECENTER | 9094.3 ± 259.6 | 9332.4 ± 68.2 | 8499.7 ± 95.6 | 7980.2 ± 7.0 | 7849.2 ± 227.8 | 7839.3 ± 253.8 | 0.97 ± 0.03 | 1.07 ± 0.03 | 1.14 ± 0.03 | 1.16 ± 0.05 | 1.16 ± 0.05 |
| HRR_I_D_SAMECENTER | 7475.5 ± 48.8 | 7344.9 ± 92.7 | 6695.3 ± 116.1 | 6147.1 ± 55.1 | 6068.6 ± 198.5 | 6052.8 ± 219.5 | 1.02 ± 0.01 | 1.12 ± 0.02 | 1.22 ± 0.01 | 1.23 ± 0.04 | 1.24 ± 0.05 |
| HRR_J_P_SAMECENTER | 4577.3 ± 28.3 | 4950.6 ± 21.5 | 4246.8 ± 32.8 | 3623.2 ± 99.8 | 3542.5 ± 228.7 | 3531.7 ± 214.7 | 0.92 ± 0.01 | 1.08 ± 0.01 | 1.26 ± 0.04 | 1.29 ± 0.08 | 1.30 ± 0.08 |
| HRR_P_J_SAMECENTER | 4863.8 ± 172.8 | 5100.3 ± 143.1 | 4007.7 ± 115.1 | 3659.5 ± 71.7 | 3482.2 ± 171.7 | 3502.1 ± 148.9 | 0.95 ± 0.04 | 1.21 ± 0.06 | 1.33 ± 0.05 | 1.40 ± 0.08 | 1.39 ± 0.08 |
| VRR_S_S | 9.2 ± 0.2 | 8.9 ± 0.7 | 9.1 ± 0.8 | 8.5 ± 0.3 | 8.8 ± 0.3 | 8.6 ± 0.4 | 1.03 ± 0.09 | 1.01 ± 0.09 | 1.07 ± 0.05 | 1.04 ± 0.05 | 1.06 ± 0.05 |
| VRR_P_S | 46.2 ± 1.3 | 46.9 ± 4.6 | 53.3 ± 16.4 | 47.3 ± 5.9 | 46.3 ± 2.9 | 44.9 ± 1.2 | 0.98 ± 0.10 | 0.87 ± 0.27 | 0.98 ± 0.12 | 1.00 ± 0.07 | 1.03 ± 0.04 |
| VRR_S_P | 52.3 ± 5.2 | 49.2 ± 3.7 | 48.7 ± 3.9 | 48.9 ± 3.9 | 51.2 ± 5.1 | 48.7 ± 3.6 | 1.06 ± 0.13 | 1.07 ± 0.14 | 1.07 ± 0.14 | 1.02 ± 0.14 | 1.07 ± 0.13 |
| VRR_D_S | 63.1 ± 6.5 | 65.7 ± 6.3 | 65.1 ± 7.1 | 65.4 ± 7.6 | 67.1 ± 7.2 | 61.7 ± 6.2 | 0.96 ± 0.14 | 0.97 ± 0.15 | 0.97 ± 0.15 | 0.94 ± 0.14 | 1.02 ± 0.15 |
| VRR_P_P | 92.9 ± 1.2 | 76.0 ± 7.8 | 78.8 ± 8.2 | 76.2 ± 9.3 | 108.0 ± 3.6 | 72.8 ± 2.0 | 1.22 ± 0.13 | 1.18 ± 0.12 | 1.22 ± 0.15 | 0.86 ± 0.03 | 1.28 ± 0.04 |
| VRR_S_D | 62.7 ± 8.4 | 60.7 ± 8.6 | 61.1 ± 7.0 | 60.6 ± 7.4 | 66.7 ± 7.9 | 60.7 ± 8.7 | 1.03 ± 0.20 | 1.03 ± 0.18 | 1.03 ± 0.19 | 0.94 ± 0.17 | 1.03 ± 0.20 |
| VRR_D_P | 417.3 ± 128.6 | 184.1 ± 2.0 | 174.8 ± 2.7 | 174.6 ± 2.5 | 198.9 ± 47.3 | 173.9 ± 1.0 | 2.27 ± 0.70 | 2.39 ± 0.74 | 2.39 ± 0.74 | 2.10 ± 0.82 | 2.40 ± 0.74 |
| VRR_F_S | 147.1 ± 6.6 | 148.7 ± 7.8 | 126.5 ± 3.6 | 126.4 ± 4.5 | 126.9 ± 1.3 | 125.1 ± 0.6 | 0.99 ± 0.07 | 1.16 ± 0.06 | 1.16 ± 0.07 | 1.16 ± 0.05 | 1.18 ± 0.05 |
| VRR_P_D | 357.9 ± 8.7 | 191.1 ± 3.1 | 188.0 ± 3.5 | 190.9 ± 7.9 | 194.2 ± 10.2 | 188.3 ± 2.3 | 1.87 ± 0.06 | 1.90 ± 0.06 | 1.87 ± 0.09 | 1.84 ± 0.11 | 1.90 ± 0.05 |
| VRR_S_F | 156.2 ± 15.1 | 152.4 ± 6.6 | 130.1 ± 8.2 | 128.4 ± 8.4 | 131.6 ± 9.5 | 131.7 ± 7.4 | 1.02 ± 0.11 | 1.20 ± 0.14 | 1.22 ± 0.14 | 1.19 ± 0.14 | 1.19 ± 0.13 |
| VRR_D_D | 1444.8 ± 164.4 | 630.7 ± 34.9 | 612.6 ± 47.5 | 436.1 ± 1.9 | 440.2 ± 4.7 | 443.7 ± 9.1 | 2.29 ± 0.29 | 2.36 ± 0.32 | 3.31 ± 0.38 | 3.28 ± 0.38 | 3.26 ± 0.38 |
| VRR_F_P | 1271.2 ± 36.8 | 407.9 ± 3.7 | 367.9 ± 15.0 | 342.0 ± 3.3 | 343.0 ± 2.1 | 342.2 ± 1.7 | 3.12 ± 0.09 | 3.46 ± 0.17 | 3.72 ± 0.11 | 3.71 ± 0.11 | 3.71 ± 0.11 |
| VRR_G_S | 337.0 ± 6.3 | 304.5 ± 0.7 | 253.9 ± 2.2 | 253.7 ± 0.8 | 252.1 ± 0.7 | 253.1 ± 0.5 | 1.11 ± 0.02 | 1.33 ± 0.03 | 1.33 ± 0.03 | 1.34 ± 0.03 | 1.33 ± 0.02 |
| VRR_P_F | 994.5 ± 222.7 | 433.5 ± 27.8 | 409.0 ± 18.1 | 421.0 ± 37.7 | 455.3 ± 68.8 | 453.3 ± 71.6 | 2.29 ± 0.53 | 2.43 ± 0.55 | 2.36 ± 0.57 | 2.18 ± 0.59 | 2.19 ± 0.60 |
| VRR_S_G | 355.0 ± 20.3 | 320.7 ± 6.0 | 265.8 ± 13.5 | 264.8 ± 15.2 | 261.7 ± 15.4 | 264.3 ± 17.1 | 1.11 ± 0.07 | 1.34 ± 0.10 | 1.34 ± 0.11 | 1.36 ± 0.11 | 1.34 ± 0.12 |
| VRR_D_F | 3156.4 ± 185.2 | 2246.3 ± 83.2 | 1858.9 ± 188.0 | 1544.5 ± 73.2 | 1592.6 ± 25.9 | 1590.1 ± 22.5 | 1.41 ± 0.10 | 1.70 ± 0.20 | 2.04 ± 0.15 | 1.98 ± 0.12 | 1.98 ± 0.12 |
| VRR_F_D | 3884.1 ± 38.1 | 1906.4 ± 60.1 | 1647.8 ± 128.0 | 1182.8 ± 124.9 | 1218.9 ± 89.8 | 1208.1 ± 90.3 | 2.04 ± 0.07 | 2.36 ± 0.18 | 3.28 ± 0.35 | 3.19 ± 0.24 | 3.22 ± 0.24 |
| VRR_G_P | 2437.7 ± 169.5 | 1221.4 ± 35.5 | 871.3 ± 26.2 | 626.9 ± 4.0 | 645.4 ± 16.9 | 642.3 ± 21.5 | 2.00 ± 0.15 | 2.80 ± 0.21 | 3.89 ± 0.27 | 3.78 ± 0.28 | 3.80 ± 0.29 |
| VRR_H_S | 723.7 ± 80.6 | 605.8 ± 15.3 | 474.7 ± 3.1 | 478.9 ± 0.7 | 475.7 ± 1.8 | 479.6 ± 4.1 | 1.19 ± 0.14 | 1.52 ± 0.17 | 1.51 ± 0.17 | 1.52 ± 0.17 | 1.51 ± 0.17 |
| VRR_P_G | 2072.7 ± 67.5 | 1022.1 ± 33.8 | 980.7 ± 36.8 | 1006.8 ± 52.0 | 996.0 ± 46.8 | 996.0 ± 51.3 | 2.03 ± 0.09 | 2.11 ± 0.11 | 2.06 ± 0.13 | 2.08 ± 0.12 | 2.08 ± 0.13 |
| VRR_S_H | 704.3 ± 33.2 | 598.0 ± 7.2 | 475.0 ± 4.7 | 475.7 ± 3.1 | 476.3 ± 6.0 | 474.1 ± 1.3 | 1.18 ± 0.06 | 1.48 ± 0.07 | 1.48 ± 0.07 | 1.48 ± 0.07 | 1.49 ± 0.07 |
| VRR_D_G | 5732.1 ± 366.4 | 4220.8 ± 217.7 | 4086.5 ± 208.6 | 3143.1 ± 43.8 | 3056.2 ± 216.1 | 3021.0 ± 193.2 | 1.36 ± 0.11 | 1.40 ± 0.11 | 1.82 ± 0.12 | 1.88 ± 0.18 | 1.90 ± 0.17 |
| VRR_F_F | 7800.8 ± 128.9 | 5076.0 ± 111.0 | 4426.6 ± 69.3 | 2689.9 ± 27.6 | 2868.7 ± 51.5 | 2887.4 ± 76.7 | 1.54 ± 0.04 | 1.76 ± 0.04 | 2.90 ± 0.06 | 2.72 ± 0.07 | 2.70 ± 0.08 |
| VRR_G_D | 7397.7 ± 446.2 | 3594.5 ± 15.9 | 3795.8 ± 55.5 | 2054.2 ± 85.9 | 2035.4 ± 118.4 | 2062.8 ± 119.5 | 2.06 ± 0.12 | 1.95 ± 0.12 | 3.60 ± 0.26 | 3.63 ± 0.30 | 3.59 ± 0.30 |
| VRR_H_P | 4980.8 ± 47.4 | 2204.7 ± 41.5 | 1818.4 ± 44.7 | 1269.0 ± 42.3 | 1316.9 ± 13.9 | 1320.3 ± 20.9 | 2.26 ± 0.05 | 2.74 ± 0.07 | 3.92 ± 0.14 | 3.78 ± 0.05 | 3.77 ± 0.07 |
| VRR_I_S | 1234.8 ± 68.9 | 1044.3 ± 10.3 | 746.8 ± 3.5 | 725.6 ± 5.2 | 735.1 ± 3.8 | 738.9 ± 5.7 | 1.18 ± 0.07 | 1.65 ± 0.09 | 1.70 ± 0.10 | 1.68 ± 0.09 | 1.67 ± 0.09 |
| VRR_P_H | 3332.9 ± 344.2 | 2269.0 ± 195.3 | 1971.2 ± 25.1 | 1567.0 ± 96.1 | 1586.4 ± 124.0 | 1592.6 ± 122.6 | 1.47 ± 0.20 | 1.69 ± 0.18 | 2.13 ± 0.26 | 2.10 ± 0.27 | 2.09 ± 0.27 |
| VRR_S_I | 1319.0 ± 29.3 | 1076.5 ± 9.3 | 777.2 ± 14.6 | 748.0 ± 12.7 | 745.6 ± 5.7 | 749.5 ± 7.7 | 1.23 ± 0.03 | 1.70 ± 0.05 | 1.76 ± 0.05 | 1.77 ± 0.04 | 1.76 ± 0.04 |
| VRR_D_H | 11533.9 ± 105.3 | 7499.6 ± 453.1 | 6987.5 ± 311.3 | 5358.3 ± 243.2 | 5547.0 ± 246.0 | 5540.7 ± 247.0 | 1.54 ± 0.09 | 1.65 ± 0.08 | 2.15 ± 0.10 | 2.08 ± 0.09 | 2.08 ± 0.09 |
| VRR_F_G | 15315.7 ± 307.8 | 12382.7 ± 264.2 | 8871.6 ± 798.5 | 4785.6 ± 76.3 | 5157.6 ± 332.8 | 5151.0 ± 323.7 | 1.24 ± 0.04 | 1.73 ± 0.16 | 3.20 ± 0.08 | 2.97 ± 0.20 | 2.97 ± 0.20 |
| VRR_G_F | 17198.9 ± 85.9 | 9146.4 ± 668.6 | 7874.8 ± 170.6 | 4020.8 ± 159.2 | 3800.9 ± 158.1 | 3822.9 ± 185.9 | 1.88 ± 0.14 | 2.18 ± 0.05 | 4.28 ± 0.17 | 4.52 ± 0.19 | 4.50 ± 0.22 |
| VRR_H_D | 16107.2 ± 52.6 | 6142.6 ± 235.5 | 5779.7 ± 112.7 | 3141.6 ± 28.2 | 2983.7 ± 61.2 | 2967.8 ± 42.0 | 2.62 ± 0.10 | 2.79 ± 0.06 | 5.13 ± 0.05 | 5.40 ± 0.11 | 5.43 ± 0.08 |
| VRR_I_P | 9800.2 ± 133.8 | 3772.6 ± 301.5 | 3543.7 ± 236.9 | 2036.6 ± 37.5 | 1954.0 ± 22.1 | 1961.6 ± 15.0 | 2.60 ± 0.21 | 2.77 ± 0.19 | 4.81 ± 0.11 | 5.02 ± 0.09 | 5.00 ± 0.08 |
| VRR_J_S | 2236.4 ± 188.6 | 1896.9 ± 80.3 | 1334.8 ± 47.5 | 1186.4 ± 5.9 | 1191.4 ± 14.8 | 1192.5 ± 21.7 | 1.18 ± 0.11 | 1.68 ± 0.15 | 1.88 ± 0.16 | 1.88 ± 0.16 | 1.88 ± 0.16 |
| VRR_P_I | 5853.0 ± 306.6 | 3837.9 ± 53.1 | 3581.5 ± 256.3 | 2540.6 ± 39.4 | 2594.8 ± 87.5 | 2589.0 ± 73.7 | 1.53 ± 0.08 | 1.63 ± 0.14 | 2.30 ± 0.13 | 2.26 ± 0.14 | 2.26 ± 0.13 |
| VRR_S_J | 2184.4 ± 37.3 | 1843.6 ± 10.9 | 1305.1 ± 44.9 | 1157.4 ± 11.8 | 1162.4 ± 8.4 | 1177.3 ± 14.1 | 1.18 ± 0.02 | 1.67 ± 0.06 | 1.89 ± 0.04 | 1.88 ± 0.03 | 1.86 ± 0.04 |
| VRR_D_I | 18836.0 ± 500.9 | 10903.8 ± 140.7 | 11027.5 ± 233.1 | 7580.2 ± 353.4 | 7008.3 ± 225.1 | 6985.3 ± 229.3 | 1.73 ± 0.05 | 1.71 ± 0.06 | 2.48 ± 0.13 | 2.69 ± 0.11 | 2.70 ± 0.11 |
| VRR_F_H | 31208.8 ± 7799.3 | 19119.4 ± 580.8 | 14113.1 ± 905.7 | 8715.0 ± 896.9 | 8342.3 ± 543.1 | 8332.7 ± 546.5 | 1.63 ± 0.41 | 2.21 ± 0.57 | 3.58 ± 0.97 | 3.74 ± 0.97 | 3.75 ± 0.97 |
| VRR_G_G | 32204.4 ± 273.1 | 21139.3 ± 625.2 | 14037.2 ± 299.3 | 7379.5 ± 426.8 | 7056.5 ± 600.2 | 7036.9 ± 611.4 | 1.52 ± 0.05 | 2.29 ± 0.05 | 4.36 ± 0.26 | 4.56 ± 0.39 | 4.58 ± 0.40 |
| VRR_H_F | 34274.7 ± 367.7 | 15344.5 ± 272.2 | 12289.0 ± 143.5 | 6010.9 ± 172.4 | 6377.4 ± 174.7 | 6339.9 ± 191.9 | 2.23 ± 0.05 | 2.79 ± 0.04 | 5.70 ± 0.17 | 5.37 ± 0.16 | 5.41 ± 0.17 |
| VRR_I_D | 28568.6 ± 452.6 | 9523.7 ± 772.3 | 9332.6 ± 402.5 | 4488.8 ± 240.9 | 4469.0 ± 232.8 | 4468.2 ± 235.3 | 3.00 ± 0.25 | 3.06 ± 0.14 | 6.36 ± 0.36 | 6.39 ± 0.35 | 6.39 ± 0.35 |
| VRR_J_P | 15619.7 ± 210.3 | 5585.4 ± 225.3 | 4786.3 ± 97.9 | 2871.1 ± 211.0 | 2877.4 ± 117.3 | 2860.8 ± 116.3 | 2.80 ± 0.12 | 3.26 ± 0.08 | 5.44 ± 0.41 | 5.43 ± 0.23 | 5.46 ± 0.23 |
| VRR_K_S | 3582.0 ± 156.7 | 3208.9 ± 53.2 | 2036.6 ± 52.6 | 1685.7 ± 24.7 | 1691.1 ± 19.2 | 1694.7 ± 12.1 | 1.12 ± 0.05 | 1.76 ± 0.09 | 2.12 ± 0.10 | 2.12 ± 0.10 | 2.11 ± 0.09 |
| VRR_P_J | 10399.0 ± 332.0 | 6252.8 ± 307.0 | 5203.7 ± 291.0 | 3932.0 ± 119.2 | 3899.4 ± 280.2 | 3884.1 ± 252.1 | 1.66 ± 0.10 | 2.00 ± 0.13 | 2.64 ± 0.12 | 2.67 ± 0.21 | 2.68 ± 0.19 |
| VRR_S_K | 3588.5 ± 214.5 | 3109.3 ± 257.0 | 1936.8 ± 110.8 | 1699.5 ± 40.6 | 1685.5 ± 16.3 | 1698.5 ± 25.7 | 1.15 ± 0.12 | 1.85 ± 0.15 | 2.11 ± 0.14 | 2.13 ± 0.13 | 2.11 ± 0.13 |
| VRR_S_S_SAMECENTER | 8.6 ± 0.9 | 8.4 ± 0.8 | 8.5 ± 0.8 | 8.1 ± 0.4 | 8.1 ± 0.5 | 8.1 ± 0.3 | 1.02 ± 0.14 | 1.01 ± 0.14 | 1.07 ± 0.12 | 1.06 ± 0.13 | 1.06 ± 0.12 |
| VRR_P_S_SAMECENTER | 45.0 ± 0.5 | 44.7 ± 0.1 | 44.7 ± 0.4 | 45.1 ± 0.4 | 45.0 ± 0.4 | 45.3 ± 0.8 | 1.01 ± 0.01 | 1.01 ± 0.02 | 1.00 ± 0.01 | 1.00 ± 0.02 | 0.99 ± 0.02 |
| VRR_S_P_SAMECENTER | 43.1 ± 4.6 | 42.0 ± 4.9 | 42.2 ± 5.0 | 42.5 ± 4.8 | 46.1 ± 1.9 | 42.3 ± 5.0 | 1.03 ± 0.16 | 1.02 ± 0.16 | 1.01 ± 0.16 | 0.93 ± 0.11 | 1.02 ± 0.16 |
| VRR_D_S_SAMECENTER | 63.9 ± 6.3 | 76.8 ± 12.8 | 65.3 ± 7.2 | 65.0 ± 7.2 | 66.4 ± 7.5 | 64.6 ± 6.3 | 0.83 ± 0.16 | 0.98 ± 0.15 | 0.98 ± 0.15 | 0.96 ± 0.14 | 0.99 ± 0.14 |
| VRR_P_P_SAMECENTER | 73.5 ± 3.5 | 73.5 ± 5.4 | 73.5 ± 3.5 | 73.6 ± 3.2 | 92.1 ± 4.0 | 73.6 ± 3.6 | 1.00 ± 0.09 | 1.00 ± 0.07 | 1.00 ± 0.06 | 0.80 ± 0.05 | 1.00 ± 0.07 |
| VRR_S_D_SAMECENTER | 61.5 ± 8.2 | 71.2 ± 7.0 | 63.8 ± 5.9 | 60.6 ± 7.7 | 62.2 ± 8.0 | 60.4 ± 8.3 | 0.86 ± 0.14 | 0.96 ± 0.16 | 1.01 ± 0.19 | 0.99 ± 0.18 | 1.02 ± 0.19 |
| VRR_D_P_SAMECENTER | 108.1 ± 15.4 | 108.0 ± 13.4 | 103.4 ± 13.3 | 102.6 ± 13.7 | 167.1 ± 53.6 | 120.0 ± 31.3 | 1.00 ± 0.19 | 1.05 ± 0.20 | 1.05 ± 0.21 | 0.65 ± 0.23 | 0.90 ± 0.27 |
| VRR_F_S_SAMECENTER | 125.2 ± 9.5 | 122.2 ± 7.8 | 116.8 ± 6.2 | 115.7 ± 4.9 | 123.0 ± 9.2 | 127.3 ± 13.9 | 1.03 ± 0.10 | 1.07 ± 0.10 | 1.08 ± 0.09 | 1.02 ± 0.11 | 0.98 ± 0.13 |
| VRR_P_D_SAMECENTER | 102.6 ± 18.4 | 98.6 ± 13.9 | 104.4 ± 27.5 | 105.0 ± 28.1 | 156.0 ± 34.6 | 102.4 ± 15.1 | 1.04 ± 0.24 | 0.98 ± 0.31 | 0.98 ± 0.32 | 0.66 ± 0.19 | 1.00 ± 0.23 |
| VRR_S_F_SAMECENTER | 121.3 ± 6.6 | 128.9 ± 25.0 | 118.1 ± 7.0 | 114.0 ± 6.0 | 118.2 ± 3.3 | 118.4 ± 8.7 | 0.94 ± 0.19 | 1.03 ± 0.08 | 1.06 ± 0.08 | 1.03 ± 0.06 | 1.02 ± 0.09 |
| VRR_D_D_SAMECENTER | 214.0 ± 4.1 | 239.4 ± 27.2 | 244.7 ± 15.3 | 242.2 ± 16.8 | 296.5 ± 15.4 | 239.0 ± 18.2 | 0.89 ± 0.10 | 0.87 ± 0.06 | 0.88 ± 0.06 | 0.72 ± 0.04 | 0.90 ± 0.07 |
| VRR_F_P_SAMECENTER | 176.9 ± 1.3 | 161.8 ± 5.1 | 165.7 ± 3.2 | 165.0 ± 2.2 | 202.8 ± 33.3 | 155.3 ± 3.8 | 1.09 ± 0.04 | 1.07 ± 0.02 | 1.07 ± 0.02 | 0.87 ± 0.14 | 1.14 ± 0.03 |
| VRR_G_S_SAMECENTER | 106.8 ± 16.5 | 104.1 ± 7.5 | 100.2 ± 5.8 | 100.2 ± 6.9 | 171.6 ± 19.4 | 96.9 ± 5.8 | 1.03 ± 0.17 | 1.07 ± 0.18 | 1.07 ± 0.18 | 0.62 ± 0.12 | 1.10 ± 0.18 |
| VRR_P_F_SAMECENTER | 166.2 ± 1.5 | 160.6 ± 2.6 | 165.7 ± 4.3 | 162.8 ± 1.5 | 208.6 ± 24.3 | 160.9 ± 4.1 | 1.03 ± 0.02 | 1.00 ± 0.03 | 1.02 ± 0.01 | 0.80 ± 0.09 | 1.03 ± 0.03 |
| VRR_S_G_SAMECENTER | 103.0 ± 9.9 | 104.9 ± 3.4 | 100.5 ± 1.3 | 97.9 ± 1.8 | 170.3 ± 21.7 | 94.4 ± 0.5 | 0.98 ± 0.10 | 1.02 ± 0.10 | 1.05 ± 0.10 | 0.60 ± 0.10 | 1.09 ± 0.10 |
| VRR_D_F_SAMECENTER | 984.4 ± 7.3 | 989.1 ± 13.8 | 998.3 ± 5.0 | 962.0 ± 25.7 | 950.0 ± 23.9 | 962.1 ± 17.5 | 1.00 ± 0.02 | 0.99 ± 0.01 | 1.02 ± 0.03 | 1.04 ± 0.03 | 1.02 ± 0.02 |
| VRR_F_D_SAMECENTER | 979.9 ± 5.5 | 978.8 ± 14.4 | 979.5 ± 4.0 | 964.7 ± 12.5 | 961.1 ± 12.6 | 963.4 ± 18.4 | 1.00 ± 0.02 | 1.00 ± 0.01 | 1.02 ± 0.01 | 1.02 ± 0.01 | 1.02 ± 0.02 |
| VRR_G_P_SAMECENTER | 398.5 ± 16.1 | 378.8 ± 7.4 | 370.4 ± 4.4 | 383.3 ± 16.9 | 377.8 ± 21.0 | 371.0 ± 21.9 | 1.05 ± 0.05 | 1.08 ± 0.05 | 1.04 ± 0.06 | 1.05 ± 0.07 | 1.07 ± 0.08 |
| VRR_H_S_SAMECENTER | 205.4 ± 37.6 | 183.2 ± 19.1 | 201.7 ± 38.1 | 201.9 ± 39.5 | 255.2 ± 57.8 | 201.4 ± 39.1 | 1.12 ± 0.24 | 1.02 ± 0.27 | 1.02 ± 0.27 | 0.80 ± 0.23 | 1.02 ± 0.27 |
| VRR_P_G_SAMECENTER | 405.4 ± 21.8 | 379.3 ± 2.0 | 385.0 ± 12.6 | 387.2 ± 31.7 | 381.5 ± 40.0 | 374.8 ± 36.7 | 1.07 ± 0.06 | 1.05 ± 0.07 | 1.05 ± 0.10 | 1.06 ± 0.13 | 1.08 ± 0.12 |
| VRR_S_H_SAMECENTER | 203.0 ± 5.2 | 183.4 ± 14.9 | 202.7 ± 6.0 | 199.5 ± 4.5 | 236.8 ± 26.2 | 185.3 ± 6.6 | 1.11 ± 0.09 | 1.00 ± 0.04 | 1.02 ± 0.03 | 0.86 ± 0.10 | 1.10 ± 0.05 |
| VRR_D_G_SAMECENTER | 2407.1 ± 147.8 | 2190.9 ± 95.7 | 2295.7 ± 168.3 | 2224.8 ± 10.3 | 2268.3 ± 5.6 | 2269.4 ± 8.6 | 1.10 ± 0.08 | 1.05 ± 0.10 | 1.08 ± 0.07 | 1.06 ± 0.07 | 1.06 ± 0.07 |
| VRR_F_F_SAMECENTER | 2642.4 ± 112.4 | 2673.1 ± 54.1 | 2731.7 ± 241.9 | 2795.5 ± 44.3 | 2794.6 ± 15.9 | 2781.8 ± 11.9 | 0.99 ± 0.05 | 0.97 ± 0.10 | 0.95 ± 0.04 | 0.95 ± 0.04 | 0.95 ± 0.04 |
| VRR_G_D_SAMECENTER | 2363.4 ± 241.2 | 2264.0 ± 201.3 | 2346.6 ± 156.5 | 2298.1 ± 10.8 | 2311.4 ± 14.9 | 2301.0 ± 4.7 | 1.04 ± 0.14 | 1.01 ± 0.12 | 1.03 ± 0.11 | 1.02 ± 0.10 | 1.03 ± 0.10 |
| VRR_H_P_SAMECENTER | 1242.8 ± 86.2 | 1191.4 ± 51.9 | 1226.6 ± 58.2 | 1147.7 ± 26.6 | 1153.7 ± 22.2 | 1134.0 ± 18.2 | 1.04 ± 0.09 | 1.01 ± 0.09 | 1.08 ± 0.08 | 1.08 ± 0.08 | 1.10 ± 0.08 |
| VRR_I_S_SAMECENTER | 380.5 ± 61.3 | 357.7 ± 87.8 | 332.4 ± 45.1 | 365.9 ± 48.2 | 366.9 ± 44.9 | 367.3 ± 45.0 | 1.06 ± 0.31 | 1.14 ± 0.24 | 1.04 ± 0.22 | 1.04 ± 0.21 | 1.04 ± 0.21 |
| VRR_P_H_SAMECENTER | 1212.4 ± 68.8 | 1314.6 ± 147.8 | 1281.3 ± 210.8 | 1144.7 ± 14.5 | 1158.9 ± 3.4 | 1154.1 ± 12.3 | 0.92 ± 0.12 | 0.95 ± 0.16 | 1.06 ± 0.06 | 1.05 ± 0.06 | 1.05 ± 0.06 |
| VRR_S_I_SAMECENTER | 393.8 ± 15.8 | 354.2 ± 82.2 | 317.5 ± 34.0 | 379.4 ± 38.2 | 386.9 ± 45.8 | 385.7 ± 45.4 | 1.11 ± 0.26 | 1.24 ± 0.14 | 1.04 ± 0.11 | 1.02 ± 0.13 | 1.02 ± 0.13 |
| VRR_D_H_SAMECENTER | 4380.6 ± 127.6 | 4503.1 ± 146.7 | 4324.2 ± 80.6 | 4076.9 ± 186.1 | 3991.2 ± 21.8 | 3991.2 ± 15.3 | 0.97 ± 0.04 | 1.01 ± 0.04 | 1.07 ± 0.06 | 1.10 ± 0.03 | 1.10 ± 0.03 |
| VRR_F_G_SAMECENTER | 5567.0 ± 75.8 | 5237.4 ± 63.0 | 5195.9 ± 260.7 | 5037.2 ± 143.2 | 5038.0 ± 93.0 | 5027.5 ± 93.5 | 1.06 ± 0.02 | 1.07 ± 0.06 | 1.11 ± 0.03 | 1.10 ± 0.03 | 1.11 ± 0.03 |
| VRR_G_F_SAMECENTER | 5495.4 ± 92.8 | 5493.3 ± 546.5 | 5281.8 ± 159.4 | 4952.9 ± 236.6 | 4913.4 ± 249.5 | 4893.0 ± 248.3 | 1.00 ± 0.10 | 1.04 ± 0.04 | 1.11 ± 0.06 | 1.12 ± 0.06 | 1.12 ± 0.06 |
| VRR_H_D_SAMECENTER | 4345.5 ± 42.8 | 4360.6 ± 142.1 | 4226.6 ± 47.4 | 3757.9 ± 277.2 | 3799.9 ± 255.9 | 3807.9 ± 268.5 | 1.00 ± 0.03 | 1.03 ± 0.02 | 1.16 ± 0.09 | 1.14 ± 0.08 | 1.14 ± 0.08 |
| VRR_I_P_SAMECENTER | 2410.8 ± 30.4 | 2542.1 ± 220.2 | 2514.5 ± 119.9 | 1745.3 ± 179.1 | 1819.2 ± 299.7 | 1823.6 ± 299.4 | 0.95 ± 0.08 | 0.96 ± 0.05 | 1.38 ± 0.14 | 1.33 ± 0.22 | 1.32 ± 0.22 |
| VRR_J_S_SAMECENTER | 958.5 ± 29.2 | 895.0 ± 22.4 | 946.8 ± 39.3 | 803.1 ± 50.9 | 842.6 ± 49.8 | 824.3 ± 50.6 | 1.07 ± 0.04 | 1.01 ± 0.05 | 1.19 ± 0.08 | 1.14 ± 0.08 | 1.16 ± 0.08 |
| VRR_P_I_SAMECENTER | 2502.1 ± 128.0 | 2556.1 ± 234.0 | 2527.2 ± 140.1 | 2006.1 ± 204.3 | 1939.6 ± 95.0 | 1928.9 ± 90.6 | 0.98 ± 0.10 | 0.99 ± 0.07 | 1.25 ± 0.14 | 1.29 ± 0.09 | 1.30 ± 0.09 |
| VRR_S_J_SAMECENTER | 864.0 ± 96.7 | 763.1 ± 90.4 | 914.6 ± 36.9 | 710.4 ± 23.6 | 648.4 ± 107.3 | 634.3 ± 96.9 | 1.13 ± 0.18 | 0.94 ± 0.11 | 1.22 ± 0.14 | 1.33 ± 0.27 | 1.36 ± 0.26 |
| VRR_D_I_SAMECENTER | 7221.2 ± 71.3 | 6647.3 ± 488.0 | 6831.6 ± 461.7 | 6205.6 ± 381.1 | 6456.1 ± 235.2 | 6473.6 ± 283.2 | 1.09 ± 0.08 | 1.06 ± 0.07 | 1.16 ± 0.07 | 1.12 ± 0.04 | 1.12 ± 0.05 |
| VRR_F_H_SAMECENTER | 8429.8 ± 182.4 | 8684.0 ± 964.1 | 8292.1 ± 273.1 | 9403.8 ± 296.7 | 9501.9 ± 126.2 | 9487.8 ± 133.8 | 0.97 ± 0.11 | 1.02 ± 0.04 | 0.90 ± 0.03 | 0.89 ± 0.02 | 0.89 ± 0.02 |
| VRR_G_G_SAMECENTER | 9067.7 ± 285.6 | 9163.0 ± 82.6 | 8938.4 ± 328.1 | 8993.4 ± 185.2 | 9040.4 ± 131.2 | 9028.3 ± 131.9 | 0.99 ± 0.03 | 1.01 ± 0.05 | 1.01 ± 0.04 | 1.00 ± 0.03 | 1.00 ± 0.03 |
| VRR_H_F_SAMECENTER | 8490.4 ± 191.3 | 8589.7 ± 329.4 | 8593.8 ± 202.3 | 8121.9 ± 333.0 | 8389.2 ± 135.6 | 8398.7 ± 101.9 | 0.99 ± 0.04 | 0.99 ± 0.03 | 1.05 ± 0.05 | 1.01 ± 0.03 | 1.01 ± 0.03 |
| VRR_I_D_SAMECENTER | 6728.8 ± 263.4 | 6548.6 ± 38.8 | 6746.3 ± 201.6 | 5694.3 ± 337.1 | 5932.1 ± 351.1 | 5935.9 ± 340.0 | 1.03 ± 0.04 | 1.00 ± 0.05 | 1.18 ± 0.08 | 1.13 ± 0.08 | 1.13 ± 0.08 |
| VRR_J_P_SAMECENTER | 4216.4 ± 165.6 | 4510.2 ± 408.4 | 4209.1 ± 59.5 | 3372.3 ± 142.7 | 3367.8 ± 81.1 | 3358.5 ± 79.1 | 0.93 ± 0.09 | 1.00 ± 0.04 | 1.25 ± 0.07 | 1.25 ± 0.06 | 1.26 ± 0.06 |
| VRR_K_S_SAMECENTER | 1814.7 ± 203.2 | 1936.4 ± 147.5 | 1266.2 ± 10.0 | 858.8 ± 76.8 | 854.3 ± 115.5 | 858.0 ± 120.6 | 0.94 ± 0.13 | 1.43 ± 0.16 | 2.11 ± 0.30 | 2.12 ± 0.37 | 2.11 ± 0.38 |
| VRR_P_J_SAMECENTER | 4642.7 ± 377.8 | 3998.6 ± 194.7 | 4200.7 ± 157.9 | 3303.3 ± 72.3 | 3290.6 ± 46.5 | 3289.7 ± 32.3 | 1.16 ± 0.11 | 1.11 ± 0.10 | 1.41 ± 0.12 | 1.41 ± 0.12 | 1.41 ± 0.12 |
| VRR_S_K_SAMECENTER | 1754.1 ± 211.3 | 1959.4 ± 47.2 | 1292.2 ± 81.0 | 844.9 ± 85.7 | 820.4 ± 79.3 | 821.9 ± 74.5 | 0.90 ± 0.11 | 1.36 ± 0.18 | 2.08 ± 0.33 | 2.14 ± 0.33 | 2.13 ± 0.32 |

### Per kernel: double, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 292.2 ± 10.8 | 258.9 ± 16.9 | 258.0 ± 24.5 | 259.2 ± 23.6 | 214.7 ± 1.8 | 214.5 ± 0.8 | 1.13 ± 0.08 | 1.13 ± 0.12 | 1.13 ± 0.11 | 1.36 ± 0.05 | 1.36 ± 0.05 |
| HRR_D_P | 507.9 ± 1.4 | 511.7 ± 9.4 | 473.8 ± 12.3 | 468.4 ± 3.6 | 400.6 ± 9.3 | 387.4 ± 12.0 | 0.99 ± 0.02 | 1.07 ± 0.03 | 1.08 ± 0.01 | 1.27 ± 0.03 | 1.31 ± 0.04 |
| HRR_P_D | 509.0 ± 28.2 | 486.8 ± 15.8 | 454.5 ± 13.5 | 444.4 ± 12.2 | 411.3 ± 10.6 | 388.6 ± 2.9 | 1.05 ± 0.07 | 1.12 ± 0.07 | 1.15 ± 0.07 | 1.24 ± 0.08 | 1.31 ± 0.07 |
| HRR_D_D | 2240.8 ± 160.7 | 1358.2 ± 36.6 | 1195.9 ± 34.7 | 1355.7 ± 125.4 | 940.5 ± 30.5 | 934.6 ± 24.2 | 1.65 ± 0.13 | 1.87 ± 0.14 | 1.65 ± 0.19 | 2.38 ± 0.19 | 2.40 ± 0.18 |
| HRR_F_P | 1847.3 ± 196.3 | 1112.8 ± 32.8 | 967.4 ± 11.5 | 963.5 ± 5.0 | 815.9 ± 41.3 | 821.3 ± 58.4 | 1.66 ± 0.18 | 1.91 ± 0.20 | 1.92 ± 0.20 | 2.26 ± 0.27 | 2.25 ± 0.29 |
| HRR_P_F | 1821.6 ± 109.1 | 1055.9 ± 15.3 | 940.9 ± 21.2 | 933.5 ± 24.9 | 806.0 ± 38.6 | 794.0 ± 46.9 | 1.73 ± 0.11 | 1.94 ± 0.12 | 1.95 ± 0.13 | 2.26 ± 0.17 | 2.29 ± 0.19 |
| HRR_D_F | 4566.2 ± 794.6 | 3633.7 ± 70.1 | 3064.8 ± 304.4 | 3234.0 ± 323.4 | 2247.0 ± 39.0 | 2221.6 ± 17.8 | 1.26 ± 0.22 | 1.49 ± 0.30 | 1.41 ± 0.28 | 2.03 ± 0.36 | 2.06 ± 0.36 |
| HRR_F_D | 4655.8 ± 293.0 | 3498.0 ± 28.9 | 2937.7 ± 80.1 | 3070.9 ± 212.8 | 2198.9 ± 99.3 | 2183.7 ± 85.1 | 1.33 ± 0.08 | 1.58 ± 0.11 | 1.52 ± 0.14 | 2.12 ± 0.16 | 2.13 ± 0.16 |
| HRR_G_P | 3407.9 ± 130.4 | 2500.2 ± 51.4 | 1979.6 ± 88.4 | 2160.5 ± 19.7 | 1569.4 ± 53.5 | 1560.3 ± 40.2 | 1.36 ± 0.06 | 1.72 ± 0.10 | 1.58 ± 0.06 | 2.17 ± 0.11 | 2.18 ± 0.10 |
| HRR_P_G | 3220.5 ± 246.0 | 2424.8 ± 60.9 | 2008.6 ± 62.7 | 2195.1 ± 150.4 | 1590.5 ± 41.9 | 1594.5 ± 36.4 | 1.33 ± 0.11 | 1.60 ± 0.13 | 1.47 ± 0.15 | 2.02 ± 0.16 | 2.02 ± 0.16 |
| HRR_D_G | 8076.7 ± 944.7 | 6653.7 ± 32.6 | 5912.7 ± 191.5 | 5664.8 ± 435.1 | 4092.1 ± 98.1 | 4113.2 ± 149.6 | 1.21 ± 0.14 | 1.37 ± 0.17 | 1.43 ± 0.20 | 1.97 ± 0.24 | 1.96 ± 0.24 |
| HRR_F_F | 9986.7 ± 308.8 | 8051.0 ± 75.2 | 8085.4 ± 58.2 | 7668.7 ± 124.8 | 5359.4 ± 146.4 | 5427.9 ± 133.2 | 1.24 ± 0.04 | 1.24 ± 0.04 | 1.30 ± 0.05 | 1.86 ± 0.08 | 1.84 ± 0.07 |
| HRR_G_D | 8600.8 ± 156.5 | 7068.2 ± 43.2 | 6054.2 ± 26.3 | 5628.9 ± 96.5 | 3894.2 ± 84.0 | 3867.7 ± 105.0 | 1.22 ± 0.02 | 1.42 ± 0.03 | 1.53 ± 0.04 | 2.21 ± 0.06 | 2.22 ± 0.07 |
| HRR_H_P | 5869.7 ± 549.3 | 4856.4 ± 58.8 | 3795.8 ± 50.9 | 3710.5 ± 123.9 | 2875.8 ± 10.8 | 2861.8 ± 4.5 | 1.21 ± 0.11 | 1.55 ± 0.15 | 1.58 ± 0.16 | 2.04 ± 0.19 | 2.05 ± 0.19 |
| HRR_P_H | 6341.2 ± 69.9 | 4803.9 ± 367.4 | 3727.6 ± 30.9 | 3655.7 ± 82.1 | 2884.8 ± 104.4 | 2871.6 ± 88.4 | 1.32 ± 0.10 | 1.70 ± 0.02 | 1.73 ± 0.04 | 2.20 ± 0.08 | 2.21 ± 0.07 |
| HRR_D_H | 12546.7 ± 1952.6 | 11921.0 ± 339.8 | 9769.1 ± 427.1 | 8609.5 ± 779.3 | 6846.4 ± 238.3 | 6802.5 ± 154.5 | 1.05 ± 0.17 | 1.28 ± 0.21 | 1.46 ± 0.26 | 1.83 ± 0.29 | 1.84 ± 0.29 |
| HRR_F_G | 16460.2 ± 31.8 | 13096.3 ± 661.2 | 11834.9 ± 363.3 | 10677.0 ± 125.2 | 8278.9 ± 222.6 | 8243.5 ± 76.9 | 1.26 ± 0.06 | 1.39 ± 0.04 | 1.54 ± 0.02 | 1.99 ± 0.05 | 2.00 ± 0.02 |
| HRR_G_F | 16136.9 ± 1126.2 | 13960.4 ± 538.5 | 13620.1 ± 492.9 | 12518.7 ± 317.5 | 9207.4 ± 83.8 | 10202.5 ± 1630.6 | 1.16 ± 0.09 | 1.18 ± 0.09 | 1.29 ± 0.10 | 1.75 ± 0.12 | 1.58 ± 0.28 |
| HRR_H_D | 14606.1 ± 389.1 | 12228.7 ± 845.1 | 10339.7 ± 805.9 | 9072.5 ± 697.3 | 6826.2 ± 41.8 | 6840.7 ± 42.4 | 1.19 ± 0.09 | 1.41 ± 0.12 | 1.61 ± 0.13 | 2.14 ± 0.06 | 2.14 ± 0.06 |
| HRR_I_P | 9381.1 ± 197.1 | 8075.8 ± 194.8 | 5971.7 ± 42.1 | 5618.3 ± 46.4 | 4629.9 ± 256.1 | 4630.5 ± 283.4 | 1.16 ± 0.04 | 1.57 ± 0.03 | 1.67 ± 0.04 | 2.03 ± 0.12 | 2.03 ± 0.13 |
| HRR_P_I | 10093.7 ± 330.5 | 8808.7 ± 492.4 | 6430.5 ± 145.3 | 6069.8 ± 109.3 | 4703.5 ± 122.3 | 4686.4 ± 112.3 | 1.15 ± 0.07 | 1.57 ± 0.06 | 1.66 ± 0.06 | 2.15 ± 0.09 | 2.15 ± 0.09 |
| HRR_D_I | 20626.0 ± 343.1 | 18811.5 ± 594.7 | 15075.7 ± 275.4 | 13849.0 ± 431.4 | 10466.0 ± 135.7 | 10413.9 ± 63.1 | 1.10 ± 0.04 | 1.37 ± 0.03 | 1.49 ± 0.05 | 1.97 ± 0.04 | 1.98 ± 0.04 |
| HRR_F_H | 24713.8 ± 2703.9 | 21340.5 ± 1046.1 | 22272.1 ± 1700.1 | 18002.6 ± 1103.0 | 13123.1 ± 158.5 | 13351.0 ± 611.0 | 1.16 ± 0.14 | 1.11 ± 0.15 | 1.37 ± 0.17 | 1.88 ± 0.21 | 1.85 ± 0.22 |
| HRR_G_G | 25914.1 ± 1812.6 | 21560.8 ± 272.3 | 22152.5 ± 857.1 | 19482.0 ± 1075.4 | 14665.7 ± 231.8 | 14819.8 ± 228.5 | 1.20 ± 0.09 | 1.17 ± 0.09 | 1.33 ± 0.12 | 1.77 ± 0.13 | 1.75 ± 0.13 |
| HRR_H_F | 25799.5 ± 2150.8 | 22263.5 ± 670.4 | 20935.2 ± 1761.5 | 18861.7 ± 1661.7 | 13464.9 ± 93.4 | 13491.5 ± 107.8 | 1.16 ± 0.10 | 1.23 ± 0.15 | 1.37 ± 0.17 | 1.92 ± 0.16 | 1.91 ± 0.16 |
| HRR_I_D | 20938.7 ± 1013.4 | 19635.0 ± 469.5 | 15814.3 ± 317.0 | 14028.1 ± 596.0 | 10044.4 ± 181.3 | 9945.6 ± 67.4 | 1.07 ± 0.06 | 1.32 ± 0.07 | 1.49 ± 0.10 | 2.08 ± 0.11 | 2.11 ± 0.10 |
| HRR_J_P | 14839.5 ± 1237.8 | 13051.7 ± 1366.0 | 9794.3 ± 220.0 | 8687.4 ± 70.7 | 7376.9 ± 29.9 | 7414.9 ± 118.3 | 1.14 ± 0.15 | 1.52 ± 0.13 | 1.71 ± 0.14 | 2.01 ± 0.17 | 2.00 ± 0.17 |
| HRR_P_J | 16050.8 ± 354.5 | 13161.0 ± 507.8 | 10256.2 ± 320.1 | 9771.8 ± 60.6 | 7595.8 ± 214.8 | 7699.9 ± 43.0 | 1.22 ± 0.05 | 1.56 ± 0.06 | 1.64 ± 0.04 | 2.11 ± 0.08 | 2.08 ± 0.05 |
| HRR_P_P_SAMECENTER | 189.1 ± 1.4 | 186.4 ± 3.0 | 184.7 ± 2.4 | 183.6 ± 1.5 | 182.4 ± 1.6 | 178.1 ± 6.1 | 1.01 ± 0.02 | 1.02 ± 0.02 | 1.03 ± 0.01 | 1.04 ± 0.01 | 1.06 ± 0.04 |
| HRR_D_P_SAMECENTER | 400.8 ± 20.6 | 375.9 ± 7.3 | 363.2 ± 16.9 | 366.8 ± 15.0 | 257.6 ± 11.8 | 260.2 ± 10.7 | 1.07 ± 0.06 | 1.10 ± 0.08 | 1.09 ± 0.07 | 1.56 ± 0.11 | 1.54 ± 0.10 |
| HRR_P_D_SAMECENTER | 392.8 ± 14.6 | 373.2 ± 22.6 | 351.7 ± 23.1 | 352.9 ± 18.0 | 256.1 ± 7.7 | 257.3 ± 9.9 | 1.05 ± 0.07 | 1.12 ± 0.08 | 1.11 ± 0.07 | 1.53 ± 0.07 | 1.53 ± 0.08 |
| HRR_D_D_SAMECENTER | 607.9 ± 12.4 | 628.8 ± 5.3 | 589.9 ± 6.8 | 588.6 ± 0.4 | 545.9 ± 33.0 | 514.9 ± 23.2 | 0.97 ± 0.02 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.11 ± 0.07 | 1.18 ± 0.06 |
| HRR_F_P_SAMECENTER | 560.0 ± 12.5 | 552.9 ± 17.6 | 554.7 ± 12.4 | 549.0 ± 2.2 | 452.4 ± 16.2 | 427.2 ± 12.7 | 1.01 ± 0.04 | 1.01 ± 0.03 | 1.02 ± 0.02 | 1.24 ± 0.05 | 1.31 ± 0.05 |
| HRR_P_F_SAMECENTER | 572.0 ± 32.7 | 562.6 ± 14.8 | 550.3 ± 33.9 | 543.3 ± 26.7 | 452.3 ± 6.8 | 436.2 ± 3.0 | 1.02 ± 0.06 | 1.04 ± 0.09 | 1.05 ± 0.08 | 1.26 ± 0.07 | 1.31 ± 0.08 |
| HRR_D_F_SAMECENTER | 1464.0 ± 41.5 | 1440.8 ± 22.9 | 1402.1 ± 37.1 | 1396.3 ± 30.6 | 1419.2 ± 66.5 | 1386.5 ± 65.2 | 1.02 ± 0.03 | 1.04 ± 0.04 | 1.05 ± 0.04 | 1.03 ± 0.06 | 1.06 ± 0.06 |
| HRR_F_D_SAMECENTER | 1432.1 ± 38.1 | 1409.0 ± 17.5 | 1399.4 ± 28.3 | 1389.2 ± 23.8 | 1360.4 ± 88.5 | 1349.1 ± 79.2 | 1.02 ± 0.03 | 1.02 ± 0.03 | 1.03 ± 0.03 | 1.05 ± 0.07 | 1.06 ± 0.07 |
| HRR_G_P_SAMECENTER | 1017.6 ± 56.0 | 980.5 ± 15.0 | 981.1 ± 24.3 | 982.9 ± 8.7 | 827.3 ± 24.7 | 804.9 ± 17.0 | 1.04 ± 0.06 | 1.04 ± 0.06 | 1.04 ± 0.06 | 1.23 ± 0.08 | 1.26 ± 0.07 |
| HRR_P_G_SAMECENTER | 1015.1 ± 25.2 | 989.8 ± 34.9 | 972.6 ± 20.7 | 963.7 ± 26.8 | 841.9 ± 7.1 | 820.6 ± 9.9 | 1.03 ± 0.04 | 1.04 ± 0.03 | 1.05 ± 0.04 | 1.21 ± 0.03 | 1.24 ± 0.03 |
| HRR_D_G_SAMECENTER | 3102.0 ± 103.7 | 2932.8 ± 13.7 | 3077.9 ± 56.9 | 2987.3 ± 84.5 | 2646.1 ± 44.2 | 2668.1 ± 68.6 | 1.06 ± 0.04 | 1.01 ± 0.04 | 1.04 ± 0.05 | 1.17 ± 0.04 | 1.16 ± 0.05 |
| HRR_F_F_SAMECENTER | 3379.1 ± 73.9 | 3347.6 ± 84.4 | 3359.9 ± 84.6 | 3353.5 ± 73.9 | 3114.3 ± 186.8 | 3114.4 ± 172.6 | 1.01 ± 0.03 | 1.01 ± 0.03 | 1.01 ± 0.03 | 1.09 ± 0.07 | 1.08 ± 0.06 |
| HRR_G_D_SAMECENTER | 3047.9 ± 146.0 | 3024.5 ± 140.4 | 2980.3 ± 70.7 | 2981.4 ± 88.7 | 2671.3 ± 17.2 | 2617.7 ± 31.6 | 1.01 ± 0.07 | 1.02 ± 0.05 | 1.02 ± 0.06 | 1.14 ± 0.06 | 1.16 ± 0.06 |
| HRR_H_P_SAMECENTER | 2098.2 ± 45.7 | 2001.9 ± 23.6 | 1981.1 ± 10.5 | 2040.9 ± 11.2 | 1760.7 ± 25.8 | 1768.5 ± 18.0 | 1.05 ± 0.03 | 1.06 ± 0.02 | 1.03 ± 0.02 | 1.19 ± 0.03 | 1.19 ± 0.03 |
| HRR_P_H_SAMECENTER | 2116.1 ± 72.7 | 2019.8 ± 59.3 | 2075.0 ± 11.2 | 2080.4 ± 51.9 | 1819.1 ± 55.0 | 1818.3 ± 76.3 | 1.05 ± 0.05 | 1.02 ± 0.04 | 1.02 ± 0.04 | 1.16 ± 0.05 | 1.16 ± 0.06 |
| HRR_D_H_SAMECENTER | 5815.1 ± 78.3 | 5663.1 ± 21.8 | 5712.4 ± 53.2 | 5252.5 ± 101.1 | 4764.2 ± 177.3 | 4746.9 ± 119.2 | 1.03 ± 0.01 | 1.02 ± 0.02 | 1.11 ± 0.03 | 1.22 ± 0.05 | 1.23 ± 0.03 |
| HRR_F_G_SAMECENTER | 6695.6 ± 350.0 | 6500.4 ± 318.9 | 6469.2 ± 327.1 | 6260.9 ± 219.7 | 5655.7 ± 110.8 | 5721.5 ± 154.6 | 1.03 ± 0.07 | 1.03 ± 0.08 | 1.07 ± 0.07 | 1.18 ± 0.07 | 1.17 ± 0.07 |
| HRR_G_F_SAMECENTER | 6758.7 ± 336.5 | 6466.6 ± 195.3 | 6485.4 ± 271.4 | 6199.7 ± 164.2 | 5822.9 ± 195.5 | 5808.0 ± 146.8 | 1.05 ± 0.06 | 1.04 ± 0.07 | 1.09 ± 0.06 | 1.16 ± 0.07 | 1.16 ± 0.06 |
| HRR_H_D_SAMECENTER | 5774.1 ± 56.7 | 5630.6 ± 80.0 | 5577.1 ± 75.4 | 5227.2 ± 69.4 | 4747.3 ± 154.9 | 4724.9 ± 221.5 | 1.03 ± 0.02 | 1.04 ± 0.02 | 1.10 ± 0.02 | 1.22 ± 0.04 | 1.22 ± 0.06 |
| HRR_I_P_SAMECENTER | 3927.3 ± 70.4 | 3918.2 ± 41.8 | 3691.3 ± 23.0 | 3492.7 ± 88.1 | 3083.7 ± 57.3 | 3059.9 ± 103.4 | 1.00 ± 0.02 | 1.06 ± 0.02 | 1.12 ± 0.03 | 1.27 ± 0.03 | 1.28 ± 0.05 |
| HRR_P_I_SAMECENTER | 3947.4 ± 116.8 | 3967.7 ± 130.5 | 3663.4 ± 127.1 | 3338.5 ± 227.7 | 3001.2 ± 57.1 | 2995.1 ± 45.9 | 0.99 ± 0.04 | 1.08 ± 0.05 | 1.18 ± 0.09 | 1.32 ± 0.05 | 1.32 ± 0.04 |
| HRR_D_I_SAMECENTER | 9164.4 ± 603.9 | 9371.0 ± 305.4 | 7841.2 ± 236.2 | 7439.2 ± 17.2 | 6974.8 ± 29.4 | 7164.2 ± 381.7 | 0.98 ± 0.07 | 1.17 ± 0.08 | 1.23 ± 0.08 | 1.31 ± 0.09 | 1.28 ± 0.11 |
| HRR_F_H_SAMECENTER | 11194.3 ± 607.5 | 11244.8 ± 431.8 | 9863.0 ± 238.5 | 9141.8 ± 62.3 | 9136.6 ± 395.5 | 9188.8 ± 393.0 | 1.00 ± 0.07 | 1.13 ± 0.07 | 1.22 ± 0.07 | 1.23 ± 0.09 | 1.22 ± 0.08 |
| HRR_G_G_SAMECENTER | 11956.8 ± 610.5 | 11890.7 ± 319.3 | 10522.3 ± 298.9 | 9809.1 ± 60.1 | 9679.9 ± 253.1 | 9611.3 ± 262.5 | 1.01 ± 0.06 | 1.14 ± 0.07 | 1.22 ± 0.06 | 1.24 ± 0.07 | 1.24 ± 0.07 |
| HRR_H_F_SAMECENTER | 11253.9 ± 611.7 | 11360.6 ± 538.6 | 10092.2 ± 503.0 | 9366.2 ± 193.9 | 9020.5 ± 145.3 | 8877.3 ± 280.8 | 0.99 ± 0.07 | 1.12 ± 0.08 | 1.20 ± 0.07 | 1.25 ± 0.07 | 1.27 ± 0.08 |
| HRR_I_D_SAMECENTER | 9796.4 ± 72.1 | 9500.0 ± 128.5 | 8040.6 ± 195.9 | 7409.9 ± 71.0 | 7189.5 ± 193.7 | 7190.8 ± 194.2 | 1.03 ± 0.02 | 1.22 ± 0.03 | 1.32 ± 0.02 | 1.36 ± 0.04 | 1.36 ± 0.04 |
| HRR_J_P_SAMECENTER | 6617.9 ± 166.1 | 7025.9 ± 51.0 | 5555.5 ± 32.9 | 4859.5 ± 30.7 | 4622.5 ± 200.7 | 4639.9 ± 282.9 | 0.94 ± 0.02 | 1.19 ± 0.03 | 1.36 ± 0.04 | 1.43 ± 0.07 | 1.43 ± 0.09 |
| HRR_P_J_SAMECENTER | 7173.3 ± 425.4 | 7347.2 ± 66.9 | 5259.4 ± 182.0 | 4876.4 ± 55.8 | 4609.8 ± 104.0 | 4624.1 ± 85.3 | 0.98 ± 0.06 | 1.36 ± 0.09 | 1.47 ± 0.09 | 1.56 ± 0.10 | 1.55 ± 0.10 |
| VRR_S_S | 20.5 ± 0.1 | 20.0 ± 0.2 | 21.9 ± 3.5 | 20.0 ± 0.4 | 20.2 ± 0.3 | 19.7 ± 0.4 | 1.02 ± 0.01 | 0.94 ± 0.15 | 1.03 ± 0.02 | 1.02 ± 0.01 | 1.04 ± 0.02 |
| VRR_P_S | 101.4 ± 8.6 | 95.5 ± 6.0 | 95.6 ± 9.7 | 93.8 ± 7.2 | 98.8 ± 8.2 | 94.0 ± 6.2 | 1.06 ± 0.11 | 1.06 ± 0.14 | 1.08 ± 0.12 | 1.03 ± 0.12 | 1.08 ± 0.12 |
| VRR_S_P | 107.9 ± 7.8 | 99.8 ± 3.5 | 100.3 ± 3.5 | 98.0 ± 6.7 | 104.4 ± 8.0 | 98.4 ± 6.3 | 1.08 ± 0.09 | 1.08 ± 0.09 | 1.10 ± 0.11 | 1.03 ± 0.11 | 1.10 ± 0.11 |
| VRR_D_S | 131.4 ± 13.6 | 136.0 ± 12.8 | 137.4 ± 14.1 | 136.5 ± 15.8 | 146.5 ± 13.9 | 127.9 ± 13.4 | 0.97 ± 0.14 | 0.96 ± 0.14 | 0.96 ± 0.15 | 0.90 ± 0.13 | 1.03 ± 0.15 |
| VRR_P_P | 185.7 ± 0.8 | 157.8 ± 16.0 | 151.6 ± 7.4 | 146.0 ± 1.5 | 202.8 ± 0.4 | 149.5 ± 1.0 | 1.18 ± 0.12 | 1.22 ± 0.06 | 1.27 ± 0.01 | 0.92 ± 0.00 | 1.24 ± 0.01 |
| VRR_S_D | 128.3 ± 15.7 | 126.7 ± 16.6 | 126.4 ± 15.5 | 125.4 ± 16.1 | 141.6 ± 15.3 | 127.0 ± 16.5 | 1.01 ± 0.18 | 1.02 ± 0.18 | 1.02 ± 0.18 | 0.91 ± 0.15 | 1.01 ± 0.18 |
| VRR_D_P | 795.5 ± 248.1 | 399.5 ± 25.8 | 385.2 ± 21.9 | 380.2 ± 26.9 | 435.2 ± 51.6 | 389.3 ± 28.5 | 1.99 ± 0.63 | 2.07 ± 0.65 | 2.09 ± 0.67 | 1.83 ± 0.61 | 2.04 ± 0.65 |
| VRR_F_S | 305.2 ± 13.7 | 308.3 ± 13.6 | 269.0 ± 16.6 | 267.1 ± 16.4 | 274.1 ± 17.2 | 268.2 ± 12.5 | 0.99 ± 0.06 | 1.13 ± 0.09 | 1.14 ± 0.09 | 1.11 ± 0.09 | 1.14 ± 0.07 |
| VRR_P_D | 723.1 ± 34.3 | 406.6 ± 5.0 | 410.6 ± 6.9 | 407.8 ± 6.4 | 438.5 ± 12.3 | 413.4 ± 29.6 | 1.78 ± 0.09 | 1.76 ± 0.09 | 1.77 ± 0.09 | 1.65 ± 0.09 | 1.75 ± 0.15 |
| VRR_S_F | 303.9 ± 15.4 | 306.4 ± 15.5 | 267.1 ± 19.1 | 264.5 ± 18.2 | 271.3 ± 19.5 | 264.9 ± 16.4 | 0.99 ± 0.07 | 1.14 ± 0.10 | 1.15 ± 0.10 | 1.12 ± 0.10 | 1.15 ± 0.09 |
| VRR_D_D | 2941.6 ± 364.6 | 1714.0 ± 131.5 | 1444.2 ± 68.9 | 1133.2 ± 35.3 | 1107.9 ± 52.1 | 1122.3 ± 40.2 | 1.72 ± 0.25 | 2.04 ± 0.27 | 2.60 ± 0.33 | 2.66 ± 0.35 | 2.62 ± 0.34 |
| VRR_F_P | 2641.6 ± 104.1 | 953.3 ± 34.6 | 964.6 ± 46.9 | 789.1 ± 18.5 | 774.1 ± 20.1 | 782.8 ± 8.5 | 2.77 ± 0.15 | 2.74 ± 0.17 | 3.35 ± 0.15 | 3.41 ± 0.16 | 3.37 ± 0.14 |
| VRR_G_S | 745.1 ± 16.0 | 672.1 ± 1.0 | 510.1 ± 3.7 | 521.3 ± 11.0 | 519.2 ± 3.0 | 510.1 ± 4.5 | 1.11 ± 0.02 | 1.46 ± 0.03 | 1.43 ± 0.04 | 1.44 ± 0.03 | 1.46 ± 0.03 |
| VRR_P_F | 2134.6 ± 528.7 | 1070.7 ± 70.5 | 957.2 ± 76.3 | 991.4 ± 108.2 | 1006.3 ± 127.7 | 1015.9 ± 133.2 | 1.99 ± 0.51 | 2.23 ± 0.58 | 2.15 ± 0.58 | 2.12 ± 0.59 | 2.10 ± 0.59 |
| VRR_S_G | 774.1 ± 32.2 | 669.2 ± 26.1 | 541.4 ± 26.6 | 539.5 ± 34.1 | 534.1 ± 31.1 | 521.1 ± 6.9 | 1.16 ± 0.07 | 1.43 ± 0.09 | 1.43 ± 0.11 | 1.45 ± 0.10 | 1.49 ± 0.06 |
| VRR_D_F | 6538.3 ± 369.4 | 4747.6 ± 272.0 | 4059.9 ± 276.6 | 3595.4 ± 55.1 | 3713.0 ± 57.9 | 3726.9 ± 37.9 | 1.38 ± 0.11 | 1.61 ± 0.14 | 1.82 ± 0.11 | 1.76 ± 0.10 | 1.75 ± 0.10 |
| VRR_F_D | 7868.8 ± 123.1 | 4283.8 ± 122.7 | 3384.5 ± 221.8 | 2708.0 ± 188.2 | 2826.9 ± 195.5 | 2802.6 ± 211.3 | 1.84 ± 0.06 | 2.32 ± 0.16 | 2.91 ± 0.21 | 2.78 ± 0.20 | 2.81 ± 0.22 |
| VRR_G_P | 5279.7 ± 359.6 | 2505.1 ± 99.0 | 2106.3 ± 75.5 | 1457.3 ± 6.4 | 1490.6 ± 7.0 | 1484.2 ± 8.4 | 2.11 ± 0.17 | 2.51 ± 0.19 | 3.62 ± 0.25 | 3.54 ± 0.24 | 3.56 ± 0.24 |
| VRR_H_S | 1600.8 ± 152.0 | 1327.1 ± 15.3 | 948.4 ± 8.4 | 938.7 ± 4.6 | 961.7 ± 8.3 | 947.8 ± 5.5 | 1.21 ± 0.12 | 1.69 ± 0.16 | 1.71 ± 0.16 | 1.66 ± 0.16 | 1.69 ± 0.16 |
| VRR_P_G | 4365.9 ± 63.7 | 2531.7 ± 55.2 | 2236.3 ± 133.2 | 2078.7 ± 69.0 | 2145.6 ± 96.6 | 2163.3 ± 124.6 | 1.72 ± 0.05 | 1.95 ± 0.12 | 2.10 ± 0.08 | 2.03 ± 0.10 | 2.02 ± 0.12 |
| VRR_S_H | 1589.7 ± 107.0 | 1386.3 ± 79.9 | 956.2 ± 11.9 | 940.6 ± 15.7 | 977.2 ± 2.2 | 960.9 ± 16.7 | 1.15 ± 0.10 | 1.66 ± 0.11 | 1.69 ± 0.12 | 1.63 ± 0.11 | 1.65 ± 0.11 |
| VRR_D_G | 11765.8 ± 1089.0 | 8521.1 ± 364.2 | 7989.8 ± 560.3 | 7484.6 ± 222.6 | 7414.1 ± 451.4 | 7376.0 ± 459.3 | 1.38 ± 0.14 | 1.47 ± 0.17 | 1.57 ± 0.15 | 1.59 ± 0.18 | 1.60 ± 0.18 |
| VRR_F_F | 15947.8 ± 231.7 | 10979.8 ± 708.4 | 8327.4 ± 83.6 | 6361.4 ± 324.5 | 6557.0 ± 69.9 | 6584.1 ± 63.5 | 1.45 ± 0.10 | 1.92 ± 0.03 | 2.51 ± 0.13 | 2.43 ± 0.04 | 2.42 ± 0.04 |
| VRR_G_D | 16632.8 ± 2068.7 | 8083.6 ± 112.1 | 6553.5 ± 145.0 | 4923.4 ± 40.1 | 4938.3 ± 304.4 | 4947.8 ± 317.0 | 2.06 ± 0.26 | 2.54 ± 0.32 | 3.38 ± 0.42 | 3.37 ± 0.47 | 3.36 ± 0.47 |
| VRR_H_P | 9903.7 ± 440.0 | 4707.7 ± 48.4 | 4143.6 ± 157.3 | 2924.1 ± 148.6 | 3054.2 ± 120.7 | 3052.7 ± 128.6 | 2.10 ± 0.10 | 2.39 ± 0.14 | 3.39 ± 0.23 | 3.24 ± 0.19 | 3.24 ± 0.20 |
| VRR_I_S | 2645.1 ± 119.1 | 2310.4 ± 73.9 | 1504.6 ± 23.2 | 1500.5 ± 7.9 | 1505.3 ± 12.1 | 1515.6 ± 4.8 | 1.14 ± 0.06 | 1.76 ± 0.08 | 1.76 ± 0.08 | 1.76 ± 0.08 | 1.75 ± 0.08 |
| VRR_P_H | 6917.4 ± 1038.8 | 4667.1 ± 285.2 | 4137.0 ± 68.7 | 3394.7 ± 203.6 | 3478.4 ± 304.7 | 3472.3 ± 300.1 | 1.48 ± 0.24 | 1.67 ± 0.25 | 2.04 ± 0.33 | 1.99 ± 0.35 | 1.99 ± 0.35 |
| VRR_S_I | 2784.4 ± 45.9 | 2417.0 ± 24.5 | 1517.1 ± 18.1 | 1525.1 ± 12.0 | 1520.0 ± 14.0 | 1526.0 ± 3.3 | 1.15 ± 0.02 | 1.84 ± 0.04 | 1.83 ± 0.03 | 1.83 ± 0.03 | 1.82 ± 0.03 |
| VRR_D_H | 23405.0 ± 149.4 | 15564.0 ± 380.9 | 14636.0 ± 890.4 | 10865.4 ± 383.6 | 11793.9 ± 157.0 | 11833.6 ± 130.3 | 1.50 ± 0.04 | 1.60 ± 0.10 | 2.15 ± 0.08 | 1.98 ± 0.03 | 1.98 ± 0.03 |
| VRR_F_G | 30961.8 ± 10.6 | 25064.0 ± 780.8 | 16246.2 ± 956.1 | 10726.8 ± 133.5 | 11607.8 ± 613.7 | 11556.9 ± 656.2 | 1.24 ± 0.04 | 1.91 ± 0.11 | 2.89 ± 0.04 | 2.67 ± 0.14 | 2.68 ± 0.15 |
| VRR_G_F | 35016.6 ± 218.5 | 19939.3 ± 994.5 | 14493.7 ± 733.6 | 9945.0 ± 336.9 | 9591.0 ± 1004.9 | 9498.8 ± 931.1 | 1.76 ± 0.09 | 2.42 ± 0.12 | 3.52 ± 0.12 | 3.65 ± 0.38 | 3.69 ± 0.36 |
| VRR_H_D | 32797.4 ± 178.7 | 12837.3 ± 108.0 | 10046.6 ± 153.5 | 7334.8 ± 192.1 | 7175.9 ± 110.9 | 7196.5 ± 131.9 | 2.55 ± 0.03 | 3.26 ± 0.05 | 4.47 ± 0.12 | 4.57 ± 0.07 | 4.56 ± 0.09 |
| VRR_I_P | 20017.3 ± 100.6 | 7375.7 ± 239.9 | 7223.4 ± 169.7 | 4399.6 ± 40.5 | 4376.2 ± 75.1 | 4576.7 ± 391.0 | 2.71 ± 0.09 | 2.77 ± 0.07 | 4.55 ± 0.05 | 4.57 ± 0.08 | 4.37 ± 0.37 |
| VRR_J_S | 4644.4 ± 46.5 | 4228.0 ± 131.9 | 3099.6 ± 104.7 | 2454.7 ± 29.3 | 2482.2 ± 19.8 | 2470.1 ± 44.2 | 1.10 ± 0.04 | 1.50 ± 0.05 | 1.89 ± 0.03 | 1.87 ± 0.02 | 1.88 ± 0.04 |
| VRR_P_I | 11817.0 ± 602.7 | 7566.8 ± 319.3 | 7071.2 ± 175.4 | 5373.5 ± 249.2 | 5461.7 ± 102.1 | 5773.2 ± 530.8 | 1.56 ± 0.10 | 1.67 ± 0.09 | 2.20 ± 0.15 | 2.16 ± 0.12 | 2.05 ± 0.22 |
| VRR_S_J | 4627.6 ± 21.3 | 4088.1 ± 113.5 | 2908.6 ± 42.8 | 2411.3 ± 7.3 | 2424.0 ± 27.1 | 2414.6 ± 9.2 | 1.13 ± 0.03 | 1.59 ± 0.02 | 1.92 ± 0.01 | 1.91 ± 0.02 | 1.92 ± 0.01 |
| VRR_D_I | 37710.3 ± 240.7 | 22722.0 ± 357.5 | 22556.1 ± 879.9 | 15906.4 ± 286.8 | 15980.1 ± 201.2 | 15934.9 ± 157.5 | 1.66 ± 0.03 | 1.67 ± 0.07 | 2.37 ± 0.05 | 2.36 ± 0.03 | 2.37 ± 0.03 |
| VRR_F_H | 59208.5 ± 8124.5 | 39657.2 ± 1476.5 | 25504.0 ± 1074.6 | 19595.9 ± 1658.6 | 18989.9 ± 904.9 | 19240.5 ± 457.2 | 1.49 ± 0.21 | 2.32 ± 0.33 | 3.02 ± 0.49 | 3.12 ± 0.45 | 3.08 ± 0.43 |
| VRR_G_G | 65759.3 ± 668.3 | 44911.3 ± 1283.3 | 24680.4 ± 1589.1 | 15740.4 ± 282.3 | 15519.3 ± 385.7 | 15857.5 ± 431.4 | 1.46 ± 0.04 | 2.66 ± 0.17 | 4.18 ± 0.09 | 4.24 ± 0.11 | 4.15 ± 0.12 |
| VRR_H_F | 69389.7 ± 146.8 | 39223.7 ± 8902.8 | 22432.1 ± 275.1 | 13812.8 ± 229.3 | 13634.7 ± 379.0 | 13633.1 ± 313.2 | 1.77 ± 0.40 | 3.09 ± 0.04 | 5.02 ± 0.08 | 5.09 ± 0.14 | 5.09 ± 0.12 |
| VRR_I_D | 57337.0 ± 635.0 | 20273.1 ± 408.0 | 15865.5 ± 607.4 | 10133.8 ± 497.6 | 9721.9 ± 332.4 | 9818.4 ± 444.0 | 2.83 ± 0.06 | 3.61 ± 0.14 | 5.66 ± 0.28 | 5.90 ± 0.21 | 5.84 ± 0.27 |
| VRR_J_P | 35779.0 ± 6921.7 | 11475.0 ± 402.8 | 10049.5 ± 550.6 | 6448.0 ± 359.6 | 6556.7 ± 329.0 | 6560.0 ± 359.3 | 3.12 ± 0.61 | 3.56 ± 0.72 | 5.55 ± 1.12 | 5.46 ± 1.09 | 5.45 ± 1.10 |
| VRR_K_S | 7258.1 ± 376.4 | 7203.6 ± 347.4 | 4525.2 ± 46.5 | 3698.4 ± 111.3 | 3768.7 ± 96.7 | 3776.9 ± 129.3 | 1.01 ± 0.07 | 1.60 ± 0.08 | 1.96 ± 0.12 | 1.93 ± 0.11 | 1.92 ± 0.12 |
| VRR_P_J | 20959.4 ± 244.5 | 12178.8 ± 564.1 | 10587.9 ± 85.1 | 8395.1 ± 87.1 | 8695.6 ± 443.3 | 8667.7 ± 459.3 | 1.72 ± 0.08 | 1.98 ± 0.03 | 2.50 ± 0.04 | 2.41 ± 0.13 | 2.42 ± 0.13 |
| VRR_S_K | 7069.0 ± 595.5 | 6933.8 ± 194.8 | 4410.2 ± 152.6 | 3660.4 ± 142.2 | 3706.9 ± 90.8 | 3815.4 ± 268.5 | 1.02 ± 0.09 | 1.60 ± 0.15 | 1.93 ± 0.18 | 1.91 ± 0.17 | 1.85 ± 0.20 |
| VRR_S_S_SAMECENTER | 21.4 ± 1.2 | 21.1 ± 0.6 | 20.9 ± 0.2 | 21.0 ± 0.5 | 21.0 ± 0.6 | 21.2 ± 0.6 | 1.02 ± 0.06 | 1.03 ± 0.06 | 1.02 ± 0.06 | 1.02 ± 0.06 | 1.01 ± 0.06 |
| VRR_P_S_SAMECENTER | 93.6 ± 17.6 | 85.8 ± 9.6 | 84.4 ± 8.6 | 84.2 ± 8.7 | 84.3 ± 8.6 | 83.9 ± 8.3 | 1.09 ± 0.24 | 1.11 ± 0.24 | 1.11 ± 0.24 | 1.11 ± 0.24 | 1.12 ± 0.24 |
| VRR_S_P_SAMECENTER | 87.7 ± 9.6 | 85.2 ± 9.8 | 84.9 ± 9.5 | 84.4 ± 9.4 | 84.6 ± 9.0 | 85.6 ± 9.3 | 1.03 ± 0.16 | 1.03 ± 0.16 | 1.04 ± 0.16 | 1.04 ± 0.16 | 1.02 ± 0.16 |
| VRR_D_S_SAMECENTER | 141.3 ± 2.8 | 144.2 ± 12.2 | 136.8 ± 9.5 | 135.8 ± 9.2 | 139.5 ± 9.5 | 135.3 ± 9.0 | 0.98 ± 0.09 | 1.03 ± 0.07 | 1.04 ± 0.07 | 1.01 ± 0.07 | 1.04 ± 0.07 |
| VRR_P_P_SAMECENTER | 161.5 ± 12.6 | 161.4 ± 14.0 | 163.9 ± 13.8 | 160.9 ± 11.8 | 190.9 ± 9.1 | 161.7 ± 12.6 | 1.00 ± 0.12 | 0.99 ± 0.11 | 1.00 ± 0.11 | 0.85 ± 0.08 | 1.00 ± 0.11 |
| VRR_S_D_SAMECENTER | 129.1 ± 12.5 | 134.4 ± 12.1 | 127.3 ± 12.9 | 126.7 ± 13.2 | 130.8 ± 13.3 | 125.4 ± 14.7 | 0.96 ± 0.13 | 1.01 ± 0.14 | 1.02 ± 0.15 | 0.99 ± 0.14 | 1.03 ± 0.16 |
| VRR_D_P_SAMECENTER | 264.5 ± 24.4 | 261.9 ± 13.7 | 265.5 ± 15.6 | 263.1 ± 17.0 | 332.3 ± 40.5 | 270.5 ± 14.6 | 1.01 ± 0.11 | 1.00 ± 0.11 | 1.01 ± 0.11 | 0.80 ± 0.12 | 0.98 ± 0.10 |
| VRR_F_S_SAMECENTER | 249.1 ± 22.0 | 229.0 ± 2.8 | 227.4 ± 4.5 | 225.5 ± 0.3 | 239.6 ± 9.9 | 228.3 ± 2.8 | 1.09 ± 0.10 | 1.10 ± 0.10 | 1.10 ± 0.10 | 1.04 ± 0.10 | 1.09 ± 0.10 |
| VRR_P_D_SAMECENTER | 286.6 ± 56.1 | 275.6 ± 36.7 | 266.1 ± 14.4 | 272.7 ± 21.2 | 353.8 ± 58.1 | 278.4 ± 21.1 | 1.04 ± 0.25 | 1.08 ± 0.22 | 1.05 ± 0.22 | 0.81 ± 0.21 | 1.03 ± 0.22 |
| VRR_S_F_SAMECENTER | 248.3 ± 19.1 | 226.6 ± 11.4 | 223.4 ± 16.9 | 222.0 ± 20.7 | 227.5 ± 12.9 | 218.1 ± 20.9 | 1.10 ± 0.10 | 1.11 ± 0.12 | 1.12 ± 0.14 | 1.09 ± 0.10 | 1.14 ± 0.14 |
| VRR_D_D_SAMECENTER | 659.1 ± 21.6 | 629.2 ± 30.7 | 631.7 ± 41.0 | 628.2 ± 37.2 | 681.4 ± 20.8 | 628.3 ± 37.4 | 1.05 ± 0.06 | 1.04 ± 0.08 | 1.05 ± 0.07 | 0.97 ± 0.04 | 1.05 ± 0.07 |
| VRR_F_P_SAMECENTER | 536.2 ± 90.0 | 528.9 ± 78.4 | 531.8 ± 67.4 | 533.7 ± 65.6 | 568.6 ± 58.3 | 518.6 ± 66.4 | 1.01 ± 0.23 | 1.01 ± 0.21 | 1.00 ± 0.21 | 0.94 ± 0.19 | 1.03 ± 0.22 |
| VRR_G_S_SAMECENTER | 264.2 ± 40.1 | 277.0 ± 41.8 | 278.4 ± 52.6 | 265.4 ± 36.0 | 369.6 ± 39.7 | 262.5 ± 35.2 | 0.95 ± 0.20 | 0.95 ± 0.23 | 1.00 ± 0.20 | 0.71 ± 0.13 | 1.01 ± 0.20 |
| VRR_P_F_SAMECENTER | 481.1 ± 7.9 | 500.5 ± 16.1 | 495.8 ± 23.3 | 496.8 ± 27.7 | 545.7 ± 28.0 | 492.9 ± 13.2 | 0.96 ± 0.03 | 0.97 ± 0.05 | 0.97 ± 0.06 | 0.88 ± 0.05 | 0.98 ± 0.03 |
| VRR_S_G_SAMECENTER | 256.5 ± 21.3 | 263.7 ± 2.5 | 268.4 ± 21.6 | 250.3 ± 8.0 | 351.6 ± 35.0 | 246.5 ± 8.1 | 0.97 ± 0.08 | 0.96 ± 0.11 | 1.03 ± 0.09 | 0.73 ± 0.09 | 1.04 ± 0.09 |
| VRR_D_F_SAMECENTER | 1973.4 ± 28.1 | 2022.8 ± 25.6 | 1994.2 ± 6.2 | 1974.9 ± 56.7 | 1981.2 ± 69.5 | 1961.0 ± 73.0 | 0.98 ± 0.02 | 0.99 ± 0.01 | 1.00 ± 0.03 | 1.00 ± 0.04 | 1.01 ± 0.04 |
| VRR_F_D_SAMECENTER | 1954.8 ± 36.0 | 1979.1 ± 11.4 | 1952.4 ± 45.4 | 1942.2 ± 76.3 | 1958.5 ± 79.0 | 1932.6 ± 64.5 | 0.99 ± 0.02 | 1.00 ± 0.03 | 1.01 ± 0.04 | 1.00 ± 0.04 | 1.01 ± 0.04 |
| VRR_G_P_SAMECENTER | 1003.9 ± 64.5 | 1066.0 ± 79.5 | 1023.2 ± 48.0 | 1051.4 ± 84.6 | 1040.2 ± 96.6 | 1034.5 ± 76.2 | 0.94 ± 0.09 | 0.98 ± 0.08 | 0.95 ± 0.10 | 0.97 ± 0.11 | 0.97 ± 0.09 |
| VRR_H_S_SAMECENTER | 471.8 ± 13.5 | 445.8 ± 18.2 | 470.1 ± 34.2 | 453.7 ± 20.0 | 538.0 ± 49.4 | 451.4 ± 12.7 | 1.06 ± 0.05 | 1.00 ± 0.08 | 1.04 ± 0.05 | 0.88 ± 0.08 | 1.05 ± 0.04 |
| VRR_P_G_SAMECENTER | 988.6 ± 72.9 | 1047.5 ± 56.9 | 1011.5 ± 32.2 | 1060.7 ± 95.5 | 1047.2 ± 82.4 | 1055.6 ± 109.3 | 0.94 ± 0.09 | 0.98 ± 0.08 | 0.93 ± 0.11 | 0.94 ± 0.10 | 0.94 ± 0.12 |
| VRR_S_H_SAMECENTER | 479.7 ± 46.5 | 456.5 ± 28.7 | 467.9 ± 43.7 | 459.3 ± 34.2 | 530.2 ± 57.0 | 456.3 ± 40.6 | 1.05 ± 0.12 | 1.03 ± 0.14 | 1.04 ± 0.13 | 0.90 ± 0.13 | 1.05 ± 0.14 |
| VRR_D_G_SAMECENTER | 4728.3 ± 319.2 | 4633.4 ± 352.7 | 4686.8 ± 203.4 | 4566.9 ± 34.1 | 4632.6 ± 20.0 | 4676.3 ± 145.5 | 1.02 ± 0.10 | 1.01 ± 0.08 | 1.04 ± 0.07 | 1.02 ± 0.07 | 1.01 ± 0.08 |
| VRR_F_F_SAMECENTER | 5253.9 ± 221.5 | 5177.8 ± 116.5 | 5313.7 ± 143.5 | 5757.1 ± 34.1 | 5746.8 ± 24.6 | 5736.3 ± 32.1 | 1.01 ± 0.05 | 0.99 ± 0.05 | 0.91 ± 0.04 | 0.91 ± 0.04 | 0.92 ± 0.04 |
| VRR_G_D_SAMECENTER | 4704.2 ± 483.2 | 4686.8 ± 400.3 | 4774.0 ± 292.1 | 4660.1 ± 145.8 | 4646.5 ± 111.3 | 4618.6 ± 93.2 | 1.00 ± 0.13 | 0.99 ± 0.12 | 1.01 ± 0.11 | 1.01 ± 0.11 | 1.02 ± 0.11 |
| VRR_H_P_SAMECENTER | 2602.5 ± 184.7 | 2568.7 ± 123.0 | 2632.7 ± 55.4 | 2301.2 ± 74.3 | 2299.9 ± 66.1 | 2299.0 ± 56.7 | 1.01 ± 0.09 | 0.99 ± 0.07 | 1.13 ± 0.09 | 1.13 ± 0.09 | 1.13 ± 0.09 |
| VRR_I_S_SAMECENTER | 922.0 ± 149.7 | 824.7 ± 66.8 | 799.4 ± 28.8 | 794.1 ± 30.4 | 784.1 ± 34.8 | 803.2 ± 34.6 | 1.12 ± 0.20 | 1.15 ± 0.19 | 1.16 ± 0.19 | 1.18 ± 0.20 | 1.15 ± 0.19 |
| VRR_P_H_SAMECENTER | 2503.4 ± 152.6 | 2749.8 ± 173.0 | 2634.8 ± 209.0 | 2350.2 ± 51.2 | 2347.4 ± 17.4 | 2357.0 ± 12.6 | 0.91 ± 0.08 | 0.95 ± 0.10 | 1.07 ± 0.07 | 1.07 ± 0.07 | 1.06 ± 0.07 |
| VRR_S_I_SAMECENTER | 926.1 ± 49.9 | 822.9 ± 134.7 | 821.4 ± 129.9 | 815.9 ± 79.7 | 814.9 ± 73.1 | 807.5 ± 73.0 | 1.13 ± 0.19 | 1.13 ± 0.19 | 1.14 ± 0.13 | 1.14 ± 0.12 | 1.15 ± 0.12 |
| VRR_D_H_SAMECENTER | 8416.9 ± 150.0 | 8467.3 ± 328.8 | 8336.0 ± 546.9 | 7821.2 ± 207.1 | 7723.1 ± 96.6 | 7719.0 ± 85.6 | 0.99 ± 0.04 | 1.01 ± 0.07 | 1.08 ± 0.03 | 1.09 ± 0.02 | 1.09 ± 0.02 |
| VRR_F_G_SAMECENTER | 10567.0 ± 231.3 | 10341.6 ± 461.7 | 10281.2 ± 490.6 | 9622.0 ± 507.7 | 9617.9 ± 47.3 | 9617.2 ± 101.8 | 1.02 ± 0.05 | 1.03 ± 0.05 | 1.10 ± 0.06 | 1.10 ± 0.02 | 1.10 ± 0.03 |
| VRR_G_F_SAMECENTER | 10208.7 ± 292.6 | 10045.5 ± 130.8 | 10171.9 ± 461.9 | 9153.7 ± 155.9 | 9312.4 ± 290.3 | 9287.2 ± 280.9 | 1.02 ± 0.03 | 1.00 ± 0.05 | 1.12 ± 0.04 | 1.10 ± 0.05 | 1.10 ± 0.05 |
| VRR_H_D_SAMECENTER | 7998.7 ± 41.7 | 8202.5 ± 198.3 | 7911.6 ± 204.5 | 7207.7 ± 635.2 | 7289.3 ± 524.6 | 7270.3 ± 542.2 | 0.98 ± 0.02 | 1.01 ± 0.03 | 1.11 ± 0.10 | 1.10 ± 0.08 | 1.10 ± 0.08 |
| VRR_I_P_SAMECENTER | 4615.4 ± 46.8 | 4649.8 ± 83.7 | 4643.7 ± 36.4 | 3685.7 ± 398.8 | 3841.7 ± 477.0 | 3840.8 ± 477.8 | 0.99 ± 0.02 | 0.99 ± 0.01 | 1.25 ± 0.14 | 1.20 ± 0.15 | 1.20 ± 0.15 |
| VRR_J_S_SAMECENTER | 2049.0 ± 13.8 | 2034.9 ± 67.8 | 2029.5 ± 37.0 | 1706.5 ± 16.7 | 1701.2 ± 10.2 | 1712.4 ± 20.9 | 1.01 ± 0.03 | 1.01 ± 0.02 | 1.20 ± 0.01 | 1.20 ± 0.01 | 1.20 ± 0.02 |
| VRR_P_I_SAMECENTER | 5008.4 ± 426.8 | 4901.8 ± 203.2 | 4686.3 ± 213.4 | 4198.8 ± 187.4 | 4161.6 ± 223.9 | 4141.5 ± 229.0 | 1.02 ± 0.10 | 1.07 ± 0.10 | 1.19 ± 0.11 | 1.20 ± 0.12 | 1.21 ± 0.12 |
| VRR_S_J_SAMECENTER | 1714.0 ± 280.9 | 1721.0 ± 269.3 | 1924.8 ± 101.4 | 1528.0 ± 91.8 | 1425.6 ± 164.2 | 1405.5 ± 170.9 | 1.00 ± 0.23 | 0.89 ± 0.15 | 1.12 ± 0.20 | 1.20 ± 0.24 | 1.22 ± 0.25 |
| VRR_D_I_SAMECENTER | 13727.2 ± 561.3 | 13427.6 ± 563.3 | 13330.1 ± 442.5 | 11813.6 ± 408.0 | 11980.0 ± 317.2 | 11987.7 ± 306.4 | 1.02 ± 0.06 | 1.03 ± 0.05 | 1.16 ± 0.06 | 1.15 ± 0.06 | 1.15 ± 0.06 |
| VRR_F_H_SAMECENTER | 16725.4 ± 290.4 | 17129.3 ± 816.9 | 17023.1 ± 440.2 | 18439.2 ± 162.9 | 18618.2 ± 65.1 | 18556.4 ± 38.7 | 0.98 ± 0.05 | 0.98 ± 0.03 | 0.91 ± 0.02 | 0.90 ± 0.02 | 0.90 ± 0.02 |
| VRR_G_G_SAMECENTER | 18803.2 ± 632.4 | 18277.9 ± 241.3 | 18537.6 ± 456.0 | 17709.1 ± 582.8 | 17233.9 ± 503.0 | 17140.4 ± 280.3 | 1.03 ± 0.04 | 1.01 ± 0.04 | 1.06 ± 0.05 | 1.09 ± 0.05 | 1.10 ± 0.04 |
| VRR_H_F_SAMECENTER | 16758.2 ± 390.4 | 16932.5 ± 510.2 | 17041.8 ± 159.4 | 15269.4 ± 344.2 | 15188.4 ± 320.2 | 15171.5 ± 250.2 | 0.99 ± 0.04 | 0.98 ± 0.02 | 1.10 ± 0.04 | 1.10 ± 0.03 | 1.10 ± 0.03 |
| VRR_I_D_SAMECENTER | 13172.7 ± 443.3 | 13216.5 ± 157.9 | 13043.9 ± 156.7 | 10928.5 ± 329.9 | 11394.8 ± 159.4 | 11264.7 ± 229.7 | 1.00 ± 0.04 | 1.01 ± 0.04 | 1.21 ± 0.05 | 1.16 ± 0.04 | 1.17 ± 0.05 |
| VRR_J_P_SAMECENTER | 8130.8 ± 472.8 | 8466.6 ± 668.0 | 8049.6 ± 99.6 | 6364.0 ± 81.9 | 6377.0 ± 24.4 | 6407.7 ± 50.7 | 0.96 ± 0.09 | 1.01 ± 0.06 | 1.28 ± 0.08 | 1.28 ± 0.07 | 1.27 ± 0.07 |
| VRR_K_S_SAMECENTER | 3711.2 ± 364.8 | 4021.1 ± 240.0 | 2753.6 ± 89.7 | 2069.1 ± 142.5 | 2049.9 ± 153.8 | 2023.1 ± 140.2 | 0.92 ± 0.11 | 1.35 ± 0.14 | 1.79 ± 0.22 | 1.81 ± 0.22 | 1.83 ± 0.22 |
| VRR_P_J_SAMECENTER | 8524.0 ± 266.8 | 8000.3 ± 267.7 | 8126.2 ± 53.5 | 6322.8 ± 89.5 | 6435.3 ± 115.4 | 6398.4 ± 141.5 | 1.07 ± 0.05 | 1.05 ± 0.03 | 1.35 ± 0.05 | 1.32 ± 0.05 | 1.33 ± 0.05 |
| VRR_S_K_SAMECENTER | 3807.8 ± 323.3 | 3978.9 ± 183.2 | 2642.3 ± 146.4 | 2037.8 ± 80.4 | 2006.4 ± 96.5 | 1987.9 ± 74.6 | 0.96 ± 0.09 | 1.44 ± 0.15 | 1.87 ± 0.17 | 1.90 ± 0.19 | 1.92 ± 0.18 |

### Per kernel: double, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 2193.5 ± 110.7 | 2252.5 ± 78.8 | 2311.2 ± 133.5 | 2315.7 ± 98.0 | 1935.2 ± 107.6 | 2096.5 ± 323.3 | 0.97 ± 0.06 | 0.95 ± 0.07 | 0.95 ± 0.06 | 1.13 ± 0.09 | 1.05 ± 0.17 |
| HRR_D_P | 3392.7 ± 162.7 | 3573.9 ± 204.6 | 3497.2 ± 399.3 | 3519.5 ± 94.7 | 3250.3 ± 57.0 | 2947.9 ± 267.9 | 0.95 ± 0.07 | 0.97 ± 0.12 | 0.96 ± 0.05 | 1.04 ± 0.05 | 1.15 ± 0.12 |
| HRR_P_D | 3274.9 ± 80.5 | 3611.2 ± 348.1 | 3508.7 ± 194.8 | 3308.4 ± 230.8 | 3094.6 ± 143.5 | 2964.0 ± 344.5 | 0.91 ± 0.09 | 0.93 ± 0.06 | 0.99 ± 0.07 | 1.06 ± 0.06 | 1.10 ± 0.13 |
| HRR_D_D | 11280.8 ± 406.3 | 7778.8 ± 477.0 | 6821.3 ± 363.9 | 6134.0 ± 301.4 | 5460.1 ± 86.9 | 5387.7 ± 126.7 | 1.45 ± 0.10 | 1.65 ± 0.11 | 1.84 ± 0.11 | 2.07 ± 0.08 | 2.09 ± 0.09 |
| HRR_F_P | 9261.1 ± 459.2 | 6308.4 ± 247.5 | 5321.5 ± 316.9 | 5189.2 ± 225.5 | 4485.1 ± 303.8 | 4602.3 ± 247.3 | 1.47 ± 0.09 | 1.74 ± 0.13 | 1.78 ± 0.12 | 2.06 ± 0.17 | 2.01 ± 0.15 |
| HRR_P_F | 9152.7 ± 836.8 | 6196.6 ± 79.0 | 5220.5 ± 65.0 | 5178.9 ± 165.5 | 4592.2 ± 232.1 | 4696.9 ± 128.9 | 1.48 ± 0.14 | 1.75 ± 0.16 | 1.77 ± 0.17 | 1.99 ± 0.21 | 1.95 ± 0.19 |
| HRR_D_F | 23903.5 ± 4022.0 | 20426.7 ± 320.0 | 15049.9 ± 2543.3 | 14204.6 ± 391.6 | 9611.1 ± 329.5 | 9385.1 ± 177.0 | 1.17 ± 0.20 | 1.59 ± 0.38 | 1.68 ± 0.29 | 2.49 ± 0.43 | 2.55 ± 0.43 |
| HRR_F_D | 26135.6 ± 725.1 | 20641.3 ± 642.9 | 14943.0 ± 807.3 | 14267.5 ± 679.7 | 9201.5 ± 523.4 | 9314.2 ± 271.3 | 1.27 ± 0.05 | 1.75 ± 0.11 | 1.83 ± 0.10 | 2.84 ± 0.18 | 2.81 ± 0.11 |
| HRR_G_P | 16995.6 ± 395.7 | 15624.1 ± 215.6 | 12048.7 ± 154.4 | 10172.0 ± 633.8 | 7752.1 ± 372.6 | 7533.7 ± 78.0 | 1.09 ± 0.03 | 1.41 ± 0.04 | 1.67 ± 0.11 | 2.19 ± 0.12 | 2.26 ± 0.06 |
| HRR_P_G | 17705.3 ± 1256.7 | 14575.8 ± 511.1 | 12621.0 ± 325.6 | 10960.4 ± 365.7 | 7974.4 ± 115.5 | 7979.3 ± 96.3 | 1.21 ± 0.10 | 1.40 ± 0.11 | 1.62 ± 0.13 | 2.22 ± 0.16 | 2.22 ± 0.16 |
| HRR_D_G | 38175.6 ± 5357.7 | 31440.7 ± 298.2 | 29876.4 ± 484.6 | 25300.0 ± 288.5 | 15676.4 ± 227.9 | 15416.5 ± 178.9 | 1.21 ± 0.17 | 1.28 ± 0.18 | 1.51 ± 0.21 | 2.44 ± 0.34 | 2.48 ± 0.35 |
| HRR_F_F | 45026.1 ± 1347.7 | 36144.9 ± 434.1 | 32707.3 ± 589.3 | 29829.4 ± 1493.9 | 22506.6 ± 1513.3 | 20917.9 ± 679.4 | 1.25 ± 0.04 | 1.38 ± 0.05 | 1.51 ± 0.09 | 2.00 ± 0.15 | 2.15 ± 0.10 |
| HRR_G_D | 39390.3 ± 598.6 | 32595.5 ± 225.8 | 29514.4 ± 652.1 | 24848.4 ± 488.9 | 15878.5 ± 269.9 | 15609.6 ± 122.4 | 1.21 ± 0.02 | 1.33 ± 0.04 | 1.59 ± 0.04 | 2.48 ± 0.06 | 2.52 ± 0.04 |
| HRR_H_P | 34679.3 ± 4141.8 | 31495.9 ± 679.7 | 25141.1 ± 643.2 | 20704.5 ± 1114.5 | 12196.8 ± 28.1 | 12324.4 ± 63.0 | 1.10 ± 0.13 | 1.38 ± 0.17 | 1.67 ± 0.22 | 2.84 ± 0.34 | 2.81 ± 0.34 |
| HRR_P_H | 35334.4 ± 996.5 | 29584.3 ± 2988.9 | 25566.3 ± 530.4 | 20904.6 ± 627.8 | 13353.6 ± 492.3 | 13502.4 ± 826.6 | 1.19 ± 0.13 | 1.38 ± 0.05 | 1.69 ± 0.07 | 2.65 ± 0.12 | 2.62 ± 0.18 |
| HRR_D_H | 58021.7 ± 9830.4 | 53533.4 ± 3474.3 | 43177.0 ± 1282.8 | 38165.3 ± 2887.1 | 26862.1 ± 954.6 | 26505.3 ± 1303.7 | 1.08 ± 0.20 | 1.34 ± 0.23 | 1.52 ± 0.28 | 2.16 ± 0.37 | 2.19 ± 0.39 |
| HRR_F_G | 72653.7 ± 1240.5 | 55509.3 ± 2586.0 | 48048.7 ± 1099.3 | 44965.4 ± 13.1 | 28056.2 ± 692.6 | 27825.8 ± 397.1 | 1.31 ± 0.06 | 1.51 ± 0.04 | 1.62 ± 0.03 | 2.59 ± 0.08 | 2.61 ± 0.06 |
| HRR_G_F | 70602.5 ± 6238.7 | 57016.7 ± 2777.9 | 48362.6 ± 1448.5 | 50566.3 ± 1573.2 | 33005.7 ± 2601.5 | 34771.5 ± 3697.8 | 1.24 ± 0.12 | 1.46 ± 0.14 | 1.40 ± 0.13 | 2.14 ± 0.25 | 2.03 ± 0.28 |
| HRR_H_D | 65358.9 ± 3724.5 | 52060.5 ± 5133.0 | 45347.3 ± 4500.3 | 38917.0 ± 2027.3 | 28102.1 ± 995.2 | 28163.8 ± 2404.8 | 1.26 ± 0.14 | 1.44 ± 0.16 | 1.68 ± 0.13 | 2.33 ± 0.16 | 2.32 ± 0.24 |
| HRR_I_P | 47935.9 ± 1140.9 | 44360.9 ± 282.9 | 32532.2 ± 687.6 | 29722.1 ± 1505.0 | 20662.5 ± 161.5 | 19684.9 ± 885.6 | 1.08 ± 0.03 | 1.47 ± 0.05 | 1.61 ± 0.09 | 2.32 ± 0.06 | 2.44 ± 0.12 |
| HRR_P_I | 49443.2 ± 1288.4 | 45825.8 ± 823.9 | 34628.8 ± 365.0 | 29541.2 ± 1529.8 | 20699.5 ± 388.9 | 20412.2 ± 513.3 | 1.08 ± 0.03 | 1.43 ± 0.04 | 1.67 ± 0.10 | 2.39 ± 0.08 | 2.42 ± 0.09 |
| HRR_D_I | 90169.6 ± 2272.2 | 79843.2 ± 1710.5 | 58196.5 ± 1090.7 | 55807.9 ± 906.0 | 39104.1 ± 414.1 | 37183.1 ± 1015.3 | 1.13 ± 0.04 | 1.55 ± 0.05 | 1.62 ± 0.05 | 2.31 ± 0.06 | 2.43 ± 0.09 |
| HRR_F_H | 104611.7 ± 10865.0 | 86576.3 ± 4087.2 | 72421.4 ± 1945.1 | 64566.4 ± 2247.0 | 37970.4 ± 314.0 | 37766.7 ± 383.8 | 1.21 ± 0.14 | 1.44 ± 0.15 | 1.62 ± 0.18 | 2.76 ± 0.29 | 2.77 ± 0.29 |
| HRR_G_G | 112399.6 ± 8949.0 | 87708.3 ± 1955.3 | 69831.2 ± 4870.8 | 69092.4 ± 3417.3 | 41647.5 ± 1395.6 | 41593.4 ± 509.1 | 1.28 ± 0.11 | 1.61 ± 0.17 | 1.63 ± 0.15 | 2.70 ± 0.23 | 2.70 ± 0.22 |
| HRR_H_F | 107274.7 ± 8912.4 | 89155.6 ± 4750.9 | 68385.7 ± 3957.1 | 66750.5 ± 5180.6 | 38463.8 ± 449.8 | 39350.5 ± 1088.9 | 1.20 ± 0.12 | 1.57 ± 0.16 | 1.61 ± 0.18 | 2.79 ± 0.23 | 2.73 ± 0.24 |
| HRR_I_D | 90297.0 ± 7894.8 | 80580.9 ± 1153.8 | 58838.8 ± 1231.7 | 56206.5 ± 2250.4 | 38751.1 ± 2311.0 | 42130.1 ± 629.7 | 1.12 ± 0.10 | 1.53 ± 0.14 | 1.61 ± 0.15 | 2.33 ± 0.25 | 2.14 ± 0.19 |
| HRR_J_P | 73644.3 ± 5820.6 | 62341.5 ± 2772.9 | 49348.9 ± 679.6 | 43011.0 ± 974.9 | 34709.3 ± 1123.2 | 34792.7 ± 1826.4 | 1.18 ± 0.11 | 1.49 ± 0.12 | 1.71 ± 0.14 | 2.12 ± 0.18 | 2.12 ± 0.20 |
| HRR_P_J | 77706.9 ± 2112.4 | 62845.3 ± 2225.5 | 50440.2 ± 866.1 | 44601.6 ± 1160.9 | 35440.1 ± 3095.2 | 34910.8 ± 1667.1 | 1.24 ± 0.06 | 1.54 ± 0.05 | 1.74 ± 0.07 | 2.19 ± 0.20 | 2.23 ± 0.12 |
| HRR_P_P_SAMECENTER | 1876.9 ± 89.6 | 1775.5 ± 88.0 | 1673.7 ± 23.2 | 1722.4 ± 74.1 | 2136.0 ± 39.4 | 2196.5 ± 55.6 | 1.06 ± 0.07 | 1.12 ± 0.06 | 1.09 ± 0.07 | 0.88 ± 0.04 | 0.85 ± 0.05 |
| HRR_D_P_SAMECENTER | 2911.5 ± 129.2 | 2871.4 ± 81.5 | 2859.6 ± 83.8 | 2824.6 ± 88.2 | 2568.1 ± 70.3 | 2473.2 ± 38.7 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.03 ± 0.06 | 1.13 ± 0.06 | 1.18 ± 0.06 |
| HRR_P_D_SAMECENTER | 2895.9 ± 128.5 | 2831.9 ± 33.0 | 2861.0 ± 81.8 | 2878.4 ± 87.5 | 2578.5 ± 68.2 | 2436.3 ± 93.1 | 1.02 ± 0.05 | 1.01 ± 0.05 | 1.01 ± 0.05 | 1.12 ± 0.06 | 1.19 ± 0.07 |
| HRR_D_D_SAMECENTER | 3921.8 ± 33.6 | 3901.9 ± 101.2 | 3760.1 ± 62.8 | 3777.5 ± 104.3 | 3654.5 ± 32.1 | 3125.8 ± 168.3 | 1.01 ± 0.03 | 1.04 ± 0.02 | 1.04 ± 0.03 | 1.07 ± 0.01 | 1.25 ± 0.07 |
| HRR_F_P_SAMECENTER | 3861.2 ± 31.5 | 3664.6 ± 87.3 | 3721.3 ± 97.8 | 3710.1 ± 81.7 | 3607.8 ± 150.7 | 3395.1 ± 79.9 | 1.05 ± 0.03 | 1.04 ± 0.03 | 1.04 ± 0.02 | 1.07 ± 0.05 | 1.14 ± 0.03 |
| HRR_P_F_SAMECENTER | 3839.4 ± 40.6 | 3739.3 ± 32.5 | 3717.3 ± 37.4 | 3731.3 ± 45.3 | 3561.5 ± 18.9 | 3457.2 ± 86.0 | 1.03 ± 0.01 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.08 ± 0.01 | 1.11 ± 0.03 |
| HRR_D_F_SAMECENTER | 5599.2 ± 46.7 | 5676.8 ± 64.2 | 5504.9 ± 49.8 | 5514.6 ± 57.5 | 4866.4 ± 138.7 | 5025.5 ± 81.3 | 0.99 ± 0.01 | 1.02 ± 0.01 | 1.02 ± 0.01 | 1.15 ± 0.03 | 1.11 ± 0.02 |
| HRR_F_D_SAMECENTER | 5528.1 ± 171.1 | 5549.6 ± 75.4 | 5429.6 ± 133.3 | 5453.0 ± 48.4 | 4745.0 ± 160.3 | 5157.7 ± 319.6 | 1.00 ± 0.03 | 1.02 ± 0.04 | 1.01 ± 0.03 | 1.17 ± 0.05 | 1.07 ± 0.07 |
| HRR_G_P_SAMECENTER | 5188.5 ± 92.7 | 5253.3 ± 83.1 | 5138.9 ± 81.4 | 5141.2 ± 40.0 | 4440.7 ± 85.3 | 4483.6 ± 65.1 | 0.99 ± 0.02 | 1.01 ± 0.02 | 1.01 ± 0.02 | 1.17 ± 0.03 | 1.16 ± 0.03 |
| HRR_P_G_SAMECENTER | 5297.8 ± 81.6 | 5306.0 ± 43.0 | 5212.1 ± 35.3 | 5183.0 ± 24.7 | 4520.2 ± 100.5 | 4718.3 ± 139.8 | 1.00 ± 0.02 | 1.02 ± 0.02 | 1.02 ± 0.02 | 1.17 ± 0.03 | 1.12 ± 0.04 |
| HRR_D_G_SAMECENTER | 10510.1 ± 594.8 | 9826.2 ± 383.3 | 9321.5 ± 401.2 | 8021.5 ± 383.6 | 7870.6 ± 342.4 | 7898.0 ± 300.0 | 1.07 ± 0.07 | 1.13 ± 0.08 | 1.31 ± 0.10 | 1.34 ± 0.10 | 1.33 ± 0.09 |
| HRR_F_F_SAMECENTER | 10609.6 ± 425.8 | 9582.3 ± 79.4 | 10122.1 ± 263.2 | 8514.0 ± 87.8 | 7962.3 ± 151.0 | 7963.6 ± 157.7 | 1.11 ± 0.05 | 1.05 ± 0.05 | 1.25 ± 0.05 | 1.33 ± 0.06 | 1.33 ± 0.06 |
| HRR_G_D_SAMECENTER | 9469.0 ± 462.8 | 9663.0 ± 457.6 | 9303.0 ± 126.9 | 8638.7 ± 238.2 | 7785.1 ± 139.9 | 7760.7 ± 118.1 | 0.98 ± 0.07 | 1.02 ± 0.05 | 1.10 ± 0.06 | 1.22 ± 0.06 | 1.22 ± 0.06 |
| HRR_H_P_SAMECENTER | 9249.4 ± 298.2 | 8483.2 ± 46.6 | 8762.6 ± 468.2 | 7546.0 ± 199.8 | 6746.7 ± 82.3 | 6733.1 ± 148.9 | 1.09 ± 0.04 | 1.06 ± 0.07 | 1.23 ± 0.05 | 1.37 ± 0.05 | 1.37 ± 0.05 |
| HRR_P_H_SAMECENTER | 8870.2 ± 105.7 | 8841.3 ± 246.7 | 9002.5 ± 144.1 | 7147.2 ± 179.4 | 6879.7 ± 85.6 | 6486.3 ± 351.4 | 1.00 ± 0.03 | 0.99 ± 0.02 | 1.24 ± 0.03 | 1.29 ± 0.02 | 1.37 ± 0.08 |
| HRR_D_H_SAMECENTER | 18046.9 ± 503.6 | 17846.8 ± 187.2 | 18206.5 ± 806.2 | 14406.5 ± 154.6 | 12201.2 ± 33.6 | 12015.0 ± 162.1 | 1.01 ± 0.03 | 0.99 ± 0.05 | 1.25 ± 0.04 | 1.48 ± 0.04 | 1.50 ± 0.05 |
| HRR_F_G_SAMECENTER | 18554.4 ± 2564.4 | 17821.6 ± 1578.6 | 19290.9 ± 224.1 | 16424.6 ± 928.8 | 12985.3 ± 317.6 | 12903.4 ± 108.9 | 1.04 ± 0.17 | 0.96 ± 0.13 | 1.13 ± 0.17 | 1.43 ± 0.20 | 1.44 ± 0.20 |
| HRR_G_F_SAMECENTER | 18502.4 ± 2144.7 | 18950.3 ± 1338.9 | 18331.5 ± 1884.1 | 15934.3 ± 997.6 | 13180.0 ± 391.6 | 13020.4 ± 162.0 | 0.98 ± 0.13 | 1.01 ± 0.16 | 1.16 ± 0.15 | 1.40 ± 0.17 | 1.42 ± 0.17 |
| HRR_H_D_SAMECENTER | 19685.0 ± 300.4 | 17778.1 ± 349.8 | 18079.8 ± 786.1 | 14839.1 ± 1335.0 | 11914.3 ± 142.7 | 12032.5 ± 197.1 | 1.11 ± 0.03 | 1.09 ± 0.05 | 1.33 ± 0.12 | 1.65 ± 0.03 | 1.64 ± 0.04 |
| HRR_I_P_SAMECENTER | 15940.0 ± 387.7 | 16873.9 ± 927.3 | 15835.5 ± 460.0 | 13673.2 ± 704.2 | 10287.8 ± 66.3 | 10401.7 ± 252.0 | 0.94 ± 0.06 | 1.01 ± 0.04 | 1.17 ± 0.07 | 1.55 ± 0.04 | 1.53 ± 0.05 |
| HRR_P_I_SAMECENTER | 16098.9 ± 1466.9 | 15119.9 ± 522.5 | 14660.0 ± 639.1 | 12967.8 ± 1242.2 | 10791.0 ± 832.6 | 10492.0 ± 338.7 | 1.06 ± 0.10 | 1.10 ± 0.11 | 1.24 ± 0.16 | 1.49 ± 0.18 | 1.53 ± 0.15 |
| HRR_D_I_SAMECENTER | 30185.2 ± 3152.2 | 30835.8 ± 3109.1 | 23441.4 ± 584.4 | 23130.3 ± 1563.6 | 18278.3 ± 98.0 | 18605.0 ± 226.8 | 0.98 ± 0.14 | 1.29 ± 0.14 | 1.31 ± 0.16 | 1.65 ± 0.17 | 1.62 ± 0.17 |
| HRR_F_H_SAMECENTER | 35526.2 ± 2315.8 | 35065.3 ± 1700.6 | 28597.9 ± 1423.8 | 24752.3 ± 625.0 | 20957.7 ± 708.2 | 21039.8 ± 572.4 | 1.01 ± 0.08 | 1.24 ± 0.10 | 1.44 ± 0.10 | 1.70 ± 0.12 | 1.69 ± 0.12 |
| HRR_G_G_SAMECENTER | 37358.5 ± 3415.1 | 37133.1 ± 2810.9 | 30636.7 ± 833.7 | 25724.9 ± 380.6 | 21568.5 ± 797.9 | 21248.5 ± 546.4 | 1.01 ± 0.12 | 1.22 ± 0.12 | 1.45 ± 0.13 | 1.73 ± 0.17 | 1.76 ± 0.17 |
| HRR_H_F_SAMECENTER | 34643.5 ± 1947.0 | 32448.3 ± 3478.6 | 26774.0 ± 1384.0 | 23613.3 ± 1660.6 | 20802.2 ± 422.7 | 20879.1 ± 472.2 | 1.07 ± 0.13 | 1.29 ± 0.10 | 1.47 ± 0.13 | 1.67 ± 0.10 | 1.66 ± 0.10 |
| HRR_I_D_SAMECENTER | 35387.2 ± 1227.0 | 34510.5 ± 239.5 | 26642.2 ± 1809.4 | 23180.5 ± 452.0 | 18631.5 ± 401.8 | 18679.4 ± 214.8 | 1.03 ± 0.04 | 1.33 ± 0.10 | 1.53 ± 0.06 | 1.90 ± 0.08 | 1.89 ± 0.07 |
| HRR_J_P_SAMECENTER | 30685.8 ± 929.5 | 28588.6 ± 1338.8 | 22615.4 ± 707.9 | 20020.0 ± 1092.0 | 15917.0 ± 380.0 | 15792.7 ± 500.6 | 1.07 ± 0.06 | 1.36 ± 0.06 | 1.53 ± 0.10 | 1.93 ± 0.07 | 1.94 ± 0.09 |
| HRR_P_J_SAMECENTER | 31828.1 ± 2135.8 | 30740.0 ± 1346.2 | 19408.9 ± 1157.4 | 21041.1 ± 780.7 | 15895.5 ± 264.7 | 16088.9 ± 344.1 | 1.04 ± 0.08 | 1.64 ± 0.15 | 1.51 ± 0.12 | 2.00 ± 0.14 | 1.98 ± 0.14 |
| VRR_S_S | 131.6 ± 43.3 | 139.4 ± 42.1 | 137.5 ± 32.5 | 117.0 ± 12.4 | 110.0 ± 4.3 | 106.6 ± 1.7 | 0.94 ± 0.42 | 0.96 ± 0.39 | 1.13 ± 0.39 | 1.20 ± 0.40 | 1.24 ± 0.41 |
| VRR_P_S | 972.3 ± 6.6 | 1004.3 ± 43.2 | 1001.6 ± 45.4 | 997.6 ± 47.5 | 954.7 ± 14.4 | 1017.0 ± 31.8 | 0.97 ± 0.04 | 0.97 ± 0.04 | 0.97 ± 0.05 | 1.02 ± 0.02 | 0.96 ± 0.03 |
| VRR_S_P | 1050.6 ± 100.1 | 1063.5 ± 69.6 | 1058.9 ± 61.8 | 1053.9 ± 53.6 | 967.4 ± 4.6 | 1036.1 ± 24.9 | 0.99 ± 0.11 | 0.99 ± 0.11 | 1.00 ± 0.11 | 1.09 ± 0.10 | 1.01 ± 0.10 |
| VRR_D_S | 1585.0 ± 135.8 | 1781.9 ± 364.5 | 1454.8 ± 171.9 | 1443.9 ± 129.7 | 1494.6 ± 101.6 | 1443.9 ± 136.7 | 0.89 ± 0.20 | 1.09 ± 0.16 | 1.10 ± 0.14 | 1.06 ± 0.12 | 1.10 ± 0.14 |
| VRR_P_P | 2173.4 ± 132.5 | 1765.6 ± 270.6 | 1902.2 ± 153.1 | 1902.6 ± 184.9 | 1710.0 ± 197.9 | 1929.9 ± 142.0 | 1.23 ± 0.20 | 1.14 ± 0.12 | 1.14 ± 0.13 | 1.27 ± 0.17 | 1.13 ± 0.11 |
| VRR_S_D | 1522.0 ± 13.5 | 1430.9 ± 28.3 | 1404.0 ± 17.8 | 1395.7 ± 21.0 | 1448.8 ± 16.1 | 1393.3 ± 17.9 | 1.06 ± 0.02 | 1.08 ± 0.02 | 1.09 ± 0.02 | 1.05 ± 0.01 | 1.09 ± 0.02 |
| VRR_D_P | 4879.5 ± 620.2 | 3358.7 ± 220.4 | 3358.9 ± 301.6 | 3351.5 ± 314.2 | 3766.9 ± 17.2 | 4048.2 ± 75.0 | 1.45 ± 0.21 | 1.45 ± 0.23 | 1.46 ± 0.23 | 1.30 ± 0.16 | 1.21 ± 0.15 |
| VRR_F_S | 2897.7 ± 364.8 | 2637.0 ± 192.5 | 2472.3 ± 282.0 | 2498.0 ± 232.2 | 2324.1 ± 137.2 | 2273.7 ± 230.1 | 1.10 ± 0.16 | 1.17 ± 0.20 | 1.16 ± 0.18 | 1.25 ± 0.17 | 1.27 ± 0.21 |
| VRR_P_D | 5023.9 ± 374.6 | 3848.2 ± 282.5 | 3893.5 ± 368.4 | 3897.9 ± 326.1 | 3738.0 ± 85.4 | 4088.4 ± 70.3 | 1.31 ± 0.14 | 1.29 ± 0.16 | 1.29 ± 0.14 | 1.34 ± 0.10 | 1.23 ± 0.09 |
| VRR_S_F | 2853.4 ± 308.3 | 2661.4 ± 377.7 | 2417.6 ± 329.9 | 2370.1 ± 232.1 | 2312.7 ± 186.7 | 2275.9 ± 243.5 | 1.07 ± 0.19 | 1.18 ± 0.21 | 1.20 ± 0.18 | 1.23 ± 0.17 | 1.25 ± 0.19 |
| VRR_D_D | 16423.9 ± 1937.4 | 12415.9 ± 848.4 | 10092.3 ± 831.4 | 7767.9 ± 560.6 | 7421.3 ± 240.4 | 7361.0 ± 287.2 | 1.32 ± 0.18 | 1.63 ± 0.23 | 2.11 ± 0.29 | 2.21 ± 0.27 | 2.23 ± 0.28 |
| VRR_F_P | 14568.3 ± 1318.7 | 6960.6 ± 630.8 | 6940.5 ± 691.0 | 5080.0 ± 213.9 | 5181.2 ± 63.4 | 5156.3 ± 267.8 | 2.09 ± 0.27 | 2.10 ± 0.28 | 2.87 ± 0.29 | 2.81 ± 0.26 | 2.83 ± 0.29 |
| VRR_G_S | 4945.4 ± 170.8 | 4725.3 ± 512.9 | 3245.7 ± 197.9 | 3151.9 ± 92.4 | 3003.3 ± 66.9 | 3314.9 ± 389.6 | 1.05 ± 0.12 | 1.52 ± 0.11 | 1.57 ± 0.07 | 1.65 ± 0.07 | 1.49 ± 0.18 |
| VRR_P_F | 12463.4 ± 2580.8 | 7639.4 ± 718.0 | 6366.4 ± 613.7 | 6467.3 ± 668.4 | 6302.5 ± 29.1 | 6393.4 ± 85.1 | 1.63 ± 0.37 | 1.96 ± 0.45 | 1.93 ± 0.45 | 1.98 ± 0.41 | 1.95 ± 0.40 |
| VRR_S_G | 5085.9 ± 86.3 | 4106.3 ± 195.2 | 3249.8 ± 279.6 | 3165.7 ± 110.7 | 3024.1 ± 107.3 | 3091.1 ± 129.9 | 1.24 ± 0.06 | 1.56 ± 0.14 | 1.61 ± 0.06 | 1.68 ± 0.07 | 1.65 ± 0.07 |
| VRR_D_F | 37856.1 ± 2177.3 | 29842.9 ± 2011.5 | 27968.0 ± 784.5 | 23528.2 ± 1343.1 | 15573.8 ± 247.9 | 15555.7 ± 317.3 | 1.27 ± 0.11 | 1.35 ± 0.09 | 1.61 ± 0.13 | 2.43 ± 0.15 | 2.43 ± 0.15 |
| VRR_F_D | 44062.3 ± 696.4 | 29010.0 ± 1839.3 | 23690.0 ± 1315.1 | 20576.9 ± 896.3 | 11985.2 ± 397.6 | 12035.9 ± 554.8 | 1.52 ± 0.10 | 1.86 ± 0.11 | 2.14 ± 0.10 | 3.68 ± 0.14 | 3.66 ± 0.18 |
| VRR_G_P | 32862.9 ± 2323.1 | 18286.4 ± 1702.7 | 17801.5 ± 1603.7 | 10787.9 ± 883.5 | 9175.3 ± 176.9 | 9287.5 ± 296.1 | 1.80 ± 0.21 | 1.85 ± 0.21 | 3.05 ± 0.33 | 3.58 ± 0.26 | 3.54 ± 0.27 |
| VRR_H_S | 10380.7 ± 410.1 | 9048.5 ± 581.9 | 6064.7 ± 326.2 | 6526.6 ± 639.3 | 6438.1 ± 66.6 | 6580.8 ± 170.2 | 1.15 ± 0.09 | 1.71 ± 0.11 | 1.59 ± 0.17 | 1.61 ± 0.07 | 1.58 ± 0.07 |
| VRR_P_G | 26294.4 ± 1643.5 | 19131.3 ± 153.9 | 17192.5 ± 508.8 | 12946.9 ± 1301.1 | 9383.2 ± 349.1 | 9314.2 ± 138.7 | 1.37 ± 0.09 | 1.53 ± 0.11 | 2.03 ± 0.24 | 2.80 ± 0.20 | 2.82 ± 0.18 |
| VRR_S_H | 9882.9 ± 547.6 | 8545.9 ± 112.9 | 6099.7 ± 219.2 | 5796.8 ± 248.4 | 6569.4 ± 138.2 | 6569.9 ± 139.9 | 1.16 ± 0.07 | 1.62 ± 0.11 | 1.70 ± 0.12 | 1.50 ± 0.09 | 1.50 ± 0.09 |
| VRR_D_G | 68456.0 ± 4380.7 | 51150.3 ± 1279.5 | 47403.1 ± 2388.5 | 49133.6 ± 1253.0 | 37389.2 ± 1071.8 | 35242.2 ± 774.5 | 1.34 ± 0.09 | 1.44 ± 0.12 | 1.39 ± 0.10 | 1.83 ± 0.13 | 1.94 ± 0.13 |
| VRR_F_F | 85809.3 ± 27.4 | 64920.3 ± 2666.9 | 48111.5 ± 414.8 | 42514.9 ± 1109.1 | 33873.0 ± 7593.0 | 28692.7 ± 868.2 | 1.32 ± 0.05 | 1.78 ± 0.02 | 2.02 ± 0.05 | 2.53 ± 0.57 | 2.99 ± 0.09 |
| VRR_G_D | 86927.4 ± 4659.1 | 52041.5 ± 1509.8 | 39736.9 ± 2133.1 | 35928.4 ± 2518.2 | 23637.1 ± 279.5 | 24947.0 ± 2858.6 | 1.67 ± 0.10 | 2.19 ± 0.17 | 2.42 ± 0.21 | 3.68 ± 0.20 | 3.48 ± 0.44 |
| VRR_H_P | 55102.8 ± 2221.0 | 30185.2 ± 654.8 | 30975.0 ± 612.9 | 20556.3 ± 1445.2 | 15054.0 ± 542.0 | 14353.2 ± 65.9 | 1.83 ± 0.08 | 1.78 ± 0.08 | 2.68 ± 0.22 | 3.66 ± 0.20 | 3.84 ± 0.16 |
| VRR_I_S | 15794.6 ± 625.6 | 13774.7 ± 275.1 | 9533.1 ± 305.6 | 8945.7 ± 217.9 | 9310.9 ± 130.1 | 9469.1 ± 33.3 | 1.15 ± 0.05 | 1.66 ± 0.08 | 1.77 ± 0.08 | 1.70 ± 0.07 | 1.67 ± 0.07 |
| VRR_P_H | 41525.8 ± 5178.2 | 30086.3 ± 881.8 | 28774.9 ± 2287.8 | 23903.2 ± 247.8 | 17215.5 ± 425.4 | 17186.8 ± 392.9 | 1.38 ± 0.18 | 1.44 ± 0.21 | 1.74 ± 0.22 | 2.41 ± 0.31 | 2.42 ± 0.31 |
| VRR_S_I | 16949.0 ± 347.3 | 15372.6 ± 67.2 | 9615.2 ± 464.1 | 9353.2 ± 310.4 | 9416.2 ± 60.1 | 9459.6 ± 35.3 | 1.10 ± 0.02 | 1.76 ± 0.09 | 1.81 ± 0.07 | 1.80 ± 0.04 | 1.79 ± 0.04 |
| VRR_D_H | 125637.0 ± 535.5 | 87766.4 ± 1410.9 | 84922.5 ± 3862.9 | 67717.4 ± 4477.6 | 55306.7 ± 2181.3 | 55437.7 ± 672.3 | 1.43 ± 0.02 | 1.48 ± 0.07 | 1.86 ± 0.12 | 2.27 ± 0.09 | 2.27 ± 0.03 |
| VRR_F_G | 168742.3 ± 965.6 | 138816.3 ± 7850.4 | 85198.0 ± 2547.2 | 70512.5 ± 624.6 | 51078.8 ± 1494.4 | 49817.5 ± 222.3 | 1.22 ± 0.07 | 1.98 ± 0.06 | 2.39 ± 0.03 | 3.30 ± 0.10 | 3.39 ± 0.02 |
| VRR_G_F | 186245.9 ± 1283.8 | 114844.2 ± 5317.7 | 78146.8 ± 4205.4 | 66450.4 ± 908.8 | 41628.3 ± 1408.3 | 41365.7 ± 752.6 | 1.62 ± 0.08 | 2.38 ± 0.13 | 2.80 ± 0.04 | 4.47 ± 0.15 | 4.50 ± 0.09 |
| VRR_H_D | 172827.8 ± 1850.9 | 76386.8 ± 480.8 | 52895.7 ± 503.7 | 49837.5 ± 402.8 | 37651.9 ± 1660.6 | 36706.0 ± 163.0 | 2.26 ± 0.03 | 3.27 ± 0.05 | 3.47 ± 0.05 | 4.59 ± 0.21 | 4.71 ± 0.05 |
| VRR_I_P | 107657.6 ± 1202.4 | 46761.3 ± 1823.3 | 45053.1 ± 915.4 | 32828.3 ± 1030.3 | 26134.4 ± 1689.4 | 28014.0 ± 2470.2 | 2.30 ± 0.09 | 2.39 ± 0.06 | 3.28 ± 0.11 | 4.12 ± 0.27 | 3.84 ± 0.34 |
| VRR_J_S | 26376.0 ± 1094.2 | 26947.4 ± 2441.3 | 20120.3 ± 1282.6 | 16380.4 ± 463.1 | 15522.5 ± 938.2 | 15505.5 ± 595.6 | 0.98 ± 0.10 | 1.31 ± 0.10 | 1.61 ± 0.08 | 1.70 ± 0.12 | 1.70 ± 0.10 |
| VRR_P_I | 69829.1 ± 652.0 | 46302.6 ± 1157.7 | 46853.3 ± 1164.1 | 36013.3 ± 521.1 | 29030.0 ± 670.6 | 31311.9 ± 1866.6 | 1.51 ± 0.04 | 1.49 ± 0.04 | 1.94 ± 0.03 | 2.41 ± 0.06 | 2.23 ± 0.13 |
| VRR_S_J | 28134.4 ± 1324.6 | 27292.5 ± 2570.1 | 19248.3 ± 641.6 | 14490.0 ± 726.7 | 14906.6 ± 191.7 | 15933.0 ± 1062.0 | 1.03 ± 0.11 | 1.46 ± 0.08 | 1.94 ± 0.13 | 1.89 ± 0.09 | 1.77 ± 0.14 |
| VRR_D_I | 199264.8 ± 1892.4 | 124598.3 ± 3151.2 | 124677.0 ± 6789.2 | 93925.2 ± 5504.3 | 78531.7 ± 5922.5 | 83378.9 ± 2696.9 | 1.60 ± 0.04 | 1.60 ± 0.09 | 2.12 ± 0.13 | 2.54 ± 0.19 | 2.39 ± 0.08 |
| VRR_F_H | 291259.0 ± 10827.8 | 211899.9 ± 4156.0 | 124357.4 ± 3043.2 | 114117.5 ± 6311.4 | 105938.4 ± 7627.1 | 101332.2 ± 4258.9 | 1.37 ± 0.06 | 2.34 ± 0.10 | 2.55 ± 0.17 | 2.75 ± 0.22 | 2.87 ± 0.16 |
| VRR_G_G | 339122.2 ± 698.2 | 240955.2 ± 893.3 | 117767.8 ± 1357.6 | 91400.1 ± 2071.4 | 80884.8 ± 1187.1 | 79227.3 ± 2016.4 | 1.41 ± 0.01 | 2.88 ± 0.03 | 3.71 ± 0.08 | 4.19 ± 0.06 | 4.28 ± 0.11 |
| VRR_H_F | 358973.1 ± 895.8 | 239384.2 ± 78280.5 | 115244.1 ± 2420.1 | 84679.4 ± 517.3 | 66452.8 ± 1623.7 | 67751.2 ± 2759.6 | 1.50 ± 0.49 | 3.11 ± 0.07 | 4.24 ± 0.03 | 5.40 ± 0.13 | 5.30 ± 0.22 |
| VRR_I_D | 294994.6 ± 5993.1 | 120307.5 ± 3697.2 | 79662.2 ± 3363.6 | 61973.9 ± 2009.6 | 46567.5 ± 2436.8 | 48950.9 ± 607.1 | 2.45 ± 0.09 | 3.70 ± 0.17 | 4.76 ± 0.18 | 6.33 ± 0.36 | 6.03 ± 0.14 |
| VRR_J_P | 204210.9 ± 62729.5 | 67682.1 ± 1769.5 | 60875.4 ± 1507.7 | 44229.5 ± 1915.3 | 35861.1 ± 180.5 | 37533.4 ± 1394.1 | 3.02 ± 0.93 | 3.35 ± 1.03 | 4.62 ± 1.43 | 5.69 ± 1.75 | 5.44 ± 1.68 |
| VRR_K_S | 46040.5 ± 2636.4 | 44118.7 ± 4490.1 | 31504.6 ± 677.6 | 24259.7 ± 687.7 | 21895.9 ± 353.5 | 22206.4 ± 327.9 | 1.04 ± 0.12 | 1.46 ± 0.09 | 1.90 ± 0.12 | 2.10 ± 0.13 | 2.07 ± 0.12 |
| VRR_P_J | 112418.5 ± 704.1 | 69940.8 ± 2285.5 | 61495.5 ± 372.1 | 53526.0 ± 547.6 | 45789.4 ± 1638.6 | 44724.6 ± 1126.9 | 1.61 ± 0.05 | 1.83 ± 0.02 | 2.10 ± 0.03 | 2.46 ± 0.09 | 2.51 ± 0.07 |
| VRR_S_K | 44290.6 ± 5885.1 | 45015.1 ± 584.3 | 32057.6 ± 1309.0 | 27588.6 ± 953.8 | 21953.8 ± 695.7 | 21380.4 ± 585.9 | 0.98 ± 0.13 | 1.38 ± 0.19 | 1.61 ± 0.22 | 2.02 ± 0.28 | 2.07 ± 0.28 |
| VRR_S_S_SAMECENTER | 137.6 ± 51.1 | 142.2 ± 41.4 | 137.7 ± 36.7 | 115.0 ± 10.8 | 107.8 ± 1.8 | 106.8 ± 1.1 | 0.97 ± 0.46 | 1.00 ± 0.46 | 1.20 ± 0.46 | 1.28 ± 0.47 | 1.29 ± 0.48 |
| VRR_P_S_SAMECENTER | 960.4 ± 103.5 | 949.7 ± 93.2 | 936.0 ± 88.6 | 919.6 ± 95.4 | 910.6 ± 90.2 | 846.6 ± 12.5 | 1.01 ± 0.15 | 1.03 ± 0.15 | 1.04 ± 0.16 | 1.05 ± 0.15 | 1.13 ± 0.12 |
| VRR_S_P_SAMECENTER | 895.1 ± 14.4 | 892.5 ± 17.4 | 940.9 ± 94.1 | 910.9 ± 99.3 | 905.3 ± 91.3 | 910.1 ± 100.2 | 1.00 ± 0.03 | 0.95 ± 0.10 | 0.98 ± 0.11 | 0.99 ± 0.10 | 0.98 ± 0.11 |
| VRR_D_S_SAMECENTER | 1681.4 ± 76.3 | 1664.2 ± 98.1 | 1658.7 ± 73.6 | 1677.4 ± 80.9 | 1654.6 ± 99.2 | 1691.4 ± 80.8 | 1.01 ± 0.08 | 1.01 ± 0.06 | 1.00 ± 0.07 | 1.02 ± 0.08 | 0.99 ± 0.07 |
| VRR_P_P_SAMECENTER | 2311.5 ± 114.7 | 2147.1 ± 99.7 | 2130.2 ± 78.3 | 2122.7 ± 74.0 | 2384.8 ± 24.0 | 2139.7 ± 102.6 | 1.08 ± 0.07 | 1.09 ± 0.07 | 1.09 ± 0.07 | 0.97 ± 0.05 | 1.08 ± 0.07 |
| VRR_S_D_SAMECENTER | 1667.5 ± 98.0 | 1676.1 ± 63.6 | 1677.2 ± 74.8 | 1686.4 ± 74.8 | 1641.7 ± 78.9 | 1693.0 ± 60.3 | 0.99 ± 0.07 | 0.99 ± 0.07 | 0.99 ± 0.07 | 1.02 ± 0.08 | 0.98 ± 0.07 |
| VRR_D_P_SAMECENTER | 3624.1 ± 105.5 | 3606.1 ± 225.2 | 3709.4 ± 107.6 | 3667.3 ± 116.4 | 3552.5 ± 43.3 | 3266.9 ± 122.7 | 1.01 ± 0.07 | 0.98 ± 0.04 | 0.99 ± 0.04 | 1.02 ± 0.03 | 1.11 ± 0.05 |
| VRR_F_S_SAMECENTER | 2768.6 ± 115.6 | 2705.4 ± 68.9 | 2721.0 ± 31.7 | 2680.1 ± 100.2 | 2602.6 ± 133.1 | 2715.2 ± 82.3 | 1.02 ± 0.05 | 1.02 ± 0.04 | 1.03 ± 0.06 | 1.06 ± 0.07 | 1.02 ± 0.05 |
| VRR_P_D_SAMECENTER | 3635.2 ± 140.0 | 3714.9 ± 117.3 | 3701.6 ± 114.2 | 3687.1 ± 39.7 | 3502.4 ± 274.5 | 3250.1 ± 130.8 | 0.98 ± 0.05 | 0.98 ± 0.05 | 0.99 ± 0.04 | 1.04 ± 0.09 | 1.12 ± 0.06 |
| VRR_S_F_SAMECENTER | 2730.7 ± 96.2 | 2722.6 ± 39.9 | 2714.3 ± 10.6 | 2701.2 ± 29.2 | 2657.8 ± 57.9 | 2682.6 ± 52.0 | 1.00 ± 0.04 | 1.01 ± 0.04 | 1.01 ± 0.04 | 1.03 ± 0.04 | 1.02 ± 0.04 |
| VRR_D_D_SAMECENTER | 6321.2 ± 318.5 | 5732.7 ± 586.4 | 6239.0 ± 378.0 | 6230.4 ± 343.5 | 4909.1 ± 197.1 | 5485.4 ± 282.6 | 1.10 ± 0.13 | 1.01 ± 0.08 | 1.01 ± 0.08 | 1.29 ± 0.08 | 1.15 ± 0.08 |
| VRR_F_P_SAMECENTER | 4992.9 ± 224.2 | 4736.3 ± 417.8 | 4781.0 ± 368.2 | 4834.9 ± 277.7 | 4308.2 ± 133.2 | 4665.0 ± 256.8 | 1.05 ± 0.10 | 1.04 ± 0.09 | 1.03 ± 0.08 | 1.16 ± 0.06 | 1.07 ± 0.08 |
| VRR_G_S_SAMECENTER | 3481.4 ± 130.5 | 3569.8 ± 208.5 | 3552.8 ± 159.9 | 3541.1 ± 63.6 | 3284.1 ± 273.1 | 3489.3 ± 142.3 | 0.98 ± 0.07 | 0.98 ± 0.06 | 0.98 ± 0.04 | 1.06 ± 0.10 | 1.00 ± 0.06 |
| VRR_P_F_SAMECENTER | 5141.3 ± 255.2 | 4928.5 ± 178.1 | 4985.7 ± 141.1 | 4989.5 ± 160.0 | 4859.7 ± 149.3 | 4811.1 ± 206.5 | 1.04 ± 0.06 | 1.03 ± 0.06 | 1.03 ± 0.06 | 1.06 ± 0.06 | 1.07 ± 0.07 |
| VRR_S_G_SAMECENTER | 3572.0 ± 151.1 | 3577.1 ± 234.3 | 3591.4 ± 219.8 | 3565.9 ± 126.3 | 3249.7 ± 260.9 | 3475.4 ± 173.7 | 1.00 ± 0.08 | 0.99 ± 0.07 | 1.00 ± 0.06 | 1.10 ± 0.10 | 1.03 ± 0.07 |
| VRR_D_F_SAMECENTER | 16458.6 ± 1175.3 | 16837.4 ± 422.5 | 18166.3 ± 294.9 | 13628.5 ± 361.0 | 7415.0 ± 407.4 | 7331.4 ± 287.8 | 0.98 ± 0.07 | 0.91 ± 0.07 | 1.21 ± 0.09 | 2.22 ± 0.20 | 2.24 ± 0.18 |
| VRR_F_D_SAMECENTER | 15957.6 ± 665.1 | 15745.2 ± 1262.8 | 15834.6 ± 554.9 | 15187.9 ± 852.4 | 7603.8 ± 372.9 | 7638.0 ± 237.8 | 1.01 ± 0.09 | 1.01 ± 0.05 | 1.05 ± 0.07 | 2.10 ± 0.14 | 2.09 ± 0.11 |
| VRR_G_P_SAMECENTER | 8904.3 ± 304.4 | 9973.8 ± 941.5 | 10386.8 ± 381.2 | 9904.1 ± 305.9 | 5033.5 ± 77.8 | 4988.2 ± 32.9 | 0.89 ± 0.09 | 0.86 ± 0.04 | 0.90 ± 0.04 | 1.77 ± 0.07 | 1.79 ± 0.06 |
| VRR_H_S_SAMECENTER | 4578.9 ± 130.2 | 4525.1 ± 185.4 | 4577.0 ± 122.0 | 4506.2 ± 126.0 | 4366.4 ± 99.2 | 4620.3 ± 71.2 | 1.01 ± 0.05 | 1.00 ± 0.04 | 1.02 ± 0.04 | 1.05 ± 0.04 | 0.99 ± 0.03 |
| VRR_P_G_SAMECENTER | 9532.2 ± 66.5 | 10521.9 ± 221.7 | 8996.4 ± 220.2 | 8701.3 ± 31.8 | 5202.3 ± 180.0 | 5107.9 ± 74.1 | 0.91 ± 0.02 | 1.06 ± 0.03 | 1.10 ± 0.01 | 1.83 ± 0.06 | 1.87 ± 0.03 |
| VRR_S_H_SAMECENTER | 4463.8 ± 164.3 | 4399.8 ± 205.3 | 4413.9 ± 114.1 | 4413.6 ± 73.6 | 4396.3 ± 43.4 | 4640.5 ± 106.1 | 1.01 ± 0.06 | 1.01 ± 0.05 | 1.01 ± 0.04 | 1.02 ± 0.04 | 0.96 ± 0.04 |
| VRR_D_G_SAMECENTER | 32625.1 ± 663.3 | 32503.2 ± 654.4 | 32590.4 ± 79.9 | 31895.0 ± 237.2 | 13191.5 ± 801.5 | 12997.0 ± 152.9 | 1.00 ± 0.03 | 1.00 ± 0.02 | 1.02 ± 0.02 | 2.47 ± 0.16 | 2.51 ± 0.06 |
| VRR_F_F_SAMECENTER | 36382.1 ± 1010.7 | 35213.8 ± 732.8 | 37075.4 ± 682.2 | 37190.4 ± 1694.1 | 13835.9 ± 312.8 | 14111.5 ± 133.9 | 1.03 ± 0.04 | 0.98 ± 0.03 | 0.98 ± 0.05 | 2.63 ± 0.09 | 2.58 ± 0.08 |
| VRR_G_D_SAMECENTER | 28286.9 ± 1735.1 | 30819.0 ± 461.7 | 32920.1 ± 378.5 | 31230.4 ± 661.3 | 13113.7 ± 279.7 | 12981.2 ± 306.7 | 0.92 ± 0.06 | 0.86 ± 0.05 | 0.91 ± 0.06 | 2.16 ± 0.14 | 2.18 ± 0.14 |
| VRR_H_P_SAMECENTER | 21200.4 ± 864.6 | 19329.3 ± 703.2 | 18917.5 ± 60.9 | 18642.9 ± 447.3 | 8198.6 ± 73.3 | 8405.6 ± 105.5 | 1.10 ± 0.06 | 1.12 ± 0.05 | 1.14 ± 0.05 | 2.59 ± 0.11 | 2.52 ± 0.11 |
| VRR_I_S_SAMECENTER | 6964.8 ± 518.0 | 6563.3 ± 203.6 | 6930.8 ± 302.0 | 5495.2 ± 474.5 | 6133.4 ± 19.7 | 6155.0 ± 49.2 | 1.06 ± 0.09 | 1.00 ± 0.09 | 1.27 ± 0.14 | 1.14 ± 0.08 | 1.13 ± 0.08 |
| VRR_P_H_SAMECENTER | 21526.0 ± 199.6 | 21710.0 ± 377.2 | 20719.1 ± 395.2 | 17431.2 ± 436.5 | 8440.6 ± 145.6 | 8601.7 ± 99.6 | 0.99 ± 0.02 | 1.04 ± 0.02 | 1.23 ± 0.03 | 2.55 ± 0.05 | 2.50 ± 0.04 |
| VRR_S_I_SAMECENTER | 7246.7 ± 249.1 | 6665.8 ± 614.4 | 7074.4 ± 637.6 | 5548.1 ± 399.2 | 6163.4 ± 86.1 | 6016.2 ± 140.1 | 1.09 ± 0.11 | 1.02 ± 0.10 | 1.31 ± 0.10 | 1.18 ± 0.04 | 1.20 ± 0.05 |
| VRR_D_H_SAMECENTER | 49569.0 ± 1103.9 | 49251.3 ± 1908.4 | 49264.4 ± 3494.3 | 46704.1 ± 779.7 | 21743.3 ± 604.1 | 18739.4 ± 430.7 | 1.01 ± 0.04 | 1.01 ± 0.07 | 1.06 ± 0.03 | 2.28 ± 0.08 | 2.65 ± 0.08 |
| VRR_F_G_SAMECENTER | 62936.9 ± 64.5 | 61120.7 ± 1415.2 | 63193.9 ± 1541.0 | 59467.8 ± 1457.2 | 20788.0 ± 436.2 | 20104.1 ± 597.1 | 1.03 ± 0.02 | 1.00 ± 0.02 | 1.06 ± 0.03 | 3.03 ± 0.06 | 3.13 ± 0.09 |
| VRR_G_F_SAMECENTER | 59779.1 ± 1629.3 | 60637.4 ± 909.4 | 60961.4 ± 4422.6 | 53290.9 ± 1821.9 | 20849.9 ± 1671.6 | 19878.8 ± 534.4 | 0.99 ± 0.03 | 0.98 ± 0.08 | 1.12 ± 0.05 | 2.87 ± 0.24 | 3.01 ± 0.12 |
| VRR_H_D_SAMECENTER | 47224.9 ± 889.1 | 47695.3 ± 3283.8 | 47326.3 ± 215.2 | 45733.3 ± 2703.2 | 22386.3 ± 1779.5 | 20759.6 ± 1916.8 | 0.99 ± 0.07 | 1.00 ± 0.02 | 1.03 ± 0.06 | 2.11 ± 0.17 | 2.27 ± 0.21 |
| VRR_I_P_SAMECENTER | 30449.4 ± 3455.4 | 31846.6 ± 1121.0 | 31864.3 ± 342.6 | 27798.4 ± 1060.6 | 18089.3 ± 3418.5 | 17124.4 ± 1479.2 | 0.96 ± 0.11 | 0.96 ± 0.11 | 1.10 ± 0.13 | 1.68 ± 0.37 | 1.78 ± 0.25 |
| VRR_J_S_SAMECENTER | 13449.4 ± 543.8 | 14133.5 ± 1184.9 | 14465.1 ± 730.4 | 12002.6 ± 562.7 | 9368.8 ± 326.0 | 9439.7 ± 185.6 | 0.95 ± 0.09 | 0.93 ± 0.06 | 1.12 ± 0.07 | 1.44 ± 0.08 | 1.42 ± 0.06 |
| VRR_P_I_SAMECENTER | 32973.2 ± 1330.0 | 30909.1 ± 308.9 | 32000.0 ± 1555.0 | 30263.2 ± 1924.7 | 15552.2 ± 232.2 | 15242.4 ± 20.6 | 1.07 ± 0.04 | 1.03 ± 0.07 | 1.09 ± 0.08 | 2.12 ± 0.09 | 2.16 ± 0.09 |
| VRR_S_J_SAMECENTER | 11567.2 ± 1112.6 | 11815.0 ± 1309.8 | 14230.5 ± 409.4 | 11316.5 ± 645.4 | 9349.7 ± 288.0 | 9315.1 ± 146.1 | 0.98 ± 0.14 | 0.81 ± 0.08 | 1.02 ± 0.11 | 1.24 ± 0.12 | 1.24 ± 0.12 |
| VRR_D_I_SAMECENTER | 75205.1 ± 1961.3 | 74701.5 ± 2129.1 | 74906.9 ± 2375.4 | 64028.5 ± 3173.6 | 28403.7 ± 1640.5 | 28970.6 ± 1770.8 | 1.01 ± 0.04 | 1.00 ± 0.04 | 1.17 ± 0.07 | 2.65 ± 0.17 | 2.60 ± 0.17 |
| VRR_F_H_SAMECENTER | 93584.7 ± 2322.2 | 96782.8 ± 3173.0 | 96559.9 ± 1662.8 | 95420.8 ± 974.6 | 34790.5 ± 1570.3 | 34362.8 ± 1784.0 | 0.97 ± 0.04 | 0.97 ± 0.03 | 0.98 ± 0.03 | 2.69 ± 0.14 | 2.72 ± 0.16 |
| VRR_G_G_SAMECENTER | 102929.1 ± 3251.4 | 101574.3 ± 1833.7 | 101643.9 ± 1609.5 | 91207.0 ± 1430.2 | 36455.5 ± 2680.5 | 34379.4 ± 919.1 | 1.01 ± 0.04 | 1.01 ± 0.04 | 1.13 ± 0.04 | 2.82 ± 0.23 | 2.99 ± 0.12 |
| VRR_H_F_SAMECENTER | 94410.9 ± 1877.8 | 94984.5 ± 247.8 | 94869.2 ± 690.5 | 80840.0 ± 1368.6 | 33433.4 ± 1404.3 | 33776.9 ± 2103.1 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.17 ± 0.03 | 2.82 ± 0.13 | 2.80 ± 0.18 |
| VRR_I_D_SAMECENTER | 73041.9 ± 1293.0 | 74228.6 ± 1004.6 | 72605.0 ± 1036.6 | 59722.2 ± 2628.1 | 27618.7 ± 813.4 | 27705.3 ± 943.4 | 0.98 ± 0.02 | 1.01 ± 0.02 | 1.22 ± 0.06 | 2.64 ± 0.09 | 2.64 ± 0.10 |
| VRR_J_P_SAMECENTER | 46922.8 ± 1245.8 | 48612.5 ± 2974.3 | 46757.0 ± 1045.4 | 39408.0 ± 506.8 | 27070.8 ± 2065.3 | 25359.2 ± 1226.9 | 0.97 ± 0.06 | 1.00 ± 0.03 | 1.19 ± 0.04 | 1.73 ± 0.14 | 1.85 ± 0.10 |
| VRR_K_S_SAMECENTER | 25802.1 ± 1769.3 | 28808.5 ± 1619.1 | 20496.1 ± 860.5 | 16890.6 ± 405.2 | 14154.0 ± 309.9 | 15267.9 ± 1808.6 | 0.90 ± 0.08 | 1.26 ± 0.10 | 1.53 ± 0.11 | 1.82 ± 0.13 | 1.69 ± 0.23 |
| VRR_P_J_SAMECENTER | 49354.0 ± 1197.2 | 49015.6 ± 1750.2 | 48195.5 ± 493.4 | 38674.5 ± 697.1 | 25258.8 ± 639.4 | 24830.0 ± 138.9 | 1.01 ± 0.04 | 1.02 ± 0.03 | 1.28 ± 0.04 | 1.95 ± 0.07 | 1.99 ± 0.05 |
| VRR_S_K_SAMECENTER | 24598.5 ± 3141.0 | 27991.4 ± 1385.8 | 19512.5 ± 1290.3 | 17142.7 ± 13.8 | 14166.5 ± 392.6 | 14182.1 ± 246.3 | 0.88 ± 0.12 | 1.26 ± 0.18 | 1.43 ± 0.18 | 1.74 ± 0.23 | 1.73 ± 0.22 |

### Per kernel: float, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 89.9 ± 6.2 | 81.7 ± 6.2 | 83.8 ± 4.1 | 83.3 ± 4.8 | 68.7 ± 1.0 | 68.6 ± 1.0 | 1.10 ± 0.11 | 1.07 ± 0.09 | 1.08 ± 0.10 | 1.31 ± 0.09 | 1.31 ± 0.09 |
| HRR_D_P | 184.2 ± 11.2 | 180.2 ± 13.6 | 165.2 ± 7.6 | 165.0 ± 5.3 | 136.8 ± 3.1 | 134.5 ± 4.5 | 1.02 ± 0.10 | 1.11 ± 0.09 | 1.12 ± 0.08 | 1.35 ± 0.09 | 1.37 ± 0.10 |
| HRR_P_D | 155.2 ± 0.8 | 149.9 ± 0.5 | 147.0 ± 2.5 | 146.9 ± 2.5 | 135.2 ± 3.3 | 129.5 ± 1.2 | 1.03 ± 0.01 | 1.06 ± 0.02 | 1.06 ± 0.02 | 1.15 ± 0.03 | 1.20 ± 0.01 |
| HRR_D_D | 570.3 ± 13.5 | 341.6 ± 2.8 | 320.7 ± 10.3 | 342.1 ± 23.0 | 291.3 ± 20.9 | 297.4 ± 27.3 | 1.67 ± 0.04 | 1.78 ± 0.07 | 1.67 ± 0.12 | 1.96 ± 0.15 | 1.92 ± 0.18 |
| HRR_F_P | 498.7 ± 46.1 | 347.7 ± 15.4 | 310.9 ± 3.9 | 309.5 ± 7.9 | 230.7 ± 0.7 | 241.4 ± 3.4 | 1.43 ± 0.15 | 1.60 ± 0.15 | 1.61 ± 0.15 | 2.16 ± 0.20 | 2.07 ± 0.19 |
| HRR_P_F | 471.2 ± 11.1 | 312.6 ± 5.6 | 273.8 ± 1.3 | 273.8 ± 2.5 | 242.7 ± 17.5 | 250.4 ± 14.7 | 1.51 ± 0.04 | 1.72 ± 0.04 | 1.72 ± 0.04 | 1.94 ± 0.15 | 1.88 ± 0.12 |
| HRR_D_F | 1311.6 ± 60.8 | 956.2 ± 20.2 | 829.5 ± 46.2 | 935.5 ± 66.5 | 826.0 ± 13.6 | 809.4 ± 19.0 | 1.37 ± 0.07 | 1.58 ± 0.11 | 1.40 ± 0.12 | 1.59 ± 0.08 | 1.62 ± 0.08 |
| HRR_F_D | 1313.8 ± 158.7 | 890.3 ± 13.7 | 768.9 ± 33.5 | 846.8 ± 20.7 | 674.2 ± 7.9 | 681.2 ± 9.9 | 1.48 ± 0.18 | 1.71 ± 0.22 | 1.55 ± 0.19 | 1.95 ± 0.24 | 1.93 ± 0.23 |
| HRR_G_P | 877.8 ± 65.4 | 588.2 ± 5.0 | 525.3 ± 22.2 | 582.2 ± 18.4 | 418.1 ± 38.6 | 417.4 ± 37.8 | 1.49 ± 0.11 | 1.67 ± 0.14 | 1.51 ± 0.12 | 2.10 ± 0.25 | 2.10 ± 0.25 |
| HRR_P_G | 881.5 ± 55.1 | 569.5 ± 17.1 | 485.7 ± 18.3 | 532.8 ± 21.6 | 422.3 ± 22.3 | 423.5 ± 15.4 | 1.55 ± 0.11 | 1.81 ± 0.13 | 1.65 ± 0.12 | 2.09 ± 0.17 | 2.08 ± 0.15 |
| HRR_D_G | 2334.1 ± 197.3 | 1943.3 ± 167.3 | 1655.8 ± 69.3 | 1756.7 ± 97.7 | 1270.6 ± 24.1 | 1271.2 ± 10.5 | 1.20 ± 0.14 | 1.41 ± 0.13 | 1.33 ± 0.13 | 1.84 ± 0.16 | 1.84 ± 0.16 |
| HRR_F_F | 2472.2 ± 109.8 | 2209.4 ± 4.7 | 2150.6 ± 108.8 | 2124.5 ± 88.6 | 1801.4 ± 11.1 | 1802.2 ± 53.3 | 1.12 ± 0.05 | 1.15 ± 0.08 | 1.16 ± 0.07 | 1.37 ± 0.06 | 1.37 ± 0.07 |
| HRR_G_D | 2177.8 ± 33.4 | 1617.2 ± 37.8 | 1316.0 ± 38.8 | 1501.6 ± 12.6 | 1093.0 ± 17.8 | 1108.8 ± 25.5 | 1.35 ± 0.04 | 1.65 ± 0.05 | 1.45 ± 0.03 | 1.99 ± 0.04 | 1.96 ± 0.05 |
| HRR_H_P | 1630.9 ± 79.0 | 1220.0 ± 142.5 | 925.9 ± 5.7 | 963.4 ± 31.5 | 772.3 ± 14.9 | 771.9 ± 15.3 | 1.34 ± 0.17 | 1.76 ± 0.09 | 1.69 ± 0.10 | 2.11 ± 0.11 | 2.11 ± 0.11 |
| HRR_P_H | 1907.8 ± 673.6 | 1169.8 ± 62.4 | 863.7 ± 14.9 | 894.5 ± 75.6 | 741.2 ± 16.9 | 734.5 ± 14.5 | 1.63 ± 0.58 | 2.21 ± 0.78 | 2.13 ± 0.77 | 2.57 ± 0.91 | 2.60 ± 0.92 |
| HRR_D_H | 3847.9 ± 393.1 | 3367.4 ± 235.0 | 2758.6 ± 297.5 | 2883.6 ± 195.2 | 2142.7 ± 18.3 | 2144.7 ± 27.5 | 1.14 ± 0.14 | 1.39 ± 0.21 | 1.33 ± 0.16 | 1.80 ± 0.18 | 1.79 ± 0.18 |
| HRR_F_G | 4703.5 ± 461.3 | 4189.8 ± 81.5 | 3515.9 ± 68.0 | 3505.2 ± 270.6 | 2685.4 ± 44.2 | 2668.3 ± 43.6 | 1.12 ± 0.11 | 1.34 ± 0.13 | 1.34 ± 0.17 | 1.75 ± 0.17 | 1.76 ± 0.18 |
| HRR_G_F | 4242.6 ± 73.3 | 3529.0 ± 341.3 | 3501.3 ± 489.1 | 3395.5 ± 137.3 | 2967.0 ± 55.6 | 2999.4 ± 42.6 | 1.20 ± 0.12 | 1.21 ± 0.17 | 1.25 ± 0.05 | 1.43 ± 0.04 | 1.41 ± 0.03 |
| HRR_H_D | 3392.7 ± 70.9 | 2767.7 ± 39.6 | 2307.8 ± 302.2 | 2207.5 ± 56.3 | 1869.0 ± 14.0 | 1880.0 ± 14.5 | 1.23 ± 0.03 | 1.47 ± 0.19 | 1.54 ± 0.05 | 1.82 ± 0.04 | 1.80 ± 0.04 |
| HRR_I_P | 2563.7 ± 232.2 | 1995.8 ± 14.2 | 1535.0 ± 35.8 | 1486.6 ± 132.4 | 1114.6 ± 4.3 | 1103.6 ± 9.2 | 1.28 ± 0.12 | 1.67 ± 0.16 | 1.72 ± 0.22 | 2.30 ± 0.21 | 2.32 ± 0.21 |
| HRR_P_I | 2420.4 ± 93.1 | 2091.2 ± 32.9 | 1598.8 ± 36.7 | 1519.0 ± 46.5 | 1375.3 ± 35.1 | 1369.5 ± 40.0 | 1.16 ± 0.05 | 1.51 ± 0.07 | 1.59 ± 0.08 | 1.76 ± 0.08 | 1.77 ± 0.09 |
| HRR_D_I | 5971.0 ± 875.7 | 5212.0 ± 142.0 | 4424.3 ± 429.1 | 3862.4 ± 77.6 | 2976.8 ± 38.1 | 2977.0 ± 38.4 | 1.15 ± 0.17 | 1.35 ± 0.24 | 1.55 ± 0.23 | 2.01 ± 0.30 | 2.01 ± 0.30 |
| HRR_F_H | 7583.2 ± 840.2 | 6359.8 ± 519.6 | 5247.7 ± 365.8 | 4987.3 ± 262.6 | 3545.4 ± 14.4 | 3540.1 ± 24.2 | 1.19 ± 0.16 | 1.45 ± 0.19 | 1.52 ± 0.19 | 2.14 ± 0.24 | 2.14 ± 0.24 |
| HRR_G_G | 7509.9 ± 393.5 | 6330.4 ± 436.8 | 6251.0 ± 518.2 | 6110.6 ± 552.1 | 4045.1 ± 25.7 | 4000.5 ± 38.1 | 1.19 ± 0.10 | 1.20 ± 0.12 | 1.23 ± 0.13 | 1.86 ± 0.10 | 1.88 ± 0.10 |
| HRR_H_F | 6273.6 ± 320.6 | 5950.6 ± 406.1 | 5540.6 ± 173.3 | 4926.1 ± 35.0 | 3516.9 ± 20.7 | 3515.7 ± 3.4 | 1.05 ± 0.09 | 1.13 ± 0.07 | 1.27 ± 0.07 | 1.78 ± 0.09 | 1.78 ± 0.09 |
| HRR_I_D | 5193.3 ± 309.9 | 4292.0 ± 382.4 | 3482.6 ± 234.9 | 3447.6 ± 186.9 | 2695.9 ± 39.2 | 2699.3 ± 32.6 | 1.21 ± 0.13 | 1.49 ± 0.13 | 1.51 ± 0.12 | 1.93 ± 0.12 | 1.92 ± 0.12 |
| HRR_J_P | 3791.1 ± 39.1 | 2983.6 ± 132.3 | 2300.2 ± 63.3 | 2127.4 ± 103.1 | 1739.4 ± 71.8 | 1741.4 ± 68.5 | 1.27 ± 0.06 | 1.65 ± 0.05 | 1.78 ± 0.09 | 2.18 ± 0.09 | 2.18 ± 0.09 |
| HRR_P_J | 3455.3 ± 324.3 | 3234.9 ± 28.5 | 2414.0 ± 57.8 | 2142.2 ± 65.0 | 2076.4 ± 22.3 | 2081.0 ± 20.0 | 1.07 ± 0.10 | 1.43 ± 0.14 | 1.61 ± 0.16 | 1.66 ± 0.16 | 1.66 ± 0.16 |
| HRR_P_P_SAMECENTER | 54.3 ± 0.6 | 53.5 ± 2.0 | 51.2 ± 2.8 | 50.8 ± 1.3 | 53.1 ± 1.1 | 52.5 ± 0.4 | 1.02 ± 0.04 | 1.06 ± 0.06 | 1.07 ± 0.03 | 1.02 ± 0.02 | 1.04 ± 0.01 |
| HRR_D_P_SAMECENTER | 136.7 ± 11.5 | 133.8 ± 19.7 | 136.1 ± 16.7 | 138.2 ± 19.1 | 131.2 ± 10.1 | 121.7 ± 3.2 | 1.02 ± 0.17 | 1.00 ± 0.15 | 0.99 ± 0.16 | 1.04 ± 0.12 | 1.12 ± 0.10 |
| HRR_P_D_SAMECENTER | 131.3 ± 12.4 | 126.7 ± 7.6 | 134.8 ± 10.8 | 133.8 ± 7.7 | 116.9 ± 1.7 | 118.9 ± 3.4 | 1.04 ± 0.12 | 0.97 ± 0.12 | 0.98 ± 0.11 | 1.12 ± 0.11 | 1.10 ± 0.11 |
| HRR_D_D_SAMECENTER | 210.8 ± 6.0 | 222.7 ± 1.3 | 185.3 ± 5.9 | 183.7 ± 2.4 | 185.0 ± 29.0 | 185.5 ± 37.8 | 0.95 ± 0.03 | 1.14 ± 0.05 | 1.15 ± 0.04 | 1.14 ± 0.18 | 1.14 ± 0.23 |
| HRR_F_P_SAMECENTER | 214.7 ± 34.3 | 207.6 ± 24.6 | 199.7 ± 25.2 | 202.6 ± 33.9 | 154.5 ± 10.6 | 144.2 ± 2.4 | 1.03 ± 0.21 | 1.08 ± 0.22 | 1.06 ± 0.25 | 1.39 ± 0.24 | 1.49 ± 0.24 |
| HRR_P_F_SAMECENTER | 201.0 ± 14.6 | 197.0 ± 20.8 | 191.4 ± 14.5 | 194.2 ± 13.3 | 153.0 ± 6.3 | 148.5 ± 0.5 | 1.02 ± 0.13 | 1.05 ± 0.11 | 1.03 ± 0.10 | 1.31 ± 0.11 | 1.35 ± 0.10 |
| HRR_D_F_SAMECENTER | 361.5 ± 20.6 | 352.8 ± 25.1 | 316.8 ± 10.2 | 318.0 ± 14.7 | 278.8 ± 1.7 | 277.3 ± 1.5 | 1.02 ± 0.09 | 1.14 ± 0.07 | 1.14 ± 0.08 | 1.30 ± 0.07 | 1.30 ± 0.07 |
| HRR_F_D_SAMECENTER | 351.0 ± 6.6 | 346.4 ± 8.9 | 313.4 ± 7.1 | 311.8 ± 6.7 | 286.5 ± 8.2 | 284.2 ± 7.2 | 1.01 ± 0.03 | 1.12 ± 0.03 | 1.13 ± 0.03 | 1.23 ± 0.04 | 1.24 ± 0.04 |
| HRR_G_P_SAMECENTER | 294.7 ± 12.0 | 294.7 ± 15.4 | 269.5 ± 10.0 | 273.4 ± 9.2 | 251.2 ± 29.5 | 245.9 ± 27.0 | 1.00 ± 0.07 | 1.09 ± 0.06 | 1.08 ± 0.06 | 1.17 ± 0.15 | 1.20 ± 0.14 |
| HRR_P_G_SAMECENTER | 272.7 ± 11.2 | 277.1 ± 8.4 | 260.8 ± 10.0 | 263.2 ± 10.4 | 237.7 ± 8.1 | 233.2 ± 7.8 | 0.98 ± 0.05 | 1.05 ± 0.06 | 1.04 ± 0.06 | 1.15 ± 0.06 | 1.17 ± 0.06 |
| HRR_D_G_SAMECENTER | 607.1 ± 18.5 | 634.2 ± 29.1 | 582.2 ± 14.7 | 581.0 ± 13.9 | 563.1 ± 19.4 | 560.6 ± 15.7 | 0.96 ± 0.05 | 1.04 ± 0.04 | 1.04 ± 0.04 | 1.08 ± 0.05 | 1.08 ± 0.04 |
| HRR_F_F_SAMECENTER | 646.0 ± 15.3 | 658.9 ± 17.9 | 646.0 ± 14.3 | 633.8 ± 7.1 | 636.3 ± 6.6 | 630.4 ± 4.7 | 0.98 ± 0.04 | 1.00 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.03 |
| HRR_G_D_SAMECENTER | 653.3 ± 27.2 | 613.8 ± 9.4 | 594.4 ± 25.3 | 576.5 ± 20.7 | 564.5 ± 19.1 | 563.4 ± 14.7 | 1.06 ± 0.05 | 1.10 ± 0.07 | 1.13 ± 0.06 | 1.16 ± 0.06 | 1.16 ± 0.06 |
| HRR_H_P_SAMECENTER | 467.9 ± 5.0 | 473.6 ± 13.5 | 442.5 ± 7.8 | 468.5 ± 0.7 | 396.0 ± 8.2 | 396.7 ± 6.9 | 0.99 ± 0.03 | 1.06 ± 0.02 | 1.00 ± 0.01 | 1.18 ± 0.03 | 1.18 ± 0.02 |
| HRR_P_H_SAMECENTER | 456.3 ± 14.8 | 456.9 ± 28.1 | 449.2 ± 2.2 | 461.0 ± 13.9 | 413.3 ± 4.7 | 417.4 ± 3.7 | 1.00 ± 0.07 | 1.02 ± 0.03 | 0.99 ± 0.04 | 1.10 ± 0.04 | 1.09 ± 0.04 |
| HRR_D_H_SAMECENTER | 971.6 ± 27.6 | 967.9 ± 100.4 | 990.7 ± 78.6 | 920.8 ± 100.3 | 938.9 ± 12.5 | 936.9 ± 16.4 | 1.00 ± 0.11 | 0.98 ± 0.08 | 1.06 ± 0.12 | 1.03 ± 0.03 | 1.04 ± 0.03 |
| HRR_F_G_SAMECENTER | 1183.0 ± 68.0 | 1183.3 ± 68.9 | 1134.9 ± 43.9 | 1066.2 ± 45.7 | 1095.9 ± 7.4 | 1094.3 ± 18.8 | 1.00 ± 0.08 | 1.04 ± 0.07 | 1.11 ± 0.08 | 1.08 ± 0.06 | 1.08 ± 0.06 |
| HRR_G_F_SAMECENTER | 1185.8 ± 39.3 | 1220.8 ± 13.0 | 1162.9 ± 51.6 | 1081.1 ± 27.7 | 1089.7 ± 4.8 | 1090.7 ± 7.7 | 0.97 ± 0.03 | 1.02 ± 0.06 | 1.10 ± 0.05 | 1.09 ± 0.04 | 1.09 ± 0.04 |
| HRR_H_D_SAMECENTER | 1055.8 ± 67.6 | 1039.7 ± 69.0 | 1061.4 ± 69.5 | 979.7 ± 52.1 | 943.8 ± 14.8 | 937.7 ± 10.5 | 1.02 ± 0.09 | 0.99 ± 0.09 | 1.08 ± 0.09 | 1.12 ± 0.07 | 1.13 ± 0.07 |
| HRR_I_P_SAMECENTER | 883.8 ± 70.7 | 759.7 ± 15.2 | 828.4 ± 15.1 | 723.8 ± 22.9 | 659.2 ± 16.6 | 660.5 ± 20.9 | 1.16 ± 0.10 | 1.07 ± 0.09 | 1.22 ± 0.11 | 1.34 ± 0.11 | 1.34 ± 0.12 |
| HRR_P_I_SAMECENTER | 927.3 ± 53.8 | 836.8 ± 34.2 | 835.0 ± 60.9 | 719.8 ± 39.2 | 660.2 ± 19.7 | 668.9 ± 22.9 | 1.11 ± 0.08 | 1.11 ± 0.10 | 1.29 ± 0.10 | 1.40 ± 0.09 | 1.39 ± 0.09 |
| HRR_D_I_SAMECENTER | 1804.5 ± 65.8 | 1898.0 ± 51.0 | 1461.2 ± 75.8 | 1211.2 ± 28.3 | 1328.9 ± 37.6 | 1335.5 ± 28.9 | 0.95 ± 0.04 | 1.23 ± 0.08 | 1.49 ± 0.06 | 1.36 ± 0.06 | 1.35 ± 0.06 |
| HRR_F_H_SAMECENTER | 2020.4 ± 156.7 | 1998.4 ± 118.5 | 1673.0 ± 86.5 | 1411.8 ± 47.8 | 1534.1 ± 21.5 | 1537.2 ± 16.3 | 1.01 ± 0.10 | 1.21 ± 0.11 | 1.43 ± 0.12 | 1.32 ± 0.10 | 1.31 ± 0.10 |
| HRR_G_G_SAMECENTER | 2127.0 ± 23.9 | 2121.7 ± 33.0 | 1710.6 ± 16.1 | 1487.5 ± 10.1 | 1598.6 ± 54.1 | 1598.8 ± 57.2 | 1.00 ± 0.02 | 1.24 ± 0.02 | 1.43 ± 0.02 | 1.33 ± 0.05 | 1.33 ± 0.05 |
| HRR_H_F_SAMECENTER | 2024.3 ± 142.5 | 2076.0 ± 17.4 | 1692.2 ± 30.3 | 1410.8 ± 8.3 | 1508.8 ± 40.7 | 1507.4 ± 40.8 | 0.98 ± 0.07 | 1.20 ± 0.09 | 1.43 ± 0.10 | 1.34 ± 0.10 | 1.34 ± 0.10 |
| HRR_I_D_SAMECENTER | 1770.1 ± 24.1 | 1828.1 ± 22.8 | 1358.0 ± 47.1 | 1223.4 ± 35.4 | 1455.2 ± 276.3 | 1285.6 ± 22.8 | 0.97 ± 0.02 | 1.30 ± 0.05 | 1.45 ± 0.05 | 1.22 ± 0.23 | 1.38 ± 0.03 |
| HRR_J_P_SAMECENTER | 1485.0 ± 37.6 | 1575.6 ± 45.3 | 1175.9 ± 33.1 | 941.7 ± 32.9 | 935.9 ± 7.9 | 933.7 ± 0.4 | 0.94 ± 0.04 | 1.26 ± 0.05 | 1.58 ± 0.07 | 1.59 ± 0.04 | 1.59 ± 0.04 |
| HRR_P_J_SAMECENTER | 1470.5 ± 36.1 | 1597.3 ± 32.6 | 1132.8 ± 27.1 | 916.4 ± 31.4 | 946.6 ± 8.4 | 954.1 ± 9.6 | 0.92 ± 0.03 | 1.30 ± 0.04 | 1.60 ± 0.07 | 1.55 ± 0.04 | 1.54 ± 0.04 |
| VRR_S_S | 5.0 ± 0.3 | 5.1 ± 0.3 | 5.2 ± 0.3 | 5.0 ± 0.3 | 5.0 ± 0.3 | 4.9 ± 0.2 | 0.99 ± 0.08 | 0.97 ± 0.07 | 1.01 ± 0.08 | 1.01 ± 0.09 | 1.03 ± 0.07 |
| VRR_P_S | 26.4 ± 1.9 | 22.9 ± 1.4 | 22.3 ± 0.1 | 22.4 ± 0.1 | 24.5 ± 1.8 | 22.9 ± 1.2 | 1.15 ± 0.11 | 1.18 ± 0.09 | 1.18 ± 0.09 | 1.08 ± 0.11 | 1.15 ± 0.10 |
| VRR_S_P | 26.5 ± 2.4 | 24.0 ± 1.8 | 24.2 ± 2.0 | 24.0 ± 1.9 | 25.7 ± 2.3 | 24.3 ± 1.9 | 1.10 ± 0.13 | 1.09 ± 0.13 | 1.10 ± 0.13 | 1.03 ± 0.13 | 1.09 ± 0.13 |
| VRR_D_S | 34.2 ± 1.6 | 35.7 ± 5.2 | 32.1 ± 1.8 | 31.9 ± 1.4 | 36.7 ± 2.1 | 31.7 ± 2.1 | 0.96 ± 0.15 | 1.07 ± 0.08 | 1.07 ± 0.07 | 0.93 ± 0.07 | 1.08 ± 0.09 |
| VRR_P_P | 54.4 ± 1.5 | 40.1 ± 1.4 | 41.1 ± 4.7 | 40.6 ± 5.4 | 61.6 ± 3.6 | 44.1 ± 5.8 | 1.36 ± 0.06 | 1.32 ± 0.16 | 1.34 ± 0.18 | 0.88 ± 0.06 | 1.23 ± 0.17 |
| VRR_S_D | 33.1 ± 1.4 | 33.3 ± 3.4 | 30.4 ± 2.4 | 29.9 ± 1.9 | 35.5 ± 2.5 | 30.7 ± 2.3 | 1.00 ± 0.11 | 1.09 ± 0.10 | 1.11 ± 0.08 | 0.93 ± 0.08 | 1.08 ± 0.09 |
| VRR_D_P | 193.1 ± 10.7 | 100.5 ± 4.7 | 89.6 ± 1.6 | 89.3 ± 0.4 | 109.1 ± 20.8 | 93.0 ± 3.8 | 1.92 ± 0.14 | 2.15 ± 0.13 | 2.16 ± 0.12 | 1.77 ± 0.35 | 2.08 ± 0.14 |
| VRR_F_S | 76.7 ± 2.9 | 74.1 ± 0.9 | 66.7 ± 2.2 | 66.8 ± 2.1 | 67.9 ± 3.0 | 64.4 ± 0.9 | 1.04 ± 0.04 | 1.15 ± 0.06 | 1.15 ± 0.06 | 1.13 ± 0.07 | 1.19 ± 0.05 |
| VRR_P_D | 158.2 ± 24.3 | 106.8 ± 16.5 | 114.2 ± 28.8 | 114.2 ± 31.4 | 107.8 ± 9.1 | 101.9 ± 7.6 | 1.48 ± 0.32 | 1.38 ± 0.41 | 1.39 ± 0.44 | 1.47 ± 0.26 | 1.55 ± 0.27 |
| VRR_S_F | 75.9 ± 2.4 | 75.0 ± 3.1 | 64.8 ± 2.7 | 64.7 ± 2.8 | 70.4 ± 3.0 | 64.5 ± 2.2 | 1.01 ± 0.05 | 1.17 ± 0.06 | 1.17 ± 0.06 | 1.08 ± 0.06 | 1.18 ± 0.05 |
| VRR_D_D | 748.4 ± 42.4 | 300.5 ± 3.1 | 282.3 ± 46.5 | 226.2 ± 4.0 | 245.0 ± 16.8 | 248.0 ± 19.6 | 2.49 ± 0.14 | 2.65 ± 0.46 | 3.31 ± 0.20 | 3.05 ± 0.27 | 3.02 ± 0.29 |
| VRR_F_P | 578.5 ± 7.4 | 214.0 ± 0.8 | 183.1 ± 1.2 | 174.3 ± 0.5 | 176.8 ± 1.3 | 176.3 ± 1.9 | 2.70 ± 0.04 | 3.16 ± 0.04 | 3.32 ± 0.04 | 3.27 ± 0.05 | 3.28 ± 0.05 |
| VRR_G_S | 166.4 ± 2.2 | 157.2 ± 0.6 | 127.7 ± 1.1 | 128.0 ± 1.6 | 129.2 ± 1.4 | 130.0 ± 0.3 | 1.06 ± 0.01 | 1.30 ± 0.02 | 1.30 ± 0.02 | 1.29 ± 0.02 | 1.28 ± 0.02 |
| VRR_P_F | 521.7 ± 32.6 | 265.5 ± 11.8 | 247.8 ± 13.7 | 247.8 ± 12.5 | 246.6 ± 12.0 | 251.1 ± 14.2 | 1.97 ± 0.15 | 2.11 ± 0.18 | 2.11 ± 0.17 | 2.12 ± 0.17 | 2.08 ± 0.17 |
| VRR_S_G | 176.2 ± 6.7 | 159.8 ± 0.4 | 130.8 ± 2.8 | 130.9 ± 2.2 | 131.7 ± 4.3 | 131.8 ± 3.1 | 1.10 ± 0.04 | 1.35 ± 0.06 | 1.35 ± 0.06 | 1.34 ± 0.07 | 1.34 ± 0.06 |
| VRR_D_F | 1663.7 ± 91.5 | 929.2 ± 4.3 | 778.1 ± 56.9 | 795.5 ± 80.2 | 798.3 ± 39.8 | 796.9 ± 39.6 | 1.79 ± 0.10 | 2.14 ± 0.20 | 2.09 ± 0.24 | 2.08 ± 0.15 | 2.09 ± 0.15 |
| VRR_F_D | 1880.0 ± 186.5 | 827.5 ± 88.4 | 690.2 ± 16.0 | 489.5 ± 55.0 | 545.5 ± 117.4 | 541.0 ± 112.4 | 2.27 ± 0.33 | 2.72 ± 0.28 | 3.84 ± 0.58 | 3.45 ± 0.82 | 3.48 ± 0.80 |
| VRR_G_P | 1272.4 ± 46.4 | 546.6 ± 48.0 | 388.6 ± 9.8 | 326.3 ± 5.9 | 323.2 ± 3.7 | 320.6 ± 2.9 | 2.33 ± 0.22 | 3.27 ± 0.15 | 3.90 ± 0.16 | 3.94 ± 0.15 | 3.97 ± 0.15 |
| VRR_H_S | 329.5 ± 12.0 | 303.9 ± 4.6 | 240.3 ± 3.7 | 239.8 ± 3.1 | 236.4 ± 1.4 | 240.0 ± 0.5 | 1.08 ± 0.04 | 1.37 ± 0.05 | 1.37 ± 0.05 | 1.39 ± 0.05 | 1.37 ± 0.05 |
| VRR_P_G | 894.0 ± 67.8 | 523.9 ± 57.1 | 449.8 ± 21.4 | 434.1 ± 15.1 | 411.9 ± 56.1 | 412.2 ± 55.6 | 1.71 ± 0.23 | 1.99 ± 0.18 | 2.06 ± 0.17 | 2.17 ± 0.34 | 2.17 ± 0.34 |
| VRR_S_H | 364.1 ± 21.1 | 301.4 ± 0.8 | 241.7 ± 3.5 | 240.4 ± 1.5 | 240.1 ± 1.2 | 242.7 ± 2.1 | 1.21 ± 0.07 | 1.51 ± 0.09 | 1.51 ± 0.09 | 1.52 ± 0.09 | 1.50 ± 0.09 |
| VRR_D_G | 2706.9 ± 151.7 | 1783.9 ± 88.8 | 1751.1 ± 46.8 | 1632.0 ± 52.8 | 1611.3 ± 28.7 | 1619.0 ± 18.3 | 1.52 ± 0.11 | 1.55 ± 0.10 | 1.66 ± 0.11 | 1.68 ± 0.10 | 1.67 ± 0.10 |
| VRR_F_F | 3960.0 ± 21.2 | 2501.8 ± 36.1 | 1721.5 ± 46.3 | 1334.2 ± 19.2 | 1383.0 ± 14.5 | 1390.7 ± 4.3 | 1.58 ± 0.02 | 2.30 ± 0.06 | 2.97 ± 0.05 | 2.86 ± 0.03 | 2.85 ± 0.02 |
| VRR_G_D | 3711.8 ± 203.1 | 1598.6 ± 138.1 | 1351.8 ± 50.2 | 1064.8 ± 40.2 | 1045.9 ± 3.8 | 1042.7 ± 15.6 | 2.32 ± 0.24 | 2.75 ± 0.18 | 3.49 ± 0.23 | 3.55 ± 0.19 | 3.56 ± 0.20 |
| VRR_H_P | 2556.4 ± 164.3 | 1064.2 ± 72.2 | 863.9 ± 93.4 | 666.8 ± 19.5 | 670.1 ± 55.2 | 668.7 ± 52.9 | 2.40 ± 0.22 | 2.96 ± 0.37 | 3.83 ± 0.27 | 3.81 ± 0.40 | 3.82 ± 0.39 |
| VRR_I_S | 634.3 ± 12.6 | 552.9 ± 9.1 | 381.3 ± 1.5 | 375.6 ± 2.4 | 383.1 ± 3.3 | 383.6 ± 5.6 | 1.15 ± 0.03 | 1.66 ± 0.03 | 1.69 ± 0.04 | 1.66 ± 0.04 | 1.65 ± 0.04 |
| VRR_P_H | 1669.1 ± 94.3 | 902.0 ± 60.9 | 851.8 ± 25.6 | 834.0 ± 81.0 | 804.1 ± 101.0 | 814.2 ± 107.8 | 1.85 ± 0.16 | 1.96 ± 0.13 | 2.00 ± 0.22 | 2.08 ± 0.29 | 2.05 ± 0.29 |
| VRR_S_I | 611.3 ± 8.4 | 537.7 ± 7.2 | 379.8 ± 2.1 | 391.0 ± 12.5 | 386.1 ± 8.7 | 388.4 ± 12.4 | 1.14 ± 0.02 | 1.61 ± 0.02 | 1.56 ± 0.05 | 1.58 ± 0.04 | 1.57 ± 0.05 |
| VRR_D_H | 5776.3 ± 22.0 | 3157.9 ± 248.2 | 3073.7 ± 126.4 | 2498.5 ± 30.9 | 2552.5 ± 254.8 | 2559.3 ± 248.3 | 1.83 ± 0.14 | 1.88 ± 0.08 | 2.31 ± 0.03 | 2.26 ± 0.23 | 2.26 ± 0.22 |
| VRR_F_G | 7905.0 ± 32.2 | 5384.4 ± 362.0 | 3217.4 ± 21.9 | 2349.4 ± 95.2 | 2398.2 ± 129.5 | 2398.3 ± 141.4 | 1.47 ± 0.10 | 2.46 ± 0.02 | 3.36 ± 0.14 | 3.30 ± 0.18 | 3.30 ± 0.19 |
| VRR_G_F | 8721.4 ± 103.1 | 4186.7 ± 195.2 | 3112.8 ± 44.1 | 1863.1 ± 4.8 | 1960.1 ± 91.0 | 1951.0 ± 99.8 | 2.08 ± 0.10 | 2.80 ± 0.05 | 4.68 ± 0.06 | 4.45 ± 0.21 | 4.47 ± 0.23 |
| VRR_H_D | 7797.5 ± 70.5 | 2873.9 ± 27.6 | 2357.6 ± 82.7 | 1611.3 ± 16.8 | 1599.1 ± 2.5 | 1599.7 ± 1.9 | 2.71 ± 0.04 | 3.31 ± 0.12 | 4.84 ± 0.07 | 4.88 ± 0.04 | 4.87 ± 0.04 |
| VRR_I_P | 4947.8 ± 23.9 | 1663.9 ± 53.4 | 1303.4 ± 101.5 | 945.2 ± 23.9 | 997.4 ± 123.0 | 1002.8 ± 124.0 | 2.97 ± 0.10 | 3.80 ± 0.30 | 5.23 ± 0.13 | 4.96 ± 0.61 | 4.93 ± 0.61 |
| VRR_J_S | 1083.4 ± 82.4 | 924.6 ± 32.7 | 680.8 ± 41.3 | 583.5 ± 6.6 | 585.0 ± 9.7 | 587.8 ± 3.0 | 1.17 ± 0.10 | 1.59 ± 0.15 | 1.86 ± 0.14 | 1.85 ± 0.14 | 1.84 ± 0.14 |
| VRR_P_I | 2734.3 ± 80.7 | 1547.4 ± 95.7 | 1337.0 ± 121.2 | 1204.2 ± 54.7 | 1191.9 ± 96.1 | 1186.9 ± 97.2 | 1.77 ± 0.12 | 2.05 ± 0.19 | 2.27 ± 0.12 | 2.29 ± 0.20 | 2.30 ± 0.20 |
| VRR_S_J | 1137.8 ± 59.7 | 933.6 ± 10.5 | 644.2 ± 15.0 | 598.9 ± 10.4 | 602.4 ± 15.1 | 602.9 ± 14.8 | 1.22 ± 0.07 | 1.77 ± 0.10 | 1.90 ± 0.10 | 1.89 ± 0.11 | 1.89 ± 0.11 |
| VRR_D_I | 9304.9 ± 23.3 | 4863.1 ± 31.1 | 4687.7 ± 182.2 | 3595.2 ± 158.4 | 3619.9 ± 97.1 | 3621.4 ± 104.9 | 1.91 ± 0.01 | 1.98 ± 0.08 | 2.59 ± 0.11 | 2.57 ± 0.07 | 2.57 ± 0.07 |
| VRR_F_H | 13314.1 ± 58.0 | 8546.9 ± 115.5 | 6058.4 ± 67.2 | 4386.5 ± 500.1 | 4720.2 ± 122.3 | 4706.1 ± 128.5 | 1.56 ± 0.02 | 2.20 ± 0.03 | 3.04 ± 0.35 | 2.82 ± 0.07 | 2.83 ± 0.08 |
| VRR_G_G | 16176.5 ± 37.9 | 9959.4 ± 290.0 | 5458.7 ± 149.4 | 3626.0 ± 265.3 | 3623.8 ± 91.8 | 3622.7 ± 93.1 | 1.62 ± 0.05 | 2.96 ± 0.08 | 4.46 ± 0.33 | 4.46 ± 0.11 | 4.47 ± 0.12 |
| VRR_H_F | 16590.0 ± 134.7 | 10100.2 ± 6512.6 | 4522.3 ± 104.4 | 2950.4 ± 36.0 | 2974.8 ± 58.8 | 2970.7 ± 49.5 | 1.64 ± 1.06 | 3.67 ± 0.09 | 5.62 ± 0.08 | 5.58 ± 0.12 | 5.58 ± 0.10 |
| VRR_I_D | 13633.5 ± 36.3 | 4348.5 ± 103.1 | 3470.4 ± 58.0 | 2278.3 ± 33.3 | 2275.2 ± 87.5 | 2253.4 ± 86.2 | 3.14 ± 0.07 | 3.93 ± 0.07 | 5.98 ± 0.09 | 5.99 ± 0.23 | 6.05 ± 0.23 |
| VRR_J_P | 7785.1 ± 56.1 | 2510.6 ± 138.6 | 2142.3 ± 10.5 | 1450.4 ± 36.2 | 1469.8 ± 59.1 | 1463.0 ± 48.1 | 3.10 ± 0.17 | 3.63 ± 0.03 | 5.37 ± 0.14 | 5.30 ± 0.22 | 5.32 ± 0.18 |
| VRR_K_S | 1901.2 ± 108.0 | 1526.9 ± 41.0 | 1002.8 ± 53.0 | 863.1 ± 16.9 | 889.7 ± 15.2 | 887.7 ± 12.3 | 1.25 ± 0.08 | 1.90 ± 0.15 | 2.20 ± 0.13 | 2.14 ± 0.13 | 2.14 ± 0.13 |
| VRR_P_J | 5260.1 ± 143.8 | 2535.5 ± 161.9 | 2149.4 ± 166.1 | 1953.7 ± 40.7 | 1858.0 ± 43.5 | 1858.5 ± 55.0 | 2.07 ± 0.14 | 2.45 ± 0.20 | 2.69 ± 0.09 | 2.83 ± 0.10 | 2.83 ± 0.11 |
| VRR_S_K | 1860.1 ± 26.8 | 1656.8 ± 22.7 | 985.3 ± 39.8 | 850.3 ± 15.9 | 877.5 ± 15.5 | 868.0 ± 18.1 | 1.12 ± 0.02 | 1.89 ± 0.08 | 2.19 ± 0.05 | 2.12 ± 0.05 | 2.14 ± 0.05 |
| VRR_S_S_SAMECENTER | 4.4 ± 0.9 | 4.3 ± 0.6 | 4.1 ± 0.4 | 3.9 ± 0.3 | 3.9 ± 0.3 | 3.9 ± 0.3 | 1.02 ± 0.25 | 1.06 ± 0.24 | 1.13 ± 0.25 | 1.11 ± 0.25 | 1.13 ± 0.25 |
| VRR_P_S_SAMECENTER | 20.4 ± 1.3 | 20.9 ± 1.3 | 21.4 ± 0.3 | 21.7 ± 0.3 | 21.3 ± 0.5 | 20.6 ± 1.2 | 0.98 ± 0.09 | 0.95 ± 0.06 | 0.94 ± 0.06 | 0.96 ± 0.07 | 0.99 ± 0.09 |
| VRR_S_P_SAMECENTER | 21.7 ± 2.4 | 22.9 ± 4.0 | 21.3 ± 1.8 | 21.3 ± 1.7 | 21.0 ± 1.4 | 21.6 ± 1.7 | 0.95 ± 0.20 | 1.02 ± 0.14 | 1.02 ± 0.14 | 1.03 ± 0.13 | 1.01 ± 0.14 |
| VRR_D_S_SAMECENTER | 33.9 ± 1.7 | 35.0 ± 0.5 | 33.0 ± 2.8 | 33.2 ± 2.6 | 34.3 ± 2.7 | 33.0 ± 2.4 | 0.97 ± 0.05 | 1.03 ± 0.10 | 1.02 ± 0.10 | 0.99 ± 0.09 | 1.03 ± 0.09 |
| VRR_P_P_SAMECENTER | 44.0 ± 1.5 | 39.4 ± 1.7 | 37.1 ± 1.2 | 37.3 ± 1.1 | 53.6 ± 1.7 | 39.3 ± 0.7 | 1.12 ± 0.06 | 1.19 ± 0.06 | 1.18 ± 0.05 | 0.82 ± 0.04 | 1.12 ± 0.04 |
| VRR_S_D_SAMECENTER | 33.6 ± 2.7 | 35.5 ± 4.4 | 31.8 ± 2.7 | 32.1 ± 3.2 | 33.0 ± 2.7 | 31.9 ± 2.9 | 0.95 ± 0.14 | 1.06 ± 0.12 | 1.05 ± 0.14 | 1.02 ± 0.12 | 1.05 ± 0.13 |
| VRR_D_P_SAMECENTER | 52.2 ± 0.4 | 64.3 ± 5.5 | 51.1 ± 2.3 | 51.8 ± 1.3 | 91.8 ± 8.6 | 54.6 ± 1.3 | 0.81 ± 0.07 | 1.02 ± 0.05 | 1.01 ± 0.03 | 0.57 ± 0.05 | 0.96 ± 0.02 |
| VRR_F_S_SAMECENTER | 65.0 ± 2.9 | 62.2 ± 3.0 | 60.8 ± 3.3 | 60.4 ± 3.3 | 63.6 ± 3.4 | 61.3 ± 3.2 | 1.04 ± 0.07 | 1.07 ± 0.08 | 1.08 ± 0.08 | 1.02 ± 0.07 | 1.06 ± 0.07 |
| VRR_P_D_SAMECENTER | 51.8 ± 1.8 | 51.5 ± 1.0 | 50.8 ± 2.6 | 51.0 ± 1.3 | 78.5 ± 5.9 | 55.3 ± 2.7 | 1.01 ± 0.04 | 1.02 ± 0.06 | 1.02 ± 0.04 | 0.66 ± 0.06 | 0.94 ± 0.06 |
| VRR_S_F_SAMECENTER | 64.0 ± 3.1 | 59.8 ± 2.2 | 58.1 ± 1.8 | 60.4 ± 1.6 | 63.1 ± 3.5 | 60.9 ± 1.3 | 1.07 ± 0.07 | 1.10 ± 0.06 | 1.06 ± 0.06 | 1.01 ± 0.08 | 1.05 ± 0.06 |
| VRR_D_D_SAMECENTER | 106.6 ± 4.0 | 97.4 ± 1.4 | 100.0 ± 2.8 | 100.3 ± 2.9 | 110.6 ± 10.6 | 98.5 ± 1.4 | 1.09 ± 0.04 | 1.07 ± 0.05 | 1.06 ± 0.05 | 0.96 ± 0.10 | 1.08 ± 0.04 |
| VRR_F_P_SAMECENTER | 97.2 ± 4.2 | 86.7 ± 2.2 | 84.0 ± 0.8 | 84.5 ± 1.9 | 113.5 ± 17.3 | 88.3 ± 2.9 | 1.12 ± 0.06 | 1.16 ± 0.05 | 1.15 ± 0.06 | 0.86 ± 0.14 | 1.10 ± 0.06 |
| VRR_G_S_SAMECENTER | 64.9 ± 2.0 | 75.4 ± 16.9 | 64.8 ± 4.6 | 70.2 ± 13.0 | 101.9 ± 3.6 | 62.6 ± 4.6 | 0.86 ± 0.19 | 1.00 ± 0.08 | 0.92 ± 0.17 | 0.64 ± 0.03 | 1.04 ± 0.08 |
| VRR_P_F_SAMECENTER | 89.7 ± 2.4 | 84.6 ± 1.7 | 82.5 ± 1.3 | 82.8 ± 0.8 | 108.7 ± 3.0 | 83.6 ± 0.6 | 1.06 ± 0.04 | 1.09 ± 0.03 | 1.08 ± 0.03 | 0.83 ± 0.03 | 1.07 ± 0.03 |
| VRR_S_G_SAMECENTER | 62.8 ± 1.2 | 67.9 ± 16.3 | 63.0 ± 7.6 | 64.6 ± 6.2 | 101.4 ± 10.5 | 61.2 ± 5.7 | 0.92 ± 0.22 | 1.00 ± 0.12 | 0.97 ± 0.10 | 0.62 ± 0.07 | 1.03 ± 0.10 |
| VRR_D_F_SAMECENTER | 213.3 ± 3.8 | 194.3 ± 1.2 | 195.5 ± 2.3 | 182.7 ± 10.6 | 183.7 ± 3.1 | 186.5 ± 2.8 | 1.10 ± 0.02 | 1.09 ± 0.02 | 1.17 ± 0.07 | 1.16 ± 0.03 | 1.14 ± 0.03 |
| VRR_F_D_SAMECENTER | 216.3 ± 1.7 | 193.3 ± 1.9 | 201.6 ± 4.0 | 191.5 ± 16.2 | 195.0 ± 18.4 | 193.1 ± 13.2 | 1.12 ± 0.01 | 1.07 ± 0.02 | 1.13 ± 0.10 | 1.11 ± 0.11 | 1.12 ± 0.08 |
| VRR_G_P_SAMECENTER | 148.0 ± 6.7 | 136.5 ± 4.2 | 138.1 ± 6.5 | 155.4 ± 27.1 | 153.1 ± 41.5 | 151.5 ± 27.8 | 1.08 ± 0.06 | 1.07 ± 0.07 | 0.95 ± 0.17 | 0.97 ± 0.27 | 0.98 ± 0.18 |
| VRR_H_S_SAMECENTER | 100.9 ± 5.5 | 105.5 ± 2.5 | 97.1 ± 5.7 | 97.7 ± 6.0 | 128.4 ± 7.0 | 103.9 ± 1.1 | 0.96 ± 0.06 | 1.04 ± 0.08 | 1.03 ± 0.08 | 0.79 ± 0.06 | 0.97 ± 0.05 |
| VRR_P_G_SAMECENTER | 166.9 ± 18.3 | 146.6 ± 14.4 | 162.4 ± 27.8 | 162.2 ± 30.4 | 158.1 ± 23.2 | 158.4 ± 23.5 | 1.14 ± 0.17 | 1.03 ± 0.21 | 1.03 ± 0.22 | 1.06 ± 0.19 | 1.05 ± 0.19 |
| VRR_S_H_SAMECENTER | 95.6 ± 6.0 | 102.2 ± 5.8 | 95.2 ± 6.4 | 94.7 ± 5.1 | 127.5 ± 1.5 | 100.9 ± 7.3 | 0.93 ± 0.08 | 1.00 ± 0.09 | 1.01 ± 0.08 | 0.75 ± 0.05 | 0.95 ± 0.09 |
| VRR_D_G_SAMECENTER | 497.6 ± 38.4 | 455.2 ± 20.8 | 450.2 ± 14.6 | 417.6 ± 62.4 | 393.5 ± 37.4 | 396.0 ± 44.6 | 1.09 ± 0.10 | 1.11 ± 0.09 | 1.19 ± 0.20 | 1.26 ± 0.15 | 1.26 ± 0.17 |
| VRR_F_F_SAMECENTER | 554.9 ± 59.4 | 533.9 ± 51.2 | 510.0 ± 14.1 | 444.1 ± 16.2 | 439.8 ± 17.4 | 441.5 ± 21.8 | 1.04 ± 0.15 | 1.09 ± 0.12 | 1.25 ± 0.14 | 1.26 ± 0.14 | 1.26 ± 0.15 |
| VRR_G_D_SAMECENTER | 454.5 ± 12.7 | 442.9 ± 7.8 | 448.9 ± 2.9 | 361.7 ± 7.0 | 365.6 ± 6.5 | 364.8 ± 6.9 | 1.03 ± 0.03 | 1.01 ± 0.03 | 1.26 ± 0.04 | 1.24 ± 0.04 | 1.25 ± 0.04 |
| VRR_H_P_SAMECENTER | 341.5 ± 4.7 | 311.9 ± 5.0 | 307.9 ± 5.5 | 245.6 ± 17.7 | 256.1 ± 19.2 | 258.5 ± 19.6 | 1.09 ± 0.02 | 1.11 ± 0.02 | 1.39 ± 0.10 | 1.33 ± 0.10 | 1.32 ± 0.10 |
| VRR_I_S_SAMECENTER | 206.7 ± 18.2 | 178.6 ± 21.3 | 186.7 ± 29.6 | 271.0 ± 15.6 | 273.3 ± 17.7 | 270.9 ± 9.3 | 1.16 ± 0.17 | 1.11 ± 0.20 | 0.76 ± 0.08 | 0.76 ± 0.08 | 0.76 ± 0.07 |
| VRR_P_H_SAMECENTER | 349.3 ± 5.7 | 303.7 ± 0.6 | 325.1 ± 24.1 | 240.4 ± 5.4 | 242.6 ± 7.7 | 240.1 ± 9.7 | 1.15 ± 0.02 | 1.07 ± 0.08 | 1.45 ± 0.04 | 1.44 ± 0.05 | 1.45 ± 0.06 |
| VRR_S_I_SAMECENTER | 185.0 ± 14.0 | 162.0 ± 8.0 | 157.7 ± 1.3 | 215.0 ± 46.4 | 219.2 ± 51.1 | 219.2 ± 50.5 | 1.14 ± 0.10 | 1.17 ± 0.09 | 0.86 ± 0.20 | 0.84 ± 0.21 | 0.84 ± 0.20 |
| VRR_D_H_SAMECENTER | 863.1 ± 11.5 | 880.1 ± 46.4 | 813.4 ± 47.6 | 735.5 ± 2.8 | 730.4 ± 27.4 | 733.2 ± 21.9 | 0.98 ± 0.05 | 1.06 ± 0.06 | 1.17 ± 0.02 | 1.18 ± 0.05 | 1.18 ± 0.04 |
| VRR_F_G_SAMECENTER | 1002.6 ± 44.9 | 982.9 ± 20.2 | 993.6 ± 31.1 | 898.8 ± 38.4 | 899.7 ± 26.2 | 884.0 ± 32.1 | 1.02 ± 0.05 | 1.01 ± 0.06 | 1.12 ± 0.07 | 1.11 ± 0.06 | 1.13 ± 0.07 |
| VRR_G_F_SAMECENTER | 974.1 ± 12.8 | 975.7 ± 34.9 | 1004.6 ± 30.5 | 946.0 ± 56.4 | 889.9 ± 12.1 | 897.5 ± 18.4 | 1.00 ± 0.04 | 0.97 ± 0.03 | 1.03 ± 0.06 | 1.09 ± 0.02 | 1.09 ± 0.03 |
| VRR_H_D_SAMECENTER | 825.3 ± 26.6 | 810.2 ± 19.1 | 819.3 ± 39.2 | 784.4 ± 30.4 | 801.1 ± 65.9 | 807.2 ± 73.6 | 1.02 ± 0.04 | 1.01 ± 0.06 | 1.05 ± 0.05 | 1.03 ± 0.09 | 1.02 ± 0.10 |
| VRR_I_P_SAMECENTER | 559.7 ± 13.4 | 538.8 ± 30.9 | 537.2 ± 12.0 | 523.2 ± 22.7 | 521.3 ± 5.7 | 519.3 ± 4.6 | 1.04 ± 0.06 | 1.04 ± 0.03 | 1.07 ± 0.05 | 1.07 ± 0.03 | 1.08 ± 0.03 |
| VRR_J_S_SAMECENTER | 405.7 ± 19.2 | 488.2 ± 17.4 | 468.0 ± 17.6 | 409.7 ± 23.0 | 374.3 ± 23.3 | 375.3 ± 23.0 | 0.83 ± 0.05 | 0.87 ± 0.05 | 0.99 ± 0.07 | 1.08 ± 0.08 | 1.08 ± 0.08 |
| VRR_P_I_SAMECENTER | 646.7 ± 22.8 | 569.3 ± 50.5 | 544.2 ± 37.6 | 547.1 ± 17.4 | 592.9 ± 97.0 | 543.6 ± 25.6 | 1.14 ± 0.11 | 1.19 ± 0.09 | 1.18 ± 0.06 | 1.09 ± 0.18 | 1.19 ± 0.07 |
| VRR_S_J_SAMECENTER | 445.4 ± 41.5 | 461.2 ± 62.9 | 451.7 ± 69.1 | 364.3 ± 57.6 | 343.4 ± 49.6 | 347.9 ± 58.0 | 0.97 ± 0.16 | 0.99 ± 0.18 | 1.22 ± 0.22 | 1.30 ± 0.22 | 1.28 ± 0.24 |
| VRR_D_I_SAMECENTER | 1476.8 ± 21.2 | 1474.6 ± 39.8 | 1483.4 ± 99.0 | 1384.4 ± 60.8 | 1470.5 ± 47.7 | 1467.6 ± 53.8 | 1.00 ± 0.03 | 1.00 ± 0.07 | 1.07 ± 0.05 | 1.00 ± 0.04 | 1.01 ± 0.04 |
| VRR_F_H_SAMECENTER | 1671.4 ± 70.5 | 1675.1 ± 39.6 | 1687.5 ± 89.7 | 1940.2 ± 132.7 | 1858.4 ± 91.2 | 1864.5 ± 88.1 | 1.00 ± 0.05 | 0.99 ± 0.07 | 0.86 ± 0.07 | 0.90 ± 0.06 | 0.90 ± 0.06 |
| VRR_G_G_SAMECENTER | 1745.8 ± 63.2 | 1760.8 ± 26.1 | 1802.1 ± 22.0 | 1725.5 ± 7.7 | 1744.2 ± 26.2 | 1738.5 ± 18.9 | 0.99 ± 0.04 | 0.97 ± 0.04 | 1.01 ± 0.04 | 1.00 ± 0.04 | 1.00 ± 0.04 |
| VRR_H_F_SAMECENTER | 1633.9 ± 81.4 | 1613.3 ± 77.8 | 1615.6 ± 57.5 | 1601.5 ± 48.7 | 1657.6 ± 26.8 | 1657.2 ± 31.3 | 1.01 ± 0.07 | 1.01 ± 0.06 | 1.02 ± 0.06 | 0.99 ± 0.05 | 0.99 ± 0.05 |
| VRR_I_D_SAMECENTER | 1429.1 ± 45.1 | 1443.0 ± 52.6 | 1502.9 ± 32.2 | 1441.5 ± 45.7 | 1422.4 ± 107.1 | 1434.9 ± 102.5 | 0.99 ± 0.05 | 0.95 ± 0.04 | 0.99 ± 0.04 | 1.00 ± 0.08 | 1.00 ± 0.08 |
| VRR_J_P_SAMECENTER | 1144.4 ± 27.8 | 1038.0 ± 29.6 | 1037.5 ± 26.1 | 1035.6 ± 23.7 | 1007.5 ± 32.4 | 1008.5 ± 31.3 | 1.10 ± 0.04 | 1.10 ± 0.04 | 1.11 ± 0.04 | 1.14 ± 0.05 | 1.13 ± 0.04 |
| VRR_K_S_SAMECENTER | 924.1 ± 59.7 | 993.1 ± 23.0 | 546.5 ± 58.3 | 383.9 ± 18.9 | 383.3 ± 20.8 | 382.5 ± 18.9 | 0.93 ± 0.06 | 1.69 ± 0.21 | 2.41 ± 0.20 | 2.41 ± 0.20 | 2.42 ± 0.20 |
| VRR_P_J_SAMECENTER | 1078.5 ± 96.3 | 1107.3 ± 48.5 | 1134.0 ± 131.0 | 1085.0 ± 4.2 | 1146.6 ± 9.9 | 1145.2 ± 10.2 | 0.97 ± 0.10 | 0.95 ± 0.14 | 0.99 ± 0.09 | 0.94 ± 0.08 | 0.94 ± 0.08 |
| VRR_S_K_SAMECENTER | 893.3 ± 56.7 | 956.4 ± 62.0 | 509.3 ± 10.7 | 404.2 ± 27.4 | 402.5 ± 11.9 | 403.5 ± 12.7 | 0.93 ± 0.08 | 1.75 ± 0.12 | 2.21 ± 0.21 | 2.22 ± 0.16 | 2.21 ± 0.16 |

### Per kernel: float, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 143.6 ± 5.0 | 132.2 ± 3.4 | 135.2 ± 5.0 | 135.4 ± 4.9 | 118.4 ± 0.9 | 120.2 ± 0.9 | 1.09 ± 0.05 | 1.06 ± 0.05 | 1.06 ± 0.05 | 1.21 ± 0.04 | 1.19 ± 0.04 |
| HRR_D_P | 271.6 ± 15.3 | 269.4 ± 14.8 | 242.8 ± 8.4 | 243.3 ± 8.2 | 213.4 ± 5.6 | 212.9 ± 5.0 | 1.01 ± 0.08 | 1.12 ± 0.07 | 1.12 ± 0.07 | 1.27 ± 0.08 | 1.28 ± 0.08 |
| HRR_P_D | 237.7 ± 1.7 | 233.5 ± 2.1 | 220.9 ± 4.7 | 225.1 ± 6.0 | 215.6 ± 6.7 | 209.3 ± 6.4 | 1.02 ± 0.01 | 1.08 ± 0.02 | 1.06 ± 0.03 | 1.10 ± 0.03 | 1.14 ± 0.04 |
| HRR_D_D | 991.9 ± 23.6 | 574.8 ± 27.2 | 533.1 ± 25.0 | 577.1 ± 38.5 | 447.6 ± 9.0 | 452.6 ± 17.6 | 1.73 ± 0.09 | 1.86 ± 0.10 | 1.72 ± 0.12 | 2.22 ± 0.07 | 2.19 ± 0.10 |
| HRR_F_P | 809.2 ± 99.3 | 552.1 ± 44.6 | 458.0 ± 11.4 | 458.7 ± 13.8 | 376.5 ± 1.4 | 395.5 ± 8.9 | 1.47 ± 0.22 | 1.77 ± 0.22 | 1.76 ± 0.22 | 2.15 ± 0.26 | 2.05 ± 0.26 |
| HRR_P_F | 799.7 ± 16.5 | 534.9 ± 20.7 | 482.9 ± 14.4 | 475.4 ± 17.6 | 393.2 ± 2.4 | 401.0 ± 6.5 | 1.49 ± 0.07 | 1.66 ± 0.06 | 1.68 ± 0.07 | 2.03 ± 0.04 | 1.99 ± 0.05 |
| HRR_D_F | 2084.5 ± 88.4 | 1572.9 ± 22.9 | 1323.8 ± 70.5 | 1333.6 ± 111.7 | 1126.9 ± 14.1 | 1109.5 ± 23.9 | 1.33 ± 0.06 | 1.57 ± 0.11 | 1.56 ± 0.15 | 1.85 ± 0.08 | 1.88 ± 0.09 |
| HRR_F_D | 2210.3 ± 283.8 | 1477.1 ± 34.3 | 1231.9 ± 43.1 | 1296.5 ± 52.3 | 990.4 ± 17.7 | 995.1 ± 12.1 | 1.50 ± 0.20 | 1.79 ± 0.24 | 1.70 ± 0.23 | 2.23 ± 0.29 | 2.22 ± 0.29 |
| HRR_G_P | 1595.2 ± 172.9 | 1094.1 ± 33.7 | 970.0 ± 28.5 | 993.4 ± 72.2 | 740.7 ± 91.2 | 699.7 ± 28.4 | 1.46 ± 0.16 | 1.64 ± 0.18 | 1.61 ± 0.21 | 2.15 ± 0.35 | 2.28 ± 0.26 |
| HRR_P_G | 1645.3 ± 110.8 | 1064.9 ± 11.5 | 832.5 ± 3.5 | 901.1 ± 44.7 | 699.3 ± 8.0 | 695.6 ± 15.5 | 1.55 ± 0.11 | 1.98 ± 0.13 | 1.83 ± 0.15 | 2.35 ± 0.16 | 2.37 ± 0.17 |
| HRR_D_G | 3736.1 ± 309.7 | 2913.7 ± 237.6 | 2416.9 ± 161.1 | 2595.1 ± 143.2 | 1791.3 ± 15.1 | 1783.8 ± 12.3 | 1.28 ± 0.15 | 1.55 ± 0.16 | 1.44 ± 0.14 | 2.09 ± 0.17 | 2.09 ± 0.17 |
| HRR_F_F | 3970.6 ± 267.6 | 3380.0 ± 130.4 | 3071.5 ± 69.3 | 3055.3 ± 158.2 | 2454.7 ± 38.0 | 2417.2 ± 36.3 | 1.17 ± 0.09 | 1.29 ± 0.09 | 1.30 ± 0.11 | 1.62 ± 0.11 | 1.64 ± 0.11 |
| HRR_G_D | 3903.4 ± 12.5 | 2624.6 ± 90.6 | 2049.1 ± 74.8 | 2366.9 ± 34.3 | 1647.1 ± 27.7 | 1656.9 ± 16.7 | 1.49 ± 0.05 | 1.90 ± 0.07 | 1.65 ± 0.02 | 2.37 ± 0.04 | 2.36 ± 0.02 |
| HRR_H_P | 2968.1 ± 213.8 | 2095.1 ± 292.5 | 1560.5 ± 98.9 | 1597.3 ± 28.0 | 1240.5 ± 10.8 | 1245.1 ± 6.5 | 1.42 ± 0.22 | 1.90 ± 0.18 | 1.86 ± 0.14 | 2.39 ± 0.17 | 2.38 ± 0.17 |
| HRR_P_H | 3126.6 ± 789.0 | 2175.5 ± 147.7 | 1574.6 ± 94.9 | 1448.8 ± 125.5 | 1240.3 ± 21.5 | 1231.3 ± 34.0 | 1.44 ± 0.38 | 1.99 ± 0.52 | 2.16 ± 0.58 | 2.52 ± 0.64 | 2.54 ± 0.64 |
| HRR_D_H | 6266.0 ± 675.5 | 5233.3 ± 245.4 | 4057.9 ± 345.4 | 4269.0 ± 309.8 | 3119.2 ± 80.2 | 3642.0 ± 816.5 | 1.20 ± 0.14 | 1.54 ± 0.21 | 1.47 ± 0.19 | 2.01 ± 0.22 | 1.72 ± 0.43 |
| HRR_F_G | 7493.4 ± 638.1 | 6345.3 ± 135.3 | 4963.2 ± 49.2 | 4934.2 ± 361.5 | 3853.3 ± 25.4 | 3872.3 ± 20.0 | 1.18 ± 0.10 | 1.51 ± 0.13 | 1.52 ± 0.17 | 1.94 ± 0.17 | 1.94 ± 0.17 |
| HRR_G_F | 6963.5 ± 182.7 | 5660.3 ± 690.0 | 4929.2 ± 720.4 | 4758.8 ± 191.5 | 3937.3 ± 58.6 | 3963.1 ± 61.6 | 1.23 ± 0.15 | 1.41 ± 0.21 | 1.46 ± 0.07 | 1.77 ± 0.05 | 1.76 ± 0.05 |
| HRR_H_D | 5795.2 ± 62.5 | 4728.0 ± 48.9 | 3748.4 ± 507.5 | 3587.9 ± 81.5 | 2895.1 ± 15.2 | 2900.9 ± 83.4 | 1.23 ± 0.02 | 1.55 ± 0.21 | 1.62 ± 0.04 | 2.00 ± 0.02 | 2.00 ± 0.06 |
| HRR_I_P | 4687.3 ± 494.1 | 3524.2 ± 63.7 | 2534.7 ± 93.8 | 2497.9 ± 192.0 | 1920.3 ± 27.1 | 1915.1 ± 14.4 | 1.33 ± 0.14 | 1.85 ± 0.21 | 1.88 ± 0.24 | 2.44 ± 0.26 | 2.45 ± 0.26 |
| HRR_P_I | 4419.1 ± 172.3 | 3797.0 ± 25.7 | 2629.3 ± 82.8 | 2506.2 ± 65.4 | 2168.7 ± 55.4 | 2161.4 ± 62.8 | 1.16 ± 0.05 | 1.68 ± 0.08 | 1.76 ± 0.08 | 2.04 ± 0.09 | 2.04 ± 0.10 |
| HRR_D_I | 9753.8 ± 1303.0 | 8260.4 ± 164.0 | 6408.3 ± 511.8 | 5658.5 ± 89.9 | 4639.5 ± 46.5 | 4566.0 ± 55.2 | 1.18 ± 0.16 | 1.52 ± 0.24 | 1.72 ± 0.23 | 2.10 ± 0.28 | 2.14 ± 0.29 |
| HRR_F_H | 12526.8 ± 1595.3 | 9856.5 ± 598.1 | 7557.4 ± 290.7 | 7158.5 ± 642.9 | 5492.6 ± 31.2 | 5448.1 ± 118.0 | 1.27 ± 0.18 | 1.66 ± 0.22 | 1.75 ± 0.27 | 2.28 ± 0.29 | 2.30 ± 0.30 |
| HRR_G_G | 12167.1 ± 769.4 | 9741.1 ± 522.4 | 8676.1 ± 814.9 | 8412.5 ± 700.8 | 6003.5 ± 56.6 | 6063.9 ± 122.3 | 1.25 ± 0.10 | 1.40 ± 0.16 | 1.45 ± 0.15 | 2.03 ± 0.13 | 2.01 ± 0.13 |
| HRR_H_F | 10451.7 ± 522.9 | 9397.2 ± 492.5 | 7965.2 ± 176.4 | 7067.5 ± 244.0 | 5341.5 ± 61.2 | 5272.6 ± 1.8 | 1.11 ± 0.08 | 1.31 ± 0.07 | 1.48 ± 0.09 | 1.96 ± 0.10 | 1.98 ± 0.10 |
| HRR_I_D | 8880.1 ± 359.1 | 7261.0 ± 535.0 | 5467.8 ± 423.7 | 5420.9 ± 225.1 | 4192.9 ± 33.5 | 4199.4 ± 23.6 | 1.22 ± 0.10 | 1.62 ± 0.14 | 1.64 ± 0.09 | 2.12 ± 0.09 | 2.11 ± 0.09 |
| HRR_J_P | 6940.2 ± 121.0 | 5344.2 ± 224.4 | 3901.1 ± 126.1 | 3681.3 ± 289.3 | 3211.8 ± 52.2 | 3604.2 ± 662.2 | 1.30 ± 0.06 | 1.78 ± 0.07 | 1.89 ± 0.15 | 2.16 ± 0.05 | 1.93 ± 0.36 |
| HRR_P_J | 6277.7 ± 734.9 | 5626.0 ± 106.4 | 4035.0 ± 84.5 | 3620.9 ± 187.9 | 3482.5 ± 33.8 | 3481.0 ± 48.8 | 1.12 ± 0.13 | 1.56 ± 0.19 | 1.73 ± 0.22 | 1.80 ± 0.21 | 1.80 ± 0.21 |
| HRR_P_P_SAMECENTER | 96.5 ± 7.2 | 94.2 ± 7.1 | 90.7 ± 7.0 | 91.1 ± 6.0 | 83.5 ± 6.6 | 88.0 ± 1.0 | 1.02 ± 0.11 | 1.06 ± 0.11 | 1.06 ± 0.11 | 1.15 ± 0.13 | 1.10 ± 0.08 |
| HRR_D_P_SAMECENTER | 195.4 ± 4.2 | 196.7 ± 2.4 | 197.9 ± 6.1 | 196.5 ± 7.4 | 173.8 ± 10.1 | 164.3 ± 5.5 | 0.99 ± 0.02 | 0.99 ± 0.04 | 0.99 ± 0.04 | 1.12 ± 0.07 | 1.19 ± 0.05 |
| HRR_P_D_SAMECENTER | 193.3 ± 14.2 | 192.8 ± 13.4 | 192.6 ± 10.3 | 194.6 ± 9.4 | 163.1 ± 4.3 | 165.6 ± 6.7 | 1.00 ± 0.10 | 1.00 ± 0.09 | 0.99 ± 0.09 | 1.19 ± 0.09 | 1.17 ± 0.10 |
| HRR_D_D_SAMECENTER | 299.7 ± 9.4 | 316.2 ± 5.7 | 265.0 ± 12.5 | 265.7 ± 13.5 | 243.7 ± 7.6 | 237.0 ± 5.3 | 0.95 ± 0.03 | 1.13 ± 0.06 | 1.13 ± 0.07 | 1.23 ± 0.05 | 1.26 ± 0.05 |
| HRR_F_P_SAMECENTER | 273.3 ± 24.9 | 276.1 ± 13.4 | 268.9 ± 13.9 | 270.4 ± 10.7 | 217.0 ± 2.4 | 212.9 ± 3.1 | 0.99 ± 0.10 | 1.02 ± 0.11 | 1.01 ± 0.10 | 1.26 ± 0.12 | 1.28 ± 0.12 |
| HRR_P_F_SAMECENTER | 278.5 ± 8.5 | 272.3 ± 11.3 | 260.1 ± 2.6 | 262.3 ± 2.6 | 229.7 ± 14.1 | 234.5 ± 14.5 | 1.02 ± 0.05 | 1.07 ± 0.03 | 1.06 ± 0.03 | 1.21 ± 0.08 | 1.19 ± 0.08 |
| HRR_D_F_SAMECENTER | 487.4 ± 19.0 | 495.9 ± 16.7 | 452.3 ± 6.1 | 451.0 ± 12.5 | 390.6 ± 6.8 | 390.7 ± 2.1 | 0.98 ± 0.05 | 1.08 ± 0.04 | 1.08 ± 0.05 | 1.25 ± 0.05 | 1.25 ± 0.05 |
| HRR_F_D_SAMECENTER | 492.4 ± 17.2 | 487.5 ± 26.2 | 450.6 ± 12.7 | 451.3 ± 14.8 | 399.6 ± 7.0 | 392.2 ± 5.0 | 1.01 ± 0.06 | 1.09 ± 0.05 | 1.09 ± 0.05 | 1.23 ± 0.05 | 1.26 ± 0.05 |
| HRR_G_P_SAMECENTER | 424.0 ± 13.2 | 422.2 ± 16.2 | 405.6 ± 14.8 | 409.7 ± 12.6 | 350.8 ± 20.3 | 351.7 ± 24.2 | 1.00 ± 0.05 | 1.05 ± 0.05 | 1.03 ± 0.05 | 1.21 ± 0.08 | 1.21 ± 0.09 |
| HRR_P_G_SAMECENTER | 405.6 ± 11.8 | 419.1 ± 18.7 | 415.3 ± 25.5 | 409.7 ± 29.1 | 347.4 ± 12.2 | 346.3 ± 16.5 | 0.97 ± 0.05 | 0.98 ± 0.07 | 0.99 ± 0.08 | 1.17 ± 0.05 | 1.17 ± 0.07 |
| HRR_D_G_SAMECENTER | 842.6 ± 50.9 | 874.9 ± 40.0 | 832.6 ± 22.1 | 793.7 ± 17.8 | 767.9 ± 15.2 | 766.9 ± 11.6 | 0.96 ± 0.07 | 1.01 ± 0.07 | 1.06 ± 0.07 | 1.10 ± 0.07 | 1.10 ± 0.07 |
| HRR_F_F_SAMECENTER | 895.8 ± 6.8 | 910.0 ± 15.4 | 925.0 ± 4.7 | 839.0 ± 2.5 | 844.1 ± 9.1 | 838.3 ± 8.3 | 0.98 ± 0.02 | 0.97 ± 0.01 | 1.07 ± 0.01 | 1.06 ± 0.01 | 1.07 ± 0.01 |
| HRR_G_D_SAMECENTER | 907.8 ± 35.0 | 892.9 ± 41.8 | 852.7 ± 50.0 | 790.1 ± 37.0 | 760.1 ± 11.8 | 760.3 ± 4.2 | 1.02 ± 0.06 | 1.06 ± 0.07 | 1.15 ± 0.07 | 1.19 ± 0.05 | 1.19 ± 0.05 |
| HRR_H_P_SAMECENTER | 663.6 ± 34.3 | 694.0 ± 30.4 | 683.1 ± 8.0 | 650.0 ± 19.1 | 583.7 ± 2.4 | 590.7 ± 1.4 | 0.96 ± 0.06 | 0.97 ± 0.05 | 1.02 ± 0.06 | 1.14 ± 0.06 | 1.12 ± 0.06 |
| HRR_P_H_SAMECENTER | 712.4 ± 31.4 | 691.5 ± 35.4 | 700.8 ± 20.7 | 657.7 ± 28.6 | 605.6 ± 11.2 | 605.9 ± 3.8 | 1.03 ± 0.07 | 1.02 ± 0.05 | 1.08 ± 0.07 | 1.18 ± 0.06 | 1.18 ± 0.05 |
| HRR_D_H_SAMECENTER | 1375.0 ± 86.0 | 1442.5 ± 145.0 | 1497.7 ± 141.5 | 1295.8 ± 128.2 | 1246.3 ± 11.3 | 1246.9 ± 21.7 | 0.95 ± 0.11 | 0.92 ± 0.10 | 1.06 ± 0.12 | 1.10 ± 0.07 | 1.10 ± 0.07 |
| HRR_F_G_SAMECENTER | 1666.1 ± 163.0 | 1709.1 ± 159.0 | 1675.3 ± 137.2 | 1473.0 ± 102.1 | 1400.4 ± 11.0 | 1403.5 ± 19.8 | 0.97 ± 0.13 | 0.99 ± 0.13 | 1.13 ± 0.14 | 1.19 ± 0.12 | 1.19 ± 0.12 |
| HRR_G_F_SAMECENTER | 1722.5 ± 83.4 | 1798.5 ± 31.9 | 1738.4 ± 68.8 | 1510.6 ± 26.8 | 1407.2 ± 11.5 | 1412.3 ± 3.4 | 0.96 ± 0.05 | 0.99 ± 0.06 | 1.14 ± 0.06 | 1.22 ± 0.06 | 1.22 ± 0.06 |
| HRR_H_D_SAMECENTER | 1523.0 ± 147.3 | 1534.7 ± 143.1 | 1587.9 ± 143.2 | 1372.3 ± 96.9 | 1255.3 ± 10.3 | 1248.6 ± 12.6 | 0.99 ± 0.13 | 0.96 ± 0.13 | 1.11 ± 0.13 | 1.21 ± 0.12 | 1.22 ± 0.12 |
| HRR_I_P_SAMECENTER | 1391.4 ± 88.1 | 1247.3 ± 6.2 | 1336.1 ± 17.1 | 1164.8 ± 29.9 | 953.2 ± 27.3 | 959.9 ± 25.1 | 1.12 ± 0.07 | 1.04 ± 0.07 | 1.19 ± 0.08 | 1.46 ± 0.10 | 1.45 ± 0.10 |
| HRR_P_I_SAMECENTER | 1436.4 ± 96.6 | 1378.9 ± 79.7 | 1346.7 ± 85.7 | 1122.6 ± 72.5 | 966.4 ± 11.4 | 967.6 ± 3.6 | 1.04 ± 0.09 | 1.07 ± 0.10 | 1.28 ± 0.12 | 1.49 ± 0.10 | 1.48 ± 0.10 |
| HRR_D_I_SAMECENTER | 2767.8 ± 180.1 | 2951.6 ± 101.0 | 2102.0 ± 11.1 | 1685.9 ± 33.3 | 1786.5 ± 19.8 | 1771.3 ± 19.3 | 0.94 ± 0.07 | 1.32 ± 0.09 | 1.64 ± 0.11 | 1.55 ± 0.10 | 1.56 ± 0.10 |
| HRR_F_H_SAMECENTER | 2993.4 ± 262.0 | 2925.3 ± 256.1 | 2332.2 ± 204.7 | 1907.2 ± 54.1 | 2001.6 ± 21.5 | 2000.1 ± 9.4 | 1.02 ± 0.13 | 1.28 ± 0.16 | 1.57 ± 0.14 | 1.50 ± 0.13 | 1.50 ± 0.13 |
| HRR_G_G_SAMECENTER | 3192.7 ± 93.9 | 3112.4 ± 6.9 | 2388.7 ± 37.9 | 1970.4 ± 49.9 | 2056.5 ± 58.3 | 2070.3 ± 62.1 | 1.03 ± 0.03 | 1.34 ± 0.04 | 1.62 ± 0.06 | 1.55 ± 0.06 | 1.54 ± 0.06 |
| HRR_H_F_SAMECENTER | 2996.7 ± 277.9 | 3103.6 ± 74.4 | 2450.7 ± 51.2 | 1916.3 ± 3.6 | 2009.4 ± 29.3 | 1996.2 ± 44.4 | 0.97 ± 0.09 | 1.22 ± 0.12 | 1.56 ± 0.15 | 1.49 ± 0.14 | 1.50 ± 0.14 |
| HRR_I_D_SAMECENTER | 2617.5 ± 45.2 | 2774.7 ± 169.3 | 1917.1 ± 125.8 | 1656.7 ± 43.9 | 1907.8 ± 287.2 | 1721.3 ± 33.3 | 0.94 ± 0.06 | 1.37 ± 0.09 | 1.58 ± 0.05 | 1.37 ± 0.21 | 1.52 ± 0.04 |
| HRR_J_P_SAMECENTER | 2376.8 ± 9.6 | 2522.5 ± 20.8 | 1842.6 ± 83.2 | 1394.1 ± 62.9 | 1374.6 ± 3.9 | 1376.8 ± 7.8 | 0.94 ± 0.01 | 1.29 ± 0.06 | 1.70 ± 0.08 | 1.73 ± 0.01 | 1.73 ± 0.01 |
| HRR_P_J_SAMECENTER | 2369.2 ± 98.5 | 2641.4 ± 81.6 | 1852.5 ± 29.8 | 1388.1 ± 77.6 | 1447.4 ± 91.6 | 1387.5 ± 33.5 | 0.90 ± 0.05 | 1.28 ± 0.06 | 1.71 ± 0.12 | 1.64 ± 0.12 | 1.71 ± 0.08 |
| VRR_S_S | 10.5 ± 0.5 | 10.2 ± 0.5 | 10.4 ± 0.4 | 9.9 ± 0.1 | 10.0 ± 0.1 | 10.1 ± 0.2 | 1.04 ± 0.07 | 1.01 ± 0.06 | 1.06 ± 0.05 | 1.05 ± 0.05 | 1.04 ± 0.06 |
| VRR_P_S | 52.8 ± 5.1 | 46.9 ± 4.2 | 49.1 ± 4.5 | 49.0 ± 4.0 | 52.2 ± 4.7 | 49.4 ± 4.3 | 1.13 ± 0.15 | 1.08 ± 0.14 | 1.08 ± 0.14 | 1.01 ± 0.13 | 1.07 ± 0.14 |
| VRR_S_P | 57.9 ± 1.6 | 52.0 ± 0.1 | 51.9 ± 0.2 | 52.6 ± 0.1 | 57.0 ± 1.1 | 51.9 ± 0.5 | 1.11 ± 0.03 | 1.12 ± 0.03 | 1.10 ± 0.03 | 1.02 ± 0.03 | 1.12 ± 0.03 |
| VRR_D_S | 75.1 ± 7.2 | 73.4 ± 10.7 | 66.0 ± 8.9 | 70.9 ± 7.6 | 79.2 ± 7.7 | 70.9 ± 7.8 | 1.02 ± 0.18 | 1.14 ± 0.19 | 1.06 ± 0.15 | 0.95 ± 0.13 | 1.06 ± 0.15 |
| VRR_P_P | 105.0 ± 2.0 | 91.0 ± 3.1 | 95.8 ± 5.5 | 94.9 ± 4.4 | 117.5 ± 2.3 | 97.8 ± 4.6 | 1.15 ± 0.04 | 1.10 ± 0.07 | 1.11 ± 0.06 | 0.89 ± 0.02 | 1.07 ± 0.05 |
| VRR_S_D | 69.3 ± 6.2 | 74.2 ± 3.2 | 66.8 ± 6.3 | 65.6 ± 5.8 | 74.9 ± 5.5 | 66.3 ± 6.8 | 0.93 ± 0.09 | 1.04 ± 0.13 | 1.06 ± 0.13 | 0.93 ± 0.11 | 1.05 ± 0.14 |
| VRR_D_P | 376.6 ± 28.7 | 208.4 ± 3.9 | 194.6 ± 7.4 | 195.2 ± 10.7 | 223.2 ± 9.8 | 192.2 ± 2.2 | 1.81 ± 0.14 | 1.94 ± 0.16 | 1.93 ± 0.18 | 1.69 ± 0.15 | 1.96 ± 0.15 |
| VRR_F_S | 156.6 ± 5.9 | 153.9 ± 4.5 | 136.9 ± 3.9 | 147.4 ± 14.3 | 142.7 ± 4.3 | 136.8 ± 5.7 | 1.02 ± 0.05 | 1.14 ± 0.05 | 1.06 ± 0.11 | 1.10 ± 0.05 | 1.14 ± 0.06 |
| VRR_P_D | 284.9 ± 39.3 | 196.2 ± 1.6 | 199.4 ± 5.0 | 197.5 ± 3.2 | 220.6 ± 10.3 | 198.7 ± 4.2 | 1.45 ± 0.20 | 1.43 ± 0.20 | 1.44 ± 0.20 | 1.29 ± 0.19 | 1.43 ± 0.20 |
| VRR_S_F | 154.0 ± 10.2 | 157.1 ± 8.8 | 136.4 ± 7.2 | 136.1 ± 6.9 | 143.9 ± 3.8 | 137.4 ± 7.5 | 0.98 ± 0.08 | 1.13 ± 0.10 | 1.13 ± 0.09 | 1.07 ± 0.08 | 1.12 ± 0.10 |
| VRR_D_D | 1469.9 ± 75.0 | 770.2 ± 9.0 | 602.5 ± 122.1 | 560.4 ± 54.1 | 595.3 ± 32.6 | 598.5 ± 28.6 | 1.91 ± 0.10 | 2.44 ± 0.51 | 2.62 ± 0.29 | 2.47 ± 0.18 | 2.46 ± 0.17 |
| VRR_F_P | 1104.4 ± 44.0 | 460.5 ± 15.7 | 399.0 ± 6.6 | 363.7 ± 10.0 | 361.6 ± 7.1 | 366.9 ± 3.3 | 2.40 ± 0.13 | 2.77 ± 0.12 | 3.04 ± 0.15 | 3.05 ± 0.14 | 3.01 ± 0.12 |
| VRR_G_S | 346.5 ± 12.5 | 325.0 ± 5.6 | 259.4 ± 1.4 | 260.9 ± 2.3 | 258.9 ± 3.1 | 258.8 ± 0.5 | 1.07 ± 0.04 | 1.34 ± 0.05 | 1.33 ± 0.05 | 1.34 ± 0.05 | 1.34 ± 0.05 |
| VRR_P_F | 1055.2 ± 65.0 | 561.9 ± 24.4 | 489.9 ± 12.4 | 548.1 ± 22.4 | 541.5 ± 20.7 | 542.1 ± 19.7 | 1.88 ± 0.14 | 2.15 ± 0.14 | 1.92 ± 0.14 | 1.95 ± 0.14 | 1.95 ± 0.14 |
| VRR_S_G | 373.0 ± 7.5 | 334.2 ± 4.1 | 267.1 ± 9.1 | 262.4 ± 1.0 | 258.0 ± 2.2 | 263.0 ± 2.3 | 1.12 ± 0.03 | 1.40 ± 0.06 | 1.42 ± 0.03 | 1.45 ± 0.03 | 1.42 ± 0.03 |
| VRR_D_F | 3404.9 ± 192.3 | 2054.0 ± 39.2 | 1748.3 ± 31.9 | 1737.8 ± 67.9 | 1873.9 ± 82.6 | 1868.6 ± 83.1 | 1.66 ± 0.10 | 1.95 ± 0.12 | 1.96 ± 0.13 | 1.82 ± 0.13 | 1.82 ± 0.13 |
| VRR_F_D | 3884.4 ± 385.3 | 1862.9 ± 123.3 | 1371.9 ± 6.7 | 1138.4 ± 30.6 | 1228.5 ± 112.9 | 1228.6 ± 113.1 | 2.09 ± 0.25 | 2.83 ± 0.28 | 3.41 ± 0.35 | 3.16 ± 0.43 | 3.16 ± 0.43 |
| VRR_G_P | 2562.6 ± 165.2 | 1242.2 ± 40.6 | 972.2 ± 23.2 | 689.7 ± 15.2 | 689.3 ± 14.1 | 683.7 ± 12.2 | 2.06 ± 0.15 | 2.64 ± 0.18 | 3.72 ± 0.25 | 3.72 ± 0.25 | 3.75 ± 0.25 |
| VRR_H_S | 736.2 ± 69.7 | 638.3 ± 29.8 | 467.3 ± 8.4 | 467.7 ± 10.0 | 479.5 ± 1.5 | 475.5 ± 14.5 | 1.15 ± 0.12 | 1.58 ± 0.15 | 1.57 ± 0.15 | 1.54 ± 0.15 | 1.55 ± 0.15 |
| VRR_P_G | 1864.7 ± 116.9 | 1155.3 ± 117.5 | 1099.3 ± 80.7 | 910.7 ± 89.4 | 877.3 ± 140.3 | 882.6 ± 137.5 | 1.61 ± 0.19 | 1.70 ± 0.16 | 2.05 ± 0.24 | 2.13 ± 0.37 | 2.11 ± 0.35 |
| VRR_S_H | 772.5 ± 27.1 | 611.6 ± 4.2 | 469.5 ± 6.3 | 467.0 ± 8.1 | 490.8 ± 6.7 | 470.4 ± 6.8 | 1.26 ± 0.05 | 1.65 ± 0.06 | 1.65 ± 0.06 | 1.57 ± 0.06 | 1.64 ± 0.06 |
| VRR_D_G | 5818.7 ± 225.3 | 4122.3 ± 433.2 | 3872.9 ± 188.5 | 3719.5 ± 168.3 | 3585.4 ± 64.4 | 3587.0 ± 76.3 | 1.41 ± 0.16 | 1.50 ± 0.09 | 1.56 ± 0.09 | 1.62 ± 0.07 | 1.62 ± 0.07 |
| VRR_F_F | 8075.5 ± 84.8 | 5435.7 ± 21.9 | 3388.0 ± 42.9 | 3249.2 ± 78.8 | 3284.8 ± 61.8 | 3294.7 ± 55.3 | 1.49 ± 0.02 | 2.38 ± 0.04 | 2.49 ± 0.07 | 2.46 ± 0.05 | 2.45 ± 0.05 |
| VRR_G_D | 7729.8 ± 271.3 | 3647.3 ± 129.5 | 2562.0 ± 70.5 | 2397.8 ± 73.3 | 2280.0 ± 108.1 | 2287.7 ± 110.6 | 2.12 ± 0.11 | 3.02 ± 0.13 | 3.22 ± 0.15 | 3.39 ± 0.20 | 3.38 ± 0.20 |
| VRR_H_P | 5146.5 ± 381.9 | 2227.7 ± 79.4 | 1902.7 ± 134.1 | 1336.2 ± 46.0 | 1334.4 ± 75.2 | 1336.3 ± 72.0 | 2.31 ± 0.19 | 2.70 ± 0.28 | 3.85 ± 0.32 | 3.86 ± 0.36 | 3.85 ± 0.35 |
| VRR_I_S | 1383.4 ± 22.4 | 1258.9 ± 65.2 | 762.4 ± 8.3 | 770.0 ± 13.0 | 772.9 ± 16.4 | 771.1 ± 18.8 | 1.10 ± 0.06 | 1.81 ± 0.04 | 1.80 ± 0.04 | 1.79 ± 0.05 | 1.79 ± 0.05 |
| VRR_P_H | 3489.4 ± 177.5 | 1962.7 ± 125.3 | 1867.7 ± 99.8 | 1759.5 ± 192.5 | 1705.5 ± 186.1 | 1708.1 ± 188.7 | 1.78 ± 0.15 | 1.87 ± 0.14 | 1.98 ± 0.24 | 2.05 ± 0.25 | 2.04 ± 0.25 |
| VRR_S_I | 1334.5 ± 17.6 | 1185.6 ± 36.7 | 787.7 ± 5.7 | 767.7 ± 15.5 | 771.8 ± 23.1 | 776.6 ± 18.0 | 1.13 ± 0.04 | 1.69 ± 0.03 | 1.74 ± 0.04 | 1.73 ± 0.06 | 1.72 ± 0.05 |
| VRR_D_H | 11643.6 ± 107.6 | 6554.5 ± 344.2 | 6357.1 ± 214.3 | 5338.8 ± 285.7 | 5590.6 ± 675.8 | 5402.4 ± 483.8 | 1.78 ± 0.09 | 1.83 ± 0.06 | 2.18 ± 0.12 | 2.08 ± 0.25 | 2.16 ± 0.19 |
| VRR_F_G | 16056.8 ± 194.8 | 11385.3 ± 376.4 | 6590.0 ± 134.9 | 5047.1 ± 209.9 | 5376.0 ± 85.6 | 5328.8 ± 76.4 | 1.41 ± 0.05 | 2.44 ± 0.06 | 3.18 ± 0.14 | 2.99 ± 0.06 | 3.01 ± 0.06 |
| VRR_G_F | 17947.9 ± 608.2 | 9115.2 ± 294.0 | 6083.2 ± 63.1 | 4037.9 ± 25.5 | 4198.4 ± 264.3 | 4195.3 ± 267.5 | 1.97 ± 0.09 | 2.95 ± 0.10 | 4.44 ± 0.15 | 4.27 ± 0.31 | 4.28 ± 0.31 |
| VRR_H_D | 16007.2 ± 344.6 | 6116.4 ± 258.6 | 4094.0 ± 18.2 | 3563.0 ± 65.9 | 3607.1 ± 27.3 | 3912.8 ± 524.2 | 2.62 ± 0.12 | 3.91 ± 0.09 | 4.49 ± 0.13 | 4.44 ± 0.10 | 4.09 ± 0.56 |
| VRR_I_P | 10021.8 ± 44.7 | 3333.5 ± 100.8 | 2762.0 ± 225.5 | 1931.4 ± 56.2 | 1977.0 ± 156.5 | 1987.7 ± 153.2 | 3.01 ± 0.09 | 3.63 ± 0.30 | 5.19 ± 0.15 | 5.07 ± 0.40 | 5.04 ± 0.39 |
| VRR_J_S | 2328.2 ± 103.5 | 2084.2 ± 33.2 | 1446.1 ± 30.1 | 1197.6 ± 4.4 | 1201.9 ± 7.6 | 1197.3 ± 18.9 | 1.12 ± 0.05 | 1.61 ± 0.08 | 1.94 ± 0.09 | 1.94 ± 0.09 | 1.94 ± 0.09 |
| VRR_P_I | 5461.7 ± 477.9 | 3363.0 ± 96.8 | 2876.2 ± 267.1 | 2495.5 ± 88.8 | 2484.4 ± 157.3 | 2478.0 ± 180.5 | 1.62 ± 0.15 | 1.90 ± 0.24 | 2.19 ± 0.21 | 2.20 ± 0.24 | 2.20 ± 0.25 |
| VRR_S_J | 2391.7 ± 48.7 | 2169.8 ± 98.4 | 1450.7 ± 82.2 | 1223.0 ± 23.4 | 1217.6 ± 31.1 | 1217.0 ± 23.3 | 1.10 ± 0.05 | 1.65 ± 0.10 | 1.96 ± 0.05 | 1.96 ± 0.06 | 1.97 ± 0.05 |
| VRR_D_I | 18894.4 ± 49.0 | 9751.6 ± 200.1 | 9780.9 ± 934.2 | 7307.1 ± 126.7 | 10544.9 ± 5269.1 | 7575.1 ± 265.2 | 1.94 ± 0.04 | 1.93 ± 0.18 | 2.59 ± 0.05 | 1.79 ± 0.90 | 2.49 ± 0.09 |
| VRR_F_H | 26854.1 ± 240.0 | 17445.6 ± 132.2 | 11800.2 ± 190.2 | 9137.3 ± 394.1 | 9497.5 ± 162.9 | 9499.5 ± 146.4 | 1.54 ± 0.02 | 2.28 ± 0.04 | 2.94 ± 0.13 | 2.83 ± 0.05 | 2.83 ± 0.05 |
| VRR_G_G | 33596.9 ± 1241.8 | 20767.3 ± 459.4 | 10056.0 ± 333.1 | 7902.3 ± 85.9 | 8131.9 ± 324.9 | 8072.4 ± 261.3 | 1.62 ± 0.07 | 3.34 ± 0.17 | 4.25 ± 0.16 | 4.13 ± 0.22 | 4.16 ± 0.20 |
| VRR_H_F | 33700.4 ± 470.4 | 17698.4 ± 6191.7 | 8951.1 ± 452.6 | 6611.3 ± 51.4 | 6766.9 ± 147.4 | 6694.6 ± 16.6 | 1.90 ± 0.67 | 3.76 ± 0.20 | 5.10 ± 0.08 | 4.98 ± 0.13 | 5.03 ± 0.07 |
| VRR_I_D | 27548.7 ± 5.7 | 9331.8 ± 414.2 | 5913.9 ± 181.3 | 4924.3 ± 215.6 | 4721.0 ± 30.0 | 4706.7 ± 33.1 | 2.95 ± 0.13 | 4.66 ± 0.14 | 5.59 ± 0.25 | 5.84 ± 0.04 | 5.85 ± 0.04 |
| VRR_J_P | 15801.9 ± 178.5 | 5091.6 ± 213.6 | 4392.9 ± 57.1 | 3057.2 ± 102.4 | 3040.8 ± 97.2 | 3037.0 ± 85.4 | 3.10 ± 0.13 | 3.60 ± 0.06 | 5.17 ± 0.18 | 5.20 ± 0.18 | 5.20 ± 0.16 |
| VRR_K_S | 3687.9 ± 128.1 | 3314.3 ± 186.8 | 2106.4 ± 84.1 | 1770.4 ± 7.0 | 1797.1 ± 10.8 | 1793.5 ± 4.2 | 1.11 ± 0.07 | 1.75 ± 0.09 | 2.08 ± 0.07 | 2.05 ± 0.07 | 2.06 ± 0.07 |
| VRR_P_J | 10562.8 ± 129.2 | 5324.1 ± 280.5 | 4493.7 ± 305.1 | 3963.7 ± 87.4 | 3848.8 ± 117.9 | 3963.0 ± 159.8 | 1.98 ± 0.11 | 2.35 ± 0.16 | 2.66 ± 0.07 | 2.74 ± 0.09 | 2.67 ± 0.11 |
| VRR_S_K | 3609.9 ± 100.1 | 3481.2 ± 88.8 | 2086.6 ± 136.6 | 1738.9 ± 14.4 | 1787.9 ± 16.1 | 1785.6 ± 11.8 | 1.04 ± 0.04 | 1.73 ± 0.12 | 2.08 ± 0.06 | 2.02 ± 0.06 | 2.02 ± 0.06 |
| VRR_S_S_SAMECENTER | 9.8 ± 0.5 | 9.6 ± 0.4 | 9.6 ± 0.2 | 9.0 ± 0.2 | 9.4 ± 0.4 | 9.5 ± 0.2 | 1.02 ± 0.07 | 1.02 ± 0.06 | 1.08 ± 0.06 | 1.04 ± 0.07 | 1.04 ± 0.06 |
| VRR_P_S_SAMECENTER | 44.5 ± 4.4 | 44.5 ± 4.6 | 44.4 ± 4.5 | 44.2 ± 4.5 | 44.5 ± 4.5 | 44.7 ± 4.7 | 1.00 ± 0.14 | 1.00 ± 0.14 | 1.01 ± 0.14 | 1.00 ± 0.14 | 0.99 ± 0.14 |
| VRR_S_P_SAMECENTER | 44.2 ± 4.8 | 45.1 ± 5.7 | 44.7 ± 5.5 | 44.8 ± 5.8 | 44.9 ± 5.2 | 45.2 ± 5.5 | 0.98 ± 0.16 | 0.99 ± 0.16 | 0.99 ± 0.17 | 0.99 ± 0.16 | 0.98 ± 0.16 |
| VRR_D_S_SAMECENTER | 73.9 ± 5.8 | 75.5 ± 5.1 | 69.8 ± 6.3 | 70.1 ± 5.4 | 72.0 ± 6.8 | 70.5 ± 6.4 | 0.98 ± 0.10 | 1.06 ± 0.13 | 1.05 ± 0.12 | 1.03 ± 0.13 | 1.05 ± 0.13 |
| VRR_P_P_SAMECENTER | 84.2 ± 4.0 | 85.7 ± 7.6 | 85.6 ± 6.7 | 86.3 ± 8.5 | 108.2 ± 4.7 | 86.6 ± 5.0 | 0.98 ± 0.10 | 0.98 ± 0.09 | 0.98 ± 0.11 | 0.78 ± 0.05 | 0.97 ± 0.07 |
| VRR_S_D_SAMECENTER | 70.0 ± 7.8 | 71.8 ± 4.4 | 65.6 ± 7.6 | 66.9 ± 9.9 | 67.7 ± 8.0 | 65.6 ± 8.3 | 0.97 ± 0.12 | 1.07 ± 0.17 | 1.05 ± 0.19 | 1.03 ± 0.17 | 1.07 ± 0.18 |
| VRR_D_P_SAMECENTER | 138.0 ± 3.8 | 154.6 ± 9.9 | 149.4 ± 12.1 | 148.7 ± 11.6 | 190.3 ± 14.1 | 154.9 ± 12.6 | 0.89 ± 0.06 | 0.92 ± 0.08 | 0.93 ± 0.08 | 0.73 ± 0.06 | 0.89 ± 0.08 |
| VRR_F_S_SAMECENTER | 129.3 ± 5.4 | 128.1 ± 1.4 | 126.0 ± 1.2 | 126.1 ± 1.0 | 127.6 ± 5.1 | 125.9 ± 0.8 | 1.01 ± 0.04 | 1.03 ± 0.04 | 1.03 ± 0.04 | 1.01 ± 0.06 | 1.03 ± 0.04 |
| VRR_P_D_SAMECENTER | 131.0 ± 3.8 | 133.8 ± 6.3 | 132.8 ± 5.5 | 134.8 ± 5.8 | 182.5 ± 9.9 | 132.1 ± 7.1 | 0.98 ± 0.05 | 0.99 ± 0.05 | 0.97 ± 0.05 | 0.72 ± 0.04 | 0.99 ± 0.06 |
| VRR_S_F_SAMECENTER | 125.6 ± 7.5 | 125.3 ± 9.5 | 122.6 ± 6.7 | 122.2 ± 9.5 | 124.9 ± 8.6 | 123.4 ± 6.1 | 1.00 ± 0.10 | 1.02 ± 0.08 | 1.03 ± 0.10 | 1.01 ± 0.09 | 1.02 ± 0.08 |
| VRR_D_D_SAMECENTER | 283.8 ± 27.8 | 281.4 ± 25.6 | 288.8 ± 32.1 | 285.2 ± 28.7 | 331.7 ± 47.2 | 286.1 ± 32.6 | 1.01 ± 0.13 | 0.98 ± 0.15 | 1.00 ± 0.14 | 0.86 ± 0.15 | 0.99 ± 0.15 |
| VRR_F_P_SAMECENTER | 233.6 ± 13.9 | 233.4 ± 11.2 | 226.0 ± 10.4 | 229.2 ± 13.4 | 282.6 ± 22.5 | 236.3 ± 7.9 | 1.00 ± 0.08 | 1.03 ± 0.08 | 1.02 ± 0.09 | 0.83 ± 0.08 | 0.99 ± 0.07 |
| VRR_G_S_SAMECENTER | 141.3 ± 8.3 | 152.0 ± 25.8 | 141.9 ± 11.5 | 139.8 ± 8.6 | 199.6 ± 9.5 | 139.8 ± 9.0 | 0.93 ± 0.17 | 1.00 ± 0.10 | 1.01 ± 0.09 | 0.71 ± 0.05 | 1.01 ± 0.09 |
| VRR_P_F_SAMECENTER | 232.8 ± 8.2 | 243.1 ± 7.0 | 223.7 ± 5.8 | 225.7 ± 1.0 | 276.2 ± 15.6 | 242.1 ± 7.8 | 0.96 ± 0.04 | 1.04 ± 0.05 | 1.03 ± 0.04 | 0.84 ± 0.06 | 0.96 ± 0.05 |
| VRR_S_G_SAMECENTER | 134.4 ± 6.5 | 141.4 ± 21.9 | 131.3 ± 7.1 | 133.3 ± 6.0 | 194.7 ± 14.4 | 132.1 ± 4.0 | 0.95 ± 0.15 | 1.02 ± 0.07 | 1.01 ± 0.07 | 0.69 ± 0.06 | 1.02 ± 0.06 |
| VRR_D_F_SAMECENTER | 530.5 ± 20.6 | 514.8 ± 17.1 | 518.9 ± 10.0 | 532.4 ± 33.0 | 533.3 ± 40.5 | 534.8 ± 39.3 | 1.03 ± 0.05 | 1.02 ± 0.04 | 1.00 ± 0.07 | 0.99 ± 0.08 | 0.99 ± 0.08 |
| VRR_F_D_SAMECENTER | 509.5 ± 14.0 | 498.1 ± 27.4 | 502.5 ± 22.3 | 524.2 ± 43.8 | 517.9 ± 44.2 | 519.6 ± 43.6 | 1.02 ± 0.06 | 1.01 ± 0.05 | 0.97 ± 0.09 | 0.98 ± 0.09 | 0.98 ± 0.09 |
| VRR_G_P_SAMECENTER | 372.9 ± 22.5 | 377.4 ± 23.6 | 382.5 ± 30.9 | 431.3 ± 41.2 | 410.4 ± 43.9 | 408.3 ± 41.0 | 0.99 ± 0.09 | 0.97 ± 0.10 | 0.86 ± 0.10 | 0.91 ± 0.11 | 0.91 ± 0.11 |
| VRR_H_S_SAMECENTER | 237.6 ± 8.0 | 265.0 ± 11.6 | 248.9 ± 21.0 | 249.3 ± 23.6 | 284.2 ± 12.8 | 257.7 ± 24.8 | 0.90 ± 0.05 | 0.95 ± 0.09 | 0.95 ± 0.10 | 0.84 ± 0.05 | 0.92 ± 0.09 |
| VRR_P_G_SAMECENTER | 380.2 ± 35.0 | 374.8 ± 32.3 | 369.6 ± 40.7 | 393.4 ± 35.0 | 389.4 ± 33.7 | 387.4 ± 35.1 | 1.01 ± 0.13 | 1.03 ± 0.15 | 0.97 ± 0.12 | 0.98 ± 0.12 | 0.98 ± 0.13 |
| VRR_S_H_SAMECENTER | 213.9 ± 10.1 | 232.4 ± 4.4 | 222.1 ± 6.1 | 222.4 ± 8.3 | 260.2 ± 8.1 | 226.6 ± 8.3 | 0.92 ± 0.05 | 0.96 ± 0.05 | 0.96 ± 0.06 | 0.82 ± 0.05 | 0.94 ± 0.06 |
| VRR_D_G_SAMECENTER | 1190.4 ± 77.2 | 1176.3 ± 85.8 | 1201.1 ± 21.2 | 949.1 ± 52.4 | 953.0 ± 59.3 | 952.3 ± 65.7 | 1.01 ± 0.10 | 0.99 ± 0.07 | 1.25 ± 0.11 | 1.25 ± 0.11 | 1.25 ± 0.12 |
| VRR_F_F_SAMECENTER | 1392.2 ± 81.7 | 1302.0 ± 34.3 | 1280.0 ± 38.5 | 1060.0 ± 28.5 | 1052.6 ± 33.5 | 1053.2 ± 28.2 | 1.07 ± 0.07 | 1.09 ± 0.07 | 1.31 ± 0.08 | 1.32 ± 0.09 | 1.32 ± 0.09 |
| VRR_G_D_SAMECENTER | 1102.1 ± 67.2 | 1145.8 ± 23.4 | 1133.8 ± 35.1 | 929.9 ± 14.0 | 914.2 ± 16.8 | 913.8 ± 9.7 | 0.96 ± 0.06 | 0.97 ± 0.07 | 1.19 ± 0.07 | 1.21 ± 0.08 | 1.21 ± 0.07 |
| VRR_H_P_SAMECENTER | 922.3 ± 47.1 | 889.0 ± 68.7 | 908.4 ± 53.4 | 694.4 ± 66.8 | 692.8 ± 69.5 | 692.9 ± 70.6 | 1.04 ± 0.10 | 1.02 ± 0.08 | 1.33 ± 0.14 | 1.33 ± 0.15 | 1.33 ± 0.15 |
| VRR_I_S_SAMECENTER | 446.5 ± 25.0 | 436.3 ± 32.7 | 435.6 ± 31.8 | 452.1 ± 31.8 | 463.8 ± 31.3 | 459.3 ± 30.5 | 1.02 ± 0.10 | 1.02 ± 0.09 | 0.99 ± 0.09 | 0.96 ± 0.08 | 0.97 ± 0.08 |
| VRR_P_H_SAMECENTER | 865.7 ± 17.6 | 825.9 ± 42.0 | 914.6 ± 29.0 | 616.6 ± 27.8 | 617.1 ± 26.4 | 615.5 ± 23.8 | 1.05 ± 0.06 | 0.95 ± 0.04 | 1.40 ± 0.07 | 1.40 ± 0.07 | 1.41 ± 0.06 |
| VRR_S_I_SAMECENTER | 407.0 ± 13.1 | 413.7 ± 34.3 | 397.9 ± 12.6 | 397.7 ± 47.1 | 410.6 ± 48.8 | 404.8 ± 48.4 | 0.98 ± 0.09 | 1.02 ± 0.05 | 1.02 ± 0.13 | 0.99 ± 0.12 | 1.01 ± 0.12 |
| VRR_D_H_SAMECENTER | 1962.6 ± 77.4 | 1975.4 ± 113.7 | 1892.9 ± 126.1 | 1790.1 ± 75.8 | 1784.5 ± 73.4 | 1782.4 ± 67.0 | 0.99 ± 0.07 | 1.04 ± 0.08 | 1.10 ± 0.06 | 1.10 ± 0.06 | 1.10 ± 0.06 |
| VRR_F_G_SAMECENTER | 2245.2 ± 108.7 | 2154.8 ± 20.6 | 2184.9 ± 70.3 | 2088.8 ± 58.7 | 2088.8 ± 73.0 | 2085.5 ± 74.1 | 1.04 ± 0.05 | 1.03 ± 0.06 | 1.07 ± 0.06 | 1.07 ± 0.06 | 1.08 ± 0.06 |
| VRR_G_F_SAMECENTER | 2206.8 ± 35.0 | 2193.2 ± 40.9 | 2220.9 ± 28.7 | 2144.8 ± 81.1 | 2087.1 ± 42.2 | 2099.3 ± 38.4 | 1.01 ± 0.02 | 0.99 ± 0.02 | 1.03 ± 0.04 | 1.06 ± 0.03 | 1.05 ± 0.03 |
| VRR_H_D_SAMECENTER | 1969.5 ± 39.7 | 1910.7 ± 44.2 | 1925.9 ± 27.7 | 1923.0 ± 128.0 | 1889.7 ± 139.2 | 1891.5 ± 133.4 | 1.03 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.07 | 1.04 ± 0.08 | 1.04 ± 0.08 |
| VRR_I_P_SAMECENTER | 1374.6 ± 43.8 | 1369.7 ± 82.3 | 1360.8 ± 80.8 | 1332.2 ± 96.1 | 1301.6 ± 53.3 | 1302.6 ± 59.3 | 1.00 ± 0.07 | 1.01 ± 0.07 | 1.03 ± 0.08 | 1.06 ± 0.05 | 1.06 ± 0.06 |
| VRR_J_S_SAMECENTER | 894.4 ± 24.1 | 1017.7 ± 30.4 | 972.2 ± 45.7 | 803.0 ± 40.4 | 780.6 ± 40.1 | 788.1 ± 39.8 | 0.88 ± 0.04 | 0.92 ± 0.05 | 1.11 ± 0.06 | 1.15 ± 0.07 | 1.13 ± 0.06 |
| VRR_P_I_SAMECENTER | 1463.8 ± 28.2 | 1397.5 ± 75.3 | 1391.5 ± 69.9 | 1346.8 ± 55.7 | 1372.4 ± 121.1 | 1330.2 ± 55.2 | 1.05 ± 0.06 | 1.05 ± 0.06 | 1.09 ± 0.05 | 1.07 ± 0.10 | 1.10 ± 0.05 |
| VRR_S_J_SAMECENTER | 992.3 ± 167.8 | 976.8 ± 191.9 | 969.6 ± 210.4 | 768.3 ± 169.4 | 779.6 ± 171.6 | 780.8 ± 175.3 | 1.02 ± 0.26 | 1.02 ± 0.28 | 1.29 ± 0.36 | 1.27 ± 0.35 | 1.27 ± 0.36 |
| VRR_D_I_SAMECENTER | 3273.0 ± 59.3 | 3272.0 ± 131.7 | 3306.9 ± 200.3 | 2947.5 ± 361.3 | 3001.8 ± 147.4 | 2994.1 ± 157.9 | 1.00 ± 0.04 | 0.99 ± 0.06 | 1.11 ± 0.14 | 1.09 ± 0.06 | 1.09 ± 0.06 |
| VRR_F_H_SAMECENTER | 3624.6 ± 250.2 | 3577.0 ± 39.6 | 3568.7 ± 112.3 | 3725.3 ± 94.5 | 3582.8 ± 210.0 | 3590.3 ± 203.4 | 1.01 ± 0.07 | 1.02 ± 0.08 | 0.97 ± 0.07 | 1.01 ± 0.09 | 1.01 ± 0.09 |
| VRR_G_G_SAMECENTER | 3780.8 ± 272.8 | 3756.8 ± 68.9 | 3828.4 ± 79.7 | 3431.3 ± 61.8 | 3584.1 ± 181.0 | 3496.1 ± 49.8 | 1.01 ± 0.07 | 0.99 ± 0.07 | 1.10 ± 0.08 | 1.05 ± 0.09 | 1.08 ± 0.08 |
| VRR_H_F_SAMECENTER | 3589.5 ± 285.9 | 3452.8 ± 101.0 | 3500.0 ± 118.0 | 3234.9 ± 94.6 | 3289.7 ± 62.9 | 3288.3 ± 59.8 | 1.04 ± 0.09 | 1.03 ± 0.09 | 1.11 ± 0.09 | 1.09 ± 0.09 | 1.09 ± 0.09 |
| VRR_I_D_SAMECENTER | 3169.6 ± 206.4 | 3130.8 ± 148.4 | 3260.6 ± 111.7 | 2974.8 ± 111.5 | 2979.2 ± 284.2 | 2983.9 ± 296.0 | 1.01 ± 0.08 | 0.97 ± 0.07 | 1.07 ± 0.08 | 1.06 ± 0.12 | 1.06 ± 0.13 |
| VRR_J_P_SAMECENTER | 2669.6 ± 37.1 | 2373.1 ± 61.9 | 2359.0 ± 33.2 | 2102.6 ± 40.8 | 2067.1 ± 18.4 | 2073.5 ± 17.5 | 1.12 ± 0.03 | 1.13 ± 0.02 | 1.27 ± 0.03 | 1.29 ± 0.02 | 1.29 ± 0.02 |
| VRR_K_S_SAMECENTER | 1896.3 ± 94.4 | 1945.2 ± 47.3 | 1180.6 ± 19.3 | 838.6 ± 23.6 | 845.3 ± 10.1 | 856.4 ± 14.7 | 0.97 ± 0.05 | 1.61 ± 0.08 | 2.26 ± 0.13 | 2.24 ± 0.11 | 2.21 ± 0.12 |
| VRR_P_J_SAMECENTER | 2519.2 ± 314.4 | 2547.3 ± 102.3 | 2601.0 ± 248.0 | 2208.8 ± 57.1 | 2292.0 ± 49.8 | 2298.7 ± 47.5 | 0.99 ± 0.13 | 0.97 ± 0.15 | 1.14 ± 0.15 | 1.10 ± 0.14 | 1.10 ± 0.14 |
| VRR_S_K_SAMECENTER | 1929.1 ± 151.0 | 1947.7 ± 159.6 | 1160.1 ± 26.6 | 910.6 ± 48.9 | 904.2 ± 35.3 | 900.6 ± 32.7 | 0.99 ± 0.11 | 1.66 ± 0.14 | 2.12 ± 0.20 | 2.13 ± 0.19 | 2.14 ± 0.18 |

### Per kernel: float, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng_greedy | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng_greedy | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 880.6 ± 153.7 | 940.3 ± 169.9 | 976.2 ± 152.4 | 881.8 ± 26.8 | 821.2 ± 29.3 | 859.1 ± 76.3 | 0.94 ± 0.24 | 0.90 ± 0.21 | 1.00 ± 0.18 | 1.07 ± 0.19 | 1.03 ± 0.20 |
| HRR_D_P | 1297.7 ± 173.5 | 1450.0 ± 198.3 | 1300.1 ± 66.0 | 1254.0 ± 42.4 | 1432.7 ± 54.0 | 1377.5 ± 68.3 | 0.89 ± 0.17 | 1.00 ± 0.14 | 1.03 ± 0.14 | 0.91 ± 0.13 | 0.94 ± 0.13 |
| HRR_P_D | 1472.1 ± 598.6 | 1486.7 ± 308.1 | 1324.7 ± 81.9 | 1278.2 ± 96.6 | 1415.6 ± 96.2 | 1370.3 ± 30.1 | 0.99 ± 0.45 | 1.11 ± 0.46 | 1.15 ± 0.48 | 1.04 ± 0.43 | 1.07 ± 0.44 |
| HRR_D_D | 4425.6 ± 80.8 | 2898.5 ± 109.1 | 2835.0 ± 323.4 | 2667.1 ± 156.3 | 2410.1 ± 38.3 | 2367.2 ± 86.7 | 1.53 ± 0.06 | 1.56 ± 0.18 | 1.66 ± 0.10 | 1.84 ± 0.04 | 1.87 ± 0.08 |
| HRR_F_P | 3554.1 ± 543.2 | 2808.5 ± 265.9 | 2237.8 ± 311.1 | 2113.3 ± 200.9 | 2115.0 ± 70.6 | 2261.3 ± 42.8 | 1.27 ± 0.23 | 1.59 ± 0.33 | 1.68 ± 0.30 | 1.68 ± 0.26 | 1.57 ± 0.24 |
| HRR_P_F | 3511.1 ± 191.4 | 2523.2 ± 47.9 | 2442.4 ± 105.7 | 2212.3 ± 163.5 | 2050.8 ± 66.9 | 2098.1 ± 117.1 | 1.39 ± 0.08 | 1.44 ± 0.10 | 1.59 ± 0.15 | 1.71 ± 0.11 | 1.67 ± 0.13 |
| HRR_D_F | 9508.9 ± 864.9 | 7358.2 ± 396.8 | 5957.1 ± 339.9 | 5328.2 ± 902.9 | 4552.1 ± 130.6 | 4534.4 ± 99.1 | 1.29 ± 0.14 | 1.60 ± 0.17 | 1.78 ± 0.34 | 2.09 ± 0.20 | 2.10 ± 0.20 |
| HRR_F_D | 10365.5 ± 1170.5 | 6875.5 ± 273.7 | 5820.6 ± 25.4 | 5324.7 ± 356.7 | 4577.1 ± 196.2 | 4450.3 ± 106.3 | 1.51 ± 0.18 | 1.78 ± 0.20 | 1.95 ± 0.26 | 2.26 ± 0.27 | 2.33 ± 0.27 |
| HRR_G_P | 8065.5 ± 710.5 | 5663.1 ± 193.1 | 4909.6 ± 283.0 | 4303.9 ± 260.7 | 3456.2 ± 60.2 | 3375.7 ± 49.2 | 1.42 ± 0.13 | 1.64 ± 0.17 | 1.87 ± 0.20 | 2.33 ± 0.21 | 2.39 ± 0.21 |
| HRR_P_G | 8604.5 ± 767.7 | 5766.0 ± 149.9 | 4237.1 ± 244.0 | 3911.9 ± 221.6 | 3610.0 ± 52.3 | 3476.4 ± 91.9 | 1.49 ± 0.14 | 2.03 ± 0.22 | 2.20 ± 0.23 | 2.38 ± 0.22 | 2.48 ± 0.23 |
| HRR_D_G | 17632.4 ± 1277.4 | 13476.2 ± 1028.4 | 10710.3 ± 820.5 | 11040.4 ± 788.2 | 7453.1 ± 20.9 | 7371.4 ± 54.5 | 1.31 ± 0.14 | 1.65 ± 0.17 | 1.60 ± 0.16 | 2.37 ± 0.17 | 2.39 ± 0.17 |
| HRR_F_F | 19014.2 ± 1527.2 | 16661.0 ± 324.6 | 14288.6 ± 376.2 | 12895.4 ± 607.4 | 11555.1 ± 463.3 | 11709.3 ± 431.1 | 1.14 ± 0.09 | 1.33 ± 0.11 | 1.47 ± 0.14 | 1.65 ± 0.15 | 1.62 ± 0.14 |
| HRR_G_D | 21312.7 ± 888.4 | 12659.1 ± 1036.6 | 10021.3 ± 696.0 | 10481.6 ± 302.9 | 7608.4 ± 242.8 | 7499.1 ± 28.6 | 1.68 ± 0.15 | 2.13 ± 0.17 | 2.03 ± 0.10 | 2.80 ± 0.15 | 2.84 ± 0.12 |
| HRR_H_P | 14934.9 ± 1266.1 | 10442.2 ± 1283.5 | 8118.1 ± 904.2 | 7692.4 ± 320.3 | 5773.6 ± 153.3 | 5670.8 ± 117.3 | 1.43 ± 0.21 | 1.84 ± 0.26 | 1.94 ± 0.18 | 2.59 ± 0.23 | 2.63 ± 0.23 |
| HRR_P_H | 14706.1 ± 1605.8 | 11868.7 ± 1014.4 | 8593.8 ± 951.9 | 7338.2 ± 721.6 | 5933.5 ± 165.6 | 5865.0 ± 181.8 | 1.24 ± 0.17 | 1.71 ± 0.27 | 2.00 ± 0.29 | 2.48 ± 0.28 | 2.51 ± 0.28 |
| HRR_D_H | 30199.6 ± 3638.7 | 25203.7 ± 696.0 | 19482.6 ± 679.9 | 20093.6 ± 1341.0 | 13774.3 ± 446.0 | 14266.8 ± 428.9 | 1.20 ± 0.15 | 1.55 ± 0.19 | 1.50 ± 0.21 | 2.19 ± 0.27 | 2.12 ± 0.26 |
| HRR_F_G | 35507.1 ± 2422.2 | 28460.7 ± 654.5 | 20909.7 ± 186.9 | 22040.5 ± 1398.5 | 14726.1 ± 314.8 | 14758.1 ± 459.7 | 1.25 ± 0.09 | 1.70 ± 0.12 | 1.61 ± 0.15 | 2.41 ± 0.17 | 2.41 ± 0.18 |
| HRR_G_F | 33245.8 ± 1289.3 | 27392.9 ± 2026.0 | 19675.7 ± 2028.5 | 21363.5 ± 1229.1 | 15643.4 ± 626.8 | 15385.0 ± 328.8 | 1.21 ± 0.10 | 1.69 ± 0.19 | 1.56 ± 0.11 | 2.13 ± 0.12 | 2.16 ± 0.10 |
| HRR_H_D | 28984.0 ± 121.5 | 24646.6 ± 703.1 | 20184.3 ± 1907.8 | 19936.7 ± 1222.9 | 13550.5 ± 197.2 | 13615.9 ± 270.7 | 1.18 ± 0.03 | 1.44 ± 0.14 | 1.45 ± 0.09 | 2.14 ± 0.03 | 2.13 ± 0.04 |
| HRR_I_P | 25086.4 ± 3009.1 | 19236.2 ± 276.1 | 13547.2 ± 153.1 | 13071.4 ± 1009.6 | 8969.1 ± 167.9 | 8897.5 ± 126.1 | 1.30 ± 0.16 | 1.85 ± 0.22 | 1.92 ± 0.27 | 2.80 ± 0.34 | 2.82 ± 0.34 |
| HRR_P_I | 23838.6 ± 1602.9 | 20326.4 ± 377.4 | 14769.4 ± 776.1 | 13544.7 ± 191.5 | 9692.9 ± 255.5 | 9570.7 ± 245.0 | 1.17 ± 0.08 | 1.61 ± 0.14 | 1.76 ± 0.12 | 2.46 ± 0.18 | 2.49 ± 0.18 |
| HRR_D_I | 46308.4 ± 4844.3 | 37844.4 ± 1383.8 | 27089.8 ± 1256.8 | 27187.0 ± 654.0 | 19072.6 ± 64.5 | 19385.9 ± 603.5 | 1.22 ± 0.14 | 1.71 ± 0.20 | 1.70 ± 0.18 | 2.43 ± 0.25 | 2.39 ± 0.26 |
| HRR_F_H | 57615.0 ± 7430.9 | 42534.9 ± 2267.2 | 31062.2 ± 1537.6 | 31657.7 ± 1358.9 | 18184.7 ± 220.0 | 18422.8 ± 1342.7 | 1.35 ± 0.19 | 1.85 ± 0.26 | 1.82 ± 0.25 | 3.17 ± 0.41 | 3.13 ± 0.46 |
| HRR_G_G | 54849.5 ± 2950.9 | 43587.4 ± 679.0 | 34618.1 ± 3033.7 | 34387.8 ± 1752.3 | 19282.3 ± 615.4 | 19164.5 ± 685.1 | 1.26 ± 0.07 | 1.58 ± 0.16 | 1.60 ± 0.12 | 2.84 ± 0.18 | 2.86 ± 0.18 |
| HRR_H_F | 50196.7 ± 1853.6 | 43645.9 ± 1163.4 | 32517.7 ± 1090.1 | 31926.2 ± 343.0 | 17871.8 ± 838.4 | 17630.5 ± 410.2 | 1.15 ± 0.05 | 1.54 ± 0.08 | 1.57 ± 0.06 | 2.81 ± 0.17 | 2.85 ± 0.12 |
| HRR_I_D | 43941.0 ± 2668.1 | 36101.1 ± 1364.5 | 25613.9 ± 1114.9 | 28421.2 ± 776.5 | 18815.2 ± 952.3 | 19511.8 ± 588.6 | 1.22 ± 0.09 | 1.72 ± 0.13 | 1.55 ± 0.10 | 2.34 ± 0.18 | 2.25 ± 0.15 |
| HRR_J_P | 37039.9 ± 411.2 | 29657.8 ± 1067.9 | 22638.4 ± 511.9 | 21126.0 ± 1561.0 | 17594.8 ± 438.0 | 17496.7 ± 313.2 | 1.25 ± 0.05 | 1.64 ± 0.04 | 1.75 ± 0.13 | 2.11 ± 0.06 | 2.12 ± 0.04 |
| HRR_P_J | 34106.2 ± 2654.9 | 29492.6 ± 666.9 | 23043.6 ± 1104.6 | 21198.6 ± 263.2 | 17230.2 ± 427.9 | 17107.9 ± 555.5 | 1.16 ± 0.09 | 1.48 ± 0.14 | 1.61 ± 0.13 | 1.98 ± 0.16 | 1.99 ± 0.17 |
| HRR_P_P_SAMECENTER | 748.0 ± 154.2 | 744.6 ± 78.0 | 719.5 ± 91.9 | 663.6 ± 16.1 | 649.5 ± 34.0 | 656.2 ± 36.1 | 1.00 ± 0.23 | 1.04 ± 0.25 | 1.13 ± 0.23 | 1.15 ± 0.25 | 1.14 ± 0.24 |
| HRR_D_P_SAMECENTER | 1363.9 ± 161.7 | 1312.7 ± 199.9 | 1376.6 ± 70.4 | 1288.6 ± 37.6 | 870.1 ± 34.6 | 840.8 ± 50.4 | 1.04 ± 0.20 | 0.99 ± 0.13 | 1.06 ± 0.13 | 1.57 ± 0.20 | 1.62 ± 0.22 |
| HRR_P_D_SAMECENTER | 1334.7 ± 147.4 | 1284.6 ± 201.2 | 1279.0 ± 95.2 | 1205.9 ± 30.4 | 844.0 ± 62.7 | 835.4 ± 84.2 | 1.04 ± 0.20 | 1.04 ± 0.14 | 1.11 ± 0.13 | 1.58 ± 0.21 | 1.60 ± 0.24 |
| HRR_D_D_SAMECENTER | 1719.7 ± 120.4 | 1725.8 ± 199.9 | 1759.0 ± 153.3 | 1694.0 ± 68.6 | 1738.1 ± 59.9 | 1620.9 ± 91.6 | 1.00 ± 0.13 | 0.98 ± 0.11 | 1.02 ± 0.08 | 0.99 ± 0.08 | 1.06 ± 0.10 |
| HRR_F_P_SAMECENTER | 1668.5 ± 135.8 | 1663.7 ± 96.0 | 1728.2 ± 176.2 | 1661.2 ± 142.3 | 1749.0 ± 80.5 | 1685.3 ± 5.4 | 1.00 ± 0.10 | 0.97 ± 0.13 | 1.00 ± 0.12 | 0.95 ± 0.09 | 0.99 ± 0.08 |
| HRR_P_F_SAMECENTER | 1675.2 ± 93.0 | 1634.2 ± 62.5 | 1690.6 ± 174.0 | 1654.3 ± 85.8 | 1637.0 ± 32.7 | 1700.3 ± 103.7 | 1.03 ± 0.07 | 0.99 ± 0.12 | 1.01 ± 0.08 | 1.02 ± 0.06 | 0.99 ± 0.08 |
| HRR_D_F_SAMECENTER | 2350.1 ± 162.3 | 2625.7 ± 369.0 | 2403.4 ± 152.4 | 2452.8 ± 152.3 | 2101.7 ± 106.4 | 2140.2 ± 97.8 | 0.90 ± 0.14 | 0.98 ± 0.09 | 0.96 ± 0.09 | 1.12 ± 0.10 | 1.10 ± 0.09 |
| HRR_F_D_SAMECENTER | 2193.3 ± 363.4 | 2613.9 ± 174.3 | 2446.9 ± 153.9 | 2573.4 ± 195.1 | 2071.5 ± 103.2 | 2117.2 ± 71.6 | 0.84 ± 0.15 | 0.90 ± 0.16 | 0.85 ± 0.16 | 1.06 ± 0.18 | 1.04 ± 0.18 |
| HRR_G_P_SAMECENTER | 2116.0 ± 212.1 | 2483.3 ± 199.8 | 2594.0 ± 404.9 | 2288.1 ± 282.6 | 2004.0 ± 118.6 | 2033.7 ± 57.5 | 0.85 ± 0.11 | 0.82 ± 0.15 | 0.92 ± 0.15 | 1.06 ± 0.12 | 1.04 ± 0.11 |
| HRR_P_G_SAMECENTER | 2298.8 ± 481.8 | 2223.6 ± 156.4 | 2565.1 ± 240.7 | 2398.0 ± 250.3 | 2083.0 ± 181.3 | 2080.1 ± 120.6 | 1.03 ± 0.23 | 0.90 ± 0.21 | 0.96 ± 0.22 | 1.10 ± 0.25 | 1.11 ± 0.24 |
| HRR_D_G_SAMECENTER | 3474.1 ± 293.5 | 4226.3 ± 164.6 | 3644.4 ± 98.0 | 3231.0 ± 318.3 | 3149.0 ± 96.0 | 3111.2 ± 68.9 | 0.82 ± 0.08 | 0.95 ± 0.08 | 1.08 ± 0.14 | 1.10 ± 0.10 | 1.12 ± 0.10 |
| HRR_F_F_SAMECENTER | 3774.1 ± 144.9 | 4309.1 ± 294.0 | 4080.7 ± 45.2 | 3229.4 ± 59.9 | 3291.6 ± 39.4 | 3190.6 ± 60.6 | 0.88 ± 0.07 | 0.92 ± 0.04 | 1.17 ± 0.05 | 1.15 ± 0.05 | 1.18 ± 0.05 |
| HRR_G_D_SAMECENTER | 3676.0 ± 188.7 | 3751.3 ± 154.9 | 3646.1 ± 280.3 | 3072.4 ± 144.9 | 3082.8 ± 43.3 | 3079.0 ± 49.8 | 0.98 ± 0.06 | 1.01 ± 0.09 | 1.20 ± 0.08 | 1.19 ± 0.06 | 1.19 ± 0.06 |
| HRR_H_P_SAMECENTER | 3341.4 ± 192.1 | 4206.3 ± 221.3 | 3783.2 ± 87.3 | 3024.5 ± 105.8 | 2915.0 ± 139.1 | 2863.8 ± 88.0 | 0.79 ± 0.06 | 0.88 ± 0.05 | 1.10 ± 0.07 | 1.15 ± 0.09 | 1.17 ± 0.08 |
| HRR_P_H_SAMECENTER | 3507.3 ± 132.7 | 3403.0 ± 90.2 | 3614.8 ± 250.3 | 2799.0 ± 308.0 | 2907.7 ± 104.0 | 2903.0 ± 126.1 | 1.03 ± 0.05 | 0.97 ± 0.08 | 1.25 ± 0.15 | 1.21 ± 0.06 | 1.21 ± 0.07 |
| HRR_D_H_SAMECENTER | 5590.0 ± 591.3 | 6044.7 ± 353.0 | 6030.7 ± 666.0 | 4926.1 ± 422.1 | 4881.6 ± 137.9 | 4827.1 ± 63.0 | 0.92 ± 0.11 | 0.93 ± 0.14 | 1.13 ± 0.15 | 1.15 ± 0.13 | 1.16 ± 0.12 |
| HRR_F_G_SAMECENTER | 6299.2 ± 803.4 | 6581.2 ± 760.5 | 6637.4 ± 751.7 | 5435.5 ± 451.7 | 5028.3 ± 102.8 | 4947.7 ± 99.3 | 0.96 ± 0.16 | 0.95 ± 0.16 | 1.16 ± 0.18 | 1.25 ± 0.16 | 1.27 ± 0.16 |
| HRR_G_F_SAMECENTER | 6877.6 ± 527.1 | 7113.1 ± 76.4 | 7179.4 ± 367.8 | 5649.9 ± 246.4 | 5024.5 ± 47.5 | 4971.4 ± 83.0 | 0.97 ± 0.07 | 0.96 ± 0.09 | 1.22 ± 0.11 | 1.37 ± 0.11 | 1.38 ± 0.11 |
| HRR_H_D_SAMECENTER | 6109.7 ± 760.5 | 6489.9 ± 735.1 | 6569.7 ± 611.6 | 5273.7 ± 275.4 | 4829.0 ± 227.8 | 4787.2 ± 104.1 | 0.94 ± 0.16 | 0.93 ± 0.14 | 1.16 ± 0.16 | 1.27 ± 0.17 | 1.28 ± 0.16 |
| HRR_I_P_SAMECENTER | 6287.4 ± 324.4 | 5771.7 ± 252.9 | 6123.8 ± 358.7 | 5289.7 ± 477.0 | 4560.7 ± 167.6 | 4501.2 ± 132.5 | 1.09 ± 0.07 | 1.03 ± 0.08 | 1.19 ± 0.12 | 1.38 ± 0.09 | 1.40 ± 0.08 |
| HRR_P_I_SAMECENTER | 6215.3 ± 447.5 | 6403.4 ± 236.6 | 6127.2 ± 147.4 | 5261.8 ± 297.5 | 4601.6 ± 46.6 | 4564.5 ± 62.0 | 0.97 ± 0.08 | 1.01 ± 0.08 | 1.18 ± 0.11 | 1.35 ± 0.10 | 1.36 ± 0.10 |
| HRR_D_I_SAMECENTER | 12535.4 ± 1174.1 | 13255.0 ± 620.6 | 9094.6 ± 436.6 | 7036.9 ± 116.2 | 7331.4 ± 286.7 | 6907.4 ± 85.5 | 0.95 ± 0.10 | 1.38 ± 0.15 | 1.78 ± 0.17 | 1.71 ± 0.17 | 1.81 ± 0.17 |
| HRR_F_H_SAMECENTER | 12390.6 ± 1366.8 | 12463.3 ± 1618.4 | 9310.0 ± 1221.2 | 7146.9 ± 355.1 | 7499.4 ± 224.5 | 7129.6 ± 208.6 | 0.99 ± 0.17 | 1.33 ± 0.23 | 1.73 ± 0.21 | 1.65 ± 0.19 | 1.74 ± 0.20 |
| HRR_G_G_SAMECENTER | 13218.7 ± 687.4 | 13039.0 ± 478.5 | 9162.5 ± 292.3 | 6939.5 ± 173.5 | 7347.1 ± 408.3 | 7405.3 ± 358.0 | 1.01 ± 0.06 | 1.44 ± 0.09 | 1.90 ± 0.11 | 1.80 ± 0.14 | 1.79 ± 0.13 |
| HRR_H_F_SAMECENTER | 12307.2 ± 1553.8 | 12958.2 ± 609.6 | 9941.8 ± 34.9 | 7709.1 ± 306.5 | 7076.1 ± 281.5 | 7319.3 ± 96.2 | 0.95 ± 0.13 | 1.24 ± 0.16 | 1.60 ± 0.21 | 1.74 ± 0.23 | 1.68 ± 0.21 |
| HRR_I_D_SAMECENTER | 11463.7 ± 276.5 | 12366.3 ± 1355.7 | 8493.0 ± 415.3 | 6458.7 ± 159.4 | 6884.6 ± 409.6 | 6806.9 ± 388.7 | 0.93 ± 0.10 | 1.35 ± 0.07 | 1.77 ± 0.06 | 1.67 ± 0.11 | 1.68 ± 0.10 |
| HRR_J_P_SAMECENTER | 11646.2 ± 124.3 | 12371.4 ± 669.9 | 8581.4 ± 276.9 | 6801.7 ± 96.1 | 6675.2 ± 275.9 | 6518.9 ± 357.8 | 0.94 ± 0.05 | 1.36 ± 0.05 | 1.71 ± 0.03 | 1.74 ± 0.07 | 1.79 ± 0.10 |
| HRR_P_J_SAMECENTER | 11791.7 ± 440.4 | 12256.4 ± 577.9 | 9330.5 ± 390.5 | 6755.7 ± 125.4 | 6756.0 ± 492.8 | 6477.6 ± 15.1 | 0.96 ± 0.06 | 1.26 ± 0.07 | 1.75 ± 0.07 | 1.75 ± 0.14 | 1.82 ± 0.07 |
| VRR_S_S | 57.2 ± 1.5 | 57.1 ± 0.8 | 56.9 ± 1.2 | 55.9 ± 1.0 | 56.0 ± 1.4 | 56.3 ± 1.4 | 1.00 ± 0.03 | 1.01 ± 0.03 | 1.02 ± 0.03 | 1.02 ± 0.04 | 1.02 ± 0.04 |
| VRR_P_S | 399.0 ± 56.2 | 376.9 ± 42.3 | 371.9 ± 57.3 | 317.1 ± 11.4 | 359.3 ± 23.3 | 319.8 ± 27.0 | 1.06 ± 0.19 | 1.07 ± 0.22 | 1.26 ± 0.18 | 1.11 ± 0.17 | 1.25 ± 0.21 |
| VRR_S_P | 399.9 ± 64.0 | 373.1 ± 88.9 | 378.7 ± 48.0 | 339.7 ± 10.2 | 359.8 ± 16.6 | 319.4 ± 18.3 | 1.07 ± 0.31 | 1.06 ± 0.22 | 1.18 ± 0.19 | 1.11 ± 0.19 | 1.25 ± 0.21 |
| VRR_D_S | 706.4 ± 112.3 | 650.9 ± 82.4 | 687.1 ± 124.8 | 608.1 ± 8.0 | 644.0 ± 12.0 | 596.0 ± 15.9 | 1.09 ± 0.22 | 1.03 ± 0.25 | 1.16 ± 0.19 | 1.10 ± 0.18 | 1.19 ± 0.19 |
| VRR_P_P | 861.4 ± 207.5 | 804.2 ± 196.5 | 923.4 ± 116.1 | 812.7 ± 34.9 | 742.9 ± 42.0 | 787.2 ± 99.2 | 1.07 ± 0.37 | 0.93 ± 0.25 | 1.06 ± 0.26 | 1.16 ± 0.29 | 1.09 ± 0.30 |
| VRR_S_D | 636.2 ± 148.3 | 590.9 ± 77.0 | 698.4 ± 251.2 | 572.0 ± 55.2 | 605.1 ± 36.7 | 535.5 ± 55.1 | 1.08 ± 0.29 | 0.91 ± 0.39 | 1.11 ± 0.28 | 1.05 ± 0.25 | 1.19 ± 0.30 |
| VRR_D_P | 2036.5 ± 94.0 | 1325.2 ± 42.3 | 1380.8 ± 179.4 | 1333.4 ± 82.8 | 1236.8 ± 24.2 | 1290.7 ± 99.5 | 1.54 ± 0.09 | 1.47 ± 0.20 | 1.53 ± 0.12 | 1.65 ± 0.08 | 1.58 ± 0.14 |
| VRR_F_S | 1164.9 ± 266.5 | 1093.5 ± 117.6 | 1152.6 ± 131.9 | 1122.6 ± 38.9 | 979.4 ± 133.9 | 977.4 ± 124.0 | 1.07 ± 0.27 | 1.01 ± 0.26 | 1.04 ± 0.24 | 1.19 ± 0.32 | 1.19 ± 0.31 |
| VRR_P_D | 1731.1 ± 138.4 | 1336.5 ± 127.6 | 1340.2 ± 87.3 | 1336.9 ± 39.0 | 1323.5 ± 53.5 | 1273.0 ± 87.8 | 1.30 ± 0.16 | 1.29 ± 0.13 | 1.29 ± 0.11 | 1.31 ± 0.12 | 1.36 ± 0.14 |
| VRR_S_F | 1085.7 ± 101.0 | 1068.2 ± 174.4 | 1121.1 ± 214.3 | 1058.2 ± 151.3 | 1071.1 ± 187.9 | 957.9 ± 151.6 | 1.02 ± 0.19 | 0.97 ± 0.21 | 1.03 ± 0.18 | 1.01 ± 0.20 | 1.13 ± 0.21 |
| VRR_D_D | 7950.7 ± 434.8 | 4718.6 ± 61.7 | 3410.9 ± 678.3 | 3570.0 ± 380.9 | 3266.9 ± 131.7 | 3247.8 ± 110.2 | 1.68 ± 0.09 | 2.33 ± 0.48 | 2.23 ± 0.27 | 2.43 ± 0.17 | 2.45 ± 0.16 |
| VRR_F_P | 6190.9 ± 690.5 | 2614.3 ± 121.3 | 2387.8 ± 76.4 | 2001.7 ± 15.6 | 1964.3 ± 21.7 | 1996.4 ± 19.2 | 2.37 ± 0.29 | 2.59 ± 0.30 | 3.09 ± 0.35 | 3.15 ± 0.35 | 3.10 ± 0.35 |
| VRR_G_S | 1952.5 ± 156.3 | 1763.7 ± 53.4 | 1535.1 ± 166.9 | 1495.9 ± 111.0 | 1465.9 ± 98.9 | 1437.8 ± 20.1 | 1.11 ± 0.09 | 1.27 ± 0.17 | 1.31 ± 0.14 | 1.33 ± 0.14 | 1.36 ± 0.11 |
| VRR_P_F | 5801.3 ± 596.1 | 3219.0 ± 155.4 | 3092.9 ± 349.0 | 3194.0 ± 280.4 | 3095.3 ± 208.3 | 3094.8 ± 194.4 | 1.80 ± 0.20 | 1.88 ± 0.29 | 1.82 ± 0.25 | 1.87 ± 0.23 | 1.87 ± 0.23 |
| VRR_S_G | 2146.4 ± 157.3 | 1953.2 ± 98.1 | 1560.0 ± 175.7 | 1469.4 ± 47.3 | 1429.0 ± 5.5 | 1468.3 ± 7.2 | 1.10 ± 0.10 | 1.38 ± 0.18 | 1.46 ± 0.12 | 1.50 ± 0.11 | 1.46 ± 0.11 |
| VRR_D_F | 19173.1 ± 807.1 | 12415.9 ± 312.7 | 11137.9 ± 404.3 | 10210.6 ± 341.0 | 7392.7 ± 249.0 | 7252.7 ± 221.1 | 1.54 ± 0.08 | 1.72 ± 0.10 | 1.88 ± 0.10 | 2.59 ± 0.14 | 2.64 ± 0.14 |
| VRR_F_D | 21909.4 ± 2228.2 | 11374.6 ± 306.4 | 8217.0 ± 168.6 | 7376.9 ± 219.1 | 5799.6 ± 199.3 | 5633.2 ± 247.1 | 1.93 ± 0.20 | 2.67 ± 0.28 | 2.97 ± 0.31 | 3.78 ± 0.41 | 3.89 ± 0.43 |
| VRR_G_P | 13822.6 ± 1284.0 | 7088.8 ± 561.7 | 6379.5 ± 261.6 | 4231.3 ± 50.2 | 4206.5 ± 147.0 | 4136.6 ± 110.2 | 1.95 ± 0.24 | 2.17 ± 0.22 | 3.27 ± 0.31 | 3.29 ± 0.33 | 3.34 ± 0.32 |
| VRR_H_S | 4142.7 ± 472.6 | 3541.0 ± 213.4 | 2515.1 ± 82.4 | 2505.9 ± 120.5 | 2584.8 ± 34.7 | 2598.7 ± 105.7 | 1.17 ± 0.15 | 1.65 ± 0.20 | 1.65 ± 0.20 | 1.60 ± 0.18 | 1.59 ± 0.19 |
| VRR_P_G | 10345.9 ± 784.9 | 6798.3 ± 966.2 | 6748.8 ± 833.9 | 4711.8 ± 696.5 | 4438.1 ± 99.3 | 4413.1 ± 57.5 | 1.52 ± 0.25 | 1.53 ± 0.22 | 2.20 ± 0.36 | 2.33 ± 0.18 | 2.34 ± 0.18 |
| VRR_S_H | 4712.5 ± 350.3 | 3553.5 ± 110.8 | 2624.1 ± 114.2 | 2435.4 ± 44.5 | 2616.7 ± 56.3 | 2569.4 ± 106.2 | 1.33 ± 0.11 | 1.80 ± 0.15 | 1.93 ± 0.15 | 1.80 ± 0.14 | 1.83 ± 0.16 |
| VRR_D_G | 33796.7 ± 1425.4 | 24535.4 ± 900.9 | 25158.5 ± 1634.7 | 24492.2 ± 1502.9 | 17316.4 ± 266.8 | 17270.3 ± 557.4 | 1.38 ± 0.08 | 1.34 ± 0.10 | 1.38 ± 0.10 | 1.95 ± 0.09 | 1.96 ± 0.10 |
| VRR_F_F | 43746.8 ± 797.6 | 32159.3 ± 637.6 | 20961.0 ± 1137.7 | 24083.4 ± 825.5 | 14463.5 ± 116.8 | 14417.7 ± 136.7 | 1.36 ± 0.04 | 2.09 ± 0.12 | 1.82 ± 0.07 | 3.02 ± 0.06 | 3.03 ± 0.06 |
| VRR_G_D | 41793.0 ± 2348.8 | 23282.0 ± 660.4 | 18208.1 ± 149.4 | 16651.2 ± 812.8 | 11831.9 ± 353.8 | 12116.5 ± 434.0 | 1.80 ± 0.11 | 2.30 ± 0.13 | 2.51 ± 0.19 | 3.53 ± 0.22 | 3.45 ± 0.23 |
| VRR_H_P | 27865.6 ± 2701.7 | 13632.0 ± 213.6 | 11971.0 ± 545.8 | 8405.3 ± 574.8 | 6646.2 ± 135.4 | 6494.9 ± 138.6 | 2.04 ± 0.20 | 2.33 ± 0.25 | 3.32 ± 0.39 | 4.19 ± 0.42 | 4.29 ± 0.43 |
| VRR_I_S | 7853.6 ± 398.7 | 7645.0 ± 628.2 | 4432.5 ± 259.3 | 4276.5 ± 159.2 | 4275.0 ± 216.3 | 4110.4 ± 65.3 | 1.03 ± 0.10 | 1.77 ± 0.14 | 1.84 ± 0.12 | 1.84 ± 0.13 | 1.91 ± 0.10 |
| VRR_P_H | 20785.3 ± 617.1 | 12386.7 ± 341.7 | 11705.3 ± 604.9 | 11015.9 ± 1333.2 | 8081.9 ± 231.7 | 8025.5 ± 192.6 | 1.68 ± 0.07 | 1.78 ± 0.11 | 1.89 ± 0.24 | 2.57 ± 0.11 | 2.59 ± 0.10 |
| VRR_S_I | 7346.7 ± 282.5 | 6815.2 ± 178.7 | 4727.4 ± 217.3 | 4143.8 ± 88.8 | 4033.7 ± 115.4 | 3980.4 ± 100.5 | 1.08 ± 0.05 | 1.55 ± 0.09 | 1.77 ± 0.08 | 1.82 ± 0.09 | 1.85 ± 0.08 |
| VRR_D_H | 63046.4 ± 817.9 | 38048.9 ± 845.0 | 37356.5 ± 616.7 | 33725.8 ± 2557.8 | 27087.8 ± 399.5 | 26801.7 ± 241.9 | 1.66 ± 0.04 | 1.69 ± 0.04 | 1.87 ± 0.14 | 2.33 ± 0.05 | 2.35 ± 0.04 |
| VRR_F_G | 86182.6 ± 864.0 | 64688.0 ± 955.8 | 37710.5 ± 457.7 | 31132.8 ± 493.1 | 25392.2 ± 760.9 | 24453.2 ± 713.0 | 1.33 ± 0.02 | 2.29 ± 0.04 | 2.77 ± 0.05 | 3.39 ± 0.11 | 3.52 ± 0.11 |
| VRR_G_F | 94632.9 ± 1679.2 | 52505.6 ± 3278.4 | 34453.0 ± 66.5 | 26922.5 ± 642.2 | 19103.5 ± 804.9 | 18818.3 ± 645.3 | 1.80 ± 0.12 | 2.75 ± 0.05 | 3.52 ± 0.10 | 4.95 ± 0.23 | 5.03 ± 0.19 |
| VRR_H_D | 83636.6 ± 323.1 | 37851.9 ± 1060.5 | 23398.5 ± 857.1 | 25392.2 ± 1014.4 | 17784.9 ± 154.8 | 17695.2 ± 384.8 | 2.21 ± 0.06 | 3.57 ± 0.13 | 3.29 ± 0.13 | 4.70 ± 0.04 | 4.73 ± 0.10 |
| VRR_I_P | 54116.2 ± 495.1 | 20041.3 ± 195.3 | 19897.7 ± 598.2 | 15012.8 ± 394.8 | 12885.1 ± 711.0 | 13015.7 ± 778.1 | 2.70 ± 0.04 | 2.72 ± 0.09 | 3.60 ± 0.10 | 4.20 ± 0.23 | 4.16 ± 0.25 |
| VRR_J_S | 12824.5 ± 254.1 | 13079.4 ± 510.4 | 8515.5 ± 203.6 | 6930.0 ± 742.9 | 7150.7 ± 91.8 | 6955.5 ± 44.0 | 0.98 ± 0.04 | 1.51 ± 0.05 | 1.85 ± 0.20 | 1.79 ± 0.04 | 1.84 ± 0.04 |
| VRR_P_I | 30579.1 ± 2063.1 | 20693.5 ± 806.0 | 19573.9 ± 2352.5 | 16527.6 ± 51.4 | 14710.5 ± 106.3 | 14486.6 ± 372.4 | 1.48 ± 0.12 | 1.56 ± 0.22 | 1.85 ± 0.12 | 2.08 ± 0.14 | 2.11 ± 0.15 |
| VRR_S_J | 13137.1 ± 247.0 | 12478.1 ± 413.4 | 8330.1 ± 271.9 | 7058.9 ± 133.6 | 6768.6 ± 134.7 | 6948.1 ± 111.5 | 1.05 ± 0.04 | 1.58 ± 0.06 | 1.86 ± 0.05 | 1.94 ± 0.05 | 1.89 ± 0.05 |
| VRR_D_I | 101692.6 ± 570.6 | 54109.9 ± 1225.7 | 52075.0 ± 4300.4 | 42883.7 ± 534.6 | 37088.2 ± 698.8 | 37205.2 ± 766.7 | 1.88 ± 0.04 | 1.95 ± 0.16 | 2.37 ± 0.03 | 2.74 ± 0.05 | 2.73 ± 0.06 |
| VRR_F_H | 140029.3 ± 799.3 | 93008.2 ± 1777.2 | 62058.0 ± 1769.0 | 51715.9 ± 894.1 | 43485.9 ± 2969.7 | 43141.9 ± 999.5 | 1.51 ± 0.03 | 2.26 ± 0.07 | 2.71 ± 0.05 | 3.22 ± 0.22 | 3.25 ± 0.08 |
| VRR_G_G | 180638.3 ± 12678.3 | 112250.1 ± 2186.0 | 52545.0 ± 1558.9 | 47479.9 ± 2313.9 | 36682.9 ± 3208.7 | 36232.2 ± 3595.6 | 1.61 ± 0.12 | 3.44 ± 0.26 | 3.80 ± 0.33 | 4.92 ± 0.55 | 4.99 ± 0.61 |
| VRR_H_F | 176621.0 ± 3923.7 | 85071.8 ± 5231.6 | 46291.9 ± 402.9 | 40978.5 ± 404.0 | 31261.1 ± 944.9 | 29539.6 ± 2569.1 | 2.08 ± 0.14 | 3.82 ± 0.09 | 4.31 ± 0.10 | 5.65 ± 0.21 | 5.98 ± 0.54 |
| VRR_I_D | 143464.8 ± 987.9 | 52970.4 ± 2096.3 | 32010.6 ± 1288.6 | 31572.4 ± 1467.4 | 22727.4 ± 324.7 | 21358.5 ± 504.7 | 2.71 ± 0.11 | 4.48 ± 0.18 | 4.54 ± 0.21 | 6.31 ± 0.10 | 6.72 ± 0.17 |
| VRR_J_P | 84567.5 ± 746.8 | 31260.0 ± 282.0 | 27223.0 ± 116.7 | 23358.3 ± 1336.9 | 17612.1 ± 410.8 | 18125.0 ± 372.8 | 2.71 ± 0.03 | 3.11 ± 0.03 | 3.62 ± 0.21 | 4.80 ± 0.12 | 4.67 ± 0.10 |
| VRR_K_S | 20775.3 ± 712.1 | 19381.5 ± 1529.8 | 12654.5 ± 768.0 | 10603.9 ± 80.9 | 10042.9 ± 320.4 | 9990.2 ± 272.3 | 1.07 ± 0.09 | 1.64 ± 0.11 | 1.96 ± 0.07 | 2.07 ± 0.10 | 2.08 ± 0.09 |
| VRR_P_J | 56632.9 ± 662.4 | 31974.7 ± 1409.5 | 27794.0 ± 648.8 | 27187.9 ± 658.0 | 21105.5 ± 1130.2 | 21167.6 ± 180.1 | 1.77 ± 0.08 | 2.04 ± 0.05 | 2.08 ± 0.06 | 2.68 ± 0.15 | 2.68 ± 0.04 |
| VRR_S_K | 20627.8 ± 360.3 | 20327.5 ± 632.5 | 13159.5 ± 272.3 | 10699.3 ± 587.0 | 10186.2 ± 305.9 | 10086.9 ± 239.1 | 1.01 ± 0.04 | 1.57 ± 0.04 | 1.93 ± 0.11 | 2.03 ± 0.07 | 2.05 ± 0.06 |
| VRR_S_S_SAMECENTER | 57.4 ± 1.1 | 56.2 ± 1.0 | 56.0 ± 0.9 | 55.7 ± 0.7 | 56.1 ± 0.5 | 56.2 ± 0.6 | 1.02 ± 0.03 | 1.02 ± 0.02 | 1.03 ± 0.02 | 1.02 ± 0.02 | 1.02 ± 0.02 |
| VRR_P_S_SAMECENTER | 391.6 ± 86.9 | 380.0 ± 55.9 | 346.2 ± 71.2 | 307.0 ± 15.9 | 310.9 ± 11.4 | 309.6 ± 18.0 | 1.03 ± 0.27 | 1.13 ± 0.34 | 1.28 ± 0.29 | 1.26 ± 0.28 | 1.26 ± 0.29 |
| VRR_S_P_SAMECENTER | 346.8 ± 42.3 | 379.3 ± 72.3 | 358.1 ± 74.0 | 305.9 ± 14.9 | 307.5 ± 8.0 | 311.1 ± 0.6 | 0.91 ± 0.21 | 0.97 ± 0.23 | 1.13 ± 0.15 | 1.13 ± 0.14 | 1.11 ± 0.14 |
| VRR_D_S_SAMECENTER | 663.1 ± 106.9 | 699.3 ± 106.4 | 669.4 ± 97.7 | 602.2 ± 12.2 | 599.1 ± 35.6 | 589.5 ± 28.9 | 0.95 ± 0.21 | 0.99 ± 0.22 | 1.10 ± 0.18 | 1.11 ± 0.19 | 1.12 ± 0.19 |
| VRR_P_P_SAMECENTER | 882.7 ± 156.9 | 905.6 ± 115.6 | 892.4 ± 159.6 | 770.8 ± 16.2 | 820.4 ± 14.2 | 741.0 ± 21.4 | 0.97 ± 0.21 | 0.99 ± 0.25 | 1.15 ± 0.21 | 1.08 ± 0.19 | 1.19 ± 0.21 |
| VRR_S_D_SAMECENTER | 665.7 ± 105.3 | 704.9 ± 140.0 | 677.5 ± 58.1 | 601.0 ± 19.6 | 604.5 ± 28.2 | 609.6 ± 7.7 | 0.94 ± 0.24 | 0.98 ± 0.18 | 1.11 ± 0.18 | 1.10 ± 0.18 | 1.09 ± 0.17 |
| VRR_D_P_SAMECENTER | 1380.3 ± 195.7 | 1373.6 ± 310.7 | 1395.5 ± 349.2 | 1334.3 ± 341.1 | 1414.9 ± 246.7 | 1399.4 ± 177.3 | 1.00 ± 0.27 | 0.99 ± 0.28 | 1.03 ± 0.30 | 0.98 ± 0.22 | 0.99 ± 0.19 |
| VRR_F_S_SAMECENTER | 1228.2 ± 151.2 | 1217.1 ± 171.1 | 1188.6 ± 59.1 | 1139.8 ± 23.1 | 1128.2 ± 31.0 | 1122.2 ± 20.1 | 1.01 ± 0.19 | 1.03 ± 0.14 | 1.08 ± 0.13 | 1.09 ± 0.14 | 1.09 ± 0.14 |
| VRR_P_D_SAMECENTER | 1413.2 ± 187.8 | 1346.3 ± 230.2 | 1366.5 ± 93.9 | 1304.1 ± 80.4 | 1450.3 ± 37.8 | 1303.4 ± 55.2 | 1.05 ± 0.23 | 1.03 ± 0.15 | 1.08 ± 0.16 | 0.97 ± 0.13 | 1.08 ± 0.15 |
| VRR_S_F_SAMECENTER | 1245.3 ± 195.0 | 1242.3 ± 236.6 | 1268.1 ± 228.2 | 1157.3 ± 158.0 | 1092.1 ± 90.8 | 1073.6 ± 99.8 | 1.00 ± 0.25 | 0.98 ± 0.23 | 1.08 ± 0.22 | 1.14 ± 0.20 | 1.16 ± 0.21 |
| VRR_D_D_SAMECENTER | 1940.8 ± 111.5 | 2046.0 ± 233.4 | 1966.3 ± 158.4 | 1929.1 ± 202.2 | 2101.0 ± 61.5 | 2195.5 ± 157.9 | 0.95 ± 0.12 | 0.99 ± 0.10 | 1.01 ± 0.12 | 0.92 ± 0.06 | 0.88 ± 0.08 |
| VRR_F_P_SAMECENTER | 1775.1 ± 317.7 | 1733.1 ± 264.7 | 1825.9 ± 202.5 | 1829.2 ± 184.7 | 2068.0 ± 129.6 | 1812.6 ± 80.2 | 1.02 ± 0.24 | 0.97 ± 0.20 | 0.97 ± 0.20 | 0.86 ± 0.16 | 0.98 ± 0.18 |
| VRR_G_S_SAMECENTER | 1450.5 ± 74.1 | 1153.6 ± 83.4 | 1484.1 ± 97.1 | 1419.4 ± 54.3 | 1444.0 ± 76.7 | 1401.8 ± 41.8 | 1.26 ± 0.11 | 0.98 ± 0.08 | 1.02 ± 0.07 | 1.00 ± 0.07 | 1.03 ± 0.06 |
| VRR_P_F_SAMECENTER | 1834.1 ± 302.3 | 2030.1 ± 322.0 | 1845.2 ± 191.4 | 1788.6 ± 135.5 | 1936.3 ± 170.3 | 1889.0 ± 346.9 | 0.90 ± 0.21 | 0.99 ± 0.19 | 1.03 ± 0.19 | 0.95 ± 0.18 | 0.97 ± 0.24 |
| VRR_S_G_SAMECENTER | 1486.0 ± 134.4 | 1214.5 ± 88.9 | 1595.1 ± 153.6 | 1474.4 ± 90.2 | 1459.0 ± 36.7 | 1437.5 ± 24.3 | 1.22 ± 0.14 | 0.93 ± 0.12 | 1.01 ± 0.11 | 1.02 ± 0.10 | 1.03 ± 0.10 |
| VRR_D_F_SAMECENTER | 4090.0 ± 349.7 | 4066.7 ± 198.4 | 3994.5 ± 268.5 | 4226.5 ± 356.3 | 3087.7 ± 231.0 | 3178.3 ± 151.7 | 1.01 ± 0.10 | 1.02 ± 0.11 | 0.97 ± 0.12 | 1.32 ± 0.15 | 1.29 ± 0.13 |
| VRR_F_D_SAMECENTER | 3677.9 ± 322.1 | 3781.9 ± 531.4 | 3748.1 ± 177.3 | 4000.5 ± 309.4 | 3294.7 ± 66.8 | 3282.9 ± 105.0 | 0.97 ± 0.16 | 0.98 ± 0.10 | 0.92 ± 0.11 | 1.12 ± 0.10 | 1.12 ± 0.10 |
| VRR_G_P_SAMECENTER | 2658.8 ± 333.7 | 2780.6 ± 136.9 | 2797.9 ± 46.5 | 2830.2 ± 83.9 | 2377.9 ± 68.6 | 2311.6 ± 39.1 | 0.96 ± 0.13 | 0.95 ± 0.12 | 0.94 ± 0.12 | 1.12 ± 0.14 | 1.15 ± 0.15 |
| VRR_H_S_SAMECENTER | 1899.2 ± 148.7 | 2245.1 ± 217.8 | 2270.1 ± 314.0 | 2315.4 ± 227.5 | 2013.8 ± 203.3 | 2123.6 ± 239.6 | 0.85 ± 0.11 | 0.84 ± 0.13 | 0.82 ± 0.10 | 0.94 ± 0.12 | 0.89 ± 0.12 |
| VRR_P_G_SAMECENTER | 2878.9 ± 197.9 | 2636.8 ± 241.4 | 2583.0 ± 173.6 | 2739.5 ± 159.3 | 2301.3 ± 52.9 | 2193.7 ± 103.8 | 1.09 ± 0.13 | 1.11 ± 0.11 | 1.05 ± 0.09 | 1.25 ± 0.09 | 1.31 ± 0.11 |
| VRR_S_H_SAMECENTER | 1950.3 ± 307.1 | 2160.2 ± 146.2 | 2305.4 ± 140.8 | 2288.7 ± 79.8 | 1850.8 ± 160.2 | 2094.4 ± 142.6 | 0.90 ± 0.15 | 0.85 ± 0.14 | 0.85 ± 0.14 | 1.05 ± 0.19 | 0.93 ± 0.16 |
| VRR_D_G_SAMECENTER | 10178.8 ± 204.9 | 10062.2 ± 596.2 | 10125.6 ± 334.5 | 8309.1 ± 457.5 | 7164.9 ± 199.8 | 7042.9 ± 48.5 | 1.01 ± 0.06 | 1.01 ± 0.04 | 1.23 ± 0.07 | 1.42 ± 0.05 | 1.45 ± 0.03 |
| VRR_F_F_SAMECENTER | 11463.5 ± 472.0 | 11036.9 ± 534.7 | 11450.6 ± 772.3 | 10376.9 ± 346.5 | 7523.3 ± 217.3 | 7456.5 ± 92.2 | 1.04 ± 0.07 | 1.00 ± 0.08 | 1.10 ± 0.06 | 1.52 ± 0.08 | 1.54 ± 0.07 |
| VRR_G_D_SAMECENTER | 9508.5 ± 603.8 | 9468.2 ± 534.8 | 10042.9 ± 36.9 | 8641.7 ± 458.8 | 7264.8 ± 342.5 | 6882.0 ± 257.4 | 1.00 ± 0.09 | 0.95 ± 0.06 | 1.10 ± 0.09 | 1.31 ± 0.10 | 1.38 ± 0.10 |
| VRR_H_P_SAMECENTER | 6617.2 ± 200.2 | 6717.9 ± 489.3 | 6715.6 ± 355.1 | 5222.4 ± 469.5 | 3768.1 ± 57.4 | 3866.9 ± 289.6 | 0.99 ± 0.08 | 0.99 ± 0.06 | 1.27 ± 0.12 | 1.76 ± 0.06 | 1.71 ± 0.14 |
| VRR_I_S_SAMECENTER | 2650.4 ± 30.7 | 2621.6 ± 173.7 | 2941.4 ± 332.3 | 2209.0 ± 153.7 | 2207.2 ± 54.4 | 2182.9 ± 88.3 | 1.01 ± 0.07 | 0.90 ± 0.10 | 1.20 ± 0.08 | 1.20 ± 0.03 | 1.21 ± 0.05 |
| VRR_P_H_SAMECENTER | 6846.9 ± 515.3 | 6389.1 ± 257.5 | 7318.1 ± 237.6 | 4848.9 ± 175.8 | 3690.5 ± 158.3 | 3776.8 ± 130.5 | 1.07 ± 0.09 | 0.94 ± 0.08 | 1.41 ± 0.12 | 1.86 ± 0.16 | 1.81 ± 0.15 |
| VRR_S_I_SAMECENTER | 2569.4 ± 67.7 | 2676.8 ± 385.1 | 2763.2 ± 189.4 | 2218.1 ± 187.2 | 2221.3 ± 96.6 | 2139.0 ± 43.4 | 0.96 ± 0.14 | 0.93 ± 0.07 | 1.16 ± 0.10 | 1.16 ± 0.06 | 1.20 ± 0.04 |
| VRR_D_H_SAMECENTER | 15680.1 ± 464.4 | 16022.6 ± 603.1 | 15955.4 ± 580.6 | 15659.1 ± 735.2 | 9868.2 ± 529.4 | 10016.7 ± 349.9 | 0.98 ± 0.05 | 0.98 ± 0.05 | 1.00 ± 0.06 | 1.59 ± 0.10 | 1.57 ± 0.07 |
| VRR_F_G_SAMECENTER | 17224.7 ± 1083.0 | 16515.6 ± 693.7 | 17304.6 ± 738.1 | 16683.5 ± 639.4 | 8753.0 ± 1008.5 | 8894.3 ± 274.2 | 1.04 ± 0.08 | 1.00 ± 0.08 | 1.03 ± 0.08 | 1.97 ± 0.26 | 1.94 ± 0.14 |
| VRR_G_F_SAMECENTER | 17185.6 ± 276.3 | 17424.8 ± 470.4 | 17888.5 ± 840.4 | 17344.2 ± 722.8 | 8345.9 ± 671.0 | 8990.1 ± 1114.1 | 0.99 ± 0.03 | 0.96 ± 0.05 | 0.99 ± 0.04 | 2.06 ± 0.17 | 1.91 ± 0.24 |
| VRR_H_D_SAMECENTER | 15978.4 ± 527.1 | 15579.0 ± 306.7 | 15482.1 ± 443.8 | 16106.1 ± 497.6 | 10787.0 ± 564.7 | 9944.5 ± 369.9 | 1.03 ± 0.04 | 1.03 ± 0.05 | 0.99 ± 0.04 | 1.48 ± 0.09 | 1.61 ± 0.08 |
| VRR_I_P_SAMECENTER | 11490.8 ± 526.6 | 9903.0 ± 644.6 | 11350.5 ± 662.9 | 11515.7 ± 773.2 | 9084.6 ± 524.6 | 9112.3 ± 680.7 | 1.16 ± 0.09 | 1.01 ± 0.08 | 1.00 ± 0.08 | 1.26 ± 0.09 | 1.26 ± 0.11 |
| VRR_J_S_SAMECENTER | 5512.2 ± 81.0 | 5988.9 ± 71.4 | 5879.3 ± 165.1 | 4905.8 ± 418.6 | 4348.4 ± 247.2 | 4283.6 ± 206.3 | 0.92 ± 0.02 | 0.94 ± 0.03 | 1.12 ± 0.10 | 1.27 ± 0.07 | 1.29 ± 0.06 |
| VRR_P_I_SAMECENTER | 11041.2 ± 444.1 | 12184.3 ± 782.6 | 12091.8 ± 1016.9 | 11500.0 ± 212.7 | 8420.3 ± 146.8 | 8686.8 ± 301.5 | 0.91 ± 0.07 | 0.91 ± 0.09 | 0.96 ± 0.04 | 1.31 ± 0.06 | 1.27 ± 0.07 |
| VRR_S_J_SAMECENTER | 5682.3 ± 1134.5 | 5562.4 ± 780.6 | 5579.6 ± 679.2 | 4284.2 ± 675.5 | 4336.9 ± 166.7 | 4260.4 ± 154.7 | 1.02 ± 0.25 | 1.02 ± 0.24 | 1.33 ± 0.34 | 1.31 ± 0.27 | 1.33 ± 0.27 |
| VRR_D_I_SAMECENTER | 22937.5 ± 48.3 | 22966.3 ± 295.3 | 23292.3 ± 1161.8 | 21257.3 ± 1373.0 | 13544.8 ± 891.2 | 12576.4 ± 801.9 | 1.00 ± 0.01 | 0.98 ± 0.05 | 1.08 ± 0.07 | 1.69 ± 0.11 | 1.82 ± 0.12 |
| VRR_F_H_SAMECENTER | 25369.5 ± 1632.7 | 25040.1 ± 395.7 | 24874.2 ± 225.6 | 24177.8 ± 364.6 | 13689.7 ± 348.4 | 13025.5 ± 201.0 | 1.01 ± 0.07 | 1.02 ± 0.07 | 1.05 ± 0.07 | 1.85 ± 0.13 | 1.95 ± 0.13 |
| VRR_G_G_SAMECENTER | 26065.0 ± 1918.4 | 25859.7 ± 818.8 | 26421.0 ± 488.1 | 23952.0 ± 503.3 | 15490.2 ± 1031.9 | 14550.0 ± 388.8 | 1.01 ± 0.08 | 0.99 ± 0.07 | 1.09 ± 0.08 | 1.68 ± 0.17 | 1.79 ± 0.14 |
| VRR_H_F_SAMECENTER | 24914.3 ± 1264.4 | 24161.2 ± 378.1 | 24373.7 ± 744.8 | 22847.8 ± 340.5 | 13001.4 ± 413.4 | 14402.5 ± 1294.2 | 1.03 ± 0.05 | 1.02 ± 0.06 | 1.09 ± 0.06 | 1.92 ± 0.11 | 1.73 ± 0.18 |
| VRR_I_D_SAMECENTER | 23264.4 ± 1366.5 | 22866.1 ± 914.4 | 23563.5 ± 458.5 | 21726.8 ± 502.3 | 11617.7 ± 436.1 | 11609.5 ± 496.3 | 1.02 ± 0.07 | 0.99 ± 0.06 | 1.07 ± 0.07 | 2.00 ± 0.14 | 2.00 ± 0.15 |
| VRR_J_P_SAMECENTER | 20192.9 ± 26.5 | 18722.0 ± 601.6 | 19045.3 ± 758.5 | 16996.8 ± 644.8 | 12410.9 ± 231.2 | 12382.8 ± 233.7 | 1.08 ± 0.03 | 1.06 ± 0.04 | 1.19 ± 0.05 | 1.63 ± 0.03 | 1.63 ± 0.03 |
| VRR_K_S_SAMECENTER | 11995.3 ± 438.9 | 11394.6 ± 292.7 | 8115.1 ± 361.1 | 5824.6 ± 139.5 | 6208.1 ± 287.5 | 6118.4 ± 388.4 | 1.05 ± 0.05 | 1.48 ± 0.09 | 2.06 ± 0.09 | 1.93 ± 0.11 | 1.96 ± 0.14 |
| VRR_P_J_SAMECENTER | 19125.1 ± 2149.4 | 19285.0 ± 489.7 | 19871.9 ± 976.8 | 17400.2 ± 324.0 | 12482.7 ± 372.2 | 12269.5 ± 383.3 | 0.99 ± 0.11 | 0.96 ± 0.12 | 1.10 ± 0.13 | 1.53 ± 0.18 | 1.56 ± 0.18 |
| VRR_S_K_SAMECENTER | 12222.8 ± 1060.8 | 11637.9 ± 986.6 | 8445.9 ± 300.6 | 6196.5 ± 565.6 | 6102.2 ± 241.5 | 6040.9 ± 313.3 | 1.05 ± 0.13 | 1.45 ± 0.14 | 1.97 ± 0.25 | 2.00 ± 0.19 | 2.02 ± 0.20 |

