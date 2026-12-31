"""What do the grazers of the berries-only world live on, and what are they like?"""
import json, logging, sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS
from ecosystem.world import World
def run(seed):
    w = World(replace(EcoConfig(), **CONDITIONS["only berries, learns everything, head start, fair kills"]), seed); rows=[]
    while w.t < 30000:
        w.step()
        if w.t % 2000 == 0:
            r = {k: float(v) for k, v in w.summary().items() if np.ndim(v) == 0}
            g = w.genes[w.ranges[0][w.alive[w.ranges[0]]]]
            for j, n in enumerate(("speed","spike","armour","learning","pain","mixing")): r["g_"+n] = float(g.body[:, j].mean())
            r["learners"] = float((g.body[:, 3] > .02).mean()); r["t"] = w.t; rows.append(r)
            json.dump(rows, open(f"/tmp/claude-0/s/238571743880/scratchpad/fair{seed}.json", "w"))
    return seed
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as p: list(p.map(run, map(int, sys.argv[1:])))
