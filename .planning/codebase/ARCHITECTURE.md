# Architecture

**Analysis Date:** 2026-04-01

## Pattern Overview

**Overall:** CLI-script architecture with phase-driven incremental delivery

**Key Characteristics:**
- Python CLI scripts as standalone tools, not importable library modules
- JSON stdin/stdout for all inter-script communication
- Test-first development with comprehensive pytest coverage
- Phase-based build order following dependency chains (coordinate output → decoders → input processors → orchestration)
- Skill-based organization pattern for Claude Code integration

## Layers

**CLI Entry Points:**
- Purpose: Accept user input via command-line arguments, invoke core logic, emit JSON to stdout
- Location: `skills/geocaching-puzzle-solver/scripts/`
- Contains: Python scripts with argparse-based subcommand structures (`coordinate_extractor.py`, `cipher_solver.py`, `number_converter.py`)
- Depends on: Python stdlib + requests + Pillow only (constraint: no other dependencies)
- Used by: Claude Code via Bash tool invocation, test suite via subprocess

**Core Decoder Logic:**
- Purpose: Implement cipher/encoding algorithms, coordinate parsing/conversion, validation rules
- Location: `skills/geocaching-puzzle-solver/scripts/` (embedded in same files as CLI, not separated)
- Contains: Pure functions for Caesar shift, A1Z26 decode, Vigenere decode, coordinate regex parsing, format conversion, Haversine distance calculation
- Depends on: Python stdlib modules (`re`, `math`, `string`, `collections`, `base64`, etc.)
- Used by: CLI entry points in same file, test modules via direct import

**Data Model:**
- Purpose: Represent coordinates, cipher results, validation outcomes as structured data
- Location: Inline dataclasses and dict structures within script files
- Contains: `Coordinate` dataclass (DDM internal representation), JSON output schemas
- Depends on: `dataclasses`, `typing` stdlib modules
- Used by: Core logic functions, CLI output formatters

**Test Harness:**
- Purpose: Validate behavior via unit tests (pure function tests) and integration tests (CLI invocation via subprocess)
- Location: `tests/`
- Contains: pytest test modules (`test_coordinate_extractor.py`, `test_number_converter.py`, `test_cipher_solver.py`)
- Depends on: Scripts under test (imported as modules), subprocess for CLI testing
- Used by: pytest test runner

**Planning Artifacts:**
- Purpose: Document requirements, phase plans, architecture decisions, and execution progress
- Location: `.planning/`
- Contains: PROJECT.md, ROADMAP.md, phase plans (01-01-PLAN.md, etc.), REQUIREMENTS.md, STACK.md
- Depends on: Nothing (pure documentation)
- Used by: GSD workflow commands, human developers, future Claude instances

## Data Flow

**Phase 1-3 Data Flow (Current State):**

1. **User invokes CLI tool** with puzzle text as argument
2. **CLI parser** (argparse) dispatches to subcommand handler
3. **Core decoder function** processes input (e.g., `parse_coordinates(text)` or `decode_caesar(text, shift=13)`)
4. **Data model** structures result (Coordinate object converted to dict, or result dict with plaintext/confidence/score)
5. **CLI emits JSON** to stdout (`json.dumps(output, indent=2)`)
6. **Claude Code** parses JSON, extracts coordinates or decoded text for next step

**Phase 4+ Data Flow (Planned):**

1. **html_extractor.py** reads geocaching.com page HTML, extracts description/hint/images, emits JSON
2. **Claude Code** reads extracted text, identifies cipher type, selects appropriate decoder
3. **cipher_solver.py** or **number_converter.py** decodes ciphertext, emits candidate plaintext(s) ranked by confidence
4. **coordinate_extractor.py** parses decoded plaintext, validates coordinates, emits final result
5. **image_analyzer.py** (if images present) extracts EXIF/LSB/color data, emits potential coordinate sources

**Phase 5 Data Flow (Future Intelligence Layer):**

1. **Multi-decoder orchestrator** runs all applicable decoders in parallel
2. **Result ranker** scores candidates by coordinate plausibility (does decoded text contain valid coordinates? proximity check passes?)
3. **Recursive decoder** detects multi-layer encoding (Base64 → ROT13 → A1Z26 → coordinates), chains decoders
4. **Key guesser** extracts candidate keys from page metadata (title, GC code, owner name), tests against Vigenere/Playfair

**State Management:**

- No persistent state between script invocations (stateless CLI tools)
- Test suite uses temporary files for subprocess invocation tests
- Session state managed by Claude Code via session-template.md working document (Phase 6)

## Key Abstractions

**Coordinate:**
- Purpose: Internal representation of a geographic coordinate pair in DDM (degrees + decimal minutes) form
- Examples: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py` lines 42-143
- Pattern: Dataclass with validation in `__post_init__`, conversion methods (`to_decimal_lat()`, `to_ddm_lat()`, `to_dms_lat()`, `to_dd_lat()`)

**Decoder Result:**
- Purpose: Standardized output structure for all cipher/encoding decoders
- Examples: JSON output from `cipher_solver.py caesar` (includes `shift`, `plaintext`, `chi_squared`, `rank` fields)
- Pattern: Dict with required keys (`plaintext` or `result`) and optional metadata (`confidence`, `score`, `warning`)

**CLI Subcommand:**
- Purpose: Distinct operation within a script (e.g., `coordinate_extractor.py parse` vs `coordinate_extractor.py substitute`)
- Examples: `cipher_solver.py` has 11 subcommands (caesar, a1z26, atbash, vigenere, morse, frequency, pigpen, bacon, railfence, playfair, braille)
- Pattern: argparse subparsers with dedicated handler function per subcommand

**Chi-Squared Score:**
- Purpose: Quantify English-likeness of decoded text by comparing letter frequency to expected distribution
- Examples: `cipher_solver.py` line 70-95 (`calculate_chi_squared()` function)
- Pattern: Lower score = more English-like; used to rank candidate decodes from Caesar, Vigenere, Rail Fence, Playfair

**Haversine Distance:**
- Purpose: Calculate great-circle distance between two lat/lon points for proximity validation
- Examples: `coordinate_extractor.py` lines 598-624 (`haversine_distance()` function)
- Pattern: Earth radius constant (3958.8 miles, 6371.0 km) + trig math; returns tuple `(miles, km)`

## Entry Points

**coordinate_extractor.py:**
- Location: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py`
- Triggers: `python coordinate_extractor.py <subcommand> [args]`
- Responsibilities: Parse coordinates from text, convert between DD/DDM/DMS/decimal formats, validate ranges, substitute formula variables, compute proximity distance, verify checksums
- Subcommands: `parse`, `substitute`, `proximity`, `checksum`

**cipher_solver.py:**
- Location: `skills/geocaching-puzzle-solver/scripts/cipher_solver.py`
- Triggers: `python cipher_solver.py <cipher_type> [args]`
- Responsibilities: Decode common geocaching ciphers, rank candidates by English frequency match, support both known-key and brute-force modes
- Subcommands: `caesar`, `a1z26`, `atbash`, `vigenere`, `morse`, `frequency`, `pigpen`, `bacon`, `railfence`, `playfair`, `braille`

**number_converter.py:**
- Location: `skills/geocaching-puzzle-solver/scripts/number_converter.py`
- Triggers: `python number_converter.py <format> [args]`
- Responsibilities: Bidirectional conversion between number formats and encodings (ASCII/binary/hex/octal/Base64/Roman numerals), decode specialty formats (T9, periodic table, NATO phonetic, semaphore, gematria)
- Subcommands: `number`, `base64`, `roman`, `t9`, `periodic`, `gematria`, `semaphore`, `nato`

**Test Entry Points:**
- Location: `tests/test_*.py`
- Triggers: `pytest tests/` or `python -m pytest`
- Responsibilities: Validate script behavior via unit tests (direct function calls) and integration tests (subprocess CLI invocation)

## Error Handling

**Strategy:** Validate early, fail with clear messages, emit structured JSON errors

**Patterns:**
- **Input validation**: Reject invalid coordinates (minutes >= 60, lat > 90, lon > 180) in `Coordinate.__post_init__()` with ValueError + descriptive message
- **CLI error output**: Print JSON with `{"error": "message"}` to stdout (not stderr) and exit with code 1
- **Safe expression evaluation**: Formula substitution uses AST parsing + whitelist of safe nodes (no eval of arbitrary code)
- **Graceful degradation**: Cipher decoders return `{"result": "", "warning": "..."}` for unsupported variants rather than crashing
- **Subprocess error handling**: Test suite checks `returncode == 0` and parses JSON from stderr on failure

## Cross-Cutting Concerns

**Logging:** None (CLI tools print to stdout/stderr only; no file-based logging)

**Validation:** Coordinate range validation in `Coordinate.__post_init__()`, regex pre-filtering in parsers, AST node whitelist for expression eval

**Authentication:** Out of scope for scripts (user is pre-authenticated to geocaching.com in browser; html_extractor.py reads saved HTML files)

---

*Architecture analysis: 2026-04-01*
