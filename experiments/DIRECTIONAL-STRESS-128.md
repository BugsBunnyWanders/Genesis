# Phase 4A · Full results for 128 matched seeds

**Adhesion helped in every environment. Keeping the radiation direction fixed gave no clear additional advantage to adhesion or specialisation.** Allowing bonds improved survival and increased the number of living descendants across all three allocation modes. The advantage was largest in the no-radiation control, which still included predation.

[Checkpoint data](directional-stress.csv) · [Experiment design](DIRECTIONAL-STRESS.md) · [Runner](../genesis/directional_stress.py) · [Phase 4 control](SPECIALISATION-128.md)

## How much did the environment change the benefit of adhesion?

For an overall estimate, we gave the three allocation modes equal weight within each seed, then compared the 128 paired seed averages. The mode-specific results follow below. Differences use the unrounded values.

| Radiation | Descendants without bonds | Descendants with bonds | Gain from allowing bonds (95% interval) | Gain in prey survival (percentage points) |
| --- | ---: | ---: | ---: | ---: |
| None | 24.18 | 79.11 | +54.92 [+46.35, +63.60] | +43.75 |
| Changing direction | 26.33 | 46.64 | +20.31 [+13.00, +27.54] | +19.27 |
| Fixed direction | 23.30 | 44.70 | +21.40 [+13.99, +28.76] | +19.53 |

Fixing the direction changed the adhesion advantage by **+1.09 descendants [−5.24, +7.66]** relative to changing direction. Compared with no radiation, fixed radiation **reduced the advantage by 33.52 descendants** [−42.47, −24.58 for the signed difference]. The mean number of descendants fell by 34.41 in populations allowed to form bonds and by 0.88 in independent populations. The comparison measures access to adhesion across whole populations. It cannot establish that adhesive mutants spread within a mixed population.

## Design

Seeds 0–127 each contribute 18 worlds with 13 scheduled checkpoints. All 2,304 worlds ran to 20,000 ticks or extinction. The no-radiation control repeats Phase 4. Both radiation schedules start at tick 251 with the same angle and a maximum loss of two energy units per cell. Starting at tick 400, the changing world samples a new angle every 149 ticks. Each fixed world keeps its initial angle. Any nearby cell can block radiation.

All six populations per schedule retain Phase 4 settings, including 60 founders, 16 cycling patches, 2.5× bond stretch tolerance, local signalling, motion sensing, four recurrent units with full learning and physical predation with mouth radius 0.75. Hunters enter at tick 1,001 if prey remain. Energy sharing, injury and hard shells are disabled. Balanced cells allocate equal capacity to five functions. Inherited allocations mutate at birth. Regulated allocations can also respond to the cell’s recurrent state.

## Living descendants at tick 20,000

Means exclude founders and include extinct populations as zero. Each seed has equal weight. Brackets show pointwise 95% intervals from 10,000 paired bootstrap samples of whole seeds. Positive differences favour the first named condition. The intervals are unadjusted for multiple comparisons.

| Schedule and allocation | Independent | Bonds enabled | Bonds minus independent | Prey survival difference (pp) |
| --- | ---: | ---: | ---: | ---: |
| No radiation · balanced | 22.39 | 79.54 | +57.15 [+42.83, +71.10] | +48.4 [+36.7, +59.4] |
| No radiation · inherited | 16.94 | 77.72 | +60.78 [+48.40, +72.96] | +48.4 [+37.5, +58.6] |
| No radiation · regulated | 33.23 | 80.07 | +46.84 [+32.55, +60.65] | +34.4 [+22.7, +46.1] |
| Changing · balanced | 25.46 | 47.36 | +21.90 [+11.55, +32.43] | +21.1 [+10.2, +32.0] |
| Changing · inherited | 23.89 | 45.63 | +21.74 [+10.91, +32.02] | +20.3 [+9.4, +31.2] |
| Changing · regulated | 29.65 | 46.94 | +17.29 [+6.33, +28.21] | +16.4 [+4.7, +28.1] |
| Fixed · balanced | 21.76 | 44.79 | +23.03 [+11.22, +34.70] | +21.9 [+10.2, +33.6] |
| Fixed · inherited | 22.51 | 46.52 | +24.01 [+13.30, +34.51] | +23.4 [+11.7, +35.2] |
| Fixed · regulated | 25.64 | 42.80 | +17.16 [+7.11, +27.14] | +13.3 [+2.3, +25.0] |

## Did keeping the direction fixed make adhesion more valuable?

Compare the advantage of allowing bonds between two schedules within each seed. Fixed minus changing isolates the direction schedule. Fixed minus no radiation includes the effect of exposure itself. A positive adhesion effect within a schedule can coexist with a negative change from the no-radiation control.

| Allocation | Fixed minus changing | Fixed minus none | Changing minus none |
| --- | ---: | ---: | ---: |
| Balanced | +1.13 [−11.84, +13.91] | −34.12 [−49.70, −18.41] | −35.25 [−51.05, −18.97] |
| Inherited | +2.27 [−9.64, +14.38] | −36.77 [−51.49, −22.40] | −39.04 [−54.05, −24.43] |
| Regulated | −0.12 [−11.20, +10.98] | −29.68 [−44.43, −14.52] | −29.55 [−44.77, −14.20] |

## Did specialisation add a benefit?

Cells differentiated under fixed exposure. Among worlds with bonds at tick 20,000, the mean share of a cell’s capacity that would need to move to match its colony average was 9.55% under regulation (60 worlds) and 1.92% under inheritance alone (65 worlds). Both specialisation treatments had uncertain effects on living descendants relative to balanced cells. This held when excluding the eight pilot seeds and when averaging the last 4,000 ticks.

For each allocation mode, subtract the balanced population in the same environment. The final column subtracts the effect in independent worlds from the effect with bonds enabled. This accounts for benefits available to solitary cells.

| Schedule and allocation | Bonds enabled | Independent | Extra benefit with bonds |
| --- | ---: | ---: | ---: |
| No radiation · inherited | −1.82 [−15.73, +12.12] | −5.45 [−15.75, +4.60] | +3.63 [−14.56, +22.06] |
| No radiation · regulated | +0.53 [−12.64, +13.84] | +10.84 [−2.41, +23.73] | −10.30 [−29.77, +9.14] |
| Changing · inherited | −1.73 [−12.74, +9.33] | −1.57 [−12.03, +8.98] | −0.16 [−14.69, +13.91] |
| Changing · regulated | −0.42 [−9.95, +9.07] | +4.19 [−5.63, +13.84] | −4.61 [−17.43, +8.45] |
| Fixed · inherited | +1.73 [−8.45, +11.88] | +0.75 [−9.13, +10.73] | +0.98 [−13.67, +15.34] |
| Fixed · regulated | −1.98 [−12.01, +7.85] | +3.88 [−5.91, +13.30] | −5.87 [−19.89, +8.03] |
| Fixed minus changing · inherited | +3.45 [−10.09, +16.48] | +2.32 [−11.34, +15.62] | +1.13 [−17.41, +19.98] |
| Fixed minus changing · regulated | −1.56 [−14.08, +10.87] | −0.30 [−11.80, +11.01] | −1.26 [−19.22, +16.48] |

## Survival and colony reproduction

Under fixed radiation, 26 of 384 adhesion-enabled worlds produced a repeated split. Only two still had such a branch alive at tick 20,000, balanced seed 34 and inherited seed 11. None of the regulated worlds retained one. The corresponding counts for changing radiation were 29 repetitions at the world level and one live branch, and for no radiation they were 43 and two. These counts include three matched treatments per seed. The longest fixed-direction chain reached three successful generations. The evidence for stable multicellular lineages remains weak.

The timing matters. Under fixed radiation, balanced prey were present in 101 worlds with bonds enabled and 119 independent worlds just before hunters arrived. At the end, the counts were 58 and 30. This reversal is consistent with adhesion helping later under predation. Isolating the cause would require a matched treatment without hunters.

The first two columns count worlds with prey out of 128. Tick 1,000 precedes hunter introduction. A successful split leaves at least two distinct bonded daughters that grow and survive through 100 ticks. A repeat requires two consecutive successful generations on one branch. The live column counts worlds retaining such a branch at the endpoint. The last column applies a 400-tick follow-up per split.

| Schedule, allocation and bonds | Tick 1,000 | Tick 20,000 | Successful splits | Repeat worlds | Live | 400-tick repeats |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No radiation · balanced · disabled | 128 | 23 | 0 | 0 | 0 | 0 |
| No radiation · balanced · enabled | 116 | 85 | 375 | 10 | 0 | 4 |
| No radiation · inherited · disabled | 125 | 22 | 0 | 0 | 0 | 0 |
| No radiation · inherited · enabled | 118 | 84 | 409 | 13 | 1 | 6 |
| No radiation · regulated · disabled | 126 | 44 | 0 | 0 | 0 | 0 |
| No radiation · regulated · enabled | 118 | 88 | 426 | 20 | 1 | 2 |
| Changing · balanced · disabled | 121 | 36 | 0 | 0 | 0 | 0 |
| Changing · balanced · enabled | 105 | 63 | 164 | 5 | 1 | 1 |
| Changing · inherited · disabled | 115 | 38 | 0 | 0 | 0 | 0 |
| Changing · inherited · enabled | 99 | 64 | 238 | 16 | 0 | 1 |
| Changing · regulated · disabled | 116 | 47 | 0 | 0 | 0 | 0 |
| Changing · regulated · enabled | 100 | 68 | 249 | 8 | 0 | 0 |
| Fixed · balanced · disabled | 119 | 30 | 0 | 0 | 0 | 0 |
| Fixed · balanced · enabled | 101 | 58 | 217 | 10 | 1 | 2 |
| Fixed · inherited · disabled | 116 | 36 | 0 | 0 | 0 | 0 |
| Fixed · inherited · enabled | 99 | 66 | 236 | 5 | 1 | 2 |
| Fixed · regulated · disabled | 116 | 43 | 0 | 0 | 0 | 0 |
| Fixed · regulated · enabled | 106 | 60 | 199 | 11 | 0 | 1 |

## Which cell took the larger dose?

Each observation follows a bond with unequal doses at two consecutive pulses. The pooled percentage gives more weight to worlds with many observations. The world mean gives equal weight to each seed with a qualifying bond. Bonds that disappear before the second pulse are absent. A fixed direction in the world can still expose different cells as they move.

| Schedule and allocation | Worlds with pairs | Pair observations | Same cell twice | Pooled | World mean | Mean dose blocked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Changing · balanced | 109 | 80049 | 40712 | 50.9% | 50.7% | 12.7% |
| Changing · inherited | 107 | 89071 | 45381 | 50.9% | 49.4% | 13.3% |
| Changing · regulated | 106 | 77971 | 40045 | 51.4% | 52.9% | 13.2% |
| Fixed · balanced | 103 | 83955 | 42480 | 50.6% | 52.2% | 12.1% |
| Fixed · inherited | 100 | 91248 | 46153 | 50.6% | 52.1% | 13.3% |
| Fixed · regulated | 103 | 69469 | 34957 | 50.3% | 50.0% | 12.7% |

Across all three modes, the same cell took the higher dose twice in 123,590 of 244,672 observations (50.5%) with fixed radiation and 126,138 of 247,091 (51.0%) with changing radiation. These are repeated observations of surviving bonds. The first contrast below pairs only seeds with measurable pairs under both schedules. The other two use all fixed-direction worlds with at least one consistent pair. The storage contrast compares the more exposed endpoint with the less exposed endpoint on consistent pairs. The division contrast reverses that order to ask whether sheltered cells divide more often. An endpoint with several bonds can contribute to several comparisons. These associations cannot establish complementary roles.

| Allocation | Fixed minus changing, same cell twice (pp) | Fixed storage gap (pp) | Fixed sheltered minus exposed divisions per pair |
| --- | ---: | ---: | ---: |
| Balanced | +0.9 [−5.3, +7.1] (n=102) | +0.00 [+0.00, +0.00] (n=96) | +0.023 [−0.062, +0.085] (n=96) |
| Inherited | +2.9 [−1.8, +8.0] (n=97) | +0.06 [−0.02, +0.15] (n=96) | +0.018 [−0.027, +0.057] (n=96) |
| Regulated | −3.1 [−8.3, +1.8] (n=98) | +0.17 [−0.08, +0.46] (n=97) | +0.030 [−0.033, +0.086] (n=97) |

## Sensitivity checks

The first column averages living descendants over the final 4,000 ticks using cumulative descendant counts. The second rechecks the endpoint after excluding the eight pilot seeds. The last column reports total prey energy at tick 20,000 because allocation can also alter division timing.

| Contrast | Final 4,000 ticks | Excluding pilot seeds | Energy |
| --- | ---: | ---: | ---: |
| Fixed · adhesion · balanced | +21.62 [+9.82, +33.28] | +23.90 [+11.75, +36.12] | +142.5 [+70.8, +214.3] |
| Fixed · adhesion · inherited | +22.97 [+12.39, +33.45] | +25.58 [+14.36, +37.00] | +145.7 [+81.2, +209.3] |
| Fixed · adhesion · regulated | +15.98 [+5.52, +26.21] | +17.15 [+6.49, +27.93] | +101.9 [+44.4, +159.9] |
| Fixed · inherited vs balanced with bonds | +2.54 [−7.57, +12.69] | +3.41 [−6.78, +13.85] | +5.2 [−56.4, +67.8] |
| Fixed · regulated vs balanced with bonds | −0.94 [−10.89, +8.94] | −2.05 [−12.43, +8.64] | −27.0 [−86.5, +32.5] |
| Fixed minus changing · adhesion · balanced | +0.31 [−12.69, +13.17] | +2.61 [−10.91, +16.05] | +3.4 [−75.0, +81.2] |
| Fixed minus changing · adhesion · inherited | +2.50 [−9.34, +14.46] | +0.38 [−11.99, +13.15] | +7.3 [−64.0, +80.0] |
| Fixed minus changing · adhesion · regulated | −0.15 [−11.11, +10.78] | +0.82 [−10.76, +12.46] | +6.2 [−57.5, +71.0] |
| Fixed minus changing · inherited vs balanced with bonds | +4.38 [−9.19, +17.46] | +2.65 [−11.16, +16.24] | +18.0 [−64.8, +98.5] |
| Fixed minus changing · regulated vs balanced with bonds | −0.63 [−13.26, +11.70] | −1.88 [−15.16, +11.08] | −1.5 [−76.9, +73.4] |

## Verification

The resumed run appended 987 worlds to 1,317 previously completed worlds. The saved prefix matched the paused file byte for byte. All simulation source files matched their pre-pause checksums. The simulator executed 26,893,414 ticks in total and produced 29,952 scheduled observations. Worlds that went extinct early were retained at later checkpoints. Both parts used Python 3.12.14 and NumPy 2.3.5.

The source settings and checkpoint data passed checks for pre-pulse agreement, population accounting, trait budgets, predator energy and contacts, dose limits and pulse schedules. The 9,984 corresponding no-radiation observations and all 864 pilot observations matched the earlier archives. Seeds 0–7 therefore overlap the pilot and should only be counted once.

A separate calculation reproduced the 3,042 paired estimates and their bootstrap intervals. The following command recomputes the primary analysis from the archived data.

    python -m genesis.directional_stress --summarize experiments/directional-stress.csv

To repeat the simulation with the same 128 seeds and 13 checkpoints, use the published defaults.

    python -m genesis.directional_stress --seeds 128 --workers 8 --csv runs/directional-stress-repeat.csv
