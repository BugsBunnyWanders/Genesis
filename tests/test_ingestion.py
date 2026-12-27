import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis.physics import Bond
from genesis.predators import Hunter, Predators
from genesis.world import Rules, World
from genesis import ingestion_predation as study


def arena(xs, radius=.56, physical=True, bonds=(), hunter_x=0.):
    rules = Rules(size=12, founders=len(xs), predation=True, physical_ingestion=physical,
                  mouth_radius=radius, bond_tolerance=2.5)
    w = World(23, rules)
    w.tick = Predators.FIRST + 1
    w.pos[:, 0] = xs
    w.pos[:, 1] = 5.
    w.bonds = list(bonds)
    w.energy[:] = 6.
    p = w.predators
    h = Hunter(0, 0, 0, hunter_x, 5., 0., 5., .5, .8, 2.)
    p.hunters = [h]
    p.attempts = [(h, 0)]
    p.free = None
    return w, p, h


def resolve(w, mask=None):
    broken = np.zeros(len(w.bonds), dtype=bool) if mask is None else mask
    p = w.predators
    p.resolve(w, broken)
    if broken.any():
        w._drop_bonds(broken)
    p.finish(w)
    return p.events[0]


class StudyTests(unittest.TestCase):
    def test_replay_compares_only_ingestion(self):
        cmd = [sys.executable, "-m", "genesis", "--ticks", "10", "--predators",
               "--motion-sensing", "--signalling", "--full-learning", "--mouth-radius", ".75"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "demo.html"
            result = json.loads(subprocess.check_output(cmd + ["--compare-ingestion",
                                                               "--replay", str(path)]))
            self.assertEqual(result["legacy"], json.loads(subprocess.check_output(cmd)))
            self.assertEqual(result["physical"],
                             json.loads(subprocess.check_output(cmd + ["--physical-ingestion"])))
            run = json.JSONDecoder().raw_decode(path.read_text().split("const run = ", 1)[1])[0]
            self.assertEqual(run["predation"]["mouth"], .75)
            self.assertTrue(run["predation"]["physical"] and run["compare_ingestion"])
            self.assertEqual(run["frames"][-1]["cells"], run["control"][-1]["cells"])
        for args in (["--physical-ingestion"], ["--mouth-radius", ".75"],
                     ["--predators", "--mouth-radius", "nan"]):
            self.assertEqual(subprocess.run(cmd[:3] + args, capture_output=True).returncode, 2)

    def test_analysis_round_trip_and_missing_arm(self):
        cmd = [sys.executable, "-m", "genesis.ingestion_predation"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            output = subprocess.check_output(cmd + ["--seeds", "1", "--ticks", "3", "--csv", str(path)])
            self.assertEqual(output, subprocess.check_output(cmd + ["--summarize", str(path)]))
            path.write_text("\n".join(path.read_text().splitlines()[:-1]))
            with self.assertRaises(ValueError):
                study.report(path)

    def test_founder_gap_is_per_founder_including_extinct_families(self):
        row = {"descendants": 60, "marked_3": 6, "marked_30": 45}
        self.assertEqual(study.family_gap(row, "adhesion"), 1)
        self.assertAlmostEqual(study.family_gap(row, "rare"), 2 - 54 / 57)
        self.assertEqual(study.family_gap(dict(descendants=0, marked_3=0), "rare"), 0.)

    def test_ingestion_effect_compares_the_change_in_the_paired_gap(self):
        # A larger population in both physical worlds can mask a loss to adhesion.
        def row(n):
            return dict(descendants=n, population=n, marked_30=n // 2,
                        successful=0, longest=0, active_depth=0)

        worlds = {1: {"legacy_standard_independent": row(10), "legacy_standard_adhesion": row(18),
                      "physical_standard_independent": row(18), "physical_standard_adhesion": row(20)},
                  2: {name: row(0) for name in study.CONDITIONS}}
        result = study.compare(worlds, "standard", "adhesion")
        self.assertEqual(result["legacy"]["descendants"]["mean"], 4)
        self.assertEqual(result["physical"]["descendants"]["mean"], 1)
        self.assertEqual(result["change_in_gap"]["descendants"]["mean"], -3)
        self.assertEqual(result["change_in_gap"]["descendants"]["tied"], 1)

    def test_same_founders_environment_and_controller(self):
        self.assertEqual(len(study.CONDITIONS), 18)
        base, order = study.start(8, "legacy_standard_adhesion")
        from genesis.colonies import Trial
        previous = Trial(8, "signalling", predation=True, motion_sensing=True, full_learning=True)
        self.assertEqual(base.world.rules, previous.world.rules)
        for name in study.CONDITIONS:
            trial, labels = study.start(8, name)
            w = trial.world
            np.testing.assert_array_equal(labels, order)
            np.testing.assert_array_equal(w.genome, base.world.genome)
            np.testing.assert_array_equal(w.pos, base.world.pos)
            np.testing.assert_array_equal(w.strength[labels],
                                          [.8]*(3 if name.endswith("rare") else 30)
                                          + [0.]*(57 if name.endswith("rare") else 30))
            self.assertEqual(w.rules.adhesion, not name.endswith("independent"))
            self.assertTrue(w.rules.signalling and w.rules.motion_sensing and w.rules.full_learning)
            self.assertFalse(w.rules.injury or w.rules.sharing_rate)

    def test_legacy_reproduces_previous_controller_trial(self):
        from genesis import controller_predation
        old, = controller_predation.simulate((3, "plastic_signalling", [1010]))
        new, = study.simulate((3, "legacy_standard_adhesion", [1010]))
        for key in old.keys() - {"condition"}:
            self.assertEqual(old[key], new[key], key)


class JawTests(unittest.TestCase):
    def test_radius_and_physical_mode_require_valid_predation(self):
        for options in [dict(physical_ingestion=True), dict(mouth_radius=.9),
                        *(dict(predation=True, mouth_radius=x) for x in (0., -1., np.nan, np.inf, 24.))]:
            with self.assertRaises(ValueError):
                Rules(**options)

    def test_clear_jaw_has_the_same_outcome_and_energy_as_original(self):
        for radius, caught in ((.45, False), (.56, True), (.75, True)):
            for physical in (True, False):
                w, p, h = arena([.2], radius, physical)
                event = resolve(w)
                self.assertEqual(event["fits"], caught)
                self.assertEqual(p.captures, int(caught))
                self.assertEqual(h.energy, 5 + 6 * p.YIELD * caught)
                self.assertEqual(h.digest, p.DIGEST if caught else 0)

    def test_straddling_disk_blocks_even_when_unrelated_and_unbonded(self):
        old, _, _ = arena([0., .65], physical=False)
        self.assertEqual(resolve(old)["eaten"], 6)
        w, p, h = arena([0., .65])
        event = resolve(w)
        self.assertTrue(event['fits'])
        self.assertEqual(event['closure'], 'disk')
        self.assertEqual(event['eaten'], 0)
        self.assertEqual(p.captures, 0)
        self.assertEqual(w.energy.tolist(), [6., 6.])
        self.assertGreater(p.spent, 0)
        self.assertAlmostEqual(h.energy + p.spent, 5.)
        drive = np.zeros_like(w.pos)
        p.prepare(w, drive)
        self.assertFalse(p.attempts)
        self.assertEqual(p.closure_stats()['reopen_ticks'], 1)
        p.prepare(w, drive)
        self.assertTrue(p.attempts)

    def test_force_can_sever_a_stretched_link_but_not_a_stronger_one(self):
        for strength, caught in ((.4, True), (.9, False)):
            w, p, h = arena([.05, 11.05], bonds=[Bond(0, 1, 0, strength)])
            event = resolve(w)
            self.assertEqual(event['closure'], 'closed' if caught else 'bond')
            self.assertAlmostEqual(event['load'], min(h.force, 4*(1.5*strength - .4)))
            self.assertEqual(len(w.bonds), int(not caught))
            self.assertEqual(p.closure_stats()['jaw_ruptures'], int(caught))
            self.assertEqual(w.energy.tolist(), [0. if caught else 6., 6.])
            self.assertAlmostEqual(5 + p.assimilated - p.spent, h.energy)

    def test_intact_tethers_share_one_force_budget_and_broken_ones_do_not_resist(self):
        bonds = [Bond(0, 1, 0, .5), Bond(0, 2, 0, .5)]
        w, p, h = arena([0., 1., 11.], bonds=bonds)
        self.assertEqual(resolve(w)['closure'], 'bond')
        self.assertEqual(w.bonds, bonds)
        w, p, h = arena([0., 1., 11.], bonds=bonds)
        self.assertEqual(resolve(w, np.array([True, False]))['closure'], 'closed')
        self.assertEqual((p.contact_ruptures, p.closure_stats()['jaw_ruptures']), (1, 1))
        self.assertEqual(w.ruptures, 2)

    def test_larger_opening_can_engulf_an_intact_pair_across_the_seam(self):
        w, p, h = arena([.31, 11.69], .75, bonds=[Bond(0, 1, 0, .9)])
        e = resolve(w)
        self.assertEqual(e['swallowed'], [0, 1])
        self.assertEqual(e['eaten'], 12)
        self.assertAlmostEqual(p.assimilated, 12 * p.YIELD)
        self.assertEqual(p.closure_stats()['extra_cells'], 1)
        self.assertEqual(p.captures, 1)
        w._renew()
        self.assertEqual((w.deaths, w.lost_to_death), (2, 1))

    def test_overlapping_mouths_cannot_claim_the_same_meal_twice(self):
        w, p, h = arena([.31, 11.69], .75)
        other = Hunter(1, 1, 0, 0., 5., 0., 5., .5, .8, 2.)
        p.hunters.append(other)
        p.attempts.insert(0, (other, 1))
        resolve(w)
        self.assertEqual((p.captures, p.closure_stats()['contested']), (1, 1))
        self.assertAlmostEqual(p.assimilated, 12 * p.YIELD)
        self.assertEqual(h.digest, p.DIGEST)
        self.assertEqual(other.digest, 0)

    def test_neighbouring_cells_outside_the_rim_do_not_prevent_a_meal(self):
        w, p, h = arena([0., .9, 1.6], bonds=[Bond(1, 2, 0, .9)])
        self.assertEqual(resolve(w)['swallowed'], [0])
        self.assertEqual(w.energy.tolist(), [0., 6., 6.])
        self.assertEqual(p.spent, 0.)

    def test_an_outside_segment_can_cross_the_aperture(self):
        w, p, h = arena([0., .87, 11.13], bonds=[Bond(1, 2, 0, 1.)])
        h.force = 1.
        event = resolve(w)
        self.assertFalse(event["linked"])
        self.assertEqual(event["closure"], "bond")
        self.assertEqual(p.bond_blocks, 1)
        self.assertEqual(p.linked_blocks, 0)

    def test_depleted_cells_never_pay_out_or_reduce_a_meal(self):
        for energies, gain, depleted in (([-1., 4.], 4., 0), ([-1., 0.], 0., 1)):
            w, p, h = arena([.31, 11.69], .75)
            w.energy[:] = energies
            event = resolve(w)
            self.assertEqual(event["eaten"], gain)
            self.assertEqual(p.depleted, depleted)
            self.assertEqual(p.extra_cells, 0)
            self.assertAlmostEqual(h.energy, 5 + gain*p.YIELD)
            self.assertTrue((w.energy <= 0).all())

    def test_a_valid_fit_can_close_at_exact_rim_tangency(self):
        w, p, h = arena([.25, .85], .55)
        w.pos[1, 0] = w.rules.radius + w.rules.mouth_radius
        self.assertEqual(resolve(w)["swallowed"], [0])

    def test_recording_does_not_change_a_tethered_meal(self):
        for record in (True, False):
            w, p, h = arena([.05, 11.05], bonds=[Bond(0, 1, 0, .4)])
            p.record = record
            event = resolve(w)
            self.assertEqual("tethers" in event, record)
            self.assertEqual(event["cuts"], [[0, 1]])
            self.assertEqual(event["swallowed"], [0])
            self.assertEqual(p.captures, 1)
            json.dumps(event)
