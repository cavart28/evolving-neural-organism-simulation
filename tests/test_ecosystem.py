from collections import Counter
from dataclasses import replace

import numpy as np
import pytest

from ecosystem.chemistry import ENERGY, N_MOL, N_SITES, TOXICITY, metabolise
from ecosystem.config import EcoConfig
from ecosystem.genome import ARMOUR, LEARNING, MIXING, N_IN, PAIN, SENSORS, SPIKE, empty, mix, mutate, random_genomes, think
from ecosystem.water import Water
from ecosystem.world import World

CFG = EcoConfig()


@pytest.fixture
def rng():
    return np.random.default_rng(0)


def test_molecules_and_energy_are_conserved(rng):
    inside = rng.random((20, N_MOL)).astype(np.float32)
    enzymes = rng.random((20, N_MOL, N_SITES)) * (rng.random((20, N_MOL, N_SITES)) < 0.3)
    left, energy = metabolise(inside, enzymes)
    assert (left >= -1e-6).all()
    np.testing.assert_allclose(left.sum(1), inside.sum(1), rtol=1e-4)
    np.testing.assert_allclose(left @ ENERGY + energy, inside @ ENERGY, rtol=1e-4)


def test_enzyme_chain_turns_toxin_into_food():
    toxin = np.eye(N_MOL, dtype=np.float32)[[7]]
    chain = np.zeros((1, N_MOL, N_SITES))
    assert metabolise(toxin, chain)[0] @ TOXICITY == pytest.approx(1)
    chain[0, 0b111, 1] = 1                                  # 111 -> 101
    left, first = metabolise(toxin, chain)
    assert left @ TOXICITY == pytest.approx(0)
    chain[0, 0b101, 2] = chain[0, 0b001, 0] = 1             # -> 001 -> 000
    assert metabolise(toxin, chain)[1] == pytest.approx(12) and first == pytest.approx(4)


def test_new_neuron_does_not_change_behaviour(rng):
    cfg = replace(CFG, neuron_change=0.5, wire_change=0.0, pace_sd=0.0, mutation_rate=0)
    parents = random_genomes(rng, 60, cfg, False)
    children = mutate(rng, parents[np.arange(60)], cfg)
    grown = children.size == cfg.start_neurons + 1
    assert grown.any()
    x, a, b = rng.normal(size=(60, N_IN)), *np.zeros((2, 60, cfg.max_neurons))
    for _ in range(4):
        a, before = think(parents, x, a)
        b, after = think(children, x, b)
    np.testing.assert_allclose(before[grown], after[grown], atol=1e-6)


def _duel(rng, spike, armour):
    """One hunter right behind one grazer, striking as hard as it can."""
    g, h = random_genomes(rng, 1, CFG, False), random_genomes(rng, 1, CFG, True)
    g.body[:, ARMOUR], h.body[:, SPIKE] = armour, spike
    w = World(CFG, 0, [g, h], reproduce=False)
    s = CFG.max_grazers
    w.pos[0], w.pos[s], w.angle[s] = (50, 50), (48, 50), 0
    w.motors[s, 2] = 1
    w.genes.acuity[:] = 1                                   # perfect senses
    return w, w._fight()


def test_spikes_hurt_and_armour_protects(rng):
    s = CFG.max_grazers
    wounds = {k: _duel(rng, *k)[1] for k in ((0, 0), (1, 0), (1, 1))}
    assert wounds[0, 0][0][0] == 0
    assert wounds[1, 0][0][0] > wounds[1, 1][0][0] > 0
    assert wounds[1, 0][1][s] == pytest.approx(CFG.digest * wounds[1, 0][0][0])
    assert wounds[1, 0][2][0] == s


def test_hunter_feels_prey_on_its_left(rng):
    w, _ = _duel(rng, 1, 0)
    w.pos[0] = (48, 53)
    side, ahead = w._feel_vibration()[CFG.max_grazers]
    assert side > 0 and abs(ahead) < 1e-5


def test_world_is_reproducible_and_finite():
    a, b = World(CFG, 3), World(CFG, 3)
    for _ in range(120):
        a.step(), b.step()
    np.testing.assert_array_equal(a.energy, b.energy)
    assert np.isfinite(a.energy).all() and np.isfinite(a.water.chem).all()
    assert (~a.genes.active[a.alive]).sum() == (a.alive.sum() * CFG.max_neurons
                                                - a.genes.size[a.alive].sum())


def test_crowded_cells_cannot_create_molecules_or_energy(rng):
    from ecosystem.water import Water
    water = Water(CFG, rng)
    pos = np.full((40, 2), water.toxin_pos[0])          # 40 cells on one vent
    before = water.chem[:N_MOL].sum((1, 2))
    tile, outside, share = water.take_in(pos)
    left, energy = metabolise(outside, np.full((40, N_MOL, N_SITES), 0.33))
    water.give_back(tile, share[:, None] * (left - outside))
    after = water.chem[:N_MOL].sum((1, 2))
    assert after.sum() == pytest.approx(before.sum(), rel=1e-4)
    assert (share * energy).sum() == pytest.approx((before - after) @ ENERGY, rel=1e-3)


def _material(w):
    return w.water.loose.sum() + w.water.built.sum() + w.load.sum()


def test_building_material_is_conserved():
    w = World(CFG, 5)
    before = _material(w)
    for _ in range(300):
        w.step()
    assert w.water.built.sum() > 1
    assert _material(w) == pytest.approx(before, rel=1e-3)


def test_structures_hinder_rivals_shelter_owners_and_trap_toxin(rng):
    s = CFG.max_grazers
    open_wound = _duel(rng, 1, 0)[1][0][0]
    w, _ = _duel(rng, 1, 0)
    w.water.built[0] = 1                                    # mud everywhere, by its family
    angle = 2 * np.pi * w.genes.hue[0]
    w.water.mark[0] = np.cos(angle), np.sin(angle)
    assert w._fight()[0][0] == pytest.approx(open_wound / (1 + CFG.shelter), rel=1e-4)
    both = np.array([0, s])
    assert w._structure_at(w.pos[both], False, both).tolist() == pytest.approx([0, 1])
    toxin = w.water.chem[7].sum()
    w.water._update_structures()
    assert w.water.bound[7].sum() == pytest.approx(CFG.binding / 2 * toxin, rel=1e-3)
    assert w.water.bound[7].sum() + w.water.chem[7].sum() == pytest.approx(toxin, rel=1e-3)


def test_shared_structures_need_two_builders(rng):
    w, _ = _duel(rng, 1, 0)
    tile = np.array([10])
    w.water.add(0, tile, np.array([0.5]), np.array([1]), np.array([0.3]))
    w.water.add(0, tile, np.array([0.5]), np.array([1]), np.array([0.3]))
    assert not w.water.shared.any()
    w.water.add(0, tile, np.array([0.5]), np.array([2]), np.array([0.3]))
    assert w.water.shared.sum() == 1


def test_nests_serve_the_family_only(rng):
    w, _ = _duel(rng, 1, 0)
    tile = np.array([10, 10])
    w.water.add(0, tile, np.array([0.5, 0.5]), np.array([1, 2]), np.array([0.99, 0.01]))
    near, far = w.water.kinship(0, tile, np.array([0.0, 0.5]))      # marks wrap around at 1
    assert near > 0.95 and far < 0.01
    w.water.built[0], wounds = 1, []
    for family in (0.0, 0.5):
        w.water.mark[0] = np.cos(2 * np.pi * family), np.sin(2 * np.pi * family)
        w.genes.hue[0] = 0.0
        wounds.append(w._fight()[0][0])
    assert wounds[0] < wounds[1] / 2


def test_scent_pulses_average_to_steady_scent(rng):
    cfg = replace(CFG, pulse_period=240)
    from ecosystem.water import Water
    water, pos = Water(cfg, rng), rng.uniform(0, cfg.size, (50, 2))
    strength = []
    for water.clock in range(cfg.pulse_period):
        strength.append(water.smelling(pos))
    strength = np.array(strength)
    assert (strength == 0).any(0).all()             # every region goes quiet at times
    np.testing.assert_allclose(strength.mean(0), 1, atol=0.05)


def test_calls_are_heard_by_both_species(rng):
    from ecosystem.genome import SENSORS
    w, _ = _duel(rng, 1, 0)
    s = CFG.max_grazers
    w.water.call(0, w.pos[[0]], np.array([5.0]))
    heard = w._sense(np.array([0, s]))
    assert heard[0, SENSORS.index("own kind call")] > 0
    assert heard[1, SENSORS.index("rival call")] > 0
    assert heard[1, SENSORS.index("own kind call")] == 0


def test_cells_learn_which_berry_is_good_and_relearn_after_a_swap(rng):
    from ecosystem.genome import LEARNING, PAIN, SENSORS
    from ecosystem.water import BERRY_A
    w, _ = _duel(rng, 1, 0)
    me, scent = np.array([0]), SENSORS.index("learnt scent level")
    w.genes.body[0, LEARNING], w.genes.body[0, PAIN] = 0.8, 1.0
    w.water.chem[BERRY_A] = 1
    assert w._sense(me)[0, scent] == 0                      # newborns know nothing
    for w.water.good_kind, sign in ((0, 1), (1, -1)):
        for _ in range(3):
            w._learn(me, np.array([[1, 0]]))
        assert sign * w._sense(me)[0, scent] > 0.5


def test_berries_feed_or_poison(rng):
    w, _ = _duel(rng, 1, 0)
    w.water.berry_alive[:] = False
    w.water.berry_pos[0], w.water.berry_alive[0] = w.pos[0] + 0.5, True
    assert w.water.eat_berries(w.pos[[0]], 2.0).tolist() == [[1, 0]]
    assert not w.water.berry_alive[0]


def test_handicap_is_inherited_and_removes_only_that_ability(rng):
    g = [random_genomes(rng, 60, CFG, False), random_genomes(rng, 20, CFG, True)]
    for x in g:
        x.handicap[::2] = True
    assert mutate(rng, g[0][np.arange(60)], CFG).handicap.tolist() == g[0].handicap.tolist()
    w = World(CFG, 0, g, reproduce=False, handicap="memory")
    for _ in range(3):
        w.step()
    assert (w.lacking == "memory") and not w._lack(np.arange(60), "calling").any()
    same = World(CFG, 0, g, reproduce=False, handicap="nothing")
    plain = World(CFG, 0, [replace(x, handicap=np.zeros(len(x), bool)) for x in g],
                  reproduce=False)
    for _ in range(50):
        same.step(), plain.step()
    np.testing.assert_array_equal(same.pos, plain.pos)      # the placebo does nothing


def test_cold_drains_energy_and_nests_keep_warm(rng):
    lost = []
    for warmth, mud in ((1.0, 0), (0.0, 0), (0.0, 1)):
        w, _ = _duel(np.random.default_rng(1), 1, 0)
        w.alive[1:] = False
        w.genes.w_out[:] = w.genes.reflex[:] = 0
        w.water._update_temperature = lambda: None
        w.water.warmth[:] = warmth
        w.water.built[0] = mud
        angle = 2 * np.pi * w.genes.hue[0]
        w.water.mark[0] = np.cos(angle), np.sin(angle)
        for a in (w.water.food_alive, w.water.berry_alive, w.water.chem, w.water.light):
            a[...] = 0
        before = w.energy[0]
        w.step()
        lost.append(before - w.energy[0])
    assert lost[0] < lost[2] < lost[1]


def test_pain_lingers_and_is_needed_to_learn_what_is_bad(rng):
    from ecosystem.genome import LEARNING, PAIN
    w = World(CFG, 0, [random_genomes(rng, 2, CFG, False), random_genomes(rng, 1, CFG, True)])
    i = np.arange(2)
    w.genes.body[i, LEARNING], w.genes.body[i, PAIN] = 1.0, (1.0, 0.0)
    w._feel(i, np.array([0.5, 0.5]))
    w._feel(i, np.zeros(2))
    assert w.pain[0] > 0.4 and w.pain[1] == 0
    w.water.good_kind = 1
    w._learn(i, np.array([[1, 0], [1, 0]]))
    assert w.learned[0, 0] == -1 and w.learned[1, 0] == 0


def test_missing_senses_are_silent_and_dull_ones_noisy(rng):
    from ecosystem.genome import SENSORS
    w = World(CFG, 0, [random_genomes(rng, 300, CFG, False), random_genomes(rng, 1, CFG, True)])
    i, k = np.arange(300), SENSORS.index("own energy")
    w.genes.acuity[i] = 0
    assert (w._sense(i) == 0).all()
    spread = []
    for acuity in (1.0, 0.2):
        w.genes.acuity[i, k] = acuity
        spread.append(w._sense(i)[:, k].std())
    assert spread[0] < 1e-6 < 0.3 < spread[1]


def test_senses_can_be_gained_and_lost(rng):
    g = random_genomes(rng, 400, CFG, False)
    before = g.acuity > 0
    for _ in range(10):
        g = mutate(rng, g[np.arange(400)], CFG)
    after = g.acuity > 0
    assert (before & ~after).any() and (~before & after).any()
    assert g.acuity.min() >= 0 and g.acuity.max() <= 1


def test_wiring_changes_but_does_not_grow_by_itself(rng):
    g = random_genomes(rng, 400, CFG, False)
    first, before = g.wires.mean(), (g.w_in[:, 0, :-1] != 0)
    for _ in range(20):
        g = mutate(rng, g[np.arange(400)], replace(CFG, neuron_change=0.0, sense_gain=0.0,
                                                  sense_sd=0.0))
    after = g.w_in[:, 0, :-1] != 0
    assert (before & ~after).any() and (~before & after).any()
    assert abs(g.wires.mean() - first) < 0.15 * first


def test_slow_neurons_hold_on_to_the_past(rng):
    g = random_genomes(rng, 2, replace(CFG, start_neurons=1), False)
    g.w_in[:], g.w_rec[:], g.pace[0], g.pace[1] = 0, 0, 1.0, 0.05
    hidden = np.ones((2, CFG.max_neurons), np.float32)
    now, _ = think(g, np.zeros((2, N_IN), np.float32), hidden)
    assert now[0, 0] == 0 and now[1, 0] > 0.9


def test_losing_a_group_of_senses_silences_only_that_group(rng):
    from ecosystem.world import SENSE_GROUPS
    g = [random_genomes(rng, 60, CFG, False), random_genomes(rng, 20, CFG, True)]
    for x in g:
        x.acuity[:] = 1
        x.handicap[::2] = True
    w = World(CFG, 0, g, reproduce=False, handicap="danger senses")
    w.step()
    i = np.flatnonzero(w.alive)
    lost, group = w.genes.handicap[i], SENSE_GROUPS["danger senses"]
    others = np.setdiff1d(np.arange(w.sensors.shape[1]), group)
    seen = w.sensors[i]
    assert not seen[lost][:, group].any()
    assert seen[~lost][:, group].any()
    assert (seen[lost][:, others].any(0) == seen[~lost][:, others].any(0)).all()


def test_mixed_children_have_whole_neurons_from_both_parents(rng):
    a, b = random_genomes(rng, 50, CFG, False), random_genomes(rng, 50, CFG, False)
    a.active[:], b.active[:] = False, False
    a.active[:, 0], b.active[:, 1] = True, True
    before, child = a.as_dict(), mix(rng, a, b)
    for k, v in before.items():                                 # the mother is unchanged
        np.testing.assert_array_equal(getattr(a, k), v)
    assert (child.size >= 1).all() and set(child.size.tolist()) == {1, 2}
    has = child.active[:, 1]
    np.testing.assert_array_equal(child.w_in[has, 1], b.w_in[has, 1])
    np.testing.assert_array_equal(child.w_out[has, :, 1], b.w_out[has, :, 1])
    assert not child.w_in[~has, 1].any()
    from_b = (child.acuity == b.acuity) & (a.acuity != b.acuity)
    assert 0.3 < from_b.sum() / (a.acuity != b.acuity).sum() < 0.7
    np.testing.assert_array_equal(child.hue, a.hue)
    np.testing.assert_array_equal(child.body[:, MIXING], a.body[:, MIXING])


@pytest.mark.parametrize("gap, gene, cfg, mixed", [
    (2, 1, CFG, 1), (20, 1, CFG, 0), (2, 0, CFG, 0), (2, 1, replace(CFG, mixing=False), 0)])
def test_only_willing_cells_mix_with_near_neighbours(rng, gap, gene, cfg, mixed):
    w = World(cfg, 0, [random_genomes(rng, 2, cfg, False), random_genomes(rng, 1, cfg, True)],
              reproduce=False)
    w.pos[0], w.pos[1] = (159, 50), ((159 + gap) % 160, 50)     # across the edge of the world
    w.genes.body[0, MIXING] = gene
    w._conceive(np.array([0]), w.ranges[0])
    assert w.tally["grazer_mixed"] == mixed


def test_hunters_break_down_toxin_but_do_not_feed_on_it(rng):
    gained = []
    for use in (0.0, 1.0):
        w = World(replace(CFG, hunter_chemistry=use), 0,
                  [random_genomes(np.random.default_rng(s), 5, CFG, bool(s)) for s in (0, 1)],
                  reproduce=False)
        w.genes.enzymes[:] = 1
        w.water.chem[7] = 1.0
        w.step()
        gained.append(w.energy[w.alive])
    more = gained[1] - gained[0]
    np.testing.assert_allclose(more[:5], 0, atol=1e-5)          # grazers: no difference
    assert (more[5:] > 0).all()


def test_blooms_make_food_clumped_but_not_scarcer():
    alive, near = [], []       # near: other food within 3 units of each particle
    for n in (0, 8):
        cfg = replace(CFG, n_blooms=n, food_decay=0.0)
        w = Water(cfg, np.random.default_rng(0))
        w.food_alive[:] = False
        w._grow(400)
        spots = w.food_pos[w.food_alive]
        alive.append(len(spots))
        gap = (spots[:, None] - spots[None] + cfg.size / 2) % cfg.size - cfg.size / 2
        near.append(((gap**2).sum(2) < 9).sum() / 400 - 1)
    assert alive == [400, 400] and near[1] > 4 * near[0], near


def test_a_well_aimed_bite_is_stronger(rng):
    wounds = []
    for turn in (0.0, 0.3, 0.8, np.pi):
        w, _ = _duel(rng, 1, 0)
        w.angle[CFG.max_grazers] = turn
        wounds.append(w._fight()[0][0])
    assert wounds[0] > wounds[1] > wounds[2] > 2 * wounds[3] == 0


def test_immigrants_are_strangers_and_copies_are_not(rng):
    for share in (0.0, 1.0):
        w = World(replace(CFG, immigrants=share), 0, [random_genomes(rng, 40, CFG, False),
                                                      random_genomes(rng, 1, CFG, True)])
        w.genes.hue[w.ranges[1]] = 0.5
        w._guard_against_extinction()
        hue = w.genes.hue[w.ranges[1]][w.alive[w.ranges[1]]]
        assert len(hue) == CFG.min_hunters
        assert (np.abs(hue - 0.5) < 0.1).all() == (share == 0)


def test_new_senses_can_come_connected(rng):
    for wired in (False, True):
        cfg = replace(CFG, sense_gain=1.0, wire_change=0.0, wired_senses=wired)
        g = random_genomes(rng, 20, cfg, False)
        g.acuity[:], g.w_in[:] = 0, 0
        child = mutate(rng, g, cfg)
        connected = (child.w_in[:, :, :-1] != 0).any(1)
        assert (child.acuity > 0).all() and connected.all() == wired == connected.any()


def test_a_reflex_steers_without_neurons(rng):
    g = random_genomes(rng, 1, CFG, True)
    g.w_out[:] = g.reflex[:] = 0
    g.reflex[0, 1, 3] = 1.0                                     # sense 3 -> turn
    x = np.zeros((1, N_IN))
    x[0, 3] = 0.5
    turn = think(g, x, np.zeros((1, CFG.max_neurons)))[1][0]
    assert turn[1] == pytest.approx(np.tanh(0.5)) and not turn[[0, 2, 3, 4]].any()


def test_reflexes_are_gained_and_lost_only_if_allowed(rng):
    for allowed in (False, True):
        cfg = replace(CFG, reflexes=allowed)
        g = random_genomes(rng, 200, cfg, False)
        assert (g.reflex != 0).any() == allowed
        child = mutate(rng, g[np.arange(200)], cfg)
        assert ((child.reflex != 0) & (g.reflex == 0)).any() == allowed


def test_a_still_cell_cannot_be_felt_if_stillness_hides(rng):
    g, h = random_genomes(rng, 2, CFG, False), random_genomes(rng, 1, CFG, True)
    felt = {}
    for hides in (False, True):
        w = World(replace(CFG, stillness_hides=hides), 0, [g, h], reproduce=False)
        s = CFG.max_grazers
        w.pos[0], w.pos[1], w.pos[s], w.angle[s] = (50, 52), (50, 44), (50, 50), 0
        w.stir[0], w.stir[1] = 0, 1                         # the nearer grazer keeps still
        felt[hides] = w._feel_vibration()[s, 0]
        w.stir[1] = 0
        silent = not w._feel_vibration()[s].any()
        assert silent == hides
    assert felt[False] > 0 > felt[True]                     # left: the near one, right: the far one


def test_without_side_senses_no_sense_shows_the_way():
    from ecosystem.genome import SENSORS
    for on in (True, False):
        w = World(EcoConfig(side_senses=on, evolving_senses=False), 0)
        for _ in range(5):
            w.step()
        seen = {name for name, s in zip(SENSORS, np.abs(w.sensors).max(0)) if s > 0}
        assert "food level" in seen
        assert ("food left-right" in seen) == ("food change" in seen) == on
        assert on or not any(name.endswith(("left-right", "change")) for name in seen)


def test_children_keep_experience_only_if_asked(rng):
    for keep in (True, False):
        w = World(replace(CFG, keep_experience=keep), 0)
        w.energy[:] = 1
        w.energy[0], w.learned[0], w.hidden[0, 0] = 1000, (1, -1), 0.5
        before = w.next_id
        w._divide()
        child = np.flatnonzero(w.alive & (w.id >= before))
        assert len(child) == 1
        assert (w.learned[child[0]] == ((1, -1) if keep else (0, 0))).all()
        assert (np.abs(w.hidden[child[0]]).sum() > 0) == (keep and bool(w.genes.active[child[0], 0]))


def test_implanted_brains_replace_only_the_mind(rng):
    from ecosystem.implant import SHARE, TESTS, brain, implant
    natives = random_genomes(rng, 50, CFG, False)
    for kinds in TESTS.values():
        for kind in kinds:
            new = brain(kind, CFG)
            g = implant(rng, natives, new)
            marked = g.handicap
            assert marked.sum() == round(SHARE * 50)
            assert (g.reflex[marked] == new.reflex[0]).all() and (g.pace[marked] == new.pace[0]).all()
            assert (g.reflex[~marked] == natives.reflex[~marked]).all()
            assert (g.enzymes == natives.enzymes).all() and (g.body[:, :3] == natives.body[:, :3]).all()


def test_shells_open_only_for_persistent_or_joint_work(rng):
    cfg = replace(CFG, n_shells=1, shell_growth=0.0)
    steps = {}
    for workers, effort in ((1, 1.0), (2, 1.0), (1, 0.2)):
        water = Water(cfg, np.random.default_rng(0))
        water.shell_alive[:] = True
        pos = np.repeat(water.shell_pos, 3, 0)
        pos[2] += 10                                        # too far away to work or to share
        gained, t = np.zeros(3), 0
        while not gained.any() and t < 60:
            water._update_shells()
            gained, t = water.hammer(pos, np.array([effort, effort * (workers == 2), 1]))[0], t + 1
        steps[workers, effort] = t
        if gained.any():
            assert gained.tolist() == [15, 15, 0]           # the idle neighbour shares too
    assert steps[2, 1.0] < steps[1, 1.0] < 20 and steps[1, 0.2] == 60


def test_berries_are_eaten_by_the_nearest_cell_in_reach(rng):
    water = Water(CFG, np.random.default_rng(0))
    for _ in range(20):
        water.berry_alive[:] = True
        pos, reach = rng.uniform(0, CFG.size, (150, 2)), 1.4
        gap = (water.berry_pos[:, None] - pos[None] + CFG.size / 2) % CFG.size - CFG.size / 2
        far = (gap**2).sum(2)
        eaten = far.min(1) < reach**2
        expected = np.zeros((150, 2))
        np.add.at(expected, (far.argmin(1)[eaten], water.berry_kind[eaten]), 1)
        assert (water.eat_berries(pos, reach) == expected).all() and expected.any()
        assert (water.berry_alive == ~eaten).all()
        water.berry_pos[:] = rng.uniform(0, CFG.size, water.berry_pos.shape)


def test_any_smell_gains_the_value_of_what_happened(rng):
    cfg = EcoConfig(learn_everything=True)
    w = World(cfg, 0)
    i = np.flatnonzero(w.alive)[:3]
    w.genes.body[i, LEARNING] = 0.5, 0.5, 0             # the third cannot learn
    toxin, shell, light = 2, 14, 6
    for _ in range(30):
        w.usual[i] = 0
        w.smelled[i] = 0
        w.smelled[i, light] = w.usual[i, light] = 1     # always there: no news
        w.smelled[i, shell] = 1
        w._associate(i, np.full(3, 20.0), np.zeros(3))  # feeding at a shell
        w.smelled[i, shell], w.smelled[i, toxin] = 0, 1
        w.usual[i, light] = 1
        w._associate(i, np.zeros(3), np.full(3, 0.8))   # hurt in toxin
    assert (w.value[i[:2], shell] > 0.5).all() and (w.value[i[:2], toxin] < -0.5).all()
    assert np.allclose(w.value[i[:2], light], 0) and (w.value[i[2]] == 0).all()


def test_a_cell_that_was_born_blank_learns_to_find_food():
    from ecosystem.arena import contest
    from ecosystem.implant import value_grazer
    cfg, hunters = EcoConfig(learn_everything=True), random_genomes(np.random.default_rng(0), 40, EcoConfig(), True)
    food = [contest((cfg, 1, value_grazer(cfg, False, learns)[np.zeros(10, int)], hunters, True, ((), ())))[0]
            for learns in (False, True)]
    assert food[1] > 1.5 * food[0]


def test_a_head_start_is_a_connection_that_can_be_lost(rng):
    from ecosystem.genome import SENSORS
    k, cfg = SENSORS.index("learnt scent left-right"), EcoConfig(head_start=True)
    g = random_genomes(rng, 200, cfg, False)
    assert (g.acuity[:, k] == 1).all() and (g.reflex[:, 1, k] == 2.5).all()
    for _ in range(300):
        g = mutate(rng, g[np.arange(200)], cfg)
    assert (g.reflex[:, 1, k] == 0).any() or (g.acuity[:, k] == 0).any()


def test_learners_and_others_compete_in_worlds_that_differ_in_one_setting():
    from ecosystem.danger import compete
    rows = [compete((1, 20, 5, "berry_swap", 100.0, 7, swap)) for swap in (False, True)]
    assert all(r["setting"] == "berry_swap" and r["value"] == 100 for r in rows)
    assert abs(sum(r["share"] for r in rows) - 1) < 0.2     # the halves change roles


def test_descendants_meet_their_ancestors():
    from ecosystem.descent import meet_ancestors
    row = meet_ancestors((1, 20, 40, 40, 5, 7))
    assert row["hunters"] == 40 and 0.3 < row["share"] < 0.7


def test_grazers_of_every_moment_meet_hunters_of_every_moment(monkeypatch):
    from ecosystem import arena, timeshift
    monkeypatch.setattr(arena, "N_STEPS", 5)
    row = timeshift.meet_all((timeshift.CONDITION, 1, (10, 20, 30), 1))
    assert np.shape(row["eaten, own bodies"]) == np.shape(row["food, equal bodies"]) == (3, 3)
    assert len(row["hunter spike"]) == 3


def test_reefs_slow_hunters_shelter_grazers_and_hold_little_food(rng):
    world = World(EcoConfig(n_reefs=12), 0)
    reef = world.water.reef
    assert 0.02 < (reef > 0.5).mean() < 0.3 and World(EcoConfig(), 0).water.reef.max() == 0
    for _ in range(100):
        world.step()
    water = world.water
    berries = water.berry_pos[water.berry_alive]
    inside = (reef.reshape(-1)[water.tiles(berries)] > 0.9).mean()
    assert inside < 0.5 * (reef > 0.9).mean()

    def bite_and_path(place):
        w = World(EcoConfig(n_reefs=12), 0)
        g, h = 0, w.ranges[1][0]
        w.alive[:] = False
        w.alive[[g, h]] = True
        w.pos[g], w.pos[h], w.angle[h] = place, place - [2, 0], 0
        w.genes.body[g, ARMOUR], w.genes.body[h, SPIKE], w.motors[h] = 0, 1, 1
        return w._fight()[0][g]
    tile = np.array(np.unravel_index([reef.argmax(), reef.argmin()], reef.shape))[::-1].T * 2.0
    assert bite_and_path(tile[0]) < 0.3 * bite_and_path(tile[1])


def test_toxin_can_be_useless_as_food_and_still_be_made_harmless():
    energy = []
    for share in (0.0, 1.0):
        world = World(EcoConfig(grazer_chemistry=share), 0)
        world.genes.enzymes[:] = 1
        for _ in range(20):
            world.step()
        energy.append(world.tally["chem_energy"])
    assert energy[0] == 0 < energy[1]


def test_every_group_of_clues_names_real_senses(monkeypatch):
    from ecosystem import arena, clues
    monkeypatch.setattr(arena, "N_STEPS", 5)
    assert all(clues.sensors(group) for group in clues.GROUPS)
    condition = "only berries, learns everything, head start"
    assert all(np.isfinite(clues.food((condition, 1, 20, x, 0))) for x in ("nothing", "memory", "pain"))


def test_implanted_cells_are_followed_and_their_deaths_counted():
    from ecosystem.implant import follow
    condition = "only berries, learns everything, head start, fair kills, no toxin eaters, quick swaps"
    row = follow((condition, "born blank, learns", 1, 20, 500, 3, {"berry_harm": 1.0}))
    assert len(row["share"]) == 1 and np.shape(row["died"]) == np.shape(row["lived"]) == (2, 2)
    assert 0 < np.sum(row["died"]) < np.sum(row["lived"])


def test_a_mark_that_changes_nothing_is_followed_in_every_kind_of_world():
    from ecosystem.drift import CHANGES, QUICK, follow_mark, merit, takeover
    assert takeover(np.array([0.5, 0.5])) == 0 and takeover(np.array([0.0, 1.0])) == 1
    assert merit(np.array([[1.0, 1.0], [0.0, 0.0]])) == 1       # the same half wins in both worlds
    assert merit(np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [0.0, 0.0]])) == 0
    for change in CHANGES:
        row = follow_mark((QUICK, change, 1, 20, 100, 5, 5))
        assert len(row["share"]) == 1 and 0 < row["share"][0] < 1
        assert (row["grazers"][0] > 500) == change.startswith("larger")        # it holds more


def test_the_large_world_is_four_worlds_of_the_same_density():
    from ecosystem.experiment import CONDITIONS, QUICK, TESTED_IN
    small, large = (replace(EcoConfig(), **CONDITIONS[c]) for c in (QUICK, QUICK + ", large"))
    assert TESTED_IN[QUICK + ", large"] == QUICK
    for name in ("n_berries", "berry_growth", "max_grazers", "berry_patches"):
        assert getattr(large, name) / large.size**2 == getattr(small, name) / small.size**2
    assert large.size / large.grid == small.size / small.grid
    assert large.berry_swap == small.berry_swap


def test_gentle_rewiring_cuts_fewer_wires_and_changes_nothing_else():
    from ecosystem.experiment import CONDITIONS, QUICK, TESTED_IN
    name = QUICK + ", gentle rewiring"
    assert CONDITIONS[name] == CONDITIONS[QUICK] | {"wire_change": 0.1} and TESTED_IN[name] == QUICK


def test_the_rewiring_rate_is_inherited_and_evolves_only_if_asked():
    from ecosystem.genome import mutate, random_genomes
    cfg = replace(EcoConfig(), neuron_change=0.0, sense_gain=0.0, mixing=False)
    parents = random_genomes(np.random.default_rng(0), 400, cfg, False)
    parents.care[:200] = 0.05
    child = mutate(np.random.default_rng(1), parents[np.arange(400)], cfg)
    cut = sum(((getattr(parents, w) != 0) & (getattr(child, w) == 0)).sum((1, 2))
              for w in ("w_in", "w_rec", "w_out", "reflex"))
    assert cut[200:].sum() > 120 and cut[:200].sum() < 30       # about 200 and 10: careful copies are intact
    assert np.array_equal(child.care, parents.care)
    child = mutate(np.random.default_rng(1), parents[np.arange(400)], replace(cfg, care_sd=0.2))
    low, high = np.log(cfg.care_limits)
    assert low == pytest.approx(-high)      # else chance alone would push the rate to one side
    assert 0.1 < np.log(child.care / parents.care).std() < 0.3


def test_pairs_near_misses_no_pair_and_around_wraps():
    from ecosystem.water import around, pairs_near
    rng = np.random.default_rng(3)
    a, b = rng.uniform(0, 20, 60), rng.uniform(0, 20, 40)
    found = set(zip(*(x.tolist() for x in pairs_near(a, b, 1.5, 20))))
    gap = np.abs((a[:, None] - b[None] + 10) % 20 - 10)
    assert set(zip(*(x.tolist() for x in np.nonzero(gap < 1.5)))) <= found
    assert len(found) == (gap < 1.501).sum()         # the margin for rounding
    c = rng.random((2, 7, 7))
    assert np.allclose(around(c), sum(np.roll(c, k, axis) for k in (1, -1) for axis in (1, 2)))


def test_plastic_synapses_turn_a_cell_to_what_it_learnt_without_any_wire():
    cfg = replace(CFG, plastic=2.5)
    g = random_genomes(np.random.default_rng(0), 3, cfg, False)
    for w in (g.w_in, g.w_rec, g.w_out, g.reflex):
        w[:] = 0
    senses, hidden = np.zeros((3, N_IN), np.float32), np.zeros((3, cfg.max_neurons), np.float32)
    turn = think(g, senses, hidden, np.array([1.0, 0.0, -1.0]))[1][:, 1]
    assert turn[0] > 0.5 and turn[1] == 0 and turn[2] < -0.5

    from ecosystem.experiment import CONDITIONS, QUICK, without
    world = World(replace(EcoConfig(), **CONDITIONS[QUICK + ", plastic"]), 1)
    for _ in range(60):
        world.step()
    live = np.flatnonzero(world.alive)
    assert np.abs(world.pull).max() > 0.1       # they have learnt something and act on it
    assert not without(world.genes[live], "brain").body[:, LEARNING].any()


def test_a_stopped_run_goes_on_as_if_nothing_had_happened(tmp_path, monkeypatch):
    from ecosystem import experiment
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(experiment, "CHECKPOINT", 40)
    monkeypatch.setattr("ecosystem.arena.N_STEPS", 5)
    job = ("everything", 3, [30, 90], 1)
    whole = experiment._worth(job)
    assert not list(tmp_path.glob("runs/lineages/*.pkl"))
    kept = [experiment._evolve(("everything", 3, t)) for t in (30, 90)]     # found on disk
    for f in tmp_path.glob("runs/lineages/*.npz"):
        f.unlink()
    for old, t in zip(kept, (30, 90)):                                      # evolved again
        assert np.array_equal(old[0].w_in, experiment._evolve(("everything", 3, t))[0].w_in)
    step, stop = World.step, [60]

    def dies(world):
        if world.t == stop[0]:
            raise KeyboardInterrupt
        step(world)
    monkeypatch.setattr(World, "step", dies)
    with pytest.raises(KeyboardInterrupt):
        experiment._worth(job)
    stop[0] = -1
    assert len(list(tmp_path.glob("runs/lineages/*.pkl"))) == 1
    assert experiment._worth(job) == whole


def test_rival_minds_keep_their_descent_and_without_mutation_their_wires():
    from ecosystem.minds import MINDS, mind, rival_minds
    cfg = EcoConfig()
    assert mind("learns", cfg).body[0, LEARNING] > 0 and mind("loves A", cfg).body[0, LEARNING] == 0
    row = rival_minds(("no mutation", 1, 20, 100, 5, 100))
    assert len(row["share"]) == 1 and len(row["share"][0]) == len(MINDS)
    assert abs(sum(row["share"][0]) - 1) < 0.01 and row["learnt reflex"] == 2.5


def test_large_worlds_are_tested_at_the_usual_size():
    from ecosystem.experiment import CONDITIONS, TESTED_IN, larger, usual_size
    assert usual_size(larger(EcoConfig())) == EcoConfig() == usual_size(EcoConfig())
    both = replace(EcoConfig(), **CONDITIONS["large, gentle rewiring"])
    assert both == replace(larger(EcoConfig()), wire_change=0.1)
    assert TESTED_IN["large, gentle rewiring"] == "everything"


def test_without_neurons_the_reflexes_still_work(rng):
    from ecosystem.experiment import without
    g = random_genomes(rng, 50, EcoConfig(), False)
    senses, still = rng.normal(0, 1, (50, N_IN)).astype(np.float32), np.zeros_like(g.active, np.float32)
    motors = think(without(g, "neurons"), senses, still)[1]
    assert not np.allclose(motors, think(without(g, "brain"), senses, still)[1])
    reflexes = np.tanh((g.reflex @ senses[:, :, None])[:, :, 0] + g.w_out[:, :, -1])
    assert np.allclose(motors, reflexes, atol=1e-5)


def test_hunters_learn_which_prey_is_poisonous_and_hold_back():
    from ecosystem.experiment import CONDITIONS, QUICK
    cfg = replace(EcoConfig(), **CONDITIONS[QUICK + ", plastic, poison"], poison_swap=1e9)
    w = World(cfg, 1)
    bad, good = w.bad_coat, 1 - w.bad_coat
    g, h = (np.flatnonzero(w.alive & (w.is_hunter == s))[:2] for s in (0, 1))
    w.alive[:] = False
    w.alive[np.concatenate([g, h])] = True
    w.pos[g] = w.pos[h] = [[10, 10], [40, 40]]
    w.pos[h, 0] -= 1                                    # right behind their prey, and facing it
    w.angle[h], w.motors[h, 2], w.energy[g] = 0, 1, 30
    w.genes.coat[g] = bad, good
    w.genes.body[h, LEARNING], w.genes.body[h, PAIN] = 0.5, 1
    assert (w._learnt_bite(h, None) == 0).all()         # nothing learnt yet
    _, gain, _ = w._fight()
    assert gain[h[0]] < 0 < gain[h[1]]                  # the same bite harms one and feeds the other
    sick, fed = w._learnt_bite(h, None)
    assert sick < 0 < fed
    before = np.abs(w.learned[h]).sum()
    w.motors[h, 2] = 0
    w._fight()
    assert np.abs(w.learned[h]).sum() < before          # it fades
    assert (w._learnt_bite(g, None) == 0).all()         # grazers bite as before


def test_coats_are_inherited_change_now_and_then_and_only_hunters_smell_them():
    cfg = replace(CFG, poison=1.0)
    parents = random_genomes(np.random.default_rng(0), 400, cfg, False)
    assert 150 < parents.coat.sum() < 250 and not random_genomes(np.random.default_rng(0), 9, CFG, False).coat.any()
    child = mutate(np.random.default_rng(1), parents[np.arange(400)], cfg)
    assert 20 < (child.coat != parents.coat).sum() < 65
    w = World(cfg, 2)
    for _ in range(5):
        w.step()
    assert w.water.coats.min() >= 0 and w.water.coats.max() > 0
    live = np.flatnonzero(w.alive)
    k = [SENSORS.index("berry A level"), SENSORS.index("berry B level")]
    w.genes.acuity[:] = 1
    smell = lambda: w._sense(live)[:, k]
    w.water.coats[:] = 0
    none = smell()
    w.water.coats[:] = 1
    some, hunter = smell(), w.is_hunter[live]
    assert (some[hunter] > none[hunter]).all() and np.array_equal(some[~hunter], none[~hunter])


def test_grazers_can_make_their_own_poison_at_a_cost():
    from ecosystem.experiment import CONDITIONS, QUICK
    cfg = replace(EcoConfig(), **CONDITIONS[QUICK + ", plastic, own poison"])
    parents = random_genomes(np.random.default_rng(0), 400, cfg, False)
    assert 150 < parents.toxic.sum() < 250 and not random_genomes(np.random.default_rng(0), 9, cfg, True).toxic.any()
    child = mutate(np.random.default_rng(1), parents[np.arange(400)], cfg)
    assert 1 <= (child.toxic != parents.toxic).sum() < 25
    w = World(cfg, 1)
    g, h = (np.flatnonzero(w.alive & (w.is_hunter == s))[:2] for s in (0, 1))
    w.alive[:] = False
    w.alive[np.concatenate([g, h])] = True
    w.pos[g] = w.pos[h] = [[10, 10], [40, 40]]
    w.pos[h, 0] -= 1
    w.angle[h], w.motors[h, 2], w.energy[g] = 0, 1, 30
    w.genes.coat[g], w.genes.toxic[g] = 0, (1, 0)       # the same scent: one honest, one a mimic
    gain = w._fight()[1]
    assert gain[h[0]] < 0 < gain[h[1]]
    assert w.tally["torn_a0"] > 0 and w.tally["torn_a1"] > 0 and w.tally["time_a0"] == 1 and not w.tally["torn_b0"]

    def energy_after_a_step(toxic):
        w = World(cfg, 3)
        w.genes.toxic[:] = toxic
        w.alive[w.is_hunter] = False
        w.reproduce = False
        w.energy[:] = 5                 # far from the limit where they divide
        w.step()
        return w.energy[~w.is_hunter & w.alive].mean()
    assert abs(energy_after_a_step(0) - energy_after_a_step(1) - cfg.poison_cost) < 1e-4


def test_big_and_small_brains_can_get_the_same_number_of_weight_changes(rng):
    still = dict(neuron_change=0.0, wire_change=0.0, sense_gain=0.0)
    small = random_genomes(rng, 400, EcoConfig(start_neurons=2), False)
    big = random_genomes(rng, 400, EcoConfig(start_neurons=16), False)

    def changes(g, **settings):
        new = mutate(np.random.default_rng(1), g[np.arange(len(g))], EcoConfig(**still, **settings))
        return sum((getattr(new, k) != getattr(g, k)).sum() for k in ("w_in", "w_rec", "w_out", "reflex")) / len(g)
    assert changes(big) > 3 * changes(small)
    assert abs(changes(big, weight_changes=2.0) - 2) < 0.3 and abs(changes(small, weight_changes=2.0) - 2) < 0.3


def test_protected_implants_stay_exact_copies_and_others_mutate(rng):
    from ecosystem.implant import spare_marked
    g = random_genomes(rng, 40, EcoConfig(), False)
    g.handicap[:20] = True
    new = spare_marked(rng, g[np.arange(40)], EcoConfig())
    assert np.array_equal(new.w_in[:20], g.w_in[:20]) and np.array_equal(new.body[:20], g.body[:20])
    assert not np.array_equal(new.w_in[20:], g.w_in[20:]) and not np.array_equal(new.body[20:], g.body[20:])


def test_many_coats_are_tasted_and_smelled_apart():
    from ecosystem.experiment import CONDITIONS, QUICK
    cfg = replace(EcoConfig(), **CONDITIONS[QUICK + ", plastic, own poison"], n_coats=6)
    parents = random_genomes(np.random.default_rng(0), 600, cfg, False)
    assert (np.bincount(parents.coat, minlength=6) > 60).all() and parents.coat.max() == 5
    child = mutate(np.random.default_rng(1), parents[np.arange(600)], replace(cfg, coat_change=0.5))
    assert 240 < (child.coat != parents.coat).sum() < 360 and child.coat.min() == 0 and child.coat.max() == 5
    w = World(cfg, 2)
    for _ in range(5):
        w.step()
    assert w.water.coats.shape[0] == 6 and (w.water.coats.max((1, 2)) > 0).all()
    h = np.flatnonzero(w.alive & w.is_hunter)
    w.learned[:] = 0
    w._sense(h)
    still = w.pull[:len(h)].copy()
    w.learned[h, 5] = 1                                 # knows that prey with the last coat is good
    w._sense(h)
    assert (still == 0).all() and np.abs(w.pull[:len(h)]).max() > 0


def test_an_antidote_turns_poisonous_prey_into_food():
    from ecosystem.experiment import CONDITIONS, QUICK
    cfg = replace(EcoConfig(), **CONDITIONS[QUICK + ", plastic, own poison"], antidote_sd=0.1)
    child = mutate(np.random.default_rng(0), random_genomes(np.random.default_rng(0), 400, cfg, True), cfg)
    assert child.antidote.min() == 0 and 0.02 < child.antidote[:, 0].mean() < 0.06 and not child.antidote[:, 1:].any()
    for works in (True, False):
        w = World(replace(cfg, antidote_works=works), 1)
        g, h = (np.flatnonzero(w.alive & (w.is_hunter == s))[:3] for s in (0, 1))
        w.alive[:] = False
        w.alive[np.concatenate([g, h])] = True
        w.pos[g] = w.pos[h] = [[10, 10], [40, 40], [70, 70]]
        w.pos[h, 0] -= 1
        w.angle[h], w.motors[h, 2], w.energy[g] = 0, 1, 30
        w.genes.toxic[g], w.genes.coat[g], w.genes.antidote[h, 0] = (1, 1, 0), 0, (0, 1, 1)
        w.genes.body[h, LEARNING], w.genes.body[h, PAIN] = 0.5, 1
        none, full, harmless = w._fight()[1][h]
        assert none < 0 < harmless and np.isclose(full, harmless if works else none)
        assert (w.learned[h, 0] > 0).tolist() == [False, works, True]


def test_each_poison_needs_its_own_antidote():
    from ecosystem.experiment import CONDITIONS, QUICK
    cfg = replace(EcoConfig(), **CONDITIONS[QUICK + ", plastic, own poison"], antidote_sd=0.1, n_poisons=3)
    parents = random_genomes(np.random.default_rng(0), 400, cfg, False)
    assert (np.bincount(parents.toxic, minlength=4) > 60).all() and parents.toxic.max() == 3
    child = mutate(np.random.default_rng(1), parents[np.arange(400)], replace(cfg, poison_gene_change=0.5))
    assert 150 < (child.toxic != parents.toxic).sum() < 250 and child.toxic.min() == 0 and child.toxic.max() == 3
    assert child.antidote[:, :3].any(0).all() and not child.antidote[:, 3].any()
    w = World(cfg, 1)
    g, h = (np.flatnonzero(w.alive & (w.is_hunter == s))[:3] for s in (0, 1))
    w.alive[:] = False
    w.alive[np.concatenate([g, h])] = True
    w.pos[g] = w.pos[h] = [[10, 10], [40, 40], [70, 70]]
    w.pos[h, 0] -= 1
    w.angle[h], w.motors[h, 2], w.energy[g] = 0, 1, 30
    w.genes.toxic[g] = (1, 2, 3)
    w.genes.antidote[h] = (0, 1, 0, 0)                  # all of them have the second antidote only
    assert (w._fight()[1][h] > 0).tolist() == [False, True, False]
    row = w.summary()
    assert round(row["poison_1"] + row["poison_2"] + row["poison_3"], 2) == row["toxic"] == 1 and row["antidote_2"] == 1


def test_day_and_night_decide_which_berry_feeds_and_light_tells():
    from ecosystem.experiment import CONDITIONS
    w = World(replace(EcoConfig(), **CONDITIONS["day and night"]), 1)     # an odd seed starts at night
    light, seen = SENSORS.index("light level"), set()
    for t in range(301):
        w.step()
        day = t >= 300
        assert w.day == day and w.water.good_kind == (0 if day else 1)
        i = np.flatnonzero(w.alive & (w.genes.acuity[:, light] == 1))
        if len(i):
            assert np.allclose(w._sense(i)[:, light], np.log1p(8) * day)
            seen.add(day)
    assert seen == {True, False}


def test_control_without_night_and_large_world_with_days():
    from ecosystem.experiment import CONDITIONS
    small, large = (replace(EcoConfig(), **CONDITIONS[c]) for c in ("always day", "day and night, large"))
    for seed in (1, 2):
        w = World(small, seed)
        w.step()
        assert w.day and w.water.good_kind == 0
    assert large.size == 2 * small.size and large.berry_patches == 4 * small.berry_patches
    assert large.berry_growth == 4 * small.berry_growth and large.day_length == 600


def test_gates_open_and_shut_neurons(rng):
    from ecosystem.experiment import without
    g, x = empty(3, CFG), np.zeros((3, N_IN), np.float32)
    light, k = SENSORS.index("light level"), 0
    g.active[:, k] = True
    g.w_in[:, k, -1], g.w_out[:, 1, k] = 5, 1           # always on, turns
    g.gate[1, k, light] = g.gate[2, k, light] = -1
    x[2, light] = 2
    still = np.zeros((3, CFG.max_neurons), np.float32)
    now, motors = think(g, x, still)
    assert motors[0, 1] == motors[1, 1] > 0.7 and motors[2, 1] == 0         # shut by light only
    assert (now[:, k] > 0.9).all()                                          # but it goes on thinking
    assert (without(g, "neurons").gate == 0).all()


def test_gates_evolve_only_where_allowed_and_cost_like_other_wires(rng):
    for allowed in (False, True):
        cfg = replace(CFG, gates=allowed)
        g = random_genomes(rng, 100, cfg, False)
        child = mutate(rng, g[np.arange(100)], cfg)
        assert (g.gate != 0).any() == allowed and (child.gate != g.gate).any() == allowed
        assert not g.gate[~g.active].any() and not child.gate[~child.active].any()
    g.acuity[:] = 1
    bare = replace(g, gate=np.zeros_like(g.gate))
    assert ((g.wires - bare.wires) == (g.gate != 0).sum((1, 2))).all()


def test_worlds_with_few_senses_have_no_others(rng):
    names = ("light level", "berry A left-right")
    cfg = replace(CFG, only_senses=names, gates=True, sense_gain=0.5, wire_change=20.0)
    there = np.isin(SENSORS, names)
    g = random_genomes(rng, 50, cfg, False)
    assert (g.acuity[:, there] == 1).all()
    for _ in range(5):
        g = mutate(rng, g[np.arange(50)], cfg)
    assert (g.acuity[:, there] > 0).any() and not g.acuity[:, ~there].any()
    for w in (g.w_in, g.reflex, g.gate):
        assert w[:, :, :N_IN][:, :, there].any() and not w[:, :, :N_IN][:, :, ~there].any()
    with pytest.raises(ValueError):
        random_genomes(rng, 5, replace(CFG, only_senses=("smell of cheese",)), False)


def test_seasons_swap_what_day_and_night_mean():
    from ecosystem.experiment import CONDITIONS
    cfg = replace(CFG, **CONDITIONS["seasons"])
    light, warmth, seen = SENSORS.index("light level"), SENSORS.index("warmth"), set()
    for seed in range(4):
        w = World(cfg, seed)
        w.step()
        seen.add((w.day, w.warm))
    assert len(seen) == 4                       # worlds begin in all four combinations
    for _ in range(4):
        for _ in range(cfg.day_length // 2):
            w.step()
        assert w.water.good_kind == (0 if w.day == w.warm else 1)
        live = w.alive & (w.age > 1)
        sharp = live & (w.genes.acuity[:, warmth] == 1)
        assert sharp.any() and np.allclose(w.sensors[sharp, warmth], w.warm * np.log1p(8))


def test_short_winters_are_a_quarter_of_every_test():
    from ecosystem.experiment import CONDITIONS
    cfg = replace(CFG, **CONDITIONS["short winters"])
    assert cfg.berry_season * cfg.cold_share % cfg.day_length == 0      # whole days and nights
    times = Counter()
    for seed in range(8):
        w = World(cfg, seed, reproduce=False)
        for _ in range(600):
            w.t += 1
            w._tell_time()
            times[w.day, w.warm] += 1
    assert times[True, False] == times[False, False] == 600 and times[True, True] == times[False, True] == 1800


def test_berries_swap_roles_in_cold_places():
    from ecosystem.experiment import CONDITIONS
    cfg = replace(CFG, **CONDITIONS["cold places"])
    w = World(cfg, 0, reproduce=False)
    grazers, warmth = w.ranges[0][w.alive[w.ranges[0]]], SENSORS.index("warmth")
    w.pos[grazers, 0] = np.where(np.arange(len(grazers)) % 2, 0.6, 0.1) * cfg.size      # half of them in the cold
    w.alive[w.ranges[1]] = False
    w.water.eat_berries = lambda pos, reach: np.tile([1., 0.], (len(pos), 1))           # everyone eats one A, by day
    w.step()
    assert w.day and w.water.good_kind == 0
    cold = int((~w._warm_at(w.pos[grazers])).sum())
    assert 0 < cold < len(grazers)
    assert w.tally["good_berries"] == len(grazers) - w.tally["bad_berries"] and w.tally["good_berries_cold"] == 0
    assert w.tally["bad_berries"] == w.tally["bad_berries_cold"] == w.tally["grazer_steps_cold"]
    w._sense(grazers)
    sharp = w.genes.acuity[grazers, warmth] == 1
    assert np.allclose(w._sense(grazers)[sharp][:, warmth], w._warm_at(w.pos[grazers[sharp]]) * np.log1p(8))
    with pytest.raises(ValueError):
        World(replace(cfg, learning=True), 0)


def test_four_berries_ask_two_separate_questions():
    from ecosystem.experiment import CONDITIONS
    cfg = replace(CFG, **CONDITIONS["four berries"])
    w = World(cfg, 0, reproduce=False)
    assert np.bincount(w.water.berry_kind).tolist() == [cfg.n_berries // 4] * 4
    seen, eaten = set(), np.arange(4.)
    w.water.eat_berries = lambda pos, reach: np.tile(eaten, (len(pos), 1))
    for _ in range(300):
        w.tally.clear()
        w.step()
        n = w.tally["grazer_steps"]
        assert w.good_now.tolist() == [w.day, not w.day, w.warm, not w.warm]
        assert w.tally["good_berries"] == n * eaten[w.good_now].sum() and w.tally["bad_berries"] == n * eaten[~w.good_now].sum()
        seen.add((w.day, w.warm))
    assert len(seen) == 4
    i = np.flatnonzero(w.alive)[:5]
    w.genes.acuity[i] = 1
    w.water.more_scents[:] = np.array([1, 0])[:, None, None]        # only C smells
    s = w._sense(i)
    assert np.allclose(s[:, SENSORS.index("food level")], np.log1p(8), atol=1e-4) and not s[:, SENSORS.index("sugar level")].any()
    with pytest.raises(ValueError):
        World(replace(cfg, learning=True), 0)


def test_vitamins_feed_nobody_but_make_food_richer():
    from ecosystem.experiment import CONDITIONS
    cfg = replace(CFG, **CONDITIONS["vitamins"], move_cost=0.0, burn_damage=0.0)
    w = World(cfg, 0, reproduce=False)
    assert (w.water.berry_kind < 2).sum() == 3 * (w.water.berry_kind > 1).sum()
    w.alive[w.ranges[1]] = False
    got = {}
    for name, eaten in (("nothing", [0, 0, 0, 0]), ("C", [0, 0, 1, 0]), ("A", [1, 0, 0, 0])):
        w.water.eat_berries = lambda pos, reach, e=np.array(eaten, float): np.tile(e, (len(pos), 1))
        w.energy[:], live = 20, w.alive.copy()
        w.step()
        assert w.day and w.warm
        got[name] = np.median(w.energy[live])
    assert abs(got["C"] - got["nothing"]) < 0.01                                  # no energy by itself
    assert np.allclose(w.vitamin[w.alive], 0.5 * (1 - 1 / cfg.vitamin_life))
    assert abs(got["A"] - got["nothing"] - cfg.berry_energy * 1.5) < 0.01          # half a store: half as much on top


def test_scarce_four_berries_only_grow_more_slowly():
    from ecosystem.experiment import CONDITIONS, TESTED_IN, usual_size
    for y in ("", ", harm"):
        plenty, scarce = (replace(CFG, **CONDITIONS[x + "four berries, large" + y]) for x in ("", "scarce "))
        assert scarce == replace(plenty, berry_growth=plenty.berry_growth / 4)
        small = replace(CFG, **CONDITIONS[TESTED_IN["scarce four berries, large" + y]])
        assert small.berry_growth == usual_size(replace(EcoConfig(), **CONDITIONS["scarce four berries, large" + y])).berry_growth


def test_in_the_calm_world_only_hunger_and_hunters_are_left():
    from ecosystem.experiment import CONDITIONS, TESTED_IN, usual_size
    for y in ("", ", quarter mutation"):
        name = "calm four berries, large" + y
        large, small = (replace(CFG, **CONDITIONS[n]) for n in (name, TESTED_IN[name]))
        assert replace(usual_size(large), start_hunters=small.start_hunters) == small
        assert large.toxin_damage == large.burn_damage == 0 and large.mutation_rate == CFG.mutation_rate / (4 if y else 1)
    w = World(replace(CFG, **CONDITIONS["calm four berries"]), 0)
    for _ in range(300):
        w.step()
    assert w.tally["grazer_burned"] == 0 and w.tally["grazer_starved"] > 0


def test_kept_senses_are_never_lost_and_cost_nothing():
    from ecosystem.experiment import CONDITIONS
    for y in ("", ", more rewiring"):
        cfg = replace(CFG, **CONDITIONS["calm four berries, kept senses" + y])
        g = random_genomes(np.random.default_rng(0), 50, cfg, False)
        before = g.acuity.copy()
        for _ in range(30):
            g = mutate(np.random.default_rng(1), g, cfg)
        assert (g.acuity == before).all() and before.sum(1).tolist() == [len(cfg.only_senses)] * 50
        assert cfg.sense_cost == 0 and cfg.wire_change == (0.4 if y else 0.1)


def test_the_huge_world_is_the_small_one_sixteen_times():
    from ecosystem.experiment import CONDITIONS, TESTED_IN, usual_size
    name = "calm four berries, huge, kept senses"
    huge, small = (replace(CFG, **CONDITIONS[n]) for n in (name, TESTED_IN[name]))
    assert huge.size == 4 * small.size and huge.berry_growth == 16 * small.berry_growth
    assert replace(usual_size(huge), start_hunters=small.start_hunters) == small


def test_a_numb_cell_has_lost_only_its_sense_of_warmth():
    from ecosystem.berries_replay import CFG as CALM, brain, numb
    from ecosystem.world import WARMTH
    g = random_genomes(np.random.default_rng(3), 1, CALM, False)
    g.gate[0, 0, WARMTH] = 1
    cut = numb(g)
    assert g.gate[0, 0, WARMTH] == 1 and not cut.gate[:, :, WARMTH].any() and not cut.w_in[:, :, WARMTH].any()
    others = np.arange(N_IN) != WARMTH
    assert (cut.w_in[:, :, :-1][:, :, others] == g.w_in[:, :, :-1][:, :, others]).all()
    b = brain(g)
    assert "berry D left-right" in b["senses"] and len(b["in"]) == len(b["neurons"]) == g.size[0]
