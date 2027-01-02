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

Rounds M1, M2 and so on were run on a Mac, on the branch `mac-experiments`, next to the numbered rounds of another session.

## Round M1: do more space and gentler rewiring give brains that do more?
Rounds 41 and 43 asked what keeps learning alive in a world of berries only. This asks about brains as a whole, in the full world with
ordinary food, sugar, shelter, cold and hunters. Four worlds: as it is, four times as large, gentle rewiring (`wire_change` 0.1),
and both. Eight lineages each, seeds 301-308, 30,000 steps (`python3 analysis/complexity.py run`, then `table`; `runs/exp_full`).

Counting neurons says little, since useless ones cost next to nothing. So the measure is what is lost without them: the same cells, in
equal bodies and in worlds of the usual size, with only their reflexes left. A lineage "uses its neurons" if it loses at least 15 %
of its food (grazers) or kills (hunters) that way.

Predictions, written down before the run (a trial of 400 steps only checked that the code works):

1. With both changes more lineages of hunters use their neurons after 30,000 steps than as it is, by at least three of eight.
2. The same for grazers.
3. More space helps hunters more than gentle rewiring does (kills per hunter, mean of the lineages).
4. Memory is still hardly used: in none of the four worlds do more than four of eight lineages of grazers lose 15 % without it.

### Results
After 30,000 steps, means of eight lineages ± standard error. All were tested in worlds of the usual size, against their own rivals:

| World | Grazers: food | use their neurons | Hunters: kills | use their neurons | Neurons, grazers / hunters |
|---|---|---|---|---|---|
| as it is | 218 ± 34 | 2 of 8 | 0.36 ± 0.15 | 3 of 8 | 3.2 / 5.7 |
| gentle rewiring | 305 ± 20 | 3 of 8 | 0.40 ± 0.12 | 4 of 8 | 5.2 / 5.6 |
| large | 226 ± 13 | 1 of 8 | 0.68 ± 0.07 | 2 of 8 | 4.8 / 7.0 |
| large, gentle rewiring | 242 ± 20 | 3 of 8 | 0.54 ± 0.16 | 2 of 8 | 7.0 / 5.2 |

1. **Wrong.** With both changes 2 of 8 lineages of hunters use their neurons, as it is 3 of 8.
2. **Wrong.** For grazers 3 of 8 against 2 of 8; three more were predicted.
3. **Right in direction, not certain.** Kills: 0.68 in the large world, 0.40 with gentle rewiring (permutation test, p = 0.07).
4. **Right.** Without memory no lineage of grazers lost 15 %, in any world.

Neither change gives brains that do clearly more. Without the whole brain nearly all lineages lose most of their food, so brains matter,
but mostly through the reflexes, wires straight from senses to muscles. Counting is a rough measure for hunters: where kills are rare,
15 % is within the noise (some lineages "gain" as much without neurons).

Seen afterwards, so hints and not tests: grazers either depend on their neurons heavily (they lose 60 % or more) or hardly at all (one exception, 30 %).
Losses of at least half occur in 6 of 16 lineages with gentle rewiring and 2 of 16 without, for grazers and again for hunters. Gentle
rewiring also goes with more food (+52, p = 0.04) and more neurons in grazers (+2.2, p = 0.04), uncorrected for the several
comparisons made. Space and gentle rewiring may make bigger brains easier to keep, but nothing here shows that the world rewards them.

## Round M2: where does memory pay, and does it live on?
Round M1 says reflexes are enough in this world, so the next world should need memory. This time in three steps, each only if the one
before succeeds: a hand-made brain that remembers must win a contest, then live on in a population, and only then evolution is run.

**Step 1, food that smells only now and then** (`python3 analysis/pulses.py`, `runs/exp_pulses`). Food smells for a fifth of the time, in
regions that take turns. Two hand-made grazers with left and right noses, tuned with equal effort, food in 32 new worlds:

| Food smells | Reflexes | Reflexes and one neuron that remembers |
|---|---|---|
| always | 340 ± 5 | 349 ± 5 |
| every 120 steps | 243 ± 6 | 231 ± 6 |
| every 240 steps | 176 ± 7 | 185 ± 7 |

Memory does not pay here, or this search cannot find how (a single neuron, one kind of use). Some other region always smells, and a cell
that swims straight on gets there. So no evolution in this world.

**Step 2, one nose.** Without left-right and change senses memory is worth a factor of 2.3 (round 21), but implanted brains died out
(round 21b). Two suspects: food grows in the light and cells that find it burn there, and mutation breaks the brain. Both are tested:
burning light or harmless light (`burn_damage` 0), usual or gentle rewiring (`wire_change` 0.1). Natives of 6,000 steps, a tenth get the
hand-made brain, 3,000 more steps, seeds 251-254, two worlds each (`python3 -m ecosystem.implant --out runs/exp_nose --conditions ...`).

Predictions, written down before the run. Shares are means of the four lineages at the end:

1. With harmless light and gentle rewiring the remembering brain ends above 0.5 in at least three of four lineages.
2. It ends higher than the reflex brain there.
3. Gentle rewiring alone helps it more than harmless light alone.

Result of step 2 (`runs/exp_nose/implant.json`), share of descendants at the end, mean of four lineages (0.10 at the start):

| World | Reflex brain | Remembering brain | Remembering, per lineage |
|---|---|---|---|
| one nose | 0.00 | 0.04 | 0.00 0.15 0.00 0.00 |
| gentle rewiring | 0.00 | 0.07 | 0.00 0.02 0.03 0.22 |
| harmless light | 0.18 | 0.10 | 0.00 0.00 0.39 0.00 |
| harmless light, gentle rewiring | 0.25 | 0.00 | 0.00 0.00 0.01 0.00 |

All three predictions are **wrong**, the third in that neither change helps clearly. Neither burning nor broken wires is what removes
these brains. They die less often than natives in all four worlds (for example 0.64 against 0.85 per 100 cell steps with both changes).

So what do they lack? `python3 analysis/income.py` adds up energy by source over the first 600 steps (per 1,000 cell steps):

| World | Who | Food | Sugar | Berries, net | Molecules | All |
|---|---|---|---|---|---|---|
| one nose | natives | 256 | 42 | 62 | 44 | 403 |
| | remember | 277 | 23 | 46 | 35 | 381 |
| gentle rewiring | natives | 218 | 37 | 77 | 57 | 389 |
| | remember | 306 | 22 | 45 | 36 | 409 |
| harmless light | natives | 218 | 36 | 69 | 33 | 357 |
| | remember | 243 | 23 | 14 | 42 | 321 |
| both | natives | 239 | 44 | 57 | 49 | 389 |
| | remember | 363 | 18 | 25 | 35 | 442 |

They find more food, but 8 to 52 % more and not twice as much as in contests, and they miss sugar and berries, which natives live on as
well. Together that is often no gain. (One world per lineage, no error bars.)

**Step 2b, nothing to live on but food** (a search, not a test): one nose, gentle rewiring, no berries, no sugar, no energy from molecules,
and 6.5 instead of 4.5 food per step. Also with harmless light, and with four blooms instead of eight. Same seeds and measure. If one of
these keeps the remembering brain, it must do so again on new seeds before evolution is run there.

Result of step 2b (`runs/exp_nose/food_only/implant.json`), share at the end:

| World, food only | Reflex brain | Remembering brain | Remembering, per lineage |
|---|---|---|---|
| burning light | 0.12 | 0.00 | 0.00 0.00 0.00 0.00 |
| few blooms, burning light | 0.38 | 0.12 | 0.00 0.00 0.50 0.00 |
| **harmless light** | 0.12 | **0.46** | 0.00 0.20 1.00 0.65 |

With nothing to live on but food, and light that does not burn where the food grows, the remembering brain spreads. Both seem to be
needed: each alone was not enough. Its cells die less often there (0.61 against 0.89 per 100 cell steps).

**Step 2c, the same again on new seeds**, because this was the best of three worlds and single runs are a lottery: "no side senses, food
only, harmless light", seeds 255-262, two worlds each (`runs/exp_nose/repeat`). Predictions, written down before the run:

1. The remembering brain ends above 0.25 on average (0.10 at the start).
2. It ends higher than the reflex brain in at least five of eight lineages.

If both hold, evolution is run in this world.

Result of step 2c (`runs/exp_nose/repeat/implant.json`), share at the end:

| Brain | Mean | Per lineage (seeds 255-262) |
|---|---|---|
| Reflex | 0.25 | 0.00 0.50 0.50 0.00 0.00 0.50 0.50 0.00 |
| Remembering | 0.17 | 0.00 0.50 0.00 0.00 0.16 0.09 0.55 0.09 |

1. **Wrong:** 0.17, not above 0.25.
2. **Wrong:** the remembering brain ends higher in three of eight lineages (259, 261, 262), not five.

So the success of step 2b was at least partly luck, and evolution was **not** run. Over all twelve lineages the remembering brain ends at 0.27
and the reflex brain at 0.21, no clear difference. What does repeat: cells that remember die less often (0.70 against 0.77 per 100 cell
steps for natives, 0.98 against 0.83 for reflex cells), a smaller gap than before. Worlds tend to end with nobody or nearly everybody
descending from the new brain, also for the poor reflex brain. Luck decides much here, so a moderate advantage is hard to see and, for the
same reason, hard for selection to use.

## Round M3: is it luck that stops memory from spreading?
Brains either vanish or take over in M2, also poor ones, and round 39 found an effective population of only about ten. With so few
breeding cells a moderate advantage loses to chance. So the test of step 2c again in a world four times as large with four times everything
("no side senses, food only, harmless light, large"), seeds 263-270, one world for each lineage and brain
(`python3 -m ecosystem.implant --out runs/exp_large_nose --worlds 1 ...`).

Predictions, written down before the run:

1. The remembering brain ends above 0.25 on average (0.10 at the start).
2. It ends higher than the reflex brain in at least six of eight lineages.
3. The reflex brain, which has no advantage, ends below 0.15 on average (0.25 in the small world).

Result (`runs/exp_large_nose/implant.json`), share of descendants, mean of eight lineages:

| Brain | After 500 steps | After 1,500 | After 3,000 | At the end, per lineage (seeds 263-270) |
|---|---|---|---|---|
| Reflex | 0.08 | 0.06 | 0.02 | 0.00 0.00 0.00 0.00 0.00 0.14 0.00 0.00 |
| Remembering | 0.23 | 0.17 | 0.12 | 0.00 0.00 0.07 0.09 0.00 0.79 0.00 0.00 |

1. **Wrong:** 0.12, not above 0.25.
2. **Wrong:** higher in three of eight lineages (265, 266, 268); in the other five both vanished.
3. **Right:** the reflex brain ends at 0.02. Useless brains no longer take over by luck, as they did in four of eight small lineages.

More space does make the test fairer, and the answer is that this memory does not last. It is ahead of the reflex brain after 500 steps in
seven of eight lineages and its cells die less often (0.63 against 0.97 per 100 cell steps), but then it fades. Not tested: mutation may
wear it out, since one slow neuron with a few exact weights has to stay whole, or the natives, which go on evolving, catch up. Evolution
was not run here. This line ends; the next challenge is one whose parts each pay by themselves.

## Round M4: does a skill of several parts evolve more often with space, gentle rewiring and learning synapses?
Opening shells takes three things: go there, stop, hammer. Each part added pays (round 23), and hand-made openers spread in four of four
lineages, but evolution found the skill in few: one lineage of eight got a fifth of its food from shells. Here three worlds with shells:
as in round 23; four times as large with gentle rewiring; and that with learning about everything in the synapses (`plastic` 2.5, round
46). Eight lineages each, seeds 311-318, 30,000 steps, tested at the usual size (`python3 analysis/complexity.py run shells`, `runs/exp_shells`).

Predictions, written down before the run:

1. In the large, gentle world at least four of eight lineages get a fifth or more of their food from shells, and more than in the
   usual shell world.
2. With learning synapses as well it is at least as many.
3. Without their neurons grazers of the large worlds lose 15 % of their shell food in at most half of the lineages: reflexes do most of it.

Result after 30,000 steps (`runs/exp_shells/brains_complexity.json`), mean of eight lineages:

| World | Shell food | Share of food from shells, per lineage | Lineages that lose 15 % of shell food without neurons / without learning | Neurons and wires of grazers |
|---|---|---|---|---|
| Shells, as in round 23 | 5.5 ± 2.6 | 0 0 1 10 0 12 0 7 % | 5 / 2 | 8.0, 86 |
| Large, gentle | 3.7 ± 1.7 | 1 3 2 1 0 0 0 7 % | 4 / 0 | 6.9, 77 |
| Large, gentle, learning synapses | **14.6 ± 3.3** | 6 8 5 8 2 8 9 15 % | 0 / **8** | 4.8, 43 |

1. **Wrong:** no lineage gets a fifth of its food from shells, and there is no more of it than in the usual world.
2. **Right as written, but empty:** none against none. What the prediction did not ask: with learning synapses the share is higher in all eight
   lineages than in the same seed without them (two-sided sign test p = 0.008), and the mean four times as high.
3. **Right, only just for the gentle world** (4 of 8); with learning synapses 0 of 8.

So a skill of several parts becomes common when cells can learn it, not when they have more space. But this does not make brains more complex:
the best openers have the smallest brains, lose nothing without their neurons, and keep everything they learn in wires that run
straight from senses to muscles. Learning takes the place of structure. After 12,000 steps two lineages of the gentle world and one
of the usual world were above a fifth and lost it again. Not tested: learning synapses in the small world.

To get neurons **and** learning, the world must ask for something that no sum of separate senses can answer, however well its wires learn.

## Round M5: why does memory fade?
In round M3 cells that remember are ahead at first and then fade. Either mutation wears the brain out, or the world does not reward it once the
natives have adapted. So the same test, same seeds, with other mutation while the cells are followed (`python3 -m ecosystem.implant
--mutation ... --out runs/exp_wear`): the new brain's descendants stay exact copies while natives mutate; nobody mutates; and "few
weights", see round M6. "As it is" is round M3.

Predictions, written down before the run, for the remembering brain:

1. Protected from mutation it ends above 0.5 on average (round M3: 0.12).
2. Where nobody mutates it ends above 0.5 as well.
3. The reflex brain stays below 0.15 in both: it is merit that wins, not protection.

Result (`runs/exp_wear/implant.json`), share of descendants, mean of eight lineages:

| While they are followed | Reflex brain, end | Remembering, after 500 steps | Remembering, end | Per lineage (seeds 263-270) |
|---|---|---|---|---|
| As it is (round M3) | 0.02 | 0.23 | 0.12 | 0.00 0.00 0.07 0.09 0.00 0.79 0.00 0.00 |
| New brain protected | 0.07 | 0.22 | 0.28 | 0.25 0.00 0.54 0.49 0.00 0.92 0.00 0.00 |
| Nobody mutates | 0.00 | 0.32 | 0.20 | 0.14 0.00 0.08 0.64 0.00 0.71 0.00 0.00 |
| Few weights | 0.03 | 0.16 | 0.08 | 0.05 0.00 0.00 0.31 0.00 0.30 0.00 0.00 |

1. **Wrong:** 0.28, not above 0.5.
2. **Wrong:** 0.20, and it falls from 0.32 although nothing mutates.
3. **Right:** 0.07 and 0.00.

Mutation may cost the brain something (protected it does better in all four lineages where it survives at all), but it is not what stops it. In
every variant it dies out in the same four lineages (264, 267, 269, 270), so what decides is the population it lands in. Its cells die less often in all
variants (0.68 against 0.94 per 100 cell steps when protected) and yet do not spread, so they must have fewer children. Why was not measured.
Fewer mutated weights did not help here.

## Round M6: the same number of mutations for big and small brains
Every weight changes with probability 0.15 per division, so a brain with 60 wires gets about 9 changes in each child and one with 200 about
30. Bigger brains are scrambled faster, which works against complexity whatever the world asks for. Real genomes get roughly the same
number of mutations per copy whatever their size (Drake's rule). `weight_changes` 2 does that: two weights per division on average, in any brain.

World "large, gentle rewiring, few weights", seeds 301-308, 30,000 steps, against "large, gentle rewiring" of round M1 with the same seeds
(`python3 analysis/complexity.py run few`, `runs/exp_few`).

Predictions, written down before the run, after 30,000 steps:

1. Grazers use their neurons (lose at least 15 % of food without them) in at least six of eight lineages (M1: 3).
2. Hunters do in at least five of eight (M1: 2).
3. Brains are bigger: more wires on average than in M1, in both species (66 and 52).

Result (`runs/exp_few/brains_complexity.json`), after 30,000 steps, mean of eight lineages:

| | Grazers: food | use their neurons | wires | Hunters: kills | use their neurons | wires |
|---|---|---|---|---|---|---|
| Usual mutation (round M1) | 242 ± 20 | 3 of 8 | 66 | 0.54 ± 0.16 | 2 of 8 | 52 |
| Two weights per division | 270 ± 34 | 1 of 8 | 68 | 0.45 ± 0.16 | 2 of 8 | 107 ± 39 |

1. **Wrong:** one of eight, not six. After 12,000 steps it was four; the lineages lost it again.
2. **Wrong:** two of eight, not five.
3. **Right in numbers only:** grazers have two wires more, which is nothing. Hunters have twice as many, in six of eight seeds more than in M1, but the
   mean owes much to one lineage with 367 wires, and hunters do not use their neurons more often.

So mutation that spares big brains lets them grow a little in hunters, but does not make them useful. Space (M1), gentle rewiring (M1), learning (M4) and
mutation (M5, M6) all failed to give brains that do more. What is left is what the world asks for: round M7.

## Round M7: a riddle that reflexes cannot solve
Round M4 showed that learning takes the place of neurons where each smell has one meaning at a time. So here the meaning of a smell depends on
another sense: berry A feeds by day and poisons at night, berry B the other way round (`day_length` 200), and the light sense tells day from
night everywhere. A reflex adds up senses, so it can follow A and rest at night, but not follow A by day **and** B at night. Two neurons
that light switches on and off can. Each of the two halves pays by itself. Nothing to eat but berries, nobody learns ("day and night").

Three steps as in round M2, each only if the one before succeeds.

**Step 1, a contest** (`python3 analysis/days.py`, `runs/exp_days`): reflexes only, or the same with two neurons, tuned with equal effort. Before
tuning, in 4 shared worlds: reflexes that follow A 81, that also rest at night 189, neurons 138. Prediction, written down before the tuning:
with neurons at least 1.3 times as much food as with reflexes only, in 32 new worlds.

Result of step 1 (`runs/exp_days/brains_days_first.json`): **wrong.** Reflexes 217 ± 7, neurons 177 ± 4. Looking for the reason showed a fault in
the test: nearly all cells die before a contest ends and every contest began at dawn, so nights hardly counted. Now worlds with odd seeds
begin at night. Then the same two brains without new tuning, and the reflex brain rewired from outside at every dusk and dawn, which shows what
changing over is worth (net berry energy per cell, 8 worlds):

| Day length, patches of berries | Reflexes | Neurons | Rewired from outside |
|---|---|---|---|
| 200, 12 | 128 ± 19 | 157 ± 9 | 138 ± 7 |
| 200, 48 small ones | 194 ± 19 | 277 ± 9 | 264 ± 16 |
| 600, 12 | 222 ± 62 | 483 ± 25 | 428 ± 22 |
| **600, 48 small ones** | 233 ± 64 | **596 ± 26** | 544 ± 27 |

Changing over costs a journey and poison on the way, so it pays when days are long and patches near. "Day and night" is now the last of these.

**Step 1b**, because this was the best of four: both brains tuned anew in that world, tested in 32 new worlds. Prediction, written down
before the run: with neurons at least 1.5 times as much food as with reflexes only. If so, step 2 is the implant test and step 3 evolution.

Result of step 1b (`runs/exp_days/brains_days.json`): **right.** Reflexes 267 ± 35, neurons 555 ± 21, 2.1 times as much. The first world here where a
brain with neurons clearly beats the best reflexes with two noses.

**Step 2, does it live on?** Natives of 6,000 steps, a tenth of them gets one of the two hand-made brains, 3,000 more steps, seeds 321-328, two worlds
each, one starting by day and one at night (`python3 -m ecosystem.implant --out runs/exp_days --conditions "day and night" --first-seed 321 --seeds 8`).
Predictions, written down before the run:

1. The brain with neurons ends above 0.5 on average (0.10 at the start).
2. It ends higher than the reflex brain in at least six of eight lineages.
3. The reflex brain ends below 0.15.

If the first two hold, evolution is run. If not, the energy and births of the implanted cells are measured first.

Result of step 2 (`runs/exp_days/implant.json`), share of descendants, mean of eight lineages:

| Brain | After 500 steps | After 1,000 | At the end | Per lineage |
|---|---|---|---|---|
| Reflexes | 0.38 | 0.33 | 0.43 | 0.20 0.00 0.50 0.50 0.50 0.80 0.92 0.01 |
| Neurons | 0.93 | 1.00 | **1.00** | 1.00 in all eight |

1. **Right:** 1.00, in all 16 worlds.
2. **Right:** higher in eight of eight.
3. **Wrong:** 0.43. The tuned reflex brain is also better than many natives of 6,000 steps, mostly in worlds that start by day.

The first hand-made brain in rounds M2 to M7 that takes over everywhere. Its cells die less often than natives (0.75 against 1.12 per 100 cell steps, away
from dusk and dawn) **and** have more children (0.84 against 0.63). Mutation goes on in all of this; whether its late descendants still use both neurons was not tested.

**Step 3, can evolution find it?** From random cells, seeds 331-338, 30,000 steps, three worlds: "day and night", the same four times as large, and
"always day", a control where A always feeds, so that the riddle is gone and all else is equal (`python3 analysis/complexity.py run days`).
Predictions, written down before the run, for grazers after 30,000 steps:

1. By day and night they use their neurons (lose at least 15 % of food without them) in at least five of eight lineages.
2. Where it is always day, in at most three of eight.
3. In the large world in at least as many lineages as in the small one.
4. In at least three of eight lineages by day and night cells really change over: the good berries each living cell eats per step at night are
   at least half of those by day, or the other way round (to be measured on the brains kept). A specialist gets hardly any in one of the two.

Result of step 3 (`runs/exp_days/brains_complexity.json`), grazers after 30,000 steps:

| World | Food | Without neurons | Without brain | Use their neurons | Food per lineage (seeds 331-338) |
|---|---|---|---|---|---|
| Day and night | 57 ± 5 | 63 ± 6 | 42 ± 6 | 0 of 8 | 42 46 72 41 53 67 57 77 |
| Day and night, large | 69 ± 5 | 68 ± 4 | 45 ± 3 | 1 of 8 | 89 69 65 42 62 68 77 80 |
| Always day | 359 ± 55 | 213 ± 67 | 38 ± 3 | 4 of 8 | 473 498 428 326 37 342 269 501 |

1. **Wrong:** none of eight, not five. Evolution did not find the two neurons, which get 555.
2. **Wrong:** four of eight, not at most three.
3. **Right, but hollow:** one against none.
4. **Met as written, but the measure was bad.** The two halves are about even (0.50 to 1.00) in eight of eight lineages because these cells swim nearly blindly, not
   because they change over. Found with `analysis/night_shift.py`; round M9 uses a stricter one.

Two lessons. A brain that takes over every population once it is there can still be out of reach (round M9 asks why). And the control shows a fault in the
measure used since round M1: where it is always day a reflex from A to the turn motor is enough, yet four of eight lineages lose 39 to 90 % without their neurons.
They send a simple signal through a neuron instead of straight. So "uses its neurons" does not mean that a brain does more than reflexes could.

## Round M8: does learning take the place of neurons here too?
In round M4 learning synapses made neurons useless. By day and night a learner could do without them as well: taste a berry after dusk, learn that the
other kind now feeds, unlearn it at dawn. But each change costs it poison, which two neurons avoid. So "day and night" with learning
synapses ("day and night, plastic", `plastic` 2.5), the same seeds 331-338, 30,000 steps (`python3 analysis/complexity.py run days-learn`, `runs/exp_days_learn`).
Predictions, written down before this run and before round M7 step 3 had any result:

1. Grazers use their neurons in at most two of eight lineages.
2. They depend on learning (lose at least 15 % of food without it) in at least six of eight.
3. They find more food than the lineage with the same seed that cannot learn in at least five of eight.

Result (`runs/exp_days_learn/brains_complexity.json`), grazers after 30,000 steps: food 120 ± 8, without neurons 123 ± 7, without learning 52 ± 3, without brain 50 ± 1.

1. **Right:** none of eight use their neurons.
2. **Right:** all eight depend on learning.
3. **Right:** more food than the lineage with the same seed that cannot learn in eight of eight (140 116 136 127 81 146 108 107 against the small world above).

Learning is again the way evolution finds, and again without neurons. It gets twice as much as cells that cannot learn, and a fifth of what two neurons get.
(In this world most cells see at most one change, so learners need not pay for it often.)

## Round M9: a staircase to two neurons
Seen while round M7 step 3 was running: after 12 of its 24 lineages evolution had not found the two neurons. Evolved grazers got 41 to 89 food, hand-made ones 555. Two
reasons. Cells live about 100 steps and a day phase 300, so most meet only one of the two, and what is right by day kills at night. And the
parts do not pay one by one: hand-made brains, each one part further, in shared worlds (`python3 analysis/stairs.py`, net berry energy per cell, 16 worlds):

| Harm, day length | swims blindly | follows A | follows both | A, rests at night | A, and B at night | both neurons |
|---|---|---|---|---|---|---|
| 5, 600 | 25 ± 6 | 181 ± 58 | 53 ± 12 | 267 ± 59 | 300 ± 60 | 760 ± 47 |
| 2, 600 | 37 ± 6 | 252 ± 72 | 138 ± 17 | 374 ± 72 | 536 ± 73 | 955 ± 55 |
| 1, 600 | 54 ± 8 | 264 ± 69 | 270 ± 28 | 387 ± 80 | 762 ± 41 | 1086 ± 65 |
| 0, 600 | 75 ± 11 | 372 ± 71 | 607 ± 41 | 418 ± 83 | 1036 ± 68 | 1109 ± 51 |
| 5, 200 | 16 ± 4 | 48 ± 18 | 44 ± 9 | 230 ± 29 | 167 ± 32 | 374 ± 23 |
| 2, 200 | 39 ± 7 | 60 ± 19 | 116 ± 16 | 348 ± 39 | 471 ± 42 | 585 ± 53 |
| 1, 200 | 53 ± 7 | 108 ± 24 | 209 ± 29 | 362 ± 37 | 636 ± 58 | 744 ± 56 |
| 0, 200 | 73 ± 11 | 389 ± 40 | 567 ± 39 | 419 ± 42 | 929 ± 66 | 834 ± 52 |

At harm 5 following both berries is worse than following A (a valley), and when days are short neither gets much. At harm 1 and days of 200 each step is
better than the one before. So evolution from random cells there ("day and night, stairs"), four times as large, and with the control "always day,
stairs", seeds 341-348, 30,000 steps (`python3 analysis/complexity.py run stairs`, `runs/exp_stairs`).

Predictions, written down before the run, for grazers after 30,000 steps:

1. By day and night they use their neurons in at least four of eight lineages.
2. Where it is always day in at most three of eight.
3. In the large world in at least as many lineages as in the small one.
4. By day and night they find at least three times as much food as without their brain in at least five of eight (round M7 so far: one of fourteen).

Added while the run was going on (5 of 24 lineages done, no result looked at), because round M7 showed that prediction 1 can be met by a simple detour. A lineage
"changes over" if its grazers find at least twice as many good berries per step lived as without a brain **both** by day and at night, and no longer do so
without their neurons (`python3 analysis/night_shift.py stairs`; of the hand-made brains the one with neurons does, the reflex brain does not):

5. By day and night, in the small world, at least three of eight lineages change over.
6. Where it is always day, none does.

Result (`runs/exp_stairs/brains_complexity.json`, `night_shift.json`), grazers after 30,000 steps:

| World | Food | Without neurons | Without brain | Use their neurons | Change over, as defined | Good berries at least twice the bad ones, by day and at night |
|---|---|---|---|---|---|---|
| Day and night, stairs | 152 ± 12 | 115 ± 15 | 56 ± 7 | 5 of 8 | 2 of 8 | 0 of 8 |
| The same, large | 190 ± 5 | 172 ± 18 | 65 ± 3 | 2 of 8 | 0 of 8 | 0 of 8 |
| Always day, stairs | 699 ± 56 | 563 ± 140 | 59 ± 6 | 3 of 8 | 0 of 8 | 0 of 8 |

1. **Right:** five of eight. But see round M7, these may be detours.
2. **Right:** three of eight.
3. **Wrong:** two of eight, fewer than in the small world.
4. **Wrong:** 2 of eight.
5. **Wrong:** two of eight (342, 348).
6. **Right:** none.

The measure of prediction 5 still had a hole: 342 and 348 eat about as many bad berries as good ones (243 and 239 per 1,000 steps at night), so they follow both and do not
change over. The last column, added afterwards, closes it; the hand-made brain has 307 good and 17 bad at night, 445 and 39 by day. No lineage comes near.

So the staircase works as far as its third step. All large lineages follow both berries about equally, and half of the small ones mostly one. The next step, doing something
else at night, needs the light sense and at least two wires that fit each other, and nobody took it in 30,000 steps.

## Round M10: does evolution keep two neurons once it has them, or build on them?
In round M7 descendants of the two-neuron brain took over every population within 1,000 steps, but shares of descendants do not tell whether they still use it
later. Mutation wears brains out (learning was lost that way in rounds 41 to 45). Here all grazers of a population get the brain, natives of 6,000
steps by day and night (harm 5, days of 600), seeds 321-328, and evolution goes on as usual for 24,000 steps (`python3 analysis/keep_brain.py`, `runs/exp_keep`).

Predictions, written down before the run (a trial of 300 steps with seed 321 only checked that the code works):

1. After 24,000 steps at least six of eight lineages still change over, by the measure of round M9.
2. They find at least 400 food on average (rounds M7: 555 hand-made, 57 evolved).
3. Nothing is built on top: fewer than three of eight lineages find more food than at the start.

Result (`runs/exp_keep/brains_keep.json`), means of eight lineages:

| After steps | Food | Change over | Neurons of the lineages that still do |
|---|---|---|---|
| 0 | 546 ± 5 | 8 of 8 | 2.0 |
| 3,000 | 360 ± 26 | 8 of 8 | 2.3 to 4.0 |
| 12,000 | 224 ± 37 | 6 of 8 | 4.5 to 7.5 |
| 24,000 | 177 ± 50 | 4 of 8 (321, 323, 324, 326) | 7.5 to 9.7 |

1. **Wrong:** four of eight, not six. The other four find no more than blind swimmers.
2. **Wrong:** 177.
3. **Right:** none finds more food than at the start.

Food mixes two things, though. In the four lineages that keep the brain, cells find as many good berries per step lived as at the start (mean of night and day 352 to 433
per 1,000 steps, 381 to 390 at the start), so the brain itself hardly wore. They live shorter in these tests, and the hunters they meet are those of the same moment, which may have
become better. That was not separated. What is clear is that half of the populations lost a brain that is worth almost four times the berries of a blind swimmer, and never got it back.

## Round M11: are there too many copying errors for a brain to last?
Seen while round M10 was half done: food falls from about 550 to 250 to 430 within 3,000 steps, and two of the first four lineages lost the brain altogether. Theory
says that selection can only keep what it can repair: above some number of errors per copy even the best brain melts away. Here a child of this brain with its 13 wires
has about two changed weights, and besides that every pace, sense and body trait changes a little each time; real genomes of microbes get about one
change in 300 copies. So round M10 again, same seeds, with everything that changes a child scaled to a quarter and to a sixteenth, for both species
(`python3 analysis/keep_brain.py 0.25 0.0625`, `runs/exp_keep/brains_keep_mutation.json`). Natives come from evolution with usual mutation.

Predictions, written down before the run, after 24,000 steps:

1. With a quarter of the mutation at least seven of eight lineages still change over, and food is higher than in round M10 in at least six of eight.
2. With a sixteenth all eight change over and average food is above 450.
3. With less mutation something is built on top: at a quarter, at least three of eight lineages find more food than at the start.

Result (`runs/exp_keep/brains_keep_mutation.json`), eight lineages each:

| Mutation | Keep the brain | Food, start | 3,000 | 12,000 | 24,000 | Good berries per 1,000 steps lived, start and end | Neurons, wires at the end |
|---|---|---|---|---|---|---|---|
| Usual (round M10) | 4 of 8 | 546 | 360 | 224 | 177 ± 50 | 384, 255 | |
| A quarter | **8 of 8** | 546 | 518 | 446 | 390 ± 28 | 384, 468 | 5.6, 28 |
| A sixteenth | **8 of 8** | 546 | 602 | 547 | 528 ± 14 | 384, 495 | 2.8, 15 |

1. **Right:** all eight keep the brain and food is higher than in round M10 in six of eight, as predicted. (The two others, 321 and 323, kept it in M10 as well.)
2. **Right:** all eight, 528.
3. **Wrong:** none finds more food than at the start.

All 16 lineages with fewer errors keep the brain, against four of eight (Fisher's exact test, p = 0.007). So copying errors are what destroys it. Seen afterwards: per step lived all 16 find
more good berries than at the start, by 22 and 29 % on average, so evolution does improve this brain; food in the test falls with a quarter because cells live
shorter there. Extra neurons and wires pile up faster the more mutation there is, and that alone is no sign of progress.

## Round M12: does evolution climb further with fewer copying errors?
Fewer errors should make a good brain easier to keep (round M11 tests that), but new things also turn up less often. So the small staircase world of round M9, same
seeds 341-348, with a quarter of everything that changes a child ("day and night, stairs, quarter mutation", `python3 analysis/complexity.py run
stairs-quarter`, `runs/exp_stairs_quarter`), 30,000 steps.

Predictions, written down before this run and before round M11 had any result:

1. Grazers find more food than the lineage with the same seed in round M9 in at least six of eight.
2. At least two of eight lineages really change over: both by day and at night at least twice as many good berries as without a brain, and at least twice
   as many good ones as bad ones. In round M9 none did.

Result of round M12 (`runs/exp_stairs_quarter`): food 149 ± 12 against 152 ± 12 in round M9.

1. **Wrong:** more food in four of eight lineages, not six.
2. **Wrong:** none tells good berries from bad ones.

Fewer errors do not help to find the next step. A rough count says why it is not found with usual mutation either: one particular new wire turns up perhaps a few times in
30,000 steps in a small population, and the next step needs several that fit each other.

## Round M13: connections that open and shut neurons
So far "only at night" takes a neuron driven to its limit by light, and other wires that cancel what it then sends all the time. Real brains have a simpler way: synapses that open
or shut the way for another signal. Now senses can do that (`gates`): what a neuron sends to the motors is multiplied by 1 + (gate weights times senses), kept between 0 and
1. Gates evolve and cost like other wires. Hand-made brains, each one connection or one small change further (`python3 analysis/stairs.py gates`, net berry
energy per cell, 16 shared worlds):

| Harm, day length | swims blindly | follows A | follows both | B only at night | A less at night | A only by day | round M7's best |
|---|---|---|---|---|---|---|---|
| 5, 600 | 24 ± 6 | 164 ± 52 | 49 ± 11 | 251 ± 64 | 365 ± 47 | 583 ± 65 | 752 ± 61 |
| 1, 600 | 52 ± 8 | 243 ± 66 | 260 ± 37 | 579 ± 78 | 879 ± 76 | 1107 ± 76 | 1076 ± 74 |
| 5, 200 | 21 ± 5 | 49 ± 18 | 41 ± 11 | 98 ± 20 | 202 ± 37 | 289 ± 32 | 321 ± 21 |
| 1, 200 | 57 ± 5 | 100 ± 16 | 218 ± 32 | 502 ± 47 | 681 ± 52 | 847 ± 78 | 619 ± 59 |

With harm 1 and days of 200 each step pays, and the one at which round M9 stopped, from both berries to "B only at night", takes one connection and more than doubles the food.

Evolution from random cells in the world of round M9 with gates, small and large, same seeds 341-348, 30,000 steps (`python3 analysis/complexity.py run gates`, `runs/exp_gates`). "Tells good from
bad": by day and at night at least twice as many good berries as without a brain and as bad ones (`analysis/night_shift.py`). Predictions, written down before the run:

1. In the small world at least three of eight lineages tell good from bad (round M9: none).
2. In the large world at least four of eight, since new wires turn up four times as often there.
3. Food is higher than in round M9 with the same seed in at least six of eight lineages, in both worlds.

Results (`runs/exp_gates`). All three predictions were wrong:

| World | Food | Food in round M9, same seeds | Higher than in M9 | Tell good from bad |
|---|---|---|---|---|
| small, gates | 135 ± 12 | 152 | 3 of 8 | 0 of 8 |
| large, gates | 135 ± 12 | 190 | 0 of 8 | 0 of 8 |

Why, looked up afterwards in the evolved cells:

- **The gate never turned up, so it was never refused.** After 30,000 steps 0 to 10 % of the grazers of a lineage have any gate driven by light, with a strength (gate times acuity) of 0.06 at most, on average.
  In 12 of 16 lineages fewer than half of the grazers sense light at all. A sense that no wire uses only costs energy.
- **It would have paid.** Hand-made cells that follow both berries earn 159 ± 22; with a gate of only -0.1 from light to the neuron for B 277 ± 28 (better in 14 of 16 worlds), with -0.25 425 ± 35 (16 of 16;
  `python3 analysis/stairs.py weak-gates`).
- **It is rare.** Of 1.5 million children of a cell that follows both with neurons and senses light, one in 10,000 gets such a gate: there are 47 senses, and nearly all new wires lead to useless ones.
- **Often there was nothing to shut.** In many lineages the smell of a berry reaches the turn motor by reflex, and gates act on neurons only. In the large world of round M9, 12 of the 13 halves (day or night) in which
  a lineage finds twice as much as without a brain keep at least 80 % of that without neurons.

Why food fell in the large world is not known. Useless gates cost energy and take a share of the new wires; that was not tested.

## Round M14: fewer senses, so that the useful connection turns up
A test of that explanation. In a world with only seven senses (light, level and side of both berries, and the scent and side of the other species, which hunters need), every first cell has
all of them (`only_senses`). The gate above then turns up in one of 1,700 children, six times as often. Three large staircase worlds, same seeds 341-348, 30,000 steps (`python3
analysis/complexity.py run few-senses`, `analysis/night_shift.py few-senses`, `runs/exp_few_senses`): few senses with gates; the same without reflexes, so that there is always a neuron to
shut; and few senses without gates, as a control. Predictions, written down before the run:

1. With gates at least four of eight lineages tell good from bad (round M13: none).
2. Without reflexes at least five of eight.
3. Without gates at most one of eight.
4. With gates and few senses food is higher than in round M13's large world with the same seed in at least seven of eight.

If 1 and 2 fail although the gate turns up, the explanation is wrong.

Results (`runs/exp_few_senses`), after 30,000 steps in the large worlds:

| World | Food | Better than round M13 (large), same seed | Tell good from bad | Food without neurons |
|---|---|---|---|---|
| few senses, no gates | 146 ± 7 | 5 of 8 | 0 of 8 | 129 |
| few senses, gates | 210 ± 37 | 5 of 8 | 1 of 8 | 152 |
| few senses, gates, no reflexes | 273 ± 44 | 8 of 8 | 1 of 8 | 59 |

- Prediction 3 was right (0 of 8 without gates). 1 and 2 were wrong: one lineage of eight each, not four and five. 4 was wrong too: five of eight, not seven.
- **All the same, this is the first time that evolution from random cells found the switch.** Both lineages with seed 347 follow A by day and B at night. Good and bad berries per 1,000 steps: 382 and 177 at night, 393 and
  112 by day with reflexes; 386 and 154, 415 and 112 without. With reflexes the same cells without neurons find 97 at night, no more than blind ones. Without reflexes the test without neurons says nothing, since nothing else connects senses and motors.
- Four more lineages are part of the way: 344 in both worlds with gates, and 345 and 346 without reflexes. They find more good than bad berries in both halves, though in at least one of them not twice as many.
- **Food follows the gate.** In the 16 lineages with gates, the six whose strongest light gate (times acuity) averages 0.5 or more have food 311 to 498, and the ten others 111 to 200. This split was chosen after
  seeing the numbers.
- In the eight where fewer than half of the cells have a light gate of 0.1, none has food above 200. So it still fails to spread in many lineages, and the explanation of round M13 holds for a part only.

## Round M15: more time, and was it the senses or the reflexes?
Two questions, seeds 341-348 again, large staircase world with gates (`runs/exp_longer`, `runs/exp_all_senses`):

- **More time.** The lineages with few senses and no reflexes run on to 90,000 steps (`python3 analysis/complexity.py run longer`; they start anew, and the same seed gives the same first 30,000 steps).
- **All senses.** No reflexes, but all 47 senses, 30,000 steps (`run all-senses`). Round M14 changed both things at once in its best world.

Predictions, written down before the run:

1. After 90,000 steps at least five of eight lineages tell good from bad (after 30,000: one).
2. None that told good from bad after 30,000 steps has lost it (that is only lineage 347).
3. With all senses at most one of eight tells good from bad after 30,000 steps, and food is lower than with few senses and no reflexes in at least six of eight.
4. Grazers in the longer run have more neurons after 90,000 steps than after 30,000 in at least five of eight (mean then: 7.0).

Results (`runs/exp_longer`, `runs/exp_all_senses`):

| World, without reflexes | Steps | Food | Tell good from bad | Neurons | Wires |
|---|---|---|---|---|---|
| few senses | 30,000 | 273 ± 44 | 1 of 8 | 7.0 | 43 |
| few senses | 60,000 | 377 ± 42 | 4 of 8 | 10.3 | 60 |
| few senses | 90,000 | 461 ± 36 | **6 of 8** | 13.3 | 73 |
| all senses | 30,000 | 214 ± 39 | 0 of 8 | 7.8 | 93 |

- Prediction 1 was right: six of eight after 90,000 steps. The other two find more good than bad berries in both halves, 1.7 to 2.6 times as many. The first 30,000 steps gave the same food as in round M14 to the last digit.
- 2 was right, but only just: lineage 347 missed the mark at 60,000 steps (1.7 times as many at night) and passed again at 90,000. Lineage 346 passed at 60,000 and missed at 90,000. So the measure flickers near its limit.
- 3 was half wrong. With all senses none of eight passes, but food is lower in three of eight lineages only, not six. Two (341, 344) have a strong light gate and food 371 and 379 after 30,000 steps. So fewer senses are not
  needed to find the gate. Without reflexes food is higher than in round M13's world with them (214 against 135, five of eight seeds), which is no clear difference either.
- 4 was right: more neurons after 90,000 steps than after 30,000 in eight of eight. Whether they do anything is another question, see round M16.
- What gates do in lineage 347: by day 434 good and 107 bad berries per 1,000 steps lived, at night 448 and 129. Without gates 103 and 399 by day, 405 and 84 at night: it then follows B all the time
  (`python3 -m ecosystem.day_replay runs/day_replay` measures this and makes an animation).

So much of what looked like a dead end in rounds M9 and M13 was partly lack of time: 30,000 steps were too short.

## Round M16: do the new neurons do anything?
Neurons are gained and lost at the same rate, and a brain cannot have fewer than one, so chance alone could make brains bigger. The test (`analysis/needed.py`, `runs/exp_needed`): in each lineage of round M15
with few senses, after 30,000 and 90,000 steps, take the best of twelve random grazers (by food of its clones), and remove its neurons one by one, the least important first. Importance is the food lost
without that neuron, in six worlds. Food is then measured in twelve other worlds after each removal. A cell needs as many neurons as the smallest brain in that row that, with all bigger ones, keeps 85 % of the food. This may
overestimate, as the order is not the best possible. Predictions, written down before the run:

1. After 90,000 steps cells need fewer than half of their neurons in at least six of eight lineages.
2. They need more neurons after 90,000 steps than after 30,000 in at least five of eight.
3. After 90,000 steps the mean need is between 2 and 5. Hand-made brains do well with two.

Results (`runs/exp_needed`), one grazer per lineage:

| Seed | 341 | 342 | 343 | 344 | 345 | 346 | 347 | 348 | mean |
|---|---|---|---|---|---|---|---|---|---|
| needs, of all its neurons, after 30,000 steps | 1 of 6 | 1 of 3 | 2 of 9 | 5 of 14 | 3 of 5 | 2 of 5 | 4 of 7 | 3 of 4 | 2.6 of 6.6 |
| after 90,000 steps | 2 of 8 | 2 of 13 | 2 of 16 | 3 of 19 | 5 of 10 | 6 of 12 | 4 of 23 | 2 of 9 | 3.3 of 13.8 |

- Predictions 1 and 3 were right: fewer than half in six of eight, and 3.3 on average. Prediction 2 was wrong: cells need more neurons after 90,000 steps in four of eight, fewer in two and as many in two.
- **So most of the growth of brains in round M15 is not complexity.** Brains doubled, what they need hardly changed. The cell of lineage 343 finds as much with two of its 16 neurons as with all.
- That fits the riddle, which two neurons solve. Food rose because those few work better. This counts one cell per lineage, and a reserve of spare neurons may still help later evolution. That was not tested.
- From now on the number of neurons needed is the measure of complexity, not the number there are.

## Round M17: a harder riddle, and whether an easier one prepares for it
Now warm and cold seasons take turns as well (`berry_season` 400, half of it cold, next to days of 200). A is good on warm days and in cold nights, B on cold days and in warm nights. Cells can sense warmth as they sense
light, and neither tells enough by itself. Hand-made brains in shared worlds (`python3 analysis/stairs.py seasons`, 32 worlds, harm 1, net berry energy per cell):

| swims blindly | follows both | A by day, B at night | both, B not on warm days | both, B only on warm nights | two neurons, one each | three neurons | four neurons |
|---|---|---|---|---|---|---|---|
| 59 ± 7 | 213 ± 25 | 190 ± 33 | 134 ± 14 | 256 ± 28 | 298 ± 32 | 479 ± 29 | 912 ± 52 |

So four neurons pay, each open at one of the four times, and what round M15's cells know is worth no more here than following both. The first steps from there are not clearly uphill: "both, B only on warm nights" beats "follows both" in 19 of 32 worlds.

Evolution in the large world, no reflexes, gates, eight senses (the seven and warmth), 60,000 steps, seeds 341-348 (`python3 analysis/complexity.py run seasons`, `analysis/seasons.py`, `runs/exp_seasons`):

- **Schooled:** the first cells come from round M15's lineage with the same seed after 90,000 steps, and sense warmth, without a wire from it.
- **From random cells**, as always. The schooled ones have had more time altogether. So this asks whether a ladder of riddles gets further, not whether it saves time.

"Right" at one of the four times: at least twice as many good berries as bad ones (16 worlds). Predictions, written down before the run:

1. After 60,000 steps the schooled have more food than those from random cells, same seed, in at least six of eight.
2. At least two of eight schooled lineages are right at all four times after 60,000 steps, and at most one of those from random cells.
3. Schooled cells have more neurons after 60,000 steps than they began with in at least five of eight.

Results (`runs/exp_seasons`), eight lineages each:

| First cells | Steps | Food | Neurons | Right at all four times |
|---|---|---|---|---|
| schooled | 30,000 | 163 ± 8 | 14.0 | 0 of 8 |
| schooled | 60,000 | 147 ± 15 | 16.7 | 0 of 8 |
| random | 30,000 | 156 ± 7 | 8.6 | 0 of 8 |
| random | 60,000 | 147 ± 9 | 11.6 | 0 of 8 |

- Prediction 1 was wrong: the schooled have more food in five of eight, and the same on average.
- 2 was wrong: no lineage of either kind is right at all four times. Only one (schooled, 344) is right at even one of them. Most follow both berries, a few lean to A.
- 3 was right (six of eight), but those neurons do not get them more food. Food did not rise from 30,000 to 60,000 steps.
- **The schooled lost what they knew.** Here it is worth no more than following both, so nothing kept it. A harder riddle only builds on an old one if the old answer still pays.

## Round M18: a harder riddle in which the old answer still pays
The same riddle, but mostly warm: only one day and night in four is cold (`berry_season` 800, `cold_share` 0.25). What round M15's cells know is then right three quarters of the time, and the cold is an exception to add.
Hand-made brains in shared worlds (`python3 analysis/stairs.py short-winters`, 32 worlds, net berry energy per cell):

| follows both | A by day, B at night | A only on warm days | both only in the warmth | day and night, and A in cold nights | three neurons | four neurons |
|---|---|---|---|---|---|---|
| 209 ± 22 | 338 ± 44 | 439 ± 53 | 447 ± 42 | 392 ± 34 | 603 ± 34 | 726 ± 54 |

Here the way leads up from the old answer to three and four neurons. Evolution as in round M17, with the same seeds, schooled and from random cells (`analysis/complexity.py run short-winters`, `analysis/seasons.py short-winters`,
`runs/exp_short_winters`). Predictions, written down before the run:

1. After 60,000 steps at least four of eight schooled lineages are right on warm days and in warm nights, and at least one of eight from random cells.
2. After 60,000 steps the schooled have more food than those from random cells, same seed, in at least six of eight.
3. At least two of eight schooled lineages are right at three or four of the four times, and none from random cells.

Results (`runs/exp_short_winters`), eight lineages each:

| First cells | Steps | Food | Neurons | Right on warm days and in warm nights | Right at three or four times |
|---|---|---|---|---|---|
| schooled | 30,000 | 180 ± 16 | 11.4 | 0 of 8 | 0 of 8 |
| schooled | 60,000 | 170 ± 13 | 12.9 | 0 of 8 | 0 of 8 |
| random | 30,000 | 161 ± 5 | 8.5 | 0 of 8 | 0 of 8 |
| random | 60,000 | 138 ± 8 | 8.8 | 0 of 8 | 0 of 8 |

- Prediction 1 was wrong: none. The best, one of each kind, are right at two of four times, by following A always.
- 2 was right: more food in six of eight, equal in one (344).
- 3 was wrong for the schooled and right for those from random cells.
- The schooled lost the old answer again, though hand-made brains said it pays here. The first cells do have it: in this world they find 280 to 445 good berries per 1,000 steps in the warmth and 105 to 179 bad ones.
  It fades over about 12,000 steps (lineages run anew to 2,000, 6,000 and 12,000 steps).

**Why: the contest misled.** It counts food in 600 steps without births or deaths. `analysis/rivals.py` lets two kinds of hand-made grazers breed in one world instead, without mutations, half each, against "follows both". The gain is the
log of the odds per 1,000 steps (16 worlds of 2,000 steps, mean ± standard error):

| Brain | always warm | short winters | half cold (M17) |
|---|---|---|---|
| A by day, B at night | +0.65 ± 0.10 | **-0.90 ± 0.26** | **-2.64 ± 0.21** |
| A only on warm days | +0.77 ± 0.20 | +0.10 ± 0.13 | -1.11 ± 0.31 |
| both only in the warmth | +0.56 ± 0.09 | +0.47 ± 0.05 | +0.22 ± 0.07 |
| day and night, and A in cold nights | +0.87 ± 0.23 | +0.18 ± 0.12 | -0.45 ± 0.24 |
| three neurons | +0.68 ± 0.12 | +1.15 ± 0.23 | +1.59 ± 0.31 |
| four neurons | +0.64 ± 0.15 | +1.40 ± 0.26 | +2.87 ± 0.19 |

- Cells that know only day and night find more on average but die in the winter, when they pick the wrong berry. The mean over the year hides that. So in both worlds with winters the old answer is a valley, and evolution was right to drop it.
- Round M17's explanation ("worth no more than following both") was too kind: there it is far worse.
- From now on a new world is judged by rivals that breed, not by the contest alone.

## Round M19: cold places instead of winters
Who cannot deal with a winter dies in it. Now there are no seasons: a strip of the world is always cold, the rest always warm (`cold_places`, `cold_share`), and in the cold the berries swap roles as before. Who knows only day and night
has a home in the warmth. Rivals that breed (`python3 analysis/rivals.py cold-places`, `runs/exp_cold_places`), each against "follows both", 16 worlds:

| Brain | a quarter cold | half cold |
|---|---|---|
| A by day, B at night | +0.08 ± 0.09 | -0.47 ± 0.20 |
| A only on warm days | +0.07 ± 0.07 | -0.33 ± 0.09 |
| both only in the warmth | +0.22 ± 0.10 | -0.00 ± 0.10 |
| day and night, and A in cold nights | +0.18 ± 0.07 | -0.28 ± 0.07 |
| three neurons | +0.61 ± 0.11 | +0.29 ± 0.05 |
| four neurons | +0.74 ± 0.13 | +0.72 ± 0.08 |

With a quarter cold the valley is gone, but the old answer wins nothing either, so mutations may still wear it down. With less cold it should pay more, and the new steps less. So evolution runs with a quarter and with an eighth cold: large world,
no reflexes, gates, eight senses, 60,000 steps, seeds 341-348, all schooled as in round M17 (`analysis/complexity.py run cold-places`, `analysis/places.py`). Nobody starts from random cells this time: first it must work at all.
Predictions, written down before the run:

1. With an eighth cold at least five of eight lineages are still right in the warmth, by day and at night, after 60,000 steps. With a quarter at least three of eight.
2. At least two of the sixteen lineages are right at three or four of the four after 60,000 steps.
3. Cells of more lineages are right at three or four with a quarter cold than with an eighth.

Results (`runs/exp_cold_places`), "right" as in round M17, eight lineages each:

| Cold | Steps | Food | Neurons | Right in the warmth, by day and at night | Right at three or four of the four |
|---|---|---|---|---|---|
| a quarter | 30,000 | 235 ± 32 | 13.4 | 2 of 8 | 0 of 8 |
| a quarter | 60,000 | 213 ± 31 | 13.4 | 2 of 8 | 0 of 8 |
| an eighth | 30,000 | 302 ± 14 | 13.7 | 5 of 8 | 0 of 8 |
| an eighth | 60,000 | 289 ± 29 | 13.5 | 4 of 8 | 0 of 8 |

- Prediction 1 was wrong, though not by much: four of eight with an eighth cold (five needed), two of eight with a quarter (three needed). The first cells were right there in six of eight in both worlds.
- 2 and 3 were wrong: nobody is right at more than two of the four. In the cold most still pick the wrong berry more often than not.
- So a home keeps the old answer alive, which winters did not. But nobody builds on it.
- A likely reason, not tested: light and warmth are tangled here. Any single change to a day neuron or a night neuron that helps in the cold hurts in the warmth. Help needs a new neuron with three gate connections of the right size at once.

## Round M20: a second question instead of a tangled one
A ladder should add questions of which each pays alone. Now there are four kinds of berries, in the same total number (`more_berries` 280). A and B go by day and night as before. C feeds in the warmth and poisons in the cold, D the other way round.
Warm and cold take turns everywhere, 140 steps each, out of step with the days. What a cell knows about A and B stays right, and each new berry needs one neuron with a gate.
Rivals that breed (`python3 analysis/rivals.py four-berries`, `runs/exp_four_berries`), against cells that know A by day and B at night and ignore C and D, 16 worlds:

| follows A and B always | follows all four always | and C always | and C in the warmth | and C and D always | and C in the warmth, D always | all four at the right time |
|---|---|---|---|---|---|---|
| -0.54 ± 0.13 | +0.20 ± 0.07 | +0.03 ± 0.10 | +0.30 ± 0.10 | +0.03 ± 0.10 | +0.20 ± 0.07 | +0.42 ± 0.10 |

Each right step pays or costs nothing, and the whole pays most, though less than hoped. Evolution: large world, no reflexes, gates, twelve senses, 90,000 steps, seeds 341-348, schooled and from random cells
(`analysis/complexity.py run four-berries`, `analysis/four_berries.py`). A cell is right about a berry if it eats at least twice as many while it feeds as while it poisons, and as cells without a brain do. Predictions, written down before the run:

1. After 90,000 steps at least three of eight schooled lineages are right about three or four berries.
2. Fewer of those from random cells are.
3. At least five of eight schooled lineages are still right about both A and B after 90,000 steps.
4. In lineages right about three or four berries, cells need more neurons than the 3.3 of round M16 (to be measured the same way).

Results (`runs/exp_four_berries`), eight lineages each:

| First cells | Steps | Food | Neurons | Right about A and B | Right about three or four |
|---|---|---|---|---|---|
| schooled | 0 | | | 7 of 8 | 0 of 8 |
| schooled | 30,000 | 170 ± 20 | 13.2 | 1 of 8 | 0 of 8 |
| schooled | 60,000 | 152 ± 18 | 10.1 | 1 of 8 | 0 of 8 |
| schooled | 90,000 | 130 ± 20 | 8.4 | 0 of 8 | 0 of 8 |
| random | 30,000 | 115 ± 11 | 5.2 | 0 of 8 | 0 of 8 |
| random | 60,000 | 100 ± 15 | 4.5 | 1 of 8 | 0 of 8 |
| random | 90,000 | 82 ± 3 | 6.7 | 0 of 8 | 0 of 8 |

Predictions 1, 2 and 3 were wrong, 4 could not be tested. It is the worst result yet: most lineages end up eating like cells without a brain.

**Did selection do that, or mutations?** `analysis/descendants.py` lets the schooled first cells breed against their own descendants after 90,000 steps, without mutations. The descendants win in seven of eight lineages (log odds per 1,000 steps
+0.55 ± 0.43 on average, lineage 347 the exception). So mostly selection: here it pays to forget.

**Why forgetting pays.** In shared worlds of about 380 cells, descendants that have forgotten find about as many good berries as their ancestors in the crowded ones (lineage 341: 55 and 58 per 1,000 steps), and they swim slower with fewer
senses, which costs less. The contest, with 60 cells, had hidden that as well. More races between hand-made brains that breed (`analysis/rivals.py rare-berries`, `analysis/leftovers.py`, eight worlds each):

| Winner? | against | World | Gain |
|---|---|---|---|
| A by day, B at night | swims blindly | two berries (rounds M14 to M16) | **+3.26 ± 0.07** |
| A by day, B at night | swims blindly | four berries | -0.05 ± 0.05 |
| all four at the right time | swims blindly | four berries | +1.01 ± 0.37 |

**So cells that know A and B leave half of the food lying, and blind cells live on it.** Attempts to close that gap, all with hand-made brains, none good enough:

| Change | A and B against blind | and C against A and B | Verdict |
|---|---|---|---|
| half as many berries, twice as rich | +0.01 ± 0.11 | +0.48 ± 0.06 | blind cells stay |
| a quarter as many, four times as rich | +0.11 ± 0.13 | +0.14 ± 0.12 | blind cells stay |
| C and D a sixth of all | +1.14 ± 0.50 | +0.02 ± 0.08 | C does not pay |
| C and D a third of all | +0.32 ± 0.08 | -0.06 ± 0.12 | C does not pay |
| a wrong berry costs 3 | +0.01 ± 0.10 | +0.11 ± 0.11 | blind cells stay |
| a wrong berry costs 5 | -0.05 ± 0.14 | +0.59 ± 0.27 | blind cells stay, but C pays well |
| C and D are vitamins: no food, but A and B feed up to twice as much (`vitamins`) | +0.65 ± 0.47 | -0.20 ± 0.06 | C does not pay |
| the same, up to three times | +1.81 ± 0.62 | -0.51 ± 0.43 | C does not pay |

## Round M21: one parent, and wrong berries that hurt
Blind cells only draw level with cells that know A and B, so both should live side by side. Yet the knowledge vanished. Perhaps because children mix the genes of two parents (the gene for it is near 0.5): a brain with half of its
neurons from a blind neighbour is broken. A first look, eight lineages without mutations for 2,000 steps, was unclear: with mixing two lineages ended much worse and two a little better. So evolution itself has to tell. Round M20's schooled lineages
again, same seeds, 30,000 steps, with three changes: a wrong berry costs 5 instead of 1, children have one parent only, or both (`analysis/complexity.py run one-parent`, `analysis/four_berries.py one-parent`, `runs/exp_one_parent`). Round M20 is the
comparison. All are tested in round M20's world. Predictions, written down before the run:

1. With one parent at least four of eight lineages are still right about A and B after 30,000 steps (round M20: one).
2. With harm alone at most three are.
3. With both, at least two of eight are right about three or four berries.


Results (`runs/exp_one_parent`), eight schooled lineages each after 30,000 steps:

| World | Food | Neurons | Right about A and B | About only one of them | About neither | Right about three or four |
|---|---|---|---|---|---|---|
| round M20 (comparison) | 170 ± 20 | 13.2 | 1 of 8 | 3 of 8 | 4 of 8 | 0 of 8 |
| one parent | 182 ± 24 | 11.5 | 2 of 8 | 3 of 8 | 3 of 8 | 0 of 8 |
| harm | 73 ± 13 | 12.4 | 4 of 8 | 0 of 8 | 4 of 8 | 0 of 8 |
| harm, one parent | 75 ± 9 | 11.2 | 2 of 8 | 4 of 8 | 2 of 8 | 0 of 8 |

The food of the two worlds with harm cannot be compared with the others.

- All three predictions were wrong: one parent keeps the knowledge in two lineages, not four; harm alone in four, not at most three; and with both nobody is right about a third berry.
- All three keep a little more than round M20, but with eight lineages each that may be chance (four against one: p = 0.28). So mixing genes is not the main reason for forgetting.
- Nobody has learnt anything about C or D in any world so far.

## Round M22: scarcity
In round M20 "rarer" berries were also richer, so the total food never changed. What if there is simply less of it? Rivals that breed (`python3 analysis/scarcity.py`, `runs/exp_scarcity`), eight small worlds each, 2,000 steps, a wrong berry costs 1:

| Berries grow | Grazers | A and B against blind | and C against A and B | and D against A, B and C |
|---|---|---|---|---|
| as before | 351 | +0.09 ± 0.05 | +0.16 ± 0.19 | +0.30 ± 0.14 |
| half as fast | 191 | +0.26 ± 0.10 | +0.64 ± 0.17 | +0.28 ± 0.13 |
| a quarter | 104 | **+1.84 ± 0.35** | **+0.89 ± 0.41** | **+0.54 ± 0.16** |
| an eighth | 54 | +2.35 ± 0.07 | +1.26 ± 0.27 | -0.07 ± 0.41 |

(Grazers: mean in the race against blind cells.) With a wrong berry costing 5 it looks much the same: +1.65 ± 0.43, +1.37 ± 0.50 and +0.59 ± 0.28 at a quarter.

- **At a quarter every step of the ladder pays, for the first time with four berries.** Blind cells find 66 good berries per 1,000 steps in the rich world and 43 in the poor one, cells that know A and B 62 and 55.
- At an eighth a small world holds so few cells that the guard against extinction steps in.
- I had suspected that in the rich world most food is left over and the world is full. That is not so in the race against blind cells: almost nobody is pushed out. Cells that know all four do fill it.

Evolution: large world, where a quarter should feed about 400 grazers, otherwise as in round M20 with the same seeds, 90,000 steps. Schooled with little harm, schooled with harm 5, and from random cells with little harm
(`analysis/complexity.py run scarce`, `analysis/four_berries.py scarce`, `runs/exp_scarce`). What cells know is measured in round M20's world. Predictions, written down before the run:

1. At least five of eight schooled lineages with little harm are still right about both A and B after 90,000 steps (round M20: none).
2. At least two of the sixteen schooled lineages are right about three or four berries after 90,000 steps.
3. From random cells at least two of eight are right about at least one berry after 90,000 steps (round M20: none).
What could go wrong: there are four times fewer cells than in round M20, so fewer useful mutations turn up and luck counts for more.

Results (`runs/exp_scarce`), eight lineages each:

| First cells | Wrong berry costs | Steps | Right about A and B | About only one berry | About none | About three or four |
|---|---|---|---|---|---|---|
| schooled | 1 | 30,000 | 4 | 2 | 2 | 0 |
| schooled | 1 | 60,000 | 2 | 2 | 4 | 0 |
| schooled | 1 | 90,000 | 2 | 1 | 5 | 0 |
| schooled | 5 | 30,000 | 3 | 2 | 3 | 0 |
| schooled | 5 | 60,000 | 3 | 0 | 5 | 0 |
| schooled | 5 | 90,000 | 2 | 1 | 5 | 0 |
| random | 1 | 30,000 | 0 | 0 | 8 | 0 |
| random | 1 | 60,000 | 0 | 0 | 8 | 0 |
| random | 1 | 90,000 | 0 | 1 | 7 | 0 |

- All three predictions were wrong: two of eight still know A and B (five needed), none of sixteen knows three or four, and one of eight from random cells knows a berry (two needed).
- Forgetting is slower than in round M20 (one of eight after 30,000 steps, none after 90,000), but it goes on. The difference may be chance.
- The one lineage from random cells (345) knows D, and eats many C too, though not clearly at the right time (90 good and 55 bad per 1,000 steps). It is the first lineage to learn anything about C or D.

**Why does knowledge fade that pays so well in the races?** Three suspects (`analysis/wear.py`, `runs/exp_wear_out`):

1. Mutations. Hand-made brains that know A and B went through divisions with mutations but without selection. After 10 divisions they are hardly worse, after 30 they find about half as many good berries. With a quarter of the mutations, 30 divisions do little harm.
   So the wear is slow, but so is selection: a gain of 1.84 per 1,000 steps is about 0.24 in a life of 128 steps, 0.89 for C about 0.12.
2. Hunters. In round M22 they could not live on so few grazers: the guard added about 1,000 in 1,000 steps. But races with a guard of 10 or 2 instead of 40 come out about the same. (Hunters in these races are random and eat few grazers, so this does not clear evolved ones.)
3. Accidents. In the races 43 to 48 % of grazers die mainly of poison and 22 to 25 % of sunburn, and only about 30 % of hunger. Since round M14 cells have no senses for toxin or for the direction of light, so most of those deaths are luck.

Races without toxin and sunburn and with a guard of 10 hunters, eight worlds each:

| Berries grow | Wrong berry costs | A and B against blind | and C against A and B | and D against A, B and C | Life, steps | Grazers |
|---|---|---|---|---|---|---|
| a quarter | 1 | +0.88 ± 0.31 | +0.41 ± 0.07 | +0.42 ± 0.10 | 250 to 261 | 204 to 240 |
| an eighth | 1 | **+2.27 ± 0.21** | **+1.03 ± 0.24** | **+0.38 ± 0.08** | 243 to 254 | 127 to 147 |
| an eighth | 5 | +2.47 ± 0.02 | +0.90 ± 0.26 | +0.55 ± 0.13 | 194 to 224 | 115 to 140 |

Now about 90 % die of hunger (with little harm), lives are twice as long, and at an eighth every step wins in all eight worlds. Per life the gains are about 0.55, 0.26 and 0.10, twice as much as in round M22's world for A, B and C.

## Round M23: a calm world where hunger decides
An eighth of the berries, no toxin, no sunburn, a guard of 40 instead of 160 hunters in the large world, a wrong berry costs 1. Otherwise as in round M22: same seeds, 90,000 steps, berries tested in round M20's world. Schooled, schooled with a quarter of the mutations,
and from random cells (`analysis/complexity.py run calm`, `analysis/four_berries.py calm`, `runs/exp_calm`). Predictions, written down before the run:

1. At least five of eight schooled lineages with all mutations are still right about A and B after 90,000 steps.
2. At least three of the sixteen schooled lineages are right about three or four berries after 90,000 steps.
3. With a quarter of the mutations at least as many keep A and B, but fewer learn a third berry.
4. From random cells at least three of eight are right about at least one berry.

Results (`runs/exp_calm`), eight lineages each:

| First cells | Steps | Food (calm world) | Neurons | Right about A and B | About only one berry | About three or four |
|---|---|---|---|---|---|---|
| schooled | 30,000 | 187 ± 4 | 12.6 | 8 | 0 | 0 |
| schooled | 60,000 | 186 ± 5 | 12.5 | 8 | 0 | 0 |
| schooled | 90,000 | 183 ± 5 | 13.0 | **7** | 1 | 0 |
| schooled, a quarter of the mutations | 30,000 | 193 ± 3 | 13.6 | 7 | 1 | 0 |
| schooled, a quarter of the mutations | 60,000 | 188 ± 8 | 12.8 | 7 | 1 | 0 |
| schooled, a quarter of the mutations | 90,000 | 197 ± 6 | 11.5 | **8** | 0 | 0 |
| random | 30,000 | 124 ± 7 | 3.9 | 0 | 0 | 0 |
| random | 60,000 | 126 ± 7 | 5.9 | 0 | 0 | 0 |
| random | 90,000 | 124 ± 8 | 6.3 | 0 | 0 | 0 |

- **Prediction 1 was right, clearly: nearly nobody forgets any more.** 15 of 16 schooled lineages still know A and B after 90,000 steps. In round M20 it was none of eight, in round M22 two of eight.
- Prediction 2 was wrong: nobody is right about a third berry. The first half of 3 was right (eight of eight keep A and B), the second cannot be told. 4 was wrong: no lineage from random cells is right about any berry, though five of the eight eat at least twice as many as blind cells of some, good and bad alike. Three of them simply follow all four.
- One lineage is on its way: 343 with all mutations eats 40 good and 18 bad D per 1,000 steps, just short of our rule (twice what blind cells eat, 22).
- The large world feeds only about 220 grazers, not the 570 that the small races suggested.

**Is there a gap on the way to C?** No. Races in the calm world (`python3 analysis/steps.py`, `runs/exp_steps`, 16 worlds):

| Step | against | Gain |
|---|---|---|
| a weak wire from the smell of C to the day neuron | A and B | +0.85 ± 0.20 |
| a full wire there | A and B | +0.38 ± 0.11 |
| a new neuron that always follows C | A and B | +0.23 ± 0.10 |
| a gate that shuts it in the cold | always follows C | +0.85 ± 0.17 |

Each is a small change and each pays. So what is missing is not a reward but the chance to take the step. A look into the evolved brains shows one reason: in seven of the eight lineages with all mutations at least a third of the cells have lost the sense of warmth
(in two nearly all). It costs energy and is no use until the rest is there, and without it nobody can know when C is good.

## Round M24: the senses stay
Round M23's eight schooled lineages with all mutations go on for another 90,000 steps in the calm world, in three ways (`analysis/complexity.py run graduates`, `analysis/four_berries.py graduates`, `runs/exp_graduates`): as they are;
with kept senses, which cost nothing and never change, so that only the brain evolves; and with kept senses and four times as many new and lost wires (0.4 per division). Lost senses are given back at the start. Wires to them had lain dormant and scrambled:
woken up, they made lineage 345 find 26 good A instead of 108, so they are cleared first, which keeps all eight as good as they were. Predictions, written down before the run:

1. In each of the three ways at least six of eight lineages are still right about A and B after 90,000 more steps.
2. As they are, at most two of eight learn a third berry.
3. With kept senses at least three of eight do.
4. With more rewiring more do than with kept senses alone.

Results (`runs/exp_graduates`), eight lineages each, by the average of a whole population:

| Way | Steps | Food (own world) | Neurons | Right about A and B | About three or more |
|---|---|---|---|---|---|
| as they are | 30,000 | 190 ± 5 | 12.6 | 8 | 1 (lineage 343: A, B, D) |
| as they are | 60,000 | 192 ± 4 | 13.6 | 8 | 1 (343: A, B, D) |
| as they are | 90,000 | 192 ± 4 | 14.2 | 8 | 0 |
| kept senses | 30,000 | 192 ± 9 | 12.1 | 6 | 1 (343: A, B, D) |
| kept senses | 60,000 | 209 ± 4 | 11.8 | 8 | 1 (343: A, B, D) |
| kept senses | 90,000 | 205 ± 5 | 12.1 | 6 | 0 (343: A, D, and nearly B and C) |
| kept senses, more rewiring | 30,000 | 196 ± 7 | 12.5 | 8 | 0 |
| kept senses, more rewiring | 60,000 | 198 ± 4 | 15.6 | 7 | 0 (341: C, D, and nearly A and B) |
| kept senses, more rewiring | 90,000 | 203 ± 3 | 15.0 | 7 | 0 (341: C, D) |

- Predictions 1 and 2 were right. 3 and 4 were wrong: after 90,000 steps no lineage is right about a third berry by this rule.
- **But on the way a third berry was learnt, for the first time.** In 48 other worlds lineage 343 with kept senses is right about A, B and D again after 30,000 and 60,000 steps. Without kept senses its D did not hold up there (43 good, 33 bad).

**One cell or two camps?** (`analysis/single_cells.py`) An average can hide specialists, so clones of 16 random cells were tested alone:

- Lineage 343 (kept senses, 60,000 steps): single cells know three berries. 12 of 16 are right about three or more, mostly A, B and D. After 90,000 steps it is 10 of 16, mostly A, C and D.
- Lineage 341 (more rewiring, 60,000 steps): **two camps in one world.** Six cells know A and B only, seven C and D only, two only C and one none. After another 30,000 steps the first camp is gone from the sample.
- Five cells of 343 seemed to know all four. Tested again in 30 other worlds (`analysis/best_cells.py`) they know A, B and D, or A and D, and lean the right way about C (about 1.5 good for each bad one). So nobody knows four yet.

**Does it really use its sense of warmth?** One cell of 343 (number 139), with only its wires from warmth cut, in 24 calm worlds, good and bad berries per 1,000 steps (`ecosystem/berries_replay.py`, also an animation):

| | A | B | C | D |
|---|---|---|---|---|
| as it evolved | 38, 7 | 30, 11 | 17, 15 | **22, 6** |
| warmth cut | 40, 7 | 28, 12 | 16, 17 | **20, 19** |

Only D breaks. So this cell holds two separate judgements, one by light and one by warmth.

**How many neurons do such cells need?** (`analysis/needed_four.py`, as in round M16, by food in the calm world.) Two cells of lineage 343 that know A, B and D need 6 of their 22 and 6 of their 20 neurons, and there the edge is sharp: with six they find 213 and 216,
with five 128 and 107. The best of twelve cells of each lineage, before and after this round with kept senses (needed of all):

| Seed | 341 | 342 | 343 | 344 | 345 | 346 | 347 | 348 | mean |
|---|---|---|---|---|---|---|---|---|---|
| before | 1 of 9 | 1 of 5 | **7 of 24** | 4 of 20 | 2 of 13 | 1 of 5 | 2 of 11 | 3 of 15 | 2.6 of 12.8 |
| after | 3 of 6 | 4 of 10 | **5 of 16** | 3 of 24 | 2 of 9 | 2 of 15 | 2 of 6 | 1 of 11 | 2.8 of 12.1 |

- **So needed neurons did not grow in this round**, neither on average nor in lineage 343, which needed seven before it began. It is the lineage that knows most and the one that needs most, but one lineage proves no rule.

**When did lineage 343 come to need so many?** (`analysis/needed_four.py 343`, `needed_343.json`) At four moments of round M23, three times the best of twelve cells. Needed neurons, and good D eaten for each bad one (a cell without a brain: about 2.1 for one):

| Steps of round M23 | Needed | D, good : bad |
|---|---|---|
| 0 | 14, 2, 6 | 14:15, 13:13, 16:12 |
| 30,000 | 3, 3, 2 | 18:17, 14:15, 12:12 |
| 60,000 | 5, 8, 4 | 19:15, 17:15, 18:13 |
| 90,000 | 7, 6, 4 | 28:11, 34:14, 32:13 |

- **There is no clear moment.** Cells of one moment differ as much as the moments do (14 and 2 at the start), and the count is an upper bound: one wrong place in the order of removal makes it larger. So "343 needed seven before round M24" was one cell; three such cells need 7, 6 and 4. The tables above,
  with one cell per lineage, are too coarse to compare single lineages.
- All twelve cells know A and B only. But the first lean towards D is from before round M24: after 90,000 steps all three eat more good D than a cell without a brain (28 to 34 against 23), earlier none did. So the third berry was begun while senses could still be lost, and finished with kept senses.

**Every lineage, cell by cell** (`analysis/single_cells.py graduates`, `every_lineage.json`): eight random cells of each lineage, how many seem to know three or more berries after 90,000 steps: none at the start and none as they are; with kept senses 5 of 8 in lineage 343, **5 of 8 in lineage 346**
and 1 of 8 in 342; with more rewiring 1 of 8 in 345. So a second lineage seems to have learnt a third berry, C, and the average of its population had hidden it. Above, one cell of it needed only two neurons, but that was the cell that finds most food, not one of these.
One cell of 343 and one of 346 seem to know all four. They are tested again in other worlds (`analysis/best_cells.py every`), with what they know for each number of neurons left (`analysis/needed_four.py 346`).

In 30 other worlds (`every_lineage_again.json`) three of the eleven cells with kept senses that seemed to know three or more still do by the rule: 121 (A, B, C) and 26 (A, B, C) of lineage 346, 219 (A, B, D) of 343. **Nobody knows four**, but cell 121 comes close: A 70:16, B 71:23, C 62:28, D 67:36.
Most others fail narrowly, with C or D at 1.4 to 2.6 good for each bad one. So the counts of cells above are too high, as picking the best of noisy tests always makes them; the 12 and 10 of 16 cells of lineage 343 further up were not all tested again either. To compare rounds they still serve, since all are counted alike.

**What each neuron is for.** Three cells of 346, good and bad berries per 1,000 steps with only the most important neurons left (`needed_346.json`):

| Cell | Neurons | Food | A | B | C | D |
|---|---|---|---|---|---|---|
| 121 | 14 (all) | 202 | 72:18 | 72:31 | 63:33 | 75:32 |
| | 5 | 215 | 81:18 | 98:30 | 59:29 | 63:36 |
| | 4 | 192 | 75:28 | 112:32 | 73:30 | 20:18 |
| | 1 | 178 | 156:55 | 82:19 | 19:18 | 16:13 |
| 226 | 15 (all) | 205 | 65:14 | 130:43 | 65:25 | 51:31 |
| | 4 | 211 | 77:14 | 116:35 | 71:30 | 56:36 |
| | 3 | 198 | 92:40 | 111:30 | 86:37 | 20:24 |
| | 1 | 186 | 123:45 | 141:30 | 22:22 | 15:12 |
| 26 | 15 (all) | 213 | 78:15 | 114:34 | 96:40 | 37:22 |
| | 3 | 211 | 80:20 | 103:28 | 78:43 | 52:31 |
| | 2 | 190 | 86:45 | 83:20 | 112:49 | 20:20 |
| | 1 | 177 | 105:50 | 138:27 | 23:19 | 16:13 |

- **Each further berry takes further neurons**: in all three cells one neuron is enough for A and B, C needs two to four, and the lean towards D three to five. The three are relatives, so this is one case and not three.
- It also shows that counting needed neurons by food is too blunt: one neuron finds over 80 % of the food, so by the 85 % rule cell 226 "needs one neuron", though it loses C and D with the others.

So complexity is now measured by knowledge (`analysis/knowing.py`): a cell *tells a berry apart* if it eats 1.5 good for each bad one and a quarter more good ones than without a brain; what it needs is the smallest brain left that keeps at least half of each of these preferences (as a logarithm).
The rule was made after seeing the three cells above, for which it gives 5, 4 and 3. Three random cells of each of the eight lineages, before round M24 and after it with kept senses. Predictions, written down before the run:

1. On average cells need at least one neuron more after the round than before it.
2. They need more in at least five of the eight lineages.
3. Cells that tell three or four berries apart need at least 1.5 neurons more on average than those that tell two apart.

## Round M25: more cells
Every step towards C and D pays, and yet one lineage in eight took the steps. About 220 grazers live in the large world, so few useful mutations turn up, and most of those are lost by bad luck. So round M24's lineages with kept senses go on for 90,000 steps
in a world four times larger again (`huge`, for about 800 grazers) and, to compare, in the large one (`analysis/complexity.py run huge`, `runs/exp_huge`). As population averages can hide specialists, the measure is now how many berries single cells know:
eight random cells of each lineage, each tested as clones (`analysis/single_cells.py huge`; `graduates` for the start). Predictions, written down before the run:

1. After 90,000 steps in the huge world at least three of eight lineages have four or more of eight cells that know three or more berries. In the large world at most two.
2. Cells know more berries on average in the huge world than in the large one in at least five of the eight pairs.
3. In the huge world at least one cell that seems to know all four still does when tested again in other worlds.
