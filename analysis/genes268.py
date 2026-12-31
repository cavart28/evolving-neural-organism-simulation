from ecosystem.experiment import _evolve
from ecosystem.genome import SENSORS
import numpy as np
g,_=_evolve(("shells",268,30000)); print(len(g), g.size.mean(), g.wires.mean())
for s in ("shell level","shell left-right","shell touch"):
    k=SENSORS.index(s); print(s,(g.acuity[:,k]>0).mean().round(2),"reflexes thrust/turn/strike",g.reflex[:,:3,k].mean(0).round(2))
