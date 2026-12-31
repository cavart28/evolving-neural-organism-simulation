import sys; sys.path.insert(0,'/home/user/wiring')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from ecosystem.config import EcoConfig
from ecosystem.arena import contest
from ecosystem.genome import _silence_missing
from ecosystem.__main__ import load_snapshots
s=load_snapshots("/home/user/wiring/runs/long2/genomes.npz"); G,H=s[max(s)]
def lesion(g,share,k):
    r=np.random.default_rng(k); g=g[np.arange(len(g))]; g.active[:]&=r.random(g.active.shape)>=share; _silence_missing(g); return g
def run(j):
    who,share,k=j
    return contest((EcoConfig(),k,lesion(G,share,k) if who==0 else G,lesion(H,share,k) if who else H,True,((),())))
if __name__=="__main__":
    C=[(0,0)]+[(w,q) for w in(0,1) for q in(.5,.75,1)]
    with ProcessPoolExecutor(4) as p: t=np.array(list(p.map(run,[(*c,k) for c in C for k in range(12)]))).reshape(len(C),12,3)
    for c,a in zip(C,t): print(["grazers","hunters"][c[0]],"removed",c[1]," food %.0f ±%.0f eaten %.3f ±%.3f kills %.3f ±%.3f"%sum(((a[:,i].mean(),a[:,i].std(ddof=1)/12**.5) for i in range(3)),()))
