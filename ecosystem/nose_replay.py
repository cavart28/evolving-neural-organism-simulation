"""Replay of the one-nose test: reflex cells and remembering cells in the same world.

python3 -m ecosystem.nose_replay runs/one_nose     writes index.html and data.json to that folder
"""
import json
import logging
import shutil
import sys
from pathlib import Path

import numpy as np

from microbe.recorder import _i8, _u16, pack

from .arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick
from .genome import random_genomes
from .handmade import FOOD as FOOD_LEVEL, ONE_NOSE, grazer
from .water import FOOD
from .world import World

log = logging.getLogger(__name__)
# The winners of ecosystem.handmade. World 95003 is a typical one: it gave 95 and 212, all worlds 89 and 205
CELLS = {"reflex": (3.08, 2.14, -0.61, 0.15, 0, 0, 1, 0),
         "memory": (0.26, 0.18, 0.04, 1.19, 1.07, -1.83, 0.12, 0)}
SEED, EVERY, FOOD_EVERY, SMELL_EVERY = 95_003, 2, 6, 20


def record(p) -> dict:
    """The same world and rivals as in arena.contest, with everything needed to draw it."""
    cfg, rng = ONE_NOSE, np.random.default_rng(SEED)
    hunters = random_genomes(np.random.default_rng(0), 40, cfg, True)
    w = World(cfg, 50_000 + SEED, [pick(grazer(p, cfg), N_GRAZERS, rng, True, False),
                                   pick(hunters, N_HUNTERS, rng, True, True)], reproduce=False)
    who = np.r_[w.ranges[0][:N_GRAZERS], w.ranges[1][:N_HUNTERS]]
    out = {k: [] for k in ("pose", "alive", "mind", "food", "smell", "eaten")}
    for _ in range(N_STEPS):
        w.step()
        if w.t % EVERY == 0:
            out["pose"].append(np.c_[_u16(w.pos[who], cfg.size),
                                     _u16(w.angle[who] % (2 * np.pi), 2 * np.pi)])
            out["alive"].append(w.alive[who].astype(np.uint8))
            remembered = np.arctanh(np.clip(w.hidden[who, 0], -0.99, 0.99)) / 0.4
            out["mind"].append(_i8(np.c_[w.sensors[who, FOOD_LEVEL] / 3, remembered / 3,
                                         w.motors[who, 1]]))
            t = w.tally
            berries = t["good_berries"] * cfg.berry_energy - t["bad_berries"] * cfg.berry_harm
            out["eaten"].append((t["food_energy"] + t["sugar_energy"] + berries) / N_GRAZERS)
        if w.t % FOOD_EVERY == 0:
            dots = np.concatenate([_u16(w.water.food_pos, cfg.size), _u16(w.water.berry_pos, cfg.size)])
            dots[~np.concatenate([w.water.food_alive, w.water.berry_alive])] = 65535
            out["food"].append(dots)
        if w.t % SMELL_EVERY == 0:
            smell = np.log1p(8 * w.water.chem[FOOD]) / 3
            out["smell"].append((np.clip(smell, 0, 1) * 255).astype(np.uint8))
    mind, there = np.stack(out["mind"])[:, :N_GRAZERS] / 127, np.stack(out["alive"])[:, :N_GRAZERS] > 0
    rise = mind[..., 0] - mind[..., 1]
    for name, k in (("rising", rise > 0.05), ("falling", rise < -0.05)):
        if not (k & there).any():       # a cell without memory cannot tell
            continue
        log.info("  turn effort while smell is %s: %.2f", name, np.abs(mind[..., 2])[k & there].mean())
    log.info("  food %.0f, alive at the end %d", out["eaten"][-1], there[-1].sum())
    eaten = np.round(out.pop("eaten"), 1).tolist()
    return {k: pack(np.stack(v)) for k, v in out.items()} | {"eaten": eaten}


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    data = {"size": ONE_NOSE.size, "grid": ONE_NOSE.grid, "grazers": N_GRAZERS, "hunters": N_HUNTERS,
            "every": EVERY, "foodEvery": FOOD_EVERY, "smellEvery": SMELL_EVERY,
            "ordinary": ONE_NOSE.max_food}
    for name, p in CELLS.items():
        log.info(name)
        data[name] = record(p)
    (out / "data.json").write_text(json.dumps(data, separators=(",", ":")))
    shutil.copy(Path(__file__).parent / "nose.html", out / "index.html")
    log.info("Saved to %s (%.1f MB)", out, (out / "data.json").stat().st_size / 1e6)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
