"""Hand-made brains: how much is learning worth against inborn tastes, by speed of swapping?"""
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.arena import contest
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS
from ecosystem.genome import SENSORS, random_genomes
from ecosystem.implant import value_grazer
C="only berries, learns everything, head start, fair kills, no toxin eaters"
A,B=SENSORS.index("berry A left-right"),SENSORS.index("berry B left-right")
L=SENSORS.index("learnt scent left-right")
def brain(cfg,kind):
    g=value_grazer(cfg,False,kind=="learner")
    if kind!="learner":
        g.acuity[:,[L]]=0; g.reflex[:,:,L]=0
        for k in {"loves A":[A],"loves both":[A,B],"blind":[]}[kind]:
            g.acuity[:,k]=1; g.reflex[:,1,k]=2.5
    return g
def run(j):
    swap,kind,w=j; cfg=replace(EcoConfig(),**{**CONDITIONS[C],"berry_swap":float(swap)})
    h=random_genomes(np.random.default_rng(0),40,cfg,True)
    return contest((cfg,w,brain(cfg,kind)[np.zeros(10,int)],h,True,((),())))[0]
if __name__=="__main__":
    kinds=("blind","loves A","loves both","learner"); swaps=(1000,500,250,120,60)
    J=[(s,k,w) for s in swaps for k in kinds for w in range(24)]
    with ProcessPoolExecutor(4) as p: T=np.array(list(p.map(run,J))).reshape(len(swaps),len(kinds),24)
    print("swap",kinds)
    for s,t in zip(swaps,T): print(s,[f"{x.mean():.0f}±{x.std(ddof=1)/24**.5:.0f}" for x in t])
