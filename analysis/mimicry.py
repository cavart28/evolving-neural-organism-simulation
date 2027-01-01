"""Prey that makes its own poison: does poison spread, does a coat come to warn of it, do harmless mimics follow?
python3 analysis/mimicry.py seed steps learn|blind "{settings}" [file]. blind: hunters cannot learn."""
import sys,json,numpy as np
from dataclasses import replace
from ecosystem.world import World,coat_kinds
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS,QUICK
from ecosystem.genome import LEARNING
seed,steps,mode=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
cfg=replace(EcoConfig(),**(CONDITIONS[QUICK+', plastic, own poison']|eval(sys.argv[4])))
w=World(cfg,seed)
out=open(sys.argv[5],'w') if len(sys.argv)>5 else sys.stdout
while w.t<steps:
    if mode=='blind': w.genes.body[w.is_hunter,LEARNING]=0
    w.step()
    if w.t%500==0:
        h=w.genes.body[w.alive&w.is_hunter,LEARNING]; r=w.summary()
        row={k:r[k] for k in ('toxic','coat_b','toxic_coat_a','toxic_coat_b','bad_bites','grazers','hunters',*(x+str(k+1) for x in (['poison_','antidote_'] if cfg.antidote_sd else ['poison_']) for k in range(cfg.n_poisons)),'grazer_births','hunter_births','hunter_rescued','grazer_eaten',*(x+k for x in ('torn_','time_') for k in coat_kinds(cfg)))}
        print(json.dumps({'seed':seed,'mode':mode,'set':sys.argv[4],'t':w.t,'hunter learning':round(float(h.mean()),3) if len(h) else 0}|row),file=out,flush=True)
