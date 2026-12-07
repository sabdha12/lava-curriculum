git init
git add .
git commit -m "Add environment, PPO code, experiment runner and results"
git branch -M main
git remote add origin https://github.com/YOURNAME/lava-curriculum.git
git pull origin main --allow-unrelated-histories
git push -u origin main"""
run_all.py - runs every experiment in the paper, in parallel.

    python run_all.py sanity        # Section V-B sanity checks (run first)
    python run_all.py main          # 4 regimes x 5 seeds  (Tables IV-VII)
    python run_all.py sensitivity   # rho / tau sweeps, 3 seeds
    python run_all.py all           # everything above
Options: --budget 2000000  --workers 4  --seeds 42 101 202 303 404

Finished runs are skipped, so you can stop and restart at any time.
Then run:  python analyze.py
"""
import argparse, os
from multiprocessing import Pool

MAIN_SEEDS = [42, 101, 202, 303, 404]
SENS_SEEDS = [42, 101, 202]


def _job(kw):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from train import train
    path = os.path.join(kw["out_dir"], f"{kw.get('name') or kw['regime']}_s{kw['seed']}.json")
    if os.path.exists(path):
        return path + " (already done)"
    return train(**kw)


def jobs(which, budget, seeds):
    J = []
    if which in ("sanity", "all"):
        J.append(dict(regime="direct", seed=42, budget=200_000, eval_every=10_000,
                      target=(1, 0), name="sanity_1_0", out_dir="results/sanity"))
        J.append(dict(regime="direct", seed=42, budget=budget, eval_every=50_000,
                      target=(4, 0), name="sanity_4_0", out_dir="results/sanity"))
    if which in ("main", "all"):
        for r in ("direct", "fixed", "threshold", "mixed"):
            for s in seeds:
                J.append(dict(regime=r, seed=s, budget=budget, out_dir="results/main"))
    if which in ("sensitivity", "all"):
        for rho in (0.25, 0.75):
            for s in SENS_SEEDS:
                J.append(dict(regime="fixed", seed=s, budget=budget, rho=rho,
                              name=f"fixed_rho{rho}", out_dir="results/sensitivity"))
        for tau in (0.5, 0.8):
            for s in SENS_SEEDS:
                J.append(dict(regime="threshold", seed=s, budget=budget, tau=tau,
                              name=f"threshold_tau{tau}", out_dir="results/sensitivity"))
    return J


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["sanity", "main", "sensitivity", "all"])
    ap.add_argument("--budget", type=int, default=2_000_000)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--seeds", type=int, nargs="+", default=MAIN_SEEDS)
    a = ap.parse_args()
    J = jobs(a.which, a.budget, a.seeds)
    print(f"{len(J)} runs on {a.workers} worker(s)")
    with Pool(a.workers) as pool:
        for res in pool.imap_unordered(_job, J):
            print("done:", res, flush=True)
