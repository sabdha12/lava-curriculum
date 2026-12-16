"""
ppo.py - Proximal Policy Optimization in pure numpy.

Shared actor-critic MLP: obs -> 128 tanh -> 128 tanh -> {5 logits, 1 value}.
Clipped surrogate objective, GAE, entropy bonus, Adam, global grad-norm clip.
No deep-learning framework needed, so results are reproducible on any PC.
"""
import numpy as np


class ActorCritic:
    def __init__(self, obs_dim, n_actions, hidden=128, rng=None):
        rng = rng or np.random.default_rng()

        def init(fan_in, fan_out, gain):
            a = rng.normal(size=(fan_in, fan_out))
            q, _ = np.linalg.qr(a if fan_in >= fan_out else a.T)   # orthogonal init
            q = q if fan_in >= fan_out else q.T
            return (gain * q[:fan_in, :fan_out]).astype(np.float32)

        g = np.sqrt(2.0)
        self.p = {
            "W1": init(obs_dim, hidden, g), "b1": np.zeros(hidden, np.float32),
            "W2": init(hidden, hidden, g), "b2": np.zeros(hidden, np.float32),
            "Wp": init(hidden, n_actions, 0.01), "bp": np.zeros(n_actions, np.float32),
            "Wv": init(hidden, 1, 1.0), "bv": np.zeros(1, np.float32),
        }

    def forward(self, x):
        p = self.p
        h1 = np.tanh(x @ p["W1"] + p["b1"])
        h2 = np.tanh(h1 @ p["W2"] + p["b2"])
        logits = h2 @ p["Wp"] + p["bp"]
        v = (h2 @ p["Wv"] + p["bv"])[:, 0]
        return logits, v, (x, h1, h2)

    @staticmethod
    def log_softmax(logits):
        z = logits - logits.max(1, keepdims=True)
        return z - np.log(np.exp(z).sum(1, keepdims=True))

    def act(self, x, rng, greedy=False):
        logits, v, _ = self.forward(x)
        logp = self.log_softmax(logits)
        if greedy:
            a = logp.argmax(1)
        else:
            u = rng.random((len(x), 1))
            a = (np.exp(logp).cumsum(1) < u).sum(1)
            a = np.minimum(a, logp.shape[1] - 1)
        return a, logp[np.arange(len(x)), a], v

    def loss_and_grads(self, x, a, old_logp, adv, ret, clip, ent_coef, vf_coef):
        B = len(x)
        logits, v, (x, h1, h2) = self.forward(x)
        logp = self.log_softmax(logits)
        prob = np.exp(logp)
        idx = np.arange(B)
        ratio = np.exp(logp[idx, a] - old_logp)
        s1, s2 = ratio * adv, np.clip(ratio, 1 - clip, 1 + clip) * adv
        ent = -(prob * logp).sum(1)
        loss = (-np.minimum(s1, s2).mean() + vf_coef * 0.5 * ((v - ret) ** 2).mean()
                - ent_coef * ent.mean())
        # d loss / d logits
        live = (s1 <= s2) | ((ratio > 1 - clip) & (ratio < 1 + clip))
        g_lpa = -(adv * ratio * live) / B
        g_logits = -prob * g_lpa[:, None]
        g_logits[idx, a] += g_lpa
        g_logits += ent_coef * prob * (logp + ent[:, None]) / B
        g_v = (vf_coef * (v - ret) / B)[:, None]
        p = self.p
        g = {"Wp": h2.T @ g_logits, "bp": g_logits.sum(0),
             "Wv": h2.T @ g_v, "bv": g_v.sum(0)}
        gz2 = (g_logits @ p["Wp"].T + g_v @ p["Wv"].T) * (1 - h2 ** 2)
        g["W2"], g["b2"] = h1.T @ gz2, gz2.sum(0)
        gz1 = (gz2 @ p["W2"].T) * (1 - h1 ** 2)
        g["W1"], g["b1"] = x.T @ gz1, gz1.sum(0)
        stats = {"loss": float(loss), "entropy": float(ent.mean()),
                 "clipfrac": float((np.abs(ratio - 1) > clip).mean())}
        return loss, g, stats


class Adam:
    def __init__(self, params, lr=3e-4, eps=1e-5, b1=0.9, b2=0.999):
        self.lr, self.eps, self.b1, self.b2, self.t = lr, eps, b1, b2, 0
        self.m = {k: np.zeros_like(v) for k, v in params.items()}
        self.v = {k: np.zeros_like(v) for k, v in params.items()}

    def step(self, params, grads, max_norm=0.5):
        norm = np.sqrt(sum(float((g ** 2).sum()) for g in grads.values()))
        scale = min(1.0, max_norm / (norm + 1e-8))
        self.t += 1
        for k in params:
            g = grads[k] * scale
            self.m[k] = self.b1 * self.m[k] + (1 - self.b1) * g
            self.v[k] = self.b2 * self.v[k] + (1 - self.b2) * g * g
            mh = self.m[k] / (1 - self.b1 ** self.t)
            vh = self.v[k] / (1 - self.b2 ** self.t)
            params[k] -= (self.lr * mh / (np.sqrt(vh) + self.eps)).astype(np.float32)


def gae(rewards, values, dones, last_value, gamma, lam):
    """rewards/values/dones: (T, N). Returns advantages, returns (T, N)."""
    T = len(rewards)
    adv = np.zeros_like(rewards)
    last = np.zeros(rewards.shape[1], np.float32)
    for t in reversed(range(T)):
        nv = last_value if t == T - 1 else values[t + 1]
        nonterm = 1.0 - dones[t]
        delta = rewards[t] + gamma * nv * nonterm - values[t]
        last = delta + gamma * lam * nonterm * last
        adv[t] = last
    return adv, adv + values


class PPO:
    def __init__(self, obs_dim, n_actions, rng, lr=3e-4, gamma=0.99, lam=0.95,
                 clip=0.2, ent_coef=0.02, vf_coef=0.5, epochs=4, minibatch=128,
                 hidden=128):
        self.net = ActorCritic(obs_dim, n_actions, hidden, rng)
        self.opt = Adam(self.net.p, lr)
        self.rng = rng
        self.gamma, self.lam, self.clip = gamma, lam, clip
        self.ent_coef, self.vf_coef = ent_coef, vf_coef
        self.epochs, self.minibatch = epochs, minibatch

    def update(self, obs, actions, logp, adv, ret):
        n = len(obs)
        stats = {}
        for _ in range(self.epochs):
            perm = self.rng.permutation(n)
            for s in range(0, n, self.minibatch):
                i = perm[s:s + self.minibatch]
                a = adv[i]
                a = (a - a.mean()) / (a.std() + 1e-8)
                _, g, stats = self.net.loss_and_grads(
                    obs[i], actions[i], logp[i], a, ret[i],
                    self.clip, self.ent_coef, self.vf_coef)
                self.opt.step(self.net.p, g)
        return stats
