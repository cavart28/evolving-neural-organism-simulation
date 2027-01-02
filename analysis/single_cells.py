"""Rounds M24 and M25: how many berries does one cell know?   python3 analysis/single_cells.py [graduates | huge]

A population can know four berries because it holds two kinds of specialists. So clones of random grazers are tested alone, as in four_berries.py
but in other worlds: 16 cells of four populations of round M24, or 8 cells of every lineage of rounds M24 or M25."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ARGS, sys.argv = sys.argv, [sys.argv[0], "graduates"]
sys.path[:0] = [str(Path(__file__).parent.parent), str(Path(__file__).parent)]
import complexity                                                                         # noqa: E402
import four_berries as f                                                                  # noqa: E402

sys.argv = ARGS
ROUND = ARGS[1] if len(ARGS) > 1 else ""
OUT = Path({"": "runs/exp_graduates/single_cells.json", "graduates": "runs/exp_graduates/every_lineage.json", "huge": "runs/exp_huge/every_lineage.json"}[ROUND])
N_CELLS, N_WORLDS = 8 if ROUND else 16, 6
KEPT, MORE = ", kept senses", ", kept senses, more rewiring"
POPULATIONS = [(KEPT, 343, 60_000), (KEPT, 343, 90_000), (MORE, 341, 60_000), (MORE, 341, 90_000)]
if ROUND:               # way, seed, step. "before": the first cells of round M24
    WAYS = {"graduates": (("before", 0), ("", 90_000), (KEPT, 90_000), (MORE, 90_000)),
            "huge": (("large", 30_000), ("large", 60_000), ("large", 90_000), ("huge", 30_000), ("huge", 60_000), ("huge", 90_000))}[ROUND]
    POPULATIONS = [(way, seed, step) for way, step in WAYS for seed in range(341, 349)]


def population(way, seed, step):
    if way == "before":
        return complexity.graduates(seed, True)
    if way in ("large", "huge"):
        cfg = f.replace(f.EcoConfig(), **f.CONDITIONS[f"calm four berries, {way}, kept senses"])
        with np.load(Path("runs/lineages") / f"{f._key(cfg, seed, step, 'veterans')}.npz") as x:
            return [f.Genomes(**{k: x[f"{s}/{k}"] for k in f.Genomes.__dataclass_fields__}) for s in f.SPECIES]
    return f.brains("graduates", seed, step, way)


class Fresh(f.World):
    def __init__(self, cfg, seed, *args, **kw):
        super().__init__(cfg, seed + 2000, *args, **kw)


def measure(job):
    way, seed, step, k = job
    f.World = Fresh
    g, h = population(way, seed, step)
    i = np.random.default_rng(seed).choice(len(g), N_CELLS, replace=False)[k]
    cell = g[np.array([i])]
    found, blind = f.rates(cell, h, n_worlds=N_WORLDS), f.rates(f.without(cell, "brain"), h, n_worlds=N_WORLDS)
    return {"way": way, "seed": seed, "step": step, "cell": int(i), "neurons": int(cell.size[0]), **found, "without brain": blind,
            "right about": [b for b in "ABCD" if found[b][0] >= 2 * max(found[b][1], blind[b][0])]}


def main():
    jobs, rows = [(*p, k) for p in POPULATIONS for k in range(N_CELLS)], []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for r in pool.map(measure, jobs):
            rows.append(r)
            logging.info("%s %d %d cell %3d, %2d neurons  %s  right about: %s", r["way"], r["seed"], r["step"], r["cell"], r["neurons"],
                         "  ".join(f"{b} {r[b][0]:.0f}:{r[b][1]:.0f} ({r['without brain'][b][0]:.0f})" for b in "ABCD"), "".join(r["right about"]) or "none")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rows, indent=1))
    for k in range(0, len(rows), N_CELLS):
        part = rows[k:k + N_CELLS]
        n = [len(r["right about"]) for r in part]
        logging.info("%-30s %d %6d: knows %.2f berries per cell, three or more in %d of %d", *[part[0][x] for x in ("way", "seed", "step")], np.mean(n), sum(x > 2 for x in n), len(n))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
