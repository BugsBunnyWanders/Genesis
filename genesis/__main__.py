"""Run the simulation without a display. Optionally record a portable replay."""
import argparse
from dataclasses import replace
import json
from importlib.resources import files
from pathlib import Path

import numpy as np

from . import traits
from .colonies import MIN_COLONY, TOLERANCE
from .hazards import Pulses
from .motion import RANGE as MOTION_RANGE
from .physics import components
from .predators import Predators
from .shells import Shells
from .signals import RANGE as SIGNAL_RANGE
from .world import FoodCycle, Rules, World, parse_sharing_rate


def summary(world, membranes):
    stats = world.stats()
    if world.specialisation:
        stats.update(traits.census(world))
    if world.signals:
        stats.update(world.signals.stats())
    if world.motion:
        stats.update(world.motion.stats())
    stats.update(world.sharing_stats())
    if membranes:
        stats.update(world.membrane_stats())
    stats.update(world.pressure_stats())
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
    if world.specialisation:
        data["allocations"] = world.specialisation.shares.round(5).tolist()
    if world.rules.conditional_sharing:
        data["limit"] = world.last_limit
    if world.signals:
        data["signal_event"] = world.signals.last
    if world.motion:
        data["motion_event"] = world.motion.last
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
    if world.predators:
        world.predators.record = bool(record)
    if world.motion:
        world.motion.record = bool(record)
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
    cli.add_argument("--hidden", type=int, choices=(4, 8, 16), default=Rules.hidden,
                     help="recurrent units per cell (default 4)")
    cli.add_argument("--full-learning", action="store_true",
                     help="also learn sensory and recurrent weights during life")
    cli.add_argument("--specialisation", choices=traits.MODES[1:], nargs="?", const="regulated",
                     help="inherit mutable capacity shares, optionally regulated by local memory")
    cli.add_argument("--injury", action="store_true",
                     help="lose energy on an escaped grip (requires --predators)")
    cli.add_argument("--cycling-food", action="store_true",
                     help="periodically deplete and restore groups of food patches")
    cli.add_argument("--hard-shells", action="store_true",
                     help="protect the centre of each patch with a renewable shell")
    cli.add_argument("--predators", action="store_true",
                     help="introduce four evolving foragers at tick 1001")
    cli.add_argument("--physical-ingestion", action="store_true",
                     help="close the whole mouth against disks and tethers (requires --predators)")
    cli.add_argument("--mouth-radius", type=float, default=None,
                     help="feeding aperture radius for either feeding rule (default 0.56)")
    cli.add_argument("--signalling", action="store_true",
                     help="enable heritable local signals. --specialisation takes priority for --compare")
    cli.add_argument("--motion-sensing", action="store_true",
                     help="sense nearby movement. With --signalling --compare, both worlds sense it")
    cli.add_argument("--hazards", nargs="?", choices=("shielded", "fixed", "uniform"),
                     const="shielded", default="off",
                     help="pulses from changing (shielded) or fixed directions, or a uniform dose")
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
    comparison = cli.add_mutually_exclusive_group()
    comparison.add_argument("--compare", action="store_true",
                            help="compare with balanced cells for --specialisation, otherwise the preceding phase")
    comparison.add_argument("--compare-limits", action="store_true",
                            help="compare threshold alone (left) with reserve alone (right)")
    comparison.add_argument("--compare-ingestion", action="store_true",
                            help="compare the original and physical mouths at the same radius")
    comparison.add_argument("--compare-direction", action="store_true",
                            help="compare changing and fixed pulse directions with the same cells")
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
    if args.compare and not (args.signalling or args.motion_sensing or args.specialisation) and (
            args.no_adhesion or args.point_cells):
        cli.error("comparing unbonded worlds requires --signalling, --motion-sensing or --specialisation")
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
    if args.compare_direction:
        if args.hazards not in ("off", "fixed"):
            cli.error("--compare-direction uses fixed and changing geometric shielding")
        args.hazards = "fixed"
    if args.hazards in ("shielded", "fixed") and args.point_cells:
        cli.error("shielding requires a positive cell radius")
    if args.predators and args.point_cells:
        cli.error("predation requires a positive cell radius")
    if args.injury and not args.predators:
        cli.error("--injury requires --predators")
    physical = args.physical_ingestion or args.compare_ingestion
    if (physical or args.mouth_radius is not None) and not args.predators:
        cli.error("mouth settings require --predators")
    mouth = Predators.MOUTH if args.mouth_radius is None else args.mouth_radius
    if not 0 < mouth < Rules.size / 2 - Rules.radius:
        cli.error("mouth radius must be positive and fit inside the world")

    rules = Rules(adhesion=not (args.no_adhesion or args.point_cells),
                  hidden=args.hidden, full_learning=args.full_learning, injury=args.injury,
                  signalling=args.signalling,
                  motion_sensing=args.motion_sensing,
                  hard_shells=args.hard_shells,
                  predation=args.predators,
                  physical_ingestion=physical, mouth_radius=mouth,
                  specialisation=args.specialisation or "off",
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
    if args.compare or args.compare_limits or args.compare_ingestion or args.compare_direction:
        if args.compare_direction:
            baseline = replace(rules, hazards="shielded")
        elif args.compare_ingestion:
            baseline = replace(rules, physical_ingestion=False)
        elif args.compare_limits:
            baseline = replace(rules, evolving_limit="threshold")
        elif args.specialisation:
            baseline = replace(rules, specialisation="off")
        elif args.signalling:
            baseline = replace(rules, signalling=False)
        elif args.motion_sensing:
            baseline = replace(rules, motion_sensing=False)
        elif args.conditional_sharing:
            baseline = replace(rules, conditional_sharing=False, evolving_limit="both")
        elif evolving:
            baseline = replace(rules, sharing_rate=0.10, evolve_permeability=False)
        else:
            baseline = replace(rules, sharing_rate=0) if args.sharing else replace(rules, adhesion=False)
        off, control = simulate(args.seed, baseline, args.ticks, args.replay, membranes)
        if args.compare_direction:
            stats = dict(random=off, fixed=stats)
        elif args.compare_ingestion:
            stats = dict(legacy=off, physical=stats)
        elif args.compare_limits:
            stats = dict(threshold=off, reserve=stats)
        elif args.specialisation:
            stats = {"balanced": off, args.specialisation: stats}
        elif args.signalling:
            stats = dict(silent=off, signalling=stats)
        elif args.motion_sensing:
            stats = dict(no_motion_sensing=off, motion_sensing=stats)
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
                    hidden=rules.hidden, full_learning=rules.full_learning,
                    learning=not args.no_learning, adhesion=rules.adhesion,
                    radius=rules.radius, sharing_rate=rules.sharing_rate,
                    evolving=evolving, frames=recording, control=control)
        if args.specialisation:
            data.update(specialisation=args.specialisation, traits=traits.TRAITS,
                        compare_specialisation=args.compare)
        if args.signalling:
            data["signalling"] = dict(range=SIGNAL_RANGE)
        if args.motion_sensing:
            data["motion"] = dict(range=MOTION_RANGE)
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
            data["compare_direction"] = args.compare_direction
            data["hazards"] = dict(mode=rules.hazards, first=Pulses.FIRST, period=Pulses.PERIOD,
                                   dose=Pulses.DOSE)
        if rules.predation:
            data["predation"] = dict(first=Predators.FIRST, mouth=rules.mouth_radius,
                                     efficiency=Predators.YIELD)
            if physical:
                data["predation"]["physical"] = True
                data["compare_ingestion"] = args.compare_ingestion
            if rules.injury:
                data["predation"]["injury"] = Predators.INJURY
        if rules.rich_patches or args.colony_bonds:
            data["colonies"] = dict(patches=rules.patch_count, tolerance=rules.bond_tolerance,
                                    minimum=MIN_COLONY)
        template = files("genesis").joinpath("replay.html").read_text(encoding="utf8")
        html = template.replace("__RECORDING__", json.dumps(data, separators=(",", ":")))
        args.replay.parent.mkdir(parents=True, exist_ok=True)
        args.replay.write_text(html, encoding="utf8")


if __name__ == "__main__":
    main()
