| body (double, GCC) | vector instructions | FMA | mul | add/sub | loads | stores | spill loads | spill stores | broadcast scalars from the stack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D_P PURE one primitive | 188 | 62 | 41 | 13 | 39 | 11 | 11 | 11 | 1 |
| D_P VRR (untiled) | 168 | 56 | 29 | 23 | 48 | 5 | 5 | 5 | 0 |
| D_P HRR per primitive | 113 | 50 | 18 | 12 | 23 | 16 | 0 | 0 | 0 |
| F_D PURE one primitive | 948 | 279 | 161 | 86 | 322 | 153 | 243 | 153 | 13 |
| F_D VRR (untiled) | 688 | 271 | 93 | 89 | 231 | 41 | 50 | 41 | 0 |
| F_D PURE per primitive | 121 | 37 | 15 | 32 | 37 | 27 | 1 | 0 | 0 |
| F_D HRR per primitive | 402 | 177 | 71 | 51 | 132 | 47 | 4 | 1 | 0 |
| G_G PURE one primitive | 4092 | 1184 | 688 | 508 | 1593 | 641 | 1415 | 641 | 0 |
| G_G VRR (untiled) | 3872 | 1379 | 362 | 439 | 1295 | 469 | 731 | 469 | 0 |
| G_G PURE per primitive | 389 | 111 | 36 | 103 | 143 | 92 | 27 | 10 | 0 |
| G_G PURE finish | 3746 | 1139 | 601 | 431 | 1494 | 497 | 1226 | 497 | 0 |
| G_G HRR per primitive | 1750 | 665 | 289 | 221 | 512 | 265 | 158 | 120 | 0 |
| G_G HRR step | 1634 | 778 | 9 | 73 | 735 | 101 | 121 | 101 | 0 |
| K_S PURE one primitive | 1528 | 323 | 284 | 150 | 696 | 353 | 468 | 353 | 169 |
| K_S VRR (untiled) | 1140 | 516 | 237 | 129 | 253 | 46 | 73 | 46 | 0 |
| K_S PURE per primitive | 251 | 80 | 36 | 73 | 57 | 36 | 20 | 11 | 0 |
