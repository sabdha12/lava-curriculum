"""sb3_check.py - reference check of the NumPy PPO against Stable-Baselines3.

Trains Direct on one task with (a) the paper's NumPy PPO (committed code,
train.train) and (b) SB3 PPO with matched hyperparameters, and evaluates
both with the SAME evaluate() function on the 100 Xi_train layouts.

    python sb3_check.py --impl sb3   --task 1 0 --budget 100000 --eval-every 10000 --seed 42
    python sb3_check.py --impl numpy --task 4 0 --budget 600000 --eval-every 50000 --seed 42

Matched: shared 2x128 tanh trunk with linear policy/value heads, orthogonal
init (gains sqrt2 / 0.01 / 1), 8 envs x 64 steps, lr 3e-4, gamma 0.99,
GAE 0.95, clip 0.2, ent 0.02, vf 0.5, 4 epochs, minibatch 128,
grad-norm 0.5, Adam eps 1e-5, per-minibatch advantage normalisation.
Known differences (SB3 defaults kept): SB3 bootstraps the value at
time-limit truncation; its value loss is vf_coef*MSE (NumPy: vf_coef*0.5*MSE).
"""
import argparse, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "reference_v1"))
from lava_env import LavaCurriculumEnv, EVAL_TRAIN_SEEDS, TRAIN_POOL
from train import evaluate


def run_numpy(task, budget, eval_every, seed, out):
    from train import train
    path = train("direct", seed, budget, eval_every=eval_every, target=task,
                 name=f"numpy_{task[0]}_{task[1]}", out_dir=out, verbose=False)
    d = json.load(open(path))
    return [(c["step"], c["greedy"], c["stochastic"]) for c in d["curve"]], d["wall_time_s"]


def run_sb3(task, budget, eval_every, seed, out):
    import torch, torch.nn as nn
    torch.set_num_threads(1)
    from stable_baselines3 import PPO
    from stable_baselines3.common.vec_env import DummyVecEnv
    from stable_baselines3.common.torch_layers import BaseFeaturesExtractor
    from stable_baselines3.common.callbacks import BaseCallback

    class Trunk(BaseFeaturesExtractor):
        def __init__(self, space):
            super().__init__(space, 128)
            self.net = nn.Sequential(nn.Linear(space.shape[0], 128), nn.Tanh(),
                                     nn.Linear(128, 128), nn.Tanh())
        def forward(self, x):
            return self.net(x)

    def make(i):
        def f():
            e = LavaCurriculumEnv(*task, seed_pool=TRAIN_POOL)
            return e
        return f
    venv = DummyVecEnv([make(i) for i in range(8)])
    venv.seed(seed)
    model = PPO("MlpPolicy", venv, learning_rate=3e-4, n_steps=64, batch_size=128,
                n_epochs=4, gamma=0.99, gae_lambda=0.95, clip_range=0.2, ent_coef=0.02,
                vf_coef=0.5, max_grad_norm=0.5, seed=seed, verbose=0, device="cpu",
                policy_kwargs=dict(features_extractor_class=Trunk, net_arch=dict(pi=[], vf=[]),
                                   ortho_init=True, activation_fn=nn.Tanh,
                                   optimizer_kwargs=dict(eps=1e-5)))

    class Net:          # adapter so train.evaluate() can drive the SB3 policy
        def act(self, x, rng, greedy=False):
            with torch.no_grad():
                dist = model.policy.get_distribution(torch.as_tensor(x, dtype=torch.float32))
                logits = dist.distribution.logits
                a = logits.argmax(1) if greedy else dist.distribution.sample()
            return a.numpy(), None, None

    rng = np.random.default_rng(seed + 1)
    curve = []

    class Eval(BaseCallback):
        def __init__(self):
            super().__init__(); self.next = eval_every
        def _on_step(self):
            if self.num_timesteps >= self.next:
                self.next += eval_every
                g = evaluate(Net(), task, EVAL_TRAIN_SEEDS, True, rng).mean()
                s = evaluate(Net(), task, EVAL_TRAIN_SEEDS, False, rng).mean()
                curve.append((self.num_timesteps, float(g), float(s)))
            return True
    t0 = time.time()
    model.learn(total_timesteps=budget, callback=Eval())
    return curve, time.time() - t0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--impl", choices=["numpy", "sb3"], required=True)
    ap.add_argument("--task", type=int, nargs=2, required=True)
    ap.add_argument("--budget", type=int, required=True)
    ap.add_argument("--eval-every", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    a = ap.parse_args()
    task = tuple(a.task)
    out = os.path.join(HERE, "sb3_results")
    os.makedirs(out, exist_ok=True)
    fn = run_numpy if a.impl == "numpy" else run_sb3
    curve, wall = fn(task, a.budget, a.eval_every, a.seed, out)
    res = dict(impl=a.impl, task=task, budget=a.budget, seed=a.seed, wall_s=wall, curve=curve)
    with open(os.path.join(out, f"{a.impl}_{task[0]}_{task[1]}_s{a.seed}.json"), "w") as f:
        json.dump(res, f)
    print(a.impl, task, a.seed, f"{wall:.0f}s", curve[-3:], flush=True)
