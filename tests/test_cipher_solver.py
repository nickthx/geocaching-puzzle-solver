#!/usr/bin/env python3
"""Tests for cipher_solver.py -- Caesar/ROT-N, A1Z26, Atbash, Vigenere,
and Morse decoders plus chi-squared English frequency scoring.

Covers CIPH-01 (Caesar/ROT-N), CIPH-02 (A1Z26), CIPH-03 (Atbash),
CIPH-04 (Vigenere), CIPH-05 (Morse).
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

from cipher_solver import (
    decode_caesar,
    decode_caesar_all_shifts,
    decode_a1z26,
    decode_atbash,
    decode_vigenere,
    decode_morse,
    normalize_morse,
    MORSE_TABLE,
    calculate_chi_squared,
    ENGLISH_FREQ,
)


# ===================================================================
# CIPH-01  Caesar/ROT-N Tests
# ===================================================================
class TestCaesar(unittest.TestCase):
    """Caesar/ROT-N decoder tests covering all variants."""

    def test_rot13_uppercase(self):
        """decode_caesar('URYYB', shift=13) -> 'HELLO'."""
        self.assertEqual(decode_caesar("URYYB", shift=13), "HELLO")

    def test_rot13_lowercase(self):
        """decode_caesar('uryyb', shift=13) -> 'hello' (preserves lowercase)."""
        self.assertEqual(decode_caesar("uryyb", shift=13), "hello")

    def test_rot13_mixed_case_and_punctuation(self):
        """decode_caesar('Uryyb Jbeyq!', shift=13) -> 'Hello World!'."""
        self.assertEqual(decode_caesar("Uryyb Jbeyq!", shift=13), "Hello World!")

    def test_identity_shift_zero(self):
        """decode_caesar('HELLO', shift=0) -> 'HELLO' (identity)."""
        self.assertEqual(decode_caesar("HELLO", shift=0), "HELLO")

    def test_shift_25(self):
        """decode_caesar('IFMMP', shift=25) -> 'HELLO' (shift 25 = shift -1)."""
        self.assertEqual(decode_caesar("IFMMP", shift=25), "HELLO")

    def test_rot5_digits_forward(self):
        """decode_caesar('67890', shift=5, variant='rot5') -> '12345'."""
        self.assertEqual(decode_caesar("67890", shift=5, variant="rot5"), "12345")

    def test_rot5_digits_backward(self):
        """decode_caesar('12345', shift=5, variant='rot5') -> '67890'."""
        self.assertEqual(decode_caesar("12345", shift=5, variant="rot5"), "67890")

    def test_rot18_letters_and_digits(self):
        """ROT18 applies ROT13 on letters + ROT5 on digits."""
        result = decode_caesar("Hello 12345", shift=13, variant="rot18")
        # Letters: Hello -> Uryyb (ROT13), Digits: 12345 -> 67890 (ROT5)
        self.assertEqual(result, "Uryyb 67890")

    def test_rot47_ascii(self):
        """ROT47: shift ASCII 33-126. '96 ?@' with shift 47 -> 'he no'."""
        result = decode_caesar("96 ?@", shift=47, variant="rot47")
        self.assertEqual(result, "he no")

    def test_all_shifts_returns_26_results(self):
        """decode_caesar_all_shifts returns 26 results."""
        results = decode_caesar_all_shifts("URYYB")
        self.assertEqual(len(results), 26)

    def test_all_shifts_best_is_shift_13(self):
        """For a ROT13-encoded pangram, shift=13 should be ranked #1.

        Chi-squared requires sufficient text length (50+ chars ideal) for
        reliable ranking. Short words like 'URYYB' (5 chars) produce
        unreliable results, so we use a longer ciphertext.
        """
        # "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG" encoded with ROT13
        ciphertext = "GUR DHVPX OEBJA SBK WHZCF BIRE GUR YNML QBT"
        results = decode_caesar_all_shifts(ciphertext)
        best = results[0]
        self.assertEqual(best["shift"], 13)
        self.assertIn("THE QUICK BROWN FOX", best["plaintext"])
        self.assertEqual(best["rank"], 1)

    def test_all_shifts_each_has_required_keys(self):
        """Each result dict has shift, plaintext, chi_squared, rank."""
        results = decode_caesar_all_shifts("URYYB")
        for r in results:
            self.assertIn("shift", r)
            self.assertIn("plaintext", r)
            self.assertIn("chi_squared", r)
            self.assertIn("rank", r)

    def test_preserves_non_alpha_characters(self):
        """Non-alphabetic characters are preserved unchanged."""
        result = decode_caesar("A1B2C3!", shift=1)
        self.assertEqual(result, "B1C2D3!")


# ===================================================================
# CIPH-02  A1Z26 Tests
# ===================================================================
class TestA1Z26(unittest.TestCase):
    """A1Z26 letter-number decoder tests."""

    def test_standard_space_separator(self):
        """decode_a1z26('8 5 12 12 15') -> 'HELLO'."""
        self.assertEqual(decode_a1z26("8 5 12 12 15"), "HELLO")

    def test_dash_separator(self):
        """decode_a1z26('8-5-12-12-15') -> 'HELLO'."""
        self.assertEqual(decode_a1z26("8-5-12-12-15"), "HELLO")

    def test_comma_separator(self):
        """decode_a1z26('8,5,12,12,15') -> 'HELLO'."""
        self.assertEqual(decode_a1z26("8,5,12,12,15"), "HELLO")

    def test_dot_separator(self):
        """decode_a1z26('8.5.12.12.15') -> 'HELLO'."""
        self.assertEqual(decode_a1z26("8.5.12.12.15"), "HELLO")

    def test_reversed_variant(self):
        """decode_a1z26('19 22 15 15 12', variant='reversed') -> 'HELLO'."""
        self.assertEqual(
            decode_a1z26("19 22 15 15 12", variant="reversed"), "HELLO"
        )

    def test_auto_variant_ascii_offset(self):
        """decode_a1z26('72 69 76 76 79', variant='auto') detects ASCII offset -> 'HELLO'."""
        results = decode_a1z26("72 69 76 76 79", variant="auto")
        # auto returns a list of dicts with variant/plaintext/score
        self.assertIsInstance(results, list)
        plaintexts = [r["plaintext"] for r in results]
        self.assertIn("HELLO", plaintexts)

    def test_longer_text(self):
        """decode_a1z26('8 5 12 12 15 23 15 18 12 4') -> 'HELLOWORLD'."""
        self.assertEqual(
            decode_a1z26("8 5 12 12 15 23 15 18 12 4"), "HELLOWORLD"
        )

    def test_out_of_range_skipped(self):
        """Numbers > 26 are skipped in standard mode."""
        result = decode_a1z26("27 5 12 12 15")
        self.assertEqual(result, "ELLO")

    def test_empty_input(self):
        """Empty input returns empty string."""
        self.assertEqual(decode_a1z26(""), "")


# ===================================================================
# CIPH-03  Atbash Tests
# ===================================================================
class TestAtbash(unittest.TestCase):
    """Atbash reverse-alphabet substitution decoder tests."""

    def test_decode_uppercase(self):
        """decode_atbash('SVOOL') -> 'HELLO'."""
        self.assertEqual(decode_atbash("SVOOL"), "HELLO")

    def test_decode_lowercase(self):
        """decode_atbash('svool') -> 'hello' (preserves lowercase)."""
        self.assertEqual(decode_atbash("svool"), "hello")

    def test_decode_mixed_case_and_punctuation(self):
        """decode_atbash('Svool Dliow!') -> 'Hello World!'."""
        self.assertEqual(decode_atbash("Svool Dliow!"), "Hello World!")

    def test_encode_equals_decode(self):
        """decode_atbash('HELLO') -> 'SVOOL' (self-inverse)."""
        self.assertEqual(decode_atbash("HELLO"), "SVOOL")

    def test_double_apply_returns_original(self):
        """decode_atbash(decode_atbash('TEST')) -> 'TEST'."""
        self.assertEqual(decode_atbash(decode_atbash("TEST")), "TEST")

    def test_preserves_non_alpha(self):
        """Non-alphabetic characters are preserved."""
        self.assertEqual(decode_atbash("123!@#"), "123!@#")


# ===================================================================
# Chi-Squared Scoring Tests
# ===================================================================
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


# ===================================================================
# CIPH-04  Vigenere Tests
# ===================================================================
class TestVigenere(unittest.TestCase):
    """Vigenere polyalphabetic cipher decoder tests."""

    def test_classic_vector(self):
        """decode_vigenere('LXFOPVEFRNHR', key='LEMON') -> 'ATTACKATDAWN'."""
        self.assertEqual(decode_vigenere("LXFOPVEFRNHR", key="LEMON"), "ATTACKATDAWN")

    def test_preserves_lowercase(self):
        """decode_vigenere('lxfopvefrnhr', key='LEMON') -> 'attackatdawn'."""
        self.assertEqual(decode_vigenere("lxfopvefrnhr", key="LEMON"), "attackatdawn")

    def test_preserves_case_spaces_punctuation(self):
        """Mixed case, spaces, punctuation preserved; key advances only on alpha."""
        result = decode_vigenere("Lxfop Vefrnhr!", key="LEMON")
        self.assertEqual(result, "Attac Katdawn!")

    def test_key_a_identity(self):
        """Key 'A' = shift 0 = identity."""
        self.assertEqual(decode_vigenere("HELLO", key="A"), "HELLO")

    def test_single_letter_key_n_is_rot13(self):
        """Key 'N' = shift 13 = ROT13."""
        self.assertEqual(decode_vigenere("URYYB", key="N"), "HELLO")

    def test_try_keys_lemon_ranked_first(self):
        """Try-keys with WRONG, LEMON, BAD on classic vector: LEMON ranked #1."""
        result = decode_vigenere(
            "LXFOPVEFRNHR", try_keys=["WRONG", "LEMON", "BAD"]
        )
        self.assertIsInstance(result, list)
        self.assertEqual(result[0]["key"], "LEMON")
        self.assertEqual(result[0]["plaintext"], "ATTACKATDAWN")
        self.assertEqual(result[0]["rank"], 1)

    def test_try_keys_aaa_ranked_first(self):
        """Try-keys AAA, BBB on 'HELLO': AAA = shift 0 = identity, ranked #1."""
        result = decode_vigenere("HELLO", try_keys=["AAA", "BBB"])
        self.assertIsInstance(result, list)
        self.assertEqual(result[0]["key"], "AAA")
        self.assertEqual(result[0]["plaintext"], "HELLO")

    def test_try_keys_results_have_required_fields(self):
        """Each try-keys result dict has key, plaintext, chi_squared, rank."""
        result = decode_vigenere(
            "LXFOPVEFRNHR", try_keys=["WRONG", "LEMON"]
        )
        for r in result:
            self.assertIn("key", r)
            self.assertIn("plaintext", r)
            self.assertIn("chi_squared", r)
            self.assertIn("rank", r)

    def test_lowercase_key_accepted(self):
        """Lowercase key is accepted and converted internally."""
        self.assertEqual(decode_vigenere("LXFOPVEFRNHR", key="lemon"), "ATTACKATDAWN")

    def test_cli_vigenere_key(self):
        """CLI: vigenere --text 'LXFOPVEFRNHR' --key 'LEMON' -> JSON with ATTACKATDAWN."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "vigenere", "--text", "LXFOPVEFRNHR", "--key", "LEMON"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "vigenere")
        self.assertIn("ATTACKATDAWN", json.dumps(data))

    def test_cli_vigenere_try_keys(self):
        """CLI: vigenere --text ... --try-keys 'WRONG,LEMON,BAD' -> LEMON ranked #1."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "vigenere", "--text", "LXFOPVEFRNHR",
             "--try-keys", "WRONG,LEMON,BAD"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "vigenere")
        self.assertEqual(data["results"][0]["key"], "LEMON")

    def test_cli_vigenere_no_key_error(self):
        """CLI: vigenere --text 'HELLO' with no key/try-keys -> error message."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "vigenere", "--text", "HELLO"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("error", data)


# ===================================================================
# CIPH-05  Morse Code Tests
# ===================================================================
class TestMorse(unittest.TestCase):
    """Morse code decoder tests with normalization and separator detection."""

    def test_hello_standard(self):
        """decode_morse('.... . .-.. .-.. ---') -> 'HELLO'."""
        self.assertEqual(decode_morse(".... . .-.. .-.. ---"), "HELLO")

    def test_hello_world_slash_separator(self):
        """decode_morse with / as word separator -> 'HELLO WORLD'."""
        self.assertEqual(
            decode_morse(".... . .-.. .-.. --- / .-- --- .-. .-.. -.."),
            "HELLO WORLD",
        )

    def test_hello_world_pipe_separator(self):
        """decode_morse with | as word separator -> 'HELLO WORLD'."""
        self.assertEqual(
            decode_morse(".... . .-.. .-.. --- | .-- --- .-. .-.. -.."),
            "HELLO WORLD",
        )

    def test_digits(self):
        """decode_morse('.---- ..--- ...-- ....- .....') -> '12345'."""
        self.assertEqual(
            decode_morse(".---- ..--- ...-- ....- ....."), "12345"
        )

    def test_first_five_letters(self):
        """decode_morse('.- -... -.-. -.. .') -> 'ABCDE'."""
        self.assertEqual(decode_morse(".- -... -.-. -.. ."), "ABCDE")

    def test_normalize_dit_dah(self):
        """normalize_morse('dit dah dit dit') -> '. - . .'."""
        self.assertEqual(normalize_morse("dit dah dit dit"), ". - . .")

    def test_normalize_binary(self):
        """normalize_morse('0 1 0 0') -> '. - . .'."""
        self.assertEqual(normalize_morse("0 1 0 0"), ". - . .")

    def test_normalize_unicode_dashes(self):
        """Unicode em-dash, en-dash, underscore all become '-'."""
        result = normalize_morse("\u2014")  # em-dash
        self.assertIn("-", result)
        result2 = normalize_morse("\u2013")  # en-dash
        self.assertIn("-", result2)
        result3 = normalize_morse("_")  # underscore
        self.assertIn("-", result3)

    def test_mixed_separators(self):
        """Spaces between letters, / between words -> correct decode."""
        result = decode_morse("... --- ... / ... --- ...")
        self.assertEqual(result, "SOS SOS")

    def test_ambiguous_separators_warning(self):
        """No clear separator with high error rate -> warning dict."""
        # String of nonsense with no valid Morse groups
        result = decode_morse("xyz abc def ghi jkl")
        self.assertIsInstance(result, dict)
        self.assertEqual(result["warning"], "ambiguous_separators")

    def test_morse_table_completeness(self):
        """MORSE_TABLE contains all 26 letters and 10 digits (36 entries)."""
        self.assertGreaterEqual(len(MORSE_TABLE), 36)
        # Check a few specific entries
        self.assertEqual(MORSE_TABLE[".-"], "A")
        self.assertEqual(MORSE_TABLE["-..."], "B")
        self.assertEqual(MORSE_TABLE[".----"], "1")
        self.assertEqual(MORSE_TABLE["-----"], "0")

    def test_cli_morse_hello(self):
        """CLI: morse --text '.... . .-.. .-.. ---' -> JSON with HELLO."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "morse", "--text", ".... . .-.. .-.. ---"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "morse")
        self.assertEqual(data["plaintext"], "HELLO")

    def test_cli_morse_dit_dah(self):
        """CLI: morse --text 'dit dah dit dit' -> normalizes and decodes."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "morse", "--text", "dit dah dit dit"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "morse")
        # dit dah dit dit normalizes to ". - . ." which decodes to "ETEE"
        self.assertIn("plaintext", data)


# ===================================================================
# CLI Tests
# ===================================================================
class TestCLI(unittest.TestCase):
    """CLI invocation tests for cipher_solver.py."""

    def _run_cli(self, *args):
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "cipher_solver.py",
        )
        return subprocess.run(
            [sys.executable, script] + list(args),
            capture_output=True,
            text=True,
        )

    def test_caesar_all_shifts_output(self):
        """caesar --text 'URYYB' outputs JSON with 26 results sorted by rank."""
        result = self._run_cli("caesar", "--text", "URYYB")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "caesar")
        self.assertIn("results", data)
        self.assertEqual(len(data["results"]), 26)

    def test_caesar_specific_shift(self):
        """caesar --text 'URYYB' --shift 13 outputs single result."""
        result = self._run_cli("caesar", "--text", "URYYB", "--shift", "13")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "caesar")
        self.assertIn("results", data)
        self.assertEqual(len(data["results"]), 1)
        self.assertIn("HELLO", data["results"][0]["plaintext"])

    def test_a1z26_cli_output(self):
        """a1z26 --text '8 5 12 12 15' outputs JSON with HELLO."""
        result = self._run_cli("a1z26", "--text", "8 5 12 12 15")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "a1z26")
        self.assertIn("results", data)
        found = any("HELLO" in r["plaintext"] for r in data["results"])
        self.assertTrue(found, f"HELLO not found in results: {data}")

    def test_atbash_cli_output(self):
        """atbash --text 'SVOOL' outputs JSON with HELLO."""
        result = self._run_cli("atbash", "--text", "SVOOL")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "atbash")
        self.assertEqual(data["plaintext"], "HELLO")

    def test_not_implemented_subcommand(self):
        """frequency subcommand returns error and exit code 1."""
        result = self._run_cli("frequency", "--text", "test")
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stdout)
        self.assertIn("error", data)


if __name__ == "__main__":
    unittest.main()
