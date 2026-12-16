"""
lava_env.py - LavaCurriculumEnv: a 16-task grid-world curriculum.

Stages (i) and difficulty levels (d = 0..3):
  1  Reach goal     - goal distance grows
  2  Avoid lava     - more lava tiles
  3  Key & door     - wall with a locked door; key on the agent's side
  4  Full task      - key & door + lava on grids from 8x8 to 12x12

Observation (255 values): an egocentric 7x7 view centred on the agent with
5 binary channels (lava, wall or outside the grid, closed door, goal, key),
plus the relative offsets (dy, dx)/11 to the goal, key and door, flags for
whether a key/door exists in the task, and [has_key, door_open].
Actions: 0 up, 1 down, 2 left, 3 right, 4 interact (pick up an adjacent or
underfoot key / unlock an adjacent door when holding the key).
Reward: -0.002 every step; +1 goal; -1 lava; +0.25 first key pickup;
+0.35 first door unlock. Episode ends on goal, lava, or after 150 steps.
Every layout is checked with BFS and regenerated until solvable.

Follows the Gymnasium API (reset -> (obs, info), step -> 5-tuple) and
subclasses gymnasium.Env when gymnasium is installed.
"""
from collections import deque
import numpy as np

try:
    import gymnasium as gym
    from gymnasium import spaces
    _Base = gym.Env
except ImportError:            # runs without gymnasium too
    gym = spaces = None
    _Base = object

EMPTY, WALL, LAVA, GOAL, KEY, DOOR_CLOSED, DOOR_OPEN = range(7)
VIEW = 7                                           # egocentric window
N_VIEW_CH = 5
OBS_DIM = N_VIEW_CH * VIEW * VIEW + 6 + 2 + 2        # 255
N_ACTIONS = 5
T_MAX = 150
R_GOAL, R_LAVA, C_STEP, R_KEY, R_DOOR = 1.0, -1.0, 0.002, 0.25, 0.35
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))

# (stage, d) -> grid size, lava tiles, key/door?, max start-goal distance
SPECS = {}
for d in range(4):
    SPECS[(1, d)] = dict(size=(6, 6, 8, 8)[d], lava=0, keydoor=False,
                         max_dist=(3, 6, 10, None)[d])
    SPECS[(2, d)] = dict(size=8, lava=(2, 4, 6, 8)[d], keydoor=False, max_dist=None)
    SPECS[(3, d)] = dict(size=8, lava=(0, 1, 2, 4)[d], keydoor=True, max_dist=None)
    SPECS[(4, d)] = dict(size=(8, 9, 10, 12)[d], lava=(6, 10, 14, 18)[d],
                         keydoor=True, max_dist=None)
TASKS = [(i, d) for i in range(1, 5) for d in range(4)]   # curriculum order, K=16
TARGET = (4, 3)

# Disjoint layout-seed sets
TRAIN_POOL = np.arange(0, 1000)                 # layouts used for training
EVAL_TRAIN_SEEDS = np.arange(0, 100)            # Xi_train (subset of pool)
EVAL_TEST_SEEDS = np.arange(1_000_000, 1_000_100)  # Xi_test (never trained on)


# ------------------------------------------------------------------ BFS
def _reachable(grid, start, passable):
    h, w = grid.shape
    seen = np.zeros_like(grid, dtype=bool)
    seen[start] = True
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and not seen[nr, nc] and passable[grid[nr, nc]]:
                seen[nr, nc] = True
                q.append((nr, nc))
    return seen


_PASS_CLOSED = np.array([1, 0, 0, 1, 1, 0, 1], bool)   # door closed blocks
_PASS_OPEN = np.array([1, 0, 0, 1, 1, 1, 1], bool)     # door treated as open


def is_solvable(grid, agent, goal, key=None, door=None):
    """Lava-free route agent -> key -> next to door -> (door opened) -> goal."""
    if key is None:
        return bool(_reachable(grid, agent, _PASS_CLOSED)[goal])
    left = _reachable(grid, agent, _PASS_CLOSED)
    if not left[key]:
        return False
    r, c = door
    if not any(0 <= r + dr < grid.shape[0] and 0 <= c + dc < grid.shape[1]
               and left[r + dr, c + dc] for dr, dc in MOVES):
        return False
    return bool(_reachable(grid, agent, _PASS_OPEN)[goal])


# ------------------------------------------------------------- layouts
def _try_layout(stage, d, seed, attempt):
    spec = SPECS[(stage, d)]
    rng = np.random.default_rng([stage, d, int(seed), attempt])
    n = spec["size"]
    grid = np.full((n, n), EMPTY, dtype=np.int8)
    key = door = None
    if spec["keydoor"]:
        wc = int(rng.integers(2, n - 2))               # wall column
        grid[:, wc] = WALL
        door = (int(rng.integers(0, n)), wc)
        grid[door] = DOOR_CLOSED
        left = [(r, c) for r in range(n) for c in range(wc)]
        right = [(r, c) for r in range(n) for c in range(wc + 1, n)]
        a, k = rng.choice(len(left), 2, replace=False)
        agent, key = left[a], left[k]
        goal = right[int(rng.integers(len(right)))]
        grid[key] = KEY
    else:
        cells = [(r, c) for r in range(n) for c in range(n)]
        agent = cells[int(rng.integers(len(cells)))]
        md = spec["max_dist"]
        cand = [p for p in cells if p != agent and
                (md is None or abs(p[0] - agent[0]) + abs(p[1] - agent[1]) <= md)]
        goal = cand[int(rng.integers(len(cand)))]
    grid[goal] = GOAL
    free = [(r, c) for r in range(n) for c in range(n)
            if grid[r, c] == EMPTY and (r, c) != agent]
    for i in rng.choice(len(free), spec["lava"], replace=False):
        grid[free[i]] = LAVA
    return grid, agent, goal, key, door


def make_layout(stage, d, seed, max_tries=500):
    """Returns (grid, agent, goal, key, door, n_rejected)."""
    for attempt in range(max_tries):
        grid, agent, goal, key, door = _try_layout(stage, d, seed, attempt)
        if is_solvable(grid, agent, goal, key, door):
            return grid, agent, goal, key, door, attempt
    raise RuntimeError(f"no solvable layout for task {(stage, d)} seed {seed}")


# ----------------------------------------------------------------- env
class LavaCurriculumEnv(_Base):
    metadata = {"render_modes": ["ansi"]}

    def __init__(self, stage=4, difficulty=3, seed_pool=TRAIN_POOL):
        self.task = (stage, difficulty)
        self.seed_pool = np.asarray(seed_pool)
        self._rng = np.random.default_rng()
        if spaces is not None:
            self.observation_space = spaces.Box(0.0, 1.0, (OBS_DIM,), np.float32)
            self.action_space = spaces.Discrete(N_ACTIONS)

    def set_task(self, stage, difficulty):
        self.task = (stage, difficulty)

    # Gymnasium API -------------------------------------------------
    def reset(self, seed=None, options=None):
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        options = options or {}
        if "task" in options:
            self.task = tuple(options["task"])
        lseed = options.get("layout_seed")
        if lseed is None:
            lseed = int(self._rng.choice(self.seed_pool))
        g, self.agent, self.goal, self.key, self.door, _ = make_layout(*self.task, lseed)
        self.grid = g.copy()
        self.has_key = 0.0
        self.door_open = 0.0
        self.t = 0
        n = self.grid.shape[0]
        pad = VIEW // 2
        # padded static channels; index [ch, r+pad, c+pad]
        self._pad = np.zeros((N_VIEW_CH, n + 2 * pad, n + 2 * pad), np.float32)
        self._pad[1] = 1.0                                  # outside = wall
        self._pad[1, pad:pad + n, pad:pad + n] = self.grid == WALL
        for ch, code in ((0, LAVA), (2, DOOR_CLOSED), (3, GOAL), (4, KEY)):
            self._pad[ch, pad:pad + n, pad:pad + n] = self.grid == code
        return self._obs(), {"task": self.task, "layout_seed": lseed}

    def step(self, action):
        self.t += 1
        reward = -C_STEP
        terminated, success = False, False
        if action < 4:
            dr, dc = MOVES[action]
            r, c = self.agent[0] + dr, self.agent[1] + dc
            h, w = self.grid.shape
            if 0 <= r < h and 0 <= c < w and self.grid[r, c] not in (WALL, DOOR_CLOSED):
                self.agent = (r, c)
                cell = self.grid[r, c]
                if cell == LAVA:
                    reward += R_LAVA
                    terminated = True
                elif cell == GOAL:
                    reward += R_GOAL
                    terminated = success = True
        else:
            reward += self._interact()
        truncated = (not terminated) and self.t >= T_MAX
        return self._obs(), reward, terminated, truncated, {"success": success}

    def render(self):
        sym = {EMPTY: ".", WALL: "#", LAVA: "~", GOAL: "G", KEY: "k",
               DOOR_CLOSED: "D", DOOR_OPEN: "d"}
        rows = []
        for r in range(self.grid.shape[0]):
            rows.append("".join("A" if (r, c) == self.agent else sym[int(v)]
                                for c, v in enumerate(self.grid[r])))
        return "\n".join(rows)

    # internals ------------------------------------------------------
    def _adjacent_or_here(self, pos):
        return pos is not None and abs(pos[0] - self.agent[0]) + abs(pos[1] - self.agent[1]) <= 1

    def _interact(self):
        if not self.has_key and self.key is not None and self.grid[self.key] == KEY \
                and self._adjacent_or_here(self.key):
            self.grid[self.key] = EMPTY
            self._pad[4, self.key[0] + VIEW // 2, self.key[1] + VIEW // 2] = 0.0
            self.has_key = 1.0
            return R_KEY
        if self.has_key and not self.door_open and self.door is not None \
                and self._adjacent_or_here(self.door):
            self.grid[self.door] = DOOR_OPEN
            self._pad[2, self.door[0] + VIEW // 2, self.door[1] + VIEW // 2] = 0.0
            self.door_open = 1.0
            return R_DOOR
        return 0.0

    def _obs(self):
        r, c = self.agent
        view = self._pad[:, r:r + VIEW, c:c + VIEW].ravel()
        def rel(p):
            return (0.0, 0.0) if p is None else ((p[0] - r) / 11.0, (p[1] - c) / 11.0)
        key_live = self.key is not None and not self.has_key
        extra = (*rel(self.goal), *rel(self.key if key_live else None),
                 *rel(self.door if self.door is not None and not self.door_open else None),
                 float(self.key is not None), float(self.door is not None),
                 self.has_key, self.door_open)
        return np.concatenate([view, np.asarray(extra, np.float32)])


def rejection_rates(seeds=np.concatenate([TRAIN_POOL, EVAL_TEST_SEEDS])):
    """Percent of generated layouts rejected as unsolvable, per task."""
    out = {}
    for t in TASKS:
        rej = sum(make_layout(*t, s)[5] for s in seeds)
        out[t] = 100.0 * rej / (rej + len(seeds))
    return out
