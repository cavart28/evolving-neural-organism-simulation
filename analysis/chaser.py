"""Round 60: would chasing pay at all? Gives the hunters of round 59 a hand-made brain that steers at the nearest prey.
Needs the populations that analysis/reach.py left in the folder.
PYTHONPATH=. python3 analysis/chaser.py folder out.json"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields
from pathlib import Path

import numpy as np

from ecosystem.experiment import without
from ecosystem.genome import MOTORS, SENSORS, SPEED, Genomes
from ecosystem.world import SPECIES
from own_ground import COUNTS, N_EACH, watch
from reach import SEEDS, WORLDS, settings

log = logging.getLogger(__name__)
# cruiser: full thrust and strike, sees nothing. chaser: the same, and turns towards the movement it feels.
GROUPS = ("whole", "whole, fast", "cruiser", "cruiser, fast", "chaser", "chaser, fast")
FAST = 1.8                          # the most a body can have; evolved hunters have about 1, grazers 1.5
FELT, TURN, THRUST, STRIKE = SENSORS.index("vibration left-right"), *(MOTORS.index(m) for m in ("turn", "thrust", "strike"))


def handmade(hunters: Genomes, what: str) -> Genomes:
    brain, _, fast = what.partition(", ")
    if brain != "whole":
        hunters = without(hunters, "brain")
        hunters.w_out[:, :, -1] = 0
        hunters.w_out[:, [THRUST, STRIKE], -1] = 3
        if brain == "chaser":
            hunters.reflex[:, TURN, FELT], hunters.acuity[:, FELT] = 2, 1
    if fast:
        hunters.body[:, SPEED] = FAST
    return hunters


def observe(job) -> list:
    name, seed, folder, number = job
    with np.load(folder / f"{name}_{seed}.npz") as f:
        found = [Genomes(**{x.name: f[f"{s}/{x.name}"] for x in fields(Genomes)}) for s in SPECIES]
    return watch(settings(name), *found, seed, number, GROUPS, handmade)


def main(folder: Path, out: Path, n_worlds: int = 12) -> None:
    jobs = [(name, s, folder, n) for name in WORLDS for s in SEEDS for n in range(n_worlds)]
    with ProcessPoolExecutor(4) as pool:
        table = np.array(list(pool.map(observe, jobs)))
    table = table.reshape(len(WORLDS), len(SEEDS), n_worlds, len(GROUPS), len(COUNTS)).sum(2)
    out.write_text(json.dumps({"groups": GROUPS, "counts": COUNTS, "worlds": dict(zip(WORLDS, table.round(2).tolist()))}))
    for name, t in zip(WORLDS, table):
        steps = t[:, :, 0]
        log.info("---- %s (per 100 steps)", name)
        for k, group in enumerate(GROUPS):
            x = {"in reach": 100 * t[:, k, 1] / steps[:, k], "kills": 100 * t[:, k, 5] / steps[:, k],
                 "energy": 100 * t[:, k, 4] / steps[:, k], "swimming cost": 100 * t[:, k, 6] / steps[:, k],
                 "left": 100 * (t[:, k, 4] - t[:, k, 6]) / steps[:, k]}
            log.info("%-15s %s", group, "  ".join(f"{n} {v.mean():.2f}+-{v.std(ddof=1) / len(v)**.5:.2f}" for n, v in x.items()))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
