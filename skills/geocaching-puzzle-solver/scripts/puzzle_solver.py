#!/usr/bin/env python3
"""Intelligence layer orchestrator for geocaching puzzle solving.

Runs all applicable decoders against unknown ciphertext, extracts candidate
keys from page metadata, scores results by coordinate plausibility, and
produces a ranked hypothesis list.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

# ===================================================================
# Constants
# ===================================================================

SCRIPTS_DIR = Path(__file__).parent

# Key filtering for candidate key extraction
COMMON_WORDS = {
    "the", "and", "of", "a", "an", "in", "on", "at", "to", "for",
    "is", "it", "by", "as", "with", "this", "that", "from", "be",
}
MAX_KEY_LENGTH = 15

# Scoring weights (D-03)
SCORE_WEIGHT_COORD = 50  # Coordinate match component (50%)
SCORE_WEIGHT_CHI = 30    # English chi-squared component (30%)
SCORE_WEIGHT_KEY = 20    # Key confidence component (20%)

# Recursion and depth limits
RECURSION_THRESHOLD = 15
MAX_DECODE_DEPTH = 5

# Input/output preview truncation for decode_path
INPUT_PREVIEW_LENGTH = 80

# English letter frequency (from cipher_solver.py)
ENGLISH_FREQ: dict[str, float] = {
    "E": 12.7, "T": 9.1, "A": 8.2, "O": 7.5, "I": 7.0, "N": 6.7,
    "S": 6.3, "H": 6.1, "R": 6.0, "D": 4.3, "L": 4.0, "C": 2.8,
    "U": 2.8, "M": 2.4, "W": 2.4, "F": 2.2, "G": 2.0, "Y": 2.0,
    "P": 1.9, "B": 1.5, "V": 1.0, "K": 0.8, "J": 0.15, "X": 0.15,
    "Q": 0.10, "Z": 0.07,
}

# ===================================================================
# Decoder Registry
# ===================================================================

DECODER_REGISTRY: list[dict[str, Any]] = [
    {
        "name": "caesar",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["caesar", "--text", t, "--variant", "letters"]],
        "needs_key": False,
        "category": "cipher",
    },
    {
        "name": "a1z26",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["a1z26", "--text", t, "--variant", "auto"]],
        "needs_key": False,
        "category": "encoding",
    },
    {
        "name": "atbash",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["atbash", "--text", t]],
        "needs_key": False,
        "category": "cipher",
    },
    {
        "name": "vigenere",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: (
            [["vigenere", "--text", t, "--try-keys", ",".join(k)]] if k else []
        ),
        "needs_key": True,
        "category": "cipher",
    },
    {
        "name": "morse",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["morse", "--text", t]],
        "needs_key": False,
        "category": "encoding",
    },
    {
        "name": "frequency",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["frequency", "--text", t]],
        "needs_key": False,
        "category": "cipher",
    },
    {
        "name": "pigpen",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["pigpen", t]],
        "needs_key": False,
        "category": "cipher",
    },
    {
        "name": "bacon",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["bacon", t]],
        "needs_key": False,
        "category": "cipher",
    },
    {
        "name": "railfence",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["railfence", t, "--max-rails", "10"]],
        "needs_key": False,
        "category": "cipher",
    },
    {
        "name": "playfair",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: (
            [["playfair", t, "--key", key] for key in k] if k else []
        ),
        "needs_key": True,
        "category": "cipher",
    },
    {
        "name": "braille",
        "script": "cipher_solver.py",
        "build_args": lambda t, k: [["braille", t]],
        "needs_key": False,
        "category": "cipher",
    },
    {
        "name": "base64",
        "script": "number_converter.py",
        "build_args": lambda t, k: [["base64", "--decode", t]],
        "needs_key": False,
        "category": "encoding",
    },
    {
        "name": "binary",
        "script": "number_converter.py",
        "build_args": lambda t, k: [["number", "binary", "ascii", "--decode", t]],
        "needs_key": False,
        "category": "encoding",
    },
    {
        "name": "hex",
        "script": "number_converter.py",
        "build_args": lambda t, k: [["number", "hex", "ascii", "--decode", t]],
        "needs_key": False,
        "category": "encoding",
    },
    {
        "name": "roman",
        "script": "number_converter.py",
        "build_args": lambda t, k: [["roman", "--decode", t]],
        "needs_key": False,
        "category": "encoding",
    },
    {
        "name": "t9",
        "script": "number_converter.py",
        "build_args": lambda t, k: [["t9", t]],
        "needs_key": False,
        "category": "encoding",
    },
]

# ===================================================================
# Key Extraction
# ===================================================================

def extract_candidate_keys(
    title: str = "",
    gc_code: str = "",
    owner: str = "",
    bolded_words: list[str] | None = None,
) -> list[str]:
    """Extract candidate cipher keys from page metadata.

    Filters common words, overly long/short strings, and pure-numeric values.

    Args:
        title: Cache page title.
        gc_code: GC code (e.g., "GC12345").
        owner: Cache owner username.
        bolded_words: Additional words from bolded/emphasized text.

    Returns:
        List of candidate key strings (filtered, lowercased, deduplicated).
    """
    candidates: list[str] = []

    # Split title into words
    if title:
        candidates.extend(title.split())

    # Add GC code
    if gc_code:
        candidates.append(gc_code)

    # Add owner
    if owner:
        candidates.append(owner)

    # Add bolded words
    if bolded_words:
        candidates.extend(bolded_words)

    # Lowercase all
    candidates = [c.lower() for c in candidates]

    # Filter:
    # - Remove common words
    # - Remove items with len > MAX_KEY_LENGTH or len < 2
    # - Remove pure-numeric strings
    filtered: list[str] = []
    for c in candidates:
        if c in COMMON_WORDS:
            continue
        if len(c) > MAX_KEY_LENGTH or len(c) < 2:
            continue
        if c.isdigit():
            continue
        filtered.append(c)

    # Deduplicate while preserving order
    seen: set[str] = set()
    result: list[str] = []
    for item in filtered:
        if item not in seen:
            seen.add(item)
            result.append(item)

    return result


# ===================================================================
# Subprocess Helpers
# ===================================================================

def _run_decoder(script: str, args: list[str]) -> dict[str, Any]:
    """Run a decoder script as a subprocess and parse JSON output.

    Args:
        script: Script filename (e.g., "cipher_solver.py").
        args: Command-line arguments list.

    Returns:
        Parsed JSON dict from decoder output, or error dict on failure.
    """
    cmd = [sys.executable, str(SCRIPTS_DIR / script)] + args
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return {"error": "decoder timed out after 30s"}
    except json.JSONDecodeError as e:
        return {"error": f"JSON parse error: {e}"}
    except Exception as e:
        return {"error": str(e)}


def _extract_decoded_text(decoder_output: dict[str, Any]) -> str:
    """Extract plaintext string from various decoder output formats.

    Args:
        decoder_output: Raw decoder output dict.

    Returns:
        Decoded text string, or empty string if none found.
    """
    if "error" in decoder_output:
        return ""

    # Caesar: results list with best shift
    if "results" in decoder_output:
        results = decoder_output["results"]
        if results and isinstance(results, list):
            # Take first result's text/plaintext
            first = results[0]
            if isinstance(first, dict):
                return first.get("text", first.get("plaintext", ""))

    # A1Z26: hypotheses list or decoded field
    if "hypotheses" in decoder_output:
        hyps = decoder_output["hypotheses"]
        if hyps and isinstance(hyps, list):
            first = hyps[0]
            if isinstance(first, dict):
                return first.get("decoded", "")

    # Morse, Base64, generic: decoded/result/text/plaintext
    for key in ("decoded", "result", "text", "plaintext"):
        if key in decoder_output:
            val = decoder_output[key]
            if isinstance(val, str):
                return val

    return ""


def _check_for_coordinates(
    text: str,
    posted_coords: str | None = None,
) -> list[dict[str, Any]]:
    """Check decoded text for valid coordinates using coordinate_extractor.

    Args:
        text: Decoded text to search.
        posted_coords: Optional posted coordinates for proximity check.

    Returns:
        List of coordinate dicts found, or empty list.
    """
    args = ["parse", "--text", text]
    if posted_coords:
        args.extend(["--posted", posted_coords])

    result = _run_decoder("coordinate_extractor.py", args)

    if "error" in result or "coordinates" not in result:
        return []

    coords = result.get("coordinates", [])
    if not coords:
        return []

    # Add proximity_status if posted_coords was provided
    if posted_coords and coords:
        for coord in coords:
            # Check if within 2-mile radius
            if "lat" in coord and "lon" in coord:
                lat = float(coord["lat"].get("decimal", 0))
                lon = float(coord["lon"].get("decimal", 0))

                # Parse posted coords
                posted_result = _run_decoder(
                    "coordinate_extractor.py",
                    ["parse", "--text", posted_coords]
                )
                if "coordinates" in posted_result and posted_result["coordinates"]:
                    posted_lat = float(posted_result["coordinates"][0]["lat"]["decimal"])
                    posted_lon = float(posted_result["coordinates"][0]["lon"]["decimal"])

                    # Calculate distance
                    dist_result = _run_decoder(
                        "coordinate_extractor.py",
                        [
                            "proximity",
                            "--coord1", f"{posted_lat},{posted_lon}",
                            "--coord2", f"{lat},{lon}",
                        ]
                    )
                    if "distance_miles" in dist_result:
                        dist_miles = dist_result["distance_miles"]
                        coord["proximity_status"] = (
                            "within_range" if dist_miles <= 2.0 else "out_of_range"
                        )

    return coords


# ===================================================================
# Scoring
# ===================================================================

def _calculate_chi_squared(text: str) -> float:
    """Calculate chi-squared statistic vs English letter frequency.

    Lower values indicate more English-like text.

    Args:
        text: Text to score.

    Returns:
        Chi-squared statistic.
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


def score_result(
    decoded_text: str,
    coordinates_found: list[dict[str, Any]],
    posted_coords: str | None = None,
    key_used: str | None = None,
    decode_path_length: int = 1,
) -> float:
    """Score a decode result using composite weighting.

    Scoring components (per D-03):
    - Coordinate match: 50% weight (50 points if any coords found)
    - Chi-squared: 30% weight (scaled by English-likeness)
    - Key confidence: 20% weight (based on key presence and length)

    Proximity bonus (per D-04): +10 if coordinates within 2 miles of posted.

    Args:
        decoded_text: The decoded plaintext.
        coordinates_found: List of coordinate dicts.
        posted_coords: Optional posted coordinates for proximity check.
        key_used: Optional cipher key used for decoding.
        decode_path_length: Number of decode steps (unused for now).

    Returns:
        Composite score (0-100+).
    """
    score = 0.0

    # Coordinate component (50% weight)
    if coordinates_found:
        score += SCORE_WEIGHT_COORD

        # Proximity bonus (+10 if within range)
        for coord in coordinates_found:
            if coord.get("proximity_status") == "within_range":
                score += 10
                break

    # Chi-squared component (30% weight)
    chi_sq = _calculate_chi_squared(decoded_text)
    if chi_sq < 30:
        score += SCORE_WEIGHT_CHI
    elif chi_sq < 60:
        score += 20
    elif chi_sq < 100:
        score += 10
    # else: 0 points

    # Key confidence component (20% weight)
    if key_used is not None:
        if len(key_used) >= 3:
            score += 20
        else:
            score += 10
    else:
        score += 5  # Baseline for keyless decoders

    return round(score, 1)


def confidence_level(score: float, path_length: int) -> str:
    """Calculate confidence level from score and decode path length.

    Confidence matrix (per D-23):
    - HIGH: score > 70 AND path_length <= 2
    - MEDIUM: score 40-70 at any path, OR score > 70 with path 3-4
    - LOW: score < 40 at any path, OR path_length >= 5

    Args:
        score: Composite score.
        path_length: Number of decode steps.

    Returns:
        "HIGH", "MEDIUM", or "LOW".
    """
    # Per D-24: path_length >= 5 is always LOW
    if path_length >= 5:
        return "LOW"

    if score > 70 and path_length <= 2:
        return "HIGH"

    if 40 <= score <= 70:
        return "MEDIUM"

    if score > 70 and 3 <= path_length <= 4:
        return "MEDIUM"

    return "LOW"


# ===================================================================
# Orchestration
# ===================================================================

def run_all_decoders(
    ciphertext: str,
    candidate_keys: list[str] | None = None,
    posted_coords: str | None = None,
    cipher_hints: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Run all applicable decoders against the ciphertext.

    Args:
        ciphertext: The ciphertext to decode.
        candidate_keys: Candidate cipher keys extracted from metadata.
        posted_coords: Posted coordinates for proximity validation.
        cipher_hints: Optional cipher type hints to prioritize.

    Returns:
        List of result dicts (unsorted).
    """
    if candidate_keys is None:
        candidate_keys = []

    results: list[dict[str, Any]] = []

    for entry in DECODER_REGISTRY:
        name = entry["name"]
        script = entry["script"]
        build_args = entry["build_args"]
        needs_key = entry["needs_key"]

        # Build argument lists to try
        arg_lists = build_args(ciphertext, candidate_keys)

        # If keyed decoder with no keys, record failure (per D-05, D-06)
        if needs_key and not arg_lists:
            results.append({
                "cipher": name,
                "score": 0,
                "error": "no candidate keys available",
                "attempted_input": ciphertext[:INPUT_PREVIEW_LENGTH],
                "decode_path": [],
                "coordinates_found": [],
                "confidence_level": "LOW",
                "human_readable_summary": f"{name} -> no keys (LOW)",
                "max_depth_reached": False,
            })
            continue

        # Try each argument list
        for args in arg_lists:
            decoder_output = _run_decoder(script, args)

            # Check for error
            if "error" in decoder_output:
                results.append({
                    "cipher": name,
                    "score": 0,
                    "error": decoder_output["error"],
                    "attempted_input": ciphertext[:INPUT_PREVIEW_LENGTH],
                    "decode_path": [],
                    "coordinates_found": [],
                    "confidence_level": "LOW",
                    "human_readable_summary": f"{name} -> error (LOW)",
                    "max_depth_reached": False,
                })
                continue

            # Extract decoded text
            decoded_text = _extract_decoded_text(decoder_output)

            # Check for coordinates
            coords = _check_for_coordinates(decoded_text, posted_coords)

            # Determine key used (if any)
            key_used = None
            if needs_key and "--key" in args:
                key_idx = args.index("--key")
                if key_idx + 1 < len(args):
                    key_used = args[key_idx + 1]
            elif needs_key and "--try-keys" in args:
                # Vigenere returns results with keys
                if "results" in decoder_output and decoder_output["results"]:
                    first_result = decoder_output["results"][0]
                    if isinstance(first_result, dict):
                        key_used = first_result.get("key")

            # Score the result
            result_score = score_result(
                decoded_text=decoded_text,
                coordinates_found=coords,
                posted_coords=posted_coords,
                key_used=key_used,
                decode_path_length=1,
            )

            # Build decode_path
            decode_path = [{
                "decoder": name,
                "input_preview": ciphertext[:INPUT_PREVIEW_LENGTH],
                "output_preview": decoded_text[:INPUT_PREVIEW_LENGTH],
                "score_contribution": result_score,
            }]

            # Determine confidence
            conf = confidence_level(result_score, path_length=1)

            # Build result dict (per D-17)
            result = {
                "rank": 0,  # Will be assigned by build_hypothesis_list
                "score": result_score,
                "confidence_level": conf,
                "decode_path": decode_path,
                "coordinates_found": coords,
                "error": None,
                "human_readable_summary": "",  # Will be built later
                "max_depth_reached": False,
                "decoded_text": decoded_text,  # Store for recursive decoding
            }

            # Build human summary (per D-18)
            result["human_readable_summary"] = _build_summary(result)

            results.append(result)

    return results


def recursive_decode(
    ciphertext: str,
    candidate_keys: list[str] | None = None,
    posted_coords: str | None = None,
    cipher_hints: list[str] | None = None,
    depth: int = 0,
    decode_path: list[dict] | None = None,
    last_decoder: str | None = None,
) -> list[dict[str, Any]]:
    """Recursively decode ciphertext up to MAX_DECODE_DEPTH layers.

    Implements multi-layer decode chaining with:
    - Early stopping when coordinates found (per D-12)
    - Branch pruning for scores <= RECURSION_THRESHOLD (per D-13)
    - Consecutive same-decoder blocking (per D-15)
    - Full decode_path tracking (per D-14)
    - Max depth flag at depth 5 (per D-24)

    Args:
        ciphertext: Text to decode.
        candidate_keys: Candidate cipher keys.
        posted_coords: Posted coordinates for proximity validation.
        cipher_hints: Optional cipher type hints.
        depth: Current recursion depth (0-indexed).
        decode_path: Accumulated decode path from parent layers.
        last_decoder: Name of decoder used in previous layer.

    Returns:
        List of all hypotheses discovered across all recursion branches.
    """
    # Initialize decode_path
    if decode_path is None:
        decode_path = []

    # Guard: max depth reached (per D-11)
    if depth >= MAX_DECODE_DEPTH:
        return []

    # Run all decoders at this layer
    layer_results = run_all_decoders(
        ciphertext=ciphertext,
        candidate_keys=candidate_keys,
        posted_coords=posted_coords,
        cipher_hints=cipher_hints,
    )

    # Accumulate all hypotheses from this layer and deeper layers
    all_hypotheses: list[dict[str, Any]] = []

    for result in layer_results:
        # Skip failed decoders (error key present)
        if result.get("error"):
            # Include failed results in output (per D-05, D-06)
            all_hypotheses.append(result)
            continue

        # Get decoder name from result's decode_path
        current_decoder = result["decode_path"][-1]["decoder"] if result["decode_path"] else None

        # Per D-15: Skip if same decoder as last layer (no consecutive same-decoder)
        if current_decoder and current_decoder == last_decoder:
            continue

        # Build full decode_path by prepending parent path
        full_path = decode_path + result["decode_path"]
        result["decode_path"] = full_path

        # Recalculate confidence_level with full path length (per D-23)
        result["confidence_level"] = confidence_level(result["score"], len(full_path))

        # Set max_depth_reached flag (per D-24)
        result["max_depth_reached"] = (depth + 1 >= MAX_DECODE_DEPTH)

        # Rebuild human_readable_summary with full path
        result["human_readable_summary"] = _build_summary(result)

        # Add this result to all_hypotheses
        all_hypotheses.append(result)

        # Per D-12: If coordinates found, do NOT recurse this branch
        if result["coordinates_found"]:
            continue

        # Per D-13: Only recurse if score > RECURSION_THRESHOLD
        if result["score"] <= RECURSION_THRESHOLD:
            continue

        # Recurse into this result's decoded text
        decoded_text = result.get("decoded_text", "")
        if not decoded_text:
            continue

        # Recurse (depth + 1)
        deeper_results = recursive_decode(
            ciphertext=decoded_text,
            candidate_keys=candidate_keys,
            posted_coords=posted_coords,
            cipher_hints=None,  # Don't pass hints to deeper layers
            depth=depth + 1,
            decode_path=full_path,
            last_decoder=current_decoder,
        )

        # Add deeper results to all_hypotheses
        all_hypotheses.extend(deeper_results)

    return all_hypotheses


def build_hypothesis_list(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort results by score descending and assign rank.

    Args:
        results: List of result dicts.

    Returns:
        Sorted list with rank assigned.
    """
    sorted_results = sorted(results, key=lambda r: r["score"], reverse=True)
    for i, result in enumerate(sorted_results, start=1):
        result["rank"] = i
    return sorted_results


def _build_summary(result: dict[str, Any]) -> str:
    """Build human-readable summary from result.

    Per D-18: "[DECODER1] -> [COORDINATE IN DDM] ([CONFIDENCE])"
    or "[DECODER1] -> no coordinates found ([CONFIDENCE])"

    Args:
        result: Result dict with decode_path, coordinates_found, confidence_level.

    Returns:
        Human-readable summary string.
    """
    # Extract decoder names from decode path
    decoders = [step["decoder"] for step in result["decode_path"]]
    decoder_chain = " -> ".join(decoders) if decoders else "unknown"

    # Extract coordinate or "no coordinates found"
    coords = result["coordinates_found"]
    if coords:
        # Use first coordinate's DDM format if available
        first_coord = coords[0]
        coord_str = first_coord.get("format_ddm", first_coord.get("original", "coordinates found"))
    else:
        coord_str = "no coordinates found"

    # Build summary
    conf = result["confidence_level"]
    return f"{decoder_chain} -> {coord_str} ({conf})"


def format_output(hypotheses: list[dict[str, Any]]) -> str:
    """Format hypotheses for terminal output.

    Per D-19: Print rank 1 human summary first, separator, then full JSON.

    Args:
        hypotheses: Sorted hypothesis list.

    Returns:
        Formatted output string.
    """
    if not hypotheses:
        return "No hypotheses generated.\n"

    # Print rank 1 summary first
    rank1_summary = hypotheses[0]["human_readable_summary"]
    output_parts = [rank1_summary, "---"]

    # Print full JSON
    json_output = json.dumps(hypotheses, indent=2, ensure_ascii=False)
    output_parts.append(json_output)

    return "\n".join(output_parts)


# ===================================================================
# CLI
# ===================================================================

def main(argv: list[str] | None = None) -> None:
    """Main entry point for puzzle_solver CLI.

    Args:
        argv: Command-line arguments (for testing).
    """
    parser = argparse.ArgumentParser(
        prog="puzzle_solver",
        description="Intelligence layer orchestrator for geocaching puzzle solving.",
    )
    parser.add_argument(
        "--text",
        required=True,
        help="Ciphertext to solve.",
    )
    parser.add_argument(
        "--title",
        default="",
        help="Cache page title for key extraction.",
    )
    parser.add_argument(
        "--owner",
        default="",
        help="Cache owner for key extraction.",
    )
    parser.add_argument(
        "--gc-code",
        default="",
        help="GC code for key extraction.",
    )
    parser.add_argument(
        "--posted",
        default=None,
        help="Posted coordinates for proximity validation.",
    )
    parser.add_argument(
        "--hints",
        default=None,
        help="Comma-separated cipher type hints.",
    )
    parser.add_argument(
        "--keys",
        default=None,
        help="Explicit candidate keys (comma-separated, overrides extraction).",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        default=True,
        help="Enable recursive multi-layer decoding (default: True).",
    )
    parser.add_argument(
        "--no-recursive",
        dest="recursive",
        action="store_false",
        help="Disable recursive decoding (run only single-layer).",
    )

    args = parser.parse_args(argv)

    # Extract or use explicit keys
    if args.keys:
        candidate_keys = [k.strip() for k in args.keys.split(",")]
    else:
        candidate_keys = extract_candidate_keys(
            title=args.title,
            gc_code=args.gc_code,
            owner=args.owner,
        )

    # Parse hints
    cipher_hints = None
    if args.hints:
        cipher_hints = [h.strip() for h in args.hints.split(",")]

    # Run decoders (recursive or single-layer)
    if args.recursive:
        results = recursive_decode(
            ciphertext=args.text,
            candidate_keys=candidate_keys,
            posted_coords=args.posted,
            cipher_hints=cipher_hints,
            depth=0,
            decode_path=None,
            last_decoder=None,
        )
    else:
        results = run_all_decoders(
            ciphertext=args.text,
            candidate_keys=candidate_keys,
            posted_coords=args.posted,
            cipher_hints=cipher_hints,
        )

    # Build hypothesis list
    hypotheses = build_hypothesis_list(results)

    # Format and print output
    output = format_output(hypotheses)
    print(output)


if __name__ == "__main__":
    main()
