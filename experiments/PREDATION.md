# Phase 2F-C · Does predation favour multicellularity?

**We found no clear reproductive advantage for adhesion or sharing over independent cells.** Across 128 matched seeds, independent cells averaged 41.19 living descendants at tick 20,000, adhesion alone 36.94 and fully evolving sharing 42.85. The lead for evolving sharing was **+1.66 [−11.04, +14.09]** descendants. Over the last 4,000 ticks its average gap was **−0.12 [−12.85, +12.34]**. The data are consistent with a benefit or a cost.

**Predation did change how competitive evolving sharing was.** Without predators, fully evolving sharing trailed independent cells by 16.65 descendants. Adding predators shifted that gap by **+18.31 [+6.14, +30.65]**. Both populations suffered. Independent cells lost 68.14 descendants on average compared with their predator-free runs, while fully evolving sharing lost 49.83. That relative improvement brought the populations close to a tie.

![Average differences from independent cells in a world with predators](predation.svg)

[Watch a hunt](../README.md#watch-a-predator-hunt) · [Raw data](predation.csv) · [Analysis](../genesis/predation.py) · [Project plan](../PLAN.md)

## What happened to Bob?

Each row contains 128 worlds. Survived counts worlds with living prey at tick 20,000. The next two columns give mean living descendants per world with and without predators. They exclude the original founders and include zeros after extinction. The rare-start experiment has no matched predator-free run.

| Rule | Survived | With predators | No predators | Reproduced | Repeated | Longest chain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent cells | 52 | 41.19 | 109.33 | 0 | 0 | 0 |
| Adhesion alone | 43 | 36.94 | 99.06 | 76 | 18 | 2 |
| Passive 10% | 46 | 36.24 | 90.35 | 74 | 12 | 2 |
| 10% with reserve | 40 | 33.51 | 98.55 | 68 | 10 | 3 |
| Mutable rate and both limits | 50 | 42.85 | 92.68 | 68 | 10 | 4 |
| Rare adhesion | 53 | 42.78 | — | 67 | 9 | 2 |

Reproduced counts worlds with at least one [successful colony split](REPRODUCTION.md#2e-b--distinguish-breakage-from-reproduction). Two connected fragments must each grow and remain distinct for 100 ticks. Repeated counts worlds with at least two consecutive successes on the same branch. The longest chain anywhere in the batch reached four generations, with fully evolving sharing. The ability to reproduce as a colony is a separate question from whether bonding leaves more descendants across all seeds.

### Matched comparisons

Each row subtracts its named benchmark within the same seed. Positive differences favour the row. More, fewer and tied count seeds by living descendants at tick 20,000. The late average uses cumulative descendant counts at ticks 16,000 and 20,000. The final column measures how much adding predators changed the gap. Brackets give paired 95% bootstrap intervals.

| Rule vs independent cells | Mean difference | More / fewer / tied | Last 4,000 ticks | Change in gap vs no predators |
| --- | ---: | ---: | ---: | ---: |
| Adhesion alone | −4.25 [−17.38, +9.03] | 32 / 41 / 55 | −5.48 [−18.18, +7.33] | +6.02 [−8.13, +20.02] |
| Passive 10% | −4.95 [−18.45, +8.30] | 38 / 37 / 53 | −8.77 [−21.66, +3.93] | +14.03 [−0.68, +28.90] |
| 10% with reserve | −7.68 [−20.25, +4.52] | 32 / 40 / 56 | −10.61 [−23.24, +1.89] | +3.10 [−10.23, +16.63] |
| Mutable rate and both limits | +1.66 [−11.04, +14.09] | 41 / 35 / 52 | −0.12 [−12.85, +12.34] | +18.31 [+6.14, +30.65] |

| Rule vs adhesion alone | Mean difference | More / fewer / tied | Last 4,000 ticks | Change in gap vs no predators |
| --- | ---: | ---: | ---: | ---: |
| Passive 10% | −0.70 [−12.63, +10.92] | 37 / 29 / 62 | −3.29 [−14.87, +8.15] | +8.02 [−6.90, +22.83] |
| 10% with reserve | −3.43 [−15.22, +8.23] | 31 / 34 / 63 | −5.13 [−17.14, +6.70] | −2.91 [−16.66, +10.76] |
| Mutable rate and both limits | +5.91 [−6.94, +19.20] | 38 / 36 / 54 | +5.36 [−7.85, +18.67] | +12.30 [−2.05, +27.06] |

All seven endpoint intervals include zero. Even the best observed sharing rule had an uncertain advantage over adhesion alone, **+5.91 [−6.94, +19.20]**. Some prey died out before hunters arrived. Restricting the comparison to the 105 pairs where hunters entered both the fully evolving and independent worlds gave **+5.19 [−8.56, +18.70]**. This subset check conditions on early survival, so the all-seed comparison remains primary.

### Why a population can lead in descendants and trail in survival

The following table compares each treatment with independent cells in a separate world of the same seed. The last two columns split the **total** difference in descendants across 128 pairs. Dividing their sum by 128 gives the mean difference. This breakdown describes the results and cannot establish the cause of extinction.

| Rule | Both alive | Rule only | Independent only | Both extinct | Difference if both alive | Difference if only one alive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Adhesion alone | 21 | 22 | 31 | 54 | 239 | -783 |
| Passive 10% | 23 | 23 | 29 | 53 | 300 | -933 |
| 10% with reserve | 20 | 20 | 32 | 56 | 213 | -1,196 |
| Mutable rate and both limits | 26 | 24 | 26 | 52 | 376 | -163 |

Fully evolving sharing survived in two fewer worlds than independent cells. In the 26 pairs where both prey populations survived, it had 376 more descendants in total. In the pairs where only one survived, it had 163 fewer. The net difference was only 213 descendants across 128 pairs.

## What did a bond do during a hunt?

We replayed one movement on a copy of the world with the same cell positions, velocities, movement decisions, hunter grips and collisions, disabling all bond forces. This copy never feeds back into the simulation. We compared whether the **entire** target cell fit inside the mouth. This measures the immediate effect of spring forces, including any effects through neighbouring collisions. It cannot tell us where that cell would have been if its ancestors had never bonded.

In the adhesion-only worlds, spring forces **prevented 13,482 fits** but **enabled 20,696 fits**. The latter was more frequent under every rule that allowed bonds. A tether can help a cell get away or draw it back into danger.

| Rule | Contacts | Captures | Escapes | Depleted | Ruptures¹ | Fits prevented | Extra fits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent cells | 842,418 | 131,880 | 710,361 | 177 | 0 | 0 | 0 |
| Adhesion alone | 607,299 | 103,534 | 503,612 | 153 | 1,044 | 13,482 | 20,696 |
| Passive 10% | 615,041 | 101,922 | 512,989 | 130 | 1,071 | 13,817 | 21,410 |
| 10% with reserve | 559,524 | 94,284 | 465,094 | 146 | 1,066 | 11,052 | 16,399 |
| Mutable rate and both limits | 564,129 | 92,559 | 471,459 | 111 | 980 | 11,879 | 17,847 |
| Rare adhesion | 735,296 | 125,753 | 609,373 | 170 | 1,455 | 13,206 | 19,303 |

Contacts count resolved attempts, including repeated attempts against the same prey. A cell either escapes the opening, fits and is consumed, or fits but has already depleted its energy. A geometric fit alone does not guarantee a meal. Totals depend on how long both populations survive and how many hunters and prey are present.

¹ Ruptures count broken attachments incident to a target during that movement. A link between two simultaneous targets can count at both ends. Some links could have broken through ordinary movement alone. Links lost when a hunter eats a cell are recorded separately by the world's death handling.

### Watch both outcomes in seed 42

In the [replay](../README.md#watch-a-predator-hunt), inspect the right panel.

- At tick **1,011**, spring forces drew cell #207 fully inside hunter #0's mouth. The hunter gained 2.43 energy.
- At tick **1,423**, spring forces kept cell #336 just outside hunter #0's mouth. Without them the disk would have fit.
- At tick **1,961**, hunter #0 fed and produced hunter #4. The child belongs to the same family with its own inherited hunting traits.

In the independent world of this seed, the last prey died at tick 8,490 and the last hunter starved at 9,014. With adhesion alone, 64 cells and 25 predators were still alive at tick 20,000. This example illustrates a possible outcome. The matched results above include all the opposite outcomes too.

## Did the hunters themselves evolve?

**Predators paid for survival, reproduced and passed on mutable traits.** Hunters entered 691 of 768 worlds. In the other 77 worlds the prey had already disappeared. At least one hunter reproduced in 460 worlds, with 46,713 offspring overall and a maximum depth of 20 generations. Only 61 worlds still contained both populations at tick 20,000.

| Rule | Introduced | Fed | Reproduced | Total births | Max depth | Hunters alive | Both alive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent cells | 119 | 115 | 86 | 8,742 | 16 | 19 | 18 |
| Adhesion alone | 116 | 111 | 78 | 7,430 | 18 | 8 | 8 |
| Passive 10% | 114 | 109 | 74 | 7,792 | 20 | 8 | 8 |
| 10% with reserve | 113 | 105 | 76 | 7,136 | 16 | 5 | 5 |
| Mutable rate and both limits | 110 | 104 | 65 | 6,913 | 16 | 8 | 8 |
| Rare adhesion | 119 | 116 | 81 | 8,700 | 19 | 14 | 14 |

Introduced, fed and reproduced count worlds where at least one hunter reached that milestone. Total births and the deepest generation refer to hunters. The last two columns count worlds at the final census. In one independent world the last prey had died and hunters still had reserves at the deadline.

Across the 61 worlds where both populations survived, the mean hunter turn limit rose from 0.79 to 1.00 radians per tick. Mean speed moved from 0.50 to 0.49 and grip from 2.00 to 1.99. These are averages of world means comparing the original four hunters with the final population in each of those same worlds. Restricting to coexisting populations and allowing several traits to change together makes this descriptive. Establishing an advantage for turning faster would require a controlled comparison.

## Did initially adhesive families spread?

In the rare test, six founders started with adhesion and 54 started without it. Those six families accounted for **450 of 5,476** descendants (8.2%) and had living descendants in just four worlds. In independent controls the same six labels accounted for **615 of 5,272** descendants (11.7%) and persisted in seven worlds. The rare-start population as a whole averaged +1.59 [−11.06, +14.48] descendants relative to independent cells.

| Rule | Marked descendants | All descendants | Marked share | Adjusted family gap |
| --- | ---: | ---: | ---: | ---: |
| Adhesion alone | 2,388 | 4,728 | 50.5% | −0.27 [−0.81, +0.25] |
| Passive 10% | 1,465 | 4,639 | 31.6% | −0.73 [−1.25, −0.24] |
| 10% with reserve | 1,577 | 4,289 | 36.8% | −0.58 [−1.09, −0.08] |
| Mutable rate and both limits | 1,806 | 5,485 | 32.9% | −0.77 [−1.28, −0.26] |
| Rare adhesion | 450 | 5,476 | 8.2% | −0.27 [−1.26, +0.63] |

Marked means initially adhesive. For each seed we calculate the difference between living descendants per marked founder and per other founder. We subtract that difference for the same labels in the independent control. The resulting rare-family gap, **−0.27 [−1.26, +0.63]**, gives no clear evidence of spread from a rare start. Adhesion strength can mutate. A founder's descendants can be solitary or attached regardless of their ancestor's starting label. The comparison between sharing rules also concerns separate populations, so it cannot establish which rule would invade another in direct competition.

## What the predator can evolve

Each hunter is a mobile circular mouth. The **pursuit rule** is fixed. It searches when no cells are in range and turns towards the nearest cell it can detect. The **traits** controlling that pursuit vary across hunters, pass to their offspring, and mutate at division. The model supplies neither an evolved hunting instinct nor a second neural network. Bob still has the [four-unit controller](../genesis/brain.py), heritable starting weights and lifetime learning from foraging. He has no new predator sensor.

| Inherited hunter trait | Starting range | Mutation SD | Allowed range |
| --- | ---: | ---: | ---: |
| Speed, distance per tick | 0.40–0.60 | 0.035 | 0.15–0.85 |
| Turn limit, radians per tick | 0.50–1.10 | 0.08 | 0.15–1.80 |
| Maximum grip force | 1.50–2.50 | 0.15 | 0.50–3.50 |

Starting traits use independent uniform draws. A newborn inherits the parent's traits plus independent Gaussian changes clipped to the allowed ranges. The parent keeps its own traits. A separate random stream draws the initial positions, headings, traits, search turns and mutations. Hunters can overlap. They interact through competition for prey and do not eat each other.

### One tick of a hunt

1. The [hunters](../genesis/predators.py) pay 0.018 energy each. A digesting hunter stays put. An active hunter detects the closest centre within 1.9 units, turns within its limit and advances at most its speed or the distance to that centre. Without a detection it roams, turning by up to 0.4 radians subject to its own limit. Travel costs 0.045 times distance squared. Turning costs 0.003 times angle squared.
2. A mouth has radius 0.56. Bob has radius 0.30. If the selected prey and mouth overlap after the hunter moves, the mouth can grip it. The nearest mouth wins competing grips on one cell, with hunter ID breaking exact ties. Each hunter makes at most one attempt per tick. Detection and contact counts can include repeated attempts.
3. Grip applies a force towards the mouth equal to five times the displacement minus three times the prey's velocity, capped in magnitude by the hunter's force limit. It costs 0.006 times actual force squared. The [ordinary solver](../genesis/physics.py) integrates the force together with the cell's own movement, collisions and springs across periodic boundaries. A centre within 0.26 units of the mouth centre after movement puts the whole disk inside. The fit test has no input for adhesion, family, group size or sharing.
4. Ordinary foraging, costs and energy exchange finish before consumption. A fitting cell with positive energy is eaten before it can divide. A depleted cell provides nothing. Each successful hunter receives 40% of the victim's remaining energy. The rest leaves the system. A successful meal starts 95 ticks of digestion, during which the hunter still pays the resting cost.
5. A hunter dies at zero or less. At 12 energy or more it splits its energy equally with one child. Both share the remaining digestion time. If all prey disappear, the remaining hunters consume their reserves at rest until starvation or the time limit. If all hunters disappear first, surviving cells continue. No one respawns.

### Matched experiment

A **seed** recreates starting conditions. A **world** is one isolated run of one rule set under that seed. We used seeds 0–127 and six conditions, giving 768 worlds. Every world starts with 60 prey in a 48 × 48 periodic square with 16 food patches, [rotating shortages](CYCLING-FOOD.md) and the [Phase 2E](REPRODUCTION.md) 2.5× bond extension limit wherever bonds are possible.

Four hunters with six energy each enter once at tick 1,001 if any prey remain. The experiment matches starting hunters across each seed's populations. Subsequent encounters, reproduction and extinctions change the pressure each population experiences. [Shells](HARD-FOOD.md) and [pulses](SHIELDING.md) stay off to isolate predation. The five standard Phase 2E populations provide the [matched control without predators](reproduction.csv). No corresponding rare-adhesion control was run in Phase 2E.

- Independent cells collide but cannot bond. Their adhesion labels are neutral.
- Adhesion alone allows bonds without transfer. In all five standard conditions, half the founders start at strength 0.8 and the rest at zero. Strength can mutate.
- Three rules allow transfer over bonds. The first uses passive 10% sharing. The second keeps the 10% rate and evolves a donor reserve. The third evolves the rate, reserve and recipient threshold.
- Rare adhesion starts with six adhesive founders and 54 at zero, with sharing off. We track the same six families in the independent condition.

We used eight pilot seeds outside the study (135, 201, 255, 333, 618, 707, 800 and 901) to check that hunters could feed and reproduce without routinely exhausting all prey immediately. The initial pull allowed cells to pass through too easily. A damped grip with a larger detection range then led to frequent prey collapse. We reduced hunting range and energy yield, adjusted the opening and allowed prey to establish for 1,000 ticks. We fixed the settings before running the 128 study seeds. This experiment tests one predator design and one set of environmental parameters.

### How to reproduce the comparison

After [installation](../README.md#run-the-first-experiment), summarise the stored results, regenerate them or [watch seed 42](../README.md#watch-a-predator-hunt).

```sh
python -m genesis.predation --summarize experiments/predation.csv --baseline experiments/reproduction.csv
python -m genesis.predation --seeds 128 --workers 4 --csv runs/predation.csv --baseline experiments/reproduction.csv
python -m genesis --seed 42 --ticks 2000 --cycling-food --colony-bonds --predators --compare --replay runs/hunters.html
```

The [CSV](predation.csv) contains 9,984 observations at 13 checkpoints. Filter by `checkpoint`. The `tick` column stops when both populations are extinct. An empty population stays at zero. `prey_extinction` is the first empty prey tick, or zero if still alive. `last_predator` is the latest tick ending with a living hunter. `predator_depth` records the deepest generation reached, including extinct families. Means of hunter traits are blank if none are alive. `spent` and `assimilated` are cumulative, as are births, deaths, contacts, captures and splits.

We compute differences within each seed, including extinction outcomes. The 95% intervals resample entire seed pairs 10,000 times with bootstrap seed 2026. The reported intervals are exploratory and unadjusted for multiple comparisons. Measurements from different ticks of one world are dependent. A change in the gap subtracts the corresponding difference without predators from the observed difference with them.

The batch used Python 3.12.16 and NumPy 2.3.5 with local compiled acceleration for motion, disk collisions and diffusion. The repository commands use NumPy. We compared every recorded field at all 13 checkpoints for all six seed 42 populations against the NumPy implementation. We checked pre-introduction censuses against Phase 2E, checked the predator energy balance, and independently recalculated paired estimates and intervals from the CSV.
