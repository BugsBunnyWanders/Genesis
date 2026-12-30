# Project Genesis · From single cells to evolving intelligence

**What can evolve if we give artificial cells a world to live in, a way to learn and a way to reproduce?**

Genesis starts with single cells that can sense a chemical gradient. The long-term question is whether simple local interactions can give rise to bodies, senses, nervous systems and eventually intelligent behaviour.

**Our first milestone is a stable multicellular lineage.** When a cell divides, the two cells can go their separate ways. Under what conditions do cells that stay together leave more descendants?

[Run the simulation](README.md#run-the-first-experiment) · [Roadmap](#roadmap) · [First experiment](#first-experiment) · [Adhesion experiment](#adhesion-experiment) · [Genesis Prime](#genesis-prime)

## Design decisions

- **Start with cells.** A single cell is already a complete organism. Starting here lets us study how a larger body might arise through division, attachment and interactions among cells. We deferred the earlier design for an animal with a large set of predefined sensory inputs and actions.
- **Specify the laws of a 2D world.** The simulation defines motion, resource availability, energy costs, chemical diffusion, reproduction and death. As we add collisions, decomposition and light, those rules apply to every cell. Evolution can exploit a physical effect only once the world supports it.
- **Keep perception local.** Start with chemical sensing and internal energy. A cell gets no map, food coordinates, object labels or view of the replay. Later, its body and receptors will determine which signals reach it.
- **Combine reinforcement learning with neuroevolution.** Founders start with random weights. Individuals can learn during life. Mutation and differences in reproductive success change the distribution of inherited traits across generations.
- **Keep human knowledge outside the organisms.** We supply basic capabilities and constraints. We leave strategies, signal meanings and social conventions for the population to discover. An optional language model could analyse logs or suggest hypotheses to an observer. It has no role in choosing actions or teaching the cells.

## Roadmap

We will introduce capabilities in stages. Each stage asks whether evolution and learning put those capabilities to use.

| Stage | Capability | Question |
| --- | --- | --- |
| 1 · Single-cell survival | **Implemented.** Renewable food, chemical sensing, movement, energy use, learning, division, mutation and death. | Can cells forage using local information? How much does lifetime learning help? |
| 2 · Division, adhesion and energy sharing | **Phases 2A–2E implemented.** Cells can form breakable bonds and exchange energy subject to inherited limits. An observer follows colony ancestry through splits. | Do connected families leave more descendants? Can fragments grow and split again across generations? |
| 2F · Environmental pressures | **2F-A through 2F-C implemented.** Hard-shell food, directional hazards and evolving predators can be enabled separately or together. | When do the benefits of staying attached outweigh the costs? Can a rare adhesive family spread? |
| 3 · Intercellular signalling | **Implemented.** Neighbours exchange a signed value using inherited sender and receiver weights. | Does one cell's signal change another's behaviour in a way that helps the group? |
| 4 · Specialisation | [128-seed study](experiments/SPECIALISATION-128.md) of inherited and locally regulated allocations across five functions. | Can division of labour emerge and recur in descendants? |
| 4A · Directional stress | [128-seed study](experiments/DIRECTIONAL-STRESS-128.md) with no radiation, changing directions and one fixed direction per seed. | Does persistent exposure make specialisation more valuable in bonded groups? |
| 5 · Light and occlusion | Add light propagation, shadows, opacity and mutable receptor sensitivity and placement. | Can a lineage progress from detecting brightness to distinguishing direction or spatial patterns? |
| 6 · Deformable bodies | Let connected cells exert forces, contract and change the shape of a body. | Can coordinated changes in shape produce useful movement? |
| 7 · Neural evolution | Let inherited developmental rules vary connections among sensory, signalling and motor cells. | Can a distributed controller evolve into a more capable nervous system? |

### How a body could develop

Today the genome encodes a small controller. The longer-term design is for inherited rules to govern how cells divide, attach, differentiate and connect. A cell could respond to mechanical stress, signals from neighbours, energy and its own recent state by contracting, emitting a signal or requesting resources. A lineage could then develop cells that specialise in sensing, transmitting signals or producing movement. The exact genetic encoding remains open.

### How vision could evolve

Consider a world where food grows more readily in light. A mutation that makes a cell sensitive to brightness could help it find food. Two receptors on opposite sides of an opaque body could receive different light levels. That difference gives the controller information about direction. Receptor orientation, shielding and a cavity could eventually provide finer spatial information.

This is one possible experiment. The simulator would calculate how much light reaches each receptor. The organism would have to learn or inherit a useful response. We would never need to give it a command to grow an eye or an input that says where the food is.

## First experiment

Use `--point-cells` to reproduce this original baseline. The [Python and NumPy simulation](genesis/world.py) runs without a display. Positions are continuous in a wrapping 2D world. A 48 × 48 grid stores food and chemical signals. By default, 60 founders compete for 16 renewable food patches.

Each tick, food replenishes and its signal spreads and decays. Each cell samples the signal to its left and right and reads its energy. Its [four-unit recurrent controller](genesis/brain.py) chooses whether to turn left, continue straight or turn right. Cells move at a fixed speed, share food on the same tile and pay an energy cost. Cells die at zero energy or below. At 12 units a cell divides and splits its energy equally with its offspring.

Three processes can change behaviour at different timescales.

| Process | What changes | What a newborn receives |
| --- | --- | --- |
| Recurrent memory | Recent inputs and previous state affect the next decision. | Zeroed memory. |
| Lifetime learning | Net energy gain supplies the reward. A policy gradient uses a decaying trace of recent decisions to adjust output weights. | Zeroed weight adjustments and trace. |
| Evolution | Each division copies the parent's starting weights with mutation. Cells that reproduce more contribute more descendants. | A mutated starting controller and the parent's founder-family ID. |

The parent keeps its experience. A newborn can inherit a tendency to turn towards a stronger signal even though it has never encountered food itself.

### Compare runs with and without lifetime learning

After [installation](README.md#run-the-first-experiment), run the same starting world twice.

```sh
python -m genesis --point-cells --seed 42 --ticks 500
python -m genesis --point-cells --seed 42 --ticks 500 --no-learning
```

| Seed 42 at tick 500 | Living cells | Births | Deaths | Founder families left | Deepest living generation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Learning enabled | 74 | 97 | 83 | 7 | 7 |
| Learning disabled | 17 | 28 | 71 | 5 | 6 |

These are reference runs with Python 3.12.16 and NumPy 2.3.5. The switch disables lifetime weight updates only. Memory, mutation and selection remain active. A shared seed matches the starting conditions. As populations diverge, subsequent random draws can differ. Compare multiple paired seeds before drawing conclusions about learning.

In this baseline cells can overlap, so a dense cluster of one colour may simply be relatives feeding in the same place. The next experiment introduces physical contacts and tracks actual links.

## Adhesion experiment

**Test whether staying together pays.** [Phase 2](experiments/README.md) compares the same starting populations with and without attachment. Each cell still has its own controller, energy budget and reward.

- **2A · Contact physics.** Cells have a fixed radius, velocity, thrust and drag. Collisions push them apart. This is the experimental control.
- **2B · Heritable adhesion.** A cell and its newborn may form a spring-like bond. Stretch can break it. A cell can have multiple links. Each cell has a permanent ID, and the replay distinguishes connected groups from neighbouring cells. Bonds carry no direct reward or energy cost.
- **2C · Passive energy sharing.** [Compare bonded populations with and without energy exchange](experiments/SHARING.md). The original experiment uses a fixed 10% rate.
- **2D · Heritable permeability.** [Compare mutable and fixed membranes](experiments/PERMEABILITY.md). Each child inherits its parent's permeability with a small, independent mutation. The lower of two linked cells' values limits energy exchange. The [20,000-tick comparison](experiments/PERMEABILITY-20000.md) follows two starting rates and neutral markers across 128 seeds.
- **Environmental variability.** [Rotate local food shortages](experiments/CYCLING-FOOD.md) and test whether mutable permeability helps compared with fixed 10% sharing. Both populations experience the same depletion and refill schedule. Steady-food runs remain available as a reference.
- **Food distribution and colony size.** [Test separated food patches and longer-lasting bonds](experiments/COLONIES.md). Concentrate the same food budget in fewer patches and independently vary how far a bond can stretch. Measure whether larger connected groups form, whether some members feed while others go without, and whether sharing changes the number of living descendants.
- **Energy sharing in larger colonies.** [Compare adhesion alone, fixed 10% sharing and mutable sharing](experiments/STRONG-BONDS.md). Keep the original 16 patches, rotating shortages and 2.5× extension limit in all three worlds. Count living descendants and check survival separately across 128 matched seeds.
- **Conditional sharing.** [Test whether donors benefit from regulating transfers](experiments/CONDITIONAL.md). Let newborns inherit and mutate a protected energy reserve and a threshold for helping a neighbour. Compare each version with passive sharing under the same permeability rule, then with adhesion alone. Track how often cells limit transfers and how that affects rescues, division delays and living descendants.
- **Separate sharing limits.** [Let one limit evolve at a time](experiments/LIMITS.md). Compare protecting the donor's own reserve with checking the neighbour's energy. Run both rules on the same 128 seeds at fixed 10% and with mutable permeability. Use the passive and joint runs to measure what each limit adds, and check survival separately from living descendants.
- **2E-A · Colony tracking.** Follow connected groups of at least two cells at tick boundaries. Keep the colony ID through growth and partial loss while one bonded piece continues. Track original members, size, lifetime, parent and daughters separately from a cell's founding family.
- **2E-B · Natural fragmentation.** Trace a split when two or more pieces each retain a bond from the parent. Only count reproduction when at least two pieces grow and remain distinct through the next 100 ticks. Also evaluate 10 and 400 ticks. No colony receives a growth or survival bonus.
- **2E-C · Recurrence.** [Compare colony reproduction](experiments/REPRODUCTION.md) in five matched worlds per seed. Check whether one or several daughters can reproduce again. Separately, put families with and without reserve-limited sharing in the same world to compare living descendants directly.
- **Controls.** Preserve these worlds as a baseline for testing changes to the environment. Signalling and any explicit group-level reproductive machinery remain outside these comparisons.

### Evidence for the milestone

The first question is whether descendants of adhesive founders have a reproducible advantage. The [matched runs](experiments/README.md) count living descendants per original founder, including families that died out, and measure how long bonds persist. The simulation counts individual cell divisions as births.

Phase 2E distinguishes repeated group reproduction from one founder's descendants simply remaining alive. Repeated fragmentation is one test of continuity. Establishing a stable multicellular lineage also requires sustained replacement of groups and evidence of a reproducible fitness advantage.

## Phase 2F · Environmental pressures

Change one feature of the environment at a time. A cell's location, contacts and physical properties determine what happens to it. The environment never checks colony size, family identity or a strategy label to decide who earns food or survives.

- **2F-A · Hard-shell food.** [Test protected patch centres](experiments/HARD-FOOD.md). Keep the original food budget, chemical signal mechanism, patch layout and rotating shortages. Contact wears a barrier down. A solitary cell can open it, several cells can contribute, and any visitor can feed while it is open. Compare independent cells, adhesion alone, passive 10% sharing, 10% with an evolving reserve and a mutable rate with both limits. Also start adhesion at low frequency and follow the same labelled founders in a control.
- **2F-B · Environmental hazards.** [Test local shielding against directional pulses](experiments/SHIELDING.md). Each cell blocks some exposure according to its projected overlap with those behind it. Bonded and unbonded neighbours obey identical rules. Compare all six starting populations with uncovered food and rotating shortages, plus independent and adhesion-only populations with uniform exposure. Use the Phase 2E runs as the hazard-free baseline. Track damage, survival, descendant counts, rare founder families and colony reproduction.
- **2F-C · Physical predation.** [Test evolving foragers](experiments/PREDATION.md) with a fixed mouth opening and a bounded grip. Hunters spend energy to survive and pursue prey. Captures finance survival and division. Offspring inherit speed, turning ability and grip strength with mutations. Match the starting hunters across populations and let their numbers diverge. Replay each contact without spring forces for one tick to measure when bonds prevent or enable a fit. Track hunter and prey extinction separately.

For each pressure, use the same seeds with the pressure absent and present. Count living descendants including extinct families, check survival separately, and trace repeated colony reproduction. Compare sharing with adhesion alone as well as with independent cells. Preserve negative results. Move on to Phase 3 after the comparisons even if no rule consistently favours bonding. Signals may change which strategies work.

## Phase 3 · Intercellular signalling

Give each cell one local channel without assigning a message to food, danger, kinship or any action. A cell emits from its previous recurrent state. Neighbours within 1.5 units can receive it whether or not they are attached. The simulation gives no reward for sending, receiving or responding.

The [matched experiment](experiments/SIGNALLING.md) separates the immediate effect on a turn from the longer-term effects on living descendants, population survival and recurring colony reproduction. A muted replay measures one decision. A separate world with signalling disabled provides the population control. A change in behaviour alone does not establish that a useful convention evolved.

The [predation comparison](experiments/SIGNALLING-PREDATION.md) adds evolving hunters. The [motion-sensing follow-up](experiments/MOTION-PREDATION.md) gives both prey populations two local readings of nearby movement. Inherited weights determine how the readings influence the controller. No input identifies a hunter or prescribes a response.

The [controller experiments](experiments/CONTROLLER-PREDATION.md) keep signalling optional in every comparison.

- **3A · Capacity.** Increase the number of recurrent units from four to eight or sixteen, keeping the learning rule fixed.
- **3B · Injury.** Let an unsuccessful grip cost a surviving cell energy. Its existing learning rule can then respond to the loss.
- **3C · Recurrent learning.** Let each cell adjust its sensory, recurrent and action weights during life. Test this both with and without injury. Newborns start with inherited weights and no learned adjustments.

Measure the effect of signalling in matched worlds. Replay individual contacts to see how often removing one input changes a capture. Either result can change independently of the other.

### 3D · Physical ingestion

Keep the signalling, motion and recurrent learning settings from 3C fixed. Let neighbouring disks obstruct a closing mouth, make crossing bonds resist closure and allow a sufficiently wide opening to engulf several cells together. A hunter has no access to colony identity, family or group size.

In the [matched comparison](experiments/INGESTION-PREDATION.md), measure the fitness effect of enabling adhesion under each mouth rule. Test whether changing the mouth changes that effect. Follow initially adhesive families from both common and rare starts and track successful splits down the same colony branch. A blocked meal alone cannot establish an evolutionary advantage.

## Phase 4 · Cell specialisation

Every cell starts with access to the same five functions. Founders allocate equal shares. The genes that divide a fixed capacity among the functions can mutate at birth. In the regulated treatment the same genes can produce different allocations as the cell's recurrent state changes. A cell has no explicit profession, colony position or group objective.

The [first comparison](experiments/SPECIALISATION.md) uses wide physical mouths from 3D. Compare balanced, inherited and regulated allocations both with bonds enabled and with independent cells. Measure the change in the value of adhesion, the variation among connected cells, survival, energy and repeated colony reproduction. The first pilot checks that the mechanisms work.

Evidence of division of labour would require complementary contributions that improve collective performance and recur after fragmentation. A difference in trait expression on its own only demonstrates differentiation. Testing those contributions and following their recurrence are open questions.

## Phase 4A · Directional stress

The [pilot](experiments/DIRECTIONAL-STRESS.md) keeps all six Phase 4 populations and varies the direction of the existing radiation pulses. A fixed world direction can still expose different cells as a colony turns or fragments. Track which end of each bond takes the higher dose at successive pulses, how those cells invest their capacity and how often they divide. Compare the benefit of specialisation in bonded and independent worlds before comparing radiation schedules. Cells receive no position labels or rewards for sheltering neighbours.

The [full comparison](experiments/DIRECTIONAL-STRESS-128.md) found an advantage for adhesion across all three environments. Keeping the direction fixed gave no clear additional benefit to adhesion or specialisation. Only two of the 384 fixed-direction worlds with bonds enabled retained a repeatedly reproducing colony branch at tick 20,000.

## Genesis Prime

**Long-term vision.** Start a world once, let its history accumulate for months or years, and return to discover what changed while nobody was watching. We want to be able to trace an unfamiliar behaviour or body shape back to its ancestors. Prime is a proposal. The current simulator runs finite experiments.

### Two kinds of world

| | Experimental worlds | Genesis Prime |
| --- | --- | --- |
| Purpose | Test one hypothesis with matched controls | Observe the history of one persistent ecosystem |
| Duration | Fixed checkpoints and repeatable runs | No preset final tick |
| Rules | Try new mechanics, seeds and parameters | Record and pin a tested version at launch |
| Intervention | Restart, branch and replay freely | Observe by default and record any necessary intervention |
| Extinction | Count it in the results | Preserve the final state and history. Any reseeded world starts a separate branch. |

If a discovery in Prime suggests a new experiment, fork a checkpoint. Keep Prime's timeline intact. A crash recovery continues the same lineage. Changing the rules or rolling back an unfavourable evolutionary outcome creates a new history.

### Combining pressures in Prime

The aim is one ecosystem in which all compatible, tested mechanics can interact. Ordinary and protected food, rotating shortages, local hazards and predation can coexist. Their intensity can vary across places and seasons, so a sheltered patch might support solitary cells while a different habitat rewards a connected group. Test those combinations in experimental worlds before launch. Preserve the ability of lineages to evolve different responses without assigning a preferred strategy or prescribing a fixed sharing rate to every cell.

Freeze the selected laws and schedules in the launch version. Save the state of each active process, including shell damage and open timers, at checkpoints. New rules after launch belong in a separate branch. Prime has no scheduled end and no automatic reseeding.

### Running a persistent world

1. **Separate simulation from viewing.** Run a headless process on a dedicated machine. Each tick advances the environment, sensing, movement, interactions, learning, energy exchange, death and reproduction. A read-only viewer can connect or disconnect without changing the simulation's random draws or speed requirements.
2. **Make recovery reproducible.** Save versioned checkpoints with the tick, rules, environment and food cycle, cell identities and ancestry, positions, velocities, bonds, inherited traits, learned weights, memory, energy, counters and every random generator state. Write a new checkpoint atomically and retain a verified previous copy. Compare a resumed run against an uninterrupted run tick by tick before relying on it.
3. **Bound storage and processing costs.** Keep recent checkpoints, spaced historical snapshots, lineage records and short windows around interesting events. Aggregate older measurements. Benchmark memory, throughput, disk growth and restore time in long unattended trials. A viewer should never require the entire history of frames in memory.
4. **Make discoveries inspectable.** Track extinctions, lineage turnover, group size and lifetime, resource flows, inherited variation and recurring behaviour. Flag candidates for review, save the relevant lineage and replay, then test the proposed explanation in matched experimental worlds. An alert must never reward a cell or change its environment.

### Open-ended evolution

Running for a long time gives evolution opportunities. A population can also settle on a simple strategy, drift or disappear. We will look for **new heritable capabilities that persist, recur or spread**. A new genome, a larger population or a record-sized group alone is weak evidence.

- **Remove fixed limits in stages.** Today's controller has a fixed number of weights and memory units. Explore variable-length genomes, duplication and deletion, mutations that change neural connections, and inherited developmental rules that can grow different body structures. Keep viable changes possible without specifying a final shape.
- **Make new ecological roles possible.** Test resources distributed unevenly in space and time, local signalling, specialisation and interactions between lineages. Keep the energy budget explicit. Avoid assigning roles or giving a direct bonus for being complex, cooperative or intelligent.
- **Test inheritance at the group level.** Follow groups through growth, fragmentation and regrowth. Ask whether descendants reliably rebuild the organisation of their parent group and whether that organisation improves reproductive success.
- **Distinguish adaptation from chance.** Compare discoveries with neutral traits, matched controls and independent replays. Test how a lineage fares in earlier and changed environments. Record losses of capabilities as well as gains.

**Before launching Prime**, demonstrate repeatable recovery, sustainable resource use and long unattended observation in experimental worlds. Publish the initial conditions, rule version and intervention policy with the first checkpoint. There is no promised generation at which multicellularity, intelligence or any other milestone must appear.

## Longer-term questions

If organisms evolve richer senses, memory and communication, we can ask whether they learn to cooperate, compete, exchange resources or develop shared signals. Language, trade, social structures and technology are speculative possibilities. For now, even finding that solitary cells consistently outperform attached groups would tell us something useful about the world we built.
