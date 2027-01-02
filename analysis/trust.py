"""Rounds 74 and 75: what is it worth to trust what one has learnt?
hunters: those of the end of round 74 without learning, without learning and inborn taste, or with everybody's trust set to 1.
grazers: races between two halves of the same grazers (those of round 69), which trust what they learn more, or less, and as before.
PYTHONPATH=. python3 analysis/trust.py hunters out.json [worlds] | grazers out.jsonl [repeats] | read_hunters out.json | read_grazers out.jsonl"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from ecosystem.experiment import without
from ecosystem.genome import Genomes
from ecosystem.world import World
from own_ground import join, watch
from reach import load, settings

log = logging.getLogger(__name__)
SEEDS, GROUPS = (13, 14, 15, 16), ("whole", "unlearning", "ignorant", "trust 1")
LOUDNESS, N_GRAZERS, N_HUNTERS, N_STEPS, MOMENTS = (1 / 3, 1.0, 3.0), 4000, 400, 3000, 4


def changed(hunters: Genomes, what: str) -> Genomes:
    if what == "whole":
        return hunters
    if what == "trust 1":
        return replace(hunters, trust=np.ones_like(hunters.trust))
    hunters = without(hunters, "learning")
    return replace(hunters, taste=np.zeros_like(hunters.taste)) if what == "ignorant" else hunters


def one_hunt(job) -> list:
    seed, number = job
    return watch(settings("trust"), *load(Path(f"runs/exp71/trust/{seed}_20000.npz")), seed, number, GROUPS, changed)


def hunters(out: Path, n_worlds: int = 32) -> None:
    with ProcessPoolExecutor(4) as pool:
        table = np.array(list(pool.map(one_hunt, [(s, n) for s in SEEDS for n in range(n_worlds)])))
    table = table.reshape(len(SEEDS), n_worlds, *table.shape[1:]).sum(1)
    out.write_text(json.dumps({"groups": GROUPS, "table": table.round(2).tolist()}))
    read_hunters(out)


def read_hunters(out: Path) -> None:
    t = np.array(json.loads(out.read_text())["table"])
    energy = 100 * t[:, :, 4] / t[:, :, 0]
    for name, x in {"energy per 100 steps": energy, "the same, as a share of the whole": energy / energy[:, :1],
                    "share of bites into poison": t[:, :, 3] / t[:, :, 2], "kills per 1000 steps": 1000 * t[:, :, 5] / t[:, :, 0]}.items():
        log.info(name)
        for k, group in enumerate(GROUPS):
            log.info("  %-10s %.2f +- %.2f  %s", group, x[:, k].mean(), x[:, k].std(ddof=1) / len(x) ** .5, x[:, k].round(2).tolist())


def race(job) -> dict:
    """The share of descendants of the grazers with the changed trust, at MOMENTS moments. Trust itself does not mutate."""
    seed, loudness, repeat = job
    rng = np.random.default_rng(repeat)
    grazers, hunting = load(Path(f"runs/exp67/big/{seed}_20000.npz"))
    chosen = grazers[rng.choice(len(grazers), N_GRAZERS // 2)]
    both = join([chosen, chosen])
    both.handicap[:] = np.arange(N_GRAZERS) >= N_GRAZERS // 2       # only a label here
    both.trust[:] = np.where(both.handicap, loudness, 1)
    world = World(replace(settings("larger trust"), mixing=False, trust_sd=1e-12), 80_000 + repeat,
                  [both, hunting[rng.choice(len(hunting), N_HUNTERS)]])
    shares = []
    while world.t < N_STEPS:
        world.step()
        if world.t % (N_STEPS // MOMENTS) == 0:
            live = world.ranges[0][world.alive[world.ranges[0]]]
            shares.append(round(float(world.genes.handicap[live].mean()), 3))
    return {"seed": seed, "trust": round(loudness, 2), "repeat": repeat, "shares": shares}


def grazers(out: Path, repeats: int = 3) -> None:
    jobs = [(s, k, r) for r in range(repeats) for s in SEEDS for k in LOUDNESS]
    with ProcessPoolExecutor(4) as pool, out.open("w") as file:
        for found in pool.map(race, jobs):
            print(json.dumps(found), file=file, flush=True)
    read_grazers(out)


def read_grazers(out: Path) -> None:
    found = [json.loads(line) for line in out.open()]
    for trust in sorted({f["trust"] for f in found}):
        races = [f for f in found if f["trust"] == trust]
        x = np.array([f["shares"] for f in races])
        each = [round(float(np.mean([f["shares"][-1] for f in races if f["seed"] == s])), 2) for s in SEEDS]
        log.info("trust %.2f against 1: share of its descendants over time %s +- %.2f, ahead in %d of %d; worlds %s", trust,
                 x.mean(0).round(2).tolist(), x[:, -1].std(ddof=1) / len(x) ** .5, (x[:, -1] > .5).sum(), len(x), each)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {f.__name__: f for f in (hunters, grazers, read_hunters, read_grazers)}[sys.argv[1]](Path(sys.argv[2]), *map(int, sys.argv[3:]))
