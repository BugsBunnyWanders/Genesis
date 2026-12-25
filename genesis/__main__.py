"""Run the simulation without a display. Optionally record a portable replay."""
import argparse
from dataclasses import replace
import json
from importlib.resources import files
from pathlib import Path

import numpy as np

from .world import FoodCycle, Rules, World, parse_sharing_rate


def summary(world, membranes):
    stats = world.stats()
    if membranes:
        stats.update(world.membrane_stats())
        stats["descendants"] = int(np.count_nonzero(world.parent >= 0))
    return stats


def frame(world, membranes=False):
    y, x = np.nonzero(world.food > 0.01)
    food = np.column_stack((x, y, world.food[y, x])).round(2)
    cells = np.column_stack((world.pos, world.angle, world.energy, world.lineage,
                             world.ids, world.parent, world.strength))
    links = [[b.parent, b.child, b.formed] for b in world.bonds]
    if membranes:
        cells = np.column_stack((cells, world.permeability))
    data = {**summary(world, membranes), "food": food.tolist(),
            "cells": cells.round(5 if membranes else 3).tolist(),
            "links": links, "flows": world.flows, "rescued_ids": world.rescued_ids}
    if world.food_cycle:
        group = world.food_cycle.dry_group(world.tick)
        data["dry_sites"] = [] if group is None else world.food_cycle.groups[group].tolist()
    return data


def simulate(seed, rules, ticks, record, membranes=False):
    world = World(seed, rules)
    recording = [frame(world, membranes)] if record else []
    for _ in range(ticks):
        world.step()
        if record:
            recording.append(frame(world, membranes))
        if not len(world.energy):
            break
    return summary(world, membranes), recording


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ticks", type=int, default=500)
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--no-learning", action="store_true", help="keep inherited behaviour only")
    cli.add_argument("--cycling-food", action="store_true",
                     help="periodically deplete and restore groups of food patches")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--no-adhesion", action="store_true", help="collisions only (Phase 2A)")
    mode.add_argument("--point-cells", action="store_true", help="original Phase 1 motion")
    mode.add_argument("--compare", action="store_true", help="also run the preceding phase as control")
    sharing = cli.add_mutually_exclusive_group()
    sharing.add_argument("--sharing", type=parse_sharing_rate, nargs="?", const=0.10, default=0.0,
                         metavar="RATE", help="fixed sharing rate (default 0.10)")
    sharing.add_argument("--evolve-permeability", type=float, nargs="?", const=0.10,
                         metavar="START", help="inherit and mutate a starting rate (default 0.10)")
    cli.add_argument("--replay", type=Path, help="save a self-contained .html replay")
    args = cli.parse_args()
    if args.ticks < 0 or args.seed < 0:
        cli.error("ticks and seed must be nonnegative")
    if args.replay and args.replay.suffix.lower() != ".html":
        cli.error("use an .html file for the replay")
    evolving = args.evolve_permeability is not None
    if evolving and not 0 <= args.evolve_permeability <= 0.5:
        cli.error("starting permeability must be between 0 and 0.5")
    if (args.sharing or evolving) and (args.point_cells or args.no_adhesion):
        cli.error("sharing requires adhesion")

    rules = Rules(adhesion=not (args.no_adhesion or args.point_cells),
                  cycling_food=args.cycling_food,
                  sharing_rate=args.evolve_permeability if evolving else args.sharing,
                  evolve_permeability=evolving,
                  radius=0 if args.point_cells else Rules.radius,
                  learning_rate=0 if args.no_learning else Rules.learning_rate)
    stats, recording = simulate(args.seed, rules, args.ticks, args.replay, evolving)
    control = None
    if args.compare:
        if evolving:
            baseline = replace(rules, sharing_rate=0.10, evolve_permeability=False)
        else:
            baseline = replace(rules, sharing_rate=0) if args.sharing else replace(rules, adhesion=False)
        off, control = simulate(args.seed, baseline, args.ticks, args.replay, evolving)
        if evolving:
            stats = dict(fixed=off, evolving=stats)
        elif args.sharing:
            stats = dict(adhesion=off, sharing=stats)
        else:
            stats = dict(collisions=off, adhesion=stats)
    print(json.dumps(stats))
    if args.replay:
        data = dict(seed=args.seed, size=rules.size, threshold=rules.divide_at,
                    learning=not args.no_learning, adhesion=rules.adhesion,
                    radius=rules.radius, sharing_rate=rules.sharing_rate,
                    evolving=evolving, frames=recording, control=control)
        if rules.cycling_food:
            data["cycle"] = dict(patches=rules.food_sites, warmup=FoodCycle.WARMUP,
                                 dry=FoodCycle.DRY, slot=FoodCycle.SLOT)
        template = files("genesis").joinpath("replay.html").read_text(encoding="utf8")
        html = template.replace("__RECORDING__", json.dumps(data, separators=(",", ":")))
        args.replay.parent.mkdir(parents=True, exist_ok=True)
        args.replay.write_text(html, encoding="utf8")


if __name__ == "__main__":
    main()
