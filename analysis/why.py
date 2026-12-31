"""Who dies of what, and what do cells live on? Marked cells against natives, 600 steps."""
import sys; sys.path.insert(0,'/home/user/frozen')
import os; os.chdir('/home/user/frozen')
import numpy as np
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.experiment import CONDITIONS,_evolve,without
from ecosystem.config import EcoConfig
from ecosystem.world import World,CAUSES
from ecosystem.implant import implant,brain,TESTS
import ecosystem.world as W
def run(j):
    c,kind,seed=j; cfg=replace(EcoConfig(),**CONDITIONS[c],mixing=False)
    nat,h=_evolve((c,seed,6000)); rng=np.random.default_rng(seed)
    if kind in("brain","memory"):
        less=without(nat,kind); g=nat[np.arange(len(nat))]; m=rng.permutation(len(g))<len(g)//2
        for f in("w_in","w_rec","w_out","reflex","pace"): getattr(g,f)[m]=getattr(less,f)[m]
        g.handicap[:]=m
    else: g=implant(rng,nat,brain(kind,cfg)); m=g.handicap; g=g[np.r_[np.flatnonzero(m).repeat(4),np.flatnonzero(~m)[:len(g)//2]]]
    w=World(cfg,7000+seed,[g,h]); start=w.genes.handicap[w.alive&~w.is_hunter].mean()
    d=Counter(); time=np.zeros(2); src=np.zeros((2,3)); old=w._kill
    def kill(s,cause):
        for x in s[~w.is_hunter[s]]: d[(int(w.genes.handicap[x]),CAUSES[cause])]+=1
        old(s,cause)
    w._kill=kill; met=W.metabolise
    box={}
    def spy(o,e):
        r=met(o,e); i=np.flatnonzero(w.alive); q=w.genes.handicap[i]; z=~w.is_hunter[i]
        box['n'],box['m']=z&~q,z&q; box['r']=r[1]; return r
    W.metabolise=spy
    for _ in range(600):
        w.step(); nt,mk=box['n'],box['m']; time+=nt.sum(),mk.sum()
        src[0,0]+=box['r'][nt].sum()*cfg.uptake; src[1,0]+=box['r'][mk].sum()*cfg.uptake
    s=w.summary(); r=w.ranges[0]
    return [start,w.genes.handicap[r[w.alive[r]]].mean(),*(1000*d[(k,x)]/max(time[k],1) for k in(0,1) for x in("starved","poisoned","burned","eaten","frozen")),*(1000*src[:,0]/np.maximum(time,1)),*(1000*s[k] for k in("food_energy","sugar_energy","chem_energy"))]
if __name__=="__main__":
    J=[(c,k,s) for c in("no side senses","berry world") for k in("brain","memory",*TESTS[c]) for s in range(251,255)]
    with ProcessPoolExecutor(4) as p: R=np.array(list(p.map(run,J))).reshape(-1,4,17)
    print("start end | native deaths/1000 steps: starve poison burn eaten frozen | marked | chem native marked | food sugar chem (all grazers)")
    for j,x in zip(J[::4],R): print(f"{j[0][:14]:14s} {j[1]:17s}",np.round(x.mean(0),2).tolist(),'ends',np.round(x[:,1],2).tolist())
