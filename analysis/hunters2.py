"""Which settings let hunters live without help? Prints hunters and rescues, last 4000 of 6000 steps."""
import sys; sys.path.insert(0,'/home/user/frozen')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.world import World
from ecosystem.config import EcoConfig
V={"meat30":{"corpse_energy":30.}, "meat small":{"corpse_energy":20.,"hunter_divide_energy":45.,"hunter_start_energy":30.},"now":{}, "cheap":{"hunter_base_cost":.05}, "meat":{"corpse_energy":20.}, "both":{"hunter_base_cost":.05,"corpse_energy":20.},
   "more grazers":{"food_growth":6.0,"max_grazers":500}, "warm":{"cold_drain":.06}, "small":{"hunter_divide_energy":45.,"hunter_start_energy":30.}}
def run(j):
    k,s=j; w=World(replace(EcoConfig(),**V[k]),s); rows=[]
    while w.t<6000:
        w.step()
        if w.t%500==0: rows.append(w.summary())
    late=rows[4:]; m=lambda x:np.mean([r[x] for r in late])
    return k,s,m("grazers"),m("hunters"),sum(r["hunter_rescued"] for r in late),sum(r["grazer_rescued"] for r in late),rows[-1]["hunter_generation"],sum(r["hunter_starved"] for r in late),sum(r["hunter_frozen"] for r in late),sum(r["hunter_births"] for r in late)
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as p:
        for r in p.map(run,[(k,s) for k in (sys.argv[2:] or V) for s in (4,5,6,7)]): print("%-13s seed %d grazers %4.0f hunters %4.0f rescued h %3d g %3d gen %3.0f starved %d frozen %d births %d"%r,flush=True)
