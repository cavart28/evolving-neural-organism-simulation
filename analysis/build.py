import sys,time,json
sys.path.insert(0,'/home/user/structures')
from dataclasses import replace
from ecosystem.world import World; from ecosystem.config import EcoConfig
seed,steps=map(int,sys.argv[1:3]); cfg=replace(EcoConfig(),**{k:float(v) for k,v in (a.split('=') for a in sys.argv[3:])})
w=World(cfg,seed);t=time.time()
for _ in range(steps):
    w.step()
    if w.t%2000==0:
        r=w.summary(); print(f"{' '.join(sys.argv[3:]) or 'real':18s} s{seed} {w.t:5d} G{r['grazers']:4.0f} H{r['hunters']:4.0f} neur {r['grazer_neurons']:.1f}/{r['hunter_neurons']:.1f} MUD {r['grazer_structure']:5.0f} dep {r['grazer_deposits']:6.0f} torn {r['grazer_torn']:5.0f} shared {r['grazer_shared']:.2f} inside {r['grazer_inside']:.2f} | WEB {r['hunter_structure']:5.0f} dep {r['hunter_deposits']:6.0f} torn {r['hunter_torn']:5.0f} shared {r['hunter_shared']:.2f} inside {r['hunter_inside']:.2f} bound {r['toxin_bound']:.2f} eaten {r['grazer_eaten']:.0f} resc {r['grazer_rescued']:.0f}/{r['hunter_rescued']:.0f} {time.time()-t:.0f}s",flush=True)
