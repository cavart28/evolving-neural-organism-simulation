import sys; sys.path.insert(0,'/home/user/wiring')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from ecosystem.handmade import *
R=np.array([3.08,2.14,-.61,.15,0,0,1,0]); M=np.array([.26,.18,.04,1.19,1.07,-1.83,.12,0])
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        s=range(95000,95016)
        r=list(p.map(food,[(R,ONE_NOSE,k) for k in s])); m=list(p.map(food,[(M,ONE_NOSE,k) for k in s]))
    for k,a,b in zip(s,r,m): print(k,round(a),round(b))
    print(np.mean(r),np.mean(m))
