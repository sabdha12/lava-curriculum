"""
train.py - trains one PPO agent under one regime and saves a JSON log.

Regimes: direct | fixed | threshold | mixed
    python train.py --regime threshold --seed 42 --budget 2000000

Every environment step on every task counts toward the budget.
Writes results/<name>.json with learning curves, per-stage retention,
forgetting, generalization outcomes, and stage-progression times.
"""
import argparse, json, os, time
from collections import deque
import numpy as np

from lava_env import (LavaCurriculumEnv, TASKS, TARGET, OBS_DIM, N_ACTIONS,
                      EVAL_TRAIN_SEEDS, EVAL_TEST_SEEDS, TRAIN_POOL)
from ppo import PPO, gae

N_ENVS = 8
ROLLOUT = 512                    # total steps per update (64 per env)
STAGE_FINAL = {(j, 3) for j in (1, 2, 3)}


# ------------------------------------------------------------ evaluation
def evaluate(net, task, seeds, greedy, rng):
    """One episode per layout seed, all run in parallel. Returns 0/1 array."""
    envs = [LavaCurriculumEnv(*task) for _ in seeds]
    obs = np.stack([e.reset(options={"layout_seed": int(s)})[0] for e, s in zip(envs, seeds)])
    active = np.ones(len(seeds), bool)
    success = np.zeros(len(seeds), np.int8)
    while active.any():
        idx = np.flatnonzero(active)
        a, _, _ = net.act(obs[idx], rng, greedy=greedy)
        for j, act in zip(idx, a):
            o, _, term, trunc, info = envs[j].step(int(act))
            obs[j] = o
            if term or trunc:
                active[j] = False
                success[j] = info["success"]
    return success


# ------------------------------------------------------------ training
def train(regime, seed, budget, rho=0.5, tau=0.6, window=40, e_min=40,
          eval_every=50_000, name=None, out_dir="results", verbose=True, target=TARGET):
    """target: task Direct trains on and that is tracked as the target (sanity checks use (1,0), (4,0))."""
    rng = np.random.default_rng(seed)
    agent = PPO(OBS_DIM, N_ACTIONS, rng)
    K = len(TASKS)
    k = 0 if regime in ("fixed", "threshold") else K - 1
    if regime == "direct":
        k = TASKS.index(target)     # current task index
    fixed_alloc = rho * budget / (K - 1)

    def pick_task():
        if regime == "mixed":
            return target if rng.random() < 0.5 else TASKS[int(rng.integers(K - 1))]
        return TASKS[k]

    envs = [LavaCurriculumEnv(*TASKS[k], seed_pool=TRAIN_POOL) for _ in range(N_ENVS)]
    obs = np.stack([e.reset(seed=int(rng.integers(1 << 31)),
                            options={"task": pick_task()})[0] for e in envs])

    log = {"regime": regime, "seed": seed, "budget": budget, "rho": rho, "tau": tau,
           "curve": [], "stage_curve": [], "sr_done": {}, "task_entry_step": {str(TASKS[k]): 0}}
    t, steps_on_task, ep_window = 0, 0, deque(maxlen=window)
    next_eval, t0 = eval_every, time.time()
    T = ROLLOUT // N_ENVS

    while t < budget:
        b_obs = np.zeros((T, N_ENVS, OBS_DIM), np.float32)
        b_act = np.zeros((T, N_ENVS), np.int64)
        b_logp = np.zeros((T, N_ENVS), np.float32)
        b_val = np.zeros((T, N_ENVS), np.float32)
        b_rew = np.zeros((T, N_ENVS), np.float32)
        b_done = np.zeros((T, N_ENVS), np.float32)
        for s in range(T):
            a, lp, v = agent.net.act(obs, rng)
            b_obs[s], b_act[s], b_logp[s], b_val[s] = obs, a, lp, v
            for i, e in enumerate(envs):
                o, r, term, trunc, info = e.step(int(a[i]))
                b_rew[s, i] = r
                if term or trunc:
                    b_done[s, i] = 1.0
                    if regime == "threshold" and e.task == TASKS[k]:
                        ep_window.append(info["success"])
                    o, _ = e.reset(options={"task": pick_task()})
                obs[i] = o
        t += ROLLOUT
        steps_on_task += ROLLOUT
        _, _, last_v = agent.net.act(obs, rng)
        adv, ret = gae(b_rew, b_val, b_done, last_v, agent.gamma, agent.lam)
        agent.update(b_obs.reshape(-1, OBS_DIM), b_act.ravel(), b_logp.ravel(),
                     adv.ravel(), ret.ravel())

        # ---- curriculum pacing
        advance = False
        if regime == "fixed" and k < K - 1 and steps_on_task >= fixed_alloc:
            advance = True
        if regime == "threshold" and k < K - 1 and len(ep_window) >= max(window, e_min) \
                and np.mean(ep_window) >= tau:
            advance = True
        if advance:
            if TASKS[k] in STAGE_FINAL:          # leaving a stage: record SR_done
                sr = evaluate(agent.net, TASKS[k], EVAL_TRAIN_SEEDS, True, rng).mean()
                log["sr_done"][str(TASKS[k][0])] = float(sr)
            k += 1
            steps_on_task = 0
            ep_window.clear()
            log["task_entry_step"][str(TASKS[k])] = t
            obs = np.stack([e.reset(options={"task": TASKS[k]})[0] for e in envs])

        # ---- periodic evaluation (target + hardest task of every stage)
        if t >= next_eval or t >= budget:
            next_eval += eval_every
            g = evaluate(agent.net, target, EVAL_TRAIN_SEEDS, True, rng).mean()
            st = evaluate(agent.net, target, EVAL_TRAIN_SEEDS, False, rng).mean()
            per_stage = {j: float(evaluate(agent.net, (j, 3), EVAL_TRAIN_SEEDS, True, rng).mean())
                         for j in (1, 2, 3)}
            log["curve"].append({"step": t, "greedy": float(g), "stochastic": float(st),
                                 "task": str(TASKS[k]) if regime in ("fixed", "threshold") else regime})
            log["stage_curve"].append({"step": t, **{str(j): v for j, v in per_stage.items()}, "4": float(g)})
            if verbose:
                print(f"[{name or regime} s{seed}] {t:>9,} steps  task={TASKS[k] if regime in ('fixed','threshold') else regime}"
                      f"  target greedy={g:.2f} stoch={st:.2f}  stages={[round(v, 2) for v in per_stage.values()]}"
                      f"  {time.time() - t0:.0f}s", flush=True)

    # ---- final evaluation
    final = {}
    for j in (1, 2, 3, 4):
        task = (j, 3)
        final[str(j)] = {"greedy": evaluate(agent.net, task, EVAL_TRAIN_SEEDS, True, rng).tolist(),
                         "stochastic": evaluate(agent.net, task, EVAL_TRAIN_SEEDS, False, rng).tolist()}
    log["final_train"] = final
    log["final_test"] = {"greedy": evaluate(agent.net, target, EVAL_TEST_SEEDS, True, rng).tolist(),
                         "stochastic": evaluate(agent.net, target, EVAL_TEST_SEEDS, False, rng).tolist()}
    log["final_task_reached"] = str(TASKS[k]) if regime in ("fixed", "threshold") else str(target)
    log["wall_time_s"] = time.time() - t0

    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{name or regime}_s{seed}.json")
    with open(path, "w") as f:
        json.dump(log, f)
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--regime", required=True, choices=["direct", "fixed", "threshold", "mixed"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--budget", type=int, default=2_000_000)
    ap.add_argument("--rho", type=float, default=0.5)
    ap.add_argument("--tau", type=float, default=0.6)
    ap.add_argument("--eval-every", type=int, default=50_000)
    ap.add_argument("--name", default=None)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    print(train(a.regime, a.seed, a.budget, a.rho, a.tau, eval_every=a.eval_every,
                name=a.name, out_dir=a.out))
