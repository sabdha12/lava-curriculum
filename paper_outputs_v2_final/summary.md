# Results summary (results_v2)

Budget 2,000,000 steps. Seeds per regime: Direct 10, Progressive-Fixed 10, Progressive-Threshold 10, Mixed-Tasks 10, Teacher-Student (auto) 10, Fixed, reverse order 10, Fixed, random order 10, Threshold, random order 10, Warm-start only (M1,0 then target) 10. Mean [95% CI], percentile bootstrap over seeds only.


## Final success, greedy evaluation

| Regime | SR_final (target, Xi_train) | SR_gen (target, Xi_test) | R_1 | R_2 | R_3 |
|---|---|---|---|---|---|
| Direct | 0.78 [0.75, 0.79] | 0.69 [0.68, 0.70] | 0.90 [0.86, 0.94] | 0.73 [0.69, 0.76] | 0.94 [0.91, 0.96] |
| Progressive-Fixed | 0.77 [0.74, 0.80] | 0.71 [0.68, 0.74] | 0.86 [0.81, 0.90] | 0.72 [0.68, 0.76] | 0.90 [0.86, 0.93] |
| Progressive-Threshold | 0.82 [0.79, 0.85] | 0.73 [0.70, 0.75] | 0.90 [0.87, 0.93] | 0.67 [0.64, 0.70] | 0.95 [0.93, 0.96] |
| Mixed-Tasks | 0.76 [0.72, 0.80] | 0.70 [0.67, 0.72] | 0.96 [0.95, 0.98] | 0.80 [0.77, 0.82] | 0.96 [0.95, 0.97] |
| Teacher-Student (auto) | 0.73 [0.69, 0.75] | 0.70 [0.68, 0.72] | 0.96 [0.93, 0.98] | 0.83 [0.80, 0.85] | 0.95 [0.91, 0.97] |
| Fixed, reverse order | 0.74 [0.72, 0.77] | 0.64 [0.61, 0.66] | 0.90 [0.86, 0.94] | 0.74 [0.70, 0.77] | 0.91 [0.89, 0.93] |
| Fixed, random order | 0.76 [0.72, 0.80] | 0.66 [0.63, 0.69] | 0.95 [0.93, 0.97] | 0.80 [0.77, 0.82] | 0.89 [0.84, 0.94] |
| Threshold, random order | 0.82 [0.78, 0.84] | 0.70 [0.67, 0.73] | 0.83 [0.80, 0.87] | 0.70 [0.67, 0.73] | 0.93 [0.91, 0.95] |
| Warm-start only (M1,0 then target) | 0.78 [0.74, 0.80] | 0.70 [0.67, 0.72] | 0.90 [0.85, 0.94] | 0.71 [0.67, 0.74] | 0.91 [0.88, 0.93] |

## Final success, stochastic evaluation

| Regime | SR_final (target, Xi_train) | SR_gen (target, Xi_test) | R_1 | R_2 | R_3 |
|---|---|---|---|---|---|
| Direct | 0.95 [0.94, 0.95] | 0.89 [0.88, 0.90] | 1.00 [1.00, 1.00] | 0.96 [0.95, 0.96] | 0.99 [0.98, 1.00] |
| Progressive-Fixed | 0.94 [0.94, 0.95] | 0.90 [0.88, 0.91] | 1.00 [0.99, 1.00] | 0.95 [0.94, 0.96] | 0.99 [0.99, 1.00] |
| Progressive-Threshold | 0.96 [0.95, 0.96] | 0.90 [0.90, 0.91] | 1.00 [1.00, 1.00] | 0.94 [0.93, 0.95] | 1.00 [0.99, 1.00] |
| Mixed-Tasks | 0.93 [0.92, 0.94] | 0.90 [0.88, 0.91] | 1.00 [1.00, 1.00] | 0.97 [0.96, 0.98] | 0.99 [0.99, 1.00] |
| Teacher-Student (auto) | 0.91 [0.90, 0.92] | 0.90 [0.89, 0.91] | 1.00 [1.00, 1.00] | 0.98 [0.97, 0.99] | 0.99 [0.99, 1.00] |
| Fixed, reverse order | 0.92 [0.91, 0.93] | 0.86 [0.84, 0.87] | 1.00 [0.99, 1.00] | 0.95 [0.93, 0.97] | 0.99 [0.99, 1.00] |
| Fixed, random order | 0.94 [0.93, 0.95] | 0.89 [0.87, 0.90] | 1.00 [1.00, 1.00] | 0.97 [0.96, 0.98] | 0.98 [0.97, 0.99] |
| Threshold, random order | 0.94 [0.93, 0.95] | 0.89 [0.88, 0.90] | 1.00 [1.00, 1.00] | 0.94 [0.92, 0.95] | 0.99 [0.99, 1.00] |
| Warm-start only (M1,0 then target) | 0.93 [0.92, 0.93] | 0.88 [0.86, 0.89] | 1.00 [1.00, 1.00] | 0.95 [0.93, 0.96] | 0.99 [0.99, 1.00] |

## Difference from Direct (greedy), mean [95% CI]

| Regime | dSR_final | dSR_gen | dSR_final (stoch.) |
|---|---|---|---|
| Progressive-Fixed | -0.01 [-0.04, 0.03] | 0.02 [-0.01, 0.05] | -0.00 [-0.01, 0.01] |
| Progressive-Threshold | 0.05 [0.01, 0.08] | 0.04 [0.01, 0.07] | 0.01 [-0.00, 0.02] |
| Mixed-Tasks | -0.01 [-0.06, 0.03] | 0.01 [-0.02, 0.03] | -0.01 [-0.02, -0.00] |
| Teacher-Student (auto) | -0.05 [-0.09, -0.01] | 0.02 [-0.01, 0.04] | -0.03 [-0.04, -0.02] |
| Fixed, reverse order | -0.03 [-0.06, 0.00] | -0.05 [-0.08, -0.02] | -0.03 [-0.04, -0.02] |
| Fixed, random order | -0.01 [-0.06, 0.03] | -0.03 [-0.06, 0.01] | -0.00 [-0.02, 0.00] |
| Threshold, random order | 0.04 [0.00, 0.08] | 0.02 [-0.02, 0.04] | -0.01 [-0.02, 0.00] |
| Warm-start only (M1,0 then target) | 0.00 [-0.04, 0.04] | 0.01 [-0.02, 0.04] | -0.02 [-0.02, -0.01] |

## T_strong on the target (greedy evaluation, all steps counted, M steps)

Reached = seeds whose evaluated target success ever hit tau* within the budget. Median over all seeds (">B" when half or more never reach it). Restricted mean: censored runs set to B, so it is a lower bound.

| Regime | tau*=0.6: reached / median / restricted mean | tau*=0.7: reached / median / restricted mean | tau*=0.8: reached / median / restricted mean |
|---|---|---|---|
| Direct | 10/10 / 0.90 / 0.89 [0.82, 0.95] | 10/10 / 1.18 / 1.22 [1.13, 1.32] | 10/10 / 1.70 / 1.70 [1.61, 1.79] |
| Progressive-Fixed | 10/10 / 1.05 / 1.06 [1.01, 1.12] | 10/10 / 1.35 / 1.38 [1.30, 1.47] | 10/10 / 1.80 / 1.74 [1.64, 1.83] |
| Progressive-Threshold | 10/10 / 0.45 / 0.48 [0.45, 0.52] | 10/10 / 0.75 / 0.76 [0.71, 0.82] | 10/10 / 1.45 / 1.44 [1.36, 1.50] |
| Mixed-Tasks | 10/10 / 0.68 / 0.66 [0.62, 0.70] | 10/10 / 1.03 / 1.02 [0.90, 1.14] | 10/10 / 1.68 / 1.68 [1.55, 1.80] |
| Teacher-Student (auto) | 10/10 / 0.45 / 0.51 [0.45, 0.58] | 10/10 / 1.08 / 1.04 [0.96, 1.10] | 3/10 / >2 / 1.98 [1.95, 2.00] |
| Fixed, reverse order | 10/10 / 1.40 / 1.41 [1.36, 1.47] | 10/10 / 1.60 / 1.60 [1.51, 1.68] | 5/10 / >2 / 1.93 [1.89, 1.98] |
| Fixed, random order | 10/10 / 1.18 / 1.16 [1.13, 1.20] | 10/10 / 1.40 / 1.42 [1.37, 1.48] | 8/10 / 1.88 / 1.87 [1.78, 1.93] |
| Threshold, random order | 10/10 / 0.55 / 0.60 [0.50, 0.72] | 10/10 / 0.93 / 0.90 [0.78, 1.04] | 9/10 / 1.55 / 1.60 [1.47, 1.73] |
| Warm-start only (M1,0 then target) | 10/10 / 0.93 / 0.95 [0.88, 1.02] | 10/10 / 1.13 / 1.14 [1.04, 1.24] | 10/10 / 1.65 / 1.60 [1.50, 1.70] |

## T_strong on the target (stochastic evaluation, all steps counted, M steps)

Reached = seeds whose evaluated target success ever hit tau* within the budget. Median over all seeds (">B" when half or more never reach it). Restricted mean: censored runs set to B, so it is a lower bound.

| Regime | tau*=0.6: reached / median / restricted mean | tau*=0.7: reached / median / restricted mean | tau*=0.8: reached / median / restricted mean |
|---|---|---|---|
| Direct | 10/10 / 0.50 / 0.56 [0.50, 0.63] | 10/10 / 0.58 / 0.60 [0.54, 0.66] | 10/10 / 0.63 / 0.65 [0.59, 0.73] |
| Progressive-Fixed | 10/10 / 0.75 / 0.79 [0.75, 0.85] | 10/10 / 0.80 / 0.82 [0.78, 0.87] | 10/10 / 0.88 / 0.89 [0.86, 0.94] |
| Progressive-Threshold | 10/10 / 0.20 / 0.20 [0.19, 0.20] | 10/10 / 0.25 / 0.23 [0.22, 0.25] | 10/10 / 0.25 / 0.28 [0.26, 0.30] |
| Mixed-Tasks | 10/10 / 0.35 / 0.35 [0.33, 0.38] | 10/10 / 0.40 / 0.39 [0.37, 0.42] | 10/10 / 0.43 / 0.45 [0.42, 0.48] |
| Teacher-Student (auto) | 10/10 / 0.20 / 0.20 [0.20, 0.20] | 10/10 / 0.25 / 0.24 [0.22, 0.25] | 10/10 / 0.30 / 0.30 [0.29, 0.32] |
| Fixed, reverse order | 10/10 / 0.35 / 0.55 [0.35, 0.83] | 10/10 / 0.40 / 0.74 [0.47, 1.02] | 10/10 / 1.30 / 1.30 [1.26, 1.34] |
| Fixed, random order | 10/10 / 0.58 / 0.60 [0.47, 0.72] | 10/10 / 0.80 / 0.75 [0.60, 0.90] | 10/10 / 1.05 / 0.97 [0.83, 1.06] |
| Threshold, random order | 10/10 / 0.25 / 0.30 [0.23, 0.42] | 10/10 / 0.30 / 0.35 [0.28, 0.46] | 10/10 / 0.30 / 0.38 [0.31, 0.49] |
| Warm-start only (M1,0 then target) | 10/10 / 0.65 / 0.67 [0.60, 0.74] | 10/10 / 0.70 / 0.72 [0.65, 0.79] | 10/10 / 0.75 / 0.77 [0.68, 0.86] |

## Forgetting (sequential regimes): F_bar = mean_j (SR_done_j - R_j), greedy

| Regime | F_1 | F_2 | F_3 | F_bar |
|---|---|---|---|---|
| Progressive-Fixed | 0.14 [0.09, 0.19] | 0.23 [0.18, 0.27] | -0.20 [-0.40, -0.05] | 0.05 [-0.02, 0.12] |
| Progressive-Threshold | -0.55 [-0.62, -0.48] | -0.29 [-0.32, -0.27] | -0.92 [-0.94, -0.90] | -0.59 [-0.61, -0.56] |
| Fixed, reverse order | 0.10 [0.06, 0.14] | 0.17 [0.12, 0.22] | -0.77 [-0.84, -0.68] | -0.16 [-0.20, -0.13] |
| Fixed, random order | 0.04 [0.02, 0.06] | 0.14 [0.12, 0.16] | -0.56 [-0.82, -0.28] | -0.12 [-0.21, -0.03] |
| Threshold, random order | -0.22 [-0.43, -0.05] | -0.29 [-0.33, -0.25] | -0.83 [-0.90, -0.74] | -0.45 [-0.53, -0.37] |

SR_done at the moment each stage was left (greedy), mean over seeds:
- Progressive-Fixed: stage 1: 1.00, stage 2: 0.95, stage 3: 0.70
- Progressive-Threshold: stage 1: 0.35, stage 2: 0.38, stage 3: 0.03
- Fixed, reverse order: stage 1: 1.00, stage 2: 0.91, stage 3: 0.14
- Fixed, random order: stage 1: 1.00, stage 2: 0.94, stage 3: 0.34
- Threshold, random order: stage 1: 0.61, stage 2: 0.41, stage 3: 0.10

## Where the steps went (thousands): stages 1-3 / stage-4 tasks before the target / target

- Direct: stages 1-3 0-0 (mean 0); stage-4 pre-target 0-0 (mean 0); all pre-target 0-0; target 2000-2000 (share 1.00)
- Progressive-Fixed: stages 1-3 805-805 (mean 805); stage-4 pre-target 201-201 (mean 201); all pre-target 1006-1006; target 994-994 (share 0.50)
- Progressive-Threshold: stages 1-3 58-80 (mean 69); stage-4 pre-target 50-94 (mean 70); all pre-target 121-160; target 1841-1879 (share 0.93)
- Mixed-Tasks: stages 1-3 355-388 (mean 362); stage-4 pre-target 213-227 (mean 222); all pre-target 567-609; target 1391-1433 (share 0.71)
- Teacher-Student (auto): stages 1-3 305-362 (mean 335); stage-4 pre-target 958-1068 (mean 1009); all pre-target 1275-1396; target 604-725 (share 0.33)
- Fixed, reverse order: stages 1-3 805-805 (mean 805); stage-4 pre-target 201-201 (mean 201); all pre-target 1006-1006; target 994-994 (share 0.50)
- Fixed, random order: stages 1-3 805-805 (mean 805); stage-4 pre-target 201-201 (mean 201); all pre-target 1006-1006; target 994-994 (share 0.50)
- Threshold, random order: stages 1-3 16-172 (mean 96); stage-4 pre-target 32-729 (mean 149); all pre-target 137-745; target 1255-1863 (share 0.88)
- Warm-start only (M1,0 then target): stages 1-3 137-137 (mean 137); stage-4 pre-target 0-0 (mean 0); all pre-target 137-137; target 1863-1863 (share 0.93)

Progressive-Threshold per seed (k steps: stage 1, 2, 3, stage-4 pre-target, target; target entry step):
- seed 42: 21, 11, 49, 65, 1855; entered target at 145408
- seed 101: 14, 16, 29, 70, 1872; entered target at 128000
- seed 202: 15, 19, 32, 58, 1876; entered target at 124416
- seed 303: 15, 14, 36, 78, 1857; entered target at 143360
- seed 404: 13, 17, 35, 94, 1840; entered target at 159744
- seed 505: 14, 17, 47, 50, 1871; entered target at 128512
- seed 606: 20, 15, 30, 92, 1843; entered target at 156672
- seed 707: 14, 15, 44, 73, 1854; entered target at 146432
- seed 808: 13, 16, 37, 70, 1863; entered target at 137216
- seed 909: 17, 15, 36, 53, 1879; entered target at 121344

Threshold, random order: final task reached per seed: 42:(4, 3), 101:(4, 3), 202:(4, 3), 303:(4, 3), 404:(4, 3), 505:(4, 3), 606:(4, 3), 707:(4, 3), 808:(4, 3), 909:(4, 3)

## Difficulty validation: Direct training on each task alone (0.5M steps)

Success on that task's own Xi_train layouts at the end of training; T at tau* in M steps (median, reached/total).

| Task | n | SR greedy | SR stoch. | T_0.6 greedy | T_0.8 greedy | T_0.8 stoch. |
|---|---|---|---|---|---|---|
| (1,0) | 1 | 1.00 | 1.00 | 0.05 (1/1) | 0.05 (1/1) | 0.05 (1/1) |
| (1,1) | 1 | 1.00 | 1.00 | 0.05 (1/1) | 0.05 (1/1) | 0.05 (1/1) |

## Sanity checks

- sanity_1_0: first eval with greedy SR>=0.8 at 30208; final test greedy 1.00, stoch 1.00
- sanity_4_0: first eval with greedy SR>=0.8 at 450048; final test greedy 0.93, stoch 0.98

Wall time per 2M-step run: mean 1556s.
