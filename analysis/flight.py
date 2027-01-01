"""Round 68: would it pay grazers to flee? Needs the populations of round 67.
Half of the grazers are as they evolved, the other half are the same with a hand-made flight reflex.
PYTHONPATH=. python3 analysis/flight.py make out.json population.npz [population.npz ...]
PYTHONPATH=. python3 analysis/flight.py read out.json"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from chaser import FELT, THRUST, TURN
from ecosystem.genome import SENSORS, Genomes
from ecosystem.world import World
from own_ground import join
from reach import load, settings

log = logging.getLogger(__name__)
# same: no change, to show luck. turn: turns away from a hunter it feels. dash: also swims harder with a hunter behind it
KINDS, AHEAD = ("same", "turn", "dash"), SENSORS.index("vibration ahead")
N_GRAZERS, N_HUNTERS, STEPS, EVERY, REPEATS = 1000, 100, 1500, 250, 6


def fleeing(grazers: Genomes, kind: str) -> Genomes:
    reflex, acuity = grazers.reflex.copy(), grazers.acuity.copy()
    if kind != "same":
        reflex[:, TURN, FELT], acuity[:, FELT] = -2, 1
    if kind == "dash":
        reflex[:, THRUST, AHEAD], acuity[:, AHEAD] = -2, 1
    return replace(grazers, reflex=reflex, acuity=acuity)


def race(job) -> dict:
    """The share of descendants of the changed grazers over time."""
    kind, file, repeat = job
    rng = np.random.default_rng(repeat)
    grazers, hunters = load(Path(file))
    chosen = grazers[rng.choice(len(grazers), N_GRAZERS // 2)]
    both = join([fleeing(chosen, kind), chosen])
    both.handicap[:] = np.arange(N_GRAZERS) < N_GRAZERS // 2        # a label only: nothing is lacking
    world = World(replace(settings("plan"), mixing=False), 90_000 + repeat,
                  [both, hunters[rng.choice(len(hunters), N_HUNTERS)]])
    shares = []
    while world.t < STEPS:
        world.step()
        if world.t % EVERY == 0:
            shares.append(round(float(world.genes.handicap[world.ranges[0][world.alive[world.ranges[0]]]].mean()), 3))
    return {"kind": kind, "file": file, "repeat": repeat, "shares": shares}


def make(out: Path, *files) -> None:
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(race, [(k, f, r) for r in range(REPEATS) for f in files for k in KINDS]))
    out.write_text(json.dumps(found))
    read(out)


def read(out: Path) -> None:
    found = json.loads(out.read_text())
    for kind in KINDS:
        x = np.array([f["shares"] for f in found if f["kind"] == kind])
        log.info("%-5s share every %d steps %s   +- %.2f, more than half at the end in %d of %d", kind, EVERY,
                 x.mean(0).round(2).tolist(), x[:, -1].std(ddof=1) / len(x) ** .5, (x[:, -1] > .5).sum(), len(x))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {"make": make, "read": read}[sys.argv[1]](Path(sys.argv[2]), *sys.argv[3:])
