import unittest

import numpy as np

from genesis.world import Rules, World, diffuse, feed


class EnvironmentTests(unittest.TestCase):
    def test_periodic_diffusion_conserves_signal_without_decay(self):
        field = np.zeros((6, 6))
        field[0, 0] = 1.0
        result = diffuse(field, 0.2, 0)
        self.assertAlmostEqual(result.sum(), 1.0)
        self.assertAlmostEqual(result[-1, 0], 0.2)
        self.assertAlmostEqual(result[0, -1], 0.2)

    def test_unstable_diffusion_rejected(self):
        with self.assertRaises(ValueError):
            Rules(diffusion=0.3)

    def test_contested_food_is_shared(self):
        food = np.array([[0.5, 4.0]])
        intake = feed(food, np.array([[0.1, 0.1], [1.5, 0.5], [0.2, 0.2]]))
        np.testing.assert_allclose(intake, [0.25, 1, 0.25])
        np.testing.assert_allclose(food, [[0, 3]])

    def test_distant_food_is_not_directly_visible(self):
        w = World(rules=Rules(founders=1))
        w.pos[0] = [10, 10]
        original = w.sense()
        w.food[25, 25] = 100
        w.signal[25, 25] = 100
        np.testing.assert_array_equal(w.sense(), original)


class PopulationTests(unittest.TestCase):
    def test_reproducibility(self):
        a, b = World(7), World(7)
        for _ in range(120):
            a.step()
            b.step()
        np.testing.assert_array_equal(a.pos, b.pos)
        np.testing.assert_array_equal(a.genome, b.genome)
        self.assertEqual(a.stats(), b.stats())

    def test_lifetime_learning_can_be_disabled(self):
        learner = World()
        frozen = World(rules=Rules(learning_rate=0))
        original = learner.genome.copy()
        learner.step()
        frozen.step()
        self.assertTrue(learner.learned.any())
        self.assertFalse(frozen.learned.any())
        np.testing.assert_array_equal(learner.genome, original)

    def test_division_conserves_energy_and_resets_child_learning(self):
        w = World(rules=Rules(founders=1, mutation=0))
        w.learned[:] = w.trace[:] = w.memory[:] = 1
        w.energy[:] = 14
        w._renew()
        np.testing.assert_array_equal(w.energy, [7, 7])
        np.testing.assert_array_equal(w.genome[1], w.genome[0])
        np.testing.assert_array_equal(w.depth, [0, 1])
        for state in (w.learned, w.memory, w.trace):
            self.assertTrue(state[0].all())
            self.assertFalse(state[1].any())

    def test_mutation_only_changes_child(self):
        w = World(rules=Rules(founders=2))
        inherited = w.genome[1].copy()
        w.energy[:] = [-0.1, 13]
        w._renew()
        np.testing.assert_array_equal(w.genome[0], inherited)
        self.assertFalse(np.array_equal(w.genome[1], inherited))
        np.testing.assert_array_equal(w.lineage, [1, 1])
        self.assertEqual((w.deaths, w.births), (1, 1))

    def test_extinction_is_stable(self):
        w = World(rules=Rules(cost=100))
        w.step()
        w.step()
        self.assertEqual(len(w.energy), 0)
        self.assertEqual(w.deaths, w.rules.founders)

    def test_population_accounting_and_bounds(self):
        w = World()
        for _ in range(250):
            w.step()
            self.assertEqual(len(w.energy), w.rules.founders + w.births - w.deaths)
            self.assertTrue(np.all((w.pos >= 0) & (w.pos < w.rules.size)))
            self.assertTrue(np.all(w.food >= 0))
            self.assertTrue(np.all(w.energy > 0))
        self.assertGreater(w.births, 0)
        self.assertGreater(w.deaths, 0)
