def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
edit('ecosystem/config.py',[("    # Learning during life:","""    # Senses: each cell has only some of them. A sense has an acuity (0 = missing, 1 = perfect):
    # sharper senses are less noisy but cost more energy.
    evolving_senses: bool = True    # False: every cell has every sense, perfect and free
    start_senses: float = 0.3       # share of the senses that the first cells have
    sense_cost: float = 0.0015      # energy per step for a perfect sense
    sense_noise: float = 0.7        # noise of a sense with acuity near 0
    sense_gain: float = 0.01        # chance per missing sense of gaining it, per division
    sense_sd: float = 0.08          # mutation size of acuity

    # Learning during life:""")])
edit('ecosystem/genome.py',[
('"warmth", "warmth left-right",\n]','"warmth", "warmth left-right",\n    # Phantom senses carry nothing but noise. They show what evolution keeps by accident.\n    "phantom 1", "phantom 2", "phantom 3", "phantom 4",\n]\nPHANTOMS = [k for k, name in enumerate(SENSORS) if name.startswith("phantom")]'),
("    enzymes: np.ndarray ","    acuity: np.ndarray      # [n, sensors]: 0 = lacks this sense .. 1 = perfect\n    enzymes: np.ndarray "),
("z(n, 5), z(n, N_MOL","z(n, 5), z(n, N_IN), z(n, N_MOL"),
("    g.hue[:] = rng.random(n)\n","    has = rng.random(g.acuity.shape) < cfg.start_senses\n    g.acuity[:] = has * rng.uniform(0.2, 1, g.acuity.shape)\n    g.hue[:] = rng.random(n)\n"),
("    e = g.enzymes\n","""    a = g.acuity
    a += (a > 0) * rng.normal(0, cfg.sense_sd, a.shape)
    new = (a <= 0) & (rng.random(a.shape) < cfg.sense_gain)
    a[new] = 0.2
    np.clip(a, 0, 1, out=a)
    e = g.enzymes
"""),
])
edit('ecosystem/world.py',[
("8 * (warmth[:n] - warmth[n:])], 1)","8 * (warmth[:n] - warmth[n:]),\n                      *np.zeros((len(PHANTOMS), n))], 1)"),
("N_OUT, PAIN,","N_OUT, PAIN, PHANTOMS,"),
("        s = np.clip(s, -3, 3).astype(np.float32)\n","""        s = np.clip(s, -3, 3).astype(np.float32)
        s[:, PHANTOMS] = self.rng.normal(0, 1, (n, len(PHANTOMS)))
        if self.cfg.evolving_senses:
            acuity = self.genes.acuity[i]
            noise = self.rng.normal(0, self.cfg.sense_noise, s.shape).astype(np.float32)
            s = (acuity > 0) * (s + (1 - acuity) * noise)
"""),
("                  + work + cfg.call_cost * call\n","                  + work + cfg.call_cost * call\n                  + cfg.evolving_senses * cfg.sense_cost * genes.acuity.sum(1)\n"),
('"building", "pain"]','"building", "pain", "perfect knowledge"]'),
("            self.learned[i, kind] += step * (outcome - self.learned[i, kind])\n","""            self.learned[i, kind] += step * (outcome - self.learned[i, kind])
            if self.lacking == "perfect knowledge":     # test: half the cells are born knowing
                knows = i[~self.genes.handicap[i]]
                self.learned[knows, kind] = 1 if kind == self.water.good_kind else -1
"""),
('            for k, trait in enumerate(("speed"','            row[f"{name}_senses"] = (g.acuity > 0).sum(1).mean() if len(live) else 0\n            for k, trait in enumerate(("speed"'),
])
edit('ecosystem/arena.py',[]) 
edit('ecosystem/experiment.py',[
('    "no pain": {"pain": False},\n','    "no pain": {"pain": False},\n    "all senses": {"evolving_senses": False},\n'),
("from .genome import LEARNING, Genomes","from .genome import LEARNING, PHANTOMS, SENSORS, Genomes"),
])
s=open('ecosystem/world.py').read()
# default of the selection test leaves the special "perfect knowledge" out
s=s.replace('\nCALLS = [','\nNATURAL = ABILITIES[:-1]       # the last one exists only as a test\nCALLS = [',1); open('ecosystem/world.py','w').write(s)
edit('ecosystem/experiment.py',[("abilities=ABILITIES) -> dict","abilities=NATURAL) -> dict"),("import ABILITIES, CALLS","import CALLS, NATURAL")])
edit('ecosystem/__main__.py',[("choices=ABILITIES, default=ABILITIES","choices=ABILITIES, default=NATURAL"),("import ABILITIES, ","import ABILITIES, NATURAL, "),
("report, selection, without","report, selection, senses, without"),
("def run_report(args):",'''def run_senses(args):
    """Which senses does evolution keep, compared with senses that carry only noise?"""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    seeds = range(args.first_seed, args.first_seed + args.seeds)
    kept = senses(args.condition, seeds, args.steps, args.workers)
    (out / f"senses {args.condition}.json".replace(" ", "_")).write_text(
        json.dumps({"steps": args.steps, "acuity": kept}, indent=1))


def run_report(args):'''),
('    sub.add_parser("report"','''    k = sub.add_parser("senses", help="which senses does evolution keep?")
    k.add_argument("--condition", choices=CONDITIONS, default="everything")
    k.add_argument("--seeds", type=int, default=8)
    k.add_argument("--first-seed", type=int, default=51)
    k.add_argument("--steps", type=int, default=12_000)
    k.add_argument("--workers", type=int, default=4)
    k.set_defaults(run=run_senses)
    sub.add_parser("report"'''),
])
open('ecosystem/experiment.py','a').write('''

# ---- which senses are worth having? -------------------------------------------------
def senses(condition, seeds, steps, workers) -> dict:
    """species -> sense -> mean acuity in each lineage. A sense counts as kept on purpose if it
    is sharper than the sharpest phantom of the same lineage in most lineages."""
    with ProcessPoolExecutor(workers) as pool:
        lineages = list(pool.map(_evolve, [(condition, s, steps) for s in seeds]))
    out = {}
    for s, species in enumerate(SPECIES):
        acuity = np.array([pair[s].acuity.mean(0) for pair in lineages])      # [lineage, sense]
        best_phantom = acuity[:, PHANTOMS].max(1)
        out[species] = {name: [round(float(x), 3) for x in acuity[:, k]]
                        for k, name in enumerate(SENSORS)}
        for k in np.argsort(-acuity.mean(0)):
            log.info("%-7s %-28s acuity %.2f   sharper than every phantom in %d of %d", species,
                     SENSORS[k], acuity[:, k].mean(), (acuity[:, k] > best_phantom).sum(),
                     len(lineages))
    return out
''')
edit('ecosystem/recorder.py',[
('int(g.active[slot] @ (1 << np.arange(24)))))','int(g.active[slot] @ (1 << np.arange(24))),\n                              g.acuity[slot].copy() if w.cfg.evolving_senses\n                              else np.ones_like(g.acuity[slot])))'),
("generation, hunter, active = zip","generation, hunter, active, acuity = zip"),
('            "active": active}','            "active": active, "acuity": np.round(np.array(acuity, dtype=float), 2).tolist()}'),
])
edit('ecosystem/viewer.html',[
("#net{width:100%;height:560px","#net{width:100%;height:680px"),
("  I.forEach((p,k) => { b.textAlign = 'right'; b.fillStyle = INK; b.fillText(D.sensors[k],p[0]-16,p[1]); node(p,act(k)); });",
"  I.forEach((p,k) => { const q = clip.acuity[sel][k]; b.textAlign = 'right'; b.fillStyle = INK; b.globalAlpha = q ? .55+.45*q : .22; b.fillText(D.sensors[k],p[0]-16,p[1]); if (q) node(p,act(k)); b.globalAlpha = 1; });"),
("for (let k=0; k<nIn; k++) edge(","for (let k=0; k<nIn; k++) if (clip.acuity[sel][k]) edge("),
("['Step',(clip.start","['Senses',clip.acuity[sel].filter(q => q).length],['Step',(clip.start"),
])
s=open('ecosystem/viewer.html').read()
a="Dot size shows how active a neuron is;"; assert s.count(a)==1
s=s.replace(a,"Faint names are senses it lacks. "+a); open('ecosystem/viewer.html','w').write(s)
# tests that need particular senses
s=open('tests/test_ecosystem.py').read()
a="    w.motors[s, 2] = 1\n    return w, w._fight()\n"; assert s.count(a)==1
s=s.replace(a,"    w.motors[s, 2] = 1\n    w.genes.acuity[:] = 1                                   # perfect senses\n    return w, w._fight()\n")
s+='''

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
'''
open('tests/test_ecosystem.py','w').write(s)
