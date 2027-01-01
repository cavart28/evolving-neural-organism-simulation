"""Round 64: do chasing hunters and their prey drive each other on? Long worlds are kept at several moments, and hunters of
each moment are then set on prey of every other moment.
PYTHONPATH=. python3 analysis/red_queen.py evolve folder      lets the worlds evolve
PYTHONPATH=. python3 analysis/red_queen.py meet folder        sets hunters of one time on prey of another
PYTHONPATH=. python3 analysis/red_queen.py read folder"""
import json
import logging
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecosystem.experiment import _keep, without
from ecosystem.genome import Genomes
from ecosystem.world import SPECIES, World
from own_ground import COUNTS, watch
from reach import NOTED, load, settings, steering

log = logging.getLogger(__name__)
WORLD, SEEDS, MOMENTS, TESTS = "plan", (5, 6, 7, 8), (15_000, 30_000, 45_000, 60_000), 10
EVERY, KEEP = 1000, 5000
FOUNDERS = ""                           # file with the population that seed {} starts from. Empty: cells with random genes


def chase(world: World, species: int) -> float:
    """Share of cells that turn towards what they feel moving, less the share that turns away."""
    turn = steering(world.genes[world.ranges[species][world.alive[world.ranges[species]]]])
    return round(float((turn > 0.5).mean() - (turn < -0.5).mean()), 3)


def evolve_one(job) -> None:
    """Long runs can be stopped: the whole world is kept every 5000 steps in seed.world, and the next call goes on from there."""
    seed, folder = job
    kept, rows = folder / f"{seed}.world", folder / f"{seed}.jsonl"
    world = pickle.loads(kept.read_bytes()) if kept.exists() else World(settings(WORLD), seed, FOUNDERS and load(Path(FOUNDERS.format(seed))))
    lines = rows.read_text().splitlines()[:world.t // EVERY] if world.t else []
    with rows.open("w") as out:
        print(*lines, sep="\n", end="\n" if lines else "", file=out, flush=True)
        while world.t < MOMENTS[-1]:
            world.step()
            if world.t % EVERY == 0:
                row = world.summary()
                print(json.dumps({"t": world.t} | {k: round(float(row[k]), 3) for k in NOTED}
                                 | {f"{s} chase": chase(world, k) for k, s in enumerate(SPECIES)}
                                 | {f"{s} wires": round(float(row[f"{s}_wires"]), 1) for s in SPECIES}), file=out, flush=True)
            if world.t in MOMENTS:
                _keep(folder / f"{seed}_{world.t}.npz", [world.genes[r[world.alive[r]]] for r in world.ranges])
            if world.t % KEEP == 0:
                kept.with_suffix(".new").write_bytes(pickle.dumps(world))
                kept.with_suffix(".new").replace(kept)      # never leaves a half-written file


def sort(hunters: Genomes, what: str) -> Genomes:
    return hunters if what == "whole" else without(hunters, "brain")


def meet_one(job) -> list:
    seed, prey, hunters, number, folder = job
    return watch(settings(WORLD), load(folder / f"{seed}_{prey}.npz")[0], load(folder / f"{seed}_{hunters}.npz")[1],
                 seed, number, ("whole",) * 3 + ("brain",) * 3, sort)


def evolve(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(evolve_one, [(s, folder) for s in SEEDS]))


def meet(folder: Path) -> None:
    jobs = [(s, p, h, n, folder) for s in SEEDS for p in MOMENTS for h in MOMENTS for n in range(TESTS)]
    with ProcessPoolExecutor(4) as pool:
        table = np.array(list(pool.map(meet_one, jobs)))
    table = table.reshape(len(SEEDS), len(MOMENTS), len(MOMENTS), TESTS, 2, 3, len(COUNTS)).sum((3, 5))
    (folder / "met.json").write_text(json.dumps({"order": ["seed", "prey from", "hunters from", "whole or without brain", "count"],
                                                 "counts": COUNTS, "table": table.round(2).tolist()}))


def read(folder: Path) -> None:
    for seed in SEEDS:
        rows = [json.loads(line) for line in (folder / f"{seed}.jsonl").open()]
        log.info("seed %d, every 5000 steps", seed)
        for key in rows[0]:
            if key != "t":
                x = np.array([r[key] for r in rows])[: len(rows) // 5 * 5].reshape(-1, 5).mean(1)
                log.info("  %-16s %s", key, x.round(2).tolist())
    table = np.array(json.loads((folder / "met.json").read_text())["table"])
    for k, who in enumerate(("whole hunters", "hunters without brain")):
        kills = 1000 * table[:, :, :, k, 5] / table[:, :, :, k, 0]
        log.info("%s: kills per 1000 steps. Lines: prey from %s. Columns: hunters from the same moments", who, MOMENTS)
        for name, x in [("mean", kills.mean(0)), *((f"seed {s}", x) for s, x in zip(SEEDS, kills))]:
            log.info("  %s\n%s", name, x.round(1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"evolve": evolve, "meet": meet, "read": read}[sys.argv[1]](Path(sys.argv[2]))
