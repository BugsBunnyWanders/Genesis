"""Run the simulation without a display. Optionally record a portable replay."""
import argparse
from dataclasses import replace
import json
from importlib.resources import files
from pathlib import Path

import numpy as np

from .colonies import MIN_COLONY, TOLERANCE
from .hazards import Pulses
from .physics import components
from .predators import Predators
from .shells import Shells
from .world import FoodCycle, Rules, World, parse_sharing_rate


def summary(world, membranes):
    stats = world.stats()
    stats.update(world.sharing_stats())
    if membranes:
        stats.update(world.membrane_stats())
    stats.update(world.pressure_stats())
    if (membranes or world.rules.rich_patches or world.rules.bond_tolerance != 1
            or world.shells or world.hazards or world.predators):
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
    if world.rules.conditional_sharing:
        data["limit"] = world.last_limit
    if world.predators:
        data["hunters"] = [vars(h).copy() for h in world.predators.hunters]
        data["attempts"] = world.predators.events
    if world.hazards and world.hazards.last is not None:
        angle, ids, positions, dose, bonds = world.hazards.last
        data["pulse"] = dict(angle=angle, cells=np.column_stack((ids, positions, dose)).tolist(),
                             bonds=[[b.parent, b.child] for b in bonds])
    if world.shells:
        s = world.shells
        if not world.tick:
            data["sites"] = s.sites.tolist()
        data["shells"] = [[int(d) / s.QUARTERS, int(left), s.last_opened.get(i, 0)]
                          for i, (d, left) in enumerate(zip(s.damage, s.remaining))]
    return data


def simulate(seed, rules, ticks, record, membranes=False):
    world = World(seed, rules)
    recording = [frame(world, membranes)] if record else []
    feeding = {}

    def observe(current, intake):
        # Record stable IDs before transfers or division can change the rows.
        fed = set(current.ids[intake > 0].tolist())
        mixed = [g for g in components(current.bonds)
                 if len(g) >= MIN_COLONY and 0 < len(g & fed) < len(g)]
        feeding["fed_ids"] = sorted(fed)
        feeding["mixed_ids"] = sorted(max(mixed, key=len, default=set()))

    observer = observe if record and (rules.rich_patches or rules.bond_tolerance != 1) else None
    for _ in range(ticks):
        world.step(observer)
        if record:
            recording.append({**frame(world, membranes), **feeding})
        if not world.populated():
            break
    return summary(world, membranes), recording


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ticks", type=int, default=500)
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--no-learning", action="store_true", help="keep inherited behaviour only")
    cli.add_argument("--cycling-food", action="store_true",
                     help="periodically deplete and restore groups of food patches")
    cli.add_argument("--hard-shells", action="store_true",
                     help="protect the centre of each patch with a renewable shell")
    cli.add_argument("--predators", action="store_true",
                     help="introduce four evolving foragers at tick 1001")
    cli.add_argument("--hazards", nargs="?", choices=("shielded", "uniform"),
                     const="shielded", default="off",
                     help="directional pulses with geometric shadows or a uniform dose")
    cli.add_argument("--rich-patches", action="store_true",
                     help="concentrate the same food budget in eight separated patches")
    cli.add_argument("--colony-bonds", action="store_true",
                     help="allow bonds to stretch 2.5 times farther before breaking")
    cli.add_argument("--conditional-sharing", nargs="?", const="both",
                     choices=("reserve", "threshold", "both"),
                     help="evolve the donor reserve, neighbour cutoff or both (default rate 10%%)")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--no-adhesion", action="store_true", help="collisions only (Phase 2A)")
    mode.add_argument("--point-cells", action="store_true", help="original Phase 1 motion")
    mode.add_argument("--compare", action="store_true", help="also run the preceding phase as control")
    mode.add_argument("--compare-limits", action="store_true",
                      help="compare threshold alone (left) with reserve alone (right)")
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
    if args.compare_limits:
        if args.conditional_sharing:
            cli.error("--compare-limits already selects both single-trait worlds")
        args.conditional_sharing = "reserve"
    if args.conditional_sharing and not evolving and not args.sharing:
        args.sharing = 0.10
    if evolving and not 0 <= args.evolve_permeability <= 0.5:
        cli.error("starting permeability must be between 0 and 0.5")
    if (args.sharing or evolving) and (args.point_cells or args.no_adhesion):
        cli.error("sharing requires adhesion")
    if args.colony_bonds and (args.point_cells or args.no_adhesion):
        cli.error("colony bonds require adhesion")
    if args.hazards == "shielded" and args.point_cells:
        cli.error("shielding requires a positive cell radius")
    if args.predators and args.point_cells:
        cli.error("predation requires a positive cell radius")

    rules = Rules(adhesion=not (args.no_adhesion or args.point_cells),
                  hard_shells=args.hard_shells,
                  predation=args.predators,
                  hazards=args.hazards,
                  cycling_food=args.cycling_food,
                  rich_patches=args.rich_patches,
                  bond_tolerance=TOLERANCE if args.colony_bonds else 1.0,
                  sharing_rate=args.evolve_permeability if evolving else args.sharing,
                  evolve_permeability=evolving,
                  conditional_sharing=bool(args.conditional_sharing),
                  evolving_limit=args.conditional_sharing or "both",
                  radius=0 if args.point_cells else Rules.radius,
                  learning_rate=0 if args.no_learning else Rules.learning_rate)
    membranes = evolving or rules.conditional_sharing
    stats, recording = simulate(args.seed, rules, args.ticks, args.replay, membranes)
    control = None
    if args.compare or args.compare_limits:
        if args.compare_limits:
            baseline = replace(rules, evolving_limit="threshold")
        elif args.conditional_sharing:
            baseline = replace(rules, conditional_sharing=False, evolving_limit="both")
        elif evolving:
            baseline = replace(rules, sharing_rate=0.10, evolve_permeability=False)
        else:
            baseline = replace(rules, sharing_rate=0) if args.sharing else replace(rules, adhesion=False)
        off, control = simulate(args.seed, baseline, args.ticks, args.replay, membranes)
        if args.compare_limits:
            stats = dict(threshold=off, reserve=stats)
        elif args.conditional_sharing:
            stats = dict(passive=off, conditional=stats)
        elif evolving:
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
        if args.conditional_sharing:
            data["conditional"] = True
            data["evolving_limit"] = rules.evolving_limit
            data["compare_limits"] = args.compare_limits
        if rules.cycling_food:
            data["cycle"] = dict(patches=rules.patch_count, warmup=FoodCycle.WARMUP,
                                 dry=FoodCycle.DRY, slot=FoodCycle.SLOT)
        if rules.hard_shells:
            data["barriers"] = dict(sites=recording[0]["sites"],
                                    strength=Shells.STRENGTH, duration=Shells.OPEN_TICKS)
        if rules.hazards != "off":
            data["hazards"] = dict(mode=rules.hazards, first=Pulses.FIRST, period=Pulses.PERIOD,
                                   dose=Pulses.DOSE)
        if rules.predation:
            data["predation"] = dict(first=Predators.FIRST, mouth=Predators.MOUTH,
                                     efficiency=Predators.YIELD)
        if rules.rich_patches or args.colony_bonds:
            data["colonies"] = dict(patches=rules.patch_count, tolerance=rules.bond_tolerance,
                                    minimum=MIN_COLONY)
        template = files("genesis").joinpath("replay.html").read_text(encoding="utf8")
        html = template.replace("__RECORDING__", json.dumps(data, separators=(",", ":")))
        args.replay.parent.mkdir(parents=True, exist_ok=True)
        args.replay.write_text(html, encoding="utf8")


if __name__ == "__main__":
    main()
