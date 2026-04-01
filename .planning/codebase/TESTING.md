# Testing Patterns

**Analysis Date:** 2026-04-01

## Test Framework

**Runner:**
- pytest 9.0.2
- Config: No pytest.ini or pyproject.toml [tool.pytest] present
- Discovery: Automatic via `test_*.py` file pattern

**Assertion Library:**
- unittest.TestCase built-in assertions (`assertEqual`, `assertAlmostEqual`, `assertIn`, `assertRaises`)
- No third-party assertion libraries (no pytest-style plain assert)

**Run Commands:**
```bash
python -m pytest                    # Run all tests
python -m pytest tests/             # Run tests directory
python -m pytest tests/test_cipher_solver.py  # Run single test file
python -m pytest -k "test_caesar"   # Run matching tests
python -m pytest -v                 # Verbose output
```

## Test File Organization

**Location:**
- Co-located pattern: Tests live in `/tests` directory, not alongside source
- Source: `/skills/geocaching-puzzle-solver/scripts/*.py`
- Tests: `/tests/test_*.py`

**Naming:**
- Test files: `test_<module>.py` pattern (`test_cipher_solver.py`, `test_coordinate_extractor.py`)
- Test classes: `Test<Feature>` pattern (`TestCaesar`, `TestA1Z26`, `TestParsingDDM`)
- Test methods: `test_<scenario>` pattern with descriptive names (`test_rot13_uppercase`, `test_ddm_with_spaces`)

**Structure:**
```
geocaching puzzles/
├── skills/
│   └── geocaching-puzzle-solver/
│       └── scripts/
│           ├── cipher_solver.py
│           ├── coordinate_extractor.py
│           └── number_converter.py
└── tests/
    ├── test_cipher_solver.py           # 1198 lines, 656 test cases
    ├── test_coordinate_extractor.py    # 717 lines, 75+ test cases
    └── test_number_converter.py        # 380 lines, 80+ test cases
```

## Test Structure

**Suite Organization:**
```python
#!/usr/bin/env python3
"""Tests for cipher_solver.py -- Caesar/ROT-N, A1Z26, Atbash, Vigenere,
Morse, frequency analysis, Pigpen, Bacon, Rail Fence, Playfair, and Braille
decoders plus chi-squared English frequency scoring.
"""

import json
import os
import subprocess
import sys
import unittest

# Path setup for importing scripts
SCRIPTS_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "skills",
    "geocaching-puzzle-solver",
    "scripts",
)
sys.path.insert(0, os.path.abspath(SCRIPTS_DIR))

from cipher_solver import (
    decode_caesar,
    decode_caesar_all_shifts,
    calculate_chi_squared,
    # ... more imports
)


class TestCaesar(unittest.TestCase):
    """Caesar/ROT-N decoder tests covering all variants."""

    def test_rot13_uppercase(self):
        """decode_caesar('URYYB', shift=13) -> 'HELLO'."""
        self.assertEqual(decode_caesar("URYYB", shift=13), "HELLO")
```

**Patterns:**
- Test module docstring: Describes what's tested and coverage scope (CIPH-01, CIPH-02, etc.)
- Test class docstring: Brief description of feature area
- Test method docstring: Single-line assertion format `function(input) -> expected`
- Grouping: One test class per major feature (Caesar, A1Z26, Atbash, etc.)
- Test names: Extremely descriptive (`test_rot13_mixed_case_and_punctuation`, `test_ddm_southern_eastern`)

## Mocking

**Framework:**
- subprocess module for CLI integration tests (no unittest.mock usage)
- No mocking of internal functions (direct function call testing)

**Patterns:**
```python
def test_cli_caesar_all_shifts_output(self):
    """caesar --text 'URYYB' outputs JSON with 26 results sorted by rank."""
    result = self._run_cli("caesar", "--text", "URYYB")
    self.assertEqual(result.returncode, 0, msg=result.stderr)
    data = json.loads(result.stdout)
    self.assertEqual(data["cipher_type"], "caesar")
```

**What to Mock:**
- Nothing (tests use real implementations)

**What NOT to Mock:**
- Core algorithms: All cipher/coordinate logic tested directly
- Stdlib functions: No mocking of `re`, `math`, `json`, etc.
- File I/O: Not applicable (scripts are stateless CLI tools with no file I/O)

## Fixtures and Factories

**Test Data:**
```python
# Inline test data in test methods
def test_hello_world_slash_separator(self):
    """decode_morse with / as word separator -> 'HELLO WORLD'."""
    self.assertEqual(
        decode_morse(".... . .-.. .-.. --- / .-- --- .-. .-.. -.."),
        "HELLO WORLD",
    )

# Constants defined at module level
MORSE_TABLE: dict[str, str] = {
    ".-": "A",
    "-...": "B",
    # ...
}

# Test helper methods
def _run_cli(self, *args):
    """Run cipher_solver.py and return subprocess.CompletedProcess."""
    script = os.path.join(
        os.path.dirname(__file__),
        "..",
        "skills",
        "geocaching-puzzle-solver",
        "scripts",
        "cipher_solver.py",
    )
    return subprocess.run(
        [sys.executable, script] + list(args),
        capture_output=True,
        text=True,
    )
```

**Location:**
- Test data: Inline in test methods (no separate fixtures directory)
- Helper functions: Private methods on test classes (`_run_cli`, `_parse_output`)
- Reusable constants: Imported from source modules (`MORSE_TABLE`, `ENGLISH_FREQ`)

## Coverage

**Requirements:** None enforced (no .coveragerc, no coverage target specified)

**View Coverage:**
```bash
# No coverage tooling configured
# Manual coverage estimation:
# - cipher_solver.py: 656 test cases across 11 cipher types
# - coordinate_extractor.py: 75+ test cases across 6 subcommands
# - number_converter.py: 80+ test cases across 8 encoding types
```

**Coverage Observations:**
- All public API functions have corresponding tests
- CLI integration tests for every subcommand
- Edge cases covered (empty input, invalid input, boundary conditions)
- Error paths tested with `assertRaises` assertions

## Test Types

**Unit Tests:**
- Scope: Individual functions with known input/output pairs
- Approach: Direct function calls, no subprocess invocation
- Example: `test_rot13_uppercase()` calls `decode_caesar("URYYB", shift=13)` directly
- Isolation: No external dependencies (stdlib only)

**Integration Tests:**
- Scope: End-to-end CLI workflows via subprocess
- Approach: Run scripts with `subprocess.run()`, parse JSON stdout
- Example: `test_cli_caesar_all_shifts_output()` invokes `cipher_solver.py caesar --text "URYYB"`
- Validation: Check JSON structure, stdout content, exit codes

**E2E Tests:**
- Not applicable (no web UI, no multi-step workflows requiring orchestration)

## Common Patterns

**Async Testing:**
```python
# Not applicable - all code is synchronous
```

**Error Testing:**
```python
def test_expression_result_over_9_error(self):
    """Expression evaluating to > 9 raises ValueError."""
    with self.assertRaises(ValueError) as ctx:
        evaluate_expression("A+B", {"A": 7, "B": 5})
    self.assertIn("must be single digit", str(ctx.exception))

def test_invalid_hex(self):
    with self.assertRaises(ValueError):
        convert_number("hex", "ascii", "ZZZZ", False)
```

**Floating-Point Assertions:**
```python
def test_ddm_to_dd(self):
    """DDM N 40 26.767 -> DD ~40.44612."""
    coord = Coordinate(
        lat_deg=40, lat_min=26.767, lat_hem="N",
        lon_deg=79, lon_min=58.933, lon_hem="W",
    )
    self.assertAlmostEqual(coord.to_decimal_lat(), 40.44612, places=3)

def test_haversine_known_distance(self):
    """Known test case: Nashville to LA is ~1794 miles."""
    miles, km = haversine_distance(36.12, -86.67, 33.94, -118.40)
    self.assertAlmostEqual(miles, 1794, delta=5)
```

**CLI Testing Pattern:**
```python
def _run_cli(self, *args):
    """Helper: Run script and return subprocess result."""
    script = os.path.join(
        os.path.dirname(__file__),
        "..",
        "skills",
        "geocaching-puzzle-solver",
        "scripts",
        "cipher_solver.py",
    )
    return subprocess.run(
        [sys.executable, script] + list(args),
        capture_output=True,
        text=True,
    )

def test_caesar_all_shifts_output(self):
    """caesar --text 'URYYB' outputs JSON with 26 results sorted by rank."""
    result = self._run_cli("caesar", "--text", "URYYB")
    self.assertEqual(result.returncode, 0, msg=result.stderr)
    data = json.loads(result.stdout)
    self.assertEqual(data["cipher_type"], "caesar")
    self.assertIn("results", data)
    self.assertEqual(len(data["results"]), 26)
```

**JSON Validation Pattern:**
```python
def test_cli_json_output_structure(self):
    """CLI JSON output contains 'coordinates' array with proper structure."""
    script = os.path.join(...)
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
    for axis in ("lat", "lon"):
        self.assertIn(axis, coord)
        for fmt in ("dd", "ddm", "dms", "decimal"):
            self.assertIn(fmt, coord[axis])
```

## Test Organization by Module

**test_cipher_solver.py (1198 lines):**
- 11 test classes (one per cipher type + chi-squared + frequency + CLI + integration)
- Coverage: CIPH-01 through CIPH-11
- Pattern: Separate class per cipher, dedicated CLI test class, integration smoke tests

**test_coordinate_extractor.py (717 lines):**
- 11 test classes organized by feature area:
  - Parsing: `TestParsingDDM`, `TestParsingDecimal`, `TestParsingDMS`, `TestParsingEdgeCases`
  - Conversion: `TestConversion`
  - Validation: `TestValidation`
  - Quality: `TestConfidenceScoring`, `TestMultiFormatOutput`, `TestMultiMatch`
  - Features: `TestFormulaSubstitution`, `TestProximityValidation`, `TestChecksumVerification`
  - CLI: `TestCLI`

**test_number_converter.py (380 lines):**
- 8 test classes (one per encoding type: ASCII/hex/binary/octal, Base64, Roman, T9, Periodic, Gematria, Semaphore, NATO)
- Every class includes CLI integration tests via `run_converter()` helper

## Test Naming Conventions

**Descriptive Method Names:**
- Good: `test_rot13_mixed_case_and_punctuation()` - tells you exactly what's being tested
- Good: `test_ddm_with_degree_minute_symbols()` - describes the input format
- Good: `test_haversine_known_distance()` - indicates this is a known test vector
- Avoid: `test_1()`, `test_basic()`, `test_edge_case()` - too vague

**Docstring Convention:**
- Every test method has a single-line docstring in assertion format
- Format: `function_name(input) -> expected_output`
- Example: `"""decode_caesar('URYYB', shift=13) -> 'HELLO'."""`
- Complex tests: Additional context after the arrow (`-> expected. Explanation.`)

## Validation Strategy

**Coordinate Validation:**
```python
# Three-tier validation approach:

# 1. Range validation (latitude -90 to 90, longitude -180 to 180)
def test_reject_latitude_over_90(self):
    result = validate_coordinate(lat=91, lon=0)
    self.assertFalse(result["valid"])

# 2. Minutes/seconds range (0-59.999)
def test_reject_minutes_60(self):
    result = validate_coordinate(lat=40, lon=-79, lat_min=60.0)
    self.assertFalse(result["valid"])

# 3. Proximity validation (2-mile threshold)
def test_proximity_pass_close(self):
    # Two points ~0.03 miles apart pass the 2-mile threshold
    result = subprocess.run([...])
    data = json.loads(result.stdout)
    self.assertTrue(data["pass"])
```

**Cipher Validation:**
```python
# Chi-squared scoring for English-likeness
def test_all_shifts_best_is_shift_13(self):
    """For a ROT13-encoded pangram, shift=13 should be ranked #1."""
    ciphertext = "GUR DHVPX OEBJA SBK WHZCF BIRE GUR YNML QBT"
    results = decode_caesar_all_shifts(ciphertext)
    best = results[0]
    self.assertEqual(best["shift"], 13)
    self.assertEqual(best["rank"], 1)
```

## Test Isolation

**Setup:**
- None required (stateless functions, no database, no file I/O)
- Path setup: `sys.path.insert()` in test module header for script imports

**Teardown:**
- None required (no temp files, no state mutation)

**Per-test isolation:**
- Guaranteed by design: all scripts are pure functions with no shared state
- subprocess tests: Each invocation is isolated process

---

*Testing analysis: 2026-04-01*
