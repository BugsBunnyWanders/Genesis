"""Unit-mass disks driven by their own controllers in a periodic square."""
from dataclasses import dataclass
from math import ceil

import numpy as np


@dataclass(frozen=True)
class Bond:
    parent: int
    child: int
    formed: int
    strength: float


def displacement(delta, size):
    """Choose the shortest displacement, including across world seams."""
    return delta - size * np.rint(delta / size)


def nearby(pos, size, cutoff):
    """Candidate pairs in a periodic box, in deterministic row order."""
    x, y = pos.T
    dx = np.abs(x[:, None] - x)
    dy = np.abs(y[:, None] - y)
    close = ((dx < cutoff) | (dx > size - cutoff))
    close &= ((dy < cutoff) | (dy > size - cutoff))
    i, j = np.nonzero(close)
    keep = i < j
    return i[keep], j[keep]


def separate(pos, velocity, size, diameter):
    """Project overlaps apart and cancel only approaching normal velocities.

    Iterate because moving a disk can bring it into contact with a third disk.
    The bounded solver permits small residual overlaps in dense piles.
    """
    # Reuse a conservative candidate list until corrections consume its margin.
    margin = diameter / 2
    travel = margin
    for _ in range(8):
        if travel >= margin:
            a, b = nearby(pos, size, diameter + margin)
            if not a.size:
                return
            travel = 0.0
        delta = displacement(pos[b] - pos[a], size)
        distance = np.hypot(*delta.T)
        hit = distance < diameter - 1e-6
        if not hit.any():
            return
        i, j, distance = a[hit], b[hit], distance[hit]
        normal = delta[hit] / np.maximum(distance[:, None], 1e-12)
        # A division can place a newborn exactly on another cell.
        normal[distance < 1e-12] = (1.0, 0.0)
        correction = 0.5 * (diameter - distance)[:, None] * normal
        travel += (diameter - distance).sum()
        np.add.at(pos, i, -correction)
        np.add.at(pos, j, correction)
        pos %= size
        closing = np.sum((velocity[j] - velocity[i]) * normal, axis=1)
        impulse = -0.5 * np.minimum(closing, 0.0)[:, None] * normal
        np.add.at(velocity, i, -impulse)
        np.add.at(velocity, j, impulse)


def bond_rows(ids, bonds):
    """Translate stable endpoint IDs to the current compact, ID-sorted rows."""
    pairs = [(b.parent, b.child) for b in bonds]
    return np.searchsorted(ids, np.asarray(pairs, dtype=int).reshape(-1, 2))


def advance(pos, velocity, drive, ids, bonds, rules, specialisation=None):
    """Integrate one tick. Return a mask of ruptured bonds in original order."""
    size, radius = rules.size, rules.radius
    diameter = 2 * radius
    # Limit each disk's free travel to less than one radius per substep.
    steps = max(4, ceil(1.25 * rules.speed / radius))
    dt = 1.0 / steps
    broken = np.zeros(len(bonds), dtype=bool)
    if bonds:
        i, j = bond_rows(ids, bonds).T
        limit = diameter * np.array([b.strength * rules.bond_tolerance for b in bonds])
        stiffness, rest = rules.stiffness, diameter
        if specialisation:
            stiffness = specialisation.stiffness(stiffness, i, j)
            rest = specialisation.rest_length(diameter, i, j)

    for _ in range(steps):
        force = rules.drag * (drive - velocity)
        if bonds:
            delta = displacement(pos[j] - pos[i], size)
            distance = np.hypot(*delta.T)
            extension = distance - diameter
            broken |= extension > limit
            direction = delta / np.maximum(distance[:, None], 1e-12)
            rate = np.sum((velocity[j] - velocity[i]) * direction, axis=1)
            tension = stiffness * (distance - rest) + rules.damping * rate
            pull = np.where(broken, 0.0, tension)[:, None] * direction
            np.add.at(force, i, pull)
            np.add.at(force, j, -pull)

        velocity += dt * force
        speed = np.hypot(*velocity.T)
        velocity /= np.maximum(1.0, speed * dt / (0.9 * radius))[:, None]
        pos += velocity * dt
        pos %= size
        separate(pos, velocity, size, diameter)

    if bonds:
        delta = displacement(pos[j] - pos[i], size)
        broken |= np.hypot(*delta.T) - diameter > limit
    return broken


def components(bonds):
    """Yield the IDs in each connected group, omitting solitary cells."""
    neighbours = {}
    for bond in bonds:
        neighbours.setdefault(bond.parent, []).append(bond.child)
        neighbours.setdefault(bond.child, []).append(bond.parent)
    while neighbours:
        todo = [next(iter(neighbours))]
        members = set()
        while todo:
            cell = todo.pop()
            if cell in neighbours:
                todo.extend(neighbours.pop(cell))
                members.add(cell)
        yield members


def group_sizes(bonds):
    return [len(group) for group in components(bonds)]
