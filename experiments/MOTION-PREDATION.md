# Does signalling help prey that can sense movement?

**We found no clear evolutionary advantage for signalling under predation.** With the sensor enabled in both groups, the signalling worlds averaged 44.41 living descendants at tick 20,000. Silent controls averaged 47.69. The paired difference was **−3.27 descendants per world**, with a 95% interval of **−17.17 to +10.36**. That interval allows both benefit and harm.

[Matched observations](motion-predation.csv) · [Earlier predation data](signalling-predation.csv) · [Experiment runner](../genesis/motion_predation.py) · [Replay instructions](../README.md#watch-a-cell-sense-nearby-movement)

![Descendant counts with motion sensing and the difference between signalling and silence with the sensor on and off](motion-predation.svg)

## Timing matters

The gap in surviving worlds was already present **before hunters arrived**. At tick 1,000, prey survived in 120 silent worlds and 112 signalling worlds. Each group then lost 58 populations by tick 20,000. The two groups started the hunt with different numbers of surviving populations, so the equal counts of subsequent extinctions do not imply equal extinction rates.

In the 105 pairs where predators entered both worlds, mean living descendants at the end were 49.70 with signals off and 52.10 with signals on. The difference of +2.40 [−12.69, +17.67] was also inconclusive. This subset selects on early survival. All 128 pairs contribute to the primary result.

## Outcomes across all 128 pairs

Differences subtract the silent control from the signalling world before rounding. Percentage points are abbreviated as pp.

| Outcome | Signals off | Signals on | Difference | 95% paired interval |
| --- | ---: | ---: | ---: | ---: |
| Mean living descendants at tick 20,000 | 47.69 | 44.41 | −3.27 | −17.17 to +10.36 |
| Mean living descendants over the last 4,000 ticks | 49.83 | 44.77 | −5.06 | −18.51 to +8.07 |
| Worlds with prey alive at tick 20,000 | 62 | 54 | −6.25 pp | −18.75 to +5.47 pp |
| Mean ticks with prey alive | 13,797 | 12,517 | −1,280 | −3,051 to +475 |
| Successful colony splits per world | 2.88 | 2.90 | +0.02 | −0.90 to +0.93 |
| Worlds with repeated colony reproduction | 12 | 19 | +5.47 pp | −2.34 to +13.28 pp |

Signalling left more descendants in 42 pairs, fewer in 46 and the same number in 40. Both populations survived in 26 pairs. Only the silent population survived in 36 and only the signalling population in 28. Neither survived in 38.

The higher repeat count is worth distinguishing from the total number of successful splits. There were 368 successful splits without signals and 371 with signals. Four worlds in each group reached three consecutive successful splits. None reached four. The difference in repeats is too uncertain to establish that signalling helped colonies reproduce.

## Did adding the motion sensor help?

The [earlier predation experiment](SIGNALLING-PREDATION.md) used the same seeds with sensing disabled. The table shows mean living descendants at tick 20,000.

| Movement sensor | Signals off | Signals on | Effect of signalling |
| --- | ---: | ---: | ---: |
| Off | 53.90 | 43.06 | −10.84 [−25.27, +3.74] |
| On | 47.69 | 44.41 | −3.27 [−17.17, +10.36] |

Adding the sensor changed the signalling effect by **+7.56 [−13.11, +27.55]** descendants. The smaller observed disadvantage came largely from the silent controls averaging fewer descendants with motion sensing. The sensor's own effect was −6.21 [−20.31, +7.59] without signals and +1.35 [−12.86, +15.02] with signals. Neither comparison establishes a consistent advantage for sensing itself.

## Did cells respond to the new input?

In worlds with both capabilities, muting only the current movement readings changed 6,899,945 of 123,797,304 decisions with nonzero readings (5.57%). Muting only the incoming neighbour signal changed 3,312,330 of 100,652,337 decisions with nonzero signal (3.29%). Each check kept the other channel, memory and random draw fixed. A single turn can contribute to both counts.

Signalling populations experienced fewer captures (89,592 versus 119,850) but also fewer contacts (527,912 versus 743,920). Captures per contact were 16.97% with signals and 16.11% without. Prey abundance, hunter reproduction and extinction all influence the number and type of contacts, so pooled capture counts alone cannot establish better evasion.

## What a cell senses

The [motion sensor](../genesis/motion.py) has two readings, left and right. It responds to the distance another body travelled during the last completed tick. A nearby cell and a hunter at the same position moving the same distance produce the same input. There is no source label, alarm, specified escape response or extra reward.

- The range is 2.5 world units. Distance and movement wrap across map edges. The cell excludes itself. Each source contributes its last step length multiplied by `max(0, 1 − distance / 2.5)`.
- A source directly to the left contributes entirely to the left reading. A source directly ahead or behind contributes equally to both sides. For intermediate angles the right fraction is `(1 + sin(bearing relative to heading)) / 2` in screen coordinates. Each side applies `tanh` to the sum to limit crowd effects.
- Cell motion uses realised displacement after collision and bond forces. Placement at division creates no motion pulse. Newborns and founders begin with zero travel. Digesting hunters that stayed still contribute zero. Hunters move after prey choose a turn, so their first movement can affect a decision at tick 1,002.
- Each of the four existing recurrent units receives both readings through its own inherited weights. Founders draw the eight weights from a normal distribution with mean zero and standard deviation 0.5. Children inherit mutations at the standard deviation used for the existing controller, 0.07 by default. This uses a separate random stream. Sensing adds no energy charge.

[Signals](SIGNALLING.md) still use the previous memory state and have a range of 1.5. A cell can respond to movement immediately and can broadcast its updated internal state on the next tick. Neither ability tells the controller the correct action.

## What changed a capture?

These two encounters were selected to illustrate the sensor in worlds with both abilities enabled. In each one, the observed turn was left. Muting only that cell's motion readings made it continue straight.

| Seed | Tick | Cell | Left / right readings | Observed | Motion muted |
| ---: | ---: | ---: | ---: | --- | --- |
| 42 | 1,233 | 140 | 0.376 / 0.480 | Escaped | Captured |
| 9 | 1,447 | 330 | 0.151 / 0.309 | Captured | Escaped |

Removing only the hunters' contribution to the target's readings produced the same reversals. Muting just its incoming signal left both capture outcomes unchanged. These are individual counterfactuals. They give no estimate of how frequently the sensor helps or whether prey developed an alarm convention.

We copied each world immediately before contact. In each copy, we changed one input for one cell and advanced exactly one tick with the same memory, random draw, hunter position and physical rules. The following example reproduces the motion and signal checks.

```python
from copy import deepcopy
from genesis.colonies import Trial

for seed, tick, cell in [(42, 1233, 140), (9, 1447, 330)]:
    trial = Trial(seed, "signalling", predation=True, motion_sensing=True)
    trial.advance(tick - 1)
    for mode in ("observed", "motion muted", "signal muted"):
        world = deepcopy(trial.world)
        if mode == "motion muted":
            world.motion.weights[world.ids == cell] = 0
        if mode == "signal muted":
            world.signals.receiver[world.ids == cell] = 0
        world.step()
        event = next(e for e in world.predators.events if e["cell"] == cell)
        print(seed, tick, mode, "captured" if event["eaten"] else "escaped")
```

## Experimental design and verification

Both arms used the same 128 seeds (0–127), 60 founders, 16 cycling food patches, 2.5× bond extension limit, lifetime learning and inherited motion sensing. One arm also enabled local signalling. Energy sharing, hard shells and pulses were off. Four evolving hunters entered at tick 1,001 if prey remained. Hunters could starve, reproduce or drive prey extinct.

The primary outcome was living descendants at tick 20,000, excluding founders. All 128 seed pairs carry equal weight. Extinct populations contribute zero at later censuses. The late average covers ticks 16,001 through 20,000. A [successful split](REPRODUCTION.md) requires at least two fragments to grow and remain separate for 100 ticks. A repeat requires a successful daughter to reproduce along the same branch.

We calculated differences within seeds before rounding. The 95% intervals are percentile bootstrap intervals from 10,000 resamples of entire seeds, using bootstrap seed 2026. For the change in the signalling effect, each seed supplies all four observations. The checkpoints follow the same populations over time.

We used macOS arm64, Python 3.12.16 and NumPy 2.3.5 for both the new batch and the [earlier predation comparison](SIGNALLING-PREDATION.md). We checked the starting states, repeated both sensing conditions without predators through tick 1,000 and checked the common fields of the first three censuses in all 256 worlds. Platform differences can change individual trajectories. [Regenerate the baseline locally](../README.md#reproduce-the-comparisons) when rerunning on another platform.

```sh
python -m genesis.motion_predation --summarize experiments/motion-predation.csv --baseline experiments/signalling-predation.csv
python -m genesis --seed 42 --ticks 2000 --cycling-food --colony-bonds --predators --motion-sensing --signalling --compare --replay runs/motion.html
```
