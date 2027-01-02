"""Round M24: the five cells that seemed to know all four berries, tested again in 30 other worlds.   python3 analysis/best_cells.py [every]

With "every": the cells of every_lineage.json (kept senses, after 90,000 steps) that seemed to know three or four, and for 346 all eight."""
import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).parent.parent),str(Path(__file__).parent)]
import numpy as np, json, os
EVERY=sys.argv[1:]==["every"]; sys.argv=sys.argv[:1]
import single_cells as s
f=s.f; CELLS=[(343,60000,139),(343,60000,56),(343,90000,88),(343,90000,62),(343,90000,47)]
OUT="runs/exp_graduates/best_cells_again.json"
if EVERY: CELLS,OUT=[(346,90000,c) for c in (121,226,17,26,152,138,224,52)]+[(343,90000,c) for c in (161,74,5,219,27)]+[(342,90000,31)],"runs/exp_graduates/every_lineage_again.json"
def job(a):
    seed,step,i,p=a
    class W(s.Fresh.__bases__[0]):
        def __init__(self,cfg,seed,*x,**y): super().__init__(cfg,seed+5000+50*p,*x,**y)
    f.World=W
    g,h=f.brains("graduates",seed,step,s.KEPT); c=g[np.array([i])]
    return f.rates(c,h,n_worlds=6),f.rates(f.without(c,"brain"),h,n_worlds=6)
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    J=[(*c,p) for c in CELLS for p in range(5)]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS",8))) as p: R=list(p.map(job,J))
    out=[]
    for i in range(0,len(J),5):
        x=lambda j,k:np.mean([r[j][k] for r in R[i:i+5]],0)
        ok=[k for k in "ABCD" if x(0,k)[0]>=2*max(x(0,k)[1],x(1,k)[0])]
        out.append({"seed":J[i][0],"step":J[i][1],"cell":J[i][2],**{k:x(0,k).round(1).tolist() for k in "ABCD"},"without brain":{k:x(1,k).round(1).tolist() for k in "ABCD"},"right about":ok})
        print(J[i][:3]," ".join(f"{k} {x(0,k)[0]:.0f}:{x(0,k)[1]:.0f}({x(1,k)[0]:.0f})" for k in "ABCD"),"".join(ok))
    json.dump(out,open(OUT,"w"),indent=1)
