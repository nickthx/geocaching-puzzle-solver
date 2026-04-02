#!/usr/bin/env python3
"""End-to-end integration tests for the geocaching puzzle solver skill.

Validates that all 6 Python scripts execute without import errors,
tests 3 puzzle type workflows (substitution cipher, encoding, orchestrator),
and confirms the coordinate proximity validation pipeline.
"""

import json
import pathlib
import subprocess
import sys
import unittest


# Absolute path to the scripts directory, constructed from this test file's location
SCRIPTS_DIR = (
    pathlib.Path(__file__).resolve().parent.parent
    / "skills"
    / "geocaching-puzzle-solver"
    / "scripts"
)

# All 6 scripts that must be importable and respond to --help
ALL_SCRIPTS = [
    "coordinate_extractor.py",
    "cipher_solver.py",
    "number_converter.py",
    "html_extractor.py",
    "image_analyzer.py",
    "puzzle_solver.py",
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
        """All 6 scripts execute --help without errors (exit code 0)."""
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

    def test_caesar_rot13_e2e(self):
        """Substitution cipher end-to-end: Caesar ROT13 decodes to valid coordinates."""
        # "A 40 09.000 J 083 04.200" is ROT13 of "N 40 09.000 W 083 04.200"
        ciphertext = "A 40 09.000 J 083 04.200"

        # Step 1: Decode with Caesar shift=13
        result = _run_script("cipher_solver.py", [
            "caesar", "--text", ciphertext, "--shift", "13",
        ])
        self.assertEqual(result.returncode, 0, f"cipher_solver failed:\n{result.stderr}")

        cipher_output = json.loads(result.stdout)
        self.assertIn("results", cipher_output)
        self.assertTrue(len(cipher_output["results"]) > 0)

        # Verify shift=13 result contains the expected plaintext
        shift13_result = cipher_output["results"][0]
        self.assertEqual(shift13_result["shift"], 13)
        self.assertIn("N 40 09.000 W 083 04.200", shift13_result["plaintext"])

        # Step 2: Parse coordinates from decoded text
        decoded_text = shift13_result["plaintext"]
        result = _run_script("coordinate_extractor.py", [
            "parse", "--text", decoded_text,
        ])
        self.assertEqual(result.returncode, 0, f"coordinate_extractor failed:\n{result.stderr}")

        coord_output = json.loads(result.stdout)
        self.assertIn("coordinates", coord_output)
        self.assertTrue(
            len(coord_output["coordinates"]) >= 1,
            "Expected at least one coordinate extracted",
        )

        # Verify latitude is approximately 40.15 and longitude approximately -83.07
        first_coord = coord_output["coordinates"][0]
        lat = float(first_coord["lat"]["decimal"])
        lon = float(first_coord["lon"]["decimal"])
        self.assertAlmostEqual(lat, 40.15, delta=0.01)
        self.assertAlmostEqual(lon, -83.07, delta=0.01)

    def test_base64_encoding_e2e(self):
        """Encoding end-to-end: Base64 decodes to valid coordinates."""
        # "TiA0MCAwOS4wMDAgVyAwODMgMDQuMjAw" is Base64 of "N 40 09.000 W 083 04.200"
        encoded = "TiA0MCAwOS4wMDAgVyAwODMgMDQuMjAw"

        # Step 1: Decode Base64
        result = _run_script("number_converter.py", [
            "base64", "--decode", encoded,
        ])
        self.assertEqual(result.returncode, 0, f"number_converter failed:\n{result.stderr}")

        b64_output = json.loads(result.stdout)
        self.assertEqual(b64_output["result"], "N 40 09.000 W 083 04.200")

        # Step 2: Parse coordinates from decoded text
        result = _run_script("coordinate_extractor.py", [
            "parse", "--text", b64_output["result"],
        ])
        self.assertEqual(result.returncode, 0, f"coordinate_extractor failed:\n{result.stderr}")

        coord_output = json.loads(result.stdout)
        self.assertIn("coordinates", coord_output)
        self.assertTrue(
            len(coord_output["coordinates"]) >= 1,
            "Expected at least one coordinate extracted from Base64-decoded text",
        )

        # Verify coordinates are reasonable
        first_coord = coord_output["coordinates"][0]
        lat = float(first_coord["lat"]["decimal"])
        lon = float(first_coord["lon"]["decimal"])
        self.assertAlmostEqual(lat, 40.15, delta=0.01)
        self.assertAlmostEqual(lon, -83.07, delta=0.01)

    def test_puzzle_solver_orchestrator(self):
        """Multi-decoder orchestration: puzzle_solver produces ranked hypotheses."""
        # "URYYB JBEYQ" is ROT13 of "HELLO WORLD"
        ciphertext = "URYYB JBEYQ"

        result = _run_script("puzzle_solver.py", [
            "--text", ciphertext,
            "--title", "Test",
            "--owner", "Test",
            "--gc-code", "GC12345",
            "--no-recursive",
        ], timeout=60)
        self.assertEqual(result.returncode, 0, f"puzzle_solver failed:\n{result.stderr}")

        # Output format: human summary first, then "---" separator, then JSON
        stdout = result.stdout
        self.assertIn("---", stdout, "Expected --- separator in puzzle_solver output")

        # Parse JSON portion after the separator
        separator_pos = stdout.index("---")
        json_part = stdout[separator_pos + 3:].strip()
        hypotheses = json.loads(json_part)

        # Assert we got a list with at least one hypothesis
        self.assertIsInstance(hypotheses, list)
        self.assertTrue(len(hypotheses) >= 1, "Expected at least one hypothesis")

        # Assert at least one hypothesis uses the "caesar" decoder
        caesar_found = False
        for hypothesis in hypotheses:
            decode_path = hypothesis.get("decode_path", [])
            for step in decode_path:
                if step.get("decoder") == "caesar":
                    caesar_found = True
                    break
            if caesar_found:
                break

        self.assertTrue(
            caesar_found,
            "Expected at least one hypothesis with decoder 'caesar'",
        )

        # Verify hypothesis structure has required fields
        first = hypotheses[0]
        for field in ("rank", "score", "confidence_level", "decode_path"):
            self.assertIn(field, first, f"Missing field '{field}' in hypothesis")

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
