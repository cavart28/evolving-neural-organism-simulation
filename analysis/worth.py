"""Round 66: is the chase worth having, or is it lost by luck? Needs the populations of rounds 64 and 65.
Half of the hunters are chasers as they evolved, the other half are the same chasers that no longer use the sense they chase by.
PYTHONPATH=. python3 analysis/worth.py make out.json larger [repeats] [steps]   larger: 0 = the usual space, 1 = four times as much
PYTHONPATH=. python3 analysis/worth.py read out.json [out.json ...]"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import partial
from pathlib import Path

import numpy as np

from chaser import FELT
from ecosystem.experiment import larger
from ecosystem.genome import Genomes
from ecosystem.world import World
from own_ground import join
from reach import load, settings, steering

log = logging.getLogger(__name__)
# World, file: every saved population of rounds 64 and 65 in which at least .75 of the hunters chase
FOLDERS, ENOUGH = {"plan": ("runs/exp62", "runs/exp63/plan"), "careful": ("runs/exp63/careful",)}, 0.75
N_HUNTERS, N_GRAZERS, EVERY = 100, 1000, 250


def populations() -> list:
    return [(world, str(file)) for world, folders in FOLDERS.items() for folder in folders
            for file in sorted(Path(folder).glob("*_*.npz")) if (steering(load(file)[1]) > .5).mean() >= ENOUGH]


def numb(hunters: Genomes) -> Genomes:
    """The same hunters, but feeling prey to the left or right no longer leads to anything."""
    w_in, reflex = hunters.w_in.copy(), hunters.reflex.copy()
    w_in[:, :, FELT], reflex[:, :, FELT] = 0, 0
    return replace(hunters, w_in=w_in, reflex=reflex)


def race(large: bool, steps: int, job) -> dict:
    """The share of descendants of chasers among the hunters over time."""
    (name, file), repeat = job
    rng = np.random.default_rng(repeat)
    grazers, hunters = load(file)
    hunters = hunters[steering(hunters) > .5]
    size = 4 if large else 1
    chosen = hunters[rng.choice(len(hunters), size * N_HUNTERS // 2)]
    both = join([chosen, numb(chosen)])
    both.handicap[:] = np.arange(len(both.handicap)) < len(chosen.handicap)     # a label only: nothing is lacking
    cfg = replace(settings(name), mixing=False)     # so that the label stays with the descendants
    world = World(larger(cfg) if large else cfg, 80_000 + repeat, [grazers[rng.choice(len(grazers), size * N_GRAZERS)], both])
    shares, numbers = [], []
    while world.t < steps:
        world.step()
        if world.t % EVERY == 0:
            live = world.ranges[1][world.alive[world.ranges[1]]]
            shares.append(round(float(world.genes.handicap[live].mean()), 3))
            numbers.append(len(live))
    return {"world": name, "file": file, "repeat": repeat, "shares": shares, "hunters": numbers}


def make(out: Path, large: int, repeats: int = 2, steps: int = 1500) -> None:
    jobs = [(p, r) for r in range(repeats) for p in populations()]
    with ProcessPoolExecutor(4) as pool, out.open("w") as file:
        for found in pool.map(partial(race, bool(large), steps), jobs):
            print(json.dumps(found), file=file, flush=True)
    read(out)


def read(*files) -> None:
    for file in files:
        found = [json.loads(line) for line in Path(file).open()]
        x = np.array([f["shares"] for f in found])
        log.info("%s: %d races", file, len(x))
        log.info("  share of chasers every %d steps  %s", EVERY, x.mean(0).round(2).tolist())
        log.info("  standard error                   %s", (x.std(0, ddof=1) / len(x) ** .5).round(2).tolist())
        log.info("  chasers are more than half in    %s", (x > .5).mean(0).round(2).tolist())
        log.info("  one side is gone in              %s", ((x == 0) | (x == 1)).mean(0).round(2).tolist())
        log.info("  hunters                          %s", np.mean([f["hunters"] for f in found], 0).round().tolist())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if sys.argv[1] == "make":
        make(Path(sys.argv[2]), *map(int, sys.argv[3:]))
    else:
        read(*sys.argv[2:])
