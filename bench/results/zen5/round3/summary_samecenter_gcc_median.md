## cxx: g++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  points: 128000  repeats: 5

Excluded kernels: VRR_S_S, VRR_S_S_SAMECENTER.

Times: median ± sample standard deviation over 5 repeats, us for 128000 grid points (1000 kernel calls of 128 points).

Precision: median (max) relative standard deviation of the timings over all kernels

| variant | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| orig | 5.14% (31.5%) | 2.99% (16.8%) | 3.82% (13.4%) | 2.60% (13.5%) | 3.36% (10.6%) | 6.42% (24.9%) |
| ng1 | 3.87% (29.7%) | 2.28% (14.4%) | 3.83% (10.8%) | 2.51% (14.5%) | 3.24% (9.8%) | 5.41% (14.9%) |
| ng2 | 4.47% (19.3%) | 3.15% (18.9%) | 4.92% (20.1%) | 2.63% (33.3%) | 2.99% (15.6%) | 5.42% (17.5%) |
| ng | 3.13% (38.0%) | 3.10% (14.9%) | 2.80% (9.0%) | 2.97% (16.4%) | 2.72% (14.9%) | 2.86% (16.5%) |

### ng1 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR |  |  |  |  |  |  |
| VRR same-center | 1.02 [0.85 .. 1.20] | 0.99 [0.91 .. 1.08] | 0.99 [0.83 .. 1.16] | 1.04 [0.95 .. 1.20] | 1.00 [0.92 .. 1.14] | 0.98 [0.86 .. 1.18] |
| HRR |  |  |  |  |  |  |
| HRR same-center | 1.02 [0.89 .. 1.15] | 1.00 [0.90 .. 1.09] | 0.96 [0.79 .. 1.15] | 1.02 [0.97 .. 1.14] | 1.01 [0.97 .. 1.07] | 0.96 [0.84 .. 1.08] |
| all | 1.02 [0.85 .. 1.20] | 1.00 [0.90 .. 1.09] | 0.98 [0.79 .. 1.16] | 1.04 [0.95 .. 1.20] | 1.00 [0.92 .. 1.14] | 0.97 [0.84 .. 1.18] |

#### ng1 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  |  |  |  |  |  |
| VRR | double n=2 |  |  |  |  |  |  |  |  |  |
| VRR | double n=10 |  |  |  |  |  |  |  |  |  |
| VRR | float n=1 |  |  |  |  |  |  |  |  |  |
| VRR | float n=2 |  |  |  |  |  |  |  |  |  |
| VRR | float n=10 |  |  |  |  |  |  |  |  |  |
| VRR same-center | double n=1 |  | 1.00 | 1.01 | 1.04 | 1.01 | 1.06 | 1.01 | 0.99 | 1.01 |
| VRR same-center | double n=2 |  | 1.01 | 1.00 | 0.97 | 1.00 | 1.01 | 0.99 | 0.99 | 0.99 |
| VRR same-center | double n=10 |  | 0.96 | 0.94 | 1.00 | 1.01 | 0.99 | 1.01 | 0.99 | 0.97 |
| VRR same-center | float n=1 |  | 0.98 | 1.05 | 1.09 | 1.02 | 1.07 | 1.06 | 1.03 | 1.03 |
| VRR same-center | float n=2 |  | 0.97 | 1.03 | 0.97 | 1.05 | 1.02 | 0.97 | 0.99 | 0.99 |
| VRR same-center | float n=10 |  | 1.01 | 0.99 | 0.97 | 0.96 | 1.01 | 0.95 | 1.02 | 0.97 |
| HRR | double n=1 |  |  |  |  |  |  |  |  |  |
| HRR | double n=2 |  |  |  |  |  |  |  |  |  |
| HRR | double n=10 |  |  |  |  |  |  |  |  |  |
| HRR | float n=1 |  |  |  |  |  |  |  |  |  |
| HRR | float n=2 |  |  |  |  |  |  |  |  |  |
| HRR | float n=10 |  |  |  |  |  |  |  |  |  |
| HRR same-center | double n=1 |  |  | 1.01 | 1.13 | 1.04 | 1.03 | 1.04 | 1.02 | 0.98 |
| HRR same-center | double n=2 |  |  | 1.01 | 1.08 | 0.99 | 1.02 | 1.02 | 1.01 | 0.96 |
| HRR same-center | double n=10 |  |  | 0.98 | 1.00 | 0.97 | 0.99 | 1.04 | 0.99 | 0.85 |
| HRR same-center | float n=1 |  |  | 1.01 | 1.06 | 1.03 | 1.01 | 1.00 | 0.99 | 1.07 |
| HRR same-center | float n=2 |  |  | 1.01 | 1.04 | 1.04 | 1.00 | 1.01 | 0.99 | 1.01 |
| HRR same-center | float n=10 |  |  | 1.02 | 1.03 | 1.05 | 0.99 | 0.97 | 0.94 | 0.88 |

### ng2 vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR |  |  |  |  |  |  |
| VRR same-center | 1.06 [0.85 .. 1.53] | 1.01 [0.81 .. 1.40] | 1.66 [0.92 .. 3.41] | 1.10 [0.90 .. 1.54] | 1.04 [0.90 .. 1.45] | 1.20 [0.75 .. 2.00] |
| HRR |  |  |  |  |  |  |
| HRR same-center | 1.10 [0.97 .. 1.30] | 1.12 [1.00 .. 1.25] | 1.28 [1.14 .. 1.60] | 1.11 [0.86 .. 1.64] | 1.15 [0.85 .. 1.58] | 1.11 [0.89 .. 1.44] |
| all | 1.07 [0.85 .. 1.53] | 1.05 [0.81 .. 1.40] | 1.50 [0.92 .. 3.41] | 1.11 [0.86 .. 1.64] | 1.08 [0.85 .. 1.58] | 1.17 [0.75 .. 2.00] |

#### ng2 vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  |  |  |  |  |  |
| VRR | double n=2 |  |  |  |  |  |  |  |  |  |
| VRR | double n=10 |  |  |  |  |  |  |  |  |  |
| VRR | float n=1 |  |  |  |  |  |  |  |  |  |
| VRR | float n=2 |  |  |  |  |  |  |  |  |  |
| VRR | float n=10 |  |  |  |  |  |  |  |  |  |
| VRR same-center | double n=1 |  | 1.00 | 1.04 | 1.14 | 0.98 | 1.06 | 0.99 | 1.05 | 1.13 |
| VRR same-center | double n=2 |  | 1.00 | 1.00 | 1.00 | 1.04 | 0.98 | 0.99 | 0.99 | 1.06 |
| VRR same-center | double n=10 |  | 0.98 | 0.98 | 1.08 | 1.15 | 1.65 | 1.99 | 2.21 | 2.22 |
| VRR same-center | float n=1 |  | 1.01 | 1.05 | 1.12 | 1.06 | 1.07 | 1.10 | 1.15 | 1.13 |
| VRR same-center | float n=2 |  | 1.00 | 1.02 | 0.97 | 1.08 | 0.97 | 1.03 | 1.06 | 1.11 |
| VRR same-center | float n=10 |  | 1.01 | 0.96 | 0.84 | 0.83 | 1.12 | 1.29 | 1.51 | 1.59 |
| HRR | double n=1 |  |  |  |  |  |  |  |  |  |
| HRR | double n=2 |  |  |  |  |  |  |  |  |  |
| HRR | double n=10 |  |  |  |  |  |  |  |  |  |
| HRR | float n=1 |  |  |  |  |  |  |  |  |  |
| HRR | float n=2 |  |  |  |  |  |  |  |  |  |
| HRR | float n=10 |  |  |  |  |  |  |  |  |  |
| HRR same-center | double n=1 |  |  | 0.97 | 1.18 | 1.14 | 1.11 | 1.04 | 1.13 | 1.08 |
| HRR same-center | double n=2 |  |  | 1.01 | 1.23 | 1.15 | 1.12 | 1.06 | 1.15 | 1.12 |
| HRR same-center | double n=10 |  |  | 1.15 | 1.15 | 1.24 | 1.18 | 1.25 | 1.25 | 1.45 |
| HRR same-center | float n=1 |  |  | 0.91 | 0.95 | 1.03 | 1.07 | 1.08 | 1.07 | 1.34 |
| HRR same-center | float n=2 |  |  | 0.85 | 1.12 | 1.06 | 1.11 | 1.08 | 1.12 | 1.37 |
| HRR same-center | float n=10 |  |  | 0.93 | 1.12 | 1.02 | 0.97 | 1.03 | 1.09 | 1.35 |

### ng vs orig: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR |  |  |  |  |  |  |
| VRR same-center | 1.05 [0.86 .. 1.53] | 1.73 [1.08 .. 2.74] | 4.95 [2.20 .. 9.65] | 1.12 [0.83 .. 1.53] | 1.83 [1.14 .. 2.56] | 4.27 [2.04 .. 9.73] |
| HRR |  |  |  |  |  |  |
| HRR same-center | 1.34 [1.05 .. 1.94] | 1.55 [1.14 .. 2.48] | 2.75 [2.01 .. 5.12] | 1.49 [1.10 .. 2.03] | 1.89 [1.34 .. 2.47] | 2.94 [2.04 .. 4.58] |
| all | 1.15 [0.86 .. 1.94] | 1.66 [1.08 .. 2.74] | 3.94 [2.01 .. 9.65] | 1.25 [0.83 .. 2.03] | 1.85 [1.14 .. 2.56] | 3.69 [2.04 .. 9.73] |

#### ng vs orig by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  |  |  |  |  |  |
| VRR | double n=2 |  |  |  |  |  |  |  |  |  |
| VRR | double n=10 |  |  |  |  |  |  |  |  |  |
| VRR | float n=1 |  |  |  |  |  |  |  |  |  |
| VRR | float n=2 |  |  |  |  |  |  |  |  |  |
| VRR | float n=10 |  |  |  |  |  |  |  |  |  |
| VRR same-center | double n=1 |  | 1.01 | 1.02 | 1.01 | 1.02 | 1.05 | 1.01 | 1.05 | 1.12 |
| VRR same-center | double n=2 |  | 1.21 | 1.10 | 1.48 | 1.51 | 1.65 | 1.77 | 1.97 | 2.30 |
| VRR same-center | double n=10 |  | 3.63 | 2.33 | 3.33 | 2.82 | 4.35 | 5.41 | 6.96 | 8.31 |
| VRR same-center | float n=1 |  | 1.04 | 1.06 | 1.15 | 1.08 | 1.06 | 1.12 | 1.19 | 1.13 |
| VRR same-center | float n=2 |  | 1.28 | 1.18 | 1.37 | 1.47 | 1.88 | 1.92 | 2.20 | 2.36 |
| VRR same-center | float n=10 |  | 3.26 | 2.17 | 2.79 | 2.43 | 3.59 | 3.88 | 6.21 | 8.14 |
| HRR | double n=1 |  |  |  |  |  |  |  |  |  |
| HRR | double n=2 |  |  |  |  |  |  |  |  |  |
| HRR | double n=10 |  |  |  |  |  |  |  |  |  |
| HRR | float n=1 |  |  |  |  |  |  |  |  |  |
| HRR | float n=2 |  |  |  |  |  |  |  |  |  |
| HRR | float n=10 |  |  |  |  |  |  |  |  |  |
| HRR same-center | double n=1 |  |  | 1.12 | 1.39 | 1.50 | 1.34 | 1.18 | 1.37 | 1.40 |
| HRR same-center | double n=2 |  |  | 1.29 | 1.82 | 1.61 | 1.50 | 1.33 | 1.58 | 1.66 |
| HRR same-center | double n=10 |  |  | 2.55 | 2.93 | 2.07 | 2.51 | 2.41 | 2.83 | 3.50 |
| HRR same-center | float n=1 |  |  | 1.10 | 1.14 | 1.31 | 1.36 | 1.55 | 1.63 | 1.68 |
| HRR same-center | float n=2 |  |  | 1.34 | 1.75 | 1.56 | 1.76 | 1.81 | 2.04 | 2.22 |
| HRR same-center | float n=10 |  |  | 2.04 | 2.82 | 2.30 | 2.83 | 2.32 | 2.93 | 4.23 |

### Accuracy: max over kernels of max|err| / max|ref| (long double reference, one batch)

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| orig | 3.5e-16 (VRR_S_I_SAMECENTER) | 7.0e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_S_K_SAMECENTER) | 4.7e-07 (VRR_S_K_SAMECENTER) |
| ng1 | 3.5e-16 (VRR_S_I_SAMECENTER) | 7.0e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_S_K_SAMECENTER) | 4.7e-07 (VRR_S_K_SAMECENTER) |
| ng2 | 3.5e-16 (VRR_S_I_SAMECENTER) | 7.8e-16 (VRR_S_K_SAMECENTER) | 2.3e-07 (VRR_P_J_SAMECENTER) | 4.7e-07 (VRR_S_K_SAMECENTER) |
| ng | 2.9e-16 (VRR_S_G_SAMECENTER) | 6.1e-16 (VRR_S_K_SAMECENTER) | 1.6e-07 (VRR_S_G_SAMECENTER) | 3.4e-07 (VRR_S_K_SAMECENTER) |

Kernels more than 10x less accurate than orig (and above 1e-14 double / 1e-6 float): none

