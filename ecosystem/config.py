"""Parameters of the ecosystem. World settings not listed here come from microbe.config."""
from dataclasses import dataclass

from microbe.config import Config


@dataclass(frozen=True)
class EcoConfig(Config):
    # A larger world than microbe's, at the same density
    size: float = 160.0
    grid: int = 80
    max_food: int = 1600
    food_growth: float = 4.5
    sugar_growth: float = 0.4
    n_lights: int = 4
    n_toxin: int = 7

    # Food grows in small dense blooms that appear mostly in the light and vanish again. Between
    # them the water is empty, so a cell has to steer to find food.
    n_blooms: int = 8               # 0 = spread evenly over all lit water, a control
    bloom_radius: float = 3.0
    bloom_life: float = 400.0       # mean steps until a bloom ends and another one begins

    # Food and sugar can give off scent in pulses (off by default: it made senses less useful, and
    # memory did not pay for it). Each region smells for a while, then goes
    # quiet although the food is still there. Finding it then takes memory.
    pulse_period: int = 0           # steps from one pulse to the next; 0 = steady scent
    pulse_share: float = 0.3        # share of the time a region smells

    # Populations: grazers eat food, sugar and molecules; hunters eat grazers
    max_grazers: int = 500
    max_hunters: int = 180
    start_grazers: int = 380
    start_hunters: int = 80
    min_grazers: int = 30       # below these the extinction guard adds cells
    min_hunters: int = 40       # with 10, good mutants were often lost by accident
    immigrants: float = 0.0     # share of the added cells that are strangers with random genes. The
                                # others are mutated copies of the survivors
    hunter_start_energy: float = 30.0
    hunter_divide_energy: float = 45.0
    hunter_base_cost: float = 0.07

    # Brain: the number of neurons evolves. Gain and loss are equally likely mutations.
    start_neurons: int = 3
    max_neurons: int = 24
    neuron_change: float = 0.05     # chance of gaining, and of losing, one per division
    neuron_cost: float = 0.0008     # energy per neuron per step

    # Berries: two kinds with their own scents. At any time one kind feeds and the other
    # poisons, and they swap roles at random moments, so no inborn preference is right for long
    n_berries: int = 800            # places for berries, half for each kind
    berry_growth: float = 8.0       # new berries per step
    # False: both kinds draw on the same growth, so when one is left uneaten and its places are full, the other grows faster.
    # True: each kind has half of the growth to itself
    berries_apart: bool = False
    # Which kind is good is decided everywhere at once, or (> 1) in each of berry_regions x berry_regions parts of the world
    # on its own. A cell in one place notices little of the difference, but a kind no longer fails in the whole world at once
    berry_regions: int = 1
    berry_patches: int = 12         # wandering patches where they grow, half for each kind
    patch_radius: float = 7.0
    berry_energy: float = 5.0
    berry_harm: float = 5.0
    berry_swap: float = 1000.0      # mean steps between swaps; 0 = never, a control
    # The gut of a grazer can evolve to suit one kind of berry better, and then it suits the other less. diet is 1 for a gut
    # made for kind A, 0 for B, 0.5 (the start) for both alike. A good berry feeds (2 * diet) ** diet_power times as much,
    # or the same with 1 - diet for B. Above 1 specialists get more out of their berry than they lose on the other, below 1 less
    diet_sd: float = 0.0            # > 0: diet changes by this much per division
    diet_power: float = 1.0

    # Shells: rich food that must be hammered open with the strike motor. A shell heals, so a cell has
    # to stay and keep at it. The content is shared by all grazers that touch it, workers or not.
    n_shells: int = 0               # places for shells; 0 = none
    shell_growth: float = 1.0       # new shells per step
    shell_energy: float = 30.0      # energy inside
    shell_strength: float = 8.0     # damage needed; one cell at full effort does 1 per step
    shell_healing: float = 0.3      # damage repaired per step
    shell_reach: float = 2.5        # how near a cell must be
    hammer_cost: float = 0.02       # energy per step at full effort

    # Wiring: which neurons, senses and motors are connected evolves too. On average as many
    # connections are gained as lost, so brains only get complex if that pays.
    evolving_wiring: bool = True    # False: everything is connected to everything, for free
    start_wiring: float = 0.4       # share of all connections that the first cells have
    body_plan: float = 0.0          # share of the new connections that follow the body: from a left-right sense straight to
                                    # turning, strong, towards or away at random. 0 = any two parts, weak at first
    wire_change: float = 1.0        # connections gained, and lost, per division, on average
    wire_cost: float = 0.0001       # energy per connection per step
    care_sd: float = 0.0            # > 0: the rewiring rate is inherited and evolves too, as in real cells,
                                    # whose repair genes decide how often DNA is copied wrongly. Relative
    care_limits: tuple = (0.01, 100.0)  # least and most, times wire_change. Equally far from 1, so
                                    # that chance alone favours neither side
    # Reflexes: connections straight from a sense to a motor. They evolve like the others.
    reflexes: bool = True           # False: every signal has to pass through a neuron
    start_reflexes: float = 0.05    # share of all possible reflexes that the first cells have
    evolving_pace: bool = True      # False: every neuron forgets its past activity at once
    pace_sd: float = 0.15           # mutation size of the pace, relative
    slowest_pace: float = 0.02      # share of its activity that the slowest neuron renews per step
    linger_sd: float = 0.0          # > 0: neurons can evolve to let go more slowly than they take in, as real ones do. Such a
                                    # neuron lingers on what it felt last until something new comes. This is how much that
                                    # changes per division, between 0 (the start) and 1 (never lets go)
    linger_works: bool = True       # False: the gene does nothing, to see what chance alone does to it
    gate_change: float = 0.0        # chance per neuron and division to lose its gate, or to gain one if it has none: a random
                                    # sense that has to speak for the neuron to hear anything new

    # Gene exchange: a dividing cell can give its child genes of a neighbour of its species. How
    # often it does so is heritable (0..1).
    mixing: bool = True             # False: every child has one parent only
    mate_range: float = 5.0         # how near the neighbour must be

    # Senses: each cell has only some of them. A sense has an acuity (0 = missing, 1 = perfect):
    # sharper senses are less noisy but cost more energy.
    evolving_senses: bool = True    # False: every cell has every sense, perfect and free
    start_senses: float = 0.3       # share of the senses that the first cells have
    sense_cost: float = 0.0015      # energy per step for a perfect sense
    sense_noise: float = 0.7        # noise of a sense with acuity near 0
    sense_gain: float = 0.01        # chance per missing sense of gaining it, per division
    side_senses: bool = True        # False: cells are too small to compare left with right, like real
                                    # bacteria, and no sense reports change. To find the way they
                                    # must remember how it smelled a moment ago
    wired_senses: bool = False      # True: a new sense comes connected to one random neuron
    sense_sd: float = 0.08          # mutation size of acuity

    # Learning during life: a cell remembers how each kind of berry turned out, and senses the
    # scents weighted by that experience. The learning gene (0..1) is how much one taste counts.
    learning: bool = True           # False: nobody learns, for control experiments
    learn_everything: bool = False  # True: not only berries. Any smell, light, call or structure that is
                                    # there when the cell feeds or gets hurt gains or loses value,
                                    # and the learnt scent is the sum of all of them by value
    head_start: bool = False        # True: the first cells steer to the learnt scent from birth. Evolution
                                    # need not find this connection, but is free to lose it
    plastic: float = 0.0            # > 0: connections from smells to the turn motor change with experience, as
                                    # synapses do: each works by this times the learnt value of its smell. A
                                    # learner then needs no special wire that mutation could cut
    trust_sd: float = 0.0           # > 0: how loudly learning speaks is inherited: each cell has a factor, 1 at first, by which
                                    # its learnt values count more or less than plastic. This is how much it changes per
                                    # division, as a share
    trust_limits: tuple = (0.1, 10.0)
    trust_works: bool = True        # False: the gene does nothing, to see what chance alone does to it
    # Scent comes in puffs, as it does in moving water: for a while a cell smells nothing at all, then again what is there.
    # A cell that still acts on the last puff bridges the gap. This simplest memory is a gene, echo: the share of the last
    # smell that is left after each step without any. What a cell has in its mouth it tastes even then, so learning goes on
    lulls: float = 0.0              # share of the time without scent
    lull_steps: float = 10.0        # mean length of a lull
    echo_sd: float = 0.0            # > 0: the echo changes by this much per division, between 0 (the start) and 1
    echo_works: bool = True         # False: the gene does nothing
    echo_of: str = "all"            # what it holds on to. "berries", "others": only those scents. "levels": how strong each was,
                                    # not on which side. "sides": only how much stronger it was on one side
    echo_for: str = "all"           # who hears it. "senses": only the senses, and with them reflexes and brain. "learning": only
                                    # the steering by learnt values, and the sense of them
    # Poisonous prey: every grazer has one of two inherited coats, each with its own scent. At any time one
    # coat is poisonous for hunters, and which one changes at random moments, so no inborn taste is right for
    # long. Only hunters smell the coats, in place of the two berries, which are no use to them.
    poison: float = 0.0             # energy lost per unit bitten out of a poisonous grazer. 0 = no coats
    poison_swap: float = 300.0      # mean steps between changes
    bite_learns: str = "no"         # with plastic, the strike motor of hunters can learn too. "smell": by the learnt
                                    # value of all it smells. "taste": by how prey with the coat it touches
                                    # turned out when bitten. Their learnt scent is then about prey only
    taste_fades: float = 0.005      # share of that experience forgotten per step, so that it tries again
    coat_change: float = 0.1        # chance per division that the child has the other coat
    makes_poison: bool = False      # True: poison is not tied to a coat but to an inherited gene of the grazer, has or has
                                    # not, so that warning scents and harmless mimics of them can evolve
    n_coats: int = 2                # kinds of coat. Hunters taste and remember each. By single senses they only smell the
                                    # first two, but what they learnt about prey steers them by the scents of all
    poison_cost: float = 0.03       # energy per step a grazer pays for making poison
    n_poisons: int = 1              # kinds of poison, at most 4. A grazer makes one or none, and each needs its own antidote
    inborn_taste_sd: float = 0.0    # > 0: hunters are born with a taste for each coat, -1..1, where learning starts from
                                    # and what fades returns to. This is how much it changes per division
    poison_smells: bool = False     # True: each poison has its own scent, so a grazer's coat is its poison (coat a: none).
                                    # Needs n_coats = n_poisons + 1
    antidote_sd: float = 0.0        # > 0: hunters can evolve an antidote, 0..1, and this is how much it changes per
                                    # division. With 1 poisonous prey is food like any other, with 0 it does full harm
    antidote_cost: float = 0.05     # energy per step for a full antidote, for each kind of poison
    antidote_total: float = 4.0     # all antidotes of a hunter together are at most this: below n_poisons it has to choose
    antidote_works: bool = True     # False: it costs but does nothing, to see what chance alone does to the gene
    poison_gene_change: float = 0.02    # chance per division that the child gains or loses the poison
    pleasure_half: float = 2.0      # energy eaten in one step that pleases half as strongly as possible
    habituation: float = 0.1        # how fast a smell that is always there stops being noticed
    keep_experience: bool = False   # True: when a cell splits, both halves keep what it has learnt and
                                    # the state of its neurons, as real cells do. False: the child
                                    # starts blank

    # Temperature: drifting warm springs in cold water, plus summers and winters
    n_warm: int = 4
    warm_radius: float = 24.0
    season: float = 0.25            # how much warmer summers and colder winters are
    season_length: int = 3000
    cold_from: float = 0.5          # below this temperature (0..1) cold drains energy
    cold_drain: float = 0.12        # energy per step at temperature 0

    # Pain: harm is felt at once, lingers, and teaches. How strongly is heritable (0..1).
    pain: bool = True               # False: nobody feels anything, for control experiments
    pain_half: float = 0.3          # energy loss per step that is felt half as strongly as possible
    pain_decay: float = 0.9         # share of the pain left after each step

    # Body
    move_cost: float = 0.10
    hunter_speed: float = 1.15      # hunters are bigger and swim faster for the same effort
    strike_aim: float = 4.0         # a bite has full force straight ahead, and cos(angle) to this
                                    # power beside it. 0 = equally strong up to 73 degrees
    reach: float = 2.8              # a bite reaches this far from the centre of a cell (two cells touch at 2), and
    spike_reach: float = 1.0        # this much further per unit of spike length. Long bites need no chase
    bite_power: float = 6.0         # energy torn out per step at spike length 1
    digest: float = 0.85            # share of torn-out energy a hunter keeps
    corpse_energy: float = 20.0     # extra energy in the body of a killed grazer
    gut: float = 0.0                # > 0: what a hunter tears out goes to its gut, which holds this much energy. The fuller
                                    # it is, the weaker the hunter bites. 0 = it can use any amount at once
    gut_flow: float = 1.0           # energy per step that the gut passes on to the body
    strike_cost: float = 0.02       # effort of striking, times spike length
    spike_cost: float = 0.02        # upkeep per unit of spike length
    armour_cost: float = 0.06
    max_spike: float = 3.0
    vibration_range: float = 6.0    # how far movement of the rival species is felt
    stillness_hides: bool = False   # True: only swimming makes vibrations. A cell that stops can hide
                                    # or lie in ambush, and its rival must remember where it was
    body_sd: float = 0.05           # mutation size for speed, spike and armour

    # Building: cells collect loose material and turn it into structures
    material: float = 1.0           # average loose material per tile; the total never changes
    carry_max: float = 3.0
    work_rate: float = 0.3          # material picked up or deposited per step at full effort
    work_threshold: float = 0.4     # weaker build signals do nothing, so building is a decision
    work_cost: float = 0.15         # energy per unit of material moved
    load_drag: float = 0.1          # slowing per unit carried
    erosion: float = 1 / 800        # share of every structure that crumbles per step
    structure_effect: float = 1.0   # 0 makes structures inert, for control experiments
    hinder: float = 1.5             # slowing by the rival species' structures
    shelter: float = 3.0            # weakening of bites on a cell inside its own family's structure
    kin_width: float = 0.04         # how similar the family mark must be to count as family
    stranger_hinder: float = 1.0    # slowing by structures of another family of the own species
    family_nests: bool = True       # False: structures serve every cell of the species alike
    binding: float = 0.04           # share of toxin caught per step by dense structure
    leak: float = 0.002             # share of caught toxin that escapes per step

    # Reefs: narrow crevices that never move. Grazers fit in, the bigger hunters hardly get through
    # and bite badly there. But little food grows inside, so a grazer has to come out to eat. Grazers
    # feel a reef as their own structures, hunters as those of their rival.
    n_reefs: int = 0                # 0 = none
    reef_radius: float = 5.0
    reef_hinder: float = 6.0        # slowing of hunters in the densest reef
    reef_shelter: float = 6.0       # weakening of bites on a cell in the densest reef

    # Signals: a short-lived chemical that cells release on purpose
    signals: bool = True            # False: calling does nothing, for control experiments
    call_cost: float = 0.01         # energy per step at full strength

    # Chemistry
    vent_rate: float = 1.0          # toxin molecules released per vent and step
    uptake: float = 0.10            # share of local molecules that pass through a cell per step
    hunter_chemistry: float = 0.0   # share of the energy in molecules that hunters can use. At 1
                                    # they evolve to live on toxin and hardly need prey
    grazer_chemistry: float = 1.0   # the same for grazers. At 0 they can make toxin harmless but not live on it
    enzyme_gain: float = 0.015      # chance per possible reaction of a new weak enzyme
    enzyme_sd: float = 0.08
    enzyme_cost: float = 0.012      # upkeep per unit of enzyme activity
