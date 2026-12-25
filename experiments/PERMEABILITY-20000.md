# Did evolving permeability beat fixed 10% sharing?

**No. At tick 20,000, mutable populations that started at 10% averaged 6.37 fewer living descendants than fixed controls.** The two starting rates moved closer, but they were still about ten percentage points apart. Neutral markers followed nearly the same path. We found no evidence for one preferred permeability in this environment.

[All 4,608 observations](permeability-20000.csv) · [Original experiment](PERMEABILITY.md) · [Analysis code](../genesis/permeability.py)

The [cycling-food follow-up](CYCLING-FOOD.md) uses the same 128 seeds to test whether recurring local shortages change this outcome.

![Mean permeability follows the neutral markers. The change in living descendants favours fixed 10% sharing over the later checkpoints.](permeability-20000.svg)

## Did the rates converge?

We ran three worlds for each seed from 0 through 127, stopping at 20,000 ticks or extinction. This gave 7,433,684 simulated ticks across 384 worlds. In surviving populations that started at 10% and could mutate, the deepest living generation averaged 95.6 parent-child steps by the end.

| Tick | Mutable from 10% | Neutral from 10% | Mutable from 30% | Neutral from 30% |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 9.97% | 10.14% | 30.28% | 29.96% |
| 4,000 | 11.49% | 11.61% | 30.37% | 29.71% |
| 8,000 | 13.30% | 13.57% | 29.98% | 29.19% |
| 12,000 | 14.86% | 15.12% | 28.71% | 28.72% |
| 16,000 | 16.76% | 16.30% | 28.62% | 28.27% |
| 20,000 | **17.73%** | **17.16%** | **28.05%** | **27.92%** |

Among the **119 seeds where all three populations survived**, the gap between the two evolving rates fell from 20 to **10.09 percentage points** (95% interval 8.41 to 11.79). The 30% group still had higher permeability in 101 of those pairs. The table averages each column over its own survivors, so subtracting the columns gives a slightly different result.

How much of the narrowing required selection? The neutral markers carry the same mutations and bounds, but never affect the cells. Their gap on those same seeds was **10.71 points**. The difference between the observed and neutral gaps was −0.61 points (95% interval −2.36 to +1.11). The observed movement is consistent with mutation and drift under the existing bounds. It does not establish an optimum.

Individual populations varied considerably. The middle 80% of final world means spanned 11.42–25.18% from the 10% start and 17.21–37.79% from the 30% start.

## Did the cells leave more descendants?

We counted living cells born during the run. Extinct worlds contribute zero. Each row compares the same 128 matched pairs, including extinct populations.

| Tick | Fixed 10% | Mutable from 10% | Paired change | 95% interval |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 87.19 | 85.53 | −1.66 | −5.45 to +2.08 |
| 4,000 | 123.78 | 119.97 | −3.81 | −9.23 to +0.84 |
| 8,000 | 129.21 | 123.18 | −6.03 | −11.13 to −1.73 |
| 12,000 | 129.40 | 124.10 | −5.30 | −10.32 to −1.01 |
| 16,000 | 130.02 | 124.50 | −5.52 | −10.53 to −1.27 |
| 20,000 | **130.18** | **123.81** | **−6.37** | **−11.37 to −2.18** |

The earlier 16-seed pilot showed a gain of 5.50 descendants at tick 4,000. That result reversed when we included all 128 seeds. At tick 20,000 the mutable group won 49 pairs, lost 66 and tied 13. Averaging the six checkpoints from tick 10,000 through 20,000 inside each seed gave a similar difference of **−5.79 descendants** (95% interval −10.68 to −1.67).

### Five early extinctions explain most of the gap

- **Both survived in 121 pairs.** Fixed populations averaged 132.24 descendants and mutable populations 130.98. The paired change was −1.26 (95% interval −2.78 to +0.12). This subset is descriptive because it excludes the cases where survival differed.
- **Only the fixed control survived in five pairs.** The mutable populations on seeds 22, 56, 77, 119 and 121 went extinct by tick 2,484. Their controls had 662 living descendants in total at tick 20,000. Those five pairs account for 5.17 of the 6.37 missing descendants per world, about 81%.
- **Both went extinct in two pairs.** No seed had only the mutable population survive. Overall, 126 fixed and 121 mutable populations survived. With just five pairs differing in survival, the size of an extinction effect is uncertain.

This experiment measures population outcomes in separate matched worlds. It cannot determine whether a low-permeability mutant would outcompete a high-permeability neighbour in the same world. It also does not show that 10% is the best fixed setting.

### How much energy actually moved?

| At tick 20,000 | Fixed 10% | Mutable from 10% | Mutable from 30% |
| --- | ---: | ---: | ---: |
| Surviving worlds | 126 | 121 | 124 |
| Mean permeability among living cells | 10.00% | 17.73% | 28.05% |
| Fraction of available energy differences transferred over the run | 7.47% | 6.70% | 17.38% |
| Living descendants per world | 130.18 | 123.81 | 126.80 |

A higher average membrane permeability can coexist with less energy transferred. Each bond is limited by the less permeable cell and by the number of links. The transfer fraction sums gross energy moved over the entire run and divides it by the sum of available energy differences across all bonds and ticks in that world. The final permeability is a snapshot. All 128 worlds per group had a defined cumulative transfer fraction.

## How to read these comparisons

- **Same starting conditions.** Each seed sets up three worlds with the same food patches and 60 founders. The main comparison starts both populations at 10% and enables mutation in one. The third population starts at 30% to test sensitivity to the starting value. Comparing this third population directly to fixed 10% changes two things at once.
- **Inheritance.** During division the child inherits the parent's permeability plus a zero-mean Gaussian change with a standard deviation of 2.5 percentage points, clipped to 0–50%. The parent keeps its value. Each bond uses the lower endpoint value and divides it by the larger number of links at either endpoint.
- **Neutral markers.** In each fixed world, 128 independent mutation histories run along the real parent-child tree, each applied to both starting values. They never affect energy, motion or reproduction. Clipping alone can pull the two averages closer over time. The markers and the evolving populations have different family trees, so this is an approximate check for selection.
- **Denominators.** A world's permeability averages over its living cells. World means get equal weight. Rates are undefined after extinction, while extinct worlds have zero descendants. A paired gap uses only seeds where both rates exist. The comparison with the neutral gap requires all three populations to survive.
- **Uncertainty.** We took differences within each seed and resampled whole seeds 10,000 times with random seed 2026. Intervals are the 2.5th and 97.5th percentiles of bootstrap means. Checkpoints follow the same populations. Each interval describes a single comparison. The primary endpoint is the change in living descendants at tick 20,000.

## Reproduce the experiment

From the repository root, [install Genesis](../README.md#run-the-first-experiment) and run either command. The first analyses the saved rows. The second regenerates all 384 worlds using the standard simulator. The latter is compute-intensive.

```sh
python -m genesis.permeability --summarize experiments/permeability-20000.csv
python -m genesis.permeability --seeds 128 --workers 4 \
  --ticks 500 1000 2000 4000 6000 8000 10000 12000 14000 16000 18000 20000 \
  --csv runs/permeability-20000.csv
```

To check the late average, average the six paired differences inside each seed before resampling.

```python
import csv
from collections import defaultdict
from statistics import mean
from genesis.permeability import distribution

late = defaultdict(dict)
with open("experiments/permeability-20000.csv", newline="") as source:
    for row in csv.DictReader(source):
        tick = int(row["checkpoint"])
        if tick >= 10000 and float(row["start"]) == 0.10:
            late[row["seed"]][tick, int(row["evolving"])] = int(row["descendants"])
ticks = range(10000, 20001, 2000)
print(distribution(mean(d[t, 1] - d[t, 0] for t in ticks) for d in late.values()))
```

Reference environment used Python 3.12.16 and NumPy 2.3.5. For this batch we accelerated collision handling, motion and diffusion with local compiled routines and saved simulation state at ticks 4,000 and 12,000. The repository command uses the original NumPy routines. All previously recorded fields matched the [768 short-run rows](permeability.csv) and [144 rows from the earlier extension](permeability-long.csv). An independent NumPy run of seed 42 matched all 36 rows across the three conditions through tick 20,000, byte for byte.
