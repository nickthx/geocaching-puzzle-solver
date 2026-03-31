#!/usr/bin/env python3
"""coordinate_extractor.py -- Parse, convert, and validate geocaching coordinates.

This is the foundational output module for the geocaching puzzle solver skill.
Every downstream cipher, encoding, and image tool ultimately produces text that
this tool parses into coordinates.

Subcommands:
    parse       Extract coordinates from arbitrary text.
    substitute  Replace formula variables and evaluate expressions in templates.
    proximity   Validate candidate coordinates are within threshold of posted.
    checksum    Verify digit-sum of coordinate string against expected value.

Usage:
    python coordinate_extractor.py parse --text "N 40 26.767 W 079 58.933"
    python coordinate_extractor.py parse --text "..." --posted "N 40 26.767 W 079 58.933"
    python coordinate_extractor.py substitute --template "N 40 0A.BCD ..." --values '{"A":3,...}'
    python coordinate_extractor.py proximity --candidate "..." --posted "..."
    python coordinate_extractor.py checksum --coordinate "..." --expected 76

Output: JSON to stdout.
"""

from __future__ import annotations

import argparse
import ast
import json
import math
import operator
import re
import sys
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Optional


# ===================================================================
# Data Model
# ===================================================================

@dataclass
class Coordinate:
    """Internal representation of a single coordinate pair in DDM form.

    Stores latitude and longitude as degrees (int) + decimal minutes (float)
    with hemisphere indicators.  Provides conversion to all four standard
    geocaching formats: DD, DDM, DMS, and decimal.
    """

    lat_deg: int
    lat_min: float
    lat_hem: str  # "N" or "S"
    lon_deg: int
    lon_min: float
    lon_hem: str  # "E" or "W"

    def __post_init__(self) -> None:
        """Validate ranges on construction."""
        errors = _validate_fields(
            lat_deg=self.lat_deg,
            lat_min=self.lat_min,
            lat_hem=self.lat_hem,
            lon_deg=self.lon_deg,
            lon_min=self.lon_min,
            lon_hem=self.lon_hem,
        )
        if errors:
            raise ValueError("; ".join(errors))

    # -- Decimal conversion ------------------------------------------------

    def to_decimal_lat(self) -> float:
        """Return latitude as signed decimal degrees."""
        dd = float(
            Decimal(str(self.lat_deg))
            + Decimal(str(self.lat_min)) / Decimal("60")
        )
        return -dd if self.lat_hem == "S" else dd

    def to_decimal_lon(self) -> float:
        """Return longitude as signed decimal degrees."""
        dd = float(
            Decimal(str(self.lon_deg))
            + Decimal(str(self.lon_min)) / Decimal("60")
        )
        return -dd if self.lon_hem == "W" else dd

    # -- String format helpers ---------------------------------------------

    def to_dd_lat(self) -> str:
        val = abs(self.to_decimal_lat())
        return f"{self.lat_hem} {val:.6f}\u00b0"

    def to_dd_lon(self) -> str:
        val = abs(self.to_decimal_lon())
        return f"{self.lon_hem} {val:.6f}\u00b0"

    def to_ddm_lat(self) -> str:
        return f"{self.lat_hem} {self.lat_deg:02d} {self.lat_min:06.3f}"

    def to_ddm_lon(self) -> str:
        return f"{self.lon_hem} {self.lon_deg:03d} {self.lon_min:06.3f}"

    def to_dms_lat(self) -> str:
        whole_min = int(self.lat_min)
        sec = float(
            (Decimal(str(self.lat_min)) - Decimal(str(whole_min)))
            * Decimal("60")
        )
        return (
            f"{self.lat_hem} {self.lat_deg:02d}\u00b0 "
            f"{whole_min:02d}' {sec:05.2f}\""
        )

    def to_dms_lon(self) -> str:
        whole_min = int(self.lon_min)
        sec = float(
            (Decimal(str(self.lon_min)) - Decimal(str(whole_min)))
            * Decimal("60")
        )
        return (
            f"{self.lon_hem} {self.lon_deg:03d}\u00b0 "
            f"{whole_min:02d}' {sec:05.2f}\""
        )

    def to_dict(self) -> dict[str, Any]:
        """Return all four representations for both axes."""
        return {
            "lat": {
                "dd": self.to_dd_lat(),
                "ddm": self.to_ddm_lat(),
                "dms": self.to_dms_lat(),
                "decimal": f"{self.to_decimal_lat():.6f}",
            },
            "lon": {
                "dd": self.to_dd_lon(),
                "ddm": self.to_ddm_lon(),
                "dms": self.to_dms_lon(),
                "decimal": f"{self.to_decimal_lon():.6f}",
            },
        }


# ===================================================================
# Validation helpers
# ===================================================================

def _validate_fields(
    *,
    lat_deg: int = 0,
    lat_min: float = 0.0,
    lat_hem: str = "N",
    lon_deg: int = 0,
    lon_min: float = 0.0,
    lon_hem: str = "E",
    lat_sec: float | None = None,
    lon_sec: float | None = None,
) -> list[str]:
    """Return a list of validation error messages (empty == valid)."""
    errors: list[str] = []
    # Hemisphere
    if lat_hem not in ("N", "S"):
        errors.append(f"latitude hemisphere must be N or S, got '{lat_hem}'")
    if lon_hem not in ("E", "W"):
        errors.append(f"longitude hemisphere must be E or W, got '{lon_hem}'")
    # Degree ranges
    total_lat = float(
        Decimal(str(lat_deg)) + Decimal(str(lat_min)) / Decimal("60")
    )
    if total_lat > 90:
        errors.append("latitude must be -90 to 90")
    total_lon = float(
        Decimal(str(lon_deg)) + Decimal(str(lon_min)) / Decimal("60")
    )
    if total_lon > 180:
        errors.append("longitude must be -180 to 180")
    # Minutes range
    if lat_min < 0 or lat_min >= 60:
        errors.append("latitude minutes must be 0-59.999")
    if lon_min < 0 or lon_min >= 60:
        errors.append("longitude minutes must be 0-59.999")
    # Seconds (if provided)
    if lat_sec is not None and (lat_sec < 0 or lat_sec >= 60):
        errors.append("latitude seconds must be 0-59.999")
    if lon_sec is not None and (lon_sec < 0 or lon_sec >= 60):
        errors.append("longitude seconds must be 0-59.999")
    return errors


def validate_coordinate(
    *,
    lat: float = 0,
    lon: float = 0,
    lat_min: float | None = None,
    lon_min: float | None = None,
    lat_sec: float | None = None,
    lon_sec: float | None = None,
) -> dict[str, Any]:
    """Public validation function.

    Accepts DD values for lat/lon plus optional minutes/seconds for more
    granular checks.  Returns {"valid": bool, "error": str | None}.
    """
    errors: list[str] = []

    # Check minutes if provided
    if lat_min is not None and (lat_min < 0 or lat_min >= 60):
        errors.append("latitude minutes must be 0-59.999")
    if lon_min is not None and (lon_min < 0 or lon_min >= 60):
        errors.append("longitude minutes must be 0-59.999")

    # Check seconds if provided
    if lat_sec is not None and (lat_sec < 0 or lat_sec >= 60):
        errors.append("latitude seconds must be 0-59.999")
    if lon_sec is not None and (lon_sec < 0 or lon_sec >= 60):
        errors.append("longitude seconds must be 0-59.999")

    # Check DD ranges
    if abs(lat) > 90:
        errors.append("latitude must be -90 to 90")
    if abs(lon) > 180:
        errors.append("longitude must be -180 to 180")

    if errors:
        return {"valid": False, "error": "; ".join(errors)}
    return {"valid": True, "error": None}


# ===================================================================
# Conversion helpers
# ===================================================================

def convert_coordinate(
    dd: float,
    *,
    is_latitude: bool = True,
) -> dict[str, Any]:
    """Convert a signed decimal-degree value to DDM components.

    Returns a dict with ddm_hem, ddm_deg, ddm_min, dms_deg, dms_min, dms_sec
    so the caller can format as needed.
    """
    if is_latitude:
        hem = "S" if dd < 0 else "N"
    else:
        hem = "W" if dd < 0 else "E"

    abs_dd = abs(dd)
    deg = int(abs_dd)
    dec_min = float((Decimal(str(abs_dd)) - Decimal(str(deg))) * Decimal("60"))
    whole_min = int(dec_min)
    sec = float(
        (Decimal(str(dec_min)) - Decimal(str(whole_min))) * Decimal("60")
    )

    return {
        "ddm_hem": hem,
        "ddm_deg": deg,
        "ddm_min": round(dec_min, 3),
        "dms_deg": deg,
        "dms_min": whole_min,
        "dms_sec": round(sec, 2),
    }


# ===================================================================
# Regex-based coordinate parser
# ===================================================================

# Unicode helpers for degree/minute/second symbols
_DEG = r"[\u00b0\u00ba]?"           # optional degree symbol
_MIN_SYM = r"['\u2032\u2019]?"      # optional minute symbol
_SEC_SYM = r'["\u2033\u201d]?'      # optional second symbol
_SEP = r"[\s,;/]+"                   # separator between lat and lon

# Hemisphere letters
_LAT_HEM_PRE = r"(?P<lat_hem_pre>[NS])?"
_LAT_HEM_POST = r"(?P<lat_hem_post>[NS])?"
_LON_HEM_PRE = r"(?P<lon_hem_pre>[EW])?"
_LON_HEM_POST = r"(?P<lon_hem_post>[EW])?"

# ---- DMS Pattern ----
# N 40° 26' 46.0" W 079° 58' 55.9"
_DMS_PATTERN = re.compile(
    r"(?P<lat_hem_pre>[NS])\s*"
    r"(?P<lat_deg>\d{1,2})\s*" + _DEG + r"\s*"
    r"(?P<lat_min>\d{1,2})\s*['\u2032\u2019]\s*"
    r"(?P<lat_sec>\d{1,2}(?:\.\d+)?)\s*" + _SEC_SYM + r"\s*"
    r"(?P<lon_hem_pre>[EW])\s*"
    r"(?P<lon_deg>\d{1,3})\s*" + _DEG + r"\s*"
    r"(?P<lon_min>\d{1,2})\s*['\u2032\u2019]\s*"
    r"(?P<lon_sec>\d{1,2}(?:\.\d+)?)\s*" + _SEC_SYM,
    re.IGNORECASE,
)

# ---- DDM Pattern (with hemisphere letters) ----
# N 40 26.767 W 079 58.933  or  N40°26.767' W079°58.933'
_DDM_HEM_PATTERN = re.compile(
    r"(?P<lat_hem>[NS])\s*"
    r"(?P<lat_deg>\d{1,2})\s*" + _DEG + r"\s*"
    r"(?P<lat_min>\d{1,2}\.\d{1,3})\s*" + _MIN_SYM + r"\s+"
    r"(?P<lon_hem>[EW])\s*"
    r"(?P<lon_deg>\d{1,3})\s*" + _DEG + r"\s*"
    r"(?P<lon_min>\d{1,2}\.\d{1,3})\s*" + _MIN_SYM,
    re.IGNORECASE,
)

# ---- DDM Pattern (without hemisphere letters, uses sign) ----
# 40 26.767 -79 58.933
_DDM_SIGN_PATTERN = re.compile(
    r"(?P<lat_sign>[-+]?)(?P<lat_deg>\d{1,2})\s+"
    r"(?P<lat_min>\d{1,2}\.\d{1,3})\s+"
    r"(?P<lon_sign>[-+]?)(?P<lon_deg>\d{1,3})\s+"
    r"(?P<lon_min>\d{1,2}\.\d{1,3})",
)

# ---- Decimal Pattern ----
# 40.446117 -79.982217  or  40.446117, -79.982217
_DECIMAL_PATTERN = re.compile(
    r"(?P<lat>[-+]?\d{1,2}\.\d{3,})"
    r"[\s,]+"
    r"(?P<lon>[-+]?\d{1,3}\.\d{3,})",
)


def _resolve_hemisphere(
    pre: str | None,
    post: str | None,
    sign: str | None = None,
    *,
    is_latitude: bool = True,
) -> str:
    """Determine hemisphere from prefix letter, postfix letter, or sign."""
    hem = (pre or post or "").upper()
    if hem in ("N", "S", "E", "W"):
        return hem
    if sign == "-":
        return "S" if is_latitude else "W"
    return "N" if is_latitude else "E"


def _parse_dms(text: str) -> list[dict[str, Any]]:
    """Extract DMS coordinates from text."""
    results: list[dict[str, Any]] = []
    for m in _DMS_PATTERN.finditer(text):
        lat_hem = m.group("lat_hem_pre").upper()
        lon_hem = m.group("lon_hem_pre").upper()
        lat_deg = int(m.group("lat_deg"))
        lat_min_i = int(m.group("lat_min"))
        lat_sec = float(m.group("lat_sec"))
        lon_deg = int(m.group("lon_deg"))
        lon_min_i = int(m.group("lon_min"))
        lon_sec = float(m.group("lon_sec"))

        # Validate seconds
        if lat_sec >= 60 or lon_sec >= 60:
            continue
        if lat_min_i >= 60 or lon_min_i >= 60:
            continue

        # Convert DMS -> DDM for internal storage
        lat_min_dec = float(
            Decimal(str(lat_min_i)) + Decimal(str(lat_sec)) / Decimal("60")
        )
        lon_min_dec = float(
            Decimal(str(lon_min_i)) + Decimal(str(lon_sec)) / Decimal("60")
        )

        try:
            coord = Coordinate(
                lat_deg=lat_deg,
                lat_min=lat_min_dec,
                lat_hem=lat_hem,
                lon_deg=lon_deg,
                lon_min=lon_min_dec,
                lon_hem=lon_hem,
            )
        except ValueError:
            continue

        result = coord.to_dict()
        result["confidence"] = "high"
        result["original"] = m.group(0).strip()
        result["format_detected"] = "DMS"
        results.append(result)
    return results


def _parse_ddm_hem(text: str) -> list[dict[str, Any]]:
    """Extract DDM coordinates with hemisphere letters."""
    results: list[dict[str, Any]] = []
    for m in _DDM_HEM_PATTERN.finditer(text):
        lat_hem = m.group("lat_hem").upper()
        lon_hem = m.group("lon_hem").upper()
        lat_deg = int(m.group("lat_deg"))
        lat_min = float(m.group("lat_min"))
        lon_deg = int(m.group("lon_deg"))
        lon_min = float(m.group("lon_min"))

        try:
            coord = Coordinate(
                lat_deg=lat_deg,
                lat_min=lat_min,
                lat_hem=lat_hem,
                lon_deg=lon_deg,
                lon_min=lon_min,
                lon_hem=lon_hem,
            )
        except ValueError:
            continue

        result = coord.to_dict()
        result["confidence"] = "high"
        result["original"] = m.group(0).strip()
        result["format_detected"] = "DDM"
        results.append(result)
    return results


def _parse_ddm_sign(text: str) -> list[dict[str, Any]]:
    """Extract DDM coordinates without hemisphere letters (uses sign)."""
    results: list[dict[str, Any]] = []
    for m in _DDM_SIGN_PATTERN.finditer(text):
        lat_sign = m.group("lat_sign")
        lon_sign = m.group("lon_sign")
        lat_deg = int(m.group("lat_deg"))
        lat_min = float(m.group("lat_min"))
        lon_deg = int(m.group("lon_deg"))
        lon_min = float(m.group("lon_min"))

        # Sanity: minutes must be < 60 and degrees reasonable
        if lat_min >= 60 or lon_min >= 60:
            continue
        if lat_deg > 90 or lon_deg > 180:
            continue

        lat_hem = "S" if lat_sign == "-" else "N"
        lon_hem = "W" if lon_sign == "-" else "W"  # Default W for bare lon

        try:
            coord = Coordinate(
                lat_deg=lat_deg,
                lat_min=lat_min,
                lat_hem=lat_hem,
                lon_deg=lon_deg,
                lon_min=lon_min,
                lon_hem=lon_hem,
            )
        except ValueError:
            continue

        result = coord.to_dict()
        result["confidence"] = "medium"
        result["original"] = m.group(0).strip()
        result["format_detected"] = "DDM"
        results.append(result)
    return results


def _parse_decimal(text: str) -> list[dict[str, Any]]:
    """Extract decimal degree coordinate pairs."""
    results: list[dict[str, Any]] = []
    for m in _DECIMAL_PATTERN.finditer(text):
        lat_val = float(m.group("lat"))
        lon_val = float(m.group("lon"))

        # Validate ranges
        if abs(lat_val) > 90 or abs(lon_val) > 180:
            continue

        lat_conv = convert_coordinate(lat_val, is_latitude=True)
        lon_conv = convert_coordinate(lon_val, is_latitude=False)

        try:
            coord = Coordinate(
                lat_deg=lat_conv["ddm_deg"],
                lat_min=lat_conv["ddm_min"],
                lat_hem=lat_conv["ddm_hem"],
                lon_deg=lon_conv["ddm_deg"],
                lon_min=lon_conv["ddm_min"],
                lon_hem=lon_conv["ddm_hem"],
            )
        except ValueError:
            continue

        result = coord.to_dict()
        result["confidence"] = "high"
        result["original"] = m.group(0).strip()
        result["format_detected"] = "decimal"
        results.append(result)
    return results


def _spans_overlap(
    spans: list[tuple[int, int]],
    new_start: int,
    new_end: int,
) -> bool:
    """Check if a new span overlaps any existing span."""
    for s, e in spans:
        if new_start < e and new_end > s:
            return True
    return False


def parse_coordinates(
    text: str,
    *,
    posted: str | None = None,
) -> list[dict[str, Any]]:
    """Parse coordinates from arbitrary text.

    Tries DMS first, then DDM (with hemisphere letters), then DDM (with signs),
    then decimal.  Deduplicates overlapping matches by preferring the higher-
    confidence / more-specific format.

    Args:
        text: Arbitrary text potentially containing coordinate pairs.
        posted: Optional posted coordinates string.  If provided, the result
            closest to these coordinates gets ``is_posted: true``.

    Returns:
        List of coordinate dicts with lat, lon, confidence, original, and
        format_detected fields.
    """
    # Collect all candidate matches with their text spans
    candidates: list[tuple[int, int, dict[str, Any]]] = []

    # DMS (most specific)
    for m in _DMS_PATTERN.finditer(text):
        parsed = _parse_dms(m.group(0))
        if parsed:
            candidates.append((m.start(), m.end(), parsed[0]))

    # DDM with hemisphere
    for m in _DDM_HEM_PATTERN.finditer(text):
        parsed = _parse_ddm_hem(m.group(0))
        if parsed:
            candidates.append((m.start(), m.end(), parsed[0]))

    # DDM with sign
    for m in _DDM_SIGN_PATTERN.finditer(text):
        parsed = _parse_ddm_sign(m.group(0))
        if parsed:
            candidates.append((m.start(), m.end(), parsed[0]))

    # Decimal
    for m in _DECIMAL_PATTERN.finditer(text):
        parsed = _parse_decimal(m.group(0))
        if parsed:
            candidates.append((m.start(), m.end(), parsed[0]))

    # Deduplicate: sort by start position, prefer earlier and higher confidence
    confidence_rank = {"high": 3, "medium": 2, "low": 1}
    candidates.sort(
        key=lambda c: (c[0], -confidence_rank.get(c[2].get("confidence", "low"), 0))
    )

    results: list[dict[str, Any]] = []
    used_spans: list[tuple[int, int]] = []

    for start, end, coord_dict in candidates:
        if not _spans_overlap(used_spans, start, end):
            used_spans.append((start, end))
            coord_dict["is_posted"] = False
            results.append(coord_dict)

    # Handle --posted flag
    if posted and results:
        posted_coords = parse_coordinates(posted)
        if posted_coords:
            posted_lat = float(posted_coords[0]["lat"]["decimal"])
            posted_lon = float(posted_coords[0]["lon"]["decimal"])

            best_idx = 0
            best_dist = float("inf")
            for i, r in enumerate(results):
                rlat = float(r["lat"]["decimal"])
                rlon = float(r["lon"]["decimal"])
                dist = _haversine_miles(posted_lat, posted_lon, rlat, rlon)
                if dist < best_dist:
                    best_dist = dist
                    best_idx = i
            results[best_idx]["is_posted"] = True

    return results


# ===================================================================
# Distance / Haversine
# ===================================================================

_EARTH_RADIUS_MILES = 3958.8
_EARTH_RADIUS_KM = 6371.0


def haversine_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> tuple[float, float]:
    """Calculate great-circle distance between two points.

    Args:
        lat1, lon1: First point in decimal degrees.
        lat2, lon2: Second point in decimal degrees.

    Returns:
        Tuple of (distance_miles, distance_km).
    """
    rlat1, rlat2 = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(rlat1) * math.cos(rlat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    distance_miles = _EARTH_RADIUS_MILES * c
    distance_km = _EARTH_RADIUS_KM * c
    return (distance_miles, distance_km)


def _haversine_miles(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:
    """Calculate great-circle distance between two points in miles."""
    miles, _ = haversine_distance(lat1, lon1, lat2, lon2)
    return miles


# ===================================================================
# Checksum (CORD-06)
# ===================================================================


def compute_checksum(coord_str: str) -> int:
    """Compute the digit-sum checksum of a coordinate string.

    Extracts all digit characters from *coord_str*, ignoring letters,
    spaces, periods, and other symbols, then returns the sum of their
    individual integer values.

    Args:
        coord_str: A coordinate string like "N 40 26.767 W 079 58.933".

    Returns:
        Integer digit sum.
    """
    return sum(int(c) for c in coord_str if c.isdigit())


# ===================================================================
# Formula Substitution (CORD-04)
# ===================================================================

# Safe AST node types allowed in expression evaluation
_SAFE_NODES = (
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.Constant,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.FloorDiv,
    ast.Mod,
    ast.USub,
    ast.UAdd,
)


def _safe_eval_ast(node: ast.AST) -> int:
    """Evaluate an AST node containing only safe arithmetic operations.

    Recursively walks the AST and computes the result without using
    Python's built-in eval() on arbitrary strings.  Only integer
    arithmetic with +, -, *, //, % is permitted.
    """
    if isinstance(node, ast.Expression):
        return _safe_eval_ast(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, int):
            return node.value
        raise ValueError(f"Non-integer constant: {node.value}")
    if isinstance(node, ast.UnaryOp):
        operand = _safe_eval_ast(node.operand)
        if isinstance(node.op, ast.USub):
            return -operand
        if isinstance(node.op, ast.UAdd):
            return operand
        raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
    if isinstance(node, ast.BinOp):
        left = _safe_eval_ast(node.left)
        right = _safe_eval_ast(node.right)
        ops = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod,
        }
        op_func = ops.get(type(node.op))
        if op_func is None:
            raise ValueError(f"Unsupported operator: {type(node.op).__name__}")
        return op_func(left, right)
    raise ValueError(f"Unsupported AST node: {type(node).__name__}")


def evaluate_expression(expr: str, variables: dict[str, int]) -> int:
    """Evaluate a formula expression with variable substitution.

    Supports: +, -, *, / (integer division), mod(X,Y).
    Variables are single uppercase A-Z letters replaced from *variables*.

    Args:
        expr: Expression string, e.g. "A+B", "(A+B)*C", "mod(A,B)".
        variables: Mapping of single uppercase letters to integer values.

    Returns:
        Integer result (must be 0-9 for use as a single coordinate digit).

    Raises:
        ValueError: If result is not 0-9, variable is missing, or
            expression is invalid.
    """
    # Normalize: replace mod(X,Y) with (X%Y)
    normalized = re.sub(
        r"mod\(([^,]+),\s*([^)]+)\)",
        r"((\1)%(\2))",
        expr,
    )

    # Replace single uppercase variable letters with their values
    def _replace_var(m: re.Match) -> str:
        var = m.group(0)
        if var not in variables:
            raise ValueError(f"Missing variable: {var}")
        return str(variables[var])

    # Replace variables (single uppercase A-Z not preceded/followed by
    # other letters)
    substituted = re.sub(r"(?<![A-Za-z])[A-Z](?![A-Za-z])", _replace_var, normalized)

    # Replace / with // for integer division
    substituted = substituted.replace("/", "//")
    # Fix double-replacement: %%  (from mod replacement creating //)
    # Actually // from / is fine; we just need to avoid breaking %
    # But % never contains / so this is safe.

    # Parse and validate AST
    try:
        tree = ast.parse(substituted, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"Invalid expression: {expr}") from exc

    # Verify all nodes are safe
    for node in ast.walk(tree):
        if not isinstance(node, _SAFE_NODES):
            raise ValueError(
                f"Unsafe expression node: {type(node).__name__} in '{expr}'"
            )

    # Evaluate safely
    result = _safe_eval_ast(tree)

    # Validate single digit
    if result < 0 or result > 9:
        raise ValueError(
            f"Expression ({expr}) evaluates to {result}, "
            f"must be single digit 0-9"
        )

    return result


def substitute_template(
    template: str,
    variables: dict[str, int],
) -> str:
    """Substitute variables and evaluate expressions in a coordinate template.

    Processing order:
      1. Find and evaluate all parenthesized expressions like ``(A+B)``
      2. Replace remaining single uppercase A-Z letters with digit values

    Variables have global scope (D-02): the same dict applies to the
    entire template.

    Args:
        template: Coordinate template string with variable placeholders.
        variables: Mapping of uppercase letters to integer digit values.

    Returns:
        The substituted string with all variables and expressions resolved.

    Raises:
        ValueError: If a variable is missing or an expression result is
            not a single digit 0-9.
    """
    result = template

    # First pass: normalize mod() calls into parenthesized modulo expressions
    # before the general parenthesized expression evaluator runs.
    # mod(X,Y) -> (X%Y) so the paren evaluator can handle it.
    result = re.sub(
        r"mod\(([^,]+),\s*([^)]+)\)",
        r"((\1)%(\2))",
        result,
    )

    # Second pass: evaluate parenthesized expressions (innermost first)
    def _eval_match(m: re.Match) -> str:
        inner = m.group(1)
        value = evaluate_expression(inner, variables)
        return str(value)

    # Repeatedly resolve innermost parenthesized expressions until none remain
    # This handles nested parens like ((A+B)*C)
    paren_pattern = re.compile(r"\(([^()]+)\)")
    prev = None
    while prev != result:
        prev = result
        result = paren_pattern.sub(_eval_match, result)

    # Second pass: replace each uppercase letter A-Z that is in the
    # variables dict.  Iterate character-by-character so consecutive
    # variables like "DEF" are each replaced independently.
    # Letters NOT in the dict (e.g., hemisphere markers N, S, E, W)
    # are left as-is.  Any uppercase letter that is not a known
    # hemisphere marker and not in the dict is a missing variable.
    _HEMISPHERE_MARKERS = {"N", "S", "E", "W"}
    chars: list[str] = []
    for ch in result:
        if ch.isupper() and ch in variables:
            chars.append(str(variables[ch]))
        elif ch.isupper() and ch not in _HEMISPHERE_MARKERS:
            raise ValueError(f"Missing variable: {ch}")
        else:
            chars.append(ch)
    result = "".join(chars)

    return result


# ===================================================================
# CLI
# ===================================================================

def _build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser with subcommands."""
    parser = argparse.ArgumentParser(
        prog="coordinate_extractor",
        description="Parse, convert, and validate geocaching coordinates.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # -- parse subcommand --------------------------------------------------
    parse_cmd = subparsers.add_parser(
        "parse",
        help="Extract coordinates from text.",
    )
    parse_cmd.add_argument(
        "--text",
        required=True,
        help="Text to search for coordinates.",
    )
    parse_cmd.add_argument(
        "--posted",
        default=None,
        help="Posted coordinates string to flag the matching result.",
    )

    # -- substitute subcommand ---------------------------------------------
    sub_cmd = subparsers.add_parser(
        "substitute",
        help="Replace formula variables and evaluate expressions in a template.",
    )
    sub_cmd.add_argument(
        "--template",
        required=True,
        help="Coordinate template with variable placeholders (e.g., N 40 0A.BCD ...).",
    )
    sub_cmd.add_argument(
        "--values",
        required=True,
        help='JSON dict of variable values (e.g., \'{"A":3,"B":5}\').',
    )

    # -- proximity subcommand -----------------------------------------------
    prox_cmd = subparsers.add_parser(
        "proximity",
        help="Validate candidate coordinates are within threshold of posted.",
    )
    prox_cmd.add_argument(
        "--candidate",
        required=True,
        help="Candidate (solved) coordinates string.",
    )
    prox_cmd.add_argument(
        "--posted",
        required=True,
        help="Posted (fake) coordinates string.",
    )

    # -- checksum subcommand ------------------------------------------------
    chk_cmd = subparsers.add_parser(
        "checksum",
        help="Verify digit-sum of coordinate string against expected value.",
    )
    chk_cmd.add_argument(
        "--coordinate",
        required=True,
        help="Coordinate string to compute checksum for.",
    )
    chk_cmd.add_argument(
        "--expected",
        required=True,
        type=int,
        help="Expected digit-sum checksum value.",
    )

    return parser


_PROXIMITY_THRESHOLD_MILES = 2.0
_PROXIMITY_THRESHOLD_KM = 3.2


def main(argv: list[str] | None = None) -> None:
    """Entry point for CLI invocation."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "parse":
        results = parse_coordinates(args.text, posted=args.posted)
        output = {"coordinates": results}
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "substitute":
        try:
            variables = json.loads(args.values)
        except json.JSONDecodeError as exc:
            output = {"error": f"Invalid JSON for --values: {exc}"}
            print(json.dumps(output, indent=2, ensure_ascii=False))
            sys.exit(1)

        try:
            substituted = substitute_template(args.template, variables)
        except ValueError as exc:
            output = {"error": str(exc)}
            print(json.dumps(output, indent=2, ensure_ascii=False))
            sys.exit(1)

        coords = parse_coordinates(substituted)
        output = {
            "substituted": substituted,
            "coordinates": coords,
            "variables_used": variables,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "proximity":
        cand_coords = parse_coordinates(args.candidate)
        post_coords = parse_coordinates(args.posted)

        if not cand_coords:
            output = {"error": "Could not parse candidate coordinates"}
            print(json.dumps(output, indent=2, ensure_ascii=False))
            sys.exit(1)
        if not post_coords:
            output = {"error": "Could not parse posted coordinates"}
            print(json.dumps(output, indent=2, ensure_ascii=False))
            sys.exit(1)

        clat = float(cand_coords[0]["lat"]["decimal"])
        clon = float(cand_coords[0]["lon"]["decimal"])
        plat = float(post_coords[0]["lat"]["decimal"])
        plon = float(post_coords[0]["lon"]["decimal"])

        dist_miles, dist_km = haversine_distance(clat, clon, plat, plon)
        passes = dist_miles <= _PROXIMITY_THRESHOLD_MILES

        if passes:
            message = f"{dist_miles:.2f} miles -- PASS"
        else:
            over = dist_miles - _PROXIMITY_THRESHOLD_MILES
            message = f"{dist_miles:.2f} miles -- FAIL, {over:.2f} mi over limit"

        output = {
            "pass": passes,
            "distance_miles": round(dist_miles, 4),
            "distance_km": round(dist_km, 4),
            "threshold_miles": _PROXIMITY_THRESHOLD_MILES,
            "threshold_km": _PROXIMITY_THRESHOLD_KM,
            "message": message,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))

    elif args.command == "checksum":
        computed = compute_checksum(args.coordinate)
        digits_used = "".join(
            c for c in args.coordinate if c.isdigit()
        )
        passes = computed == args.expected

        output = {
            "pass": passes,
            "computed_sum": computed,
            "expected_sum": args.expected,
            "digits_used": digits_used,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
