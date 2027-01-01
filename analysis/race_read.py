"""Round 54: do poisons and antidotes chase each other? Reads files made by mimicry.py with several poisons.
python3 analysis/race_read.py folder [first step]"""
import glob
import json
import logging
import sys

import numpy as np

log = logging.getLogger(__name__)


def series(row_file: str, first: int) -> dict:
    """What one world did from step `first` on."""
    rows = [r for r in map(json.loads, open(row_file)) if r["t"] > first]
    kinds = [k for k in (1, 2, 3, 4) if f"poison_{k}" in rows[0]]
    poison = np.array([[r[f"poison_{k}"] for k in kinds] for r in rows])
    antidote = np.array([[r[f"antidote_{k}"] for k in kinds] for r in rows])
    out = {"toxic": poison.sum(1).mean(), "antidotes, sum": antidote.sum(1).mean()}
    for key in ("hunter learning", "bad_bites", "hunters", "grazers", "hunter_births", "hunter_rescued"):
        out[key] = np.mean([r[key] for r in rows])
    if len(kinds) > 1:
        top = poison.argmax(1)
        out["commonest poison replaced"] = float((np.diff(top) != 0).sum())
        # does a poison gain over the next 1,000 steps while its antidote is low, compared with the other kinds?
        gain = poison[2:] - poison[:-2]
        gain, low = (x - x.mean(1, keepdims=True) for x in (gain, -antidote[:-2]))
        out["poison gains where antidote is low"] = np.corrcoef(gain.ravel(), low.ravel())[0, 1]
        # and does an antidote rise against the poison that is common now?
        rise = antidote[2:] - antidote[:-2]
        rise, common = (x - x.mean(1, keepdims=True) for x in (rise, poison[:-2]))
        out["antidote rises where poison is common"] = np.corrcoef(rise.ravel(), common.ravel())[0, 1]
    return out


def main(folder: str, first: int = 5000) -> None:
    files = sorted(glob.glob(f"{folder}/*_*.jsonl"))
    for name in sorted({f.split("/")[-1].rsplit("_", 1)[0] for f in files}):
        worlds = [series(f, first) for f in files if f.split("/")[-1].rsplit("_", 1)[0] == name]
        log.info("%s, %d worlds", name, len(worlds))
        for key in worlds[0]:
            x = np.array([w[key] for w in worlds])
            log.info("  %-40s %.3f +- %.3f  %s", key, x.mean(), x.std(ddof=1) / len(x) ** .5, x.round(2).tolist())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main(sys.argv[1], *map(int, sys.argv[2:]))
