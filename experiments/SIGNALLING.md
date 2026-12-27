# Does local signalling help colonies survive?

**Signals changed movement in all 128 signalling worlds. We found no clear advantage in living descendants, survival or repeated colony reproduction under the standard 100-tick test.** A longer follow-up raised a concern about how long daughter colonies persist.

[Matched data](signalling.csv) · [Replay both examples](../README.md#watch-a-signal-change-a-turn) · [Implementation](../genesis/signals.py) · [Analysis](../genesis/signalling.py)

The [follow-up under predation](SIGNALLING-PREDATION.md) uses the same seeds and adds four hunters at tick 1,001 to worlds with surviving prey.

![Paired differences in descendants and the fraction of turns changed by signals over time](signalling.svg)

## Outcomes across 128 pairs

Each seed starts two worlds under the same conditions. Both populations can form bonds. One also has local signalling. Differences below are signalling minus adhesion alone, calculated before rounding. The intervals cover uncertainty across seed pairs.

| Outcome at tick 20,000 | Adhesion alone | With signals | Paired difference | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Mean living descendants | 101.55 | 96.08 | −5.48 | −16.59 to +5.88 |
| Mean living descendants over the last 4,000 ticks | 102.16 | 96.11 | −6.05 | −17.22 to +5.20 |
| Worlds with survivors | 103 | 100 | −2.34 pp | −10.94 to +6.25 pp |
| Successful splits per world | 4.58 | 3.80 | −0.78 | −1.82 to +0.20 |
| Worlds with a successful daughter that reproduced again | 23 | 26 | +2.34 pp | −6.25 to +10.94 pp |

Here, pp means percentage points. Signalling left more living descendants in 52 pairs, fewer in 62 and the same number in 14. Both populations survived in 86 pairs. Only the signalling world survived in 14, only the control survived in 17 and both died out in 11.

## Did the cells respond?

Of 224,633,491 decisions in signalling worlds, 168,789,334 received a nonzero input. Muting that input changed **5,743,540 decisions**, or **3.40%** of decisions with input. Averaging each world's fraction equally gives **3.07%**. The pooled fraction was 3.08% over the first 2,000 ticks and 3.79% over the last 2,000.

An inherited response can influence a turn from the start. Changes in which families survive, how densely they gather and what they learn can all change the observed rate. These counts alone cannot establish that cells evolved a shared meaning or coordinated for mutual benefit.

In the [seed 42 replay](../README.md#watch-a-signal-change-a-turn), the first changed turn occurs at tick 3. Cell 18 receives −0.152 from cell 44. With that input muted it would continue straight. With the signal it turns right.

## Did colonies reproduce repeatedly?

The 100-tick test counted 586 successful splits in 92 control worlds and 486 in 88 signalling worlds. Three worlds in each arm reached three consecutive successful splits. None reached four. Neither arm had a qualifying second-generation colony still present at the final census.

In the seed 7 signalling replay, colony 34 split at tick 2,771, daughter 56 split at 3,104 and granddaughter 82 split at 3,408. A member died during the first split. All three left two pieces that grew and remained separate for 100 ticks. A family can do this in either condition.

| Follow-up per split | Control worlds with repeats | Signalling worlds with repeats |
| --- | ---: | ---: |
| 10 ticks | 0 | 0 |
| 100 ticks | 23 | 26 |
| 400 ticks | 18 | 8 |

The 400-tick test gives fragments more time to grow and requires them to remain distinct longer. Only four pairs had a repeat exclusively with signals, while 14 had one exclusively in the control. The difference was **−7.81 percentage points** (95% interval −14.06 to −1.56). This secondary comparison is exploratory. We checked several outcomes and windows without adjusting for multiple comparisons. A fresh set of seeds would help establish whether the pattern recurs.

## What a cell can sense

Each cell has four inherited sender weights and four receiver weights. Founders draw these independently from a normal distribution with mean zero and standard deviation 0.5. Each division copies both sets to the child with independent mutations at the controller's usual standard deviation of 0.07. The child's memory starts at zero. A separate random stream keeps these draws independent of movement, learning, adhesion and food.

1. Before any cell chooses a turn, all cells broadcast a signed number. It is the hyperbolic tangent of the weighted sum of the cell's four memory values from the previous tick. Founders and newborns therefore begin silent. A signal can travel at most one hop per tick.
2. Each neighbour contributes with weight `max(0, 1 − distance / 1.5)` using the shortest distance across the wrapping map. A cell excludes itself and divides the weighted sum by the larger of one and the sum of the weights. This bounds the input in a crowd while preserving distance attenuation for a lone sender. Opposite signs can cancel.
3. The receiver multiplies the input by its four inherited weights and adds the result to the four controller activations before applying the usual nonlinearity. The existing controller chooses left, straight or right. Only its actual decision feeds back into memory and learning.

A bond is unnecessary. The controller receives no sender ID, direction, family label or programmed message. Sending costs no extra energy and there is no reward for responding. The simulator measures changes in behaviour without steering them.

## How to interpret the comparison

- **One decision.** Replay the current turn with only the incoming value set to zero. Keep the same food readings, energy, memory, learned weights and random draw. This test isolates immediate influence. Earlier signals may still affect memory or position. The replay displays one changed decision if several cells change turns on the same tick.
- **One world.** Pair seeds 0–127 with and without the channel. Each pair starts with the same 60 founders, 16 cycling food patches, 2.5× bond extension limit and lifetime learning. Both have adhesion enabled. Energy sharing, hard shells, pulses and predators are off. Results apply to this environment.
- **One colony.** Use the [Phase 2E criterion](REPRODUCTION.md). At least two bonded fragments must exceed their initial sizes and stay distinct through 100 ticks. A repeat requires a qualifying daughter to split successfully on the same branch. Splits too late to observe the full window do not qualify.

The primary outcome is living descendants at tick 20,000, excluding surviving founders. Each seed contributes equally. Extinct worlds contribute zero at later censuses. The late average divides the change in cumulative descendant counts from ticks 16,000 to 20,000 by 4,000. Intervals use 10,000 percentile bootstrap resamples of whole seed pairs, with bootstrap seed 2026. Repeated observations of one seed are correlated.

## Reproduce the experiment

```sh
python -m genesis.signalling --summarize experiments/signalling.csv
python -m genesis.signalling --seeds 128 --workers 4 --csv runs/signalling.csv
```

The archive has 3,328 rows across 13 checkpoints. The `signal_decisions`, `signal_received` and `signal_changes` counters are cumulative across cells and ticks. Their values are zero in the silent control because the channel is disabled. Use the last row of each world for totals.

Both arms were run on macOS arm64 with Python 3.12.16 and NumPy 2.3.5. The adhesion runs used the same colony census as Phase 2E. We regenerated them locally because 103 of 128 native control trajectories differed from the older archive at one or more checkpoints. A Linux amd64 check of seeds 0 and 42 matched the older archive through tick 1,000. Analyse the saved CSV for the exact numbers above and run both arms together when changing platforms.
