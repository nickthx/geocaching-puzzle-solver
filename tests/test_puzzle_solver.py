"""Tests for puzzle_solver.py -- intelligence layer orchestrator."""

from __future__ import annotations

import json
import unittest
from unittest.mock import Mock, patch, call
import sys
from pathlib import Path

# Add scripts dir to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "geocaching-puzzle-solver" / "scripts"))

import puzzle_solver


class TestDecoderRegistry(unittest.TestCase):
    """Test DECODER_REGISTRY contains all required decoders."""

    def test_registry_contains_16_decoders(self):
        """Test 1: DECODER_REGISTRY contains entries for all 16 cipher/encoding types."""
        decoder_names = {entry["name"] for entry in puzzle_solver.DECODER_REGISTRY}
        expected = {
            "caesar", "a1z26", "atbash", "vigenere", "morse", "frequency",
            "pigpen", "bacon", "railfence", "playfair", "braille",
            "base64", "binary", "hex", "roman", "t9"
        }
        self.assertEqual(decoder_names, expected)


class TestExtractCandidateKeys(unittest.TestCase):
    """Test key extraction from page metadata."""

    def test_basic_key_extraction(self):
        """Test 2: extract_candidate_keys returns filtered lowercase keys."""
        keys = puzzle_solver.extract_candidate_keys(
            title="The Caesar Challenge",
            gc_code="GC12345",
            owner="CryptoKing"
        )
        # Should skip "the" (common word), include others lowercased
        expected = {"caesar", "challenge", "cryptoking", "gc12345"}
        self.assertEqual(set(keys), expected)

    def test_filters_common_words(self):
        """Test that common words like 'the', 'and', 'of' are filtered."""
        keys = puzzle_solver.extract_candidate_keys(
            title="The quick and the fast"
        )
        self.assertNotIn("the", keys)
        self.assertNotIn("and", keys)

    def test_filters_long_keys(self):
        """Test that keys > MAX_KEY_LENGTH are filtered."""
        keys = puzzle_solver.extract_candidate_keys(
            title="short averylongkeywordthatexceedsfifteencharacters"
        )
        self.assertIn("short", keys)
        self.assertNotIn("averylongkeywordthatexceedsfifteencharacters", keys)

    def test_filters_short_keys(self):
        """Test that keys with length < 2 are filtered."""
        keys = puzzle_solver.extract_candidate_keys(
            title="a bb ccc"
        )
        self.assertNotIn("a", keys)
        self.assertIn("bb", keys)
        self.assertIn("ccc", keys)


class TestScoreResult(unittest.TestCase):
    """Test result scoring logic."""

    def test_valid_coordinates_high_score(self):
        """Test 3: score_result with valid coordinates found scores > 50."""
        coords = [{"lat": {"decimal": "40.5"}, "lon": {"decimal": "-74.5"}}]
        score = puzzle_solver.score_result(
            decoded_text="N 40 30.000 W 074 30.000",
            coordinates_found=coords
        )
        self.assertGreater(score, 50)

    def test_english_like_text_scores_chi_component(self):
        """Test 4: score_result with English-like decoded text (low chi-squared) scores > 30."""
        # Simulate good English text with no coordinates
        # Use natural English text with typical letter distribution
        score = puzzle_solver.score_result(
            decoded_text="the answer is hidden in the description of the cache and you need to find the letters that spell the final coordinates for this location",
            coordinates_found=[]
        )
        # Chi-squared component (30 points) + baseline key confidence (5 points) = 35
        self.assertGreater(score, 30)

    def test_no_coords_high_chi_low_score(self):
        """Test 5: score_result with no coordinates and high chi-squared scores < 10."""
        score = puzzle_solver.score_result(
            decoded_text="XYZQJK",  # Random letters, no coordinates
            coordinates_found=[]
        )
        self.assertLess(score, 10)

    def test_proximity_bonus(self):
        """Test proximity bonus if coordinates within 2 miles."""
        coords = [{
            "lat": {"decimal": "40.5"},
            "lon": {"decimal": "-74.5"},
            "proximity_status": "within_range"
        }]
        score_with_prox = puzzle_solver.score_result(
            decoded_text="N 40 30.000 W 074 30.000",
            coordinates_found=coords,
            posted_coords="N 40 30.000 W 074 30.000"
        )
        score_without_prox = puzzle_solver.score_result(
            decoded_text="N 40 30.000 W 074 30.000",
            coordinates_found=[{"lat": {"decimal": "40.5"}, "lon": {"decimal": "-74.5"}}]
        )
        self.assertGreaterEqual(score_with_prox, score_without_prox)


class TestBuildHypothesisList(unittest.TestCase):
    """Test hypothesis sorting and ranking."""

    def test_sorts_by_score_descending(self):
        """Test 6: build_hypothesis_list sorts by score descending and assigns rank."""
        results = [
            {"score": 30, "human_readable_summary": "low"},
            {"score": 80, "human_readable_summary": "high"},
            {"score": 50, "human_readable_summary": "medium"},
        ]
        hypotheses = puzzle_solver.build_hypothesis_list(results)
        self.assertEqual(hypotheses[0]["rank"], 1)
        self.assertEqual(hypotheses[0]["score"], 80)
        self.assertEqual(hypotheses[1]["rank"], 2)
        self.assertEqual(hypotheses[1]["score"], 50)
        self.assertEqual(hypotheses[2]["rank"], 3)
        self.assertEqual(hypotheses[2]["score"], 30)


class TestConfidenceLevel(unittest.TestCase):
    """Test confidence level calculation."""

    def test_high_confidence(self):
        """Test 7: confidence_level returns HIGH for score >70 and path_length <=2."""
        level = puzzle_solver.confidence_level(score=75.0, path_length=1)
        self.assertEqual(level, "HIGH")
        level = puzzle_solver.confidence_level(score=80.0, path_length=2)
        self.assertEqual(level, "HIGH")

    def test_medium_confidence(self):
        """Test 8: confidence_level returns MEDIUM for score 40-70 any path, or score >70 path 3-4."""
        level = puzzle_solver.confidence_level(score=50.0, path_length=1)
        self.assertEqual(level, "MEDIUM")
        level = puzzle_solver.confidence_level(score=75.0, path_length=3)
        self.assertEqual(level, "MEDIUM")
        level = puzzle_solver.confidence_level(score=80.0, path_length=4)
        self.assertEqual(level, "MEDIUM")

    def test_low_confidence(self):
        """Test 9: confidence_level returns LOW for score <40 any path, or path length 5."""
        level = puzzle_solver.confidence_level(score=30.0, path_length=1)
        self.assertEqual(level, "LOW")
        level = puzzle_solver.confidence_level(score=90.0, path_length=5)
        self.assertEqual(level, "LOW")


class TestFailedDecoderResult(unittest.TestCase):
    """Test failed decoder result format."""

    def test_failed_decoder_has_score_zero_and_error(self):
        """Test 10: Failed decoder result has score=0, error string, attempted_input field."""
        # Mock a decoder that returns error
        mock_run_decoder = Mock(return_value={"error": "invalid key length"})

        with patch("puzzle_solver._run_decoder", mock_run_decoder):
            results = puzzle_solver.run_all_decoders(
                ciphertext="test",
                candidate_keys=[],
                posted_coords=None,
                cipher_hints=None
            )

            # Should have results with errors
            failed = [r for r in results if r.get("error")]
            self.assertGreater(len(failed), 0)

            for fail in failed:
                self.assertEqual(fail["score"], 0)
                self.assertIn("error", fail)
                self.assertIn("attempted_input", fail)


class TestHumanReadableSummary(unittest.TestCase):
    """Test human-readable summary format."""

    def test_summary_template(self):
        """Test 11: human_readable_summary follows template."""
        result = {
            "decode_path": [{"decoder": "caesar"}],
            "coordinates_found": [{
                "format_ddm": "N 40 30.000 W 074 30.000",
                "lat": {"decimal": "40.5"},
                "lon": {"decimal": "-74.5"}
            }],
            "confidence_level": "HIGH"
        }
        summary = puzzle_solver._build_summary(result)
        # Should follow: [DECODER] -> [COORDINATE] ([CONFIDENCE])
        self.assertIn("caesar", summary.lower())
        self.assertIn("HIGH", summary)
        self.assertIn("40 30.000", summary)


class TestFormatOutput(unittest.TestCase):
    """Test output formatting."""

    def test_format_output_summary_first(self):
        """Test 12: format_output prints human summary first, separator, then JSON."""
        hypotheses = [{
            "rank": 1,
            "score": 80,
            "confidence_level": "HIGH",
            "human_readable_summary": "caesar -> N 40 30.000 W 074 30.000 (HIGH)",
            "decode_path": [],
            "coordinates_found": []
        }]
        output = puzzle_solver.format_output(hypotheses)

        # Summary should come first
        lines = output.strip().split("\n")
        self.assertIn("caesar", lines[0].lower())

        # Should have separator
        self.assertIn("---", output)

        # Should have JSON after separator
        separator_idx = output.index("---")
        json_part = output[separator_idx + 3:]
        parsed = json.loads(json_part)
        self.assertEqual(len(parsed), 1)


if __name__ == "__main__":
    unittest.main()
