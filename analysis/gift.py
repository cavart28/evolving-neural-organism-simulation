"""Round 70: what are learning and memory worth to grazers, in short lives and in long ones? Needs the populations of round 69.
Half of 4000 grazers are as they evolved, the other half are the same and lack one ability, which their descendants lack too.
PYTHONPATH=. python3 analysis/gift.py make out.jsonl [repeats] | read out.jsonl"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from ecosystem.world import World
from own_ground import join
from reach import load, settings

log = logging.getLogger(__name__)
# folder of round 69: world, steps. About 13 lifetimes in both
WORLDS = {"usual": ("larger plan", 1000), "big": ("larger big", 3000)}
LACKING, SEEDS, N_GRAZERS, N_HUNTERS, MOMENTS = ("nothing", "learning", "memory"), (13, 14, 15, 16), 4000, 400, 4


def race(job) -> dict:
    """The share of descendants of the whole grazers, at MOMENTS moments."""
    folder, seed, what, repeat = job
    name, steps = WORLDS[folder]
    rng = np.random.default_rng(repeat)
    grazers, hunters = load(Path(f"runs/exp67/{folder}/{seed}_20000.npz"))
    chosen = grazers[rng.choice(len(grazers), N_GRAZERS // 2)]
    both = join([chosen, chosen])
    both.handicap[:] = np.arange(N_GRAZERS) >= N_GRAZERS // 2
    world = World(replace(settings(name), mixing=False), 70_000 + repeat,       # so that the lack stays with the descendants
                  [both, hunters[rng.choice(len(hunters), N_HUNTERS)]], handicap=what)
    shares = []
    while world.t < steps:
        world.step()
        if world.t % (steps // MOMENTS) == 0:
            live = world.ranges[0][world.alive[world.ranges[0]]]
            shares.append(round(float(1 - world.genes.handicap[live].mean()), 3))
    return {"world": folder, "seed": seed, "lacking": what, "repeat": repeat, "shares": shares}


def make(out: Path, repeats: int = 3) -> None:
    jobs = [(w, s, k, r) for r in range(repeats) for w in WORLDS for s in SEEDS for k in LACKING]
    with ProcessPoolExecutor(4) as pool, out.open("w") as file:
        for found in pool.map(race, jobs):
            print(json.dumps(found), file=file, flush=True)
    read(out)


def read(out: Path) -> None:
    found = [json.loads(line) for line in out.open()]
    for world in WORLDS:
        for what in LACKING:
            races = [f for f in found if (f["world"], f["lacking"]) == (world, what)]
            x = np.array([f["shares"] for f in races])
            each = [round(float(np.mean([f["shares"][-1] for f in races if f["seed"] == s])), 2) for s in SEEDS]
            log.info("%-5s whole against those without %-8s share of the whole over time %s +- %.2f, ahead in %d of %d; worlds %s",
                     world, what, x.mean(0).round(2).tolist(), x[:, -1].std(ddof=1) / len(x) ** .5, (x[:, -1] > .5).sum(), len(x), each)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"make": make, "read": read}[sys.argv[1]](Path(sys.argv[2]), *map(int, sys.argv[3:]))
