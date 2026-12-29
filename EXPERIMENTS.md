# Experiment log

What was tried, what happened, and what it changed. Failures are kept on purpose.
In "brain-only" contests all cells get the same body and no enzymes.

| Round | Change | Outcome |
|---|---|---|
| 1 | Hunters with evolving brains, bodies and enzymes | Hunters could not live off prey; bites and meat made more rewarding |
| 2 | New neurons start as copies; learning-rate gene | Copying is exactly neutral. Hunters now overhunted; grazers needed rescuing |
| 3 | Larger world, costlier hunting and speed | Populations hit their caps, where births stopped and evolution stalled |
| 4 | At the cap a newborn replaces a random cell | Exposed a bug: crowded cells used more toxin than existed, a free energy source |
| 5 | Molecules strictly conserved, with a test | Both species coexist in most runs. Used for the experiment below |

Quantitative results from rounds 1 to 4 are not used, because of the bug found in round 4.

## Do brains that can grow become better? No, not in this world
Four lineages with evolving brain size and four locked at 3 neurons, 40,000 steps each
(commit `eec55d0`). Every final grazer lineage then met every hunter lineage, brain-only.

| Lineages | Grazer food energy (each lineage) | Mean | Hunter kills (each lineage) | Mean |
|---|---|---|---|---|
| Growable | 250, 95, 306, 226 | 219 | 0.29, 0.13, 0.35, 0.31 | 0.27 |
| Locked at 3 | 335, 404, 235, 237 | 303 | 0.14, 0.39, 1.00, 0.33 | 0.47 |

* Growable brains did no better, and on average worse. With four lineages each and this much
  spread, "worse" is not established either.
* Hunter brains grew to 4 to 8 neurons in three of four lineages, with no visible benefit.
  Grazers ended at 1.5 to 5 (one lineage peaked near 10).
* Brains do improve greatly on random ones (grazers 6 to 14 times the food), but most of it
  comes within the first 10,000 steps. After that there is no steady progress.
* Removing memory changes little. Switching off lifetime learning does not hurt, and raises
  grazer food in three of four lineages.
* Hunters needed the extinction guard in seven of eight runs (5 to 517 cells added), so their results are weaker evidence.

Likely reason: the senses already point left or right to everything important, so a cell can
react well with very few neurons. Smarter cells need problems that a reflex cannot solve.
