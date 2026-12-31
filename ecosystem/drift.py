"""How much of evolution is luck in these worlds, and how much merit?

Half of the grazers of an evolved population get a mark that changes nothing at all. If families rise
and fall by merit and there are many of them, the share of marked cells stays near a half. If a few
families take over, it soon goes to 0 or 1. With --same-mark the same cells are marked in all worlds of
a lineage: if merit decides, the same half wins every time, and if luck decides, now one, now the other.
Run with: python3 -m ecosystem.drift   (about an hour on 4 cores)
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
QUICK = "only berries, learns everything, head start, fair kills, no toxin eaters, quick swaps"
GROWS = ("max_food", "sugar_growth", "food_growth", "n_lights", "n_toxin", "n_blooms", "max_grazers", "max_hunters",
         "min_grazers", "min_hunters", "n_berries", "berry_growth", "berry_patches", "n_warm", "n_reefs", "n_shells",
         "shell_growth")

EVEN = {"patch_radius": 80.0}       # as wide as half the world: berries grow everywhere
MILD = {"cold_drain": 0.0, "toxin_damage": 0.0, "burn_damage": 0.0}


def larger(cfg: EcoConfig) -> EcoConfig:
    """Four times the area with four times everything in it, at the same density."""
    return replace(cfg, size=2 * cfg.size, grid=2 * cfg.grid, **{k: 4 * getattr(cfg, k) for k in GROWS})


CHANGES = {
    "as it is": lambda cfg: cfg,
    "no hunters": lambda cfg: replace(cfg, bite_power=0.0, min_hunters=0),      # those there starve
    "slow swaps": lambda cfg: replace(cfg, berry_swap=1000.0),
    "no swaps": lambda cfg: replace(cfg, berry_swap=0.0),
    "larger": larger,
    # Suspects for what lets one family take over: food in patches, cold, toxin and glare
    "even berries": lambda cfg: replace(cfg, **EVEN),
    "mild water": lambda cfg: replace(cfg, **MILD),
    "even, mild": lambda cfg: replace(cfg, **EVEN, **MILD),
    "even, mild, no hunters, no swaps": lambda cfg: replace(
        cfg, **EVEN, **MILD, bite_power=0.0, min_hunters=0, berry_swap=0.0),
    "larger, even": lambda cfg: larger(replace(cfg, **EVEN)),
    "mixing": lambda cfg: replace(cfg, mixing=True),        # the mark follows the mother, genes may not
}


def follow_mark(job) -> dict:
    """Share of marked grazers and number of grazers every 100 steps."""
    condition, change, seed, evolve_steps, steps, world_seed, mark_seed = job
    cfg = CHANGES[change](replace(EcoConfig(), **CONDITIONS[condition], mixing=False))
    rng = np.random.default_rng(mark_seed)
    natives, hunters = _evolve((condition, seed, evolve_steps))
    times = 4 if change.startswith("larger") else 1
    g, h = (x[np.tile(np.arange(len(x)), times)] for x in (natives, hunters))
    g.handicap[:], h.handicap[:] = rng.permutation(len(g)) < len(g) / 2, False
    world, share, count = World(cfg, 80_000 + world_seed, [g, h]), [], []
    for _ in range(steps):
        world.step()
        if world.t % 100 == 0:
            alive = world.ranges[0][world.alive[world.ranges[0]]]
            share.append(round(float(world.genes.handicap[alive].mean()), 3))
            count.append(len(alive))
    return {"change": change, "seed": seed, "world": world_seed, "share": share, "grazers": count}


def takeover(share: np.ndarray) -> float:
    """0 while the marked half is still a half everywhere, 1 when all worlds are down to one half."""
    return float(np.mean((share - 0.5)**2) / 0.25)


def merit(share: np.ndarray) -> float:
    """The part of the takeover that is the same in different worlds [lineages, worlds] with the same cells."""
    x, n = (share - 0.5) / 0.5, share.shape[1]
    return float(np.mean((x.sum(1)**2 - (x**2).sum(1)) / (n * (n - 1))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="runs/drift")
    p.add_argument("--condition", default=QUICK)
    p.add_argument("--changes", nargs="+", choices=CHANGES, default=list(CHANGES))
    p.add_argument("--seeds", type=int, default=8)
    p.add_argument("--first-seed", type=int, default=281)
    p.add_argument("--evolve-steps", type=int, default=30000)
    p.add_argument("--steps", type=int, default=2000)
    p.add_argument("--worlds", type=int, default=2)
    p.add_argument("--same-mark", action="store_true", help="mark the same cells in all worlds of a lineage")
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()
    out, done = Path(a.out), []
    out.mkdir(parents=True, exist_ok=True)
    seeds = range(a.first_seed, a.first_seed + a.seeds)
    with ProcessPoolExecutor(a.workers) as pool:
        list(pool.map(_evolve, [(a.condition, s, a.evolve_steps) for s in seeds]))
        log.info("Evolved the populations")
        jobs = [(a.condition, c, s, a.evolve_steps, a.steps, 100 * s + w, 100 * s + w * (not a.same_mark))
                for c in a.changes for s in seeds for w in range(a.worlds)]
        for f in as_completed([pool.submit(follow_mark, j) for j in jobs]):
            done.append(f.result())
            (out / "drift.json").write_text(json.dumps(done))
    for c in a.changes:
        rows = sorted((r for r in done if r["change"] == c), key=lambda r: r["world"])
        share, count = (np.array([r[k] for r in rows], float) for k in ("share", "grazers"))
        log.info("%-32s takeover every 500 steps %s   down to one half (>90 %%) in %d of %d worlds   grazers %.0f, least %.0f",
                 c, " ".join(f"{takeover(share[:, t]):.2f}" for t in range(4, share.shape[1], 5)),
                 (abs(share[:, -1] - 0.5) > 0.4).sum(), len(rows), count.mean(), count.min(1).mean())
        if a.same_mark and a.worlds > 1:
            log.info("            of that merit         %s", " ".join(
                f"{merit(share[:, t].reshape(len(seeds), a.worlds)):.2f}" for t in range(4, share.shape[1], 5)))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
