"""What happens to implanted learners after they boom?"""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, _evolve
from ecosystem.implant import brain, implant, TESTS
from ecosystem.world import World, CAUSES
C=[c for c in TESTS if "quick" in c][0]
def run(j):
    seed,ws=j; n,h=_evolve((C,seed,30000)); cfg=replace(EcoConfig(),**CONDITIONS[C],mixing=False)
    w=World(cfg,40_000+ws,[implant(np.random.default_rng(ws),n,brain("born blank, learns",cfg)),h]); R=w.ranges[0]; out=[]; died={}
    old=w._kill
    def kill(slots,cause):
        s=slots[slots<500]
        for m in w.genes.handicap[s]: died[(bool(m),cause)]=died.get((bool(m),cause),0)+1
        return old(slots,cause)
    w._kill=kill
    while w.t<1200:
        w.step()
        if w.t%50==0:
            a=R[w.alive[R]]; m=w.genes.handicap[a]; f=lambda k,x: round(float(x[k].mean()),2) if k.any() else 0
            out.append((w.t,int(m.sum()),int((~m).sum()),int(w.alive[w.ranges[1]].sum()),w.water.good_kind,int((w.water.berry_alive&(w.water.berry_kind==w.water.good_kind)).sum()),int((w.water.berry_alive&(w.water.berry_kind!=w.water.good_kind)).sum()),dict(sorted(((("L" if k[0] else "N")+str(k[1])[:6]),v) for k,v in died.items())))); died.clear()
    return j,len(n),out
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        for j,n,o in p.map(run,[(282,28201),(283,28301),(286,28601),(281,28100)]):
            print(j,"natives",n,"| t learners natives hunters goodkind goodberries badberries deaths")
            for x in o: print("  ",*x)
