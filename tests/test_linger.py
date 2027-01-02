"""Neurons that let go more slowly than they take in."""
from dataclasses import replace

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.genome import N_IN, mutate, random_genomes, think
from ecosystem.world import World

CFG = replace(EcoConfig(), linger_sd=0.05)


def follow(linger: float, inputs: list, gate=()) -> list:
    """The activity of one quick neuron that hears one sense. gate: what the sense feels that opens it."""
    g = random_genomes(np.random.default_rng(0), 1, CFG, hunter=False)
    g.active[:] = np.arange(g.active.shape[1]) == 0
    g.w_in[:] = g.w_rec[:] = 0
    g.w_in[0, 0, 0], g.pace[:], g.linger[:] = 1, 1, linger
    if gate:
        g.gate[0, 0] = 1
    hidden, found = np.zeros_like(g.pace), []
    for t, x in enumerate(inputs):
        sensors = np.zeros((1, N_IN), np.float32)
        sensors[0, 0] = x
        sensors[0, 1] = gate[t] if gate else 0
        hidden, _ = think(g, sensors, hidden)
        found.append(float(hidden[0, 0]))
    return found


def test_it_takes_in_at_once_lets_go_slowly_and_changes_sides_at_once():
    a = np.tanh(1)
    assert np.allclose(follow(0.9, [1, 0, 0, -0.2, 2]), [a, 0.9 * a, 0.81 * a, np.tanh(-0.2), np.tanh(2)], atol=1e-5)
    assert np.allclose(follow(0, [1, 0, 0]), [a, 0, 0], atol=1e-6)


def test_it_evolves_only_when_asked():
    rng, every = np.random.default_rng(0), np.arange(200)
    parents = random_genomes(rng, 200, CFG, hunter=False)
    assert not mutate(rng, parents[every], replace(CFG, linger_sd=0.0)).linger.any()
    assert mutate(rng, parents[every], CFG).linger.any()


def test_a_gate_tells_nothing_to_hear_from_straight_ahead():
    a = np.tanh(1)
    assert np.allclose(follow(0.9, [1, 0, 0, 0], gate=[1, 0, 0, 1]), [a, 0.9 * a, 0.81 * a, 0], atol=1e-5)
    assert np.allclose(follow(0, [1, 1, 0], gate=[1, 0, 1]), [a, 0, 0], atol=1e-5)


def test_gates_come_and_go_only_when_asked():
    rng, every = np.random.default_rng(0), np.arange(400)
    parents = random_genomes(rng, 400, CFG, hunter=False)
    assert np.all(mutate(rng, parents[every], CFG).gate == -1)
    some = replace(CFG, gate_change=0.1)
    children = mutate(rng, parents[every], some)
    assert 0.08 < (children.gate >= 0).mean() < 0.12 and children.gate.max() < N_IN
    children.gate[:] = 3
    assert 0.08 < (mutate(rng, children[every], some).gate < 0).mean() < 0.12


def test_lingering_can_be_switched_off_without_touching_the_gene():
    hidden = []
    for works in (True, False):
        world = World(replace(CFG, linger_works=works, linger_sd=0), 1)
        world.genes.linger[:] = 1
        world.step()
        before = world.genes.linger.copy()
        world.step()
        assert before.all() and np.all(world.genes.linger == before)
        hidden.append(world.hidden.copy())
    assert np.abs(hidden[0] - hidden[1]).max() > 0.01
