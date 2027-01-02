"""Round 86: did evolution make a memory out of gated neurons?
PYTHONPATH=. python3 analysis/memory.py folder [folder ...]"""
import json
import logging
import sys
from pathlib import Path

import numpy as np

from ecosystem.genome import MOTORS, SENSORS, Genomes
from reach import load

log = logging.getLogger(__name__)
SEEDS, TURN = (13, 14, 15, 16), MOTORS.index("turn")
SIDES, LEVELS = ([SENSORS.index(f"berry {b} {what}") for b in "AB"] for what in ("left-right", "level"))


def memories(g: Genomes) -> dict:
    """What the berry neurons of these grazers are like. A berry neuron passes the side of a berry on to the turn motor."""
    works = g.active & (g.gate >= 0) & (np.take_along_axis(g.acuity, np.maximum(g.gate, 0).astype(int), 1) > 0)
    push = (np.abs(g.w_in[:, :, SIDES]) * (g.acuity[:, None, SIDES] > 0)).sum(2) * np.abs(g.w_out[:, TURN, :-1]) * g.active
    gated, all_ways = push * works, push.sum(1) + np.abs(g.reflex[:, TURN][:, SIDES]).sum(1)
    return {"berry gates per grazer": (np.isin(g.gate, LEVELS) & g.active).sum(1).mean(),
            "turning to berries by gated neurons": gated.sum() / all_ways.sum(),
            "how well these remember": (gated * g.linger).sum() / max(gated.sum(), 1e-9),
            "turning to berries by reflex": np.abs(g.reflex[:, TURN][:, SIDES]).sum() / all_ways.sum(),
            "nose for berries, sides": g.acuity[:, SIDES].mean(), "nose for berries, levels": g.acuity[:, LEVELS].mean()}


def read(folder: Path) -> None:
    log.info("---- %s", folder)
    rows = [[json.loads(line) for line in (folder / f"{s}.jsonl").open()] for s in SEEDS]
    for key in ("grazers", "hunters", "grazer_gates", "grazer_held", "grazer_linger"):
        over = np.array([[r[key] for r in world] for world in rows])
        log.info("%-36s every 4000 steps %s", key, over[:, 3::4].mean(0).round(2).tolist())
    for moment in (10_000, 20_000):
        found = [memories(load(folder / f"{s}_{moment}.npz")[0]) for s in SEEDS]
        for key in found[0]:
            x = np.array([f[key] for f in found])
            log.info("%d %-36s %.2f +- %.2f  %s", moment, key, x.mean(), x.std(ddof=1) / len(x) ** .5, x.round(2).tolist())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name in sys.argv[1:]:
        read(Path(name))
