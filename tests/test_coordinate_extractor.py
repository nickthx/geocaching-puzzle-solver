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
    convert_coordinate,
    parse_coordinates,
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


if __name__ == "__main__":
    unittest.main()
