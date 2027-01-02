"""Round 72: would it pay hunters to avoid poisonous prey, and what keeps them from it? Needs the populations of round 69.
Hunters as they evolved, and the same with hand-made genes for learning, pain and the taste they are born with.
Round 73: the same with learning that speaks louder: plastic is what a learnt value of 1 adds to the strike and turn motors (2.5 before).
PYTHONPATH=. python3 analysis/taste.py make out.json [plastic] | read out.json"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import partial
from pathlib import Path

import numpy as np

from ecosystem.genome import LEARNING, PAIN, Genomes
from own_ground import watch
from reach import load, settings

log = logging.getLogger(__name__)
SEEDS, N_WORLDS = (13, 14, 15, 16), 32
# ignorant: no taste and no learning. pain: feels harm fully. learner: also learns fast, from no opinion.
# knower: born knowing that coat 0 is harmless and the others are poisonous. strong: the same, three times as firmly
GROUPS = ("whole", "ignorant", "pain", "learner", "knower", "strong")


def changed(hunters: Genomes, what: str) -> Genomes:
    if what == "whole":
        return hunters
    body, taste = hunters.body.copy(), hunters.taste.copy()
    if what in ("pain", "learner"):
        body[:, PAIN] = 1
    if what != "pain":
        body[:, LEARNING] = 0.8 if what == "learner" else 0
        taste[:] = 0
    if what in ("knower", "strong"):
        taste[:] = np.where(np.arange(taste.shape[1]) == 0, 1, -1) * (3 if what == "strong" else 1)
    return replace(hunters, body=body, taste=taste)


def one(plastic: float, job) -> list:
    seed, number = job
    return watch(replace(settings("big"), plastic=plastic), *load(Path(f"runs/exp67/big/{seed}_20000.npz")), seed, number, GROUPS, changed)


def make(out: Path, plastic: float = 2.5) -> None:
    with ProcessPoolExecutor(4) as pool:
        table = np.array(list(pool.map(partial(one, plastic), [(s, n) for s in SEEDS for n in range(N_WORLDS)])))
    table = table.reshape(len(SEEDS), N_WORLDS, *table.shape[1:]).sum(1)
    out.write_text(json.dumps({"groups": GROUPS, "table": table.round(2).tolist()}))
    read(out)


def read(out: Path) -> None:
    t = np.array(json.loads(out.read_text())["table"])
    for name, x in {"energy per 100 steps": 100 * t[:, :, 4] / t[:, :, 0], "share of bites into poison": t[:, :, 3] / t[:, :, 2],
                    "torn per 100 steps": 100 * t[:, :, 2] / t[:, :, 0], "kills per 1000 steps": 1000 * t[:, :, 5] / t[:, :, 0],
                    "steps lived": t[:, :, 0] / t[:, :1, 0]}.items():
        log.info(name)
        for k, group in enumerate(GROUPS):
            log.info("  %-9s %.2f +- %.2f  %s", group, x[:, k].mean(), x[:, k].std(ddof=1) / len(x) ** .5, x[:, k].round(2).tolist())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"make": make, "read": read}[sys.argv[1]](Path(sys.argv[2]), *map(float, sys.argv[3:]))
