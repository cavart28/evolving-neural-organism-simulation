"""After round M18: which brain wins when cells are born and die?   python3 analysis/rivals.py [cold-places | four-berries | rare-berries]

The contest used elsewhere counts food in 600 steps without births or deaths. Here two kinds of grazers share a world, half each,
and breed without mutations. The winner is who has more descendants: log of the odds, gained per 1,000 steps."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

ARGS, sys.argv = sys.argv, [sys.argv[0], "short-winters"]                                # stairs.py then has the brains we need
sys.path.insert(0, str(Path(__file__).parent.parent))
import stairs                                                                             # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS, rarer                                               # noqa: E402
from ecosystem.genome import MIXING, SENSORS, Genomes, random_genomes                              # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

sys.argv = ARGS                          # the worker processes get these too
PLACES, FOUR, RARE = (ARGS[1:] == [x] for x in ("cold-places", "four-berries", "rare-berries"))
OUT, STEPS, N_WORLDS = Path("runs/exp_cold_places" if PLACES else "runs/exp_four_berries" if FOUR else "runs/exp_rare_berries" if RARE else "runs/exp_short_winters") / "rivals.json", 2000, 16
FIXED = dict.fromkeys(("mutation_rate", "neuron_change", "wire_change", "pace_sd", "body_sd", "sense_gain", "sense_sd", "enzyme_gain",
                       "enzyme_sd", "care_sd"), 0.0)
WORLDS = {"always warm": CONDITIONS["short winters"] | {"cold_share": 0.0}, "short winters": CONDITIONS["short winters"],
          "half cold": CONDITIONS["seasons"]}
if PLACES:
    WORLDS = {"a quarter cold": CONDITIONS["cold places"], "half cold": CONDITIONS["cold places"] | {"cold_share": 0.5}}


def nose(**gates):
    """A neuron for each berry that leads towards it, through a gate: from light, from warmth, always."""
    def build(cfg):
        g = stairs.seasonal(*[(0, 0, 0, 0)] * max(len(gates), 2))(cfg)
        g.w_in[:] = 0
        for k, (berry, gate) in enumerate(gates.items()):
            smell = SENSORS.index({"a": "berry A", "b": "berry B", "c": "food", "d": "sugar"}[berry] + " left-right")
            g.acuity[:, smell], g.w_in[:, k, smell], g.gate[:, k, [stairs.LIGHT, stairs.WARMTH, -1]] = 1, 1, gate
        return g
    return build


AGAINST = "follows both"
if FOUR or RARE:                # each step is one neuron, or one or two gate connections
    OPEN, DAY, NIGHT, WARM, COLD = (0, 0, 0), (.5, 0, -1), (-.5, 0, 0), (0, .5, -1), (0, -.5, 0)
    WORLDS, AGAINST = {"four berries": CONDITIONS["four berries"]}, "A by day, B at night"
    stairs.STEPS = {AGAINST: nose(a=DAY, b=NIGHT), "follows A and B": nose(a=OPEN, b=OPEN), "follows all four": nose(a=OPEN, b=OPEN, c=OPEN, d=OPEN),
                    "and C always": nose(a=DAY, b=NIGHT, c=OPEN), "and C in the warmth": nose(a=DAY, b=NIGHT, c=WARM),
                    "and C and D always": nose(a=DAY, b=NIGHT, c=OPEN, d=OPEN), "and C in the warmth, D always": nose(a=DAY, b=NIGHT, c=WARM, d=OPEN),
                    "all four at the right time": nose(a=DAY, b=NIGHT, c=WARM, d=COLD)}

def blind(cfg):
    """Swims as fast, and pays for no senses."""
    g = nose()(cfg)
    g.acuity[:] = 0
    return g


if RARE:
    N_WORLDS, WORLDS = 8, {f"{k} times rarer": rarer("four berries", k) for k in (1, 2, 4)}
    stairs.STEPS = {k: stairs.STEPS[k] for k in (AGAINST, "and C in the warmth", "all four at the right time")} | {"swims blindly": blind}


def race(job):
    """How much the odds of `mine` against `yours` change, as a logarithm, per 1,000 steps."""
    world, mine, yours, seed = job
    cfg = replace(EcoConfig(), **WORLDS[world] | FIXED)
    parts = [stairs.STEPS[x](cfg).as_dict() for x in (mine, yours)]
    who = np.arange(cfg.start_grazers) % 2
    g = Genomes(**{k: np.concatenate([x[k] for x in parts])[who] for k in parts[0]})
    g.body[:, MIXING], g.care[:] = 0, 1 + who           # care, passed on unchanged, does nothing here: it marks the two kinds
    w = World(cfg, 70_000 + seed, [g, random_genomes(np.random.default_rng(seed), cfg.start_hunters, cfg, True)])
    counts = []
    for t in range(STEPS):
        w.step()
        if (t + 1) % 100 == 0:
            r = w.ranges[0][w.alive[w.ranges[0]]]
            counts.append([int((w.genes.care[r] == 1).sum()), int((w.genes.care[r] == 2).sum())])
    a, b = counts[-1]
    return float(np.log((a + .5) / (b + .5)) * 1000 / STEPS), counts


def main():
    names = [n for n in stairs.STEPS if n != AGAINST]
    jobs = [(w, n, AGAINST, s) for w in WORLDS for n in names for s in range(N_WORLDS)]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        got = list(pool.map(race, jobs))
    rows = []
    for k in range(0, len(jobs), N_WORLDS):
        x = np.array([r[0] for r in got[k:k + N_WORLDS]])
        rows.append({"world": jobs[k][0], "brain": jobs[k][1], "against": jobs[k][2], "gain": x.tolist(), "counts": [r[1] for r in got[k:k + N_WORLDS]]})
        logging.info("%-14s %-36s %+.2f ± %.2f, ahead in %d of %d", *jobs[k][:2], x.mean(), x.std(ddof=1) / len(x)**.5, (x > 0).sum(), len(x))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rows))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
