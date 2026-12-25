import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis.experiment import pair, summarize
from genesis.world import Rules, World, exchange


class ExchangeTests(unittest.TestCase):
    def test_isolated_pair_is_symmetric_and_conserves_energy(self):
        for endpoints, sign in [([[0, 1]], 1), ([[1, 0]], -1)]:
            energy = np.array([10., 2., 3.])
            flow = exchange(energy, np.array(endpoints), 0.1)
            np.testing.assert_allclose(flow, [sign * 0.8])
            np.testing.assert_allclose(energy, [9.2, 2.8, 3.])
            self.assertAlmostEqual(energy.sum(), 15.)

    def test_equal_reserves_and_zero_rate_are_no_ops(self):
        for amounts, rate in [([2., 2.], 0.1), ([9., 1.], 0.)]:
            energy = np.array(amounts)
            flow = exchange(energy, np.array([[0, 1]]), rate)
            np.testing.assert_array_equal(flow, [0.])
            np.testing.assert_array_equal(energy, amounts)

    def test_no_same_tick_relay_or_order_dependence(self):
        edges = np.array([[0, 1], [1, 2]])
        for order in (edges, edges[::-1]):
            energy = np.array([10., 0., 0.])
            exchange(energy, order, 0.1)
            np.testing.assert_allclose(energy, [9.5, 0.5, 0.])

    def test_high_degree_cell_cannot_overdraw(self):
        edges = np.array([[0, k] for k in range(1, 21)])
        energy = np.zeros(21)
        energy[0] = 8.
        exchange(energy, edges, 0.5)
        self.assertAlmostEqual(energy[0], 4.)
        np.testing.assert_allclose(energy[1:], 0.2)
        self.assertAlmostEqual(energy.sum(), 8.)

    def test_debt_is_preserved_and_cannot_be_donated(self):
        energy = np.array([-0.3, -0.1, 0.4])
        flow = exchange(energy, np.array([[0, 1], [1, 2]]), 0.5)
        np.testing.assert_allclose(flow, [0., -0.1])
        np.testing.assert_allclose(energy, [-0.3, 0., 0.3], atol=1e-12)

    def test_invalid_rate_or_missing_adhesion(self):
        for rate in (-0.01, 0.51, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                Rules(sharing_rate=rate)
        with self.assertRaises(ValueError):
            Rules(adhesion=False, sharing_rate=0.1)


class SharingWorldTests(unittest.TestCase):
    @staticmethod
    def family(rate=0.1):
        w = World(9, Rules(founders=1, speed=0, mutation=0, sharing_rate=rate))
        w.food.fill(0.)
        w.sources.fill(0.)
        w.strength[:] = 1.
        w.energy[:] = 14.
        w._renew()
        w.pos[:] = [[4.7, 4.], [5.3, 4.]]
        return w

    def test_sharing_rescues_before_death_and_does_not_change_reward(self):
        on, off = self.family(), self.family(0.)
        for w in (on, off):
            w.energy[:] = [6., 0.05]
            w.step()
        self.assertEqual(off.ids.tolist(), [0])
        self.assertEqual(on.ids.tolist(), [0, 1])
        self.assertEqual(on.rescued_ids, [1])
        self.assertEqual(on.rescues, 1)
        self.assertAlmostEqual(on.transferred, 0.5935)
        np.testing.assert_allclose(on.energy, [5.3415, 0.5785])
        np.testing.assert_array_equal(on.learned[0], off.learned[0])
        self.assertEqual(on.flows[0][:2], (0, 1))
        on.step()
        self.assertEqual(on.rescued_ids, [])
        self.assertEqual(on.rescues, 1)

    def test_giving_can_delay_division(self):
        on, off = self.family(), self.family(0.)
        for w in (on, off):
            w.energy[:] = [1., 11.5]
            w.food[4, 5] = 1.
            w.step()
        self.assertEqual(off.births, 2)
        self.assertEqual(on.births, 1)
        self.assertEqual(on.deferred_divisions, 1)
        self.assertAlmostEqual(on.energy.sum(), off.energy.sum())
        self.assertEqual(on.flows[0][:2], (1, 0))

    def test_rupture_stops_exchange_before_feeding_and_death(self):
        w = self.family()
        w.energy[:] = [5., 0.05]
        w.pos[1] = [9., 9.]
        w.step()
        self.assertEqual((w.ruptures, w.deaths, w.transferred), (1, 1, 0.))
        self.assertEqual(w.flows, [])
        self.assertEqual(w.rescues, 0)

    def test_insufficient_transfer_cannot_erase_a_deficit(self):
        w = self.family()
        w.energy[:] = [0.165, 0.025]
        w.step()
        self.assertEqual(w.ids.tolist(), [0])
        self.assertAlmostEqual(w.transferred, 0.01)
        self.assertAlmostEqual(w.energy[0], 0.09)
        self.assertEqual(w.rescues, 0)
        self.assertEqual(w.lost_to_death, 1)
        w.step()
        self.assertEqual(w.flows, [])

    def test_splitting_does_not_create_a_second_transfer(self):
        w = self.family()
        w.energy[:] = [13., 10.]
        w.step()
        self.assertEqual(w.births, 2)
        self.assertEqual(len(w.flows), 1)
        self.assertAlmostEqual(w.transferred, 0.3)
        self.assertAlmostEqual(w.energy[0], w.energy[-1])
        self.assertAlmostEqual(w.energy.sum(), 23. - 2 * w.rules.cost)

    def test_no_bonds_means_no_transfers_even_at_contact(self):
        w = self.family()
        w.bonds.clear()
        w.energy[:] = [8., 1.]
        w.step()
        np.testing.assert_allclose(w.energy, [7.935, 0.935])
        self.assertEqual(w.transferred, 0.)

    def test_matched_experiment_keeps_adhesion_in_both_worlds(self):
        off, on = pair((2, 50), sharing_rate=0.1)
        self.assertEqual((off["adhesion"], on["adhesion"]), (1, 1))
        self.assertEqual(off["transferred"], 0.)
        self.assertGreater(on["transferred"], 0.)
        self.assertEqual((off, on), pair((2, 50), sharing_rate=0.1))
        result = summarize([(off, on)])
        self.assertEqual(result["transferred"]["difference"], on["transferred"])

    def test_cli_sharing_replay_tracks_flows_and_controls(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sharing.html"
            raw = subprocess.check_output(
                [sys.executable, "-m", "genesis", "--seed", "2", "--ticks", "50",
                 "--sharing", "--compare", "--replay", str(path)], text=True)
            stats = json.loads(raw)
            run, _ = json.JSONDecoder().raw_decode(path.read_text(encoding="utf8")
                                                    .split("const run = ", 1)[1])
            self.assertEqual(run["sharing_rate"], 0.1)
            self.assertEqual(run["control"][0], run["frames"][0])
            self.assertTrue(any(f["links"] for f in run["control"]))
            self.assertFalse(any(f["flows"] for f in run["control"]))
            first = next(f["tick"] for f in run["frames"] if f["flows"])
            self.assertEqual(run["control"][:first], run["frames"][:first])
            total = 0.
            for prev, current in zip(run["frames"], run["frames"][1:]):
                links = {frozenset((a, b)) for a, b, _ in prev["links"]}
                for a, b, amount in current["flows"]:
                    self.assertIn(frozenset((a, b)), links)
                    self.assertGreater(amount, 0.)
                    total += amount
                self.assertAlmostEqual(current["transferred"], total)
            self.assertAlmostEqual(stats["sharing"]["transferred"], total)
            self.assertEqual(stats["adhesion"]["transferred"], 0.)
