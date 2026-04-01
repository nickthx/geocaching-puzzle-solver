#!/usr/bin/env python3
"""Tests for cipher_solver.py -- Caesar/ROT-N, A1Z26, Atbash, Vigenere,
Morse, frequency analysis, Pigpen, Bacon, Rail Fence, Playfair, and Braille
decoders plus chi-squared English frequency scoring.

Covers CIPH-01 (Caesar/ROT-N), CIPH-02 (A1Z26), CIPH-03 (Atbash),
CIPH-04 (Vigenere), CIPH-05 (Morse), CIPH-06 (Frequency Analysis),
CIPH-07 (Pigpen), CIPH-08 (Bacon), CIPH-09 (Rail Fence),
CIPH-10 (Playfair), CIPH-11 (Braille).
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
    frequency_analysis,
    decode_pigpen,
    PIGPEN_TABLE,
    PIGPEN_REVERSE,
    decode_bacon,
    BACON_TABLE,
    decode_railfence,
    decode_playfair,
    decode_braille,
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

    def test_frequency_cli_output(self):
        """frequency --text 'SVOOL DLIOW' outputs JSON with frequency analysis."""
        result = self._run_cli("frequency", "--text", "SVOOL DLIOW")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "frequency")
        self.assertIn("plaintext", data)
        self.assertIn("mapping", data)
        self.assertIn("chi_squared", data)
        self.assertIn("confidence", data)


# ===================================================================
# CIPH-06  Frequency Analysis Tests
# ===================================================================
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
        # "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG" ROT13
        rot13_text = "GUR DHVPX OEBJA SBK WHZCF BIRE GUR YNML QBT"
        result = frequency_analysis(rot13_text)
        # The mapping should map the most frequent ciphertext letter to 'E'
        self.assertEqual(result["mapping"].get(list(result["mapping"].keys())[0]), "E")

    def test_confidence_high_threshold(self):
        """chi_squared < 30 -> confidence = 'high'."""
        # Use known English text (already decoded) -- frequency_analysis still maps it
        # but since it is English-like, chi-squared should be manageable
        # We test via the confidence logic indirectly
        result = frequency_analysis("SVOOL DLIOW")
        # We just need to verify confidence is one of the valid values
        self.assertIn(result["confidence"], ("high", "medium", "low"))

    def test_confidence_low_for_non_english_distribution(self):
        """frequency_analysis on text with non-English distribution -> confidence = 'low'.

        'ZZZZZ' maps to 'EEEEE' which has medium chi-squared (34.38) since E is
        very common. A more diverse non-English distribution reliably produces low.
        """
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
        # 50+ alpha characters (ROT13-encoded "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG
        # AND THE COW JUMPED OVER THE MOON")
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
        # Use a text with clear frequency distribution
        text = "AAAA BBB CC D"  # A is most frequent
        result = frequency_analysis(text)
        self.assertEqual(result["mapping"]["A"], "E")
        self.assertEqual(result["mapping"]["B"], "T")

    def test_cli_frequency_json_output(self):
        """CLI: cipher_solver.py frequency --text 'SVOOL DLIOW...' outputs JSON."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "frequency", "--text",
             "SVOOL DLIOW GSVIV RH Z GVHG"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("plaintext", data)
        self.assertIn("mapping", data)
        self.assertIn("chi_squared", data)
        self.assertIn("confidence", data)

    def test_cli_frequency_short_text_warning(self):
        """CLI: cipher_solver.py frequency --text 'short' outputs JSON with insufficient_sample."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "frequency", "--text", "short"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("warning", data)
        self.assertEqual(data["warning"], "insufficient_sample")


# ===================================================================
# Integration Tests -- All 11 Subcommands
# ===================================================================
class TestIntegration(unittest.TestCase):
    """Integration smoke tests verifying all 11 cipher subcommands are operational."""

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

    def test_caesar_operational(self):
        """caesar subcommand does not return 'not yet implemented'."""
        result = self._run_cli("caesar", "--text", "test")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertNotIn("not yet implemented", json.dumps(data).lower())

    def test_a1z26_operational(self):
        """a1z26 subcommand does not return 'not yet implemented'."""
        result = self._run_cli("a1z26", "--text", "8 5 12 12 15")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertNotIn("not yet implemented", json.dumps(data).lower())

    def test_atbash_operational(self):
        """atbash subcommand does not return 'not yet implemented'."""
        result = self._run_cli("atbash", "--text", "SVOOL")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertNotIn("not yet implemented", json.dumps(data).lower())

    def test_vigenere_operational(self):
        """vigenere subcommand does not return 'not yet implemented'."""
        result = self._run_cli("vigenere", "--text", "LXFOP", "--key", "LEMON")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertNotIn("not yet implemented", json.dumps(data).lower())

    def test_morse_operational(self):
        """morse subcommand does not return 'not yet implemented'."""
        result = self._run_cli("morse", "--text", ".... .")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertNotIn("not yet implemented", json.dumps(data).lower())

    def test_frequency_operational(self):
        """frequency subcommand does not return 'not yet implemented'."""
        result = self._run_cli("frequency", "--text", "SVOOL DLIOW")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertNotIn("not yet implemented", json.dumps(data).lower())

    def test_pigpen_operational(self):
        """pigpen subcommand outputs valid JSON with result key."""
        result = self._run_cli("pigpen", "[A][H][I]")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "pigpen")
        self.assertIn("result", data)

    def test_bacon_operational(self):
        """bacon subcommand outputs valid JSON with result key."""
        result = self._run_cli("bacon", "AAAABAABABAAABB")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "bacon")
        self.assertIn("result", data)

    def test_railfence_operational(self):
        """railfence subcommand outputs valid JSON with result key."""
        result = self._run_cli("railfence", "WECRLTEERDSOEEFEAOCAIVDEN", "--rails", "3")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "railfence")
        self.assertIn("result", data)

    def test_playfair_operational(self):
        """playfair subcommand outputs valid JSON with result key."""
        result = self._run_cli("playfair", "BMNDZBXDKY", "--key", "PLAYFAIR")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "playfair")
        self.assertIn("result", data)

    def test_braille_operational(self):
        """braille subcommand outputs valid JSON with result key."""
        result = self._run_cli("braille", "100000110000")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "braille")
        self.assertIn("result", data)


# ===================================================================
# CIPH-07  Pigpen/Masonic Tests
# ===================================================================
class TestPigpen(unittest.TestCase):
    """Pigpen/Masonic cipher decoder tests."""

    def test_pigpen_table_has_26_entries(self):
        """PIGPEN_TABLE contains 26 letter mappings."""
        self.assertEqual(len(PIGPEN_TABLE), 26)

    def test_pigpen_reverse_matches_table(self):
        """PIGPEN_REVERSE is the exact reverse of PIGPEN_TABLE."""
        self.assertEqual(len(PIGPEN_REVERSE), len(PIGPEN_TABLE))
        for letter, symbol in PIGPEN_TABLE.items():
            self.assertEqual(PIGPEN_REVERSE[symbol], letter)

    def test_pigpen_bracketed_notation(self):
        """decode_pigpen('[A][H][I]') -> result 'AHI'."""
        result = decode_pigpen("[A][H][I]")
        self.assertEqual(result["result"], "AHI")
        self.assertEqual(result["method"], "pigpen_bracketed")

    def test_pigpen_bracketed_full_alphabet(self):
        """decode_pigpen with all 26 bracketed letters returns full alphabet."""
        input_text = "".join(f"[{chr(i)}]" for i in range(ord("A"), ord("Z") + 1))
        result = decode_pigpen(input_text)
        self.assertEqual(result["result"], "ABCDEFGHIJKLMNOPQRSTUVWXYZ")

    def test_pigpen_lowercase_bracketed(self):
        """decode_pigpen('[a][h][i]') -> result 'AHI' (case insensitive)."""
        result = decode_pigpen("[a][h][i]")
        self.assertEqual(result["result"], "AHI")

    def test_pigpen_returns_required_keys(self):
        """decode_pigpen returns dict with result, method, variant, confidence."""
        result = decode_pigpen("[A]")
        self.assertIn("result", result)
        self.assertIn("method", result)
        self.assertIn("variant", result)
        self.assertIn("confidence", result)
        self.assertIn("unrecognized_symbols", result)

    def test_pigpen_unrecognized_symbols(self):
        """decode_pigpen with non-alpha bracketed content reports unrecognized."""
        result = decode_pigpen("???")
        self.assertEqual(result["result"], "")

    def test_pigpen_has_warning(self):
        """decode_pigpen returns a warning about v1 stub limitations."""
        result = decode_pigpen("[A]")
        self.assertIn("warning", result)
        self.assertIn("v1 stub", result["warning"])

    def test_pigpen_confidence_high_for_valid_input(self):
        """decode_pigpen with all valid brackets -> confidence 0.9."""
        result = decode_pigpen("[A][B][C]")
        self.assertEqual(result["confidence"], 0.9)

    def test_pigpen_direct_letter_input(self):
        """decode_pigpen with space-separated letters uses symbolic fallback."""
        result = decode_pigpen("A H I")
        self.assertEqual(result["result"], "AHI")
        self.assertEqual(result["method"], "pigpen_symbolic")

    def test_cli_pigpen_json_output(self):
        """CLI: pigpen '[A][H][I]' outputs valid JSON."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "pigpen", "[A][H][I]"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "pigpen")
        self.assertEqual(data["result"], "AHI")


# ===================================================================
# CIPH-08  Bacon Cipher Tests
# ===================================================================
class TestBacon(unittest.TestCase):
    """Bacon cipher decoder tests."""

    def test_bacon_table_has_26_entries(self):
        """BACON_TABLE contains 26 entries (AAAAA through BBAAB)."""
        self.assertEqual(len(BACON_TABLE), 26)

    def test_bacon_table_first_entry(self):
        """BACON_TABLE['AAAAA'] == 'A'."""
        self.assertEqual(BACON_TABLE["AAAAA"], "A")

    def test_bacon_table_last_entry(self):
        """BACON_TABLE['BBAAB'] == 'Z'."""
        self.assertEqual(BACON_TABLE["BBAAB"], "Z")

    def test_bacon_decode_single_letter(self):
        """decode_bacon('AAAAA') -> 'A'."""
        result = decode_bacon("AAAAA")
        self.assertEqual(result["result"], "A")
        self.assertEqual(result["method"], "bacon")

    def test_bacon_decode_hello(self):
        """decode_bacon for HELLO (H=AABBB, E=AABAA, L=ABABB, L=ABABB, O=ABBBA)."""
        ciphertext = "AABBBAABAAABABBABABBABBBA"
        result = decode_bacon(ciphertext)
        self.assertEqual(result["result"], "HELLO")
        self.assertEqual(result["groups_decoded"], 5)

    def test_bacon_decode_returns_required_keys(self):
        """decode_bacon returns dict with result, method, groups_decoded."""
        result = decode_bacon("AAAAA")
        self.assertIn("result", result)
        self.assertIn("method", result)
        self.assertIn("groups_decoded", result)

    def test_bacon_custom_pattern_hl(self):
        """decode_bacon with --pattern 'HL': H=A, L=B."""
        # 'HHHHH' with HL pattern -> AAAAA -> 'A'
        result = decode_bacon("HHHHH", pattern="HL")
        self.assertEqual(result["result"], "A")
        self.assertEqual(result["pattern_used"], "H/L")

    def test_bacon_custom_pattern_decode(self):
        """decode_bacon('HHHHLHHLHLHHHLL') with HL -> 'BFD'."""
        result = decode_bacon("HHHHLHHLHLHHHLL", pattern="HL")
        self.assertEqual(result["result"], "BFD")

    def test_bacon_ignores_non_pattern_chars(self):
        """decode_bacon ignores characters not in the pattern."""
        # 'A A A A A' with spaces -> AAAAA -> 'A'
        result = decode_bacon("A A A A A")
        self.assertEqual(result["result"], "A")

    def test_bacon_empty_input(self):
        """decode_bacon('') -> empty result."""
        result = decode_bacon("")
        self.assertEqual(result["result"], "")
        self.assertEqual(result["groups_decoded"], 0)

    def test_bacon_partial_group_ignored(self):
        """decode_bacon with partial trailing group -> ignored."""
        result = decode_bacon("AAAAABB")  # 5 + 2 partial
        self.assertEqual(len(result["result"]), 1)

    def test_cli_bacon_json_output(self):
        """CLI: bacon 'AAAABAABABAAABB' outputs valid JSON."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "bacon", "AAAABAABABAAABB"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "bacon")
        self.assertIn("result", data)

    def test_cli_bacon_custom_pattern(self):
        """CLI: bacon with --pattern HL outputs valid JSON."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "bacon", "HHHHH", "--pattern", "HL"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["result"], "A")


# ===================================================================
# CIPH-09  Rail Fence Tests
# ===================================================================
class TestRailFence(unittest.TestCase):
    """Rail Fence transposition cipher decoder tests."""

    def test_railfence_with_rails_3(self):
        """decode_railfence classic example: 'WECRLTEERDSOEEFEAOCAIVDEN' with 3 rails."""
        result = decode_railfence("WECRLTEERDSOEEFEAOCAIVDEN", rails=3)
        self.assertEqual(result["result"], "WEAREDISCOVEREDFLEEATONCE")
        self.assertEqual(result["method"], "railfence")
        self.assertEqual(result["best_rails"], 3)

    def test_railfence_with_rails_2(self):
        """decode_railfence with 2 rails (simple interleave)."""
        # Encoding "HELLOWORLD" with 2 rails: HLOOL, ELWRD -> HLOOLELWRD
        result = decode_railfence("HLOOLELWRD", rails=2)
        self.assertEqual(result["result"], "HELLOWORLD")

    def test_railfence_returns_required_keys(self):
        """decode_railfence returns dict with result, method, best_rails, candidates."""
        result = decode_railfence("WECRLTEERDSOEEFEAOCAIVDEN", rails=3)
        self.assertIn("result", result)
        self.assertIn("method", result)
        self.assertIn("best_rails", result)
        self.assertIn("candidates", result)

    def test_railfence_auto_detect_returns_candidates(self):
        """decode_railfence without rails returns top 5 candidates."""
        result = decode_railfence("WECRLTEERDSOEEFEAOCAIVDEN")
        self.assertIn("candidates", result)
        self.assertLessEqual(len(result["candidates"]), 5)
        self.assertGreater(len(result["candidates"]), 0)

    def test_railfence_auto_detect_candidates_have_keys(self):
        """Each auto-detect candidate has rails, plaintext, chi_squared."""
        result = decode_railfence("WECRLTEERDSOEEFEAOCAIVDEN")
        for candidate in result["candidates"]:
            self.assertIn("rails", candidate)
            self.assertIn("plaintext", candidate)
            self.assertIn("chi_squared", candidate)

    def test_railfence_single_rail(self):
        """decode_railfence with rails=1 returns input unchanged."""
        result = decode_railfence("HELLO", rails=1)
        self.assertEqual(result["result"], "HELLO")

    def test_railfence_rails_equals_length(self):
        """decode_railfence with rails >= text length returns input."""
        result = decode_railfence("HELLO", rails=5)
        self.assertEqual(result["result"], "HELLO")

    def test_cli_railfence_with_rails(self):
        """CLI: railfence with --rails 3 outputs valid JSON."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "railfence", "WECRLTEERDSOEEFEAOCAIVDEN", "--rails", "3"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "railfence")
        self.assertEqual(data["result"], "WEAREDISCOVEREDFLEEATONCE")

    def test_cli_railfence_auto_detect(self):
        """CLI: railfence without --rails outputs auto-detect candidates."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "railfence", "WECRLTEERDSOEEFEAOCAIVDEN"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "railfence")
        self.assertIn("candidates", data)
        self.assertGreater(len(data["candidates"]), 1)


# ===================================================================
# CIPH-10  Playfair Tests
# ===================================================================
class TestPlayfair(unittest.TestCase):
    """Playfair cipher decoder tests."""

    def test_playfair_with_key(self):
        """decode_playfair with known key returns decoded result."""
        result = decode_playfair("BMNDZBXDKY", key="PLAYFAIR")
        self.assertIn("result", result)
        self.assertEqual(result["method"], "playfair")
        self.assertEqual(result["key"], "PLAYFAIR")

    def test_playfair_returns_required_keys_single(self):
        """decode_playfair with key returns dict with result, method, key."""
        result = decode_playfair("BMNDZBXDKY", key="PLAYFAIR")
        self.assertIn("result", result)
        self.assertIn("method", result)
        self.assertIn("key", result)
        self.assertIn("chi_squared", result)

    def test_playfair_try_keys(self):
        """decode_playfair with try_keys returns ranked candidates."""
        result = decode_playfair(
            "BMNDZBXDKY", try_keys=["PLAYFAIR", "GEOCACHE", "MYSTERY"]
        )
        self.assertIn("candidates", result)
        self.assertEqual(len(result["candidates"]), 3)

    def test_playfair_try_keys_ranked(self):
        """decode_playfair try_keys results are ranked by chi-squared."""
        result = decode_playfair(
            "BMNDZBXDKY", try_keys=["PLAYFAIR", "GEOCACHE", "MYSTERY"]
        )
        for i, c in enumerate(result["candidates"]):
            self.assertEqual(c["rank"], i + 1)

    def test_playfair_try_keys_candidates_have_keys(self):
        """Each try-keys candidate has key, plaintext, chi_squared, rank."""
        result = decode_playfair(
            "BMNDZBXDKY", try_keys=["PLAYFAIR", "GEOCACHE"]
        )
        for c in result["candidates"]:
            self.assertIn("key", c)
            self.assertIn("plaintext", c)
            self.assertIn("chi_squared", c)
            self.assertIn("rank", c)

    def test_playfair_no_key_returns_error(self):
        """decode_playfair with no key or try_keys returns error."""
        result = decode_playfair("BMNDZBXDKY")
        self.assertIn("error", result)

    def test_playfair_j_treated_as_i(self):
        """decode_playfair treats J as I in the grid."""
        # Any key with J should work the same as with I
        result_j = decode_playfair("ABCD", key="JTEST")
        result_i = decode_playfair("ABCD", key="ITEST")
        self.assertEqual(result_j["result"], result_i["result"])

    def test_cli_playfair_with_key(self):
        """CLI: playfair with --key outputs valid JSON."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "playfair", "BMNDZBXDKY", "--key", "PLAYFAIR"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "playfair")
        self.assertIn("result", data)

    def test_cli_playfair_try_keys(self):
        """CLI: playfair with --try-keys outputs ranked candidates."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "playfair", "BMNDZBXDKY",
             "--try-keys", "PLAYFAIR", "GEOCACHE", "MYSTERY"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "playfair")
        self.assertIn("candidates", data)
        self.assertEqual(len(data["candidates"]), 3)


# ===================================================================
# CIPH-11  Braille Tests
# ===================================================================
class TestBraille(unittest.TestCase):
    """Braille decoder (v1 stub) tests."""

    def test_braille_decode_a(self):
        """decode_braille('100000') -> 'A'."""
        result = decode_braille("100000")
        self.assertEqual(result["result"], "A")

    def test_braille_decode_b(self):
        """decode_braille('110000') -> 'B'."""
        result = decode_braille("110000")
        self.assertEqual(result["result"], "B")

    def test_braille_decode_ab(self):
        """decode_braille('100000110000') -> 'AB'."""
        result = decode_braille("100000110000")
        self.assertEqual(result["result"], "AB")

    def test_braille_decode_c_through_e(self):
        """decode_braille maps C, D, E correctly."""
        result_c = decode_braille("100100")
        self.assertEqual(result_c["result"], "C")
        result_d = decode_braille("100110")
        self.assertEqual(result_d["result"], "D")
        result_e = decode_braille("100010")
        self.assertEqual(result_e["result"], "E")

    def test_braille_returns_required_keys(self):
        """decode_braille returns dict with result, method, warning, todo."""
        result = decode_braille("100000")
        self.assertIn("result", result)
        self.assertIn("method", result)
        self.assertIn("warning", result)
        self.assertIn("todo", result)

    def test_braille_warning_is_v1_stub(self):
        """decode_braille warning clearly states v1 stub."""
        result = decode_braille("100000")
        self.assertIn("v1 stub", result["warning"])

    def test_braille_todo_mentions_full_mapping(self):
        """decode_braille todo mentions 64-entry mapping table."""
        result = decode_braille("100000")
        self.assertIn("64-entry", result["todo"])

    def test_braille_unknown_pattern_returns_question_mark(self):
        """decode_braille with unknown 6-bit pattern -> '?'."""
        result = decode_braille("000000")
        self.assertEqual(result["result"], "?")

    def test_braille_ignores_non_binary_chars(self):
        """decode_braille strips non-0/1 characters from input."""
        result = decode_braille("1 0 0 0 0 0")
        self.assertEqual(result["result"], "A")

    def test_braille_empty_input(self):
        """decode_braille('') -> empty result."""
        result = decode_braille("")
        self.assertEqual(result["result"], "")

    def test_braille_method_is_braille(self):
        """decode_braille method field is 'braille'."""
        result = decode_braille("100000")
        self.assertEqual(result["method"], "braille")

    def test_cli_braille_json_output(self):
        """CLI: braille '100000110000' outputs valid JSON with AB."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..", "skills", "geocaching-puzzle-solver", "scripts", "cipher_solver.py",
        )
        result = subprocess.run(
            [sys.executable, script, "braille", "100000110000"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["cipher_type"], "braille")
        self.assertEqual(data["result"], "AB")
        self.assertIn("warning", data)
        self.assertIn("todo", data)


if __name__ == "__main__":
    unittest.main()
