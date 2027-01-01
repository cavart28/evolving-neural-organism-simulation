"""New connections can follow the body: from a left-right sense straight to turning."""
from dataclasses import replace

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.genome import LEFT_RIGHT, MOTORS, _rewire, random_genomes


def test_new_connections_follow_the_body():
    cfg = replace(EcoConfig(), body_plan=1.0)
    rng = np.random.default_rng(1)
    g = random_genomes(rng, 2000, cfg, True)
    before = g.reflex.copy()
    _rewire(rng, g, cfg)
    cell, motor, sense = np.nonzero((before == 0) & (g.reflex != 0))
    assert len(cell) > 1000 and set(motor) == {MOTORS.index("turn")} and set(sense) == set(LEFT_RIGHT)
    assert (g.acuity[cell, sense] >= 0.5).all()
    assert abs((g.reflex[cell, motor, sense] > 0).mean() - 0.5) < 0.05         # nobody is told which way
