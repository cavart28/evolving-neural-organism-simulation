"""Why does learning hurt, and which version of it helps?

Brains evolve without learning. Then every cell gets the same learning gene, half of them
have learning blocked, and both halves compete in one world. Each variant changes the rule.
"""
import argparse
import json
import logging
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from .config import EcoConfig
from .experiment import _evolve
from .genome import LEARNING
from .world import SPECIES, World

log = logging.getLogger("ecosystem")
# name: (learning gene, changed settings)
VARIANTS = {
    "as it is": (0.2, {}),
    "negative gene": (-0.2, {}),
    "variation only": (0.2, {"learning_step": 0.0}),
    "small variation": (0.2, {"exploration": 0.1, "learning_step": 3.0}),
    "long trace": (0.2, {"trace_decay": 0.98, "learning_step": 0.3}),
    "small, long": (0.2, {"exploration": 0.1, "trace_decay": 0.98}),
    "gentle": (0.05, {}),
}


def _compete(job) -> list:
    name, seed, founders, steps = job
    gene, changes = VARIANTS[name]
    rng, mixed = np.random.default_rng(seed), []
    for g in founders:
        body = g.body.copy()
        body[:, LEARNING] = gene
        mixed.append(replace(g, body=body, handicap=rng.permutation(len(g)) < len(g) / 2))
    world = World(replace(EcoConfig(), **changes), 70_000 + seed, mixed, handicap="learning")
    for _ in range(steps):
        world.step()
    return [float(1 - world.genes.handicap[r[world.alive[r]]].mean()) for r in world.ranges]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="runs/exp3")
    p.add_argument("--variants", nargs="+", choices=VARIANTS, default=list(VARIANTS))
    p.add_argument("--seeds", type=int, default=6)
    p.add_argument("--first-seed", type=int, default=21)
    p.add_argument("--steps", type=int, default=6000)
    p.add_argument("--test-steps", type=int, default=1200)
    p.add_argument("--worlds", type=int, default=4)
    p.add_argument("--workers", type=int, default=4)
    args = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    seeds = range(args.first_seed, args.first_seed + args.seeds)
    with ProcessPoolExecutor(args.workers) as pool:
        lineages = list(pool.map(_evolve, [("no learning", s, args.steps) for s in seeds]))
        jobs = [(v, 1000 * k + w, lineages[k], args.test_steps) for v in args.variants
                for k in range(args.seeds) for w in range(args.worlds)]
        shares = np.array(list(pool.map(_compete, jobs)))
    table = shares.reshape(len(args.variants), args.seeds, args.worlds, 2).mean(2)
    out = {}
    for v, rows in zip(args.variants, table):
        out[v] = {s: [round(float(x), 3) for x in rows[:, k]] for k, s in enumerate(SPECIES)}
        for k, s in enumerate(SPECIES):
            x = rows[:, k]
            log.info("%-16s %-7s share %.2f ±%.2f   lineages %s", v, s, x.mean(),
                     x.std(ddof=1) / np.sqrt(len(x)), " ".join(f"{y:.2f}" for y in x))
    path = Path(args.out)
    path.mkdir(parents=True, exist_ok=True)
    (path / "selection_learning.json").write_text(json.dumps(
        {**vars(args), "share_with_learning": out}, indent=1))


if __name__ == "__main__":
    main()
