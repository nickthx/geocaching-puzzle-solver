# Project Research Summary

**Project:** Geocaching Puzzle Solver Skill
**Domain:** Claude Code skill -- automated cipher/puzzle solving for geocaching mystery caches
**Researched:** 2026-03-31
**Confidence:** HIGH

## Executive Summary

This project builds a Claude Code skill that automates the end-to-end workflow for solving geocaching mystery/puzzle caches. The competitive landscape (Geocaching Toolbox, CacheSleuth, dCode, GC Wizard, Mystery Toolbox) consists entirely of manual toolboxes -- every existing tool requires the geocacher to identify the cipher type, pick the right tool, and provide parameters. No tool chains reconnaissance, identification, decoding, and coordinate validation into a single pipeline. This is the gap. The recommended approach is a skill at `.claude/skills/geocaching-puzzle-solver/` with Claude as the stateful orchestrator and standalone Python CLI scripts as stateless decode/analysis tools. The stack is intentionally minimal: Python 3.13+, Pillow 12.1.1, requests 2.33.0, and the standard library. This covers ~95% of puzzle types with only two pip-installable dependencies.

The architecture follows the documented Claude Code skill pattern: SKILL.md as the entry point, reference files loaded on demand for progressive disclosure, and five standalone scripts (html_extractor, cipher_solver, number_converter, image_analyzer, coordinate_extractor) that accept CLI args and output JSON to stdout. Claude decides execution order based on what it discovers -- the workflow is a guide, not a rigid state machine. This is critical because geocaching puzzles are wildly diverse: a puzzle where the title says "ROT13" should skip identification, while a multi-layer Base64-to-ROT13-to-A1Z26 puzzle needs recursive decode passes.

The top risks are cipher ambiguity on short ciphertext (same input decodes validly under multiple ciphers), fragile geocaching.com page access (login-walled, structure changes without notice), and coordinate validation that passes syntactically correct but semantically wrong results (minutes >= 60, wrong hemisphere, coordinates in a lake). All three are mitigated by architectural decisions already in the design: multi-decode ranking with page-context weighting, browser-first input with paste fallback (no login system), and layered coordinate validation (format, range, hemisphere, distance, plausibility).

## Key Findings

### Recommended Stack

The stack is deliberately constrained to minimize setup friction. Two pip packages plus the standard library cover the entire puzzle-solving domain.

**Core technologies:**
- **Python 3.13.12+**: Runtime -- stable maintenance release through Oct 2029, full Pillow/requests compatibility. The `imghdr` module removal (PEP 594) is the only breaking change that affects us; use `Image.open(f).format` instead.
- **Pillow 12.1.1**: Image analysis -- EXIF/GPS extraction via `getexif().get_ifd(0x8825)`, pixel manipulation via `PixelAccess`, channel separation, LSB steganography detection, brightness/contrast enhancement. Use `ImageMath.lambda_eval()` not the removed `ImageMath.eval()`.
- **requests 2.33.0**: HTTP client -- cache page fetching, image downloading, GeoCheck validation. Only for non-authenticated pages; authenticated pages use browser-first approach.
- **Python stdlib**: Covers all cipher implementations (codecs for ROT13, string/ord/chr for substitution ciphers, base64 for encoding, re for coordinate extraction, html.parser for page parsing, math for Haversine distance, itertools for brute-force, collections.Counter for frequency analysis).

**Critical version notes:**
- Pillow 12.x removed `ImageMath.eval()` and deprecated `getdata()` -- use `lambda_eval()` and `get_flattened_data()`.
- requests 2.33.0 dropped Python 3.9 support; requires 3.10+.
- Never use `getpixel()`/`putpixel()` in loops; use `image.load()` for PixelAccess.

### Expected Features

**Must have (table stakes):**
- Top 11 ciphers: Caesar/ROT-N, A1Z26, Atbash, Vigenere, Morse, generic substitution, Pigpen, Bacon, Rail Fence, Playfair, Braille
- Essential encodings: ASCII/Binary/Hex/Octal, Base64, Roman Numerals, Phone Keypad, Periodic Table, Word Value
- Coordinate handling: DDM/DD/DMS parsing, conversion, validation (minutes < 60, 2-mile radius), formula substitution
- Page analysis: HTML extraction, ROT13 hint decryption, hidden text detection, image extraction
- Image analysis: EXIF/GPS extraction, color value extraction, channel separation, brightness/contrast enhancement

**Should have (differentiators -- no existing tool has these):**
- End-to-end automated solve pipeline (recon through validation)
- Automatic cipher identification with coordinate-aware scoring
- Contextual key guessing from page metadata (title, owner, bolded words as Vigenere keys)
- Multi-layer decode chaining (recursive decode passes)
- LLM-native advantages: natural language puzzle interpretation, trivia solving, visual cipher recognition

**Defer (v2+):**
- Plausibility checking via map/satellite imagery
- GeoCheck/Certitude auto-validation
- Wherigo analysis
- What3Words lookup
- Enigma simulation

**Coverage projections:** Phase 1 covers ~57% of puzzles, Phase 2 reaches ~85%, Phase 3 reaches ~95%.

### Architecture Approach

A Claude Code skill where SKILL.md teaches the workflow and Claude orchestrates five standalone Python CLI scripts. Scripts are stateless (no shared state, no imports between scripts), communicate via JSON stdout, and Claude is the intelligent router that decides execution order, loops, and fallbacks. Reference files (puzzle-types.md, coordinate-formats.md, tools-catalog.md) are loaded on demand, not at activation, keeping context window usage efficient.

**Major components:**
1. **SKILL.md** -- Entry point and orchestration workflow; defines 5 phases (Recon, Identify, Solve, Validate, Report) as a guide, not a rigid pipeline
2. **scripts/html_extractor.py** -- Parses geocaching.com page HTML for description, hint, images, metadata, hidden content (requires requests)
3. **scripts/cipher_solver.py** -- Decodes ciphers given explicit type and parameters; covers all table-stakes ciphers (stdlib only)
4. **scripts/number_converter.py** -- Converts between encoding systems: binary, hex, ASCII, Base64, A1Z26, Morse, etc. (stdlib only)
5. **scripts/image_analyzer.py** -- EXIF extraction, channel separation, LSB detection, brightness enhancement, EOF data detection (requires Pillow)
6. **scripts/coordinate_extractor.py** -- Finds coordinate patterns in text, validates format/range/distance, converts between DD/DDM/DMS (stdlib only)
7. **references/** -- Progressive-disclosure reference files loaded by Claude on demand during specific phases
8. **templates/session-template.md** -- Working document Claude fills in as solve progresses; becomes the user-facing solve report

### Critical Pitfalls

1. **Cipher ambiguity on short ciphertext** -- Same input decodes validly under multiple ciphers (e.g., `14 15 18 20 8` = A1Z26, ASCII offsets, Polybius pairs). Mitigate: never auto-select a single cipher; score all candidates with page-context weighting and coordinate plausibility checks. Build multi-decode mode from day one.

2. **Geocaching.com page access fragility** -- Login walls, CAPTCHA, structural changes (February 2026 dashboard retirement broke scrapers). Mitigate: browser-first input model (user is logged in, Claude reads via Chrome); paste/file as equal first-class fallback; no login/auth system; semantic HTML extraction not CSS-class-dependent selectors.

3. **Coordinate validation passing invalid results** -- Minutes >= 60, wrong hemisphere, coordinates in water. Mitigate: layered validation in strict order (format -> range -> hemisphere -> distance -> plausibility); parse to canonical decimal degrees immediately; separate parsers for DD/DDM/DMS.

4. **Vigenere key not found** -- Ciphertext too short for frequency analysis; key is hidden in page context. Mitigate: extract candidate keys from title, owner, bolded words, image filenames, HTML comments BEFORE attempting frequency-based cracking; flag low confidence when no context key matches.

5. **Image analysis false positives** -- LSB extraction on JPEGs produces compression noise mistaken for steganography. Mitigate: never run LSB on JPEGs (lossy formats destroy LSB data); require multiple corroborating signals before reporting stego; filter pyzbar zero-size detections; order pipeline from low-false-positive (EXIF) to high-false-positive (stego).

## Implications for Roadmap

Based on combined research, the build follows a 4-phase structure driven by the dependency chain: output formats must stabilize before input processors can target them, and the intelligence layer requires all individual tools to exist first.

### Phase 1: Foundation and Core Pipeline

**Rationale:** Establish the output end (coordinate extraction/validation) and the simplest decode tools first, because every subsequent component targets coordinate output. Also create the SKILL.md skeleton so activation and invocation can be tested immediately.
**Delivers:** Working coordinate extractor, number converter, top 5 ciphers (Caesar, A1Z26, Atbash, Vigenere, Morse), minimal SKILL.md with workflow skeleton, session template
**Addresses:** Core cipher suite, essential encodings, coordinate handling, solve session tracking
**Avoids:** Pitfall 3 (invalid coordinates) by building layered validation from the start; Pitfall 10 (Windows paths) by establishing pathlib conventions in the first script written
**Estimated coverage:** ~57% of puzzles

### Phase 2: Input Processing and Expanded Ciphers

**Rationale:** With output formats stable, build the input side: HTML page extraction and image analysis. Expand cipher coverage to handle D2-D3 puzzles. This phase depends on Phase 1's coordinate_extractor output format for target validation.
**Delivers:** html_extractor.py, image_analyzer.py (EXIF, channels, brightness, EOF detection), remaining ciphers (Pigpen, Bacon, Rail Fence, Playfair, Braille, generic substitution), remaining encodings (Phone keypad, Periodic Table, Word Value, Semaphore, NATO), formula substitution, reference files (puzzle-types.md, coordinate-formats.md, tools-catalog.md)
**Uses:** Pillow for image analysis, requests for page fetching
**Implements:** Full Recon phase (html_extractor + image_analyzer), complete Identify phase (puzzle-types.md reference)
**Avoids:** Pitfall 2 (page access fragility) by building browser-first + paste fallback from the start; Pitfall 5 (stego false positives) by never running LSB on JPEGs; Pitfall 6 (empty EXIF) by using `get_ifd(0x8825)` not direct GPSInfo access; Pitfall 9 (missed hidden content) by building comprehensive hidden-content checklist; Pitfall 12 (dependency gaps) by using optional-import pattern for pyzbar
**Estimated coverage:** ~85% of puzzles

### Phase 3: Intelligence Layer

**Rationale:** With all individual tools working, build the orchestration intelligence that makes this tool unique: multi-decode ranking, contextual key guessing, recursive decode chaining. This is where the competitive differentiation lives -- no existing tool has this layer.
**Delivers:** Multi-decoder with coordinate-aware result scoring, contextual key extraction (title/owner/bolded words as cipher keys), multi-layer decode chaining (recursive passes up to depth 5), LSB steganography with corroboration requirements, proximity and checksum validation, complete SKILL.md with full workflow, error handling, and phase transitions
**Addresses:** All differentiator features from FEATURES.md
**Avoids:** Pitfall 1 (cipher ambiguity) by scoring all candidates with context weighting; Pitfall 4 (Vigenere key not found) by trying page-context keys first; Pitfall 7 (multi-layer failure) by implementing recursive decode loop; Pitfall 8 (encoding misfire on short strings) by enforcing minimum length thresholds
**Estimated coverage:** ~95% of puzzles

### Phase 4: Polish and Integration

**Rationale:** After end-to-end functionality works, clean up the integration points and remove redundancy.
**Delivers:** Complete session-template.md matching actual script outputs, finalized SKILL.md, root CLAUDE.md cleanup (remove inline puzzle-solving instructions that the skill now handles), documentation of known gaps and fallback strategies
**Addresses:** Quality of life, maintainability, context-window efficiency (removing the 500+ line inline CLAUDE.md puzzle-solving section)

### Phase Ordering Rationale

- **Output before input:** coordinate_extractor and number_converter are built first because every other component's success is measured by whether its output produces valid coordinates. Getting the output format right early prevents downstream rework.
- **Stdlib before external deps:** Phase 1 uses only stdlib, so it can be built and tested with zero pip installs. Pillow and requests enter in Phase 2, keeping the dependency introduction controlled.
- **Individual tools before orchestration:** The intelligence layer (Phase 3) requires all individual decoders to exist because multi-decode ranking runs ALL decoders against input. Building it before the decoders exist would produce an empty orchestrator.
- **Pitfall-first design:** The top 3 pitfalls (cipher ambiguity, page access, coordinate validation) are addressed in the phases where their respective components are built, not deferred to a "hardening" phase.

### Research Flags

Phases likely needing deeper research during planning:
- **Phase 2 (html_extractor.py):** Geocaching.com page structure is a moving target; needs live-page testing against current HTML structure. The February 2026 dashboard retirement may have changed element IDs and class names. Semantic extraction strategy needs validation.
- **Phase 3 (multi-decoder scoring):** The coordinate-aware scoring algorithm has no direct precedent. CacheSleuth's Multi Decoder shows all 255 results unsorted. Scoring heuristics (what makes a decode result "look like coordinates"?) will need empirical tuning against real puzzles.

Phases with standard patterns (skip research-phase):
- **Phase 1 (cipher implementations):** Caesar, A1Z26, Atbash, Morse, Vigenere are exhaustively documented. Implementation is mechanical.
- **Phase 2 (image analysis):** Pillow EXIF extraction, channel separation, and brightness enhancement are well-documented with exact API calls specified in STACK.md.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Only 2 external packages; both verified at specific versions with known breaking changes documented. Stdlib coverage is comprehensive and verified against Python 3.13 removals. |
| Features | HIGH | Competitive landscape directly analyzed (6 tools); puzzle type frequencies cross-referenced across multiple community sources. Coverage projections are estimates but grounded in community consensus. |
| Architecture | HIGH | Follows officially documented Claude Code skill patterns verified against code.claude.com/docs/en/skills. The stateless-CLI-scripts + Claude-as-orchestrator pattern is the canonical approach. |
| Pitfalls | HIGH | Top pitfalls sourced from library issue trackers (Pillow, pyzbar, pycaching), official geocaching.com documentation, and peer-reviewed cipher identification research. Prevention strategies are concrete and actionable. |

**Overall confidence:** HIGH

### Gaps to Address

- **QR code/barcode scanning:** pyzbar requires the zbar C library and is outside the stdlib+Pillow+requests constraint. The optional-import pattern is the recommended workaround, but QR-based puzzles will have degraded capability without it. Evaluate whether to expand the dependency constraint or accept the gap.
- **XMP/IPTC metadata:** Pillow reads EXIF but not XMP/IPTC. Some images may have coordinates or clues in XMP fields. Consider raw byte parsing for XMP markers as a fallback.
- **Multi-decoder scoring heuristics:** No existing tool does coordinate-aware decode scoring. The algorithm will need empirical tuning against a corpus of real solved puzzles. Collect 20-30 real puzzle examples during Phase 1-2 to use as a test set for Phase 3.
- **Geocaching.com HTML structure stability:** The site changes without notice. html_extractor.py should be tested against 5-10 live cache pages of different types (traditional, puzzle, multi) to establish current selector patterns. Build with semantic extraction to reduce breakage surface.
- **OCR for text in images:** Cannot be done with Pillow alone. Claude's multimodal vision handles this natively when images are passed directly, but the Python scripts cannot OCR. This gap is acceptable since Claude itself reads images.

## Sources

### Primary (HIGH confidence)
- [Claude Code Skills Documentation](https://code.claude.com/docs/en/skills) -- skill structure, frontmatter, progressive disclosure, `${CLAUDE_SKILL_DIR}`
- [Anthropic Skills Repository](https://github.com/anthropics/skills) -- official skill examples, 84% Python usage pattern
- [Pillow 12.1.1 Documentation](https://pillow.readthedocs.io/en/stable/) -- EXIF, PixelAccess, ImageEnhance, ImageChops APIs
- [Pillow GitHub Issues #6827, #6641, #5863](https://github.com/python-pillow/Pillow/issues) -- EXIF edge cases, GPS IFD access patterns
- [Python 3.13 What's New](https://docs.python.org/3/whatsnew/3.13.html) -- PEP 594 dead battery removals
- [Geocaching API Documentation](https://api.groundspeak.com/documentation) -- rate limits, partner API constraints
- [pycaching GitHub Issues](https://github.com/tomasbedrich/pycaching/issues) -- login fragility, CAPTCHA, field name changes
- [pyzbar GitHub Issue #43](https://github.com/NaturalHistoryMuseum/pyzbar/issues/43) -- zero-size barcode false positives

### Secondary (MEDIUM confidence)
- [CacheSleuth Multi Decoder](https://www.cachesleuth.com/multidecoder/) -- 255-cipher decoder, competitive reference
- [Geocaching Toolbox](https://www.geocachingtoolbox.com/) -- tool inventory, competitive reference
- [dCode Tools List](https://www.dcode.fr/tools-list) -- 900+ tools, cipher identifier
- [GC Wizard](https://gcwizard.net/) -- mobile app features, Enigma simulator
- [Boxentriq Cipher Identifier](https://www.boxentriq.com/code-breaking/cipher-identifier) -- cipher ambiguity documentation
- [Geocaching.com Blog: Puzzle Solving (March 2026)](https://www.geocaching.com/blog/2026/03/we-asked-you-what-advice-do-you-have-for-solving-puzzle-caches/) -- community frequency data
- [Parmstro's Puzzle Pages](https://parmstro.weebly.com/solving-puzzles.html) -- cipher frequency discussion

### Tertiary (LOW confidence)
- Puzzle type frequency estimates (~30% substitution, ~15% hidden info, etc.) -- community consensus, no formal survey data; needs validation against real puzzle corpus

---
*Research completed: 2026-03-31*
*Ready for roadmap: yes*
