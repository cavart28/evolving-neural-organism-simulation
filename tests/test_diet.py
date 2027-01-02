"""Guts that suit one kind of berry better than the other."""
from dataclasses import replace

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.genome import mutate, random_genomes
from ecosystem.world import World

CFG = replace(EcoConfig(), diet_sd=0.05, diet_power=1.5)


def test_a_gut_for_both_berries_changes_nothing_and_a_special_one_gains_and_loses():
    world = World(CFG, 1)
    diet = np.array([0, 0.5, 1])
    assert np.allclose(world._suits(diet, 0), [0, 1, 2 ** 1.5])
    assert np.allclose(world._suits(diet, 1), [2 ** 1.5, 1, 0])
    world.cfg = replace(CFG, diet_power=0.5)
    assert world._suits(diet, 0).sum() < 2 ** 0.5 + 1 + 1e-9        # a specialist gets less out of both together than 2
    assert World(EcoConfig(), 1)._suits(diet, 0) == 1


def test_diet_starts_in_the_middle_and_mutates_only_when_asked():
    rng, every = np.random.default_rng(0), np.arange(400)
    parents = random_genomes(rng, 400, CFG, hunter=False)
    assert np.all(mutate(rng, parents[every], EcoConfig()).diet == 0.5)
    assert 0.04 < mutate(rng, parents[every], CFG).diet.std() < 0.06


def test_what_a_grazer_gains_from_a_berry_depends_on_its_gut():
    gained = []
    for diet in (0.5, 1.0):
        world = World(replace(CFG, berry_swap=0), 1)
        world.genes.diet[:] = diet
        world.water.berry_alive[:] = True
        world.step()
        gained.append(world.energy[world.alive].sum())
    good_is_a = world.water.good_kind == 0
    assert gained[1] > gained[0] if good_is_a else gained[1] < gained[0]


def test_an_uneaten_berry_gives_its_growth_to_the_other_only_when_they_share_it():
    grown = {}
    for apart in (False, True):
        water = World(replace(CFG, berries_apart=apart, n_berries=2000), 1).water
        water.berry_alive[:] = water.berry_kind == 0       # A is full, nobody eats it
        for _ in range(50):
            water._update_berries()
        grown[apart] = water.berry_alive[water.berry_kind == 1].sum()
    assert grown[False] > 1.6 * grown[True] > 0


def test_each_region_has_its_own_good_berry():
    cfg = replace(CFG, berry_regions=4, berry_swap=20)
    water = World(cfg, 1).water
    water.good_in[:] = 0
    water.good_in[5] = 1                                    # second column, second row
    centre = (np.array([[1.5, 1.5], [0.5, 1.5]]) * cfg.size / 4).astype(np.float32)
    assert water.good_at(centre).tolist() == [1, 0]
    water.berry_alive[:] = False
    water.berry_alive[:2], water.berry_kind[:2], water.berry_pos[:2] = True, 1, centre
    assert water.eat_berries(centre, 1.0).tolist() == [[0, 1], [0, 1]]
    assert water.wholesome.tolist() == [[0, 1], [0, 0]]
    good = []
    for _ in range(4000):
        water._update_berries()
        good.append(water.good_in)
    turns = (np.diff(good, axis=0) != 0).mean(0)
    assert np.all((turns > 0.03) & (turns < 0.07)) and 0 < np.mean(good) < 1


def test_cells_learn_from_the_berry_of_their_own_region():
    world = World(replace(CFG, berry_regions=4), 1)
    i = np.flatnonzero(world.alive)[:2]
    world.genes.body[i, 5:] = 1
    world._learn(i, np.array([[1, 0], [1, 0]]), np.array([[1, 0], [0, 0]]))
    assert world.learned[i[0], 0] > world.learned[i[1], 0]
