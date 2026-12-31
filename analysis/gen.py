from pathlib import Path
def sub(path, pairs):
    p = Path(path); t = p.read_text()
    for a, b in pairs:
        assert t.count(a) == 1, (path, a, t.count(a)); t = t.replace(a, b)
    p.write_text(t)
sub("ecosystem/danger.py", [
('''"""Does learning pay less when hunters bite harder?
''', '''"""When does learning pay? By default: does it pay less when hunters bite harder?
'''),
('''in worlds that differ only in how strong the bites are.
Run with: python3 -m ecosystem.danger   (about 45 minutes on 4 cores)
''', '''in worlds that differ only in one setting: how strong the bites are, or any other number in config.py.
Run with: python3 -m ecosystem.danger   (about 45 minutes on 4 cores)
      or: python3 -m ecosystem.danger --setting berry_swap --values 250 1000 4000
'''),
("seed, evolve_steps, steps, bite, world_seed, swap = job", "seed, evolve_steps, steps, setting, value, world_seed, swap = job"),
("cfg = replace(EcoConfig(), **CONDITIONS[CONDITION], bite_power=bite, mixing=False)",
 "cfg = replace(EcoConfig(), **{**CONDITIONS[CONDITION], \"mixing\": False, setting: value})"),
('"seed": seed, "bite": bite,', '"seed": seed, "setting": setting, "value": value,'),
('''    p.add_argument("--bites", type=float, nargs="+", default=[0, 2, 6, 12])
''', '''    p.add_argument("--setting", default="bite_power", help="the number in config.py that differs between worlds")
    p.add_argument("--values", type=float, nargs="+", default=[0, 2, 6, 12])
'''),
("a.steps, bite, 100", "a.steps, a.setting, value, 100"),
("for bite in a.bites for swap", "for value in a.values for swap"),
("    for bite in a.bites:\n", "    for value in a.values:\n"),
('r["bite"] == bite', 'r["value"] == value'),
('log.info("bite %-4g share', 'log.info("%s %-5g share'),
("                 bite, share.mean()", "                 a.setting, value, share.mean()"),
])
sub("README.md", [("# cells with and without brain\n", '''# cells with and without brain
    python -m ecosystem.implant --help                               # hand-made brains join a living world
    python -m ecosystem.danger --setting bite_power --values 0 6 12  # when does learning pay?

With `learn_everything` a cell learns not only about berries: any smell that stands out while it feeds or
gets hurt gains or loses value.
''')])
