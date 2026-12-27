"""Inherited allocation of one cell's limited capacity across five functions."""
import numpy as np

from .physics import components


MODES = ("off", "inherited", "regulated")
TRAITS = ("sensitivity", "conductivity", "contractility", "rigidity", "storage")


class Specialisation:
    """Founders start balanced. Only a newborn's regulatory genes mutate."""

    traits = TRAITS

    def __init__(self, seed, founders, hidden, mode):
        self.rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(11,)))
        self.regulated = mode == "regulated"
        self.genes = np.zeros((founders, len(TRAITS), 1 + hidden))
        self.express(np.zeros((founders, hidden)))

    def express(self, memory):
        """Use the last completed state, before any cell senses or acts again."""
        scores = self.genes[:, :, 0].copy()
        if self.regulated:
            scores += np.einsum("bih,bh->bi", self.genes[:, :, 1:], memory)
        weights = np.exp(scores - scores.max(axis=1, keepdims=True))
        self.shares = weights / weights.sum(axis=1, keepdims=True)
        # Equal shares yield exactly the Phase 3 multipliers. The sum stays five.
        (self.sensitivity, self.conductivity, self.contractility,
         self.rigidity, self.storage) = (.8 + self.shares).T

    def renew(self, index, count, mutation, memory):
        self.genes = self.genes[index]
        if count:
            children = self.genes[-count:]
            children += self.rng.normal(0., mutation, children.shape)
        self.express(memory)

    def stiffness(self, base, i, j):
        return base * (.5 * (self.rigidity[i] + self.rigidity[j]))

    def rest_length(self, diameter, i, j):
        # Contractile tension can shorten the spring's preferred length.
        # Disk contact still limits how close the centres can get.
        gain = .5 * (self.contractility[i] + self.contractility[j])
        return diameter * (1. - .5 * (gain - 1.))


def census(world):
    """Total variation distance from equal allocation and from colony peers."""
    n = len(world.ids)
    shares = (world.specialisation.shares if world.specialisation
              else np.full((n, len(TRAITS)), .2))
    means = shares.mean(axis=0).tolist() if n else [None] * len(TRAITS)
    total = bonded = 0
    for group in components(world.bonds):
        members = shares[np.searchsorted(world.ids, sorted(group))]
        # Subtract a common origin first so identical rows give exact zero.
        offsets = members - members[0]
        total += float(np.abs(offsets - offsets.mean(axis=0)).sum())
        bonded += len(group)
    return dict(stored_energy=float(world.energy.sum()), bonded=bonded,
                allocation_change=float(np.abs(shares - .2).sum()) / (2*n) if n else None,
                within_colony=total / (2*bonded) if bonded else None,
                **{f"share_{key}": value for key, value in zip(TRAITS, means)})
