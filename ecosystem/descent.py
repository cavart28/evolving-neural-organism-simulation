"""Is losing the ability to learn progress or decay?

The grazers of one lineage meet their own ancestors: half of a world is filled with each, and both live
on together. If the descendants win although they hardly learn any more, something better has taken the
place of learning. If the ancestors win, a useful ability has decayed.
Run with: python3 -m ecosystem.descent   (about an hour on 4 cores)
"""
import argparse
import json
import logging
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import fields, replace
from pathlib import Path

import numpy as np

from .config import EcoConfig
from .danger import CONDITION, compete
from .experiment import CONDITIONS, _evolve
from .genome import Genomes
from .world import World

log = logging.getLogger(__name__)


def meet_ancestors(job) -> dict:
    """Share of grazers that stem from the later population, starting from a half."""
    seed, early, late, hunters_from, steps, world_seed = job
    then, now = (_evolve((CONDITION, seed, moment))[0] for moment in (early, late))
    hunters = _evolve((CONDITION, seed, hunters_from))[1]
    cfg = replace(EcoConfig(), **{**CONDITIONS[CONDITION], "mixing": False})
    rng = np.random.default_rng(world_seed)
    n = min(len(then), len(now), cfg.start_grazers // 2)
    halves = [g[rng.permutation(len(g))[:n]] for g in (then, now)]
    both = Genomes(*(np.concatenate([getattr(g, f.name) for g in halves]) for f in fields(Genomes)))
    both.handicap[:] = np.arange(2 * n) >= n        # used only as a label here
    world = World(cfg, 70_000 + world_seed, [both, replace(hunters, handicap=np.zeros(len(hunters), bool))])
    for _ in range(steps):
        world.step()
    r = world.ranges[0]
    return {"test": "descendants", "seed": seed, "hunters": hunters_from, "world": world_seed,
            "share": float(world.genes.handicap[r[world.alive[r]]].mean())}


def learners(job) -> dict:
    """Share of cells that can learn, starting from a half, within the population of one moment."""
    seed, moment, steps, world_seed, swap = job
    row = compete((seed, moment, steps, "bite_power", EcoConfig().bite_power, world_seed, swap))
    return {"test": "learners", "moment": moment, **row}


def _report(rows, seeds, label):
    share = np.array([np.mean([r["share"] for r in rows if r["seed"] == s]) for s in seeds])
    log.info("%-42s %.2f ±%.2f   per lineage %s", label, share.mean(), share.std(ddof=1) / len(share) ** 0.5,
             " ".join(f"{x:.2f}" for x in share))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="runs/descent")
    p.add_argument("--seeds", type=int, default=8)
    p.add_argument("--first-seed", type=int, default=291)
    p.add_argument("--early", type=int, default=6000)
    p.add_argument("--late", type=int, default=30000)
    p.add_argument("--steps", type=int, default=1500)
    p.add_argument("--worlds", type=int, default=3)
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()
    seeds, done, out = range(a.first_seed, a.first_seed + a.seeds), [], Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    moments, worlds = (a.early, a.late), range(a.worlds)
    with ProcessPoolExecutor(a.workers) as pool:
        list(pool.map(_evolve, [(CONDITION, s, m) for m in moments[::-1] for s in seeds]))
        log.info("Evolved the populations")
        jobs = [pool.submit(meet_ancestors, (s, *moments, m, a.steps, 100 * s + w))
                for s in seeds for w in worlds for m in moments]
        jobs += [pool.submit(learners, (s, m, a.steps, 100 * s + w, swap))
                 for s in seeds for w in worlds[:2] for m in moments for swap in (False, True)]
        for f in as_completed(jobs):
            done.append(f.result())
            (out / "descent.json").write_text(json.dumps(done, indent=1))
    for m in moments:
        _report([r for r in done if r["test"] == "learners" and r["moment"] == m], seeds,
                f"share of learners after {m} steps")
    for m in moments:
        _report([r for r in done if r["test"] == "descendants" and r["hunters"] == m], seeds,
                f"share of descendants, hunters of step {m}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
