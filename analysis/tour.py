import sys,pickle;sys.path.insert(0,'/home/user/evolving-neural-organism-simulation')
from ecosystem.arena import tournament;from ecosystem.config import EcoConfig
S='/tmp/claude-0/s/238571743880/scratchpad/'
if __name__=='__main__':
    A={k:pickle.load(open(S+f'eco_{k}.pkl','rb'))[1] for k in sys.argv[1:]}
    ref=A[sys.argv[1]]; T=max(ref); G,H=ref[T]
    pairs={}
    for k,sn in A.items():
        for t in (sorted(sn) if k==sys.argv[1] else [max(sn)]):
            pairs[f'G {k} {t}']=(sn[t][0],H); pairs[f'H {k} {t}']=(G,sn[t][1])
    for k,(m,e) in tournament(EcoConfig(),pairs,6).items(): print(f'{k:22s} food {m[0]:6.1f}±{e[0]:.1f} eaten {m[1]:.2f}±{e[1]:.2f} kills/hunter {m[2]:.2f}±{e[2]:.2f}')
