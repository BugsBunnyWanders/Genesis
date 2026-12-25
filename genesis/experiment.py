"""Matched worlds for Phase 2. Run with python -m genesis.experiment."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import partial
import json
from pathlib import Path

import numpy as np

from .world import Rules, World, parse_sharing_rate


def descendants(world):
    """Living non-founder descendants per original founder, including zeroes."""
    counts = np.bincount(world.lineage[world.parent >= 0], minlength=world.rules.founders)
    high = world.founder_strength > 0
    return float(counts[high].mean()), float(counts[~high].mean())


def simulate(seed, ticks, adhesion, sharing_rate=0.0):
    world = World(seed, Rules(adhesion=adhesion, sharing_rate=sharing_rate))
    for _ in range(ticks):
        world.step()
        if not world.energy.size:
            break
    high, low = descendants(world)
    return dict(seed=seed, adhesion=int(adhesion), sharing_rate=sharing_rate, **world.stats(),
                descendants=int(np.count_nonzero(world.parent >= 0)),
                persistent_bonds=sum(world.tick - b.formed >= 10 for b in world.bonds),
                high_descendants=high, low_descendants=low,
                family_gap=high - low)


def pair(args, sharing_rate=0.0):
    seed, ticks = args
    if sharing_rate:
        return simulate(seed, ticks, True), simulate(seed, ticks, True, sharing_rate)
    return simulate(seed, ticks, False), simulate(seed, ticks, True)


def summarize(pairs):
    """Resample entire matched seed pairs, never individual related cells."""
    rng = np.random.default_rng(2026)
    samples = rng.integers(len(pairs), size=(10000, len(pairs)))
    results = {}
    keys = ["family_gap", "high_descendants", "low_descendants", "descendants", "population",
            "births", "deaths", "lineages", "mean_strength", "bonded_cells", "persistent_bonds"]
    if pairs[0][1]["sharing_rate"]:
        keys.extend(["transferred", "rescues", "deferred_divisions"])
    for key in keys:
        off, on = np.array([(a[key], b[key]) for a, b in pairs], dtype=float).T
        delta = on - off
        interval = np.quantile(delta[samples].mean(axis=1), [0.025, 0.975])
        results[key] = dict(off=float(off.mean()), on=float(on.mean()),
                            difference=float(delta.mean()), interval=interval.tolist(),
                            higher=int((delta > 0).sum()), lower=int((delta < 0).sum()))
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seeds", type=int, default=64, help="number of consecutive seeds")
    cli.add_argument("--start", type=int, default=0, help="first seed")
    cli.add_argument("--ticks", type=int, default=500)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--sharing", type=parse_sharing_rate, nargs="?", const=0.10, default=0.0,
                     metavar="RATE", help="compare adhesion alone with energy sharing (default 0.10)")
    cli.add_argument("--csv", type=Path)
    args = cli.parse_args()
    if min(args.seeds, args.ticks, args.workers) < 1:
        cli.error("seeds, ticks and workers must be positive")
    if args.start < 0:
        cli.error("start must be nonnegative")
    if args.csv is None:
        args.csv = Path("runs/sharing.csv" if args.sharing else "runs/adhesion.csv")
    tasks = [(seed, args.ticks) for seed in range(args.start, args.start + args.seeds)]
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    pairs = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool, args.csv.open(
            "w", newline="", encoding="utf8") as output:
        for off, on in pool.map(partial(pair, sharing_rate=args.sharing), tasks):
            if not pairs:
                writer = csv.DictWriter(output, fieldnames=off.keys(), lineterminator="\n")
                writer.writeheader()
            writer.writerows((off, on))
            output.flush()
            pairs.append((off, on))
    print(json.dumps(summarize(pairs), indent=2))


if __name__ == "__main__":
    main()
