#!/usr/bin/env python3
"""number_converter.py -- Bidirectional number/encoding converter.

Subcommands: number, base64, roman, t9, periodic, gematria, semaphore, nato

Usage:
    python number_converter.py number ascii hex --encode "HELLO"
    python number_converter.py number hex ascii --decode "48454C4C4F"
    python number_converter.py base64 --encode "Hello, World!"
    python number_converter.py base64 --decode "SGVsbG8sIFdvcmxkIQ=="
    python number_converter.py roman --encode 1994
    python number_converter.py roman --decode "MCMXCIV"
    python number_converter.py t9 "44 33 555 555 6"
    python number_converter.py periodic "8 5 12 12 15"
    python number_converter.py gematria "CACHE"
    python number_converter.py semaphore "test"
    python number_converter.py nato --encode "SOS"
    python number_converter.py nato --decode "SIERRA OSCAR SIERRA"

Output: JSON to stdout.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import re
import string
import sys


# ===================================================================
# Number Format Conversions (ENCD-01)
# ===================================================================

def convert_number(from_format, to_format, input_text, is_encode):
    """Convert between ASCII, binary, hex, octal.

    Args:
        from_format: Source format ('ascii', 'binary', 'hex', 'octal').
        to_format: Target format ('ascii', 'binary', 'hex', 'octal').
        input_text: The input string to convert.
        is_encode: True if --encode was used, False if --decode.

    Returns:
        Dict with 'result', 'from_format', 'to_format', 'byte_count'.
    """
    # Step 1: Normalize input to bytes
    if from_format == "ascii":
        try:
            data_bytes = input_text.encode("ascii")
        except UnicodeEncodeError:
            raise ValueError(
                f"Input contains non-ASCII characters: {input_text}"
            )

    elif from_format == "binary":
        bits = input_text.replace(" ", "").replace("\n", "")
        if len(bits) % 8 != 0:
            raise ValueError(
                f"Binary input must be multiple of 8 bits, got {len(bits)}"
            )
        byte_list = [int(bits[i : i + 8], 2) for i in range(0, len(bits), 8)]
        data_bytes = bytes(byte_list)

    elif from_format == "hex":
        try:
            data_bytes = binascii.unhexlify(input_text.replace(" ", ""))
        except binascii.Error as e:
            raise ValueError(f"Invalid hex input: {e}")

    elif from_format == "octal":
        octals = input_text.split()
        try:
            byte_list = [int(o, 8) for o in octals]
        except ValueError:
            raise ValueError(f"Invalid octal input: {input_text}")
        data_bytes = bytes(byte_list)

    else:
        raise ValueError(f"Unknown from_format: {from_format}")

    # Step 2: Convert bytes to target format
    if to_format == "ascii":
        try:
            result = data_bytes.decode("ascii")
        except UnicodeDecodeError:
            raise ValueError("Bytes cannot be decoded as ASCII")

    elif to_format == "binary":
        result = " ".join(format(byte, "08b") for byte in data_bytes)

    elif to_format == "hex":
        result = binascii.hexlify(data_bytes).decode("ascii").upper()

    elif to_format == "octal":
        result = " ".join(format(byte, "03o") for byte in data_bytes)

    else:
        raise ValueError(f"Unknown to_format: {to_format}")

    return {
        "result": result,
        "from_format": from_format,
        "to_format": to_format,
        "byte_count": len(data_bytes),
    }


def convert_base64(encode_input, decode_input):
    """Encode to or decode from Base64.

    Args:
        encode_input: Text to encode (or None).
        decode_input: Base64 string to decode (or None).

    Returns:
        Dict with 'result' and 'operation'.
    """
    if encode_input:
        encoded = base64.b64encode(
            encode_input.encode("utf-8")
        ).decode("ascii")
        return {"result": encoded, "operation": "encode"}
    elif decode_input:
        try:
            decoded = base64.b64decode(decode_input).decode("utf-8")
            return {"result": decoded, "operation": "decode"}
        except Exception as e:
            raise ValueError(f"Invalid Base64 input: {e}")
    else:
        raise ValueError("Must provide either --encode or --decode")


# ===================================================================
# Roman Numeral Constants
# ===================================================================

ROMAN_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def convert_roman(number, roman_str):
    """Convert between integers and Roman numerals.

    Args:
        number: Integer to encode (or None).
        roman_str: Roman numeral string to decode (or None).

    Returns:
        Dict with 'result' and 'operation'.
    """
    if number is not None:
        # Encode: integer -> Roman numeral
        if number <= 0 or number >= 4000:
            raise ValueError("Number must be between 1 and 3999")
        remaining = number
        result = ""
        for value, numeral in ROMAN_VALUES:
            count, remaining = divmod(remaining, value)
            result += numeral * count
        return {"result": result, "operation": "encode", "number": number}

    elif roman_str is not None:
        # Decode: Roman numeral -> integer
        roman_str = roman_str.upper().strip()
        result = 0
        i = 0
        for value, numeral in ROMAN_VALUES:
            while roman_str[i : i + len(numeral)] == numeral:
                result += value
                i += len(numeral)

        if i != len(roman_str):
            raise ValueError(f"Invalid Roman numeral: {roman_str}")

        return {"result": result, "operation": "decode", "roman": roman_str}

    else:
        raise ValueError("Must provide either --encode or --decode")


# ===================================================================
# T9 Phone Keypad (ENCD-04)
# ===================================================================

T9_KEYPAD = {
    "2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL",
    "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ",
}


def decode_t9(input_str):
    """Decode T9 phone keypad multi-tap input.

    Input format: space-separated digit groups where the digit
    identifies the key and the repeat count selects the letter.
    Example: "44 33 555 555 6" -> "HELLO"

    Args:
        input_str: Space-separated T9 digit groups.

    Returns:
        Dict with 'result' and 'input'.
    """
    groups = input_str.split()
    result = ""
    for group in groups:
        if not group.isdigit():
            raise ValueError(f"Non-digit in T9 input: {group}")
        digit = group[0]
        count = len(group)
        if digit not in T9_KEYPAD:
            raise ValueError(f"Invalid T9 key: {digit}")
        letters = T9_KEYPAD[digit]
        idx = (count - 1) % len(letters)
        result += letters[idx]
    return {"result": result, "input": input_str}


# ===================================================================
# Periodic Table (ENCD-05)
# ===================================================================

PERIODIC_TABLE = {
    "H": 1, "He": 2, "Li": 3, "Be": 4, "B": 5, "C": 6, "N": 7,
    "O": 8, "F": 9, "Ne": 10, "Na": 11, "Mg": 12, "Al": 13,
    "Si": 14, "P": 15, "S": 16, "Cl": 17, "Ar": 18, "K": 19,
    "Ca": 20, "Sc": 21, "Ti": 22, "V": 23, "Cr": 24, "Mn": 25,
    "Fe": 26, "Co": 27, "Ni": 28, "Cu": 29, "Zn": 30, "Ga": 31,
    "Ge": 32, "As": 33, "Se": 34, "Br": 35, "Kr": 36, "Rb": 37,
    "Sr": 38, "Y": 39, "Zr": 40, "Nb": 41, "Mo": 42, "Tc": 43,
    "Ru": 44, "Rh": 45, "Pd": 46, "Ag": 47, "Cd": 48, "In": 49,
    "Sn": 50, "Sb": 51, "Te": 52, "I": 53, "Xe": 54, "Cs": 55,
    "Ba": 56, "La": 57, "Ce": 58, "Pr": 59, "Nd": 60, "Pm": 61,
    "Sm": 62, "Eu": 63, "Gd": 64, "Tb": 65, "Dy": 66, "Ho": 67,
    "Er": 68, "Tm": 69, "Yb": 70, "Lu": 71, "Hf": 72, "Ta": 73,
    "W": 74, "Re": 75, "Os": 76, "Ir": 77, "Pt": 78, "Au": 79,
    "Hg": 80, "Tl": 81, "Pb": 82, "Bi": 83, "Po": 84, "At": 85,
    "Rn": 86, "Fr": 87, "Ra": 88, "Ac": 89, "Th": 90, "Pa": 91,
    "U": 92, "Np": 93, "Pu": 94, "Am": 95, "Cm": 96, "Bk": 97,
    "Cf": 98, "Es": 99, "Fm": 100, "Md": 101, "No": 102,
    "Lr": 103, "Rf": 104, "Db": 105, "Sg": 106, "Bh": 107,
    "Hs": 108, "Mt": 109, "Ds": 110, "Rg": 111, "Cn": 112,
    "Nh": 113, "Fl": 114, "Mc": 115, "Lv": 116, "Ts": 117,
    "Og": 118,
}


def decode_periodic(input_str):
    """Decode element symbols or atomic numbers to letters.

    Atomic numbers 1-26 map to A-Z. Two input modes:
    - Element symbols (e.g., "H He Li" -> "ABc" based on atomic number)
    - Atomic numbers (e.g., "8 5 12 12 15" -> "HELLO")

    Args:
        input_str: Space-separated element symbols or atomic numbers.

    Returns:
        Dict with 'result' and 'method'.
    """
    parts = input_str.split()

    # Attempt symbol decode first
    symbol_results = []
    all_symbols = True
    for part in parts:
        cap = part.capitalize()
        if cap in PERIODIC_TABLE:
            atomic_num = PERIODIC_TABLE[cap]
            if 1 <= atomic_num <= 26:
                symbol_results.append(chr(ord("A") + atomic_num - 1))
            else:
                symbol_results.append(f"[{part}={atomic_num}]")
        else:
            all_symbols = False
            break

    if all_symbols and len(symbol_results) == len(parts):
        return {"result": "".join(symbol_results), "method": "symbols"}

    # Attempt atomic number decode
    number_results = []
    for part in parts:
        if part.isdigit():
            num = int(part)
            if 1 <= num <= 26:
                number_results.append(chr(ord("A") + num - 1))
            else:
                number_results.append(f"[{num}]")
        else:
            number_results.append(f"[{part}]")

    return {"result": "".join(number_results), "method": "atomic_numbers"}


# ===================================================================
# Gematria / Word Value (ENCD-06)
# ===================================================================

def compute_gematria(input_str):
    """Compute A=1, B=2, ..., Z=26 sum for text.

    Non-alphabetic characters are ignored. Case-insensitive.

    Args:
        input_str: Text to compute word value for.

    Returns:
        Dict with 'value', 'breakdown', and 'text'.
    """
    text = input_str.upper()
    total = 0
    breakdown = {}
    for char in text:
        if "A" <= char <= "Z":
            value = ord(char) - ord("A") + 1
            breakdown[char] = breakdown.get(char, 0) + value
            total += value
    return {"value": total, "breakdown": breakdown, "text": input_str}


# ===================================================================
# Semaphore (ENCD-07) -- stub for v1
# ===================================================================

SEMAPHORE_POSITIONS = {
    "45,90": "A", "0,90": "B", "315,90": "C", "270,90": "D",
    "90,270": "E", "90,315": "F", "90,0": "G", "0,45": "H",
    "315,45": "I", "0,270": "J", "45,0": "K", "45,315": "L",
    "45,270": "M", "45,225": "N", "315,0": "O", "0,0": "P",
    "0,315": "Q", "0,270": "R", "0,225": "S", "315,0": "T",
    "315,315": "U", "270,225": "V", "315,270": "W",
    "315,225": "X", "270,0": "Y", "225,0": "Z",
}


def decode_semaphore(input_str):
    """Decode semaphore flag positions.

    Input format: semicolon-separated angle pairs (e.g.,
    "45,90;0,90;315,90" -> "ABC"). This is a v1 stub with basic
    angle-pair lookup; full implementation would support direction
    names ("up-left,right") as well.

    Args:
        input_str: Semicolon-separated angle pairs or raw text.

    Returns:
        Dict with 'result' and optionally 'warning'.
    """
    # Try parsing as angle pairs
    if "," in input_str:
        pairs = input_str.split(";")
        result = ""
        for pair in pairs:
            pair = pair.strip()
            if pair in SEMAPHORE_POSITIONS:
                result += SEMAPHORE_POSITIONS[pair]
            else:
                result += "?"
        return {"result": result, "input": input_str}

    return {
        "result": "",
        "warning": (
            "Semaphore decoding requires angle-pair input format "
            "(e.g., '45,90;0,90'). Pass semicolon-separated "
            "angle pairs for each letter."
        ),
        "input": input_str,
    }


# ===================================================================
# NATO Phonetic Alphabet (ENCD-08)
# ===================================================================

NATO_ALPHABET = {
    "A": "ALFA", "B": "BRAVO", "C": "CHARLIE", "D": "DELTA",
    "E": "ECHO", "F": "FOXTROT", "G": "GOLF", "H": "HOTEL",
    "I": "INDIA", "J": "JULIETT", "K": "KILO", "L": "LIMA",
    "M": "MIKE", "N": "NOVEMBER", "O": "OSCAR", "P": "PAPA",
    "Q": "QUEBEC", "R": "ROMEO", "S": "SIERRA", "T": "TANGO",
    "U": "UNIFORM", "V": "VICTOR", "W": "WHISKEY", "X": "XRAY",
    "Y": "YANKEE", "Z": "ZULU",
}

# Reverse mapping for decode
_NATO_REVERSE = {v: k for k, v in NATO_ALPHABET.items()}


def convert_nato(encode_input, decode_input):
    """Convert between text and NATO phonetic alphabet.

    Args:
        encode_input: Text to convert to NATO words (or None).
        decode_input: NATO words to convert back to text (or None).

    Returns:
        Dict with 'result' and 'operation'.
    """
    if encode_input:
        words = []
        for c in encode_input.upper():
            if c in NATO_ALPHABET:
                words.append(NATO_ALPHABET[c])
            elif c == " ":
                words.append("/")
            else:
                words.append(c)
        return {"result": " ".join(words), "operation": "encode"}
    elif decode_input:
        words = decode_input.upper().split()
        result = ""
        for w in words:
            if w in _NATO_REVERSE:
                result += _NATO_REVERSE[w]
            elif w == "/":
                result += " "
            else:
                result += "?"
        return {"result": result, "operation": "decode"}
    else:
        raise ValueError("Must provide either --encode or --decode")


# ===================================================================
# CLI Parser
# ===================================================================

def _build_parser():
    """Build argparse parser with subcommands for 8 encoding types."""
    parser = argparse.ArgumentParser(
        description="Bidirectional number/encoding converter"
    )
    subparsers = parser.add_subparsers(dest="format", required=True)

    # Subcommand: number -- ASCII/binary/hex/octal conversions (ENCD-01)
    p_num = subparsers.add_parser(
        "number", help="ASCII/binary/hex/octal conversions"
    )
    p_num.add_argument(
        "from_format", choices=["ascii", "binary", "hex", "octal"]
    )
    p_num.add_argument(
        "to_format", choices=["ascii", "binary", "hex", "octal"]
    )
    p_num.add_argument("--encode", type=str, help="Input to encode")
    p_num.add_argument("--decode", type=str, help="Input to decode")

    # Subcommand: base64 (ENCD-02)
    p_b64 = subparsers.add_parser("base64", help="Base64 encoding/decoding")
    p_b64.add_argument("--encode", type=str, help="Text to encode to Base64")
    p_b64.add_argument(
        "--decode", type=str, help="Base64 string to decode to text"
    )

    # Subcommand: roman (ENCD-03)
    p_roman = subparsers.add_parser(
        "roman", help="Roman numeral conversion"
    )
    p_roman.add_argument(
        "--encode", type=int, help="Number to convert to Roman"
    )
    p_roman.add_argument(
        "--decode", type=str, help="Roman numeral to convert to number"
    )

    # Subcommand: t9 (ENCD-04)
    p_t9 = subparsers.add_parser(
        "t9", help="Phone keypad T9 decoding"
    )
    p_t9.add_argument("input", type=str, help="T9 digit sequence")

    # Subcommand: periodic (ENCD-05)
    p_periodic = subparsers.add_parser(
        "periodic", help="Periodic table element decoding"
    )
    p_periodic.add_argument(
        "input", type=str, help="Element symbols or atomic numbers"
    )

    # Subcommand: gematria (ENCD-06)
    p_gematria = subparsers.add_parser(
        "gematria", help="Word value / gematria"
    )
    p_gematria.add_argument(
        "input", type=str, help="Text to compute value"
    )

    # Subcommand: semaphore (ENCD-07)
    p_semaphore = subparsers.add_parser(
        "semaphore", help="Semaphore flag decoding"
    )
    p_semaphore.add_argument(
        "input", type=str, help="Semaphore positions"
    )

    # Subcommand: nato (ENCD-08)
    p_nato = subparsers.add_parser(
        "nato", help="NATO phonetic alphabet"
    )
    p_nato.add_argument(
        "--encode", type=str, help="Text to convert to NATO"
    )
    p_nato.add_argument(
        "--decode", type=str, help="NATO words to convert to text"
    )

    return parser


# ===================================================================
# Main
# ===================================================================

def main():
    """Parse arguments and dispatch to the appropriate converter."""
    parser = _build_parser()
    args = parser.parse_args()

    try:
        if args.format == "number":
            input_text = args.encode or args.decode
            if not input_text:
                parser.error("Must provide either --encode or --decode")
            result = convert_number(
                args.from_format,
                args.to_format,
                input_text,
                bool(args.encode),
            )
        elif args.format == "base64":
            result = convert_base64(args.encode, args.decode)
        elif args.format == "roman":
            result = convert_roman(args.encode, args.decode)
        elif args.format == "t9":
            result = decode_t9(args.input)
        elif args.format == "periodic":
            result = decode_periodic(args.input)
        elif args.format == "gematria":
            result = compute_gematria(args.input)
        elif args.format == "semaphore":
            result = decode_semaphore(args.input)
        elif args.format == "nato":
            result = convert_nato(args.encode, args.decode)
        else:
            parser.error(f"Unknown format: {args.format}")

        print(json.dumps(result, indent=2, ensure_ascii=False))

    except Exception as e:
        print(json.dumps({"error": str(e)}, indent=2), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
