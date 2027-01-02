"""Scent in puffs, and the gene that bridges the gaps between them."""
from dataclasses import replace

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, QUICK
from ecosystem.genome import SENSORS, mutate, random_genomes
from ecosystem.world import World

CFG = replace(EcoConfig(), **CONDITIONS[QUICK + ", plastic, smelling poisons"])


def puffs(echo: float, steps: int = 400, **more) -> tuple:
    """Constant scent of strength 1, different on the two sides, as 200 cells smell it: [steps, cells], and when there are lulls."""
    world = World(replace(CFG, lulls=0.7, lull_steps=10.0, **more), 1)
    i = np.flatnonzero(world.alive)[:200]
    world.genes.echo[i] = echo
    there, coats = np.ones((9, 400), np.float32), np.full((CFG.n_coats, 400), 2, np.float32)
    there[:, 200:] = 3
    smelt, lulls = [], []
    for _ in range(steps):
        smell, _ = world._puffs(i, there, coats)
        smelt.append(smell[4])
        lulls.append(world.lull[i].copy())
    return np.array(smelt), np.array(lulls)


def test_lulls_take_their_share_and_last_as_long_as_asked():
    _, lulls = puffs(0)
    assert abs(lulls[50:].mean() - 0.7) < 0.03
    ends = (lulls[50:-1] & ~lulls[51:]).sum() / lulls[50:-1].sum()
    assert abs(1 / ends - 10) < 1


def test_without_echo_a_lull_is_silent_and_with_it_the_scent_fades():
    smelt, lulls = puffs(0)
    assert np.all(smelt[:, :200][lulls] == 0) and np.all(smelt[:, 200:][~lulls] == 3)
    smelt, lulls = puffs(0.5)
    first = lulls[1:] & ~lulls[:-1]
    assert first.any() and np.allclose(smelt[1:, 200:][first], 1.5) and np.allclose(smelt[1:, :200][first], 0.5)
    smelt, lulls = puffs(0.5, echo_works=False)
    assert np.all(smelt[:, :200][lulls] == 0)


def test_echo_starts_at_nothing_and_mutates_only_when_asked():
    rng, every = np.random.default_rng(0), np.arange(400)
    parents = random_genomes(rng, 400, CFG, hunter=True)
    assert np.all(mutate(rng, parents[every], CFG).echo == 0)
    parents.echo[:] = 0.5
    assert 0.04 < mutate(rng, parents[every], replace(CFG, echo_sd=0.05)).echo.std() < 0.06


def test_parts_of_an_echo_add_up_to_the_whole():
    past = np.random.default_rng(0).random((5, 2 * 13))
    for one, other in (("berries", "others"), ("levels", "sides")):
        assert np.allclose(World._part(past, one) + World._part(past, other), past)
    left, right = np.split(World._part(past, "sides"), 2, 1)
    assert np.allclose(left + right, 0)
    assert (World._part(past, "berries") != 0).sum() == 5 * 4


def test_an_echo_can_be_for_the_senses_or_for_learning_alone():
    world = World(replace(CFG, lulls=0.7, lull_steps=10.0, learn_everything=True), 1)
    for _ in range(30):
        world.step()
    i = np.flatnonzero(world.alive)
    smell = np.ones((15, len(i)))
    silent = world._silenced(smell, i)
    lull = world.lull[i]
    assert lull.any() and (~lull).any()
    assert np.all(silent[4][lull] == 0) and np.all(silent[4][~lull] == 1) and np.all(silent[6] == 1) and np.all(smell == 1)

    def heard(echo_for: str) -> tuple:
        """The berry sense and the learnt steering during a lull, of the same cells at the same moment."""
        world = World(replace(CFG, lulls=0.7, lull_steps=10.0, learn_everything=True, side_senses=True,
                              evolving_senses=False, echo_for=echo_for), 1)
        world.genes.echo[:] = 1
        world.value[:], world.value[:, 12] = 0, 1
        rows = np.flatnonzero(world.alive & ~world.is_hunter)
        for _ in range(30):
            sensed = world._sense(rows)
        lull = world.lull[rows]
        return np.abs(sensed[lull][:, SENSORS.index("berry A level")]).sum(), np.abs(world.pull[lull]).sum()

    both, senses, learning = (heard(x) for x in ("all", "senses", "learning"))
    assert senses[0] == both[0] > 0 and senses[1] == 0
    assert learning[0] == 0 and learning[1] == both[1] > 0
