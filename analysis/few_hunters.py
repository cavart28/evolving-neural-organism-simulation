"""Round 56: what if hunters may become few? Makes and reads the worlds.
python3 analysis/few_hunters.py make folder      makes all worlds, 4 at a time
python3 analysis/few_hunters.py read folder"""
import json
import logging
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

log = logging.getLogger(__name__)
SMELLING = "CONDITIONS[QUICK + ', plastic, smelling poisons']"
WORLDS = {"large": f"{SMELLING} | CONDITIONS[QUICK + ', large'] | dict(min_hunters=40)",
          "ten": f"{SMELLING} | dict(min_hunters=10)",
          "forty": SMELLING}


def make(folder: Path, seeds=(1, 2, 3, 4), steps: int = 20_000) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [["python3", "analysis/mimicry.py", str(s), str(steps), "learn", setting, str(folder / f"{name}_{s}.jsonl")]
            for name, setting in WORLDS.items() for s in seeds]
    with ThreadPoolExecutor(4) as pool:
        for done in pool.map(subprocess.run, jobs):
            done.check_returncode()


def world(file: Path, first: int) -> dict:
    rows = [r for r in map(json.loads, file.open()) if r["t"] > first]
    v = {k: np.array([r[k] for r in rows]) for k in ("hunters", "toxic", "grazers", "hunter_births", "hunter_rescued", "hunter learning",
                                                     "bad_bites", "grazer_eaten")}
    out = {k: x.mean() for k, x in v.items()} | {"hunters, lowest": v["hunters"].min(), "hunters, highest": v["hunters"].max(),
                                                 "poison, lowest": v["toxic"].min(), "poison, highest": v["toxic"].max()}
    out["poison rises when hunters are many"] = np.corrcoef(v["hunters"][:-2], v["toxic"][2:] - v["toxic"][:-2])[0, 1]
    out["hunters fall when poison is common"] = np.corrcoef(v["toxic"][:-2], v["hunters"][2:] - v["hunters"][:-2])[0, 1]
    return out


def read(folder: Path, first: int = 5000) -> None:
    for name in WORLDS:
        found = [world(f, first) for f in sorted(folder.glob(f"{name}_*.jsonl"))]
        log.info("%s, %d worlds", name, len(found))
        for key in found[0]:
            x = np.array([w[key] for w in found])
            log.info("  %-36s %.2f +- %.2f  %s", key, x.mean(), x.std(ddof=1) / len(x) ** .5, x.round(2).tolist())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"make": make, "read": read}[sys.argv[1]](Path(sys.argv[2]))
