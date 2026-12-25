import csv
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis.colonies import (CONDITIONAL, SHARING_CONDITIONS, SINGLE_LIMITS, report, simulate)
from genesis.world import Rules, World


class SingleLimitTests(unittest.TestCase):
    def test_single_limit_requires_conditional_sharing(self):
        with self.assertRaises(ValueError):
            Rules(sharing_rate=0.1, evolving_limit="reserve")
        with self.assertRaises(ValueError):
            Rules(sharing_rate=0.1, conditional_sharing=True, evolving_limit="other")

    def test_each_active_trait_matches_the_joint_mutations_for_the_same_births(self):
        for rate in ("fixed", "mutable"):
            joint = World(42, CONDITIONAL[f"conditional_{rate}"])
            reserve = World(42, SINGLE_LIMITS[f"reserve_{rate}"])
            threshold = World(42, SINGLE_LIMITS[f"threshold_{rate}"])
            # Force matching births across generations without selection.
            for generation in range(2):
                for w in (joint, reserve, threshold):
                    w.energy[:] = 14.
                    w._renew()
                    self.assertEqual(w.depth.max(), generation + 1)
                for w, active, inactive, neutral in ((reserve, 0, 1, 1.), (threshold, 1, 0, 0.)):
                    np.testing.assert_array_equal(w.sharing_limits[:, inactive], neutral)
                    np.testing.assert_array_equal(w.sharing_limits[:, active], joint.sharing_limits[:, active])
                    self.assertGreater(np.ptp(w.sharing_limits[:, active]), 0)
                    np.testing.assert_array_equal(w.permeability, joint.permeability)
                    np.testing.assert_array_equal(w.genome, joint.genome)

    def test_disabling_limit_mutation_recovers_passive_sharing(self):
        for name, rules in SINGLE_LIMITS.items():
            control = SHARING_CONDITIONS["evolving" if name.endswith("mutable") else "fixed"]
            passive = World(34, control)
            limited = World(34, replace(rules, sharing_limit_sd=0.))
            for _ in range(300):
                passive.step()
                limited.step()
            self.assertGreater(limited.offers, 0)
            self.assertEqual((limited.blocked, limited.reduced), (0, 0))
            self.assertEqual(limited.stats(), passive.stats())
            np.testing.assert_array_equal(limited.energy, passive.energy)

    def test_only_the_selected_limit_can_restrict_a_transfer(self):
        reserve = World(34, SINGLE_LIMITS["reserve_fixed"])
        threshold = World(34, SINGLE_LIMITS["threshold_fixed"])
        reasons = set()
        for _ in range(450):
            for w, reason in ((reserve, "reserve"), (threshold, "recipient")):
                w.step()
                if w.last_limit:
                    self.assertEqual(w.last_limit["reason"], reason)
                    reasons.add(reason)
        self.assertEqual(reasons, {"reserve", "recipient"})
        self.assertGreater(reserve.reduced, 0)
        self.assertEqual(threshold.reduced, 0)


class LimitComparisonTests(unittest.TestCase):
    def test_reject_overwriting_either_control_before_running(self):
        with tempfile.TemporaryDirectory() as temp:
            paths = [Path(temp) / name for name in ("passive.csv", "both.csv")]
            for path, arms in zip(paths, (SHARING_CONDITIONS, CONDITIONAL)):
                rows = [simulate((0, arm, [10]))[0] for arm in arms]
                with path.open("w", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(rows)
            for path in paths:
                original = path.read_bytes()
                result = subprocess.run([sys.executable, "-m", "genesis.colonies",
                                         "--separate-limits", *paths, "--seeds", "1",
                                         "--ticks", "10", "--csv", path], capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"different output file", result.stderr)
                self.assertEqual(path.read_bytes(), original)

    def test_cli_can_compare_limits_or_use_the_matching_passive_control(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "replay.html"
            cmd = [sys.executable, "-m", "genesis", "--ticks", "10",
                   "--evolve-permeability", "0.2"]
            result = json.loads(subprocess.check_output(cmd + ["--compare-limits", "--replay", str(path)]))
            self.assertEqual(set(result), {"threshold", "reserve"})
            data, _ = json.JSONDecoder().raw_decode(path.read_text().split("const run = ", 1)[1])
            self.assertTrue(data["compare_limits"])
            self.assertEqual(data["control"][0]["cells"], data["frames"][0]["cells"])
            for trait in result:
                self.assertAlmostEqual(result[trait]["mean_permeability"], .2)
                comparison = json.loads(subprocess.check_output(
                    cmd + ["--conditional-sharing", trait, "--compare"]))
                self.assertEqual(comparison["conditional"], result[trait])
                self.assertNotIn("offers", comparison["passive"])

    def test_two_archives_match_by_seed_and_tick_and_include_extinctions(self):
        with tempfile.TemporaryDirectory() as temp:
            def save(name, conditions, seeds):
                path = Path(temp) / name
                rows = [simulate((s, arm, [10]))[0] for s in seeds for arm in conditions]
                for row in rows:
                    if row["seed"] == 1 and row["condition"] == "reserve_fixed":
                        row.update(population=0, descendants=0)
                    else:
                        row.update(descendants=10 + row["seed"])
                with path.open("w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(rows)
                return path

            trials = save("new.csv", SINGLE_LIMITS, [1, 2])
            passive = save("controls.csv", SHARING_CONDITIONS, [2, 1])
            both = save("both.csv", CONDITIONAL, [2])
            with self.assertRaisesRegex(ValueError, "Missing controls"):
                report(trials, controls=passive, both_limits=both)
            both = save("both.csv", CONDITIONAL, [2, 1])
            result = report(trials, controls=passive, both_limits=both)[10]
            self.assertEqual(len(result["conditions"]), 9)
            effects = result["comparisons"]
            direct = effects["reserve_fixed_minus_threshold_fixed"]
            self.assertEqual((direct["mean"], direct["fewer"], direct["tied"]), (-5.5, 1, 1))
            self.assertEqual(direct["survival_difference"]["mean"], -.5)
            self.assertEqual(effects["reserve_mutable_minus_evolving"]["mean"], 0)
            self.assertEqual(result["interaction"]["fixed"]["mean"], 5.5)
