# Project Genesis

Can a population of artificial cells learn to forage from two local chemical readings? Can useful starting behaviours persist when each newborn starts with an empty memory?

This first experiment runs a 2D world in Python and NumPy. The simulation works headlessly. The optional replay runs offline in a browser.

Read the [project plan](PLAN.md) for the seven-stage roadmap, from single cells to the evolution of senses and nervous systems. The first major milestone is a stable multicellular lineage.

## Run the first experiment

Use Python 3.10 or newer. From the repository root on macOS or Linux, run the following commands.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m genesis --seed 42 --ticks 500 --replay runs/first-cells.html
python -m unittest discover -s tests -v
```

Open `runs/first-cells.html` to play or scrub through the run. Green squares hold food. Each cell's colour identifies its founding family, its size encodes energy, and the dark spot shows heading. These are visual cues for the observer. Cells have no vision.

## What happens on a tick

1. Sixteen renewable food patches refill on a 48 × 48 grid. A chemical signal spreads and decays. Both axes wrap.
2. Each cell samples that signal to its left and right and reads its own energy. Its four recurrent units choose a turn. The cell moves continuously at a fixed speed.
3. Cells that land on the same tile share its available food equally, up to one unit each. A fixed energy cost is charged each tick.
4. Energy gained less that cost supplies the reward. A policy-gradient update adjusts the controller's output weights using a decaying trace of recent decisions. The inherited weights remain separate.
5. Depleted cells die. At 12 units a cell divides, retaining half its energy and giving half to a newborn. The child receives a mutated copy of the parent's starting controller, with fresh memory and zero learned offsets.

The summary counts living cells, births since initialization, deaths, surviving founder families, and the greatest parent-to-child depth among living cells. Founders have depth zero. Overlapping generations mean tick count and generation depth measure different things.

## Compare with learning switched off

```sh
python -m genesis --seed 42 --ticks 500 --no-learning --replay runs/inherited.html
```

This switch disables lifetime weight updates. Recurrent memory, mutation and selection still operate. Compare multiple seeds before drawing conclusions. Population changes alter subsequent random draws. A shared seed matches initial conditions, while later experiences can differ. Use the same Python and NumPy versions when checking repeatability.

Omit `--replay` for long experiments. A recording retains every frame in memory. The simulation stops when all cells die or the tick limit is reached.

## Scope

Cells are point agents and can overlap. Food replenishment is external. There is no adhesion, cell communication, body development or light sensing yet. The next experiment is to add a heritable attachment strength at division, then compare matched worlds with and without attachment. Track persistent connections separately from cells merely gathering at food patches.

## Code map

- `genesis/world.py` defines the rules, environment, energy accounting and inheritance.
- `genesis/brain.py` implements the batched neural controllers.
- `genesis/__main__.py` runs the experiment and records optional frames.
- `genesis/replay.html` draws the recorded state. It never controls any cell.
- `tests/` covers simulation invariants, learning boundaries, repeatability and recording.
