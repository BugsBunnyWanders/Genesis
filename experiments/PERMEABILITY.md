# Does a heritable sharing rate outperform a fixed 10%?

**Longer follow-up.** The [20,000-tick study](PERMEABILITY-20000.md) extends all 128 seeds and checks both starting rates against neutral mutations. The results below describe the original runs.

**We found no common sharing rate and no clear reproductive advantage after 1,000 ticks.** When founders started at 10%, living cells averaged 9.97% permeability. Starting at 30% yielded 30.28%. The ranges across surviving worlds did not overlap.

[Raw results](permeability.csv) · [Run a replay](../README.md#let-the-sharing-rate-evolve) · [Phase 2C control](SHARING.md)

![Distributions of mean permeability for worlds starting at 10% and 30%](permeability.svg)

## What evolved?

We ran three worlds for each of 128 seeds. The first used a fixed 10% rate. The second started at 10% and allowed mutations. A third started at 30% with identical mutation rules to test whether both starting values led to the same outcome. Each world began with 60 cells. A world contributes one mean to the rate summaries, regardless of population size.

| Founders | Mean at tick 500 | Mean at tick 1,000 | Middle 80% of world means at tick 1,000 | Surviving worlds |
| --- | ---: | ---: | ---: | ---: |
| Fixed 10% | 10.00% | 10.00% | 10.00–10.00% | 126 |
| Mutable from 10% | 10.06% | 9.97% | 7.02–13.39% | 124 |
| Mutable from 30% | 30.04% | 30.28% | 26.80–33.40% | 125 |

At tick 1,000, the 10% starting population had a mean maximum living generation depth of 9.6. This is a short evolutionary history. The 9.97% estimate alone gives little reason to call 10% optimal.

### How much energy crossed the bonds?

The two cells in a bond must both allow energy through. We use the **lower** of their two permeability values. A 6% cell and a 20% cell connected only to each other exchange 6% of their available energy difference per tick. For cells with more links, we divide that rate by the larger endpoint degree, as in Phase 2C. All links update simultaneously, and the learning reward still depends on the cell's own food intake and costs.

| Measurement at tick 1,000 | Fixed 10% | Mutable from 10% | Mutable from 30% |
| --- | ---: | ---: | ---: |
| Mean inherited trait among living cells | 10.00% | 9.97% | 30.28% |
| Mean rate allowed by active bonds, before the degree adjustment | 10.00% | 9.19% | 29.06% |
| Realised fraction of available energy differences transferred over the run | 8.56% | 7.09% | 24.27% |

The realised fraction divides cumulative gross energy moved by the sum of absolute available energy differences over all link-ticks. For example, the fixed 10% setting can move less than 10% because a cell may have multiple neighbours. In the mutable treatment, mismatched membranes can reduce it further.

Worlds without living cells have no current trait mean. Worlds without active bonds have no current bond rate. The bond-rate row includes 95, 85 and 91 worlds respectively. Each treatment had 127 worlds with nonzero cumulative energy differences. Blanks in the CSV represent undefined quantities.

## Did descendants benefit?

The primary comparison starts both populations at 10%. We subtract the fixed result from the mutable result within each seed. At 1,000 ticks the mutable world had more living descendants in 57 pairs, fewer in 61 and the same number in 10. Counts exclude surviving founders. All 128 pairs contribute, including extinct populations at zero.

| Outcome per world | Fixed 10% | Mutable from 10% | Paired change (95% interval) |
| --- | ---: | ---: | ---: |
| Living descendants at tick 500 | 52.26 | 51.21 | −1.05 (−3.41 to +1.29) |
| Living descendants at tick 1,000 | 87.19 | 85.53 | −1.66 (−5.45 to +2.08) |
| Births by tick 1,000 | 230.28 | 229.66 | −0.63 (−8.43 to +7.20) |
| Surviving families at tick 1,000 | 3.07 | 3.10 | +0.03 (−0.22 to +0.28) |

The interval for living descendants includes both a disadvantage and a benefit. The lower realised energy transfer was more consistent, averaging 1.47 percentage points below the control (95% interval −1.80 to −1.16). This change in flow alone does not demonstrate better survival or reproduction.

## Do more generations change the result?

We [extended seeds 0–15](permeability-long.csv) to tick 4,000. Their tick 1,000 rows reproduce the original experiment exactly. These are repeated observations of a smaller subset. All 16 populations in each treatment survived the extension.

| Tick | Permeability from 10% | Permeability from 30% | Living descendants, fixed 10% | Living descendants, mutable from 10% |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 9.58% | 30.75% | 93.00 | 87.81 |
| 2,000 | 9.65% | 30.53% | 110.94 | 110.69 |
| 4,000 | 10.81% | 31.26% | 121.25 | 126.75 |

By tick 4,000, the deepest living generation averaged 29.1 in the mutable 10% treatment. The 30% starting population still had higher mean permeability in every pair. The mutable 10% populations had more living descendants than the fixed controls in 11 of 16 worlds. Their mean advantage of 5.50 descendants has a wide 95% interval of −0.63 to +14.56. This is an exploratory result. It leaves open whether a larger, longer study would show a reproducible benefit.

## How inheritance and the controls work

- **Mutation.** Each newborn copies its parent's permeability and adds an independent, zero-mean Gaussian change with a standard deviation of 2.5 percentage points. Values are clipped to 0–50%. This is a modelling choice. A closed membrane blocks exchange. The upper bound prevents an isolated pair from transferring more than half its difference in one step. Parents keep their own values.
- **Controls.** The mutation stream is separate from movement, brain and adhesion draws. The fixed worlds reproduced the archived 10% results at both checkpoints. Once populations diverge, later random draws can reach different cells. The 30% starting condition tests sensitivity to the founder value. It has no separate fixed 30% control.
- **Neutral comparison.** Clipping near zero can raise the average even without selection. We tracked 128 independent copies of the same mutating trait along each fixed world's family tree. These copies never influence energy or movement. Among the 123 pairs with survivors on both sides, mean permeability differed from this neutral reference by −0.18 percentage points (95% interval −0.61 to +0.23). This is a check for drift and boundary effects, with the limitation that the two populations can develop different family trees.
- **Uncertainty.** The report resamples whole matched seeds 10,000 times with bootstrap seed 2026. Intervals use the 2.5th and 97.5th percentiles of the resampled means. Percentiles across worlds describe variability between populations. Successive checkpoints follow the same trajectories.

## Reproduce the results

```sh
python -m genesis.permeability --seeds 128 --workers 4 --ticks 500 1000 --csv runs/permeability.csv
python -m genesis.permeability --seeds 16 --workers 4 --ticks 1000 2000 4000 --csv runs/permeability-long.csv
python -m genesis.permeability --summarize experiments/permeability.csv
python -m genesis.permeability --summarize experiments/permeability-long.csv
```

The first two commands run the simulations. The final two recompute summaries from the saved CSV files. Reference runs used Python 3.12.16 and NumPy 2.3.5. Each row records the seed, requested checkpoint, treatment, actual last tick, population outcomes and rate measurements. After extinction, the last tick remains fixed at later checkpoints.
