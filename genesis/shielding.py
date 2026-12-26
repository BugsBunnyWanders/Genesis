"""Phase 2F-B. Test directional hazards against independent and uniform-exposure controls."""
from . import pressures
from .hazards import Pulses

CONDITIONS = (*pressures.CONDITIONS, "uniform_independent", "uniform_adhesion")


def start(seed, condition):
    uniform = condition.startswith("uniform_")
    return pressures.start(seed, condition.removeprefix("uniform_"),
                           hazards="uniform" if uniform else "shielded")


def simulate(task):
    seed, condition, ticks = task
    trial, minority = start(seed, condition)
    return pressures.follow(trial, minority, condition, ticks)


def describe(rows):
    def total(key):
        return sum(r[key] for r in rows)

    def count(key, at_least=1):
        return sum(r[key] >= at_least for r in rows)

    exposures = int(total("exposures"))
    unblocked = exposures * Pulses.DOSE
    saved = unblocked - total("damage")
    return dict(worlds=len(rows), surviving=count("population"),
                mean_descendants=total("descendants") / len(rows),
                exposures=exposures, sheltered=int(total("sheltered")),
                fraction_blocked=saved / unblocked if unblocked else None,
                group_fraction=total("group_protection") / saved if saved else None,
                spared=int(total("spared")), pulse_rescues=int(total("pulse_rescues")),
                pulse_deaths=int(total("pulse_deaths")),
                successful_splits=int(total("successful")), reproduced_worlds=count("longest"),
                repeat_worlds=count("longest", 2), longest=int(max(r["longest"] for r in rows)))


def report(path, baseline=None):
    controls = (("independent", "uniform_independent"), ("adhesion", "uniform_adhesion"),
                ("uniform_adhesion", "uniform_independent"))
    results, data = pressures.analyse(path, baseline, CONDITIONS, describe, controls)
    for tick, worlds in data.items():
        # Does geometric shielding change the advantage of permitting bonds?
        changes = []
        for seed in sorted(worlds):
            rows = worlds[seed]
            shaded = rows["adhesion"]["descendants"] - rows["independent"]["descendants"]
            uniform = rows["uniform_adhesion"]["descendants"] - rows["uniform_independent"]["descendants"]
            changes.append(shaded - uniform)
        results[tick]["shielding_interaction"] = pressures.paired(changes)
    return results


def main():
    pressures.run(__doc__, "shielding.csv", CONDITIONS, simulate, report)


if __name__ == "__main__":
    main()
