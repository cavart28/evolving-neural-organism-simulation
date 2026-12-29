"""All tunable parameters. Distances are in world units, time in steps."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    # World (wraps around at the edges)
    size: float = 120.0
    grid: int = 60              # resolution of the chemical / light / flow fields
    slow_every: int = 10        # steps between updates of light and currents

    # Food: particles that grow where there is light and drift with the current
    max_food: int = 900
    food_growth: float = 3.4    # expected new particles per step
    food_decay: float = 1 / 1500
    food_energy: float = 8.0
    food_dark_growth: float = 0.06  # growth in the dark relative to full light
    carrion: int = 2            # food particles left by a cell that dies uneaten

    # Sugar: rare, energy-rich grains that form in dark water
    sugar_growth: float = 0.25
    sugar_energy: float = 24.0

    # Currents, light, toxin
    flow_speed: float = 0.10
    n_lights: int = 2
    light_radius: float = 20.0
    n_toxin: int = 4
    toxin_rate: float = 1.0
    toxin_damage: float = 4.0   # energy lost per step at very high concentration
    toxin_half: float = 0.5     # concentration at which damage is half of that
    burn_from: float = 0.6      # light above this level burns (full light = 1)
    burn_damage: float = 0.5    # energy lost per step at full light

    # Chemical fields (food scent, toxin, predator scent, sugar scent)
    diffusion: tuple = (0.20, 0.16, 0.20, 0.20)
    decay: tuple = (0.03, 0.012, 0.03, 0.02)

    # Predators (fixed rules: they do not evolve)
    n_predators: int = 6
    predator_speed: float = 0.42
    predator_turn: float = 0.09
    predator_sight: float = 16.0
    predator_radius: float = 2.4
    predator_digestion: int = 70

    # Cell body and energy budget
    max_pop: int = 400
    start_pop: int = 250
    min_pop: int = 30           # below this the extinction guard adds cells
    cell_radius: float = 1.0
    max_speed: float = 0.55     # for a cell with speed gene = 1
    max_turn: float = 0.35      # radians per step
    turn_noise: float = 0.05    # random tumbling caused by water molecules
    start_energy: float = 20.0
    divide_energy: float = 40.0
    base_cost: float = 0.045
    move_cost: float = 0.05     # multiplied by (thrust * speed gene) squared
    old_age: float = 2500.0     # upkeep doubles by this age, triples by twice it

    # Brain
    n_hidden: int = 8

    # Mutation applied at each division
    mutation_rate: float = 0.15
    mutation_sd: float = 0.18
    trait_sd: float = 0.03
