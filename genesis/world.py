"""One tick is synchronous. Coordinates wrap at both edges of a square world."""
from dataclasses import dataclass
from math import ceil, sqrt

import numpy as np

from . import brain, physics
from .shells import Shells
from .hazards import Pulses
from .predators import Predators
from .signals import Signals
from .motion import Motion
from .traits import MODES, Specialisation


def parse_sharing_rate(value):
    """Parse an explicitly enabled transfer rate for either command line."""
    rate = float(value)
    if not 0 < rate <= 0.5:
        raise ValueError("Expected a sharing rate above zero and at most 0.5")
    return rate


@dataclass(frozen=True)
class Rules:
    size: int = 48
    founders: int = 60
    food_sites: int = 16
    supply: float = 0.54
    diffusion: float = 0.18
    decay: float = 0.04
    cost: float = 0.065
    speed: float = 0.60
    divide_at: float = 12.0
    mutation: float = 0.07
    learning_rate: float = 0.035
    radius: float = 0.30
    adhesion: bool = True
    drag: float = 3.0
    stiffness: float = 4.0
    damping: float = 0.6
    sharing_rate: float = 0.0
    evolve_permeability: bool = False
    permeability_sd: float = 0.025
    cycling_food: bool = False
    rich_patches: bool = False
    bond_tolerance: float = 1.0
    conditional_sharing: bool = False
    sharing_limit_sd: float = 0.05
    evolving_limit: str = "both"
    hard_shells: bool = False
    hazards: str = "off"
    predation: bool = False
    signalling: bool = False
    motion_sensing: bool = False
    hidden: int = brain.HIDDEN
    injury: bool = False
    full_learning: bool = False
    physical_ingestion: bool = False
    mouth_radius: float = Predators.MOUTH
    specialisation: str = "off"

    @property
    def patch_count(self):
        return (self.food_sites + 1) // 2 if self.rich_patches else self.food_sites

    def __post_init__(self):
        if self.specialisation not in MODES:
            raise ValueError("Expected off, inherited or regulated specialisation")
        if (self.physical_ingestion or self.mouth_radius != Predators.MOUTH) and not self.predation:
            raise ValueError("Mouth settings require predation")
        if self.predation and not 0 < self.mouth_radius < self.size / 2 - self.radius:
            raise ValueError("Use a positive mouth radius smaller than half the world minus cell radius")
        if self.injury and not self.predation:
            raise ValueError("Injury requires predation")
        if self.hidden not in (4, 8, 16) or not isinstance(self.hidden, int):
            raise ValueError("Use 4, 8 or 16 hidden units")
        if self.predation and self.radius <= 0:
            raise ValueError("Predation requires a positive cell radius")
        if self.hazards not in ("off", "shielded", "fixed", "uniform"):
            raise ValueError("Expected off, shielded, fixed or uniform hazards")
        if self.hazards in ("shielded", "fixed") and self.radius <= 0:
            raise ValueError("Physical shielding requires cells with positive radius")
        if self.size < 4 or self.founders < 1 or self.divide_at <= 0:
            raise ValueError("Use size >= 4, at least one founder and positive division energy")
        if not 1 <= self.food_sites <= self.size ** 2:
            raise ValueError("Food sites must fit in the grid")
        if self.cycling_food and self.patch_count < FoodCycle.GROUPS:
            raise ValueError("Cycling food requires at least four patches")
        if not np.isfinite(self.bond_tolerance) or self.bond_tolerance <= 0:
            raise ValueError("Bond tolerance must be finite and positive")
        if min(self.supply, self.speed, self.cost, self.mutation, self.learning_rate) < 0:
            raise ValueError("Rates and costs must be nonnegative")
        if self.diffusion < 0 or self.decay < 0 or 4 * self.diffusion + self.decay > 1:
            raise ValueError("Unstable diffusion or decay coefficient")
        if not 0 <= self.radius < self.size / 8 or (self.adhesion and not self.radius):
            raise ValueError("Use radius < size/8 and a positive radius for adhesion")
        if not (self.drag > 0 and self.stiffness > 0 and self.damping >= 0):
            raise ValueError("Invalid mechanical coefficients")
        if not 0 <= self.sharing_rate <= 0.5:
            raise ValueError("Energy sharing rate must be between 0 and 0.5")
        if (self.sharing_rate or self.evolve_permeability) and not self.adhesion:
            raise ValueError("Energy sharing requires adhesion")
        if not np.isfinite(self.permeability_sd) or self.permeability_sd < 0:
            raise ValueError("Permeability mutation must be finite and nonnegative")
        if self.conditional_sharing and not (self.sharing_rate or self.evolve_permeability):
            raise ValueError("Conditional sharing requires an active sharing rule")
        if self.evolving_limit not in ("both", "reserve", "threshold"):
            raise ValueError("Choose both, reserve or threshold for the evolving limit")
        if not self.conditional_sharing and self.evolving_limit != "both":
            raise ValueError("A single evolving limit requires conditional sharing")
        if not np.isfinite(self.sharing_limit_sd) or self.sharing_limit_sd < 0:
            raise ValueError("Sharing limit mutation must be finite and nonnegative")


def diffuse(field, diffusion, decay):
    """Five-point stencil with periodic boundaries."""
    adjacent = sum(np.roll(field, d, axis=a) for a in (0, 1) for d in (-1, 1))
    return (1 - 4 * diffusion - decay) * field + diffusion * adjacent


def spaced_sites(seed, size, count):
    """Choose one jittered centre per occupied grid square on a torus."""
    rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(3,)))
    side = ceil(sqrt(count))
    bins = rng.choice(side * side, count, replace=False)
    centres = np.column_stack(divmod(bins, side)) * size // side
    jitter = size // side // 8
    centres += rng.integers(-jitter, jitter + 1, centres.shape)
    y, x = ((centres + rng.integers(size, size=2)) % size).T
    return y * size + x


class FoodCycle:
    """Stagger local outages while holding total scheduled input constant."""
    WARMUP = 200
    SLOT = 100
    DRY = 60
    GROUPS = 4

    def __init__(self, sites, sources, weight=1.0):
        # Sites are already sampled in random order. Reuse that order so
        # scheduling never advances the simulation's random number streams.
        self.groups = np.array_split(sites, self.GROUPS)
        self.normal = sources
        self.retained = []
        self.refills = []
        for group in self.groups:
            active = np.zeros_like(sources)
            active.flat[sites] = weight
            active.flat[group] = 0
            active = diffuse(active, 0.18, 0)
            # A tile can belong to several patches. Keep the active share
            # of its existing stock when the other patches dry up.
            self.retained.append(np.divide(active, sources, out=np.ones_like(sources),
                                           where=sources > 0))
            self.refills.append(active * (len(sites) / (len(sites) - len(group))))

    @classmethod
    def dry_group(cls, tick):
        if tick <= cls.WARMUP:
            return None
        slot, phase = divmod(tick - cls.WARMUP - 1, cls.SLOT)
        return slot % cls.GROUPS if phase < cls.DRY else None

    def refill(self, tick, food):
        group = self.dry_group(tick)
        if group is None:
            return self.normal
        if (tick - self.WARMUP - 1) % self.SLOT == 0:
            food *= self.retained[group]
        return self.refills[group]


def feed(food, positions, shells=None, ids=None):
    """Allocate at most one energy unit per cell, with equal shares on contention."""
    x, y = positions.astype(int).T
    sites = y * food.shape[1] + x
    demand = np.bincount(sites, minlength=food.size).reshape(food.shape)
    if shells is not None:
        # Keep the original head counts for fair division, including on
        # closed tiles where zero food is taken.
        consumers = demand[y, x]
        shells.filter_demand(food.ravel(), demand.ravel(), sites, ids)
    taken = np.minimum(food, demand)
    food -= taken
    if shells is not None:
        shells.record(taken.ravel())
        return taken[y, x] / consumers
    return taken[y, x] / demand[y, x]


def heading(angle):
    return np.column_stack((np.cos(angle), np.sin(angle)))


def exchange(energy, endpoints, rate, regulate=None):
    """Apply all transfers simultaneously. Return signed amounts in edge order.

    Rate can be a scalar or one coefficient per bond.
    A positive amount flows from the first endpoint to the second. Using
    the larger degree limits total outflow to rate * available energy,
    even for a hub. A negative balance must still be repaid to survive.
    """
    i, j = endpoints.T
    degree = np.bincount(endpoints.ravel(), minlength=len(energy))
    available = np.maximum(energy, 0.0)
    flow = rate * (available[i] - available[j]) / np.maximum(degree[i], degree[j])
    if regulate is not None:
        flow = regulate(available, endpoints, flow)
    delta = np.bincount(j, weights=flow, minlength=len(energy))
    delta -= np.bincount(i, weights=flow, minlength=len(energy))
    energy += delta
    return flow


def inherit_permeability(parent, rng, sd):
    """Mutate the child's membrane only. Rates are fractions, never percentages."""
    return np.clip(parent + rng.normal(0, sd, parent.shape), 0.0, 0.5)


class World:
    def __init__(self, seed=42, rules=Rules()):
        self.rules = rules
        self.rng = np.random.default_rng(seed)
        self.tick = self.births = self.deaths = 0
        n, size = rules.founders, rules.size
        self.food = np.zeros((size, size))
        # A fixed set of renewable patches. Signal can spread beyond edible sites.
        self.sources = np.zeros_like(self.food)
        # Consume the same initial placement draws in both layouts, keeping
        # founders, controllers and their subsequent random streams matched.
        sites = self.rng.choice(size * size, rules.food_sites, replace=False)
        if rules.rich_patches:
            sites = spaced_sites(seed, size, rules.patch_count)
        weight = rules.food_sites / len(sites)
        self.sources.flat[sites] = weight
        self.sources = diffuse(self.sources, 0.18, 0)
        self.food_cycle = FoodCycle(sites, self.sources, weight) if rules.cycling_food else None
        self.shells = Shells(sites, size) if rules.hard_shells else None
        self.hazards = (Pulses(seed, rules.hazards != "uniform", fixed=rules.hazards == "fixed")
                        if rules.hazards != "off" else None)
        self.predators = (Predators(seed, rules.mouth_radius, rules.physical_ingestion)
                          if rules.predation else None)
        self.signals = Signals(seed, n, rules.hidden) if rules.signalling else None
        self.motion = Motion(seed, n, rules.hidden) if rules.motion_sensing else None
        self.specialisation = (Specialisation(seed, n, rules.hidden, rules.specialisation)
                               if rules.specialisation != "off" else None)
        self.food[:] = self.sources * 8
        self.signal = np.zeros_like(self.food)
        self.pos = self.rng.uniform(0, size, (n, 2))
        self.angle = self.rng.uniform(0, 2 * np.pi, n)
        self.energy = np.full(n, rules.divide_at * 0.65)
        self.extra_rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(10,)))
        self.genome = brain.draw_genome(self.rng, self.extra_rng, n, rules.hidden, .5)
        self.lineage = np.arange(n)
        self.depth = np.zeros(n, dtype=int)
        self.memory = np.zeros((n, rules.hidden))
        self.learned = np.zeros((n, brain.ACTIONS, rules.hidden + 1))
        self.trace = np.zeros_like(self.learned)
        self.plasticity = brain.Plasticity(n, rules.hidden) if rules.full_learning else None
        self.ids = np.arange(n)
        self.parent = np.full(n, -1, dtype=int)
        self.velocity = rules.speed * heading(self.angle)
        if rules.radius:
            physics.separate(self.pos, self.velocity, size, 2 * rules.radius)

        # Give both arms identical standing variation without consuming any
        # draws from the existing controller, food or movement stream.
        self.trait_rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(1)[0])
        self.founder_strength = np.zeros(n)
        self.founder_strength[self.trait_rng.permutation(n)[:n // 2]] = 0.8
        self.strength = self.founder_strength.copy()
        # Stream 0 is reserved for adhesion. Membrane mutation must not change
        # controller, attachment or movement draws in a matched control.
        self.membrane_rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(1,)))
        self.permeability = np.full(n, rules.sharing_rate, dtype=float)
        if rules.conditional_sharing:
            # Separate stream so a mutation never consumes a movement, adhesion
            # or permeability draw. Founders permit the full passive transfer.
            self.limit_rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(4,)))
            self.sharing_limits = np.tile([0.0, 1.0], (n, 1))
            self.offers = self.blocked = self.reduced = 0
            self.offered_energy = 0.0
        self.last_limit = None
        self.exchange_gap = 0.0
        self.bonds = []
        self.formed = self.ruptures = self.lost_to_death = 0
        self.ended_bond_ticks = 0
        self.transferred = 0.0
        self.rescues = self.deferred_divisions = 0
        self.flows = []
        self.rescued_ids = []

    def populated(self):
        """Surviving hunters can starve after prey extinction."""
        return bool(len(self.energy) or (self.predators and self.predators.hunters))

    def pressure_stats(self):
        stats = self.shells.stats() if self.shells else {}
        if self.hazards:
            stats.update(self.hazards.stats())
        if self.predators:
            if self.shells:
                stats["shell_contacts"] = stats.pop("contacts")
            stats.update(self.predators.stats())
            if self.rules.injury:
                stats.update(injuries=self.predators.injuries, injury_energy=self.predators.injury_energy)
        return stats

    @property
    def division_energy(self):
        """Storage determines how much a cell accumulates before division."""
        if self.specialisation is None:
            return self.rules.divide_at
        return self.rules.divide_at * self.specialisation.storage

    def sense(self):
        """Food and energy inputs. Neighbour signals enter the controller separately."""
        def sample(offset):
            tip = (self.pos + 1.5 * heading(self.angle + offset)) % self.rules.size
            x, y = tip.astype(int).T
            reading = self.signal[y, x]
            if self.specialisation:
                reading *= self.specialisation.sensitivity
            return reading

        return np.column_stack((sample(-0.65), sample(0.65),
                                self.energy / self.division_energy))

    def step(self, observe_feeding=None):
        r = self.rules
        self.tick += 1
        if self.signals:
            self.signals.last = None
        if self.motion:
            self.motion.last = None
        self.last_limit = None
        self.flows = []
        self.rescued_ids = []
        sources = self.food_cycle.refill(self.tick, self.food) if self.food_cycle else self.sources
        self.food = np.minimum(self.food + r.supply * sources, 5.0)
        self.signal = diffuse(self.signal, r.diffusion, r.decay) + self.food * 0.08
        if not len(self.energy):
            if self.hazards:
                self.hazards.last = self.hazards.last_shares = None
            if self.predators:
                self.predators.prepare(self, None)
                self.predators.finish(self)
            return

        signal = self.signals.modulation(self) if self.signals else None
        motion = self.motion.modulation(self) if self.motion else None
        turns, self.memory, gradient, muted, blind = brain.decide_with_controls(
            self.genome, self.memory, self.learned, self.sense(), self.rng,
            signal, motion, plasticity=self.plasticity,
            incoming=self.signals.incoming if self.signals else None,
            motion_inputs=self.motion.inputs if self.motion and self.plasticity else None)
        if self.signals:
            self.signals.observe(self, turns, muted)
        if self.motion:
            self.motion.observe(self, turns, blind)
            start = self.pos.copy()
        self.angle = (self.angle + 0.62 * turns) % (2 * np.pi)
        drive = r.speed * heading(self.angle)
        if self.predators:
            self.predators.prepare(self, drive)
        if r.radius:
            broken = physics.advance(self.pos, self.velocity, drive, self.ids, self.bonds, r,
                                     self.specialisation)
            if self.predators and self.predators.attempts:
                self.predators.resolve(self, broken)
            if broken.any():
                self._drop_bonds(broken)
        else:
            self.pos = (self.pos + drive) % r.size
        if self.motion:
            # Exclude placement and separation at birth from the movement cue.
            self.motion.speed = np.hypot(*physics.displacement(self.pos - start, r.size).T)
        intake = feed(self.food, self.pos, self.shells, self.ids)
        if observe_feeding is not None:
            observe_feeding(self, intake)
        reward = intake - r.cost
        self.energy += reward
        if r.injury:
            self.predators.injure(self, reward)
        # Local policy-gradient update. Recent actions receive some delayed credit.
        self.trace = 0.8 * self.trace + gradient
        scale = r.learning_rate * reward[:, None, None]
        self.learned += scale * self.trace
        if self.plasticity:
            self.plasticity.offset += scale * self.plasticity.trace
        if self.hazards:
            self.hazards.apply(self)
        # Only still-intact links participate. A newborn's first exchange
        # happens next tick. The controller is rewarded for its own foraging.
        if (r.sharing_rate or r.evolve_permeability) and self.bonds:
            self._share()
        if self.hazards:
            self.hazards.finish(self)
        if self.predators:
            self.predators.finish(self)
        self._renew()
        if self.predators and not len(self.energy):
            self.predators.prey_extinction = self.tick

    def _regulate(self, available, edges, proposed):
        """Use the actual donor's two inherited limits, before any energy moves."""
        i, j = edges.T
        forward = proposed > 0
        donor, recipient = np.where(forward, i, j), np.where(forward, j, i)
        # A ceiling of one means unrestricted, even for a neighbour already
        # ready to divide. A ceiling of zero closes all outgoing transfers.
        ceiling = self.sharing_limits[donor, 1]
        capacity = np.broadcast_to(self.division_energy, available.shape)
        allowed = (ceiling == 1) | (available[recipient] < ceiling * capacity[recipient])
        flow = np.where(allowed, proposed, 0.0)

        # Divide the donor's surplus proportionally among accepted requests.
        # Incoming transfers cannot fund another donation on this tick.
        total = np.bincount(donor, weights=np.abs(flow), minlength=len(available))
        reserve = self.sharing_limits[:, 0] * capacity
        surplus = np.maximum(available - reserve, 0.0)
        scale = np.ones_like(available)
        np.divide(surplus, total, out=scale, where=total > surplus)
        flow *= scale[donor]

        self.offers += int(np.count_nonzero(proposed))
        self.offered_energy += float(np.abs(proposed).sum())
        changed = flow != proposed
        self.blocked += int(np.count_nonzero(changed & (flow == 0)))
        self.reduced += int(np.count_nonzero(changed & (flow != 0)))
        if changed.any():
            # Preserve the largest reduction with pre-transfer values. Cells
            # can die or split before a replay frame is assembled.
            k = np.argmax(np.abs(proposed - flow))
            a, b = donor[k], recipient[k]
            self.last_limit = dict(donor=int(self.ids[a]), recipient=int(self.ids[b]),
                                   own=float(available[a]), other=float(available[b]),
                                   reserve=float(reserve[a]), ceiling=float(ceiling[k] * capacity[b]),
                                   reason="reserve" if allowed[k] else "recipient",
                                   proposed=float(abs(proposed[k])), sent=float(abs(flow[k])))
        return flow

    def _share(self):
        depleted = self.energy <= 0
        capacity = self.division_energy
        ready = self.energy >= capacity
        edges = physics.bond_rows(self.ids, self.bonds)
        i, j = edges.T
        available = np.maximum(self.energy, 0.0)
        self.exchange_gap += float(np.abs(available[i] - available[j]).sum())
        # Both membranes must allow passage. Equal values exactly recover 2C.
        rates = np.minimum(self.permeability[i], self.permeability[j])
        flow = exchange(self.energy, edges, rates,
                        self._regulate if self.rules.conditional_sharing else None)
        self.transferred += float(np.abs(flow).sum())
        self.rescued_ids = self.ids[depleted & (self.energy > 0)].tolist()
        self.rescues += len(self.rescued_ids)
        delayed = ready & (self.energy < capacity)
        self.deferred_divisions += int(np.count_nonzero(delayed))
        # Record actual directions before death or division compacts the rows.
        for bond, value in zip(self.bonds, flow):
            if value:
                a, b = bond.parent, bond.child
                donor, recipient = (a, b) if value > 0 else (b, a)
                self.flows.append((donor, recipient, float(abs(value))))

    def _drop_bonds(self, remove, death=False):
        ended = [b for b, flag in zip(self.bonds, remove) if flag]
        self.bonds = [b for b, flag in zip(self.bonds, remove) if not flag]
        self.ended_bond_ticks += sum(self.tick - b.formed for b in ended)
        if death:
            self.lost_to_death += len(ended)
        else:
            self.ruptures += len(ended)

    def _renew(self):
        """Remove depleted cells. Split a parent's energy exactly once per tick."""
        r = self.rules
        alive = np.flatnonzero(self.energy > 0)
        parents = np.flatnonzero(self.energy >= self.division_energy)
        count = len(parents)
        if count == 0 and len(alive) == len(self.energy):
            if self.specialisation and self.specialisation.regulated:
                self.specialisation.express(self.memory)
            return
        if self.bonds and len(alive) < len(self.energy):
            dead = set(self.ids[self.energy <= 0])
            self._drop_bonds([b.parent in dead or b.child in dead for b in self.bonds],
                             death=True)
        first_id = r.founders + self.births
        self.births += count
        self.deaths += len(self.energy) - len(alive)
        self.energy[parents] *= 0.5
        index = np.concatenate((alive, parents))
        for attr in ("pos", "angle", "genome", "energy", "lineage", "depth",
                     "ids", "parent", "strength", "velocity", "permeability"):
            setattr(self, attr, getattr(self, attr)[index])
        if r.conditional_sharing:
            self.sharing_limits = self.sharing_limits[index]
        if self.signals:
            self.signals.renew(index, count, r.mutation)
        if self.motion:
            self.motion.renew(index, count, r.mutation)
        if self.plasticity:
            self.plasticity.renew(alive, count)
        for attr in ("memory", "learned", "trace"):
            previous = getattr(self, attr)
            fresh = np.zeros((count, *previous.shape[1:]))
            setattr(self, attr, np.concatenate((previous[alive], fresh)))
        if self.specialisation:
            self.specialisation.renew(index, count, r.mutation, self.memory)
        if count:
            self._init_children(len(alive), count, first_id)

    def _init_children(self, start, count, first_id):
        """Mutate the copied parent rows and attempt attachment once at birth."""
        r = self.rules
        child = slice(start, None)
        self.parent[child] = self.ids[child]
        self.ids[child] = np.arange(first_id, first_id + count)
        self.depth[child] += 1
        self.genome[child] += brain.draw_genome(self.rng, self.extra_rng, count, r.hidden, r.mutation)
        self.angle[child] = self.rng.uniform(0, 2 * np.pi, count)
        direction = heading(self.angle[child])
        self.velocity[child] = r.speed * direction
        spacing = 2 * r.radius if r.radius else 0.5
        self.pos[child] = (self.pos[child] + spacing * direction) % r.size
        inherited = self.strength[child].copy()
        mutation = self.trait_rng.normal(0, r.mutation, count)
        self.strength[child] = np.clip(inherited + mutation, 0.0, 1.0)
        if r.evolve_permeability:
            self.permeability[child] = inherit_permeability(
                self.permeability[child], self.membrane_rng, r.permeability_sd)
        if r.conditional_sharing:
            # Keep the same two draws per child as in the joint experiment.
            # The inactive trait inherits its unrestricted founder value.
            changes = self.limit_rng.normal(0, r.sharing_limit_sd, (count, 2))
            if r.evolving_limit == "reserve":
                changes[:, 1] = 0.0
            elif r.evolving_limit == "threshold":
                changes[:, 0] = 0.0
            self.sharing_limits[child] = np.clip(self.sharing_limits[child] + changes, 0, 1)
        strength = np.minimum(inherited, self.strength[child])
        attach = self.trait_rng.random(count) < strength
        if r.adhesion:
            for k in np.flatnonzero(attach):
                parent_id = int(self.parent[start + k])
                self.bonds.append(physics.Bond(parent_id, int(first_id + k),
                                               self.tick, float(strength[k])))
                self.formed += 1
        if r.radius:
            physics.separate(self.pos, self.velocity, r.size, spacing)
            # A crowded birth can displace either endpoint past its limit.
            if self.bonds:
                i, j = physics.bond_rows(self.ids, self.bonds).T
                delta = physics.displacement(self.pos[j] - self.pos[i], r.size)
                limits = spacing * np.array([1 + b.strength * r.bond_tolerance for b in self.bonds])
                self._drop_bonds(np.hypot(*delta.T) > limits)

    def sharing_stats(self):
        if not self.rules.conditional_sharing:
            return {}
        reserve, ceiling = self.sharing_limits.T
        return dict(offers=self.offers, blocked=self.blocked, reduced=self.reduced,
                    offered_energy=self.offered_energy,
                    mean_reserve=float(reserve.mean()) if reserve.size else None,
                    mean_ceiling=float(ceiling.mean()) if ceiling.size else None)

    def membrane_stats(self):
        """Living-cell traits, current link coefficients and realised lifetime flow."""
        rates = self.permeability
        i, j = physics.bond_rows(self.ids, self.bonds).T
        return dict(mean_permeability=float(rates.mean()) if rates.size else None,
                    sd_permeability=float(rates.std()) if rates.size else None,
                    mean_bond_rate=float(np.minimum(rates[i], rates[j]).mean()) if i.size else None,
                    effective_rate=self.transferred / self.exchange_gap if self.exchange_gap else None)

    def stats(self):
        groups = physics.group_sizes(self.bonds)
        ended = self.ruptures + self.lost_to_death
        return dict(tick=self.tick, population=len(self.energy), births=self.births,
                    deaths=self.deaths, lineages=len(np.unique(self.lineage)),
                    max_depth=int(self.depth.max(initial=0)),
                    mean_strength=float(self.strength.mean()) if self.strength.size else 0.0,
                    active_bonds=len(self.bonds), formed=self.formed, ruptures=self.ruptures,
                    lost_to_death=self.lost_to_death, groups=len(groups),
                    largest_group=max(groups, default=0), bonded_cells=sum(groups),
                    transferred=self.transferred, rescues=self.rescues,
                    deferred_divisions=self.deferred_divisions,
                    oldest_bond=max((self.tick - b.formed for b in self.bonds), default=0),
                    mean_ended_lifetime=self.ended_bond_ticks / ended if ended else 0.0)
