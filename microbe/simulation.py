"""Cells living, dividing and dying in the environment.

There is no fitness score anywhere: a genome spreads only because the cells
carrying it gather enough energy to divide before something kills them.
"""
import logging

import numpy as np

from .brain import N_IN, N_OUT, genome_length, mutate, random_genomes, think
from .config import Config
from .environment import FOOD, PREDATOR, SUGAR, TOXIN, Environment

log = logging.getLogger(__name__)
CAUSES = ["starved", "poisoned", "eaten", "burned"]
STARVED, POISONED, EATEN, BURNED = range(4)


class Simulation:
    def __init__(self, cfg: Config, seed: int, genomes=None, speed=None,
                 reproduce: bool = True, blocked_sensors=()):
        """genomes/speed: optional founders. blocked_sensors: sensor indices forced to 0."""
        self.cfg = cfg
        self.rng = np.random.default_rng(seed)
        self.env = Environment(cfg, self.rng)
        self.reproduce = reproduce
        self.blocked = list(blocked_sensors)
        self.t = 0
        self.next_id = 0
        self.rescued = 0            # cells added by the extinction guard
        self.births = 0
        self.dead = []              # (step, cause, age, meals, generation, sugars)

        n = cfg.max_pop
        self.alive = np.zeros(n, bool)
        self.id = np.zeros(n, np.int64)
        self.pos = np.zeros((n, 2), np.float32)
        self.angle = np.zeros(n, np.float32)
        self.energy = np.zeros(n, np.float32)
        self.age = np.zeros(n, np.int64)
        self.meals = np.zeros(n, np.int64)
        self.sugars = np.zeros(n, np.int64)
        self.generation = np.zeros(n, np.int64)
        self.genome = np.zeros((n, genome_length(cfg.n_hidden)), np.float32)
        self.speed = np.ones(n, np.float32)     # heritable: faster but hungrier
        self.hue = np.zeros(n, np.float32)      # heritable, no effect: shows family ties
        self.hidden = np.zeros((n, cfg.n_hidden), np.float32)
        self.last_food = np.zeros(n, np.float32)
        self.sensors = np.zeros((n, N_IN), np.float32)
        self.motors = np.zeros((n, N_OUT), np.float32)

        self.pred_pos = self.rng.uniform(0, cfg.size, (cfg.n_predators, 2)).astype(np.float32)
        self.pred_angle = self.rng.uniform(-np.pi, np.pi, cfg.n_predators)
        self.pred_full = np.zeros(cfg.n_predators, int)

        if genomes is None:
            genomes = random_genomes(self.rng, cfg.start_pop, cfg.n_hidden)
        self._found(genomes, np.ones(len(genomes)) if speed is None else speed)

    # ---- life and death -------------------------------------------------------
    def _place(self, slots, genomes, speed, hue, pos, energy, generation):
        n = len(slots)
        self.alive[slots] = True
        self.id[slots] = np.arange(self.next_id, self.next_id + n)
        self.next_id += n
        self.genome[slots], self.speed[slots], self.hue[slots] = genomes, speed, hue
        self.pos[slots], self.energy[slots] = pos % self.cfg.size, energy
        self.generation[slots] = generation
        self.angle[slots] = self.rng.uniform(-np.pi, np.pi, n)
        self.age[slots] = self.meals[slots] = self.sugars[slots] = 0
        self.hidden[slots] = self.last_food[slots] = self.motors[slots] = 0

    def _found(self, genomes, speed, hue=None, generation=0):
        slots = np.flatnonzero(~self.alive)[:len(genomes)]
        n = len(slots)
        hue = self.rng.random(n) if hue is None else hue
        self._place(slots, genomes[:n], speed[:n], hue, self.rng.uniform(0, self.cfg.size, (n, 2)),
                    self.cfg.start_energy, generation)

    def _guard_against_extinction(self):
        """If almost everyone died, add mutated copies of survivors and some random cells."""
        missing = self.cfg.min_pop - self.alive.sum()
        if missing <= 0:
            return
        self.rescued += int(missing)
        live = np.flatnonzero(self.alive)
        copies = missing // 2 if len(live) else 0
        if copies:
            p = self.rng.choice(live, copies)
            self._found(self._mutated(p), self.speed[p], self.hue[p], self.generation[p] + 1)
        fresh = random_genomes(self.rng, missing - copies, self.cfg.n_hidden)
        self._found(fresh, np.ones(len(fresh)))

    def _mutated(self, parents):
        return mutate(self.rng, self.genome[parents], self.cfg.mutation_rate, self.cfg.mutation_sd)

    def _divide(self):
        parents = np.flatnonzero(self.alive & (self.energy >= self.cfg.divide_energy))
        slots = np.flatnonzero(~self.alive)
        self.rng.shuffle(parents)           # if space is short, nobody has priority
        parents = parents[:len(slots)]
        slots = slots[:len(parents)]
        if not len(parents):
            return
        self.births += len(parents)
        self.energy[parents] /= 2
        noise = self.rng.normal(0, self.cfg.trait_sd, (2, len(parents)))
        away = self.rng.normal(0, 1, (len(parents), 2))
        self._place(slots, self._mutated(parents),
                    np.clip(self.speed[parents] + noise[0], 0.4, 1.8),
                    (self.hue[parents] + 0.5 * noise[1]) % 1,
                    self.pos[parents] + away, self.energy[parents], self.generation[parents] + 1)

    def _kill(self, slots, cause: int):
        self.alive[slots] = False
        if cause != EATEN:
            self.env.leave_remains(self.pos[slots])
        for s in slots:
            self.dead.append((self.t, cause, int(self.age[s]), int(self.meals[s]),
                              int(self.generation[s]), int(self.sugars[s])))

    # ---- senses ---------------------------------------------------------------
    def _sense(self, i):
        """Two receptors, front-left and front-right, plus internal state.

        Receptors respond to the logarithm of concentration, as real ones roughly do.
        """
        env = self.env
        fields = np.concatenate([env.chem, env.light[None]])
        reach = 1.5 * self.cfg.cell_radius
        a = self.angle[i]
        points = [self.pos[i] + reach * np.stack([np.cos(a + s), np.sin(a + s)], 1)
                  for s in (0.8, -0.8)]
        both = np.log1p(8 * env.sample(fields, np.concatenate(points)))
        left, right = both[:, :len(i)], both[:, len(i):]
        level, diff = (left + right) / 2, 4 * (left - right)
        food_now = level[FOOD]
        change = 10 * (food_now - self.last_food[i])
        change[self.age[i] == 0] = 0
        self.last_food[i] = food_now
        spin = 40 * env.sample(env.spin[None], self.pos[i])[0]
        s = np.stack([food_now, diff[FOOD], change, level[TOXIN], diff[TOXIN],
                      level[PREDATOR], diff[PREDATOR], level[4], diff[4],
                      level[SUGAR], diff[SUGAR],
                      spin, self.energy[i] / self.cfg.divide_energy], 1)
        s = np.clip(s, -3, 3)
        s[:, self.blocked] = 0
        self.sensors[i] = s
        return s

    def _damage(self, pos):
        """Energy lost per step to toxin (mild far away, deadly close by) and to strong light."""
        cfg, env = self.cfg, self.env
        toxin, light = env.sample(np.stack([env.chem[TOXIN], env.light]), pos)
        poison = cfg.toxin_damage * toxin**2 / (toxin**2 + cfg.toxin_half**2)
        burn = cfg.burn_damage * np.maximum(light - cfg.burn_from, 0) / (1 - cfg.burn_from)
        return poison, burn

    # ---- predators --------------------------------------------------------------
    def _step_predators(self):
        cfg, size = self.cfg, self.cfg.size
        i = np.flatnonzero(self.alive)
        hungry = self.pred_full == 0
        self.pred_full = np.maximum(self.pred_full - 1, 0)
        turn = self.rng.normal(0, 0.05, cfg.n_predators)
        if len(i):
            gap = (self.pos[i][None] - self.pred_pos[:, None] + size / 2) % size - size / 2
            dist = np.hypot(gap[..., 0], gap[..., 1])
            near = dist.argmin(1)
            p = np.arange(cfg.n_predators)
            d, g = dist[p, near], gap[p, near]
            error = np.arctan2(g[:, 1], g[:, 0]) - self.pred_angle
            error = (error + np.pi) % (2 * np.pi) - np.pi
            chase = hungry & (d < cfg.predator_sight)
            turn = np.where(chase, np.clip(error, -cfg.predator_turn, cfg.predator_turn), turn)
            caught = hungry & (d < cfg.predator_radius + 0.5 * cfg.cell_radius)
            self.pred_full[caught] = cfg.predator_digestion
            self._kill(np.unique(i[near[caught]]), EATEN)
        self.pred_angle += turn
        speed = cfg.predator_speed * np.where(self.pred_full > 0, 0.4, 1.0)
        step = speed[:, None] * np.stack([np.cos(self.pred_angle), np.sin(self.pred_angle)], 1)
        self.pred_pos = ((self.pred_pos + step + self.env.sample(self.env.flow, self.pred_pos).T)
                         % size).astype(np.float32)

    # ---- one tick ----------------------------------------------------------------
    def step(self):
        cfg, env = self.cfg, self.env
        if self.reproduce:
            self._guard_against_extinction()
        env.step(self.t, self.pred_pos)
        i = np.flatnonzero(self.alive)
        if len(i):
            self.hidden[i], self.motors[i] = think(self.genome[i], self._sense(i), self.hidden[i])
            thrust = np.maximum(self.motors[i, 0], 0)
            spin = env.sample(env.spin[None], self.pos[i])[0]
            self.angle[i] += (cfg.max_turn * self.motors[i, 1] + spin / 2
                              + self.rng.normal(0, cfg.turn_noise, len(i)))
            a = self.angle[i]
            push = (cfg.max_speed * thrust * self.speed[i])[:, None]
            self.pos[i] = (self.pos[i] + push * np.stack([np.cos(a), np.sin(a)], 1)
                           + env.sample(env.flow, self.pos[i]).T) % cfg.size

            meals, sugars = env.eat(self.pos[i], cfg.cell_radius + 0.4)
            self.meals[i] += meals
            self.sugars[i] += sugars
            upkeep = (cfg.base_cost * (1 + self.age[i] / cfg.old_age)
                      + cfg.move_cost * (thrust * self.speed[i])**2)
            poison, burn = self._damage(self.pos[i])
            self.energy[i] += (meals * cfg.food_energy + sugars * cfg.sugar_energy
                               - upkeep - poison - burn)
            if not self.reproduce:
                self.energy[i] = np.minimum(self.energy[i], cfg.divide_energy)
            self.age[i] += 1
            out = self.energy[i] <= 0
            worst = np.argmax([upkeep, poison, burn], 0)        # what cost it most this step
            for k, cause in enumerate((STARVED, POISONED, BURNED)):
                self._kill(i[out & (worst == k)], cause)
        self._step_predators()
        if self.reproduce:
            self._divide()
        self.t += 1
