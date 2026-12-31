"""Replay of evolved cells that crack shells, next to the same cells without a brain.

python3 -m ecosystem.shell_replay runs/shell_replay     writes index.html and data.json to that folder
The first run evolves the population, which takes about half an hour.
"""
import json
import logging
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

from microbe.recorder import _i8, _u16, pack

from .arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick
from .config import EcoConfig
from .experiment import CONDITIONS, _evolve, without
from .genome import SENSORS
from .water import SHELL
from .world import World

log = logging.getLogger(__name__)
LINEAGE = ("shells", 268, 30_000)       # the one of eight lineages in which shells matter most
SEED, EVERY, FOOD_EVERY, SMELL_EVERY = 10, 2, 6, 20     # a typical world: 55 shell energy per cell, mean 55
FEEL = SENSORS.index("shell touch")


def record(grazers, hunters) -> dict:
    cfg, rng = replace(EcoConfig(), **CONDITIONS[LINEAGE[0]]), np.random.default_rng(SEED)
    w = World(cfg, 50_000 + SEED, [pick(grazers, N_GRAZERS, rng, True, False),
                                   pick(hunters, N_HUNTERS, rng, True, True)], reproduce=False)
    who = np.r_[w.ranges[0][:N_GRAZERS], w.ranges[1][:N_HUNTERS]]
    out = {k: [] for k in ("pose", "alive", "mind", "food", "smell", "shell", "left")}
    eaten, opened, crews, touching = [], [], [], []
    for _ in range(N_STEPS):
        before, count = w.water.shell_alive.copy(), w.tally["shells"]
        w.step()
        g = who[:N_GRAZERS][w.alive[who[:N_GRAZERS]]]
        touching.append(np.c_[w.sensors[g, FEEL] > 0.5, np.maximum(w.motors[g, 2], 0), np.maximum(w.motors[g, 0], 0)])
        if (before & ~w.water.shell_alive).any():
            crews.append((w.tally["shells"] - count) / (before & ~w.water.shell_alive).sum())
        if w.t % EVERY == 0:
            out["pose"].append(np.c_[_u16(w.pos[who], cfg.size), _u16(w.angle[who] % (2 * np.pi), 2 * np.pi)])
            out["alive"].append(w.alive[who].astype(np.uint8))
            out["mind"].append(_i8(np.c_[w.sensors[who, FEEL] / 3, np.maximum(w.motors[who, 0], 0), w.motors[who, 1]]))
            spots = _u16(w.water.shell_pos, cfg.size)
            spots[~w.water.shell_alive] = 65535
            out["shell"].append(spots)
            out["left"].append((w.water.shell_left / cfg.shell_strength * 255).clip(0, 255).astype(np.uint8))
            eaten.append(round(w.tally["shell_energy"] / N_GRAZERS, 1))
            opened.append(round(w.tally["shell_energy"] / cfg.shell_energy))
        if w.t % FOOD_EVERY == 0:
            dots = np.concatenate([_u16(w.water.food_pos, cfg.size), _u16(w.water.berry_pos, cfg.size)])
            dots[~np.concatenate([w.water.food_alive, w.water.berry_alive])] = 65535
            out["food"].append(dots)
        if w.t % SMELL_EVERY == 0:
            smell = np.log1p(8 * w.water.chem[SHELL]) / 3
            out["smell"].append((np.clip(smell, 0, 1) * 255).astype(np.uint8))
    at, strike, thrust = np.concatenate(touching).T
    for name, k in (("at a shell", at > 0), ("elsewhere", at == 0)):
        log.info("  %-11s hammering %.2f, swimming %.2f, share of time %.2f", name, strike[k].mean(), thrust[k].mean(), k.mean())
    log.info("  shells opened %d, energy per cell %.0f, cells sharing one %.2f", opened[-1], eaten[-1], np.mean(crews))
    return {k: pack(np.stack(v)) for k, v in out.items()} | {"eaten": eaten, "opened": opened}


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    cfg = replace(EcoConfig(), **CONDITIONS[LINEAGE[0]])
    data = {"size": cfg.size, "grid": cfg.grid, "grazers": N_GRAZERS, "hunters": N_HUNTERS, "every": EVERY,
            "foodEvery": FOOD_EVERY, "smellEvery": SMELL_EVERY, "shells": cfg.n_shells, "ordinary": cfg.max_food}
    grazers, hunters = _evolve(LINEAGE)
    for name, g in (("brain", grazers), ("none", without(grazers, "brain"))):
        log.info(name)
        data[name] = record(g, hunters)
    (out / "data.json").write_text(json.dumps(data, separators=(",", ":")))
    shutil.copy(Path(__file__).parent / "shells.html", out / "index.html")
    log.info("Saved to %s (%.1f MB)", out, (out / "data.json").stat().st_size / 1e6)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
