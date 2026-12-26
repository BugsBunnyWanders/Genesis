"""Build a portable clip of a real fragmentation sequence after the census."""
from importlib.resources import files
import json


class Recording:
    def __init__(self, tracker):
        self.tracker = tracker
        self.frames = []

    def observe(self, world):
        self.tracker.observe(world)
        # Tracker replaces the owner map, and bonds are immutable. Positions
        # change in place, so keep a copy until we know which interval to show.
        self.frames.append((world.ids.copy(), world.pos.copy(), tuple(world.bonds),
                            self.tracker.owner))

    def clip(self, horizon):
        nodes = self.tracker.colonies
        assessment = self.tracker.reproduction(horizon)
        depth, success = assessment["depth"], assessment["success"]
        path = []
        if depth:
            cid = max(depth, key=depth.get)
            for _ in range(depth[cid]):
                cid = nodes[cid].parent
            # Show all successful branches of this family, including a
            # sister that reproduces outside the longest chain.
            pending = [cid]
            while pending:
                parent = pending.pop()
                path.append(parent)
                pending.extend(child for child in success[parent] if child in success)
            path.sort(key=lambda i: (nodes[i].ended, i))
        else:
            # No qualifying reproduction. Show a raw split, if one exists.
            path = [c.id for c in nodes if c.daughters][:1]
        start = max(1, nodes[path[0]].ended - 40) if path else 1
        end = min(len(self.frames), nodes[path[-1]].ended + 120 if path else 200)
        events = []
        lanes = []
        if path:
            lanes.append(path[0])
        for cid in path:
            c = nodes[cid]
            viable = success.get(cid, [])
            lanes.extend(c.daughters)
            events.append(dict(parent=cid, tick=c.ended, daughters=c.daughters,
                               viable=viable, loss=c.member_died, observed=c.ended + 100 <= horizon))
        colonies = [dict(id=i, parent=nodes[i].parent, born=nodes[i].born, ended=nodes[i].ended,
                         initial=len(nodes[i].founders), sizes=nodes[i].sizes)
                    for i in lanes]
        selected = set(lanes)
        frames = []
        for ids, positions, bonds, owner in self.frames[start-1:end]:
            cells, background = [], []
            for i, (x, y) in zip(ids.tolist(), positions.round(3).tolist()):
                if owner.get(i) in selected:
                    cells.append([i, x, y, owner[i]])
                else:
                    background.append([x, y])
            links = [[b.parent, b.child] for b in bonds if owner.get(b.parent) in selected]
            frames.append(dict(cells=cells, links=links, background=background))
        return dict(start=start, events=events, colonies=colonies, frames=frames,
                    longest=assessment["longest"])

    def write(self, path, seed, condition, horizon, size):
        data = dict(seed=seed, condition=condition, horizon=horizon, size=size, **self.clip(horizon))
        template = files("genesis").joinpath("colony_replay.html").read_text(encoding="utf8")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(template.replace("__RECORDING__", json.dumps(data, separators=(",", ":"))),
                        encoding="utf8")
