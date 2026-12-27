"""Phase 3D. Does resistance to mouth closure change selection for adhesion?"""
import numpy as np

from . import pressures
from .colonies import Trial, load_trials
from .lineages import Tracker
from .predators import Predators
from .reproduction import census, describe


RADII = {"standard": Predators.MOUTH, "narrow": .45, "wide": .75}
MECHANISMS = ("legacy", "physical")
POPULATIONS = ("independent", "adhesion", "rare")
CONDITIONS = {f"{mode}_{size}_{arm}": (mode, size, arm)
              for size in RADII for mode in MECHANISMS for arm in POPULATIONS}


def start(seed, condition):
    mode, size, arm = CONDITIONS[condition]
    trial = Trial(seed, "independent" if arm == "independent" else "adhesion",
                  predation=True, motion_sensing=True, full_learning=True, signalling=True,
                  physical_ingestion=mode == "physical", mouth_radius=RADII[size])
    w = trial.world
    # Copy the founder lottery without advancing any of the simulation streams.
    lottery = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(0,)))
    order = lottery.permutation(w.rules.founders)
    if arm == "rare":
        w.founder_strength[order[3:]] = 0.
        w.strength[:] = w.founder_strength
    return trial, order


def simulate(task):
    seed, condition, ticks = task
    trial, order = start(seed, condition)
    w = trial.world
    rules = w.rules
    tracker = Tracker()
    rows = []
    for tick in ticks:
        row = census(trial.advance(tick, after_step=tracker.observe), tracker)
        counts = np.bincount(w.lineage[w.parent >= 0], minlength=rules.founders)
        row.update(condition=condition, mouth_radius=rules.mouth_radius,
                   physical_ingestion=int(rules.physical_ingestion), adhesion=int(rules.adhesion),
                   strong_founders=int(np.count_nonzero(w.founder_strength)),
                   marked_30=int(counts[order[:30]].sum()), marked_3=int(counts[order[:3]].sum()),
                   mean_strength=float(w.strength.mean()) if len(w.ids) else None,
                   bonded=len({i for b in w.bonds for i in (b.parent, b.child)}),
                   formed=w.formed, ruptures=w.ruptures, lost_to_death=w.lost_to_death,
                   bonds=len(w.bonds), transferred=w.transferred, hidden=rules.hidden,
                   full_learning=int(rules.full_learning), injury=int(rules.injury),
                   injuries=w.predators.injuries, injury_energy=w.predators.injury_energy)
        row.update(w.signals.stats())
        row.update(w.motion.stats())
        row.update(w.pressure_stats())
        if not rules.physical_ingestion:
            row.update(w.predators.closure_stats())
        rows.append(row)
    return rows


def family_gap(row, arm):
    """Descendants per marked founder minus descendants per other founder."""
    n = 3 if arm == "rare" else 30
    marked = row[f"marked_{n}"]
    return marked / n - (row["descendants"] - marked) / (60 - n)


def compare(worlds, size, arm, earlier=None):
    """Pair within a seed before comparing physical and legacy effects."""
    effects = {}
    for mode in MECHANISMS:
        treatment = f"{mode}_{size}_{arm}"
        reference = f"{mode}_{size}_independent"
        gaps = []
        for seed in sorted(worlds):
            a, b = worlds[seed][treatment], worlds[seed][reference]
            gap = dict(descendants=a["descendants"] - b["descendants"],
                       survival=int(a["population"] > 0) - int(b["population"] > 0),
                       founder_gap=family_gap(a, arm) - family_gap(b, arm),
                       successful=a["successful"] - b["successful"],
                       repeated=int(a["longest"] >= 2) - int(b["longest"] >= 2),
                       live_repeats=int(a["active_depth"] >= 2) - int(b["active_depth"] >= 2))
            if earlier is not None:
                before = earlier[seed]
                gap["last_4000"] = (a["descendant_ticks"] - b["descendant_ticks"]
                                    - before[treatment]["descendant_ticks"]
                                    + before[reference]["descendant_ticks"]) / 4000
            gaps.append(gap)
        effects[mode] = {k: [g[k] for g in gaps] for k in gaps[0]}
    effects["change_in_gap"] = {
        k: [x - y for x, y in zip(values, effects["legacy"][k])]
        for k, values in effects["physical"].items()}
    return {name: {key: pressures.paired(values) for key, values in group.items()}
            for name, group in effects.items()}


def summarize(rows):
    stats = describe(rows)
    stats.update(coexisting=sum(r["population"] > 0 and r["predators"] > 0 for r in rows),
                 introduced=sum(r["introduced"] > 0 for r in rows),
                 marked_3_worlds=sum(r["marked_3"] > 0 for r in rows),
                 marked_30_worlds=sum(r["marked_30"] > 0 for r in rows))
    for key in ("population", "descendants", "marked_30", "marked_3", "bonded", "contacts",
                "captures", "linked_contacts", "linked_captures", "disk_blocks", "bond_blocks",
                "linked_blocks", "contested", "jaw_ruptures", "extra_cells", "multi_meals",
                "reopen_ticks"):
        stats[key] = int(sum(r[key] for r in rows))
    stats["mean_strength_survivors"] = (
        sum(r["mean_strength"] or 0. for r in rows) / stats["surviving"]
        if stats["surviving"] else None)
    return stats


def report(path, baseline=None):
    archive = load_trials(path, CONDITIONS)
    results = {}
    for tick, worlds in sorted(archive.items()):
        conditions = {}
        for name, (mode, size, arm) in CONDITIONS.items():
            rows = [worlds[s][name] for s in sorted(worlds)]
            expected = dict(mouth_radius=RADII[size], physical_ingestion=int(mode == "physical"),
                            adhesion=int(arm != "independent"), strong_founders=3 if arm == "rare" else 30,
                            hidden=4, full_learning=1, injury=0, transferred=0.)
            if any(not expected.items() <= r.items() for r in rows):
                raise ValueError(f"Incorrect settings for {name} at tick {tick}")
            conditions[name] = summarize(rows)
        comparisons = {f"{size}_{arm}": compare(worlds, size, arm, archive.get(tick - 4000))
                       for size in RADII for arm in ("adhesion", "rare")}
        results[tick] = dict(conditions=conditions, comparisons=comparisons)
    return results


if __name__ == "__main__":
    pressures.run(__doc__, "ingestion-predation.csv", CONDITIONS, simulate, report,
                  baseline_conditions=None)
