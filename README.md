# evolving-neural-organism-simulation

Single-celled organisms, each steered by a small recurrent neural network, live in a
2-D dish with food, light, currents, toxin and predators. They divide with small
mutations. There is no training loop with a loss and no fitness score: brains that
gather enough energy to divide simply leave more copies ("neuroevolution").

    pip install -r requirements.txt
    python -m microbe --out runs/mine train --steps 40000 --seed 1   # about 2-3 min
    python -m microbe --out runs/mine evaluate                       # about 1-2 min
    python -m microbe --out runs/mine view                           # writes viewer.html
    python -m pytest

Open `runs/mine/viewer.html` in any browser.

## The organism
| Part | What it does |
|---|---|
| 11 sensors | Two front receptors (left, right) for food scent, toxin, predator scent and light; change in food scent over time; spin of the water; own energy |
| 8 hidden neurons | Fed by the sensors and by their own previous state (short-term memory) |
| 2 motors | Thrust and turn |
| Genome | 178 network weights, a top-speed gene (fast costs more energy) and a colour gene with no effect, which only shows family ties |

## The world (edges wrap around)
* **Food** grows mostly in lit water, drifts with the current and gives off scent.
* **Toxin** seeps from four wandering sources and drains energy.
* **Predators** follow fixed rules: chase the nearest cell in sight, then digest. They do not evolve.
* **Currents** carry cells, food, predators and every scent.
* A cell divides at 40 energy, sharing it with its offspring. Upkeep rises with age.
* Below 30 cells an *extinction guard* adds new ones. `rescued` in `history.csv` counts them.

## Files
`config.py` every parameter · `brain.py` network and mutation · `environment.py` water, food,
chemicals · `simulation.py` senses, life, death · `evaluate.py` controlled tests ·
`recorder.py`, `viewer.html` replay

## Reference results
`runs/seed1` to `runs/seed3` hold three finished runs of 40,000 steps:

* `genomes.npz` brains and top speeds of all living cells at steps 0, 2,000, 10,000 and 40,000
* `history.csv` population, lifespan, meals and causes of death over time
* `evaluation.json` controlled tests, as [mean, standard error]
* `config.json` seed and settings

`evaluate` works on these directly. `view` also needs the recorded clips, which are too
large to keep here: recreate them with `train --seed 1` (or 2, 3) into the same folder.
