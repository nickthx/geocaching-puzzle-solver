# Phase 1: Coordinate Engine - Context

**Gathered:** 2026-03-31
**Status:** Ready for planning

<domain>
## Phase Boundary

Build `coordinate_extractor.py` — a CLI tool that parses geocaching coordinates from arbitrary text, converts between DD/DDM/DMS/decimal formats, validates coordinate ranges and proximity, substitutes formula templates with solved values, and verifies digit-sum checksums. This is the foundational output module that all downstream cipher/encoding/image tools feed into.

</domain>

<decisions>
## Implementation Decisions

### Formula Syntax
- **D-01:** Support mixed variable representation — single uppercase letters (A, B, C) for simple substitution AND parenthesized math expressions like (A+B), (C*2), (D-1) within coordinate templates
- **D-02:** Variables have global scope — A=3 means A=3 everywhere in the formula (both lat and lon). This matches how virtually all geocaching puzzles work.
- **D-03:** Expression support: basic arithmetic (+, -, *, /) plus mod() function, with parentheses for grouping. No other math functions needed.
- **D-04:** Formula input via template string + JSON dict of variable values: `--template "N 40 0A.(B+C)CD" --values '{"A":3,"B":5,"C":2,"D":7}'`

### Parsing Strictness
- **D-05:** Generous parser with confidence scoring — accept degree symbols or not, spaces or no spaces around separators, N/S/E/W as prefix or suffix, missing leading zeros. If it looks like a coordinate, try to parse it. Report a confidence score (high for clean matches, lower for ambiguous input).
- **D-06:** Output all four formats simultaneously (DD, DDM, DMS, decimal) for every parsed coordinate, so the user always has what they need.
- **D-07:** When multiple coordinate-like patterns appear in text, return ALL matches. If posted coordinates are provided (via flag), automatically flag which match is the posted (fake) coords vs potential answers.
- **D-08:** Proximity check reports hard pass/fail AND exact distance (e.g., "2.3 miles — FAIL, 0.3 mi over limit"). Uses Haversine formula with 2-mile / 3.2 km threshold.

### Claude's Discretion
- Output format (JSON structure, field naming) — whatever makes downstream script consumption easiest
- CLI subcommand structure (parse/convert/validate/substitute as subcommands vs flags)
- Exact regex patterns for coordinate detection
- Error message formatting
- Checksum verification algorithm details (CORD-06)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements
- `.planning/REQUIREMENTS.md` — CORD-01 through CORD-06 define the six coordinate handling requirements for this phase
- `.planning/PROJECT.md` — Constraints section: stdlib-only, CLI interface, scripts accept input via CLI args and print clean output

### Technology Stack
- `CLAUDE.md` §Technology Stack — Pillow/requests NOT used in this phase (stdlib only). Relevant stdlib modules: `re`, `math`, `decimal`, `json`, `argparse`, `pathlib`. Coordinate conversion formulas documented in stack reference.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- None directly reusable. Existing `src/solve*.py` files are one-off puzzle solvers with no shared coordinate handling code.

### Established Patterns
- Existing scripts use simple `print()` output, not structured JSON. The new tool should establish the JSON output pattern that all future scripts follow.
- Existing scripts use stdlib only — consistent with Phase 1 constraint.

### Integration Points
- `coordinate_extractor.py` will be placed in `skills/geocaching-puzzle-solver/scripts/` (the skill folder, not `src/`)
- All downstream scripts (cipher_solver.py, number_converter.py, etc.) will pipe their decoded output through this tool for coordinate extraction
- The intelligence layer (Phase 5) will call this tool to validate candidate coordinates against posted coords

</code_context>

<specifics>
## Specific Ideas

No specific requirements — open to standard approaches for CLI structure and JSON output format.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 01-coordinate-engine*
*Context gathered: 2026-03-31*
