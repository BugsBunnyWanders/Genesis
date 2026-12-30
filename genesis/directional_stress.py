"""Phase 4A. Does persistent radiation change the value of specialisation in groups?"""
from collections import Counter

import numpy as np

from . import pressures, specialisation, traits
from .colonies import load_trials
from .hazards import Pulses
from .lineages import Tracker
from .permeability import distribution
from .reproduction import describe


ENVIRONMENTS = {"off": "off", "random": "shielded", "fixed": "fixed"}
CONDITIONS = {f"{env}_{name}": (hazards, name)
              for env, hazards in ENVIRONMENTS.items() for name in specialisation.CONDITIONS}
TREATMENTS = ("inherited", "regulated")


class ExposureTracker(Tracker):
    """Observe adjacent cells at successive pulses, using their permanent IDs."""

    def __init__(self):
        super().__init__()
        self.previous = {}
        self.births = 0
        self.divisions = Counter()
        self.comparable = self.same = 0
        self.gaps = np.zeros(len(traits.TRAITS))
        self.exposed_divisions = self.sheltered_divisions = 0

    def observe(self, world):
        super().observe(world)
        if not world.hazards or not world.rules.adhesion:
            return
        if world.hazards.last is not None:
            self._pulse(world.hazards)
            self.divisions.clear()
        # Count births from the first pulse tick up to (excluding) the next.
        # _renew appends the new children after all the living parents.
        born = world.births - self.births
        if born and self.previous:
            self.divisions.update(world.parent[-born:].tolist())
        self.births = world.births

    def _pulse(self, pulse):
        _, ids, _, doses, bonds = pulse.last
        index = {cell: i for i, cell in enumerate(ids)}
        current = {}
        for b in bonds:
            high, low = index[b.parent], index[b.child]
            if doses[high] == doses[low]:
                continue
            if doses[high] < doses[low]:
                high, low = low, high
            shares = pulse.last_shares
            gap = shares[high] - shares[low] if shares is not None else 0.
            current[b] = ids[high], gap
            if b in self.previous:
                self.comparable += 1
                previous_high, previous_gap = self.previous[b]
                if previous_high == ids[high]:
                    self.same += 1
                    self.gaps += (previous_gap + gap) / 2
                    self.exposed_divisions += self.divisions[ids[high]]
                    self.sheltered_divisions += self.divisions[ids[low]]
        self.previous = current

    def summary(self, horizon):
        stats = super().summary(horizon)
        stats.update(comparable_pairs=self.comparable, same_side_pairs=self.same,
                     same_side_rate=self.same / self.comparable if self.comparable else None,
                     exposed_divisions=self.exposed_divisions,
                     sheltered_divisions=self.sheltered_divisions)
        for trait, gap in zip(traits.TRAITS, self.gaps):
            stats[f"exposed_minus_sheltered_{trait}"] = gap / self.same if self.same else None
        return stats


def simulate(task):
    seed, condition, ticks = task
    hazards, name = CONDITIONS[condition]
    rows = specialisation.simulate((seed, name, ticks), hazards=hazards, tracker=ExposureTracker())
    # Keep the same CSV columns without introducing pulses into the baseline.
    missing = Pulses(seed, False).stats() if hazards == "off" else {}
    for row in rows:
        row.update(missing)
        row.update(condition=condition, radiation=int(hazards != "off"),
                   fixed_direction=int(hazards == "fixed"))
    return rows


def direction_effect(worlds, mode, treatment, reference):
    """Subtract within-seed effects before resampling, including extinct worlds."""
    a, b = [specialisation.differences(worlds, f"{env}_{mode}", f"{env}_balanced")
            for env in (treatment, reference)]
    return {arm: {key: pressures.paired([x - y for x, y in zip(values, b[arm][key])])
                  for key, values in changes.items()} for arm, changes in a.items()}


def adhesion_effect(worlds, env, mode):
    prefix = f"{env}_{mode}"
    pairs = [(worlds[s][prefix + "_adhesion"], worlds[s][prefix + "_independent"])
             for s in sorted(worlds)]
    return dict(descendants=pressures.paired([a["descendants"] - b["descendants"] for a, b in pairs]),
                survival=pressures.paired([int(a["population"] > 0) - int(b["population"] > 0)
                                           for a, b in pairs]))


def describe_exposure(rows):
    stats = describe(rows)
    for key in ("stored_energy", "within_colony", "same_side_rate",
                *(f"exposed_minus_sheltered_{trait}" for trait in traits.TRAITS)):
        stats[key] = distribution(r[key] for r in rows)
    for key in ("exposures", "sheltered", "comparable_pairs", "same_side_pairs",
                "exposed_divisions", "sheltered_divisions"):
        stats[key] = int(sum(r[key] for r in rows))
    stats["fraction_blocked"] = distribution(1 - r["damage"] / (Pulses.DOSE * r["exposures"])
                                               for r in rows if r["exposures"])
    return stats


def report(path, baseline=None):
    result = {}
    for tick, worlds in sorted(load_trials(path, CONDITIONS).items()):
        summaries = {}
        for condition, (hazards, name) in CONDITIONS.items():
            rows = [worlds[s][condition] for s in sorted(worlds)]
            mode, arm = specialisation.CONDITIONS[name]
            specialisation.validate(rows, mode, arm, condition, tick)
            if any(r["radiation"] != int(hazards != "off") or
                   r["fixed_direction"] != int(hazards == "fixed") for r in rows):
                raise ValueError(f"Inconsistent radiation settings at {condition}, tick {tick}")
            summaries[condition] = describe_exposure(rows)
        comparisons = {}
        benefits = {}
        for env in ENVIRONMENTS:
            comparisons[env] = {
                mode: specialisation.compare(worlds, f"{env}_{mode}", f"{env}_balanced")
                for mode in TREATMENTS}
            benefits[env] = {mode: adhesion_effect(worlds, env, mode) for mode in specialisation.MODES}
        point = dict(conditions=summaries, comparisons=comparisons, adhesion_effect=benefits)
        for a, b in (("fixed", "random"), ("random", "off"), ("fixed", "off")):
            point[f"{a}_minus_{b}"] = {mode: direction_effect(worlds, mode, a, b)
                                      for mode in TREATMENTS}
        result[tick] = point
    return result


if __name__ == "__main__":
    pressures.run(__doc__, "directional-stress.csv", CONDITIONS, simulate, report,
                  baseline_conditions=None)
