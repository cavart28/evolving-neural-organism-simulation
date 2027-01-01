"""Round M7: do evolved grazers really change over between day and night?   python3 analysis/night_shift.py [check]

Good and bad berries per 1,000 steps of living cells, by day and at night, for the brains kept by `analysis/complexity.py run days`.
A specialist gets hardly any good ones in one of the two. `check` measures the two hand-made brains instead."""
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

OUT, N_WORLDS = Path("runs/exp_days/night_shift.json"), 12
CFG = replace(EcoConfig(), **CONDITIONS["day and night"])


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
            "without neurons": shift(without(g, "neurons"), h)}


def main():
    check = sys.argv[1:] == ["check"]
    jobs = [("hand-made", k, 0) for k in ("reflexes", "neurons")] if check else [
        (c, s, m) for m in (12_000, 30_000) for c in ("day and night", "day and night, large", "always day") for s in range(331, 339)]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        rows = []
        for r in pool.map(measure, jobs):
            rows.append(r)
            x = r["without neurons"]
            logging.info("%-21s %-9s %5d  night %5.1f good %5.1f bad   day %5.1f good %5.1f bad   evenness %.2f   "
                         "without neurons: night %5.1f, day %5.1f, evenness %.2f", r["condition"], r["seed"], r["step"], r["night good"],
                         r["night bad"], r["day good"], r["day bad"], r["evenness"], x["night good"], x["day good"], x["evenness"])
    if not check:
        OUT.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
