"""Round 46: how much learning is enough? Food of the evolved grazers with their learning gene set to fixed values.
Four parts: python3 analysis/dose.py 0..3. Needs the populations in runs/lineages."""
import sys,json,numpy as np
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS,QUICK,_evolve,contest,without
from ecosystem.genome import LEARNING
DOSES=(0,.03,.06,.12,.25,.5,1.0)
name=QUICK+', plastic'; cfg=replace(EcoConfig(),**CONDITIONS[name])
def dosed(g,x):
    body=g.body.copy(); body[:,LEARNING]=x; return replace(g,body=body)
for seed in range(281+int(sys.argv[1]),297,4):
    g,h=_evolve((name,seed,30000))[:2]; h=without(h,'brain')
    row=[np.mean([contest((cfg,100*seed+w,dosed(g,x) if x is not None else g,h,True,((),())))[0] for w in range(3)]) for x in (None,)+DOSES]
    print(json.dumps([seed]+row),flush=True)
