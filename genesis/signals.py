"""One local, signed signal. Cells have no access to sender identity or position."""
import numpy as np

from . import brain, physics


RANGE = 1.5


def receive(pos, emitted, size):
    """Mix simultaneous broadcasts with linear attenuation and no self-input."""
    i, j = physics.nearby(pos, size, RANGE)
    delta = physics.displacement(pos[j] - pos[i], size)
    weight = np.maximum(0., 1. - np.hypot(*delta.T) / RANGE)
    # Bound the sum in crowds without amplifying a distant neighbour.
    targets = np.concatenate((i, j))
    weights = np.tile(weight, 2)
    strength = np.bincount(targets, weights=weights, minlength=len(pos))
    total = np.bincount(targets, weights=weights * emitted[np.concatenate((j, i))],
                        minlength=len(pos))
    return total / np.maximum(1., strength)


class Signals:
    """Inherited input and output weights, separate from food diffusion."""

    def __init__(self, seed, founders, hidden=brain.HIDDEN):
        self.rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(8,)))
        self.extra_rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(8, 1)))
        self.sender = brain.draw_channels(self.rng, self.extra_rng, founders, hidden, .5)
        self.receiver = brain.draw_channels(self.rng, self.extra_rng, founders, hidden, .5)
        self.decisions = self.received = self.changes = 0
        self.last = None

    def renew(self, index, count, mutation):
        # Use the same survivor/parent gather as the cell genome.
        self.sender = self.sender[index]
        self.receiver = self.receiver[index]
        if count:
            for weights in (self.sender, self.receiver):
                weights[-count:] += brain.draw_channels(
                    self.rng, self.extra_rng, count, weights.shape[1], mutation)

    def modulation(self, world):
        # Everyone emits from the previous state before anybody updates memory.
        output = np.einsum("ij,ij->i", self.sender, world.memory)
        if world.specialisation:
            output *= world.specialisation.conductivity
        self.emitted = np.tanh(output)
        self.incoming = receive(world.pos, self.emitted, world.rules.size)
        return self.incoming[:, None] * self.receiver

    def observe(self, world, turns, muted):
        emitted, incoming = self.emitted, self.incoming
        changed = np.flatnonzero(turns != muted)
        self.decisions += len(turns)
        self.received += int(np.count_nonzero(incoming))
        self.changes += len(changed)
        # Keep one example from the pre-movement snapshot for the replay.
        if len(changed):
            k = changed[0]
            delta = physics.displacement(world.pos - world.pos[k], world.rules.size)
            weight = np.maximum(0., 1. - np.hypot(*delta.T) / RANGE)
            weight[k] = 0.
            contribution = weight * emitted / max(1., weight.sum())
            sources = contribution != 0
            self.last = dict(cell=int(world.ids[k]), position=world.pos[k].tolist(),
                             senders=world.ids[sources].tolist(), input=float(incoming[k]),
                             contributions=contribution[sources].tolist(),
                             turn=int(turns[k]), muted=int(muted[k]), changed=len(changed))

    def stats(self):
        return dict(signal_decisions=self.decisions, signal_received=self.received,
                    signal_changes=self.changes)
