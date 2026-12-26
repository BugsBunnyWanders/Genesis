# Does hard-shell food favour adhesion and energy sharing?

**Independent cells left the most living descendants.** Across 128 matched seeds, independent populations averaged **72.59** living descendants at tick 20,000. Adhesion alone averaged **54.19**. The three sharing treatments averaged **53.08 to 53.88**, with no clear benefit over adhesion alone. In the separate trial starting with only six adhesive founders, we found no clear advantage for their families.

Unbonded cells could still work on the same barrier. In the independent worlds only 34 of 467,414 openings had a single contributor. One family in a sharing world also reproduced through **five consecutive colony generations**. That exceptional chain coexisted with lower average population success.

[Plan](../PLAN.md#phase-2f--environmental-pressures) · [Hard-shell data](hard-food.csv) · [Exposed-food data](reproduction.csv) · [Analysis](../genesis/hard_food.py) · [Replay](../README.md#watch-a-shell-open)

![Paired mean living descendants relative to independent cells. All four intervals lie below zero.](hard-food.svg)

## Did bonding help Bob leave descendants?

Each row covers 128 worlds. With shells and without shells are **mean living descendants per world** at tick 20,000. The other columns refer to the hard-shell runs. Survived counts worlds with living cells. Reproduced and repeated count worlds with at least one or at least two consecutive successful colony splits. Longest chain is the maximum number of consecutive successful splits on a single branch.

| Rule | Survived | With shells | Without shells | Reproduced | Repeated | Longest chain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent cells | 79 | 72.59 | 109.33 | 0 | 0 | 0 |
| Adhesion alone | 61 | 54.19 | 99.06 | 57 | 13 | 4 |
| Passive 10% | 61 | 53.14 | 90.35 | 58 | 13 | 2 |
| 10% with reserve | 63 | 53.08 | 98.55 | 62 | 12 | 3 |
| Mutable rate and both limits | 59 | 53.88 | 92.68 | 56 | 12 | 5 |

In the four standard bonding treatments, 233 of 512 worlds saw a qualifying colony split and 50 saw a repeat. Two chains exceeded the old record of three generations. Seed 86 reached four with adhesion alone. Seed 26 reached five with a mutable rate and both limits evolving. The four treatments reuse the same 128 seeds.

### Where did the population difference come from?

At the final census, independent cells survived in **79 of 128 worlds** and adhesion alone in **61**. The paired survival difference for adhesion was −14.06 percentage points [−22.66, −5.47]. Independent cells were the only survivors in 26 pairs, and adhesion alone was the only survivor in eight.

| Rule | Both alive | Rule only | Independent only | Both extinct | Difference if both alive | Difference if only one alive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Adhesion alone | 53 | 8 | 26 | 41 | -75 | -2,280 |
| Passive 10% | 48 | 13 | 31 | 36 | -99 | -2,390 |
| 10% with reserve | 47 | 16 | 32 | 33 | -314 | -2,183 |
| Mutable rate and both limits | 45 | 14 | 34 | 35 | -48 | -2,347 |

The first four numeric columns count seed pairs. The last two sum differences in living descendants across those pairs, subtracting independent cells from the named rule. Both extinct contributes zero.

Of the 2,355 fewer living descendants with adhesion alone, **2,280 (96.8%)** came from pairs in which only one world survived. In the 53 pairs where both survived, adhesion trailed by 75 descendants in total, or 1.42 per pair. This breakdown describes the source of the gap. The surviving pairs are a selected subset.

### How did shells change the comparison?

Each row subtracts the independent population in the same seed. Brackets show paired 95% bootstrap intervals. More, fewer and tied count seeds at the final census. The next column averages the difference over ticks 16,001–20,000. The last column takes the gap with shells and subtracts the corresponding gap in the archived exposed-food worlds.

| Rule vs independent cells | Mean difference | More / fewer / tied | Last 4,000 ticks | Change in gap vs no shells |
| --- | ---: | ---: | ---: | ---: |
| Adhesion alone | −18.40 [−28.84, −8.04] | 35 / 48 / 45 | −18.54 [−28.85, −8.33] | −8.13 [−21.96, +5.54] |
| Passive 10% | −19.45 [−30.53, −8.13] | 37 / 54 / 37 | −19.96 [−30.89, −8.98] | −0.47 [−15.49, +14.99] |
| 10% with reserve | −19.51 [−30.77, −8.29] | 33 / 61 / 34 | −19.54 [−30.64, −8.35] | −8.73 [−22.79, +5.45] |
| Mutable rate and both limits | −18.71 [−30.34, −6.71] | 36 / 54 / 38 | −19.72 [−31.22, −7.99] | −2.06 [−18.15, +14.32] |

All four standard treatments left fewer descendants than independent cells in the hard-shell environment. However, all four intervals for **change in gap** include zero. Independent cells were already ahead on average with exposed food. We cannot attribute their lead specifically to adding shells.

### Does sharing help once bonding is possible?

Here each row subtracts adhesion alone, holding the environment and bond strength settings fixed.

| Rule vs adhesion alone | Mean difference | More / fewer / tied | Last 4,000 ticks | Change in gap vs no shells |
| --- | ---: | ---: | ---: | ---: |
| Passive 10% | −1.05 [−11.13, +9.59] | 32 / 44 / 52 | −1.42 [−11.28, +8.91] | +7.66 [−7.02, +22.84] |
| 10% with reserve | −1.11 [−12.33, +9.90] | 34 / 49 / 45 | −1.00 [−11.89, +10.05] | −0.59 [−16.17, +15.70] |
| Mutable rate and both limits | −0.31 [−11.53, +11.56] | 32 / 47 / 49 | −1.18 [−12.24, +10.49] | +6.07 [−9.97, +22.86] |

None of these intervals rules out either a gain or a loss in living descendants. The same conclusion holds for the final 4,000 ticks. This comparison tests whether offering a sharing rule to a population helps it, including the cells that never attach.

## How did unattached cells get through the shells?

A patch remembers damage until it fully repairs. A cell can leave work behind for other visitors. Even after the shell opens, food is available to anyone arriving in time.

| Rule | Worlds opening a shell | Openings | Solo | Multiple, one at breach | Multiple at breach | Mean core intake | Core share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent cells | 90 | 467,414 | 34 | 297,819 | 169,561 | 16,397 | 21.1% |
| Adhesion alone | 104 | 470,116 | 4,545 | 189,154 | 276,417 | 13,750 | 23.8% |
| Passive 10% | 108 | 451,577 | 4,812 | 178,476 | 268,289 | 13,242 | 23.7% |
| 10% with reserve | 108 | 449,148 | 4,659 | 179,527 | 264,962 | 13,196 | 23.5% |
| Mutable rate and both limits | 109 | 432,080 | 4,047 | 176,091 | 251,942 | 12,754 | 23.3% |

The opening counts pool all 128 worlds in a treatment. Solo means a single distinct cell contributed since the last complete repair. The next two columns count openings with multiple contributors, separated by whether one or more than one cell was present on the breach tick. Mean core intake is energy per world from protected tiles. Core share is the fraction of total harvested energy those tiles supplied.

In the independent treatment, **297,819 openings (63.7%)** involved multiple contributors but just one cell on the breach tick. Another 169,561 involved two or more cells on that tick. These counts establish that physical attachment was unnecessary for joint access. They do not establish that cells intentionally coordinated. Opening counts also depend on how long each population survived.

## What if only a few founders can initially bond?

In the sixth population, six of 60 founders started with adhesion strength 0.8. The other 54 started at zero. All descendants could mutate. These worlds averaged **69.95** living descendants and survived in **75 of 128** seeds. The gap against independent cells was −2.63 [−11.84, +6.50] descendants per world.

The six families left 584 of 8,954 living descendants (6.5%) across the final censuses. The same six labels in the independent control left 502 of 9,291 (5.4%). Starting location and inherited controllers can influence a family's prospects even without attachment.

Within each world, we compared descendants per original founder for the six families against the 54 others, then subtracted the same difference in the independent control. The adjusted estimate was **+0.17 [−0.55, +0.89]** living descendants per founder. There was no clear advantage when initially rare. The analogous estimate for 30 initially adhesive founders under adhesion alone was −0.09 [−0.63, +0.44]. Founder labels track ancestry. Adhesion strength can change in later generations.

## Five consecutive generations in seed 26

With a mutable sharing rate and both limits evolving, one family reached **five generations of successful splits**. The longest chain in the [previous exposed-food comparison](REPRODUCTION.md) was three. We chose this example for its length, so it cannot establish a general advantage for shells or sharing.

| Tick | Parent colony | Daughter IDs | Cells at separation | Peak cells within 100 ticks |
| ---: | ---: | --- | --- | --- |
| 14,258 | 261 | 270 and 271 | 10 and 5 | 12 and 7 |
| 14,824 | 271 | 286 and 287 | 12 and 2 | 14 and 3 |
| 15,091 | 286 | 291 and 292 | 10 and 6 | 13 and 8 |
| 15,458 | 291 | 295 and 296 | 6 and 9 | 7 and 11 |
| 15,626 | 296 | 303 and 304 | 8 and 3 | 9 and 5 |

Each daughter stayed distinct for 100 ticks. No member of a splitting parent died on those five ticks. The last two daughters both lost their colony identities before tick 16,000. Their cells could still have survived separately or in new groups. This is one chain through successive daughters, with only one daughter continuing the chain at each step.

To inspect the ancestry, follow the same colony IDs in a fresh replay of the first 16,000 ticks. The command below prints each split in the table and its confirmed daughters.

```python
from genesis.hard_food import start
from genesis.lineages import Tracker

trial, _ = start(26, "conditional_mutable")
tracker = Tracker()
trial.advance(16000, after_step=tracker.observe)
result = tracker.reproduction(16000)
for parent in (261, 271, 286, 291, 296):
    print(tracker.colonies[parent].ended, parent, result["success"][parent])
```

## What changed in the world?

The same 16 renewable patches have a protected centre and four accessible neighbouring tiles each. At an isolated patch the centre receives 28% of scheduled input and each neighbour receives 18%. Where patches overlap, their contributions still add. A barrier covers the entire centre tile, including any supply from neighbouring patches. The chemical signal still reflects the food behind the barrier. This test measures the cost and value of access to existing food, with no bonus energy for opening a shell.

- Each cell whose centre occupies a protected tile with food after movement contributes one unit of work per tick while it is closed. Everybody can contribute. There is no special action or extra energy charge.
- A shell opens at six units. One cell staying for six ticks, two together for three ticks, or a succession of visitors can all open it. Each idle tick repairs a quarter unit. A complete repair or an empty tile clears previous work.
- Food becomes available immediately for 12 ticks including the opening tick. A new shell then starts intact. A visitor can arrive after the opening and eat. The normal intake limit of one per cell per tick and equal division on contested tiles still apply.
- The [barrier logic](../genesis/shells.py) never reads bonds, traits, or family membership. Cell IDs count distinct contributors for reporting only. A cell's ordinary energy cost, movement, controller, mutation and rules for division and death are unchanged.

### Matched experiment

We ran six populations per seed for seeds 0–127, up to 20,000 ticks or extinction. All start with 60 cells in the same 48 × 48 world. We kept the scheduled refill of 8.64 energy units per tick, the original food capacity and the [400-tick shortage cycle](CYCLING-FOOD.md). The actual energy harvested can differ. Bonds use the same 2.5× extension limit as [Phase 2E](REPRODUCTION.md).

In five primary conditions, half the founders start with adhesion strength 0.8 and half with zero. In the independent control the trait is neutral because physical attachment is disabled. Cells still collide and can gather at the same food. Adhesion-enabled populations can contain both solitary cells and groups. Adhesion alone has no energy exchange. The other treatments use passive 10% transfer, a fixed 10% rate with an evolving donor reserve, or a mutable rate with both donor reserve and recipient threshold evolving. A sixth population starts with only six adhesive founders. Their identities are matched in the independent control.

The primary outcome is the number of living descendants excluding the original founders at tick 20,000. Every seed counts, including extinct worlds with zero descendants. Survival means any cell remains. Colony reproduction uses the [100-tick criterion](REPRODUCTION.md#2e-b--distinguish-breakage-from-reproduction). At least two bonded fragments must each grow beyond their initial size and stay distinct through that deadline.

We subtract outcomes within each seed before averaging. The 95% intervals use 10,000 bootstrap resamples of whole seed pairs, with random seed 2026. The same seeds are used across comparisons and checkpoints. The intervals are exploratory and unadjusted for multiple comparisons. A common seed matches initial conditions. Once populations diverge, they can consume different random draws.

### Reproducing the study

After [installation](../README.md#run-the-first-experiment), the first command summarises the saved runs. The second regenerates them. The last command reproduces the [illustrative seed 3 replay](../README.md#watch-a-shell-open).

```sh
python -m genesis.hard_food --summarize experiments/hard-food.csv --baseline experiments/reproduction.csv
python -m genesis.hard_food --seeds 128 --workers 4 --csv runs/hard-food.csv --baseline experiments/reproduction.csv
python -m genesis --seed 3 --ticks 1000 --cycling-food --colony-bonds --hard-shells --compare --replay runs/shells.html
```

The [hard-shell archive](hard-food.csv) holds 9,984 observations across 13 checkpoints. Use `checkpoint` to select a census. `tick` stops at extinction. Counts such as `openings` and `successful` accumulate over time. Summing them across checkpoints would count early events repeatedly. `harvest` is energy obtained at protected centres and `intake` covers all food. `minority_descendants` follows the same six founder IDs across all treatments. `adhesive_descendants` follows founders labelled adhesive at the start. Both count ancestry regardless of later mutations.

The batch used Python 3.12.16 and NumPy 2.3.5 with local compiled acceleration for motion, collisions and diffusion. The repository commands use NumPy. We checked every recorded field against NumPy at all 13 checkpoints for all six populations of seed 42, and independently recalculated the paired means and intervals from the CSV.
