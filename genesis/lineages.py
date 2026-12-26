"""Observe bonded components at tick boundaries without changing the world."""
from collections import defaultdict
from dataclasses import dataclass, field

from .physics import components


@dataclass
class Colony:
    id: int
    parent: int | None
    generation: int
    born: int
    founders: tuple[int, ...]
    # Only changes need storing. Each size applies up to the next change.
    sizes: list[tuple[int, int]] = field(default_factory=list)
    ended: int | None = None       # first tick absent, None if still connected
    daughters: list[int] = field(default_factory=list)
    member_died: bool = False      # on the transition that ended this identity

    def observed_ticks(self, horizon):
        return (self.ended if self.ended is not None else horizon + 1) - self.born

    def viable(self, window, horizon):
        """Still distinct after the window and exceeded its starting size by then."""
        deadline = self.born + window
        if deadline > horizon or (self.ended is not None and self.ended <= deadline):
            return False
        return any(size > len(self.founders) and tick <= deadline for tick, size in self.sizes)


class Tracker:
    """An identity continues through births and losses if one bonded piece remains.

    Only a newborn can acquire a new edge. Two old members in the same
    component therefore imply a surviving old bond. A lone cell attaching
    to a newborn starts another root, even on the very tick of a break.
    """

    def __init__(self):
        self.colonies = []
        self.owner = {}     # permanent cell ID -> current colony ID
        self.tick = 0
        self._counters = (0, 0, 0)

    def observe(self, world):
        """Call after every World.step(), including a step that ends in extinction."""
        counters = (world.formed, world.ruptures, world.lost_to_death)
        if counters != self._counters:
            dead = self.owner.keys() - set(world.ids.tolist())
            self.update(world.tick, components(world.bonds), dead)
            self._counters = counters

    def _start(self, group, parent=None):
        generation = 0 if parent is None else self.colonies[parent].generation + 1
        cid = len(self.colonies)
        self.colonies.append(Colony(cid, parent, generation, self.tick, tuple(sorted(group)),
                                    [(self.tick, len(group))]))
        if parent is not None:
            self.colonies[parent].daughters.append(cid)
        return cid

    def update(self, tick, groups, dead=()):
        """Process a complete snapshot when the bond graph changes."""
        if tick <= self.tick:
            raise ValueError("Colony observations must be in increasing tick order")
        self.tick = tick
        pieces = defaultdict(list)
        for group in sorted(groups, key=min):
            prior = [self.owner[cell] for cell in group if cell in self.owner]
            if len(set(prior)) > 1:
                raise ValueError("Merging colonies requires a different ancestry model")
            pieces[prior[0] if len(prior) >= 2 else None].append(group)

        losses = {self.owner[cell] for cell in dead if cell in self.owner}
        current = {}
        for cid in sorted(set(self.owner.values())):
            colony = self.colonies[cid]
            surviving = pieces[cid]
            if len(surviving) == 1:
                group = surviving[0]
                if len(group) != colony.sizes[-1][1]:
                    colony.sizes.append((tick, len(group)))
                current.update(dict.fromkeys(group, cid))
            else:
                # Zero pieces ends a colony. Two or more start sister colonies.
                colony.ended = tick
                colony.member_died = cid in losses
                for group in surviving:
                    current.update(dict.fromkeys(group, self._start(group, cid)))
        for group in pieces[None]:
            current.update(dict.fromkeys(group, self._start(group)))
        self.owner = current

    def reproduction(self, horizon, window=100):
        """Retrospective assessment. Ignore splits lacking a full follow-up.

        Only viable daughters of a successful split inherit its streak.
        This prevents unrelated splits, or a failed intermediate generation,
        from inflating the longest chain.
        """
        if horizon < self.tick or window < 1:
            raise ValueError("Use the latest census and a positive follow-up window")
        success = {}
        eligible = persistent = 0
        for colony in self.colonies:
            if not colony.daughters or colony.ended + window > horizon:
                continue
            eligible += 1
            deadline = colony.ended + window
            survivors = [self.colonies[cid] for cid in colony.daughters
                         if self.colonies[cid].ended is None or self.colonies[cid].ended > deadline]
            if len(survivors) < 2:
                continue
            persistent += 1
            viable = [c.id for c in survivors if c.viable(window, horizon)]
            if len(viable) >= 2:
                success[colony.id] = viable

        # Parent IDs always precede daughter IDs.
        depth = {}
        no_death_depth = {}
        first_split = {}
        span = 0
        repeated = branching = 0
        for parent, daughters in success.items():
            again = sum(cid in success for cid in daughters)
            repeated += int(again >= 1)
            branching += int(again >= 2)
            for cid in daughters:
                depth[cid] = depth.get(parent, 0) + 1
                if not self.colonies[parent].member_died:
                    no_death_depth[cid] = no_death_depth.get(parent, 0) + 1
                first_split[cid] = first_split.get(parent, self.colonies[cid].born)
                span = max(span, self.colonies[cid].born + window - first_split[cid])
        # For a complete tree, the two best branches must both reach each level.
        complete = {}
        for parent in reversed(success):
            heights = sorted((complete.get(d, 0) for d in success[parent]), reverse=True)
            complete[parent] = 1 + heights[1]
        active = set(self.owner.values())
        return dict(eligible=eligible, persistent=persistent, successful=len(success), repeated=repeated,
                    branching=branching, longest=max(depth.values(), default=0), span=span,
                    complete=max(complete.values(), default=0),
                    active_depth=max((depth.get(cid, 0) for cid in active), default=0),
                    no_death_depth=max(no_death_depth.values(), default=0),
                    without_death=sum(not self.colonies[cid].member_died for cid in success),
                    success=success, depth=depth)

    def summary(self, horizon):
        """Per-world counts. The primary test uses 100 ticks, with two sensitivities."""
        main = self.reproduction(horizon)
        success = main.pop("success")
        main.pop("depth")
        nodes = self.colonies
        result = dict(colonies=len(nodes), roots=sum(c.parent is None for c in nodes),
                      active=len(set(self.owner.values())),
                      splits=sum(bool(c.daughters) for c in nodes),
                      peak=max((size for c in nodes for _, size in c.sizes), default=0),
                      colony_ticks=sum(c.observed_ticks(horizon) for c in nodes),
                      longest_life=max((c.observed_ticks(horizon) for c in nodes), default=0),
                      **main)
        # Equal opportunity to repeat. Give daughters one food rotation
        # to split, then allow another 100 ticks to confirm the grandchildren.
        followed = []
        total = dissolved = failed = 0
        for parent, daughters in success.items():
            deadline = nodes[parent].ended + 400
            if deadline + 100 > horizon:
                continue
            total += len(daughters)
            reproduced = 0
            for cid in daughters:
                c = nodes[cid]
                if c.ended is None or c.ended > deadline:
                    continue
                if cid in success:
                    reproduced += 1
                elif c.daughters:
                    failed += 1
                else:
                    dissolved += 1
            followed.append(reproduced)
        result.update(followed=len(followed), repeated_by_400=sum(n > 0 for n in followed),
                      branching_by_400=sum(n >= 2 for n in followed), followed_daughters=total,
                      dissolved_by_400=dissolved, failed_by_400=failed,
                      reproduced_by_400=sum(followed))
        # Use the size immediately before a split and the corresponding
        # exposure time. A split on tick t needs observation through t+100.
        for label, low, high in (("small", 4, 8), ("large", 8, float("inf"))):
            exposure = wins = 0
            for c in nodes:
                end = min(c.ended or horizon + 1, horizon - 100)
                for start, size in reversed(c.sizes):
                    if low <= size < high:
                        exposure += max(0, end - start)
                    end = min(start, end)
                if c.id in success and low <= c.sizes[-1][1] < high:
                    wins += 1
            result[label + "_ticks"] = exposure
            result[label + "_success"] = wins
        for window in (10, 400):
            check = self.reproduction(horizon, window)
            for key in ("eligible", "successful", "repeated", "branching", "longest",
                        "complete", "active_depth"):
                result[f"{key}_{window}"] = check[key]
        return result
