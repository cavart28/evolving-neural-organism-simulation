from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS
from ecosystem.world import World
C="only berries, learns everything, head start, fair kills, no toxin eaters"
V={"swap 60":dict(berry_swap=60.),"swap 60 growth 36":dict(berry_swap=60.,berry_growth=36.,n_berries=3600),"kept":dict(keep_experience=True),"as is":{}}
def run(j):
    n,s=j; w=World(replace(EcoConfig(),**{**CONDITIONS[C],**V[n]}),s); out=[]
    while w.t<4000:
        w.step()
        if w.t%1000==0: r=w.summary(); out.append((int(r["grazers"]),int(r["hunters"]),int(r["grazer_lifespan"]),int(r["grazer_rescued"])))
    return j,out
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        for x in p.map(run,[(n,s) for n in V for s in (281,282)]): print(*x)
