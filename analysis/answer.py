"""Round 69: has the prey found an answer? Hunters of the start and of the end against prey of the start and of the end.
PYTHONPATH=. python3 analysis/answer.py make runs/exp67 | read runs/exp67"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from own_ground import watch
from reach import load, settings, steering

log = logging.getLogger(__name__)
SEEDS, N_WORLDS, GROUPS = (13, 14, 15, 16), 24, ("whole",) * 6       # 90 hunters, as at home
WORLDS = {"big": "big", "usual": "plan"}                             # folder: the same world in the usual space
PAIRS = (("start", "start"), ("start", "end"), ("end", "start"), ("end", "end"))      # hunters, prey


def population(folder: Path, world: str, seed: int, when: str) -> list:
    return load(Path(f"runs/exp65/{seed}_45000.npz") if when == "start" else folder / world / f"{seed}_20000.npz")


def one(job) -> list:
    folder, world, seed, (hunters, prey), number = job
    seen = watch(settings(WORLDS[world]), population(folder, world, seed, prey)[0],
                 population(folder, world, seed, hunters)[1], seed, number, GROUPS)
    return np.sum(seen, 0).tolist()


def make(folder: Path) -> None:
    jobs = [(folder, w, s, p, n) for w in WORLDS for s in SEEDS for p in PAIRS for n in range(N_WORLDS)]
    with ProcessPoolExecutor(4) as pool:
        table = np.array(list(pool.map(one, jobs, chunksize=4)))
    table = table.reshape(len(WORLDS), len(SEEDS), len(PAIRS), N_WORLDS, -1).sum(3)
    (folder / "answer.json").write_text(json.dumps({"worlds": list(WORLDS), "pairs": PAIRS, "table": table.round(2).tolist()}))


def read(folder: Path) -> None:
    table = np.array(json.loads((folder / "answer.json").read_text())["table"])
    for world, x in zip(WORLDS, table):
        log.info("---- %s", world)
        for name, rate in (("kills per 1000 steps", 1000 * x[:, :, 5] / x[:, :, 0]), ("energy per 100 steps", 100 * x[:, :, 4] / x[:, :, 0])):
            for (hunters, prey), r in zip(PAIRS, rate.T):
                log.info("%s  hunters of the %-5s prey of the %-5s %.1f +- %.1f %s", name, hunters, prey, r.mean(),
                         r.std(ddof=1) / len(r) ** .5, r.round(1).tolist())
        for seed in SEEDS:
            rows = [json.loads(line) for line in (folder / world / f"{seed}.jsonl").open()]
            late = [r for r in rows if r["t"] > 5000]
            mean = {k: round(float(np.mean([r[k] for r in late])), 2) for k in rows[0] if k != "t"}
            x = steering(population(folder, world, seed, "end")[0])
            log.info("%d most hunters chase %.2f of the time; grazers at the end: towards %.2f away %.2f; learning of grazers at the end %.2f",
                     seed, np.mean([r["hunter chase"] > .5 for r in late]), (x > .5).mean(), (x < -.5).mean(),
                     np.mean([r["grazer_learning"] for r in rows[-3:]]))
            log.info("   %s", mean)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"make": make, "read": read}[sys.argv[1]](Path(sys.argv[2]))
