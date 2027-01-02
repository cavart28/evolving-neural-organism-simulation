"""Round 59: do hunters learn to chase when their bites are short?
Round 63: does evolution find the chase with a gut, or with new connections that follow the body plan?
PYTHONPATH=. python3 analysis/reach.py make folder [set]      lets all worlds evolve, 4 at a time, and then watches their hunters
PYTHONPATH=. python3 analysis/reach.py read folder [set]"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, _keep, larger
from ecosystem.genome import MOTORS, SENSORS, Genomes
from ecosystem.world import SPECIES, World
from own_ground import CONDITION, report, watch

log = logging.getLogger(__name__)
# What a bite reaches with a spike of length 2: 4.8, 3.0 and 1.8
WORLDS = {"usual": {}, "shorter": {"reach": 2.0, "spike_reach": 0.5}, "short": {"reach": 1.2, "spike_reach": 0.3}}
SHORTER = WORLDS["shorter"]
SETS = {"reach": WORLDS,
        "plan": {"gut and plan": SHORTER | {"gut": 20.0, "body_plan": 0.2}, "plan": SHORTER | {"body_plan": 0.2},
                 "gut": SHORTER | {"gut": 20.0}}}
# A child loses a quarter of the usual number of connections. New ones that follow the body are as common as before (.2)
SETS["careful"] = {"careful": SHORTER | {"wire_change": 0.25, "body_plan": 0.8}}
# Cells divide at four times the energy, so they live longer and fewer are born. Hunters need half as much to live, and bad
# berries do half the harm. Then a fifth of the grazers that die are eaten, and no longer one in fourteen
SETS["big"] = {"big": SETS["plan"]["plan"] | {"divide_energy": 160.0, "hunter_divide_energy": 180.0, "hunter_base_cost": 0.035,
                                               "berry_harm": 2.5}}
# How loudly learning speaks is inherited. In "deaf trust" that gene does nothing, so what happens to it there is chance
SETS["trust"] = {"trust": SETS["big"]["big"] | {"trust_sd": 0.15},
                 "deaf trust": SETS["big"]["big"] | {"trust_sd": 0.15, "trust_works": False}}
# Scent comes in puffs, and an inherited echo can bridge the gaps. In "deaf echo" that gene does nothing
PUFFS = SETS["big"]["big"] | {"lulls": 0.7, "lull_steps": 10.0, "echo_sd": 0.05}
SETS["echo"] = {"echo": PUFFS, "deaf echo": PUFFS | {"echo_works": False}}
# The same puffs, but what can evolve to bridge them is a property of single neurons
SETS["linger"] = {"linger": PUFFS | {"echo_sd": 0.0, "linger_sd": 0.05}, "puffs": PUFFS | {"echo_sd": 0.0}}
# And with gates that come and go. In "deaf gates" gated neurons forget all the same
SETS["gates"] = {"gates": SETS["linger"]["linger"] | {"gate_change": 0.003}}
SETS["gates"]["deaf gates"] = SETS["gates"]["gates"] | {"linger_works": False}
# Guts that suit one berry better suit the other less. In "diet" specialists gain more than they lose, in "easy diet" less
SETS["diet"] = {"diet": SETS["big"]["big"] | {"diet_sd": 0.05, "diet_power": 1.5},
                "easy diet": SETS["big"]["big"] | {"diet_sd": 0.05, "diet_power": 0.5}}
ALL = {name: world for worlds in SETS.values() for name, world in worlds.items()}
SEEDS, N_STEPS = (1, 2, 3, 4), 20_000
NOTED = ("grazers", "hunters", "toxic", "hunter_births", "hunter_rescued", "grazer_eaten", "grazer_lifespan",
         "hunter_spike", "hunter_speed", "grazer_speed", "hunter_neurons", "grazer_neurons", "hunter_learning",
         "grazer_learning", "grazer_poisoned", "grazer_starved", "hunter_poisoned", "hunter_trust", "grazer_trust", "bad_bites",
         "hunter_pain", "hunter_torn", "hunter_echo", "grazer_echo", "hunter_linger", "grazer_linger",
         "hunter_gates", "grazer_gates", "hunter_held", "grazer_held", "grazer_eats_A", "grazer_eats_B")


def settings(name: str) -> EcoConfig:
    """A world of SETS. "larger" in front of its name: four times the space with four times as much of everything."""
    cfg = replace(EcoConfig(), **CONDITIONS[CONDITION] | ALL[name.removeprefix("larger ")])
    return larger(cfg) if name.startswith("larger ") else cfg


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


def load(file: Path) -> list:
    with np.load(file) as f:
        return [Genomes.of(f, s) for s in SPECIES]


def observe(job) -> list:
    name, seed, folder, number = job
    return watch(settings(name), *load(folder / f"{name}_{seed}.npz"), seed, number)


def steering(g: Genomes, sense: str = "vibration left-right") -> np.ndarray:
    """How strongly each cell turns towards (+) or away from (-) what it feels, by reflex or through one neuron."""
    k, turn = SENSORS.index(sense), MOTORS.index("turn")
    by_neurons = (g.w_out[:, turn, :-1] * g.w_in[:, :, k] * g.active).sum(1)
    return (g.reflex[:, turn, k] + by_neurons) * (g.acuity[:, k] > 0)


def make(folder: Path, chosen: str = "reach", n_worlds: int = 24) -> None:
    worlds = SETS[chosen]
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(evolve, [(name, s, folder) for s in SEEDS for name in worlds]))
        jobs = [(name, s, folder, n) for name in worlds for s in SEEDS for n in range(n_worlds)]
        table = np.array(list(pool.map(observe, jobs)))
    table = table.reshape(len(worlds), len(SEEDS), n_worlds, *table.shape[1:]).sum(2)
    (folder / "watched.json").write_text(json.dumps(dict(zip(worlds, table.round(2).tolist()))))


def read(folder: Path, _=None, first: int = 5000) -> None:
    for name, table in json.loads((folder / "watched.json").read_text()).items():
        log.info("---- %s", name)
        rows = [[r for r in map(json.loads, (folder / f"{name}_{s}.jsonl").open()) if r["t"] > first] for s in SEEDS]
        for key in NOTED:
            x = np.array([np.mean([r[key] for r in world]) for world in rows])
            log.info("%-18s %.2f +- %.2f  %s", key, x.mean(), x.std(ddof=1) / len(x) ** .5, x.round(2).tolist())
        for s, who in enumerate(SPECIES):
            x = [steering(load(folder / f"{name}_{seed}.npz")[s]) for seed in SEEDS]
            log.info("%-18s towards %s  away %s", who, [round(float((v > .5).mean()), 2) for v in x],
                     [round(float((v < -.5).mean()), 2) for v in x])
        report(np.array(table))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"make": make, "read": read}[sys.argv[1]](Path(sys.argv[2]), *sys.argv[3:])
