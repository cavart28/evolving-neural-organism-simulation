from ecosystem import arena, experiment as e
arena.N_STEPS=3
for c in ("only berries, learns everything, head start, fair kills","only berries, learns everything, head start, reefs"):
    r=e._worth((c,1,(1000,),1)); print({k:round(v,2) for k,v in r["1000"].items() if k.startswith("past")})
