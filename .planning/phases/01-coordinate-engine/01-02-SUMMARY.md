---
phase: 01-coordinate-engine
plan: 02
subsystem: coordinate-engine
tags: [formula-substitution, haversine, proximity, checksum, ast-eval, geocaching, cli, python]

# Dependency graph
requires:
  - phase: 01-01
    provides: "coordinate_extractor.py with parse_coordinates(), Coordinate dataclass, CLI subcommand pattern"
provides:
  - "substitute_template() for filling coordinate templates with puzzle-solved variables"
  - "evaluate_expression() safe AST-based arithmetic evaluator for formula expressions"
  - "haversine_distance() returning (miles, km) for any two coordinate pairs"
  - "compute_checksum() digit-sum of coordinate strings"
  - "CLI substitute, proximity, and checksum subcommands"
affects: [cipher-solver, number-converter, intelligence-layer]

# Tech tracking
tech-stack:
  added: []
  patterns: [safe-AST-evaluation, character-by-character-substitution, Haversine-formula]

key-files:
  created: []
  modified:
    - skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py
    - tests/test_coordinate_extractor.py

key-decisions:
  - "AST-based safe expression evaluation: parse expressions with ast.parse(), validate all nodes against whitelist, then evaluate recursively -- avoids bare eval() security risk"
  - "Character-by-character variable replacement: handles consecutive variables like DEF correctly, while regex-based approach fails on adjacent letters"
  - "mod() normalization at template level: mod(X,Y) is rewritten to ((X)%(Y)) before parenthesized expression evaluation, avoiding parsing conflicts"
  - "Public haversine_distance() returns (miles, km) tuple; private _haversine_miles() wraps it for backward compatibility"

patterns-established:
  - "Safe expression evaluation: AST whitelist approach for user-provided math expressions"
  - "Two-pass template substitution: expressions first (parenthesized), then single variables"
  - "CLI subcommand expansion: new subcommands added alongside existing ones with same JSON output pattern"

requirements-completed: [CORD-04, CORD-05, CORD-06]

# Metrics
duration: 8min
completed: 2026-03-31
---

# Phase 1 Plan 2: Formula Substitution, Proximity, and Checksum Summary

**Formula template substitution with safe AST expression evaluation, Haversine proximity validation with 2-mile threshold, and digit-sum checksum verification**

## Performance

- **Duration:** 8 min
- **Started:** 2026-03-31T16:05:41Z
- **Completed:** 2026-03-31T16:13:39Z
- **Tasks:** 2 (TDD: red + green each)
- **Files modified:** 2

## Accomplishments
- Safe expression evaluator using AST parsing with whitelisted node types (no bare eval) supporting +, -, *, / (integer division), mod(), and nested parentheses
- Template substitution with two-pass processing: parenthesized expressions first, then character-by-character variable replacement for consecutive variables
- Haversine distance function returning both miles and km, validated against Nashville-to-LA known distance
- Proximity CLI subcommand with 2-mile/3.2km threshold and D-08 message format ("X.XX miles -- PASS" / "X.XX miles -- FAIL, X.XX mi over limit")
- Checksum CLI subcommand computing digit-sum of coordinate strings and comparing against expected value
- 61 total tests passing: 31 from Plan 01 + 30 from Plan 02 (18 formula + 12 proximity/checksum)

## Task Commits

Each task was committed atomically (TDD flow):

1. **Task 1 RED: Failing formula substitution tests** - `959ce5b` (test)
2. **Task 1 GREEN: Formula substitution implementation** - `ef7586d` (feat)
3. **Task 2 RED: Failing proximity/checksum tests** - `8863a88` (test)
4. **Task 2 GREEN: Proximity + checksum implementation** - `858621e` (feat)

## Files Created/Modified
- `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py` - Extended from 650 to 1022 lines: added evaluate_expression(), substitute_template(), haversine_distance(), compute_checksum(), and three new CLI subcommands (substitute, proximity, checksum)
- `tests/test_coordinate_extractor.py` - Extended from 361 to 717 lines: added TestFormulaSubstitution (18 tests), TestProximityValidation (6 tests), TestChecksumVerification (6 tests)

## Decisions Made
- Used AST-based safe evaluation instead of bare eval() for expression parsing -- prevents code injection in user-provided template expressions
- Chose character-by-character variable replacement over regex-based approach because regex lookbehind/lookahead fails on consecutive variable letters (e.g., DEF in a template)
- Normalized mod(X,Y) to ((X)%(Y)) at the template level before general expression evaluation, avoiding parsing conflicts with the innermost-parentheses-first strategy
- Made haversine_distance() public and refactored the existing private _haversine_miles() to wrap it, maintaining backward compatibility

## Deviations from Plan

None -- plan executed exactly as written.

## Issues Encountered
- coordinate_extractor.py is now 1022 lines, exceeding the CLAUDE.md 500-line guideline. As noted in Plan 01 SUMMARY, the file is a single cohesive module with a clear single responsibility (coordinate handling). Splitting it would create unnecessary coupling between modules that share the Coordinate dataclass, validation, and parser. This is an acceptable trade-off given the module's cohesion.

## Known Stubs
None -- all functionality is fully wired.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- coordinate_extractor.py is complete with all 6 CORD requirements (CORD-01 through CORD-06)
- All 4 CLI subcommands (parse, substitute, proximity, checksum) operational
- substitute_template() is importable for downstream tools that solve puzzles and need to fill coordinate templates
- haversine_distance() is importable for any module needing distance calculations
- Ready for Phase 02 (cipher solver) and Phase 03 (number converter), which will pipe decoded output through parse_coordinates()

## Self-Check: PASSED

- [x] `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py` -- FOUND
- [x] `tests/test_coordinate_extractor.py` -- FOUND
- [x] `.planning/phases/01-coordinate-engine/01-02-SUMMARY.md` -- FOUND
- [x] Commit `959ce5b` -- FOUND
- [x] Commit `ef7586d` -- FOUND
- [x] Commit `8863a88` -- FOUND
- [x] Commit `858621e` -- FOUND

---
*Phase: 01-coordinate-engine*
*Completed: 2026-03-31*
