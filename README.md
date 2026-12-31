# evolving-neural-organism-simulation

Single-celled organisms, each steered by a small recurrent neural network, live in a
2-D dish with food, light, currents, toxin and predators. They divide with small
mutations. There is no training loop with a loss and no fitness score: brains that
gather enough energy to divide simply leave more copies ("neuroevolution").

    pip install -r requirements.txt
    python -m microbe --out runs/mine train --steps 60000 --seed 1   # about 4 min
    python -m microbe --out runs/mine evaluate                       # about 1-2 min
    python -m microbe --out runs/mine view                           # writes viewer.html
    python -m pytest

Open `runs/mine/viewer.html` in any browser.

## The organism
| Part | What it does |
|---|---|
| 13 sensors | Two front receptors (left, right) for food scent, sugar scent, toxin, predator scent and light; change in food scent over time; spin of the water; own energy |
| 8 hidden neurons | Fed by the sensors and by their own previous state (short-term memory) |
| 2 motors | Thrust and turn |
| Genome | 194 network weights, a top-speed gene (fast costs more energy) and a colour gene with no effect, which only shows family ties |

## The world (edges wrap around)
* **Food** grows mostly in lit water, drifts with the current and gives off scent.
* **Sugar** is rare, worth three food particles, has its own scent and forms in dark water.
* **Toxin** seeps from four wandering sources: mild far away, deadly close by.
* **Strong light burns**, and the middle of a light patch is also where most food grows.
* **Dead cells** leave food behind, unless they were eaten.
* **Predators** follow fixed rules: chase the nearest cell in sight, then digest. They do not evolve.
* **Currents** carry cells, food, predators and every scent.
* A cell divides at 40 energy, sharing it with its offspring. Upkeep rises with age.
* Below 30 cells an *extinction guard* adds new ones. `rescued` in `history.csv` counts them.

## The ecosystem: two species in an arms race
`ecosystem/` builds on the same water. Grazers and hunters both evolve their brain (including
its size), body (speed, spike, armour) and enzymes that can turn toxin into food step by step.
Both can collect material and build structures. Results, including failures, are in
[EXPERIMENTS.md](EXPERIMENTS.md).

    python -m ecosystem --out runs/eco train --steps 12000 --seed 1
    python -m ecosystem --out runs/eco evaluate
    python -m ecosystem --out runs/eco view                          # writes viewer.html
    python -m ecosystem --out runs/cmp compare runs/a runs/b         # contests between runs

Cells also shelter in nests that only serve their family, call to each other, and can learn by
taste, since two kinds of berries keep swapping between food and poison. Cold water drains
energy, nests keep cells warm, and pain lingers and teaches. Food grows in dense blooms
that come and go, and a bite must be aimed. Senses,
connections and the pace of neurons evolve and cost energy, and a dividing cell can give its
child genes of a neighbour. To test whether each of these matters:

    python -m ecosystem --out runs/exp experiment                    # full world and controls
    python -m ecosystem --out runs/exp selection                     # abilities, within one world
    python -m ecosystem --out runs/exp senses                        # which senses are kept?
    python -m ecosystem --out runs/exp rivalry --controls "full wiring" "fast neurons"
    python -m ecosystem --out runs/exp brains                        # cells with and without brain
    python -m ecosystem.implant --help                               # hand-made brains join a living world
    python -m ecosystem.danger --setting bite_power --values 0 6 12  # when does learning pay?
    python -m ecosystem.descent                                      # do cells beat their own ancestors?
    python -m ecosystem.timeshift                                    # grazers meet hunters of the past and future
    python -m ecosystem.clues                                        # which senses do cells find food with?
    python -m ecosystem.drift                                        # how much of evolution is luck?
    python -m ecosystem.minds                                        # do learners beat cells born with a taste?

With `learn_everything` a cell learns not only about berries: any smell that stands out while it feeds or
gets hurt gains or loses value.

Two animations, each with an `index.html` and its data: `python -m ecosystem.nose_replay runs/one_nose` and
`python -m ecosystem.shell_replay runs/shell_replay` (evolves the cells first, about half an hour).

### Running experiments on your own computer
Python 3.10 or newer and NumPy are enough. On a Mac:

    git clone https://github.com/cavart28/evolving-neural-organism-simulation.git
    cd evolving-neural-organism-simulation
    git switch wiring                                                # the newest experiments
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1                # one core per world
    python3 -m ecosystem bench                                       # speed, in under a minute
    caffeinate -i python3 -m ecosystem --out runs/exp17 brains --first-seed 261 --condition shells

`caffeinate -i` keeps the Mac awake; leave the lid open and the charger connected. Experiments use every core;
`--workers 6` leaves some free. The same seed gives the same life only on the same kind of computer: tiny
rounding differences grow, so compare averages over seeds, not single runs.

Single controls: `train --fixed-brains` or `train --condition "even food"`.

## Files
In `microbe/`: `config.py` every parameter · `brain.py` network and mutation · `environment.py` water, food,
chemicals · `simulation.py` senses, life, death · `evaluate.py` controlled tests ·
`recorder.py`, `viewer.html` replay

## Does toxin avoidance really evolve?
Yes. `evaluate` includes a test with toxin made harmless, so exposed cells are not simply
removed by death. Evolved cells still choose cleaner water, and stop doing so when their
toxin sense is blocked. (In the first version of the world toxin was too weak: fewer cells
died of it only because they were well fed.)

## Reference results
`runs/harsh1` to `runs/harsh3` belong to the current world. `runs/seed1` to `runs/seed3` are from
the first, milder world: their brains have fewer sensors and only run with commit `3cc4c20`.
Each folder holds one run (60,000 steps for `harsh`, 40,000 for `seed`):

* `genomes.npz` brains and top speeds of all living cells at the start, at 1/20, at 1/4 and at the end of the run
* `history.csv` population, lifespan, meals and causes of death over time
* `evaluation.json` controlled tests, as [mean, standard error]
* `config.json` seed and settings

`evaluate` works on these directly. `view` also needs the recorded clips, which are too
large to keep here: recreate them with `train --seed 1` (or 2, 3) into the matching `harsh` folder.
