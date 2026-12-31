import logging, numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, _evolve, without
from ecosystem.world import World
cfg = replace(EcoConfig(), **CONDITIONS["shells"])
def run(job):
    seed, blind = job; g, h = _evolve(("shells", 268, 30000)); g = without(g, "brain") if blind else g
    rng = np.random.default_rng(seed); w = World(cfg, 50_000+seed, [pick(g, N_GRAZERS, rng, True, False), pick(h, N_HUNTERS, rng, True, True)], reproduce=False)
    n = np.zeros(N_GRAZERS)
    crowd=[]
    for _ in range(N_STEPS):
        before = w.water.shell_alive.copy(); w.step()
        for k in np.flatnonzero(before & ~w.water.shell_alive):
            pass
    t = w.tally; return seed, blind, t["shells"], t["shell_energy"]/N_GRAZERS, (t["food_energy"]+t["sugar_energy"]+t["good_berries"]*5-t["bad_berries"]*5)/N_GRAZERS, int(w.alive[:500].sum())
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as p:
        R = list(p.map(run, [(s, b) for b in (0, 1) for s in range(12)]))
    for b in (0,1):
        a=np.array([r[2:] for r in R if r[1]==b]); print(b, a.mean(0).round(1)); print(a[:,1].round(1))
