"""Hand-wired grazers: does learning the value of every smell pay?"""
import sys; sys.path.insert(0,'/home/user/wiring')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.genome import *
from ecosystem.genome import empty
from ecosystem.experiment import CONDITIONS
from ecosystem.config import EcoConfig
from ecosystem.arena import pick
from ecosystem.world import World
S=SENSORS.index
def cell(kind,cfg):
    g=empty(10,cfg); g.active[:,0]=True; g.w_out[:,0,-1]=1.5; g.w_out[:,1,-1]=-.1
    def r(n,w): g.acuity[:,S(n)]=1; g.reflex[:,1,S(n)]=w
    if "blank" not in kind: r("food left-right",2)
    if "learn" in kind:
        if "blank" not in kind: r("berry A left-right",.7); r("berry B left-right",.7)
        r("learnt scent left-right",2.5)
        g.body[:,LEARNING]=.5; g.body[:,PAIN]=1
    return g
KINDS={"blank, ignores":{}, "food reflex":{}, "food reflex, learn berries":{}, "blank, learn all":dict(learn_everything=True),
 "food reflex, learn all":dict(learn_everything=True), "food reflex, learn all, slow habit":dict(learn_everything=True,habituation=.02),
 "food reflex, learn all, no habit":dict(learn_everything=True,habituation=0.)}
def run(j):
    kind,cond,s=j; cfg=replace(EcoConfig(),**CONDITIONS[cond],**KINDS[kind]); rng=np.random.default_rng(s)
    H=random_genomes(np.random.default_rng(0),40,cfg,True)
    w=World(cfg,70000+s,[pick(cell(kind,cfg),60,rng,True,False),pick(H,25,rng,True,True)],reproduce=False)
    for _ in range(600): w.step()
    t=w.tally; b=t["good_berries"],t["bad_berries"]; a=np.flatnonzero(w.alive[:500]); v=w.value[a]
    v=v.mean(0) if len(a) else np.zeros(15)
    if w.water.good_kind: v[[12,13]]=v[[13,12]]
    return np.r_[(t["food_energy"]+t["sugar_energy"]+5*(b[0]-b[1]))/60, b[0]/60,b[1]/60, len(a), v]
if __name__=="__main__":
    J=[(k,c,s) for c in("everything","berry world") for k in KINDS for s in range(8)]
    with ProcessPoolExecutor(4) as p: R=np.array(list(p.map(run,J))).reshape(2,len(KINDS),8,-1)
    for c,x in zip(("normal","berry world"),R):
        for k,y in zip(KINDS,x): print(f"{c:12s}{k:36s} net food {y[:,0].mean():.0f} ±{y[:,0].std(ddof=1)/8**.5:.0f}  good {y[:,1].mean():.1f} bad {y[:,2].mean():.1f} alive {y[:,3].mean():.0f}", "values",y[:,4:].mean(0).round(2) if "all" in k else "")
