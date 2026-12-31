"""How well does a hand-wired hunter do against evolved grazers?"""
import sys; sys.path.insert(0,'/home/user/frozen')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from ecosystem.experiment import _evolve, without
from ecosystem.genome import SENSORS, empty
from ecosystem.config import EcoConfig
from ecosystem.arena import contest
cfg=EcoConfig()
def hand(sense,gain,acuity=.8,turn=1.5):
    g=empty(40,cfg); g.active[:,0]=True; g.body[:]=(1.2,1,0,0,0,0)
    if sense:
        k=SENSORS.index(sense); g.w_in[:,0,k]=gain; g.acuity[:,k]=acuity
    g.w_out[:,1,0]=turn; g.w_out[:,0,-1]=2; g.w_out[:,2,-1]=2
    return g
def evolved(s): return _evolve(("everything",s,12000))
def run(j):
    k,h,s,q=j; G,H=evolved(s); hh={"evolved":H,"evolved, no brain":without(H,"brain")}.get(k) if h is None else hand(*h)
    return contest((cfg,s*100+q,G,hh,True,((),())))[2]
V={"evolved":None,"evolved, no brain":None,"straight":(None,0),"vibration":("vibration left-right",1.),"vibration weak wire":("vibration left-right",.3),"vibration dull":("vibration left-right",1.,.2),"scent":("rival left-right",1.),"scent weak":("rival left-right",.3)}
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        list(p.map(evolved,(221,222,223,224)))
        for k,h in V.items():
            x=np.array(list(p.map(run,[(k,h,s,q) for s in(221,222,223,224) for q in range(6)]))); print(f"{k:22s} {x.mean():.2f} ±{x.std(ddof=1)/24**.5:.2f}",flush=True)
