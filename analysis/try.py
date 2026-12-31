import sys,time
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS
from ecosystem.world import World
c,s=sys.argv[1],int(sys.argv[2]); t=time.time(); w=World(replace(EcoConfig(),**CONDITIONS[c]),s)
while w.t<5000:
    w.step()
    if w.t%1000==0:
        r=w.summary(); print(f"{c:16s}",s,w.t,*(f"{k} {r[k]:.2f}" for k in("grazers","hunters","grazer_learning","berries","berries_good","grazer_lifespan")),w.water.berry_alive.sum(),round(time.time()-t),flush=True)
