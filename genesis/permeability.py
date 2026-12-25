"""Compare mutable membranes with the fixed 10% Phase 2C control."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path

import numpy as np

from .experiment import descendants
from .world import Rules, World


def trajectory(seed, checkpoints, start, evolving):
    """One continuous simulation. Retain extinct worlds at every later checkpoint."""
    rules = Rules(sharing_rate=start, evolve_permeability=evolving)
    world = World(seed, rules)
    # Follow both starting values with the same 128 independent mutation
    # histories on the fixed tree. Neither marker affects the simulation.
    if not evolving:
        marker_rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(2,)))
        markers = np.empty((rules.founders, 2, 128))
        markers[:, 0] = start
        markers[:, 1] = 0.30
    rows = []
    for checkpoint in checkpoints:
        while world.tick < checkpoint and world.energy.size:
            births = world.births
            world.step()
            if not evolving and world.births > births:
                # IDs never repeat, and newborns are the last rows after renewal.
                count = world.births - births
                parents = world.parent[-count:]
                end = rules.founders + world.births
                # Double capacity when needed to avoid copying the history at every birth.
                if end > len(markers):
                    grown = np.empty((2 * len(markers), 2, 128))
                    grown[:len(markers)] = markers
                    markers = grown
                mutation = marker_rng.normal(0, rules.permeability_sd, (count, 1, 128))
                markers[end - count:end] = np.clip(markers[parents] + mutation, 0.0, 0.5)
        high, low = descendants(world)
        neutral = neutral_high = None
        if not evolving and world.energy.size:
            neutral = float(markers[world.ids, 0].mean())
            neutral_high = float(markers[world.ids, 1].mean())
        rows.append(dict(seed=seed, checkpoint=checkpoint, evolving=int(evolving), start=start,
                         **world.stats(), **world.membrane_stats(), neutral_mean=neutral,
                         descendants=int(np.count_nonzero(world.parent >= 0)),
                         high_descendants=high, low_descendants=low, family_gap=high - low,
                         neutral_high_mean=neutral_high))
    return rows


def run_seed(args):
    seed, checkpoints = args
    return [row for start, evolving in ((0.10, False), (0.10, True), (0.30, True))
            for row in trajectory(seed, checkpoints, start, evolving)]


def distribution(values):
    """Resample whole worlds. Undefined rates are missing, never zero."""
    x = np.array([v for v in values if v is not None], dtype=float)
    if not x.size:
        return {"n": 0}
    rng = np.random.default_rng(2026)
    samples = rng.choice(x, size=(10000, len(x)))
    return dict(n=len(x), mean=float(x.mean()),
                interval=np.quantile(samples.mean(axis=1), [0.025, 0.975]).tolist(),
                percentiles=np.quantile(x, [0.1, 0.5, 0.9]).tolist())


def contrast(pairs, key, reference=None):
    """Take the difference within each seed before bootstrapping."""
    values = []
    for control, treatment in pairs:
        a, b = control[reference or key], treatment[key]
        if a is not None and b is not None:
            values.append(b - a)
    return dict(**distribution(values), higher=sum(v > 0 for v in values),
                lower=sum(v < 0 for v in values), tied=sum(v == 0 for v in values))


def compare_gaps(fixed, mutable, high):
    """Measure whether the two starts approach each other faster than neutral markers.

    Restrict both gaps to the same seeds with three surviving populations.
    A negative difference means the observed gap is smaller than the neutral gap.
    """
    observed, neutral = [], []
    for control, low, upper in zip(fixed, mutable, high):
        a, b = low["mean_permeability"], upper["mean_permeability"]
        c, d = control["neutral_mean"], control["neutral_high_mean"]
        if None not in (a, b, c, d):
            observed.append(b - a)
            neutral.append(d - c)
    return dict(observed=distribution(observed), neutral=distribution(neutral),
                difference=distribution(a - b for a, b in zip(observed, neutral)))


def survival(pairs):
    """Separate extinction from population size, keeping all seeds in the main test."""
    both = [(a, b) for a, b in pairs if a["population"] and b["population"]]
    return dict(both=len(both),
                fixed_only=sum(a["population"] > 0 and b["population"] == 0 for a, b in pairs),
                mutable_only=sum(b["population"] > 0 and a["population"] == 0 for a, b in pairs),
                neither=sum(a["population"] == b["population"] == 0 for a, b in pairs),
                descendants_when_both_survive=contrast(both, "descendants"))


def report(path):
    """Read the recorded rows so summaries can be reproduced without rerunning."""
    by_tick = {}
    with path.open(encoding="utf8", newline="") as src:
        for row in csv.DictReader(src):
            tick, seed = int(row["checkpoint"]), int(row["seed"])
            arms = by_tick.setdefault(tick, {}).setdefault(seed, {})
            arm = (int(row["evolving"]), float(row["start"]))
            if arm in arms:
                raise ValueError(f"Duplicate world for seed {seed} at tick {tick}")
            arms[arm] = {k: float(v) if v else None for k, v in row.items()}
    results = {}
    for tick, seeds in by_tick.items():
        try:
            fixed, mutable, high = [
                [seeds[s][arm] for s in sorted(seeds)]
                for arm in ((0, 0.1), (1, 0.1), (1, 0.3))]
        except KeyError as err:
            raise ValueError(f"Incomplete comparison at tick {tick}") from err
        result = {}
        for name, worlds in (("fixed", fixed), ("mutable", mutable), ("high_start", high)):
            result[name] = {key: distribution(w[key] for w in worlds)
                            for key in ("mean_permeability", "mean_bond_rate", "effective_rate",
                                        "descendants", "population", "births", "lineages",
                                        "high_descendants", "low_descendants", "max_depth")}
            result[name]["extinctions"] = sum(w["population"] == 0 for w in worlds)
        pairs = list(zip(fixed, mutable))
        result["survival"] = survival(pairs)
        result["mutable_minus_fixed"] = {
            key: contrast(pairs, key) for key in
            ("descendants", "births", "lineages", "population", "family_gap",
             "high_descendants", "low_descendants", "mean_permeability", "effective_rate")}
        result["neutral"] = distribution(w["neutral_mean"] for w in fixed)
        result["mutable_minus_neutral"] = contrast(pairs, "mean_permeability", "neutral_mean")
        result["high_minus_low_start"] = contrast(zip(mutable, high), "mean_permeability")
        result["high_minus_fixed_descendants"] = contrast(zip(fixed, high), "descendants")
        # The first two archived experiments only tracked the low neutral marker.
        if "neutral_high_mean" in fixed[0]:
            result["neutral_high"] = distribution(w["neutral_high_mean"] for w in fixed)
            result["high_minus_neutral"] = contrast(zip(fixed, high), "mean_permeability",
                                                    "neutral_high_mean")
            result["start_gap"] = compare_gaps(fixed, mutable, high)
        results[tick] = result
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seeds", type=int, default=128)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--ticks", type=int, nargs="+", default=[500, 1000])
    cli.add_argument("--csv", type=Path, default=Path("runs/permeability.csv"))
    cli.add_argument("--summarize", type=Path, help="analyse an existing CSV without simulating")
    args = cli.parse_args()
    if args.summarize:
        print(json.dumps(report(args.summarize), indent=2))
        return
    if min(args.seeds, args.workers, *args.ticks) < 1:
        cli.error("seeds, ticks and workers must be positive")
    checkpoints = sorted(set(args.ticks))
    tasks = [(seed, checkpoints) for seed in range(args.seeds)]
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool, args.csv.open(
            "w", newline="", encoding="utf8") as output:
        for index, rows in enumerate(pool.map(run_seed, tasks)):
            if index == 0:
                writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
                writer.writeheader()
            writer.writerows(rows)
            output.flush()
    print(json.dumps(report(args.csv), indent=2))


if __name__ == "__main__":
    main()
