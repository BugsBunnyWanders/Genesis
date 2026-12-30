"""Intermittent directional pulses and local geometric shielding."""
from math import cos, sin, tau
import numpy as np

from .physics import components, displacement


def transmission(offsets):
    """Integrate intensity across a unit-width target perpendicular to the pulse.

    A blocker at transverse offset x covers [x, x+1] within [0, 1].
    Each hit transmits a quarter of the intensity on the covered interval.
    """
    if not len(offsets):
        return 1.0
    if len(offsets) == 1:
        return 0.25 + 0.75 * abs(offsets[0])
    edges = []
    for x in offsets:
        edges.append((max(0., x), 1))
        edges.append((min(1., x + 1.), -1))
    depth = 0
    intensity = last = 0.
    for x, change in sorted(edges):
        intensity += (x - last) * .25 ** depth
        depth += change
        last = x
    return intensity + (1. - last)


def shadows(positions, size, radius, angle):
    """Map each downstream row to upstream rows and their transverse offsets.

    Angle is the direction of travel. Use the nearest periodic image of
    each cell exactly once. Shadows reach three diameters downstream.
    """
    dx = displacement(positions[:, 0, None] - positions[:, 0], size)
    dy = displacement(positions[:, 1, None] - positions[:, 1], size)
    c, s = cos(angle), sin(angle)
    along = c * dx + s * dy
    across = (s * dx - c * dy) / (2 * radius)
    target, source = np.nonzero((along > 1e-12) & (along <= 6 * radius) & (np.abs(across) < 1))
    result = {}
    for i, j, offset in zip(target.tolist(), source.tolist(), across[target, source].tolist()):
        result.setdefault(i, []).append((j, offset))
    return result


class Pulses:
    FIRST = 251
    PERIOD = 149
    DOSE = 2.0

    def __init__(self, seed, shielded, *, fixed=False):
        self.shielded = shielded
        self.rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(6,)))
        # Fixed and rotating worlds see exactly the same first pulse for a seed.
        self.fixed_angle = float(self.rng.uniform(0., tau)) if fixed else None
        self.last = self.last_shares = None
        self.pulses = self.exposures = self.sheltered = 0
        self.damage = self.group_protection = 0.
        self.spared = self.pulse_rescues = self.pulse_deaths = 0

    @classmethod
    def due(cls, tick):
        return tick >= cls.FIRST and (tick - cls.FIRST) % cls.PERIOD == 0

    def apply(self, world):
        """Apply the entire pulse synchronously after feeding and before sharing."""
        self.last = self.last_shares = None
        if not self.due(world.tick):
            return
        angle = self.fixed_angle
        if angle is None:
            angle = float(self.rng.uniform(0., tau))
        r = world.rules
        blockers = shadows(world.pos, r.size, r.radius, angle) if self.shielded else {}
        dose = np.full(len(world.ids), self.DOSE)
        for i, hits in blockers.items():
            dose[i] *= transmission([x for _, x in hits])

        self.pulses += 1
        self.exposures += len(dose)
        self.sheltered += len(blockers)
        self.damage += float(dose.sum())
        self.spared += int(np.count_nonzero((world.energy <= self.DOSE) & (world.energy > dose)))
        world.energy -= dose

        # Measure colony contributions after computing the dose. Count only
        # additional protection beyond what unrelated blockers already supply.
        if blockers and world.bonds:
            owner = {cell: g for g, group in enumerate(components(world.bonds)) for cell in group}
            groups = [owner.get(cell) for cell in world.ids.tolist()]
            for i, hits in blockers.items():
                if groups[i] is None:
                    continue
                other = [x for j, x in hits if groups[j] != groups[i]]
                if len(other) < len(hits):
                    self.group_protection += self.DOSE * transmission(other) - dose[i]
        # IDs and positions here are pre-division, including cells that may die.
        self.last = (angle, world.ids.copy(), world.pos.copy(), dose, tuple(world.bonds))
        if world.specialisation:
            self.last_shares = world.specialisation.shares.copy()

    def finish(self, world):
        if self.last is not None:
            self.pulse_rescues += len(world.rescued_ids)
            self.pulse_deaths += int(np.count_nonzero(world.energy <= 0))

    def stats(self):
        return dict(pulses=self.pulses, exposures=self.exposures, sheltered=self.sheltered,
                    damage=self.damage, group_protection=float(self.group_protection),
                    spared=self.spared, pulse_rescues=self.pulse_rescues,
                    pulse_deaths=self.pulse_deaths)
