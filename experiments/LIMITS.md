# Does Bob benefit more from protecting a reserve or checking his neighbour's energy?

**Protecting a reserve helped relative to passive 10% sharing. The direct comparison with a neighbour threshold is still inconclusive.** At fixed 10%, a reserve alone added 8.20 living descendants per world over passive sharing. The threshold alone added 3.67, with an interval that includes zero. Comparing the two directly gave a 4.52 advantage for the reserve, with a 95% interval from −1.57 to +10.63. Either strategy could be ahead.

When permeability could mutate, the threshold led the reserve by 1.66 descendants on average. Neither single trait clearly improved on passive mutable sharing. Neither outperformed adhesion alone with confidence at either rate.

[New runs](limits.csv) · [Adhesion and passive controls](strong-bonds.csv) · [Both limits together](conditional.csv) · [Replay instructions](../README.md#compare-the-two-sharing-limits)

## What happened to the populations?

We ran 512 new worlds across seeds 0–127. For each seed, we evolved either the donor reserve or the recipient threshold, first with the rate fixed at 10% and then with a mutable rate. We matched those runs to 640 archived worlds from the [stronger bonds](STRONG-BONDS.md) and [conditional sharing](CONDITIONAL.md) experiments. The table includes every seed. Extinct populations contribute zero living descendants.

| Rule | Mean at tick 20,000 | Mean over final 4,000 ticks | Surviving worlds out of 128 |
| --- | ---: | ---: | ---: |
| Adhesion alone | 99.06 | 99.88 | 100 |
| Fixed 10%, passive | 90.35 | 91.27 | 95 |
| Fixed 10%, reserve | 98.55 | 98.68 | 102 |
| Fixed 10%, threshold | 94.02 | 94.84 | 99 |
| Fixed 10%, both | 97.95 | 98.84 | 104 |
| Mutable, passive | 95.01 | 96.86 | 101 |
| Mutable, reserve | 93.63 | 93.25 | 97 |
| Mutable, threshold | 95.29 | 96.85 | 100 |
| Mutable, both | 92.68 | 93.30 | 97 |

At fixed 10%, the reserve-only population finished ahead of threshold-only in 58 seeds, behind in 43 and tied in 27. Averaging over the last ten food rotations still favoured the reserve by 3.84 descendants, with a 95% interval from −2.15 to +9.89. With mutable permeability the corresponding difference was −3.60 [−11.21, +3.82].

![Paired effects for fixed and mutable sharing. Reserve alone and both limits together improved on passive fixed sharing. Both direct reserve versus threshold intervals include zero.](limits.svg)

## Where did the fixed-rate gain come from?

Reserve-only populations finished with **1,049 additional descendants** across the 128 seeds compared with passive 10% sharing. In 10 seeds only the reserve population survived, while in three only the passive population survived. Those 13 pairs account for 767 extra descendants, or **73% of the total gain**. In the 92 pairs where both survived, the remaining gain averaged 3.07 descendants. Both populations died out in 23 seeds.

The survival difference itself was +5.47 percentage points, with a paired 95% interval from 0 to +10.94 points. The breakdown describes where the extra descendants came from. It does not establish a separate survival benefit with confidence.

| First rule minus second | Both alive | First only | Second only | Change when both lived | Change from different survival | Total change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed 10%, reserve − threshold | 96 | 6 | 3 | 254 | 325 | 579 |
| Fixed 10%, reserve − passive | 92 | 10 | 3 | 282 | 767 | 1049 |
| Fixed 10%, threshold − passive | 93 | 6 | 2 | 48 | 422 | 470 |
| Fixed 10%, both − passive | 93 | 11 | 2 | 53 | 919 | 972 |
| Mutable, reserve − threshold | 91 | 6 | 9 | 70 | -282 | -212 |
| Mutable, reserve − passive | 91 | 6 | 10 | 232 | -408 | -176 |
| Mutable, threshold − passive | 98 | 2 | 3 | 139 | -103 | 36 |
| Mutable, both − passive | 92 | 5 | 9 | 147 | -445 | -298 |

The last three columns are total differences in descendants at tick 20,000. The last column includes every seed. Pairs with two extinct populations contribute zero.

## How did Bob's behaviour change?

At fixed 10%, cells in reserve-only populations held a mean target of **3.43 energy units**. In threshold-only populations the mean cutoff was **8.59 units**. Cells need 12 to divide. The middle 80% of surviving population means ranged from 1.84 to 5.59 for reserves and 6.69 to 10.25 for cutoffs.

The rules changed different events. Reserve-only populations recorded about 16 rescues per world against 68 under passive sharing. Threshold-only populations recorded about 135 division delays against 291 under passive sharing. A cell can be rescued and die on the next tick, or divide soon after a delay. These counts help explain the behaviour of each rule, but cannot determine which leaves more descendants.

| Rule | Reserve | Cutoff | Energy withheld | Blocked | Reduced | Rescues | Division delays |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed 10%, passive | Off | Open | 0% | 0 | 0 | 67.7 | 291.4 |
| Fixed 10%, reserve | 3.43 | Open | 16.13% | 7,462,895 | 259,073 | 16.1 | 333.7 |
| Fixed 10%, threshold | Off | 8.59 | 31.48% | 9,774,729 | 0 | 72.2 | 135.0 |
| Fixed 10%, both | 3.29 | 8.47 | 41.00% | 17,191,782 | 215,462 | 17.5 | 152.4 |
| Mutable, passive | Off | Open | 0% | 0 | 0 | 66.2 | 347.4 |
| Mutable, reserve | 3.52 | Open | 16.27% | 4,806,430 | 184,814 | 18.3 | 299.0 |
| Mutable, threshold | Off | 8.28 | 40.18% | 9,352,548 | 0 | 73.5 | 143.4 |
| Mutable, both | 3.24 | 8.71 | 45.91% | 14,040,475 | 183,406 | 19.4 | 141.8 |

Blocked and reduced transfers are totals across all 128 worlds. Energy withheld is the fraction of proposed energy kept by donors on those same ticks, pooled across all worlds. A threshold either allows or blocks a gift. A reserve can also reduce its size. Rescues and division delays are cumulative means per world, including repeated events for the same cell.

## Paired differences

Each row subtracts the second rule from the first before rounding. Brackets show paired 95% bootstrap intervals. The final column counts seeds by the sign of that difference at tick 20,000.

| First rule minus second | Living descendants at 20,000 | Mean over final 4,000 ticks | More / fewer / tied seeds |
| --- | ---: | ---: | ---: |
| Fixed 10%, reserve − threshold | +4.52 [−1.57, +10.63] | +3.84 [−2.15, +9.89] | 58 / 43 / 27 |
| Fixed 10%, reserve − passive | +8.20 [+1.86, +14.67] | +7.41 [+1.21, +13.73] | 58 / 43 / 27 |
| Fixed 10%, threshold − passive | +3.67 [−1.77, +9.44] | +3.57 [−1.53, +8.96] | 50 / 49 / 29 |
| Fixed 10%, both − passive | +7.59 [+1.45, +14.09] | +7.56 [+1.61, +13.98] | 56 / 42 / 30 |
| Fixed 10%, both − reserve | −0.60 [−5.60, +4.73] | +0.15 [−4.65, +5.17] | 45 / 58 / 25 |
| Fixed 10%, both − threshold | +3.92 [−2.84, +10.95] | +3.99 [−2.68, +10.89] | 54 / 52 / 22 |
| Fixed 10%, reserve − adhesion alone | −0.52 [−12.06, +10.73] | −1.20 [−12.66, +10.08] | 58 / 56 / 14 |
| Fixed 10%, threshold − adhesion alone | −5.04 [−16.72, +6.52] | −5.04 [−16.63, +6.43] | 45 / 65 / 18 |
| Mutable, reserve − threshold | −1.66 [−9.39, +5.98] | −3.60 [−11.21, +3.82] | 54 / 47 / 27 |
| Mutable, reserve − passive | −1.38 [−9.05, +6.00] | −3.60 [−11.46, +3.83] | 59 / 44 / 25 |
| Mutable, threshold − passive | +0.28 [−4.94, +5.52] | −0.01 [−5.20, +5.05] | 51 / 47 / 30 |
| Mutable, both − passive | −2.33 [−9.73, +4.88] | −3.55 [−11.09, +3.65] | 52 / 51 / 25 |
| Mutable, both − reserve | −0.95 [−6.75, +4.51] | +0.05 [−5.57, +5.29] | 44 / 52 / 32 |
| Mutable, both − threshold | −2.61 [−8.59, +3.03] | −3.54 [−9.46, +2.09] | 47 / 51 / 30 |
| Mutable, reserve − adhesion alone | −5.43 [−17.80, +6.43] | −6.63 [−18.78, +5.07] | 58 / 56 / 14 |
| Mutable, threshold − adhesion alone | −3.77 [−15.20, +7.27] | −3.03 [−14.47, +8.13] | 51 / 63 / 14 |

Adding the threshold to an evolving reserve at fixed 10% changed the mean by −0.60 [−5.60, +4.73]. The estimated interaction was −4.27 [−12.72, +3.95] at fixed 10% and −1.23 [−7.24, +4.84] with mutable permeability. We cannot tell whether the two limits reinforce or weaken each other.

As a sensitivity check for the two single-trait comparisons against passive 10% sharing, we used wider 97.5% intervals for each contrast (bootstrap percentiles 1.25 and 98.75). The reserve gain remained positive [+1.04, +15.76]. The threshold interval still included zero [−2.47, +10.24]. The direct comparison remains the test of which trait is better.

## How the rules work

Bob and Bob Jr. can exchange energy only while bonded. With one bond at fixed 10%, a donor holding 10 units and a neighbour holding 4 would normally transfer 0.6. Two different limits can change that decision.

- **Reserve alone.** Bob protects his own minimum balance. With a reserve of 9.8 he can spare just 0.2 units. His neighbour's energy never disqualifies the gift.
- **Threshold alone.** Bob gives only if his neighbour has less than his inherited cutoff. With a cutoff of 4, a neighbour with exactly 4 gets nothing. At a cutoff of 5, that neighbour gets the full 0.6. Bob has no protected reserve.
- **Both limits.** Bob checks the recipient first and then caps all eligible gifts together. If several neighbours qualify and his surplus is insufficient, he scales the gifts proportionally. Incoming energy cannot fund another gift on the same tick.

Founders start with a reserve of 0 and a fully open cutoff. Newborns inherit each active trait with a Gaussian change of standard deviation 0.6 energy units, clipped to 0–12. The cutoff at 12 is a special case that admits every neighbour, including one already able to divide. A cutoff of zero blocks all gifts. Every birth draws both mutations on a dedicated random stream, as in the [joint experiment](CONDITIONAL.md). We zero the inactive change, keeping that trait at its unrestricted starting value. Decisions use only the donor's limits.

## How we compared the worlds

- **Matched starting conditions.** Seeds 0–127 each supply the same 60 founders, 16 original patches, rotating local shortages starting at tick 201 and a 2.5× bond extension limit across all nine worlds. Populations can diverge after a different transfer. Later random draws may then go to different cells.
- **Permeability.** The fixed rate is 10%. Mutable populations start at 10% and inherit a change with standard deviation 2.5 percentage points, bounded to 0–50%. The less permeable endpoint and the larger of the two bond counts limit the initial offer.
- **Outcome.** The primary comparison subtracts threshold-only from reserve-only living descendants at fixed 10%, where both traits previously helped together. Mutable permeability tests whether the result carries over. Founders do not count as descendants. Population survival counts any living cell. After extinction, descendants and survival are zero for all remaining observations. The final 4,000 ticks cover ten food rotations and use the change in cumulative `descendant_ticks` from 16,000 to 20,000 divided by 4,000.
- **Uncertainty.** Compute differences within each seed, then resample those 128 differences with replacement 10,000 times using seed 2026. The 95% intervals use the 2.5th and 97.5th percentiles of the bootstrap means. The intervals are per comparison. Additional contrasts and earlier checkpoints are exploratory. A trait's effect in separate populations does not establish whether it will spread in direct competition with another strategy.
- **Interaction.** For each seed, subtract the reserve-only gain over passive sharing from the gain of adding a reserve to a threshold-only world. This equals both minus threshold minus reserve plus passive. A value near zero is consistent with adding the two individual effects.
- **Trait measurements.** The CSV stores the reserve and threshold as fractions of division energy in `mean_reserve` and `mean_ceiling`. We multiply by 12 and weight surviving worlds equally. Both traits start at bounds, so random mutation and clipping can shift the means even without selection. These means alone cannot establish an optimum.

## Reproduce the comparison

[Install Genesis](../README.md#run-the-first-experiment) and run these commands from the repository root. The first analyses the archive. The second simulates all four new worlds per seed using the existing controls. The third creates the [side-by-side replay](../README.md#compare-the-two-sharing-limits).

```sh
python -m genesis.colonies --separate-limits experiments/strong-bonds.csv experiments/conditional.csv --summarize experiments/limits.csv
python -m genesis.colonies --separate-limits experiments/strong-bonds.csv experiments/conditional.csv --seeds 128 --workers 4 --csv runs/limits.csv
python -m genesis --seed 34 --ticks 1000 --cycling-food --colony-bonds --compare-limits --replay runs/limits.html
```

The replay uses seed 34 because it shows both a threshold block at tick 294 and a partial reserve-limited gift at tick 413. The analysis includes all seeds.

The new archive contains 6,656 rows. The two control files supply 8,320 rows. Each of the 1,152 worlds has 13 checkpoints through 20,000 ticks. The `tick` field stops at extinction and `checkpoint` records the scheduled observation. The [runner](../genesis/colonies.py) matches each control by seed and checkpoint.

We used Python 3.12.16 and NumPy 2.3.5. Local compiled routines accelerated movement, collisions and diffusion for the batch. We saved state at 4,000 and 12,000 ticks and resumed each world from that state. Independent NumPy runs reproduced all 52 new observations for seed 42 and all 15 control observations through tick 1,000 for the same seed. We also checked every reported interval against the raw rows.
