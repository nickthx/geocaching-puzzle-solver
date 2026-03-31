# Domain Pitfalls

**Domain:** Geocaching puzzle solver skill (automated cipher/puzzle solving tool)
**Researched:** 2026-03-31

---

## Critical Pitfalls

Mistakes that cause rewrites, fundamental architecture failures, or render the tool unusable.

---

### Pitfall 1: Cipher Ambiguity -- Same Input, Multiple Valid Decodings

**What goes wrong:** A string of numbers like `14 15 18 20 8` could be A1Z26 (NORTH), ASCII offsets, Polybius row/column pairs, phone keypad presses, or indices into a keyword. The solver picks the wrong cipher and produces garbage coordinates -- or worse, produces *plausible but wrong* coordinates that pass basic validation.

**Why it happens:** Most cipher identification relies on statistical analysis (letter frequency, Index of Coincidence) which requires 25+ characters of ciphertext to produce reliable results. Geocaching puzzles typically contain 7-20 encoded tokens -- far too short for frequency analysis to disambiguate. Additionally, geocaching puzzle setters intentionally create puzzles where the cipher type must be deduced from context clues (title, images, theme) rather than from the ciphertext alone.

**Consequences:**
- Solver confidently returns wrong coordinates
- User drives to wrong location, wastes time in the field
- Loss of trust in the tool after a single bad solve

**Prevention:**
1. Never auto-select a single cipher. Score all candidate decodings and present a ranked list with confidence levels.
2. Weight candidates using page context: if the title says "Elementary," bump Periodic Table encoding to the top. If it says "A Bit of a Shift," prioritize Caesar.
3. Validate every candidate output against coordinate plausibility (within 2 miles of posted coords, minutes < 60) and reject impossible results.
4. For short ciphertext (< 25 characters), require page-context signals before committing to a cipher type. Flag as LOW confidence if no context signal is found.
5. Build a "multi-decode" mode that shows all plausible decodings side by side -- this is what experienced geocachers actually do with tools like CacheSleuth's Multi Decoder.

**Detection (warning signs):**
- Multiple cipher decodings produce valid-looking coordinate digits
- Decoded text contains no recognizable words or coordinate patterns
- Confidence score from cipher identifier is below 70%

**Phase relevance:** Core cipher solver (Phase 1-2). This must be addressed in the foundational cipher_solver.py architecture, not bolted on later.

**Confidence:** HIGH -- well-documented in cipher identification research (Boxentriq, dCode, CrypTool NCID all acknowledge this limitation) and in geocaching community experience.

---

### Pitfall 2: Geocaching.com Page Access is Fragile and Login-Walled

**What goes wrong:** The html_extractor.py breaks because geocaching.com changed its page structure, added CAPTCHA to login, or blocked automated access. The tool cannot retrieve cache pages, making the entire pipeline useless.

**Why it happens:** Geocaching.com is a commercial site that actively discourages scraping. Key fragility points:
- The login page has historically changed field names (e.g., `Username` became `UsernameOrEmail` in 2018, breaking pycaching Issue #110)
- CAPTCHA is added to login flows for suspicious IPs (pycaching Issue #157)
- Dashboard retirement in February 2026 broke scrapers relying on old page layouts
- The official API has strict rate limits (6,000 calls/min per IP, 10,000 lite geocaches/day for Premium members) and is only available to partner applications
- Site updates like the April 2025 "Experimental Features" rollout change page structure without notice

**Consequences:**
- Tool becomes completely non-functional until HTML selectors are manually updated
- Users who depend on automated page fetching lose their workflow
- Maintaining scraping code becomes an ongoing tax that dominates development effort

**Prevention:**
1. Design for the browser-first model from day one. The PROJECT.md already specifies this: the user is logged into geocaching.com in Chrome, and Claude reads the page via browser automation. This sidesteps authentication entirely.
2. Make paste/file input the equally-supported first-class fallback, not an afterthought. Users should be able to paste page HTML, images, or puzzle text directly.
3. Do NOT build a login/authentication system. The PROJECT.md correctly puts this out of scope. Do not revisit this decision.
4. For HTML parsing, use semantic extraction (find the description div by content semantics, not by CSS class name) so that minor class name changes do not break parsing.
5. Extract content from GPX exports as a third input path -- GPX format is stable XML and contains cache descriptions, hints, and metadata.

**Detection (warning signs):**
- Tests that fetch live pages start failing
- HTML selectors return empty results
- User reports "it used to work but now it doesn't show the description"

**Phase relevance:** html_extractor.py design (Phase 1). The input architecture must be resilient from the start. Do not build a scraper and plan to "add fallbacks later."

**Confidence:** HIGH -- pycaching's issue tracker documents recurring login breakage; geocaching.com's February 2026 dashboard retirement confirms ongoing structural changes.

---

### Pitfall 3: Coordinate Validation that Passes Invalid Results

**What goes wrong:** The coordinate validator accepts coordinates that look syntactically correct but are semantically wrong: minutes >= 60, coordinates in the wrong hemisphere, coordinates in a lake or on a highway, or coordinates more than 2 miles from the posted location.

**Why it happens:**
- Regex-only validation catches format errors but not range errors (e.g., `N 40 67.123` has minutes > 59, which regex alone may not catch if it just matches `\d{2}\.\d{3}`)
- Hemisphere confusion: negative coordinates vs. N/S/E/W prefixes are mixed, placing the cache in the wrong hemisphere
- The 2-mile radius rule is easy to forget or implement with wrong distance calculations (great-circle vs. Euclidean on a globe)
- Format confusion between DD (decimal degrees), DDM (degrees decimal minutes), and DMS (degrees minutes seconds) leads to treating seconds as decimal minutes or vice versa

**Consequences:**
- User trusts "validated" coordinates and drives to the wrong location
- Coordinates that are clearly impossible (lake, building interior) are presented as solutions
- Loss of the most important safety net in the entire pipeline

**Prevention:**
1. Layer validation in strict order: (a) format parsing, (b) range validation (lat 0-90, lon 0-180, minutes 0-59.999), (c) hemisphere check, (d) distance from posted coordinates <= 2 miles using the Haversine formula, (e) plausibility heuristic (optional: check against land/water data)
2. Parse coordinates into a canonical internal representation (decimal degrees) immediately after extraction, before any validation
3. Explicitly handle all three formats (DD, DDM, DMS) with separate parsers -- do not try to make one regex handle all three
4. Include a "did you mean?" correction: if minutes >= 60, suggest the degree-rollover version (e.g., `40 67.123` -> `41 07.123`)
5. Always display the posted coordinates alongside the solved coordinates so the user can eyeball the distance

**Detection (warning signs):**
- Solved minutes value is 60-99 (common arithmetic overflow from puzzle solving)
- Solved coordinates are in the wrong hemisphere relative to posted coordinates
- Distance from posted coordinates exceeds 2 miles

**Phase relevance:** coordinate_extractor.py (Phase 1-2). Validation must be built into the extractor from the start, not added as a post-processing step.

**Confidence:** HIGH -- geocaching.com's own documentation and the geocaching community extensively discuss the minutes < 60 rule and 2-mile constraint. Coordinate parsing bugs are the #1 cause of field failures.

---

### Pitfall 4: Vigenere and Keyed Cipher Solving Without the Key

**What goes wrong:** The solver encounters a polyalphabetic cipher (Vigenere, Beaufort, Gronsfeld, Autokey) but cannot determine the key. Automated frequency analysis produces gibberish because the ciphertext is too short. The solver either gives up entirely or returns a wrong decryption with false confidence.

**Why it happens:** Vigenere is one of the most popular ciphers among geocache puzzle setters. The key is almost always hidden somewhere on the cache page -- in the title, owner name, a bolded word, an image filename, or a seemingly throwaway phrase. Automated solvers that only analyze the ciphertext miss this entirely because:
- Kasiski examination requires significant ciphertext length (50+ chars for reliable key length estimation)
- Geocaching Vigenere puzzles typically have 20-40 characters of ciphertext
- The key is a contextual clue, not derivable from the ciphertext alone

CacheSleuth's Vigenere Automatic Solver explicitly warns: "Longer texts have a better chance of being deciphered." My Geocaching Profile's Vigenere Codebreaker generates ~1000 candidate keys and ranks them by whether they contain English dictionary words or geocaching terms like "cache" -- acknowledging that the best guess is often not the key.

**Consequences:**
- Solver silently returns wrong decryption
- User wastes time trying to extract coordinates from gibberish
- Solver appears broken for an entire class of popular puzzles

**Prevention:**
1. Before attempting frequency-based cracking, extract candidate keys from the page: cache title, owner name, GC code, bolded/italic/colored words, image filenames, alt text, HTML comments. Try each as a Vigenere key and check if output contains coordinate words (NORTH, WEST, ZERO-NINE, POINT, DEGREES).
2. Only fall back to automated cracking (Kasiski + frequency analysis) if page-context keys fail, and flag the result as LOW confidence.
3. When automated cracking produces multiple candidates, rank them using geocaching-specific heuristics: does the output contain digits in coordinate-like patterns? Does the key itself appear to be a real word?
4. Present results as "possible decryptions" not "the answer" when confidence is low.
5. Prompt the user: "Is there a keyword on the cache page that might be the Vigenere key?" -- human-in-the-loop is better than wrong output.

**Detection (warning signs):**
- Decrypted output has no recognizable English words
- Multiple key candidates produce roughly equal-scoring outputs
- Key length estimation yields different results depending on method (Kasiski vs. IC analysis)

**Phase relevance:** cipher_solver.py Vigenere module (Phase 2). Requires both the cipher solver and the HTML extractor to be working, since key extraction depends on page content analysis.

**Confidence:** HIGH -- Boxentriq, dCode, CacheSleuth, and My Geocaching Profile's Vigenere tools all document this limitation explicitly.

---

## Moderate Pitfalls

Mistakes that cause significant rework or degrade quality but do not require a full rewrite.

---

### Pitfall 5: Image Analysis False Positives from Steganography Checks

**What goes wrong:** LSB extraction on a JPEG produces noise that looks like hidden data but is actually compression artifacts. The solver reports "steganographic content detected" when there is nothing hidden, sending the user down a rabbit hole.

**Why it happens:**
- JPEG compression inherently destroys LSB data -- running LSB extraction on JPEGs always produces noise, never meaningful hidden data (steganography in JPEGs requires tools like jphide/jpseek that work differently from simple LSB)
- PNG compression artifacts in the LSB plane can create patterns that resemble encoded data
- The pyzbar QR scanner has a documented false positive problem: it detects "barcodes of zero size" (pyzbar Issue #43) that do not actually exist in the image
- Color channel separation on images with gradients or photographic content produces visual noise that can be mistaken for hidden text

**Consequences:**
- User spends hours chasing steganography that does not exist
- Real puzzle-solving approach (visual, textual, or cipher-based) is abandoned
- False positive rate erodes trust in the entire image analysis pipeline

**Prevention:**
1. Never run LSB extraction on JPEGs. Check file format first and skip LSB analysis for lossy formats. Only run LSB on PNGs, BMPs, and other lossless formats.
2. Filter pyzbar results by bounding box size: discard any detection with width or height of 0. Use `symbols=[ZBarSymbol.QRCODE]` to restrict detection to expected types.
3. For steganography checks, require multiple corroborating signals before reporting: e.g., LSB extraction produces recognizable text AND the file size is suspiciously large for its dimensions AND the puzzle difficulty is D4+ (suggesting steganography is plausible).
4. Present image analysis results as "possible findings" with confidence levels, not definitive statements.
5. Order the pipeline: EXIF check first (quick, low false-positive), then QR/barcode scan (medium), then visual analysis (color channels, brightness adjust), then steganography (last resort, high false-positive).

**Detection (warning signs):**
- Steganography check triggers on every image regardless of content
- LSB output is random-looking binary with no structure
- QR detection returns results with zero-area bounding boxes

**Phase relevance:** image_analyzer.py (Phase 2-3). The analysis pipeline order and false-positive filtering must be designed before implementation.

**Confidence:** HIGH -- Pillow's LSB behavior on JPEGs is well-documented; pyzbar's zero-size detection issue is confirmed in their GitHub issue tracker.

---

### Pitfall 6: Pillow EXIF Extraction Silently Returns Empty Data

**What goes wrong:** `Image.getexif()` returns an empty dictionary even when the image contains GPS coordinates or other meaningful metadata. The solver reports "no EXIF data found" and skips what might be the entire puzzle solution.

**Why it happens:**
- Pillow's EXIF API has undergone breaking changes: GPS IFD data moved from `getexif()[0x8825]` to `getexif().get_ifd(0x8825)` -- old code silently returns empty results instead of raising an error
- Some metadata is stored as IPTC or XMP, not EXIF, and Pillow's `getexif()` only reads EXIF
- Geocaching.com may strip EXIF data when images are uploaded to the gallery (common behavior for web platforms)
- The exifread library (recommended in the project CLAUDE.md) handles some edge cases better than Pillow but has its own gaps

**Consequences:**
- GPS coordinates embedded in puzzle images are missed entirely
- Hidden comments, author fields, or description metadata are not extracted
- The solver falsely reports "clean" images when the answer is in the metadata

**Prevention:**
1. Use multiple EXIF extraction methods in sequence: try Pillow's `getexif()` with explicit IFD access, then fall back to the `exifread` library, then try reading raw bytes for known EXIF markers
2. Explicitly access GPS data via `getexif().get_ifd(0x8825)` not `getexif()[0x8825]`
3. Also check XMP metadata (embedded XML in image files) and IPTC fields, which Pillow does not extract natively -- use a secondary library or raw byte parsing
4. When extracting images from geocaching.com, prefer the original/full-size image URL over thumbnails, as thumbnails are more likely to have metadata stripped
5. Log what was checked and what was found (even "no EXIF found") so the user knows the check was performed

**Detection (warning signs):**
- EXIF extraction consistently returns empty for images that visibly contain metadata (test with a known EXIF-rich image)
- GPS extraction works with exifread but not with Pillow for the same image
- Unit tests pass with PNG test images but fail with real JPEG images from geocaching.com

**Phase relevance:** image_analyzer.py EXIF module (Phase 2). Must be tested against real geocaching.com images, not just synthetic test images.

**Confidence:** HIGH -- Pillow GitHub Issues #6827 and #6641 confirm empty EXIF returns and IFD access changes.

---

### Pitfall 7: Multi-Layer Encoding Detection Failure

**What goes wrong:** The puzzle uses chained encodings (e.g., Base64 -> ROT13 -> A1Z26 -> coordinates) and the solver decodes only the first layer, presenting partially-decoded gibberish as the final answer.

**Why it happens:**
- The solver pipeline is designed as single-pass: detect encoding -> decode -> extract coordinates
- After decoding one layer, the output does not match any coordinate pattern, but the solver does not recognize that further decoding is needed
- Base64 decoding can produce output that looks like random text but is actually another encoding layer
- Some puzzles use 3-4 layers intentionally to increase difficulty

**Consequences:**
- Solver returns intermediate results, not final coordinates
- User must manually identify and decode remaining layers
- Solver appears broken for any puzzle above D2 difficulty

**Prevention:**
1. Build the decode pipeline as a recursive/iterative loop: decode -> check if output looks like coordinates -> if not, attempt to identify and decode another layer -> repeat up to a configurable depth limit (4-5 layers max)
2. After each decoding step, run the output through the encoding detector again to check for another layer
3. Define clear "terminal conditions": output matches coordinate regex, output is plaintext English, or maximum decode depth is reached
4. Log each layer's transformation so the user can see the chain: "Base64 -> ROT13 -> A1Z26 -> N 40 07.407 W 083 07.407"
5. Set the depth limit defensively (5 layers) and warn the user if the limit is hit without finding coordinates

**Detection (warning signs):**
- Decoder output contains only alphanumeric characters in patterns suggesting another encoding (e.g., all uppercase A-F + digits = likely hex)
- Output length is suspicious (Base64 decoding typically reduces length by ~25%; if output is still long, check for another layer)
- Puzzle difficulty is D4-D5 (multi-layer is common at high difficulty)

**Phase relevance:** Solver orchestration layer (Phase 2-3). Requires the individual decoders to exist first, then a pipeline controller that chains them.

**Confidence:** MEDIUM -- multi-layer encoding is well-documented in geocaching community resources and CTF literature, but the specific depth and patterns vary widely.

---

### Pitfall 8: Encoding Detection Heuristics Misfire on Short Strings

**What goes wrong:** A short string like `4E3430` is detected as hexadecimal and decoded to `N40` -- but it was actually meant to be read as literal characters that form part of a coordinate formula. Or `UFFEG` is detected as ROT13 for `HUSRT` when it is actually an acronym.

**Why it happens:**
- Base64 detection relies on character set membership (A-Za-z0-9+/=) -- but many English words and abbreviations match this pattern
- Hex detection fires on any string containing only 0-9 and A-F -- but strings like `DEADBEEF`, `CAFE`, `BABE`, `FACE` are real words
- Binary detection triggers on strings of 0s and 1s that might be postal codes, phone numbers, or puzzle-specific numeric data
- Short strings (< 10 characters) have insufficient entropy for statistical methods to distinguish encoding from plaintext

**Consequences:**
- Solver applies wrong decoding and produces nonsense
- Real meaning of the text is obscured by incorrect transformation
- Compounds with Pitfall 1 (cipher ambiguity) to create cascading errors

**Prevention:**
1. Set minimum length thresholds for each encoding type: hex requires 6+ chars in groups of 2, binary requires 8+ chars in groups of 8, Base64 requires 12+ chars
2. Check for encoding structural markers: Base64 padding (=, ==), hex prefix (0x), binary grouping (spaces every 8 bits)
3. Score encoding likelihood against "it's just text" likelihood -- if the string contains only common English letters, bias toward treating it as text
4. Never auto-decode without user confirmation for ambiguous short strings. Present as: "This could be hex (decodes to 'N40') or literal text -- which interpretation fits the puzzle?"
5. Use page context: if the cache title references hex/binary/Base64, increase confidence for that encoding

**Detection (warning signs):**
- Encoding detector triggers on every short string on the page
- Decoded output is shorter than 3 characters (suggests false positive)
- Multiple encoding types claim the same input with similar confidence scores

**Phase relevance:** number_converter.py and encoding detection (Phase 1-2). Threshold tuning requires real-world puzzle data for calibration.

**Confidence:** MEDIUM -- encoding ambiguity is well-understood in cryptanalysis and security tooling; specific thresholds for geocaching puzzles would need empirical tuning.

---

## Minor Pitfalls

Mistakes that cause friction or suboptimal results but are easily corrected.

---

### Pitfall 9: Hidden HTML Content Extraction Misses Non-Standard Techniques

**What goes wrong:** The HTML extractor checks for HTML comments (`<!-- -->`) and white-on-white text but misses other hiding techniques: zero-width Unicode characters, CSS `display:none` or `visibility:hidden` elements, `font-size:0`, text positioned offscreen via CSS, background images set via inline styles, or data hidden in HTML attributes (title, alt, data-*).

**Why it happens:** Geocaching puzzle setters are creative. The "standard" hiding techniques are well-known, so setters use increasingly obscure methods. A tool that only checks for the top 3 techniques will miss 30-40% of hidden content.

**Prevention:**
1. Build a comprehensive hidden content checklist: HTML comments, white/transparent text (check computed color vs. background color), `display:none`, `visibility:hidden`, `font-size:0`, `opacity:0`, `position:absolute` with large negative offsets, zero-width Unicode characters (U+200B, U+200C, U+200D, U+FEFF), `<span>` or `<div>` with no visible content but meaningful class/id names, background-image URLs in inline styles, alt text on images, title attributes, data-* attributes
2. Rather than trying to enumerate all techniques, consider a "diff" approach: render the page visually and compare to the raw HTML. Anything in the HTML that is not visible in the rendering is potentially hidden content.
3. Extract ALL text content from the HTML regardless of visibility, then flag non-visible text separately

**Detection (warning signs):**
- Tool reports "no hidden content" on a puzzle known to contain hidden text
- Raw page source is significantly longer than extracted visible text
- Page contains zero-width characters (search for Unicode codepoints U+200B-U+200F, U+FEFF)

**Phase relevance:** html_extractor.py (Phase 1-2). Expand the extraction checklist iteratively as new hiding techniques are encountered.

**Confidence:** MEDIUM -- the hiding techniques are documented in geocaching puzzle-solving guides, but the frequency of each technique varies by region and puzzle setter.

---

### Pitfall 10: Windows Path Handling Breaks Cross-Platform Scripts

**What goes wrong:** Python scripts use backslash paths that work on Windows but fail on macOS/Linux, or use forward slashes that work everywhere except in Windows `subprocess` calls with `shell=True`.

**Why it happens:** The PROJECT.md notes the platform is Windows, but also states scripts should be cross-platform. Path separator differences, drive letter prefixes (C:\), and Unicode in directory names (the project lives in `OneDrive\Desktop\geocaching puzzles` with a space) all create failure modes.

**Prevention:**
1. Use `pathlib.Path` everywhere, never string concatenation for paths
2. Always use `Path(__file__).parent` for relative paths from script location
3. Test with spaces in directory names (the project path already has them)
4. Avoid `shell=True` in subprocess calls -- use argument lists instead
5. Use `shutil` for file operations instead of OS-specific commands

**Detection (warning signs):**
- Scripts work in development but fail when invoked by Claude Code from a different working directory
- `FileNotFoundError` on paths that exist
- Tests pass on CI but fail locally (or vice versa)

**Phase relevance:** All script development (Phase 1 onward). Establish path handling conventions in the first script written.

**Confidence:** HIGH -- the project path literally contains spaces and sits on OneDrive, which is a known source of path issues.

---

### Pitfall 11: Over-Reliance on Automated Solving for High-Difficulty Puzzles

**What goes wrong:** The tool attempts to fully automate D4-D5 puzzles that require creative thinking, external research, visual pattern recognition, or domain-specific knowledge that no cipher solver can provide. It either returns wrong results or gives up entirely without useful partial progress.

**Why it happens:** D4-D5 puzzles are designed to challenge experienced human solvers. They may involve: trivia requiring web research, visual puzzles (jigsaw, connect-the-dots, mazes), multi-step chains where each step depends on the previous one, ciphers that require external references (book ciphers, specific historical documents), or custom encoding systems invented by the puzzle setter.

**Prevention:**
1. Set honest expectations: the tool should target D1-D3 puzzles for full automation and provide *partial assistance* for D4-D5
2. For D4-D5 puzzles, focus on reconnaissance (extracting all available information from the page) and identification (suggesting what type of puzzle it might be), then hand off to the user for the creative solving step
3. Build the tool to report partial progress: "I found hidden text that says X, extracted these numbers, but I can't determine the final step. Here are my hypotheses..."
4. Do not treat "I couldn't solve it" as a failure -- useful partial analysis is valuable

**Detection (warning signs):**
- Solver returns LOW confidence results on D4+ puzzles
- Solver pipeline times out or exhausts all cipher types without finding coordinates
- User feedback indicates the solver's "solution" was wrong

**Phase relevance:** Solver orchestration and reporting (Phase 3). After individual tools work, the orchestration layer must know when to stop trying and report partial findings.

**Confidence:** HIGH -- the geocaching community universally acknowledges that high-difficulty puzzles resist automation, and tools like CacheSleuth and dCode are positioned as aids to human solvers, not replacements.

---

### Pitfall 12: Dependency Constraint Creates Capability Gaps

**What goes wrong:** The stdlib + requests + Pillow constraint (from PROJECT.md) means the tool cannot use specialized libraries like `steghide`, `zsteg`, `opencv-python`, or `pyzbar` for image analysis. The tool's image analysis capabilities are limited to basic operations, and the user must install additional tools manually for advanced stego or QR detection.

**Why it happens:** The constraint is intentional -- minimizing setup friction. But it creates a gap between what the tool promises (comprehensive image analysis) and what it can deliver with only Pillow.

**Prevention:**
1. Acknowledge the constraint explicitly in documentation and solver output: "Advanced steganography analysis requires additional tools (steghide, zsteg). Install with: pip install pyzbar"
2. Design the image_analyzer.py with a plugin architecture: core analysis (EXIF, channel separation, brightness adjustment) uses only Pillow, but optional modules (QR scanning, advanced stego) gracefully import optional dependencies and degrade if missing
3. Use `try: import pyzbar` patterns so the tool works with or without optional dependencies
4. Prioritize what Pillow CAN do well: EXIF extraction, color channel separation, pixel value reading, image resizing/format detection, brightness/contrast adjustment

**Detection (warning signs):**
- User reports "QR code scan not available" and doesn't know how to fix it
- Image analysis returns "no findings" on an image known to contain a QR code
- Feature parity with CacheSleuth or Geocache Viewer is impossible without additional libraries

**Phase relevance:** image_analyzer.py architecture (Phase 2). The optional dependency pattern must be decided before writing any image analysis code.

**Confidence:** MEDIUM -- the constraint is clearly stated in PROJECT.md; the capability gap is a known tradeoff that just needs to be managed transparently.

---

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| cipher_solver.py (Phase 1) | Pitfall 1 (cipher ambiguity), Pitfall 8 (encoding misfire) | Multi-decode ranking with page-context weighting; minimum length thresholds for encoding detection |
| coordinate_extractor.py (Phase 1) | Pitfall 3 (invalid coordinates pass validation) | Layered validation: format -> range -> hemisphere -> distance -> plausibility |
| html_extractor.py (Phase 1) | Pitfall 2 (page access fragility), Pitfall 9 (missed hidden content) | Browser-first with paste fallback; comprehensive hidden content checklist |
| image_analyzer.py (Phase 2) | Pitfall 5 (stego false positives), Pitfall 6 (empty EXIF), Pitfall 12 (dependency gaps) | No LSB on JPEGs; dual EXIF extraction; optional dependency pattern |
| Vigenere/keyed ciphers (Phase 2) | Pitfall 4 (key not found) | Extract candidate keys from page context before attempting frequency analysis |
| Multi-step solver orchestration (Phase 3) | Pitfall 7 (multi-layer failure), Pitfall 11 (D4-D5 over-automation) | Recursive decode loop with depth limit; honest partial-progress reporting |
| All script development | Pitfall 10 (Windows paths) | pathlib.Path everywhere; test with spaces in paths |

---

## Sources

- [CacheSleuth Multi Decoder](https://www.cachesleuth.com/multidecoder/) -- MEDIUM confidence (community tool, not peer-reviewed)
- [Boxentriq Cipher Identifier](https://www.boxentriq.com/code-breaking/cipher-identifier) -- MEDIUM confidence (commercial tool with documented methodology)
- [dCode Cipher Identifier](https://www.dcode.fr/cipher-identifier) -- MEDIUM confidence (free tool, handles 200+ ciphers)
- [CrypTool Neural Cipher Identifier](https://www.cryptool.org/en/cto/ncid/) -- MEDIUM confidence (academic project)
- [Geocaching API Documentation](https://api.groundspeak.com/documentation) -- HIGH confidence (official source)
- [pycaching GitHub Issues](https://github.com/tomasbedrich/pycaching/issues) -- HIGH confidence (primary source for login/auth issues)
- [Pillow GitHub Issue #6827 (empty EXIF)](https://github.com/python-pillow/Pillow/issues/6827) -- HIGH confidence (primary source)
- [Pillow GitHub Issue #6641 (EXIF handling)](https://github.com/python-pillow/Pillow/issues/6641) -- HIGH confidence (primary source)
- [pyzbar GitHub Issue #43 (zero-size barcodes)](https://github.com/NaturalHistoryMuseum/pyzbar/issues/43) -- HIGH confidence (primary source)
- [Geocaching.com Blog: Puzzle Solving Advice (March 2026)](https://www.geocaching.com/blog/2026/03/we-asked-you-what-advice-do-you-have-for-solving-puzzle-caches/) -- HIGH confidence (official blog)
- [Geocaching.com Coordinate Formats](https://www.geocaching.com/help/index.php?pg=kb.chapter&id=128&pgid=811) -- HIGH confidence (official documentation)
- [Geocaching Forums: Old Dashboard Retirement (Feb 2026)](https://forums.geocaching.com/GC/index.php?/topic/431925-release-notes-website-old-dashboard-retirement-coming-soon-february-3-2026/) -- HIGH confidence (official forum post)
- [parmstro's Geocaching Puzzle Pages](https://parmstro.weebly.com/solving-puzzles.html) -- MEDIUM confidence (experienced geocacher blog)
- [My Geocaching Profile Vigenere Codebreaker](https://www.mygeocachingprofile.com/codebreaker.vigenerecipher.aspx) -- MEDIUM confidence (community tool)
- [Mukherjee et al., Cipher Type Detection via ML (Springer)](https://link.springer.com/chapter/10.1007/978-981-99-3734-9_25) -- HIGH confidence (peer-reviewed research)
- [cgeo GC Live API Discussion](https://github.com/cgeo/cgeo/discussions/9814) -- MEDIUM confidence (open-source project discussion)
