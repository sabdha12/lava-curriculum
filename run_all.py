"""
run_all.py - runs the experiments, in parallel, skipping finished runs.

    python run_all.py main          # 4 paper regimes x seeds
    python run_all.py controls      # reverse / random order, warm-start only
    python run_all.py ordering      # main + controls together, interleaved by seed
    python run_all.py teacher       # automatic curriculum (Teacher-Student) baseline
    python run_all.py difficulty    # Direct on each of the 16 tasks (0.5M steps, 2 seeds)
    python run_all.py sanity        # Direct on M_{1,0} and M_{4,0}
    python run_all.py sensitivity   # rho / tau sweeps (3 seeds)
    python run_all.py all           # main + controls + difficulty + sanity, interleaved by seed
Options: --budget 2000000  --workers 7  --seeds ...  --out results_v2

Stop with Ctrl+C at any time; run the same command again to continue.
Then run:  python analyze.py
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")          # one core per run
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import argparse
from multiprocessing import Pool

SEEDS = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]   # 10 seeds; add 1010 1111 ... with --seeds
SENS_SEEDS = [42, 101, 202]
DIFF_SEEDS = [42, 101]
DIFF_BUDGET = 500_000
TASKS = [(i, d) for i in range(1, 5) for d in range(4)]


def _job(kw):
    from train import train
    path = os.path.join(kw["out_dir"], f"{kw.get('name') or kw['regime']}_s{kw['seed']}.json")
    if os.path.exists(path):
        return path + " (already done)"
    return train(verbose=False, **kw)


def jobs(which, budget, seeds, out):
    groups = []                       # one list per seed index, interleaved later
    def add(i, **kw):
        while len(groups) <= i:
            groups.append([])
        groups[i].append(kw)

    for i, s in enumerate(seeds):
        if which in ("main", "ordering", "all"):
            for r in ("direct", "fixed", "threshold", "mixed"):
                add(i, regime=r, seed=s, budget=budget, out_dir=f"{out}/main")
        if which in ("controls", "ordering", "all"):
            add(i, regime="fixed", order="reverse", seed=s, budget=budget,
                name="fixed_reverse", out_dir=f"{out}/controls")
            add(i, regime="fixed", order="random", seed=s, budget=budget,
                name="fixed_random", out_dir=f"{out}/controls")
            add(i, regime="threshold", order="random", seed=s, budget=budget,
                name="threshold_random", out_dir=f"{out}/controls")
            add(i, regime="warmstart", seed=s, budget=budget,
                name="warmstart", out_dir=f"{out}/controls")
    if which == "teacher":                # automatic-curriculum baseline (Teacher-Student)
        for i, s in enumerate(seeds):
            add(i, regime="teacher", seed=s, budget=budget, out_dir=f"{out}/main")
    if which in ("difficulty", "all"):
        for j, s in enumerate(DIFF_SEEDS):
            for (st, d) in TASKS:
                add(j + 1, regime="direct", seed=s, budget=DIFF_BUDGET, target=(st, d),
                    name=f"direct_{st}_{d}", out_dir=f"{out}/difficulty")
    if which in ("sanity", "all"):
        add(0, regime="direct", seed=42, budget=200_000, eval_every=10_000,
            target=(1, 0), name="sanity_1_0", out_dir=f"{out}/sanity")
        add(0, regime="direct", seed=42, budget=budget, target=(4, 0),
            name="sanity_4_0", out_dir=f"{out}/sanity")
    if which == "sensitivity":            # not part of "all" (3 extra hours)
        for i, s in enumerate(SENS_SEEDS):
            for rho in (0.25, 0.75):
                add(len(seeds) + i, regime="fixed", seed=s, budget=budget, rho=rho,
                    name=f"fixed_rho{rho}", out_dir=f"{out}/sensitivity")
            for tau in (0.5, 0.8):
                add(len(seeds) + i, regime="threshold", seed=s, budget=budget, tau=tau,
                    name=f"threshold_tau{tau}", out_dir=f"{out}/sensitivity")
    return [kw for g in groups for kw in g]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["main", "controls", "ordering", "teacher", "difficulty", "sanity", "sensitivity", "all"])
    ap.add_argument("--budget", type=int, default=2_000_000)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--seeds", type=int, nargs="+", default=SEEDS)
    ap.add_argument("--out", default="results_v2")
    a = ap.parse_args()
    J = jobs(a.which, a.budget, a.seeds, a.out)
    print(f"{len(J)} runs on {a.workers} worker(s)", flush=True)
    with Pool(a.workers) as pool:
        for n, res in enumerate(pool.imap_unordered(_job, J), 1):
            print(f"done {n}/{len(J)}: {res}", flush=True)
