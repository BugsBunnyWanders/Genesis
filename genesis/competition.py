"""Compete two inherited sharing strategies in the same world."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path

import numpy as np

from .colonies import Trial, load_trials
from .lineages import Tracker
from .permeability import distribution


STRATEGIES = ("adhesion", "reserve_fixed")


def assign(world, seed):
    """Randomise within initial adhesion strata, without touching world RNGs."""
    rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(5,)))
    sharing = np.zeros(len(world.ids), dtype=bool)
    for strength in np.unique(world.founder_strength):
        ids = np.flatnonzero(world.founder_strength == strength)
        sharing[rng.permutation(ids)[:len(ids) // 2]] = True
    # Fixed permeability is copied at birth. A zero-permeability family
    # never exchanges energy. Only parent-newborn bonds can form.
    world.permeability[~sharing] = 0.0
    return sharing


def simulate(seed, horizon=20000):
    trial = Trial(seed, "reserve_fixed")
    world = trial.world
    sharing = assign(world, seed)
    tracker = Tracker()
    strategy = []

    def observe(w):
        tracker.observe(w)
        for i in range(len(strategy), len(tracker.colonies)):
            colony = tracker.colonies[i]
            founder = w.lineage[np.searchsorted(w.ids, colony.founders[0])]
            strategy.append(sharing[founder])

    trial.advance(horizon, after_step=observe)
    result = tracker.reproduction(horizon)
    success, depth = result["success"], result["depth"]
    rows = []
    for sharing_enabled, name in enumerate(STRATEGIES):
        live = sharing[world.lineage] == sharing_enabled
        ids = [i for i, flag in enumerate(strategy) if flag == sharing_enabled]
        reproduced = [i for i in ids if i in success]
        rows.append(dict(seed=seed, condition=name, checkpoint=horizon, tick=world.tick,
                         population=int(live.sum()), descendants=int((live & (world.parent >= 0)).sum()),
                         lineages=len(np.unique(world.lineage[live])), colonies=len(ids),
                         splits=sum(bool(tracker.colonies[i].daughters) for i in ids),
                         successful=len(reproduced),
                         repeated=sum(any(d in success for d in success[i]) for i in reproduced),
                         longest=max((depth.get(i, 0) for i in ids), default=0)))
    return rows


def report(path):
    data = load_trials(path, dict.fromkeys(STRATEGIES))
    summary = {}
    for tick, seeds in data.items():
        pairs = [(seeds[s]["reserve_fixed"], seeds[s]["adhesion"]) for s in sorted(seeds)]
        comparisons = {}
        for field in ("descendants", "successful", "repeated"):
            diff = [r[field] - a[field] for r, a in pairs]
            comparisons[field] = dict(**distribution(diff), more=sum(d > 0 for d in diff),
                                      fewer=sum(d < 0 for d in diff), tied=diff.count(0))
        summary[tick] = dict(reserve_minus_adhesion=comparisons,
                             reserve_only=sum(r["population"] > 0 and not a["population"] for r, a in pairs),
                             adhesion_only=sum(a["population"] > 0 and not r["population"] for r, a in pairs),
                             both=sum(min(r["population"], a["population"]) > 0 for r, a in pairs),
                             extinct=sum(max(r["population"], a["population"]) == 0 for r, a in pairs))
    return summary


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seeds", type=int, default=128)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--ticks", type=int, default=20000)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--summarize", type=Path)
    mode.add_argument("--csv", type=Path, default=Path("runs/competition.csv"))
    args = cli.parse_args()
    if min(args.seeds, args.workers, args.ticks) < 1:
        cli.error("seeds, workers and ticks must be positive")
    if not args.summarize:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(max_workers=args.workers) as pool, args.csv.open(
                "w", newline="", encoding="utf8") as stream:
            for n, rows in enumerate(pool.map(simulate, range(args.seeds), [args.ticks] * args.seeds)):
                if not n:
                    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
                    writer.writeheader()
                writer.writerows(rows)
                stream.flush()
    print(json.dumps(report(args.summarize or args.csv), indent=2))


if __name__ == "__main__":
    main()
