"""Round M19: do grazers pick the right berry by day and at night, in warm and cold places?   python3 analysis/places.py

Good and bad berries per 1,000 steps lived in each of the four, for the first cells and the brains kept by `analysis/complexity.py run cold-places`."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from analysis.complexity import school                                                    # noqa: E402
from ecosystem.arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick                            # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS, SPECIES, _key                                # noqa: E402
from ecosystem.genome import Genomes                                                      # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

OUT, N_WORLDS = Path("runs/exp_cold_places/four_times.json"), 16
TIMES = ("cold night", "warm night", "cold day", "warm day")
NAMES = ("good_berries", "bad_berries", "grazer_steps")


def rates(g, h, cfg) -> dict:
    got = np.zeros((4, 3))
    for seed in range(N_WORLDS):
        rng = np.random.default_rng(seed)
        w = World(cfg, 50_000 + seed, [pick(g, N_GRAZERS, rng, True, False), pick(h, N_HUNTERS, rng, True, True)], reproduce=False)
        last = np.zeros((2, 3))
        for _ in range(N_STEPS):
            w.step()
            cold = np.array([w.tally[k + "_cold"] for k in NAMES], float)
            now = np.array([cold, np.array([w.tally[k] for k in NAMES]) - cold])
            got[2 * w.day:2 * w.day + 2] += now - last
            last = now
    return {t: (1000 * x[:2] / max(x[2], 1)).round(1).tolist() for t, x in zip(TIMES, got)} | {"steps in the cold": float(got[[0, 2], 2].sum() / got[:, 2].sum())}


def measure(job) -> dict:
    world, seed, step = job
    large, small = (replace(EcoConfig(), **CONDITIONS[world + x]) for x in (", large", ""))
    if step:
        with np.load(Path("runs/lineages") / f"{_key(large, seed, step, 'schooled')}.npz") as f:
            g, h = (Genomes(**{k: f[f"{s}/{k}"] for k in Genomes.__dataclass_fields__}) for s in SPECIES)
    else:
        g, h = school(seed)
    found = rates(g, h, small)
    return {"world": world, "seed": seed, "step": step, **found, "right at": sum(found[t][0] >= 2 * found[t][1] for t in TIMES)}


def main():
    rows = []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for r in pool.map(measure, [(c, s, m) for c in ("cold places", "small cold places") for m in (0, 30_000, 60_000) for s in range(341, 349)]):
            rows.append(r)
            logging.info("%-17s %d %5d  %s   right at %d of 4, %.0f %% of its time in the cold", r["world"], r["seed"], r["step"],
                         "   ".join(f"{t} {r[t][0]:.0f}:{r[t][1]:.0f}" for t in TIMES), r["right at"], 100 * r["steps in the cold"])
    OUT.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
