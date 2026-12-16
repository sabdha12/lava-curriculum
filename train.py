"""
train.py - trains one PPO agent under one regime and saves a JSON log.

Regimes
    direct      all steps on the target task
    fixed       sequential curriculum, rho*B/(K-1) steps per non-target task
    threshold   sequential curriculum, advance when the moving-window training
                success on the current task reaches tau
    mixed       every episode: target w.p. 0.5, else a uniform non-target task
    warmstart   warm_steps on one easy task (default M_{1,0}), then the target
    teacher     automatic curriculum, Teacher-Student (Matiisen et al., 2020),
                "Window" variant: every episode picks one of all 16 tasks,
                eps-greedy (eps=0.1) on the absolute slope of that task's last
                W_t=20 episode successes (learning progress); untried tasks first

--order (fixed / threshold only)
    forward     (1,0), (1,1), ..., (4,2), then the target   [paper default]
    reverse     (4,2), (4,1), ..., (1,0), then the target   [hard -> easy]
    random      the 15 non-target tasks in a random order (drawn per seed),
                then the target

    python train.py --regime threshold --seed 42 --budget 2000000
    python train.py --regime fixed --order reverse --seed 42

Every environment step on every task counts toward the budget.
Training randomness (`rng`) and evaluation randomness (`eval_rng`) are separate,
so how often you evaluate does not change the training run.
Writes <out>/<name>_s<seed>.json.
"""
import argparse, json, os, time
from collections import deque, Counter
import numpy as np

from lava_env import (LavaCurriculumEnv, TASKS, TARGET, OBS_DIM, N_ACTIONS,
                      EVAL_TRAIN_SEEDS, EVAL_TEST_SEEDS, TRAIN_POOL)
from ppo import PPO, gae

N_ENVS = 8
ROLLOUT = 512                    # total steps per update (64 per env)
REGIMES = ("direct", "fixed", "threshold", "mixed", "warmstart", "teacher")
ORDERS = ("forward", "reverse", "random")


# ------------------------------------------------------------ evaluation
def evaluate(net, task, seeds, greedy, rng):
    """One episode per layout seed, all run in parallel. Returns a 0/1 array."""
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


def build_schedule(regime, order, seed, target, warm_task):
    """Ordered list of tasks trained before (and ending with) the target."""
    if regime == "direct":
        return [target]
    if regime == "warmstart":
        return [warm_task, target]
    pre = [t for t in TASKS if t != target]
    if order == "reverse":
        pre = pre[::-1]
    elif order == "random":
        perm = np.random.default_rng(seed + 2_000_000).permutation(len(pre))
        pre = [pre[i] for i in perm]
    return pre + [target]


# ------------------------------------------------------------ training
def train(regime, seed, budget, rho=0.5, tau=0.6, window=40, e_min=40,
          eval_every=50_000, name=None, out_dir="results", verbose=True,
          target=TARGET, order="forward", warm_task=(1, 0), warm_steps=137_000):
    assert regime in REGIMES and order in ORDERS
    rng = np.random.default_rng(seed)
    eval_rng = np.random.default_rng(seed + 1_000_000)
    agent = PPO(OBS_DIM, N_ACTIONS, rng)
    target = tuple(target)
    sched = build_schedule(regime, order, seed, target, tuple(warm_task))
    K = len(sched)
    sequential = regime in ("fixed", "threshold", "warmstart")
    non_target = [t for t in TASKS if t != target]
    stage_final = {(j, 3) for j in (1, 2, 3)} - {target}
    k = 0
    alloc = warm_steps if regime == "warmstart" else rho * budget / max(1, len(TASKS) - 1)

    lp_hist = {tk: deque(maxlen=20) for tk in TASKS}     # teacher: recent successes per task
    lp_eps = 0.1

    def learning_progress(tk):
        h = lp_hist[tk]
        if len(h) < 2:
            return np.inf
        y = np.asarray(h, float); x = np.arange(len(y), dtype=float)
        x -= x.mean()
        return abs(float((x * (y - y.mean())).sum() / (x * x).sum()))

    def pick_task():
        if regime == "teacher":
            if rng.random() < lp_eps:
                return TASKS[int(rng.integers(len(TASKS)))]
            v = np.array([learning_progress(tk) for tk in TASKS])
            best = np.flatnonzero(v == v.max())
            return TASKS[int(best[int(rng.integers(len(best)))])]
        if regime == "mixed":
            return target if rng.random() < 0.5 else non_target[int(rng.integers(len(non_target)))]
        return sched[k]

    envs = [LavaCurriculumEnv(*sched[0], seed_pool=TRAIN_POOL) for _ in range(N_ENVS)]
    obs = np.stack([e.reset(seed=int(rng.integers(1 << 31)),
                            options={"task": pick_task()})[0] for e in envs])

    log = {"regime": regime, "order": order, "seed": seed, "budget": budget, "rho": rho,
           "tau": tau, "target": list(target), "schedule": [list(t) for t in sched],
           "warm_task": list(warm_task) if regime == "warmstart" else None,
           "warm_steps": warm_steps if regime == "warmstart" else None,
           "curve": [], "stage_curve": [], "sr_done": {}, "sr_done_stoch": {},
           "task_entry_step": {str(sched[0]): 0}}
    steps_by_task, episodes_by_task = Counter(), Counter()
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
                steps_by_task[str(e.task)] += 1
                b_rew[s, i] = r
                if term or trunc:
                    b_done[s, i] = 1.0
                    if trunc and not term:   # time limit, not a true end: bootstrap V(final obs)
                        b_rew[s, i] += agent.gamma * agent.net.forward(o[None])[1][0]
                    episodes_by_task[str(e.task)] += 1
                    if regime == "teacher":
                        lp_hist[e.task].append(float(info["success"]))
                    if regime == "threshold" and e.task == sched[k]:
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
        if regime in ("fixed", "warmstart") and k < K - 1 and steps_on_task >= alloc:
            advance = True
        if regime == "threshold" and k < K - 1 and len(ep_window) >= max(window, e_min) \
                and np.mean(ep_window) >= tau:
            advance = True
        if advance:
            if sched[k] in stage_final:          # leaving a stage's hardest task: record SR_done
                j = str(sched[k][0])
                log["sr_done"][j] = float(evaluate(agent.net, sched[k], EVAL_TRAIN_SEEDS, True, eval_rng).mean())
                log["sr_done_stoch"][j] = float(evaluate(agent.net, sched[k], EVAL_TRAIN_SEEDS, False, eval_rng).mean())
            k += 1
            steps_on_task = 0
            ep_window.clear()
            log["task_entry_step"][str(sched[k])] = t
            obs = np.stack([e.reset(options={"task": sched[k]})[0] for e in envs])

        # ---- periodic evaluation (target + hardest task of every stage)
        if t >= next_eval or t >= budget:
            next_eval += eval_every
            g = evaluate(agent.net, target, EVAL_TRAIN_SEEDS, True, eval_rng).mean()
            st = evaluate(agent.net, target, EVAL_TRAIN_SEEDS, False, eval_rng).mean()
            per_stage = {j: float(evaluate(agent.net, (j, 3), EVAL_TRAIN_SEEDS, True, eval_rng).mean())
                         for j in (1, 2, 3)}
            cur = str(sched[k]) if sequential else regime
            log["curve"].append({"step": t, "greedy": float(g), "stochastic": float(st), "task": cur})
            log["stage_curve"].append({"step": t, **{str(j): v for j, v in per_stage.items()}, "4": float(g)})
            if verbose:
                print(f"[{name or regime} s{seed}] {t:>9,} steps  task={cur}  target greedy={g:.2f} "
                      f"stoch={st:.2f}  stages={[round(v, 2) for v in per_stage.values()]}"
                      f"  {time.time() - t0:.0f}s", flush=True)

    # ---- final evaluation
    final = {}
    for j in (1, 2, 3, 4):
        task = (j, 3)
        final[str(j)] = {"greedy": evaluate(agent.net, task, EVAL_TRAIN_SEEDS, True, eval_rng).tolist(),
                         "stochastic": evaluate(agent.net, task, EVAL_TRAIN_SEEDS, False, eval_rng).tolist()}
    log["final_train"] = final
    log["final_target_train"] = {
        "greedy": evaluate(agent.net, target, EVAL_TRAIN_SEEDS, True, eval_rng).tolist(),
        "stochastic": evaluate(agent.net, target, EVAL_TRAIN_SEEDS, False, eval_rng).tolist()}
    log["final_test"] = {"greedy": evaluate(agent.net, target, EVAL_TEST_SEEDS, True, eval_rng).tolist(),
                         "stochastic": evaluate(agent.net, target, EVAL_TEST_SEEDS, False, eval_rng).tolist()}
    log["final_task_reached"] = str(sched[k])
    log["steps_by_task"] = dict(steps_by_task)
    log["episodes_by_task"] = dict(episodes_by_task)
    log["wall_time_s"] = time.time() - t0

    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{name or regime}_s{seed}.json")
    with open(path, "w") as f:
        json.dump(log, f)
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--regime", required=True, choices=REGIMES)
    ap.add_argument("--order", default="forward", choices=ORDERS)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--budget", type=int, default=2_000_000)
    ap.add_argument("--rho", type=float, default=0.5)
    ap.add_argument("--tau", type=float, default=0.6)
    ap.add_argument("--warm-steps", type=int, default=137_000)
    ap.add_argument("--target", type=int, nargs=2, default=list(TARGET))
    ap.add_argument("--eval-every", type=int, default=50_000)
    ap.add_argument("--name", default=None)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    print(train(a.regime, a.seed, a.budget, a.rho, a.tau, eval_every=a.eval_every,
                name=a.name, out_dir=a.out, target=tuple(a.target), order=a.order,
                warm_steps=a.warm_steps))
