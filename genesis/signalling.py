"""Phase 3. Compare local signalling with adhesion alone in matched worlds."""
from . import pressures
from .colonies import SIGNALLING_CONDITIONS as CONDITIONS, Trial, load_trials
from .lineages import Tracker
from .reproduction import census, describe


def simulate(task, *, predation=False, motion_sensing=False, **controller):
    seed, condition, ticks = task
    trial = Trial(seed, condition, predation=predation, motion_sensing=motion_sensing, **controller)
    tracker = Tracker()
    rows = []
    for tick in ticks:
        row = census(trial.advance(tick, after_step=tracker.observe), tracker)
        channel = trial.world.signals
        row.update(channel.stats() if channel else
                   dict(signal_decisions=0, signal_received=0, signal_changes=0))
        if predation:
            row.update(trial.world.pressure_stats())
        if motion_sensing:
            row.update(trial.world.motion.stats())
        rows.append(row)
    return rows


def report(path, baseline=None):
    return analyse(load_trials(path, CONDITIONS))


def analyse(data):
    """Compare signalling with silence within each seed and environment."""
    results = {}
    for tick, worlds in sorted(data.items()):
        seeds = sorted(worlds)
        pairs = [(worlds[s]["signalling"], worlds[s]["adhesion"]) for s in seeds]
        summary = {}
        for name in CONDITIONS:
            rows = [worlds[s][name] for s in seeds]
            stats = describe(rows)
            for key in ("signal_decisions", "signal_received", "signal_changes"):
                stats[key] = int(sum(r[key] for r in rows))
            stats["changed_worlds"] = sum(r["signal_changes"] > 0 for r in rows)
            # Pool decisions and also weight worlds equally. A silent world
            # has no defined response rate, even when it survives.
            rates = [r["signal_changes"] / r["signal_received"] for r in rows
                     if r["signal_received"]]
            stats["change_fraction"] = (stats["signal_changes"] / stats["signal_received"]
                                        if rates else None)
            stats["mean_world_change_fraction"] = sum(rates) / len(rates) if rates else None
            summary[name] = stats

        effects = {key: pressures.paired([on[key] - off[key] for on, off in pairs])
                   for key in ("descendants", "successful")}
        for name, key, minimum in (("survival", "population", 1),
                                   ("repeated_worlds", "longest", 2),
                                   ("repeated_worlds_10", "longest_10", 2),
                                   ("repeated_worlds_400", "longest_400", 2)):
            effects[name] = pressures.paired([
                int(on[key] >= minimum) - int(off[key] >= minimum) for on, off in pairs])
        if tick - 4000 in data:
            previous = data[tick - 4000]
            effects["last_4000"] = pressures.paired([
                (on["descendant_ticks"] - off["descendant_ticks"]
                 - previous[s]["signalling"]["descendant_ticks"]
                 + previous[s]["adhesion"]["descendant_ticks"]) / 4000
                for s, (on, off) in zip(seeds, pairs)])
        results[tick] = dict(conditions=summary, signalling_minus_adhesion=effects)
    return results


def main():
    pressures.run(__doc__, "signalling.csv", CONDITIONS, simulate, report, baseline_conditions=None)


if __name__ == "__main__":
    main()
