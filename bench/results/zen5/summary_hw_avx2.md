## cxx: g++  flags: -std=c++11 -O3 -march=x86-64-v3 -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  rounds: 21  layouts: 5

### ng_tile8k vs ng: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.24 [0.78 .. 1.55] | 1.34 [0.89 .. 1.63] | 1.55 [0.98 .. 1.97] | 0.86 [0.75 .. 1.00] | 0.83 [0.73 .. 0.96] | 0.89 [0.76 .. 1.01] |
| VRR same-center | 1.93 [1.39 .. 2.70] | 3.68 [2.75 .. 4.92] | 6.32 [5.00 .. 7.98] | 1.23 [1.19 .. 1.26] | 1.19 [1.12 .. 1.25] | 1.41 [1.36 .. 1.46] |
| HRR | 1.33 [1.09 .. 1.55] | 1.42 [1.06 .. 1.62] | 1.72 [0.99 .. 2.31] | 1.09 [1.02 .. 1.25] | 0.98 [0.77 .. 1.10] | 1.02 [0.91 .. 1.11] |
| HRR same-center | 0.93 [0.93 .. 0.93] | 0.78 [0.78 .. 0.78] | 1.01 [1.01 .. 1.01] | 0.52 [0.52 .. 0.52] | 0.57 [0.57 .. 0.57] | 0.87 [0.87 .. 0.87] |
| all | 1.32 [0.78 .. 2.70] | 1.48 [0.78 .. 4.92] | 1.83 [0.98 .. 7.98] | 0.95 [0.52 .. 1.26] | 0.90 [0.57 .. 1.25] | 0.98 [0.76 .. 1.46] |

#### ng_tile8k vs ng by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  | 0.78 | 1.14 | 1.44 | 1.55 | 1.29 |
| VRR | double n=2 |  |  |  |  | 0.89 | 1.16 | 1.44 | 1.63 | 1.52 |
| VRR | double n=10 |  |  |  |  | 0.98 | 1.18 | 1.91 | 1.85 | 1.78 |
| VRR | float n=1 |  |  |  |  | 0.81 | 0.88 | 0.89 | 0.75 | 0.88 |
| VRR | float n=2 |  |  |  |  | 0.91 | 0.95 | 0.73 | 0.76 | 0.84 |
| VRR | float n=10 |  |  |  |  | 0.94 | 0.99 | 1.00 | 0.76 | 0.81 |
| VRR same-center | double n=1 |  |  |  |  |  |  | 2.70 |  | 1.39 |
| VRR same-center | double n=2 |  |  |  |  |  |  | 4.92 |  | 2.75 |
| VRR same-center | double n=10 |  |  |  |  |  |  | 7.98 |  | 5.00 |
| VRR same-center | float n=1 |  |  |  |  |  |  | 1.19 |  | 1.26 |
| VRR same-center | float n=2 |  |  |  |  |  |  | 1.25 |  | 1.12 |
| VRR same-center | float n=10 |  |  |  |  |  |  | 1.36 |  | 1.46 |
| HRR | double n=1 |  |  |  |  | 1.09 | 1.09 | 1.39 | 1.55 | 1.43 |
| HRR | double n=2 |  |  |  |  | 1.06 | 1.12 | 1.62 | 1.61 | 1.55 |
| HRR | double n=10 |  |  |  |  | 0.99 | 1.24 | 1.96 | 2.31 | 2.00 |
| HRR | float n=1 |  |  |  |  | 1.11 | 1.08 | 1.02 | 1.09 | 1.10 |
| HRR | float n=2 |  |  |  |  | 1.06 | 1.05 | 0.77 | 0.97 | 1.01 |
| HRR | float n=10 |  |  |  |  | 0.96 | 1.04 | 0.98 | 1.10 | 1.03 |
| HRR same-center | double n=1 |  |  |  |  |  |  |  |  | 0.93 |
| HRR same-center | double n=2 |  |  |  |  |  |  |  |  | 0.78 |
| HRR same-center | double n=10 |  |  |  |  |  |  |  |  | 1.01 |
| HRR same-center | float n=1 |  |  |  |  |  |  |  |  | 0.52 |
| HRR same-center | float n=2 |  |  |  |  |  |  |  |  | 0.57 |
| HRR same-center | float n=10 |  |  |  |  |  |  |  |  | 0.87 |

### ng_tile vs ng: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.34 [0.80 .. 2.08] | 1.38 [0.90 .. 1.71] | 1.54 [0.98 .. 1.99] | 0.87 [0.75 .. 1.00] | 0.86 [0.76 .. 0.96] | 0.89 [0.76 .. 1.02] |
| VRR same-center | 2.79 [1.39 .. 5.62] | 4.29 [2.82 .. 6.53] | 6.21 [5.04 .. 7.66] | 1.25 [1.24 .. 1.26] | 1.17 [1.13 .. 1.21] | 1.30 [1.17 .. 1.45] |
| HRR | 1.34 [1.02 .. 1.54] | 1.42 [0.99 .. 1.68] | 1.78 [0.97 .. 2.33] | 1.11 [1.03 .. 1.24] | 1.03 [0.92 .. 1.12] | 1.00 [0.91 .. 1.09] |
| HRR same-center | 0.91 [0.91 .. 0.91] | 0.77 [0.77 .. 0.77] | 0.94 [0.94 .. 0.94] | 0.57 [0.57 .. 0.57] | 0.55 [0.55 .. 0.55] | 0.86 [0.86 .. 0.86] |
| all | 1.42 [0.80 .. 5.62] | 1.52 [0.77 .. 6.53] | 1.83 [0.94 .. 7.66] | 0.97 [0.57 .. 1.26] | 0.93 [0.55 .. 1.21] | 0.96 [0.76 .. 1.45] |

#### ng_tile vs ng by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  | 0.80 | 1.11 | 2.05 | 1.53 | 1.29 |
| VRR | double n=2 |  |  |  |  | 0.90 | 1.14 | 1.67 | 1.67 | 1.50 |
| VRR | double n=10 |  |  |  |  | 0.98 | 1.16 | 1.89 | 1.84 | 1.78 |
| VRR | float n=1 |  |  |  |  | 0.83 | 0.89 | 0.92 | 0.75 | 0.87 |
| VRR | float n=2 |  |  |  |  | 0.91 | 0.95 | 0.87 | 0.76 | 0.84 |
| VRR | float n=10 |  |  |  |  | 0.94 | 0.97 | 0.99 | 0.76 | 0.80 |
| VRR same-center | double n=1 |  |  |  |  |  |  | 5.62 |  | 1.39 |
| VRR same-center | double n=2 |  |  |  |  |  |  | 6.53 |  | 2.82 |
| VRR same-center | double n=10 |  |  |  |  |  |  | 7.66 |  | 5.04 |
| VRR same-center | float n=1 |  |  |  |  |  |  | 1.24 |  | 1.26 |
| VRR same-center | float n=2 |  |  |  |  |  |  | 1.21 |  | 1.13 |
| VRR same-center | float n=10 |  |  |  |  |  |  | 1.17 |  | 1.45 |
| HRR | double n=1 |  |  |  |  | 1.10 | 1.02 | 1.52 | 1.54 | 1.43 |
| HRR | double n=2 |  |  |  |  | 0.99 | 1.10 | 1.68 | 1.66 | 1.55 |
| HRR | double n=10 |  |  |  |  | 0.97 | 1.20 | 1.89 | 2.21 | 2.27 |
| HRR | float n=1 |  |  |  |  | 1.10 | 1.12 | 1.07 | 1.20 | 1.10 |
| HRR | float n=2 |  |  |  |  | 1.06 | 1.06 | 0.92 | 1.12 | 1.01 |
| HRR | float n=10 |  |  |  |  | 0.97 | 1.03 | 0.98 | 1.08 | 0.98 |
| HRR same-center | double n=1 |  |  |  |  |  |  |  |  | 0.91 |
| HRR same-center | double n=2 |  |  |  |  |  |  |  |  | 0.77 |
| HRR same-center | double n=10 |  |  |  |  |  |  |  |  | 0.94 |
| HRR same-center | float n=1 |  |  |  |  |  |  |  |  | 0.57 |
| HRR same-center | float n=2 |  |  |  |  |  |  |  |  | 0.55 |
| HRR same-center | float n=10 |  |  |  |  |  |  |  |  | 0.86 |

### ng_tile32k vs ng: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.46 [0.76 .. 2.02] | 1.52 [0.86 .. 1.99] | 1.66 [0.97 .. 2.22] | 0.93 [0.83 .. 1.17] | 0.95 [0.89 .. 1.06] | 0.96 [0.89 .. 1.00] |
| VRR same-center | 4.23 [3.32 .. 5.39] | 4.94 [3.87 .. 6.31] | 6.28 [5.32 .. 7.42] | 1.28 [1.20 .. 1.37] | 1.24 [1.18 .. 1.30] | 1.24 [1.12 .. 1.37] |
| HRR | 1.38 [1.03 .. 1.59] | 1.46 [0.99 .. 1.72] | 1.73 [0.98 .. 2.23] | 1.19 [1.11 .. 1.43] | 1.12 [1.05 .. 1.25] | 1.05 [0.97 .. 1.13] |
| HRR same-center | 0.75 [0.75 .. 0.75] | 0.79 [0.79 .. 0.79] | 0.93 [0.93 .. 0.93] | 0.57 [0.57 .. 0.57] | 0.55 [0.55 .. 0.55] | 0.86 [0.86 .. 0.86] |
| all | 1.54 [0.75 .. 5.39] | 1.64 [0.79 .. 6.31] | 1.88 [0.93 .. 7.42] | 1.02 [0.57 .. 1.43] | 1.00 [0.55 .. 1.30] | 1.01 [0.86 .. 1.37] |

#### ng_tile32k vs ng by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  | 0.76 | 1.05 | 2.01 | 1.85 | 1.68 |
| VRR | double n=2 |  |  |  |  | 0.86 | 1.10 | 1.80 | 1.99 | 1.88 |
| VRR | double n=10 |  |  |  |  | 0.97 | 1.15 | 1.92 | 2.17 | 2.10 |
| VRR | float n=1 |  |  |  |  | 0.83 | 0.89 | 0.92 | 0.86 | 1.02 |
| VRR | float n=2 |  |  |  |  | 0.92 | 0.95 | 0.93 | 0.89 | 0.98 |
| VRR | float n=10 |  |  |  |  | 0.94 | 0.97 | 1.00 | 0.89 | 0.95 |
| VRR same-center | double n=1 |  |  |  |  |  |  | 5.39 |  | 3.32 |
| VRR same-center | double n=2 |  |  |  |  |  |  | 6.31 |  | 3.87 |
| VRR same-center | double n=10 |  |  |  |  |  |  | 7.42 |  | 5.32 |
| VRR same-center | float n=1 |  |  |  |  |  |  | 1.20 |  | 1.37 |
| VRR same-center | float n=2 |  |  |  |  |  |  | 1.18 |  | 1.30 |
| VRR same-center | float n=10 |  |  |  |  |  |  | 1.12 |  | 1.37 |
| HRR | double n=1 |  |  |  |  | 1.10 | 1.03 | 1.53 | 1.59 | 1.51 |
| HRR | double n=2 |  |  |  |  | 0.99 | 1.08 | 1.61 | 1.72 | 1.68 |
| HRR | double n=10 |  |  |  |  | 0.98 | 1.17 | 1.85 | 2.23 | 2.15 |
| HRR | float n=1 |  |  |  |  | 1.11 | 1.11 | 1.11 | 1.27 | 1.24 |
| HRR | float n=2 |  |  |  |  | 1.06 | 1.05 | 1.06 | 1.19 | 1.15 |
| HRR | float n=10 |  |  |  |  | 0.97 | 1.03 | 1.00 | 1.10 | 1.09 |
| HRR same-center | double n=1 |  |  |  |  |  |  |  |  | 0.75 |
| HRR same-center | double n=2 |  |  |  |  |  |  |  |  | 0.79 |
| HRR same-center | double n=10 |  |  |  |  |  |  |  |  | 0.93 |
| HRR same-center | float n=1 |  |  |  |  |  |  |  |  | 0.57 |
| HRR same-center | float n=2 |  |  |  |  |  |  |  |  | 0.55 |
| HRR same-center | float n=10 |  |  |  |  |  |  |  |  | 0.86 |

### ng_tile_greedy vs ng: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.39 [0.87 .. 2.11] | 1.45 [0.97 .. 1.76] | 1.68 [1.05 .. 2.60] | 0.91 [0.77 .. 1.00] | 0.91 [0.77 .. 1.05] | 0.97 [0.75 .. 1.14] |
| VRR same-center | 2.86 [1.42 .. 5.78] | 4.23 [2.47 .. 7.25] | 6.84 [5.09 .. 9.18] | 1.27 [1.27 .. 1.27] | 1.38 [1.32 .. 1.43] | 1.48 [1.39 .. 1.57] |
| HRR | 1.37 [1.02 .. 1.59] | 1.48 [1.01 .. 1.79] | 1.85 [0.99 .. 2.47] | 1.16 [1.06 .. 1.30] | 1.09 [1.01 .. 1.19] | 1.13 [0.96 .. 1.21] |
| HRR same-center | 0.92 [0.92 .. 0.92] | 0.77 [0.77 .. 0.77] | 0.95 [0.95 .. 0.95] | 0.56 [0.56 .. 0.56] | 0.55 [0.55 .. 0.55] | 0.87 [0.87 .. 0.87] |
| all | 1.46 [0.87 .. 5.78] | 1.59 [0.77 .. 7.25] | 1.96 [0.95 .. 9.18] | 1.00 [0.56 .. 1.30] | 0.99 [0.55 .. 1.43] | 1.06 [0.75 .. 1.57] |

#### ng_tile_greedy vs ng by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  | 0.87 | 1.17 | 2.11 | 1.58 | 1.32 |
| VRR | double n=2 |  |  |  |  | 0.97 | 1.23 | 1.73 | 1.71 | 1.57 |
| VRR | double n=10 |  |  |  |  | 1.05 | 1.27 | 2.02 | 1.83 | 2.04 |
| VRR | float n=1 |  |  |  |  | 0.90 | 0.95 | 0.96 | 0.77 | 0.90 |
| VRR | float n=2 |  |  |  |  | 0.98 | 1.02 | 0.89 | 0.77 | 0.88 |
| VRR | float n=10 |  |  |  |  | 1.00 | 1.06 | 1.06 | 0.75 | 0.92 |
| VRR same-center | double n=1 |  |  |  |  |  |  | 5.78 |  | 1.42 |
| VRR same-center | double n=2 |  |  |  |  |  |  | 7.25 |  | 2.47 |
| VRR same-center | double n=10 |  |  |  |  |  |  | 9.18 |  | 5.09 |
| VRR same-center | float n=1 |  |  |  |  |  |  | 1.27 |  | 1.27 |
| VRR same-center | float n=2 |  |  |  |  |  |  | 1.32 |  | 1.43 |
| VRR same-center | float n=10 |  |  |  |  |  |  | 1.39 |  | 1.57 |
| HRR | double n=1 |  |  |  |  | 1.13 | 1.02 | 1.53 | 1.59 | 1.49 |
| HRR | double n=2 |  |  |  |  | 1.01 | 1.13 | 1.79 | 1.73 | 1.65 |
| HRR | double n=10 |  |  |  |  | 0.99 | 1.29 | 2.14 | 2.44 | 2.22 |
| HRR | float n=1 |  |  |  |  | 1.15 | 1.15 | 1.13 | 1.27 | 1.14 |
| HRR | float n=2 |  |  |  |  | 1.09 | 1.11 | 1.07 | 1.19 | 1.06 |
| HRR | float n=10 |  |  |  |  | 0.96 | 1.10 | 1.14 | 1.21 | 1.17 |
| HRR same-center | double n=1 |  |  |  |  |  |  |  |  | 0.92 |
| HRR same-center | double n=2 |  |  |  |  |  |  |  |  | 0.77 |
| HRR same-center | double n=10 |  |  |  |  |  |  |  |  | 0.95 |
| HRR same-center | float n=1 |  |  |  |  |  |  |  |  | 0.56 |
| HRR same-center | float n=2 |  |  |  |  |  |  |  |  | 0.55 |
| HRR same-center | float n=10 |  |  |  |  |  |  |  |  | 0.87 |

### Accuracy: max over kernels of max|err| / max|ref| (long double reference)

| variant | double random | double physical | float random | float physical |
| --- | --- | --- | --- | --- |
| ng | 5.5e-16 (HRR_F_D) | 1.8e-14 (HRR_F_H) | 2.6e-07 (VRR_F_D) | 7.3e-06 (HRR_F_H) |
| ng_tile8k | 5.5e-16 (HRR_F_D) | 1.8e-14 (HRR_F_H) | 2.6e-07 (VRR_F_D) | 7.3e-06 (HRR_F_H) |
| ng_tile | 5.5e-16 (HRR_F_D) | 1.8e-14 (HRR_F_H) | 2.6e-07 (VRR_F_D) | 7.3e-06 (HRR_F_H) |
| ng_tile32k | 5.5e-16 (HRR_F_D) | 1.8e-14 (HRR_F_H) | 2.6e-07 (VRR_F_D) | 7.3e-06 (HRR_F_H) |
| ng_tile_greedy | 5.5e-16 (HRR_F_D) | 2.2e-14 (HRR_F_H) | 2.6e-07 (VRR_F_D) | 6.7e-06 (HRR_F_H) |

Kernels more than 10x less accurate than ng (and above 1e-14 double / 1e-6 float): none

### Fastest variant per kernel (time relative to ng; ties within 3% listed)

| kernel | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| HRR_D_D | ng_tile_greedy (1.13x) | ng_tile8k (1.06x) | ng, ng_tile_greedy, ng_tile8k, ng_tile32k (1.00x) | ng_tile_greedy (1.15x) | ng_tile_greedy, ng_tile, ng_tile8k, ng_tile32k (1.09x) | ng (1.00x) |
| HRR_F_D | ng_tile8k (1.09x) | ng_tile_greedy, ng_tile8k (1.13x) | ng_tile_greedy (1.29x) | ng_tile_greedy (1.15x) | ng_tile_greedy (1.11x) | ng_tile_greedy (1.10x) |
| HRR_F_F | ng_tile32k, ng_tile_greedy, ng_tile (1.53x) | ng_tile_greedy (1.79x) | ng_tile_greedy (2.14x) | ng_tile_greedy, ng_tile32k (1.13x) | ng_tile_greedy, ng_tile32k (1.07x) | ng_tile_greedy (1.14x) |
| HRR_G_F | ng_tile_greedy, ng_tile32k, ng_tile8k (1.59x) | ng_tile_greedy, ng_tile32k (1.73x) | ng_tile_greedy (2.44x) | ng_tile_greedy, ng_tile32k (1.27x) | ng_tile_greedy, ng_tile32k (1.19x) | ng_tile_greedy (1.21x) |
| HRR_F_H | ng_tile32k, ng_tile_greedy (1.51x) | ng_tile_greedy, ng_tile32k (1.68x) | ng_tile_greedy (2.47x) | ng_tile32k (1.14x) | ng_tile32k (1.11x) | ng_tile_greedy (1.19x) |
| HRR_G_G | ng_tile_greedy, ng_tile32k (1.51x) | ng_tile32k, ng_tile_greedy (1.69x) | ng_tile (2.33x) | ng_tile32k (1.17x) | ng_tile32k (1.10x) | ng_tile_greedy (1.17x) |
| HRR_H_F | ng_tile32k (1.52x) | ng_tile32k (1.68x) | ng_tile, ng_tile32k (2.24x) | ng_tile32k (1.43x) | ng_tile32k (1.25x) | ng_tile_greedy, ng_tile32k (1.15x) |
| HRR_G_G_SAMECENTER | ng (1.00x) | ng (1.00x) | ng_tile8k, ng (1.01x) | ng (1.00x) | ng (1.00x) | ng (1.00x) |
| VRR_D_D | ng (1.00x) | ng (1.00x) | ng_tile_greedy (1.05x) | ng (1.00x) | ng, ng_tile_greedy (1.00x) | ng_tile_greedy, ng (1.00x) |
| VRR_D_F | ng_tile_greedy (1.14x) | ng_tile_greedy (1.23x) | ng_tile_greedy (1.30x) | ng, ng_tile_greedy (1.00x) | ng_tile_greedy (1.05x) | ng_tile_greedy (1.09x) |
| VRR_F_D | ng_tile_greedy, ng_tile8k, ng_tile (1.19x) | ng_tile_greedy, ng_tile8k (1.22x) | ng_tile_greedy, ng_tile8k (1.24x) | ng (1.00x) | ng, ng_tile_greedy (1.00x) | ng_tile_greedy (1.03x) |
| VRR_F_F | ng_tile_greedy, ng_tile (2.11x) | ng_tile32k (1.83x) | ng_tile_greedy, ng_tile32k, ng_tile (2.03x) | ng, ng_tile_greedy (1.00x) | ng (1.00x) | ng_tile_greedy, ng_tile, ng_tile8k (1.03x) |
| VRR_G_D | ng_tile_greedy (2.10x) | ng_tile32k, ng_tile_greedy (1.77x) | ng_tile_greedy (2.02x) | ng (1.00x) | ng (1.00x) | ng_tile_greedy (1.08x) |
| VRR_G_F | ng_tile32k (1.85x) | ng_tile32k (1.99x) | ng_tile32k (2.17x) | ng (1.00x) | ng (1.00x) | ng (1.00x) |
| VRR_G_G | ng_tile32k (1.63x) | ng_tile32k (1.73x) | ng_tile32k (1.97x) | ng_tile32k (1.17x) | ng_tile32k (1.06x) | ng (1.00x) |
| VRR_H_F | ng_tile32k (1.68x) | ng_tile32k (1.98x) | ng_tile32k (2.22x) | ng, ng_tile32k (1.00x) | ng (1.00x) | ng (1.00x) |
| VRR_I_D | ng_tile32k (1.74x) | ng_tile32k (1.95x) | ng_tile_greedy (2.60x) | ng (1.00x) | ng (1.00x) | ng_tile_greedy (1.14x) |
| VRR_F_F_SAMECENTER | ng_tile_greedy, ng_tile (5.78x) | ng_tile_greedy (7.25x) | ng_tile_greedy (9.18x) | ng_tile_greedy, ng_tile (1.27x) | ng_tile_greedy (1.32x) | ng_tile_greedy, ng_tile8k (1.39x) |
| VRR_G_G_SAMECENTER | ng_tile32k (3.32x) | ng_tile32k (3.87x) | ng_tile32k (5.32x) | ng_tile32k (1.37x) | ng_tile_greedy (1.43x) | ng_tile_greedy (1.57x) |

