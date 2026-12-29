"""The shared water: currents, light and food as before, plus molecules and scents."""
import numpy as np

from microbe.environment import Environment

from .chemistry import N_MOL, VENT

FOOD, SUGAR, GRAZER, HUNTER = range(N_MOL, N_MOL + 4)       # field numbers after the molecules
N_FIELDS = N_MOL + 4
DIFFUSION = np.array([0.16] * N_MOL + [0.2] * 4, np.float32)[:, None, None]
DECAY = np.array([0.012] * N_MOL + [0.03, 0.02, 0.04, 0.04], np.float32)[:, None, None]


class Water(Environment):
    def _update_chemicals(self, scents):
        """scents: (grazer positions, hunter positions)."""
        cfg, c = self.cfg, self.chem
        if len(c) != N_FIELDS:                      # first call
            c = np.zeros((N_FIELDS, cfg.grid, cfg.grid), np.float32)
        index, weight = self.upstream
        c = (c.reshape(N_FIELDS, -1)[:, index] * weight).sum(1)
        around = np.roll(c, 1, 1) + np.roll(c, -1, 1) + np.roll(c, 1, 2) + np.roll(c, -1, 2)
        c += DIFFUSION * (around - 4 * c) - DECAY * c
        c[VENT] += self._deposit(self.toxin_pos, cfg.vent_rate)
        c[FOOD] += self._deposit(self.food_pos[self.food_alive & ~self.is_sugar], 0.1)
        c[SUGAR] += self._deposit(self.food_pos[self.food_alive & self.is_sugar], 0.3)
        if len(scents):
            c[GRAZER] += self._deposit(scents[0], 0.1)
            c[HUNTER] += self._deposit(scents[1], 0.3)
        self.chem = c.astype(np.float32)

    def take_in(self, pos: np.ndarray):
        """Molecules around each cell. Returns (tile numbers, concentrations [n, 8], share).

        share is the part of the tile's molecules each cell can process this step. Cells in
        a crowded tile split its content, so together they never use more than is there.
        """
        g = self.cfg.grid
        ij = np.rint(pos / self.tile).astype(int) % g
        tile = ij[:, 1] * g + ij[:, 0]
        crowd = np.bincount(tile, minlength=g * g)[tile]
        share = np.minimum(self.cfg.uptake, 1 / crowd).astype(np.float32)
        return tile, self.chem[:N_MOL].reshape(N_MOL, -1)[:, tile].T, share

    def give_back(self, tile: np.ndarray, change: np.ndarray):
        """Add change [n, 8] in molecules to the given tiles."""
        g = self.cfg.grid
        for m in range(N_MOL):
            self.chem[m] += np.bincount(tile, change[:, m], g * g).reshape(g, g)
        np.maximum(self.chem, 0, out=self.chem)         # rounding only
