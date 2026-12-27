"""Mobile feeding apertures. A cell must fit completely after a finite pull."""
from dataclasses import dataclass
from math import atan2, cos, hypot, sin, tau

import numpy as np

from . import physics


@dataclass
class Hunter:
    id: int
    family: int
    depth: int
    x: float
    y: float
    angle: float
    energy: float
    speed: float
    turn: float
    force: float
    digest: int = 0


def clamp(value, low, high):
    return max(low, min(value, high))


def offset(x, size):
    return x - size * round(x / size)


class Predators:
    FIRST = 1001
    FOUNDERS = 4
    MOUTH = .56
    RANGE = 1.9
    BASAL = .018
    DIGEST = 95
    YIELD = .4
    DIVIDE = 12.
    INJURY = .5

    def __init__(self, seed, mouth_radius=MOUTH, physical_ingestion=False):
        self.mouth_radius = mouth_radius
        self.physical_ingestion = physical_ingestion
        self.record = False
        self.reopening = set()
        self.disk_blocks = self.bond_blocks = self.contested = 0
        self.linked_blocks = self.reopen_ticks = self.jaw_ruptures = 0
        self.extra_cells = self.multi_meals = 0
        self.jaw_energy = 0.
        self.rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(7,)))
        self.hunters = []
        self.introduced = self.births = self.deaths = self.max_depth = 0
        self.detections = self.contacts = self.captures = self.escapes = 0
        self.linked_contacts = self.linked_captures = self.contact_ruptures = 0
        self.saved = self.trapped = self.depleted = self.hunter_ticks = 0
        self.last_alive = self.peak = 0
        self.prey_extinction = 0
        self.initial = {}
        self.travel = {}
        self.assimilated = self.spent = 0.
        self.injuries = 0
        self.injury_energy = 0.
        self.attempts = []
        self.events = []

    def _founders(self, size):
        self.introduced = self.peak = self.FOUNDERS
        for i in range(self.FOUNDERS):
            x, y, a, speed, turn, force = self.rng.random(6).tolist()
            self.hunters.append(Hunter(i, i, 0, x * size, y * size, a * tau,
                                       self.DIVIDE / 2, .4 + .2 * speed,
                                       .5 + .6 * turn, 1.5 + force))
        self.initial = {attr: sum(getattr(h, attr) for h in self.hunters) / self.FOUNDERS
                        for attr in ("speed", "turn", "force")}

    def _divide(self, parent):
        parent.energy *= .5
        a, ds, dt, df = self.rng.normal(size=4).tolist()
        child = Hunter(self.introduced + self.births, parent.family, parent.depth + 1,
                       parent.x, parent.y, (parent.angle + a) % tau, parent.energy,
                       clamp(parent.speed + .035 * ds, .15, .85),
                       clamp(parent.turn + .08 * dt, .15, 1.8),
                       clamp(parent.force + .15 * df, .5, 3.5), parent.digest)
        self.births += 1
        self.max_depth = max(self.max_depth, child.depth)
        return child

    def prepare(self, world, drive):
        """Move mouths toward local prey. Only overlapping disks can be pulled."""
        self.attempts = []
        self.events = []
        self.free = None
        self.travel.clear()
        size, radius = world.rules.size, world.rules.radius
        if world.tick == self.FIRST and len(world.ids) and not self.introduced:
            self._founders(size)
        if not self.hunters:
            return
        self.hunter_ticks += len(self.hunters)
        active = []
        for h in self.hunters:
            h.energy -= self.BASAL
            self.spent += self.BASAL
            if h.digest:
                h.digest -= 1
            elif h.id in self.reopening:
                self.reopen_ticks += 1
            else:
                active.append(h)
        self.reopening.clear()
        if not active or not len(world.ids):
            return

        # Sense the closest centre in range. No bond, ancestry or energy data.
        dx = physics.displacement(world.pos[:, 0] - np.array([h.x for h in active])[:, None], size)
        dy = physics.displacement(world.pos[:, 1] - np.array([h.y for h in active])[:, None], size)
        dist2 = dx * dx + dy * dy
        proposals = {}
        for k, (h, j) in enumerate(zip(active, dist2.argmin(axis=1).tolist())):
            seen = dist2[k, j] <= self.RANGE ** 2
            if seen:
                self.detections += 1
                aim = atan2(dy[k, j], dx[k, j]) - h.angle
                turn = clamp(atan2(sin(aim), cos(aim)), -h.turn, h.turn)
            else:
                turn = self.rng.uniform(-min(.4, h.turn), min(.4, h.turn))
            h.angle = (h.angle + turn) % tau
            speed = min(h.speed, hypot(dx[k, j], dy[k, j])) if seen else h.speed
            x, y = speed * cos(h.angle), speed * sin(h.angle)
            h.x, h.y = (h.x + x) % size, (h.y + y) % size
            if world.rules.motion_sensing:
                self.travel[h.id] = speed
            cost = .045 * speed ** 2 + .003 * turn ** 2
            h.energy -= cost
            self.spent += cost
            if not seen:
                continue
            u, v = x - float(dx[k, j]), y - float(dy[k, j])
            distance = hypot(u, v)
            # The closest mouth gets traction. Break exact ties by hunter ID.
            if distance <= self.mouth_radius + radius:
                if j not in proposals or (distance, h.id) < proposals[j][:2]:
                    proposals[j] = (distance, h.id, h, u, v)

        for j, (_, _, h, u, v) in proposals.items():
            # A damped grip opposes motion through the opening. Its force
            # vector is bounded even when the disk is moving very quickly.
            vx, vy = world.velocity[j].tolist()
            u, v = 5. * u - 3. * vx, 5. * v - 3. * vy
            magnitude = hypot(u, v)
            force = min(h.force, magnitude)
            cost = .006 * force ** 2
            h.energy -= cost
            self.spent += cost
            # advance() applies drag * (drive - velocity) at each substep.
            scale = force / (max(magnitude, 1e-12) * world.rules.drag)
            drive[j, 0] += u * scale
            drive[j, 1] += v * scale
            self.attempts.append((h, j))
        if self.attempts and world.bonds:
            # Measurement only. Replay this single movement without spring
            # forces, preserving the pulls, collisions, velocities and drives.
            self.free = world.pos.copy()
            physics.advance(self.free, world.velocity.copy(), drive, world.ids, [], world.rules)

    def resolve(self, world, broken):
        """Record geometric outcomes before the world drops broken links."""
        size, radius = world.rules.size, world.rules.radius
        for h, j in self.attempts:
            cell = int(world.ids[j])
            links = [k for k, b in enumerate(world.bonds) if cell in (b.parent, b.child)]
            ruptures = sum(bool(broken[k]) for k in links)
            x, y = world.pos[j].tolist()
            fits = hypot(offset(x - h.x, size), offset(y - h.y, size)) + radius <= self.mouth_radius
            a, b = x, y
            free_fits = fits
            if self.free is not None:
                a, b = self.free[j].tolist()
                free_fits = hypot(offset(a - h.x, size), offset(b - h.y, size)) + radius <= self.mouth_radius
            self.contacts += 1
            self.linked_contacts += bool(links)
            self.contact_ruptures += ruptures
            self.escapes += not fits
            self.saved += free_fits and not fits
            self.trapped += fits and not free_fits
            self.events.append(dict(hunter=h.id, cell=cell, x=x, y=y, mouth=[h.x, h.y],
                                    linked=bool(links), ruptures=ruptures, fits=fits,
                                    free_fits=free_fits, free=[a, b], eaten=0.))
        if self.physical_ingestion:
            claimed = set()
            for (h, j), event in sorted(zip(self.attempts, self.events), key=lambda pair: pair[0][0].id):
                if event["fits"]:
                    self._close(world, broken, h, j, event, claimed)

    def _close(self, world, broken, h, j, event, claimed):
        """Test the whole rim after movement. Resolve simultaneous claims by ID."""
        rules = world.rules
        radius = self.mouth_radius
        delta = physics.displacement(world.pos - (h.x, h.y), rules.size)
        distances = np.hypot(*delta.T)
        inside = distances + rules.radius <= radius
        inside[j] = True  # The scalar target test is authoritative at exact tangency.
        rows = np.flatnonzero(inside).tolist()
        event.update(closure="closed", load=0., swallowed=[], cuts=[])
        if self.record:
            event["neighbours"] = world.pos[[i for i in rows if i != j]].tolist()
        if claimed.intersection(rows):
            event["closure"] = "contested"
            self.contested += 1
            return

        rim = np.flatnonzero(~inside & (distances < radius + rules.radius))
        if rim.size:
            event["closure"] = "disk"
            event["obstructions"] = world.pos[rim].tolist()
            self.disk_blocks += 1
            load = h.force
        else:
            crossing, required = crossing_bonds(world, broken, inside, delta, radius)
            if self.record and crossing:
                ends = physics.bond_rows(world.ids, [world.bonds[k] for k in crossing])
                event["tethers"] = world.pos[ends].tolist()
            load = min(required, h.force)
            if required > h.force:
                event["closure"] = "bond"
                self.bond_blocks += 1
            else:
                broken[crossing] = True
                self.jaw_ruptures += len(crossing)
                event["cuts"] = [[world.bonds[k].parent, world.bonds[k].child] for k in crossing]
                claimed.update(rows)
                event["rows"] = rows

        if event["closure"] != "closed":
            self.linked_blocks += event["linked"]
            self.reopening.add(h.id)
        event["load"] = load
        cost = .006 * load ** 2
        h.energy -= cost
        self.spent += cost
        self.jaw_energy += cost

    def injure(self, world, reward):
        """A failed grip dissipates energy. Leave at least half the positive balance."""
        for (_, j), event in zip(self.attempts, self.events):
            if event["fits"] or world.energy[j] <= 0:
                continue
            loss = min(self.INJURY, .5 * float(world.energy[j]))
            world.energy[j] -= loss
            reward[j] -= loss
            event["injury"] = loss
            self.injuries += 1
            self.injury_energy += loss

    def finish(self, world):
        """Feed once per successful mouth after transfers and before division."""
        for (h, j), event in zip(self.attempts, self.events):
            if not event["fits"]:
                continue
            if self.physical_ingestion:
                if event["closure"] != "closed":
                    continue
                rows = [i for i in event.pop("rows") if world.energy[i] > 0]
                event["swallowed"] = world.ids[rows].tolist()
                energy = sum(float(world.energy[i]) for i in rows)
                world.energy[rows] = 0.
                self.extra_cells += max(0, len(rows) - 1)
                self.multi_meals += len(rows) > 1
            else:
                energy = float(world.energy[j])
                if energy > 0:
                    world.energy[j] = 0.
            if energy <= 0:
                self.depleted += 1
                continue
            self.captures += 1
            self.linked_captures += event["linked"]
            event["eaten"] = energy
            h.energy += self.YIELD * energy
            self.assimilated += self.YIELD * energy
            h.digest = self.DIGEST
        if not self.hunters:
            return
        alive = []
        for h in self.hunters:
            if h.energy <= 0:
                self.spent += h.energy  # Do not charge more than the remaining reserve.
                self.deaths += 1
                continue
            alive.append(h)
            if h.energy >= self.DIVIDE:
                alive.append(self._divide(h))
        self.hunters = alive
        self.peak = max(self.peak, len(alive))
        if alive:
            self.last_alive = world.tick

    def closure_stats(self):
        return dict(disk_blocks=self.disk_blocks, bond_blocks=self.bond_blocks,
                    linked_blocks=self.linked_blocks, contested=self.contested,
                    reopen_ticks=self.reopen_ticks, jaw_ruptures=self.jaw_ruptures,
                    multi_meals=self.multi_meals, extra_cells=self.extra_cells,
                    jaw_energy=self.jaw_energy)

    def stats(self):
        def mean(attr):
            if self.hunters:
                return sum(getattr(h, attr) for h in self.hunters) / len(self.hunters)
        return dict(prey_extinction=self.prey_extinction,
                    predators=len(self.hunters), introduced=self.introduced,
                    initial_speed=self.initial.get("speed"), initial_turn=self.initial.get("turn"),
                    initial_force=self.initial.get("force"),
                    predator_births=self.births, predator_deaths=self.deaths,
                    predator_peak=self.peak, predator_depth=self.max_depth,
                    predator_families=len({h.family for h in self.hunters}),
                    predator_ticks=self.hunter_ticks, last_predator=self.last_alive,
                    predator_energy=sum(h.energy for h in self.hunters),
                    assimilated=self.assimilated, spent=self.spent,
                    mean_speed=mean("speed"), mean_turn=mean("turn"), mean_force=mean("force"),
                    detections=self.detections, contacts=self.contacts, captures=self.captures,
                    escapes=self.escapes, depleted=self.depleted,
                    linked_contacts=self.linked_contacts, linked_captures=self.linked_captures,
                    contact_ruptures=self.contact_ruptures, prevented_fits=self.saved,
                    extra_fits=self.trapped,
                    **(self.closure_stats() if self.physical_ingestion else {}))


def crossing_bonds(world, broken, inside, delta, radius):
    """Additional spring force to sever every intact segment crossing the rim."""
    if not world.bonds:
        return [], 0.
    rules = world.rules
    ends = physics.bond_rows(world.ids, world.bonds)
    vectors = physics.displacement(world.pos[ends[:, 1]] - world.pos[ends[:, 0]], rules.size)
    crossing, required = [], 0.
    for k, (a, b) in enumerate(ends):
        if broken[k] or (inside[a] and inside[b]):
            continue
        dx, dy = vectors[k]
        if not inside[a] and not inside[b]:
            # Both ends outside. Test the closest point of the wrapped segment.
            x, y = physics.displacement(delta[a] + .5 * vectors[k], rules.size)
            t = clamp(-(x * dx + y * dy) / max(dx * dx + dy * dy, 1e-12), -.5, .5)
            if hypot(x + t * dx, y + t * dy) >= radius:
                continue
        crossing.append(k)
        limit = 2 * rules.radius * (1 + world.bonds[k].strength * rules.bond_tolerance)
        stiffness = rules.stiffness
        if world.specialisation:
            stiffness = world.specialisation.stiffness(stiffness, a, b)
        required += stiffness * max(0., limit - hypot(dx, dy))
    return crossing, required
