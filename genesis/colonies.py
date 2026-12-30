"""Matched cycling-food experiments on patch layout, bond tolerance and sharing."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import replace
import json
from pathlib import Path

import numpy as np

from .physics import components
from .permeability import distribution
from .world import Rules, World


CHECKPOINTS = (200, 500, 1000, *range(2000, 20001, 2000))
SAMPLE_EVERY = 10
MIN_COLONY = 4
TOLERANCE = 2.5

_standard = Rules(cycling_food=True, sharing_rate=0.10)
_combined = replace(_standard, rich_patches=True, bond_tolerance=TOLERANCE)
CONDITIONS = {
    "standard": _standard,
    "rich": replace(_standard, rich_patches=True),
    "tolerant": replace(_standard, bond_tolerance=TOLERANCE),
    "combined": _combined,
    "no_sharing": replace(_combined, sharing_rate=0.0),
    "mutable": replace(_combined, evolve_permeability=True),
}
# Hold both the original patch layout and the higher extension limit fixed.
_fixed = CONDITIONS["tolerant"]
SHARING_CONDITIONS = {
    "adhesion": replace(_fixed, sharing_rate=0.0),
    "fixed": _fixed,
    "evolving": replace(_fixed, evolve_permeability=True),
}
CONDITIONAL = {
    "conditional_fixed": replace(_fixed, conditional_sharing=True),
    "conditional_mutable": replace(SHARING_CONDITIONS["evolving"], conditional_sharing=True),
}
PASSIVE_BY_RATE = {"fixed": "fixed", "mutable": "evolving"}
SINGLE_LIMITS = {
    f"{trait}_{rate}": replace(CONDITIONAL[f"conditional_{rate}"], evolving_limit=trait)
    for rate in PASSIVE_BY_RATE for trait in ("reserve", "threshold")
}
REPRODUCTION_CONDITIONS = {
    "independent": replace(SHARING_CONDITIONS["adhesion"], adhesion=False),
    "adhesion": SHARING_CONDITIONS["adhesion"],
    "fixed": SHARING_CONDITIONS["fixed"],
    "reserve_fixed": SINGLE_LIMITS["reserve_fixed"],
    "conditional_mutable": CONDITIONAL["conditional_mutable"],
}
SIGNALLING_CONDITIONS = {
    "adhesion": SHARING_CONDITIONS["adhesion"],
    "signalling": replace(SHARING_CONDITIONS["adhesion"], signalling=True),
}
_RULES = {**CONDITIONS, **SHARING_CONDITIONS, **CONDITIONAL, **SINGLE_LIMITS,
          **REPRODUCTION_CONDITIONS, **SIGNALLING_CONDITIONS}


class Trial:
    """A single world. Feeding observations never affect the simulation."""

    def __init__(self, seed, condition, *, hard_shells=False, hazards="off", predation=False,
                 motion_sensing=False, hidden=Rules.hidden, injury=False, full_learning=False,
                 physical_ingestion=False, mouth_radius=Rules.mouth_radius, signalling=None,
                 specialisation=Rules.specialisation):
        self.seed = seed
        self.condition = condition
        rules = _RULES[condition]
        self.world = World(seed, replace(rules, hard_shells=hard_shells,
                                         signalling=rules.signalling if signalling is None else signalling,
                                         physical_ingestion=physical_ingestion, mouth_radius=mouth_radius,
                                         specialisation=specialisation,
                                         hazards=hazards, predation=predation,
                                         motion_sensing=motion_sensing, hidden=hidden,
                                         injury=injury, full_learning=full_learning))
        self.peak = self.peak_tick = self.colony_samples = self.mixed_samples = 0
        self.colony_cell_samples = self.cell_samples = self.descendant_ticks = 0

    def observe(self, world, intake):
        """Sample after foraging but before sharing, death or newborn attachment."""
        self.cell_samples += len(intake)
        if not world.bonds:
            return
        fed = set(world.ids[intake > 0])
        large = mixed = False
        for group in components(world.bonds):
            if len(group) > self.peak:
                self.peak = len(group)
                self.peak_tick = world.tick
            if len(group) >= MIN_COLONY:
                large = True
                self.colony_cell_samples += len(group)
                if 0 < len(group & fed) < len(group):
                    mixed = True
        self.colony_samples += int(large)
        self.mixed_samples += int(mixed)

    def advance(self, checkpoint, after_step=None):
        w = self.world
        while w.tick < checkpoint and w.populated():
            sample = (w.tick + 1) % SAMPLE_EVERY == 0
            w.step(self.observe if sample else None)
            if after_step is not None:
                after_step(w)
            self.descendant_ticks += int(np.count_nonzero(w.parent >= 0))
        return dict(seed=self.seed, condition=self.condition, checkpoint=checkpoint,
                    tick=w.tick, population=len(w.energy),
                    descendants=int(np.count_nonzero(w.parent >= 0)), births=w.births,
                    deaths=w.deaths, lineages=len(np.unique(w.lineage)),
                    largest_group=w.stats()["largest_group"], peak=self.peak, peak_tick=self.peak_tick,
                    colony_samples=self.colony_samples, mixed_samples=self.mixed_samples,
                    cell_samples=self.cell_samples, colony_cell_samples=self.colony_cell_samples,
                    descendant_ticks=self.descendant_ticks, rescues=w.rescues,
                    deferred_divisions=w.deferred_divisions, transferred=w.transferred,
                    **w.membrane_stats(), **w.sharing_stats())


def simulate(task):
    seed, condition, checkpoints = task
    trial = Trial(seed, condition)
    return [trial.advance(t) for t in checkpoints]


# Each comparison subtracts the second condition from the first.
CONTRASTS = (
    ("combined", "no_sharing"), ("mutable", "combined"), ("mutable", "no_sharing"),
    ("rich", "standard"), ("tolerant", "standard"), ("combined", "rich"),
    ("combined", "tolerant"), ("combined", "standard"),
)
SHARING_CONTRASTS = (
    ("fixed", "adhesion"), ("evolving", "adhesion"), ("evolving", "fixed"),
)
CONDITIONAL_CONTRASTS = (
    ("conditional_fixed", "fixed"), ("conditional_mutable", "evolving"),
    ("conditional_fixed", "adhesion"), ("conditional_mutable", "adhesion"),
    ("conditional_mutable", "conditional_fixed"),
)
LIMIT_CONTRASTS = tuple(
    pair
    for rate, passive in PASSIVE_BY_RATE.items()
    for pair in (
        (f"reserve_{rate}", f"threshold_{rate}"),
        (f"reserve_{rate}", passive), (f"threshold_{rate}", passive),
        (f"conditional_{rate}", f"reserve_{rate}"), (f"conditional_{rate}", f"threshold_{rate}"),
        (f"reserve_{rate}", "adhesion"), (f"threshold_{rate}", "adhesion"),
        (f"conditional_{rate}", passive),
    )
)


def load_trials(path, conditions=CONDITIONS):
    by_tick = {}
    with path.open(encoding="utf8", newline="") as file:
        for row in csv.DictReader(file):
            tick, seed = int(row["checkpoint"]), int(row["seed"])
            group = by_tick.setdefault(tick, {}).setdefault(seed, {})
            name = row.pop("condition")
            if name in group:
                raise ValueError(f"Duplicate condition for seed {seed} at tick {tick}")
            group[name] = {k: float(v) if v else None for k, v in row.items()}
    if not by_tick:
        raise ValueError("Empty experiment")
    seeds = next(iter(by_tick.values())).keys()
    for tick, worlds in by_tick.items():
        if worlds.keys() != seeds or any(group.keys() != conditions.keys() for group in worlds.values()):
            raise ValueError(f"Incomplete matched comparison at tick {tick}")
    return by_tick


def describe(worlds, tick):
    def average(key):
        defined = [w[key] for w in worlds if w[key] is not None]
        return float(np.mean(defined)) if defined else None

    # Each scheduled sample after extinction counts as zero for prevalence.
    samples = tick // SAMPLE_EVERY
    stats = dict(descendants=average("descendants"), births=average("births"),
                 surviving=sum(w["population"] > 0 for w in worlds),
                 peak_mean=average("peak"), peak_max=int(max(w["peak"] for w in worlds)),
                 ever_colony=sum(w["colony_samples"] > 0 for w in worlds),
                 ever_mixed=sum(w["mixed_samples"] > 0 for w in worlds),
                 colony_fraction=average("colony_samples") / samples if samples else None,
                 mixed_fraction=average("mixed_samples") / samples if samples else None,
                 permeability=average("mean_permeability"), effective_rate=average("effective_rate"),
                 rescues=average("rescues"), deferred_divisions=average("deferred_divisions"))
    if "offers" in worlds[0]:
        # Pool actual transfer opportunities, including those before extinction.
        offered = sum(w["offered_energy"] for w in worlds)
        sent = sum(w["transferred"] for w in worlds)
        stats.update(mean_reserve=average("mean_reserve"), mean_ceiling=average("mean_ceiling"),
                     withheld_fraction=1 - sent / offered if offered else None)
        for key in ("offers", "blocked", "reduced"):
            stats[key] = int(sum(w[key] for w in worlds))
    return stats


def paired(a, b):
    delta = [x["descendants"] - y["descendants"] for x, y in zip(a, b)]
    both = [v for v, x, y in zip(delta, a, b) if x["population"] and y["population"]]
    return dict(**distribution(delta), more=sum(v > 0 for v in delta),
                fewer=sum(v < 0 for v in delta), tied=delta.count(0),
                both_alive=len(both), survivor_difference=float(np.mean(both)) if both else None)


def _design(strong_bonds=False, controls=None, both_limits=None):
    """Return the worlds to run, pairwise comparisons and required control CSVs."""
    if both_limits is not None and controls is None:
        raise ValueError("Separate limits require both sets of controls")
    if both_limits is not None:
        return SINGLE_LIMITS, LIMIT_CONTRASTS, ((controls, SHARING_CONDITIONS), (both_limits, CONDITIONAL))
    if controls is not None:
        return CONDITIONAL, CONDITIONAL_CONTRASTS, ((controls, SHARING_CONDITIONS),)
    if strong_bonds:
        return SHARING_CONDITIONS, SHARING_CONTRASTS, ()
    return CONDITIONS, CONTRASTS, ()


def report(path, *, strong_bonds=False, controls=None, both_limits=None):
    conditions, contrasts, sources = _design(strong_bonds, controls, both_limits)
    by_tick = load_trials(path, conditions)
    for source, arms in sources:
        baseline = load_trials(source, arms)
        for tick, worlds in by_tick.items():
            for seed, group in worlds.items():
                if tick not in baseline or seed not in baseline[tick]:
                    raise ValueError(f"Missing controls for seed {seed} at tick {tick}")
                group.update(baseline[tick][seed])
        conditions = {**arms, **conditions}
    result = {}
    for tick, worlds in sorted(by_tick.items()):
        seeds = sorted(worlds)
        arms = {name: [worlds[s][name] for s in seeds] for name in conditions}
        summary = {name: describe(rows, tick) for name, rows in arms.items()}
        comparisons = {}
        for a, b in contrasts:
            effect = paired(arms[a], arms[b])
            if strong_bonds or controls is not None:
                # Keep survival and reproductive output separate. A population
                # may still have living founders but no living descendants.
                effect["survival_difference"] = distribution(
                    int(x["population"] > 0) - int(y["population"] > 0)
                    for x, y in zip(arms[a], arms[b]))
            # Average all ticks within each seed before resampling whole seeds.
            if tick - 4000 in by_tick:
                before = by_tick[tick - 4000]

                def total(seed, name):
                    return (worlds[seed][name]["descendant_ticks"]
                            - before[seed][name]["descendant_ticks"])

                effect["last_4000"] = distribution((total(s, a) - total(s, b)) / 4000 for s in seeds)
            comparisons[f"{a}_minus_{b}"] = effect
        result[tick] = dict(conditions=summary, comparisons=comparisons)
        if both_limits is not None:
            # Does adding a reserve have a different effect with the cutoff active?
            interaction = {}
            for rate, passive in PASSIVE_BY_RATE.items():
                groups = zip(arms[f"conditional_{rate}"], arms[f"threshold_{rate}"],
                             arms[f"reserve_{rate}"], arms[passive])
                interaction[rate] = distribution(
                    (both["descendants"] - threshold["descendants"])
                    - (reserve["descendants"] - neither["descendants"])
                    for both, threshold, reserve, neither in groups)
            result[tick]["interaction"] = interaction
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seeds", type=int, default=128)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--ticks", type=int, nargs="+", default=CHECKPOINTS)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--strong-bonds", action="store_true",
                      help="compare adhesion, fixed 10%% and evolving sharing on the original "
                           "16 patches with 2.5x bond extension, including when summarizing")
    mode.add_argument("--conditional", type=Path, metavar="CONTROLS",
                      help="compare inherited sharing limits against a matched --strong-bonds CSV")
    mode.add_argument("--separate-limits", type=Path, nargs=2, metavar=("PASSIVE", "BOTH"),
                      help="evolve reserve or threshold alone, matching --strong-bonds and "
                           "--conditional CSVs by seed and tick")
    cli.add_argument("--csv", type=Path)
    cli.add_argument("--summarize", type=Path, help="analyse a saved comparison without simulating")
    args = cli.parse_args()
    controls, both = args.separate_limits or (args.conditional, None)
    options = dict(strong_bonds=args.strong_bonds, controls=controls, both_limits=both)
    if args.summarize:
        print(json.dumps(report(args.summarize, **options), indent=2))
        return
    if min(args.seeds, args.workers, *args.ticks) < 1:
        cli.error("seeds, workers and ticks must be positive")
    ticks = sorted(set(args.ticks))
    conditions, _, sources = _design(**options)
    if controls:
        args.csv = args.csv or Path("runs/limits.csv" if both else "runs/conditional.csv")
    for source, arms in sources:
        if args.csv.resolve() == source.resolve():
            cli.error("choose a different output file from the controls")
        baseline = load_trials(source, arms)
        if any(t not in baseline or not set(range(args.seeds)) <= baseline[t].keys() for t in ticks):
            cli.error("controls must include every requested seed and tick")
    if args.csv is None:
        args.csv = Path("runs/strong-bonds.csv" if args.strong_bonds else "runs/colonies.csv")
    tasks = [(seed, name, ticks) for seed in range(args.seeds) for name in conditions]
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool, args.csv.open(
            "w", newline="", encoding="utf8") as out:
        for index, rows in enumerate(pool.map(simulate, tasks)):
            if index == 0:
                writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
                writer.writeheader()
            writer.writerows(rows)
            out.flush()
    print(json.dumps(report(args.csv, **options), indent=2))


if __name__ == "__main__":
    main()
