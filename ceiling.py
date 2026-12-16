"""ceiling.py - best achievable success within T_max on the evaluation layouts.

For every task and every layout in Xi_train (seeds 0-99) and Xi_test
(1,000,000-1,000,099), a breadth-first search over the full state
(agent position, key held, door open) finds the fewest actions an
oracle needs to reach the goal without entering lava, using the
environment's own transition rules (moves + the interact action, which
picks up an adjacent/underfoot key or unlocks an adjacent door).
A layout counts as solvable within the limit if that minimum is <= T_MAX.
The ceiling success rate is the share of such layouts.

Usage: python ceiling.py   (writes ceiling.csv and prints a table)
"""
import sys, os, csv
from collections import deque
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lava_env import (LavaCurriculumEnv, TASKS, T_MAX, EVAL_TRAIN_SEEDS,
                      EVAL_TEST_SEEDS, WALL, DOOR_CLOSED, LAVA, GOAL)


def min_steps(env):
    """BFS over (pos, has_key, door_open) using env.step semantics."""
    grid, start = env.grid, env.agent
    key, door = env.key, env.door
    h, w = grid.shape
    adj = lambda p, q: q is not None and abs(p[0]-q[0]) + abs(p[1]-q[1]) <= 1
    s0 = (start, False, False)
    dist = {s0: 0}
    q = deque([s0])
    while q:
        s = q.popleft()
        (r, c), hk, do = s
        nd = dist[s] + 1
        nxt = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < h and 0 <= nc < w):
                continue
            cell = grid[nr, nc]
            if cell == WALL or ((nr, nc) == door and not do):
                continue
            if cell == LAVA:
                continue                      # oracle never enters lava
            if cell == GOAL:
                return nd
            nxt.append(((nr, nc), hk, do))
        # interact: key first (as in env._interact), then door
        if not hk and key is not None and adj((r, c), key):
            nxt.append(((r, c), True, do))
        elif hk and not do and door is not None and adj((r, c), door):
            nxt.append(((r, c), hk, True))
        for t in nxt:
            if t not in dist:
                dist[t] = nd
                q.append(t)
    return None                               # unsolvable


def main():
    env = LavaCurriculumEnv()
    rows = []
    for task in TASKS:
        for name, seeds in (("train", EVAL_TRAIN_SEEDS), ("test", EVAL_TEST_SEEDS)):
            steps = []
            for s in seeds:
                env.reset(options={"task": task, "layout_seed": int(s)})
                steps.append(min_steps(env))
            ok = [x for x in steps if x is not None and x <= T_MAX]
            arr = np.array([x for x in steps if x is not None])
            rows.append(dict(task=f"{task[0]},{task[1]}", set=name, n=len(steps),
                             unsolvable=sum(x is None for x in steps),
                             over_tmax=sum(x is not None and x > T_MAX for x in steps),
                             ceiling=len(ok) / len(steps),
                             min_steps_median=float(np.median(arr)),
                             min_steps_mean=round(float(arr.mean()), 1),
                             min_steps_max=int(arr.max())))
    out = os.path.join(os.path.dirname(__file__), "ceiling.csv")
    with open(out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader(); wr.writerows(rows)
    print(f"{'task':6}{'set':6}{'unsolv':>7}{'>Tmax':>6}{'ceil':>6}{'med':>6}{'mean':>7}{'max':>5}")
    for r in rows:
        print(f"{r['task']:6}{r['set']:6}{r['unsolvable']:>7}{r['over_tmax']:>6}"
              f"{r['ceiling']:>6.2f}{r['min_steps_median']:>6.0f}{r['min_steps_mean']:>7}{r['min_steps_max']:>5}")


if __name__ == "__main__":
    main()
