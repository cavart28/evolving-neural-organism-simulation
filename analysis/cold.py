def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
edit('ecosystem/config.py',[("    # Body\n","""    # Temperature: drifting warm springs in cold water, plus summers and winters
    n_warm: int = 4
    warm_radius: float = 24.0
    season: float = 0.25            # how much warmer summers and colder winters are
    season_length: int = 3000
    cold_from: float = 0.5          # below this temperature (0..1) cold drains energy
    cold_drain: float = 0.12        # energy per step at temperature 0

    # Pain: harm is felt at once, lingers, and teaches. How strongly is heritable (0..1).
    pain: bool = True               # False: nobody feels anything, for control experiments
    pain_half: float = 0.3          # energy loss per step that is felt half as strongly as possible
    pain_decay: float = 0.9         # share of the pain left after each step

    # Body
""")])
edit('ecosystem/genome.py',[
('"learnt scent level", "learnt scent left-right",\n','"learnt scent level", "learnt scent left-right",\n    "warmth", "warmth left-right",\n'),
("SPEED, SPIKE, ARMOUR, LEARNING = 0, 1, 2, 3","SPEED, SPIKE, ARMOUR, LEARNING, PAIN = 0, 1, 2, 3, 4"),
("[n, 4]: speed, spike length, armour, learning rate","[n, 5]: speed, spike length, armour, learning rate, pain sensitivity"),
("z(n, 4), z(n, N_MOL","z(n, 5), z(n, N_MOL"),
("(1.0, 0.7, 0.0, 0.0) if hunter else (1.0, 0.0, 0.0, 0.0)","(1.0, 0.7, 0, 0, 0) if hunter else (1.0, 0, 0, 0, 0)"),
("    g.body[:, LEARNING] = rng.random(n)\n","    g.body[:, [LEARNING, PAIN]] = rng.random((n, 2))\n"),
("(0.4, 0, 0, 0), (1.8, cfg.max_spike, 1, 1)","(0.4, 0, 0, 0, 0), (1.8, cfg.max_spike, 1, 1, 1)"),
])
edit('ecosystem/arena.py',[
("import LEARNING, Genomes","import LEARNING, PAIN, Genomes"),
("        learning = out.body[:, LEARNING].copy()     # belongs to the brain\n","        mind = out.body[:, [LEARNING, PAIN]]        # these belong to the brain\n"),
("(1.2, 1.0, 0.0, 0.0) if hunter else (1.2, 0.0, 0.0, 0.0)","(1.2, 1.0, 0, 0, 0) if hunter else (1.2, 0, 0, 0, 0)"),
("        out.body[:, LEARNING] = learning\n","        out.body[:, [LEARNING, PAIN]] = mind\n")])
edit('ecosystem/water.py',[
("        super().__init__(cfg, rng)\n","        self.warm_pos = rng.uniform(0, cfg.size, (cfg.n_warm, 2))\n        super().__init__(cfg, rng)\n        self._update_temperature()\n"),
("    def _near_patch(","""    def _update_temperature(self):
        \"\"\"0 (icy) to 1 (warm) for every tile.\"\"\"
        cfg = self.cfg
        self.warm_pos = (self.warm_pos + self.rng.normal(0, 0.3, self.warm_pos.shape)) % cfg.size
        x = np.arange(cfg.grid) * self.tile
        gap = (x[None] - self.warm_pos.T[:, :, None] + cfg.size / 2) % cfg.size - cfg.size / 2
        ex, ey = np.exp(-gap**2 / (2 * cfg.warm_radius**2))
        season = cfg.season * np.sin(2 * np.pi * self.clock / cfg.season_length)
        self.warmth = np.clip(ey.T @ ex + season, 0, 1).astype(np.float32)

    def _near_patch("""),
("            self._update_berries()","            self._update_berries()\n            self._update_temperature()"),
])
edit('ecosystem/world.py',[
("import (ARMOUR, LEARNING, N_IN, N_OUT,","import (ARMOUR, LEARNING, N_IN, N_OUT, PAIN,"),
('"calling", "building"]','"calling", "building", "pain"]'),
("water.light[None], water.loose[None],","water.light[None], water.warmth[None], water.loose[None],"),
("                          raw[BERRY_A], raw[BERRY_B]])","                          raw[BERRY_A], raw[BERRY_B]])\n        warmth = raw[-4]"),
("rival, kin, raw[-4],","rival, kin, raw[-5],"),
("learnt[0] * side[12] + learnt[1] * side[13]], 1)","learnt[0] * side[12] + learnt[1] * side[13],\n                      2 * (warmth[:n] + warmth[n:]) / 2, 8 * (warmth[:n] - warmth[n:])], 1)"),
("    def _learn(self, i, berries):\n        \"\"\"Remember how each kind of berry turned out: +1 for good, -1 for bad.\"\"\"\n","""    def _sensitivity(self, i) -> np.ndarray:
        return self.genes.body[i, PAIN] * self.cfg.pain * ~self._lack(i, "pain")

    def _feel(self, i, harm):
        \"\"\"Pain rises at once with harm, more steeply for small harm, and fades slowly.\"\"\"
        felt = self._sensitivity(i) * harm / (harm + self.cfg.pain_half)
        self.pain[i] = np.maximum(self.cfg.pain_decay * self.pain[i], felt)

    def _learn(self, i, berries):
        \"\"\"Remember how each kind of berry turned out: +1 for good, and for bad minus the
        sensitivity to pain. A cell that feels no pain cannot learn what is bad for it.\"\"\"
"""),
("            outcome = 1 if kind == self.water.good_kind else -1\n","            outcome = 1 if kind == self.water.good_kind else -self._sensitivity(i)\n"),
("        speed, spike, armour, _ = genes.body.T","        speed, spike, armour = genes.body.T[:3]"),
("        wound, meat, killer = self._fight()\n","""        cold = np.maximum(cfg.cold_from - water.sample(water.warmth[None], self.pos[i])[0], 0)
        nest = self._structure_at(self.pos[i], True, i) * family * cfg.structure_effect
        chill = cfg.cold_drain * cold / cfg.cold_from / (1 + cfg.shelter * nest)

        wound, meat, killer = self._fight()
"""),
("- poison - burn - wound[i]","- poison - burn - chill - wound[i]"),
("        self.pain[i] = 2 * (poison + burn + wound[i])\n","        self._feel(i, poison + burn + chill + wound[i])\n"),
("[upkeep, poison, burn, wound[i]], 0)","[upkeep, poison, burn, wound[i], chill], 0)"),
("        for cause in (STARVED, POISONED, BURNED):\n            self._kill(i[dead & (worst == cause)], cause)","        for cause, column in ((STARVED, 0), (POISONED, 1), (BURNED, 2), (FROZEN, 4)):\n            self._kill(i[dead & (worst == column)], cause)"),
('("speed", "spike", "armour", "learning")','("speed", "spike", "armour", "learning", "pain")'),
('        row["toxin_bound"]','        live = np.flatnonzero(self.alive)\n        warmth = self.water.warmth\n        row["warmth"], row["cell_warmth"] = warmth.mean(), 0\n        if len(live):\n            row["cell_warmth"] = self.water.sample(warmth[None], self.pos[live])[0].mean()\n        row["toxin_bound"]'),
])
edit('ecosystem/experiment.py',[('    "constant berries": {"berry_swap": 0.0},\n','    "constant berries": {"berry_swap": 0.0},\n    "no cold": {"cold_drain": 0.0},\n    "no pain": {"pain": False},\n')])
edit('ecosystem/recorder.py',[("*w.water.built / 4]), 0, 1))","*w.water.built / 4,\n                                             w.water.warmth**2]), 0, 1))")])
edit('ecosystem/viewer.html',[
("const N = 5,","const N = 6,"),("fieldEvery)*5*n*n;","fieldEvery)*6*n*n;"),
("base = [18+110*l+110*b, 63+115*l+50*b, 73+72*l],","cold = Math.max(0,1-F[o+5*n*n+i]/127)*.85, warm = [18+110*l+110*b, 63+115*l+50*b, 73+72*l], base = warm.map((v,j) => v+([96,140,205][j]-v)*cold*.6),"),
("    if (clip.sweet[f*M+i]) {","    const kind = clip.sweet[f*M+i];\n    if (kind>1) { g.save(); g.beginPath(); g.arc(x,y,.8,0,TAU); g.fillStyle = kind%2 ? '#ff9ed8' : '#ffb347'; g.fill(); g.stroke(); if (kind>3) { g.strokeStyle = '#1c0f1f'; g.lineWidth = .3; g.beginPath(); g.moveTo(x-.5,y-.5); g.lineTo(x+.5,y+.5); g.moveTo(x+.5,y-.5); g.lineTo(x-.5,y+.5); g.stroke(); } g.restore(); berryless = false; continue; }\n    if (kind) {"),
("  g.fill(); g.stroke();\n  const C = clip.cells","  g.fill(dots); g.stroke(dots);\n  const C = clip.cells"),
("g.lineWidth = .15; g.beginPath();\n  for (let i=0; i<M","g.lineWidth = .15; const dots = new Path2D();\n  for (let i=0; i<M"),
("{ g.moveTo(x+1.2,y); g.lineTo(x,y+1.2); g.lineTo(x-1.2,y); g.lineTo(x,y-1.2); g.closePath(); }\n    else { g.moveTo(x+.5,y); g.arc(x,y,.5,0,TAU); }","{ dots.moveTo(x+1.2,y); dots.lineTo(x,y+1.2); dots.lineTo(x-1.2,y); dots.lineTo(x,y-1.2); dots.closePath(); }\n    else { dots.moveTo(x+.5,y); dots.arc(x,y,.5,0,TAU); }"),
("berryless = false; ",""),
("[spd,spk,arm,lrn] =","[spd,spk,arm,lrn,hurt] ="),
("['Learning',lrn.toFixed(2)]]","['Learning',lrn.toFixed(2)],['Pain felt',hurt.toFixed(2)]]"),
('<span>Brown pellet: carried material.</span>','<span><i style="background:#7a9ccd"></i>Cold water</span><span><i style="background:#ffb347"></i><i style="background:#ff9ed8"></i>Berries, crossed while poisonous</span><span>Brown pellet: carried material.</span>'),
])
open('tests/test_ecosystem.py','a').write('''

def test_cold_drains_energy_and_nests_keep_warm(rng):
    lost = []
    for warmth, mud in ((1.0, 0), (0.0, 0), (0.0, 1)):
        w, _ = _duel(np.random.default_rng(1), 1, 0)
        w.alive[1:] = False
        w.genes.w_out[:] = 0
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
''')
