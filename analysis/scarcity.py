"""After round M21: does real scarcity drive blind cells out?   python3 analysis/scarcity.py

Hand-made grazers breed in one world, as in rivals.py. Here fewer berries grow and they are not richer, unlike in rare-berries.
Also recorded: how many grazers live, how many were pushed out because the world was full, and what each kind eats."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ARGS, sys.argv = sys.argv, [sys.argv[0], "rare-berries"]
sys.path[:0] = [str(Path(__file__).parent.parent), str(Path(__file__).parent)]
import rivals as r                                                                        # noqa: E402
from ecosystem.experiment import CONDITIONS                                               # noqa: E402

sys.argv = ARGS
N_WORLDS, OUT = 8, Path("runs/exp_scarcity/rivals.json")
BLIND, TWO, C, FOUR = "swims blindly", r.AGAINST, "and C in the warmth", "all four at the right time"
BASE = CONDITIONS["four berries"]
WORLDS = {f"growth 1/{k}, harm {h}": BASE | {"berry_growth": BASE["berry_growth"] / k, "berry_harm": float(h)} for k in (1, 2, 4, 8) for h in (1, 5)}
r.WORLDS |= WORLDS
PAIRS = ((TWO, BLIND), (C, TWO), (FOUR, C))


class Watched(r.World):
    """Counts what each of the two kinds eats."""
    last = None

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.ate, Watched.last = np.zeros((2, 3)), self          # kind x (good, bad, steps lived)

    def _learn(self, i, picked):
        for k in (0, 1):
            mine = ~self.is_hunter[i] & (self.genes.care[i] == k + 1)
            self.ate[k] += (picked[mine] @ self.good_now).sum(), (picked[mine] @ ~self.good_now).sum(), mine.sum()
        super()._learn(i, picked)


def race(job):
    r.World = Watched
    gain, counts = r.race(job)
    w = Watched.last
    return gain, [sum(c) for c in counts[5:]], w.tally["grazer_displaced"], w.tally["grazer_rescued"], w.ate.tolist()


def main():
    jobs = [(w, *pair, s) for w in WORLDS for pair in PAIRS for s in range(N_WORLDS)]
    rows = []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        got = []
        for x in pool.map(race, jobs):
            got.append(x)
            if len(got) < N_WORLDS:
                continue
            world, mine, yours, _ = jobs[len(rows) * N_WORLDS]
            gain, ate = np.array([g[0] for g in got]), np.array([g[4] for g in got]).sum(0)
            rate = 1000 * ate[:, :2] / np.maximum(ate[:, 2:], 1)
            rows.append({"world": world, "brain": mine, "against": yours, "gain": gain.tolist(), "grazers": float(np.mean([g[1] for g in got])),
                         "pushed out": [g[2] for g in got], "rescued": [g[3] for g in got], "good and bad per 1,000 steps": rate.round(1).tolist()})
            logging.info("%-20s %-27s against %-22s %+.2f ± %.2f  ahead %d/%d  grazers %.0f  pushed out %.0f  rescued %.0f  ate %s", world, mine, yours, gain.mean(),
                         gain.std(ddof=1) / N_WORLDS**.5, (gain > 0).sum(), N_WORLDS, rows[-1]["grazers"], np.mean(rows[-1]["pushed out"]),
                         np.mean(rows[-1]["rescued"]), rate.round(0).tolist())
            got = []
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
