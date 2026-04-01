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
    detect_appended_data,
    diff_images,
    enhance_image,
    extract_exif,
    extract_lsb,
    get_pixel_colors,
    separate_channels,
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


# ---------------------------------------------------------------------------
# Helpers: specialised test image constructors
# ---------------------------------------------------------------------------
def create_png_with_lsb_text(text, width=100, height=100):
    """Create a PNG with text hidden in LSB of R channel."""
    tmp_dir = tempfile.mkdtemp()
    path = os.path.join(tmp_dir, "lsb_hidden.png")
    img = Image.new("RGB", (width, height), (128, 128, 128))
    px = img.load()

    # Encode text as bits
    bits = []
    for ch in text:
        val = ord(ch)
        for i in range(7, -1, -1):
            bits.append((val >> i) & 1)

    # Set LSB of R channel for each pixel
    bit_idx = 0
    for y in range(height):
        for x in range(width):
            if bit_idx < len(bits):
                r, g, b = px[x, y]
                r = (r & 0xFE) | bits[bit_idx]
                bit_idx += 1
                if bit_idx < len(bits):
                    g = (g & 0xFE) | bits[bit_idx]
                    bit_idx += 1
                if bit_idx < len(bits):
                    b = (b & 0xFE) | bits[bit_idx]
                    bit_idx += 1
                px[x, y] = (r, g, b)
            else:
                break
        if bit_idx >= len(bits):
            break

    img.save(path, format="PNG")
    return path


def create_jpeg_with_appended_data(appended_bytes):
    """Create a JPEG and append extra bytes after the EOF marker."""
    tmp_dir = tempfile.mkdtemp()
    path = os.path.join(tmp_dir, "appended.jpg")
    buf = io.BytesIO()
    img = Image.new("RGB", (10, 10), (100, 100, 100))
    img.save(buf, format="JPEG")
    raw = buf.getvalue() + appended_bytes
    with open(path, "wb") as f:
        f.write(raw)
    return path


def create_png_with_appended_data(appended_bytes):
    """Create a PNG and append extra bytes after the IEND chunk."""
    tmp_dir = tempfile.mkdtemp()
    path = os.path.join(tmp_dir, "appended.png")
    buf = io.BytesIO()
    img = Image.new("RGB", (10, 10), (100, 100, 100))
    img.save(buf, format="PNG")
    raw = buf.getvalue() + appended_bytes
    with open(path, "wb") as f:
        f.write(raw)
    return path


def create_test_bmp(width=10, height=10, color=(128, 128, 128)):
    """Create a BMP image and return its path."""
    tmp_dir = tempfile.mkdtemp()
    path = os.path.join(tmp_dir, "test.bmp")
    img = Image.new("RGB", (width, height), color)
    img.save(path, format="BMP")
    return path


# =========================================================================
# IMAG-03: Channel separation
# =========================================================================
class TestChannelSeparation(unittest.TestCase):
    """Test RGB channel separation."""

    def test_rgb_channels_saved(self):
        """Red image R channel is all white, G and B are all black."""
        tmp = tempfile.mkdtemp()
        path = create_test_png(10, 10, color=(255, 0, 0), tmp_dir=tmp)
        result = separate_channels(path, output_dir=tmp)

        # R channel should be all 255 (white in grayscale)
        r_img = Image.open(result["channels_saved"]["R"])
        self.assertEqual(r_img.getpixel((0, 0)), 255)

        # G and B channels should be all 0 (black)
        g_img = Image.open(result["channels_saved"]["G"])
        self.assertEqual(g_img.getpixel((0, 0)), 0)
        b_img = Image.open(result["channels_saved"]["B"])
        self.assertEqual(b_img.getpixel((0, 0)), 0)

    def test_returns_paths(self):
        """Result contains channels_saved with R, G, B keys."""
        tmp = tempfile.mkdtemp()
        path = create_test_png(10, 10, tmp_dir=tmp)
        result = separate_channels(path, output_dir=tmp)
        self.assertIn("R", result["channels_saved"])
        self.assertIn("G", result["channels_saved"])
        self.assertIn("B", result["channels_saved"])
        for ch_path in result["channels_saved"].values():
            self.assertTrue(os.path.exists(ch_path))

    def test_grayscale_input(self):
        """Grayscale image is auto-converted to RGB before splitting."""
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "gray.png")
        img = Image.new("L", (10, 10), 128)
        img.save(path, format="PNG")
        result = separate_channels(path, output_dir=tmp)
        self.assertIn("channels_saved", result)
        self.assertEqual(result["original_mode"], "L")


# =========================================================================
# IMAG-04: Enhancement
# =========================================================================
class TestEnhancement(unittest.TestCase):
    """Test brightness/contrast enhancement."""

    def test_brightness_increase(self):
        """Brightness-enhanced dark image has higher mean pixel value."""
        tmp = tempfile.mkdtemp()
        path = create_test_png(10, 10, color=(50, 50, 50), tmp_dir=tmp)
        result = enhance_image(path, output_dir=tmp, brightness_factor=3.0)

        bright_img = Image.open(result["enhanced_images"]["brightness"])
        bright_mean = sum(bright_img.convert("L").get_flattened_data()) / (10 * 10)

        orig = Image.open(path)
        orig_mean = sum(orig.convert("L").get_flattened_data()) / (10 * 10)
        self.assertGreater(bright_mean, orig_mean)

    def test_contrast_increase(self):
        """Contrast-enhanced file is saved."""
        tmp = tempfile.mkdtemp()
        path = create_test_png(10, 10, color=(50, 50, 50), tmp_dir=tmp)
        result = enhance_image(path, output_dir=tmp)
        self.assertTrue(
            os.path.exists(result["enhanced_images"]["contrast"])
        )

    def test_all_variants_saved(self):
        """All 5 enhancement variants are produced."""
        tmp = tempfile.mkdtemp()
        path = create_test_png(10, 10, color=(50, 50, 50), tmp_dir=tmp)
        result = enhance_image(path, output_dir=tmp)
        expected_keys = {
            "brightness", "contrast", "autocontrast", "equalized", "inverted",
        }
        self.assertEqual(set(result["enhanced_images"].keys()), expected_keys)
        for p in result["enhanced_images"].values():
            self.assertTrue(os.path.exists(p), f"Missing: {p}")

    def test_custom_factors(self):
        """Custom brightness/contrast factors are reflected in output."""
        tmp = tempfile.mkdtemp()
        path = create_test_png(10, 10, color=(50, 50, 50), tmp_dir=tmp)
        result = enhance_image(
            path, output_dir=tmp, brightness_factor=2.0, contrast_factor=4.0
        )
        self.assertEqual(result["factors"]["brightness"], 2.0)
        self.assertEqual(result["factors"]["contrast"], 4.0)


# =========================================================================
# IMAG-05: LSB extraction
# =========================================================================
class TestLSBExtraction(unittest.TestCase):
    """Test LSB steganography extraction."""

    def test_lsb_on_png_returns_data(self):
        """Extracting LSB from PNG returns bytes_extracted > 0."""
        path = create_test_png(10, 10)
        result = extract_lsb(path)
        self.assertGreater(result["bytes_extracted"], 0)

    def test_lsb_on_jpeg_rejected(self):
        """JPEG is rejected with an error message."""
        path = create_test_jpeg()
        result = extract_lsb(path)
        self.assertIn("error", result)
        self.assertIn("skipped", result["error"].lower())

    def test_lsb_with_hidden_text(self):
        """LSB extraction finds text hidden in pixel LSBs."""
        # Use a long enough string to dominate the extraction window
        hidden = "HELLO WORLD THIS IS HIDDEN TEXT " * 5
        path = create_png_with_lsb_text(hidden, width=200, height=200)
        result = extract_lsb(path, num_bytes=120)
        self.assertTrue(result["likely_contains_data"])
        self.assertIsNotNone(result.get("extracted_text"))
        self.assertTrue(result["extracted_text"].startswith("HELLO"))

    def test_lsb_printable_ratio(self):
        """printable_ratio is a float between 0 and 1."""
        path = create_test_png(10, 10)
        result = extract_lsb(path)
        self.assertIsInstance(result["printable_ratio"], float)
        self.assertGreaterEqual(result["printable_ratio"], 0)
        self.assertLessEqual(result["printable_ratio"], 1)

    def test_lsb_bmp_accepted(self):
        """BMP (lossless) is accepted for LSB extraction."""
        path = create_test_bmp()
        result = extract_lsb(path)
        self.assertNotIn("error", result)
        self.assertIn("bytes_extracted", result)


# =========================================================================
# IMAG-06: EOF appended data detection
# =========================================================================
class TestEofAppendedData(unittest.TestCase):
    """Test detection of data appended after image EOF markers."""

    def test_clean_jpeg_no_appended(self):
        """Normal JPEG has no appended data."""
        path = create_test_jpeg()
        result = detect_appended_data(path)
        self.assertIsNone(result["appended_data"])

    def test_jpeg_with_text_appended(self):
        """Text after FFD9 is detected as appended text."""
        path = create_jpeg_with_appended_data(b"SECRET COORDINATES")
        result = detect_appended_data(path)
        self.assertIsNotNone(result["appended_data"])
        self.assertGreater(result["appended_bytes"], 0)
        self.assertEqual(result["appended_data"]["type"], "text")
        self.assertIn("SECRET", result["appended_data"]["content"])

    def test_png_with_data_appended(self):
        """Data after IEND+CRC is detected."""
        path = create_png_with_appended_data(b"HIDDEN DATA")
        result = detect_appended_data(path)
        self.assertIsNotNone(result["appended_data"])
        self.assertGreater(result["appended_bytes"], 0)

    def test_jpeg_with_zip_appended(self):
        """Zip signature after FFD9 is identified as zip_archive."""
        path = create_jpeg_with_appended_data(b"PK\x03\x04extra zip data")
        result = detect_appended_data(path)
        self.assertIsNotNone(result["appended_data"])
        self.assertEqual(result["appended_data"]["type"], "zip_archive")


# =========================================================================
# IMAG-07: Image diff
# =========================================================================
class TestImageDiff(unittest.TestCase):
    """Test image comparison via diff."""

    def test_identical_images(self):
        """Diffing an image with itself yields zero differences."""
        path = create_test_png(10, 10, color=(100, 100, 100))
        tmp = tempfile.mkdtemp()
        out = os.path.join(tmp, "diff.png")
        result = diff_images(path, path, output_path=out)
        self.assertTrue(result["identical"])
        self.assertEqual(result["non_zero_pixels"], 0)

    def test_different_images(self):
        """Diffing red and blue images yields non-zero differences."""
        red = create_test_png(10, 10, color=(255, 0, 0))
        blue = create_test_png(10, 10, color=(0, 0, 255))
        tmp = tempfile.mkdtemp()
        out = os.path.join(tmp, "diff.png")
        result = diff_images(red, blue, output_path=out)
        self.assertFalse(result["identical"])
        self.assertGreater(result["non_zero_pixels"], 0)

    def test_diff_image_saved(self):
        """Diff output image file exists on disk."""
        red = create_test_png(10, 10, color=(255, 0, 0))
        blue = create_test_png(10, 10, color=(0, 0, 255))
        tmp = tempfile.mkdtemp()
        out = os.path.join(tmp, "diff.png")
        result = diff_images(red, blue, output_path=out)
        self.assertTrue(os.path.exists(result["diff_image"]))

    def test_size_mismatch_error(self):
        """Diffing images of different sizes returns an error."""
        small = create_test_png(10, 10)
        large = create_test_png(20, 20)
        result = diff_images(small, large)
        self.assertIn("error", result)
        self.assertIn("Size mismatch", result["error"])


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
