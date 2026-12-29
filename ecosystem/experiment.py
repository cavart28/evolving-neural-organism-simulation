"""Does each feature matter? One world with everything, and controls lacking one feature.

Every condition is evolved from several seeds. The final brains are then tested with one
ability removed at a time, in their own kind of world and with equal bodies.
"""
import logging
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace

import numpy as np

from .arena import contest
from .config import EcoConfig
from .genome import LEARNING, SENSORS, Genomes
from .world import World

log = logging.getLogger("ecosystem")
CONDITIONS = {
    "everything": {},
    "public walls": {"family_nests": False},
    "inert walls": {"structure_effect": 0.0},
    "steady scent": {"pulse_period": 0},
    "mute": {"signals": False},
    "no learning": {"learning": False},
}
CALLS = [k for k, name in enumerate(SENSORS) if "call" in name]


def without(g: Genomes, what: str) -> Genomes:
    """The same genomes with one ability removed."""
    if what == "memory":
        return replace(g, w_rec=np.zeros_like(g.w_rec))
    if what == "learning":
        body = g.body.copy()
        body[:, LEARNING] = 0
        return replace(g, body=body)
    raise ValueError(what)


def _abilities(cfg, g, h, n_worlds) -> dict:
    """Food per grazer and kills per hunter with each ability removed from one species."""
    tests = {
        "intact": (g, h, ((), ())),
        "grazers without memory": (without(g, "memory"), h, ((), ())),
        "hunters without memory": (g, without(h, "memory"), ((), ())),
        "grazers without learning": (without(g, "learning"), h, ((), ())),
        "hunters without learning": (g, without(h, "learning"), ((), ())),
        "grazers deaf": (g, h, (CALLS, ())),
        "hunters deaf": (g, h, ((), CALLS)),
    }
    out = {}
    for name, (a, b, blocked) in tests.items():
        food, eaten, kills = np.mean([contest((cfg, s, a, b, True, blocked))
                                      for s in range(n_worlds)], 0)
        out[name] = {"food": float(food), "eaten": float(eaten), "kills": float(kills)}
    return out


def _run(job) -> dict:
    condition, seed, steps, n_worlds = job
    cfg = replace(EcoConfig(), **CONDITIONS[condition])
    world, rows = World(cfg, seed), []
    while world.t < steps:
        world.step()
        if world.t % 1000 == 0:
            rows.append(world.summary())
    late = rows[len(rows) // 2:]
    g, h = (world.genes[r[world.alive[r]]] for r in world.ranges)
    return {"condition": condition, "seed": seed,
            "late": {k: float(np.mean([r[k] for r in late])) for k in late[0]},
            "abilities": _abilities(cfg, g, h, n_worlds)}


def experiment(conditions, seeds, steps, n_worlds, workers) -> list:
    jobs = [(c, s, steps, n_worlds) for s in seeds for c in conditions]
    done = []
    with ProcessPoolExecutor(workers) as pool:
        for f in as_completed([pool.submit(_run, j) for j in jobs]):
            done.append(f.result())
            log.info("%d of %d: %s, seed %d", len(done), len(jobs), done[-1]["condition"],
                     done[-1]["seed"])
    return sorted(done, key=lambda r: (conditions.index(r["condition"]), r["seed"]))
