# Results summary (../lava_curriculum/results)

Budget 2,000,000 steps. Seeds per regime: Direct 5, Progressive-Fixed 5, Progressive-Threshold 5, Mixed-Tasks 5. Mean [95% CI], percentile bootstrap over seeds only.


## Final success, greedy evaluation

| Regime | SR_final (target, Xi_train) | SR_gen (target, Xi_test) | R_1 | R_2 | R_3 |
|---|---|---|---|---|---|
| Direct | 0.75 [0.70, 0.80] | 0.64 [0.61, 0.67] | 0.83 [0.77, 0.89] | 0.67 [0.64, 0.70] | 0.87 [0.84, 0.91] |
| Progressive-Fixed | 0.81 [0.77, 0.84] | 0.71 [0.68, 0.74] | 0.92 [0.92, 0.93] | 0.76 [0.74, 0.79] | 0.96 [0.95, 0.97] |
| Progressive-Threshold | 0.82 [0.80, 0.83] | 0.71 [0.70, 0.73] | 0.89 [0.86, 0.93] | 0.69 [0.65, 0.74] | 0.93 [0.92, 0.95] |
| Mixed-Tasks | 0.70 [0.66, 0.73] | 0.65 [0.63, 0.67] | 0.98 [0.96, 1.00] | 0.82 [0.80, 0.85] | 0.93 [0.90, 0.96] |

## Final success, stochastic evaluation

| Regime | SR_final (target, Xi_train) | SR_gen (target, Xi_test) | R_1 | R_2 | R_3 |
|---|---|---|---|---|---|
| Direct | 0.93 [0.91, 0.94] | 0.89 [0.87, 0.90] | 1.00 [1.00, 1.00] | 0.96 [0.93, 0.97] | 1.00 [0.99, 1.00] |
| Progressive-Fixed | 0.94 [0.93, 0.95] | 0.88 [0.86, 0.89] | 1.00 [0.99, 1.00] | 0.96 [0.94, 0.98] | 0.99 [0.99, 1.00] |
| Progressive-Threshold | 0.93 [0.92, 0.94] | 0.88 [0.86, 0.89] | 1.00 [1.00, 1.00] | 0.94 [0.93, 0.96] | 0.99 [0.98, 1.00] |
| Mixed-Tasks | 0.94 [0.92, 0.95] | 0.88 [0.86, 0.90] | 1.00 [1.00, 1.00] | 0.98 [0.98, 0.99] | 0.99 [0.99, 1.00] |

## Difference from Direct (greedy), mean [95% CI]

| Regime | dSR_final | dSR_gen | dSR_final (stoch.) |
|---|---|---|---|
| Progressive-Fixed | 0.06 [-0.00, 0.12] | 0.07 [0.03, 0.11] | 0.01 [-0.01, 0.03] |
| Progressive-Threshold | 0.07 [0.02, 0.12] | 0.08 [0.04, 0.11] | 0.00 [-0.01, 0.02] |
| Mixed-Tasks | -0.05 [-0.12, 0.01] | 0.01 [-0.03, 0.05] | 0.01 [-0.01, 0.03] |

## T_strong on the target (greedy evaluation, all steps counted, M steps)

Reached = seeds whose evaluated target success ever hit tau* within the budget. Median over all seeds (">B" when half or more never reach it). Restricted mean: censored runs set to B, so it is a lower bound.

| Regime | tau*=0.6: reached / median / restricted mean | tau*=0.7: reached / median / restricted mean | tau*=0.8: reached / median / restricted mean |
|---|---|---|---|
| Direct | 5/5 / 0.90 / 1.03 [0.82, 1.35] | 5/5 / 1.25 / 1.39 [1.23, 1.61] | 1/5 / >2 / 1.98 [1.94, 2.00] |
| Progressive-Fixed | 5/5 / 1.15 / 1.14 [1.07, 1.21] | 5/5 / 1.35 / 1.35 [1.31, 1.39] | 5/5 / 1.80 / 1.78 [1.63, 1.92] |
| Progressive-Threshold | 5/5 / 0.55 / 0.58 [0.55, 0.62] | 5/5 / 1.00 / 0.96 [0.79, 1.12] | 5/5 / 1.60 / 1.60 [1.38, 1.82] |
| Mixed-Tasks | 5/5 / 0.65 / 0.65 [0.59, 0.71] | 5/5 / 1.10 / 1.05 [0.91, 1.16] | 2/5 / >2 / 1.89 [1.75, 2.00] |

## T_strong on the target (stochastic evaluation, all steps counted, M steps)

Reached = seeds whose evaluated target success ever hit tau* within the budget. Median over all seeds (">B" when half or more never reach it). Restricted mean: censored runs set to B, so it is a lower bound.

| Regime | tau*=0.6: reached / median / restricted mean | tau*=0.7: reached / median / restricted mean | tau*=0.8: reached / median / restricted mean |
|---|---|---|---|
| Direct | 5/5 / 0.60 / 0.67 [0.48, 0.94] | 5/5 / 0.65 / 0.70 [0.50, 0.98] | 5/5 / 0.65 / 0.75 [0.55, 1.05] |
| Progressive-Fixed | 5/5 / 0.80 / 0.82 [0.74, 0.92] | 5/5 / 0.80 / 0.84 [0.78, 0.92] | 5/5 / 0.90 / 0.92 [0.90, 0.96] |
| Progressive-Threshold | 5/5 / 0.20 / 0.21 [0.20, 0.23] | 5/5 / 0.25 / 0.23 [0.21, 0.25] | 5/5 / 0.25 / 0.29 [0.25, 0.35] |
| Mixed-Tasks | 5/5 / 0.35 / 0.35 [0.30, 0.39] | 5/5 / 0.40 / 0.37 [0.33, 0.40] | 5/5 / 0.45 / 0.46 [0.43, 0.49] |

## Forgetting (sequential regimes): F_bar = mean_j (SR_done_j - R_j), greedy

| Regime | F_1 | F_2 | F_3 | F_bar |
|---|---|---|---|---|
| Progressive-Fixed | 0.08 [0.07, 0.08] | 0.17 [0.15, 0.20] | -0.32 [-0.51, -0.14] | -0.02 [-0.08, 0.03] |
| Progressive-Threshold | -0.61 [-0.70, -0.48] | -0.38 [-0.39, -0.36] | -0.88 [-0.91, -0.86] | -0.63 [-0.66, -0.57] |

SR_done at the moment each stage was left (greedy), mean over seeds:
- Progressive-Fixed: stage 1: 1.00, stage 2: 0.94, stage 3: 0.64
- Progressive-Threshold: stage 1: 0.28, stage 2: 0.31, stage 3: 0.05

## Where the steps went (thousands): stages 1-3 / stage-4 tasks before the target / target

- Progressive-Fixed: stages 1-3 805-805 (mean 805); stage-4 pre-target 201-201 (mean 201); all pre-target 1006-1006; target 994-994 (share 0.50)
- Progressive-Threshold: stages 1-3 74-91 (mean 81); stage-4 pre-target 39-76 (mean 56); all pre-target 113-153; target 1847-1887 (share 0.93)

Progressive-Threshold per seed (k steps: stage 1, 2, 3, stage-4 pre-target, target; target entry step):
- seed 42: 17, 19, 41, 66, 1858; entered target at 142336
- seed 101: 14, 23, 37, 39, 1887; entered target at 113152
- seed 202: 16, 14, 60, 52, 1858; entered target at 142336
- seed 303: 13, 24, 40, 76, 1847; entered target at 153088
- seed 404: 15, 22, 48, 48, 1866; entered target at 133632

## Sensitivity (3 seeds)

| Variant | SR_final | T_0.8 reached / median / restr. mean | F_bar |
|---|---|---|---|
| fixed rho=0.25 | 0.77 [0.73, 0.82] | 3/3 / 1.65 / 1.57 [1.40, 1.65] | -0.07 [-0.08, -0.05] |
| fixed rho=0.5 | 0.78 [0.75, 0.81] | 3/3 / 1.95 / 1.90 [1.80, 1.95] | -0.06 [-0.11, 0.02] |
| fixed rho=0.75 | 0.79 [0.72, 0.83] | 3/3 / 1.95 / 1.97 [1.95, 2.00] | 0.05 [0.00, 0.13] |
| threshold tau=0.5 | 0.75 [0.74, 0.76] | 3/3 / 1.45 / 1.43 [1.35, 1.50] | -0.67 [-0.71, -0.65] |
| threshold tau=0.6 | 0.82 [0.81, 0.83] | 3/3 / 1.75 / 1.70 [1.35, 2.00] | -0.65 [-0.67, -0.64] |
| threshold tau=0.8 | 0.83 [0.80, 0.86] | 3/3 / 1.30 / 1.38 [1.25, 1.60] | -0.46 [-0.48, -0.45] |

## Sanity checks

- sanity_1_0: first eval with greedy SR>=0.8 at 30208; final test greedy 1.00, stoch 1.00
- sanity_4_0: first eval with greedy SR>=0.8 at 450048; final test greedy 0.93, stoch 0.98

Wall time per 2M-step run: mean 389s.
