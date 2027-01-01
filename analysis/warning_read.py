"""Round 54: does the smell of its poison protect the prey that makes it? Needs worlds with `poison_smells`, made by mimicry.py.
python3 analysis/warning_read.py folder [first step]"""
import glob
import json
import logging
import sys

import numpy as np

log = logging.getLogger(__name__)


def bites(row_file: str, first: int) -> tuple:
    """Energy bitten out of a harmless and out of a poisonous cell in 100 steps."""
    rows = [r for r in map(json.loads, open(row_file)) if r["t"] > first]
    time = {k[5:]: np.array([r[k] for r in rows]) for k in rows[0] if k.startswith("time_")}
    torn = {k: np.array([r["torn_" + k] for r in rows]) * time[k] for k in time}
    return tuple(sum(torn[k].sum() for k in time if k[1] == toxic) / sum(time[k].sum() for k in time if k[1] == toxic)
                 for toxic in "01")


def main(folder: str, first: int = 5000) -> None:
    files = sorted(glob.glob(f"{folder}/*_*.jsonl"))
    for name in sorted({f.split("/")[-1].rsplit("_", 1)[0] for f in files}):
        harmless, toxic = np.array([bites(f, first) for f in files if f.split("/")[-1].rsplit("_", 1)[0] == name]).T
        ratio = toxic / harmless
        log.info("%-12s harmless loses %.2f, poisonous %.2f, ratio %.2f (%s)", name, harmless.mean(), toxic.mean(),
                 np.exp(np.log(ratio).mean()), ratio.round(2).tolist())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main(sys.argv[1], *map(int, sys.argv[2:]))
