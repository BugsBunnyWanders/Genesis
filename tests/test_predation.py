import csv
from dataclasses import replace
import json
from math import pi
from pathlib import Path
import tempfile
import unittest

import numpy as np

from genesis import physics, predation
from genesis.__main__ import simulate as record
from genesis.colonies import Trial
from genesis.predators import Hunter, Predators
from genesis.world import Rules, World


def hunter(i=0, x=1., y=1., energy=5.):
    return Hunter(i, i, 0, x, y, 0., energy, .5, .8, 2.)


def arena(n=1):
    w = World(17, Rules(size=12, founders=n, predation=True))
    w.tick = Predators.FIRST + 1
    w.pos[:] = [[2. + i, 1.] for i in range(n)]
    w.velocity[:] = 0.
    w.energy[:] = 6.
    p = w.predators
    p.hunters = [hunter()]
    p.introduced = p.peak = 1
    return w, p


def touch(w, pos=None):
    p = w.predators
    p.prepare(w, np.zeros_like(w.velocity))
    if pos is not None:
        w.pos[0] = pos
    p.resolve(w, np.zeros(len(w.bonds), dtype=bool))
    p.finish(w)


class ContactTests(unittest.TestCase):
    def test_disk_must_fit_fully_and_too_large_a_disk_cannot_be_consumed(self):
        for x, radius, captured in [(1.75, .3, True), (1.77, .3, False), (1.5, .61, False)]:
            w, p = arena()
            w.rules = replace(w.rules, radius=radius)
            touch(w, (x, 1.))
            self.assertEqual(p.contacts, 1)
            self.assertEqual(p.captures, int(captured))
            self.assertEqual(p.escapes, int(not captured))
            self.assertEqual(w.energy[0] == 0, captured)

    def test_contact_crosses_periodic_seam_and_pull_is_bounded(self):
        w, p = arena()
        p.hunters[0].x = 11.4
        w.pos[0] = [.4, 1.]
        w.velocity[0] = [50, 50]
        drive = np.zeros_like(w.velocity)
        p.prepare(w, drive)
        self.assertAlmostEqual(np.linalg.norm(drive[0]) * w.rules.drag, 2.)
        w.pos[0] = [.1, 1.]
        p.resolve(w, [])
        p.finish(w)
        self.assertEqual(p.captures, 1)

    def test_detection_is_local_and_does_not_imply_contact(self):
        w, p = arena()
        for x, seen in [(3., 0), (2.8, 1)]:
            w.pos[0, 0] = x
            p.hunters[0] = hunter()
            touch(w)
            self.assertEqual(p.detections, seen)
            self.assertEqual(p.contacts, 0)
            self.assertLess(p.hunters[0].energy, 5.)

    def test_same_disk_cannot_feed_two_mouths_or_be_pulled_twice(self):
        w, p = arena()
        p.hunters = [hunter(1), hunter(0)]
        touch(w, (1.5, 1.))
        self.assertEqual(p.detections, 2)
        self.assertEqual(p.contacts, 1)
        self.assertEqual(p.events[0]["hunter"], 0)
        self.assertAlmostEqual(p.assimilated, 6 * p.YIELD)
        self.assertAlmostEqual(sum(h.energy for h in p.hunters) + p.spent, 10 + p.assimilated)
        w._renew()
        self.assertEqual((w.deaths, w.births), (1, 0))

    def test_labels_do_not_protect_against_swallowing_and_death_drops_links(self):
        for linked in (True, False):
            w, p = arena(2)
            if linked:
                w.bonds = [physics.Bond(0, 1, 1, .9)]
            w.strength[:] = float(linked)
            w.lineage[:] = 0
            w.energy[0] = 13
            touch(w, (1.5, 1.))
            w._renew()
            self.assertEqual((w.births, w.deaths, p.captures), (0, 1, 1))
            self.assertEqual((p.linked_captures, w.lost_to_death), (int(linked), int(linked)))
            self.assertEqual(w.bonds, [])
            self.assertEqual(w.ids.tolist(), [1])

    def test_grip_and_shadow_integration_never_mutate_prey_state(self):
        w, p = arena(2)
        w.bonds = [physics.Bond(0, 1, 1, .2)]
        pos, vel = w.pos.copy(), w.velocity.copy()
        drive = np.zeros_like(vel)
        p.prepare(w, drive)
        np.testing.assert_array_equal(w.pos, pos)
        np.testing.assert_array_equal(w.velocity, vel)
        physics.advance(pos, vel, drive, w.ids, [], w.rules)
        np.testing.assert_array_equal(p.free, pos)
        self.assertFalse(np.shares_memory(w.pos, p.free))

    def test_prevented_and_extra_fits_are_distinct_from_rupture(self):
        for fit in (True, False):
            w, p = arena(2)
            w.bonds = [physics.Bond(0, 1, 1, .2)]
            p.prepare(w, np.zeros_like(w.velocity))
            w.pos[0, 0], p.free[0, 0] = (1.5, 2.) if fit else (2., 1.5)
            p.resolve(w, [True])
            self.assertEqual((p.saved, p.trapped), (int(not fit), int(fit)))
            self.assertEqual(p.contact_ruptures, 1)

    def test_depleted_prey_does_not_feed_a_hunter(self):
        w, p = arena()
        w.energy[0] = -.5
        touch(w, (1.5, 1.))
        self.assertEqual((p.captures, p.assimilated, p.depleted), (0, 0., 1))


class LifecycleTests(unittest.TestCase):
    def test_meal_funds_one_division_and_mutations_only_affect_child(self):
        w, p = arena()
        p.hunters[0].energy = 11.
        touch(w, (1.5, 1.))
        parent, child = p.hunters
        self.assertEqual((p.births, p.max_depth), (1, 1))
        self.assertEqual((child.family, child.depth, child.id), (0, 1, 1))
        self.assertEqual(parent.energy, child.energy)
        self.assertAlmostEqual(2 * parent.energy + p.spent, 11 + 6 * p.YIELD)
        self.assertEqual((parent.speed, parent.turn, parent.force), (.5, .8, 2.))
        self.assertNotEqual((child.speed, child.turn, child.force), (.5, .8, 2.))
        self.assertEqual((parent.digest, child.digest), (p.DIGEST, p.DIGEST))

    def test_digestion_takes_time_and_energy(self):
        w, p = arena()
        touch(w, (1.5, 1.))
        energy = p.hunters[0].energy
        w.energy[:] = 6
        for _ in range(p.DIGEST):
            touch(w)
        self.assertEqual(p.contacts, 1)
        self.assertAlmostEqual(p.hunters[0].energy, energy - p.DIGEST * p.BASAL)
        touch(w)
        self.assertEqual(p.contacts, 2)

    def test_hunters_starve_after_prey_extinction_and_never_respawn(self):
        w, p = arena()
        w.energy[:] = 0.
        w._renew()
        p.hunters[0].energy = .02
        self.assertTrue(w.populated())
        for _ in range(4):
            w.step()
        self.assertFalse(w.populated())
        self.assertEqual((p.deaths, p.births, p.introduced), (1, 0, 1))
        self.assertAlmostEqual(p.spent, .02)

    def test_fixed_sensor_range_does_not_reveal_distant_food_or_prey(self):
        a, p = arena()
        b, q = arena()
        a.pos[0] = [7., 7.]
        b.pos[0] = [6., 6.]
        b.energy[:] = 1000.
        touch(a)
        touch(b)
        self.assertEqual(p.hunters, q.hunters)

    def test_no_point_cells_and_other_pressures_remain_optional(self):
        with self.assertRaises(ValueError):
            Rules(adhesion=False, radius=0, predation=True)
        w = World(42, Rules(predation=True, hard_shells=True, hazards="shielded"))
        w.tick = Predators.FIRST - 1
        w.step()
        self.assertEqual(len(w.predators.hunters), 4)
        self.assertTrue(w.hazards and w.shells)
        w.shells.contacts = 9
        self.assertEqual(w.pressure_stats()["shell_contacts"], 9)
        self.assertEqual(w.pressure_stats()["contacts"], w.predators.contacts)

    def test_turn_is_limited_while_pursuing(self):
        w, p = arena()
        p.hunters[0].angle = pi
        touch(w)
        self.assertAlmostEqual(abs(p.hunters[0].angle - pi), .8)


class StudyTests(unittest.TestCase):
    def test_initial_lottery_does_not_change_the_start_or_prey_random_stream(self):
        a, _ = predation.start(42, "adhesion")
        b = Trial(42, "adhesion")
        self.assertEqual(a.advance(1000), b.advance(1000))
        np.testing.assert_equal(a.world.pos, b.world.pos)
        self.assertFalse(a.world.predators.hunters)
        self.assertEqual(a.world.rng.bit_generator.state, b.world.rng.bit_generator.state)
        first = []
        for name in predation.CONDITIONS:
            w = predation.start(42, name)[0].world
            w.rng.random(len(name))
            state = w.rng.bit_generator.state
            w.tick = Predators.FIRST
            w.predators.prepare(w, np.zeros_like(w.velocity))
            self.assertEqual(state, w.rng.bit_generator.state)
            first.append(w.predators.hunters)
        self.assertTrue(all(h == first[0] for h in first))

    def test_replay_uses_snapshots_and_agrees_with_batch(self):
        trial, _ = predation.start(42, "independent")
        stats, frames = record(42, trial.world.rules, 1100, True)
        r = predation.simulate((42, "independent", [200, 1000, 1100]))[-1]
        self.assertEqual(len(frames[1001]["hunters"]), 4)
        self.assertNotEqual(frames[1001]["hunters"], frames[1002]["hunters"])
        for key in ("contacts", "captures", "predator_births", "descendants", "assimilated"):
            self.assertEqual(stats[key], r[key])
        attempts = [e for f in frames for e in f["attempts"]]
        self.assertEqual(len(attempts), r["contacts"])
        self.assertAlmostEqual(sum(e["eaten"] for e in attempts) * Predators.YIELD, r["assimilated"])
        json.dumps(frames, allow_nan=False)

    def test_archive_matches_by_seed_and_rejects_incomplete_sets(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "predation.csv"
            row = predation.simulate((0, "independent", [5]))[0]
            rows = [dict(row, seed=s, condition=a, population=int(s or a == "independent"),
                         prey_extinction=0 if s or a == "independent" else 4)
                    for s in (0, 1) for a in predation.CONDITIONS]
            def write(records):
                with path.open("w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=row)
                    w.writeheader()
                    w.writerows(records)
            write(reversed(rows))
            r = predation.report(path)[5]
            pair = r["comparisons"]["adhesion_minus_independent"]
            self.assertEqual(pair["alive_ticks"]["mean"], -1.)
            self.assertEqual(pair["survival"]["mean"], -.5)
            write(rows[1:])
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                predation.report(path)
