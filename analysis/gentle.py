"""Round 43: is learning still worth something at the end, with gentle and with the usual rewiring?"""
import json,glob,numpy as np
L=lambda p:[r for f in sorted(glob.glob(p)) for r in json.load(open(f))]
W='runs/exp29/*quick_swaps.json'
sets={'usual old':L(W),'usual new':L('runs/exp37/[cd]/*.json'),'gentle':L('runs/exp37/[ab]/*.json')}
sets['usual all']=sets['usual old']+sets['usual new']
for n,R in sets.items():
  R=sorted(R,key=lambda r:r['seed'])
  for m in ('12000','30000'):
    a=np.array([r[m]['calm food'] for r in R]);b=np.array([r[m]['calm food without learning'] for r in R]);l=100*(1-b/a)
    k=np.array([r[m]['kills'] for r in R]);kb=np.array([r[m]['kills without brain'] for r in R])
    print(n,m,len(R),'calm %.1f/%.1f'%(a.mean(),b.mean()),'loss %.1f+-%.1f'%(l.mean(),l.std(ddof=1)/len(R)**.5),'>=15:',(l>=15).sum(),'kills %.2f/%.2f'%(k.mean(),kb.mean()),'real',((k>=.3)&(k>=2*kb)).sum(),'wires %.0f'%np.mean([r[m]['past grazer_wires'] for r in R]));print('   ',l.round().astype(int).tolist())
