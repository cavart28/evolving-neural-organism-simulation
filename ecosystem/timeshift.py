"""Is there an arms race, and is it one of bodies or of behaviour?

Each lineage is saved at several moments. Then the grazers of every moment meet the hunters of every
moment, from their past, present and future, once in their own bodies and once all in equal bodies, so
that only behaviour counts.
Run with: python3 -m ecosystem.timeshift   (about an hour on 4 cores)
"""
import argparse
import json
import logging
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

import numpy as np

from .arena import contest
from .config import EcoConfig
from .danger import CONDITION
from .experiment import CONDITIONS
from .genome import ARMOUR, SPEED, SPIKE
from .world import World

log = logging.getLogger(__name__)


def meet_all(job) -> dict:
    """One lineage. Tables have the moment of the grazers as rows and that of the hunters as columns."""
    condition, seed, moments, n_worlds = job
    cfg = replace(EcoConfig(), **CONDITIONS[condition])
    world, saved = World(cfg, seed), []
    for moment in moments:
        while world.t < moment:
            world.step()
        saved.append([world.genes[r[world.alive[r]]] for r in world.ranges])
    out = {"seed": seed, "moments": list(moments)}
    for name, column in (("speed", SPEED), ("spike", SPIKE), ("armour", ARMOUR)):
        for k, species in enumerate(("grazer", "hunter")):
            out[f"{species} {name}"] = [float(pair[k].body[:, column].mean()) for pair in saved]
    for bodies, same_body in (("own bodies", False), ("equal bodies", True)):
        table = np.array([[np.mean([contest((cfg, w, g, h, same_body, ((), ()))) for w in range(n_worlds)], 0)
                           for _, h in saved] for g, _ in saved])
        out[f"food, {bodies}"], out[f"eaten, {bodies}"] = table[..., 0].tolist(), table[..., 1].tolist()
    return out


def report(done):
    for key in [k for k in done[0] if k not in ("seed", "moments")]:
        table = np.mean([r[key] for r in done], 0)
        log.info("%s, mean of %d lineages", key, len(done))
        for line in np.atleast_2d(table):
            log.info("   %s", " ".join(f"{x:7.2f}" for x in line))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="runs/timeshift")
    p.add_argument("--condition", default=CONDITION)
    p.add_argument("--seeds", type=int, default=8)
    p.add_argument("--first-seed", type=int, default=291)
    p.add_argument("--moments", type=int, nargs="+", default=[6000, 12000, 18000, 24000, 30000])
    p.add_argument("--worlds", type=int, default=2)
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()
    out, done = Path(a.out), []
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(a.condition, s, sorted(a.moments), a.worlds) for s in range(a.first_seed, a.first_seed + a.seeds)]
    with ProcessPoolExecutor(a.workers) as pool:
        for f in as_completed([pool.submit(meet_all, j) for j in jobs]):
            done.append(f.result())
            done.sort(key=lambda r: r["seed"])
            (out / "timeshift.json").write_text(json.dumps(done, indent=1))
    report(done)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
