---
phase: 02-core-ciphers
plan: 02
subsystem: ciphers
tags: [vigenere, morse, polyalphabetic, decoder, chi-squared, normalization]

# Dependency graph
requires:
  - phase: 02-core-ciphers/01
    provides: "cipher_solver.py with Caesar, A1Z26, Atbash decoders and chi-squared scoring"
provides:
  - "Vigenere polyalphabetic cipher decoder with known-key and try-keys ranking"
  - "Morse code decoder with dit/dah, binary, unicode dash normalization"
  - "Morse separator detection (slash, pipe) with ambiguous separator warning"
affects: [02-core-ciphers/03, 04-html-extraction, puzzle-type-identification]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Vigenere key-index-advances-only-on-alpha pattern for non-alpha passthrough"
    - "Input normalization layer before decode (normalize_morse -> decode_morse)"
    - "Try-keys pattern: decode with each candidate, rank by chi-squared ascending"
    - "Ambiguous result detection: return dict with warning instead of plain string"

key-files:
  created: []
  modified:
    - "skills/geocaching-puzzle-solver/scripts/cipher_solver.py"
    - "tests/test_cipher_solver.py"

key-decisions:
  - "Vigenere decode_vigenere() accepts either key or try_keys parameter, not both -- clean API"
  - "Morse normalize_morse() is a separate public function for testability and reuse"
  - "Ambiguous Morse result returns dict with warning field rather than raising exception"
  - "MORSE_TABLE uses code->letter mapping (not letter->code) for direct lookup during decode"

patterns-established:
  - "TDD RED-GREEN commit pattern: separate failing-test commit then implementation commit"
  - "Normalization-before-decode pattern for input flexibility"
  - "Warning dict return type for ambiguous results instead of exceptions"

requirements-completed: [CIPH-04, CIPH-05]

# Metrics
duration: 8min
completed: 2026-03-31
---

# Phase 02 Plan 02: Vigenere and Morse Decoders Summary

**Vigenere polyalphabetic decoder with known-key/try-keys ranking and Morse code decoder with dit/dah/binary normalization and separator detection**

## Performance

- **Duration:** 8 min
- **Started:** 2026-03-31T20:47:15Z
- **Completed:** 2026-03-31T20:55:49Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- Vigenere decoder handles known key with case preservation, non-alpha passthrough, and key-advances-only-on-alpha
- Vigenere try-keys mode tests multiple candidate keys and ranks by chi-squared score
- Morse decoder handles standard dot/dash, dit/dah word forms, binary 0/1, and unicode dash variants
- Morse separator detection for / and | word separators with ambiguous separator warning
- MORSE_TABLE covers all 26 letters and 10 digits
- Both CLI subcommands replace placeholders with working implementations
- Full regression: 124 tests pass (63 cipher + 61 coordinate)

## Task Commits

Each task was committed atomically:

1. **Task 1: Vigenere decoder** - TDD RED-GREEN
   - `06bc230` (test: add failing Vigenere tests - RED phase)
   - `7453c35` (feat: implement Vigenere decoder with known-key and try-keys)

2. **Task 2: Morse code decoder** - TDD RED-GREEN
   - `7fc0cab` (test: add failing Morse code tests - RED phase)
   - `8b57df2` (feat: implement Morse code decoder with normalization and separator detection)

## Files Created/Modified

- `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` - Extended with decode_vigenere(), _vigenere_decode_with_key(), MORSE_TABLE, normalize_morse(), decode_morse(), and updated CLI subcommands
- `tests/test_cipher_solver.py` - Extended with TestVigenere (13 tests) and TestMorse (14 tests), total 63 tests

## Decisions Made

- **Vigenere API design:** decode_vigenere() accepts either `key` (returns string) or `try_keys` (returns ranked list). Mutually exclusive parameters for a clean interface.
- **Morse normalization as public function:** normalize_morse() is exported and separately testable, enabling reuse by other decoders.
- **Ambiguous result handling:** When Morse decode has >10% unknown characters, return a dict with `warning: "ambiguous_separators"` rather than raising an exception, keeping the API JSON-friendly.
- **MORSE_TABLE direction:** Morse code-to-letter mapping (not letter-to-code) since decoding is the primary use case.

## Deviations from Plan

None - plan executed exactly as written.

## Known Stubs

- `cipher_solver.py` line 601/722: `frequency` subcommand remains a placeholder ("not yet implemented"). This is intentional -- CIPH-06 (frequency analysis) is scheduled for Plan 03 of this phase.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Five core ciphers now operational: Caesar, A1Z26, Atbash, Vigenere, Morse
- Together these cover approximately 57% of geocaching mystery puzzles
- Plan 03 (frequency analysis for generic substitution ciphers, CIPH-06) is the remaining plan in this phase
- cipher_solver.py is at 728 lines, exceeding the 500-line CLAUDE.md guideline; Plan 03 should consider refactoring into a cipher package if more code is needed

## Self-Check: PASSED

- All files exist: cipher_solver.py, test_cipher_solver.py, 02-02-SUMMARY.md
- All commits verified: 06bc230, 7453c35, 7fc0cab, 8b57df2
- All key functions present: decode_vigenere, decode_morse, normalize_morse, MORSE_TABLE
- All test classes present: TestVigenere (13 tests), TestMorse (14 tests)
- Full regression: 124 tests passing

---
*Phase: 02-core-ciphers*
*Completed: 2026-03-31*
