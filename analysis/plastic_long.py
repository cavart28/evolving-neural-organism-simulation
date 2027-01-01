"""Round 47: do learning synapses last for 100,000 steps? Needs the populations in runs/lineages."""
import json,glob,numpy as np
from ecosystem.experiment import _evolve,QUICK
from ecosystem.genome import LEARNING
L=lambda p:sorted([r for f in glob.glob(p) for r in json.load(open(f))],key=lambda r:r['seed'])
R=L('runs/exp41/*/*.json'); old={r['seed']:r for r in L('/home/user/wiring/runs/exp40/brains*.json')}
print('first 30,000 steps as in round 46:',[r['30000']['calm food']==old[r['seed']]['30000']['calm food'] for r in R])
A={}
for m in (30000,60000,100000):
    f=lambda k:np.array([r[str(m)][k] for r in R]); se=lambda x:x.std(ddof=1)/len(x)**.5
    a,b=f('calm food'),f('calm food without learning'); l=100*(1-b/a); k,kb=f('kills'),f('kills without brain'); A[m]=a
    print(m,'calm %.1f+-%.1f/%.1f food %.1f/%.1f loss %.1f+-%.1f dep %d kills %.2f+-%.2f/%.2f real %d'%(a.mean(),se(a),b.mean(),f('food').mean(),f('food without brain').mean(),l.mean(),se(l),(l>=15).sum(),k.mean(),se(k),kb.mean(),((k>=.3)&(k>=2*kb)).sum()))
    print('  calm',a.round().astype(int).tolist(),'loss',l.round().astype(int).tolist(),'kills',k.round(2).tolist())
    P=[_evolve((QUICK+', plastic',r['seed'],m)) for r in R]
    print('  gene grazers',[round(float(p[0].body[:,LEARNING].mean()),2) for p in P],'hunters',[round(float(p[1].body[:,LEARNING].mean()),2) for p in P])
    print('  connections',[round(float(p[0].wires.mean())) for p in P],'neurons',[round(float(p[0].size.mean()),1) for p in P])
d=A[100000]-A[30000]; print('change 30,000 to 100,000: %.1f+-%.1f'%(d.mean(),d.std(ddof=1)/len(d)**.5))
