"""Replay of evolved cells that follow one berry by day and the other at night, next to the same cells with their gates removed.

python3 -m ecosystem.day_replay runs/day_replay [condition seed step]     writes index.html and data.json to that folder
The population must have been evolved before (`analysis/complexity.py run few-senses` or `run longer`), or this takes long.
"""
import json
import logging
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

from microbe.recorder import _i8, _u16, pack

from .arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick
from .config import EcoConfig
from .experiment import CONDITIONS, _evolve
from .world import World

log = logging.getLogger(__name__)
LINEAGE = ("day and night, stairs, large, gates, few senses, no reflexes", 347, 90_000)
TEST = "day and night, stairs, gates"           # the small world, as in all tests
SEED, EVERY, FOOD_EVERY, N_TESTS = 10, 2, 6, 12


def world(seed, grazers, hunters) -> World:
    """Worlds with odd seeds begin at night."""
    rng = np.random.default_rng(seed)
    return World(replace(EcoConfig(), **CONDITIONS[TEST]), 50_000 + seed, [
        pick(grazers, N_GRAZERS, rng, True, False), pick(hunters, N_HUNTERS, rng, True, True)], reproduce=False)


def rates(grazers, hunters) -> dict:
    """Good and bad berries per 1,000 steps lived, by day and at night, in several worlds."""
    got = np.zeros((2, 3))
    for seed in range(N_TESTS):
        w, last = world(seed, grazers, hunters), np.zeros(3)
        for _ in range(N_STEPS):
            w.step()
            now = np.array([w.tally[k] for k in ("good_berries", "bad_berries", "grazer_steps")], float)
            got[int(w.day)] += now - last
            last = now
    rate = 1000 * got[:, :2] / got[:, 2:]
    return {"night": rate[0].round().tolist(), "day": rate[1].round().tolist()}


def record(grazers, hunters) -> dict:
    w = world(SEED, grazers, hunters)
    size, who = w.cfg.size, np.r_[w.ranges[0][:N_GRAZERS], w.ranges[1][:N_HUNTERS]]
    out = {k: [] for k in ("pose", "alive", "turn", "food", "kind")}
    counts = {k: [] for k in ("good", "bad", "day")}
    for _ in range(N_STEPS):
        w.step()
        if w.t % EVERY == 0:
            out["pose"].append(np.c_[_u16(w.pos[who], size), _u16(w.angle[who] % (2 * np.pi), 2 * np.pi)])
            out["alive"].append(w.alive[who].astype(np.uint8))
            out["turn"].append(_i8(w.motors[who, 1]))
            for k in ("good", "bad"):
                counts[k].append(int(w.tally[k + "_berries"]))
            counts["day"].append(int(w.day))
        if w.t % FOOD_EVERY == 0:
            dots = _u16(w.water.berry_pos, size)
            dots[~w.water.berry_alive] = 65535
            out["food"].append(dots)
            out["kind"].append(w.water.berry_kind.astype(np.uint8))
    return {k: pack(np.stack(v)) for k, v in out.items()} | counts


def main():
    out, lineage = Path(sys.argv[1]), LINEAGE
    if len(sys.argv) > 2:
        lineage = (sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    out.mkdir(parents=True, exist_ok=True)
    cfg = replace(EcoConfig(), **CONDITIONS[TEST])
    data = {"size": cfg.size, "grazers": N_GRAZERS, "hunters": N_HUNTERS, "every": EVERY, "foodEvery": FOOD_EVERY,
            "berries": cfg.n_berries, "step": lineage[2], "tests": N_TESTS}
    grazers, hunters = _evolve(lineage)
    for name, g in (("gates", grazers), ("none", replace(grazers, gate=np.zeros_like(grazers.gate)))):
        data[name] = record(g, hunters) | {"rates": rates(g, hunters)}
        log.info("%s: good %d, bad %d in the replay; per 1,000 steps lived in %d worlds [good, bad]: %s", name,
                 data[name]["good"][-1], data[name]["bad"][-1], N_TESTS, data[name]["rates"])
    text = json.dumps(data, separators=(",", ":"))
    (out / "data.json").write_text(text)
    page = (Path(__file__).parent / "day.html").read_text()
    (out / "index.html").write_text(page.replace("/*DATA*/null", text))        # opens without a server
    log.info("Saved to %s (%.1f MB)", out, len(text) / 1e6)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
