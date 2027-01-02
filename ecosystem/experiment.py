"""Does each feature matter? One world with everything, and controls lacking one feature.

Every condition is evolved from several seeds. The final brains are then tested with one
ability removed at a time, in their own kind of world and with equal bodies.
"""
import hashlib
import logging
import os
import pickle
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import fields, replace
from pathlib import Path

import numpy as np

from .arena import contest
from .config import EcoConfig
from .genome import LEARNING, PHANTOMS, SENSORS, SPIKE, Genomes
from .world import CALLS, NATURAL, SPECIES, World

log = logging.getLogger("ecosystem")
CONDITIONS = {
    "everything": {},
    "public walls": {"family_nests": False},
    "inert walls": {"structure_effect": 0.0},
    "pulsing scent": {"pulse_period": 240},
    "even food": {"n_blooms": 0},
    "easy bites": {"strike_aim": 0.0},
    "mute": {"signals": False},
    "no learning": {"learning": False},
    "constant berries": {"berry_swap": 0.0},
    "no cold": {"cold_drain": 0.0},
    "no pain": {"pain": False},
    "full wiring": {"evolving_wiring": False},
    "fast neurons": {"evolving_pace": False},
    "all senses": {"evolving_senses": False},
    "no mixing": {"mixing": False},
    "no reflexes": {"reflexes": False},
    "stillness hides": {"stillness_hides": True},
    "no side senses": {"side_senses": False},
    "kept experience": {"keep_experience": True},
    "berry world": {"food_growth": 1.5, "berry_growth": 16.0, "n_berries": 1600},
    "berry world, kept experience": {"food_growth": 1.5, "berry_growth": 16.0, "n_berries": 1600,
                                     "keep_experience": True},
    "berry world, weak bites": {"food_growth": 1.5, "berry_growth": 16.0, "n_berries": 1600,
                                "bite_power": 2.0},
    "shells": {"food_growth": 2.5, "n_shells": 120},
    "learns everything": {"learn_everything": True},
    "berry world, learns everything": {"food_growth": 1.5, "berry_growth": 16.0, "n_berries": 1600,
                                       "learn_everything": True},
    "berry world, learns everything, head start": {
        "food_growth": 1.5, "berry_growth": 16.0, "n_berries": 1600, "learn_everything": True, "head_start": True},
    # No food whose value could be known at birth, apart from the dead and what enzymes make of molecules
    "only berries, learns everything, head start": {
        "food_growth": 0.0, "sugar_growth": 0.0, "berry_growth": 24.0, "n_berries": 2400,
        "learn_everything": True, "head_start": True},
    # The same, but hunters get no more from a kill than the victim had. That keeps grazers from collapsing
    "only berries, learns everything, head start, fair kills": {
        "food_growth": 0.0, "sugar_growth": 0.0, "berry_growth": 24.0, "n_berries": 2400,
        "learn_everything": True, "head_start": True, "corpse_energy": 0.0},
    # Fair kills, and toxin can be made harmless but not be lived on
    "only berries, learns everything, head start, fair kills, no toxin eaters": {
        "food_growth": 0.0, "sugar_growth": 0.0, "berry_growth": 24.0, "n_berries": 2400,
        "learn_everything": True, "head_start": True, "corpse_energy": 0.0, "grazer_chemistry": 0.0},
    # And berries swap about twice in a life. Evolution cannot breed the right taste that fast
    "only berries, learns everything, head start, fair kills, no toxin eaters, quick swaps": {
        "food_growth": 0.0, "sugar_growth": 0.0, "berry_growth": 36.0, "n_berries": 3600, "berry_swap": 60.0,
        "learn_everything": True, "head_start": True, "corpse_energy": 0.0, "grazer_chemistry": 0.0},
    # Slow swaps, but children start with what their parent has learnt
    "only berries, learns everything, head start, fair kills, no toxin eaters, kept experience": {
        "food_growth": 0.0, "sugar_growth": 0.0, "berry_growth": 24.0, "n_berries": 2400, "keep_experience": True,
        "learn_everything": True, "head_start": True, "corpse_energy": 0.0, "grazer_chemistry": 0.0},
    # The same with places to hide instead
    "only berries, learns everything, head start, reefs": {
        "food_growth": 0.0, "sugar_growth": 0.0, "berry_growth": 24.0, "n_berries": 2400,
        "learn_everything": True, "head_start": True, "n_reefs": 14},
    "few hunters": {"min_hunters": 10},
    "immigrants": {"immigrants": 0.5},
    "wired senses": {"wired_senses": True},
    "immigrants and wired senses": {"immigrants": 0.5, "wired_senses": True},
}
GROWS = ("max_food", "sugar_growth", "food_growth", "n_lights", "n_toxin", "n_blooms", "max_grazers", "max_hunters",
         "min_grazers", "min_hunters", "n_berries", "berry_growth", "berry_patches", "n_warm", "n_reefs", "n_shells",
         "shell_growth")


def larger(cfg: EcoConfig) -> EcoConfig:
    """Four times the area with four times everything in it, at the same density."""
    return replace(cfg, size=2 * cfg.size, grid=2 * cfg.grid, **{k: 4 * getattr(cfg, k) for k in GROWS})


def usual_size(cfg: EcoConfig) -> EcoConfig:
    """The opposite of larger: contests are held in worlds of the usual size, so that they compare."""
    while cfg.size > EcoConfig.size:
        cfg = replace(cfg, size=cfg.size / 2, grid=cfg.grid // 2,
                      **{k: type(getattr(cfg, k))(getattr(cfg, k) / 4) for k in GROWS})
    return cfg


# Evolution in four times the space, where luck is smaller, but tested in the usual small world
QUICK = "only berries, learns everything, head start, fair kills, no toxin eaters, quick swaps"
TESTED_IN = {QUICK + ", large": QUICK}
CONDITIONS[QUICK + ", large"] = CONDITIONS[QUICK] | {
    k: getattr(larger(replace(EcoConfig(), **CONDITIONS[QUICK])), k) for k in ("size", "grid", *GROWS)}
# Children lose, and gain, one connection in ten divisions instead of one in each. Tests are the same for all
CONDITIONS[QUICK + ", gentle rewiring"] = CONDITIONS[QUICK] | {"wire_change": 0.1}
TESTED_IN[QUICK + ", gentle rewiring"] = QUICK
# Usual rewiring, but learning works on the synapses themselves and hangs on no single wire
CONDITIONS[QUICK + ", plastic"] = CONDITIONS[QUICK] | {"plastic": 2.5}
CONDITIONS[QUICK + ", plastic, large"] = CONDITIONS[QUICK + ", large"] | {"plastic": 2.5}
TESTED_IN[QUICK + ", plastic, large"] = QUICK + ", plastic"
# Something to learn for hunters as well: whom not to eat
CONDITIONS[QUICK + ", plastic, poison"] = CONDITIONS[QUICK + ", plastic"] | {
    "poison": 1.5, "digest": 1.7, "bite_learns": "taste"}
# The prey makes its own poison, at a cost, and coats are passed on faithfully: warning scents and mimics can evolve
CONDITIONS[QUICK + ", plastic, own poison"] = CONDITIONS[QUICK + ", plastic, poison"] | {
    "makes_poison": True, "coat_change": 0.01}
CONDITIONS[QUICK + ", plastic, dear poison"] = CONDITIONS[QUICK + ", plastic, own poison"] | {"poison_cost": 0.08}
# and hunters can answer with an antidote, at a cost
CONDITIONS[QUICK + ", plastic, antidote"] = CONDITIONS[QUICK + ", plastic, own poison"] | {
    "antidote_sd": 0.08, "antidote_cost": 0.06}
# Nobody sets the rate: it is inherited, starts as usual and evolves
CONDITIONS[QUICK + ", evolving rewiring"] = CONDITIONS[QUICK] | {"care_sd": 0.1}
TESTED_IN[QUICK + ", evolving rewiring"] = QUICK
# The full world with more space, with fewer broken connections, and with both
LARGE = {k: getattr(larger(EcoConfig()), k) for k in ("size", "grid", *GROWS)}
CONDITIONS |= {"large": LARGE, "gentle rewiring": {"wire_change": 0.1},
               "large, gentle rewiring": LARGE | {"wire_change": 0.1}}
# The same, and as many weights change per division in big brains as in small ones
CONDITIONS["large, gentle rewiring, few weights"] = CONDITIONS["large, gentle rewiring"] | {"weight_changes": 2.0}
TESTED_IN["large, gentle rewiring, few weights"] = "everything"
# One nose: a brain that remembers finds twice the food. Light that does not burn, where food grows, and children that
# lose fewer wires may let such brains live on
NOSE = "no side senses"
CONDITIONS |= {f"{NOSE}, gentle rewiring": CONDITIONS[NOSE] | {"wire_change": 0.1},
               f"{NOSE}, harmless light": CONDITIONS[NOSE] | {"burn_damage": 0.0},
               f"{NOSE}, harmless light, gentle rewiring": CONDITIONS[NOSE] | {"burn_damage": 0.0, "wire_change": 0.1}}
# Nothing to live on but food (and the dead): no berries, sugar or toxin eaters, and more food instead
FOOD_ONLY = CONDITIONS[NOSE] | {"wire_change": 0.1, "berry_growth": 0.0, "sugar_growth": 0.0, "grazer_chemistry": 0.0,
                                "food_growth": 6.5}
CONDITIONS |= {f"{NOSE}, food only": FOOD_ONLY,
               f"{NOSE}, food only, harmless light": FOOD_ONLY | {"burn_damage": 0.0},
               f"{NOSE}, food only, few blooms": FOOD_ONLY | {"n_blooms": 4}}
CALM = f"{NOSE}, food only, harmless light"
CONDITIONS[CALM + ", large"] = CONDITIONS[CALM] | {
    k: getattr(larger(replace(EcoConfig(), **CONDITIONS[CALM])), k) for k in ("size", "grid", *GROWS)}
TESTED_IN[CALM + ", large"] = CALM
# A skill of several parts (go to a shell, stop, hammer) with more space, fewer broken wires and learning in the synapses
SHELLS = CONDITIONS["shells"]
SHELLS_LARGE = SHELLS | {"wire_change": 0.1} | {
    k: getattr(larger(replace(EcoConfig(), **SHELLS)), k) for k in ("size", "grid", *GROWS)}
LEARNS = {"learn_everything": True, "plastic": 2.5}
CONDITIONS |= {"shells, plastic": SHELLS | LEARNS, "shells, large, gentle rewiring": SHELLS_LARGE,
               "shells, large, gentle rewiring, plastic": SHELLS_LARGE | LEARNS}
TESTED_IN |= {"shells, large, gentle rewiring": "shells", "shells, large, gentle rewiring, plastic": "shells, plastic"}
TESTED_IN |= {c: "everything" for c in ("large", "gentle rewiring", "large, gentle rewiring")}
# Berries whose meaning depends on another sense: A feeds by day, B at night. No sum of separate senses tells which smell to
# follow, so reflexes alone cannot do it, and nobody learns
DAYS = {"food_growth": 0.0, "sugar_growth": 0.0, "berry_growth": 36.0, "n_berries": 3600, "corpse_energy": 0.0,
        "grazer_chemistry": 0.0, "learning": False, "day_length": 600, "wire_change": 0.1,
        "berry_patches": 48, "patch_radius": 3.5}        # patches near each other, so that changing over costs little
DAYS_LARGE = DAYS | {k: getattr(larger(replace(EcoConfig(), **DAYS)), k) for k in ("size", "grid", *GROWS)}
TESTED_IN["day and night, large"] = "day and night"
CONDITIONS |= {"always day": DAYS | {"day_length": -1}, "day and night, large": DAYS_LARGE}
# Short days, so that a cell meets both, and a wrong berry that harms little: every step towards the two neurons pays
STAIRS = {"berry_harm": 1.0, "day_length": 200}
CONDITIONS |= {"day and night, stairs": DAYS | STAIRS, "day and night, stairs, large": DAYS_LARGE | STAIRS,
               "always day, stairs": DAYS | STAIRS | {"day_length": -1}}
TESTED_IN["day and night, stairs, large"] = "day and night, stairs"
# Senses can open and shut neurons, so that "only at night" takes one connection
CONDITIONS |= {c + ", gates": CONDITIONS[c] | {"gates": True} for c in ("day and night, stairs", "day and night, stairs, large", "always day, stairs")}
TESTED_IN["day and night, stairs, large, gates"] = "day and night, stairs, gates"
# Only the senses that matter there (the last two for hunters, and to flee from them), so that the connection that helps turns up far more often
FEW_SENSES = {"only_senses": ("light level", "berry A level", "berry A left-right", "berry B level", "berry B left-right",
                               "rival scent", "rival left-right")}
for c in ("day and night, stairs", "day and night, stairs, large"):
    CONDITIONS |= {c + ", few senses": CONDITIONS[c] | FEW_SENSES, c + ", gates, few senses": CONDITIONS[c + ", gates"] | FEW_SENSES,
                   c + ", gates, few senses, no reflexes": CONDITIONS[c + ", gates"] | FEW_SENSES | {"reflexes": False}}
    TESTED_IN |= {k: "day and night, stairs, gates" for k in CONDITIONS if k.startswith(c) and "few senses" in k}
CONDITIONS["day and night, stairs, large, gates, no reflexes"] = CONDITIONS["day and night, stairs, large, gates"] | {"reflexes": False}
TESTED_IN["day and night, stairs, large, gates, no reflexes"] = "day and night, stairs, gates"
# Warm and cold seasons as well. Which berry is good depends on light and warmth together, so it takes more neurons
SEASONS = {"berry_season": 400, "only_senses": FEW_SENSES["only_senses"] + ("warmth",)}
CONDITIONS |= {"seasons": CONDITIONS["day and night, stairs, gates, few senses, no reflexes"] | SEASONS,
               "seasons, large": CONDITIONS["day and night, stairs, large, gates, few senses, no reflexes"] | SEASONS}
TESTED_IN["seasons, large"] = "seasons"
# Mostly warm: one day and night in four is cold
CONDITIONS |= {"short winters" + x: CONDITIONS["seasons" + x] | {"berry_season": 800, "cold_share": 0.25} for x in ("", ", large")}
TESTED_IN["short winters, large"] = "short winters"
# Two questions that have nothing to do with each other: A or B, by light, and C or D, by warmth
MORE_BERRIES = {"more_berries": 280, "only_senses": SEASONS["only_senses"] + ("food level", "food left-right", "sugar level", "sugar left-right")}
CONDITIONS |= {"four berries" + x: CONDITIONS["day and night, stairs" + x + ", gates, few senses, no reflexes"] | MORE_BERRIES for x in ("", ", large")}
TESTED_IN["four berries, large"] = "four berries"
# A wrong berry costs as much as a right one gives, and children with one parent only, whose brains no stranger can break
for x in ("", ", large"):
    CONDITIONS |= {"four berries" + x + ", harm": CONDITIONS["four berries" + x] | {"berry_harm": 5.0},
                   "four berries" + x + ", one parent": CONDITIONS["four berries" + x] | {"mixing": False},
                   "four berries" + x + ", harm, one parent": CONDITIONS["four berries" + x] | {"berry_harm": 5.0, "mixing": False}}
TESTED_IN |= {"four berries, large" + y: "four berries" + y for y in (", harm", ", one parent", ", harm, one parent")}
# A quarter as many berries grow, and they are no richer, so that blind cells can no longer live on what others leave
for x in ("", ", large"):
    for y in ("", ", harm"):
        CONDITIONS["scarce four berries" + x + y] = CONDITIONS["four berries" + x + y] | {"berry_growth": replace(EcoConfig(), **CONDITIONS["four berries" + x]).berry_growth / 4}
TESTED_IN |= {"scarce four berries, large" + y: "scarce four berries" + y for y in ("", ", harm")}
# An eighth of the berries, no toxin or sunburn, for which there are no senses here, and few hunters: now hunger decides who lives
for x, k in (("", 1), (", large", 4)):
    CONDITIONS["calm four berries" + x] = CONDITIONS["four berries" + x] | {
        "berry_growth": replace(EcoConfig(), **CONDITIONS["four berries" + x]).berry_growth / 8, "toxin_damage": 0.0, "burn_damage": 0.0,
        "min_hunters": 10 * k, "start_hunters": 20 * k}
    CONDITIONS["calm four berries" + x + ", quarter mutation"] = CONDITIONS["calm four berries" + x] | {
        k: getattr(replace(EcoConfig(), **CONDITIONS["calm four berries" + x]), k) / 4 for k in (
            "mutation_rate", "neuron_change", "wire_change", "pace_sd", "sense_gain", "sense_sd", "body_sd", "enzyme_gain", "enzyme_sd")}
TESTED_IN |= {"calm four berries, large" + y: "calm four berries" + y for y in ("", ", quarter mutation")}
# Senses cost nothing and never change, so that no lineage loses the one it needs before it has a use for it
for x in ("", ", large"):
    CONDITIONS["calm four berries" + x + ", kept senses"] = CONDITIONS["calm four berries" + x] | {"sense_cost": 0.0, "sense_sd": 0.0, "sense_gain": 0.0}
    CONDITIONS["calm four berries" + x + ", kept senses, more rewiring"] = CONDITIONS["calm four berries" + x + ", kept senses"] | {"wire_change": 0.4}
TESTED_IN |= {"calm four berries, large" + y: "calm four berries" + y for y in (", kept senses", ", kept senses, more rewiring")}
# Four times larger again, for about 800 grazers: more mutations to choose from, and less luck
_LARGE = replace(EcoConfig(), **CONDITIONS["calm four berries, large, kept senses"])
CONDITIONS["calm four berries, huge, kept senses"] = CONDITIONS["calm four berries, large, kept senses"] | {
    k: getattr(larger(_LARGE), k) for k in ("size", "grid", *GROWS)} | {"start_hunters": 4 * _LARGE.start_hunters}
TESTED_IN["calm four berries, huge, kept senses"] = "calm four berries, kept senses"
# The second question as a side dish
CONDITIONS |= {"side dish" + x: CONDITIONS["four berries" + x] | {"more_share": 1 / 3} for x in ("", ", large")}
TESTED_IN["side dish, large"] = "side dish"
# C and D as vitamins: nothing by themselves, but they make A and B worth more
CONDITIONS |= {"vitamins" + x: CONDITIONS["four berries" + x] | {"vitamins": 1.0, "more_share": 0.25} for x in ("", ", large")}
for x in ("", ", large"):       # as many A and B as with two berries, and a third as many C and D on top
    c = replace(EcoConfig(), **CONDITIONS["vitamins" + x])
    CONDITIONS["vitamins" + x] |= {"n_berries": c.n_berries * 4 // 3, "vitamin_growth": c.berry_growth / 3}
TESTED_IN["vitamins, large"] = "vitamins"
# The same food in fewer, richer berries, so that cells which only bump into them go hungry
def rarer(name: str, times: int) -> dict:
    c = replace(EcoConfig(), **CONDITIONS[name])
    return CONDITIONS[name] | {"berry_growth": c.berry_growth / times, "n_berries": c.n_berries // times, "berry_energy": c.berry_energy * times,
                               "berry_harm": c.berry_harm * times, "berry_scent": c.berry_scent * times}


# Cold places instead: who cannot deal with the cold still has a home
CONDITIONS |= {"cold places" + x: CONDITIONS["seasons" + x] | {"berry_season": 0, "cold_places": True, "cold_share": 0.25} for x in ("", ", large")}
CONDITIONS |= {"small cold places" + x: CONDITIONS["cold places" + x] | {"cold_share": 0.125} for x in ("", ", large")}
TESTED_IN |= {"cold places, large": "cold places", "small cold places, large": "small cold places"}
# A quarter of everything that changes a child, apart from the gene for mixing
CONDITIONS["day and night, stairs, quarter mutation"] = CONDITIONS["day and night, stairs"] | {
    k: getattr(replace(EcoConfig(), **DAYS), k) / 4 for k in (
        "mutation_rate", "neuron_change", "wire_change", "pace_sd", "sense_gain", "sense_sd", "body_sd", "enzyme_gain", "enzyme_sd")}
TESTED_IN["day and night, stairs, quarter mutation"] = "day and night, stairs"
CONDITIONS["day and night, plastic"] = DAYS | {"learning": True, "learn_everything": True, "plastic": 2.5}
CONDITIONS |= {"day and night": DAYS, "day and night, few weights": DAYS | {"weight_changes": 2.0}}


def without(g: Genomes, what: str) -> Genomes:
    """The same genomes with one ability removed."""
    if what == "memory":
        return replace(g, w_rec=np.zeros_like(g.w_rec), pace=np.ones_like(g.pace))
    if what == "learning":
        body = g.body.copy()
        body[:, LEARNING] = 0
        return replace(g, body=body)
    if what == "neurons":       # reflexes, straight from a sense to a motor, stay
        return replace(g, active=np.zeros_like(g.active), w_in=np.zeros_like(g.w_in), gate=np.zeros_like(g.gate), w_rec=np.zeros_like(g.w_rec),
                       w_out=g.w_out * (np.arange(g.w_out.shape[2]) == g.w_out.shape[2] - 1))
    if what == "brain":         # only the constant resting level of each motor is left
        g = without(g, "learning")      # synapses that learn are part of the brain
        return replace(g, active=np.zeros_like(g.active), w_in=np.zeros_like(g.w_in), gate=np.zeros_like(g.gate),
                       w_rec=np.zeros_like(g.w_rec), reflex=np.zeros_like(g.reflex),
                       w_out=g.w_out * (np.arange(g.w_out.shape[2]) == g.w_out.shape[2] - 1))
    raise ValueError(what)


def _abilities(cfg, g, h, n_worlds) -> dict:
    """Food per grazer and kills per hunter with each ability removed from one species."""
    tests = {
        "intact": (g, h, ((), ())),
        "grazers without memory": (without(g, "memory"), h, ((), ())),
        "hunters without memory": (g, without(h, "memory"), ((), ())),
        "grazers without learning": (without(g, "learning"), h, ((), ())),
        "hunters without learning": (g, without(h, "learning"), ((), ())),
        "grazers deaf": (g, h, (CALLS, ())),
        "hunters deaf": (g, h, ((), CALLS)),
    }
    out = {}
    for name, (a, b, blocked) in tests.items():
        food, eaten, kills, *_ = np.mean([contest((cfg, s, a, b, True, blocked))
                                      for s in range(n_worlds)], 0)
        out[name] = {"food": float(food), "eaten": float(eaten), "kills": float(kills)}
    return out


def _run(job) -> dict:
    condition, seed, steps, n_worlds = job
    cfg = replace(EcoConfig(), **CONDITIONS[condition])
    world, rows = World(cfg, seed), []
    while world.t < steps:
        world.step()
        if world.t % 1000 == 0:
            rows.append(world.summary())
    late = rows[len(rows) // 2:]
    g, h = (world.genes[r[world.alive[r]]] for r in world.ranges)
    return {"condition": condition, "seed": seed,
            "late": {k: float(np.mean([r[k] for r in late])) for k in late[0]},
            "abilities": _abilities(cfg, g, h, n_worlds)}


def experiment(conditions, seeds, steps, n_worlds, workers) -> list:
    jobs = [(c, s, steps, n_worlds) for s in seeds for c in conditions]
    done = []
    with ProcessPoolExecutor(workers) as pool:
        for f in as_completed([pool.submit(_run, j) for j in jobs]):
            done.append(f.result())
            log.info("%d of %d: %s, seed %d", len(done), len(jobs), done[-1]["condition"],
                     done[-1]["seed"])
    return sorted(done, key=lambda r: (conditions.index(r["condition"]), r["seed"]))


def _cost(run: dict, removed: str, measure: str) -> float:
    """Relative loss when an ability is removed: 0.3 means 30% worse without it."""
    intact = run["abilities"]["intact"][measure]
    return 1 - run["abilities"][removed][measure] / max(intact, 1e-6)


def report(runs: list) -> list:
    """Lines of text: each condition's outcome per seed, with the mean."""
    late = lambda key: lambda r: r["late"][key]
    measures = {
        "grazers": late("grazers"), "hunters": late("hunters"),
        "hunters added by guard": late("hunter_rescued"),
        "grazer neurons": late("grazer_neurons"), "hunter neurons": late("hunter_neurons"),
        "mud built": late("grazer_structure"), "grazers inside mud": late("grazer_inside"),
        "web built": late("hunter_structure"),
        "grazer calling": late("grazer_call"), "hunter calling": late("hunter_call"),
        "grazer learning gene": late("grazer_learning"),
        "hunter learning gene": late("hunter_learning"),
        "brain test: food": lambda r: r["abilities"]["intact"]["food"],
        "brain test: kills": lambda r: r["abilities"]["intact"]["kills"],
        "food lost without memory": lambda r: _cost(r, "grazers without memory", "food"),
        "food lost without learning": lambda r: _cost(r, "grazers without learning", "food"),
        "food lost when deaf": lambda r: _cost(r, "grazers deaf", "food"),
        "kills lost without memory": lambda r: _cost(r, "hunters without memory", "kills"),
        "kills lost without learning": lambda r: _cost(r, "hunters without learning", "kills"),
        "kills lost when deaf": lambda r: _cost(r, "hunters deaf", "kills"),
    }
    lines = []
    for name, get in measures.items():
        lines.append(name)
        for condition in dict.fromkeys(r["condition"] for r in runs):
            v = np.array([get(r) for r in runs if r["condition"] == condition])
            lines.append(f"  {condition:14s} mean {v.mean():8.2f}   seeds "
                         + " ".join(f"{x:8.2f}" for x in v))
    return lines


# ---- selection test ---------------------------------------------------------------
def _key(*what) -> str:
    """A name for a result that changes whenever the rules of the world change."""
    source = b"".join(p.read_bytes() for p in sorted(Path(__file__).parent.glob("*.py"))
                      if p.name in ("config.py", "genome.py", "water.py", "world.py", "chemistry.py"))
    return hashlib.sha1(source + repr(what).encode()).hexdigest()[:16]


def _keep(path: Path, found):
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **{f"{s}/{k}": v for s, g in zip(SPECIES, found)
                                 for k, v in g.as_dict().items()})


def _evolve(job):
    """Final genomes of both species. Kept on disk, so that several tests can share them."""
    condition, seed, steps = job
    cfg = replace(EcoConfig(), **CONDITIONS[condition])
    path = Path("runs/lineages") / f"{_key(cfg, seed, steps)}.npz"
    if path.exists():
        with np.load(path) as f:
            return [Genomes(**{x.name: f[f"{s}/{x.name}"] for x in fields(Genomes)}) for s in SPECIES]
    world = World(cfg, seed)
    while world.t < steps:
        world.step()
    found = [world.genes[r[world.alive[r]]] for r in world.ranges]
    _keep(path, found)
    return found


def _compete(job) -> list:
    """Half of each species loses an ability, at random. Returns the share of cells that
    still have it after some generations in a normal, reproducing world. With `swap` the other
    half loses it, in the same world: the mean of both runs is free of luck in the halves."""
    condition, seed, founders, ability, steps, swap = job
    rng = np.random.default_rng(seed)
    mixed = []
    for g in founders:
        half = (rng.permutation(len(g)) < len(g) / 2) ^ swap
        mixed.append(replace(g, handicap=half))
    world = World(replace(EcoConfig(), **CONDITIONS[condition]), 90_000 + seed, mixed,
                  handicap=ability)
    for _ in range(steps):
        world.step()
    return [float(1 - world.genes.handicap[r[world.alive[r]]].mean()) for r in world.ranges]


def selection(condition, seeds, steps, n_worlds, test_steps, workers,
              abilities=NATURAL, save=lambda table: None) -> dict:
    """ability -> species -> share per lineage. 0.5 means the ability does not matter.
    Every world is run twice, with the halves swapped, so n_worlds must be even."""
    if n_worlds % 2:
        raise ValueError("n_worlds must be even")
    with ProcessPoolExecutor(workers) as pool:
        lineages = list(pool.map(_evolve, [(condition, s, steps) for s in seeds]))
        log.info("Evolved %d lineages", len(lineages))
        out = {}
        for ability in abilities:
            jobs = [(condition, 1000 * k + w // 2, lineages[k], ability, test_steps, bool(w % 2))
                    for k in range(len(lineages)) for w in range(n_worlds)]
            table = np.array(list(pool.map(_compete, jobs))).reshape(len(lineages), n_worlds, 2)
            out[ability] = {}
            for s, species in enumerate(SPECIES):
                x = table[:, :, s].mean(1)
                error = x.std(ddof=1) / np.sqrt(len(x))
                same = max((x > 0.5).sum(), (x < 0.5).sum())
                out[ability][species] = [round(float(v), 3) for v in x]
                log.info("%-17s %-7s share %.2f ±%.2f %s lineages %s", ability, species, x.mean(),
                         error, "*" if same >= len(x) - 1 and abs(x.mean() - 0.5) > 2 * error
                         else " ", " ".join(f"{v:.2f}" for v in x))
            save(out)
    return out


# ---- which senses are worth having? -------------------------------------------------
def senses(condition, seeds, steps, workers) -> dict:
    """species -> sense -> mean acuity in each lineage. A sense counts as kept on purpose if it
    is sharper than the sharpest phantom of the same lineage in most lineages."""
    with ProcessPoolExecutor(workers) as pool:
        lineages = list(pool.map(_evolve, [(condition, s, steps) for s in seeds]))
    out = {}
    for s, species in enumerate(SPECIES):
        acuity = np.array([pair[s].acuity.mean(0) for pair in lineages])      # [lineage, sense]
        best_phantom = acuity[:, PHANTOMS].max(1)
        out[species] = {name: [round(float(x), 3) for x in acuity[:, k]]
                        for k, name in enumerate(SENSORS)}
        for k in np.argsort(-acuity.mean(0)):
            log.info("%-7s %-28s acuity %.2f   sharper than every phantom in %d of %d", species,
                     SENSORS[k], acuity[:, k].mean(), (acuity[:, k] > best_phantom).sum(),
                     len(lineages))
    return out


# ---- rivalry between lineages ---------------------------------------------------------
def _rival(job) -> list:
    """One species consists half of cells from each of two lineages, the other species as well.
    Returns the share of the first lineage in both species after some generations."""
    seed, first, second, steps = job
    rng, mixed = np.random.default_rng(seed), []
    for a, b in zip(first, second):
        n = 200 if len(mixed) == 0 else 60
        parts = [g[rng.choice(len(g), n // 2)] for g in (a, b)]
        both = Genomes(*(np.concatenate([getattr(p, f.name) for p in parts])
                         for f in fields(Genomes)))
        both.handicap[:] = np.arange(n) >= n // 2       # used only as a label here
        mixed.append(both)
    # Without mixing, so that the label keeps marking the genes of a lineage
    world = World(replace(EcoConfig(), mixing=False), 30_000 + seed, mixed)
    for _ in range(steps):
        world.step()
    return [float(1 - world.genes.handicap[r[world.alive[r]]].mean()) for r in world.ranges]


def rivalry(controls, seeds, steps, n_worlds, test_steps, workers, save) -> dict:
    """Lineages from the full world against lineages that evolved without one feature."""
    out = {}
    with ProcessPoolExecutor(workers) as pool:
        full = list(pool.map(_evolve, [("everything", s, steps) for s in seeds]))
        for control in controls:
            lacking = list(pool.map(_evolve, [(control, s, steps) for s in seeds]))
            jobs = [(1000 * k + w, full[k], lacking[k], test_steps)
                    for k in range(len(full)) for w in range(n_worlds)]
            table = np.array(list(pool.map(_rival, jobs))).reshape(len(full), n_worlds, 2)
            out[control] = {}
            for s, species in enumerate(SPECIES):
                x = table[:, :, s].mean(1)
                out[control][species] = [round(float(v), 3) for v in x]
                log.info("full world against %-13s %-7s share %.2f ±%.2f   pairs %s", control,
                         species, x.mean(), x.std(ddof=1) / np.sqrt(len(x)),
                         " ".join(f"{v:.2f}" for v in x))
            save(out)
    return out


# ---- what are brains worth? -----------------------------------------------------------
CHECKPOINT = 2000


def _worth(job) -> dict:
    """One lineage, tested at several moments: final cells against the same cells without neurons."""
    condition, seed, moments, n_worlds = job
    cfg = replace(EcoConfig(), **CONDITIONS[condition])
    # Stopped runs go on where they were: the living world and the results so far are kept on disk
    half_way = Path("runs/lineages") / f"{_key(cfg, seed, sorted(moments), n_worlds, 'worth')}.pkl"
    if half_way.exists():
        world, out, rescued, past = pickle.loads(half_way.read_bytes())     # only ever written below
        log.info("Lineage %d goes on from step %d", seed, world.t)
    else:
        world, out, rescued, past = World(cfg, seed), {"seed": seed}, 0, []
    small = replace(EcoConfig(), **CONDITIONS[TESTED_IN.get(condition, condition)])
    world_mean = lambda g, h, same_body=True: np.mean(
        [contest((small, k, g, h, same_body, ((), ()))) for k in range(n_worlds)], 0)
    for moment in moments:
        if str(moment) in out:
            continue
        while world.t < moment:
            world.step()
            if world.t % 1000 == 0:
                past.append(world.summary())
                rescued += past[-1]["hunter_rescued"]
            if world.t % CHECKPOINT == 0:
                half_way.parent.mkdir(parents=True, exist_ok=True)
                new = half_way.with_suffix(".new")
                new.write_bytes(pickle.dumps((world, out, rescued, past)))
                os.replace(new, half_way)
        past = {f"past {k}": float(np.mean([row[k] for row in past])) for k in (
            "grazers", "hunters", "grazer_lifespan", "grazer_rescued", "grazer_speed", "grazer_wires", "in_reef",
            "grazer_rewiring", "hunter_rewiring")
            if past}        # means since the moment before
        g, h = (world.genes[r[world.alive[r]]] for r in world.ranges)
        _keep(Path("runs/lineages") / f"{_key(cfg, seed, moment)}.npz", (g, h))      # for _evolve
        whole, blind = world_mean(g, h), without(h, "brain")
        out[str(moment)] = past | {
            "food": whole[0], "food without brain": world_mean(without(g, "brain"), h)[0],
            "kills": whole[2], "kills without brain": world_mean(g, blind)[2],
            "food without memory": world_mean(without(g, "memory"), h)[0],
            "kills without memory": world_mean(g, without(h, "memory"))[2],
            "shell food": whole[3], "shell food without brain": world_mean(without(g, "brain"), h)[3],
            "food without learning": world_mean(without(g, "learning"), h)[0],
            # Evolved hunters shorten lives and may so hide what learning is worth
            "calm food": world_mean(g, blind)[0],
            "calm food without learning": world_mean(without(g, "learning"), blind)[0],
            "kills in own body": world_mean(g, h, False)[2],
            "kills in own body without brain": world_mean(g, without(h, "brain"), False)[2],
            "meal": whole[4], "meal without brain": world_mean(g, blind)[4],
            "meal without learning": world_mean(g, without(h, "learning"))[4],
            "hunter spike": float(h.body[:, SPIKE].mean()), "hunters rescued": rescued}
        rescued, past = 0, []
    half_way.unlink(missing_ok=True)
    return out


def brain_worth(condition, seeds, moments, n_worlds, workers, save) -> list:
    """How much do brains matter, and does it grow with time?"""
    done, jobs = [], [(condition, s, sorted(moments), n_worlds) for s in seeds]
    with ProcessPoolExecutor(workers) as pool:
        for f in as_completed([pool.submit(_worth, j) for j in jobs]):
            done.append(f.result())
            save(sorted(done, key=lambda r: r["seed"]))
    for moment in map(str, sorted(moments)):
        for measure in ("food", "shell food", "kills", "kills in own body"):
            a, b = (np.array([r[moment][k] for r in done])
                    for k in (measure, f"{measure} without brain"))
            log.info("step %s  %-17s with brain %.3g, without %.3g, better in %d of %d", moment,
                     measure, a.mean(), b.mean(), (a > b).sum(), len(a))
        for measure, part in (("food", "memory"), ("food", "learning"), ("calm food", "learning"),
                              ("kills", "memory")):
            a, b = (np.array([r[moment][k] for r in done])
                    for k in (measure, f"{measure} without {part}"))
            log.info("step %s  %-17s with %s %.3g, without %.3g, better in %d of %d", moment,
                     measure, part, a.mean(), b.mean(), (a > b).sum(), len(a))
    return done
