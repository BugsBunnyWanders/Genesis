# Phase 4 · Cell specialisation across 128 matched seeds

**Cells differentiated, but specialisation showed no clear fitness advantage in populations that could form bonds.** At tick 20,000, regulated populations averaged 80.07 living descendants per world and balanced populations averaged 79.54. The paired difference was **+0.53 [−12.64, +13.84]**. Inherited allocations gave a difference of **−1.82 [−15.73, +12.12]**. Both intervals allow a modest benefit or cost.

**Regulation improved survival for independent cells.** Prey remained alive in 44 of 128 regulated worlds and 23 of 128 balanced worlds. The difference was **+16.4 percentage points [4.7, 27.3]**. Most of that gap came from worlds where hunters and prey still coexisted at the end.

[Checkpoint data](specialisation.csv) · [Allocation rules and pilot](SPECIALISATION.md) · [Experiment runner](../genesis/specialisation.py) · [Phase 3D baseline](INGESTION-PREDATION.md)

![Differences in mean living descendants with and without adhesion and the change in the effect of specialisation](specialisation.svg)

## Design

We extended the [pilot](SPECIALISATION.md) to 128 seeds and 20,000 ticks. The default range is 0–127, so the full study includes the eight pilot seeds. All six conditions ran from initialisation on every seed, for 768 worlds in total. All used 60 founders, 16 cycling food patches, 2.5× bond tolerance, local signals, motion sensing, four recurrent units, full lifetime learning and wide physical mouths of radius 0.75. Hunters enter at tick 1,001 if prey remain. Injury, energy sharing, hard shells and hazard pulses are off.

The **balanced** control retains equal capacity for sensing, signalling, contraction, rigidity and storage. **Inherited** allocations can mutate at birth and remain fixed during life. **Regulated** allocations can also respond to the cell's previous recurrent state. Each mode ran once with adhesion enabled and once with bonds disabled per seed. The same total capacity is available to every cell. No cell receives a predefined role or a reward for having different capabilities.

The main outcome is living descendants at tick 20,000, excluding founders. All seeds receive equal weight. Extinct worlds contribute zero. Survival, stored energy and colony reproduction provide complementary evidence. Storage can shift division timing, so more cells need not mean more total energy. Among-survivor means describe a selected subset of worlds.

## Final populations

| Allocation | Bonds | Surviving worlds | Mean descendants | Mean among survivors | Mean prey energy | Prey and hunters alive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Balanced | Disabled | 23 | 22.39 | 124.61 | 131.58 | 1 |
| Inherited | Disabled | 22 | 16.94 | 98.55 | 95.70 | 4 |
| Regulated | Disabled | 44 | 33.23 | 96.66 | 176.11 | 20 |
| Balanced | Enabled | 85 | 79.54 | 119.78 | 472.15 | 11 |
| Inherited | Enabled | 84 | 77.72 | 118.43 | 458.51 | 10 |
| Regulated | Enabled | 88 | 80.07 | 116.47 | 436.46 | 15 |

In independent populations, 20 regulated worlds and one balanced world retained both hunters and prey. The other surviving populations numbered 24 and 22 respectively. Thus **19 of the 21 extra surviving worlds** in the aggregate comparison came from the coexistence category. Among surviving worlds the regulated populations were smaller. It remains possible that regulation extended survival for populations still at risk of extinction.

## Was there an advantage?

The following comparisons subtract the second mode from the first within each seed. Brackets show pointwise 95% bootstrap intervals. The survival column is in percentage points. The last column counts matched seeds by the direction of the difference in living descendants. Differences are calculated before rounding.

### With adhesion enabled

| Comparison | Descendants | Survival (pp) | Total prey energy | More / fewer / tied |
| --- | ---: | ---: | ---: | ---: |
| Inherited − balanced | −1.82 [−15.73, +12.12] | −0.8 [−11.7, +10.2] | −13.6 [−95.6, +68.4] | 50 / 60 / 18 |
| Regulated − balanced | +0.53 [−12.64, +13.84] | +2.3 [−7.8, +12.5] | −35.7 [−111.1, +40.2] | 60 / 48 / 20 |
| Regulated − inherited | +2.35 [−10.24, +15.02] | +3.1 [−7.0, +13.3] | −22.0 [−92.7, +48.4] | 62 / 46 / 20 |

There was no clear improvement in descendants, survival or total prey energy. The apparent disadvantage of regulated versus balanced cells in the eight-seed pilot was much smaller in the full experiment. At tick 6,000 across all 128 seeds their means were 69.37 and 66.73.

### With independent cells

| Comparison | Descendants | Survival (pp) | Total prey energy | More / fewer / tied |
| --- | ---: | ---: | ---: | ---: |
| Inherited − balanced | −5.45 [−15.75, +4.60] | −0.8 [−10.2, +8.6] | −35.9 [−95.5, +22.3] | 17 / 23 / 88 |
| Regulated − balanced | +10.84 [−2.41, +23.73] | +16.4 [+4.7, +27.3] | +44.5 [−29.5, +115.6] | 41 / 21 / 66 |
| Regulated − inherited | +16.29 [+6.35, +26.40] | +17.2 [+7.8, +26.6] | +80.4 [+26.0, +135.5] | 39 / 16 / 73 |

Compared with inherited allocations, regulation improved all three independent-cell outcomes. Compared with the equal-share control, the survival interval excluded zero, while the descendant and energy intervals included it. Removing the original eight pilot seeds left the regulated versus balanced survival gain at +15.0 points [3.3, 26.7].

### Does adhesion make specialisation more valuable?

For each seed we subtract the effect among independent cells from the effect with adhesion enabled. This tests whether specialisation offers an additional benefit when cells can form bonds. A positive value means the effect was larger with adhesion.

| Comparison | Descendants | Survival (pp) | Total prey energy | More / fewer / tied |
| --- | ---: | ---: | ---: | ---: |
| Inherited − balanced | +3.63 [−14.56, +22.06] | +0.0 [−14.8, +15.6] | +22.2 [−84.5, +130.6] | 59 / 58 / 11 |
| Regulated − balanced | −10.30 [−29.77, +9.14] | −14.1 [−30.5, +2.3] | −80.2 [−190.5, +28.5] | 51 / 67 / 10 |
| Regulated − inherited | −13.94 [−30.38, +2.02] | −14.1 [−28.1, −0.8] | −102.5 [−193.1, −14.3] | 59 / 60 / 9 |

The change in the descendant gap was uncertain for all three comparisons. Regulation's survival and energy gains over inherited allocation were greater among independent cells. We cannot infer a group benefit from the survival result alone.

Adhesion itself still helped under wide-mouth predation. The difference in living descendants between worlds with adhesion enabled and disabled was +57.15 [42.83, 71.10] with balanced allocations, +60.78 [48.40, 72.96] with inherited allocations and +46.84 [32.55, 60.65] with regulated allocations.

## Differentiation and repeated reproduction

| Allocation | Worlds with bonds | Within-colony variation | Successful splits | Worlds with success | Repeat | Longest chain | Live repeat | 400-tick repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Balanced | 85 | 0.00% | 375 | 78 | 10 | 3 | 0 | 4 |
| Inherited | 84 | 1.98% | 409 | 83 | 13 | 3 | 1 | 6 |
| Regulated | 88 | 9.98% | 426 | 88 | 20 | 2 | 1 | 2 |

Within-colony variation measures the average fraction of a bonded cell's capacity that would have to move to match the mean allocation of its own colony. Each world with a measurement contributes equally. The regulated mean was 9.98% versus 1.98% for inherited cells. Among the 63 seed pairs with active bonds in both modes, regulation increased this measure by **7.80 percentage points [7.03, 8.58]**. Allocation differences can arise from mutation and local state. Their presence does not demonstrate that the cells perform complementary tasks.

A [successful split](REPRODUCTION.md) leaves at least two distinct bonded daughters that grow and survive through 100 ticks of follow-up. Successful splits are event counts. Repeat, live repeat and 400-tick repeat count worlds that met the corresponding criteria. Longest chain measures consecutive successful generations on one branch.

- **Repeat reproduction** occurred in 20 regulated worlds versus 10 balanced worlds. The paired difference of +7.8 points [−0.8, +16.4] was uncertain. Regulated worlds averaged +0.40 [−0.34, +1.14] additional successful splits.
- **Persistence** was limited. One regulated world (seed 12) and one inherited world (seed 30) retained a branch with at least two consecutive successes at tick 20,000. No balanced world retained one. The longest regulated chain reached two successes.
- **Longer follow-up** required 400 ticks per successful split. Two regulated worlds qualified for a repeat versus four balanced and six inherited worlds. The shorter-window lead did not hold under this definition.

### Where did cells invest?

| Allocation | Bonds | Deviation | Sensitivity | Conductivity | Contractility | Rigidity | Storage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Balanced | Disabled | 0.00% | 20.0% | 20.0% | 20.0% | 20.0% | 20.0% |
| Balanced | Enabled | 0.00% | 20.0% | 20.0% | 20.0% | 20.0% | 20.0% |
| Inherited | Disabled | 23.84% | 24.2% | 18.1% | 19.7% | 22.2% | 15.8% |
| Inherited | Enabled | 21.38% | 24.0% | 18.6% | 19.3% | 19.6% | 18.5% |
| Regulated | Disabled | 44.04% | 31.7% | 19.7% | 20.8% | 16.6% | 11.2% |
| Regulated | Enabled | 38.42% | 29.1% | 20.6% | 17.3% | 19.0% | 13.9% |

These are final means over surviving worlds. Deviation compares each living cell with an equal 20% allocation to each function. Each function column gives the mean share devoted to that function. Regulated populations placed more capacity into sensitivity and less into storage on average. The study did not vary those functions separately, so the result cannot identify which change caused a survival difference.

## Sensitivity to timing and seed choice

| Comparison | Bonds | Mean over final 4,000 ticks | Tick 20,000 excluding pilot seeds |
| --- | ---: | ---: | ---: |
| Inherited − balanced | Enabled | +0.43 [−13.13, +14.24] | −2.73 [−17.00, +11.68] |
| Regulated − balanced | Enabled | +2.25 [−10.76, +15.25] | +0.79 [−12.26, +14.28] |
| Regulated − inherited | Enabled | +1.82 [−10.67, +14.30] | +3.52 [−9.85, +17.16] |
| Inherited − balanced | Disabled | −3.21 [−13.62, +6.91] | −5.21 [−16.13, +5.28] |
| Regulated − balanced | Disabled | +13.88 [+0.41, +26.98] | +8.74 [−4.78, +21.98] |
| Regulated − inherited | Disabled | +17.09 [+6.96, +27.41] | +13.95 [+3.69, +24.01] |

The final 4,000-tick measure uses the change in cumulative descendant counts between ticks 16,000 and 20,000 divided by 4,000. Extinct populations continue contributing zero. The last column uses only seeds 8–127. The bonded comparisons remained uncertain on both checks.

## Interpretation and verification

The experiment estimates what happens when a population has access to mutable or state-dependent allocations in this particular world. It does not directly test whether a rare specialist can invade a balanced population or whether specialised functions recur in daughter colonies. The most informative follow-up for division of labour would test whether disrupting the pattern of allocations within a colony hurts performance while preserving its total capacities.

We used the existing [paired analysis](../genesis/pressures.py) and 10,000 resamples of whole seeds with bootstrap seed 2026. The intervals are pointwise and unadjusted for multiple comparisons. Secondary outcomes, alternative windows and allocation patterns should be interpreted as exploratory. The repeated checkpoints describe the same trajectories.

- All 9,984 checkpoint records passed checks for completeness, settings, population accounting, trait budgets, contact outcomes and predator energy.
- All 288 overlapping pilot observations matched exactly. The 3,328 balanced observations reproduced the original wide-mouth controls in all 101 shared numeric fields.
- A separate calculation reproduced all 702 paired estimates and bootstrap intervals reported by the runner across 13 checkpoints.

The run used commit `fc0cbff` on Apple silicon with Python 3.12.16 and NumPy 2.3.5. Differences in floating-point arithmetic across platforms can affect trajectories. The first command reads the archive. The second runs the same six conditions and writes a new file.

```sh
python -m genesis.specialisation --summarize experiments/specialisation.csv
python -m genesis.specialisation --seeds 128 --workers 10 --ticks 200 500 1000 2000 4000 6000 8000 10000 12000 14000 16000 18000 20000 --csv runs/specialisation.csv
```
