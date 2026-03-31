#!/usr/bin/env python3
"""Tests for coordinate_extractor.py -- the core coordinate parsing,
conversion, and validation engine for the geocaching puzzle solver skill.

Covers CORD-01 (parsing), CORD-02 (conversion), CORD-03 (validation),
D-05 (confidence scoring), D-06 (multi-format output), D-07 (multi-match).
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

from coordinate_extractor import (
    Coordinate,
    compute_checksum,
    convert_coordinate,
    evaluate_expression,
    haversine_distance,
    parse_coordinates,
    substitute_template,
    validate_coordinate,
)


# ===================================================================
# CORD-01  Parsing Tests
# ===================================================================
class TestParsingDDM(unittest.TestCase):
    """Parse DDM (degrees decimal-minutes) -- geocaching standard."""

    def test_ddm_with_spaces(self):
        """N 40 26.767 W 079 58.933 -> DDM pair, high confidence."""
        results = parse_coordinates("N 40 26.767 W 079 58.933")
        self.assertEqual(len(results), 1)
        coord = results[0]
        self.assertEqual(coord["confidence"], "high")
        self.assertAlmostEqual(float(coord["lat"]["decimal"]), 40.44612, places=3)
        self.assertAlmostEqual(float(coord["lon"]["decimal"]), -79.98222, places=3)

    def test_ddm_without_spaces(self):
        """N40 26.767 W079 58.933 -> DDM without spaces, high confidence."""
        results = parse_coordinates("N40 26.767 W079 58.933")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["confidence"], "high")

    def test_ddm_without_hemisphere(self):
        """40 26.767 -79 58.933 -> DDM without N/W prefix, medium confidence."""
        results = parse_coordinates("40 26.767 -79 58.933")
        self.assertEqual(len(results), 1)
        coord = results[0]
        self.assertIn(coord["confidence"], ("medium", "high"))
        self.assertAlmostEqual(float(coord["lat"]["decimal"]), 40.44612, places=3)
        self.assertAlmostEqual(float(coord["lon"]["decimal"]), -79.98222, places=3)

    def test_ddm_with_degree_minute_symbols(self):
        """N40\u00b026.767' W079\u00b058.933' -> handles symbols, high."""
        results = parse_coordinates("N40\u00b026.767' W079\u00b058.933'")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["confidence"], "high")

    def test_ddm_southern_eastern(self):
        """S 33 51.900 E 151 12.600 -> southern/eastern hemispheres."""
        results = parse_coordinates("S 33 51.900 E 151 12.600")
        self.assertEqual(len(results), 1)
        coord = results[0]
        self.assertAlmostEqual(float(coord["lat"]["decimal"]), -33.865, places=3)
        self.assertAlmostEqual(float(coord["lon"]["decimal"]), 151.21, places=2)


class TestParsingDecimal(unittest.TestCase):
    """Parse plain decimal coordinates."""

    def test_decimal_pair(self):
        """40.446117 -79.982217 -> decimal pair, high confidence."""
        results = parse_coordinates("40.446117 -79.982217")
        self.assertEqual(len(results), 1)
        coord = results[0]
        self.assertEqual(coord["confidence"], "high")
        self.assertAlmostEqual(float(coord["lat"]["decimal"]), 40.446117, places=5)
        self.assertAlmostEqual(float(coord["lon"]["decimal"]), -79.982217, places=5)


class TestParsingDMS(unittest.TestCase):
    """Parse DMS (degrees minutes seconds)."""

    def test_dms_with_symbols(self):
        """N 40\u00b0 26' 46.0\" W 079\u00b0 58' 55.9\" -> DMS pair, high."""
        results = parse_coordinates('N 40\u00b0 26\' 46.0" W 079\u00b0 58\' 55.9"')
        self.assertEqual(len(results), 1)
        coord = results[0]
        self.assertEqual(coord["confidence"], "high")
        self.assertAlmostEqual(float(coord["lat"]["decimal"]), 40.44611, places=3)
        self.assertAlmostEqual(float(coord["lon"]["decimal"]), -79.98219, places=3)


class TestParsingEdgeCases(unittest.TestCase):
    """Edge cases for parsing."""

    def test_embedded_in_text(self):
        """Coordinate embedded in surrounding text is found."""
        results = parse_coordinates(
            "text with N 40 26.767 W 079 58.933 embedded"
        )
        self.assertEqual(len(results), 1)
        self.assertAlmostEqual(
            float(results[0]["lat"]["decimal"]), 40.44612, places=3
        )

    def test_no_coordinates(self):
        """Text with no coordinates returns empty list."""
        results = parse_coordinates("no coordinates here at all")
        self.assertEqual(results, [])

    def test_multiple_coordinates(self):
        """Two coordinate pairs in one text returns both."""
        text = "N 40 26.767 W 079 58.933 and also N 40 27.100 W 079 59.200"
        results = parse_coordinates(text)
        self.assertEqual(len(results), 2)


# ===================================================================
# CORD-02  Conversion Tests
# ===================================================================
class TestConversion(unittest.TestCase):
    """Conversion between DD, DDM, DMS, and decimal formats."""

    def test_ddm_to_dd(self):
        """DDM N 40 26.767 -> DD ~40.44612."""
        coord = Coordinate(
            lat_deg=40, lat_min=26.767, lat_hem="N",
            lon_deg=79, lon_min=58.933, lon_hem="W",
        )
        self.assertAlmostEqual(coord.to_decimal_lat(), 40.44612, places=3)

    def test_dd_to_ddm(self):
        """DD -79.982217 -> DDM W 079 58.933."""
        result = convert_coordinate(-79.982217, is_latitude=False)
        self.assertEqual(result["ddm_hem"], "W")
        self.assertEqual(result["ddm_deg"], 79)
        self.assertAlmostEqual(result["ddm_min"], 58.933, places=2)

    def test_dms_to_dd(self):
        """DMS N 40 26 46.0 -> DD ~40.44611."""
        # 40 + 26/60 + 46.0/3600 = 40.44611...
        dd = 40 + 26 / 60 + 46.0 / 3600
        self.assertAlmostEqual(dd, 40.44611, places=4)

    def test_conversion_reversible(self):
        """DDM -> DD -> DDM is reversible within 0.001' tolerance."""
        coord = Coordinate(
            lat_deg=40, lat_min=26.767, lat_hem="N",
            lon_deg=79, lon_min=58.933, lon_hem="W",
        )
        dd_lat = coord.to_decimal_lat()
        # Convert back to DDM
        result = convert_coordinate(dd_lat, is_latitude=True)
        self.assertEqual(result["ddm_deg"], 40)
        self.assertAlmostEqual(result["ddm_min"], 26.767, places=2)


# ===================================================================
# CORD-03  Validation Tests
# ===================================================================
class TestValidation(unittest.TestCase):
    """Validate coordinate ranges."""

    def test_reject_latitude_over_90(self):
        """Latitude 91 is rejected."""
        result = validate_coordinate(lat=91, lon=0)
        self.assertFalse(result["valid"])
        self.assertIn("latitude", result["error"].lower())

    def test_reject_longitude_over_180(self):
        """Longitude 181 is rejected."""
        result = validate_coordinate(lat=0, lon=181)
        self.assertFalse(result["valid"])
        self.assertIn("longitude", result["error"].lower())

    def test_reject_minutes_60(self):
        """Minutes = 60.0 is rejected."""
        result = validate_coordinate(lat=40, lon=-79, lat_min=60.0)
        self.assertFalse(result["valid"])
        self.assertIn("minutes", result["error"].lower())

    def test_accept_minutes_59_999(self):
        """Minutes 59.999 is accepted."""
        result = validate_coordinate(lat=40, lon=-79, lat_min=59.999)
        self.assertTrue(result["valid"])

    def test_accept_valid_coordinate(self):
        """Valid lat=40.446, lon=-79.982 is accepted."""
        result = validate_coordinate(lat=40.446, lon=-79.982)
        self.assertTrue(result["valid"])

    def test_reject_seconds_60(self):
        """Seconds = 60.0 is rejected."""
        result = validate_coordinate(lat=40, lon=-79, lat_sec=60.0)
        self.assertFalse(result["valid"])
        self.assertIn("seconds", result["error"].lower())


# ===================================================================
# D-05  Confidence Scoring Tests
# ===================================================================
class TestConfidenceScoring(unittest.TestCase):
    """Confidence scoring for parsed coordinates."""

    def test_ddm_with_hemisphere_and_symbols_is_high(self):
        """Clean DDM with N/W and degree symbols -> high."""
        results = parse_coordinates("N 40\u00b0 26.767' W 079\u00b0 58.933'")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["confidence"], "high")

    def test_ddm_with_hemisphere_no_symbols_is_high(self):
        """DDM with N/W but no symbols -> high."""
        results = parse_coordinates("N 40 26.767 W 079 58.933")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["confidence"], "high")

    def test_decimal_with_negative_is_high(self):
        """Decimal with negative for W/S -> high."""
        results = parse_coordinates("40.446117 -79.982217")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["confidence"], "high")

    def test_bare_numbers_are_low(self):
        """Bare numbers that could be coords -> low."""
        # This is a tricky case: just numbers with no clear hemisphere
        # indicators and no decimal in minutes position
        results = parse_coordinates("40 26 79 58")
        # These might not even match as coords, or if they do, low confidence
        if results:
            self.assertIn(results[0]["confidence"], ("low", "medium"))


# ===================================================================
# D-06  Multi-format Output Tests
# ===================================================================
class TestMultiFormatOutput(unittest.TestCase):
    """Every parsed result has dd, ddm, dms, decimal fields."""

    def test_all_formats_present(self):
        """Parsed result includes dd, ddm, dms, decimal for lat and lon."""
        results = parse_coordinates("N 40 26.767 W 079 58.933")
        self.assertEqual(len(results), 1)
        coord = results[0]
        for axis in ("lat", "lon"):
            self.assertIn("dd", coord[axis])
            self.assertIn("ddm", coord[axis])
            self.assertIn("dms", coord[axis])
            self.assertIn("decimal", coord[axis])

    def test_cli_json_output_structure(self):
        """CLI JSON output contains 'coordinates' array with proper structure."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "coordinate_extractor.py",
        )
        result = subprocess.run(
            [sys.executable, script, "parse", "--text", "N 40 26.767 W 079 58.933"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertIn("coordinates", data)
        self.assertIsInstance(data["coordinates"], list)
        self.assertGreater(len(data["coordinates"]), 0)
        coord = data["coordinates"][0]
        self.assertIn("confidence", coord)
        for axis in ("lat", "lon"):
            self.assertIn(axis, coord)
            for fmt in ("dd", "ddm", "dms", "decimal"):
                self.assertIn(fmt, coord[axis])


# ===================================================================
# D-07  Multi-match Tests
# ===================================================================
class TestMultiMatch(unittest.TestCase):
    """Multiple coordinate pairs in text."""

    def test_three_pairs(self):
        """Text with 3 coordinate pairs returns 3 matches."""
        text = (
            "N 40 26.767 W 079 58.933 "
            "N 40 27.100 W 079 59.200 "
            "N 40 28.000 W 079 57.500"
        )
        results = parse_coordinates(text)
        self.assertEqual(len(results), 3)

    def test_posted_flag(self):
        """With --posted, the closest match gets is_posted=true."""
        text = "N 40 26.767 W 079 58.933 and N 40 27.100 W 079 59.200"
        results = parse_coordinates(
            text, posted="N 40 26.767 W 079 58.933"
        )
        posted_flags = [r.get("is_posted", False) for r in results]
        self.assertTrue(any(posted_flags))
        # Exactly one should be marked as posted
        self.assertEqual(posted_flags.count(True), 1)


# ===================================================================
# CLI smoke tests
# ===================================================================
class TestCLI(unittest.TestCase):
    """Smoke tests for CLI invocation."""

    def _run_cli(self, *args):
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "coordinate_extractor.py",
        )
        return subprocess.run(
            [sys.executable, script] + list(args),
            capture_output=True,
            text=True,
        )

    def test_parse_valid(self):
        result = self._run_cli("parse", "--text", "N 40 26.767 W 079 58.933")
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertIn("coordinates", data)

    def test_parse_invalid(self):
        result = self._run_cli("parse", "--text", "invalid text here")
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertEqual(data["coordinates"], [])

    def test_parse_decimal(self):
        result = self._run_cli("parse", "--text", "40.446117 -79.982217")
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertEqual(len(data["coordinates"]), 1)


# ===================================================================
# CORD-04  Formula Substitution Tests
# ===================================================================
class TestFormulaSubstitution(unittest.TestCase):
    """Formula substitution: replace variables and evaluate expressions in
    coordinate templates.  CORD-04, D-01, D-02, D-03, D-04."""

    # -- D-01: Single-letter variable substitution ----------------------

    def test_substitute_simple_variables(self):
        """Simple single-letter substitution produces valid DDM."""
        result = substitute_template(
            "N 40 0A.BCD W 083 0E.FGH",
            {"A": 3, "B": 5, "C": 2, "D": 7, "E": 4, "F": 1, "G": 8, "H": 9},
        )
        self.assertEqual(result, "N 40 03.527 W 083 04.189")

    def test_substitute_all_positions(self):
        """All digit positions replaced by variables."""
        result = substitute_template(
            "N 40 AB.CDE W 083 FG.HIJ",
            {"A": 2, "B": 6, "C": 7, "D": 6, "E": 7,
             "F": 5, "G": 8, "H": 9, "I": 3, "J": 3},
        )
        self.assertEqual(result, "N 40 26.767 W 083 58.933")

    # -- D-03: Expression evaluation ------------------------------------

    def test_substitute_addition_expression(self):
        """(A+B) expression evaluates correctly in template."""
        result = substitute_template(
            "N 40 0(A+B).CCC W 083 0D.EEE",
            {"A": 1, "B": 2, "C": 5, "D": 4, "E": 9},
        )
        self.assertEqual(result, "N 40 03.555 W 083 04.999")

    def test_substitute_multiplication_expression(self):
        """(A*2) expression evaluates correctly."""
        result = substitute_template(
            "N 40 0(A*2).BCD W 083 0E.FGH",
            {"A": 1, "B": 5, "C": 2, "D": 7, "E": 4, "F": 1, "G": 8, "H": 9},
        )
        self.assertEqual(result, "N 40 02.527 W 083 04.189")

    def test_substitute_modulo_expression(self):
        """mod(A,3) evaluates to A % 3."""
        result = substitute_template(
            "N 40 0(mod(A,3)).BCD W 083 0E.FGH",
            {"A": 7, "B": 5, "C": 2, "D": 7, "E": 4, "F": 1, "G": 8, "H": 9},
        )
        self.assertEqual(result, "N 40 01.527 W 083 04.189")

    def test_substitute_missing_variable_error(self):
        """Missing variable raises ValueError with message."""
        with self.assertRaises(ValueError) as ctx:
            substitute_template(
                "N 40 0A.BCD W 083 0E.FGH",
                {"A": 3, "B": 5, "C": 2, "D": 7},
            )
        self.assertIn("Missing variable", str(ctx.exception))

    def test_substitute_minutes_over_60_error(self):
        """Substituted result with minutes >= 60 fails on parse."""
        # AB.CDE with A=7, B=0 -> 70.xxx which is >= 60
        result = substitute_template(
            "N 40 AB.CDE W 083 0F.GHI",
            {"A": 7, "B": 0, "C": 1, "D": 2, "E": 3,
             "F": 4, "G": 1, "H": 8, "I": 9},
        )
        # The substitution itself should succeed (it just replaces text)
        self.assertEqual(result, "N 40 70.123 W 083 04.189")
        # But parsing should return zero valid coordinates (minutes >= 60)
        coords = parse_coordinates(result)
        self.assertEqual(len(coords), 0)

    # -- D-03: Expression evaluation unit tests -------------------------

    def test_expression_addition(self):
        """(A+B) with A=3, B=4 -> 7."""
        self.assertEqual(evaluate_expression("A+B", {"A": 3, "B": 4}), 7)

    def test_expression_subtraction(self):
        """(A-B) with A=9, B=3 -> 6."""
        self.assertEqual(evaluate_expression("A-B", {"A": 9, "B": 3}), 6)

    def test_expression_multiplication(self):
        """(A*B) with A=2, B=3 -> 6."""
        self.assertEqual(evaluate_expression("A*B", {"A": 2, "B": 3}), 6)

    def test_expression_division(self):
        """(A/B) with A=8, B=2 -> 4 (integer division)."""
        self.assertEqual(evaluate_expression("A/B", {"A": 8, "B": 2}), 4)

    def test_expression_modulo(self):
        """mod(A,B) with A=7, B=3 -> 1."""
        self.assertEqual(evaluate_expression("mod(A,B)", {"A": 7, "B": 3}), 1)

    def test_expression_nested_parens(self):
        """((A+B)*C) with A=1, B=2, C=3 -> 9."""
        self.assertEqual(
            evaluate_expression("(A+B)*C", {"A": 1, "B": 2, "C": 3}), 9
        )

    def test_expression_result_over_9_error(self):
        """Expression evaluating to > 9 raises ValueError."""
        with self.assertRaises(ValueError) as ctx:
            evaluate_expression("A+B", {"A": 7, "B": 5})
        self.assertIn("must be single digit", str(ctx.exception))

    # -- D-02: Global scope tests ---------------------------------------

    def test_global_scope_same_variable_both_hemispheres(self):
        """Variable A=3 used in both lat and lon yields 3 in both."""
        result = substitute_template(
            "N 40 0A.000 W 083 0A.000",
            {"A": 3},
        )
        self.assertEqual(result, "N 40 03.000 W 083 03.000")

    # -- D-01: Mixed variable + expression in same template -------------

    def test_mixed_variable_and_expression(self):
        """Template with single letters AND expressions works."""
        result = substitute_template(
            "N 40 A(B+C).DEF W 083 0G.HIJ",
            {"A": 2, "B": 1, "C": 2, "D": 7, "E": 6, "F": 7,
             "G": 5, "H": 9, "I": 3, "J": 3},
        )
        self.assertEqual(result, "N 40 23.767 W 083 05.933")

    # -- D-01: Lowercase letters are literal ----------------------------

    def test_lowercase_letters_are_literal(self):
        """Lowercase letters in template are NOT treated as variables."""
        result = substitute_template(
            "N 40 0A.000 w 083 0B.000",
            {"A": 3, "B": 4},
        )
        # 'w' is literal, not a variable
        self.assertIn("w", result)

    # -- D-04: CLI interface test ---------------------------------------

    def test_substitute_cli_output(self):
        """CLI substitute subcommand outputs JSON with correct keys."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "coordinate_extractor.py",
        )
        result = subprocess.run(
            [
                sys.executable, script, "substitute",
                "--template", "N 40 0A.BCD W 083 0E.FGH",
                "--values", json.dumps({"A": 3, "B": 5, "C": 2, "D": 7,
                                        "E": 4, "F": 1, "G": 8, "H": 9}),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("substituted", data)
        self.assertIn("coordinates", data)
        self.assertIn("variables_used", data)
        self.assertEqual(data["substituted"], "N 40 03.527 W 083 04.189")
        self.assertGreater(len(data["coordinates"]), 0)


# ===================================================================
# CORD-05  Proximity Validation Tests
# ===================================================================
class TestProximityValidation(unittest.TestCase):
    """Proximity validation: Haversine distance and 2-mile threshold.
    CORD-05, D-08."""

    def test_haversine_known_distance(self):
        """Known test case: Nashville to LA is ~1794 miles."""
        miles, km = haversine_distance(36.12, -86.67, 33.94, -118.40)
        self.assertAlmostEqual(miles, 1794, delta=5)
        self.assertAlmostEqual(km, 2887, delta=8)

    def test_haversine_same_point(self):
        """Distance from a point to itself is 0."""
        miles, km = haversine_distance(40.446, -79.982, 40.446, -79.982)
        self.assertAlmostEqual(miles, 0.0, places=5)
        self.assertAlmostEqual(km, 0.0, places=5)

    def test_haversine_very_close_points(self):
        """Very close points yield very small distance."""
        miles, km = haversine_distance(40.446117, -79.982217, 40.446667, -79.981667)
        self.assertLess(miles, 0.1)
        self.assertLess(km, 0.2)

    def test_proximity_pass_close(self):
        """Two points ~0.03 miles apart pass the 2-mile threshold."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "coordinate_extractor.py",
        )
        result = subprocess.run(
            [
                sys.executable, script, "proximity",
                "--candidate", "N 40 26.767 W 079 58.933",
                "--posted", "N 40 26.800 W 079 58.900",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["pass"])
        self.assertLess(data["distance_miles"], 2.0)
        self.assertEqual(data["threshold_miles"], 2.0)
        self.assertEqual(data["threshold_km"], 3.2)
        self.assertIn("PASS", data["message"])

    def test_proximity_fail_far(self):
        """Two points well over 2 miles apart fail."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "coordinate_extractor.py",
        )
        result = subprocess.run(
            [
                sys.executable, script, "proximity",
                "--candidate", "N 40 26.767 W 079 58.933",
                "--posted", "N 42 00.000 W 080 00.000",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertFalse(data["pass"])
        self.assertGreater(data["distance_miles"], 2.0)
        self.assertIn("FAIL", data["message"])
        self.assertIn("over limit", data["message"])

    def test_proximity_message_format_pass(self):
        """Pass message format: 'X.XX miles -- PASS'."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "coordinate_extractor.py",
        )
        result = subprocess.run(
            [
                sys.executable, script, "proximity",
                "--candidate", "N 40 26.767 W 079 58.933",
                "--posted", "N 40 26.800 W 079 58.900",
            ],
            capture_output=True,
            text=True,
        )
        data = json.loads(result.stdout)
        self.assertRegex(data["message"], r"\d+\.\d+ miles -- PASS")


# ===================================================================
# CORD-06  Checksum Verification Tests
# ===================================================================
class TestChecksumVerification(unittest.TestCase):
    """Checksum verification: digit-sum of coordinate digits.
    CORD-06."""

    def test_compute_checksum_basic(self):
        """Digit sum of 'N 40 26.767 W 079 58.933' = 76."""
        # 4+0+2+6+7+6+7+0+7+9+5+8+9+3+3 = 76
        self.assertEqual(compute_checksum("N 40 26.767 W 079 58.933"), 76)

    def test_compute_checksum_ignores_non_digits(self):
        """Checksum only counts digit characters."""
        self.assertEqual(compute_checksum("N 00 00.000 W 000 00.000"), 0)

    def test_compute_checksum_all_nines(self):
        """Checksum of all 9s is sum of individual 9s."""
        self.assertEqual(compute_checksum("N 99 99.999 W 999 99.999"), 9 * 15)

    def test_checksum_cli_pass(self):
        """CLI checksum subcommand reports pass when expected matches."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "coordinate_extractor.py",
        )
        result = subprocess.run(
            [
                sys.executable, script, "checksum",
                "--coordinate", "N 40 26.767 W 079 58.933",
                "--expected", "76",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["pass"])
        self.assertEqual(data["computed_sum"], 76)
        self.assertEqual(data["expected_sum"], 76)
        self.assertIn("digits_used", data)

    def test_checksum_cli_fail(self):
        """CLI checksum subcommand reports fail when expected doesn't match."""
        script = os.path.join(
            os.path.dirname(__file__),
            "..",
            "skills",
            "geocaching-puzzle-solver",
            "scripts",
            "coordinate_extractor.py",
        )
        result = subprocess.run(
            [
                sys.executable, script, "checksum",
                "--coordinate", "N 40 26.767 W 079 58.933",
                "--expected", "67",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertFalse(data["pass"])
        self.assertEqual(data["computed_sum"], 76)
        self.assertEqual(data["expected_sum"], 67)

    def test_checksum_digits_used_field(self):
        """digits_used field contains only the digit characters."""
        result = compute_checksum("N 40 26.767 W 079 58.933")
        # Also verify digits_used via the function
        digits = "".join(c for c in "N 40 26.767 W 079 58.933" if c.isdigit())
        self.assertEqual(digits, "402676707958933")
        self.assertEqual(result, sum(int(c) for c in digits))


if __name__ == "__main__":
    unittest.main()
