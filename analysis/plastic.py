"""Round 46: are plastic synapses as good as a hand-made wire? Run four parts: python3 analysis/plastic.py 0..3"""
import sys,numpy as np
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS,QUICK,contest,without
from ecosystem.genome import random_genomes,PAIN,LEARNING
from ecosystem.implant import value_grazer
k=int(sys.argv[1]); base=CONDITIONS[QUICK]; cfg=replace(EcoConfig(),**base); a=[]
rep=lambda g:g[np.zeros(60,int)]
for s in range(k,40,4):
    h=without(random_genomes(np.random.default_rng(s),30,cfg,True),'brain')
    wire,none=rep(value_grazer(cfg,knows=False,learns=True)),rep(value_grazer(cfg,knows=False,learns=False))
    same=replace(none,body=wire.body.copy())
    row=[]
    for g,p in ((wire,0),(none,0),(same,1.0),(same,2.5),(same,6.0)):
        row.append(contest((replace(cfg,plastic=p),s,g,h,True,((),())))[0])
    a.append(row)
print(repr(np.array(a).tolist()))
