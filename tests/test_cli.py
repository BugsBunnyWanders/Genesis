import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ReplayTests(unittest.TestCase):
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
