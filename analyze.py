"""
analyze.py - turns results/*.json into the paper's tables, figures and a summary.

    python analyze.py
Outputs (in ./paper_outputs):
    results_tables.tex   filled LaTeX tables (same labels as the paper)
    summary.md           every number needed to write the results text
    fig_layouts.png, fig_target_curve.png, fig_per_stage.png, fig_forgetting.png
"""
import glob, json, os
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from lava_env import (make_layout, rejection_rates, SPECS, TASKS, TRAIN_POOL,
                      EVAL_TEST_SEEDS, LAVA, WALL, GOAL, KEY, DOOR_CLOSED)

OUT = "paper_outputs"
REGIMES = ["direct", "fixed", "threshold", "mixed"]
LABEL = {"direct": "Direct", "fixed": "Progressive-Fixed",
         "threshold": "Progressive-Threshold", "mixed": "Mixed-Replay"}
SHORT = {"direct": "Direct", "fixed": "Prog.-Fixed",
         "threshold": "Prog.-Thresh.", "mixed": "Mixed-Replay"}
COLOR = {"direct": "#257de0", "fixed": "#f47230", "threshold": "#00b894", "mixed": "#f2a600"}
STYLE = {"direct": "-", "fixed": "--", "threshold": "-.", "mixed": ":"}
MARK = {"direct": "o", "fixed": "s", "threshold": "^", "mixed": "D"}
TAU_STAR = 0.80
RNG = np.random.default_rng(0)


# --------------------------------------------------------------- stats
def iqm(x):
    x = np.sort(np.asarray(x, float).ravel())
    n = len(x)
    lo, hi = int(np.floor(0.25 * n)), int(np.ceil(0.75 * n))
    return float(x[lo:hi].mean()) if hi > lo else float(x.mean())


def iqm_ci(scores, n_boot=5000):
    """Mean with a 95% stratified bootstrap CI (resample seeds, then episodes
    within each seed). scores: (n_seeds, n_episodes) or (n_seeds,).
    (Name kept for compatibility; IQM is unsuitable for 0/1 outcomes.)"""
    s = np.asarray(scores, float)
    if s.ndim == 1:
        s = s[:, None]
    n_s, n_e = s.shape
    boots = np.empty(n_boot)
    for b in range(n_boot):
        rows = s[RNG.integers(0, n_s, n_s)]
        if n_e > 1:
            rows = np.take_along_axis(rows, RNG.integers(0, n_e, rows.shape), 1)
        boots[b] = rows.mean()
    return float(s.mean()), float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))


def fmt(m, lo, hi, d=2):
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


# ---------------------------------------------------------------- load
def load(folder):
    runs = defaultdict(list)
    for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
        r = json.load(open(p))
        name = os.path.basename(p).rsplit("_s", 1)[0]
        runs[name].append(r)
    for v in runs.values():
        v.sort(key=lambda r: r["seed"])
    return runs


def t_strong(run):
    for c in run["curve"]:
        if c["greedy"] >= TAU_STAR:
            return c["step"]
    return None


def forgetting(run):
    R = {j: np.mean(run["final_train"][j]["greedy"]) for j in run["final_train"]}
    F = {j: run["sr_done"][j] - R[j] for j in run["sr_done"]}
    return F


def stage_entry(run):
    """step at which each stage was entered (first task of the stage)."""
    ent = {}
    for task, step in run["task_entry_step"].items():
        st = int(task.strip("()").split(",")[0])
        ent[st] = min(ent.get(st, step), step)
    return ent


# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    main_runs = load("results/main")
    sens = load("results/sensitivity")
    sanity = load("results/sanity")
    budget = main_runs["direct"][0]["budget"]
    n_seeds = len(main_runs["direct"])
    md, tex = [], []

    # ---- Table: main results
    md.append(f"# Results summary\n\nBudget {budget:,} steps, {n_seeds} seeds, "
              f"mean [95% stratified bootstrap CI]. tau* = {TAU_STAR}.\n")
    md.append("## Main results (greedy evaluation)\n")
    md.append("| Regime | SR_final | SR_final (stoch.) | T_strong (M steps) | reached | F_bar | |J| | SR_gen | SR_gen (stoch.) |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    rows = []
    for r in REGIMES:
        R = main_runs[r]
        srf = iqm_ci([x["final_train"]["4"]["greedy"] for x in R])
        srf_s = iqm_ci([x["final_train"]["4"]["stochastic"] for x in R])
        gen = iqm_ci([x["final_test"]["greedy"] for x in R])
        gen_s = iqm_ci([x["final_test"]["stochastic"] for x in R])
        ts = [t_strong(x) for x in R]
        reached = sum(t is not None for t in ts)
        tsv = [(t if t is not None else budget) / 1e6 for t in ts]
        tsc = iqm_ci(tsv)
        ts_cell = (fmt(*tsc) + f" ({reached}/{len(R)})") if reached else f"n.r.\\ (0/{len(R)})"
        if r in ("fixed", "threshold"):
            Fs = [forgetting(x) for x in R]
            fbar = iqm_ci([np.mean(list(f.values())) for f in Fs])
            js = [len(f) for f in Fs]
            j_cell = str(js[0]) if min(js) == max(js) else f"{min(js)}--{max(js)}"
            f_cell = fmt(*fbar)
        else:
            f_cell, j_cell = "--", "--"
        rows.append(f"{LABEL[r]} & {fmt(*srf)} & {ts_cell} & {f_cell} & {j_cell} & {fmt(*gen)} \\\\")
        md.append(f"| {LABEL[r]} | {fmt(*srf)} | {fmt(*srf_s)} | {ts_cell.replace(chr(92)+' ', ' ')} | "
                  f"{reached}/{len(R)} | {f_cell} | {j_cell} | {fmt(*gen)} | {fmt(*gen_s)} |")
    tex.append(r"""\begin{table}[t]
\centering
\caption{PPO Results on \texttt{LavaCurriculumEnv} (%s Steps per Run, Mean [95\%% CI] over %s Seeds). $T_{\text{strong}}$ in Millions of Steps; Runs That Never Reach $\tau^*$ Count as $B$; (Reached/Total).}
\label{tab:exp_results}
\resizebox{\columnwidth}{!}{%%
\begin{tabular}{@{}lccccc@{}}
\toprule
\textbf{Configuration} & \textbf{SR$_{\text{final}}$} & \textbf{T$_{\text{strong}}$} & \textbf{$\overline{\text{F}}$} & \textbf{$|\mathcal{J}|$} & \textbf{SR$_{\text{gen}}$} \\
\midrule
%s
\bottomrule
\end{tabular}%%
}
\end{table}
""" % (f"{budget/1e6:g}M", ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"][n_seeds] if n_seeds <= 10 else n_seeds, "\n".join(rows)))

    # ---- Table: per-stage retention
    md.append("\n## Per-stage end-of-training success R_j (greedy, hardest task of each stage)\n")
    md.append("| Regime | Stage 1 | Stage 2 | Stage 3 | Stage 4 (target) |\n|---|---|---|---|---|")
    rows = []
    for r in REGIMES:
        cells = [fmt(*iqm_ci([x["final_train"][str(j)]["greedy"] for x in main_runs[r]])) for j in (1, 2, 3, 4)]
        rows.append(f"{SHORT[r]} & " + " & ".join(cells) + r" \\")
        md.append(f"| {LABEL[r]} | " + " | ".join(cells) + " |")
    tex.append(r"""\begin{table}[t]
\centering
\caption{End-of-Training Success on the Hardest Task of Each Stage ($R_j$, Greedy, $\Xi_{\text{train}}$). Mean [95\% CI] over Five Seeds.}
\label{tab:perstage}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}lcccc@{}}
\toprule
\textbf{Regime} & \textbf{St.\,1} & \textbf{St.\,2} & \textbf{St.\,3} & \textbf{St.\,4 (target)} \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}%
}
\end{table}
""")

    # ---- forgetting detail
    md.append("\n## Forgetting per stage (SR_done - R_j), per seed\n")
    for r in ("fixed", "threshold"):
        for x in main_runs[r]:
            f = forgetting(x)
            md.append(f"- {LABEL[r]} seed {x['seed']}: SR_done={ {k: round(v, 2) for k, v in x['sr_done'].items()} }, "
                      f"F={ {k: round(v, 2) for k, v in f.items()} }")

    # ---- Table: threshold progression
    md.append("\n## Progressive-Threshold: steps per stage (thousands)\n")
    rows = []
    for x in main_runs["threshold"]:
        ent = stage_entry(x)
        cells = []
        for st in (1, 2, 3, 4):
            if st not in ent:
                cells.append("--")
                continue
            end = ent.get(st + 1, x["budget"])
            cells.append(f"{(end - ent[st]) / 1e3:.0f}")
        fin = x["final_task_reached"].replace(" ", "")
        rows.append(f"{x['seed']} & " + " & ".join(cells) + f" & ${fin}$ \\\\")
        md.append(f"- seed {x['seed']}: stage steps(k) = {cells}, final task {fin}, "
                  f"entered target at step {x['task_entry_step'].get('(4, 3)')}")
    tex.append(r"""\begin{table}[t]
\centering
\caption{\texttt{Progressive-Threshold}: Environment Steps (Thousands) Spent on Each Stage, per Seed. ``--'' = Stage Not Reached.}
\label{tab:progress}
\footnotesize\setlength{\tabcolsep}{3pt}
\begin{tabular}{@{}lccccc@{}}
\toprule
\textbf{Seed} & \textbf{St.\,1} & \textbf{St.\,2} & \textbf{St.\,3} & \textbf{St.\,4} & \textbf{Final task} \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}
\end{table}
""")

    # ---- Table: task parameters + rejection rates
    rej = rejection_rates(np.concatenate([TRAIN_POOL, EVAL_TEST_SEEDS]))
    rows = []
    md.append("\n## Task parameters and BFS rejection rates\n")
    for (i, d) in TASKS:
        s = SPECS[(i, d)]
        dist = "--" if s["max_dist"] is None else str(s["max_dist"])
        rows.append(f"{i} & {d} & ${s['size']}\\times{s['size']}$ & {s['lava']} & "
                    f"{'yes' if s['keydoor'] else 'no'} & {dist} & {rej[(i, d)]:.1f} \\\\")
        md.append(f"- ({i},{d}): {s['size']}x{s['size']}, lava {s['lava']}, key/door {s['keydoor']}, "
                  f"max goal dist {dist}, rejected {rej[(i, d)]:.1f}%")
    tex.append(r"""\begin{table}[t]
\centering
\caption{Task Parameters for Each Stage and Difficulty Level. Max.\ Dist.\ Is the Largest Start--Goal Manhattan Distance; Rej.\ Is the Share of Generated Layouts Rejected as Unsolvable.}
\label{tab:tasks}
\footnotesize\setlength{\tabcolsep}{3pt}
\begin{tabular}{@{}ccccccc@{}}
\toprule
\textbf{Stage} & $d$ & \textbf{Grid} & \textbf{Lava} & \textbf{Key/door} & \textbf{Max.\ dist.} & \textbf{Rej.\,(\%)} \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}
\end{table}
""")

    # ---- sanity checks
    md.append("\n## Sanity checks (Direct on an easy target)\n")
    for name, R in sorted(sanity.items()):
        x = R[0]
        ts = t_strong(x)
        md.append(f"- {name}: first step with greedy SR >= {TAU_STAR}: {ts}; final greedy SR "
                  f"{np.mean(x['final_test']['greedy']):.2f} (test layouts)")

    # ---- sensitivity
    md.append("\n## Sensitivity (3 seeds; default rows use seeds 42/101/202 of the main runs)\n")
    md.append("| Variant | SR_final | T_strong (M) | reached | F_bar |\n|---|---|---|---|---|")
    variants = [("fixed, rho=0.25", sens.get("fixed_rho0.25")),
                ("fixed, rho=0.5 (default)", [x for x in main_runs["fixed"] if x["seed"] in (42, 101, 202)]),
                ("fixed, rho=0.75", sens.get("fixed_rho0.75")),
                ("threshold, tau=0.5", sens.get("threshold_tau0.5")),
                ("threshold, tau=0.6 (default)", [x for x in main_runs["threshold"] if x["seed"] in (42, 101, 202)]),
                ("threshold, tau=0.8", sens.get("threshold_tau0.8"))]
    for name, R in variants:
        if not R:
            md.append(f"| {name} | (not run) | | | |")
            continue
        srf = iqm_ci([x["final_train"]["4"]["greedy"] for x in R])
        ts = [t_strong(x) for x in R]
        reached = sum(t is not None for t in ts)
        tsc = iqm_ci([(t or R[0]["budget"]) / 1e6 for t in ts])
        fb = iqm_ci([np.mean(list(forgetting(x).values())) for x in R])
        md.append(f"| {name} | {fmt(*srf)} | {fmt(*tsc)} | {reached}/{len(R)} | {fmt(*fb)} |")

    # ---- wall time
    wt = [x["wall_time_s"] for r in REGIMES for x in main_runs[r]]
    md.append(f"\nWall time per main run: mean {np.mean(wt):.0f}s, total {np.sum(wt)/60:.1f} min.\n")

    open(os.path.join(OUT, "results_tables.tex"), "w").write("\n".join(tex))
    open(os.path.join(OUT, "summary.md"), "w").write("\n".join(md))
    figures(main_runs)
    print("\n".join(md))


# ------------------------------------------------------------- figures
def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#9c9c9c")
    ax.spines["bottom"].set_color("#9c9c9c")
    ax.tick_params(colors="#555555", labelsize=8)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)


def _curve_band(runs, key_fn):
    steps = [c["step"] for c in runs[0]["curve"]]
    vals = np.array([[key_fn(r, i) for i in range(len(steps))] for r in runs])
    m, lo, hi = [], [], []
    for i in range(len(steps)):
        a, b, c = iqm_ci(vals[:, i], n_boot=1000)
        m.append(a); lo.append(b); hi.append(c)
    return np.array(steps) / 1e6, np.array(m), np.array(lo), np.array(hi)


def figures(main_runs):
    plt.rcParams.update({"font.family": "serif", "font.size": 9})

    # Fig: target-task learning curves
    fig, ax = plt.subplots(figsize=(3.5, 2.4))
    for r in REGIMES:
        x, m, lo, hi = _curve_band(main_runs[r], lambda run, i: run["curve"][i]["greedy"])
        ax.fill_between(x, lo, hi, color=COLOR[r], alpha=0.15, linewidth=0)
        ax.plot(x, m, STYLE[r], color=COLOR[r], linewidth=1.6, label=LABEL[r],
                marker=MARK[r], markevery=8, markersize=4)
    ax.axhline(TAU_STAR, color="#9c9c9c", linewidth=0.8, linestyle=(0, (2, 2)))
    ax.text(0.02, TAU_STAR + 0.02, r"$\tau^*=0.8$", fontsize=7, color="#555555")
    ax.set_xlabel("Total steps, all tasks counted (M)")
    ax.set_ylabel("Target (4,3) success (greedy)")
    ax.set_ylim(0, 1.02)
    _style(ax)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_target_curve.png"), dpi=300)
    plt.close(fig)

    # Fig: per-stage curves, one panel per regime
    fig, axes = plt.subplots(2, 2, figsize=(3.5, 3.2), sharex=True, sharey=True)
    stage_col = {"1": "#257de0", "2": "#f47230", "3": "#00b894", "4": "#f2a600"}
    stage_sty = {"1": "-", "2": "--", "3": "-.", "4": ":"}
    for ax, r in zip(axes.ravel(), REGIMES):
        for j in ("1", "2", "3", "4"):
            x, m, _, _ = _curve_band(main_runs[r], lambda run, i, j=j: run["stage_curve"][i][j])
            ax.plot(x, m, stage_sty[j], color=stage_col[j], linewidth=1.3, label=f"Stage {j} ($d$=3)")
        ax.set_title(LABEL[r], fontsize=8)
        ax.set_ylim(0, 1.02)
        _style(ax)
    for ax in axes[1]:
        ax.set_xlabel("Steps (M)", fontsize=8)
    for ax in axes[:, 0]:
        ax.set_ylabel("Success (greedy)", fontsize=8)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(os.path.join(OUT, "fig_per_stage.png"), dpi=300)
    plt.close(fig)

    # Fig: forgetting per stage
    fig, ax = plt.subplots(figsize=(3.5, 2.2))
    width = 0.36
    for o, r in zip((-width / 2, width / 2), ("fixed", "threshold")):
        Fs = [forgetting(x) for x in main_runs[r]]
        for j in (1, 2, 3):
            v = [f[str(j)] for f in Fs if str(j) in f]
            if not v:
                continue
            ax.bar(j + o, np.mean(v), width - 0.04, color=COLOR[r],
                   label=LABEL[r] if j == 1 else None)
            ax.scatter(np.full(len(v), j + o), v, s=10, color="#333333", zorder=3, linewidths=0)
    ax.axhline(0, color="#9c9c9c", linewidth=0.8)
    ax.set_xticks([1, 2, 3], ["Stage 1", "Stage 2", "Stage 3"])
    ax.set_ylabel(r"Forgetting $F_j$")
    _style(ax)
    ax.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_forgetting.png"), dpi=300)
    plt.close(fig)

    # Fig: example layouts
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap(["#ffffff", "#555555", "#f47230", "#00b894", "#f2a600", "#257de0", "#cce3fd"])
    fig, axes = plt.subplots(1, 4, figsize=(7.0, 2.2))
    for ax, st in zip(axes, (1, 2, 3, 4)):
        grid, agent, goal, key, door, _ = make_layout(st, 3, 7)
        ax.imshow(grid, cmap=cmap, vmin=0, vmax=6)
        ax.text(agent[1], agent[0], "A", ha="center", va="center", fontsize=8, weight="bold")
        if goal: ax.text(goal[1], goal[0], "G", ha="center", va="center", fontsize=7, color="white")
        if key: ax.text(key[1], key[0], "K", ha="center", va="center", fontsize=7)
        if door: ax.text(door[1], door[0], "D", ha="center", va="center", fontsize=7, color="white")
        n = grid.shape[0]
        ax.set_xticks(np.arange(-0.5, n), minor=True)
        ax.set_yticks(np.arange(-0.5, n), minor=True)
        ax.grid(which="minor", color="#dddddd", linewidth=0.4)
        ax.tick_params(which="both", length=0, labelbottom=False, labelleft=False)
        ax.set_title(f"Stage {st}, $d$=3 ({n}$\\times${n})", fontsize=8)
    fig.text(0.5, 0.02, "A agent   G goal   K key   D locked door   orange: lava   grey: wall",
             ha="center", fontsize=7, color="#333333")
    fig.tight_layout(rect=(0, 0.07, 1, 0.97))
    fig.savefig(os.path.join(OUT, "fig_layouts.png"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
