"""Phase 2E. Track natural fragmentation across five matched populations."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import asdict
import json
from pathlib import Path

from .colonies import (CHECKPOINTS, REPRODUCTION_CONDITIONS, SIGNALLING_CONDITIONS,
                       Trial, load_trials)
from .colony_replay import Recording
from .lineages import Tracker
from .permeability import distribution


def census(row, tracker):
    """Use scheduled ticks for follow-up. Extinction ends all active groups."""
    keys = ("seed", "condition", "checkpoint", "tick", "population", "descendants",
            "births", "deaths", "lineages", "descendant_ticks")
    return {**{key: row[key] for key in keys}, **tracker.summary(row["checkpoint"])}


def simulate(task, history=None, replay=None):
    seed, condition, checkpoints = task
    trial = Trial(seed, condition)
    tracker = Tracker()
    movie = Recording(tracker) if replay is not None else None
    rows = []
    for tick in checkpoints:
        row = trial.advance(tick, after_step=movie.observe if movie else tracker.observe)
        rows.append(census(row, tracker))
    if movie:
        movie.write(replay, seed, condition, checkpoints[-1], trial.world.rules.size)
    if history is not None:
        horizon = checkpoints[-1]
        assessment = tracker.reproduction(horizon)
        history.parent.mkdir(parents=True, exist_ok=True)
        data = dict(seed=seed, condition=condition, horizon=horizon, window=100,
                    colonies=[asdict(c) for c in tracker.colonies],
                    successful_daughters=assessment["success"], depth=assessment["depth"])
        history.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
    return rows


def describe(rows):
    def total(key):
        return int(sum(r[key] for r in rows))

    def count(key, minimum=1):
        return sum(r[key] >= minimum for r in rows)

    def ratio(a, b, scale=1):
        return scale * total(a) / total(b) if total(b) else None

    def window(suffix):
        return dict(eligible=total("eligible" + suffix), successful=total("successful" + suffix),
                    successful_worlds=count("successful" + suffix),
                    repeated_worlds=count("repeated" + suffix),
                    three_generations=count("longest" + suffix, 3),
                    branching_worlds=count("branching" + suffix),
                    live_repeats=count("active_depth" + suffix, 2),
                    longest=int(max(r["longest" + suffix] for r in rows)),
                    complete=int(max(r["complete" + suffix] for r in rows)))

    return dict(worlds=len(rows), surviving=count("population"),
                mean_descendants=total("descendants") / len(rows),
                colonies=total("colonies"), split_worlds=count("splits"), splits=total("splits"),
                mean_observed_life=ratio("colony_ticks", "colonies"),
                longest_life=int(max(r["longest_life"] for r in rows)),
                peak=int(max(r["peak"] for r in rows)),
                max_span=int(max(r["span"] for r in rows)),
                without_death=total("without_death"),
                no_death_repeat_worlds=count("no_death_depth", 2),
                persistent=total("persistent"), followed=total("followed"),
                followed_daughters=total("followed_daughters"),
                dissolved_by_400=total("dissolved_by_400"), failed_by_400=total("failed_by_400"),
                reproduced_by_400=total("reproduced_by_400"),
                repeated_by_400=total("repeated_by_400"),
                branching_by_400=total("branching_by_400"),
                small_per_10000=ratio("small_success", "small_ticks", 10000),
                large_per_10000=ratio("large_success", "large_ticks", 10000),
                windows={w: window("" if w == 100 else f"_{w}") for w in (10, 100, 400)})


def report(path):
    data = load_trials(path, REPRODUCTION_CONDITIONS)
    result = {}
    for tick, worlds in sorted(data.items()):
        arms = {name: [worlds[s][name] for s in sorted(worlds)] for name in REPRODUCTION_CONDITIONS}
        comparisons = {}
        for arm, rows in arms.items():
            if arm == "adhesion":
                continue
            pairs = list(zip(rows, arms["adhesion"]))
            effect = dict(descendants=distribution(a["descendants"] - b["descendants"]
                                                   for a, b in pairs))
            if arm != "independent":
                effect["successful"] = distribution(a["successful"] - b["successful"]
                                                    for a, b in pairs)
                effect["repeated_worlds"] = distribution(int(a["repeated"] > 0) - int(b["repeated"] > 0)
                                                         for a, b in pairs)
            comparisons[f"{arm}_minus_adhesion"] = effect
        result[tick] = dict(conditions={arm: describe(rows) for arm, rows in arms.items()},
                            comparisons=comparisons)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seeds", type=int, default=128)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--ticks", type=int, nargs="+", default=CHECKPOINTS)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--csv", type=Path, help="write matched observations to this CSV")
    mode.add_argument("--summarize", type=Path, help="analyse a saved comparison")
    mode.add_argument("--history", type=Path, help="save one world's full colony genealogy as JSON")
    mode.add_argument("--replay", type=Path, help="replay one world's longest successful chain")
    cli.add_argument("--seed", type=int, help="world seed for --history or --replay")
    cli.add_argument("--condition", choices=REPRODUCTION_CONDITIONS | SIGNALLING_CONDITIONS,
                     help="rule for --history or --replay")
    args = cli.parse_args()
    if min(*args.ticks, args.workers, args.seeds) <= 0:
        cli.error("ticks, seeds and workers must be positive")
    ticks = sorted(set(args.ticks))
    if args.history or args.replay:
        if args.seed is None or args.seed < 0 or not args.condition:
            cli.error("recording needs a nonnegative --seed and a --condition")
        if args.replay and args.replay.suffix.lower() != ".html":
            cli.error("use an .html file for the replay")
        rows = simulate((args.seed, args.condition, ticks), args.history, args.replay)
        print(json.dumps(rows[-1], indent=2))
        return
    if args.seed is not None or args.condition:
        cli.error("--seed and --condition apply only to --history or --replay")
    if args.summarize:
        print(json.dumps(report(args.summarize), indent=2))
        return
    path = args.csv or Path("runs/reproduction.csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    tasks = [(seed, arm, ticks) for seed in range(args.seeds) for arm in REPRODUCTION_CONDITIONS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool, path.open(
            "w", newline="", encoding="utf8") as stream:
        for index, rows in enumerate(pool.map(simulate, tasks)):
            if not index:
                writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
                writer.writeheader()
            writer.writerows(rows)
            stream.flush()
    print(json.dumps(report(path), indent=2))


if __name__ == "__main__":
    main()
