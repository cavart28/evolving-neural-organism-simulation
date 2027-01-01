"""A bite must hit only as far as the settings allow."""
from dataclasses import replace

import pytest

from ecosystem.config import EcoConfig
from ecosystem.world import World


@pytest.mark.parametrize("reach, hits", [(2.8, True), (1.2, False)])
def test_short_bites_miss_distant_prey(reach, hits):
    world = World(replace(EcoConfig(), start_grazers=1, start_hunters=1, reach=reach, spike_reach=0.0), 1)
    (grazer,), (hunter,) = (r[world.alive[r]] for r in world.ranges)
    world.pos[grazer], world.pos[hunter] = (52, 50), (50, 50)       # straight ahead, two away
    world.angle[hunter], world.motors[hunter, 2], world.genes.body[hunter, 1] = 0, 1, 1
    wound, _, _ = world._fight()
    assert (wound[grazer] > 0) == hits
