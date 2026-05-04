#!/usr/bin/env python3
"""End-to-end integration tests for the geocaching puzzle solver skill.

Validates that the surviving Python scripts execute without import errors
and confirms the coordinate proximity validation pipeline. Substitution-
cipher and orchestrator E2E flows were dropped along with the deleted
cipher_solver / number_converter / puzzle_solver scripts.
"""

import json
import pathlib
import subprocess
import sys
import unittest


SCRIPTS_DIR = (
    pathlib.Path(__file__).resolve().parent.parent
    / "skills"
    / "geocaching-puzzle-solver"
    / "scripts"
)

# Surviving scripts that must be importable and respond to --help
ALL_SCRIPTS = [
    "coordinate_extractor.py",
    "frequency_analyzer.py",
    "html_extractor.py",
    "image_analyzer.py",
]


def _run_script(script_name: str, args: list[str], timeout: int = 30) -> subprocess.CompletedProcess:
    """Run a script as a subprocess with standard settings.

    Args:
        script_name: Filename of the script (e.g., "cipher_solver.py").
        args: Command-line arguments to pass after the script path.
        timeout: Maximum seconds to wait for the process.

    Returns:
        CompletedProcess instance with stdout, stderr, and returncode.
    """
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name)] + args
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


class TestIntegration(unittest.TestCase):
    """End-to-end integration tests for the geocaching puzzle solver pipeline."""

    def test_all_scripts_help(self):
        """All surviving scripts execute --help without errors (exit code 0)."""
        for script in ALL_SCRIPTS:
            with self.subTest(script=script):
                result = _run_script(script, ["--help"])
                self.assertEqual(
                    result.returncode,
                    0,
                    f"{script} --help failed (exit {result.returncode}):\n"
                    f"stdout: {result.stdout[:300]}\n"
                    f"stderr: {result.stderr[:300]}",
                )

    def test_proximity_validation(self):
        """Coordinate proximity check: nearby coordinates are within 2-mile radius."""
        result = _run_script("coordinate_extractor.py", [
            "proximity",
            "--candidate", "N 40 09.100 W 083 04.300",
            "--posted", "N 40 09.000 W 083 04.200",
        ])
        self.assertEqual(result.returncode, 0, f"proximity check failed:\n{result.stderr}")

        prox_output = json.loads(result.stdout)

        # The proximity subcommand uses "pass" key (boolean)
        self.assertIn("pass", prox_output)
        self.assertTrue(
            prox_output["pass"],
            f"Expected coordinates to be within radius, got: {prox_output}",
        )

        # Verify distance is very small (these points are ~0.15 miles apart)
        self.assertIn("distance_miles", prox_output)
        self.assertLess(prox_output["distance_miles"], 1.0)


if __name__ == "__main__":
    unittest.main()
