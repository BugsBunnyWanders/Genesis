"""Run the simulation without a display. Optionally record a portable replay."""
import argparse
import json
from importlib.resources import files
from pathlib import Path

import numpy as np

from .world import Rules, World


def frame(world):
    y, x = np.nonzero(world.food > 0.01)
    food = np.column_stack((x, y, world.food[y, x])).round(2)
    cells = np.column_stack((world.pos, world.angle, world.energy, world.lineage))
    return {**world.stats(), "food": food.tolist(), "cells": cells.round(3).tolist()}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ticks", type=int, default=500)
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--no-learning", action="store_true", help="keep inherited behaviour only")
    cli.add_argument("--replay", type=Path, help="save a self-contained .html replay")
    args = cli.parse_args()
    if args.ticks < 0 or args.seed < 0:
        cli.error("ticks and seed must be nonnegative")
    if args.replay and args.replay.suffix.lower() != ".html":
        cli.error("use an .html file for the replay")

    rules = Rules(learning_rate=0) if args.no_learning else Rules()
    world = World(args.seed, rules)
    recording = [frame(world)] if args.replay else []
    for _ in range(args.ticks):
        world.step()
        if args.replay:
            recording.append(frame(world))
        if not len(world.energy):
            break
    print(json.dumps(world.stats()))
    if args.replay:
        data = dict(seed=args.seed, size=rules.size, threshold=rules.divide_at,
                    learning=not args.no_learning, frames=recording)
        template = files("genesis").joinpath("replay.html").read_text(encoding="utf8")
        html = template.replace("__RECORDING__", json.dumps(data, separators=(",", ":")))
        args.replay.parent.mkdir(parents=True, exist_ok=True)
        args.replay.write_text(html, encoding="utf8")


if __name__ == "__main__":
    main()
