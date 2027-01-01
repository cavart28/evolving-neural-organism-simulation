"""Do hunters use what they learn? Kills with and without their learning gene, against the grazers of their own world.
Four parts: python3 analysis/hunters_learn.py 0..3 "condition" steps. Needs the populations in runs/lineages."""
import sys,json,numpy as np
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS,TESTED_IN,_evolve,contest,without
from ecosystem.genome import LEARNING
part,name,steps=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]); cfg=replace(EcoConfig(),**CONDITIONS[TESTED_IN.get(name,name)])
def no_learning(g):
    body=g.body.copy(); body[:,LEARNING]=0; return replace(g,body=body)
for seed in range(281+part,289,4):
    g,h=_evolve((name,seed,steps))[:2]
    row=[np.mean([contest((cfg,100*seed+w,a,b,True,((),())))[2] for w in range(10)]) for a,b in ((g,h),(g,no_learning(h)),(g,without(h,'brain')),(no_learning(g),h))]
    print(json.dumps([seed]+row),flush=True)
