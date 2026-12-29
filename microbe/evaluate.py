"""Controlled tests: does evolution improve behaviour, and which senses matter?

Every group is released into the same set of new worlds, without reproduction.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .brain import SENSOR_GROUPS, random_genomes
from .config import Config
from .simulation import Simulation

# Few cells per world, so that skill and not the food supply limits how much they eat
N_CELLS, N_STEPS = 30, 1200


def _trial(job):
    cfg, seed, genomes, speed, blocked = job
    if genomes is None:
        genomes = random_genomes(np.random.default_rng(seed), N_CELLS, cfg.n_hidden)
        speed = np.ones(N_CELLS)
    else:
        pick = np.random.default_rng(seed).choice(len(genomes), N_CELLS)
        genomes, speed = genomes[pick], speed[pick]
    sim = Simulation(cfg, 10_000 + seed, genomes, speed, reproduce=False, blocked_sensors=blocked)
    for _ in range(N_STEPS):
        sim.step()
    dead = np.array(sim.dead, dtype=int).reshape(-1, 5)
    causes = np.bincount(dead[:, 1], minlength=3) / N_CELLS
    meals = (dead[:, 3].sum() + sim.meals[sim.alive].sum()) / N_CELLS
    return [meals, sim.alive.sum() / N_CELLS, *causes]


def _summary(rows) -> dict:
    rows = np.array(rows)
    mean, se = rows.mean(0), rows.std(0, ddof=1) / np.sqrt(len(rows))
    names = ["meals", "survival", "starved", "poisoned", "eaten"]
    return {n: [round(float(m), 4), round(float(s), 4)] for n, m, s in zip(names, mean, se)}


def evaluate(cfg: Config, groups: dict, n_worlds: int, workers: int) -> dict:
    """groups: name -> (genomes or None for random, speed, blocked sensor indices)."""
    jobs = [(cfg, seed, *group) for group in groups.values() for seed in range(n_worlds)]
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(_trial, jobs))
    return {name: _summary(rows[k * n_worlds:(k + 1) * n_worlds])
            for k, name in enumerate(groups)}


def standard_groups(snapshots: dict) -> dict:
    """Random brains, each training snapshot, and the last one with each sense blocked."""
    groups = {"random": (None, None, ())}
    for step, (genomes, speed) in snapshots.items():
        groups[f"step {step}"] = (genomes, speed, ())
    genomes, speed = snapshots[max(snapshots)]
    for name, sensors in SENSOR_GROUPS.items():
        groups[f"without {name}"] = (genomes, speed, sensors)
    return groups
