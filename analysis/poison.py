"""Round 49: does learning pay for hunters when some prey is poisonous? Hand-made hunters, four parts: python3 analysis/poison.py 0..3"""
import sys,json,numpy as np
from dataclasses import replace
from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS,QUICK,contest
from ecosystem.genome import empty,LEARNING,PAIN,SENSORS,MOTORS
from ecosystem.implant import value_grazer
base=replace(EcoConfig(),**CONDITIONS[QUICK+', plastic, poison'])
VARIANTS=((0,'no'),(.5,'no'),(.25,'taste'),(.8,'taste'))
def hunter(cfg,learns,holds_back=0.0):
    """Swims, bites whatever is in front, steers to the scent and movement of prey. holds_back: does not bite what smells bad."""
    g=empty(1,cfg); g.active[:,0]=True; g.w_out[:,MOTORS.index('thrust'),-1]=1.5; g.w_out[:,MOTORS.index('strike'),-1]=1.5
    wires={('turn','rival left-right'):1.5,('turn','vibration left-right'):1.0}
    if holds_back: wires[('strike','learnt scent level')]=holds_back
    for (m,s),w in wires.items(): g.acuity[:,SENSORS.index(s)]=1; g.reflex[:,MOTORS.index(m),SENSORS.index(s)]=w
    if learns: g.body[:,[LEARNING,PAIN]]=learns,1
    return g[np.zeros(25,int)]
if __name__=='__main__':
    for s in range(int(sys.argv[1]),40,4):
        row=[s]
        for p in (0.75,1.5):
            for l,b in VARIANTS:
                cfg=replace(base,poison=p,bite_learns=b)
                prey=value_grazer(cfg,knows=False,learns=True)[np.zeros(60,int)]
                r=contest((cfg,s,prey,hunter(cfg,l),True,((),()))); row+=[r[4],r[2]]
        print(json.dumps([float(x) for x in row]),flush=True)
