#!/usr/bin/env python3
"""cipher_solver.py -- Decode common geocaching ciphers.

Subcommands: caesar, a1z26, atbash, vigenere, morse, frequency,
             pigpen, bacon, railfence, playfair, braille

Usage:
    python cipher_solver.py caesar --text "URYYB"
    python cipher_solver.py caesar --text "URYYB" --shift 13
    python cipher_solver.py a1z26 --text "8 5 12 12 15"
    python cipher_solver.py a1z26 --text "19 22 15 15 12" --variant reversed
    python cipher_solver.py atbash --text "SVOOL"
    python cipher_solver.py pigpen "[A][H][I]"
    python cipher_solver.py bacon "AAAABAABABAAABB"
    python cipher_solver.py railfence "WECRLTEERDSOEEFEAOCAIVDEN" --rails 3
    python cipher_solver.py playfair "BMNDZBXDKYBEJVDMUIXMMNUVIF" --key "PLAYFAIR"
    python cipher_solver.py braille "100000110000"

Output: JSON to stdout.
"""

from __future__ import annotations

import argparse
import json
import re
import string
import sys
from collections import Counter


# ===================================================================
# Constants
# ===================================================================

ENGLISH_FREQ: dict[str, float] = {
    "E": 12.7,
    "T": 9.1,
    "A": 8.2,
    "O": 7.5,
    "I": 7.0,
    "N": 6.7,
    "S": 6.3,
    "H": 6.1,
    "R": 6.0,
    "D": 4.3,
    "L": 4.0,
    "C": 2.8,
    "U": 2.8,
    "M": 2.4,
    "W": 2.4,
    "F": 2.2,
    "G": 2.0,
    "Y": 2.0,
    "P": 1.9,
    "B": 1.5,
    "V": 1.0,
    "K": 0.8,
    "J": 0.15,
    "X": 0.15,
    "Q": 0.10,
    "Z": 0.07,
}


# ===================================================================
# Chi-Squared Scoring
# ===================================================================

def calculate_chi_squared(text: str) -> float:
    """Calculate chi-squared statistic vs English letter frequency distribution.

    Lower values indicate text that is more English-like. Returns 0.0 for
    empty text (no letters) to avoid division by zero.

    Args:
        text: Arbitrary text to score.

    Returns:
        Chi-squared statistic as a float.
    """
    letters_only = "".join(c.upper() for c in text if c.isalpha())
    n = len(letters_only)
    if n == 0:
        return 0.0

    observed_counts = Counter(letters_only)
    chi_squared = 0.0
    for letter, freq in ENGLISH_FREQ.items():
        expected = (freq / 100.0) * n
        observed = observed_counts.get(letter, 0)
        if expected > 0:
            chi_squared += ((observed - expected) ** 2) / expected

    return round(chi_squared, 4)


# ===================================================================
# Caesar / ROT-N Decoder
# ===================================================================

def decode_caesar(
    text: str,
    shift: int = 0,
    variant: str = "letters",
) -> str:
    """Decode Caesar cipher with specified shift and character set.

    Args:
        text: Ciphertext to decode.
        shift: Number of positions to shift (0-25 for letters, 0-9 for rot5,
               0-93 for rot47).
        variant: One of 'letters', 'rot13', 'rot5', 'rot18', 'rot47'.

    Returns:
        Decoded plaintext string.
    """
    if variant == "rot13":
        return decode_caesar(text, shift=13, variant="letters")

    if variant == "rot18":
        # ROT13 on letters + ROT5 on digits
        result = decode_caesar(text, shift=13, variant="letters")
        result = decode_caesar(result, shift=5, variant="rot5")
        return result

    if variant == "letters":
        chars: list[str] = []
        for c in text:
            if c.isupper():
                chars.append(chr((ord(c) - ord("A") + shift) % 26 + ord("A")))
            elif c.islower():
                chars.append(chr((ord(c) - ord("a") + shift) % 26 + ord("a")))
            else:
                chars.append(c)
        return "".join(chars)

    if variant == "rot5":
        return "".join(
            chr((ord(c) - ord("0") + shift) % 10 + ord("0"))
            if c.isdigit()
            else c
            for c in text
        )

    if variant == "rot47":
        return "".join(
            chr((ord(c) - 33 + shift) % 94 + 33)
            if 33 <= ord(c) <= 126
            else c
            for c in text
        )

    # Unknown variant: return as-is
    return text


def decode_caesar_all_shifts(
    text: str,
    variant: str = "letters",
) -> list[dict]:
    """Try all shifts for the given variant and rank by English-likeness.

    Args:
        text: Ciphertext to decode.
        variant: Character set variant ('letters', 'rot5', 'rot47').

    Returns:
        List of dicts sorted by chi-squared (ascending), each containing
        shift, plaintext, chi_squared, and rank fields.
    """
    if variant == "rot5":
        max_shift = 10
    elif variant == "rot47":
        max_shift = 94
    else:
        max_shift = 26

    results: list[dict] = []
    for shift in range(max_shift):
        plaintext = decode_caesar(text, shift=shift, variant=variant)
        chi_sq = calculate_chi_squared(plaintext)
        results.append(
            {
                "shift": shift,
                "plaintext": plaintext,
                "chi_squared": chi_sq,
            }
        )

    # Sort by chi-squared (lower = more English-like)
    results.sort(key=lambda r: r["chi_squared"])
    for i, r in enumerate(results):
        r["rank"] = i + 1

    return results


# ===================================================================
# A1Z26 Letter-Number Decoder
# ===================================================================

def decode_a1z26(
    text: str,
    variant: str = "standard",
) -> str | list[dict]:
    """Decode A1Z26 letter-number cipher.

    Args:
        text: Input string containing numbers separated by spaces, dashes,
              commas, dots, or other non-digit characters.
        variant: One of 'standard' (A=1), 'reversed' (A=26), or 'auto'
                 (try all variants including ASCII offset detection).

    Returns:
        Decoded plaintext string for 'standard' and 'reversed' variants.
        List of dicts with variant/plaintext/score for 'auto' variant.
    """
    numbers = [int(n) for n in re.findall(r"\d+", text)]

    if not numbers:
        if variant == "auto":
            return []
        return ""

    if variant == "standard":
        return "".join(
            chr(n + 64) for n in numbers if 1 <= n <= 26
        )

    if variant == "reversed":
        return "".join(
            chr(27 - n + 64) for n in numbers if 1 <= n <= 26
        )

    if variant == "auto":
        # Try standard
        standard_text = decode_a1z26(text, "standard")
        standard_score = calculate_chi_squared(standard_text)

        # Try reversed
        reversed_text = decode_a1z26(text, "reversed")
        reversed_score = calculate_chi_squared(reversed_text)

        results: list[dict] = [
            {
                "variant": "standard",
                "plaintext": standard_text,
                "score": standard_score,
            },
            {
                "variant": "reversed",
                "plaintext": reversed_text,
                "score": reversed_score,
            },
        ]

        # ASCII offset detection: if all numbers >= 65 and <= 90
        if numbers and all(65 <= n <= 90 for n in numbers):
            ascii_text = "".join(chr(n) for n in numbers)
            ascii_score = calculate_chi_squared(ascii_text)
            results.append(
                {
                    "variant": "ascii_uppercase",
                    "plaintext": ascii_text,
                    "score": ascii_score,
                }
            )
        elif numbers and all(97 <= n <= 122 for n in numbers):
            ascii_text = "".join(chr(n) for n in numbers)
            ascii_score = calculate_chi_squared(ascii_text)
            results.append(
                {
                    "variant": "ascii_lowercase",
                    "plaintext": ascii_text,
                    "score": ascii_score,
                }
            )
        else:
            # Try subtracting common offsets to see if result is A-Z
            for offset_name, offset_val in [("offset_64", 64), ("offset_96", 96)]:
                adjusted = [n - offset_val for n in numbers]
                if all(1 <= a <= 26 for a in adjusted):
                    offset_text = "".join(chr(a + 64) for a in adjusted)
                    offset_score = calculate_chi_squared(offset_text)
                    results.append(
                        {
                            "variant": offset_name,
                            "plaintext": offset_text,
                            "score": offset_score,
                        }
                    )

        # Sort by score ascending (lower chi-squared = better)
        results.sort(key=lambda r: r["score"])
        return results

    # Unknown variant: return as-is
    return ""


# ===================================================================
# Atbash Decoder
# ===================================================================

def decode_atbash(text: str) -> str:
    """Decode Atbash cipher (reverse-alphabet substitution).

    Atbash is self-inverse: encoding and decoding are the same operation.
    A <-> Z, B <-> Y, C <-> X, etc. Case is preserved. Non-alphabetic
    characters pass through unchanged.

    Args:
        text: Input text to decode.

    Returns:
        Decoded plaintext string.
    """
    forward = string.ascii_uppercase + string.ascii_lowercase
    reverse = forward[:26][::-1] + forward[26:][::-1]
    trans = str.maketrans(forward, reverse)
    return text.translate(trans)


# ===================================================================
# Vigenere Decoder
# ===================================================================

def decode_vigenere(
    text: str,
    key: str | None = None,
    try_keys: list[str] | None = None,
) -> str | list[dict]:
    """Decode Vigenere polyalphabetic cipher.

    When *key* is provided, returns the decoded plaintext string directly.
    When *try_keys* is provided (list of candidate keys), returns a list of
    result dicts ranked by chi-squared (lower = more English-like).

    The key advances only on alphabetic characters; non-alpha characters
    pass through unchanged and do not consume a key position.

    Args:
        text: Ciphertext to decode.
        key: Known decryption key (mutually exclusive with try_keys).
        try_keys: List of candidate keys to try and rank.

    Returns:
        Decoded plaintext string (if key given), or list of ranked result
        dicts (if try_keys given).
    """
    if try_keys is not None:
        results: list[dict] = []
        for candidate in try_keys:
            plaintext = _vigenere_decode_with_key(text, candidate)
            chi_sq = calculate_chi_squared(plaintext)
            results.append(
                {
                    "key": candidate.upper(),
                    "plaintext": plaintext,
                    "chi_squared": chi_sq,
                }
            )
        results.sort(key=lambda r: r["chi_squared"])
        for i, r in enumerate(results):
            r["rank"] = i + 1
        return results

    if key is not None:
        return _vigenere_decode_with_key(text, key)

    # Neither key nor try_keys provided -- caller error
    return text


def _vigenere_decode_with_key(text: str, key: str) -> str:
    """Internal: decode *text* with a single known Vigenere *key*."""
    key = key.upper()
    key_len = len(key)
    result: list[str] = []
    key_index = 0

    for c in text:
        if c.isalpha():
            shift = ord(key[key_index % key_len]) - ord("A")
            if c.isupper():
                result.append(chr((ord(c) - ord("A") - shift) % 26 + ord("A")))
            else:
                result.append(chr((ord(c) - ord("a") - shift) % 26 + ord("a")))
            key_index += 1
        else:
            result.append(c)

    return "".join(result)


# ===================================================================
# Morse Code Decoder
# ===================================================================

MORSE_TABLE: dict[str, str] = {
    ".-": "A",
    "-...": "B",
    "-.-.": "C",
    "-..": "D",
    ".": "E",
    "..-.": "F",
    "--.": "G",
    "....": "H",
    "..": "I",
    ".---": "J",
    "-.-": "K",
    ".-..": "L",
    "--": "M",
    "-.": "N",
    "---": "O",
    ".--.": "P",
    "--.-": "Q",
    ".-.": "R",
    "...": "S",
    "-": "T",
    "..-": "U",
    "...-": "V",
    ".--": "W",
    "-..-": "X",
    "-.--": "Y",
    "--..": "Z",
    ".----": "1",
    "..---": "2",
    "...--": "3",
    "....-": "4",
    ".....": "5",
    "-....": "6",
    "--...": "7",
    "---..": "8",
    "----.": "9",
    "-----": "0",
}


def normalize_morse(text: str) -> str:
    """Normalize various Morse input representations to standard dot/dash.

    Handles:
    - dit/dah word forms -> dot/dash
    - Binary 0/1 -> dot/dash
    - Unicode dashes (em-dash, en-dash) and underscore -> ASCII dash

    Args:
        text: Raw Morse input in any supported format.

    Returns:
        Normalized string with only dots, dashes, spaces, and separators.
    """
    text = text.lower()
    # Replace word forms first (before single-char replacements)
    text = text.replace("dit", ".").replace("dah", "-")
    # Binary representation
    text = text.replace("0", ".").replace("1", "-")
    # Unicode dash variants
    text = text.replace("\u2014", "-")  # em-dash
    text = text.replace("\u2013", "-")  # en-dash
    text = text.replace("_", "-")  # underscore
    return text


def decode_morse(text: str) -> str | dict:
    """Decode Morse code with automatic separator detection.

    Supports word separators ``/`` and ``|``.  Within words, individual
    letter codes are separated by spaces.

    If more than 10% of decoded characters are unrecognised (``?``), the
    function returns a dict with a ``warning`` key set to
    ``"ambiguous_separators"`` instead of a plain string.

    Args:
        text: Morse code text (dots/dashes, dit/dah, binary, etc.).

    Returns:
        Decoded plaintext string, or dict with ``plaintext`` and ``warning``
        keys when the separator situation is ambiguous.
    """
    text = normalize_morse(text)

    # Detect word separator: / or |
    if "/" in text or "|" in text:
        word_sep = "/" if "/" in text else "|"
        words = text.split(word_sep)
        decoded_words: list[str] = []
        for word in words:
            codes = word.split()
            decoded_words.append(
                "".join(MORSE_TABLE.get(code.strip(), "?") for code in codes if code.strip())
            )
        decoded = " ".join(decoded_words)
    else:
        # No explicit word separator: split on spaces as letter separator
        codes = text.split()
        decoded = "".join(MORSE_TABLE.get(code, "?") for code in codes if code)

    # Check for ambiguous decode (high error rate)
    if decoded and decoded.count("?") / len(decoded) > 0.1:
        return {"plaintext": decoded, "warning": "ambiguous_separators"}

    return decoded


# ===================================================================
# Frequency Analysis (Generic Monoalphabetic Substitution)
# ===================================================================

def frequency_analysis(ciphertext: str) -> dict:
    """Analyze letter frequency and produce a substitution mapping.

    Maps the most frequent ciphertext letter to the most common English
    letter (E), second-most to T, etc.  Scores the resulting plaintext
    with chi-squared and assigns a confidence level.

    Args:
        ciphertext: Text to analyze.

    Returns:
        Dict with keys: plaintext, mapping, chi_squared, confidence.
        If text has < 50 alpha characters, includes warning key
        ``"insufficient_sample"``.
    """
    letters_only = "".join(c.upper() for c in ciphertext if c.isalpha())

    if not letters_only:
        return {
            "plaintext": "",
            "mapping": {},
            "chi_squared": 0.0,
            "confidence": "low",
        }

    # Count ciphertext letter frequencies
    cipher_freq = Counter(letters_only)
    cipher_ordered = [letter for letter, _count in cipher_freq.most_common()]

    # English letters sorted by frequency (most common first)
    english_ordered = sorted(
        ENGLISH_FREQ.keys(),
        key=lambda k: ENGLISH_FREQ[k],
        reverse=True,
    )

    # Build mapping: most-frequent cipher letter -> E, next -> T, etc.
    mapping: dict[str, str] = dict(zip(cipher_ordered, english_ordered))

    # Apply mapping to original text, preserving case and non-alpha chars
    result_chars: list[str] = []
    for c in ciphertext:
        if c.isalpha():
            mapped = mapping.get(c.upper(), c.upper())
            result_chars.append(mapped.lower() if c.islower() else mapped)
        else:
            result_chars.append(c)
    plaintext = "".join(result_chars)

    # Score the plaintext
    chi_squared = calculate_chi_squared(plaintext)

    # Determine confidence
    if chi_squared < 30:
        confidence = "high"
    elif chi_squared < 50:
        confidence = "medium"
    else:
        confidence = "low"

    result: dict = {
        "plaintext": plaintext,
        "mapping": mapping,
        "chi_squared": round(chi_squared, 2),
        "confidence": confidence,
    }

    if len(letters_only) < 50:
        result["warning"] = "insufficient_sample"

    return result


# ===================================================================
# Pigpen / Masonic Cipher Decoder
# ===================================================================

# Standard Pigpen mapping: bracketed notation -> letter
# The Pigpen cipher maps letters to geometric shapes based on a grid.
# We support bracketed notation like [A], [B], etc. as well as Unicode
# box-drawing symbols and a reverse lookup from common notations.
PIGPEN_TABLE: dict[str, str] = {
    "A": "J",   "B": "KL",  "C": "NOP",
    # Standard grid 1 (no dots): A-I map to 3x3 grid
    # Standard grid 2 (with dots): J-R map to 3x3 grid
    # X grid (no dots): S, T, U, V
    # X grid (with dots): W, X, Y, Z
}

# Full Pigpen lookup: letter -> symbolic representation
# Using bracketed text notation since Unicode Pigpen symbols are not standardized
PIGPEN_TABLE = {
    "A": "_|",   "B": "|_|",  "C": "|_",
    "D": "_|.",  "E": "|_|.", "F": "|_.",
    "G": " |",   "H": "| |",  "I": "| ",
    "J": "_|*",  "K": "|_|*", "L": "|_*",
    "M": "_|**", "N": "|_|**","O": "|_**",
    "P": " |*",  "Q": "| |*", "R": "| *",
    "S": "/\\",  "T": "\\/",  "U": "<>",
    "V": "><",   "W": "/\\*", "X": "\\/*",
    "Y": "<>*",  "Z": "><*",
}

# Reverse lookup: representation -> letter
PIGPEN_REVERSE: dict[str, str] = {v: k for k, v in PIGPEN_TABLE.items()}


def decode_pigpen(ciphertext: str, variant: str = "standard") -> dict:
    """Decode Pigpen/Masonic cipher from bracketed notation.

    Supports bracketed notation like ``[A][H][I]`` where each bracket
    contains the letter label from the Pigpen grid.  Also attempts to
    parse comma-separated or space-separated symbol descriptions.

    This is a v1 stub that handles bracketed letter notation reliably.
    Full Unicode/image-based Pigpen recognition requires Phase 5
    intelligence layer.

    Args:
        ciphertext: Pigpen-encoded text in bracketed notation or
                    symbolic representation.
        variant: Grid variant (default: 'standard').

    Returns:
        Dict with keys: result, method, variant, confidence,
        unrecognized_symbols.
    """
    result_chars: list[str] = []
    unrecognized: list[str] = []

    # Try bracketed notation first: [A], [B], etc.
    bracketed = re.findall(r"\[([A-Za-z])\]", ciphertext)
    if bracketed:
        for letter in bracketed:
            upper = letter.upper()
            if upper in PIGPEN_TABLE:
                result_chars.append(upper)
            else:
                unrecognized.append(f"[{letter}]")
        confidence = 0.9 if not unrecognized else 0.5
        return {
            "result": "".join(result_chars),
            "method": "pigpen_bracketed",
            "variant": variant,
            "confidence": confidence,
            "unrecognized_symbols": unrecognized,
            "warning": "v1 stub: only bracketed notation [A]-[Z] is supported; "
                       "image-based Pigpen recognition requires future enhancement",
        }

    # Try symbolic representation lookup
    # Split on spaces or commas
    tokens = re.split(r"[,\s]+", ciphertext.strip())
    for token in tokens:
        token = token.strip()
        if not token:
            continue
        if token.upper() in PIGPEN_TABLE:
            result_chars.append(token.upper())
        elif token in PIGPEN_REVERSE:
            result_chars.append(PIGPEN_REVERSE[token])
        else:
            unrecognized.append(token)

    confidence = 0.7 if not unrecognized else 0.3

    return {
        "result": "".join(result_chars),
        "method": "pigpen_symbolic",
        "variant": variant,
        "confidence": confidence,
        "unrecognized_symbols": unrecognized,
        "warning": "v1 stub: only bracketed notation [A]-[Z] and direct letter input "
                   "supported; image-based Pigpen recognition requires future enhancement",
    }


# ===================================================================
# Bacon Cipher Decoder
# ===================================================================

BACON_TABLE: dict[str, str] = {
    "AAAAA": "A", "AAAAB": "B", "AAABA": "C", "AAABB": "D",
    "AABAA": "E", "AABAB": "F", "AABBA": "G", "AABBB": "H",
    "ABAAA": "I", "ABAAB": "J", "ABABA": "K", "ABABB": "L",
    "ABBAA": "M", "ABBAB": "N", "ABBBA": "O", "ABBBB": "P",
    "BAAAA": "Q", "BAAAB": "R", "BAABA": "S", "BAABB": "T",
    "BABAA": "U", "BABAB": "V", "BABBA": "W", "BABBB": "X",
    "BBAAA": "Y", "BBAAB": "Z",
}


def decode_bacon(ciphertext: str, pattern: str = "AB") -> dict:
    """Decode Bacon cipher from binary A/B groups.

    The Bacon cipher encodes each letter as a 5-character sequence of
    two symbols (traditionally A and B).  This function normalizes the
    input to A/B, splits into 5-char groups, and decodes via lookup.

    Args:
        ciphertext: Bacon-encoded text (e.g., ``"AAAABAABABAAABB"``).
        pattern: Two-character string where first char maps to A and
                 second maps to B.  Default ``"AB"``.  Use ``"HL"`` to
                 treat H as A and L as B, for example.

    Returns:
        Dict with keys: result, method, groups_decoded.
    """
    # Normalize input to A/B using the pattern
    char_a = pattern[0].upper() if len(pattern) >= 1 else "A"
    char_b = pattern[1].upper() if len(pattern) >= 2 else "B"

    # Extract only the pattern characters from the input
    normalized = ""
    for c in ciphertext.upper():
        if c == char_a:
            normalized += "A"
        elif c == char_b:
            normalized += "B"
        # Skip all other characters (spaces, punctuation, etc.)

    # Split into groups of 5
    groups: list[str] = []
    for i in range(0, len(normalized) - 4, 5):
        groups.append(normalized[i:i + 5])

    # Decode each group
    decoded: list[str] = []
    groups_decoded = 0
    for group in groups:
        if group in BACON_TABLE:
            decoded.append(BACON_TABLE[group])
            groups_decoded += 1
        else:
            decoded.append("?")

    return {
        "result": "".join(decoded),
        "method": "bacon",
        "groups_decoded": groups_decoded,
        "total_groups": len(groups),
        "pattern_used": f"{char_a}/{char_b}",
    }


# ===================================================================
# Rail Fence Transposition Cipher Decoder
# ===================================================================

def decode_railfence(
    ciphertext: str,
    rails: int | None = None,
    max_rails: int = 10,
) -> dict:
    """Decode Rail Fence transposition cipher.

    The Rail Fence cipher writes plaintext in a zigzag pattern across
    a number of rails, then reads off each rail to form the ciphertext.
    Decoding reverses this process.

    When *rails* is specified, returns a single decode.  When *rails*
    is ``None``, tries all rail counts from 2 to *max_rails* and ranks
    candidates by chi-squared score against English frequency.

    Args:
        ciphertext: Rail Fence-encrypted text.
        rails: Known number of rails (or ``None`` to auto-detect).
        max_rails: Maximum rails to try in auto-detect mode (default 10).

    Returns:
        Dict with keys: result, method, best_rails, candidates.
    """

    def decode_with_rails(text: str, num_rails: int) -> str:
        """Reconstruct plaintext from rail fence with given rail count."""
        n = len(text)
        if num_rails <= 1 or num_rails >= n:
            return text

        # Build the zigzag pattern to determine character positions
        pattern = [0] * n
        rail = 0
        direction = 1
        for i in range(n):
            pattern[i] = rail
            if rail == 0:
                direction = 1
            elif rail == num_rails - 1:
                direction = -1
            rail += direction

        # Count chars per rail
        rail_counts = [0] * num_rails
        for r in pattern:
            rail_counts[r] += 1

        # Split ciphertext into rail segments
        rail_strings: list[str] = []
        pos = 0
        for count in rail_counts:
            rail_strings.append(text[pos:pos + count])
            pos += count

        # Reconstruct by reading zigzag pattern
        rail_indices = [0] * num_rails
        result_chars: list[str] = []
        for i in range(n):
            r = pattern[i]
            result_chars.append(rail_strings[r][rail_indices[r]])
            rail_indices[r] += 1

        return "".join(result_chars)

    if rails is not None:
        plaintext = decode_with_rails(ciphertext, rails)
        chi_sq = calculate_chi_squared(plaintext)
        return {
            "result": plaintext,
            "method": "railfence",
            "best_rails": rails,
            "candidates": [
                {
                    "rails": rails,
                    "plaintext": plaintext,
                    "chi_squared": chi_sq,
                }
            ],
        }

    # Auto-detect: try rails 2 to max_rails
    candidates: list[dict] = []
    for num_rails in range(2, min(max_rails + 1, len(ciphertext))):
        plaintext = decode_with_rails(ciphertext, num_rails)
        chi_sq = calculate_chi_squared(plaintext)
        candidates.append(
            {
                "rails": num_rails,
                "plaintext": plaintext,
                "chi_squared": chi_sq,
            }
        )

    # Sort by chi-squared (lower = more English-like)
    candidates.sort(key=lambda c: c["chi_squared"])

    # Return top 5
    top = candidates[:5]
    best_rails = top[0]["rails"] if top else 2

    return {
        "result": top[0]["plaintext"] if top else ciphertext,
        "method": "railfence",
        "best_rails": best_rails,
        "candidates": top,
    }


# ===================================================================
# Playfair Cipher Decoder
# ===================================================================

def decode_playfair(
    ciphertext: str,
    key: str | None = None,
    try_keys: list[str] | None = None,
) -> dict:
    """Decode Playfair cipher using a 5x5 keyword grid.

    The Playfair cipher encrypts pairs of letters (digraphs) using a
    5x5 grid built from a keyword.  I and J share a cell.

    When *key* is specified, returns a single decode.  When *try_keys*
    is provided, tries each keyword and ranks results by chi-squared.

    Args:
        ciphertext: Playfair-encrypted text (uppercase, even length).
        key: Known keyword for the grid.
        try_keys: List of candidate keywords to try and rank.

    Returns:
        Dict with keys: result, method, and either key or candidates.
    """

    def build_playfair_grid(keyword: str) -> list[list[str]]:
        """Build 5x5 Playfair grid from keyword (I/J combined)."""
        seen: set[str] = set()
        grid_chars: list[str] = []

        for c in keyword.upper():
            if c == "J":
                c = "I"
            if c.isalpha() and c not in seen:
                seen.add(c)
                grid_chars.append(c)

        for c in string.ascii_uppercase:
            if c == "J":
                continue
            if c not in seen:
                seen.add(c)
                grid_chars.append(c)

        # Build 5x5 grid
        grid: list[list[str]] = []
        for i in range(0, 25, 5):
            grid.append(grid_chars[i:i + 5])
        return grid

    def find_position(grid: list[list[str]], char: str) -> tuple[int, int]:
        """Find row, col of a character in the Playfair grid."""
        if char == "J":
            char = "I"
        for r in range(5):
            for c in range(5):
                if grid[r][c] == char:
                    return (r, c)
        return (0, 0)  # Fallback

    def decode_digraph(
        grid: list[list[str]], a: str, b: str
    ) -> tuple[str, str]:
        """Decode a single digraph using Playfair rules.

        Same row: shift left.  Same column: shift up.
        Rectangle: swap corners (same row, other col).
        """
        r1, c1 = find_position(grid, a)
        r2, c2 = find_position(grid, b)

        if r1 == r2:
            # Same row: shift left
            return grid[r1][(c1 - 1) % 5], grid[r2][(c2 - 1) % 5]
        elif c1 == c2:
            # Same column: shift up
            return grid[(r1 - 1) % 5][c1], grid[(r2 - 1) % 5][c2]
        else:
            # Rectangle: swap columns
            return grid[r1][c2], grid[r2][c1]

    def playfair_decode(text: str, keyword: str) -> str:
        """Decode full Playfair ciphertext with given keyword."""
        grid = build_playfair_grid(keyword)

        # Clean input: uppercase, replace J with I, remove non-alpha
        clean = "".join(
            c if c != "J" else "I"
            for c in text.upper()
            if c.isalpha()
        )

        # Pad to even length if needed
        if len(clean) % 2 != 0:
            clean += "X"

        # Decode digraphs
        result: list[str] = []
        for i in range(0, len(clean), 2):
            a, b = decode_digraph(grid, clean[i], clean[i + 1])
            result.append(a)
            result.append(b)

        return "".join(result)

    if key is not None:
        plaintext = playfair_decode(ciphertext, key)
        chi_sq = calculate_chi_squared(plaintext)
        return {
            "result": plaintext,
            "method": "playfair",
            "key": key.upper(),
            "chi_squared": chi_sq,
        }

    if try_keys is not None:
        candidates: list[dict] = []
        for candidate_key in try_keys:
            plaintext = playfair_decode(ciphertext, candidate_key)
            chi_sq = calculate_chi_squared(plaintext)
            candidates.append(
                {
                    "key": candidate_key.upper(),
                    "plaintext": plaintext,
                    "chi_squared": chi_sq,
                }
            )
        candidates.sort(key=lambda c: c["chi_squared"])
        for i, c in enumerate(candidates):
            c["rank"] = i + 1

        return {
            "result": candidates[0]["plaintext"] if candidates else "",
            "method": "playfair",
            "candidates": candidates,
        }

    return {
        "result": "",
        "method": "playfair",
        "error": "Provide --key or --try-keys",
    }


# ===================================================================
# Braille Decoder (v1 Stub)
# ===================================================================

def decode_braille(ciphertext: str, fmt: str = "binary") -> dict:
    """Decode Braille cipher from binary 6-dot patterns.

    This is a v1 stub with a limited mapping table covering A-Z
    in Grade 1 Braille.  Each Braille cell is a 6-bit binary pattern
    representing dots 1-6 (top-left to bottom-right, column-first):
    dot1=bit5, dot2=bit4, dot3=bit3, dot4=bit2, dot5=bit1, dot6=bit0.

    Args:
        ciphertext: Braille-encoded text as binary digits (groups of 6).
        fmt: Input format (default: 'binary').

    Returns:
        Dict with keys: result, method, warning, todo.
    """
    # Grade 1 Braille: 6-bit binary -> letter
    # Dot positions: d1 d2 d3 d4 d5 d6
    # Binary: MSB=d1, LSB=d6
    BRAILLE_TABLE: dict[str, str] = {
        "100000": "A",
        "110000": "B",
        "100100": "C",
        "100110": "D",
        "100010": "E",
        "110100": "F",
        "110110": "G",
        "110010": "H",
        "010100": "I",
        "010110": "J",
        "101000": "K",
        "111000": "L",
        "101100": "M",
        "101110": "N",
        "101010": "O",
        "111100": "P",
        "111110": "Q",
        "111010": "R",
        "011100": "S",
        "011110": "T",
        "101001": "U",
        "111001": "V",
        "010111": "W",
        "101101": "X",
        "101111": "Y",
        "101011": "Z",
    }

    # Extract only 0s and 1s from input
    binary_str = "".join(c for c in ciphertext if c in "01")

    # Split into groups of 6
    groups: list[str] = []
    for i in range(0, len(binary_str) - 5, 6):
        groups.append(binary_str[i:i + 6])

    # Decode each group
    decoded: list[str] = []
    decoded_count = 0
    for group in groups:
        if group in BRAILLE_TABLE:
            decoded.append(BRAILLE_TABLE[group])
            decoded_count += 1
        else:
            decoded.append("?")

    return {
        "result": "".join(decoded),
        "method": "braille",
        "groups_processed": len(groups),
        "groups_decoded": decoded_count,
        "warning": "v1 stub: supports Grade 1 Braille A-Z only; "
                   "numbers, punctuation, and Grade 2 contractions "
                   "are not yet implemented",
        "todo": "Full implementation requires complete 64-entry "
                "mapping table for Grade 1 Braille including numbers "
                "(prefix indicator + A-J), punctuation marks, and "
                "formatting indicators",
    }


# ===================================================================
# CLI
# ===================================================================

def _build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser with subcommands."""
    parser = argparse.ArgumentParser(
        prog="cipher_solver",
        description="Decode common geocaching ciphers.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # -- caesar subcommand -------------------------------------------------
    caesar_cmd = subparsers.add_parser(
        "caesar",
        help="Decode Caesar/ROT-N cipher.",
    )
    caesar_cmd.add_argument(
        "--text",
        required=True,
        help="Ciphertext to decode.",
    )
    caesar_cmd.add_argument(
        "--shift",
        type=int,
        default=None,
        help="Specific shift value (omit to try all shifts).",
    )
    caesar_cmd.add_argument(
        "--variant",
        default="letters",
        choices=["letters", "rot13", "rot5", "rot18", "rot47"],
        help="Character set variant (default: letters).",
    )

    # -- a1z26 subcommand --------------------------------------------------
    a1z26_cmd = subparsers.add_parser(
        "a1z26",
        help="Decode A1Z26 letter-number cipher.",
    )
    a1z26_cmd.add_argument(
        "--text",
        required=True,
        help="Number-encoded text to decode.",
    )
    a1z26_cmd.add_argument(
        "--variant",
        default="standard",
        choices=["standard", "reversed", "auto"],
        help="Variant (default: standard).",
    )

    # -- atbash subcommand -------------------------------------------------
    atbash_cmd = subparsers.add_parser(
        "atbash",
        help="Decode Atbash reverse-alphabet cipher.",
    )
    atbash_cmd.add_argument(
        "--text",
        required=True,
        help="Ciphertext to decode.",
    )

    # -- vigenere subcommand ------------------------------------------------
    vigenere_cmd = subparsers.add_parser(
        "vigenere",
        help="Decode Vigenere polyalphabetic cipher.",
    )
    vigenere_cmd.add_argument(
        "--text",
        required=True,
        help="Ciphertext to decode.",
    )
    vigenere_cmd.add_argument(
        "--key",
        default=None,
        help="Known decryption key.",
    )
    vigenere_cmd.add_argument(
        "--try-keys",
        default=None,
        help="Comma-separated candidate keys to try and rank.",
    )

    # -- morse subcommand ---------------------------------------------------
    morse_cmd = subparsers.add_parser(
        "morse",
        help="Decode Morse code (dot/dash, dit/dah, binary).",
    )
    morse_cmd.add_argument(
        "--text",
        required=True,
        help="Morse code text to decode.",
    )

    # -- frequency subcommand ------------------------------------------------
    freq_cmd = subparsers.add_parser(
        "frequency",
        help="Frequency analysis for monoalphabetic substitution ciphers.",
    )
    freq_cmd.add_argument(
        "--text",
        required=True,
        help="Ciphertext for frequency analysis.",
    )

    # -- pigpen subcommand --------------------------------------------------
    pigpen_cmd = subparsers.add_parser(
        "pigpen",
        help="Decode Pigpen/Masonic cipher (bracketed notation).",
    )
    pigpen_cmd.add_argument(
        "text",
        help="Pigpen-encoded text in bracketed notation, e.g. '[A][H][I]'.",
    )
    pigpen_cmd.add_argument(
        "--variant",
        default="standard",
        help="Grid variant (default: standard).",
    )

    # -- bacon subcommand ---------------------------------------------------
    bacon_cmd = subparsers.add_parser(
        "bacon",
        help="Decode Bacon cipher (5-bit A/B groups).",
    )
    bacon_cmd.add_argument(
        "text",
        help="Bacon-encoded text (e.g. 'AAAABAABABAAABB').",
    )
    bacon_cmd.add_argument(
        "--pattern",
        default="AB",
        help="Two-char pattern: first=A, second=B (default: AB).",
    )

    # -- railfence subcommand -----------------------------------------------
    railfence_cmd = subparsers.add_parser(
        "railfence",
        help="Decode Rail Fence transposition cipher.",
    )
    railfence_cmd.add_argument(
        "text",
        help="Rail Fence-encrypted text.",
    )
    railfence_cmd.add_argument(
        "--rails",
        type=int,
        default=None,
        help="Number of rails (omit to auto-detect).",
    )
    railfence_cmd.add_argument(
        "--max-rails",
        type=int,
        default=10,
        help="Max rails for auto-detect (default: 10).",
    )

    # -- playfair subcommand ------------------------------------------------
    playfair_cmd = subparsers.add_parser(
        "playfair",
        help="Decode Playfair cipher with 5x5 keyword grid.",
    )
    playfair_cmd.add_argument(
        "text",
        help="Playfair-encrypted text.",
    )
    playfair_cmd.add_argument(
        "--key",
        default=None,
        help="Known keyword for the Playfair grid.",
    )
    playfair_cmd.add_argument(
        "--try-keys",
        nargs="+",
        default=None,
        help="Candidate keywords to try and rank.",
    )

    # -- braille subcommand -------------------------------------------------
    braille_cmd = subparsers.add_parser(
        "braille",
        help="Decode Braille from binary 6-dot patterns (v1 stub).",
    )
    braille_cmd.add_argument(
        "text",
        help="Braille-encoded text as binary digits (groups of 6).",
    )
    braille_cmd.add_argument(
        "--format",
        dest="braille_format",
        default="binary",
        help="Input format (default: binary).",
    )

    return parser


def main(argv: list[str] | None = None) -> None:
    """Entry point for CLI invocation."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "caesar":
        if args.shift is not None:
            # Single shift
            plaintext = decode_caesar(args.text, shift=args.shift, variant=args.variant)
            chi_sq = calculate_chi_squared(plaintext)
            results = [
                {
                    "shift": args.shift,
                    "plaintext": plaintext,
                    "chi_squared": chi_sq,
                    "rank": 1,
                }
            ]
        else:
            # All shifts
            results = decode_caesar_all_shifts(args.text, variant=args.variant)

        output = {
            "cipher_type": "caesar",
            "variant": args.variant,
            "results": results,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "a1z26":
        decoded = decode_a1z26(args.text, variant=args.variant)

        if isinstance(decoded, list):
            # auto variant returns list of dicts
            results = decoded
        else:
            results = [
                {
                    "variant": args.variant,
                    "plaintext": decoded,
                    "score": calculate_chi_squared(decoded),
                }
            ]

        output = {
            "cipher_type": "a1z26",
            "variant": args.variant,
            "results": results,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "atbash":
        plaintext = decode_atbash(args.text)
        output = {
            "cipher_type": "atbash",
            "plaintext": plaintext,
            "note": "Atbash is self-inverse",
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "vigenere":
        try_keys_arg = getattr(args, "try_keys", None)
        if args.key is not None:
            plaintext = decode_vigenere(args.text, key=args.key)
            chi_sq = calculate_chi_squared(plaintext)
            results = [
                {
                    "key": args.key.upper(),
                    "plaintext": plaintext,
                    "chi_squared": chi_sq,
                    "rank": 1,
                }
            ]
            output = {
                "cipher_type": "vigenere",
                "results": results,
            }
        elif try_keys_arg is not None:
            keys = [k.strip() for k in try_keys_arg.split(",") if k.strip()]
            results = decode_vigenere(args.text, try_keys=keys)
            output = {
                "cipher_type": "vigenere",
                "results": results,
            }
        else:
            output = {
                "error": (
                    "Provide --key or --try-keys. Key guessing from page "
                    "context requires Phase 4 (html_extractor.py)."
                )
            }
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "morse":
        decoded = decode_morse(args.text)
        if isinstance(decoded, dict):
            output = {
                "cipher_type": "morse",
                "plaintext": decoded["plaintext"],
                "warning": decoded["warning"],
            }
        else:
            output = {
                "cipher_type": "morse",
                "plaintext": decoded,
                "warning": None,
            }
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "frequency":
        result = frequency_analysis(args.text)
        output = {"cipher_type": "frequency", **result}
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "pigpen":
        variant = getattr(args, "variant", "standard")
        result = decode_pigpen(args.text, variant=variant)
        output = {"cipher_type": "pigpen", **result}
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "bacon":
        pattern = getattr(args, "pattern", "AB")
        result = decode_bacon(args.text, pattern=pattern)
        output = {"cipher_type": "bacon", **result}
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "railfence":
        rails_arg = getattr(args, "rails", None)
        max_rails_arg = getattr(args, "max_rails", 10)
        result = decode_railfence(args.text, rails=rails_arg, max_rails=max_rails_arg)
        output = {"cipher_type": "railfence", **result}
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "playfair":
        key_arg = getattr(args, "key", None)
        try_keys_arg = getattr(args, "try_keys", None)
        result = decode_playfair(args.text, key=key_arg, try_keys=try_keys_arg)
        output = {"cipher_type": "playfair", **result}
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "braille":
        fmt_arg = getattr(args, "braille_format", "binary")
        result = decode_braille(args.text, fmt=fmt_arg)
        output = {"cipher_type": "braille", **result}
        print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
