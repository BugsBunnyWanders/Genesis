import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis.permeability import environment_contrast, phase_counts, report, run_seed, window_stats
from genesis.world import FoodCycle, Rules, World, diffuse


def cycle_at(sites):
    centres = np.zeros((12, 12))
    centres.flat[sites] = 1
    return FoodCycle(np.array(sites), diffuse(centres, 0.18, 0))


class FoodTests(unittest.TestCase):
    def test_group_boundaries_and_repeat(self):
        self.assertIsNone(FoodCycle.dry_group(200))
        for group in range(4):
            start = 201 + 100 * group
            self.assertEqual(FoodCycle.dry_group(start), group)
            self.assertEqual(FoodCycle.dry_group(start + 59), group)
            self.assertIsNone(FoodCycle.dry_group(start + 60))
            self.assertIsNone(FoodCycle.dry_group(start + 99))
        self.assertEqual(FoodCycle.dry_group(601), 0)
        with self.assertRaisesRegex(ValueError, "four"):
            Rules(food_sites=3, cycling_food=True)

    def test_depletion_wraparound_and_gradual_refill(self):
        cycle = cycle_at([0, 42, 78, 105])
        food = cycle.normal * 8
        for t in range(201, 261):
            source = cycle.refill(t, food)
            self.assertAlmostEqual(source.sum(), 4)
            food = np.minimum(food + 0.54 * source, 5)
            for tile in (0, 1, 11, 12, 132):
                self.assertEqual(food.flat[tile], 0)
            self.assertGreater(food.flat[42], 0)
        source = cycle.refill(261, food)
        self.assertEqual(food[0, 0], 0)
        self.assertAlmostEqual(source[0, 0], 0.28)
        food += 0.54 * source
        self.assertAlmostEqual(food[0, 0], 0.54 * 0.28)

    def test_shared_tiles_lose_only_the_inactive_share_once(self):
        cycle = cycle_at([0, 2, 78, 105])
        food = cycle.normal * 8
        self.assertAlmostEqual(food[0, 1], 2 * 0.18 * 8)
        source = cycle.refill(201, food)
        self.assertAlmostEqual(food[0, 1], 0.18 * 8)
        self.assertAlmostEqual(source[0, 1], 0.18 * 4 / 3)
        cycle.refill(202, food)
        self.assertAlmostEqual(food[0, 1], 0.18 * 8)

    def test_schedule_is_matched_and_does_not_perturb_warmup(self):
        steady = World(19, Rules(sharing_rate=0.10))
        fixed = World(19, Rules(sharing_rate=0.10, cycling_food=True))
        mutable = World(19, Rules(sharing_rate=0.10, cycling_food=True, evolve_permeability=True))
        self.assertIsNone(steady.food_cycle)
        np.testing.assert_array_equal(fixed.food_cycle.groups, mutable.food_cycle.groups)
        for a, b in zip(fixed.food_cycle.refills, mutable.food_cycle.refills):
            np.testing.assert_array_equal(a, b)
            self.assertAlmostEqual(a.sum(), 16)
        for _ in range(200):
            steady.step()
            fixed.step()
        for key in ("pos", "food", "energy", "signal", "genome", "ids"):
            np.testing.assert_array_equal(getattr(fixed, key), getattr(steady, key))
        self.assertEqual(fixed.rng.bit_generator.state, steady.rng.bit_generator.state)
        steady.step()
        fixed.step()
        self.assertFalse(np.array_equal(fixed.food, steady.food))

    def test_cycle_in_both_replay_panels(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cycle.html"
            result = subprocess.check_output(
                [sys.executable, "-m", "genesis", "--seed", "42", "--ticks", "261",
                 "--cycling-food", "--evolve-permeability", "--compare", "--replay", str(path)],
                text=True)
            run, _ = json.JSONDecoder().raw_decode(path.read_text().split("const run = ", 1)[1])
            self.assertEqual(run["cycle"]["patches"], 16)
            a, b = run["control"], run["frames"]
            self.assertEqual([x["dry_sites"] for x in a], [x["dry_sites"] for x in b])
            self.assertEqual([len(a[t]["dry_sites"]) for t in [200, 201, 260, 261]], [0, 4, 4, 0])
            self.assertEqual(json.loads(result)["fixed"]["descendants"], a[-1]["descendants"])


class AnalysisTests(unittest.TestCase):
    def test_phase_denominators_and_extinction(self):
        self.assertEqual(phase_counts(200), (0, 0))
        self.assertEqual(phase_counts(260), (60, 0))
        self.assertEqual(phase_counts(275), (60, 15))
        self.assertEqual(phase_counts(601), (241, 160))

        def pair(a, b):
            return {(i, 0.1): dict(dry_descendant_ticks=d, recovery_descendant_ticks=r)
                    for i, (d, r) in enumerate([a, b])}

        before = {1: pair((0, 0), (0, 0)), 2: pair((0, 0), (0, 0))}
        # The second mutable population was already extinct at the start.
        after = {2: pair((60, 40), (0, 0)), 1: pair((60, 40), (180, 40))}
        window = window_stats(before, after, 200, 300)
        self.assertEqual(window["dry"]["difference"]["mean"], 0.5)
        self.assertEqual(window["recovery"]["difference"]["mean"], -0.5)
        self.assertAlmostEqual(window["overall"]["difference"]["mean"], 0.1)
        with self.assertRaisesRegex(ValueError, "Different seeds"):
            window_stats(before, {1: after[1]}, 200, 300)

    def test_difference_in_effects_pairs_the_same_seed_in_both_environments(self):
        def pair(fixed, mutable):
            return {(0, 0.1): dict(descendants=fixed), (1, 0.1): dict(descendants=mutable)}

        steady = {1: pair(10, 11), 2: pair(15, 13), 3: pair(10, 0)}
        cycling = {2: pair(8, 11), 1: pair(10, 8)}
        self.assertEqual(environment_contrast(cycling, steady)["mean"], 1)
        with self.assertRaisesRegex(ValueError, "Missing matched seed"):
            environment_contrast(steady, cycling)

    def test_cycling_report_requires_both_arms_and_excludes_high_start(self):
        rows = run_seed((0, [200, 201]), cycling_food=True)
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["dry_descendant_ticks"], 0)
        self.assertEqual(rows[1]["dry_descendant_ticks"], rows[1]["descendants"])
        self.assertEqual(rows[1]["recovery_descendant_ticks"], 0)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cycle.csv"
            with path.open("w", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows[:-1])
                out.flush()
                with self.assertRaisesRegex(ValueError, "Incomplete"):
                    report(path)
                writer.writerow(rows[-1])
            summary = report(path)
            self.assertNotIn("high_start", summary[201])
            self.assertEqual(summary[201]["mutable_minus_fixed"]["descendants"]["n"], 1)
            with self.assertRaisesRegex(ValueError, "steady food"):
                report(path, path)
