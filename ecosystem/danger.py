"""When does learning pay? By default: does it pay less when hunters bite harder?

Populations evolve with a head start for learning. Then half of their grazers lose the learning gene
and both halves live on together, in worlds that differ only in one setting: how strong the bites
are, or any other number in config.py.
Run with: python3 -m ecosystem.danger   (about 45 minutes on 4 cores)
      or: python3 -m ecosystem.danger --setting berry_swap --values 250 1000 4000
"""
import argparse
import json
import logging
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

import numpy as np

from .config import EcoConfig
from .experiment import CONDITIONS, _evolve
from .world import World

log = logging.getLogger(__name__)
CONDITION = "berry world, learns everything, head start"


def compete(job) -> dict:
    """Share of grazers that can learn after some generations, starting from a half. With `swap`
    the other half loses the gene, so luck in the halves cancels out."""
    seed, evolve_steps, steps, setting, value, world_seed, swap = job
    natives, hunters = _evolve((CONDITION, seed, evolve_steps))
    half = np.random.default_rng(world_seed).permutation(len(natives)) < len(natives) / 2
    # Without mixing, so that the mark stays with the brain
    cfg = replace(EcoConfig(), **{**CONDITIONS[CONDITION], "mixing": False, setting: value})
    founders = [replace(natives, handicap=half ^ swap),
                replace(hunters, handicap=np.zeros(len(hunters), bool))]
    world = World(cfg, 60_000 + world_seed, founders, handicap="learning")
    for _ in range(steps):
        world.step()
    alive = world.ranges[0][world.alive[world.ranges[0]]]
    row = world.summary()
    return {"seed": seed, "setting": setting, "value": value, "world": world_seed, "swap": swap,
            "share": float(1 - world.genes.handicap[alive].mean()),
            "lifespan": row["grazer_lifespan"], "eaten": row["grazer_eaten"], "grazers": len(alive)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="runs/danger")
    p.add_argument("--setting", default="bite_power", help="the number in config.py that differs between worlds")
    p.add_argument("--values", type=float, nargs="+", default=[0, 2, 6, 12])
    p.add_argument("--seeds", type=int, default=8)
    p.add_argument("--first-seed", type=int, default=291)
    p.add_argument("--evolve-steps", type=int, default=6000)
    p.add_argument("--steps", type=int, default=1500)
    p.add_argument("--worlds", type=int, default=2)
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()
    seeds, done, out = range(a.first_seed, a.first_seed + a.seeds), [], Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(a.workers) as pool:
        list(pool.map(_evolve, [(CONDITION, s, a.evolve_steps) for s in seeds]))
        log.info("Evolved the populations")
        jobs = [(s, a.evolve_steps, a.steps, a.setting, value, 100 * s + w, swap)
                for s in seeds for w in range(a.worlds) for value in a.values for swap in (False, True)]
        for f in as_completed([pool.submit(compete, j) for j in jobs]):
            done.append(f.result())
            (out / "danger.json").write_text(json.dumps(done, indent=1))
    for value in a.values:
        rows = [r for r in done if r["value"] == value]
        share = np.array([np.mean([r["share"] for r in rows if r["seed"] == s]) for s in seeds])
        log.info("%s %-5g share of learners %.2f ±%.2f   per lineage %s   lifespan %.0f, eaten %.0f",
                 a.setting, value, share.mean(), share.std(ddof=1) / len(share) ** 0.5,
                 " ".join(f"{x:.2f}" for x in share),
                 *(np.mean([r[k] for r in rows]) for k in ("lifespan", "eaten")))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
