"""The shared water: currents, light and food as before, plus molecules and scents."""
import numpy as np

from microbe.environment import Environment

from .chemistry import N_MOL, TOXICITY, VENT

# Field numbers after the molecules. The calls are the signals of grazers and hunters.
FOOD, SUGAR, GRAZER, HUNTER, GRAZER_CALL, HUNTER_CALL, BERRY_A, BERRY_B, SHELL = \
    range(N_MOL, N_MOL + 9)
N_FIELDS = N_MOL + 9
DIFFUSION = np.array([0.16] * N_MOL + [0.2] * 9, np.float32)[:, None, None]
DECAY = np.array([0.012] * N_MOL + [0.03, 0.02, 0.04, 0.04, 0.12, 0.12, 0.02, 0.02, 0.03],
                 np.float32)[:, None, None]


def around(c: np.ndarray) -> np.ndarray:
    """Sum of the four neighbours of every tile, for fields [k, g, g] on a wrapped grid."""
    out = np.empty_like(c)
    out[:, 1:], out[:, 0] = c[:, :-1], c[:, -1]
    out[:, :-1] += c[:, 1:]
    out[:, -1] += c[:, 0]
    out[:, :, 1:] += c[:, :, :-1]
    out[:, :, 0] += c[:, :, -1]
    out[:, :, :-1] += c[:, :, 1:]
    out[:, :, -1] += c[:, :, 0]
    return out


def pairs_near(a: np.ndarray, b: np.ndarray, reach: float, size: float):
    """All pairs (index in a, index in b) of points no more than reach apart on a circle, and maybe a few
    more. Sorting one side avoids looking at every pair."""
    order = np.argsort(b)
    b, order = np.concatenate([b[order] + k * size for k in (-1, 0, 1)]), np.tile(order, 3)
    reach += 1e-3               # rounding must not lose a pair
    low, high = np.searchsorted(b, a - reach), np.searchsorted(b, a + reach)
    n = high - low
    first = np.repeat(low - np.concatenate([[0], np.cumsum(n)[:-1]]), n)
    return np.repeat(np.arange(len(a)), n), order[first + np.arange(n.sum())]


class Water(Environment):
    def __init__(self, cfg, rng):
        g = cfg.grid
        self.clock = 0
        # Structures: built[0] is mud made by grazers, built[1] is web made by hunters.
        # Loose + built + carried material is constant.
        self.built = np.zeros((2, g, g), np.float32)
        self.bound = np.zeros((N_MOL, g, g), np.float32)        # toxin caught in structures
        self.builder = np.full((2, g, g), -1)                   # last cell that built here
        self.shared = np.zeros((2, g, g), bool)                 # built by more than one cell
        # Family mark of each structure: average of its builders' marks, as points on a circle
        self.mark = np.zeros((2, g * g, 2), np.float32)
        self.patch = rng.uniform(0, cfg.size, (cfg.berry_patches, 2))     # even: A, odd: B
        self.berry_kinds = 4 if cfg.more_berries else 2
        self.berry_kind = np.arange(cfg.n_berries) % self.berry_kinds
        if cfg.more_berries and cfg.more_share != 0.5:
            k = np.arange(cfg.n_berries)
            self.berry_kind = k % 2 + 2 * (k // 2 % 12 < round(12 * cfg.more_share))
        self.more_scents = np.zeros((2, g, g), np.float32)      # of berries C and D
        self.berry_pos = self._near_patch(rng, cfg, self.berry_kind)
        self.berry_alive = rng.random(cfg.n_berries) < 0.5
        self.good_kind = int(rng.integers(2))
        self.warm_pos = rng.uniform(0, cfg.size, (cfg.n_warm, 2))
        self.shell_pos = rng.uniform(0, cfg.size, (cfg.n_shells, 2))
        self.shell_alive = rng.random(cfg.n_shells) < 0.5
        self.shell_left = np.full(cfg.n_shells, cfg.shell_strength)     # damage it still resists
        self.coats = np.zeros((cfg.n_coats, g, g), np.float32)  # scents of the coats of grazers
        self.reef = self._make_reefs(rng, cfg)                  # 0..1, density of the crevices
        super().__init__(cfg, rng)
        self._update_temperature()
        patchy = rng.gamma(1.0, 1.0, (g, g))
        self.loose = (patchy / patchy.mean() * cfg.material).astype(np.float32)

    # ---- structures ---------------------------------------------------------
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

    def drift(self, pos):
        """Structures hold things in place against the current."""
        hold = 1 + 6 * self.cfg.structure_effect * self.sample(self.built, pos).sum(0)
        return super().drift(pos) / hold[:, None]

    def tiles(self, pos: np.ndarray) -> np.ndarray:
        g = self.cfg.grid
        ij = np.rint(pos / self.tile).astype(int) % g
        return ij[:, 1] * g + ij[:, 0]

    def remove(self, field: np.ndarray, tile: np.ndarray, wanted: np.ndarray) -> np.ndarray:
        """Take material from a [g, g] field. If a tile is short, takers share what is there."""
        flat = field.reshape(-1)
        total = np.bincount(tile, wanted, flat.size)
        got = wanted * np.minimum(1, flat[tile] / np.maximum(total[tile], 1e-9))
        flat -= np.bincount(tile, got, flat.size).astype(np.float32)
        np.maximum(flat, 0, out=flat)
        return got

    def add(self, species: int, tile: np.ndarray, amount: np.ndarray, who: np.ndarray,
            hue: np.ndarray):
        flat = self.built[species].reshape(-1)
        last, shared = self.builder[species].reshape(-1), self.shared[species].reshape(-1)
        real = amount > 0
        tile, amount, who, hue = tile[real], amount[real], who[real], hue[real]
        shared[tile] |= (last[tile] >= 0) & (last[tile] != who)
        last[tile] = who
        angle = 2 * np.pi * hue
        added = np.bincount(tile, amount, flat.size).astype(np.float32)
        weight = np.maximum(flat + added, 1e-6)
        for k, part in enumerate((np.cos(angle), np.sin(angle))):
            mark = self.mark[species, :, k]
            mark[:] = (mark * flat + np.bincount(tile, amount * part, flat.size)) / weight
        flat += added

    def kinship(self, species: int, tile: np.ndarray, hue: np.ndarray) -> np.ndarray:
        """0..1: how closely the family mark of the structures in these tiles matches hue."""
        x, y = self.mark[species, tile].T
        gap = np.arctan2(y, x) / (2 * np.pi) - hue
        gap = (gap + 0.5) % 1 - 0.5
        return np.hypot(x, y) * np.exp(-(gap / self.cfg.kin_width)**2)

    def _update_structures(self):
        cfg = self.cfg
        crumbs = cfg.erosion * self.built
        self.built -= crumbs
        self.loose += crumbs.sum(0)
        gone = self.built < 0.05
        self.builder[gone], self.shared[gone] = -1, False
        loose = self.loose
        self.loose = loose + 0.01 * (np.roll(loose, 1, 0) + np.roll(loose, -1, 0)
                                     + np.roll(loose, 1, 1) + np.roll(loose, -1, 1) - 4 * loose)
        density = self.built.sum(0)
        rate = cfg.structure_effect * cfg.binding * density / (1 + density)
        for m in np.flatnonzero(TOXICITY):
            caught = rate * self.chem[m]
            freed = np.where(density < 0.05, 1, cfg.leak) * self.bound[m]
            self.chem[m] += freed - caught
            self.bound[m] += caught - freed

    def _update_temperature(self):
        """0 (icy) to 1 (warm) for every tile."""
        cfg = self.cfg
        self.warm_pos = (self.warm_pos + self.rng.normal(0, 0.3, self.warm_pos.shape)) % cfg.size
        x = np.arange(cfg.grid) * self.tile
        gap = (x[None] - self.warm_pos.T[:, :, None] + cfg.size / 2) % cfg.size - cfg.size / 2
        ex, ey = np.exp(-gap**2 / (2 * cfg.warm_radius**2))
        season = cfg.season * np.sin(2 * np.pi * self.clock / cfg.season_length)
        self.warmth = np.clip(ey.T @ ex + season, 0, 1).astype(np.float32)

    def _grow(self, n: int, sugar: bool = False):
        cfg, rng = self.cfg, self.rng
        if sugar or not cfg.n_blooms:
            return super()._grow(n, sugar)
        if not hasattr(self, "bloom"):
            self.bloom = self._lit_spots(cfg.n_blooms)
        over = np.flatnonzero(rng.random(cfg.n_blooms) < 1 / cfg.bloom_life)
        self.bloom[over] = self._lit_spots(len(over))
        free = np.flatnonzero(~self.food_alive)[:n]
        centre = self.bloom[rng.integers(0, cfg.n_blooms, len(free))]
        self.food_pos[free] = (centre + rng.normal(0, cfg.bloom_radius, centre.shape)) % cfg.size
        self.food_alive[free], self.is_sugar[free] = ~self._barren(self.food_pos[free]), False

    def _lit_spots(self, n: int) -> np.ndarray:
        """Random places, more often in the light, by the same rule as evenly spread food."""
        tile = np.searchsorted(self.growth_cdf, self.rng.random(n))
        tile = np.minimum(tile, self.cfg.grid**2 - 1)
        return np.stack([tile % self.cfg.grid, tile // self.cfg.grid], 1) * self.tile

    def _near_patch(self, rng, cfg, kind: np.ndarray) -> np.ndarray:
        k = self.berry_kinds
        patch = k * rng.integers(0, cfg.berry_patches // k, len(kind)) + kind
        return (self.patch[patch] + rng.normal(0, cfg.patch_radius, (len(kind), 2))) % cfg.size

    def _update_berries(self):
        cfg, rng = self.cfg, self.rng
        if cfg.berry_swap and not cfg.day_length and rng.random() < 1 / cfg.berry_swap:
            self.good_kind = 1 - self.good_kind
        empty = np.flatnonzero(~self.berry_alive)
        new = rng.permutation(empty)[:rng.poisson(cfg.berry_growth)]
        if cfg.vitamins:                # A and B grow as if C and D were not there
            extra = self.berry_kind[empty] > 1
            new = np.concatenate([rng.permutation(empty[~extra])[:rng.poisson(cfg.berry_growth)],
                                  rng.permutation(empty[extra])[:rng.poisson(cfg.vitamin_growth)]])
        self.berry_pos[new] = self._near_patch(rng, cfg, self.berry_kind[new])
        self.berry_alive[new] = ~self._barren(self.berry_pos[new])
        self.patch = (self.patch + rng.normal(0, 0.2, self.patch.shape)) % cfg.size

    def eat_berries(self, pos: np.ndarray, reach: float) -> np.ndarray:
        """Cells swallow the berries they touch; the nearest cell gets it. Returns [n, kinds]
        berries of each kind per cell."""
        out, live = np.zeros((len(pos), self.berry_kinds)), np.flatnonzero(self.berry_alive)
        if not len(live) or not len(pos):
            return out
        # Most berries are far from every cell. Only those in a tile near a cell need a closer look
        size, g, wide = self.cfg.size, self.cfg.grid, int(np.ceil(reach / self.tile))
        near = np.zeros((g, g), bool)
        near.reshape(-1)[self.tiles(pos)] = True
        for axis in (0, 1):
            near = np.any([np.roll(near, k, axis) for k in range(-wide, wide + 1)], 0)
        live = live[near.reshape(-1)[self.tiles(self.berry_pos[live])]]
        if not len(live):
            return out
        berry, cell = pairs_near(self.berry_pos[live, 0], pos[:, 0], reach, size)
        gap = (self.berry_pos[live[berry]] - pos[cell] + size / 2) % size - size / 2
        far = (gap**2).sum(1)
        touch = np.flatnonzero(far < reach**2)
        touch = touch[np.lexsort((cell[touch], far[touch], berry[touch]))]
        berry, first = np.unique(berry[touch], return_index=True)       # the nearest cell comes first
        hit, who = live[berry], cell[touch[first]]
        np.add.at(out, (who, self.berry_kind[hit]), 1)
        self.berry_alive[hit] = False
        return out

    def _update_shells(self):
        cfg, rng = self.cfg, self.rng
        self.shell_left = np.minimum(self.shell_left + cfg.shell_healing, cfg.shell_strength)
        new = rng.permutation(np.flatnonzero(~self.shell_alive))[:rng.poisson(cfg.shell_growth)]
        self.shell_alive[new], self.shell_left[new] = True, cfg.shell_strength
        self.shell_pos[new] = rng.uniform(0, cfg.size, (len(new), 2))

    def touched_shell(self, pos: np.ndarray) -> np.ndarray:
        """Number of the nearest shell within reach of each position, or -1."""
        live = np.flatnonzero(self.shell_alive)
        if not len(live) or not len(pos):
            return np.full(len(pos), -1)
        size = self.cfg.size
        gap = (self.shell_pos[live][None] - pos[:, None] + size / 2) % size - size / 2
        far = (gap**2).sum(2)
        near = far.argmin(1)
        return np.where(far[np.arange(len(pos)), near] < self.cfg.shell_reach**2, live[near], -1)

    def shell_feel(self, pos: np.ndarray) -> np.ndarray:
        """0 without contact, 1 at an intact shell, rising to 2 as it is about to open."""
        shell = self.touched_shell(pos)
        if not len(self.shell_left):
            return np.zeros(len(pos), np.float32)
        return np.where(shell >= 0, 2 - self.shell_left[shell] / self.cfg.shell_strength, 0)

    def hammer(self, pos: np.ndarray, effort: np.ndarray):
        """Cells hammer at the shell they touch. Returns (energy per cell, who touches a shell)."""
        shell = self.touched_shell(pos)
        at, gain = shell >= 0, np.zeros(len(pos))
        if not at.any():
            return gain, at
        n = len(self.shell_left)
        self.shell_left -= np.bincount(shell[at], effort[at], n)
        open_now = self.shell_alive & (self.shell_left <= 0)
        share = open_now * self.cfg.shell_energy / np.maximum(np.bincount(shell[at], minlength=n), 1)
        gain[at] = share[shell[at]]
        self.shell_alive[open_now] = False
        return gain, at

    def smelling(self, pos: np.ndarray) -> np.ndarray:
        """Scent strength of food at pos. Pulses average to 1 over time, like steady scent."""
        cfg = self.cfg
        if not cfg.pulse_period:
            return np.ones(len(pos), np.float32)
        # Regions a quarter of the world wide pulse at different moments
        region = np.floor(4 * pos / cfg.size).astype(int) % 4
        phase = (region[:, 0] * 5 + region[:, 1] * 3) % 16 / 16
        on = (self.clock / cfg.pulse_period + phase) % 1 < cfg.pulse_share
        return on.astype(np.float32) / cfg.pulse_share

    def call(self, species: int, pos: np.ndarray, strength: np.ndarray):
        g = self.cfg.grid
        self.chem[GRAZER_CALL + species] += np.bincount(
            self.tiles(pos), strength, g * g).reshape(g, g)

    def _scent(self, pos: np.ndarray, amount: float) -> np.ndarray:
        size = self.cfg.grid**2
        return amount * np.bincount(self.tiles(pos), self.smelling(pos), size).reshape(
            self.cfg.grid, self.cfg.grid)

    def _update_chemicals(self, scents):
        """scents: (grazer positions, hunter positions)."""
        cfg, c = self.cfg, self.chem
        self.clock += 1
        if len(c) != N_FIELDS:                      # first call
            c = np.zeros((N_FIELDS, cfg.grid, cfg.grid), np.float32)
        index, weight = self.upstream
        flat = c.reshape(N_FIELDS, -1)
        c = flat.take(index[0], 1) * weight[0]
        for k in (1, 2, 3):
            c += flat.take(index[k], 1) * weight[k]
        c += DIFFUSION * (around(c) - 4 * c) - DECAY * c
        c[VENT] += self._deposit(self.toxin_pos, cfg.vent_rate)
        c[FOOD] += self._scent(self.food_pos[self.food_alive & ~self.is_sugar], 0.1)
        c[SUGAR] += self._scent(self.food_pos[self.food_alive & self.is_sugar], 0.3)
        for kind in (0, 1):
            ripe = self.berry_alive & (self.berry_kind == kind)
            c[BERRY_A + kind] += self._deposit(self.berry_pos[ripe], cfg.berry_scent)
        if cfg.more_berries:
            old = self.more_scents.reshape(2, -1)
            new = sum(old.take(index[k], 1) * weight[k] for k in range(4)).reshape(self.more_scents.shape)
            new += DIFFUSION[BERRY_A] * (around(new) - 4 * new) - DECAY[BERRY_A] * new
            for kind in (2, 3):
                new[kind - 2] += self._deposit(self.berry_pos[self.berry_alive & (self.berry_kind == kind)], cfg.berry_scent)
            self.more_scents = new.astype(np.float32)
        if self.cfg.n_shells:
            c[SHELL] += self._deposit(self.shell_pos[self.shell_alive], 0.6)
        if len(scents):
            c[GRAZER] += self._deposit(scents[0], 0.1)
            c[HUNTER] += self._deposit(scents[1], 0.3)
        self.chem = c.astype(np.float32)
        if len(scents):
            self._update_structures()
            self._update_berries()
            if cfg.n_shells:
                self._update_shells()
            self._update_temperature()

    def spread_coats(self, pos: np.ndarray, coat: np.ndarray):
        """The scents of the coats drift, spread and fade like the scent of grazers."""
        index, weight = self.upstream
        flat = self.coats.reshape(len(self.coats), -1)
        c = sum(flat.take(index[k], 1) * weight[k] for k in range(4))
        c += DIFFUSION[GRAZER] * (around(c) - 4 * c) - DECAY[GRAZER] * c
        for kind in range(len(c)):
            c[kind] += self._deposit(pos[coat == kind], 0.1)
        self.coats = c.astype(np.float32)

    def take_in(self, pos: np.ndarray):
        """Molecules around each cell. Returns (tile numbers, concentrations [n, 8], share).

        share is the part of the tile's molecules each cell can process this step. Cells in
        a crowded tile split its content, so together they never use more than is there.
        """
        tile = self.tiles(pos)
        crowd = np.bincount(tile, minlength=self.cfg.grid**2)[tile]
        share = np.minimum(self.cfg.uptake, 1 / crowd).astype(np.float32)
        return tile, self.chem[:N_MOL].reshape(N_MOL, -1)[:, tile].T, share

    def give_back(self, tile: np.ndarray, change: np.ndarray):
        """Add change [n, 8] in molecules to the given tiles."""
        g = self.cfg.grid
        for m in range(N_MOL):
            self.chem[m] += np.bincount(tile, change[:, m], g * g).reshape(g, g)
        np.maximum(self.chem, 0, out=self.chem)         # rounding only
