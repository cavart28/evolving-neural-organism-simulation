"""Record short clips of a running simulation in a compact form for the HTML viewer."""
import base64
import gzip

import numpy as np

from .environment import PREDATOR, TOXIN


def pack(a: np.ndarray) -> str:
    return base64.b64encode(gzip.compress(np.ascontiguousarray(a).tobytes(), 9)).decode()


def _u16(x, top):
    return np.clip(np.asarray(x) / top * 65535, 0, 65535).astype("<u2")


def _i8(x):
    return np.clip(np.asarray(x) * 127, -127, 127).astype(np.int8)


class Clip:
    """Observes a simulation; never touches its random numbers."""
    EVERY, FIELD_EVERY = 3, 10      # steps per frame, frames per background image

    def __init__(self, sim, n_frames: int):
        self.sim, self.n_frames, self.start = sim, n_frames, sim.t
        self.first_id = None
        self.frames, self.cells, self.body, self.nets = [], [], [], []
        self.foods, self.sweet, self.preds, self.fields, self.flows = [], [], [], [], []
        self.genomes = {}

    def observe(self) -> bool:
        """Call after every simulation step. Returns True when the clip is complete."""
        s = self.sim
        if (s.t - self.start) % self.EVERY:
            return False
        size, i = s.cfg.size, np.flatnonzero(s.alive)
        for k in i:
            if int(s.id[k]) not in self.genomes:
                self.genomes[int(s.id[k])] = (len(self.genomes), s.genome[k].copy(),
                                              float(s.hue[k]), int(s.generation[k]),
                                              float(s.speed[k]))
        who = np.array([self.genomes[int(d)][0] for d in s.id[i]], dtype="<u2")
        self.frames.append(len(i))
        self.cells.append(np.stack([who, _u16(s.pos[i, 0], size), _u16(s.pos[i, 1], size),
                                    _u16(s.angle[i] % (2 * np.pi), 2 * np.pi)], 1))
        self.body.append(np.clip(s.energy[i] / s.cfg.divide_energy * 255, 0, 255).astype(np.uint8))
        self.nets.append(np.concatenate([_i8(s.sensors[i] / 3), _i8(s.hidden[i]),
                                         _i8(s.motors[i])], 1))
        food = _u16(s.env.food_pos, size)
        food[~s.env.food_alive] = 65535
        self.foods.append(food)
        self.sweet.append(s.env.is_sugar.astype(np.uint8))
        self.preds.append(np.concatenate([
            _u16(s.pred_pos, size), _u16(s.pred_angle % (2 * np.pi), 2 * np.pi)[:, None],
            (s.pred_full > 0).astype("<u2")[:, None]], 1))
        if (len(self.frames) - 1) % self.FIELD_EVERY == 0:
            chem = np.sqrt(np.clip(s.env.chem[[TOXIN, PREDATOR]] / 3, 0, 1))
            self.fields.append((np.concatenate([s.env.light[None], chem]) * 255).astype(np.uint8))
            self.flows.append(_i8(s.env.flow[:, ::5, ::5] / (3 * s.cfg.flow_speed)))
        return len(self.frames) >= self.n_frames

    def export(self) -> dict:
        info = list(self.genomes.values())
        genomes = np.clip(np.stack([g[1] for g in info]) / 4 * 127, -127, 127).astype(np.int8)
        return {
            "start": self.start, "every": self.EVERY, "fieldEvery": self.FIELD_EVERY,
            "counts": self.frames, "nPred": self.sim.cfg.n_predators,
            "maxFood": self.sim.cfg.max_food, "grid": self.sim.cfg.grid,
            "hue": [round(g[2], 3) for g in info], "gen": [g[3] for g in info],
            "speed": [round(g[4], 2) for g in info],
            "cells": pack(np.concatenate(self.cells)), "energy": pack(np.concatenate(self.body)),
            "nets": pack(np.concatenate(self.nets)), "genomes": pack(genomes),
            "food": pack(np.stack(self.foods)), "sweet": pack(np.stack(self.sweet)),
            "preds": pack(np.stack(self.preds)),
            "fields": pack(np.stack(self.fields)), "flow": pack(np.stack(self.flows)),
        }
