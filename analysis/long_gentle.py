"""Round 45: does learning last over 100,000 steps? Needs the populations in runs/lineages."""
import json,glob,numpy as np
from ecosystem.experiment import _evolve,QUICK
from ecosystem.minds import TURN,LEARNT
from ecosystem.genome import SENSORS,LEARNING
L=lambda p:sorted([r for f in glob.glob(p) for r in json.load(open(f))],key=lambda r:r['seed'])
R=L('runs/exp39/*.json'); old=L('runs/exp37/a/*.json')
print('first 30,000 steps as in round 43:',[{k:v for k,v in a['30000'].items() if not k.startswith('past') and k!='hunters rescued'}=={k:v for k,v in b['30000'].items() if not k.startswith('past') and k!='hunters rescued'} for a,b in zip(R,old)])
for m in (30000,60000,100000):
    o=[r[str(m)] for r in R]; f=lambda k:np.array([x[k] for x in o])
    a,b=f('calm food'),f('calm food without learning'); l=100*(1-b/a); k,kb=f('kills'),f('kills without brain')
    P=[_evolve((QUICK+', gentle rewiring',r['seed'],m))[0] for r in R]
    s=[g.reflex[:,TURN,LEARNT]*g.acuity[:,LEARNT] for g in P]
    print(m,'calm %.1f/%.1f food %.1f/%.1f loss %.1f+-%.1f dep %d kills %.2f/%.2f real %d'%(a.mean(),b.mean(),f('food').mean(),f('food without brain').mean(),l.mean(),l.std(ddof=1)/8**.5,(l>=15).sum(),k.mean(),kb.mean(),((k>=.3)&(k>=2*kb)).sum()))
    print('  loss',l.round().astype(int).tolist()); print('  calm',a.round().astype(int).tolist()); print('  wire %',[round(100*(x>0).mean()) for x in s],'strength',[round(float(x.mean()),2) for x in s])
    print('  learning gene',[round(float(g.body[:,LEARNING].mean()),2) for g in P],'wires',[round(float(g.wires.mean())) for g in P],'neurons',[round(float(g.size.mean()),1) for g in P],'n',[len(g) for g in P])
    # the level sense and routes through neurons
    lv=SENSORS.index('learnt scent level')
    print('  via neurons side/level %',[(round(100*float(((g.w_in[:,:,LEARNT]!=0).any(1)&(g.acuity[:,LEARNT]>0)).mean())),round(100*float(((g.w_in[:,:,lv]!=0).any(1)&(g.acuity[:,lv]>0)).mean()))) for g in P])
    print('  kills',k.round(2).tolist())
