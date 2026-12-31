"""Compare learning in the berry world with and without kept experience."""
import json
import numpy as np
base = "/home/user/wiring/runs/exp16/brains_"
def hunts(r): return r["kills"] >= .3 and r["kills"] >= 2 * r["kills without brain"]
for name in ("berry_world,_kept_experience", "berry_world"):
    runs = json.load(open(f"{base}{name}.json"))
    print(name)
    for m in ("12000", "21000", "30000"):
        if m not in runs[0]: continue
        r = [x[m] for x in runs]
        f = np.array([x["food"] for x in r]); n = np.array([x["food without learning"] for x in r])
        loss = 100 * (1 - n / f)
        print(m, "food", f.round(0), f.mean().round(1), "nobrain", np.mean([x["food without brain"] for x in r]).round(1), "nolearn", n.mean().round(1))
        print("   loss", loss.round(0), "mean", loss.mean().round(1), "sem", (loss.std(ddof=1)/8**.5).round(1), "median", np.median(loss).round(1), "hunt", sum(map(hunts, r)))
        k = np.array([x["kills"] for x in r]); print("   kills", k.round(2), k.mean().round(2), "corr kills-food", np.corrcoef(k, f)[0, 1].round(2), "rescued", [int(x["hunters rescued"]) for x in r])
print("--- learning loss against kills per hunter")
L, K, F = [], [], []
for name in ("berry_world,_kept_experience", "berry_world"):
    runs = json.load(open(f"{base}{name}.json"))
    for m in ("12000", "30000"):
        l = np.array([100 * (1 - x[m]["food without learning"] / x[m]["food"]) for x in runs])
        k = np.array([x[m]["kills"] for x in runs])
        rank = lambda a: np.argsort(np.argsort(a))
        print(name, m, "rank corr", np.corrcoef(rank(l), rank(k))[0, 1].round(2))
        L += list(l); K += list(k)
L, K = np.array(L), np.array(K)
for lo, hi in ((0, .35), (.35, .7), (.7, 9)):
    s = (K >= lo) & (K < hi); print(lo, hi, "n", s.sum(), "mean loss", L[s].mean().round(1), "losses >=15%:", (L[s] >= 15).sum())
