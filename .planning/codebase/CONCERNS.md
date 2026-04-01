# Codebase Concerns

**Analysis Date:** 2026-04-01

## Tech Debt

**cipher_solver.py exceeds project file size guidelines:**
- Issue: File is 1,445 lines, significantly exceeding the 500-line guideline from project CLAUDE.md
- Files: `skills/geocaching-puzzle-solver/scripts/cipher_solver.py`
- Impact: Harder to maintain, navigate, and test; violates project architecture constraints
- Fix approach: Refactor into package structure with module-per-cipher organization: `cipher_solver/__init__.py`, `cipher_solver/caesar.py`, `cipher_solver/vigenere.py`, etc. Defer until Phase 7 cleanup to avoid destabilizing active development

**Phase 03-03 PLAN is incomplete (Pigpen, Bacon, Rail Fence, Playfair, Braille):**
- Issue: Plan 03-03-PLAN.md exists but cipher implementations are not present in cipher_solver.py
- Files: `.planning/phases/03-encodings-and-remaining-ciphers/03-03-PLAN.md`, `skills/geocaching-puzzle-solver/scripts/cipher_solver.py`
- Impact: Requirements CIPH-07 through CIPH-11 marked complete in REQUIREMENTS.md but implementations missing; Phase 3 roadmap shows 1/3 complete but should be 2/3
- Fix approach: Execute Plan 03-03 to implement the 5 missing cipher decoders (Pigpen, Bacon, Rail Fence, Playfair, Braille); update STATE.md progress tracking

**AST-based expression evaluation in coordinate_extractor.py:**
- Issue: Uses `ast.parse()` with whitelist validation but still processes arbitrary user expressions
- Files: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py` (lines 678-779)
- Impact: Potential for crafted inputs to cause excessive computation (nested operations); safe from code injection but not from DoS
- Fix approach: Add recursion depth limit to `_safe_eval_ast()` function; document max expression complexity in docstring

**No SKILL.md master documentation:**
- Issue: Skill folder exists but lacks the master SKILL.md instruction file that drives the solve workflow
- Files: `skills/geocaching-puzzle-solver/` (missing `SKILL.md`)
- Impact: Claude Code cannot invoke this skill system; all scripts exist but no orchestration instructions
- Fix approach: Phase 6 requirement DOCS-01 addresses this; prioritize Phase 6 execution after Phase 4 completes

**Missing html_extractor.py and image_analyzer.py:**
- Issue: Phase 4 scripts not yet implemented; Phase 4 shows "0/3 plans complete" status
- Files: `skills/geocaching-puzzle-solver/scripts/html_extractor.py` (missing), `skills/geocaching-puzzle-solver/scripts/image_analyzer.py` (missing)
- Impact: Cannot process input from geocaching.com pages or analyze images; all cipher/coordinate tools exist but no input pipeline
- Fix approach: Execute Phase 4 plans in order (04-01, 04-02, 04-03); current project state shows Phase 4 ready to execute

**Zero-width character detection not implemented:**
- Issue: PIPE-03 requirement includes zero-width character detection but Plan 04-02 is pending
- Files: Plan 04-02 addresses this when executed
- Impact: Cannot detect hidden content using zero-width Unicode steganography (`\u200b`, `\u200c`, `\u200d`, `\ufeff`)
- Fix approach: Execute Plan 04-02; use `unicodedata` module to identify zero-width chars in HTML content

## Known Bugs

**Longitude hemisphere hardcoded to "W" in coordinate_extractor.py:**
- Symptoms: Line 439 sets `lon_hem = "W" if lon_sign == "-" else "W"` — always returns "W" regardless of sign
- Files: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py:439`
- Trigger: Parsing DDM coordinates without hemisphere letters using sign notation
- Workaround: Affects DDM sign pattern only; DDM with hemisphere letters (primary geocaching format) works correctly

**No validation for consecutive variable replacement edge cases:**
- Symptoms: Template substitution uses character-by-character replacement; sequences like "NSEW" adjacent to actual variables could cause ambiguity
- Files: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py:838-846`
- Trigger: Template like "N ABC DEW" where D, E, W are variables
- Workaround: Hemisphere markers explicitly excluded from replacement (`_HEMISPHERE_MARKERS` set); current implementation handles this correctly but code comment would help

**Morse code ambiguity warnings not surfaced in CLI JSON:**
- Symptoms: `decode_morse()` returns dict with `warning` field for ambiguous input but CLI subcommand doesn't surface this in JSON output
- Files: `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` (Morse CLI handler)
- Trigger: Morse input with no separators or ambiguous boundaries
- Workaround: Function works correctly; CLI just needs to include warning field in output JSON

## Security Considerations

**eval() avoided via AST parsing:**
- Risk: coordinate_extractor.py evaluates user-provided arithmetic expressions
- Files: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py:715-779`
- Current mitigation: Uses `ast.parse()` + whitelist validation (`_SAFE_NODES` tuple) + recursive AST evaluation instead of `eval()`
- Recommendations: Already follows best practice; consider adding recursion depth limit for defense-in-depth

**Command injection risk in subprocess usage:**
- Risk: If Claude Code invokes scripts via shell=True or unquoted paths with spaces
- Files: All Python scripts accept CLI args; Windows path contains spaces ("geocaching puzzles")
- Current mitigation: Scripts designed for direct invocation (not shell=True); MEMORY.md documents quote requirement for paths
- Recommendations: Document in SKILL.md that all script invocations must quote paths on Windows

**HTML parsing from untrusted geocaching.com pages:**
- Risk: HTML injection or malformed HTML causing parser failures
- Files: `skills/geocaching-puzzle-solver/scripts/html_extractor.py` (when implemented)
- Current mitigation: Plan 04-01 specifies `html.parser.HTMLParser` with `convert_charrefs=True`; stdlib parser is safe
- Recommendations: Add max HTML size limit (10MB) to prevent memory exhaustion

**Image processing from untrusted sources:**
- Risk: Malformed images causing Pillow crashes or memory exhaustion
- Files: `skills/geocaching-puzzle-solver/scripts/image_analyzer.py` (when implemented)
- Current mitigation: Pillow 12.1.1 includes CVE fixes; plan specifies image dimension reporting to detect large images
- Recommendations: Add image size validation before processing (max 4000x4000 pixels); use `Image.open(f)` with context manager to ensure cleanup

**Environment variable exposure:**
- Risk: Scripts might log or output sensitive env vars if debugging is added
- Files: All scripts use `json.dumps()` for output
- Current mitigation: No env var usage detected in existing scripts
- Recommendations: If auth headers or API keys are added in Phase 6, document in SKILL.md to never log or output env vars

## Performance Bottlenecks

**Caesar all-shifts brute force on large inputs:**
- Problem: `decode_caesar_all_shifts()` runs 26 iterations with chi-squared calculation per iteration
- Files: `skills/geocaching-puzzle-solver/scripts/cipher_solver.py`
- Cause: Chi-squared on 50,000+ character texts could take seconds per iteration
- Improvement path: Add input length limit (10KB) for auto-shift mode; for larger inputs require --shift flag

**Vigenere key guessing with try_keys:**
- Problem: Tests multiple keys sequentially; no early termination on high-confidence match
- Files: `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` (Vigenere decoder)
- Cause: Key list could be 50+ candidates from page context (title words, owner name variants, bolded text)
- Improvement path: Add early termination if chi-squared score is < 50 (very high confidence)

**Coordinate parsing runs 4 regex patterns on entire input:**
- Problem: `parse_coordinates()` runs 4 finditer() passes (DMS, DDM hem, DDM sign, decimal) over full text
- Files: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py:507-587`
- Cause: No short-circuit; all patterns always run even if early match found
- Improvement path: Acceptable for geocaching use case (pages are < 100KB); defer optimization until profiling shows need

**No caching for repeated coordinate validations:**
- Problem: Haversine distance recalculated if same coordinates validated multiple times
- Files: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py:598-634`
- Cause: Pure function with no memoization
- Improvement path: Low priority; validation is O(1) and fast; only becomes issue if processing 1000+ candidates

## Fragile Areas

**Geocaching.com HTML structure dependencies:**
- Files: `.planning/phases/04-page-and-image-analysis/04-01-PLAN.md` documents element IDs
- Why fragile: Plan 04-01 hardcodes geocaching.com element IDs like `ctl00_ContentBody_CacheName`; site redesigns break parser
- Safe modification: Abstract element ID mapping into separate config dict or JSON file; version the mappings
- Test coverage: Plan 04-01 includes synthetic HTML fixtures but no live page regression tests

**Chi-squared scoring threshold assumptions:**
- Files: `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` (Caesar, Vigenere ranking)
- Why fragile: Assumes English text; puzzles with non-English plaintext or coordinate-heavy output rank poorly
- Safe modification: Add language parameter to chi-squared; support German, French, Spanish frequency tables
- Test coverage: Tested with English only; non-English cipher texts would fail silently

**Coordinate format regex patterns:**
- Files: `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py:271-324`
- Why fragile: Regex patterns assume geocaching conventions (N/S/E/W prefixes, specific spacing); international formats vary
- Safe modification: Changes require parallel test additions; pattern changes must not break existing DDM/DMS parsing
- Test coverage: 74 tests in `test_coordinate_extractor.py` cover standard formats but not international edge cases

**Morse code separator normalization:**
- Files: `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` (`normalize_morse()` function)
- Why fragile: Heuristic-based separator detection (slashes vs spaces vs multi-spaces); ambiguous inputs produce warnings but may decode incorrectly
- Safe modification: Add explicit --separator CLI flag to override heuristic
- Test coverage: Tested with known-good separators; ambiguous cases covered with warning output

**Windows path handling with spaces:**
- Files: Project root is "geocaching puzzles" (contains space)
- Why fragile: Shell commands must quote paths; MEMORY.md documents this but easy to forget
- Safe modification: Use `pathlib.Path` exclusively in Python; always quote in bash
- Test coverage: No automated tests for path handling; Windows-specific issue

## Scaling Limits

**Single-threaded script execution:**
- Current capacity: Each script runs synchronously; Phase 5 intelligence layer will invoke multiple decoders sequentially
- Limit: Processing 50 decoders on large input could take 30+ seconds
- Scaling path: Use multiprocessing.Pool in intelligence layer to parallelize decoder invocations

**No progress indicators for long operations:**
- Current capacity: All scripts output only final JSON; no streaming or progress
- Limit: User cannot tell if Caesar all-shifts on 10KB input is hung or working
- Scaling path: Add --verbose flag that outputs progress to stderr while preserving JSON stdout

**In-memory HTML parsing:**
- Current capacity: Plan 04-01 loads entire HTML file into memory
- Limit: Geocaching pages are typically < 500KB; limit should be 10MB before failure
- Scaling path: Add file size check before parsing; reject files > 10MB

**Image processing memory usage:**
- Current capacity: Pillow loads entire image into memory
- Limit: 4000x4000 pixel image = 48MB RGB buffer
- Scaling path: Add dimension check before processing; reject images > 4000x4000 pixels

## Dependencies at Risk

**Python 3.14 is very new (released 2026-03):**
- Risk: Bleeding edge version; some edge cases may be unstable
- Impact: Project requires 3.13.12+ per STACK.md but runs on 3.14.3; potential compatibility issues
- Migration plan: STACK.md prefers 3.13 over 3.14 for stability; downgrade to Python 3.13.12 if issues arise

**Pillow security updates required:**
- Risk: Image parsing library with history of CVEs
- Impact: Pillow 12.1.1 is current as of 2026-02-11; next quarterly release ~2026-04-01
- Migration plan: Monitor Pillow releases; update via `pip install --upgrade pillow` and re-run test suite

**requests not needed until Phase 4:**
- Risk: Listed as dependency but not yet used (no scripts import requests)
- Impact: Installed (2.33.1) but not exercised; may have breaking changes when Phase 4 uses it
- Migration plan: Phase 4 will discover any issues; requests API is stable so low risk

**No dependency pinning:**
- Risk: `pip install pillow requests` installs latest; future versions may break
- Impact: Reproducibility issues; other developers may get different versions
- Migration plan: Add `requirements.txt` with pinned versions: `pillow==12.1.1`, `requests==2.33.1`

## Missing Critical Features

**No QR code / barcode scanning:**
- Problem: Cannot decode QR codes embedded in puzzle images
- Blocks: QR-based puzzles (estimated 5-10% of image puzzles)
- Current state: Documented as out-of-scope in REQUIREMENTS.md; requires pyzbar + system zbar library

**No browser automation for authenticated pages:**
- Problem: PIPE-06 deferred to Phase 6 but no browser automation exists yet
- Blocks: Direct URL input (user must manually save HTML); paste/file mode works
- Current state: PIPE-06 moved to Phase 6 per REQUIREMENTS.md traceability

**No audio puzzle support:**
- Problem: Cannot analyze spectrogram, DTMF, SSTV puzzles
- Blocks: Audio-based puzzles (< 1% of puzzles per PROJECT.md)
- Current state: Documented as out-of-scope in REQUIREMENTS.md; would require scipy/librosa

**No GeoCheck auto-validation:**
- Problem: Cannot automatically verify solved coordinates against GeoCheck/Certitude
- Blocks: Immediate validation feedback; user must manually check
- Current state: Deferred to v2 requirements (CORD-V2-02)

**No puzzle type auto-detection (intelligence layer):**
- Problem: Scripts exist but user must know which cipher to invoke
- Blocks: Autonomous solving workflow
- Current state: Phase 5 requirement INTL-01 addresses this; pending after Phase 4

**No recursive multi-layer decode chaining:**
- Problem: Cannot detect and decode Base64 -> ROT13 -> A1Z26 chains
- Blocks: Multi-encoded puzzles (estimated 10-15% of D4-D5 puzzles)
- Current state: Phase 5 requirement INTL-03 addresses this

## Test Coverage Gaps

**No integration tests for full solve pipeline:**
- What's not tested: End-to-end workflow from HTML input to validated coordinates
- Files: `tests/` has unit tests per module but no integration tests
- Risk: Individual components work but pipeline may have gaps
- Priority: High — address in Phase 7 requirement for "3 different puzzle types end-to-end"

**Windows path handling not tested:**
- What's not tested: Script invocation with quoted paths containing spaces
- Files: All test files use `sys.path.insert()` for imports; no subprocess invocation tests
- Risk: MEMORY.md documents quote requirement but no automated verification
- Priority: Medium — add CLI integration tests in Phase 7

**No tests with live geocaching.com HTML:**
- What's not tested: Real cache page parsing (Plan 04-01 uses synthetic HTML fixtures)
- Files: `tests/test_html_extractor.py` (when implemented)
- Risk: Site structure changes break parser; no regression detection
- Priority: Low — live tests fragile due to site changes; synthetic fixtures adequate for v1

**Image analyzer not tested with real geocaching images:**
- What's not tested: EXIF extraction from actual geocache images (Plan 04-03 will use Pillow-generated test images)
- Files: `tests/test_image_analyzer.py` (when implemented)
- Risk: Real-world EXIF variations (camera-specific tags, missing fields) not covered
- Priority: Low — synthetic images sufficient for v1; real-world regression tests for v2

**No performance benchmarks:**
- What's not tested: Script execution time under worst-case inputs (10KB Caesar all-shifts, 50-key Vigenere brute force)
- Files: No benchmark suite exists
- Risk: Performance regressions invisible until user reports slowness
- Priority: Low — geocaching use case tolerates seconds of latency; defer to v2

**No negative test coverage for malformed inputs:**
- What's not tested: HTML with XSS attempts, images with Pillow exploits, coordinate strings with buffer overflow attempts
- Files: Test suites focus on positive cases and basic validation failures
- Risk: Security vulnerabilities undiscovered
- Priority: Medium — add fuzz testing in Phase 7 security audit

**Missing test for chi-squared short sample warning:**
- What's not tested: Caesar decoder on < 50 character input produces `insufficient_sample: true` warning
- Files: `tests/test_cipher_solver.py` (exists but gap documented in Phase 2)
- Risk: Warning logic not verified; may silently fail
- Priority: Low — documented as accepted gap in Phase 2

**No test for DDM sign pattern hemisphere bug:**
- What's not tested: Known bug at line 439 (longitude hemisphere always "W")
- Files: `tests/test_coordinate_extractor.py`
- Risk: Bug remains undetected in test suite
- Priority: High — add failing test, fix bug, verify green

---

*Concerns audit: 2026-04-01*
