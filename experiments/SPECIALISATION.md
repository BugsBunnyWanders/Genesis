# Phase 4 · Can cells in a colony develop different capabilities?

**The pilot produced different trait allocations within bonded groups. Whether these differences help the group is still open.** We tested the mechanics in 48 worlds over 6,000 ticks. Each comparison has only eight seed pairs. These runs are a check of the implementation, and cannot establish division of labour or an evolutionary advantage.

[Cell traits](../genesis/traits.py) · [Experiment runner](../genesis/specialisation.py) · [Pilot checkpoints](specialisation-pilot.csv) · [Physical ingestion baseline](INGESTION-PREDATION.md)

## What the cell inherits

All founders put 20% of a fixed capacity into each of five functions. Every cell has the same total capacity, independent of its role, neighbours or family. Investing more in one function leaves less for the others. There is no reward for being different or for bonding.

- **Balanced** uses the unchanged Phase 3D rules. This remains the default.
- **Inherited** uses five mutable preferences. The resulting allocation remains constant over a cell's lifetime.
- **Regulated** adds an inherited weight from each recurrent unit to each preference. A cell adds the weighted sum of its previous memory to each preference and normalises the five scores with a softmax. Two cells can therefore express the same genes differently. The expressions computed at the end of a tick take effect on the next tick.

Only newborns receive mutations. They inherit the parent's genes with independent Gaussian perturbations of standard deviation 0.07 and start with fresh memory. Both mutable modes draw identical mutations when their birth histories match. The inherited mode ignores the memory weights. A separate random stream keeps the original movement, controller and adhesion streams intact.

## Trade-offs

For a fraction `p` of the total capacity, the corresponding multiplier is `0.8 + p`. Equal allocation reproduces the original mechanics. The fixed budget is the cost of allocation. Basal metabolism, food supply and the learning reward are unchanged.

| Function | Effect of investing more |
| --- | --- |
| Sensitivity | Amplifies the existing local chemical and movement readings. The sensing range stays fixed. |
| Conductivity | Increases the outgoing local signal before saturation. It cannot create a signal from zero input or extend the broadcast range. |
| Contractility | Shortens a bond's preferred length. The spring pulls the endpoints together and disk collisions still constrain contact. |
| Rigidity | Increases spring stiffness and the force required to sever a crossing tether during ingestion. |
| Storage | Raises the energy threshold for division, letting a cell hold more before it splits. The two daughters still share the existing balance equally. |

For each link we average the two endpoint multipliers for each mechanical function. The preferred length is the cell diameter times `1 − 0.5 × (contractility − 1)`. Rupture still uses the existing geometric stretch limit. The division threshold is the original 12 energy units times the storage multiplier. Cells sense energy relative to their current threshold. Optional conditional sharing uses each donor's own capacity for the reserve and each recipient's for the cutoff. Storage creates no energy.

These are first modelling choices. Conductivity represents local broadcast gain, contractility acts on bonds and storage regulates division timing. No cell has a predefined job.

## Pilot

Seeds 0–7 each ran all three allocation modes with and without adhesion. Every world used the Phase 3D wide physical mouth (radius 0.75), 60 founders, 16 cycling food patches, 2.5× stretch tolerance, local signals, motion sensing and four recurrent units with lifetime learning. Energy sharing and injury were off. Hunters entered at tick 1,001 if prey were still alive.

| Allocation | Bonds allowed | Worlds alive out of 8 | Mean descendants | Mean total prey energy | Successful splits | Worlds with repeated splits |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Balanced | No | 5 | 42.38 | 266.83 | 0 | 0 |
| Inherited | No | 6 | 66.25 | 381.72 | 0 | 0 |
| Regulated | No | 8 | 86.38 | 474.11 | 0 | 0 |
| Balanced | Yes | 6 | 82.75 | 486.93 | 10 | 1 |
| Inherited | Yes | 6 | 32.00 | 200.82 | 1 | 0 |
| Regulated | Yes | 5 | 57.13 | 347.50 | 3 | 1 |

At tick 6,000, regulated cells with access to bonds averaged 25.63 fewer descendants than balanced cells with the same access. The paired 95% interval was −86.63 to +42.50. Without bonds the estimated change was +44.00 [−0.75, +88.63]. Subtracting the independent effect from the bonded effect gave −69.63 [−146.63, +10.50]. Each interval uses 10,000 resamples of the eight whole seeds. More seeds and a longer horizon are needed to assess fitness reliably.

The runner compares each pair of modes within each seed. It also measures the change in the advantage of allowing bonds. This controls for benefits that arise in independent cells too. Because storage changes division timing, we report total living prey energy alongside descendant counts and survival. Extinct populations contribute zero to all three. [Successful and repeated splits](REPRODUCTION.md) use the existing 100-tick follow-up.

### How much did cells differ?

For each cell, half the sum of the absolute differences between two allocation vectors measures the fraction of the budget that would need to move to make the vectors equal. The `allocation_change` column compares living cells against equal allocation. The `within_colony` column compares each attached cell against its own connected group's current mean. Each attached cell has equal weight within a world. A world with no bonds has no within-colony measurement. Missing measurements are excluded from the diversity averages.

| Allocation with bonds allowed | Worlds with active bonds at tick 6,000 | Mean within-colony difference |
| --- | ---: | ---: |
| Balanced | 6 | 0% |
| Inherited | 6 | 1.72% |
| Regulated | 4 | 5.08% |

These are descriptive averages over different surviving sets. Mutation alone produces differences. A useful next test would measure whether disrupting the allocation pattern within a colony reduces its performance and whether complementary functions recur after a split.

## Reproduction

```sh
python -m genesis.specialisation --summarize experiments/specialisation-pilot.csv
python -m genesis.specialisation --seeds 8 --workers 4 --ticks 200 500 1000 2000 4000 6000 --csv runs/specialisation-pilot.csv
python -m genesis --seed 6 --ticks 2000 --predators --physical-ingestion --mouth-radius .75 --signalling --motion-sensing --full-learning --cycling-food --colony-bonds --specialisation regulated --compare --replay runs/specialisation.html
```

In the seed 6 replay at tick 2,000, cell 392 allocated 49.2% to storage and its bonded neighbour 400 allocated 18.3%. The inspector highlights the most different connected pair at each tick, so this example is deliberately extreme. Choose **Population mean** for the whole surviving population.

The pilot ran on Apple silicon with Python 3.12.16 and NumPy 2.3.5. All 288 checkpoint rows passed the population, contact, allocation and predator energy checks. The 96 balanced rows matched the corresponding archived Phase 3D rows in all 101 shared numeric fields. Different numerical platforms can produce diverging trajectories.
