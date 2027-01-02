"""After round M20: who lives on what others leave?   python3 analysis/leftovers.py [side-dish | harm | vitamins]

Hand-made grazers breed in one world, as in rivals.py: cells that swim blindly against cells that know two or four berries."""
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
from ecosystem.experiment import CONDITIONS, rarer                                        # noqa: E402

sys.argv = ARGS
SIDE, HARM, N_WORLDS = ARGS[1:] == ["side-dish"], ARGS[1:] == ["harm"], 8
VITAMINS = ARGS[1:] == ["vitamins"]
OUT = Path("runs/exp_side_dish/rivals.json" if SIDE else "runs/exp_harm/rivals.json" if HARM else "runs/exp_vitamins/rivals.json" if VITAMINS else "runs/exp_rare_berries/leftovers.json")
TWO, BLIND, C, FOUR = r.AGAINST, "swims blindly", "and C in the warmth", "all four at the right time"
r.stairs.STEPS["follows A and B"] = r.nose(a=r.OPEN, b=r.OPEN)
DAYS = "day and night, stairs, gates, few senses, no reflexes"
r.WORLDS |= {"two berries": CONDITIONS[DAYS], "two berries, 3 times rarer": rarer(DAYS, 3),
             **{f"side dish, {k} twelfths": CONDITIONS["four berries"] | {"more_share": k / 12} for k in (2, 4)},
             **{f"four berries, harm {k}": CONDITIONS["four berries"] | {"berry_harm": float(k)} for k in (3, 5)},
             **{f"vitamins, {k} times more": CONDITIONS["vitamins"] | {"vitamins": float(k)} for k in (1, 2)}}
RACES = [("1 times rarer", FOUR, BLIND), ("2 times rarer", FOUR, BLIND), ("two berries", TWO, BLIND), ("two berries, 3 times rarer", TWO, BLIND),
         ("two berries", TWO, "follows A and B")]
if SIDE:
    RACES = [(f"side dish, {k} twelfths", *pair) for k in (2, 4) for pair in ((TWO, BLIND), (C, TWO), (FOUR, TWO))]

if HARM:
    RACES = [(f"four berries, harm {k}", *pair) for k in (3, 5) for pair in ((TWO, BLIND), (C, TWO), (FOUR, C))]
if VITAMINS:
    RACES = [(f"vitamins, {k} times more", *pair) for k in (1, 2) for pair in ((TWO, BLIND), (C, TWO), (FOUR, C))]


def main():
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        got = [x[0] for x in pool.map(r.race, [(*race, s) for race in RACES for s in range(N_WORLDS)])]
    x = np.array(got).reshape(len(RACES), N_WORLDS)
    for race, y in zip(RACES, x):
        logging.info("%-27s %-27s against %-21s %+.2f ± %.2f, ahead in %d of %d", *race, y.mean(), y.std(ddof=1) / N_WORLDS**.5, (y > 0).sum(), N_WORLDS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps([{"world": a, "brain": b, "against": c, "gain": y.tolist()} for (a, b, c), y in zip(RACES, x)], indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
