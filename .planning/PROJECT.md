# Geocaching Puzzle Solver Skill

## What This Is

A Claude Code skill system at `/skills/geocaching-puzzle-solver/` that enables Claude Code to systematically solve geocaching mystery/puzzle caches when given a geocaching.com URL or pasted puzzle content. It replaces the existing inline CLAUDE.md puzzle instructions with a modular, script-backed workflow that identifies puzzle types, runs automated solvers, and produces validated final coordinates.

## Core Value

Given a geocaching puzzle URL, Claude Code can identify the puzzle type and produce valid final coordinates without human hand-holding for straightforward ciphers and substitution puzzles.

## Requirements

### Validated

- [x] **SKILL.md master instruction file** — Validated in Phase 6: Skill Documentation (5-phase autonomous workflow with YAML frontmatter, browser-first + fallback input modes)
- [x] **puzzle-types.md comprehensive reference** — Validated in Phase 6: Skill Documentation (all 16 decoder types with identification signals and solve strategies)
- [x] **tools.md CLI reference** — Validated in Phase 6: Skill Documentation (all 6 Python scripts with 35+ subcommands documented)
- [x] **session-template.md working document** — Validated in Phase 6: Skill Documentation (fill-in-the-blank tracker with standardized SOLVE REPORT block)
- [x] **Standardized solve report output format** — Validated in Phase 6: Skill Documentation (8-field output block in session-template.md)
- [x] **README.md with invocation instructions** — Validated in Phase 6: Skill Documentation (installation, example prompts, known limitations)
- [x] **Browser-first input mode** — Validated in Phase 6: Skill Documentation (documented in SKILL.md Phase 1 with paste/file fallback)

### Active

- [ ] cipher_solver.py handling ROT13, Caesar, Vigenere, Atbash, rail fence, Playfair, and more
- [ ] coordinate_extractor.py with regex for DD, DM, DMS, decimal formats plus validation
- [ ] image_analyzer.py for EXIF extraction, steganography hints, color pattern extraction, pixel math
- [ ] number_converter.py for ASCII, hex, binary, base64, octal, Roman numerals, phone keypad, Morse, A1Z26
- [ ] html_extractor.py to parse geocaching.com pages and extract puzzle content, images, hint, metadata
- [ ] Strip puzzle-solving instructions from root CLAUDE.md after skill is complete

### Out of Scope

- Flash-based legacy puzzles — cannot parse SWF content
- Puzzles requiring physical field work (e.g., multi-cache waypoint visits)
- Automated geocaching.com login/authentication — user must be logged in already
- Audio-based puzzle solving (spectrograms, SSTV, DTMF) — flag for manual handling
- Mobile app integration

## Context

- User is an active geocacher solving mystery/puzzle caches from any region worldwide
- Python 3 with Pillow and requests already installed on the system
- Claude in Chrome is available for browser automation; user stays logged into geocaching.com
- The existing project CLAUDE.md contains extensive but unstructured puzzle-solving instructions that will be replaced by this skill system
- Geocaching.com pages are login-walled; browser automation handles this since the user is authenticated
- Posted coordinates on puzzle caches are fake; the real coordinates must be extracted by solving the puzzle
- Final coordinates must be within 2 miles (3.2 km) of posted coordinates per geocaching.com rules
- Platform is Windows (paths use backslashes in system but scripts should be cross-platform)

## Constraints

- **Dependencies**: Python scripts limited to stdlib + requests + Pillow only
- **CLI interface**: All scripts accept input via CLI args and print clean output
- **Skill structure**: Must follow Claude Code skill folder conventions with SKILL.md as entry point
- **Browser fallback**: If browser automation fails (page blocked, extension issue), must gracefully fall back to paste/file input mode

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Replace CLAUDE.md puzzle instructions with skill | Modular skill system is maintainable and extensible; avoids bloated CLAUDE.md | — Pending |
| Browser-first input with paste fallback | User is already logged in; browser automation is the smoothest path | — Pending |
| stdlib + requests + Pillow only | Minimizes setup friction; covers 90% of image analysis needs | — Pending |
| Scripts as CLI tools (not importable library) | Simpler architecture; Claude Code invokes them via bash | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd:transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd:complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-02 after Phase 6: Skill Documentation completion*
