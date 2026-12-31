"""Round 46: does learning in the synapses last, and does selection hold the gene up? Needs the populations in runs/lineages."""
import json,glob,numpy as np
from ecosystem.experiment import _evolve,QUICK
from ecosystem.genome import PAIN,LEARNING
R=sorted([r for f in glob.glob('runs/exp40/brains*.json') for r in json.load(open(f))],key=lambda r:r['seed'])
for m in (12000,30000):
    o=[r[str(m)] for r in R]; v=lambda key:np.array([x[key] for x in o])
    a,b=v('calm food'),v('calm food without learning'); l=100*(1-b/a); k,kb=v('kills'),v('kills without brain'); n=len(R)
    print(m,'calm %.1f/%.1f loss %.1f+-%.1f dep %d kills %.2f+-%.2f/%.2f real %d'%(a.mean(),b.mean(),l.mean(),l.std(ddof=1)/n**.5,(l>=15).sum(),k.mean(),k.std(ddof=1)/n**.5,kb.mean(),((k>=.3)&(k>=2*kb)).sum()))
    print(' calm',a.round().astype(int).tolist()); print(' loss',l.round().astype(int).tolist()); print(' kills',k.round(2).tolist())
    print(' brain size grazers/hunters',*[('%.0f'%v(s+'_wires').mean()) if s+'_wires' in o[0] else '-' for s in ('past grazer','past hunter')])
    pops=[_evolve((QUICK+', plastic',r['seed'],m)) for r in R]
    for s,name in enumerate(('grazer','hunter')):
        for gene,g in (('learning',LEARNING),('pain',PAIN)):
            c=np.array([p[s].body[:,g].mean() for p in pops])
            print(' ',name,gene,'mean %.2f+-%.2f'%(c.mean(),c.std(ddof=1)/n**.5),'above half',(c>.5).sum(),c.round(2).tolist())
            if s==0: print('    corr with calm food %.2f'%np.corrcoef(c,a)[0,1])
