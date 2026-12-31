"""1) Neurons expected from chance alone. 2) Does removing random neurons hurt?"""
import sys; sys.path.insert(0,'/home/user/wiring')
import numpy as np
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.arena import contest
from ecosystem.genome import _silence_missing
from ecosystem.__main__ import load_snapshots
rng=np.random.default_rng(0)
x=np.full(20000,3)
for g in range(1,720):
    d=rng.random(len(x)); x+= (d<.05)&(x<24); x-=(d>.95)&(x>1)
    if g in(266,418,503,718): print("chance alone, generation",g,"neurons %.1f, middle 80%%: %d-%d"%(x.mean(),*np.quantile(x,(.1,.9))))
def lesion(g,share,r):
    g=g[np.arange(len(g))]; g.active[:]&=r.random(g.active.shape)>=share; _silence_missing(g); return g
for run in("long1","long2"):
    s=load_snapshots(f"/home/user/wiring/runs/{run}/genomes.npz"); G,H=s[max(s)]
    wired=[(((g.w_out[:,:,:-1]!=0).any(1))&g.active).sum(1).mean() for g in(G,H)]
    print(run,"neurons",G.size.mean().round(1),H.size.mean().round(1),"of which reach a motor",np.round(wired,1),flush=True)
    base=None
    for share in(0,.25,.5,.75,1):
        a=np.array([contest((EcoConfig(),k,lesion(G,share,np.random.default_rng(k)),H,True,((),()))) for k in range(8)])
        b=np.array([contest((EcoConfig(),k,G,lesion(H,share,np.random.default_rng(k)),True,((),()))) for k in range(8)]) if share else a
        e=lambda v:"%.3g ±%.2g"%(v.mean(),v.std(ddof=1)/8**.5)
        print(f"  removed {share:.0%}: grazer food {e(a[:,0])}, eaten {e(a[:,1])}; hunter kills {e(b[:,2])}",flush=True)
