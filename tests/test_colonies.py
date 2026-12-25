import csv
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis import physics
from genesis.colonies import CONDITIONS, SHARING_CONDITIONS, Trial, paired, report, simulate
from genesis.world import Rules, World, spaced_sites


class PatchTests(unittest.TestCase):
    def test_eight_separated_patches_including_across_seams(self):
        for seed in range(128):
            sites = spaced_sites(seed, 48, 8)
            self.assertEqual(len(set(sites)), 8)
            xy = np.column_stack(divmod(sites, 48))
            delta = physics.displacement(xy[:, None] - xy, 48)
            self.assertGreaterEqual(np.linalg.norm(delta, axis=2)[np.triu_indices(8, 1)].min(), 12)

    def test_rich_patches_preserve_budget_and_match_founders(self):
        a, b = [World(42, CONDITIONS[name]) for name in ("standard", "combined")]
        self.assertEqual(len(b.food_cycle.groups), 4)
        self.assertTrue(all(len(g) == 2 for g in b.food_cycle.groups))
        self.assertEqual(np.count_nonzero(b.sources), 8 * 5)
        self.assertAlmostEqual(b.food.sum(), 128)
        for world in [a, b]:
            for sources in [world.sources, *world.food_cycle.refills]:
                self.assertAlmostEqual(sources.sum() * world.rules.supply, 8.64)
        for name in ("pos", "angle", "genome", "energy", "velocity", "strength"):
            np.testing.assert_array_equal(getattr(a, name), getattr(b, name))
        self.assertEqual(a.rng.bit_generator.state, b.rng.bit_generator.state)
        self.assertEqual(a.trait_rng.bit_generator.state, b.trait_rng.bit_generator.state)
        self.assertEqual(a.membrane_rng.bit_generator.state, b.membrane_rng.bit_generator.state)

    def test_patch_loses_its_whole_stock_then_refills_at_double_rate(self):
        w = World(5, CONDITIONS["rich"])
        site = w.food_cycle.groups[0][0]
        cycle = w.food_cycle
        self.assertAlmostEqual(w.sources.flat[site], 2 * 0.28)
        for tick in range(201, 261):
            refill = cycle.refill(tick, w.food)
            self.assertEqual(w.food.flat[site], 0.0)
            self.assertEqual(refill.flat[site], 0.0)
            w.food += w.rules.supply * refill
        refill = cycle.refill(261, w.food)
        self.assertAlmostEqual(refill.flat[site] * w.rules.supply, 0.3024)

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            Rules(rich_patches=True, cycling_food=True, food_sites=6)
        for x in [0, -1, np.inf, np.nan]:
            with self.assertRaises(ValueError):
                Rules(bond_tolerance=x)


class ColonyTests(unittest.TestCase):
    def test_bond_still_breaks_at_the_higher_limit(self):
        def breaks(distance, tolerance):
            p = np.array([[0., 0.], [distance, 0.]])
            rules = Rules(bond_tolerance=tolerance)
            return physics.advance(p, np.zeros_like(p), np.zeros_like(p), np.arange(2),
                                   [physics.Bond(0, 1, 0, 0.5)], rules)[0]
        self.assertTrue(breaks(1.2, 1))
        self.assertFalse(breaks(1.2, 2.5))
        self.assertTrue(breaks(1.5, 2.5))

    def test_birth_checks_the_same_limit_without_changing_attachment(self):
        for tolerance in [1, 2.5]:
            w = World(0, Rules(founders=3, bond_tolerance=tolerance, mutation=0))
            w.pos[:] = [[10., 10.], [11.2, 10.], [30., 30.]]
            w.strength[:] = [0.5, 0.5, 1.]
            w.bonds = [physics.Bond(0, 1, 0, 0.5)]
            w.energy[:] = [1., 1., 14.]
            w._renew()
            self.assertIn(physics.Bond(2, 3, 0, 1.), w.bonds)
            self.assertEqual(any(b.child == 1 for b in w.bonds), tolerance == 2.5)

    def test_only_connected_groups_with_different_intakes_count(self):
        trial = Trial(0, "combined")
        w = trial.world
        w.tick = 10
        w.bonds = [physics.Bond(a, b, 0, 0.7)
                   for a, b in [(0, 1), (1, 2), (1, 3), (4, 5)]]
        food = np.zeros(len(w.ids))
        food[4] = 1.0  # A small pair ate unevenly. The larger group did not.
        trial.observe(w, food)
        self.assertEqual((trial.peak, trial.peak_tick), (4, 10))
        self.assertEqual(trial.mixed_samples, 0)
        food[1] = 0.2
        trial.observe(w, food)
        self.assertEqual((trial.colony_samples, trial.mixed_samples), (2, 1))
        self.assertEqual(trial.colony_cell_samples, 8)
        self.assertEqual(sorted(physics.group_sizes(w.bonds)), [2, 4])

    def test_observers_do_not_affect_dynamics(self):
        trial = Trial(34, "combined")
        control = World(34, CONDITIONS["combined"])
        result = trial.advance(100)
        for _ in range(100):
            control.step()
        self.assertEqual(trial.world.stats(), control.stats())
        np.testing.assert_array_equal(trial.world.energy, control.energy)
        self.assertEqual(result["descendants"], np.count_nonzero(control.parent >= 0))

    def test_extinct_world_remains_zero_at_future_checkpoints(self):
        trial = Trial(2, "no_sharing")
        trial.world.energy.fill(-100)
        a = trial.advance(10)
        b = trial.advance(100)
        self.assertEqual((a["tick"], b["tick"], b["checkpoint"]), (1, 1, 100))
        self.assertEqual(b["descendant_ticks"], 0)
        self.assertIsNone(b["mean_permeability"])

    def test_only_sharing_rule_differs_in_three_combined_arms(self):
        baseline = CONDITIONS["combined"]
        self.assertEqual(replace(baseline, sharing_rate=0), CONDITIONS["no_sharing"])
        self.assertEqual(replace(baseline, evolve_permeability=True), CONDITIONS["mutable"])
        self.assertEqual(replace(baseline, bond_tolerance=1), CONDITIONS["rich"])
        self.assertEqual(replace(baseline, rich_patches=False), CONDITIONS["tolerant"])


class StrongBondSharingTests(unittest.TestCase):
    def test_only_energy_exchange_changes(self):
        fixed = SHARING_CONDITIONS["fixed"]
        self.assertEqual(fixed, CONDITIONS["tolerant"])
        self.assertEqual(fixed, Rules(cycling_food=True, bond_tolerance=2.5, sharing_rate=0.10))
        self.assertEqual(replace(fixed, sharing_rate=0), SHARING_CONDITIONS["adhesion"])
        self.assertEqual(replace(fixed, evolve_permeability=True), SHARING_CONDITIONS["evolving"])
        for name in SHARING_CONDITIONS:
            w = Trial(42, name).world
            self.assertEqual(w.rules.patch_count, 16)
            np.testing.assert_array_equal(w.sources, World(42, fixed).sources)

    def test_fixed_trajectory_matches_previous_control(self):
        old = simulate((42, "tolerant", [200, 500]))
        new = simulate((42, "fixed", [200, 500]))
        self.assertEqual(new, [dict(row, condition="fixed") for row in old])

    def test_mixed_survival_and_founders_do_not_bias_comparisons(self):
        rows = [simulate((0, name, [10]))[0] for name in SHARING_CONDITIONS]
        # Seed 0 has a surviving founder in the control and no descendants.
        populations = [
            {"adhesion": (1, 0), "fixed": (0, 0), "evolving": (3, 3)},
            {"adhesion": (2, 2), "fixed": (6, 6), "evolving": (0, 0)},
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "runs.csv"
            with path.open("w", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=rows[0])
                writer.writeheader()
                for seed, sizes in enumerate(populations):
                    for row in rows if seed else reversed(rows):
                        n, desc = sizes[row["condition"]]
                        writer.writerow(dict(row, seed=seed, population=n, descendants=desc))
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                report(path)
            result = report(path, strong_bonds=True)[10]
            self.assertEqual(result["conditions"]["adhesion"]["surviving"], 2)
            effects = result["comparisons"]
            self.assertEqual(effects["fixed_minus_adhesion"]["mean"], 2)
            self.assertEqual(effects["fixed_minus_adhesion"]["survival_difference"]["mean"], -0.5)
            self.assertEqual(effects["evolving_minus_adhesion"]["mean"], 0.5)
            self.assertEqual(effects["evolving_minus_fixed"]["mean"], -1.5)

    def test_rerun_and_summarize_the_three_conditions(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "runs.csv"
            cmd = [sys.executable, "-m", "genesis.colonies", "--strong-bonds"]
            result = subprocess.check_output(cmd + ["--seeds", "2", "--ticks", "10", "--csv", str(path)])
            self.assertEqual(result, subprocess.check_output(cmd + ["--summarize", str(path)]))
            self.assertEqual(set(json.loads(result)["10"]["conditions"]), set(SHARING_CONDITIONS))


class ColonyReportTests(unittest.TestCase):
    def test_last_rotation_window_and_scheduled_samples_include_extinction(self):
        # An extinct world keeps its cumulative counts but contributes no
        # further descendants or sampled colonies during the window.
        rows = []
        for seed in range(2):
            for name in CONDITIONS:
                for tick in (2000, 6000):
                    alive = seed == 1
                    extra = 8000 if alive and name == "combined" and tick == 6000 else 0
                    rows.append(dict(seed=seed, condition=name, checkpoint=tick,
                                     population=int(alive), descendants=int(alive), births=3,
                                     peak=4, colony_samples=100, mixed_samples=30,
                                     mean_permeability=0.10 if alive else None, effective_rate=None,
                                     rescues=0, deferred_divisions=0,
                                     descendant_ticks=1400 + extra + 4000 * (alive and tick == 6000)))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "runs.csv"
            with path.open("w", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            result = report(path)[6000]
            arm = result["conditions"]["combined"]
            self.assertEqual(arm["surviving"], 1)
            self.assertAlmostEqual(arm["colony_fraction"], 100 / 600)
            self.assertAlmostEqual(arm["mixed_fraction"], 30 / 600)
            self.assertAlmostEqual(arm["permeability"], 0.10)
            effect = result["comparisons"]["combined_minus_no_sharing"]
            self.assertEqual(effect["mean"], 0)
            self.assertEqual(effect["last_4000"]["mean"], 1)

    def test_paired_difference_includes_extinctions(self):
        def arm(n):
            return dict(descendants=n, population=n)

        result = paired([arm(8), arm(0), arm(0)], [arm(5), arm(12), arm(0)])
        self.assertEqual(result["mean"], -3)
        self.assertEqual(result["survivor_difference"], 3)
        self.assertEqual((result["more"], result["fewer"], result["tied"]), (1, 1, 1))

    def test_report_matches_by_seed_and_rejects_partial_batches(self):
        rows = [simulate((1, name, [10]))[0] for name in CONDITIONS]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "runs.csv"
            with path.open("w", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(reversed(rows[1:]))
                out.flush()
                with self.assertRaisesRegex(ValueError, "Incomplete"):
                    report(path)
                writer.writerow(rows[0])
                out.flush()
                summary = report(path)[10]
                self.assertEqual(summary["comparisons"]["combined_minus_no_sharing"]["n"], 1)
                writer.writerow(rows[0])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                report(path)

    def test_replay_preserves_the_comparison(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "replay.html"
            raw = subprocess.check_output(
                [sys.executable, "-m", "genesis", "--seed", "34", "--ticks", "205",
                 "--rich-patches", "--colony-bonds", "--cycling-food", "--compare",
                 "--sharing", "--replay", str(path)], text=True)
            data, _ = json.JSONDecoder().raw_decode(path.read_text().split("const run = ", 1)[1])
            self.assertEqual(data["colonies"], dict(patches=8, tolerance=2.5, minimum=4))
            self.assertEqual(data["frames"][0], data["control"][0])
            self.assertEqual(len(data["frames"][201]["dry_sites"]), 2)
            self.assertEqual(data["frames"][201]["dry_sites"], data["control"][201]["dry_sites"])
            self.assertIn("fed_ids", data["frames"][1])
            self.assertTrue(all(not f["flows"] for f in data["control"]))
            self.assertEqual(data["frames"][-1]["descendants"], json.loads(raw)["sharing"]["descendants"])
