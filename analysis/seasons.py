"""Rounds M17 and M18: do grazers pick the right berry on warm and cold days and nights?   python3 analysis/seasons.py [short-winters]

Good and bad berries per 1,000 steps lived in each of the four, for the brains kept by `analysis/complexity.py run seasons | short-winters`."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from ecosystem.arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick                            # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS, SPECIES, _key                                # noqa: E402
from ecosystem.genome import Genomes                                                      # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

SHORT = sys.argv[1:] == ["short-winters"]
OUT, N_WORLDS = Path("runs/exp_short_winters" if SHORT else "runs/exp_seasons") / "four_times.json", 16       # worlds begin in all four equally often
LARGE, CFG = (replace(EcoConfig(), **CONDITIONS[c]) for c in (("short winters, large", "short winters") if SHORT else ("seasons, large", "seasons")))
TIMES = ("cold night", "warm night", "cold day", "warm day")


def rates(g, h) -> dict:
    got = np.zeros((4, 3))
    for seed in range(N_WORLDS):
        rng = np.random.default_rng(seed)
        w = World(CFG, 50_000 + seed, [pick(g, N_GRAZERS, rng, True, False), pick(h, N_HUNTERS, rng, True, True)], reproduce=False)
        last = np.zeros(3)
        for _ in range(N_STEPS):
            w.step()
            now = np.array([w.tally[k] for k in ("good_berries", "bad_berries", "grazer_steps")], float)
            got[2 * w.day + w.warm] += now - last
            last = now
    return {t: (1000 * x[:2] / max(x[2], 1)).round(1).tolist() for t, x in zip(TIMES, got)}


def measure(job) -> dict:
    schooled, seed, step = job
    with np.load(Path("runs/lineages") / f"{_key(LARGE, seed, step, *['schooled'] * schooled)}.npz") as f:
        g, h = (Genomes(**{k: f[f"{s}/{k}"] for k in Genomes.__dataclass_fields__}) for s in SPECIES)
    found = rates(g, h)
    return {"schooled": schooled, "seed": seed, "step": step, **found,
            "right at": sum(good >= 2 * bad for good, bad in found.values())}


def main():
    rows = []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for r in pool.map(measure, [(c, s, m) for c in (True, False) for m in (30_000, 60_000) for s in range(341, 349)]):
            rows.append(r)
            logging.info("%-10s %d %d  %s   right at %d of 4", "schooled" if r["schooled"] else "from random", r["seed"], r["step"],
                         "   ".join(f"{t} {r[t][0]:.0f}:{r[t][1]:.0f}" for t in TIMES), r["right at"])
    OUT.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
