"""Command line:  python -m microbe train | evaluate | view"""
import argparse
import csv
import json
import logging
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .brain import MOTORS, SENSORS
from .config import Config
from .evaluate import evaluate, standard_groups
from .recorder import Clip
from .simulation import Simulation

log = logging.getLogger("microbe")
FIELDS = ["step", "population", "generation", "food", "speed", "lifespan", "meals",
          "sugar", "births", "starved", "poisoned", "eaten", "burned", "rescued"]


def _history_row(sim, dead, births, rescued) -> dict:
    d = np.array(dead, dtype=float).reshape(-1, 6)
    causes = np.bincount(d[:, 1].astype(int), minlength=4)
    a = sim.alive
    values = [sim.t, a.sum(), sim.generation[a].mean(), sim.env.food_alive.sum(),
              sim.speed[a].mean(), d[:, 2].mean() if len(d) else 0,
              d[:, 3].mean() if len(d) else 0,
              d[:, 5].mean() if len(d) else 0, births, *causes, rescued]
    return {k: round(float(v), 3) for k, v in zip(FIELDS, values)}


def train(args):
    """Let the world run, saving history, genome snapshots and short clips."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cfg = Config()
    sim = Simulation(cfg, args.seed)
    marks = sorted({0, args.steps // 20, args.steps // 4, args.steps})
    snapshots, clips, clip, rows = {}, [], None, []
    births = rescued = dead = 0
    t0 = time.time()
    while sim.t <= args.steps or clip:
        if sim.t in marks:
            snapshots[f"genome_{sim.t}"] = sim.genome[sim.alive].copy()
            snapshots[f"speed_{sim.t}"] = sim.speed[sim.alive].copy()
            clip = Clip(sim, args.frames)
            clip.observe()
        sim.step()
        if clip and clip.observe():
            clips.append(clip.export())
            clip = None
        if sim.t % args.log_every == 0 and sim.t <= args.steps:
            row = _history_row(sim, sim.dead[dead:], sim.births - births, sim.rescued - rescued)
            births, rescued, dead = sim.births, sim.rescued, len(sim.dead)
            rows.append(row)
            log.info("step %6d  population %3d  generation %5.1f  lifespan %4.0f  meals %4.1f  "
                     "rescued %d  (%.0fs)", sim.t, row["population"], row["generation"],
                     row["lifespan"], row["meals"], row["rescued"], time.time() - t0)
    np.savez_compressed(out / "genomes.npz", **snapshots)
    with open(out / "history.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    (out / "clips.json").write_text(json.dumps(clips))
    (out / "config.json").write_text(json.dumps({"seed": args.seed, **asdict(cfg)}, indent=2))
    log.info("Saved run to %s", out)


def run_evaluation(args):
    out = Path(args.out)
    data = np.load(out / "genomes.npz")
    steps = sorted(int(k.split("_")[1]) for k in data if k.startswith("genome_"))
    snapshots = {s: (data[f"genome_{s}"], data[f"speed_{s}"]) for s in steps if s > 0}
    results = evaluate(Config(), standard_groups(snapshots), args.worlds, args.workers)
    for name, r in results.items():
        log.info("%-21s meals %5.1f ±%.1f  sugar %4.1f  alive %2.0f%%  starved %2.0f%%  poisoned %2.0f%%  "
                 "eaten %2.0f%%  burned %2.0f%%  exposure: toxin %.2f ±%.2f  burn %.2f ±%.2f",
                 name, *r["meals"], r["sugar"][0],
                 *(100 * r[k][0] for k in ("survival", "starved", "poisoned", "eaten", "burned")),
                 *r["toxin_exposure"], *r["burn_exposure"])
    (out / "evaluation.json").write_text(json.dumps(results, indent=2))


def view(args):
    """Combine the run and the viewer template into one self-contained HTML file."""
    out = Path(args.out)
    with open(out / "history.csv") as f:
        history = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]
    data = {"size": Config().size, "sensors": SENSORS, "motors": MOTORS,
            "hidden": Config().n_hidden, "history": history,
            "evaluation": json.loads((out / "evaluation.json").read_text()),
            "clips": json.loads((out / "clips.json").read_text())}
    template = (Path(__file__).parent / "viewer.html").read_text()
    page = out / "viewer.html"
    page.write_text(template.replace("/*DATA*/null", json.dumps(data, separators=(",", ":"))))
    log.info("Open %s in a browser (%.1f MB)", page, page.stat().st_size / 1e6)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    p = argparse.ArgumentParser(prog="microbe", description=__doc__)
    p.add_argument("--out", default="runs/default", help="folder for this run")
    sub = p.add_subparsers(required=True)
    t = sub.add_parser("train", help="run evolution")
    t.add_argument("--steps", type=int, default=60_000)
    t.add_argument("--seed", type=int, default=1)
    t.add_argument("--frames", type=int, default=360, help="frames per recorded clip")
    t.add_argument("--log-every", type=int, default=1000)
    t.set_defaults(run=train)
    e = sub.add_parser("evaluate", help="test evolved brains against random ones")
    e.add_argument("--worlds", type=int, default=24)
    e.add_argument("--workers", type=int, default=4)
    e.set_defaults(run=run_evaluation)
    v = sub.add_parser("view", help="build the HTML viewer")
    v.set_defaults(run=view)
    args = p.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
