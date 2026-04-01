#!/usr/bin/env python3
"""Tests for image_analyzer.py -- Image analysis for geocaching puzzles.

Covers IMAG-01 (EXIF/GPS extraction), IMAG-02 (pixel color sampling),
IMAG-03 (channel separation), IMAG-04 (brightness/contrast enhancement),
IMAG-05 (LSB steganography), IMAG-06 (EOF appended data detection),
IMAG-07 (image diff), IMAG-08 (dimension digit extraction).
"""

import io
import json
import os
import subprocess
import sys
import tempfile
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

from PIL import Image

from image_analyzer import (
    _gps_to_decimal,
    analyze_dimensions,
    extract_exif,
    get_pixel_colors,
)

SCRIPT_PATH = os.path.join(os.path.abspath(SCRIPTS_DIR), "image_analyzer.py")


# ---------------------------------------------------------------------------
# Helpers: create test images on-the-fly
# ---------------------------------------------------------------------------
def create_test_png(width, height, color=(255, 0, 0), tmp_dir=None):
    """Create a solid-color PNG in a temp directory and return its path."""
    if tmp_dir is None:
        tmp_dir = tempfile.mkdtemp()
    path = os.path.join(tmp_dir, f"test_{width}x{height}.png")
    img = Image.new("RGB", (width, height), color)
    img.save(path, format="PNG")
    return path


def create_test_jpeg(width=10, height=10, color=(128, 128, 128), tmp_dir=None):
    """Create a simple JPEG and return its path."""
    if tmp_dir is None:
        tmp_dir = tempfile.mkdtemp()
    path = os.path.join(tmp_dir, "test.jpg")
    img = Image.new("RGB", (width, height), color)
    img.save(path, format="JPEG")
    return path


# =========================================================================
# IMAG-01: EXIF / GPS extraction
# =========================================================================
class TestExifExtraction(unittest.TestCase):
    """Test EXIF metadata and GPS coordinate extraction."""

    def test_no_exif_image(self):
        """A plain PNG created via Image.new() has no EXIF data."""
        path = create_test_png(10, 10)
        result = extract_exif(path)
        self.assertFalse(result["has_exif"])
        self.assertEqual(result["exif"], {})
        self.assertIsNone(result["gps"])

    def test_gps_to_decimal_north(self):
        """N 40 deg 26 min 46 sec -> ~40.446111."""
        val = _gps_to_decimal((40.0, 26.0, 46.0), "N")
        self.assertAlmostEqual(val, 40.446111, places=4)

    def test_gps_to_decimal_south(self):
        """S ref should produce negative latitude."""
        val = _gps_to_decimal((40.0, 26.0, 46.0), "S")
        self.assertAlmostEqual(val, -40.446111, places=4)

    def test_gps_to_decimal_west(self):
        """W 79 deg 58 min 56 sec -> ~-79.982222."""
        val = _gps_to_decimal((79.0, 58.0, 56.0), "W")
        self.assertAlmostEqual(val, -79.982222, places=4)

    def test_gps_to_decimal_east(self):
        """E ref should remain positive."""
        val = _gps_to_decimal((79.0, 58.0, 56.0), "E")
        self.assertAlmostEqual(val, 79.982222, places=4)

    def test_gps_to_decimal_none(self):
        """None input returns None."""
        self.assertIsNone(_gps_to_decimal(None, "N"))

    def test_exif_labeled_tags(self):
        """EXIF tags should be labeled by name, not raw integer IDs."""
        # Create JPEG with basic EXIF via Pillow
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "exif_test.jpg")
        img = Image.new("RGB", (10, 10), (100, 100, 100))
        exif = img.getexif()
        # 0x010e = ImageDescription
        exif[0x010E] = "Test description"
        img.save(path, format="JPEG", exif=exif.tobytes())

        result = extract_exif(path)
        self.assertTrue(result["has_exif"])
        # The tag should appear with its name, not as "Tag_270"
        self.assertIn("ImageDescription", result["exif"])
        self.assertEqual(result["exif"]["ImageDescription"], "Test description")


# =========================================================================
# IMAG-02: Pixel color sampling
# =========================================================================
class TestPixelColorExtraction(unittest.TestCase):
    """Test pixel color extraction as hex codes."""

    def test_red_pixel(self):
        """Pure red image at (0,0) should return #ff0000."""
        path = create_test_png(10, 10, color=(255, 0, 0))
        result = get_pixel_colors(path, [(0, 0)])
        self.assertEqual(result["pixels"][0]["hex"], "#ff0000")

    def test_green_pixel(self):
        """Pure green image should return #00ff00."""
        path = create_test_png(10, 10, color=(0, 255, 0))
        result = get_pixel_colors(path, [(0, 0)])
        self.assertEqual(result["pixels"][0]["hex"], "#00ff00")

    def test_multiple_pixels(self):
        """Sampling multiple coordinates returns list of results."""
        path = create_test_png(10, 10, color=(0, 0, 255))
        result = get_pixel_colors(path, [(0, 0), (5, 5)])
        self.assertEqual(len(result["pixels"]), 2)
        self.assertEqual(result["pixels"][0]["hex"], "#0000ff")
        self.assertEqual(result["pixels"][1]["hex"], "#0000ff")

    def test_out_of_bounds(self):
        """Out-of-bounds coordinate returns error entry."""
        path = create_test_png(10, 10)
        result = get_pixel_colors(path, [(999, 999)])
        self.assertIn("error", result["pixels"][0])

    def test_rgb_values(self):
        """RGB list should match expected values."""
        path = create_test_png(10, 10, color=(255, 0, 0))
        result = get_pixel_colors(path, [(0, 0)])
        self.assertEqual(result["pixels"][0]["rgb"], [255, 0, 0])

    def test_image_size_in_result(self):
        """Result should include image dimensions."""
        path = create_test_png(20, 30)
        result = get_pixel_colors(path, [(0, 0)])
        self.assertEqual(result["image_size"], [20, 30])


# =========================================================================
# IMAG-08: Dimension digit extraction
# =========================================================================
class TestDimensionAnalysis(unittest.TestCase):
    """Test image dimension analysis for coordinate digit extraction."""

    def test_standard_dimensions(self):
        """1920x1080 image reports correct width and height."""
        path = create_test_png(1920, 1080)
        result = analyze_dimensions(path)
        self.assertEqual(result["width"], 1920)
        self.assertEqual(result["height"], 1080)

    def test_digit_extraction(self):
        """1920x1080 -> all_digits == [1,9,2,0,1,0,8,0]."""
        path = create_test_png(1920, 1080)
        result = analyze_dimensions(path)
        self.assertEqual(result["all_digits"], [1, 9, 2, 0, 1, 0, 8, 0])

    def test_small_image(self):
        """50x30 -> all_digits == [5,0,3,0]."""
        path = create_test_png(50, 30)
        result = analyze_dimensions(path)
        self.assertEqual(result["all_digits"], [5, 0, 3, 0])

    def test_digit_count(self):
        """digit_count matches length of all_digits."""
        path = create_test_png(1920, 1080)
        result = analyze_dimensions(path)
        self.assertEqual(result["digit_count"], len(result["all_digits"]))

    def test_width_height_digits_separate(self):
        """Width and height digits are separately available."""
        path = create_test_png(1920, 1080)
        result = analyze_dimensions(path)
        self.assertEqual(result["width_digits"], [1, 9, 2, 0])
        self.assertEqual(result["height_digits"], [1, 0, 8, 0])


# =========================================================================
# CLI integration tests
# =========================================================================
class TestCLIIntegration(unittest.TestCase):
    """Test CLI subcommand invocations produce valid JSON."""

    def _run_cli(self, args):
        """Run image_analyzer.py and return parsed JSON."""
        cmd = [sys.executable, SCRIPT_PATH] + args
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=30
        )
        self.assertEqual(
            result.returncode, 0,
            f"CLI failed with stderr: {result.stderr}",
        )
        return json.loads(result.stdout)

    def test_cli_exif_subcommand(self):
        """exif subcommand produces JSON output."""
        path = create_test_png(10, 10)
        data = self._run_cli(["exif", "--file", path])
        self.assertIn("has_exif", data)

    def test_cli_pixels_subcommand(self):
        """pixels subcommand with --coords produces JSON with pixels key."""
        path = create_test_png(10, 10, color=(255, 0, 0))
        data = self._run_cli(["pixels", "--file", path, "--coords", "0,0"])
        self.assertIn("pixels", data)
        self.assertEqual(data["pixels"][0]["hex"], "#ff0000")

    def test_cli_dimensions_subcommand(self):
        """dimensions subcommand produces JSON with width/height."""
        path = create_test_png(100, 200)
        data = self._run_cli(["dimensions", "--file", path])
        self.assertIn("width", data)
        self.assertEqual(data["width"], 100)
        self.assertEqual(data["height"], 200)


if __name__ == "__main__":
    unittest.main()
