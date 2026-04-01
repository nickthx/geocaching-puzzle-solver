#!/usr/bin/env python3
"""Tests for number_converter.py -- Bidirectional encoding converter.

Covers ENCD-01 (ASCII/binary/hex/octal), ENCD-02 (Base64),
ENCD-03 (Roman numerals), ENCD-04 (T9 phone keypad),
ENCD-05 (Periodic table), ENCD-06 (Gematria/word value),
ENCD-07 (Semaphore), ENCD-08 (NATO phonetic alphabet).
"""

import json
import os
import subprocess
import sys
import unittest

# ---------------------------------------------------------------------------
# Allow importing from the scripts directory
# ---------------------------------------------------------------------------
SCRIPTS_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "skills",
    "geocaching-puzzle-solver",
    "scripts",
)
sys.path.insert(0, os.path.abspath(SCRIPTS_DIR))

from number_converter import (
    convert_number,
    convert_base64,
    convert_roman,
    decode_t9,
    decode_periodic,
    compute_gematria,
    decode_semaphore,
    convert_nato,
    ROMAN_VALUES,
    T9_KEYPAD,
    PERIODIC_TABLE,
    NATO_ALPHABET,
)

SCRIPT = os.path.join(os.path.abspath(SCRIPTS_DIR), "number_converter.py")


def run_converter(*args):
    """Run number_converter.py and return parsed JSON output."""
    result = subprocess.run(
        [sys.executable, SCRIPT] + list(args),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Script failed: {result.stderr}")
    return json.loads(result.stdout)


# ===================================================================
# ENCD-01 ASCII/Binary/Hex/Octal Tests
# ===================================================================
class TestNumberConversion(unittest.TestCase):
    """ASCII/binary/hex/octal bidirectional conversion tests."""

    def test_ascii_to_hex(self):
        out = convert_number("ascii", "hex", "HELLO", True)
        self.assertEqual(out["result"], "48454C4C4F")

    def test_hex_to_ascii(self):
        out = convert_number("hex", "ascii", "48454C4C4F", False)
        self.assertEqual(out["result"], "HELLO")

    def test_ascii_to_binary(self):
        out = convert_number("ascii", "binary", "HI", True)
        self.assertEqual(out["result"], "01001000 01001001")

    def test_binary_to_ascii(self):
        out = convert_number("binary", "ascii", "01001000 01001001", False)
        self.assertEqual(out["result"], "HI")

    def test_ascii_to_octal(self):
        out = convert_number("ascii", "octal", "AB", True)
        self.assertEqual(out["result"], "101 102")

    def test_octal_to_ascii(self):
        out = convert_number("octal", "ascii", "101 102", False)
        self.assertEqual(out["result"], "AB")

    def test_hex_to_binary(self):
        out = convert_number("hex", "binary", "4849", False)
        self.assertEqual(out["result"], "01001000 01001001")

    def test_byte_count(self):
        out = convert_number("ascii", "hex", "TEST", True)
        self.assertEqual(out["byte_count"], 4)

    def test_invalid_hex(self):
        with self.assertRaises(ValueError):
            convert_number("hex", "ascii", "ZZZZ", False)

    def test_invalid_binary_length(self):
        with self.assertRaises(ValueError):
            convert_number("binary", "ascii", "0100100", False)

    # CLI integration tests
    def test_cli_ascii_to_hex(self):
        out = run_converter("number", "ascii", "hex", "--encode", "HELLO")
        self.assertEqual(out["result"], "48454C4C4F")

    def test_cli_hex_to_ascii(self):
        out = run_converter("number", "hex", "ascii", "--decode", "48454C4C4F")
        self.assertEqual(out["result"], "HELLO")

    def test_cli_ascii_to_binary(self):
        out = run_converter("number", "ascii", "binary", "--encode", "HI")
        self.assertEqual(out["result"], "01001000 01001001")

    def test_cli_octal_roundtrip(self):
        out = run_converter("number", "ascii", "octal", "--encode", "AB")
        self.assertEqual(out["result"], "101 102")
        out2 = run_converter("number", "octal", "ascii", "--decode", "101 102")
        self.assertEqual(out2["result"], "AB")


# ===================================================================
# ENCD-02 Base64 Tests
# ===================================================================
class TestBase64(unittest.TestCase):
    """Base64 encoding/decoding tests."""

    def test_encode(self):
        out = convert_base64("Hello, World!", None)
        self.assertEqual(out["result"], "SGVsbG8sIFdvcmxkIQ==")
        self.assertEqual(out["operation"], "encode")

    def test_decode(self):
        out = convert_base64(None, "SGVsbG8sIFdvcmxkIQ==")
        self.assertEqual(out["result"], "Hello, World!")
        self.assertEqual(out["operation"], "decode")

    def test_roundtrip(self):
        original = "Geocaching N 40 26.767"
        encoded = convert_base64(original, None)["result"]
        decoded = convert_base64(None, encoded)["result"]
        self.assertEqual(decoded, original)

    def test_no_input(self):
        with self.assertRaises(ValueError):
            convert_base64(None, None)

    def test_cli_encode(self):
        out = run_converter("base64", "--encode", "Hello, World!")
        self.assertEqual(out["result"], "SGVsbG8sIFdvcmxkIQ==")

    def test_cli_decode(self):
        out = run_converter("base64", "--decode", "SGVsbG8sIFdvcmxkIQ==")
        self.assertEqual(out["result"], "Hello, World!")


# ===================================================================
# ENCD-03 Roman Numeral Tests
# ===================================================================
class TestRoman(unittest.TestCase):
    """Roman numeral encode/decode tests."""

    def test_encode_1994(self):
        out = convert_roman(1994, None)
        self.assertEqual(out["result"], "MCMXCIV")

    def test_encode_42(self):
        out = convert_roman(42, None)
        self.assertEqual(out["result"], "XLII")

    def test_encode_9(self):
        out = convert_roman(9, None)
        self.assertEqual(out["result"], "IX")

    def test_encode_1(self):
        out = convert_roman(1, None)
        self.assertEqual(out["result"], "I")

    def test_encode_3999(self):
        out = convert_roman(3999, None)
        self.assertEqual(out["result"], "MMMCMXCIX")

    def test_decode_mcmxciv(self):
        out = convert_roman(None, "MCMXCIV")
        self.assertEqual(out["result"], 1994)

    def test_decode_xlii(self):
        out = convert_roman(None, "XLII")
        self.assertEqual(out["result"], 42)

    def test_decode_lowercase(self):
        out = convert_roman(None, "xlii")
        self.assertEqual(out["result"], 42)

    def test_encode_out_of_range(self):
        with self.assertRaises(ValueError):
            convert_roman(0, None)
        with self.assertRaises(ValueError):
            convert_roman(4000, None)

    def test_invalid_roman(self):
        with self.assertRaises(ValueError):
            convert_roman(None, "ABC")

    def test_roman_values_constant(self):
        self.assertEqual(len(ROMAN_VALUES), 13)
        self.assertEqual(ROMAN_VALUES[0], (1000, "M"))
        self.assertEqual(ROMAN_VALUES[-1], (1, "I"))

    def test_cli_encode(self):
        out = run_converter("roman", "--encode", "1994")
        self.assertEqual(out["result"], "MCMXCIV")

    def test_cli_decode(self):
        out = run_converter("roman", "--decode", "MCMXCIV")
        self.assertEqual(out["result"], 1994)


# ===================================================================
# ENCD-04 T9 Phone Keypad Tests
# ===================================================================
class TestT9(unittest.TestCase):
    """T9 phone keypad multi-tap decoder tests."""

    def test_hello(self):
        out = decode_t9("44 33 555 555 666")
        self.assertEqual(out["result"], "HELLO")

    def test_single_presses(self):
        out = decode_t9("2 3 4 5 6 7 8 9")
        self.assertEqual(out["result"], "ADGJMPTW")

    def test_triple_press_7(self):
        # 7 has 4 letters: P Q R S
        out = decode_t9("777")
        self.assertEqual(out["result"], "R")

    def test_quad_press_7(self):
        out = decode_t9("7777")
        self.assertEqual(out["result"], "S")

    def test_invalid_key(self):
        with self.assertRaises(ValueError):
            decode_t9("11")

    def test_cli_t9(self):
        out = run_converter("t9", "44 33 555 555 666")
        self.assertEqual(out["result"], "HELLO")


# ===================================================================
# ENCD-05 Periodic Table Tests
# ===================================================================
class TestPeriodic(unittest.TestCase):
    """Periodic table element decoder tests."""

    def test_atomic_numbers_hello(self):
        out = decode_periodic("8 5 12 12 15")
        self.assertEqual(out["result"], "HELLO")
        self.assertEqual(out["method"], "atomic_numbers")

    def test_atomic_numbers_abc(self):
        out = decode_periodic("1 2 3")
        self.assertEqual(out["result"], "ABC")

    def test_out_of_range_number(self):
        out = decode_periodic("27")
        self.assertEqual(out["result"], "[27]")

    def test_element_count(self):
        self.assertEqual(len(PERIODIC_TABLE), 118)

    def test_cli_periodic(self):
        out = run_converter("periodic", "8 5 12 12 15")
        self.assertEqual(out["result"], "HELLO")


# ===================================================================
# ENCD-06 Gematria / Word Value Tests
# ===================================================================
class TestGematria(unittest.TestCase):
    """Gematria / word value calculator tests."""

    def test_cache(self):
        # C(3) + A(1) + C(3) + H(8) + E(5) = 20
        out = compute_gematria("CACHE")
        self.assertEqual(out["value"], 20)

    def test_az(self):
        # A(1) + Z(26) = 27
        out = compute_gematria("AZ")
        self.assertEqual(out["value"], 27)

    def test_case_insensitive(self):
        out = compute_gematria("cache")
        self.assertEqual(out["value"], 20)

    def test_ignores_non_alpha(self):
        out = compute_gematria("A 1 B")
        self.assertEqual(out["value"], 3)  # A(1) + B(2)

    def test_full_alphabet(self):
        out = compute_gematria("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        self.assertEqual(out["value"], 351)  # sum(1..26)

    def test_cli_gematria(self):
        out = run_converter("gematria", "CACHE")
        self.assertEqual(out["value"], 20)


# ===================================================================
# ENCD-07 Semaphore Tests
# ===================================================================
class TestSemaphore(unittest.TestCase):
    """Semaphore flag decoder tests."""

    def test_stub_warning(self):
        out = decode_semaphore("test")
        self.assertIn("warning", out)

    def test_angle_pair(self):
        out = decode_semaphore("45,90")
        self.assertEqual(out["result"], "A")

    def test_cli_semaphore(self):
        out = run_converter("semaphore", "test")
        self.assertIn("warning", out)


# ===================================================================
# ENCD-08 NATO Phonetic Alphabet Tests
# ===================================================================
class TestNATO(unittest.TestCase):
    """NATO phonetic alphabet encoder/decoder tests."""

    def test_encode_sos(self):
        out = convert_nato("SOS", None)
        self.assertEqual(out["result"], "SIERRA OSCAR SIERRA")

    def test_decode_sos(self):
        out = convert_nato(None, "SIERRA OSCAR SIERRA")
        self.assertEqual(out["result"], "SOS")

    def test_encode_full_alphabet(self):
        out = convert_nato("ABCDEFGHIJKLMNOPQRSTUVWXYZ", None)
        words = out["result"].split()
        self.assertEqual(len(words), 26)
        self.assertEqual(words[0], "ALFA")
        self.assertEqual(words[-1], "ZULU")

    def test_decode_roundtrip(self):
        original = "GEOCACHE"
        encoded = convert_nato(original, None)["result"]
        decoded = convert_nato(None, encoded)["result"]
        self.assertEqual(decoded, original)

    def test_encode_with_space(self):
        out = convert_nato("A B", None)
        self.assertEqual(out["result"], "ALFA / BRAVO")

    def test_nato_constant_count(self):
        self.assertEqual(len(NATO_ALPHABET), 26)

    def test_no_input(self):
        with self.assertRaises(ValueError):
            convert_nato(None, None)

    def test_cli_encode(self):
        out = run_converter("nato", "--encode", "SOS")
        self.assertEqual(out["result"], "SIERRA OSCAR SIERRA")

    def test_cli_decode(self):
        out = run_converter("nato", "--decode", "SIERRA OSCAR SIERRA")
        self.assertEqual(out["result"], "SOS")


if __name__ == "__main__":
    unittest.main()
