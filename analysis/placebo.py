"""Placebo test: is the share biased, and how much does it depend on which half is labelled?"""
import sys; sys.path.insert(0,'/home/user/frozen')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.experiment import _evolve
from ecosystem.world import World
from ecosystem.config import EcoConfig
def run(j):
    k,w,flip=j; seed=500000+1000*k+w; founders=_evolve(("everything",61+k,12000)); rng=np.random.default_rng(seed)
    m=[replace(g,handicap=(rng.permutation(len(g))<len(g)/2)^flip) for g in founders]
    W=World(EcoConfig(),seed,m,handicap="nothing")
    for _ in range(1500): W.step()
    return [float(1-W.genes.handicap[r[W.alive[r]]].mean()) for r in W.ranges]
if __name__=="__main__":
    J=[(k,w,f) for k in range(8) for w in range(3) for f in(False,True)]
    with ProcessPoolExecutor(4) as p: t=np.array(list(p.map(run,J))).reshape(8,3,2,2)
    print("grazer",t[...,0].round(2).tolist());print("sum of pair",t.sum(2).mean((0,1)))
    print("single-world sd",t[:,:,0].std((0,1)))
