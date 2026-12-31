import sys;sys.path.insert(0,'/home/user/evolving-neural-organism-simulation')
import numpy as np
from dataclasses import replace
from ecosystem.genome import *; from ecosystem.config import EcoConfig
c=replace(EcoConfig(),neuron_change=.5,mutation_rate=0);r=np.random.default_rng(0)
g=random_genomes(r,50,c,False);k=mutate(r,g[np.arange(50)],c)
x=r.normal(size=(50,N_IN));h1=h2=np.zeros((50,24))
for _ in range(5): h1,a=think(g,x,h1);h2,b=think(k,x,h2)
m=k.size==4;print("dup neutral",m.sum(),np.abs(a-b)[m].max())
