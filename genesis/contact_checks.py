"""Replay each early grip in a signalling world with one target input removed."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import csv
from pathlib import Path

import numpy as np

from .colonies import Trial
from .controller_predation import VARIANTS
from .predators import Predators


CHECKPOINT = 2000
CHANNELS = ("signal", "motion", "learning")


def mute(world, j, channel):
    """Ablate a single current choice, retaining memory and earlier learning history."""
    p = world.plasticity
    if channel == "signal":
        world.signals.receiver[j] = 0
        if p:
            p.offset[j, :, -1] = 0
    elif channel == "motion":
        world.motion.weights[j] = 0
        if p:
            p.offset[j, :, -3:-1] = 0
    elif channel == "learning":
        world.learned[j] = 0
        if p:
            p.offset[j] = 0
    else:
        raise ValueError(channel)


def advance(world):
    """Read each target's heading before death or division can change row numbers."""
    angles = {}

    def observe(w, intake):
        for _, j in w.predators.attempts:
            angles[j] = w.angle[j]

    world.step(observe)
    return angles


def check(task):
    variant, seed = task
    options = {} if variant == "baseline" else VARIANTS[variant]
    w = Trial(seed, "signalling", motion_sensing=True, predation=True, **options).world
    counts = {f"{name}_{key}": 0 for name in CHANNELS for key in ("changed", "saved", "harmed")}
    targets = set()
    with_input = 0
    while w.tick < CHECKPOINT and w.populated():
        if not len(w.ids) or (w.tick + 1 != Predators.FIRST and
                              not any(h.digest == 0 for h in w.predators.hunters)):
            w.step()
            continue
        before = deepcopy(w)
        angles = advance(w)
        # Attempts retain the original indices even when renewal removes a cell.
        for (_, j), actual in zip(w.predators.attempts, w.predators.events):
            targets.add(actual["cell"])
            received = w.signals.incoming[j] != 0
            with_input += int(received)
            for channel in CHANNELS:
                if channel == "signal" and not received:
                    continue
                alternative = deepcopy(before)
                mute(alternative, j, channel)
                if advance(alternative)[j] == angles[j]:
                    continue
                counts[channel + "_changed"] += 1
                other = next(e for e in alternative.predators.events if e["cell"] == actual["cell"])
                if actual["hunter"] != other["hunter"] or actual["mouth"] != other["mouth"]:
                    raise RuntimeError("Mismatched contact")
                captured = actual["eaten"] > 0
                would_capture = other["eaten"] > 0
                counts[channel + "_saved"] += int(would_capture and not captured)
                counts[channel + "_harmed"] += int(captured and not would_capture)
    return dict(variant=variant, seed=seed, checkpoint=CHECKPOINT, tick=w.tick,
                population=len(w.ids), descendants=int(np.count_nonzero(w.parent >= 0)),
                signal_changes=w.signals.changes, motion_changes=w.motion.changes,
                contacts=w.predators.contacts, captures=w.predators.captures,
                distinct_targets=len(targets), with_input=with_input, **counts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seeds", type=int, default=128)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--csv", type=Path, default=Path("runs/contact-checks.csv"))
    args = cli.parse_args()
    if min(args.seeds, args.workers) <= 0:
        cli.error("seeds and workers must be positive")
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    tasks = [(name, s) for name in ("baseline", *VARIANTS) for s in range(args.seeds)]
    with ProcessPoolExecutor(args.workers) as pool, args.csv.open("w", newline="") as stream:
        for i, row in enumerate(pool.map(check, tasks)):
            if not i:
                writer = csv.DictWriter(stream, fieldnames=row, lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
            if (i + 1) % 16 == 0:
                stream.flush()


if __name__ == "__main__":
    main()
