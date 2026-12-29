"""Controlled tests: does evolution improve behaviour, and which senses matter?

Every group is released into the same set of new worlds, without reproduction.

Two tests per group:
* survival test: the normal world; counts meals, sugar and causes of death.
* avoidance test: toxin and light are present but harmless and predators are absent, so
  exposed cells are not removed by death. "toxin_exposure" is the toxin met by the cells
  divided by the average in the water (1 = no avoidance), "burn_exposure" likewise.
"""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from .brain import SENSOR_GROUPS, random_genomes
from .config import Config
from .environment import TOXIN
from .simulation import Simulation

# Few cells per world, so that skill and not the food supply limits how much they eat
N_CELLS, N_STEPS = 30, 1200
WARM_UP = 200       # steps for cells to spread out before exposure is measured


def _release(cfg, seed, genomes, speed, blocked) -> Simulation:
    if genomes is None:
        genomes = random_genomes(np.random.default_rng(seed), N_CELLS, cfg.n_hidden)
        speed = np.ones(N_CELLS)
    else:
        pick = np.random.default_rng(seed).choice(len(genomes), N_CELLS)
        genomes, speed = genomes[pick], speed[pick]
    return Simulation(cfg, 10_000 + seed, genomes, speed, reproduce=False, blocked_sensors=blocked)


def _exposure(cfg, *group):
    sim = _release(replace(cfg, toxin_damage=0.0, burn_damage=0.0, n_predators=0), *group)
    met = np.zeros(2)
    average = np.zeros(2)
    for step in range(N_STEPS):
        sim.step()
        if step < WARM_UP or not sim.alive.any():
            continue
        env = sim.env
        fields = np.stack([env.chem[TOXIN], np.maximum(env.light - cfg.burn_from, 0)])
        met += env.sample(fields, sim.pos[sim.alive]).mean(1)
        average += fields.mean((1, 2))
    return met / average if average.all() else np.full(2, np.nan)


def _trial(job):
    cfg, *group = job
    sim = _release(cfg, *group)
    for _ in range(N_STEPS):
        sim.step()
    dead = np.array(sim.dead, dtype=int).reshape(-1, 6)
    causes = np.bincount(dead[:, 1], minlength=4) / N_CELLS
    meals = (dead[:, 3].sum() + sim.meals[sim.alive].sum()) / N_CELLS
    sugar = (dead[:, 5].sum() + sim.sugars[sim.alive].sum()) / N_CELLS
    return [meals, sugar, sim.alive.sum() / N_CELLS, *causes, *_exposure(cfg, *group)]


def _summary(rows) -> dict:
    rows = np.array(rows)
    mean = np.nanmean(rows, 0)
    se = np.nanstd(rows, 0, ddof=1) / np.sqrt((~np.isnan(rows)).sum(0))
    names = ["meals", "sugar", "survival", "starved", "poisoned", "eaten", "burned",
             "toxin_exposure", "burn_exposure"]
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
