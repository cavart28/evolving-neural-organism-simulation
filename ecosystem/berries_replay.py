"""Replay of one evolved cell that knows three of four berries, as 60 clones, next to the same clones that cannot feel warmth.

python3 -m ecosystem.berries_replay brains.npz CELL OUT_FOLDER [needed.json]
brains.npz: a population kept by analysis/complexity.py. Writes index.html, which opens without a server."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from microbe.recorder import _i8, _u16, pack

from .arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick
from .config import EcoConfig
from .experiment import CONDITIONS, SPECIES
from .genome import MOTORS, SENSORS, Genomes
from .world import WARMTH, World

log = logging.getLogger(__name__)
CFG = replace(EcoConfig(), **CONDITIONS["calm four berries, kept senses"])
SEED, EVERY, FOOD_EVERY, N_TESTS = 12, 2, 6, 24
SHOWN = {"food": "berry C", "sugar": "berry D"}         # C and D are smelled through these senses


def load(path, cell: int) -> tuple:
    with np.load(path) as f:
        g, h = (Genomes(**{k: f[f"{s}/{k}"] for k in Genomes.__dataclass_fields__}) for s in SPECIES)
    return g[np.array([cell])], h


def numb(g: Genomes) -> Genomes:
    """The same cell with every connection from its sense of warmth cut."""
    g = g[np.arange(len(g))]
    for w in (g.w_in, g.gate, g.reflex):
        w[:, :, WARMTH] = 0
    return g


def world(seed, g, h) -> World:
    rng = np.random.default_rng(seed)
    return World(CFG, 80_000 + seed, [pick(g, N_GRAZERS, rng, True, False), pick(h, N_HUNTERS, rng, True, True)], reproduce=False)


def rates(job) -> np.ndarray:
    """Good and bad berries of each kind, and steps lived, in one world."""
    w = world(*job)
    for _ in range(N_STEPS):
        w.step()
    return np.array([[w.tally[f"{x}_{k}"] for x in ("good", "bad")] + [w.tally["grazer_steps"]] for k in "ABCD"], float)


def brain(g: Genomes) -> dict:
    """Wiring of the one cell: only what is there."""
    on, senses = np.flatnonzero(g.active[0]), np.flatnonzero(g.acuity[0] > 0)
    r = lambda w: np.round(w, 3).tolist()
    name = lambda s: " ".join([SHOWN.get(s.split()[0], "")] + s.split()[1:]) if s.split()[0] in SHOWN else s
    return {"senses": [name(SENSORS[k]) for k in senses], "motors": MOTORS, "neurons": on.tolist(),
            "in": r(g.w_in[0][on][:, senses]), "gate": r(g.gate[0][on][:, senses]), "always": r(g.gate[0][on][:, -1]),
            "memory": r(g.w_rec[0][np.ix_(on, on)]), "out": r(g.w_out[0][:, on]), "reflex": r(g.reflex[0][:, senses]), "pace": r(g.pace[0][on])}


def record(job) -> dict:
    g, h = job
    w = world(SEED, g, h)
    size, who = w.cfg.size, np.r_[w.ranges[0][:N_GRAZERS], w.ranges[1][:N_HUNTERS]]
    on, senses, mine = np.flatnonzero(g.active[0]), np.flatnonzero(g.acuity[0] > 0), who[:N_GRAZERS]
    out, flat = {k: [] for k in ("pose", "alive", "turn", "food", "kind", "mind")}, {k: [] for k in ("day", "warm", "eaten")}
    for _ in range(N_STEPS):
        w.step()
        if w.t % EVERY == 0:
            out["pose"].append(np.c_[_u16(w.pos[who], size), _u16(w.angle[who] % (2 * np.pi), 2 * np.pi)])
            out["alive"].append(w.alive[who].astype(np.uint8))
            out["turn"].append(_i8(w.motors[who, 1]))
            felt = w.sensors[mine][:, senses]
            door = np.clip(1 + felt @ g.gate[0][on][:, senses].T + g.gate[0][on][:, -1], 0, 1)
            out["mind"].append(_i8(np.c_[np.clip(felt / 3, -1, 1), w.hidden[mine][:, on], door, w.motors[mine]]))
            flat["day"].append(int(w.day))
            flat["warm"].append(int(w.warm))
            flat["eaten"].append([int(w.tally[f"{x}_{k}"]) for k in "ABCD" for x in ("good", "bad")])
        if w.t % FOOD_EVERY == 0:
            dots = _u16(w.water.berry_pos, size)
            dots[~w.water.berry_alive] = 65535
            out["food"].append(dots)
            out["kind"].append(w.water.berry_kind.astype(np.uint8))
    return {k: pack(np.stack(v)) for k, v in out.items()} | flat


def main():
    path, cell, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
    g, h = load(path, cell)
    dishes = {"whole": g, "numb": numb(g)}
    data = {"size": CFG.size, "grazers": N_GRAZERS, "hunters": N_HUNTERS, "every": EVERY, "foodEvery": FOOD_EVERY, "berries": CFG.n_berries,
            "tests": N_TESTS, "brain": brain(g), "needed": None}
    if len(sys.argv) > 4:
        for r in json.loads(Path(sys.argv[4]).read_text()):
            if r["cell"] == cell and r["what"] == "knows A, B and D":
                data["needed"] = r["least important first"][::-1][:r["needed"]]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        films = pool.map(record, [(x, h) for x in dishes.values()])
        counts = np.array(list(pool.map(rates, [(s, x, h) for x in dishes.values() for s in range(N_TESTS)]))).reshape(2, N_TESTS, 4, 3).sum(1)
        for name, film, c in zip(dishes, films, counts):
            data[name] = film | {"rates": (1000 * c[:, :2] / np.maximum(c[:, 2:], 1)).round(1).tolist()}
            log.info("%s: per 1,000 steps lived, [good, bad] of A, B, C, D: %s", name, data[name]["rates"])
    out.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, separators=(",", ":"))
    page = (Path(__file__).parent / "berries.html")
    if page.exists():
        (out / "index.html").write_text(page.read_text().replace("/*DATA*/null", text))
    (out / "data.json").write_text(text)
    log.info("Saved to %s (%.1f MB)", out, len(text) / 1e6)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
