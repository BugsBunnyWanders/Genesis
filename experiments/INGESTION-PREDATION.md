# Phase 3D · Does physical ingestion favour multicellularity?

**Adhesion gave prey a large survival advantage against wide physical mouths.** At radius 0.75, prey survived in 85 of 128 worlds with adhesion and 23 without. At the standard radius of 0.56, the primary comparison showed no clear advantage. At 0.45, independent cells did better.

The wide-mouth result establishes a benefit to a population that can form bonds under these conditions. Initially adhesive families did poorly relative to other founders. Some colonies reproduced repeatedly, but no repeating branch was still active at tick 20,000 in either wide physical treatment. Stable multicellular lineages remain unproven.

[Checkpoint data](ingestion-predation.csv) · [Experiment code](../genesis/ingestion_predation.py) · [Mouth mechanics](../genesis/predators.py) · [Phase 3C](CONTROLLER-PREDATION.md)

![Paired differences in living descendants at each radius for the original and physical mouths, including the change in the gap](ingestion-predation.svg)

## What changed in the world?

The original mouth follows the nearest sensed cell, applies a finite pull and checks whether the target disk fits completely after movement. On a successful fit it can eat the target even if a neighbouring cell straddles the opening or an intact bond runs through the rim. This remains the default.

Physical ingestion adds a closing step after the same pull and movement. All geometry wraps across world edges.

1. The target must still fit. Any disk crossing the rim stalls the mouth, including a cell unrelated to the target. Exact tangency is allowed.
2. If the rim is clear of disks, intact spring segments crossing it resist closure. For each, the additional force needed is stiffness times the remaining distance to the bond's extension limit, floored at zero. All crossings share the hunter's existing force limit. Enough force severs the crossing bonds together. Otherwise the mouth stalls. This is a simplified force model.
3. Closing costs 0.006 times the square of the applied closing force, using the existing grip cost coefficient. A stall uses the full force limit and costs one tick to reopen. A clear opening with no resistance has no additional cost.
4. A closed mouth takes every fully enclosed cell with positive energy at feeding time. It assimilates 40% of their total energy and digests for the same 95 ticks per meal. Overlapping claims resolve in hunter ID order, with each cell claimed at most once.

No calculation looks up the target's family, colony size or a survival bonus. A cell has radius 0.30, so a mouth of radius 0.75 has room for two touching cells. The other two radii cannot fit two non-overlapping disks. A larger mouth also covers more potential obstructions. Both mouth rules use the same radius within each comparison, including when acquiring a grip.

## Population performance

The main test begins with 30 of 60 founders at adhesion strength 0.8, with the rest at zero. The independent population carries the same mutable trait but cannot form bonds. The first two numerical columns below show mean living descendants at tick 20,000 under physical ingestion. The gap subtracts independent cells from the adhesion treatment. The change in gap subtracts the original gap from the physical one **within each seed**.

| Radius | Independent | Adhesion | Physical gap | Original gap | Change in gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.45 | 122.84 | 101.24 | −21.59 [−30.52, −13.17] | −23.38 [−32.56, −14.62] | +1.78 [−3.05, +6.57] |
| 0.56 | 93.82 | 96.47 | +2.65 [−8.62, +14.01] | +4.37 [−8.47, +17.14] | −1.72 [−15.35, +12.02] |
| 0.75 | 22.39 | 79.54 | +57.15 [+42.83, +71.10] | −1.54 [−13.27, +10.60] | +58.69 [+44.88, +71.94] |

The next table counts worlds out of 128 under physical ingestion. Survival differences use percentage points. More, fewer and tied compare descendant counts within each seed. The last column is the mean gap across ticks 16,001–20,000, calculated from cumulative counts.

| Radius | Independent alive | Adhesion alive | Survival gap (pp) | More / fewer / tied | Last 4,000 ticks |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.45 | 124 | 105 | −14.8 [−21.9, −8.6] | 46 / 73 / 9 | −22.09 [−30.96, −13.82] |
| 0.56 | 105 | 100 | −3.9 [−12.5, +4.7] | 62 / 57 / 9 | −0.21 [−11.12, +10.64] |
| 0.75 | 23 | 85 | +48.4 [+36.7, +59.4] | 77 / 19 / 32 | +55.38 [+41.47, +69.08] |

**Standard mouths.** The closing rule helped both types of prey. Mean descendants increased by 45.45 for independent cells and 43.73 with adhesion. Their relative performance barely changed. A neighbouring disk can shield an independent cell too.

**Narrow mouths.** Prey without bonds survived in 124 of 128 physical worlds. No hunters remained alongside living prey in either population at the end. The cost of enabling adhesion was already apparent under the original narrow rule.

**Wide mouths.** With the original rule the two populations averaged 19.97 descendants with adhesion and 21.51 without. Physical ingestion increased these means by 59.57 [48.35, 70.45] and 0.88 [−5.28, 7.17] respectively. The relative benefit of +58.69 [44.88, 71.94] isolates the effect of changing the feeding rule at this radius.

The advantage took time to appear. Before hunters entered, the adhesion population trailed by 18.24 descendants. It still trailed by 11.59 at tick 4,000 and led by 13.24 at tick 6,000. By tick 20,000, the surviving populations averaged 119.78 descendants with adhesion and 124.61 without it. **The difference across all worlds came from how often prey avoided extinction.** Hunters and prey still coexisted in only 11 and 1 worlds respectively. Restricting the comparison to the 116 seed pairs in which both prey populations reached hunter introduction gave +65.63 [51.09, 79.58]. This secondary check conditions on early survival.

### What happened during attacks?

Among wide physical mouths, cell bodies obstructed 169,744 attempts in the adhesion treatment and tethers stopped another 8,879. Together they blocked **72.0% of 248,192 attempts where the target fit**, versus **25.3% of 120,195** for independent cells. In adhesion worlds, closing jaws also severed 5,403 bonds and swallowed multiple prey in 1,887 meals. These are pooled encounter counts. A hunter can retry the same prey, and a cell that blocks a mouth need not be bonded to the target. The experiment cannot separate the contributions of obstruction, cutting, reopening and multiple prey per meal.

To see both outcomes, run the following [replays](../genesis/replay.html) on the archive platform. Seed 0 opens at tick 1,021, when an unbonded neighbour blocks a meal. Seed 6 opens at tick 1,048, when a tether holds. Choose **Next group meal** to see cells 260 and 271 swallowed at tick 1,423. They were bonded at the preceding tick. Later events in paired replays can involve different cells as the worlds diverge.

```sh
python -m genesis --seed 0 --ticks 2000 --predators --cycling-food --colony-bonds --signalling --motion-sensing --full-learning --compare-ingestion --replay runs/ingestion.html
python -m genesis --seed 6 --ticks 2000 --predators --cycling-food --colony-bonds --signalling --motion-sensing --full-learning --compare-ingestion --mouth-radius 0.75 --replay runs/wide.html
```

## Can initially rare adhesion spread?

The rare treatment starts with only 3 of 60 founders at strength 0.8. The rest start at zero and can evolve adhesion. The independent control cannot form bonds, so the same neutral control can be used for both founder mixes.

| Radius | Independent | Adhesion | Physical gap | Original gap | Change in gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.45 | 122.84 | 111.36 | −11.48 [−18.09, −5.34] | −11.66 [−18.68, −5.05] | +0.19 [−4.75, +4.95] |
| 0.56 | 93.82 | 110.03 | +16.21 [+5.21, +26.77] | +8.23 [−4.40, +20.83] | +7.98 [−5.62, +22.25] |
| 0.75 | 22.39 | 80.63 | +58.24 [+46.04, +70.45] | −2.09 [−11.70, +7.61] | +60.34 [+47.69, +72.72] |

| Radius | Independent alive | Adhesion alive | Survival gap (pp) | More / fewer / tied | Last 4,000 ticks |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.45 | 124 | 118 | −4.7 [−9.4, −0.8] | 47 / 73 / 8 | −11.60 [−18.12, −5.67] |
| 0.56 | 105 | 115 | +7.8 [+0.0, +15.6] | 66 / 55 / 7 | +14.54 [+3.70, +24.97] |
| 0.75 | 23 | 87 | +50.0 [+39.8, +60.2] | 76 / 14 / 38 | +57.29 [+45.12, +69.22] |

With wide mouths the population advantage appeared again. At the standard radius this starting mix also beat independent cells, but the change relative to the original rule was uncertain. The two mixes share seeds and controls, so they are not independent replications.

### Founder ancestry and current behaviour

We marked the same 30 or 3 founder IDs in each independent control. For each world we divided living descendants of the marked founders by their starting number and did the same for the other founders. The **adjusted family gap** subtracts the unmarked rate from the marked rate, then subtracts that same difference in the independent control. Extinct families contribute zero. Presence means at least one living descendant from the marked set. Strength averages the mean trait across surviving worlds. The bonded fraction pools living cells at tick 20,000.

| Radius | Marked founders | Present at 1,000 | Present at 20,000 | Independent at 20,000 | Adjusted family gap | Strength | Bonded cells |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.45 | 30 | 62 | 26 | 76 | −2.17 [−2.92, −1.41] | 0.408 | 37.6% |
| 0.45 | 3 | 13 | 4 | 7 | −0.88 [−2.60, +0.68] | 0.414 | 38.7% |
| 0.56 | 30 | 62 | 26 | 60 | −1.91 [−2.61, −1.17] | 0.433 | 40.5% |
| 0.56 | 3 | 13 | 2 | 4 | −0.78 [−2.05, +0.32] | 0.412 | 38.5% |
| 0.75 | 30 | 62 | 26 | 13 | −1.17 [−1.75, −0.58] | 0.546 | 54.0% |
| 0.75 | 3 | 13 | 3 | 1 | −0.66 [−1.78, +0.47] | 0.520 | 50.1% |

In the rare treatment, just 13 of 128 worlds still had descendants of the three marked founders immediately before hunters arrived. The experiment has little power to test invasion by these families during predation. Under wide physical ingestion only 3 worlds still had their descendants at the end. These families accounted for 267 of 10,321 surviving descendants (2.6%), even though 50.1% of the living cells were bonded. Many cells from initially unmarked families had acquired adhesion. Heritable strength can also change through mutation alone.

Among the 20 seed pairs with surviving prey under **both** wide mouth rules in the 30-founder treatment, the mean current adhesion strength was 0.078 higher [0.021, 0.147] with the physical mouth. The fraction bonded was 11.0 percentage points higher [3.9, 19.1]. This is suggestive of a shift toward attachment, but the comparison selects a small subset of survivors. It cannot establish that initially adhesive founders spread or that colonies became the unit of selection.

## Did colonies keep reproducing?

A [successful split](REPRODUCTION.md) leaves at least two distinct bonded daughters that both persist for 100 ticks and grow beyond their starting size within that window. A repeat requires a successful daughter to split successfully on the same branch. A live repeat still has an active colony descended through at least two consecutive successes at the final checkpoint.

Splits count events. The remaining columns count worlds except for the longest chain, which counts successful generations. The original repeat column uses the same radius with the old rule. The final column requires 400 ticks of follow-up for each success under physical ingestion.

| Radius | Strong founders | Splits | Worlds with splits | Repeat | Original repeat | Longest chain | Live repeat | 400-tick repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.45 | 30 | 311 | 85 | 12 | 13 | 2 | 0 | 1 |
| 0.45 | 3 | 250 | 91 | 13 | 11 | 2 | 2 | 4 |
| 0.56 | 30 | 313 | 75 | 8 | 17 | 2 | 1 | 4 |
| 0.56 | 3 | 239 | 87 | 8 | 5 | 2 | 1 | 0 |
| 0.75 | 30 | 375 | 78 | 10 | 9 | 3 | 0 | 4 |
| 0.75 | 3 | 291 | 81 | 14 | 1 | 3 | 0 | 2 |

With wide physical mouths, the longest chain reached three generations in seed 88 with 30 strong founders and in seeds 20 and 108 with three. The rare treatment produced repeats in 14 worlds versus 1 under the original wide rule, a difference of 10.2 percentage points [4.7, 16.4]. With 30 strong founders, repeats occurred in 10 versus 9 worlds, a difference of 0.8 points [−4.7, 6.2]. Longer survival also gives colonies more time to split. Neither wide physical treatment retained an active repeated branch at the end.

## Design, checks and reproduction

- The 2,304 worlds cover 128 seeds (0–127), three radii, two feeding rules and three prey populations. The standard radius and 30-founder treatment at tick 20,000 are the primary comparison. The remaining contrasts are exploratory. The intervals are pointwise, without an adjustment for multiple comparisons. These seeds overlap the original 3C study.
- All worlds use the [3C signalling configuration](CONTROLLER-PREDATION.md) with four recurrent units, full lifetime learning, motion sensing, local signalling, 16 cycling food patches and 2.5× bond tolerance. Energy sharing, injury, hard shells and hazard pulses are off. Four hunters enter once at tick 1,001 if prey remain. No additional controller or reward changes were made.
- Each seed receives equal weight. Descendants exclude founders. Extinct populations contribute zero at later checkpoints. The same worlds are measured repeatedly. Intervals use 10,000 paired percentile bootstrap resamples with random seed 2026. Differences use unrounded inputs.
- All 29,952 rows passed population, energy, contact and bond checks. All 6,912 pre-hunt rows matched within each seed and prey treatment across mouth settings. All 1,664 standard original-mouth adhesion records matched the archived `plastic_signalling` arm across 92 numeric fields. A separate matrix resampling calculation reproduced all 1,548 reported mean differences and intervals. Repeating seed 0 reproduced every field for all 18 worlds at all 13 checkpoints.
- The archive used Python 3.12.16 and NumPy 2.3.5 on Apple silicon. Different platforms can diverge numerically. All 209 tests passed on macOS and Linux.

```sh
python -m unittest discover -s tests
python -m genesis.ingestion_predation --summarize experiments/ingestion-predation.csv
python -m genesis.ingestion_predation --seeds 128 --workers 4 --csv runs/ingestion-predation.csv
```

The runner reports matched population and family comparisons, colony outcomes and event totals. For the additional survival checks, pair the rows by seed. Use `introduced > 0` in both physical populations for the hunter-exposure check. For the surviving-pair check, require `population > 0` under both mouth rules and compare `mean_strength` and `bonded / population`. The denominator for blocked closures is `contacts - escapes`. The numerator is `disk_blocks + bond_blocks`. The total number of cells eaten is `captures + extra_cells`.
