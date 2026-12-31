import sys,time
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS
from ecosystem.world import World
c,s=sys.argv[1],int(sys.argv[2]); t=time.time(); w=World(replace(EcoConfig(),**CONDITIONS[c]),s)
while w.t<4000:
    w.step()
    if w.t%500==0:
        r=w.summary(); print(f"{c:9s}",s,w.t,*(f"{k.replace('grazer_','')} {r[k]:.2f}" for k in("grazers","hunters","grazer_learning","grazer_pain","warmth","cell_warmth","grazer_lifespan","grazer_starved","grazer_frozen","grazer_eaten","grazer_poisoned","berries_good","hunter_rescued")),round(time.time()-t),flush=True)
