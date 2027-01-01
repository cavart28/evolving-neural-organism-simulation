"""Round 50: reads runs/exp44 (or another folder) made by mimicry.py. Periods of 500 steps, from step 5,000 on.
python3 analysis/mimicry_read.py [folder]"""
import sys,json,glob,numpy as np
folder=sys.argv[1] if len(sys.argv)>1 else 'runs/exp44'
def world(f):
    R=[r for r in map(json.loads,open(f)) if r['t']>5000]; out={k:np.mean([r[k] for r in R]) for k in ('toxic','bad_bites','hunter learning','hunters','grazers','hunter_births','hunter_rescued')}
    time=np.array([[r['time_'+k] for k in ('a0','a1','b0','b1')] for r in R]).reshape(-1,2,2)       # period, coat, harmless/toxic
    torn=np.array([[r['torn_'+k] for k in ('a0','a1','b0','b1')] for r in R]).reshape(-1,2,2)*time/100
    n=time.sum(2); share=time[:,:,1]/np.maximum(n,1); rare=n.min(1)/n.sum(1); both=rare>.05
    p=time[:,:,1].sum(1)/n.sum(1)
    # how much the coat tells about poison: 0 nothing, 1 all
    tells=((n*(share-p[:,None])**2).sum(1)/n.sum(1))/np.maximum(p*(1-p),1e-9)
    out['two coats']=both.mean(); out['gap']=np.abs(share[:,0]-share[:,1])[both].mean() if both.any() else np.nan; out['tells']=tells.mean()
    worst=share.argmax(1); k=np.arange(len(R)); ok=both&(time[:,:,0].min(1)>2000)
    for s,name in enumerate(('harmless','toxic')):
        ok_=both&(time[:,:,s].min(1)>2000)
        for c,coat in ((worst,'warning coat'),(1-worst,'plain coat')):
            out[name+', '+coat]=100*torn[k,c,s][ok_].sum()/max(time[k,c,s][ok_].sum(),1) if ok_.any() else np.nan
    out['periods compared']=ok.sum()
    return out
W={m:[world(f'{folder}/{m}_{s}.jsonl') for s in range(1,13)] for m in ('learn','blind')}
for key in W['learn'][0]:
    a,b=(np.array([w[key] for w in W[m]]) for m in ('learn','blind')); e=lambda x:np.nanstd(x,ddof=1)/np.isfinite(x).sum()**.5
    print('%-24s learn %.3f+-%.3f  blind %.3f+-%.3f  difference %.3f+-%.3f'%(key,np.nanmean(a),e(a),np.nanmean(b),e(b),np.nanmean(a)-np.nanmean(b),e(a-b)))
for m in W:
    r=np.array([w['harmless, warning coat']/w['harmless, plain coat'] for w in W[m]]); t=np.array([w['toxic, warning coat']/w['harmless, warning coat'] for w in W[m]])
    print(m,'mimic loses less in',(r<1).sum(),'of',np.isfinite(r).sum(),r.round(2).tolist(),'geo mean %.2f'%np.exp(np.nanmean(np.log(r)))); print('  toxic/harmless same coat',t.round(2).tolist(),'%.2f'%np.exp(np.nanmean(np.log(t))))
    print('  toxic',[round(w['toxic'],2) for w in W[m]],'tells',[round(w['tells'],2) for w in W[m]])
