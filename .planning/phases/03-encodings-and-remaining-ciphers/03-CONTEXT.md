# Phase 3: Encodings and Remaining Ciphers - Context

**Gathered:** 2026-03-31
**Status:** Ready for planning

<domain>
## Phase Boundary

Build two complementary decoding tools that bring puzzle coverage from ~57% to ~85%:

1. **`number_converter.py`** — Bidirectional encoding conversions (ASCII ↔ binary ↔ hex ↔ octal ↔ Base64 ↔ Roman numerals) plus specialty decoders (Phone Keypad/T9, Periodic Table elements, Word Value/Gematria, Semaphore, NATO Phonetic)

2. **Extended `cipher_solver.py`** — Add 5 new cipher subcommands (Pigpen, Bacon, Rail Fence, Playfair, Braille) to the existing 6 from Phase 2

Both tools follow the established CLI + JSON output pattern from Phases 1-2.

</domain>

<decisions>
## Implementation Decisions

### Lookup Table Storage
- **D-01:** Embed lookup tables as Python dict constants in the .py file (PERIODIC_TABLE, NATO_ALPHABET, PHONE_KEYPAD, etc.)
- **D-02:** Follow cipher_solver.py pattern — ENGLISH_FREQ and MORSE_TABLE are already embedded; keep all reference data co-located with code
- **D-03:** Single-file deployment — no external CSV/JSON dependencies to manage

### Bidirectional Conversion Interface
- **D-04:** Explicit `--encode` / `--decode` flags to specify direction
- **D-05:** CLI pattern: `number_converter.py <format1> <format2> --encode <input>` or `--decode <input>`
- **D-06:** Example: `number_converter.py ascii hex --encode "HELLO"` → outputs hex
- **D-07:** Example: `number_converter.py hex ascii --decode "48454C4C4F"` → outputs "HELLO"
- **D-08:** Single-step conversions only — no built-in chaining. Multi-step conversions use shell pipes or Phase 5 intelligence layer.

### Cipher Integration
- **D-09:** Extend cipher_solver.py with 5 new subcommands rather than creating a separate file
- **D-10:** Accept that cipher_solver.py will grow to ~1200 lines (from current 805)
- **D-11:** Keep all cipher decoders in one tool for user convenience (one command to remember, not two)
- **D-12:** File size guideline (500 lines) deferred as architectural decision for v2 refactor

### Claude's Discretion
- Exact CLI subcommand names (e.g., `pigpen` vs `masonic`, `t9` vs `phone-keypad`)
- JSON output structure for new decoders
- Error handling patterns
- Argument validation approach
- Test organization (extend test_cipher_solver.py or create test_number_converter.py)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements
- `.planning/REQUIREMENTS.md` — CIPH-07 through CIPH-11 (5 cipher types), ENCD-01 through ENCD-08 (8 encoding types) define the 13 requirements for this phase

### Prior Phase Patterns
- `.planning/phases/01-coordinate-engine/01-CONTEXT.md` — Established CLI + JSON output pattern
- `.planning/phases/02-core-ciphers/02-VERIFICATION.md` — cipher_solver.py structure at 805 lines with 6 subcommands (reference for extending)
- `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` — Existing implementation showing subcommand pattern, constant embedding (ENGLISH_FREQ, MORSE_TABLE), argparse structure

### Technology Stack
- `CLAUDE.md` §Technology Stack — stdlib-only constraint still applies (Pillow/requests come in Phase 4). Relevant modules: `base64`, `binascii`, `codecs`, `itertools`, `collections`, `string`, `re`, `json`, `argparse`
- `CLAUDE.md` §Technology Stack §Capability Map — Documents which stdlib modules handle which puzzle domains (Base64 via base64 module, hex via binascii, Caesar via codecs, etc.)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **cipher_solver.py** — 805-line reference implementation showing clean subcommand pattern via argparse add_subparsers()
- **ENGLISH_FREQ constant** — English letter frequency map embedded in cipher_solver.py (precedent for embedding lookup tables)
- **MORSE_TABLE constant** — 54-entry Morse code mapping embedded in cipher_solver.py (precedent for specialty decoder tables)
- **calculate_chi_squared() function** — Chi-squared scoring for English-likeness (may be useful for Rail Fence/Playfair key guessing)

### Established Patterns
- **Subcommand structure** — cipher_solver.py uses `_build_parser()` to create argparse subparsers; each cipher is a subcommand with its own args
- **JSON output** — All functions return dict, main() calls `json.dumps(output, indent=2, ensure_ascii=False)` and prints to stdout
- **Validation** — Input validation happens in decoder functions, not argparse (e.g., decode_morse() checks for empty input)
- **Help text** — Docstrings at module level show usage examples; argparse adds `--help` automatically

### Integration Points
- **cipher_solver.py extension** — Add 5 new subcommands using existing `_build_parser()` pattern
- **number_converter.py placement** — New file in `skills/geocaching-puzzle-solver/scripts/` alongside cipher_solver.py and coordinate_extractor.py
- **Test suite** — `tests/test_cipher_solver.py` extends to ~900 lines; `tests/test_number_converter.py` will be similar structure

</code_context>

<specifics>
## Specific Ideas

No specific requirements — open to standard approaches for:
- Subcommand naming conventions
- Error message formatting
- Lookup table organization within code
- Test coverage patterns

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

File size refactoring (splitting cipher_solver.py into a package) noted for v2 architectural consideration but not blocking v1 implementation.

</deferred>

---

*Phase: 03-encodings-and-remaining-ciphers*
*Context gathered: 2026-03-31*
