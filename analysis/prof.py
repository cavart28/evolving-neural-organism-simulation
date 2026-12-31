import sys,time,cProfile,pstats; sys.path.insert(0,'.')
from dataclasses import replace
from ecosystem.world import World; from ecosystem.config import EcoConfig; from ecosystem.experiment import CONDITIONS
w=World(replace(EcoConfig(),**CONDITIONS["berry world"]),1)
for _ in range(100): w.step()
t=time.time()
for _ in range(200): w.step()
print("steps/s",200/(time.time()-t), w.alive.sum())
p=cProfile.Profile(); p.enable()
for _ in range(200): w.step()
p.disable(); pstats.Stats(p).sort_stats("tottime").print_stats(16)
