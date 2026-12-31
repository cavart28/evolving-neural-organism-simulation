"""Round 44: where did the inherited rewiring rate go, and did learning last? Needs the populations in runs/lineages."""
import json,glob,numpy as np
from dataclasses import replace
from ecosystem.experiment import _evolve,QUICK
from ecosystem.minds import TURN,LEARNT
R=sorted([r for f in glob.glob('runs/exp38/*.json') for r in json.load(open(f))],key=lambda r:r['seed'])
for m in (12000,30000):
    o=[r[str(m)] for r in R]; a=np.array([x['calm food'] for x in o]); b=np.array([x['calm food without learning'] for x in o]); l=100*(1-b/a)
    k=np.array([x['kills'] for x in o]);kb=np.array([x['kills without brain'] for x in o])
    pops=[_evolve((QUICK+', evolving rewiring',r['seed'],m)) for r in R]
    care=np.array([[np.log(g.care).mean() for g in p] for p in pops])
    wire=np.array([((p[0].reflex[:,TURN,LEARNT]*p[0].acuity[:,LEARNT])>0).mean() for p in pops])
    print(m,'calm %.1f/%.1f loss %.1f+-%.1f dep %d kills %.2f/%.2f real %d wire>half %d'%(a.mean(),b.mean(),l.mean(),l.std(ddof=1)/4,(l>=15).sum(),k.mean(),kb.mean(),((k>=.3)&(k>=2*kb)).sum(),(wire>.5).sum()))
    print(' loss',l.round().astype(int).tolist()); print(' wire',(100*wire).round().astype(int).tolist())
    for s,n in enumerate(('grazer','hunter')):
        c=care[:,s]; print(' ',n,'geo mean %.2f'%np.exp(c.mean()),'ln %.2f+-%.2f sd %.2f'%(c.mean(),c.std(ddof=1)/4,c.std(ddof=1)),'below 1:',(c<0).sum(),np.exp(c).round(2).tolist())
    from numpy import corrcoef
    print(' corr ln care, loss %.2f'%corrcoef(care[:,0],l)[0,1])
    print(' size',[len(p[0]) for p in pops][:4],'generation?')
