"""Compare mutable membranes with the fixed 10% Phase 2C control."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import partial
import json
from pathlib import Path

import numpy as np

from .experiment import descendants
from .world import FoodCycle, Rules, World


def trajectory(seed, checkpoints, start, evolving, *, cycling_food=False):
    """One continuous simulation. Retain extinct worlds at every later checkpoint."""
    rules = Rules(sharing_rate=start, evolve_permeability=evolving, cycling_food=cycling_food)
    world = World(seed, rules)
    dry_total = recovery_total = 0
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
            if cycling_food and world.tick > FoodCycle.WARMUP:
                living = int(np.count_nonzero(world.parent >= 0))
                if FoodCycle.dry_group(world.tick) is None:
                    recovery_total += living
                else:
                    dry_total += living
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
        if cycling_food:
            # Cumulative counts stay flat after extinction, contributing
            # zero descendants for each remaining scheduled tick.
            rows[-1].update(dry_descendant_ticks=dry_total,
                            recovery_descendant_ticks=recovery_total)
    return rows


def run_seed(args, *, cycling_food=False):
    seed, checkpoints = args
    arms = [(0.10, False), (0.10, True)]
    if not cycling_food:
        arms.append((0.30, True))
    return [row for start, evolving in arms
            for row in trajectory(seed, checkpoints, start, evolving, cycling_food=cycling_food)]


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


def read_rows(path):
    by_tick = {}
    with path.open(encoding="utf8", newline="") as src:
        reader = csv.DictReader(src)
        cycling = "dry_descendant_ticks" in (reader.fieldnames or [])
        for row in reader:
            tick, seed = int(row["checkpoint"]), int(row["seed"])
            arms = by_tick.setdefault(tick, {}).setdefault(seed, {})
            arm = (int(row["evolving"]), float(row["start"]))
            if arm in arms:
                raise ValueError(f"Duplicate world for seed {seed} at tick {tick}")
            arms[arm] = {k: float(v) if v else None for k, v in row.items()}
    if not by_tick:
        raise ValueError("No recorded observations")
    return by_tick, cycling


def phase_counts(tick):
    """Scheduled ticks, even in worlds that went extinct before the window."""
    elapsed = max(0, tick - FoodCycle.WARMUP)
    slots, tail = divmod(elapsed, FoodCycle.SLOT)
    dry = slots * FoodCycle.DRY + min(tail, FoodCycle.DRY)
    return dry, elapsed - dry


def window_stats(before, after, first, last):
    """Average within seed before bootstrapping, so ticks aren't independent samples."""
    if before.keys() != after.keys():
        raise ValueError("Different seeds at the two ends of the window")
    dry, recovery = (b - a for a, b in zip(phase_counts(first), phase_counts(last)))
    result = dict(first_tick=first + 1, last_tick=last)
    values = []
    for seed in sorted(after):
        pair = []
        for arm in ((0, 0.1), (1, 0.1)):
            a, b = before[seed][arm], after[seed][arm]
            d = b["dry_descendant_ticks"] - a["dry_descendant_ticks"]
            r = b["recovery_descendant_ticks"] - a["recovery_descendant_ticks"]
            pair.append(dict(dry=d / dry if dry else None,
                             recovery=r / recovery if recovery else None,
                             overall=(d + r) / (dry + recovery)))
        values.append(pair)
    for phase, ticks in (("dry", dry), ("recovery", recovery), ("overall", dry + recovery)):
        if ticks:
            result[phase] = dict(ticks=ticks,
                                 fixed=float(np.mean([a[phase] for a, b in values])),
                                 mutable=float(np.mean([b[phase] for a, b in values])),
                                 difference=contrast(values, phase))
    return result


def environment_contrast(cycling, steady):
    """Compare the two within-seed effects on living descendants."""
    def effect(arms):
        return arms[1, 0.1]["descendants"] - arms[0, 0.1]["descendants"]

    try:
        return distribution(effect(cycling[s]) - effect(steady[s]) for s in sorted(cycling))
    except KeyError as exc:
        raise ValueError("Missing matched seed or control in steady results") from exc


def report(path, steady_path=None):
    """Read the recorded rows so summaries can be reproduced without rerunning."""
    by_tick, cycling = read_rows(path)
    steady = {}
    if steady_path is not None:
        steady, also_cycling = read_rows(steady_path)
        if not cycling or also_cycling or not (steady.keys() & by_tick.keys()):
            raise ValueError("Compare cycling food against steady food at shared checkpoints")
    results = {}
    for tick, seeds in sorted(by_tick.items()):
        try:
            arms = {"fixed": (0, 0.1), "mutable": (1, 0.1)}
            if not cycling:
                arms["high_start"] = (1, 0.3)
            groups = {name: [seeds[s][arm] for s in sorted(seeds)] for name, arm in arms.items()}
        except KeyError as err:
            raise ValueError(f"Incomplete comparison at tick {tick}") from err
        fixed, mutable = groups["fixed"], groups["mutable"]
        result = {}
        for name, worlds in groups.items():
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
        results[tick] = result
        if cycling:
            if tick in steady:
                result["cycling_minus_steady_effect"] = environment_contrast(seeds, steady[tick])
            # Ten complete rotations, with equal exposure for each patch.
            first = tick - 10 * FoodCycle.GROUPS * FoodCycle.SLOT
            if first >= FoodCycle.WARMUP and first in by_tick:
                result["last_ten_rotations"] = window_stats(by_tick[first], seeds, first, tick)
            continue
        high = groups["high_start"]
        result["high_minus_low_start"] = contrast(zip(mutable, high), "mean_permeability")
        result["high_minus_fixed_descendants"] = contrast(zip(fixed, high), "descendants")
        # The first two archived experiments only tracked the low neutral marker.
        if "neutral_high_mean" in fixed[0]:
            result["neutral_high"] = distribution(w["neutral_high_mean"] for w in fixed)
            result["high_minus_neutral"] = contrast(zip(fixed, high), "mean_permeability",
                                                    "neutral_high_mean")
            result["start_gap"] = compare_gaps(fixed, mutable, high)
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seeds", type=int, default=128)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--ticks", type=int, nargs="+")
    cli.add_argument("--csv", type=Path)
    cli.add_argument("--cycling-food", action="store_true",
                     help="rotate local food outages in matched 10%% worlds")
    cli.add_argument("--steady", type=Path, help="compare with a steady-food CSV by seed and tick")
    cli.add_argument("--summarize", type=Path, help="analyse an existing CSV without simulating")
    args = cli.parse_args()
    if args.summarize:
        print(json.dumps(report(args.summarize, args.steady), indent=2))
        return
    if args.steady and not args.cycling_food:
        cli.error("--steady requires a cycling food experiment")
    if args.ticks is None:
        args.ticks = [500, 1000]
        if args.cycling_food:
            args.ticks = [FoodCycle.WARMUP, 500, 1000, *range(2000, 20001, 2000)]
    if args.csv is None:
        args.csv = Path("runs/cycling-food.csv" if args.cycling_food else "runs/permeability.csv")
    if args.steady and args.csv.resolve() == args.steady.resolve():
        cli.error("use different paths for steady input and experiment output")
    if min(args.seeds, args.workers, *args.ticks) < 1:
        cli.error("seeds, ticks and workers must be positive")
    checkpoints = sorted(set(args.ticks))
    tasks = [(seed, checkpoints) for seed in range(args.seeds)]
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool, args.csv.open(
            "w", newline="", encoding="utf8") as output:
        run = partial(run_seed, cycling_food=args.cycling_food)
        for index, rows in enumerate(pool.map(run, tasks)):
            if index == 0:
                writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
                writer.writeheader()
            writer.writerows(rows)
            output.flush()
    print(json.dumps(report(args.csv, args.steady), indent=2))


if __name__ == "__main__":
    main()
