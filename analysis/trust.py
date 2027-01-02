"""Rounds 74 to 86: what is it worth to trust what one has learnt, or to remember a smell?
hunters: those of the end of round 74 without learning, without learning and inborn taste, or with everybody's trust set to 1.
grazers: races between two halves of the same grazers (those of round 69), which trust what they learn more, or less, and as before.
echoes: the same where scent comes in puffs, between grazers that keep some of the last puff and those that keep nothing.
relays: the same between grazers with and without a hand-made neuron, slow or fast, from the scents of berries to the turn motor.
latches: between grazers that all have that neuron, of pace 1, with and without a connection from it to itself, which holds on to the last puff.
parts: between grazers with an echo of .9 and without, where the echo holds on to some of the scents only.
lingers: between grazers that all have that neuron, with weaker input, and in half of them it lets go more slowly than it takes in.
gates: between grazers with different memories for berries by hand and the same grazers without memory.
sharp: the same, when all of them smell both berries without noise.
uses: between grazers with an echo of .9 for berries and without, where only the senses hear it, or only the steering by learnt values.
owns: between grazers whose turning to berries goes through two gated neurons instead of reflexes, with and without memory in these.
founders: the grazers of "even", none with memory, and their hunters, for evolution to go on from (`keeping.py gates`).
PYTHONPATH=. python3 analysis/trust.py hunters | hunters_echo out.json [worlds] | grazers out.jsonl [repeats] | echoes | relays | latches | parts | lingers | gates | sharp | uses | owns out.jsonl [repeats] | founders folder |
                                          read_hunters out.json | read_grazers out.jsonl"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from ecosystem.experiment import _keep, without
from ecosystem.genome import MOTORS, SENSORS, Genomes
from ecosystem.world import World
from own_ground import join, watch
from reach import load, settings

log = logging.getLogger(__name__)
SEEDS, GROUPS = (13, 14, 15, 16), ("whole", "unlearning", "ignorant", "trust 1")
ECHOES = ("echo 0", "echo 0.5", "echo 0.9")
# world, its grazers, usual value, others. relay: the pace of a new neuron, none as a rule.
# latch: how strongly a new neuron of pace 1 drives itself
GENES = {"trust": ("larger trust", "runs/exp67/big/{}_20000.npz", 1, (1 / 3, 1.0, 3.0)),
         "echo": ("larger echo", "runs/exp67/big/{}_20000.npz", 0, (0.0, 0.5, 0.9, 1.0)),
         "relay": ("larger deaf echo", "runs/exp73/deaf/{}_20000.npz", 0, (1.0, 0.3, 0.1, 0.03)),
         "latch": ("larger deaf echo", "runs/exp73/deaf/{}_20000.npz", 0, (0.0, 0.8, 1.0, 1.3)),
         "echo of": ("larger echo", "runs/exp67/big/{}_20000.npz", "nothing", ("berries", "others", "levels", "sides")),
         "linger": ("larger deaf echo", "runs/exp73/deaf/{}_20000.npz", 0, (0.0, 0.7, 0.9, 1.0)),
         "memory": ("larger echo", "runs/exp73/deaf/{}_20000.npz", "none", ("echo", "strong linger", "gated", "strong gated")),
         "sharp memory": ("larger echo", "runs/exp73/deaf/{}_20000.npz", "none", ("echo", "strong linger", "gated", "strong gated")),
         "own memory": ("larger echo", "runs/exp73/deaf/{}_20000.npz", "none", ("own", "even", "own, noisy")),
         "echo for": ("larger echo", "runs/exp67/big/{}_20000.npz", "nothing", ("senses", "learning")),
         "echo of the deaf for": ("larger echo", "runs/exp73/deaf/{}_20000.npz", "nothing", ("senses", "learning"))}
STRONG_OUT = 10.0
RELAY_IN, RELAY_OUT = 1.5, 4.0
FAITHFUL_IN = 0.4       # a neuron with this input stays in proportion to what comes in
N_GRAZERS, N_HUNTERS, N_STEPS, MOMENTS = 4000, 400, 3000, 4


def changed(hunters: Genomes, what: str) -> Genomes:
    if what == "whole":
        return hunters
    if what in ECHOES:
        return replace(hunters, echo=np.full_like(hunters.echo, float(what.split()[1])))
    if what == "trust 1":
        return replace(hunters, trust=np.ones_like(hunters.trust))
    hunters = without(hunters, "learning")
    return replace(hunters, taste=np.zeros_like(hunters.taste)) if what == "ignorant" else hunters


def add_relay(g: Genomes, rows: np.ndarray, pace: float = 1, itself=0, strength: float = RELAY_IN,
              berries: str = "AB", out: float = RELAY_OUT, slot=None) -> np.ndarray:
    """Gives these cells one more neuron, from the left-right scents of both berries to the turn motor. Returns its number in each."""
    slot = g.active[rows].argmin(1) if slot is None else np.full(len(rows), slot)
    if g.active[rows, slot].any():
        raise ValueError("no room for another neuron")
    g.w_in[rows, slot] = g.w_rec[rows, slot] = 0
    g.w_rec[rows, :, slot] = g.w_out[rows, :, slot] = 0
    for berry in berries:
        g.w_in[rows, slot, SENSORS.index(f"berry {berry} left-right")] = strength
    g.w_out[rows, MOTORS.index("turn"), slot] = out
    g.w_rec[rows, slot, slot] = itself
    g.active[rows, slot], g.pace[rows, slot] = True, pace
    return slot


def smell_well(g: Genomes) -> None:
    g.acuity[:, [SENSORS.index(f"berry {b} {what}") for b in "AB" for what in ("level", "left-right")]] = 1


def founders(folder: Path) -> None:
    """All have the two neurons in the same places, so that children of two parents get each of them once."""
    for seed in SEEDS:
        grazers, hunting = load(Path(f"runs/exp73/deaf/{seed}_20000.npz"))
        free = ~grazers.active.any(0)
        slots = np.flatnonzero(free)[:2] if free.sum() > 1 else np.argsort(grazers.active.sum(0), kind="stable")[:2]
        room = ~grazers.active[:, slots].any(1)
        log.info("world %d: neurons %s, %d of %d grazers have room there", seed, slots, room.sum(), len(room))
        grazers = grazers[room]
        smell_well(grazers)
        label, grazers.handicap = grazers.handicap, np.zeros(len(grazers), bool)
        give_memory(grazers, "even", slots)
        grazers.handicap = label
        _keep(folder / f"{seed}.npz", [grazers, hunting])


def give_memory(g: Genomes, kind: str, slots=(None, None)) -> None:
    """Gives all cells the same neurons, and those with the handicap label also the memory. slots: where to put these."""
    every = np.arange(len(g))
    g.echo[:] = 0.9 * g.handicap * (kind == "echo")
    if kind == "echo":
        return
    out = STRONG_OUT if "strong" in kind else RELAY_OUT
    moved = kind.startswith(("own", "even"))
    gated = moved or "gated" in kind
    for berries, slot in zip(("A", "B") if gated else ("AB",), slots):
        if moved:       # the neuron takes over from the reflex: as strong as that was, or for all as strong as it was on average
            reflex = g.reflex[:, MOTORS.index("turn"), SENSORS.index(f"berry {berries} left-right")]
            out = (reflex if kind.startswith("own") else np.full_like(reflex, reflex.mean())) / FAITHFUL_IN
            reflex[:] = 0
        slot = add_relay(g, every, strength=FAITHFUL_IN, berries=berries, out=out, slot=slot)
        g.linger[every, slot] = 0.9 * g.handicap
        if gated:                   # for both halves: a gate without lingering is no memory
            g.gate[every, slot] = SENSORS.index(f"berry {berries} level")


def one_hunt(job) -> list:
    world, file, groups, seed, number = job
    return watch(settings(world), *load(Path(file.format(seed))), seed, number, groups, changed)


def hunters(out: Path, n_worlds: int = 32, world="trust", file="runs/exp71/trust/{}_20000.npz", groups=GROUPS) -> None:
    with ProcessPoolExecutor(4) as pool:
        table = np.array(list(pool.map(one_hunt, [(world, file, groups, s, n) for s in SEEDS for n in range(n_worlds)])))
    table = table.reshape(len(SEEDS), n_worlds, *table.shape[1:]).sum(1)
    out.write_text(json.dumps({"groups": groups, "table": table.round(2).tolist()}))
    read_hunters(out)


def hunters_echo(out: Path, n_worlds: int = 32) -> None:
    """Hunters that evolved where their echo did nothing, each with an echo that works."""
    hunters(out, n_worlds, "echo", "runs/exp73/deaf/{}_20000.npz", ECHOES)


def read_hunters(out: Path) -> None:
    kept = json.loads(out.read_text())
    t = np.array(kept["table"])
    energy = 100 * t[:, :, 4] / t[:, :, 0]
    for name, x in {"energy per 100 steps": energy, "the same, as a share of the first": energy / energy[:, :1],
                    "share of bites into poison": t[:, :, 3] / t[:, :, 2], "kills per 1000 steps": 1000 * t[:, :, 5] / t[:, :, 0]}.items():
        log.info(name)
        for k, group in enumerate(kept["groups"]):
            log.info("  %-10s %.2f +- %.2f  %s", group, x[:, k].mean(), x[:, k].std(ddof=1) / len(x) ** .5, x[:, k].round(2).tolist())


def race(job) -> dict:
    """The share of descendants of the grazers with the changed gene, at MOMENTS moments. Trust and echo do not mutate here, neurons do."""
    gene, seed, value, repeat = job
    name, file, usual, _ = GENES[gene]
    rng = np.random.default_rng(repeat)
    grazers, hunting = load(Path(file.format(seed)))
    chosen = grazers[rng.choice(len(grazers), N_GRAZERS // 2)]
    both = join([chosen, chosen])
    both.handicap[:] = np.arange(N_GRAZERS) >= N_GRAZERS // 2       # only a label here
    still = {}
    if gene == "relay":
        add_relay(both, np.flatnonzero(both.handicap), value)
    elif gene == "latch":
        add_relay(both, np.arange(N_GRAZERS), itself=np.where(both.handicap, value, 0))
    elif gene == "linger":
        slot = add_relay(both, np.arange(N_GRAZERS), strength=FAITHFUL_IN)
        both.linger[np.arange(N_GRAZERS), slot] = np.where(both.handicap, value, 0)
    elif gene in ("memory", "sharp memory", "own memory"):
        if gene != "memory" and "noisy" not in value:
            smell_well(both)
        still = {"echo_sd": 0, "echo_of": "berries"}
        give_memory(both, value)
    elif gene == "echo of":
        both.echo[:] = 0.9 * both.handicap
        still = {"echo_sd": 0, "echo_of": value}
    elif gene in ("echo for", "echo of the deaf for"):
        both.echo[:] = 0.9 * both.handicap
        still = {"echo_sd": 0, "echo_of": "berries", "echo_for": value}
    else:
        getattr(both, gene)[:] = np.where(both.handicap, value, usual)
        still = {f"{gene}_sd": 1e-12 if gene == "trust" else 0}
    world = World(replace(settings(name), mixing=False, **still), 80_000 + repeat,
                  [both, hunting[rng.choice(len(hunting), N_HUNTERS)]])
    shares = []
    while world.t < N_STEPS:
        world.step()
        if world.t % (N_STEPS // MOMENTS) == 0:
            live = world.ranges[0][world.alive[world.ranges[0]]]
            shares.append(round(float(world.genes.handicap[live].mean()), 3))
    return {"seed": seed, gene: value if isinstance(value, str) else round(value, 2), "repeat": repeat, "shares": shares}


def races(gene: str, out: Path, repeats: int) -> None:
    jobs = [(gene, s, k, r) for r in range(repeats) for s in SEEDS for k in GENES[gene][-1]]
    with ProcessPoolExecutor(4) as pool, out.open("w") as file:
        for found in pool.map(race, jobs):
            print(json.dumps(found), file=file, flush=True)
    read_grazers(out)


def grazers(out: Path, repeats: int = 3) -> None:
    races("trust", out, repeats)


def echoes(out: Path, repeats: int = 3) -> None:
    races("echo", out, repeats)


def relays(out: Path, repeats: int = 3) -> None:
    races("relay", out, repeats)


def latches(out: Path, repeats: int = 3) -> None:
    races("latch", out, repeats)


def parts(out: Path, repeats: int = 3) -> None:
    races("echo of", out, repeats)


def lingers(out: Path, repeats: int = 3) -> None:
    races("linger", out, repeats)


def gates(out: Path, repeats: int = 3) -> None:
    races("memory", out, repeats)


def sharp(out: Path, repeats: int = 3) -> None:
    races("sharp memory", out, repeats)


def owns(out: Path, repeats: int = 3) -> None:
    races("own memory", out, repeats)


def uses(out: Path, repeats: int = 3) -> None:
    races("echo for", out, repeats)
    races("echo of the deaf for", out.with_stem(out.stem + "_deaf"), repeats)


def read_grazers(out: Path) -> None:
    found = [json.loads(line) for line in out.open()]
    gene = next(g for g in GENES if g in found[0])
    for value in sorted({f[gene] for f in found}):
        races = [f for f in found if f[gene] == value]
        x = np.array([f["shares"] for f in races])
        each = [round(float(np.mean([f["shares"][-1] for f in races if f["seed"] == s])), 2) for s in SEEDS]
        log.info("%s %s against %s: share of its descendants over time %s +- %.2f, ahead in %d of %d; worlds %s", gene, value, GENES[gene][2],
                 x.mean(0).round(2).tolist(), x[:, -1].std(ddof=1) / len(x) ** .5, (x[:, -1] > .5).sum(), len(x), each)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    {f.__name__: f for f in (hunters, hunters_echo, grazers, echoes, relays, latches, parts, lingers, gates, sharp, uses, owns, founders, read_hunters, read_grazers)}[sys.argv[1]](Path(sys.argv[2]), *map(int, sys.argv[3:]))
