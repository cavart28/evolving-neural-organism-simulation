import numpy as np
import pytest

from microbe.brain import genome_length, mutate, random_genomes, think, N_IN
from microbe.config import Config
from microbe.environment import FOOD, TOXIN, Environment
from microbe.simulation import Simulation

CFG = Config()


@pytest.fixture
def rng():
    return np.random.default_rng(0)


def test_brain_matches_manual_calculation(rng):
    h = 3
    g = random_genomes(rng, 5, h)
    x, m = rng.normal(size=(5, N_IN)), rng.normal(size=(5, h))
    hidden, motors = think(g, x, m)
    a, b = h * (N_IN + 1), h * (N_IN + 1) + h * h
    w = g[2]
    expect = np.tanh(w[:a].reshape(h, -1) @ np.append(x[2], 1) + w[a:b].reshape(h, h) @ m[2])
    np.testing.assert_allclose(hidden[2], expect, rtol=1e-5)
    np.testing.assert_allclose(motors[2], np.tanh(w[b:].reshape(2, -1) @ np.append(expect, 1)),
                               rtol=1e-5)


def test_mutation_is_slight_and_leaves_parent_alone(rng):
    g = random_genomes(rng, 50, CFG.n_hidden)
    before = g.copy()
    child = mutate(rng, g, CFG.mutation_rate, CFG.mutation_sd)
    np.testing.assert_array_equal(g, before)
    assert 0.12 < (child != g).mean() < 0.18


def test_left_receptor_reads_left(rng):
    sim = Simulation(CFG, 0, random_genomes(rng, 1, CFG.n_hidden))
    sim.pos[0], sim.angle[0] = (60, 60), 0.0            # facing +x, so left is +y
    sim.env.chem[:] = 0
    sim.env.chem[FOOD] = sim.env.gy / CFG.size          # more food towards +y
    assert sim._sense(np.array([0]))[0, 1] > 0


def test_eating_removes_food_and_wraps(rng):
    env = Environment(CFG, rng)
    env.food_alive[:] = False
    env.food_pos[:3], env.food_alive[:3] = [[0.3, 50], [60, 60], [10, 10.5]], True
    env.is_sugar[:3] = [False, False, True]
    meals, sugars = env.eat(np.array([[119.8, 50.0], [10, 10]]), 1.4)
    assert meals.tolist() == [1, 0] and sugars.tolist() == [0, 1]
    assert env.food_alive[:3].tolist() == [False, True, False]


def test_division_shares_energy(rng):
    sim = Simulation(CFG, 0, random_genomes(rng, 1, CFG.n_hidden))
    sim.energy[0] = CFG.divide_energy
    sim._divide()
    assert sim.alive.sum() == 2
    assert sim.energy[sim.alive].sum() == pytest.approx(CFG.divide_energy)
    assert sorted(sim.generation[sim.alive]) == [0, 1]


def test_toxin_kills(rng):
    sim = Simulation(CFG, 0, random_genomes(rng, 5, CFG.n_hidden), reproduce=False)
    sim.pred_pos[:], sim.pos[:5] = 0, 60
    for _ in range(8):          # damage per step is limited, so this takes a few steps
        sim.env.chem[TOXIN] = 100
        sim.step()
    assert [d[1] for d in sim.dead] == [1] * 5


def test_same_seed_same_history():
    a, b = Simulation(CFG, 3), Simulation(CFG, 3)
    for _ in range(200):
        a.step(), b.step()
    np.testing.assert_array_equal(a.pos, b.pos)
    np.testing.assert_array_equal(a.alive, b.alive)


def test_training_saves_first_and_final_snapshots(tmp_path):
    from argparse import Namespace

    from microbe.__main__ import train
    train(Namespace(out=tmp_path, seed=0, steps=40, frames=3, log_every=20))
    data = np.load(tmp_path / "genomes.npz")
    assert {"genome_0", "genome_2", "genome_10", "genome_40"} <= set(data)


def test_burning_only_in_strong_light(rng):
    sim = Simulation(CFG, 0, random_genomes(rng, 1, CFG.n_hidden))
    sim.env.chem[TOXIN] = 0
    for level, hurts in ((CFG.burn_from - 0.1, False), (1.0, True)):
        sim.env.light[:] = level
        assert (sim._damage(sim.pos[:1])[1][0] > 0) == hurts


def test_dead_cells_become_food_unless_eaten(rng):
    sim = Simulation(CFG, 0, random_genomes(rng, 4, CFG.n_hidden))
    before = sim.env.food_alive.sum()
    sim._kill(np.array([0]), 2)
    assert sim.env.food_alive.sum() == before
    sim._kill(np.array([1]), 0)
    assert sim.env.food_alive.sum() == before + CFG.carrion
