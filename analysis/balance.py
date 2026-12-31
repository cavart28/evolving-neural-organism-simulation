"""Which change keeps the ecosystem from collapsing under good hunters?"""
import json, logging
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
import numpy as np
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS
from ecosystem.world import World
log = logging.getLogger("balance")
V = {"few hunters": {"min_hunters": 10}, "reefs": {"n_reefs": 14}, "reefs, few hunters": {"n_reefs": 14, "min_hunters": 10},
     "no bonus from corpses": {"corpse_energy": 0.0}}
KEYS = ("grazers", "hunters", "grazer_lifespan", "grazer_rescued", "hunter_rescued", "grazer_speed", "grazer_neurons", "grazer_wires", "grazer_learning", "in_reef")
def run(job):
    name, seed = job
    w = World(replace(EcoConfig(), **CONDITIONS["only berries, learns everything, head start"], **V[name]), seed); rows = []
    counts = []
    while w.t < 20000:
        w.step()
        if w.t % 100 == 0: counts.append(int(w.alive[w.ranges[0]].sum()))
        if w.t % 2000 == 0:
            r = w.summary(); r["grazers"] = float(np.mean(counts)); r["least"] = min(counts); counts = []
            rows.append({k: round(r[k], 2) for k in KEYS + ("least",)})
    return name, seed, rows
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with ProcessPoolExecutor(4) as p:
        for f in as_completed([p.submit(run, (n, s)) for s in (283, 285) for n in V]):
            n, s, rows = f.result(); log.info("%s, seed %d", n, s)
            for k in rows[0]: log.info("   %-16s %s", k, " ".join(f"{r[k]:7.1f}" for r in rows))
