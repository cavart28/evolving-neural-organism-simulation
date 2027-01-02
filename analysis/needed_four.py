"""Round M24: how many neurons do cells need that know three berries?   python3 analysis/needed_four.py

As in round M16 (needed.py), by food in the calm world: the best of twelve random grazers of each lineage before and after 90,000 steps
with kept senses, and two cells of lineage 343 that know A, B and D."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

ARGS, sys.argv = sys.argv, [sys.argv[0], "graduates"]
sys.path[:0] = [str(Path(__file__).parent.parent), str(Path(__file__).parent)]
import complexity                                                                         # noqa: E402
import four_berries as f                                                                  # noqa: E402
import needed as n                                                                        # noqa: E402

sys.argv = ARGS
n.CFG = replace(f.EcoConfig(), **f.CONDITIONS["calm four berries, kept senses"])
KEPT, OUT = ", kept senses", Path("runs/exp_graduates/needed.json")
JOBS = [("knows A, B and D", 343, 60_000, c) for c in (139, 42)] + [(*x, None) for s in range(341, 349) for x in (("after", s, 90_000), ("before", s, 0))]


def measure(job) -> dict:
    what, seed, step, cell = job
    g, h = f.brains("graduates", seed, step, KEPT) if step else complexity.graduates(seed, True)
    if cell is None:
        some = np.random.default_rng(seed).choice(len(g), 12, replace=False)
        cell = max(some, key=lambda i: n.food(g[np.array([i])], h, range(200, 204)))
    c = g[np.array([cell])]
    neurons = [int(k) for k in np.flatnonzero(c.active[0])]
    alone = {k: n.food(n.less(c, [k]), h, range(300, 306)) for k in neurons}
    order, curve = sorted(neurons, key=alone.get, reverse=True), {}
    for gone in range(len(neurons) + 1):
        curve[len(neurons) - gone] = n.food(n.less(c, order[:gone]), h, range(400, 412))
    return {"what": what, "seed": seed, "step": step, "cell": int(cell), "neurons": len(neurons), "needed": n.needed(curve), "least important first": order,
            "food without one": alone, "food by neurons left": curve}


def main():
    rows = []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for r in pool.map(measure, JOBS):
            rows.append(r)
            OUT.write_text(json.dumps(rows, indent=1))
            logging.info("%-17s %d cell %3d: needs %d of %d neurons   food by neurons left: %s", r["what"], r["seed"], r["cell"], r["needed"], r["neurons"],
                         "  ".join(f"{k}:{v:.0f}" for k, v in r["food by neurons left"].items()))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
