"""Phase 2F-C. Matched predator and prey populations."""
from . import pressures
from .pressures import CONDITIONS


def start(seed, condition):
    return pressures.start(seed, condition, predation=True)


def simulate(task):
    seed, condition, ticks = task
    trial, minority = start(seed, condition)
    return pressures.follow(trial, minority, condition, ticks)


def describe(rows):
    def total(key):
        return int(sum(r[key] for r in rows))

    def count(key, at_least=1):
        return sum(r[key] >= at_least for r in rows)

    totals = ("detections", "contacts", "captures", "escapes", "depleted",
              "linked_contacts", "linked_captures", "contact_ruptures",
              "prevented_fits", "extra_fits", "predator_births", "predator_deaths",
              "predator_ticks")
    return dict(worlds=len(rows), surviving=count("population"),
                mean_descendants=total("descendants") / len(rows),
                exposed_worlds=count("introduced"), hunted_worlds=count("captures"),
                predator_reproduced=count("predator_births"), predator_surviving=count("predators"),
                coexisting=sum(r["population"] > 0 and r["predators"] > 0 for r in rows),
                predator_depth=int(max(r["predator_depth"] for r in rows)),
                successful_splits=total("successful"), reproduced_worlds=count("longest"),
                repeat_worlds=count("longest", 2), longest=int(max(r["longest"] for r in rows)),
                **{key: total(key) for key in totals})


def alive_ticks(row):
    """Count ticks ending with living prey, even after hunters outlast them."""
    return row["checkpoint"] if row["population"] else row["prey_extinction"] - 1


def report(path, baseline=None):
    results, data = pressures.analyse(path, baseline, CONDITIONS, describe)
    for tick, worlds in data.items():
        for name, effect in results[tick]["comparisons"].items():
            a, b = name.split("_minus_")
            effect["alive_ticks"] = pressures.paired([
                alive_ticks(worlds[s][a]) - alive_ticks(worlds[s][b]) for s in sorted(worlds)])
    return results


def main():
    pressures.run(__doc__, "predation.csv", CONDITIONS, simulate, report)


if __name__ == "__main__":
    main()
