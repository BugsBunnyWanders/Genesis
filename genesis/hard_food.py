"""Phase 2F-A. Paired food barriers, attachment, sharing and a rare-founder test."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path

import numpy as np

from .colonies import CHECKPOINTS, REPRODUCTION_CONDITIONS, Trial, load_trials
from .lineages import Tracker
from .permeability import distribution


RARE = "rare_adhesion"
CONDITIONS = (*REPRODUCTION_CONDITIONS, RARE)


def start(seed, condition):
    trial = Trial(seed, "adhesion" if condition == RARE else condition, hard_shells=True)
    w = trial.world
    # Reproduce the founder lottery with a separate generator. This gives
    # exactly the same six labelled families in the neutral control.
    lottery = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(0,)))
    minority = lottery.permutation(len(w.ids))[:6]
    if condition == RARE:
        w.founder_strength[:] = 0
        w.founder_strength[minority] = 0.8
        w.strength[:] = w.founder_strength
    return trial, minority


def simulate(task):
    seed, condition, ticks = task
    trial, minority = start(seed, condition)
    w = trial.world
    tracker = Tracker()
    rows = []
    for tick in ticks:
        r = trial.advance(tick, after_step=tracker.observe)
        live = w.parent >= 0
        counts = np.bincount(w.lineage[live], minlength=w.rules.founders)
        colonies = tracker.reproduction(tick)
        rows.append(dict(seed=seed, condition=condition, checkpoint=tick, tick=w.tick,
                         population=r["population"], descendants=r["descendants"],
                         births=w.births, deaths=w.deaths, lineages=r["lineages"],
                         descendant_ticks=r["descendant_ticks"],
                         minority_descendants=int(counts[minority].sum()),
                         adhesive_descendants=int(counts[w.founder_strength > 0].sum()),
                         mean_strength=float(w.strength.mean()) if len(w.ids) else None,
                         formed=w.formed, transferred=w.transferred,
                         colonies=len(tracker.colonies), successful=colonies["successful"],
                         repeated=colonies["repeated"], longest=colonies["longest"],
                         **w.shells.stats()))
    return rows


def paired(values):
    """The seed is the replicate, including zeros after extinction."""
    return dict(**distribution(values), more=sum(x > 0 for x in values),
                fewer=sum(x < 0 for x in values), tied=values.count(0))


def describe(rows):
    def total(field):
        return sum(row[field] for row in rows)

    def count(field, minimum=1):
        return sum(row[field] >= minimum for row in rows)

    return dict(worlds=len(rows), surviving=count("population"),
                mean_descendants=total("descendants") / len(rows),
                openings=int(total("openings")), solo=int(total("solo")),
                crowded=int(total("crowded")), opened_worlds=count("openings"),
                mean_harvest=total("harvest") / len(rows),
                harvest_fraction=total("harvest") / total("intake") if total("intake") else None,
                successful_splits=int(total("successful")), reproduced_worlds=count("longest"),
                repeat_worlds=count("longest", 2), longest=int(max(r["longest"] for r in rows)))


def family_gap(row, rare):
    """Living descendants per initially adhesive founder minus the other founders."""
    n = 6 if rare else 30
    marked = row["minority_descendants" if rare else "adhesive_descendants"]
    return marked / n - (row["descendants"] - marked) / (60 - n)


def report(path, baseline=None):
    data = load_trials(path, dict.fromkeys(CONDITIONS))
    previous = load_trials(baseline, REPRODUCTION_CONDITIONS) if baseline else {}
    comparisons = [(name, "independent") for name in CONDITIONS if name != "independent"]
    comparisons += [(name, "adhesion") for name in ("fixed", "reserve_fixed", "conditional_mutable")]
    results = {}
    for tick, worlds in sorted(data.items()):
        seeds = sorted(worlds)
        if baseline and (tick not in previous or not worlds.keys() <= previous[tick].keys()):
            raise ValueError("Baseline is missing a requested seed or checkpoint")
        arms = {a: [worlds[s][a] for s in seeds] for a in CONDITIONS}
        effects = {}
        for a, b in comparisons:
            pairs = list(zip(arms[a], arms[b]))
            dx = [x["descendants"] - y["descendants"] for x, y in pairs]
            effect = dict(descendants=paired(dx),
                          survival=paired([int(x["population"] > 0) - int(y["population"] > 0)
                                           for x, y in pairs]))
            if tick - 4000 in data:
                # Cumulative totals stop at extinction, so later ticks contribute zero.
                earlier = data[tick - 4000]
                effect["last_4000"] = paired([
                    (x["descendant_ticks"] - y["descendant_ticks"]
                     - earlier[s][a]["descendant_ticks"] + earlier[s][b]["descendant_ticks"]) / 4000
                    for s, (x, y) in zip(seeds, pairs)])
            if b == "independent":
                rare = a == RARE
                effect["founder_gap"] = paired([family_gap(x, rare) - family_gap(y, rare)
                                               for x, y in pairs])
            if baseline and a != RARE:
                # A smaller disadvantage in the new environment need not be a win.
                old = previous[tick]
                effect["change_in_gap"] = paired([
                    d - (old[s][a]["descendants"] - old[s][b]["descendants"])
                    for s, d in zip(seeds, dx)])
            effects[f"{a}_minus_{b}"] = effect
        results[tick] = dict(conditions={a: describe(rows) for a, rows in arms.items()},
                             comparisons=effects)
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seeds", type=int, default=128)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--ticks", type=int, nargs="+", default=CHECKPOINTS)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--csv", type=Path, default=Path("runs/hard-food.csv"))
    mode.add_argument("--summarize", type=Path)
    cli.add_argument("--baseline", type=Path, help="matched Phase 2E reproduction CSV without shells")
    args = cli.parse_args()
    if min(*args.ticks, args.workers, args.seeds) <= 0:
        cli.error("ticks, workers and seeds must be positive")
    if not args.summarize:
        ticks = sorted(set(args.ticks))
        if args.baseline:
            if args.csv.resolve() == args.baseline.resolve():
                cli.error("output would overwrite the baseline")
            previous = load_trials(args.baseline, REPRODUCTION_CONDITIONS)
            if any(t not in previous or not set(range(args.seeds)) <= previous[t].keys()
                   for t in ticks):
                cli.error("baseline is missing a requested seed or checkpoint")
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        tasks = [(s, arm, ticks) for s in range(args.seeds) for arm in CONDITIONS]
        with ProcessPoolExecutor(args.workers) as pool, args.csv.open(
                "w", encoding="utf8", newline="") as stream:
            for n, rows in enumerate(pool.map(simulate, tasks)):
                if not n:
                    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
                    writer.writeheader()
                writer.writerows(rows)
                stream.flush()
    print(json.dumps(report(args.summarize or args.csv, args.baseline), indent=2))


if __name__ == "__main__":
    main()
