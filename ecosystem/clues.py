"""What do the grazers of a lineage find their food with?

Senses, memory and learning are taken from evolved grazers one at a time, and the food they still find
among hunters without brains tells how much each was worth.
Run with: python3 -m ecosystem.clues   (about 45 minutes on 4 cores)
"""
import argparse
import json
import logging
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from .arena import contest
from .config import EcoConfig
from .experiment import CONDITIONS, _evolve, without
from .genome import SENSORS

log = logging.getLogger(__name__)
GROUPS = {"pain": ("pain",), "own energy": ("own energy",), "berry smells": ("berry",),
          "smell of A": ("berry A",), "smell of B": ("berry B",), "learnt scent": ("learnt scent",),
          "food smell": ("food", "sugar"), "own kind": ("own kind",), "toxin smell": ("toxin", "digestible"),
          "rivals": ("rival", "vibration")}


def sensors(group: str) -> list:
    found = [k for k, name in enumerate(SENSORS) if name.startswith(GROUPS[group])]
    if not found:
        raise ValueError(group)
    return found


def food(job) -> float:
    condition, seed, steps, lost, world = job
    g, h = _evolve((condition, seed, steps))
    if lost in ("memory", "learning", "brain"):
        g = without(g, lost)
    blocked = sensors(lost) if lost in GROUPS else ()
    cfg = replace(EcoConfig(), **CONDITIONS[condition])
    return float(contest((cfg, world, g, without(h, "brain"), True, (blocked, ())))[0])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="runs/clues")
    p.add_argument("--condition", default="only berries, learns everything, head start, fair kills, no toxin eaters")
    p.add_argument("--seeds", type=int, default=8)
    p.add_argument("--first-seed", type=int, default=281)
    p.add_argument("--evolve-steps", type=int, default=30000)
    p.add_argument("--worlds", type=int, default=12)
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()
    seeds, losses = range(a.first_seed, a.first_seed + a.seeds), ("nothing", "brain", "memory", "learning", *GROUPS)
    with ProcessPoolExecutor(a.workers) as pool:
        list(pool.map(_evolve, [(a.condition, s, a.evolve_steps) for s in seeds]))
        log.info("Evolved the populations")
        jobs = [(a.condition, s, a.evolve_steps, x, 100 + w) for s in seeds for x in losses for w in range(a.worlds)]
        table = np.array(list(pool.map(food, jobs))).reshape(len(seeds), len(losses), a.worlds)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "clues.json").write_text(json.dumps(
        {"condition": a.condition, "seeds": list(seeds), "losses": losses, "food": table.round(1).tolist()}))
    log.info("%-14s %s", "without", " ".join(f"{s:>9}" for s in seeds))
    for k, x in enumerate(losses):
        # Same worlds for all, so the error is that of the difference
        change = table[:, k] - table[:, 0]
        error = change.std(1, ddof=1) / a.worlds**0.5
        log.info("%-14s %s", x, " ".join(f"{m:5.0f}±{e:<3.0f}" for m, e in zip(table[:, k].mean(1), error)))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
