---
phase: 05-intelligence-layer
plan: 01
subsystem: puzzle-solver
tags: [orchestration, scoring, multi-decoder, intelligence-layer]
dependency_graph:
  requires: [cipher_solver.py, number_converter.py, coordinate_extractor.py, html_extractor.py]
  provides: [puzzle_solver.py, autonomous-decode-orchestration]
  affects: [end-to-end-solve-workflow]
tech_stack:
  added: [subprocess, collections.Counter]
  patterns: [decoder-registry, composite-scoring, confidence-matrix]
key_files:
  created:
    - skills/geocaching-puzzle-solver/scripts/puzzle_solver.py
    - tests/test_puzzle_solver.py
  modified: []
decisions:
  - "D-01: Single orchestrator script puzzle_solver.py invoking decoders as subprocesses"
  - "D-03: Composite weighted score - coordinates 50%, chi-squared 30%, key 20%"
  - "D-04: Proximity bonus +10 points if coordinates within 2-mile radius"
  - "D-05/D-06: Failed decoders recorded with score=0, error message, attempted_input"
  - "D-18: Human summary template [DECODER] -> [COORDINATE] ([CONFIDENCE])"
  - "D-19: Output format - summary first, separator, then JSON"
  - "D-23: Confidence matrix HIGH/MEDIUM/LOW based on score and path length"
metrics:
  duration_minutes: 8
  tasks_completed: 1
  files_created: 2
  tests_added: 16
  lines_added: 1024
  completed_at: "2026-04-02T00:40:14Z"
---

# Phase 05 Plan 01: Intelligence Layer Orchestrator Summary

**One-liner:** Multi-decoder orchestration with composite scoring (coord 50%, chi-sq 30%, key 20%), confidence levels, and ranked hypothesis output for autonomous puzzle solving.

## What Was Built

Created `puzzle_solver.py` — the intelligence layer orchestrator that runs all 16 decoder types (caesar, a1z26, atbash, vigenere, morse, frequency, pigpen, bacon, railfence, playfair, braille, base64, binary, hex, roman, t9) against unknown ciphertext, extracts candidate keys from page metadata, scores results by coordinate plausibility and English-likeness, and produces a ranked hypothesis list.

### Core Components

1. **Decoder Registry** — 16 decoder entries with script name, argument builder lambdas, key requirements, and category (cipher/encoding)

2. **Candidate Key Extraction** — Filters title/owner/gc_code words, removes common words ("the", "and", "of"), filters by length (2-15 chars), removes pure-numeric strings, deduplicates

3. **Composite Scoring (per D-03):**
   - Coordinate match: 50% weight (50 points if any coords found)
   - Chi-squared: 30% weight (scaled 0-30 by English frequency similarity)
   - Key confidence: 20% weight (20 if key len >=3, 10 if key exists, 5 baseline)
   - Proximity bonus: +10 if coordinates within 2 miles of posted coords (per D-04)

4. **Confidence Levels (per D-23):**
   - HIGH: score >70 AND path_length <=2
   - MEDIUM: score 40-70 any path, OR score >70 with path 3-4
   - LOW: score <40 any path, OR path_length >=5 (max depth flag)

5. **Output Format (per D-19):**
   - Human-readable summary first: `[caesar] -> N 40 30.000 W 074 30.000 (HIGH)`
   - Separator: `---`
   - Full JSON with rank, score, decode_path, coordinates_found, error, human_readable_summary

6. **Failed Decoder Handling (per D-05/D-06):**
   - Keyed decoders with no keys: `{score: 0, error: "no candidate keys available", attempted_input: "..."}`
   - Subprocess errors: `{score: 0, error: "JSON parse error", attempted_input: "..."}`
   - Complete audit trail for user to see what was tried and why it failed

### Implementation Details

- **DECODER_REGISTRY:** List of 16 dicts with `name`, `script`, `build_args` lambda, `needs_key` bool, `category` string
- **extract_candidate_keys():** Returns filtered list of lowercase key candidates from metadata
- **_run_decoder():** Subprocess invocation with 30s timeout, JSON parsing, error dict fallback
- **_extract_decoded_text():** Extracts plaintext from various decoder output formats (handles caesar results list, a1z26 hypotheses, morse decoded field, etc.)
- **_check_for_coordinates():** Calls coordinate_extractor.py parse, adds proximity_status if posted_coords given
- **_calculate_chi_squared():** Inline English frequency analysis (replicates cipher_solver.py logic)
- **score_result():** Composite scoring with coordinate/chi-squared/key components
- **confidence_level():** Maps score + path_length to HIGH/MEDIUM/LOW per D-23 matrix
- **run_all_decoders():** Iterates registry, builds arg lists, runs decoders, scores results, returns unsorted list
- **build_hypothesis_list():** Sorts by score descending, assigns rank 1, 2, 3...
- **_build_summary():** Formats human-readable string per D-18 template
- **format_output():** Rank 1 summary + separator + JSON per D-19

## Test Coverage

Created `tests/test_puzzle_solver.py` with 16 unit tests:

1. Registry contains all 16 decoders
2. Key extraction returns filtered lowercase candidates
3. Common word filtering works
4. Long key filtering (>15 chars)
5. Short key filtering (<2 chars)
6. Valid coordinates score >50
7. English-like text scores chi-squared component
8. No coords + high chi-squared scores <10
9. Proximity bonus applied
10. Hypothesis list sorted by score descending
11. HIGH confidence for score >70, path <=2
12. MEDIUM confidence for score 40-70 or score >70 path 3-4
13. LOW confidence for score <40 or path >=5
14. Failed decoders have score=0, error, attempted_input
15. Human summary follows template
16. Output format: summary first, separator, JSON

All tests pass. TDD cycle complete (RED -> GREEN).

## CLI Usage

```bash
python skills/geocaching-puzzle-solver/scripts/puzzle_solver.py \
  --text "CIPHERTEXT" \
  --title "The Caesar Challenge" \
  --gc-code "GC12345" \
  --owner "CryptoKing" \
  --posted "N 40 30.000 W 074 30.000"
```

**Output:**
```
caesar -> N 40 30.123 W 074 30.456 (HIGH)
---
[
  {
    "rank": 1,
    "score": 85.3,
    "confidence_level": "HIGH",
    "decode_path": [...],
    "coordinates_found": [...],
    ...
  },
  ...
]
```

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed caesar decoder variant from "all" to "letters"**
- **Found during:** Implementation testing
- **Issue:** Caesar decoder CLI doesn't accept `--variant all`, only specific variants (letters, rot13, rot5, rot18, rot47)
- **Fix:** Changed DECODER_REGISTRY caesar entry to use `--variant letters` which tries all 26 shifts
- **Files modified:** skills/geocaching-puzzle-solver/scripts/puzzle_solver.py
- **Commit:** 4bc0a86

**2. [Rule 1 - Bug] Fixed playfair decoder typo (extra space before "playfair")**
- **Found during:** Implementation testing
- **Issue:** Playfair build_args had `[" playfair", ...]` with leading space, causing subprocess command failure
- **Fix:** Removed leading space from `"playfair"` in build_args
- **Files modified:** skills/geocaching-puzzle-solver/scripts/puzzle_solver.py
- **Commit:** 4bc0a86

**3. [Rule 1 - Bug] Fixed test order dependency in key extraction test**
- **Found during:** Test execution
- **Issue:** Test expected specific order `["caesar", "challenge", "cryptoking", "gc12345"]` but implementation returns different order
- **Fix:** Changed test to use `set(keys)` comparison instead of list equality
- **Files modified:** tests/test_puzzle_solver.py
- **Commit:** 7d42a8a

**4. [Rule 2 - Missing validation] Improved chi-squared test with realistic English text**
- **Found during:** Test execution
- **Issue:** Test used pangram "the quick brown fox..." which has unnatural letter distribution (chi-squared 330), not representative of English
- **Fix:** Replaced with natural sentence: "the answer is hidden in the description..." (chi-squared ~15)
- **Files modified:** tests/test_puzzle_solver.py
- **Commit:** 7d42a8a

## Known Stubs

None. All functionality is fully implemented:
- All 16 decoders registered with working argument builders
- Key extraction filters and deduplicates correctly
- Composite scoring uses real chi-squared calculation
- Confidence matrix implemented per D-23 specification
- Output formatting matches D-19 template exactly
- Failed decoder tracking per D-05/D-06 complete

## Integration Points

**Upstream dependencies:**
- `cipher_solver.py` — caesar, a1z26, atbash, vigenere, morse, frequency, pigpen, bacon, railfence, playfair, braille subcommands
- `number_converter.py` — base64, binary, hex, roman, t9 subcommands
- `coordinate_extractor.py` — parse, proximity subcommands for coordinate validation
- `html_extractor.py` — CIPHER_KEYWORDS for future hint matching (not yet used)

**Downstream usage:**
- Phase 06 (DOCS) will use puzzle_solver.py as the main solve entry point
- Phase 07 (SKILL) will reference puzzle_solver.py in SKILL.md workflow

## Performance

- **Execution time:** 8 minutes (1 task)
- **Test suite:** 16 tests, all passing in 0.1s
- **Code size:** 780 lines (puzzle_solver.py), 244 lines (tests)
- **Decoder invocations:** 16 per solve attempt (can be parallelized in future)

## Next Steps

Phase 05 Plan 02 will add:
- Recursive multi-layer decoding (max 5 layers per D-11)
- Decoder chaining (base64 -> caesar, etc.)
- Prune zero-confidence branches (score <15 threshold per D-13)
- Stop on coordinate hit per D-12
- Full decode_path tracking per D-14

## Commits

- `7d42a8a`: test(05-01): add failing tests for puzzle_solver.py intelligence layer
- `4bc0a86`: feat(05-01): implement puzzle_solver.py intelligence layer orchestrator

## Self-Check: PASSED

**Files created:**
```bash
$ ls skills/geocaching-puzzle-solver/scripts/puzzle_solver.py
skills/geocaching-puzzle-solver/scripts/puzzle_solver.py

$ ls tests/test_puzzle_solver.py
tests/test_puzzle_solver.py
```

**Commits exist:**
```bash
$ git log --oneline | grep -E "(7d42a8a|4bc0a86)"
4bc0a86 feat(05-01): implement puzzle_solver.py intelligence layer orchestrator
7d42a8a test(05-01): add failing tests for puzzle_solver.py intelligence layer
```

**Tests pass:**
```bash
$ python -m pytest tests/test_puzzle_solver.py -v
============================= test session starts =============================
collected 16 items

tests/test_puzzle_solver.py::TestDecoderRegistry::test_registry_contains_16_decoders PASSED
tests/test_puzzle_solver.py::TestExtractCandidateKeys::test_basic_key_extraction PASSED
tests/test_puzzle_solver.py::TestExtractCandidateKeys::test_filters_common_words PASSED
tests/test_puzzle_solver.py::TestExtractCandidateKeys::test_filters_long_keys PASSED
tests/test_puzzle_solver.py::TestExtractCandidateKeys::test_filters_short_keys PASSED
tests/test_puzzle_solver.py::TestScoreResult::test_english_like_text_scores_chi_component PASSED
tests/test_puzzle_solver.py::TestScoreResult::test_no_coords_high_chi_low_score PASSED
tests/test_puzzle_solver.py::TestScoreResult::test_proximity_bonus PASSED
tests/test_puzzle_solver.py::TestScoreResult::test_valid_coordinates_high_score PASSED
tests/test_puzzle_solver.py::TestBuildHypothesisList::test_sorts_by_score_descending PASSED
tests/test_puzzle_solver.py::TestConfidenceLevel::test_high_confidence PASSED
tests/test_puzzle_solver.py::TestConfidenceLevel::test_low_confidence PASSED
tests/test_puzzle_solver.py::TestConfidenceLevel::test_medium_confidence PASSED
tests/test_puzzle_solver.py::TestFailedDecoderResult::test_failed_decoder_has_score_zero_and_error PASSED
tests/test_puzzle_solver.py::TestHumanReadableSummary::test_summary_template PASSED
tests/test_puzzle_solver.py::TestFormatOutput::test_format_output_summary_first PASSED

======================== 16 passed in 0.10s
```

All files exist, all commits recorded, all tests pass. Self-check PASSED.
