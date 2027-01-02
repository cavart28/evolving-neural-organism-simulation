"""After round M22: do mutations wear knowledge out faster than selection can mend it?   python3 analysis/wear.py [hunters | calm]

Without an argument: copies of hand-made brains that know two or four berries go through 1 to 30 divisions with mutations and no selection,
and then eat in round M20's world. With `hunters`: the races of scarcity.py at a quarter of the growth, with fewer hunters added by the guard,
and how long grazers live and what kills them. With `calm`: no toxin and no sunburn, which cells have no senses for here. Gain per 1,000 steps times generation time is what selection can mend per generation."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

ARGS, sys.argv = sys.argv, sys.argv[:1]
sys.path[:0] = [str(Path(__file__).parent.parent), str(Path(__file__).parent)]
import scarcity as sc                                                                     # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS                                               # noqa: E402
from ecosystem.genome import mutate, random_genomes                                        # noqa: E402
from ecosystem.world import CAUSES                                                        # noqa: E402
import four_berries as fb                                                                 # noqa: E402

sys.argv = ARGS
r, OUT, HUNTERS, CALM = sc.r, Path("runs/exp_wear_out"), ARGS[1:] == ["hunters"], ARGS[1:] == ["calm"]
SIZES = ("mutation_rate", "neuron_change", "wire_change", "pace_sd", "body_sd", "sense_gain", "sense_sd", "enzyme_gain", "enzyme_sd")
GUARD = {f"at least {k} hunters": sc.BASE | {"berry_growth": sc.BASE["berry_growth"] / 4, "min_hunters": k, "start_hunters": 2 * k} for k in (40, 10, 2)}
if CALM:
    GUARD = {f"calm, growth 1/{k}, harm {h}": sc.WORLDS[f"growth 1/{k}, harm {h}"] | {"min_hunters": 10, "start_hunters": 20, "toxin_damage": 0.0, "burn_damage": 0.0}
             for k, h in ((4, 1), (8, 1), (8, 5))}
r.WORLDS |= GUARD


def worn(job):
    brain, share, divisions = job
    cfg = replace(EcoConfig(), **CONDITIONS["four berries"])
    gentle, rng = replace(cfg, **{k: getattr(cfg, k) * share for k in SIZES}), np.random.default_rng(7)
    g = r.stairs.STEPS[brain](cfg)
    g = g[np.arange(400) % len(g)]
    for _ in range(divisions):
        g = mutate(rng, g, gentle)
    return fb.rates(g, random_genomes(rng, 80, cfg, True), cfg, 6)


def race(job):
    gain = sc.race(job)[0]
    w = sc.Watched.last
    dead = {k: w.tally[f"grazer_{k}"] for k in CAUSES}
    return gain, w.tally["grazer_lifespan"] / max(sum(dead.values()), 1), dead, w.tally["grazer_steps"] / r.STEPS


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        if HUNTERS or CALM:
            groups = [(w, *p) for w in GUARD for p in sc.PAIRS]
            got, rows = list(pool.map(race, [(*g, s) for g in groups for s in range(8)])), []
            for k, group in enumerate(groups):
                part = got[8 * k:8 * k + 8]
                x, life = np.array([p[0] for p in part]), float(np.mean([p[1] for p in part]))
                dead = {c: sum(p[2][c] for p in part) for c in part[0][2]}
                rows.append({"world": group[0], "brain": group[1], "against": group[2], "gain": x.tolist(), "lifespan": life, "deaths": dead, "grazers": float(np.mean([p[3] for p in part]))})
                total = max(sum(dead.values()), 1)
                logging.info("%-22s %-27s against %-22s %+.2f ± %.2f ahead %d/8  lifespan %.0f  grazers %.0f  %s", *group, x.mean(), x.std(ddof=1) / 8**.5, (x > 0).sum(), life, rows[-1]["grazers"],
                             {c: f"{v / total:.0%}" for c, v in dead.items()})
        else:
            jobs, rows = [(b, s, n) for b in (sc.TWO, sc.FOUR) for s in (1, .25, .1) for n in (0, 1, 3, 10, 30)], []
            for job, x in zip(jobs, pool.map(worn, jobs)):
                rows.append({"brain": job[0], "share of mutations": job[1], "divisions": job[2], **x})
                logging.info("%-27s mutations x %-4s after %2d divisions  %s", *job, "  ".join(f"{k} {a:.0f}:{b:.0f}" for k, (a, b) in x.items()))
    (OUT / ("hunters.json" if HUNTERS else "calm.json" if CALM else "wear.json")).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
