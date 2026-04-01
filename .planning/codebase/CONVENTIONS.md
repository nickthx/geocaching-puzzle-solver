# Coding Conventions

**Analysis Date:** 2026-04-01

## Naming Patterns

**Files:**
- Python modules: `snake_case.py` (`cipher_solver.py`, `coordinate_extractor.py`, `number_converter.py`)
- Test files: `test_*.py` prefix pattern (`test_cipher_solver.py`, `test_coordinate_extractor.py`, `test_number_converter.py`)
- Solver scripts: `solve*.py` pattern in `/src` directory (`solve2.py`, `solve10.py`, `solve_gc3haye.py`)
- All Python files: shebang `#!/usr/bin/env python3` on line 1
- All script files: UTF-8 encoding with module docstring on line 2

**Functions:**
- Primary pattern: `snake_case` for all function names (`decode_caesar`, `parse_coordinates`, `convert_number`)
- Internal/private: leading underscore prefix (`_parse_dms`, `_haversine_miles`, `_safe_eval_ast`)
- CLI builders: `_build_parser()` pattern in all script entry points
- Main entry: `main(argv: list[str] | None = None) -> None` signature for CLI scripts

**Variables:**
- Local variables: `snake_case` (`result_chars`, `coord_dict`, `chi_squared`)
- Constants: `UPPER_SNAKE_CASE` (`MORSE_TABLE`, `ENGLISH_FREQ`, `BACON_TABLE`, `PERIODIC_TABLE`)
- Data structures: Descriptive names with type suffix (`rail_strings`, `decoded_words`, `groups_decoded`)
- Loop counters: Single letter `i`, `r`, `c` for indices, `m` for regex match objects

**Types:**
- Classes: `PascalCase` (`Coordinate`)
- Type hints: Full typing imports (`from __future__ import annotations`, `from typing import Any, Optional`)
- Return types: Union notation with `|` (`str | list[dict]`, `str | None`, `int | None`)

## Code Style

**Formatting:**
- Indentation: 4 spaces (no tabs)
- Line length: 80 characters soft limit for comments and docstrings, 100 characters for code lines
- Blank lines: 2 blank lines between top-level function definitions, 1 line between methods
- Import grouping: future imports, stdlib imports (grouped), third-party imports (none present), local imports
- Section headers: ASCII art comment blocks with triple equals for major sections

**Section Header Pattern:**
```python
# ===================================================================
# Section Name
# ===================================================================
```

**Linting:**
- No explicit linter config files present (no .flake8, .pylintrc, pyproject.toml [tool.black])
- Code follows PEP 8 conventions implicitly
- Type hints: Full modern Python type hints throughout (`dict[str, Any]`, `list[dict]`, `tuple[float, float]`)

## Import Organization

**Order:**
1. Future imports: `from __future__ import annotations` (always first when present)
2. Standard library imports (alphabetical within groups):
   - Core: `argparse`, `ast`, `json`, `math`, `operator`, `re`, `string`, `sys`
   - Data structures: `collections.Counter`, `dataclasses`, `decimal`
   - Binary/encoding: `base64`, `binascii`
3. No third-party imports in skill scripts (stdlib + Pillow only per project constraint)

**Path Aliases:**
- None used (no complex module structure requiring aliases)
- Test files: `sys.path.insert(0, os.path.abspath(SCRIPTS_DIR))` for importing scripts

**Pattern:**
```python
#!/usr/bin/env python3
"""Module docstring."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
```

## Error Handling

**Patterns:**
- CLI scripts: Try-except at top level in `main()`, print JSON error to stderr, exit(1)
- Functions: Raise `ValueError` with descriptive messages for invalid input
- Validation: Return error dicts with `{"valid": False, "error": "message"}` pattern
- Fallback values: Use empty string `""`, empty list `[]`, or zero `0.0` as sensible defaults

**Examples:**
```python
# CLI error handling
try:
    result = process_input(args.text)
except ValueError as e:
    output = {"error": str(e)}
    print(json.dumps(output, indent=2), file=sys.stderr)
    sys.exit(1)

# Validation pattern
def validate_coordinate(...) -> dict[str, Any]:
    errors: list[str] = []
    if abs(lat) > 90:
        errors.append("latitude must be -90 to 90")
    if errors:
        return {"valid": False, "error": "; ".join(errors)}
    return {"valid": True, "error": None}
```

## Logging

**Framework:** None (no logging module usage)

**Patterns:**
- CLI scripts: JSON output to stdout only
- Test output: unittest default output (dots for pass, F for fail, E for error)
- Debug output: Not present in production code paths
- Print statements: Only for final JSON output in CLI `main()` functions

## Comments

**When to Comment:**
- Function docstrings: Every public function has Google-style docstring with Args, Returns, Raises
- Complex algorithms: Inline comments for non-obvious logic (e.g., chi-squared calculation, Playfair grid building)
- Constants: Dictionary constants have inline comments explaining special cases (e.g., Braille dot positions)
- TODO/FIXME: Not used (no technical debt markers in skill scripts)

**JSDoc/TSDoc:**
- Not applicable (Python codebase)
- Google-style Python docstrings used throughout:

```python
def decode_caesar(
    text: str,
    shift: int = 0,
    variant: str = "letters",
) -> str:
    """Decode Caesar cipher with specified shift and character set.

    Args:
        text: Ciphertext to decode.
        shift: Number of positions to shift (0-25 for letters, 0-9 for rot5,
               0-93 for rot47).
        variant: One of 'letters', 'rot13', 'rot5', 'rot18', 'rot47'.

    Returns:
        Decoded plaintext string.
    """
```

## Function Design

**Size:**
- Most functions: 10-50 lines
- Helper functions: 5-15 lines
- Complex decoders: 50-100 lines (e.g., `decode_railfence`, `decode_playfair`)
- CLI main functions: 100-200 lines (handle all subcommands)

**Parameters:**
- Prefer keyword-only arguments for clarity: `def func(required, *, optional=default)`
- Default values: Explicit None for optional parameters requiring logic
- Type hints: Always included for all parameters and return types
- Varargs: Avoided (prefer explicit parameter lists)

**Return Values:**
- CLI functions: Print JSON to stdout, return None
- Data functions: Return native Python types (str, dict, list)
- Validation: Return dict with {"valid": bool, "error": str | None} structure
- Multi-result: Return list[dict] for ranked/scored results (Caesar all shifts, Vigenere try-keys)

**Pattern:**
```python
def decode_vigenere(
    text: str,
    key: str | None = None,
    try_keys: list[str] | None = None,
) -> str | list[dict]:
    """Decode Vigenere polyalphabetic cipher.

    When *key* is provided, returns the decoded plaintext string directly.
    When *try_keys* is provided (list of candidate keys), returns a list of
    result dicts ranked by chi-squared (lower = more English-like).

    Args:
        text: Ciphertext to decode.
        key: Known decryption key (mutually exclusive with try_keys).
        try_keys: List of candidate keys to try and rank.

    Returns:
        Decoded plaintext string (if key given), or list of ranked result
        dicts (if try_keys given).
    """
```

## Module Design

**Exports:**
- Public API: Top-level functions with full docstrings
- Private helpers: Leading underscore (`_resolve_hemisphere`, `_parse_dms`)
- CLI entry: `if __name__ == "__main__": main()` pattern
- No `__all__` declarations (implicit public/private via naming)

**Barrel Files:**
- Not applicable (flat module structure, no package hierarchy)

**Script Structure:**
1. Shebang and module docstring
2. Future imports
3. Standard library imports
4. Constants section (with section header comment)
5. Helper functions (private with underscore prefix)
6. Public API functions (exported)
7. CLI parser builder (`_build_parser()`)
8. Main function (`main(argv: list[str] | None = None)`)
9. Entry point guard (`if __name__ == "__main__": main()`)

## JSON Output Conventions

**Structure:**
- All CLI scripts output JSON to stdout with `json.dumps(output, indent=2, ensure_ascii=False)`
- Errors: `{"error": "message"}` structure
- Success: Top-level key indicating operation type (`cipher_type`, `coordinates`, `result`)

**Coordinate Output Pattern:**
```json
{
  "coordinates": [
    {
      "lat": {
        "dd": "N 40.446117°",
        "ddm": "N 40 26.767",
        "dms": "N 40° 26' 46.00\"",
        "decimal": "40.446117"
      },
      "lon": {
        "dd": "W 79.982217°",
        "ddm": "W 079 58.933",
        "dms": "W 079° 58' 55.90\"",
        "decimal": "-79.982217"
      },
      "confidence": "high",
      "format_detected": "DDM"
    }
  ]
}
```

**Cipher Output Pattern:**
```json
{
  "cipher_type": "caesar",
  "variant": "letters",
  "results": [
    {
      "shift": 13,
      "plaintext": "HELLO",
      "chi_squared": 12.34,
      "rank": 1
    }
  ]
}
```

## Dataclass Conventions

**Pattern:**
- Use `@dataclass` decorator from `dataclasses` module
- Post-init validation: `__post_init__` method for range checks
- Conversion methods: `to_*` prefix for format conversions (`to_decimal_lat`, `to_ddm_lon`)
- Export method: `to_dict()` returns nested dict structure

**Example:**
```python
@dataclass
class Coordinate:
    """Internal representation of a single coordinate pair in DDM form."""

    lat_deg: int
    lat_min: float
    lat_hem: str  # "N" or "S"
    lon_deg: int
    lon_min: float
    lon_hem: str  # "E" or "W"

    def __post_init__(self) -> None:
        """Validate ranges on construction."""
        errors = _validate_fields(...)
        if errors:
            raise ValueError("; ".join(errors))

    def to_decimal_lat(self) -> float:
        """Return latitude as signed decimal degrees."""
        # Implementation...
```

## String Formatting

**Patterns:**
- f-strings preferred for modern string interpolation: `f"N {lat_deg:02d} {lat_min:06.3f}"`
- Format specs: Use width and precision for numeric output (`:02d`, `:06.3f`, `:05.2f`)
- JSON keys: snake_case for all dictionary keys
- Unicode literals: Explicit escape codes for special chars (`\u00b0`, `\u2032`, `\u2033`)

**Coordinate Formatting:**
```python
def to_ddm_lat(self) -> str:
    return f"{self.lat_hem} {self.lat_deg:02d} {self.lat_min:06.3f}"

def to_dd_lat(self) -> str:
    val = abs(self.to_decimal_lat())
    return f"{self.lat_hem} {val:.6f}\u00b0"
```

---

*Convention analysis: 2026-04-01*
