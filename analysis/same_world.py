"""Round 54: in one world half of the hunters, drawn by lot at birth, cannot learn. Do the others have more children?
Both halves meet the same prey, so what learning does to the prey cannot hide what it does for the hunter.
python3 analysis/same_world.py seed steps "dict(settings)" file      makes one world
python3 analysis/same_world.py folder                                reads all of them"""
import glob
import json
import logging
import sys
from dataclasses import replace

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, QUICK
from ecosystem.world import World

log = logging.getLogger(__name__)


class Halves(World):
    """The handicap gene is drawn anew for every hunter that is born, so neither half can spread."""

    def __init__(self, cfg: EcoConfig, seed: int):
        self.lot = np.random.default_rng(seed + 1_000_000)
        self.count = {k: np.zeros(2) for k in ("births", "time", "deaths")}     # [learns, cannot]
        super().__init__(cfg, seed, handicap="learning")

    def _place(self, slots, *args, **kwargs):
        super()._place(slots, *args, **kwargs)
        self.genes.handicap[slots] = self.is_hunter[slots] & (self.lot.random(len(slots)) < 0.5)

    def _split(self, who) -> np.ndarray:
        return np.bincount(self.genes.handicap[who & self.is_hunter].astype(int), minlength=2)

    def _divide(self):
        self.count["births"] += self._split(self.alive & (self.energy >= self.divide_at))
        super()._divide()
        cannot = self.genes.handicap & self.is_hunter       # nor do they get what their mother had learnt
        self.learned[cannot], self.value[cannot] = self._inborn(cannot), 0

    def _kill(self, slots, cause):
        who = np.zeros(len(self.alive), bool)
        who[slots] = True
        self.count["deaths"] += self._split(who & self.alive)
        super()._kill(slots, cause)

    def step(self):
        super().step()
        self.count["time"] += self._split(self.alive)


def make(seed: int, steps: int, settings: dict, file: str) -> None:
    world = Halves(replace(EcoConfig(), **(CONDITIONS[QUICK + ", plastic, own poison"] | settings)), seed)
    with open(file, "w") as out:
        while world.t < steps:
            world.step()
            if world.t % 500 == 0:
                row = {k: v.tolist() for k, v in world.count.items()} | {"t": world.t, "seed": seed}
                print(json.dumps(row | {"toxic": float(world.summary()["toxic"])}), file=out, flush=True)
                for v in world.count.values():
                    v[:] = 0


def read(folder: str, first: int = 5000) -> None:
    files = sorted(glob.glob(f"{folder}/*_*.jsonl"))
    for name in sorted({f.split("/")[-1].rsplit("_", 1)[0] for f in files}):
        rates = []
        for f in files:
            if f.split("/")[-1].rsplit("_", 1)[0] == name:
                rows = [r for r in map(json.loads, open(f)) if r["t"] > first]
                births, deaths, time = (np.sum([r[k] for r in rows], 0) for k in ("births", "deaths", "time"))
                rates.append((1000 * births / time, 1000 * deaths / time))
        births, deaths = np.array(rates).transpose(1, 0, 2)
        ratio = births[:, 0] / births[:, 1]
        log.info("%-12s children per 1000 steps: learns %.2f, cannot %.2f, ratio %.2f (%s), learners ahead in %d of %d; deaths %.2f, %.2f",
                 name, *births.mean(0), np.exp(np.log(ratio).mean()), ratio.round(2).tolist(), (ratio > 1).sum(), len(ratio),
                 *deaths.mean(0))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if len(sys.argv) == 2:
        read(sys.argv[1])
    else:
        make(int(sys.argv[1]), int(sys.argv[2]), eval(sys.argv[3]), sys.argv[4])
