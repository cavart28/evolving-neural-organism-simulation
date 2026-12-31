"""How does lineage 281 eat well: specialists on one berry, or something cleverer?"""
import json, sys, numpy as np
from collections import defaultdict
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, _evolve
from ecosystem.genome import SENSORS
from ecosystem.water import Water
from ecosystem.world import World
C="only berries, learns everything, head start, fair kills, no toxin eaters"
d=json.load(open("/home/user/wiring/runs/exp28/clues.json")); F=np.array(d["food"])
print("per world 281 intact",F[0,0]); 
cfg=replace(EcoConfig(),**CONDITIONS[C])
good=[World(cfg,50_000+100+w).water.good_kind for w in range(12)]; print("good kind at start",good)
for s in range(8): print(281+s, "good A",F[s,0][np.array(good)==0].mean().round(),"good B",F[s,0][np.array(good)==1].mean().round())
g,h=_evolve((C,281,30000)); print(len(g), "neurons",g.size.mean(),"wires",g.wires.mean(),"body",g.body.mean(0).round(2))
R=g.reflex.mean(0)
for k in np.argsort(-np.abs(R[:3]).max(0))[:12]: print(f"{SENSORS[k]:28s} has {np.mean(g.acuity[:,k]>0):.2f} thrust/turn {R[:2,k].round(2)}")
