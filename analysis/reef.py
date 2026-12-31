from pathlib import Path
def sub(path, pairs):
    p = Path(path); t = p.read_text()
    for a, b in pairs:
        assert t.count(a) == 1, (path, a, t.count(a)); t = t.replace(a, b)
    p.write_text(t)
sub("ecosystem/config.py", [('''    # Signals: a short-lived chemical''', '''    # Reefs: narrow crevices that never move. Grazers fit in, the bigger hunters hardly get through
    # and bite badly there. But little food grows inside, so a grazer has to come out to eat. Grazers
    # feel a reef as their own structures, hunters as those of their rival.
    n_reefs: int = 0                # 0 = none
    reef_radius: float = 5.0
    reef_hinder: float = 6.0        # slowing of hunters in the densest reef
    reef_shelter: float = 6.0       # weakening of bites on a cell in the densest reef

    # Signals: a short-lived chemical''')])
sub("ecosystem/water.py", [
('''        super().__init__(cfg, rng)
        self._update_temperature()
''', '''        self.reef = self._make_reefs(rng, cfg)                  # 0..1, density of the crevices
        super().__init__(cfg, rng)
        self._update_temperature()
'''),
('''    # ---- structures ---------------------------------------------------------
''', '''    # ---- structures ---------------------------------------------------------
    @staticmethod
    def _make_reefs(rng, cfg) -> np.ndarray:
        reef = np.zeros((cfg.grid, cfg.grid), np.float32)
        x = np.arange(cfg.grid) * cfg.size / cfg.grid
        for centre in rng.uniform(0, cfg.size, (cfg.n_reefs, 2)):
            gap = (x[None] - centre[:, None] + cfg.size / 2) % cfg.size - cfg.size / 2
            ex, ey = np.exp(-gap**2 / (2 * cfg.reef_radius**2))
            reef = np.maximum(reef, np.clip(1.5 * np.outer(ey, ex), 0, 1))
        return reef.astype(np.float32)

    def _barren(self, pos: np.ndarray) -> np.ndarray:
        """Which of these places are too deep inside a reef for food to grow."""
        if not self.cfg.n_reefs:
            return np.zeros(len(pos), bool)
        return self.rng.random(len(pos)) < self.reef.reshape(-1)[self.tiles(pos)]

'''),
('''        self.food_alive[free], self.is_sugar[free] = True, False
''', '''        self.food_alive[free], self.is_sugar[free] = ~self._barren(self.food_pos[free]), False
'''),
('''        self.berry_alive[new] = True
        self.berry_pos[new] = self._near_patch(rng, cfg, self.berry_kind[new])
''', '''        self.berry_pos[new] = self._near_patch(rng, cfg, self.berry_kind[new])
        self.berry_alive[new] = ~self._barren(self.berry_pos[new])
'''),
])
sub("ecosystem/world.py", [
('''        smell = np.stack([raw[FOOD], raw[SUGAR], TOXICITY @ molecules,
''', '''        if self.cfg.n_reefs:
            reef = 4 * water.sample(water.reef[None], points)[0]
            own, other = own + ~both * reef, other + both * reef
        smell = np.stack([raw[FOOD], raw[SUGAR], TOXICITY @ molecules,
'''),
('''        push /= 1 + cfg.structure_effect * foreign
''', '''        push /= 1 + cfg.structure_effect * foreign
        reef = water.sample(water.reef[None], self.pos[i])[0]
        push /= 1 + cfg.reef_hinder * hunter * reef
        self.tally["in_reef"] += float((reef[~hunter] > 0.5).sum())
'''),
('''                 * self._kin_share(np.arange(len(self.alive))))
''', '''                 * self._kin_share(np.arange(len(self.alive)))
                 + cfg.reef_shelter * self.water.sample(self.water.reef[None], self.pos)[0])
'''),
('''        row["berries_good"] =''', '''        row["in_reef"] = t["in_reef"] / max(t["grazer_steps"], 1)
        row["berries_good"] ='''),
])
