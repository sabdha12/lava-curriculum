# Corrected paper sections (fixes for the seven "what is wrong" items)

The LaTeX source is not in the folder; only the PDF and `ref.bib` are. So the fixes below are
replacement text and tables to paste in, section by section. Every number comes from the
paper's own five runs per regime (seeds 42, 101, 202, 303, 404, B = 2M). They were
re-analysed with `lava_curriculum_v2/analyze.py`; the full output is in
`reanalysis_paper_runs/summary.md`. No new experiments are needed for anything here, except
the Mixed-Tasks step share in item 4 (see that item).

Rename throughout: **Mixed-Replay → Mixed-Tasks** (text, Algorithm 1, tables, figure legends).

---

## Item 1 and 2: speed and final-success claims

### Abstract (replace from "Both progressive regimes end with..." to the end)

> Under greedy evaluation, both progressive regimes end with slightly higher target-task
> success than direct training (0.81–0.82 against 0.75). Under stochastic evaluation, every
> regime ends at 0.93–0.94, so most of the greedy gap reflects how often a deterministic
> policy loops, not what was learned. Threshold pacing reached every target-success level we
> tested (0.6, 0.7 and 0.8, greedy or stochastic) in the fewest total steps, counting all
> stages. Fixed pacing was not faster than direct training except at the greedy 0.8 level,
> which lies at direct training's final plateau. Mixed task sampling retains earlier skills
> best (0.98 and 0.82 greedy success on stages 1 and 2) but at a cost in greedy target-task
> success.

### Section V-C, first bullet "Final performance and convergence (RQ1, RQ2)" (replace whole bullet)

> **Final performance (RQ1).** Under greedy evaluation, Progressive-Threshold ends at
> SR_final = 0.82 [0.80, 0.83] and Progressive-Fixed at 0.81 [0.77, 0.84]. Direct ends at
> 0.75 [0.70, 0.80] and Mixed-Tasks at 0.70 [0.66, 0.73] (Table V). The difference from Direct
> is +0.07 [0.02, 0.12] for Threshold and +0.06 [−0.00, 0.12] for Fixed. Under stochastic
> evaluation, all four regimes end at 0.93–0.94, and every difference from Direct lies within
> [−0.01, 0.03]. A curriculum therefore does not raise how well the target task is learned
> within the budget. It raises greedy success, which penalises policies that loop between
> two cells.
>
> **Convergence speed (RQ2).** Table VIII gives the number of total steps, counting all
> tasks, until target success first reaches τ* ∈ {0.6, 0.7, 0.8}. Progressive-Threshold is the
> fastest at every level and under both evaluation modes. Its greedy medians are 0.55M, 1.00M
> and 1.60M steps, and its stochastic medians are 0.20M, 0.25M and 0.25M.
> Progressive-Fixed is *slower* than Direct at greedy τ* = 0.6 (1.15M against 0.90M) and
> 0.7 (1.35M against 1.25M), and at every stochastic level (0.80–0.90M against 0.60–0.65M).
> Only at greedy τ* = 0.8 does it look faster: all five Fixed seeds crossed 0.8, against one
> Direct seed. That level lies at Direct's final plateau (0.75), so whether a run crosses it
> mostly depends on evaluation noise. When we require success to stay at or above τ* for two
> consecutive evaluations, only two Fixed seeds and no Direct seeds reach greedy 0.8. Fixed
> pacing spends 1M steps on the 15 easier tasks, and on these data that cost is not recovered.
> Mixed-Tasks is second-fastest at the lower levels.

### Section V-D, first paragraph (replace the first three sentences)

> In this testbed, a curriculum helps through its pacing rule rather than through a higher
> final level. Threshold pacing, which spends about 0.14M steps before the target, reached
> every target-success level fastest. Fixed pacing, which spends half the budget on easier
> tasks, did not beat direct training except at the greedy 0.8 level. Under stochastic
> evaluation, all regimes ended at the same target success.

### Section VI, Conclusion (replace from "At a two-million-step budget..." to "...on unseen layouts.")

> At a two-million-step budget, threshold pacing reached every target-success level fastest,
> counting all steps. Fixed pacing was not faster than direct training except at the greedy
> 0.8 level, which sits at direct training's plateau. Greedy target success ended slightly
> higher for both progressive regimes (0.81–0.82 against 0.70–0.75), but stochastic success
> was 0.93–0.94 for every regime. Mixed task sampling kept earlier skills highest (0.98 and
> 0.82 on stages 1 and 2) at a cost in greedy target success, and all regimes lost a similar
> amount on unseen layouts (greedy 0.64–0.71, stochastic 0.88–0.89).

---

## Item 3: Table VII text and table

### Section V-C, replace the sentence "Progressive-Threshold spent only 0.11–0.15M steps on stages 1–3 before entering the target task (Table VII)"

> Progressive-Threshold spent 74–91k steps on stages 1–3, and 113–153k steps on all 15
> non-target tasks before entering the target task (Table VII).

### New Table VII (replaces the old one; the old "St. 4" column counted from (4,0), not from the target)

```latex
\begin{table}[t]
\centering
\caption{\texttt{Progressive-Threshold}: Environment Steps (Thousands) per Seed on Stages 1--3,
on the Stage-4 Tasks Before the Target ($\mathcal{M}_{4,0}$--$\mathcal{M}_{4,2}$), and on the Target $\mathcal{M}_{4,3}$.}
\label{tab:progress}
\footnotesize\setlength{\tabcolsep}{3pt}
\begin{tabular}{@{}lcccccc@{}}
\toprule
\textbf{Seed} & \textbf{St.\,1} & \textbf{St.\,2} & \textbf{St.\,3} & \textbf{St.\,4 pre-target} & \textbf{Target} & \textbf{Target entered} \\
\midrule
42  & 17 & 19 & 41 & 66 & 1858 & 142 \\
101 & 14 & 23 & 37 & 39 & 1887 & 113 \\
202 & 16 & 14 & 60 & 52 & 1858 & 142 \\
303 & 13 & 24 & 40 & 76 & 1847 & 153 \\
404 & 15 & 22 & 48 & 48 & 1866 & 134 \\
\bottomrule
\end{tabular}
\end{table}
```

---

## Item 4: Mixed-Tasks description

### Section III-D, configuration 4 (replace)

> 4) **Mixed-Tasks:** At every episode reset, the task is drawn as follows: with probability
> 0.5 the target task M_target, otherwise one of the other K − 1 = 15 tasks uniformly at
> random. The draw is per episode, not per step. Target episodes are longer (a 12×12 grid with
> a key and a door), so the target receives about 70% of the environment steps. This regime
> uses no replay buffer. It interleaves earlier tasks in the on-policy data.

### Section II-E, last sentence, and Section II-F (wording)

> ...our Mixed-Tasks regime is a uniform-sampling analogue of level replay.
>
> Our Mixed-Tasks configuration tests the simplest form of this idea, interleaving earlier
> curriculum tasks with the target, against sequential progression without interleaving.

### Section V-A bullet (replace)

> • **Mixed-Tasks:** each episode is on the target task (4,3) with probability 0.5, otherwise on
> one of the other 15 tasks chosen uniformly, within the same B-step budget (about 70% of
> steps fall on the target).

### Section V-D (replace "with only half of its experience on the target task")

> ...with about 30% of its steps spent on earlier tasks...

**Note:** the original logs do not record steps per task. The ~70% figure is measured in the two
Mixed-Tasks runs with the corrected code (0.70 in both). Either cite it as "about 70%", or add a
step counter to the paper-v1 code and rerun one seed to confirm it for the exact draft code.

### Also add to Section V-A (unreported settings; reviewers check these)

> We use a value-loss coefficient of 0.5, global gradient-norm clipping at 0.5, Adam with
> ε = 10⁻⁵, orthogonal initialisation, and advantage normalisation per minibatch.

---

## Item 5: code and code availability

What was done in the git repository `lava_curriculum`. Your working copy and your uncommitted
edits were not touched.

* **Tag `paper-v1`**: the exact code behind the draft's numbers. It is commit `a62c955` with one
  repair: the committed `run_all.py` began with stray `git` commands before its docstring and
  could not run. I confirmed that this version reproduces the draft by rerunning
  `threshold` seed 42: its learning curve and stage-entry steps match the draft's log exactly over the first 150k steps, which is all I reran.
* **Branch `v2`** (on top of `paper-v1`) contains:
  * the corrected code: a time-limit bootstrap, and a separate evaluation random generator
  * control regimes: reverse order, random order, and warm-start only
  * the new statistics, with `README.md`, `requirements.txt` and `FINDINGS.md`
  * the pilot runs in `results_v2/` and the re-analysis of the draft's runs
* **Nothing is pushed.** Your `main` branch and your uncommitted edits to `train.py` and
  `run_all.py` are unchanged. To publish, run the commands below. I have not run them,
  because pushing makes the code public:

```powershell
cd C:\Users\sayed\Downloads\lava_curriculum_code\lava_curriculum
```
```powershell
git push origin paper-v1 v2
```

### Replace "Code Availability"

> The environment, training code, seeds, and raw evaluation logs of every run are available at
> https://github.com/sabdha12/lava-curriculum. Tag `paper-v1` reproduces the results reported
> here.

(Make sure the repository is public before you submit. If you also report results from the `v2`
branch, name that tag instead.)

---

## Item 6: statistics

### Section V-B "Statistics" (replace paragraph)

> **Statistics.** Each metric is first averaged over the 100 evaluation layouts within a run,
> giving one value per seed. We report the mean over seeds with a 95% percentile bootstrap
> confidence interval over seeds (10,000 resamples). Episodes are not resampled, because the
> evaluation layouts are fixed and the seed is the unit of replication; resampling episodes
> would understate between-seed variance. For comparisons we report the bootstrap interval of
> the difference from Direct. With five seeds these intervals remain wide, so we treat
> differences whose interval includes zero as unresolved.

### Section III-E, "Convergence speed (RQ2)" (replace)

> • **Convergence speed (RQ2):** T_strong(τ*) = min{t : SR(π_t, M_target) ≥ τ*} for
> τ* ∈ {0.6, 0.7, 0.8}, counting all environment steps on all tasks from the start of training,
> evaluated every 50,000 steps under greedy and stochastic action selection. A run that never
> reaches τ* is censored at B. We report the number of seeds that reached τ* and the median
> over all seeds, which is ">B" when half or more are censored. We do not average censored
> times. Because a single 100-episode evaluation is noisy, a first crossing is an optimistic
> (early) estimate, and near a regime's plateau whether it crosses at all is largely chance.
> We therefore also check a sustained crossing (two consecutive evaluations ≥ τ*).

### New Table V (replaces the old one)

```latex
\begin{table}[t]
\centering
\caption{Final Target-Task Success on $\Xi_{\text{train}}$ (SR$_{\text{final}}$) and Unseen Layouts $\Xi_{\text{test}}$ (SR$_{\text{gen}}$),
Greedy and Stochastic Evaluation, and Forgetting. Mean [95\% Bootstrap CI over Five Seeds].}
\label{tab:exp_results}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}lccccc@{}}
\toprule
& \multicolumn{2}{c}{\textbf{SR$_{\text{final}}$}} & \multicolumn{2}{c}{\textbf{SR$_{\text{gen}}$}} & \\
\cmidrule(lr){2-3}\cmidrule(lr){4-5}
\textbf{Configuration} & \textbf{Greedy} & \textbf{Stoch.} & \textbf{Greedy} & \textbf{Stoch.} & \textbf{$\overline{\text{F}}$ ($|\mathcal{J}|$=3)} \\
\midrule
Direct                & 0.75 [0.70, 0.80] & 0.93 [0.91, 0.94] & 0.64 [0.61, 0.67] & 0.89 [0.87, 0.90] & -- \\
Progressive-Fixed     & 0.81 [0.77, 0.84] & 0.94 [0.93, 0.95] & 0.71 [0.68, 0.74] & 0.88 [0.86, 0.89] & $-$0.02 [$-$0.08, 0.03] \\
Progressive-Threshold & 0.82 [0.80, 0.83] & 0.93 [0.92, 0.94] & 0.71 [0.70, 0.73] & 0.88 [0.86, 0.89] & $-$0.63 [$-$0.66, $-$0.57] \\
Mixed-Tasks           & 0.70 [0.66, 0.73] & 0.94 [0.92, 0.95] & 0.65 [0.63, 0.67] & 0.88 [0.86, 0.90] & -- \\
\midrule
\multicolumn{6}{@{}l}{\textit{Difference from Direct}} \\
Progressive-Fixed     & +0.06 [$-$0.00, 0.12] & +0.01 [$-$0.01, 0.03] & +0.07 [0.03, 0.11] & & \\
Progressive-Threshold & +0.07 [0.02, 0.12]   & +0.00 [$-$0.01, 0.02] & +0.08 [0.04, 0.11] & & \\
Mixed-Tasks           & $-$0.05 [$-$0.12, 0.01] & +0.01 [$-$0.01, 0.03] & +0.01 [$-$0.03, 0.05] & & \\
\bottomrule
\end{tabular}%
}
\end{table}
```

### New Table VIII (time to threshold)

```latex
\begin{table}[t]
\centering
\caption{Total Steps (Millions, All Tasks Counted) Until Target Success First Reaches $\tau^*$:
Seeds Reached / Median over Five Seeds. Censored Runs Count as $>B$; ``$>$2'' = Fewer Than Three Seeds Reached $\tau^*$.}
\label{tab:tstrong}
\footnotesize\setlength{\tabcolsep}{3pt}
\begin{tabular}{@{}lcccccc@{}}
\toprule
& \multicolumn{3}{c}{\textbf{Greedy}} & \multicolumn{3}{c}{\textbf{Stochastic}} \\
\cmidrule(lr){2-4}\cmidrule(lr){5-7}
\textbf{Configuration} & $\tau^*$=0.6 & 0.7 & 0.8 & 0.6 & 0.7 & 0.8 \\
\midrule
Direct                & 5/5, 0.90 & 5/5, 1.25 & 1/5, $>$2 & 5/5, 0.60 & 5/5, 0.65 & 5/5, 0.65 \\
Progressive-Fixed     & 5/5, 1.15 & 5/5, 1.35 & 5/5, 1.80 & 5/5, 0.80 & 5/5, 0.80 & 5/5, 0.90 \\
Progressive-Threshold & 5/5, 0.55 & 5/5, 1.00 & 5/5, 1.60 & 5/5, 0.20 & 5/5, 0.25 & 5/5, 0.25 \\
Mixed-Tasks           & 5/5, 0.65 & 5/5, 1.10 & 2/5, $>$2 & 5/5, 0.35 & 5/5, 0.40 & 5/5, 0.45 \\
\midrule
\multicolumn{7}{@{}l}{\textit{Sustained (two consecutive evaluations $\geq\tau^*$)}} \\
Direct                & 5/5, 1.05 & 5/5, 1.70 & 0/5, $>$2 & 5/5, 0.60 & 5/5, 0.65 & 5/5, 0.75 \\
Progressive-Fixed     & 5/5, 1.25 & 5/5, 1.40 & 2/5, $>$2 & 5/5, 0.80 & 5/5, 0.80 & 5/5, 0.90 \\
Progressive-Threshold & 5/5, 0.70 & 5/5, 1.25 & 4/5, 1.75 & 5/5, 0.20 & 5/5, 0.25 & 5/5, 0.25 \\
Mixed-Tasks           & 5/5, 0.65 & 5/5, 1.25 & 0/5, $>$2 & 5/5, 0.35 & 5/5, 0.40 & 5/5, 0.50 \\
\bottomrule
\end{tabular}
\end{table}
```

### Sensitivity sentences in V-C (replace "it reached τ* after 1.57M ... no consistent trend")

> ...it first reached greedy τ* = 0.8 after a median of 1.65M steps with ρ = 0.25, and after
> 1.95M with both ρ = 0.5 and ρ = 0.75 (three seeds each, all reaching it).
> Progressive-Threshold reached it after 1.45M, 1.75M and 1.30M steps for τ = 0.5, 0.6 and 0.8,
> with no consistent trend. Final greedy success stayed between 0.75 and 0.83 in all variants.

(The ρ = 0.5 and τ = 0.6 rows use seeds 42, 101 and 202 of the main runs, so their medians differ
from the five-seed values in Table VIII.)

### Section V-D, Limitations: replace "Fifth, five seeds give wide confidence intervals..."

> Fifth, with five seeds the seed-level intervals are wide, and T_strong at greedy τ* = 0.8 is
> unreliable for regimes whose plateau lies near 0.8. We therefore report several thresholds
> and both evaluation modes, and draw conclusions only from effects that hold across them.

---

## Item 7: difficulty ordering

### New Table VI (greedy and stochastic retention)

```latex
\begin{table}[t]
\centering
\caption{End-of-Training Success on the Hardest Task of Each Stage ($R_j$, $\Xi_{\text{train}}$),
Greedy / Stochastic. Mean over Five Seeds; Greedy 95\% CIs in Text and Code Output.}
\label{tab:perstage}
\footnotesize\setlength{\tabcolsep}{3pt}
\begin{tabular}{@{}lcccc@{}}
\toprule
\textbf{Regime} & \textbf{St.\,1} & \textbf{St.\,2} & \textbf{St.\,3} & \textbf{St.\,4 (target)} \\
\midrule
Direct        & 0.83 / 1.00 & 0.67 / 0.96 & 0.87 / 1.00 & 0.75 / 0.93 \\
Prog.-Fixed   & 0.92 / 1.00 & 0.76 / 0.96 & 0.96 / 0.99 & 0.81 / 0.94 \\
Prog.-Thresh. & 0.89 / 1.00 & 0.69 / 0.94 & 0.93 / 0.99 & 0.82 / 0.93 \\
Mixed-Tasks   & 0.98 / 1.00 & 0.82 / 0.98 & 0.93 / 0.99 & 0.70 / 0.94 \\
\bottomrule
\end{tabular}
\end{table}
```

### Add to Section V-C, RQ3 bullet (after the Direct transfer sentence)

> Greedy success on M_{2,3} (0.67–0.82) is lower than on the target task for three of the four
> regimes, which would suggest that the hardest lava task is harder than the full task. Under
> stochastic evaluation this reverses: every regime scores 0.94–0.98 on M_{2,3}, against
> 0.93–0.94 on the target. The low greedy value comes from deterministic policies looping in
> the open 8×8 lava field, which has no wall to channel movement. It does not show that the
> skill is unlearned. Our difficulty levels are therefore ordered by construction (grid size,
> lava count, key and door), not verified empirically. Under stochastic evaluation the hardest
> tasks of stages 2–4 are about equally hard for the trained agents.

### Add to Section V-D, Limitations (after "First, the stage hierarchy...")

> The difficulty ordering itself was not validated by training on each task separately, and
> greedy success does not order the tasks consistently. M_{2,3} scores below the target under
> greedy but not under stochastic evaluation.

---

## What could not be done

* The LaTeX source is not in the folder, so the text is not edited in place. Paste the blocks
  above into the source. Table numbers assume a new Table VIII, so renumber if needed.
* The Figure 2 and 3 legends still say "Mixed-Replay". Regenerate them with the `paper-v1` code
  after renaming the label in `analyze.py`, or relabel them by hand.
* The ~70% Mixed-Tasks step share is measured with the corrected code (2 seeds), not with the
  draft code. See the note under item 4.
* Nothing was pushed to GitHub. That is your call: see item 5.
