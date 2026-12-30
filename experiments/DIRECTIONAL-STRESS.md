# Phase 4A · Does a fixed radiation direction favour division of labour?

**The pilot found no clear advantage for specialisation under fixed radiation.** At tick 6,000, populations that could form bonds averaged 25.88 living descendants with regulated allocation and 26.75 with balanced allocation. Three of eight worlds retained prey in each treatment. A fixed direction also left considerable variation in which member of a bonded pair took the larger dose.

[Pilot data](directional-stress-pilot.csv) · [Study code](../genesis/directional_stress.py) · [Replay](../README.md#compare-radiation-directions) · [Phase 4 pilot](SPECIALISATION.md) · [Shielding mechanics](SHIELDING.md)

## What changed

We ran all six Phase 4 populations in each of three environments for seeds 0–7. Each seed contributed 18 worlds, giving 144 worlds and 864 observations over six checkpoints. The settings match the earlier [Phase 4 pilot](SPECIALISATION.md), including wide physical mouths (radius 0.75), cycling food, motion sensing, local signals, full learning and breakable bonds with 2.5× stretch tolerance. Energy sharing and injury were off.

- **Off** reproduces Phase 4 without radiation.
- **Changing** uses the existing geometric shielding rule. The direction is drawn uniformly for each pulse.
- **Fixed** uses the first direction drawn for that seed on every pulse. This matches the changing world through tick 399. The second pulse at tick 400 is the first opportunity to diverge.

Pulses start at tick 251 and recur every 149 ticks. An unobstructed cell loses two energy units. Any nearby cell in the path can reduce that loss, including an unrelated or unbonded neighbour. Radiation affects prey. The existing hunters enter at tick 1,001 if prey remain. Nothing tells a cell its place in a colony or rewards it for shielding another.

## Population outcomes

Each entry gives **mean living descendants per seed** followed by the **number of worlds with surviving prey out of eight** at tick 6,000. Founders are excluded from descendant counts. Extinct worlds contribute zero.

| Allocation | Bonds | Off | Changing | Fixed |
| --- | --- | ---: | ---: | ---: |
| Balanced | Disabled | 42.38 (5) | 40.50 (6) | 37.00 (5) |
| Inherited | Disabled | 66.25 (6) | 35.13 (3) | 28.75 (4) |
| Regulated | Disabled | 86.38 (8) | 23.50 (3) | 34.25 (3) |
| Balanced | Enabled | 82.75 (6) | 42.63 (4) | 26.75 (3) |
| Inherited | Enabled | 32.00 (6) | 5.38 (1) | 3.63 (1) |
| Regulated | Enabled | 57.13 (5) | 34.38 (4) | 25.88 (3) |

With fixed radiation, allowing bonds changed mean descendants by −10.25 for balanced cells, −25.13 for inherited cells and −8.38 for regulated cells. None of the three estimates favoured adhesion. Under either radiation schedule no colony lineage completed two consecutive successful splits using the [100-tick follow-up](REPRODUCTION.md). The no-radiation control had one such world each for balanced and regulated cells.

### Did fixing the direction make specialisation more valuable in groups?

First subtract balanced from specialised populations within each seed, separately with and without adhesion. Subtract the independent-cell effect from the adhesion-enabled effect to estimate the additional benefit associated with bonding. Finally compare that additional benefit between fixed and changing directions. This separates the role of direction from the general effect of adding radiation.

| Difference in living descendants | Inherited | Regulated |
| --- | ---: | ---: |
| Fixed, bonds enabled | −23.13 [−55.63, +3.63] | −0.88 [−10.00, +9.25] |
| Fixed, bonds disabled | −8.25 [−35.25, +22.50] | −2.75 [−43.00, +36.25] |
| Additional benefit with bonds, fixed | −14.88 [−47.25, +14.00] | +1.88 [−45.13, +49.63] |
| Additional benefit with bonds, changing | −31.88 [−65.38, −3.25] | +8.75 [−7.88, +27.88] |
| **Fixed minus changing, additional benefit** | **+17.00 [−10.63, +42.13]** | **−6.88 [−46.88, +34.38]** |

The positive estimate for inherited cells reflects a smaller disadvantage under fixed exposure. The intervals on the final comparison allow either benefit or harm for both modes. Brackets show pointwise 95% bootstrap intervals from 10,000 resamples of whole seeds with bootstrap seed 2026. With eight seeds and multiple comparisons, all effects are exploratory.

## Did the same cell stay exposed?

For each bond present at two successive pulses, compare the doses received by its two permanent cell IDs. Exclude ties at either pulse. A pair counts as consistent when the same endpoint takes the higher dose twice. Turning, motion and other neighbours can all change this ordering. It measures relative exposure at the two pulses, with no assumption about the intervening ticks.

| Regulated cells with bonds | Changing | Fixed |
| --- | ---: | ---: |
| Worlds with at least one comparable pair | 7 | 7 |
| Comparable pair observations | 861 | 90 |
| Same endpoint more exposed both times | 445 (51.7%) | 46 (51.1%) |
| Mean of the seven per-world percentages | 59.5% | 36.6% |
| Mean fraction of incoming energy loss blocked, all eight worlds | 14.3% | 11.6% |

The pooled counts give more weight to worlds with many long-lived bonds. The per-world means give the same weight to a world with one comparable pair and a world with hundreds. Under fixed exposure, 49 of the 90 observations came from one seed and two seeds contributed one each. Neither summary establishes more stable roles under fixed radiation.

For consistent pairs the tracker averages the exposed cell's allocation minus its neighbour's allocation across both pulse snapshots, before division. Under fixed radiation, the mean storage gap was −0.17 percentage points across the five regulated worlds with consistent pairs. Those 46 pair observations recorded 20 divisions on the more exposed side and 25 on the less exposed side, from the first pulse tick up to and excluding the second. A cell linked to several neighbours can contribute to several comparisons. These observations describe surviving bonds and cannot establish a reproductive role or a causal benefit.

## Reproduction and checks

```sh
python -m genesis.directional_stress --summarize experiments/directional-stress-pilot.csv
python -m genesis.directional_stress --seeds 8 --workers 8 --ticks 200 500 1000 2000 4000 6000 --csv runs/directional-stress-pilot.csv
```

Two runs on Apple silicon with Python 3.12.14 and NumPy 2.3.5 gave identical checkpoint files. All 288 no-radiation rows matched the earlier pilot on every shared numeric field. Checks covered population accounting, timing, dose bounds, trait budgets and predator energy across all 864 rows. A separate calculation reproduced all 1,404 paired estimates and intervals. The seed 3 replay matched the two corresponding tick 2,000 records on shared fields.

For a full study use `python -m genesis.directional_stress --seeds 128 --workers 8 --csv runs/directional-stress.csv`. This runs 2,304 worlds through tick 20,000 or extinction. The eight pilot seeds are part of that range.
