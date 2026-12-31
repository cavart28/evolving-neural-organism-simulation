import sys,time,json,dataclasses,pickle
sys.path.insert(0,'/home/user/evolving-neural-organism-simulation')
from ecosystem.world import World; from ecosystem.config import EcoConfig
seed,steps,every=map(int,sys.argv[1:4]); cfg=EcoConfig(**{k:type(getattr(EcoConfig(),k))(float(v)) for k,v in (a.split('=') for a in sys.argv[4:])})
w=World(cfg,seed);t=time.time();snaps={}
for _ in range(steps):
    if w.t%(steps//4)==0: snaps[w.t]=[w.genes[r[w.alive[r]]] for r in w.ranges]
    w.step()
    if w.t%every==0:
        r=w.summary()
        print(f"s{seed} {w.t:6d} G{r['grazers']:4.0f} H{r['hunters']:4.0f} gen {r['grazer_generation']:.0f}/{r['hunter_generation']:.0f} neur {r['grazer_neurons']:.1f}/{r['hunter_neurons']:.1f} spd {r['grazer_speed']:.2f}/{r['hunter_speed']:.2f} spk {r['grazer_spike']:.2f}/{r['hunter_spike']:.2f} arm {r['grazer_armour']:.2f}/{r['hunter_armour']:.2f} toxleft {r['grazer_toxin_left']:.2f}/{r['hunter_toxin_left']:.2f}  lrn {r['grazer_learning']:.2f}/{r['hunter_learning']:.2f} E {r['food_energy']:.3f}/{r['sugar_energy']:.3f}/{r['chem_energy']:.3f} died st{r['grazer_starved']:.0f} po{r['grazer_poisoned']:.0f} bu{r['grazer_burned']:.0f} ea{r['grazer_eaten']:.0f} | H st{r['hunter_starved']:.0f} po{r['hunter_poisoned']:.0f} sp{r['hunter_speared']:.0f} resc {r['grazer_rescued']:.0f}/{r['hunter_rescued']:.0f} {time.time()-t:.0f}s",flush=True)
snaps[w.t]=[w.genes[r[w.alive[r]]] for r in w.ranges]
pickle.dump((cfg,snaps),open(f'{sys.path[1] and "/tmp/claude-0/s/238571743880/scratchpad"}/eco_{__import__('os').environ.get('TAG','x')}_{seed}.pkl','wb'))
