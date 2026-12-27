import csv
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from genesis import brain, signalling
from genesis.predators import Hunter
from genesis.world import Rules, World


class CapacityTests(unittest.TestCase):
    def test_width_is_local_and_preserves_common_weights_and_draws(self):
        rules = Rules(founders=3, motion_sensing=True, signalling=True)
        for width in (8, 16):
            base = World(12, rules)
            wide = World(12, replace(rules, hidden=width))
            for division in (False, True):
                if division:
                    for w in (base, wide):
                        w.energy[:] = [13., 0., 13.]
                        w._renew()
                    self.assertTrue(np.any(wide.genome[-1] != wide.genome[1]))
                self.assertEqual(base.rng.bit_generator.state, wide.rng.bit_generator.state)
                for key in ('pos', 'angle', 'sources', 'strength', 'ids'):
                    np.testing.assert_array_equal(getattr(base, key), getattr(wide, key))
                enc, head = brain.unpack(wide.genome, width)
                old_enc, old_head = brain.unpack(base.genome, 4)
                np.testing.assert_array_equal(enc[:, :4, [0, 1, 2, 3, 4, 5, 6, -1]], old_enc)
                np.testing.assert_array_equal(head[:, :, [0, 1, 2, 3, -1]], old_head)
                np.testing.assert_array_equal(wide.signals.sender[:, :4], base.signals.sender)
                np.testing.assert_array_equal(wide.signals.receiver[:, :4], base.signals.receiver)
                np.testing.assert_array_equal(wide.motion.weights[:, :4], base.motion.weights)
            wide.step()
            self.assertEqual(wide.learned.shape, (4, 3, width + 1))
            self.assertEqual(wide.memory.shape, (4, width))
            self.assertTrue(np.any(wide.learned[:, :, 4:-1]))
            self.assertEqual(base.memory.shape, (4, 4))

    def test_wide_birth_inherits_all_weights_but_no_lifetime_state(self):
        w = World(5, Rules(hidden=16, mutation=0, signalling=True, motion_sensing=True))
        w.step()
        w.energy[3] = 13.
        w._renew()
        for a in (w.genome, w.signals.sender, w.signals.receiver, w.motion.weights):
            np.testing.assert_array_equal(a[-1], a[3])
        for a in (w.memory, w.learned, w.trace):
            self.assertTrue(a[3].any())
            self.assertFalse(a[-1].any())

    def test_experiment_accepts_width_in_both_arms(self):
        for condition in ('adhesion', 'signalling'):
            args = (42, condition, [100])
            options = dict(predation=True, motion_sensing=True)
            row, = signalling.simulate(args, hidden=8, **options)
            self.assertNotEqual(row['births'], signalling.simulate(args, **options)[0]['births'])
            self.assertEqual(row['signal_decisions'] > 0, condition == 'signalling')
            self.assertGreater(row['motion_changes'], 0)
        with self.assertRaises(ValueError):
            Rules(hidden=0)


class InjuryTests(unittest.TestCase):
    def encounter(self, energy=6., x=2., injury=True, speed=.6):
        w = World(17, Rules(size=12, founders=1, predation=True, injury=injury,
                            supply=0., speed=speed))
        w.food.fill(0)
        w.pos[0] = [x, 1.]
        w.velocity[:] = 0.
        w.angle[:] = 0.
        w.energy[:] = energy
        w.predators.hunters = [Hunter(0, 0, 0, 1., 1., 0., 5., .5, .8, 2.)]
        w.step()
        return w

    def test_grip_that_fails_to_capture_costs_energy_once_and_drives_learning(self):
        w = self.encounter()
        control = self.encounter(injury=False)
        self.assertEqual(w.predators.escapes, 1)
        self.assertEqual(w.pressure_stats()['injuries'], 1)
        self.assertEqual(w.pressure_stats()['injury_energy'], .5)
        self.assertEqual(w.predators.events[0]['injury'], .5)
        self.assertAlmostEqual(control.energy[0] - w.energy[0], .5)
        self.assertEqual(w.predators.hunters, control.predators.hunters)
        np.testing.assert_array_equal(control.trace, w.trace)
        np.testing.assert_allclose(w.learned, w.rules.learning_rate * (-.5 - w.rules.cost) * w.trace)

    def test_nonfatal_cap_and_no_cost_for_detection_capture_or_depletion(self):
        weak = self.encounter(.165)
        self.assertAlmostEqual(weak.energy[0], .05)
        self.assertAlmostEqual(weak.pressure_stats()['injury_energy'], .05)
        depleted = self.encounter(.01)
        self.assertEqual(depleted.deaths, 1)
        far = self.encounter(x=2.8)
        self.assertEqual(far.predators.detections, 1)
        caught = self.encounter(x=1.5, speed=0.)
        self.assertEqual(caught.predators.captures, 1)
        for w in (depleted, far, caught):
            self.assertEqual(w.pressure_stats()['injuries'], 0)
            self.assertEqual(w.pressure_stats()['injury_energy'], 0.)
        with self.assertRaises(ValueError):
            Rules(injury=True)


class LearningTests(unittest.TestCase):
    def test_recurrent_gradient_matches_four_step_finite_difference(self):
        # Hold sensory history and the chosen action fixed. Perturb a shared
        # weight at every tick and differentiate the last log probability.
        rng = np.random.default_rng(12)
        readings = rng.normal(size=(4, 6))
        kernel = rng.normal(0, .25, (4, 11))
        head = rng.normal(0, .5, (3, 5))
        learner = brain.Plasticity(1, 4)

        def run(matrix, track=False):
            state = np.zeros(4)
            for x in readings:
                inputs = np.r_[x[:3], state, 1., x[3:]]
                state = np.tanh(matrix @ inputs)
                logits = head @ np.r_[state, 1.]
                p = np.exp(logits) / np.exp(logits).sum()
                if track:
                    learner.trace.fill(0)
                    dlogits = np.array([0, 1, 0]) - p
                    learner.accumulate(inputs[None], state[None], matrix[None, :, 3:7],
                                       (head[:, :-1].T @ dlogits)[None])
            return np.log(p[1])

        run(kernel, True)
        for i in range(kernel.size):
            diff = np.zeros_like(kernel)
            diff.flat[i] = 1e-6
            numerical = (run(kernel + diff) - run(kernel - diff)) / 2e-6
            self.assertAlmostEqual(learner.trace.flat[i], numerical, places=7)

    def test_sensory_and_recurrent_weights_learn_without_editing_inheritance(self):
        w = World(5, Rules(full_learning=True, signalling=True, motion_sensing=True,
                           founders=3, hidden=8, mutation=0, supply=0))
        w.pos[:] = [[1., 2.], [1.8, 2.], [2.6, 2.]]
        w.angle[:] = 0.
        w.velocity[:] = 0.
        w.signal.fill(1)
        w.food.fill(0)
        inherited = [w.genome, w.motion.weights, w.signals.receiver, w.signals.sender]
        initial = [a.copy() for a in inherited]
        for _ in range(3):
            w.step()
        p = w.plasticity
        self.assertTrue(p.offset[1].any(axis=0).all())
        for a, original in zip(inherited, initial):
            np.testing.assert_array_equal(a, original)
        previous = p.offset[1].copy()
        w.energy[:] = [0., 13., 3.]
        w._renew()
        np.testing.assert_array_equal(p.offset[0], previous)
        for a in (w.genome, w.motion.weights, w.signals.receiver, w.signals.sender):
            np.testing.assert_array_equal(a[0], a[-1])
        for a in (p.offset, p.trace, *(a for entry in p.history for a in entry)):
            self.assertFalse(a[-1].any())
        w.step()
        w.energy[:] = 0.
        w._renew()
        self.assertEqual(len(p.offset), 0)

    def test_full_learning_disabled_by_zero_rate_and_does_not_shift_rng(self):
        for sensors in (False, True):
            rules = Rules(signalling=sensors, motion_sensing=sensors, learning_rate=0.)
            base = World(42, rules)
            full = World(42, replace(rules, full_learning=True))
            for _ in range(150):
                base.step()
                full.step()
            np.testing.assert_array_equal(base.memory, full.memory)
            np.testing.assert_array_equal(base.pos, full.pos)
            self.assertFalse(full.plasticity.offset.any())
            self.assertEqual(base.rng.bit_generator.state, full.rng.bit_generator.state)

    def test_learned_channels_drive_choices_and_are_included_in_muting(self):
        for signal in (False, True):
            w = World(6, Rules(founders=2, full_learning=True, signalling=signal,
                               motion_sensing=not signal))
            w.pos[:] = [[10., 10.], [10., 9.]]
            w.angle[:] = 0
            w.genome.fill(0)
            w.learned[:, 0, -1] = 50
            w.learned[:, 2, 0] = 100
            if signal:
                w.signals.receiver.fill(0)
                w.signals.sender.fill(1)
                w.memory[1] = 1
                w.plasticity.offset[0, 0, -1] = 10
            else:
                w.motion.weights.fill(0)
                w.motion.speed[1] = .6
                w.plasticity.offset[0, 0, -3] = 10
            w.step()
            self.assertAlmostEqual(w.angle[0], .62)
            self.assertEqual((w.signals if signal else w.motion).changes, 1)


class ExperimentTests(unittest.TestCase):
    def test_contact_replay_mutes_learned_and_inherited_channels_only_for_target(self):
        from copy import deepcopy
        from genesis.contact_checks import mute
        rules = Rules(full_learning=True, signalling=True, motion_sensing=True, founders=2)
        w = World(14, rules)
        w.learned.fill(3)
        w.plasticity.offset.fill(2)
        w.memory.fill(1)
        for name in ('signal', 'motion', 'learning'):
            other = deepcopy(w)
            mute(other, 1, name)
            np.testing.assert_array_equal(other.memory, w.memory)
            np.testing.assert_array_equal(other.signals.sender, w.signals.sender)
            np.testing.assert_array_equal(other.genome, w.genome)
            np.testing.assert_array_equal(other.plasticity.offset[0], 2)
            for layer, key in [(other.signals.receiver, 'signal'), (other.motion.weights, 'motion'),
                               (other.learned, 'learning')]:
                self.assertTrue(layer[0].any())
                self.assertEqual(layer[1].any(), name != key)
            offset = other.plasticity.offset[1]
            self.assertEqual(offset[:, -1].any(), name == 'motion')
            self.assertEqual(offset[:, -3:-1].any(), name == 'signal')
            self.assertEqual(offset[:, :-3].any(), name != 'learning')

    def test_contact_replays_preserve_the_observed_trajectory(self):
        from genesis.contact_checks import check
        row = check(('both', 2))
        reference, = signalling.simulate((2, 'signalling', [2000]), predation=True,
                                         motion_sensing=True, injury=True, full_learning=True)
        for key in ('descendants', 'captures', 'contacts', 'signal_changes', 'motion_changes'):
            self.assertEqual(row[key], reference[key])
        self.assertGreater(row['contacts'], 0)
        self.assertLessEqual(row['signal_changed'], row['with_input'])
        self.assertLessEqual(row['signal_saved'] + row['signal_harmed'], row['signal_changed'])

    def test_single_run_comparison_keeps_all_controller_options(self):
        cmd = [sys.executable, '-m', 'genesis', '--seed', '42', '--ticks', '125',
               '--predators', '--injury', '--motion-sensing', '--hidden', '8', '--full-learning']
        with tempfile.TemporaryDirectory() as folder:
            replay = Path(folder) / 'run.html'
            result = json.loads(subprocess.check_output(
                cmd + ['--signalling', '--compare', '--replay', str(replay)]))
            self.assertEqual(result['silent'], json.loads(subprocess.check_output(cmd)))
            run = json.JSONDecoder().raw_decode(replay.read_text().split('const run = ', 1)[1])[0]
            self.assertEqual(run['hidden'], 8)
            self.assertTrue(run['full_learning'])
            self.assertEqual(run['predation']['injury'], .5)
            self.assertEqual(result['signalling']['injuries'], 0)
            self.assertGreater(result['signalling']['signal_changes'], 0)
        invalid = subprocess.run(cmd[:3] + ['--injury'], capture_output=True)
        self.assertIn(b'--injury requires --predators', invalid.stderr)

    def test_paired_runner_and_reanalysis(self):
        from genesis import controller_predation as study
        cmd = [sys.executable, '-m', 'genesis.controller_predation']
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'new.csv'
            base = Path(folder) / 'control.csv'
            args = ['--seeds', '2', '--workers', '2', '--ticks', '100']
            subprocess.check_output([sys.executable, '-m', 'genesis.motion_predation',
                                     *args, '--csv', str(base)])
            output = subprocess.check_output(cmd + args + ['--csv', str(path), '--baseline', str(base)])
            self.assertEqual(output, subprocess.check_output(
                cmd + ['--summarize', str(path), '--baseline', str(base)]))
            summary = json.loads(output)['100']
            with path.open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 20)
            for setting in ('wide8', 'wide16', 'injury', 'plastic', 'both'):
                treatment = summary[setting]
                arm = [r for r in rows if r['condition'].startswith(setting + '_')]
                self.assertEqual(len(arm), 4)
                gap = sum(int(r['descendants']) * (1 if r['condition'].endswith('signalling')
                                                   else -1) for r in arm) / 2
                self.assertEqual(treatment['signalling_minus_adhesion']['descendants']['mean'], gap)
                self.assertEqual(treatment['vs_baseline']['change_in_gap']['mean'],
                                 gap - summary['baseline']['signalling_minus_adhesion']['descendants']['mean'])
            # Injury has no effect before the first hunter arrives.
            for diff in (summary['injury']['vs_baseline'], summary['both']['vs_plastic']):
                self.assertEqual(diff['change_in_gap']['tied'], 2)
                self.assertEqual(diff['signalling']['tied'], 2)
            self.assertIn('vs_injury', summary['both'])
            rows[0]['hidden'] = '4'
            with path.open('w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(ValueError):
                study.report(path, base)
