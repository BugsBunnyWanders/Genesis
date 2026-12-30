"""Phase 4A. Keep the hazard schedule and all cell mechanics matched."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis.physics import Bond
from genesis.world import Rules, World


class FixedPulseTests(unittest.TestCase):
    def test_fixed_uses_the_first_random_direction_and_preserves_shadows(self):
        directions = []
        for seed in (2, 7):
            random = World(seed, Rules(founders=2, hazards="shielded"))
            random.tick = 251
            random.hazards.apply(random)
            angle = random.hazards.last[0]
            directions.append(angle)
            fixed = World(seed, Rules(founders=2, hazards="fixed"))
            fixed.pos[0] = [4., 4.]
            fixed.pos[1] = fixed.pos[0] + [np.cos(angle), np.sin(angle)]
            for tick in (251, 400, 549):
                fixed.tick = tick
                fixed.hazards.apply(fixed)
                self.assertEqual(fixed.hazards.last[0], angle)
                np.testing.assert_allclose(fixed.hazards.last[3], [2., .5])
            random.tick = 400
            random.hazards.apply(random)
            self.assertNotEqual(random.hazards.last[0], angle)
            self.assertEqual(fixed.hazards.pulses, 3)
        self.assertNotEqual(*directions)

    def test_fixed_rejects_point_cells(self):
        with self.assertRaisesRegex(ValueError, "positive radius"):
            Rules(adhesion=False, radius=0., hazards="fixed")

    def test_hunters_alone_never_repeat_the_last_prey_pulse(self):
        w = World(1, Rules(hazards="shielded", predation=True))
        w.tick = 251
        w.hazards.apply(w)
        w.energy[:] = 0.
        w._renew()
        w.step()
        self.assertIsNone(w.hazards.last)

    def test_replay_uses_one_angle_in_both_worlds(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixed.html"
            result = subprocess.run([sys.executable, "-m", "genesis", "--seed", "6",
                                     "--hazards", "fixed", "--ticks", "400", "--compare",
                                     "--specialisation", "--replay", str(path)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.JSONDecoder().raw_decode(path.read_text().split("const run = ", 1)[1])[0]
            self.assertEqual(data["hazards"]["mode"], "fixed")
            for frames in (data["frames"], data["control"]):
                hits = [f for f in frames if "pulse" in f]
                self.assertEqual([f["tick"] for f in hits], [251, 400])
                self.assertEqual(hits[0]["pulse"]["angle"], hits[1]["pulse"]["angle"])
                self.assertEqual(hits[0]["pulse"]["angle"], data["frames"][251]["pulse"]["angle"])

    def test_direction_comparison_only_changes_the_angle_schedule(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "paired.html"
            cmd = [sys.executable, "-m", "genesis", "--seed", "6", "--ticks", "400",
                   "--specialisation", "--compare-direction"]
            run = subprocess.run(cmd + ["--replay", str(path)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            data = json.JSONDecoder().raw_decode(path.read_text().split("const run = ", 1)[1])[0]
            self.assertTrue(data["compare_direction"])
            self.assertEqual(data["frames"][:400], data["control"][:400])
            self.assertNotEqual(data["frames"][400]["pulse"]["angle"],
                                data["control"][400]["pulse"]["angle"])
            for mode, hazards in (("random", "shielded"), ("fixed", "fixed")):
                expected = subprocess.check_output(cmd[:-1] + ["--hazards", hazards])
                self.assertEqual(json.loads(run.stdout)[mode], json.loads(expected))
            conflict = subprocess.run(cmd + ["--hazards", "uniform"], capture_output=True)
            self.assertEqual(conflict.returncode, 2)


class ExposureTests(unittest.TestCase):
    def test_follow_the_same_endpoints_through_death_birth_and_reversal(self):
        from genesis.directional_stress import ExposureTracker
        observer = ExposureTracker()
        w = World(4, Rules(founders=3, hazards="fixed", specialisation="regulated",
                           bond_tolerance=2.5, mutation=0.))
        w.strength[:] = 0.
        w.bonds = [Bond(1, 2, 3, .7)]
        angle = w.hazards.fixed_angle
        along = np.array([np.cos(angle), np.sin(angle)])
        w.pos[:] = [[11., 11.], [4., 4.], [4., 4.] + along]
        w.energy[:] = [.01, 5., 20.]
        w.specialisation.genes[1, 4, 0] = 1000.
        w.specialisation.express(w.memory)
        w.tick = 251
        w.hazards.apply(w)
        w._renew()
        observer.observe(w)
        self.assertEqual(w.ids.tolist(), [1, 2, 3])
        self.assertIsNone(observer.summary(251)["same_side_rate"])
        # Isolate the two original endpoints and remove the new child's shadow.
        self.assertEqual(w.bonds, [Bond(1, 2, 3, .7)])
        w.pos[:] = [[4., 4.], [4., 4.] + along, [11., 11.]]
        w.tick = 400
        w.hazards.apply(w)
        observer.observe(w)
        stats = observer.summary(400)
        self.assertEqual(stats["same_side_rate"], 1.)
        self.assertAlmostEqual(stats["exposed_minus_sheltered_storage"], .8)
        self.assertEqual(stats["exposed_divisions"], 0)
        self.assertEqual(stats["sheltered_divisions"], 1)
        w.pos[[0, 1]] = w.pos[[1, 0]]
        w.tick = 549
        w.hazards.apply(w)
        observer.observe(w)
        self.assertEqual(observer.summary(549)["same_side_rate"], .5)
        w.pos[1] = w.pos[0] + 3. * along  # No shielding. A tie breaks the sequence.
        w.tick = 698
        w.hazards.apply(w)
        observer.observe(w)
        w.pos[1] = w.pos[0] + along
        w.tick = 847
        w.hazards.apply(w)
        observer.observe(w)
        self.assertEqual(observer.summary(847)["comparable_pairs"], 2)

    def test_observation_preserves_phase_four_and_first_pulse_matches(self):
        from genesis import directional_stress as study, specialisation
        ticks = [250, 251, 399, 400, 600]
        expected = specialisation.simulate((0, "regulated_adhesion", ticks))
        off, random, fixed = [study.simulate((0, env + "_regulated_adhesion", ticks))
                              for env in ("off", "random", "fixed")]
        for old, new in zip(expected, off):
            for key in old.keys() - {"condition"}:
                self.assertEqual(old[key], new[key], key)
            self.assertEqual(new["exposures"], 0)
        for a, b in zip(random[:3], fixed[:3]):
            for key in a.keys() - {"condition", "fixed_direction"}:
                self.assertEqual(a[key], b[key], key)
        self.assertEqual([r["pulses"] for r in fixed], [0, 1, 1, 2, 3])
        self.assertNotEqual(random[3]["damage"], fixed[3]["damage"])

    def test_direction_effect_accounts_for_solitary_flexibility_and_extinction(self):
        from genesis import directional_stress as study
        def row(n):
            return dict(population=n, descendants=n, stored_energy=4*n,
                        successful=0, longest=0, active_depth=0)
        worlds = {s: {name: row(0) for name in study.CONDITIONS} for s in (3, 7)}
        worlds[3].update(fixed_regulated_adhesion=row(30), fixed_balanced_adhesion=row(10),
                         fixed_regulated_independent=row(12), fixed_balanced_independent=row(8),
                         random_regulated_adhesion=row(15), random_balanced_adhesion=row(9),
                         random_regulated_independent=row(4), random_balanced_independent=row(7))
        result = study.direction_effect(worlds, "regulated", "fixed", "random")
        # ((30-10)-(12-8)) - ((15-9)-(4-7)) = 7, plus a zero in the extinct seed.
        self.assertEqual(result["change_in_gap"]["descendants"]["mean"], 3.5)
        self.assertEqual(result["change_in_gap"]["descendants"]["tied"], 1)
        self.assertEqual(result["adhesion"]["descendants"]["mean"], 7.)
        benefit = study.adhesion_effect(worlds, "fixed", "regulated")
        self.assertEqual(benefit["descendants"]["mean"], 9.)
        self.assertEqual(benefit["survival"]["mean"], 0.)

    def test_runner_reports_all_eighteen_conditions_and_rejects_mismatches(self):
        cmd = [sys.executable, "-m", "genesis.directional_stress"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "stress.csv"
            run = subprocess.run(cmd + ["--csv", str(path), "--seeds", "2", "--workers", "2",
                                        "--ticks", "2", "12"], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stdout, subprocess.check_output(cmd + ["--summarize", str(path)],
                                                                 text=True))
            summary = json.loads(run.stdout)["12"]
            self.assertEqual(len(summary["conditions"]), 18)
            self.assertEqual(summary["adhesion_effect"]["fixed"]["regulated"]["survival"]["n"], 2)
            self.assertEqual(summary["fixed_minus_random"]["regulated"]["change_in_gap"]
                             ["descendants"]["mean"], 0)
            from genesis.directional_stress import report
            with path.open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 72)
            rows[-1]["fixed_direction"] = "0"
            with path.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(ValueError):
                report(path)
            path.write_text("\n".join(path.read_text().splitlines()[:-1]))
            with self.assertRaises(ValueError):
                report(path)
