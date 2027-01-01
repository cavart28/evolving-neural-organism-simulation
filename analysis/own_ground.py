"""Round 58: how well do hunters hunt where they live? Needs the populations in runs/lineages.

The usual arena has a quarter of the prey per area, standard bodies, and hunters that starve half-way. Here evolved hunters
keep their bodies and meet evolved prey as densely as at home. In one world each sixth of the hunters, drawn by lot,
lacks one ability, and everything is counted per step that a hunter lives.
PYTHONPATH=. python3 analysis/own_ground.py make folder [worlds]
PYTHONPATH=. python3 analysis/own_ground.py read folder"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields, replace
from pathlib import Path

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, QUICK, _evolve, without
from ecosystem.genome import SENSORS, Genomes
from ecosystem.world import World

log = logging.getLogger(__name__)
CONDITION = QUICK + ", plastic, smelling poisons, large"
SEEDS, MOMENT, N_STEPS = range(313, 329), 30000, 300
GROUPS = ("whole", "brain", "memory", "learning", "prey smell", "vibration")
N_GRAZERS, N_EACH = 1000, 15        # as at home: about 1000 and 90
COUNTS = ("steps", "near", "bitten", "bitten poisonous", "energy", "kills", "swimming")
LOST_SENSES = {"prey smell": ("rival scent", "rival left", "rival change", "learnt scent"), "vibration": ("vibration",)}


def lacking(hunters: Genomes, what: str) -> Genomes:
    if what == "whole":
        return hunters
    if what not in LOST_SENSES:
        return without(hunters, what)
    acuity = hunters.acuity.copy()
    acuity[:, [k for k, name in enumerate(SENSORS) if name.startswith(LOST_SENSES[what])]] = 0
    return replace(hunters, acuity=acuity)


def join(parts: list) -> Genomes:
    return Genomes(*(np.concatenate([getattr(p, f.name) for p in parts]) for f in fields(Genomes)))


class Watched(World):
    """Counts for every hunter what it bites."""
    def _fight(self):
        g, h, _, dist = self._rivals()
        wound, gain, killer = super()._fight()
        if len(g) and len(h):
            self.seen[h, 0] += 1
            self.seen[h, 1] += dist.min(0) < self._reach(h)
            self.seen[h, 4] += gain[h]
            self.seen[h, 6] += self.cfg.move_cost * (self.stir[h] * self.genes.body[h, 0])**2
        return wound, gain, killer

    def _remember_taste(self, hunters, coat, torn, bad):
        super()._remember_taste(hunters, coat, torn, bad)
        self.seen[hunters, 2] += torn
        self.seen[hunters, 3] += torn * (coat > 0)      # the coat is the kind of poison here


def watch(cfg: EcoConfig, grazers: Genomes, hunters: Genomes, seed: int, number: int,
          groups=GROUPS, change=lacking) -> list:
    """One world. Returns the counts [group, COUNTS]. change: makes the hunters of a group out of evolved ones."""
    rng = np.random.default_rng(1000 * seed + number)
    chosen = [change(hunters[rng.choice(len(hunters), N_EACH)], what) for what in groups]
    world = Watched(cfg, 90_000 + number, [grazers[rng.choice(len(grazers), N_GRAZERS)], join(chosen)], reproduce=False)
    world.seen = np.zeros((len(world.alive), len(COUNTS)))
    slots = world.ranges[1][:N_EACH * len(groups)]
    for _ in range(N_STEPS):
        world.step()
    world.seen[:, 5] = world.kills
    return world.seen[slots].reshape(len(groups), N_EACH, -1).sum(1).tolist()


def hunt(job) -> list:
    seed, number = job
    return watch(replace(EcoConfig(), **CONDITIONS[CONDITION]), *_evolve((CONDITION, seed, MOMENT)), seed, number)


def make(folder: Path, n_worlds: int = 12) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(s, n) for s in SEEDS for n in range(n_worlds)]
    with ProcessPoolExecutor(4) as pool:
        found = np.array(list(pool.map(hunt, jobs))).reshape(len(SEEDS), n_worlds, len(GROUPS), len(COUNTS))
    (folder / "own_ground.json").write_text(json.dumps(
        {"seeds": list(SEEDS), "groups": GROUPS, "counts": COUNTS, "table": found.sum(1).round(2).tolist()}))


def read(folder: Path) -> None:
    report(np.array(json.loads((folder / "own_ground.json").read_text())["table"]))


def report(table: np.ndarray) -> None:
    """table: [lineage, group, count]"""
    steps = table[:, :, 0]
    rates = {"energy per 100 steps": 100 * table[:, :, 4] / steps, "kills per 1000 steps": 1000 * table[:, :, 5] / steps,
             "share of time with prey in reach": table[:, :, 1] / steps, "torn per step in reach": table[:, :, 2] / table[:, :, 1],
             "share of bites into poison": table[:, :, 3] / table[:, :, 2], "steps lived": steps / steps[:, :1]}
    for name, x in rates.items():
        log.info(name)
        for k, group in enumerate(GROUPS):
            log.info("  without %-11s %.3f +- %.3f   whole is higher in %d of %d", group, x[:, k].mean(),
                     x[:, k].std(ddof=1) / len(x) ** .5, (x[:, 0] > x[:, k]).sum(), len(x))
    kills = rates["kills per 1000 steps"]
    log.info("at least twice the kills of the brainless: %d of %d", (kills[:, 0] >= 2 * kills[:, 1]).sum(), len(kills))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"make": make, "read": read}[sys.argv[1]](Path(sys.argv[2]), *map(int, sys.argv[3:]))
