"""Body or brain? Hunters in 300-step worlds with 300 evolved grazers."""
import sys; sys.path.insert(0,'/home/user/frozen'); sys.path.insert(0,'/tmp/claude-0/s/238571743880/scratchpad')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from ecosystem.config import EcoConfig
from ecosystem.world import World
from ecosystem.experiment import without
from invade import load, files
import hand
B=EcoConfig(); START=(1,.7,0,0,0,0)
K=["evolved body + brain","evolved body, no brain","start body + evolved brain","start body, no brain","start body + hand-wired","evolved body + hand-wired","long spikes only + hand-wired"]
def run(j):
    k,f,q=j; G,H=load(f); rng=np.random.default_rng(q); h=H[rng.choice(len(H),60)]
    if "no brain" in k: h=without(h,"brain")
    if "hand" in k:
        x=hand.hand("vibration left-right",1.)[np.zeros(60,int)]; x.body[:]=h.body; x.enzymes[:]=h.enzymes; h=x
    if k.startswith("start"): h.body[:]=START; h.enzymes[:]=0
    if k.startswith("long"): h.body[:]=START; h.body[:,1]=2.5
    w=World(B,q,[G[rng.choice(len(G),300)],h],reproduce=False)
    for _ in range(300): w.step()
    r=w.ranges[1][:60]; return w.kills[r].mean(), w.alive[r].mean(), H.body[:,1].mean(),H.body[:,0].mean()
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        for k in K:
            x=np.array(list(p.map(run,[(k,f,q) for f in files for q in range(6)]))); print(f"{k:32s} kills {x[:,0].mean():.2f} ±{x[:,0].std(ddof=1)/24**.5:.2f}  alive {100*x[:,1].mean():.0f}%   by lineage {x[:,0].reshape(4,6).mean(1).round(2)}",flush=True)
        print("evolved spike",x[:,2].reshape(4,6).mean(1).round(2),"speed",x[:,3].reshape(4,6).mean(1).round(2))
