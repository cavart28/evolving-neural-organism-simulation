import sys; sys.path.insert(0,'/home/user/frozen'); sys.path.insert(0,'/tmp/claude-0/s/238571743880/scratchpad')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace,fields
from ecosystem.config import EcoConfig
from ecosystem.genome import random_genomes, Genomes
from ecosystem.world import World
import hand
cfg=EcoConfig()
# lineages cached under the older source: load by file, newest four before today's change
import glob,os
files=sorted(glob.glob('/home/user/frozen/runs/lineages/*.npz'),key=os.path.getmtime)[-4:]
def load(f):
    with np.load(f) as z: return [Genomes(**{x.name:z[f"{s}/{x.name}"] for x in fields(Genomes)}) for s in("grazer","hunter")]
def rare(j):
    f,q=j; G,_=load(f); rng=np.random.default_rng(q)
    H=random_genomes(rng,60,cfg,True); h=hand.hand("vibration left-right",1.)[np.arange(20)]; h.body[:]=(1,.7,0,0,0,0)
    mix=Genomes(*(np.concatenate([getattr(a,x.name) for a in(H,h)]) for x in fields(Genomes)))
    w=World(replace(cfg,max_hunters=180),q,[G[rng.choice(len(G),300)],mix],reproduce=False)
    r=w.ranges[1]
    for _ in range(300): w.step()
    k=w.kills[r]; e=np.where(w.alive[r],w.energy[r],0)
    return k[:60],k[60:80],w.alive[r][:60],w.alive[r][60:80]
def invade(j):
    f,q,n=j; G,H=load(f); rng=np.random.default_rng(q)
    h=hand.hand("vibration left-right",1.)[np.arange(max(n,1))][:n]; h.body[:]=(1,.7,0,0,0,0); h.hue[:]=.5; h.handicap[:]=True
    H=H[rng.choice(len(H),10)]
    m=Genomes(*(np.concatenate([getattr(a,x.name) for a in(H,h)]) for x in fields(Genomes)))
    w=World(cfg,q,[G[rng.choice(len(G),300)],m]); out=[]
    for t in range(3000):
        w.step()
        if t%500==499:
            r=w.ranges[1]; a=r[w.alive[r]]; out.append((len(a),round(float(w.genes.handicap[a].mean()),2)))
    return out
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        R=list(p.map(rare,[(f,q) for f in files for q in range(5)]))
        a=np.concatenate([r[0] for r in R]);b=np.concatenate([r[1] for r in R]); s=np.concatenate([r[2] for r in R]);t=np.concatenate([r[3] for r in R])
        print("300 steps. random: kills %.2f, alive %.0f%%, with >=3 kills %.1f%%, max %d of %d | hand: kills %.2f alive %.0f%%, >=3 kills %.0f%%"%(a.mean(),100*s.mean(),100*(a>=3).mean(),a.max(),len(a),b.mean(),100*t.mean(),100*(b>=3).mean()),flush=True)
        for n in(1,5):
            for r in p.map(invade,[(f,q,n) for f in files for q in(1,2)]): print("planted",n,r,flush=True)
