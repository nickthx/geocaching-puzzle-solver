#!/usr/bin/env python3
"""Tests for html_extractor.py -- Geocaching page HTML parser.

Covers PIPE-01 (metadata extraction), PIPE-02 (ROT13 hint decryption),
PIPE-03 (hidden content detection), PIPE-04 (image URL extraction),
PIPE-05 (cipher clue detection), PIPE-07 (hidden link detection).
"""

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

from html_extractor import (
    GeocachePageParser,
    decrypt_hint,
    extract_images,
    detect_cipher_clues,
    detect_zero_width,
    extract_from_html,
    ELEMENT_MAP,
    CIPHER_KEYWORDS,
    ZERO_WIDTH_CHARS,
    HIDDEN_STYLE_PATTERNS,
)

SCRIPT = os.path.join(os.path.abspath(SCRIPTS_DIR), "html_extractor.py")

# ---------------------------------------------------------------------------
# Sample HTML fixtures
# ---------------------------------------------------------------------------

SAMPLE_PAGE_HTML = """\
<html>
<head><title>Caesar's Mystery Cache (GC12345)</title></head>
<body>
<span id="ctl00_ContentBody_CacheName">Caesar's Mystery Cache</span>
<span id="ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoCode">GC12345</span>
<div id="ctl00_ContentBody_uxLegendScale">
  <img src="/images/stars/stars3.gif" alt="3 out of 5" title="3 out of 5">
</div>
<div id="ctl00_ContentBody_Localize12">
  <img src="/images/stars/stars2.gif" alt="2 out of 5" title="2 out of 5">
</div>
<div id="ctl00_ContentBody_mcd1">
  A cache by <a href="/profile/?guid=abc-123">TestOwner</a>
</div>
<div id="ctl00_ContentBody_mcd2">
  Hidden : 01/15/2020<br>
  <small>Difficulty:</small>
</div>
<span id="ctl00_ContentBody_ShortDescription">
  <p>This is a short &#78;ote about the cache.</p>
</span>
<span id="ctl00_ContentBody_LongDescription">
  <p>Welcome to this puzzle cache!</p>
  <p>Solve the cipher to find the coordinates.</p>
  <img src="/images/puzzle.jpg" alt="puzzle image">
  <img src="https://example.com/clue.png" alt="clue">
  <p>Good luck &#78;avigating!</p>
</span>
<div id="ctl00_ContentBody_uxEncryptedHint">ybbx haqre gur ebpx</div>
<div id="ctl00_ContentBody_detailWidget">
  <img src="/images/attributes/dogs-yes.gif" alt="Dogs allowed">
</div>
<div id="ctl00_ContentBody_size">
  <span>Size: Regular</span>
</div>
<span id="ctl00_ContentBody_Location">In Ohio, United States</span>
<a id="ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoLinkControl"
   href="/map/?ll=40.44648,-79.98227">N 40 26.789 W 079 58.936</a>
</body>
</html>
"""

MINIMAL_PAGE_HTML = """\
<html>
<body>
<span id="ctl00_ContentBody_CacheName">Simple Cache</span>
<span id="ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoCode">GC99999</span>
</body>
</html>
"""

# ---------------------------------------------------------------------------
# Hidden content HTML fixture for PIPE-03 and PIPE-07 tests
# ---------------------------------------------------------------------------

HIDDEN_CONTENT_HTML = """\
<html>
<body>
<span id="ctl00_ContentBody_CacheName">Hidden Content Cache</span>
<span id="ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoCode">GC55555</span>
<!-- This is a secret clue -->
<!-- /container -->
<!--[if IE]><p>old browser</p><![endif]-->
<!-- end cache details -->
<span id="ctl00_ContentBody_ShortDescription">
  <p>Short desc here.</p>
</span>
<span id="ctl00_ContentBody_LongDescription">
  <p>Welcome to the puzzle!</p>
  <span style="color:white">hidden text here</span>
  <span style="color:#ffffff"> </span>
  <span style="color:#ffffff">hex hidden text</span>
  <a href="http://clue.example.com" style="display:none">secret link</a>
  <a href="http://normal.example.com">Normal Link</a>
  <a href="http://opacity.example.com" style="opacity:0">invisible opacity</a>
  <a href="http://tiny.example.com" style="font-size:0px">tiny link</a>
  <p>Hello\u200b\u200c\u200b\u200c\u200b\u200c\u200b\u200cWorld</p>
</span>
</body>
</html>
"""

NO_HIDDEN_CONTENT_HTML = """\
<html>
<body>
<span id="ctl00_ContentBody_CacheName">Clean Cache</span>
<span id="ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoCode">GC11111</span>
<span id="ctl00_ContentBody_LongDescription">
  <p>Just a normal description with no tricks.</p>
  <a href="http://visible.example.com">Visible Link</a>
</span>
</body>
</html>
"""


class TestMetadataExtraction(unittest.TestCase):
    """PIPE-01: Extract metadata from geocaching.com HTML."""

    def setUp(self):
        self.result = extract_from_html(SAMPLE_PAGE_HTML, base_url="https://www.geocaching.com")

    def test_cache_name(self):
        self.assertEqual(self.result["cache_name"], "Caesar's Mystery Cache")

    def test_gc_code(self):
        self.assertEqual(self.result["gc_code"], "GC12345")

    def test_difficulty_contains_3(self):
        self.assertIn("3", self.result["difficulty"])

    def test_terrain_contains_2(self):
        self.assertIn("2", self.result["terrain"])

    def test_placed_by_contains_owner(self):
        self.assertIn("TestOwner", self.result["placed_by"])

    def test_short_description(self):
        self.assertIn("short", self.result["short_description"].lower())

    def test_long_description(self):
        self.assertIn("puzzle cache", self.result["long_description"].lower())

    def test_location(self):
        self.assertEqual(self.result["location"], "In Ohio, United States")

    def test_coordinates(self):
        self.assertIn("40", self.result["coordinates"])

    def test_fields_found_is_list(self):
        self.assertIsInstance(self.result["fields_found"], list)

    def test_fields_found_contains_cache_name(self):
        self.assertIn("cache_name", self.result["fields_found"])

    def test_fields_found_contains_gc_code(self):
        self.assertIn("gc_code", self.result["fields_found"])

    def test_parser_version(self):
        self.assertEqual(self.result["parser_version"], "1.0")

    def test_html_entities_decoded(self):
        """HTML entities like &#78; are properly decoded in extracted text."""
        # &#78; is 'N' -- should appear as literal N in output
        short = self.result["short_description"]
        self.assertIn("Note", short)
        self.assertNotIn("&#78;", short)


class TestHintDecryption(unittest.TestCase):
    """PIPE-02: ROT13 hint decryption."""

    def test_decrypt_rot13_hint(self):
        result = decrypt_hint("ybbx haqre gur ebpx")
        self.assertEqual(result, "look under the rock")

    def test_decrypt_empty_hint(self):
        result = decrypt_hint("")
        self.assertIsNone(result)

    def test_decrypt_whitespace_only(self):
        result = decrypt_hint("   ")
        self.assertIsNone(result)

    def test_decrypted_hint_in_full_extract(self):
        result = extract_from_html(SAMPLE_PAGE_HTML)
        self.assertEqual(result["decrypted_hint"], "look under the rock")

    def test_decrypt_preserves_non_alpha(self):
        result = decrypt_hint("ybbx va gur gerr (2 zrgref hc)")
        self.assertEqual(result, "look in the tree (2 meters up)")


class TestImageUrlExtraction(unittest.TestCase):
    """PIPE-04: Extract image URLs from description elements."""

    def test_images_collected_from_description(self):
        result = extract_from_html(SAMPLE_PAGE_HTML, base_url="https://www.geocaching.com")
        self.assertIsInstance(result["images"], list)
        self.assertTrue(len(result["images"]) > 0)

    def test_relative_urls_resolved(self):
        result = extract_from_html(SAMPLE_PAGE_HTML, base_url="https://www.geocaching.com")
        # /images/puzzle.jpg should be resolved to absolute URL
        found_puzzle = any("puzzle.jpg" in url for url in result["images"])
        self.assertTrue(found_puzzle, "Expected puzzle.jpg in images list")

    def test_absolute_urls_preserved(self):
        result = extract_from_html(SAMPLE_PAGE_HTML, base_url="https://www.geocaching.com")
        found_clue = any("example.com/clue.png" in url for url in result["images"])
        self.assertTrue(found_clue, "Expected clue.png in images list")

    def test_images_deduplicated(self):
        html = """
        <span id="ctl00_ContentBody_LongDescription">
          <img src="/images/same.png">
          <img src="/images/same.png">
        </span>
        """
        result = extract_from_html(html, base_url="https://www.geocaching.com")
        same_count = sum(1 for url in result["images"] if "same.png" in url)
        self.assertEqual(same_count, 1, "Duplicate images should be deduplicated")

    def test_tracking_pixels_filtered(self):
        html = """
        <span id="ctl00_ContentBody_LongDescription">
          <img src="https://img.geocaching.com/stats/img.gif">
          <img src="/images/real_puzzle.png">
        </span>
        """
        result = extract_from_html(html, base_url="https://www.geocaching.com")
        stats_count = sum(1 for url in result["images"] if "stats" in url)
        self.assertEqual(stats_count, 0, "Tracking pixels should be filtered out")


class TestCipherClueDetection(unittest.TestCase):
    """PIPE-05: Analyze title and GC code for cipher clues."""

    def test_caesar_in_title(self):
        clues = detect_cipher_clues("Caesar's Mystery Cache", "GC12345")
        cipher_names = [c["cipher"] for c in clues]
        self.assertIn("caesar", cipher_names)

    def test_no_clues_in_normal_title(self):
        clues = detect_cipher_clues("Just a Normal Cache", "GC99999")
        self.assertEqual(len(clues), 0)

    def test_rot13_in_title(self):
        clues = detect_cipher_clues("ROT13 Fun GC01ABC", "GC01ABC")
        cipher_names = [c["cipher"] for c in clues]
        self.assertIn("caesar", cipher_names)  # rot13 maps to caesar cipher

    def test_morse_in_title(self):
        clues = detect_cipher_clues("Dots and Dashes Mystery", "GC55555")
        cipher_names = [c["cipher"] for c in clues]
        self.assertIn("morse", cipher_names)

    def test_vigenere_in_title(self):
        clues = detect_cipher_clues("A Vigenere Puzzle", "GC77777")
        cipher_names = [c["cipher"] for c in clues]
        self.assertIn("vigenere", cipher_names)

    def test_anagram_indicator(self):
        clues = detect_cipher_clues("Scrambled Coordinates", "GC88888")
        cipher_names = [c["cipher"] for c in clues]
        self.assertIn("anagram", cipher_names)

    def test_clues_in_full_extract(self):
        result = extract_from_html(SAMPLE_PAGE_HTML)
        self.assertIsInstance(result["cipher_clues"], list)
        cipher_names = [c["cipher"] for c in result["cipher_clues"]]
        self.assertIn("caesar", cipher_names)

    def test_clue_has_keyword_field(self):
        clues = detect_cipher_clues("Caesar's Mystery Cache", "GC12345")
        caesar_clue = [c for c in clues if c["cipher"] == "caesar"][0]
        self.assertIn("keyword", caesar_clue)

    def test_clue_has_source_field(self):
        clues = detect_cipher_clues("Caesar's Mystery Cache", "GC12345")
        caesar_clue = [c for c in clues if c["cipher"] == "caesar"][0]
        self.assertIn("source", caesar_clue)


class TestInputModes(unittest.TestCase):
    """PIPE-06 (partial): --file and --text input modes at script level."""

    def test_file_mode_via_subprocess(self):
        """extract --file with saved HTML file produces JSON output."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".html", delete=False, encoding="utf-8"
        ) as f:
            f.write(SAMPLE_PAGE_HTML)
            tmp_path = f.name

        try:
            proc = subprocess.run(
                [sys.executable, SCRIPT, "extract", "--file", tmp_path],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
            data = json.loads(proc.stdout)
            self.assertEqual(data["cache_name"], "Caesar's Mystery Cache")
            self.assertEqual(data["source_mode"], "file")
        finally:
            os.unlink(tmp_path)

    def test_text_mode_via_subprocess(self):
        """extract --text with inline HTML produces identical structured output."""
        proc = subprocess.run(
            [sys.executable, SCRIPT, "extract", "--text", MINIMAL_PAGE_HTML],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
        data = json.loads(proc.stdout)
        self.assertEqual(data["cache_name"], "Simple Cache")
        self.assertEqual(data["source_mode"], "text")

    def test_no_input_exits_with_error(self):
        """extract with neither --file nor --text exits with error."""
        proc = subprocess.run(
            [sys.executable, SCRIPT, "extract"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertNotEqual(proc.returncode, 0)


class TestGracefulDegradation(unittest.TestCase):
    """Missing element IDs produce None values, not exceptions."""

    def test_minimal_page_missing_fields(self):
        result = extract_from_html(MINIMAL_PAGE_HTML)
        self.assertEqual(result["cache_name"], "Simple Cache")
        self.assertEqual(result["gc_code"], "GC99999")
        # These fields should be None since they're not in the HTML
        self.assertIsNone(result.get("difficulty"))
        self.assertIsNone(result.get("terrain"))
        self.assertIsNone(result.get("placed_by"))

    def test_empty_html(self):
        result = extract_from_html("")
        self.assertIsInstance(result, dict)
        self.assertIsNone(result.get("cache_name"))
        self.assertEqual(result["images"], [])
        self.assertEqual(result["cipher_clues"], [])

    def test_fields_found_reflects_actual_content(self):
        result = extract_from_html(MINIMAL_PAGE_HTML)
        self.assertIn("cache_name", result["fields_found"])
        self.assertIn("gc_code", result["fields_found"])
        self.assertNotIn("difficulty", result["fields_found"])
        self.assertNotIn("terrain", result["fields_found"])


class TestHiddenContentDetection(unittest.TestCase):
    """PIPE-03: Detect hidden content in HTML source."""

    def setUp(self):
        self.result = extract_from_html(HIDDEN_CONTENT_HTML)

    def test_hidden_content_key_exists(self):
        """extract_from_html output includes 'hidden_content' key as a list."""
        self.assertIn("hidden_content", self.result)
        self.assertIsInstance(self.result["hidden_content"], list)

    def test_html_comment_extracted(self):
        """Non-boilerplate HTML comment is captured as hidden_content."""
        comments = [
            h for h in self.result["hidden_content"]
            if h["type"] == "html_comment"
        ]
        contents = [c["content"] for c in comments]
        self.assertIn("This is a secret clue", contents)

    def test_boilerplate_comment_ignored(self):
        """Boilerplate comments (/, [if, end) are NOT in hidden_content."""
        comments = [
            h for h in self.result["hidden_content"]
            if h["type"] == "html_comment"
        ]
        contents = [c["content"] for c in comments]
        for boilerplate in ["/container", "end cache details"]:
            self.assertNotIn(boilerplate, contents)

    def test_white_text_detected(self):
        """White text (color:white) is detected as hidden_content."""
        white = [
            h for h in self.result["hidden_content"]
            if h["type"] == "white_text"
        ]
        contents = [w["content"] for w in white]
        self.assertIn("hidden text here", contents)

    def test_empty_white_element_ignored(self):
        """Whitespace-only white-styled elements are NOT in hidden_content."""
        white = [
            h for h in self.result["hidden_content"]
            if h["type"] == "white_text"
        ]
        for entry in white:
            self.assertTrue(
                entry["content"].strip(),
                "Empty white text should not be in hidden_content",
            )

    def test_white_text_hex_color(self):
        """White text via color:#ffffff is also detected."""
        white = [
            h for h in self.result["hidden_content"]
            if h["type"] == "white_text"
        ]
        contents = [w["content"] for w in white]
        self.assertIn("hex hidden text", contents)

    def test_zero_width_detected(self):
        """Zero-width characters in description produce hidden_content entry."""
        zw = [
            h for h in self.result["hidden_content"]
            if h["type"] == "zero_width_chars"
        ]
        self.assertTrue(len(zw) > 0, "Expected zero_width_chars entry")

    def test_zero_width_count(self):
        """Zero-width analysis reports correct count."""
        zw = [
            h for h in self.result["hidden_content"]
            if h["type"] == "zero_width_chars"
        ]
        self.assertTrue(len(zw) > 0)
        analysis = zw[0]["analysis"]
        self.assertTrue(analysis["found"])
        self.assertEqual(analysis["count"], 8)

    def test_zero_width_binary_decode(self):
        """Zero-width ZWSP/ZWNJ pattern attempts binary decode."""
        # The pattern \u200b\u200c\u200b\u200c\u200b\u200c\u200b\u200c
        # = 0,1,0,1,0,1,0,1 = 0b01010101 = 85 = 'U'
        zw = [
            h for h in self.result["hidden_content"]
            if h["type"] == "zero_width_chars"
        ]
        self.assertTrue(len(zw) > 0)
        analysis = zw[0]["analysis"]
        self.assertIn("binary_decode_attempt", analysis)
        # Should decode to 'U' (0b01010101 = 85)
        if analysis["binary_decode_attempt"] is not None:
            self.assertIn("U", analysis["binary_decode_attempt"])

    def test_no_hidden_content_returns_empty_list(self):
        """Page with no hidden content returns empty hidden_content list."""
        result = extract_from_html(NO_HIDDEN_CONTENT_HTML)
        self.assertIn("hidden_content", result)
        self.assertEqual(result["hidden_content"], [])

    def test_zero_width_detect_function_no_findings(self):
        """detect_zero_width on clean text returns found=False."""
        result = detect_zero_width("Hello World, no special chars")
        self.assertFalse(result["found"])
        self.assertEqual(result["count"], 0)

    def test_zero_width_detect_function_positions(self):
        """detect_zero_width returns position info for each char."""
        text = "AB\u200bCD"
        result = detect_zero_width(text)
        self.assertTrue(result["found"])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["positions"][0]["position"], 2)
        self.assertIn("U+200B", result["positions"][0]["char"])

    def test_zero_width_single_zwj_in_emoji_ignored(self):
        """A single ZWJ in emoji context is not flagged as hidden.

        Per Pitfall 6: single ZWJ in emoji sequences is normal.
        We test that a lone ZWJ surrounded by emoji does not produce
        a zero_width_chars entry in extract_from_html output.
        """
        # Family emoji uses ZWJ: person + ZWJ + person
        emoji_html = (
            '<span id="ctl00_ContentBody_LongDescription">'
            '<p>\U0001f468\u200d\U0001f469</p>'
            '</span>'
        )
        result = extract_from_html(emoji_html)
        zw = [
            h for h in result["hidden_content"]
            if h["type"] == "zero_width_chars"
        ]
        # A single ZWJ in emoji context should not be flagged
        self.assertEqual(len(zw), 0)


class TestHiddenLinkDetection(unittest.TestCase):
    """PIPE-07: Detect hidden hyperlinks."""

    def setUp(self):
        self.result = extract_from_html(HIDDEN_CONTENT_HTML)

    def test_display_none_link_detected(self):
        """display:none link is detected as hidden_link."""
        links = [
            h for h in self.result["hidden_content"]
            if h["type"] == "hidden_link"
        ]
        hrefs = [l["href"] for l in links]
        self.assertIn("http://clue.example.com", hrefs)

    def test_opacity_zero_link_detected(self):
        """opacity:0 link is detected as hidden_link."""
        links = [
            h for h in self.result["hidden_content"]
            if h["type"] == "hidden_link"
        ]
        hrefs = [l["href"] for l in links]
        self.assertIn("http://opacity.example.com", hrefs)

    def test_font_size_zero_link_detected(self):
        """font-size:0 link is detected as hidden_link."""
        links = [
            h for h in self.result["hidden_content"]
            if h["type"] == "hidden_link"
        ]
        hrefs = [l["href"] for l in links]
        self.assertIn("http://tiny.example.com", hrefs)

    def test_normal_link_not_flagged(self):
        """Normal visible links are NOT flagged as hidden."""
        links = [
            h for h in self.result["hidden_content"]
            if h["type"] == "hidden_link"
        ]
        hrefs = [l["href"] for l in links]
        self.assertNotIn("http://normal.example.com", hrefs)

    def test_hidden_link_includes_href(self):
        """Hidden link entries have 'href' key with URL."""
        links = [
            h for h in self.result["hidden_content"]
            if h["type"] == "hidden_link"
        ]
        self.assertTrue(len(links) > 0)
        for link in links:
            self.assertIn("href", link)
            self.assertTrue(link["href"].startswith("http"))


if __name__ == "__main__":
    unittest.main()
