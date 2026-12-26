import csv
from dataclasses import replace
import json
from math import pi
from pathlib import Path
import tempfile
import unittest

import numpy as np

from genesis import shielding
from genesis.__main__ import frame, simulate as record
from genesis.colonies import Trial
from genesis.hazards import Pulses, shadows, transmission
from genesis.physics import Bond
from genesis.world import Rules, World


class GeometryTests(unittest.TestCase):
    def test_partial_and_overlapping_shadows(self):
        self.assertEqual(transmission([]), 1)
        self.assertEqual(transmission([0]), .25)
        self.assertEqual(transmission([.5]), .625)
        self.assertEqual(transmission([-.5]), .625)
        self.assertEqual(transmission([-.5, .5]), .25)
        self.assertEqual(transmission([0, 0]), .0625)
        self.assertEqual(transmission([0, -.5]), .15625)
        self.assertEqual(transmission([.5, .5]), .53125)

    def test_direction_range_and_periodic_seam(self):
        p = np.array([[9.5, 1.], [.5, 1.], [1.5, 1.], [3.5, 1.]])
        self.assertEqual(shadows(p, 10, .5, 0),
                         {1: [(0, 0.)], 2: [(0, 0.), (1, 0.)], 3: [(1, 0.), (2, 0.)]})
        reversed_hits = shadows(p, 10, .5, pi)
        self.assertNotIn(3, reversed_hits)
        self.assertEqual({j for j, _ in reversed_hits[0]}, {1, 2})
        self.assertFalse(shadows(p, 10, .5, pi / 2))
        self.assertEqual(shadows(p[:, ::-1], 10, .5, pi / 2).keys(), {1, 2, 3})

    def test_projection_at_fractional_overlap_and_tangency(self):
        p = np.array([[1., 9.75], [2., .25], [2., .75]])
        self.assertEqual(shadows(p, 10, .5, 0), {1: [(0, -.5)]})

    def test_exact_solution_matches_independent_ray_sampling(self):
        rng = np.random.default_rng(20)
        p = rng.uniform(0, 12, size=(50, 2))
        rays = (np.arange(2048) + .5) / 2048 - .5
        for angle in [0, .45, 1.5, 4.1]:
            hits = shadows(p, 12, .5, angle)
            direction = np.array([np.cos(angle), np.sin(angle)])
            side = np.array([-direction[1], direction[0]])
            for i, position in enumerate(p):
                delta = (p - position + 6) % 12 - 6
                eligible = ((delta @ direction) < 0) & ((delta @ direction) >= -3)
                offsets = delta[eligible] @ side
                depth = (np.abs(rays[:, None] - offsets) < .5).sum(axis=1)
                expected = (.25 ** depth).mean()
                actual = transmission([x for _, x in hits.get(i, [])])
                self.assertAlmostEqual(actual, expected, delta=.001)


class PulseTests(unittest.TestCase):
    @staticmethod
    def line(connected=False, mode="shielded"):
        w = World(3, Rules(size=10, founders=3, radius=.5, hazards=mode))
        w.tick = 251
        w.pos[:] = [[1., 1.], [2., 1.], [3., 1.]]
        w.energy[:] = [1., 1., 1.]
        if connected:
            w.bonds = [Bond(0, 1, 1, .8), Bond(1, 2, 1, .8)]
        # A fixed incident direction allows an exact hand calculation.
        class Direction:
            def uniform(self, a, b):
                return 0.
        w.hazards.rng = Direction()
        return w

    def test_unbonded_crowds_block_the_same_dose_as_bonded_groups(self):
        for connected in (False, True):
            w = self.line(connected)
            w.hazards.apply(w)
            w.hazards.finish(w)
            np.testing.assert_equal(w.energy, [-1., .5, .875])
            stats = w.hazards.stats()
            self.assertEqual(stats["exposures"], 3)
            self.assertEqual(stats["sheltered"], 2)
            self.assertEqual(stats["damage"], 2.625)
            self.assertEqual(stats["group_protection"], 3.375 if connected else 0.)
            self.assertEqual(stats["spared"], 2)
            self.assertEqual(stats["pulse_deaths"], 1)
            w._renew()
            self.assertEqual(len(frame(w)["pulse"]["cells"]), 3)
            self.assertEqual(len(frame(w)["cells"]), 2)

    def test_protection_counts_only_increment_beyond_external_blockers(self):
        w = self.line()
        w.bonds = [Bond(1, 2, 1, .8)]
        w.hazards.apply(w)
        self.assertEqual(w.hazards.group_protection, .5 - .125)

    def test_renumbering_and_permuting_the_rows_does_not_change_dose(self):
        w = self.line()
        w.pos[:] = w.pos[[2, 0, 1]]
        w.ids[:] = [18, 27, 34]
        w.hazards.apply(w)
        np.testing.assert_equal(w.energy, [.875, -1., .5])

    def test_uniform_exposure_and_cadence(self):
        w = self.line(True, "uniform")
        w.hazards.apply(w)
        np.testing.assert_equal(w.energy, [-1., -1., -1.])
        self.assertEqual(w.hazards.sheltered, 0)
        self.assertEqual(w.hazards.group_protection, 0)
        w.tick += 1
        w.hazards.apply(w)
        self.assertIsNone(w.hazards.last)
        self.assertEqual(w.hazards.pulses, 1)
        self.assertEqual([i for i in range(20001) if Pulses.due(i)], list(range(251, 20001, 149)))

    def test_damage_precedes_transfers_and_death(self):
        w = self.line(True, "uniform")
        w.rules = replace(w.rules, sharing_rate=.1, cost=0., supply=0., speed=0.)
        w.permeability[:] = .1
        w.energy[:] = [1.8, 11., 5.]
        w.velocity[:] = 0
        w.food[:] = 0
        w.tick = 250
        w.step()
        self.assertGreater(w.energy[0], 0)
        self.assertAlmostEqual(w.energy.sum(), 11.8)
        self.assertEqual(w.hazards.pulse_rescues, 1)
        self.assertEqual(w.hazards.pulse_deaths, 0)

    def test_invalid_rules_and_optional_shells(self):
        with self.assertRaises(ValueError):
            Rules(hazards="unsupported")
        with self.assertRaises(ValueError):
            Rules(hazards="shielded", radius=0, adhesion=False)
        w = World(42, Rules(hazards="shielded", hard_shells=True, cycling_food=True))
        w.tick = 250
        w.step()
        self.assertIsNotNone(w.shells)
        self.assertIn("pulse", frame(w))
        self.assertIn("shells", frame(w))


class StudyTests(unittest.TestCase):
    def test_first_pulse_preserves_preceding_trajectory(self):
        for name in ("independent", "adhesion", "conditional_mutable"):
            trial, _ = shielding.start(42, name)
            w = trial.world
            base = Trial(42, name)
            self.assertEqual(trial.advance(250), base.advance(250))
            for key in ("food", "genome", "pos", "strength", "energy", "ids", "learned"):
                np.testing.assert_array_equal(getattr(w, key), getattr(base.world, key))
            self.assertEqual(w.rng.bit_generator.state, base.world.rng.bit_generator.state)
            self.assertEqual(w.hazards.pulses, 0)
            self.assertIsNone(base.world.hazards)
            self.assertFalse(w.rules.hard_shells)

    def test_pulse_directions_use_a_separate_stream(self):
        worlds = [shielding.start(31, a)[0].world for a in shielding.CONDITIONS]
        for t in (251, 400, 549):
            for i, w in enumerate(worlds):
                w.rng.random(i + 2)
                state = w.rng.bit_generator.state
                w.tick = t
                w.hazards.apply(w)
                self.assertEqual(state, w.rng.bit_generator.state)
            self.assertEqual(len({w.hazards.last[0] for w in worlds}), 1)

    def test_replay_and_batch_agree(self):
        trial, _ = shielding.start(42, "adhesion")
        stats, frames = record(42, trial.world.rules, 400, True)
        self.assertEqual([f["tick"] for f in frames if "pulse" in f], [251, 400])
        row = shielding.simulate((42, "adhesion", [200, 400]))[-1]
        for name in ("pulses", "exposures", "damage", "spared", "descendants", "pulse_rescues"):
            self.assertEqual(row[name], stats[name])
        self.assertAlmostEqual(row["damage"], sum(c[3] for f in frames if "pulse" in f
                                                 for c in f["pulse"]["cells"]))
        json.dumps(frames, allow_nan=False)

    def test_uniform_interaction_and_baseline_match_by_seed(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "shield.csv"
            row = shielding.simulate((42, "independent", [1]))[0]
            data = []
            for seed in (0, 1):
                for arm in shielding.CONDITIONS:
                    n = {"independent": 2, "adhesion": 7, "uniform_independent": 1,
                         "uniform_adhesion": 4}.get(arm, 0) if seed == 0 else 0
                    data.append(dict(row, seed=seed, condition=arm, descendants=n, population=n))
            def write(records, path):
                with path.open("w", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=row)
                    writer.writeheader()
                    writer.writerows(records)
            base = Path(d) / "control.csv"
            write([dict(x, descendants=0) for x in data if x["condition"] in
                   shielding.pressures.REPRODUCTION_CONDITIONS], base)
            write(reversed(data), output)
            summary = shielding.report(output, base)[1]
            self.assertIsNone(summary["conditions"]["adhesion"]["fraction_blocked"])
            self.assertEqual(summary["shielding_interaction"]["mean"], 1)
            c = summary["comparisons"]["adhesion_minus_independent"]
            self.assertEqual(c["descendants"]["mean"], 2.5)
            self.assertEqual(c["descendants"]["tied"], 1)
            self.assertEqual(c["change_in_gap"]["mean"], 2.5)
            write(data[1:], output)
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                shielding.report(output)
