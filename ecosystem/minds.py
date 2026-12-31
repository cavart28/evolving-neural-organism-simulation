"""Which mind wins in a living world: one that learns, or one born with a taste?

Four hand-made minds start as a quarter of the grazers each, in the bodies of evolved cells: one that
learns what is good, one born loving berry A, one born loving berry B, and one that loves both. They eat,
divide and are hunted in the large world, where luck is smaller. Without mutation the best mind wins. With
mutation it also matters how easily a mind breaks.
Run with: python3 -m ecosystem.minds   (about an hour on 4 cores)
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
from .experiment import CONDITIONS, QUICK, _evolve
from .genome import LEARNING, MOTORS, SENSORS, Genomes
from .implant import MIND, value_grazer
from .world import World

log = logging.getLogger(__name__)
MINDS = ("learns", "loves A", "loves B", "loves both")
TURN, LEARNT = MOTORS.index("turn"), SENSORS.index("learnt scent left-right")
FROZEN = dict(mutation_rate=0.0, neuron_change=0.0, wire_change=0.0, pace_sd=0.0, sense_gain=0.0, sense_sd=0.0,
              body_sd=0.0, enzyme_gain=0.0, enzyme_sd=0.0)
ALONE = dict(bite_power=0.0, min_hunters=0)
SETTINGS = {
    "no mutation": FROZEN,
    "no mutation, no hunters": FROZEN | ALONE,
    "no mutation, slow swaps": FROZEN | {"berry_swap": 1000.0},
    "mutation": {},
    "gentle mutation": {"wire_change": 0.1},    # one wire in ten divisions is cut, not one in each
}


class Rivals(World):
    """A world in which the handicap gene is a number: the mind a cell descends from."""
    def _lack(self, i, ability):
        return np.zeros(len(i), bool)


def mind(kind: str, cfg: EcoConfig) -> Genomes:
    g = value_grazer(cfg, knows=False, learns=kind == "learns")
    for berry in {"loves A": "A", "loves B": "B", "loves both": "AB"}.get(kind, ""):
        sense = SENSORS.index(f"berry {berry} left-right")
        g.acuity[:, sense], g.reflex[:, TURN, sense] = 1, 2.5
    return g


def settle(rng, natives: Genomes, cfg: EcoConfig, n: int) -> Genomes:
    """n native bodies, each with one of the minds, in equal numbers."""
    g = natives[rng.choice(len(natives), n)]
    kind = rng.permutation(n) % len(MINDS)
    for k, name in enumerate(MINDS):
        new = mind(name, cfg)
        for part in MIND:
            getattr(g, part)[kind == k] = getattr(new, part)[0]
        g.body[kind == k, LEARNING:LEARNING + 2] = new.body[0, LEARNING:LEARNING + 2]    # learning and pain
    return replace(g, handicap=kind)


def rival_minds(job) -> dict:
    """Share of the descendants of each mind every 100 steps, and what is left of learning."""
    setting, seed, evolve_steps, steps, world_seed, n = job
    natives, hunters = _evolve((QUICK, seed, evolve_steps))
    cfg = replace(EcoConfig(), **{**CONDITIONS[QUICK + ", large"], "mixing": False, **SETTINGS[setting]})
    g = settle(np.random.default_rng(world_seed), natives, cfg, n)
    h = hunters[np.tile(np.arange(len(hunters)), 4)]
    world = Rivals(cfg, 85_000 + world_seed, [g, replace(h, handicap=np.zeros(len(h), bool))])
    world.genes.handicap = np.zeros(len(world.alive), int)
    world.genes.handicap[:n] = g.handicap       # founders fill the first places in order
    shares, count = [], []
    for _ in range(steps):
        world.step()
        if world.t % 100 == 0:
            alive = world.ranges[0][world.alive[world.ranges[0]]]
            kinds = np.bincount(world.genes.handicap[alive], minlength=len(MINDS))
            shares.append([round(float(x), 3) for x in kinds / max(len(alive), 1)])
            count.append(len(alive))
    learners = alive[world.genes.handicap[alive] == 0]
    now = world.genes[learners]
    return {"setting": setting, "seed": seed, "world": world_seed, "share": shares, "grazers": count,
            "learning gene": float(now.body[:, LEARNING].mean()) if len(now) else None,
            "learnt reflex": float((now.reflex[:, TURN, LEARNT] * now.acuity[:, LEARNT]).mean()) if len(now) else None}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="runs/minds")
    p.add_argument("--settings", nargs="+", choices=SETTINGS, default=list(SETTINGS))
    p.add_argument("--seeds", type=int, default=8)
    p.add_argument("--first-seed", type=int, default=281)
    p.add_argument("--evolve-steps", type=int, default=30000)
    p.add_argument("--steps", type=int, default=2000)
    p.add_argument("--worlds", type=int, default=2)
    p.add_argument("--grazers", type=int, default=800)
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()
    out, done = Path(a.out), []
    out.mkdir(parents=True, exist_ok=True)
    seeds = range(a.first_seed, a.first_seed + a.seeds)
    with ProcessPoolExecutor(a.workers) as pool:
        list(pool.map(_evolve, [(QUICK, s, a.evolve_steps) for s in seeds]))
        jobs = [(x, s, a.evolve_steps, a.steps, 100 * s + w, a.grazers)
                for x in a.settings for s in seeds for w in range(a.worlds)]
        for f in as_completed([pool.submit(rival_minds, j) for j in jobs]):
            done.append(f.result())
            (out / "minds.json").write_text(json.dumps(done))
    for x in a.settings:
        rows = [r for r in done if r["setting"] == x]
        share = np.array([r["share"] for r in rows])        # [world, time, mind]
        log.info("%s: %d worlds, %.0f grazers", x, len(rows), np.mean([r["grazers"] for r in rows]))
        for k, name in enumerate(MINDS):
            log.info("    %-11s share every 500 steps %s   more than half at the end in %d", name,
                     " ".join(f"{v:.2f}" for v in share[:, 4::5, k].mean(0)), (share[:, -1, k] > 0.5).sum())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
