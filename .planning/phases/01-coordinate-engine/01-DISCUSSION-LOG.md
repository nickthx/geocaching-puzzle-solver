# Phase 1: Coordinate Engine - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-31
**Phase:** 01-coordinate-engine
**Areas discussed:** Formula syntax, Parsing strictness

---

## Formula Syntax

### Variable Representation

| Option | Description | Selected |
|--------|-------------|----------|
| Single letters | N 40 0A.BCD — matches geocaching.com display. Each unique letter = one unknown digit (0-9). | |
| Bracketed names | N 40 0[A].[B][C][D] — explicit delimiters, avoids ambiguity with N/S/E/W | |
| Mixed (letters + expressions) | Support both single letters AND simple math expressions like (A+B) within templates | ✓ |

**User's choice:** Mixed (letters + expressions)
**Notes:** Covers both simple substitution and expression-based puzzles in one syntax.

### Variable Scope

| Option | Description | Selected |
|--------|-------------|----------|
| Global scope | A=3 means A=3 everywhere in the formula. How virtually all geocaching puzzles work. | ✓ |
| Per-coordinate scope | A could mean different values in N and W parts. Very rare. | |

**User's choice:** Global scope (Recommended)

### Expression Complexity

| Option | Description | Selected |
|--------|-------------|----------|
| Basic arithmetic | +, -, *, / and parentheses. Covers ~95% of formula puzzles. | |
| Full eval with functions | Also sqrt(), mod(), abs(), min(), max(). Rare puzzles use these. | |
| Arithmetic + modulo only | Basic arithmetic plus mod(). Modulo comes up in checksum formulas fairly often. | ✓ |

**User's choice:** Arithmetic + modulo only
**Notes:** Modulo is common in checksum-style puzzles, so it's worth including beyond basic arithmetic.

### Formula Input Method

| Option | Description | Selected |
|--------|-------------|----------|
| Template + values dict | --template + --values JSON dict | ✓ |
| Template + positional values | --template + key=value pairs | |
| Both formats accepted | Accept either JSON dict or key=value pairs | |

**User's choice:** Template + values dict (Recommended)

---

## Parsing Strictness

### Format Tolerance

| Option | Description | Selected |
|--------|-------------|----------|
| Generous | Accept any reasonable variation. If it looks like a coordinate, try to parse it. | |
| Strict per format | Each format has a strict regex. Input must match exactly. | |
| Generous + confidence | Try to parse anything, but report a confidence score for each match. | ✓ |

**User's choice:** Generous + confidence

### Canonical Output Format

| Option | Description | Selected |
|--------|-------------|----------|
| DDM / geocaching standard | N 40° 26.767 W 083° 45.123 — the geocaching.com format | |
| All formats simultaneously | Always output DD, DDM, DMS, and decimal together | ✓ |
| Configurable default | Flag to set preferred output, default DDM | |

**User's choice:** All formats simultaneously

### Multi-Match Handling

| Option | Description | Selected |
|--------|-------------|----------|
| Return all matches | Extract every coordinate-like pattern, each with confidence and position | |
| Return best match only | Pick highest-confidence match | |
| Return all, flag posted coords | Return all matches and auto-flag posted (fake) coordinates if provided | ✓ |

**User's choice:** Return all, flag posted coords

### Proximity Reporting

| Option | Description | Selected |
|--------|-------------|----------|
| Hard pass/fail + distance | Report pass/fail AND exact distance. Shows how far off if it fails. | ✓ |
| Strict pass/fail only | Just within 2 miles or not. | |
| Graduated zones | Green/Yellow/Red zones for proximity confidence. | |

**User's choice:** Hard pass/fail + distance (Recommended)

---

## Claude's Discretion

- Output JSON structure and field naming
- CLI subcommand structure
- Exact regex patterns
- Error message formatting
- Checksum verification details

## Deferred Ideas

None — discussion stayed within phase scope.
