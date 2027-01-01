"""Rounds M7 and M9: do evolved grazers really change over between day and night?   python3 analysis/night_shift.py [check | stairs | stairs-quarter | gates | few-senses | longer | all-senses]

Good and bad berries per 1,000 steps of living cells, by day and at night, for the brains kept by `analysis/complexity.py run days`.
A specialist gets hardly any good ones in one of the two. `check` measures the two hand-made brains instead.
`stairs` measures round M9. Evenness alone means little: blind swimmers are even too. Cells change over if they find at least twice
as much as without a brain in both halves, and no longer do so without their neurons."""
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
from ecosystem.experiment import CONDITIONS, _evolve, without                             # noqa: E402
from ecosystem.genome import random_genomes                                               # noqa: E402
from ecosystem.implant import brain                                                       # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

QUARTER, N_WORLDS = sys.argv[1:] == ["stairs-quarter"], 12
FEW = sys.argv[1:] == ["few-senses"]
LONGER, ALL = (sys.argv[1:] == [k] for k in ("longer", "all-senses"))
GATES = FEW or LONGER or ALL or sys.argv[1:] == ["gates"]
STAIRS = QUARTER or GATES or sys.argv[1:] == ["stairs"]
OUT = Path("runs/exp_stairs/night_shift.json" if STAIRS else "runs/exp_days/night_shift.json")
CFG = replace(EcoConfig(), **CONDITIONS["day and night, stairs, gates" if GATES else "day and night, stairs" if STAIRS else "day and night"])
WORLDS, SEEDS = (("day and night, stairs", "day and night, stairs, large", "always day, stairs"), range(341, 349)) if STAIRS else (
    ("day and night", "day and night, large", "always day"), range(331, 339))
if QUARTER:
    OUT, WORLDS = Path("runs/exp_stairs_quarter/night_shift.json"), ["day and night, stairs, quarter mutation"]
if GATES:
    OUT, WORLDS = Path("runs/exp_gates/night_shift.json"), ["day and night, stairs, gates", "day and night, stairs, large, gates"]
if FEW:
    OUT = Path("runs/exp_few_senses/night_shift.json")
    WORLDS = ["day and night, stairs, large, gates, few senses", "day and night, stairs, large, gates, few senses, no reflexes",
              "day and night, stairs, large, few senses"]
if LONGER or ALL:
    OUT = Path("runs/exp_longer/night_shift.json" if LONGER else "runs/exp_all_senses/night_shift.json")
    WORLDS = [f"day and night, stairs, large, gates,{' few senses,' * LONGER} no reflexes"]
MOMENTS = [30_000, 60_000, 90_000] if LONGER else [30_000] if STAIRS else [12_000, 30_000]


def changes_over(r) -> bool:
    both = lambda x: all(x[k] >= 2 * r["without brain"][k] for k in ("night good", "day good"))
    return both(r) and not both(r["without neurons"])


def chooses(r) -> bool:
    """Added after round M9: cells that follow both berries all the time pass the test above. These here tell good from bad."""
    return all(r[f"{k} good"] >= 2 * max(r["without brain"][f"{k} good"], r[f"{k} bad"]) for k in ("night", "day"))


def shift(g, h) -> dict:
    """Worlds with odd seeds begin at night, so both halves count alike."""
    got = np.zeros((2, 3))              # night, day: good berries, bad ones, steps lived
    for seed in range(N_WORLDS):
        rng = np.random.default_rng(seed)
        w = World(CFG, 50_000 + seed, [pick(g, N_GRAZERS, rng, True, False), pick(h, N_HUNTERS, rng, True, True)], reproduce=False)
        last = np.zeros(3)
        for _ in range(N_STEPS):
            w.step()
            now = np.array([w.tally[k] for k in ("good_berries", "bad_berries", "grazer_steps")], float)
            got[int(w.day)] += now - last
            last = now
    rate = 1000 * got[:, :2] / np.maximum(got[:, 2:], 1)
    return {"night good": rate[0, 0], "night bad": rate[0, 1], "day good": rate[1, 0], "day bad": rate[1, 1],
            "evenness": rate[:, 0].min() / max(rate[:, 0].max(), 1e-9)}


def measure(job) -> dict:
    condition, seed, step = job
    if condition == "hand-made":
        g, h = brain("day and night, " + seed, CFG), random_genomes(np.random.default_rng(0), 40, CFG, True)
    else:
        g, h = _evolve((condition, seed, step))         # read from disk
    return {"condition": condition, "seed": seed, "step": step, **shift(g, h),
            "without neurons": shift(without(g, "neurons"), h), "without brain": shift(without(g, "brain"), h)}


def main():
    check = sys.argv[1:] == ["check"]
    jobs = [("hand-made", k, 0) for k in ("reflexes", "neurons")] if check else [
        (c, s, m) for m in MOMENTS for c in WORLDS for s in SEEDS]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        rows = []
        for r in pool.map(measure, jobs):
            rows.append(r)
            x = r["without neurons"]
            logging.info("%-21s %-9s %5d  night %5.1f good %5.1f bad   day %5.1f good %5.1f bad   evenness %.2f   "
                         "without neurons: night %5.1f, day %5.1f   without brain: night %5.1f, day %5.1f   changes over: %s, tells good from bad: %s", r["condition"], r["seed"], r["step"], r["night good"],
                         r["night bad"], r["day good"], r["day bad"], r["evenness"], x["night good"], x["day good"],
                         r["without brain"]["night good"], r["without brain"]["day good"], changes_over(r), chooses(r))
    if not check:
        OUT.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
