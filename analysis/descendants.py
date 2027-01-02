"""After round M20: do evolved cells beat their own ancestors when both breed in one world?   python3 analysis/descendants.py

Half the grazers are the schooled first cells of round M20, half their descendants after 90,000 steps (or cells without a brain). Nobody
mutates. The gain is the log of the odds of the first named, per 1,000 steps. If the ancestors win, evolution went downhill:
mutations broke more than selection kept."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from analysis.four_berries import CFG, brains                                             # noqa: E402
from ecosystem.experiment import without                                                  # noqa: E402
from ecosystem.genome import MIXING, Genomes                                              # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

OUT, STEPS, N_WORLDS = Path("runs/exp_four_berries/descendants.json"), 2000, 4
FIXED = dict.fromkeys(("mutation_rate", "neuron_change", "wire_change", "pace_sd", "body_sd", "sense_gain", "sense_sd", "enzyme_gain",
                       "enzyme_sd", "care_sd"), 0.0)
PAIRS = ["ancestors against descendants", "ancestors against ancestors without brain", "descendants against descendants without brain",
         "ancestors against ancestors without new senses"]


def race(job) -> float:
    pair, seed, k = job
    old, young = brains(True, seed, 0), brains(True, seed, 90_000)
    a, b = {PAIRS[0]: (old[0], young[0]), PAIRS[1]: (old[0], without(old[0], "brain")), PAIRS[2]: (young[0], without(young[0], "brain")),
            PAIRS[3]: (old[0], brains(True, seed, 0)[0])}[pair]
    if pair == PAIRS[3]:
        from analysis.four_berries import NEW
        from ecosystem.genome import SENSORS
        b.acuity[:, [SENSORS.index(s) for s in NEW]] = 0
    rng, n = np.random.default_rng(1000 * seed + k), CFG.start_grazers // 2
    a, b = (x[rng.choice(len(x), n)].as_dict() for x in (a, b))
    g = Genomes(**{key: np.concatenate([a[key], b[key]]) for key in a})
    g.body[:, MIXING], g.care[:] = 0, np.repeat([1, 2], n)
    order = rng.permutation(2 * n)
    w = World(replace(CFG, **FIXED), 80_000 + k, [g[order], old[1][rng.choice(len(old[1]), CFG.start_hunters)]])
    for _ in range(STEPS):
        w.step()
    care = w.genes.care[w.ranges[0][w.alive[w.ranges[0]]]]
    return float(np.log(((care == 1).sum() + .5) / ((care == 2).sum() + .5)) * 1000 / STEPS)


def main():
    jobs = [(p, s, k) for p in PAIRS for s in range(341, 349) for k in range(N_WORLDS)]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        x = np.array(list(pool.map(race, jobs))).reshape(len(PAIRS), 8, N_WORLDS)
    for p, y in zip(PAIRS, x.mean(2)):
        logging.info("%-50s %+.2f ± %.2f   per lineage: %s", p, y.mean(), y.std(ddof=1) / 8**.5, " ".join(f"{v:+.2f}" for v in y))
    OUT.write_text(json.dumps({p: y.tolist() for p, y in zip(PAIRS, x)}, indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
