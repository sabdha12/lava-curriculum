"""
analyze.py - turns results/*.json into tables, figures and a summary.

    python analyze.py                          # reads ./results_v2, writes ./paper_outputs_v2
    python analyze.py --results ../lava_curriculum/results --out reanalysis_v1

Statistics
  * Every metric is first averaged within a seed (one number per run), then the
    95% CI is a percentile bootstrap over seeds only (10,000 resamples). Episodes
    within a seed are not resampled: the 100 evaluation layouts are fixed, so
    the seed is the unit of replication.
  * Differences vs Direct use an independent bootstrap of both groups.
  * T_strong(tau*) is reported for tau* in {0.6, 0.7, 0.8}: reached/total,
    median over all seeds (censored runs count as "> B"; the median is only
    finite when more than half the seeds reach tau*), and the restricted mean
    with censored runs set to B (a lower bound on the true mean).
"""
import argparse, glob, json, os
from collections import defaultdict
import numpy as np

TAUS = (0.6, 0.7, 0.8)
N_BOOT = 10_000
RNG = np.random.default_rng(0)

LABEL = {"direct": "Direct", "fixed": "Progressive-Fixed", "threshold": "Progressive-Threshold",
         "mixed": "Mixed-Tasks", "teacher": "Teacher-Student (auto)", "fixed_reverse": "Fixed, reverse order",
         "fixed_random": "Fixed, random order", "threshold_random": "Threshold, random order",
         "warmstart": "Warm-start only (M1,0 then target)"}
MAIN = ["direct", "fixed", "threshold", "mixed", "teacher"]
CONTROLS = ["fixed_reverse", "fixed_random", "threshold_random", "warmstart"]
SEQUENTIAL = {"fixed", "threshold", "fixed_reverse", "fixed_random", "threshold_random"}


# --------------------------------------------------------------- stats
def boot_ci(per_seed):
    x = np.asarray(per_seed, float)
    if len(x) == 1:
        return float(x[0]), float("nan"), float("nan")
    b = x[RNG.integers(0, len(x), (N_BOOT, len(x)))].mean(1)
    return float(x.mean()), float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))


def boot_diff(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    da = a[RNG.integers(0, len(a), (N_BOOT, len(a)))].mean(1)
    db = b[RNG.integers(0, len(b), (N_BOOT, len(b)))].mean(1)
    d = da - db
    return float(a.mean() - b.mean()), float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))


def fmt(m, lo, hi, d=2):
    if np.isnan(lo):
        return f"{m:.{d}f}"
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


# ---------------------------------------------------------------- load
def load(folder):
    runs = defaultdict(list)
    for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
        r = json.load(open(p))
        runs[os.path.basename(p).rsplit("_s", 1)[0]].append(r)
    for v in runs.values():
        v.sort(key=lambda r: r["seed"])
    return runs


def target_final(run, mode="greedy"):
    if "final_target_train" in run:
        return np.mean(run["final_target_train"][mode])
    return np.mean(run["final_train"]["4"][mode])


def t_strong(run, tau, mode="greedy"):
    for c in run["curve"]:
        if c[mode] >= tau:
            return c["step"]
    return None


def forgetting(run, key="sr_done", mode="greedy"):
    R = {j: np.mean(run["final_train"][j][mode]) for j in run["final_train"]}
    return {j: run[key][j] - R[j] for j in run.get(key, {})}


def tstrong_cell(R, tau, mode="greedy"):
    B = R[0]["budget"]
    ts = [t_strong(x, tau, mode) for x in R]
    n = sum(t is not None for t in ts)
    vals = np.array([t if t is not None else np.inf for t in ts], float)
    med = np.median(vals)
    med_s = f"{med / 1e6:.2f}" if np.isfinite(med) else f">{B / 1e6:g}"
    rm = boot_ci(np.minimum(vals, B) / 1e6)
    return f"{n}/{len(R)}", med_s, fmt(*rm)


def pre_target_breakdown(run):
    """Steps (k) on stages 1-3, on stage-4 tasks before the target, and on the target."""
    if "steps_by_task" in run:
        s = run["steps_by_task"]
        tgt = str(tuple(run.get("target", (4, 3))))
        s13 = sum(v for k, v in s.items() if int(k.strip("()").split(",")[0]) < 4)
        s4pre = sum(v for k, v in s.items() if k.startswith("(4") and k != tgt)
        return s13 / 1e3, s4pre / 1e3, s.get(tgt, 0) / 1e3
    ent = run["task_entry_step"]          # v1 logs: derive from entry steps
    e40, e43 = ent.get("(4, 0)"), ent.get("(4, 3)")
    if e40 is None or e43 is None:
        return None
    return e40 / 1e3, (e43 - e40) / 1e3, (run["budget"] - e43) / 1e3


# ---------------------------------------------------------------- report
def report(res_dir, out):
    os.makedirs(out, exist_ok=True)
    groups = {}
    for sub in ("main", "controls"):
        groups.update(load(os.path.join(res_dir, sub)))
    order = [r for r in MAIN + CONTROLS if r in groups]
    md = []
    n = {r: len(groups[r]) for r in order}
    B = groups[order[0]][0]["budget"]
    md.append(f"# Results summary ({res_dir})\n")
    md.append(f"Budget {B:,} steps. Seeds per regime: " + ", ".join(f"{LABEL[r]} {n[r]}" for r in order)
              + ". Mean [95% CI], percentile bootstrap over seeds only.\n")

    for mode in ("greedy", "stochastic"):
        md.append(f"\n## Final success, {mode} evaluation\n")
        md.append("| Regime | SR_final (target, Xi_train) | SR_gen (target, Xi_test) | R_1 | R_2 | R_3 |")
        md.append("|---|---|---|---|---|---|")
        for r in order:
            R = groups[r]
            cells = [fmt(*boot_ci([target_final(x, mode) for x in R])),
                     fmt(*boot_ci([np.mean(x["final_test"][mode]) for x in R]))]
            cells += [fmt(*boot_ci([np.mean(x["final_train"][str(j)][mode]) for x in R])) for j in (1, 2, 3)]
            md.append(f"| {LABEL[r]} | " + " | ".join(cells) + " |")

    md.append("\n## Difference from Direct (greedy), mean [95% CI]\n")
    md.append("| Regime | dSR_final | dSR_gen | dSR_final (stoch.) |\n|---|---|---|---|")
    D = groups.get("direct")
    if D:
        for r in order:
            if r == "direct":
                continue
            R = groups[r]
            c1 = fmt(*boot_diff([target_final(x) for x in R], [target_final(x) for x in D]))
            c2 = fmt(*boot_diff([np.mean(x["final_test"]["greedy"]) for x in R],
                                [np.mean(x["final_test"]["greedy"]) for x in D]))
            c3 = fmt(*boot_diff([target_final(x, "stochastic") for x in R],
                                [target_final(x, "stochastic") for x in D]))
            md.append(f"| {LABEL[r]} | {c1} | {c2} | {c3} |")

    for mode in ("greedy", "stochastic"):
        md.append(f"\n## T_strong on the target ({mode} evaluation, all steps counted, M steps)\n")
        md.append("Reached = seeds whose evaluated target success ever hit tau* within the budget. "
                  "Median over all seeds (\">B\" when half or more never reach it). "
                  "Restricted mean: censored runs set to B, so it is a lower bound.\n")
        md.append("| Regime | " + " | ".join(f"tau*={t}: reached / median / restricted mean" for t in TAUS) + " |")
        md.append("|---|" + "---|" * len(TAUS))
        for r in order:
            md.append(f"| {LABEL[r]} | " + " | ".join(" / ".join(tstrong_cell(groups[r], t, mode)) for t in TAUS) + " |")

    md.append("\n## Forgetting (sequential regimes): F_bar = mean_j (SR_done_j - R_j), greedy\n")
    md.append("| Regime | F_1 | F_2 | F_3 | F_bar |\n|---|---|---|---|---|")
    for r in order:
        if r not in SEQUENTIAL:
            continue
        Fs = [forgetting(x) for x in groups[r]]
        cells = []
        for j in ("1", "2", "3"):
            v = [f[j] for f in Fs if j in f]
            cells.append(fmt(*boot_ci(v)) if v else "--")
        cells.append(fmt(*boot_ci([np.mean(list(f.values())) for f in Fs if f])))
        md.append(f"| {LABEL[r]} | " + " | ".join(cells) + " |")
    md.append("\nSR_done at the moment each stage was left (greedy), mean over seeds:")
    for r in order:
        if r in SEQUENTIAL:
            Rr = groups[r]
            md.append(f"- {LABEL[r]}: " + ", ".join(
                f"stage {j}: {np.mean([x['sr_done'][j] for x in Rr if j in x['sr_done']]):.2f}"
                for j in ("1", "2", "3") if any(j in x["sr_done"] for x in Rr)))

    md.append("\n## Where the steps went (thousands): stages 1-3 / stage-4 tasks before the target / target\n")
    for r in order:
        rows = [pre_target_breakdown(x) for x in groups[r]]
        rows = [x for x in rows if x is not None]
        if not rows:
            continue
        a = np.array(rows)
        md.append(f"- {LABEL[r]}: stages 1-3 {a[:,0].min():.0f}-{a[:,0].max():.0f} (mean {a[:,0].mean():.0f}); "
                  f"stage-4 pre-target {a[:,1].min():.0f}-{a[:,1].max():.0f} (mean {a[:,1].mean():.0f}); "
                  f"all pre-target {(a[:,0]+a[:,1]).min():.0f}-{(a[:,0]+a[:,1]).max():.0f}; "
                  f"target {a[:,2].min():.0f}-{a[:,2].max():.0f} (share {a[:,2].mean()/B*1e3:.2f})")
    if "threshold" in groups:
        md.append("\nProgressive-Threshold per seed (k steps: stage 1, 2, 3, stage-4 pre-target, target; target entry step):")
        for x in groups["threshold"]:
            ent = x["task_entry_step"]
            st = {}
            for task, step in ent.items():
                s_ = int(task.strip("()").split(",")[0]); st[s_] = min(st.get(s_, step), step)
            e43 = ent.get("(4, 3)")
            cells = [f"{(st[s+1]-st[s])/1e3:.0f}" if s in st and s+1 in st else "--" for s in (1, 2, 3)]
            if e43 is not None and 4 in st:
                cells += [f"{(e43-st[4])/1e3:.0f}", f"{(x['budget']-e43)/1e3:.0f}"]
            md.append(f"- seed {x['seed']}: " + ", ".join(cells) + f"; entered target at {e43}")

    if "threshold_random" in groups:
        md.append("\nThreshold, random order: final task reached per seed: " + ", ".join(
            f"{x['seed']}:{x['final_task_reached']}" for x in groups["threshold_random"]))

    # ---- difficulty validation
    diff = load(os.path.join(res_dir, "difficulty"))
    if diff:
        md.append("\n## Difficulty validation: Direct training on each task alone (0.5M steps)\n")
        md.append("Success on that task's own Xi_train layouts at the end of training; T at tau* in M steps (median, reached/total).\n")
        md.append("| Task | n | SR greedy | SR stoch. | T_0.6 greedy | T_0.8 greedy | T_0.8 stoch. |")
        md.append("|---|---|---|---|---|---|---|")
        for (i, d) in [(i, d) for i in range(1, 5) for d in range(4)]:
            R = diff.get(f"direct_{i}_{d}")
            if not R:
                continue
            def tc(tau, mode):
                c = tstrong_cell(R, tau, mode)
                return f"{c[1]} ({c[0]})"
            md.append(f"| ({i},{d}) | {len(R)} | {fmt(*boot_ci([target_final(x) for x in R]))} | "
                      f"{fmt(*boot_ci([target_final(x, 'stochastic') for x in R]))} | "
                      f"{tc(0.6,'greedy')} | {tc(0.8,'greedy')} | {tc(0.8,'stochastic')} |")

    sens = load(os.path.join(res_dir, "sensitivity"))
    if sens:
        md.append("\n## Sensitivity (3 seeds)\n")
        md.append("| Variant | SR_final | T_0.8 reached / median / restr. mean | F_bar |\n|---|---|---|---|")
        base = {k: [x for x in groups.get(k, []) if x["seed"] in (42, 101, 202)] for k in ("fixed", "threshold")}
        for name, R in [("fixed rho=0.25", sens.get("fixed_rho0.25")), ("fixed rho=0.5", base["fixed"]),
                        ("fixed rho=0.75", sens.get("fixed_rho0.75")), ("threshold tau=0.5", sens.get("threshold_tau0.5")),
                        ("threshold tau=0.6", base["threshold"]), ("threshold tau=0.8", sens.get("threshold_tau0.8"))]:
            if not R:
                continue
            md.append(f"| {name} | {fmt(*boot_ci([target_final(x) for x in R]))} | "
                      f"{' / '.join(tstrong_cell(R, 0.8))} | "
                      f"{fmt(*boot_ci([np.mean(list(forgetting(x).values())) for x in R]))} |")

    san = load(os.path.join(res_dir, "sanity"))
    if san:
        md.append("\n## Sanity checks\n")
        for k, R in sorted(san.items()):
            x = R[0]
            md.append(f"- {k}: first eval with greedy SR>=0.8 at {t_strong(x, 0.8)}; "
                      f"final test greedy {np.mean(x['final_test']['greedy']):.2f}, stoch {np.mean(x['final_test']['stochastic']):.2f}")

    wt = [x["wall_time_s"] for r in order for x in groups[r]]
    md.append(f"\nWall time per 2M-step run: mean {np.mean(wt):.0f}s.\n")
    text = "\n".join(md)
    open(os.path.join(out, "summary.md"), "w", encoding="utf-8").write(text)
    try:
        figures(groups, order, out)
    except Exception as e:                     # figures are optional
        print("figures skipped:", e)
    print(text)


def figures(groups, order, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "serif", "font.size": 9})
    colors = plt.cm.tab10.colors
    for keys, fname in ((MAIN, "fig_target_curve.png"), (order, "fig_target_curve_all.png")):
        fig, ax = plt.subplots(figsize=(3.5 if keys is MAIN else 5.5, 2.6))
        for c, r in zip(colors, [k for k in keys if k in groups]):
            R = groups[r]
            L = min(len(x["curve"]) for x in R)
            x = np.array([c_["step"] for c_ in R[0]["curve"][:L]]) / 1e6
            v = np.array([[c_["greedy"] for c_ in run["curve"][:L]] for run in R])
            ci = np.array([boot_ci(v[:, i])[1:] for i in range(L)])
            ax.fill_between(x, ci[:, 0], ci[:, 1], color=c, alpha=0.15, linewidth=0)
            ax.plot(x, v.mean(0), color=c, linewidth=1.4, label=f"{LABEL[r]} (n={len(R)})")
        ax.axhline(0.8, color="#999", lw=0.8, ls=":")
        ax.set_xlabel("Total steps, all tasks counted (M)")
        ax.set_ylabel("Target (4,3) success (greedy)")
        ax.set_ylim(0, 1.02)
        ax.legend(fontsize=6, frameon=False, loc="lower right")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        fig.tight_layout()
        fig.savefig(os.path.join(out, fname), dpi=300)
        plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results_v2")
    ap.add_argument("--out", default="paper_outputs_v2")
    a = ap.parse_args()
    report(a.results, a.out)
