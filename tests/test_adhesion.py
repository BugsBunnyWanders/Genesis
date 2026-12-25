import unittest

import numpy as np

from genesis import physics
from genesis.experiment import descendants, pair, summarize
from genesis.world import Rules, World


class PhysicsTests(unittest.TestCase):
    def test_contacts_wrap_and_cancel_only_closing_velocity(self):
        pos = np.array([[0.1, 3.], [47.9, 3.]])
        vel = np.array([[-0.5, 0.4], [0.5, -0.3]])
        physics.separate(pos, vel, 48, 0.6)
        np.testing.assert_allclose(pos, [[0.3, 3.], [47.7, 3.]])
        np.testing.assert_allclose(vel, [[0, 0.4], [0, -0.3]])

    def test_coincident_centres_are_resolved(self):
        pos = np.array([[0., 5.], [0., 5.]])
        physics.separate(pos, np.zeros_like(pos), 48, 0.6)
        delta = physics.displacement(pos[1] - pos[0], 48)
        self.assertAlmostEqual(np.linalg.norm(delta), 0.6)

    def test_head_on_disks_cannot_swap_places(self):
        rules = Rules(speed=2.0)
        pos = np.array([[4., 4.], [5., 4.]])
        drive = np.array([[2., 0.], [-2., 0.]])
        physics.advance(pos, drive.copy(), drive, np.arange(2), [], rules)
        self.assertAlmostEqual(pos[1, 0] - pos[0, 0], 2 * rules.radius)

    def test_wrapped_spring_pulls_equally_and_breaks_under_strain(self):
        ids = np.array([3, 8])
        bonds = [physics.Bond(3, 8, 1, 0.9)]
        pos = np.array([[47.5, 10.], [0.4, 10.]])
        vel = np.zeros_like(pos)
        broken = physics.advance(pos, vel, np.zeros_like(pos), ids, bonds, Rules())
        self.assertFalse(broken[0])
        self.assertGreater(pos[0, 0], 47.5)
        np.testing.assert_allclose(vel.sum(axis=0), [0., 0.], atol=1e-12)
        pos[1, 0] = 3.
        vel.fill(0.)
        broken = physics.advance(pos, vel, np.zeros_like(pos), ids, bonds, Rules())
        self.assertTrue(broken[0])
        np.testing.assert_array_equal(vel, 0.)

    def test_real_components_only(self):
        links = [physics.Bond(a, b, 1, 1.) for a, b in [(1, 5), (6, 7), (5, 9)]]
        self.assertEqual(sorted(physics.group_sizes(links)), [2, 3])
        self.assertEqual(physics.group_sizes([]), [])

    def test_invalid_mechanics_rejected(self):
        for invalid in (dict(radius=-1), dict(radius=0), dict(damping=-1),
                        dict(stiffness=0), dict(drag=0)):
            with self.assertRaises(ValueError):
                Rules(**invalid)


class AdhesionTests(unittest.TestCase):
    @staticmethod
    def family(adhesion=True, strength=1.):
        w = World(9, Rules(founders=1, speed=0, mutation=0, adhesion=adhesion))
        w.food.fill(0)
        w.sources.fill(0)
        w.strength[:] = strength
        w.energy[:] = 14
        w._renew()
        return w

    def test_adhesion_is_inherited_only_at_division(self):
        w = self.family()
        np.testing.assert_array_equal(w.ids, [0, 1])
        np.testing.assert_array_equal(w.parent, [-1, 0])
        np.testing.assert_array_equal(w.strength, [1., 1.])
        self.assertEqual(w.bonds, [physics.Bond(0, 1, 0, 1.)])
        self.assertEqual(self.family(adhesion=False).bonds, [])
        self.assertEqual(self.family(strength=0.).bonds, [])
        w.pos[1] = w.pos[0] + [2., 0.]
        w.step()
        self.assertEqual(w.ruptures, 1)
        self.assertEqual(w.ended_bond_ticks, 1)
        w.pos[1] = w.pos[0]
        w.step()
        self.assertEqual(w.bonds, [])

    def test_bonds_supply_neither_energy_nor_reward(self):
        on, off = self.family(), self.family(adhesion=False)
        for w in (on, off):
            w.energy[:] = [10., 0.2]
            w.step()
            np.testing.assert_allclose(w.energy, [9.935, 0.135])
        np.testing.assert_array_equal(on.learned, off.learned)
        self.assertEqual(on.stats()["oldest_bond"], 1)
        on.energy[1] = 0.05
        on.step()
        self.assertEqual(on.stats()["lost_to_death"], 1)
        self.assertEqual(on.stats()["mean_ended_lifetime"], 2.)
        self.assertEqual(on.bonds, [])
        self.assertAlmostEqual(on.energy[0], 9.87)

    def test_compaction_keeps_links_and_never_reuses_dead_ids(self):
        w = World(11, Rules(founders=3, speed=0, mutation=0))
        w.strength[:] = 1.
        w.energy[:] = [1., 14., 3.]
        w._renew()
        w.energy[:] = [0., 4., 14., 6.]
        w._renew()
        np.testing.assert_array_equal(w.ids, [1, 2, 3, 4])
        np.testing.assert_array_equal(w.parent, [-1, -1, 1, 2])
        self.assertEqual([(b.parent, b.child) for b in w.bonds], [(1, 3), (2, 4)])
        np.testing.assert_array_equal(physics.bond_rows(w.ids, w.bonds), [[0, 2], [1, 3]])
        w.energy[0] = 0
        w._renew()
        self.assertEqual(w.bonds, [physics.Bond(2, 4, 0, 1.)])
        self.assertEqual(w.lost_to_death, 1)

    def test_paired_worlds_match_until_bonds_act(self):
        on, off = (World(42, Rules(adhesion=value, mutation=0)) for value in [True, False])
        for w in (on, off):
            w.strength[0] = 1.
            w.energy[0] = 13.
        for tick in range(2):
            for field in ("pos", "velocity", "genome", "strength", "learned", "energy", "food"):
                np.testing.assert_array_equal(getattr(on, field), getattr(off, field))
            self.assertFalse(off.bonds)
            if tick == 0:
                on.step()
                off.step()
        self.assertTrue(on.bonds)
        self.assertEqual(on.trait_rng.bit_generator.state, off.trait_rng.bit_generator.state)
        self.assertEqual(on.rng.bit_generator.state, off.rng.bit_generator.state)

    def test_child_mutation_is_bounded_and_does_not_alter_parent(self):
        w = World(3, Rules(founders=16))
        w.energy[:] = 12.
        w._renew()
        np.testing.assert_array_equal(w.strength[:16], w.founder_strength)
        self.assertTrue(np.any(w.strength[16:] != w.founder_strength))
        self.assertTrue(np.all((w.strength >= 0) & (w.strength <= 1)))
        self.assertEqual(descendants(w), (1., 1.))
        w.energy[:] = 0
        w._renew()
        self.assertEqual(descendants(w), (0., 0.))
        self.assertEqual(w.stats()["formed"], w.ruptures + w.lost_to_death)

    def test_short_control_experiment_has_zero_contrast_before_births(self):
        results = summarize([pair((0, 2)), pair((1, 2))])
        self.assertEqual(results["family_gap"]["interval"], [0., 0.])
        self.assertEqual(results["population"]["difference"], 0.)
