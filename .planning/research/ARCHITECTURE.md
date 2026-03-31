# Architecture Patterns

**Domain:** Claude Code skill system for geocaching puzzle solving
**Researched:** 2026-03-31

## Recommended Architecture

A Claude Code skill at `.claude/skills/geocaching-puzzle-solver/` that uses SKILL.md as the orchestration entry point and delegates to standalone Python CLI scripts in a `scripts/` subdirectory. Claude Code reads SKILL.md, which teaches it the solve workflow (Recon, Identify, Solve, Validate, Report). At each pipeline stage, Claude decides which script(s) to invoke via Bash, reads their stdout, reasons over the output, and decides the next step. The scripts are stateless tools; Claude is the stateful orchestrator.

```
.claude/skills/geocaching-puzzle-solver/
|
|-- SKILL.md                      # Entry point: workflow + invocation instructions
|-- references/
|   |-- puzzle-types.md           # Cipher/encoding identification reference
|   |-- tools-catalog.md          # External tool references (dcode.fr, etc.)
|   |-- coordinate-formats.md     # Coordinate systems and validation rules
|-- scripts/
|   |-- cipher_solver.py          # Decode ciphers given type + input
|   |-- number_converter.py       # ASCII/hex/binary/base64/morse/A1Z26/etc.
|   |-- coordinate_extractor.py   # Extract + validate coordinates from text
|   |-- image_analyzer.py         # EXIF, steganography, QR, channel separation
|   |-- html_extractor.py         # Parse geocaching.com HTML for puzzle content
|-- templates/
|   |-- session-template.md       # Working document for tracking solve progress
```

### How Claude Code Reads and Orchestrates

**Confidence: HIGH** (verified against official Claude Code skills documentation at code.claude.com/docs/en/skills)

1. **Discovery**: Claude Code scans `.claude/skills/*/SKILL.md` frontmatter. The skill's `description` field tells Claude when to activate it (e.g., "Solve geocaching puzzle caches. Use when given a geocaching.com URL, GC code, or pasted puzzle content.")

2. **Activation**: When the user says "solve this geocaching puzzle" or invokes `/geocaching-puzzle-solver`, Claude loads the full SKILL.md body into context (~300-400 lines of workflow instructions).

3. **Progressive disclosure**: The `references/` files (puzzle-types.md, etc.) are NOT loaded at activation. SKILL.md tells Claude where they are and when to read them. Claude uses the Read tool to load them on demand -- e.g., only loading puzzle-types.md during the Identification phase.

4. **Script execution**: Claude invokes scripts via Bash tool. The `allowed-tools` frontmatter grants permission: `Bash(python *)` allows Claude to run any Python command without per-use approval. Scripts print results to stdout. Claude reads stdout and reasons over it.

5. **`${CLAUDE_SKILL_DIR}` variable**: SKILL.md can reference scripts using this runtime substitution, which resolves to the skill's directory path. This makes script paths portable regardless of where the project lives on disk.

6. **Session template**: Claude copies `templates/session-template.md` to a working location and fills it in as the solve progresses, creating a persistent record of the solve attempt.

### SKILL.md Frontmatter

```yaml
---
name: geocaching-puzzle-solver
description: >
  Solve geocaching mystery/puzzle caches. Use when given a geocaching.com URL,
  GC code, pasted puzzle description, or when the user asks to solve a
  geocaching puzzle. Identifies cipher types, decodes content, extracts and
  validates final coordinates.
allowed-tools: Bash(python *), Read, Write, Glob, Grep
argument-hint: "[URL or GC code or paste puzzle content]"
---
```

## Component Boundaries

| Component | Responsibility | Inputs | Outputs | Communicates With |
|-----------|---------------|--------|---------|-------------------|
| **SKILL.md** | Orchestration workflow, phase sequencing, decision logic | User prompt + `$ARGUMENTS` | Instructions to Claude's reasoning | All other components (via Claude) |
| **references/puzzle-types.md** | Cipher/encoding identification patterns, visual examples | Read by Claude on demand | Knowledge for cipher identification | Claude's reasoning during Identify phase |
| **references/tools-catalog.md** | External tool URLs, when to use each | Read by Claude on demand | Fallback strategies when scripts fail | Claude's reasoning |
| **references/coordinate-formats.md** | Coordinate systems, validation rules, sanity checks | Read by Claude on demand | Validation criteria | Claude's reasoning during Validate phase |
| **scripts/html_extractor.py** | Parse geocaching.com page HTML, extract description, hint, images, metadata, hidden content | `--html <file>` or `--url <url>` | JSON to stdout: `{title, gc_code, owner, difficulty, terrain, posted_coords, description, hint_rot13, hint_decoded, images[], hidden_text[], html_comments[]}` | Feeds Recon phase |
| **scripts/cipher_solver.py** | Decode a cipher given explicit type and parameters | `--type caesar --shift 13 --input "text"` or `--type vigenere --key "WORD" --input "text"` | Decoded plaintext to stdout | Feeds Solve phase |
| **scripts/number_converter.py** | Convert between number/encoding systems | `--from binary --to ascii --input "01001110"` or `--from a1z26 --input "14 15 18 20 8"` | Converted text to stdout | Feeds Solve phase |
| **scripts/image_analyzer.py** | EXIF extraction, stego checks, QR scan, channel separation, LSB, color extraction | `--file image.png --checks all` or `--file image.png --checks exif,qr,lsb` | JSON to stdout: `{exif: {}, qr_codes: [], stego_hints: [], lsb_output_path: "", channels: {}}` | Feeds Recon + Solve phases |
| **scripts/coordinate_extractor.py** | Find coordinate patterns in text, validate format, check distance from posted coords | `--text "decoded output" --posted "N 40 07.000 W 083 07.000"` | JSON to stdout: `{candidates: [{coords, format, valid, distance_miles}]}` | Feeds Validate phase |
| **templates/session-template.md** | Structured working document for solve progress tracking | Copied and filled by Claude | Solve report (final output to user) | Written by Claude across all phases |

## Data Flow

The pipeline is NOT a rigid linear chain. Claude is the intelligent router that decides which scripts to call, in what order, and how many times. The phases below represent the typical happy path, but Claude can loop, skip, or revisit phases based on what it discovers.

```
USER INPUT (URL / GC code / pasted content)
    |
    v
[Phase 1: RECON]
    |-- If URL/GC code: Browser automation to read page (Claude in Chrome)
    |       |-- Fallback: User pastes HTML, Claude saves to temp file
    |       v
    |-- html_extractor.py --html <saved_page.html>
    |       |-- Returns: title, description, hint, images, hidden content
    |       v
    |-- image_analyzer.py --file <each_image> --checks all
    |       |-- Returns: EXIF data, QR codes, stego hints per image
    |       v
    |-- Claude synthesizes all recon data
    |
    v
[Phase 2: IDENTIFY]
    |-- Claude reads references/puzzle-types.md
    |-- Claude matches recon data against known cipher patterns
    |-- Claude determines: cipher type, encoding, key hints, layer count
    |-- Confidence assessment: HIGH / MEDIUM / LOW / GUESS
    |
    v
[Phase 3: SOLVE] (may loop multiple times for multi-layer puzzles)
    |-- cipher_solver.py --type <identified_type> --input <content> [--key <key>]
    |       |-- Returns: decoded text
    |       v
    |-- number_converter.py --from <encoding> --to ascii --input <content>
    |       |-- Returns: converted text
    |       v
    |-- Claude checks: Does output look like coordinates or another cipher layer?
    |       |-- If another layer: GOTO Phase 2 (re-identify inner layer)
    |       |-- If coordinates visible: continue to Phase 4
    |       |-- If stuck: try alternative cipher types, read tools-catalog.md
    |
    v
[Phase 4: VALIDATE]
    |-- coordinate_extractor.py --text <decoded_output> --posted <posted_coords>
    |       |-- Returns: candidate coordinates, validity, distance
    |       v
    |-- Claude checks:
    |       |-- Minutes in range 00.000-59.999?
    |       |-- Within 2 miles of posted coordinates?
    |       |-- (Optional) Browser: open Google Maps to verify plausible location
    |       |-- (Optional) Browser: check GeoCheck.org if link on cache page
    |
    v
[Phase 5: REPORT]
    |-- Claude fills session-template.md with all findings
    |-- Structured output: Recon Notes, Identification, Solution Walkthrough,
    |   Final Coordinates, Validation, Confidence Level
    |-- Returns formatted report to user
```

### Error and Fallback Flow

```
Script returns error or empty output
    |
    v
Claude reads stderr, diagnoses issue
    |
    |-- Missing dependency? --> Inform user, suggest: pip install <package>
    |-- Malformed input? --> Claude reformats and retries
    |-- Cipher type wrong? --> Try next most likely cipher type
    |-- All scripts fail? --> Claude falls back to native reasoning
    |       (Claude knows all these ciphers natively; scripts are
    |        for automation speed, not capability gating)
    |
    v
If native reasoning also fails:
    |-- Claude reads references/tools-catalog.md
    |-- Recommends external tools (dcode.fr, CacheSleuth, quipqiup)
    |-- Reports partial progress and what was tried
```

## Patterns to Follow

### Pattern 1: Stateless CLI Scripts with JSON Output

**What:** Each Python script is a standalone CLI tool. It accepts input via command-line arguments, does one job, and prints structured output to stdout. No shared state between scripts. No imports between scripts.

**Why:** Claude Code invokes scripts via Bash tool. It reads stdout. JSON output is trivially parseable by Claude. Statelessness means scripts never break each other and order of invocation does not matter.

**Confidence: HIGH** (this is the documented pattern in Claude Code skills; verified via official docs and Anthropic's own skills repo which is 84% Python)

**Example:**

```python
#!/usr/bin/env python3
"""cipher_solver.py -- Decode ciphers given type and parameters."""
import argparse
import json
import sys

def caesar_decode(text: str, shift: int) -> str:
    result = []
    for ch in text:
        if ch.isalpha():
            base = ord('A') if ch.isupper() else ord('a')
            result.append(chr((ord(ch) - base - shift) % 26 + base))
        else:
            result.append(ch)
    return ''.join(result)

def main():
    parser = argparse.ArgumentParser(description='Decode ciphers')
    parser.add_argument('--type', required=True, choices=[
        'caesar', 'rot13', 'atbash', 'vigenere', 'a1z26', 'railfence'
    ])
    parser.add_argument('--input', required=True, help='Text to decode')
    parser.add_argument('--shift', type=int, default=13, help='Shift for Caesar')
    parser.add_argument('--key', help='Key for Vigenere')
    args = parser.parse_args()

    # ... dispatch to appropriate decoder ...
    if args.type in ('caesar', 'rot13'):
        shift = 13 if args.type == 'rot13' else args.shift
        result = caesar_decode(args.input, shift)
    # ... other cipher types ...

    output = {"cipher": args.type, "input": args.input, "decoded": result}
    print(json.dumps(output))

if __name__ == '__main__':
    main()
```

### Pattern 2: Claude as Intelligent Router (Not Rigid Pipeline)

**What:** SKILL.md defines phases but does NOT enforce a strict linear pipeline. Claude decides which scripts to call, in what order, how many times, and whether to skip or revisit phases. The workflow is a guide, not a state machine.

**Why:** Geocaching puzzles are wildly diverse. A rigid pipeline would fail on multi-layer puzzles, puzzles that mix image and text clues, or puzzles where the hint reveals the cipher type immediately. Claude's reasoning is the glue that adapts the workflow to each unique puzzle.

**Confidence: HIGH** (this is how Claude Code skills work by design -- skills provide instructions, Claude decides execution)

**Example in SKILL.md:**

```markdown
## Workflow

Follow these phases in order, but loop back or skip as needed:

### Phase 1: Recon
Extract everything from the cache page. Run:
- `python ${CLAUDE_SKILL_DIR}/scripts/html_extractor.py --html <file>`
- `python ${CLAUDE_SKILL_DIR}/scripts/image_analyzer.py --file <img> --checks all`

If the hint or title immediately reveals the cipher type, skip to Phase 3.

### Phase 2: Identify
Read `${CLAUDE_SKILL_DIR}/references/puzzle-types.md` and match against recon data.
If you already know the cipher type from Phase 1, confirm and proceed.

### Phase 3: Solve
...
```

### Pattern 3: Progressive Reference Loading

**What:** Keep SKILL.md under 500 lines. Move detailed reference material (puzzle-types.md at ~200-300 lines, coordinate-formats.md, tools-catalog.md) into `references/`. SKILL.md tells Claude what each file contains and when to load it.

**Why:** Claude Code uses progressive disclosure. Skill descriptions cost ~100 tokens at rest. Full SKILL.md loads at ~5k tokens when activated. Reference files load on demand. A 300-line puzzle-types.md only enters context when Claude is actually identifying a cipher -- not during validation or reporting. This keeps the context window efficient.

**Confidence: HIGH** (this is the officially documented pattern: "Keep SKILL.md under 500 lines. Move detailed reference material to separate files.")

### Pattern 4: argparse with stdlib Only

**What:** All scripts use Python's built-in `argparse` for CLI argument parsing. No Click, no Typer, no external dependencies for the CLI layer. The only allowed external packages are `requests` and `Pillow` (for image_analyzer.py), per project constraints.

**Why:** Zero setup friction. The user already has Python 3, Pillow, and requests installed. argparse ships with Python. Every script can run immediately without `pip install` for the CLI framework. Click/Typer add nothing here because Claude is the only "user" of these scripts -- it does not need rich terminal formatting or autocompletion.

**Confidence: HIGH** (project constraint from PROJECT.md: "Dependencies: Python scripts limited to stdlib + requests + Pillow only")

### Pattern 5: Errors to stderr, Data to stdout

**What:** Scripts print structured JSON results to stdout. Errors, warnings, and diagnostic messages go to stderr. Exit code 0 for success, non-zero for failure.

**Why:** Claude Code captures stdout and stderr separately. Clean stdout means Claude can reliably parse JSON output. Diagnostic info on stderr helps Claude debug failures without corrupting the data channel.

```python
import sys
import json

# Data output (Claude parses this)
print(json.dumps({"decoded": "N 40 07.407 W 083 07.407"}))

# Diagnostic output (Claude reads if troubleshooting)
print("Warning: Input contained non-ASCII characters, stripped", file=sys.stderr)

# Error signaling
sys.exit(0)  # success
sys.exit(1)  # failure
```

## Anti-Patterns to Avoid

### Anti-Pattern 1: Monolithic Solver Script

**What:** One giant Python script that handles all cipher types, image analysis, coordinate extraction, and HTML parsing in a single file.

**Why bad:** Exceeds the 500-line file limit. Claude would need to invoke it with complex flag combinations. Failures in one area (e.g., Pillow not installed) break all functionality. Impossible to test or extend individual capabilities.

**Instead:** One script per domain boundary (ciphers, numbers, images, coordinates, HTML). Each script is independently testable and independently replaceable.

### Anti-Pattern 2: Scripts that Import Each Other

**What:** `cipher_solver.py` imports functions from `number_converter.py`, creating a dependency graph between scripts.

**Why bad:** Scripts are invoked via Bash as standalone processes. Import paths break when Claude runs them from different working directories. Shared state creates coupling. If one script changes its API, dependent scripts break silently.

**Instead:** Each script is fully self-contained. If cipher_solver needs to convert a number, Claude calls number_converter separately and feeds the output into cipher_solver. Claude is the integration layer.

### Anti-Pattern 3: Rigid State Machine Pipeline

**What:** Enforcing Phase 1 -> Phase 2 -> Phase 3 -> Phase 4 with no backtracking or skipping.

**Why bad:** A puzzle with "ROT13" in the title does not need a full identification phase. A multi-layer puzzle needs to loop Phase 2-3 multiple times. A puzzle with only an image needs to start with image analysis, not HTML extraction. Rigid pipelines cannot handle the diversity of geocaching puzzles.

**Instead:** Define phases as a guide in SKILL.md. Let Claude decide execution order based on what it discovers. Claude is better at adaptive routing than any hardcoded state machine.

### Anti-Pattern 4: Storing State in Files Between Script Calls

**What:** `html_extractor.py` writes a JSON file to disk, then `cipher_solver.py` reads that file.

**Why bad:** Creates hidden coupling through the filesystem. File paths can conflict. Temp files accumulate. Claude already reads stdout -- there is no need for intermediate files except for binary data (images).

**Instead:** Scripts output to stdout. Claude captures output and passes relevant pieces as arguments to the next script. The only exception is image files, which must be saved to disk because they are binary.

### Anti-Pattern 5: Putting All Cipher Knowledge in Python

**What:** Encoding every cipher identification heuristic and every puzzle-solving strategy into Python scripts, making Claude a dumb dispatcher.

**Why bad:** Claude already knows all these ciphers natively from training data. The scripts exist for automation and precision (exact shift values, pixel-level image analysis, regex coordinate extraction), NOT for knowledge. Duplicating Claude's cipher knowledge in Python code is wasted effort and creates a maintenance burden.

**Instead:** Scripts handle mechanical operations (decode this Caesar with shift 13, extract EXIF from this image, find coordinates matching this regex). Claude handles reasoning (what cipher is this? what is the key? is this output meaningful? should I try a different approach?).

## Scalability Considerations

| Concern | Current (single puzzles) | At 10+ puzzles/session | Future extensions |
|---------|--------------------------|------------------------|-------------------|
| **Context window** | ~5k tokens for SKILL.md + 2-3k per reference file loaded | Compact between puzzles; references stay cached | Consider `context: fork` for isolation if context bloat becomes an issue |
| **Script performance** | Sub-second for all text operations; 1-3s for image analysis | No concern; scripts are stateless and independent | Could parallelize image analysis across multiple images |
| **New cipher types** | Add a function to cipher_solver.py | No architectural change needed | If cipher_solver.py exceeds 500 lines, split into cipher_classic.py and cipher_modern.py |
| **New puzzle modalities** | Add a new script (e.g., audio_analyzer.py) | No architectural change needed | Keep one-script-per-domain boundary |
| **Browser automation** | Claude in Chrome reads pages directly | Same approach; stateless per puzzle | If browser fails, HTML paste fallback is already designed |

## Suggested Build Order

Build order is driven by dependency chains: later scripts need earlier scripts' output patterns to be stable.

### Tier 1: Foundation (no dependencies between these; build in parallel)

| Component | Rationale |
|-----------|-----------|
| `SKILL.md` (skeleton) | Defines the workflow that all other components serve. Even a minimal version enables testing the activation and invocation flow. |
| `scripts/number_converter.py` | Zero external dependencies (stdlib only). Smallest scope. Most cipher solves end with a number-to-text conversion step, so this is used everywhere. |
| `scripts/coordinate_extractor.py` | Zero external dependencies. Every solve ends with coordinate validation. Getting the output format right early means all other scripts can target it. |

### Tier 2: Core Solvers (depend on Tier 1 output format conventions)

| Component | Rationale | Dependency |
|-----------|-----------|------------|
| `scripts/cipher_solver.py` | Core decode engine. Covers 60-70% of puzzle types (substitution ciphers, transposition ciphers). | Output feeds into coordinate_extractor.py |
| `references/puzzle-types.md` | Claude needs this to identify ciphers before calling cipher_solver.py. | Referenced by SKILL.md |
| `references/coordinate-formats.md` | Claude needs this for validation rules. | Referenced by SKILL.md |

### Tier 3: Input Processing (depend on Tier 1-2 being testable)

| Component | Rationale | Dependency |
|-----------|-----------|------------|
| `scripts/html_extractor.py` | Requires `requests` for URL fetching. Parses geocaching.com pages. | Feeds text to cipher_solver.py, images to image_analyzer.py |
| `scripts/image_analyzer.py` | Requires `Pillow`. Handles EXIF, stego, QR, channels. | Feeds decoded text to cipher_solver.py or number_converter.py |
| `references/tools-catalog.md` | Fallback strategies for when scripts fail. Lower priority. | Referenced by SKILL.md |

### Tier 4: Polish (depend on all above working end-to-end)

| Component | Rationale | Dependency |
|-----------|-----------|------------|
| `templates/session-template.md` | Solve report template. Needs to match the actual output structure from all scripts. | All phases must be defined |
| `SKILL.md` (full version) | Complete workflow instructions with all script invocation patterns, error handling, and phase transitions. | All scripts and references must be stable |
| Root CLAUDE.md cleanup | Strip the inline puzzle-solving instructions from the root CLAUDE.md. | Skill must be fully functional first |

### Build Order Diagram

```
Tier 1 (parallel):  SKILL.md skeleton
                     number_converter.py
                     coordinate_extractor.py
                            |
                            v
Tier 2 (parallel):  cipher_solver.py
                    puzzle-types.md
                    coordinate-formats.md
                            |
                            v
Tier 3 (parallel):  html_extractor.py
                    image_analyzer.py
                    tools-catalog.md
                            |
                            v
Tier 4 (sequential): session-template.md
                      SKILL.md (full)
                      CLAUDE.md cleanup
```

## Key Architectural Decisions

| Decision | Rationale | Alternatives Rejected |
|----------|-----------|----------------------|
| Scripts as CLI tools, NOT importable library | Claude Code invokes via Bash; simpler interface; no import path issues; matches documented skill pattern | Python package with `__init__.py` -- adds packaging complexity for zero benefit since Claude calls via Bash |
| JSON output to stdout | Structured, parseable by Claude; compatible with pipeline composition | Plain text -- harder for Claude to reliably extract specific fields; YAML -- not in stdlib |
| Claude as orchestrator, NOT a pipeline runner | Puzzles are too diverse for rigid pipelines; Claude's reasoning handles the adaptive routing | Hardcoded state machine in Python -- would fail on non-standard puzzle orderings |
| One script per domain | Keeps files under 500 lines; independent testability; independent failure modes | Monolithic solver -- violates file size constraint; creates blast radius for any change |
| `${CLAUDE_SKILL_DIR}` for script paths | Portable across machines and install locations; official Claude Code feature | Hardcoded paths -- breaks on different machines; relative paths -- break from different working directories |
| argparse, not Click/Typer | Zero external dependencies for CLI; project constraint is stdlib + requests + Pillow only | Click -- unnecessary dependency for scripts only Claude invokes |
| `allowed-tools: Bash(python *)` | Lets Claude run Python scripts without per-use approval; scoped to Python only | No allowed-tools -- would prompt user for permission on every script invocation |

## Sources

- [Official Claude Code Skills Documentation](https://code.claude.com/docs/en/skills) -- HIGH confidence, primary source for skill structure, frontmatter, progressive disclosure, `${CLAUDE_SKILL_DIR}`, allowed-tools
- [Anthropic Skills Repository (GitHub)](https://github.com/anthropics/skills) -- HIGH confidence, official examples showing 84% Python usage in skills
- [Claude Agent Skills Deep Dive (Lee Han Chung)](https://leehanchung.github.io/blogs/2025/10/26/claude-skills-deep-dive/) -- MEDIUM confidence, thorough reverse-engineering of skill invocation mechanics
- [Inside Claude Code Skills (Mikhail Shilkov)](https://mikhail.io/2025/10/claude-code-skills/) -- MEDIUM confidence, detailed analysis of runtime skill loading
- [How to Build a Claude Code Skill (freeCodeCamp)](https://www.freecodecamp.org/news/how-to-build-your-own-claude-code-skill/) -- MEDIUM confidence, practical tutorial
- [Python Pipeline Pattern (Medium)](https://medium.com/@dkraczkowski/the-elegance-of-modular-data-processing-with-pythons-pipeline-approach-e63bec11d34f) -- MEDIUM confidence, architectural pattern reference
- [CacheSleuth Multi Decoder](https://www.cachesleuth.com/) -- MEDIUM confidence, existing geocaching tool as domain reference
- [GeocachingToolbox.com](https://www.geocachingtoolbox.com/) -- MEDIUM confidence, existing geocaching tool as domain reference
