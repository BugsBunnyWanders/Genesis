# Does signalling help prey under predation?

**We found no clear evolutionary advantage for local signalling in this environment.** At tick 20,000 the signalling worlds averaged 43.06 living descendants and the silent controls averaged 53.90. The difference was **−10.84 descendants per world**. Its 95% paired interval ran from −25.27 to +3.74. The estimate points towards a cost, but these data also allow a small benefit.

[Predation data](signalling-predation.csv) · [Predator-free data](signalling.csv) · [Analysis](../genesis/signalling_predation.py) · [Original signalling experiment](SIGNALLING.md)

![Average descendants with evolving hunters and the paired effect of signalling with and without predators](signalling-predation.svg)

## Outcomes across 128 seed pairs

Each difference subtracts the control from the signalling world before rounding. Both worlds have adhesion. Percentage points are abbreviated as pp.

| Outcome | Signals off | Signals on | Difference | 95% paired interval |
| --- | ---: | ---: | ---: | ---: |
| Mean living descendants at tick 20,000 | 53.90 | 43.06 | −10.84 | −25.27 to +3.74 |
| Mean living descendants over the last 4,000 ticks | 54.70 | 43.32 | −11.38 | −25.54 to +2.81 |
| Worlds with surviving prey | 58 | 50 | −6.25 pp | −17.97 to +5.47 pp |
| Mean ticks with living prey | 13,409 | 12,405 | −1,004 | −2,664 to +644 |
| Successful colony splits per world | 3.84 | 3.13 | −0.71 | −1.59 to +0.13 |
| Worlds with repeated colony reproduction | 20 | 17 | −2.34 pp | −10.94 to +5.47 pp |

Signalling finished ahead in 34 pairs, behind in 49 and tied in 45. The difference in descendants was negative at every checkpoint from tick 2,000 onward. At tick 10,000 the interval excluded zero, with a difference of −14.29 [−27.47, −1.10]. This was one of several correlated observations. The interval included zero at every subsequent checkpoint.

### Where did the gap come from?

- In **25 pairs** both prey populations survived. They averaged 112.60 descendants with signals off and 111.88 with signals on. These pairs accounted for only 18 of the 1,387 fewer descendants across all seeds.
- In **33 pairs** only the silent world survived, with 4,084 descendants in total. In **25 pairs** only the signalling world survived, with 2,715 descendants. These 58 pairs accounted for the remaining 1,369 of the gap.
- In **45 pairs** neither prey population survived.

Some populations disappeared before predators arrived. Hunters entered 116 silent worlds and 111 signalling worlds. Among the **101 pairs** where both populations encountered the predator introduction, the difference was −11.78 [−28.75, +5.22] descendants. This check conditions on early survival. All 128 pairs contribute to the primary result.

### Did predators change the value of signalling?

Without predators the signalling difference in the [same 128 seeds](SIGNALLING.md) was −5.48 [−16.59, +5.88]. Predation shifted that difference by **−5.36 [−21.40, +10.64]**. We have no clear evidence that adding predators changed the relative value of signalling.

Hunters captured 89,443 prey across 539,807 contacts without signals and 98,783 prey across 582,435 contacts with signals. These are 16.57% and 16.96% of contacts. Population size and hunter abundance affect which contacts occur. These pooled rates do not isolate a signal's effect on any given capture.

Across signalling worlds, muting the current input changed 3,693,664 of 100,057,458 decisions with nonzero input (3.69%). Giving each world equal weight, the mean fraction was 3.26%. After tick 1,000, 3,628,187 of 97,768,939 such decisions changed (3.71%). This time window includes ticks after hunters died out.

## Two turns with opposite outcomes

In the two seeds featured in the [original Phase 3 examples](SIGNALLING.md), a single cell's incoming signal could change whether a hunter caught it.

| Seed | Tick | Target | Observed response | Same tick with its input muted |
| ---: | ---: | ---: | --- | --- |
| 7 | 1,013 | 29 | Turned left and escaped | Continued straight and was caught |
| 42 | 1,953 | 174 | Continued straight and was caught | Turned left and escaped |

These are selected examples. To isolate the immediate effect, we copied each signalling world one tick before contact, muted only the targeted cell's receiver in the copy and advanced both worlds once. The hunter and its mouth position matched. Each version used the same pre-movement memory, positions and random draw. The replay's muted arrow by itself only shows the turn. The separate one-step check establishes the capture outcome.

The cells can sense food, their own energy and a signed neighbour input. They have no direct predator sensor. An altered turn can change capture geometry even if no cell has learned to identify danger. These examples establish immediate influence and leave open whether the population developed a useful signalling convention.

## How we compared worlds

- **Match the starts.** Seeds 0–127 each start two worlds with 60 founders, the original 16 cycling patches, lifetime learning and bonds with a 2.5× extension limit. Both have energy sharing, hard shells and pulses disabled. One world enables the [inherited local channel](SIGNALLING.md#what-a-cell-can-sense) from the first tick. No additional signalling cost or reward was introduced.
- **Add hunters.** Four [evolving predators](PREDATION.md) enter at tick 1,001 wherever prey are still alive. The hunter random stream is independent of the prey. Hunters can reproduce or die out. Prey extinction and the last surviving hunter can occur on different ticks.
- **Count all seeds.** The primary outcome is living descendants per world at tick 20,000, excluding founders. Extinct populations contribute zero. The late average counts descendants on every tick from 16,001 through 20,000. Colony reproduction follows the [Phase 2E test](REPRODUCTION.md). At least two fragments must grow and remain separate through 100 ticks. A repeat requires a qualifying daughter to reproduce along the same branch.
- **Measure uncertainty.** Subtract the silent control within each seed before averaging. For the change in effect, subtract that same seed's predator-free difference. The 95% percentile intervals use 10,000 resamples of whole seeds with bootstrap seed 2026. The 13 observations of any seed are correlated.

## Reproduce the results

```sh
python -m genesis.signalling_predation --summarize experiments/signalling-predation.csv --baseline experiments/signalling.csv
python -m genesis --seed 7 --ticks 2000 --cycling-food --colony-bonds --predators --signalling --compare --replay runs/hunt-7.html
```

For the second example use seed 42 and a new output filename. The two replay panels compare entire worlds. The predator close-ups separately show the effect of bond forces. To reproduce the one-turn comparison in the table, use the following code from the repository root.

```python
from copy import deepcopy
from genesis.colonies import Trial

for seed, tick, target in [(7, 1013, 29), (42, 1953, 174)]:
    trial = Trial(seed, "signalling", predation=True)
    trial.advance(tick - 1)
    observed = trial.world
    muted = deepcopy(observed)
    muted.signals.receiver[muted.ids == target] = 0
    for label, world in [("observed", observed), ("muted", muted)]:
        world.step()
        contact = next(e for e in world.predators.events if e["cell"] == target)
        print(seed, tick, label, "caught" if contact["eaten"] else "escaped")
```

Both archives were generated on macOS arm64 with Python 3.12.16 and NumPy 2.3.5. We verified that all shared fields at ticks 200, 500 and 1,000 matched the predator-free archive for both conditions in every seed. On a different platform, numerical differences can change specific encounters. To rerun the full batch, [generate both environments on the same platform](../README.md#reproduce-the-comparisons).
