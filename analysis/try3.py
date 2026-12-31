import time
from ecosystem.config import EcoConfig
from ecosystem.world import World
t=time.time(); w=World(EcoConfig(),5)
while time.time()-t<75:
    w.step()
    if w.t%500==0:
        r=w.summary(); print(w.t,*(f"{k} {r[k]:.2f}" for k in("grazers","hunters","grazer_neurons","grazer_wires","hunter_wires","grazer_pace","hunter_pace","grazer_senses","hunter_senses","hunter_rescued")),round(time.time()-t))
