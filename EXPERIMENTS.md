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

## Do cells build structures because it helps them? Hinted at, not shown
Both species can collect material and build: grazers mud walls, hunters webs. Each world was
paired with a control in which structures are *inert*: they can be built but do nothing.
Four seeds per condition.

| Test | Mud when structures work | Mud when inert |
|---|---|---|
| Building nearly free, 24,000 steps (mean of last 12,000) | 2068, 955, 3100, 641 | 2778, 2917, 2506, 184 |
| Cost on the strength of the build signal, 12,000 steps | 1276, 1387, 2918, 1403 | 2348, 2627, 1723, 1939 |
| Weak signals ignored, cost per unit moved, 12,000 steps | 2009, 833, 1635, 8 | 417, 480, 2253, 401 |

* A first look at one seed after 4,000 steps suggested strong selection for building (2221
  against 522). With more seeds and steps that disappeared: a reminder not to trust one run.
* In the first two tests most mud came from jittery motor signals, not from decisions.
* With the final rules, three of four working worlds build a lot, against one of four inert
  ones, and 51% of grazers against 25% live inside mud. That points the right way, but four
  seeds are too few to call it.
* Nearly all mud has several builders, in both conditions, so that is not evidence of teamwork.
* Webs stay rare. There is no sign yet that hunters use them to hunt.

Structures belong to nobody, so a cell that pays to build shelters its competitors as well.
Building should pay more when the builder or its relatives are the ones who benefit.

## Reference run with structures (`runs/structures1`, seed 1, 12,000 steps)
* Grazers grew to about 10 neurons and hunters to about 7.
* Brain-only, removing the grazers' memory cuts their food from 188 to 107 (standard errors
  12 and 9). In the four earlier growable lineages it made little difference. This is one
  lineage, so it is a lead to follow up, not a result.
* Switching off lifetime learning again raises grazer food (258). The learning rule needs
  rethinking: it seems to disturb good inherited behaviour.
* Hunter brains were best at step 3,000 (0.81 kills against the final grazers) and got worse
  after that (0.34).

## Is toxin really avoided in the one-species world? Yes
Full runs `harsh1` to `harsh3`, 60,000 steps, toxin made harmless for the test. Toxin met,
relative to the average in the water: random 1.29; evolved 0.54, 0.47, 0.46; evolved with the
toxin sense blocked 0.90, 0.95, 0.97.

## Round 6: family nests, pulsing scent, calls, learning by trial and error
Five seeds, 12,000 steps, the full world against controls that each lack one feature
(`runs/exp1`). Predictions, written down before the results were seen:

1. **Family nests:** more mud and more grazers inside it than with public or inert walls.
2. **Pulsing scent:** removing memory costs grazers more food than it does with steady scent.
3. **Calls:** deafening the final cells makes them worse. Otherwise calls carry no useful
   information.
4. **Learning:** the learning gene becomes positive in most runs, and removing learning no
   longer raises food as it did with the old rule.

A prediction counts as supported only if it holds in at least four of five seeds.

### Outcome of round 6 (`python -m ecosystem --out runs/exp1 report`)
| Prediction | Seeds in favour | Verdict |
|---|---|---|
| Family nests: more grazers inside mud than with public walls / with inert walls | 3 / 3 of 5 | Not supported |
| Pulsing scent: memory matters more than with steady scent | 2 of 5 | Not supported |
| Deaf cells do worse: grazers / hunters | 4 / 1 of 5 | Grazers barely (losses 27, 32, 3, -7, 24%), hunters no |
| Learning gene becomes positive: grazers / hunters | 2 / 1 of 5 | Not supported |
| Removing learning no longer raises grazer food | 1 of 5 | Not supported |

The comparison itself is weak: within one condition the number of grazers ranges from 91 to 499,
depending on whether hunters happened to establish. Such swings hide moderate effects. The next
test therefore puts both kinds of cell in the same world.

## Round 7: selection test in a shared world
Half of each species inherits the loss of one ability, chosen at random, and both halves then
live, compete and reproduce in one world for 1,500 steps (`python -m ecosystem selection`).
The share that still has the ability measures what it is worth; "nothing" is a placebo.
Six new lineages, six worlds each. Set in advance: an ability counts as useful (or harmful)
if the share is on the same side of 0.5 in at least five of six lineages and its mean is more
than two standard errors from 0.5. With ten comparisons, one borderline hit may be chance.

### Outcome of round 7 (`runs/exp2`)
Share of cells that still have the ability after 1,500 steps, mean of six lineages ± standard
error. 0.5 means it makes no difference.

| Ability | Grazers | Hunters |
|---|---|---|
| nothing (placebo) | 0.52 ±0.05 | 0.52 ±0.04 |
| memory | **0.67 ±0.07, useful** | **0.33 ±0.05, harmful** |
| learning | **0.30 ±0.03, harmful** | 0.47 ±0.05 |
| hearing calls | 0.59 ±0.07 | 0.42 ±0.06 |
| calling | 0.60 ±0.06 | 0.50 ±0.03 |
| building | 0.45 ±0.05 | 0.48 ±0.03 |

Bold results meet the criterion set in advance. Grazers use their memory. The harm from
learning is the clearest result of all (six of six lineages). The value of hearing calls seen
in round 6 was not confirmed, and building still does not pay.

## Round 8: why does learning hurt?
Exploratory (`python -m ecosystem.tune_learning`, `runs/exp3`): brains evolved without learning
get several versions of the rule. "Variation only" varies the actions without learning from
them, which separates the cost of trying things out from the effect of what is learnt. The best
version must be confirmed on new lineages before it counts.

### Outcome of round 8
Share of grazers with learning after 1,200 steps (0.5 = no effect): as it is 0.32, with the
opposite sign 0.33, variation without learning 0.42, small variation 0.36, long trace 0.32,
both 0.30, gentle 0.47. No version helped. Part of the harm is the cost of trying things out.
The rest is that whatever was learnt was noise: learning backwards was just as bad. The code
for this test is in the history (`ecosystem/tune_learning.py`); the rule itself is gone too.

## Round 9: a world in which there is something to learn
Learning pays when the world changes too fast for evolution and slowly enough for a lifetime.
Now berries of two scents grow in patches. One kind feeds, the other poisons, and they swap
roles at random moments, every 1,000 steps on average (a grazer lives about 200). A cell
remembers how each kind turned out and senses the scents weighted by that experience.

The world was adjusted twice before this test, by looking at how many berries are eaten and
whether both species survive. Without learning, grazers also eat 60-80% good berries, so that
share alone proves nothing. The selection test decides, with the criterion of round 7 on six
new lineages (`runs/exp4`). Predictions:

1. Grazers with learning win when berries swap roles.
2. Their advantage is smaller when berries never swap ("constant berries"), because evolution
   can then build the preference in.
3. Hunters eat no berries, so learning makes no difference to them.

### Outcome of round 9 (`runs/exp4`)
| Ability | Grazers | Hunters |
|---|---|---|
| nothing (placebo) | 0.47 ±0.06 | 0.47 ±0.05 |
| memory | 0.58 ±0.07 | 0.56 ±0.07 |
| learning | 0.51 ±0.06 | 0.48 ±0.05 |
| hearing calls | **0.62 ±0.05, useful** | 0.48 ±0.02 |
| calling | **0.63 ±0.06, useful** (just) | 0.46 ±0.06 |
| building | 0.46 ±0.04 | 0.40 ±0.05 |
| learning, berries never swap | 0.53 ±0.06 | 0.50 ±0.03 |

1. **Not supported:** learning no longer harms grazers (0.30 before, 0.51 now), but it does not
   help them either.
2. **Not supported:** learning is worth the same whether berries swap or not.
3. Consistent: learning makes no measurable difference to hunters.

Not predicted: grazers profit from calling and from hearing calls. Round 7 showed the same
direction in a different world without reaching the criterion. As both hits only just pass, and
many abilities were compared, this needs one more confirmation. Neither the benefit of memory to
grazers nor its harm to hunters from round 7 reached the criterion here.

The placebo varies between 0.33 and 0.68 per lineage, so this test only finds large effects.
## Round 10: cold and pain
Temperature varies from place to place (drifting warm springs) and with the seasons. Cold
drains energy, and nests of the own family keep cells warm. Pain is no longer a mere reading
of the damage: it rises steeply with harm, lingers, and is the "punishment" in learning. A cell
that feels no pain remembers which berry was good, but not which was bad. Sensitivity to pain
is heritable and free.

Selection test with the criterion of round 7, six new lineages (`runs/exp5`). Predictions,
written down before the run:

1. Grazers that feel pain outcompete grazers that do not.
2. Building pays for grazers now that nests keep them warm.
3. Without cold ("no cold"), building pays less than with it.

## Round 11: senses that evolve
Until now every cell had every sense for free. Now a cell has only some of the senses, each
with a heritable acuity. Sharp senses are less noisy but cost energy. Senses can be gained and
lost. Four phantom senses carry only noise and show what evolution keeps by accident.
A sense counts as kept on purpose in a species if it is sharper than the sharpest phantom of the
same lineage in at least seven of eight lineages (`runs/exp6`, `python -m ecosystem senses`).

Why does learning not pay? In the same world, half of the cells are born knowing which berry is
good at every moment ("perfect knowledge"), at no cost, and compete with cells that must learn.

Predictions, written down before the run:

1. Grazers keep a food sense (food level or left-right) on purpose, and hunters a sense of prey.
2. At least one sense is kept by one species and not by the other.
3. Perfect knowledge wins clearly in grazers. If it does not, the brains fail to use what they
   know, and the problem is not the learning.

Change of plan before any result was seen: round 10 was stopped because it would have run out of
time. Its predictions 1 and 2 are tested together with round 11, in the world with evolving
senses, on the same eight lineages. An ability counts with at least seven of eight lineages on
the same side and a mean more than two standard errors from 0.5. Prediction 3 of round 10 is
only tested if building turns out to pay.

Result: most predictions failed (`runs/exp6`, seeds 51-58, 12,000 steps).

| Ability | Grazers: share after 1,500 steps | Hunters |
|---|---|---|
| nothing (placebo) | 0.43 ± 0.06 | 0.51 ± 0.03 |
| perfect knowledge of the berries | 0.58 ± 0.06 | 0.49 ± 0.05 |
| learning | 0.47 ± 0.06 | 0.55 ± 0.07 |
| feeling pain | 0.46 ± 0.03 | 0.47 ± 0.05 |
| building | 0.48 ± 0.05 | 0.50 ± 0.05 |
| calling | 0.52 ± 0.05 | 0.44 ± 0.04 |
| hearing calls | **0.58 ± 0.02** | 0.57 ± 0.05 |
| memory | 0.47 ± 0.03 | 0.50 ± 0.02 |

- Prediction 1 failed. No sense met the criterion in either species. The best grazer sense, food
  left-right, was sharper than every phantom in 4 of 8 lineages, and so were the best hunter senses.
- Prediction 2 failed, because no sense was kept on purpose at all.
- Prediction 3 failed. Knowing the good berry won in 6 of 8 lineages, but not clearly.
- Feeling pain and building do not pay either.
- Only hearing calls in grazers met the criterion, in 8 of 8 lineages. One hit among 14 tests
  could be luck, but rounds 7 and 9 pointed the same way (9 of 12 lineages).
- Calling, which just met the criterion in round 9, did not do so again.

Two readings are possible, and this round cannot tell them apart. Either brains barely use their
senses in this world, or acuity is a poor measure: a dull sense is noisy but still works, so there
may be little pressure to sharpen it. A direct test is to blind half of the cells.

## Round 12: evolving wiring and slow neurons
So far every neuron was connected to every sense, neuron and motor. Now the connections evolve:
they are gained and lost equally often and cost energy. Each neuron also has a heritable pace.
A slow neuron renews only part of its activity per step, and so holds on to the past.

Lineages from the full world meet lineages that evolved with full wiring, or with only fast
neurons, in one world, starting half and half (`python -m ecosystem rivalry`, `runs/exp7`).
Eight pairs. The criterion is seven of eight pairs on one side and a mean more than two
standard errors from 0.5. The pairs are independent lineages, so luck during evolution counts
as noise. Full wiring pays for all its connections in this contest, so a win of evolved wiring
may come from thrift rather than from better decisions.

Predictions, written down before the run:

1. Evolved wiring beats full wiring in both species.
2. Lineages with slow neurons beat lineages with only fast neurons in grazers, as scent pulses
   make memory useful.

Result: both predictions failed, and the test says little (`runs/exp7`, seeds 61-68).

| Full world against lineages with | Grazers: share | Hunters: share |
|---|---|---|
| full wiring | 0.58 ± 0.12 | 0.45 ± 0.14 |
| only fast neurons | 0.49 ± 0.10 | 0.49 ± 0.11 |

Single pairs went from 0.00 to 0.97. How lucky a lineage was matters far more than how its brain is
allowed to evolve. Eight pairs cannot show a moderate effect. It also means that most lineages
are far from the best that this world allows: good solutions arise in one and are missing in others.

## Round 13: is it worth sensing anything at all?
Before adding more senses, the basic question: half of each species goes blind (all senses
silent), or loses one group of senses, and competes with the other half as in round 7. Same eight
lineages of the full world as round 12, same criterion as round 11 (`runs/exp7`). Groups: food
(food, sugar, digestible molecules, berries, learnt scent), danger (rival, vibration, toxin, light,
warmth, pain) and company (own kind, calls, structures). Losing a sense saves nothing: the
cell still pays for it.

Predictions, written down before the run:

1. Total blindness loses clearly in both species. If not, this world does not reward brains, and
   the world has to change before new senses or neurons can matter.
2. Losing the food group costs grazers more than losing the danger group.
3. Losing the food group does not matter to hunters. Losing the danger group, which holds
   their prey senses, does.

Result (`runs/exp7`):

| Lost sense | Grazers: share of cells that kept it | Hunters |
|---|---|---|
| nothing (placebo) | 0.41 ± 0.04 | 0.51 ± 0.03 |
| all senses | **0.87 ± 0.05** (8 of 8) | 0.72 ± 0.08 (6 of 8) |
| food group | **0.77 ± 0.08** (7 of 8) | **0.39 ± 0.05** (1 of 8) |
| danger group | 0.59 ± 0.07 | 0.60 ± 0.06 |
| company group | 0.56 ± 0.07 | 0.61 ± 0.07 |

- Prediction 1 held for grazers: the world does reward sensing. Blind hunters lost on average, but
  not in enough lineages.
- Prediction 2: the food group cost grazers more on average, 0.77 against 0.59.
- Prediction 3 was wrong in an interesting way. Food senses do matter to hunters: they do harm. Hunters
  without them did better in 7 of 8 lineages. They cannot eat what these senses report, but their
  brains respond to it. Losing the danger group did not matter clearly.
- So round 11's acuity was a poor measure. Senses can be useful without being kept sharp.

### A weakness of the selection test, found here
The placebo grazers ended at 0.41, and at 0.43 in round 11. To check for a bias, the placebo was run
on the same worlds with the two halves swapped. Each result was the exact mirror image, so
the test is not biased. But the founders that happen to be in one half decide much of the outcome
(standard deviation about 0.3 per world), and the halves were drawn with the same random
seeds for every ability. Errors were therefore shared between the abilities of a round, and between
rounds 11 and 13 in part. From now on every world is run twice with the halves swapped, which
cancels most of this luck. Results near the criterion in rounds 7 to 13 should be read with care.

## Round 14: gene exchange, and the main tests again without founder luck
Round 12 showed that lineages differ enormously: good solutions arise in one line and die out in
others. Until now two good traits in different cells could never come together. Now a dividing
cell can give its child genes of the nearest neighbour of its species: every neuron (whole, with its
connections), sense, enzyme and body trait comes from either parent. How often a cell does
so is heritable and free. The mixing gene itself always comes from the mother, so it spreads only
if mixed children do better.

Two tests (`runs/exp8`). Rivalry: 24 pairs of lineages, evolved with and without mixing (seeds
71-94). Nobody mixes during the contest, so it compares what evolution has made. A win needs
18 of 24 pairs on one side and a mean more than two standard errors from 0.5. Selection: eight of
these lineages, every world run twice with the halves swapped, criterion as in round 11.

Predictions, written down before the run:

1. Lineages that evolved with mixing beat lineages without it, in both species.
2. In the selection test, mixing itself is neutral: 1,500 steps are too short for its benefit.
3. Hearing calls still helps grazers, and food senses still harm hunters, with smaller errors.
4. Memory, learning and pain still show no clear benefit.

### The world changes: hunters that can live on their own
In about one lineage in five, hunters sat at the minimum of 10 and were kept alive by the extinction
guard. So few cells evolve by luck, which weakens every test of hunters so far. Settings were
compared by survival only, not by any result about brains (6,000 steps; the last 4,000 count):

| Setting | Seeds | Hunters, mean per seed | Hunters added by the guard |
|---|---|---|---|
| before | 1-3 | 14, 36, 94 | 92, 7, 0 |
| before | 4-7 | 16, 90, 13, 16 | 32, 0, 74, 30 |
| a kill gives 20 energy instead of 12 | 1-3 | 80, 138, 53 | 11, 0, 15 |
| the same | 4-7 | 84, 98, 28, 87 | 0, 0, 12, 0 |
| a kill gives 30 | 4-7 | 88, 60, 127, 63 | 3, 3, 0, 0 |
| a kill gives 20, division at 45 instead of 60 | 4-7 | 88, 97, 145, 100 | 0, 0, 0, 0 |

The last setting is used from now on. It also gives hunters about 1.7 times as many generations.

Change of plan, made before any selection result of round 14: the rivalry of round 14 runs in the old
world, but its selection test moves to the new one, with eight new lineages (seeds 101-108). The
predictions stay the same. The groups "all senses" and "danger senses" are added, to see
whether hunters need their senses once they are numerous enough for selection to work.
Added prediction: blind hunters now lose clearly.

Result of the rivalry (`runs/exp8/rivalry.json`), share of the lineages with mixing:

| Species | Share | Pairs won by mixing |
|---|---|---|
| grazers | 0.39 ± 0.06 | 9 of 24 |
| hunters | **0.69 ± 0.08** | 18 of 24 |

Prediction 1 held for hunters, who just met the criterion, and failed for grazers, who did rather worse
with mixing, though not enough to count. A possible reason, not tested: hunters were few in the
old world, and small populations gain most from combining the few good genes they have. Mixing can
also break up combinations that work together, and grazers may have had more of those to lose.

## A long run: brains grow, and hunters find a loophole
`runs/long1`: the world with hunters that can live on their own, seed 1, 40,000 steps (about 420
generations of grazers and 270 of hunters). One run, so these are observations, not tests.

| Step | Grazers: food per cell | Neurons, grazers / hunters | Connections, grazers / hunters |
|---|---|---|---|
| 0 | 21 ± 2 | 3 / 3 | |
| 10,000 | 89 ± 9 | 3.9 / 3.7 | 47 / 23 |
| 20,000 | 128 ± 12 | 6.0 / 5.6 | 86 / 49 |
| 40,000 | 144 ± 12 | 6.0 / 10.5 | 93 / 91 |

- Food per cell comes from contests with equal bodies. Grazer brains kept improving, but more slowly.
- For the first time brains grew clearly, although neurons and connections cost energy and are gained
  and lost equally often. Whether the added neurons do anything was not tested.
- Grazers also got better at staying alive: the final hunters kill 0.19 random grazers each, but only
  0.07 final ones. Hunters improved early on (0.03 to 0.07) and then stood still.
- Final grazers without learning found less food (97 against 144). In this run learning pays.

Why did hunters stand still? They learnt to digest toxin, which was meant as food for grazers. Toxin
gave them 7 % of their energy at step 10,000, 72 % at 20,000 and 78 % at the end. They no longer
depended on prey. From now on hunters can still neutralise toxin, but gain no energy from it
(`hunter_chemistry`). Round 14's selection test had already started in the world with the loophole.
Its lineages are 12,000 steps old, when toxin mattered less.

## Round 14, selection test with swapped halves
Share of cells with the ability after 1,500 steps, eight lineages (`runs/exp8`). Nine abilities in
two species make 18 tests, so a single hit near the criterion would mean little.

| Ability | Grazers | Hunters |
|---|---|---|
| all senses | 0.59 ± 0.12 | **0.87 ± 0.06** (8 of 8) |
| food senses | 0.60 ± 0.08 | 0.56 ± 0.06 |
| danger senses | 0.58 ± 0.08 | 0.66 ± 0.09 |
| hearing calls | 0.51 ± 0.05 | 0.58 ± 0.07 |
| gene exchange | 0.59 ± 0.06 | 0.49 ± 0.05 |
| memory | 0.56 ± 0.07 | 0.46 ± 0.03 |
| learning | 0.57 ± 0.07 | 0.46 ± 0.04 |
| pain | 0.44 ± 0.07 | 0.56 ± 0.05 |
| perfect knowledge | 0.41 ± 0.07 | 0.49 ± 0.05 |

- Prediction 2 held: gene exchange is neutral over this short time.
- Prediction 3 failed twice. Hearing calls no longer helps grazers, and food senses no longer
  harm hunters. Both earlier findings are withdrawn.
- Prediction 4 held: memory, learning and pain show no clear benefit.
- The added prediction held: blind hunters lose clearly.
- Even perfect knowledge of the berries does not help grazers, so better learning cannot help either.

## Do brains matter? A long run with hunters that need prey, and brains removed
`runs/long2`: as `long1`, but hunters gain no energy from toxin. Numbers of hunters and grazers now rise
and fall in turn. Grazers often fell so low that the extinction guard added some. Brains reached 15
neurons in grazers and 12 in hunters. Three checks show that this is not a sign of cleverness:

1. **Chance alone makes brains grow.** Gains and losses are equally likely, but a brain cannot have fewer
   than one neuron, so the average drifts upwards. A simulation without any selection gives 6.1 neurons
   after 418 generations (80 % of cells between 1 and 12) and 7.5 after 718 (2 to 15). `long1` had 6.0
   and 10.5, `long2` 15.4 and 12.1: within or close to that range. The remark in the section on `long1`
   that growth came although gains and losses are equally likely was misleading.
2. **Most neurons of hunters are not connected.** In `long2`, 1.8 of 12.1 reach a motor.
3. **Brains removed in contests with equal bodies:**

| | Grazers: food per cell | Hunters: kills per cell |
|---|---|---|
| `long1`, whole brain | 141 ± 18 | 0.075 ± 0.018 |
| `long1`, no neurons | 29 ± 5 | 0.085 ± 0.016 |
| `long2`, whole brain | 110 ± 8 | 0.177 ± 0.021 |
| `long2`, no neurons | 77 ± 5 | 0.160 ± 0.020 |

A cell without neurons can only do one thing all the time. For a hunter that is enough: swim straight
ahead and bite. Any grazer within reach and less than about 73 degrees off course is hit, and the bite
finds the nearest one by itself. Hunting needs no skill, so nothing rewards a hunter's brain. Grazers
use their brains, but in `long2` much less than in `long1`. From now on `evaluate` also tests cells
without a brain: the gap between "final" and "no brain" is the measure of how much brains matter.

## Making skill pay: aiming
The bite was narrowed so that a hunter must head for its prey. Four settings, four lineages each (seeds
201-204, 12,000 steps), final cells against the same cells without neurons, equal bodies:

| Bite hits within | Energy of a kill | Kills per hunter with / without brain, per lineage | Brain clearly better |
|---|---|---|---|
| 73 degrees (before) | 20 | 0.35/0.29, 0.27/0.28, 1.07/0.22, 0.32/0.33 | 1 of 4 |
| 26 degrees | 20 | 0.16/0.13, 0.32/0.12, 0.76/0.08, 0.19/0.05 | 3 of 4 |
| 26 degrees | 30 | 0.80/0.12, 0.15/0.10, 0.11/0.14, 0.06/0.09 | 1 of 4 |
| 14 degrees | 30 | 0.03/0.08, 0.12/0.08, 0.07/0.06, 0.08/0.07 | 0 of 4 |

26 degrees with 20 energy was chosen. Hunters are fewer there (means 23, 54, 70, 98) and two or
three of four lineages needed some help from the extinction guard. This choice was made by looking at the
outcome, so it needs a test on new lineages.

Grazers barely gained from their brains in most of these worlds: food lies everywhere, and swimming
straight finds it too. So food can now grow in small dense blooms (`n_blooms`), with the same total
amount. First a comparison of 16 and 8 blooms, and of 8 blooms with steady scent, with even food.

Result, seeds 205-208, all with the 26 degree bite:

| Food | Food per grazer with / without brain, mean of four lineages | Brain better | Hunters added by the guard |
|---|---|---|---|
| even | 104 / 63 | 4 of 4 | 75-185 |
| 16 blooms | 81 / 63 | 3 of 4 | 60-312 |
| 8 blooms | 90 / 26 | 4 of 4 | 6-121 |
| 8 blooms, steady scent | **188 / 40** | 4 of 4 | 50-257 |

- Blooms with steady scent make grazers need their brains most. Both are now the default. Pulsing scent was
  meant to reward memory, which never happened, and it makes smelling less useful.
- The 26 degree bite failed on these new lineages. With even food, hunters with a brain were no better than
  without in three of four, and all depended on the guard. The earlier choice was partly luck.
- A probable reason is that the narrow bite was all or nothing: a hunter that aims a little better still
  misses, so there is no small step that selection can reward. Now the force of a bite rises
  gradually with aim: cos(angle) to the power 4. This is compared with power 8 and power 0 (easy bites),
  and with more energy per kill (seeds 209-212).

Result (four lineages each, seeds 209-212, blooms with steady scent):

| Bite | Energy of a kill | Kills per hunter with / without brain, per lineage | Hunters added by the guard |
|---|---|---|---|
| aim power 4 | 20 | 0.15/0.13, 0.11/0.13, 0.14/0.11, **0.45/0.12** | 0, 9, 8, 0 |
| aim power 4 | 30 | **0.82/0.16**, 0.13/0.11, 0.13/0.16, 0.13/0.10 | 24, 125, 0, 85 |
| aim power 8 | 30 | 0.08/0.10, **0.20/0.03**, 0.08/0.10, **0.31/0.06** | 16, 37, 155, 0 |
| equally strong up to 73 degrees | 20 | 0.21/0.10, 0.24/0.22, 0.24/0.25, 0.27/0.25 | 0, 18, 45, 1 |

Power 4 with 20 energy keeps hunters alive almost without help and is now the default. Grazers needed
their brain in 15 of these 16 lineages. For hunters there are two kinds of lineages: some discover real
hunting and kill several times as much as without a brain (bold), the others never do.

## Round 15: do hunters discover hunting if they get more time?
Eight new lineages (seeds 221-228) in the new default world, tested after 12,000 and 30,000 steps
(`python -m ecosystem brains`, `runs/exp9`). A lineage counts as having discovered hunting if it kills at
least twice as much with its brain as without. Predictions, written down before the run:

1. Grazers find more food with their brain than without in all eight lineages, at both moments.
2. More hunter lineages have discovered hunting after 30,000 steps than after 12,000, and at least
   five of eight after 30,000.

Result (`runs/exp9`), mean of eight lineages, with / without brain:

| Step | Food per grazer | Kills per hunter | Hunting discovered | Hunters added by the guard |
|---|---|---|---|---|
| 12,000 | 236 / 47, better in 8 of 8 | 0.127 / 0.123 | 0 of 8 | 48-286 |
| 30,000 | 232 / 44, better in 8 of 8 | 0.215 / 0.128 | 1 of 8 (0.80 / 0.12) | 6-257 more |

Prediction 1 held. Prediction 2 failed: more time brought one discovery, not five. Hunters also needed
much more help than in the trial with seeds 209-212.

### Is hunting not worth learning, or just hard to find?
A hunter was wired by hand: it always swims and bites, and one neuron turns it towards the movement it
feels ("vibration left-right"). It met the evolved grazers of four lineages, six contests each:

| Hunter | Kills per hunter |
|---|---|
| evolved | 0.14 ± 0.02 |
| evolved, without brain | 0.15 ± 0.01 |
| hand-wired, feels vibration | **1.39 ± 0.04** |
| the same with a dull sense (acuity 0.2) | 1.21 ± 0.04 |
| the same with a weak connection | 0.75 ± 0.05 |
| hand-wired, follows scent | 0.58 ± 0.04 |

So skill pays tenfold, and even a poor version pays well. Evolution does not find it: the sense, its
connection to a neuron and that neuron's connection to the turn motor, with the right sign, must come
together, and only about ten hunters are searching.

## Round 16: more novelty for the search
Two changes, alone and together, on the lineages (seeds) of round 15, which serve as the control:

- *Immigrants*: when the guard adds cells, half are strangers with random genes instead of
  copies of the survivors. Help then brings new ideas, and only while a species is in trouble.
- *Wired senses*: a new sense comes connected to one random neuron. Before, it started unconnected.

Test after 12,000 steps (`runs/exp10`). Discovered means at least twice as many kills with brain as
without. Predictions, written down before the run:

1. With immigrants at least five of eight lineages discover hunting (control: 0 of 8).
2. Wired senses alone help less than immigrants.

Result (`runs/exp10`), after 12,000 steps, kills with / without brain:

| | Mean of eight lineages | Real hunting (at least 0.3 kills and twice as many as without brain) |
|---|---|---|
| control (round 15) | 0.127 / 0.123 | 0 of 8 |
| immigrants | 0.198 / 0.101 | 1 of 8 |
| wired senses | 0.150 / 0.092 | 1 of 8 |
| both | 0.130 / 0.112 | 0 of 8 |

Prediction 1 failed clearly. Prediction 2 cannot be judged: both changes gave one discovery. The rule written down
before, "twice as many as without brain", also counted three lineages with few kills: 0.07 against 0.03,
0.12 against 0, and even 0 against 0. The lower limit of 0.3 kills was added after seeing this.

### Why the search fails
All in worlds with 300 evolved grazers, 300 steps, four lineages of round 15:

- Of 1,200 random hunters 0.2 % made at least three kills. Of hand-wired ones it was 64 %.
- One hand-wired hunter among ten evolved ones took over in 3 of 8 worlds, five of them in 4 of 8.
  So it takes over a thousand strangers for one success. Lineages received dozens to hundreds.
- More frequent mutations of senses or connections, or wired senses, did not make good mutants
  more common within five generations (10-11 % with three kills in all versions, 12 % for the parents).
- Hunters did improve, but with their bodies:

| Hunter | Kills |
|---|---|
| first body, no brain | 0.38 ± 0.03 |
| first body, evolved brain | 0.41 ± 0.02 |
| evolved body, no brain | 1.13 ± 0.08 |
| evolved body, evolved brain | 1.17 ± 0.09 |
| evolved body, hand-wired brain | **3.82 ± 0.12** |

Long spikes replaced cleverness. Contests with equal bodies hid this.

## Round 17: reflexes
Steering needs a sense, a connection to a neuron that is not busy with something else, and a connection to
the turn motor. Many microbes couple receptors to movement directly. So connections can now also run
straight from a sense to a motor. They evolve, cost energy and are lost like all others. Immigrants and
wired senses stay off. Same seeds as round 15 (`runs/exp11`), which is the control.

Predictions, written down before the run. Real hunting means at least 0.3 kills in contests with equal
bodies, and twice as many as without brain (control: 0 of 8 at 12,000 and 1 of 8 at 30,000 steps):

1. At least three of eight lineages hunt after 12,000 steps, and at least five after 30,000.
2. In their own bodies, hunters kill more with their brain than without in at least seven of eight
   lineages after 30,000 steps.

Result (`runs/exp11`), eight lineages, with / without brain:

| Step | Kills, equal bodies | Kills, own bodies | Real hunting | Control: kills, hunting |
|---|---|---|---|---|
| 12,000 | 0.24 / 0.11 | 0.28 / 0.17 | 2 of 8 | 0.13 / 0.12, 0 of 8 |
| 30,000 | **0.58 / 0.12** | **0.74 / 0.26** | 4 of 8 | 0.22 / 0.13, 1 of 8 |

- Prediction 1 was missed by one lineage at each moment (2 instead of 3, 4 instead of 5). Reflexes still seem
  to help: hunting appeared more often at both moments. With eight lineages, 4 against 1 can be chance.
- Prediction 2 held: hunters in their own bodies killed more with their brain in 7 of 8 lineages, though in
  three of those by very little.
- The four hunting lineages made 0.78 to 1.23 kills, close to the hand-wired hunter (1.39, against other grazers).
- Grazers found five to six times as much food with their brain in all lineages, on average.
- Hunters still often need the guard (15-262 added between 12,000 and 30,000 steps).

## Round 18: immigrants again, now with reflexes
Good random hunters should be more common now, so strangers should bring more than in round 16. Same
seeds and moments, with half of the added cells strangers (`runs/exp12`). Control: round 17.

Prediction, written down before the run: at least five of eight lineages hunt after 30,000 steps
(control 4), and at least four after 12,000 (control 2).

(Added while round 18 was running.) **A run to look at, `runs/hunt1`**: seed 225 of round 17 again, with recording. It was picked
because its hunters learnt to hunt, so it is not typical. Hunters from each moment against the final grazers:

| Moment | Kills per hunter |
|---|---|
| first cells | 0.05 ± 0.01 |
| step 7,500 | 0.09 ± 0.02 |
| step 15,000 | 0.23 ± 0.03 |
| step 30,000 | **1.14 ± 0.06** |
| step 30,000, without brain | 0.11 ± 0.01 |

The strongest link to the hunters' turn motor is a reflex from "vibration left-right" (mean strength 1.38, the
next one 0.25): the same link that made the hand-wired hunter work. Grazers turn by a reflex from "food left-right"
(0.72). These links are the skill. Removing memory costs neither species much (hunters 1.04 against 1.14).

Result of round 18 (`runs/exp12`), kills with / without brain, equal bodies:

| Step | With immigrants | Real hunting | Control (round 17) |
|---|---|---|---|
| 12,000 | 0.23 / 0.09 | 1 of 8 | 0.24 / 0.11, 2 of 8 |
| 30,000 | 0.34 / 0.09 | 3 of 8 | 0.58 / 0.12, 4 of 8 |

The prediction failed at both moments. Immigrants stay off. In lineage 227 hunters became so good that grazers
no longer found more food with their brain than without (37 against 39).

## Round 19: a larger reserve of hunters
The guard keeps only 10 hunters alive. In so small a population a good mutant is easily lost by accident, and few
mutants are born. Here the guard keeps 40 (`min_hunters`), nothing else changes. Same seeds and moments
(`runs/exp13`), control: round 17. Copies of poor hunters are kept alive longer too, which could weaken selection.

Prediction, written down before the run: at least four of eight lineages hunt after 12,000 steps (control 2) and at
least six after 30,000 (control 4).

Result (`runs/exp13`), kills with / without brain, equal bodies:

| Step | At least 40 hunters | Real hunting | Control (round 17, at least 10) |
|---|---|---|---|
| 12,000 | **0.62 / 0.11** | 6 of 8 | 0.24 / 0.11, 2 of 8 |
| 30,000 | **0.72 / 0.11** | 6 of 8 | 0.58 / 0.12, 4 of 8 |

The prediction held at both moments. 40 is now the default. The price: the guard adds hundreds of hunters (229-839
in the first 12,000 steps), so hunters depend on this help more than before.

## Round 20: when prey can hide, does memory pay?
So far one reflex is enough to hunt, and removing memory costs little. With `stillness_hides`, a cell is felt only
while it swims. Prey that freezes vanishes from the sense hunters use most, so it should help to remember
where it was. Hunters could also lie in ambush. Eight new lineages (seeds 231-238) of the default world and of the
world with hiding (`runs/exp14`). The default world on new seeds also checks round 19. "Without memory" means
without connections among neurons and with all neurons fast.

Predictions, written down before the run:

1. In the default world at least five of eight lineages hunt after 12,000 steps.
2. With hiding fewer lineages hunt after 12,000 steps than in the default world.
3. After 30,000 steps, among lineages that hunt, losing memory costs a larger share of the kills with hiding than
   in the default world.

Result (`runs/exp14`), kills with brain / without brain / without memory, mean of eight lineages:

| World | Step | Kills | Real hunting | Kills lost without memory, hunting lineages |
|---|---|---|---|---|
| Default | 12,000 | 0.32 / 0.09 / 0.33 | 3 of 8 | 3 % |
| Default | 30,000 | 0.72 / 0.10 / 0.73 | 6 of 8 | none (2 % more kills) |
| Hiding | 12,000 | 0.33 / 0.09 / 0.35 | 4 of 8 | none (7 % more kills) |
| Hiding | 30,000 | 0.89 / 0.13 / 0.87 | 7 of 8 | 3 % |

1. Wrong. Three lineages hunted after 12,000 steps, not five. The 6 of 8 of round 19 was partly luck: both sets
   together give 9 of 16 at 12,000 steps and 12 of 16 at 30,000. The later figure did repeat (6 of 8 twice).
2. Wrong. Hiding did not make hunting rarer.
3. The direction fits, but 3 % against -2 % is far within the noise: single lineages range from -13 % to 16 %. This
   is no evidence that memory evolved.

Brains matter a lot (hunters 7 times the kills, grazers 5 to 8 times the food), but what they do is react to what they
sense now. `stillness_hides` stays off. The job was stopped by its time limit after 15 of 16 lineages; seed 238 of the
hiding world was run on its own afterwards.

## Round 21: one nose. Will memory evolve where it is known to pay?
Left-right senses and the "change" senses point to food at once, so no brain here ever needed to remember. Real
bacteria are too small to compare left with right: they compare the smell now with the smell a moment ago. With
`side_senses=False` all left-right and change senses are silent.

First a check without evolution (`python3 -m ecosystem.handmade`). Three simple grazers that smell only food were tuned
by random search with equal effort and then tested in 32 new worlds:

| Grazer | Food |
|---|---|
| One nose, reflexes only | 89 ± 5 |
| One nose, one slow neuron | **205 ± 9** |
| Two noses, reflexes (default world) | 347 ± 4 |

The slow neuron renews 12 % of its activity per step. The turn is driven by 1.2 x smell now - 1.8 x smell remembered: the
temporal comparison of real bacteria. So here memory is worth a factor of 2.3, and evolution has something to find.

Then evolution: eight lineages without side senses (`runs/exp15`, seeds 231-238, control: the default world of round 20
with the same seeds, where losing memory costs grazers nothing).

Predictions, written down before the run:

1. After 30,000 steps losing memory costs grazers at least 20 % of their food in at least four of eight lineages.
2. The loss is larger after 30,000 steps than after 12,000.
3. Hunters lose the sense they steer by, so at most two of eight lineages hunt after 30,000 steps.

Result: memory did not evolve, and worse, hardly any brain did.

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Food with brain / without brain | 53.5 / 53.4 | 54.7 / 51.9 |
| Food without memory | 54.3 | 54.9 |
| Lineages that hunt | 0 | 0 |

1. Wrong: the largest loss without memory is 13 %, and the mean is zero.
2. Wrong: there is no loss to grow.
3. Right: no lineage hunts.

With side senses, the same seeds get 4 to 30 times more food with their brain than without after 30,000 steps. With one
nose even the simple reflex that gives 89 in the hand test was not found. So having something to find is not enough.
Either evolution cannot find it, or it does pay in a contest and not in a living population. The next test tells
these apart.

## Round 21b: would evolution keep a clever brain if it had one?
`python3 -m ecosystem.implant` evolves natives for 6,000 steps, gives a tenth of the grazers a hand-made brain in
the body they have, and follows the share of their descendants for 3,000 steps (`runs/implant`, seeds 251-254, two worlds each).
A brain that makes no difference stays near 0.10. The same is done for the hand-made berry learners of round 22.

Predictions, written down before the run:

1. One nose: the remembering brain ends above 0.5 in at least three of four lineages, and above the reflex brain.
2. Berry world: the learner ends above the cell that ignores berries in at least three of four lineages.
3. The learner spreads further when children keep their mother's experience.

If 1 and 2 hold, the world rewards clever cells and the search is what fails: mutations arrive one at a time, and a slow
neuron, a learning gene or a sense alone gives nothing.

Result, share of the grazers that descend from implanted cells after 3,000 steps (0.10 at the start):

| World | Brain | Mean | Per lineage |
|---|---|---|---|
| One nose | reflex | 0.05 | 0.00 0.00 0.21 0.00 |
| One nose | memory | 0.10 | 0.00 0.00 0.38 0.00 |
| Berry world | ignores berries | 0.00 | 0.00 0.00 0.00 0.00 |
| Berry world | **learns berries** | **0.45** | 0.00 0.38 1.00 0.43 |
| Berry world, kept experience | ignores berries | 0.03 | 0.00 0.00 0.00 0.14 |
| Berry world, kept experience | **learns berries** | **0.44** | 0.47 0.67 0.33 0.31 |

1. Wrong: the remembering brain spreads at first (0.22 after 500 steps), then disappears in three of four lineages.
2. Right: the learner beats the cell that ignores berries in three of four lineages, and in all four with kept experience.
3. Wrong: kept experience makes no difference to the learner (0.44 and 0.45).

So the two failures have different causes. **Learning pays in the living berry world**; if evolution misses it there, the search is
the problem. **Memory with one nose does not pay in the living world**, although it wins the contest. Counting deaths over 600 steps (four
lineages, per 1,000 cell steps) suggests why:

| | Starved | Burned by light | All deaths |
|---|---|---|---|
| Natives | 2.3 | 1.5 | 5.8 |
| Remembering cells | 1.4 | **2.5** | 5.6 |

Food grows in the light. Cells that find it well stay there and burn, which eats up what they gain. The contest counts food
only, so it overrated them. A hand test must therefore ask for survival in a living population, not only for food. This
is a count from four lineages without error bars: a lead, not a proof.

## Round 22: learning during life, with something to lose
Earlier rounds found no benefit from learning. Two suspects: grazers live far too short to learn (46 steps on average
in `runs/hunt1`), and a child started blank. Real cells do not: when a cell splits, both halves keep its inner state. With
`keep_experience`, children keep what their mother learnt about berries and the state of her neurons.

First a check without evolution: hand-wired grazers with two noses, 8 worlds of 600 steps, without division, hunters
with random brains. Net food per grazer (bad berries subtracted):

| Grazer | Default world | "Berry world" (a third of the food, twice the berries) |
|---|---|---|
| Ignores berries | 354 ± 7 | 157 ± 6 |
| Follows every berry | 311 ± 13 | 161 ± 16 |
| **Learns which kind is good** | **470 ± 20** | **348 ± 31** |
| Is told which kind is good | 424 ± 16 | 356 ± 30 |

So learning pays even in the default world, and much more in the berry world. It was there to be found, and evolution did
not find it. What is needed is a learning gene, both berry noses or the learnt scent, and a connection from the
learnt scent to the turn. These cells live longer than evolved ones, which meet evolved hunters.

Then evolution, seeds 241-248 (`runs/exp16`): "berry world" and "berry world, kept experience". New measure: food with
and without the learning gene, among equal bodies. Every contest starts blank, for both.

Predictions, written down before the run:

1. With kept experience, losing the learning gene costs grazers at least 15 % of their food in at least five of
   eight lineages after 30,000 steps.
2. The mean loss is larger with kept experience than without.

Result of "berry world, kept experience" (`runs/exp16`):

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Food with brain / without brain | 129 / 37 | 80 / 35 |
| **Food without the learning gene** | **106**, worse in 8 of 8 | 79, worse in 4 of 8 |
| Food lost without learning, per lineage (seeds 241-248) | 35 7 0 4 5 21 12 37 % | 8 5 0 -8 -2 0 -5 11 % |
| Lineages that hunt | 6 of 8 | 6 of 8 |

For the first time learning evolved by itself: after 12,000 steps grazers of three lineages lose 21 to 37 % of their food
without it. But it does not last. After 30,000 steps no lineage loses 15 %, so prediction 1 is wrong, and grazers find less
food in general. Why is open. Hunting did not become more common, so better hunters alone do not explain it.

Result of the control "berry world", where children start blank (same seeds; the only change to the code is a faster
search for berries that gives identical results, branch `berry-control`):

| Mean of eight lineages | 12,000 steps | 21,000 steps | 30,000 steps |
|---|---|---|---|
| Food with brain / without brain | 103 / 43 | 96 / 36 | 86 / 35 |
| Food without the learning gene | 93, worse in 4 of 8 | 84, worse in 4 of 8 | 78, worse in 3 of 8 |
| Food lost without learning, per lineage | 5 -27 45 -6 19 0 -3 1 % | 0 -5 46 2 0 0 0 -1 % | 0 19 37 0 -5 0 -4 0 % |
| Lineages that hunt | 5 of 8 | 6 of 8 | 6 of 8 |

| Mean loss without learning (± standard error) | 12,000 steps | 30,000 steps |
|---|---|---|
| Children keep what the mother learnt | 15 ± 5 % | 1 ± 2 % |
| Children start blank | 4 ± 7 % | 6 ± 5 % |

Prediction 2 is wrong at the end of the run. At 12,000 steps the difference has the predicted sign, but it is no larger
than chance could make it. So kept experience is not what learning needs: lineage 243 kept its learning through all
three measurements (45, 46 and 37 %) with children that start blank.

A lead, found by looking at the data afterwards and therefore not a result: learning is found where hunters are weak.
Both conditions together, at 12,000 and 30,000 steps (each lineage counts twice):

| Kills per hunter | Measurements | Mean loss without learning | Loss of at least 15 % |
|---|---|---|---|
| below 0.35 | 12 | 15 % | 5 |
| 0.35 to 0.7 | 8 | 6 % | 2 |
| above 0.7 | 12 | -1 % | 0 |

A possible reason: what a grazer learns pays only if she lives long enough to use it. The reverse is possible too, or a
third cause. Or it lies in the measurement: grazers are tested against the hunters of their own lineage, so strong
hunters could hide learning that is still there. Round 24 separates these.

## Round 23: food that must be worked for
Until now food was swallowed by touching it, so there was nothing clever to do with it. In the world "shells", less than
half of the usual food grows, but 120 places hold hard shells with 30 energy inside. A shell opens under
repeated blows of the strike motor and heals if left alone: one cell needs 11 steps at full effort, two need 5. The
content is shared by all grazers that touch it, also by those who did not help. New senses: scent of shells (level and
left-right) and touch, which grows as the shell is about to open.

Check without evolution, hand-wired grazers, 8 worlds of 600 steps, food per grazer:

| Grazer | From shells | All food |
|---|---|---|
| Ignores shells | 0 | 198 ± 12 |
| Swims to shells | 0 | 191 ± 8 |
| Also strikes in passing | 35 | 234 ± 9 |
| Also stops until it is open | 81 | **275 ± 10** |

Unlike memory and learning, this skill can be found in small steps: each part added to the strike pays by itself.
Because of the lesson of round 21b, the skill is also tested in living populations
(`python3 -m ecosystem.implant --conditions shells --out runs/exp17`), and evolution runs with seeds 261-268
(`brains --condition shells`, `runs/exp17`).

Predictions, written down before both runs:

1. Implanted shell openers end above the cells that ignore shells in at least three of four lineages.
2. After 30,000 steps grazers get at least a fifth of their food from shells in at least five of eight lineages. (New
   measure: food from shells.)
3. Hunters gather at shells, because prey stops there: at least five of eight lineages hunt after 30,000 steps.

Result of the implant test (`runs/exp17/implant.json`; 10 % of the evolved grazers get a hand-made brain, 4 lineages of
6,000 steps, 2 worlds each):

| Share of descendants | After 500 steps | After 1,500 | After 3,000 | At the end, per lineage (seeds 251-254) |
|---|---|---|---|---|
| Ignores shells | 0.10 | 0.00 | 0.00 | 0.00 0.00 0.00 0.00 |
| **Opens shells** | 0.32 | 0.43 | **0.52** | 0.21 0.99 0.35 0.53 |

Prediction 1 is right, in four of four lineages. Opening shells is worth it in a living population with evolved hunters,
not only in a contest for food. In lineage 252 the openers replaced nearly all other grazers.

Result of evolution (`runs/exp17/brains_shells.json`):

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Food with brain / without brain | 141 / 35 | 187 / 38 |
| Food from shells with brain / without brain | 7.4 / 1.4 | 14.4 / 1.3 |
| Share of food from shells, per lineage (seeds 261-268) | 0 8 1 25 3 0 10 1 % | 0 18 0 14 2 0 1 23 % |
| Lineages that hunt | 1 of 8 | 1 of 8 |

Prediction 2 is wrong: one lineage, not five, gets a fifth of its food from shells. Three lineages (262, 264 and 268) get
14 to 23 % that way, and there the brain does it: the same cells without brain get only 3 to 13 % as much out of shells.
The other five lineages get 2 % of their food from shells or less. So evolution can find the skill, but mostly does not within 30,000
steps, although it spread at once when implanted. Lineage 267 had it (10 %) and lost most of it.

Prediction 3 is wrong too: hunting is rarer than in the default world of round 20 (6 of 8), not more common. Different
seeds, and why is open.

**How they do it.** Lineage 268, evolved again with the same seed, in 12 new worlds with equal bodies: the cells open 123 shells per
world, without a brain 4. They hammer nearly all the time, at a shell (0.76 of full effort) or not (0.71). What evolved is where
they stop: a reflex from touching a shell to the tail cuts their swimming effort from 0.84 to 0.20, and another steers
them towards the smell of shells. An animation: `python3 -m ecosystem.shell_replay runs/shell_replay`.

## Round 24: do hunters keep grazers from learning?
Follows from round 22. The strength of the hunters is now set instead of observed: "berry world, weak bites" is the berry
world with a third of the bite force (`bite_power` 2 instead of 6). Same seeds 241-248, children start blank, compared
with "berry world". New measure for both, "calm food": food with and without the learning gene among hunters without
brains, so that strong hunters cannot hide learning in the test itself.

Predictions, written down before the run:

1. With weak bites, losing the learning gene costs at least 15 % of the calm food in at least four of eight lineages
   after 30,000 steps.
2. In the normal berry world this holds for at most two of eight.

Result of "berry world, weak bites" (`runs/exp18`):

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Kills per hunter | 0.17 | 0.18 |
| Food with / without the learning gene | 104 / 96 | 152 / 114, worse without in 8 of 8 |
| Calm food with / without the learning gene | 112 / 96 | 156 / 123 |
| Calm food lost without learning, per lineage (seeds 241-248) | 39 22 -7 -6 38 4 4 -7 % | **26 36 36 -4 30 -3 6 -7 %** |
| Mean loss of calm food (± standard error) | 11 ± 7 % | 15 ± 7 % |

Prediction 1 is right, just: exactly four of eight lineages lose at least 15 %. In the mean, learning does not fade here:
three lineages have it at both moments, one gains it, none loses it. Prediction 2 needs the normal berry world with the
same measure, which is running.

Result of the normal "berry world" with the same measure (`runs/exp18`), and both worlds side by side:

| Calm food lost without learning | 12,000 steps | 30,000 steps |
|---|---|---|
| Normal bites, per lineage | -4 55 36 12 47 7 -6 0 % | -3 -4 0 -7 42 5 2 -3 % |
| Weak bites, per lineage | 39 22 -7 -6 38 4 4 -7 % | 26 36 36 -4 30 -3 6 -7 % |
| Normal bites, mean (± standard error) | 18 ± 9 % | 4 ± 6 % |
| Weak bites, mean | 11 ± 7 % | 15 ± 7 % |
| Lineages that lose at least 15 %, normal / weak | 3 / 3 | **1 / 4** |

Prediction 2 is right: one lineage of eight. So both predictions came true. Hunters do not keep learning from arising
(at 12,000 steps it is as common in both worlds), but with strong hunters two of three lineages lost it again, with weak
hunters none of three. Strong hunters did not merely hide it in the test, because calm food is measured among hunters
without brains. The numbers are small, though: 4 against 1 of 8 can be chance, and so can the difference of the means
(15 ± 7 against 4 ± 6).

Correction: seeds 241-248 do not give the same lineages as in round 22. The shells added three senses, which shifts all
random numbers. This run is therefore an independent repetition of the control of round 22, not the same run
measured again.

## Round 25: learning about everything
Until now cells could learn one thing only, which berry is good, and that was built in. With `learn_everything`, any of
15 smells and signals (food, toxin, rivals, own kind, light, structures, calls, berries, shells ...) gains or loses value
when it stands out while the cell feeds or gets hurt. Only surprise teaches: what the other smells already predict adds
nothing, and what is always there is not noticed (the rule of Rescorla and Wagner, known from conditioning in
animals). The learnt scent is the sum of all smells by their value; what to do with it is up to the evolved brain.

Check without evolution, hand-wired grazers, 8 worlds of 600 steps, net food per grazer:

| Grazer | Default world | Berry world |
|---|---|---|
| Born blank, cannot learn | 64 ± 7 | 50 ± 7 |
| **Born blank, learns the value of everything** | **278 ± 18** | **177 ± 21** |
| Born knowing food | 349 ± 7 | 149 ± 7 |
| Born knowing food, learns the value of everything | 393 ± 11 | 213 ± 16 |
| Born knowing food, learns berries only (built in) | 416 ± 19 | 359 ± 30 |

A cell that knows nothing at birth finds out during its life what food is. General learning is weaker than the built-in
kind for berries, because it also draws wrong conclusions: the smell of the own kind gets a high value, since cells gather
where food is, and bad berries among good food are not shunned.

Predictions, written down before the runs:

1. Implant test in the world "learns everything" (`runs/exp19`): cells that know food and learn end above cells that
   only know it, in at least three of four lineages. Cells born blank die out, because their short lives leave no time.
2. Evolution, seeds 271-278, "learns everything": after 30,000 steps losing the learning gene costs at least 15 % of the
   calm food in at least three of eight lineages. (In the default world, built-in learning never got there.)

Result of the implant test (`runs/exp19/implant.json`):

| Share of descendants | After 500 steps | After 3,000 | At the end, per lineage (seeds 251-254) |
|---|---|---|---|
| Born knowing food | 0.09 | 0.00 | 0.00 0.00 0.00 0.00 |
| Born blank, learns | 0.06 | 0.00 | 0.00 0.00 0.00 0.00 |
| **Born knowing food, learns** | 0.27 | **0.34** | 0.50 0.00 0.42 0.43 |

Prediction 1 is right: learners spread in three of four lineages, and cells born blank die out.

Result of evolution (`runs/exp19/brains_learns_everything.json`, seeds 271-278): the calm food lost without the learning gene
is 2 ± 2 % after 12,000 and -5 ± 2 % after 30,000 steps, and no lineage reaches 15 %. **Prediction 2 is wrong: evolution
did not find it.** Three of eight lineages hunt. Food fell again between 12,000 and 30,000 steps (calm food 285 to 223).

So for the second time a skill spreads when it is implanted, and is seldom or never found (shells: three of eight). Learning
needs three things at once: the learning gene, the sense for the learnt scent and a connection from it to the turn.
Each of them alone is useless.

## Round 26: is learning hard to find or hard to keep?
With `head_start` the first cells have the sense for the learnt scent and its connection to the turn. Their learning gene is
random as always, and mutation can take all of it away. The rest of the brain is random too. World: "berry world, learns
everything", with and without head start, seeds 281-288, `runs/exp20`.

Predictions, written down before the runs:

1. With head start, losing the learning gene costs at least 15 % of the calm food in at least five of eight lineages after
   12,000 steps, and still in at least four after 30,000 steps. (If the first holds and the second does not, learning is
   hard to keep, not only hard to find.)
2. Without head start this holds for at most two of eight lineages after 30,000 steps.

Result with head start (`runs/exp20`):

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 137 / 70 | 117 / 94 |
| Calm food lost without learning, per lineage (seeds 281-288) | 49 59 65 6 55 30 58 68 % | 0 44 1 7 70 9 11 13 % |
| Mean (± standard error) | **49 ± 7 %** | 19 ± 9 % |
| Lineages that lose at least 15 % | **7** | 2 |
| Kills per hunter, per lineage | 0.90 0.20 0.70 0.95 0.11 0.30 0.17 0.18 | 0.98 0.13 0.86 0.97 0.14 0.26 0.05 0.56 |

Prediction 1 is right for 12,000 steps (seven, expected five) and wrong for 30,000 (two, expected four). Learning is not
only hard to find, it is hard to keep. The three lineages with the most deadly hunters at the end (281, 283, 284) lose 0,
1 and 7 %. The two that kept learning (282 and 285) have weak hunters, but so have two that lost most of it.

Result without head start (same seeds, `runs/exp20`):

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 101 / 100 | 102 / 97 |
| Calm food lost without learning, per lineage (seeds 281-288) | 33 1 2 -3 -8 -6 -2 3 % | 20 11 2 13 2 8 -8 0 % |
| Mean (± standard error) | 3 ± 5 % | 6 ± 3 % |
| Lineages that lose at least 15 % | 1 | 1 |

Prediction 2 is right: one lineage of eight (expected at most two). The head start makes a very large difference after
12,000 steps (49 against 3 %) and little that is certain after 30,000 (19 ± 9 against 6 ± 3 %). Populations that start
with learning also do not end up clearly better fed (117 against 102 calm food).

## Round 27: does danger make learning worthless?
A test of the suspicion from rounds 22, 24 and 26 that does not depend on what happens to evolve. Eight populations with a
head start for learning live 6,000 steps. Then half of their grazers lose the learning gene, and both halves live on
together for 1,500 steps, with the same hunters but four strengths of bite: 0, 2, 6 (normal) and 12
(`python3 -m ecosystem.danger --out runs/exp21`).

Predictions, written down before the run:

1. The share of learners at the end falls as bites get stronger: higher with bite 0 than with bite 12 in at least six of
   eight lineages.
2. With normal bites it is still above a half on average. (If learning pays under normal hunters and is lost all the same,
   the cause is not danger.)

Result (`runs/exp21`), mean of eight lineages (seeds 291-298):

| Bite strength | 0 | 2 | 6 (normal) | 12 |
|---|---|---|---|---|
| Share of learners at the end (start: 0.50) | 0.77 ± 0.05 | 0.75 ± 0.06 | 0.83 ± 0.06 | 0.84 ± 0.04 |
| Lineages in which learners win | 8 | 8 | 8 | 8 |
| Life span of grazers, steps | 174 | 153 | 115 | 102 |

Prediction 1 is **wrong**: the share is higher without bites than with the strongest in only three of eight lineages.
Prediction 2 is right: with normal bites learners win in all eight. So the suspicion from rounds 22, 24 and 26 does not
hold: danger does not make learning worthless. The pattern across lineages there was chance or has another cause.
(Lives are shorter where bites are strong, so more generations fit into the 1,500 steps. Per generation the advantage
may be a little smaller there, but it does not vanish.)

This makes the loss between 12,000 and 30,000 steps more puzzling: after 6,000 steps learners clearly win, and
later most lineages do without learning. Either something better takes its place, or it decays although it is useful.

## Round 28: how fast must the world change for learning to pay?
The same test, but the worlds differ in how often the two berries swap between food and poison: on average every 60,
250, 1,000 (normal) or 4,000 steps (`python3 -m ecosystem.danger --setting berry_swap --values 60 250 1000 4000 --out
runs/exp22`). In a world that hardly changes, inborn knowledge should do. In one that changes within moments, what was
learnt is wrong before it helps.

Predictions, written down before the run and before the result of round 27:

1. Learning pays least where berries swap fastest: the share of learners is lower with 60 than with 1,000 steps in at
   least six of eight lineages.
2. It pays more with 250 than with 4,000 steps in at least five of eight lineages.

Result (`runs/exp22`), the same eight lineages as in round 27:

| Mean steps between swaps | 60 | 250 | 1,000 (normal) | 4,000 |
|---|---|---|---|---|
| Share of learners at the end (start: 0.50) | 0.80 ± 0.08 | 0.81 ± 0.06 | 0.83 ± 0.06 | 0.80 ± 0.06 |
| Lineages in which learners win | 7 | 8 | 8 | 8 |

Prediction 1 is **wrong**: only three of eight lineages have fewer learners with 60 than with 1,000 steps. Prediction 2
is met to the letter (five of eight), but the means are equal (0.81 and 0.80), so it says nothing. How fast the berries
swap does not matter for the learners' success.

A likely reading: these cells do not win by learning about berries. They learn that the smell of ordinary food is good,
which is always true. A sense that is wired to food from birth can do the same job, which would explain why learning
fades. For learning to last, food must be something that cannot be known at birth.

## Round 29: is losing the ability to learn progress or decay?
The eight lineages of round 27 live on to 30,000 steps. Then (`python3 -m ecosystem.descent --out runs/exp23`):

* the learning gene is taken from half of the late grazers, as in round 27: do learners still win?
* late grazers share a world with their own ancestors of step 6,000, half of each, for 1,500 steps, once with the late
  and once with the early hunters.

Predictions, written down before the run:

1. Learners win less clearly in the late populations than in the early ones, in at least six of eight lineages.
2. Descendants beat their ancestors when both face the late hunters, in at least six of eight lineages. So evolution
   has made progress although learning faded, and something better took its place. If the ancestors win where learning
   has faded, it has decayed instead.

Result (`runs/exp23`), seeds 291-298:

| Share at the end (start: 0.50) | Mean | Per lineage |
|---|---|---|
| Learners, within the grazers of step 6,000 | 0.83 ± 0.06 | .94 .97 .68 .98 .95 .77 .51 .83 |
| Learners, within the grazers of step 30,000 | 0.63 ± 0.05 | .59 .50 .44 .83 .75 .75 .50 .66 |
| Descendants, among the hunters of step 30,000 | 0.74 ± 0.11 | .63 1.0 .15 .82 1.0 1.0 .46 .86 |
| Descendants, among the hunters of step **6,000** | **0.29 ± 0.08** | .14 .16 .20 .22 .12 .37 .28 .82 |

Prediction 1 is right: learners win less clearly in all eight lineages, though in two of them by a hair. In the late
populations single worlds often end with nearly all or nearly no learners, as one family takes over the world, so luck
plays a large part in these shares.
Prediction 2 is right: six of eight. But the last row shows that the descendants are not simply better. Among the
hunters of their ancestors' time they **lose** in seven of eight lineages. Evolution did not make better cells, it made
cells that fit the hunters of their day. That is how an arms race looks, and learning seems to be one of the things
given up for it. In 293 and 297, where learners no longer win, the ancestors win or draw even among the late hunters:
there learning may have decayed.

## Round 30: does learning last if no food can be known at birth?
Rounds 27 and 28 suggest that learners mostly learn that ordinary food is good, which inborn wiring can replace. The new
condition "only berries, learns everything, head start" has no ordinary food and no sugar, only more berries (24 per step
instead of 16), which swap between food and poison every 1,000 steps on average. A single world of 2,000 steps
showed that about as many grazers live there as in the berry world (170-410 against 250-490).
Seeds 281-288, `runs/exp24`, compared with the head start of round 26, where after 30,000 steps two of eight lineages lost
at least 15 % of their calm food without learning (19 ± 9 % on average).

Predictions, written down before the run:

1. After 30,000 steps at least five of eight lineages lose at least 15 % of their calm food without learning.
2. The mean loss after 30,000 steps is at least 35 %.

Result (`runs/exp24`), seeds 281-288:

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 73 / 57 | 57 / 57 |
| Calm food lost without learning, per lineage | 3 -16 55 50 8 25 -4 11 % | 0 0 0 4 0 9 -1 -10 % |
| Mean (± standard error) | 17 ± 9 % | **0 ± 2 %** |
| Lineages that lose at least 15 % | 3 | **0** |
| Food with brain / without, among evolved hunters | 60 / 27 | 42 / 29 (better in only 4 of 8) |
| Kills per hunter with brain / without | 0.54 / 0.10 | 0.75 / 0.09 (at least 0.3 and twice as many in **8 of 8**) |

Both predictions are **wrong**, and clearly: learning is lost in all eight lineages, more completely than in the berry world.
In four of them taking the gene away changes nothing at all after 30,000 steps, so nothing in these cells uses what
they learn any more. The grazers' brains hardly help them to eat either. The hunters did the opposite: for the first time in
this series all eight lineages hunt with their brains. So where food cannot be known at birth, these grazers did not
become good learners, they gave up on finding food cleverly. 

**Why it happened.** Two of the lineages (283 and 285) were run again with a record every 2,000 steps:

| | 283, step 12,000 | 283, step 30,000 | 285, step 6,000 | 285, step 30,000 |
|---|---|---|---|---|
| Grazers alive | 449 | 177 | 223 | 31 |
| Life span, steps | 157 | 53 | 160 | 51 |
| Berries eaten per grazer and 1,000 steps | 49 | 133 | 61 | 146 |
| Speed gene (at most 1.8) | 1.0 | 1.6 | 1.3 | 1.7 |
| Connections in the brain | 23 | 5 | 49 | 10 |
| Grazers / hunters added by the guard | 0 / 4 | 93 / 215 | 0 / 0 | 274 / 448 |

The hunters become so good that the grazers collapse, at times to the 30 that the extinction guard keeps alive. The few
that are left find food everywhere and live a third as long, so finding food cleverly no longer pays, speed does. The
guard makes it worse: it keeps replacing hunters that starve, so the hunters never decline when prey is rare.

This is not danger as tested in round 27, where bites were stronger but the grazers still numbered hundreds. It is
collapse. It may also be why learning fades in the berry world; this has not been checked there yet.

New feature for the next rounds: **reefs** (`n_reefs`), narrow crevices where hunters hardly get through and bite
badly, but where little food grows. A grazer can hide there and must come out to eat.

## Round 31: an arms race of bodies or of behaviour?
Grazers and hunters of the lineages of round 29 are saved at 6,000, 12,000, 18,000, 24,000 and 30,000 steps, and the
grazers of every moment meet the hunters of every moment for 600 steps, in their own bodies and in equal bodies
(`python3 -m ecosystem.timeshift --out runs/exp25`).

Predictions, written down before the run:

1. In their own bodies, the hunters of step 30,000 eat fewer of the grazers of step 30,000 than of those of step 6,000,
   in at least six of eight lineages.
2. In their own bodies, the hunters of step 30,000 eat more of the grazers of step 6,000 than the hunters of step 6,000
   do, in at least six of eight lineages.
3. The race is mostly one of bodies: in equal bodies the mean difference in 1 is less than half as large.

Result (`runs/exp25`), seeds 291-298. Share of grazers eaten within 600 steps, mean of eight lineages:

| Own bodies: grazers of step | hunters of 6,000 | 12,000 | 18,000 | 24,000 | 30,000 |
|---|---|---|---|---|---|
| 6,000 | 0.11 | 0.18 | 0.25 | 0.32 | 0.36 |
| 12,000 | 0.08 | 0.14 | 0.21 | 0.26 | 0.36 |
| 18,000 | 0.07 | 0.12 | 0.18 | 0.23 | 0.30 |
| 24,000 | 0.07 | 0.12 | 0.19 | 0.26 | 0.31 |
| 30,000 | 0.05 | 0.11 | 0.17 | 0.22 | 0.22 |

| Difference in the share eaten | Own bodies | Equal bodies | Behaviour's part |
|---|---|---|---|
| Late instead of early hunters, on early grazers | +0.25 ± 0.07 (8 of 8 lineages) | +0.16 ± 0.06 (7 of 8) | 65 % |
| Late instead of early grazers, among late hunters | -0.14 ± 0.06 (7 of 8) | -0.09 ± 0.04 (6 of 8) | 63 % |

* Predictions 1 (seven of eight) and 2 (eight of eight) are right: both species get better at their side of the race, step by
  step.
* Prediction 3 is **wrong**, in a welcome way: well over half of the progress of both species remains when all bodies are made
  equal. It sits in brains and senses. (The errors are large, so "more than half" is likely, not certain.)
* The hunters are winning. Among hunters of their own time 11 % of the early grazers are eaten and 22 % of the late ones.
* In equal bodies the late grazers also find more food than the early ones among late hunters, in all eight lineages (+25 ± 6).
* It does not explain why descendants lose to their ancestors among the old hunters (round 29): old hunters eat fewer
  of them, and they find as much food. What is left is the cost of living, for example for speed and spikes; not tested.

## Round 32: does learning last where the grazers do not collapse?
First a trial of what stops the collapse seen in round 30, with seeds 283 and 285 for 20,000 steps. Smallest number of
grazers (checked every 100 steps) and their life span, over the last 10,000 steps:

| Change | Smallest number of grazers | Mean life span | Grazers added by the guard |
|---|---|---|---|
| Guard keeps 10 hunters, not 40 | 29 / 212 | 97 / 184 | 70 / 0 |
| Reefs | 40 / 32 | 95 / 226 | 1 / 21 |
| Reefs, and guard keeps 10 hunters | 30 / 40 | 119 / 121 | 159 / 11 |
| No bonus energy from a kill (`corpse_energy` 0, normally 20) | 32 / 138 | 219 / 193 | 1 / 0 |
| None (from round 30) | not recorded | 99 / 54 | 149 / 838 |

Two lineages are few, but fair kills and reefs look best. The bonus was energy from nowhere anyway: a hunter now gets no more
than the victim had. With reefs one lineage grew the largest grazer brains of the trial (107 connections, 10 neurons).

Test: berries only, as in round 30, with fair kills and, in a second run, with reefs. Seeds 281-288, `runs/exp26`.

Predictions, written down before the runs:

1. With fair kills the grazers live at least 100 steps on average between step 12,000 and 30,000 in at least seven of
   eight lineages.
2. With fair kills learning lasts: after 30,000 steps at least four of eight lineages lose at least 15 % of their calm food
   without it (round 30: none).
3. The same with reefs, in at least three of eight.

Result with fair kills (`runs/exp26`), seeds 281-288:

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 61 / 40 | 37 / 32 |
| Calm food lost without learning, per lineage | 48 36 50 40 -16 24 19 50 % | -24 -5 15 -21 33 -1 45 36 % |
| Mean (± standard error) | 32 ± 8 % | 10 ± 9 % |
| Lineages that lose at least 15 % (round 30) | **7** (3) | **3** (0) |
| Life span since the moment before, per lineage | 152 155 171 173 185 195 153 186 | 147 70 568 353 426 262 183 424 |
| Grazers added by the guard per 1,000 steps, mean | 0 | 14 |
| Kills per hunter, per lineage | .36 .75 .18 .22 .29 .89 .13 .16 | .11 1.22 .18 .49 .53 .68 .11 .22 |

(283 loses 14.7 % at the end, just below the mark.)

Prediction 1 is right: in seven of eight lineages the grazers live more than 100 steps, and only 282 still collapses. Prediction 2
is **just missed**: three lineages, not four. Without the collapse learning does better than in round 30, at both moments, but
it still fades in most lineages. The means at the end overlap (10 ± 9 against 0 ± 2 %), so this is a hint, no proof.

Two things are odd. In several lineages grazers live 350 to 570 steps and find hardly more food with their brain than without. And
the guard adds thousands of hunters, which starve. So two lineages were run again with a record every 2,000 steps:

| | 283, step 10,000 | 283, step 30,000 | 287, step 6,000 | 287, step 30,000 |
|---|---|---|---|---|
| Berries eaten per grazer and 1,000 steps | 45 | **0.25** | 116 | 19 |
| Energy from toxin per grazer and step | 0.15 | **0.26** | 0.02 | 0.26 |
| Toxin left after the enzymes | 5 % | under 0.5 % | 38 % | 7 % |
| Share of time in the nest of the own family | 41 % | **75 %** | 11 % | 46 % |
| Speed gene (0.4 to 1.8) | 0.7 | 0.5 | 1.3 | 0.8 |
| Life span, steps | 148 | **988** | 98 | 348 |

They have become something like plants: slow cells that stay in their nests, live on toxin and hardly touch a berry. Nobody
planned this. It is a way of life that needs neither a clever search for food nor learning. After ordinary food (round 28)
and collapse (round 30) it is the third way in which evolution got around learning.

Result with reefs (`runs/exp26`), seeds 281-288:

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 57 / 37 | 49 / 41 |
| Calm food lost without learning, per lineage | 52 28 53 -4 30 7 20 49 % | -8 -4 1 2 -19 0 0 **66** % |
| Mean (± standard error) | 29 ± 7 % | 5 ± 9 % |
| Lineages that lose at least 15 % (round 30) | **6** (3) | **1** (0) |
| Life span since the moment before, per lineage | 178 144 115 172 205 109 135 155 | 135 116 88 288 154 59 66 132 |
| Grazers added by the guard per 1,000 steps, per lineage | 0 0 0 1 0 10 0 0 | 25 0 4 0 9 35 81 0 |

Prediction 3 is **wrong**: one lineage of eight, not three. Reefs do not prevent the collapse reliably: in 281, 286 and 287
the guard had to add many grazers. The one lineage that keeps learning (288) keeps it strongly: 116 calm food with and 40
without, the best-fed grazers at step 30,000 in any world of berries only. So lasting learning is possible there, but rare.

## Round 33: does learning last when no way around it is left?
As round 32 with fair kills, but the energy in toxin is of no use to grazers (`grazer_chemistry` 0). Enzymes can still make it
harmless. Berries, whose meaning changes, are then the only food apart from dead cells. Seeds 281-288, `runs/exp27`.

Predictions, written down before the run and before the result of round 32 with reefs:

1. After 30,000 steps at least five of eight lineages lose at least 15 % of their calm food without learning (round 32
   with fair kills: three).
2. The brain helps to eat: food with brain is higher than without in at least seven of eight lineages after 30,000 steps.

Result (`runs/exp27`), seeds 281-288:

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 54 / 51 | 76 / 68 |
| Calm food lost without learning, per lineage | -1 -53 4 17 29 19 33 -21 % | 2 -8 -5 **62** -2 -3 10 -2 % |
| Mean (± standard error) | 3 ± 10 % | 7 ± 8 % |
| Lineages that lose at least 15 % | 4 | **1** |
| Food with / without brain, among evolved hunters | 50 / 34 | 53 / 31 (better in **7 of 8**) |
| Grazers added by the guard per 1,000 steps, mean | 6 | 31 |

Prediction 1 is clearly **wrong**: one lineage of eight, not five. Prediction 2 is right: brains matter for eating again.

The surprise is lineage 281. Its grazers find 196 units of calm food, by far the most in any world of berries only, and 192
without the learning gene. They have found a way to eat well where the meaning of food changes, and it is not learning
as built in here.

## Round 34: how do cells eat well without learning?
The eight lineages of round 33 are evolved again. Their grazers lose one sense or ability at a time in 12 new worlds
(`python3 -m ecosystem.clues --out runs/exp28`).

A guess: berries grow in patches of one kind. A cell that feels pain after a poisonous berry can simply leave, and stay where
it does not hurt. That needs no learning gene. Pain lingers for some steps and so is a short memory by itself.

Predictions, written down before the run:

1. Without the sense of pain, lineage 281 finds at least 30 % less food.
2. The same holds in at least three of the eight lineages.
3. Without the smell of its own kind, no lineage loses 30 % (nobody finds food by following others).

Result (`runs/exp28`). Food found in 12 worlds; ± is the error of the difference to "nothing":

| Grazers without | 281 | 282 | 283 | 284 | 285 | 286 | 287 | 288 |
|---|---|---|---|---|---|---|---|---|
| nothing | 126 | 42 | 71 | 103 | 65 | 49 | 33 | 46 |
| brain | 51 ± 40 | 46 ± 5 | 47 ± 5 | 55 ± 11 | 41 ± 8 | 32 ± 5 | 28 ± 4 | 12 ± 3 |
| pain | 126 ± 0 | 45 ± 3 | 66 ± 2 | 103 ± 0 | 63 ± 3 | 46 ± 6 | 36 ± 4 | 43 ± 2 |
| learning | 133 ± 5 | 44 ± 5 | 77 ± 4 | **44 ± 13** | 69 ± 5 | 53 ± 3 | 37 ± 3 | 49 ± 3 |
| smell of both berries | 49 ± 43 | 44 ± 4 | 73 ± 4 | 101 ± 14 | 67 ± 4 | 47 ± 7 | 32 ± 4 | 34 ± 6 |
| ordinary food smell | 129 ± 34 | 45 ± 4 | **43 ± 4** | 93 ± 11 | **44 ± 3** | 49 ± 3 | 35 ± 5 | 42 ± 5 |
| smell of own kind | 121 ± 17 | 44 ± 4 | 67 ± 4 | 124 ± 15 | 65 ± 5 | 51 ± 5 | 32 ± 5 | 44 ± 4 |

Predictions 1 and 2 are **wrong**: pain matters in no lineage. Prediction 3 is right: nobody follows others.

Lineage 281 **gambles**. Its cells are born with a connection that steers them to berry A. In the six worlds that begin with A
as food they find 240, in the six that begin with A as poison 11. They were caught at a moment when their taste was right.
That also makes the 196 of round 33 partly luck. 283 and 285 live on what dead cells leave. Only 284 learns.

**Why taste beats learning.** Hand-made brains in 24 worlds, food per cell by the mean number of steps between swaps:

| Swaps every | Blind | Born loving A | Born loving both | Born blank, learns |
|---|---|---|---|---|
| 1,000 steps | 51 ± 3 | **249 ± 49** | 106 ± 13 | 170 ± 17 |
| 500 | 47 ± 3 | 197 ± 46 | 103 ± 12 | 159 ± 17 |
| 250 | 45 ± 2 | 172 ± 39 | 82 ± 10 | 114 ± 11 |
| 120 | 40 ± 2 | 103 ± 21 | 82 ± 10 | 100 ± 10 |
| 60 | 33 ± 3 | 57 ± 9 | 48 ± 5 | **80 ± 6** |

Lives last about 110 steps in these worlds. With 1,000 steps between swaps the same berry is good for about nine
generations, long enough for evolution to breed the right taste, and a born taste need not try first. So the slow swap itself
is a fourth way around learning, and the most basic one: **evolution is quicker than the change**. Learning wins only where
the world changes within a life.

## Round 35: a world that changes within a life, and children who inherit experience
Both as round 33 (no ordinary food, fair kills, no toxin eaters), seeds 281-288, `runs/exp29`:

* **Quick swaps**: berries swap every 60 steps on average, about twice in a life. More berries grow (36 per step instead of
  24), or too few grazers live there.
* **Kept experience**: swaps every 1,000 steps, but when a cell splits both halves keep what it has learnt. A child need not
  try everything again, and yet a family can change its mind within one life after a swap.

Predictions, written down before the runs:

1. With quick swaps at least five of eight lineages lose at least 15 % of their calm food without learning after 30,000 steps
   (round 33: one).
2. With kept experience at least four of eight.

Result with quick swaps (`runs/exp29`), seeds 281-288:

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 66 / 53 | 51 / 50 |
| Calm food lost without learning, per lineage | -18 -2 44 47 20 -13 26 49 % | 11 -5 -55 -20 -3 3 40 7 % |
| Mean (± standard error) | 19 ± 10 % | -3 ± 10 % |
| Lineages that lose at least 15 % | **5** | **1** |
| The same among evolved hunters | 4 | 3 |
| Connections in the grazers' brains, mean | 47 | 76 (up to 180) |
| Kills per hunter with / without brain | 0.15 / 0.09 | 0.13 / 0.10 |

Prediction 1 is **wrong**: one lineage, not five. Learning fades even where a hand-made learner finds more food than any
inborn taste that was tried. So the ways around learning found so far are not the whole explanation. The grazers do not
even eat better at the end than halfway (51 against 66), although their brains grew.

Result with kept experience (`runs/exp29`), seeds 281-288:

| Mean of eight lineages | 12,000 steps | 30,000 steps |
|---|---|---|
| Calm food with / without the learning gene | 76 / 56 | 55 / 52 |
| Calm food lost without learning, per lineage | 12 4 -8 64 10 29 48 5 % | 0 -16 -1 15 4 42 5 33 % |
| Mean (± standard error) | 20 ± 9 % | 10 ± 7 % |
| Lineages that lose at least 15 % | 3 | 2 (284 is a hair below 15) |
| Grazers added by the guard per 1,000 steps, mean | 7 | 39 |

Prediction 2 is **wrong** too: two lineages, not four. (The test starts all cells blank, so it shows what learning is worth to one
cell, not what a family gains by passing it on.)

All five worlds of berries only that were tried since round 32 look alike, whatever was changed:

| Lineages of eight that depend on learning | 12,000 steps | 30,000 steps |
|---|---|---|
| Fair kills | 7 | 3 |
| Reefs | 6 | 1 |
| Fair kills, no toxin eaters | 4 | 1 |
| ... and quick swaps | 5 | 1 |
| ... and kept experience | 3 | 2 |
| All | **25 of 40** | **8 of 40** |

## Round 36: is learning selected against, or does it break?
The grazers of round 35 with quick swaps are evolved again for 30,000 steps. Then a tenth of them get a hand-made brain that
steers to whatever turned out well, and as a control the same brain without the learning, in the bodies that are there. All
live on for 3,000 steps (`python3 -m ecosystem.implant --out runs/exp30 --first-seed 281 --seeds 8 --evolve-steps 30000
--conditions "only berries, learns everything, head start, fair kills, no toxin eaters, quick swaps"`).

If the learners spread, the world rewards learning, and evolution lost it by accident: mutation breaks it faster than selection
repairs it. If they vanish, something in the living world makes learning a burden that the contests do not show.

Predictions, written down before the run:

1. The learners more than double their share of a tenth in at least five of eight lineages.
2. The same brain without learning stays below a tenth in at least six of eight.

Result (`runs/exp30`), share of the grazers that descend from the implanted tenth after 3,000 steps, two worlds each:

| Implanted brain | 281 | 282 | 283 | 284 | 285 | 286 | 287 | 288 |
|---|---|---|---|---|---|---|---|---|
| Learns | 0 | 0 | 0 | **.38** | 0 | 0 | .11 | 0 |
| The same without learning | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Prediction 1 is **wrong**: the learners more than double their share in one lineage, not five. Prediction 2 is right: the
same brain without learning dies out everywhere, at once. So learning is a large help to this brain, but not enough to
beat the evolved cells. Learning does not only break by accident, the living world is against it.

**Boom and bust.** In five of the eight second worlds the learners rose to between 45 and 75 % within 1,000 steps, but in three of
them they were gone soon after. Three of these worlds were run again with a count every 50 steps. In lineage 282 the learners
grow from 28 to 184 after a first swap. After a later swap 70 of 158 are poisoned within 50 steps, and they never recover. A cell
that has learnt that a berry is good rushes into a patch that has just become poison, and may die before it can change
its mind. Contests give the average food and so hide this: a line of cells that triples in good times and is
nearly wiped out in bad ones has a fine average and no future.

## Round 37: must mistakes be survivable for learning to last?
The populations of round 36 again, with the same implants, but poisonous berries cost 5 energy (as before), 2.5 or 1. A cell has at
most 40. The test now also counts deaths within 40 steps after a swap and later (`python3 -m ecosystem.implant ...
--setting berry_harm --values 5 2.5 1 --worlds 3 --steps 2000 --out runs/exp31`).

Predictions, written down before the run:

1. With a harm of 5, learners die at least 1.5 times as often just after a swap as later, natives less than 1.25 times.
2. With 2.5 learners end with a larger share than with 5, in the mean of the eight lineages.
3. With 1 they do worse than with 2.5: if poison hardly matters, there is little to learn.

Result (`runs/exp31`), three worlds for each of eight lineages, 2,000 steps:

| Harm of a poisonous berry | 5 | 2.5 | 1 |
|---|---|---|---|
| Learners' share at the end (start 0.10) | 0.07 ± 0.05 | 0.04 ± 0.04 | 0.04 ± 0.04 |
| The same brain without learning | 0.00 | 0.11 ± 0.06 | 0.01 ± 0.01 |
| Learners: deaths just after a swap / later | **1.55** | 1.41 | 1.13 |
| Natives beside them: the same | **1.66** | 1.48 | 1.22 |

Prediction 1 is half right: learners do die 1.55 times as often after a swap, but so do the evolved natives (1.66, expected
below 1.25). Predictions 2 and 3 are **wrong**: milder poison does not help learners. So **the explanation given in round 36,
that confidence kills learners, does not hold**. Swaps hit everybody. The three worlds looked at in detail had been
chosen because the learners vanished there.

A simpler reading: whole worlds are taken over by one family or another. If that were pure luck, a tenth of the
cells would win in a tenth of the worlds, and learners come close to that (4 of 72 worlds more than half at the end, and most at
0). A test with a mark that changes nothing was missing.

## Round 38: how much is luck?
Half of the grazers of the same evolved populations get a mark without any effect, and all live on for 2,000 steps
(`python3 -m ecosystem.drift --out runs/exp32`). "Luck" is 0 while the marked are still a half in every world, and 1 when
every world is down to one of the halves. Also without hunters, with slow or no swaps, and in a world four times as large.

If luck is large, a useful but not vital ability such as learning is lost by accident again and again, and no change of food
or danger can hold it.

Predictions, written down before the run:

1. As it is, in at least half of the 16 worlds one half has more than 90 % after 2,000 steps.
2. Without hunters luck after 2,000 steps is at most two thirds of that.
3. In the larger world too.

Result (`runs/exp32`), 16 worlds each. "Takeover" (called luck above) is 0 at the start and 1 when every world is down to one half:

| World | Takeover after 500, 1,000, 1,500, 2,000 steps | One half above 90 % | Grazers, mean / least |
|---|---|---|---|
| As it is | 0.38 0.59 0.80 **0.88** | 14 of 16 | 214 / 80 |
| No hunters | 0.49 0.72 0.82 0.94 | 15 of 16 | 248 / 151 |
| Slow swaps | 0.45 0.49 0.66 0.67 | 10 of 16 | 266 / 128 |
| No swaps | 0.37 0.53 0.60 0.67 | 10 of 16 | 259 / 120 |
| Four times as large | 0.18 0.30 0.55 **0.56** | 9 of 16 | 828 / 451 |

Prediction 1 is right (14 of 16). Prediction 2 is **wrong**: without hunters one half takes over just as fast. Prediction 3 is right, just
(0.56 is 64 % of 0.88).

So within 2,000 steps, about 27 average lives, nearly every world belongs to one half of its former cells. That bears on all tests with
implants: a tenth of the cells will mostly vanish whatever it can do. But it does not yet show that this is **luck**. The
half with the best family may win and carry the mark along.

## Round 39: luck or merit?
The same test, but the same cells are marked in six worlds of each lineage (`python3 -m ecosystem.drift --same-mark --worlds 6
--changes "as it is" mixing --out runs/exp33`). If merit decides, the same half wins every time. Merit is what the results of
different worlds have in common; the rest is luck. With "mixing" children may get genes of a neighbour, as in all
evolution runs; so far these tests ran without it.

Predictions, written down before the run:

1. More of the takeover is luck than merit after 2,000 steps, as it is.
2. With mixing the marked half takes over about as fast (within a fifth).

Result (`runs/exp33`), eight lineages with six worlds each, after 2,000 steps (95 % ranges from resampling the lineages):

| | As it is | With mixing |
|---|---|---|
| Takeover | 0.93 | 0.91 |
| of that merit | **-0.04** (-0.12 to 0.05) | 0.14 (-0.09 to 0.43) |
| of that luck | **0.97** (0.83 to 1.08) | 0.78 (0.49 to 1.02) |
| One half above 90 % | 44 of 48 worlds | 44 of 48 |

Both predictions are right. The same cells that take over one world vanish from the next. In 500 steps, about seven average
lives, half of the diversity is gone. By the usual formula for chance (loss of 1/N per generation, taking a life as a
generation) this is what a population of about **ten** cells would do, not one of 220.

This is likely a main reason why learning fades: in so small an effective population chance beats every advantage that is not
very large, and an ability that needs several genes is lost by accident. It also explains why results differ so much
between lineages. It is still an inference; the test is whether learning lasts where luck is smaller.

## Round 40: what makes these worlds a lottery?
A search, not a test, with 16 worlds per change (`runs/exp34`): berries spread evenly instead of in patches, water without cold,
toxin damage and glare, both together, both and also no hunters and no swaps, and even berries in a world four times as large.

Prediction, written down before the run: patches are the main cause, because a family that happens to sit in one can
multiply while others starve. With even berries the takeover after 1,000 steps is at most two thirds of that as it is.

Result (`runs/exp34`), 16 worlds each; the row "four times as large" is from round 38:

| World | Takeover after 1,000 steps (95 % range) | After 2,000 | Grazers, mean |
|---|---|---|---|
| As it is | 0.59 (0.34 to 0.85) | 0.88 | 214 |
| Even berries | 0.65 (0.40 to 0.88) | 1.00 | **31** |
| Mild water | 0.56 (0.44 to 0.71) | 0.82 | 252 |
| Even, mild | 0.77 (0.63 to 0.91) | 0.97 | 33 |
| Even, mild, no hunters, no swaps | 0.74 (0.62 to 0.86) | 0.88 | 38 |
| Four times as large | **0.30** (0.17 to 0.43) | **0.56** | 828 |
| Four times as large, even berries | 0.40 (0.25 to 0.57) | 0.80 | 121 |

The prediction is **wrong** (0.65, not below 0.40), but the test of patches **failed**: these cells cannot live on scattered berries. They fell to
about 30, where the guard against extinction adds copies. So patches are neither confirmed nor cleared as the cause.

Two things remain. Cold, toxin and glare make no visible difference. And a world with 214 cells in patches
loses diversity about as fast as one with 31 scattered cells, so counting heads says little about luck. Of all
that was tried only more space clearly helps: from the first 500 steps luck is about 2.5 times weaker there.

## Round 41: does learning last in a larger world?
The world of round 35 with quick swaps, evolved from the start in four times the space with four times everything in it.
Brains are tested in the usual small world, so the numbers compare directly with round 35
(`python3 -m ecosystem --out runs/exp35/a brains --seeds 4 --first-seed 281 --condition "only berries, learns everything, head start, fair kills, no toxin eaters, quick swaps, large"`, and 285-288 in `b`).

This is the direct test of rounds 38 and 39. If learning fades because of chance, it should last better here.

Predictions, written down before the run:

1. After 30,000 steps at least three of eight lineages lose at least 15 % of their calm food without learning (round 35: one).
2. The mean loss is at least 10 % (round 35: -3 %).

If both fail, luck is not the main reason, or luck 2.5 times weaker is still too much.

Result (`runs/exp35`), eight lineages, against round 35:

| | Small, 12,000 | Small, 30,000 | Large, 12,000 | Large, 30,000 |
|---|---|---|---|---|
| Calm food with / without learning | 66 / 53 | 51 / 50 | 71 / 66 | 67 / 65 |
| Mean loss without learning (± standard error) | 19 ± 10 % | -3 ± 10 % | 5 ± 5 % | 4 ± 3 % |
| Lineages that lose at least 15 % | 5 | 1 | 2 | **1** |
| Kills per hunter with / without brain | 0.15 / 0.09 | 0.13 / 0.10 | 0.28 / 0.08 | **0.43 / 0.05** |
| Lineages with real hunting | 1 | 0 | 3 | **4** |

Large, 30,000 steps, per lineage: 1 9 14 -7 -6 9 16 -8 %. Both predictions are **wrong**. Learning fades in a larger world as
well, and if anything sooner. So luck is not what removes it, at least not luck of the size that four times the space takes away.

But more space clearly helps the **hunters**: they catch three times as many grazers, and their brains do it. The grazers find
more food too (67 against 51 among calm hunters).

## A mistake in rounds 36 and 37
Mutation adds one connection and cuts one per division, on average, whatever the size of the brain. A hand-made mind has one or
two connections. `analysis/breaks.py` counts how many descendants still steer by what they have learnt, without any selection:

| Divisions | 1 | 2 | 5 | 10 | 20 | 40 |
|---|---|---|---|---|---|---|
| Hand-made learner | **0 %** | 0 | 0 | 1 | 2 | 2 |
| First cells of evolution (over 100 connections) | 99 % | 97 | 94 | 87 | 75 | 55 |

**Every child of an implanted learner lost the learning at once.** Only the implanted cells themselves could learn. So rounds 36 and
37 say nothing about whether learning is selected against, and what was concluded there about learners is withdrawn.
(Rounds 38-40 are about marks and not affected. Earlier implants of hand-made brains lost their wires in the same way; that some
spread nevertheless means the test was harder than intended, not easier.) In evolution itself the wire is lost in
1 to 1.5 % of divisions, more in smaller brains, which selection has to make up for.

The populations of round 35 after 30,000 steps show the same wire, a reflex that turns to what has been learnt to be good: 99 % of the
cells of lineage 287 have it, with full strength, and 287 is the only one that depends on learning. In 282 66 % have a very weak one,
in 283 9 %, and in the other five it is gone.

## Round 42: which mind wins?
Four hand-made minds share the large world, a quarter of 800 grazers each, in evolved bodies: one learns, one is born loving
berry A, one berry B, one both (`python3 -m ecosystem.minds --out runs/exp36`, 16 worlds per setting, 2,000 steps). Without mutation
nothing breaks, so this shows what the world rewards. Seen before the predictions: one trial world per setting over 300 steps, in
which learners did well without mutation.

Predictions, written down before the run:

1. Without mutation the learners have the largest mean share at the end, more than 40 %.
2. The same without hunters, so hunters are not the obstacle.
3. With mutation they have less than 25 %; with gentle mutation (a tenth of the rewiring) more than with full mutation.

Result (`runs/exp36`), mean share after 2,000 steps, 16 worlds per setting (± standard error over the eight lineages of bodies):

| | Learns | Loves A | Loves B | Loves both | Learners have more than half in |
|---|---|---|---|---|---|
| No mutation | **97 ± 2 %** | 0 | 1 | 2 | 16 of 16 |
| No mutation, no hunters | **95 ± 1 %** | 0 | 0 | 5 | 16 of 16 |
| No mutation, slow swaps | **76 ± 11 %** | 0 | 15 | 9 | 13 of 16 |
| Mutation | 6 ± 4 % | 29 | 20 | 44 | 2 of 16 |
| Gentle mutation | **58 ± 11 %** | 10 | 16 | 16 | 8 of 16 |

All three predictions are right. **If nothing breaks, the mind that learns wins everywhere**, with and without hunters, and usually
even when berries swap slowly. With normal mutation the same mind almost disappears, and none of the descendants that are left still
has a working wire for what it has learnt. A tenth of the rewiring is enough to bring it back in half of the worlds.

So this world does reward learning. What it does not do is keep it: the ability hangs on one wire that is easily cut and seldom comes
back. The other minds hang on one or two wires as well, but losing those costs them less, or they are easier to find again.
That last point is a guess and was not tested. These are minimal hand-made minds against three simple rivals, so it remains to be seen
whether it holds for evolved brains. That is round 43.

## Round 43: does learning last if children lose fewer wires?
The small world of round 35, evolved from the start with a tenth of the rewiring (`wire_change` 0.1: a child gains and loses one
connection in ten divisions). Everything else is the same, and so is the test. Sixteen lineages with gentle rewiring, seeds 281-296,
and eight more with the usual rewiring, 289-296, to have sixteen of each. `python3 analysis/kept.py` shows who still has the wire.

Predictions, written down before the run:

1. After 30,000 steps at least twice as many lineages with gentle rewiring as with the usual one depend on learning
   (lose at least 15 % of their calm food without it), and at least five of sixteen.
2. In at least ten of sixteen most grazers still have the wire (round 35: two of eight).
3. The price: fewer new wires also means slower invention, so hunters are no better than with the usual rewiring.

Result (`runs/exp37`, table with `python3 analysis/gentle.py`), sixteen lineages of each kind:

| | Usual, 12,000 | Usual, 30,000 | Gentle, 12,000 | Gentle, 30,000 |
|---|---|---|---|---|
| Calm food with / without learning | 62 / 50 | 53 / 53 | 65 / 39 | **65 / 44** |
| Mean loss without learning (± standard error) | 20 ± 7 % | -8 ± 10 % | 41 ± 3 % | **28 ± 8 %** |
| Lineages that lose at least 15 % | 10 | 3 | **16** | **11** |
| Lineages where most grazers have the wire | | 2 | 16 | 10 |
| Kills per hunter with / without brain | 0.15 / 0.09 | 0.18 / 0.10 | 0.14 / 0.09 | 0.17 / 0.11 |

Gentle, 30,000 steps, per lineage: 48 -6 -11 61 -5 55 26 51 16 72 -26 42 61 18 46 0 %.

All three predictions are right, the second only just. **This is the first change that makes learning last**: 11 of 16 against 3 of 16
(two-sided Fisher test p = 0.01). The grazers also find more food than with the usual rewiring. The fading of learning in
rounds 26 to 41 was thus to a large part damage, not selection: mutation cut the wire faster than selection could restore it.

What it does not show: that learning lasts for good. It still went from 16 of 16 to 11 of 16, and five lineages have lost the wire or
nearly so. The hunters gained nothing.

(The run was stopped at the two-hour limit during the last test of lineages 293-296 and went on from its saved state, folder `d`.)

## Faster code
Eating berries and spreading chemicals took almost half of the time. Both now do the same with less work (`pairs_near` and
`around` in `ecosystem/water.py`). In three kinds of world the state after 300 to 1,500 steps is the same to the last bit as before.
The world of rounds 35-43 went from 15.7 to 9.4 ms per step, the large one from 46 to 29, the full one from 10.5 to 8.5.

## Round 44: does evolution find gentle rewiring by itself?
In round 43 I set the rate. Real cells inherit theirs: repair genes decide how often DNA is copied wrongly. So now each cell has
a gene `care`, the factor by which its children are rewired. It starts at 1 (the usual rate), changes by about 10 % per division and
may range from a hundredth to a hundred times. Less care is not cheaper, and careful copies cost nothing. Condition
"..., quick swaps, evolving rewiring", seeds 281-296, 30,000 steps, `runs/exp38`.

Nothing rewards care directly. A careful cell only does better through its descendants, whose brains break less often. Without such
selection the rate would wander: after some 500 divisions it could be ten times higher or lower, equally likely both ways.

Predictions, written down before the run:

1. In at least 12 of 16 lineages the grazers end below the usual rate, and the geometric mean over lineages is below 0.5.
2. At least 8 of 16 depend on learning (usual rewiring 3, gentle 11).
3. The hunters end below the usual rate too, in at least 12 of 16.

Result (`runs/exp38`, `analysis/care.py`), sixteen lineages:

| | 12,000 steps | 30,000 steps |
|---|---|---|
| Rewiring of grazers, geometric mean over lineages (usual = 1) | 1.07 | **0.41** (0.19 to 0.88) |
| Lineages of grazers below the usual rate | 8 of 16 | **12 of 16** |
| Rewiring of hunters | 0.97 | 0.84 |
| Lineages of hunters below the usual rate | 7 | 9 |
| Calm food with / without learning | 60 / 54 | 62 / 63 |
| Lineages that lose at least 15 % without learning | 4 | **1** |
| Lineages where most grazers have the wire | 4 | **0** |
| Kills per hunter with / without brain | 0.16 / 0.09 | 0.30 / 0.08 |

(In brackets: two standard errors either way.)

Prediction 1 is right, but only just, and one lineage at the lowest possible rate (0.01) pulls the mean down. Predictions 2 and 3 are
**wrong**. Grazers seem to drift towards careful copying, hunters do not clearly, and learning was lost all the same.

After 12,000 steps the lineages differed a lot by chance, and those that copied carefully were the ones that still learnt: the
correlation between ln(rate) and the loss without learning is -0.81. The four with the wire had rates of 0.11, 0.33, 0.47 and 1.3.
At 30,000 steps the careful lineages had no wire left to protect. The likely story: **care comes too late.** It spreads over
tens of thousands of steps, the wire breaks within a few thousand, and once lost it does not come back. That is a reading of the
numbers, not a test. A test would be to start with careful cells and see whether they stay careful.

## Round 45: does learning last for good with gentle rewiring?
The gentle world of round 43 for more than three times as long, 100,000 steps, seeds 281-288, `runs/exp39`. The first 30,000 steps
must repeat round 43 exactly, which also checks the faster code over a long run. There 5 of these 8 depended on learning at 30,000.
From 12,000 to 30,000 steps 5 of 16 had lost it. If that goes on at the same pace, about 1 of the 5 is left at 100,000.

Predictions, written down before the run:

1. The fading goes on: after 100,000 steps at most 2 of 8 depend on learning.
2. No lineage that does not depend on learning at 30,000 steps does so at 100,000.

Result (`runs/exp39`, `analysis/long_gentle.py`), eight lineages. The first 30,000 steps are the same as in round 43 to the last digit.

| | 30,000 | 60,000 | 100,000 |
|---|---|---|---|
| Calm food with / without learning | 61 / 43 | 65 / 49 | 53 / 51 |
| Mean loss without learning (± standard error) | 27 ± 11 % | 21 ± 8 % | 0 ± 6 % |
| Lineages that lose at least 15 % | 5 | 5 | **1** |
| Lineages where most grazers have the wire | 5 | 4 | 2 |
| Calm food with learning, per lineage | 67 58 28 68 68 58 75 67 | 40 64 66 82 27 84 87 69 | 40 79 63 30 24 59 **88** 43 |

Loss per lineage at 100,000: -2 7 1 -3 -25 -3 **33** -8 %. Both predictions are right. **Gentle rewiring delays the loss of learning, it does
not prevent it.** (In between, lineage 285 went from -5 to 16 % and back.) The one lineage that still learns, 287, finds more food than
any other, and finds it with the smallest brain, 33 connections. Losing learning thus costs a lot, and still it gets lost: with an
effective population of about ten (round 39), chance decides more than usefulness, and a wire is easier to cut than to grow.

## Round 46: learning in the synapses
So far a cell sensed "smells like something good on the left" and needed one inherited wire from that sense to its turn motor. In real
brains learning does not feed a sense, it changes the synapses. With `plastic` every connection from a smell to the turn motor has a
part that changes with experience: the learnt value of that smell. It is there in every cell. What is inherited is how fast it learns
and how much pain teaches, two numbers that mutate little by little instead of one wire that is there or gone. Hunters have it too.

Checked before the run with hand-made cells without any other wires (`analysis/plastic.py`, 40 worlds each, equal bodies, hunters without
brains, food per grazer ± standard error): learning by wire 91 ± 6, by synapses 96 ± 7, no learning 40 ± 2.

Condition "..., quick swaps, plastic", usual rewiring, seeds 281-296, 30,000 steps, `runs/exp40`.

If selection did not care about the learning gene, it would wander between 0 and 1, and the mean of 16 lineages would be 0.5 ± 0.07.
A lineage can then depend on learning simply because it cannot easily lose it. So the gene matters as much as the test.

Predictions, written down before the run:

1. After 30,000 steps at least 10 of 16 lineages depend on learning (usual wire 3, gentle rewiring 11).
2. The mean learning gene of the grazers over lineages is above 0.64, so selection holds it up.
3. The hunters profit too: at least 0.3 kills per hunter on average (round 43: 0.18 and 0.17).

Result (`runs/exp40`, `analysis/plastic_kept.py`), 16 lineages (± standard error; "usual wire" is from round 43, same seeds, same length):

| after 30,000 steps | learning in the synapses | usual wire |
|---|---|---|
| Calm food with / without learning | **70 / 44** | 53 / 53 |
| Mean loss without learning | 36 ± 4 % (39 ± 4 % at 12,000) | -8 ± 10 % |
| Lineages that lose at least 15 % | **13 of 16** (14 at 12,000) | 3 of 16 |
| Food with learning is higher than without | 16 of 16 | not compared |
| Kills per hunter with / without brain | 0.19 / 0.09 | 0.18 / 0.10 |
| Mean learning gene of grazers / hunters | 0.40 ± 0.05 / 0.46 ± 0.06 | not measured |

Prediction 1 is right. Predictions 2 and 3 are **wrong**: the learning gene is not held high, and hunters gained nothing from learning.

So is learning selected, or can it just not be lost? The food of the evolved grazers with their learning gene set to a fixed value
(`analysis/dose.py`, 16 lineages, 3 worlds each, hunters without brains, `runs/exp40/dose.json`):

| learning gene | 0 | 0.03 | 0.06 | 0.12 | 0.25 | 0.5 | 1 | their own |
|---|---|---|---|---|---|---|---|---|
| food | 36 ± 4 | 48 ± 4 | 48 ± 3 | 65 ± 4 | 70 ± 6 | 68 ± 4 | 63 ± 4 | 67 ± 4 |

**A little learning is nearly as good as a lot.** From about 0.12 upwards the curve is flat within the error, so there is nothing that
would hold the gene high, and it wanders over the flat part. Below that food falls steeply, and no lineage is there: the lowest of 16 is at 0.17. That fits
selection against losing it, but does not prove it: the hunters, which gain nothing measurable, have their lowest at 0.09, and with 16 lineages
that is no clear difference. What the run does show is why this design lasts where the wire did not: a broad range of settings works, and a small mutation
from a good setting gives another good setting. A wire that is cut is gone at once.

## Round 47: do learning synapses last for 100,000 steps?
The same world for as long as round 45, seeds 281-288, `runs/exp41`. With gentle rewiring learning was down to 1 of 8 there.

Predictions, written down before the run:

1. After 100,000 steps at least 6 of 8 lineages depend on learning.
2. No lineage has a mean grazer learning gene below 0.06, where food falls off.
3. Calm food at 100,000 steps is no lower than at 30,000 (within one standard error): learning is a floor to build on, not a peak.

Result (`runs/exp41`, `analysis/plastic_long.py`), eight lineages (± standard error; gentle rewiring from round 45):

| | 30,000 | 60,000 | 100,000 | gentle rewiring, 100,000 |
|---|---|---|---|---|
| Calm food with / without learning | 71 / 44 | 71 / 43 | 66 / 40 | 53 / 51 |
| Mean loss without learning | 36 ± 6 % | 40 ± 7 % | **35 ± 7 %** | 0 ± 6 % |
| Lineages that lose at least 15 % | 6 | 7 | **6** | 1 |
| Lowest mean learning gene of grazers | 0.18 | 0.09 | 0.15 | |
| Kills per hunter with / without brain | 0.21 / 0.09 | 0.29 / 0.10 | 0.41 / 0.11 | 0.28 / - |
| Lineages with real hunting | 2 | 2 | 4 | |

Predictions 1 and 2 are right: **learning in the synapses lasts for 100,000 steps.** Prediction 3 is **wrong** as written: calm food changed by
-5.3 ± 5.2. That is within chance, but it means that grazers got no better at feeding in the last 70,000 steps either. Learning lasts, it is
not built upon.

**The hunters did improve**: they kill more at 100,000 than at 30,000 steps in all 8 lineages (+0.21 ± 0.08). This was not predicted. Is it
because they learn? `analysis/hunters_learn.py`, 10 worlds per lineage against the grazers of their own world, `runs/exp41/hunters_learn.json`:

| kills per hunter | whole | hunters without learning | hunters without brain | grazers without learning |
|---|---|---|---|---|
| | 0.42 ± 0.11 | 0.40 ± 0.11 | 0.10 ± 0.02 | 0.42 ± 0.11 |

Hardly: the brain makes the hunter, learning adds 0.02 ± 0.01. Nor does what grazers learn help them escape. **Learning here is about
berries only.** Berries are good or bad depending on the world, so there is something to learn; prey always smells of prey.

## Round 48: learning synapses in the large world
The world of round 41 (four times the space and everything in it) with learning synapses, seeds 281-288, 30,000 steps, `runs/exp42`,
tested in the usual small world. There hunters were at their best, and grazers lost learning. Do both now get good in the same world?

Predictions, written down before the run:

1. At least 6 of 8 lineages depend on learning (round 41: 1).
2. At least 0.3 kills per hunter on average (round 41: 0.43, small world with learning synapses: 0.19).
3. Calm food is above 75, more than in the small world (70) and in the large one with a wire (67).

Result (`runs/exp42`), after 30,000 steps (± standard error):

| | large, learning synapses (8) | large, usual wire (8, round 41) | small, learning synapses (16, round 46) |
|---|---|---|---|
| Calm food with / without learning | **85 ± 3 / 57** | 67 ± 4 / 65 | 70 ± 3 / 44 |
| Mean loss without learning | 33 ± 6 % | 4 ± 3 % | 36 ± 4 % |
| Lineages that lose at least 15 % | **7** | 1 | 13 of 16 |
| Kills per hunter with / without brain | 0.23 ± 0.07 / 0.09 | 0.43 ± 0.10 / 0.05 | 0.19 ± 0.04 / 0.09 |
| Lineages with real hunting | 2 | 4 | 3 of 16 |

Predictions 1 and 3 are right, prediction 2 is **wrong**. Grazers are better than in any earlier world: space and learning each help and add up.
Hunters are not: fewer kills than in the large world with a wire, though with eight lineages each (0.20 ± 0.12 apart) that can be chance. One possible
reason, not tested: hunters have the synapses as well, but nothing worth learning, so what they pick up pulls them off course. In
round 49 below, hand-made hunters that learn about everything kill 10 to 16 % less than hunters that learn nothing.

## Round 49: poisonous prey, something to learn for hunters
Prey always smelled of prey, so hunters had nothing to learn. Now every grazer has one of two inherited coats with its own scent (a child has the
other one in 1 of 10 divisions). At any time one of the coats is poisonous for hunters, and which one changes at random, every 300
steps on average. So no inborn taste is right for long, as with berries. Only hunters smell the coats.

Getting this right took five tries with hand-made hunters that swim at prey and bite (`analysis/poison.py`, 40 worlds each):

1. Steering by learnt smells only: no gain. Good and bad prey swim side by side, so turning away from one is turning away from both.
2. What helps is **not biting**. So learning works on the strike motor as well.
3. By the learnt value of smells, a hunter did not learn that the coat was bad. The blame is spread over all 15 smells. Now it
   remembers how prey of each coat turned out when bitten, as animals blame the last thing they ate. It fades (half in 140
   steps), so a hunter tries again after a change.
4. Poison of 1 per unit bitten killed most hunters at their first mistake, before they could use what they learnt.
5. With half of the prey off the menu hunters starved and were rescued ten times as often as born. Good meat is now worth twice as much
   (`digest` 1.7), with poison 1.5.

Energy per hunter from prey, less what the poison cost, in the final world (fixed seeds, learning gene 0.8): no learning 11 ± 2, learning
without the taste memory 9 ± 2, with it **20 ± 2**. In short trials of evolution 16 to 27 % of the bites went into poisonous prey, against 40 % for
hunters without the taste memory.

Condition "..., quick swaps, plastic, poison", seeds 281-296, 30,000 steps, `runs/exp43`.

Predictions, written down before the run:

1. Hunters come to depend on learning: in at least 10 of 16 lineages they get at least 15 % less from prey without the learning gene.
2. The mean learning gene of hunters over lineages is above 0.5 and higher than in round 46 (0.46 ± 0.06).
3. Grazers still depend on learning in at least 10 of 16 lineages (round 46: 13).

Results after 30,000 steps (16 lineages, mean ± standard error; `analysis/poison_kept.py`):

| | with everything | without learning | depend on learning |
|---|---|---|---|
| Hunters: energy from prey, less poison | 5.0 ± 0.4 | 0.5 ± 0.1 | 16 of 16 |
| Grazers: calm food | 82 ± 3 | 54 ± 4 | 14 of 16 |

Mean learning gene of hunters 0.71 ± 0.05 (round 46: 0.46 ± 0.06), above half in 13 of 16. At 12,000 steps it was the same: 0.70 and 16 of 16.

In the living world, started from the evolved populations and run for 800 steps (`analysis/bad_bites.py`), 22 ± 1 % of what hunters bite out is poisonous,
against 34 ± 2 % when their learning gene is removed. They then have 201 ± 18 births and 111 ± 13 rescues, against 154 ± 18 and 178 ± 21.

All three predictions were right. **This is the first world in which both species need to learn.** Giving hunters a question whose answer
changes did what 48 rounds of better prey did not.

But they are poor hunters: 0.08 ± 0.01 kills per hunter (round 46: 0.19), no lineage with real hunting, and about three times as many rescues
as in round 46 (3246 against 1108). A hunter that learns gets little from it in absolute terms (5 energy in 600 steps), because half of the prey
is useless and it must be poisoned to find out which half. The selection for learning is clear, but the living of hunters depends on rescue.

## Round 50: prey that makes its own poison
Until now the program decided which coat was poisonous. Now every grazer inherits whether it makes poison (gained or lost in 2 % of
divisions). Poison costs energy at every step, in return for which hunters that bite the cell get sick. Coats are passed on faithfully
(the other one in 1 % of divisions). Poison and coat both come from the mother, so a pair can stay together. Two things known from nature can now evolve, or not:

- a **warning scent**: poison is common in one coat and rare in the other, so learning whom not to eat pays;
- **mimics**: harmless cells with the warning coat, protected by what others pay for.

Short trials (`analysis/mimicry.py`, 4 worlds each, 6,000 steps, mean over the last 4,000), share of grazers with poison:

| cost per step | hunters learn | hunters cannot learn |
|---|---|---|
| 0.01 | .74 ± .06 | .53 ± .07 |
| 0.03 | .57 ± .11 | .35 ± .09 |
| 0.08 | .25 ± .02 | .26 ± .08 |

Dear poison is rare, and hunters then live without much rescue (161 births and 28 rescues in 500 steps, against 77 and 95 at cost 0.03).

The long run: cost 0.03, seeds 1-12, 20,000 steps, hunters that learn or cannot (their learning gene is set to 0), `runs/exp44`. Measured from step 5,000 on.

Predictions, written down before the run:

1. Poison is more common where hunters learn: by at least 0.1 on average, and more than 2 standard errors.
2. The coats tell more about poison where hunters learn: the difference in share of poison between the coats is larger than with hunters that cannot learn, by more
   than 2 standard errors. (In the trials .29 and .25. I am not sure of this one.)
3. Mimicry pays: where hunters learn, harmless cells in the more poisonous coat lose less to bites than harmless cells in the other coat, in at least 9 of 12 worlds.
   Where they cannot learn, there is no such difference.

Results from step 5,000 on (12 worlds each, mean ± standard error; `analysis/mimicry_read.py`):

| | hunters learn | hunters cannot learn | difference |
|---|---|---|---|
| Share of grazers with poison | .61 ± .02 | .48 ± .02 | **.13 ± .03** |
| Share of bites that are bad | .29 ± .01 | .36 ± .02 | -.06 ± .02 |
| Difference in share of poison between the coats | .22 ± .01 | .23 ± .02 | -.01 ± .02 |
| How much the coat tells about poison (0 nothing, 1 all) | .06 ± .01 | .07 ± .01 | -.01 ± .01 |
| Bites into toxic cells, per bites into harmless ones of the same coat | .17 | .45 | |
| Bites into mimics, per bites into harmless cells of the other coat | .92 | 1.05 | |
| Worlds where mimics lose less | 9 of 12 | 6 of 12 | |

1. **Right.** Learning enemies make poison worth its cost. A hunter that learns lets go of what made it sick, so the cell that pays for the poison
   is the one that is saved.
2. **Wrong.** No warning scent evolved: the coat tells next to nothing, with or without learning. In hindsight this has to be so. With two coats, whatever
   scent means "poison" is free for harmless cells to take, they pay nothing for it, and toxic cells have nowhere to go.
3. **Right by the count, but weak.** 9 of 12 is what I asked for; the size of the advantage (8 %) is only 1.3 standard errors from none, and it does not differ
   clearly from that with hunters that cannot learn. I do not count this as shown.

So poison evolved and is held up by learning, but as a defence and not as a signal. A lasting signal probably needs more than two scents, so that honest cells can move on
when mimics arrive.

## Round 51: dear poison, and hunters that live by themselves
In rounds 49 and 50 hunters were rescued more often than born. In the trials with poison at 0.08 per step only a quarter of the prey was poisonous and hunters had
161 births for 28 rescues. Do both species still need learning there, and do hunters become better at it?

Condition "..., quick swaps, plastic, dear poison" (poison cost 0.08, otherwise as round 50), seeds 281-296, 30,000 steps, `runs/exp45`.

Predictions, written down before the run:

1. Hunters are rescued less than half as often as in round 49 (3246 per lineage).
2. Hunters depend on learning in at least 10 of 16 lineages. Fewer than in round 49 (16), because less of the prey is bad.
3. Kills per hunter above 0.15 (round 49: 0.08), but real hunting in at most 4 of 16.
4. Grazers depend on learning in at least 10 of 16.

Results after 30,000 steps (16 lineages, mean ± standard error):

| | round 49, the program decides | dear poison |
|---|---|---|
| Hunters: energy from prey, with / without learning | 5.0 / 0.5 | 4.5 ± 1.1 / 1.3 ± 0.6 |
| Lineages where hunters depend on learning | 16 of 16 | 16 of 16 |
| Kills per hunter | .08 ± .01 | .09 ± .01 |
| Hunters rescued | 3246 ± 146 | 3161 ± 285 |
| Grazers: calm food, with / without learning | 82 / 54 | 77 ± 4 / 43 ± 3 |
| Lineages where grazers depend on learning | 14 of 16 | **16 of 16** |

1. **Wrong.** Hunters were rescued as often as before.
2. **Right**: 16 of 16.
3. **Wrong** about kills (.09, not above .15), right that real hunting is rare: none.
4. **Right**: 16 of 16, the first time that every lineage of both species needs to learn.

Why the trial misled me: it lasted 6,000 steps, and poison went on spreading. After 30,000 steps 47 % of the prey makes it, though it is dear, and not 25 %.
The lineages differ much, from 9 to 84 %, and where the prey is poisonous hunters get little: the correlation of the share of poison with the
energy hunters get is -0.82 over the 16 lineages, with their kills -0.68. (The share of poison also works in the test itself, so part of this is not
evolution but the menu.) The prey found a defence and the hunters have no answer to it. Something must let hunters strike back, or the race is over.

## Round 52: eight coats instead of two
With two coats no warning scent evolved (round 50), perhaps because toxic cells could not move away from their mimics. Now there are eight coats (`n_coats`). A child
has one of the other seven in 1 % of divisions. Hunters taste and remember each coat, and what they learnt steers them by all eight scents.

Poison cost 0.03, seeds 1-12, 20,000 steps, hunters that learn or cannot, `runs/exp46`, to compare with `runs/exp44`. Measured from step 5,000 on.
With more coats, small groups differ more by chance, so only the difference from hunters that cannot learn counts.

Predictions, written down before the run:

1. The coat tells more about poison where hunters learn than where they cannot, by more than 2 standard errors.
2. Mimics are protected where hunters learn: harmless cells in coats where more than half of the cells are toxic lose less to bites than harmless cells in the other coats, in
   at least 9 of 12 worlds and by at least 20 % on average.
3. The coats turn over faster where hunters learn: the commonest coat is replaced by another more often.

Results (12 worlds each, mean ± standard error; `analysis/coats_read.py`):

| | hunters learn | hunters cannot learn | difference |
|---|---|---|---|
| Share of grazers with poison | .65 ± .02 | .53 ± .03 | .12 ± .04 |
| How much the coat tells about poison | .13 ± .02 | .16 ± .02 | -.03 ± .02 |
| Bites into harmless cells in mostly toxic coats, per bites into harmless cells in other coats | .71 (11 of 12 worlds) | .68 (12 of 12) | |
| Chance that the commonest coat is another one 500 steps later | .15 ± .03 | .15 ± .02 | .00 ± .03 |
| Coats in use (effective number, of 8) | 1.8 ± .1 | 1.9 ± .1 | |

All three predictions were **wrong**. The coat tells more than with two coats, but no more where hunters learn, so that is chance and descent, not selection for a signal.

The second one is a warning to me. Taken alone, mimics lose 29 % less in 11 of 12 worlds, just as predicted. But the same is true where no hunter
can learn, so it is not what hunters know about the coat. Likely cells in such coats live among toxic relatives, where hunters are sick or dead.
Without the control I would have reported mimicry.

What did repeat is that learning hunters make poison commoner (.13 in round 50, .12 now). Poison saves its owner at the first bite, so it needs no advertising. I leave
warning scents here.

## Round 53: hunters answer with an antidote
Hunters can inherit an antidote (0 to 1, changes by about 0.08 per division), which costs energy. At 0 poisonous prey does full harm, at 1 it is food like any other.

Trials of 15,000 steps, 3 worlds each, means over the last 2,500 steps:

| | antidote | hunter births per 500 steps | rescued |
|---|---|---|---|
| full antidote costs 0.02 | .92, .72, .86 | 567, 278, 349 | 0, 26, 22 |
| costs 0.06 (nearly the base cost of a hunter, 0.07) | .84, .74, .91 | 510, 486, 458 | 13, 19, 11 |
| costs 0.02 but does nothing (chance alone) | .29, .31, .33 | 70, 131, 32 | 122, 105, 199 |

The antidote rises in every world within a few thousand steps, far above chance, and for the first time since poison came hunters live without being rescued. Poison does not vanish, and
nothing goes round in circles in this time.

Condition "..., quick swaps, plastic, antidote" (poison 0.03, antidote 0.06), seeds 281-296, 30,000 steps, `runs/exp47`. Now that hunters live by
what they catch, selection on their brains should be stronger. But what is inborn need not be learnt.

Predictions, written down before the run:

1. Hunters are rescued less than a quarter as often as in round 51 (3161 per lineage).
2. Inborn antidote replaces learning: hunters depend on learning in at most 8 of 16 lineages (round 51: 16).
3. Hunters become better: at least 0.2 kills each on average, and real hunting in at least 4 of 16 (round 51: .09 and none).
4. Grazers still depend on learning in at least 10 of 16.

Results after 30,000 steps (16 lineages, mean ± standard error; hunters keep their inherited antidote in the test):

| | round 51, no antidote | with antidote |
|---|---|---|
| Hunters: energy from prey, with / without learning | 4.5 / 1.3 | **15.8 ± 2.4 / 10.6 ± 2.3** |
| Lineages where hunters depend on learning | 16 of 16 | 14 of 16 |
| Kills per hunter, with / without brain | .09 | **.31 ± .05 / .08 ± .01** |
| Real hunting (at least .3 kills and twice as many as without brain) | 0 of 16 | **7 of 16** |
| Hunters rescued | 3161 ± 285 | 1553 ± 277 |
| Grazers: calm food, with / without learning | 77 / 43 | 66 ± 3 / 47 ± 5 |
| Lineages where grazers depend on learning | 16 of 16 | 13 of 16 |

The antidote stands at .83 on average (.58 to .92), and 43 % of the prey is poisonous (2 to 94 %).

1. **Wrong.** Hunters are rescued half as often, not a quarter as often. After 12,000 steps it was still 844 per lineage.
2. **Wrong, and luckily so**: 14 of 16 still depend on learning. The antidote did not replace it: what learning adds is as large as before (5.2 energy, round 51: 3.2), on top of much more
   that is inborn. Relative to what they catch, learning matters less.
3. **Right**: .31 kills each, and real hunting in 7 of 16.
4. **Right**: 13 of 16.

What exactly the hunters now learn is open. With a good antidote poisonous prey tastes good, so there is little left to avoid. Learning may rather tell them that the scent of prey is worth following,
which could in principle be inborn.

## Round 54: several poisons, each with its own antidote
One antidote settles the matter for the hunters. With three kinds of poison (`n_poisons=3`) and a price for each antidote, a hunter can hardly afford all three. Then the rarest poison should protect best until it
becomes common: a race without end, in which what is inborn is always a little out of date, and learning stays useful.

First a trial (`runs/exp48`): 20,000 steps, 4 worlds each, antidote cost 0.06 per kind: one poison; three poisons; three poisons with antidotes that do nothing (chance alone). If there is a race, the
commonest poison changes more often with working antidotes than with the useless ones, and a poison gains while the antidote against it is low.

Results from step 5,000 on (4 worlds each, mean ± standard error; `analysis/race_read.py runs/exp48`):

| | one poison | three poisons | three, useless antidotes |
|---|---|---|---|
| Share of prey that is poisonous | .39 | .74 | .75 |
| All antidotes of a hunter together | .84 of 1 | 2.15 of 3 | .72 of 3 |
| Hunters born / rescued per 500 steps | 441 / 17 | 258 / 57 | 25 / 211 |
| Commonest poison replaced (in 30 periods) | | 11.5 ± 1.4 | 9.3 ± .5 |
| A poison gains where the antidote against it is low (correlation) | | **.31 ± .01** | .03 ± .05 |
| An antidote rises where the poison is common (correlation) | | .09 ± .09 | -.06 ± .02 |

Half a race. The prey does run: in all 4 worlds the poisons spread against which hunters are weak, and with useless antidotes nothing of the kind happens. But hunters do not chase: they simply pay for all
three antidotes and keep them all high. The price does not make them choose, and the commonest poison is not clearly replaced more often. Small populations turn over by chance anyway.

Second trial (`runs/exp49`): a body has room for one full antidote only (`antidote_total=1`): more of one is less of the others. Same length and seeds, with working antidotes, useless antidotes, and
working antidotes but hunters that cannot learn. Expected, before the run: antidotes now rise against the common poison (correlation above .2), the commonest poison is replaced more often than with useless
ones, and hunters that learn have more births than those that cannot, since they cannot be safe from everything by birth.

Results from step 5,000 on (4 worlds each, mean ± standard error; `analysis/race_read.py runs/exp49`):

| | working antidotes | working, hunters cannot learn | useless antidotes |
|---|---|---|---|
| Share of prey that is poisonous | .78 | .71 | .71 |
| A poison gains where the antidote against it is low (correlation) | .31 ± .06 | .29 ± .03 | -.09 ± .03 |
| An antidote rises where the poison is common (correlation) | .16 ± .11 | .22 ± .09 | .02 ± .02 |
| Commonest poison replaced (in 30 periods) | 12.3 ± 1.7 | 10.5 ± 2.1 | 6.3 ± 2.0 |
| Hunters born / rescued per 500 steps | 65 / 176 | 79 / 171 | 34 / 207 |

Now both sides chase each other: with working antidotes (8 worlds, both columns) antidotes follow the common poison in 6 of 8 worlds, .19 ± .07 on average, and the commonest poison is replaced about 11
times instead of 6. That is the race I was looking for, if a noisy one. But **learning does not help** (65 births against 79, no difference), and hunters live by rescue again. The reason is plain
afterwards: three quarters of the prey is poisonous and nothing tells a hunter which poison it has before it. There is nothing to learn.

Third trial (`runs/exp50`): each poison has its own smell (`poison_smells`, `n_coats=4`: coat a is harmless, b to d are the three poisons). What a smell means then depends on the hunter's own antidote, which
changes from mother to child, so a hunter has to find out what it can eat. Poison costs 0.03 or 0.08 per step; hunters can learn or cannot; 4 worlds each, 20,000 steps. Expected, before the run: where hunters
learn they have at least 1.5 times as many births, at both prices, and the share of bad bites is lower. A caution: by single senses hunters smell only the first two coats, the others only as learnt scent. If
learning wins, an inborn taste for each smell has to be tested as a fair rival.

Results from step 5,000 on (4 worlds each, mean ± standard error; `analysis/race_read.py` and `analysis/warning_read.py runs/exp50`):

| | cheap poison: learn | cheap: cannot | dear poison: learn | dear: cannot |
|---|---|---|---|---|
| Hunters born per 500 steps | 39 ± 9 | 34 ± 11 | 115 ± 14 | 144 ± 17 |
| Share of bad bites | .68 | .63 | .36 | .24 |
| Share of prey that is poisonous | .85 ± .04 | .73 ± .09 | **.61 ± .05** | **.32 ± .06** |
| Bitten out of a poisonous cell / out of a harmless one | **.28** | .53 | **.29** | .53 |

Both predictions **wrong**: hunters that learn have no more births and no fewer bad bites. But the last two lines show why, and they are the first sign of warning colours (here smells) in this project. Where hunters
learn, prey that smells of poison is bitten much less: the ratio is lower than in the world without learning in 8 of 8 pairs. So poison pays better, more prey makes it (twice as much when it is dear), and that takes
away what the hunters had gained. Births per world cannot tell whether learning is good for a hunter, because the prey answers.

Fourth trial (`runs/exp51`, `analysis/same_world.py`): learners and hunters that cannot learn live in the same world and meet the same prey. Every newborn hunter draws by lot which it is, so neither half can spread.
Poisons with a smell (cheap, dear), poisons without one, and the single poison of round 53; 4 worlds each, 20,000 steps. Expected, before the run: with smells, learners have more children per step lived in at
least 7 of 8 worlds and by at least a third; without smells there is no clear difference.

Results from step 5,000 on (children per 1,000 steps that hunters lived; 4 worlds each; `python3 analysis/same_world.py runs/exp51`):

| | can learn | cannot learn | ratio (geometric mean) | learners ahead |
|---|---|---|---|---|
| Smells, cheap poison | 2.86 | 0.41 | **7.7** | 4 of 4 |
| Smells, dear poison | 6.11 | 1.83 | **3.5** | 4 of 4 |
| Three poisons without smell | 2.17 | 0.55 | 3.3 | 4 of 4 |
| One poison without smell (round 53) | 8.26 | 3.38 | 2.6 | 4 of 4 |

(The first world without smells had only 6 births in all and says nothing by itself.)

**Right** for the smells: learners are ahead in 8 of 8 worlds, by far more than a third. **Wrong** for the others: I expected no clear difference, and learners have about three times as many children there too. So
learning is worth a lot to a single hunter in every one of these worlds, although worlds of learners have no more births than worlds without them: the prey takes the gain away. That is a race in which
each side must run to stay in place.

But that learners also win where no smell tells of poison shows that part of it is no skill. Hunters steer and strike by the taste they have learnt, which is 0 for those that cannot learn: these do not know
that prey is food at all. An inborn taste could tell them.

Fifth trial (`runs/exp52`): the same four worlds, but every hunter inherits a taste for each coat (`inborn_taste_sd=0.1`, -1 to 1, from its mother). It works through the same channels as what is learnt;
learners begin with it and correct it. Now those that cannot learn have a fair rival to learning. Expected, before the run: without smells the learners' lead shrinks below 1.5. With smells it also shrinks,
but they stay ahead in at least 6 of 8 worlds and by at least 1.3, because poisons and antidotes change too fast for an inborn taste.

Results from step 5,000 on (children per 1,000 steps that hunters lived; 4 worlds each; `python3 analysis/same_world.py runs/exp52`):

| | can learn | inborn taste only | ratio (geometric mean) | before, without inborn taste | learners ahead |
|---|---|---|---|---|---|
| Smells, cheap poison | 1.70 | 1.06 | **1.63** | 7.7 | 4 of 4 |
| Smells, dear poison | 4.54 | 3.54 | **1.29** | 3.5 | 4 of 4 |
| Three poisons without smell | 3.38 | 1.90 | **1.72** | 3.3 | 4 of 4 |
| One poison without smell | 7.83 | 6.25 | **1.26** | 2.6 | 4 of 4 |

The inborn taste takes most of the lead away, as suspected: much of it was only knowing that prey is food. What remains is real: **learners are ahead in 16 of 16 worlds**, by 26 to 72 %. This is the strictest
test of learning so far: same world, same prey, same brains, drawn by lot, and a rival that inherits its knowledge.

- With smells: **right**, ahead in 8 of 8 (6 expected), by 1.45 on average over both prices (1.3 expected), though with dear poison alone it is 1.29.
- Without smells: half **wrong**. The lead is below 1.5 with one poison, but 1.72 with three.
- So a smell for each poison does not make learning more useful than it is without. Without smells learners probably still profit because families share a coat and a poison, so a coat tells something about poison
  in one place for a while. I have not tested that.

## Round 55: the smelling poisons at full length
Condition "..., quick swaps, plastic, smelling poisons": three dear poisons (0.08) with a smell each, room for one antidote, inborn tastes. Seeds 297-312, 30,000 steps, `runs/exp53`. In the test "without learning"
hunters keep their inborn taste, so the bar is higher than in rounds 49 to 53.

Predictions, written down before the run:

1. Hunters depend on learning in at least 8 of 16 lineages.
2. Real hunting in at least 3 of 16, fewer than in round 53 (7), because hunters cannot be safe from all poisons.
3. Grazers depend on learning in at least 10 of 16.
4. Hunters are rescued more often than in round 53 (1553 per lineage) but less than in round 51 (3161).

Results after 30,000 steps (16 lineages, mean ± standard error):

| | round 53, one poison | three smelling poisons |
|---|---|---|
| Hunters: energy from prey, with / without learning | 15.8 / 10.6 | 4.3 ± 1.3 / 2.9 ± 1.2 |
| Lineages where hunters depend on learning | 14 of 16 | 10 of 16 |
| Kills per hunter, with / without brain | .31 / .08 | .10 ± .02 / .09 ± .02 |
| Real hunting | 7 of 16 | **0 of 16** |
| Hunters rescued | 1553 | **6155 ± 467** |
| Grazers: calm food, with / without learning | 66 / 47 | 77 ± 4 / 46 ± 4 |
| Lineages where grazers depend on learning | 13 of 16 | 14 of 16 |
| Share of prey that is poisonous | .43 | .72 |

1. **Right**, but on a very low level: 10 of 16.
2. **Wrong**: no real hunting at all. Hunters with a brain do no better than those without.
3. **Right**: 14 of 16.
4. **Wrong**: hunters are rescued twice as often as even in round 51. The prey has won.

Two things evolution found by itself: in 15 of 16 lineages hunters are born liking the smell of harmless prey more than that of the poisons (.49 against -.11), and poison became as common when dear (72 %) as it is
when cheap, because its smell now protects it.

Why does poison not become rarer when hunters are starving? I suspect my own rule. Whenever fewer than 40 hunters live, new ones are put in at once. They bite, fall ill and die, and are replaced. So the
danger for the prey never falls, whatever it does, and poison always pays. In nature starving hunters become few, poison becomes a useless expense, harmless prey spreads, and the hunters come back.

## Round 56: hunters that are allowed to become few
Trial (`runs/exp54`, `analysis/few_hunters.py`), the world of round 55, 20,000 steps, 4 worlds each: at least 40 hunters (as before); at least 10; and at least 40 in a world of four times the size, which is the same density as
10 but with less luck. Expected, before the run: with 10 and in the large world less of the prey is poisonous (below .5, against about .7), and hunters are born more often than they are rescued. The number of
hunters and the share of poison go up and down, poison following the hunters: the correlation of the number of hunters with the change of the share of poison over the next 1,000 steps is above .2.

Results from step 5,000 on (4 worlds each, mean ± standard error; `python3 analysis/few_hunters.py read runs/exp54`):

| | at least 40 | at least 10 | four times the space, at least 40 |
|---|---|---|---|
| Share of prey that is poisonous | .78 ± .05 | .45 ± .04 | **.34 ± .02** |
| Hunters born / rescued per 500 steps | 68 / 167 | 89 / 18 | **426 / 21** |
| Share of bad bites | .53 | .20 | .17 |
| Number of hunters, lowest to highest | 39 to 121 | 9 to 122 | 39 to 347 |
| Poison rises when hunters are many (correlation) | .37 ± .06 | .30 ± .04 | .19 ± .09 |

The first two predictions are **right**: with hunters that may become few, poison drops below .5, and hunters are born far more often than rescued, 20 times as often in the large world. So round 55 was lost by the
prey's opponent because of my rescue rule, not because of the poisons. The third is **right** for 10 hunters and just missed in the large world (.19, expected .2), and says little anyway, since it holds
with 40 hunters as well: even there poison follows the hunters.

The large world is now the most natural one so far. Nobody is kept alive by the program except in the deepest troughs, the number of hunters goes up and down tenfold, and poison rises and falls between 10 and 64 %.

## Round 57: the living large world at full length
Condition "..., plastic, smelling poisons, large": four times the space, at least 40 hunters, otherwise round 55. Seeds 313-328, 30,000 steps, `runs/exp55`, tested in the same small world as round 55.

Predictions, written down before the run:

1. Real hunting in at least 5 of 16 lineages (round 55: none).
2. Hunters depend on learning in at least 10 of 16, though they keep their inborn taste in the test.
3. Grazers depend on learning in at least 12 of 16.
4. Fewer than 2000 hunters are rescued per lineage (round 55: 6155), although the world is four times as large.

Results after 30,000 steps (16 lineages, mean ± standard error):

| | round 55, small world | round 57, large world |
|---|---|---|
| Hunters: energy from prey, with / without learning | 4.3 / 2.9 | 9.1 ± .9 / 7.9 ± 1.1 |
| Lineages where hunters depend on learning | 10 of 16 | 9 of 16 |
| Kills per hunter, with / without brain | .10 / .09 | .15 ± .02 / .11 ± .02 |
| Real hunting | 0 of 16 | **0 of 16** |
| Hunters rescued | 6155 | **1160 ± 192** |
| Grazers: calm food, with / without learning | 77 / 46 | 85 ± 2 / 62 ± 3 |
| Lineages where grazers depend on learning | 14 of 16 | 14 of 16 |
| Share of prey that is poisonous | .72 | .32 |

1. **Wrong**: no real hunting in any lineage.
2. **Wrong**, by one: 9 of 16 (10 at step 12,000).
3. **Right**: 14 of 16.
4. **Right**: 1160, though the world is four times as large.

In 14 of 16 lineages hunters are again born liking the harmless smell most (.52 against -.11).

But the test itself is in doubt. The arena has 60 grazers in a quarter of the space, where the large world has about 1000 in all, so there is about a quarter of the prey per area. Hunters get a standard body, and many must
starve half-way, after which they still count. What a hunter tears out there (9 energy in 600 steps) would not even pay its basic upkeep (42), and yet at home the same hunters live and multiply. So the arena does
not show how they hunt at home.

## Round 58: hunters tested where they live
`analysis/own_ground.py`: the hunters of round 57 at step 30,000 with their own bodies, among 1000 of their own grazers in the large world, 300 steps, no births, 12 worlds per lineage. In each world there are 15 whole
hunters and 15 each without brain, memory, learning, the smell of prey (with what they learnt about it), and the sense of vibration. Everything is counted per step that a hunter lives.

Predictions, written down before the run (only one trial world, of lineage 313, was seen, to check that the program works):

1. Whole hunters kill at least 1.5 times as often as those without a brain, on average, and at least twice as often in 5 or more of 16 lineages.
2. Whole hunters get more energy than those without learning in at least 12 of 16.
3. They bite into poison less often than those without learning in at least 12 of 16.
4. The smell of prey is worth more energy than the sense of vibration.

Results (`runs/exp56`, 16 lineages, mean ± standard error; "best" is the number of lineages where whole hunters do better):

| Hunters without ... | energy per 100 steps | kills per 1000 steps | share of time with prey in reach | share of bites into poison |
|---|---|---|---|---|
| nothing (whole) | 31.0 ± 3.2 | 10.3 ± 1.5 | .192 ± .009 | .156 ± .026 |
| brain | 25.0 ± 3.6 (best 13) | 7.2 ± 1.1 (best 14) | **.209** ± .014 (best 4) | .166 ± .036 (best 9) |
| memory | 33.4 ± 3.6 (best 3) | 10.1 ± 1.6 (best 8) | .197 ± .009 (best 5) | .147 ± .024 (best 6) |
| learning | 29.4 ± 3.5 (best 11) | 8.7 ± 1.4 (best 14) | .209 ± .011 (best 2) | .184 ± .034 (best 10) |
| smell of prey | 33.1 ± 3.3 (best 6) | 9.7 ± 1.3 (best 12) | .193 ± .009 (best 5) | .137 ± .021 (best 6) |
| vibration | 30.6 ± 3.2 (best 9) | 9.3 ± 1.1 (best 11) | .185 ± .010 (best 11) | .133 ± .021 (best 6) |

1. **Wrong**, narrowly: 1.43 times the kills of the brainless, and twice as many in 3 lineages, not 5.
2. **Wrong**, narrowly: 11 of 16.
3. **Wrong**: 10 of 16.
4. **Wrong**: without the smell of prey hunters get no less energy at all.

The old arena did hide something: at home hunters kill about once in 100 steps and live well from it. But the verdict stays: they do not chase. Hunters without a brain have prey in reach *more* often than whole ones.
With a spike of length 2 a bite hits from 4.8 away, though two cells touch at 2, and prey is so dense that a hunter drifting about has some in reach a fifth of the time. Whoever need not search has no use for a nose.
What the brain adds is a somewhat better bite once the prey is there.

## Round 59: short bites
How far a bite reaches is now a setting (`reach`, and `spike_reach` per unit of spike length; the usual values change nothing). The large world of round 57, 20,000 steps, 4 worlds each (`runs/exp57`, `analysis/reach.py`):
usual bites (a spike of length 2 hits from 4.8 away), shorter (3.0) and short (1.8, so cells must touch). At the end the hunters are watched at home as in round 58, in 24 worlds per lineage.

Predictions, written down before the run (a try of 500 steps showed only that newborn species with short bites starve at first):

1. The shorter the bites, the more the brain is worth: kills of whole against brainless hunters rise from about 1.4 times to at least 2 (shorter) and at least 3 (short).
2. With shorter bites whole hunters have prey in reach more often than brainless ones in at least 3 of 4 worlds, which they do not with usual ones.
3. With shorter bites the senses for prey (smell or vibration) are worth at least a fifth of the kills.
4. With short bites hunters live mostly on rescue (more rescued than born) in at least 2 of 4 worlds: it may be too hard.

Results (4 worlds each, mean ± standard error):

| | usual bites (4.8) | shorter (3.0) | short (1.8) |
|---|---|---|---|
| Kills per 1000 steps, whole / without brain | 13.3 / 11.5 | 6.8 / 6.0 | 1.8 / 1.3 |
| Share of time with prey in reach, whole / without brain | .252 / .262 | .119 / .126 | .056 / .062 |
| Energy per 100 steps, whole / without brain | 24 / 22 | 25 / 23 | 10 / 9 |
| Hunters born / rescued per 500 steps | 426 / 21 | 336 / 19 | 214 / 27 |
| Speed gene of hunters / grazers | 1.0 / 1.5 | 1.0 / 1.5 | .9 / 1.5 |
| Share of prey that is poisonous | .34 | .26 | .18 |

1. **Wrong**: all kills of four worlds taken together, whole hunters kill 1.15, 1.13 and 1.34 times as often as brainless ones. Nowhere near 2 or 3.
2. **Wrong**: in none of 4 (shorter) and 1 of 4 (short).
3. **Wrong**: neither smell nor vibration is worth a fifth of the kills at any length of bite.
4. **Wrong**, for the better: hunters with short bites live on their own.

So making the chase necessary did not bring it about.

## Round 60: would chasing pay at all?
Not evolved but built by hand (`analysis/chaser.py`, no prediction was written down): in the final worlds of round 59 some hunters get a brain of one single connection, "turn towards the movement you feel", and otherwise
swim and bite at full strength. The cruiser is the same without that connection. "Fast" means the highest speed gene, 1.8. Per 100 steps, 12 tests in each of 4 worlds (`runs/exp58/chaser.json`):

| | usual: kills | energy left | shorter: kills | energy left | short: kills | energy left |
|---|---|---|---|---|---|---|
| evolved hunter | 1.2 | 12 ± 1 | .6 | 16 ± 3 | .20 | 8 ± 1 |
| cruiser | 1.7 | 5 ± 7 | .9 | 20 ± 6 | .29 | 0 ± 5 |
| chaser | **4.3** | **31 ± 8** | **1.9** | **46 ± 11** | **.76** | **16 ± 6** |
| chaser, fast | 5.3 | 31 ± 7 | 3.0 | 54 ± 16 | 1.6 | 27 ± 8 |

"Energy left" is what the prey gave less what swimming cost.

One connection makes a hunter kill three to four times as often and leaves it with two to three times the energy. Chasing pays at every length of bite; evolution just has not found it. In 11 of the 12 worlds hardly any hunter
has a path from the feeling of movement to its turning (`reflex`, or through a neuron), and in several most hunters have even lost the sense itself. In the twelfth (usual bites, seed 3) evolution did find it: 77 % turn
towards prey. So the obstacle is the search, not the world. Either the connection appears too seldom, or it does not spread when it appears.

## Round 61: chasers released among evolved hunters
`analysis/release.py`: the 12 worlds of round 59 go on living for 3000 steps with 100 hunters, of which 20 get the hand-made brain ("chaser"), or keep their evolved brain and get only the connection and the sense ("grafted"),
or stay as they are ("same", to show luck). A label without effect follows their descendants; mixing of genes is off so that it stays true.

Predictions, written down before the run:

1. Chasers make up more than half of the hunters at the end in at least 9 of 12 worlds, the "same" in at most 3.
2. Grafted hunters too, in at least 7 of 12: one useful connection is enough, whatever else is in the brain.
3. Where chasers take over there are fewer grazers at the end than in the "same" world.

Two starts failed (a wrong folder, then a crash, because brains without any neuron cannot divide); no shares were seen. They led to two changes before the real run. Chasers get an idle neuron. And since every child loses
about one connection, a brain with only one would lose its skill in every child, whatever it is worth (evolved hunters have 30 to 210 connections and hardly notice). So chasers are copied a hundred times as carefully
(`care` .01), and a fourth kind, "careful", shows what that alone is worth to evolved hunters. Added prediction: careful ones make up more than half in at most 4 of 12.

Results (`runs/exp59`), share of the 20 newcomers' descendants among the hunters after 3000 steps:

| | usual bites | shorter | short | over half |
|---|---|---|---|---|
| same | 0 0 0 0 | 0 0 0 0 | 0 0 0 0 | 0 of 12 |
| careful | 0 0 0 0 | 0 0 0 0 | 0 1 0 0 | 1 of 12 |
| grafted | 0 0 0 0 | 0 0 0 1 | 1 1 1 .12 | 4 of 12 |
| chaser | 0 1 0 1 | 1 .16 1 1 | 0 0 1 0 | 6 of 12 |

1. **Wrong**: 6 of 12, not 9, though against 0 of the same and 1 of the careful ones.
2. **Wrong**: 4 of 12, not 7. With short bites, where chasing is most needed, 3 of 4.
3. **Right**, but barely: fewer grazers than in the same world in 4 of these 6.

The added one is **right**: 1 of 12.

Chasing spreads, 10 times in 24 against once in 24, so the living world does not punish it. What surprised me is that nearly every world ends with all or nothing, and mostly within 1000 steps, about ten generations, even where the
newcomers are no different at all. Without luck 20 of 100 would stay near 20 for long. So a world of about 90 hunters behaves as if only a handful of them had children. A hunter that gets three times the food still loses half of
the draws when it starts with 20 cells, and would nearly always lose as a single new mutant. This may be what has kept hunters simple since round 40.

My guess at the cause: a bite tears out up to 20 energy in one step and a hunter divides at 45, so whoever lands in a crowd of prey can have several children within a few steps, and its children sit in the same crowd.

## Round 62: hunters with a gut
New settings `gut` (what is torn out goes there first; the fuller it is, the weaker the bite) and `gut_flow` (energy per step passed on to the body). With a gut of 20 and a flow of 1 a hunter in a crowd can have about one child in
25 steps. An average hunter gets .2 to .9 per step, so the gut hardly limits it. The release of round 61 again with and without a gut (kinds same, grafted, chaser), and now the founders' families are counted:
"families" is the number of equally large families that would be as diverse (inverse Simpson index).

Predictions, written down before the run:

1. After 1000 steps hunters with a gut have at least twice as many families left as those without.
2. Chasers take over (more than half) in at least 9 of 12 worlds with a gut, the grafted in at least 7.
3. The "same" ones still make up between 5 and 50 % after 1000 steps in at least 6 of 12 worlds with a gut.

(Before the run I saw 400 steps of two worlds each, to check the program: 1.6 and 3.3 families without, 3.5 and 5.5 with a gut. So prediction 1 is no longer quite blind. They also show a crash to 40 hunters within 200 steps,
when all founders have used up what they started with.)

Results (`runs/exp60`, 12 worlds of each kind):

| | with a gut | without (round 61 again) |
|---|---|---|
| Hunter families left after 500 / 1000 / 3000 steps | 4.9 / 2.9 / 1.4 | 3.4 / 2.1 / 1.1 |
| Grazer families left after 500 / 1000 / 3000 steps | 14.2 / 7.4 / 2.3 | 11.6 / 5.8 / 2.2 |
| Hunters born per 500 steps | 155 | 427 |
| Over half at the end: same | 1 of 12 | 0 of 12 |
| grafted | 7 of 12 | 4 of 12 |
| chaser | 7 of 12 | 6 of 12 |

1. **Wrong**: 1.4 times as many families, not twice.
2. **Half right**: the grafted reach their 7, the chasers 7 instead of 9.
3. **Right**, just: 6 of 12.

The gut helps a little, and differences of one to three worlds in 12 may be luck themselves. Most of the lottery has another cause: even of about 1000 grazers only six or seven families are left after 1000 steps. Children are
born next to their mother, so whoever sits where food springs up fills that place with its family. That is how life on a surface works, and I leave it.

If luck stays, useful changes must be tried more often. A connection from one left-right sense to turning is one of several hundred possible ones and starts weak. Roughly one hunter in a thousand gets the one
that makes it chase, so about 15 in 20,000 steps, and most of these families die out by accident.

## Round 63: connections that follow the body
In animals wiring is not laid at random between any two parts: what is felt on one side grows towards the muscles of a side. New setting `body_plan`: this share of new connections runs from one of the left-right senses
straight to turning, strong (sd 2 instead of .5), and brings the sense along if it is missing. Towards or away is left to chance, and so is which sense. The number of new connections stays the same.

The large world with shorter bites (3.0), 20,000 steps, seeds 1-4, tested as in round 59 (`runs/exp61`, `python3 analysis/reach.py make folder plan`): body plan .2 and gut 20, body plan alone, gut alone. The fourth corner
is "shorter" of round 59, where no hunter and no grazer worth mentioning turns by the movement it feels.

Predictions, written down before the run:

1. With body plan and gut more than half of the hunters turn towards prey in at least 3 of 4 worlds, with the body plan alone in at least 2, with the gut alone in at most 1.
2. With both, whole hunters kill at least twice as often as brainless ones (all four worlds together; round 59: 1.13).
3. The prey answers: with both, more than half of the grazers turn away from hunters in at least 2 of 4 worlds.
4. The brain then needs its senses: without vibration hunters kill at least a third less.

Results (`runs/exp61`, 4 worlds each, mean ± standard error):

| | neither (round 59) | gut | body plan | both |
|---|---|---|---|---|
| Hunters that turn towards prey, per world | 0 0 0 .02 | 0 0 0 0 | **1.0 .93 .87 .95** | .05 0 1.0 .95 |
| Grazers that turn away from hunters | 0 .01 0 0 | .01 0 .02 .01 | .13 .19 .44 .55 | .58 .39 .28 .22 |
| Kills per 1000 steps, whole hunters | 6.8 ± 1.8 | 2.3 ± .2 | 7.3 ± .6 | 2.3 ± .6 |
| ... without brain | 6.0 ± 2.1 | 1.8 ± .2 | 4.9 ± .4 | 1.6 ± .4 |
| ... without vibration | 6.7 ± 1.5 | 2.3 ± .2 | 4.5 ± .3 | 1.6 ± .3 |
| Whole against brainless, all worlds together | 1.13 | 1.22 | **1.50** | 1.48 |
| Energy per 100 steps, whole / without brain | 25 / 23 | 12 / 10 | 24 / 16 | 10 / 8 |

1. **Two of three right**: with the body plan alone hunters chase in 4 of 4 worlds (at least 2 expected), with the gut alone in none. With both it is 2 of 4, not 3.
2. **Wrong**: 1.48 times, not twice.
3. **Wrong**: more than half of the grazers turn away in 1 of 4. But a good part does in every world with the body plan, and hardly any without it.
4. **Wrong** for both together, by a hair (30 % fewer kills without vibration), and right for the body plan alone (38 % fewer).

The chase has evolved, in every world where the body plan works alone, without anybody being told whom to follow. It is the first sense of hunters that matters to them at all. The gut does not help the discovery: with slow
digestion hunters have a third of the children, so a third of the trials. Grazers use the body plan too: in nearly all worlds they turn towards food and away from their own kind, who eat it.

Less good: learning is now worth nothing to hunters (7.3 and 7.2 kills).

## Round 64: who drives whom?
Now that hunters chase, does the prey answer, and the hunters in turn? The world of "body plan" alone, new seeds 5-8, 60,000 steps (`analysis/red_queen.py`, `runs/exp62`). Hunters from 15, 30, 45 and 60 thousand steps are
then set on prey from each of these times, in 10 worlds each.

Predictions, written down before the run:

1. More than half of the hunters chase in at least 3 of 4 worlds, at step 15,000 and at 60,000.
2. More than half of the grazers turn away from hunters at the end in at least 3 of 4.
3. Hunters from the end kill at least 1.3 times as much of the prey of step 15,000 as the hunters of that time did.
4. The prey of the end loses at most .75 times as much to the hunters of step 15,000 as the prey of that time did.
5. And yet hunters and prey of the same time stay even: the kills at the end are between .7 and 1.4 times those at step 15,000 (the Red Queen: both run to stay in place).

Results (`runs/exp62`), share of hunters that turn towards prey, and kills per 1000 steps (mean of 4 worlds; whole hunters):

| World | step 15,000 | 30,000 | 45,000 | 60,000 |
|---|---|---|---|---|
| 5 | .99 | .96 | .98 | 1.0 |
| 6 | .05 | .02 | .78 | 0 |
| 7 | .83 | .95 | .98 | .01 |
| 8 | .43 | 1.0 | .47 | .61 |

| | hunters of 15,000 | 30,000 | 45,000 | 60,000 |
|---|---|---|---|---|
| Prey of 15,000 | **5.1** | 10.8 | 10.2 | 11.8 |
| Prey of 30,000 | 4.5 | **9.6** | 9.6 | 11.5 |
| Prey of 45,000 | 4.6 | 9.6 | **10.0** | 12.6 |
| Prey of 60,000 | 4.0 | 8.9 | 8.8 | **11.1** |

1. **Wrong**: 2 of 4 at step 15,000 and 2 of 4 at the end.
2. **Wrong**: .13 to .42 of the grazers turn away at the end, nowhere more than half.
3. **Right**: late hunters kill 2.3 times as much of the early prey as early hunters, and more in all 4 worlds.
4. **Wrong**, by a hair: late prey loses .78 times as much, not .75.
5. **Wrong**: hunters are winning. At the end they kill 2.2 times as much of their own prey as at step 15,000.

So it is a race, but a lopsided one: hunters have doubled, prey has gained a fifth. Most of the hunters' gain comes before step 30,000, and brainless hunters gained nearly as much (2.9 to 7.5), so much of it is in the body and in
steady swimming and biting, not in steering.

The chase is found again and again and lost again and again: on average twice per world between step 10,000 and 45,000. In that time most hunters chase for .56 ± .11 of the time (`analysis/keeping.py`). There are only
77 hunters, often down to the 40 that are kept alive. I tried six ways to have more or steadier ones in 4000 steps (smaller hunters, cheaper ones, both, reefs, leaner meals, weaker bites): none helped clearly. More
food for hunters means more hunters for a moment, then less prey, then a crash.

## Round 65: losing less
If the number of hunters cannot grow, they could at least break less. A child still loses one connection on average. Now it loses a quarter of that, while new connections that follow the body stay as common as they were
(`wire_change` .25, `body_plan` .8, so .2 per child). The price: only a sixteenth as many, .05 instead of .8 per child, new connections of any other kind, so brains may stay simple.

"careful" with seeds 5-12 against the "body plan" world with seeds 5-8 (done) and 9-12 (to run), 45,000 steps (`runs/exp63`).

Predictions, written down before the run:

1. Most hunters chase for at least .8 of the time between step 10,000 and 45,000 (now .56).
2. The chase is lost at most half as often (now 2.0 times per world).
3. Grazers keep their flight too: many (a net share of .3) turn away at least twice as much of the time (now .11).
4. The price shows: at most three quarters as many connections in hunters and grazers.

Results (`runs/exp62`, `runs/exp63`; 8 worlds each, mean ± standard error between worlds for "careful"; the two halves of the comparison are shown apart):

| | usual, seeds 5-8 | usual, seeds 9-12 | usual, all 8 | fewer losses, 8 worlds |
|---|---|---|---|---|
| Time most hunters chase | .56 | .57 | .57 | .68 ± .06 |
| Losses of the chase per world | 2.0 | 1.25 | 1.6 | 2.0 ± .5 |
| Time many grazers turn away | .11 | .26 | .19 | .23 ± .04 |
| Connections per hunter | 39 | 42 | 41 | 29 ± 7 |
| Connections per grazer | 37 | 38 | 37 | 26 ± 6 |
| Hunters | 77 | 88 | 82 | 86 ± 5 |

1. **Wrong**: .68, not .8. More than .57, but worlds differ so much that this may be luck.
2. **Wrong**: the chase is lost as often as before.
3. **Wrong**: after the first four worlds it looked like twice as much, but the four new ones show that this was luck.
4. **Right**: .71 and .68 times as many connections.

Cutting the losses by four does not keep the chase, so worn-out wiring is not the main way it is lost. Nor does it fade: it goes from nearly all hunters to none within 1000 to 3000 steps. That is what happens when a
family without it takes over.

## Round 66: is the chase worth having?
Why would a family without the chase win? Either the chase hardly pays once hunters and prey have evolved together, or it pays and is lost by luck, since so few hunters are alive. All saved populations of rounds 64 and 65
in which at least three quarters chase are put to the test (26). Hunters are 50 of their chasers and 50 copies of the same that no longer use the feeling of prey to the left or right (`analysis/worth.py`).
They live, breed and die for 1500 steps, in the usual space (two races each) and in four times the space with four times as many of everything (one race each), where luck weighs less.

Predictions, written down before the run:

1. The chase pays: in the usual space the chasers' share is at least .6 after 1500 steps.
2. But luck often beats it: they are ahead in at most three quarters of these races.
3. With four times the space they are ahead in at least .85 of the races.

Results (`runs/exp64`, mean ± standard error between races):

| Steps | 250 | 500 | 750 | 1000 | 1250 | 1500 |
|---|---|---|---|---|---|---|
| Share of chasers, usual space (52 races) | .63 | .61 | .67 | .70 | .74 | .75 ± .06 |
| ... they are ahead in | .69 | .63 | .67 | .69 | .75 | .77 |
| ... one side has died out in | .13 | .29 | .48 | .69 | .75 | .81 |
| Share of chasers, four times the space (26) | .64 | .76 | .78 | .79 | .79 | .84 ± .05 |
| ... they are ahead in | .85 | .96 | .92 | .92 | .88 | .88 |
| ... one side has died out in | 0 | .04 | .12 | .27 | .38 | .54 |

1. **Right**: .75.
2. **Wrong**, by a hair: they are ahead in .77 of the races, not at most .75.
3. **Right**: .88 with four times the space.

So the chase is worth having, and it is lost by luck. In the usual space one side is gone after about 750 steps, and in one race out of four it is the better one. That happens dozens of times in 45,000 steps. With four times the
space the better side is behind half as often, and the decision takes twice as long.

To afford more space the search for the nearest rival was rewritten (`nearest` in `ecosystem/world.py`), and the light is computed as row times column. Results are the same to the last bit; the usual space runs 1.5 times as fast and
four times the space 2.5 times as fast.

## Round 67: evolving in four times the space
If luck is what loses the chase, a larger world should keep it, with the usual number of copying mistakes. The world "larger plan" is the body-plan world of rounds 63-65 with four times the area and four times as much of
everything (up to 2880 hunters, at least 160). Seeds 13-16, 45,000 steps (`runs/exp65`, `python3 analysis/keeping.py evolve folder "larger plan" 13 14 15 16`), against the 8 usual worlds of rounds 64 and 65.

Predictions, written down before the run:

1. Most hunters chase for at least .8 of the time between step 10,000 and 45,000 (usual space: .57).
2. The chase is lost at most half as often: .8 times per world or less (usual: 1.6).
3. All four worlds find the chase before step 10,000 (usual: 5 of 8), since four times as many children try.
4. Grazers, who were never as few, gain less: many of them turn away at most 1.5 times as much of the time (usual: .19).
5. Brains grow: at least 1.25 times as many connections in hunters (usual: 41), since selection can hold on to small gains when luck is smaller.
6. Something of learning comes back: at step 45,000 hunters kill at least 1.1 times as often as the same hunters without learning (round 63: no difference).

Results (`runs/exp65`, mean ± standard error between worlds; the last rows from `analysis/skills.py`, each population in 32 test worlds):

| | usual space, 8 worlds | four times the space, 4 worlds |
|---|---|---|
| Time most hunters chase | .57 | .75 ± .07 |
| Losses of the chase per world | 1.6 | 1.25 ± .5 |
| Found before step 10,000 | 5 of 8 | 3 of 4 |
| Time many grazers turn away | .19 | .01 ± .01 |
| Connections per hunter | 41 | 39 ± 9 |
| Kills per 1000 steps, whole hunters | 8.0 ± 1.2 | 13.7 ± 3.4 |
| ... without brain | 6.4 ± .9 | 6.3 ± 2.0 |
| ... without vibration | 6.6 ± .9 | 7.5 ± 2.1 |
| ... without learning | 7.5 ± 1.2 | 13.0 ± 3.3 |
| Energy per 100 steps, whole hunters | 23.8 ± 2.9 | 39.0 ± 4.1 |
| ... without brain | 20.5 ± 2.0 | 18.0 ± 3.9 |
| ... without learning | 23.1 ± 3.1 | 33.5 ± 4.3 |

1. **Wrong**, though nearer: .75.
2. **Wrong**: 1.25.
3. **Wrong**: 3 of 4; the fourth found it at step 12,000.
4. **Right**, but for a bad reason: grazers hardly turn away at all.
5. **Wrong**: as many connections as before.
6. **Wrong** as written: 1.05 times as many kills. But learning brings 17 % more energy, in all four worlds (usual space: 3 %, in 4 of 8): hunters that learn tear out more and bite a little less into poison.

Five predictions of six failed, and still this is the largest step so far. Without their brain these hunters are as good as those of the usual space. With it they kill 2.2 times as often (usual: 1.26 times) and gain twice the energy.
So space did not make more hunters chase, or bigger brains; it made the same number of connections work better. In the usual space luck undoes the fine adjustments.

## Round 68: would it pay grazers to flee?
Hunters kill ever more, and grazers do not turn away. Either flight does not pay, or evolution does not find it. As in round 66, half of 1000 grazers are as they evolved and the other half are their copies with a hand-made reflex:
"turn" turns away from a hunter it feels, "dash" also swims harder when the hunter is behind and slower when it is ahead. "same" changes nothing. 1500 steps against evolved hunters, grazers and hunters from step 45,000 of
the four large worlds, 6 races each (`analysis/flight.py`, `runs/exp66`).

Predictions, written down before the run:

1. Turning away pays: a share of at least .6 after 1500 steps.
2. Dashing pays more: at least .7.
3. Flight wins clearly against all four kinds of hunters: the mean share of "dash" is above .5 in each.

Results (`runs/exp66/flight.json`, share of the changed grazers' descendants after 1500 steps, 24 races each):

| | share ± standard error | ahead at the end | against hunters of world 13, 14, 15, 16 |
|---|---|---|---|
| same (no change) | .39 ± .06 | 8 of 24 | .36 .51 .27 .43 |
| turn | .56 ± .06 | 14 of 24 | .48 .72 .64 .40 |
| dash | .56 ± .06 | 15 of 24 | .65 .66 .48 .45 |

All three predictions are **wrong**: flight does not clearly pay. The unchanged half should come out at .5 and came out at .39, so luck alone moves these numbers by about a tenth, and .56 says little.

Why not? I counted what grazers die of (`analysis/prey.py`, 3000 steps with the four populations): 44 % of poison, bad berries above all, 41 % of hunger, 8 % of too much light and only **7 % of hunters**. A grazer lives 70 steps. Whoever escapes a
hunter is still most likely to starve or to eat the wrong berry soon. The race looks lopsided because hunters are everything to the hunters' success and almost nothing to the grazers'.

## Round 69: bigger cells that live longer
What gives hunters more weight? Short tries of 3000 steps in the usual space with the evolved populations:

| | grazers | hunters | lifespan | hunters rescued per 1000 | share of dead grazers that were eaten |
|---|---|---|---|---|---|
| usual | 963 | 63 | 71 | 164 | .07 |
| bad berries do half the harm | 968 | 102 | 84 | 57 | .13 |
| grazers divide at 2x the energy | 588 | 70 | 108 | 191 | .08 |
| grazers at 4x | 477 | 60 | 192 | 337 | .07 |
| grazers 4x, hunters 2x | 486 | 103 | 189 | 82 | .13 |
| ... and mild berries | 484 | 96 | 244 | 112 | .20 |
| ... and hunters that need half to live | 408 | 61 | 165 | 190 | .09 |
| both 4x | 378 | 60 | 167 | 211 | .12 |
| ... and mild berries | 545 | 61 | 253 | 178 | .15 |
| ... and hunters that need half to live ("big") | 488 | 92 | 244 | 44 | .20 |

In "big" hunters cause three times as large a part of the deaths, they have to be rescued a quarter as often, and grazers live 3.4 times as long, which also gives them more time to use what they learn.

The four populations of round 67 now live 20,000 steps more in four times the space, once in "big" and once as before (`runs/exp67`, `python3 analysis/keeping.py go_on folder "larger big" 13 14 15 16`).
Lives are longer, so these are only about a third as many generations as before.

Predictions, written down before the run:

1. In "big" more than .3 of the grazers (net) turn away from hunters at the end in at least 2 of 4 worlds, as before in none.
2. Hunters keep the chase in "big": most chase for at least .8 of the time after step 5000.
3. Grazers use learning more: their learning gene ends higher in "big" than in the control in at least 3 of 4 pairs.
4. The prey answers: hunters of the start kill at most .8 times as much of the prey of the end as of the prey of the start, in "big"; in the control there is less of a change.

Results (`runs/exp67`; worlds 13, 14, 15, 16):

| | "big" | control |
|---|---|---|
| Grazers that turn away minus those that turn towards, at the end | .29 .30 .13 .38 | .09 .00 -.03 .06 |
| ... at the start | .19 .15 .15 .19 | the same |
| Time most hunters chase after step 5000 | .93 1 1 1 | 1 .93 1 .87 |
| Learning gene of grazers at the end | .70 .71 .63 .68 | .52 .59 .57 .48 |
| Hunters rescued per 1000 steps after step 5000 | 960 29 610 27 | 163 153 94 140 |

1. **Right**, but barely: .303 and .376 are above .3, in the control none.
2. **Right**.
3. **Right**: in 4 of 4 pairs. That does not show yet that learning helps.
4. **Wrong** as written: in "big" the hunters of the start kill .89 times as much of the new prey (1.08, .74, .85 and .61 in the four worlds), in the control 1.0 times. But the prey did answer, in another way than by flight:

| Hunters of the start against | "big": old prey | "big": new prey | control: old prey | control: new prey |
|---|---|---|---|---|
| Kills per 1000 steps | 10.3 | 9.2 | 13.5 | 13.4 |
| Energy per 100 steps | 53.4 ± 7.3 | 32.4 ± 3.1 | 37.2 ± 4.3 | 38.2 ± 6.2 |
| Share of bites into poisonous prey | .20 | .38 | .21 | .23 |
| Steps lived by all hunters together, in thousands | 276 | 203 | 193 | 191 |

(`analysis/answer.py`, 24 test worlds for each pair.) The new prey of "big" is **poisonous** twice as often. Hunters gain 39 % less energy from it and live a quarter less long, in all four worlds; in the control nothing changes.
The hunters of the end are no better off: they gain 65 from the old prey, more than their ancestors (in 3 of 4 worlds), but 36 from the new, and 40 % of their bites go into poison too. Both sides have improved, and the prey is ahead.

A weak spot: in two of the four "big" worlds hunters have to be rescued far more often than in the control.

## Round 70: is learning worth more in a long life?
Learning about berries takes a few bad meals, and a cell that lives 70 steps has little time to use what it knows. In "big" it lives 250. So 4000 grazers of the end of round 69 live in four times the space with the hunters of the same
world; half of them lack learning, or memory, and so do their descendants. With "nothing" no one lacks anything, which shows luck. 1000 steps in the usual settings and 3000 in "big", about 13 lifetimes in both; 4 worlds, 3 races each
(`analysis/gift.py`, `runs/exp68`).

Predictions, written down before the run:

1. Learning pays in "big": grazers that learn are at least .7 of all at the end.
2. It pays more than in the usual settings, by at least .1.
3. Memory pays less than learning in both (at most .6).
4. With four times the space, luck is small: "nothing" ends between .4 and .6 in at least 9 of 12 races of each kind.

Results (share of the whole grazers, 12 races each, mean ± standard error):

| Against copies that lack | usual, after 250, 500, 750, 1000 steps | "big", after 750, 1500, 2250, 3000 steps |
|---|---|---|
| nothing | .46 .48 .50 .49 ± .04 | .50 .51 .48 .48 ± .05 |
| learning | .53 .56 .61 .63 ± .04, ahead in 10 of 12 | .58 .61 .65 .69 ± .05, ahead in 10 of 12 |
| memory | .49 .47 .47 .47 ± .04 | .50 .54 .52 .54 ± .03 |

1. **Wrong**, by a hair: .69.
2. **Wrong**: .06 more than in the usual settings, less than the error of the difference (.07).
3. **Right**: memory is worth nothing in either.
4. **Wrong**: only 6 and 5 of the 12 races between equals end between .4 and .6. Even in the large space they scatter by .14.

So learning pays grazers in both worlds: the learners' share grows steadily and ends well above that of the races between equals. Whether long lives make it pay more cannot be told from 12 races. That their own memory
(neurons that feed back on themselves) is useless says something about the world: nothing in it has to be remembered that the senses, or the learnt value of a smell, do not tell already.

## Round 71: do hunters learn which prey is poisonous?
The prey of "big" is poisonous twice as often as before, each poison has its own scent, and hunters can remember how each tasted. If anything is worth learning in this world, it is this. The hunters of the end of round 69 hunt the prey
of their own world in the test of round 67 (`analysis/skills.py big`, 32 worlds for each population, `runs/exp69`), whole or without one ability.

Predictions, written down before the results were seen:

1. Without learning, hunters gain at most .8 times as much energy (round 67, "larger plan": .86).
2. A larger share of their bites goes into poison, by at least .05.
3. They kill as often as before (at least .9 times): learning is about what to bite, not how to catch it.

Results (`runs/exp69/skills.json`, mean ± standard error between the four populations):

| Hunters without | energy per 100 steps | share of bites into poison | kills per 1000 steps |
|---|---|---|---|
| nothing (whole) | 36.0 ± 2.1 | .39 ± .09 | 9.4 ± 2.0 |
| learning | 37.1 ± 5.0 | .39 ± .08 | 9.5 ± 2.2 |
| the smell of prey | 35.6 ± 4.9 | .39 ± .09 | 9.9 ± 2.3 |
| memory | 37.3 ± 1.6 | .38 ± .10 | 9.6 ± 2.2 |
| vibration | 20.5 ± 4.6 | .37 ± .09 | 5.3 ± 1.2 |
| brain | 18.2 ± 3.2 | .39 ± .08 | 5.9 ± 1.4 |

1. **Wrong**: 1.03 times as much.
2. **Wrong**: no difference. Hunters bite into poison as if they knew nothing about it, with or without learning.
3. **Right**, which says little now.

These hunters are good at catching and do not care what they catch. What they learn from a bad bite is as strong as their sensitivity to pain, and in the three worlds with much poison that gene has fallen, from .60, .71 and .29 to .24, .14
and .18. So perhaps they do not feel what makes them sick.

## Round 72: would it pay hunters to avoid poison?
Poisonous prey costs a hunter about half a unit of energy per unit torn out, harmless prey brings 1.7. Before asking evolution, hand-made hunters in the same test (`analysis/taste.py`, `runs/exp70`): the evolved ones with full
sensitivity to pain ("pain"), with that and fast learning without prejudice ("learner"), born with the right taste ("knower"), with a taste three times as firm ("strong"), and without taste or learning ("ignorant").

Predictions, written down before the run:

1. Knowing pays: the "strong" gain at least 1.2 times as much energy as the whole ones and bite into poison at most half as often.
2. Learning can do it too: the "learner" gains at least 1.1 times as much.
3. Pain is what is missing: "pain" alone lowers the share of bites into poison by at least .05.

Results (`runs/exp70/taste.json`, mean ± standard error between the four populations; the last column is energy in worlds 13 to 16):

| Hunters | energy per 100 steps | bites into poison | kills per 1000 steps | steps lived | energy, each world |
|---|---|---|---|---|---|
| whole | 34.8 ± 4.5 | .39 ± .11 | 9.4 | 1 | 24 46 33 36 |
| ignorant | 22.1 ± 8.0 | .49 ± .06 | 8.9 | .86 | 32 39 15 3 |
| pain | 36.2 ± 4.7 | .37 ± .10 | 9.5 | 1.02 | 37 44 23 42 |
| learner | 33.1 ± 4.1 | .42 ± .07 | 7.8 | .99 | 34 42 34 22 |
| knower | 37.0 ± 1.7 | .25 ± .08 | 7.9 | 1.04 | 36 40 33 39 |
| strong | 41.8 ± 3.2 | .11 ± .04 | 5.9 | 1.19 | 49 44 34 40 |

1. **Right**, but only just, and the gain comes from one world: 1.20 times the energy. The share of poison falls from .39 to .11.
2. **Wrong**: the learner gains no more than the whole.
3. **Wrong**: pain is not what is missing.

The energy of whole hunters in world 13 was 38 in round 71 and is 24 here, with other random numbers, so single worlds are uncertain by about ten.

Two surprises. The hunters do know something, but from birth: without their inborn taste they gain far less in worlds 15 and 16. That is why losing learning costs them nothing. And knowing is not enough: the "knower", who has the right opinion, still
puts a quarter of its bites into poison, and only three times as firm an opinion stops them. What a hunter has learnt adds at most 2.5 to its strike motor, while in world 13 the constant urge to strike is 4.4 on average. It knows better and bites anyway.

## Round 73: learning that speaks louder
How strongly a learnt value acts on the motors (`plastic`, 2.5) is a fixed number of mine, which evolution cannot change. The test of round 72 again with 7.5 (`runs/exp70/taste_loud.json`).

Predictions, written down before the run:

1. The "learner" now bites into poison at most .25 of the time (.42 before).
2. It gains at least 1.15 times as much energy as the whole hunters of round 72 (34.8), so at least 40.
3. For the whole hunters, whose learning is as it evolved, it changes little: within .1 of .39 for poison.

Results (`runs/exp70/taste_loud.json`):

| Hunters | energy, learning as before (2.5) | energy, louder (7.5) | bites into poison, before | louder |
|---|---|---|---|---|
| whole | 34.8 ± 4.5 | **45.2 ± 3.9** | .39 | .35 |
| ignorant | 22.1 ± 8.0 | 21.3 ± 6.9 | .49 | .49 |
| pain | 36.2 ± 4.7 | 46.9 ± 4.8 | .37 | .32 |
| learner | 33.1 ± 4.1 | 42.6 ± 5.5 | .42 | .36 |
| knower | 37.0 ± 1.7 | 43.5 ± 2.3 | .25 | .12 |
| strong | 41.8 ± 3.2 | 42.1 ± 4.4 | .11 | .08 |

1. **Wrong**: .36.
2. **Right** by the letter, 42.6, but not for my reason: the whole hunters gain even more.
3. **Right** about poison, yet their energy rises by 30 %, in all four worlds.

So louder learning is worth having just as these hunters are. The ignorant, who have nothing to say louder, gain nothing, as they should. Part of my measure was wrong: many hunters carry an antidote, and prey with the matching poison
is food to them, so "bites into poison" counts good meals too. That also explains why the "strong", who shun everything poisonous, gain less than the whole with louder learning.

## Round 74: each cell decides how much it trusts what it learnt
How loudly learning speaks becomes a gene (`trust`): a factor on 2.5, 1 at first, which changes by 15 % per division and lies between .1 and 10. The four populations of "big" from round 69 live 20,000 steps more in four times
the space: once with this gene ("larger trust"), and once with the same gene doing nothing ("larger deaf trust"), which shows what chance does to it. `analysis/keeping.py trust`, `runs/exp71`.

Predictions, written down before the run:

1. Trust rises in hunters: to at least 1.5 in at least 3 of 4 worlds, and on average (of logarithms) higher than in the control.
2. It rises in grazers as well, who learn about berries: above 1.2 in at least 3 of 4.
3. Hunters of the end depend on learning at last: without learning and inborn taste they gain at most .7 times as much (round 72: .64, with the inborn taste alone to lose), and without learning but with that taste at most .85 times.
4. Hunters are rescued less often than in the control in at least 3 of 4 worlds.

Results of the worlds (trust is a geometric mean; "rescued" is the number of hunters put back per 1000 living over the second half):

| World | hunters' trust, gene works | control | grazers' trust, gene works | control | hunters rescued, gene works | control |
|---|---|---|---|---|---|---|
| 13 | .38 | 1.00 | .87 | 1.88 | 369 | 279 |
| 14 | 5.43 | .59 | .60 | 1.22 | 656 | 62 |
| 15 | 2.16 | .45 | .58 | .58 | 219 | 744 |
| 16 | 5.21 | 1.02 | .50 | 2.75 | 137 | 7 |

1. **Right**: above 1.5 in three of four worlds, and 2.2 on average where the gene works against .7 in the control. With chance alone it wandered between .45 and 2.75, so 2.2 by itself proves little; 5.2 and 5.4 are outside that range.
2. **Wrong, and the other way round**: grazers' trust fell below 1 in all four worlds.
4. **Wrong**: hunters were rescued more often in three of four.

Prediction 3 is tested by `analysis/trust.py hunters`, which also sets every hunter's trust back to 1.

## Round 75: why do grazers trust their experience less?
Round 70 said that learning pays grazers (.69 of the descendants in this world). Yet they turn it down. A direct race tells whether that is chance: half of 4000 grazers of round 69 have trust 3 or 1/3, the other half 1, with everything else equal and
no change of the gene by mutation (`analysis/trust.py grazers`, `runs/exp72`). Trust 1 against 1 shows the size of luck.

Predictions, written down before the run:

1. Trust 3 loses: a share of at most .45 after 3000 steps.
2. Trust 1/3 wins, but by less: between .5 and .6.
3. Round 70 still holds: some learning is better than none, so 1/3 gains more against 1 than no learning did (.31).

Results of round 74, prediction 3 (`runs/exp71/hunters.json`, hunters of the end, energy per 100 steps):

| Hunters | energy | worlds 13 to 16 |
|---|---|---|
| whole | 21.0 ± 8.8 | 4 28 42 9 |
| without learning | 16.0 ± 8.8 | 6 11 42 5 |
| without learning and inborn taste | 7.0 ± 5.4 | 5 0 23 0 |
| trust set back to 1 | 20.0 ± 7.7 | 11 16 43 11 |

3. **Right by the numbers, but weak**: without learning they gain .76 times as much, without the inborn taste as well .33 times. The loss without learning comes from worlds 14 and 16, the two where trust rose above 5, and single worlds are uncertain
by about ten. Setting trust back to 1 costs something only in world 14. All these hunters do worse than those of round 72 (34.8): their prey has become more poisonous, .61 of what they bite against .39.

Results of round 75 (`runs/exp72/grazers.jsonl`, 16 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Trust against 1 | share | ahead at the end | worlds 13 to 16 |
|---|---|---|---|
| 1/3 | .45 .43 .42 .41 ± .06 | 7 of 16 | .19 .53 .31 .61 |
| 1 | .49 .53 .51 .50 ± .04 | 8 of 16 | .37 .45 .62 .56 |
| 3 | .27 .16 .13 **.09 ± .03** | 0 of 16 | .15 .04 .13 .04 |

1. **Right**, and far more clearly than I thought: louder learning is ruinous for grazers, in every race.
2. **Wrong**: quieter learning is no better than the usual.
3. **Right**: .41 is more than .31.

So nothing is wrong with learning in grazers. Steering by it has a best loudness near or a little below the 2.5 I had chosen, with a cliff above. The gene could only wander downwards, which is what it did in all four worlds.

## Round 76: scent in puffs, and an echo to bridge the gaps
Memory has never paid in these worlds, perhaps because every smell is there at every moment: whoever can look again need not remember. Real smells come in puffs, and insects that follow them fly on for a while after losing them. New in the world: each cell
smells nothing for 70 % of the time, in lulls of 10 steps on average (`lulls`, `lull_steps`). And a new gene, `echo`, is the simplest possible memory: the share of the last puff that is left after each step without any. It starts at 0.
Learning goes on in a lull, since a cell tastes what it has in its mouth.

First, does remembering pay at all? Grazers of round 69 with an echo of .5, .9 or 1 race against the same without, in the world with puffs (`analysis/trust.py echoes`, `runs/exp73`).

Predictions, written down before the run:

1. Echo .9 wins: at least .65 of the descendants after 3000 steps, and ahead in at least 10 of 12 races.
2. Echo .5, gone after two or three steps, wins less than .9.
3. Echo 1, which never fades, wins as well, but no more than .9: after a turn the old smell points the wrong way.

Results (12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Echo, against none | share | ahead at the end | worlds 13 to 16 |
|---|---|---|---|
| 0 | .48 .47 .50 .49 ± .04 | 6 of 12 | .51 .51 .38 .55 |
| .5 | .59 .64 .68 .71 ± .03 | 11 of 12 | .68 .67 .69 .81 |
| .9 | .64 .72 .78 **.80 ± .04** | 11 of 12 | .82 .70 .87 .81 |
| 1 | .59 .67 .71 .75 ± .03 | 12 of 12 | .84 .66 .69 .81 |

1. **Right**. 2. **Right**, although .5 already brings most of the gain. 3. **Right**, but the difference between 1 and .9 is within chance.

This is the first world here in which remembering clearly pays, and even a little of it helps, so there is a slope to climb.

## Round 77: does evolution find the echo?
The populations of round 69 live 20,000 steps in four times the space with scent in puffs, starting without any echo, which changes by .05 per division: once with the gene at work ("larger echo"), once with the gene doing nothing ("larger deaf echo").
Because the gene cannot fall below 0, chance alone raises it, and only the control tells by how much. `analysis/keeping.py trust`, `runs/exp73`.

Predictions, written down before the run:

1. Grazers' echo ends above .5 in at least 3 of 4 worlds, and higher than the control's in all four.
2. Hunters' echo also ends higher than the control's in at least 3 of 4. They steer more by vibration, which has no lulls, so the difference is smaller than in grazers.
3. Where the gene does nothing, the brain can still do the work: memory in neurons now pays grazers there, which it did not in round 70 (to be tested with races between grazers with and without it: at least .6 of the descendants).

Results of the worlds (mean echo after 20,000 steps):

| World | grazers, gene works | control | hunters, gene works | control |
|---|---|---|---|---|
| 13 | .82 | .52 | .09 | .40 |
| 14 | .74 | .17 | .29 | .55 |
| 15 | .52 | .50 | .32 | .39 |
| 16 | .66 | .58 | .13 | .24 |
| mean | **.69 ± .06** | .44 ± .09 | **.21 ± .06** | .40 ± .06 |

1. **Right** by the letter: above .5 in all four worlds and above the control in all four, though in world 15 by a hair. Chance alone carries the gene to .5, because it cannot go below 0. Grazers got there sooner: about .5 after 7,000 to 10,000 steps.
2. **Wrong, and the other way round**: in all four worlds hunters kept less echo than chance gave the control. Memory of a smell seems to harm a hunter.

A side result nobody predicted: grazers' learning gene is higher where the echo works in three of four worlds (.53 against .38 on average over the second half).

Two tests follow. `analysis/gift.py puffs`: grazers of the end of both sets of worlds race against copies without memory in their neurons, or without learning (prediction 3). `analysis/trust.py hunters_echo`: hunters of the control, in the
same test as in round 74, with a working echo of 0, .5 or .9. Predictions, written down before the run:

4. Hunters with an echo of .9 gain at most .9 times the energy of those with none.
5. Learning is worth more to grazers that have an echo than to those without one (a larger share of the descendants).

Results of both tests (`runs/exp73/hunters_echo.json`, `runs/exp73/gift.jsonl`):

| Hunters of the control with an echo of | energy per 100 steps | worlds 13 to 16 |
|---|---|---|
| 0 | 37.2 ± 5.8 | 30 48 46 25 |
| .5 | 34.3 ± 5.4 | 23 37 48 30 |
| .9 | 32.5 ± 7.0 | 19 34 51 25 |

| Grazers that | against copies without | share after 3000 steps | ahead | worlds 13 to 16 |
|---|---|---|---|---|
| evolved with an echo | learning | .54 ± .06 | 7 of 12 | .85 .38 .45 .49 |
| | memory in neurons | .55 ± .05 | 7 of 12 | .52 .53 .51 .65 |
| evolved without | learning | .49 ± .04 | 8 of 12 | .42 .60 .55 .41 |
| | memory in neurons | .47 ± .05 | 7 of 12 | .49 .38 .44 .56 |

3. **Wrong**: where the echo does nothing, the brain did not do the work instead. Memory in its neurons is worth nothing.
4. **Right** on average, .87 times, but it rests on worlds 13 and 14 and is within chance. The evidence against an echo in hunters remains that all four worlds kept less of it than the control.
5. **Not shown**: .54 against .49 is chance. Learning, worth .69 in round 70 in the world without lulls, is worth little where smells are missing for most of the time.

So remembering is worth 80 % of the descendants, evolution finds it when it is one gene, and does not find it when it has to be wired.

## Round 78: would one slow neuron do?
All a brain needs is one neuron that reads on which side berries smell, renews itself slowly, and turns the cell. Grazers of the control of round 77, which steer by reflexes of about 3 from both berries, get such a neuron by hand and race against
copies without it (`analysis/trust.py relays`, `runs/exp74`). A neuron of pace 1 forgets at once: it shows what the additional steering is worth without memory. Three slower ones renew 30, 10 and 3 % of their activity per step.

Predictions, written down before the run:

1. The neuron of pace .1 wins: at least .6 of the descendants after 3000 steps.
2. The one that forgets at once does not win: at most .5.
3. The gain is smaller than that of the echo gene (.80), because a slow neuron also needs time to take in a new puff.

If 1 holds, the brain could do it and the search is at fault. Then mutation should be able to put a neuron into a reflex that is already there.

Results (`runs/exp74/relays.jsonl`, 12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Neuron renews per step | share against copies without it | ahead | worlds 13 to 16 |
|---|---|---|---|
| all (forgets at once) | .61 .62 .69 **.68 ± .05** | 11 of 12 | .64 .61 .76 .71 |
| 30 % | .59 .63 .63 .62 ± .06 | 10 of 12 | .69 .55 .67 .57 |
| 10 % | .56 .55 .56 .52 ± .04 | 5 of 12 | .48 .50 .65 .43 |
| 3 % | .54 .50 .57 .56 ± .05 | 7 of 12 | .38 .57 .63 .66 |

1. **Wrong**: .52. 2. **Wrong**: the one without memory wins most. 3. **Right**, but there is no gain from memory at all.

So what these grazers lack is a stronger turn towards berries, and slowness spoils it. A slow neuron is a poor memory for this: it takes as long to take in a puff as to forget it, and puffs are short, about four steps. The echo is different. It
takes in a puff at once and lets go slowly. A single slow neuron cannot do that, however evolution sets its pace.

## Round 79: a neuron that holds on to itself
A neuron can be quick to take in and slow to let go if it drives itself: with pace 1 and a connection of about 1 to itself, its activity hardly fades without input, while a clear new puff overrules it. In real brains, working memory is thought
to rest on such self-sustained activity. This time all grazers get the quick neuron of round 78, and half of them also the connection from it to itself (.8, 1 or 1.3; 0 shows luck), so that only memory differs (`analysis/trust.py latches`, `runs/exp74`).

Predictions, written down before the run:

1. A connection of 1 wins: at least .6 of the descendants after 3000 steps.
2. .8, which fades within a few steps, wins less than 1.
3. 1.3, which never lets go by itself, wins less than 1.

Results (`runs/exp74/latches.jsonl`, 12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Connection to itself | share against copies without it | ahead | worlds 13 to 16 |
|---|---|---|---|
| 0 (luck) | .51 .55 .54 .52 ± .05 | 8 of 12 | .41 .50 .53 .63 |
| .8 | .52 .48 .42 .40 ± .04 | 4 of 12 | .37 .39 .36 .50 |
| 1 | .41 .38 .39 .39 ± .06 | 3 of 12 | .53 .48 .34 .22 |
| 1.3 | .24 .21 .18 **.14 ± .03** | 0 of 12 | .18 .13 .12 .14 |

1. **Wrong**: .39. 2. **Wrong**: the two are equal. 3. **Right**, but all of them lose: the longer this neuron holds on, the worse.

So it was not the search that failed in round 77. The memory that I thought brains should build harms its owner. Then why does the echo pay? Two differences are left. The echo holds on to every smell, how strong it is as well as on which side, and
this neuron only to the side of the berries. And the echo keeps a weak smell weak, while the neuron turns any difference into nearly full activity and then a hard turn that goes on and on.

## Round 80: which part of the echo pays?
Round 76 again with an echo of .9, in worlds where it holds on to some scents only (`echo_of`): berries or all others; how strong each scent was, without its side, or only the side (`analysis/trust.py parts`, `runs/exp75`). The whole echo brought .80.

Predictions, written down before the run:

1. Berries alone bring most of it, at least .65, and the other scents at most .55.
2. The sides alone bring at least .65, and the levels at most .55.

If 2 holds, a faithful memory of the side pays and the neuron failed because it exaggerates. If instead the levels pay, I have been looking for the wrong memory.

Results (`runs/exp75/parts.jsonl`, 12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| The echo holds on to | share against none | ahead | worlds 13 to 16 |
|---|---|---|---|
| berries only | .69 .85 .90 **.93 ± .02** | 12 of 12 | .91 .95 .94 .92 |
| all but berries | .50 .48 .44 .44 ± .04 | 3 of 12 | .41 .42 .45 .47 |
| sides only | .67 .78 .85 **.89 ± .02** | 12 of 12 | .89 .90 .85 .93 |
| levels only | .47 .47 .43 .42 ± .05 | 4 of 12 | .28 .53 .42 .44 |
| everything (round 76) | .64 .72 .78 .80 ± .04 | 11 of 12 | .82 .70 .87 .81 |

1. **Right**, and by far. 2. **Right**.

On which side the berries were is what is worth remembering, and a memory of that alone beats a memory of everything. The rest of the echo is more of a burden. So a memory that can choose, which a brain could be and one gene for all smells cannot, would
be worth more than the echo. And the neurons of rounds 78 and 79 did hold on to the right thing, but wrongly: slow to take it in, or exaggerating it.

Could any neuron here have done better? To stay faithful it must be far from saturation, and there a connection to itself is the same thing as a slow pace: it takes in as slowly as it lets go. Artificial networks solve this with gates, which these
brains do not have. Evolution was asked for something its parts cannot do.

## Round 81: a neuron that lingers
A new part: every neuron has a gene, `linger`, for how much more slowly it lets go than it takes in. A lingering neuron follows a stronger signal or one from the other side at once, and otherwise fades slowly. Activity that outlasts its cause is common
in real neurons. First by hand: all grazers get the quick neuron from the berries to the turn motor, with input weak enough (.4) to stay in proportion, and in half of them it lingers by .7, .9 or 1 (0 shows luck). `analysis/trust.py lingers`, `runs/exp76`.

Predictions, written down before the run:

1. .9 wins: at least .7 of the descendants after 3000 steps, and ahead in at least 10 of 12 races.
2. .7 wins less than .9.
3. 1, which turns for ever after the last berry it smelled, wins less than .9, and may lose.

Results (`runs/exp76/lingers.jsonl`, 12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Linger | share against copies without it | ahead | worlds 13 to 16 |
|---|---|---|---|
| 0 (luck) | .48 .47 .49 .53 ± .04 | 6 of 12 | .52 .45 .55 .61 |
| .7 | .53 .54 .50 .50 ± .05 | 6 of 12 | .46 .53 .49 .53 |
| .9 | .54 .57 .60 .58 ± .07 | 7 of 12 | .36 .62 .75 .58 |
| 1 | .50 .48 .46 .40 ± .04 | 4 of 12 | .55 .22 .41 .43 |

1. **Wrong**: .58, within chance. 2. and 3. have the right order, but all differences are small.

The first memory in a neuron that at least does no harm, and far from the .93 of an echo for berries. Three possible reasons:

- These are other grazers. They have lived with puffs for 20,000 steps and turn to berries by a reflex of 5 to 7, where those of round 80 had 2 to 5. Perhaps an echo would bring them less, too.
- The neuron is too quiet: it turns by 1.6 per unit of scent, next to that reflex.
- It cannot tell "nothing to smell" from "straight ahead". In both cases the difference between left and right is 0, and it goes on turning past the berry.

## Round 82: a gate
The last reason calls for a gate: each neuron can have a sense that opens it (`gate`). While that is silent the neuron hears nothing new and keeps `linger` of its activity per step; as soon as it speaks, the neuron follows its input, also when that is 0. Real
brains gate what enters working memory, and artificial networks got a useful memory only with gates. By hand again, in the grazers of the control of round 77, always .9 per step against the same neurons without memory (`analysis/trust.py gates`, `runs/exp77`):

- "echo": an echo of .9 for berries, as in round 80, but in these grazers. This is the most to be hoped for.
- "strong linger": the neuron of round 81, 2.5 times as loud.
- "gated": one neuron for each berry, opened by the strength of its scent. "strong gated": the same, 2.5 times as loud.

Predictions, written down before the run:

1. The echo wins here as well, by at least .8.
2. "Strong gated" wins: at least .7, and more than "strong linger".
3. "Strong linger" stays below .6.

Results (`runs/exp77/gates.jsonl`, 12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Memory | share against copies without it | ahead | worlds 13 to 16 |
|---|---|---|---|
| echo for berries | .58 .63 .70 **.76 ± .04** | 11 of 12 | .71 .86 .80 .68 |
| strong linger | .47 .51 .50 .50 ± .04 | 5 of 12 | .55 .49 .56 .39 |
| gated | .53 .56 .53 .55 ± .06 | 6 of 12 | .58 .72 .55 .35 |
| strong gated | .52 .56 .55 .54 ± .05 | 8 of 12 | .60 .43 .54 .59 |

1. **Wrong by the number**: the echo wins clearly, but by .76, not .8. 2. **Wrong**: .54. 3. **Right**.

Then I looked at what these neurons hear, which I should have done first. Grazers hardly have the sense that was to open the gate: the mean acuity for the strength of a berry's scent is .13 to .22, and the gate stood open by about a third even in the middle of a
puff. They smell the side better, .41 to .71, but what an imperfect sense lacks is filled with noise, and noise goes on in a lull. It overwrites what a neuron holds on to. The echo sits before the noise and does not suffer from it. So rounds 78, 79, 81 and
82 tested memories of a noisy nose. What they say about slow, self-driven, lingering and gated neurons holds only for such noses.

## Round 83: the same with a clean nose
Round 82 again, when all grazers, with and without memory, smell strength and side of both berries without noise (`analysis/trust.py sharp`, `runs/exp78`).

Predictions, written down before the run:

1. "Strong gated" now wins: at least .65.
2. It wins by more than "strong linger".
3. The echo stays ahead of both, since it also serves the steering by learnt values.

Results (`runs/exp78/sharp.jsonl`, 12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Memory | share against copies without it | ahead | worlds 13 to 16 |
|---|---|---|---|
| echo for berries | .61 .66 .67 **.72 ± .06** | 10 of 12 | .82 .60 .74 .71 |
| strong linger | .54 .56 .54 .49 ± .06 | 5 of 12 | .50 .59 .36 .50 |
| gated | .58 .57 .56 .52 ± .05 | 6 of 12 | .59 .37 .52 .62 |
| strong gated | .52 .56 .54 .49 ± .03 | 6 of 12 | .49 .56 .47 .43 |

1. **Wrong**: .49. 2. **Wrong**: no difference. 3. **Right**.

So noise was not the reason, and the neurons fail with a clean nose as well. What is left is what the two kinds of memory are for. The echo is heard by the reflexes and also by the steering by learnt values, which knows which of the two berries is good at the
moment. The neurons hold on to "a berry, on that side" and turn to good and bad ones alike.

## Round 84: who needs the echo?
An echo of .9 for berries that is heard either by the senses only (reflexes and brain) or only by the steering by learnt values and the sense of them (`echo_for`, `analysis/trust.py uses`, `runs/exp79`). In the grazers of round 80, where the whole echo for
berries got .93, and in those of round 82, where it got .76.

Predictions, written down before the run:

1. For learning only, the echo brings most of the gain: at least .75 in the grazers of round 80 and .65 in those of round 82.
2. For the senses only it brings at most .6 in both.

If both hold, a short memory is worth having because it carries what was learnt across the gaps, and a useful memory neuron must hear the learnt value and not the berry. If the senses alone get the gain, the neurons fail for a reason I do not know yet.

Results (`runs/exp79/uses.jsonl` and `uses_deaf.jsonl`, 12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Grazers of | echo heard by | share against none | ahead | worlds 13 to 16 |
|---|---|---|---|---|
| round 80 | learning only | .58 .66 .73 **.78 ± .05** | 11 of 12 | .64 .77 .87 .82 |
| round 80 | senses only | .64 .72 .74 **.80 ± .04** | 12 of 12 | .80 .72 .87 .80 |
| round 82 | learning only | .58 .61 .65 .63 ± .06 | 8 of 12 | .68 .64 .72 .46 |
| round 82 | senses only | .59 .64 .70 **.73 ± .05** | 11 of 12 | .68 .72 .84 .70 |

1. **Half right**: .78 in the first grazers, but .63 in the others, just below the .65 I asked for and not clearly above chance. 2. **Wrong**: reflexes alone gain as much from the echo.

Both uses pay, and the reflexes do not know which berry is good. So my explanation of why the neurons fail is wrong as well. This time I measured before the next race what the memories do (world 13, clean nose). The neuron holds on to the right
side: it agrees with the scent in 96% of the steps with scent. But one step into a lull its push agrees with what the cell's own reflexes would do in only 62 to 67%, and that of the echo in 90%. The reason is in the reflexes. They differ between
grazers: 23 to 53% of them, depending on the world, turn clearly to one of the two berries only. My neurons turned everybody to both alike. In a lull, they lead such a specialist to the berry that it does not go for.

## Round 85: each its own memory
The turning of each grazer to each berry now goes through a gated neuron instead of the reflex, in both halves and with the strength that the reflex had. With scent nothing changes. In a lull one half keeps .9 per step (`analysis/trust.py owns`, `runs/exp80`).

- "own": each grazer with its own strengths, clean nose.
- "even": the same, but all get the average strengths of the population, so there are no specialists.
- "own, noisy": as "own", with the noses as they evolved.

Predictions, written down before the run:

1. "Own" wins: at least .65, the first memory in a neuron to do so.
2. "Even" wins as well, at least .6, since there, too, the memory agrees with what the cell does while it smells. Then the harm in the earlier rounds came from the conflict and not from a lack of specialists.
3. "Own, noisy" stays below .6, because the gate hardly hears anything.

Results (`runs/exp80/owns.jsonl`, 12 races each, share of the descendants after 750, 1500, 2250 and 3000 steps):

| Strength of the turning | share with memory against without | ahead | worlds 13 to 16 |
|---|---|---|---|
| own | .56 .61 .55 .54 ± .04 | 9 of 12 | .54 .64 .41 .56 |
| even | .62 .64 .63 **.68 ± .04** | 11 of 12 | .56 .69 .70 .76 |
| own, noisy nose | .49 .45 .43 .47 ± .04 | 6 of 12 | .57 .52 .39 .41 |

1. **Wrong**: .54, not clearly above chance. 2. **Right**. 3. **Right**.

"Even" is the first memory in a neuron that pays. It is one clear result among some fifteen kinds of memory neurons tried, but 11 of 12 races and more than four standard errors are more than that many tries give by luck. What the two that failed here tell:
the specialists were not the whole story, since giving them their own memory did not help them much. Memory pays in those who turn to both berries. I do not know why. The
neurons of rounds 82 and 83 came on top of the reflexes, so that everybody turned more than evolution had settled on, and here the turning stays as strong as it was on average. And the clean nose is needed.

## Round 86: can evolution find the memory?
The grazers of "even", with their clean nose and two gated neurons, but without memory: both neurons let go at once. Now `linger` can evolve, from 0, in steps of .05 per division, and gates come and go (`gate_change` .003 per neuron and division). In the
control "deaf gates" everything mutates just the same but lingering does nothing. 20,000 steps, four worlds each (`analysis/trust.py founders`, then `analysis/keeping.py gates`, `runs/exp81`). Without lingering a gate holds no memory, so in the control gates are kept
or lost by chance.

Predictions, written down before the run:

1. Gated neurons linger more than in the control at the end (`grazer_held`), in at least 3 of 4 worlds and by at least .15 on average.
2. More gates are left than in the control.
3. The noses get worse in both, and then the memory is worth less. If 1 fails, I expect this to be the reason.

Results after 20,000 steps (`runs/exp81`, `analysis/memory.py`), mean of four worlds:

| | lingering works | control | worlds 13 to 16, works | control |
|---|---|---|---|---|
| how well gated neurons hold on (`grazer_held`, last 5000 steps) | .41 | .39 | .32 .46 .46 .41 | .39 .31 .38 .49 |
| gates per grazer (last 5000 steps) | 3.7 | 4.4 | 3.8 3.0 4.3 3.7 | 2.6 4.7 6.5 3.9 |
| share of the turning to berries that goes through gated neurons (1 at the start) | .25 ± .18 | .33 ± .14 | .15 .00 .06 .77 | .00 .26 .41 .66 |
| how well these neurons hold on | .28 ± .10 | .48 ± .15 | .41 .00 .46 .26 | .16 .81 .30 .64 |
| share that goes by reflex (0 at the start) | .72 | .55 | .80 1.0 .94 .17 | .93 .71 .41 .17 |
| acuity for the strength of a berry (1 at the start) | .38 | .42 | .53 .17 .33 .49 | .49 .39 .32 .47 |

1. **Wrong**: no difference. Lingering rose to .4 in both, by mutation alone, since it cannot fall below 0. 2. **Wrong**: if anything, fewer gates. 3. **Right** that the noses get worse, in both alike; whether that is the reason I did not test.

Evolution did not keep the memory and did not improve it. It took the turning away from the neurons and gave it back to reflexes, which cost nothing and need no gate. The memory in round 85 was worth .68 after 3000 steps with a perfect nose, and both the nose and
the neurons are lost faster than that can hold them. The echo, one gene that works with any nose, did evolve (round 77). This ends the search for memory in neurons for now: it can pay, but in this world something simpler always gets there first.

## Round 87: specialists
Round 84 showed something that I had not looked for. In every world, 23 to 53% of the grazers turn clearly to one of the two berries only, and some to neither. Is this the beginning of two ways of life that keep each other going, or just what happens to be left of older grazers? If a
type gains when it is rare and loses when it is common, neither can push out the other.

Two types that differ only in the reflexes for the sides of berries (3 or 0) and smell these without noise share the world without puffs, in the grazers of round 69. The first type starts as .1, .5 or .9 of them: A only against both berries, and A only against
B only. 12 races each, 3000 steps (`analysis/niches.py`, `runs/exp82`). Gains are counted in doublings of the first type relative to the second.

Predictions, written down before the run:

1. A against B: the rare type gains. From .1 A grows, by at least half a doubling, and from .9 it shrinks by as much, because nobody else eats its berry.
2. A against both: A gains from .1 and loses from .9, so they can live side by side. I am less sure of this one, since those who go for both take from both.

Results (`runs/exp82/niches.jsonl`, 12 races each; shares below .001 count as .001):

| First type against second | starts at | share after 750, 1500, 2250, 3000 steps | doublings | gained in | worlds 13 to 16 |
|---|---|---|---|---|---|
| A against both | .1 | .05 .02 .01 .01 | -5.7 ± 0.7 | 0 of 12 | -6.8 -4.7 -4.6 -6.8 |
| A against both | .5 | .24 .20 .13 .08 | -5.6 ± 1.0 | 0 of 12 | -5.3 -5.0 -5.7 -6.3 |
| A against both | .9 | .62 .50 .38 .37 | -4.7 ± 1.0 | 2 of 12 | -5.8 -4.3 -2.3 -6.5 |
| A against B | .1 | .41 .47 .38 .38 | +1.3 ± 1.3 | 9 of 12 | 2.7 1.1 -0.7 2.0 |
| A against B | .5 | .46 .47 .41 .43 | -0.7 ± 1.5 | 4 of 12 | -1.1 -1.5 -0.1 -0.1 |
| A against B | .9 | .81 .83 .79 .84 | +2.9 ± 1.4 | 8 of 12 | 6.8 -2.4 6.1 1.1 |

1. **Wrong**: the rare type gains from .1 within chance, and the common one does not shrink. In single races either type can take over. 2. **Wrong**, and clearly: those who go for both win from every start.

So there is one way of life with these berries and not two. Why then are so many grazers specialists? Perhaps because they are broken generalists: children lose about one connection per division, a reflex now and then among them, and selection removes these
only after some generations. I did not test that.

For two ways of life, being good at one thing must cost something at another. Here turning to a second berry costs next to nothing.

## Round 88: a gut that suits one berry
A new gene for grazers, `diet`, from 0 to 1. A gut for berry A digests it better and B worse: a good A feeds (2 diet)^p times as much, a good B (2 (1 - diet))^p times. At .5, where all start, nothing changes. In the world "diet" p = 1.5, so a pure
specialist gets 2.8 times as much from its berry and nothing from the other, more in sum than a cell that eats both. In "easy diet" p = .5, it gets 1.4 times as much, less in sum. Mutations are the same in both (.05 per division). Bad berries harm all
alike, and which berry is bad changes as before, so a specialist still has to learn when its berry is good. Grazers and hunters of round 69, 20,000 steps, four worlds each (`analysis/keeping.py trust`, `runs/exp83`). A child has the diet of its mother, also when other genes are mixed.

Predictions, written down before the run:

1. In "diet" the grazers split: at the end at least a quarter have a gut for A (above .75) and at least a quarter one for B (below .25), in at least 3 of 4 worlds.
2. In "easy diet" they stay together: less than a fifth in both groups taken together.
3. In "diet" the reflexes follow the gut: those with a gut for A turn more to A than those with a gut for B do. But only a little, because mixing of the other genes between the two kinds keeps tearing that apart.

Results (`runs/exp83`; who eats what: `analysis/guts.py`, 600 steps of each saved world):

| At the end | world 13 | 14 | 15 | 16 |
|---|---|---|---|---|
| "diet": gut for A, for B | 0, .98 | 0, .94 | .90, .07 | .89, 0 |
| "easy diet": gut for A, for B | .67, 0 | .01, .37 | .09, .22 | .26, .09 |

1. **Wrong**: nearly all grazers of a world become specialists, but for the same berry. World 13 stayed with B from step 7000 on, the other three turned over from one berry to the other at least once. 2. **Wrong** in all four worlds at the end (.67, .38, .31, .35):
without an advantage for specialists, the diet just wanders. 3. See the count under round 89.

Why no split? All berries share one growth: new ones come up in any empty place. Where nobody eats A, its places stay full and almost all that grows is B. So the many get more of their berry because the few are few, the opposite of what keeps two kinds alive.

## Round 89: a growth for each berry
`berries_apart`: each kind of berry has half of the growth to itself. Then a berry that nobody eats is no help to those who eat the other.

Two types that differ in gut (diet 1 or 0, fixed) and in the reflexes for the sides of berries (3 to their own, 0 to the other) share a world, with shared growth or with growth apart. The first type starts as .1 or .9 of them. No mixing, 3000 steps, 12 races each
(`analysis/niches.py guts`, `runs/exp84`).

Predictions, written down before the run:

1. With growth apart the rare type gains: from .1 it grows and from .9 the other one grows, each in at least 9 of 12 races.
2. With shared growth at least one of these two fails.

Results (`runs/exp84/guts.jsonl`, 46 races; the run was stopped at its time limit before the last two with shared growth):

| Growth | A starts at | share of A after 750, 1500, 2250, 3000 steps | the rare type gained in | one type gone at the end |
|---|---|---|---|---|
| apart | .1 | .34 .44 .51 .45 | 8 of 12 | 4 |
| apart | .9 | .44 .52 .56 .58 | 8 of 12 | 4 |
| shared | .1 | .43 .49 .55 .49 | 8 of 11 | 5 |
| shared | .9 | .66 .73 .82 .67 | 6 of 11 | 5 |

1. **Wrong**, if only just: 8 of 12 and not 9, and the average gain is within chance (2.6 ± 1.9 and 1.6 ± 1.7 doublings). 2. Right, but it proves little: shared growth looks no worse than growth apart. My explanation in round 88 was not the main reason.

What the averages hide: in single races the share of A goes from .98 to .49 to .96 to .41 within 3000 steps. Something throws both types up and down, and sooner or later one of them falls to nothing and cannot come back. I suspect the swaps. The good berry changes everywhere
at the same moment, after 60 steps on average, and a specialist whose berry is bad has nothing to eat from berries, in the whole world at once. Most grazers live only about 100 steps.

The count for prediction 3 of round 88 (`runs/exp84/count.txt`): **right**, and more than "only a little". Where both kinds live, each turns to its own berry: world 16 at step 10,000 1.2 to A and -.1 to B with a gut for A, 0 and 1.3 with a gut for B. Body and behaviour go together
in spite of mixing. In the worlds with one kind left, its reflex for the other berry is gone too.

## Round 90: regions
`berry_regions`: the world is cut into 4 x 4 regions, and each has its own good berry, which changes on its own, after 60 steps on average as before. For a cell that stays where it is, nothing is different, and it has to learn as much as before. But a kind of berry no longer
fails everywhere at once: somewhere there is always food for both types.

The same races as in round 89, with growth apart and regions, 24 in all (`analysis/niches.py regions`, `runs/exp85`).

Predictions, written down before the run:

1. The rare type gains, from .1 and from .9, each in at least 9 of 12 races.
2. At the end one type is gone in at most 2 of the 24 races (in round 89 in 8 of 24 with growth apart).
