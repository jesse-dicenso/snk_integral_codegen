## cxx: g++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  points: 128000  repeats: 3

Excluded kernels: VRR_S_S, VRR_S_S_SAMECENTER.

Times: mean ± sample standard deviation over 3 repeats, us for 128000 grid points (1000 kernel calls of 128 points).

Precision: median (max) relative standard deviation of the timings over all kernels

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| orig | 2.32% (27.6%) | 2.20% (17.1%) | 2.69% (27.9%) | 1.91% (69.1%) | 2.12% (40.8%) | 4.08% (30.5%) |
| ng1 | 2.16% (37.5%) | 1.75% (19.7%) | 2.76% (18.5%) | 1.58% (16.7%) | 2.04% (21.0%) | 4.40% (32.4%) |
| ng_alg | 2.00% (26.3%) | 1.79% (12.8%) | 3.25% (17.7%) | 1.85% (19.2%) | 1.99% (28.5%) | 5.02% (34.3%) |
| ng_untiled | 1.75% (16.4%) | 2.02% (13.1%) | 2.80% (14.8%) | 1.44% (21.7%) | 1.66% (11.8%) | 3.90% (18.4%) |
| ng | 1.97% (28.8%) | 2.20% (20.0%) | 3.04% (25.0%) | 1.75% (19.8%) | 1.74% (25.6%) | 3.59% (65.1%) |

### ng1 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.52 [0.94 .. 3.45] | 1.52 [0.96 .. 3.75] | 1.44 [0.87 .. 3.71] | 1.71 [0.94 .. 4.39] | 1.64 [0.96 .. 4.27] | 1.53 [0.89 .. 3.82] |
| VRR same-center | 1.01 [0.88 .. 1.25] | 0.99 [0.94 .. 1.07] | 0.99 [0.85 .. 1.21] | 1.05 [0.95 .. 1.26] | 1.00 [0.92 .. 1.13] | 0.98 [0.88 .. 1.12] |
| HRR | 1.05 [0.93 .. 1.33] | 1.05 [0.94 .. 1.29] | 1.00 [0.89 .. 1.26] | 1.14 [0.95 .. 1.67] | 1.11 [0.95 .. 1.47] | 1.03 [0.95 .. 1.23] |
| HRR same-center | 1.00 [0.79 .. 1.15] | 1.00 [0.83 .. 1.14] | 0.97 [0.81 .. 1.17] | 1.03 [0.97 .. 1.15] | 1.01 [0.91 .. 1.07] | 0.97 [0.88 .. 1.05] |
| all | 1.15 [0.79 .. 3.45] | 1.14 [0.83 .. 3.75] | 1.11 [0.81 .. 3.71] | 1.23 [0.94 .. 4.39] | 1.19 [0.91 .. 4.27] | 1.13 [0.88 .. 3.82] |

#### ng1 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.05 | 1.13 | 1.18 | 1.40 | 1.45 | 1.50 | 1.73 | 1.97 |
| VRR | double n=2 |  | 1.09 | 1.13 | 1.18 | 1.34 | 1.40 | 1.50 | 1.77 | 1.99 |
| VRR | double n=10 |  | 0.97 | 1.23 | 1.08 | 1.28 | 1.32 | 1.36 | 1.69 | 1.92 |
| VRR | float n=1 |  | 1.03 | 1.10 | 1.16 | 1.36 | 1.63 | 1.83 | 2.20 | 2.34 |
| VRR | float n=2 |  | 1.10 | 1.11 | 1.15 | 1.35 | 1.56 | 1.71 | 2.04 | 2.21 |
| VRR | float n=10 |  | 0.99 | 1.12 | 1.09 | 1.37 | 1.50 | 1.57 | 1.82 | 1.97 |
| VRR same-center | double n=1 |  | 1.00 | 0.96 | 0.97 | 1.08 | 1.05 | 1.00 | 0.99 | 0.99 |
| VRR same-center | double n=2 |  | 1.00 | 0.99 | 0.99 | 1.04 | 1.00 | 0.98 | 0.98 | 0.99 |
| VRR same-center | double n=10 |  | 0.91 | 0.96 | 0.98 | 1.01 | 1.03 | 1.01 | 1.00 | 0.98 |
| VRR same-center | float n=1 |  | 1.01 | 1.05 | 1.05 | 1.05 | 1.09 | 1.07 | 1.02 | 1.06 |
| VRR same-center | float n=2 |  | 0.99 | 1.04 | 0.98 | 1.00 | 1.02 | 0.98 | 0.99 | 1.01 |
| VRR same-center | float n=10 |  | 0.93 | 1.00 | 0.95 | 0.97 | 0.99 | 0.97 | 1.03 | 0.97 |
| HRR | double n=1 |  |  | 1.09 | 0.94 | 1.12 | 0.99 | 0.97 | 1.05 | 1.14 |
| HRR | double n=2 |  |  | 1.12 | 1.02 | 1.15 | 0.99 | 0.98 | 1.03 | 1.10 |
| HRR | double n=10 |  |  | 0.95 | 0.99 | 1.13 | 1.00 | 0.98 | 0.97 | 1.00 |
| HRR | float n=1 |  |  | 1.19 | 1.04 | 1.13 | 1.01 | 1.02 | 1.19 | 1.30 |
| HRR | float n=2 |  |  | 1.20 | 1.06 | 1.11 | 0.99 | 1.02 | 1.14 | 1.24 |
| HRR | float n=10 |  |  | 1.19 | 1.06 | 1.08 | 1.00 | 0.98 | 1.03 | 1.05 |
| HRR same-center | double n=1 |  |  | 0.97 | 1.14 | 0.97 | 1.01 | 1.02 | 1.02 | 0.94 |
| HRR same-center | double n=2 |  |  | 1.00 | 1.11 | 0.99 | 0.99 | 1.03 | 1.01 | 0.94 |
| HRR same-center | double n=10 |  |  | 0.96 | 0.99 | 0.96 | 0.99 | 1.07 | 1.03 | 0.84 |
| HRR same-center | float n=1 |  |  | 1.04 | 1.06 | 1.01 | 1.01 | 1.02 | 0.99 | 1.07 |
| HRR same-center | float n=2 |  |  | 1.02 | 1.02 | 1.04 | 1.01 | 1.00 | 0.98 | 1.01 |
| HRR same-center | float n=10 |  |  | 0.99 | 1.01 | 1.05 | 0.98 | 0.98 | 0.97 | 0.91 |

### ng_alg vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.04 [1.04 .. 4.77] | 2.01 [1.06 .. 4.91] | 1.82 [0.93 .. 4.64] | 2.41 [0.97 .. 7.50] | 2.31 [1.02 .. 6.86] | 2.04 [0.95 .. 5.86] |
| VRR same-center | 1.04 [0.92 .. 1.32] | 1.00 [0.92 .. 1.24] | 0.99 [0.89 .. 1.18] | 1.05 [0.90 .. 1.27] | 1.01 [0.92 .. 1.26] | 0.96 [0.71 .. 1.09] |
| HRR | 1.21 [0.97 .. 1.47] | 1.25 [1.02 .. 1.49] | 1.20 [1.03 .. 1.41] | 1.40 [1.01 .. 1.96] | 1.42 [1.05 .. 1.89] | 1.29 [1.05 .. 1.52] |
| HRR same-center | 1.02 [0.91 .. 1.14] | 1.02 [0.97 .. 1.14] | 1.02 [0.94 .. 1.14] | 1.04 [0.96 .. 1.27] | 1.03 [0.96 .. 1.21] | 1.00 [0.86 .. 1.19] |
| all | 1.31 [0.91 .. 4.77] | 1.30 [0.92 .. 4.91] | 1.25 [0.89 .. 4.64] | 1.43 [0.90 .. 7.50] | 1.39 [0.92 .. 6.86] | 1.29 [0.71 .. 5.86] |

#### ng_alg vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.06 | 1.13 | 1.27 | 1.77 | 1.89 | 2.01 | 2.56 | 3.34 |
| VRR | double n=2 |  | 1.10 | 1.12 | 1.27 | 1.64 | 1.84 | 2.06 | 2.61 | 3.15 |
| VRR | double n=10 |  | 0.97 | 1.11 | 1.17 | 1.59 | 1.63 | 1.74 | 2.37 | 2.82 |
| VRR | float n=1 |  | 1.06 | 1.11 | 1.26 | 1.69 | 2.24 | 2.58 | 3.47 | 4.40 |
| VRR | float n=2 |  | 1.11 | 1.11 | 1.24 | 1.66 | 2.09 | 2.43 | 3.34 | 4.09 |
| VRR | float n=10 |  | 1.04 | 1.02 | 1.10 | 1.60 | 1.88 | 2.11 | 2.85 | 3.47 |
| VRR same-center | double n=1 |  | 0.97 | 0.98 | 1.03 | 1.08 | 1.06 | 1.01 | 1.01 | 1.07 |
| VRR same-center | double n=2 |  | 1.01 | 1.00 | 0.98 | 1.04 | 1.01 | 0.99 | 0.96 | 1.04 |
| VRR same-center | double n=10 |  | 0.93 | 1.02 | 0.95 | 1.00 | 0.98 | 1.01 | 0.98 | 1.03 |
| VRR same-center | float n=1 |  | 0.97 | 1.06 | 1.03 | 1.06 | 1.06 | 1.05 | 1.03 | 1.10 |
| VRR same-center | float n=2 |  | 0.99 | 1.03 | 0.98 | 1.00 | 1.01 | 0.98 | 0.99 | 1.05 |
| VRR same-center | float n=10 |  | 0.98 | 0.92 | 0.90 | 0.95 | 0.97 | 0.91 | 0.99 | 1.01 |
| HRR | double n=1 |  |  | 1.10 | 1.01 | 1.26 | 1.19 | 1.12 | 1.20 | 1.34 |
| HRR | double n=2 |  |  | 1.16 | 1.09 | 1.35 | 1.22 | 1.17 | 1.24 | 1.35 |
| HRR | double n=10 |  |  | 1.06 | 1.03 | 1.23 | 1.29 | 1.18 | 1.16 | 1.26 |
| HRR | float n=1 |  |  | 1.12 | 1.07 | 1.28 | 1.26 | 1.29 | 1.49 | 1.72 |
| HRR | float n=2 |  |  | 1.18 | 1.09 | 1.33 | 1.29 | 1.32 | 1.52 | 1.70 |
| HRR | float n=10 |  |  | 1.13 | 1.08 | 1.19 | 1.27 | 1.26 | 1.34 | 1.41 |
| HRR same-center | double n=1 |  |  | 0.94 | 1.13 | 0.98 | 1.01 | 1.04 | 1.04 | 1.01 |
| HRR same-center | double n=2 |  |  | 0.98 | 1.11 | 0.98 | 0.99 | 1.01 | 1.03 | 1.04 |
| HRR same-center | double n=10 |  |  | 1.04 | 0.99 | 0.98 | 0.98 | 1.00 | 1.04 | 1.06 |
| HRR same-center | float n=1 |  |  | 1.03 | 1.06 | 0.99 | 1.03 | 1.00 | 0.99 | 1.13 |
| HRR same-center | float n=2 |  |  | 1.02 | 1.02 | 1.00 | 1.02 | 0.98 | 0.98 | 1.15 |
| HRR same-center | float n=10 |  |  | 0.91 | 1.01 | 0.95 | 0.92 | 0.95 | 1.00 | 1.14 |

### ng_untiled vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.45 [0.97 .. 8.12] | 2.33 [0.95 .. 8.01] | 2.07 [0.95 .. 6.54] | 2.50 [0.93 .. 8.33] | 2.42 [0.94 .. 8.25] | 2.21 [0.97 .. 6.85] |
| VRR same-center | 1.06 [0.92 .. 1.52] | 1.02 [0.93 .. 1.43] | 1.00 [0.91 .. 1.19] | 1.07 [0.89 .. 1.55] | 1.01 [0.91 .. 1.44] | 1.01 [0.83 .. 1.34] |
| HRR | 1.30 [0.85 .. 1.69] | 1.36 [0.88 .. 1.68] | 1.37 [1.05 .. 1.56] | 1.41 [0.93 .. 2.13] | 1.46 [0.91 .. 2.04] | 1.42 [1.02 .. 1.66] |
| HRR same-center | 1.04 [0.94 .. 1.20] | 1.04 [0.98 .. 1.21] | 1.03 [0.95 .. 1.13] | 1.06 [0.95 .. 1.35] | 1.06 [0.95 .. 1.32] | 1.06 [0.91 .. 1.30] |
| all | 1.42 [0.85 .. 8.12] | 1.39 [0.88 .. 8.01] | 1.34 [0.91 .. 6.54] | 1.46 [0.89 .. 8.33] | 1.43 [0.91 .. 8.25] | 1.38 [0.83 .. 6.85] |

#### ng_untiled vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.01 | 1.06 | 1.29 | 1.85 | 2.14 | 2.58 | 3.49 | 4.64 |
| VRR | double n=2 |  | 1.01 | 1.00 | 1.23 | 1.75 | 2.06 | 2.49 | 3.43 | 4.21 |
| VRR | double n=10 |  | 1.01 | 1.23 | 1.27 | 1.74 | 1.80 | 1.95 | 2.77 | 3.51 |
| VRR | float n=1 |  | 1.02 | 1.02 | 1.26 | 1.77 | 2.36 | 2.74 | 3.71 | 4.65 |
| VRR | float n=2 |  | 1.03 | 1.00 | 1.21 | 1.74 | 2.22 | 2.63 | 3.64 | 4.47 |
| VRR | float n=10 |  | 1.11 | 1.04 | 1.21 | 1.73 | 2.03 | 2.31 | 3.05 | 3.78 |
| VRR same-center | double n=1 |  | 1.00 | 0.99 | 1.08 | 1.11 | 1.07 | 1.02 | 1.01 | 1.11 |
| VRR same-center | double n=2 |  | 1.01 | 1.01 | 0.99 | 1.06 | 1.02 | 1.00 | 0.97 | 1.08 |
| VRR same-center | double n=10 |  | 0.95 | 1.05 | 0.95 | 1.01 | 0.98 | 1.02 | 0.99 | 1.03 |
| VRR same-center | float n=1 |  | 1.01 | 1.03 | 1.00 | 1.08 | 1.06 | 1.06 | 1.03 | 1.15 |
| VRR same-center | float n=2 |  | 0.99 | 1.03 | 0.97 | 1.01 | 1.01 | 0.97 | 1.00 | 1.09 |
| VRR same-center | float n=10 |  | 1.08 | 1.02 | 0.96 | 0.97 | 1.00 | 0.95 | 1.02 | 1.06 |
| HRR | double n=1 |  |  | 0.91 | 0.87 | 1.23 | 1.18 | 1.25 | 1.43 | 1.58 |
| HRR | double n=2 |  |  | 0.88 | 0.90 | 1.28 | 1.26 | 1.35 | 1.49 | 1.62 |
| HRR | double n=10 |  |  | 1.09 | 1.07 | 1.40 | 1.53 | 1.35 | 1.31 | 1.48 |
| HRR | float n=1 |  |  | 1.05 | 0.95 | 1.29 | 1.20 | 1.34 | 1.59 | 1.77 |
| HRR | float n=2 |  |  | 0.97 | 0.92 | 1.32 | 1.28 | 1.45 | 1.63 | 1.83 |
| HRR | float n=10 |  |  | 1.08 | 1.05 | 1.36 | 1.44 | 1.53 | 1.43 | 1.52 |
| HRR same-center | double n=1 |  |  | 0.96 | 1.12 | 0.98 | 1.03 | 1.05 | 1.04 | 1.06 |
| HRR same-center | double n=2 |  |  | 0.98 | 1.11 | 1.00 | 1.00 | 1.02 | 1.03 | 1.11 |
| HRR same-center | double n=10 |  |  | 1.02 | 1.00 | 0.98 | 0.98 | 1.02 | 1.04 | 1.07 |
| HRR same-center | float n=1 |  |  | 1.02 | 1.03 | 0.99 | 1.03 | 1.00 | 0.99 | 1.27 |
| HRR same-center | float n=2 |  |  | 1.02 | 1.03 | 1.01 | 1.02 | 0.98 | 0.98 | 1.27 |
| HRR same-center | float n=10 |  |  | 1.01 | 1.08 | 1.02 | 0.98 | 0.96 | 1.02 | 1.23 |

### ng vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 2.45 [0.96 .. 8.14] | 2.33 [0.93 .. 8.08] | 2.44 [1.06 .. 8.89] | 2.49 [0.91 .. 8.30] | 2.42 [0.94 .. 8.22] | 2.39 [1.03 .. 8.83] |
| VRR same-center | 1.05 [0.96 .. 1.53] | 1.02 [0.87 .. 1.42] | 1.66 [0.95 .. 3.27] | 1.07 [0.89 .. 1.55] | 1.02 [0.93 .. 1.45] | 1.23 [0.81 .. 2.07] |
| HRR | 1.57 [1.04 .. 2.21] | 1.63 [1.10 .. 2.19] | 1.97 [1.09 .. 2.58] | 1.66 [1.05 .. 3.02] | 1.65 [1.08 .. 2.51] | 1.73 [0.95 .. 2.54] |
| HRR same-center | 1.06 [0.88 .. 1.20] | 1.11 [0.94 .. 1.25] | 1.27 [1.03 .. 1.54] | 1.11 [0.83 .. 1.65] | 1.14 [0.87 .. 1.54] | 1.13 [0.90 .. 1.38] |
| all | 1.47 [0.88 .. 8.14] | 1.46 [0.87 .. 8.08] | 1.83 [0.95 .. 8.89] | 1.52 [0.83 .. 8.30] | 1.49 [0.87 .. 8.22] | 1.58 [0.81 .. 8.83] |

#### ng vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  | 1.00 | 1.06 | 1.30 | 1.85 | 2.17 | 2.59 | 3.50 | 4.62 |
| VRR | double n=2 |  | 1.00 | 0.99 | 1.24 | 1.74 | 2.07 | 2.51 | 3.42 | 4.22 |
| VRR | double n=10 |  | 1.06 | 1.21 | 1.25 | 1.86 | 2.29 | 2.45 | 3.47 | 4.40 |
| VRR | float n=1 |  | 1.03 | 0.99 | 1.22 | 1.77 | 2.39 | 2.72 | 3.69 | 4.64 |
| VRR | float n=2 |  | 1.02 | 0.99 | 1.21 | 1.74 | 2.24 | 2.63 | 3.64 | 4.38 |
| VRR | float n=10 |  | 1.09 | 1.07 | 1.23 | 1.77 | 2.21 | 2.45 | 3.47 | 4.39 |
| VRR same-center | double n=1 |  | 0.99 | 0.98 | 1.07 | 1.11 | 1.07 | 0.99 | 1.02 | 1.11 |
| VRR same-center | double n=2 |  | 1.00 | 1.00 | 0.98 | 1.07 | 1.03 | 0.98 | 0.98 | 1.07 |
| VRR same-center | double n=10 |  | 1.03 | 1.01 | 0.99 | 1.20 | 1.63 | 1.98 | 2.20 | 2.24 |
| VRR same-center | float n=1 |  | 1.05 | 1.02 | 1.06 | 1.05 | 1.07 | 1.05 | 1.04 | 1.15 |
| VRR same-center | float n=2 |  | 0.99 | 1.03 | 0.98 | 1.05 | 1.02 | 0.99 | 1.01 | 1.08 |
| VRR same-center | float n=10 |  | 1.12 | 1.04 | 0.93 | 0.94 | 1.08 | 1.20 | 1.54 | 1.60 |
| HRR | double n=1 |  |  | 1.04 | 1.07 | 1.55 | 1.49 | 1.39 | 1.75 | 1.91 |
| HRR | double n=2 |  |  | 1.10 | 1.13 | 1.61 | 1.57 | 1.56 | 1.81 | 1.85 |
| HRR | double n=10 |  |  | 1.09 | 1.17 | 1.51 | 2.12 | 2.21 | 2.14 | 2.31 |
| HRR | float n=1 |  |  | 1.05 | 1.13 | 1.38 | 1.50 | 1.52 | 1.85 | 2.21 |
| HRR | float n=2 |  |  | 1.08 | 1.13 | 1.51 | 1.59 | 1.66 | 1.81 | 1.92 |
| HRR | float n=10 |  |  | 1.04 | 0.99 | 1.30 | 1.67 | 1.84 | 1.96 | 2.16 |
| HRR same-center | double n=1 |  |  | 0.90 | 1.19 | 1.12 | 1.05 | 1.00 | 1.13 | 1.03 |
| HRR same-center | double n=2 |  |  | 1.00 | 1.24 | 1.15 | 1.11 | 1.07 | 1.15 | 1.08 |
| HRR same-center | double n=10 |  |  | 1.03 | 1.13 | 1.19 | 1.12 | 1.26 | 1.33 | 1.45 |
| HRR same-center | float n=1 |  |  | 0.89 | 0.89 | 1.00 | 1.09 | 1.10 | 1.09 | 1.33 |
| HRR same-center | float n=2 |  |  | 0.87 | 1.08 | 1.05 | 1.11 | 1.07 | 1.13 | 1.34 |
| HRR same-center | float n=10 |  |  | 0.96 | 1.20 | 1.05 | 0.98 | 1.04 | 1.14 | 1.34 |

### Accuracy: max over kernels of max|err| / max|ref| (long double reference, one batch)

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| orig | 4.4e-16 (HRR_G_F) | 1.6e-14 (HRR_F_H) | 4.3e-07 (HRR_F_G) | 8.4e-06 (HRR_F_G) |
| ng1 | 4.6e-16 (HRR_D_F) | 1.8e-14 (HRR_F_G) | 3.4e-07 (HRR_D_F) | 7.4e-06 (HRR_F_H) |
| ng_alg | 5.9e-16 (HRR_F_G) | 1.8e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 7.3e-06 (HRR_F_H) |
| ng_untiled | 5.9e-16 (HRR_F_G) | 2.2e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 6.7e-06 (HRR_F_H) |
| ng | 5.9e-16 (HRR_F_G) | 2.2e-14 (HRR_F_H) | 4.7e-07 (HRR_D_F) | 6.7e-06 (HRR_F_H) |

Kernels more than 10x less accurate than orig (and above 1e-14 double / 1e-6 float): none

### Fastest variant per kernel (time relative to orig; ties within 3% listed)

| kernel | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | ng_alg, ng1 (1.10x) | ng_alg (1.16x) | ng, ng_untiled, ng_alg (1.09x) | ng1 (1.19x) | ng1, ng_alg (1.20x) | ng1 (1.19x) |
| HRR_D_P | ng (1.08x) | ng (1.14x) | ng (1.22x) | ng (1.09x) | ng (1.12x) | ng_alg (1.12x) |
| HRR_P_D | ng, ng_alg (1.05x) | ng_alg, ng (1.12x) | ng (1.13x) | ng (1.17x) | ng, ng_alg (1.15x) | ng1, ng_untiled (1.09x) |
| HRR_D_D | ng (1.79x) | ng (1.86x) | ng (1.70x) | ng (1.63x) | ng (1.84x) | ng, ng_untiled (1.57x) |
| HRR_F_P | ng (1.41x) | ng (1.52x) | ng (1.38x) | ng (1.31x) | ng (1.35x) | ng_untiled (1.23x) |
| HRR_P_F | ng (1.46x) | ng (1.46x) | ng (1.49x) | ng, ng_untiled (1.22x) | ng (1.39x) | ng_untiled (1.31x) |
| HRR_D_F | ng (1.40x) | ng (1.55x) | ng (2.39x) | ng (1.44x) | ng (1.66x) | ng (1.73x) |
| HRR_F_D | ng (1.43x) | ng (1.56x) | ng (2.39x) | ng (1.42x) | ng (1.57x) | ng (1.72x) |
| HRR_G_P | ng (1.63x) | ng (1.63x) | ng (1.92x) | ng (1.57x) | ng (1.59x) | ng (1.64x) |
| HRR_P_G | ng (1.51x) | ng (1.53x) | ng (1.83x) | ng (1.59x) | ng (1.53x) | ng (1.58x) |
| HRR_D_G | ng (1.32x) | ng (1.52x) | ng (2.21x) | ng (1.45x) | ng (1.64x) | ng (2.10x) |
| HRR_F_F | ng, ng_untiled (1.20x) | ng (1.43x) | ng (1.86x) | ng (1.52x) | ng (1.69x) | ng (1.66x) |
| HRR_G_D | ng (1.35x) | ng (1.55x) | ng (2.13x) | ng (1.41x) | ng (1.61x) | ng (1.92x) |
| HRR_H_P | ng (1.54x) | ng (1.69x) | ng (2.50x) | ng (1.73x) | ng (1.76x) | ng (1.75x) |
| HRR_P_H | ng (1.56x) | ng (1.65x) | ng (2.41x) | ng (1.50x) | ng (1.64x) | ng (1.79x) |
| HRR_D_H | ng (1.60x) | ng (1.63x) | ng (1.91x) | ng (1.56x) | ng (1.53x) | ng (1.80x) |
| HRR_F_G | ng (2.02x) | ng (1.92x) | ng (2.31x) | ng (2.10x) | ng (1.94x) | ng (2.00x) |
| HRR_G_F | ng (2.16x) | ng (2.19x) | ng (2.33x) | ng (2.62x) | ng (2.25x) | ng (2.19x) |
| HRR_H_D | ng (1.49x) | ng (1.58x) | ng (2.07x) | ng (1.51x) | ng (1.53x) | ng (1.59x) |
| HRR_I_P | ng, ng_untiled (1.52x) | ng (1.74x) | ng (2.10x) | ng (1.84x) | ng (1.96x) | ng (2.14x) |
| HRR_P_I | ng (1.84x) | ng (1.87x) | ng (2.17x) | ng (1.68x) | ng (1.78x) | ng (2.11x) |
| HRR_D_I | ng (2.19x) | ng (2.03x) | ng (2.26x) | ng (2.66x) | ng (2.07x) | ng (2.18x) |
| HRR_F_H | ng (2.01x) | ng (1.95x) | ng (2.54x) | ng (2.38x) | ng_untiled (1.87x) | ng (2.21x) |
| HRR_G_G | ng (1.74x) | ng (1.74x) | ng (2.58x) | ng (1.88x) | ng (1.80x) | ng (2.39x) |
| HRR_H_F | ng (1.80x) | ng (1.78x) | ng (2.38x) | ng (2.26x) | ng (1.98x) | ng (2.54x) |
| HRR_I_D | ng (2.21x) | ng (2.09x) | ng (2.17x) | ng (3.02x) | ng (2.51x) | ng (2.28x) |
| HRR_J_P | ng (1.65x) | ng (1.71x) | ng (2.12x) | ng (1.84x) | ng (1.82x) | ng (1.92x) |
| HRR_P_J | ng (1.85x) | ng (1.69x) | ng (2.15x) | ng (1.69x) | ng_untiled (1.75x) | ng (1.69x) |
| HRR_P_P_SAMECENTER | orig (1.00x) | orig, ng1, ng, ng_untiled, ng_alg (1.00x) | ng_alg, ng, ng_untiled (1.04x) | ng1, ng_alg, ng_untiled (1.04x) | ng_alg, ng_untiled, ng1, orig (1.02x) | ng_untiled, orig, ng1 (1.01x) |
| HRR_D_P_SAMECENTER | ng (1.19x) | ng (1.25x) | ng (1.12x) | ng1, ng_alg (1.06x) | ng (1.06x) | ng (1.20x) |
| HRR_P_D_SAMECENTER | ng (1.20x) | ng (1.23x) | ng (1.14x) | ng_untiled, ng_alg, ng1 (1.08x) | ng (1.10x) | ng (1.19x) |
| HRR_D_D_SAMECENTER | ng (1.13x) | ng (1.11x) | ng (1.11x) | ng_alg, ng_untiled, orig, ng1, ng (1.00x) | ng, ng1 (1.03x) | ng, ng1 (1.07x) |
| HRR_F_P_SAMECENTER | ng (1.14x) | ng (1.17x) | ng (1.23x) | ng1, ng (1.05x) | ng, ng1 (1.05x) | ng1 (1.05x) |
| HRR_P_F_SAMECENTER | ng (1.09x) | ng (1.16x) | ng (1.24x) | ng1, orig, ng (1.00x) | ng, ng1 (1.06x) | ng, ng1, ng_untiled (1.06x) |
| HRR_D_F_SAMECENTER | ng, ng1, ng_untiled, ng_alg (1.04x) | ng (1.05x) | ng (1.18x) | ng (1.16x) | ng (1.14x) | ng_untiled, ng, ng_alg (1.05x) |
| HRR_F_D_SAMECENTER | ng_untiled, ng, ng1, ng_alg (1.05x) | ng (1.05x) | ng (1.07x) | ng (1.14x) | ng (1.17x) | ng1, orig, ng (1.02x) |
| HRR_G_P_SAMECENTER | ng (1.12x) | ng (1.13x) | ng (1.11x) | ng (1.05x) | ng (1.07x) | orig (1.00x) |
| HRR_P_G_SAMECENTER | ng_untiled, ng, ng_alg, orig (1.02x) | ng (1.22x) | ng (1.14x) | ng, orig (1.02x) | ng (1.09x) | orig, ng_untiled, ng, ng1 (1.00x) |
| HRR_D_G_SAMECENTER | ng_untiled, ng_alg (1.06x) | ng, ng_untiled (1.05x) | ng (1.31x) | ng (1.08x) | ng (1.04x) | ng (1.06x) |
| HRR_F_F_SAMECENTER | ng_alg, ng_untiled (1.09x) | ng, ng_alg, ng_untiled, ng1 (1.04x) | ng (1.21x) | ng (1.05x) | ng (1.05x) | ng, orig (1.02x) |
| HRR_G_D_SAMECENTER | ng1, ng_alg, ng_untiled, orig (1.02x) | ng, ng1 (1.09x) | ng (1.30x) | ng (1.12x) | ng (1.07x) | ng, orig (1.03x) |
| HRR_H_P_SAMECENTER | ng_untiled, ng1, ng_alg, ng (1.03x) | ng (1.06x) | ng (1.24x) | ng (1.15x) | ng (1.12x) | ng, ng1 (1.05x) |
| HRR_P_H_SAMECENTER | ng_untiled, ng_alg (1.07x) | ng (1.09x) | ng (1.24x) | ng (1.10x) | ng (1.08x) | ng (1.05x) |
| HRR_D_H_SAMECENTER | ng (1.10x) | ng (1.15x) | ng (1.37x) | ng (1.10x) | ng (1.15x) | ng (1.14x) |
| HRR_F_G_SAMECENTER | ng (1.10x) | ng (1.11x) | ng (1.26x) | orig, ng1, ng_alg (1.00x) | orig, ng1, ng_alg (1.00x) | ng (1.11x) |
| HRR_G_F_SAMECENTER | ng (1.07x) | ng (1.10x) | ng (1.23x) | orig, ng1, ng_alg, ng_untiled (1.00x) | orig, ng, ng1, ng_alg (1.00x) | ng (1.11x) |
| HRR_H_D_SAMECENTER | ng (1.11x) | ng (1.14x) | ng (1.37x) | ng (1.11x) | ng (1.16x) | ng (1.24x) |
| HRR_I_P_SAMECENTER | ng (1.20x) | ng (1.19x) | ng (1.36x) | ng (1.33x) | ng (1.28x) | ng (1.20x) |
| HRR_P_I_SAMECENTER | ng (1.20x) | ng (1.20x) | ng (1.39x) | ng (1.28x) | ng (1.28x) | ng (1.08x) |
| HRR_D_I_SAMECENTER | ng, ng_untiled (1.08x) | ng, ng_untiled (1.14x) | ng (1.49x) | ng_untiled (1.21x) | ng_untiled (1.24x) | ng, ng_untiled (1.34x) |
| HRR_F_H_SAMECENTER | orig (1.00x) | ng_untiled, ng, orig (1.03x) | ng (1.42x) | ng (1.65x) | ng (1.42x) | ng (1.34x) |
| HRR_G_G_SAMECENTER | orig, ng_untiled (1.00x) | ng_untiled, orig (1.03x) | ng (1.37x) | ng (1.53x) | ng (1.50x) | ng (1.36x) |
| HRR_H_F_SAMECENTER | orig, ng_untiled (1.00x) | ng_untiled (1.03x) | ng (1.36x) | ng (1.62x) | ng (1.54x) | ng (1.38x) |
| HRR_I_D_SAMECENTER | ng, ng_untiled (1.11x) | ng, ng_untiled (1.17x) | ng (1.47x) | ng_untiled (1.23x) | ng_untiled (1.25x) | ng, ng_untiled (1.27x) |
| HRR_J_P_SAMECENTER | ng_untiled, ng (1.16x) | ng, ng_untiled (1.21x) | ng (1.54x) | ng_untiled, ng (1.20x) | ng (1.26x) | ng (1.37x) |
| HRR_P_J_SAMECENTER | ng_untiled, ng (1.20x) | ng_untiled, ng (1.21x) | ng (1.50x) | ng_untiled, ng (1.21x) | ng, ng_untiled (1.27x) | ng (1.35x) |
| VRR_P_S | ng_alg, ng1 (1.07x) | ng_alg, ng1 (1.08x) | ng_untiled, ng (1.07x) | ng1, ng_alg (1.07x) | ng_alg (1.09x) | ng, ng_untiled (1.08x) |
| VRR_S_P | ng1, ng_alg (1.05x) | ng_alg, ng1 (1.12x) | ng (1.06x) | ng_alg (1.07x) | ng1, ng_alg (1.14x) | ng_untiled (1.14x) |
| VRR_D_S | ng_alg, ng1 (1.04x) | ng1, ng_alg (1.10x) | ng1, ng_untiled, ng (1.21x) | ng1, orig (1.02x) | ng1 (1.06x) | ng1 (1.10x) |
| VRR_P_P | ng1, ng_alg (1.32x) | ng1, ng_alg (1.26x) | ng_untiled, ng1, ng (1.30x) | ng1 (1.29x) | ng_alg, ng1 (1.25x) | ng1 (1.19x) |
| VRR_S_D | ng_alg, ng1 (1.07x) | ng_alg, ng1 (1.06x) | ng_alg, ng_untiled (1.24x) | ng_alg (1.12x) | ng_alg, ng1 (1.06x) | ng1, ng (1.09x) |
| VRR_D_P | ng, ng_untiled (1.57x) | ng_alg, ng1 (1.48x) | ng_untiled (1.26x) | ng_alg, ng_untiled (1.51x) | ng_alg (1.48x) | ng (1.37x) |
| VRR_F_S | ng_untiled, ng (1.13x) | ng_untiled, ng, ng_alg (1.15x) | ng_untiled, ng_alg, ng (1.28x) | ng, ng_untiled, ng_alg (1.14x) | ng_alg, ng, ng_untiled (1.13x) | ng, ng_untiled (1.15x) |
| VRR_P_D | ng_alg, ng1, ng_untiled, ng (1.45x) | ng1, ng_alg (1.40x) | ng_untiled, ng (1.29x) | ng_alg, ng1, ng_untiled, ng (1.33x) | ng1, ng_alg (1.28x) | ng, ng_untiled (1.21x) |
| VRR_S_F | ng_untiled, ng, ng_alg (1.15x) | ng, ng_untiled (1.15x) | ng, ng_untiled (1.26x) | ng_untiled, ng, ng_alg (1.14x) | ng, ng_untiled, ng_alg (1.14x) | ng_untiled, ng (1.22x) |
| VRR_D_D | ng, ng_untiled (2.52x) | ng, ng_untiled (2.17x) | ng (2.27x) | ng_untiled, ng (2.41x) | ng, ng_untiled (2.08x) | ng (2.12x) |
| VRR_F_P | ng_untiled, ng (2.73x) | ng_untiled, ng (2.65x) | ng, ng_untiled (2.40x) | ng_untiled, ng (2.62x) | ng_untiled, ng (2.57x) | ng, ng_untiled (2.63x) |
| VRR_G_S | ng_alg, ng, ng_untiled (1.25x) | ng_alg, ng_untiled (1.26x) | ng_untiled, ng (1.37x) | ng_untiled, ng_alg, ng (1.23x) | ng_alg (1.26x) | ng, ng_untiled (1.26x) |
| VRR_P_F | ng_untiled, ng (2.14x) | ng_untiled, ng (1.92x) | ng (2.03x) | ng, ng_untiled, ng_alg (1.91x) | ng, ng_untiled (1.97x) | ng_untiled, ng (2.02x) |
| VRR_S_G | ng_alg, ng, ng_untiled (1.22x) | ng_alg, ng_untiled (1.25x) | ng_untiled, ng, ng_alg (1.50x) | ng_alg, ng, ng_untiled (1.21x) | ng_alg, ng_untiled, ng (1.26x) | ng (1.26x) |
| VRR_D_F | ng (2.23x) | ng, ng_untiled (2.10x) | ng (2.67x) | ng (2.40x) | ng (2.33x) | ng (2.46x) |
| VRR_F_D | ng (3.05x) | ng, ng_untiled (2.71x) | ng (2.98x) | ng, ng_untiled (3.25x) | ng, ng_untiled (2.98x) | ng (2.94x) |
| VRR_G_P | ng_untiled, ng (3.50x) | ng, ng_untiled (3.41x) | ng (3.38x) | ng_untiled, ng (5.57x) | ng_untiled, ng (4.26x) | ng, ng_untiled (3.34x) |
| VRR_H_S | ng_untiled, ng_alg, ng (1.45x) | ng_untiled, ng_alg, ng (1.45x) | ng_untiled (1.36x) | ng, ng_untiled, ng_alg (1.45x) | ng_untiled, ng, ng_alg (1.46x) | ng_untiled, ng (1.45x) |
| VRR_P_G | ng_untiled, ng, ng_alg (2.00x) | ng, ng_untiled (1.97x) | ng (2.79x) | ng, ng_untiled, ng_alg (1.92x) | ng, ng_untiled (1.97x) | ng (2.22x) |
| VRR_S_H | ng, ng_untiled, ng_alg (1.53x) | ng_untiled, ng, ng_alg (1.43x) | ng (1.51x) | ng_untiled, ng, ng_alg (1.53x) | ng_untiled, ng, ng_alg (1.52x) | ng_alg, ng, ng_untiled (1.55x) |
| VRR_D_G | ng_untiled, ng (2.10x) | ng, ng_untiled (1.99x) | ng (1.91x) | ng_untiled, ng (2.19x) | ng_alg, ng_untiled, ng (2.06x) | ng (2.14x) |
| VRR_F_F | ng, ng_untiled (3.12x) | ng, ng_untiled (3.29x) | ng (3.53x) | ng_alg (4.14x) | ng_untiled, ng (3.34x) | ng_untiled, ng_alg (2.42x) |
| VRR_G_D | ng, ng_untiled (3.42x) | ng, ng_untiled (3.50x) | ng (3.11x) | ng_alg, ng (3.76x) | ng, ng_untiled (4.03x) | ng (3.84x) |
| VRR_H_P | ng (4.59x) | ng (3.95x) | ng (3.35x) | ng, ng_untiled (4.46x) | ng, ng_untiled (4.22x) | ng (3.96x) |
| VRR_I_S | ng_untiled, ng (1.84x) | ng_untiled, ng (1.83x) | ng_untiled, ng (1.83x) | ng_untiled (1.88x) | ng_untiled, ng (1.88x) | ng, ng_untiled (1.87x) |
| VRR_P_H | ng, ng_untiled (2.33x) | ng, ng_untiled (2.11x) | ng (2.33x) | ng, ng_untiled (2.42x) | ng, ng_untiled (2.28x) | ng (2.70x) |
| VRR_S_I | ng_untiled, ng (1.82x) | ng_untiled, ng (1.84x) | ng, ng_untiled (1.77x) | ng_untiled (1.83x) | ng_untiled, ng (1.83x) | ng_untiled (1.72x) |
| VRR_D_H | ng, ng_untiled (2.53x) | ng, ng_untiled (2.62x) | ng (2.38x) | ng1 (2.78x) | ng1, ng, ng_untiled (2.68x) | ng, ng_untiled (2.42x) |
| VRR_F_G | ng, ng_untiled (3.81x) | ng, ng_untiled (3.81x) | ng (4.73x) | ng_untiled, ng (4.08x) | ng_untiled, ng, ng_alg (4.05x) | ng (4.54x) |
| VRR_G_F | ng, ng_untiled (5.33x) | ng, ng_untiled (5.54x) | ng (7.03x) | ng_untiled, ng, ng_alg (5.50x) | ng_untiled, ng, ng_alg (5.71x) | ng (7.10x) |
| VRR_H_D | ng_untiled, ng (5.97x) | ng_untiled, ng (6.08x) | ng (5.88x) | ng_untiled, ng, ng_alg (6.00x) | ng, ng_untiled (6.17x) | ng (5.50x) |
| VRR_I_P | ng, ng_untiled (6.17x) | ng, ng_untiled (5.70x) | ng (4.95x) | ng, ng_untiled (6.31x) | ng, ng_untiled (6.15x) | ng (4.91x) |
| VRR_J_S | ng_untiled, ng (2.14x) | ng_untiled, ng (2.05x) | ng (1.89x) | ng_untiled, ng (2.13x) | ng_untiled, ng (2.09x) | ng, ng_untiled (1.99x) |
| VRR_P_I | ng, ng_untiled (2.63x) | ng_untiled, ng (2.40x) | ng (2.39x) | ng_untiled, ng (3.58x) | ng_untiled, ng (3.08x) | ng (2.65x) |
| VRR_S_J | ng_untiled, ng (2.16x) | ng_untiled, ng (2.06x) | ng (2.00x) | ng_untiled, ng (2.17x) | ng_untiled, ng (2.11x) | ng_untiled (2.03x) |
| VRR_D_I | ng, ng_untiled (3.85x) | ng, ng_untiled (3.40x) | ng, ng_untiled (2.91x) | ng_alg (3.88x) | ng_alg, ng_untiled (3.35x) | ng_untiled, ng_alg (2.83x) |
| VRR_F_H | ng_untiled (4.21x) | ng_untiled (3.80x) | ng (4.53x) | ng_alg, ng_untiled, ng (3.99x) | ng_untiled (4.61x) | ng (4.87x) |
| VRR_G_G | ng_untiled (6.73x) | ng_untiled, ng (5.95x) | ng (7.29x) | ng, ng_untiled (6.16x) | ng_untiled, ng, ng_alg (6.07x) | ng (6.84x) |
| VRR_H_F | ng, ng_untiled (7.32x) | ng, ng_untiled (7.07x) | ng (7.94x) | ng_untiled, ng (7.03x) | ng_untiled (7.11x) | ng (8.59x) |
| VRR_I_D | ng, ng_untiled (8.14x) | ng, ng_untiled (8.08x) | ng (8.89x) | ng_untiled, ng (8.33x) | ng_untiled, ng (8.25x) | ng (8.83x) |
| VRR_J_P | ng (7.00x) | ng (6.63x) | ng (5.75x) | ng, ng_untiled (7.23x) | ng, ng_untiled (7.10x) | ng (5.78x) |
| VRR_K_S | ng, ng_untiled (2.60x) | ng, ng_untiled (2.15x) | ng (2.19x) | ng_untiled, ng (2.65x) | ng, ng_untiled (2.27x) | ng (2.19x) |
| VRR_P_J | ng, ng_untiled (3.82x) | ng_untiled, ng (3.47x) | ng (3.22x) | ng_untiled, ng, ng_alg (3.91x) | ng, ng_untiled (3.68x) | ng (3.36x) |
| VRR_S_K | ng_untiled, ng (2.55x) | ng_untiled, ng (2.16x) | ng (2.24x) | ng_untiled, ng (2.65x) | ng_untiled, ng (2.29x) | ng (2.14x) |
| VRR_P_S_SAMECENTER | orig, ng_alg, ng_untiled, ng1, ng (1.00x) | ng_untiled, ng_alg, orig, ng, ng1 (1.00x) | orig, ng (1.00x) | ng (1.05x) | orig, ng_alg, ng_untiled, ng, ng1 (1.00x) | ng (1.07x) |
| VRR_S_P_SAMECENTER | ng1, ng_untiled, orig, ng (1.00x) | ng_untiled, ng1, ng_alg, ng, orig (1.02x) | ng (1.06x) | ng, ng1, ng_untiled (1.04x) | ng1, orig, ng, ng_alg, ng_untiled (1.00x) | ng, ng_untiled (1.16x) |
| VRR_D_S_SAMECENTER | orig, ng_untiled (1.00x) | ng_untiled, ng1, orig, ng_alg (1.02x) | ng_untiled, ng_alg, ng (1.04x) | ng_alg, ng, ng_untiled, ng1, orig (1.01x) | ng, ng_untiled, ng_alg, ng1 (1.05x) | orig, ng, ng1, ng_untiled (1.00x) |
| VRR_P_P_SAMECENTER | ng, ng_alg, ng_untiled (1.03x) | ng, orig, ng_untiled (1.01x) | ng_untiled (1.07x) | ng (1.19x) | ng1, ng (1.08x) | ng (1.05x) |
| VRR_S_D_SAMECENTER | ng1, ng_alg, orig (1.03x) | ng_alg, ng_untiled, ng1, ng, orig (1.02x) | ng_untiled, ng_alg (1.05x) | ng_alg, ng_untiled, ng1 (1.04x) | ng_untiled, ng_alg, ng1, orig, ng (1.01x) | ng, ng_untiled (1.08x) |
| VRR_D_P_SAMECENTER | orig, ng (1.00x) | orig (1.00x) | orig (1.00x) | ng1, ng, orig (1.01x) | orig (1.00x) | orig (1.00x) |
| VRR_F_S_SAMECENTER | ng (1.21x) | ng (1.06x) | orig, ng1, ng (1.00x) | ng, ng1, ng_alg (1.09x) | ng1, ng, ng_alg, ng_untiled (1.05x) | ng_untiled, ng, ng1 (1.04x) |
| VRR_P_D_SAMECENTER | orig, ng, ng1 (1.00x) | ng1, orig (1.00x) | ng (1.04x) | orig, ng, ng_alg (1.00x) | orig, ng_alg (1.00x) | orig (1.00x) |
| VRR_S_F_SAMECENTER | ng_untiled (1.32x) | ng, ng_untiled (1.11x) | ng1 (1.06x) | ng1, ng, ng_alg, ng_untiled (1.20x) | ng, ng1, ng_untiled, orig, ng_alg (1.01x) | ng_untiled, orig (1.03x) |
| VRR_D_D_SAMECENTER | ng, ng_alg, ng_untiled, ng1 (1.09x) | ng_untiled, ng1, ng_alg (1.06x) | ng (1.49x) | ng_alg, ng_untiled, ng1 (1.16x) | ng, ng1, ng_untiled (1.04x) | orig (1.00x) |
| VRR_F_P_SAMECENTER | ng (1.13x) | ng_untiled, ng (1.06x) | ng (1.30x) | ng_untiled, ng1 (1.14x) | ng_untiled, ng_alg, orig, ng (1.01x) | orig (1.00x) |
| VRR_G_S_SAMECENTER | ng_untiled, ng, ng1 (1.08x) | ng (1.09x) | ng1, orig, ng_untiled, ng, ng_alg (1.01x) | ng, ng_untiled (1.05x) | ng (1.08x) | ng, ng1 (1.05x) |
| VRR_P_F_SAMECENTER | ng_untiled, ng_alg (1.06x) | ng, ng_untiled, ng_alg (1.05x) | ng (1.30x) | ng_untiled, ng_alg (1.12x) | ng, ng_untiled, ng_alg (1.06x) | ng_untiled, ng_alg, ng1 (1.04x) |
| VRR_S_G_SAMECENTER | ng_untiled, ng, ng_alg (1.29x) | ng (1.13x) | ng, orig, ng1, ng_untiled, ng_alg (1.00x) | ng, orig (1.02x) | ng (1.09x) | ng1, orig (1.02x) |
| VRR_D_F_SAMECENTER | ng_alg, ng, ng_untiled, ng1, orig (1.02x) | orig, ng, ng_alg, ng_untiled, ng1 (1.00x) | ng (2.55x) | ng1, ng_untiled, ng, ng_alg (1.05x) | ng, ng_alg, orig, ng1, ng_untiled (1.01x) | ng (1.42x) |
| VRR_F_D_SAMECENTER | ng_untiled, ng_alg, ng, ng1, orig (1.03x) | orig, ng, ng_untiled, ng_alg, ng1 (1.00x) | ng (2.31x) | ng1, ng, ng_alg, ng_untiled (1.05x) | ng, ng_untiled, ng1, orig, ng_alg (1.01x) | ng (1.18x) |
| VRR_G_P_SAMECENTER | orig, ng_untiled, ng (1.00x) | ng, ng_untiled (1.04x) | ng (1.76x) | ng_alg, ng, ng_untiled, ng1 (1.08x) | ng, ng1, ng_untiled, ng_alg (1.03x) | orig, ng_untiled (1.00x) |
| VRR_H_S_SAMECENTER | ng, ng_untiled, ng_alg (1.21x) | ng, ng_untiled, ng1, ng_alg (1.08x) | ng (1.05x) | ng1, ng_alg, ng_untiled (1.15x) | ng1, ng, orig, ng_alg, ng_untiled (1.02x) | ng (1.04x) |
| VRR_P_G_SAMECENTER | ng, ng_alg, ng_untiled (1.05x) | ng, ng_untiled, orig, ng_alg (1.02x) | ng (1.62x) | ng, ng1, ng_untiled (1.09x) | ng, ng_untiled, ng_alg, ng1 (1.05x) | ng_untiled, ng_alg (1.10x) |
| VRR_S_H_SAMECENTER | ng, ng_untiled, ng_alg, ng1 (1.19x) | ng, ng_untiled, ng_alg, ng1 (1.04x) | ng (1.05x) | ng1 (1.15x) | ng1, ng, ng_alg, ng_untiled (1.03x) | orig, ng (1.00x) |
| VRR_D_G_SAMECENTER | ng_untiled, ng_alg, orig, ng1 (1.02x) | ng1, orig, ng_untiled, ng_alg (1.01x) | ng (2.53x) | ng1 (1.11x) | orig, ng1, ng, ng_alg (1.00x) | ng (1.32x) |
| VRR_F_F_SAMECENTER | ng_untiled, orig, ng_alg, ng1 (1.00x) | orig, ng_untiled, ng_alg, ng1 (1.00x) | ng (2.66x) | ng, ng_untiled, ng_alg (1.09x) | ng_alg, ng, orig, ng_untiled, ng1 (1.01x) | ng (1.44x) |
| VRR_G_D_SAMECENTER | ng1, ng_untiled, orig, ng_alg (1.02x) | ng1, orig, ng_alg, ng_untiled (1.01x) | ng (2.53x) | ng_untiled, ng_alg, ng1, ng (1.08x) | orig, ng, ng1, ng_alg, ng_untiled (1.00x) | ng (1.26x) |
| VRR_H_P_SAMECENTER | ng_untiled, ng_alg, ng1, ng, orig (1.03x) | orig, ng_untiled, ng_alg, ng, ng1 (1.00x) | ng (2.35x) | ng, ng1, ng_untiled, ng_alg (1.06x) | orig (1.00x) | ng (1.37x) |
| VRR_I_S_SAMECENTER | ng_untiled, ng1, ng_alg, ng (1.05x) | ng, ng_untiled, ng_alg, orig (1.01x) | ng (1.18x) | ng1, ng_untiled, ng_alg, ng (1.04x) | orig, ng_alg, ng, ng_untiled, ng1 (1.00x) | orig (1.00x) |
| VRR_P_H_SAMECENTER | ng_alg, ng_untiled, orig (1.02x) | orig, ng_untiled, ng_alg, ng (1.00x) | ng (2.08x) | ng1 (1.09x) | orig, ng1, ng (1.00x) | ng (1.47x) |
| VRR_S_I_SAMECENTER | ng_untiled, ng1, ng_alg, ng, orig (1.03x) | ng_untiled, ng_alg, ng, ng1, orig (1.03x) | ng (1.22x) | ng1, ng, ng_alg, ng_untiled (1.05x) | ng, ng_untiled, ng_alg, orig, ng1 (1.01x) | orig (1.00x) |
| VRR_D_H_SAMECENTER | ng_untiled, ng_alg, ng1, ng (1.07x) | orig, ng1 (1.00x) | ng (2.82x) | ng_alg, ng_untiled, ng (1.05x) | orig, ng, ng_untiled, ng1, ng_alg (1.00x) | ng (1.62x) |
| VRR_F_G_SAMECENTER | ng1, ng_untiled, ng, ng_alg (1.04x) | orig, ng1, ng, ng_untiled (1.00x) | ng (3.21x) | ng_untiled, ng, ng_alg, ng1 (1.04x) | ng1, orig, ng_untiled, ng, ng_alg (1.00x) | ng (2.06x) |
| VRR_G_F_SAMECENTER | ng_untiled, ng_alg, orig, ng, ng1 (1.01x) | orig, ng, ng_untiled, ng1 (1.00x) | ng (3.27x) | ng, ng_untiled, ng_alg, ng1 (1.05x) | ng1, orig, ng, ng_untiled, ng_alg (1.02x) | ng (2.07x) |
| VRR_H_D_SAMECENTER | ng_alg, ng_untiled, ng1, ng (1.03x) | orig, ng1 (1.00x) | ng (2.55x) | ng_untiled, ng_alg, ng, ng1 (1.05x) | ng, ng_untiled, ng_alg, orig, ng1 (1.01x) | ng (1.62x) |
| VRR_I_P_SAMECENTER | orig, ng_untiled, ng1, ng (1.00x) | orig, ng_untiled, ng (1.00x) | ng (2.04x) | ng_untiled, ng, ng1, ng_alg (1.06x) | ng_untiled, ng, ng_alg, ng1, orig (1.01x) | ng (1.28x) |
| VRR_J_S_SAMECENTER | ng (1.03x) | ng, orig (1.01x) | ng (1.43x) | ng, ng_alg (1.03x) | ng, orig, ng_untiled (1.02x) | ng (1.27x) |
| VRR_P_I_SAMECENTER | ng_alg, ng_untiled, ng (1.06x) | ng1, orig, ng, ng_untiled (1.01x) | ng (1.81x) | ng1, ng_untiled, ng, ng_alg (1.04x) | ng, orig, ng_alg, ng_untiled, ng1 (1.00x) | ng (1.32x) |
| VRR_S_J_SAMECENTER | ng (1.07x) | ng, orig (1.01x) | ng (1.39x) | ng (1.08x) | ng (1.06x) | ng (1.29x) |
| VRR_D_I_SAMECENTER | ng_alg, ng_untiled, ng1, ng (1.04x) | ng1, ng, orig, ng_untiled (1.01x) | ng (2.71x) | ng_untiled, ng, ng1, ng_alg (1.03x) | ng1, orig, ng_alg, ng_untiled (1.00x) | ng (1.85x) |
| VRR_F_H_SAMECENTER | ng_untiled, ng, orig, ng1 (1.02x) | ng_untiled, ng_alg, orig, ng1, ng (1.01x) | ng (2.50x) | ng1 (1.07x) | ng1, orig, ng_alg, ng_untiled, ng (1.01x) | ng (1.79x) |
| VRR_G_G_SAMECENTER | ng, ng_untiled, ng_alg, orig (1.02x) | orig, ng, ng_alg, ng_untiled, ng1 (1.00x) | ng (2.86x) | ng1 (1.07x) | ng1, orig, ng_untiled, ng, ng_alg (1.00x) | ng (1.80x) |
| VRR_H_F_SAMECENTER | ng, ng_untiled, orig, ng1, ng_alg (1.01x) | orig, ng_alg, ng_untiled, ng1, ng (1.00x) | ng (2.86x) | ng1, ng_untiled, ng, ng_alg (1.07x) | ng_alg, ng_untiled, orig (1.01x) | ng (1.78x) |
| VRR_I_D_SAMECENTER | ng_untiled, ng, orig, ng1, ng_alg (1.01x) | orig, ng1, ng, ng_untiled (1.00x) | ng (2.73x) | ng, ng_untiled, ng1, ng_alg (1.27x) | ng1, ng, ng_untiled (1.13x) | ng (1.81x) |
| VRR_J_P_SAMECENTER | orig, ng, ng_untiled (1.00x) | ng_untiled, ng1, orig, ng, ng_alg (1.00x) | ng (1.83x) | ng_alg, ng1, ng_untiled, ng (1.04x) | orig, ng1, ng_alg, ng, ng_untiled (1.00x) | ng (1.43x) |
| VRR_K_S_SAMECENTER | ng, ng_untiled (1.53x) | ng_untiled, ng (1.43x) | ng (1.69x) | ng, ng_untiled (1.55x) | ng, ng_untiled (1.45x) | ng (1.30x) |
| VRR_P_J_SAMECENTER | ng, ng_untiled (1.11x) | orig, ng_untiled, ng, ng_alg (1.00x) | ng (1.93x) | ng1 (1.04x) | orig, ng1, ng_untiled (1.00x) | ng (1.46x) |
| VRR_S_K_SAMECENTER | ng_untiled, ng (1.49x) | ng_untiled, ng (1.40x) | ng (1.59x) | ng_untiled, ng (1.55x) | ng, ng_untiled (1.42x) | ng, ng_untiled (1.34x) |

### Per kernel: double, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 128.0 ± 6.5 | 117.6 ± 1.9 | 116.6 ± 4.4 | 140.2 ± 3.8 | 123.5 ± 2.4 | 1.09 ± 0.06 | 1.10 ± 0.07 | 0.91 ± 0.05 | 1.04 ± 0.06 |
| HRR_D_P | 275.1 ± 6.4 | 295.3 ± 3.3 | 279.0 ± 6.5 | 311.9 ± 12.6 | 254.3 ± 8.7 | 0.93 ± 0.02 | 0.99 ± 0.03 | 0.88 ± 0.04 | 1.08 ± 0.04 |
| HRR_P_D | 282.0 ± 5.5 | 294.4 ± 32.7 | 271.2 ± 8.4 | 331.3 ± 24.9 | 268.2 ± 38.9 | 0.96 ± 0.11 | 1.04 ± 0.04 | 0.85 ± 0.07 | 1.05 ± 0.15 |
| HRR_D_D | 1199.1 ± 26.1 | 899.2 ± 22.6 | 824.7 ± 48.6 | 874.1 ± 113.2 | 669.8 ± 65.6 | 1.33 ± 0.04 | 1.45 ± 0.09 | 1.37 ± 0.18 | 1.79 ± 0.18 |
| HRR_F_P | 703.9 ± 22.3 | 683.1 ± 2.0 | 608.0 ± 12.2 | 619.9 ± 7.2 | 497.9 ± 20.9 | 1.03 ± 0.03 | 1.16 ± 0.04 | 1.14 ± 0.04 | 1.41 ± 0.07 |
| HRR_P_F | 721.9 ± 20.0 | 703.6 ± 15.4 | 605.3 ± 7.9 | 604.8 ± 5.0 | 492.9 ± 5.9 | 1.03 ± 0.04 | 1.19 ± 0.04 | 1.19 ± 0.03 | 1.46 ± 0.04 |
| HRR_D_F | 2295.3 ± 52.7 | 2475.9 ± 240.9 | 2115.5 ± 91.4 | 2116.5 ± 32.9 | 1639.7 ± 57.7 | 0.93 ± 0.09 | 1.08 ± 0.05 | 1.08 ± 0.03 | 1.40 ± 0.06 |
| HRR_F_D | 2275.7 ± 45.5 | 2269.5 ± 24.8 | 2011.5 ± 16.8 | 2070.7 ± 80.9 | 1587.7 ± 5.8 | 1.00 ± 0.02 | 1.13 ± 0.02 | 1.10 ± 0.05 | 1.43 ± 0.03 |
| HRR_G_P | 1606.4 ± 27.7 | 1588.7 ± 89.8 | 1235.4 ± 15.4 | 1231.8 ± 24.1 | 983.7 ± 11.0 | 1.01 ± 0.06 | 1.30 ± 0.03 | 1.30 ± 0.03 | 1.63 ± 0.03 |
| HRR_P_G | 1590.4 ± 63.0 | 1581.8 ± 16.3 | 1272.6 ± 22.6 | 1268.8 ± 28.7 | 1056.5 ± 73.4 | 1.01 ± 0.04 | 1.25 ± 0.05 | 1.25 ± 0.06 | 1.51 ± 0.12 |
| HRR_D_G | 4612.0 ± 2.6 | 4885.5 ± 85.7 | 4475.1 ± 61.1 | 3750.6 ± 47.3 | 3482.1 ± 11.4 | 0.94 ± 0.02 | 1.03 ± 0.01 | 1.23 ± 0.02 | 1.32 ± 0.00 |
| HRR_F_F | 5695.4 ± 153.5 | 6036.8 ± 29.0 | 5868.1 ± 11.2 | 4846.6 ± 116.1 | 4735.2 ± 1106.9 | 0.94 ± 0.03 | 0.97 ± 0.03 | 1.18 ± 0.04 | 1.20 ± 0.28 |
| HRR_G_D | 4520.8 ± 36.3 | 4679.8 ± 17.1 | 4099.1 ± 59.5 | 3552.1 ± 87.0 | 3352.5 ± 9.8 | 0.97 ± 0.01 | 1.10 ± 0.02 | 1.27 ± 0.03 | 1.35 ± 0.01 |
| HRR_H_P | 2929.5 ± 68.6 | 2947.2 ± 18.5 | 2334.0 ± 3.9 | 2285.8 ± 69.3 | 1902.7 ± 18.6 | 0.99 ± 0.02 | 1.26 ± 0.03 | 1.28 ± 0.05 | 1.54 ± 0.04 |
| HRR_P_H | 3159.1 ± 78.4 | 3146.8 ± 40.7 | 2480.8 ± 3.7 | 2404.5 ± 97.6 | 2031.0 ± 63.1 | 1.00 ± 0.03 | 1.27 ± 0.03 | 1.31 ± 0.06 | 1.56 ± 0.06 |
| HRR_D_H | 8208.5 ± 28.9 | 8555.2 ± 197.8 | 7543.4 ± 41.4 | 6612.4 ± 31.9 | 5145.1 ± 90.5 | 0.96 ± 0.02 | 1.09 ± 0.01 | 1.24 ± 0.01 | 1.60 ± 0.03 |
| HRR_F_G | 14411.7 ± 147.9 | 11868.4 ± 255.6 | 11066.3 ± 130.8 | 9284.7 ± 95.0 | 7117.8 ± 133.8 | 1.21 ± 0.03 | 1.30 ± 0.02 | 1.55 ± 0.02 | 2.02 ± 0.04 |
| HRR_G_F | 14888.2 ± 150.0 | 11312.7 ± 294.6 | 10789.6 ± 263.5 | 8966.8 ± 255.5 | 6902.1 ± 216.3 | 1.32 ± 0.04 | 1.38 ± 0.04 | 1.66 ± 0.05 | 2.16 ± 0.07 |
| HRR_H_D | 8124.7 ± 151.7 | 8457.2 ± 89.7 | 7772.0 ± 23.8 | 6610.0 ± 45.4 | 5442.7 ± 145.6 | 0.96 ± 0.02 | 1.05 ± 0.02 | 1.23 ± 0.02 | 1.49 ± 0.05 |
| HRR_I_P | 4954.3 ± 53.1 | 5270.0 ± 134.2 | 4036.6 ± 29.6 | 3277.8 ± 22.1 | 3256.0 ± 164.4 | 0.94 ± 0.03 | 1.23 ± 0.02 | 1.51 ± 0.02 | 1.52 ± 0.08 |
| HRR_P_I | 5404.9 ± 50.5 | 5697.2 ± 356.7 | 4506.4 ± 100.0 | 3745.9 ± 52.8 | 2939.8 ± 122.5 | 0.95 ± 0.06 | 1.20 ± 0.03 | 1.44 ± 0.02 | 1.84 ± 0.08 |
| HRR_D_I | 17900.0 ± 170.7 | 14894.9 ± 222.1 | 12775.8 ± 200.4 | 10975.5 ± 104.1 | 8173.7 ± 124.0 | 1.20 ± 0.02 | 1.40 ± 0.03 | 1.63 ± 0.02 | 2.19 ± 0.04 |
| HRR_F_H | 23302.6 ± 1967.2 | 18112.2 ± 315.5 | 16058.5 ± 187.7 | 13792.0 ± 174.0 | 11594.3 ± 146.0 | 1.29 ± 0.11 | 1.45 ± 0.12 | 1.69 ± 0.14 | 2.01 ± 0.17 |
| HRR_G_G | 24558.3 ± 135.1 | 21414.5 ± 93.9 | 18321.5 ± 330.9 | 15316.5 ± 268.8 | 14133.6 ± 55.6 | 1.15 ± 0.01 | 1.34 ± 0.03 | 1.60 ± 0.03 | 1.74 ± 0.01 |
| HRR_H_F | 23173.5 ± 434.6 | 18998.3 ± 276.6 | 16247.6 ± 263.6 | 13813.5 ± 178.1 | 12838.9 ± 774.2 | 1.22 ± 0.03 | 1.43 ± 0.04 | 1.68 ± 0.04 | 1.80 ± 0.11 |
| HRR_I_D | 18184.6 ± 342.1 | 14026.7 ± 211.9 | 12405.4 ± 77.3 | 10882.6 ± 188.9 | 8221.3 ± 520.1 | 1.30 ± 0.03 | 1.47 ± 0.03 | 1.67 ± 0.04 | 2.21 ± 0.15 |
| HRR_J_P | 7839.8 ± 28.9 | 8034.9 ± 450.5 | 6821.1 ± 228.8 | 5635.0 ± 55.5 | 4749.9 ± 252.7 | 0.98 ± 0.05 | 1.15 ± 0.04 | 1.39 ± 0.01 | 1.65 ± 0.09 |
| HRR_P_J | 8334.9 ± 58.1 | 8891.2 ± 76.1 | 6997.2 ± 79.9 | 5832.1 ± 24.6 | 4505.6 ± 51.4 | 0.94 ± 0.01 | 1.19 ± 0.02 | 1.43 ± 0.01 | 1.85 ± 0.02 |
| HRR_P_P_SAMECENTER | 97.0 ± 1.7 | 100.4 ± 6.5 | 103.0 ± 5.8 | 101.3 ± 5.0 | 107.7 ± 2.5 | 0.97 ± 0.06 | 0.94 ± 0.06 | 0.96 ± 0.05 | 0.90 ± 0.03 |
| HRR_D_P_SAMECENTER | 195.4 ± 9.3 | 170.2 ± 9.8 | 170.9 ± 10.4 | 173.8 ± 7.7 | 164.8 ± 7.0 | 1.15 ± 0.09 | 1.14 ± 0.09 | 1.12 ± 0.07 | 1.19 ± 0.08 |
| HRR_P_D_SAMECENTER | 188.5 ± 10.2 | 165.8 ± 6.0 | 170.1 ± 7.9 | 169.7 ± 6.0 | 157.6 ± 10.4 | 1.14 ± 0.07 | 1.11 ± 0.08 | 1.11 ± 0.07 | 1.20 ± 0.10 |
| HRR_D_D_SAMECENTER | 381.0 ± 4.1 | 383.7 ± 5.4 | 394.6 ± 22.7 | 383.4 ± 8.5 | 338.1 ± 4.1 | 0.99 ± 0.02 | 0.97 ± 0.06 | 0.99 ± 0.02 | 1.13 ± 0.02 |
| HRR_F_P_SAMECENTER | 304.8 ± 19.2 | 337.9 ± 56.0 | 313.9 ± 27.4 | 303.9 ± 9.6 | 268.4 ± 1.3 | 0.90 ± 0.16 | 0.97 ± 0.10 | 1.00 ± 0.07 | 1.14 ± 0.07 |
| HRR_P_F_SAMECENTER | 297.6 ± 7.2 | 292.5 ± 3.0 | 294.4 ± 5.1 | 311.0 ± 18.1 | 274.1 ± 0.7 | 1.02 ± 0.03 | 1.01 ± 0.03 | 0.96 ± 0.06 | 1.09 ± 0.03 |
| HRR_D_F_SAMECENTER | 1183.1 ± 62.5 | 1138.4 ± 24.3 | 1163.0 ± 29.7 | 1154.8 ± 18.4 | 1136.3 ± 0.3 | 1.04 ± 0.06 | 1.02 ± 0.06 | 1.02 ± 0.06 | 1.04 ± 0.05 |
| HRR_F_D_SAMECENTER | 1201.3 ± 73.6 | 1160.1 ± 32.0 | 1175.9 ± 50.1 | 1145.2 ± 35.4 | 1153.9 ± 56.7 | 1.04 ± 0.07 | 1.02 ± 0.08 | 1.05 ± 0.07 | 1.04 ± 0.08 |
| HRR_G_P_SAMECENTER | 717.7 ± 40.4 | 708.1 ± 17.4 | 712.6 ± 12.4 | 699.7 ± 20.6 | 638.3 ± 51.9 | 1.01 ± 0.06 | 1.01 ± 0.06 | 1.03 ± 0.07 | 1.12 ± 0.11 |
| HRR_P_G_SAMECENTER | 689.6 ± 30.9 | 719.9 ± 47.4 | 684.9 ± 1.4 | 675.8 ± 7.6 | 678.4 ± 102.1 | 0.96 ± 0.08 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.02 ± 0.16 |
| HRR_D_G_SAMECENTER | 2433.1 ± 73.1 | 2499.8 ± 234.7 | 2353.2 ± 75.3 | 2293.3 ± 32.4 | 2439.4 ± 80.5 | 0.97 ± 0.10 | 1.03 ± 0.05 | 1.06 ± 0.04 | 1.00 ± 0.04 |
| HRR_F_F_SAMECENTER | 2871.6 ± 93.3 | 2775.8 ± 45.1 | 2641.5 ± 25.0 | 2672.0 ± 40.4 | 2836.3 ± 57.4 | 1.03 ± 0.04 | 1.09 ± 0.04 | 1.07 ± 0.04 | 1.01 ± 0.04 |
| HRR_G_D_SAMECENTER | 2361.9 ± 16.6 | 2308.1 ± 14.9 | 2323.1 ± 18.0 | 2331.8 ± 6.1 | 2444.3 ± 103.3 | 1.02 ± 0.01 | 1.02 ± 0.01 | 1.01 ± 0.01 | 0.97 ± 0.04 |
| HRR_H_P_SAMECENTER | 1465.3 ± 30.0 | 1418.9 ± 20.5 | 1427.1 ± 25.4 | 1417.4 ± 12.5 | 1454.1 ± 64.9 | 1.03 ± 0.03 | 1.03 ± 0.03 | 1.03 ± 0.02 | 1.01 ± 0.05 |
| HRR_P_H_SAMECENTER | 1469.1 ± 16.1 | 1431.4 ± 16.4 | 1384.5 ± 26.8 | 1374.2 ± 5.9 | 1470.5 ± 73.4 | 1.03 ± 0.02 | 1.06 ± 0.02 | 1.07 ± 0.01 | 1.00 ± 0.05 |
| HRR_D_H_SAMECENTER | 4444.4 ± 116.7 | 4377.4 ± 79.7 | 4338.1 ± 142.4 | 4356.6 ± 106.2 | 4033.8 ± 45.9 | 1.02 ± 0.03 | 1.02 ± 0.04 | 1.02 ± 0.04 | 1.10 ± 0.03 |
| HRR_F_G_SAMECENTER | 5482.0 ± 240.8 | 5370.0 ± 190.9 | 5264.4 ± 4.6 | 5237.2 ± 58.2 | 4963.9 ± 97.8 | 1.02 ± 0.06 | 1.04 ± 0.05 | 1.05 ± 0.05 | 1.10 ± 0.05 |
| HRR_G_F_SAMECENTER | 5341.0 ± 31.8 | 5251.8 ± 108.5 | 5231.2 ± 59.0 | 5266.7 ± 70.1 | 4975.5 ± 33.7 | 1.02 ± 0.02 | 1.02 ± 0.01 | 1.01 ± 0.01 | 1.07 ± 0.01 |
| HRR_H_D_SAMECENTER | 4472.9 ± 81.0 | 4359.3 ± 70.8 | 4314.3 ± 101.5 | 4297.2 ± 83.3 | 4043.6 ± 129.8 | 1.03 ± 0.02 | 1.04 ± 0.03 | 1.04 ± 0.03 | 1.11 ± 0.04 |
| HRR_I_P_SAMECENTER | 2825.8 ± 175.4 | 2730.4 ± 69.9 | 2698.3 ± 100.3 | 2649.5 ± 105.6 | 2350.1 ± 128.1 | 1.03 ± 0.07 | 1.05 ± 0.08 | 1.07 ± 0.08 | 1.20 ± 0.10 |
| HRR_P_I_SAMECENTER | 2840.2 ± 169.7 | 2861.8 ± 39.4 | 2721.1 ± 111.4 | 2734.1 ± 64.8 | 2365.1 ± 87.9 | 0.99 ± 0.06 | 1.04 ± 0.08 | 1.04 ± 0.07 | 1.20 ± 0.08 |
| HRR_D_I_SAMECENTER | 6749.7 ± 26.5 | 6697.2 ± 183.2 | 6571.6 ± 129.9 | 6297.3 ± 121.0 | 6239.8 ± 157.2 | 1.01 ± 0.03 | 1.03 ± 0.02 | 1.07 ± 0.02 | 1.08 ± 0.03 |
| HRR_F_H_SAMECENTER | 7376.4 ± 326.6 | 9360.8 ± 345.8 | 8140.6 ± 44.0 | 7826.7 ± 82.9 | 7832.7 ± 75.1 | 0.79 ± 0.05 | 0.91 ± 0.04 | 0.94 ± 0.04 | 0.94 ± 0.04 |
| HRR_G_G_SAMECENTER | 8104.2 ± 302.7 | 9471.2 ± 168.0 | 8400.2 ± 74.6 | 8291.9 ± 159.7 | 9190.3 ± 718.2 | 0.86 ± 0.04 | 0.96 ± 0.04 | 0.98 ± 0.04 | 0.88 ± 0.08 |
| HRR_H_F_SAMECENTER | 7571.3 ± 113.4 | 8295.0 ± 230.2 | 7943.9 ± 86.7 | 7671.2 ± 31.0 | 8438.3 ± 596.9 | 0.91 ± 0.03 | 0.95 ± 0.02 | 0.99 ± 0.02 | 0.90 ± 0.06 |
| HRR_I_D_SAMECENTER | 6717.1 ± 48.6 | 6619.1 ± 166.7 | 6468.3 ± 106.5 | 6141.0 ± 58.5 | 6039.5 ± 25.0 | 1.01 ± 0.03 | 1.04 ± 0.02 | 1.09 ± 0.01 | 1.11 ± 0.01 |
| HRR_J_P_SAMECENTER | 4236.6 ± 36.0 | 4212.1 ± 153.4 | 3923.0 ± 46.0 | 3650.8 ± 36.4 | 3708.9 ± 218.7 | 1.01 ± 0.04 | 1.08 ± 0.02 | 1.16 ± 0.02 | 1.14 ± 0.07 |
| HRR_P_J_SAMECENTER | 4390.2 ± 137.7 | 4243.3 ± 188.9 | 3990.4 ± 96.4 | 3648.8 ± 61.0 | 3743.3 ± 106.7 | 1.03 ± 0.06 | 1.10 ± 0.04 | 1.20 ± 0.04 | 1.17 ± 0.05 |
| VRR_P_S | 51.8 ± 3.2 | 49.0 ± 3.3 | 48.5 ± 3.5 | 50.6 ± 4.5 | 51.0 ± 5.1 | 1.06 ± 0.10 | 1.07 ± 0.10 | 1.02 ± 0.11 | 1.02 ± 0.12 |
| VRR_S_P | 51.3 ± 5.2 | 48.9 ± 4.2 | 49.1 ± 3.9 | 51.1 ± 5.6 | 51.9 ± 5.3 | 1.05 ± 0.14 | 1.05 ± 0.13 | 1.00 ± 0.15 | 0.99 ± 0.14 |
| VRR_D_S | 59.9 ± 0.9 | 57.8 ± 2.6 | 57.3 ± 3.9 | 61.5 ± 0.6 | 62.4 ± 0.3 | 1.04 ± 0.05 | 1.04 ± 0.07 | 0.97 ± 0.02 | 0.96 ± 0.02 |
| VRR_P_P | 96.8 ± 6.3 | 73.1 ± 5.7 | 75.2 ± 6.1 | 77.5 ± 6.8 | 76.6 ± 7.9 | 1.32 ± 0.13 | 1.29 ± 0.13 | 1.25 ± 0.14 | 1.26 ± 0.15 |
| VRR_S_D | 68.6 ± 9.2 | 65.9 ± 7.6 | 64.1 ± 8.8 | 69.2 ± 9.5 | 69.9 ± 8.7 | 1.04 ± 0.18 | 1.07 ± 0.21 | 0.99 ± 0.19 | 0.98 ± 0.18 |
| VRR_D_P | 292.9 ± 0.5 | 204.9 ± 7.6 | 194.8 ± 7.1 | 192.1 ± 6.2 | 186.8 ± 9.5 | 1.43 ± 0.05 | 1.50 ± 0.05 | 1.52 ± 0.05 | 1.57 ± 0.08 |
| VRR_F_S | 150.7 ± 1.6 | 153.5 ± 0.7 | 142.4 ± 16.3 | 133.9 ± 3.3 | 134.3 ± 3.5 | 0.98 ± 0.01 | 1.06 ± 0.12 | 1.13 ± 0.03 | 1.12 ± 0.03 |
| VRR_P_D | 283.4 ± 25.7 | 195.9 ± 0.5 | 195.8 ± 1.4 | 198.6 ± 0.2 | 198.7 ± 1.9 | 1.45 ± 0.13 | 1.45 ± 0.13 | 1.43 ± 0.13 | 1.43 ± 0.13 |
| VRR_S_F | 151.7 ± 0.7 | 156.4 ± 0.4 | 133.4 ± 0.8 | 132.2 ± 2.0 | 133.1 ± 0.5 | 0.97 ± 0.01 | 1.14 ± 0.01 | 1.15 ± 0.02 | 1.14 ± 0.01 |
| VRR_D_D | 1238.5 ± 64.0 | 825.3 ± 6.4 | 564.4 ± 11.0 | 493.3 ± 4.4 | 492.0 ± 7.1 | 1.50 ± 0.08 | 2.19 ± 0.12 | 2.51 ± 0.13 | 2.52 ± 0.14 |
| VRR_F_P | 1003.2 ± 93.1 | 470.6 ± 5.0 | 386.3 ± 2.3 | 367.0 ± 4.4 | 370.9 ± 5.3 | 2.13 ± 0.20 | 2.60 ± 0.24 | 2.73 ± 0.26 | 2.70 ± 0.25 |
| VRR_G_S | 343.6 ± 1.2 | 361.8 ± 1.2 | 274.8 ± 1.9 | 279.5 ± 5.7 | 279.1 ± 0.9 | 0.95 ± 0.00 | 1.25 ± 0.01 | 1.23 ± 0.03 | 1.23 ± 0.01 |
| VRR_P_F | 880.0 ± 60.2 | 477.1 ± 11.3 | 445.6 ± 5.2 | 411.9 ± 13.3 | 415.3 ± 11.4 | 1.84 ± 0.13 | 1.97 ± 0.14 | 2.14 ± 0.16 | 2.12 ± 0.16 |
| VRR_S_G | 348.6 ± 4.6 | 369.1 ± 9.3 | 285.5 ± 18.9 | 288.5 ± 16.7 | 287.9 ± 15.1 | 0.94 ± 0.03 | 1.22 ± 0.08 | 1.21 ± 0.07 | 1.21 ± 0.07 |
| VRR_D_F | 3056.8 ± 114.2 | 2040.2 ± 19.7 | 1720.9 ± 12.5 | 1425.3 ± 13.3 | 1370.6 ± 23.5 | 1.50 ± 0.06 | 1.78 ± 0.07 | 2.14 ± 0.08 | 2.23 ± 0.09 |
| VRR_F_D | 3249.5 ± 140.2 | 2020.1 ± 12.7 | 1562.2 ± 6.5 | 1109.2 ± 28.0 | 1064.9 ± 0.4 | 1.61 ± 0.07 | 2.08 ± 0.09 | 2.93 ± 0.15 | 3.05 ± 0.13 |
| VRR_G_P | 2414.9 ± 81.6 | 1130.2 ± 2.6 | 827.6 ± 12.9 | 690.5 ± 21.8 | 693.3 ± 18.6 | 2.14 ± 0.07 | 2.92 ± 0.11 | 3.50 ± 0.16 | 3.48 ± 0.15 |
| VRR_H_S | 743.0 ± 9.5 | 750.9 ± 8.6 | 516.4 ± 2.4 | 512.3 ± 2.3 | 517.6 ± 2.7 | 0.99 ± 0.02 | 1.44 ± 0.02 | 1.45 ± 0.02 | 1.44 ± 0.02 |
| VRR_P_G | 2052.6 ± 90.6 | 1192.9 ± 18.9 | 1050.9 ± 24.6 | 1027.7 ± 18.0 | 1035.2 ± 21.5 | 1.72 ± 0.08 | 1.95 ± 0.10 | 2.00 ± 0.09 | 1.98 ± 0.10 |
| VRR_S_H | 785.2 ± 31.4 | 747.8 ± 11.9 | 518.6 ± 5.2 | 515.1 ± 2.4 | 513.5 ± 2.5 | 1.05 ± 0.05 | 1.51 ± 0.06 | 1.52 ± 0.06 | 1.53 ± 0.06 |
| VRR_D_G | 6278.9 ± 204.2 | 4119.4 ± 41.4 | 3557.3 ± 27.8 | 2986.4 ± 43.5 | 3020.8 ± 57.4 | 1.52 ± 0.05 | 1.77 ± 0.06 | 2.10 ± 0.07 | 2.08 ± 0.08 |
| VRR_F_F | 9024.1 ± 1237.6 | 5758.6 ± 28.4 | 3844.2 ± 24.8 | 2891.7 ± 34.1 | 2889.0 ± 33.3 | 1.57 ± 0.22 | 2.35 ± 0.32 | 3.12 ± 0.43 | 3.12 ± 0.43 |
| VRR_G_D | 7265.8 ± 95.0 | 4076.8 ± 74.4 | 3159.3 ± 63.7 | 2139.0 ± 64.0 | 2122.4 ± 55.3 | 1.78 ± 0.04 | 2.30 ± 0.06 | 3.40 ± 0.11 | 3.42 ± 0.10 |
| VRR_H_P | 5456.6 ± 199.6 | 2395.5 ± 10.6 | 1926.1 ± 21.6 | 1239.9 ± 26.5 | 1189.8 ± 38.9 | 2.28 ± 0.08 | 2.83 ± 0.11 | 4.40 ± 0.19 | 4.59 ± 0.22 |
| VRR_I_S | 1495.7 ± 48.8 | 1399.6 ± 15.6 | 892.8 ± 0.9 | 812.8 ± 6.0 | 827.0 ± 2.2 | 1.07 ± 0.04 | 1.68 ± 0.05 | 1.84 ± 0.06 | 1.81 ± 0.06 |
| VRR_P_H | 4008.5 ± 117.4 | 2565.6 ± 156.5 | 2271.6 ± 107.0 | 1738.4 ± 123.8 | 1722.7 ± 68.7 | 1.56 ± 0.11 | 1.76 ± 0.10 | 2.31 ± 0.18 | 2.33 ± 0.12 |
| VRR_S_I | 1483.2 ± 4.1 | 1388.1 ± 8.8 | 888.6 ± 4.9 | 816.6 ± 4.6 | 816.9 ± 9.8 | 1.07 ± 0.01 | 1.67 ± 0.01 | 1.82 ± 0.01 | 1.82 ± 0.02 |
| VRR_D_H | 13328.2 ± 148.7 | 6858.7 ± 297.5 | 6664.1 ± 335.0 | 5353.3 ± 178.4 | 5261.8 ± 80.8 | 1.94 ± 0.09 | 2.00 ± 0.10 | 2.49 ± 0.09 | 2.53 ± 0.05 |
| VRR_F_G | 20392.9 ± 161.1 | 11927.9 ± 340.8 | 7223.1 ± 227.8 | 5393.6 ± 82.4 | 5348.8 ± 29.8 | 1.71 ± 0.05 | 2.82 ± 0.09 | 3.78 ± 0.07 | 3.81 ± 0.04 |
| VRR_G_F | 23540.0 ± 62.2 | 14424.3 ± 5267.9 | 6672.8 ± 214.6 | 4421.2 ± 23.2 | 4416.8 ± 35.4 | 1.63 ± 0.60 | 3.53 ± 0.11 | 5.32 ± 0.03 | 5.33 ± 0.04 |
| VRR_H_D | 19377.1 ± 450.9 | 6762.5 ± 226.3 | 5224.4 ± 188.0 | 3245.7 ± 48.8 | 3251.5 ± 27.1 | 2.87 ± 0.12 | 3.71 ± 0.16 | 5.97 ± 0.17 | 5.96 ± 0.15 |
| VRR_I_P | 12460.1 ± 33.4 | 4409.5 ± 12.2 | 3285.0 ± 39.1 | 2032.7 ± 50.6 | 2021.0 ± 56.0 | 2.83 ± 0.01 | 3.79 ± 0.05 | 6.13 ± 0.15 | 6.17 ± 0.17 |
| VRR_J_S | 2793.9 ± 48.1 | 2631.1 ± 56.8 | 1513.7 ± 25.2 | 1308.2 ± 11.1 | 1317.7 ± 17.2 | 1.06 ± 0.03 | 1.85 ± 0.04 | 2.14 ± 0.04 | 2.12 ± 0.05 |
| VRR_P_I | 6820.0 ± 76.7 | 4384.7 ± 135.1 | 3621.4 ± 58.2 | 2599.0 ± 45.6 | 2594.9 ± 38.2 | 1.56 ± 0.05 | 1.88 ± 0.04 | 2.62 ± 0.05 | 2.63 ± 0.05 |
| VRR_S_J | 2815.5 ± 52.4 | 2600.7 ± 18.0 | 1507.9 ± 17.8 | 1303.6 ± 7.0 | 1307.9 ± 13.0 | 1.08 ± 0.02 | 1.87 ± 0.04 | 2.16 ± 0.04 | 2.15 ± 0.05 |
| VRR_D_I | 26501.7 ± 669.8 | 11097.9 ± 189.6 | 10063.6 ± 251.5 | 6899.6 ± 202.7 | 6888.1 ± 139.5 | 2.39 ± 0.07 | 2.63 ± 0.09 | 3.84 ± 0.15 | 3.85 ± 0.12 |
| VRR_F_H | 38818.2 ± 86.8 | 19192.4 ± 98.2 | 12381.4 ± 520.2 | 9227.7 ± 51.9 | 10642.7 ± 107.7 | 2.02 ± 0.01 | 3.14 ± 0.13 | 4.21 ± 0.03 | 3.65 ± 0.04 |
| VRR_G_G | 56898.6 ± 15704.2 | 36012.0 ± 12746.7 | 11935.9 ± 86.9 | 8459.4 ± 478.6 | 8755.5 ± 431.7 | 1.58 ± 0.71 | 4.77 ± 1.32 | 6.73 ± 1.90 | 6.50 ± 1.82 |
| VRR_H_F | 46825.6 ± 4612.6 | 19556.6 ± 140.4 | 10625.1 ± 136.3 | 6448.0 ± 48.1 | 6393.6 ± 111.1 | 2.39 ± 0.24 | 4.41 ± 0.44 | 7.26 ± 0.72 | 7.32 ± 0.73 |
| VRR_I_D | 37466.1 ± 508.1 | 10844.4 ± 345.7 | 7929.1 ± 249.0 | 4616.7 ± 15.0 | 4601.3 ± 37.4 | 3.45 ± 0.12 | 4.73 ± 0.16 | 8.12 ± 0.11 | 8.14 ± 0.13 |
| VRR_J_P | 21097.4 ± 178.4 | 7326.3 ± 103.7 | 4958.1 ± 112.6 | 3364.5 ± 551.3 | 3013.1 ± 33.6 | 2.88 ± 0.05 | 4.26 ± 0.10 | 6.27 ± 1.03 | 7.00 ± 0.10 |
| VRR_K_S | 4977.9 ± 72.9 | 4612.1 ± 124.5 | 2116.1 ± 53.0 | 1920.5 ± 5.5 | 1911.2 ± 17.4 | 1.08 ± 0.03 | 2.35 ± 0.07 | 2.59 ± 0.04 | 2.60 ± 0.04 |
| VRR_P_J | 14284.2 ± 354.6 | 7136.2 ± 135.7 | 5241.1 ± 166.8 | 3775.6 ± 122.2 | 3742.4 ± 84.3 | 2.00 ± 0.06 | 2.73 ± 0.11 | 3.78 ± 0.15 | 3.82 ± 0.13 |
| VRR_S_K | 4879.4 ± 107.0 | 4220.7 ± 28.1 | 2117.2 ± 37.6 | 1916.2 ± 21.6 | 1922.5 ± 13.2 | 1.16 ± 0.03 | 2.30 ± 0.07 | 2.55 ± 0.06 | 2.54 ± 0.06 |
| VRR_P_S_SAMECENTER | 44.5 ± 1.1 | 44.8 ± 0.7 | 44.7 ± 0.9 | 44.7 ± 1.1 | 45.4 ± 0.5 | 0.99 ± 0.03 | 1.00 ± 0.03 | 0.99 ± 0.04 | 0.98 ± 0.03 |
| VRR_S_P_SAMECENTER | 44.6 ± 1.0 | 44.5 ± 0.6 | 47.3 ± 5.3 | 44.5 ± 1.0 | 44.8 ± 1.1 | 1.00 ± 0.03 | 0.94 ± 0.11 | 1.00 ± 0.03 | 1.00 ± 0.03 |
| VRR_D_S_SAMECENTER | 62.2 ± 6.7 | 70.7 ± 25.1 | 67.4 ± 8.5 | 62.9 ± 6.5 | 65.0 ± 7.4 | 0.88 ± 0.33 | 0.92 ± 0.15 | 0.99 ± 0.15 | 0.96 ± 0.15 |
| VRR_P_P_SAMECENTER | 70.1 ± 4.2 | 71.9 ± 5.3 | 68.8 ± 4.9 | 69.4 ± 3.8 | 67.8 ± 5.6 | 0.98 ± 0.09 | 1.02 ± 0.09 | 1.01 ± 0.08 | 1.03 ± 0.11 |
| VRR_S_D_SAMECENTER | 65.7 ± 5.5 | 63.9 ± 7.3 | 64.8 ± 6.3 | 68.7 ± 0.8 | 68.4 ± 0.6 | 1.03 ± 0.15 | 1.01 ± 0.13 | 0.96 ± 0.08 | 0.96 ± 0.08 |
| VRR_D_P_SAMECENTER | 99.4 ± 9.2 | 103.0 ± 12.0 | 102.7 ± 11.9 | 107.8 ± 13.6 | 101.4 ± 9.5 | 0.97 ± 0.14 | 0.97 ± 0.14 | 0.92 ± 0.14 | 0.98 ± 0.13 |
| VRR_F_S_SAMECENTER | 98.4 ± 7.6 | 101.5 ± 20.4 | 99.5 ± 26.2 | 84.8 ± 7.2 | 81.5 ± 8.4 | 0.97 ± 0.21 | 0.99 ± 0.27 | 1.16 ± 0.13 | 1.21 ± 0.16 |
| VRR_P_D_SAMECENTER | 104.9 ± 8.7 | 107.3 ± 7.4 | 108.4 ± 6.8 | 108.5 ± 12.9 | 106.9 ± 10.5 | 0.98 ± 0.11 | 0.97 ± 0.10 | 0.97 ± 0.14 | 0.98 ± 0.13 |
| VRR_S_F_SAMECENTER | 104.1 ± 13.6 | 107.6 ± 40.4 | 86.5 ± 12.6 | 78.6 ± 9.7 | 90.5 ± 26.1 | 0.97 ± 0.38 | 1.20 ± 0.24 | 1.32 ± 0.24 | 1.15 ± 0.36 |
| VRR_D_D_SAMECENTER | 214.8 ± 7.8 | 203.5 ± 4.9 | 201.1 ± 4.0 | 202.4 ± 6.6 | 197.6 ± 3.6 | 1.06 ± 0.05 | 1.07 ± 0.04 | 1.06 ± 0.05 | 1.09 ± 0.04 |
| VRR_F_P_SAMECENTER | 183.7 ± 19.9 | 180.2 ± 18.2 | 178.8 ± 17.4 | 167.9 ± 7.6 | 162.8 ± 1.2 | 1.02 ± 0.15 | 1.03 ± 0.15 | 1.09 ± 0.13 | 1.13 ± 0.12 |
| VRR_G_S_SAMECENTER | 110.4 ± 15.7 | 105.3 ± 5.8 | 109.6 ± 11.3 | 102.4 ± 0.8 | 103.6 ± 1.2 | 1.05 ± 0.16 | 1.01 ± 0.18 | 1.08 ± 0.15 | 1.07 ± 0.15 |
| VRR_P_F_SAMECENTER | 168.7 ± 6.5 | 164.1 ± 10.6 | 159.0 ± 3.1 | 158.8 ± 3.0 | 168.5 ± 5.5 | 1.03 ± 0.08 | 1.06 ± 0.05 | 1.06 ± 0.05 | 1.00 ± 0.05 |
| VRR_S_G_SAMECENTER | 142.3 ± 33.5 | 114.2 ± 12.6 | 112.1 ± 8.8 | 109.9 ± 6.9 | 110.0 ± 6.2 | 1.25 ± 0.32 | 1.27 ± 0.31 | 1.29 ± 0.32 | 1.29 ± 0.31 |
| VRR_D_F_SAMECENTER | 966.4 ± 14.2 | 960.2 ± 15.7 | 946.4 ± 35.9 | 953.9 ± 4.5 | 953.5 ± 2.8 | 1.01 ± 0.02 | 1.02 ± 0.04 | 1.01 ± 0.02 | 1.01 ± 0.02 |
| VRR_F_D_SAMECENTER | 963.7 ± 10.9 | 961.9 ± 4.6 | 950.7 ± 1.0 | 937.8 ± 12.9 | 953.4 ± 8.6 | 1.00 ± 0.01 | 1.01 ± 0.01 | 1.03 ± 0.02 | 1.01 ± 0.01 |
| VRR_G_P_SAMECENTER | 368.4 ± 6.7 | 381.3 ± 16.9 | 381.7 ± 0.8 | 375.1 ± 7.9 | 375.2 ± 10.2 | 0.97 ± 0.05 | 0.96 ± 0.02 | 0.98 ± 0.03 | 0.98 ± 0.03 |
| VRR_H_S_SAMECENTER | 209.2 ± 30.3 | 180.4 ± 13.4 | 177.6 ± 14.8 | 174.4 ± 18.1 | 172.7 ± 16.7 | 1.16 ± 0.19 | 1.18 ± 0.20 | 1.20 ± 0.21 | 1.21 ± 0.21 |
| VRR_P_G_SAMECENTER | 389.1 ± 20.5 | 386.7 ± 18.6 | 375.6 ± 12.7 | 375.7 ± 4.5 | 369.5 ± 16.1 | 1.01 ± 0.07 | 1.04 ± 0.06 | 1.04 ± 0.06 | 1.05 ± 0.07 |
| VRR_S_H_SAMECENTER | 205.8 ± 29.4 | 176.1 ± 18.3 | 174.0 ± 20.7 | 173.9 ± 20.3 | 173.4 ± 20.1 | 1.17 ± 0.21 | 1.18 ± 0.22 | 1.18 ± 0.22 | 1.19 ± 0.22 |
| VRR_D_G_SAMECENTER | 2168.9 ± 29.0 | 2169.6 ± 67.7 | 2156.2 ± 20.5 | 2124.8 ± 34.1 | 2246.7 ± 10.7 | 1.00 ± 0.03 | 1.01 ± 0.02 | 1.02 ± 0.02 | 0.97 ± 0.01 |
| VRR_F_F_SAMECENTER | 2515.4 ± 11.2 | 2576.0 ± 34.0 | 2522.1 ± 37.1 | 2509.9 ± 10.7 | 2623.2 ± 51.7 | 0.98 ± 0.01 | 1.00 ± 0.02 | 1.00 ± 0.01 | 0.96 ± 0.02 |
| VRR_G_D_SAMECENTER | 2144.0 ± 12.4 | 2108.4 ± 15.5 | 2152.5 ± 92.6 | 2121.9 ± 31.7 | 2229.2 ± 26.9 | 1.02 ± 0.01 | 1.00 ± 0.04 | 1.01 ± 0.02 | 0.96 ± 0.01 |
| VRR_H_P_SAMECENTER | 1157.2 ± 11.5 | 1150.1 ± 25.2 | 1129.4 ± 20.6 | 1128.2 ± 8.2 | 1150.3 ± 8.3 | 1.01 ± 0.02 | 1.02 ± 0.02 | 1.03 ± 0.01 | 1.01 ± 0.01 |
| VRR_I_S_SAMECENTER | 350.7 ± 17.2 | 337.9 ± 2.7 | 338.1 ± 2.4 | 335.1 ± 2.9 | 339.0 ± 5.2 | 1.04 ± 0.05 | 1.04 ± 0.05 | 1.05 ± 0.05 | 1.03 ± 0.05 |
| VRR_P_H_SAMECENTER | 1140.8 ± 5.0 | 1222.9 ± 166.7 | 1117.8 ± 7.8 | 1121.7 ± 7.4 | 1157.5 ± 10.4 | 0.93 ± 0.13 | 1.02 ± 0.01 | 1.02 ± 0.01 | 0.99 ± 0.01 |
| VRR_S_I_SAMECENTER | 343.0 ± 4.3 | 334.9 ± 4.8 | 335.7 ± 3.8 | 333.7 ± 7.3 | 336.0 ± 3.0 | 1.02 ± 0.02 | 1.02 ± 0.02 | 1.03 ± 0.03 | 1.02 ± 0.02 |
| VRR_D_H_SAMECENTER | 3928.3 ± 439.0 | 3747.1 ± 55.9 | 3685.1 ± 55.2 | 3680.5 ± 99.3 | 3753.5 ± 131.9 | 1.05 ± 0.12 | 1.07 ± 0.12 | 1.07 ± 0.12 | 1.05 ± 0.12 |
| VRR_F_G_SAMECENTER | 4674.3 ± 15.1 | 4512.3 ± 83.6 | 4626.4 ± 99.4 | 4569.9 ± 30.4 | 4570.4 ± 35.1 | 1.04 ± 0.02 | 1.01 ± 0.02 | 1.02 ± 0.01 | 1.02 ± 0.01 |
| VRR_G_F_SAMECENTER | 4566.4 ± 89.2 | 4612.1 ± 31.7 | 4534.9 ± 84.4 | 4532.1 ± 66.8 | 4584.2 ± 53.5 | 0.99 ± 0.02 | 1.01 ± 0.03 | 1.01 ± 0.02 | 1.00 ± 0.02 |
| VRR_H_D_SAMECENTER | 3680.7 ± 12.8 | 3659.1 ± 41.4 | 3571.1 ± 73.6 | 3593.6 ± 58.6 | 3678.2 ± 91.7 | 1.01 ± 0.01 | 1.03 ± 0.02 | 1.02 ± 0.02 | 1.00 ± 0.03 |
| VRR_I_P_SAMECENTER | 2018.6 ± 11.8 | 2049.6 ± 43.2 | 2080.1 ± 69.2 | 2021.9 ± 31.0 | 2057.7 ± 24.1 | 0.98 ± 0.02 | 0.97 ± 0.03 | 1.00 ± 0.02 | 0.98 ± 0.01 |
| VRR_J_S_SAMECENTER | 871.5 ± 82.0 | 908.3 ± 82.9 | 905.0 ± 70.0 | 919.3 ± 90.0 | 844.9 ± 79.6 | 0.96 ± 0.13 | 0.96 ± 0.12 | 0.95 ± 0.13 | 1.03 ± 0.14 |
| VRR_P_I_SAMECENTER | 2173.3 ± 154.4 | 2328.6 ± 517.6 | 2041.9 ± 30.0 | 2067.1 ± 10.3 | 2073.4 ± 32.9 | 0.93 ± 0.22 | 1.06 ± 0.08 | 1.05 ± 0.07 | 1.05 ± 0.08 |
| VRR_S_J_SAMECENTER | 892.4 ± 108.7 | 898.6 ± 80.6 | 900.6 ± 67.5 | 912.0 ± 87.8 | 833.0 ± 79.0 | 0.99 ± 0.15 | 0.99 ± 0.14 | 0.98 ± 0.15 | 1.07 ± 0.17 |
| VRR_D_I_SAMECENTER | 5975.6 ± 159.0 | 5756.1 ± 107.5 | 5742.2 ± 85.4 | 5749.6 ± 62.6 | 5763.5 ± 53.2 | 1.04 ± 0.03 | 1.04 ± 0.03 | 1.04 ± 0.03 | 1.04 ± 0.03 |
| VRR_F_H_SAMECENTER | 7917.6 ± 115.3 | 7950.3 ± 78.5 | 8055.4 ± 492.6 | 7768.5 ± 116.3 | 7835.4 ± 15.2 | 1.00 ± 0.02 | 0.98 ± 0.06 | 1.02 ± 0.02 | 1.01 ± 0.01 |
| VRR_G_G_SAMECENTER | 8578.0 ± 204.3 | 8670.4 ± 199.4 | 8503.3 ± 414.2 | 8396.6 ± 342.6 | 8383.5 ± 312.5 | 0.99 ± 0.03 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.02 ± 0.05 |
| VRR_H_F_SAMECENTER | 7863.4 ± 133.5 | 7917.4 ± 176.5 | 7953.6 ± 246.3 | 7820.1 ± 174.5 | 7789.8 ± 148.8 | 0.99 ± 0.03 | 0.99 ± 0.03 | 1.01 ± 0.03 | 1.01 ± 0.03 |
| VRR_I_D_SAMECENTER | 6067.8 ± 93.3 | 6135.7 ± 225.4 | 6167.7 ± 168.3 | 6027.6 ± 177.5 | 6049.6 ± 110.1 | 0.99 ± 0.04 | 0.98 ± 0.03 | 1.01 ± 0.03 | 1.00 ± 0.02 |
| VRR_J_P_SAMECENTER | 3563.0 ± 77.9 | 3834.2 ± 358.6 | 3714.2 ± 136.0 | 3658.1 ± 116.9 | 3645.2 ± 92.3 | 0.93 ± 0.09 | 0.96 ± 0.04 | 0.97 ± 0.04 | 0.98 ± 0.03 |
| VRR_K_S_SAMECENTER | 1382.8 ± 10.1 | 1381.1 ± 33.0 | 1060.1 ± 26.3 | 909.4 ± 10.8 | 904.3 ± 13.1 | 1.00 ± 0.02 | 1.30 ± 0.03 | 1.52 ± 0.02 | 1.53 ± 0.02 |
| VRR_P_J_SAMECENTER | 3691.8 ± 381.9 | 3686.8 ± 246.1 | 3433.8 ± 34.2 | 3417.0 ± 77.6 | 3320.6 ± 139.6 | 1.00 ± 0.12 | 1.08 ± 0.11 | 1.08 ± 0.11 | 1.11 ± 0.12 |
| VRR_S_K_SAMECENTER | 1387.4 ± 16.2 | 1379.4 ± 16.8 | 1047.9 ± 24.6 | 932.8 ± 25.2 | 940.3 ± 12.3 | 1.01 ± 0.02 | 1.32 ± 0.03 | 1.49 ± 0.04 | 1.48 ± 0.03 |

### Per kernel: double, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 234.2 ± 6.8 | 209.1 ± 6.8 | 201.3 ± 11.9 | 266.0 ± 5.8 | 212.5 ± 11.1 | 1.12 ± 0.05 | 1.16 ± 0.08 | 0.88 ± 0.03 | 1.10 ± 0.07 |
| HRR_D_P | 477.8 ± 14.9 | 477.5 ± 6.6 | 450.5 ± 13.7 | 534.0 ± 32.5 | 419.7 ± 15.5 | 1.00 ± 0.03 | 1.06 ± 0.05 | 0.89 ± 0.06 | 1.14 ± 0.06 |
| HRR_P_D | 489.2 ± 14.7 | 468.3 ± 15.0 | 435.8 ± 6.2 | 542.0 ± 41.4 | 436.7 ± 25.0 | 1.04 ± 0.05 | 1.12 ± 0.04 | 0.90 ± 0.07 | 1.12 ± 0.07 |
| HRR_D_D | 1898.1 ± 75.7 | 1474.7 ± 17.4 | 1274.7 ± 9.9 | 1341.6 ± 147.1 | 1018.7 ± 8.6 | 1.29 ± 0.05 | 1.49 ± 0.06 | 1.41 ± 0.17 | 1.86 ± 0.08 |
| HRR_F_P | 1212.5 ± 63.2 | 1111.2 ± 5.2 | 950.7 ± 3.3 | 999.2 ± 69.9 | 799.1 ± 20.3 | 1.09 ± 0.06 | 1.28 ± 0.07 | 1.21 ± 0.11 | 1.52 ± 0.09 |
| HRR_P_F | 1223.2 ± 47.3 | 1121.7 ± 21.4 | 946.8 ± 15.9 | 1002.2 ± 63.6 | 836.0 ± 19.1 | 1.09 ± 0.05 | 1.29 ± 0.05 | 1.22 ± 0.09 | 1.46 ± 0.07 |
| HRR_D_F | 3552.6 ± 59.3 | 3654.7 ± 77.3 | 3063.2 ± 46.5 | 2990.3 ± 100.9 | 2293.3 ± 51.3 | 0.97 ± 0.03 | 1.16 ± 0.03 | 1.19 ± 0.04 | 1.55 ± 0.04 |
| HRR_F_D | 3565.7 ± 54.2 | 3549.9 ± 56.3 | 3056.4 ± 24.5 | 2974.7 ± 142.8 | 2287.7 ± 67.8 | 1.00 ± 0.02 | 1.17 ± 0.02 | 1.20 ± 0.06 | 1.56 ± 0.05 |
| HRR_G_P | 2619.3 ± 70.5 | 2617.1 ± 14.3 | 2019.5 ± 8.9 | 1930.5 ± 70.9 | 1602.7 ± 6.9 | 1.00 ± 0.03 | 1.30 ± 0.04 | 1.36 ± 0.06 | 1.63 ± 0.04 |
| HRR_P_G | 2549.1 ± 45.1 | 2623.0 ± 16.5 | 2044.5 ± 4.7 | 1930.8 ± 51.2 | 1662.3 ± 48.0 | 0.97 ± 0.02 | 1.25 ± 0.02 | 1.32 ± 0.04 | 1.53 ± 0.05 |
| HRR_D_G | 6966.8 ± 103.4 | 7133.9 ± 12.4 | 6348.1 ± 127.6 | 5197.8 ± 75.0 | 4592.9 ± 39.7 | 0.98 ± 0.01 | 1.10 ± 0.03 | 1.34 ± 0.03 | 1.52 ± 0.03 |
| HRR_F_F | 8278.1 ± 75.0 | 8785.2 ± 407.9 | 8089.1 ± 185.4 | 6596.5 ± 109.4 | 5787.2 ± 1156.3 | 0.94 ± 0.04 | 1.02 ± 0.03 | 1.25 ± 0.02 | 1.43 ± 0.29 |
| HRR_G_D | 6802.6 ± 63.6 | 6877.8 ± 93.6 | 5858.0 ± 156.7 | 4985.5 ± 170.0 | 4380.2 ± 53.5 | 0.99 ± 0.02 | 1.16 ± 0.03 | 1.36 ± 0.05 | 1.55 ± 0.02 |
| HRR_H_P | 4961.5 ± 51.0 | 4908.8 ± 7.8 | 3785.0 ± 44.8 | 3515.6 ± 129.6 | 2943.9 ± 22.8 | 1.01 ± 0.01 | 1.31 ± 0.02 | 1.41 ± 0.05 | 1.69 ± 0.02 |
| HRR_P_H | 5095.1 ± 64.6 | 5157.8 ± 153.0 | 3944.5 ± 14.8 | 3676.7 ± 154.0 | 3092.7 ± 72.6 | 0.99 ± 0.03 | 1.29 ± 0.02 | 1.39 ± 0.06 | 1.65 ± 0.04 |
| HRR_D_H | 11954.3 ± 68.5 | 12677.6 ± 489.7 | 10638.4 ± 181.2 | 9047.4 ± 109.9 | 7321.8 ± 135.1 | 0.94 ± 0.04 | 1.12 ± 0.02 | 1.32 ± 0.02 | 1.63 ± 0.03 |
| HRR_F_G | 18445.4 ± 197.7 | 16365.7 ± 185.3 | 14758.3 ± 217.6 | 11790.9 ± 245.5 | 9598.8 ± 168.0 | 1.13 ± 0.02 | 1.25 ± 0.02 | 1.56 ± 0.04 | 1.92 ± 0.04 |
| HRR_G_F | 19047.9 ± 199.2 | 15683.9 ± 124.3 | 14163.2 ± 75.4 | 11322.4 ± 164.7 | 8677.9 ± 66.3 | 1.21 ± 0.02 | 1.34 ± 0.02 | 1.68 ± 0.03 | 2.19 ± 0.03 |
| HRR_H_D | 11853.3 ± 290.7 | 12181.0 ± 81.3 | 10634.9 ± 140.2 | 9138.3 ± 57.2 | 7481.4 ± 107.2 | 0.97 ± 0.02 | 1.11 ± 0.03 | 1.30 ± 0.03 | 1.58 ± 0.05 |
| HRR_I_P | 8466.2 ± 60.3 | 8506.6 ± 32.7 | 6218.4 ± 16.3 | 5187.4 ± 43.9 | 4862.2 ± 189.2 | 1.00 ± 0.01 | 1.36 ± 0.01 | 1.63 ± 0.02 | 1.74 ± 0.07 |
| HRR_P_I | 8808.2 ± 144.7 | 9042.9 ± 38.2 | 6827.5 ± 174.3 | 5818.5 ± 109.7 | 4711.7 ± 117.6 | 0.97 ± 0.02 | 1.29 ± 0.04 | 1.51 ± 0.04 | 1.87 ± 0.06 |
| HRR_D_I | 24264.5 ± 147.4 | 21290.1 ± 339.7 | 17827.8 ± 533.8 | 14657.0 ± 234.3 | 11928.2 ± 270.3 | 1.14 ± 0.02 | 1.36 ± 0.04 | 1.66 ± 0.03 | 2.03 ± 0.05 |
| HRR_F_H | 31448.5 ± 2436.2 | 25732.2 ± 194.0 | 21976.1 ± 254.1 | 18743.9 ± 884.3 | 16159.5 ± 398.0 | 1.22 ± 0.10 | 1.43 ± 0.11 | 1.68 ± 0.15 | 1.95 ± 0.16 |
| HRR_G_G | 32662.3 ± 282.0 | 29690.5 ± 131.6 | 25082.1 ± 212.1 | 20048.8 ± 379.2 | 18737.0 ± 383.2 | 1.10 ± 0.01 | 1.30 ± 0.02 | 1.63 ± 0.03 | 1.74 ± 0.04 |
| HRR_H_F | 30247.9 ± 358.9 | 26606.7 ± 756.8 | 21973.3 ± 26.5 | 18068.3 ± 197.4 | 17039.0 ± 1743.3 | 1.14 ± 0.04 | 1.38 ± 0.02 | 1.67 ± 0.03 | 1.78 ± 0.18 |
| HRR_I_D | 24604.0 ± 298.5 | 20496.8 ± 556.0 | 17423.3 ± 244.4 | 14845.1 ± 548.7 | 11768.0 ± 300.0 | 1.20 ± 0.04 | 1.41 ± 0.03 | 1.66 ± 0.06 | 2.09 ± 0.06 |
| HRR_J_P | 13344.0 ± 71.8 | 13387.3 ± 56.1 | 10218.7 ± 36.0 | 8617.0 ± 9.6 | 7796.6 ± 243.6 | 1.00 ± 0.01 | 1.31 ± 0.01 | 1.55 ± 0.01 | 1.71 ± 0.05 |
| HRR_P_J | 14060.7 ± 95.9 | 14876.3 ± 395.9 | 11017.5 ± 323.2 | 9151.3 ± 252.2 | 8329.4 ± 1430.1 | 0.95 ± 0.03 | 1.28 ± 0.04 | 1.54 ± 0.04 | 1.69 ± 0.29 |
| HRR_P_P_SAMECENTER | 184.3 ± 2.5 | 184.4 ± 4.7 | 187.5 ± 2.3 | 187.3 ± 1.9 | 184.5 ± 1.9 | 1.00 ± 0.03 | 0.98 ± 0.02 | 0.98 ± 0.02 | 1.00 ± 0.02 |
| HRR_D_P_SAMECENTER | 341.9 ± 24.8 | 300.4 ± 10.5 | 300.9 ± 12.1 | 298.5 ± 11.5 | 274.0 ± 24.5 | 1.14 ± 0.09 | 1.14 ± 0.09 | 1.15 ± 0.09 | 1.25 ± 0.14 |
| HRR_P_D_SAMECENTER | 319.8 ± 21.2 | 292.9 ± 14.1 | 293.6 ± 16.2 | 295.0 ± 13.5 | 259.2 ± 9.7 | 1.09 ± 0.09 | 1.09 ± 0.09 | 1.08 ± 0.09 | 1.23 ± 0.09 |
| HRR_D_D_SAMECENTER | 565.0 ± 5.1 | 581.0 ± 4.1 | 582.6 ± 11.1 | 569.1 ± 2.3 | 506.9 ± 14.1 | 0.97 ± 0.01 | 0.97 ± 0.02 | 0.99 ± 0.01 | 1.11 ± 0.03 |
| HRR_F_P_SAMECENTER | 506.9 ± 21.9 | 516.1 ± 10.7 | 509.8 ± 3.8 | 508.3 ± 8.9 | 432.6 ± 16.1 | 0.98 ± 0.05 | 0.99 ± 0.04 | 1.00 ± 0.05 | 1.17 ± 0.07 |
| HRR_P_F_SAMECENTER | 493.8 ± 18.1 | 485.7 ± 12.7 | 499.9 ± 13.7 | 482.7 ± 12.6 | 424.3 ± 0.9 | 1.02 ± 0.05 | 0.99 ± 0.05 | 1.02 ± 0.05 | 1.16 ± 0.04 |
| HRR_D_F_SAMECENTER | 1447.4 ± 70.2 | 1428.1 ± 74.8 | 1448.4 ± 51.5 | 1446.2 ± 52.5 | 1383.7 ± 43.5 | 1.01 ± 0.07 | 1.00 ± 0.06 | 1.00 ± 0.06 | 1.05 ± 0.06 |
| HRR_F_D_SAMECENTER | 1447.5 ± 78.9 | 1449.9 ± 22.6 | 1451.9 ± 64.4 | 1428.4 ± 57.1 | 1378.8 ± 79.7 | 1.00 ± 0.06 | 1.00 ± 0.07 | 1.01 ± 0.07 | 1.05 ± 0.08 |
| HRR_G_P_SAMECENTER | 988.8 ± 58.2 | 980.7 ± 40.6 | 999.4 ± 72.7 | 998.2 ± 52.9 | 874.2 ± 98.9 | 1.01 ± 0.07 | 0.99 ± 0.09 | 0.99 ± 0.08 | 1.13 ± 0.14 |
| HRR_P_G_SAMECENTER | 1018.7 ± 64.7 | 1060.7 ± 45.7 | 1027.3 ± 60.2 | 1017.7 ± 64.6 | 834.3 ± 36.4 | 0.96 ± 0.07 | 0.99 ± 0.09 | 1.00 ± 0.09 | 1.22 ± 0.09 |
| HRR_D_G_SAMECENTER | 2856.3 ± 38.9 | 2807.4 ± 8.4 | 2876.2 ± 60.1 | 2787.1 ± 12.4 | 2714.3 ± 34.5 | 1.02 ± 0.01 | 0.99 ± 0.02 | 1.02 ± 0.01 | 1.05 ± 0.02 |
| HRR_F_F_SAMECENTER | 3281.3 ± 2.5 | 3218.0 ± 30.7 | 3161.0 ± 38.1 | 3198.8 ± 75.7 | 3142.6 ± 2.2 | 1.02 ± 0.01 | 1.04 ± 0.01 | 1.03 ± 0.02 | 1.04 ± 0.00 |
| HRR_G_D_SAMECENTER | 2938.0 ± 186.4 | 2764.8 ± 30.0 | 2837.0 ± 23.4 | 2828.8 ± 18.9 | 2698.5 ± 43.4 | 1.06 ± 0.07 | 1.04 ± 0.07 | 1.04 ± 0.07 | 1.09 ± 0.07 |
| HRR_H_P_SAMECENTER | 1909.4 ± 27.8 | 1877.3 ± 37.7 | 1947.0 ± 73.6 | 1957.7 ± 38.8 | 1801.7 ± 113.7 | 1.02 ± 0.03 | 0.98 ± 0.04 | 0.98 ± 0.02 | 1.06 ± 0.07 |
| HRR_P_H_SAMECENTER | 1972.2 ± 12.4 | 1944.7 ± 22.3 | 1931.8 ± 45.6 | 1915.3 ± 32.6 | 1813.6 ± 43.9 | 1.01 ± 0.01 | 1.02 ± 0.02 | 1.03 ± 0.02 | 1.09 ± 0.03 |
| HRR_D_H_SAMECENTER | 5354.1 ± 101.7 | 5194.6 ± 86.9 | 5166.6 ± 148.4 | 5174.4 ± 97.7 | 4675.8 ± 45.0 | 1.03 ± 0.03 | 1.04 ± 0.04 | 1.03 ± 0.03 | 1.15 ± 0.02 |
| HRR_F_G_SAMECENTER | 6325.9 ± 147.5 | 6176.6 ± 75.2 | 6084.6 ± 73.8 | 6066.0 ± 32.0 | 5704.1 ± 144.1 | 1.02 ± 0.03 | 1.04 ± 0.03 | 1.04 ± 0.02 | 1.11 ± 0.04 |
| HRR_G_F_SAMECENTER | 6205.5 ± 111.8 | 6154.4 ± 106.5 | 6087.9 ± 90.8 | 6112.8 ± 124.8 | 5660.8 ± 38.1 | 1.01 ± 0.03 | 1.02 ± 0.02 | 1.02 ± 0.03 | 1.10 ± 0.02 |
| HRR_H_D_SAMECENTER | 5416.5 ± 135.4 | 5315.5 ± 131.7 | 5227.9 ± 140.7 | 5216.9 ± 124.1 | 4742.7 ± 123.5 | 1.02 ± 0.04 | 1.04 ± 0.04 | 1.04 ± 0.04 | 1.14 ± 0.04 |
| HRR_I_P_SAMECENTER | 3601.7 ± 130.2 | 3553.6 ± 76.3 | 3510.8 ± 112.0 | 3488.3 ± 108.9 | 3024.1 ± 146.6 | 1.01 ± 0.04 | 1.03 ± 0.05 | 1.03 ± 0.05 | 1.19 ± 0.07 |
| HRR_P_I_SAMECENTER | 3685.2 ± 115.5 | 3763.1 ± 33.5 | 3637.3 ± 48.5 | 3640.2 ± 46.3 | 3075.6 ± 62.8 | 0.98 ± 0.03 | 1.01 ± 0.03 | 1.01 ± 0.03 | 1.20 ± 0.04 |
| HRR_D_I_SAMECENTER | 8433.9 ± 14.2 | 8409.7 ± 52.1 | 7888.2 ± 45.4 | 7521.9 ± 31.7 | 7383.2 ± 195.4 | 1.00 ± 0.01 | 1.07 ± 0.01 | 1.12 ± 0.01 | 1.14 ± 0.03 |
| HRR_F_H_SAMECENTER | 9229.5 ± 248.2 | 11106.8 ± 74.4 | 9488.5 ± 54.2 | 9002.7 ± 21.9 | 9123.9 ± 40.9 | 0.83 ± 0.02 | 0.97 ± 0.03 | 1.03 ± 0.03 | 1.01 ± 0.03 |
| HRR_G_G_SAMECENTER | 9754.1 ± 449.8 | 11210.6 ± 170.9 | 10091.1 ± 194.4 | 9507.9 ± 166.2 | 10366.5 ± 794.1 | 0.87 ± 0.04 | 0.97 ± 0.05 | 1.03 ± 0.05 | 0.94 ± 0.08 |
| HRR_H_F_SAMECENTER | 9096.6 ± 75.8 | 9948.0 ± 94.1 | 9274.0 ± 172.9 | 8793.8 ± 143.4 | 9671.1 ± 559.7 | 0.91 ± 0.01 | 0.98 ± 0.02 | 1.03 ± 0.02 | 0.94 ± 0.06 |
| HRR_I_D_SAMECENTER | 8507.3 ± 294.1 | 8293.8 ± 34.9 | 7794.5 ± 63.3 | 7436.3 ± 66.6 | 7257.1 ± 65.0 | 1.03 ± 0.04 | 1.09 ± 0.04 | 1.14 ± 0.04 | 1.17 ± 0.04 |
| HRR_J_P_SAMECENTER | 5824.3 ± 20.2 | 5907.8 ± 44.4 | 5270.0 ± 71.2 | 4877.3 ± 57.9 | 4829.3 ± 210.7 | 0.99 ± 0.01 | 1.11 ± 0.02 | 1.19 ± 0.01 | 1.21 ± 0.05 |
| HRR_P_J_SAMECENTER | 5909.4 ± 14.5 | 5918.4 ± 31.7 | 5343.6 ± 60.5 | 4863.9 ± 19.4 | 4873.3 ± 85.8 | 1.00 ± 0.01 | 1.11 ± 0.01 | 1.21 ± 0.01 | 1.21 ± 0.02 |
| VRR_P_S | 110.8 ± 1.3 | 102.9 ± 0.3 | 102.3 ± 1.0 | 111.1 ± 1.4 | 112.0 ± 2.5 | 1.08 ± 0.01 | 1.08 ± 0.02 | 1.00 ± 0.02 | 0.99 ± 0.02 |
| VRR_S_P | 110.7 ± 15.1 | 100.1 ± 9.6 | 98.8 ± 7.2 | 109.2 ± 12.7 | 109.1 ± 14.4 | 1.11 ± 0.18 | 1.12 ± 0.17 | 1.01 ± 0.18 | 1.01 ± 0.19 |
| VRR_D_S | 142.7 ± 11.7 | 129.3 ± 17.0 | 129.8 ± 14.4 | 144.0 ± 14.9 | 146.1 ± 17.1 | 1.10 ± 0.17 | 1.10 ± 0.15 | 0.99 ± 0.13 | 0.98 ± 0.14 |
| VRR_P_P | 196.8 ± 17.5 | 156.5 ± 15.7 | 161.1 ± 13.7 | 186.8 ± 16.4 | 186.4 ± 17.1 | 1.26 ± 0.17 | 1.22 ± 0.15 | 1.05 ± 0.13 | 1.06 ± 0.13 |
| VRR_S_D | 143.1 ± 15.3 | 136.5 ± 15.3 | 135.5 ± 17.4 | 151.4 ± 19.6 | 153.9 ± 20.8 | 1.05 ± 0.16 | 1.06 ± 0.18 | 0.95 ± 0.16 | 0.93 ± 0.16 |
| VRR_D_P | 610.5 ± 12.2 | 424.9 ± 19.3 | 412.6 ± 14.4 | 450.2 ± 14.0 | 450.6 ± 18.0 | 1.44 ± 0.07 | 1.48 ± 0.06 | 1.36 ± 0.05 | 1.36 ± 0.06 |
| VRR_F_S | 310.6 ± 1.3 | 312.0 ± 1.2 | 271.5 ± 3.7 | 270.2 ± 2.4 | 270.9 ± 2.3 | 1.00 ± 0.01 | 1.14 ± 0.02 | 1.15 ± 0.01 | 1.15 ± 0.01 |
| VRR_P_D | 568.5 ± 37.2 | 407.5 ± 6.1 | 411.0 ± 1.7 | 438.4 ± 27.3 | 430.5 ± 22.9 | 1.40 ± 0.09 | 1.38 ± 0.09 | 1.30 ± 0.12 | 1.32 ± 0.11 |
| VRR_S_F | 309.8 ± 1.7 | 314.5 ± 1.9 | 278.6 ± 10.9 | 269.7 ± 3.5 | 268.7 ± 4.6 | 0.98 ± 0.01 | 1.11 ± 0.04 | 1.15 ± 0.02 | 1.15 ± 0.02 |
| VRR_D_D | 2515.8 ± 74.7 | 1753.7 ± 25.7 | 1336.7 ± 24.3 | 1179.3 ± 12.1 | 1157.8 ± 6.9 | 1.43 ± 0.05 | 1.88 ± 0.07 | 2.13 ± 0.07 | 2.17 ± 0.07 |
| VRR_F_P | 2117.1 ± 91.9 | 1064.2 ± 79.2 | 888.0 ± 58.6 | 799.4 ± 17.6 | 804.1 ± 14.1 | 1.99 ± 0.17 | 2.38 ± 0.19 | 2.65 ± 0.13 | 2.63 ± 0.12 |
| VRR_G_S | 701.4 ± 4.0 | 734.3 ± 8.2 | 555.2 ± 6.6 | 568.5 ± 0.8 | 575.6 ± 7.3 | 0.96 ± 0.01 | 1.26 ± 0.02 | 1.23 ± 0.01 | 1.22 ± 0.02 |
| VRR_P_F | 1767.8 ± 142.5 | 1050.3 ± 26.7 | 1058.6 ± 24.5 | 922.2 ± 62.2 | 926.7 ± 71.3 | 1.68 ± 0.14 | 1.67 ± 0.14 | 1.92 ± 0.20 | 1.91 ± 0.21 |
| VRR_S_G | 717.4 ± 27.4 | 750.2 ± 21.2 | 573.0 ± 32.4 | 586.4 ± 29.7 | 590.6 ± 23.0 | 0.96 ± 0.05 | 1.25 ± 0.09 | 1.22 ± 0.08 | 1.21 ± 0.07 |
| VRR_D_F | 6067.9 ± 142.4 | 4075.9 ± 70.5 | 3375.8 ± 33.3 | 2942.9 ± 19.9 | 2891.3 ± 24.0 | 1.49 ± 0.04 | 1.80 ± 0.05 | 2.06 ± 0.05 | 2.10 ± 0.05 |
| VRR_F_D | 6352.8 ± 91.7 | 3962.1 ± 83.8 | 3066.3 ± 13.1 | 2402.1 ± 23.1 | 2342.7 ± 16.9 | 1.60 ± 0.04 | 2.07 ± 0.03 | 2.64 ± 0.05 | 2.71 ± 0.04 |
| VRR_G_P | 5088.7 ± 136.4 | 2387.4 ± 43.7 | 1789.9 ± 14.6 | 1494.0 ± 19.5 | 1491.6 ± 11.5 | 2.13 ± 0.07 | 2.84 ± 0.08 | 3.41 ± 0.10 | 3.41 ± 0.10 |
| VRR_H_S | 1524.7 ± 27.2 | 1548.8 ± 20.4 | 1062.9 ± 15.2 | 1052.2 ± 6.4 | 1071.2 ± 7.0 | 0.98 ± 0.02 | 1.43 ± 0.03 | 1.45 ± 0.03 | 1.42 ± 0.03 |
| VRR_P_G | 4053.0 ± 101.0 | 2654.5 ± 191.4 | 2265.6 ± 19.1 | 2060.8 ± 41.4 | 2052.2 ± 48.4 | 1.53 ± 0.12 | 1.79 ± 0.05 | 1.97 ± 0.06 | 1.97 ± 0.07 |
| VRR_S_H | 1521.2 ± 18.9 | 1518.9 ± 2.7 | 1071.3 ± 4.4 | 1060.4 ± 5.7 | 1066.7 ± 4.9 | 1.00 ± 0.01 | 1.42 ± 0.02 | 1.43 ± 0.02 | 1.43 ± 0.02 |
| VRR_D_G | 11888.1 ± 293.1 | 7881.7 ± 61.9 | 6766.0 ± 46.9 | 6027.7 ± 67.9 | 5977.8 ± 60.5 | 1.51 ± 0.04 | 1.76 ± 0.04 | 1.97 ± 0.05 | 1.99 ± 0.05 |
| VRR_F_F | 18510.7 ± 1323.3 | 10939.1 ± 28.6 | 7075.7 ± 96.6 | 5659.0 ± 90.5 | 5630.9 ± 52.3 | 1.69 ± 0.12 | 2.62 ± 0.19 | 3.27 ± 0.24 | 3.29 ± 0.24 |
| VRR_G_D | 14913.3 ± 429.6 | 7876.3 ± 39.9 | 5851.5 ± 52.2 | 4308.1 ± 62.4 | 4264.3 ± 46.4 | 1.89 ± 0.06 | 2.55 ± 0.08 | 3.46 ± 0.11 | 3.50 ± 0.11 |
| VRR_H_P | 9988.3 ± 282.8 | 4721.1 ± 86.2 | 3667.2 ± 8.5 | 2613.6 ± 65.9 | 2526.4 ± 62.9 | 2.12 ± 0.07 | 2.72 ± 0.08 | 3.82 ± 0.14 | 3.95 ± 0.15 |
| VRR_I_S | 3093.6 ± 92.3 | 2953.6 ± 27.6 | 1853.1 ± 26.4 | 1689.1 ± 13.3 | 1708.0 ± 8.8 | 1.05 ± 0.03 | 1.67 ± 0.06 | 1.83 ± 0.06 | 1.81 ± 0.05 |
| VRR_P_H | 7334.1 ± 252.0 | 4950.2 ± 274.6 | 4239.3 ± 104.3 | 3509.2 ± 202.2 | 3481.5 ± 178.2 | 1.48 ± 0.10 | 1.73 ± 0.07 | 2.09 ± 0.14 | 2.11 ± 0.13 |
| VRR_S_I | 3107.3 ± 68.6 | 2952.7 ± 23.5 | 1837.9 ± 8.5 | 1688.3 ± 7.0 | 1693.6 ± 19.9 | 1.05 ± 0.02 | 1.69 ± 0.04 | 1.84 ± 0.04 | 1.83 ± 0.05 |
| VRR_D_H | 26889.1 ± 34.9 | 12864.3 ± 257.8 | 12457.5 ± 74.3 | 10298.3 ± 106.7 | 10264.7 ± 132.8 | 2.09 ± 0.04 | 2.16 ± 0.01 | 2.61 ± 0.03 | 2.62 ± 0.03 |
| VRR_F_G | 39291.3 ± 225.5 | 22953.3 ± 192.4 | 13469.7 ± 128.0 | 10360.1 ± 100.8 | 10320.0 ± 125.5 | 1.71 ± 0.02 | 2.92 ± 0.03 | 3.79 ± 0.04 | 3.81 ± 0.05 |
| VRR_G_F | 47607.6 ± 270.6 | 24912.0 ± 4404.5 | 13187.9 ± 84.2 | 8672.6 ± 89.2 | 8595.3 ± 82.2 | 1.91 ± 0.34 | 3.61 ± 0.03 | 5.49 ± 0.06 | 5.54 ± 0.06 |
| VRR_H_D | 40222.8 ± 158.5 | 12725.2 ± 97.8 | 9822.9 ± 231.8 | 6619.2 ± 188.1 | 6757.2 ± 260.2 | 3.16 ± 0.03 | 4.09 ± 0.10 | 6.08 ± 0.17 | 5.95 ± 0.23 |
| VRR_I_P | 24369.2 ± 61.5 | 8822.8 ± 483.3 | 6367.6 ± 45.4 | 4275.2 ± 64.7 | 4274.9 ± 82.6 | 2.76 ± 0.15 | 3.83 ± 0.03 | 5.70 ± 0.09 | 5.70 ± 0.11 |
| VRR_J_S | 5508.6 ± 107.0 | 5392.7 ± 70.0 | 3122.8 ± 55.3 | 2691.9 ± 7.7 | 2700.6 ± 14.7 | 1.02 ± 0.02 | 1.76 ± 0.05 | 2.05 ± 0.04 | 2.04 ± 0.04 |
| VRR_P_I | 12934.4 ± 327.6 | 8442.8 ± 124.7 | 6699.6 ± 108.3 | 5379.9 ± 132.8 | 5390.4 ± 98.5 | 1.53 ± 0.04 | 1.93 ± 0.06 | 2.40 ± 0.09 | 2.40 ± 0.07 |
| VRR_S_J | 5530.6 ± 101.3 | 5445.6 ± 94.9 | 3091.0 ± 10.7 | 2679.3 ± 12.2 | 2708.8 ± 32.2 | 1.02 ± 0.03 | 1.79 ± 0.03 | 2.06 ± 0.04 | 2.04 ± 0.04 |
| VRR_D_I | 49939.6 ± 264.0 | 20680.9 ± 51.7 | 18646.8 ± 208.9 | 14756.0 ± 451.4 | 14705.8 ± 415.7 | 2.41 ± 0.01 | 2.68 ± 0.03 | 3.38 ± 0.11 | 3.40 ± 0.10 |
| VRR_F_H | 77606.4 ± 605.8 | 36838.4 ± 515.7 | 25075.3 ± 1144.8 | 20426.3 ± 567.6 | 21851.4 ± 394.2 | 2.11 ± 0.03 | 3.09 ± 0.14 | 3.80 ± 0.11 | 3.55 ± 0.07 |
| VRR_G_G | 106364.0 ± 14319.6 | 62352.0 ± 12306.5 | 23790.7 ± 284.5 | 17861.4 ± 777.1 | 17887.1 ± 184.7 | 1.71 ± 0.41 | 4.47 ± 0.60 | 5.95 ± 0.84 | 5.95 ± 0.80 |
| VRR_H_F | 91556.0 ± 3870.6 | 36813.5 ± 385.5 | 21069.7 ± 169.1 | 13128.8 ± 149.5 | 12944.4 ± 160.1 | 2.49 ± 0.11 | 4.35 ± 0.19 | 6.97 ± 0.31 | 7.07 ± 0.31 |
| VRR_I_D | 75761.4 ± 260.9 | 20200.7 ± 415.6 | 15424.8 ± 357.2 | 9460.5 ± 267.2 | 9376.1 ± 162.5 | 3.75 ± 0.08 | 4.91 ± 0.11 | 8.01 ± 0.23 | 8.08 ± 0.14 |
| VRR_J_P | 41401.0 ± 240.5 | 14006.8 ± 309.9 | 9825.4 ± 237.1 | 6816.9 ± 502.7 | 6249.1 ± 51.8 | 2.96 ± 0.07 | 4.21 ± 0.10 | 6.07 ± 0.45 | 6.63 ± 0.07 |
| VRR_K_S | 8930.9 ± 306.2 | 8879.7 ± 159.4 | 5008.6 ± 509.7 | 4215.8 ± 162.8 | 4153.9 ± 67.0 | 1.01 ± 0.04 | 1.78 ± 0.19 | 2.12 ± 0.11 | 2.15 ± 0.08 |
| VRR_P_J | 27267.0 ± 102.5 | 13665.6 ± 83.3 | 10032.8 ± 136.2 | 7853.9 ± 90.3 | 8074.7 ± 414.6 | 2.00 ± 0.01 | 2.72 ± 0.04 | 3.47 ± 0.04 | 3.38 ± 0.17 |
| VRR_S_K | 9002.7 ± 273.6 | 8931.9 ± 48.6 | 4824.1 ± 61.2 | 4159.8 ± 75.6 | 4162.6 ± 11.8 | 1.01 ± 0.03 | 1.87 ± 0.06 | 2.16 ± 0.08 | 2.16 ± 0.07 |
| VRR_P_S_SAMECENTER | 91.4 ± 0.3 | 93.5 ± 2.2 | 91.3 ± 0.5 | 91.2 ± 0.5 | 92.7 ± 0.7 | 0.98 ± 0.02 | 1.00 ± 0.01 | 1.00 ± 0.01 | 0.99 ± 0.01 |
| VRR_S_P_SAMECENTER | 91.2 ± 1.7 | 89.9 ± 1.6 | 90.3 ± 1.7 | 89.8 ± 2.3 | 90.4 ± 2.5 | 1.01 ± 0.03 | 1.01 ± 0.03 | 1.02 ± 0.03 | 1.01 ± 0.03 |
| VRR_D_S_SAMECENTER | 129.8 ± 13.8 | 128.3 ± 13.4 | 130.1 ± 11.5 | 127.4 ± 14.0 | 134.0 ± 12.7 | 1.01 ± 0.15 | 1.00 ± 0.14 | 1.02 ± 0.16 | 0.97 ± 0.14 |
| VRR_P_P_SAMECENTER | 150.9 ± 12.7 | 157.8 ± 8.1 | 153.7 ± 11.9 | 153.1 ± 11.6 | 149.0 ± 14.3 | 0.96 ± 0.09 | 0.98 ± 0.11 | 0.99 ± 0.11 | 1.01 ± 0.13 |
| VRR_S_D_SAMECENTER | 145.3 ± 2.1 | 144.5 ± 2.7 | 142.9 ± 1.1 | 143.4 ± 1.3 | 144.7 ± 0.5 | 1.01 ± 0.02 | 1.02 ± 0.02 | 1.01 ± 0.02 | 1.00 ± 0.01 |
| VRR_D_P_SAMECENTER | 274.0 ± 3.3 | 290.4 ± 21.9 | 299.0 ± 14.9 | 292.4 ± 9.9 | 316.5 ± 17.8 | 0.94 ± 0.07 | 0.92 ± 0.05 | 0.94 ± 0.03 | 0.87 ± 0.05 |
| VRR_F_S_SAMECENTER | 223.1 ± 17.6 | 228.4 ± 13.2 | 222.6 ± 23.4 | 220.2 ± 21.5 | 209.6 ± 27.5 | 0.98 ± 0.10 | 1.00 ± 0.13 | 1.01 ± 0.13 | 1.06 ± 0.16 |
| VRR_P_D_SAMECENTER | 277.3 ± 47.5 | 276.1 ± 33.6 | 300.4 ± 37.8 | 299.6 ± 38.2 | 308.4 ± 37.7 | 1.00 ± 0.21 | 0.92 ± 0.20 | 0.93 ± 0.20 | 0.90 ± 0.19 |
| VRR_S_F_SAMECENTER | 206.9 ± 10.2 | 198.4 ± 15.0 | 193.2 ± 20.1 | 191.7 ± 18.1 | 186.4 ± 17.7 | 1.04 ± 0.09 | 1.07 ± 0.12 | 1.08 ± 0.12 | 1.11 ± 0.12 |
| VRR_D_D_SAMECENTER | 703.1 ± 28.0 | 662.6 ± 20.7 | 675.6 ± 19.8 | 661.2 ± 18.3 | 686.4 ± 24.0 | 1.06 ± 0.05 | 1.04 ± 0.05 | 1.06 ± 0.05 | 1.02 ± 0.05 |
| VRR_F_P_SAMECENTER | 543.3 ± 46.4 | 536.8 ± 22.6 | 531.0 ± 28.3 | 512.5 ± 24.8 | 520.3 ± 41.2 | 1.01 ± 0.10 | 1.02 ± 0.10 | 1.06 ± 0.10 | 1.04 ± 0.12 |
| VRR_G_S_SAMECENTER | 276.9 ± 32.6 | 265.0 ± 26.1 | 267.4 ± 25.7 | 263.6 ± 22.5 | 255.1 ± 20.1 | 1.04 ± 0.16 | 1.04 ± 0.16 | 1.05 ± 0.15 | 1.09 ± 0.15 |
| VRR_P_F_SAMECENTER | 533.7 ± 11.7 | 537.4 ± 25.8 | 520.6 ± 9.6 | 513.6 ± 10.5 | 505.9 ± 10.1 | 0.99 ± 0.05 | 1.03 ± 0.03 | 1.04 ± 0.03 | 1.05 ± 0.03 |
| VRR_S_G_SAMECENTER | 293.4 ± 29.0 | 273.7 ± 26.5 | 271.7 ± 23.2 | 268.8 ± 21.1 | 260.3 ± 18.3 | 1.07 ± 0.15 | 1.08 ± 0.14 | 1.09 ± 0.14 | 1.13 ± 0.14 |
| VRR_D_F_SAMECENTER | 1905.8 ± 20.1 | 1924.4 ± 6.3 | 1914.7 ± 28.3 | 1915.6 ± 22.7 | 1909.1 ± 15.5 | 0.99 ± 0.01 | 1.00 ± 0.02 | 0.99 ± 0.02 | 1.00 ± 0.01 |
| VRR_F_D_SAMECENTER | 1879.6 ± 33.1 | 1916.8 ± 32.1 | 1892.6 ± 25.4 | 1883.7 ± 22.6 | 1882.5 ± 9.0 | 0.98 ± 0.02 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.00 ± 0.02 |
| VRR_G_P_SAMECENTER | 1048.8 ± 53.0 | 1045.1 ± 56.4 | 1057.0 ± 49.7 | 1031.8 ± 72.0 | 1012.2 ± 43.8 | 1.00 ± 0.07 | 0.99 ± 0.07 | 1.02 ± 0.09 | 1.04 ± 0.07 |
| VRR_H_S_SAMECENTER | 485.6 ± 49.7 | 460.2 ± 38.7 | 460.3 ± 31.8 | 453.9 ± 45.8 | 448.9 ± 43.2 | 1.06 ± 0.14 | 1.06 ± 0.13 | 1.07 ± 0.15 | 1.08 ± 0.15 |
| VRR_P_G_SAMECENTER | 973.3 ± 33.7 | 997.1 ± 45.1 | 975.5 ± 51.8 | 969.4 ± 44.2 | 950.7 ± 37.7 | 0.98 ± 0.06 | 1.00 ± 0.06 | 1.00 ± 0.06 | 1.02 ± 0.05 |
| VRR_S_H_SAMECENTER | 461.6 ± 67.2 | 454.1 ± 54.5 | 452.4 ± 56.0 | 449.8 ± 58.9 | 441.9 ± 53.5 | 1.02 ± 0.19 | 1.02 ± 0.19 | 1.03 ± 0.20 | 1.04 ± 0.20 |
| VRR_D_G_SAMECENTER | 4236.0 ± 126.7 | 4198.2 ± 98.8 | 4264.5 ± 32.6 | 4238.1 ± 38.6 | 4381.3 ± 45.9 | 1.01 ± 0.04 | 0.99 ± 0.03 | 1.00 ± 0.03 | 0.97 ± 0.03 |
| VRR_F_F_SAMECENTER | 5025.5 ± 149.7 | 5167.1 ± 115.4 | 5103.4 ± 47.3 | 5061.6 ± 29.6 | 5203.3 ± 23.4 | 0.97 ± 0.04 | 0.98 ± 0.03 | 0.99 ± 0.03 | 0.97 ± 0.03 |
| VRR_G_D_SAMECENTER | 4285.0 ± 24.3 | 4255.5 ± 69.0 | 4299.6 ± 34.8 | 4324.9 ± 48.8 | 4412.5 ± 20.0 | 1.01 ± 0.02 | 1.00 ± 0.01 | 0.99 ± 0.01 | 0.97 ± 0.01 |
| VRR_H_P_SAMECENTER | 2292.0 ± 24.0 | 2358.4 ± 75.0 | 2307.9 ± 33.7 | 2297.6 ± 7.2 | 2326.4 ± 32.4 | 0.97 ± 0.03 | 0.99 ± 0.02 | 1.00 ± 0.01 | 0.99 ± 0.02 |
| VRR_I_S_SAMECENTER | 793.8 ± 22.4 | 830.6 ± 57.9 | 792.0 ± 19.9 | 784.8 ± 13.9 | 784.0 ± 14.8 | 0.96 ± 0.07 | 1.00 ± 0.04 | 1.01 ± 0.03 | 1.01 ± 0.03 |
| VRR_P_H_SAMECENTER | 2251.3 ± 1.7 | 2323.9 ± 32.1 | 2302.5 ± 26.6 | 2292.8 ± 9.9 | 2307.0 ± 21.6 | 0.97 ± 0.01 | 0.98 ± 0.01 | 0.98 ± 0.00 | 0.98 ± 0.01 |
| VRR_S_I_SAMECENTER | 807.8 ± 54.5 | 802.9 ± 38.9 | 796.5 ± 51.1 | 786.7 ± 66.5 | 798.0 ± 54.8 | 1.01 ± 0.08 | 1.01 ± 0.09 | 1.03 ± 0.11 | 1.01 ± 0.10 |
| VRR_D_H_SAMECENTER | 6938.7 ± 75.3 | 7088.8 ± 104.0 | 7209.2 ± 96.8 | 7175.6 ± 113.0 | 7293.3 ± 62.1 | 0.98 ± 0.02 | 0.96 ± 0.02 | 0.97 ± 0.02 | 0.95 ± 0.01 |
| VRR_F_G_SAMECENTER | 9060.3 ± 231.8 | 9149.6 ± 263.3 | 9348.2 ± 65.3 | 9277.6 ± 167.0 | 9276.9 ± 185.3 | 0.99 ± 0.04 | 0.97 ± 0.03 | 0.98 ± 0.03 | 0.98 ± 0.03 |
| VRR_G_F_SAMECENTER | 8958.7 ± 129.8 | 9215.5 ± 134.5 | 9258.0 ± 224.3 | 9207.7 ± 237.9 | 9186.1 ± 178.6 | 0.97 ± 0.02 | 0.97 ± 0.03 | 0.97 ± 0.03 | 0.98 ± 0.02 |
| VRR_H_D_SAMECENTER | 6840.5 ± 270.9 | 7034.5 ± 211.6 | 7259.7 ± 289.3 | 7220.9 ± 272.4 | 7297.6 ± 224.8 | 0.97 ± 0.05 | 0.94 ± 0.05 | 0.95 ± 0.05 | 0.94 ± 0.05 |
| VRR_I_P_SAMECENTER | 3940.0 ± 43.1 | 4098.9 ± 108.2 | 4097.6 ± 134.3 | 3976.4 ± 27.1 | 3985.6 ± 13.7 | 0.96 ± 0.03 | 0.96 ± 0.03 | 0.99 ± 0.01 | 0.99 ± 0.01 |
| VRR_J_S_SAMECENTER | 1763.6 ± 36.3 | 1823.4 ± 34.0 | 1838.3 ± 43.7 | 1826.7 ± 78.0 | 1749.1 ± 58.5 | 0.97 ± 0.03 | 0.96 ± 0.03 | 0.97 ± 0.05 | 1.01 ± 0.04 |
| VRR_P_I_SAMECENTER | 3976.9 ± 57.6 | 3943.4 ± 61.5 | 4116.8 ± 213.8 | 4026.1 ± 79.7 | 4003.7 ± 7.0 | 1.01 ± 0.02 | 0.97 ± 0.05 | 0.99 ± 0.02 | 0.99 ± 0.01 |
| VRR_S_J_SAMECENTER | 1758.8 ± 131.1 | 1822.5 ± 117.3 | 1806.8 ± 135.5 | 1809.5 ± 160.6 | 1739.7 ± 137.2 | 0.97 ± 0.10 | 0.97 ± 0.10 | 0.97 ± 0.11 | 1.01 ± 0.11 |
| VRR_D_I_SAMECENTER | 11598.4 ± 206.7 | 11502.1 ± 149.6 | 11991.6 ± 759.7 | 11731.0 ± 383.1 | 11561.3 ± 157.6 | 1.01 ± 0.02 | 0.97 ± 0.06 | 0.99 ± 0.04 | 1.00 ± 0.02 |
| VRR_F_H_SAMECENTER | 15500.2 ± 302.8 | 15560.5 ± 207.7 | 15335.1 ± 308.0 | 15286.2 ± 236.7 | 15744.5 ± 704.8 | 1.00 ± 0.02 | 1.01 ± 0.03 | 1.01 ± 0.03 | 0.98 ± 0.05 |
| VRR_G_G_SAMECENTER | 16648.5 ± 298.5 | 17140.4 ± 227.3 | 16686.9 ± 318.6 | 16691.0 ± 328.0 | 16657.8 ± 334.4 | 0.97 ± 0.02 | 1.00 ± 0.03 | 1.00 ± 0.03 | 1.00 ± 0.03 |
| VRR_H_F_SAMECENTER | 15035.1 ± 458.2 | 15218.7 ± 179.2 | 15145.1 ± 304.6 | 15154.4 ± 266.3 | 15289.5 ± 324.0 | 0.99 ± 0.03 | 0.99 ± 0.04 | 0.99 ± 0.03 | 0.98 ± 0.04 |
| VRR_I_D_SAMECENTER | 11834.6 ± 283.8 | 12119.7 ± 272.3 | 12204.4 ± 309.0 | 12151.3 ± 243.4 | 12130.6 ± 266.0 | 0.98 ± 0.03 | 0.97 ± 0.03 | 0.97 ± 0.03 | 0.98 ± 0.03 |
| VRR_J_P_SAMECENTER | 6888.3 ± 73.5 | 6883.8 ± 101.2 | 6894.9 ± 95.5 | 6861.7 ± 63.1 | 6890.5 ± 97.4 | 1.00 ± 0.02 | 1.00 ± 0.02 | 1.00 ± 0.01 | 1.00 ± 0.02 |
| VRR_K_S_SAMECENTER | 3020.8 ± 67.9 | 3003.9 ± 82.5 | 2440.0 ± 82.7 | 2114.4 ± 68.4 | 2121.6 ± 71.2 | 1.01 ± 0.04 | 1.24 ± 0.05 | 1.43 ± 0.06 | 1.42 ± 0.06 |
| VRR_P_J_SAMECENTER | 6818.5 ± 119.3 | 7030.5 ± 320.6 | 6965.2 ± 205.8 | 6824.5 ± 161.9 | 6848.4 ± 98.0 | 0.97 ± 0.05 | 0.98 ± 0.03 | 1.00 ± 0.03 | 1.00 ± 0.02 |
| VRR_S_K_SAMECENTER | 3053.3 ± 66.3 | 3089.4 ± 48.5 | 2543.8 ± 51.7 | 2175.8 ± 63.4 | 2185.6 ± 110.4 | 0.99 ± 0.03 | 1.20 ± 0.04 | 1.40 ± 0.05 | 1.40 ± 0.08 |

### Per kernel: double, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 2234.3 ± 83.5 | 2362.4 ± 169.3 | 2105.3 ± 264.1 | 2056.1 ± 105.1 | 2046.6 ± 89.6 | 0.95 ± 0.08 | 1.06 ± 0.14 | 1.09 ± 0.07 | 1.09 ± 0.06 |
| HRR_D_P | 3777.8 ± 388.4 | 3801.4 ± 254.0 | 3684.8 ± 262.0 | 3582.1 ± 398.1 | 3106.2 ± 222.6 | 0.99 ± 0.12 | 1.03 ± 0.13 | 1.05 ± 0.16 | 1.22 ± 0.15 |
| HRR_P_D | 3404.2 ± 308.3 | 3421.5 ± 283.5 | 3279.4 ± 415.1 | 3152.4 ± 467.2 | 3018.7 ± 26.8 | 0.99 ± 0.12 | 1.04 ± 0.16 | 1.08 ± 0.19 | 1.13 ± 0.10 |
| HRR_D_D | 9572.7 ± 515.9 | 7591.0 ± 320.5 | 6801.2 ± 175.2 | 6227.9 ± 529.5 | 5633.0 ± 185.4 | 1.26 ± 0.09 | 1.41 ± 0.08 | 1.54 ± 0.15 | 1.70 ± 0.11 |
| HRR_F_P | 6542.1 ± 264.9 | 6453.9 ± 72.6 | 5800.0 ± 300.3 | 5113.8 ± 354.6 | 4756.2 ± 71.0 | 1.01 ± 0.04 | 1.13 ± 0.07 | 1.28 ± 0.10 | 1.38 ± 0.06 |
| HRR_P_F | 6741.0 ± 572.8 | 6011.7 ± 84.4 | 5764.8 ± 231.0 | 4857.2 ± 226.1 | 4532.8 ± 24.1 | 1.12 ± 0.10 | 1.17 ± 0.11 | 1.39 ± 0.13 | 1.49 ± 0.13 |
| HRR_D_F | 21238.9 ± 2480.1 | 22563.4 ± 1680.1 | 15517.0 ± 1003.1 | 13776.2 ± 935.2 | 8885.7 ± 135.9 | 0.94 ± 0.13 | 1.37 ± 0.18 | 1.54 ± 0.21 | 2.39 ± 0.28 |
| HRR_F_D | 20996.0 ± 727.1 | 22054.0 ± 1629.1 | 17994.6 ± 1624.8 | 13423.3 ± 202.7 | 8791.8 ± 85.6 | 0.95 ± 0.08 | 1.17 ± 0.11 | 1.56 ± 0.06 | 2.39 ± 0.09 |
| HRR_G_P | 14953.0 ± 136.0 | 12888.7 ± 155.4 | 11189.4 ± 372.6 | 9801.8 ± 564.4 | 7774.0 ± 185.6 | 1.16 ± 0.02 | 1.34 ± 0.05 | 1.53 ± 0.09 | 1.92 ± 0.05 |
| HRR_P_G | 14776.9 ± 199.3 | 15455.6 ± 187.9 | 11387.9 ± 351.3 | 10008.2 ± 1055.0 | 8068.4 ± 231.8 | 0.96 ± 0.02 | 1.30 ± 0.04 | 1.48 ± 0.16 | 1.83 ± 0.06 |
| HRR_D_G | 33641.8 ± 858.0 | 33346.5 ± 728.9 | 30405.1 ± 670.2 | 27171.6 ± 628.0 | 15195.1 ± 164.1 | 1.01 ± 0.03 | 1.11 ± 0.04 | 1.24 ± 0.04 | 2.21 ± 0.06 |
| HRR_F_F | 36834.9 ± 644.8 | 39924.7 ± 825.6 | 33834.3 ± 650.3 | 28322.1 ± 825.0 | 19790.7 ± 1413.6 | 0.92 ± 0.02 | 1.09 ± 0.03 | 1.30 ± 0.04 | 1.86 ± 0.14 |
| HRR_G_D | 33000.5 ± 1321.6 | 35640.4 ± 692.0 | 28577.0 ± 1602.6 | 25485.0 ± 711.8 | 15457.4 ± 242.8 | 0.93 ± 0.04 | 1.15 ± 0.08 | 1.29 ± 0.06 | 2.13 ± 0.09 |
| HRR_H_P | 31965.6 ± 1496.4 | 31262.4 ± 1460.5 | 23885.5 ± 779.3 | 22248.5 ± 552.3 | 12766.8 ± 161.5 | 1.02 ± 0.07 | 1.34 ± 0.08 | 1.44 ± 0.08 | 2.50 ± 0.12 |
| HRR_P_H | 31790.7 ± 1487.6 | 31145.1 ± 1355.4 | 25382.3 ± 1500.9 | 21446.0 ± 2532.2 | 13204.0 ± 190.9 | 1.02 ± 0.07 | 1.25 ± 0.09 | 1.48 ± 0.19 | 2.41 ± 0.12 |
| HRR_D_H | 51135.0 ± 1860.8 | 57307.8 ± 4352.1 | 47153.6 ± 1191.5 | 42514.6 ± 663.2 | 26768.6 ± 1428.4 | 0.89 ± 0.08 | 1.08 ± 0.05 | 1.20 ± 0.05 | 1.91 ± 0.12 |
| HRR_F_G | 65543.0 ± 611.3 | 63993.4 ± 1559.1 | 56628.3 ± 1448.2 | 47984.9 ± 163.5 | 28411.6 ± 382.3 | 1.02 ± 0.03 | 1.16 ± 0.03 | 1.37 ± 0.01 | 2.31 ± 0.04 |
| HRR_G_F | 66642.8 ± 594.3 | 64333.3 ± 1346.0 | 55781.4 ± 1274.4 | 49052.1 ± 587.1 | 28571.5 ± 1548.2 | 1.04 ± 0.02 | 1.19 ± 0.03 | 1.36 ± 0.02 | 2.33 ± 0.13 |
| HRR_H_D | 52084.5 ± 1577.7 | 54648.8 ± 713.1 | 47705.6 ± 688.2 | 43391.1 ± 352.8 | 25216.7 ± 90.2 | 0.95 ± 0.03 | 1.09 ± 0.04 | 1.20 ± 0.04 | 2.07 ± 0.06 |
| HRR_I_P | 44456.3 ± 922.3 | 47438.4 ± 282.5 | 36527.5 ± 895.7 | 31978.0 ± 945.3 | 21155.3 ± 332.2 | 0.94 ± 0.02 | 1.22 ± 0.04 | 1.39 ± 0.05 | 2.10 ± 0.05 |
| HRR_P_I | 44706.2 ± 630.6 | 46305.9 ± 491.4 | 36069.9 ± 1537.2 | 33001.9 ± 367.7 | 20625.6 ± 469.2 | 0.97 ± 0.02 | 1.24 ± 0.06 | 1.35 ± 0.02 | 2.17 ± 0.06 |
| HRR_D_I | 87014.6 ± 975.2 | 83990.8 ± 799.4 | 67722.9 ± 612.1 | 57390.2 ± 609.5 | 38455.1 ± 901.1 | 1.04 ± 0.02 | 1.28 ± 0.02 | 1.52 ± 0.02 | 2.26 ± 0.06 |
| HRR_F_H | 99868.4 ± 2423.3 | 98146.9 ± 2400.2 | 82472.7 ± 1727.7 | 68456.9 ± 68.6 | 39377.7 ± 3962.4 | 1.02 ± 0.04 | 1.21 ± 0.04 | 1.46 ± 0.04 | 2.54 ± 0.26 |
| HRR_G_G | 106383.6 ± 939.7 | 108288.0 ± 772.2 | 91763.4 ± 1494.6 | 72733.8 ± 666.0 | 41284.1 ± 1028.7 | 0.98 ± 0.01 | 1.16 ± 0.02 | 1.46 ± 0.02 | 2.58 ± 0.07 |
| HRR_H_F | 98597.3 ± 487.6 | 100504.2 ± 5936.4 | 81001.6 ± 343.9 | 68915.4 ± 1006.1 | 41386.8 ± 3597.3 | 0.98 ± 0.06 | 1.22 ± 0.01 | 1.43 ± 0.02 | 2.38 ± 0.21 |
| HRR_I_D | 85891.1 ± 305.9 | 83106.0 ± 258.1 | 67085.6 ± 469.4 | 57119.3 ± 817.0 | 39592.8 ± 869.0 | 1.03 ± 0.00 | 1.28 ± 0.01 | 1.50 ± 0.02 | 2.17 ± 0.05 |
| HRR_J_P | 67973.2 ± 394.6 | 68924.5 ± 719.5 | 50521.1 ± 504.7 | 45799.4 ± 946.4 | 32036.9 ± 906.0 | 0.99 ± 0.01 | 1.35 ± 0.02 | 1.48 ± 0.03 | 2.12 ± 0.06 |
| HRR_P_J | 68446.3 ± 1032.7 | 70364.6 ± 1326.4 | 51555.7 ± 587.2 | 46061.0 ± 391.6 | 31764.2 ± 2415.1 | 0.97 ± 0.02 | 1.33 ± 0.03 | 1.49 ± 0.03 | 2.15 ± 0.17 |
| HRR_P_P_SAMECENTER | 1723.6 ± 115.5 | 1800.9 ± 83.1 | 1658.1 ± 64.6 | 1693.9 ± 133.9 | 1680.2 ± 14.0 | 0.96 ± 0.08 | 1.04 ± 0.08 | 1.02 ± 0.11 | 1.03 ± 0.07 |
| HRR_D_P_SAMECENTER | 2768.3 ± 169.1 | 2763.9 ± 118.7 | 2744.1 ± 175.9 | 2717.4 ± 194.8 | 2466.3 ± 65.5 | 1.00 ± 0.07 | 1.01 ± 0.09 | 1.02 ± 0.10 | 1.12 ± 0.07 |
| HRR_P_D_SAMECENTER | 2726.1 ± 156.2 | 2789.5 ± 32.2 | 2781.2 ± 98.5 | 2786.1 ± 34.2 | 2388.4 ± 43.7 | 0.98 ± 0.06 | 0.98 ± 0.07 | 0.98 ± 0.06 | 1.14 ± 0.07 |
| HRR_D_D_SAMECENTER | 3515.3 ± 80.5 | 3712.7 ± 41.0 | 3527.6 ± 35.1 | 3556.5 ± 96.8 | 3155.6 ± 97.1 | 0.95 ± 0.02 | 1.00 ± 0.02 | 0.99 ± 0.04 | 1.11 ± 0.04 |
| HRR_F_P_SAMECENTER | 3549.9 ± 129.2 | 3716.2 ± 117.4 | 3629.4 ± 203.1 | 3650.2 ± 173.8 | 2890.9 ± 123.3 | 0.96 ± 0.05 | 0.98 ± 0.07 | 0.97 ± 0.06 | 1.23 ± 0.07 |
| HRR_P_F_SAMECENTER | 3513.7 ± 6.6 | 3586.4 ± 69.6 | 3593.2 ± 106.4 | 3567.8 ± 128.8 | 2842.9 ± 69.5 | 0.98 ± 0.02 | 0.98 ± 0.03 | 0.98 ± 0.04 | 1.24 ± 0.03 |
| HRR_D_F_SAMECENTER | 5821.2 ± 195.5 | 5824.5 ± 192.9 | 5961.5 ± 192.0 | 5937.7 ± 147.9 | 4931.4 ± 17.2 | 1.00 ± 0.05 | 0.98 ± 0.05 | 0.98 ± 0.04 | 1.18 ± 0.04 |
| HRR_F_D_SAMECENTER | 5354.2 ± 321.4 | 5374.5 ± 330.3 | 5564.0 ± 403.4 | 5606.8 ± 331.4 | 4981.6 ± 62.7 | 1.00 ± 0.09 | 0.96 ± 0.09 | 0.95 ± 0.08 | 1.07 ± 0.07 |
| HRR_G_P_SAMECENTER | 4989.3 ± 186.9 | 4990.3 ± 249.3 | 4952.6 ± 265.9 | 4920.1 ± 194.8 | 4508.1 ± 90.4 | 1.00 ± 0.06 | 1.01 ± 0.07 | 1.01 ± 0.06 | 1.11 ± 0.05 |
| HRR_P_G_SAMECENTER | 5102.9 ± 207.1 | 5335.0 ± 298.3 | 5280.7 ± 204.1 | 5204.2 ± 153.6 | 4494.0 ± 168.6 | 0.96 ± 0.07 | 0.97 ± 0.05 | 0.98 ± 0.05 | 1.14 ± 0.06 |
| HRR_D_G_SAMECENTER | 9906.0 ± 344.7 | 8916.3 ± 189.0 | 9870.0 ± 1022.8 | 9073.5 ± 383.7 | 7542.6 ± 204.4 | 1.11 ± 0.05 | 1.00 ± 0.11 | 1.09 ± 0.06 | 1.31 ± 0.06 |
| HRR_F_F_SAMECENTER | 9553.6 ± 149.7 | 9586.9 ± 179.7 | 9900.2 ± 237.1 | 9963.0 ± 285.9 | 7870.1 ± 292.2 | 1.00 ± 0.02 | 0.96 ± 0.03 | 0.96 ± 0.03 | 1.21 ± 0.05 |
| HRR_G_D_SAMECENTER | 10014.4 ± 146.1 | 8758.8 ± 247.0 | 9575.2 ± 339.6 | 9483.5 ± 200.0 | 7708.2 ± 171.1 | 1.14 ± 0.04 | 1.05 ± 0.04 | 1.06 ± 0.03 | 1.30 ± 0.03 |
| HRR_H_P_SAMECENTER | 8560.5 ± 76.3 | 8464.1 ± 814.8 | 8643.8 ± 215.8 | 8708.4 ± 209.1 | 6895.7 ± 322.2 | 1.01 ± 0.10 | 0.99 ± 0.03 | 0.98 ± 0.03 | 1.24 ± 0.06 |
| HRR_P_H_SAMECENTER | 8553.3 ± 205.5 | 7917.8 ± 146.1 | 8408.4 ± 206.7 | 8325.6 ± 78.5 | 6881.2 ± 102.5 | 1.08 ± 0.03 | 1.02 ± 0.03 | 1.03 ± 0.03 | 1.24 ± 0.04 |
| HRR_D_H_SAMECENTER | 16712.5 ± 383.0 | 14231.0 ± 47.5 | 15709.3 ± 558.4 | 15077.9 ± 991.8 | 12197.3 ± 657.7 | 1.17 ± 0.03 | 1.06 ± 0.04 | 1.11 ± 0.08 | 1.37 ± 0.08 |
| HRR_F_G_SAMECENTER | 16638.0 ± 481.2 | 17270.7 ± 703.2 | 15276.2 ± 1034.0 | 16235.4 ± 1708.3 | 13157.3 ± 322.0 | 0.96 ± 0.05 | 1.09 ± 0.08 | 1.02 ± 0.11 | 1.26 ± 0.05 |
| HRR_G_F_SAMECENTER | 16634.6 ± 949.8 | 17126.5 ± 282.0 | 14598.8 ± 962.8 | 16316.1 ± 425.4 | 13551.5 ± 1059.0 | 0.97 ± 0.06 | 1.14 ± 0.10 | 1.02 ± 0.06 | 1.23 ± 0.12 |
| HRR_H_D_SAMECENTER | 16514.1 ± 503.1 | 16302.2 ± 743.7 | 15977.7 ± 470.8 | 15240.7 ± 542.4 | 12075.4 ± 192.1 | 1.01 ± 0.06 | 1.03 ± 0.04 | 1.08 ± 0.05 | 1.37 ± 0.05 |
| HRR_I_P_SAMECENTER | 14064.0 ± 579.1 | 13559.0 ± 649.8 | 14763.4 ± 853.2 | 14159.2 ± 987.4 | 10321.8 ± 255.6 | 1.04 ± 0.07 | 0.95 ± 0.07 | 0.99 ± 0.08 | 1.36 ± 0.07 |
| HRR_P_I_SAMECENTER | 14397.6 ± 419.0 | 14200.8 ± 441.9 | 14572.5 ± 185.7 | 14042.2 ± 294.6 | 10394.7 ± 253.6 | 1.01 ± 0.04 | 0.99 ± 0.03 | 1.03 ± 0.04 | 1.39 ± 0.05 |
| HRR_D_I_SAMECENTER | 26804.3 ± 565.5 | 31669.2 ± 404.3 | 25364.1 ± 1038.6 | 23778.8 ± 653.7 | 17972.3 ± 154.0 | 0.85 ± 0.02 | 1.06 ± 0.05 | 1.13 ± 0.04 | 1.49 ± 0.03 |
| HRR_F_H_SAMECENTER | 27306.3 ± 297.3 | 33680.0 ± 1691.3 | 25199.5 ± 603.7 | 25255.9 ± 552.6 | 19185.4 ± 152.0 | 0.81 ± 0.04 | 1.08 ± 0.03 | 1.08 ± 0.03 | 1.42 ± 0.02 |
| HRR_G_G_SAMECENTER | 29218.4 ± 318.2 | 33421.9 ± 735.5 | 31208.2 ± 25.2 | 27750.1 ± 696.7 | 21326.4 ± 1341.2 | 0.87 ± 0.02 | 0.94 ± 0.01 | 1.05 ± 0.03 | 1.37 ± 0.09 |
| HRR_H_F_SAMECENTER | 28085.0 ± 389.4 | 31915.3 ± 1031.9 | 24877.2 ± 1240.4 | 26367.1 ± 328.1 | 20612.8 ± 1828.7 | 0.88 ± 0.03 | 1.13 ± 0.06 | 1.07 ± 0.02 | 1.36 ± 0.12 |
| HRR_I_D_SAMECENTER | 26647.2 ± 535.7 | 31567.3 ± 219.0 | 25353.9 ± 1277.8 | 24370.5 ± 921.2 | 18175.7 ± 357.2 | 0.84 ± 0.02 | 1.05 ± 0.06 | 1.09 ± 0.05 | 1.47 ± 0.04 |
| HRR_J_P_SAMECENTER | 23660.1 ± 619.8 | 27976.0 ± 1387.6 | 21770.9 ± 981.1 | 22974.1 ± 644.8 | 15332.8 ± 463.4 | 0.85 ± 0.05 | 1.09 ± 0.06 | 1.03 ± 0.04 | 1.54 ± 0.06 |
| HRR_P_J_SAMECENTER | 23218.6 ± 427.6 | 28724.4 ± 1197.4 | 21289.9 ± 1019.2 | 21579.3 ± 548.0 | 15516.6 ± 522.6 | 0.81 ± 0.04 | 1.09 ± 0.06 | 1.08 ± 0.03 | 1.50 ± 0.06 |
| VRR_P_S | 1060.1 ± 75.8 | 1071.8 ± 30.0 | 1051.4 ± 25.7 | 989.4 ± 9.2 | 995.7 ± 3.3 | 0.99 ± 0.08 | 1.01 ± 0.08 | 1.07 ± 0.08 | 1.06 ± 0.08 |
| VRR_S_P | 1052.4 ± 90.4 | 1112.7 ± 65.9 | 1126.9 ± 53.9 | 1103.0 ± 84.8 | 992.5 ± 2.2 | 0.95 ± 0.10 | 0.93 ± 0.09 | 0.95 ± 0.11 | 1.06 ± 0.09 |
| VRR_D_S | 1874.0 ± 457.3 | 1551.7 ± 139.9 | 1821.7 ± 301.4 | 1584.2 ± 101.0 | 1585.6 ± 139.0 | 1.21 ± 0.31 | 1.03 ± 0.30 | 1.18 ± 0.30 | 1.18 ± 0.31 |
| VRR_P_P | 2304.7 ± 27.1 | 1792.5 ± 138.2 | 2155.5 ± 82.0 | 1771.2 ± 90.2 | 1799.6 ± 126.0 | 1.29 ± 0.10 | 1.07 ± 0.04 | 1.30 ± 0.07 | 1.28 ± 0.09 |
| VRR_S_D | 1815.2 ± 505.7 | 1510.6 ± 65.2 | 1461.3 ± 43.6 | 1500.7 ± 28.8 | 1540.8 ± 9.9 | 1.20 ± 0.34 | 1.24 ± 0.35 | 1.21 ± 0.34 | 1.18 ± 0.33 |
| VRR_D_P | 3826.4 ± 567.3 | 3488.1 ± 635.7 | 3332.8 ± 561.8 | 3031.0 ± 423.1 | 3134.8 ± 228.1 | 1.10 ± 0.26 | 1.15 ± 0.26 | 1.26 ± 0.26 | 1.22 ± 0.20 |
| VRR_F_S | 2742.5 ± 389.9 | 2548.8 ± 176.1 | 2171.3 ± 103.6 | 2144.0 ± 110.4 | 2189.9 ± 147.6 | 1.08 ± 0.17 | 1.26 ± 0.19 | 1.28 ± 0.19 | 1.25 ± 0.20 |
| VRR_P_D | 3792.8 ± 583.8 | 3527.7 ± 305.1 | 3331.9 ± 417.5 | 2931.2 ± 228.5 | 2964.0 ± 49.0 | 1.08 ± 0.19 | 1.14 ± 0.23 | 1.29 ± 0.22 | 1.28 ± 0.20 |
| VRR_S_F | 2712.6 ± 284.3 | 2528.8 ± 259.6 | 2387.8 ± 423.4 | 2172.0 ± 238.7 | 2155.1 ± 215.7 | 1.07 ± 0.16 | 1.14 ± 0.23 | 1.25 ± 0.19 | 1.26 ± 0.18 |
| VRR_D_D | 14514.7 ± 202.2 | 11607.9 ± 338.9 | 9727.5 ± 134.0 | 8277.6 ± 574.4 | 6400.2 ± 48.7 | 1.25 ± 0.04 | 1.49 ± 0.03 | 1.75 ± 0.12 | 2.27 ± 0.04 |
| VRR_F_P | 12299.8 ± 1381.0 | 7512.3 ± 464.0 | 5679.6 ± 793.4 | 5234.9 ± 148.7 | 5126.0 ± 309.1 | 1.64 ± 0.21 | 2.17 ± 0.39 | 2.35 ± 0.27 | 2.40 ± 0.31 |
| VRR_G_S | 4573.8 ± 219.1 | 4206.9 ± 203.0 | 3509.4 ± 204.8 | 3336.1 ± 23.4 | 3379.3 ± 29.7 | 1.09 ± 0.07 | 1.30 ± 0.10 | 1.37 ± 0.07 | 1.35 ± 0.07 |
| VRR_P_F | 10948.4 ± 1310.2 | 7443.1 ± 207.9 | 6767.6 ± 88.7 | 5874.4 ± 567.1 | 5380.8 ± 124.3 | 1.47 ± 0.18 | 1.62 ± 0.19 | 1.86 ± 0.29 | 2.03 ± 0.25 |
| VRR_S_G | 4936.1 ± 583.4 | 4751.6 ± 198.7 | 3352.9 ± 87.3 | 3286.8 ± 41.0 | 3332.8 ± 68.7 | 1.04 ± 0.13 | 1.47 ± 0.18 | 1.50 ± 0.18 | 1.48 ± 0.18 |
| VRR_D_F | 37210.4 ± 838.7 | 25203.7 ± 485.3 | 24091.2 ± 1077.4 | 21233.8 ± 924.9 | 13923.1 ± 150.3 | 1.48 ± 0.04 | 1.54 ± 0.08 | 1.75 ± 0.09 | 2.67 ± 0.07 |
| VRR_F_D | 39240.6 ± 2017.6 | 26571.4 ± 2511.7 | 20964.3 ± 1057.5 | 20490.0 ± 1042.4 | 13189.8 ± 456.8 | 1.48 ± 0.16 | 1.87 ± 0.13 | 1.92 ± 0.14 | 2.98 ± 0.18 |
| VRR_G_P | 31850.1 ± 1107.8 | 17344.1 ± 479.4 | 13238.4 ± 925.3 | 12135.0 ± 733.0 | 9415.2 ± 239.6 | 1.84 ± 0.08 | 2.41 ± 0.19 | 2.62 ± 0.18 | 3.38 ± 0.15 |
| VRR_H_S | 8411.6 ± 32.3 | 9695.2 ± 20.2 | 6518.3 ± 223.1 | 6173.4 ± 256.0 | 6632.3 ± 106.0 | 0.87 ± 0.00 | 1.29 ± 0.04 | 1.36 ± 0.06 | 1.27 ± 0.02 |
| VRR_P_G | 27371.2 ± 459.7 | 19975.0 ± 406.9 | 17001.7 ± 558.2 | 13994.4 ± 1535.5 | 9799.2 ± 181.7 | 1.37 ± 0.04 | 1.61 ± 0.06 | 1.96 ± 0.22 | 2.79 ± 0.07 |
| VRR_S_H | 9423.7 ± 152.9 | 8535.7 ± 185.2 | 7146.6 ± 102.7 | 6559.7 ± 182.2 | 6259.0 ± 242.7 | 1.10 ± 0.03 | 1.32 ± 0.03 | 1.44 ± 0.05 | 1.51 ± 0.06 |
| VRR_D_G | 68061.3 ± 770.0 | 47644.9 ± 1819.9 | 42625.1 ± 336.8 | 41696.0 ± 694.0 | 35722.0 ± 2662.9 | 1.43 ± 0.06 | 1.60 ± 0.02 | 1.63 ± 0.03 | 1.91 ± 0.14 |
| VRR_F_F | 101668.3 ± 1380.6 | 61512.7 ± 1434.9 | 44037.9 ± 201.7 | 39917.7 ± 325.8 | 28822.5 ± 398.9 | 1.65 ± 0.04 | 2.31 ± 0.03 | 2.55 ± 0.04 | 3.53 ± 0.07 |
| VRR_G_D | 78256.0 ± 2935.9 | 47151.9 ± 1004.0 | 38408.0 ± 129.2 | 33607.3 ± 591.9 | 25191.1 ± 1840.0 | 1.66 ± 0.07 | 2.04 ± 0.08 | 2.33 ± 0.10 | 3.11 ± 0.26 |
| VRR_H_P | 51563.6 ± 1217.0 | 32703.2 ± 523.1 | 24705.1 ± 1324.2 | 23001.5 ± 912.6 | 15374.4 ± 574.4 | 1.58 ± 0.04 | 2.09 ± 0.12 | 2.24 ± 0.10 | 3.35 ± 0.15 |
| VRR_I_S | 18439.7 ± 1315.1 | 17309.0 ± 257.9 | 12440.1 ± 370.4 | 10085.4 ± 357.4 | 10119.0 ± 141.2 | 1.07 ± 0.08 | 1.48 ± 0.11 | 1.83 ± 0.15 | 1.82 ± 0.13 |
| VRR_P_H | 41355.6 ± 1524.5 | 32821.7 ± 1604.7 | 30802.6 ± 2487.3 | 27448.1 ± 231.4 | 17717.7 ± 653.3 | 1.26 ± 0.08 | 1.34 ± 0.12 | 1.51 ± 0.06 | 2.33 ± 0.12 |
| VRR_S_I | 17742.1 ± 315.7 | 17262.7 ± 633.9 | 11290.7 ± 182.2 | 10037.8 ± 460.4 | 10005.4 ± 34.9 | 1.03 ± 0.04 | 1.57 ± 0.04 | 1.77 ± 0.09 | 1.77 ± 0.03 |
| VRR_D_H | 144201.9 ± 2573.2 | 69943.6 ± 624.3 | 68740.2 ± 274.6 | 62998.5 ± 957.0 | 60525.9 ± 1840.3 | 2.06 ± 0.04 | 2.10 ± 0.04 | 2.29 ± 0.05 | 2.38 ± 0.08 |
| VRR_F_G | 200592.3 ± 1059.5 | 118137.2 ± 1198.3 | 75732.4 ± 710.9 | 63493.3 ± 719.8 | 42446.1 ± 1992.0 | 1.70 ± 0.02 | 2.65 ± 0.03 | 3.16 ± 0.04 | 4.73 ± 0.22 |
| VRR_G_F | 247426.6 ± 461.0 | 121138.2 ± 5207.7 | 71567.4 ± 550.6 | 54340.8 ± 403.4 | 35191.6 ± 134.6 | 2.04 ± 0.09 | 3.46 ± 0.03 | 4.55 ± 0.03 | 7.03 ± 0.03 |
| VRR_H_D | 216029.8 ± 1161.6 | 71046.9 ± 1031.2 | 58116.7 ± 1249.4 | 46284.5 ± 1399.8 | 36716.5 ± 1730.4 | 3.04 ± 0.05 | 3.72 ± 0.08 | 4.67 ± 0.14 | 5.88 ± 0.28 |
| VRR_I_P | 127561.2 ± 1691.0 | 52698.3 ± 935.5 | 40476.4 ± 634.1 | 33530.0 ± 159.9 | 25783.3 ± 2357.5 | 2.42 ± 0.05 | 3.15 ± 0.06 | 3.80 ± 0.05 | 4.95 ± 0.46 |
| VRR_J_S | 30110.1 ± 751.1 | 31408.7 ± 684.0 | 19783.4 ± 432.4 | 17230.9 ± 365.7 | 15940.8 ± 456.6 | 0.96 ± 0.03 | 1.52 ± 0.05 | 1.75 ± 0.06 | 1.89 ± 0.07 |
| VRR_P_I | 72283.2 ± 1616.2 | 51979.6 ± 903.0 | 42878.0 ± 159.0 | 39942.2 ± 1180.4 | 30262.5 ± 1265.5 | 1.39 ± 0.04 | 1.69 ± 0.04 | 1.81 ± 0.07 | 2.39 ± 0.11 |
| VRR_S_J | 31802.6 ± 1169.0 | 33101.2 ± 692.4 | 18259.5 ± 694.6 | 16826.6 ± 629.7 | 15895.4 ± 452.7 | 0.96 ± 0.04 | 1.74 ± 0.09 | 1.89 ± 0.10 | 2.00 ± 0.09 |
| VRR_D_I | 250129.8 ± 153.8 | 107804.4 ± 340.6 | 97100.8 ± 572.7 | 86430.3 ± 1740.8 | 85859.3 ± 1072.1 | 2.32 ± 0.01 | 2.58 ± 0.02 | 2.89 ± 0.06 | 2.91 ± 0.04 |
| VRR_F_H | 390682.2 ± 432.7 | 178587.4 ± 203.5 | 136286.2 ± 5613.7 | 115979.1 ± 1983.2 | 86200.7 ± 9447.9 | 2.19 ± 0.00 | 2.87 ± 0.12 | 3.37 ± 0.06 | 4.53 ± 0.50 |
| VRR_G_G | 509656.9 ± 97413.0 | 284941.4 ± 11824.5 | 132041.7 ± 2757.4 | 98380.8 ± 1223.4 | 69873.4 ± 2784.9 | 1.79 ± 0.35 | 3.86 ± 0.74 | 5.18 ± 0.99 | 7.29 ± 1.42 |
| VRR_H_F | 457922.4 ± 15734.4 | 180208.6 ± 481.0 | 114324.4 ± 3963.4 | 78182.0 ± 847.4 | 57671.0 ± 1408.9 | 2.54 ± 0.09 | 4.01 ± 0.20 | 5.86 ± 0.21 | 7.94 ± 0.33 |
| VRR_I_D | 390534.3 ± 1019.4 | 105376.8 ± 3576.7 | 84197.4 ± 1391.2 | 59699.1 ± 876.9 | 43931.3 ± 365.3 | 3.71 ± 0.13 | 4.64 ± 0.08 | 6.54 ± 0.10 | 8.89 ± 0.08 |
| VRR_J_P | 209706.4 ± 652.8 | 77351.9 ± 95.6 | 58166.8 ± 631.3 | 44590.8 ± 657.6 | 36442.2 ± 1161.3 | 2.71 ± 0.01 | 3.61 ± 0.04 | 4.70 ± 0.07 | 5.75 ± 0.18 |
| VRR_K_S | 49892.6 ± 2012.4 | 55034.0 ± 864.9 | 33003.8 ± 2040.3 | 28628.5 ± 482.8 | 22771.9 ± 303.2 | 0.91 ± 0.04 | 1.51 ± 0.11 | 1.74 ± 0.08 | 2.19 ± 0.09 |
| VRR_P_J | 144341.8 ± 1267.7 | 76729.0 ± 370.6 | 57717.3 ± 488.3 | 50537.4 ± 461.0 | 44883.9 ± 1061.2 | 1.88 ± 0.02 | 2.50 ± 0.03 | 2.86 ± 0.04 | 3.22 ± 0.08 |
| VRR_S_K | 51086.9 ± 824.9 | 55730.3 ± 1056.6 | 32878.0 ± 1067.5 | 28654.2 ± 804.3 | 22830.1 ± 827.1 | 0.92 ± 0.02 | 1.55 ± 0.06 | 1.78 ± 0.06 | 2.24 ± 0.09 |
| VRR_P_S_SAMECENTER | 930.8 ± 87.8 | 1097.4 ± 202.5 | 1014.8 ± 107.9 | 1007.6 ± 114.8 | 932.0 ± 94.0 | 0.85 ± 0.18 | 0.92 ± 0.13 | 0.92 ± 0.14 | 1.00 ± 0.14 |
| VRR_S_P_SAMECENTER | 985.8 ± 104.8 | 1012.1 ± 82.1 | 1034.9 ± 133.7 | 1001.0 ± 88.7 | 931.2 ± 118.3 | 0.97 ± 0.13 | 0.95 ± 0.16 | 0.98 ± 0.14 | 1.06 ± 0.18 |
| VRR_D_S_SAMECENTER | 1744.6 ± 103.5 | 1791.1 ± 202.6 | 1677.4 ± 126.4 | 1677.2 ± 135.5 | 1708.8 ± 88.9 | 0.97 ± 0.12 | 1.04 ± 0.10 | 1.04 ± 0.10 | 1.02 ± 0.08 |
| VRR_P_P_SAMECENTER | 2135.0 ± 26.1 | 2362.8 ± 64.2 | 2141.5 ± 166.2 | 1997.6 ± 153.4 | 2075.1 ± 119.5 | 0.90 ± 0.03 | 1.00 ± 0.08 | 1.07 ± 0.08 | 1.03 ± 0.06 |
| VRR_S_D_SAMECENTER | 1701.4 ± 76.6 | 1707.5 ± 59.4 | 1656.9 ± 75.1 | 1627.6 ± 93.6 | 1709.4 ± 82.3 | 1.00 ± 0.06 | 1.03 ± 0.07 | 1.05 ± 0.08 | 1.00 ± 0.07 |
| VRR_D_P_SAMECENTER | 3221.8 ± 224.5 | 3394.7 ± 167.2 | 3502.3 ± 250.8 | 3451.7 ± 281.9 | 3380.1 ± 374.5 | 0.95 ± 0.08 | 0.92 ± 0.09 | 0.93 ± 0.10 | 0.95 ± 0.12 |
| VRR_F_S_SAMECENTER | 2565.9 ± 117.3 | 2603.4 ± 37.6 | 2697.5 ± 56.8 | 2673.3 ± 9.9 | 2620.0 ± 88.3 | 0.99 ± 0.05 | 0.95 ± 0.05 | 0.96 ± 0.04 | 0.98 ± 0.06 |
| VRR_P_D_SAMECENTER | 3237.0 ± 539.0 | 3479.1 ± 298.2 | 3515.8 ± 295.9 | 3560.5 ± 378.0 | 3103.2 ± 775.3 | 0.93 ± 0.17 | 0.92 ± 0.17 | 0.91 ± 0.18 | 1.04 ± 0.31 |
| VRR_S_F_SAMECENTER | 2722.2 ± 125.3 | 2558.3 ± 112.5 | 2724.0 ± 64.3 | 2703.9 ± 13.3 | 2782.7 ± 143.6 | 1.06 ± 0.07 | 1.00 ± 0.05 | 1.01 ± 0.05 | 0.98 ± 0.07 |
| VRR_D_D_SAMECENTER | 6397.9 ± 260.3 | 6220.3 ± 411.5 | 6248.8 ± 427.4 | 6139.6 ± 466.5 | 4289.7 ± 245.4 | 1.03 ± 0.08 | 1.02 ± 0.08 | 1.04 ± 0.09 | 1.49 ± 0.10 |
| VRR_F_P_SAMECENTER | 5066.4 ± 440.7 | 5119.2 ± 438.8 | 5225.8 ± 517.1 | 5199.7 ± 494.0 | 3909.5 ± 111.8 | 0.99 ± 0.12 | 0.97 ± 0.13 | 0.97 ± 0.13 | 1.30 ± 0.12 |
| VRR_G_S_SAMECENTER | 3475.1 ± 353.9 | 3437.9 ± 368.5 | 3499.2 ± 369.5 | 3482.1 ± 355.6 | 3496.3 ± 336.5 | 1.01 ± 0.15 | 0.99 ± 0.15 | 1.00 ± 0.14 | 0.99 ± 0.14 |
| VRR_P_F_SAMECENTER | 5098.6 ± 159.7 | 4986.2 ± 495.5 | 4915.0 ± 311.0 | 4963.7 ± 321.2 | 3922.3 ± 9.7 | 1.02 ± 0.11 | 1.04 ± 0.07 | 1.03 ± 0.07 | 1.30 ± 0.04 |
| VRR_S_G_SAMECENTER | 3440.3 ± 341.0 | 3442.2 ± 296.2 | 3492.4 ± 311.7 | 3472.5 ± 289.0 | 3436.5 ± 341.8 | 1.00 ± 0.13 | 0.99 ± 0.13 | 0.99 ± 0.13 | 1.00 ± 0.14 |
| VRR_D_F_SAMECENTER | 17485.4 ± 958.5 | 14469.7 ± 167.1 | 16545.7 ± 845.0 | 18008.1 ± 303.3 | 6867.5 ± 407.4 | 1.21 ± 0.07 | 1.06 ± 0.08 | 0.97 ± 0.06 | 2.55 ± 0.21 |
| VRR_F_D_SAMECENTER | 15541.7 ± 316.8 | 15153.7 ± 416.2 | 17411.1 ± 253.0 | 16802.9 ± 845.0 | 6722.4 ± 335.6 | 1.03 ± 0.04 | 0.89 ± 0.02 | 0.92 ± 0.05 | 2.31 ± 0.12 |
| VRR_G_P_SAMECENTER | 9719.6 ± 122.1 | 9605.6 ± 79.6 | 10775.1 ± 183.2 | 10077.7 ± 887.6 | 5517.0 ± 426.2 | 1.01 ± 0.02 | 0.90 ± 0.02 | 0.96 ± 0.09 | 1.76 ± 0.14 |
| VRR_H_S_SAMECENTER | 4492.3 ± 52.3 | 4483.3 ± 24.1 | 4538.3 ± 159.4 | 4444.5 ± 10.9 | 4283.8 ± 120.8 | 1.00 ± 0.01 | 0.99 ± 0.04 | 1.01 ± 0.01 | 1.05 ± 0.03 |
| VRR_P_G_SAMECENTER | 8994.2 ± 476.2 | 9312.1 ± 668.4 | 8272.1 ± 781.1 | 8926.4 ± 216.6 | 5536.0 ± 482.7 | 0.97 ± 0.09 | 1.09 ± 0.12 | 1.01 ± 0.06 | 1.62 ± 0.17 |
| VRR_S_H_SAMECENTER | 4290.1 ± 511.4 | 4330.3 ± 391.3 | 4370.9 ± 325.8 | 4307.6 ± 404.3 | 4075.3 ± 155.7 | 0.99 ± 0.15 | 0.98 ± 0.14 | 1.00 ± 0.15 | 1.05 ± 0.13 |
| VRR_D_G_SAMECENTER | 32403.9 ± 265.9 | 31766.0 ± 1479.1 | 29363.2 ± 1878.2 | 29090.8 ± 2402.9 | 12817.8 ± 92.9 | 1.02 ± 0.05 | 1.10 ± 0.07 | 1.11 ± 0.09 | 2.53 ± 0.03 |
| VRR_F_F_SAMECENTER | 34799.2 ± 2435.2 | 35376.5 ± 2673.4 | 34314.7 ± 370.3 | 36127.2 ± 645.9 | 13070.5 ± 175.3 | 0.98 ± 0.10 | 1.01 ± 0.07 | 0.96 ± 0.07 | 2.66 ± 0.19 |
| VRR_G_D_SAMECENTER | 32541.6 ± 175.2 | 31174.6 ± 450.7 | 31591.5 ± 797.4 | 30877.1 ± 1262.2 | 12854.7 ± 197.1 | 1.04 ± 0.02 | 1.03 ± 0.03 | 1.05 ± 0.04 | 2.53 ± 0.04 |
| VRR_H_P_SAMECENTER | 19900.8 ± 168.0 | 19444.4 ± 1125.7 | 19660.5 ± 324.1 | 19542.6 ± 297.0 | 8484.5 ± 243.4 | 1.02 ± 0.06 | 1.01 ± 0.02 | 1.02 ± 0.02 | 2.35 ± 0.07 |
| VRR_I_S_SAMECENTER | 6632.3 ± 275.9 | 6890.6 ± 312.3 | 6758.7 ± 122.7 | 6691.2 ± 187.3 | 5629.3 ± 384.4 | 0.96 ± 0.06 | 0.98 ± 0.04 | 0.99 ± 0.05 | 1.18 ± 0.09 |
| VRR_P_H_SAMECENTER | 19272.6 ± 229.7 | 17889.2 ± 704.7 | 20199.1 ± 609.3 | 18725.0 ± 1819.5 | 9246.8 ± 1361.2 | 1.08 ± 0.04 | 0.95 ± 0.03 | 1.03 ± 0.10 | 2.08 ± 0.31 |
| VRR_S_I_SAMECENTER | 6611.6 ± 163.8 | 6697.3 ± 304.3 | 6853.3 ± 269.3 | 6594.3 ± 386.0 | 5405.0 ± 163.3 | 0.99 ± 0.05 | 0.96 ± 0.04 | 1.00 ± 0.06 | 1.22 ± 0.05 |
| VRR_D_H_SAMECENTER | 47684.5 ± 897.3 | 49238.9 ± 847.5 | 50073.3 ± 475.2 | 50280.3 ± 853.4 | 16912.6 ± 750.8 | 0.97 ± 0.02 | 0.95 ± 0.02 | 0.95 ± 0.02 | 2.82 ± 0.14 |
| VRR_F_G_SAMECENTER | 59712.8 ± 1571.3 | 60816.1 ± 1077.5 | 61686.8 ± 972.3 | 61649.9 ± 1222.5 | 18578.7 ± 1803.4 | 0.98 ± 0.03 | 0.97 ± 0.03 | 0.97 ± 0.03 | 3.21 ± 0.32 |
| VRR_G_F_SAMECENTER | 59885.3 ± 2319.6 | 62641.9 ± 1573.2 | 62502.9 ± 1270.4 | 62662.3 ± 1478.8 | 18330.3 ± 980.3 | 0.96 ± 0.04 | 0.96 ± 0.04 | 0.96 ± 0.04 | 3.27 ± 0.22 |
| VRR_H_D_SAMECENTER | 47535.3 ± 2659.9 | 49349.0 ± 845.0 | 51484.9 ± 664.5 | 51567.3 ± 527.5 | 18619.6 ± 2163.1 | 0.96 ± 0.06 | 0.92 ± 0.05 | 0.92 ± 0.05 | 2.55 ± 0.33 |
| VRR_I_P_SAMECENTER | 31613.2 ± 397.2 | 30672.0 ± 394.8 | 29948.2 ± 1427.4 | 30157.7 ± 1856.8 | 15508.7 ± 503.9 | 1.03 ± 0.02 | 1.06 ± 0.05 | 1.05 ± 0.07 | 2.04 ± 0.07 |
| VRR_J_S_SAMECENTER | 11768.6 ± 912.6 | 11486.6 ± 414.0 | 12249.6 ± 1616.8 | 11226.6 ± 216.4 | 8246.1 ± 586.3 | 1.02 ± 0.09 | 0.96 ± 0.15 | 1.05 ± 0.08 | 1.43 ± 0.15 |
| VRR_P_I_SAMECENTER | 30964.7 ± 592.8 | 30259.1 ± 1052.3 | 31252.6 ± 60.2 | 31502.5 ± 373.8 | 17094.1 ± 2059.0 | 1.02 ± 0.04 | 0.99 ± 0.02 | 0.98 ± 0.02 | 1.81 ± 0.22 |
| VRR_S_J_SAMECENTER | 11501.3 ± 716.1 | 11183.7 ± 200.4 | 11377.6 ± 926.6 | 10924.7 ± 418.2 | 8277.9 ± 251.7 | 1.03 ± 0.07 | 1.01 ± 0.10 | 1.05 ± 0.08 | 1.39 ± 0.10 |
| VRR_D_I_SAMECENTER | 69148.7 ± 944.1 | 69179.3 ± 1416.9 | 70767.4 ± 1264.4 | 70609.1 ± 1310.5 | 25550.0 ± 1087.6 | 1.00 ± 0.02 | 0.98 ± 0.02 | 0.98 ± 0.02 | 2.71 ± 0.12 |
| VRR_F_H_SAMECENTER | 88083.0 ± 2548.7 | 88872.7 ± 1402.1 | 87620.4 ± 2602.9 | 87547.4 ± 2343.9 | 35190.6 ± 8499.4 | 0.99 ± 0.03 | 1.01 ± 0.04 | 1.01 ± 0.04 | 2.50 ± 0.61 |
| VRR_G_G_SAMECENTER | 93949.9 ± 2197.4 | 96931.8 ± 2024.5 | 95349.9 ± 1691.4 | 95174.5 ± 1500.2 | 32793.9 ± 1113.6 | 0.97 ± 0.03 | 0.99 ± 0.03 | 0.99 ± 0.03 | 2.86 ± 0.12 |
| VRR_H_F_SAMECENTER | 86473.0 ± 1663.3 | 87017.2 ± 1849.5 | 86371.8 ± 2233.5 | 86388.5 ± 2160.8 | 30208.9 ± 2008.9 | 0.99 ± 0.03 | 1.00 ± 0.03 | 1.00 ± 0.03 | 2.86 ± 0.20 |
| VRR_I_D_SAMECENTER | 68268.6 ± 1551.2 | 70288.9 ± 1140.6 | 70352.8 ± 1589.1 | 70357.6 ± 1588.2 | 25017.4 ± 1332.7 | 0.97 ± 0.03 | 0.97 ± 0.03 | 0.97 ± 0.03 | 2.73 ± 0.16 |
| VRR_J_P_SAMECENTER | 45067.9 ± 690.2 | 45242.8 ± 407.4 | 45238.4 ± 486.7 | 44788.4 ± 626.2 | 24607.7 ± 731.5 | 1.00 ± 0.02 | 1.00 ± 0.02 | 1.01 ± 0.02 | 1.83 ± 0.06 |
| VRR_K_S_SAMECENTER | 21396.7 ± 444.5 | 22468.5 ± 875.1 | 18153.2 ± 996.8 | 18028.4 ± 2134.8 | 12651.0 ± 327.0 | 0.95 ± 0.04 | 1.18 ± 0.07 | 1.19 ± 0.14 | 1.69 ± 0.06 |
| VRR_P_J_SAMECENTER | 43962.7 ± 440.6 | 43773.5 ± 466.3 | 44907.8 ± 1140.1 | 44807.1 ± 1230.9 | 22784.3 ± 557.8 | 1.00 ± 0.01 | 0.98 ± 0.03 | 0.98 ± 0.03 | 1.93 ± 0.05 |
| VRR_S_K_SAMECENTER | 21525.4 ± 590.2 | 22158.6 ± 314.8 | 18281.6 ± 568.2 | 18082.7 ± 1765.9 | 13499.6 ± 459.5 | 0.97 ± 0.03 | 1.18 ± 0.05 | 1.19 ± 0.12 | 1.59 ± 0.07 |

### Per kernel: float, nprim = 1 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 71.5 ± 1.6 | 60.3 ± 0.9 | 63.6 ± 1.4 | 68.3 ± 0.4 | 68.0 ± 3.2 | 1.19 ± 0.03 | 1.12 ± 0.04 | 1.05 ± 0.02 | 1.05 ± 0.05 |
| HRR_D_P | 141.3 ± 3.3 | 144.5 ± 2.0 | 139.5 ± 2.0 | 151.9 ± 3.6 | 129.7 ± 1.6 | 0.98 ± 0.03 | 1.01 ± 0.03 | 0.93 ± 0.03 | 1.09 ± 0.03 |
| HRR_P_D | 154.1 ± 3.2 | 139.8 ± 1.5 | 136.2 ± 2.6 | 157.8 ± 3.7 | 131.3 ± 1.8 | 1.10 ± 0.03 | 1.13 ± 0.03 | 0.98 ± 0.03 | 1.17 ± 0.03 |
| HRR_D_D | 552.7 ± 14.8 | 398.7 ± 10.8 | 349.3 ± 10.5 | 362.7 ± 30.6 | 339.0 ± 60.9 | 1.39 ± 0.05 | 1.58 ± 0.06 | 1.52 ± 0.13 | 1.63 ± 0.30 |
| HRR_F_P | 314.5 ± 5.5 | 312.4 ± 2.6 | 275.3 ± 2.7 | 265.3 ± 2.3 | 240.8 ± 0.9 | 1.01 ± 0.02 | 1.14 ± 0.02 | 1.19 ± 0.02 | 1.31 ± 0.02 |
| HRR_P_F | 318.0 ± 6.0 | 304.6 ± 4.0 | 271.7 ± 0.5 | 266.3 ± 1.8 | 259.7 ± 17.0 | 1.04 ± 0.02 | 1.17 ± 0.02 | 1.19 ± 0.02 | 1.22 ± 0.08 |
| HRR_D_F | 990.5 ± 14.2 | 993.4 ± 16.3 | 813.4 ± 15.6 | 914.6 ± 25.6 | 689.5 ± 60.0 | 1.00 ± 0.02 | 1.22 ± 0.03 | 1.08 ± 0.03 | 1.44 ± 0.13 |
| HRR_F_D | 919.6 ± 2.3 | 962.8 ± 3.1 | 787.6 ± 4.5 | 882.1 ± 29.1 | 648.8 ± 11.3 | 0.96 ± 0.00 | 1.17 ± 0.01 | 1.04 ± 0.03 | 1.42 ± 0.02 |
| HRR_G_P | 697.0 ± 5.7 | 680.7 ± 10.4 | 535.1 ± 5.7 | 522.5 ± 14.8 | 442.8 ± 33.5 | 1.02 ± 0.02 | 1.30 ± 0.02 | 1.33 ± 0.04 | 1.57 ± 0.12 |
| HRR_P_G | 698.7 ± 24.7 | 651.6 ± 10.3 | 521.5 ± 4.7 | 508.6 ± 11.1 | 439.2 ± 9.7 | 1.07 ± 0.04 | 1.34 ± 0.05 | 1.37 ± 0.06 | 1.59 ± 0.07 |
| HRR_D_G | 1760.5 ± 21.3 | 1642.7 ± 24.2 | 1453.4 ± 30.9 | 1335.4 ± 12.0 | 1214.3 ± 38.4 | 1.07 ± 0.02 | 1.21 ± 0.03 | 1.32 ± 0.02 | 1.45 ± 0.05 |
| HRR_F_F | 2040.5 ± 149.5 | 1971.4 ± 25.4 | 1536.7 ± 19.2 | 1515.7 ± 4.5 | 1338.3 ± 30.9 | 1.04 ± 0.08 | 1.33 ± 0.10 | 1.35 ± 0.10 | 1.52 ± 0.12 |
| HRR_G_D | 1676.6 ± 42.2 | 1650.5 ± 41.8 | 1388.9 ± 74.1 | 1264.9 ± 49.0 | 1185.3 ± 55.2 | 1.02 ± 0.04 | 1.21 ± 0.07 | 1.33 ± 0.06 | 1.41 ± 0.07 |
| HRR_H_P | 1261.0 ± 4.3 | 1298.8 ± 11.4 | 934.1 ± 18.7 | 933.3 ± 5.1 | 727.3 ± 7.0 | 0.97 ± 0.01 | 1.35 ± 0.03 | 1.35 ± 0.01 | 1.73 ± 0.02 |
| HRR_P_H | 1228.2 ± 15.0 | 1224.3 ± 9.1 | 901.6 ± 4.9 | 896.2 ± 7.0 | 817.5 ± 13.2 | 1.00 ± 0.01 | 1.36 ± 0.02 | 1.37 ± 0.02 | 1.50 ± 0.03 |
| HRR_D_H | 2979.4 ± 18.3 | 2755.9 ± 12.6 | 2359.7 ± 32.1 | 2268.1 ± 32.0 | 1915.1 ± 22.2 | 1.08 ± 0.01 | 1.26 ± 0.02 | 1.31 ± 0.02 | 1.56 ± 0.02 |
| HRR_F_G | 5694.7 ± 60.2 | 4009.6 ± 28.0 | 3418.1 ± 13.0 | 3183.8 ± 57.4 | 2713.0 ± 28.9 | 1.42 ± 0.02 | 1.67 ± 0.02 | 1.79 ± 0.04 | 2.10 ± 0.03 |
| HRR_G_F | 5955.8 ± 86.3 | 3703.2 ± 27.6 | 3038.8 ± 47.1 | 2840.7 ± 20.1 | 2269.9 ± 43.5 | 1.61 ± 0.03 | 1.96 ± 0.04 | 2.10 ± 0.03 | 2.62 ± 0.06 |
| HRR_H_D | 2851.3 ± 67.2 | 2729.9 ± 33.7 | 2152.7 ± 31.7 | 2144.6 ± 62.4 | 1884.7 ± 49.4 | 1.04 ± 0.03 | 1.32 ± 0.04 | 1.33 ± 0.05 | 1.51 ± 0.05 |
| HRR_I_P | 2136.8 ± 17.5 | 2166.6 ± 26.4 | 1523.3 ± 23.4 | 1362.7 ± 10.2 | 1158.4 ± 26.3 | 0.99 ± 0.01 | 1.40 ± 0.02 | 1.57 ± 0.02 | 1.84 ± 0.04 |
| HRR_P_I | 2143.3 ± 41.1 | 1934.4 ± 6.7 | 1513.2 ± 32.8 | 1359.7 ± 58.5 | 1278.5 ± 28.0 | 1.11 ± 0.02 | 1.42 ± 0.04 | 1.58 ± 0.07 | 1.68 ± 0.05 |
| HRR_D_I | 7758.4 ± 102.2 | 5439.5 ± 10.4 | 4231.8 ± 132.3 | 4084.4 ± 185.1 | 2917.4 ± 33.1 | 1.43 ± 0.02 | 1.83 ± 0.06 | 1.90 ± 0.09 | 2.66 ± 0.05 |
| HRR_F_H | 8864.7 ± 113.0 | 6033.1 ± 23.6 | 4722.6 ± 32.2 | 4614.6 ± 47.3 | 3722.0 ± 50.5 | 1.47 ± 0.02 | 1.88 ± 0.03 | 1.92 ± 0.03 | 2.38 ± 0.04 |
| HRR_G_G | 9310.8 ± 201.7 | 6748.7 ± 62.0 | 5912.2 ± 60.8 | 5805.1 ± 151.5 | 4951.8 ± 220.7 | 1.38 ± 0.03 | 1.57 ± 0.04 | 1.60 ± 0.05 | 1.88 ± 0.09 |
| HRR_H_F | 8641.6 ± 221.4 | 6418.1 ± 399.5 | 4447.1 ± 67.2 | 4535.6 ± 138.6 | 3815.3 ± 216.2 | 1.35 ± 0.09 | 1.94 ± 0.06 | 1.91 ± 0.08 | 2.26 ± 0.14 |
| HRR_I_D | 7974.1 ± 176.2 | 4784.7 ± 110.9 | 4062.7 ± 479.1 | 3749.2 ± 48.2 | 2644.0 ± 67.7 | 1.67 ± 0.05 | 1.96 ± 0.24 | 2.13 ± 0.05 | 3.02 ± 0.10 |
| HRR_J_P | 3203.4 ± 46.8 | 3386.1 ± 62.8 | 2171.2 ± 17.4 | 2121.6 ± 44.4 | 1736.7 ± 41.5 | 0.95 ± 0.02 | 1.48 ± 0.02 | 1.51 ± 0.04 | 1.84 ± 0.05 |
| HRR_P_J | 3232.8 ± 38.0 | 3183.9 ± 33.2 | 2208.1 ± 43.1 | 2128.3 ± 10.4 | 1911.0 ± 15.1 | 1.02 ± 0.02 | 1.46 ± 0.03 | 1.52 ± 0.02 | 1.69 ± 0.02 |
| HRR_P_P_SAMECENTER | 53.2 ± 0.5 | 51.2 ± 0.6 | 51.8 ± 1.3 | 52.2 ± 1.4 | 59.8 ± 2.4 | 1.04 ± 0.02 | 1.03 ± 0.03 | 1.02 ± 0.03 | 0.89 ± 0.04 |
| HRR_D_P_SAMECENTER | 94.4 ± 4.6 | 88.9 ± 2.8 | 89.7 ± 2.6 | 95.6 ± 9.8 | 113.7 ± 19.4 | 1.06 ± 0.06 | 1.05 ± 0.06 | 0.99 ± 0.11 | 0.83 ± 0.15 |
| HRR_P_D_SAMECENTER | 91.9 ± 1.3 | 86.3 ± 2.4 | 85.7 ± 2.7 | 85.5 ± 1.6 | 96.3 ± 4.1 | 1.06 ± 0.03 | 1.07 ± 0.04 | 1.08 ± 0.03 | 0.95 ± 0.04 |
| HRR_D_D_SAMECENTER | 150.2 ± 1.9 | 151.9 ± 4.4 | 149.9 ± 0.3 | 150.2 ± 0.9 | 152.2 ± 2.4 | 0.99 ± 0.03 | 1.00 ± 0.01 | 1.00 ± 0.01 | 0.99 ± 0.02 |
| HRR_F_P_SAMECENTER | 142.3 ± 1.0 | 136.2 ± 0.6 | 141.8 ± 0.8 | 141.8 ± 1.8 | 138.7 ± 4.4 | 1.05 ± 0.01 | 1.00 ± 0.01 | 1.00 ± 0.01 | 1.03 ± 0.03 |
| HRR_P_F_SAMECENTER | 137.0 ± 0.5 | 136.8 ± 3.4 | 142.4 ± 4.2 | 142.0 ± 8.0 | 139.4 ± 5.6 | 1.00 ± 0.03 | 0.96 ± 0.03 | 0.96 ± 0.05 | 0.98 ± 0.04 |
| HRR_D_F_SAMECENTER | 310.3 ± 17.3 | 289.2 ± 1.6 | 286.3 ± 7.0 | 282.0 ± 8.2 | 266.5 ± 0.6 | 1.07 ± 0.06 | 1.08 ± 0.07 | 1.10 ± 0.07 | 1.16 ± 0.06 |
| HRR_F_D_SAMECENTER | 303.0 ± 16.1 | 288.4 ± 17.2 | 285.5 ± 10.2 | 285.6 ± 13.6 | 265.8 ± 2.2 | 1.05 ± 0.08 | 1.06 ± 0.07 | 1.06 ± 0.08 | 1.14 ± 0.06 |
| HRR_G_P_SAMECENTER | 236.9 ± 10.2 | 245.5 ± 16.7 | 239.6 ± 11.5 | 238.1 ± 7.4 | 225.7 ± 2.6 | 0.97 ± 0.08 | 0.99 ± 0.06 | 1.00 ± 0.05 | 1.05 ± 0.05 |
| HRR_P_G_SAMECENTER | 234.5 ± 5.0 | 240.9 ± 3.5 | 238.3 ± 4.8 | 240.8 ± 2.4 | 230.7 ± 5.2 | 0.97 ± 0.02 | 0.98 ± 0.03 | 0.97 ± 0.02 | 1.02 ± 0.03 |
| HRR_D_G_SAMECENTER | 583.9 ± 15.9 | 579.4 ± 1.6 | 592.5 ± 14.8 | 590.1 ± 4.7 | 539.9 ± 3.0 | 1.01 ± 0.03 | 0.99 ± 0.04 | 0.99 ± 0.03 | 1.08 ± 0.03 |
| HRR_F_F_SAMECENTER | 639.3 ± 8.3 | 636.5 ± 6.1 | 642.9 ± 8.2 | 642.7 ± 4.8 | 606.5 ± 7.2 | 1.00 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.01 | 1.05 ± 0.02 |
| HRR_G_D_SAMECENTER | 600.8 ± 19.8 | 586.8 ± 8.0 | 583.5 ± 3.3 | 582.6 ± 6.4 | 538.6 ± 18.4 | 1.02 ± 0.04 | 1.03 ± 0.03 | 1.03 ± 0.04 | 1.12 ± 0.05 |
| HRR_H_P_SAMECENTER | 434.0 ± 22.9 | 418.7 ± 5.8 | 423.5 ± 14.6 | 423.4 ± 13.6 | 378.9 ± 4.0 | 1.04 ± 0.06 | 1.02 ± 0.06 | 1.03 ± 0.06 | 1.15 ± 0.06 |
| HRR_P_H_SAMECENTER | 419.5 ± 12.8 | 409.7 ± 8.3 | 425.3 ± 4.8 | 440.6 ± 16.2 | 381.6 ± 9.1 | 1.02 ± 0.04 | 0.99 ± 0.03 | 0.95 ± 0.05 | 1.10 ± 0.04 |
| HRR_D_H_SAMECENTER | 1028.8 ± 18.9 | 1040.6 ± 20.4 | 1051.2 ± 17.9 | 1047.0 ± 22.9 | 935.5 ± 12.0 | 0.99 ± 0.03 | 0.98 ± 0.02 | 0.98 ± 0.03 | 1.10 ± 0.02 |
| HRR_F_G_SAMECENTER | 1170.8 ± 62.7 | 1184.0 ± 47.9 | 1190.5 ± 33.3 | 1206.3 ± 29.1 | 1356.8 ± 10.0 | 0.99 ± 0.07 | 0.98 ± 0.06 | 0.97 ± 0.06 | 0.86 ± 0.05 |
| HRR_G_F_SAMECENTER | 1160.7 ± 32.4 | 1178.2 ± 32.2 | 1182.0 ± 39.3 | 1185.7 ± 39.2 | 1243.5 ± 27.2 | 0.99 ± 0.04 | 0.98 ± 0.04 | 0.98 ± 0.04 | 0.93 ± 0.03 |
| HRR_H_D_SAMECENTER | 1021.5 ± 24.1 | 1031.0 ± 13.8 | 1016.6 ± 23.9 | 1019.6 ± 20.3 | 923.5 ± 15.9 | 0.99 ± 0.03 | 1.00 ± 0.03 | 1.00 ± 0.03 | 1.11 ± 0.03 |
| HRR_I_P_SAMECENTER | 834.4 ± 34.7 | 835.4 ± 14.9 | 832.1 ± 15.9 | 831.4 ± 13.5 | 628.5 ± 28.0 | 1.00 ± 0.05 | 1.00 ± 0.05 | 1.00 ± 0.04 | 1.33 ± 0.08 |
| HRR_P_I_SAMECENTER | 830.8 ± 25.2 | 824.7 ± 28.7 | 834.1 ± 27.7 | 831.9 ± 20.3 | 648.9 ± 38.6 | 1.01 ± 0.05 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.28 ± 0.09 |
| HRR_D_I_SAMECENTER | 1544.2 ± 9.3 | 1464.7 ± 25.8 | 1434.2 ± 26.9 | 1271.6 ± 16.6 | 1390.6 ± 32.3 | 1.05 ± 0.02 | 1.08 ± 0.02 | 1.21 ± 0.02 | 1.11 ± 0.03 |
| HRR_F_H_SAMECENTER | 2529.3 ± 56.3 | 2467.4 ± 153.0 | 2131.4 ± 14.9 | 1876.7 ± 19.2 | 1529.0 ± 19.4 | 1.03 ± 0.07 | 1.19 ± 0.03 | 1.35 ± 0.03 | 1.65 ± 0.04 |
| HRR_G_G_SAMECENTER | 2625.8 ± 14.8 | 2380.8 ± 69.3 | 2074.2 ± 28.7 | 1943.8 ± 8.3 | 1710.9 ± 147.1 | 1.10 ± 0.03 | 1.27 ± 0.02 | 1.35 ± 0.01 | 1.53 ± 0.13 |
| HRR_H_F_SAMECENTER | 2474.4 ± 105.9 | 2146.6 ± 15.6 | 2086.0 ± 31.2 | 1864.3 ± 5.3 | 1527.3 ± 18.1 | 1.15 ± 0.05 | 1.19 ± 0.05 | 1.33 ± 0.06 | 1.62 ± 0.07 |
| HRR_I_D_SAMECENTER | 1550.7 ± 9.1 | 1468.6 ± 2.3 | 1440.3 ± 10.6 | 1263.5 ± 2.7 | 1359.4 ± 33.8 | 1.06 ± 0.01 | 1.08 ± 0.01 | 1.23 ± 0.01 | 1.14 ± 0.03 |
| HRR_J_P_SAMECENTER | 1189.4 ± 8.6 | 1168.1 ± 18.5 | 1123.0 ± 5.0 | 992.6 ± 6.5 | 1001.4 ± 21.1 | 1.02 ± 0.02 | 1.06 ± 0.01 | 1.20 ± 0.01 | 1.19 ± 0.03 |
| HRR_P_J_SAMECENTER | 1218.6 ± 12.7 | 1146.1 ± 13.4 | 1138.7 ± 19.9 | 1005.8 ± 7.2 | 1018.6 ± 6.0 | 1.06 ± 0.02 | 1.07 ± 0.02 | 1.21 ± 0.02 | 1.20 ± 0.01 |
| VRR_P_S | 26.7 ± 0.7 | 24.9 ± 0.4 | 25.2 ± 0.8 | 26.4 ± 0.3 | 25.9 ± 0.2 | 1.07 ± 0.03 | 1.06 ± 0.04 | 1.01 ± 0.03 | 1.03 ± 0.03 |
| VRR_S_P | 26.3 ± 2.8 | 26.6 ± 4.4 | 24.6 ± 2.0 | 25.6 ± 2.3 | 25.8 ± 2.5 | 0.99 ± 0.20 | 1.07 ± 0.14 | 1.03 ± 0.14 | 1.02 ± 0.15 |
| VRR_D_S | 30.4 ± 0.1 | 29.8 ± 0.2 | 31.4 ± 0.1 | 32.5 ± 0.2 | 33.5 ± 0.9 | 1.02 ± 0.01 | 0.97 ± 0.01 | 0.93 ± 0.01 | 0.91 ± 0.02 |
| VRR_P_P | 49.2 ± 11.3 | 38.0 ± 0.5 | 39.6 ± 1.0 | 43.7 ± 0.6 | 44.4 ± 2.0 | 1.29 ± 0.30 | 1.24 ± 0.29 | 1.13 ± 0.26 | 1.11 ± 0.26 |
| VRR_S_D | 35.9 ± 3.5 | 35.5 ± 2.7 | 31.9 ± 2.4 | 35.8 ± 2.8 | 36.8 ± 2.1 | 1.01 ± 0.13 | 1.12 ± 0.14 | 1.00 ± 0.13 | 0.98 ± 0.11 |
| VRR_D_P | 146.9 ± 1.3 | 102.8 ± 1.7 | 97.0 ± 4.1 | 99.2 ± 5.7 | 109.7 ± 12.0 | 1.43 ± 0.03 | 1.51 ± 0.07 | 1.48 ± 0.09 | 1.34 ± 0.15 |
| VRR_F_S | 77.4 ± 0.7 | 77.6 ± 0.8 | 69.0 ± 0.6 | 68.3 ± 1.2 | 68.0 ± 0.4 | 1.00 ± 0.01 | 1.12 ± 0.01 | 1.13 ± 0.02 | 1.14 ± 0.01 |
| VRR_P_D | 136.0 ± 3.4 | 102.2 ± 2.1 | 101.9 ± 2.5 | 103.8 ± 2.5 | 104.8 ± 5.3 | 1.33 ± 0.04 | 1.33 ± 0.05 | 1.31 ± 0.05 | 1.30 ± 0.07 |
| VRR_S_F | 76.2 ± 1.0 | 78.7 ± 3.2 | 67.6 ± 0.8 | 67.0 ± 0.3 | 67.2 ± 0.6 | 0.97 ± 0.04 | 1.13 ± 0.02 | 1.14 ± 0.02 | 1.13 ± 0.02 |
| VRR_D_D | 616.7 ± 31.6 | 424.4 ± 8.0 | 308.6 ± 15.0 | 255.6 ± 4.7 | 260.0 ± 9.7 | 1.45 ± 0.08 | 2.00 ± 0.14 | 2.41 ± 0.13 | 2.37 ± 0.15 |
| VRR_F_P | 495.9 ± 25.3 | 238.0 ± 0.5 | 200.9 ± 0.9 | 189.6 ± 1.2 | 190.0 ± 1.4 | 2.08 ± 0.11 | 2.47 ± 0.13 | 2.62 ± 0.13 | 2.61 ± 0.13 |
| VRR_G_S | 171.2 ± 2.3 | 182.2 ± 1.6 | 140.0 ± 3.3 | 139.3 ± 0.3 | 140.4 ± 0.3 | 0.94 ± 0.02 | 1.22 ± 0.03 | 1.23 ± 0.02 | 1.22 ± 0.02 |
| VRR_P_F | 423.4 ± 28.1 | 238.0 ± 1.2 | 226.3 ± 2.9 | 224.8 ± 12.3 | 221.1 ± 11.9 | 1.78 ± 0.12 | 1.87 ± 0.13 | 1.88 ± 0.16 | 1.91 ± 0.16 |
| VRR_S_G | 170.7 ± 1.1 | 182.5 ± 2.9 | 141.7 ± 2.7 | 143.5 ± 2.2 | 141.7 ± 3.0 | 0.94 ± 0.02 | 1.21 ± 0.02 | 1.19 ± 0.02 | 1.20 ± 0.03 |
| VRR_D_F | 1496.8 ± 36.5 | 833.8 ± 5.3 | 692.6 ± 4.5 | 656.5 ± 1.1 | 623.7 ± 6.2 | 1.80 ± 0.05 | 2.16 ± 0.05 | 2.28 ± 0.06 | 2.40 ± 0.06 |
| VRR_F_D | 1619.6 ± 5.8 | 890.3 ± 7.3 | 567.8 ± 9.1 | 507.1 ± 3.6 | 497.7 ± 9.1 | 1.82 ± 0.02 | 2.85 ± 0.05 | 3.19 ± 0.03 | 3.25 ± 0.06 |
| VRR_G_P | 1933.3 ± 1335.0 | 607.8 ± 34.9 | 395.6 ± 7.2 | 347.1 ± 2.3 | 347.6 ± 4.8 | 3.18 ± 2.20 | 4.89 ± 3.38 | 5.57 ± 3.85 | 5.56 ± 3.84 |
| VRR_H_S | 378.1 ± 4.7 | 374.4 ± 5.9 | 260.4 ± 1.2 | 260.3 ± 1.1 | 260.3 ± 0.6 | 1.01 ± 0.02 | 1.45 ± 0.02 | 1.45 ± 0.02 | 1.45 ± 0.02 |
| VRR_P_G | 979.9 ± 23.1 | 574.5 ± 4.6 | 516.3 ± 7.3 | 511.9 ± 10.8 | 511.3 ± 1.8 | 1.71 ± 0.04 | 1.90 ± 0.05 | 1.91 ± 0.06 | 1.92 ± 0.05 |
| VRR_S_H | 394.4 ± 5.3 | 370.7 ± 4.2 | 260.0 ± 0.8 | 258.3 ± 0.8 | 258.6 ± 0.3 | 1.06 ± 0.02 | 1.52 ± 0.02 | 1.53 ± 0.02 | 1.53 ± 0.02 |
| VRR_D_G | 3070.9 ± 57.6 | 1466.6 ± 19.2 | 1458.1 ± 11.4 | 1404.1 ± 23.3 | 1411.7 ± 10.5 | 2.09 ± 0.05 | 2.11 ± 0.04 | 2.19 ± 0.05 | 2.18 ± 0.04 |
| VRR_F_F | 5268.7 ± 1574.3 | 2303.7 ± 49.7 | 1271.5 ± 5.9 | 1336.5 ± 25.9 | 1342.5 ± 33.2 | 2.29 ± 0.69 | 4.14 ± 1.24 | 3.94 ± 1.18 | 3.92 ± 1.18 |
| VRR_G_D | 3873.3 ± 100.5 | 1484.4 ± 26.0 | 1029.7 ± 25.4 | 1061.4 ± 15.8 | 1048.7 ± 14.6 | 2.61 ± 0.08 | 3.76 ± 0.13 | 3.65 ± 0.11 | 3.69 ± 0.11 |
| VRR_H_P | 2609.5 ± 102.6 | 1057.9 ± 0.6 | 704.2 ± 4.7 | 590.9 ± 6.0 | 585.0 ± 12.3 | 2.47 ± 0.10 | 3.71 ± 0.15 | 4.42 ± 0.18 | 4.46 ± 0.20 |
| VRR_I_S | 762.5 ± 46.4 | 722.1 ± 20.4 | 454.2 ± 3.4 | 406.0 ± 2.7 | 420.0 ± 23.3 | 1.06 ± 0.07 | 1.68 ± 0.10 | 1.88 ± 0.12 | 1.82 ± 0.15 |
| VRR_P_H | 1978.7 ± 18.5 | 998.0 ± 7.0 | 873.5 ± 2.3 | 821.1 ± 27.6 | 818.2 ± 31.4 | 1.98 ± 0.02 | 2.27 ± 0.02 | 2.41 ± 0.08 | 2.42 ± 0.10 |
| VRR_S_I | 744.2 ± 22.3 | 710.0 ± 8.9 | 452.7 ± 1.8 | 407.3 ± 1.3 | 421.2 ± 17.6 | 1.05 ± 0.03 | 1.64 ± 0.05 | 1.83 ± 0.06 | 1.77 ± 0.09 |
| VRR_D_H | 6601.8 ± 19.7 | 2377.1 ± 52.0 | 2502.1 ± 62.0 | 2610.6 ± 21.9 | 2548.8 ± 96.3 | 2.78 ± 0.06 | 2.64 ± 0.07 | 2.53 ± 0.02 | 2.59 ± 0.10 |
| VRR_F_G | 10115.0 ± 52.4 | 4769.6 ± 385.1 | 2600.5 ± 50.0 | 2476.8 ± 19.0 | 2499.6 ± 11.3 | 2.12 ± 0.17 | 3.89 ± 0.08 | 4.08 ± 0.04 | 4.05 ± 0.03 |
| VRR_G_F | 11771.7 ± 18.9 | 5238.4 ± 18.3 | 2202.5 ± 52.5 | 2140.1 ± 29.4 | 2146.5 ± 23.4 | 2.25 ± 0.01 | 5.34 ± 0.13 | 5.50 ± 0.08 | 5.48 ± 0.06 |
| VRR_H_D | 9599.1 ± 21.1 | 2435.7 ± 38.7 | 1641.8 ± 30.1 | 1599.2 ± 19.2 | 1617.2 ± 17.1 | 3.94 ± 0.06 | 5.85 ± 0.11 | 6.00 ± 0.07 | 5.94 ± 0.06 |
| VRR_I_P | 6197.6 ± 23.9 | 1707.2 ± 6.5 | 1108.4 ± 24.2 | 982.6 ± 4.7 | 982.0 ± 13.0 | 3.63 ± 0.02 | 5.59 ± 0.12 | 6.31 ± 0.04 | 6.31 ± 0.09 |
| VRR_J_S | 1388.8 ± 56.7 | 1298.1 ± 36.1 | 747.9 ± 3.9 | 653.5 ± 4.2 | 654.3 ± 4.0 | 1.07 ± 0.05 | 1.86 ± 0.08 | 2.13 ± 0.09 | 2.12 ± 0.09 |
| VRR_P_I | 4513.0 ± 1892.1 | 1768.9 ± 42.5 | 1330.1 ± 36.3 | 1261.3 ± 0.2 | 1269.8 ± 13.6 | 2.55 ± 1.07 | 3.39 ± 1.43 | 3.58 ± 1.50 | 3.55 ± 1.49 |
| VRR_S_J | 1415.3 ± 41.8 | 1322.6 ± 28.2 | 761.4 ± 4.8 | 650.8 ± 6.0 | 663.8 ± 8.8 | 1.07 ± 0.04 | 1.86 ± 0.06 | 2.17 ± 0.07 | 2.13 ± 0.07 |
| VRR_D_I | 13124.4 ± 31.9 | 4022.1 ± 93.3 | 3386.0 ± 36.3 | 3617.0 ± 9.6 | 3612.8 ± 29.0 | 3.26 ± 0.08 | 3.88 ± 0.04 | 3.63 ± 0.01 | 3.63 ± 0.03 |
| VRR_F_H | 19562.1 ± 129.4 | 8019.2 ± 24.3 | 4900.7 ± 368.6 | 4948.3 ± 78.6 | 4992.6 ± 16.1 | 2.44 ± 0.02 | 3.99 ± 0.30 | 3.95 ± 0.07 | 3.92 ± 0.03 |
| VRR_G_G | 24155.8 ± 25.9 | 12731.1 ± 42.2 | 4055.5 ± 52.0 | 3955.9 ± 36.3 | 3923.6 ± 33.1 | 1.90 ± 0.01 | 5.96 ± 0.08 | 6.11 ± 0.06 | 6.16 ± 0.05 |
| VRR_H_F | 22354.7 ± 22.1 | 8865.4 ± 1356.0 | 3483.2 ± 70.4 | 3178.7 ± 18.8 | 3185.6 ± 40.2 | 2.52 ± 0.39 | 6.42 ± 0.13 | 7.03 ± 0.04 | 7.02 ± 0.09 |
| VRR_I_D | 18815.1 ± 66.2 | 4286.5 ± 202.1 | 2510.2 ± 46.0 | 2257.7 ± 7.0 | 2267.6 ± 8.6 | 4.39 ± 0.21 | 7.50 ± 0.14 | 8.33 ± 0.04 | 8.30 ± 0.04 |
| VRR_J_P | 10651.9 ± 46.4 | 2824.2 ± 14.7 | 1695.3 ± 33.6 | 1475.5 ± 5.8 | 1473.8 ± 6.9 | 3.77 ± 0.03 | 6.28 ± 0.13 | 7.22 ± 0.04 | 7.23 ± 0.05 |
| VRR_K_S | 2510.9 ± 21.4 | 2321.2 ± 39.1 | 1050.9 ± 14.8 | 948.5 ± 25.7 | 951.2 ± 11.7 | 1.08 ± 0.02 | 2.39 ± 0.04 | 2.65 ± 0.08 | 2.64 ± 0.04 |
| VRR_P_J | 7072.4 ± 38.4 | 2807.9 ± 15.8 | 1849.0 ± 34.3 | 1806.7 ± 16.0 | 1832.9 ± 12.7 | 2.52 ± 0.02 | 3.82 ± 0.07 | 3.91 ± 0.04 | 3.86 ± 0.03 |
| VRR_S_K | 2517.4 ± 15.9 | 2069.2 ± 26.1 | 1040.7 ± 15.6 | 949.0 ± 9.5 | 949.7 ± 15.7 | 1.22 ± 0.02 | 2.42 ± 0.04 | 2.65 ± 0.03 | 2.65 ± 0.05 |
| VRR_P_S_SAMECENTER | 22.2 ± 1.6 | 22.1 ± 1.3 | 23.7 ± 2.5 | 22.1 ± 1.5 | 21.2 ± 2.3 | 1.01 ± 0.09 | 0.94 ± 0.12 | 1.01 ± 0.10 | 1.05 ± 0.14 |
| VRR_S_P_SAMECENTER | 23.6 ± 0.6 | 23.3 ± 1.1 | 23.7 ± 1.1 | 23.3 ± 1.0 | 22.7 ± 1.7 | 1.02 ± 0.05 | 1.00 ± 0.05 | 1.01 ± 0.05 | 1.04 ± 0.08 |
| VRR_D_S_SAMECENTER | 31.8 ± 2.9 | 31.7 ± 3.4 | 31.3 ± 3.1 | 31.7 ± 3.2 | 31.7 ± 2.4 | 1.00 ± 0.14 | 1.01 ± 0.14 | 1.00 ± 0.14 | 1.00 ± 0.12 |
| VRR_P_P_SAMECENTER | 39.6 ± 0.9 | 34.9 ± 1.6 | 35.3 ± 2.2 | 37.0 ± 0.8 | 33.4 ± 1.6 | 1.14 ± 0.06 | 1.12 ± 0.07 | 1.07 ± 0.03 | 1.19 ± 0.06 |
| VRR_S_D_SAMECENTER | 35.5 ± 0.5 | 35.1 ± 0.6 | 34.2 ± 0.6 | 34.9 ± 1.0 | 39.9 ± 7.9 | 1.01 ± 0.02 | 1.04 ± 0.02 | 1.02 ± 0.03 | 0.89 ± 0.18 |
| VRR_D_P_SAMECENTER | 57.1 ± 10.8 | 56.6 ± 5.4 | 63.6 ± 12.0 | 64.0 ± 12.1 | 57.0 ± 11.1 | 1.01 ± 0.21 | 0.90 ± 0.24 | 0.89 ± 0.24 | 1.00 ± 0.27 |
| VRR_F_S_SAMECENTER | 50.1 ± 1.8 | 46.8 ± 1.7 | 46.9 ± 1.5 | 48.3 ± 3.0 | 45.8 ± 0.5 | 1.07 ± 0.06 | 1.07 ± 0.05 | 1.04 ± 0.07 | 1.09 ± 0.04 |
| VRR_P_D_SAMECENTER | 52.5 ± 1.7 | 55.3 ± 4.6 | 53.7 ± 4.7 | 56.3 ± 7.1 | 53.3 ± 4.4 | 0.95 ± 0.09 | 0.98 ± 0.09 | 0.93 ± 0.12 | 0.98 ± 0.09 |
| VRR_S_F_SAMECENTER | 51.7 ± 8.9 | 43.2 ± 5.8 | 43.8 ± 5.8 | 43.9 ± 6.3 | 43.6 ± 5.9 | 1.20 ± 0.26 | 1.18 ± 0.26 | 1.18 ± 0.26 | 1.19 ± 0.26 |
| VRR_D_D_SAMECENTER | 110.4 ± 6.6 | 96.8 ± 3.5 | 95.4 ± 3.3 | 96.0 ± 4.5 | 102.1 ± 5.0 | 1.14 ± 0.08 | 1.16 ± 0.08 | 1.15 ± 0.09 | 1.08 ± 0.08 |
| VRR_F_P_SAMECENTER | 94.1 ± 5.7 | 83.4 ± 1.1 | 85.4 ± 2.0 | 82.8 ± 1.3 | 90.2 ± 6.2 | 1.13 ± 0.07 | 1.10 ± 0.07 | 1.14 ± 0.07 | 1.04 ± 0.10 |
| VRR_G_S_SAMECENTER | 57.6 ± 1.1 | 56.8 ± 3.8 | 56.6 ± 2.5 | 55.6 ± 1.2 | 54.7 ± 0.8 | 1.01 ± 0.07 | 1.02 ± 0.05 | 1.04 ± 0.03 | 1.05 ± 0.03 |
| VRR_P_F_SAMECENTER | 93.4 ± 6.8 | 88.6 ± 6.6 | 83.5 ± 2.0 | 83.3 ± 2.4 | 87.6 ± 3.0 | 1.05 ± 0.11 | 1.12 ± 0.09 | 1.12 ± 0.09 | 1.07 ± 0.09 |
| VRR_S_G_SAMECENTER | 54.9 ± 1.4 | 57.8 ± 5.4 | 58.9 ± 6.2 | 56.5 ± 2.1 | 53.8 ± 0.8 | 0.95 ± 0.09 | 0.93 ± 0.10 | 0.97 ± 0.04 | 1.02 ± 0.03 |
| VRR_D_F_SAMECENTER | 208.6 ± 1.3 | 198.2 ± 2.9 | 203.7 ± 4.1 | 199.8 ± 1.7 | 200.5 ± 4.7 | 1.05 ± 0.02 | 1.02 ± 0.02 | 1.04 ± 0.01 | 1.04 ± 0.03 |
| VRR_F_D_SAMECENTER | 207.8 ± 3.1 | 198.8 ± 4.1 | 202.0 ± 6.2 | 202.9 ± 1.5 | 199.4 ± 4.5 | 1.05 ± 0.03 | 1.03 ± 0.04 | 1.02 ± 0.02 | 1.04 ± 0.03 |
| VRR_G_P_SAMECENTER | 158.7 ± 24.3 | 150.4 ± 24.0 | 147.2 ± 15.6 | 148.4 ± 17.7 | 147.7 ± 10.2 | 1.05 ± 0.23 | 1.08 ± 0.20 | 1.07 ± 0.21 | 1.07 ± 0.18 |
| VRR_H_S_SAMECENTER | 108.7 ± 3.6 | 94.8 ± 5.1 | 97.5 ± 4.8 | 97.7 ± 5.5 | 98.2 ± 0.9 | 1.15 ± 0.07 | 1.11 ± 0.07 | 1.11 ± 0.07 | 1.11 ± 0.04 |
| VRR_P_G_SAMECENTER | 147.4 ± 6.3 | 136.7 ± 7.7 | 139.9 ± 5.0 | 137.2 ± 5.0 | 135.2 ± 0.5 | 1.08 ± 0.08 | 1.05 ± 0.06 | 1.07 ± 0.06 | 1.09 ± 0.05 |
| VRR_S_H_SAMECENTER | 112.0 ± 9.0 | 97.7 ± 10.1 | 104.0 ± 20.0 | 105.5 ± 22.9 | 102.4 ± 9.6 | 1.15 ± 0.15 | 1.08 ± 0.22 | 1.06 ± 0.25 | 1.09 ± 0.13 |
| VRR_D_G_SAMECENTER | 454.2 ± 3.1 | 408.0 ± 2.6 | 425.7 ± 7.0 | 423.9 ± 5.4 | 436.7 ± 18.1 | 1.11 ± 0.01 | 1.07 ± 0.02 | 1.07 ± 0.02 | 1.04 ± 0.04 |
| VRR_F_F_SAMECENTER | 521.8 ± 3.2 | 494.2 ± 1.8 | 485.6 ± 10.2 | 485.4 ± 2.4 | 478.3 ± 3.9 | 1.06 ± 0.01 | 1.07 ± 0.02 | 1.07 ± 0.01 | 1.09 ± 0.01 |
| VRR_G_D_SAMECENTER | 452.2 ± 5.9 | 421.8 ± 3.2 | 420.1 ± 3.0 | 418.1 ± 4.8 | 424.5 ± 12.1 | 1.07 ± 0.02 | 1.08 ± 0.02 | 1.08 ± 0.02 | 1.07 ± 0.03 |
| VRR_H_P_SAMECENTER | 305.6 ± 5.3 | 292.9 ± 2.1 | 297.4 ± 2.6 | 295.3 ± 1.3 | 289.4 ± 4.6 | 1.04 ± 0.02 | 1.03 ± 0.02 | 1.03 ± 0.02 | 1.06 ± 0.02 |
| VRR_I_S_SAMECENTER | 181.8 ± 5.7 | 174.2 ± 2.6 | 175.1 ± 2.1 | 175.0 ± 2.9 | 175.6 ± 1.7 | 1.04 ± 0.04 | 1.04 ± 0.03 | 1.04 ± 0.04 | 1.04 ± 0.03 |
| VRR_P_H_SAMECENTER | 314.9 ± 9.5 | 287.8 ± 2.3 | 299.9 ± 5.4 | 298.5 ± 3.8 | 306.0 ± 10.5 | 1.09 ± 0.03 | 1.05 ± 0.04 | 1.05 ± 0.03 | 1.03 ± 0.05 |
| VRR_S_I_SAMECENTER | 182.7 ± 11.9 | 173.7 ± 2.3 | 174.8 ± 2.2 | 174.9 ± 2.3 | 173.9 ± 1.9 | 1.05 ± 0.07 | 1.05 ± 0.07 | 1.04 ± 0.07 | 1.05 ± 0.07 |
| VRR_D_H_SAMECENTER | 807.6 ± 6.7 | 796.0 ± 5.9 | 770.3 ± 7.4 | 777.6 ± 10.6 | 782.0 ± 5.4 | 1.01 ± 0.01 | 1.05 ± 0.01 | 1.04 ± 0.02 | 1.03 ± 0.01 |
| VRR_F_G_SAMECENTER | 977.9 ± 9.5 | 957.0 ± 11.3 | 939.7 ± 15.4 | 936.8 ± 1.2 | 939.7 ± 1.0 | 1.02 ± 0.02 | 1.04 ± 0.02 | 1.04 ± 0.01 | 1.04 ± 0.01 |
| VRR_G_F_SAMECENTER | 971.9 ± 2.4 | 937.2 ± 5.8 | 935.8 ± 14.2 | 933.2 ± 5.6 | 925.1 ± 9.0 | 1.04 ± 0.01 | 1.04 ± 0.02 | 1.04 ± 0.01 | 1.05 ± 0.01 |
| VRR_H_D_SAMECENTER | 816.7 ± 5.1 | 793.0 ± 3.4 | 791.3 ± 5.5 | 776.4 ± 9.2 | 792.4 ± 9.7 | 1.03 ± 0.01 | 1.03 ± 0.01 | 1.05 ± 0.01 | 1.03 ± 0.01 |
| VRR_I_P_SAMECENTER | 536.0 ± 3.6 | 508.9 ± 11.7 | 511.4 ± 2.9 | 504.0 ± 4.3 | 507.6 ± 7.5 | 1.05 ± 0.03 | 1.05 ± 0.01 | 1.06 ± 0.01 | 1.06 ± 0.02 |
| VRR_J_S_SAMECENTER | 421.9 ± 14.1 | 431.9 ± 20.8 | 419.7 ± 18.3 | 423.0 ± 15.2 | 409.1 ± 28.1 | 0.98 ± 0.06 | 1.01 ± 0.06 | 1.00 ± 0.05 | 1.03 ± 0.08 |
| VRR_P_I_SAMECENTER | 547.5 ± 19.0 | 528.0 ± 21.2 | 532.9 ± 26.0 | 529.4 ± 25.7 | 529.7 ± 21.4 | 1.04 ± 0.06 | 1.03 ± 0.06 | 1.03 ± 0.06 | 1.03 ± 0.06 |
| VRR_S_J_SAMECENTER | 428.7 ± 9.3 | 429.5 ± 21.1 | 429.5 ± 16.3 | 426.0 ± 16.5 | 398.7 ± 18.6 | 1.00 ± 0.05 | 1.00 ± 0.04 | 1.01 ± 0.04 | 1.08 ± 0.06 |
| VRR_D_I_SAMECENTER | 1336.3 ± 15.4 | 1305.5 ± 4.1 | 1331.9 ± 65.4 | 1295.6 ± 8.2 | 1298.4 ± 18.0 | 1.02 ± 0.01 | 1.00 ± 0.05 | 1.03 ± 0.01 | 1.03 ± 0.02 |
| VRR_F_H_SAMECENTER | 1600.7 ± 25.1 | 1492.6 ± 38.4 | 1565.5 ± 6.3 | 1557.7 ± 6.2 | 1561.0 ± 9.2 | 1.07 ± 0.03 | 1.02 ± 0.02 | 1.03 ± 0.02 | 1.03 ± 0.02 |
| VRR_G_G_SAMECENTER | 1681.7 ± 3.4 | 1571.8 ± 8.5 | 1622.4 ± 12.7 | 1626.1 ± 8.5 | 1629.8 ± 4.7 | 1.07 ± 0.01 | 1.04 ± 0.01 | 1.03 ± 0.01 | 1.03 ± 0.00 |
| VRR_H_F_SAMECENTER | 1619.7 ± 25.9 | 1507.6 ± 22.1 | 1550.4 ± 32.2 | 1545.1 ± 28.0 | 1547.7 ± 27.2 | 1.07 ± 0.02 | 1.04 ± 0.03 | 1.05 ± 0.03 | 1.05 ± 0.02 |
| VRR_I_D_SAMECENTER | 1677.5 ± 561.8 | 1332.8 ± 22.5 | 1333.3 ± 7.9 | 1326.9 ± 9.2 | 1324.4 ± 4.8 | 1.26 ± 0.42 | 1.26 ± 0.42 | 1.26 ± 0.42 | 1.27 ± 0.42 |
| VRR_J_P_SAMECENTER | 943.7 ± 33.2 | 910.4 ± 27.7 | 908.7 ± 16.3 | 911.3 ± 16.1 | 912.4 ± 10.9 | 1.04 ± 0.05 | 1.04 ± 0.04 | 1.04 ± 0.04 | 1.03 ± 0.04 |
| VRR_K_S_SAMECENTER | 711.0 ± 6.8 | 698.9 ± 11.2 | 558.4 ± 5.2 | 462.3 ± 6.8 | 458.8 ± 6.9 | 1.02 ± 0.02 | 1.27 ± 0.02 | 1.54 ± 0.03 | 1.55 ± 0.03 |
| VRR_P_J_SAMECENTER | 981.5 ± 12.3 | 946.2 ± 17.6 | 1009.9 ± 7.5 | 993.4 ± 5.9 | 1012.2 ± 19.2 | 1.04 ± 0.02 | 0.97 ± 0.01 | 0.99 ± 0.01 | 0.97 ± 0.02 |
| VRR_S_K_SAMECENTER | 705.8 ± 21.4 | 697.6 ± 15.1 | 557.0 ± 12.8 | 455.7 ± 8.3 | 459.8 ± 8.9 | 1.01 ± 0.04 | 1.27 ± 0.05 | 1.55 ± 0.05 | 1.54 ± 0.06 |

### Per kernel: float, nprim = 2 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 125.4 ± 8.2 | 104.9 ± 5.7 | 106.0 ± 6.1 | 128.7 ± 6.6 | 116.7 ± 6.1 | 1.20 ± 0.10 | 1.18 ± 0.10 | 0.97 ± 0.08 | 1.08 ± 0.09 |
| HRR_D_P | 238.9 ± 3.9 | 230.8 ± 0.5 | 226.8 ± 10.3 | 261.7 ± 1.8 | 213.4 ± 6.3 | 1.04 ± 0.02 | 1.05 ± 0.05 | 0.91 ± 0.02 | 1.12 ± 0.04 |
| HRR_P_D | 249.9 ± 10.3 | 230.3 ± 6.0 | 221.5 ± 5.5 | 267.9 ± 9.7 | 217.2 ± 7.4 | 1.08 ± 0.05 | 1.13 ± 0.05 | 0.93 ± 0.05 | 1.15 ± 0.06 |
| HRR_D_D | 878.0 ± 24.8 | 687.4 ± 6.9 | 571.6 ± 18.7 | 575.9 ± 40.3 | 476.7 ± 7.7 | 1.28 ± 0.04 | 1.54 ± 0.07 | 1.52 ± 0.12 | 1.84 ± 0.06 |
| HRR_F_P | 540.6 ± 1.5 | 534.1 ± 2.3 | 453.9 ± 4.5 | 436.4 ± 3.2 | 399.3 ± 4.8 | 1.01 ± 0.01 | 1.19 ± 0.01 | 1.24 ± 0.01 | 1.35 ± 0.02 |
| HRR_P_F | 556.2 ± 16.7 | 522.6 ± 5.1 | 436.9 ± 8.0 | 455.1 ± 11.7 | 401.2 ± 2.7 | 1.06 ± 0.03 | 1.27 ± 0.04 | 1.22 ± 0.05 | 1.39 ± 0.04 |
| HRR_D_F | 1648.1 ± 153.6 | 1594.4 ± 27.4 | 1272.6 ± 6.2 | 1339.0 ± 17.3 | 992.5 ± 66.1 | 1.03 ± 0.10 | 1.30 ± 0.12 | 1.23 ± 0.12 | 1.66 ± 0.19 |
| HRR_F_D | 1513.2 ± 29.0 | 1591.8 ± 38.2 | 1294.5 ± 23.6 | 1313.5 ± 11.4 | 961.0 ± 10.1 | 0.95 ± 0.03 | 1.17 ± 0.03 | 1.15 ± 0.02 | 1.57 ± 0.03 |
| HRR_G_P | 1186.7 ± 31.9 | 1223.1 ± 19.4 | 889.1 ± 8.1 | 872.2 ± 40.1 | 746.6 ± 24.0 | 0.97 ± 0.03 | 1.33 ± 0.04 | 1.36 ± 0.07 | 1.59 ± 0.07 |
| HRR_P_G | 1164.1 ± 35.0 | 1164.7 ± 3.7 | 858.0 ± 7.9 | 826.6 ± 19.8 | 758.8 ± 34.9 | 1.00 ± 0.03 | 1.36 ± 0.04 | 1.41 ± 0.05 | 1.53 ± 0.08 |
| HRR_D_G | 2884.9 ± 26.5 | 2731.8 ± 36.7 | 2341.7 ± 255.7 | 1972.2 ± 53.9 | 1763.9 ± 28.4 | 1.06 ± 0.02 | 1.23 ± 0.13 | 1.46 ± 0.04 | 1.64 ± 0.03 |
| HRR_F_F | 3233.8 ± 83.1 | 3105.4 ± 57.8 | 2450.8 ± 21.3 | 2225.0 ± 28.6 | 1915.5 ± 36.5 | 1.04 ± 0.03 | 1.32 ± 0.04 | 1.45 ± 0.04 | 1.69 ± 0.05 |
| HRR_G_D | 2783.0 ± 41.9 | 2667.5 ± 68.5 | 2113.7 ± 71.3 | 1972.0 ± 97.8 | 1732.4 ± 38.1 | 1.04 ± 0.03 | 1.32 ± 0.05 | 1.41 ± 0.07 | 1.61 ± 0.04 |
| HRR_H_P | 2153.5 ± 45.2 | 2198.1 ± 37.9 | 1593.1 ± 19.0 | 1477.3 ± 18.0 | 1223.8 ± 3.0 | 0.98 ± 0.03 | 1.35 ± 0.03 | 1.46 ± 0.04 | 1.76 ± 0.04 |
| HRR_P_H | 2189.3 ± 17.9 | 2230.5 ± 79.6 | 1556.4 ± 7.2 | 1469.2 ± 21.2 | 1337.1 ± 14.8 | 0.98 ± 0.04 | 1.41 ± 0.01 | 1.49 ± 0.02 | 1.64 ± 0.02 |
| HRR_D_H | 4929.1 ± 53.3 | 4795.9 ± 467.6 | 3629.1 ± 65.4 | 3496.8 ± 53.4 | 3220.6 ± 17.0 | 1.03 ± 0.10 | 1.36 ± 0.03 | 1.41 ± 0.03 | 1.53 ± 0.02 |
| HRR_F_G | 7857.1 ± 76.4 | 5927.8 ± 48.1 | 4932.5 ± 159.0 | 4486.3 ± 74.5 | 4058.8 ± 37.8 | 1.33 ± 0.02 | 1.59 ± 0.05 | 1.75 ± 0.03 | 1.94 ± 0.03 |
| HRR_G_F | 8228.3 ± 88.7 | 5698.3 ± 60.1 | 4570.2 ± 237.6 | 4178.0 ± 55.6 | 3653.3 ± 75.0 | 1.44 ± 0.02 | 1.80 ± 0.10 | 1.97 ± 0.03 | 2.25 ± 0.05 |
| HRR_H_D | 4614.8 ± 69.3 | 4384.8 ± 52.5 | 3353.9 ± 27.0 | 3273.8 ± 64.6 | 3023.1 ± 79.3 | 1.05 ± 0.02 | 1.38 ± 0.02 | 1.41 ± 0.03 | 1.53 ± 0.05 |
| HRR_I_P | 3710.9 ± 33.7 | 3617.8 ± 60.1 | 2481.5 ± 41.3 | 2262.8 ± 26.8 | 1893.4 ± 2.7 | 1.03 ± 0.02 | 1.50 ± 0.03 | 1.64 ± 0.02 | 1.96 ± 0.02 |
| HRR_P_I | 3777.2 ± 95.9 | 3631.1 ± 88.9 | 2468.4 ± 11.0 | 2303.3 ± 129.9 | 2124.8 ± 18.9 | 1.04 ± 0.04 | 1.53 ± 0.04 | 1.64 ± 0.10 | 1.78 ± 0.05 |
| HRR_D_I | 10911.8 ± 100.1 | 8334.9 ± 129.7 | 6106.4 ± 246.3 | 5887.4 ± 201.1 | 5265.8 ± 699.4 | 1.31 ± 0.02 | 1.79 ± 0.07 | 1.85 ± 0.07 | 2.07 ± 0.28 |
| HRR_F_H | 12230.8 ± 31.9 | 9009.8 ± 128.0 | 7971.5 ± 2050.8 | 6535.9 ± 108.1 | 7028.7 ± 1800.1 | 1.36 ± 0.02 | 1.53 ± 0.39 | 1.87 ± 0.03 | 1.74 ± 0.45 |
| HRR_G_G | 13303.5 ± 609.7 | 9915.1 ± 96.5 | 8362.9 ± 148.8 | 7988.8 ± 33.6 | 7375.8 ± 58.0 | 1.34 ± 0.06 | 1.59 ± 0.08 | 1.67 ± 0.08 | 1.80 ± 0.08 |
| HRR_H_F | 12223.5 ± 195.0 | 9429.1 ± 359.1 | 6647.9 ± 88.7 | 6461.5 ± 188.8 | 6171.4 ± 92.7 | 1.30 ± 0.05 | 1.84 ± 0.04 | 1.89 ± 0.06 | 1.98 ± 0.04 |
| HRR_I_D | 11202.1 ± 101.8 | 7634.6 ± 53.0 | 5915.6 ± 359.5 | 5500.8 ± 52.7 | 4464.4 ± 42.7 | 1.47 ± 0.02 | 1.89 ± 0.12 | 2.04 ± 0.03 | 2.51 ± 0.03 |
| HRR_J_P | 6022.4 ± 91.6 | 6022.7 ± 117.6 | 3680.8 ± 77.7 | 3473.7 ± 67.3 | 3309.5 ± 27.1 | 1.00 ± 0.02 | 1.64 ± 0.04 | 1.73 ± 0.04 | 1.82 ± 0.03 |
| HRR_P_J | 6113.0 ± 63.7 | 6102.2 ± 204.9 | 3652.9 ± 25.0 | 3484.0 ± 8.1 | 3776.8 ± 967.8 | 1.00 ± 0.04 | 1.67 ± 0.02 | 1.75 ± 0.02 | 1.62 ± 0.42 |
| HRR_P_P_SAMECENTER | 96.8 ± 0.3 | 94.8 ± 1.0 | 94.6 ± 0.6 | 94.8 ± 1.2 | 111.4 ± 2.1 | 1.02 ± 0.01 | 1.02 ± 0.01 | 1.02 ± 0.01 | 0.87 ± 0.02 |
| HRR_D_P_SAMECENTER | 151.6 ± 8.5 | 147.8 ± 7.4 | 152.0 ± 8.5 | 150.0 ± 9.4 | 142.4 ± 2.8 | 1.03 ± 0.08 | 1.00 ± 0.08 | 1.01 ± 0.08 | 1.06 ± 0.06 |
| HRR_P_D_SAMECENTER | 155.0 ± 7.9 | 152.2 ± 11.8 | 149.2 ± 12.4 | 148.4 ± 10.5 | 141.5 ± 4.1 | 1.02 ± 0.09 | 1.04 ± 0.10 | 1.04 ± 0.09 | 1.10 ± 0.06 |
| HRR_D_D_SAMECENTER | 229.3 ± 2.4 | 225.3 ± 3.8 | 231.3 ± 8.3 | 230.8 ± 7.7 | 222.2 ± 4.6 | 1.02 ± 0.02 | 0.99 ± 0.04 | 0.99 ± 0.03 | 1.03 ± 0.02 |
| HRR_F_P_SAMECENTER | 224.3 ± 5.2 | 213.4 ± 4.6 | 224.0 ± 6.8 | 223.2 ± 8.1 | 213.2 ± 7.3 | 1.05 ± 0.03 | 1.00 ± 0.04 | 1.00 ± 0.04 | 1.05 ± 0.04 |
| HRR_P_F_SAMECENTER | 217.9 ± 12.0 | 209.7 ± 7.6 | 214.2 ± 4.9 | 213.9 ± 1.7 | 204.7 ± 1.9 | 1.04 ± 0.07 | 1.02 ± 0.06 | 1.02 ± 0.06 | 1.06 ± 0.06 |
| HRR_D_F_SAMECENTER | 440.9 ± 11.3 | 425.0 ± 8.4 | 414.9 ± 6.0 | 414.9 ± 8.2 | 388.2 ± 2.9 | 1.04 ± 0.03 | 1.06 ± 0.03 | 1.06 ± 0.03 | 1.14 ± 0.03 |
| HRR_F_D_SAMECENTER | 448.4 ± 26.5 | 432.7 ± 17.4 | 422.6 ± 21.2 | 421.3 ± 22.9 | 384.6 ± 7.2 | 1.04 ± 0.07 | 1.06 ± 0.08 | 1.06 ± 0.09 | 1.17 ± 0.07 |
| HRR_G_P_SAMECENTER | 364.2 ± 11.5 | 366.8 ± 5.7 | 374.7 ± 10.6 | 375.1 ± 10.5 | 340.4 ± 3.7 | 0.99 ± 0.04 | 0.97 ± 0.04 | 0.97 ± 0.04 | 1.07 ± 0.04 |
| HRR_P_G_SAMECENTER | 363.6 ± 7.2 | 366.8 ± 10.3 | 369.2 ± 8.7 | 375.7 ± 9.0 | 334.1 ± 5.7 | 0.99 ± 0.03 | 0.98 ± 0.03 | 0.97 ± 0.03 | 1.09 ± 0.03 |
| HRR_D_G_SAMECENTER | 793.7 ± 26.3 | 798.8 ± 24.9 | 822.4 ± 10.8 | 821.2 ± 12.8 | 763.1 ± 19.3 | 0.99 ± 0.05 | 0.97 ± 0.03 | 0.97 ± 0.04 | 1.04 ± 0.04 |
| HRR_F_F_SAMECENTER | 862.0 ± 10.2 | 855.1 ± 6.8 | 862.3 ± 5.1 | 858.7 ± 18.1 | 823.4 ± 11.4 | 1.01 ± 0.01 | 1.00 ± 0.01 | 1.00 ± 0.02 | 1.05 ± 0.02 |
| HRR_G_D_SAMECENTER | 810.4 ± 17.6 | 804.2 ± 6.6 | 811.6 ± 1.2 | 809.0 ± 4.6 | 754.4 ± 11.3 | 1.01 ± 0.02 | 1.00 ± 0.02 | 1.00 ± 0.02 | 1.07 ± 0.03 |
| HRR_H_P_SAMECENTER | 634.4 ± 31.7 | 638.6 ± 30.9 | 643.6 ± 28.4 | 639.8 ± 32.4 | 568.1 ± 5.2 | 0.99 ± 0.07 | 0.99 ± 0.07 | 0.99 ± 0.07 | 1.12 ± 0.06 |
| HRR_P_H_SAMECENTER | 634.5 ± 15.5 | 650.1 ± 29.0 | 660.2 ± 34.2 | 670.5 ± 28.6 | 585.6 ± 14.5 | 0.98 ± 0.05 | 0.96 ± 0.05 | 0.95 ± 0.05 | 1.08 ± 0.04 |
| HRR_D_H_SAMECENTER | 1426.8 ± 20.8 | 1451.3 ± 25.8 | 1459.6 ± 13.8 | 1462.1 ± 20.6 | 1243.8 ± 7.3 | 0.98 ± 0.02 | 0.98 ± 0.02 | 0.98 ± 0.02 | 1.15 ± 0.02 |
| HRR_F_G_SAMECENTER | 1563.8 ± 40.8 | 1583.2 ± 29.2 | 1595.1 ± 16.4 | 1612.9 ± 9.9 | 1656.5 ± 23.9 | 0.99 ± 0.03 | 0.98 ± 0.03 | 0.97 ± 0.03 | 0.94 ± 0.03 |
| HRR_G_F_SAMECENTER | 1551.5 ± 39.1 | 1566.3 ± 40.0 | 1583.2 ± 38.5 | 1598.9 ± 44.2 | 1564.3 ± 19.7 | 0.99 ± 0.04 | 0.98 ± 0.03 | 0.97 ± 0.04 | 0.99 ± 0.03 |
| HRR_H_D_SAMECENTER | 1472.8 ± 1.9 | 1467.2 ± 17.3 | 1488.2 ± 7.9 | 1480.5 ± 10.8 | 1272.5 ± 23.6 | 1.00 ± 0.01 | 0.99 ± 0.01 | 0.99 ± 0.01 | 1.16 ± 0.02 |
| HRR_I_P_SAMECENTER | 1227.6 ± 50.4 | 1235.2 ± 44.7 | 1249.9 ± 39.8 | 1258.2 ± 43.6 | 961.8 ± 29.6 | 0.99 ± 0.05 | 0.98 ± 0.05 | 0.98 ± 0.05 | 1.28 ± 0.07 |
| HRR_P_I_SAMECENTER | 1234.2 ± 42.0 | 1356.3 ± 139.8 | 1263.1 ± 38.0 | 1257.3 ± 38.8 | 966.0 ± 21.9 | 0.91 ± 0.10 | 0.98 ± 0.04 | 0.98 ± 0.05 | 1.28 ± 0.05 |
| HRR_D_I_SAMECENTER | 2247.4 ± 34.6 | 2265.1 ± 45.8 | 2021.1 ± 14.6 | 1805.7 ± 3.9 | 1873.6 ± 10.7 | 0.99 ± 0.03 | 1.11 ± 0.02 | 1.24 ± 0.02 | 1.20 ± 0.02 |
| HRR_F_H_SAMECENTER | 3214.0 ± 27.0 | 3213.4 ± 97.2 | 2717.1 ± 23.6 | 2426.6 ± 23.7 | 2261.8 ± 418.8 | 1.00 ± 0.03 | 1.18 ± 0.01 | 1.32 ± 0.02 | 1.42 ± 0.26 |
| HRR_G_G_SAMECENTER | 3301.8 ± 5.8 | 3124.5 ± 72.5 | 2719.9 ± 9.0 | 2533.6 ± 14.8 | 2194.7 ± 129.0 | 1.06 ± 0.02 | 1.21 ± 0.00 | 1.30 ± 0.01 | 1.50 ± 0.09 |
| HRR_H_F_SAMECENTER | 3124.2 ± 75.3 | 2932.7 ± 5.9 | 2670.9 ± 41.7 | 2419.3 ± 3.0 | 2027.1 ± 26.8 | 1.07 ± 0.03 | 1.17 ± 0.03 | 1.29 ± 0.03 | 1.54 ± 0.04 |
| HRR_I_D_SAMECENTER | 2263.0 ± 48.7 | 2252.2 ± 35.8 | 2016.0 ± 38.5 | 1809.2 ± 47.3 | 1873.1 ± 32.8 | 1.00 ± 0.03 | 1.12 ± 0.03 | 1.25 ± 0.04 | 1.21 ± 0.03 |
| HRR_J_P_SAMECENTER | 1882.7 ± 10.8 | 1922.5 ± 6.0 | 1666.6 ± 4.7 | 1564.7 ± 74.9 | 1497.7 ± 33.9 | 0.98 ± 0.01 | 1.13 ± 0.01 | 1.20 ± 0.06 | 1.26 ± 0.03 |
| HRR_P_J_SAMECENTER | 1902.6 ± 45.0 | 1910.3 ± 33.3 | 1690.8 ± 31.3 | 1513.2 ± 1.2 | 1502.1 ± 17.4 | 1.00 ± 0.03 | 1.13 ± 0.03 | 1.26 ± 0.03 | 1.27 ± 0.03 |
| VRR_P_S | 57.0 ± 0.1 | 54.1 ± 2.7 | 52.1 ± 0.3 | 56.1 ± 0.4 | 56.6 ± 0.3 | 1.05 ± 0.05 | 1.09 ± 0.01 | 1.02 ± 0.01 | 1.01 ± 0.01 |
| VRR_S_P | 56.7 ± 1.0 | 49.6 ± 4.2 | 50.0 ± 3.9 | 53.9 ± 4.2 | 54.3 ± 2.8 | 1.14 ± 0.10 | 1.13 ± 0.09 | 1.05 ± 0.08 | 1.04 ± 0.06 |
| VRR_D_S | 70.9 ± 8.1 | 66.8 ± 8.0 | 69.5 ± 6.4 | 75.1 ± 7.0 | 75.7 ± 7.7 | 1.06 ± 0.18 | 1.02 ± 0.15 | 0.94 ± 0.14 | 0.94 ± 0.14 |
| VRR_P_P | 111.0 ± 3.2 | 89.5 ± 3.2 | 88.5 ± 1.2 | 102.1 ± 6.8 | 101.3 ± 4.6 | 1.24 ± 0.06 | 1.25 ± 0.04 | 1.09 ± 0.08 | 1.10 ± 0.06 |
| VRR_S_D | 76.8 ± 9.1 | 74.1 ± 7.7 | 72.3 ± 8.6 | 79.4 ± 8.4 | 80.0 ± 8.2 | 1.04 ± 0.16 | 1.06 ± 0.18 | 0.97 ± 0.15 | 0.96 ± 0.15 |
| VRR_D_P | 299.3 ± 1.5 | 214.2 ± 6.2 | 201.7 ± 6.0 | 217.4 ± 18.5 | 221.0 ± 16.7 | 1.40 ± 0.04 | 1.48 ± 0.05 | 1.38 ± 0.12 | 1.35 ± 0.10 |
| VRR_F_S | 158.7 ± 1.8 | 162.5 ± 4.0 | 140.6 ± 1.3 | 141.2 ± 1.4 | 140.8 ± 1.2 | 0.98 ± 0.03 | 1.13 ± 0.02 | 1.12 ± 0.02 | 1.13 ± 0.02 |
| VRR_P_D | 268.9 ± 7.3 | 210.0 ± 2.0 | 214.8 ± 9.1 | 219.5 ± 6.9 | 218.3 ± 4.8 | 1.28 ± 0.04 | 1.25 ± 0.06 | 1.23 ± 0.05 | 1.23 ± 0.04 |
| VRR_S_F | 161.4 ± 4.6 | 162.8 ± 4.3 | 144.3 ± 3.0 | 141.5 ± 2.0 | 141.5 ± 1.7 | 0.99 ± 0.04 | 1.12 ± 0.04 | 1.14 ± 0.04 | 1.14 ± 0.04 |
| VRR_D_D | 1203.8 ± 33.7 | 883.7 ± 6.6 | 664.7 ± 11.7 | 586.4 ± 16.5 | 579.1 ± 16.0 | 1.36 ± 0.04 | 1.81 ± 0.06 | 2.05 ± 0.08 | 2.08 ± 0.08 |
| VRR_F_P | 1042.2 ± 48.0 | 501.6 ± 6.6 | 424.0 ± 6.1 | 405.9 ± 7.2 | 408.2 ± 10.0 | 2.08 ± 0.10 | 2.46 ± 0.12 | 2.57 ± 0.13 | 2.55 ± 0.13 |
| VRR_G_S | 352.7 ± 6.6 | 366.3 ± 6.1 | 278.8 ± 1.8 | 288.5 ± 3.1 | 287.7 ± 3.0 | 0.96 ± 0.02 | 1.26 ± 0.02 | 1.22 ± 0.03 | 1.23 ± 0.03 |
| VRR_P_F | 890.0 ± 54.9 | 537.7 ± 8.3 | 507.3 ± 5.1 | 457.3 ± 12.8 | 452.9 ± 11.4 | 1.66 ± 0.11 | 1.75 ± 0.11 | 1.95 ± 0.13 | 1.97 ± 0.13 |
| VRR_S_G | 361.4 ± 3.8 | 368.9 ± 3.9 | 285.8 ± 4.2 | 287.2 ± 1.8 | 288.5 ± 2.2 | 0.98 ± 0.01 | 1.26 ± 0.02 | 1.26 ± 0.02 | 1.25 ± 0.02 |
| VRR_D_F | 3055.6 ± 18.3 | 1765.5 ± 18.7 | 1384.8 ± 28.4 | 1369.5 ± 14.4 | 1312.5 ± 19.6 | 1.73 ± 0.02 | 2.21 ± 0.05 | 2.23 ± 0.03 | 2.33 ± 0.04 |
| VRR_F_D | 3285.4 ± 33.9 | 1792.4 ± 53.5 | 1288.0 ± 107.8 | 1121.7 ± 10.5 | 1103.4 ± 11.1 | 1.83 ± 0.06 | 2.55 ± 0.22 | 2.93 ± 0.04 | 2.98 ± 0.04 |
| VRR_G_P | 3190.9 ± 1302.8 | 1199.0 ± 12.7 | 826.1 ± 9.9 | 749.6 ± 6.1 | 750.9 ± 10.8 | 2.66 ± 1.09 | 3.86 ± 1.58 | 4.26 ± 1.74 | 4.25 ± 1.74 |
| VRR_H_S | 778.0 ± 36.4 | 765.3 ± 5.1 | 540.3 ± 9.9 | 531.1 ± 2.6 | 535.4 ± 5.2 | 1.02 ± 0.05 | 1.44 ± 0.07 | 1.46 ± 0.07 | 1.45 ± 0.07 |
| VRR_P_G | 1918.4 ± 41.0 | 1209.4 ± 57.2 | 1074.8 ± 38.6 | 983.7 ± 12.7 | 975.5 ± 13.5 | 1.59 ± 0.08 | 1.78 ± 0.07 | 1.95 ± 0.05 | 1.97 ± 0.05 |
| VRR_S_H | 807.9 ± 13.7 | 767.9 ± 8.0 | 534.3 ± 3.9 | 530.5 ± 1.3 | 533.2 ± 4.9 | 1.05 ± 0.02 | 1.51 ± 0.03 | 1.52 ± 0.03 | 1.52 ± 0.03 |
| VRR_D_G | 6031.7 ± 113.7 | 3304.7 ± 22.1 | 2935.0 ± 10.7 | 2937.0 ± 15.7 | 2984.6 ± 98.4 | 1.83 ± 0.04 | 2.06 ± 0.04 | 2.05 ± 0.04 | 2.02 ± 0.08 |
| VRR_F_F | 9007.1 ± 1432.1 | 4644.0 ± 39.0 | 2843.8 ± 321.3 | 2697.5 ± 12.6 | 2713.1 ± 8.1 | 1.94 ± 0.31 | 3.17 ± 0.62 | 3.34 ± 0.53 | 3.32 ± 0.53 |
| VRR_G_D | 8301.3 ± 625.3 | 3263.9 ± 14.8 | 2232.8 ± 60.2 | 2107.7 ± 35.9 | 2060.2 ± 32.3 | 2.54 ± 0.19 | 3.72 ± 0.30 | 3.94 ± 0.30 | 4.03 ± 0.31 |
| VRR_H_P | 5052.3 ± 146.7 | 2116.1 ± 7.3 | 1441.3 ± 10.0 | 1219.6 ± 15.0 | 1198.6 ± 6.4 | 2.39 ± 0.07 | 3.51 ± 0.10 | 4.14 ± 0.13 | 4.22 ± 0.12 |
| VRR_I_S | 1586.1 ± 21.8 | 1491.7 ± 36.7 | 931.6 ± 9.3 | 845.9 ± 4.9 | 853.2 ± 10.1 | 1.06 ± 0.03 | 1.70 ± 0.03 | 1.88 ± 0.03 | 1.86 ± 0.03 |
| VRR_P_H | 3691.3 ± 47.4 | 2066.6 ± 71.5 | 1798.9 ± 30.2 | 1622.7 ± 9.6 | 1621.3 ± 11.6 | 1.79 ± 0.07 | 2.05 ± 0.04 | 2.27 ± 0.03 | 2.28 ± 0.03 |
| VRR_S_I | 1551.5 ± 28.3 | 1484.7 ± 19.9 | 923.1 ± 8.7 | 848.8 ± 2.8 | 857.4 ± 5.1 | 1.04 ± 0.02 | 1.68 ± 0.03 | 1.83 ± 0.03 | 1.81 ± 0.03 |
| VRR_D_H | 13426.2 ± 25.2 | 5007.9 ± 11.4 | 5392.1 ± 450.3 | 5089.7 ± 15.0 | 5086.4 ± 21.1 | 2.68 ± 0.01 | 2.49 ± 0.21 | 2.64 ± 0.01 | 2.64 ± 0.01 |
| VRR_F_G | 19539.6 ± 55.7 | 10092.9 ± 383.2 | 4961.4 ± 14.8 | 4827.1 ± 47.8 | 4860.6 ± 39.2 | 1.94 ± 0.07 | 3.94 ± 0.02 | 4.05 ± 0.04 | 4.02 ± 0.03 |
| VRR_G_F | 23601.7 ± 79.4 | 10605.4 ± 25.0 | 4192.7 ± 24.2 | 4135.0 ± 68.5 | 4139.1 ± 71.3 | 2.23 ± 0.01 | 5.63 ± 0.04 | 5.71 ± 0.10 | 5.70 ± 0.10 |
| VRR_H_D | 19980.2 ± 19.1 | 5079.4 ± 42.3 | 3414.9 ± 60.2 | 3260.7 ± 20.4 | 3236.6 ± 22.1 | 3.93 ± 0.03 | 5.85 ± 0.10 | 6.13 ± 0.04 | 6.17 ± 0.04 |
| VRR_I_P | 12152.6 ± 41.8 | 4017.2 ± 729.4 | 2288.8 ± 24.7 | 1999.8 ± 16.6 | 1974.8 ± 32.2 | 3.03 ± 0.55 | 5.31 ± 0.06 | 6.08 ± 0.05 | 6.15 ± 0.10 |
| VRR_J_S | 2808.8 ± 70.5 | 2714.2 ± 12.8 | 1560.2 ± 5.1 | 1343.7 ± 4.8 | 1344.7 ± 8.5 | 1.03 ± 0.03 | 1.80 ± 0.05 | 2.09 ± 0.05 | 2.09 ± 0.05 |
| VRR_P_I | 7772.4 ± 1638.3 | 3725.0 ± 23.1 | 2853.1 ± 37.1 | 2525.3 ± 16.9 | 2538.0 ± 4.5 | 2.09 ± 0.44 | 2.72 ± 0.58 | 3.08 ± 0.65 | 3.06 ± 0.65 |
| VRR_S_J | 2827.4 ± 24.3 | 2807.1 ± 20.9 | 1548.1 ± 4.0 | 1339.4 ± 2.2 | 1349.7 ± 6.8 | 1.01 ± 0.01 | 1.83 ± 0.02 | 2.11 ± 0.02 | 2.09 ± 0.02 |
| VRR_D_I | 24960.0 ± 138.6 | 8255.2 ± 73.5 | 7444.2 ± 164.8 | 7618.7 ± 131.2 | 7980.8 ± 813.3 | 3.02 ± 0.03 | 3.35 ± 0.08 | 3.28 ± 0.06 | 3.13 ± 0.32 |
| VRR_F_H | 43036.6 ± 8081.9 | 18451.5 ± 3873.3 | 9711.0 ± 312.5 | 9344.9 ± 19.0 | 9927.6 ± 49.3 | 2.33 ± 0.66 | 4.43 ± 0.84 | 4.61 ± 0.86 | 4.34 ± 0.81 |
| VRR_G_G | 46883.7 ± 2714.6 | 25625.7 ± 155.7 | 7937.0 ± 228.4 | 7719.8 ± 138.3 | 7930.0 ± 413.0 | 1.83 ± 0.11 | 5.91 ± 0.38 | 6.07 ± 0.37 | 5.91 ± 0.46 |
| VRR_H_F | 44107.0 ± 148.4 | 17017.9 ± 1318.7 | 6427.9 ± 59.6 | 6206.3 ± 32.2 | 6609.5 ± 617.3 | 2.59 ± 0.20 | 6.86 ± 0.07 | 7.11 ± 0.04 | 6.67 ± 0.62 |
| VRR_I_D | 37785.7 ± 43.2 | 8852.3 ± 654.6 | 6046.4 ± 1722.1 | 4582.7 ± 27.6 | 4594.2 ± 19.0 | 4.27 ± 0.32 | 6.25 ± 1.78 | 8.25 ± 0.05 | 8.22 ± 0.04 |
| VRR_J_P | 20907.6 ± 458.6 | 5757.0 ± 51.3 | 3496.1 ± 25.1 | 3007.7 ± 26.8 | 2946.7 ± 33.9 | 3.63 ± 0.09 | 5.98 ± 0.14 | 6.95 ± 0.16 | 7.10 ± 0.18 |
| VRR_K_S | 4486.3 ± 30.5 | 4432.8 ± 14.5 | 2207.9 ± 23.5 | 1976.6 ± 9.0 | 1973.3 ± 10.9 | 1.01 ± 0.01 | 2.03 ± 0.03 | 2.27 ± 0.02 | 2.27 ± 0.02 |
| VRR_P_J | 13557.2 ± 18.3 | 5924.1 ± 32.4 | 4000.6 ± 78.4 | 3695.8 ± 30.1 | 3682.9 ± 45.4 | 2.29 ± 0.01 | 3.39 ± 0.07 | 3.67 ± 0.03 | 3.68 ± 0.05 |
| VRR_S_K | 4513.3 ± 64.1 | 4386.5 ± 16.3 | 2195.2 ± 13.5 | 1967.5 ± 15.2 | 1981.1 ± 9.7 | 1.03 ± 0.02 | 2.06 ± 0.03 | 2.29 ± 0.04 | 2.28 ± 0.03 |
| VRR_P_S_SAMECENTER | 46.9 ± 2.1 | 47.9 ± 1.9 | 47.0 ± 1.9 | 47.2 ± 1.9 | 47.9 ± 1.3 | 0.98 ± 0.06 | 1.00 ± 0.06 | 0.99 ± 0.06 | 0.98 ± 0.05 |
| VRR_S_P_SAMECENTER | 47.2 ± 0.6 | 47.2 ± 0.8 | 47.8 ± 0.6 | 47.9 ± 0.6 | 47.2 ± 0.6 | 1.00 ± 0.02 | 0.99 ± 0.02 | 0.98 ± 0.02 | 1.00 ± 0.02 |
| VRR_D_S_SAMECENTER | 69.4 ± 6.1 | 66.9 ± 7.2 | 66.5 ± 7.4 | 66.3 ± 7.8 | 66.0 ± 7.3 | 1.04 ± 0.14 | 1.04 ± 0.15 | 1.05 ± 0.15 | 1.05 ± 0.15 |
| VRR_P_P_SAMECENTER | 85.2 ± 5.2 | 79.0 ± 9.3 | 82.1 ± 8.7 | 83.2 ± 8.6 | 80.3 ± 6.6 | 1.08 ± 0.14 | 1.04 ± 0.13 | 1.02 ± 0.12 | 1.06 ± 0.11 |
| VRR_S_D_SAMECENTER | 76.8 ± 1.2 | 76.5 ± 0.9 | 76.3 ± 0.2 | 76.2 ± 1.5 | 78.0 ± 2.9 | 1.00 ± 0.02 | 1.01 ± 0.02 | 1.01 ± 0.03 | 0.98 ± 0.04 |
| VRR_D_P_SAMECENTER | 132.9 ± 12.5 | 145.1 ± 14.2 | 144.2 ± 14.7 | 146.7 ± 16.9 | 142.9 ± 14.6 | 0.92 ± 0.12 | 0.92 ± 0.13 | 0.91 ± 0.13 | 0.93 ± 0.13 |
| VRR_F_S_SAMECENTER | 118.4 ± 13.9 | 112.9 ± 9.6 | 114.3 ± 11.8 | 114.8 ± 12.3 | 114.0 ± 12.9 | 1.05 ± 0.15 | 1.04 ± 0.16 | 1.03 ± 0.16 | 1.04 ± 0.17 |
| VRR_P_D_SAMECENTER | 139.2 ± 17.2 | 145.4 ± 18.2 | 142.7 ± 15.1 | 144.5 ± 15.8 | 144.2 ± 15.2 | 0.96 ± 0.17 | 0.98 ± 0.16 | 0.96 ± 0.16 | 0.97 ± 0.16 |
| VRR_S_F_SAMECENTER | 112.3 ± 6.5 | 111.5 ± 4.5 | 112.9 ± 2.8 | 112.2 ± 1.6 | 111.4 ± 1.8 | 1.01 ± 0.07 | 0.99 ± 0.06 | 1.00 ± 0.06 | 1.01 ± 0.06 |
| VRR_D_D_SAMECENTER | 273.9 ± 8.2 | 266.9 ± 1.4 | 272.9 ± 8.2 | 267.3 ± 5.1 | 264.1 ± 5.0 | 1.03 ± 0.03 | 1.00 ± 0.04 | 1.02 ± 0.04 | 1.04 ± 0.04 |
| VRR_F_P_SAMECENTER | 226.4 ± 16.5 | 235.7 ± 13.8 | 225.5 ± 20.0 | 224.1 ± 17.6 | 227.0 ± 7.0 | 0.96 ± 0.09 | 1.00 ± 0.12 | 1.01 ± 0.11 | 1.00 ± 0.08 |
| VRR_G_S_SAMECENTER | 137.6 ± 1.6 | 138.8 ± 5.0 | 138.6 ± 5.4 | 140.2 ± 5.3 | 127.2 ± 2.6 | 0.99 ± 0.04 | 0.99 ± 0.04 | 0.98 ± 0.04 | 1.08 ± 0.03 |
| VRR_P_F_SAMECENTER | 228.2 ± 25.1 | 229.2 ± 11.3 | 222.2 ± 12.5 | 220.6 ± 13.7 | 216.2 ± 11.5 | 1.00 ± 0.12 | 1.03 ± 0.13 | 1.03 ± 0.13 | 1.06 ± 0.13 |
| VRR_S_G_SAMECENTER | 140.0 ± 1.2 | 139.6 ± 3.3 | 140.7 ± 0.5 | 137.9 ± 4.2 | 128.3 ± 2.0 | 1.00 ± 0.03 | 1.00 ± 0.01 | 1.02 ± 0.03 | 1.09 ± 0.02 |
| VRR_D_F_SAMECENTER | 551.5 ± 50.1 | 554.2 ± 51.3 | 550.9 ± 41.9 | 557.2 ± 49.3 | 548.6 ± 46.1 | 1.00 ± 0.13 | 1.00 ± 0.12 | 0.99 ± 0.13 | 1.01 ± 0.12 |
| VRR_F_D_SAMECENTER | 524.9 ± 29.5 | 524.0 ± 25.0 | 526.2 ± 32.6 | 523.5 ± 29.8 | 519.1 ± 22.7 | 1.00 ± 0.07 | 1.00 ± 0.08 | 1.00 ± 0.08 | 1.01 ± 0.07 |
| VRR_G_P_SAMECENTER | 379.2 ± 16.9 | 368.5 ± 16.7 | 376.1 ± 10.6 | 373.2 ± 8.3 | 366.7 ± 18.1 | 1.03 ± 0.07 | 1.01 ± 0.05 | 1.02 ± 0.05 | 1.03 ± 0.07 |
| VRR_H_S_SAMECENTER | 233.4 ± 9.6 | 229.9 ± 10.2 | 235.8 ± 9.6 | 235.9 ± 9.8 | 230.4 ± 12.3 | 1.02 ± 0.06 | 0.99 ± 0.06 | 0.99 ± 0.06 | 1.01 ± 0.07 |
| VRR_P_G_SAMECENTER | 386.7 ± 31.6 | 380.3 ± 37.5 | 377.8 ± 29.3 | 376.7 ± 34.3 | 369.3 ± 23.0 | 1.02 ± 0.13 | 1.02 ± 0.12 | 1.03 ± 0.13 | 1.05 ± 0.11 |
| VRR_S_H_SAMECENTER | 236.4 ± 5.5 | 228.5 ± 6.7 | 233.9 ± 10.5 | 234.6 ± 9.2 | 228.9 ± 6.1 | 1.03 ± 0.04 | 1.01 ± 0.05 | 1.01 ± 0.05 | 1.03 ± 0.04 |
| VRR_D_G_SAMECENTER | 978.6 ± 18.0 | 1000.5 ± 17.7 | 1001.7 ± 21.4 | 1011.7 ± 12.9 | 1000.9 ± 28.9 | 0.98 ± 0.02 | 0.98 ± 0.03 | 0.97 ± 0.02 | 0.98 ± 0.03 |
| VRR_F_F_SAMECENTER | 1089.2 ± 18.2 | 1094.7 ± 17.3 | 1079.6 ± 13.9 | 1091.9 ± 15.7 | 1081.3 ± 17.8 | 0.99 ± 0.02 | 1.01 ± 0.02 | 1.00 ± 0.02 | 1.01 ± 0.02 |
| VRR_G_D_SAMECENTER | 959.6 ± 6.7 | 981.7 ± 7.7 | 983.5 ± 7.8 | 985.8 ± 12.3 | 977.1 ± 16.3 | 0.98 ± 0.01 | 0.98 ± 0.01 | 0.97 ± 0.01 | 0.98 ± 0.02 |
| VRR_H_P_SAMECENTER | 698.1 ± 31.6 | 730.5 ± 46.2 | 727.8 ± 36.2 | 731.6 ± 41.4 | 721.8 ± 34.4 | 0.96 ± 0.07 | 0.96 ± 0.06 | 0.95 ± 0.07 | 0.97 ± 0.06 |
| VRR_I_S_SAMECENTER | 379.6 ± 5.4 | 388.5 ± 2.2 | 381.1 ± 10.0 | 387.3 ± 7.2 | 381.4 ± 3.1 | 0.98 ± 0.01 | 1.00 ± 0.03 | 0.98 ± 0.02 | 1.00 ± 0.02 |
| VRR_P_H_SAMECENTER | 708.9 ± 11.2 | 721.9 ± 14.9 | 757.9 ± 1.3 | 764.5 ± 12.3 | 722.3 ± 3.3 | 0.98 ± 0.03 | 0.94 ± 0.01 | 0.93 ± 0.02 | 0.98 ± 0.02 |
| VRR_S_I_SAMECENTER | 386.8 ± 8.0 | 392.2 ± 2.1 | 385.4 ± 0.8 | 383.6 ± 5.0 | 382.9 ± 10.5 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.01 ± 0.02 | 1.01 ± 0.03 |
| VRR_D_H_SAMECENTER | 1724.9 ± 62.6 | 1751.7 ± 59.3 | 1751.8 ± 55.6 | 1746.3 ± 52.6 | 1745.8 ± 71.3 | 0.98 ± 0.05 | 0.98 ± 0.05 | 0.99 ± 0.05 | 0.99 ± 0.05 |
| VRR_F_G_SAMECENTER | 1999.0 ± 116.6 | 1995.3 ± 110.2 | 2040.9 ± 121.9 | 2036.6 ± 120.5 | 2037.2 ± 126.9 | 1.00 ± 0.08 | 0.98 ± 0.08 | 0.98 ± 0.08 | 0.98 ± 0.08 |
| VRR_G_F_SAMECENTER | 1958.0 ± 81.5 | 1924.6 ± 51.3 | 1979.8 ± 71.3 | 1979.5 ± 73.1 | 1973.6 ± 65.9 | 1.02 ± 0.05 | 0.99 ± 0.05 | 0.99 ± 0.06 | 0.99 ± 0.05 |
| VRR_H_D_SAMECENTER | 1697.9 ± 27.5 | 1713.4 ± 53.3 | 1687.6 ± 41.4 | 1685.2 ± 37.9 | 1681.0 ± 41.9 | 0.99 ± 0.03 | 1.01 ± 0.03 | 1.01 ± 0.03 | 1.01 ± 0.03 |
| VRR_I_P_SAMECENTER | 1191.5 ± 18.1 | 1188.1 ± 13.3 | 1185.7 ± 24.0 | 1176.0 ± 23.6 | 1181.8 ± 27.1 | 1.00 ± 0.02 | 1.00 ± 0.03 | 1.01 ± 0.03 | 1.01 ± 0.03 |
| VRR_J_S_SAMECENTER | 807.3 ± 15.8 | 823.7 ± 28.2 | 822.7 ± 19.8 | 812.7 ± 25.1 | 793.5 ± 17.1 | 0.98 ± 0.04 | 0.98 ± 0.03 | 0.99 ± 0.04 | 1.02 ± 0.03 |
| VRR_P_I_SAMECENTER | 1174.9 ± 15.5 | 1202.4 ± 29.0 | 1175.5 ± 24.3 | 1179.5 ± 26.1 | 1173.9 ± 21.2 | 0.98 ± 0.03 | 1.00 ± 0.02 | 1.00 ± 0.03 | 1.00 ± 0.02 |
| VRR_S_J_SAMECENTER | 842.5 ± 44.7 | 839.1 ± 49.1 | 835.6 ± 48.5 | 825.8 ± 35.3 | 796.2 ± 35.1 | 1.00 ± 0.08 | 1.01 ± 0.08 | 1.02 ± 0.07 | 1.06 ± 0.07 |
| VRR_D_I_SAMECENTER | 2813.3 ± 35.6 | 2799.7 ± 39.8 | 2827.4 ± 31.1 | 2830.5 ± 21.1 | 2903.5 ± 78.9 | 1.00 ± 0.02 | 0.99 ± 0.02 | 0.99 ± 0.01 | 0.97 ± 0.03 |
| VRR_F_H_SAMECENTER | 3149.4 ± 15.2 | 3132.0 ± 68.4 | 3150.0 ± 29.3 | 3154.0 ± 22.8 | 3158.9 ± 34.3 | 1.01 ± 0.02 | 1.00 ± 0.01 | 1.00 ± 0.01 | 1.00 ± 0.01 |
| VRR_G_G_SAMECENTER | 3330.3 ± 32.1 | 3329.5 ± 70.8 | 3384.9 ± 35.5 | 3375.0 ± 27.8 | 3376.9 ± 39.0 | 1.00 ± 0.02 | 0.98 ± 0.01 | 0.99 ± 0.01 | 0.99 ± 0.01 |
| VRR_H_F_SAMECENTER | 3274.6 ± 32.2 | 3372.5 ± 314.1 | 3255.1 ± 30.8 | 3257.2 ± 28.7 | 3408.0 ± 208.7 | 0.97 ± 0.09 | 1.01 ± 0.01 | 1.01 ± 0.01 | 0.96 ± 0.06 |
| VRR_I_D_SAMECENTER | 3065.0 ± 677.9 | 2709.2 ± 14.8 | 2809.2 ± 135.5 | 2727.3 ± 22.0 | 2721.4 ± 13.6 | 1.13 ± 0.25 | 1.09 ± 0.25 | 1.12 ± 0.25 | 1.13 ± 0.25 |
| VRR_J_P_SAMECENTER | 2071.4 ± 81.8 | 2108.1 ± 88.1 | 2109.2 ± 89.1 | 2118.2 ± 91.6 | 2115.4 ± 95.6 | 0.98 ± 0.06 | 0.98 ± 0.06 | 0.98 ± 0.06 | 0.98 ± 0.06 |
| VRR_K_S_SAMECENTER | 1401.5 ± 33.7 | 1424.7 ± 46.8 | 1112.9 ± 14.9 | 970.5 ± 16.9 | 964.3 ± 12.9 | 0.98 ± 0.04 | 1.26 ± 0.03 | 1.44 ± 0.04 | 1.45 ± 0.04 |
| VRR_P_J_SAMECENTER | 2080.9 ± 36.5 | 2088.0 ± 41.2 | 2144.8 ± 18.0 | 2139.8 ± 30.6 | 2144.3 ± 32.2 | 1.00 ± 0.03 | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.97 ± 0.02 |
| VRR_S_K_SAMECENTER | 1373.5 ± 42.4 | 1400.0 ± 37.8 | 1111.7 ± 24.4 | 967.5 ± 9.5 | 966.1 ± 14.4 | 0.98 ± 0.04 | 1.24 ± 0.05 | 1.42 ± 0.05 | 1.42 ± 0.05 |

### Per kernel: float, nprim = 10 (us for 128000 points, mean ± sd; speedup vs orig ± sd)

| kernel | orig | ng1 | ng_alg | ng_untiled | ng | speedup ng1 | speedup ng_alg | speedup ng_untiled | speedup ng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HRR_P_P | 855.6 ± 147.5 | 717.4 ± 123.9 | 754.4 ± 106.6 | 795.2 ± 6.0 | 825.5 ± 15.2 | 1.19 ± 0.29 | 1.13 ± 0.25 | 1.08 ± 0.19 | 1.04 ± 0.18 |
| HRR_D_P | 1433.8 ± 267.5 | 1386.7 ± 177.3 | 1280.4 ± 139.2 | 1403.2 ± 171.5 | 1381.3 ± 78.6 | 1.03 ± 0.23 | 1.12 ± 0.24 | 1.02 ± 0.23 | 1.04 ± 0.20 |
| HRR_P_D | 1323.4 ± 134.0 | 1218.4 ± 115.8 | 1264.6 ± 149.6 | 1236.6 ± 72.5 | 1388.6 ± 19.7 | 1.09 ± 0.15 | 1.05 ± 0.16 | 1.07 ± 0.13 | 0.95 ± 0.10 |
| HRR_D_D | 3851.9 ± 138.7 | 3135.5 ± 13.4 | 2904.4 ± 292.2 | 2471.0 ± 59.0 | 2455.3 ± 103.4 | 1.23 ± 0.04 | 1.33 ± 0.14 | 1.56 ± 0.07 | 1.57 ± 0.09 |
| HRR_F_P | 2507.9 ± 96.1 | 2420.6 ± 148.5 | 2303.2 ± 250.1 | 2034.5 ± 39.2 | 2173.6 ± 125.5 | 1.04 ± 0.07 | 1.09 ± 0.13 | 1.23 ± 0.05 | 1.15 ± 0.08 |
| HRR_P_F | 2671.5 ± 5.6 | 2732.5 ± 90.7 | 2267.6 ± 197.0 | 2037.0 ± 76.5 | 2196.0 ± 80.7 | 0.98 ± 0.03 | 1.18 ± 0.10 | 1.31 ± 0.05 | 1.22 ± 0.04 |
| HRR_D_F | 7104.0 ± 562.6 | 6999.6 ± 500.8 | 5775.4 ± 131.1 | 5246.1 ± 437.6 | 4095.7 ± 42.4 | 1.01 ± 0.11 | 1.23 ± 0.10 | 1.35 ± 0.16 | 1.73 ± 0.14 |
| HRR_F_D | 6983.2 ± 224.0 | 6962.7 ± 188.4 | 5777.8 ± 80.1 | 5189.2 ± 133.7 | 4055.8 ± 78.3 | 1.00 ± 0.04 | 1.21 ± 0.04 | 1.35 ± 0.06 | 1.72 ± 0.06 |
| HRR_G_P | 5899.4 ± 294.2 | 5963.3 ± 192.3 | 4411.5 ± 81.0 | 3827.2 ± 77.9 | 3603.4 ± 123.6 | 0.99 ± 0.06 | 1.34 ± 0.07 | 1.54 ± 0.08 | 1.64 ± 0.10 |
| HRR_P_G | 5846.8 ± 845.2 | 5960.3 ± 509.8 | 4477.1 ± 174.5 | 3866.7 ± 366.1 | 3689.9 ± 121.4 | 0.98 ± 0.16 | 1.31 ± 0.20 | 1.51 ± 0.26 | 1.58 ± 0.23 |
| HRR_D_G | 14109.5 ± 814.9 | 14008.0 ± 265.4 | 11359.7 ± 356.1 | 8895.6 ± 340.9 | 6719.6 ± 44.1 | 1.01 ± 0.06 | 1.24 ± 0.08 | 1.59 ± 0.11 | 2.10 ± 0.12 |
| HRR_F_F | 16104.0 ± 713.8 | 16390.2 ± 869.4 | 13234.4 ± 261.6 | 10697.6 ± 175.9 | 9686.3 ± 346.7 | 0.98 ± 0.07 | 1.22 ± 0.06 | 1.51 ± 0.07 | 1.66 ± 0.09 |
| HRR_G_D | 13225.8 ± 126.8 | 13863.4 ± 765.4 | 10545.6 ± 649.5 | 9244.9 ± 426.3 | 6883.0 ± 129.0 | 0.95 ± 0.05 | 1.25 ± 0.08 | 1.43 ± 0.07 | 1.92 ± 0.04 |
| HRR_H_P | 10490.1 ± 282.0 | 11046.1 ± 635.2 | 8137.4 ± 318.9 | 6730.0 ± 158.4 | 6008.2 ± 156.8 | 0.95 ± 0.06 | 1.29 ± 0.06 | 1.56 ± 0.06 | 1.75 ± 0.07 |
| HRR_P_H | 11167.2 ± 166.6 | 11133.1 ± 111.5 | 8511.7 ± 211.0 | 7019.6 ± 372.0 | 6232.0 ± 291.6 | 1.00 ± 0.02 | 1.31 ± 0.04 | 1.59 ± 0.09 | 1.79 ± 0.09 |
| HRR_D_H | 24532.9 ± 154.1 | 24953.4 ± 3377.6 | 19070.2 ± 811.0 | 19068.7 ± 487.0 | 13594.1 ± 289.3 | 0.98 ± 0.13 | 1.29 ± 0.06 | 1.29 ± 0.03 | 1.80 ± 0.04 |
| HRR_F_G | 28691.7 ± 1044.6 | 26134.0 ± 1504.4 | 21849.9 ± 1388.7 | 20711.6 ± 1623.0 | 14330.3 ± 57.4 | 1.10 ± 0.07 | 1.31 ± 0.10 | 1.39 ± 0.12 | 2.00 ± 0.07 |
| HRR_G_F | 30703.7 ± 1484.8 | 27166.5 ± 1203.7 | 22501.7 ± 828.2 | 21208.6 ± 613.7 | 14028.5 ± 115.7 | 1.13 ± 0.07 | 1.36 ± 0.08 | 1.45 ± 0.08 | 2.19 ± 0.11 |
| HRR_H_D | 23162.9 ± 1067.8 | 23767.5 ± 768.9 | 20000.1 ± 532.4 | 18596.3 ± 1080.1 | 14549.0 ± 1014.6 | 0.97 ± 0.05 | 1.16 ± 0.06 | 1.25 ± 0.09 | 1.59 ± 0.13 |
| HRR_I_P | 20220.8 ± 731.1 | 19992.0 ± 1108.8 | 13589.3 ± 1377.9 | 12346.9 ± 813.3 | 9433.9 ± 143.9 | 1.01 ± 0.07 | 1.49 ± 0.16 | 1.64 ± 0.12 | 2.14 ± 0.08 |
| HRR_P_I | 20288.4 ± 271.8 | 20788.7 ± 1204.2 | 13614.3 ± 751.9 | 12376.3 ± 786.5 | 9624.4 ± 324.4 | 0.98 ± 0.06 | 1.49 ± 0.08 | 1.64 ± 0.11 | 2.11 ± 0.08 |
| HRR_D_I | 41447.6 ± 391.3 | 38262.6 ± 597.3 | 28009.6 ± 205.8 | 26870.3 ± 323.1 | 19023.4 ± 593.0 | 1.08 ± 0.02 | 1.48 ± 0.02 | 1.54 ± 0.02 | 2.18 ± 0.07 |
| HRR_F_H | 43641.9 ± 751.8 | 40757.7 ± 1540.5 | 37741.0 ± 12931.9 | 30352.0 ± 658.2 | 19722.2 ± 3337.1 | 1.07 ± 0.04 | 1.16 ± 0.40 | 1.44 ± 0.04 | 2.21 ± 0.38 |
| HRR_G_G | 46082.0 ± 1760.5 | 44118.8 ± 249.9 | 34053.3 ± 429.5 | 32705.2 ± 678.0 | 19309.6 ± 1149.0 | 1.04 ± 0.04 | 1.35 ± 0.05 | 1.41 ± 0.06 | 2.39 ± 0.17 |
| HRR_H_F | 43540.8 ± 848.0 | 41437.1 ± 1150.8 | 30978.6 ± 475.6 | 30804.8 ± 580.3 | 17154.1 ± 664.2 | 1.05 ± 0.04 | 1.41 ± 0.03 | 1.41 ± 0.04 | 2.54 ± 0.11 |
| HRR_I_D | 41150.9 ± 192.0 | 37151.6 ± 253.8 | 27666.4 ± 1488.8 | 26042.7 ± 827.1 | 18011.8 ± 567.9 | 1.11 ± 0.01 | 1.49 ± 0.08 | 1.58 ± 0.05 | 2.28 ± 0.07 |
| HRR_J_P | 33068.2 ± 315.8 | 32813.3 ± 756.1 | 21714.4 ± 736.7 | 19922.9 ± 201.8 | 17261.0 ± 773.8 | 1.01 ± 0.03 | 1.52 ± 0.05 | 1.66 ± 0.02 | 1.92 ± 0.09 |
| HRR_P_J | 32983.5 ± 1347.5 | 32786.4 ± 769.4 | 21819.8 ± 627.1 | 20702.6 ± 227.9 | 19524.4 ± 6803.3 | 1.01 ± 0.05 | 1.51 ± 0.08 | 1.59 ± 0.07 | 1.69 ± 0.59 |
| HRR_P_P_SAMECENTER | 661.5 ± 141.9 | 666.3 ± 68.7 | 728.9 ± 117.2 | 657.4 ± 9.9 | 689.8 ± 31.0 | 0.99 ± 0.24 | 0.91 ± 0.24 | 1.01 ± 0.22 | 0.96 ± 0.21 |
| HRR_D_P_SAMECENTER | 1291.3 ± 84.1 | 1239.1 ± 188.9 | 1305.6 ± 175.4 | 1214.7 ± 54.2 | 1073.7 ± 96.9 | 1.04 ± 0.17 | 0.99 ± 0.15 | 1.06 ± 0.08 | 1.20 ± 0.13 |
| HRR_P_D_SAMECENTER | 1255.9 ± 133.4 | 1288.4 ± 204.4 | 1219.8 ± 98.3 | 1148.2 ± 76.7 | 1051.7 ± 27.2 | 0.97 ± 0.19 | 1.03 ± 0.14 | 1.09 ± 0.14 | 1.19 ± 0.13 |
| HRR_D_D_SAMECENTER | 1513.2 ± 127.3 | 1453.1 ± 65.9 | 1572.7 ± 178.4 | 1458.2 ± 93.9 | 1412.5 ± 47.6 | 1.04 ± 0.10 | 0.96 ± 0.14 | 1.04 ± 0.11 | 1.07 ± 0.10 |
| HRR_F_P_SAMECENTER | 1575.6 ± 130.8 | 1503.5 ± 277.1 | 1692.1 ± 193.2 | 1605.6 ± 125.5 | 1556.1 ± 37.5 | 1.05 ± 0.21 | 0.93 ± 0.13 | 0.98 ± 0.11 | 1.01 ± 0.09 |
| HRR_P_F_SAMECENTER | 1555.8 ± 215.5 | 1479.4 ± 213.8 | 1604.4 ± 116.6 | 1502.6 ± 96.8 | 1461.7 ± 83.5 | 1.05 ± 0.21 | 0.97 ± 0.15 | 1.04 ± 0.16 | 1.06 ± 0.16 |
| HRR_D_F_SAMECENTER | 2292.0 ± 192.7 | 2275.3 ± 248.4 | 2254.5 ± 236.9 | 2192.6 ± 244.3 | 2230.5 ± 207.6 | 1.01 ± 0.14 | 1.02 ± 0.14 | 1.05 ± 0.15 | 1.03 ± 0.13 |
| HRR_F_D_SAMECENTER | 2182.8 ± 68.6 | 2142.0 ± 142.8 | 2368.2 ± 208.7 | 2244.4 ± 202.4 | 2183.5 ± 154.9 | 1.02 ± 0.08 | 0.92 ± 0.09 | 0.97 ± 0.09 | 1.00 ± 0.08 |
| HRR_G_P_SAMECENTER | 1946.5 ± 94.7 | 2144.3 ± 318.4 | 2243.1 ± 183.2 | 2147.8 ± 77.8 | 2171.3 ± 110.4 | 0.91 ± 0.14 | 0.87 ± 0.08 | 0.91 ± 0.05 | 0.90 ± 0.06 |
| HRR_P_G_SAMECENTER | 2092.4 ± 267.6 | 2131.8 ± 265.4 | 2421.9 ± 34.4 | 2097.3 ± 126.9 | 2112.9 ± 43.0 | 0.98 ± 0.18 | 0.86 ± 0.11 | 1.00 ± 0.14 | 0.99 ± 0.13 |
| HRR_D_G_SAMECENTER | 3338.5 ± 174.5 | 3427.3 ± 145.3 | 3725.5 ± 121.8 | 3683.9 ± 105.2 | 3158.6 ± 177.0 | 0.97 ± 0.07 | 0.90 ± 0.06 | 0.91 ± 0.05 | 1.06 ± 0.08 |
| HRR_F_F_SAMECENTER | 3490.4 ± 164.1 | 3897.7 ± 485.6 | 3639.4 ± 53.3 | 3589.9 ± 114.4 | 3426.2 ± 72.0 | 0.90 ± 0.12 | 0.96 ± 0.05 | 0.97 ± 0.06 | 1.02 ± 0.05 |
| HRR_G_D_SAMECENTER | 3263.6 ± 146.9 | 3326.6 ± 247.2 | 3459.4 ± 40.1 | 3376.7 ± 89.3 | 3173.7 ± 193.9 | 0.98 ± 0.09 | 0.94 ± 0.04 | 0.97 ± 0.05 | 1.03 ± 0.08 |
| HRR_H_P_SAMECENTER | 3242.6 ± 198.2 | 3122.6 ± 82.6 | 3372.4 ± 245.2 | 3247.2 ± 151.4 | 3077.2 ± 136.3 | 1.04 ± 0.07 | 0.96 ± 0.09 | 1.00 ± 0.08 | 1.05 ± 0.08 |
| HRR_P_H_SAMECENTER | 3190.0 ± 31.3 | 3147.1 ± 99.8 | 3255.8 ± 176.4 | 3257.8 ± 244.6 | 3034.8 ± 12.7 | 1.01 ± 0.03 | 0.98 ± 0.05 | 0.98 ± 0.07 | 1.05 ± 0.01 |
| HRR_D_H_SAMECENTER | 5711.2 ± 188.6 | 5861.0 ± 190.1 | 5395.4 ± 150.6 | 5397.5 ± 122.2 | 4996.3 ± 726.1 | 0.97 ± 0.05 | 1.06 ± 0.05 | 1.06 ± 0.04 | 1.14 ± 0.17 |
| HRR_F_G_SAMECENTER | 5959.8 ± 439.6 | 6227.7 ± 191.0 | 5878.3 ± 94.4 | 5796.5 ± 172.8 | 5390.0 ± 320.7 | 0.96 ± 0.08 | 1.01 ± 0.08 | 1.03 ± 0.08 | 1.11 ± 0.10 |
| HRR_G_F_SAMECENTER | 5741.9 ± 526.6 | 6192.4 ± 228.5 | 5682.4 ± 285.3 | 5698.7 ± 301.2 | 5160.1 ± 31.6 | 0.93 ± 0.09 | 1.01 ± 0.11 | 1.01 ± 0.11 | 1.11 ± 0.10 |
| HRR_H_D_SAMECENTER | 5745.5 ± 429.5 | 5523.4 ± 272.7 | 5474.9 ± 47.4 | 5477.4 ± 339.4 | 4651.9 ± 67.2 | 1.04 ± 0.09 | 1.05 ± 0.08 | 1.05 ± 0.10 | 1.24 ± 0.09 |
| HRR_I_P_SAMECENTER | 5389.8 ± 705.3 | 5329.0 ± 342.8 | 5324.6 ± 123.2 | 5285.2 ± 221.9 | 4489.3 ± 105.9 | 1.01 ± 0.15 | 1.01 ± 0.13 | 1.02 ± 0.14 | 1.20 ± 0.16 |
| HRR_P_I_SAMECENTER | 5167.1 ± 295.2 | 5651.2 ± 318.6 | 5839.9 ± 375.6 | 5464.8 ± 311.6 | 4783.7 ± 566.8 | 0.91 ± 0.07 | 0.88 ± 0.08 | 0.95 ± 0.08 | 1.08 ± 0.14 |
| HRR_D_I_SAMECENTER | 9394.5 ± 383.5 | 9942.6 ± 185.8 | 7925.2 ± 230.1 | 7201.7 ± 104.3 | 7025.3 ± 204.1 | 0.94 ± 0.04 | 1.19 ± 0.06 | 1.30 ± 0.06 | 1.34 ± 0.07 |
| HRR_F_H_SAMECENTER | 9762.8 ± 150.1 | 10817.1 ± 143.3 | 8593.4 ± 60.2 | 7896.8 ± 266.2 | 7293.9 ± 329.3 | 0.90 ± 0.02 | 1.14 ± 0.02 | 1.24 ± 0.05 | 1.34 ± 0.06 |
| HRR_G_G_SAMECENTER | 9909.0 ± 109.2 | 10664.3 ± 462.4 | 9618.4 ± 209.8 | 8229.0 ± 400.2 | 7287.5 ± 315.7 | 0.93 ± 0.04 | 1.03 ± 0.03 | 1.20 ± 0.06 | 1.36 ± 0.06 |
| HRR_H_F_SAMECENTER | 9705.5 ± 109.3 | 10869.4 ± 515.6 | 8630.4 ± 350.7 | 8207.2 ± 179.6 | 7008.3 ± 62.2 | 0.89 ± 0.04 | 1.12 ± 0.05 | 1.18 ± 0.03 | 1.38 ± 0.02 |
| HRR_I_D_SAMECENTER | 9310.6 ± 134.1 | 9756.3 ± 63.5 | 8276.1 ± 142.6 | 7532.1 ± 457.2 | 7354.1 ± 369.1 | 0.95 ± 0.02 | 1.12 ± 0.03 | 1.24 ± 0.08 | 1.27 ± 0.07 |
| HRR_J_P_SAMECENTER | 9007.3 ± 366.9 | 10224.8 ± 946.3 | 7579.5 ± 106.8 | 7226.6 ± 287.9 | 6580.8 ± 214.0 | 0.88 ± 0.09 | 1.19 ± 0.05 | 1.25 ± 0.07 | 1.37 ± 0.07 |
| HRR_P_J_SAMECENTER | 8776.7 ± 253.6 | 9862.6 ± 399.4 | 7499.6 ± 142.8 | 7102.5 ± 74.1 | 6515.7 ± 265.2 | 0.89 ± 0.04 | 1.17 ± 0.04 | 1.24 ± 0.04 | 1.35 ± 0.07 |
| VRR_P_S | 396.9 ± 28.9 | 408.6 ± 83.8 | 409.2 ± 103.8 | 371.3 ± 20.2 | 368.4 ± 25.9 | 0.97 ± 0.21 | 0.97 ± 0.26 | 1.07 ± 0.10 | 1.08 ± 0.11 |
| VRR_S_P | 395.1 ± 62.1 | 391.7 ± 118.8 | 357.4 ± 66.2 | 345.4 ± 19.6 | 357.2 ± 23.5 | 1.01 ± 0.34 | 1.11 ± 0.27 | 1.14 ± 0.19 | 1.11 ± 0.19 |
| VRR_D_S | 636.5 ± 166.8 | 579.2 ± 58.1 | 670.7 ± 100.3 | 659.0 ± 42.6 | 616.8 ± 22.2 | 1.10 ± 0.31 | 0.95 ± 0.29 | 0.97 ± 0.26 | 1.03 ± 0.27 |
| VRR_P_P | 838.9 ± 32.7 | 707.4 ± 181.3 | 769.3 ± 160.8 | 755.5 ± 69.7 | 751.6 ± 79.8 | 1.19 ± 0.31 | 1.09 ± 0.23 | 1.11 ± 0.11 | 1.12 ± 0.13 |
| VRR_S_D | 689.9 ± 142.7 | 634.7 ± 142.4 | 680.7 ± 108.8 | 653.9 ± 10.4 | 652.1 ± 14.8 | 1.09 ± 0.33 | 1.01 ± 0.26 | 1.06 ± 0.22 | 1.06 ± 0.22 |
| VRR_D_P | 1701.8 ± 8.9 | 1342.9 ± 109.9 | 1376.5 ± 74.3 | 1289.4 ± 25.7 | 1239.6 ± 68.3 | 1.27 ± 0.10 | 1.24 ± 0.07 | 1.32 ± 0.03 | 1.37 ± 0.08 |
| VRR_F_S | 1067.6 ± 38.2 | 1115.1 ± 196.8 | 1011.4 ± 130.2 | 953.4 ± 44.5 | 931.9 ± 23.5 | 0.96 ± 0.17 | 1.06 ± 0.14 | 1.12 ± 0.07 | 1.15 ± 0.05 |
| VRR_P_D | 1541.0 ± 120.8 | 1326.9 ± 94.7 | 1414.0 ± 165.2 | 1295.6 ± 50.6 | 1271.0 ± 31.1 | 1.16 ± 0.12 | 1.09 ± 0.15 | 1.19 ± 0.10 | 1.21 ± 0.10 |
| VRR_S_F | 1155.0 ± 202.0 | 1156.8 ± 131.0 | 1119.5 ± 317.8 | 948.0 ± 44.2 | 966.4 ± 55.3 | 1.00 ± 0.21 | 1.03 ± 0.34 | 1.22 ± 0.22 | 1.20 ± 0.22 |
| VRR_D_D | 6353.9 ± 210.2 | 4544.7 ± 189.0 | 3631.2 ± 140.2 | 3249.0 ± 58.4 | 2995.8 ± 38.5 | 1.40 ± 0.07 | 1.75 ± 0.09 | 1.96 ± 0.07 | 2.12 ± 0.08 |
| VRR_F_P | 5667.1 ± 264.7 | 2630.2 ± 111.7 | 2332.3 ± 81.4 | 2175.4 ± 76.4 | 2158.0 ± 85.1 | 2.15 ± 0.14 | 2.43 ± 0.14 | 2.61 ± 0.15 | 2.63 ± 0.16 |
| VRR_G_S | 2011.8 ± 42.7 | 1961.0 ± 10.6 | 1699.9 ± 156.6 | 1639.4 ± 85.3 | 1602.3 ± 90.6 | 1.03 ± 0.02 | 1.18 ± 0.11 | 1.23 ± 0.07 | 1.26 ± 0.08 |
| VRR_P_F | 4822.5 ± 239.6 | 3064.2 ± 148.7 | 2762.4 ± 88.2 | 2387.9 ± 129.7 | 2442.7 ± 156.8 | 1.57 ± 0.11 | 1.75 ± 0.10 | 2.02 ± 0.15 | 1.97 ± 0.16 |
| VRR_S_G | 1964.6 ± 69.6 | 2009.5 ± 33.6 | 1626.7 ± 103.0 | 1622.6 ± 83.7 | 1564.5 ± 41.6 | 0.98 ± 0.04 | 1.21 ± 0.09 | 1.21 ± 0.08 | 1.26 ± 0.06 |
| VRR_D_F | 15856.6 ± 35.0 | 9752.9 ± 121.6 | 8101.4 ± 354.4 | 7596.3 ± 185.1 | 6438.1 ± 209.6 | 1.63 ± 0.02 | 1.96 ± 0.09 | 2.09 ± 0.05 | 2.46 ± 0.08 |
| VRR_F_D | 16516.4 ± 328.0 | 9996.0 ± 801.4 | 8023.3 ± 432.6 | 7433.0 ± 128.9 | 5613.6 ± 265.6 | 1.65 ± 0.14 | 2.06 ± 0.12 | 2.22 ± 0.06 | 2.94 ± 0.15 |
| VRR_G_P | 13953.5 ± 1419.2 | 5961.8 ± 221.3 | 4549.6 ± 375.8 | 4200.2 ± 119.7 | 4174.4 ± 147.7 | 2.34 ± 0.25 | 3.07 ± 0.40 | 3.32 ± 0.35 | 3.34 ± 0.36 |
| VRR_H_S | 4172.6 ± 288.0 | 3970.8 ± 39.1 | 3145.6 ± 406.3 | 2880.0 ± 56.9 | 2919.1 ± 107.7 | 1.05 ± 0.07 | 1.33 ± 0.19 | 1.45 ± 0.10 | 1.43 ± 0.11 |
| VRR_P_G | 10078.0 ± 260.9 | 6693.2 ± 133.0 | 5853.6 ± 277.6 | 4843.4 ± 202.6 | 4536.3 ± 152.2 | 1.51 ± 0.05 | 1.72 ± 0.09 | 2.08 ± 0.10 | 2.22 ± 0.09 |
| VRR_S_H | 4440.8 ± 365.7 | 3919.7 ± 85.2 | 2861.7 ± 44.9 | 2913.2 ± 119.6 | 2893.5 ± 25.3 | 1.13 ± 0.10 | 1.55 ± 0.13 | 1.52 ± 0.14 | 1.53 ± 0.13 |
| VRR_D_G | 34310.3 ± 468.3 | 22272.4 ± 58.9 | 19558.1 ± 141.3 | 19339.7 ± 193.0 | 16051.6 ± 176.1 | 1.54 ± 0.02 | 1.75 ± 0.03 | 1.77 ± 0.03 | 2.14 ± 0.04 |
| VRR_F_F | 43995.4 ± 1490.4 | 29110.9 ± 485.2 | 18569.6 ± 74.5 | 18197.5 ± 144.4 | 21950.1 ± 12918.6 | 1.51 ± 0.06 | 2.37 ± 0.08 | 2.42 ± 0.08 | 2.00 ± 1.18 |
| VRR_G_D | 47247.8 ± 5222.0 | 21869.9 ± 283.7 | 16421.6 ± 426.3 | 15088.4 ± 313.5 | 12288.6 ± 668.2 | 2.16 ± 0.24 | 2.88 ± 0.33 | 3.13 ± 0.35 | 3.84 ± 0.47 |
| VRR_H_P | 26964.3 ± 882.3 | 11130.4 ± 154.4 | 8671.2 ± 265.9 | 7406.3 ± 500.9 | 6816.1 ± 204.8 | 2.42 ± 0.09 | 3.11 ± 0.14 | 3.64 ± 0.27 | 3.96 ± 0.18 |
| VRR_I_S | 8417.5 ± 330.4 | 7865.7 ± 81.8 | 5064.4 ± 292.0 | 4546.0 ± 45.9 | 4506.0 ± 11.5 | 1.07 ± 0.04 | 1.66 ± 0.12 | 1.85 ± 0.08 | 1.87 ± 0.07 |
| VRR_P_H | 21405.7 ± 403.9 | 12139.2 ± 621.1 | 11180.1 ± 607.6 | 9463.1 ± 126.6 | 7929.9 ± 571.9 | 1.76 ± 0.10 | 1.91 ± 0.11 | 2.26 ± 0.05 | 2.70 ± 0.20 |
| VRR_S_I | 8082.4 ± 107.7 | 7819.8 ± 229.1 | 5107.8 ± 403.5 | 4690.0 ± 278.4 | 4995.1 ± 206.1 | 1.03 ± 0.03 | 1.58 ± 0.13 | 1.72 ± 0.10 | 1.62 ± 0.07 |
| VRR_D_H | 71917.2 ± 446.4 | 31503.1 ± 1478.9 | 31358.1 ± 1511.0 | 29973.9 ± 1141.4 | 29697.3 ± 307.4 | 2.28 ± 0.11 | 2.29 ± 0.11 | 2.40 ± 0.09 | 2.42 ± 0.03 |
| VRR_F_G | 100156.1 ± 494.7 | 57578.6 ± 299.2 | 29481.4 ± 456.3 | 29737.7 ± 625.7 | 22041.8 ± 2580.1 | 1.74 ± 0.01 | 3.40 ± 0.06 | 3.37 ± 0.07 | 4.54 ± 0.53 |
| VRR_G_F | 123721.0 ± 188.6 | 58086.4 ± 797.1 | 25797.2 ± 223.2 | 25355.1 ± 54.2 | 17416.1 ± 267.9 | 2.13 ± 0.03 | 4.80 ± 0.04 | 4.88 ± 0.01 | 7.10 ± 0.11 |
| VRR_H_D | 108033.5 ± 1058.5 | 31966.7 ± 628.2 | 22815.7 ± 964.2 | 21870.9 ± 856.4 | 19632.7 ± 3770.2 | 3.38 ± 0.07 | 4.74 ± 0.21 | 4.94 ± 0.20 | 5.50 ± 1.06 |
| VRR_I_P | 63550.1 ± 427.1 | 23192.0 ± 1176.2 | 15791.9 ± 427.2 | 14881.0 ± 349.7 | 12950.4 ± 331.3 | 2.74 ± 0.14 | 4.02 ± 0.11 | 4.27 ± 0.10 | 4.91 ± 0.13 |
| VRR_J_S | 14305.9 ± 86.6 | 14833.7 ± 178.8 | 8347.7 ± 209.0 | 7311.3 ± 276.4 | 7202.0 ± 55.1 | 0.96 ± 0.01 | 1.71 ± 0.04 | 1.96 ± 0.07 | 1.99 ± 0.02 |
| VRR_P_I | 38274.5 ± 962.9 | 23794.1 ± 958.9 | 18955.1 ± 748.2 | 17026.3 ± 299.0 | 14439.0 ± 144.4 | 1.61 ± 0.08 | 2.02 ± 0.09 | 2.25 ± 0.07 | 2.65 ± 0.07 |
| VRR_S_J | 14614.2 ± 265.6 | 14974.8 ± 179.0 | 8379.0 ± 260.4 | 7185.7 ± 79.8 | 7676.6 ± 504.2 | 0.98 ± 0.02 | 1.74 ± 0.06 | 2.03 ± 0.04 | 1.90 ± 0.13 |
| VRR_D_I | 125728.5 ± 363.8 | 47780.6 ± 691.4 | 45344.6 ± 1148.4 | 44419.1 ± 480.7 | 47643.1 ± 31034.8 | 2.63 ± 0.04 | 2.77 ± 0.07 | 2.83 ± 0.03 | 2.64 ± 1.72 |
| VRR_F_H | 238411.5 ± 72628.1 | 107838.9 ± 34906.4 | 54280.6 ± 2011.7 | 50656.3 ± 276.4 | 48930.2 ± 597.6 | 2.21 ± 0.98 | 4.39 ± 1.35 | 4.71 ± 1.43 | 4.87 ± 1.49 |
| VRR_G_G | 234314.5 ± 23614.2 | 135101.0 ± 578.8 | 46297.9 ± 1007.5 | 44680.7 ± 396.0 | 34278.6 ± 1163.4 | 1.73 ± 0.17 | 5.06 ± 0.52 | 5.24 ± 0.53 | 6.84 ± 0.73 |
| VRR_H_F | 224572.3 ± 773.1 | 87628.7 ± 1906.8 | 38336.5 ± 1315.0 | 37983.8 ± 505.7 | 26133.4 ± 1260.5 | 2.56 ± 0.06 | 5.86 ± 0.20 | 5.91 ± 0.08 | 8.59 ± 0.42 |
| VRR_I_D | 196527.3 ± 1102.9 | 51459.8 ± 2711.8 | 38103.4 ± 11872.7 | 28704.8 ± 503.9 | 22254.7 ± 366.2 | 3.82 ± 0.20 | 5.16 ± 1.61 | 6.85 ± 0.13 | 8.83 ± 0.15 |
| VRR_J_P | 106097.2 ± 949.0 | 35764.4 ± 419.4 | 22911.7 ± 473.1 | 21616.2 ± 847.0 | 18355.0 ± 755.4 | 2.97 ± 0.04 | 4.63 ± 0.10 | 4.91 ± 0.20 | 5.78 ± 0.24 |
| VRR_K_S | 23423.1 ± 532.2 | 25816.8 ± 397.8 | 13401.7 ± 671.6 | 12235.4 ± 673.9 | 10707.9 ± 372.4 | 0.91 ± 0.02 | 1.75 ± 0.10 | 1.91 ± 0.11 | 2.19 ± 0.09 |
| VRR_P_J | 71644.0 ± 331.1 | 37276.4 ± 739.9 | 26730.8 ± 1500.5 | 24385.8 ± 511.9 | 21318.4 ± 1829.7 | 1.92 ± 0.04 | 2.68 ± 0.15 | 2.94 ± 0.06 | 3.36 ± 0.29 |
| VRR_S_K | 23110.5 ± 670.2 | 26077.0 ± 651.8 | 12816.3 ± 215.6 | 11562.3 ± 111.2 | 10792.8 ± 238.4 | 0.89 ± 0.03 | 1.80 ± 0.06 | 2.00 ± 0.06 | 2.14 ± 0.08 |
| VRR_P_S_SAMECENTER | 343.2 ± 30.1 | 377.7 ± 79.6 | 349.1 ± 33.1 | 332.9 ± 15.6 | 319.3 ± 7.5 | 0.91 ± 0.21 | 0.98 ± 0.13 | 1.03 ± 0.10 | 1.07 ± 0.10 |
| VRR_S_P_SAMECENTER | 369.0 ± 76.3 | 385.5 ± 102.8 | 378.1 ± 80.5 | 326.9 ± 2.9 | 318.3 ± 5.3 | 0.96 ± 0.32 | 0.98 ± 0.29 | 1.13 ± 0.23 | 1.16 ± 0.24 |
| VRR_D_S_SAMECENTER | 627.2 ± 114.6 | 633.2 ± 78.9 | 682.5 ± 99.8 | 634.8 ± 6.0 | 629.7 ± 33.8 | 0.99 ± 0.22 | 0.92 ± 0.22 | 0.99 ± 0.18 | 1.00 ± 0.19 |
| VRR_P_P_SAMECENTER | 794.6 ± 153.7 | 818.7 ± 185.4 | 874.8 ± 180.0 | 796.5 ± 65.3 | 758.2 ± 3.3 | 0.97 ± 0.29 | 0.91 ± 0.26 | 1.00 ± 0.21 | 1.05 ± 0.20 |
| VRR_S_D_SAMECENTER | 662.2 ± 133.5 | 645.0 ± 92.0 | 710.7 ± 82.6 | 621.0 ± 2.8 | 611.4 ± 22.3 | 1.03 ± 0.25 | 0.93 ± 0.22 | 1.07 ± 0.22 | 1.08 ± 0.22 |
| VRR_D_P_SAMECENTER | 1223.5 ± 39.9 | 1330.8 ± 203.8 | 1476.4 ± 159.9 | 1394.0 ± 100.9 | 1460.3 ± 101.9 | 0.92 ± 0.14 | 0.83 ± 0.09 | 0.88 ± 0.07 | 0.84 ± 0.06 |
| VRR_F_S_SAMECENTER | 1129.6 ± 165.6 | 1123.1 ± 194.5 | 1171.6 ± 132.7 | 1090.9 ± 89.0 | 1113.7 ± 100.8 | 1.01 ± 0.23 | 0.96 ± 0.18 | 1.04 ± 0.17 | 1.01 ± 0.17 |
| VRR_P_D_SAMECENTER | 1238.8 ± 56.8 | 1328.3 ± 207.4 | 1428.4 ± 171.0 | 1360.2 ± 78.6 | 1417.9 ± 88.4 | 0.93 ± 0.15 | 0.87 ± 0.11 | 0.91 ± 0.07 | 0.87 ± 0.07 |
| VRR_S_F_SAMECENTER | 1115.4 ± 133.5 | 1167.4 ± 153.4 | 1198.9 ± 164.4 | 1083.0 ± 74.9 | 1129.5 ± 92.3 | 0.96 ± 0.17 | 0.93 ± 0.17 | 1.03 ± 0.14 | 0.99 ± 0.14 |
| VRR_D_D_SAMECENTER | 1688.8 ± 37.4 | 1890.3 ± 181.6 | 1827.2 ± 221.7 | 1769.7 ± 240.2 | 1899.6 ± 82.6 | 0.89 ± 0.09 | 0.92 ± 0.11 | 0.95 ± 0.13 | 0.89 ± 0.04 |
| VRR_F_P_SAMECENTER | 1567.2 ± 173.6 | 1735.3 ± 99.4 | 1645.9 ± 167.1 | 1621.7 ± 112.7 | 1767.7 ± 86.5 | 0.90 ± 0.11 | 0.95 ± 0.14 | 0.97 ± 0.13 | 0.89 ± 0.11 |
| VRR_G_S_SAMECENTER | 1417.9 ± 116.1 | 1353.0 ± 111.9 | 1533.0 ± 172.5 | 1509.8 ± 176.5 | 1347.2 ± 19.9 | 1.05 ± 0.12 | 0.92 ± 0.13 | 0.94 ± 0.13 | 1.05 ± 0.09 |
| VRR_P_F_SAMECENTER | 1642.3 ± 350.3 | 1628.3 ± 347.8 | 1587.1 ± 333.6 | 1581.3 ± 291.1 | 1843.9 ± 330.0 | 1.01 ± 0.30 | 1.03 ± 0.31 | 1.04 ± 0.29 | 0.89 ± 0.25 |
| VRR_S_G_SAMECENTER | 1457.8 ± 202.8 | 1424.9 ± 197.6 | 1624.9 ± 76.8 | 1521.9 ± 101.8 | 1502.5 ± 112.3 | 1.02 ± 0.20 | 0.90 ± 0.13 | 0.96 ± 0.15 | 0.97 ± 0.15 |
| VRR_D_F_SAMECENTER | 4330.5 ± 390.6 | 3878.5 ± 596.8 | 4156.1 ± 308.7 | 4078.8 ± 260.5 | 3054.4 ± 106.3 | 1.12 ± 0.20 | 1.04 ± 0.12 | 1.06 ± 0.12 | 1.42 ± 0.14 |
| VRR_F_D_SAMECENTER | 3958.1 ± 339.8 | 3930.1 ± 398.6 | 4011.6 ± 381.5 | 3693.4 ± 252.4 | 3365.0 ± 135.3 | 1.01 ± 0.13 | 0.99 ± 0.13 | 1.07 ± 0.12 | 1.18 ± 0.11 |
| VRR_G_P_SAMECENTER | 2338.0 ± 64.5 | 2644.8 ± 131.7 | 2445.1 ± 100.2 | 2354.9 ± 81.7 | 2456.5 ± 301.7 | 0.88 ± 0.05 | 0.96 ± 0.05 | 0.99 ± 0.04 | 0.95 ± 0.12 |
| VRR_H_S_SAMECENTER | 1948.9 ± 190.7 | 2095.0 ± 100.4 | 2131.8 ± 22.9 | 2001.0 ± 272.4 | 1882.1 ± 258.3 | 0.93 ± 0.10 | 0.91 ± 0.09 | 0.97 ± 0.16 | 1.04 ± 0.17 |
| VRR_P_G_SAMECENTER | 2660.9 ± 206.4 | 2519.6 ± 200.7 | 2437.3 ± 164.3 | 2430.0 ± 207.5 | 2726.5 ± 413.9 | 1.06 ± 0.12 | 1.09 ± 0.11 | 1.10 ± 0.13 | 0.98 ± 0.17 |
| VRR_S_H_SAMECENTER | 1842.9 ± 200.1 | 1927.2 ± 91.3 | 2174.3 ± 373.2 | 2162.3 ± 298.4 | 1842.9 ± 216.2 | 0.96 ± 0.11 | 0.85 ± 0.17 | 0.85 ± 0.15 | 1.00 ± 0.16 |
| VRR_D_G_SAMECENTER | 9683.7 ± 448.0 | 9354.5 ± 409.1 | 8969.8 ± 212.6 | 9299.1 ± 519.9 | 7323.2 ± 136.8 | 1.04 ± 0.07 | 1.08 ± 0.06 | 1.04 ± 0.08 | 1.32 ± 0.07 |
| VRR_F_F_SAMECENTER | 10850.3 ± 261.9 | 10277.6 ± 379.8 | 10321.3 ± 1596.1 | 10298.3 ± 355.6 | 7549.4 ± 143.0 | 1.06 ± 0.05 | 1.05 ± 0.16 | 1.05 ± 0.04 | 1.44 ± 0.04 |
| VRR_G_D_SAMECENTER | 9241.3 ± 496.2 | 9979.8 ± 374.9 | 9316.7 ± 452.2 | 9574.0 ± 301.4 | 7305.8 ± 204.0 | 0.93 ± 0.06 | 0.99 ± 0.07 | 0.97 ± 0.06 | 1.26 ± 0.08 |
| VRR_H_P_SAMECENTER | 5252.6 ± 568.1 | 5223.0 ± 170.4 | 5796.0 ± 155.9 | 5466.3 ± 631.6 | 3833.2 ± 366.0 | 1.01 ± 0.11 | 0.91 ± 0.10 | 0.96 ± 0.15 | 1.37 ± 0.20 |
| VRR_I_S_SAMECENTER | 2291.4 ± 178.7 | 2452.1 ± 341.6 | 3224.3 ± 198.0 | 2772.7 ± 419.9 | 2831.8 ± 341.3 | 0.93 ± 0.15 | 0.71 ± 0.07 | 0.83 ± 0.14 | 0.81 ± 0.12 |
| VRR_P_H_SAMECENTER | 5382.4 ± 367.3 | 5434.6 ± 176.9 | 5836.2 ± 551.1 | 5803.5 ± 495.3 | 3663.4 ± 8.3 | 0.99 ± 0.07 | 0.92 ± 0.11 | 0.93 ± 0.10 | 1.47 ± 0.10 |
| VRR_S_I_SAMECENTER | 2235.2 ± 164.2 | 2547.2 ± 107.9 | 2917.8 ± 410.2 | 2502.2 ± 221.8 | 2392.4 ± 20.0 | 0.88 ± 0.07 | 0.77 ± 0.12 | 0.89 ± 0.10 | 0.93 ± 0.07 |
| VRR_D_H_SAMECENTER | 14914.8 ± 396.8 | 15039.9 ± 288.1 | 14974.1 ± 330.7 | 14752.6 ± 326.7 | 9221.6 ± 130.0 | 0.99 ± 0.03 | 1.00 ± 0.03 | 1.01 ± 0.03 | 1.62 ± 0.05 |
| VRR_F_G_SAMECENTER | 16582.3 ± 807.5 | 16507.5 ± 609.3 | 16439.6 ± 878.4 | 16129.9 ± 909.4 | 8035.7 ± 130.9 | 1.00 ± 0.06 | 1.01 ± 0.07 | 1.03 ± 0.08 | 2.06 ± 0.11 |
| VRR_G_F_SAMECENTER | 16235.2 ± 348.3 | 15959.7 ± 325.4 | 16219.4 ± 357.3 | 16026.8 ± 256.2 | 7851.1 ± 104.3 | 1.02 ± 0.03 | 1.00 ± 0.03 | 1.01 ± 0.03 | 2.07 ± 0.05 |
| VRR_H_D_SAMECENTER | 15471.1 ± 624.3 | 15737.6 ± 1057.8 | 14985.0 ± 689.0 | 14896.6 ± 812.8 | 9554.8 ± 381.0 | 0.98 ± 0.08 | 1.03 ± 0.06 | 1.04 ± 0.07 | 1.62 ± 0.09 |
| VRR_I_P_SAMECENTER | 10696.4 ± 208.8 | 10223.8 ± 236.5 | 10702.7 ± 770.2 | 10790.4 ± 420.9 | 8371.7 ± 82.1 | 1.05 ± 0.03 | 1.00 ± 0.07 | 0.99 ± 0.04 | 1.28 ± 0.03 |
| VRR_J_S_SAMECENTER | 4704.0 ± 276.6 | 4373.3 ± 98.4 | 4916.2 ± 759.5 | 4605.5 ± 409.6 | 3704.8 ± 87.2 | 1.08 ± 0.07 | 0.96 ± 0.16 | 1.02 ± 0.11 | 1.27 ± 0.08 |
| VRR_P_I_SAMECENTER | 10781.3 ± 131.8 | 10553.2 ± 703.1 | 10849.2 ± 587.9 | 10852.6 ± 554.7 | 8188.4 ± 348.5 | 1.02 ± 0.07 | 0.99 ± 0.06 | 0.99 ± 0.05 | 1.32 ± 0.06 |
| VRR_S_J_SAMECENTER | 4806.7 ± 515.1 | 4470.9 ± 236.8 | 4971.8 ± 546.5 | 4676.4 ± 131.3 | 3717.5 ± 135.0 | 1.08 ± 0.13 | 0.97 ± 0.15 | 1.03 ± 0.11 | 1.29 ± 0.15 |
| VRR_D_I_SAMECENTER | 21047.2 ± 466.0 | 21155.5 ± 169.3 | 20874.1 ± 464.9 | 20887.7 ± 580.7 | 11357.3 ± 423.3 | 0.99 ± 0.02 | 1.01 ± 0.03 | 1.01 ± 0.04 | 1.85 ± 0.08 |
| VRR_F_H_SAMECENTER | 22751.8 ± 94.7 | 22864.7 ± 391.0 | 22526.4 ± 573.9 | 22465.3 ± 515.5 | 12727.4 ± 313.5 | 1.00 ± 0.02 | 1.01 ± 0.03 | 1.01 ± 0.02 | 1.79 ± 0.04 |
| VRR_G_G_SAMECENTER | 23752.0 ± 548.7 | 24417.4 ± 547.1 | 24033.7 ± 331.0 | 23932.0 ± 329.8 | 13209.1 ± 230.9 | 0.97 ± 0.03 | 0.99 ± 0.03 | 0.99 ± 0.03 | 1.80 ± 0.05 |
| VRR_H_F_SAMECENTER | 23312.9 ± 600.6 | 23325.4 ± 708.9 | 22954.4 ± 383.8 | 23082.5 ± 383.6 | 13069.3 ± 204.7 | 1.00 ± 0.04 | 1.02 ± 0.03 | 1.01 ± 0.03 | 1.78 ± 0.05 |
| VRR_I_D_SAMECENTER | 20830.8 ± 670.4 | 20399.4 ± 489.0 | 20732.2 ± 982.4 | 20612.6 ± 836.7 | 11511.8 ± 347.9 | 1.02 ± 0.04 | 1.00 ± 0.06 | 1.01 ± 0.05 | 1.81 ± 0.08 |
| VRR_J_P_SAMECENTER | 16464.2 ± 1192.2 | 17307.3 ± 1090.2 | 16503.3 ± 971.9 | 16409.3 ± 907.6 | 11529.3 ± 233.6 | 0.95 ± 0.09 | 1.00 ± 0.09 | 1.00 ± 0.09 | 1.43 ± 0.11 |
| VRR_K_S_SAMECENTER | 7799.6 ± 286.3 | 8489.6 ± 184.7 | 7564.3 ± 173.8 | 6497.3 ± 453.4 | 5981.9 ± 432.4 | 0.92 ± 0.04 | 1.03 ± 0.04 | 1.20 ± 0.09 | 1.30 ± 0.11 |
| VRR_P_J_SAMECENTER | 17219.4 ± 423.7 | 17510.8 ± 539.7 | 16727.1 ± 169.1 | 16656.4 ± 354.0 | 11803.5 ± 213.4 | 0.98 ± 0.04 | 1.03 ± 0.03 | 1.03 ± 0.03 | 1.46 ± 0.04 |
| VRR_S_K_SAMECENTER | 8057.9 ± 337.2 | 8733.0 ± 343.0 | 7733.3 ± 467.0 | 6015.0 ± 93.0 | 5998.2 ± 316.4 | 0.92 ± 0.05 | 1.04 ± 0.08 | 1.34 ± 0.06 | 1.34 ± 0.09 |

