"""Contests: is a brain from one moment (or lineage) better than another?

Cells are released into new worlds against chosen rivals, without division. With
`same_body` every cell gets a standard body, no enzymes and no difference in upkeep that
matters, so only the brain can make a difference.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .config import EcoConfig
from .genome import LEARNING, PAIN, Genomes
from .world import World

N_GRAZERS, N_HUNTERS, N_STEPS = 60, 25, 600


def pick(g: Genomes, n: int, rng, same_body: bool, hunter: bool) -> Genomes:
    out = g[rng.choice(len(g), n)]
    if same_body:
        mind = out.body[:, [LEARNING, PAIN]]        # these belong to the brain
        out.body[:] = (1.2, 1.0, 0, 0, 0, 0) if hunter else (1.2, 0, 0, 0, 0, 0)
        out.body[:, [LEARNING, PAIN]] = mind
        out.enzymes[:] = 0
    return out


def contest(job) -> tuple:
    """Returns (food energy per grazer, share of grazers eaten, kills per hunter, food from
    shells per grazer, energy per hunter from prey, less what poisonous prey cost)."""
    cfg, seed, grazers, hunters, same_body, blocked = job
    rng = np.random.default_rng(seed)
    founders = [pick(grazers, N_GRAZERS, rng, same_body, False),
                pick(hunters, N_HUNTERS, rng, same_body, True)]
    if cfg.poison:                      # the same choice of prey for all
        founders[0].coat[:] = np.arange(N_GRAZERS) % cfg.n_coats
    w = World(cfg, 50_000 + seed, founders, reproduce=False, blocked=blocked)
    for _ in range(N_STEPS):
        w.step()
    t, cfg = w.tally, w.cfg
    berries = t["good_berries"] * cfg.berry_energy - t["bad_berries"] * cfg.berry_harm + t["vitamin_energy"]
    food = (t["food_energy"] + t["sugar_energy"] + t["shell_energy"] + berries) / N_GRAZERS
    return (food, t["grazer_eaten"] / N_GRAZERS, t["grazer_eaten"] / N_HUNTERS,
            t["shell_energy"] / N_GRAZERS, t["meal"] / N_HUNTERS)


def tournament(cfg: EcoConfig, pairs: dict, n_worlds: int, workers: int = 4,
               same_body: bool = True, blocked=((), ())) -> dict:
    """pairs: name -> (grazer genomes, hunter genomes). Returns name -> (mean, error) [5]."""
    jobs = [(cfg, s, g, h, same_body, blocked) for g, h in pairs.values() for s in range(n_worlds)]
    with ProcessPoolExecutor(workers) as pool:
        rows = np.array(list(pool.map(contest, jobs))).reshape(len(pairs), n_worlds, 5)
    error = rows.std(1, ddof=1) / np.sqrt(n_worlds)
    return {k: (m, e) for k, m, e in zip(pairs, rows.mean(1), error)}
