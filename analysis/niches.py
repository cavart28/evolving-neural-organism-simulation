"""Rounds 87 and 89: do grazers that go for one kind of berry live side by side with those that go for both?
Two types of the same grazers, which differ only in the reflexes that turn them to berries, share a world. If each type
gains when it is rare, they keep each other alive.
In round 89 the types also have the gut for their own berry, and the berries share their growth or each have their own.
PYTHONPATH=. python3 analysis/niches.py run out.jsonl [repeats]
PYTHONPATH=. python3 analysis/niches.py guts out.jsonl [repeats]
PYTHONPATH=. python3 analysis/niches.py regions out.jsonl [repeats]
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
GUTS = {"A": 1.0, "B": 0.0, "both": 0.5}


def types(grazers: Genomes, first: str, second: str, share: float, rng) -> Genomes:
    """The label "handicap" marks the first type. Which grazer gets which type is chance."""
    grazers.handicap[:] = rng.permutation(len(grazers)) < share * len(grazers)
    grazers.reflex[:, TURN, SIDES] = np.where(grazers.handicap[:, None], TYPES[first], TYPES[second])
    grazers.acuity[:, SIDES] = 1
    return grazers


def race(job) -> dict:
    """job: types and share, world, repeat, guts. If types differ in their guts too, that is "shared" or "apart" (the growth of
    the berries) or "regions" (growth apart, and each of 16 regions has its own good berry), otherwise ""."""
    (first, second, share), seed, repeat, guts = job
    rng = np.random.default_rng(repeat)
    grazers, hunters = load(Path(FILE.format(seed)))
    cfg = replace(settings(WORLD), mixing=False)
    grazers = types(grazers[rng.choice(len(grazers), N_GRAZERS)], first, second, share, rng)
    if guts:
        cfg = replace(cfg, diet_sd=1e-9, diet_power=1.5, berries_apart=guts != "shared",      # guts work but do not change
                      berry_regions=4 if guts == "regions" else 1)
        grazers.diet[:] = np.where(grazers.handicap, GUTS[first], GUTS[second])
    world = World(cfg, 90_000 + repeat, [grazers, hunters[rng.choice(len(hunters), N_HUNTERS)]])
    shares, alive = [], []
    while world.t < N_STEPS:
        world.step()
        if world.t % EVERY == 0:
            live = world.ranges[0][world.alive[world.ranges[0]]]
            shares.append(round(float(world.genes.handicap[live].mean()), 4))
            alive.append(len(live))
    return {"first": first, "second": second, "start": share, "seed": seed, "repeat": repeat, "guts": guts,
            "shares": shares, "grazers": alive}


def run(out: Path, repeats: int = 3) -> None:
    compete(out, [(p, s, r, "") for r in range(repeats) for s in SEEDS for p in PAIRS])


def guts(out: Path, repeats: int = 3, kinds: tuple = ("apart", "shared")) -> None:
    compete(out, [(("A", "B", share), s, r, growth) for r in range(repeats) for s in SEEDS
                  for growth in kinds for share in (0.1, 0.9)])


def regions(out: Path, repeats: int = 3) -> None:
    guts(out, repeats, ("regions",))


def compete(out: Path, jobs: list) -> None:
    """Run these races. Those that are in the file already are not run again."""
    done = [json.loads(line) for line in out.open()] if out.exists() else []
    done = {(d["first"], d["second"], d["start"], d["seed"], d["repeat"], d.get("guts", "")) for d in done}
    jobs = [(p, *rest) for p, *rest in jobs if (*p, *rest) not in done]
    with ProcessPoolExecutor(4) as pool, out.open("a") as file:
        for found in pool.map(race, jobs):
            print(json.dumps(found), file=file, flush=True)
    read(out)


def odds(share) -> np.ndarray:
    """log2 of the odds: +1 means that the first type doubled, relative to the second."""
    share = np.clip(share, 1e-3, 1 - 1e-3)
    return np.log2(share / (1 - share))


def read(out: Path) -> None:
    found = [json.loads(line) for line in out.open()]
    setup = lambda f: (f.get("guts", ""), f["first"], f["second"], f["start"])
    for growth, first, second, start in dict.fromkeys(map(setup, found)):
        races = [f for f in found if setup(f) == (growth, first, second, start)]
        shares = np.array([f["shares"] for f in races])
        gain = odds(shares[:, -1]) - odds(start)
        each = [round(float(np.mean([g for g, f in zip(gain, races) if f["seed"] == s])), 1) for s in SEEDS]
        lost = (np.minimum(shares[:, -1], 1 - shares[:, -1]) < 0.01).sum()
        log.info("%s %s against %s from %.1f: share %s, doublings %.2f +- %.2f, gained in %d of %d, one type gone (< .01) in %d; worlds %s",
                 growth, first, second, start,
                 shares.mean(0).round(2).tolist(), gain.mean(), gain.std(ddof=1) / len(gain) ** .5, (gain > 0).sum(), len(gain), lost, each)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"run": run, "guts": guts, "regions": regions, "read": read}[sys.argv[1]](Path(sys.argv[2]), *map(int, sys.argv[3:]))
