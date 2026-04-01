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
# Stub converter functions (replaced in Tasks 2-4)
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


def decode_t9(input_str):
    """Decode T9 phone keypad multi-tap input."""
    return {"candidates": []}


def decode_periodic(input_str):
    """Decode element symbols or atomic numbers to letters."""
    return {"result": ""}


def compute_gematria(input_str):
    """Compute A=1, B=2, ..., Z=26 sum for text."""
    return {"value": 0, "breakdown": {}}


def decode_semaphore(input_str):
    """Decode semaphore flag positions."""
    return {"result": ""}


def convert_nato(encode_input, decode_input):
    """Convert between text and NATO phonetic alphabet."""
    return {"result": ""}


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
