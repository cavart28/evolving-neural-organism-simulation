"""Round 69: what do grazers die of, and which settings let hunters matter more? Needs the populations of round 67.
PYTHONPATH=. python3 analysis/prey.py [world ...]      world: a name in TRIED"""
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from ecosystem.world import CAUSES, World
from reach import load, settings

log = logging.getLogger(__name__)
SEEDS, FIRST, STEPS = (13, 14, 15, 16), 1000, 3000
BIG = {"divide_energy": 160.0, "hunter_divide_energy": 180.0}
MILD, FRUGAL = {"berry_harm": 2.5}, {"hunter_base_cost": 0.035}
TRIED = {"usual": {}, "mild berries": MILD, "grazers x2": {"divide_energy": 80.0}, "grazers x4": {"divide_energy": 160.0},
         "x4, hunters x2": BIG | {"hunter_divide_energy": 90.0}, "x4, hunters x2, mild": BIG | MILD | {"hunter_divide_energy": 90.0},
         "x4, hunters x2, frugal": BIG | FRUGAL | {"hunter_divide_energy": 90.0}, "both x4": BIG, "both x4, mild": BIG | MILD,
         "both x4, mild, frugal": BIG | MILD | FRUGAL}


def one(job) -> list:
    """Grazers, hunters, lifespan, hunters rescued, and how many grazers died of each cause."""
    name, seed = job
    rng, cells = np.random.default_rng(seed), load(Path(f"runs/exp65/{seed}_45000.npz"))
    world = World(replace(settings("plan"), **TRIED[name]), seed, [c[rng.choice(len(c), n)] for c, n in zip(cells, (800, 100))])
    rows = []
    while world.t < STEPS:
        world.step()
        if world.t % 500 == 0:
            row = world.summary()           # also starts the counts anew
            if world.t > FIRST:
                rows.append([row[k] for k in ("grazers", "hunters", "grazer_lifespan", "hunter_rescued")]
                            + [row[f"grazer_{c}"] for c in CAUSES])
    return np.mean(rows, 0)


def main(names: list) -> None:
    with ProcessPoolExecutor(4) as pool:
        found = np.array(list(pool.map(one, [(n, s) for n in names for s in SEEDS]))).reshape(len(names), len(SEEDS), -1).mean(1)
    for name, x in zip(names, found):
        log.info("%-24s grazers %4.0f  hunters %3.0f  lifespan %3.0f  hunters rescued per 1000 steps %3.0f  deaths %s", name, *x[:3],
                 2 * x[3], {c: round(float(n / x[4:].sum()), 2) for c, n in zip(CAUSES, x[4:])})


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main(sys.argv[1:] or list(TRIED))
