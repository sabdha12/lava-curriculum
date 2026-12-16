# LavaCurriculumEnv: curriculum pacing experiments

This is the code for *Curriculum Learning for Progressive Skill Acquisition in a Custom
Reinforcement Learning Environment*. It holds a 16-task grid-world, PPO written in plain
NumPy, and scripts that reproduce every table and figure.

## Install

```bash
python -m pip install -r requirements.txt     # numpy, matplotlib (gymnasium is optional)
```

You need Python 3.10 or newer. No GPU or deep-learning framework is needed.

## Reproduce

```bash
python run_all.py all --workers 6     # main + controls + difficulty + sanity
python run_all.py sensitivity         # optional rho / tau sweeps
python analyze.py                     # reads results_v2/, writes paper_outputs_v2/
```

Finished runs are skipped, so you can stop a run and start it again at any time. On one
core, a 2M-step run takes 7–12 minutes, depending on the CPU and the Python version.

Here is one run:

```bash
python train.py --regime threshold --seed 42 --budget 2000000
python train.py --regime fixed --order reverse --seed 42
python train.py --regime warmstart --warm-steps 137000 --seed 42
python train.py --regime direct --target 2 3 --budget 500000 --seed 42
```

## Regimes

| Regime | What it trains on |
|---|---|
| `direct` | The target task (4,3) for all B steps |
| `fixed` | Each of the 15 easier tasks for ρB/15 steps, then the target. `--order forward/reverse/random` |
| `threshold` | Moves to the next task once the success rate over the last 40 training episodes reaches τ = 0.6 |
| `mixed` (Mixed-Tasks; called Mixed-Replay in the first draft) | Each episode: the target with probability 0.5, otherwise one of the 15 easier tasks at random |
| `warmstart` | M₁,₀ for `--warm-steps` steps, then the target. This control isolates a plain warm-start effect |
| `teacher` | Automatic curriculum: Teacher-Student (Matiisen et al., 2020), Window variant. Each episode picks one of all 16 tasks, ε-greedy (ε = 0.1) on the absolute slope of that task's last 20 episode successes; untried tasks first |

Every environment step on every task counts toward the budget B = 2M.

## Experiments (`run_all.py`)

| Group | Runs |
|---|---|
| `main` | 4 regimes × 10 seeds (42, 101, …, 909) |
| `controls` | fixed reverse, fixed random, threshold random, warm-start × 10 seeds |
| `difficulty` | Direct on each of the 16 tasks alone, 0.5M steps, 2 seeds |
| `sanity` | Direct on M₁,₀ and M₄,₀ |
| `sensitivity` | ρ ∈ {0.25, 0.75} and τ ∈ {0.5, 0.8}, 3 seeds |
| `teacher` | Teacher-Student automatic curriculum × 10 seeds (written to `results_v2/main`) |

## Extra checks

* `python ceiling.py` — oracle BFS over (position, key, door) on every evaluation layout; writes
  `ceiling.csv` with the attainable success rate within T_max = 150 and shortest-solution lengths.
* `python sb3_check.py --impl {numpy,sb3} --task 4 0 --budget 600000 --eval-every 50000 --seed 42` —
  reference check of the NumPy PPO against Stable-Baselines3 with matched hyperparameters
  (needs `pip install torch stable-baselines3 gymnasium`). Uses the paper-v1 code in
  `reference_v1/` (code at tag paper-v1).

## Seeds and reproducibility

* The run seed `s` drives network initialisation, action sampling and layout draws. Evaluation
  uses a separate generator (`s + 1,000,000`), so the evaluation schedule does not change
  training. The random task order uses `s + 2,000,000`.
* Training draws layouts from seeds 0–999. Ξ_train is 0–99 and Ξ_test is 1,000,000–1,000,099,
  which never appear in training.
* Results are deterministic for a given NumPy build and CPU.

## Statistics (`analyze.py`)

Each metric is averaged within a run. The 95% CI is a percentile bootstrap over seeds only
(10,000 resamples). T_strong is reported at τ* ∈ {0.6, 0.7, 0.8} for both greedy and
stochastic evaluation, with these columns:

* the number of seeds that reached τ*
* the median, shown as ">B" when half or more never reach τ*
* the restricted mean with unreached runs set to B, which is a lower bound

## Files

| File | Purpose |
|---|---|
| `lava_env.py` | Environment, layout generator and BFS solvability check |
| `ppo.py` | PPO actor-critic (128-128 tanh), GAE, clipped loss, Adam, grad-norm clip 0.5 |
| `train.py` | One run under one regime, written to JSON |
| `run_all.py` | All runs in parallel |
| `analyze.py` | Tables, figures, summary |

The PPO hyperparameters are lr 3e-4, γ 0.99, λ 0.95, clip 0.2, entropy 0.02, value coefficient
0.5, 4 epochs, minibatch 128, rollouts of 8 envs × 64 steps, Adam ε 1e-5 and max grad norm 0.5.

## Changes from the code behind the first draft

* Episodes that hit the 150-step time limit now bootstrap V(s_T) and are no longer treated
  as terminal.
* Evaluation has its own random generator. Before, it consumed the training generator.
* New regimes: `--order reverse/random` and `warmstart`. New logs record steps and episodes per
  task, plus `final_target_train` and stochastic SR_done.

## Reproducing the first draft's numbers exactly

The tag `paper-v1` is the code that produced the first draft's results (`results/`). It is the
original commit with only a broken docstring in `run_all.py` repaired. To check out that version:

```bash
git checkout paper-v1
python analyze.py
```

The `v2` branch (this code) fixes the issues listed above. Its runs go to `results_v2/` (so far a pilot: 2 seeds per main regime, 1 per control).
`reanalysis_paper_runs/summary.md` is the first draft's own runs re-analysed with the v2 statistics.
