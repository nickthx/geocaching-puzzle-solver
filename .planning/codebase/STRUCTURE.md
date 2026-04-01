# Codebase Structure

**Analysis Date:** 2026-04-01

## Directory Layout

```
geocaching-puzzles/
├── .claude/                  # Claude Code configuration
├── .planning/                # GSD workflow artifacts (requirements, phase plans, context)
│   ├── codebase/            # Architecture and conventions documentation
│   ├── phases/              # Phase-specific planning (01-coordinate-engine/, 02-core-ciphers/, etc.)
│   └── research/            # Stack analysis, architecture research
├── skills/                   # Claude Code skill implementations
│   └── geocaching-puzzle-solver/
│       └── scripts/         # CLI tools (coordinate_extractor.py, cipher_solver.py, etc.)
├── src/                      # Ad-hoc solve scripts (solve2.py, solve3.py, etc.)
├── tests/                    # pytest test suite
├── CLAUDE.md                 # Project-level Claude instructions
└── *.png                     # Puzzle screenshots and test images
```

## Directory Purposes

**`.claude/`:**
- Purpose: Claude Code framework configuration
- Contains: Agent definitions, commands, helpers, settings.json
- Key files: `.claude/settings.json` (hook configuration with Windows path quoting)

**`.planning/`:**
- Purpose: GSD workflow planning artifacts (requirements, phase plans, roadmaps, verification logs)
- Contains: PROJECT.md (project definition), ROADMAP.md (7-phase delivery plan), STATE.md (current state tracker), REQUIREMENTS.md (functional requirements), codebase/ (architecture docs), phases/ (phase-specific plans and summaries)
- Key files: `PROJECT.md`, `ROADMAP.md`, `REQUIREMENTS.md`, `phases/01-coordinate-engine/01-01-PLAN.md`

**`.planning/codebase/`:**
- Purpose: Codebase mapping documents for GSD system
- Contains: ARCHITECTURE.md (design patterns, data flow), STRUCTURE.md (this file), CONVENTIONS.md (coding standards), TESTING.md (test patterns)
- Key files: `ARCHITECTURE.md`, `STRUCTURE.md`

**`.planning/phases/`:**
- Purpose: Phase-by-phase execution plans and summaries
- Contains: Phase directories (01-coordinate-engine/, 02-core-ciphers/, 03-encodings-and-remaining-ciphers/, 04-page-and-image-analysis/), each with CONTEXT.md, PLAN files (01-01-PLAN.md, 01-02-PLAN.md), SUMMARY files, VERIFICATION.md
- Key files: `01-coordinate-engine/01-01-PLAN.md`, `02-core-ciphers/02-01-PLAN.md`

**`.planning/research/`:**
- Purpose: Technology stack research and architecture analysis
- Contains: STACK.md (Python 3.13, Pillow 12.1.1, requests 2.33.0 decisions), ARCHITECTURE.md (design patterns), PITFALLS.md (known issues), FEATURES.md (capability map)
- Key files: `STACK.md`

**`skills/`:**
- Purpose: Claude Code skill implementations (modular, reusable workflows)
- Contains: `geocaching-puzzle-solver/` (the puzzle solver skill)
- Key files: (SKILL.md not yet created; part of Phase 6)

**`skills/geocaching-puzzle-solver/scripts/`:**
- Purpose: Standalone CLI tools for coordinate parsing, cipher decoding, encoding conversion
- Contains: `coordinate_extractor.py` (coordinate parsing/validation/conversion), `cipher_solver.py` (11 cipher types), `number_converter.py` (8 encoding types), `__pycache__/` (Python bytecode cache)
- Key files: `coordinate_extractor.py`, `cipher_solver.py`, `number_converter.py`

**`src/`:**
- Purpose: Ad-hoc puzzle solve scripts (one-off solutions, prototypes, exploratory code)
- Contains: `solve2.py` through `solve13.py` (individual puzzle attempts), `solve_gc3haye.py` (topological sort puzzle)
- Key files: `solve_gc3haye.py`

**`tests/`:**
- Purpose: pytest test suite for skill scripts
- Contains: `test_coordinate_extractor.py` (717 lines, comprehensive CORD-01 through CORD-06 tests), `test_number_converter.py`, `test_cipher_solver.py`, `.pytest_cache/`
- Key files: `test_coordinate_extractor.py`

**Root directory:**
- Purpose: Project configuration and documentation
- Contains: `CLAUDE.md` (project instructions), `.gitignore`, `.mcp.json` (MCP server config), `*.png` (puzzle screenshots from geocaching.com pages)
- Key files: `CLAUDE.md`

## Key File Locations

**Entry Points:**
- `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py`: Main coordinate parsing and validation tool (1023 lines)
- `skills/geocaching-puzzle-solver/scripts/cipher_solver.py`: Cipher decoder with 11 subcommands (1446 lines)
- `skills/geocaching-puzzle-solver/scripts/number_converter.py`: Encoding converter with 8 formats (566 lines)

**Configuration:**
- `.claude/settings.json`: Claude Code hooks with Windows path quoting (`cmd /c node "%CLAUDE_PROJECT_DIR%/.claude/helpers/script.cjs"`)
- `CLAUDE.md`: Project-level behavior rules, file organization, concurrency patterns, GSD workflow enforcement

**Core Logic:**
- `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py` lines 42-143: `Coordinate` dataclass with DDM-to-DD/DMS conversion
- `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` lines 70-95: `calculate_chi_squared()` English frequency scorer
- `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py` lines 598-624: `haversine_distance()` for proximity validation

**Testing:**
- `tests/test_coordinate_extractor.py`: 717 lines covering CORD-01 (parsing), CORD-02 (conversion), CORD-03 (validation), CORD-04 (formula substitution), CORD-05 (proximity), CORD-06 (checksum)
- `tests/test_cipher_solver.py`: Tests for Caesar, A1Z26, Atbash, Vigenere, Morse, frequency analysis, Bacon, Rail Fence, Playfair, Braille
- `tests/test_number_converter.py`: Tests for ASCII/hex/binary/octal/Base64/Roman/T9/periodic/gematria/semaphore/NATO conversions

## Naming Conventions

**Files:**
- Scripts: `snake_case.py` (e.g., `coordinate_extractor.py`, `cipher_solver.py`, `number_converter.py`)
- Tests: `test_<module_name>.py` (e.g., `test_coordinate_extractor.py`)
- Planning docs: `UPPERCASE.md` for top-level (PROJECT.md, ROADMAP.md), `NN-NN-TYPE.md` for phase artifacts (01-01-PLAN.md, 01-02-SUMMARY.md)

**Directories:**
- Skill folders: `kebab-case` (e.g., `geocaching-puzzle-solver/`)
- Planning phase folders: `NN-phase-name` (e.g., `01-coordinate-engine/`, `02-core-ciphers/`)
- Test cache: `.pytest_cache/`, `__pycache__/`

**Functions:**
- Public functions: `snake_case` (e.g., `parse_coordinates()`, `decode_caesar()`, `haversine_distance()`)
- Internal helpers: `_snake_case_with_leading_underscore` (e.g., `_parse_dms()`, `_vigenere_decode_with_key()`)
- CLI main: `main(argv: list[str] | None = None)` in all scripts

**Classes:**
- Dataclasses: `PascalCase` (e.g., `Coordinate`)

**Constants:**
- All-caps snake case: `ENGLISH_FREQ`, `MORSE_TABLE`, `NATO_ALPHABET`, `_EARTH_RADIUS_MILES`

## Where to Add New Code

**New Decoder (cipher or encoding):**
- Primary code: Add subcommand to `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` or `number_converter.py`
- Tests: Add test class to `tests/test_cipher_solver.py` or `tests/test_number_converter.py`
- Pattern: Follow existing subcommand structure (argparse subparser, handler function, JSON output)

**New Coordinate Feature:**
- Primary code: Add function to `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py`
- Tests: Add test class to `tests/test_coordinate_extractor.py`
- Example: Formula substitution added in Phase 1 Plan 2 (CORD-04)

**New Script (major new capability):**
- Implementation: `skills/geocaching-puzzle-solver/scripts/<new_script>.py`
- Tests: `tests/test_<new_script>.py`
- Documentation: Update `.planning/ROADMAP.md` to add phase/plan
- Examples: `html_extractor.py` (Phase 4), `image_analyzer.py` (Phase 4)

**Utilities (shared code):**
- Avoid creating separate utility modules; embed helpers in the script that uses them (constraint: CLI tools, not library)
- If a function is used by multiple scripts, consider factoring it into a new script with its own CLI interface

**Ad-hoc Puzzle Solve:**
- Implementation: `src/solve<N>.py` or `src/solve_gc<code>.py`
- Not part of skill system; temporary exploration code

## Special Directories

**`.claude/`:**
- Purpose: Claude Code framework configuration (hooks, agents, commands)
- Generated: No (manually created during project setup)
- Committed: Yes

**`.planning/`:**
- Purpose: GSD workflow planning artifacts
- Generated: Yes (by GSD commands like `/gsd:plan-phase`, `/gsd:execute-phase`)
- Committed: Yes

**`skills/`:**
- Purpose: Claude Code skill implementations
- Generated: Partially (scripts written via TDD during phase execution, SKILL.md planned for Phase 6)
- Committed: Yes

**`tests/`:**
- Purpose: pytest test suite
- Generated: Yes (via TDD during phase execution)
- Committed: Yes

**`.pytest_cache/`:**
- Purpose: pytest internal cache
- Generated: Yes (by pytest)
- Committed: No (in `.gitignore`)

**`__pycache__/`:**
- Purpose: Python bytecode cache
- Generated: Yes (by Python interpreter)
- Committed: No (in `.gitignore`)

## Typical File Paths (Quick Reference)

**Coordinate parsing:**
```python
from skills.geocaching-puzzle-solver.scripts.coordinate_extractor import parse_coordinates, Coordinate
```

**Caesar cipher decoding:**
```bash
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py caesar --text "URYYB"
```

**A1Z26 decoding:**
```bash
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py a1z26 --text "8 5 12 12 15"
```

**Base64 encoding:**
```bash
python skills/geocaching-puzzle-solver/scripts/number_converter.py base64 --encode "Hello"
```

**Coordinate validation:**
```bash
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py parse --text "N 40 26.767 W 079 58.933"
```

**Run all tests:**
```bash
pytest tests/
```

**Run specific test file:**
```bash
pytest tests/test_coordinate_extractor.py
```

**Run tests with verbose output:**
```bash
pytest -v tests/
```

---

*Structure analysis: 2026-04-01*
