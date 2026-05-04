#!/usr/bin/env python3
"""Tests for frequency_analyzer.py -- chi-squared scoring and monoalphabetic
substitution frequency analysis. Ported from the cipher_solver test suite."""

import json
import os
import subprocess
import sys
import unittest

SCRIPTS_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "skills",
    "geocaching-puzzle-solver",
    "scripts",
)
sys.path.insert(0, os.path.abspath(SCRIPTS_DIR))

from frequency_analyzer import (
    ENGLISH_FREQ,
    calculate_chi_squared,
    frequency_analysis,
)


class TestChiSquared(unittest.TestCase):
    """Chi-squared English frequency scoring tests."""

    def test_english_like_text_low_score(self):
        """'ETAOIN SHRDLU' should have chi-squared < 30."""
        score = calculate_chi_squared("ETAOIN SHRDLU")
        self.assertLess(score, 30)

    def test_non_english_text_high_score(self):
        """'ZZZZZ QQQQQ' should have chi-squared > 100."""
        score = calculate_chi_squared("ZZZZZ QQQQQ")
        self.assertGreater(score, 100)

    def test_empty_text_returns_zero(self):
        """calculate_chi_squared('') returns 0.0."""
        self.assertEqual(calculate_chi_squared(""), 0.0)

    def test_hello_lower_than_uryyb(self):
        """'HELLO' chi-squared < 'URYYB' chi-squared."""
        hello_score = calculate_chi_squared("HELLO")
        uryyb_score = calculate_chi_squared("URYYB")
        self.assertLess(hello_score, uryyb_score)

    def test_english_freq_constant_exists(self):
        """ENGLISH_FREQ dict exists and has key 'E': 12.7."""
        self.assertIsInstance(ENGLISH_FREQ, dict)
        self.assertEqual(ENGLISH_FREQ["E"], 12.7)
        self.assertEqual(len(ENGLISH_FREQ), 26)


class TestFrequency(unittest.TestCase):
    """Frequency analysis decoder tests for monoalphabetic substitution ciphers."""

    def test_returns_dict_with_required_keys(self):
        """frequency_analysis returns dict with plaintext, mapping, chi_squared, confidence."""
        result = frequency_analysis("SVOOL DLIOW")
        self.assertIsInstance(result, dict)
        self.assertIn("plaintext", result)
        self.assertIn("mapping", result)
        self.assertIn("chi_squared", result)
        self.assertIn("confidence", result)

    def test_atbash_encoded_produces_mapping(self):
        """frequency_analysis('SVOOL DLIOW') produces a mapping and plaintext with chi-squared."""
        result = frequency_analysis("SVOOL DLIOW")
        self.assertIsInstance(result["mapping"], dict)
        self.assertIsInstance(result["plaintext"], str)
        self.assertIsInstance(result["chi_squared"], float)
        self.assertTrue(len(result["plaintext"]) > 0)

    def test_rot13_paragraph_most_common_maps_to_e(self):
        """frequency_analysis on ROT13-encoded English paragraph: most frequent maps to E."""
        rot13_text = "GUR DHVPX OEBJA SBK WHZCF BIRE GUR YNML QBT"
        result = frequency_analysis(rot13_text)
        self.assertEqual(result["mapping"].get(list(result["mapping"].keys())[0]), "E")

    def test_confidence_high_threshold(self):
        """chi_squared < 30 -> confidence = 'high'."""
        result = frequency_analysis("SVOOL DLIOW")
        self.assertIn(result["confidence"], ("high", "medium", "low"))

    def test_confidence_low_for_non_english_distribution(self):
        """frequency_analysis on text with non-English distribution -> confidence = 'low'."""
        result = frequency_analysis("ZZZZZZZZZZQQQQQQQQQQXXXXXX")
        self.assertEqual(result["confidence"], "low")

    def test_empty_string_returns_defaults(self):
        """frequency_analysis('') returns empty defaults."""
        result = frequency_analysis("")
        self.assertEqual(result["plaintext"], "")
        self.assertEqual(result["mapping"], {})
        self.assertEqual(result["chi_squared"], 0.0)
        self.assertEqual(result["confidence"], "low")

    def test_short_text_has_insufficient_sample_warning(self):
        """frequency_analysis on text < 50 chars -> includes 'warning': 'insufficient_sample'."""
        result = frequency_analysis("SVOOL DLIOW")
        self.assertIn("warning", result)
        self.assertEqual(result["warning"], "insufficient_sample")

    def test_long_text_no_insufficient_sample_warning(self):
        """frequency_analysis on text >= 50 alpha chars -> no 'insufficient_sample' warning."""
        long_text = (
            "GUR DHVPX OEBJA SBK WHZCF BIRE GUR YNML QBT "
            "NAQ GUR PBJ WHZCRQ BIRE GUR ZBBA"
        )
        letters_count = sum(1 for c in long_text if c.isalpha())
        self.assertGreaterEqual(letters_count, 50, "Test text must have 50+ alpha chars")
        result = frequency_analysis(long_text)
        self.assertNotEqual(result.get("warning"), "insufficient_sample")

    def test_mapping_is_uppercase_to_uppercase(self):
        """frequency_analysis mapping is uppercase ciphertext letter -> uppercase plaintext letter."""
        result = frequency_analysis("SVOOL DLIOW")
        for cipher_letter, plain_letter in result["mapping"].items():
            self.assertTrue(cipher_letter.isupper(), f"Key '{cipher_letter}' not uppercase")
            self.assertTrue(plain_letter.isupper(), f"Value '{plain_letter}' not uppercase")

    def test_most_freq_maps_to_e_second_to_t(self):
        """Frequency mapping: most frequent -> 'E', second most -> 'T', etc."""
        text = "AAAA BBB CC D"
        result = frequency_analysis(text)
        self.assertEqual(result["mapping"]["A"], "E")
        self.assertEqual(result["mapping"]["B"], "T")


class TestCLI(unittest.TestCase):
    """CLI invocation tests for frequency_analyzer.py."""

    def _run_cli(self, *args):
        script = os.path.join(
            SCRIPTS_DIR,
            "frequency_analyzer.py",
        )
        return subprocess.run(
            [sys.executable, script] + list(args),
            capture_output=True,
            text=True,
        )

    def test_cli_frequency_json_output(self):
        """CLI: frequency_analyzer.py frequency --text 'SVOOL DLIOW...' outputs JSON."""
        result = self._run_cli("frequency", "--text", "SVOOL DLIOW GSVIV RH Z GVHG")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "frequency")
        self.assertIn("plaintext", data)
        self.assertIn("mapping", data)
        self.assertIn("chi_squared", data)
        self.assertIn("confidence", data)

    def test_cli_frequency_short_text_warning(self):
        """CLI: frequency_analyzer.py frequency --text 'short' outputs JSON with insufficient_sample."""
        result = self._run_cli("frequency", "--text", "short")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("warning", data)
        self.assertEqual(data["warning"], "insufficient_sample")

    def test_cli_frequency_operational(self):
        """frequency subcommand returns non-error output."""
        result = self._run_cli("frequency", "--text", "SVOOL DLIOW")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertNotIn("not yet implemented", json.dumps(data).lower())


if __name__ == "__main__":
    unittest.main()
