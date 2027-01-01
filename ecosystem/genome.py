"""Heritable traits: a brain of variable size, a body and a set of enzymes."""
from dataclasses import dataclass, fields

import numpy as np

from .chemistry import N_MOL, N_SITES
from .config import EcoConfig

SENSORS = [
    "food level", "food left-right", "food change",
    "sugar level", "sugar left-right",
    "toxin level", "toxin left-right",
    "digestible level", "digestible left-right",
    "rival scent", "rival left-right", "rival change",
    "own kind scent", "own kind left-right",
    "light level", "light left-right",
    "vibration left-right", "vibration ahead",
    "water spin", "own energy", "pain",
    "loose material", "material left-right",
    "own structure", "own structure left-right",
    "rival structure", "rival structure left-right", "load",
    "own kind call", "own kind call left-right", "rival call",
    "berry A level", "berry A left-right", "berry B level", "berry B left-right",
    "learnt scent level", "learnt scent left-right",
    "warmth", "warmth left-right",
    "shell level", "shell left-right", "shell touch",
    # Phantom senses carry nothing but noise. They show what evolution keeps by accident.
    "phantom 1", "phantom 2", "phantom 3", "phantom 4",
]
PHANTOMS = [k for k, name in enumerate(SENSORS) if name.startswith("phantom")]
MOTORS = ["thrust", "turn", "strike", "build", "call"]
N_IN, N_OUT = len(SENSORS), len(MOTORS)
SPEED, SPIKE, ARMOUR, LEARNING, PAIN, MIXING = range(6)
MAX_POISONS = 4


@dataclass
class Genomes:
    """Arrays with one row per cell."""
    w_in: np.ndarray        # [n, neurons, sensors + 1]
    w_rec: np.ndarray       # [n, neurons, neurons]: memory
    w_out: np.ndarray       # [n, motors, neurons + 1]
    reflex: np.ndarray      # [n, motors, sensors]: connections that skip the neurons
    active: np.ndarray      # [n, neurons]: which neurons exist
    pace: np.ndarray        # [n, neurons]: 1 = reacts at once .. 0.02 = slow, holds on to the past
    body: np.ndarray        # [n, 6]: speed, spike, armour, learning rate, pain, gene mixing
    acuity: np.ndarray      # [n, sensors]: 0 = lacks this sense .. 1 = perfect
    enzymes: np.ndarray     # [n, molecule, site]: activity 0..1
    hue: np.ndarray         # [n]: family colour, also the mark on structures
    handicap: np.ndarray    # [n]: inherited loss of one ability, used only in selection tests
    care: np.ndarray        # [n]: how much of the usual rewiring this cell's children get. Small = careful copies
    coat: np.ndarray        # [n]: 0, 1, ..: which scent its skin has
    antidote: np.ndarray    # [n, poisons]: 0 = prey with this poison does full harm to this hunter .. 1 = it is food
    toxic: np.ndarray       # [n]: 0, or the kind of poison (1, 2, ..) that it makes, which harms hunters that bite it
    gate: np.ndarray        # [n, neurons, sensors + 1]: connections that open and shut a neuron. Its signal is multiplied by
                            # 1 + (these times the senses), kept between 0 and 1. The last one needs no sense

    def __getitem__(self, i) -> "Genomes":
        return Genomes(*(getattr(self, f.name)[i] for f in fields(self)))

    def __setitem__(self, i, other: "Genomes"):
        for f in fields(self):
            getattr(self, f.name)[i] = getattr(other, f.name)

    def __len__(self):
        return len(self.hue)

    def as_dict(self) -> dict:
        return {f.name: getattr(self, f.name).copy() for f in fields(self)}

    @property
    def wires(self) -> np.ndarray:
        """Working connections per cell. A connection to a missing sense does not count."""
        senses = (self.w_in[:, :, :-1] != 0) & (self.acuity[:, None, :] > 0)
        reflexes = (self.reflex != 0) & (self.acuity[:, None, :] > 0)
        gates = (self.gate[:, :, :-1] != 0) & (self.acuity[:, None, :] > 0)
        return (senses.sum((1, 2)) + gates.sum((1, 2)) + (self.gate[:, :, -1] != 0).sum(1) + reflexes.sum((1, 2)) + (self.w_rec != 0).sum((1, 2))
                + (self.w_out[:, :, :-1] != 0).sum((1, 2)))

    @property
    def size(self) -> np.ndarray:
        return self.active.sum(1)


def empty(n: int, cfg: EcoConfig) -> Genomes:
    h, z = cfg.max_neurons, lambda *s: np.zeros(s, np.float32)
    return Genomes(z(n, h, N_IN + 1), z(n, h, h), z(n, N_OUT, h + 1), z(n, N_OUT, N_IN),
                   np.zeros((n, h), bool),
                   np.ones((n, h), np.float32),
                   z(n, 6), z(n, N_IN), z(n, N_MOL, N_SITES), z(n), np.zeros(n, bool), np.ones(n, np.float32),
                   np.zeros(n, np.int8), np.zeros((n, MAX_POISONS), np.float32), np.zeros(n, np.int8),
                   z(n, h, N_IN + 1))


def _silence_missing(g: Genomes):
    """Weights to and from neurons that do not exist are zero."""
    a = g.active
    g.w_in *= a[:, :, None]
    g.gate *= a[:, :, None]
    g.w_rec *= a[:, :, None] & a[:, None, :]
    g.w_out[:, :, :-1] *= a[:, None, :]


def _exist(cfg: EcoConfig) -> np.ndarray:
    """Which senses there are in this world."""
    unknown = set(cfg.only_senses) - set(SENSORS)
    if unknown:
        raise ValueError(f"no such senses: {unknown}")
    return np.array([not cfg.only_senses or name in cfg.only_senses for name in SENSORS])


def random_genomes(rng: np.random.Generator, n: int, cfg: EcoConfig, hunter: bool) -> Genomes:
    g = empty(n, cfg)
    g.w_in[:] = rng.normal(0, 0.7, g.w_in.shape)
    g.w_rec[:] = rng.normal(0, 0.7, g.w_rec.shape)
    g.w_out[:] = rng.normal(0, 0.7, g.w_out.shape)
    if cfg.evolving_wiring:                 # a weight of exactly 0 means: not connected
        for w in (g.w_in[:, :, :-1], g.w_rec, g.w_out[:, :, :-1]):
            w *= rng.random(w.shape) < cfg.start_wiring
    if cfg.reflexes:
        there = rng.random(g.reflex.shape) < cfg.start_reflexes
        g.reflex[:] = there * rng.normal(0, 0.7, g.reflex.shape)
    if cfg.gates:
        g.gate[:] = (rng.random(g.gate.shape) < cfg.start_reflexes) * rng.normal(0, 0.7, g.gate.shape)
    if cfg.evolving_pace:
        g.pace[:] = np.exp(rng.uniform(np.log(0.1), 0, g.pace.shape))
    g.active[:, :cfg.start_neurons] = True
    g.body[:] = (1.0, 0.7, 0, 0, 0, 0) if hunter else (1.0, 0, 0, 0, 0, 0)
    g.body[:, [LEARNING, PAIN, MIXING]] = rng.random((n, 3))
    has = rng.random(g.acuity.shape) < cfg.start_senses
    g.acuity[:] = has * rng.uniform(0.2, 1, g.acuity.shape)
    if cfg.only_senses:
        there = _exist(cfg)
        g.acuity[:] = there
        for w in (g.w_in[:, :, :-1], g.reflex, g.gate[:, :, :-1]):
            w *= there
    if cfg.head_start:
        learnt = SENSORS.index("learnt scent left-right")
        g.acuity[:, learnt], g.reflex[:, MOTORS.index("turn"), learnt] = 1, 2.5
    g.hue[:] = rng.random(n)
    if cfg.poison:
        g.coat[:] = rng.integers(cfg.n_coats, size=n)
        if cfg.makes_poison and not hunter:
            g.toxic[:] = rng.integers(cfg.n_poisons + 1, size=n)
    _silence_missing(g)
    return g


def _rewire(rng: np.random.Generator, g: Genomes, cfg: EcoConfig):
    """Gain and lose a few connections. Both are equally likely."""
    a = g.active
    parts = [(g.w_in[:, :, :-1], a[:, :, None]), (g.w_rec, a[:, :, None] & a[:, None, :]),
             (g.w_out[:, :, :-1], a[:, None, :])]
    if cfg.reflexes:
        parts.append((g.reflex, np.True_))
    if cfg.gates:
        parts.append((g.gate, a[:, :, None]))
    there = [w != 0 for w, _ in parts]
    absent = [(w == 0) & allowed for w, allowed in parts]
    if cfg.only_senses:                     # no connections to senses that do not exist
        for k, ((w, _), free) in enumerate(zip(parts, absent)):
            if k == 0 or w is g.reflex or w is g.gate:
                free[:, :, :N_IN] &= _exist(cfg)
    n_there = sum(x.sum((1, 2)) for x in there)
    n_absent = sum(x.sum((1, 2)) for x in absent)
    # A brain with few connections left loses fewer, and a full one gains fewer
    change = cfg.wire_change * g.care
    lose = (change / np.maximum(n_there, 1))[:, None, None]
    gain = (change / np.maximum(n_absent, 1))[:, None, None]
    for (w, _), old, free in zip(parts, there, absent):
        dice = rng.random(w.shape)
        w[old & (dice < lose)] = 0
        new = free & (dice < gain)
        w[new] = rng.normal(0, 0.5, new.sum())


def mix(rng: np.random.Generator, mothers: Genomes, partners: Genomes) -> Genomes:
    """Children with each trait from one of two parents, at random. A neuron is passed on whole,
    with its connections and pace. The family colour, the mixing gene and the handicap always come
    from the mother, and so do the coat, the poison, the antidote and the care with which genes are copied: genes that decide about mixing are then not diluted by it, so selection
    on them shows whether mixed children do better."""
    g, n = mothers[np.arange(len(mothers))], len(mothers)
    swap = rng.random(g.active.shape) < 0.5
    swap[~np.where(swap, partners.active, g.active).any(1)] = False     # a child needs a neuron
    for name in ("w_in", "w_rec", "active", "pace", "gate"):
        mine, other = getattr(g, name), getattr(partners, name)
        mine[swap] = other[swap]
    g.w_out[:, :, :-1] = np.where(swap[:, None], partners.w_out[:, :, :-1], g.w_out[:, :, :-1])
    motors = rng.random((n, N_OUT)) < 0.5
    g.w_out[:, :, -1][motors] = partners.w_out[:, :, -1][motors]
    for name in ("acuity", "enzymes", "body"):
        mine, other = getattr(g, name), getattr(partners, name)
        take = rng.random(mine.shape) < 0.5
        if name == "body":
            take[:, MIXING] = False
        elif name == "acuity":          # a sense keeps its reflexes
            g.reflex[:] = np.where(take[:, None], partners.reflex, g.reflex)
        mine[take] = other[take]
    _silence_missing(g)
    return g


def mutate(rng: np.random.Generator, parents: Genomes, cfg: EcoConfig) -> Genomes:
    """parents must already be a copy (indexing with an array makes one)."""
    g, n = parents, len(parents)
    rate = cfg.mutation_rate
    if cfg.weight_changes:
        there = sum((w != 0).sum((1, 2)) for w in (g.w_in, g.w_rec, g.w_out, g.reflex, g.gate))
        rate = np.minimum(rate, cfg.weight_changes / np.maximum(there, 1))[:, None, None]
    for w in (g.w_in, g.w_rec, g.w_out, g.reflex, *[g.gate] * cfg.gates):
        change = rng.random(w.shape) < rate
        if cfg.evolving_wiring or w is g.reflex or w is g.gate:        # missing connections stay missing
            keep = w != 0
            if w is g.w_in or w is g.w_out:
                keep[:, :, -1] = True                   # the last column is the resting level
            change &= keep
        w += change * rng.normal(0, cfg.mutation_sd, w.shape)

    # One neuron more or one fewer, with equal probability
    dice = rng.random(n)
    for i in np.flatnonzero(dice < cfg.neuron_change):
        free = np.flatnonzero(~g.active[i])
        if len(free):
            k = free[0]
            # Copy a neuron and split its output, so behaviour is unchanged at first
            j = rng.choice(np.flatnonzero(g.active[i]))
            g.active[i, k] = True
            g.w_in[i, k] = g.w_in[i, j]
            g.w_rec[i, k] = g.w_rec[i, j]
            g.pace[i, k] = g.pace[i, j]
            g.gate[i, k] = g.gate[i, j]
            for w in (g.w_rec[i], g.w_out[i]):
                w[:, j] /= 2
                w[:, k] = w[:, j]
    for i in np.flatnonzero(dice > 1 - cfg.neuron_change):
        have = np.flatnonzero(g.active[i])
        if len(have) > 1:
            g.active[i, rng.choice(have)] = False
    _silence_missing(g)

    if cfg.evolving_wiring:
        _rewire(rng, g, cfg)
    if cfg.evolving_pace:
        g.pace *= np.exp(rng.normal(0, cfg.pace_sd, g.pace.shape))
        np.clip(g.pace, cfg.slowest_pace, 1, out=g.pace)

    g.body += rng.normal(0, cfg.body_sd, g.body.shape)
    np.clip(g.body, (0.4, 0, 0, 0, 0, 0), (1.8, cfg.max_spike, 1, 1, 1, 1), out=g.body)
    a = g.acuity
    a += (a > 0) * rng.normal(0, cfg.sense_sd, a.shape)
    new = (a <= 0) & (rng.random(a.shape) < cfg.sense_gain)
    if cfg.only_senses:
        new &= _exist(cfg)
    a[new] = 0.2
    if cfg.wired_senses:
        for i, k in np.argwhere(new):
            j = rng.choice(np.flatnonzero(g.active[i]))
            if g.w_in[i, j, k] == 0:
                g.w_in[i, j, k] = rng.normal(0, 0.5)
    np.clip(a, 0, 1, out=a)
    e = g.enzymes
    e += (e > 0) * rng.normal(0, cfg.enzyme_sd, e.shape)
    new = (e <= 0) & (rng.random(e.shape) < cfg.enzyme_gain)
    e[new] = rng.uniform(0.05, 0.25, new.sum())
    np.clip(e, 0, 1, out=e)
    g.hue += rng.normal(0, 0.015, n)
    g.hue %= 1
    if cfg.care_sd:             # the mutation rate mutates too
        g.care *= np.exp(rng.normal(0, cfg.care_sd, n))
        np.clip(g.care, *cfg.care_limits, out=g.care)
    if cfg.poison:
        if cfg.n_coats == 2:
            g.coat ^= rng.random(n) < cfg.coat_change
        else:                           # any of the other coats
            new = rng.random(n) < cfg.coat_change
            g.coat[new] = (g.coat[new] + rng.integers(1, cfg.n_coats, new.sum())) % cfg.n_coats
        if cfg.makes_poison:
            new = rng.random(n) < cfg.poison_gene_change
            if cfg.n_poisons == 1:
                g.toxic ^= new
            else:                       # no poison, or any of the other kinds
                g.toxic[new] = (g.toxic[new] + rng.integers(1, cfg.n_poisons + 1, new.sum())) % (cfg.n_poisons + 1)
        if cfg.antidote_sd:
            g.antidote[:, :cfg.n_poisons] += rng.normal(0, cfg.antidote_sd, (n, cfg.n_poisons)).astype(np.float32)
            np.clip(g.antidote, 0, 1, out=g.antidote)
    return g


def think(g: Genomes, sensors: np.ndarray, hidden: np.ndarray, turn=None, strike=None):
    """Run every brain once. Returns (new hidden state, motors), in [-1, 1]. turn and strike are
    what connections made by learning add to those motors."""
    used = np.flatnonzero(g.active.any(0))
    k = used[-1] + 1 if len(used) else 1            # skip slots that nobody uses
    drive = (g.w_in[:, :k, :-1] @ sensors[:, :, None])[:, :, 0] + g.w_in[:, :k, -1]
    drive += (g.w_rec[:, :k, :k] @ hidden[:, :k, None])[:, :, 0]
    now = np.zeros_like(hidden)
    now[:, :k] = hidden[:, :k] + g.pace[:, :k] * (np.tanh(drive) - hidden[:, :k])
    signal = now[:, :k]
    if g.gate.any():            # what a neuron sends to the motors passes its gate. It goes on thinking behind it
        signal = signal * np.clip(1 + (g.gate[:, :k, :-1] @ sensors[:, :, None])[:, :, 0] + g.gate[:, :k, -1], 0, 1)
    push = ((g.w_out[:, :, :k] @ signal[:, :, None])[:, :, 0] + g.w_out[:, :, -1]
            + (g.reflex @ sensors[:, :, None])[:, :, 0])
    if turn is not None:
        push[:, MOTORS.index("turn")] += turn
    if strike is not None:
        push[:, MOTORS.index("strike")] += strike
    return now, np.tanh(push)
