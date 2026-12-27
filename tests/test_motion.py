import csv
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis.world import Rules, World


class MotionTests(unittest.TestCase):
    def test_direction_range_wrapping_stationary_sources_and_no_self(self):
        from genesis.motion import read, RANGE
        # Observer faces east. The first source is directly left across the seam.
        positions = np.array([[0., 0.], [0., 48 - RANGE / 2], [0., RANGE], [1., 0.]])
        speed = np.array([.8, .6, .9, 0.])
        np.testing.assert_allclose(read(positions, np.array([0.]), speed, 48),
                                   [[np.tanh(.3), 0.]])
        np.testing.assert_allclose(read(positions, np.array([np.pi]), speed, 48),
                                   [[0., np.tanh(.3)]], atol=1e-12)
        # Front and rear contribute equally to both sides. Crowds saturate.
        positions[1] = [.5 * RANGE, 0.]
        np.testing.assert_allclose(read(positions, np.array([0.]), speed, 48),
                                   [[np.tanh(.15)] * 2])
        self.assertTrue(np.all(read(positions, np.zeros(4), speed * 100, 48) <= 1))

    def test_last_completed_step_only_and_no_phantom_motion_at_birth(self):
        w = World(42, Rules(founders=2, motion_sensing=True, mutation=0))
        w.pos[:] = [[0., 0.], [1., 0.]]
        w.angle[:] = np.pi
        w.velocity[:] = [-.6, 0.]
        w.step()
        self.assertEqual(w.motion.stats()['motion_received'], 0)
        self.assertTrue(np.all((w.motion.speed > .1) & (w.motion.speed < 1)))
        w.step()
        self.assertGreater(w.motion.stats()['motion_received'], 0)
        original = w.motion.weights.copy()
        w.energy[:] = [0., 13.]
        w._renew()
        np.testing.assert_array_equal(w.motion.weights, original[[1, 1]])
        self.assertEqual(w.motion.speed[-1], 0)
        w.energy[:] = 0
        w._renew()
        self.assertEqual(len(w.motion.weights), 0)
        self.assertEqual(len(w.motion.speed), 0)

    def test_moving_hunter_and_cell_give_identical_input_then_digesting_is_quiet(self):
        from genesis.predators import Hunter
        w = World(42, Rules(founders=1, predation=True, speed=0, motion_sensing=True))
        w.pos[:] = [[10., 10.]]
        w.angle[:] = 0
        h = Hunter(0, 0, 0, 10., 7.9, np.pi/2, 6., .5, 1., 2.)
        w.predators.hunters = [h]
        # In sensing range but outside pursuit range. Give it an actual movement.
        w.step()
        self.assertEqual(w.motion.stats()['motion_received'], 0)
        neighbour = World(42, Rules(founders=2, motion_sensing=True))
        neighbour.pos[:] = [[10., 10.], [h.x, h.y]]
        neighbour.angle[0] = w.angle[0]
        neighbour.motion.speed[1] = .5
        self.assertTrue(np.any(w.motion.sense(w)))
        np.testing.assert_allclose(w.motion.sense(w)[0], neighbour.motion.sense(neighbour)[0])
        h.digest = 3
        w.step()
        self.assertEqual(w.motion.stats()['motion_received'], 1)
        np.testing.assert_array_equal(w.motion.sense(w), 0)

    def test_motion_changes_a_turn_even_when_signals_are_muted(self):
        for signalling in (False, True):
            w = World(42, Rules(founders=2, motion_sensing=True, signalling=signalling))
            w.pos[:] = [[10., 10.], [10., 9.]]
            w.angle[:] = 0
            w.genome[:] = 0
            w.learned[:, 0, -1] = 50
            w.learned[:, 2, 0] = 100
            w.motion.speed[:] = [0, .6]
            w.motion.weights[:] = 0
            w.motion.weights[0, 0, 0] = 10
            w.step()
            self.assertAlmostEqual(w.angle[0], .62)
            self.assertEqual(w.motion.stats()['motion_changes'], 1)
            if signalling:
                self.assertEqual(w.signals.stats()['signal_changes'], 0)

    def test_zero_sensitivity_preserves_previous_trajectory_and_inheritance_mutates(self):
        rules = Rules(signalling=True, predation=True, cycling_food=True, bond_tolerance=2.5)
        original = World(7, rules)
        new = World(7, replace(rules, motion_sensing=True))
        for _ in range(200):
            new.motion.weights[:] = 0
            original.step()
            new.step()
        self.assertGreater(new.births, 0)
        for key in ('pos', 'ids', 'velocity', 'memory', 'genome', 'learned', 'energy', 'food'):
            np.testing.assert_array_equal(getattr(original, key), getattr(new, key))
        self.assertEqual(original.rng.bit_generator.state, new.rng.bit_generator.state)
        self.assertEqual(original.signals.stats(), new.signals.stats())
        self.assertEqual(new.motion.stats()['motion_changes'], 0)
        new.energy[0] = 13
        new._renew()
        self.assertTrue(np.any(new.motion.weights[-1]))

    def test_batch_records_both_sensors_in_their_respective_worlds(self):
        from genesis import signalling
        for name in ('adhesion', 'signalling'):
            row = signalling.simulate((42, name, [200]), predation=True, motion_sensing=True)[0]
            self.assertGreater(row['motion_changes'], 0)
            self.assertLessEqual(row['motion_changes'], row['motion_received'])
            self.assertLessEqual(row['motion_received'], row['motion_decisions'])
            self.assertEqual(row['signal_decisions'] > 0, name == 'signalling')

    def test_motion_and_signal_counterfactuals_are_separate(self):
        from copy import deepcopy
        from genesis import brain
        w = World(7, Rules(motion_sensing=True, signalling=True))
        rng = deepcopy(w.rng)
        values = np.random.default_rng(31)
        signal, motion = values.normal(size=(2, len(w.ids), brain.HIDDEN))
        def decide(s, m):
            return brain.decide_with_controls(w.genome, w.memory, w.learned, w.sense(),
                                              deepcopy(rng), s, m)
        turns, _, _, muted, blind = decide(signal, motion)
        np.testing.assert_array_equal(muted, decide(None, motion)[0])
        np.testing.assert_array_equal(blind, decide(signal, None)[0])
        self.assertTrue(np.any(muted != turns))
        self.assertTrue(np.any(blind != turns))


class MotionExperimentTests(unittest.TestCase):
    def test_standalone_sensor_comparison_turns_off_only_motion(self):
        cmd = [sys.executable, '-m', 'genesis', '--ticks', '100', '--no-adhesion',
               '--cycling-food', '--predators']
        control = json.loads(subprocess.check_output(cmd))
        pair = json.loads(subprocess.check_output(cmd + ['--motion-sensing', '--compare']))
        self.assertEqual(pair['no_motion_sensing'], control)
        self.assertGreater(pair['motion_sensing']['motion_changes'], 0)
        self.assertNotIn('signal_changes', pair['motion_sensing'])

    def test_silent_control_matches_with_receivers_zeroed_during_predation(self):
        rules = Rules(motion_sensing=True, predation=True, cycling_food=True, bond_tolerance=2.5)
        silent = World(7, rules)
        on = World(7, replace(rules, signalling=True))
        silent.tick = on.tick = 1000
        for _ in range(100):
            on.signals.receiver.fill(0)
            silent.step()
            on.step()
        self.assertEqual(on.predators.introduced, 4)
        self.assertGreater(on.signals.received, 0)
        self.assertEqual(on.signals.changes, 0)
        self.assertEqual(silent.motion.stats(), on.motion.stats())
        self.assertEqual(silent.predators.stats(), on.predators.stats())
        np.testing.assert_array_equal(silent.pos, on.pos)
        np.testing.assert_array_equal(silent.motion.weights, on.motion.weights)
        np.testing.assert_array_equal(silent.memory, on.memory)

    def test_comparison_keeps_motion_in_both_panels_and_records_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'motion.html'
            cmd = [sys.executable, '-m', 'genesis', '--seed', '7', '--ticks', '200',
                   '--predators', '--cycling-food', '--colony-bonds', '--motion-sensing']
            control = json.loads(subprocess.check_output(cmd))
            paired = json.loads(subprocess.check_output(
                cmd + ['--signalling', '--compare', '--replay', str(path)]))
            self.assertEqual(control, paired['silent'])
            run = json.JSONDecoder().raw_decode(path.read_text().split('const run = ', 1)[1])[0]
            self.assertEqual(run['motion']['range'], 2.5)
            for panel, name in [('control', 'silent'), ('frames', 'signalling')]:
                frames = run[panel]
                self.assertGreater(paired[name]['motion_changes'], 0)
                self.assertEqual(paired[name]['motion_changes'], frames[-1]['motion_changes'])
                self.assertIsNone(frames[0]['motion_event'])
                for before, after in zip(frames, frames[1:]):
                    event = after['motion_event']
                    self.assertEqual(after['motion_changes'] > before['motion_changes'], bool(event))
                    if event:
                        self.assertNotEqual(event['blind'], event['turn'])
                        self.assertTrue(0 < max(event['inputs']) <= 1)
                        pos = next(c[:2] for c in before['cells'] if c[5] == event['cell'])
                        np.testing.assert_allclose(event['position'], pos, atol=.001)

    def test_motion_predation_batch_compares_correct_arms_and_baseline(self):
        from genesis import motion_predation
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'motion.csv'
            baseline = Path(folder) / 'plain.csv'
            opts = ['--seeds', '2', '--ticks', '100', '--workers', '2']
            cmd = [sys.executable, '-m', 'genesis.motion_predation']
            subprocess.check_output([sys.executable, '-m', 'genesis.signalling_predation',
                                     *opts, '--csv', str(baseline)])
            raw = subprocess.check_output(cmd + opts + ['--csv', str(path), '--baseline', str(baseline)])
            self.assertEqual(raw, subprocess.check_output(cmd + ['--summarize', str(path),
                                                                 '--baseline', str(baseline)]))
            results = json.loads(raw)['100']
            for arm in results['conditions'].values():
                self.assertGreater(arm['motion_changes'], 0)
                self.assertAlmostEqual(arm['motion_change_fraction'],
                                       arm['motion_changes'] / arm['motion_received'])
            def gaps(file):
                with file.open() as stream:
                    rows = list(csv.DictReader(stream))
                return [int(rows[i+1]['descendants']) - int(rows[i]['descendants']) for i in (0, 2)]
            self.assertEqual(results['signalling_minus_adhesion']['change_in_gap']['mean'],
                             (sum(gaps(path)) - sum(gaps(baseline))) / 2)
            with self.assertRaises(ValueError):
                motion_predation.report(path, path)
            with self.assertRaises(ValueError):
                motion_predation.report(baseline)
