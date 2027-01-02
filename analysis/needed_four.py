"""Round M24: how many neurons do cells need that know three berries?   python3 analysis/needed_four.py [343 | 346]

As in round M16 (needed.py), by food in the calm world: the best of twelve random grazers of each lineage before and after 90,000 steps
with kept senses, and two cells of lineage 343 that know A, B and D. With 343: three cells of that lineage at each moment of round M23,
each the best of twelve others, and what they know. With 346: three cells of that lineage that seemed to know three or four berries, and
what they know with each number of neurons left."""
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
TRACE, CUT = ARGS[1:] == ["343"], ARGS[1:] == ["346"]
n.CFG = replace(f.EcoConfig(), **f.CONDITIONS["calm four berries, kept senses"])
KEPT, OUT = ", kept senses", Path("runs/exp_graduates/needed.json")
JOBS = [("knows A, B and D", 343, 60_000, c) for c in (139, 42)] + [(*x, None) for s in range(341, 349) for x in (("after", s, 90_000), ("before", s, 0))]

if TRACE:
    OUT, JOBS = Path("runs/exp_graduates/needed_343.json"), [(f"round M23, draw {d}", 343, step, None) for d in range(3) for step in (0, 30_000, 60_000, 90_000)]

if CUT:
    OUT, JOBS = Path("runs/exp_graduates/needed_346.json"), [("seems to know 3-4", 346, 90_000, c) for c in (121, 226, 26)]


def earlier(step):
    cfg = replace(f.EcoConfig(), **f.CONDITIONS["calm four berries, large"])
    if step == 90_000:
        return complexity.graduates(343, True)
    if not step:
        return complexity.school(343, f.NEW)
    with np.load(Path("runs/lineages") / f"{f._key(cfg, 343, step, 'schooled')}.npz") as x:
        g = [f.Genomes(**{k: x[f"{s}/{k}"] for k in f.Genomes.__dataclass_fields__}) for s in f.SPECIES]
    return g


def measure(job) -> dict:
    what, seed, step, cell = job
    g, h = earlier(step) if TRACE else f.brains("graduates", seed, step, KEPT) if step else complexity.graduates(seed, True)
    if cell is None:
        some = np.random.default_rng([seed, int(what[-1])] if TRACE else seed).choice(len(g), 12, replace=False)
        cell = max(some, key=lambda i: n.food(g[np.array([i])], h, range(200, 204)))
    c = g[np.array([cell])]
    neurons = [int(k) for k in np.flatnonzero(c.active[0])]
    alone = {k: n.food(n.less(c, [k]), h, range(300, 306)) for k in neurons}
    order, curve = sorted(neurons, key=alone.get, reverse=True), {}
    for gone in range(len(neurons) + 1):
        curve[len(neurons) - gone] = n.food(n.less(c, order[:gone]), h, range(400, 412))
    return {"what": what, "seed": seed, "step": step, "cell": int(cell), "neurons": len(neurons), "needed": n.needed(curve), "least important first": order,
            **({"berries": f.rates(c, h), "without brain": f.rates(f.without(c, "brain"), h)} if TRACE else {}), **({"berries by neurons left": {len(neurons) - k: f.rates(n.less(c, order[:k]), h) for k in range(len(neurons) + 1)}} if CUT else {}),
            "food without one": alone, "food by neurons left": curve}


def main():
    rows = []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for r in pool.map(measure, JOBS):
            rows.append(r)
            OUT.write_text(json.dumps(rows, indent=1))
            logging.info("%-17s %d cell %3d: needs %d of %d neurons   food by neurons left: %s  %s", r["what"], r["seed"], r["cell"], r["needed"], r["neurons"],
                         "  ".join(f"{k}:{v:.0f}" for k, v in r["food by neurons left"].items()), r.get("berries", r.get("berries by neurons left", "")))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
