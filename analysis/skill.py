"""How much are brains worth? Final cells against the same cells without neurons, equal bodies."""
import sys; sys.path.insert(0,'/home/user/frozen')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.world import World
from ecosystem.arena import contest
from ecosystem.experiment import without
V={"arc .3":{}, "arc .9":{"strike_arc":.9}, "arc .9 meat 30":{"strike_arc":.9,"corpse_energy":30.}, "arc .97 meat 30":{"strike_arc":.97,"corpse_energy":30.}}
def run(j):
    k,s=j; cfg=replace(EcoConfig(),**V[k]); w=World(cfg,s); rows=[]
    while w.t<12000:
        w.step()
        if w.t%1000==0: rows.append(w.summary())
    G,H=(w.genes[r[w.alive[r]]] for r in w.ranges); late=rows[5:]
    c=lambda g,h: np.mean([contest((cfg,q,g,h,True,((),()))) for q in range(8)],0)
    a=c(G,H); b=c(without(G,"brain"),H); d=c(G,without(H,"brain"))
    return (k,s,np.mean([r["grazers"] for r in late]),np.mean([r["hunters"] for r in late]),sum(r["grazer_rescued"] for r in late),sum(r["hunter_rescued"] for r in late),a[0],b[0],a[1],b[1],a[2],d[2])
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        for r in p.map(run,[(k,s) for s in (201,202,203,204) for k in V]): print("%-16s %d grazers %3.0f hunters %3.0f rescued g%d h%d | food %.0f, no brain %.0f | eaten %.3f, no brain %.3f | kills %.3f, no brain %.3f"%r,flush=True)
