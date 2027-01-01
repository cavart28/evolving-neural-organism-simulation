"""Can memory beat the best reflex when no sense shows the way?

Tunes three simple grazers by random search, with equal effort: reflexes only, reflexes plus one
slow neuron, and (in the default world) reflexes with a left-right sense. No evolution involved.
Run with: python3 -m ecosystem.handmade   (about 80 minutes on 4 cores)
"""
import logging
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .arena import contest
from .config import EcoConfig
from .genome import SENSORS, empty, random_genomes

log = logging.getLogger(__name__)
ONE_NOSE, TWO_NOSES = EcoConfig(side_senses=False), EcoConfig()
FOOD, SIDE = SENSORS.index("food level"), SENSORS.index("food left-right")
LIGHT, A, SIDE_A, B, SIDE_B = (SENSORS.index(s) for s in (
    "light level", "berry A level", "berry A left-right", "berry B level", "berry B left-right"))


def grazer(p, cfg):
    """p: thrust, thrust per smell, turn, turn per smell, thrust and turn per remembered smell,
    pace of the neuron, turn per left-right difference."""
    g = empty(10, cfg)
    g.active[:, 0] = True
    g.body[:] = (1.2, 0, 0, 0, 0, 0)
    g.acuity[:, [FOOD, SIDE]] = 1
    g.w_in[:, 0, FOOD], g.pace[:] = 0.4, p[6]
    g.w_out[:, 0, -1], g.reflex[:, 0, FOOD], g.w_out[:, 1, -1], g.reflex[:, 1, FOOD] = p[:4]
    g.w_out[:, 0, 0], g.w_out[:, 1, 0], g.reflex[:, 1, SIDE] = p[4] / 0.4, p[5] / 0.4, p[7]
    return g


def day_grazer(p, cfg):
    """For worlds where day and night decide which berry feeds. p: thrust: rest, light, A, B; turn: rest, light, side A, side B;
    a neuron for the day: from side A, from side B, light, rest; one for the night: the same four; to turn: both."""
    g = empty(1, cfg)
    g.active[:, :2] = True
    g.body[:] = (1.2, 0, 0, 0, 0, 0)
    g.acuity[:, [LIGHT, A, SIDE_A, B, SIDE_B]] = 1
    g.w_out[:, 0, -1], g.reflex[:, 0, [LIGHT, A, B]] = p[0], p[1:4]
    g.w_out[:, 1, -1], g.reflex[:, 1, [LIGHT, SIDE_A, SIDE_B]] = p[4], p[5:8]
    for k in (0, 1):
        g.w_in[:, k, [SIDE_A, SIDE_B, LIGHT, -1]] = p[8 + 4 * k:12 + 4 * k]
    g.w_out[:, 1, :2] = p[16:]
    return g


def food(job) -> float:
    p, cfg, seed = job
    hunters = random_genomes(np.random.default_rng(0), 40, cfg, True)
    return contest((cfg, seed, grazer(p, cfg), hunters, True, ((), ())))[0]


def draw(rng, kind):
    p = np.r_[rng.normal(1, 1), rng.normal(0, 1), rng.normal(0, 1), rng.normal(0, 1), 0, 0, 1, 0]
    if kind == "memory":
        p[4:6], p[6] = rng.normal(0, 1.5, 2), np.exp(rng.uniform(np.log(0.03), 0))
    if kind == "two noses":
        p[7] = rng.normal(0, 1.5)
    return p


def vary(rng, p, kind):
    q = p + rng.normal(0, 0.3, 8) * (rng.random(8) < 0.6)
    q[6] = np.clip(p[6] * np.exp(rng.normal(0, 0.3)), 0.02, 1)
    if kind != "memory":
        q[4:7] = 0, 0, 1
    if kind != "two noses":
        q[7] = 0
    return q


def tune(pool, kind, rounds=6, start=64, children=40, keep=8):
    """Returns the best parameters and their food in 32 worlds not used for the choice."""
    cfg = TWO_NOSES if kind == "two noses" else ONE_NOSE
    rng = np.random.default_rng(1)

    def score(candidates, first, worlds):
        jobs = [(p, cfg, first + s) for p in candidates for s in range(worlds)]
        return np.array(list(pool.map(food, jobs))).reshape(len(candidates), worlds)

    group = [draw(rng, kind) for _ in range(start)]
    for r in range(rounds):
        best = [group[k] for k in np.argsort(-score(group, 1000 * r, 3).mean(1))[:keep]]
        group = best + [vary(rng, best[k % keep], kind) for k in range(children)]
    winner = best[score(best[:4], 90_000, 16).mean(1).argmax()]
    return winner, score([winner], 95_000, 32)[0]


def main():
    begin = time.time()
    with ProcessPoolExecutor() as pool:
        for kind in ("reflex", "memory", "two noses"):
            p, y = tune(pool, kind)
            log.info("%-10s food %.0f ± %.0f  p=%s  %.0f s", kind, y.mean(),
                     y.std(ddof=1) / len(y) ** 0.5, np.round(p, 2), time.time() - begin)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
