import csv
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from genesis import hard_food
from genesis.__main__ import simulate as record
from genesis.colonies import REPRODUCTION_CONDITIONS, Trial
from genesis.shells import Shells
from genesis.world import Rules, World, feed


class ShellTests(unittest.TestCase):
    def setUp(self):
        self.s = Shells([0, 15], 4)
        self.food = np.zeros((4, 4))
        self.food[0, 0] = 5
        self.food[3, 3] = 5

    def visit(self, *ids):
        return feed(self.food, np.zeros((len(ids), 2)), self.s, np.asarray(ids, dtype=int))

    def test_solitary_cell_can_open_and_unrelated_visitor_can_feed(self):
        for i in range(5):
            np.testing.assert_array_equal(self.visit(10), [0])
            self.assertEqual(self.food[0, 0], 5)
            self.assertEqual(self.s.damage[0], 4 * (i + 1))
        np.testing.assert_array_equal(self.visit(10), [1])
        self.assertEqual(self.s.last_opened, {0: 1})
        self.assertEqual((self.s.openings, self.s.solo, self.s.crowded), (1, 1, 0))
        self.assertEqual(self.s.remaining[0], 12)
        np.testing.assert_array_equal(self.visit(99), [1])
        self.assertEqual(self.s.last_opened, {})
        self.assertEqual((self.s.harvest, self.s.intake, self.s.contacts), (2, 2, 6))
        for _ in range(10):
            self.visit()
        self.assertEqual(self.s.remaining[0], 1)
        np.testing.assert_array_equal(self.visit(10), [0])
        self.assertEqual((self.s.remaining[0], self.s.damage[0]), (0, 4))

    def test_shared_effort_equal_allocation_no_extra_energy(self):
        self.food[0, 0] = 1.25
        for _ in range(2):
            np.testing.assert_array_equal(self.visit(11, 76), [0, 0])
        np.testing.assert_array_equal(self.visit(76, 11), [.625, .625])
        self.assertEqual(self.food[0, 0], 0)
        self.assertEqual(self.s.last_opened, {0: 2})
        self.assertEqual((self.s.solo, self.s.crowded, self.s.harvest), (0, 1, 1.25))
        self.visit(11)
        self.assertEqual(self.s.remaining[0], 0)
        self.assertEqual(self.s.contacts, 6)

    def test_sequential_contributors_are_distinct_from_a_crowd(self):
        for cell in [8, 8, 8, 2, 2, 2]:
            self.visit(cell)
        self.assertEqual(self.s.last_opened, {0: 2})
        self.assertEqual((self.s.openings, self.s.solo, self.s.crowded), (1, 0, 0))

    def test_repair_and_dry_patch_clear_attempt(self):
        self.visit(1)
        self.visit()
        self.assertEqual(self.s.damage[0], 3)
        for _ in range(3):
            self.visit()
        self.assertEqual(self.s.damage[0], 0)
        self.visit(2)
        self.food[0, 0] = 0
        self.visit(3)
        self.assertEqual(self.s.damage[0], 0)
        self.food[0, 0] = 1
        for _ in range(6):
            self.visit(4)
        self.assertEqual(self.s.last_opened, {0: 1})
        self.assertEqual(self.s.solo, 1)

    def test_shells_do_not_interfere_with_each_other_or_ordinary_food(self):
        self.food[0, 1] = 1.5
        pos = np.array([[.4, .2], [1.1, .1], [3.1, 3.9], [1.5, .7], [3.9, 3.2]])
        ids = np.arange(5)
        np.testing.assert_array_equal(feed(self.food, pos, self.s, ids), [0, .75, 0, .75, 0])
        for _ in range(2):
            intake = feed(self.food, pos, self.s, ids)
        np.testing.assert_array_equal(intake, [0, 0, 1, 0, 1])
        self.assertEqual(self.s.last_opened, {1: 2})
        self.assertEqual((self.s.intake, self.s.harvest, self.food.sum()), (3.5, 2, 8))
        np.testing.assert_array_equal(self.s.damage, [12, 0])

    def test_renaming_and_permuting_cells_cannot_change_access(self):
        left = Shells([0, 15], 4)
        right = Shells([0, 15], 4)
        a = self.food.copy()
        b = a.copy()
        pos = np.array([[.1, .2], [.9, .5], [3.2, 3.1]])
        for _ in range(15):
            v = feed(a, pos, left, np.array([7, 14, 2]))
            w = feed(b, pos[::-1], right, np.array([31, 18, 1]))
            np.testing.assert_equal(v, w[::-1])
            np.testing.assert_equal(a, b)
            np.testing.assert_equal(left.remaining, right.remaining)
            self.assertEqual(left.stats(), right.stats())


class ShellExperimentTests(unittest.TestCase):
    def test_shells_alone_preserve_founders_food_signal_and_all_refill_budgets(self):
        for name in REPRODUCTION_CONDITIONS:
            baseline = Trial(11, name).world
            trial, _ = hard_food.start(11, name)
            w = trial.world
            self.assertEqual(w.rules, replace(baseline.rules, hard_shells=True))
            self.assertIsNone(baseline.shells)
            for field in ("food", "sources", "pos", "strength", "genome", "angle", "signal"):
                np.testing.assert_array_equal(getattr(baseline, field), getattr(w, field))
            self.assertEqual(len(set(w.shells.sites)), 16)
            self.assertEqual(w.rng.bit_generator.state, baseline.rng.bit_generator.state)
            for tick in (200, 201, 260, 261, 301, 401, 501, 601):
                old = baseline.food_cycle.refill(tick, baseline.food)
                new = w.food_cycle.refill(tick, w.food)
                np.testing.assert_array_equal(old, new)
                self.assertAlmostEqual(new.sum(), 16)
                np.testing.assert_array_equal(baseline.food, w.food)
            w.step()
            baseline.step()
            np.testing.assert_array_equal(w.signal, baseline.signal)

    def test_rare_and_neutral_arms_tag_the_same_six(self):
        for seed in (0, 42, 123):
            rare, group = hard_food.start(seed, hard_food.RARE)
            control, tagged = hard_food.start(seed, "independent")
            self.assertEqual(len(group), 6)
            np.testing.assert_array_equal(group, tagged)
            np.testing.assert_equal(control.world.strength[tagged], np.full(6, .8))
            np.testing.assert_equal(np.sort(group), np.flatnonzero(rare.world.strength))
            self.assertEqual(np.count_nonzero(control.world.strength), 30)
            np.testing.assert_equal(rare.world.pos, control.world.pos)
            self.assertEqual(rare.world.trait_rng.bit_generator.state,
                             control.world.trait_rng.bit_generator.state)
        row = dict(descendants=60, minority_descendants=6, adhesive_descendants=30)
        self.assertEqual(hard_food.family_gap(row, True), 0)
        self.assertEqual(hard_food.family_gap(row, False), 0)

    def test_replay_and_observation_do_not_change_results(self):
        rules = Rules(hard_shells=True, cycling_food=True, bond_tolerance=2.5)
        end, frames = record(3, rules, 300, True)
        row = hard_food.simulate((3, "adhesion", [200, 300]))[-1]
        for key in ("openings", "solo", "crowded", "harvest", "intake", "descendants", "births"):
            self.assertEqual(end[key], row[key])
        self.assertEqual(len(frames[0]["sites"]), 16)
        self.assertEqual(end["openings"], sum(sum(v[2] > 0 for v in f["shells"]) for f in frames))
        self.assertTrue(all(len(f["shells"]) == 16 for f in frames))
        json.dumps(frames, allow_nan=False)

    def test_paired_results_include_extinctions_and_match_open_controls(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "shell.csv"
            base = Path(d) / "base.csv"
            rows = []
            for seed in (0, 1):
                for name in hard_food.CONDITIONS:
                    n = int(name == "adhesion") * 2 + seed
                    rows.append(dict(seed=seed, condition=name, checkpoint=20000, population=n,
                                     descendants=n, openings=0, solo=0, crowded=0, harvest=0, intake=0,
                                     minority_descendants=0, adhesive_descendants=0,
                                     longest=0, successful=0))
            def write(p, data):
                with p.open("w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(data)
            write(path, reversed(rows))
            write(base, [dict(r, descendants=0) for r in rows if r["condition"] != hard_food.RARE])
            result = hard_food.report(path, base)[20000]
            self.assertEqual(result["conditions"]["independent"]["surviving"], 1)
            self.assertIsNone(result["conditions"]["independent"]["harvest_fraction"])
            pair = result["comparisons"]["adhesion_minus_independent"]
            self.assertEqual(pair["descendants"]["mean"], 2)
            self.assertEqual(pair["survival"]["mean"], .5)
            self.assertEqual(pair["change_in_gap"]["mean"], 2)
            write(path, rows[1:])
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                hard_food.report(path)
