import sys; sys.path.insert(0,sys.argv[1])
from ecosystem.world import World; from ecosystem.config import EcoConfig
w=World(EcoConfig(),3)
for _ in range(250): w.step()
print(repr(float(w.energy.sum())),repr(float(w.pos.sum())),w.next_id)
