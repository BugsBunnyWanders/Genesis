"""Phase 2F-A. Paired food barriers, attachment, sharing and a rare-founder test."""
from . import pressures
from .pressures import CHECKPOINTS, CONDITIONS, RARE, family_gap, paired


def start(seed, condition):
    return pressures.start(seed, condition, hard_shells=True)


def simulate(task):
    seed, condition, ticks = task
    trial, minority = start(seed, condition)
    return pressures.follow(trial, minority, condition, ticks)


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


def report(path, baseline=None):
    return pressures.analyse(path, baseline, CONDITIONS, describe)[0]


def main():
    pressures.run(__doc__, "hard-food.csv", CONDITIONS, simulate, report)


if __name__ == "__main__":
    main()
