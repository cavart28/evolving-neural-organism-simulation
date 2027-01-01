"""Round M16: how many of its neurons does an evolved grazer need?   python3 analysis/needed.py

Clones of one good grazer per lineage lose their neurons one by one, the least important first."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS, _evolve, contest                             # noqa: E402
from ecosystem.genome import _silence_missing                                             # noqa: E402

CONDITION, SEEDS, MOMENTS = "day and night, stairs, large, gates, few senses, no reflexes", range(341, 349), (30_000, 90_000)
CFG, OUT = replace(EcoConfig(), **CONDITIONS["day and night, stairs, gates"]), Path("runs/exp_needed/needed.json")
KEEPS = 0.85


def less(g, gone):
    """The same cell without these neurons."""
    g = g[np.array([0])]
    g.active[0, list(gone)] = False
    _silence_missing(g)
    return g


def food(g, h, worlds) -> float:
    return float(np.mean([contest((CFG, k, g, h, True, ((), ())))[0] for k in worlds]))


def needed(curve: dict) -> int:
    """curve: neurons left -> food."""
    sizes = sorted(curve, reverse=True)
    whole, need = curve[sizes[0]], sizes[0]
    for n in sizes:
        if curve[n] < KEEPS * whole:
            break
        need = n
    return need


def measure(job) -> dict:
    seed, step = job
    g, h = _evolve((CONDITION, seed, step))
    some = np.random.default_rng(seed).choice(len(g), 12, replace=False)
    best = max(some, key=lambda i: food(g[np.array([i])], h, range(200, 204)))
    cell = g[np.array([best])]
    neurons = [int(k) for k in np.flatnonzero(cell.active[0])]
    alone = {k: food(less(cell, [k]), h, range(300, 306)) for k in neurons}
    order, curve = sorted(neurons, key=alone.get, reverse=True), {}
    for n in range(len(neurons) + 1):
        curve[len(neurons) - n] = food(less(cell, order[:n]), h, range(400, 412))
    return {"seed": seed, "step": step, "neurons": len(neurons), "needed": needed(curve), "food without one": alone, "food by neurons left": curve}


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for r in pool.map(measure, [(s, m) for m in MOMENTS[::-1] for s in SEEDS]):
            rows.append(r)
            OUT.write_text(json.dumps(rows, indent=1))
            logging.info("%d %6d: needs %d of %d neurons   food by neurons left: %s", r["seed"], r["step"], r["needed"], r["neurons"],
                         "  ".join(f"{n}:{f:.0f}" for n, f in r["food by neurons left"].items()))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
