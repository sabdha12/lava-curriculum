# Code audit, extra experiments and proposed paper edits

The paper is *Curriculum Learning for Progressive Skill Acquisition in a Custom RL Environment*.
This review was done on 16 Dec 2026.

## 0. What was run, and how far it got

The new runs were stopped early, at your request. Here is what finished, using the corrected
code at B = 2M steps:

| Group | Seeds finished |
|---|---|
| Direct, Progressive-Fixed, Progressive-Threshold, Mixed-Replay | **2 each** (42, 101) |
| Fixed reverse order, fixed random order, threshold random order, warm-start only | **1 each** (42) |
| Difficulty validation (Direct alone on each task, 0.5M) | 2 of 32 runs, both easy: (1,0) and (1,1) |
| Sanity checks (M1,0 and M4,0) | done |

With one or two seeds, none of the new numbers below is evidence on its own. They are
pilots that show which way each control points. The re-analysis of the paper's own five
seeds (Section 2) uses all of the existing data.

Full tables are in `paper_outputs_v2/summary.md` (new runs) and `reanalysis_paper_runs/summary.md`
(the paper's runs, re-analysed). To finish the plan, run `python run_all.py all --workers 6`. It
skips the finished runs and takes many hours on this laptop.

## 1. Code audit

| Check | Result |
|---|---|
| Hyperparameters (lr, γ, λ, clip, entropy, epochs, minibatch, 8×64 rollout) | Match the paper. Not reported in the paper: value coefficient 0.5, max grad-norm 0.5, Adam ε 1e-5, orthogonal init, per-minibatch advantage normalisation |
| Reward (−0.002 step, ±1 goal/lava, +0.25 key, +0.35 door, T_max 150) | Matches |
| Observation (7×7×5 egocentric view + 10 extras = 255) | Matches |
| Table III (grid, lava, key/door, max distance, rejection %) | Matches `SPECS` exactly, and the rejection rates recompute to the same values |
| PPO maths | Correct. A numerical gradient check of the clipped loss, entropy and value terms through the MLP gives a max relative error of 3e-7 |
| **Released code vs paper numbers** | **Mismatch.** `train.py` in the working copy was edited on 16 Dec at 11:47 and the edit is not committed. It adds a time-limit bootstrap and gives evaluation its own random generator. Rerunning threshold seed 42 shows the paper's numbers come from the **committed** version. The current working copy does not reproduce them |
| Committed version, issue 1 | Episodes cut off at 150 steps are treated as terminal, so there is no bootstrap. This is a common bias, but it should be fixed or stated |
| Committed version, issue 2 | Evaluation draws from the training random generator, so changing the eval schedule changes the training run |
| **Table VII text** | **The text is wrong and the table is right.** Stages 1–3 took **74–91k** steps (mean 81k). The paper's "0.11–0.15M" is the time to enter the target task, which also includes 39–76k steps on (4,0)–(4,2). The table's "St. 4" column counts from entry to (4,0), not to the target |
| **Mixed-Replay step share** | The task is drawn per episode, but target episodes are longer, so the target gets about **70%** of steps, not 50% (measured in the new runs, 0.70 for both seeds). Section V-A says "50% of rollouts" and the Discussion says "only half of its experience on the target". Both are inaccurate |
| Progressive-Threshold advancement | It uses stochastic training success over 40 episodes, while SR_done is greedy evaluation. This is why F̄ is about −0.6 (it leaves stages at greedy 0.05–0.36). The paper discusses this, which is fine |

## 2. The paper's own runs, re-analysed (5 seeds, bootstrap over seeds only)

Final success. Greedy CIs are slightly tighter than the paper's stratified ones, and the point
estimates are unchanged.

| Regime | SR_final greedy | SR_final stoch. | SR_gen greedy | SR_gen stoch. |
|---|---|---|---|---|
| Direct | 0.75 [0.70, 0.80] | 0.93 [0.91, 0.94] | 0.64 [0.61, 0.67] | 0.89 [0.87, 0.90] |
| Prog.-Fixed | 0.81 [0.77, 0.84] | 0.94 [0.93, 0.95] | 0.71 [0.68, 0.74] | 0.88 [0.86, 0.89] |
| Prog.-Threshold | 0.82 [0.80, 0.83] | 0.93 [0.92, 0.94] | 0.71 [0.70, 0.73] | 0.88 [0.86, 0.89] |
| Mixed-Replay | 0.70 [0.66, 0.73] | 0.94 [0.92, 0.95] | 0.65 [0.63, 0.67] | 0.88 [0.86, 0.90] |

Differences from Direct (greedy): Threshold +0.07 [0.02, 0.12], Fixed +0.06 [−0.00, 0.12].
**Under stochastic evaluation, every difference is 0.00–0.01, with CIs straddling 0.** The
greedy advantage measures how often the deterministic policy loops, not whether the task
was learned.

T_strong (M steps): reached/total, then median.

| Regime | greedy τ*=0.6 | greedy 0.7 | greedy 0.8 | stoch. 0.6 | stoch. 0.8 |
|---|---|---|---|---|---|
| Direct | 5/5, 0.90 | 5/5, 1.25 | **1/5, >2** | 5/5, 0.60 | 5/5, 0.65 |
| Prog.-Fixed | 5/5, 1.15 | 5/5, 1.35 | 5/5, 1.80 | 5/5, 0.80 | 5/5, 0.90 |
| Prog.-Threshold | 5/5, 0.55 | 5/5, 1.00 | 5/5, 1.60 | 5/5, 0.20 | 5/5, 0.25 |
| Mixed-Replay | 5/5, 0.65 | 5/5, 1.10 | 2/5, >2 | 5/5, 0.35 | 5/5, 0.45 |

What follows from these:
* **Progressive-Fixed is slower than Direct** at greedy τ* of 0.6 and 0.7, and under
  stochastic evaluation at every threshold. Its "advantage" exists only at greedy τ* = 0.8,
  which sits right at Direct's plateau.
* **Progressive-Threshold is the fastest in every view.** That conclusion is robust.
* Direct's "1/5" at 0.8 is a censoring effect. Its restricted mean (1.98) is a lower bound and
  should not be read as a time.

## 3. Control regimes (pilot, 1 seed each, plus 2 seeds of the main regimes under corrected code)

| Regime (corrected code) | n | SR_final greedy | SR_final stoch. | T 0.8 greedy | T 0.8 stoch. |
|---|---|---|---|---|---|
| Direct | 2 | 0.78 | 0.95 | 1.63 | 0.63 |
| Prog.-Fixed (forward) | 2 | 0.81 | 0.93 | 1.83 | 0.90 |
| Prog.-Threshold (forward) | 2 | 0.83 | 0.95 | 1.45 | 0.28 |
| Mixed-Replay | 2 | 0.77 | 0.93 | 1.48 | 0.40 |
| Fixed, **reverse** order | 1 | 0.70 | 0.90 | 1.80 | 1.25 |
| Fixed, **random** order | 1 | 0.81 | 0.94 | 1.90 | 1.10 |
| Threshold, **random** order | 1 | 0.88 | 0.93 | 1.45 | 0.45 |
| **Warm-start only** (137k on M1,0) | 1 | 0.81 | 0.94 | 1.65 | 0.90 |

Early signs, to be confirmed with more seeds:
* **Under corrected code, Direct reached greedy 0.8 on 2 of 2 seeds**, against 1 of 5 in the paper.
  So the paper's headline "Direct reached it on only one of five seeds" may not survive the
  fix plus more seeds.
* **Order:** random order matched forward order in final success, for both Fixed and Threshold.
  Only reverse order looked worse (0.70). With one seed, this does not support "easy-to-hard
  ordering matters". At most it supports "a hard-to-easy ordering hurts".
* **Warm-start only** (137k steps on M1,0, the same pre-target budget as Threshold) matched
  Progressive-Fixed on every metric. Part of the curriculum benefit may be plain early
  exposure to an easy, rewarding task.

## 4. Difficulty ordering (item 3)

The per-task Direct runs did not finish beyond (1,0) and (1,1), so the ordering is **not
validated**. The paper's own data give a strong hint about M2,3:
* Direct, trained only on (4,3), scores **greedy 0.67** on (2,3), below its 0.75 on the target.
  Stochastic, it scores **0.96** on (2,3) and 0.93 on the target.
* So (2,3) "looks harder" only under greedy evaluation, most likely from greedy looping in an
  open 8×8 lava field without the wall corridor. It is not harder to learn.

Recommendation: report stochastic R_j next to greedy R_j, and state that greedy success is a
noisy difficulty measure. To validate the ordering itself, run
`python run_all.py difficulty` (32 runs).

## 5. Claims in the paper that no longer hold or need rewording

1. **Code availability / reproducibility.** The released code does not produce the paper's
   numbers. Either commit the exact version used (the committed `train.py`) and say so, or
   rerun everything with the corrected code.
2. **"Progressive-Threshold spent only 0.11–0.15M steps on stages 1–3"** (V-C). This is wrong.
   It should read "74–91k steps on stages 1–3, and 113–153k on all 15 non-target tasks
   before entering the target".
3. **"Both progressive regimes reach τ\* faster than Direct" / "the main effect of a curriculum
   is on speed"** (Abstract, V-C, V-D, VI). This holds only at greedy τ* = 0.8. At 0.6 and 0.7,
   and under stochastic evaluation at every threshold, Fixed is *slower* than Direct. Only
   Threshold pacing is consistently faster.
4. **"Direct reached 80% on only one of five seeds"**. This is a censoring artefact at a
   threshold that sits on Direct's plateau. Under corrected code it reached 0.8 on 2/2 seeds.
5. **"Both progressive regimes end with slightly higher target success"**. This is true for
   greedy only. Stochastic SR_final is 0.93–0.94 for every regime, and SR_gen is 0.88–0.89 for
   every regime.
6. **Mixed-Replay "50% of rollouts" / "only half of its experience on the target task"**. It is
   about 70% of steps.
7. **Implied claim that the easy-to-hard ordering causes the benefit.** This is untested in the
   paper. The pilot controls (random order ≈ forward, warm-start ≈ fixed) suggest the effect
   may be warm-up rather than ordering. Say so, or run the controls on 10 seeds.
8. **"we call two regimes different only when their intervals do not overlap"**. This rule is
   overly conservative and is not a test. Report bootstrap CIs of the *difference* instead
   (now in `summary.md`).

## 6. Proposed edits (not applied; for you to decide)

* **Abstract and Conclusion:** replace the speed claim with: "Threshold pacing reached every
  target-success threshold (0.6–0.8, greedy or stochastic) in the fewest total steps. Fixed
  pacing was not faster than direct training except at greedy τ* = 0.8. Under stochastic
  evaluation all regimes end at 0.93–0.94 target success."
* **Table V:** add stochastic SR_final and SR_gen columns, and T_strong at 0.6/0.7/0.8 as
  "reached/total, median".
* **Table VII and text:** add a "St. 4 before target" column, and fix the 0.11–0.15M sentence.
* **Section V-A:** state the Mixed-Replay target step share (about 0.70), and add the unreported
  PPO settings listed in Section 1.
* **Limitations:** state that ordering vs warm-start is not separated (or add the controls),
  and that the stage difficulty ordering was not validated empirically.
* **Statistics paragraph:** "95% percentile bootstrap over seeds (10,000 resamples). Episodes
  are not resampled because the 100 evaluation layouts are fixed."
* **Code availability:** point to a public, tagged commit and not "available on request".
  Reviewers often treat "available on request" as no availability.

## 7. Release-ready code (`lava_curriculum_v2/`)

These files are ready: `README.md` (install, reproduce, regimes, seeds, statistics, changes),
`requirements.txt`, `.gitignore`, `run_all.py` (resumable; groups main / controls / difficulty /
sanity / sensitivity) and `analyze.py` (seed-only bootstrap, censored T_strong, stochastic tables,
step accounting). The original `lava_curriculum/` folder and its results are untouched.
