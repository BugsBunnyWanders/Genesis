# Phase 2C · Does energy sharing help bonded cells?

**No clear evolutionary advantage emerged at the 10% rate.** At tick 1,000, sharing produced more living descendants in 62 paired worlds, fewer in 61 and the same number in five. Families that began with stronger adhesion also showed no reliable reproductive benefit.

[500-tick data](sharing-500.csv) · [1,000-tick data](sharing-1000.csv) · [Reproduce both comparisons](../README.md#reproduce-the-comparisons) · [Watch the replay](../README.md#try-energy-sharing)

The [permeability follow-up](PERMEABILITY.md) lets the transfer rate evolve and uses these fixed-rate populations as controls.

## What we tested

For each seed from 0 to 127 we ran [Phase 2B](README.md) with adhesion alone and Phase 2C with the same adhesion mechanics plus energy exchange. We checked all 128 control rows at each time point against the original 2B data. Every previously recorded field matched. The starting environment, controllers, movement, mutations, bond mechanics and reward rule were identical. Once births or deaths differ, random draws can reach different cells.

The heritable trait is adhesion. In each world 30 founders start at strength 0.8 and 30 start at zero. Descendants can mutate. We set a single sharing rate for all intact bonds in a world to isolate what access to exchange changes. This experiment cannot tell us whether a heritable willingness to share would spread.

## Reproductive outcomes

Living descendants exclude any surviving founders. Family averages count every original founder, including those that left no living descendants. The family gap is the mean descendants per initially adhesive founder minus the mean per initially nonadhesive founder. A positive change in this gap would favour families that started more adhesive.

| Outcome | Tick | Adhesion alone | With sharing | Paired change (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| Living descendants per world | 500 | 49.88 | 52.26 | +2.38 (−0.98 to +5.60) |
| Living descendants per world | 1,000 | 86.25 | 87.19 | +0.94 (−4.29 to +5.95) |
| Family gap per founder | 500 | +0.032 | +0.018 | −0.014 (−0.195 to +0.169) |
| Family gap per founder | 1,000 | +0.130 | −0.155 | −0.285 (−0.633 to +0.069) |
| Living descendants per initially adhesive founder | 1,000 | 1.503 | 1.376 | −0.127 (−0.335 to +0.084) |
| Living descendants per initially nonadhesive founder | 1,000 | 1.372 | 1.530 | +0.158 (−0.024 to +0.340) |
| Living cells per world, including founders | 1,000 | 86.77 | 87.67 | +0.91 (−4.31 to +5.96) |
| Births per world | 1,000 | 227.16 | 230.28 | +3.13 (−8.62 to +14.31) |
| Surviving families per world | 1,000 | 2.91 | 3.07 | +0.16 (−0.12 to +0.43) |

We subtracted the control from the sharing result within each seed, then averaged before rounding. Intervals use the 2.5th and 97.5th percentiles of 10,000 bootstrap resamples of whole pairs with bootstrap seed 2026. The two snapshots use the same seeds. Four controls and two sharing worlds went extinct by tick 1,000. They remain in the analysis at zero living cells. We kept seed 72, where no transfer occurred.

The slight increase in total descendants and the decrease in the family gap both have intervals spanning zero. These results are compatible with benefit or harm in this environment.

## How transfers work

Each tick, cells forage and pay their own energy cost. The learning reward stays equal to individual intake minus cost. Sharing then takes place before death and division. A newly formed bond starts participating on the next tick. A broken bond cannot transfer energy.

1. Take a single snapshot of energy balances. Available energy is the positive part of the balance. An exhausted cell retains its deficit and must repay it to survive.
2. For each intact link, move `rate × difference in available energy / larger endpoint degree` from the richer cell to the poorer cell. Degree counts the cell's current bonds. For an isolated pair with 10 and 2 units, the default 0.10 rate moves 0.8 units.
3. Apply all debits and credits together. A cell can give at most the configured fraction of its available energy across all neighbours. Energy received this tick can fund another transfer only on a later tick. Total energy is conserved across each connected group. There is no bonus or transfer fee.

## Why a rescue can be short-lived

At tick 741 in seed 2, cell 178 sent its offspring, cell 182, about 0.0155 units. The recipient ended that tick with about 0.003 units and died on tick 742. This seed was chosen to illustrate the mechanism. Its population result is unusually favourable to sharing.

Across the 128 sharing worlds at tick 1,000, the counters recorded the following events.

- **18,033.37 units moved** across 127 worlds. The `transferred` counter sums gross transfers once per link. The same energy can move again later.
- **8 immediate rescues** in seven worlds. The `rescues` counter records a cell going from zero or below to a positive balance in one exchange step.
- **1,157 division delays** in 114 worlds. The `deferred_divisions` counter records a cell that reached 12 units before exchange and fell below the threshold after giving energy.

These last two counters measure threshold crossings. Earlier transfers may have prevented a cell from getting close to zero, and a cell that misses division can divide later. Neither count measures the net number of lives saved or births lost. The paired descendant counts address that longer-term question.
