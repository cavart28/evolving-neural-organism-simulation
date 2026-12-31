from pathlib import Path
p = Path("/home/user/wiring/EXPERIMENTS.md"); t = p.read_text()
mark = "\n## Round 27: does danger make learning worthless?"
assert t.count(mark) == 1
new = '''
Result without head start (same seeds, `runs/exp20`):

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 101 / 100 | 102 / 97 |
| Calm food lost without learning, per lineage (seeds 281-288) | 33 1 2 -3 -8 -6 -2 3 % | 20 11 2 13 2 8 -8 0 % |
| Mean (± standard error) | 3 ± 5 % | 6 ± 3 % |
| Lineages that lose at least 15 % | 1 | 1 |

Prediction 2 is right: one lineage of eight (expected at most two). The head start makes a very large difference after
12,000 steps (49 against 3 %) and little that is certain after 30,000 (19 ± 9 against 6 ± 3 %). Populations that start
with learning also do not end up clearly better fed (117 against 102 calm food).
'''
p.write_text(t.replace(mark, new + mark))
