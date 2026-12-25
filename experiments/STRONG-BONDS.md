# Does energy sharing beat adhesion alone when bonds can stretch farther?

**Neither fixed 10% sharing nor mutable sharing showed a clear advantage.** With the original 16 patches and the higher bond extension limit, adhesion alone produced the most living descendants on average. Mutable sharing kept one more population alive than adhesion alone. The uncertainty in both comparisons leaves room for benefit or harm.

[All 4,992 observations](strong-bonds.csv) · [Analysis code](../genesis/colonies.py) · [Reproduce the comparison](#reproduce-the-comparison) · [Previous experiment](COLONIES.md)

## How many descendants survived?

Across 128 matched seeds, the 384 worlds ran for 6,071,693 ticks in total. We counted living descendants at tick 20,000, including zero for every extinct population. The average over the last 4,000 ticks gives the same ordering.

| Sharing rule | Living descendants at tick 20,000 | Mean over final 4,000 ticks | Worlds alive out of 128 | Mean peak group | Largest group observed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Adhesion alone | **99.06** | **99.88** | 100 | 14.66 | 31 |
| Fixed 10% | 90.35 | 91.27 | 95 | 14.96 | 32 |
| Mutable from 10% | 95.01 | 96.86 | 101 | 14.66 | 38 |

![Mean living descendants over time and paired differences at tick 20,000. All three 95% intervals include zero.](strong-bonds.svg)

## How consistent was the result?

Positive differences favour the first rule in each row. Brackets show paired 95% bootstrap intervals. The last column counts seeds by which rule left more living descendants at the endpoint. We subtract before rounding.

| First rule minus second | Difference at tick 20,000 | Mean difference over final 4,000 ticks | First ahead / second ahead / tied |
| --- | ---: | ---: | ---: |
| Fixed minus adhesion | −8.71 [−20.45, +2.79] | −8.61 [−20.23, +2.79] | 47 / 64 / 17 |
| Mutable minus adhesion | −4.05 [−15.03, +7.00] | −3.03 [−14.09, +7.85] | 43 / 72 / 13 |
| Mutable minus fixed | +4.66 [−3.97, +13.31] | +5.58 [−3.04, +14.15] | 57 / 52 / 19 |

The fixed rule trailed adhesion alone by 8.71 descendants per seed. A modest benefit is still compatible with the data, as is a substantial cost. Mutable sharing outperformed fixed sharing on average, but that difference is also uncertain. All three intervals included zero at every recorded checkpoint.

### Survival and population size tell different stories

| Sharing compared with adhesion | Both survived | Only sharing survived | Only adhesion survived | Neither survived | Change in survival, percentage points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed 10% | 80 | 15 | 20 | 13 | −3.91 [−13.28, +4.69] |
| Mutable | 85 | 16 | 15 | 12 | +0.78 [−7.81, +9.38] |

For mutable sharing the one extra surviving world hides 31 pairs in which only one population survived. In the 85 pairs where both survived, mutable sharing averaged 7.05 fewer descendants. For fixed sharing the corresponding gap was 4.66 fewer across 80 pairs. These subsets depend on the outcome, so the main comparison keeps all seeds.

## What happened inside the colonies?

**There were many opportunities to share.** With mutable sharing, 122 of 128 worlds had at least one sampled group with an uneven meal. Seed 2 reached 38 connected cells at tick 12,690. The three rules produced similar average peak sizes, so a single record gives little information about typical group size or the ability to reproduce as a group.

| Across all 128 worlds | Fixed 10% | Mutable |
| --- | ---: | ---: |
| Rescues | 8,664 | 8,471 |
| Delayed divisions | 37,300 | 44,467 |
| Mean permeability in surviving worlds | 10.00% | 14.95% |
| Mean effective transfer rate where defined | 4.74% | 4.43% |

Sharing sometimes lifted a depleted cell above zero. Giving energy also brought cells that were ready to divide back below the threshold. A delay can last a single tick, and either event can occur repeatedly to one cell. The event counts cannot be subtracted to estimate the effect on reproduction.

Mutable world means ranged from 4.64% to 34.17% among surviving populations. The average of 14.95% is not evidence of an optimum. Both membranes must permit transfer and cells can have several neighbours. The effective rate divides total energy transferred by the cumulative differences in available reserves across bonds, then averages across worlds where that ratio is defined.

**An example of a changing lead.** In seed 42, adhesion alone, fixed and mutable sharing had 12, 29 and 35 living descendants at tick 500. By tick 1,000 they had 87, 74 and 57. They finished with 130, 130 and 131. A brief lead in one population tells us little about the long-term result.

## What was held constant?

The [previous experiment](COLONIES.md) found the largest connected groups on the original map with extra bond stretch. We reran that setting with all three sharing rules. All 384 worlds started fresh, including the fixed 10% runs that already had archived results.

- **Founders and food.** Each seed from 0 through 127 starts three separate worlds with the same 60 founders, initial traits and 16 randomly positioned food patches on a wrapping 48 × 48 grid. The first shortage starts at tick 201. Four patches dry up for 60 ticks followed by 40 ticks of refill. Each patch has one turn every 400 ticks.
- **Adhesion.** Attachment and its inheritance work identically in all worlds. Each bond can extend 2.5 times as far beyond its resting length before rupture. Spring stiffness and the chance of attachment stay unchanged. Colony size emerges from growth, movement, rupture and deaths.
- **Sharing.** The control has bonds without exchange. With fixed sharing, an isolated bond transfers 10% of the difference in available reserves per tick. Mutable founders start at 10%. Each child inherits its parent's rate plus a Gaussian change with standard deviation 2.5 percentage points, clipped to 0–50%. The lower endpoint rate limits a link. Multiple neighbours reduce per-link flow. Energy moves between cells after feeding and before deaths and division.
- **Outcomes.** The main comparisons subtract adhesion alone from each sharing rule within each seed. The third comparison subtracts fixed from mutable. Count living descendants at tick 20,000, excluding founders. Extinct populations count as zero even if their last tick was much earlier. The last ten rotations use the difference in cumulative `descendant_ticks` between ticks 16,000 and 20,000 divided by 4,000.
- **Uncertainty.** Each 95% bootstrap interval uses the 2.5th and 97.5th percentiles of 10,000 means obtained by resampling matched seeds with replacement, using seed 2026. Intervals apply to each comparison separately. The 13 checkpoints are repeated observations of the same worlds. This measures how populations perform in separate environments. Whether a trait spreads in direct competition is a separate question.

## Reproduce the comparison

[Install Genesis](../README.md#run-the-first-experiment) and run from the repository root. The first command analyses the saved results. The second runs the simulation again. Use the final two commands to inspect the same seed with each pair of rules.

```sh
python -m genesis.colonies --strong-bonds --summarize experiments/strong-bonds.csv
python -m genesis.colonies --strong-bonds --seeds 128 --workers 4 --csv runs/strong-bonds.csv
python -m genesis --seed 42 --ticks 1000 --cycling-food --colony-bonds --sharing --compare --replay runs/adhesion-vs-fixed.html
python -m genesis --seed 42 --ticks 1000 --cycling-food --colony-bonds --evolve-permeability --compare --replay runs/fixed-vs-mutable.html
```

In the CSV, `adhesion`, `fixed` and `evolving` correspond to the three rules. The `checkpoint` field gives the scheduled observation time. The `tick` field stops advancing at extinction. Peak group size and uneven feeding use real bonds sampled every ten ticks before sharing. An uneven meal means at least one connected group of four or more in which only some members ate directly.

Reference runs used Python 3.12.16 and NumPy 2.3.5. The batch used local compiled versions of motion, collision handling and diffusion, with saved states at ticks 4,000 and 12,000. The standard NumPy implementation independently reproduced all 39 observations for seed 42. All 1,664 fixed-rate observations matched the earlier `tolerant` condition field for field after renaming the condition.
