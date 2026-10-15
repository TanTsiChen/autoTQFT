# Card ledger: thread A

Each row below is exact data or an explicitly labelled known construction/theorem. A SURVIVES verdict is not a theorem or novelty certificate.
The complete machine-readable rows are in `results/cards/`. N-only ring evidence is confined to A16 and is never counted as categorical evidence.
No card is currently certified to satisfy **all** flagship criteria: A13 lacks a demonstrated link to a pre-existing open problem; A19/A20 lack novelty and evidence outside their already-known range.

## A01 — Rank monotonicity — REFUTED

**GUESS.** rank(C_A^0) <= rank(C)
**Smallest case / first cheap test.** SO(9)_2 -> pointed Z9: 9 > 8
**Verdict.** SO(9)_2 -> pointed Z9: 9 > 8
**Literature.** Standard metaplectic gauging and ADE data
**Limits.** 

Full test table (146 rows):

| example | lhs | rhs | holds |
| --- | --- | --- | --- |
| SU2_D_4 | 3 | 5 | True |
| SU2_D_8 | 4 | 9 | True |
| SU2_D_12 | 5 | 13 | True |
| SU2_D_16 | 6 | 17 | True |
| SU2_D_20 | 7 | 21 | True |
| SU2_D_24 | 8 | 25 | True |
| SU2_D_28 | 9 | 29 | True |
| SU2_D_32 | 10 | 33 | True |
| SU2_E6 | 3 | 11 | True |
| SU2_E8 | 2 | 29 | True |
| SU3_Z3_3 | 4 | 10 | True |
| SU3_embedding_5 | 6 | 21 | True |
| SU3_Z3_6 | 6 | 28 | True |
| SU3_Z3_9 | 9 | 55 | True |
| SU3_embedding_9 | 3 | 55 | True |
| SU3_Z3_12 | 13 | 91 | True |
| metaplectic_3 | 3 | 5 | True |
| metaplectic_5 | 5 | 6 | True |
| metaplectic_7 | 7 | 7 | True |
| metaplectic_9 | 9 | 8 | False |
| metaplectic_11 | 11 | 9 | False |
| metaplectic_13 | 13 | 10 | False |
| metaplectic_15 | 15 | 11 | False |
| metaplectic_17 | 17 | 12 | False |
| metaplectic_19 | 19 | 13 | False |
| metaplectic_21 | 21 | 14 | False |
| metaplectic_23 | 23 | 15 | False |
| metaplectic_25 | 25 | 16 | False |
| metaplectic_27 | 27 | 17 | False |
| metaplectic_29 | 29 | 18 | False |
| metaplectic_31 | 31 | 19 | False |
| metaplectic_49 | 49 | 28 | False |
| metaplectic_81 | 81 | 44 | False |
| metaplectic_101 | 101 | 54 | False |
| metaplectic_257 | 257 | 132 | False |
| D_S3_electric | 1 | 8 | True |
| D_S3_magnetic | 1 | 8 | True |
| D_A4_electric | 1 | 14 | True |
| D_A4_magnetic | 1 | 14 | True |
| D_S4_electric | 1 | 21 | True |
| D_S4_magnetic | 1 | 21 | True |
| D_A5_electric | 1 | 22 | True |
| D_A5_magnetic | 1 | 22 | True |
| D_D8_electric | 1 | 22 | True |
| D_D8_magnetic | 1 | 22 | True |
| D_Q8_electric | 1 | 22 | True |
| D_Q8_magnetic | 1 | 22 | True |
| D_C2_electric | 1 | 4 | True |
| D_C2_magnetic | 1 | 4 | True |
| D_C3_electric | 1 | 9 | True |
| D_C3_magnetic | 1 | 9 | True |
| D_C4_electric | 1 | 16 | True |
| D_C4_magnetic | 1 | 16 | True |
| D_C5_electric | 1 | 25 | True |
| D_C5_magnetic | 1 | 25 | True |
| D_C6_electric | 1 | 36 | True |
| D_C6_magnetic | 1 | 36 | True |
| D_C7_electric | 1 | 49 | True |
| D_C7_magnetic | 1 | 49 | True |
| D_C8_electric | 1 | 64 | True |
| D_C8_magnetic | 1 | 64 | True |
| D_C9_electric | 1 | 81 | True |
| D_C9_magnetic | 1 | 81 | True |
| D_C11_electric | 1 | 121 | True |
| D_C11_magnetic | 1 | 121 | True |
| D_C13_electric | 1 | 169 | True |
| D_C13_magnetic | 1 | 169 | True |
| D_D10_electric | 1 | 16 | True |
| D_D10_magnetic | 1 | 16 | True |
| D_D14_electric | 1 | 28 | True |
| D_D14_magnetic | 1 | 28 | True |
| D_D18_electric | 1 | 44 | True |
| D_D18_magnetic | 1 | 44 | True |
| D_D22_electric | 1 | 64 | True |
| D_D22_magnetic | 1 | 64 | True |
| D_D26_electric | 1 | 88 | True |
| D_D26_magnetic | 1 | 88 | True |
| subgroup_S3_C2 | 4 | 8 | True |
| subgroup_S3_C3 | 9 | 8 | False |
| subgroup_A4_C3 | 9 | 14 | True |
| subgroup_A4_C2 | 4 | 14 | True |
| subgroup_S4_S3 | 8 | 21 | True |
| subgroup_S4_A4 | 14 | 21 | True |
| subgroup_S4_D8 | 22 | 21 | False |
| subgroup_A5_A4 | 14 | 22 | True |
| subgroup_A5_C5 | 25 | 22 | False |
| subgroup_A5_C3 | 9 | 22 | True |
| subgroup_D14_C7 | 49 | 28 | False |
| subgroup_D26_C13 | 169 | 88 | False |
| twisted_electric_2_0 | 1 | 4 | True |
| twisted_electric_2_1 | 1 | 4 | True |
| twisted_electric_3_0 | 1 | 9 | True |
| twisted_electric_3_1 | 1 | 9 | True |
| twisted_electric_3_2 | 1 | 9 | True |
| twisted_electric_4_0 | 1 | 16 | True |
| twisted_electric_4_1 | 1 | 16 | True |
| twisted_electric_4_2 | 1 | 16 | True |
| twisted_electric_4_3 | 1 | 16 | True |
| twisted_electric_5_0 | 1 | 25 | True |
| twisted_electric_5_1 | 1 | 25 | True |
| twisted_electric_5_2 | 1 | 25 | True |
| twisted_electric_5_3 | 1 | 25 | True |
| twisted_electric_5_4 | 1 | 25 | True |
| twisted_electric_6_0 | 1 | 36 | True |
| twisted_electric_6_1 | 1 | 36 | True |
| twisted_electric_6_2 | 1 | 36 | True |
| twisted_electric_6_3 | 1 | 36 | True |
| twisted_electric_6_4 | 1 | 36 | True |
| twisted_electric_6_5 | 1 | 36 | True |
| diagonal_SU(2)_4 | 1 | 25 | True |
| diagonal_SU(3)_3 | 1 | 100 | True |
| diagonal_Fibonacci | 1 | 4 | True |
| diagonal_Yang-Lee | 1 | 4 | True |
| diagonal_Ising_nu1 | 1 | 9 | True |
| diagonal_D(S3) | 1 | 64 | True |
| product_SU2_D_4_metaplectic_17 | 51 | 60 | True |
| product_SU2_E6_SU3_embedding_5 | 18 | 231 | True |
| product_metaplectic_9_metaplectic_31 | 279 | 152 | False |
| SU(3)_6/Z3 | 6 | 28 | True |
| SU(4)_2/Z2 | 6 | 10 | True |
| SU(4)_4/Z2 | 14 | 35 | True |
| SU(4)_6/Z2 | 28 | 84 | True |
| SU(4)_8/Z2 | 50 | 165 | True |
| SU(4)_8/Z4 | 16 | 165 | True |
| SU(5)_5/Z5 | 10 | 126 | True |
| SU(6)_3/Z3 | 12 | 56 | True |
| SU(6)_4/Z2 | 42 | 126 | True |
| SU(7)_7/Z7 | 42 | 1716 | True |
| SU(8)_2/Z2 | 16 | 36 | True |
| SU(8)_3/Z2 | 30 | 120 | True |
| SU(8)_4/Z2 | 100 | 330 | True |
| SU(8)_4/Z4 | 32 | 330 | True |
| permutation_SU2_1 | 4 | 9 | True |
| permutation_SU2_2 | 9 | 15 | True |
| permutation_SU2_3 | 16 | 22 | True |
| permutation_SU2_4 | 25 | 30 | True |
| permutation_SU2_5 | 36 | 39 | True |
| permutation_SU2_7 | 64 | 60 | False |
| permutation_SU2_10 | 121 | 99 | False |
| permutation_SU2_16 | 289 | 204 | False |
| permutation_SU2_28 | 841 | 522 | False |
| permutation_SU3_1 | 9 | 15 | True |
| permutation_SU3_2 | 36 | 39 | True |
| permutation_SU3_3 | 100 | 85 | False |
| permutation_SU3_5 | 441 | 294 | False |
| permutation_SU3_9 | 3025 | 1705 | False |

## A02 — Boundary-sector monotonicity — REFUTED

**GUESS.** rank(C_A) <= rank(C)
**Smallest case / first cheap test.** SO(7)_2 -> pointed Z7: 8 > 7
**Verdict.** SO(7)_2 -> pointed Z7: 8 > 7
**Literature.** Standard metaplectic gauging and ADE data
**Limits.** 

Full test table (134 rows):

| example | lhs | rhs | holds |
| --- | --- | --- | --- |
| SU2_D_4 | 4 | 5 | True |
| SU2_D_8 | 6 | 9 | True |
| SU2_D_12 | 8 | 13 | True |
| SU2_D_16 | 10 | 17 | True |
| SU2_D_20 | 12 | 21 | True |
| SU2_D_24 | 14 | 25 | True |
| SU2_D_28 | 16 | 29 | True |
| SU2_D_32 | 18 | 33 | True |
| SU2_E6 | 6 | 11 | True |
| SU2_E8 | 8 | 29 | True |
| SU3_Z3_3 | 6 | 10 | True |
| SU3_embedding_5 | 12 | 21 | True |
| SU3_Z3_6 | 12 | 28 | True |
| SU3_Z3_9 | 21 | 55 | True |
| SU3_embedding_9 | 12 | 55 | True |
| SU3_Z3_12 | 33 | 91 | True |
| metaplectic_3 | 4 | 5 | True |
| metaplectic_5 | 6 | 6 | True |
| metaplectic_7 | 8 | 7 | False |
| metaplectic_9 | 10 | 8 | False |
| metaplectic_11 | 12 | 9 | False |
| metaplectic_13 | 14 | 10 | False |
| metaplectic_15 | 16 | 11 | False |
| metaplectic_17 | 18 | 12 | False |
| metaplectic_19 | 20 | 13 | False |
| metaplectic_21 | 22 | 14 | False |
| metaplectic_23 | 24 | 15 | False |
| metaplectic_25 | 26 | 16 | False |
| metaplectic_27 | 28 | 17 | False |
| metaplectic_29 | 30 | 18 | False |
| metaplectic_31 | 32 | 19 | False |
| metaplectic_49 | 50 | 28 | False |
| metaplectic_81 | 82 | 44 | False |
| metaplectic_101 | 102 | 54 | False |
| metaplectic_257 | 258 | 132 | False |
| D_S3_electric | 6 | 8 | True |
| D_S3_magnetic | 3 | 8 | True |
| D_A4_electric | 12 | 14 | True |
| D_A4_magnetic | 4 | 14 | True |
| D_S4_electric | 24 | 21 | False |
| D_S4_magnetic | 5 | 21 | True |
| D_A5_electric | 60 | 22 | False |
| D_A5_magnetic | 5 | 22 | True |
| D_D8_electric | 8 | 22 | True |
| D_D8_magnetic | 5 | 22 | True |
| D_Q8_electric | 8 | 22 | True |
| D_Q8_magnetic | 5 | 22 | True |
| D_C2_electric | 2 | 4 | True |
| D_C2_magnetic | 2 | 4 | True |
| D_C3_electric | 3 | 9 | True |
| D_C3_magnetic | 3 | 9 | True |
| D_C4_electric | 4 | 16 | True |
| D_C4_magnetic | 4 | 16 | True |
| D_C5_electric | 5 | 25 | True |
| D_C5_magnetic | 5 | 25 | True |
| D_C6_electric | 6 | 36 | True |
| D_C6_magnetic | 6 | 36 | True |
| D_C7_electric | 7 | 49 | True |
| D_C7_magnetic | 7 | 49 | True |
| D_C8_electric | 8 | 64 | True |
| D_C8_magnetic | 8 | 64 | True |
| D_C9_electric | 9 | 81 | True |
| D_C9_magnetic | 9 | 81 | True |
| D_C11_electric | 11 | 121 | True |
| D_C11_magnetic | 11 | 121 | True |
| D_C13_electric | 13 | 169 | True |
| D_C13_magnetic | 13 | 169 | True |
| D_D10_electric | 10 | 16 | True |
| D_D10_magnetic | 4 | 16 | True |
| D_D14_electric | 14 | 28 | True |
| D_D14_magnetic | 5 | 28 | True |
| D_D18_electric | 18 | 44 | True |
| D_D18_magnetic | 6 | 44 | True |
| D_D22_electric | 22 | 64 | True |
| D_D22_magnetic | 7 | 64 | True |
| D_D26_electric | 26 | 88 | True |
| D_D26_magnetic | 8 | 88 | True |
| twisted_electric_2_0 | 2 | 4 | True |
| twisted_electric_2_1 | 2 | 4 | True |
| twisted_electric_3_0 | 3 | 9 | True |
| twisted_electric_3_1 | 3 | 9 | True |
| twisted_electric_3_2 | 3 | 9 | True |
| twisted_electric_4_0 | 4 | 16 | True |
| twisted_electric_4_1 | 4 | 16 | True |
| twisted_electric_4_2 | 4 | 16 | True |
| twisted_electric_4_3 | 4 | 16 | True |
| twisted_electric_5_0 | 5 | 25 | True |
| twisted_electric_5_1 | 5 | 25 | True |
| twisted_electric_5_2 | 5 | 25 | True |
| twisted_electric_5_3 | 5 | 25 | True |
| twisted_electric_5_4 | 5 | 25 | True |
| twisted_electric_6_0 | 6 | 36 | True |
| twisted_electric_6_1 | 6 | 36 | True |
| twisted_electric_6_2 | 6 | 36 | True |
| twisted_electric_6_3 | 6 | 36 | True |
| twisted_electric_6_4 | 6 | 36 | True |
| twisted_electric_6_5 | 6 | 36 | True |
| diagonal_SU(2)_4 | 5 | 25 | True |
| diagonal_SU(3)_3 | 10 | 100 | True |
| diagonal_Fibonacci | 2 | 4 | True |
| diagonal_Yang-Lee | 2 | 4 | True |
| diagonal_Ising_nu1 | 3 | 9 | True |
| diagonal_D(S3) | 8 | 64 | True |
| product_SU2_D_4_metaplectic_17 | 72 | 60 | False |
| product_SU2_E6_SU3_embedding_5 | 72 | 231 | True |
| product_metaplectic_9_metaplectic_31 | 320 | 152 | False |
| SU(3)_6/Z3 | 12 | 28 | True |
| SU(4)_2/Z2 | 8 | 10 | True |
| SU(4)_4/Z2 | 22 | 35 | True |
| SU(4)_6/Z2 | 48 | 84 | True |
| SU(4)_8/Z2 | 90 | 165 | True |
| SU(4)_8/Z4 | 48 | 165 | True |
| SU(5)_5/Z5 | 30 | 126 | True |
| SU(6)_3/Z3 | 24 | 56 | True |
| SU(6)_4/Z2 | 72 | 126 | True |
| SU(7)_7/Z7 | 252 | 1716 | True |
| SU(8)_2/Z2 | 24 | 36 | True |
| SU(8)_3/Z2 | 60 | 120 | True |
| SU(8)_4/Z2 | 180 | 330 | True |
| SU(8)_4/Z4 | 96 | 330 | True |
| permutation_SU2_1 | 6 | 9 | True |
| permutation_SU2_2 | 12 | 15 | True |
| permutation_SU2_3 | 20 | 22 | True |
| permutation_SU2_4 | 30 | 30 | True |
| permutation_SU2_5 | 42 | 39 | False |
| permutation_SU2_7 | 72 | 60 | False |
| permutation_SU2_10 | 132 | 99 | False |
| permutation_SU2_16 | 306 | 204 | False |
| permutation_SU2_28 | 870 | 522 | False |
| permutation_SU3_1 | 12 | 15 | True |
| permutation_SU3_2 | 42 | 39 | False |
| permutation_SU3_3 | 110 | 85 | False |
| permutation_SU3_5 | 462 | 294 | False |
| permutation_SU3_9 | 3080 | 1705 | False |

## A03 — Confinement compensates deconfinement — REFUTED

**GUESS.** For nontrivial A, confined rank >= local rank
**Smallest case / first cheap test.** SU(2)_4: confined 1 < local 3
**Verdict.** SU(2)_4: confined 1 < local 3
**Literature.** Standard metaplectic gauging and ADE data
**Limits.** 

Full test table (134 rows):

| example | lhs | rhs | holds |
| --- | --- | --- | --- |
| SU2_D_4 | 3 | 1 | False |
| SU2_D_8 | 4 | 2 | False |
| SU2_D_12 | 5 | 3 | False |
| SU2_D_16 | 6 | 4 | False |
| SU2_D_20 | 7 | 5 | False |
| SU2_D_24 | 8 | 6 | False |
| SU2_D_28 | 9 | 7 | False |
| SU2_D_32 | 10 | 8 | False |
| SU2_E6 | 3 | 3 | True |
| SU2_E8 | 2 | 6 | True |
| SU3_Z3_3 | 4 | 2 | False |
| SU3_embedding_5 | 6 | 6 | True |
| SU3_Z3_6 | 6 | 6 | True |
| SU3_Z3_9 | 9 | 12 | True |
| SU3_embedding_9 | 3 | 9 | True |
| SU3_Z3_12 | 13 | 20 | True |
| metaplectic_3 | 3 | 1 | False |
| metaplectic_5 | 5 | 1 | False |
| metaplectic_7 | 7 | 1 | False |
| metaplectic_9 | 9 | 1 | False |
| metaplectic_11 | 11 | 1 | False |
| metaplectic_13 | 13 | 1 | False |
| metaplectic_15 | 15 | 1 | False |
| metaplectic_17 | 17 | 1 | False |
| metaplectic_19 | 19 | 1 | False |
| metaplectic_21 | 21 | 1 | False |
| metaplectic_23 | 23 | 1 | False |
| metaplectic_25 | 25 | 1 | False |
| metaplectic_27 | 27 | 1 | False |
| metaplectic_29 | 29 | 1 | False |
| metaplectic_31 | 31 | 1 | False |
| metaplectic_49 | 49 | 1 | False |
| metaplectic_81 | 81 | 1 | False |
| metaplectic_101 | 101 | 1 | False |
| metaplectic_257 | 257 | 1 | False |
| D_S3_electric | 1 | 5 | True |
| D_S3_magnetic | 1 | 2 | True |
| D_A4_electric | 1 | 11 | True |
| D_A4_magnetic | 1 | 3 | True |
| D_S4_electric | 1 | 23 | True |
| D_S4_magnetic | 1 | 4 | True |
| D_A5_electric | 1 | 59 | True |
| D_A5_magnetic | 1 | 4 | True |
| D_D8_electric | 1 | 7 | True |
| D_D8_magnetic | 1 | 4 | True |
| D_Q8_electric | 1 | 7 | True |
| D_Q8_magnetic | 1 | 4 | True |
| D_C2_electric | 1 | 1 | True |
| D_C2_magnetic | 1 | 1 | True |
| D_C3_electric | 1 | 2 | True |
| D_C3_magnetic | 1 | 2 | True |
| D_C4_electric | 1 | 3 | True |
| D_C4_magnetic | 1 | 3 | True |
| D_C5_electric | 1 | 4 | True |
| D_C5_magnetic | 1 | 4 | True |
| D_C6_electric | 1 | 5 | True |
| D_C6_magnetic | 1 | 5 | True |
| D_C7_electric | 1 | 6 | True |
| D_C7_magnetic | 1 | 6 | True |
| D_C8_electric | 1 | 7 | True |
| D_C8_magnetic | 1 | 7 | True |
| D_C9_electric | 1 | 8 | True |
| D_C9_magnetic | 1 | 8 | True |
| D_C11_electric | 1 | 10 | True |
| D_C11_magnetic | 1 | 10 | True |
| D_C13_electric | 1 | 12 | True |
| D_C13_magnetic | 1 | 12 | True |
| D_D10_electric | 1 | 9 | True |
| D_D10_magnetic | 1 | 3 | True |
| D_D14_electric | 1 | 13 | True |
| D_D14_magnetic | 1 | 4 | True |
| D_D18_electric | 1 | 17 | True |
| D_D18_magnetic | 1 | 5 | True |
| D_D22_electric | 1 | 21 | True |
| D_D22_magnetic | 1 | 6 | True |
| D_D26_electric | 1 | 25 | True |
| D_D26_magnetic | 1 | 7 | True |
| twisted_electric_2_0 | 1 | 1 | True |
| twisted_electric_2_1 | 1 | 1 | True |
| twisted_electric_3_0 | 1 | 2 | True |
| twisted_electric_3_1 | 1 | 2 | True |
| twisted_electric_3_2 | 1 | 2 | True |
| twisted_electric_4_0 | 1 | 3 | True |
| twisted_electric_4_1 | 1 | 3 | True |
| twisted_electric_4_2 | 1 | 3 | True |
| twisted_electric_4_3 | 1 | 3 | True |
| twisted_electric_5_0 | 1 | 4 | True |
| twisted_electric_5_1 | 1 | 4 | True |
| twisted_electric_5_2 | 1 | 4 | True |
| twisted_electric_5_3 | 1 | 4 | True |
| twisted_electric_5_4 | 1 | 4 | True |
| twisted_electric_6_0 | 1 | 5 | True |
| twisted_electric_6_1 | 1 | 5 | True |
| twisted_electric_6_2 | 1 | 5 | True |
| twisted_electric_6_3 | 1 | 5 | True |
| twisted_electric_6_4 | 1 | 5 | True |
| twisted_electric_6_5 | 1 | 5 | True |
| diagonal_SU(2)_4 | 1 | 4 | True |
| diagonal_SU(3)_3 | 1 | 9 | True |
| diagonal_Fibonacci | 1 | 1 | True |
| diagonal_Yang-Lee | 1 | 1 | True |
| diagonal_Ising_nu1 | 1 | 2 | True |
| diagonal_D(S3) | 1 | 7 | True |
| product_SU2_D_4_metaplectic_17 | 51 | 21 | False |
| product_SU2_E6_SU3_embedding_5 | 18 | 54 | True |
| product_metaplectic_9_metaplectic_31 | 279 | 41 | False |
| SU(3)_6/Z3 | 6 | 6 | True |
| SU(4)_2/Z2 | 6 | 2 | False |
| SU(4)_4/Z2 | 14 | 8 | False |
| SU(4)_6/Z2 | 28 | 20 | False |
| SU(4)_8/Z2 | 50 | 40 | False |
| SU(4)_8/Z4 | 16 | 32 | True |
| SU(5)_5/Z5 | 10 | 20 | True |
| SU(6)_3/Z3 | 12 | 12 | True |
| SU(6)_4/Z2 | 42 | 30 | False |
| SU(7)_7/Z7 | 42 | 210 | True |
| SU(8)_2/Z2 | 16 | 8 | False |
| SU(8)_3/Z2 | 30 | 30 | True |
| SU(8)_4/Z2 | 100 | 80 | False |
| SU(8)_4/Z4 | 32 | 64 | True |
| permutation_SU2_1 | 4 | 2 | False |
| permutation_SU2_2 | 9 | 3 | False |
| permutation_SU2_3 | 16 | 4 | False |
| permutation_SU2_4 | 25 | 5 | False |
| permutation_SU2_5 | 36 | 6 | False |
| permutation_SU2_7 | 64 | 8 | False |
| permutation_SU2_10 | 121 | 11 | False |
| permutation_SU2_16 | 289 | 17 | False |
| permutation_SU2_28 | 841 | 29 | False |
| permutation_SU3_1 | 9 | 3 | False |
| permutation_SU3_2 | 36 | 6 | False |
| permutation_SU3_3 | 100 | 10 | False |
| permutation_SU3_5 | 441 | 21 | False |
| permutation_SU3_9 | 3025 | 55 | False |

## A04 — Branching trace law — KNOWN

**GUESS.** For a connected étale A in modular C, rank(C_A)=trace(bb^t), where b is local branching.
**Smallest case / first cheap test.** SU(2)_4: trace 4, module rank 4
**Verdict.** The standard type-I modular-invariant / alpha-induction trace identity.
**Literature.** Böckenhauer–Evans–Kawahigashi; alpha induction and type-I modular invariants
**Limits.** Only explicitly reconstructed local branching / Lagrangian vectors tested.

Full test table (52 rows):

| example | trace_bbT | module_rank | holds |
| --- | --- | --- | --- |
| SU2_E6 | 6 | 6 | True |
| SU2_E8 | 8 | 8 | True |
| SU3_embedding_5 | 12 | 12 | True |
| SU3_embedding_9 | 12 | 12 | True |
| D_S3_electric | 6 | 6 | True |
| D_S3_magnetic | 3 | 3 | True |
| D_A4_electric | 12 | 12 | True |
| D_A4_magnetic | 4 | 4 | True |
| D_S4_electric | 24 | 24 | True |
| D_S4_magnetic | 5 | 5 | True |
| D_A5_electric | 60 | 60 | True |
| D_A5_magnetic | 5 | 5 | True |
| D_D8_electric | 8 | 8 | True |
| D_D8_magnetic | 5 | 5 | True |
| D_Q8_electric | 8 | 8 | True |
| D_Q8_magnetic | 5 | 5 | True |
| D_C2_electric | 2 | 2 | True |
| D_C2_magnetic | 2 | 2 | True |
| D_C3_electric | 3 | 3 | True |
| D_C3_magnetic | 3 | 3 | True |
| D_C4_electric | 4 | 4 | True |
| D_C4_magnetic | 4 | 4 | True |
| D_C5_electric | 5 | 5 | True |
| D_C5_magnetic | 5 | 5 | True |
| D_C6_electric | 6 | 6 | True |
| D_C6_magnetic | 6 | 6 | True |
| D_C7_electric | 7 | 7 | True |
| D_C7_magnetic | 7 | 7 | True |
| D_C8_electric | 8 | 8 | True |
| D_C8_magnetic | 8 | 8 | True |
| D_C9_electric | 9 | 9 | True |
| D_C9_magnetic | 9 | 9 | True |
| D_C11_electric | 11 | 11 | True |
| D_C11_magnetic | 11 | 11 | True |
| D_C13_electric | 13 | 13 | True |
| D_C13_magnetic | 13 | 13 | True |
| D_D10_electric | 10 | 10 | True |
| D_D10_magnetic | 4 | 4 | True |
| D_D14_electric | 14 | 14 | True |
| D_D14_magnetic | 5 | 5 | True |
| D_D18_electric | 18 | 18 | True |
| D_D18_magnetic | 6 | 6 | True |
| D_D22_electric | 22 | 22 | True |
| D_D22_magnetic | 7 | 7 | True |
| D_D26_electric | 26 | 26 | True |
| D_D26_magnetic | 8 | 8 | True |
| diagonal_SU(2)_4 | 5 | 5 | True |
| diagonal_SU(3)_3 | 10 | 10 | True |
| diagonal_Fibonacci | 2 | 2 | True |
| diagonal_Yang-Lee | 2 | 2 | True |
| diagonal_Ising_nu1 | 3 | 3 | True |
| diagonal_D(S3) | 8 | 8 | True |

## A05 — Multiplicity-free condensate — REFUTED

**GUESS.** Every connected étale algebra is multiplicity-free as an object.
**Smallest case / first cheap test.** Electric Lagrangian in D(S3)
**Verdict.** A=1 + sign + 2 standard in D(S3) is connected étale and Lagrangian.
**Literature.** Canonical induction algebra in a Drinfeld centre
**Limits.** 

Full test table (48 rows):

| example | multiplicities | holds |
| --- | --- | --- |
| D_S3_electric | [1,1,2] | False |
| D_S3_magnetic | [1,1,1] | True |
| D_A4_electric | [1,1,1,3] | False |
| D_A4_magnetic | [1,1,1,1] | True |
| D_S4_electric | [1,1,2,3,3] | False |
| D_S4_magnetic | [1,1,1,1,1] | True |
| D_A5_electric | [1,3,3,4,5] | False |
| D_A5_magnetic | [1,1,1,1,1] | True |
| D_D8_electric | [1,1,1,1,2] | False |
| D_D8_magnetic | [1,1,1,1,1] | True |
| D_Q8_electric | [1,1,1,1,2] | False |
| D_Q8_magnetic | [1,1,1,1,1] | True |
| D_C2_electric | [1,1] | True |
| D_C2_magnetic | [1,1] | True |
| D_C3_electric | [1,1,1] | True |
| D_C3_magnetic | [1,1,1] | True |
| D_C4_electric | [1,1,1,1] | True |
| D_C4_magnetic | [1,1,1,1] | True |
| D_C5_electric | [1,1,1,1,1] | True |
| D_C5_magnetic | [1,1,1,1,1] | True |
| D_C6_electric | [1,1,1,1,1,1] | True |
| D_C6_magnetic | [1,1,1,1,1,1] | True |
| D_C7_electric | [1,1,1,1,1,1,1] | True |
| D_C7_magnetic | [1,1,1,1,1,1,1] | True |
| D_C8_electric | [1,1,1,1,1,1,1,1] | True |
| D_C8_magnetic | [1,1,1,1,1,1,1,1] | True |
| D_C9_electric | [1,1,1,1,1,1,1,1,1] | True |
| D_C9_magnetic | [1,1,1,1,1,1,1,1,1] | True |
| D_C11_electric | [1,1,1,1,1,1,1,1,1,1,1] | True |
| D_C11_magnetic | [1,1,1,1,1,1,1,1,1,1,1] | True |
| D_C13_electric | [1,1,1,1,1,1,1,1,1,1,1,1,1] | True |
| D_C13_magnetic | [1,1,1,1,1,1,1,1,1,1,1,1,1] | True |
| D_D10_electric | [1,1,2,2] | False |
| D_D10_magnetic | [1,1,1,1] | True |
| D_D14_electric | [1,1,2,2,2] | False |
| D_D14_magnetic | [1,1,1,1,1] | True |
| D_D18_electric | [1,1,2,2,2,2] | False |
| D_D18_magnetic | [1,1,1,1,1,1] | True |
| D_D22_electric | [1,1,2,2,2,2,2] | False |
| D_D22_magnetic | [1,1,1,1,1,1,1] | True |
| D_D26_electric | [1,1,2,2,2,2,2,2] | False |
| D_D26_magnetic | [1,1,1,1,1,1,1,1] | True |
| diagonal_SU(2)_4 | [1,1,1,1,1] | True |
| diagonal_SU(3)_3 | [1,1,1,1,1,1,1,1,1,1] | True |
| diagonal_Fibonacci | [1,1] | True |
| diagonal_Yang-Lee | [1,1] | True |
| diagonal_Ising_nu1 | [1,1,1] | True |
| diagonal_D(S3) | [1,1,1,1,1,1,1,1] | True |

## A06 — Boundary count bounded by bulk rank — REFUTED

**GUESS.** The number of equivalence classes of gapped boundaries is <= rank(C).
**Smallest case / first cheap test.** Four toric-code layers
**Verdict.** 270 Lagrangian subgroups > bulk rank 256.
**Literature.** Pointed braided algebras correspond to Lagrangian subgroups; exact quadratic-space enumeration
**Limits.** Enumeration counts boundary types without quotienting by bulk autoequivalences.

Full test table (4 rows):

| n | rank | boundaries | isotropic_subspace_counts | evidence | holds |
| --- | --- | --- | --- | --- | --- |
| 1 | 4 | 2 | [1,2] | Exact maximal totally singular subspace enumeration; pointed braided algebras | True |
| 2 | 16 | 6 | [1,9,6] | Exact maximal totally singular subspace enumeration; pointed braided algebras | True |
| 3 | 64 | 30 | [1,35,105,30] | Exact maximal totally singular subspace enumeration; pointed braided algebras | True |
| 4 | 256 | 270 | [1,135,1575,2025,270] | Exact maximal totally singular subspace enumeration; pointed braided algebras | False |

## A07 — Thermal Hall sufficiency — REFUTED

**GUESS.** c=0 mod 8 implies a gapped boundary.
**Smallest case / first cheap test.** Pointed Z5 with q(a)=exp(2*pi*i*a²/5)
**Verdict.** Pointed algebra dimensions are integers, whereas a Lagrangian would have dimension sqrt(5).
**Literature.** Finite quadratic Gauss sums; dimension of a Lagrangian
**Limits.** 

Full test table (1 rows):

| order | twists | tau1 | tau1_squared | positive_embedding | central_charge_mod8 | bosons | lagrangian | no_go |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | ["1","z","-z**3 - z**2 - z - 1","-z**3 - z**2 - z - 1","z"] | -2*z**3 - 2*z**2 - 1 | 5 | sqrt(5) | 0 | 1 | False | Pointed algebra dimensions are integers, whereas a Lagrangian would have dimension sqrt(5). |

## A08 — Higher-charge sufficiency without integrality — REFUTED

**GUESS.** xi_n=1 for every n coprime to ord(T) implies a Lagrangian algebra.
**Smallest case / first cheap test.** Fibonacci^20
**Verdict.** All four higher phases become 1 after 20 copies, but Fibonacci has infinite Witt order.
**Literature.** DMNO, Witt group, property-S / Fibonacci infinite order; Ng–Schopieray–Wang higher Gauss sums
**Limits.** No algebra was searched for on 2^20 simples; nonexistence uses the cited categorical theorem.

Full test table (4 rows):

| n | tau | phase_20_is_one |
| --- | --- | --- |
| 1 | 2*z**6 - z**4 + z**2 - 1 | True |
| 2 | -2*z**6 - z**2 + 2 | True |
| 3 | z**6 + z**4 + z**2 + 1 | True |
| 4 | -z**4 - z**2 | True |

## A09 — Integral condensation cost — REFUTED

**GUESS.** Every connected étale algebra in a unitary modular category has integer FP dimension.
**Smallest case / first cheap test.** SU(2)_10 E6 algebra
**Verdict.** FPdim(0+6)=3+sqrt(3), nonintegral.
**Literature.** ADE E6 conformal embedding
**Limits.** Each tested scalar is reduced in its exact cyclotomic field; product entries are explicitly unclassified, not treated as failures.

Full test table (146 rows):

| example | algebra_dimension | integer | status |
| --- | --- | --- | --- |
| SU2_D_4 | 2 | True | Exact cyclotomic rationality check |
| SU2_D_8 | 2 | True | Exact cyclotomic rationality check |
| SU2_D_12 | 2 | True | Exact cyclotomic rationality check |
| SU2_D_16 | 2 | True | Exact cyclotomic rationality check |
| SU2_D_20 | 2 | True | Exact cyclotomic rationality check |
| SU2_D_24 | 2 | True | Exact cyclotomic rationality check |
| SU2_D_28 | 2 | True | Exact cyclotomic rationality check |
| SU2_D_32 | 2 | True | Exact cyclotomic rationality check |
| SU2_E6 | -z**12 + 2*z**4 + 3 | False | Exact cyclotomic rationality check |
| SU2_E8 | -2*z**28 - 4*z**24 - 2*z**20 + 2*z**16 + 4*z**12 + 6*z**8 + 6*z**4 + 6 | False | Exact cyclotomic rationality check |
| SU3_Z3_3 | 3 | True | Exact cyclotomic rationality check |
| SU3_embedding_5 | -2*z**10 + 2*z**6 + 2*z**2 + 4 | False | Exact cyclotomic rationality check |
| SU3_Z3_6 | 3 | True | Exact cyclotomic rationality check |
| SU3_Z3_9 | 3 | True | Exact cyclotomic rationality check |
| SU3_embedding_9 | -12*z**18 + 24*z**6 + 24 | False | Exact cyclotomic rationality check |
| SU3_Z3_12 | 3 | True | Exact cyclotomic rationality check |
| metaplectic_3 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_5 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_7 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_9 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_11 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_13 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_15 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_17 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_19 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_21 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_23 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_25 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_27 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_29 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_31 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_49 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_81 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_101 | 2 | True | Exact cyclotomic rationality check |
| metaplectic_257 | 2 | True | Exact cyclotomic rationality check |
| D_S3_electric | 6 | True | Exact cyclotomic rationality check |
| D_S3_magnetic | 6 | True | Exact cyclotomic rationality check |
| D_A4_electric | 12 | True | Exact cyclotomic rationality check |
| D_A4_magnetic | 12 | True | Exact cyclotomic rationality check |
| D_S4_electric | 24 | True | Exact cyclotomic rationality check |
| D_S4_magnetic | 24 | True | Exact cyclotomic rationality check |
| D_A5_electric | 60 | True | Exact cyclotomic rationality check |
| D_A5_magnetic | 60 | True | Exact cyclotomic rationality check |
| D_D8_electric | 8 | True | Exact cyclotomic rationality check |
| D_D8_magnetic | 8 | True | Exact cyclotomic rationality check |
| D_Q8_electric | 8 | True | Exact cyclotomic rationality check |
| D_Q8_magnetic | 8 | True | Exact cyclotomic rationality check |
| D_C2_electric | 2 | True | Exact cyclotomic rationality check |
| D_C2_magnetic | 2 | True | Exact cyclotomic rationality check |
| D_C3_electric | 3 | True | Exact cyclotomic rationality check |
| D_C3_magnetic | 3 | True | Exact cyclotomic rationality check |
| D_C4_electric | 4 | True | Exact cyclotomic rationality check |
| D_C4_magnetic | 4 | True | Exact cyclotomic rationality check |
| D_C5_electric | 5 | True | Exact cyclotomic rationality check |
| D_C5_magnetic | 5 | True | Exact cyclotomic rationality check |
| D_C6_electric | 6 | True | Exact cyclotomic rationality check |
| D_C6_magnetic | 6 | True | Exact cyclotomic rationality check |
| D_C7_electric | 7 | True | Exact cyclotomic rationality check |
| D_C7_magnetic | 7 | True | Exact cyclotomic rationality check |
| D_C8_electric | 8 | True | Exact cyclotomic rationality check |
| D_C8_magnetic | 8 | True | Exact cyclotomic rationality check |
| D_C9_electric | 9 | True | Exact cyclotomic rationality check |
| D_C9_magnetic | 9 | True | Exact cyclotomic rationality check |
| D_C11_electric | 11 | True | Exact cyclotomic rationality check |
| D_C11_magnetic | 11 | True | Exact cyclotomic rationality check |
| D_C13_electric | 13 | True | Exact cyclotomic rationality check |
| D_C13_magnetic | 13 | True | Exact cyclotomic rationality check |
| D_D10_electric | 10 | True | Exact cyclotomic rationality check |
| D_D10_magnetic | 10 | True | Exact cyclotomic rationality check |
| D_D14_electric | 14 | True | Exact cyclotomic rationality check |
| D_D14_magnetic | 14 | True | Exact cyclotomic rationality check |
| D_D18_electric | 18 | True | Exact cyclotomic rationality check |
| D_D18_magnetic | 18 | True | Exact cyclotomic rationality check |
| D_D22_electric | 22 | True | Exact cyclotomic rationality check |
| D_D22_magnetic | 22 | True | Exact cyclotomic rationality check |
| D_D26_electric | 26 | True | Exact cyclotomic rationality check |
| D_D26_magnetic | 26 | True | Exact cyclotomic rationality check |
| subgroup_S3_C2 | 3 | True | Exact cyclotomic rationality check |
| subgroup_S3_C3 | 2 | True | Exact cyclotomic rationality check |
| subgroup_A4_C3 | 4 | True | Exact cyclotomic rationality check |
| subgroup_A4_C2 | 6 | True | Exact cyclotomic rationality check |
| subgroup_S4_S3 | 4 | True | Exact cyclotomic rationality check |
| subgroup_S4_A4 | 2 | True | Exact cyclotomic rationality check |
| subgroup_S4_D8 | 3 | True | Exact cyclotomic rationality check |
| subgroup_A5_A4 | 5 | True | Exact cyclotomic rationality check |
| subgroup_A5_C5 | 12 | True | Exact cyclotomic rationality check |
| subgroup_A5_C3 | 20 | True | Exact cyclotomic rationality check |
| subgroup_D14_C7 | 2 | True | Exact cyclotomic rationality check |
| subgroup_D26_C13 | 2 | True | Exact cyclotomic rationality check |
| twisted_electric_2_0 | 2 | True | Exact cyclotomic rationality check |
| twisted_electric_2_1 | 2 | True | Exact cyclotomic rationality check |
| twisted_electric_3_0 | 3 | True | Exact cyclotomic rationality check |
| twisted_electric_3_1 | 3 | True | Exact cyclotomic rationality check |
| twisted_electric_3_2 | 3 | True | Exact cyclotomic rationality check |
| twisted_electric_4_0 | 4 | True | Exact cyclotomic rationality check |
| twisted_electric_4_1 | 4 | True | Exact cyclotomic rationality check |
| twisted_electric_4_2 | 4 | True | Exact cyclotomic rationality check |
| twisted_electric_4_3 | 4 | True | Exact cyclotomic rationality check |
| twisted_electric_5_0 | 5 | True | Exact cyclotomic rationality check |
| twisted_electric_5_1 | 5 | True | Exact cyclotomic rationality check |
| twisted_electric_5_2 | 5 | True | Exact cyclotomic rationality check |
| twisted_electric_5_3 | 5 | True | Exact cyclotomic rationality check |
| twisted_electric_5_4 | 5 | True | Exact cyclotomic rationality check |
| twisted_electric_6_0 | 6 | True | Exact cyclotomic rationality check |
| twisted_electric_6_1 | 6 | True | Exact cyclotomic rationality check |
| twisted_electric_6_2 | 6 | True | Exact cyclotomic rationality check |
| twisted_electric_6_3 | 6 | True | Exact cyclotomic rationality check |
| twisted_electric_6_4 | 6 | True | Exact cyclotomic rationality check |
| twisted_electric_6_5 | 6 | True | Exact cyclotomic rationality check |
| diagonal_SU(2)_4 | 12 | True | Exact cyclotomic rationality check |
| diagonal_SU(3)_3 | 36 | True | Exact cyclotomic rationality check |
| diagonal_Fibonacci | -z**6 + z**4 + 3 | False | Exact cyclotomic rationality check |
| diagonal_Yang-Lee | -z**6 + z**4 + 3 | False | Exact cyclotomic rationality check |
| diagonal_Ising_nu1 | 4 | True | Exact cyclotomic rationality check |
| diagonal_D(S3) | 36 | True | Exact cyclotomic rationality check |
| product_SU2_D_4_metaplectic_17 | (2)*(2) | None | Not classified here: exact factor fields recorded separately |
| product_SU2_E6_SU3_embedding_5 | (-z**12 + 2*z**4 + 3)*(-2*z**10 + 2*z**6 + 2*z**2 + 4) | None | Not classified here: exact factor fields recorded separately |
| product_metaplectic_9_metaplectic_31 | (2)*(2) | None | Not classified here: exact factor fields recorded separately |
| SU(3)_6/Z3 | 3 | True | Exact cyclotomic rationality check |
| SU(4)_2/Z2 | 2 | True | Exact cyclotomic rationality check |
| SU(4)_4/Z2 | 2 | True | Exact cyclotomic rationality check |
| SU(4)_6/Z2 | 2 | True | Exact cyclotomic rationality check |
| SU(4)_8/Z2 | 2 | True | Exact cyclotomic rationality check |
| SU(4)_8/Z4 | 4 | True | Exact cyclotomic rationality check |
| SU(5)_5/Z5 | 5 | True | Exact cyclotomic rationality check |
| SU(6)_3/Z3 | 3 | True | Exact cyclotomic rationality check |
| SU(6)_4/Z2 | 2 | True | Exact cyclotomic rationality check |
| SU(7)_7/Z7 | 7 | True | Exact cyclotomic rationality check |
| SU(8)_2/Z2 | 2 | True | Exact cyclotomic rationality check |
| SU(8)_3/Z2 | 2 | True | Exact cyclotomic rationality check |
| SU(8)_4/Z2 | 2 | True | Exact cyclotomic rationality check |
| SU(8)_4/Z4 | 4 | True | Exact cyclotomic rationality check |
| permutation_SU2_1 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU2_2 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU2_3 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU2_4 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU2_5 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU2_7 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU2_10 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU2_16 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU2_28 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU3_1 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU3_2 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU3_3 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU3_5 | 2 | True | Exact cyclotomic rationality check |
| permutation_SU3_9 | 2 | True | Exact cyclotomic rationality check |

## A10 — Topological entropy cost — KNOWN

**GUESS.** For unitary C and A, gamma(C)-gamma(C_A^0)=log FPdim(A), gamma=log sqrt(FPdim C).
**Smallest case / first cheap test.** Toric code -> Vec: log 2
**Verdict.** Immediate from the local-module dimension theorem.
**Literature.** DMNO / standard local-module FP-dimension formula
**Limits.** Dimension identities are checked when generating raw WZW data; copied/derived entries are labelled in corpus provenance.

Full test table (146 rows):

| example | FPdim_C | FPdim_A | FPdim_local | equality | entropy_drop |
| --- | --- | --- | --- | --- | --- |
| SU2_D_4 | 12 | 2 | 3 | D_local=D_parent/a² | log(a) |
| SU2_D_8 | -20*z**12 + 20*z**8 + 40 | 2 | -5*z**12 + 5*z**8 + 10 | D_local=D_parent/a² | log(a) |
| SU2_D_12 | -56*z**20 + 28*z**16 - 28*z**12 + 56*z**8 + 84 | 2 | -14*z**20 + 7*z**16 - 7*z**12 + 14*z**8 + 21 | D_local=D_parent/a² | log(a) |
| SU2_D_16 | -72*z**20 - 36*z**16 + 108*z**8 + 108*z**4 + 108 | 2 | -18*z**20 - 9*z**16 + 27*z**8 + 27*z**4 + 27 | D_local=D_parent/a² | log(a) |
| SU2_D_20 | -176*z**36 + 44*z**32 - 132*z**28 + 88*z**24 - 88*z**20 + 132*z**16 - 44*z**12 + 176*z**8 + 220 | 2 | -44*z**36 + 11*z**32 - 33*z**28 + 22*z**24 - 22*z**20 + 33*z**16 - 11*z**12 + 44*z**8 + 55 | D_local=D_parent/a² | log(a) |
| SU2_D_24 | -260*z**44 + 52*z**40 - 208*z**36 + 104*z**32 - 156*z**28 + 156*z**24 - 104*z**20 + 208*z**16 - 52*z**12 + 260*z**8 + 312 | 2 | -65*z**44 + 13*z**40 - 52*z**36 + 26*z**32 - 39*z**28 + 39*z**24 - 26*z**20 + 52*z**16 - 13*z**12 + 65*z**8 + 78 | D_local=D_parent/a² | log(a) |
| SU2_D_28 | -180*z**28 - 300*z**24 - 180*z**20 + 120*z**16 + 360*z**12 + 540*z**8 + 480*z**4 + 240 | 2 | -45*z**28 - 75*z**24 - 45*z**20 + 30*z**16 + 90*z**12 + 135*z**8 + 120*z**4 + 60 | D_local=D_parent/a² | log(a) |
| SU2_D_32 | -476*z**60 + 68*z**56 - 408*z**52 + 136*z**48 - 340*z**44 + 204*z**40 - 272*z**36 + 272*z**32 - 204*z**28 + 340*z**24 - 136*z**20 + 408*z**16 - 68*z**12 + 476*z**8 + 544 | 2 | -119*z**60 + 17*z**56 - 102*z**52 + 34*z**48 - 85*z**44 + 51*z**40 - 68*z**36 + 68*z**32 - 51*z**28 + 85*z**24 - 34*z**20 + 102*z**16 - 17*z**12 + 119*z**8 + 136 | D_local=D_parent/a² | log(a) |
| SU2_E6 | -24*z**12 + 48*z**4 + 48 | -z**12 + 2*z**4 + 3 | 4 | D_local=D_parent/a² | log(a) |
| SU2_E8 | -180*z**28 - 300*z**24 - 180*z**20 + 120*z**16 + 360*z**12 + 540*z**8 + 480*z**4 + 240 | -2*z**28 - 4*z**24 - 2*z**20 + 2*z**16 + 4*z**12 + 6*z**8 + 6*z**4 + 6 | -z**28 + z**12 + z**8 + 2 | D_local=D_parent/a² | log(a) |
| SU3_Z3_3 | 36 | 3 | 4 | D_local=D_parent/a² | log(a) |
| SU3_embedding_5 | -96*z**10 + 96*z**6 + 96*z**2 + 144 | -2*z**10 + 2*z**6 + 2*z**2 + 4 | 6 | D_local=D_parent/a² | log(a) |
| SU3_Z3_6 | -162*z**15 - 81*z**12 + 243*z**6 + 243*z**3 + 243 | 3 | -18*z**15 - 9*z**12 + 27*z**6 + 27*z**3 + 27 | D_local=D_parent/a² | log(a) |
| SU3_Z3_9 | -1728*z**18 + 3456*z**6 + 3024 | 3 | -192*z**18 + 384*z**6 + 336 | D_local=D_parent/a² | log(a) |
| SU3_embedding_9 | -1728*z**18 + 3456*z**6 + 3024 | -12*z**18 + 24*z**6 + 24 | 3 | D_local=D_parent/a² | log(a) |
| SU3_Z3_12 | -4050*z**21 - 7425*z**18 - 4725*z**15 + 2700*z**12 + 8775*z**9 + 13500*z**6 + 12150*z**3 + 6075 | 3 | -450*z**21 - 825*z**18 - 525*z**15 + 300*z**12 + 975*z**9 + 1500*z**6 + 1350*z**3 + 675 | D_local=D_parent/a² | log(a) |
| metaplectic_3 | 12 | 2 | 3 | D_local=D_parent/a² | log(a) |
| metaplectic_5 | 20 | 2 | 5 | D_local=D_parent/a² | log(a) |
| metaplectic_7 | 28 | 2 | 7 | D_local=D_parent/a² | log(a) |
| metaplectic_9 | 36 | 2 | 9 | D_local=D_parent/a² | log(a) |
| metaplectic_11 | 44 | 2 | 11 | D_local=D_parent/a² | log(a) |
| metaplectic_13 | 52 | 2 | 13 | D_local=D_parent/a² | log(a) |
| metaplectic_15 | 60 | 2 | 15 | D_local=D_parent/a² | log(a) |
| metaplectic_17 | 68 | 2 | 17 | D_local=D_parent/a² | log(a) |
| metaplectic_19 | 76 | 2 | 19 | D_local=D_parent/a² | log(a) |
| metaplectic_21 | 84 | 2 | 21 | D_local=D_parent/a² | log(a) |
| metaplectic_23 | 92 | 2 | 23 | D_local=D_parent/a² | log(a) |
| metaplectic_25 | 100 | 2 | 25 | D_local=D_parent/a² | log(a) |
| metaplectic_27 | 108 | 2 | 27 | D_local=D_parent/a² | log(a) |
| metaplectic_29 | 116 | 2 | 29 | D_local=D_parent/a² | log(a) |
| metaplectic_31 | 124 | 2 | 31 | D_local=D_parent/a² | log(a) |
| metaplectic_49 | 196 | 2 | 49 | D_local=D_parent/a² | log(a) |
| metaplectic_81 | 324 | 2 | 81 | D_local=D_parent/a² | log(a) |
| metaplectic_101 | 404 | 2 | 101 | D_local=D_parent/a² | log(a) |
| metaplectic_257 | 1028 | 2 | 257 | D_local=D_parent/a² | log(a) |
| D_S3_electric | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| D_S3_magnetic | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| D_A4_electric | 144 | 12 | 1 | D_local=D_parent/a² | log(a) |
| D_A4_magnetic | 144 | 12 | 1 | D_local=D_parent/a² | log(a) |
| D_S4_electric | 576 | 24 | 1 | D_local=D_parent/a² | log(a) |
| D_S4_magnetic | 576 | 24 | 1 | D_local=D_parent/a² | log(a) |
| D_A5_electric | 3600 | 60 | 1 | D_local=D_parent/a² | log(a) |
| D_A5_magnetic | 3600 | 60 | 1 | D_local=D_parent/a² | log(a) |
| D_D8_electric | 64 | 8 | 1 | D_local=D_parent/a² | log(a) |
| D_D8_magnetic | 64 | 8 | 1 | D_local=D_parent/a² | log(a) |
| D_Q8_electric | 64 | 8 | 1 | D_local=D_parent/a² | log(a) |
| D_Q8_magnetic | 64 | 8 | 1 | D_local=D_parent/a² | log(a) |
| D_C2_electric | 4 | 2 | 1 | D_local=D_parent/a² | log(a) |
| D_C2_magnetic | 4 | 2 | 1 | D_local=D_parent/a² | log(a) |
| D_C3_electric | 9 | 3 | 1 | D_local=D_parent/a² | log(a) |
| D_C3_magnetic | 9 | 3 | 1 | D_local=D_parent/a² | log(a) |
| D_C4_electric | 16 | 4 | 1 | D_local=D_parent/a² | log(a) |
| D_C4_magnetic | 16 | 4 | 1 | D_local=D_parent/a² | log(a) |
| D_C5_electric | 25 | 5 | 1 | D_local=D_parent/a² | log(a) |
| D_C5_magnetic | 25 | 5 | 1 | D_local=D_parent/a² | log(a) |
| D_C6_electric | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| D_C6_magnetic | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| D_C7_electric | 49 | 7 | 1 | D_local=D_parent/a² | log(a) |
| D_C7_magnetic | 49 | 7 | 1 | D_local=D_parent/a² | log(a) |
| D_C8_electric | 64 | 8 | 1 | D_local=D_parent/a² | log(a) |
| D_C8_magnetic | 64 | 8 | 1 | D_local=D_parent/a² | log(a) |
| D_C9_electric | 81 | 9 | 1 | D_local=D_parent/a² | log(a) |
| D_C9_magnetic | 81 | 9 | 1 | D_local=D_parent/a² | log(a) |
| D_C11_electric | 121 | 11 | 1 | D_local=D_parent/a² | log(a) |
| D_C11_magnetic | 121 | 11 | 1 | D_local=D_parent/a² | log(a) |
| D_C13_electric | 169 | 13 | 1 | D_local=D_parent/a² | log(a) |
| D_C13_magnetic | 169 | 13 | 1 | D_local=D_parent/a² | log(a) |
| D_D10_electric | 100 | 10 | 1 | D_local=D_parent/a² | log(a) |
| D_D10_magnetic | 100 | 10 | 1 | D_local=D_parent/a² | log(a) |
| D_D14_electric | 196 | 14 | 1 | D_local=D_parent/a² | log(a) |
| D_D14_magnetic | 196 | 14 | 1 | D_local=D_parent/a² | log(a) |
| D_D18_electric | 324 | 18 | 1 | D_local=D_parent/a² | log(a) |
| D_D18_magnetic | 324 | 18 | 1 | D_local=D_parent/a² | log(a) |
| D_D22_electric | 484 | 22 | 1 | D_local=D_parent/a² | log(a) |
| D_D22_magnetic | 484 | 22 | 1 | D_local=D_parent/a² | log(a) |
| D_D26_electric | 676 | 26 | 1 | D_local=D_parent/a² | log(a) |
| D_D26_magnetic | 676 | 26 | 1 | D_local=D_parent/a² | log(a) |
| subgroup_S3_C2 | 36 | 3 | 4 | D_local=D_parent/a² | log(a) |
| subgroup_S3_C3 | 36 | 2 | 9 | D_local=D_parent/a² | log(a) |
| subgroup_A4_C3 | 144 | 4 | 9 | D_local=D_parent/a² | log(a) |
| subgroup_A4_C2 | 144 | 6 | 4 | D_local=D_parent/a² | log(a) |
| subgroup_S4_S3 | 576 | 4 | 36 | D_local=D_parent/a² | log(a) |
| subgroup_S4_A4 | 576 | 2 | 144 | D_local=D_parent/a² | log(a) |
| subgroup_S4_D8 | 576 | 3 | 64 | D_local=D_parent/a² | log(a) |
| subgroup_A5_A4 | 3600 | 5 | 144 | D_local=D_parent/a² | log(a) |
| subgroup_A5_C5 | 3600 | 12 | 25 | D_local=D_parent/a² | log(a) |
| subgroup_A5_C3 | 3600 | 20 | 9 | D_local=D_parent/a² | log(a) |
| subgroup_D14_C7 | 196 | 2 | 49 | D_local=D_parent/a² | log(a) |
| subgroup_D26_C13 | 676 | 2 | 169 | D_local=D_parent/a² | log(a) |
| twisted_electric_2_0 | 4 | 2 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_2_1 | 4 | 2 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_3_0 | 9 | 3 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_3_1 | 9 | 3 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_3_2 | 9 | 3 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_4_0 | 16 | 4 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_4_1 | 16 | 4 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_4_2 | 16 | 4 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_4_3 | 16 | 4 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_5_0 | 25 | 5 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_5_1 | 25 | 5 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_5_2 | 25 | 5 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_5_3 | 25 | 5 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_5_4 | 25 | 5 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_6_0 | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_6_1 | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_6_2 | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_6_3 | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_6_4 | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| twisted_electric_6_5 | 36 | 6 | 1 | D_local=D_parent/a² | log(a) |
| diagonal_SU(2)_4 | (12)^2 | 12 | 1 | D_local=D_parent/a² | log(a) |
| diagonal_SU(3)_3 | (36)^2 | 36 | 1 | D_local=D_parent/a² | log(a) |
| diagonal_Fibonacci | (-z**6 + z**4 + 3)^2 | -z**6 + z**4 + 3 | 1 | D_local=D_parent/a² | log(a) |
| diagonal_Yang-Lee | (-z**6 + z**4 + 3)^2 | -z**6 + z**4 + 3 | 1 | D_local=D_parent/a² | log(a) |
| diagonal_Ising_nu1 | (4)^2 | 4 | 1 | D_local=D_parent/a² | log(a) |
| diagonal_D(S3) | (36)^2 | 36 | 1 | D_local=D_parent/a² | log(a) |
| product_SU2_D_4_metaplectic_17 | (12)*(68) | (2)*(2) | (3)*(17) | D_local=D_parent/a² | log(a) |
| product_SU2_E6_SU3_embedding_5 | (-24*z**12 + 48*z**4 + 48)*(-96*z**10 + 96*z**6 + 96*z**2 + 144) | (-z**12 + 2*z**4 + 3)*(-2*z**10 + 2*z**6 + 2*z**2 + 4) | (4)*(6) | D_local=D_parent/a² | log(a) |
| product_metaplectic_9_metaplectic_31 | (36)*(124) | (2)*(2) | (9)*(31) | D_local=D_parent/a² | log(a) |
| SU(3)_6/Z3 | -162*z**5 - 81*z**4 + 243*z**2 + 243*z + 243 | 3 | -18*z**5 - 9*z**4 + 27*z**2 + 27*z + 27 | D_local=D_parent/a² | log(a) |
| SU(4)_2/Z2 | 24 | 2 | 6 | D_local=D_parent/a² | log(a) |
| SU(4)_4/Z2 | -256*z**6 + 256*z**2 + 384 | 2 | -64*z**6 + 64*z**2 + 96 | D_local=D_parent/a² | log(a) |
| SU(4)_6/Z2 | -6400*z**6 + 6400*z**4 + 10400 | 2 | -1600*z**6 + 1600*z**4 + 2600 | D_local=D_parent/a² | log(a) |
| SU(4)_8/Z2 | -51840*z**6 + 103680*z**2 + 89856 | 2 | -12960*z**6 + 25920*z**2 + 22464 | D_local=D_parent/a² | log(a) |
| SU(4)_8/Z4 | -51840*z**6 + 103680*z**2 + 89856 | 4 | -3240*z**6 + 6480*z**2 + 5616 | D_local=D_parent/a² | log(a) |
| SU(5)_5/Z5 | -16000*z**6 + 16000*z**4 + 26000 | 5 | -640*z**6 + 640*z**4 + 1040 | D_local=D_parent/a² | log(a) |
| SU(6)_3/Z3 | -324*z**5 - 162*z**4 + 486*z**2 + 486*z + 486 | 3 | -36*z**5 - 18*z**4 + 54*z**2 + 54*z + 54 | D_local=D_parent/a² | log(a) |
| SU(6)_4/Z2 | -9600*z**6 + 9600*z**4 + 15600 | 2 | -2400*z**6 + 2400*z**4 + 3900 | D_local=D_parent/a² | log(a) |
| SU(7)_7/Z7 | -458533376*z**10 + 204065792*z**8 - 204065792*z**6 + 458533376*z**4 + 571783744 | 7 | -9357824*z**10 + 4164608*z**8 - 4164608*z**6 + 9357824*z**4 + 11669056 | D_local=D_parent/a² | log(a) |
| SU(8)_2/Z2 | -80*z**6 + 80*z**4 + 160 | 2 | -20*z**6 + 20*z**4 + 40 | D_local=D_parent/a² | log(a) |
| SU(8)_3/Z2 | -2640*z**9 + 440*z**8 - 2024*z**7 + 1144*z**6 - 1144*z**5 + 2024*z**4 - 440*z**3 + 2640*z**2 + 2992 | 2 | -660*z**9 + 110*z**8 - 506*z**7 + 286*z**6 - 286*z**5 + 506*z**4 - 110*z**3 + 660*z**2 + 748 | D_local=D_parent/a² | log(a) |
| SU(8)_4/Z2 | -103680*z**6 + 207360*z**2 + 179712 | 2 | -25920*z**6 + 51840*z**2 + 44928 | D_local=D_parent/a² | log(a) |
| SU(8)_4/Z4 | -103680*z**6 + 207360*z**2 + 179712 | 4 | -6480*z**6 + 12960*z**2 + 11232 | D_local=D_parent/a² | log(a) |
| permutation_SU2_1 | 16 | 2 | 4 | D_local=D_parent/a² | log(a) |
| permutation_SU2_2 | 64 | 2 | 16 | D_local=D_parent/a² | log(a) |
| permutation_SU2_3 | -80*z**6 + 80*z**4 + 160 | 2 | -20*z**6 + 20*z**4 + 40 | D_local=D_parent/a² | log(a) |
| permutation_SU2_4 | 576 | 2 | 144 | D_local=D_parent/a² | log(a) |
| permutation_SU2_5 | -560*z**10 + 224*z**8 - 224*z**6 + 560*z**4 + 784 | 2 | -140*z**10 + 56*z**8 - 56*z**6 + 140*z**4 + 196 | D_local=D_parent/a² | log(a) |
| permutation_SU2_7 | -1296*z**10 - 864*z**8 + 2160*z**4 + 2160*z**2 + 2160 | 2 | -324*z**10 - 216*z**8 + 540*z**4 + 540*z**2 + 540 | D_local=D_parent/a² | log(a) |
| permutation_SU2_10 | -9216*z**12 + 18432*z**4 + 16128 | 2 | -2304*z**12 + 4608*z**4 + 4032 | D_local=D_parent/a² | log(a) |
| permutation_SU2_16 | -88128*z**20 - 46656*z**16 + 134784*z**8 + 134784*z**4 + 119232 | 2 | -22032*z**20 - 11664*z**16 + 33696*z**8 + 33696*z**4 + 29808 | D_local=D_parent/a² | log(a) |
| permutation_SU2_28 | -979200*z**28 - 1656000*z**24 - 1022400*z**20 + 633600*z**16 + 2001600*z**12 + 3024000*z**8 + 2678400*z**4 + 1238400 | 2 | -244800*z**28 - 414000*z**24 - 255600*z**20 + 158400*z**16 + 500400*z**12 + 756000*z**8 + 669600*z**4 + 309600 | D_local=D_parent/a² | log(a) |
| permutation_SU3_1 | 36 | 2 | 9 | D_local=D_parent/a² | log(a) |
| permutation_SU3_2 | -180*z**7 + 180*z**3 + 180*z**2 + 180 | 2 | -45*z**7 + 45*z**3 + 45*z**2 + 45 | D_local=D_parent/a² | log(a) |
| permutation_SU3_3 | 5184 | 2 | 1296 | D_local=D_parent/a² | log(a) |
| permutation_SU3_5 | -110592*z**10 + 110592*z**6 + 110592*z**2 + 156672 | 2 | -27648*z**10 + 27648*z**6 + 27648*z**2 + 39168 | D_local=D_parent/a² | log(a) |
| permutation_SU3_9 | -41803776*z**18 + 83607552*z**6 + 72410112 | 2 | -10450944*z**18 + 20901888*z**6 + 18102528 | D_local=D_parent/a² | log(a) |

## A11 — Gauging dimension amplification — KNOWN

**GUESS.** A faithful anomaly-free G gauging multiplies global FP dimension by |G|².
**Smallest case / first cheap test.** Vec gauged by C2 -> D(C2), dimension 4
**Verdict.** Faithful G extension contributes |G| and equivariantization another |G|.
**Literature.** Standard G-crossed extension and equivariantization dimension formulas
**Limits.** 

Full test table (57 rows):

| example | group_order | parent_FPdim | neutral_FPdim | dimension_factor |
| --- | --- | --- | --- | --- |
| SU3_Z3_3 | 3 | 36 | 4 | \|G\|² |
| SU3_Z3_6 | 3 | -162*z**15 - 81*z**12 + 243*z**6 + 243*z**3 + 243 | -18*z**15 - 9*z**12 + 27*z**6 + 27*z**3 + 27 | \|G\|² |
| SU3_Z3_9 | 3 | -1728*z**18 + 3456*z**6 + 3024 | -192*z**18 + 384*z**6 + 336 | \|G\|² |
| SU3_Z3_12 | 3 | -4050*z**21 - 7425*z**18 - 4725*z**15 + 2700*z**12 + 8775*z**9 + 13500*z**6 + 12150*z**3 + 6075 | -450*z**21 - 825*z**18 - 525*z**15 + 300*z**12 + 975*z**9 + 1500*z**6 + 1350*z**3 + 675 | \|G\|² |
| metaplectic_3 | 2 | 12 | 3 | \|G\|² |
| metaplectic_5 | 2 | 20 | 5 | \|G\|² |
| metaplectic_7 | 2 | 28 | 7 | \|G\|² |
| metaplectic_9 | 2 | 36 | 9 | \|G\|² |
| metaplectic_11 | 2 | 44 | 11 | \|G\|² |
| metaplectic_13 | 2 | 52 | 13 | \|G\|² |
| metaplectic_15 | 2 | 60 | 15 | \|G\|² |
| metaplectic_17 | 2 | 68 | 17 | \|G\|² |
| metaplectic_19 | 2 | 76 | 19 | \|G\|² |
| metaplectic_21 | 2 | 84 | 21 | \|G\|² |
| metaplectic_23 | 2 | 92 | 23 | \|G\|² |
| metaplectic_25 | 2 | 100 | 25 | \|G\|² |
| metaplectic_27 | 2 | 108 | 27 | \|G\|² |
| metaplectic_29 | 2 | 116 | 29 | \|G\|² |
| metaplectic_31 | 2 | 124 | 31 | \|G\|² |
| metaplectic_49 | 2 | 196 | 49 | \|G\|² |
| metaplectic_81 | 2 | 324 | 81 | \|G\|² |
| metaplectic_101 | 2 | 404 | 101 | \|G\|² |
| metaplectic_257 | 2 | 1028 | 257 | \|G\|² |
| twisted_electric_2_0 | 2 | 4 | 1 | \|G\|² |
| twisted_electric_2_1 | 2 | 4 | 1 | \|G\|² |
| twisted_electric_3_0 | 3 | 9 | 1 | \|G\|² |
| twisted_electric_3_1 | 3 | 9 | 1 | \|G\|² |
| twisted_electric_3_2 | 3 | 9 | 1 | \|G\|² |
| twisted_electric_4_0 | 4 | 16 | 1 | \|G\|² |
| twisted_electric_4_1 | 4 | 16 | 1 | \|G\|² |
| twisted_electric_4_2 | 4 | 16 | 1 | \|G\|² |
| twisted_electric_4_3 | 4 | 16 | 1 | \|G\|² |
| twisted_electric_5_0 | 5 | 25 | 1 | \|G\|² |
| twisted_electric_5_1 | 5 | 25 | 1 | \|G\|² |
| twisted_electric_5_2 | 5 | 25 | 1 | \|G\|² |
| twisted_electric_5_3 | 5 | 25 | 1 | \|G\|² |
| twisted_electric_5_4 | 5 | 25 | 1 | \|G\|² |
| twisted_electric_6_0 | 6 | 36 | 1 | \|G\|² |
| twisted_electric_6_1 | 6 | 36 | 1 | \|G\|² |
| twisted_electric_6_2 | 6 | 36 | 1 | \|G\|² |
| twisted_electric_6_3 | 6 | 36 | 1 | \|G\|² |
| twisted_electric_6_4 | 6 | 36 | 1 | \|G\|² |
| twisted_electric_6_5 | 6 | 36 | 1 | \|G\|² |
| permutation_SU2_1 | 2 | 16 | 4 | \|G\|² |
| permutation_SU2_2 | 2 | 64 | 16 | \|G\|² |
| permutation_SU2_3 | 2 | -80*z**6 + 80*z**4 + 160 | -20*z**6 + 20*z**4 + 40 | \|G\|² |
| permutation_SU2_4 | 2 | 576 | 144 | \|G\|² |
| permutation_SU2_5 | 2 | -560*z**10 + 224*z**8 - 224*z**6 + 560*z**4 + 784 | -140*z**10 + 56*z**8 - 56*z**6 + 140*z**4 + 196 | \|G\|² |
| permutation_SU2_7 | 2 | -1296*z**10 - 864*z**8 + 2160*z**4 + 2160*z**2 + 2160 | -324*z**10 - 216*z**8 + 540*z**4 + 540*z**2 + 540 | \|G\|² |
| permutation_SU2_10 | 2 | -9216*z**12 + 18432*z**4 + 16128 | -2304*z**12 + 4608*z**4 + 4032 | \|G\|² |
| permutation_SU2_16 | 2 | -88128*z**20 - 46656*z**16 + 134784*z**8 + 134784*z**4 + 119232 | -22032*z**20 - 11664*z**16 + 33696*z**8 + 33696*z**4 + 29808 | \|G\|² |
| permutation_SU2_28 | 2 | -979200*z**28 - 1656000*z**24 - 1022400*z**20 + 633600*z**16 + 2001600*z**12 + 3024000*z**8 + 2678400*z**4 + 1238400 | -244800*z**28 - 414000*z**24 - 255600*z**20 + 158400*z**16 + 500400*z**12 + 756000*z**8 + 669600*z**4 + 309600 | \|G\|² |
| permutation_SU3_1 | 2 | 36 | 9 | \|G\|² |
| permutation_SU3_2 | 2 | -180*z**7 + 180*z**3 + 180*z**2 + 180 | -45*z**7 + 45*z**3 + 45*z**2 + 45 | \|G\|² |
| permutation_SU3_3 | 2 | 5184 | 1296 | \|G\|² |
| permutation_SU3_5 | 2 | -110592*z**10 + 110592*z**6 + 110592*z**2 + 156672 | -27648*z**10 + 27648*z**6 + 27648*z**2 + 39168 | \|G\|² |
| permutation_SU3_9 | 2 | -41803776*z**18 + 83607552*z**6 + 72410112 | -10450944*z**18 + 20901888*z**6 + 18102528 | \|G\|² |

## A12 — Genus-two monotonicity — REFUTED

**GUESS.** Z_2(C_A^0) <= Z_2(C)
**Smallest case / first cheap test.** SO(17)_2: 289 > 280
**Verdict.** SO(17)_2: 289 > 280
**Literature.** Standard metaplectic gauging and ADE data
**Limits.** 

Full test table (146 rows):

| example | lhs | rhs | holds |
| --- | --- | --- | --- |
| SU2_D_4 | 9 | 35 | True |
| SU2_D_8 | 25 | 165 | True |
| SU2_D_12 | 56 | 455 | True |
| SU2_D_16 | 108 | 969 | True |
| SU2_D_20 | 187 | 1771 | True |
| SU2_D_24 | 299 | 2925 | True |
| SU2_D_28 | 450 | 4495 | True |
| SU2_D_32 | 646 | 6545 | True |
| SU2_E6 | 10 | 286 | True |
| SU2_E8 | 5 | 4495 | True |
| SU3_Z3_3 | 16 | 166 | True |
| SU3_embedding_5 | 36 | 1332 | True |
| SU3_Z3_6 | 108 | 3168 | True |
| SU3_Z3_9 | 771 | 27313 | True |
| SU3_embedding_9 | 9 | 27313 | True |
| SU3_Z3_12 | 4140 | 150280 | True |
| metaplectic_3 | 9 | 35 | True |
| metaplectic_5 | 25 | 58 | True |
| metaplectic_7 | 49 | 85 | True |
| metaplectic_9 | 81 | 116 | True |
| metaplectic_11 | 121 | 151 | True |
| metaplectic_13 | 169 | 190 | True |
| metaplectic_15 | 225 | 233 | True |
| metaplectic_17 | 289 | 280 | False |
| metaplectic_19 | 361 | 331 | False |
| metaplectic_21 | 441 | 386 | False |
| metaplectic_23 | 529 | 445 | False |
| metaplectic_25 | 625 | 508 | False |
| metaplectic_27 | 729 | 575 | False |
| metaplectic_29 | 841 | 646 | False |
| metaplectic_31 | 961 | 721 | False |
| metaplectic_49 | 2401 | 1576 | False |
| metaplectic_81 | 6561 | 3896 | False |
| metaplectic_101 | 10201 | 5866 | False |
| metaplectic_257 | 66049 | 34960 | False |
| D_S3_electric | 1 | 116 | True |
| D_S3_magnetic | 1 | 116 | True |
| D_A4_electric | 1 | 566 | True |
| D_A4_magnetic | 1 | 566 | True |
| D_S4_electric | 1 | 1851 | True |
| D_S4_magnetic | 1 | 1851 | True |
| D_A5_electric | 1 | 5110 | True |
| D_A5_magnetic | 1 | 5110 | True |
| D_D8_electric | 1 | 736 | True |
| D_D8_magnetic | 1 | 736 | True |
| D_Q8_electric | 1 | 736 | True |
| D_Q8_magnetic | 1 | 736 | True |
| D_C2_electric | 1 | 16 | True |
| D_C2_magnetic | 1 | 16 | True |
| D_C3_electric | 1 | 81 | True |
| D_C3_magnetic | 1 | 81 | True |
| D_C4_electric | 1 | 256 | True |
| D_C4_magnetic | 1 | 256 | True |
| D_C5_electric | 1 | 625 | True |
| D_C5_magnetic | 1 | 625 | True |
| D_C6_electric | 1 | 1296 | True |
| D_C6_magnetic | 1 | 1296 | True |
| D_C7_electric | 1 | 2401 | True |
| D_C7_magnetic | 1 | 2401 | True |
| D_C8_electric | 1 | 4096 | True |
| D_C8_magnetic | 1 | 4096 | True |
| D_C9_electric | 1 | 6561 | True |
| D_C9_magnetic | 1 | 6561 | True |
| D_C11_electric | 1 | 14641 | True |
| D_C11_magnetic | 1 | 14641 | True |
| D_C13_electric | 1 | 28561 | True |
| D_C13_magnetic | 1 | 28561 | True |
| D_D10_electric | 1 | 508 | True |
| D_D10_magnetic | 1 | 508 | True |
| D_D14_electric | 1 | 1576 | True |
| D_D14_magnetic | 1 | 1576 | True |
| D_D18_electric | 1 | 3896 | True |
| D_D18_magnetic | 1 | 3896 | True |
| D_D22_electric | 1 | 8236 | True |
| D_D22_magnetic | 1 | 8236 | True |
| D_D26_electric | 1 | 15556 | True |
| D_D26_magnetic | 1 | 15556 | True |
| subgroup_S3_C2 | 16 | 116 | True |
| subgroup_S3_C3 | 81 | 116 | True |
| subgroup_A4_C3 | 81 | 566 | True |
| subgroup_A4_C2 | 16 | 566 | True |
| subgroup_S4_S3 | 116 | 1851 | True |
| subgroup_S4_A4 | 566 | 1851 | True |
| subgroup_S4_D8 | 736 | 1851 | True |
| subgroup_A5_A4 | 566 | 5110 | True |
| subgroup_A5_C5 | 625 | 5110 | True |
| subgroup_A5_C3 | 81 | 5110 | True |
| subgroup_D14_C7 | 2401 | 1576 | False |
| subgroup_D26_C13 | 28561 | 15556 | False |
| twisted_electric_2_0 | 1 | 16 | True |
| twisted_electric_2_1 | 1 | 16 | True |
| twisted_electric_3_0 | 1 | 81 | True |
| twisted_electric_3_1 | 1 | 81 | True |
| twisted_electric_3_2 | 1 | 81 | True |
| twisted_electric_4_0 | 1 | 256 | True |
| twisted_electric_4_1 | 1 | 256 | True |
| twisted_electric_4_2 | 1 | 256 | True |
| twisted_electric_4_3 | 1 | 256 | True |
| twisted_electric_5_0 | 1 | 625 | True |
| twisted_electric_5_1 | 1 | 625 | True |
| twisted_electric_5_2 | 1 | 625 | True |
| twisted_electric_5_3 | 1 | 625 | True |
| twisted_electric_5_4 | 1 | 625 | True |
| twisted_electric_6_0 | 1 | 1296 | True |
| twisted_electric_6_1 | 1 | 1296 | True |
| twisted_electric_6_2 | 1 | 1296 | True |
| twisted_electric_6_3 | 1 | 1296 | True |
| twisted_electric_6_4 | 1 | 1296 | True |
| twisted_electric_6_5 | 1 | 1296 | True |
| diagonal_SU(2)_4 | 1 | 1225 | True |
| diagonal_SU(3)_3 | 1 | 27556 | True |
| diagonal_Fibonacci | 1 | 25 | True |
| diagonal_Yang-Lee | 1 | 25 | True |
| diagonal_Ising_nu1 | 1 | 100 | True |
| diagonal_D(S3) | 1 | 13456 | True |
| product_SU2_D_4_metaplectic_17 | 2601 | 9800 | True |
| product_SU2_E6_SU3_embedding_5 | 360 | 380952 | True |
| product_metaplectic_9_metaplectic_31 | 77841 | 83636 | True |
| SU(3)_6/Z3 | 108 | 3168 | True |
| SU(4)_2/Z2 | 36 | 140 | True |
| SU(4)_4/Z2 | 592 | 4680 | True |
| SU(4)_6/Z2 | 9016 | 83628 | True |
| SU(4)_8/Z2 | 104054 | 984539 | True |
| SU(4)_8/Z4 | 11938 | 984539 | True |
| SU(5)_5/Z5 | 1546 | 255016 | True |
| SU(6)_3/Z3 | 432 | 12672 | True |
| SU(6)_4/Z2 | 20286 | 188163 | True |
| SU(7)_7/Z7 | 21565314 | 8647984290 | True |
| SU(8)_2/Z2 | 400 | 2640 | True |
| SU(8)_3/Z2 | 6292 | 100672 | True |
| SU(8)_4/Z2 | 416216 | 3938156 | True |
| SU(8)_4/Z4 | 47752 | 3938156 | True |
| permutation_SU2_1 | 16 | 100 | True |
| permutation_SU2_2 | 100 | 400 | True |
| permutation_SU2_3 | 400 | 1260 | True |
| permutation_SU2_4 | 1225 | 3360 | True |
| permutation_SU2_5 | 3136 | 7896 | True |
| permutation_SU2_7 | 14400 | 33000 | True |
| permutation_SU2_10 | 81796 | 176176 | True |
| permutation_SU2_16 | 938961 | 1938000 | True |
| permutation_SU2_28 | 20205025 | 40850560 | True |
| permutation_SU3_1 | 81 | 315 | True |
| permutation_SU3_2 | 2025 | 4410 | True |
| permutation_SU3_3 | 27556 | 48031 | True |
| permutation_SU3_5 | 1774224 | 2793168 | True |
| permutation_SU3_9 | 745999969 | 1222492651 | True |

## A13 — Genus growth-ratio law — SURVIVES

**GUESS.** For every unitary connected étale condensation and every integer g>=1: Z_(g+1)(C) Z_g(C_A^0) >= Z_g(C) Z_(g+1)(C_A^0).
**Smallest case / first cheap test.** Toric code -> Vec; harder: metaplectic rank-increasing cases
**Verdict.** Passes every recorded g=1,...,5 cross product; exact all-genus certificates are generated separately, using a finite prefix and a dominant-positive-tail bound.
**Literature.** Targeted searches for condensation/genus/inequality and ground-state-degeneracy monotonicity did not locate this exact statement.
**Limits.** Novelty NOT established. No reduction of a pre-existing named open problem has been proved; therefore not yet a fully qualified flagship. Yang–Lee diagonal is a separately labelled nonunitary control.

Full test table (146 rows):

| example | parent_Z1_to_Z6 | local_Z1_to_Z6 | cross_products | holds | all_genus_certificate | finite_prefix_length |
| --- | --- | --- | --- | --- | --- | --- |
| SU2_D_4 | [5,35,329,3611,42065,499955] | [3,9,27,81,243,729] | [60,2016,70848,2529792,90823680] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| SU2_D_8 | [9,165,6105,294525,15130225,788483125] | [4,25,225,2500,30625,390625] | [435,115500,51005625,28805734375,18237051562500] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| SU2_D_12 | [13,455,43953,5770583,802918753,113077051815] | [5,56,1372,44933,1565452,55177381] | [1547,1837108,5942299727,27043977630033,132713742971569487] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU2_D_16 | [17,969,194769,54218457,15946322337,4742927091369] | [6,108,5832,417717,31020408,2313362673] | [3978,15383844,234843718851,4979171270374173,110237906622477731751] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU2_D_20 | [21,1771,642873,326426419,174796219697,94617535280411] | [7,187,18997,2510266,339978661,46150291407] | [8470,86573564,4587340447525,327806990387264443,24101046475895848065992] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU2_D_24 | [25,2925,1741545,1458950805,1287458620305,1148207052114525] | [8,299,51207,11215685,2504199919,560059475079] | [15925,370941480,55175873738310,10786225848169499130,2154286607826470412844380] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU2_D_28 | [29,4495,4094945,5268432175,7134643148225,9763321969399375] | [9,450,120150,40500000,13878033750,4762329187500] | [27405,1302651000,467156853326250,215837567968876593750,101518192496252187161718750] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU2_D_32 | [33,6545,8656417,16209603377,31932828563009,63562044158011985] | [10,646,253742,124613332,62116739246,31004519959376] | [44132,3931303992,3034352214535290,2972368461171133402246,2958204902364823520851540926] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU2_E6 | [11,286,17732,1470040,129443600,11546375776] | [3,10,36,136,528,2080] | [748,167024,50509888,16828148480,5827243721728] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| SU2_E8 | [29,4495,4094945,5268432175,7134643148225,9763321969399375] | [2,5,15,50,175,625] | [8845,20407300,78821735375,355810181780625,1704122192677250000] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| SU3_Z3_3 | [10,166,4390,144406,5078470,181753846] | [4,16,64,256,1024,4096] | [504,59616,8118144,1152216576,165314525184] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| SU3_embedding_5 | [21,1332,252720,66443328,18411639552,5143011812352] | [6,36,216,1296,7776,46656] | [7236,8810208,14024233728,23344821540864,39133046397911040] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| SU3_Z3_6 | [28,3168,1436940,916205013,610933419900,409850585690193] | [6,108,5832,417717,31020408,2313362673] | [15984,136713744,4743073369836,226776222045462996,11300421817863853066044] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| SU3_Z3_9 | [55,27313,113236555,656813899945,3934779022458835,23662090968771508033] | [9,771,448521,298844187,199777321041,133561621414131] | [203412,75054929832,260754740999575560,1044669316637861769299400,4201613677823700885960916624968] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU3_embedding_9 | [55,27313,113236555,656813899945,3934779022458835,23662090968771508033] | [3,9,27,81,243,729] | [81444,1018391544,17724803137560,318557495041479000,5747019651504103961304] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| SU3_Z3_12 | [91,150280,3616784680,119624358108700,4066887691405803400,138693383533859257716250] | [13,4140,14388260,54478595100,206517258217300,782880083935698750] | [1576900,12811220862400,1524149018655480794000,196853833404657350257182830000,25458691923088200821670430560115375000] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| metaplectic_3 | [5,35,329,3611,42065,499955] | [3,9,27,81,243,729] | [60,2016,70848,2529792,90823680] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| metaplectic_5 | [6,58,882,16378,321762,6408298] | [5,25,125,625,3125,15625] | [140,14800,1496000,149920000,14998400000] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_7 | [7,85,1747,45061,1237027,34473205] | [7,49,343,2401,16807,117649] | [252,56448,11261376,2212761600,433856166912] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_9 | [8,116,2948,96356,3385988,121170596] | [9,81,729,6561,59049,531441] | [396,154224,50901696,16525741824,5355549674496] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_11 | [9,151,4509,177151,7569909,330639751] | [11,121,1331,14641,161051,1771561] | [572,344608,169771712,82300691968,39839306980352] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_13 | [10,190,6454,294526,14795110,762637870] | [13,169,2197,28561,371293,4826809] | [780,673296,462740928,313207694592,211748932561920] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_15 | [11,233,8807,455753,26274887,1560517673] | [15,225,3375,50625,759375,11390625] | [1020,1195200,1092312000,984078720000,885730723200000] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_17 | [12,280,11592,668296,43431432,2919228040] | [17,289,4913,83521,1419857,24137569] | [1292,1974448,2315162816,2678551878400,3096557180521472] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_19 | [13,331,14833,939811,67897753,5093337691] | [19,361,6859,130321,2476099,47045881] | [1596,3084384,4513112256,6521437991424,9417298755542016] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_21 | [14,386,18554,1278146,101519594,8405081906] | [21,441,9261,194481,4084101,85766121] | [1932,4607568,8228509632,14523554803968,25620261634501632] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_23 | [15,445,22779,1691341,146357355,13252432285] | [23,529,12167,279841,6436343,148035889] | [2300,6635776,14204047808,30070737774592,63631058611420160] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_25 | [16,508,27532,2187628,204688012,20117189548] | [25,625,15625,390625,9765625,244140625] | [2700,9270000,23427000000,58592700000000,146484270000000000] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_27 | [17,575,32837,2775431,279007037,29573099375] | [27,729,19683,531441,14348907,387420489] | [3132,12620448,37177880256,108451377446400,316248609924652032] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_29 | [18,646,38718,3463366,372030318,42293991286] | [29,841,24389,707281,20511149,594823321] | [3596,16806544,57083527616,192092359277824,646206047806401536] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_31 | [19,721,45199,4260241,486696079,59061940561] | [31,961,29791,923521,28629151,887503681] | [4092,21956928,85174613952,327506966688768,1258948653033126912] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_49 | [28,1576,134488,17882776,3089933848,585288717976] | [49,2401,117649,5764801,282475249,13841287201] | [9996,137490864,1328594156736,12761412133473024,122560914524902296576] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_81 | [44,3896,472424,89282216,23761790504,7280405831336] | [81,6561,531441,43046721,3486784401,282429536481] | [26892,1029079728,27111926031552,711559328250624768,18674174007648454413312] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_101 | [54,5866,836514,183393706,58481945874,22050190853146] | [101,10201,1030301,104060401,10510100501,1061520150601] | [41612,2489533648,101902736403392,4158168457597888768,169669957941187381455872] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| metaplectic_257 | [132,34960,10567872,4345495936,2791981057152,2439633047294080] | [257,66049,16974593,4362470401,1121154893057,288136807515649] | [266252,104565606448,27660996095197376,7307960690572581241600,1930734019785373251825830912] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| D_S3_electric | [8,116,2948,96356,3385988,121170596] | [1,1,1,1,1,1] | [108,2832,93408,3289632,117784608] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_S3_magnetic | [8,116,2948,96356,3385988,121170596] | [1,1,1,1,1,1] | [108,2832,93408,3289632,117784608] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_A4_electric | [14,566,63974,8982806,1290312134,185757689846] | [1,1,1,1,1,1] | [552,63408,8918832,1281329328,184467377712] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_A4_magnetic | [14,566,63974,8982806,1290312134,185757689846] | [1,1,1,1,1,1] | [552,63408,8918832,1281329328,184467377712] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_S4_electric | [21,1851,711411,386803851,220681882851,126875131360251] | [1,1,1,1,1,1] | [1830,709560,386092440,220295079000,126654449477400] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_S4_magnetic | [21,1851,711411,386803851,220681882851,126875131360251] | [1,1,1,1,1,1] | [1830,709560,386092440,220295079000,126654449477400] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_A5_electric | [22,5110,13358878,46798551430,168015797060398,604682878669782550] | [1,1,1,1,1,1] | [5088,13353768,46785192552,167968998508968,604514862872722152] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_A5_magnetic | [22,5110,13358878,46798551430,168015797060398,604682878669782550] | [1,1,1,1,1,1] | [5088,13353768,46785192552,167968998508968,604514862872722152] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D8_electric | [22,736,36352,2154496,135135232,8604614656] | [1,1,1,1,1,1] | [714,35616,2118144,132980736,8469479424] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D8_magnetic | [22,736,36352,2154496,135135232,8604614656] | [1,1,1,1,1,1] | [714,35616,2118144,132980736,8469479424] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_Q8_electric | [22,736,36352,2154496,135135232,8604614656] | [1,1,1,1,1,1] | [714,35616,2118144,132980736,8469479424] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_Q8_magnetic | [22,736,36352,2154496,135135232,8604614656] | [1,1,1,1,1,1] | [714,35616,2118144,132980736,8469479424] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C2_electric | [4,16,64,256,1024,4096] | [1,1,1,1,1,1] | [12,48,192,768,3072] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C2_magnetic | [4,16,64,256,1024,4096] | [1,1,1,1,1,1] | [12,48,192,768,3072] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C3_electric | [9,81,729,6561,59049,531441] | [1,1,1,1,1,1] | [72,648,5832,52488,472392] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C3_magnetic | [9,81,729,6561,59049,531441] | [1,1,1,1,1,1] | [72,648,5832,52488,472392] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C4_electric | [16,256,4096,65536,1048576,16777216] | [1,1,1,1,1,1] | [240,3840,61440,983040,15728640] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C4_magnetic | [16,256,4096,65536,1048576,16777216] | [1,1,1,1,1,1] | [240,3840,61440,983040,15728640] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C5_electric | [25,625,15625,390625,9765625,244140625] | [1,1,1,1,1,1] | [600,15000,375000,9375000,234375000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C5_magnetic | [25,625,15625,390625,9765625,244140625] | [1,1,1,1,1,1] | [600,15000,375000,9375000,234375000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C6_electric | [36,1296,46656,1679616,60466176,2176782336] | [1,1,1,1,1,1] | [1260,45360,1632960,58786560,2116316160] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C6_magnetic | [36,1296,46656,1679616,60466176,2176782336] | [1,1,1,1,1,1] | [1260,45360,1632960,58786560,2116316160] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C7_electric | [49,2401,117649,5764801,282475249,13841287201] | [1,1,1,1,1,1] | [2352,115248,5647152,276710448,13558811952] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C7_magnetic | [49,2401,117649,5764801,282475249,13841287201] | [1,1,1,1,1,1] | [2352,115248,5647152,276710448,13558811952] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C8_electric | [64,4096,262144,16777216,1073741824,68719476736] | [1,1,1,1,1,1] | [4032,258048,16515072,1056964608,67645734912] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C8_magnetic | [64,4096,262144,16777216,1073741824,68719476736] | [1,1,1,1,1,1] | [4032,258048,16515072,1056964608,67645734912] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C9_electric | [81,6561,531441,43046721,3486784401,282429536481] | [1,1,1,1,1,1] | [6480,524880,42515280,3443737680,278942752080] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C9_magnetic | [81,6561,531441,43046721,3486784401,282429536481] | [1,1,1,1,1,1] | [6480,524880,42515280,3443737680,278942752080] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C11_electric | [121,14641,1771561,214358881,25937424601,3138428376721] | [1,1,1,1,1,1] | [14520,1756920,212587320,25723065720,3112490952120] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C11_magnetic | [121,14641,1771561,214358881,25937424601,3138428376721] | [1,1,1,1,1,1] | [14520,1756920,212587320,25723065720,3112490952120] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C13_electric | [169,28561,4826809,815730721,137858491849,23298085122481] | [1,1,1,1,1,1] | [28392,4798248,810903912,137042761128,23160226630632] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_C13_magnetic | [169,28561,4826809,815730721,137858491849,23298085122481] | [1,1,1,1,1,1] | [28392,4798248,810903912,137042761128,23160226630632] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D10_electric | [16,508,27532,2187628,204688012,20117189548] | [1,1,1,1,1,1] | [492,27024,2160096,202500384,19912501536] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D10_magnetic | [16,508,27532,2187628,204688012,20117189548] | [1,1,1,1,1,1] | [492,27024,2160096,202500384,19912501536] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D14_electric | [28,1576,134488,17882776,3089933848,585288717976] | [1,1,1,1,1,1] | [1548,132912,17748288,3072051072,582198784128] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D14_magnetic | [28,1576,134488,17882776,3089933848,585288717976] | [1,1,1,1,1,1] | [1548,132912,17748288,3072051072,582198784128] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D18_electric | [44,3896,472424,89282216,23761790504,7280405831336] | [1,1,1,1,1,1] | [3852,468528,88809792,23672508288,7256644040832] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D18_magnetic | [44,3896,472424,89282216,23761790504,7280405831336] | [1,1,1,1,1,1] | [3852,468528,88809792,23672508288,7256644040832] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D22_electric | [64,8236,1347004,333053596,122613280444,54676091060956] | [1,1,1,1,1,1] | [8172,1338768,331706592,122280226848,54553477780512] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D22_magnetic | [64,8236,1347004,333053596,122613280444,54676091060956] | [1,1,1,1,1,1] | [8172,1338768,331706592,122280226848,54553477780512] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D26_electric | [88,15556,3313108,1023283636,486175510228,293914304624116] | [1,1,1,1,1,1] | [15468,3297552,1019970528,485152226592,293428129113888] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| D_D26_magnetic | [88,15556,3313108,1023283636,486175510228,293914304624116] | [1,1,1,1,1,1] | [15468,3297552,1019970528,485152226592,293428129113888] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| subgroup_S3_C2 | [8,116,2948,96356,3385988,121170596] | [4,16,64,256,1024,4096] | [336,39744,5412096,768144384,110209683456] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| subgroup_S3_C3 | [8,116,2948,96356,3385988,121170596] | [9,81,729,6561,59049,531441] | [396,154224,50901696,16525741824,5355549674496] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| subgroup_A4_C3 | [14,566,63974,8982806,1290312134,185757689846] | [9,81,729,6561,59049,531441] | [3960,4769280,6128732160,7935312199680,10283081056911360] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| subgroup_A4_C2 | [14,566,63974,8982806,1290312134,185757689846] | [4,16,64,256,1024,4096] | [2040,987360,558522240,321121512960,184930755901440] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| subgroup_S4_S3 | [21,1851,711411,386803851,220681882851,126875131360251] | [8,116,2948,96356,3385988,121170596] | [12372,77066928,1071749034432,19954310306151168,402857517012775713792] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| subgroup_S4_A4 | [21,1851,711411,386803851,220681882851,126875131360251] | [14,566,63974,8982806,1290312134,185757689846] | [14028,284242752,18354922564608,1483244838942031872,122715164747708426354688] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| subgroup_S4_D8 | [21,1851,711411,386803851,220681882851,126875131360251] | [22,736,36352,2154496,135135232,8604614656] | [25266,456310944,12528361437696,423187405731569664,15246417747904604798976] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| subgroup_A5_A4 | [22,5110,13358878,46798551430,168015797060398,604682878669782550] | [14,566,63974,8982806,1290312134,185757689846] | [59088,7234217808,2873890319731152,1448868571165173465168,749019429250096313193142992] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| subgroup_A5_C5 | [22,5110,13358878,46798551430,168015797060398,604682878669782550] | [25,625,15625,390625,9765625,244140625] | [114000,8269455000,726009054375000,65174153622909375000,5864086755305396484375000] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| subgroup_A5_C3 | [22,5110,13358878,46798551430,168015797060398,604682878669782550] | [9,81,729,6561,59049,531441] | [44208,1078343928,34028496393912,1099588236849881208,35616628819366414821432] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| subgroup_D14_C7 | [28,1576,134488,17882776,3089933848,585288717976] | [49,2401,117649,5764801,282475249,13841287201] | [9996,137490864,1328594156736,12761412133473024,122560914524902296576] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| subgroup_D26_C13 | [88,15556,3313108,1023283636,486175510228,293914304624116] | [169,28561,4826809,815730721,137858491849,23298085122481] | [115596,19539836784,2236590686206656,255519960698108231424,29191624346570622546594816] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| twisted_electric_2_0 | [4,16,64,256,1024,4096] | [1,1,1,1,1,1] | [12,48,192,768,3072] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_2_1 | [4,16,64,256,1024,4096] | [1,1,1,1,1,1] | [12,48,192,768,3072] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_3_0 | [9,81,729,6561,59049,531441] | [1,1,1,1,1,1] | [72,648,5832,52488,472392] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_3_1 | [9,81,729,6561,59049,531441] | [1,1,1,1,1,1] | [72,648,5832,52488,472392] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_3_2 | [9,81,729,6561,59049,531441] | [1,1,1,1,1,1] | [72,648,5832,52488,472392] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_4_0 | [16,256,4096,65536,1048576,16777216] | [1,1,1,1,1,1] | [240,3840,61440,983040,15728640] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_4_1 | [16,256,4096,65536,1048576,16777216] | [1,1,1,1,1,1] | [240,3840,61440,983040,15728640] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_4_2 | [16,256,4096,65536,1048576,16777216] | [1,1,1,1,1,1] | [240,3840,61440,983040,15728640] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_4_3 | [16,256,4096,65536,1048576,16777216] | [1,1,1,1,1,1] | [240,3840,61440,983040,15728640] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_5_0 | [25,625,15625,390625,9765625,244140625] | [1,1,1,1,1,1] | [600,15000,375000,9375000,234375000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_5_1 | [25,625,15625,390625,9765625,244140625] | [1,1,1,1,1,1] | [600,15000,375000,9375000,234375000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_5_2 | [25,625,15625,390625,9765625,244140625] | [1,1,1,1,1,1] | [600,15000,375000,9375000,234375000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_5_3 | [25,625,15625,390625,9765625,244140625] | [1,1,1,1,1,1] | [600,15000,375000,9375000,234375000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_5_4 | [25,625,15625,390625,9765625,244140625] | [1,1,1,1,1,1] | [600,15000,375000,9375000,234375000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_6_0 | [36,1296,46656,1679616,60466176,2176782336] | [1,1,1,1,1,1] | [1260,45360,1632960,58786560,2116316160] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_6_1 | [36,1296,46656,1679616,60466176,2176782336] | [1,1,1,1,1,1] | [1260,45360,1632960,58786560,2116316160] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_6_2 | [36,1296,46656,1679616,60466176,2176782336] | [1,1,1,1,1,1] | [1260,45360,1632960,58786560,2116316160] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_6_3 | [36,1296,46656,1679616,60466176,2176782336] | [1,1,1,1,1,1] | [1260,45360,1632960,58786560,2116316160] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_6_4 | [36,1296,46656,1679616,60466176,2176782336] | [1,1,1,1,1,1] | [1260,45360,1632960,58786560,2116316160] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| twisted_electric_6_5 | [36,1296,46656,1679616,60466176,2176782336] | [1,1,1,1,1,1] | [1260,45360,1632960,58786560,2116316160] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| diagonal_SU(2)_4 | [25,1225,108241,13039321,1769464225,249955002025] | [1,1,1,1,1,1] | [1200,107016,12931080,1756424904,248185537800] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| diagonal_SU(3)_3 | [100,27556,19272100,20853092836,25790857540900,33034460535791716] | [1,1,1,1,1,1] | [27456,19244544,20833820736,25770004448064,33008669678250816] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| diagonal_Fibonacci | [4,25,225,2500,30625,390625] | [1,1,1,1,1,1] | [21,200,2275,28125,360000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| diagonal_Yang-Lee | [4,25,225,2500,30625,390625] | [1,1,1,1,1,1] | [21,200,2275,28125,360000] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| diagonal_Ising_nu1 | [9,100,1296,18496,278784,4326400] | [1,1,1,1,1,1] | [91,1196,17200,260288,4047616] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| diagonal_D(S3) | [64,13456,8690704,9284478736,11464914736144,14682313334995216] | [1,1,1,1,1,1] | [13392,8677248,9275788032,11455630257408,14670848420259072] | True | Lagrangian: every parent spectral base D/d_i² >=1 | 0 |
| product_SU2_D_4_metaplectic_17 | [60,9800,3813768,2413216856,1826943187080,1459482654738200] | [51,2601,132651,6765201,345025251,17596287801] | [343740,8619630768,294314722077888,11527017124717972224,471410951165257929477120] | True | Deligne-product closure from component certificates | 0 |
| product_SU2_E6_SU3_embedding_5 | [231,380952,4481231040,97674349893120,2383268905513267200,59383147005822990385152] | [18,360,7776,176256,4105728,97044480] | [6773976,1610280891648,758725900910714880,419664419896908443811840,243579766298287910519524294656] | True | Deligne-product closure from component certificates | 0 |
| product_metaplectic_9_metaplectic_31 | [152,83636,133246652,410499781796,1647947083141052,7156570538692944356] | [279,77841,21717639,6059221281,1690522737399,471655843734321] | [11502612,8555676182928,8107715121203898432,9291316821306672494539008,11321081345531826221226250724352] | True | Deligne-product closure from component certificates | 0 |
| SU(3)_6/Z3 | [28,3168,1436940,916205013,610933419900,409850585690193] | [6,108,5832,417717,31020408,2313362673] | [15984,136713744,4743073369836,226776222045462996,11300421817863853066044] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| SU(4)_2/Z2 | [10,140,2632,57776,1346080,31997120] | [6,36,216,1296,7776,46656] | [480,64512,9068544,1295253504,186006896640] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| SU(4)_4/Z2 | [35,4680,2361408,1673593344,1240375234560,924547612180480] | [14,592,74880,13124608,2424578048,451512696832] | [44800,1047515136,94326115270656,12221681043366739968,1681592677583799053189120] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU(4)_6/Z2 | [84,83628,848679096,11864708631072,169917133391694304,2438657561677009217728] | [28,9016,25990128,92482501024,331787975008192,1190719668750065536] | [1584240,5478188305152,229877330639398662912,11777793812126916410469225472,606793581340111033802169522233720832] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU(4)_8/Z2 | [165,984539,131643197145,23226343605931235,4166609602947182238705,748422602302881781037855339] | [50,104054,4048619570,181197221549510,8136873513655893986,365436569352968425907414] | [32058040,9711977372897600,70181247703949178787120000,565988263229363679490632344829731840,4567188530565585253081044306509041748610832384] | True | Exact finite prefix plus dominant-positive-tail bound | 2 |
| SU(4)_8/Z4 | [165,984539,131643197145,23226343605931235,4166609602947182238705,748422602302881781037855339] | [16,11938,126123766,1415438436178,15892257444003238,178435790382817095298] | [13782854,1447382721063136,2743061084889676340919200,5528460348491459449002722958530560,11150652394989731743258802631539989122478592] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU(5)_5/Z5 | [126,255016,6595250256,231568371097846,8295998417187565536,297684484163841797923576] | [10,1546,2062386,2958360826,4246815114466,6096479852697706] | [2355364,9670315467600,458072236599985349100,23559128671555094949434052500,1213634579480621917680310803288190000] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| SU(6)_3/Z3 | [56,12672,11495520,14659280208,19549869436800,26230437484172352] | [12,432,46656,6683472,992653056,148055211072] | [127872,4374839808,607113391339008,116109425687277053952,23143263882985171079258112] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| SU(6)_4/Z2 | [126,188163,2864291949,60065087444802,1290308231693178621,27777833788477183120683] | [42,20286,87716682,468192661434,2519514935218458,13563041226856215246] | [5346810,41599992442248,3927669703971600592098,452777960164246280678253447198,52486163356277660793434045095281711048] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU(7)_7/Z7 | [1716,8647984290,7799761249783057906,8169174932058684896591883792,8598059916508324222944602670568230610,9051483934434878702115497064294631806969183040] | [42,21565314,461593495330626,9917099265184552458018,213065370145016514682677908866,4577634209788673902312205130222810594] | [326209261356,164212447180618633619206944,3693487004297459027528749930707916482623484,83527245399338982773837252325265694033672929948506329031108,1889199001640416570186475630032686829447141619572291307998267079971849750300] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU(8)_2/Z2 | [36,2640,390720,75398400,15493350400,3229626880000] | [16,400,14400,640000,31360000,1600000000] | [27840,118272000,835676160000,7551250432000000,76491738316800000000] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| SU(8)_3/Z2 | [120,100672,564940288,4458015367168,36436622194475008,299077092429668810752] | [30,6292,8827192,17414122528,35582638861792,73016868268962112] | [2265120,2665953219072,29513818188706824192,475883852550774025459335168,7981464128819768544021050648690688] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| SU(8)_4/Z2 | [330,3938156,1053145577160,371621497694899760,133331507294309831638560,47899046547384433986422741696] | [100,416216,32388956560,2899155544792160,260379952436988607552,23387940438589979258074496] | [256464320,310783275932723200,8983199706105494884751360000,289785990773434203899203760552822702080,9353602110598318598309978739730517501154984722432] | True | Exact finite prefix plus dominant-positive-tail bound | 2 |
| SU(8)_4/Z4 | [330,3938156,1053145577160,371621497694899760,133331507294309831638560,47899046547384433986422741696] | [32,47752,1008990128,22647014978848,508552238208103616,11419890584500294099072] | [110262832,46316247074020352,351111818865878571637657600,2830571698427627237889394154767646720,22836536104938970610194027789393897722836156416] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| permutation_SU2_1 | [9,100,1296,18496,278784,4326400] | [4,16,64,256,1024,4096] | [256,14336,851968,52428800,3288334336] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| permutation_SU2_2 | [15,400,18432,1079296,67584000,4302438400] | [9,100,1296,18496,278784,4326400] | [2100,1324800,1057849344,949143207936,907055569305600] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| permutation_SU2_3 | [22,1260,187440,37142400,7711507200,1612673920000] | [16,400,14400,640000,31360000,1600000000] | [11360,56832000,414888960000,3770578944000000,38235042611200000000] | True | Exact finite prefix plus dominant-positive-tail bound | 0 |
| permutation_SU2_4 | [30,3360,1389696,769545216,440847943680,253682022727680] | [25,1225,108241,13039321,1769464225,249955002025] | [47250,1338687840,65175651488640,4386675120601543680,338689115087015191296000] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| permutation_SU2_5 | [39,7896,7938784,10631105856,14633626258944,20215467969156096] | [36,3136,614656,177635584,58308726784,19858217537536] | [161952,20042702848,5124262468935680,1979566499775966216192,888140465011117073136353280] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| permutation_SU2_7 | [60,33000,144555552,833716974528,4916177774166528,29077674877695974400] | [64,14400,10969344,13705853184,19462073389056,28499165983641600] | [1248000,1719611596800,7164071119592792064,51154549855204672949059584,425804876061767412181093947801600] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| permutation_SU2_10 | [99,176176,4235252736,132802123939840,4246344538300170240,136161802934268487008256] | [121,81796,314423824,2161017601600,16755645580960000,133318793560599602176] | [13219492,291032801176832,32603695934765880770560,6951239968590010912027049984000,1715361380742302108725443665619331317760] | True | Exact finite prefix plus dominant-positive-tail bound | 2 |
| permutation_SU2_16 | [204,1938000,521282867904,181805350050885888,64558979792537588481024,22987276274625642837764075520] | [289,938961,37934963361,2939641079460849,254285196075505141569,22495357394042002474294161] | [368533956,415946323936389744,5364394760504373930065259072,143549819960960967331518729171483151104,4393046731307120301079432443704603781941464790016] | True | Exact finite prefix plus dominant-positive-tail bound | 2 |
| permutation_SU2_28 | [522,40850560,233125677483840,1721482333144467558400,12933479735787581774174131200,97428978838211270661809181521920000] | [841,20205025,16768574553025,27756377582575230625,50903132852513939320650625,95322455878156490383898250390625] | [23808297910,4025304480810103352000,22396080516613304458411435373560000,271357703095796959007672978216675277255824000000,3726589202020594681279572927596275438790455435134929200000000] | True | Exact finite prefix plus dominant-positive-tail bound | 2 |
| permutation_SU3_1 | [15,315,8883,292491,10221795,364467195] | [9,81,729,6561,59049,531441] | [1620,489888,154944576,49793895936,16089142440960] | True | Every coefficient x_i-y_a is nonnegative | 0 |
| permutation_SU3_2 | [39,4410,1434510,636115275,296669186550,139520803151250] | [36,2025,164025,16402500,1808375625,207594140625] | [79785,2181532500,80809257706875,3715780974386203125,190719234767378629687500] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| permutation_SU3_3 | [85,48031,169748335,843471348511,4342023325846735,22474513657879928191] | [100,27556,19272100,20853092836,25790857540900,33034460535791716] | [2460840,3751926884160,12715686387127415040,68790766120681426925890560,436200581848221526536053546864640] | True | Exact finite prefix plus dominant-positive-tail bound | 1 |
| permutation_SU3_5 | [294,2793168,611908432128,185611699979145216,57754367059442396626944,18054668049452180767635406848] | [441,1774224,63867398400,4414715835715584,338988470992770760704,26450570501992203659771904] | [710165232,907270252629737472,9153134544945962971350171648,192048892464751498393666155382132703232,4592688358662108366203421964825585161299470319616] | True | Exact finite prefix plus dominant-positive-tail bound | 2 |
| permutation_SU3_9 | [1705,1222492651,130356801525157075,18367076895594631113408475,2644058776181577768538591761111715,382341719255951211927139995905437305973291] | [3025,745999969,12822517388268025,431404499160960471003025,15482485955582105149329269557225,559894549014418163543372716532983529089] | [2426110322130,81570736622228956489346400,179275652191232937827450166172638681360000,856290842009615188613992741982707803923338377771315456000,4439206202555581873731851478954936419074626591870172812387659884564899840] | True | Exact finite prefix plus dominant-positive-tail bound | 2 |

## A14 — Cyclic tests detect a gauging anomaly — REFUTED

**GUESS.** If every cyclic restriction of omega in H³(G,U(1)) is trivial, then omega is trivial.
**Smallest case / first cheap test.** G=(Z3)^3, omega(a,b,c)=zeta3^(a1*b2*c3)
**Verdict.** 26 nonzero-generator cyclic tests vanish, but the alternating trilinear invariant is zeta3.
**Literature.** Standard type-III finite-group 3-cocycle; group-cohomological obstruction to a rank-one module
**Limits.** This is an associator/rank-one-module obstruction for a pointed fusion symmetry, not a claim that all 2+1D 0-form anomalies lie in H³.

Full test table (28 rows):

| example | checks | holds | generator | cyclic_obstruction | alternating_obstruction |
| --- | --- | --- | --- | --- | --- |
| full pentagon | 531441 | True | — | — | — |
| — | — | — | [0,0,1] | 0 | — |
| — | — | — | [0,0,2] | 0 | — |
| — | — | — | [0,1,0] | 0 | — |
| — | — | — | [0,1,1] | 0 | — |
| — | — | — | [0,1,2] | 0 | — |
| — | — | — | [0,2,0] | 0 | — |
| — | — | — | [0,2,1] | 0 | — |
| — | — | — | [0,2,2] | 0 | — |
| — | — | — | [1,0,0] | 0 | — |
| — | — | — | [1,0,1] | 0 | — |
| — | — | — | [1,0,2] | 0 | — |
| — | — | — | [1,1,0] | 0 | — |
| — | — | — | [1,1,1] | 0 | — |
| — | — | — | [1,1,2] | 0 | — |
| — | — | — | [1,2,0] | 0 | — |
| — | — | — | [1,2,1] | 0 | — |
| — | — | — | [1,2,2] | 0 | — |
| — | — | — | [2,0,0] | 0 | — |
| — | — | — | [2,0,1] | 0 | — |
| — | — | — | [2,0,2] | 0 | — |
| — | — | — | [2,1,0] | 0 | — |
| — | — | — | [2,1,1] | 0 | — |
| — | — | — | [2,1,2] | 0 | — |
| — | — | — | [2,2,0] | 0 | — |
| — | — | — | [2,2,1] | 0 | — |
| — | — | — | [2,2,2] | 0 | — |
| — | — | — | — | — | 1 |

## A15 — Boson implies condensability — REFUTED

**GUESS.** Every nontrivial twist-one simple is a summand of some nontrivial connected étale algebra.
**Smallest case / first cheap test.** SU(2)_13 simple 10
**Verdict.** theta_10=exp(2*pi*i*120/60)=1, but ADE permits no nontrivial connected étale algebra at level 13.
**Literature.** Kirillov–Ostrik ADE classification
**Limits.** 

Full test table (1 rows):

| category | label | twist | dimension | cyclotomic_order | obstruction | limitation |
| --- | --- | --- | --- | --- | --- | --- |
| SU(2)_13 | 10 | 1 | -2*z**14 - z**12 + z**8 + 2*z**6 + 2*z**4 + z**2 - 1 | 60 | ADE: at level 13 only the trivial connected étale algebra exists. | The no-algebra statement uses the known ADE classification, not a pentagon search. |

## A16 — Ring-level gaugeability — REFUTED

**GUESS.** The based fusion ring determines whether a pointed fusion category has a rank-one module/fibre functor.
**Smallest case / first cheap test.** Vec_C2 and Vec_C2^omega1
**Verdict.** Identical N; nontrivial cyclic cocycle obstruction forbids the second fibre functor.
**Literature.** Module categories over Vec_G^omega are controlled by subgroups with trivial restricted cocycle
**Limits.** All 115 canon rings are independently checked; none is counted as an F/R example.

Full test table (135 rows):

| group | p | fusion_ring | obstruction | rank_one_module_exists | example | rank | pointed | closed_supports | test_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C2 | 0 | Cyclic group ring, independent of p | 0 | True | — | — | — | — | — |
| C2 | 1 | Cyclic group ring, independent of p | 1 | False | — | — | — | — | — |
| C3 | 0 | Cyclic group ring, independent of p | 0 | True | — | — | — | — | — |
| C3 | 1 | Cyclic group ring, independent of p | 1 | False | — | — | — | — | — |
| C3 | 2 | Cyclic group ring, independent of p | 2 | False | — | — | — | — | — |
| C4 | 0 | Cyclic group ring, independent of p | 0 | True | — | — | — | — | — |
| C4 | 1 | Cyclic group ring, independent of p | 1 | False | — | — | — | — | — |
| C4 | 2 | Cyclic group ring, independent of p | 2 | False | — | — | — | — | — |
| C4 | 3 | Cyclic group ring, independent of p | 3 | False | — | — | — | — | — |
| C5 | 0 | Cyclic group ring, independent of p | 0 | True | — | — | — | — | — |
| C5 | 1 | Cyclic group ring, independent of p | 1 | False | — | — | — | — | — |
| C5 | 2 | Cyclic group ring, independent of p | 2 | False | — | — | — | — | — |
| C5 | 3 | Cyclic group ring, independent of p | 3 | False | — | — | — | — | — |
| C5 | 4 | Cyclic group ring, independent of p | 4 | False | — | — | — | — | — |
| C6 | 0 | Cyclic group ring, independent of p | 0 | True | — | — | — | — | — |
| C6 | 1 | Cyclic group ring, independent of p | 1 | False | — | — | — | — | — |
| C6 | 2 | Cyclic group ring, independent of p | 2 | False | — | — | — | — | — |
| C6 | 3 | Cyclic group ring, independent of p | 3 | False | — | — | — | — | — |
| C6 | 4 | Cyclic group ring, independent of p | 4 | False | — | — | — | — | — |
| C6 | 5 | Cyclic group ring, independent of p | 5 | False | — | — | — | — | — |
| — | — | — | — | — | R1.1 | 1 | True | [[1]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R2.1 | 2 | True | [[1],[1,2]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R2.2 | 2 | False | [[1],[1,2]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R3.1 | 3 | False | [[1],[1,2],[1,2,3]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R3.2 | 3 | False | [[1],[1,2],[1,2,3]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R3.3 | 3 | False | [[1],[1,2,3]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R3.4 | 3 | True | [[1],[1,2,3]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.1 | 4 | True | [[1],[1,2],[1,3],[1,4],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.2 | 4 | False | [[1],[1,2],[1,4],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.3 | 4 | False | [[1],[1,2],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.4 | 4 | False | [[1],[1,2],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.5 | 4 | False | [[1],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.6 | 4 | False | [[1],[1,2],[1,3],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.7 | 4 | True | [[1],[1,2],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.8 | 4 | False | [[1],[1,2],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.9 | 4 | False | [[1],[1,3,4],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R4.10 | 4 | False | [[1],[1,3,4],[1,2,3,4]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.1 | 5 | False | [[1],[1,2],[1,3],[1,5],[1,2,3,5],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.2 | 5 | False | [[1],[1,2],[1,3],[1,5],[1,2,3,5],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.3 | 5 | False | [[1],[1,2],[1,2,4],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.4 | 5 | False | [[1],[1,2],[1,2,4],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.5 | 5 | False | [[1],[1,2],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.6 | 5 | False | [[1],[1,2],[1,2,4],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.7 | 5 | False | [[1],[1,2],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.8 | 5 | False | [[1],[1,2],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.9 | 5 | False | [[1],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.10 | 5 | False | [[1],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.11 | 5 | False | [[1],[1,2],[1,2,4,5],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.12 | 5 | False | [[1],[1,2],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.13 | 5 | False | [[1],[1,2],[1,2,3],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.14 | 5 | False | [[1],[1,2],[1,2,3],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.15 | 5 | False | [[1],[1,2],[1,2,4,5],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R5.16 | 5 | True | [[1],[1,2,3,4,5]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.1 | 6 | False | [[1],[1,2],[1,3],[1,6],[1,2,3,6],[1,4,6],[1,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.2 | 6 | False | [[1],[1,2],[1,3],[1,6],[1,2,3,6],[1,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.3 | 6 | False | [[1],[1,2],[1,3],[1,6],[1,2,3,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.4 | 6 | False | [[1],[1,2],[1,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.5 | 6 | False | [[1],[1,2],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.6 | 6 | False | [[1],[1,2],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.7 | 6 | False | [[1],[1,2],[1,2,4],[1,6],[1,2,3,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.8 | 6 | False | [[1],[1,2],[1,2,4],[1,6],[1,2,3,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.9 | 6 | False | [[1],[1,2],[1,2,4,5],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.10 | 6 | False | [[1],[1,2],[1,2,4,5],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.11 | 6 | False | [[1],[1,2],[1,2,4,5],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.12 | 6 | False | [[1],[1,2],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.13 | 6 | False | [[1],[1,2],[1,2,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.14 | 6 | False | [[1],[1,2],[1,2,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.15 | 6 | False | [[1],[1,2],[1,2,3],[1,2,4],[1,2,5],[1,2,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.16 | 6 | False | [[1],[1,2],[1,2,3],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.17 | 6 | False | [[1],[1,3],[1,2,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.18 | 6 | False | [[1],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.19 | 6 | False | [[1],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.20 | 6 | False | [[1],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.21 | 6 | True | [[1],[1,2],[1,3],[1,4],[1,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.22 | 6 | False | [[1],[1,2],[1,3],[1,4],[1,2,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.23 | 6 | False | [[1],[1,2],[1,3],[1,4],[1,2,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.24 | 6 | False | [[1],[1,2],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.25 | 6 | False | [[1],[1,2],[1,2,3],[1,2,4],[1,2,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.26 | 6 | False | [[1],[1,2],[1,2,4],[1,2,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.27 | 6 | False | [[1],[1,2],[1,2,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.28 | 6 | False | [[1],[1,2],[1,2,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.29 | 6 | False | [[1],[1,2],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.30 | 6 | False | [[1],[1,2],[1,2,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.31 | 6 | False | [[1],[1,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.32 | 6 | True | [[1],[1,2],[1,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.33 | 6 | False | [[1],[1,2],[1,2,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.34 | 6 | False | [[1],[1,2],[1,2,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.35 | 6 | False | [[1],[1,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.36 | 6 | False | [[1],[1,3,4,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.37 | 6 | False | [[1],[1,2],[1,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.38 | 6 | False | [[1],[1,3,4],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R6.39 | 6 | False | [[1],[1,3,4,5,6],[1,2,3,4,5,6]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.1 | 7 | False | [[1],[1,2],[1,3],[1,7],[1,2,3,7],[1,2,3,5,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.2 | 7 | False | [[1],[1,2],[1,3],[1,7],[1,2,3,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.3 | 7 | False | [[1],[1,2],[1,3],[1,7],[1,2,3,7],[1,2,3,5,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.4 | 7 | False | [[1],[1,2],[1,3],[1,7],[1,2,3,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.5 | 7 | False | [[1],[1,2],[1,3],[1,7],[1,2,3,7],[1,2,3,5,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.6 | 7 | False | [[1],[1,2],[1,2,4,6],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.7 | 7 | False | [[1],[1,2],[1,2,4,6],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.8 | 7 | False | [[1],[1,2],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.9 | 7 | False | [[1],[1,2],[1,2,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.10 | 7 | False | [[1],[1,2],[1,2,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.11 | 7 | False | [[1],[1,2],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.12 | 7 | False | [[1],[1,2],[1,2,4,5,6],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.13 | 7 | False | [[1],[1,2],[1,2,4,5,6],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.14 | 7 | False | [[1],[1,2],[1,2,4,5,6],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.15 | 7 | False | [[1],[1,2],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.16 | 7 | False | [[1],[1,2],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.17 | 7 | False | [[1],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.18 | 7 | False | [[1],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.19 | 7 | False | [[1],[1,2],[1,3],[1,4],[1,6,7],[1,2,3,4,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.20 | 7 | False | [[1],[1,2],[1,3],[1,4],[1,6,7],[1,2,3,4,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.21 | 7 | False | [[1],[1,2],[1,3],[1,5],[1,2,3,5],[1,2,3,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.22 | 7 | False | [[1],[1,2],[1,3],[1,5],[1,2,3,5],[1,2,3,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.23 | 7 | False | [[1],[1,2],[1,3],[1,5],[1,2,3,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.24 | 7 | False | [[1],[1,2],[1,2,3,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.25 | 7 | False | [[1],[1,2],[1,2,4],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.26 | 7 | False | [[1],[1,2],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.27 | 7 | False | [[1],[1,2],[1,2,6,7],[1,2,3,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.28 | 7 | False | [[1],[1,2],[1,2,6,7],[1,2,3,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.29 | 7 | False | [[1],[1,2],[1,2,6,7],[1,2,3,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.30 | 7 | False | [[1],[1,2],[1,2,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.31 | 7 | False | [[1],[1,2],[1,2,3,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.32 | 7 | False | [[1],[1,2],[1,2,3,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.33 | 7 | False | [[1],[1,2],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.34 | 7 | False | [[1],[1,2],[1,2,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.35 | 7 | False | [[1],[1,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.36 | 7 | False | [[1],[1,2],[1,6,7],[1,2,4,5,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.37 | 7 | False | [[1],[1,2],[1,6,7],[1,2,4,5,6,7],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.38 | 7 | False | [[1],[1,2],[1,2,4,5],[1,2,3,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.39 | 7 | False | [[1],[1,2],[1,2,4,5],[1,2,3,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.40 | 7 | False | [[1],[1,2],[1,2,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.41 | 7 | False | [[1],[1,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.42 | 7 | False | [[1],[1,4,5],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |
| — | — | — | — | — | R7.43 | 7 | True | [[1],[1,2,3,4,5,6,7]] | N-only: associator obstruction unavailable |

## A17 — Minimal-extension dimension — KNOWN

**GUESS.** A minimal modular extension of a slightly degenerate category has twice its FP dimension.
**Smallest case / first cheap test.** sVec -> Ising
**Verdict.** This is the defining minimality equality, via the Müger centralizer dimension formula.
**Literature.** Müger centralizer formula; minimal nondegenerate extension literature
**Limits.** No new assertion about the existence or count of all minimal extensions is made.

Full test table (3 rows):

| base | base_dimension | extension | dimension | ratio | evidence |
| --- | --- | --- | --- | --- | --- |
| sVec | 2 | Ising_nu1 | 4 | 2 | Known realized minimal extension |
| sVec | 2 | toric code | 4 | 2 | Known realized minimal extension |
| sVec | 2 | Z4 q(a)=exp(pi*i*a*a/4) | 4 | 2 | Known realized minimal extension |

## A18 — Galois keeps physical dimensions — REFUTED

**GUESS.** A Galois conjugate has the same positive categorical simple dimensions.
**Smallest case / first cheap test.** Fibonacci -> Yang–Lee
**Verdict.** The nontrivial categorical dimension becomes (1-sqrt(5))/2; FP dimension stays (1+sqrt(5))/2.
**Literature.** Exact cyclotomic Galois substitution z -> z³
**Limits.** Galois transport preserves algebraic equations, not unitarity or the positive categorical dimension character.

Full test table (2 rows):

| example | FP_dimensions | categorical_dimensions | gsd |
| --- | --- | --- | --- |
| Fibonacci | ["1","-z**6 + z**4 + 1"] | ["1","-z**6 + z**4 + 1"] | [2,5,15,50,175,625] |
| Yang-Lee | ["1","(1+sqrt(5))/2"] | ["1","z**6 - z**4"] | [2,5,15,50,175,625] |

## A19 — Weakly integral condensation endpoint — SURVIVES

**GUESS.** Every unitary weakly integral modular category admits a connected étale A with local category pointed or pointed tensor one Ising category.
**Smallest case / first cheap test.** Integral case: rule out a nonpointed completely anisotropic integral modular category. No smallest unresolved numerical dimension established.
**Verdict.** Known for weakly group-theoretical categories; universal weakly-integral extension would settle the corresponding Witt-core question.
**Literature.** Natale, arXiv:1301.6078, Theorem 6.2 and proof; ENO weakly-integral/weakly-group-theoretical question
**Limits.** This is a conjectural extension of a published theorem and a familiar consequence of ENO’s question. No claim of novelty; every tested example lies in the known range.

Full test table (74 rows):

| example | FPdim | rank | endpoint | witness | status |
| --- | --- | --- | --- | --- | --- |
| SU(2)_1 | 2 | 2 | pointed | A=1 (rank/dimension 1,2 or3 in this selected WZW set) | known weakly group-theoretical case; does not probe the open gap |
| SO(3)_1 | 1 | 1 | Vec | A=1 | known weakly group-theoretical case; does not probe the open gap |
| SU(2)_2 | 4 | 3 | Ising | A=1 | known weakly group-theoretical case; does not probe the open gap |
| SU(2)_4 | 12 | 5 | pointed Z3 | ADE D4 | known weakly group-theoretical case; does not probe the open gap |
| SU(3)_1 | 3 | 3 | pointed | A=1 (rank/dimension 1,2 or3 in this selected WZW set) | known weakly group-theoretical case; does not probe the open gap |
| SU(3)_3 | 36 | 10 | pointed (Z2)^2 | Z3 simple-current algebra | known weakly group-theoretical case; does not probe the open gap |
| Ising_nu1 | 4 | 3 | Ising_nu1 | A=1 | known weakly group-theoretical case; does not probe the open gap |
| Ising_nu3 | 4 | 3 | Ising_nu3 | A=1 | known weakly group-theoretical case; does not probe the open gap |
| Ising_nu5 | 4 | 3 | Ising_nu5 | A=1 | known weakly group-theoretical case; does not probe the open gap |
| Ising_nu7 | 4 | 3 | Ising_nu7 | A=1 | known weakly group-theoretical case; does not probe the open gap |
| Ising_nu9 | 4 | 3 | Ising_nu9 | A=1 | known weakly group-theoretical case; does not probe the open gap |
| Ising_nu11 | 4 | 3 | Ising_nu11 | A=1 | known weakly group-theoretical case; does not probe the open gap |
| Ising_nu13 | 4 | 3 | Ising_nu13 | A=1 | known weakly group-theoretical case; does not probe the open gap |
| Ising_nu15 | 4 | 3 | Ising_nu15 | A=1 | known weakly group-theoretical case; does not probe the open gap |
| SO(3)_2 | 12 | 5 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(5)_2 | 20 | 6 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(7)_2 | 28 | 7 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(9)_2 | 36 | 8 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(11)_2 | 44 | 9 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(13)_2 | 52 | 10 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(15)_2 | 60 | 11 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(17)_2 | 68 | 12 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(19)_2 | 76 | 13 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(21)_2 | 84 | 14 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(23)_2 | 92 | 15 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(25)_2 | 100 | 16 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(27)_2 | 108 | 17 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(29)_2 | 116 | 18 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(31)_2 | 124 | 19 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(49)_2 | 196 | 28 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(81)_2 | 324 | 44 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(101)_2 | 404 | 54 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| SO(257)_2 | 1028 | 132 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap |
| D(S3) | 36 | 8 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(A4) | 144 | 14 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(S4) | 576 | 21 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(A5) | 3600 | 22 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(D8) | 64 | 22 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(Q8) | 64 | 22 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C2) | 4 | 4 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C3) | 9 | 9 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C4) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C5) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C6) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C7) | 49 | 49 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C8) | 64 | 64 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C9) | 81 | 81 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C11) | 121 | 121 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(C13) | 169 | 169 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(D10) | 100 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(D14) | 196 | 28 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(D18) | 324 | 44 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(D22) | 484 | 64 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| D(D26) | 676 | 88 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C2,0) | 4 | 4 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C2,1) | 4 | 4 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C3,0) | 9 | 9 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C3,1) | 9 | 9 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C3,2) | 9 | 9 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C4,0) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C4,1) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C4,2) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C4,3) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C5,0) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C5,1) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C5,2) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C5,3) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C5,4) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C6,0) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C6,1) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C6,2) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C6,3) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C6,4) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |
| Domega(C6,5) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap |

## A20 — Uniform sixteen-copy cancellation — SURVIVES

**GUESS.** For every unitary weakly integral modular C, C^tensor16 admits a Lagrangian algebra.
**Smallest case / first cheap test.** Ising requires 16 copies by its central charge
**Verdict.** Follows from A19 plus exponent 8 of pointed Witt classes and order 16 of Ising.
**Literature.** Natale 6.2; DMNO/DNO pointed and Ising Witt classes
**Limits.** Already known on every tested weakly group-theoretical example; weaker than A19 and not an independent flagship. Do not confuse exponent 16 of this subgroup with exponent 32 of general Witt torsion.

Full test table (74 rows):

| example | FPdim | rank | endpoint | witness | status | stack_power | certificate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SU(2)_1 | 2 | 2 | pointed | A=1 (rank/dimension 1,2 or3 in this selected WZW set) | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(3)_1 | 1 | 1 | Vec | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SU(2)_2 | 4 | 3 | Ising | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SU(2)_4 | 12 | 5 | pointed Z3 | ADE D4 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SU(3)_1 | 3 | 3 | pointed | A=1 (rank/dimension 1,2 or3 in this selected WZW set) | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SU(3)_3 | 36 | 10 | pointed (Z2)^2 | Z3 simple-current algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Ising_nu1 | 4 | 3 | Ising_nu1 | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Ising_nu3 | 4 | 3 | Ising_nu3 | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Ising_nu5 | 4 | 3 | Ising_nu5 | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Ising_nu7 | 4 | 3 | Ising_nu7 | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Ising_nu9 | 4 | 3 | Ising_nu9 | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Ising_nu11 | 4 | 3 | Ising_nu11 | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Ising_nu13 | 4 | 3 | Ising_nu13 | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Ising_nu15 | 4 | 3 | Ising_nu15 | A=1 | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(3)_2 | 12 | 5 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(5)_2 | 20 | 6 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(7)_2 | 28 | 7 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(9)_2 | 36 | 8 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(11)_2 | 44 | 9 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(13)_2 | 52 | 10 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(15)_2 | 60 | 11 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(17)_2 | 68 | 12 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(19)_2 | 76 | 13 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(21)_2 | 84 | 14 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(23)_2 | 92 | 15 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(25)_2 | 100 | 16 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(27)_2 | 108 | 17 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(29)_2 | 116 | 18 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(31)_2 | 124 | 19 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(49)_2 | 196 | 28 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(81)_2 | 324 | 44 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(101)_2 | 404 | 54 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| SO(257)_2 | 1028 | 132 | pointed cyclic | Recorded Z2 electric algebra | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(S3) | 36 | 8 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(A4) | 144 | 14 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(S4) | 576 | 21 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(A5) | 3600 | 22 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(D8) | 64 | 22 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(Q8) | 64 | 22 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C2) | 4 | 4 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C3) | 9 | 9 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C4) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C5) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C6) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C7) | 49 | 49 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C8) | 64 | 64 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C9) | 81 | 81 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C11) | 121 | 121 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(C13) | 169 | 169 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(D10) | 100 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(D14) | 196 | 28 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(D18) | 324 | 44 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(D22) | 484 | 64 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| D(D26) | 676 | 88 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C2,0) | 4 | 4 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C2,1) | 4 | 4 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C3,0) | 9 | 9 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C3,1) | 9 | 9 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C3,2) | 9 | 9 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C4,0) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C4,1) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C4,2) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C4,3) | 16 | 16 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C5,0) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C5,1) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C5,2) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C5,3) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C5,4) | 25 | 25 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C6,0) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C6,1) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C6,2) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C6,3) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C6,4) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
| Domega(C6,5) | 36 | 36 | Vec | Recorded canonical Lagrangian | known weakly group-theoretical case; does not probe the open gap | 16 | Known Witt-group theorem, not a constructed 16-fold algebra |
