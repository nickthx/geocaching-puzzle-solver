#!/usr/bin/env python3
"""cipher_solver.py -- Decode common geocaching ciphers.

Subcommands: caesar, a1z26, atbash, vigenere, morse, frequency

Usage:
    python cipher_solver.py caesar --text "URYYB"
    python cipher_solver.py caesar --text "URYYB" --shift 13
    python cipher_solver.py a1z26 --text "8 5 12 12 15"
    python cipher_solver.py a1z26 --text "19 22 15 15 12" --variant reversed
    python cipher_solver.py atbash --text "SVOOL"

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


if __name__ == "__main__":
    main()
