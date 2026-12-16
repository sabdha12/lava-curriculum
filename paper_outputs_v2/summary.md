# Results summary (results_v2)

Budget 2,000,000 steps. Seeds per regime: Direct 2, Progressive-Fixed 2, Progressive-Threshold 2, Mixed-Tasks 2, Fixed, reverse order 1, Fixed, random order 1, Threshold, random order 1, Warm-start only (M1,0 then target) 1. Mean [95% CI], percentile bootstrap over seeds only.


## Final success, greedy evaluation

| Regime | SR_final (target, Xi_train) | SR_gen (target, Xi_test) | R_1 | R_2 | R_3 |
|---|---|---|---|---|---|
| Direct | 0.78 [0.76, 0.80] | 0.69 [0.67, 0.70] | 0.86 [0.77, 0.95] | 0.69 [0.58, 0.80] | 0.94 [0.94, 0.95] |
| Progressive-Fixed | 0.81 [0.78, 0.85] | 0.75 [0.74, 0.76] | 0.78 [0.76, 0.79] | 0.67 [0.63, 0.71] | 0.93 [0.90, 0.95] |
| Progressive-Threshold | 0.83 [0.82, 0.85] | 0.78 [0.76, 0.79] | 0.85 [0.81, 0.90] | 0.62 [0.56, 0.69] | 0.95 [0.92, 0.97] |
| Mixed-Tasks | 0.77 [0.71, 0.84] | 0.69 [0.69, 0.70] | 0.97 [0.93, 1.00] | 0.77 [0.73, 0.81] | 0.97 [0.97, 0.98] |
| Fixed, reverse order | 0.70 | 0.60 | 0.93 | 0.63 | 0.89 |
| Fixed, random order | 0.81 | 0.70 | 0.89 | 0.75 | 0.95 |
| Threshold, random order | 0.88 | 0.70 | 0.74 | 0.62 | 0.96 |
| Warm-start only (M1,0 then target) | 0.81 | 0.72 | 0.94 | 0.72 | 0.88 |

## Final success, stochastic evaluation

| Regime | SR_final (target, Xi_train) | SR_gen (target, Xi_test) | R_1 | R_2 | R_3 |
|---|---|---|---|---|---|
| Direct | 0.95 [0.95, 0.96] | 0.90 [0.89, 0.91] | 0.99 [0.99, 1.00] | 0.95 [0.92, 0.97] | 0.98 [0.97, 0.99] |
| Progressive-Fixed | 0.93 [0.93, 0.93] | 0.90 [0.88, 0.91] | 1.00 [1.00, 1.00] | 0.94 [0.92, 0.96] | 0.99 [0.99, 1.00] |
| Progressive-Threshold | 0.95 [0.94, 0.96] | 0.92 [0.90, 0.93] | 1.00 [1.00, 1.00] | 0.95 [0.93, 0.96] | 0.99 [0.99, 1.00] |
| Mixed-Tasks | 0.93 [0.92, 0.93] | 0.91 [0.91, 0.91] | 1.00 [1.00, 1.00] | 0.97 [0.97, 0.97] | 0.99 [0.99, 1.00] |
| Fixed, reverse order | 0.90 | 0.86 | 1.00 | 0.96 | 0.98 |
| Fixed, random order | 0.94 | 0.87 | 1.00 | 0.99 | 0.99 |
| Threshold, random order | 0.93 | 0.90 | 1.00 | 0.88 | 1.00 |
| Warm-start only (M1,0 then target) | 0.94 | 0.89 | 1.00 | 0.91 | 0.98 |

## Difference from Direct (greedy), mean [95% CI]

| Regime | dSR_final | dSR_gen | dSR_final (stoch.) |
|---|---|---|---|
| Progressive-Fixed | 0.03 [-0.02, 0.09] | 0.06 [0.04, 0.09] | -0.02 [-0.03, -0.02] |
| Progressive-Threshold | 0.05 [0.02, 0.09] | 0.09 [0.06, 0.12] | -0.01 [-0.02, 0.01] |
| Mixed-Tasks | -0.01 [-0.09, 0.08] | 0.01 [-0.01, 0.03] | -0.03 [-0.04, -0.02] |
| Fixed, reverse order | -0.08 [-0.10, -0.06] | -0.09 [-0.10, -0.07] | -0.05 [-0.06, -0.05] |
| Fixed, random order | 0.03 [0.01, 0.05] | 0.01 [0.00, 0.03] | -0.02 [-0.02, -0.01] |
| Threshold, random order | 0.10 [0.08, 0.12] | 0.01 [0.00, 0.03] | -0.02 [-0.03, -0.02] |
| Warm-start only (M1,0 then target) | 0.03 [0.01, 0.05] | 0.03 [0.02, 0.05] | -0.02 [-0.02, -0.01] |

## T_strong on the target (greedy evaluation, all steps counted, M steps)

Reached = seeds whose evaluated target success ever hit tau* within the budget. Median over all seeds (">B" when half or more never reach it). Restricted mean: censored runs set to B, so it is a lower bound.

| Regime | tau*=0.6: reached / median / restricted mean | tau*=0.7: reached / median / restricted mean | tau*=0.8: reached / median / restricted mean |
|---|---|---|---|
| Direct | 2/2 / 0.88 / 0.88 [0.70, 1.05] | 2/2 / 1.08 / 1.08 [1.05, 1.10] | 2/2 / 1.63 / 1.63 [1.45, 1.80] |
| Progressive-Fixed | 2/2 / 1.05 / 1.05 [1.00, 1.10] | 2/2 / 1.40 / 1.40 [1.20, 1.60] | 2/2 / 1.83 / 1.83 [1.80, 1.85] |
| Progressive-Threshold | 2/2 / 0.53 / 0.53 [0.50, 0.55] | 2/2 / 0.80 / 0.80 [0.70, 0.90] | 2/2 / 1.45 / 1.45 [1.40, 1.50] |
| Mixed-Tasks | 2/2 / 0.73 / 0.73 [0.70, 0.75] | 2/2 / 1.00 / 1.00 [0.90, 1.10] | 2/2 / 1.48 / 1.48 [1.40, 1.55] |
| Fixed, reverse order | 1/1 / 1.40 / 1.40 | 1/1 / 1.45 / 1.45 | 1/1 / 1.80 / 1.80 |
| Fixed, random order | 1/1 / 1.20 / 1.20 | 1/1 / 1.40 / 1.40 | 1/1 / 1.90 / 1.90 |
| Threshold, random order | 1/1 / 0.60 / 0.60 | 1/1 / 0.60 / 0.60 | 1/1 / 1.45 / 1.45 |
| Warm-start only (M1,0 then target) | 1/1 / 1.05 / 1.05 | 1/1 / 1.15 / 1.15 | 1/1 / 1.65 / 1.65 |

## T_strong on the target (stochastic evaluation, all steps counted, M steps)

Reached = seeds whose evaluated target success ever hit tau* within the budget. Median over all seeds (">B" when half or more never reach it). Restricted mean: censored runs set to B, so it is a lower bound.

| Regime | tau*=0.6: reached / median / restricted mean | tau*=0.7: reached / median / restricted mean | tau*=0.8: reached / median / restricted mean |
|---|---|---|---|
| Direct | 2/2 / 0.55 / 0.55 [0.45, 0.65] | 2/2 / 0.55 / 0.55 [0.45, 0.65] | 2/2 / 0.63 / 0.63 [0.55, 0.70] |
| Progressive-Fixed | 2/2 / 0.80 / 0.80 [0.80, 0.80] | 2/2 / 0.85 / 0.85 [0.85, 0.85] | 2/2 / 0.90 / 0.90 [0.90, 0.90] |
| Progressive-Threshold | 2/2 / 0.20 / 0.20 [0.20, 0.20] | 2/2 / 0.23 / 0.23 [0.20, 0.25] | 2/2 / 0.28 / 0.28 [0.25, 0.30] |
| Mixed-Tasks | 2/2 / 0.35 / 0.35 [0.30, 0.40] | 2/2 / 0.38 / 0.38 [0.35, 0.40] | 2/2 / 0.40 / 0.40 [0.40, 0.40] |
| Fixed, reverse order | 1/1 / 0.35 / 0.35 | 1/1 / 0.40 / 0.40 | 1/1 / 1.25 / 1.25 |
| Fixed, random order | 1/1 / 0.95 / 0.95 | 1/1 / 1.00 / 1.00 | 1/1 / 1.10 / 1.10 |
| Threshold, random order | 1/1 / 0.30 / 0.30 | 1/1 / 0.35 / 0.35 | 1/1 / 0.45 / 0.45 |
| Warm-start only (M1,0 then target) | 1/1 / 0.80 / 0.80 | 1/1 / 0.85 / 0.85 | 1/1 / 0.90 / 0.90 |

## Forgetting (sequential regimes): F_bar = mean_j (SR_done_j - R_j), greedy

| Regime | F_1 | F_2 | F_3 | F_bar |
|---|---|---|---|---|
| Progressive-Fixed | 0.22 [0.21, 0.24] | 0.27 [0.22, 0.32] | -0.32 [-0.40, -0.23] | 0.06 [0.01, 0.11] |
| Progressive-Threshold | -0.62 [-0.68, -0.57] | -0.27 [-0.28, -0.25] | -0.91 [-0.93, -0.89] | -0.60 [-0.63, -0.57] |
| Fixed, reverse order | 0.07 | 0.29 | -0.85 | -0.16 |
| Fixed, random order | 0.11 | 0.17 | -0.95 | -0.22 |
| Threshold, random order | 0.09 | -0.24 | -0.89 | -0.35 |

SR_done at the moment each stage was left (greedy), mean over seeds:
- Progressive-Fixed: stage 1: 1.00, stage 2: 0.94, stage 3: 0.61
- Progressive-Threshold: stage 1: 0.23, stage 2: 0.36, stage 3: 0.04
- Fixed, reverse order: stage 1: 1.00, stage 2: 0.92, stage 3: 0.04
- Fixed, random order: stage 1: 1.00, stage 2: 0.92, stage 3: 0.00
- Threshold, random order: stage 1: 0.83, stage 2: 0.38, stage 3: 0.07

## Where the steps went (thousands): stages 1-3 / stage-4 tasks before the target / target

- Direct: stages 1-3 0-0 (mean 0); stage-4 pre-target 0-0 (mean 0); all pre-target 0-0; target 2000-2000 (share 1.00)
- Progressive-Fixed: stages 1-3 805-805 (mean 805); stage-4 pre-target 201-201 (mean 201); all pre-target 1006-1006; target 994-994 (share 0.50)
- Progressive-Threshold: stages 1-3 58-80 (mean 69); stage-4 pre-target 65-70 (mean 67); all pre-target 128-145; target 1855-1872 (share 0.93)
- Mixed-Tasks: stages 1-3 356-388 (mean 372); stage-4 pre-target 221-226 (mean 224); all pre-target 582-609; target 1391-1419 (share 0.70)
- Fixed, reverse order: stages 1-3 805-805 (mean 805); stage-4 pre-target 201-201 (mean 201); all pre-target 1006-1006; target 994-994 (share 0.50)
- Fixed, random order: stages 1-3 805-805 (mean 805); stage-4 pre-target 201-201 (mean 201); all pre-target 1006-1006; target 994-994 (share 0.50)
- Threshold, random order: stages 1-3 172-172 (mean 172); stage-4 pre-target 73-73 (mean 73); all pre-target 244-244; target 1756-1756 (share 0.88)
- Warm-start only (M1,0 then target): stages 1-3 137-137 (mean 137); stage-4 pre-target 0-0 (mean 0); all pre-target 137-137; target 1863-1863 (share 0.93)

Progressive-Threshold per seed (k steps: stage 1, 2, 3, stage-4 pre-target, target; target entry step):
- seed 42: 21, 11, 49, 65, 1855; entered target at 145408
- seed 101: 14, 16, 29, 70, 1872; entered target at 128000

Threshold, random order: final task reached per seed: 42:(4, 3)

## Difficulty validation: Direct training on each task alone (0.5M steps)

Success on that task's own Xi_train layouts at the end of training; T at tau* in M steps (median, reached/total).

| Task | n | SR greedy | SR stoch. | T_0.6 greedy | T_0.8 greedy | T_0.8 stoch. |
|---|---|---|---|---|---|---|
| (1,0) | 1 | 1.00 | 1.00 | 0.05 (1/1) | 0.05 (1/1) | 0.05 (1/1) |
| (1,1) | 1 | 1.00 | 1.00 | 0.05 (1/1) | 0.05 (1/1) | 0.05 (1/1) |

## Sanity checks

- sanity_1_0: first eval with greedy SR>=0.8 at 30208; final test greedy 1.00, stoch 1.00
- sanity_4_0: first eval with greedy SR>=0.8 at 450048; final test greedy 0.93, stoch 0.98

Wall time per 2M-step run: mean 3511s.
