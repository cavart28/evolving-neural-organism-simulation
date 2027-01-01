"""The water: currents, light, food, toxin plumes and scents."""
import numpy as np

from .config import Config

FOOD, TOXIN, PREDATOR, SUGAR = 0, 1, 2, 3    # chemical fields


class Environment:
    def __init__(self, cfg: Config, rng: np.random.Generator):
        self.cfg, self.rng = cfg, rng
        g = cfg.grid
        self.tile = cfg.size / g
        axis = (np.arange(g) * self.tile).astype(np.float32)
        self.gx, self.gy = np.meshgrid(axis, axis)          # arrays are [row=y, col=x]
        self.chem = np.zeros((4, g, g), np.float32)

        # Currents: a few slowly shifting whirl patterns that tile the world
        self.modes = np.array([(1, 1), (1, -1), (2, 1), (1, -2)]) * 2 * np.pi / cfg.size
        self.mode_phase = rng.uniform(0, 2 * np.pi, 4)
        self.mode_drift = rng.normal(0, 0.0012, 4)

        self.light_pos = rng.uniform(0, cfg.size, (cfg.n_lights, 2))
        self.light_vel = self._random_velocity(cfg.n_lights, 0.02)
        self.toxin_pos = rng.uniform(0, cfg.size, (cfg.n_toxin, 2))
        self.toxin_vel = self._random_velocity(cfg.n_toxin, 0.03)

        self.food_pos = np.zeros((cfg.max_food, 2), np.float32)
        self.food_alive = np.zeros(cfg.max_food, bool)
        self.is_sugar = np.zeros(cfg.max_food, bool)
        self._update_slow_fields()
        self._grow(300)
        self._grow(40, sugar=True)
        for step in range(300):                             # let scents spread first
            self._update_chemicals(np.zeros((0, 2)))

    def _random_velocity(self, n: int, speed: float) -> np.ndarray:
        a = self.rng.uniform(0, 2 * np.pi, n)
        return speed * np.stack([np.cos(a), np.sin(a)], 1)

    # ---- fields -------------------------------------------------------------
    def _update_slow_fields(self):
        cfg = self.cfg
        u = np.zeros_like(self.gx)
        v = np.zeros_like(self.gx)
        spin = np.zeros_like(self.gx)
        for (kx, ky), phase in zip(self.modes, self.mode_phase):
            k = np.hypot(kx, ky)
            arg = kx * self.gx + ky * self.gy + phase
            u += ky / k * np.cos(arg)
            v -= kx / k * np.cos(arg)
            spin += k * np.sin(arg)
        self.flow = np.stack([u, v]).astype(np.float32) * cfg.flow_speed
        self.spin = spin.astype(np.float32) * cfg.flow_speed   # rotation rate of the water

        light = np.zeros_like(self.gx)
        half = cfg.size / 2
        for x, y in self.light_pos:         # the exponential of a sum is a product: one row times one column
            dx = (self.gx[0] - x + half) % cfg.size - half
            dy = (self.gy[:, 0] - y + half) % cfg.size - half
            light += np.outer(np.exp(-dy**2 / (2 * cfg.light_radius**2)), np.exp(-dx**2 / (2 * cfg.light_radius**2)))
        self.light = np.minimum(light, 1).astype(np.float32)
        growth = (self.light**2 + cfg.food_dark_growth).ravel()
        self.growth_cdf = np.cumsum(growth) / growth.sum()
        dark = ((1 - self.light)**4).ravel() + 1e-9
        self.sugar_cdf = np.cumsum(dark) / dark.sum()

        # Where did the water in each tile come from? (used to carry scents along)
        self.upstream = self._corners(self.gx - self.flow[0], self.gy - self.flow[1])

    def _corners(self, x, y):
        """Indices and weights for reading a wrapped grid between its points."""
        g = self.cfg.grid
        fx, fy = np.asarray(x) / self.tile, np.asarray(y) / self.tile
        x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
        tx, ty = (fx - x0).astype(np.float32), (fy - y0).astype(np.float32)
        x0, y0 = x0 % g, y0 % g
        x1, y1 = (x0 + 1) % g, (y0 + 1) % g
        index = np.stack([y0 * g + x0, y0 * g + x1, y1 * g + x0, y1 * g + x1])
        weight = np.stack([(1 - tx) * (1 - ty), tx * (1 - ty), (1 - tx) * ty, tx * ty])
        return index, weight

    def sample(self, fields: np.ndarray, pos: np.ndarray) -> np.ndarray:
        """Read stacked fields [k, g, g] at positions [n, 2] -> [k, n]."""
        index, weight = self._corners(pos[:, 0], pos[:, 1])
        flat = fields.reshape(len(fields), -1)
        return (flat[:, index] * weight).sum(1)

    def drift(self, pos: np.ndarray) -> np.ndarray:
        """How far the current moves things at pos [n, 2] in one step."""
        return self.sample(self.flow, pos).T

    def _deposit(self, pos: np.ndarray, amount: float) -> np.ndarray:
        g = self.cfg.grid
        ij = np.rint(pos / self.tile).astype(int) % g
        counts = np.bincount(ij[:, 1] * g + ij[:, 0], minlength=g * g)
        return amount * counts.reshape(g, g)

    def _update_chemicals(self, predator_pos: np.ndarray):
        cfg, c = self.cfg, self.chem
        index, weight = self.upstream
        c = (c.reshape(len(c), -1)[:, index] * weight).sum(1)
        around = (np.roll(c, 1, 1) + np.roll(c, -1, 1) + np.roll(c, 1, 2) + np.roll(c, -1, 2))
        d = np.array(cfg.diffusion, np.float32)[:, None, None]
        k = np.array(cfg.decay, np.float32)[:, None, None]
        c = c + d * (around - 4 * c) - k * c
        c[FOOD] += self._deposit(self.food_pos[self.food_alive & ~self.is_sugar], 0.1)
        c[SUGAR] += self._deposit(self.food_pos[self.food_alive & self.is_sugar], 0.3)
        c[TOXIN] += self._deposit(self.toxin_pos, cfg.toxin_rate)
        c[PREDATOR] += self._deposit(predator_pos, 1.0)
        self.chem = c.astype(np.float32)

    # ---- food ---------------------------------------------------------------
    def _grow(self, n: int, sugar: bool = False):
        cdf = self.sugar_cdf if sugar else self.growth_cdf
        free = np.flatnonzero(~self.food_alive)[:n]
        tiles = np.searchsorted(cdf, self.rng.random(len(free)))
        tiles = np.minimum(tiles, self.cfg.grid**2 - 1)
        xy = np.stack([tiles % self.cfg.grid, tiles // self.cfg.grid], 1) * self.tile
        self.food_pos[free] = (xy + self.rng.uniform(-0.5, 0.5, xy.shape) * self.tile) % self.cfg.size
        self.food_alive[free] = True
        self.is_sugar[free] = sugar

    def leave_remains(self, pos: np.ndarray):
        """Dead cells turn into ordinary food particles."""
        spots = np.repeat(pos, self.cfg.carrion, 0)
        free = np.flatnonzero(~self.food_alive)[:len(spots)]
        spots = spots[:len(free)] + self.rng.normal(0, 1, (len(free), 2))
        self.food_pos[free] = spots % self.cfg.size
        self.food_alive[free] = True
        self.is_sugar[free] = False

    def eat(self, pos: np.ndarray, reach: float):
        """Cells at pos [n, 2] swallow what they touch. Returns (food, sugar) counts per cell."""
        g, size = int(self.cfg.size), self.cfg.size
        # Paint each cell on a 1-unit grid so that each food particle only checks one cell
        owner = np.full((g, g), -1)
        base = np.floor(pos).astype(int)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                owner[(base[:, 1] + dy) % g, (base[:, 0] + dx) % g] = np.arange(len(pos))
        food = np.flatnonzero(self.food_alive)
        tile = np.floor(self.food_pos[food]).astype(int) % g
        who = owner[tile[:, 1], tile[:, 0]]
        food, who = food[who >= 0], who[who >= 0]
        gap = (self.food_pos[food] - pos[who] + size / 2) % size - size / 2
        hit = (gap**2).sum(1) < reach**2
        self.food_alive[food[hit]] = False
        sweet = self.is_sugar[food[hit]]
        return (np.bincount(who[hit][~sweet], minlength=len(pos)),
                np.bincount(who[hit][sweet], minlength=len(pos)))

    # ---- one tick -----------------------------------------------------------
    def step(self, t: int, predator_pos: np.ndarray):
        cfg, rng = self.cfg, self.rng
        if t % cfg.slow_every == 0:
            self.mode_phase += self.mode_drift * cfg.slow_every
            for pos, vel in ((self.light_pos, self.light_vel), (self.toxin_pos, self.toxin_vel)):
                speed = np.linalg.norm(vel, axis=1, keepdims=True)
                vel += rng.normal(0, 0.1, vel.shape) * speed
                vel *= speed / np.linalg.norm(vel, axis=1, keepdims=True)
                pos += vel * cfg.slow_every
                pos %= cfg.size
            self._update_slow_fields()
        self.food_alive &= rng.random(cfg.max_food) > cfg.food_decay
        self._grow(rng.poisson(cfg.food_growth))
        self._grow(rng.poisson(cfg.sugar_growth), sugar=True)
        alive = self.food_alive
        self.food_pos[alive] = (self.food_pos[alive]
                                + self.drift(self.food_pos[alive])) % cfg.size
        self._update_chemicals(predator_pos)
