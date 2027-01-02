"""Round 88: what do grazers with a gut for one berry do with the other?
PYTHONPATH=. python3 analysis/guts.py folder world, e.g. runs/exp83/diet "larger diet" """
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecosystem.genome import MOTORS, SENSORS
from ecosystem.world import World
from reach import load, settings

log = logging.getLogger(__name__)
SEEDS, MOMENTS = (13, 14, 15, 16), (10_000, 20_000)
TURN, SIDES = MOTORS.index("turn"), [SENSORS.index(f"berry {b} left-right") for b in "AB"]
GROUPS = ("gut for A", "gut for B", "between")
N_STEPS = 600


def group(diet) -> np.ndarray:
    """0 for a gut for A, 1 for B, 2 for one in between."""
    return np.where(diet > 0.75, 0, np.where(diet < 0.25, 1, 2))


def watch(job) -> dict:
    """Let an evolved world go on for a while and count who eats which berry, and how many berries are there."""
    file, name = job
    grazers, hunters = load(file)
    world = World(settings(name), 5, [grazers, hunters])
    water, swallow = world.water, world.water.eat_berries
    eaten, cells, ripe, good = np.zeros((3, 2)), np.zeros(3), np.zeros(2), 0
    whose = group(grazers.diet)
    reflex = grazers.reflex[:, TURN][:, SIDES] * grazers.acuity[:, SIDES]

    def noted(pos, reach):
        """At this moment the living are those that eat. Before the step they are not: founders may be added to a dying world."""
        out, span = swallow(pos, reach), world.ranges[0]
        kinds = group(world.genes.diet[span[world.alive[span]]])
        np.add.at(eaten, kinds, out)
        cells[:] += np.bincount(kinds, minlength=3)
        return out

    water.eat_berries = noted
    for _ in range(N_STEPS):
        world.step()
        ripe += [(water.berry_alive & (water.berry_kind == k)).sum() for k in (0, 1)]
        good += water.good_kind == 0
    return {"share": (cells / cells.sum()).round(3).tolist(),
            "eaten per 100 steps": (100 * eaten / np.maximum(cells, 1)[:, None]).round(2).tolist(),
            "berries eaten per step": (eaten.sum(0) / N_STEPS).round(1).tolist(), "berries there": (ripe / N_STEPS).round().tolist(),
            "A good": good / N_STEPS,
            "reflex to A and B": [reflex[whose == g].mean(0).round(2).tolist() if (whose == g).sum() > 20 else None for g in range(3)]}


def read(folder: Path, world: str) -> None:
    jobs = [(folder / f"{s}_{m}.npz", world) for m in MOMENTS for s in SEEDS]
    log.info("Groups: %s", ", ".join(GROUPS))
    with ProcessPoolExecutor(4) as pool:
        for (file, _), found in zip(jobs, pool.map(watch, jobs)):
            log.info("%s %s", file.stem, json.dumps(found))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    read(Path(sys.argv[1]), sys.argv[2])
