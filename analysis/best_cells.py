"""Round M24: the five cells that seemed to know all four berries, tested again in 30 other worlds.   python3 analysis/best_cells.py"""
import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).parent.parent),str(Path(__file__).parent)]
import numpy as np, json, single_cells as s
f=s.f; CELLS=[(60000,139),(60000,56),(90000,88),(90000,62),(90000,47)]
def job(a):
    step,i,p=a
    class W(s.Fresh.__bases__[0]):
        def __init__(self,cfg,seed,*x,**y): super().__init__(cfg,seed+5000+50*p,*x,**y)
    f.World=W
    g,h=f.brains("graduates",343,step,s.KEPT); c=g[np.array([i])]
    return f.rates(c,h,n_worlds=6),f.rates(f.without(c,"brain"),h,n_worlds=6)
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    J=[(*c,p) for c in CELLS for p in range(5)]
    with ProcessPoolExecutor(8) as p: R=list(p.map(job,J))
    out=[]
    for i in range(0,len(J),5):
        x=lambda j,k:np.mean([r[j][k] for r in R[i:i+5]],0)
        ok=[k for k in "ABCD" if x(0,k)[0]>=2*max(x(0,k)[1],x(1,k)[0])]
        out.append({"step":J[i][0],"cell":J[i][1],**{k:x(0,k).round(1).tolist() for k in "ABCD"},"without brain":{k:x(1,k).round(1).tolist() for k in "ABCD"},"right about":ok})
        print(J[i][:2]," ".join(f"{k} {x(0,k)[0]:.0f}:{x(0,k)[1]:.0f}({x(1,k)[0]:.0f})" for k in "ABCD"),"".join(ok))
    json.dump(out,open("runs/exp_graduates/best_cells_again.json","w"),indent=1)
