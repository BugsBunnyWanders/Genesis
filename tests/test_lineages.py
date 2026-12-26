import csv
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from genesis.colonies import REPRODUCTION_CONDITIONS, Trial
from genesis.colony_replay import Recording
from genesis import competition
from genesis.lineages import Tracker
from genesis.reproduction import report, simulate


class GenealogyTests(unittest.TestCase):
    def test_identity_persists_across_growth_and_partial_loss(self):
        t = Tracker()
        t.update(2, [{3, 4}, {1, 2}])
        t.update(4, [{1, 2, 5, 6}, {3, 4}])
        t.update(7, [{5, 6}, {3, 4}], dead=[1, 2])
        self.assertEqual(t.owner, {5: 0, 6: 0, 3: 1, 4: 1})
        self.assertEqual(t.colonies[0].founders, (1, 2))
        self.assertEqual(t.colonies[0].sizes, [(2, 2), (4, 4), (7, 2)])
        t.update(9, [])
        row = t.summary(500)
        self.assertEqual(row["colony_ticks"], 14)
        self.assertEqual(row["longest_life"], 7)
        self.assertEqual((row["active"], row["splits"]), (0, 0))

    def test_a_lone_member_with_a_newborn_starts_a_new_root(self):
        t = Tracker()
        t.update(1, [{0, 1, 2}])
        t.update(2, [{0, 1}, {2, 3}])
        self.assertEqual(t.owner, {0: 0, 1: 0, 2: 1, 3: 1})
        t.update(3, [{1, 4}, {2, 5}])
        self.assertEqual(t.summary(20)["roots"], 4)
        self.assertEqual(t.summary(20)["splits"], 0)

    def test_merging_is_never_silently_misattributed(self):
        t = Tracker()
        t.update(1, [{0, 1}, {2, 3}])
        with self.assertRaisesRegex(ValueError, "Merging"):
            t.update(2, [{0, 1, 2, 3}])

    @staticmethod
    def split():
        t = Tracker()
        t.update(1, [{1, 2, 3, 4}])
        t.update(10, [{1, 2}, {3, 4}])
        t.update(12, [{1, 2, 5}, {3, 4}])
        return t

    def test_growth_follow_up_and_right_censoring(self):
        t = self.split()
        self.assertEqual(t.summary(109)["eligible"], 0)
        self.assertEqual(t.summary(110)["eligible"], 1)
        self.assertEqual(t.summary(110)["persistent"], 1)
        self.assertEqual(t.summary(110)["successful"], 0)
        t.update(110, [{1, 2, 5}, {3, 4, 6}])
        self.assertEqual(t.summary(110)["successful"], 1)
        self.assertEqual(t.summary(110)["successful_10"], 0)
        self.assertEqual(t.summary(110)["eligible_400"], 0)
        self.assertEqual(t.summary(110)["small_ticks"], 9)
        t.update(111, [])
        self.assertEqual(t.summary(500)["successful"], 1)
        self.assertEqual(t.summary(500)["successful_400"], 0)
        self.assertEqual(t.summary(500)["active_depth"], 0)

    def test_death_at_deadline_and_late_growth_fail(self):
        t = self.split()
        t.update(15, [{1, 2, 5}, {3, 4, 6}])
        t.update(110, [{3, 4, 6}], dead=[1, 2, 5])
        self.assertEqual(t.summary(500)["persistent"], 0)
        self.assertEqual(t.summary(500)["successful"], 0)
        self.assertEqual(t.summary(500)["successful_10"], 1)
        t = self.split()
        t.update(111, [{1, 2, 5}, {3, 4, 6}])
        self.assertEqual(t.summary(500)["successful"], 0)
        self.assertEqual(t.summary(500)["successful_400"], 1)

    def test_multifragment_split_counts_once_and_requires_two_viable_daughters(self):
        t = Tracker()
        t.update(1, [set(range(9))])
        t.update(2, [{0, 1}, {2, 3}, {4, 5}], dead=[6])
        t.update(3, [{0, 1, 9}, {2, 3}, {4, 5, 10}])
        self.assertEqual(t.colonies[0].daughters, [1, 2, 3])
        self.assertEqual(t.reproduction(102)["success"], {0: [1, 3]})
        self.assertEqual(t.summary(102)["without_death"], 0)
        self.assertEqual(t.summary(102)["large_success"], 1)
        self.assertEqual(t.summary(102)["large_ticks"], 1)
        self.assertEqual(t.summary(102)["successful"], 1)

    def test_repeated_splitting_and_branching_are_distinct(self):
        t = self.split()
        t.update(20, [{1, 2, 5, 6}, {3, 4, 7, 8}])
        t.update(120, [{1, 2}, {5, 6}, {3, 4}, {7, 8}])
        t.update(125, [{1, 2, 9}, {5, 6, 10}, {3, 4}, {7, 8}])
        row = t.summary(220)
        self.assertEqual((row["splits"], row["successful"], row["repeated"]), (3, 2, 1))
        self.assertEqual((row["longest"], row["branching"], row["complete"]), (2, 0, 1))
        self.assertEqual(row["span"], 210)
        self.assertEqual(row["active_depth"], 2)
        self.assertEqual(t.colonies[3].generation, 2)
        self.assertEqual(t.colonies[3].parent, 1)
        t.update(220, [{1, 2, 9}, {5, 6, 10}, {3, 4, 11}, {7, 8, 12}])
        row = t.summary(220)
        self.assertEqual((row["successful"], row["branching"], row["complete"]), (3, 1, 2))
        self.assertEqual(row["no_death_depth"], 2)
        self.assertEqual(t.summary(509)["followed"], 0)
        later = t.summary(510)
        self.assertEqual((later["followed"], later["repeated_by_400"], later["branching_by_400"]),
                         (1, 1, 1))
        self.assertEqual(later["followed_daughters"], 2)
        self.assertEqual(later["reproduced_by_400"], 2)
        clip = Recording(t).clip(510)
        self.assertEqual([event["parent"] for event in clip["events"]], [0, 1, 2])

    def test_one_rotation_distinguishes_daughter_outcomes(self):
        t = Tracker()
        t.update(1, [set(range(8))])
        t.update(10, [{0, 1}, {2, 3}, {4, 5}, {6, 7}])
        t.update(11, [{0, 1, 8, 9}, {2, 3, 10, 11}, {4, 5, 12}, {6, 7, 13}])
        t.update(410, [{0, 1}, {8, 9}, {2, 3}, {10, 11}, {6, 7, 13}])
        t.update(411, [{0, 1, 14}, {8, 9, 15}, {2, 3}, {10, 11}])
        self.assertEqual(t.summary(509)["followed_daughters"], 0)
        row = t.summary(510)
        self.assertEqual(row["followed_daughters"], 4)
        self.assertEqual(row["dissolved_by_400"], 1)
        self.assertEqual(row["failed_by_400"], 1)
        self.assertEqual(row["reproduced_by_400"], 1)
        self.assertEqual(row["repeated_by_400"], 1)
        self.assertEqual(row["branching_by_400"], 0)

    def test_death_free_streak_excludes_the_split_that_lost_a_cell(self):
        t = Tracker()
        t.update(1, [{1, 2, 3, 4, 5}])
        t.update(2, [{1, 2}, {3, 4}], dead=[5])
        t.update(3, [{1, 2, 6, 7}, {3, 4, 8}])
        t.update(103, [{1, 2}, {6, 7}])
        t.update(104, [{1, 2, 9}, {6, 7, 10}])
        row = t.summary(1000)
        self.assertEqual((row["longest"], row["no_death_depth"]), (2, 1))

    def test_a_failed_generation_breaks_the_chain(self):
        t = self.split()
        t.update(15, [{1, 2, 5, 6}, {3, 4}])
        t.update(130, [{1, 2}, {5, 6}])
        t.update(140, [{1, 2, 7}, {5, 6, 8}])
        self.assertEqual(t.summary(500)["longest"], 1)
        self.assertEqual(t.summary(500)["repeated"], 0)


class ReproductionTests(unittest.TestCase):
    def test_competitors_are_balanced_and_inherit_their_founders_rate(self):
        trial = Trial(34, "reserve_fixed")
        w = trial.world
        sharing = competition.assign(w, 34)
        for strength in (0., 0.8):
            self.assertEqual(sharing[w.founder_strength == strength].sum(), 15)
        trial.advance(500)
        np.testing.assert_array_equal(w.permeability, .1 * sharing[w.lineage])
        family = dict(zip(w.ids, w.lineage))
        for bond in w.bonds:
            self.assertEqual(family[bond.parent], family[bond.child])
        rows = competition.simulate(34, 500)
        self.assertEqual(sum(x["population"] for x in rows), len(w.ids))
        self.assertEqual(sum(x["descendants"] for x in rows), int((w.parent >= 0).sum()))

    def test_competition_counts_both_strategies_even_after_extinction(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "competition.csv"
            with path.open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["seed", "condition", "checkpoint", "population", "descendants",
                                 "successful", "repeated"])
                for seed, counts in enumerate([(0, 6), (4, 0), (2, 3), (0, 0)]):
                    for name, n in zip(competition.STRATEGIES, counts):
                        writer.writerow([seed, name, 20000, n, n, 0, 0])
            result = competition.report(path)[20000]
            for category in ("reserve_only", "adhesion_only", "both", "extinct"):
                self.assertEqual(result[category], 1)
            contrast = result["reserve_minus_adhesion"]["descendants"]
            self.assertEqual(contrast["mean"], .75)
            self.assertEqual((contrast["more"], contrast["fewer"], contrast["tied"]), (2, 1, 1))

    def test_replay_follows_a_real_chain_and_handles_a_world_without_bonds(self):
        tracker = GenealogyTests.split()
        tracker.update(20, [{1, 2, 5, 6}, {3, 4, 7}])
        tracker.update(130, [{1, 2}, {5, 6}])
        tracker.update(140, [{1, 2, 8}, {5, 6, 9}])
        clip = Recording(tracker).clip(300)
        self.assertEqual([e["parent"] for e in clip["events"]], [0, 1])
        self.assertEqual(clip["longest"], 2)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "control.html"
            simulate((0, "independent", [20]), replay=path)
            source = path.read_text(encoding="utf8")
            raw = source.split("const run = ", 1)[1]
            recording, _ = json.JSONDecoder().raw_decode(raw)
            self.assertEqual(recording["longest"], 0)
            self.assertEqual(recording["events"], [])
            self.assertEqual(len(recording["frames"]), 20)
            self.assertTrue(all(not f["links"] for f in recording["frames"]))

    def test_observation_does_not_change_any_treatment(self):
        for name in REPRODUCTION_CONDITIONS:
            baseline = Trial(34, name)
            observed = Trial(34, name)
            tracker = Tracker()
            self.assertEqual(observed.advance(300, tracker.observe), baseline.advance(300))
            for attr in ("ids", "genome", "pos", "energy", "learned", "permeability"):
                np.testing.assert_array_equal(getattr(observed.world, attr),
                                              getattr(baseline.world, attr))
            self.assertEqual(observed.world.bonds, baseline.world.bonds)
            if name == "independent":
                self.assertFalse(tracker.colonies)
            else:
                self.assertTrue(tracker.colonies)

    def test_history_and_matched_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "results.csv"
            history = Path(tmp) / "single.json"
            rows = []
            for name in REPRODUCTION_CONDITIONS:
                rows.extend(simulate((34, name, [100, 200]), history if name == "fixed" else None))
            data = json.loads(history.read_text())
            self.assertEqual(data["condition"], "fixed")
            fixed = next(row for row in rows if row["condition"] == "fixed" and row["checkpoint"] == 200)
            self.assertEqual(len(data["colonies"]), fixed["colonies"])
            self.assertGreater(len(data["colonies"]), 0)
            with path.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(reversed(rows))
            result = report(path)
            self.assertEqual(result[200]["conditions"]["independent"]["splits"], 0)
            self.assertIsNone(result[200]["conditions"]["independent"]["mean_observed_life"])
            self.assertEqual(result[200]["comparisons"]["fixed_minus_adhesion"]["descendants"]["n"], 1)
            with path.open("a", newline="") as stream:
                csv.DictWriter(stream, fieldnames=rows[0]).writerow(rows[0])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                report(path)
