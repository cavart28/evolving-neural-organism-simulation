def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
edit('ecosystem/config.py',[("    # Senses: each cell has","""    # Wiring: which neurons, senses and motors are connected evolves too. On average as many
    # connections are gained as lost, so brains only get complex if that pays.
    evolving_wiring: bool = True    # False: everything is connected to everything, for free
    start_wiring: float = 0.4       # share of all connections that the first cells have
    wire_change: float = 1.0        # connections gained, and lost, per division, on average
    wire_cost: float = 0.0001       # energy per connection per step
    evolving_pace: bool = True      # False: every neuron forgets its past activity at once
    slowest_pace: float = 0.02      # share of its activity that the slowest neuron renews per step

    # Senses: each cell has""")])
edit('ecosystem/genome.py',[
("    active: np.ndarray      # [n, neurons]: which neurons exist\n","    active: np.ndarray      # [n, neurons]: which neurons exist\n    pace: np.ndarray        # [n, neurons]: 1 = reacts at once .. 0.02 = slow, holds on to the past\n"),
("np.zeros((n, h), bool),\n","np.zeros((n, h), bool),\n                   np.ones((n, h), np.float32),\n"),
("    @property\n    def size(self)","""    @property
    def wires(self) -> np.ndarray:
        \"\"\"Working connections per cell. A connection to a missing sense does not count.\"\"\"
        senses = (self.w_in[:, :, :-1] != 0) & (self.acuity[:, None, :] > 0)
        return (senses.sum((1, 2)) + (self.w_rec != 0).sum((1, 2))
                + (self.w_out[:, :, :-1] != 0).sum((1, 2)))

    @property
    def size(self)"""),
("    g.active[:, :cfg.start_neurons] = True\n","""    if cfg.evolving_wiring:                 # a weight of exactly 0 means: not connected
        for w in (g.w_in[:, :, :-1], g.w_rec, g.w_out[:, :, :-1]):
            w *= rng.random(w.shape) < cfg.start_wiring
    if cfg.evolving_pace:
        g.pace[:] = np.exp(rng.uniform(np.log(0.1), 0, g.pace.shape))
    g.active[:, :cfg.start_neurons] = True
"""),
("def mutate(rng","""def _rewire(rng: np.random.Generator, g: Genomes, cfg: EcoConfig):
    \"\"\"Gain and lose a few connections. Both are equally likely.\"\"\"
    a = g.active
    parts = [(g.w_in[:, :, :-1], a[:, :, None]), (g.w_rec, a[:, :, None] & a[:, None, :]),
             (g.w_out[:, :, :-1], a[:, None, :])]
    there = [w != 0 for w, _ in parts]
    absent = [(w == 0) & allowed for w, allowed in parts]
    n_there = sum(x.sum((1, 2)) for x in there)
    n_absent = sum(x.sum((1, 2)) for x in absent)
    # A brain with few connections left loses fewer, and a full one gains fewer
    lose = (cfg.wire_change / np.maximum(n_there, 1))[:, None, None]
    gain = (cfg.wire_change / np.maximum(n_absent, 1))[:, None, None]
    for (w, _), old, free in zip(parts, there, absent):
        dice = rng.random(w.shape)
        w[old & (dice < lose)] = 0
        new = free & (dice < gain)
        w[new] = rng.normal(0, 0.5, new.sum())


def mutate(rng"""),
("    for w in (g.w_in, g.w_rec, g.w_out):\n        w += (rng.random(w.shape) < cfg.mutation_rate) * rng.normal(0, cfg.mutation_sd, w.shape)\n","""    for w in (g.w_in, g.w_rec, g.w_out):
        change = rng.random(w.shape) < cfg.mutation_rate
        if cfg.evolving_wiring:                         # missing connections stay missing
            keep = w != 0
            if w is not g.w_rec:
                keep[:, :, -1] = True                   # the last column is the resting level
            change &= keep
        w += change * rng.normal(0, cfg.mutation_sd, w.shape)
"""),
("            g.w_rec[i, k] = g.w_rec[i, j]\n","            g.w_rec[i, k] = g.w_rec[i, j]\n            g.pace[i, k] = g.pace[i, j]\n"),
("    g.body += rng.normal","""    if cfg.evolving_wiring:
        _rewire(rng, g, cfg)
    if cfg.evolving_pace:
        g.pace *= np.exp(rng.normal(0, 0.15, g.pace.shape))
        np.clip(g.pace, cfg.slowest_pace, 1, out=g.pace)

    g.body += rng.normal"""),
("    now[:, :k] = np.tanh(drive)\n","    now[:, :k] = hidden[:, :k] + g.pace[:, :k] * (np.tanh(drive) - hidden[:, :k])\n"),
])
edit('ecosystem/world.py',[
('        self.hidden[i[self._lack(i, "memory")]] = 0\n','        forgetful = self._lack(i, "memory")\n        self.hidden[i[forgetful]], genes.pace[forgetful] = 0, 1\n'),
("cfg.sense_cost * genes.acuity.sum(1)\n","cfg.sense_cost * genes.acuity.sum(1)\n                  + cfg.evolving_wiring * cfg.wire_cost * genes.wires\n"),
('            row[f"{name}_senses"]','            row[f"{name}_wires"] = g.wires.mean() if len(live) else 0\n            row[f"{name}_pace"] = g.pace[g.active].mean() if len(live) else 0\n            row[f"{name}_senses"]'),
])
edit('ecosystem/experiment.py',[
("return replace(g, w_rec=np.zeros_like(g.w_rec))","return replace(g, w_rec=np.zeros_like(g.w_rec), pace=np.ones_like(g.pace))"),
('    "all senses"','    "full wiring": {"evolving_wiring": False},\n    "fast neurons": {"evolving_pace": False},\n    "all senses"'),
])
edit('ecosystem/recorder.py',[
("else np.ones_like(g.acuity[slot])))","else np.ones_like(g.acuity[slot]),\n                              int(g.wires[slot]) if False else int(g[[slot]].wires[0]), g.pace[slot].copy()))"),
("active, acuity = zip","active, acuity, wires, pace = zip"),
('dtype=float), 2).tolist()}','dtype=float), 2).tolist(),\n            "wires": wires, "pace": np.round(np.array(pace, dtype=float), 2).tolist()}'),
])
s=open('ecosystem/recorder.py').read().replace("int(g.wires[slot]) if False else ",""); open('ecosystem/recorder.py','w').write(s)
edit('ecosystem/viewer.html',[
("const edge = (p,q,wt,a) => { ","const edge = (p,q,wt,a) => { if (!wt) return; "),
("  Hd.forEach((p,k) => node(p,act(nIn+live[k])));","  Hd.forEach((p,k) => { node(p,act(nIn+live[k])); const slow = 1-clip.pace[sel][live[k]]; if (slow>.2) { b.beginPath(); b.arc(p[0],p[1],14,-Math.PI/2,-Math.PI/2+TAU*slow); b.strokeStyle = '#eef6ee'; b.lineWidth = 1.5; b.stroke(); } });"),
("['Senses',","['Wires',clip.wires[sel]],['Senses',"),
("Faint names are senses it lacks. ","Faint names are senses it lacks. A longer white arc means a slower neuron, which holds on to the past. "),
])
open('tests/test_ecosystem.py','a').write('''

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
''')
