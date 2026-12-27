"""Phase 3. Does local signalling help prey when predators are introduced?"""
from functools import partial

from . import predation, pressures, signalling
from .colonies import SIGNALLING_CONDITIONS as CONDITIONS, load_trials
from .predators import Predators


simulate = partial(signalling.simulate, predation=True)


def report(path, baseline=None, *, motion_sensing=False):
    data = load_trials(path, CONDITIONS)
    previous = load_trials(baseline, CONDITIONS) if baseline else {}
    return analyse(data, previous, motion_sensing=motion_sensing)


def analyse(data, previous=None, *, motion_sensing=False):
    results = signalling.analyse(data)
    for tick, worlds in data.items():
        seeds = sorted(worlds)
        pairs = [(worlds[s]["signalling"], worlds[s]["adhesion"]) for s in seeds]
        if "introduced" not in pairs[0][0]:
            raise ValueError("Expected signalling observations with predators")
        if ("motion_decisions" in pairs[0][0]) != motion_sensing:
            raise ValueError("Motion sensing setting does not match the experiment")
        for name in CONDITIONS:
            rows = [worlds[s][name] for s in seeds]
            stats = results[tick]["conditions"][name]
            stats.update(predation.describe(rows))
            if motion_sensing:
                for key in ("motion_decisions", "motion_received", "motion_changes"):
                    stats[key] = int(sum(row[key] for row in rows))
                stats["motion_change_fraction"] = (stats["motion_changes"] / stats["motion_received"]
                                                   if stats["motion_received"] else None)

        effect = results[tick]["signalling_minus_adhesion"]
        effect["alive_ticks"] = pressures.paired([
            predation.alive_ticks(on) - predation.alive_ticks(off) for on, off in pairs])
        effect["both_exposed"] = pressures.paired([
            on["descendants"] - off["descendants"] for on, off in pairs
            if on["introduced"] and off["introduced"]])
        if previous:
            if tick not in previous or not worlds.keys() <= previous[tick].keys():
                raise ValueError("Baseline is missing a requested seed or checkpoint")
            old = previous[tick]
            control = old[seeds[0]]["adhesion"]
            if motion_sensing:
                if "introduced" not in control or "motion_decisions" in control:
                    raise ValueError("Use the predation CSV with signalling and no motion sensor")
                results[tick]["motion_minus_no_motion"] = {
                    name: pressures.paired([worlds[s][name]["descendants"] -
                                            old[s][name]["descendants"] for s in seeds])
                    for name in CONDITIONS}
            elif "introduced" in control or "motion_decisions" in control:
                raise ValueError("Use the predator-free signalling CSV as baseline")
            elif tick < Predators.FIRST:
                for s in seeds:
                    for name in CONDITIONS:
                        if not old[s][name].items() <= worlds[s][name].items():
                            raise ValueError(f"Mismatch before predation for seed {s} at tick {tick}")
            # Each seed contributes one four-world difference, including extinctions.
            effect["change_in_gap"] = pressures.paired([
                on["descendants"] - off["descendants"]
                - old[s]["signalling"]["descendants"] + old[s]["adhesion"]["descendants"]
                for s, (on, off) in zip(seeds, pairs)])
    return results


def main():
    pressures.run(__doc__, "signalling-predation.csv", CONDITIONS, simulate, report,
                  baseline_conditions=CONDITIONS)


if __name__ == "__main__":
    main()
