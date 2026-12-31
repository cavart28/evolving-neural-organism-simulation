import re
def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
s=open('ecosystem/config.py').read();i=s.index("    # Learning during life");j=s.index("    # Body\n")
s=s[:i]+'''    # Berries: two kinds with their own scents. At any time one kind feeds and the other
    # poisons, and they swap roles at random moments, so no inborn preference is right for long
    n_berries: int = 400            # places for berries, half for each kind
    berry_growth: float = 3.0       # new berries per step
    berry_energy: float = 10.0
    berry_harm: float = 8.0
    berry_swap: float = 400.0       # mean steps between swaps; 0 = never, a control

    # Learning during life: a cell remembers how each kind of berry turned out, and senses the
    # scents weighted by that experience. The learning gene (0..1) is how much one taste counts.
    learning: bool = True           # False: nobody learns, for control experiments

'''+s[j:]; open('ecosystem/config.py','w').write(s)
edit('ecosystem/water.py',[
("GRAZER_CALL, HUNTER_CALL = range(N_MOL, N_MOL + 6)\nN_FIELDS = N_MOL + 6","GRAZER_CALL, HUNTER_CALL, BERRY_A, BERRY_B = \\\n    range(N_MOL, N_MOL + 8)\nN_FIELDS = N_MOL + 8"),
("[0.2] * 6,","[0.2] * 8,"),("0.12, 0.12], np.float32)[:, None, None]","0.12, 0.12, 0.02, 0.02],\n                 np.float32)[:, None, None]"),
("        super().__init__(cfg, rng)\n","""        self.berry_pos = rng.uniform(0, cfg.size, (cfg.n_berries, 2))
        self.berry_kind = np.arange(cfg.n_berries) % 2
        self.berry_alive = rng.random(cfg.n_berries) < 0.5
        self.good_kind = int(rng.integers(2))
        super().__init__(cfg, rng)
"""),
("    def smelling(self, pos","""    def _update_berries(self):
        cfg, rng = self.cfg, self.rng
        if cfg.berry_swap and rng.random() < 1 / cfg.berry_swap:
            self.good_kind = 1 - self.good_kind
        empty = np.flatnonzero(~self.berry_alive)
        new = rng.permutation(empty)[:rng.poisson(cfg.berry_growth)]
        self.berry_alive[new] = True
        self.berry_pos[new] = rng.uniform(0, cfg.size, (len(new), 2))

    def eat_berries(self, pos: np.ndarray, reach: float) -> np.ndarray:
        \"\"\"Cells swallow the berries they touch; the nearest cell gets it. Returns [n, 2]
        berries of each kind per cell.\"\"\"
        out, live = np.zeros((len(pos), 2)), np.flatnonzero(self.berry_alive)
        if not len(live) or not len(pos):
            return out
        size = self.cfg.size
        gap = (self.berry_pos[live][:, None] - pos[None] + size / 2) % size - size / 2
        far = (gap**2).sum(2)
        who = far.argmin(1)
        hit = far[np.arange(len(live)), who] < reach**2
        np.add.at(out, (who[hit], self.berry_kind[live[hit]]), 1)
        self.berry_alive[live[hit]] = False
        return out

    def smelling(self, pos"""),
("        if len(scents):\n            c[GRAZER]","        for kind in (0, 1):\n            ripe = self.berry_alive & (self.berry_kind == kind)\n            c[BERRY_A + kind] += self._deposit(self.berry_pos[ripe], 0.3)\n        if len(scents):\n            c[GRAZER]"),
("        if len(scents):\n            self._update_structures()","        if len(scents):\n            self._update_structures()\n            self._update_berries()"),
])
edit('ecosystem/genome.py',[
('"rival call",\n','"rival call",\n    "berry A level", "berry A left-right", "berry B level", "berry B left-right",\n    "learnt scent level", "learnt scent left-right",\n'),
("    g.hue[:] = rng.random(n)\n","    g.body[:, LEARNING] = rng.random(n)\n    g.hue[:] = rng.random(n)\n"),
("(0.4, 0, 0, -1)","(0.4, 0, 0, 0)"),
('hidden: np.ndarray, learned=0.0):\n    """Run every brain once. learned: changes to the output weights [n, motors, neurons]\n    acquired during life. Returns (new hidden state, motors), in [-1, 1]."""','hidden: np.ndarray):\n    """Run every brain once. Returns (new hidden state, motors), in [-1, 1]."""'),
("    out = g.w_out[:, :, :-1] + learned\n    motors = np.tanh((out[:, :, :k]","    motors = np.tanh((g.w_out[:, :, :k]"),
])
s=open('ecosystem/world.py').read();i=s.index("    def _explore(self");j=s.index("    # ---- one tick ---")
s=s[:i]+'''    def _learn(self, i, berries):
        """Remember how each kind of berry turned out: +1 for good, -1 for bad."""
        rate = self.genes.body[i, LEARNING] * self.cfg.learning * ~self._lack(i, "learning")
        for kind in (0, 1):
            outcome = 1 if kind == self.water.good_kind else -1
            step = rate * (berries[:, kind] > 0)
            self.learned[i, kind] += step * (outcome - self.learned[i, kind])

'''+s[j:]; open('ecosystem/world.py','w').write(s)
edit('ecosystem/world.py',[
("from .water import FOOD,","from .water import BERRY_A, BERRY_B, FOOD,"),
("        self.learned = np.zeros((n, N_OUT, cfg.max_neurons), np.float32)\n        self.trace = np.zeros_like(self.learned)        # recent actions, awaiting their outcome\n        self.expected = np.zeros(n, np.float32)         # running average of outcomes\n","        self.learned = np.zeros((n, 2), np.float32)     # -1..1: experience with each berry\n"),
("self.learned, self.trace, self.expected):","self.learned):"),
("think(genes, self._sense(i), self.hidden[i],\n                                               self.learned[i])\n        self._explore(i)\n","think(genes, self._sense(i), self.hidden[i])\n"),
("        self._learn(i, np.tanh((food + released + meat[i]) / 8 - poison - burn - wound[i]))\n",""),
("            self.tally[\"food_energy\"] +=","""            picked = np.zeros((len(i), 2))
            picked[eaters] = water.eat_berries(self.pos[i[eaters]], cfg.cell_radius + 0.4)
            self._learn(i, picked)
            good, bad = picked[:, water.good_kind], picked[:, 1 - water.good_kind]
            food += good * cfg.berry_energy
            sick += bad * cfg.berry_harm
            self.tally["good_berries"] += int(good.sum())
            self.tally["bad_berries"] += int(bad.sum())
            self.tally["food_energy"] +="""),
("        food = np.zeros(len(i), np.float32)\n","        food, sick = np.zeros((2, len(i)), np.float32)\n"),
("cfg.toxin_half**2)\n","cfg.toxin_half**2) + sick\n"),
("level[10], side[10], level[11]], 1)","level[10], side[10], level[11],\n                      level[12], side[12], level[13], side[13],\n                      learnt[0] * level[12] + learnt[1] * level[13],\n                      learnt[0] * side[12] + learnt[1] * side[13]], 1)"),
("np.where(both, raw[GRAZER_CALL], raw[HUNTER_CALL])])","np.where(both, raw[GRAZER_CALL], raw[HUNTER_CALL]),\n                          raw[BERRY_A], raw[BERRY_B]])"),
("        now = level[[0, 4]].T\n","        now, learnt = level[[0, 4]].T, self.learned[i].T\n"),
('        row["toxin_bound"]','        berries = t["good_berries"] + t["bad_berries"]\n        row["berries"] = 1000 * berries / max(t["grazer_steps"], 1)\n        row["berries_good"] = t["good_berries"] / max(berries, 1)\n        row["toxin_bound"]'),
])
edit('ecosystem/arena.py',[('    food = (w.tally["food_energy"] + w.tally["sugar_energy"]) / N_GRAZERS','    t, cfg = w.tally, w.cfg\n    berries = t["good_berries"] * cfg.berry_energy - t["bad_berries"] * cfg.berry_harm\n    food = (t["food_energy"] + t["sugar_energy"] + berries) / N_GRAZERS')])
edit('ecosystem/experiment.py',[('    "no learning": {"learning": False},\n','    "no learning": {"learning": False},\n    "constant berries": {"berry_swap": 0.0},\n')])
edit('ecosystem/recorder.py',[
("        food[~w.water.food_alive] = 65535\n        d[\"food\"].append(food)\n        d[\"sweet\"].append(w.water.is_sugar.astype(np.uint8))",
"""        food[~w.water.food_alive] = 65535
        berries = _u16(w.water.berry_pos, size)
        berries[~w.water.berry_alive] = 65535
        d["food"].append(np.concatenate([food, berries]))
        # 0 food, 1 sugar, 2 and 3 the berry kinds, 4 and 5 the same while poisonous
        kind = w.water.berry_kind
        berry = 2 + kind + 2 * (kind != w.water.good_kind)
        d["sweet"].append(np.concatenate([w.water.is_sugar, berry]).astype(np.uint8))"""),
('"maxFood": cfg.max_food,','"maxFood": cfg.max_food + cfg.n_berries,')])
s=open('tests/test_ecosystem.py').read();i=s.index('@pytest.mark.parametrize("rate, better"');j=s.index("def test_handicap_is_inherited")
s=s[:i]+'''def test_cells_learn_which_berry_is_good_and_relearn_after_a_swap(rng):
    from ecosystem.genome import LEARNING, SENSORS
    from ecosystem.water import BERRY_A
    w, _ = _duel(rng, 1, 0)
    me, scent = np.array([0]), SENSORS.index("learnt scent level")
    w.genes.body[0, LEARNING] = 0.8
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


'''+s[j:]; open('tests/test_ecosystem.py','w').write(s)
