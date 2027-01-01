"""Round 52: does a coat tell about poison, are mimics spared, do coats turn over? For any number of coats. Periods of 500 steps from step 5,000 on.
python3 analysis/coats_read.py folder [folder ...]"""
import sys,json,numpy as np
def world(f):
    R=[r for r in map(json.loads,open(f)) if r['t']>5000]; names=sorted(k[5:] for k in R[0] if k.startswith('time_'))
    time=np.array([[r['time_'+k] for k in names] for r in R]).reshape(len(R),-1,2); torn=np.array([[r['torn_'+k] for k in names] for r in R]).reshape(time.shape)*time/100
    n=time.sum(2); share=time[:,:,1]/np.maximum(n,1); p=time[:,:,1].sum(1)/n.sum(1)
    tells=(n*(share-p[:,None])**2).sum(1)/n.sum(1)/np.maximum(p*(1-p),1e-9)
    warns=share>.5; rate=lambda s,mask:100*(torn[:,:,s]*mask).sum()/max((time[:,:,s]*mask).sum(),1)
    top=n.argmax(1); f2=n/n.sum(1,keepdims=True)
    return {'toxic':p.mean(),'tells':tells.mean(),'mimic':rate(0,warns),'harmless elsewhere':rate(0,~warns),'toxic in warning':rate(1,warns),'toxic elsewhere':rate(1,~warns),
            'turnover':(np.diff(top)!=0).mean(),'coats in use':(1/(f2**2).sum(1)).mean(),'mimics':(time[:,:,0]*warns).sum()/time.sum(),
            **{k:np.mean([r[k] for r in R]) for k in ('bad_bites','hunter learning','hunters','grazers','hunter_births','hunter_rescued')}}
for folder in sys.argv[1:]:
    W={m:[world(f'{folder}/{m}_{s}.jsonl') for s in range(1,13)] for m in ('learn','blind')}; print(folder)
    e=lambda x:x.std(ddof=1)/len(x)**.5
    for key in W['learn'][0]:
        a,b=(np.array([w[key] for w in W[m]]) for m in ('learn','blind')); print('  %-20s learn %.3f+-%.3f  blind %.3f+-%.3f  difference %.3f+-%.3f'%(key,a.mean(),e(a),b.mean(),e(b),(a-b).mean(),e(a-b)))
    for m in W:
        r=np.array([w['mimic']/w['harmless elsewhere'] for w in W[m]]); print('  ',m,'mimics lose less in',(r<1).sum(),'ratio %.2f'%np.exp(np.log(r).mean()),'log error %.2f'%e(np.log(r)),r.round(2).tolist(),'tells',[round(float(w['tells']),2) for w in W[m]])
