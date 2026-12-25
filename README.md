# Project Genesis

When a cell divides, does its family do better if the two cells stay together? Genesis is a 2D artificial-life simulation built with Python and NumPy. Each cell steers using two chemical readings, an energy level and a small recurrent controller.

[Project plan](PLAN.md) · [Adhesion experiment and results](experiments/README.md)

## Run the first experiment

Use Python 3.10 or newer. From the repository root on macOS or Linux, run the following commands.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m genesis --seed 42 --ticks 500 --compare --replay runs/adhesion.html
python -m unittest discover -s tests -v
```

Open `runs/adhesion.html` in a browser. The two recordings share a timeline. Green squares hold food. Cell colour shows ancestry and the dark dot shows heading. Cyan rings and lines mark actual bonds. Use **Next bond** to jump to a new connection. The replay works offline.

| Option | Behaviour |
| --- | --- |
| Default | Phase 2B with physical contacts and heritable adhesion |
| `--no-adhesion` | Phase 2A with identical contact physics and the bond mechanism disabled |
| `--compare` | Run both Phase 2 settings with the same seed and print both summaries |
| `--point-cells` | Original Phase 1 movement, with no collisions or bonds |
| `--no-learning` | Disable lifetime weight updates while retaining memory, inheritance and mutation |

Choose one movement mode. The learning switch works with any mode. Omit `--replay` for long experiments because recording retains every frame in memory. The simulation stops at extinction or the requested tick limit.

## What happens on a tick

1. Sixteen renewable food patches refill on a 48 × 48 grid. A chemical signal spreads and decays. Both axes wrap.
2. Each cell samples the signal to its left and right and reads its own energy. Its four recurrent units choose a turn. In Phase 2, heading determines thrust. Contact forces and any bonds affect actual motion.
3. Cells that land on the same tile divide the available food equally, up to one unit each. Each cell pays a fixed cost of 0.065 energy. There is no exchange of stored energy between cells.
4. Food intake minus that cost supplies each cell's reward. A policy gradient adjusts the controller's output weights using a decaying trace of recent decisions. Inherited weights remain separate.
5. Depleted cells die. At 12 units a cell divides, retaining half its energy and giving half to a newborn. The child receives a mutated starting controller and adhesion trait, with fresh memory and zero learned offsets. Only Phase 2B can create a bond at division.

The summary counts births, deaths, living cells, surviving founder families and the greatest parent-to-child depth among living cells. Founders have depth zero. Connected groups exclude solitary cells. The oldest bond age is measured in ticks. Mean ended lifetime excludes still-active links.

## Reproduce the comparisons

```sh
python -m genesis.experiment --seeds 128 --ticks 500 --workers 4 --csv runs/adhesion-500.csv
python -m genesis.experiment --seeds 128 --ticks 1000 --workers 4 --csv runs/adhesion-1000.csv
```

The experiment prints paired differences and bootstrap intervals. Reduce `--workers` to use fewer CPU cores. A common seed matches initial conditions. As populations diverge, subsequent random draws can differ. Use the same Python and NumPy versions when checking repeatability.

To reproduce the [Phase 1 comparison](PLAN.md#first-experiment), run these commands.

```sh
python -m genesis --point-cells --seed 42 --ticks 500
python -m genesis --point-cells --seed 42 --ticks 500 --no-learning
```

## Code map

- [World](genesis/world.py) handles food, energy, the cell lifecycle, trait inheritance and bond formation.
- [Physics](genesis/physics.py) handles periodic contacts, spring forces, rupture and connected groups.
- [Brain](genesis/brain.py) implements batched recurrent controllers.
- [Experiment](genesis/experiment.py) runs matched seed pairs and computes contrasts.
- [CLI](genesis/__main__.py) records frames for the [offline replay](genesis/replay.html).
- [Tests](tests/) cover simulation invariants, contacts, inheritance, paired controls and recording.
