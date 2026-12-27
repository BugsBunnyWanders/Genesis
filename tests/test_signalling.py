import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace

import numpy as np

from genesis.world import Rules, World


class SignalTests(unittest.TestCase):
    def test_local_linear_falloff_wrap_no_self_and_bounded_mixing(self):
        from genesis.signals import receive
        # 0 and 1 are 0.75 apart across the seam. 2 lies exactly at range from 0.
        pos = np.array([[0., 0.], [47.25, 0.], [1.5, 0.], [2.75, 1.25]])
        values = np.array([.8, -.4, .6, 1.])
        np.testing.assert_allclose(receive(pos, values, 48), [-.2, .4, 0., 0.])
        # Two equally close neighbours. The mean stays within the emitted range.
        close = np.array([[0., 0.], [.3, 0.], [0., .3]])
        self.assertAlmostEqual(receive(close, np.array([.9, .5, -1.]), 48)[0], -.25)
        order = [2, 0, 3, 1]
        np.testing.assert_allclose(receive(pos[order], values[order], 48), [0., -.2, 0., .4])

    def test_signal_changes_only_the_nearby_receivers_decision(self):
        w = World(42, Rules(founders=3, signalling=True, adhesion=False))
        w.pos[:] = [[1., 2.], [1.75, 2.], [4., 4.]]
        w.genome[:] = 0
        w.memory[0, 0] = 1.
        w.signals.sender[:] = w.signals.receiver[:] = 0
        w.signals.sender[0, 0] = w.signals.receiver[1:, 0] = 10.
        # Silence chooses left. Positive activity in unit 0 switches to right.
        w.learned[:, 0, -1] = 50.
        w.learned[:, 2, 0] = 100.
        before = w.angle.copy()
        w.step()
        np.testing.assert_allclose(w.angle - before, [-.62, .62, -.62])
        stats = w.signals.stats()
        self.assertEqual(stats['signal_decisions'], 3)
        self.assertEqual(stats['signal_received'], 1)
        self.assertEqual(stats['signal_changes'], 1)
        event = w.signals.last
        self.assertEqual((event['cell'], event['muted'], event['turn']), (1, -1, 1))
        self.assertAlmostEqual(event['input'], .5, places=6)
        self.assertEqual(event['senders'], [0])
        np.testing.assert_allclose(event['contributions'], [.5], atol=1e-6)

    def test_previous_memory_prevents_same_tick_relay(self):
        w = World(3, Rules(founders=3, signalling=True, speed=0))
        w.pos[:] = [[1., 1.], [2., 1.], [3., 1.]]
        w.memory[0, 0] = 1
        w.genome[:] = 0
        w.signals.sender[:] = w.signals.receiver[:] = 1
        w.step()
        self.assertTrue(np.all(w.memory[1] > 0))
        np.testing.assert_array_equal(w.memory[[0, 2]], 0)
        w.step()
        self.assertTrue(np.all(w.memory[2] > 0))

    def test_signal_comparison_can_disable_bonds_and_reports_both_outcomes(self):
        cmd = [sys.executable, '-m', 'genesis', '--signalling', '--compare', '--ticks', '200']
        for options in ([], ['--no-adhesion']):
            results = json.loads(subprocess.check_output(cmd + options))
            for stats in results.values():
                self.assertIn('descendants', stats)
                if options:
                    self.assertEqual(stats['formed'], 0)
            self.assertGreater(results['signalling']['signal_changes'], 0)

    def test_local_signals_with_every_pressure_and_no_extra_energy(self):
        rules = Rules(signalling=True, hard_shells=True, hazards='shielded',
                      predation=True, cycling_food=True, founders=3, speed=0,
                      supply=0, cost=0, learning_rate=0)
        w = World(42, rules)
        w.food[:] = 0
        w.pos[:] = [[1., 1.], [1.75, 1.], [1., 2.]]
        initial = w.energy.copy()
        for _ in range(20):
            w.step()
        self.assertGreater(w.signals.stats()['signal_received'], 0)
        np.testing.assert_array_equal(w.energy, initial)
        w.tick = 1000
        w.step()
        self.assertEqual(w.predators.introduced, 4)
        self.assertEqual(w.births + rules.founders - w.deaths, len(w.signals.sender))

    def test_muted_receivers_do_not_perturb_random_streams_or_reward(self):
        rules = Rules(cycling_food=True, sharing_rate=.1, evolve_permeability=True,
                      conditional_sharing=True, bond_tolerance=2.5, hazards="shielded")
        off = World(42, rules)
        on = World(42, replace(rules, signalling=True))
        for _ in range(300):
            on.signals.receiver[:] = 0
            on.step()
            off.step()
        self.assertGreater(on.births, 0)
        self.assertGreater(on.signals.stats()['signal_received'], 0)
        self.assertEqual(on.signals.stats()['signal_changes'], 0)
        self.assertEqual(on.rng.bit_generator.state, off.rng.bit_generator.state)
        for name in ("pos", "velocity", "ids", "genome", "food", "signal", "energy",
                     "strength", "memory", "learned", "trace", "permeability", "sharing_limits"):
            np.testing.assert_array_equal(getattr(on, name), getattr(off, name))
        self.assertEqual(on.bonds, off.bonds)

    def test_inheritance_after_death_mutation_and_extinction(self):
        for mutation in (0, .07):
            w = World(12, Rules(founders=3, signalling=True, mutation=mutation))
            original = [a.copy() for a in (w.signals.sender, w.signals.receiver)]
            w.memory[:] = 1
            w.energy[:] = [0, 12, 13]
            w._renew()
            for previous, new in zip(original, (w.signals.sender, w.signals.receiver)):
                np.testing.assert_array_equal(new[:2], previous[1:])
                if mutation:
                    self.assertFalse(np.array_equal(new[2:], previous[1:]))
                else:
                    np.testing.assert_array_equal(new[2:], previous[1:])
            np.testing.assert_array_equal(w.memory[2:], 0)
            w.energy[:] = 0
            w._renew()
            w.step()
            self.assertEqual(len(w.signals.sender), 0)
            self.assertEqual(len(w.signals.receiver), 0)
            self.assertIsNone(w.signals.last)

    def test_cli_compare_toggles_only_signalling_and_replay_tracks_the_decision(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'paired.html'
            cmd = [sys.executable, '-m', 'genesis', '--seed', '42', '--ticks', '300',
                   '--cycling-food', '--colony-bonds', '--hazards', '--hard-shells',
                   '--evolve-permeability', '--conditional-sharing']
            control = json.loads(subprocess.check_output(cmd))
            active = json.loads(subprocess.check_output(cmd + ['--signalling']))
            paired = json.loads(subprocess.check_output(
                cmd + ['--signalling', '--compare', '--replay', str(path)]))
            self.assertEqual(paired, dict(silent=control, signalling=active))
            run, _ = json.JSONDecoder().raw_decode(
                path.read_text().split('const run = ', 1)[1])
            self.assertEqual(run['frames'][0]['cells'], run['control'][0]['cells'])
            self.assertTrue(active['signal_changes'])
            self.assertEqual(run['frames'][-1]['signal_changes'], active['signal_changes'])
            for previous, current in zip(run['frames'], run['frames'][1:]):
                event = current['signal_event']
                delta = current['signal_changes'] - previous['signal_changes']
                if not event:
                    self.assertEqual(delta, 0)
                    continue
                self.assertEqual(delta, event['changed'])
                self.assertNotEqual(event['turn'], event['muted'])
                self.assertAlmostEqual(sum(event['contributions']), event['input'])
                cells = {row[5]: row for row in previous['cells']}
                self.assertNotIn(event['cell'], event['senders'])
                self.assertTrue(set(event['senders']) <= cells.keys())
                np.testing.assert_allclose(cells[event['cell']][:2], event['position'], atol=1e-5)


class SignalExperimentTests(unittest.TestCase):
    def test_predation_preserves_initial_censuses_and_hunter_founders(self):
        from genesis import signalling
        arms = []
        for name in ('adhesion', 'signalling'):
            task = (42, name, [1000, 1001])
            before, after = signalling.simulate(task, predation=True)
            silent_hunters = signalling.simulate((42, name, [1000]))[0]
            self.assertTrue(silent_hunters.items() <= before.items())
            self.assertEqual(before['introduced'], 0)
            self.assertEqual(after['introduced'], 4)
            self.assertEqual(after['signal_changes'] > 0, name == 'signalling')
            arms.append([after[key] for key in ('initial_speed', 'initial_force', 'initial_turn')])
        self.assertEqual(*arms)

    def test_colony_replay_uses_the_signalling_world(self):
        from genesis.signalling import simulate
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'chain.html'
            cmd = [sys.executable, '-m', 'genesis.reproduction', '--seed', '7',
                   '--condition', 'signalling', '--ticks', '300', '--replay', str(path)]
            row = json.loads(subprocess.check_output(cmd))
            expected = simulate((7, 'signalling', [300]))[0]
            self.assertTrue(row.items() <= expected.items())
            run, _ = json.JSONDecoder().raw_decode(path.read_text().split('const run = ', 1)[1])
            self.assertEqual((run['condition'], run['longest']), ('signalling', expected['longest']))

    def test_census_matches_the_original_control_and_counts_actual_choices(self):
        from genesis import signalling, reproduction
        task = (42, 'adhesion', [100, 500])
        off = signalling.simulate(task)
        original = reproduction.simulate(task)
        for row, old in zip(off, original):
            self.assertTrue(old.items() <= row.items())
            self.assertEqual(row['signal_changes'], 0)
        on = signalling.simulate((42, 'signalling', [100, 500]))
        self.assertEqual(on, signalling.simulate((42, 'signalling', [100, 500])))
        for row in on:
            self.assertGreater(row['signal_changes'], 0)
            self.assertLessEqual(row['signal_changes'], row['signal_received'])
            self.assertLessEqual(row['signal_received'], row['signal_decisions'])

    def test_paired_world_statistics_and_extinction(self):
        from genesis.signalling import report, simulate
        rows = []
        for name in ('adhesion', 'signalling'):
            row = simulate((0, name, [10]))[0]
            for seed, n in enumerate([0, 5] if name == 'adhesion' else [2, 1]):
                rows.append(dict(row, seed=seed, checkpoint=1000, population=n, descendants=n,
                                 longest=2 if name == 'signalling' and seed == 0 else 0))
        rows[2].update(signal_changes=2, signal_received=4)
        rows[3].update(signal_changes=0, signal_received=16)
        rows[0].update(longest_400=2)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'sample.csv'
            def write(data):
                with path.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(data)
            write([rows[0], rows[3], rows[1], rows[2]])
            summary = report(path)[1000]
            off, on = (summary['conditions'][name] for name in ('adhesion', 'signalling'))
            self.assertIsNone(off['change_fraction'])
            self.assertIsNone(off['mean_world_change_fraction'])
            self.assertEqual(on['change_fraction'], .1)
            self.assertEqual(on['mean_world_change_fraction'], .25)
            effects = summary['signalling_minus_adhesion']
            self.assertEqual(effects['descendants']['mean'], -1)
            self.assertEqual(effects['descendants']['n'], 2)
            self.assertEqual(effects['survival']['mean'], .5)
            self.assertEqual(effects['repeated_worlds']['mean'], .5)
            self.assertEqual(effects['repeated_worlds_10']['mean'], 0)
            self.assertEqual(effects['repeated_worlds_400']['mean'], -.5)
            # Seed 0's control was already extinct. Its past contribution stays
            # in the cumulative total, but adds nothing in the next 4,000 ticks.
            late = [dict(r, checkpoint=5000, descendant_ticks=r['descendant_ticks'] +
                         4000 * r['descendants']) for r in rows]
            write(rows + late)
            window = report(path)[5000]['signalling_minus_adhesion']['last_4000']
            self.assertEqual((window['mean'], window['n'], window['more'], window['fewer']),
                             (-1, 2, 1, 1))
            write(rows[:-1])
            with self.assertRaises(ValueError):
                report(path)

    def test_batch_matches_reanalysis(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'data.csv'
            cmd = [sys.executable, '-m', 'genesis.signalling']
            result = subprocess.check_output(cmd + ['--seeds', '2', '--workers', '2',
                                                     '--ticks', '10', '100', '--csv', str(path)])
            self.assertEqual(result, subprocess.check_output(cmd + ['--summarize', str(path)]))
            self.assertEqual(json.loads(result)['100']['conditions']['signalling']['worlds'], 2)

    def test_predation_batch_uses_matched_signalling_baseline(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'predators.csv'
            baseline = Path(folder) / 'baseline.csv'
            cmd = [sys.executable, '-m', 'genesis.signalling_predation']
            args = ['--seeds', '2', '--ticks', '100', '--workers', '2']
            subprocess.check_output([sys.executable, '-m', 'genesis.signalling', *args,
                                     '--csv', str(baseline)])
            result = subprocess.check_output(cmd + args + ['--csv', str(path),
                                                           '--baseline', str(baseline)])
            self.assertEqual(result, subprocess.check_output(cmd + ['--summarize', str(path),
                                                                    '--baseline', str(baseline)]))
            summary = json.loads(result)['100']
            self.assertEqual(summary['conditions']['signalling']['exposed_worlds'], 0)
            effects = summary['signalling_minus_adhesion']
            self.assertEqual(effects['both_exposed']['n'], 0)
            self.assertEqual(effects['change_in_gap']['tied'], 2)

    def test_predation_effect_is_distinct_from_the_change_in_gap(self):
        from genesis import signalling, signalling_predation
        with tempfile.TemporaryDirectory() as folder:
            def write(path, rows):
                with path.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(rows)
            baseline, path = Path(folder) / 'base.csv', Path(folder) / 'hunted.csv'
            base, hunted = [], []
            for arm, start, end in [('adhesion', (20, 10), (10, 0)),
                                    ('signalling', (10, 8), (9, 5))]:
                for seed in range(2):
                    task = (seed, arm, [1])
                    row = signalling.simulate(task)[0]
                    base.append(dict(row, checkpoint=2000, population=start[seed],
                                     descendants=start[seed]))
                    row = signalling.simulate(task, predation=True)[0]
                    n = end[seed]
                    hunted.append(dict(row, checkpoint=2000, population=n, descendants=n,
                                       introduced=4 if n else 0, prey_extinction=0 if n else 901))
            write(baseline, base[::-1])
            write(path, hunted)
            effects = signalling_predation.report(path, baseline)[2000]['signalling_minus_adhesion']
            self.assertEqual(effects['descendants']['mean'], 2)
            self.assertEqual(effects['survival']['mean'], .5)
            self.assertEqual(effects['change_in_gap']['mean'], 8)
            self.assertEqual(effects['both_exposed']['mean'], -1)
            self.assertEqual(effects['both_exposed']['n'], 1)
            self.assertEqual(effects['alive_ticks']['mean'], 550)
            with self.assertRaises(ValueError):
                signalling_predation.report(path, path)
            write(baseline, base[::2])
            with self.assertRaises(ValueError):
                signalling_predation.report(path, baseline)
