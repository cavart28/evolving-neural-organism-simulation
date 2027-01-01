"""Round 49: do hunters come to learn which prey is poisonous? Needs the populations in runs/lineages.
python3 analysis/poison_kept.py folder "condition" steps [steps ...]"""
import glob,json,sys,numpy as np
from ecosystem.experiment import _evolve
from ecosystem.genome import LEARNING,PAIN
folder,name,times=sys.argv[1],sys.argv[2],sys.argv[3:]
R=sorted([r for f in glob.glob(folder+'/**/brains*.json',recursive=True) for r in json.load(open(f))],key=lambda r:r['seed']); n=len(R)
say=lambda x:'%.2f+-%.2f'%(x.mean(),x.std(ddof=1)/n**.5)
for m in times:
    v=lambda key:np.array([r[m][key] for r in R])
    a,b=v('calm food'),v('calm food without learning'); loss=100*(1-b/a); k,kb=v('kills'),v('kills without brain')
    meal,plain,brainless=v('meal'),v('meal without learning'),v('meal without brain')
    print(m,'grazers: calm food',say(a),'without learning',say(b),'depend',(loss>=15).sum(),'of',n)
    print('  hunters: energy',say(meal),'without learning',say(plain),'without brain',say(brainless),'gain of learning',say(meal-plain),
          'depend',((meal>0)&(plain<=.85*meal)).sum(),'of',n,'better in',(meal>plain).sum())
    print('  kills',say(k),'without brain',say(kb),'real',((k>=.3)&(k>=2*kb)).sum(),'rescued',say(v('hunters rescued')))
    for key in ('meal','meal without learning','kills'): print('  ',key,v(key).round(2).tolist())
    pops=[_evolve((name,r['seed'],int(m))) for r in R]
    for s,who in enumerate(('grazer','hunter')):
        for gene,g in (('learning',LEARNING),('pain',PAIN)):
            c=np.array([p[s].body[:,g].mean() for p in pops]); print('  ',who,gene,say(c),'above half',(c>.5).sum(),c.round(2).tolist())
