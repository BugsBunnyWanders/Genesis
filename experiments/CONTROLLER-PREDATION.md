# Phases 3A–C · Can prey learn to use a neighbour's signal?

**Recurrent learning gave the strongest hint of a benefit.** With that learning rule, signalling populations averaged 11.04 more living descendants at tick 20,000. The 95% interval ranged from 3.28 fewer to 24.80 more. Changing the learning rule looks more promising than adding units. None of the five new comparisons establishes a positive effect of signalling.

**Injury changed the ecosystem.** Both silent and signalling populations left more descendants when escaping a grip cost energy. Hunters obtained less energy per capture and reproduced less often. A world with more surviving prey can be a world where hunters died out early.

[New observations](controller-predation.csv) · [Baseline](motion-predation.csv) · [Contact checks](contact-checks.csv) · [Runner](../genesis/controller_predation.py)

![Paired changes in mean living descendants for six controller and injury settings](controller-predation.svg)

## Population outcomes

Each row compares the same 128 seeds with and without signalling. Subtract the silent world from the signalling world within each seed, then average. The number of surviving worlds is out of 128 in each arm. Differences are computed before rounding.

| Setting | Mean off | Mean on | On − off [95% interval] | Worlds with prey, off → on | Worlds with repeat splits, off → on |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 units, original learning | 47.69 | 44.41 | −3.27 [−17.17, +10.36] | 62 → 54 | 12 → 19 |
| 3A · 8 units | 48.39 | 46.84 | −1.55 [−13.89, +10.66] | 57 → 58 | 10 → 8 |
| 3A · 16 units | 55.56 | 51.24 | −4.32 [−16.92, +8.32] | 75 → 73 | 8 → 6 |
| 3B · Injury | 88.61 | 73.57 | −15.04 [−28.01, −1.76] | 103 → 87 | 21 → 16 |
| 3C · Recurrent learning | 41.70 | 52.73 | +11.04 [−3.28, +24.80] | 47 → 60 | 11 → 17 |
| 3B + 3C | 83.18 | 89.51 | +6.33 [−6.55, +19.42] | 90 → 96 | 9 → 11 |

Only injury with the original learning rule has a 95% interval entirely below zero. Treat this as a possible disadvantage. The five new comparisons give several chances for an extreme result. Using 99% intervals for each of the five primary comparisons as a Bonferroni check, all include zero. The injury interval widens to [−32.13, +2.34].

A repeat requires two successful colony splits on the same branch under the [100-tick definition](REPRODUCTION.md). Every paired 95% interval for the change in repeat frequency includes zero. These data do not establish an advantage for multicellular reproduction.

## Timing and neural capacity

Before the first hunter arrived, wider controllers had more living descendants with either signal setting. At tick 1,000, increasing width from four to sixteen added 25.47 [18.10, 32.96] descendants in silent worlds and 29.46 [22.28, 36.61] in signalling worlds. The corresponding tick 20,000 estimates were +7.88 [−5.23, +20.86] and +6.83 [−6.99, +20.94]. We can distinguish early population growth from any later advantage specific to communication.

| Setting | Tick 1,000 mean off → on | Pairs where both saw hunters | Final signalling effect in those pairs | Signalling effect over last 4,000 ticks, all pairs |
| --- | ---: | ---: | ---: | ---: |
| Original | 43.82 → 39.53 | 105 | +2.40 [−12.69, +17.67] | −5.06 [−18.51, +8.07] |
| 8 units | 68.41 → 61.34 | 119 | +0.07 [−12.03, +11.78] | −1.09 [−13.23, +10.90] |
| 16 units | 69.29 → 68.99 | 123 | −6.41 [−19.02, +6.69] | −2.05 [−13.85, +9.84] |
| Injury | 43.82 → 39.53 | 105 | −12.82 [−26.00, +0.51] | −14.54 [−27.49, −1.39] |
| Recurrent learning | 43.48 → 44.70 | 107 | +12.12 [−3.10, +27.62] | +11.75 [−2.21, +24.99] |
| Injury + learning | 43.48 → 44.70 | 107 | +8.42 [−4.28, +21.21] | +5.90 [−6.63, +18.71] |

## What changed when cells could learn sensory and recurrent weights?

In 3C, signalling left more descendants in 47 pairs, fewer in 35 and the same number in 46. Prey survived in 13 more worlds with signals, a difference of +10.16 percentage points [−1.56, +21.88]. Of the 60 surviving signalling populations, only 12 still faced live hunters. More ticks in the same worlds would often extend the period without predation.

The important comparison is how much switching learning rules changed the effect of signalling.

- Without injury, the effect moved from −3.27 to +11.04. The change was +14.31 [−5.82, +34.59].
- With injury, it moved from −15.04 to +6.33. The change was +21.37 [+2.04, +41.02]. Under injury, enabling recurrent learning changed silent populations by −5.43 [−17.41, +6.55] and signalling populations by +15.94 [+2.60, +29.48].
- As an exploratory check, averaging those two changes within each seed gives +17.84 [+1.19, +34.31]. Averaging the signalling effects themselves across the two recurrent-learning settings gives +8.68 [−2.41, +19.72]. A shift in the effect can be detectable even when the benefit above zero remains uncertain.

The averages are secondary comparisons made after viewing these data. A useful follow-up is to repeat 3C on fresh seeds, keeping its rules and endpoint fixed. A larger effect could reflect better foraging, fewer encounters, earlier hunter extinction or useful communication. The outcome alone cannot identify an alarm convention.

## Why did prey populations grow after escapes became costly?

Adding injury increased mean living descendants by 29 to 42 across the four comparisons below. In every case, the fraction of contacts that ended in capture rose. The hunters also received less energy per successful capture. They assimilate 40% of a prey cell's remaining energy, so repeated failed grips can reduce the value of a later meal.

| Learning and signalling | Injury effect on descendants [95% interval] | Hunter energy per capture | Total hunter births | Captures per contact | Worlds with living prey and no hunters |
| --- | ---: | ---: | ---: | ---: | ---: |
| Output only, silent | +40.92 [+30.31, +51.56] | 2.77 → 2.44 | 8,461 → 2,486 | 16.11% → 18.49% | 43 → 85 |
| Output only, signals | +29.16 [+18.80, +39.72] | 2.76 → 2.44 | 6,403 → 3,054 | 16.97% → 18.71% | 42 → 70 |
| Recurrent, silent | +41.48 [+29.83, +52.78] | 2.71 → 2.39 | 7,075 → 2,018 | 16.45% → 18.76% | 37 → 77 |
| Recurrent, signals | +36.77 [+26.37, +47.10] | 2.71 → 2.37 | 6,019 → 1,107 | 15.53% → 17.38% | 48 → 87 |

Arrows run from injury off to injury on. The counts support an ecological explanation for the increased prey population. Injury changes both energy and the learning reward, so this design cannot separate their contributions. A future control could keep the physical loss while withholding it from the learning update.

## Can we see a signal prevent a capture?

Yes, in individual encounters. Across seeds, the net difference remains uncertain in every setting. The [one-tick replay](../genesis/contact_checks.py) reruns each grip during ticks 1,001–2,000 with just the target's current incoming signal muted. It preserves memory, movement readings, hunter geometry and the random draw. Prevented means a capture occurred only with the signal muted. Caused means a capture occurred only with the signal present.

| Setting | Contacts | Signal present | Changed turns | Prevented | Caused | Net prevented per world [95% interval] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 13,859 | 5,235 | 136 | 15 | 15 | 0.00 [−0.07, +0.07] |
| 8 units | 20,441 | 8,279 | 229 | 35 | 41 | −0.05 [−0.17, +0.08] |
| 16 units | 23,818 | 9,381 | 222 | 37 | 29 | +0.06 [−0.05, +0.18] |
| Injury | 11,247 | 4,521 | 115 | 15 | 16 | −0.01 [−0.08, +0.06] |
| Recurrent learning | 16,111 | 5,251 | 126 | 22 | 17 | +0.04 [−0.07, +0.16] |
| Injury + learning | 12,037 | 3,933 | 91 | 18 | 12 | +0.05 [−0.03, +0.13] |

The contact CSV also contains separate replays removing motion inputs or learned weight offsets for the current turn. With recurrent learning alone, removing the offsets changed 2,566 turns. The offsets prevented 311 captures and caused 266. This check preserves the memory formed through earlier learning. It misses avoidance that happened before contact and cannot establish what the cell learned.

## What the cells could learn

- **3A** uses 8 or 16 recurrent units. Founders and mutations keep the four original units' common weights and draw extra weights on independent streams. The distribution per weight and the learning rate stay fixed. Wider networks also change the scale of summed inputs, so the result applies to these particular networks.
- **3B** uses four units and the original output learning rule. A grip that fails to capture a cell dissipates up to 0.5 energy, capped at half its positive balance after food and metabolism. The loss counts once in both the energy balance and the reward. It gives the hunter no energy. An overlapping grip can recur on later ticks. A successful capture remains lethal.
- **3C** uses four units. The same policy gradient now also updates food, energy, motion, incoming signal, hidden bias and recurrent weights. The [controller](../genesis/brain.py) differentiates the chosen action's log probability through up to four recurrent states. The eligibility trace still decays by 0.8 per tick and the learning rate is still 0.035. No gradient flows through another cell. The sender projection remains heritable, and learning can change the memory it broadcasts. Newborns inherit mutated starting weights and start with zero learned offsets, memory, history and traces.
- **3B + 3C** combines the loss and the expanded learning rule. Comparing it to 3B isolates learning under injury. Comparing it to 3C isolates injury with recurrent learning.

No model receives a predator label, a message dictionary, a reward for signalling or a prescribed escape direction. All have the [same motion readings](MOTION-PREDATION.md) and movement physics.

## Design and verification

We ran five new configurations with signals off and on, using seeds 0–127. The earlier four-unit [motion-sensing archive](motion-predation.csv) supplies the baseline. This gives 1,280 new worlds and 256 baseline worlds. Every world starts with 60 founders, 16 cycling food patches and 2.5× bond extension tolerance. Energy sharing, shells and pulses are off. Four hunters enter at tick 1,001 if prey remain. Hunters can reproduce and starve, with no reintroduction.

The primary outcome is living descendants at tick 20,000, excluding founders. Extinctions contribute zero thereafter. All comparisons subtract within seed before averaging. The 95% percentile intervals use 10,000 resamples of entire seeds with bootstrap seed 2026. Differences between two signalling effects use all four outcomes for each seed. The same worlds appear at successive checkpoints. The last 4,000 ticks cover ticks 16,001–20,000. An analysis requiring hunters to enter both worlds selects on survival to tick 1,000 and is secondary.

The energy comparisons pool captures, so long-lived predator populations contribute more. The contact replays are another diagnostic. Multiple events can involve the same cell. Population outcomes and one-turn capture reversals answer different questions.

We checked all 16,640 new census rows for population and energy accounting, contact outcomes, injury bounds and matched starting hunter traits. Injury and no-injury histories agreed before hunters arrived for each matched controller and seed. Seed 2 reproduced all 13 checkpoints in all 12 conditions. All 768 contact checks matched the corresponding populations and counters at tick 2,000. The four-unit checks also reproduced the earlier contact counts. An independent analysis checked the paired estimates and intervals.

## Reproduce

The archived trajectories used macOS arm64, Python 3.12.16 and NumPy 2.3.5. Small numerical differences can change trajectories. Regenerate the baseline and new worlds on the same platform for a fresh comparison.

```sh
python -m genesis.controller_predation --summarize experiments/controller-predation.csv --baseline experiments/motion-predation.csv
python -m genesis.motion_predation --seeds 128 --workers 4 --csv runs/motion-predation.csv
python -m genesis.controller_predation --seeds 128 --workers 4 --baseline runs/motion-predation.csv --csv runs/controller-predation.csv
python -m genesis.contact_checks --seeds 128 --workers 4 --csv runs/contact-checks.csv
```

The [replay instructions](../README.md#watch-cells-learn-after-losing-energy) show how to inspect an injury, a capture or a response to a signal. The CSV uses `adhesion` for the silent arm and `signalling` for the enabled arm. Variant names are `wide8`, `wide16`, `injury`, `plastic` and `both`.
