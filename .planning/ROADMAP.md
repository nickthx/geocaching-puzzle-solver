# Roadmap: Geocaching Puzzle Solver Skill

## Overview

This roadmap delivers a Claude Code skill that automates geocaching puzzle solving from URL to validated coordinates. The build follows a dependency-driven order: coordinate output formats stabilize first (Phase 1), then the decoding engines that produce coordinates (Phases 2-3), then input processing that feeds those engines (Phase 4), then the intelligence layer that orchestrates everything (Phase 5), then documentation and integration that packages it (Phases 6-7). Each phase delivers a testable, standalone capability.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: Coordinate Engine** - Build coordinate_extractor.py with parsing, conversion, validation, and formula substitution
- [ ] **Phase 2: Core Ciphers** - Build cipher_solver.py covering the top 5 ciphers (Caesar, A1Z26, Atbash, Vigenere, Morse) plus frequency analysis
- [ ] **Phase 3: Encodings and Remaining Ciphers** - Build number_converter.py and complete cipher_solver.py with remaining cipher and encoding support
- [x] **Phase 4: Page and Image Analysis** (2026-04-01) - Build html_extractor.py and image_analyzer.py for input processing
- [x] **Phase 5: Intelligence Layer** - Build multi-decoder orchestration, key guessing, and recursive decode chaining (completed 2026-04-02)
- [ ] **Phase 6: Skill Documentation** - Create SKILL.md, reference files, session template, and standardized output format
- [x] **Phase 7: Integration and Cleanup** - End-to-end testing, root CLAUDE.md cleanup, README (completed 2026-04-02)

## Phase Details

### Phase 1: Coordinate Engine
**Goal**: User can extract, convert, and validate geocaching coordinates from arbitrary text
**Depends on**: Nothing (first phase)
**Requirements**: CORD-01, CORD-02, CORD-03, CORD-04, CORD-05, CORD-06
**Success Criteria** (what must be TRUE):
  1. Running coordinate_extractor.py against text containing coordinates in DD, DDM, DMS, or decimal format extracts them correctly
  2. Running coordinate_extractor.py with a formula template and digit values produces valid substituted coordinates
  3. Running coordinate_extractor.py with invalid coordinates (minutes >= 60, impossible lat/lon) rejects them with clear error messages
  4. Running coordinate_extractor.py with posted coordinates and candidate coordinates reports whether the candidate is within the 2-mile geocaching radius
  5. Running coordinate_extractor.py with a checksum value validates or rejects the candidate coordinates against it
**Plans**: 2 plans

Plans:
- [x] 01-01-PLAN.md — Core coordinate parsing, conversion, and validation (CORD-01, CORD-02, CORD-03)
- [x] 01-02-PLAN.md — Formula substitution, proximity validation, and checksum verification (CORD-04, CORD-05, CORD-06)

### Phase 2: Core Ciphers
**Goal**: User can decode the five most common geocaching cipher types, covering roughly 57% of puzzles
**Depends on**: Phase 1
**Requirements**: CIPH-01, CIPH-02, CIPH-03, CIPH-04, CIPH-05, CIPH-06
**Success Criteria** (what must be TRUE):
  1. Running cipher_solver.py with cipher type "caesar" decodes all 25 ROT shifts and outputs ranked results
  2. Running cipher_solver.py with cipher type "a1z26" decodes standard, reversed, and offset letter-number mappings
  3. Running cipher_solver.py with cipher type "vigenere" and a key produces correct plaintext, and with no key attempts page-context keys
  4. Running cipher_solver.py with cipher type "morse" decodes input regardless of separator format (dot/dash, 0/1, dit/dah)
  5. Running cipher_solver.py with cipher type "frequency" against a monoalphabetic substitution produces candidate plaintext ranked by English letter frequency match
**Plans**: 3 plans

Plans:
- [x] 02-01-PLAN.md — Caesar/ROT-N, A1Z26, and Atbash decoders with chi-squared scoring (CIPH-01, CIPH-02, CIPH-03)
- [x] 02-02-PLAN.md — Vigenere and Morse code decoders (CIPH-04, CIPH-05)
- [x] 02-03-PLAN.md — Frequency analysis for monoalphabetic substitution ciphers (CIPH-06)

### Phase 3: Encodings and Remaining Ciphers
**Goal**: User can decode all v1 encoding systems and the remaining cipher types, covering roughly 85% of puzzles
**Depends on**: Phase 2
**Requirements**: CIPH-07, CIPH-08, CIPH-09, CIPH-10, CIPH-11, ENCD-01, ENCD-02, ENCD-03, ENCD-04, ENCD-05, ENCD-06, ENCD-07, ENCD-08
**Success Criteria** (what must be TRUE):
  1. Running number_converter.py converts bidirectionally between ASCII, binary, hex, octal, Base64, and Roman numerals
  2. Running number_converter.py decodes Phone Keypad/T9, Periodic Table elements, Word Value/Gematria, Semaphore, and NATO Phonetic inputs to letters
  3. Running cipher_solver.py decodes Pigpen, Bacon, Rail Fence, Playfair, and Braille ciphers given appropriate input
  4. All scripts accept CLI args and print clean JSON output to stdout
**Plans**: 3 plans

Plans:
- [x] 03-01-PLAN.md — Core numeric encodings: ASCII, binary, hex, octal, Base64, Roman numerals (ENCD-01, ENCD-02, ENCD-03)
- [x] 03-02-PLAN.md — Specialty decoders: T9, Periodic Table, Word Value, Semaphore, NATO (ENCD-04, ENCD-05, ENCD-06, ENCD-07, ENCD-08)
- [ ] 03-03-PLAN.md — Extended cipher subcommands: Pigpen, Bacon, Rail Fence, Playfair, Braille (CIPH-07, CIPH-08, CIPH-09, CIPH-10, CIPH-11)

### Phase 4: Page and Image Analysis
**Goal**: User can extract puzzle content from geocaching.com pages and analyze images for hidden data
**Depends on**: Phase 1
**Requirements**: PIPE-01, PIPE-02, PIPE-03, PIPE-04, PIPE-05, PIPE-07, IMAG-01, IMAG-02, IMAG-03, IMAG-04, IMAG-05, IMAG-06, IMAG-07, IMAG-08
**Success Criteria** (what must be TRUE):
  1. Running html_extractor.py against a geocaching.com page HTML file extracts title, GC code, difficulty/terrain, owner, description text, hint (auto-decrypted from ROT13), image URLs, and attributes
  2. Running html_extractor.py detects hidden HTML comments, white-on-white text, zero-width characters, and disguised hyperlinks in cache page source
  3. Running image_analyzer.py against an image extracts EXIF metadata including GPS coordinates, separates RGB channels, adjusts brightness/contrast, performs LSB extraction (PNG only), detects EOF-appended data, and diffs two images
  4. Running image_analyzer.py reports pixel color values as hex codes and image dimensions as potential coordinate sources
**Plans**: 3 plans

Plans:
- [x] 04-01-PLAN.md — html_extractor.py core: metadata, hint decryption, images, cipher clues, input modes (PIPE-01, PIPE-02, PIPE-04, PIPE-05)
- [x] 04-02-PLAN.md — html_extractor.py hidden content: comments, white-on-white, zero-width, disguised links (PIPE-03, PIPE-07)
- [x] 04-03-PLAN.md — image_analyzer.py: EXIF/GPS, pixels, channels, enhance, LSB, EOF, diff, dimensions (IMAG-01 through IMAG-08)

### Phase 5: Intelligence Layer
**Goal**: The skill can automatically attempt all decoders against unknown input and rank results by coordinate plausibility
**Depends on**: Phase 2, Phase 3, Phase 4
**Requirements**: INTL-01, INTL-02, INTL-03, INTL-04
**Success Criteria** (what must be TRUE):
  1. Given unknown ciphertext and page metadata, the skill runs all applicable decoders and returns a ranked list of candidate results scored by likelihood of containing valid coordinates
  2. The skill automatically extracts candidate keys from page context (title, owner name, bolded words, GC code) and tests them against keyed ciphers (Vigenere, Playfair)
  3. The skill detects multi-layer encoding and recursively decodes up to 5 layers deep (e.g., Base64 then ROT13 then A1Z26 then coordinates)
  4. The skill produces a hypothesis list with confidence levels for puzzle type identification
**Plans**: 2 plans

Plans:
- [x] 05-01-PLAN.md — Decoder orchestration, composite scoring, key extraction, hypothesis output (INTL-01, INTL-02, INTL-04)
- [x] 05-02-PLAN.md — Recursive multi-layer decode chaining and integration tests (INTL-03)

### Phase 6: Skill Documentation
**Goal**: The skill folder contains all reference files needed for Claude to execute the full solve workflow without external instructions
**Depends on**: Phase 5
**Requirements**: DOCS-01, DOCS-02, DOCS-03, DOCS-04, DOCS-05, DOCS-06, PIPE-06
**Success Criteria** (what must be TRUE):
  1. SKILL.md instructs Claude through a 5-phase workflow (Recon, Identify, Solve, Validate, Report) with clear decision points and script invocations
  2. puzzle-types.md documents all supported cipher/encoding types with identification signals, solving approach, tool references, and common gotchas
  3. tools.md catalogs every Python script with its CLI interface, accepted arguments, output format, and example invocations
  4. session-template.md provides a working document that tracks solve progress and produces a standardized output block (cache name, GC code, puzzle type, method, coordinates, Google Maps link, confidence)
  5. README.md documents how to invoke the skill, example prompts, and known limitations
  6. SKILL.md documents the browser-first input workflow (Claude reads authenticated pages in Chrome, saves HTML, invokes html_extractor.py --file) with paste/file fallback when browser is unavailable
**Plans**: 2 plans

Plans:
- [x] 06-01-PLAN.md — SKILL.md master workflow, puzzle-types.md reference, tools.md CLI catalog (DOCS-01, DOCS-02, DOCS-03, DOCS-06, PIPE-06)
- [x] 06-02-PLAN.md — session-template.md solve tracker and README.md human documentation (DOCS-04, DOCS-05, DOCS-06)

### Phase 7: Integration and Cleanup
**Goal**: The skill works end-to-end on real puzzles and replaces the inline CLAUDE.md puzzle instructions
**Depends on**: Phase 6
**Requirements**: DOCS-07
**Success Criteria** (what must be TRUE):
  1. The skill successfully solves at least 3 different puzzle types end-to-end (substitution cipher, encoding, image-based) starting from raw page content and producing validated coordinates
  2. The root CLAUDE.md puzzle-solving instructions are replaced with a reference to the skill folder
  3. All scripts run without errors on Windows with Python 3.13+, Pillow, and requests installed
**Plans**: 2 plans

Plans:
- [x] 07-01-PLAN.md — End-to-end integration testing: script execution, 3 puzzle type workflows, Windows compatibility (DOCS-07)
- [x] 07-02-PLAN.md — CLAUDE.md skill reference: add Geocaching Puzzle Solving section with trigger, prompts, home coordinates (DOCS-07)

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7
Note: Phases 2-3 and Phase 4 can be parallelized (Phase 4 depends on Phase 1 only, not Phase 2-3).

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Coordinate Engine | 2/2 | Complete | 2026-03-31 |
| 2. Core Ciphers | 0/3 | Planning complete | - |
| 3. Encodings and Remaining Ciphers | 1/3 | In Progress|  |
| 4. Page and Image Analysis | 2/3 | In Progress|  |
| 5. Intelligence Layer | 0/2 | Complete    | 2026-04-02 |
| 6. Skill Documentation | 0/2 | Planning complete | - |
| 7. Integration and Cleanup | 2/2 | Complete   | 2026-04-02 |
