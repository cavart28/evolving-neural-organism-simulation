"""Rounds M24 and M25: how many neurons does a cell need for what it knows?   python3 analysis/knowing.py [huge]

Food is a blunt measure (needed.py): one neuron that knows two berries finds 85 % of the food of a cell that knows four. So here three random
grazers of each lineage lose their neurons one by one, the least important for food first. What is the smallest brain left that still tells
apart all the berries the whole one does?"""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ARGS = sys.argv
sys.argv = [ARGS[0], "huge" if ARGS[1:] == ["huge"] else "graduates"]
sys.path[:0] = [str(Path(__file__).parent.parent), str(Path(__file__).parent)]
import single_cells as s                                                                  # noqa: E402
import needed_four as four                                                                # noqa: E402

sys.argv = ARGS
f, n = s.f, four.n
HUGE, N_CELLS, MOST = ARGS[1:] == ["huge"], 3, 9
OUT = Path("runs/exp_huge/knowing.json" if HUGE else "runs/exp_graduates/knowing.json")
WAYS = (("large", 90_000), ("huge", 90_000)) if HUGE else (("before", 0), (s.KEPT, 90_000))


def tells(x: dict, blind: dict) -> list:
    """The berries it tells apart: 1.5 good for each bad one, and a quarter more good ones than without a brain."""
    return [b for b in "ABCD" if x[b][0] >= 1.5 * x[b][1] and x[b][0] >= 1.25 * blind[b][0]]


def keeps(x: dict, whole: dict, blind: dict, b: str) -> bool:
    """Half of the preference (as a logarithm) is left, and it still eats more good ones than without a brain."""
    lean = lambda y: np.log(max(y[b][0], 0.1) / max(y[b][1], 0.1))                        # noqa: E731
    return bool(lean(x) >= lean(whole) / 2 and x[b][0] >= blind[b][0])


def neurons_for(curve: dict, blind: dict) -> tuple:
    """curve: neurons left -> berries. The berries it tells apart, and the smallest of these brains that keeps them all."""
    whole = curve[max(curve)]
    known = tells(whole, blind)
    return known, min(k for k in curve if all(keeps(curve[k], whole, blind, b) for b in known))


def measure(job) -> dict:
    way, seed, step, k = job
    g, h = s.population(way, seed, step)
    i = np.random.default_rng([seed, 7]).choice(len(g), N_CELLS, replace=False)[k]
    c = g[np.array([i])]
    neurons = [int(x) for x in np.flatnonzero(c.active[0])]
    alone = {x: n.food(n.less(c, [x]), h, range(300, 306)) for x in neurons}
    order = sorted(neurons, key=alone.get, reverse=True)
    curve = {left: f.rates(n.less(c, order[:len(neurons) - left]), h) for left in sorted({len(neurons), *range(min(MOST, len(neurons)) + 1)}, reverse=True)}
    blind = f.rates(f.without(c, "brain"), h)
    known, need = neurons_for(curve, blind)
    return {"way": way, "seed": seed, "step": step, "cell": int(i), "neurons": len(neurons), "tells apart": known, "needed for it": need,
            "without brain": blind, "least important first": order, "berries by neurons left": curve}


def main():
    jobs, rows = [(*w[:1], seed, w[1], k) for w in WAYS for seed in range(341, 349) for k in range(N_CELLS)], []
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for r in pool.map(measure, jobs):
            rows.append(r)
            OUT.write_text(json.dumps(rows, indent=1))
            logging.info("%-14s %d cell %3d: tells %-4s apart, needs %2d of %2d neurons for it", r["way"], r["seed"], r["cell"], "".join(r["tells apart"]) or "none",
                         r["needed for it"], r["neurons"])
    for way, _ in WAYS:
        part = [r for r in rows if r["way"] == way]
        logging.info("%-14s on average tells %.2f berries apart with %.2f needed neurons", way, np.mean([len(r["tells apart"]) for r in part]), np.mean([r["needed for it"] for r in part]))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
