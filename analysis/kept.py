"""How many grazers of evolved lineages still have the wire that steers by what was learnt?

Reads populations that `python3 -m ecosystem brains` left in runs/lineages. Run from the folder that has them.
"""
import argparse
import logging
from dataclasses import replace
from pathlib import Path

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, QUICK, _evolve, _key
from ecosystem.minds import LEARNT, TURN

log = logging.getLogger(__name__)


def wire(condition: str, seed: int, moment: int):
    """(share of grazers with the wire, its mean strength, connections per brain), or None if not evolved yet."""
    cfg = replace(EcoConfig(), **CONDITIONS[condition])
    if not (Path("runs/lineages") / f"{_key(cfg, seed, moment)}.npz").exists():
        return None
    g = _evolve((condition, seed, moment))[0]
    strength = g.reflex[:, TURN, LEARNT] * g.acuity[:, LEARNT]
    wires = sum((w != 0).sum((1, 2)) for w in (g.w_in, g.w_rec, g.w_out, g.reflex))
    return (strength > 0).mean(), strength.mean(), wires.mean()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seeds", type=int, default=16)
    p.add_argument("--first-seed", type=int, default=281)
    p.add_argument("--moments", type=int, nargs="+", default=[12000, 30000])
    a = p.parse_args()
    for condition in (QUICK, QUICK + ", large", QUICK + ", gentle rewiring"):
        for moment in a.moments:
            for seed in range(a.first_seed, a.first_seed + a.seeds):
                found = wire(condition, seed, moment)
                if found:
                    log.info("%-20s %6d  seed %d  has it %4.0f %%  strength %5.2f  %3.0f connections",
                             condition.removeprefix(QUICK) or "usual", moment, seed, 100 * found[0], *found[1:])
