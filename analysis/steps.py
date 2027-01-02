"""After round M23: does each small step towards berry C pay in the calm world?   python3 analysis/steps.py

As in rivals.py, 16 worlds. Evolution gets there by single mutations: first a wire from the smell of C to a neuron that is already there,
or a new neuron that always follows C, and only then a gate that shuts it in the cold."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ARGS, sys.argv = sys.argv, [sys.argv[0], "rare-berries"]
sys.path[:0] = [str(Path(__file__).parent.parent), str(Path(__file__).parent)]
import rivals as r                                                                        # noqa: E402
from ecosystem.experiment import CONDITIONS                                               # noqa: E402
from ecosystem.genome import SENSORS                                                      # noqa: E402

sys.argv = ARGS
WORLD, N_WORLDS, OUT = "calm four berries", 16, Path("runs/exp_steps/rivals.json")
r.WORLDS |= {WORLD: CONDITIONS[WORLD]}
TWO, WARM = r.AGAINST, "and C in the warmth"


def also(neuron, weight):
    """A and B, and one wire more: from the smell of C to the day neuron (0) or the night neuron (1)."""
    def build(cfg):
        g = r.nose(a=r.DAY, b=r.NIGHT)(cfg)
        smell = SENSORS.index("food left-right")
        g.acuity[:, smell], g.w_in[:, neuron, smell] = 1, weight
        return g
    return build


r.stairs.STEPS |= {"a wire from C to the day neuron": also(0, 1), "a weak wire from C to the day neuron": also(0, .3),
                   "and C always": r.nose(a=r.DAY, b=r.NIGHT, c=r.OPEN), "and C by day": r.nose(a=r.DAY, b=r.NIGHT, c=r.DAY)}
RACES = [("a weak wire from C to the day neuron", TWO), ("a wire from C to the day neuron", TWO), ("and C always", TWO), (WARM, "and C always"), (WARM, TWO)]


def main():
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        got = [x[0] for x in pool.map(r.race, [(WORLD, *race, s) for race in RACES for s in range(N_WORLDS)])]
    x = np.array(got).reshape(len(RACES), N_WORLDS)
    for race, y in zip(RACES, x):
        logging.info("%-37s against %-22s %+.2f ± %.2f, ahead in %d of %d", *race, y.mean(), y.std(ddof=1) / N_WORLDS**.5, (y > 0).sum(), N_WORLDS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps([{"brain": a, "against": b, "gain": y.tolist()} for (a, b), y in zip(RACES, x)], indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
