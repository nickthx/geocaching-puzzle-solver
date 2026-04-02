---
name: "Geocaching Puzzle Solver"
description: "Solve geocaching mystery/puzzle caches by identifying cipher types and producing validated final coordinates. Use when given a geocaching.com URL, pasted puzzle content, or saved HTML file containing a mystery cache."
---

# Geocaching Puzzle Solver

## What This Skill Does

Systematically solves geocaching mystery/puzzle caches through a 5-phase workflow: acquire puzzle content, identify the cipher type, decode the message, validate extracted coordinates, and produce a standardized solve report. Supports 16 cipher and encoding types with automated multi-layer decoding.

## Prerequisites

- Python 3.13+ installed
- Pillow and requests installed (`pip install Pillow requests`)
- Scripts located at `skills/geocaching-puzzle-solver/scripts/`

## Workflow: 5-Phase Solve Process

### Phase 1: Recon (Input Acquisition)

**Firecrawl path (preferred):**
1. Use Firecrawl MCP to scrape the geocaching.com URL: call the `firecrawl_scrape` tool with the cache URL
2. Save the resulting markdown to `.firecrawl/{gc_code_lowercase}.md`
3. Read the markdown file directly -- Claude parses it natively to extract:
   - Cache title (first `#` heading)
   - GC code (from `[GCxxxxx]` link pattern)
   - Owner (from "A cache by [name]" pattern)
   - Difficulty/Terrain (from star image alt text)
   - Puzzle description (content under `## Geocache Description:`)
   - Images (markdown `![](url)` patterns in description)
   - Hint (text under `**Additional Hints**`, still ROT13-encoded -- decode with `codecs.decode(text, 'rot_13')` or run `cipher_solver.py caesar --text "..." --shift 13`)
4. Apply cipher clue detection manually by checking title/owner/description for cipher keywords
5. Note hidden content limitations: Firecrawl markdown does NOT preserve HTML comments, white text, or zero-width characters (these require raw HTML analysis via Fallback A)

**Fallback path A (saved HTML file):**
1. If Firecrawl is unavailable or the page requires authentication (Premium-only caches), ask the user to save the page as an HTML file
2. Run: `python skills/geocaching-puzzle-solver/scripts/html_extractor.py extract --file saved_page.html`
3. This preserves hidden content detection (comments, white text, zero-width chars)

**Fallback path B (pasted content):**
1. User copy-pastes page source or puzzle text
2. For HTML: `python skills/geocaching-puzzle-solver/scripts/html_extractor.py extract --text "PASTED_HTML"`
3. For plain text: proceed directly to Phase 2 identification

**Output:**
- Firecrawl path: Claude's native reading of markdown (no structured JSON, but all fields available from markdown structure)
- Fallback paths: JSON from html_extractor.py with `cache_name`, `gc_code`, `placed_by`, `decrypted_hint` (auto ROT13), `long_description`, `images` (URLs), `cipher_clues` (auto-detected from keywords), `hidden_content` (comments, white text, zero-width chars)

### Phase 2: Identify (Puzzle Type Detection)

Use the extraction output to determine which cipher/encoding type(s) to try:

1. **Check `cipher_clues`** -- auto-detected keyword matches (e.g., "rot13" in title suggests Caesar)
2. **Check `decrypted_hint`** -- the ROT13-decoded hint often names the cipher directly
3. **Check `hidden_content`** -- HTML comments, white text, or zero-width characters may contain the answer or clues
4. **Analyze images** -- download puzzle images from the `images` list and run:
   - `python skills/geocaching-puzzle-solver/scripts/image_analyzer.py exif --file image.jpg` (check for GPS coordinates in EXIF)
   - `python skills/geocaching-puzzle-solver/scripts/image_analyzer.py lsb --file image.png` (check PNG for LSB steganography)
   - `python skills/geocaching-puzzle-solver/scripts/image_analyzer.py eof --file image.jpg` (check for appended data)
   - Use multimodal vision to identify visual ciphers (Pigpen symbols, Braille dots, Semaphore flags)
5. **Decision point:** select which decoder(s) to try based on the signals above

Reference: See [puzzle-types.md](puzzle-types.md) for identification signals and solving approach for all 16 supported types.

### Phase 3: Solve (Decode)

**Option A -- Automatic multi-decoder (when cipher type is uncertain):**

```
python skills/geocaching-puzzle-solver/scripts/puzzle_solver.py --text "CIPHERTEXT" --title "Cache Title" --owner "OwnerName" --gc-code "GCxxxxx" --posted "N XX XX.XXX W XXX XX.XXX"
```

This runs all 16 decoders, extracts candidate keys from title/owner/GC code, scores results by coordinate plausibility, and returns a ranked hypothesis list. Multi-layer encoding is handled recursively (up to 5 layers). Use `--no-recursive` to disable chaining.

**Option B -- Specific decoder (when cipher type is identified):**

Use the exact script and subcommand from [tools.md](tools.md). For example:
- Caesar: `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py caesar --text "URYYB" --shift 13`
- Base64: `python skills/geocaching-puzzle-solver/scripts/number_converter.py base64 --decode "SGVsbG8="`

**Key extraction:** Candidate keys are automatically derived from title, owner, and GC code. Pass additional keys with `--hints "key1,key2"` or `--keys "key1,key2"`.

### Phase 4: Validate (Coordinate Verification)

1. **Parse decoded output:**
   `python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py parse --text "DECODED_OUTPUT"`

2. **Check proximity to posted coordinates (must be within 2 miles / 3.2 km):**
   `python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py proximity --candidate "N XX XX.XXX W XXX XX.XXX" --posted "N XX XX.XXX W XXX XX.XXX"`

3. **Verify checksum if provided by the cache page:**
   `python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py checksum --coordinate "N XX XX.XXX W XXX XX.XXX" --expected NN`

4. Verify the coordinates are reasonable: on land, in an accessible area, and consistent with the cache's listed location.

### Phase 5: Report (Output)

Produce a standardized solve report using the format defined in [session-template.md](session-template.md). The output block must include all 8 fields:

```
== SOLVE REPORT ==
Cache:        [cache name]
GC Code:      [GCxxxxx]
Puzzle Type:  [cipher/encoding type identified]
Method:       [decode path, e.g., "Base64 -> ROT13 -> coordinates"]
Coordinates:
  DDM:        N XX XX.XXX W XXX XX.XXX
  DD:         N XX.XXXXXX W XXX.XXXXXX
  DMS:        N XX XX' XX.XX" W XXX XX' XX.XX"
Google Maps:  https://www.google.com/maps?q=XX.XXXXXX,-XXX.XXXXXX
Confidence:   [HIGH/MEDIUM/LOW]
Field Notes:  [caveats, alternative solutions, verification notes]
================
```

## Reference Files

- [puzzle-types.md](puzzle-types.md) -- All 16 supported cipher and encoding types with identification signals
- [tools.md](tools.md) -- Complete CLI reference for all 6 Python scripts
- [session-template.md](session-template.md) -- Fill-in-the-blank solve tracker for session progress
