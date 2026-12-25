import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis.permeability import report, run_seed
from genesis.physics import Bond
from genesis.world import Rules, World, inherit_permeability


class PermeabilityTests(unittest.TestCase):
    def test_only_newborns_mutate_and_rows_follow_ids(self):
        w = World(8, Rules(founders=3, sharing_rate=0.1, evolve_permeability=True))
        w.permeability[:] = [0.15, 0.25, 0.35]
        w.energy[:] = [0., 13., 15.]
        w._renew()
        np.testing.assert_array_equal(w.ids, [1, 2, 3, 4])
        np.testing.assert_array_equal(w.parent, [-1, -1, 1, 2])
        np.testing.assert_array_equal(w.permeability[:2], [0.25, 0.35])
        self.assertTrue(np.all(w.permeability[:2] != w.permeability[2:]))
        first_child = w.permeability[2]
        w.energy[:] = [0., 2., 14., 5.]
        w._renew()
        self.assertEqual(w.parent[-1], 3)
        self.assertEqual(w.permeability[1], first_child)

    def test_boundaries_and_mutation_free_inheritance(self):
        rng = np.random.default_rng(22)
        parents = np.linspace(0., 0.5, 100)
        np.testing.assert_array_equal(inherit_permeability(parents, rng, 0), parents)
        children = inherit_permeability(parents, rng, 5.)
        self.assertEqual((children.min(), children.max()), (0., 0.5))
        for bad in (-0.01, np.inf, np.nan):
            with self.assertRaises(ValueError):
                Rules(permeability_sd=bad)
        with self.assertRaises(ValueError):
            Rules(adhesion=False, evolve_permeability=True)

    def test_zero_mutation_reproduces_fixed_control_exactly(self):
        fixed = World(2, Rules(sharing_rate=0.1))
        mutable = World(2, Rules(sharing_rate=0.1, evolve_permeability=True, permeability_sd=0.))
        for _ in range(70):
            fixed.step()
            mutable.step()
        self.assertGreater(fixed.transferred, 0.)
        self.assertEqual(fixed.stats(), mutable.stats())
        for attr in ("energy", "genome", "strength", "pos", "permeability", "learned"):
            np.testing.assert_array_equal(getattr(fixed, attr), getattr(mutable, attr))

    def test_birth_draws_do_not_perturb_other_random_streams(self):
        a, b = [World(4, Rules(founders=6, sharing_rate=0.1, evolve_permeability=mode))
                for mode in (False, True)]
        for w in (a, b):
            w.energy[:] = 14.
            w._renew()
        self.assertEqual(a.rng.bit_generator.state, b.rng.bit_generator.state)
        self.assertEqual(a.trait_rng.bit_generator.state, b.trait_rng.bit_generator.state)
        self.assertEqual(a.bonds, b.bonds)
        np.testing.assert_array_equal(a.genome, b.genome)
        np.testing.assert_array_equal(a.strength, b.strength)
        self.assertTrue(np.any(a.permeability != b.permeability))

    def test_either_endpoint_can_limit_a_link(self):
        for rates in ([0.3, 0.1], [0.1, 0.3], [0., 0.3], [0.3, 0.]):
            w = World(1, Rules(founders=2, sharing_rate=0.1, evolve_permeability=True))
            w.bonds = [Bond(0, 1, 0, 1.)]
            w.permeability[:] = rates
            w.energy[:] = [10., 2.]
            w._share()
            amount = 8 * min(rates)
            np.testing.assert_allclose(w.energy, [10. - amount, 2. + amount])
            self.assertAlmostEqual(w.membrane_stats()["mean_bond_rate"], min(rates))
            self.assertAlmostEqual(w.membrane_stats()["effective_rate"], min(rates))

    def test_different_rates_on_a_hub_are_conservative(self):
        w = World(4, Rules(founders=3, evolve_permeability=True))
        w.permeability[:] = [0.3, 0.1, 0.5]
        w.energy[:] = [10., 2., 4.]
        w.bonds = [Bond(0, 1, 0, 1.), Bond(0, 2, 0, 1.)]
        w._share()
        np.testing.assert_allclose(w.energy, [8.7, 2.4, 4.9])
        self.assertAlmostEqual(w.energy.sum(), 16.)
        self.assertAlmostEqual(w.membrane_stats()["effective_rate"], 1.3 / 14)

    def test_missing_rates_are_not_zero_at_extinction(self):
        w = World(3, Rules(cost=100, sharing_rate=0.1, evolve_permeability=True))
        self.assertIsNone(w.membrane_stats()["mean_bond_rate"])
        w.step()
        self.assertTrue(all(x is None for x in w.membrane_stats().values()))


class ComparisonTests(unittest.TestCase):
    def test_report_pairs_by_seed_and_detects_missing_arms(self):
        data = run_seed((2, [30, 50]))
        self.assertEqual(len(data), 6)
        self.assertIsNotNone(data[1]["neutral_mean"])
        self.assertIsNone(data[3]["neutral_mean"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            with path.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(reversed(data))
                f.flush()
                summary = report(path)
                self.assertEqual(summary[50]["mutable_minus_fixed"]["descendants"]["mean"],
                                 data[3]["descendants"] - data[1]["descendants"])
                writer.writerow(data[0])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                report(path)
            with path.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data[:-1])
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                report(path)

    def test_replay_starts_identical_and_records_inherited_rates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pair.html"
            raw = subprocess.check_output(
                [sys.executable, "-m", "genesis", "--evolve-permeability", "--compare",
                 "--seed", "2", "--ticks", "50", "--replay", str(path)], text=True)
            data, _ = json.JSONDecoder().raw_decode(path.read_text(encoding="utf8")
                                                     .split("const run = ", 1)[1])
            self.assertTrue(data["evolving"])
            self.assertEqual(data["frames"][0], data["control"][0])
            self.assertTrue(all(c[-1] == 0.1 for c in data["control"][-1]["cells"]))
            self.assertTrue(any(c[-1] != 0.1 for c in data["frames"][-1]["cells"]))
            result = json.loads(raw)
            for arm, key in (("fixed", "control"), ("evolving", "frames")):
                for name, value in result[arm].items():
                    self.assertEqual(data[key][-1][name], value)
