"""Phase 3A–C. Does capacity, injury or recurrent learning change the value of signalling?"""
from . import pressures, signalling, signalling_predation
from .colonies import SIGNALLING_CONDITIONS as ARMS, load_trials
from .world import Rules


VARIANTS = {
    "wide8": dict(hidden=8),
    "wide16": dict(hidden=16),
    "injury": dict(injury=True),
    "plastic": dict(full_learning=True),
    "both": dict(injury=True, full_learning=True),
}
CONDITIONS = {f"{name}_{arm}": (name, arm) for name in VARIANTS for arm in ARMS}


def settings(name):
    return dict(hidden=Rules.hidden, injury=0, full_learning=0) | {
        key: int(value) for key, value in VARIANTS[name].items()}


def label(rows, condition):
    """Use a common numeric schema, including in worlds with injury disabled."""
    name, _ = CONDITIONS[condition]
    for row in rows:
        row.update(condition=condition, **settings(name))
        row.setdefault("injuries", 0)
        row.setdefault("injury_energy", 0.)
    return rows


def simulate(task):
    seed, condition, ticks = task
    name, arm = CONDITIONS[condition]
    rows = signalling.simulate((seed, arm, ticks), predation=True, motion_sensing=True,
                               **VARIANTS[name])
    return label(rows, condition)


def compare(current, reference):
    """Paired changes in each arm and in the on-minus-off difference."""
    changes = {arm: [current[s][arm]["descendants"] - reference[s][arm]["descendants"]
                     for s in sorted(current)] for arm in ARMS}
    gap = [on - off for on, off in zip(changes["signalling"], changes["adhesion"])]
    return dict(change_in_gap=pressures.paired(gap),
                **{arm: pressures.paired(dx) for arm, dx in changes.items()})


def report(path, baseline=None):
    archive = load_trials(path, CONDITIONS)
    groups = {name: {} for name in VARIANTS}
    previous = load_trials(baseline, ARMS) if baseline else {}
    if baseline:
        groups["baseline"] = {}
    for tick, worlds in archive.items():
        if baseline:
            if tick not in previous or not worlds.keys() <= previous[tick].keys():
                raise ValueError("Missing baseline checkpoint or seed")
            groups["baseline"][tick] = {s: previous[tick][s] for s in worlds}
        for seed, rows in worlds.items():
            for condition, row in rows.items():
                name, arm = CONDITIONS[condition]
                if not settings(name).items() <= row.items():
                    raise ValueError(f"Incorrect settings for {condition} at tick {tick}")
                groups[name].setdefault(tick, {}).setdefault(seed, {})[arm] = row

    results = {tick: {} for tick in archive}
    for name, data in groups.items():
        summaries = signalling_predation.analyse(data, motion_sensing=True)
        for tick, worlds in data.items():
            result = results[tick][name] = summaries[tick]
            if name == "baseline":
                continue
            for arm in ARMS:
                stats = result["conditions"][arm]
                stats["injuries"] = int(sum(w[arm]["injuries"] for w in worlds.values()))
                stats["injury_energy"] = sum(w[arm]["injury_energy"] for w in worlds.values())
            if baseline:
                result["vs_baseline"] = compare(worlds, groups["baseline"][tick])
            if name == "both":
                for other in ("injury", "plastic"):
                    result[f"vs_{other}"] = compare(worlds, groups[other][tick])
    return results


def main():
    pressures.run(__doc__, "controller-predation.csv", CONDITIONS, simulate, report,
                  baseline_conditions=ARMS)


if __name__ == "__main__":
    main()
