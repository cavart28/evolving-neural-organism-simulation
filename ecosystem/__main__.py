"""Command line:  python -m ecosystem train | evaluate | compare | experiment | view"""
import argparse
import csv
import json
import logging
import os
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

from .arena import tournament
from .chemistry import ENERGY, NAMES, TOXICITY
from .config import EcoConfig
from .experiment import (CONDITIONS, brain_worth, experiment, report, rivalry, selection, senses,
                         without)
from .genome import MAX_COATS, MAX_POISONS, MOTORS, SENSORS, Genomes
from .recorder import EcoClip
from .world import ABILITIES, NATURAL, SPECIES, World

log = logging.getLogger("ecosystem")


def train(args):
    """Let the world run, saving history, genome snapshots and short clips."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cfg = EcoConfig()
    if args.fixed_brains:
        cfg = replace(cfg, neuron_change=0.0)
    cfg = replace(cfg, **CONDITIONS[args.condition])
    world = World(cfg, args.seed)
    marks = {0, args.steps // 4, args.steps // 2, args.steps}
    snapshots, clips, clip, rows = {}, [], None, []
    t0 = time.time()
    while world.t <= args.steps or clip:
        if world.t in marks:
            for name, r in zip(SPECIES, world.ranges):
                for part, value in world.genes[r[world.alive[r]]].as_dict().items():
                    snapshots[f"{world.t}/{name}/{part}"] = value.astype(
                        bool if part == "active" else np.float16)
            if world.t != args.steps // 4:
                clip = EcoClip(world, args.frames)
                clip.observe()
        world.step()
        if clip and clip.observe():
            clips.append(clip.export())
            clip = None
        if world.t % args.log_every == 0 and world.t <= args.steps:
            r = world.summary()
            rows.append(r)
            log.info("step %6d  grazers %3d hunters %3d  generation %3.0f/%3.0f  neurons %4.1f/%4.1f"
                     "  toxin left %.2f/%.2f  rescued %d/%d  (%.0fs)", r["step"], r["grazers"],
                     r["hunters"], r["grazer_generation"], r["hunter_generation"],
                     r["grazer_neurons"], r["hunter_neurons"], r["grazer_toxin_left"],
                     r["hunter_toxin_left"], r["grazer_rescued"], r["hunter_rescued"],
                     time.time() - t0)
    np.savez_compressed(out / "genomes.npz", **snapshots)
    with open(out / "history.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    (out / "clips.json").write_text(json.dumps(clips))
    (out / "config.json").write_text(json.dumps({"seed": args.seed, **asdict(cfg)}, indent=2))
    log.info("Saved run to %s", out)


def load_config(run: Path) -> EcoConfig:
    """The settings a run was made with."""
    saved = json.loads((run / "config.json").read_text())
    saved.pop("seed")
    return EcoConfig(**{k: tuple(v) if isinstance(v, list) else v for k, v in saved.items()})


def load_snapshots(path: Path) -> dict:
    """step -> [grazer genomes, hunter genomes]"""
    data = np.load(path)
    steps = sorted({int(k.split("/")[0]) for k in data})
    parts = Genomes.__dataclass_fields__

    def part(name, p):
        if p in ("care", "coat", "toxic", "antidote", "taste") and f"{name}/{p}" not in data:     # saved before this gene existed
            n = len(data[name + "/hue"])
            return np.ones(n, np.float32) if p == "care" else (
                np.zeros((n, MAX_POISONS), np.float32) if p == "antidote" else
                np.zeros((n, MAX_COATS), np.float32) if p == "taste" else np.zeros(n, np.int8))
        return data[f"{name}/{p}"].astype({"active": bool, "coat": np.int8, "toxic": np.int8}.get(p, np.float32))
    return {s: [Genomes(**{p: part(f"{s}/{name}", p) for p in parts}) for name in SPECIES] for s in steps}


def run_experiment(args):
    """Evolve the full world and its controls from several seeds, then test abilities."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    seeds = range(args.first_seed, args.first_seed + args.seeds)
    rows = experiment(args.conditions, seeds, args.steps, args.worlds, args.workers)
    (out / "experiment.json").write_text(json.dumps(
        {"steps": args.steps, "worlds": args.worlds, "runs": rows}, indent=1))
    log.info("Saved %d runs to %s", len(rows), out / "experiment.json")
    run_report(args)


def run_selection(args):
    """Cells with and without each ability compete in the same world."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"selection {args.condition}.json".replace(" ", "_")

    def save(shares):
        path.write_text(json.dumps({"steps": args.steps, "worlds": args.worlds,
                                    "test_steps": args.test_steps,
                                    "share_with_ability": shares}, indent=1))

    seeds = range(args.first_seed, args.first_seed + args.seeds)
    selection(args.condition, seeds, args.steps, args.worlds, args.test_steps, args.workers,
              args.abilities, save)


def run_senses(args):
    """Which senses does evolution keep, compared with senses that carry only noise?"""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    seeds = range(args.first_seed, args.first_seed + args.seeds)
    kept = senses(args.condition, seeds, args.steps, args.workers)
    (out / f"senses {args.condition}.json".replace(" ", "_")).write_text(
        json.dumps({"steps": args.steps, "acuity": kept}, indent=1))


def run_rivalry(args):
    """Do lineages that evolved with a feature beat lineages that evolved without it?"""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    def save(shares):
        (out / "rivalry.json").write_text(json.dumps(
            {"steps": args.steps, "worlds": args.worlds, "test_steps": args.test_steps,
             "share_of_full_world": shares}, indent=1))

    seeds = range(args.first_seed, args.first_seed + args.seeds)
    rivalry(args.controls, seeds, args.steps, args.worlds, args.test_steps, args.workers, save)


def run_brains(args):
    """Are cells better off with their brain than without it?"""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"brains {args.condition}.json".replace(" ", "_")
    seeds = range(args.first_seed, args.first_seed + args.seeds)
    brain_worth(args.condition, seeds, args.moments, args.worlds, args.workers,
                lambda runs: path.write_text(json.dumps(runs, indent=1)))


def run_report(args):
    runs = json.loads((Path(args.out) / "experiment.json").read_text())["runs"]
    for line in report(runs):
        log.info(line)


def evaluate(args):
    """Brains only: every cell gets the same body, so what differs is behaviour."""
    out = Path(args.out)
    snaps = load_snapshots(out / "genomes.npz")
    final = max(snaps)
    grazers, hunters = snaps[final]
    pairs = {f"grazers {s}": (g, hunters) for s, (g, _) in snaps.items()}
    pairs |= {f"hunters {s}": (grazers, h) for s, (_, h) in snaps.items()}
    for ability in ("brain", "memory", "learning"):
        pairs[f"grazers without {ability}"] = (without(grazers, ability), hunters)
        pairs[f"hunters without {ability}"] = (grazers, without(hunters, ability))
    result = tournament(load_config(out), pairs, args.worlds, args.workers)
    names = ("food", "eaten", "kills")
    for k, (m, e) in result.items():
        log.info("%-26s food per grazer %5.1f ±%.1f   grazers eaten %3.0f%%   "
                 "kills per hunter %.2f ±%.2f", k, m[0], e[0], 100 * m[1], m[2], e[2])
    (out / "evaluation.json").write_text(json.dumps(
        {k: {n: [round(float(a), 4), round(float(b), 4)] for n, a, b in zip(names, m, e)}
         for k, (m, e) in result.items()}, indent=2))


def compare(args):
    """Every final grazer lineage meets every final hunter lineage, with equal bodies."""
    final = {}
    for run in args.runs:
        snaps = load_snapshots(Path(run) / "genomes.npz")
        final[Path(run).name] = snaps[max(snaps)]
    pairs = {(a, b): (final[a][0], final[b][1]) for a in final for b in final}
    result = tournament(EcoConfig(), pairs, args.worlds, args.workers)
    rows = {}
    for name, (g, h) in final.items():
        as_grazer = np.mean([result[name, b][0] for b in final], 0)
        as_hunter = np.mean([result[a, name][0] for a in final], 0)
        rows[name] = {"grazer_neurons": float(g.size.mean()), "food": float(as_grazer[0]),
                      "eaten": float(as_grazer[1]), "hunter_neurons": float(h.size.mean()),
                      "kills": float(as_hunter[2])}
        log.info("%-10s grazers: %4.1f neurons, food %5.1f, eaten %2.0f%%   "
                 "hunters: %4.1f neurons, kills %.2f", name, *list(rows[name].values())[:2],
                 100 * rows[name]["eaten"], *list(rows[name].values())[3:])
    Path(args.out).mkdir(parents=True, exist_ok=True)
    (Path(args.out) / "comparison.json").write_text(json.dumps(rows, indent=2))


def view(args):
    """Combine the run and the viewer template into one self-contained HTML file."""
    out, cfg = Path(args.out), EcoConfig()
    with open(out / "history.csv") as f:
        history = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]
    data = {"size": cfg.size, "sensors": SENSORS, "motors": MOTORS, "hidden": cfg.max_neurons,
            "molecules": NAMES, "energy": ENERGY.tolist(), "toxicity": TOXICITY.tolist(),
            "history": history, "note": args.note, "evaluation": json.loads((out / "evaluation.json").read_text()),
            "clips": json.loads((out / "clips.json").read_text())}
    (out / "data.json").write_text(json.dumps(data, separators=(",", ":")))
    template = (Path(__file__).parent / "viewer.html").read_text()
    page = out / "viewer.html"
    page.write_text(template.replace("/*DATA*/null", (out / "data.json").read_text()))
    log.info("Open %s in a browser (%.1f MB)", page, page.stat().st_size / 1e6)


def _pace(seed: int) -> float:
    """Steps per second of one busy world."""
    world = World(EcoConfig(), seed)
    for _ in range(100):
        world.step()
    begin = time.time()
    for _ in range(300):
        world.step()
    return 300 / (time.time() - begin)


def bench(args):
    """How fast is this computer, with a world on every worker at the same time?"""
    with ProcessPoolExecutor(args.workers) as pool:
        each = list(pool.map(_pace, range(args.workers)))
    total = sum(each)
    log.info("%d worlds at once: %.0f steps/s each, %.0f in total", len(each), total / len(each), total)
    log.info("8 lineages of 30,000 steps would take about %.0f minutes, plus tests",
             np.ceil(8 / args.workers) * 30_000 / (total / len(each)) / 60)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    p = argparse.ArgumentParser(prog="ecosystem", description=__doc__)
    p.add_argument("--out", default="runs/eco", help="folder for this run")
    sub = p.add_subparsers(required=True)
    t = sub.add_parser("train", help="run evolution")
    t.add_argument("--steps", type=int, default=40_000)
    t.add_argument("--seed", type=int, default=1)
    t.add_argument("--frames", type=int, default=240, help="frames per recorded clip")
    t.add_argument("--log-every", type=int, default=1000)
    t.add_argument("--fixed-brains", action="store_true", help="brain size cannot evolve")
    t.add_argument("--condition", choices=CONDITIONS, default="everything",
                   help="a control world that lacks one feature")
    t.set_defaults(run=train)
    e = sub.add_parser("evaluate", help="contests between brains from different moments")
    e.add_argument("--worlds", type=int, default=12)
    e.add_argument("--workers", type=int, default=os.cpu_count())
    e.set_defaults(run=evaluate)
    c = sub.add_parser("compare", help="contests between lineages from several runs")
    c.add_argument("runs", nargs="+", help="run folders")
    c.add_argument("--worlds", type=int, default=3)
    c.add_argument("--workers", type=int, default=os.cpu_count())
    c.set_defaults(run=compare)
    x = sub.add_parser("experiment", help="full world against controls, several seeds")
    x.add_argument("--conditions", nargs="+", choices=CONDITIONS, default=list(CONDITIONS))
    x.add_argument("--seeds", type=int, default=5)
    x.add_argument("--first-seed", type=int, default=1)
    x.add_argument("--steps", type=int, default=12_000)
    x.add_argument("--worlds", type=int, default=3)
    x.add_argument("--workers", type=int, default=os.cpu_count())
    x.set_defaults(run=run_experiment)
    s = sub.add_parser("selection", help="do cells with an ability outcompete cells without?")
    s.add_argument("--condition", choices=CONDITIONS, default="everything")
    s.add_argument("--abilities", nargs="+", choices=ABILITIES, default=NATURAL)
    s.add_argument("--seeds", type=int, default=6)
    s.add_argument("--first-seed", type=int, default=11)
    s.add_argument("--steps", type=int, default=12_000)
    s.add_argument("--test-steps", type=int, default=1500)
    s.add_argument("--worlds", type=int, default=6)
    s.add_argument("--workers", type=int, default=os.cpu_count())
    s.set_defaults(run=run_selection)
    k = sub.add_parser("senses", help="which senses does evolution keep?")
    k.add_argument("--condition", choices=CONDITIONS, default="everything")
    k.add_argument("--seeds", type=int, default=8)
    k.add_argument("--first-seed", type=int, default=51)
    k.add_argument("--steps", type=int, default=12_000)
    k.add_argument("--workers", type=int, default=os.cpu_count())
    k.set_defaults(run=run_senses)
    r = sub.add_parser("rivalry", help="lineages with a feature against lineages without it")
    r.add_argument("--controls", nargs="+", choices=CONDITIONS, required=True)
    r.add_argument("--seeds", type=int, default=8)
    r.add_argument("--first-seed", type=int, default=61)
    r.add_argument("--steps", type=int, default=12_000)
    r.add_argument("--test-steps", type=int, default=1500)
    r.add_argument("--worlds", type=int, default=6)
    r.add_argument("--workers", type=int, default=os.cpu_count())
    r.set_defaults(run=run_rivalry)
    b = sub.add_parser("brains", help="how much are brains worth, and does it grow with time?")
    b.add_argument("--condition", choices=CONDITIONS, default="everything")
    b.add_argument("--moments", type=int, nargs="+", default=[12_000, 30_000])
    b.add_argument("--seeds", type=int, default=8)
    b.add_argument("--first-seed", type=int, default=221)
    b.add_argument("--worlds", type=int, default=12)
    b.add_argument("--workers", type=int, default=os.cpu_count())
    b.set_defaults(run=run_brains)
    n = sub.add_parser("bench", help="how fast is this computer?")
    n.add_argument("--workers", type=int, default=os.cpu_count())
    n.set_defaults(run=bench)
    sub.add_parser("report", help="summarise an experiment").set_defaults(run=run_report)
    v = sub.add_parser("view", help="build the HTML viewer")
    v.add_argument("--note", default="", help="a sentence about this run, shown at the top")
    v.set_defaults(run=view)
    args = p.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
