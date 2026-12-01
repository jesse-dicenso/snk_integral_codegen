## cxx: g++  flags: -std=c++11 -O3 -march=native -ffast-math -fopenmp-simd  cpu: 5  nprim: 1,2,10  gb: 128  rounds: 21  layouts: 5

### ng_tile8k vs ng: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.11 [0.76 .. 1.40] | 1.25 [1.06 .. 1.51] | 1.61 [1.31 .. 1.95] | 0.93 [0.78 .. 1.12] | 0.98 [0.85 .. 1.21] | 1.23 [1.16 .. 1.32] |
| VRR same-center | 1.19 [1.06 .. 1.33] | 1.76 [1.64 .. 1.89] | 3.03 [2.85 .. 3.23] | 0.64 [0.60 .. 0.67] | 0.95 [0.92 .. 0.98] | 1.46 [1.38 .. 1.55] |
| HRR | 1.24 [1.11 .. 1.39] | 1.29 [1.19 .. 1.38] | 1.61 [1.33 .. 1.84] | 1.13 [1.01 .. 1.22] | 1.13 [1.01 .. 1.29] | 1.28 [1.22 .. 1.35] |
| HRR same-center | 1.00 [1.00 .. 1.00] | 0.94 [0.94 .. 0.94] | 1.26 [1.26 .. 1.26] | 1.19 [1.19 .. 1.19] | 1.21 [1.21 .. 1.21] | 1.32 [1.32 .. 1.32] |
| all | 1.16 [0.76 .. 1.40] | 1.30 [0.94 .. 1.89] | 1.70 [1.26 .. 3.23] | 0.97 [0.60 .. 1.22] | 1.04 [0.85 .. 1.29] | 1.28 [1.16 .. 1.55] |

#### ng_tile8k vs ng by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  | 0.76 | 1.00 | 1.35 | 1.28 | 1.12 |
| VRR | double n=2 |  |  |  |  | 1.06 | 1.17 | 1.47 | 1.51 | 1.18 |
| VRR | double n=10 |  |  |  |  | 1.32 | 1.32 | 1.64 | 1.88 | 1.85 |
| VRR | float n=1 |  |  |  |  | 0.78 | 0.80 | 0.94 | 1.01 | 1.05 |
| VRR | float n=2 |  |  |  |  | 0.97 | 1.00 | 1.16 | 0.95 | 0.88 |
| VRR | float n=10 |  |  |  |  | 1.16 | 1.16 | 1.28 | 1.26 | 1.25 |
| VRR same-center | double n=1 |  |  |  |  |  |  | 1.33 |  | 1.06 |
| VRR same-center | double n=2 |  |  |  |  |  |  | 1.89 |  | 1.64 |
| VRR same-center | double n=10 |  |  |  |  |  |  | 2.85 |  | 3.23 |
| VRR same-center | float n=1 |  |  |  |  |  |  | 0.60 |  | 0.67 |
| VRR same-center | float n=2 |  |  |  |  |  |  | 0.92 |  | 0.98 |
| VRR same-center | float n=10 |  |  |  |  |  |  | 1.38 |  | 1.55 |
| HRR | double n=1 |  |  |  |  | 1.17 | 1.11 | 1.26 | 1.28 | 1.30 |
| HRR | double n=2 |  |  |  |  | 1.23 | 1.19 | 1.34 | 1.38 | 1.31 |
| HRR | double n=10 |  |  |  |  | 1.33 | 1.38 | 1.60 | 1.78 | 1.76 |
| HRR | float n=1 |  |  |  |  | 1.10 | 1.11 | 1.01 | 1.22 | 1.15 |
| HRR | float n=2 |  |  |  |  | 1.20 | 1.23 | 1.14 | 1.29 | 1.03 |
| HRR | float n=10 |  |  |  |  | 1.22 | 1.30 | 1.27 | 1.35 | 1.29 |
| HRR same-center | double n=1 |  |  |  |  |  |  |  |  | 1.00 |
| HRR same-center | double n=2 |  |  |  |  |  |  |  |  | 0.94 |
| HRR same-center | double n=10 |  |  |  |  |  |  |  |  | 1.26 |
| HRR same-center | float n=1 |  |  |  |  |  |  |  |  | 1.19 |
| HRR same-center | float n=2 |  |  |  |  |  |  |  |  | 1.21 |
| HRR same-center | float n=10 |  |  |  |  |  |  |  |  | 1.32 |

### ng_tile vs ng: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.11 [0.79 .. 1.39] | 1.17 [1.08 .. 1.50] | 1.59 [1.30 .. 1.95] | 0.91 [0.80 .. 1.12] | 0.92 [0.80 .. 1.01] | 1.20 [1.14 .. 1.25] |
| VRR same-center | 1.27 [1.07 .. 1.51] | 1.80 [1.63 .. 1.99] | 3.05 [2.88 .. 3.23] | 0.62 [0.57 .. 0.67] | 0.95 [0.90 .. 1.00] | 1.46 [1.38 .. 1.54] |
| HRR | 1.30 [1.16 .. 1.58] | 1.34 [1.21 .. 1.50] | 1.64 [1.35 .. 1.86] | 1.14 [1.03 .. 1.22] | 1.10 [1.02 .. 1.28] | 1.28 [1.21 .. 1.37] |
| HRR same-center | 1.00 [1.00 .. 1.00] | 1.02 [1.02 .. 1.02] | 1.24 [1.24 .. 1.24] | 1.31 [1.31 .. 1.31] | 1.31 [1.31 .. 1.31] | 1.38 [1.38 .. 1.38] |
| all | 1.19 [0.79 .. 1.58] | 1.28 [1.02 .. 1.99] | 1.70 [1.24 .. 3.23] | 0.97 [0.57 .. 1.31] | 1.00 [0.80 .. 1.31] | 1.26 [1.14 .. 1.54] |

#### ng_tile vs ng by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  | 0.79 | 0.98 | 1.35 | 1.29 | 1.14 |
| VRR | double n=2 |  |  |  |  | 1.08 | 1.15 | 1.12 | 1.50 | 1.16 |
| VRR | double n=10 |  |  |  |  | 1.37 | 1.33 | 1.51 | 1.88 | 1.83 |
| VRR | float n=1 |  |  |  |  | 0.83 | 0.80 | 0.83 | 1.01 | 1.05 |
| VRR | float n=2 |  |  |  |  | 1.01 | 1.00 | 0.83 | 0.97 | 0.88 |
| VRR | float n=10 |  |  |  |  | 1.24 | 1.16 | 1.16 | 1.22 | 1.24 |
| VRR same-center | double n=1 |  |  |  |  |  |  | 1.51 |  | 1.07 |
| VRR same-center | double n=2 |  |  |  |  |  |  | 1.99 |  | 1.63 |
| VRR same-center | double n=10 |  |  |  |  |  |  | 2.88 |  | 3.23 |
| VRR same-center | float n=1 |  |  |  |  |  |  | 0.57 |  | 0.67 |
| VRR same-center | float n=2 |  |  |  |  |  |  | 0.90 |  | 1.00 |
| VRR same-center | float n=10 |  |  |  |  |  |  | 1.38 |  | 1.54 |
| HRR | double n=1 |  |  |  |  | 1.18 | 1.16 | 1.36 | 1.58 | 1.29 |
| HRR | double n=2 |  |  |  |  | 1.21 | 1.26 | 1.50 | 1.50 | 1.31 |
| HRR | double n=10 |  |  |  |  | 1.35 | 1.46 | 1.71 | 1.73 | 1.77 |
| HRR | float n=1 |  |  |  |  | 1.09 | 1.17 | 1.03 | 1.17 | 1.19 |
| HRR | float n=2 |  |  |  |  | 1.19 | 1.28 | 1.03 | 1.09 | 1.04 |
| HRR | float n=10 |  |  |  |  | 1.21 | 1.37 | 1.25 | 1.25 | 1.29 |
| HRR same-center | double n=1 |  |  |  |  |  |  |  |  | 1.00 |
| HRR same-center | double n=2 |  |  |  |  |  |  |  |  | 1.02 |
| HRR same-center | double n=10 |  |  |  |  |  |  |  |  | 1.24 |
| HRR same-center | float n=1 |  |  |  |  |  |  |  |  | 1.31 |
| HRR same-center | float n=2 |  |  |  |  |  |  |  |  | 1.31 |
| HRR same-center | float n=10 |  |  |  |  |  |  |  |  | 1.38 |

### ng_tile32k vs ng: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.14 [0.67 .. 1.55] | 1.24 [1.00 .. 1.40] | 1.47 [1.28 .. 1.75] | 0.81 [0.77 .. 0.90] | 0.92 [0.83 .. 1.01] | 1.12 [0.88 .. 1.24] |
| VRR same-center | 1.79 [1.55 .. 2.07] | 2.26 [2.07 .. 2.48] | 3.36 [2.95 .. 3.83] | 0.66 [0.57 .. 0.75] | 0.95 [0.91 .. 0.99] | 1.47 [1.40 .. 1.55] |
| HRR | 1.33 [1.17 .. 1.52] | 1.35 [1.20 .. 1.49] | 1.56 [1.35 .. 1.71] | 1.16 [1.08 .. 1.28] | 1.16 [1.04 .. 1.28] | 1.26 [1.08 .. 1.37] |
| HRR same-center | 1.00 [1.00 .. 1.00] | 1.04 [1.04 .. 1.04] | 1.30 [1.30 .. 1.30] | 1.31 [1.31 .. 1.31] | 1.31 [1.31 .. 1.31] | 1.37 [1.37 .. 1.37] |
| all | 1.26 [0.67 .. 2.07] | 1.35 [1.00 .. 2.48] | 1.63 [1.28 .. 3.83] | 0.93 [0.57 .. 1.31] | 1.02 [0.83 .. 1.31] | 1.22 [0.88 .. 1.55] |

#### ng_tile32k vs ng by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  | 0.67 | 0.92 | 1.35 | 1.55 | 1.26 |
| VRR | double n=2 |  |  |  |  | 1.00 | 1.11 | 1.33 | 1.35 | 1.34 |
| VRR | double n=10 |  |  |  |  | 1.39 | 1.31 | 1.59 | 1.38 | 1.55 |
| VRR | float n=1 |  |  |  |  | 0.83 | 0.81 | 0.80 | 0.90 | 0.78 |
| VRR | float n=2 |  |  |  |  | 1.01 | 0.99 | 0.93 | 0.87 | 0.85 |
| VRR | float n=10 |  |  |  |  | 1.24 | 1.16 | 1.21 | 1.19 | 0.98 |
| VRR same-center | double n=1 |  |  |  |  |  |  | 1.55 |  | 2.07 |
| VRR same-center | double n=2 |  |  |  |  |  |  | 2.07 |  | 2.48 |
| VRR same-center | double n=10 |  |  |  |  |  |  | 2.95 |  | 3.83 |
| VRR same-center | float n=1 |  |  |  |  |  |  | 0.57 |  | 0.75 |
| VRR same-center | float n=2 |  |  |  |  |  |  | 0.91 |  | 0.99 |
| VRR same-center | float n=10 |  |  |  |  |  |  | 1.40 |  | 1.55 |
| HRR | double n=1 |  |  |  |  | 1.17 | 1.19 | 1.32 | 1.52 | 1.39 |
| HRR | double n=2 |  |  |  |  | 1.20 | 1.25 | 1.44 | 1.49 | 1.36 |
| HRR | double n=10 |  |  |  |  | 1.35 | 1.51 | 1.69 | 1.71 | 1.57 |
| HRR | float n=1 |  |  |  |  | 1.11 | 1.17 | 1.09 | 1.22 | 1.17 |
| HRR | float n=2 |  |  |  |  | 1.19 | 1.28 | 1.13 | 1.22 | 1.10 |
| HRR | float n=10 |  |  |  |  | 1.21 | 1.37 | 1.30 | 1.30 | 1.21 |
| HRR same-center | double n=1 |  |  |  |  |  |  |  |  | 1.00 |
| HRR same-center | double n=2 |  |  |  |  |  |  |  |  | 1.04 |
| HRR same-center | double n=10 |  |  |  |  |  |  |  |  | 1.30 |
| HRR same-center | float n=1 |  |  |  |  |  |  |  |  | 1.31 |
| HRR same-center | float n=2 |  |  |  |  |  |  |  |  | 1.31 |
| HRR same-center | float n=10 |  |  |  |  |  |  |  |  | 1.37 |

### ng_tile_greedy vs ng: speedup (geometric mean [min .. max])

| group | double n=1 | double n=2 | double n=10 | float n=1 | float n=2 | float n=10 |
| --- | --- | --- | --- | --- | --- | --- |
| VRR | 1.17 [0.84 .. 1.51] | 1.19 [0.85 .. 1.50] | 1.69 [1.42 .. 1.96] | 0.94 [0.86 .. 1.06] | 0.98 [0.82 .. 1.16] | 1.30 [1.23 .. 1.36] |
| VRR same-center | 1.26 [1.05 .. 1.50] | 1.83 [1.65 .. 2.03] | 3.05 [2.87 .. 3.24] | 0.63 [0.58 .. 0.68] | 0.95 [0.91 .. 0.99] | 1.46 [1.38 .. 1.54] |
| HRR | 1.36 [1.23 .. 1.58] | 1.41 [1.27 .. 1.66] | 1.75 [1.37 .. 1.95] | 1.23 [1.16 .. 1.38] | 1.20 [1.07 .. 1.35] | 1.38 [1.21 .. 1.52] |
| HRR same-center | 1.01 [1.01 .. 1.01] | 1.02 [1.02 .. 1.02] | 1.26 [1.26 .. 1.26] | 1.31 [1.31 .. 1.31] | 1.33 [1.33 .. 1.33] | 1.39 [1.39 .. 1.39] |
| all | 1.23 [0.84 .. 1.58] | 1.31 [0.85 .. 2.03] | 1.79 [1.26 .. 3.24] | 1.02 [0.58 .. 1.38] | 1.07 [0.82 .. 1.35] | 1.35 [1.21 .. 1.54] |

#### ng_tile_greedy vs ng by LA+LB (geometric mean over kernels with that LA+LB)

| group | config | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VRR | double n=1 |  |  |  |  | 0.84 | 1.09 | 1.49 | 1.29 | 1.12 |
| VRR | double n=2 |  |  |  |  | 1.15 | 1.29 | 1.30 | 1.26 | 1.04 |
| VRR | double n=10 |  |  |  |  | 1.42 | 1.47 | 1.66 | 1.93 | 1.89 |
| VRR | float n=1 |  |  |  |  | 0.86 | 0.91 | 0.88 | 0.96 | 1.04 |
| VRR | float n=2 |  |  |  |  | 1.04 | 1.13 | 0.96 | 1.14 | 0.85 |
| VRR | float n=10 |  |  |  |  | 1.27 | 1.29 | 1.28 | 1.36 | 1.32 |
| VRR same-center | double n=1 |  |  |  |  |  |  | 1.50 |  | 1.05 |
| VRR same-center | double n=2 |  |  |  |  |  |  | 2.03 |  | 1.65 |
| VRR same-center | double n=10 |  |  |  |  |  |  | 2.87 |  | 3.24 |
| VRR same-center | float n=1 |  |  |  |  |  |  | 0.58 |  | 0.68 |
| VRR same-center | float n=2 |  |  |  |  |  |  | 0.91 |  | 0.99 |
| VRR same-center | float n=10 |  |  |  |  |  |  | 1.38 |  | 1.54 |
| HRR | double n=1 |  |  |  |  | 1.23 | 1.26 | 1.43 | 1.58 | 1.34 |
| HRR | double n=2 |  |  |  |  | 1.27 | 1.34 | 1.55 | 1.66 | 1.36 |
| HRR | double n=10 |  |  |  |  | 1.37 | 1.57 | 1.91 | 1.95 | 1.85 |
| HRR | float n=1 |  |  |  |  | 1.17 | 1.22 | 1.16 | 1.38 | 1.24 |
| HRR | float n=2 |  |  |  |  | 1.27 | 1.35 | 1.34 | 1.23 | 1.09 |
| HRR | float n=10 |  |  |  |  | 1.21 | 1.45 | 1.52 | 1.43 | 1.36 |
| HRR same-center | double n=1 |  |  |  |  |  |  |  |  | 1.01 |
| HRR same-center | double n=2 |  |  |  |  |  |  |  |  | 1.02 |
| HRR same-center | double n=10 |  |  |  |  |  |  |  |  | 1.26 |
| HRR same-center | float n=1 |  |  |  |  |  |  |  |  | 1.31 |
| HRR same-center | float n=2 |  |  |  |  |  |  |  |  | 1.33 |
| HRR same-center | float n=10 |  |  |  |  |  |  |  |  | 1.39 |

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
| HRR_D_D | ng_tile_greedy (1.23x) | ng_tile_greedy, ng_tile8k (1.27x) | ng_tile_greedy, ng_tile, ng_tile32k (1.37x) | ng_tile_greedy (1.17x) | ng_tile_greedy (1.27x) | ng_tile8k, ng_tile_greedy, ng_tile32k, ng_tile (1.22x) |
| HRR_F_D | ng_tile_greedy (1.26x) | ng_tile_greedy (1.34x) | ng_tile_greedy (1.57x) | ng_tile_greedy (1.22x) | ng_tile_greedy (1.35x) | ng_tile_greedy (1.45x) |
| HRR_F_F | ng_tile_greedy (1.43x) | ng_tile_greedy (1.55x) | ng_tile_greedy (1.91x) | ng_tile_greedy (1.16x) | ng_tile_greedy (1.34x) | ng_tile_greedy (1.52x) |
| HRR_G_F | ng_tile_greedy, ng_tile (1.58x) | ng_tile_greedy (1.66x) | ng_tile_greedy (1.95x) | ng_tile_greedy (1.38x) | ng_tile8k (1.29x) | ng_tile_greedy (1.43x) |
| HRR_F_H | ng_tile_greedy (1.43x) | ng_tile_greedy, ng_tile32k, ng_tile (1.37x) | ng_tile_greedy (1.83x) | ng_tile_greedy (1.31x) | ng_tile_greedy (1.07x) | ng_tile_greedy (1.34x) |
| HRR_G_G | ng_tile32k, ng_tile_greedy (1.31x) | ng_tile_greedy, ng_tile32k (1.33x) | ng_tile_greedy (1.92x) | ng_tile32k (1.28x) | ng_tile32k (1.21x) | ng_tile_greedy (1.40x) |
| HRR_H_F | ng_tile32k (1.49x) | ng_tile32k, ng_tile_greedy (1.42x) | ng_tile_greedy (1.81x) | ng_tile_greedy (1.25x) | ng_tile_greedy, ng_tile32k (1.08x) | ng_tile_greedy (1.33x) |
| HRR_G_G_SAMECENTER | ng_tile_greedy, ng_tile32k, ng_tile, ng, ng_tile8k (1.01x) | ng_tile32k, ng_tile, ng_tile_greedy (1.04x) | ng_tile32k (1.30x) | ng_tile, ng_tile32k, ng_tile_greedy (1.31x) | ng_tile_greedy, ng_tile32k, ng_tile (1.33x) | ng_tile_greedy, ng_tile, ng_tile32k (1.39x) |
| VRR_D_D | ng (1.00x) | ng_tile_greedy (1.15x) | ng_tile_greedy, ng_tile32k (1.42x) | ng (1.00x) | ng_tile_greedy (1.04x) | ng_tile_greedy, ng_tile32k, ng_tile (1.27x) |
| VRR_D_F | ng_tile_greedy (1.11x) | ng_tile_greedy (1.31x) | ng_tile_greedy (1.49x) | ng (1.00x) | ng_tile_greedy (1.16x) | ng_tile_greedy (1.32x) |
| VRR_F_D | ng_tile_greedy (1.07x) | ng_tile_greedy (1.26x) | ng_tile_greedy (1.46x) | ng (1.00x) | ng_tile_greedy (1.09x) | ng_tile_greedy (1.27x) |
| VRR_F_F | ng_tile_greedy (1.48x) | ng_tile8k (1.51x) | ng_tile8k (1.70x) | ng, ng_tile8k (1.00x) | ng_tile8k (1.21x) | ng_tile8k (1.32x) |
| VRR_G_D | ng_tile_greedy (1.51x) | ng_tile_greedy (1.50x) | ng_tile_greedy (1.72x) | ng (1.00x) | ng_tile8k, ng_tile_greedy (1.11x) | ng_tile_greedy (1.34x) |
| VRR_G_F | ng_tile32k (1.55x) | ng_tile8k, ng_tile (1.51x) | ng_tile_greedy, ng_tile, ng_tile8k (1.93x) | ng_tile, ng_tile8k, ng (1.01x) | ng_tile_greedy (1.14x) | ng_tile_greedy (1.36x) |
| VRR_G_G | ng_tile32k (1.14x) | ng_tile32k (1.27x) | ng_tile8k (1.92x) | ng_tile8k (1.12x) | ng (1.00x) | ng_tile_greedy (1.30x) |
| VRR_H_F | ng_tile32k (1.29x) | ng_tile32k (1.38x) | ng_tile_greedy, ng_tile, ng_tile8k (1.96x) | ng_tile, ng_tile8k (1.12x) | ng (1.00x) | ng_tile_greedy (1.30x) |
| VRR_I_D | ng_tile32k (1.36x) | ng_tile32k (1.36x) | ng_tile_greedy (1.88x) | ng_tile_greedy, ng (1.01x) | ng (1.00x) | ng_tile_greedy (1.36x) |
| VRR_F_F_SAMECENTER | ng_tile32k, ng_tile, ng_tile_greedy (1.55x) | ng_tile32k, ng_tile_greedy (2.07x) | ng_tile32k, ng_tile, ng_tile_greedy (2.95x) | ng (1.00x) | ng (1.00x) | ng_tile32k, ng_tile_greedy, ng_tile8k, ng_tile (1.40x) |
| VRR_G_G_SAMECENTER | ng_tile32k (2.07x) | ng_tile32k (2.48x) | ng_tile32k (3.83x) | ng (1.00x) | ng, ng_tile, ng_tile_greedy, ng_tile32k, ng_tile8k (1.00x) | ng_tile32k, ng_tile8k, ng_tile_greedy, ng_tile (1.55x) |

