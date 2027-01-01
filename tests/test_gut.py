"""A hunter with a gut lives from its prey bit by bit, and bites less the fuller it is."""
from dataclasses import replace

import numpy as np
import pytest

from ecosystem.config import EcoConfig
from ecosystem.world import World


def feast(gut: float, full: float = 0.0):
    world = World(replace(EcoConfig(), start_grazers=1, start_hunters=1, gut=gut), 1)
    (grazer,), (hunter,) = (r[world.alive[r]] for r in world.ranges)
    world.pos[grazer], world.pos[hunter] = (51, 50), (50, 50)
    world.angle[hunter], world.motors[hunter, 2], world.genes.body[hunter, 1] = 0, 1, 1
    world.gut[hunter] = full
    return world, grazer, hunter


def test_full_hunters_bite_less():
    wounds = []
    for full in (0, 10, 20, 30):
        world, grazer, _ = feast(20, full)
        wounds.append(world._fight()[0][grazer])
    assert wounds[0] > 0 and wounds[1] == pytest.approx(wounds[0] / 2) and wounds[2:] == [0, 0]


def test_gut_feeds_the_body_slowly_and_is_shared_at_division():
    world, _, hunter = feast(20, 10)
    world.alive[world.ranges[0]] = False                        # no prey left, only the gut
    world.cfg = replace(world.cfg, min_grazers=0, min_hunters=0)
    world.step()
    assert world.gut[hunter] == pytest.approx(9)
    world.energy[hunter] = 100
    world._divide()
    live = world.ranges[1][world.alive[world.ranges[1]]]
    assert len(live) == 2 and np.allclose(world.gut[live], 4.5)
