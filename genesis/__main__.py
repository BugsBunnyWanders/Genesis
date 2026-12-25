"""Run the simulation without a display. Optionally record a portable replay."""
import argparse
from dataclasses import replace
import json
from importlib.resources import files
from pathlib import Path

import numpy as np

from .world import Rules, World, parse_sharing_rate


def frame(world):
    y, x = np.nonzero(world.food > 0.01)
    food = np.column_stack((x, y, world.food[y, x])).round(2)
    cells = np.column_stack((world.pos, world.angle, world.energy, world.lineage,
                             world.ids, world.parent, world.strength))
    links = [[b.parent, b.child, b.formed] for b in world.bonds]
    return {**world.stats(), "food": food.tolist(), "cells": cells.round(3).tolist(),
            "links": links, "flows": world.flows, "rescued_ids": world.rescued_ids}


def simulate(seed, rules, ticks, record):
    world = World(seed, rules)
    recording = [frame(world)] if record else []
    for _ in range(ticks):
        world.step()
        if record:
            recording.append(frame(world))
        if not len(world.energy):
            break
    return world.stats(), recording


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ticks", type=int, default=500)
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--no-learning", action="store_true", help="keep inherited behaviour only")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--no-adhesion", action="store_true", help="collisions only (Phase 2A)")
    mode.add_argument("--point-cells", action="store_true", help="original Phase 1 motion")
    mode.add_argument("--compare", action="store_true", help="also run the preceding phase as control")
    cli.add_argument("--sharing", type=parse_sharing_rate, nargs="?", const=0.10, default=0.0,
                     metavar="RATE", help="share energy through intact bonds (default 0.10)")
    cli.add_argument("--replay", type=Path, help="save a self-contained .html replay")
    args = cli.parse_args()
    if args.ticks < 0 or args.seed < 0:
        cli.error("ticks and seed must be nonnegative")
    if args.replay and args.replay.suffix.lower() != ".html":
        cli.error("use an .html file for the replay")
    if args.sharing and (args.point_cells or args.no_adhesion):
        cli.error("--sharing requires adhesion")

    rules = Rules(adhesion=not (args.no_adhesion or args.point_cells),
                  sharing_rate=args.sharing,
                  radius=0 if args.point_cells else Rules.radius,
                  learning_rate=0 if args.no_learning else Rules.learning_rate)
    stats, recording = simulate(args.seed, rules, args.ticks, args.replay)
    control = None
    if args.compare:
        baseline = replace(rules, sharing_rate=0) if args.sharing else replace(rules, adhesion=False)
        off, control = simulate(args.seed, baseline, args.ticks, args.replay)
        if args.sharing:
            stats = dict(adhesion=off, sharing=stats)
        else:
            stats = dict(collisions=off, adhesion=stats)
    print(json.dumps(stats))
    if args.replay:
        data = dict(seed=args.seed, size=rules.size, threshold=rules.divide_at,
                    learning=not args.no_learning, adhesion=rules.adhesion,
                    radius=rules.radius, sharing_rate=rules.sharing_rate,
                    frames=recording, control=control)
        template = files("genesis").joinpath("replay.html").read_text(encoding="utf8")
        html = template.replace("__RECORDING__", json.dumps(data, separators=(",", ":")))
        args.replay.parent.mkdir(parents=True, exist_ok=True)
        args.replay.write_text(html, encoding="utf8")


if __name__ == "__main__":
    main()
