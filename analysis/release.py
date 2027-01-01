"""Round 61: do chasing hunters take over when a few are released among evolved ones? Needs the populations of reach.py.
Round 62: the same when hunters have a gut, so that nobody can turn one crowd of prey into ten children at once.
PYTHONPATH=. python3 analysis/release.py folder out.json [steps] [gut] [kind,kind,..]"""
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
FAMILY = 1_000_000                  # added to the generation of the founders, so that it tells whose descendant a cell is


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
    name, seed, kind, folder, steps, gut = job
    rng = np.random.default_rng(seed)
    with np.load(folder / f"{name}_{seed}.npz") as f:
        grazers, hunters = (Genomes(**{x.name: f[f"{s}/{x.name}"] for x in fields(Genomes)}) for s in SPECIES)
    hunters = hunters[rng.choice(len(hunters), 100)]
    new = np.arange(len(hunters)) < SHARE * len(hunters)
    both = join([newcomers(hunters[new], kind), hunters[~new]])
    both.handicap[:] = new
    # Without mixing of genes the label stays with the descendants. Nothing is lacking: the label has no effect.
    # Rescued hunters are copies of living ones, so they do not change the shares on average
    world = World(replace(settings(name), mixing=False, gut=gut), 70_000 + seed, [grazers, both])
    for cells in world.ranges:
        live = cells[world.alive[cells]]
        world.generation[live] = FAMILY * np.arange(len(live))
    rows = []
    while world.t < steps:
        world.step()
        if world.t % EVERY == 0:
            live = world.ranges[1][world.alive[world.ranges[1]]]
            row = world.summary()
            size = {s: np.bincount(world.generation[c[world.alive[c]]] // FAMILY) for s, c in zip(SPECIES, world.ranges)}
            families = {f"{s} families": round(float(n.sum() ** 2 / (n**2).sum()), 2) for s, n in size.items()}
            rows.append(families | {"t": world.t, "share": float(world.genes.handicap[live].mean())} |
                        {k: int(row[k]) for k in ("hunters", "grazers", "hunter_births", "hunter_rescued")})
    return {"world": name, "seed": seed, "kind": kind, "rows": rows}


def main(folder: Path, out: Path, steps: int = 3000, gut: float = 0, kinds: str = ",".join(KINDS)) -> None:
    kinds = kinds.split(",")
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(release, [(n, s, k, folder, steps, gut) for n in WORLDS for s in SEEDS for k in kinds]))
    out.write_text(json.dumps(found))
    for name in WORLDS:
        for kind in kinds:
            shares = np.array([[r["share"] for r in f["rows"]] for f in found if (f["world"], f["kind"]) == (name, kind)])
            last = [f["rows"][-1] for f in found if (f["world"], f["kind"]) == (name, kind)]
            log.info("%-8s %-8s share %s   at the end %s, hunters %s, grazers %s", name, kind, shares.mean(0).round(2).tolist(),
                     shares[:, -1].round(2).tolist(), [r["hunters"] for r in last], [r["grazers"] for r in last])


    for key in ("hunter families", "grazer families", "hunters", "grazers", "hunter_births", "hunter_rescued"):
        log.info("%-16s over time %s", key, np.mean([[r[key] for r in f["rows"]] for f in found], 0).round(1).tolist())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main(Path(sys.argv[1]), Path(sys.argv[2]), *(kind(x) for kind, x in zip((int, float, str), sys.argv[3:])))
