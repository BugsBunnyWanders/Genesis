# Do larger connected colonies benefit from energy sharing?

**Larger groups formed, but we found no clear advantage from sharing.** On the richer map, allowing bonds to stretch farther increased the average peak group from 3.57 to 8.39 cells with fixed 10% sharing. Only 27 of 128 populations in that combined setup survived to tick 20,000. The biggest constraint was how little of the food the cells actually reached.

[All 9,984 observations](colonies.csv) · [Analysis code](../genesis/colonies.py) · [Replay instructions](../README.md#watch-a-colony-feed) · [Genesis Prime](../PLAN.md#genesis-prime)

![Six conditions compared by mean peak group size, surviving worlds and mean living descendants. The original map with more stretch produced the largest groups.](colonies.svg)

## Did the changes produce larger groups?

The first four rows use the same fixed 10% sharing rate. The last two keep both changes and vary only the sharing rule. Each row includes the same 128 seeds. The peak is the largest group sampled during a run. Survival and living descendants are measured at tick 20,000.

| Food map | Bond extension limit | Sharing | Mean peak | Record | Worlds alive | Mean living descendants |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Original | 1× | Fixed 10% | 6.30 | 9 | 111 | 107.89 |
| Richer | 1× | Fixed 10% | 3.57 | 10 | 35 | 23.92 |
| Original | 2.5× | Fixed 10% | 14.96 | 32 | 95 | 90.35 |
| Richer | 2.5× | Fixed 10% | 8.39 | 22 | 27 | 17.45 |
| Richer | 2.5× | None | 9.91 | 24 | 34 | 18.86 |
| Richer | 2.5× | Mutable | 8.79 | 22 | 29 | 16.06 |

With fixed sharing, the extra stretch increased mean peak size by **4.82 cells** on the richer map (paired 95% interval +3.69 to +5.96) and by **8.66** on the original map (+7.52 to +9.81). The record was 32 connected cells in seed 97 at tick 19,980 on the original map. That setup still averaged 17.54 fewer living descendants than the original control (−28.35 to −6.69).

The larger groups often had unequal access to food. With both changes and fixed sharing, 69 worlds had a sampled group of at least four cells and 66 had at least one uneven meal. Across all 256,000 scheduled checks, 49,848 found a group that large. Of those, **45,558 (91.4%)** found one where only some members ate. On this same map with the usual bonds, uneven meals occurred in 3.42% of all checks, compared with 17.80% with extra stretch.

In the [example replay](../README.md#watch-a-colony-feed), pause at tick 590. Five of twenty connected cells ate directly in the right panel. The colony crosses the top and bottom edges of the wrapping world. Seed 34 was chosen to show this behaviour.

## Did sharing pay off?

These comparisons all use the richer map and extra stretch. Positive numbers favour the first rule. Values in parentheses are paired 95% bootstrap intervals. Differences are computed before rounding.

| Sharing rules compared | Living descendants at tick 20,000 | Mean over ticks 16,001–20,000 | More / fewer / tied seeds at endpoint |
| --- | ---: | ---: | ---: |
| Fixed 10% minus none | −1.41 (−7.61 to +4.77) | −1.60 (−7.91 to +4.59) | 15 / 26 / 87 |
| Mutable minus fixed 10% | −1.38 (−6.47 to +3.53) | −0.88 (−5.75 to +3.90) | 16 / 17 / 95 |
| Mutable minus none | −2.80 (−10.23 to +4.40) | −2.47 (−9.94 to +4.79) | 20 / 21 / 87 |

All intervals include zero. Both populations went extinct in 86 pairs for fixed versus none and 93 pairs for mutable versus fixed. Only 19 and 21 pairs, respectively, had two surviving populations. The comparisons leave room for both benefit and harm.

**Individual cells did benefit.** Fixed sharing rescued a depleted cell 3,942 times across the combined worlds. It also pushed a cell below the division threshold 12,962 times. A cell can experience either event repeatedly. A delay may last just one tick. These counts cannot be subtracted to predict reproductive success.

Among the 29 surviving mutable populations, mean permeability averaged **13.94%**, with individual world means ranging from 0.48% to 34.50%. The average does not establish an optimal rate. All populations started at 10%, and this experiment had no neutral mutation control. The [earlier study](PERMEABILITY-20000.md) explores those controls.

## Why were the richer patches difficult to survive?

Before the first patch went dry, all worlds were still alive. The populations on the richer map had already eaten **57% less**. We replayed the first 200 ticks with the original bonds and fixed sharing to count food intake directly.

| Mean through tick 200 | Original map | Richer map |
| --- | ---: | ---: |
| Founders that ate at least once, out of 60 | 38.02 | 27.93 |
| Food eaten by the whole population | 540.68 | 232.06 |
| Living descendants at tick 200 | 22.63 | 6.91 |

Fewer founders reached food in time. Even when a cell found a richer patch, each cell could still take only one unit per tick. Fewer feeding tiles, the local storage cap and the smaller number of descendants could all reduce total intake. These runs cannot separate their contributions.

By tick 500, after three shortages, the original map still had 127 living populations. The richer map had 86 with standard bonds and 75 with extra stretch. Many worlds died before a large group could benefit from sharing.

## What should we test next?

The [three-way follow-up](STRONG-BONDS.md) repeats all three sharing rules on the original 16-patch map with the 2.5× extension limit. That condition generated the largest groups and left 95 worlds alive under fixed sharing. It offers more opportunities to test sharing after groups form. To study the map separately, hold patch count and supply fixed while changing spacing.

These groups grow by cell division and can fall apart. A large peak alone cannot tell us whether a group can reproduce its organisation across generations. That remains a [separate milestone](../PLAN.md#evidence-for-the-milestone).

## What changed in the simulation?

Each seed from 0 through 127 starts six separate worlds with the same 60 founders. We held fixed 10% sharing constant in a two-by-two comparison of patch layout and bond extension. We then repeated the combined condition with sharing disabled and with evolving permeability. The same seed matches initial positions, controllers, cell traits and random streams. Later draws can differ as births and deaths change.

- **Food.** On the original 48 × 48 wrapping grid, 16 randomly placed patches each receive 0.54 units per normal tick. The richer map picks eight of nine grid squares, jitters their centres and translates the whole pattern. Centres stay at least 12 units apart, including across edges. Each of the eight patches receives 1.08 units per normal tick. Both maps start with 128 units and schedule 8.64 units of input per tick.
- **Shortages.** The [rotating food cycle](CYCLING-FOOD.md) starts at tick 201. A quarter of the patches lose their stock for 60 ticks, followed by 40 ticks of refill across all patches. Other patches receive the missing input during the outage. Local storage is capped at five units per tile. The amount eaten can differ even when scheduled input matches.
- **Bonds.** We multiplied the allowed extension beyond a cell diameter by 2.5, including after division. The spring forces, attachment probability, inherited adhesion and death rules stay the same. Cells can pull apart. There is no reward for being in a group.
- **Sharing.** Energy moves along existing bonds from larger to smaller reserves. Multiple neighbours limit the flow. In the mutable condition all founders start at 10%. Each newborn inherits its parent's rate plus a Gaussian change with standard deviation 2.5 percentage points, bounded to 0–50%. The lower rate at either end limits exchange.

## How to interpret the counts

- **Performance.** The main outcome is the number of living descendants, excluding founders, at tick 20,000. Every seed counts. An extinct world contributes zero thereafter. For the last ten food rotations, subtract the cumulative `descendant_ticks` at tick 16,000 from the total at 20,000 and divide by 4,000.
- **Connected groups.** Every tenth tick we trace real bonds after feeding and before sharing, death or division. `peak` is the largest group seen so far, or zero if none was observed. Brief groups between samples can be missed. `largest_group` records the group size at the end of the checkpoint tick, after division. These measures need not agree.
- **Uneven meals.** Count a sample once if any group of four or more has some members that ate and others that received no direct food. An unfed cell can still have reserves. Frequencies use all scheduled samples, including zeros after extinction.
- **Uncertainty.** Subtract paired outcomes within each seed. Each 95% interval covers the middle 95% of 10,000 bootstrap means, resampling whole seeds with replacement using seed 2026. The two main comparisons are fixed sharing versus no sharing and mutable versus fixed sharing in the combined setup. Intervals are per comparison. Checkpoints from one world are repeated observations.
- **Scope.** We first checked whether larger groups could form in eight seeds over 2,000 ticks. All eight remained in the batch. The food change bundles patch count, spacing and richness. The bond change tests a different rupture threshold. Neither directly assigns a group size. Separate populations test performance under these rules. Demonstrating selection within a mixed population or inheritance of group structure would require further experiments.

## Reproduce the experiment

[Install Genesis](../README.md#run-the-first-experiment) and run the following from the repository root. The commands analyse the archive, rerun the experiment and generate the example replay, respectively.

```sh
python -m genesis.colonies --summarize experiments/colonies.csv
python -m genesis.colonies --seeds 128 --workers 4 --csv runs/colonies.csv
python -m genesis --seed 34 --ticks 1000 --cycling-food --rich-patches --colony-bonds --sharing --compare --replay runs/colonies.html
```

The archive has 13 checkpoints for each of 768 worlds. The `checkpoint` column is the scheduled tick. The `tick` column stops at extinction. Python 3.12.16 and NumPy 2.3.5 were used for the reference runs. We used local compiled versions of movement, collision and diffusion for the batch, saving state at 4,000 and 12,000 ticks. The normal NumPy implementation independently reproduced all recorded fields at the first three checkpoints for seed 42 in all six conditions and all 13 checkpoints for seed 2 in the three combined conditions. All 1,664 original-control rows matched the shared fields in the earlier cycling-food archive.

### Check early access to food

This additional diagnostic measures how many founders ever found food and how much the entire population ate through tick 200, before the first shortage. It can be rerun with the standard simulator.

```python
import numpy as np
from genesis.colonies import CONDITIONS
from genesis.world import World


def early_access(seed, name):
    world = World(seed, CONDITIONS[name])
    found = set()
    consumed = 0.0

    def record(w, food):
        nonlocal consumed
        found.update(w.ids[(w.ids < w.rules.founders) & (food > 0)])
        consumed += food.sum()

    for _ in range(200):
        world.step(record)
    return len(found), consumed


for name in ("standard", "rich"):
    print(name, np.mean([early_access(seed, name) for seed in range(128)], axis=0))
```
