"""Round 59: do hunters learn to chase when their bites are short?
PYTHONPATH=. python3 analysis/reach.py make folder      lets all worlds evolve, 4 at a time, and then watches their hunters
PYTHONPATH=. python3 analysis/reach.py read folder"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields, replace
from pathlib import Path

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, _keep
from ecosystem.genome import Genomes
from ecosystem.world import SPECIES, World
from own_ground import CONDITION, report, watch

log = logging.getLogger(__name__)
# What a bite reaches with a spike of length 2: 4.8, 3.0 and 1.8
WORLDS = {"usual": {}, "shorter": {"reach": 2.0, "spike_reach": 0.5}, "short": {"reach": 1.2, "spike_reach": 0.3}}
SEEDS, N_STEPS = (1, 2, 3, 4), 20_000
NOTED = ("grazers", "hunters", "toxic", "hunter_births", "hunter_rescued", "grazer_eaten", "grazer_lifespan",
         "hunter_spike", "hunter_speed", "grazer_speed", "hunter_neurons", "grazer_neurons", "hunter_learning")


def settings(name: str) -> EcoConfig:
    return replace(EcoConfig(), **CONDITIONS[CONDITION] | WORLDS[name])


def evolve(job) -> None:
    name, seed, folder = job
    if (folder / f"{name}_{seed}.npz").exists():
        return
    world = World(settings(name), seed)
    with (folder / f"{name}_{seed}.jsonl").open("w") as out:
        while world.t < N_STEPS:
            world.step()
            if world.t % 500 == 0:
                row = world.summary()
                print(json.dumps({"t": world.t} | {k: round(float(row[k]), 3) for k in NOTED}), file=out, flush=True)
    _keep(folder / f"{name}_{seed}.npz", [world.genes[r[world.alive[r]]] for r in world.ranges])


def observe(job) -> list:
    name, seed, folder, number = job
    with np.load(folder / f"{name}_{seed}.npz") as f:
        found = [Genomes(**{x.name: f[f"{s}/{x.name}"] for x in fields(Genomes)}) for s in SPECIES]
    return watch(settings(name), *found, seed, number)


def make(folder: Path, n_worlds: int = 24) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(evolve, [(name, s, folder) for s in SEEDS for name in WORLDS]))
        jobs = [(name, s, folder, n) for name in WORLDS for s in SEEDS for n in range(n_worlds)]
        table = np.array(list(pool.map(observe, jobs)))
    table = table.reshape(len(WORLDS), len(SEEDS), n_worlds, *table.shape[1:]).sum(2)
    (folder / "watched.json").write_text(json.dumps(dict(zip(WORLDS, table.round(2).tolist()))))


def read(folder: Path, first: int = 5000) -> None:
    for name, table in json.loads((folder / "watched.json").read_text()).items():
        log.info("---- %s", name)
        rows = [[r for r in map(json.loads, (folder / f"{name}_{s}.jsonl").open()) if r["t"] > first] for s in SEEDS]
        for key in NOTED:
            x = np.array([np.mean([r[key] for r in world]) for world in rows])
            log.info("%-18s %.2f +- %.2f  %s", key, x.mean(), x.std(ddof=1) / len(x) ** .5, x.round(2).tolist())
        report(np.array(table))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"make": make, "read": read}[sys.argv[1]](Path(sys.argv[2]))
