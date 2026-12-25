# Do recurring food shortages favour mutable permeability?

**We found no clear advantage over fixed 10% sharing.** Across 128 matched seeds, the mutable populations averaged 1.15 fewer living descendants at tick 20,000. The 95% paired bootstrap interval ranged from 8.66 fewer to 6.34 more. The small lead seen at tick 4,000 reversed by tick 16,000.

[All 3,328 observations](cycling-food.csv) · [Replay instructions](../README.md#rotate-food-shortages) · [Steady-food study](PERMEABILITY-20000.md) · [Analysis code](../genesis/permeability.py)

![The two populations follow similar trajectories. The interval for the cycling-food difference includes zero at every recorded checkpoint.](cycling-food.svg)

## What changed over 20,000 ticks?

The 256 new worlds ran for a combined 4,452,915 ticks, stopping at extinction or the time limit. Each pair used the same starting cells, patch locations and schedule. Both populations began with 10% permeability. Only one could pass on mutations in this trait.

| Tick | Fixed 10% descendants | Mutable descendants | Paired change | 95% interval |
| ---: | ---: | ---: | ---: | ---: |
| 500 | 36.30 | 36.07 | −0.23 | −2.31 to +1.89 |
| 4,000 | 95.94 | 97.82 | +1.88 | −4.60 to +8.29 |
| 8,000 | 103.57 | 104.45 | +0.88 | −5.93 to +7.87 |
| 12,000 | 106.02 | 106.64 | +0.62 | −6.45 to +7.68 |
| 16,000 | 106.96 | 106.38 | −0.59 | −7.46 to +6.52 |
| 20,000 | **107.89** | **106.74** | **−1.15** | **−8.66 to +6.34** |

At the endpoint, the mutable population had more living descendants in **52** pairs, fewer in **59** and the same number in **17**. Fixed populations survived in 111 worlds and mutable populations in 109. In the 103 pairs where both survived, the difference was −0.37 descendants (95% interval −3.70 to +2.93). Only the fixed population survived in eight pairs, only the mutable population in six, and neither survived in eleven.

## Did sharing help specifically during shortages?

The endpoint falls at the end of a recovery period. We checked every tick of the final ten rotations to see whether a benefit during shortages had disappeared by the time of the snapshot.

| Phase | Ticks per world | Fixed 10% descendants | Mutable descendants | Paired change | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Four dry patches | 2,400 | 108.51 | 107.46 | −1.05 | −8.35 to +6.35 |
| All patches refilling | 1,600 | 108.69 | 107.66 | −1.03 | −8.36 to +6.36 |
| Combined | 4,000 | 108.58 | 107.54 | −1.04 | −8.35 to +6.35 |

The two phases show nearly identical differences. In this schedule, local shortages did not reveal a repeatable advantage for mutating the sharing rate.

## Did variability change the result compared with steady food?

| Environment at tick 20,000 | Fixed 10% | Mutable from 10% | Mutable minus fixed | Extinctions, fixed / mutable |
| --- | ---: | ---: | ---: | ---: |
| Steady food | 130.18 | 123.81 | −6.37 | 2 / 7 |
| Cycling food | 107.89 | 106.74 | −1.15 | 17 / 19 |

The estimated penalty for mutation shrank by **5.22 living descendants per world**. The 95% interval for that change spans −3.48 to +14.27. The data remain compatible with either direction. Shortages made survival harder for both groups, even though the amount of food scheduled for production stayed constant.

## What happened to permeability?

The mean inherited rate among surviving mutable worlds rose from 10% to **17.28%**. The middle 80% of world means ranged from 9.63% to 26.39%. Neutral markers with the same mutation rules averaged 17.66% across surviving fixed worlds. Those markers follow the fixed family trees without influencing the simulation. Among the 103 pairs where both worlds survived, the mutable rate differed from its neutral reference by −0.23 percentage points (95% interval −1.53 to +1.13). These results give little reason to infer selection for a specific rate.

The mutable worlds transferred **7.28%** of available energy differences across bonds over the entire run. The fixed worlds transferred **7.65%**. The lower permeability limits each bond, and multiple links divide capacity. A high final population mean need not imply greater cumulative transfer.

Seed 42 illustrates the danger of relying on one short replay. At tick 1,000 the mutable population led 44 to 35 in living descendants. By tick 20,000 the fixed population led 128 to 125.

## How the food cycle works

The first 200 ticks use the [steady environment](PERMEABILITY-20000.md). We keep the initial cell positions, food sites, controller, adhesion and mutation settings unchanged. The 16 randomly placed food sources are grouped by their original draw order. The schedule consumes no random numbers. Both worlds in a pair use the same groups even if their populations later diverge.

| Ticks | Food availability |
| --- | --- |
| 1–200 | All 16 patches refill normally. |
| 201–260 | Group 1 loses its stock and stops refilling. The other 12 patches divide the scheduled input. |
| 261–300 | Group 1 resumes normal refill. Stored food rebuilds gradually as cells continue to feed. |
| 301–600 | Groups 2, 3 and 4 each take one 60-tick outage and one 40-tick recovery in turn. |
| 601 onwards | Repeat the 400-tick rotation. |

Each patch covers its centre and four neighbouring tiles, including across the edges of the world. Where patches overlap, depletion removes only the inactive share of a tile's stock. A patch's scheduled input rises from 0.54 to 0.72 while three quarters of the patches are active. This keeps the nominal input at 8.64 energy units per tick. Removing stock, the five-unit storage cap and the locations of the cells all affect how much food is actually eaten. The experiment tests this particular redistribution and depletion schedule.

## What the comparisons measure

- **Primary outcome.** We subtract the number of living non-founder descendants in the fixed world from the number in its mutable partner at tick 20,000. All 128 pairs count, including extinct worlds at zero. Surviving pairs alone give a secondary, conditional comparison.
- **Timing.** The last ten rotations cover every tick from 16,001 through 20,000. The two cumulative descendant counts in the CSV let us reconstruct each phase by subtracting the values at tick 16,000. We divide by the full scheduled duration, including time after extinction.
- **Starting rates.** Founders in both groups start at 10%. Each mutable newborn inherits its parent's value plus a zero-mean Gaussian change with a standard deviation of 2.5 percentage points, clipped to 0–50%. Parents keep their values. This run targets the effect of permitting mutations. The earlier 30% starting condition was a separate test of convergence.
- **Uncertainty.** We resample matched seeds 10,000 times with bootstrap seed 2026. The bounds are the 2.5th and 97.5th percentiles of the mean differences. For the comparison across environments we first subtract the steady-food difference from the cycling-food difference within each seed. Each interval applies to one comparison. The snapshots are repeated observations of the same worlds.
- **Scope.** The two populations occupy separate worlds. This tests population performance under a specified schedule. Establishing whether a particular permeability spreads in direct competition would require a different experiment.

## Reproduce the experiment

[Install Genesis](../README.md#run-the-first-experiment) and run these commands from the repository root. The first analyses the archived results. The second regenerates all 256 cycling-food worlds. The third creates a side-by-side replay with **Next shortage** and **Next recovery** controls.

```sh
python -m genesis.permeability --summarize experiments/cycling-food.csv --steady experiments/permeability-20000.csv
python -m genesis.permeability --cycling-food --seeds 128 --workers 4 --steady experiments/permeability-20000.csv --csv runs/cycling-food.csv
python -m genesis --seed 42 --ticks 1000 --cycling-food --evolve-permeability --compare --replay runs/food.html
```

The CSV contains 13 checkpoints for each world, including tick 200 just before the first shortage. The chart compares the 12 checkpoints shared with the earlier study. The `checkpoint` column gives the requested tick, while `tick` stops advancing when a population goes extinct.

Reference runs used Python 3.12.16 and NumPy 2.3.5. The full batch used local compiled routines for motion, collisions and diffusion, with simulation state saved at ticks 4,000 and 12,000. The standard NumPy implementation independently reproduced every recorded field for seed 42 in both worlds at all 13 checkpoints.
