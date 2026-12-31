import sys,importlib,numpy as np; sys.path.insert(0,sys.argv[1])
from dataclasses import replace
from ecosystem.world import World; from ecosystem.config import EcoConfig; from ecosystem.experiment import CONDITIONS
w=World(replace(EcoConfig(),**CONDITIONS["berry world"]),3)
for _ in range(300): w.step()
print(repr(w.energy[w.alive].sum()),repr(w.pos[w.alive].sum()),w.next_id)
