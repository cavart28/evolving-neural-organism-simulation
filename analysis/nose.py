"""Can memory beat the best reflex when no sense shows the way? Equal search effort for both."""
import sys, time; sys.path.insert(0,'/home/user/wiring')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from ecosystem.genome import SENSORS, empty, random_genomes
from ecosystem.config import EcoConfig
from ecosystem.arena import contest
one=EcoConfig(side_senses=False); two=EcoConfig()
F=SENSORS.index("food level"); S=SENSORS.index("food left-right")
def grazer(p,cfg):
    """p: thrust bias, thrust*level, turn bias, turn*level, thrust*slow, turn*slow, pace, turn*side"""
    g=empty(10,cfg); g.active[:,0]=True; g.body[:]=(1.2,0,0,0,0,0); g.acuity[:,[F,S]]=1
    g.w_in[:,0,F]=.4; g.pace[:]=p[6]
    g.w_out[:,0,-1],g.reflex[:,0,F],g.w_out[:,1,-1],g.reflex[:,1,F]=p[:4]
    g.w_out[:,0,0],g.w_out[:,1,0]=p[4]/.4,p[5]/.4; g.reflex[:,1,S]=p[7]
    return g
def run(j):
    p,cfg,seed=j
    H=random_genomes(np.random.default_rng(0),40,cfg,True)
    return contest((cfg,seed,grazer(p,cfg),H,True,((),())))[0]
def draw(rng,kind):
    p=np.r_[rng.normal(1,1),rng.normal(0,1),rng.normal(0,1),rng.normal(0,1),0,0,1,0]
    if kind=="memory": p[4:6]=rng.normal(0,1.5,2); p[6]=np.exp(rng.uniform(np.log(.03),0))
    if kind=="two noses": p[7]=rng.normal(0,1.5)
    return p
def step(rng,p,kind):
    q=p+rng.normal(0,.3,8)*(rng.random(8)<.6)
    q[6]=np.clip(p[6]*np.exp(rng.normal(0,.3)),.02,1)
    if kind!="memory": q[4:7]=0,0,1
    if kind!="two noses": q[7]=0
    return q
if __name__=="__main__":
    t=time.time()
    with ProcessPoolExecutor(4) as pool:
        for kind in ("reflex","memory","two noses"):
            cfg=two if kind=="two noses" else one; rng=np.random.default_rng(1)
            P=[draw(rng,kind) for _ in range(64)]
            for r in range(6):
                f=np.array(list(pool.map(run,[(p,cfg,1000*r+s) for p in P for s in range(3)]))).reshape(len(P),3).mean(1)
                top=[P[k] for k in np.argsort(-f)[:8]]
                if r<5: P=top+[step(rng,top[k%8],kind) for k in range(40)]
            x=np.array(list(pool.map(run,[(p,cfg,90000+s) for p in top[:4] for s in range(16)]))).reshape(4,16)
            b=x.mean(1).argmax()    # chosen on these, so test once more on fresh worlds
            y=np.array(list(pool.map(run,[(top[b],cfg,95000+s) for s in range(32)])))
            print(f"{kind:10s} food {y.mean():.0f} ±{y.std(ddof=1)/32**.5:.0f}  p={np.round(top[b],2)}  {time.time()-t:.0f}s",flush=True)
