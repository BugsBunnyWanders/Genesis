# Does conditional energy sharing help?

**At a fixed 10% rate, populations with inherited limits left 7.59 more living descendants per world than populations sharing passively.** The paired 95% interval was +1.45 to +14.09. Most of the gain came from fewer extinctions. When permeability could mutate, we found no clear benefit from adding limits. Neither form of conditional sharing clearly outperformed adhesion alone.

[Conditional runs](conditional.csv) · [Matched controls](strong-bonds.csv) · [Analysis](../genesis/colonies.py) · [Replay instructions](../README.md#let-cells-regulate-sharing)

## Survival and reproduction

We ran 256 new worlds and matched them with the 384 worlds from the [stronger bond experiment](STRONG-BONDS.md). Each of the five rules has 128 seeds. Each row includes extinct worlds at zero living descendants.

| Rule | Mean living descendants at 20,000 | Average over final 4,000 ticks | Surviving worlds | Mean peak group |
| --- | ---: | ---: | ---: | ---: |
| Adhesion alone | 99.06 | 99.88 | 100 | 14.66 |
| Passive, fixed 10% | 90.35 | 91.27 | 95 | 14.96 |
| Conditional, fixed 10% | 97.95 | 98.84 | 104 | 15.27 |
| Passive, mutable | 95.01 | 96.86 | 101 | 14.66 |
| Conditional, mutable | 92.68 | 93.30 | 97 | 14.88 |

![Conditional sharing improved on passive sharing at fixed 10%. The other four paired intervals cross zero.](conditional.svg)

### Where did the extra descendants come from?

At fixed 10%, conditional sharing left **972 extra living descendants** across all 128 seeds at tick 20,000.

| Which populations survived? | Seeds | Conditional minus passive, total descendants |
| --- | ---: | ---: |
| Both | 93 | +53 |
| Conditional only | 11 | +1,155 |
| Passive only | 2 | −236 |
| Neither | 22 | 0 |

The 13 pairs with different survival outcomes account for 919 of those 972 extra descendants (94.5%). In the 93 pairs where both survived, the conditional populations averaged only 0.57 more descendants. These subsets describe how the total arose. We retain all seeds when judging performance.

With mutable permeability, five pairs had only the conditional population survive and nine had only the passive population survive. Both survived in 92 pairs. Conditioning the decision to give did not show the same clear benefit here.

### Paired comparisons

The first two comparisons isolate the effect of adding the new limits under each permeability rule. Positive values favour the first rule. We computed the differences before rounding. Brackets show paired 95% bootstrap intervals.

| First rule minus second | Living descendants at tick 20,000 | Average over final 4,000 ticks | More / fewer / tied seeds at 20,000 |
| --- | ---: | ---: | ---: |
| Fixed 10%, conditional minus passive | **+7.59 [+1.45, +14.09]** | **+7.56 [+1.61, +13.98]** | 56 / 42 / 30 |
| Mutable, conditional minus passive | −2.33 [−9.73, +4.88] | −3.55 [−11.09, +3.65] | 52 / 51 / 25 |
| Conditional fixed minus adhesion | −1.12 [−11.97, +9.39] | −1.05 [−11.78, +9.44] | 54 / 62 / 12 |
| Conditional mutable minus adhesion | −6.38 [−18.45, +5.33] | −6.58 [−18.68, +5.12] | 51 / 62 / 15 |
| Conditional mutable minus conditional fixed | −5.27 [−14.48, +3.67] | −5.53 [−14.57, +3.14] | 46 / 62 / 20 |

As a sensitivity check for the two primary comparisons, we widened each endpoint interval to 97.5% using the 1.25th and 98.75th percentiles of the same bootstrap means. The fixed-rate interval remained positive (+0.52 to +15.05). The mutable interval still included zero (−10.78 to +5.95).

## How did cells use the new limits?

| Measurement | Conditional, fixed 10% | Conditional, mutable |
| --- | ---: | ---: |
| Mean protected reserve at the endpoint | 3.29 units | 3.24 units |
| Mean neighbour cutoff at the endpoint | 8.47 units | 8.71 units |
| Mean permeability at the endpoint | 10.00% | 15.21% |
| Possible transfers over the run | 70,378,597 | 65,783,088 |
| Blocked entirely | 17,191,782 | 14,040,475 |
| Reduced without blocking | 215,462 | 183,406 |
| Share of proposed energy withheld | 41.0% | 45.9% |

The withheld fraction compares actual transfers with what the same bonds would have moved on those ticks without limits. It pools proposed energy over all worlds, including energy offered before extinction. The passive populations developed their own histories, so their total transfers answer a different question.

**Giving less had a trade-off.** At fixed 10%, limits reduced delayed divisions from 37,300 to 19,501 and rescues from 8,664 to 2,243. With mutable permeability, delayed divisions fell from 44,467 to 18,151 and rescues from 8,471 to 2,483. A rescue brings a depleted cell above zero. A delay takes a cell below division energy. Both events can repeat and their counts alone cannot explain which worlds survived.

A useful next test is to vary the reserve and the neighbour cutoff separately. The current comparison changes both together, so it cannot attribute the survival gain to either trait alone.

## What can a cell decide?

Imagine Bob has 10 energy units and Bob Jr. has 2. With one bond at 10% permeability, the usual transfer is 0.8. If Bob protects 9.5 units and his neighbour cutoff is 3, he can give **0.5**. If Bob Jr. already has 3 units, Bob sends nothing. The next time Bob Jr. is the richer cell, his own limits apply.

1. **Calculate passive transfers.** After feeding and paying the per-tick cost, find the available reserves of the two cells on each intact bond. A negative balance counts as zero for giving. The lower permeability times the difference in reserves, divided by the larger number of neighbours, determines the proposed transfer.
2. **Check the recipient.** The richer cell is the donor. It allows a transfer only if the neighbour's available energy is below the donor's cutoff. The maximum cutoff permits all transfers, including between cells already ready to divide. Zero blocks every gift.
3. **Protect the donor.** If eligible transfers together exceed the energy above the donor's reserve, scale all of them down proportionally. Update every cell simultaneously. Incoming energy cannot be passed on again that tick. A cell in debt must still reach positive energy to survive.
4. **Inherit the limits.** Founders protect zero and accept every neighbour. At division, each child inherits both limits from its parent with independent, zero-mean Gaussian changes. We chose a standard deviation of 5% of division energy (0.6 units) per trait. Each stays within 0–12 units. A dedicated random stream leaves all pre-existing mutation and motion streams intact. Parents keep their limits. Cells have no reward for sharing.

This first version lets evolution adjust **when to give and how much to keep**. The donor uses its own energy and its bonded neighbour's energy. A reserve does not protect against metabolism, and the cell can still postpone reproduction by donating.

## How we tested it

- **Matched worlds.** The two new conditions each ran seeds 0–127. They share the [previous experiment's](STRONG-BONDS.md) 60 founders, original 16 patches, rotating shortages from tick 201 and 2.5× bond extension limit. We matched each new observation to the three archived controls by seed and scheduled tick. Only the two conditional worlds per seed are new.
- **Permeability.** In one comparison both populations use a fixed 10% rate. In the other both start at 10% and newborns inherit permeability with a mutation standard deviation of 2.5 percentage points, bounded to 0–50%. The two new donor limits can mutate in both conditional populations.
- **Performance.** We count living descendants excluding founders. Extinct worlds contribute zero for all later checkpoints. The last ten rotations average every tick from 16,001 to 20,000 using differences in cumulative `descendant_ticks`. These are separate populations. A difference in performance cannot establish whether a trait would spread in direct competition.
- **Uncertainty.** Subtract outcomes within a seed, then resample the 128 paired differences with replacement 10,000 times using bootstrap seed 2026. Each interval gives the 2.5th and 97.5th percentiles of the bootstrap means for that comparison. Checkpoints are repeated observations of the same worlds.
- **Trait measurements.** `mean_reserve` and `mean_ceiling` are fractions of division energy in the CSV. We multiply by 12 for the values in this report and average surviving worlds equally. Mutation starts at the bounds, so even neutral drift can move both means inward. This comparison cannot identify an optimal threshold.

## Reproduce the comparison

[Install Genesis](../README.md#run-the-first-experiment) and run these commands from the repository root. The first analyses the saved data. The second reruns just the two conditional populations for each seed. The third creates a passive versus conditional replay with mutable permeability in both panels.

```sh
python -m genesis.colonies --conditional experiments/strong-bonds.csv --summarize experiments/conditional.csv
python -m genesis.colonies --conditional experiments/strong-bonds.csv --seeds 128 --workers 4 --csv runs/conditional.csv
python -m genesis --seed 42 --ticks 1000 --cycling-food --colony-bonds --conditional-sharing --evolve-permeability --compare --replay runs/conditional.html
```

In the replay, choose **Next limited transfer**. At tick 348 cell 71 declines to give because cell 36 already holds 11.54 units, above its 11.10 cutoff. At tick 579 cell 86 has about 0.903 and protects 0.867. It sends only 0.035 of the proposed 0.061 units. Omit `--evolve-permeability` to replay the fixed-rate comparison.

The new archive contains 3,328 rows across 13 checkpoints. The three controls supply 4,992 additional rows. The `tick` field stops at extinction while `checkpoint` records the scheduled observation. Runs used Python 3.12.16 and NumPy 2.3.5. Local compiled routines accelerated movement, collisions and diffusion during the batch. We saved state at ticks 4,000 and 12,000. Independent NumPy runs matched every recorded field at all 26 conditional checkpoints for seed 42 and reproduced the three controls through tick 1,000.
