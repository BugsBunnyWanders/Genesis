"""Phase 4. Compare balanced, inherited and regulated cells under wide-mouth predation."""
from . import pressures, traits
from .colonies import Trial, load_trials
from .ingestion_predation import RADII
from .lineages import Tracker
from .permeability import distribution
from .reproduction import census, describe


MODES = {"balanced": "off", "inherited": "inherited", "regulated": "regulated"}
ARMS = ("independent", "adhesion")
CONDITIONS = {f"{name}_{arm}": (mode, arm) for name, mode in MODES.items() for arm in ARMS}


def simulate(task, *, hazards="off", tracker=None):
    seed, name, ticks = task
    mode, arm = CONDITIONS[name]
    trial = Trial(seed, arm, signalling=True, motion_sensing=True, full_learning=True,
                  predation=True, physical_ingestion=True, mouth_radius=RADII["wide"],
                  specialisation=mode, hazards=hazards)
    w = trial.world
    if tracker is None:
        tracker = Tracker()
    rows = []
    for tick in ticks:
        row = census(trial.advance(tick, after_step=tracker.observe), tracker)
        row.update(condition=name, adhesion=int(w.rules.adhesion), mouth_radius=w.rules.mouth_radius,
                   physical_ingestion=int(w.rules.physical_ingestion),
                   mutable=int(mode != "off"), regulated=int(mode == "regulated"),
                   transferred=w.transferred, **traits.census(w))
        row.update(w.pressure_stats())
        row.update(w.signals.stats())
        row.update(w.motion.stats())
        rows.append(row)
    return rows


def differences(worlds, treatment, reference):
    """Pair by seed first, then estimate how much the effect depends on adhesion."""
    def measures(row):
        return dict(descendants=row["descendants"], survival=int(row["population"] > 0),
                    stored_energy=row["stored_energy"], successful=row["successful"],
                    repeated=int(row["longest"] >= 2), live_repeats=int(row["active_depth"] >= 2))

    changes = {}
    for arm in ARMS:
        pairs = [(measures(worlds[s][f"{treatment}_{arm}"]),
                  measures(worlds[s][f"{reference}_{arm}"])) for s in sorted(worlds)]
        changes[arm] = {key: [x[key] - y[key] for x, y in pairs] for key in pairs[0][0]}
    changes["change_in_gap"] = {
        key: [a - b for a, b in zip(values, changes["independent"][key])]
        for key, values in changes["adhesion"].items()}
    return changes


def compare(worlds, treatment, reference):
    changes = differences(worlds, treatment, reference)
    return {arm: {k: pressures.paired(v) for k, v in group.items()} for arm, group in changes.items()}


def validate(rows, mode, arm, name, tick):
    expected = dict(adhesion=int(arm == "adhesion"), mutable=int(mode != "off"),
                    regulated=int(mode == "regulated"), mouth_radius=RADII["wide"],
                    physical_ingestion=1, transferred=0)
    if any(not expected.items() <= r.items() for r in rows):
        raise ValueError(f"Inconsistent settings at {name}, tick {tick}")


def report(path, baseline=None):
    results = {}
    for tick, worlds in sorted(load_trials(path, CONDITIONS).items()):
        summaries = {}
        for name, (mode, arm) in CONDITIONS.items():
            rows = [worlds[s][name] for s in sorted(worlds)]
            validate(rows, mode, arm, name, tick)
            stats = describe(rows)
            for key in ("stored_energy", "allocation_change", "within_colony", "bonded",
                        *(f"share_{trait}" for trait in traits.TRAITS)):
                stats[key] = distribution([r[key] for r in rows])
            summaries[name] = stats
        contrasts = {f"{a}_minus_{b}": compare(worlds, a, b) for a, b in (
            ("inherited", "balanced"), ("regulated", "balanced"), ("regulated", "inherited"))}
        results[tick] = dict(conditions=summaries, comparisons=contrasts)
    return results


if __name__ == "__main__":
    pressures.run(__doc__, "specialisation.csv", CONDITIONS, simulate, report, baseline_conditions=None)
