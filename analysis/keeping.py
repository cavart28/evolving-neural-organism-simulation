"""Round 65: do hunters keep the chase when children lose fewer connections?
PYTHONPATH=. python3 analysis/keeping.py evolve folder world seed [seed ...]      world: a name in reach.py, such as careful
PYTHONPATH=. python3 analysis/keeping.py go_on folder world seed [seed ...]       20,000 steps more for the populations of round 67
PYTHONPATH=. python3 analysis/keeping.py trust folder world seed [seed ...]       and 20,000 more for those of round 69
PYTHONPATH=. python3 analysis/keeping.py gates folder world seed [seed ...]       and 20,000 more for those of trust.py founders
PYTHONPATH=. python3 analysis/keeping.py read folder [folder ...]"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np

import red_queen

log = logging.getLogger(__name__)
FIRST, LAST = 10_000, 45_000


def evolve(folder: Path, world: str, seeds: list) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(partial(one, folder, world), seeds))


def go_on(folder: Path, world: str, seeds: list, founders: str = "runs/exp65/{}_45000.npz") -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(partial(one_more, folder, world, founders), seeds))


def one_more(folder: Path, world: str, founders: str, seed: int) -> None:
    red_queen.WORLD, red_queen.MOMENTS, red_queen.FOUNDERS = world, (10_000, 20_000), founders
    red_queen.evolve_one((seed, folder))


def one(folder: Path, world: str, seed: int) -> None:
    red_queen.WORLD, red_queen.MOMENTS = world, (15_000, 30_000, LAST)
    red_queen.evolve_one((seed, folder))


def losses(chase: np.ndarray) -> int:
    """How often a population in which most chase (.7) comes to one in which few do (.3)."""
    found, had = 0, False
    for share in chase:
        found += had and share < 0.3
        had = share > 0.7 or had and share >= 0.3
    return found


def read(folders: list) -> None:
    for folder in map(Path, folders):
        found = []
        for file in sorted(folder.glob("*.jsonl"), key=lambda f: int(f.stem)):
            rows = [r for r in map(json.loads, file.open()) if FIRST < r["t"] <= LAST]
            v = {k: np.array([r[k] for r in rows]) for k in rows[0]}
            found.append([(v["hunter chase"] > 0.5).mean(), losses(v["hunter chase"]), (v["grazer chase"] < -0.3).mean(),
                          v["hunters"].mean(), v["hunter wires"].mean(), v["grazer wires"].mean(), v["hunter_rescued"].mean()])
            log.info("%s %s", file, np.round(found[-1], 2).tolist())
        x = np.array(found)
        for name, m, e in zip(("time most hunters chase", "losses of the chase", "time many grazers flee", "hunters",
                               "hunter wires", "grazer wires", "hunters rescued per 1000"), x.mean(0), x.std(0, ddof=1) / len(x) ** .5):
            log.info("  %-26s %.2f +- %.2f", name, m, e)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if sys.argv[1] in ("evolve", "go_on", "trust", "gates"):
        {"evolve": evolve, "go_on": go_on, "trust": partial(go_on, founders="runs/exp67/big/{}_20000.npz"),
         "gates": partial(go_on, founders="runs/exp81/founders/{}.npz")}[sys.argv[1]](Path(sys.argv[2]), sys.argv[3], list(map(int, sys.argv[4:])))
    else:
        read(sys.argv[2:])
