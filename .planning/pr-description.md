# Slim the geocaching-puzzle-solver skill: LLM-first, scripts only where they earn it

## TL;DR

Cuts 12 cipher/encoding decoders and the auto-orchestrator from the script layer because they duplicated capability the model already has, then degraded reasoning by routing it through subprocess. Keeps the four scripts that genuinely outperform the LLM: coordinate math, binary image analysis, hidden-HTML detection, and chi-squared frequency analysis.

**Net: -5,992 LOC (786 insertions, 6,778 deletions, 19 files changed). 142 tests passing.**

## Changes by Category

### Cuts (entire scripts removed)

- `scripts/cipher_solver.py` — 11 cipher decoders (Caesar, A1Z26, Atbash, Vigenere, Morse, Pigpen, Bacon, Rail Fence, Playfair, Braille, plus the now-extracted Frequency).
- `scripts/number_converter.py` — 8 encoding decoders (base64, binary/hex/octal, Roman, T9, periodic, gematria, semaphore, NATO).
- `scripts/puzzle_solver.py` — auto-orchestrator that ran the full cascade.
- `session-template.md` — unused planning template.
- Their three test files (`test_cipher_solver.py`, `test_number_converter.py`, `test_puzzle_solver.py`).

### Trims (scripts kept, scope narrowed)

- `scripts/html_extractor.py` — pruned to the `hidden` subcommand (zero-width chars, HTML comments, white-on-white text, hidden links). Page-acquisition responsibilities moved off-script: `web_fetch` for public pages, paste for Premium-only.
- `scripts/image_analyzer.py` — folded the standalone `dimensions` subcommand into `exif`, since callers always wanted both anyway.

### Rewrites (documentation reset to match the new shape)

- `SKILL.md` — replaced with a 40-line LLM-first set of instructions: decode in-context, reach for a script only when the binary/hidden/coordinate use case applies.
- `README.md` — installation, supported types, architecture table, known limits.
- `puzzle-types.md` — 178 → 68 lines. Recognition cheat-sheet only: signals + geocaching tells per type. No CLI invocations.
- `tools.md` — 424 → 70 lines. CLI reference for the four surviving scripts only.

### Adds

- `scripts/frequency_analyzer.py` — extracted standalone so the one chi-squared use case the LLM cannot do reliably is still available.
- `tests/test_frequency_analyzer.py` — coverage for the extracted script.
- `.planning/refactor-inventory.md` and `.planning/refactor-summary.md` — kept-vs-cut audit and rationale.

## Test Status

```
$ python -m pytest tests/ -v
... 142 passed, 4 subtests passed in 4.73s
```

`python -m py_compile` clean across all four surviving scripts. Each script's `--help` output matches the subcommands documented in `tools.md`.

## How to Review

1. **Start with `skills/geocaching-puzzle-solver/SKILL.md` (40 lines).** This is the highest-leverage file in the diff — it's the entry point Claude actually reads. If the new approach makes sense to you here, the rest of the changes will follow naturally. If it doesn't, the cuts won't either.
2. **Then read `puzzle-types.md` and `tools.md`** to confirm the recognition signals and the surviving CLI contract are accurate and complete.
3. **Skim the deletions.** Most of the -6,778 lines are wholesale removals of `cipher_solver.py`, `number_converter.py`, `puzzle_solver.py`, and their tests. The diff looks scary because of volume, but every cut decoder was an LLM-native operation that round-tripped through subprocess.
4. **Spot-check the kept scripts.** `coordinate_extractor.py` and `image_analyzer.py` are largely unchanged; `html_extractor.py` was trimmed to one subcommand; `frequency_analyzer.py` is freshly extracted from the old `cipher_solver.py` `frequency` path.
5. **Read `.planning/refactor-summary.md`** for the full rationale and the proposed A/B test plan if you want to validate the bet empirically before merge.

## Risks

- LLM in-context decoders may occasionally miss multi-layer chains the old orchestrator brute-forced through. Mitigation: SKILL.md tells the model to re-examine output for a second layer; the `web_fetch`+multimodal-vision path is more reliable for image-bearing puzzles than the previous auto-cascade ever was.
- Pigpen/Braille/Semaphore lose their script stubs. They were already image-only in practice, so multimodal vision was always doing the real work.

## Validation Plan

Run a basket of representative geocaching puzzles against `slim-skill` vs `main` with the skill loaded. Compare solve rates, step counts, time-to-solve, and failure modes. Details in `.planning/refactor-summary.md`.
