"""Round 87: do grazers that go for one kind of berry live side by side with those that go for both?
Two types of the same grazers, which differ only in the reflexes that turn them to berries, share a world. If each type
gains when it is rare, they keep each other alive.
PYTHONPATH=. python3 analysis/niches.py run out.jsonl [repeats]
PYTHONPATH=. python3 analysis/niches.py read out.jsonl"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from ecosystem.genome import MOTORS, SENSORS, Genomes
from ecosystem.world import World
from reach import load, settings
from trust import N_GRAZERS, N_HUNTERS, SEEDS

log = logging.getLogger(__name__)
WORLD, FILE = "larger big", "runs/exp67/big/{}_20000.npz"
TURN, SIDES = MOTORS.index("turn"), [SENSORS.index(f"berry {b} left-right") for b in "AB"]
TYPES = {"A": (3, 0), "B": (0, 3), "both": (3, 3)}      # how strongly they turn to each berry
PAIRS = [("A", "both", s) for s in (0.1, 0.5, 0.9)] + [("A", "B", s) for s in (0.1, 0.5, 0.9)]
N_STEPS, EVERY = 3000, 750


def types(grazers: Genomes, first: str, second: str, share: float, rng) -> Genomes:
    """The label "handicap" marks the first type. Which grazer gets which type is chance."""
    grazers.handicap[:] = rng.permutation(len(grazers)) < share * len(grazers)
    grazers.reflex[:, TURN, SIDES] = np.where(grazers.handicap[:, None], TYPES[first], TYPES[second])
    grazers.acuity[:, SIDES] = 1
    return grazers


def race(job) -> dict:
    (first, second, share), seed, repeat = job
    rng = np.random.default_rng(repeat)
    grazers, hunters = load(Path(FILE.format(seed)))
    world = World(replace(settings(WORLD), mixing=False), 90_000 + repeat,
                  [types(grazers[rng.choice(len(grazers), N_GRAZERS)], first, second, share, rng),
                   hunters[rng.choice(len(hunters), N_HUNTERS)]])
    shares, alive = [], []
    while world.t < N_STEPS:
        world.step()
        if world.t % EVERY == 0:
            live = world.ranges[0][world.alive[world.ranges[0]]]
            shares.append(round(float(world.genes.handicap[live].mean()), 4))
            alive.append(len(live))
    return {"first": first, "second": second, "start": share, "seed": seed, "repeat": repeat, "shares": shares, "grazers": alive}


def run(out: Path, repeats: int = 3) -> None:
    jobs = [(p, s, r) for r in range(repeats) for s in SEEDS for p in PAIRS]
    with ProcessPoolExecutor(4) as pool, out.open("w") as file:
        for found in pool.map(race, jobs):
            print(json.dumps(found), file=file, flush=True)
    read(out)


def odds(share) -> np.ndarray:
    """log2 of the odds: +1 means that the first type doubled, relative to the second."""
    share = np.clip(share, 1e-3, 1 - 1e-3)
    return np.log2(share / (1 - share))


def read(out: Path) -> None:
    found = [json.loads(line) for line in out.open()]
    for first, second, start in PAIRS:
        races = [f for f in found if (f["first"], f["second"], f["start"]) == (first, second, start)]
        shares = np.array([f["shares"] for f in races])
        gain = odds(shares[:, -1]) - odds(start)
        each = [round(float(np.mean([g for g, f in zip(gain, races) if f["seed"] == s])), 1) for s in SEEDS]
        log.info("%s against %s from %.1f: share %s, doublings %.2f +- %.2f, gained in %d of %d; worlds %s", first, second, start,
                 shares.mean(0).round(2).tolist(), gain.mean(), gain.std(ddof=1) / len(gain) ** .5, (gain > 0).sum(), len(gain), each)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"run": run, "read": read}[sys.argv[1]](Path(sys.argv[2]), *map(int, sys.argv[3:]))
