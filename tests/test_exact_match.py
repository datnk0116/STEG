"""Exact-match CLI integration tests for stegano decoders."""

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_BLUE3_FLAG = "byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}"
EXPECTED_SLEEPY_FLAG = "ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}"


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    src_path = str(ROOT / "src")
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = (
        f"{src_path}{os.pathsep}{existing}" if existing else src_path
    )
    return subprocess.run(
        [sys.executable, "-m", "stegano", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


class TestExactMatchCLI(unittest.TestCase):
    """Verify exact CLI output against known challenge artifacts."""

    def test_blue3_cli_exact_match(self):
        proc = _run_cli("blue3", str(ROOT / "data" / "blue3" / "blue.png"))
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["format_valid"])
        self.assertEqual(payload["grid_n"], 50)
        self.assertEqual(payload["length"], 50)
        self.assertEqual(payload["flag"], EXPECTED_BLUE3_FLAG)

    def test_sleepy_alarm_cli_with_reference_exact_match(self):
        proc = _run_cli(
            "sleepy-alarm",
            str(ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"),
            "--reference",
            str(ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"),
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["format_valid"])
        self.assertEqual(payload["lag_samples"], 1729)
        self.assertEqual(payload["symbols"], 350)
        self.assertEqual(payload["separators"], 38)
        self.assertEqual(payload["invalid_groups"], 0)
        self.assertEqual(payload["length"], 39)
        self.assertEqual(payload["flag"], EXPECTED_SLEEPY_FLAG)

    def test_sleepy_alarm_cli_without_reference_exits_2(self):
        proc = _run_cli(
            "sleepy-alarm",
            str(ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"),
        )
        self.assertEqual(proc.returncode, 2, msg=proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertFalse(payload["format_valid"])
        self.assertIsNone(payload["flag"])


if __name__ == "__main__":
    unittest.main()
