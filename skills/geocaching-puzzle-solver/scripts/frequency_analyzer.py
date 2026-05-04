#!/usr/bin/env python3
"""frequency_analyzer.py -- Chi-squared frequency analysis for monoalphabetic
substitution ciphers.

Single subcommand:
    python frequency_analyzer.py frequency --text "WKLV LV D WHVW"

Output: JSON to stdout.
"""

from __future__ import annotations

import argparse
import json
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
# Frequency Analysis (Generic Monoalphabetic Substitution)
# ===================================================================

def frequency_analysis(ciphertext: str) -> dict:
    """Analyze letter frequency and produce a substitution mapping.

    Maps the most frequent ciphertext letter to the most common English
    letter (E), second-most to T, etc. Scores the resulting plaintext
    with chi-squared and assigns a confidence level.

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

    cipher_freq = Counter(letters_only)
    cipher_ordered = [letter for letter, _count in cipher_freq.most_common()]

    english_ordered = sorted(
        ENGLISH_FREQ.keys(),
        key=lambda k: ENGLISH_FREQ[k],
        reverse=True,
    )

    mapping: dict[str, str] = dict(zip(cipher_ordered, english_ordered))

    result_chars: list[str] = []
    for c in ciphertext:
        if c.isalpha():
            mapped = mapping.get(c.upper(), c.upper())
            result_chars.append(mapped.lower() if c.islower() else mapped)
        else:
            result_chars.append(c)
    plaintext = "".join(result_chars)

    chi_squared = calculate_chi_squared(plaintext)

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
    parser = argparse.ArgumentParser(
        prog="frequency_analyzer.py",
        description="Chi-squared frequency analysis for monoalphabetic substitution ciphers.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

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
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "frequency":
        result = frequency_analysis(args.text)
        output = {"cipher_type": "frequency", **result}
        print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
