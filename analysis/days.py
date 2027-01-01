"""Round M7: when day and night decide which berry feeds, do neurons beat the best reflexes?

python3 analysis/days.py [day length ...]   Tunes two hand-made grazers with equal effort: reflexes only, and the same reflexes
plus two neurons that light can switch off. No evolution involved."""
import json
import logging
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from ecosystem.arena import N_GRAZERS, N_HUNTERS, N_STEPS, contest, pick                   # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS                                               # noqa: E402
from ecosystem.genome import SENSORS, Genomes, empty, random_genomes                      # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

LIGHT, A, SIDE_A, B, SIDE_B = (SENSORS.index(s) for s in (
    "light level", "berry A level", "berry A left-right", "berry B level", "berry B left-right"))
OUT = Path("runs/exp_days/brains_days.json")
DAY = np.log1p(8)               # what the light sense reports by day; 0 at night
# Reflexes. thrust: rest, light, A, B; turn: rest, light, side A, side B
# Neurons. First one, for the day: from side A, from side B, light, rest; second one, for the night: the same four; to turn: both
START = {False: np.array([-1, 1.2, 0, 0, 0, 0, 1, 0] + [0.] * 10),       # goes to A by day and rests at night
         True: np.array([1.5, 0, 0, 0, 2, -4 / DAY, 0, 0, 1, -1, 4 / DAY, -4, -1, 1, 4 / DAY, 0, 2, 2])}
STEP = np.array([.5, .3, .3, .3, .3, .3, .6, .6, .4, .4, .5, .6, .4, .4, .5, .6, .5, .5])


def brain(p, cfg):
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


def setting(length):
    cfg = replace(EcoConfig(), **CONDITIONS["day and night"] | {"day_length": length})
    return cfg, random_genomes(np.random.default_rng(0), 40, cfg, True)


def race(job):
    """Several brains share one world, with the same number of cells each. Returns berry energy per cell for each brain."""
    group, length, seed = job
    (cfg, hunters), rng = setting(length), np.random.default_rng(seed)
    parts, who = [brain(p, cfg) for p in group], np.arange(N_GRAZERS) % len(group)
    grazers = Genomes(**{k: np.concatenate([x.as_dict()[k] for x in parts])[who] for k in parts[0].as_dict()})
    w = World(cfg, 50_000 + seed, [grazers, pick(hunters, N_HUNTERS, rng, True, True)], reproduce=False)
    got, eat = np.zeros(N_GRAZERS), w.water.eat_berries

    def count(pos, reach):
        cells = w.ranges[0][w.alive[w.ranges[0]]]       # nobody is born, so a slot keeps its brain
        berries = eat(pos, reach)
        good = w.water.good_kind
        got[cells] += berries[:, good] * cfg.berry_energy - berries[:, 1 - good] * cfg.berry_harm
        return berries

    w.water.eat_berries = count
    for _ in range(N_STEPS):
        w.step()
    return np.bincount(who, got) / np.bincount(who)


def food(job):
    p, length, seed = job
    cfg, hunters = setting(length)
    return contest((cfg, seed, brain(p, cfg), hunters, True, ((), ())))[0]


def tune(pool, length, neurons, rounds=5, children=42, keep=6, worlds=32):
    rng = np.random.default_rng(1)

    def vary(p, size):
        q = p + size * STEP * rng.normal(0, 1, len(p)) * (rng.random(len(p)) < .5)
        if not neurons:
            q[8:] = 0
        return q

    def score(group, first, n):
        """Every brain races in n worlds, each time against five others drawn at random."""
        jobs, total, times = [], np.zeros(len(group)), np.zeros(len(group))
        for _ in range(n):
            order = rng.permutation(len(group))
            jobs += [order[k:k + 6] for k in range(0, len(order), 6)]
        for members, y in zip(jobs, pool.map(race, [([group[k] for k in m], length, first + j) for j, m in enumerate(jobs)])):
            total[members] += y
            times[members] += 1
        return total / times

    best = [START[neurons]]
    for r in range(rounds):
        group = best + [vary(best[k % len(best)], 1.5 if r == 0 else .7) for k in range(children)]
        best = [group[k] for k in np.argsort(-score(group, 1000 * r, 3))[:keep]]
    winner = best[score(best, 90_000, 12).argmax()]
    # The result comes from worlds not used for the choice, where all grazers are alike
    return winner, np.array(list(pool.map(food, [(winner, length, 95_000 + s) for s in range(worlds)])))


def main():
    begin, found = time.time(), []
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for length in map(int, sys.argv[1:] or [200]):
            for neurons in (False, True):
                p, y = tune(pool, length, neurons)
                found.append({"day length": length, "neurons": neurons, "p": p.tolist(), "food": y.tolist()})
                OUT.write_text(json.dumps(found, indent=1))
                logging.info("%-5d %-9s food %.0f ± %.0f   p %s   %.0f s", length, "neurons" if neurons else "reflexes",
                             y.mean(), y.std(ddof=1) / len(y)**.5, np.round(p, 2), time.time() - begin)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
