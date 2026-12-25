# Project Genesis · From single cells to evolving intelligence

**What can evolve if we give artificial cells a world to live in, a way to learn and a way to reproduce?**

Genesis starts with single cells that can sense a chemical gradient. The long-term question is whether simple local interactions can give rise to bodies, senses, nervous systems and eventually intelligent behaviour.

**Our first milestone is a stable multicellular lineage.** When a cell divides, the two cells can go their separate ways. Under what conditions do cells that stay together leave more descendants?

[Run the simulation](README.md#run-the-first-experiment) · [Roadmap](#roadmap) · [First experiment](#first-experiment) · [Next experiment](#next-experiment)

## Design decisions

- **Start with cells.** A single cell is already a complete organism. Starting here lets us study how a larger body might arise through division, attachment and interactions among cells. We deferred the earlier design for an animal with a large set of predefined sensory inputs and actions.
- **Specify the laws of a 2D world.** The simulation defines motion, resource availability, energy costs, chemical diffusion, reproduction and death. As we add collisions, decomposition and light, those rules apply to every cell. Evolution can exploit a physical effect only once the world supports it.
- **Keep perception local.** Start with chemical sensing and internal energy. A cell gets no map, food coordinates, object labels or view of the replay. Later, its body and receptors will determine which signals reach it.
- **Combine reinforcement learning with neuroevolution.** Founders start with random weights. Individuals can learn during life. Mutation and differences in reproductive success change the distribution of inherited traits across generations.
- **Keep human knowledge outside the organisms.** We supply basic capabilities and constraints. We leave strategies, signal meanings and social conventions for the population to discover. An optional language model could analyse logs or suggest hypotheses to an observer. It has no role in choosing actions or teaching the cells.

## Roadmap

We will introduce capabilities in stages. Each stage asks whether evolution and learning put those capabilities to use.

| Stage | Capability | Question |
| --- | --- | --- |
| 1 · Single-cell survival | **Implemented.** Renewable food, chemical sensing, movement, energy use, learning, division, mutation and death. | Can cells forage using local information? How much does lifetime learning help? |
| 2 · Division and adhesion | **Next.** Let attachment strength vary and pass to descendants. Introduce physical interactions between cells. | Can connected families persist and reproduce more successfully than cells that separate? |
| 3 · Intercellular signalling | Let neighbouring cells send and receive local signals without assigning meanings to them. | Does one cell's signal change another's behaviour in a way that helps the group? |
| 4 · Specialisation | Let cells develop different sensitivities, conductivity, contractility, rigidity and energy storage. | Can division of labour emerge and recur in descendants? |
| 5 · Light and occlusion | Add light propagation, shadows, opacity and mutable receptor sensitivity and placement. | Can a lineage progress from detecting brightness to distinguishing direction or spatial patterns? |
| 6 · Deformable bodies | Let connected cells exert forces, contract and change the shape of a body. | Can coordinated changes in shape produce useful movement? |
| 7 · Neural evolution | Let inherited developmental rules vary connections among sensory, signalling and motor cells. | Can a distributed controller evolve into a more capable nervous system? |

### How a body could develop

Today the genome encodes a small controller. The longer-term design is for inherited rules to govern how cells divide, attach, differentiate and connect. A cell could respond to mechanical stress, signals from neighbours, energy and its own recent state by contracting, emitting a signal or requesting resources. A lineage could then develop cells that specialise in sensing, transmitting signals or producing movement. The exact genetic encoding remains open.

### How vision could evolve

Consider a world where food grows more readily in light. A mutation that makes a cell sensitive to brightness could help it find food. Two receptors on opposite sides of an opaque body could receive different light levels. That difference gives the controller information about direction. Receptor orientation, shielding and a cavity could eventually provide finer spatial information.

This is one possible experiment. The simulator would calculate how much light reaches each receptor. The organism would have to learn or inherit a useful response. We would never need to give it a command to grow an eye or an input that says where the food is.

## First experiment

The [Python and NumPy simulation](genesis/world.py) runs without a display. Positions are continuous in a wrapping 2D world. A 48 × 48 grid stores food and chemical signals. By default, 60 founders compete for 16 renewable food patches.

Each tick, food replenishes and its signal spreads and decays. Each cell samples the signal to its left and right and reads its energy. Its [four-unit recurrent controller](genesis/brain.py) chooses whether to turn left, continue straight or turn right. Cells move at a fixed speed, share food on the same tile and pay an energy cost. Cells die at zero energy or below. At 12 units a cell divides and splits its energy equally with its offspring.

Three processes can change behaviour at different timescales.

| Process | What changes | What a newborn receives |
| --- | --- | --- |
| Recurrent memory | Recent inputs and previous state affect the next decision. | Zeroed memory. |
| Lifetime learning | Net energy gain supplies the reward. A policy gradient uses a decaying trace of recent decisions to adjust output weights. | Zeroed weight adjustments and trace. |
| Evolution | Each division copies the parent's starting weights with mutation. Cells that reproduce more contribute more descendants. | A mutated starting controller and the parent's founder-family ID. |

The parent keeps its experience. A newborn can inherit a tendency to turn towards a stronger signal even though it has never encountered food itself.

### Compare runs with and without lifetime learning

After [installation](README.md#run-the-first-experiment), run the same starting world twice.

```sh
python -m genesis --seed 42 --ticks 500
python -m genesis --seed 42 --ticks 500 --no-learning
```

| Seed 42 at tick 500 | Living cells | Births | Deaths | Founder families left | Deepest living generation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Learning enabled | 74 | 97 | 83 | 7 | 7 |
| Learning disabled | 17 | 28 | 71 | 5 | 6 |

These are reference runs with Python 3.12.16 and NumPy 2.3.5. The switch disables lifetime weight updates only. Memory, mutation and selection remain active. A shared seed matches the starting conditions. As populations diverge, subsequent random draws can differ. Compare multiple paired seeds before drawing conclusions about learning.

The [offline replay](genesis/replay.html) shows food, energy, heading and ancestry. Cells can overlap, so a dense cluster of one colour may simply be relatives feeding in the same place. Food replenishes externally and dead cells disappear. Collisions, decomposition, physical bonds and cell-to-cell signals are still to come.

## Next experiment

**Test whether staying together pays.** Introduce heritable attachment strength at division. Compare otherwise matched worlds with attachment enabled and disabled. Keep the same learning settings in each pair and give no direct reward for forming a group.

### Proposed measurements

1. **Identify real connections.** Give individual cells stable identities and record parentage, when bonds form and when they break. Measure connected groups separately from cells sharing a food tile.
2. **Follow descendants.** Track bond lifetimes, group sizes and whether connected groups persist or form again across divisions. Check what happens when a group leaves a food patch.
3. **Test reproductive advantage.** Compare surviving descendants per founder, lineage persistence and extinction across paired seeds. Look for an advantage that repeats when attachment is possible. A single long-lived clump is weak evidence.

### Open decisions

- How does an attachment constrain movement, what does it cost and when does it break?
- What counts as a group reproducing? A cell dividing within a group increases its size, but the number of groups may stay the same.
- How long and across how many divisions must the pattern persist before we call a lineage stable?

## Longer-term questions

If organisms evolve richer senses, memory and communication, we can ask whether they learn to cooperate, compete, exchange resources or develop shared signals. Language, trade, social structures and technology are speculative possibilities. For now, even finding that solitary cells consistently outperform attached groups would tell us something useful about the world we built.
