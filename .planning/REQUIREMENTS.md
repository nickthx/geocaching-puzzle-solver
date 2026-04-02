# Requirements: Geocaching Puzzle Solver Skill

**Defined:** 2026-03-31
**Core Value:** Given a geocaching puzzle URL, Claude Code can identify the puzzle type and produce valid final coordinates without human hand-holding for straightforward ciphers and substitution puzzles.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### Pipeline & Page Analysis

- [x] **PIPE-01**: Skill extracts puzzle description text, title, GC code, difficulty/terrain, owner name, and attributes from a geocaching.com page via browser automation
- [x] **PIPE-02**: Skill decrypts ROT13 hint automatically as first analysis step
- [x] **PIPE-03**: Skill detects hidden content in HTML source (comments, white-on-white text, zero-width characters)
- [x] **PIPE-04**: Skill extracts all image URLs from the cache page for downstream analysis
- [x] **PIPE-05**: Skill analyzes title and GC code for cipher clues (anagrams, cipher name references, thematic hints)
- [x] **PIPE-06**: Skill supports browser-first input mode (Claude in Chrome reads authenticated pages) with paste/file fallback when browser fails
- [x] **PIPE-07**: Skill detects hidden hyperlinks disguised as plain text or images

### Core Cipher Suite

- [x] **CIPH-01**: Solver decodes Caesar/ROT-N for all 25 shifts including ROT5, ROT13, ROT18, ROT47 variants
- [x] **CIPH-02**: Solver decodes A1Z26 (letter-number) including reversed (A=26) and offset variants
- [x] **CIPH-03**: Solver decodes Atbash (reverse alphabet substitution)
- [x] **CIPH-04**: Solver decodes Vigenere with support for key guessing from page context (title, owner, bolded words)
- [x] **CIPH-05**: Solver decodes Morse code from multiple input formats (./-, 0/1, dit/dah, word separators)
- [x] **CIPH-06**: Solver decodes generic substitution ciphers using frequency analysis
- [x] **CIPH-07**: Solver identifies and decodes Pigpen/Masonic cipher including Templar variants
- [x] **CIPH-08**: Solver decodes Bacon cipher by detecting two-typeface patterns (bold/italic/font differences)
- [x] **CIPH-09**: Solver decodes Rail Fence transposition trying 2-10 rails automatically
- [x] **CIPH-10**: Solver decodes Playfair cipher with keyword guessing from page context
- [x] **CIPH-11**: Solver decodes Braille from dot patterns and binary representation

### Encoding Suite

- [x] **ENCD-01**: Converter handles ASCII, binary (8-bit groups), hexadecimal, and octal bidirectionally
- [x] **ENCD-02**: Converter decodes Base64 (detecting = or == padding)
- [x] **ENCD-03**: Converter parses and generates Roman numerals
- [x] **ENCD-04**: Converter decodes Phone Keypad / T9 multi-tap encoding
- [x] **ENCD-05**: Converter maps Periodic Table element symbols and atomic numbers to letters
- [x] **ENCD-06**: Converter computes Word Value / Gematria sums (A=1...Z=26)
- [x] **ENCD-07**: Converter decodes Semaphore flag positions to letters
- [x] **ENCD-08**: Converter decodes NATO Phonetic Alphabet to letters

### Coordinate Handling

- [x] **CORD-01**: Extractor parses coordinates in DD, DDM (geocaching standard), DMS, and decimal formats from arbitrary text using regex
- [x] **CORD-02**: Extractor converts between DD, DDM, DMS, and decimal formats
- [x] **CORD-03**: Extractor validates minutes range (00.000-59.999) and rejects impossible coordinates
- [x] **CORD-04**: Extractor supports formula substitution (plugging solved digits into "N 40 0A.BCD W 083 0E.FGH" patterns)
- [x] **CORD-05**: Extractor validates proximity to posted cache coordinates (within 2-mile / 3.2 km rule) using Haversine distance
- [x] **CORD-06**: Extractor verifies coordinate digit-sum checksums when provided by the cache page

### Image Analysis

- [x] **IMAG-01**: Analyzer extracts EXIF metadata including GPS coordinates, author, description, comments, and date fields
- [x] **IMAG-02**: Analyzer extracts RGB color values at specified pixel locations and reports as hex codes
- [x] **IMAG-03**: Analyzer separates and saves individual R/G/B channels for inspection
- [x] **IMAG-04**: Analyzer adjusts brightness/contrast to reveal near-invisible text (white-on-white)
- [x] **IMAG-05**: Analyzer performs LSB (least significant bit) extraction on PNG images (skipping JPEGs which produce noise)
- [x] **IMAG-06**: Analyzer detects data appended after EOF markers in image files
- [x] **IMAG-07**: Analyzer diffs two images using XOR/subtract operations to reveal hidden content
- [x] **IMAG-08**: Analyzer reports image dimensions as potential coordinate digit sources

### Intelligence Layer

- [x] **INTL-01**: Skill runs all applicable decoders against input and ranks results by likelihood of containing valid coordinates
- [x] **INTL-02**: Skill automatically extracts candidate keys from page metadata (title, owner, bolded words, GC code) and tries them against keyed ciphers
- [x] **INTL-03**: Skill detects multi-layer encoding and recursively decodes (e.g., Base64 -> ROT13 -> coordinates)
- [x] **INTL-04**: Skill produces a ranked hypothesis list with confidence levels for puzzle type identification

### Documentation & Workflow

- [x] **DOCS-01**: SKILL.md master file instructs Claude Code through the 5-phase workflow (Recon, Identify, Solve, Validate, Report)
- [x] **DOCS-02**: puzzle-types.md documents all supported puzzle types with identification signals, solving approach, tools, and gotchas
- [x] **DOCS-03**: tools.md catalogs available bash commands, Python snippets, and external web tool references
- [x] **DOCS-04**: session-template.md provides a fill-in-the-blank working document for tracking solve progress
- [x] **DOCS-05**: README.md documents invocation, example prompts, and known limitations
- [x] **DOCS-06**: Every solve session ends with standardized output block (cache name, GC code, puzzle type, method, coordinates in DD/DM/DMS, Google Maps link, confidence rating, field notes)
- [x] **DOCS-07**: Root CLAUDE.md puzzle instructions are replaced by skill reference after skill is complete

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Extended Coordinate Intelligence

- **CORD-V2-01**: Plausibility checking via satellite imagery (flag coords in water, on highways, inside buildings)
- **CORD-V2-02**: GeoCheck/Certitude auto-validation via browser automation
- **CORD-V2-03**: What3Words address lookup and conversion
- **CORD-V2-04**: UTM, MGRS, Plus Codes, Maidenhead Locator format support

### Extended Puzzles

- **PUZZ-V2-01**: Audio puzzle flagging with Audacity workflow instructions
- **PUZZ-V2-02**: Wherigo cartridge 3/2 code decoding
- **PUZZ-V2-03**: Enigma machine simulation for D5 puzzles

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Full cipher library replication (255+ ciphers) | Top 11 ciphers cover ~85% of puzzles; for rare ciphers, defer to dCode/CacheSleuth via browser |
| Geocaching.com login/authentication | Against ToS; user is already logged in; browser-first handles this |
| Flash/SWF puzzle parsing | Legacy format, virtually extinct |
| Audio puzzle solving (spectrograms, SSTV, DTMF) | Requires scipy/librosa; heavy deps for ~1% of puzzles |
| Mobile app | GC Wizard dominates mobile; this tool's value is the desktop LLM pipeline |
| Automated cache logging | Crosses ethical lines in geocaching community |
| GUI/web interface | CLI scripts invoked by Claude Code; output is structured solve report |
| QR/Barcode scanning | Requires pyzbar + system zbar library; violates stdlib+Pillow+requests constraint; flag for manual handling |
| Brute-force hash cracking | Certitude/GeoCheck hashes are for validation, not reverse-engineering |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| CORD-01 | Phase 1: Coordinate Engine | Complete |
| CORD-02 | Phase 1: Coordinate Engine | Complete |
| CORD-03 | Phase 1: Coordinate Engine | Complete |
| CORD-04 | Phase 1: Coordinate Engine | Complete |
| CORD-05 | Phase 1: Coordinate Engine | Complete |
| CORD-06 | Phase 1: Coordinate Engine | Complete |
| CIPH-01 | Phase 2: Core Ciphers | Complete |
| CIPH-02 | Phase 2: Core Ciphers | Complete |
| CIPH-03 | Phase 2: Core Ciphers | Complete |
| CIPH-04 | Phase 2: Core Ciphers | Complete |
| CIPH-05 | Phase 2: Core Ciphers | Complete |
| CIPH-06 | Phase 2: Core Ciphers | Complete |
| CIPH-07 | Phase 3: Encodings and Remaining Ciphers | Complete |
| CIPH-08 | Phase 3: Encodings and Remaining Ciphers | Complete |
| CIPH-09 | Phase 3: Encodings and Remaining Ciphers | Complete |
| CIPH-10 | Phase 3: Encodings and Remaining Ciphers | Complete |
| CIPH-11 | Phase 3: Encodings and Remaining Ciphers | Complete |
| ENCD-01 | Phase 3: Encodings and Remaining Ciphers | Complete |
| ENCD-02 | Phase 3: Encodings and Remaining Ciphers | Complete |
| ENCD-03 | Phase 3: Encodings and Remaining Ciphers | Complete |
| ENCD-04 | Phase 3: Encodings and Remaining Ciphers | Complete |
| ENCD-05 | Phase 3: Encodings and Remaining Ciphers | Complete |
| ENCD-06 | Phase 3: Encodings and Remaining Ciphers | Complete |
| ENCD-07 | Phase 3: Encodings and Remaining Ciphers | Complete |
| ENCD-08 | Phase 3: Encodings and Remaining Ciphers | Complete |
| PIPE-01 | Phase 4: Page and Image Analysis | Complete |
| PIPE-02 | Phase 4: Page and Image Analysis | Complete |
| PIPE-03 | Phase 4: Page and Image Analysis | Complete |
| PIPE-04 | Phase 4: Page and Image Analysis | Complete |
| PIPE-05 | Phase 4: Page and Image Analysis | Complete |
| PIPE-06 | Phase 6: Skill Documentation | Complete |
| PIPE-07 | Phase 4: Page and Image Analysis | Complete |
| IMAG-01 | Phase 4: Page and Image Analysis | Complete |
| IMAG-02 | Phase 4: Page and Image Analysis | Complete |
| IMAG-03 | Phase 4: Page and Image Analysis | Complete |
| IMAG-04 | Phase 4: Page and Image Analysis | Complete |
| IMAG-05 | Phase 4: Page and Image Analysis | Complete |
| IMAG-06 | Phase 4: Page and Image Analysis | Complete |
| IMAG-07 | Phase 4: Page and Image Analysis | Complete |
| IMAG-08 | Phase 4: Page and Image Analysis | Complete |
| INTL-01 | Phase 5: Intelligence Layer | Complete |
| INTL-02 | Phase 5: Intelligence Layer | Complete |
| INTL-03 | Phase 5: Intelligence Layer | Complete |
| INTL-04 | Phase 5: Intelligence Layer | Complete |
| DOCS-01 | Phase 6: Skill Documentation | Complete |
| DOCS-02 | Phase 6: Skill Documentation | Complete |
| DOCS-03 | Phase 6: Skill Documentation | Complete |
| DOCS-04 | Phase 6: Skill Documentation | Complete |
| DOCS-05 | Phase 6: Skill Documentation | Complete |
| DOCS-06 | Phase 6: Skill Documentation | Complete |
| DOCS-07 | Phase 7: Integration and Cleanup | Complete |

**Coverage:**
- v1 requirements: 51 total
- Mapped to phases: 51
- Unmapped: 0

---
*Requirements defined: 2026-03-31*
*Last updated: 2026-03-31 after roadmap creation*
