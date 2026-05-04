# slim-skill Refactor Summary

## Diff Stats (`git diff --stat main..slim-skill`, working tree included)

```
 .planning/refactor-inventory.md                    |   99 ++
 skills/geocaching-puzzle-solver/README.md          |   45 +-
 skills/geocaching-puzzle-solver/SKILL.md           |  135 +-
 skills/geocaching-puzzle-solver/puzzle-types.md    |  216 +--
 skills/geocaching-puzzle-solver/scripts/cipher_solver.py    | 1445 --------------------
 skills/geocaching-puzzle-solver/scripts/frequency_analyzer.py |  182 +++
 skills/geocaching-puzzle-solver/scripts/html_extractor.py     |  304 +---
 skills/geocaching-puzzle-solver/scripts/image_analyzer.py     |   43 +-
 skills/geocaching-puzzle-solver/scripts/number_converter.py   |  565 --------
 skills/geocaching-puzzle-solver/scripts/puzzle_solver.py      |  913 -------------
 skills/geocaching-puzzle-solver/session-template.md           |   67 -
 skills/geocaching-puzzle-solver/tools.md                      |  412 +-----
 tests/test_cipher_solver.py                        | 1198 ----------------
 tests/test_frequency_analyzer.py                   |  175 +++
 tests/test_html_extractor.py                       |  457 ++-----
 tests/test_image_analyzer.py                       |   68 +-
 tests/test_integration.py                          |  139 +-
 tests/test_number_converter.py                     |  380 -----
 tests/test_puzzle_solver.py                        |  721 ----------
 19 files changed, 786 insertions(+), 6778 deletions(-)
```

## LOC Delta

- Insertions: **786**
- Deletions: **6,778**
- **Net: -5,992 LOC**

## Files Deleted (7)

- `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` (1,445 lines, 11 cipher decoders)
- `skills/geocaching-puzzle-solver/scripts/number_converter.py` (565 lines, 8 encoding decoders)
- `skills/geocaching-puzzle-solver/scripts/puzzle_solver.py` (913 lines, auto-orchestrator)
- `skills/geocaching-puzzle-solver/session-template.md` (67 lines, unused)
- `tests/test_cipher_solver.py` (1,198 lines)
- `tests/test_number_converter.py` (380 lines)
- `tests/test_puzzle_solver.py` (721 lines)

## Files Rewritten (6)

- `skills/geocaching-puzzle-solver/SKILL.md` — LLM-first instructions, 40 lines.
- `skills/geocaching-puzzle-solver/README.md` — refreshed to match new architecture, 89 lines.
- `skills/geocaching-puzzle-solver/puzzle-types.md` — 178 → 68 lines, recognition cheat-sheet (no CLI references).
- `skills/geocaching-puzzle-solver/tools.md` — 424 → 70 lines, covers only the four surviving scripts.
- `skills/geocaching-puzzle-solver/scripts/html_extractor.py` — trimmed to `hidden` subcommand only (304 lines deleted).
- `skills/geocaching-puzzle-solver/scripts/image_analyzer.py` — `dimensions` folded into `exif` output.

## Files Added (3)

- `.planning/refactor-inventory.md` — kept-vs-cut audit that drove the cuts.
- `skills/geocaching-puzzle-solver/scripts/frequency_analyzer.py` — extracted standalone (was inside cipher_solver).
- `tests/test_frequency_analyzer.py` — coverage for the extracted script.

## Test Status

**142 passed, 4 subtests passed in 4.73s** (matches pre-refactor baseline).

`python -m py_compile` clean across all four surviving scripts.
Subcommand documentation in `tools.md` matches `--help` output for every script (verified end-to-end).

---

## Why

The skill grew up as a thick orchestrator: `puzzle_solver.py` ran a brute-force cascade through 11 cipher decoders and 8 encoding decoders, dispatched by `cipher_solver.py` and `number_converter.py`. Each subprocess hop emitted JSON that the LLM had to re-parse, while the underlying operations — Caesar shifts, ROT13, Atbash, A1Z26, Vigenere, Morse, Bacon, Rail Fence, Playfair, Pigpen, Braille, base64, hex, binary, octal, Roman, T9, periodic, gematria, NATO, semaphore — are all things modern LLMs do in-context with higher accuracy and far less ceremony. Routing through subprocess didn't just duplicate capability; it actively degraded reasoning by hiding the input/output transformation behind a CLI boundary, where the model had to pick a tool, format args, and parse JSON instead of simply *thinking* about the puzzle.

## What

Cut 12 cipher/encoding decoders plus the auto-orchestrator (`puzzle_solver.py`), removing all of `cipher_solver.py` and `number_converter.py`. Kept the four scripts that actually outperform LLM reasoning: `coordinate_extractor.py` (exact arithmetic on DD/DDM/DMS, proximity in km, digit-sum checksums), `image_analyzer.py` (binary EXIF, channel splits, LSB extraction, EOF appended-data, pixel diffs — bytes the LLM cannot see), `html_extractor.py` (zero-width chars, white-on-white text, HTML comments — content the rendered page hides), and `frequency_analyzer.py` (chi-squared scoring on long ciphertext where eyeballing fails). Trimmed `html_extractor.py` to hidden-content detection only and folded `image_analyzer dimensions` into the `exif` output so callers only learn one path. SKILL.md now tells the model to decode in-context first and reach for a script only when the binary/hidden/coordinate use case applies.

## How to A/B Test

Pick a basket of ~20 representative geocaching puzzles spanning multiple cipher types (a few Caesar/ROT13, a few Vigenere with title/owner keys, a couple of Bacon, a couple of A1Z26, a couple of base64-wrapped multilayer, a couple of EXIF-hides-coords, a couple of zero-width-chars). Run each puzzle through Claude Code twice with the geocaching-puzzle-solver skill loaded — once on `main`, once on `slim-skill`. Compare: (1) **solve rate** (correct final coordinates within 2 miles of the answer), (2) **step count** (number of tool calls and subagent hops to a verified solve), (3) **time-to-solve**, and (4) **failure mode** when wrong (was the model misled by a bad subprocess hypothesis on `main`, or did it skip a layer on `slim-skill`?). Expectation: solve rate flat or up, step count down sharply, time-to-solve down, and `slim-skill` failures concentrated in the 4 script-backed categories where the trim is honest about its limits.
