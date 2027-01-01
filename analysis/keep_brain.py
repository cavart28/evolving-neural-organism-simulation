"""Rounds M10 and M11: does evolution keep a brain with two neurons once it has one, or even build on it?

python3 analysis/keep_brain.py [0.25 0.0625 ...]   The numbers scale all mutation (round M11). Without one it is as usual.

All grazers of an evolved population by day and night get the hand-made brain of round M7. Then evolution goes on as usual.
Measured at several moments: food with and without neurons, and whether the cells still change over between day and night."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))
from night_shift import CFG, changes_over, shift                                          # noqa: E402
from ecosystem.arena import contest                                                       # noqa: E402
from ecosystem.experiment import _evolve, without                                         # noqa: E402
from ecosystem.genome import LEARNING, PAIN                                               # noqa: E402
from ecosystem.implant import MIND, brain                                                 # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

OUT, SEEDS, MOMENTS = Path("runs/exp_keep/brains_keep.json"), range(321, 329), [0, 3000, 12_000, 24_000]


# Everything that changes a child, apart from the gene for mixing with neighbours
MUTATES = ("mutation_rate", "neuron_change", "wire_change", "pace_sd", "sense_gain", "sense_sd", "body_sd", "enzyme_gain", "enzyme_sd")


def lineage(job, moments=MOMENTS, n_worlds=12) -> dict:
    seed, scale = job
    evolving = replace(CFG, **{k: scale * getattr(CFG, k) for k in MUTATES})
    g, h = _evolve(("day and night", seed, 6000))
    new = brain("day and night, neurons", CFG)
    for name in MIND:
        getattr(g, name)[:] = getattr(new, name)[0]
    g.body[:, [LEARNING, PAIN]] = new.body[0, [LEARNING, PAIN]]
    world, row = World(evolving, 70_000 + seed, [g, h]), {"seed": seed, "mutation": scale}
    for m in moments:
        while world.t < m:
            world.step()
        g, h = (world.genes[r[world.alive[r]]] for r in world.ranges)
        food = lambda x: float(np.mean([contest((CFG, k, x, h, True, ((), ())))[0] for k in range(n_worlds)]))
        found = {**shift(g, h), "without neurons": shift(without(g, "neurons"), h), "without brain": shift(without(g, "brain"), h)}
        row[str(m)] = {"food": food(g), "food without neurons": food(without(g, "neurons")), "neurons": float(g.size.mean()),
                       "wires": float(g.wires.mean()), "grazers": len(g), "changes over": changes_over(found), **found}
    return row


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    scales = [float(x) for x in sys.argv[1:]] or [1.0]
    out, done = OUT if scales == [1.0] else OUT.with_name("brains_keep_mutation.json"), []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for f in as_completed([pool.submit(lineage, (s, x)) for s in SEEDS for x in scales]):
            done.append(f.result())
            out.write_text(json.dumps(sorted(done, key=lambda r: (r["mutation"], r["seed"])), indent=1))
            r = done[-1]
            logging.info("%d, mutation %g  %s", r["seed"], r["mutation"], "   ".join(
                f"{m}: food {r[str(m)]['food']:.0f}, without neurons {r[str(m)]['food without neurons']:.0f}, {r[str(m)]['neurons']:.1f} neurons, "
                f"{r[str(m)]['wires']:.0f} wires, changes over {r[str(m)]['changes over']}" for m in MOMENTS))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
