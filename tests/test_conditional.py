import csv
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis.colonies import (CONDITIONAL, SHARING_CONDITIONS, report, simulate)
from genesis.physics import Bond
from genesis.world import Rules, World


class SharingLimitsTests(unittest.TestCase):
    @staticmethod
    def population(energy, links, rate=0.1):
        w = World(1, Rules(founders=len(energy), sharing_rate=rate, conditional_sharing=True))
        w.energy[:] = energy
        w.bonds = [Bond(i, j, 0, 1.0) for i, j in links]
        return w

    def test_only_actual_donor_limits_apply_in_either_direction(self):
        for link in ((0, 1), (1, 0)):
            w = self.population([3., 10.], [link])
            w.sharing_limits[0] = [1., 0.]  # Receiver never gives.
            w.sharing_limits[1] = [0., 0.25]  # Only aid neighbours below 3.
            w._share()
            np.testing.assert_array_equal(w.energy, [3., 10.])
            self.assertEqual((w.offers, w.blocked, w.reduced), (1, 1, 0))
            self.assertEqual(w.last_limit["reason"], "recipient")
            self.assertEqual(w.last_limit["donor"], 1)
            w.energy[0] = 2.
            w._share()
            np.testing.assert_allclose(w.energy, [2.8, 9.2])
            self.assertEqual((w.offers, w.blocked, w.reduced), (2, 1, 0))

    def test_reserve_caps_total_at_a_hub_and_preserves_proportions(self):
        for links in ([(0, 1), (2, 0)], [(0, 2), (1, 0)]):
            w = self.population([10., 2., 6.], links, rate=0.5)
            w.sharing_limits[0] = [0.75, 1.]
            w._share()
            # Proposals of 2 and 1 share the one unit above the reserve.
            np.testing.assert_allclose(w.energy, [9., 2 + 2/3, 6 + 1/3])
            self.assertAlmostEqual(w.energy.sum(), 18.)
            self.assertEqual((w.offers, w.blocked, w.reduced), (2, 0, 2))
            self.assertEqual(w.last_limit["reason"], "reserve")
            self.assertEqual(w.last_limit["recipient"], 1)
            self.assertAlmostEqual(w.offered_energy, 3.)
            self.assertAlmostEqual(w.transferred, 1.)

    def test_recipient_cutoff_applies_before_reserving_surplus(self):
        w = self.population([10., 2., 6.], [(1, 0), (0, 2)], rate=0.5)
        w.sharing_limits[0] = [0.75, 0.5]
        w._share()
        np.testing.assert_array_equal(w.energy, [9., 3., 6.])
        self.assertEqual((w.offers, w.blocked, w.reduced), (2, 1, 1))

    def test_received_energy_cannot_be_relayed_in_same_tick(self):
        w = self.population([12., 4., -0.1], [(0, 1), (1, 2)], rate=0.5)
        w.sharing_limits[1, 0] = 0.5
        w._share()
        np.testing.assert_allclose(w.energy, [10., 6., -0.1])
        self.assertEqual(w.rescues, 0)
        self.assertEqual(w.blocked, 1)

    def test_closed_and_open_limits_and_rescues(self):
        w = self.population([6., -0.3], [(0, 1)])
        w.sharing_limits[0, 1] = 0.
        w._share()
        np.testing.assert_array_equal(w.energy, [6., -0.3])
        w.sharing_limits[0, 1] = 1.
        w._share()
        np.testing.assert_allclose(w.energy, [5.4, 0.3])
        self.assertEqual(w.rescued_ids, [1])
        self.assertAlmostEqual(w.energy.sum(), 5.7)

    def test_equal_reserves_and_zero_permeability_are_not_counted_as_refusals(self):
        w = self.population([5., 5., 2.], [(0, 1), (0, 2)])
        w.permeability[2] = 0.
        w.sharing_limits[:] = [1., 0.]
        w._share()
        self.assertEqual((w.offers, w.blocked, w.reduced), (0, 0, 0))

    def test_child_inherits_limits_from_correct_parent_after_death(self):
        w = World(5, Rules(founders=3, sharing_rate=0.1, conditional_sharing=True,
                           sharing_limit_sd=0.0))
        w.sharing_limits[:] = [[0.9, 0.1], [0.4, 0.3], [0.2, 0.8]]
        w.energy[:] = [0., 14., 16.]
        w._renew()
        self.assertEqual(w.ids.tolist(), [1, 2, 3, 4])
        np.testing.assert_array_equal(w.sharing_limits, [[0.4, 0.3], [0.2, 0.8]] * 2)
        w.energy[:] = 0.
        w._renew()
        self.assertEqual(w.sharing_limits.shape, (0, 2))
        self.assertIsNone(w.sharing_stats()["mean_ceiling"])

    def test_mutation_is_bounded_and_only_affects_children(self):
        w = World(42, CONDITIONAL["conditional_mutable"])
        original = w.sharing_limits.copy()
        w.energy[:] = 14.
        w._renew()
        np.testing.assert_array_equal(w.sharing_limits[:60], original)
        children = w.sharing_limits[60:]
        self.assertTrue(np.all((children >= 0) & (children <= 1)))
        self.assertTrue(np.any(children[:, 0] > 0))
        self.assertTrue(np.any(children[:, 1] < 1))

    def test_unmutated_limits_reproduce_passive_controls(self):
        for name, control in [("conditional_fixed", "fixed"), ("conditional_mutable", "evolving")]:
            rules = CONDITIONAL[name]
            self.assertEqual(replace(rules, conditional_sharing=False), SHARING_CONDITIONS[control])
            w = World(42, replace(rules, sharing_limit_sd=0))
            passive = World(42, SHARING_CONDITIONS[control])
            for _ in range(500):
                w.step()
                passive.step()
            self.assertGreater(w.offers, 0)
            self.assertEqual((w.blocked, w.reduced), (0, 0))
            self.assertEqual(w.stats(), passive.stats())
            for attr in ("ids", "genome", "permeability", "energy", "pos", "learned"):
                np.testing.assert_array_equal(getattr(w, attr), getattr(passive, attr))

    def test_invalid_conditions(self):
        with self.assertRaises(ValueError):
            Rules(conditional_sharing=True)
        with self.assertRaises(ValueError):
            Rules(adhesion=False, sharing_rate=0.1, conditional_sharing=True)
        for sd in (-1., np.inf, np.nan):
            with self.assertRaises(ValueError):
                Rules(sharing_rate=0.1, conditional_sharing=True, sharing_limit_sd=sd)


class ConditionalComparisonTests(unittest.TestCase):
    def test_analysis_matches_by_condition_seed_and_tick(self):
        def save(path, rows):
            with path.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(reversed(rows))

        with tempfile.TemporaryDirectory() as temp:
            trials, controls = Path(temp) / "trials.csv", Path(temp) / "controls.csv"
            save(trials, [simulate((2, name, [10]))[0] for name in CONDITIONAL])
            save(controls, [simulate((1, name, [10]))[0] for name in SHARING_CONDITIONS])
            with self.assertRaisesRegex(ValueError, "Missing controls"):
                report(trials, controls=controls)
            save(controls, [simulate((2, name, [10]))[0] for name in SHARING_CONDITIONS])
            result = report(trials, controls=controls)[10]
            self.assertEqual(len(result["conditions"]), 5)
            self.assertEqual(result["comparisons"]["conditional_fixed_minus_fixed"]["mean"], 0)
            self.assertIsNone(result["conditions"]["conditional_fixed"]["withheld_fraction"])

    def test_cli_compares_against_matching_passive_rule(self):
        for option, rate in [([], 0.10), (["--evolve-permeability", "0.2"], 0.20)]:
            with tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "replay.html"
                out = subprocess.check_output([sys.executable, "-m", "genesis", "--seed", "42",
                    "--ticks", "20", "--conditional-sharing", "--compare", "--replay", str(path),
                    *option])
                results = json.loads(out)
                self.assertEqual(set(results), {"passive", "conditional"})
                self.assertNotIn("blocked", results["passive"])
                self.assertIn("blocked", results["conditional"])
                data, _ = json.JSONDecoder().raw_decode(path.read_text().split("const run = ", 1)[1])
                self.assertTrue(data["conditional"])
                self.assertEqual(data["evolving"], bool(option))
                for arm in ("control", "frames"):
                    self.assertAlmostEqual(data[arm][0]["mean_permeability"], rate)
                self.assertEqual(data["control"][0]["cells"], data["frames"][0]["cells"])
                self.assertIsNone(data["frames"][0]["limit"])
