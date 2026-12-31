"""Share of good hunters (>=3 kills in 300 steps) among mutants of evolved, unskilled hunters."""
import sys; sys.path.insert(0,'/home/user/frozen'); sys.path.insert(0,'/tmp/claude-0/s/238571743880/scratchpad')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.genome import random_genomes, mutate
from ecosystem.world import World
from invade import load, files
B=EcoConfig()
V={"parents":None,"now":{},"wired senses":dict(wired_senses=True),"more senses":dict(sense_gain=.04),"more senses, wired":dict(sense_gain=.04,wired_senses=True),"more wires":dict(wire_change=4.),"all three":dict(sense_gain=.04,wired_senses=True,wire_change=4.),
"random now":{}, "random sparse":dict(start_senses=.1,start_wiring=.2),"random sparse wired":dict(start_senses=.1,start_wiring=.4)}
def run(j):
    k,f,q=j; G,H=load(f); rng=np.random.default_rng(q); c=replace(B,**(V[k] or {}))
    if k.startswith("random"): h=random_genomes(rng,100,c,True)
    else:
        h=H[rng.choice(len(H),100)]
        for _ in range(0 if k=="parents" else 5): h=mutate(rng,h,c)       # five generations
    w=World(B,q,[G[rng.choice(len(G),300)],h],reproduce=False)
    for _ in range(300): w.step()
    return w.kills[w.ranges[1]][:100]
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        for k in V:
            x=np.concatenate(list(p.map(run,[(k,f,q) for f in files for q in range(6)]))); print(f"{k:22s} kills {x.mean():.3f}  >=3: {100*(x>=3).mean():.2f}%  >=4: {100*(x>=4).mean():.2f}%  of {len(x)}",flush=True)
