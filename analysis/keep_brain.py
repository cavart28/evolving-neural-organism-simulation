"""Round M10: does evolution keep a brain with two neurons once it has one, or even build on it?   python3 analysis/keep_brain.py

All grazers of an evolved population by day and night get the hand-made brain of round M7. Then evolution goes on as usual.
Measured at several moments: food with and without neurons, and whether the cells still change over between day and night."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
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


def lineage(seed, moments=MOMENTS, n_worlds=12) -> dict:
    g, h = _evolve(("day and night", seed, 6000))
    new = brain("day and night, neurons", CFG)
    for name in MIND:
        getattr(g, name)[:] = getattr(new, name)[0]
    g.body[:, [LEARNING, PAIN]] = new.body[0, [LEARNING, PAIN]]
    world, row = World(CFG, 70_000 + seed, [g, h]), {"seed": seed}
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
    done = []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        for f in as_completed([pool.submit(lineage, s) for s in SEEDS]):
            done.append(f.result())
            OUT.write_text(json.dumps(sorted(done, key=lambda r: r["seed"]), indent=1))
            r = done[-1]
            logging.info("%d  %s", r["seed"], "   ".join(
                f"{m}: food {r[str(m)]['food']:.0f}, without neurons {r[str(m)]['food without neurons']:.0f}, {r[str(m)]['neurons']:.1f} neurons, "
                f"{r[str(m)]['wires']:.0f} wires, changes over {r[str(m)]['changes over']}" for m in MOMENTS))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
