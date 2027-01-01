"""Round M2: why do cells that remember die less often and still disappear?   python3 analysis/income.py

Energy per step of natives and of implanted cells by source, and their births and deaths, in the populations of ecosystem/implant.py."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
import ecosystem.world as world_module                                                    # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS, _evolve                                      # noqa: E402
from ecosystem.implant import brain, implant                                              # noqa: E402

CONDITIONS_HERE = ["no side senses", "no side senses, gentle rewiring", "no side senses, harmless light",
                   "no side senses, harmless light, gentle rewiring"]
NAMES = ["food", "sugar", "berries", "molecules", "births", "deaths"]


def income(job):
    condition, seed, steps = job
    natives, hunters = _evolve((condition, seed, 6000))
    cfg = replace(EcoConfig(), **{**CONDITIONS[condition], "mixing": False})
    g = implant(np.random.default_rng(seed), natives, brain("one nose, memory", cfg))
    w = world_module.World(cfg, 40_000 + 100 * seed, [g, hunters])
    total, lived, water = np.zeros((2, len(NAMES))), np.zeros(2), w.water
    eat, berries, take_in, digest, place = water.eat, water.eat_berries, water.take_in, world_module.metabolise, w._place
    share = [None]
    grazers = lambda: w.ranges[0][w.alive[w.ranges[0]]]
    mark = lambda cells: w.genes.handicap[cells].astype(int)

    def add(name, cells, amount):
        np.add.at(total[:, NAMES.index(name)], mark(cells), amount)

    def count_eat(pos, reach):
        p, s = eat(pos, reach)
        add("food", grazers(), p * cfg.food_energy)
        add("sugar", grazers(), s * cfg.sugar_energy)
        return p, s

    def count_berries(pos, reach):
        got = berries(pos, reach)
        add("berries", grazers(), got[:, water.good_kind] * cfg.berry_energy - got[:, 1 - water.good_kind] * cfg.berry_harm)
        return got

    def count_share(pos):
        out = take_in(pos)
        share[0] = out[2]
        return out

    def count_molecules(outside, enzymes):
        left, released = digest(outside, enzymes)
        if share[0] is not None and len(released) == w.alive.sum():
            i = np.flatnonzero(w.alive)
            k = ~w.is_hunter[i]
            add("molecules", i[k], (share[0] * released * cfg.grazer_chemistry)[k])
        return left, released

    def count_births(slots, genes, *rest):
        if len(slots) and not w.is_hunter[slots[0]]:
            np.add.at(total[:, 4], genes.handicap.astype(int), 1)
        place(slots, genes, *rest)

    water.eat, water.eat_berries, water.take_in, w._place = count_eat, count_berries, count_share, count_births
    world_module.metabolise = count_molecules
    try:
        for _ in range(steps):
            cells = grazers()
            new, who = mark(cells), w.id[cells].copy()
            w.step()
            lived += np.bincount(new, minlength=2)
            total[:, 5] += np.bincount(new, ~w.alive[cells] | (w.id[cells] != who), 2)
    finally:
        world_module.metabolise = digest
    return total / np.maximum(lived, 1)[:, None], natives.enzymes.sum((1, 2)).mean()


if __name__ == "__main__":
    jobs = [(c, s, 600) for c in CONDITIONS_HERE for s in range(251, 255)]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        found = list(pool.map(income, jobs))
    print("per 1,000 cell steps".ljust(50), *[f"{n:>10}" for n in NAMES])
    for c in CONDITIONS_HERE:
        x = np.array([f[0] for j, f in zip(jobs, found) if j[0] == c]) * 1000
        for k, name in enumerate(("natives", "remember")):
            print(f"{c[14:] or '-':40} {name:9}", *[f"{v:10.1f}" for v in x[:, k].mean(0)])
        print("    molecules, natives per lineage", np.round(x[:, 0, 3]), " remember", np.round(x[:, 1, 3]),
              " food", np.round(x[:, 0, 0]), np.round(x[:, 1, 0]))
