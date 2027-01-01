"""Round 61: do chasing hunters take over when a few are released among evolved ones? Needs the populations of reach.py.
PYTHONPATH=. python3 analysis/release.py folder out.json [steps]"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields, replace
from pathlib import Path

import numpy as np

from chaser import FELT, TURN, handmade
from ecosystem.genome import Genomes
from ecosystem.world import SPECIES, World
from own_ground import join
from reach import SEEDS, WORLDS, settings

log = logging.getLogger(__name__)
# chaser: the hand-made brain. grafted: the evolved brain with only the turn towards prey added. same: unchanged, to show luck.
# A child loses about one connection, which would be the only one of a chaser. So chasers are copied a hundred times as
# carefully (the gene `care`), and "careful" shows what that alone is worth to evolved hunters.
KINDS, SHARE, EVERY = ("same", "careful", "grafted", "chaser"), 0.2, 500


def newcomers(hunters: Genomes, kind: str) -> Genomes:
    if kind in ("careful", "chaser"):
        hunters.care[:] = 0.01
    if kind == "chaser":
        hunters = handmade(hunters, "chaser")
        hunters.active[:, 0] = True         # an idle neuron, since division needs one to copy
    if kind == "grafted":
        hunters.reflex[:, TURN, FELT], hunters.acuity[:, FELT] = 2, 1
    return hunters


def release(job) -> dict:
    """The share of newcomers' descendants among the hunters every 500 steps, and how the world fares."""
    name, seed, kind, folder, steps = job
    rng = np.random.default_rng(seed)
    with np.load(folder / f"{name}_{seed}.npz") as f:
        grazers, hunters = (Genomes(**{x.name: f[f"{s}/{x.name}"] for x in fields(Genomes)}) for s in SPECIES)
    hunters = hunters[rng.choice(len(hunters), 100)]
    new = np.arange(len(hunters)) < SHARE * len(hunters)
    both = join([newcomers(hunters[new], kind), hunters[~new]])
    both.handicap[:] = new
    # Without mixing of genes the label stays with the descendants. Nothing is lacking: the label has no effect.
    # Rescued hunters are copies of living ones, so they do not change the shares on average
    world = World(replace(settings(name), mixing=False), 70_000 + seed, [grazers, both])
    rows = []
    while world.t < steps:
        world.step()
        if world.t % EVERY == 0:
            live = world.ranges[1][world.alive[world.ranges[1]]]
            row = world.summary()
            rows.append({"t": world.t, "share": float(world.genes.handicap[live].mean())} |
                        {k: int(row[k]) for k in ("hunters", "grazers", "hunter_births", "hunter_rescued")})
    return {"world": name, "seed": seed, "kind": kind, "rows": rows}


def main(folder: Path, out: Path, steps: int = 3000) -> None:
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(release, [(n, s, k, folder, steps) for n in WORLDS for s in SEEDS for k in KINDS]))
    out.write_text(json.dumps(found))
    for name in WORLDS:
        for kind in KINDS:
            shares = np.array([[r["share"] for r in f["rows"]] for f in found if (f["world"], f["kind"]) == (name, kind)])
            last = [f["rows"][-1] for f in found if (f["world"], f["kind"]) == (name, kind)]
            log.info("%-8s %-8s share %s   at the end %s, hunters %s, grazers %s", name, kind, shares.mean(0).round(2).tolist(),
                     shares[:, -1].round(2).tolist(), [r["hunters"] for r in last], [r["grazers"] for r in last])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main(Path(sys.argv[1]), Path(sys.argv[2]), *map(int, sys.argv[3:]))
