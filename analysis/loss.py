"""Food lost without the learning gene, per lineage. Usage: loss.py file..."""
import json,sys,numpy as np
for f in sys.argv[1:]:
  d=json.load(open(f)); print(f.split("/")[-1])
  for m in [k for k in d[0] if k.isdigit()]:
    for k in("food","calm food"):
        l=np.array([100*(1-r[m][k+" without learning"]/r[m][k]) for r in d])
        print(m,k,[round(r[m][k]) for r in d],round(np.mean([r[m][k] for r in d])),"loss",l.round(0),l.mean().round(1),(l.std(ddof=1)/8**.5).round(1),(l>=15).sum())
    print("  nobrain",round(np.mean([r[m]["food without brain"] for r in d])),"hunt",sum(r[m]["kills"]>=.3 and r[m]["kills"]>=2*r[m]["kills without brain"] for r in d),[round(r[m]["kills"],2) for r in d])
