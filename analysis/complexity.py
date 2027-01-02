"""Rounds M1, M4, M6 to M9 and M12 to M15, M17 to M25: which worlds give brains that do more?   python3 analysis/complexity.py run | table [full | shells | few | days | days-learn | stairs | stairs-quarter | gates | few-senses | longer | all-senses | seasons | short-winters | cold-places | four-berries | one-parent | scarce | calm | graduates | huge]

All lineages of all four worlds share one pool. A stopped run goes on where it was when started again."""
import json
import logging
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from ecosystem.arena import contest                                                       # noqa: E402
from ecosystem.config import EcoConfig                                                    # noqa: E402
from ecosystem.experiment import CONDITIONS, FEW_SENSES, TESTED_IN, _keep, _key, without             # noqa: E402
from ecosystem.genome import SENSORS, Genomes                                            # noqa: E402
from ecosystem.world import World                                                         # noqa: E402

# name -> worlds (slowest first), seeds, results
ROUNDS = {"full": (["large, gentle rewiring", "large", "gentle rewiring", "everything"], range(301, 309),
                   Path("runs/exp_full/brains_complexity.json")),
          "shells": (["shells, large, gentle rewiring, plastic", "shells, large, gentle rewiring", "shells"],
                     range(311, 319), Path("runs/exp_shells/brains_complexity.json")),
          # the same seeds as "full", to compare with "large, gentle rewiring"
          "few": (["large, gentle rewiring, few weights"], range(301, 309), Path("runs/exp_few/brains_complexity.json")),
          "days": (["day and night, large", "day and night", "always day"], range(331, 339),
                   Path("runs/exp_days/brains_complexity.json")),
          # the same seeds again
          "days-learn": (["day and night, plastic"], range(331, 339), Path("runs/exp_days_learn/brains_complexity.json")),
          "stairs": (["day and night, stairs, large", "day and night, stairs", "always day, stairs"], range(341, 349),
                     Path("runs/exp_stairs/brains_complexity.json")),
          # the same seeds again
          "stairs-quarter": (["day and night, stairs, quarter mutation"], range(341, 349),
                             Path("runs/exp_stairs_quarter/brains_complexity.json")),
          "gates": (["day and night, stairs, large, gates", "day and night, stairs, gates"], range(341, 349),
                    Path("runs/exp_gates/brains_complexity.json")),
          # the same seeds again
          "few-senses": (["day and night, stairs, large, gates, few senses", "day and night, stairs, large, gates, few senses, no reflexes",
                          "day and night, stairs, large, few senses"], range(341, 349), Path("runs/exp_few_senses/brains_complexity.json")),
          "longer": (["day and night, stairs, large, gates, few senses, no reflexes"], range(341, 349), Path("runs/exp_longer/brains_complexity.json")),
          "all-senses": (["day and night, stairs, large, gates, no reflexes"], range(341, 349), Path("runs/exp_all_senses/brains_complexity.json")),
          # "schooled": the first cells come from round M15's populations after 90,000 steps of day and night
          "seasons": (["seasons, large, schooled", "seasons, large"], range(341, 349), Path("runs/exp_seasons/brains_complexity.json")),
          "short-winters": (["short winters, large, schooled", "short winters, large"], range(341, 349), Path("runs/exp_short_winters/brains_complexity.json")),
          "cold-places": (["cold places, large, schooled", "small cold places, large, schooled"], range(341, 349), Path("runs/exp_cold_places/brains_complexity.json")),
          "four-berries": (["four berries, large, schooled", "four berries, large"], range(341, 349), Path("runs/exp_four_berries/brains_complexity.json")),
          # the same seeds again
          "one-parent": ([f"four berries, large{x}, schooled" for x in (", harm, one parent", ", harm", ", one parent")], range(341, 349),
                         Path("runs/exp_one_parent/brains_complexity.json")),
          # the same seeds again
          "scarce": (["scarce four berries, large, schooled", "scarce four berries, large, harm, schooled", "scarce four berries, large"], range(341, 349),
                     Path("runs/exp_scarce/brains_complexity.json")),
          # the same seeds again
          "calm": (["calm four berries, large, schooled", "calm four berries, large, quarter mutation, schooled", "calm four berries, large"], range(341, 349),
                   Path("runs/exp_calm/brains_complexity.json")),
          # "graduates": the first cells come from round M23's schooled lineages after 90,000 steps of the calm world
          "graduates": ([f"calm four berries, large{x}, graduates" for x in (", kept senses, more rewiring", ", kept senses", "")], range(341, 349),
                        Path("runs/exp_graduates/brains_complexity.json")),
          # "veterans": the first cells come from round M24's lineages with kept senses after another 90,000 steps
          "huge": ([f"calm four berries, {x}, kept senses, veterans" for x in ("huge", "large")], range(341, 349), Path("runs/exp_huge/brains_complexity.json"))}
WORLDS, SEEDS, OUT = ROUNDS[sys.argv[2] if len(sys.argv) > 2 else "full"]
MOMENTS, N_WORLDS = [30_000] if sys.argv[2:] == ["one-parent"] else [30_000, 60_000, 90_000] if sys.argv[2:] in (["longer"], ["four-berries"], ["scarce"], ["calm"], ["graduates"], ["huge"]) else [30_000, 60_000] if sys.argv[2:] in (["seasons"], ["short-winters"], ["cold-places"]) else [12_000, 30_000], 12


def school(seed: int, new=("warmth",)) -> list:
    """Cells that have evolved with day and night, and now have new senses too. No wire leads there yet."""
    with np.load(f"runs/exp_longer/natives_{seed}.npz") as f:
        found = [Genomes(**{k: f[f"{s}/{k}"].astype(np.float32) if f[f"{s}/{k}"].dtype == np.float16 else f[f"{s}/{k}"]
                            for k in Genomes.__dataclass_fields__}) for s in ("grazer", "hunter")]
    for g in found:
        g.acuity[:, [SENSORS.index(s) for s in new]] = 1
    return found


def graduates(seed: int, all_senses: bool) -> list:
    """Cells of round M23 that know A and B. Many have lost senses: with all_senses they get every one that exists here back, not wired yet."""
    cfg = replace(EcoConfig(), **CONDITIONS["calm four berries, large"])
    with np.load(Path("runs/lineages") / f"{_key(cfg, seed, 90_000, 'schooled')}.npz") as f:
        found = [Genomes(**{k: f[f"{s}/{k}"] for k in Genomes.__dataclass_fields__}) for s in ("grazer", "hunter")]
    for g in found * all_senses:
        for k in (SENSORS.index(s) for s in cfg.only_senses):
            lost = g.acuity[:, k] == 0          # wires to a lost sense lie dormant, scrambled by now, and would confuse the cell
            for w in (g.w_in, g.gate, g.reflex):
                w[lost, :, k] = 0
            g.acuity[:, k] = 1
    return found


def veterans(seed: int) -> list:
    """Cells of round M24, with kept senses."""
    cfg = replace(EcoConfig(), **CONDITIONS["calm four berries, large, kept senses"])
    with np.load(Path("runs/lineages") / f"{_key(cfg, seed, 90_000, 'graduates')}.npz") as f:
        return [Genomes(**{k: f[f"{s}/{k}"] for k in Genomes.__dataclass_fields__}) for s in ("grazer", "hunter")]


def lineage(job) -> dict:
    """One lineage at several moments: how much is lost without the neurons, memory, learning or whole brain?"""
    condition, seed, moments, n_worlds = job
    start = [x for x in ("schooled", "graduates", "veterans") if condition.endswith(", " + x)]
    name = condition.removesuffix(", " + "".join(start))
    cfg = replace(EcoConfig(), **CONDITIONS[name])
    small = replace(EcoConfig(), **CONDITIONS[TESTED_IN.get(name, name)])
    half_way = Path("runs/lineages") / f"{_key(cfg, seed, moments, n_worlds, 'complexity', *start)}.pkl"
    half_way.parent.mkdir(parents=True, exist_ok=True)
    if half_way.exists():
        world, row, past = pickle.loads(half_way.read_bytes())          # only ever written below
    else:
        first = {"schooled": lambda: school(seed, set(cfg.only_senses) - set(FEW_SENSES["only_senses"])),
                 "graduates": lambda: graduates(seed, not cfg.sense_sd), "veterans": lambda: veterans(seed), "": lambda: None}["".join(start)]()
        world, row, past = World(cfg, seed, first), {"condition": condition, "seed": seed}, []

    def keep():
        half_way.with_suffix(".new").write_bytes(pickle.dumps((world, row, past)))
        os.replace(half_way.with_suffix(".new"), half_way)

    for m in moments:
        if str(m) in row:
            continue
        while world.t < m:
            world.step()
            if world.t % 1000 == 0:
                past.append(world.summary())
            if world.t % 2000 == 0:
                keep()
        g, h = (world.genes[r[world.alive[r]]] for r in world.ranges)
        _keep(Path("runs/lineages") / f"{_key(cfg, seed, m, *start)}.npz", (g, h))      # brains, for later tests
        mean = lambda a, b: [float(v) for v in np.mean(
            [contest((small, k, a, b, True, ((), ()))) for k in range(n_worlds)], 0)]
        whole = mean(g, h)
        found = {"food": whole[0], "kills": whole[2], "shell food": whole[3]}
        for part in ("neurons", "memory", "brain"):
            less = mean(without(g, part), h)
            found |= {f"food without {part}": less[0], f"shell food without {part}": less[3],
                      f"kills without {part}": mean(g, without(h, part))[2]}
        less = mean(without(g, "learning"), h)
        found |= {"food without learning": less[0], "shell food without learning": less[3]}
        for name, x in (("grazer", g), ("hunter", h)):
            found |= {f"{name} neurons": float(x.size.mean()), f"{name} most neurons": int(x.size.max()),
                      f"{name} wires": float(x.wires.mean())}
        found |= {f"past {k}": float(np.mean([r[k] for r in past])) for k in (
            "grazers", "hunters", "grazer_rescued", "hunter_rescued", "grazer_lifespan")}
        row[str(m)], past = found, []
        keep()
    half_way.unlink()
    return row


def run(seeds=SEEDS, moments=MOMENTS, n_worlds=N_WORLDS, out=OUT):
    done = json.loads(out.read_text()) if out.exists() else []
    have = {(r["condition"], r["seed"]) for r in done}
    out.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as pool:
        jobs = [pool.submit(lineage, (c, s, list(moments), n_worlds)) for c in WORLDS for s in seeds if (c, s) not in have]
        for f in as_completed(jobs):
            done.append(f.result())
            out.write_text(json.dumps(sorted(done, key=lambda r: (r["condition"], r["seed"])), indent=1))
            logging.info("%d of %d: %s, %d", len(done), len(WORLDS) * len(seeds), done[-1]["condition"], done[-1]["seed"])


def table(out=OUT):
    done = json.loads(out.read_text())
    for m in sorted({k for r in done for k in r if k.isdigit()}, key=int):
        print(f"\nStep {m}: mean of lineages ± standard error")
        for c in WORLDS[::-1]:
            rows = [r[m] for r in done if r["condition"] == c]
            if not rows:
                continue
            x = lambda k: np.array([r[k] for r in rows])
            show = lambda v: f"{v.mean():.3g} ± {v.std(ddof=1) / len(v)**.5:.2g}" if len(v) > 1 else f"{v[0]:.3g}"
            print(f"{c} ({len(rows)})")
            for who, what in (("grazer", "food"), ("grazer", "shell food"), ("hunter", "kills")):
                if what not in rows[0] or not x(what).any():
                    continue
                whole = x(what)
                print(f"  {who}s: neurons {show(x(who + ' neurons'))}, wires {show(x(who + ' wires'))}, {what} {show(whole)}")
                if what == "shell food":
                    print(f"    share of all food, per lineage: {' '.join(f'{v:.0%}' for v in whole / x('food'))}")
                for part in ("neurons", "memory", "learning", "brain"):
                    if what + " without " + part in rows[0]:
                        less = x(what + " without " + part)
                        print(f"    without {part:9} {show(less)}   lost {show(whole - less)}, "
                              f"at least 15 % in {(less <= .85 * whole).sum()} of {len(rows)}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    {"run": run, "table": table}[sys.argv[1]]()
