"""Renewable barriers on food tiles. Contact and idle repair use integer quarters."""
import numpy as np


class Shells:
    STRENGTH = 6
    OPEN_TICKS = 12
    QUARTERS = 4

    def __init__(self, sites, size):
        self.sites = np.asarray(sites, dtype=int).copy()
        self.index = np.full(size * size, -1, dtype=int)
        self.index[self.sites] = np.arange(len(sites))
        self.damage = np.zeros(len(sites), dtype=int)
        self.remaining = np.zeros(len(sites), dtype=int)
        self.openings = self.solo = self.crowded = 0
        self.contacts = 0
        self.harvest = self.intake = 0.0
        self._workers = [set() for _ in sites]
        self.last_opened = {}

    def filter_demand(self, stock, demand, tiles, ids):
        """Mask sealed food before allocation. Never read bonds or family labels."""
        self.last_opened = {}
        # An opening includes the breach tick. The next barrier starts at full
        # strength. A tile without any stock has no shell to work on.
        np.maximum(self.remaining - 1, 0, out=self.remaining)
        empty = stock[self.sites] <= 0
        self.remaining[empty] = 0
        self.damage[empty] = 0
        counts = demand[self.sites]
        working = (counts > 0) & ~empty & (self.remaining == 0)
        self.damage += np.where(working, counts * self.QUARTERS, -1)
        np.maximum(self.damage, 0, out=self.damage)
        # IDs only distinguish lone from shared attempts for reporting. A
        # fully repaired shell forgets every contributor to the old attempt.
        slots = self.index[tiles]
        for row in np.flatnonzero((slots >= 0) & working[slots]):
            self._workers[slots[row]].add(ids[row])
        self.contacts += int(counts[working].sum())
        for i in np.flatnonzero(self.damage >= self.STRENGTH * self.QUARTERS):
            self.last_opened[int(i)] = len(self._workers[i])
            self.openings += 1
            self.solo += int(len(self._workers[i]) == 1)
            self.crowded += int(counts[i] >= 2)
            self.remaining[i] = self.OPEN_TICKS
            self.damage[i] = 0
        for i, workers in enumerate(self._workers):
            if workers and self.damage[i] == 0:
                workers.clear()
        demand[self.sites[self.remaining == 0]] = 0

    def record(self, taken):
        self.harvest += float(taken[self.sites].sum())
        self.intake += float(taken.sum())

    def stats(self):
        return dict(openings=self.openings, solo=self.solo, crowded=self.crowded,
                    contacts=self.contacts, harvest=self.harvest, intake=self.intake)
