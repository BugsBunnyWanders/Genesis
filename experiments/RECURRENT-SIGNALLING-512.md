# Phase 3C · Signalling under predation in 512 fresh seed pairs

**The earlier advantage did not replicate.** At tick 20,000 the signalling worlds averaged 47.22 living descendants and the silent worlds averaged 49.60. The paired difference was **−2.38 descendants per world** with a 95% interval of **−9.22 to +3.95**. The data leave room for a modest benefit or a disadvantage. An advantage as large as the original estimate of +11.04 lies outside this interval.

[New observations](recurrent-signalling-512.csv) · [Contact replays](recurrent-contacts-512.csv) · [Original study](CONTROLLER-PREDATION.md) · [Original observations](controller-predation.csv)

![Mean descendants through time and paired effects in the original and fresh samples](recurrent-signalling-512.svg)

## What replicated?

| Sample | Seeds | Signals off | Signals on | Change in mean living descendants [95% interval] |
| --- | ---: | ---: | ---: | ---: |
| Original 3C | 0–127 | 41.70 | 52.73 | +11.04 [−3.28, +24.80] |
| Fresh 3C | 128–639 | 49.60 | 47.22 | −2.38 [−9.22, +3.95] |

The two estimates use separate seed sets. The primary result uses only the 512 fresh pairs. Signals left more descendants in 173 pairs, fewer in 172 and the same number in 167. In 166 of those ties both populations had died out. The mean accounts for the size of each gain or loss.

## Other outcomes in the fresh sample

| Outcome | Signals off | Signals on | Paired change [95% interval] |
| --- | ---: | ---: | ---: |
| Mean living descendants at tick 1,000, before hunters | 45.16 | 43.76 | −1.41 [−4.30, +1.46] |
| Mean living descendants over ticks 16,001–20,000 | 51.86 | 49.14 | −2.73 [−9.43, +3.51] |
| Worlds with prey alive at tick 20,000 | 240 | 226 | −2.73 percentage points [−8.59, +2.93] |
| Mean ticks ending with living prey | 13,798 | 13,449 | −349 [−1,174, +463] |
| Successful colony splits per world | 2.14 | 1.93 | −0.21 [−0.58, +0.15] |
| Worlds with repeated colony reproduction | 42 | 32 | −1.95 percentage points [−5.08, +1.17] |

The final means among surviving populations were similar, 105.82 without signals and 106.98 with signals. Fewer signalling worlds survived. Both populations survived in 120 pairs, only the silent population in 120, only the signalling population in 106, and neither in 166. Survival is itself affected by the experiment, so the comparison of surviving populations alone is descriptive.

Hunters entered 473 silent worlds and 470 signalling worlds. For the 440 seeds with hunters in both worlds, signalling changed the final mean by −1.62 [−8.93, +5.51]. This secondary comparison selects on survival to tick 1,000. At tick 20,000 prey and hunters coexisted in 52 worlds per arm. Extending these runs would expose relatively few worlds to continued predation.

## Did cells use the signal?

Yes. Suppressing the current incoming signal changed 11,273,614 of 407,419,228 turns with a nonzero reading (2.77%). This test keeps the other sensory inputs, memory and random draw fixed. It measures a response to information, without establishing what the information meant.

During the first 1,000 ticks of hunting, signalling worlds recorded 64,000 grips. A nonzero signal reached the target on 22,808 occasions. We [replayed each contact](../genesis/contact_checks.py) with one input or set of learned weights removed for that target only.

| Contribution tested | Turns changed | Captures prevented | Captures caused | Net prevented per world [95% interval] |
| --- | ---: | ---: | ---: | ---: |
| Incoming signal | 428 | 52 | 71 | −0.037 [−0.082, +0.008] |
| Movement readings | 2,986 | 404 | 371 | +0.064 [−0.041, +0.172] |
| Learned weight adjustments | 9,845 | 1,299 | 1,160 | +0.271 [+0.072, +0.467] |

A capture counts as prevented if it happens only after removing that contribution. It counts as caused if it happens only in the observed world. Contacts can recur for the same cell. Each interval resamples whole worlds. The checks overlap and cannot be added together.

The learned weights sometimes helped prey escape. That check removes all learned adjustments for the current decision, including those for food, memory and motion. It preserves the earlier history. It cannot isolate learning about signals or detect avoidance that occurred before contact. The experiment compares whole populations with access to signalling switched on or off. It does not test whether a rare signalling lineage could invade a silent population.

## Design and checks

We used the unchanged [3C configuration](CONTROLLER-PREDATION.md#what-the-cells-could-learn) for 1,024 new worlds. Both arms have 60 founders, 16 cycling food patches, 2.5× bond tolerance, four recurrent units, motion sensing and full lifetime learning. Injury, energy sharing, shells and hazard pulses are off. Four hunters enter once at tick 1,001 if prey survive. Only signalling differs within a pair.

The primary outcome counts living descendants at tick 20,000, excluding founders and keeping extinct worlds at zero. All pairs receive equal weight. Subtract the silent value from the signalling value for each seed before rounding. The 95% percentile intervals use 10,000 bootstrap samples of whole seed pairs with bootstrap seed 2026. The repeated checkpoints track the same populations. A [repeat split](REPRODUCTION.md) requires two successful splits on the same branch under the 100-tick definition.

All 512 starting pairs matched on food layout, founder traits, common controller weights, motion sensing and starting hunter traits. All 13,312 new census rows passed the population, energy, exposure and contact checks. The separate replays reproduced the signalling census and counters at tick 2,000 for every seed. Seeds 2 and 128 reproduced all 13 checkpoints in both arms against the original and new archives respectively. An independent calculation agreed with the built-in paired analysis at every checkpoint.

## Reproduce the comparison

The original experiment runner starts its seed range at zero and includes several configurations. For this replication, call its existing 3C simulation for the two `plastic` arms and specify the fresh seed range explicitly. Save the following as `replicate_3c.py` in the project root. It writes to `runs/` and does not change the archived data. Use `python replicate_3c.py --summarize` to read the saved replication or `python replicate_3c.py` to run it again.

```python
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path
import sys

from genesis.colonies import CHECKPOINTS, load_trials
from genesis.contact_checks import check
from genesis.controller_predation import simulate
from genesis.signalling_predation import analyse

seeds = range(128, 640)
arms = {"plastic_adhesion": "adhesion", "plastic_signalling": "signalling"}


def save(path, rows):
    with path.open("w", newline="") as stream:
        for index, row in enumerate(rows):
            if index == 0:
                writer = csv.DictWriter(stream, fieldnames=row, lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)


if __name__ == "__main__":
    saved = "--summarize" in sys.argv
    folder = Path("experiments" if saved else "runs")
    path = folder / "recurrent-signalling-512.csv"
    if not saved:
        folder.mkdir(exist_ok=True)
        tasks = [(s, arm, CHECKPOINTS) for s in seeds for arm in arms]
        with ProcessPoolExecutor(10) as pool:
            save(path, (r for batch in pool.map(simulate, tasks) for r in batch))
            save(folder / "recurrent-contacts-512.csv",
                 pool.map(check, [("plastic", s) for s in seeds]))

    raw = load_trials(path, arms)
    assert set(raw) == set(CHECKPOINTS)
    assert all(set(worlds) == set(seeds) for worlds in raw.values())
    data = {
        t: {s: {arms[k]: r for k, r in pair.items()} for s, pair in worlds.items()}
        for t, worlds in raw.items()
    }
    print(json.dumps(analyse(data, motion_sensing=True)[20000], indent=2))
```

The archive uses macOS arm64, Python 3.12.16 and NumPy 2.3.5. Small numerical differences across platforms may change individual trajectories. The [existing runner](../genesis/controller_predation.py) uses `plastic_adhesion` for silent worlds and `plastic_signalling` for signalling worlds. Both have four recurrent units, motion sensing and full learning, with injury disabled.
