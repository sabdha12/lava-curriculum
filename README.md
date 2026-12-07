# LavaCurriculumEnv: curriculum pacing experiments

Code for *Curriculum Learning for Progressive Skill Acquisition in a Custom
Reinforcement Learning Environment*.

## Requirements

Python 3.9+ with `numpy` and `matplotlib` (`pip install numpy matplotlib`).
`gymnasium` is optional; when it is installed, the environment subclasses `gymnasium.Env`.
PPO is implemented in plain NumPy, so no PyTorch or GPU is needed.

## Files

| File | What it does |
|---|---|
| `lava_env.py` | The 16-task environment, layout generator, and BFS solvability check |
| `ppo.py` | PPO (actor-critic MLP, GAE, clipped objective, Adam) in NumPy |
| `train.py` | Trains one agent under one regime (`direct`, `fixed`, `threshold`, `mixed`) |
| `run_all.py` | Runs all experiments in parallel and skips runs that are already finished |
| `analyze.py` | Builds the paper's tables, figures, and a results summary |

## Reproduce the paper

```bash
python run_all.py all --workers 4      # sanity + 20 main + 12 sensitivity runs
python analyze.py                      # writes paper_outputs/
```

On one CPU core a 2M-step run takes about 2–3 minutes, so all 34 runs take about
35 minutes on 2 cores. Results go to `results/`, and the tables and figures go to
`paper_outputs/`.

A single run looks like this:

```bash
python train.py --regime threshold --seed 42 --budget 2000000
```

## Environment summary

* **Stages:** 1 reach the goal, 2 avoid lava, 3 key and door, 4 full task. Each has 4 difficulty levels, giving 16 tasks.
* **Observation (255):** an egocentric 7×7 view (lava, wall or out-of-grid, closed door, goal, key), the relative offsets to the goal, key, and door, task flags, and the key and door state.
* **Actions:** up, down, left, right, and interact (pick up the key, or unlock the door).
* **Reward:** −0.002 per step, +1 for the goal, −1 for lava, +0.25 for picking up the key the first time, +0.35 for unlocking the door the first time. Episodes are capped at 150 steps.
* **Layout seeds:** training uses a pool of 1,000 seeds. Evaluation uses 100 of them (Ξ_train) plus 100 unseen seeds (Ξ_test). Every layout passes a BFS solvability check.
