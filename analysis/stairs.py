"""Rounds M9 and M13: does every step on the way to the two-neuron brain of round M7 pay?   python3 analysis/stairs.py [gates | weak-gates | seasons | short-winters]

Hand-made brains, each one part further than the one before, share worlds with the same number of cells each. Evolution can only
climb if each does better than the last. `gates`: the same with connections that open and shut neurons, where each step
is one connection or one more neuron. Varied: how much the wrong berry harms, and how long a day is."""
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from ecosystem.arena import N_GRAZERS, N_HUNTERS, N_STEPS, pick                            # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS                                               # noqa: E402
from ecosystem.genome import SENSORS, Genomes, random_genomes                                      # noqa: E402
from ecosystem.handmade import LIGHT, SIDE_A, SIDE_B, day_grazer                                                 # noqa: E402
from ecosystem.implant import DAY_CELLS                                                   # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

SHORT = sys.argv[1:] == ["short-winters"]
SEASONS, WARMTH = SHORT or sys.argv[1:] == ["seasons"], SENSORS.index("warmth")
BEST, NONE = DAY_CELLS["neurons"], [0.] * 10
STEPS = {"swims blindly": [1.5, 0, 0, 0, 0, 0, 0, 0] + NONE,
         "follows A": [1.5, 0, 0, 0, 0, 0, 2, 0] + NONE,
         "follows both": [1.5, 0, 0, 0, 0, 0, 2, 2] + NONE,
         "A, rests at night": DAY_CELLS["reflexes"],
         # one neuron that lets B through at night only, next to a reflex to A that is always on
         "A, and B at night": [1.5, 0, 0, 0, 0, -2 / 2.2, 1.5, 0] + [0, 0, 0, 0, 0, 1.5, 4 / 2.2, 0, 0, 2],
         "both neurons": BEST}
OUT = Path("runs/exp_stairs/brains_stairs.json")


def gated(a, b, gate_a=(0, 0), gate_b=(0, 0)):
    """Neurons carry the smells to the turn motor. a, b: strength; gates: from the light, and without any sense."""
    def build(cfg):
        g = day_grazer(np.array([1.5] + [0.] * 7 + NONE), cfg)
        g.w_in[:, 0, SIDE_A], g.w_in[:, 1, SIDE_B], g.w_out[:, 1, :2] = 1, 1, (a, b)
        for k, gate in enumerate((gate_a, gate_b)):
            g.gate[:, k, LIGHT], g.gate[:, k, -1] = gate
        return g
    return build


if sys.argv[1:] == ["gates"]:
    OUT = Path("runs/exp_gates/brains_stairs.json")
    STEPS = {"swims blindly": gated(0, 0), "follows A": gated(2, 0), "follows both": gated(2, 2),
             "B only at night": gated(2, 2, gate_b=(-.5, 0)),                       # one connection more
             "A less at night": gated(2, 2, (0.2, -.4), (-.5, 0)),                  # half shut at night
             "A only by day": gated(2, 2, (0.5, -1), (-.5, 0)),
             "round M7's best": BEST}


if sys.argv[1:] == ["weak-gates"]:          # how strong must a new gate be to pay?
    OUT = Path("runs/exp_gates/brains_weak_gates.json")
    STEPS = {"follows both": gated(2, 2), **{f"B shut by light, {x}": gated(2, 2, gate_b=(-x, 0)) for x in (.05, .1, .25, .5)}}


def seasonal(*neurons):
    """Each neuron carries the smell of A (0) or B (1) to the turn motor, through a gate: from light, from warmth, always."""
    def build(cfg):
        g = gated(0, 0)(cfg)
        g.active[:, :max(2, len(neurons))] = True
        g.w_in[:] = 0
        g.acuity[:, WARMTH] = 1
        for k, (berry, *gate) in enumerate(neurons):
            g.w_in[:, k, (SIDE_A, SIDE_B)[berry]], g.w_out[:, 1, k] = 1, 2
            g.gate[:, k, [LIGHT, WARMTH, -1]] = gate
        return g
    return build


if SEASONS:                                     # light and warmth are 0 or 2.2
    OUT = Path("runs/exp_seasons/brains_stairs.json")
    WARM_DAY, COLD_NIGHT = (0, .9, .9, -3), (0, -.5, -.5, 0)            # A is good
    WARM_NIGHT, COLD_DAY = (1, -.5, .5, -1), (1, .5, -.5, -1)           # B is good
    STEPS = {"swims blindly": seasonal(), "follows both": seasonal((0, 0, 0, 0), (1, 0, 0, 0)),
             "A by day, B at night": seasonal((0, .5, 0, -1), (1, -.5, 0, 0)),
             "both, B not on warm days": seasonal((0, 0, 0, 0), (1, -.25, -.25, 0)),
             "both, B only on warm nights": seasonal((0, 0, 0, 0), WARM_NIGHT),
             "two neurons, one each": seasonal(WARM_DAY, WARM_NIGHT), "three neurons": seasonal(WARM_DAY, COLD_NIGHT, WARM_NIGHT),
             "four neurons": seasonal(WARM_DAY, COLD_NIGHT, WARM_NIGHT, COLD_DAY)}
    if SHORT:                                   # from what day and night teach to the whole riddle
        OUT = Path("runs/exp_short_winters/brains_stairs.json")
        BY_DAY, AT_NIGHT = (0, .5, 0, -1), (1, -.5, 0, 0)
        STEPS = {"follows both": STEPS["follows both"], "A by day, B at night": seasonal(BY_DAY, AT_NIGHT),
                 "A only on warm days": seasonal(WARM_DAY, AT_NIGHT), "both only in the warmth": seasonal(WARM_DAY, WARM_NIGHT),
                 "day and night, and A in cold nights": seasonal(BY_DAY, AT_NIGHT, COLD_NIGHT),
                 "three neurons": STEPS["three neurons"], "four neurons": STEPS["four neurons"]}


def race(job):
    """Net berry energy per cell for each brain."""
    harm, length, seed = job
    cfg = replace(EcoConfig(), **CONDITIONS["day and night"] | {"day_length": length, "berry_harm": harm} | ({"berry_season": 800, "cold_share": .25} if SHORT else {"berry_season": 2 * length} if SEASONS else {}))
    rng, parts = np.random.default_rng(seed), [(p(cfg) if callable(p) else day_grazer(np.array(p, float), cfg)).as_dict() for p in STEPS.values()]
    who = np.arange(N_GRAZERS) % len(parts)
    grazers = Genomes(**{k: np.concatenate([x[k] for x in parts])[who] for k in parts[0]})
    hunters = random_genomes(np.random.default_rng(0), 40, cfg, True)
    w = World(cfg, 50_000 + seed, [grazers, pick(hunters, N_HUNTERS, rng, True, True)], reproduce=False)
    got, eat = np.zeros(N_GRAZERS), w.water.eat_berries

    def count(pos, reach):
        cells, berries = w.ranges[0][w.alive[w.ranges[0]]], eat(pos, reach)
        good = w.water.good_kind
        got[cells] += berries[:, good] * cfg.berry_energy - berries[:, 1 - good] * cfg.berry_harm
        return berries

    w.water.eat_berries = count
    for _ in range(N_STEPS):
        w.step()
    return np.bincount(who, got) / np.bincount(who)


def main(n=32 if SEASONS else 16):
    worlds, found = [(h, d) for d in (600, 200) for h in (5., 1.)] if sys.argv[1:] == ["gates"] else [(1., 200)] if sys.argv[1:] == ["weak-gates"] or SEASONS else [(h, d) for d in (600, 200) for h in (5., 2., 1., 0.)], []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        y = np.array(list(pool.map(race, [(*w, s) for w in worlds for s in range(n)]))).reshape(len(worlds), n, -1)
    for (harm, length), x in zip(worlds, y):
        logging.info("harm %g, day %d: %s", harm, length, "   ".join(
            f"{k} {m:.0f} ± {e:.0f}" for k, m, e in zip(STEPS, x.mean(0), x.std(0, ddof=1) / n**.5)))
        found.append({"harm": harm, "day length": length, **{k: v.tolist() for k, v in zip(STEPS, x.T)}})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(found, indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
