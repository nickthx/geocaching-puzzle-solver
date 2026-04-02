# Phase 6: Skill Documentation - Research

**Researched:** 2026-04-01
**Domain:** Claude Code Skill authoring, documentation structure, workflow documentation
**Confidence:** HIGH

## Summary

Phase 6 is a pure documentation phase -- no code is written, no libraries are installed, no external dependencies are needed. The deliverables are five markdown files (`SKILL.md`, `puzzle-types.md`, `tools.md`, `session-template.md`, `README.md`) placed inside the existing `skills/geocaching-puzzle-solver/` directory. All source material already exists: six Python scripts with fully documented CLI interfaces, 51 passing tests, and a comprehensive stack/architecture record in CLAUDE.md.

The primary challenge is *information architecture*, not technology. SKILL.md must serve as an autonomous instruction manual that Claude Code reads when triggered by a geocaching puzzle URL. It must guide Claude through a 5-phase workflow (Recon, Identify, Solve, Validate, Report) with concrete decision points and script invocations. The supporting files (`puzzle-types.md`, `tools.md`) are reference material that SKILL.md links to -- they follow Claude Code's progressive disclosure model (Level 2 body loaded on trigger, Level 3+ files loaded on demand).

**Primary recommendation:** Structure SKILL.md as the autonomous workflow controller (2-5KB), with puzzle-types.md and tools.md as Level 3 reference files loaded only when Claude needs specific lookup data. Keep session-template.md as a fill-in-the-blank working document. README.md is human-facing, not Claude-facing.

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| DOCS-01 | SKILL.md master file instructs Claude Code through the 5-phase workflow (Recon, Identify, Solve, Validate, Report) | Skill Builder SKILL.md spec provides YAML frontmatter format, progressive disclosure structure. All 6 scripts documented with full CLI interfaces for script invocations. |
| DOCS-02 | puzzle-types.md documents all supported puzzle types with identification signals, solving approach, tools, and gotchas | CIPHER_KEYWORDS dict in html_extractor.py lists 16 cipher types with identification keywords. DECODER_REGISTRY in puzzle_solver.py lists all 16 decoders. Stack decisions document all gotchas. |
| DOCS-03 | tools.md catalogs available bash commands, Python snippets, and external web tool references | All 6 scripts' --help output captured. Subcommand interfaces fully documented. Output JSON formats verified with sample runs. |
| DOCS-04 | session-template.md provides a fill-in-the-blank working document for tracking solve progress | DOCS-06 output format spec defines required fields: cache name, GC code, puzzle type, method, coordinates, Google Maps link, confidence. |
| DOCS-05 | README.md documents invocation, example prompts, and known limitations | Known limitations documented in stack research (QR gaps, audio gaps, stego password gaps). Example prompts derivable from puzzle_solver.py CLI. |
| DOCS-06 | Every solve session ends with standardized output block (cache name, GC code, puzzle type, method, coordinates in DD/DM/DMS, Google Maps link, confidence rating, field notes) | coordinate_extractor.py outputs all three formats (DD, DDM, DMS, decimal). puzzle_solver.py outputs confidence_level. Google Maps link is `https://www.google.com/maps?q={lat},{lon}`. |
| PIPE-06 | Skill supports browser-first input mode (Claude in Chrome reads authenticated pages) with paste/file fallback when browser fails | html_extractor.py supports `--file` (saved HTML) and `--text` (inline HTML) modes. Browser skill at `.claude/skills/browser/SKILL.md` provides agent-browser automation commands. SKILL.md must document the full browser-first flow. |
</phase_requirements>

## Standard Stack

This phase produces only markdown documentation files. No libraries, packages, or runtime dependencies are involved.

### Existing Infrastructure (documented, not installed)

| Script | Lines | Subcommands | Purpose |
|--------|-------|-------------|---------|
| `coordinate_extractor.py` | 1022 | parse, substitute, proximity, checksum | Coordinate parsing, conversion, validation |
| `cipher_solver.py` | 1445 | caesar, a1z26, atbash, vigenere, morse, frequency, pigpen, bacon, railfence, playfair, braille | 11 cipher decoders |
| `number_converter.py` | 565 | number, base64, roman, t9, periodic, gematria, semaphore, nato | 8 encoding converters |
| `html_extractor.py` | 426 | extract | HTML parsing, hidden content detection |
| `image_analyzer.py` | 387 | exif, pixels, channels, enhance, lsb, eof, diff, dimensions | 8 image analysis tools |
| `puzzle_solver.py` | 913 | (top-level) | Intelligence layer orchestrator with 16 decoders |

**Total:** 4758 lines of Python across 6 scripts, 35+ subcommands.

## Architecture Patterns

### Claude Code Skill Directory Structure (Required)

Based on the Skill Builder specification at `.claude/skills/skill-builder/SKILL.md`:

```
skills/geocaching-puzzle-solver/
  SKILL.md              # REQUIRED: YAML frontmatter + workflow instructions (2-5KB)
  README.md             # Human-readable: invocation, examples, limitations
  puzzle-types.md       # Level 3 reference: all 16+ puzzle types
  tools.md              # Level 3 reference: all scripts with CLI interfaces
  session-template.md   # Working document: fill-in-the-blank solve tracker
  scripts/              # EXISTING: all Python scripts (unchanged)
    coordinate_extractor.py
    cipher_solver.py
    number_converter.py
    html_extractor.py
    image_analyzer.py
    puzzle_solver.py
```

### Pattern 1: YAML Frontmatter (REQUIRED for SKILL.md)

Every SKILL.md must start with exactly two fields:

```yaml
---
name: "Geocaching Puzzle Solver"
description: "Solve geocaching mystery/puzzle caches by identifying cipher types and producing validated final coordinates. Use when given a geocaching.com URL, pasted puzzle content, or saved HTML file containing a mystery cache."
---
```

**Constraints from Skill Builder spec:**
- `name`: max 64 characters
- `description`: max 1024 characters, must include WHAT and WHEN
- Only `name` and `description` are recognized -- no other fields (version, tags, etc.)

### Pattern 2: Progressive Disclosure (3 Levels)

| Level | File | Loaded When | Target Size |
|-------|------|-------------|-------------|
| 1 | YAML frontmatter | Always (startup) | ~200 chars |
| 2 | SKILL.md body | Skill triggered | 2-5 KB |
| 3 | puzzle-types.md, tools.md | On-demand reference | Variable |

SKILL.md must be lean (2-5KB per spec). Large reference tables go in puzzle-types.md and tools.md, linked from SKILL.md so Claude loads them only when needed.

### Pattern 3: 5-Phase Solve Workflow Structure

The workflow documented in SKILL.md must follow this structure:

```
Phase 1: Recon (Input Acquisition)
  - Browser-first: navigate to URL, save HTML, run html_extractor.py --file
  - Fallback: accept pasted content, run html_extractor.py --text
  - Output: metadata dict (title, GC code, owner, hint, description, images, cipher_clues)

Phase 2: Identify (Puzzle Type Detection)
  - Check cipher_clues from html_extractor output
  - Check hint (auto-decrypted ROT13)
  - Check hidden content (comments, zero-width, white text)
  - Visual inspection of images (Claude multimodal)
  - Run image_analyzer.py for EXIF, LSB, EOF
  - Consult puzzle-types.md for identification signals
  - Decision point: which cipher/encoding type(s) to try

Phase 3: Solve (Decode)
  - Option A: Run puzzle_solver.py --text for automatic multi-decoder
  - Option B: Run specific decoder from cipher_solver.py / number_converter.py
  - Extract candidate keys from page context
  - Handle multi-layer encoding (recursive decode)

Phase 4: Validate (Coordinate Verification)
  - Run coordinate_extractor.py parse on decoded output
  - Run coordinate_extractor.py proximity against posted coordinates
  - Run coordinate_extractor.py checksum if checksum provided
  - Verify coordinates are on land, accessible, reasonable

Phase 5: Report (Output)
  - Fill session-template.md with results
  - Produce standardized output block per DOCS-06
  - Include Google Maps link
  - State confidence level
```

### Pattern 4: Browser-First Input Workflow (PIPE-06)

SKILL.md must document this specific flow:

1. **Browser available:** Claude uses browser automation (agent-browser or MCP browser tools) to navigate to geocaching.com URL while user is logged in. Claude saves the page source HTML to a temp file. Claude invokes `html_extractor.py extract --file <saved.html>`.

2. **Browser unavailable / fails:** Claude asks user to:
   - Copy-paste the page source HTML, then Claude invokes `html_extractor.py extract --text "<pasted>"`, OR
   - Save the page as HTML file and provide the path, then Claude invokes `html_extractor.py extract --file <path>`

3. **Image handling:** After extraction, Claude downloads images from URLs in the extraction output (using requests or browser) and analyzes them with `image_analyzer.py`.

### Pattern 5: Standardized Output Block (DOCS-06)

Every solve session must end with this structured output:

```
== SOLVE REPORT ==
Cache:        [cache name]
GC Code:      [GCxxxxx]
Puzzle Type:  [cipher/encoding type]
Method:       [decode path, e.g., "Base64 -> ROT13 -> coordinates"]
Coordinates:
  DDM:        N XX XX.XXX W XXX XX.XXX
  DD:         N XX.XXXXXX W XXX.XXXXXX
  DMS:        N XX XX' XX.XX" W XXX XX' XX.XX"
Google Maps:  https://www.google.com/maps?q=XX.XXXXXX,-XXX.XXXXXX
Confidence:   [HIGH/MEDIUM/LOW]
Field Notes:  [any caveats, alternative solutions, or verification notes]
================
```

### Anti-Patterns to Avoid

- **Monolithic SKILL.md:** Do NOT put all 16 cipher type details and 35+ CLI commands in SKILL.md. Link to puzzle-types.md and tools.md instead.
- **Code duplication in docs:** Do NOT duplicate script logic in documentation. Reference the scripts by their CLI interfaces.
- **Missing decision points:** The workflow MUST include decision points ("If cipher_clues suggest X, try Y first") not just a linear sequence.
- **Ambiguous file paths:** All script paths in documentation must use the relative path from the skill root: `scripts/cipher_solver.py`, not absolute paths.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Puzzle type identification guide | Free-form description per cipher | Structured table per cipher with: signals, approach, tool, gotchas | Consistent format enables Claude to quickly match patterns |
| CLI reference | Prose descriptions of arguments | Exact `python script.py subcommand --arg value` examples with sample output | Claude Code executes these verbatim; ambiguity causes errors |
| Coordinate format generation | Manual DD/DDM/DMS formatting | Reference coordinate_extractor.py parse output which provides all formats | Already handles all edge cases (sign, padding, precision) |
| Google Maps link | Manual URL construction | Template: `https://www.google.com/maps?q={decimal_lat},{decimal_lon}` | Decimal format from coordinate_extractor.py `decimal` field |

## Common Pitfalls

### Pitfall 1: SKILL.md Too Large for Efficient Loading
**What goes wrong:** SKILL.md exceeds 5KB and slows Claude's skill matching
**Why it happens:** Temptation to include all cipher details and CLI references inline
**How to avoid:** Keep SKILL.md to workflow instructions only (2-5KB). All reference tables go in puzzle-types.md and tools.md, linked with `See [puzzle-types.md](puzzle-types.md)`.
**Warning signs:** SKILL.md exceeds 200 lines

### Pitfall 2: Description Field Missing "When" Clause
**What goes wrong:** Claude does not trigger the skill when user provides a geocaching URL
**Why it happens:** Description only says "what" but not "when"
**How to avoid:** Description must include trigger conditions: "Use when given a geocaching.com URL, pasted puzzle content, or saved HTML file containing a mystery cache."
**Warning signs:** Description reads like a feature list without trigger words

### Pitfall 3: Script Invocations Use Wrong Working Directory
**What goes wrong:** Claude runs `python scripts/cipher_solver.py` but CWD is not the skill directory
**Why it happens:** Claude Code's working directory is the project root, not the skill folder
**How to avoid:** All script invocations in SKILL.md must use the full relative path from project root: `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py`
**Warning signs:** "No such file or directory" errors during execution

### Pitfall 4: Session Template Missing Required Fields
**What goes wrong:** Solve report is incomplete; user has to manually add fields
**Why it happens:** Template does not match the standardized output block spec (DOCS-06)
**How to avoid:** Session template must include ALL fields from the DOCS-06 spec: cache name, GC code, puzzle type, method, coordinates in DD/DM/DMS, Google Maps link, confidence rating, field notes
**Warning signs:** Output block missing any of the 8 required fields

### Pitfall 5: Browser Workflow Assumes Browser Is Always Available
**What goes wrong:** Workflow fails silently when browser automation is not installed or blocked
**Why it happens:** SKILL.md only documents the happy path (browser works)
**How to avoid:** SKILL.md must document the fallback path with equal prominence: if browser fails, ask user to paste or provide HTML file
**Warning signs:** No "if browser unavailable" section in Recon phase

### Pitfall 6: Puzzle Types Doc Missing Visual Ciphers
**What goes wrong:** Pigpen, Braille, Semaphore are visual ciphers that Claude identifies via multimodal vision, but docs only describe text-based identification
**Why it happens:** Documentation assumes all identification happens via keyword matching
**How to avoid:** puzzle-types.md must note which ciphers are visually identified (Pigpen symbols, Braille dots, Semaphore flags) and instruct Claude to describe what it sees in the image, then match to the cipher type
**Warning signs:** No "visual identification" column in puzzle types table

### Pitfall 7: Windows Path Issues in Examples
**What goes wrong:** Example commands fail on Windows due to backslash/space issues
**Why it happens:** Documentation uses Unix-style paths or doesn't quote paths with spaces
**How to avoid:** Use forward slashes in all path examples (Python handles them on Windows). Quote any paths that might contain spaces.
**Warning signs:** Unquoted paths in example invocations

## Code Examples

These are the actual script invocations that SKILL.md and tools.md must reference:

### Full Automated Solve (puzzle_solver.py)
```bash
python skills/geocaching-puzzle-solver/scripts/puzzle_solver.py \
  --text "CIPHERTEXT_HERE" \
  --title "Cache Title" \
  --owner "OwnerName" \
  --gc-code "GC12345" \
  --posted "N 40 30.000 W 074 30.000" \
  --hints "caesar,base64"
```

Output format:
```
caesar -> N 40 30.123 W 074 30.456 (HIGH)
---
[{"rank": 1, "score": 85.3, "confidence_level": "HIGH", "decode_path": [...], ...}]
```

### HTML Extraction (html_extractor.py)
```bash
# From saved file (browser-first path)
python skills/geocaching-puzzle-solver/scripts/html_extractor.py extract --file saved_page.html

# From pasted content (fallback path)
python skills/geocaching-puzzle-solver/scripts/html_extractor.py extract --text "<html>...</html>"
```

### Coordinate Parsing (coordinate_extractor.py)
```bash
# Parse coordinates from text
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py parse --text "N 40 30.123 W 074 30.456"

# Formula substitution
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py substitute \
  --template "N 40 0A.BCD W 074 0E.FGH" \
  --values '{"A":3,"B":5,"C":1,"D":2,"E":7,"F":4,"G":8,"H":9}'

# Proximity check
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py proximity \
  --candidate "N 40 30.123 W 074 30.456" \
  --posted "N 40 30.000 W 074 30.000"
```

### Specific Cipher Decode (cipher_solver.py)
```bash
# Caesar/ROT13
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py caesar --text "URYYB" --shift 13

# Vigenere with key
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py vigenere --text "CIPHERTEXT" --key "SECRET"

# Morse code
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py morse --text ".... . .-.. .-.. ---"

# Playfair with candidate keys
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py playfair "CIPHERTEXT" --try-keys key1 key2 key3
```

### Encoding Conversions (number_converter.py)
```bash
# Base64 decode
python skills/geocaching-puzzle-solver/scripts/number_converter.py base64 --decode "SGVsbG8="

# Hex to ASCII
python skills/geocaching-puzzle-solver/scripts/number_converter.py number hex ascii --decode "48656C6C6F"

# T9 decode
python skills/geocaching-puzzle-solver/scripts/number_converter.py t9 "4433555555666"

# Word value / gematria
python skills/geocaching-puzzle-solver/scripts/number_converter.py gematria "HELLO"
```

### Image Analysis (image_analyzer.py)
```bash
# EXIF/GPS extraction
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py exif --file image.jpg

# LSB steganography (PNG only)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py lsb --file image.png --bytes 500

# EOF appended data
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py eof --file image.jpg

# Enhanced visibility
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py enhance --file image.png --brightness 5.0 --contrast 5.0
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Inline puzzle instructions in root CLAUDE.md | Modular skill folder with SKILL.md entry point | Phase 6 (current) | Claude Code skill system supports progressive disclosure; root CLAUDE.md becomes a reference pointer (Phase 7) |
| Manual cipher identification | Automated cipher_clues from html_extractor.py CIPHER_KEYWORDS | Phase 4 | 16 cipher types auto-detected from page content keywords |
| Single-layer decoding only | Recursive multi-layer decode up to 5 layers | Phase 5 | Handles Base64 -> ROT13 -> coordinates chains automatically |

## Supported Puzzle Types (for puzzle-types.md)

All 16 decoder types that must be documented:

### Ciphers (via cipher_solver.py)
| Type | Subcommand | Key Required | Visual | Identification Signals |
|------|-----------|-------------|--------|----------------------|
| Caesar/ROT-N | caesar | No | No | "rotation", "shift", "ROT13", numbers offset by consistent amount |
| A1Z26 | a1z26 | No | No | Number sequences 1-26, dash-separated numbers |
| Atbash | atbash | No | No | "reverse alphabet", letter substitution with Z=A pattern |
| Vigenere | vigenere | Yes | No | "vigenere", "polyalphabetic", repeating key pattern in frequency analysis |
| Morse | morse | No | No | Dots/dashes, ".-", "dit/dah", binary 0/1 patterns |
| Frequency Analysis | frequency | No | No | Monoalphabetic substitution, consistent letter-for-letter replacement |
| Pigpen | pigpen | No | Yes | Grid-like symbols with dots, Masonic/Freemason references |
| Bacon | bacon | No | Partial | Two-typeface text (bold/italic), A/B binary groups of 5 |
| Rail Fence | railfence | No | No | "zigzag", "rail fence", transposed text |
| Playfair | playfair | Yes | No | "playfair", digraph patterns, no J in ciphertext |
| Braille | braille | No | Yes | Raised dot patterns in 2x3 grids |

### Encodings (via number_converter.py)
| Type | Subcommand | Visual | Identification Signals |
|------|-----------|--------|----------------------|
| Base64 | base64 | No | Alphanumeric + /+ ending with = or == |
| Binary | number (binary) | No | Strings of 0s and 1s in groups of 8 |
| Hex | number (hex) | No | Characters 0-9 A-F, pairs of characters |
| Roman | roman | No | I, V, X, L, C, D, M combinations |
| T9/Phone | t9 | No | Digit sequences 2-9 with repeated digits (e.g., 44 33 555) |
| Periodic Table | periodic | No | Element symbols (Fe, Au, Cu) or atomic numbers |
| Gematria | gematria | No | "word value", "letter sum", A=1 Z=26 |
| Semaphore | semaphore | Yes | Flag position diagrams, compass directions |
| NATO | nato | No | "Alpha Bravo Charlie", phonetic alphabet words |

## Open Questions

1. **Browser automation availability**
   - What we know: The browser skill exists at `.claude/skills/browser/SKILL.md` with `agent-browser` commands. html_extractor.py accepts `--file` for saved HTML.
   - What's unclear: Whether `agent-browser` is installed and functional on this machine. The browser skill may be a reference pattern but not an installed tool.
   - Recommendation: SKILL.md should document browser automation as the primary path but with equal-weight fallback to paste/file mode. The planner should check for agent-browser availability.

2. **SKILL.md size budget**
   - What we know: Skill Builder spec recommends 2-5KB. The workflow has 5 phases with decision points, plus browser-first documentation.
   - What's unclear: Whether 5KB is sufficient for the full workflow with decision trees.
   - Recommendation: Target 3-4KB for SKILL.md body. Move all cipher details to puzzle-types.md and all CLI details to tools.md. SKILL.md references them.

## Environment Availability

> This phase produces only markdown files. No external dependencies required for execution.

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python scripts | Documented in tools.md | Already built | 6 scripts, 4758 lines | N/A |
| agent-browser | PIPE-06 browser-first workflow | Unknown | Unknown | Paste/file fallback documented |

**Missing dependencies with no fallback:** None.

**Missing dependencies with fallback:**
- agent-browser: May not be installed. SKILL.md documents paste/file fallback with equal prominence.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.2 |
| Config file | tests/.pytest_cache/ (auto-generated) |
| Quick run command | `python -m pytest tests/ -x --tb=short -q` |
| Full suite command | `python -m pytest tests/ -v` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| DOCS-01 | SKILL.md has YAML frontmatter with name + description | smoke | Check file exists and starts with `---` | Wave 0 |
| DOCS-01 | SKILL.md documents 5-phase workflow | manual-only | Human review: verify Recon, Identify, Solve, Validate, Report sections exist | N/A |
| DOCS-02 | puzzle-types.md covers all 16 decoder types | smoke | `python -c "import json; ..."` count entries | Wave 0 |
| DOCS-03 | tools.md catalogs all 6 scripts | smoke | Check file contains all script names | Wave 0 |
| DOCS-04 | session-template.md has all DOCS-06 fields | smoke | Check file contains required field names | Wave 0 |
| DOCS-05 | README.md exists with invocation section | smoke | Check file exists and contains "Usage" or "Invocation" | Wave 0 |
| DOCS-06 | Output block has all 8 required fields | manual-only | Human review of session-template.md | N/A |
| PIPE-06 | SKILL.md documents browser-first and fallback | manual-only | Human review: verify both paths documented | N/A |

### Sampling Rate
- **Per task commit:** Check files exist and contain expected section headers
- **Per wave merge:** Full manual review of all 5 documentation files
- **Phase gate:** All 5 files exist, SKILL.md has valid YAML frontmatter, all scripts referenced

### Wave 0 Gaps
- [ ] `tests/test_skill_docs.py` -- smoke tests: file existence, YAML frontmatter validation, section header checks, script name presence in tools.md
- Note: Most DOCS requirements are documentation quality checks that require manual review, not automated testing. Smoke tests verify structure only.

## Sources

### Primary (HIGH confidence)
- `.claude/skills/skill-builder/SKILL.md` -- Claude Code Skill specification: YAML frontmatter format, progressive disclosure architecture, directory structure requirements, content best practices
- `.claude/skills/browser/SKILL.md` -- Browser automation skill: agent-browser commands for browser-first workflow
- All 6 Python scripts' `--help` output -- Complete CLI interface documentation captured via subprocess
- Sample script outputs (caesar, coordinate parse, base64 decode, gematria) -- Verified JSON output formats

### Secondary (MEDIUM confidence)
- `.planning/phases/05-intelligence-layer/05-01-SUMMARY.md` and `05-02-SUMMARY.md` -- Intelligence layer architecture, decoder registry, scoring system
- `.planning/REQUIREMENTS.md` -- DOCS-01 through DOCS-06 and PIPE-06 requirement definitions
- `CLAUDE.md` stack section -- Complete technology stack with Pillow/requests versions, stdlib module inventory, capability maps

### Tertiary (LOW confidence)
- None. All findings sourced from project artifacts.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- no stack involved; all scripts already exist and are documented
- Architecture: HIGH -- Skill Builder spec is authoritative and detailed; progressive disclosure model is well-defined
- Pitfalls: HIGH -- derived from Skill Builder validation checklist and project-specific Windows/path concerns

**Research date:** 2026-04-01
**Valid until:** 2026-05-01 (stable -- documentation phase with no external dependency drift)
