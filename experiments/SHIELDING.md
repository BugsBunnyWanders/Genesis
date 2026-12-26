# Phase 2F-B · Can cells shield one another?

**Yes. Bonding increased shelter, but we found no clear reproductive advantage over independent cells.** In 128 matched seeds, adhesion alone blocked 19.90% of the incoming dose compared with 11.98% for independent cells. At tick 20,000, populations with adhesion alone averaged 67.71 living descendants and independent populations averaged 69.56. The paired difference was −1.85 with a 95% interval of [−11.27, +7.73]. Both a cost and a benefit remain plausible.

**No sharing rule clearly improved on adhesion alone.** Passive 10% sharing was particularly costly. It rescued cells on 297 occasions during pulse ticks, yet averaged 15.88 fewer descendants than adhesion alone and 17.73 fewer than independent cells.

![Paired differences in living descendants compared with independent cells at tick 20,000](shielding.svg)

[Watch a pulse](../README.md#watch-a-hazard-pulse) · [All observations](shielding.csv) · [Analysis code](../genesis/shielding.py) · [Project plan](../PLAN.md)

## How much did shadows help?

Bob can block a pulse for Bob Jr. even after their bond breaks. A passing stranger can do the same. What matters is whether Bob is close enough and in the path of the pulse. In the [seed 42 replay](../README.md#watch-a-hazard-pulse), jump to tick 400. The ringed cell in the adhesion panel loses only **0.46** energy while a fully exposed neighbour loses **2.00**.

We ran two additional controls per seed in which each cell takes the full hit, regardless of position. These isolate what shadows change under the same pulse schedule. The first two rows compare adhesion alone with independent cells under each exposure rule. The last two switch on shadows for each population separately. Survival differences are in percentage points.

| Comparison | Mean difference | Survival gap (pp) | More / fewer / tied |
| --- | ---: | ---: | ---: |
| Adhesion alone vs independent cells | −1.85 [−11.27, +7.73] | −2.34 [−11.72, +7.03] | 55 / 53 / 20 |
| Uniform adhesion vs uniform independent | −11.31 [−20.75, −2.01] | −11.72 [−21.09, −2.34] | 44 / 62 / 22 |
| Independent cells vs uniform independent | −2.09 [−9.86, +5.80] | −3.12 [−10.16, +3.91] | 61 / 41 / 26 |
| Adhesion alone vs uniform adhesion | +7.38 [+0.38, +14.55] | +6.25 [−0.78, +13.28] | 63 / 31 / 34 |

With uniform exposure, adhesion trailed independent cells by 11.31 descendants. Shadows narrowed the observed gap to 1.85. The paired change in that gap was **+9.46 [−0.87, +19.82]**. This suggests shelter could offset some of the cost of bonding. The interval includes zero, so we cannot establish that shadows reliably help adhesion more than they help independent cells.

### Where the protection came from

Each exposure counts one cell present during one pulse. **Any cover** is the share of exposures with some shelter. **Dose blocked** is the fraction of the total possible dose stopped by all neighbours. **By own group** is the fraction of this blocked energy attributable to the cell's own connected group after accounting for other blockers. These totals give more weight to worlds with more exposures.

| Rule | Exposures | Any cover | Dose blocked | By own group | Spared | Rescues | Deaths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent cells | 1,195,893 | 30.35% | 11.98% | 0.00% | 9,679 | 0 | 108,283 |
| Adhesion alone | 1,123,697 | 42.06% | 19.90% | 55.32% | 13,970 | 0 | 85,439 |
| Passive 10% | 876,012 | 42.60% | 20.18% | 57.04% | 9,141 | 297 | 60,316 |
| 10% with reserve | 992,245 | 42.97% | 20.43% | 57.72% | 9,440 | 130 | 67,683 |
| Mutable rate and both limits | 1,020,613 | 42.16% | 19.95% | 55.61% | 10,267 | 167 | 71,597 |

**Spared** counts occasions when cover kept a cell above zero before sharing, given its position and energy at that instant. **Rescues** count transfers that brought a depleted cell above zero on a pulse tick. **Deaths** count all deaths on pulse ticks after transfers. A cell can appear in many exposures. A rescue may be short-lived, and neither a rescue nor a death on a pulse tick can automatically be attributed to the hazard.

## Which populations lasted?

Each row represents 128 worlds. Survived counts worlds still alive at tick 20,000. The next two columns show mean living descendants with pulses and in the corresponding [Phase 2E control](REPRODUCTION.md) without pulses. The last three rows are additional tests.

| Rule | Survived | With pulses | No pulses | Reproduced | Repeated | Longest chain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent cells | 92 | 69.56 | 109.33 | 0 | 0 | 0 |
| Adhesion alone | 89 | 67.71 | 99.06 | 73 | 14 | 3 |
| Passive 10% | 73 | 51.84 | 90.35 | 55 | 9 | 3 |
| 10% with reserve | 79 | 60.42 | 98.55 | 59 | 5 | 2 |
| Mutable rate and both limits | 80 | 62.68 | 92.68 | 65 | 7 | 2 |
| Rare adhesion | 89 | 70.26 | — | 72 | 14 | 3 |
| Uniform independent | 96 | 71.65 | — | 0 | 0 | 0 |
| Uniform adhesion | 81 | 60.34 | — | 65 | 16 | 3 |

**Reproduced** counts worlds with a successful colony split under the [100-tick test](REPRODUCTION.md#2e-b--distinguish-breakage-from-reproduction). At least two connected fragments must grow beyond their initial size and stay distinct. **Repeated** counts worlds with at least two consecutive successes on one branch. Longest chain is the maximum depth reached across all seeds. Adhesion alone produced 365 qualifying splits across 73 worlds. Fourteen worlds had a repeat. A successful split does not guarantee long-term survival.

### Independent cells and adhesion alone as separate benchmarks

Each difference subtracts the named benchmark within the same seed. Positive numbers favour the row. More, fewer and tied count seeds by final living descendants. The last 4,000 ticks check whether the endpoint represents the late population. The final column measures how the descendant gap changed from the same pair of rules without pulses. Values in brackets are paired 95% bootstrap intervals.

| Rule vs independent cells | Mean difference | More / fewer / tied | Last 4,000 ticks | Change in gap vs no pulses |
| --- | ---: | ---: | ---: | ---: |
| Adhesion alone | −1.85 [−11.27, +7.73] | 55 / 53 / 20 | −2.46 [−12.05, +7.29] | +8.41 [−5.83, +22.82] |
| Passive 10% | −17.73 [−27.38, −7.46] | 34 / 71 / 23 | −18.33 [−28.16, −7.85] | +1.25 [−12.62, +15.53] |
| 10% with reserve | −9.14 [−19.28, +1.21] | 46 / 59 / 23 | −10.24 [−20.40, +0.02] | +1.64 [−11.88, +15.20] |
| Mutable rate and both limits | −6.88 [−16.57, +2.57] | 49 / 54 / 25 | −8.02 [−17.78, +1.46] | +9.77 [−4.78, +24.34] |

| Rule vs adhesion alone | Mean difference | More / fewer / tied | Last 4,000 ticks | Change in gap vs no pulses |
| --- | ---: | ---: | ---: | ---: |
| Passive 10% | −15.88 [−25.63, −5.96] | 43 / 60 / 25 | −15.87 [−25.76, −5.69] | −7.16 [−20.92, +6.81] |
| 10% with reserve | −7.29 [−17.65, +2.94] | 50 / 54 / 24 | −7.78 [−18.02, +2.47] | −6.77 [−20.24, +7.19] |
| Mutable rate and both limits | −5.03 [−14.80, +4.43] | 51 / 50 / 27 | −5.56 [−15.57, +4.12] | +1.35 [−13.04, +15.66] |

The passive 10% deficit persisted through the final 4,000 ticks. Its endpoint intervals stay below zero even with a Bonferroni adjustment across the seven main endpoint comparisons, at [−31.31, −3.77] against independence and [−28.91, −2.90] against adhesion alone. This sensitivity check uses the same bootstrap draws with tail probabilities of 0.025 divided by seven. All intervals in the tables are unadjusted.

### What role did extinction play?

The first four columns count matched seeds. The last two split the **total** difference in living descendants against independent cells into seeds where both populations survived and seeds where only one did. They add to the overall difference before dividing by 128. This is descriptive because survival itself can change with the treatment.

| Rule | Both alive | Rule only | Independent only | Both extinct | Difference if both alive | Difference if only one alive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Adhesion alone | 72 | 17 | 20 | 19 | 49 | -286 |
| Passive 10% | 60 | 13 | 32 | 23 | -381 | -1,888 |
| 10% with reserve | 63 | 16 | 29 | 20 | 41 | -1,211 |
| Mutable rate and both limits | 67 | 13 | 25 | 23 | 126 | -1,007 |

Passive sharing's deficit was 2,269 descendants across the 128 pairs. Seeds with a single surviving population accounted for 1,888 of them (83.2%). Where both survived, passive sharing also finished behind in aggregate. These comparisons do not isolate the cause of extinction.

## Did initially adhesive families spread?

The six adhesive founders in the rare-adhesion test started at 10% of each population. Their descendants represented **746 of 8,993** living descendants (8.30%) at the end. The same six labels in the independent worlds accounted for **731 of 8,904** (8.21%). Only eight worlds in each condition retained descendants of any of those six founders.

Within each world, we calculate living descendants per initially adhesive founder minus living descendants per other founder. We subtract the same contrast for the neutral labels in the independent world. The rare families' adjusted difference was **+0.01 [−0.67, +0.72]** descendants per founder. The whole rare-adhesion population averaged 0.70 more descendants than independent cells [−7.09, +8.35]. Neither comparison establishes an advantage from a rare start.

With 30 initially adhesive founders and 30 at zero, the adjusted family difference for adhesion alone was **−0.53 [−1.02, −0.05]**. It was also negative under each sharing rule. These exploratory comparisons track ancestry. Adhesion can mutate in both directions, so ancestry alone does not measure how common the trait became. The populations also run in separate worlds. This experiment cannot establish which sharing rule would spread in direct competition.

## How exposure works

A pulse crosses the map at tick 251, then every 149 ticks. That gives a surviving population 133 pulses by tick 20,000. The period shifts the pulse timing relative to the 400-tick food cycle. One random direction applies to the whole world per pulse. A separate random stream matches directions across the eight worlds of a seed, even after their populations diverge.

Each cell would lose two energy units in the open. To find its actual dose, project the silhouettes of neighbours onto the cell's width, perpendicular to the pulse. Use the nearest image across the wrapped map. A neighbour casts a shadow up to three cell diameters downstream. Each overlapping shadow lets a quarter of the incident intensity through over the width it covers. We integrate over the intervals between shadow edges. All cells cast shadows simultaneously, including those that die in this step.

| Cover along the incoming direction | Energy lost |
| --- | ---: |
| Clear path | 2.000 |
| One neighbour covering half the width | 1.250 |
| One neighbour covering the full width | 0.500 |
| Two neighbours each covering the full width | 0.125 |

The [dose calculation](../genesis/hazards.py) uses positions and radius alone. Only after applying damage does the observer check whether blockers belonged to the same connected group. The observer credits that group with the extra protection beyond what other neighbours already supplied. This is a local calculation with positions held constant.

Movement, feeding and ordinary costs happen before the pulse. Transfers, death and division follow. This allows a donor to rescue a cell before death. The controller still learns from its own foraging. No one receives a hazard sensor or a reward for joining a group. The [four-unit controller](../genesis/brain.py) retains its fixed architecture. Its 47 starting parameters mutate at division. Learned output adjustments and memory start fresh in each newborn.

### Matched worlds

A **seed** is a number that recreates the starting map and founders. A **world** is one isolated simulation under one rule set. We used seeds 0–127 for each of eight conditions, giving 1,024 worlds. Each runs for up to 20,000 ticks or until extinction. These eight worlds never exchange cells or energy. Every world starts with 60 cells, the same 48 × 48 toroidal map, 16 renewable food patches, [rotating shortages](CYCLING-FOOD.md) and the [Phase 2E](REPRODUCTION.md) bond extension limit of 2.5× wherever bonds are allowed. Food is accessible without [hard shells](HARD-FOOD.md) to isolate this pressure. The pulse strength, timing and reach are one experimental setting. Other settings may produce different outcomes.

- **Independent cells** collide and can shelter each other. Adhesion is disabled, so the initial adhesion labels have no physical effect.
- **Adhesion alone** allows bonds but no transfers. In this and the other primary conditions, 30 founders start at strength 0.8 and 30 at zero. Mutation can change that strength. Adhesion-enabled worlds can contain solitary cells as well as groups.
- **Three sharing rules** add passive 10% transfer, 10% with an evolving donor reserve, or a mutable rate with both the reserve and recipient threshold evolving. Each world uses one rule.
- **Rare adhesion** starts with six adhesive founders and 54 at zero, without sharing. We track the same six families in the independent control.
- **Uniform exposure** repeats the independent and adhesion-only experiments with the same pulses and no attenuation. The five standard [hazard-free runs](reproduction.csv) from Phase 2E provide a separate reference.

The primary outcome is living descendants excluding original founders at tick 20,000. Survival means at least one cell remains. An extinct world contributes zero living descendants at every subsequent census. For the late average, we subtract cumulative descendant totals at tick 16,000 from those at tick 20,000 and divide by 4,000.

We take differences within seeds before averaging. The 95% intervals resample entire seeds with replacement 10,000 times using bootstrap seed 2026. The same seed matches the founders and starting map. Later random draws for the cells can differ. These exploratory intervals are unadjusted for multiple comparisons. The checkpoints follow the same worlds, so they are dependent observations.

### Reproduce the experiment

After [installation](../README.md#run-the-first-experiment), summarise the saved results, regenerate the batch or [watch a pulse](../README.md#watch-a-hazard-pulse).

```sh
python -m genesis.shielding --summarize experiments/shielding.csv --baseline experiments/reproduction.csv
python -m genesis.shielding --seeds 128 --workers 4 --csv runs/shielding.csv --baseline experiments/reproduction.csv
python -m genesis --seed 42 --ticks 1000 --cycling-food --colony-bonds --hazards --compare --replay runs/pulses.html
```

The [CSV](shielding.csv) records 13,312 observations from 1,024 worlds at 13 checkpoints. Filter on `checkpoint` for a census. The `tick` column stops at extinction. Pulse counts, exposure, damage, energy transfers and successful splits accumulate over time. Summing them across checkpoints would count events more than once. The `minority_descendants` and `adhesive_descendants` columns track the same six families or all initially adhesive families, respectively, regardless of later mutations.

The batch used Python 3.12.16 and NumPy 2.3.5, with local compiled acceleration for motion, collisions and diffusion. The repository commands use NumPy. We checked all recorded fields against NumPy across the eight populations and 13 checkpoints for seed 42. We also checked the matched pre-pulse counts against Phase 2E and independently recalculated the paired means and intervals from the archive.
