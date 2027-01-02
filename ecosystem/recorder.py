"""Record short clips of the ecosystem for the HTML viewer."""
import numpy as np

from microbe.recorder import _i8, _u16, pack

from .chemistry import N_MOL, TOXICITY


class EcoClip:
    """Observes a world; never touches its random numbers."""
    EVERY, FIELD_EVERY = 3, 10      # steps per frame, frames per background image

    def __init__(self, world, n_frames: int):
        self.w, self.n_frames, self.start = world, n_frames, world.t
        self.index, self.info = {}, []
        self.counts = []
        self.data = {k: [] for k in ("cells", "energy", "nets", "food", "sweet", "fields", "flow", "load")}

    def _number(self, slot: int) -> int:
        """Number of this cell within the clip; its genome is stored the first time."""
        w, key = self.w, int(self.w.id[slot])
        if key not in self.index:
            self.index[key] = len(self.info)
            g = w.genes
            wiring = np.concatenate([g.w_in[slot].ravel(), g.w_out[slot].ravel(),
                                     g.reflex[slot].ravel()])
            self.info.append((_i8(np.clip(wiring / 4, -1, 1)), g.enzymes[slot].ravel().copy(),
                              g.body[slot].copy(), float(g.hue[slot]), int(w.generation[slot]),
                              int(w.is_hunter[slot]), int(g.active[slot] @ (1 << np.arange(24))),
                              g.acuity[slot].copy() if w.cfg.evolving_senses
                              else np.ones_like(g.acuity[slot]),
                              int(g[[slot]].wires[0]), g.pace[slot].copy()))
        return self.index[key]

    def observe(self) -> bool:
        """Call after every step. Returns True when the clip is complete."""
        w = self.w
        if (w.t - self.start) % self.EVERY:
            return False
        size, i, d = w.cfg.size, np.flatnonzero(w.alive), self.data
        who = np.array([self._number(k) for k in i], dtype="<u2")
        self.counts.append(len(i))
        d["cells"].append(np.stack([who, _u16(w.pos[i, 0], size), _u16(w.pos[i, 1], size),
                                    _u16(w.angle[i] % (2 * np.pi), 2 * np.pi)], 1))
        d["energy"].append(np.clip(w.energy[i] / w.divide_at[i] * 255, 0, 255).astype(np.uint8))
        d["nets"].append(np.concatenate([_i8(w.sensors[i] / 3), _i8(w.hidden[i]),
                                         _i8(w.motors[i])], 1))
        d["load"].append(np.clip(w.load[i] / w.cfg.carry_max * 255, 0, 255).astype(np.uint8))
        food = _u16(w.water.food_pos, size)
        food[~w.water.food_alive] = 65535
        berries = _u16(w.water.berry_pos, size)
        berries[~w.water.berry_alive] = 65535
        d["food"].append(np.concatenate([food, berries]))
        # 0 food, 1 sugar, 2 and 3 the berry kinds, 4 and 5 the same while poisonous
        kind = w.water.berry_kind
        bad = kind != w.water.good_kind
        if w.cfg.more_berries:      # C looks like A here, and D like B
            bad, kind = ~w.good_now[kind], kind % 2
        if w.cfg.cold_places:
            bad ^= ~w._warm_at(w.water.berry_pos)
        berry = 2 + kind + 2 * bad
        d["sweet"].append(np.concatenate([w.water.is_sugar, berry]).astype(np.uint8))
        if (len(self.counts) - 1) % self.FIELD_EVERY == 0:
            chem = w.water.chem
            toxin = np.tensordot(TOXICITY, chem[:N_MOL], 1)
            products = chem[1:6].sum(0)             # everything between toxin and spent
            image = np.sqrt(np.clip(np.stack([toxin / 3, products / 3, *w.water.built / 4,
                                             w.water.warmth**2]), 0, 1))
            d["fields"].append((np.concatenate([w.water.light[None], image]) * 255)
                               .astype(np.uint8))
            d["flow"].append(_i8(w.water.flow[:, ::5, ::5] / (3 * w.cfg.flow_speed)))
        return len(self.counts) >= self.n_frames

    def export(self) -> dict:
        wiring, enzymes, body, hue, generation, hunter, active, acuity, wires, pace = zip(*self.info)
        cfg = self.w.cfg
        out = {k: pack(np.concatenate(v) if k in ("cells", "energy", "nets", "load") else np.stack(v))
               for k, v in self.data.items()}
        return out | {
            "start": self.start, "every": self.EVERY, "fieldEvery": self.FIELD_EVERY,
            "counts": self.counts, "maxFood": cfg.max_food + cfg.n_berries, "grid": cfg.grid,
            "wiring": pack(np.stack(wiring)), "enzymes": np.round(enzymes, 2).tolist(),
            "body": np.round(np.array(body, dtype=float), 2).tolist(),
            "hue": np.round(hue, 3).tolist(), "gen": generation, "hunter": hunter,
            "active": active, "acuity": np.round(np.array(acuity, dtype=float), 2).tolist(),
            "wires": wires, "pace": np.round(np.array(pace, dtype=float), 2).tolist()}
