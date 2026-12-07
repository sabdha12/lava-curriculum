# Results summary

Budget 2,000,000 steps, 5 seeds, mean [95% stratified bootstrap CI]. tau* = 0.8.

## Main results (greedy evaluation)

| Regime | SR_final | SR_final (stoch.) | T_strong (M steps) | reached | F_bar | |J| | SR_gen | SR_gen (stoch.) |
|---|---|---|---|---|---|---|---|---|
| Direct | 0.75 [0.69, 0.81] | 0.93 [0.90, 0.95] | 1.98 [1.94, 2.00] (1/5) | 1/5 | -- | -- | 0.64 [0.59, 0.69] | 0.89 [0.86, 0.92] |
| Progressive-Fixed | 0.81 [0.76, 0.85] | 0.94 [0.92, 0.96] | 1.78 [1.63, 1.92] (5/5) | 5/5 | -0.02 [-0.08, 0.03] | 3 | 0.71 [0.66, 0.75] | 0.88 [0.84, 0.91] |
| Progressive-Threshold | 0.82 [0.78, 0.85] | 0.93 [0.91, 0.96] | 1.60 [1.38, 1.82] (5/5) | 5/5 | -0.63 [-0.66, -0.57] | 3 | 0.71 [0.67, 0.76] | 0.88 [0.84, 0.91] |
| Mixed-Replay | 0.70 [0.64, 0.75] | 0.94 [0.91, 0.96] | 1.89 [1.75, 2.00] (2/5) | 2/5 | -- | -- | 0.65 [0.60, 0.70] | 0.88 [0.85, 0.92] |

## Per-stage end-of-training success R_j (greedy, hardest task of each stage)

| Regime | Stage 1 | Stage 2 | Stage 3 | Stage 4 (target) |
|---|---|---|---|---|
| Direct | 0.83 [0.76, 0.91] | 0.67 [0.62, 0.72] | 0.87 [0.83, 0.92] | 0.75 [0.69, 0.81] |
| Progressive-Fixed | 0.92 [0.90, 0.95] | 0.76 [0.72, 0.81] | 0.96 [0.94, 0.98] | 0.81 [0.76, 0.85] |
| Progressive-Threshold | 0.89 [0.85, 0.94] | 0.69 [0.63, 0.75] | 0.93 [0.90, 0.96] | 0.82 [0.78, 0.85] |
| Mixed-Replay | 0.98 [0.95, 1.00] | 0.82 [0.78, 0.86] | 0.93 [0.89, 0.96] | 0.70 [0.64, 0.75] |

## Forgetting per stage (SR_done - R_j), per seed

- Progressive-Fixed seed 42: SR_done={'1': 1.0, '2': 0.91, '3': 0.4}, F={'1': np.float64(0.08), '2': np.float64(0.18), '3': np.float64(-0.57)}
- Progressive-Fixed seed 101: SR_done={'1': 1.0, '2': 0.95, '3': 0.73}, F={'1': np.float64(0.08), '2': np.float64(0.2), '3': np.float64(-0.22)}
- Progressive-Fixed seed 202: SR_done={'1': 1.0, '2': 0.94, '3': 0.38}, F={'1': np.float64(0.07), '2': np.float64(0.2), '3': np.float64(-0.6)}
- Progressive-Fixed seed 303: SR_done={'1': 1.0, '2': 0.92, '3': 0.9}, F={'1': np.float64(0.09), '2': np.float64(0.13), '3': np.float64(-0.06)}
- Progressive-Fixed seed 404: SR_done={'1': 1.0, '2': 0.96, '3': 0.78}, F={'1': np.float64(0.07), '2': np.float64(0.15), '3': np.float64(-0.17)}
- Progressive-Threshold seed 42: SR_done={'1': 0.21, '2': 0.31, '3': 0.08}, F={'1': np.float64(-0.72), '2': np.float64(-0.39), '3': np.float64(-0.84)}
- Progressive-Threshold seed 101: SR_done={'1': 0.22, '2': 0.25, '3': 0.02}, F={'1': np.float64(-0.62), '2': np.float64(-0.38), '3': np.float64(-0.93)}
- Progressive-Threshold seed 202: SR_done={'1': 0.21, '2': 0.4, '3': 0.06}, F={'1': np.float64(-0.71), '2': np.float64(-0.39), '3': np.float64(-0.9)}
- Progressive-Threshold seed 303: SR_done={'1': 0.27, '2': 0.26, '3': 0.05}, F={'1': np.float64(-0.66), '2': np.float64(-0.4), '3': np.float64(-0.87)}
- Progressive-Threshold seed 404: SR_done={'1': 0.49, '2': 0.33, '3': 0.03}, F={'1': np.float64(-0.36), '2': np.float64(-0.34), '3': np.float64(-0.88)}

## Progressive-Threshold: steps per stage (thousands)

- seed 42: stage steps(k) = ['17', '19', '41', '1923'], final task (4,3), entered target at step 142336
- seed 101: stage steps(k) = ['14', '23', '37', '1926'], final task (4,3), entered target at step 113152
- seed 202: stage steps(k) = ['16', '14', '60', '1909'], final task (4,3), entered target at step 142336
- seed 303: stage steps(k) = ['13', '24', '40', '1923'], final task (4,3), entered target at step 153088
- seed 404: stage steps(k) = ['15', '22', '48', '1914'], final task (4,3), entered target at step 133632

## Task parameters and BFS rejection rates

- (1,0): 6x6, lava 0, key/door False, max goal dist 3, rejected 0.0%
- (1,1): 6x6, lava 0, key/door False, max goal dist 6, rejected 0.0%
- (1,2): 8x8, lava 0, key/door False, max goal dist 10, rejected 0.0%
- (1,3): 8x8, lava 0, key/door False, max goal dist --, rejected 0.0%
- (2,0): 8x8, lava 2, key/door False, max goal dist --, rejected 0.0%
- (2,1): 8x8, lava 4, key/door False, max goal dist --, rejected 0.2%
- (2,2): 8x8, lava 6, key/door False, max goal dist --, rejected 0.2%
- (2,3): 8x8, lava 8, key/door False, max goal dist --, rejected 0.6%
- (3,0): 8x8, lava 0, key/door True, max goal dist --, rejected 0.0%
- (3,1): 8x8, lava 1, key/door True, max goal dist --, rejected 3.6%
- (3,2): 8x8, lava 2, key/door True, max goal dist --, rejected 7.6%
- (3,3): 8x8, lava 4, key/door True, max goal dist --, rejected 15.7%
- (4,0): 8x8, lava 6, key/door True, max goal dist --, rejected 24.5%
- (4,1): 9x9, lava 10, key/door True, max goal dist --, rejected 34.6%
- (4,2): 10x10, lava 14, key/door True, max goal dist --, rejected 37.0%
- (4,3): 12x12, lava 18, key/door True, max goal dist --, rejected 31.3%

## Sanity checks (Direct on an easy target)

- sanity_1_0: first step with greedy SR >= 0.8: 30208; final greedy SR 1.00 (test layouts)
- sanity_4_0: first step with greedy SR >= 0.8: 450048; final greedy SR 0.93 (test layouts)

## Sensitivity (3 seeds; default rows use seeds 42/101/202 of the main runs)

| Variant | SR_final | T_strong (M) | reached | F_bar |
|---|---|---|---|---|
| fixed, rho=0.25 | 0.77 [0.71, 0.83] | 1.57 [1.40, 1.65] | 3/3 | -0.07 [-0.08, -0.05] |
| fixed, rho=0.5 (default) | 0.78 [0.72, 0.84] | 1.90 [1.80, 1.95] | 3/3 | -0.06 [-0.11, 0.02] |
| fixed, rho=0.75 | 0.79 [0.71, 0.85] | 1.97 [1.95, 2.00] | 3/3 | 0.05 [0.00, 0.13] |
| threshold, tau=0.5 | 0.75 [0.70, 0.80] | 1.43 [1.35, 1.50] | 3/3 | -0.67 [-0.71, -0.65] |
| threshold, tau=0.6 (default) | 0.82 [0.77, 0.86] | 1.70 [1.35, 2.00] | 3/3 | -0.65 [-0.67, -0.64] |
| threshold, tau=0.8 | 0.83 [0.77, 0.88] | 1.38 [1.25, 1.60] | 3/3 | -0.46 [-0.48, -0.45] |

Wall time per main run: mean 389s, total 129.6 min.
