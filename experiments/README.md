# Does adhesion alone help a lineage reproduce?

**We found no clear reproductive advantage in these worlds.** Connected groups formed, some bonds lasted hundreds of ticks, and the estimate of reproductive benefit was small relative to the variation across seeds. Both benefit and harm remain plausible.

[500-tick data](adhesion-500.csv) · [1,000-tick data](adhesion-1000.csv) · [Run the comparison](../README.md#reproduce-the-comparisons)

The [Phase 2C experiment](SHARING.md) uses the adhesion-enabled worlds below as controls and adds passive energy sharing.

## How we measured success

Each of 128 seeds (0–127) defines a pair of worlds. Both start with the same food, positions, controllers and learning settings. We randomly assign 30 founders an adhesion strength of 0.8 and 30 a strength of zero. The trait mutates in both arms. Only Phase 2B allows it to make physical bonds. This tests selection on existing variation. It does not test whether adhesion first arises in an entirely solitary population.

We count living descendants per original founder, excluding founders themselves and counting extinct families as zero. A large population could come from either type of founder, so we also compare the two types directly.

1. Within each world, subtract the mean for initially nonadhesive families from the mean for initially adhesive families. The CSV calls this `family_gap`.
2. Within each seed, subtract the gap in the collisions-only control from the gap with bonds enabled. This accounts for chance differences between the two sets of founders, including where they started.
3. Average the paired differences. Positive values favour initially adhesive families. The intervals below are 95% percentile bootstrap intervals, using 10,000 resamples of whole seed pairs and bootstrap seed 2026. The two time points use the same seeds and are correlated.

| Tick | Family gap, control | Family gap, bonds enabled | Estimated advantage per founder | 95% interval |
| ---: | ---: | ---: | ---: | ---: |
| 500 | +0.062 | +0.032 | −0.031 | −0.207 to +0.144 |
| 1,000 | −0.014 | +0.130 | +0.144 | −0.211 to +0.497 |

At tick 1,000, adhesive founders averaged 1.503 living descendants with bonds enabled, compared with 1.372 for initially nonadhesive founders in the same worlds. The corresponding control averages were 1.434 and 1.448. The adjusted estimate of +0.144 is compatible with zero. Figures are rounded after calculating the contrasts.

## What else changed?

| Outcome per world | Tick | Collisions only | With adhesion | Paired difference (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| Living cells | 500 | 52.70 | 53.48 | +0.77 (−2.88 to +4.42) |
| Living cells | 1,000 | 87.15 | 86.77 | −0.38 (−6.01 to +5.14) |
| Births since start | 1,000 | 229.73 | 227.16 | −2.57 (−15.35 to +10.36) |
| Surviving founder families | 1,000 | 3.31 | 2.91 | −0.40 (−0.67 to −0.13) |

There were fewer surviving founder families on average with adhesion at tick 1,000. This is an exploratory observation across several outcomes, with no correction for multiple comparisons. It does not establish that more adhesive families won. Two control populations and four populations with bonds went extinct. All remain in the analysis.

At tick 1,000, 97 of 128 adhesion-enabled worlds had at least one link and 93 had a link at least ten ticks old. The largest connected group at that snapshot contained five cells. The oldest active bond was 632 ticks old. These are measurements of physical attachment. We have yet to demonstrate a group reproducing as a unit.

## Mechanics and controls

- **Contact.** Cells are unit-mass disks of radius 0.30. A controller sets the target velocity from its heading and speed 0.60. Drag accelerates the disk towards that velocity with coefficient 3. The default integrator uses four substeps per tick, caps travel per substep and uses the shortest separation across periodic edges. Contacts split position corrections equally and cancel approaching normal velocity. The solver uses at most eight correction passes, so dense piles can retain some overlap. Pair detection uses quadratic space and time in the number of living cells.
- **Inheritance.** Each child inherits the parent's strength plus a normally distributed mutation with standard deviation 0.07, clipped to the range 0–1. The trait has a separate random stream. Both arms draw the same kinds of mutations and attachment trials. Once histories diverge, later draws need not correspond to the same individuals.
- **Attachment.** At birth, the smaller of the two strengths gives both the probability of a bond and the maximum fractional stretch. Rest length is one diameter. For example, strength 0.8 allows a centre distance of up to 1.08. Equal and opposite spring and damping forces act along the bond with coefficients 4 and 0.6. Excess stretch or the death of either endpoint ends a bond. Contact alone cannot form a new link.
- **Energy.** Each cell still receives its own share of consumed food and pays its own fixed tick cost. Bonds transfer no energy and confer no bonus. There is no additional energy charge for tension or maintenance. Any advantage must come through changed motion and resource access.
- **Recording.** `formed`, `ruptures` and `lost_to_death` are cumulative. `active_bonds` counts links at the endpoint. `persistent_bonds` counts the subset at least ten ticks old. `mean_ended_lifetime` excludes active bonds. `groups` and `largest_group` count connected components of two or more cells. `mean_strength` averages living cells and uses zero at extinction. Extinct runs stop early and retain their final tick.

We chose these parameters for a first simulation comparison. They have no physical calibration. We used Python 3.12.16 and NumPy 2.3.5. Other environments, resource distributions and bond mechanics could produce different outcomes.
