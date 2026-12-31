"""Would evolution keep a clever brain if it had one?

Hand-made brains are put into a tenth of the grazers of an evolved population, in the bodies that
are there. Then the population lives on. If the descendants of the clever cells spread, the world
rewards the ability and evolution only failed to find it. If they vanish, the world does not
reward it, however well it does in a contest.
Run with: python3 -m ecosystem.implant   (about 60 minutes on 4 cores)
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
from .genome import LEARNING, MOTORS, PAIN, SENSORS, Genomes, empty
from .handmade import grazer
from .nose_replay import CELLS
from .world import World

log = logging.getLogger(__name__)
SHARE = 0.1             # of the grazers get the hand-made brain
MIND = ("w_in", "w_rec", "w_out", "reflex", "active", "pace", "acuity")
# condition -> (the simple brain, the clever brain, sometimes a third)
TESTS = {
    "no side senses": ("one nose, reflex", "one nose, memory"),
    "berry world": ("ignores berries", "learns berries"),
    "berry world, kept experience": ("ignores berries", "learns berries"),
    "shells": ("ignores shells", "opens shells"),
    "only berries, learns everything, head start, fair kills, no toxin eaters, quick swaps":
        ("born blank", "born blank, learns"),
    "learns everything": ("born knowing food", "born blank, learns", "born knowing food, learns"),
}


def berry_grazer(cfg: EcoConfig, learns: bool) -> Genomes:
    """Steers to food by reflex, and if it learns also to the scent that turned out well."""
    g = empty(1, cfg)
    g.active[:, 0] = True
    g.w_out[:, 0, -1], g.w_out[:, 1, -1] = 1.5, -0.1
    wires = {"food left-right": 2.0}
    if learns:
        wires |= {"berry A left-right": 0.7, "berry B left-right": 0.7, "learnt scent left-right": 2.5}
        g.body[:, [LEARNING, PAIN]] = 0.5, 1
    for sense, weight in wires.items():
        g.acuity[:, SENSORS.index(sense)] = 1
        g.reflex[:, 1, SENSORS.index(sense)] = weight
    return g


def value_grazer(cfg: EcoConfig, knows: bool, learns: bool) -> Genomes:
    """Steers to food because it was born that way, or to whatever turned out well, or both."""
    g = berry_grazer(cfg, learns=False)
    if not knows:
        g.reflex[:] = g.acuity[:] = 0
    if learns:
        g.body[:, [LEARNING, PAIN]] = 0.5, 1
        g.acuity[:, SENSORS.index("learnt scent left-right")] = 1
        g.reflex[:, 1, SENSORS.index("learnt scent left-right")] = 2.5
    return g


def shell_grazer(cfg: EcoConfig, opens: bool) -> Genomes:
    """Steers to food by reflex. If it opens shells, it also steers to them, stops and hammers."""
    g = berry_grazer(cfg, learns=False)
    if opens:
        for motor, sense, weight in (("turn", "shell left-right", 1.0), ("thrust", "shell touch", -2.0),
                                     ("strike", "shell touch", 3.0)):
            g.acuity[:, SENSORS.index(sense)] = 1
            g.reflex[:, MOTORS.index(motor), SENSORS.index(sense)] = weight
    return g


def brain(kind: str, cfg: EcoConfig) -> Genomes:
    if "nose" in kind:
        return grazer(CELLS["memory" if "memory" in kind else "reflex"], cfg)[[0]]
    if "shells" in kind:
        return shell_grazer(cfg, opens=kind.startswith("opens"))
    if kind.startswith("born"):
        return value_grazer(cfg, "knowing" in kind, "learns" in kind)
    return berry_grazer(cfg, learns=kind.startswith("learns"))


def implant(rng, natives: Genomes, new: Genomes) -> Genomes:
    """A copy in which some cells, marked by the handicap gene, have the new brain."""
    g = natives[np.arange(len(natives))]
    marked = rng.permutation(len(g)) < round(SHARE * len(g))
    for name in MIND:
        getattr(g, name)[marked] = getattr(new, name)[0]
    g.body[np.ix_(marked, [LEARNING, PAIN])] = new.body[0, [LEARNING, PAIN]]
    g.handicap[:] = marked
    return g


def follow(job) -> dict:
    """Share of the grazers that descend from implanted cells, every 500 steps."""
    condition, kind, seed, evolve_steps, steps, world_seed = job
    natives, hunters = _evolve((condition, seed, evolve_steps))
    # Without mixing, so that the mark stays with the brain
    cfg = replace(EcoConfig(), **CONDITIONS[condition], mixing=False)
    g = implant(np.random.default_rng(world_seed), natives, brain(kind, cfg))
    world, shares = World(cfg, 40_000 + world_seed, [g, hunters]), []
    for _ in range(steps):
        world.step()
        if world.t % 500 == 0:
            r = world.ranges[0]
            shares.append(round(float(world.genes.handicap[r[world.alive[r]]].mean()), 3))
    return {"condition": condition, "brain": kind, "seed": seed, "world": world_seed, "share": shares}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="runs/implant")
    p.add_argument("--conditions", nargs="+", choices=TESTS, default=list(TESTS))
    p.add_argument("--seeds", type=int, default=4)
    p.add_argument("--first-seed", type=int, default=251)
    p.add_argument("--evolve-steps", type=int, default=6000)
    p.add_argument("--steps", type=int, default=3000)
    p.add_argument("--worlds", type=int, default=2)
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()
    seeds, done = range(a.first_seed, a.first_seed + a.seeds), []
    tests = {c: TESTS[c] for c in a.conditions}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(a.workers) as pool:
        list(pool.map(_evolve, [(c, s, a.evolve_steps) for s in seeds for c in tests]))
        log.info("Evolved the native populations")
        jobs = [(c, kind, s, a.evolve_steps, a.steps, 100 * s + w)
                for s in seeds for w in range(a.worlds) for c, kinds in tests.items() for kind in kinds]
        for f in as_completed([pool.submit(follow, j) for j in jobs]):
            done.append(f.result())
            (out / "implant.json").write_text(json.dumps(done, indent=1))
    for c, kinds in tests.items():
        for kind in kinds:
            rows = [r for r in done if (r["condition"], r["brain"]) == (c, kind)]
            by_seed = [np.mean([r["share"] for r in rows if r["seed"] == s], 0) for s in seeds]
            log.info("%-29s %-17s share over time %s   at the end, per lineage %s", c, kind,
                     " ".join(f"{x:.2f}" for x in np.mean(by_seed, 0)),
                     " ".join(f"{x[-1]:.2f}" for x in by_seed))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
