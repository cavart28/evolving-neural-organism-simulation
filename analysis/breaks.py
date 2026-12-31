"""How soon does mutation cut the wire that lets a cell steer by what it has learnt?"""
import numpy as np
from ecosystem.minds import *
from ecosystem.genome import mutate, random_genomes
def left(g,cfg,name,gens=(1,2,5,10,20,40),n=2000):
    rng=np.random.default_rng(0); g=g[rng.integers(0,len(g),n)]; o=[]
    for k in range(1,max(gens)+1):
        g=mutate(rng,g,cfg)
        if k in gens: o.append(round(float(((g.reflex[:,TURN,LEARNT]!=0)&(g.acuity[:,LEARNT]>0)).mean()),2))
    print(f"{name:46s}",dict(zip(gens,o)))
cfg=replace(EcoConfig(),**CONDITIONS[QUICK])
for wc in (1.0,0.1):
    c=replace(cfg,wire_change=wc)
    m=mind("learns",c); left(m,c,f"hand-made learner, wire_change {wc}")
    f=random_genomes(np.random.default_rng(1),500,c,False); left(f,c,f"first cells with head start, wire_change {wc}")
