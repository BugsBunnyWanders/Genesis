# Project Genesis

When a cell divides, does its family do better if the two cells stay together? Genesis is a 2D artificial-life simulation built with Python and NumPy. Each cell steers using two chemical readings, an energy level and a small recurrent controller.

[Project plan](PLAN.md) · [Adhesion](experiments/README.md) · [Fixed sharing](experiments/SHARING.md) · [Evolving permeability](experiments/PERMEABILITY.md)
· [Cycling food](experiments/CYCLING-FOOD.md) · [Connected colonies](experiments/COLONIES.md) · [Sharing with stronger bonds](experiments/STRONG-BONDS.md) · [Conditional sharing](experiments/CONDITIONAL.md) · [Reserve vs threshold](experiments/LIMITS.md) · [Colony reproduction](experiments/REPRODUCTION.md) · [Hard-shell food](experiments/HARD-FOOD.md) · [Physical shielding](experiments/SHIELDING.md) · [Physical predation](experiments/PREDATION.md) · [Genesis Prime](PLAN.md#genesis-prime)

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

## Try energy sharing

```sh
python -m genesis --seed 2 --ticks 1000 --sharing --compare --replay runs/sharing.html
```

Both panels in `runs/sharing.html` now have physical bonds. Only the right panel allows energy to move along them. **Next transfer** highlights a donor in gold and a recipient in green. **Next rescue** jumps to a tick where a cell would have died without the incoming energy. Seed 2 illustrates this at tick 741. This example was selected to show a rescue. See the [128-seed comparison](experiments/SHARING.md) for the overall result.

## Let the sharing rate evolve

```sh
python -m genesis --seed 42 --ticks 1000 --evolve-permeability --compare --replay runs/permeability.html
```

Open `runs/permeability.html` to compare a fixed 10% population on the left with a population whose children inherit a mutated permeability on the right. The line follows the mean trait among living cells. The bond rate averages the lower permeability in each linked pair. The realised rate accounts for the energy differences and the number of neighbours over the run. See [the experiment](experiments/PERMEABILITY.md) for how to interpret all three.

The [20,000-tick follow-up](experiments/PERMEABILITY-20000.md) compares all 128 seeds at 12 checkpoints. It tests whether two different starting rates converge and whether mutable populations leave more living descendants than the fixed 10% control.

## Rotate food shortages

```sh
python -m genesis --seed 42 --ticks 1000 --cycling-food --evolve-permeability --compare --replay runs/food.html
```

Open `runs/food.html` and choose **Next shortage**. At tick 201 four of the sixteen patches lose their food. Orange rings mark the dry centres. **Next recovery** takes you to tick 261 when the depleted patches begin refilling. After 40 ticks another group dries out. Each group takes one turn every 400 ticks.

The schedule and total planned refill match across the two panels. The left uses fixed 10% sharing. On the right, permeability starts at 10% and can mutate. The [128-seed food experiment](experiments/CYCLING-FOOD.md) measures how the two populations fare through shortages and recovery.

## Watch a colony feed

```sh
python -m genesis --seed 34 --ticks 1000 --cycling-food --rich-patches --colony-bonds --sharing --compare --replay runs/colonies.html
```

Both populations get eight separated food patches and bonds that can stretch farther. Only the right panel allows sharing. Choose **Next uneven meal** to find a bonded group of at least four cells where only some ate. At tick 590 on the right, five of twenty connected cells ate directly. This seed illustrates the mechanism. The [six-way experiment](experiments/COLONIES.md) includes every seed, including worlds that died out.

Replace `--sharing` with `--evolve-permeability` to compare fixed 10% sharing on the left with evolving rates on the right.

## Let cells regulate sharing

```sh
python -m genesis --seed 42 --ticks 1000 --cycling-food --colony-bonds --conditional-sharing --evolve-permeability --compare --replay runs/conditional.html
```

Both panels start with 10% permeability and allow it to mutate. The right panel also lets each donor inherit a reserve and a cutoff for helping a neighbour. Choose **Next limited transfer** to see what the cell could have given, what it actually sent and which limit applied. At tick 348 a neighbour has enough energy to exceed the donor's cutoff. At tick 579 a donor gives only the surplus above its own reserve.

Omit `--evolve-permeability` to hold the rate at 10% in both panels. The [matched comparison](experiments/CONDITIONAL.md) includes both versions and the adhesion-only control.

## Compare the two sharing limits

```sh
python -m genesis --seed 34 --ticks 1000 --cycling-food --colony-bonds --compare-limits --replay runs/limits.html
```

On the left, only the threshold for helping a neighbour evolves. **Next threshold block** jumps to tick 294, when the neighbour has 11.168 energy units and the donor's cutoff is 10.702. On the right, only the donor's reserve evolves. At tick 413, cell 83 can spare 0.004 of a proposed 0.015 units before hitting its reserve. **Next reserve limit** finds both partial and fully blocked gifts.

Use `--conditional-sharing reserve --compare` or `--conditional-sharing threshold --compare` in place of `--compare-limits` to compare just that trait with passive sharing. Add `--evolve-permeability` to let the rate change in both panels.

## Follow a colony through generations

```sh
python -m genesis.reproduction --seed 10 --condition adhesion --replay runs/ancestry.html
python -m genesis.reproduction --seed 10 --condition adhesion --history runs/ancestry.json
python -m genesis.reproduction --seed 36 --condition conditional_mutable --replay runs/branches.html
```

Open the replay in a browser. Select each split to see the parent and its daughters. **Before split** shows the last intact frame. **After 100 ticks** checks which pieces grew while remaining connected. Toggle **Follow family** to see their positions in the entire world. Seed 10 illustrates three consecutive successful splits in the adhesion-only treatment.

Seed 36 shows both daughters of colony #88 reproducing. The replay follows all successful branches of the family containing the longest chain. The JSON file includes every colony in the selected world, its founding cell IDs, size changes, parent, daughters and end tick. The IDs in the replay refer to that same genealogy. A connected pair counts as a tracking unit. Each reproducing parent must have at least four cells to leave two bonded pieces.

## Watch a shell open

```sh
python -m genesis --seed 3 --ticks 1000 --cycling-food --colony-bonds --hard-shells --compare --replay runs/shells.html
```

Select **Next opening** to zoom both worlds onto the same food patch. Scrub back a few ticks to see how cells wore down the barrier. A gold square marks a protected centre. Its bar shows remaining protection. A mint square shows how long the food will stay accessible. **Whole world** returns to the map.

Seed 3 compares independent cells on the left with adhesion alone on the right. At tick 84 the right population opens a shell at patch 10. Four distinct cells contributed since the last complete repair. They need not be present at the same time. Add `--sharing` to compare adhesion alone with passive 10% sharing instead.

## Watch a hazard pulse

```sh
python -m genesis --seed 42 --ticks 1000 --cycling-food --colony-bonds --hazards --compare --replay runs/pulses.html
```

Choose **Next pulse**. The left panel shows independent cells. The right panel allows bonds. Below each map the latest pulse appears in a rotated close-up, travelling from left to right. A white ring marks a cell that received the smallest dose in that world. The two close-ups may show different places. Orange cells take the full dose and green cells receive some shelter. Numbers show the energy lost before transfers, death and division. The map above shows positions after the step.

Add `--sharing` to compare adhesion alone with passive 10% sharing. Use `--hazards uniform` for the same schedule with no shadows. You can also combine `--hard-shells` and `--hazards` for exploration. The [Phase 2F-B experiment](experiments/SHIELDING.md) leaves shells off to isolate the effect of the pulses.

## Watch a predator hunt

```sh
python -m genesis --seed 42 --ticks 2000 --cycling-food --colony-bonds --predators --compare --replay runs/hunters.html
```

Open the replay and choose **Next capture**. Hunters arrive at tick 1,001. Coral rings are active mouths and grey rings are digesting. On contact, the close-ups show the cell's actual position and a one-tick comparison with the same grip but no bond forces. The entire cell must fit inside the mouth. This is possible even when it is attached.

In the right panel of seed 42, **Bonds helped hunter** jumps from the start to tick 1,011. **Bonds helped prey** finds the opposite outcome at tick 1,423. Choose **Next hunter birth** to see inherited hunting traits. Use `--sharing` to compare adhesion alone with passive 10% transfers. The [predation experiment](experiments/PREDATION.md) leaves shells and directional pulses off to isolate this pressure. You can enable them together for exploration.

## Options

| Option | Behaviour |
| --- | --- |
| `--predators` | Introduce four foragers once, at tick 1,001 if prey remain. A hunter can starve or reproduce. Its offspring inherit speed, maximum turn and grip strength with mutations. |
| `--hazards [shielded\|uniform]` | Pulse at tick 251 and every 149 ticks thereafter. Defaults to geometric shielding when this option is present. Omit it to disable hazards. |
| `--hard-shells` | Protect each patch centre while leaving surrounding food available. A shell opens with six units of contact and stays open for 12 ticks including the breach. |
| Default | Phase 2B with physical contacts and heritable adhesion |
| `--no-adhesion` | Phase 2A with identical contact physics and the bond mechanism disabled |
| `--sharing [RATE]` | Enable Phase 2C. A single bond transfers 10% of the difference in available reserves per tick by default. Use a rate above 0 and at most 0.5. |
| `--evolve-permeability [START]` | Allow permeability to mutate. All founders start at 0.10 unless specified. The allowed range is 0 to 0.5. |
| `--conditional-sharing [TRAIT]` | Evolve `reserve`, `threshold` or `both` (default). Defaults to fixed 10%. Works with `--sharing` or `--evolve-permeability`. |
| `--compare-limits` | Run threshold alone on the left and reserve alone on the right, with the same starting rate. |
| `--cycling-food` | Rotate local shortages after 200 ticks. The default remains steady food. |
| `--rich-patches` | Place the same scheduled food supply in eight separated patches, doubling the refill per patch. |
| `--colony-bonds` | Multiply the extension a bond can withstand by 2.5. Requires adhesion. |
| `--compare` | Use the same seed for both worlds. Conditional sharing uses passive sharing at the same rate setting as its control. Otherwise the control is collisions alone by default, adhesion alone for `--sharing`, and fixed 10% for `--evolve-permeability`. |
| `--point-cells` | Original Phase 1 movement, with no collisions or bonds |
| `--no-learning` | Disable lifetime weight updates while retaining memory, inheritance and mutation |

Choose one movement mode. The learning switch works with any mode. Omit `--replay` for long experiments because recording retains every frame in memory. The simulation stops at extinction or the requested tick limit.

## What happens on a tick

1. Sixteen renewable food patches (eight with `--rich-patches`) refill on a 48 × 48 grid. A chemical signal spreads and decays. Both axes wrap.
2. Each cell samples the signal to its left and right and reads its own energy. Its four recurrent units choose a turn. In Phase 2, heading determines thrust. Contact forces and any bonds affect actual motion.
3. Cells that land on the same tile divide the available food equally, up to one unit each. Each cell pays a fixed cost of 0.065 energy.
4. Food intake minus that cost supplies each cell's reward. A policy gradient adjusts the controller's output weights using a decaying trace of recent decisions. Inherited weights remain separate.
5. When sharing is enabled, energy moves simultaneously along intact bonds. The less permeable endpoint limits each exchange. Cells with several neighbours have a cap on total outflow. With conditional sharing, a donor checks the neighbour's energy and protects its own reserve across all transfers. Exchange conserves energy and leaves the learning reward unchanged.
6. Depleted cells die. At 12 units a cell divides, retaining half its energy and giving half to a newborn. The child receives a mutated starting controller and adhesion trait, with fresh memory and zero learned offsets. In Phases 2B and 2C, a new bond can form at division. It first participates in exchange on the next tick.

The summary counts births, deaths, living cells, surviving founder families and the greatest parent-to-child depth among living cells. Founders have depth zero. Connected groups exclude solitary cells. The oldest bond age is measured in ticks. Mean ended lifetime excludes still-active links.

## Reproduce the comparisons

```sh
python -m genesis.experiment --seeds 128 --ticks 500 --workers 4 --csv runs/adhesion-500.csv
python -m genesis.experiment --seeds 128 --ticks 1000 --workers 4 --csv runs/adhesion-1000.csv
python -m genesis.experiment --sharing --seeds 128 --ticks 500 --workers 4 --csv runs/sharing-500.csv
python -m genesis.experiment --sharing --seeds 128 --ticks 1000 --workers 4 --csv runs/sharing-1000.csv
python -m genesis.permeability --seeds 128 --ticks 500 1000 --workers 4 --csv runs/permeability.csv
```

Run `python -m genesis.permeability --summarize experiments/permeability.csv` to analyse the saved permeability experiment without simulating again.

For the longer comparison, use `python -m genesis.permeability --summarize experiments/permeability-20000.csv`. The [reproduction instructions](experiments/PERMEABILITY-20000.md#reproduce-the-experiment) also cover rerunning all 384 worlds.

For cycling food, the first command analyses saved results and the second runs 256 new worlds through tick 20,000 or extinction. Both use the earlier steady-food results to compare how much mutation helps or hurts in each environment.

```sh
python -m genesis.permeability --summarize experiments/cycling-food.csv --steady experiments/permeability-20000.csv
python -m genesis.permeability --cycling-food --seeds 128 --workers 4 --steady experiments/permeability-20000.csv
```

For connected colonies, analyse the saved data or rerun all 768 worlds through tick 20,000 or extinction.

```sh
python -m genesis.colonies --summarize experiments/colonies.csv
python -m genesis.colonies --seeds 128 --workers 4 --csv runs/colonies.csv
```

For the [three-way sharing comparison](experiments/STRONG-BONDS.md), keep the original 16 patches and the higher bond extension limit. Use `--strong-bonds` for both analysis and simulation. The two commands below analyse the archive and rerun all 384 worlds, respectively.

```sh
python -m genesis.colonies --strong-bonds --summarize experiments/strong-bonds.csv
python -m genesis.colonies --strong-bonds --seeds 128 --workers 4 --csv runs/strong-bonds.csv
```

To compare conditional sharing, use the previous three worlds per seed as controls. The second command reruns the two new worlds for every seed. Both commands match the control file by seed and checkpoint.

```sh
python -m genesis.colonies --conditional experiments/strong-bonds.csv --summarize experiments/conditional.csv
python -m genesis.colonies --conditional experiments/strong-bonds.csv --seeds 128 --workers 4 --csv runs/conditional.csv
```

To [isolate the effects of reserve and threshold](experiments/LIMITS.md), use both control files. The first command analyses the archive. The second runs all four single-trait worlds per seed and matches them to the five archived worlds.

```sh
python -m genesis.colonies --separate-limits experiments/strong-bonds.csv experiments/conditional.csv --summarize experiments/limits.csv
python -m genesis.colonies --separate-limits experiments/strong-bonds.csv experiments/conditional.csv --seeds 128 --workers 4 --csv runs/limits.csv
```

For [Phase 2E](experiments/REPRODUCTION.md), analyse the five matched populations and the separate same-world competition. The last two commands rerun all 128 seeds.

```sh
python -m genesis.reproduction --summarize experiments/reproduction.csv
python -m genesis.competition --summarize experiments/competition.csv
python -m genesis.reproduction --seeds 128 --workers 4 --csv runs/reproduction.csv
python -m genesis.competition --seeds 128 --workers 4 --csv runs/competition.csv
```

For [Phase 2F-A](experiments/HARD-FOOD.md), the first command reads the six hard-shell populations per seed. The second regenerates them. The optional `--baseline` argument measures how relative performance changed from the corresponding five [Phase 2E](experiments/REPRODUCTION.md) populations with exposed food.

```sh
python -m genesis.hard_food --summarize experiments/hard-food.csv --baseline experiments/reproduction.csv
python -m genesis.hard_food --seeds 128 --workers 4 --csv runs/hard-food.csv --baseline experiments/reproduction.csv
```

For [Phase 2F-B](experiments/SHIELDING.md), read the eight populations per seed or regenerate the entire comparison. The optional baseline supplies the corresponding five worlds per seed without hazards or shells.

```sh
python -m genesis.shielding --summarize experiments/shielding.csv --baseline experiments/reproduction.csv
python -m genesis.shielding --seeds 128 --workers 4 --csv runs/shielding.csv --baseline experiments/reproduction.csv
```

For [Phase 2F-C](experiments/PREDATION.md), each of 128 seeds generates six separate worlds. The first command reads the saved censuses and the second regenerates the populations. The baseline supplies the five comparable populations without predators.

```sh
python -m genesis.predation --summarize experiments/predation.csv --baseline experiments/reproduction.csv
python -m genesis.predation --seeds 128 --workers 4 --csv runs/predation.csv --baseline experiments/reproduction.csv
```

The experiments print paired differences and bootstrap intervals. Reduce `--workers` to use fewer CPU cores. A common seed matches founders. As populations diverge, subsequent random draws can differ. Use the same Python and NumPy versions when checking repeatability.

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
- [Permeability](genesis/permeability.py) compares fixed and evolving rates, tracks neutral mutations and checks sensitivity to the starting value.
- [Colonies](genesis/colonies.py) measures connected groups, uneven feeding and living descendants across patch layouts, bond limits and sharing rules.
- [Lineages](genesis/lineages.py) tracks colony identities. [Reproduction](genesis/reproduction.py) runs the matched experiments and records genealogies. [Competition](genesis/competition.py) assigns two inherited strategies within the same world.
- [CLI](genesis/__main__.py) records frames for the [offline replay](genesis/replay.html).
- [Shells](genesis/shells.py) controls access to patch centres. [Hard-shell experiments](genesis/hard_food.py) measure colony formation and performance against independent cells.
- [Hazards](genesis/hazards.py) calculates exposure from cell positions. [Shielding experiments](genesis/shielding.py) compare the effect of shadows and bonding.
- [Predators](genesis/predators.py) models pursuit, contact, feeding, reproduction and starvation. [Predation experiments](genesis/predation.py) compare prey survival and reproductive success. All three Phase 2F experiments use [the same founder labels and paired analysis](genesis/pressures.py).
- [Tests](tests/) cover simulation invariants, contacts, inheritance, paired controls and recording.
