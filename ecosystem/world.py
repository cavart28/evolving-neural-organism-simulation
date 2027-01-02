"""Grazers and hunters living, fighting, digesting and dividing.

Slots 0..max_grazers-1 hold grazers, the rest hold hunters. Both use the same kind of
genome. As before there is no fitness score, only survival and division.
"""
from collections import Counter
from dataclasses import replace

import numpy as np

from .chemistry import N_MOL, RELEASED, TOXICITY, metabolise
from .config import EcoConfig
from .genome import (ARMOUR, LEARNING, MIXING, N_IN, N_OUT, PAIN, PHANTOMS, SENSORS, SPIKE, Genomes,
                     empty, mix, mutate, random_genomes, think)
from .water import BERRY_A, BERRY_B, FOOD, GRAZER, GRAZER_CALL, HUNTER, HUNTER_CALL, SHELL, SUGAR, Water


def coat_kinds(cfg) -> list:
    """Names of the kinds of prey: coat a, b, .., harmless (0) or toxic (1)."""
    return [chr(97 + coat) + toxic for coat in range(cfg.n_coats) for toxic in "01"]


CAUSES = ["starved", "poisoned", "burned", "eaten", "speared", "frozen"]
STARVED, POISONED, BURNED, EATEN, SPEARED, FROZEN = range(6)
SPECIES = ["grazer", "hunter"]
ABILITIES = ["nothing", "memory", "learning", "hearing calls", "calling", "building", "pain", "mixing",
             "perfect knowledge"]
NATURAL = ABILITIES[:-1]       # the last one exists only as a test
N_SMELLS = 15                   # food .. shell, in the order of World._sense
CALLS = [k for k, name in enumerate(SENSORS) if "call" in name]


def _senses(*starts) -> list:
    return [k for k, name in enumerate(SENSORS) if name.startswith(starts)]


# The smells that come in puffs, in the order of _sense: not light, touch of structures, or calls
SCENTS = [0, 1, 2, 3, 4, 5, 12, 13, 14]
# Senses that fall silent in cells with the handicap gene
SENSE_GROUPS = {
    "hearing calls": CALLS,
    "all senses": list(range(N_IN)),
    "food senses": _senses("food", "sugar", "digestible", "berry", "learnt", "shell"),
    "danger senses": _senses("rival scent", "rival left", "rival change", "vibration", "toxin",
                             "light", "warmth", "pain"),
    "company senses": _senses("own kind", "own structure", "rival structure", "rival call"),
}
ABILITIES += [name for name in SENSE_GROUPS if name not in ABILITIES]


# Senses that show the way at once, without memory
SIDE_SENSES = [k for k, name in enumerate(SENSORS) if name.endswith(("left-right", "change"))]


def nearest(a: np.ndarray, b: np.ndarray, size: float, block: int = 256):
    """For each position in a the number of the nearest one in b, and the other way round, on a wrapped square.
    Works through a in blocks that fit the processor's cache, and needs no slow remainders or roots."""
    for_a, for_b, least = np.empty(len(a), int), np.zeros(len(b), int), np.full(len(b), np.inf, a.dtype)
    for start in range(0, len(a), block):
        part, far = a[start:start + block], 0
        for axis in (0, 1):
            d = np.abs(part[:, axis, None] - b[:, axis])
            np.minimum(d, size - d, out=d)
            far = np.multiply(d, d, out=d) + far
        for_a[start:start + block] = far.argmin(1)
        row = far.argmin(0)
        here = far[row, np.arange(len(b))]
        closer = here < least
        for_b[closer], least[closer] = start + row[closer], here[closer]
    return for_a, for_b


class World:
    def __init__(self, cfg: EcoConfig, seed: int, founders=None, reproduce: bool = True,
                 blocked=((), ()), handicap: str = "nothing"):
        """founders: optional [grazer genomes, hunter genomes].
        blocked: sensor numbers forced to zero, for each species.
        handicap: the ability that cells with the handicap gene lack."""
        if handicap not in ABILITIES:
            raise ValueError(handicap)
        self.lacking = handicap
        self.cfg, self.rng = cfg, np.random.default_rng(seed)
        self.water = Water(cfg, self.rng)
        self.reproduce, self.blocked = reproduce, [list(b) for b in blocked]
        self.t = self.next_id = 0
        self.tally = Counter()          # events since the last reset, for the log
        n = cfg.max_grazers + cfg.max_hunters
        self.is_hunter = np.arange(n) >= cfg.max_grazers
        self.ranges = [np.arange(cfg.max_grazers), np.arange(cfg.max_grazers, n)]
        self.genes = empty(n, cfg)
        self.alive = np.zeros(n, bool)
        self.id = np.zeros(n, np.int64)
        self.pos = np.zeros((n, 2), np.float32)
        self.found = None
        self.angle = np.zeros(n, np.float32)
        self.energy = np.zeros(n, np.float32)
        self.pain = np.zeros(n, np.float32)
        self.age = np.zeros(n, np.int64)
        self.generation = np.zeros(n, np.int64)
        self.kills = np.zeros(n, np.int64)
        self.stir = np.zeros(n, np.float32)             # how strongly it swam in the last step, 0..1
        self.gut = np.zeros(n, np.float32)              # energy that a hunter has eaten but not yet digested
        self.load = np.zeros(n, np.float32)             # building material carried
        self.hidden = np.zeros((n, cfg.max_neurons), np.float32)
        self.learned = np.zeros((n, max(2, cfg.n_coats)), np.float32)   # -1..1: experience with each berry, or coat of prey
        self.value = np.zeros((n, N_SMELLS), np.float32)    # -1..1: what each smell stands for
        self.smelled = np.zeros((n, N_SMELLS), np.float32)  # smells of this step and, slowly
        self.usual = np.zeros((n, N_SMELLS), np.float32)    # following, those the cell is used to
        self.sensors = np.zeros((n, N_IN), np.float32)
        self.motors = np.zeros((n, N_OUT), np.float32)
        self.lull = np.zeros(n, bool)                   # smells nothing at the moment
        self.last_puff = np.zeros((n, 2 * (len(SCENTS) + cfg.n_coats)), np.float32)    # what is left of the last scent
        self.before = np.zeros((n, 2), np.float32)      # last food and rival scent levels
        self.bad_coat = int(self.rng.integers(2)) if cfg.poison else -1     # the poisonous coat
        self.divide_at = np.where(self.is_hunter, cfg.hunter_divide_energy, cfg.divide_energy)
        for s, count in enumerate((cfg.start_grazers, cfg.start_hunters)):
            g = founders[s] if founders else random_genomes(self.rng, count, cfg, bool(s))
            self._found(s, g)

    # ---- birth and death ------------------------------------------------------
    def _place(self, slots, genes, pos, energy, generation):
        n = len(slots)
        self._drop_load(slots)          # when a newborn pushes out another cell
        self.genes[slots] = genes
        self.alive[slots] = True
        self.id[slots] = np.arange(self.next_id, self.next_id + n)
        self.next_id += n
        self.pos[slots], self.energy[slots] = pos % self.cfg.size, energy
        self.generation[slots] = generation
        self.angle[slots] = self.rng.uniform(-np.pi, np.pi, n)
        for a in (self.age, self.kills, self.hidden, self.motors, self.pain, self.before,
                  self.learned, self.stir, self.value, self.smelled, self.usual, self.gut, self.last_puff):
            a[slots] = 0
        if self.cfg.inborn_taste_sd:
            self.learned[slots] = self._inborn(slots)

    def _inborn(self, slots) -> np.ndarray:
        """What hunters think of each coat at birth. Nothing for grazers, who learn about berries here."""
        return self.genes.taste[slots, :self.learned.shape[1]] * self.is_hunter[slots, None]

    def _drop_load(self, slots):
        flat, tile = self.water.loose.reshape(-1), self.water.tiles(self.pos[slots])
        flat += np.bincount(tile, self.load[slots], flat.size).astype(np.float32)
        self.load[slots] = 0

    def _free(self, species):
        r = self.ranges[species]
        return r[~self.alive[r]]

    def _found(self, species, genes, generation=0):
        slots = self._free(species)[:len(genes)]
        energy = self.cfg.hunter_start_energy if species else self.cfg.start_energy
        self._place(slots, genes[np.arange(len(slots))],
                    self.rng.uniform(0, self.cfg.size, (len(slots), 2)), energy, generation)

    def _guard_against_extinction(self):
        for s, minimum in enumerate((self.cfg.min_grazers, self.cfg.min_hunters)):
            live = self.ranges[s][self.alive[self.ranges[s]]]
            missing = minimum - len(live)
            if missing <= 0:
                continue
            self.tally[f"{SPECIES[s]}_rescued"] += missing
            strangers = missing             # an extinct species starts again from random cells
            if len(live):
                strangers = self.rng.binomial(missing, self.cfg.immigrants)
            if strangers < missing:
                p = self.rng.choice(live, missing - strangers)
                self._found(s, mutate(self.rng, self.genes[p], self.cfg), self.generation[p] + 1)
            if strangers:
                self._found(s, random_genomes(self.rng, strangers, self.cfg, bool(s)))

    def _conceive(self, parents, species) -> Genomes:
        """Genes of the children, before mutation. Some mix theirs with the nearest neighbour's."""
        genes, cfg = self.genes[parents], self.cfg
        if not cfg.mixing:
            return genes
        keen = ((self.rng.random(len(parents)) < genes.body[:, MIXING])
                & ~self._lack(parents, "mixing"))
        others = species[self.alive[species]]
        if not keen.any() or len(others) < 2:
            return genes
        k = np.flatnonzero(keen)
        gap = (self.pos[others][None] - self.pos[parents[k]][:, None] + cfg.size / 2) % cfg.size
        dist = np.hypot(*(gap - cfg.size / 2).transpose(2, 0, 1))
        dist[others[None] == parents[k][:, None]] = np.inf
        near = dist.argmin(1)
        close = dist[np.arange(len(k)), near] <= cfg.mate_range
        k, near = k[close], near[close]
        if len(k):
            genes[k] = mix(self.rng, genes[k], self.genes[others[near]])
            self.tally[f"{SPECIES[int(self.is_hunter[parents[0]])]}_mixed"] += len(k)
        return genes

    def _divide(self):
        for s in (0, 1):
            r = self.ranges[s]
            parents = r[self.alive[r] & (self.energy[r] >= self.divide_at[r])]
            slots = self._free(s)[:len(parents)]
            crowded = len(parents) - len(slots)
            if crowded:             # full: a newborn takes the place of a random other cell
                others = r[self.alive[r] & (self.energy[r] < self.divide_at[r])]
                pushed_out = self.rng.choice(others, min(crowded, len(others)), replace=False)
                self.tally[f"{SPECIES[s]}_displaced"] += len(pushed_out)
                slots = np.concatenate([slots, pushed_out])
            parents = parents[:len(slots)]
            if len(parents):
                self.tally[f"{SPECIES[s]}_births"] += len(parents)
                self.energy[parents] /= 2
                self.gut[parents] /= 2
                self._place(slots, mutate(self.rng, self._conceive(parents, r), self.cfg),
                            self.pos[parents] + self.rng.normal(0, 1, (len(parents), 2)),
                            self.energy[parents], self.generation[parents] + 1)
                self.gut[slots] = self.gut[parents]
                if self.cfg.keep_experience:
                    for a in (self.learned, self.hidden, self.before, self.value, self.usual):
                        a[slots] = a[parents]
                    self.hidden[slots] *= self.genes.active[slots]

    def _kill(self, slots, cause):
        if not len(slots):
            return
        self.alive[slots] = False
        self._drop_load(slots)
        for s in (0, 1):
            n = int((self.is_hunter[slots] == s).sum())
            self.tally[f"{SPECIES[s]}_{CAUSES[cause]}"] += n
        self.tally["grazer_lifespan"] += int(self.age[slots][~self.is_hunter[slots]].sum())
        if cause != EATEN:
            self.water.leave_remains(self.pos[slots])

    def _lack(self, i, ability: str) -> np.ndarray:
        """Which of the cells i lack this ability."""
        return self.genes.handicap[i] & (self.lacking == ability)

    # ---- senses -----------------------------------------------------------------
    def _rivals(self):
        """Gaps from each living grazer to each living hunter."""
        g, h = (r[self.alive[r]] for r in self.ranges)
        size = self.cfg.size
        gap = (self.pos[h][None] - self.pos[g][:, None] + size / 2) % size - size / 2
        return g, h, gap, np.hypot(gap[..., 0], gap[..., 1])

    def _closest(self):
        """The living grazers and hunters, and for each side: (who, its nearest rival, gap to it, distance)."""
        if self.found is None:
            g, h = (r[self.alive[r]] for r in self.ranges)
            sides = ()
            if len(g) and len(h):
                size = self.cfg.size
                near_g, near_h = nearest(self.pos[g], self.pos[h], size)
                for me, other, near in ((g, h, near_g), (h, g, near_h)):
                    # the gap is always taken from grazer to hunter, so that rounding is the same for both
                    a, b = (me, other[near]) if me is g else (other[near], me)
                    gap = (self.pos[b] - self.pos[a] + size / 2) % size - size / 2
                    sides += ((me, other[near], gap if me is g else -gap, np.hypot(gap[:, 0], gap[:, 1])),)
            self.found = g, h, sides
        return self.found

    def _feel_vibration(self):
        """Direction and closeness of the nearest rival, in the cell's own frame. If stillness
        hides, it is the rival that is felt most strongly, by closeness and swimming."""
        out = np.zeros((len(self.alive), 2), np.float32)
        if not self.cfg.stillness_hides:
            for me, _, v, dist in self._closest()[2]:
                bearing = np.arctan2(v[:, 1], v[:, 0]) - self.angle[me]
                close = 3 * np.exp(-dist / self.cfg.vibration_range)
                out[me] = np.stack([close * np.sin(bearing), close * np.cos(bearing)], 1)
            return out
        g, h, gap, dist = self._rivals()
        if len(g) and len(h):
            felt = 3 * np.exp(-dist / self.cfg.vibration_range)
            for me, other, sign, axis in ((g, h, 1, 0), (h, g, -1, 1)):
                strength = (felt if axis == 0 else felt.T) * self.stir[other]       # [me, other]
                k = np.arange(len(me))
                near = strength.argmax(1)
                v = sign * gap[(k, near) if axis == 0 else (near, k)]
                bearing = np.arctan2(v[:, 1], v[:, 0]) - self.angle[me]
                close = strength[k, near]
                out[me] = np.stack([close * np.sin(bearing), close * np.cos(bearing)], 1)
        return out

    def _sense(self, i):
        water, n = self.water, len(i)
        self.found = None               # what _closest finds, kept as long as nobody moves
        a = self.angle[i]
        reach = 1.5 * self.cfg.cell_radius
        points = np.concatenate([self.pos[i] + reach * np.stack([np.cos(a + s), np.sin(a + s)], 1)
                                 for s in (0.8, -0.8)])
        raw = water.sample(np.concatenate([water.chem, water.light[None], water.warmth[None], water.loose[None],
                                           water.built]), points)
        # Receptors for molecules are tied to the cell's own enzymes: it tastes what it can use
        taste = (self.genes.enzymes[i] * np.maximum(RELEASED, 0)).sum(2).T / 4
        molecules = raw[:N_MOL]
        hunter = self.is_hunter[i]
        rival = np.where(np.tile(hunter, 2), raw[GRAZER], raw[HUNTER])
        kin = np.where(np.tile(hunter, 2), raw[HUNTER], raw[GRAZER])
        both = np.tile(hunter, 2)
        own, other = np.where(both, raw[-1], raw[-2]), np.where(both, raw[-2], raw[-1])
        if self.cfg.n_reefs:
            reef = 4 * water.sample(water.reef[None], points)[0]
            own, other = own + ~both * reef, other + both * reef
        smell = np.stack([raw[FOOD], raw[SUGAR], TOXICITY @ molecules,
                          (molecules * np.tile(taste, 2)).sum(0), rival, kin, raw[-5],
                          raw[-3] / 4, own / 4, other / 4,
                          np.where(both, raw[HUNTER_CALL], raw[GRAZER_CALL]),
                          np.where(both, raw[GRAZER_CALL], raw[HUNTER_CALL]),
                          raw[BERRY_A], raw[BERRY_B], raw[SHELL]])
        warmth = raw[-4]
        if self.cfg.poison:             # hunters smell the coats of their prey instead of berries
            coats = water.sample(water.coats, points)
            smell[12:14] = np.where(both, coats[:2], smell[12:14])
            coats = np.log1p(8 * coats)
        smell = np.log1p(8 * smell)
        real = (smell[:, :n] + smell[:, n:]) / 2
        if self.cfg.lulls:
            smell[SCENTS], coats = self._puffs(i, smell[SCENTS], coats if self.cfg.poison else None)
        level = (smell[:, :n] + smell[:, n:]) / 2
        side = 4 * (smell[:, :n] - smell[:, n:])
        known = level, side             # what the learnt values are applied to
        if self.cfg.lulls and self.cfg.echo_for != "all":
            silent = self._silenced(level, i), self._silenced(side, i)
            if self.cfg.echo_for == "senses":
                known = silent
            else:
                level, side = silent
        now, learnt = level[[0, 4]].T, self.learned[i].T
        if self.cfg.learn_everything:
            smells, fresh = real.T, (self.age[i] == 0) & ~self.usual[i].any(1)
            self.usual[i[fresh]] = smells[fresh]
            self.smelled[i] = smells
            scent = (self.value[i].T * known[0]).sum(0), (self.value[i].T * known[1]).sum(0)
            if self.cfg.bite_learns == "taste":         # hunters steer by what they know of their prey
                coats = (coats[:, :n] + coats[:, n:]) / 2, 4 * (coats[:, :n] - coats[:, n:])
                scent = [np.where(hunter, sum(a * b for a, b in zip(learnt, x)), s)
                         for x, s in zip(coats, scent)]
        else:
            scent = [learnt[0] * x[12] + learnt[1] * x[13] for x in known]
        self.pull = self._loud(i) * np.clip(scent[1], -3, 3) if self.cfg.plastic and self.cfg.side_senses else None
        self.bite = self._learnt_bite(i, scent[0]) if self.cfg.plastic and self.cfg.bite_learns != "no" else None
        change = 10 * (now - self.before[i]) * (self.age[i] > 0)[:, None]
        self.before[i] = now
        spin = 40 * water.sample(water.spin[None], self.pos[i])[0]
        feel = self._feel_vibration()[i]
        s = np.stack([level[0], side[0], change[:, 0], level[1], side[1], level[2], side[2],
                      level[3], side[3], level[4], side[4], change[:, 1], level[5], side[5],
                      level[6], side[6], feel[:, 0], feel[:, 1], spin,
                      self.energy[i] / self.divide_at[i], self.pain[i],
                      level[7], side[7], level[8], side[8], level[9], side[9],
                      2 * self.load[i] / self.cfg.carry_max,
                      level[10], side[10], level[11],
                      level[12], side[12], level[13], side[13],
                      *scent,
                      2 * (warmth[:n] + warmth[n:]) / 2, 8 * (warmth[:n] - warmth[n:]),
                      level[14], side[14], water.shell_feel(self.pos[i]),
                      *np.zeros((len(PHANTOMS), n))], 1)
        s = np.clip(s, -3, 3).astype(np.float32)
        s[:, PHANTOMS] = self.rng.normal(0, 1, (n, len(PHANTOMS)))
        if self.cfg.evolving_senses:
            acuity = self.genes.acuity[i]
            noise = self.rng.normal(0, self.cfg.sense_noise, s.shape).astype(np.float32)
            s = (acuity > 0) * (s + (1 - acuity) * noise)
        if not self.cfg.side_senses:
            s[:, SIDE_SENSES] = 0
        for species in (0, 1):
            if self.blocked[species]:
                rows = np.flatnonzero(hunter == species)
                s[np.ix_(rows, self.blocked[species])] = 0
        if self.lacking in SENSE_GROUPS:
            rows = np.flatnonzero(self.genes.handicap[i])
            s[np.ix_(rows, SENSE_GROUPS[self.lacking])] = 0
        self.sensors[i] = s
        return s

    def _puffs(self, i, smell, coats) -> tuple:
        """What cells smell [scents, 2 i], given what is there: in a lull only what they keep of the last puff."""
        cfg, n = self.cfg, len(i)
        ends = 1 / cfg.lull_steps
        begins = ends * cfg.lulls / (1 - cfg.lulls)         # so that lulls take up their share of the time
        self.lull[i] ^= self.rng.random(n) < np.where(self.lull[i], ends, begins)
        there = smell if coats is None else np.concatenate([smell, coats])
        now = np.concatenate([there[:, :n], there[:, n:]]).T            # [cells, both sides of each scent]
        echo = self.genes.echo[i, None] if cfg.echo_works else 0
        past = echo * self.last_puff[i, :now.shape[1]]
        self.last_puff[i, :now.shape[1]] = np.where(self.lull[i, None], past, now)
        if cfg.echo_of != "all":
            past = self._part(past, cfg.echo_of)
        now = np.where(self.lull[i, None], past, now)
        now = np.concatenate(np.split(now.T, 2), 1)
        return now[:len(smell)], now[len(smell):]

    def _suits(self, diet, kind: int):
        """How many times as much a good berry of this kind feeds cells with such a gut."""
        if not self.cfg.diet_sd:
            return 1
        return (2 * (1 - diet if kind else diet)) ** self.cfg.diet_power

    def _silenced(self, smell, i) -> np.ndarray:
        """What cells smell [all, i], without what they keep of the last puff."""
        smell = smell.copy()
        smell[SCENTS] *= ~self.lull[i]
        return smell

    @staticmethod
    def _part(past, what: str) -> np.ndarray:
        """Some of what is left of a puff [cells, both sides of each scent]."""
        left, right = np.split(past, 2, 1)
        if what in ("levels", "sides"):
            level = (left + right) / 2
            parts = (level, level) if what == "levels" else (left - level, right - level)
        else:
            berry = np.isin(np.arange(left.shape[1]), [SCENTS.index(12), SCENTS.index(13)])     # the coats come after the scents
            kept = {"berries": berry, "others": ~berry}[what]
            parts = left * kept, right * kept
        return np.concatenate(parts, 1)

    def _loud(self, i):
        """What a learnt value of 1 adds to a motor."""
        return self.cfg.plastic * self.genes.trust[i] if self.cfg.trust_sd and self.cfg.trust_works else self.cfg.plastic

    def _learnt_bite(self, i, level) -> np.ndarray:
        """What learning adds to the strike motor of hunters: they hold back from what made them sick."""
        value = np.zeros(len(self.alive), np.float32)
        if self.cfg.bite_learns == "smell":
            value[i] = level
        else:
            for h, prey, _, dist in self._closest()[2][1:]:
                value[h] = (dist < self._reach(h)) * self.learned[h, self.genes.coat[prey]]
        return self._loud(i) * np.clip(value[i], -3, 3) * self.is_hunter[i]

    # ---- building -----------------------------------------------------------------
    def _structure_at(self, pos, own: bool, slots=slice(None)):
        """Density of the own (or the rival) species' structure at each position."""
        mud, web = self.water.sample(self.water.built, pos)
        return np.where(self.is_hunter[slots] == own, web, mud)

    def _kin_share(self, slots):
        """How far the own species' structure at each cell belongs to its family (0..1)."""
        if not self.cfg.family_nests:
            return np.ones(len(slots), np.float32)
        tile, share = self.water.tiles(self.pos[slots]), np.zeros(len(slots), np.float32)
        for s in (0, 1):
            k = np.flatnonzero(self.is_hunter[slots] == s)
            share[k] = self.water.kinship(s, tile[k], self.genes.hue[slots[k]])
        return share

    def _build(self, i):
        """The build motor: positive deposits carried material just ahead of the cell,
        negative picks up loose material underneath and tears down rival structure ahead."""
        cfg, water, signal = self.cfg, self.water, self.motors[i, 3]
        works = (np.abs(signal) > cfg.work_threshold) & ~self._lack(i, "building")
        effort = np.where(works, signal, 0)
        a = self.angle[i]
        ahead = water.tiles(self.pos[i] + 1.5 * np.stack([np.cos(a), np.sin(a)], 1))
        here = water.tiles(self.pos[i])
        put = np.minimum(np.maximum(effort, 0) * cfg.work_rate, self.load[i])
        room = cfg.carry_max - self.load[i]
        want = np.minimum(np.maximum(-effort, 0) * cfg.work_rate, room)
        got = water.remove(water.loose, here, want * 0.5)
        for s in (0, 1):
            k = np.flatnonzero(self.is_hunter[i] == s)
            torn = water.remove(water.built[1 - s], ahead[k], want[k] * 0.5)
            self.tally[f"{SPECIES[s]}_torn"] += float(torn.sum())
            got[k] += torn
            water.add(s, ahead[k], put[k], self.id[i[k]], self.genes.hue[i[k]])
            self.tally[f"{SPECIES[s]}_built"] += float(put[k].sum())
        self.load[i] += got - put
        return cfg.work_cost * (got + put)

    # ---- fighting -----------------------------------------------------------------
    def _reach(self, slots) -> np.ndarray:
        """How far away a bite still hits."""
        return self.cfg.reach + self.cfg.spike_reach * self.genes.body[slots, SPIKE]

    def _fight(self):
        """Both species can strike the nearest rival in front of them, within spike reach.
        Hunters feed on what they tear out. For grazers a spike is only a weapon."""
        cfg = self.cfg
        self.found = None               # they have moved since they last looked
        g, h, sides = self._closest()
        wound = np.zeros(len(self.alive), np.float32)
        cover = (self._structure_at(self.pos, own=True) * cfg.shelter * cfg.structure_effect
                 * self._kin_share(np.arange(len(self.alive)))
                 + cfg.reef_shelter * self.water.sample(self.water.reef[None], self.pos)[0])
        gain = np.zeros(len(self.alive), np.float32)
        killer = np.full(len(self.alive), -1)
        if not sides:
            return wound, gain, killer
        for me, target, v, d in sides:
            facing = (v * np.stack([np.cos(self.angle[me]), np.sin(self.angle[me])], 1)).sum(1)
            spike = self.genes.body[me, SPIKE]
            aim = np.clip(facing / np.maximum(d, 1e-6), 0, 1)
            hit = (d < self._reach(me)) & (aim > 0.3)
            hunger = np.maximum(1 - self.gut[me] / cfg.gut, 0) if cfg.gut else 1
            force = (cfg.bite_power * aim**cfg.strike_aim * np.maximum(self.motors[me, 2], 0) * spike * hunger
                     * (1 - 0.8 * self.genes.body[target, ARMOUR]) / (1 + cover[target])) * hit
            wound += np.bincount(target, force, len(wound)).astype(np.float32)
            killer[target[force > 0]] = me[force > 0]
        hunters, victims, bites = me, target, force         # the second side
        # Nobody can take more than the victim has
        scale = np.minimum(1, self.energy[victims] / np.maximum(wound[victims], 1e-6))
        gain[hunters] = cfg.digest * bites * scale
        if cfg.poison:                  # a negative gain: what was torn out made the hunter sick
            bad = (self.genes.toxic[victims] > 0 if cfg.makes_poison
                   else self.genes.coat[victims] == self.bad_coat)
            against = np.maximum(self.genes.toxic[victims] - 1, 0)          # the antidote that this bite needs
            safe = self.genes.antidote[hunters, against] * cfg.antidote_works
            worth = np.where(bad, safe * cfg.digest - (1 - safe) * cfg.poison, cfg.digest)
            gain[hunters] = worth * bites * scale
            poisonous, bad = bad, worth < 0         # with enough antidote poisonous prey tastes good
            self._remember_taste(hunters, self.genes.coat[victims], bites * scale, bad)
            self.tally["bites"] += float((bites * scale).sum())
            self.tally["bad_bites"] += float((bites * scale)[poisonous].sum())
            if cfg.makes_poison:        # who is bitten: coat a, b, .., harmless (0) or toxic (1)
                kind = 2 * self.genes.coat + (self.genes.toxic > 0)
                here = np.bincount(kind[g], minlength=2 * cfg.n_coats)
                torn = np.bincount(kind[victims], bites * scale, 2 * cfg.n_coats)
                for k, name in enumerate(coat_kinds(cfg)):
                    self.tally["time_" + name] += int(here[k])
                    self.tally["torn_" + name] += float(torn[k])
        return wound, gain, killer

    def _sensitivity(self, i) -> np.ndarray:
        return self.genes.body[i, PAIN] * self.cfg.pain * ~self._lack(i, "pain")

    def _feel(self, i, harm):
        """Pain rises at once with harm, more steeply for small harm, and fades slowly."""
        felt = self._sensitivity(i) * harm / (harm + self.cfg.pain_half)
        self.pain[i] = np.maximum(self.cfg.pain_decay * self.pain[i], felt)

    def _learn(self, i, berries, wholesome=None):
        """Remember how each kind of berry turned out: +1 for good, and for bad minus the
        sensitivity to pain. A cell that feels no pain cannot learn what is bad for it."""
        rate = self.genes.body[i, LEARNING] * self.cfg.learning * ~self._lack(i, "learning")
        for kind in (0, 1):
            if wholesome is None:
                good = np.full(len(i), kind == self.water.good_kind, np.float32)
            else:
                good = (wholesome[:, kind] / np.maximum(berries[:, kind], 1)).astype(np.float32)
            outcome = good - (1 - good) * self._sensitivity(i)
            step = rate * (berries[:, kind] > 0)
            self.learned[i, kind] += step * (outcome - self.learned[i, kind])
            if self.lacking == "perfect knowledge":     # test: half the cells are born knowing
                knows = i[~self.genes.handicap[i]]
                self.learned[knows, kind] = 1 if kind == self.water.good_kind else -1

    def _associate(self, i, eaten, hurt):
        """Learning about everything: smells that stand out while the cell feeds or gets hurt take
        over the value of what happened. All of them together predict it, and only the error of
        that prediction teaches (the rule of Rescorla and Wagner), so what is always there, or
        already explained by another smell, gains little."""
        cfg = self.cfg
        rate = self.genes.body[i, LEARNING] * cfg.learning * ~self._lack(i, "learning")
        outcome = eaten / (eaten + cfg.pleasure_half) - hurt
        noticed = np.maximum(self.smelled[i] - self.usual[i], 0)
        self.usual[i] += cfg.habituation * (self.smelled[i] - self.usual[i])
        error = outcome - (noticed * self.value[i]).sum(1)
        step = rate * error * (np.abs(outcome) > 0.05) / ((noticed**2).sum(1) + 0.1)
        self.value[i] = np.clip(self.value[i] + step[:, None] * noticed, -1, 1)

    def _remember_taste(self, hunters, coat, torn, bad):
        """A hunter remembers how prey of each coat turned out: +1 for food, minus its sensitivity to pain for
        poison. What made it sick is clear to it, unlike in _associate: animals blame the last thing they ate."""
        self.learned[hunters] *= 1 - self.cfg.taste_fades
        if self.cfg.inborn_taste_sd:
            self.learned[hunters] += self.cfg.taste_fades * self._inborn(hunters)
        rate = self.genes.body[hunters, LEARNING] * (torn > 0.1) * self.cfg.learning * ~self._lack(hunters, "learning")
        outcome = np.where(bad, -self._sensitivity(hunters), 1)
        self.learned[hunters, coat] += rate * (outcome - self.learned[hunters, coat])

    # ---- one tick --------------------------------------------------------------------
    def step(self):
        cfg, water = self.cfg, self.water
        if self.reproduce:
            self._guard_against_extinction()
        g, h = (r[self.alive[r]] for r in self.ranges)
        water.step(self.t, (self.pos[g], self.pos[h]))
        if cfg.poison:
            water.spread_coats(self.pos[g], self.genes.coat[g])
            if self.rng.random() < 1 / cfg.poison_swap:
                self.bad_coat = 1 - self.bad_coat
        i = np.flatnonzero(self.alive)
        self.t += 1
        if not len(i):
            return
        genes, hunter = self.genes[i], self.is_hunter[i]
        forgetful = self._lack(i, "memory")
        self.hidden[i[forgetful]], genes.pace[forgetful] = 0, 1
        if not self.cfg.linger_works:
            genes = replace(genes, linger=np.zeros_like(genes.linger))
        self.hidden[i], self.motors[i] = think(genes, self._sense(i), self.hidden[i], self.pull, self.bite)
        thrust, strike = np.maximum(self.motors[i, 0], 0), np.maximum(self.motors[i, 2], 0)
        speed, spike, armour = genes.body.T[:3]
        spin = water.sample(water.spin[None], self.pos[i])[0]
        self.angle[i] += (cfg.max_turn * self.motors[i, 1] + spin / 2
                          + self.rng.normal(0, cfg.turn_noise, len(i)))
        a = self.angle[i]
        push = cfg.max_speed * np.where(hunter, cfg.hunter_speed, 1) * thrust * speed / (1 + 0.4 * armour + 0.1 * spike)
        self.stir[i] = thrust
        push /= 1 + cfg.load_drag * self.load[i]
        family = self._kin_share(i)
        foreign = (cfg.hinder * self._structure_at(self.pos[i], False, i)
                   + cfg.stranger_hinder * (1 - family) * self._structure_at(self.pos[i], True, i))
        push /= 1 + cfg.structure_effect * foreign
        reef = water.sample(water.reef[None], self.pos[i])[0]
        push /= 1 + cfg.reef_hinder * hunter * reef
        self.tally["in_reef"] += float((reef[~hunter] > 0.5).sum())
        self.pos[i] = (self.pos[i] + push[:, None] * np.stack([np.cos(a), np.sin(a)], 1)
                       + water.drift(self.pos[i])) % cfg.size
        work = self._build(i)
        call = np.maximum(self.motors[i, 4], 0) * cfg.signals * ~self._lack(i, "calling")
        for s in (0, 1):
            k = hunter == s
            water.call(s, self.pos[i[k]], call[k])
            self.tally[f"{SPECIES[s]}_call"] += float(call[k].sum())
            self.tally[f"{SPECIES[s]}_time"] += int(k.sum())

        # Costs of living
        base = np.where(hunter, cfg.hunter_base_cost, cfg.base_cost)
        upkeep = (base * (1 + self.age[i] / cfg.old_age) + cfg.move_cost * (thrust * speed)**2
                  + cfg.neuron_cost * genes.size + cfg.spike_cost * spike
                  + cfg.armour_cost * armour + cfg.strike_cost * strike * spike
                  + work + cfg.call_cost * call
                  + cfg.evolving_senses * cfg.sense_cost * genes.acuity.sum(1)
                  + cfg.evolving_wiring * cfg.wire_cost * genes.wires
                  + cfg.enzyme_cost * genes.enzymes.sum((1, 2)))
        if cfg.makes_poison:
            upkeep += cfg.poison_cost * (genes.toxic > 0)
        if cfg.antidote_sd:
            upkeep += cfg.antidote_cost * genes.antidote.sum(1) * hunter

        # Feeding (grazers) and chemistry (everyone)
        eaters = np.flatnonzero(~hunter)
        food, sick = np.zeros((2, len(i)), np.float32)
        if len(eaters):
            particles, sugars = water.eat(self.pos[i[eaters]], cfg.cell_radius + 0.4)
            food[eaters] = particles * cfg.food_energy + sugars * cfg.sugar_energy
            picked, wholesome = np.zeros((2, len(i), 2))
            picked[eaters] = water.eat_berries(self.pos[i[eaters]], cfg.cell_radius + 0.4)
            wholesome[eaters] = water.wholesome
            self._learn(i, picked, wholesome)
            good, bad = wholesome.sum(1), (picked - wholesome).sum(1)
            food += sum(wholesome[:, kind] * cfg.berry_energy * self._suits(genes.diet, kind) for kind in (0, 1))
            sick += bad * cfg.berry_harm
            if cfg.n_shells:
                effort = strike[eaters]
                inside, at = water.hammer(self.pos[i[eaters]], effort)
                food[eaters] += inside
                upkeep[eaters] += cfg.hammer_cost * effort * at
                self.tally["shells"] += int((inside > 0).sum())
                self.tally["shell_energy"] += float(inside.sum())
            self.tally["good_berries"] += int(good.sum())
            self.tally["bad_berries"] += int(bad.sum())
            self.tally["food_energy"] += float(particles.sum() * cfg.food_energy)
            self.tally["sugar_energy"] += float(sugars.sum() * cfg.sugar_energy)
        tile, outside, share = water.take_in(self.pos[i])
        left, released = metabolise(outside, genes.enzymes)
        released = share * released * np.where(hunter, cfg.hunter_chemistry, cfg.grazer_chemistry)
        water.give_back(tile, share[:, None] * (left - outside))
        self.tally["chem_energy"] += float(released[~hunter].sum())
        toxin = left @ TOXICITY                     # what the enzymes could not deal with
        poison = cfg.toxin_damage * toxin**2 / (toxin**2 + cfg.toxin_half**2) + sick
        light = water.sample(water.light[None], self.pos[i])[0]
        burn = cfg.burn_damage * np.maximum(light - cfg.burn_from, 0) / (1 - cfg.burn_from)

        cold = np.maximum(cfg.cold_from - water.sample(water.warmth[None], self.pos[i])[0], 0)
        nest = self._structure_at(self.pos[i], True, i) * family * cfg.structure_effect
        chill = cfg.cold_drain * cold / cfg.cold_from / (1 + cfg.shelter * nest)

        wound, meat, killer = self._fight()
        self.tally["meal"] += float(meat.sum())
        poison = poison - np.minimum(meat[i], 0)
        meat = np.maximum(meat, 0)
        if cfg.gut:                     # taste and learning go by the bite, growth by what is digested
            self.gut += meat
            digested = np.minimum(self.gut, cfg.gut_flow)
            self.gut -= digested
        else:
            digested = meat
        self.energy[i] += food + released + digested[i] - upkeep - poison - burn - chill - wound[i]
        if not self.reproduce:
            self.energy[i] = np.minimum(self.energy[i], self.divide_at[i])
        harm, ache = poison + burn + chill + wound[i], cfg.pain_decay * self.pain[i]
        self._feel(i, harm)
        if cfg.learn_everything:        # lingering pain is no news, only new pain teaches
            self._associate(i, food + meat[i], np.maximum(self.pain[i] - ache, 0))
        self.age[i] += 1
        self.tally["grazer_steps"] += int((~hunter).sum())
        dead = self.energy[i] <= 0
        worst = np.argmax([upkeep, poison, burn, wound[i], chill], 0)
        for cause, column in ((STARVED, 0), (POISONED, 1), (BURNED, 2), (FROZEN, 4)):
            self._kill(i[dead & (worst == column)], cause)
        slain = i[dead & (worst == 3)]
        self._kill(slain[~self.is_hunter[slain]], EATEN)
        self._kill(slain[self.is_hunter[slain]], SPEARED)
        eaten_by = killer[slain[~self.is_hunter[slain]]]
        self.energy += cfg.corpse_energy * np.bincount(eaten_by[eaten_by >= 0],
                                                       minlength=len(self.energy))
        self.kills += np.bincount(killer[slain][killer[slain] >= 0], minlength=len(self.kills))
        if self.reproduce:
            self._divide()

    def summary(self) -> dict:
        """State of both species and events since the last call."""
        t, row = self.tally, {"step": self.t}
        for s, r in enumerate(self.ranges):
            live, name = r[self.alive[r]], SPECIES[s]
            g = self.genes[live]
            row[f"{name}s"] = len(live)
            row[f"{name}_generation"] = self.generation[live].mean() if len(live) else 0
            row[f"{name}_neurons"] = g.size.mean() if len(live) else 0
            row[f"{name}_wires"] = g.wires.mean() if len(live) else 0
            row[f"{name}_pace"] = g.pace[g.active].mean() if len(live) else 0
            row[f"{name}_rewiring"] = self.cfg.wire_change * np.exp(np.log(g.care).mean()) if len(live) else 0
            row[f"{name}_senses"] = (g.acuity > 0).sum(1).mean() if len(live) else 0
            row[f"{name}_echo"] = g.echo.mean() if len(live) else 0
            row[f"{name}_linger"] = g.linger[g.active].mean() if len(live) else 0
            for part, such in {"A": g.diet > 0.75, "B": g.diet < 0.25}.items():
                row[f"{name}_eats_{part}"] = such.mean() if len(live) else 0
            gated = g.active & (g.gate >= 0)
            row[f"{name}_gates"] = gated.sum(1).mean() if len(live) else 0
            row[f"{name}_held"] = g.linger[gated].mean() if gated.any() else 0      # how well gated neurons remember
            row[f"{name}_trust"] = np.exp(np.log(g.trust).mean()) if len(live) else 0
            for k, trait in enumerate(("speed", "spike", "armour", "learning", "pain", "mixing")):
                row[f"{name}_{trait}"] = g.body[:, k].mean() if len(live) else 0
            pure = np.zeros((len(live), N_MOL), np.float32)
            pure[:, 7] = 1
            left, energy = metabolise(pure, g.enzymes)
            row[f"{name}_toxin_left"] = (left @ TOXICITY).mean() if len(live) else 1
            row[f"{name}_toxin_energy"] = energy.mean() if len(live) else 0
            for cause in CAUSES:
                row[f"{name}_{cause}"] = t[f"{name}_{cause}"]
            built, solid = self.water.built[s], self.water.built[s] >= 0.3
            row[f"{name}_structure"] = built.sum()
            row[f"{name}_deposits"] = t[f"{name}_built"]
            row[f"{name}_torn"] = t[f"{name}_torn"]
            row[f"{name}_shared"] = self.water.shared[s][solid].mean() if solid.any() else 0
            inside = self._structure_at(self.pos[live], True, live) >= 0.3
            row[f"{name}_inside"] = inside.mean() if len(live) else 0
            home = inside & (self._kin_share(live) > 0.5)
            row[f"{name}_at_home"] = home.mean() if len(live) else 0
            row[f"{name}_call"] = t[f"{name}_call"] / max(t[f"{name}_time"], 1)
            row[f"{name}_mixed"] = t[f"{name}_mixed"] / max(t[f"{name}_births"], 1)
            row[f"{name}_births"] = t[f"{name}_births"]
            if s == 1 and self.cfg.antidote_sd:
                for k in range(self.cfg.n_poisons):
                    row[f"antidote_{k + 1}"] = self.genes.antidote[live, k].mean() if len(live) else 0
            if s == 0 and self.cfg.makes_poison:
                coat, toxic = self.genes.coat[live], self.genes.toxic[live] > 0
                for k in range(self.cfg.n_poisons):
                    row[f"poison_{k + 1}"] = (self.genes.toxic[live] == k + 1).mean() if len(live) else 0
                row["toxic"], row["coat_b"] = (x.mean() if len(live) else 0 for x in (toxic, coat == 1))
                for c in (0, 1):        # a coat that tells of poison has a share far from the other's
                    mine = toxic[coat == c]
                    row[f"toxic_coat_{'ab'[c]}"] = mine.mean() if len(mine) else 0
                row["bad_bites"] = t["bad_bites"] / max(t["bites"], 1e-6)
                for k in coat_kinds(self.cfg):      # energy lost to bites per cell in 100 steps
                    row["torn_" + k] = 100 * t["torn_" + k] / max(t["time_" + k], 1)
                    row["time_" + k] = t["time_" + k]
            row[f"{name}_displaced"] = t[f"{name}_displaced"]
            row[f"{name}_rescued"] = t[f"{name}_rescued"]
        for k in ("food_energy", "sugar_energy", "chem_energy"):
            row[k] = t[k] / max(t["grazer_steps"], 1)
        berries = t["good_berries"] + t["bad_berries"]
        row["berries"] = 1000 * berries / max(t["grazer_steps"], 1)
        row["shell_energy"] = t["shell_energy"] / max(t["grazer_steps"], 1)
        row["in_reef"] = t["in_reef"] / max(t["grazer_steps"], 1)
        row["berries_good"] = t["good_berries"] / max(berries, 1)
        live = np.flatnonzero(self.alive)
        warmth = self.water.warmth
        row["warmth"], row["cell_warmth"] = warmth.mean(), 0
        if len(live):
            row["cell_warmth"] = self.water.sample(warmth[None], self.pos[live])[0].mean()
        row["toxin_bound"] = self.water.bound.sum() / max(self.water.chem[7].sum(), 1e-6)
        deaths = sum(t[f"grazer_{c}"] for c in CAUSES)
        row["grazer_lifespan"] = t["grazer_lifespan"] / max(deaths, 1)
        t.clear()
        return {k: round(float(v), 4) for k, v in row.items()}
