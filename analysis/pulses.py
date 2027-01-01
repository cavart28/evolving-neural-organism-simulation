"""Round M2: when food smells only now and then, does a cell that remembers beat the best reflexes?

python3 analysis/pulses.py   Tunes two hand-made grazers with equal effort in each world: reflexes only, and the same
reflexes plus one neuron that holds on to the smell. Both know left from right. No evolution involved."""
import json
import logging
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from ecosystem.arena import N_GRAZERS, N_HUNTERS, N_STEPS, contest, pick                                                       # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.genome import SENSORS, Genomes, empty, random_genomes                      # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

# (steps from one pulse to the next, share of the time it smells). 0 = always, the control
WORLDS = {"steady": (0, .3), "every 60": (60, .2), "every 120": (120, .2), "every 240": (240, .2)}
LEVEL, SIDE, CHANGE, ENERGY = (SENSORS.index(s) for s in ("food level", "food left-right", "food change", "own energy"))
OUT = Path("runs/exp_pulses/brains_pulses.json")
# thrust: rest, level, change, energy; turn: rest, level, side; neuron: from level, rest, itself, pace, to thrust, to turn
START = np.array([1.5, -.5, 0, 0, 0, 0, 2, 2, -1, .5, .05, 0, 0])
STEP = np.array([.5, .4, .3, .3, .2, .3, .5, .5, .4, .3, .6, .6, .5])


def brain(p, cfg):
    g = empty(1, cfg)
    g.active[:, 0] = True
    g.body[:] = (1.2, 0, 0, 0, 0, 0)
    g.acuity[:, [LEVEL, SIDE, CHANGE, ENERGY]] = 1
    g.w_out[:, 0, -1], g.w_out[:, 1, -1] = p[0], p[4]
    g.reflex[:, 0, [LEVEL, CHANGE, ENERGY]], g.reflex[:, 1, [LEVEL, SIDE]] = p[1:4], p[5:7]
    g.w_in[:, 0, LEVEL], g.w_in[:, 0, -1], g.w_rec[:, 0, 0], g.pace[:, 0] = p[7:11]
    g.w_out[:, :2, 0] = p[11:13]
    return g


def setting(world):
    cfg = EcoConfig(pulse_period=WORLDS[world][0], pulse_share=WORLDS[world][1])
    return cfg, random_genomes(np.random.default_rng(0), 40, cfg, True)


def race(job):
    """Several brains share one world, with the same number of cells each. Returns food and sugar per cell for each brain."""
    group, world, seed = job
    (cfg, hunters), rng = setting(world), np.random.default_rng(seed)
    parts, who = [brain(p, cfg) for p in group], np.arange(N_GRAZERS) % len(group)
    grazers = Genomes(**{k: np.concatenate([x.as_dict()[k] for x in parts])[who] for k in parts[0].as_dict()})
    w = World(cfg, 50_000 + seed, [grazers, pick(hunters, N_HUNTERS, rng, True, True)], reproduce=False)
    got, eat = np.zeros(N_GRAZERS), w.water.eat

    def count(pos, reach):
        cells = w.ranges[0][w.alive[w.ranges[0]]]       # nobody is born, so a slot keeps its brain
        particles, sugars = eat(pos, reach)
        got[cells] += particles * cfg.food_energy + sugars * cfg.sugar_energy
        return particles, sugars

    w.water.eat = count
    for _ in range(N_STEPS):
        w.step()
    return np.bincount(who, got) / np.bincount(who)


def food(job):
    p, world, seed = job
    cfg, hunters = setting(world)
    return contest((cfg, seed, brain(p, cfg), hunters, True, ((), ())))[0]


def vary(rng, p, remembers, size=1.):
    q = p + size * STEP * rng.normal(0, 1, 13) * (rng.random(13) < .6)
    q[10] = np.clip(p[10] * np.exp(size * STEP[10] * rng.normal()), .02, 1)
    if not remembers:
        q[11:] = 0
    return q


def tune(pool, world, remembers, rounds=6, children=42, keep=6):
    rng = np.random.default_rng(1)

    def score(group, first, n):
        """Every brain races in n worlds, each time against five others drawn at random."""
        jobs, total, times = [], np.zeros(len(group)), np.zeros(len(group))
        for _ in range(n):
            order = rng.permutation(len(group))
            jobs += [order[k:k + 6] for k in range(0, len(order), 6)]
        for members, y in zip(jobs, pool.map(race, [([group[k] for k in m], world, first + j) for j, m in enumerate(jobs)])):
            total[members] += y
            times[members] += 1
        return total / times

    best = [START]
    for r in range(rounds):
        group = best + [vary(rng, best[k % len(best)], remembers, 1.5 if r == 0 else .7) for k in range(children)]
        best = [group[k] for k in np.argsort(-score(group, 1000 * r, 4))[:keep]]
    winner = best[score(best, 90_000, 12).argmax()]
    # The result comes from worlds not used for the choice, where all grazers are alike
    return winner, np.array(list(pool.map(food, [(winner, world, 95_000 + s) for s in range(32)])))


def main():
    begin, found = time.time(), []
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for world in sys.argv[1:] or WORLDS:
            for remembers in (False, True):
                p, y = tune(pool, world, remembers)
                found.append({"world": world, "remembers": remembers, "p": p.tolist(), "food": y.tolist()})
                OUT.write_text(json.dumps(found, indent=1))
                logging.info("%-10s %-9s food %.0f ± %.0f   p %s   %.0f s", world, "memory" if remembers else "reflexes",
                             y.mean(), y.std(ddof=1) / len(y)**.5, np.round(p, 2), time.time() - begin)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
