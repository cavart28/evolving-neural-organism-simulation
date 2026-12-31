"""How do grazers live when most food changes meaning?"""
import logging, sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.world import World
def run(j):
    food, growth, seed = j
    w = World(replace(EcoConfig(), food_growth=food, berry_growth=growth, n_berries=int(growth*100), learn_everything=True, head_start=True, sugar_growth=0.0 if food==0 else .4), seed)
    out=[]
    while w.t < 2000:
        w.step()
        if w.t % 500 == 0:
            r=w.summary(); out.append({k: round(float(v),2) for k,v in r.items() if k in ("grazers","hunters","grazer_lifespan","berries","berries_good","grazer_rescued","hunter_rescued")})
    return j,out
if __name__=="__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with ProcessPoolExecutor(3) as p:
        for j,o in p.map(run,[(1.5,16,1),(0,16,1),(0,24,1),(0,32,1),(.4,24,1)]):
            logging.info(j)
            for x in o: logging.info("   %s",x)
