"""Hand-wired grazers: does knowing which berry is good pay?"""
import sys; sys.path.insert(0,'/home/user/wiring')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.genome import SENSORS,LEARNING,PAIN,empty,random_genomes
from ecosystem.experiment import CONDITIONS
from ecosystem.config import EcoConfig
from ecosystem.arena import pick,N_STEPS
from ecosystem.world import World
S=SENSORS.index
def cell(kind,cfg):
    g=empty(10,cfg); g.active[:,0]=True; g.body[:]=(1.2,0,0,0,0,0); g.w_out[:,0,-1]=1.5; g.w_out[:,1,-1]=-.1
    def r(n,w): g.acuity[:,S(n)]=1; g.reflex[:,1,S(n)]=w
    r("food left-right",2)
    if kind!="food only": r("berry A left-right",.7); r("berry B left-right",.7)
    if kind in("learns","knows"): r("learnt scent left-right",2.5)
    if kind=="learns": g.body[:,LEARNING]=.5; g.body[:,PAIN]=1
    return g
def run(j):
    kind,cond,s=j; cfg=replace(EcoConfig(),**CONDITIONS[cond]); rng=np.random.default_rng(s)
    H=random_genomes(np.random.default_rng(0),40,cfg,True)
    w=World(cfg,70000+s,[pick(cell(kind,cfg),60,rng,True,False),pick(H,25,rng,True,True)],reproduce=False)
    for _ in range(N_STEPS):
        if kind=="knows": w.learned[:]=-1; w.learned[:,w.water.good_kind]=1
        w.step()
    t=w.tally; b=t["good_berries"],t["bad_berries"]
    return (t["food_energy"]+t["sugar_energy"]+5*(b[0]-b[1]))/60, b[0]/60,b[1]/60, w.alive[:500].sum()
if __name__=="__main__":
    ks=("food only","all berries","learns","knows")
    J=[(k,c,s) for c in("everything","berry world") for k in ks for s in range(8)]
    with ProcessPoolExecutor(4) as p: R=np.array(list(p.map(run,J))).reshape(2,4,8,4)
    for c,x in zip(("normal","berry world"),R):
        for k,y in zip(ks,x): print(f"{c:12s}{k:12s} net food {y[:,0].mean():.0f} ±{y[:,0].std(ddof=1)/8**.5:.0f}  good {y[:,1].mean():.1f} bad {y[:,2].mean():.1f} alive {y[:,3].mean():.0f}")
