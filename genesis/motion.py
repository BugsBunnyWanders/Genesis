"""Local movement sensed from the previous completed step."""
import numpy as np

from . import brain, physics


RANGE = 2.5


def read(pos, angle, speed, size):
    """Two lateral readings per observer. Sources include every other moving body.

    The first len(angle) positions are observers as well as sources. Positions
    after them contribute through exactly the same distance and bearing law.
    """
    n = len(angle)
    i, j = physics.nearby(pos, size, RANGE)
    target = np.concatenate((i, j))
    source = np.concatenate((j, i))
    keep = (target < n) & (speed[source] > 0)
    target, source = target[keep], source[keep]
    delta = physics.displacement(pos[source] - pos[target], size)
    distance = np.hypot(*delta.T)
    strength = speed[source] * np.maximum(0., 1. - distance / RANGE)
    # Positive is right in screen coordinates. A source directly ahead or
    # behind contributes equally. At coincident centres there is no bearing.
    side = (delta[:, 1] * np.cos(angle)[target] - delta[:, 0] * np.sin(angle)[target])
    side = np.clip(side / np.maximum(distance, 1e-12), -1., 1.)
    left = np.bincount(target, weights=.5 * strength * (1. - side), minlength=n)
    right = np.bincount(target, weights=.5 * strength * (1. + side), minlength=n)
    return np.tanh(np.column_stack((left, right)))


class Motion:
    def __init__(self, seed, founders, hidden=brain.HIDDEN):
        self.rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(9,)))
        self.extra_rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(9, 1)))
        self.weights = brain.draw_channels(self.rng, self.extra_rng, founders, hidden, .5, 2)
        self.speed = np.zeros(founders)
        self.decisions = self.received = self.changes = 0
        self.record = False
        self.last = None

    def sense(self, world):
        pos, speed = world.pos, self.speed
        if world.predators and world.predators.hunters:
            hunters = world.predators.hunters
            pos = np.concatenate((pos, [(h.x, h.y) for h in hunters]))
            speed = np.concatenate((speed, [world.predators.travel.get(h.id, 0.) for h in hunters]))
        return read(pos, world.angle, speed, world.rules.size)

    def modulation(self, world):
        inputs = self.sense(world)
        if world.specialisation:
            inputs *= world.specialisation.sensitivity[:, None]
        if self.record or world.rules.full_learning:
            self.inputs = inputs
        self.decisions += len(inputs)
        self.received += int(np.count_nonzero(inputs.any(axis=1)))
        return np.einsum("bij,bj->bi", self.weights, inputs)

    def observe(self, world, turns, blind):
        changed = turns != blind
        self.changes += int(np.count_nonzero(changed))
        if self.record and changed.any():
            k = changed.argmax()
            self.last = dict(cell=int(world.ids[k]), position=world.pos[k].tolist(),
                             inputs=self.inputs[k].tolist(), turn=int(turns[k]), blind=int(blind[k]))

    def renew(self, index, count, mutation):
        self.weights = self.weights[index]
        self.speed = self.speed[index]
        if count:
            self.speed[-count:] = 0.
            children = self.weights[-count:]
            children += brain.draw_channels(self.rng, self.extra_rng, count,
                                            children.shape[1], mutation, 2)

    def stats(self):
        return dict(motion_decisions=self.decisions, motion_received=self.received,
                    motion_changes=self.changes)
