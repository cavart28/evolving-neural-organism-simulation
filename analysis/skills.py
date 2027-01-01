"""What do evolved hunters lose without their brain, memory, learning or a sense? Tested on their own ground.
PYTHONPATH=. python3 analysis/skills.py world out.json population.npz [population.npz ...]    world: a name in reach.py"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from own_ground import report, watch
from reach import load, settings

log = logging.getLogger(__name__)
N_WORLDS = 32


def one(job) -> list:
    world, file, seed, number = job
    return watch(settings(world), *load(Path(file)), seed, number)


def main(world: str, out: Path, files: list) -> None:
    jobs = [(world, f, seed, n) for seed, f in enumerate(files) for n in range(N_WORLDS)]
    with ProcessPoolExecutor(4) as pool:
        table = np.array(list(pool.map(one, jobs)))
    table = table.reshape(len(files), N_WORLDS, *table.shape[1:]).sum(1)
    out.write_text(json.dumps({"populations": files, "table": table.round(2).tolist()}))
    for file, kills in zip(files, 1000 * table[:, :, 5] / table[:, :, 0]):
        log.info("%s kills per 1000 steps %s", file, kills.round(1).tolist())
    report(table)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main(sys.argv[1], Path(sys.argv[2]), sys.argv[3:])
