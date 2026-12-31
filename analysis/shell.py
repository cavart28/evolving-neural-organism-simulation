"""Hand-wired grazers in the shell world: does staying and hammering pay?"""
import sys; sys.path.insert(0,'/home/user/wiring')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.genome import SENSORS,empty,random_genomes
from ecosystem.experiment import CONDITIONS
from ecosystem.config import EcoConfig
from ecosystem.arena import pick
from ecosystem.world import World
S=SENSORS.index; cfg=replace(EcoConfig(),**CONDITIONS["shells"])
def cell(kind):
    g=empty(10,cfg); g.active[:,0]=True; g.body[:]=(1.2,0,0,0,0,0); g.w_out[:,0,-1]=1.5; g.w_out[:,1,-1]=-.1
    def r(m,n,w): g.acuity[:,S(n)]=1; g.reflex[:,m,S(n)]=w
    r(1,"food left-right",2)
    if kind!="ignores shells": r(1,"shell left-right",1)
    if kind in("strikes in passing","stays and hammers"): r(2,"shell touch",3)
    if kind=="stays and hammers": r(0,"shell touch",-2)
    if kind=="always strikes": g.w_out[:,2,-1]=2
    return g
KS=("ignores shells","goes there","strikes in passing","stays and hammers")
def run(j):
    kind,s=j; rng=np.random.default_rng(s); H=random_genomes(np.random.default_rng(0),40,cfg,True)
    w=World(cfg,70000+s,[pick(cell(kind),60,rng,True,False),pick(H,25,rng,True,True)],reproduce=False)
    for _ in range(600): w.step()
    t=w.tally; return t["food_energy"]/60,t["shell_energy"]/60,(t["food_energy"]+t["shell_energy"]+t["sugar_energy"])/60,w.alive[:500].sum()
if __name__=="__main__":
    with ProcessPoolExecutor(3) as p: R=np.array(list(p.map(run,[(k,s) for k in KS for s in range(8)]))).reshape(4,8,4)
    for k,y in zip(KS,R): print(f"{k:20s} food {y[:,0].mean():.0f} shells {y[:,1].mean():.0f} total {y[:,2].mean():.0f} ±{y[:,2].std(ddof=1)/8**.5:.0f} alive {y[:,3].mean():.0f}")
