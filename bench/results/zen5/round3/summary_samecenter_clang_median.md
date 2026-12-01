## cxx: clang++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  points: 128000  repeats: 5

Excluded kernels: VRR_S_S, VRR_S_S_SAMECENTER.

Times: median ± sample standard deviation over 5 repeats, us for 128000 grid points (1000 kernel calls of 128 points).

Precision: median (max) relative standard deviation of the timings over all kernels

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| orig | 5.15% (19.9%) | 4.81% (16.9%) | 5.06% (16.0%) | 5.13% (31.8%) | 5.72% (26.1%) | 8.34% (19.0%) |
| ng1 | 4.35% (30.1%) | 3.98% (16.5%) | 4.14% (13.4%) | 5.08% (20.5%) | 5.11% (14.6%) | 7.76% (19.7%) |
| ng2 | 4.86% (32.7%) | 3.94% (16.5%) | 3.91% (10.3%) | 4.65% (18.2%) | 4.06% (14.3%) | 5.39% (17.9%) |
| ng | 4.10% (40.6%) | 2.71% (9.7%) | 2.77% (7.9%) | 4.90% (24.4%) | 2.38% (15.1%) | 3.26% (14.1%) |

### ng1 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR |  |  |  |  |  |  |
| VRR same-center | 1.02 [0.89 .. 1.21] | 1.01 [0.90 .. 1.14] | 1.00 [0.79 .. 1.15] | 1.02 [0.87 .. 1.19] | 1.00 [0.90 .. 1.09] | 1.00 [0.86 .. 1.32] |
| HRR |  |  |  |  |  |  |
| HRR same-center | 1.02 [0.97 .. 1.08] | 1.02 [0.97 .. 1.05] | 1.01 [0.86 .. 1.09] | 1.02 [0.93 .. 1.17] | 1.00 [0.89 .. 1.13] | 0.95 [0.81 .. 1.06] |
| all | 1.02 [0.89 .. 1.21] | 1.01 [0.90 .. 1.14] | 1.00 [0.79 .. 1.15] | 1.02 [0.87 .. 1.19] | 1.00 [0.89 .. 1.13] | 0.98 [0.81 .. 1.32] |

#### ng1 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  |  |  |  |  |  |
| VRR | double n=2 |  |  |  |  |  |  |  |  |  |
| VRR | double n=10 |  |  |  |  |  |  |  |  |  |
| VRR | float n=1 |  |  |  |  |  |  |  |  |  |
| VRR | float n=2 |  |  |  |  |  |  |  |  |  |
| VRR | float n=10 |  |  |  |  |  |  |  |  |  |
| VRR same-center | double n=1 |  | 1.01 | 0.93 | 1.04 | 1.05 | 1.07 | 1.00 | 1.02 | 1.02 |
| VRR same-center | double n=2 |  | 1.02 | 0.97 | 1.05 | 0.97 | 1.01 | 1.01 | 1.00 | 1.01 |
| VRR same-center | double n=10 |  | 1.05 | 1.06 | 1.01 | 1.01 | 0.94 | 1.00 | 0.99 | 1.00 |
| VRR same-center | float n=1 |  | 1.00 | 0.99 | 1.02 | 1.08 | 1.02 | 1.06 | 1.00 | 1.01 |
| VRR same-center | float n=2 |  | 1.00 | 1.00 | 0.99 | 1.01 | 0.98 | 1.00 | 1.00 | 1.00 |
| VRR same-center | float n=10 |  | 1.03 | 1.00 | 0.92 | 1.06 | 1.02 | 0.96 | 1.02 | 1.01 |
| HRR | double n=1 |  |  |  |  |  |  |  |  |  |
| HRR | double n=2 |  |  |  |  |  |  |  |  |  |
| HRR | double n=10 |  |  |  |  |  |  |  |  |  |
| HRR | float n=1 |  |  |  |  |  |  |  |  |  |
| HRR | float n=2 |  |  |  |  |  |  |  |  |  |
| HRR | float n=10 |  |  |  |  |  |  |  |  |  |
| HRR same-center | double n=1 |  |  | 1.08 | 0.99 | 1.03 | 1.04 | 1.02 | 1.01 | 1.00 |
| HRR same-center | double n=2 |  |  | 1.02 | 1.00 | 1.02 | 1.04 | 1.02 | 1.02 | 1.01 |
| HRR same-center | double n=10 |  |  | 1.01 | 1.01 | 1.02 | 1.00 | 1.00 | 0.99 | 1.05 |
| HRR same-center | float n=1 |  |  | 1.02 | 1.00 | 1.00 | 0.99 | 1.03 | 1.06 | 0.99 |
| HRR same-center | float n=2 |  |  | 1.03 | 1.00 | 1.02 | 0.98 | 0.99 | 1.04 | 0.97 |
| HRR same-center | float n=10 |  |  | 1.00 | 0.95 | 0.94 | 0.91 | 0.89 | 0.97 | 0.98 |

### ng2 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR |  |  |  |  |  |  |
| VRR same-center | 1.11 [0.90 .. 2.36] | 1.09 [0.89 .. 2.01] | 1.62 [0.98 .. 3.00] | 1.10 [0.68 .. 2.41] | 1.09 [0.94 .. 2.12] | 1.29 [0.69 .. 2.16] |
| HRR |  |  |  |  |  |  |
| HRR same-center | 1.20 [0.98 .. 1.54] | 1.25 [1.00 .. 1.53] | 1.39 [0.86 .. 1.97] | 1.22 [1.00 .. 1.57] | 1.29 [1.05 .. 1.73] | 1.28 [0.93 .. 1.88] |
| all | 1.14 [0.90 .. 2.36] | 1.15 [0.89 .. 2.01] | 1.52 [0.86 .. 3.00] | 1.14 [0.68 .. 2.41] | 1.16 [0.94 .. 2.12] | 1.29 [0.69 .. 2.16] |

#### ng2 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  |  |  |  |  |  |
| VRR | double n=2 |  |  |  |  |  |  |  |  |  |
| VRR | double n=10 |  |  |  |  |  |  |  |  |  |
| VRR | float n=1 |  |  |  |  |  |  |  |  |  |
| VRR | float n=2 |  |  |  |  |  |  |  |  |  |
| VRR | float n=10 |  |  |  |  |  |  |  |  |  |
| VRR same-center | double n=1 |  | 1.01 | 0.98 | 1.04 | 1.03 | 1.07 | 1.01 | 1.20 | 1.31 |
| VRR same-center | double n=2 |  | 1.03 | 0.99 | 1.04 | 0.99 | 1.01 | 1.03 | 1.14 | 1.28 |
| VRR same-center | double n=10 |  | 1.11 | 1.08 | 1.06 | 1.05 | 1.53 | 1.96 | 2.02 | 2.26 |
| VRR same-center | float n=1 |  | 1.01 | 1.07 | 1.02 | 1.09 | 1.02 | 1.09 | 1.13 | 1.20 |
| VRR same-center | float n=2 |  | 0.99 | 1.07 | 0.99 | 1.01 | 0.96 | 1.17 | 1.08 | 1.26 |
| VRR same-center | float n=10 |  | 1.10 | 1.02 | 0.92 | 0.92 | 1.10 | 1.37 | 1.57 | 1.80 |
| HRR | double n=1 |  |  |  |  |  |  |  |  |  |
| HRR | double n=2 |  |  |  |  |  |  |  |  |  |
| HRR | double n=10 |  |  |  |  |  |  |  |  |  |
| HRR | float n=1 |  |  |  |  |  |  |  |  |  |
| HRR | float n=2 |  |  |  |  |  |  |  |  |  |
| HRR | float n=10 |  |  |  |  |  |  |  |  |  |
| HRR same-center | double n=1 |  |  | 1.02 | 1.53 | 1.42 | 1.14 | 1.04 | 1.14 | 1.26 |
| HRR same-center | double n=2 |  |  | 1.05 | 1.49 | 1.25 | 1.14 | 1.14 | 1.23 | 1.38 |
| HRR same-center | double n=10 |  |  | 0.86 | 1.20 | 1.20 | 1.18 | 1.27 | 1.46 | 1.86 |
| HRR same-center | float n=1 |  |  | 1.03 | 1.08 | 1.26 | 1.15 | 1.13 | 1.19 | 1.43 |
| HRR same-center | float n=2 |  |  | 1.14 | 1.19 | 1.26 | 1.17 | 1.14 | 1.28 | 1.59 |
| HRR same-center | float n=10 |  |  | 1.00 | 1.37 | 0.95 | 1.05 | 1.18 | 1.26 | 1.79 |

### ng vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR |  |  |  |  |  |  |
| VRR same-center | 1.13 [0.90 .. 2.45] | 1.86 [1.03 .. 3.73] | 5.38 [2.44 .. 10.30] | 1.09 [0.85 .. 2.31] | 2.07 [1.18 .. 3.69] | 5.06 [2.30 .. 10.93] |
| HRR |  |  |  |  |  |  |
| HRR same-center | 1.43 [1.03 .. 2.36] | 1.63 [1.13 .. 3.03] | 3.16 [2.12 .. 6.63] | 1.63 [1.14 .. 2.28] | 2.04 [1.47 .. 3.07] | 3.64 [2.14 .. 5.96] |
| all | 1.24 [0.90 .. 2.45] | 1.77 [1.03 .. 3.73] | 4.37 [2.12 .. 10.30] | 1.28 [0.85 .. 2.31] | 2.06 [1.18 .. 3.69] | 4.45 [2.14 .. 10.93] |

#### ng vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  |  |  |  |  |  |
| VRR | double n=2 |  |  |  |  |  |  |  |  |  |
| VRR | double n=10 |  |  |  |  |  |  |  |  |  |
| VRR | float n=1 |  |  |  |  |  |  |  |  |  |
| VRR | float n=2 |  |  |  |  |  |  |  |  |  |
| VRR | float n=10 |  |  |  |  |  |  |  |  |  |
| VRR same-center | double n=1 |  | 1.03 | 0.99 | 1.08 | 1.06 | 1.10 | 1.02 | 1.24 | 1.30 |
| VRR same-center | double n=2 |  | 1.41 | 1.15 | 1.61 | 1.37 | 1.65 | 1.81 | 2.17 | 2.86 |
| VRR same-center | double n=10 |  | 4.20 | 2.74 | 3.71 | 3.01 | 5.01 | 5.36 | 7.18 | 9.41 |
| VRR same-center | float n=1 |  | 1.01 | 1.05 | 0.97 | 1.06 | 1.03 | 1.17 | 1.08 | 1.20 |
| VRR same-center | float n=2 |  | 1.28 | 1.32 | 1.58 | 1.37 | 1.74 | 2.26 | 2.74 | 3.13 |
| VRR same-center | float n=10 |  | 3.46 | 2.42 | 3.07 | 2.53 | 4.23 | 5.08 | 8.15 | 9.53 |
| HRR | double n=1 |  |  |  |  |  |  |  |  |  |
| HRR | double n=2 |  |  |  |  |  |  |  |  |  |
| HRR | double n=10 |  |  |  |  |  |  |  |  |  |
| HRR | float n=1 |  |  |  |  |  |  |  |  |  |
| HRR | float n=2 |  |  |  |  |  |  |  |  |  |
| HRR | float n=10 |  |  |  |  |  |  |  |  |  |
| HRR same-center | double n=1 |  |  | 1.17 | 1.89 | 1.87 | 1.35 | 1.14 | 1.25 | 1.63 |
| HRR same-center | double n=2 |  |  | 1.43 | 2.11 | 1.69 | 1.51 | 1.32 | 1.50 | 1.99 |
| HRR same-center | double n=10 |  |  | 2.61 | 3.14 | 2.54 | 2.86 | 2.40 | 3.09 | 4.69 |
| HRR same-center | float n=1 |  |  | 1.14 | 1.59 | 1.62 | 1.57 | 1.61 | 1.70 | 1.74 |
| HRR same-center | float n=2 |  |  | 1.47 | 2.06 | 1.85 | 1.83 | 1.86 | 2.17 | 2.39 |
| HRR same-center | float n=10 |  |  | 2.14 | 3.13 | 2.62 | 3.15 | 3.01 | 4.02 | 5.38 |

### Accuracy: max over kernels of max|err| / max|ref| (long double reference, one batch)

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| orig | 3.5e-16 (VRR_S_I_SAMECENTER) | 6.5e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_S_K_SAMECENTER) | 3.1e-07 (VRR_S_K_SAMECENTER) |
| ng1 | 3.5e-16 (VRR_S_I_SAMECENTER) | 6.5e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_S_K_SAMECENTER) | 4.2e-07 (VRR_P_J_SAMECENTER) |
| ng2 | 3.1e-16 (VRR_S_H_SAMECENTER) | 7.3e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_P_J_SAMECENTER) | 4.7e-07 (VRR_S_K_SAMECENTER) |
| ng | 3.1e-16 (VRR_S_H_SAMECENTER) | 5.6e-16 (VRR_S_K_SAMECENTER) | 1.8e-07 (VRR_S_K_SAMECENTER) | 3.6e-07 (VRR_S_K_SAMECENTER) |

Kernels more than 10x less accurate than orig (and above 1e-14 double / 1e-6 float): none

