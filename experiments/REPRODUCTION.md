# Can colonies reproduce and sustain a family tree?

**Colonies reproduced on their own, sometimes for three successive generations. We found no evidence of sustained replacement over many generations.** Of 2,682 qualifying daughters followed for a full food cycle after birth, 34 reproduced successfully within that cycle. Another 1,223 were still together and could reproduce later.

[Project plan](../PLAN.md#adhesion-experiment) · [Matched worlds](reproduction.csv) · [Mixed worlds](competition.csv) · [Replay instructions](../README.md#follow-a-colony-through-generations)

## How far did the family trees grow?

We ran 128 seeds under each of five rules for up to 20,000 ticks. To qualify, a split had to leave at least two bonded groups that each grew beyond their starting size and remained distinct through the next 100 ticks. Each subsequent generation had to meet the same test on the same branch. No code told colonies to divide.

- In **333 of 512** worlds where cells could bond, at least one colony reproduced. Those worlds represented 119 distinct seeds.
- In **53 worlds** across 38 seeds, a qualifying daughter reproduced again. In **five worlds** across five seeds a granddaughter also reproduced. No branch reached a fourth successful split.
- **One world** had two sisters that both reproduced. The longest complete tree therefore spanned two generations on both sides.
- **Two worlds** still contained a qualifying second-generation group at the final census. Both used passive 10% sharing.

![Counts of worlds with successive generations at three observation windows](reproduction.svg)

Each row covers 128 worlds. Survived means any living cell at tick 20,000. The 1+, 2+ and 3+ columns count worlds reaching at least that many consecutive generations at any point. Both repeat counts worlds with at least two reproductive sisters. Active 2+ counts worlds with a confirmed chain of at least two generations still represented by a connected colony at the end.

| Rule | Survived | Mean descendants | 1+ | 2+ | 3+ | Both repeat | Active 2+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent cells | 112 | 109.33 | 0 | 0 | 0 | 0 | 0 |
| Adhesion alone | 100 | 99.06 | 89 | 14 | 3 | 0 | 0 |
| Passive 10% | 95 | 90.35 | 80 | 19 | 0 | 0 | 2 |
| 10% with evolving reserve | 102 | 98.55 | 84 | 8 | 0 | 0 | 0 |
| Mutable rate and both limits | 97 | 92.68 | 80 | 12 | 2 | 1 | 0 |

The worlds with three successive splits used adhesion alone (seeds 10, 85 and 98) or a mutable rate with both limits (36 and 126). In seed 64, colony #709 remained together from tick 14,903 through 20,000. It started with six members and ended with nine. In seed 86 the second split occurred at tick 19,857, only 143 ticks before the end. These observations show why a final count alone gives an incomplete picture.

## Where did the family trees stop?

We tracked **341,125 colony identities**. There were 41,487 raw splits, including 257 too late for the 100-tick test. Of the 41,230 eligible splits, 26,274 kept at least two pieces together through the deadline. In 24,919 of those, fewer than two pieces grew beyond their starting sizes. That left **1,355 successful splits**, or 3.29% of eligible attempts.

| Rule | Colonies | Splits | Eligible | Two persisted | Successful | No loss | Peak size |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Adhesion alone | 99,747 | 12,851 | 12,778 | 6,136 | 478 | 229 | 31 |
| Passive 10% | 76,862 | 8,806 | 8,744 | 6,557 | 270 | 270 | 32 |
| 10% with evolving reserve | 84,822 | 10,037 | 9,976 | 7,117 | 278 | 274 | 32 |
| Mutable rate and both limits | 79,694 | 9,793 | 9,732 | 6,464 | 329 | 302 | 35 |

No loss counts successful splits with no death among parent members on the split tick. There were 1,075 such events. Even when we required every step in the chain to meet this condition, 45 worlds reached two generations. Seeds 36 and 126 still reached three. The largest group had 35 cells. The longest observed lifetime of a single connected colony was 19,383 ticks. A long life can occur without a long family tree.

### What happened to the daughters over one food cycle?

We gave each qualifying daughter 400 ticks from birth to reproduce, then allowed 100 more ticks to confirm the grandchildren. That leaves 1,338 successful parents with the same follow-up time. Each daughter falls in exactly one column. A failed split produced multiple bonded groups but fewer than two passed the test. Dissolution means no bonded piece of that colony remained. Individual cells could survive either outcome.

| Rule | Parents | Daughters | Still together | Dissolved | Failed split | Reproduced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Adhesion alone | 474 | 954 | 381 | 345 | 216 | 12 |
| Passive 10% | 264 | 528 | 266 | 147 | 104 | 11 |
| 10% with evolving reserve | 276 | 552 | 288 | 140 | 120 | 4 |
| Mutable rate and both limits | 324 | 648 | 288 | 185 | 168 | 7 |

Of 2,682 daughters, 45.6% stayed together, 30.5% dissolved, 22.7% split unsuccessfully and **1.27% reproduced** in the first 400 ticks. In that window 34 parents produced one reproductive daughter and none produced two. Over the entire available follow-up, 70 of 1,355 successful parents had a daughter reproduce again, including the branching family in seed 36. Some daughters reproduced later than one cycle, so the 400-tick result is a time-limited measure.

### Does the definition change the answer?

| Follow-up | Eligible splits | Successful splits | Worlds with 1+ | 2+ | 3+ | Both repeat | Active 2+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 ticks | 41,462 | 51 | 45 | 1 | 0 | 0 | 0 |
| 100 ticks | 41,230 | 1,355 | 333 | 53 | 5 | 1 | 2 |
| 400 ticks | 40,419 | 1,399 | 347 | 48 | 5 | 2 | 7 |

A ten-tick deadline leaves very little time for two fragments to grow. With 400 ticks, repeated reproduction remains uncommon and the longest chain still reaches three. Larger groups recorded 0.448 successful splits per 10,000 eligible colony ticks at eight or more cells, compared with 0.268 at four to seven cells. Size is measured just before the possible split. Colonies grow under different conditions, so these rates cannot isolate an effect of size.

## Did sharing help?

Adhesion alone produced the most qualifying splits. Passive sharing had the most worlds with a repeat. The paired intervals for **repeat frequency** include zero for all three sharing rules. We cannot conclude that sharing reliably helped colonies reproduce across generations. Independent cells averaged the most living descendants and the lower end of their interval against adhesion was exactly zero.

Differences are per seed at tick 20,000 with paired 95% bootstrap intervals in brackets. The last column compares the share of worlds that ever reached a second generation.

| Rule minus adhesion alone | Living descendants | Successful splits per world | Worlds with repeats, percentage points |
| --- | ---: | ---: | ---: |
| Independent cells | +10.27 [0.00, +20.59] | — | — |
| Passive 10% | −8.71 [−20.45, +2.79] | −1.62 [−2.47, −0.86] | +3.91 [−3.91, +11.72] |
| 10% with evolving reserve | −0.52 [−12.06, +10.73] | −1.56 [−2.39, −0.82] | −4.69 [−10.94, +1.56] |
| Mutable rate and both limits | −6.38 [−18.45, +5.33] | −1.16 [−1.98, −0.41] | −1.56 [−7.81, +4.69] |

### What if both strategies compete for the same food?

In an additional 128 worlds, each strategy started with 30 founders. The [reserve rule](LIMITS.md) left more living descendants in 50 seeds, fewer in 49 and the same number in 29. The mean difference was **−2.18 descendants** with a 95% interval of **[−19.94, +16.04]**. We found no clear competitive advantage. This comparison tests starting at equal frequency. A rare strategy invading an established population could behave differently.

| Strategy | Worlds surviving | Mean living descendants | Successful splits | Parents with a reproductive daughter | Longest chain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Adhesion alone | 56 | 49.23 | 238 | 15 | 2 |
| 10% with evolving reserve | 54 | 47.05 | 139 | 8 | 2 |

At the final census only adhesion remained in 45 worlds, only the reserve strategy in 43, both in 11 and neither in 29. Per mixed world the reserve families averaged 0.77 fewer successful splits [−1.59, 0.00] and 0.055 fewer parents with a reproductive daughter [−0.188, +0.055]. The strategies share one world in this test, so each strategy's survival count and descendant mean refer to its own half of the founding population.

## Two family trees worth replaying

**Seed 36, mutable rate and both limits.** Colony #88 had 17 cells just before tick 2,347. It split into two groups of 5 and 12. Within 100 ticks the first reached 9 cells and the second reached 13. Both went on to reproduce. One granddaughter, #97, reproduced as well. No member of the splitting parent died on any of these four split ticks.

```mermaid
flowchart TD
  p["Colony 88 · 17 cells"] -->|2,347| a["89 · 5 cells"]
  p -->|2,347| b["90 · 12 cells"]
  a -->|2,660| c["97 · 9 cells"]
  a -->|2,660| d["98 · 4 cells"]
  b -->|3,409| e["125 · 7 cells"]
  b -->|3,409| f["126 · 5 cells"]
  c -->|3,163| g["116 · 8 cells"]
  c -->|3,163| h["117 · 2 cells"]
```

Edge labels give the split tick. Daughter sizes are measured at birth. The tree has four successful splits, three in succession on its longest branch. Two generations are complete on both sides. By tick 3,823 all nine identities shown had ended. A cell from one of those colonies could still be alive or form another group.

**Seed 10, adhesion alone.** Colonies #391, #438 and #466 split at ticks 7,191, 7,768 and 8,427. Every split produced two growing groups. Here a parent member died on each split tick. Repeated fragmentation can occur without energy exchange. The timing alone cannot tell us which break a death caused.

The examples illustrate what the tracker calls reproduction. We selected them after looking at the runs. They do not measure how typical this behaviour is.

## How the experiment works

We reran seeds 0–127 in five separate worlds per seed, then ran one additional mixed world per seed. Each world starts with 60 cells and the original 16 food patches. Starting at tick 201, four patches go dry for 60 ticks in each 100-tick slot, rotating over 400 ticks. Total scheduled input stays constant. All cells collide. Where enabled, bonds use the [higher extension limit](STRONG-BONDS.md) of 2.5×. We stop at tick 20,000 or extinction. We added no forced fission, group controller or reward for staying together.

### 2E-A · Keep a colony identity

[The tracker](../genesis/lineages.py) observes the bond graph at the end of each tick. A connected pair or larger group gets an ID. Earlier experiments used four cells for a large-group diagnostic. Here a **parent** needs at least four cells to split into two bonded pieces. A colony keeps its ID through growth and partial losses when exactly one piece still contains a bond from that colony. With no surviving piece, that identity ends. A single cell attaching to its newborn starts a fresh root, even on the tick when it separated from another group.

Only a parent and a newborn can make a new bond in this model. Consequently two old members together imply a surviving old bond. A change to allow fusion would require another ancestry rule. Cell families follow the original founder independently of colony identity.

### 2E-B · Distinguish breakage from reproduction

Two or more surviving bonded pieces retire the parent and start daughter IDs. One parent contributes one split regardless of fragment count. A split at tick *t* is eligible if the census reaches *t* + 100. For success, at least two daughters must each exceed their own initial cell count at least once by that deadline and remain a distinct connected group through the deadline. A daughter that splits sooner does not qualify. A failed generation breaks the chain.

The longest chain counts successive qualifying splits on a single path. Complete depth requires at least two branches to reach every level. An active chain ends with a qualifying daughter that still has its ID at the census. Later breakage, including a split awaiting confirmation, can remove that chain from the active count. For a separate check we exclude transitions where any member of the parent died on the split tick.

The 10- and 400-tick versions change **both** the growth deadline and the persistence requirement. Longer follow-up gives slow growers more time and rules out some fast splits. The 400-tick version differs from following a 100-tick success for another generation.

### 2E-C · Compare worlds and families

The [matched archive](reproduction.csv) has 8,320 rows. Thirteen checkpoints follow each of 640 worlds. Use `checkpoint` for the census and `tick` for the last simulated step. Cumulative counts include earlier events, so use only one checkpoint when totalling. Mean living descendants exclude the original 60 founders and include zeros after extinction. The four rules that allow bonding share 128 seeds. Their pooled counts describe 512 worlds, with four related observations per seed.

In [direct competition](competition.csv), half of each initial adhesion class receives the reserve rule at random using a separate random stream. Each strategy starts with 15 strongly adhesive and 15 nonadhesive founders. Descendants inherit either zero or 10% permeability. The donor reserve can evolve. All 60 families compete for the same food. Bonds stay within families. There are two final rows for each of 128 mixed worlds.

Intervals use 10,000 bootstrap resamples of the 128 paired differences, with random seed 2026. Checkpoints, colonies and sister groups within a world are dependent. The intervals are exploratory and do not adjust for multiple comparisons.

## Reproduce the results

Run these commands from the repository root after [installation](../README.md#run-the-first-experiment). The first two read the archived results. The next two regenerate the worlds in `runs/`.

```sh
python -m genesis.reproduction --summarize experiments/reproduction.csv
python -m genesis.competition --summarize experiments/competition.csv
python -m genesis.reproduction --seeds 128 --workers 4 --csv runs/reproduction.csv
python -m genesis.competition --seeds 128 --workers 4 --csv runs/competition.csv
```

To see the split events or inspect individual colony records, use the [replay controls](../README.md#follow-a-colony-through-generations) or save a genealogy.

```sh
python -m genesis.reproduction --seed 36 --condition conditional_mutable --replay runs/branches.html
python -m genesis.reproduction --seed 10 --condition adhesion --replay runs/ancestry.html
python -m genesis.reproduction --seed 36 --condition conditional_mutable --history runs/branches.json
```

The JSON records each colony's starting members, size changes, parent, daughters and first absent tick. A missing end tick means observation ended while the colony was still connected. `generation` counts raw splits from a root. `depth` follows consecutive confirmed splits. The history includes failed branches as well as the ones highlighted in the replay.

We used Python 3.12.16 and NumPy 2.3.5. The batch run used a local compiled implementation of motion, collision resolution and diffusion. The commands above use the repository's NumPy implementation. On seed 42 we verified the full bond change history and census against NumPy in all five conditions, plus the mixed-world endpoint. All 6,656 earlier census records for the four bonding treatments matched their archived fields exactly. A second reconstruction following surviving bonds independently agreed with the colony counts and reproduction chains in all 640 worlds.
