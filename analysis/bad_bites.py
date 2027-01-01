"""Share of bites that go into poisonous prey, in the living world after evolution, with (1) and without (0) the hunters' learning gene.
Four parts: python3 analysis/bad_bites.py 0..3. Columns: seed, learning, share, energy bitten, births, rescues."""
import sys,json,numpy as np
from dataclasses import replace
from ecosystem.world import World
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS,QUICK,_evolve
from ecosystem.genome import LEARNING
part=int(sys.argv[1]);name=QUICK+', plastic, poison';cfg=replace(EcoConfig(),**CONDITIONS[name])
for s in range(281+part,297,4):
    for L in (1,0):
        g=_evolve((name,s,30000));h=g[1];b=h.body.copy();b[:,LEARNING]*=L
        w=World(cfg,5000+s,[g[0],replace(h,body=b)]+list(g[2:]))
        for t in range(800): w.step()
        t=dict(w.tally);r=w.summary()
        print(json.dumps([s,L,t['bad_bites']/max(t['bites'],1e-9),t['bites'],r['hunter_births'],r['hunter_rescued']]),flush=True)
