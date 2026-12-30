"""Phase 4. Check mechanics and observations independently of fitness."""
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis import physics
from genesis import traits
from genesis.predators import crossing_bonds
from genesis.world import Rules, World


def population(mode="regulated", n=2, **kw):
    return World(13, Rules(founders=n, specialisation=mode, **kw))


def invest(w, trait, row=0, amount=2.):
    s = w.specialisation
    s.genes[row, s.traits.index(trait), 0] = amount
    s.express(w.memory)


class AllocationTests(unittest.TestCase):
    def test_mode_is_explicit(self):
        self.assertEqual(getattr(Rules(), "specialisation", None), "off")
        self.assertIsNone(World().specialisation)
        with self.assertRaises(ValueError):
            Rules(specialisation="muscle")

    def test_specialisation_trades_one_capacity_for_others(self):
        w = population()
        s = w.specialisation
        np.testing.assert_array_equal(s.shares, np.full((2, 5), .2))
        invest(w, "sensitivity", amount=1000.)
        np.testing.assert_allclose(s.shares.sum(axis=1), 1.)
        self.assertGreater(s.sensitivity[0], 1.)
        for trait in s.traits[1:]:
            self.assertLess(getattr(s, trait)[0], 1.)
        np.testing.assert_array_equal(s.shares[1], [.2]*5)

    def test_only_regulated_expression_uses_local_memory(self):
        for mode in ("inherited", "regulated"):
            w = population(mode, hidden=8)
            s = w.specialisation
            s.genes[:, 0, -1] = 2.
            w.memory[0, -1] = 1.
            s.express(w.memory)
            self.assertEqual(s.sensitivity[1], 1.)
            self.assertEqual(s.sensitivity[0] > 1., mode == "regulated")
            w.memory[:] = 0.
            s.express(w.memory)
            np.testing.assert_array_equal(s.shares, np.full((2, 5), .2))

    def test_children_mutate_independently_and_survivors_keep_their_rows(self):
        for mode in ("inherited", "regulated"):
            w = population(mode, n=3)
            invest(w, "rigidity", 2)
            w.energy[:] = [0., 3., 14.]
            w._renew()
            self.assertEqual(w.ids.tolist(), [1, 2, 3])
            g = w.specialisation.genes
            np.testing.assert_array_equal(g[0], 0.)
            self.assertEqual(g[1, 3, 0], 2.)
            self.assertTrue(np.any(g[2] != g[1]))
            if mode == "inherited":
                inherited = g.copy()
            else:
                np.testing.assert_array_equal(g, inherited)
            w.energy[:] = 0.
            w._renew()
            self.assertEqual(w.specialisation.shares.shape, (0, 5))

    def test_zero_mutation_matches_the_existing_world_exactly(self):
        r = Rules(mutation=0., signalling=True, motion_sensing=True, predation=True,
                  physical_ingestion=True, mouth_radius=.75, full_learning=True,
                  cycling_food=True, bond_tolerance=2.5, sharing_rate=.1, conditional_sharing=True)
        control, treatment = World(6, r), World(6, replace(r, specialisation="regulated"))
        for w in (control, treatment):
            w.tick = 1000
            w.energy[:8] = 14.
            for _ in range(70):
                w.step()
        self.assertGreater(control.births, 0)
        self.assertGreater(control.formed, 0)
        self.assertEqual(control.pressure_stats(), treatment.pressure_stats())
        for key in ("energy", "pos", "memory", "genome", "learned", "ids", "angle", "strength"):
            np.testing.assert_array_equal(getattr(control, key), getattr(treatment, key))
        self.assertEqual(control.bonds, treatment.bonds)

    def test_sensitivity_scales_chemical_and_motion_inputs(self):
        w = population(motion_sensing=True)
        w.signal.fill(1.)
        w.pos[:] = [[2., 2.], [3., 2.]]
        w.motion.speed[:] = .4
        w.motion.record = True
        raw = w.motion.sense(w)
        invest(w, "sensitivity")
        w.motion.modulation(w)
        self.assertGreater(w.sense()[0, 0], 1.)
        self.assertGreater(w.motion.inputs[0].sum(), raw[0].sum())
        self.assertEqual(w.sense()[1, 0], 1.)
        np.testing.assert_allclose(w.sense()[:, 2], w.energy / w.division_energy)

    def test_conductivity_affects_local_broadcast_without_self_input(self):
        w = population(signalling=True)
        w.pos[:] = [[2., 2.], [3., 2.]]
        w.memory[0] = .1
        w.signals.sender[:] = 1.
        w.signals.modulation(w)
        old = w.signals.incoming[1]
        invest(w, "conductivity")
        w.signals.modulation(w)
        self.assertGreater(w.signals.incoming[1], old)
        self.assertEqual(w.signals.incoming[0], 0.)
        self.assertLessEqual(abs(w.signals.emitted[0]), 1.)

    def test_storage_changes_division_without_creating_energy(self):
        w = population()
        invest(w, "storage")
        w.energy[:] = 12.
        w._renew()
        self.assertEqual(w.parent.tolist(), [-1, -1, 1])
        self.assertEqual(w.energy.tolist(), [12., 6., 6.])
        self.assertAlmostEqual(w.energy.sum(), 24.)

    def test_capacity_scales_the_actual_donors_reserve(self):
        w = population(sharing_rate=.5, conditional_sharing=True)
        invest(w, "storage", 1)
        w.bonds = [physics.Bond(0, 1, 0, .7)]
        w.sharing_limits[:, 0] = .5
        w.energy[:] = [2., 12.]
        w._share()
        self.assertAlmostEqual(w.energy[1], .5*w.division_energy[1])
        self.assertEqual(w.deferred_divisions, 0)
        self.assertAlmostEqual(w.energy.sum(), 14.)

    def test_contraction_shortens_stretched_links_and_rigidity_resists_cutting(self):
        def measure(trait):
            w = population(bond_tolerance=2.5)
            w.bonds = [physics.Bond(0, 1, 0, .9)]
            w.pos[:] = [[0., 0.], [1., 0.]]
            w.velocity[:] = 0.
            if trait:
                invest(w, trait, amount=4.)
            _, required = crossing_bonds(w, [False], [True, False], w.pos, .56)
            physics.advance(w.pos, w.velocity, np.zeros((2, 2)), w.ids, w.bonds,
                            w.rules, w.specialisation)
            return np.linalg.norm(physics.displacement(w.pos[1]-w.pos[0], w.rules.size)), required
        distance, force = measure(None)
        self.assertLess(measure("contractility")[0], distance)
        self.assertGreater(measure("rigidity")[1], force)


class ObservationTests(unittest.TestCase):
    def test_identical_cells_have_exactly_zero_dispersion(self):
        for mode in ("off", "inherited", "regulated"):
            w = population(mode, n=3)
            w.bonds = [physics.Bond(0, 1, 1, .5), physics.Bond(1, 2, 1, .5)]
            self.assertEqual(traits.census(w)["within_colony"], 0.)

    def test_regulation_is_synchronous_and_newborns_have_fresh_memory(self):
        w = population(n=1, mutation=0., cost=0., speed=0.)
        s = w.specialisation
        s.genes[:, 0, 1] = 1.
        w.energy[0] = 13.
        w.step()
        self.assertEqual(len(w.ids), 2)
        np.testing.assert_array_equal(s.genes[0], s.genes[1])
        np.testing.assert_array_equal(w.memory[1], 0.)
        np.testing.assert_array_equal(s.shares[1], [.2]*5)
        self.assertNotEqual(s.sensitivity[0], 1.)
        self.assertAlmostEqual(s.shares[0, 0], 1 / (1 + 4*np.exp(-w.memory[0, 0])))

    def test_early_death_keeps_markers_aligned_and_child_inheritance_local(self):
        w = population(n=4, mutation=0.)
        invest(w, "storage", 1)
        invest(w, "sensitivity", 3)
        w.energy[:] = [0., 19., 0., 15.]
        w._renew()
        self.assertEqual(w.ids.tolist(), [1, 3, 4, 5])
        self.assertEqual(w.parent.tolist(), [-1, -1, 1, 3])
        np.testing.assert_array_equal(w.specialisation.shares[:2], w.specialisation.shares[2:])
        self.assertAlmostEqual(w.energy.sum(), 34.)

    def test_group_differences_are_measured_within_connected_components(self):
        w = population(n=5)
        invest(w, "storage", 0)
        invest(w, "storage", 1)
        invest(w, "conductivity", 4)
        self.assertIsNone(traits.census(w)["within_colony"])
        w.bonds = [physics.Bond(0, 1, 1, .5), physics.Bond(2, 3, 1, .5)]
        row = traits.census(w)
        self.assertAlmostEqual(row["within_colony"], 0.)
        self.assertGreater(row["allocation_change"], 0.)
        w.bonds.append(physics.Bond(1, 2, 1, .5))
        self.assertGreater(traits.census(w)["within_colony"], 0.)
        w.energy[:] = 0.
        w._renew()
        self.assertIsNone(traits.census(w)["allocation_change"])

    def test_specialisation_comparison_keeps_phase_3d_rules(self):
        cmd = [sys.executable, "-m", "genesis", "--seed", "6", "--ticks", "120",
               "--colony-bonds", "--cycling-food", "--motion-sensing", "--signalling",
               "--full-learning", "--predators", "--physical-ingestion", "--mouth-radius", ".75"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "replay.html"
            output = json.loads(subprocess.check_output(cmd + ["--specialisation", "--compare",
                                                                "--replay", str(path)]))
            self.assertEqual(output["balanced"], json.loads(subprocess.check_output(cmd)))
            self.assertGreater(output["regulated"]["allocation_change"], 0.)
            run = json.JSONDecoder().raw_decode(path.read_text().split("const run = ", 1)[1])[0]
            self.assertEqual(run["specialisation"], "regulated")
            self.assertEqual(run["traits"], list(traits.TRAITS))
            for f in run["frames"]:
                self.assertEqual(len(f["allocations"]), len(f["cells"]))
                if f["cells"]:
                    np.testing.assert_allclose(np.sum(f["allocations"], axis=1), 1., atol=.00003)

    def test_paired_comparison_adjusts_for_individual_effects_and_extinction(self):
        from genesis import specialisation as study
        def row(d):
            return dict(population=d, descendants=d, successful=0, longest=0,
                        active_depth=0, stored_energy=6*d)
        worlds = {0: {"regulated_adhesion": row(30), "regulated_independent": row(20),
                      "balanced_adhesion": row(17), "balanced_independent": row(10)},
                  1: {name: row(0) for name in study.CONDITIONS}}
        result = study.compare(worlds, "regulated", "balanced")
        self.assertEqual(result["adhesion"]["descendants"]["mean"], 6.5)
        self.assertEqual(result["independent"]["descendants"]["mean"], 5)
        self.assertEqual(result["change_in_gap"]["descendants"]["mean"], 1.5)
        self.assertEqual(result["change_in_gap"]["descendants"]["tied"], 1)

    def test_runner_is_paired_and_round_trips(self):
        cmd = [sys.executable, "-m", "genesis.specialisation"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "study.csv"
            report = subprocess.check_output(cmd + ["--csv", str(path), "--seeds", "2",
                                                     "--workers", "2", "--ticks", "1", "20"])
            self.assertEqual(report, subprocess.check_output(cmd + ["--summarize", str(path)]))
            self.assertEqual(len(path.read_text().splitlines()), 25)
            self.assertEqual(len(json.loads(report)["1"]["conditions"]), 6)
            path.write_text("\n".join(path.read_text().splitlines()[:-1]))
            from genesis.specialisation import report as summarize
            with self.assertRaises(ValueError):
                summarize(path)
