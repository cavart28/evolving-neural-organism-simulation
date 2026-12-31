"""Where do evolved hunters get their energy? Final cells of the long run, 1,000 steps."""
import sys; sys.path.insert(0,'/home/user/wiring')
import numpy as np
from ecosystem import world as W
from ecosystem.config import EcoConfig
from ecosystem.__main__ import load_snapshots
snaps=load_snapshots('/home/user/wiring/runs/long1/genomes.npz')
chem=[];meat=[]
orig=W.metabolise; fight=W.World._fight
for t in sorted(snaps)[1:]:
    w=W.World(EcoConfig(),5,list(snaps[t])); chem.clear();meat.clear()
    def f(self):
        r=fight(self); meat.append(r[1][self.is_hunter&self.alive].sum()+20*(0)); return r
    W.World._fight=f
    def m(outside,enz):
        left,e=orig(outside,enz); i=np.flatnonzero(w.alive)
        if len(e)==len(i): chem.append((e*np.minimum(1,1))[w.is_hunter[i]].sum())
        return left,e
    share=w.water.take_in
    def take(pos):
        r=share(pos); w._sh=r[2]; return r
    w.water.take_in=take
    def m2(outside,enz):
        left,e=orig(outside,enz); i=np.flatnonzero(w.alive); chem.append((w._sh*e)[w.is_hunter[i]].sum()); return left,e
    W.metabolise=m2
    kills=0
    for _ in range(1000): w.step()
    eaten=w.tally["grazer_eaten"]; c,me=sum(chem),sum(meat)+20*eaten
    print(t,"hunters",w.alive[w.ranges[1]].sum(),"toxin energy %.0f meat %.0f  toxin share %.0f%%"%(c,me,100*c/(c+me)))
    W.metabolise,W.World._fight=orig,fight
