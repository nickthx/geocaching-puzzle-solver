# Phase 3: Encodings and Remaining Ciphers - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-31
**Phase:** 03-encodings-and-remaining-ciphers
**Areas discussed:** Lookup tables, Bidirectional conversion UI

---

## Lookup Tables — Embedded vs External

| Option | Description | Selected |
|--------|-------------|----------|
| Embedded Python dicts (Recommended) | Define tables as constants in the .py file (e.g., PERIODIC_TABLE = {'H': 1, 'He': 2, ...}). Simpler, no file I/O, follows cipher_solver.py pattern (ENGLISH_FREQ, MORSE_TABLE embedded). Single-file deployment. | ✓ |
| External CSV/JSON files | Load from data/periodic-table.csv, data/nato-alphabet.json, etc. More maintainable for large tables, easier to update element names, but adds file dependency and I/O overhead. | |

**User's choice:** Embedded Python dicts (Recommended)

**Notes:** Follows established pattern from cipher_solver.py where ENGLISH_FREQ and MORSE_TABLE are embedded as module-level constants. Keeps deployment simple (single .py file, no data directory dependencies).

---

## Bidirectional Conversion UI

### Question 1: Direction specification

| Option | Description | Selected |
|--------|-------------|----------|
| Auto-detect direction (Recommended) | Input pattern determines operation: '01001000' looks like binary → decode to ASCII. 'HELLO' looks like text → encode options. Smart and user-friendly like dCode.fr does it. | |
| Explicit --encode/--decode flags | User specifies direction: --encode ascii hex 'HELLO' or --decode hex ascii '48454C4C4F'. Unambiguous but more typing. Similar to base64 -d flag pattern. | ✓ |
| Separate subcommands per format | number_converter.py binary-to-ascii vs ascii-to-binary as distinct commands. Most explicit but verbose CLI with many subcommands. | |

**User's choice:** Explicit --encode/--decode flags

**Notes:** Chosen for clarity and unambiguous interface. Pattern: `number_converter.py <format1> <format2> --encode <input>` or `--decode <input>`.

### Question 2: Multi-step conversion support

| Option | Description | Selected |
|--------|-------------|----------|
| Single-step only (Recommended) | Each call does one conversion. Chain via shell pipes: `converter encode ascii hex 'TEST' \| converter encode hex base64`. Simple tool, composable in bash. Follows Unix philosophy. | ✓ |
| Built-in chaining | Support `converter chain ascii hex base64 'TEST'` for multi-step conversions. Convenient but adds complexity and isn't needed for Phase 3 (Phase 5 handles multi-layer decoding). | |

**User's choice:** Single-step only (Recommended)

**Notes:** Keeps tool focused and composable. Multi-step encoding chains can use shell pipes. Phase 5 (Intelligence Layer) will handle automatic multi-layer decoding detection.

---

## Claude's Discretion

- Subcommand naming conventions (e.g., `pigpen` vs `masonic`, `t9` vs `phone-keypad`)
- JSON output structure for new decoders
- Error handling patterns
- Argument validation approach
- Test organization strategy
- Lookup table organization within code files

## Deferred Ideas

None — discussion stayed within Phase 3 scope.

Note for v2: Consider refactoring cipher_solver.py into a package structure when file exceeds 1500 lines or when adding 10+ additional ciphers.
