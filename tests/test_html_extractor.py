#!/usr/bin/env python3
"""Tests for html_extractor.py -- hidden-content detection.

Covers the surviving subcommand (`hidden`): non-boilerplate HTML comments,
white-on-white text, hidden anchors (display:none / opacity:0 / font-size:0),
and zero-width Unicode steganography (with binary decode). Title / owner /
hint / image-URL parsing was removed -- the LLM reads those from the
rendered web_fetch / Firecrawl markdown.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPTS_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "skills",
    "geocaching-puzzle-solver",
    "scripts",
)
sys.path.insert(0, os.path.abspath(SCRIPTS_DIR))

from html_extractor import (
    HiddenContentParser,
    detect_hidden,
    detect_zero_width,
    ZERO_WIDTH_CHARS,
    HIDDEN_STYLE_PATTERNS,
)

SCRIPT = os.path.join(os.path.abspath(SCRIPTS_DIR), "html_extractor.py")


HIDDEN_CONTENT_HTML = """\
<html>
<body>
<!-- This is a secret clue -->
<!-- /container -->
<!--[if IE]><p>old browser</p><![endif]-->
<!-- end cache details -->
<p>Welcome to the puzzle!</p>
<span style="color:white">hidden text here</span>
<span style="color:#ffffff"> </span>
<span style="color:#ffffff">hex hidden text</span>
<a href="http://clue.example.com" style="display:none">secret link</a>
<a href="http://normal.example.com">Normal Link</a>
<a href="http://opacity.example.com" style="opacity:0">invisible opacity</a>
<a href="http://tiny.example.com" style="font-size:0px">tiny link</a>
<p>Hello​‌​‌​‌​‌World</p>
</body>
</html>
"""

NO_HIDDEN_CONTENT_HTML = """\
<html>
<body>
<p>Just a normal description with no tricks.</p>
<a href="http://visible.example.com">Visible Link</a>
</body>
</html>
"""


class TestHiddenContentDetection(unittest.TestCase):
    """Detect hidden content in HTML source."""

    def setUp(self):
        self.result = detect_hidden(HIDDEN_CONTENT_HTML)

    def test_hidden_content_key_exists(self):
        """detect_hidden output includes 'hidden_content' key as a list."""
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
        zw = [
            h for h in self.result["hidden_content"]
            if h["type"] == "zero_width_chars"
        ]
        self.assertTrue(len(zw) > 0)
        analysis = zw[0]["analysis"]
        self.assertIn("binary_decode_attempt", analysis)
        if analysis["binary_decode_attempt"] is not None:
            self.assertIn("U", analysis["binary_decode_attempt"])

    def test_no_hidden_content_returns_empty_list(self):
        """Page with no hidden content returns empty hidden_content list."""
        result = detect_hidden(NO_HIDDEN_CONTENT_HTML)
        self.assertIn("hidden_content", result)
        self.assertEqual(result["hidden_content"], [])

    def test_zero_width_detect_function_no_findings(self):
        """detect_zero_width on clean text returns found=False."""
        result = detect_zero_width("Hello World, no special chars")
        self.assertFalse(result["found"])
        self.assertEqual(result["count"], 0)

    def test_zero_width_detect_function_positions(self):
        """detect_zero_width returns position info for each char."""
        text = "AB​CD"
        result = detect_zero_width(text)
        self.assertTrue(result["found"])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["positions"][0]["position"], 2)
        self.assertIn("U+200B", result["positions"][0]["char"])

    def test_zero_width_single_zwj_in_emoji_ignored(self):
        """A single ZWJ in emoji context is not flagged as hidden."""
        emoji_html = "<p>\U0001f468‍\U0001f469</p>"
        result = detect_hidden(emoji_html)
        zw = [
            h for h in result["hidden_content"]
            if h["type"] == "zero_width_chars"
        ]
        self.assertEqual(len(zw), 0)


class TestHiddenLinkDetection(unittest.TestCase):
    """Detect hidden hyperlinks via display:none / opacity:0 / font-size:0."""

    def setUp(self):
        self.result = detect_hidden(HIDDEN_CONTENT_HTML)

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


class TestInputModes(unittest.TestCase):
    """--file and --text input modes at script level."""

    def test_file_mode_via_subprocess(self):
        """hidden --file with saved HTML file produces JSON output."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".html", delete=False, encoding="utf-8"
        ) as f:
            f.write(HIDDEN_CONTENT_HTML)
            tmp_path = f.name

        try:
            proc = subprocess.run(
                [sys.executable, SCRIPT, "hidden", "--file", tmp_path],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
            data = json.loads(proc.stdout)
            self.assertEqual(data["source_mode"], "file")
            self.assertIsInstance(data["hidden_content"], list)
            self.assertTrue(len(data["hidden_content"]) > 0)
        finally:
            os.unlink(tmp_path)

    def test_text_mode_via_subprocess(self):
        """hidden --text with inline HTML produces JSON output."""
        proc = subprocess.run(
            [sys.executable, SCRIPT, "hidden", "--text", HIDDEN_CONTENT_HTML],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
        data = json.loads(proc.stdout)
        self.assertEqual(data["source_mode"], "text")
        self.assertIsInstance(data["hidden_content"], list)

    def test_no_input_exits_with_error(self):
        """hidden with neither --file nor --text exits with error."""
        proc = subprocess.run(
            [sys.executable, SCRIPT, "hidden"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertNotEqual(proc.returncode, 0)


class TestModuleConstants(unittest.TestCase):
    """Module-level constants required by the parser."""

    def test_zero_width_chars_dict(self):
        """ZERO_WIDTH_CHARS includes ZWSP, ZWNJ, ZWJ at minimum."""
        self.assertIn("​", ZERO_WIDTH_CHARS)
        self.assertIn("‌", ZERO_WIDTH_CHARS)
        self.assertIn("‍", ZERO_WIDTH_CHARS)

    def test_hidden_style_patterns_list(self):
        """HIDDEN_STYLE_PATTERNS includes the core CSS hiders."""
        for pattern in ["display:none", "visibility:hidden", "opacity:0"]:
            self.assertIn(pattern, HIDDEN_STYLE_PATTERNS)


if __name__ == "__main__":
    unittest.main()
