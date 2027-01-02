"""Rounds M20 to M24: which of the four berries do grazers eat at the right time?   python3 analysis/four_berries.py [one-parent | scarce | calm | graduates]

Berries of each kind eaten per 1,000 steps lived, while they feed and while they poison, for the first cells and the brains kept by
`analysis/complexity.py run four-berries | one-parent | scarce | calm | graduates`, and for cells without a brain."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from analysis.complexity import school                                                    # noqa: E402
from ecosystem.arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick                            # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS, FEW_SENSES, SPECIES, _key, without           # noqa: E402
from ecosystem.genome import Genomes                                                      # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

GRADUATES = sys.argv[1:] == ["graduates"]
AGAIN, POOR = sys.argv[1:] == ["one-parent"], {"scarce": "scarce ", "calm": "calm ", "graduates": "calm "}.get("".join(sys.argv[1:]), "")
OUT, N_WORLDS = Path("runs/exp_one_parent" if AGAIN else "runs/exp_graduates" if GRADUATES else f"runs/exp_{POOR.strip()}" if POOR else "runs/exp_four_berries") / "by_berry.json", 16
LARGE, CFG = (replace(EcoConfig(), **CONDITIONS[c]) for c in ("four berries, large", "four berries"))
WAYS = (", harm", ", one parent", ", harm, one parent")
NEW = set(CFG.only_senses) - set(FEW_SENSES["only_senses"])


def rates(g, h, cfg=CFG, n_worlds=N_WORLDS) -> dict:
    """Berry -> [eaten while good, eaten while bad] per 1,000 steps."""
    got, steps = np.zeros((4, 2)), 0
    for seed in range(n_worlds):
        rng = np.random.default_rng(seed)
        w = World(cfg, 50_000 + seed, [pick(g, N_GRAZERS, rng, True, False), pick(h, N_HUNTERS, rng, True, True)], reproduce=False)
        for _ in range(N_STEPS):
            w.step()
        got += [[w.tally[f"{x}_{k}"] for x in ("good", "bad")] for k in "ABCD"]
        steps += w.tally["grazer_steps"]
    return {k: (1000 * x / max(steps, 1)).round(1).tolist() for k, x in zip("ABCD", got)}


def brains(schooled, seed, step, way=""):
    """schooled: True, False, or "graduates"."""
    start = ["schooled"] if schooled is True else [schooled] if schooled else []
    if not step:
        return school(seed, NEW)
    with np.load(Path("runs/lineages") / f"{_key(replace(EcoConfig(), **CONDITIONS[POOR + "four berries, large" + way]), seed, step, *start)}.npz") as f:
        return [Genomes(**{k: f[f"{s}/{k}"] for k in Genomes.__dataclass_fields__}) for s in SPECIES]


def measure(job) -> dict:
    schooled, seed, step, *way = job
    g, h = brains(*job)
    found, blind = rates(g, h), rates(without(g, "brain"), h)
    return {"world": POOR + "four berries" + "".join(way), "schooled": schooled, "seed": seed, "step": step, **found, "without brain": blind,
            # as with day and night: twice as many as its bad ones, and as what cells without a brain bump into
            "right about": [k for k in "ABCD" if found[k][0] >= 2 * max(found[k][1], blind[k][0])]}


def main():
    rows, jobs = [], [(True, s, 0) for s in range(341, 349)] + [(c, s, m) for c in (True, False) for m in (30_000, 60_000, 90_000) for s in range(341, 349)]
    if AGAIN:               # all tested in the same world, with little harm
        jobs = [(True, s, 30_000, way) for way in WAYS for s in range(341, 349)]
    if POOR:                # tested with plenty of berries too, so that the rounds compare
        jobs = [(c, s, m, way) for c, way in ((True, ""), (True, ", harm" if POOR == "scarce " else ", quarter mutation"), (False, "")) for m in (30_000, 60_000, 90_000) for s in range(341, 349)]
    if GRADUATES:
        jobs = [("graduates", s, m, way) for way in ("", ", kept senses", ", kept senses, more rewiring") for m in (30_000, 60_000, 90_000) for s in range(341, 349)]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for r in pool.map(measure, jobs):
            rows.append(r)
            OUT.write_text(json.dumps(rows, indent=1))
            logging.info("%s, %-11s %d %5d  %s   right about: %s", r["world"], {True: "schooled", False: "from random"}.get(r["schooled"], r["schooled"]), r["seed"], r["step"],
                         "   ".join(f"{k} {r[k][0]:.0f}:{r[k][1]:.0f} ({r['without brain'][k][0]:.0f})" for k in "ABCD"), "".join(r["right about"]) or "none")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
