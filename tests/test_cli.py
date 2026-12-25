import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ReplayTests(unittest.TestCase):
    def test_comparison_replay_matches_both_cli_summaries(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "compare.html"
            result = subprocess.run(
                [sys.executable, "-m", "genesis", "--seed", "42", "--ticks", "190",
                 "--compare", "--replay", str(output)],
                capture_output=True, text=True, check=True,
            )
            html = output.read_text(encoding="utf8")
            run, _ = json.JSONDecoder().raw_decode(html.split("const run = ", 1)[1])
            stats = json.loads(result.stdout)
            self.assertEqual(run["frames"][0], run["control"][0])
            self.assertTrue(any(f["links"] for f in run["frames"]))
            self.assertFalse(any(f["links"] for f in run["control"]))
            for name, arm in (("adhesion", "frames"), ("collisions", "control")):
                for key, value in stats[name].items():
                    self.assertEqual(run[arm][-1][key], value)
                for f in run[arm]:
                    parents = {row[5]: row[6] for row in f["cells"]}
                    self.assertEqual(len(f["links"]), f["active_bonds"])
                    self.assertEqual(f["formed"], f["ruptures"] + f["lost_to_death"]
                                     + f["active_bonds"])
                    for a, b, tick in f["links"]:
                        self.assertIn(a, parents)
                        self.assertEqual(parents[b], a)
                        self.assertLessEqual(tick, f["tick"])

    def test_replay_includes_initial_and_final_state(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "replay.html"
            result = subprocess.run(
                [sys.executable, "-m", "genesis", "--seed", "7", "--ticks", "5",
                 "--no-learning", "--replay", str(output)],
                capture_output=True, text=True, check=True,
            )
            html = output.read_text(encoding="utf8")
            run, _ = json.JSONDecoder().raw_decode(html.split("const run = ", 1)[1])
            self.assertEqual(len(run["frames"]), 6)
            self.assertFalse(run["learning"])
            self.assertEqual(run["frames"][0]["tick"], 0)
            for key, value in json.loads(result.stdout).items():
                self.assertEqual(run["frames"][-1][key], value)
