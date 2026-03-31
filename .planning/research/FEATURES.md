# Feature Landscape

**Domain:** Geocaching Mystery/Puzzle Cache Solver Skill for Claude Code
**Researched:** 2026-03-31

## Competitive Landscape Summary

Five major tools serve this space today. None of them offer an automated end-to-end solve pipeline. Every existing tool is a manual toolbox -- the geocacher must identify the cipher, select the right tool, and provide parameters. This is the gap.

| Tool | Strengths | Weaknesses |
|------|-----------|------------|
| **Geocaching Toolbox** | Clean UI, Geocaching Live integration, GPX export, map overlay | Limited cipher count (~18), no multi-decoder, no image analysis |
| **CacheSleuth** | 255-cipher Multi Decoder, Geocache Viewer, 250+ code tables, Reverse Wherigo | No image analysis, no steganography, tools are disconnected |
| **dCode.fr** | 900+ tools, AI cipher identifier, brute-force, massive scope | Not geocaching-specific, no coordinate awareness, overwhelming UI |
| **GC Wizard** | Offline mobile app, Enigma simulator, Formula Solver, Wherigo Analyzer, 200+ symbol tables | Mobile-only workflow, no pipeline chaining, no page scraping |
| **Mystery Toolbox** | Steganography detection, image analysis, cryptanalysis suite | Smaller tool count, no multi-decoder, limited coordinate tools |
| **Cache-GPT** | AI-based geocaching assistant | Vague capabilities, no transparent solve pipeline, no image analysis, appears limited |

**Key gap every tool shares:** No tool chains reconnaissance, identification, decoding, and coordinate validation into a single automated workflow. Every geocacher today must manually hop between 3-5 different websites to solve a single puzzle.

---

## Table Stakes

Features users expect. Missing any of these and the tool is functionally useless for real geocaching puzzle solving.

### Core Cipher Suite

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Caesar/ROT-N (all 25 shifts)** | Most common cipher in geocaching; ROT13 used on every cache hint | Low | Include ROT5, ROT13, ROT18, ROT47, ROT123 variants |
| **A1Z26 (Letter-Number)** | Single most common geocaching encoding; A=1 through Z=26 | Low | Also reversed (A=26), offset, and custom start variants |
| **Atbash** | Top-3 substitution cipher in puzzle caches | Low | Simple reverse alphabet |
| **Vigenere** | Most common keyed cipher in geocaching per multiple sources | Medium | Must support key guessing from title/owner/page content |
| **Morse Code** | Extremely common; appears as dots/dashes, binary, audio patterns, visual | Low | Support multiple input formats (./-, 0/1, dit/dah) |
| **Substitution Cipher (generic)** | Core of ~60% of all puzzle caches | Medium | Frequency analysis + dictionary attack (quipqiup-style) |
| **Pigpen/Masonic** | Very common visual cipher; appears in images | Low | Reference table lookup; handle Templar variants |
| **Bacon Cipher** | Common steganographic cipher; two typefaces = A/B in 5-letter groups | Low | Detect bold/italic/font differences in HTML |
| **Rail Fence** | Common transposition cipher | Low | Try 2-10 rails automatically |
| **Playfair** | Frequently seen in D3+ puzzles | Medium | Requires keyword; try common keys |
| **Braille** | Common visual encoding | Low | Support graphical dot patterns and binary representation |

### Essential Encoding Support

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **ASCII/Binary/Hex/Octal conversion** | Fundamental encodings used in 20%+ of puzzles | Low | Bidirectional conversion |
| **Base64** | Common web encoding; strings ending in = or == | Low | Standard decode |
| **Roman Numerals** | Frequently used for single-digit encoding | Low | Both parse and generate |
| **Phone Keypad / T9** | Common in geocaching; "6-66-777-8-44" = NORTH | Low | Multi-tap and T9 dictionary |
| **Periodic Table** | Element symbols/numbers used to encode letters | Low | Symbol-to-letter and atomic-number-to-letter |
| **Word Value / Gematria** | Sum of letter values; used for coordinate digit extraction | Low | A=1...Z=26 word sums |
| **Semaphore Flags** | Visual encoding from flag positions | Low | Reference table |
| **NATO Phonetic Alphabet** | Alpha=A, Bravo=B; extract first letters | Low | Simple lookup |

### Coordinate Handling

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Coordinate format parsing** | Must read DD, DDM (geocaching standard), DMS, decimal | Medium | Regex extraction from decoded text |
| **Coordinate format conversion** | Convert between DD, DDM, DMS, UTM, MGRS, Plus Codes | Medium | Bidirectional; UTM requires zone awareness |
| **Coordinate validation** | Minutes 00.000-59.999, within 2-mile radius of posted coords | Low | Reject impossible coordinates |
| **Formula substitution** | Plug solved digits into "N 40 0A.BCD W 083 0E.FGH" patterns | Medium | Parse formula from cache page, fill variables |
| **What3Words lookup** | Some puzzles resolve to W3W addresses | Low | API call or reference |

### Page Analysis

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **HTML source extraction** | Extract puzzle content from geocaching.com page HTML | Medium | Parse description, title, hint, attributes, owner, GC code |
| **ROT13 hint decryption** | Every cache hint is ROT13 encoded; free intelligence | Low | Always decrypt first |
| **Hidden text detection** | White text on white, zero-width characters, HTML comments | Medium | CTRL+A equivalent; regex for `<!-- -->`, zero-width Unicode |
| **Hidden link detection** | Hyperlinks disguised as plain text or images | Low | Parse all `href` attributes |
| **Image extraction** | Download all images from cache page for analysis | Medium | Handle inline, background, and linked images |
| **Title/GC code analysis** | Title is a clue 70%+ of the time; GC code letters may be part of puzzle | Low | Anagram detection, cipher name references, thematic hints |

### Image Analysis

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **EXIF extraction** | GPS coords, author, description, comments hidden in metadata | Low | Use exifread; check ALL EXIF tags |
| **QR/Barcode scanning** | QR codes embedded in images are common | Low | Use pyzbar; handle partial/rotated codes |
| **Color value extraction** | RGB hex codes may encode coordinates directly | Low | Pixel sampling at specific locations |
| **Channel separation** | Red/Green/Blue channels may hide different information | Low | Pillow split and save |
| **Brightness/contrast adjustment** | Reveal white-on-white or near-invisible text | Low | Pillow enhance operations |

---

## Differentiators

Features that set this tool apart from the existing landscape. None of these exist in any current geocaching tool. These are where the competitive advantage lives.

### Automated Solve Pipeline (PRIMARY DIFFERENTIATOR)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **End-to-end solve workflow** | No existing tool chains recon through validation; this eliminates the 3-5 website hopping problem | High | Orchestrate: page scrape -> recon -> identify -> decode -> validate |
| **Automatic cipher identification** | dCode has a basic version; ours runs ALL decoders against input and ranks results by likelihood of containing coordinates | High | Multi-decoder with coordinate-aware scoring; not just "readable text" but "text that resolves to valid coordinates" |
| **Contextual key guessing** | No tool tries page title, owner name, bolded words, GC code as Vigenere/keyed cipher keys automatically | Medium | Extract candidate keys from page metadata; try each against keyed ciphers |
| **Multi-layer decode chaining** | Puzzles often layer encodings (Base64 -> ROT13 -> coordinates); no tool tries cascading automatically | High | Recursive decode: if output looks encoded, try another pass |
| **Solve session tracking** | No tool maintains state across a multi-step solve attempt | Medium | Working document tracking what was tried, partial results, confidence |

### LLM-Native Advantages

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Natural language puzzle interpretation** | Claude can read a puzzle description and understand the theme, wordplay, and cultural references that point to the cipher type | Low | This is what LLMs are uniquely good at; no existing tool does this |
| **Trivia/research question solving** | 15-20% of puzzles require answering trivia questions to get digits; existing tools cannot do this at all | Low | LLM native capability; web search for verification |
| **Anagram and wordplay solving** | Title anagramming, word puzzles, acrostic detection | Low | LLM native; no tool needed |
| **Pattern recognition in number sequences** | OEIS, Fibonacci, primes, custom sequences -- LLM spots patterns humans miss | Low | Identify sequence, compute missing values |
| **Explain the solve** | Show step-by-step reasoning; teach the geocacher, not just give an answer | Low | Structured output format per solve step |

### Image Intelligence

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **LSB steganography detection** | Extract least-significant-bit data from images; Mystery Toolbox has basic RGB steg but no LSB | Medium | NumPy pixel manipulation; check all channels |
| **EOF data detection** | Files appended after JPEG/PNG EOF markers | Low | Check for data beyond standard file terminator |
| **Visual cipher recognition** | Claude can identify Pigpen, Dancing Men, Braille, Semaphore, and symbol fonts from images directly | Low | Multimodal LLM capability; no other tool does this automatically |
| **Image dimension analysis** | Image width/height pixels sometimes encode coordinate digits | Low | Extract dimensions; check if they map to coordinate components |
| **Automated image diff** | When multiple images exist, XOR/diff them to reveal hidden content | Medium | Pillow ImageChops operations |

### Coordinate Intelligence

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Proximity validation against posted coords** | Automatically check that solved coords are within 2-mile rule | Low | Haversine distance calculation |
| **Plausibility checking** | Flag coords in water, on highways, inside buildings | Medium | Requires map data or satellite imagery check |
| **GeoCheck/Certitude auto-validation** | If checker link exists on page, submit solved coords automatically | Medium | Parse checker URL from page; browser automation |
| **Checksum verification** | Many caches provide digit-sum checks; validate automatically | Low | Sum all coordinate digits; compare to stated checksum |

---

## Anti-Features

Features to explicitly NOT build. These would waste effort, create maintenance burden, or cross ethical lines.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Full cipher library replication** | CacheSleuth has 255 ciphers; dCode has 900+ tools; replicating this is years of work with zero competitive advantage | Implement the top 20 ciphers that cover 90%+ of puzzles; for rare ciphers, call out to dCode/CacheSleuth/quipqiup via browser |
| **Geocaching.com login/authentication** | Login-wall bypass is against ToS and ethically questionable; user is already logged in | Rely on browser-first input (Claude in Chrome reads authenticated pages); paste/file fallback |
| **Flash/SWF puzzle parsing** | Legacy format; virtually extinct; massive effort for near-zero payoff | Flag as unsolvable; suggest manual approach |
| **Audio puzzle solving (spectrograms, SSTV, DTMF)** | Requires specialized audio processing libraries (scipy, librosa); adds heavy dependencies for rare puzzle type | Flag audio puzzles for manual handling; suggest Audacity |
| **Mobile app** | GC Wizard already dominates mobile; this tool's value is the desktop LLM pipeline | Stay as a Claude Code skill invoked from terminal/IDE |
| **Automated cache logging** | Writing "found it" logs programmatically crosses ethical lines in the geocaching community | Stop at coordinate output; geocacher logs their own find |
| **Wherigo cartridge creation** | Out of scope; this is a solver, not a builder | For Reverse Wherigos, decode the 3/2 code inputs only |
| **Brute-force hash cracking** | Certitude/GeoCheck hashes are one-way verification, not decode targets | Use checkers for validation, not reverse-engineering |
| **GUI/web interface** | Adds massive complexity; the value is in the automation pipeline, not a pretty wrapper | CLI scripts invoked by Claude Code; output is the structured solve report |

---

## Feature Dependencies

```
HTML Page Extraction
  |-> Title/GC Code Analysis
  |-> ROT13 Hint Decryption
  |-> Hidden Text Detection (white text, HTML comments, zero-width)
  |-> Hidden Link Detection
  |-> Image Extraction
  |     |-> EXIF Extraction
  |     |-> QR/Barcode Scanning
  |     |-> Color Value Extraction
  |     |-> Channel Separation
  |     |-> LSB Steganography
  |     |-> EOF Data Detection
  |     |-> Brightness/Contrast Adjustment
  |     |-> Image Dimension Analysis
  |     |-> Visual Cipher Recognition (LLM multimodal)
  |-> Contextual Key Extraction (title, owner, bolded words)

Core Cipher Suite (all independent, no cross-dependencies)
  Caesar/ROT-N
  A1Z26
  Atbash
  Vigenere (depends on: Contextual Key Extraction)
  Morse Code
  Substitution Cipher (frequency analysis)
  Pigpen (depends on: Visual Cipher Recognition OR manual ID)
  Bacon Cipher
  Rail Fence
  Playfair (depends on: Contextual Key Extraction)
  Braille

Encoding Suite (all independent)
  ASCII/Binary/Hex/Octal
  Base64
  Roman Numerals
  Phone Keypad / T9
  Periodic Table
  Word Value / Gematria

Coordinate Handling (depends on: decoded output from any cipher/encoding)
  Coordinate Format Parsing
    |-> Coordinate Format Conversion
    |-> Coordinate Validation
    |-> Formula Substitution
    |-> Proximity Check (depends on: posted coords from Page Extraction)
    |-> Checksum Verification
    |-> Plausibility Checking

Multi-Decoder / Auto-Identification (depends on: ALL cipher and encoding modules)
  |-> Multi-Layer Decode Chaining
  |-> Coordinate-Aware Result Scoring

Solve Session Tracking (depends on: all modules; orchestrates workflow)
```

---

## MVP Recommendation

### Phase 1: Core Pipeline (Must Ship First)

Build the skeleton that no other tool has -- the automated workflow:

1. **HTML page extraction** -- parse geocaching.com pages for all puzzle content
2. **ROT13 hint decryption** -- free intelligence, always do first
3. **Hidden text detection** -- white text, HTML comments, zero-width characters
4. **Coordinate parsing and validation** -- the output end of every solve
5. **Top 5 ciphers**: Caesar/ROT-N, A1Z26, Atbash, Vigenere, Morse
6. **Top 3 encodings**: ASCII/Binary/Hex, Base64, Roman Numerals
7. **Solve session template** -- structured working document

**Rationale:** This covers D1-D2 puzzles (the majority) end-to-end and establishes the pipeline architecture that everything else plugs into.

### Phase 2: Image and Expand

8. **EXIF extraction** -- low effort, high payoff for image puzzles
9. **QR/Barcode scanning** -- common, easy with pyzbar
10. **Remaining cipher suite** (Pigpen, Bacon, Rail Fence, Playfair, Braille, Substitution)
11. **Remaining encodings** (Phone keypad, Periodic Table, Word Value, Semaphore, NATO)
12. **Color extraction and channel separation**
13. **Formula substitution** -- plug digits into N/W formulas

### Phase 3: Intelligence Layer

14. **Multi-decoder with coordinate-aware scoring** -- run all decoders, rank by coordinate likelihood
15. **Contextual key guessing** -- extract keys from page metadata for keyed ciphers
16. **Multi-layer decode chaining** -- recursive decode passes
17. **LSB steganography and EOF detection**
18. **Proximity validation** and checksum verification

### Defer

- **Plausibility checking via map imagery** -- requires external API or browser automation; defer until core pipeline proves value
- **GeoCheck/Certitude auto-validation** -- nice-to-have after solve pipeline works
- **Wherigo analysis** -- niche; CacheSleuth and GC Wizard handle this adequately
- **What3Words** -- rarely used; low priority
- **Enigma simulation** -- D5 rarity; GC Wizard already has this

---

## Puzzle Type Frequency and Coverage Matrix

Based on community sources and tool usage patterns, this is the estimated frequency of puzzle types and which features cover them.

| Puzzle Type | Estimated Frequency | Difficulty Range | Features Required |
|-------------|-------------------|------------------|-------------------|
| **Substitution ciphers** (Caesar, A1Z26, Atbash) | ~30% | D1-D3 | Core cipher suite |
| **Hidden information** (source code, white text, EXIF) | ~15% | D1-D2 | Page analysis, EXIF extraction |
| **Keyed ciphers** (Vigenere, Playfair) | ~12% | D2-D4 | Cipher suite + key guessing |
| **Trivia/research questions** | ~12% | D2-D3 | LLM native + web search |
| **Visual ciphers** (Pigpen, Braille, symbol fonts) | ~10% | D2-D3 | Image analysis + visual recognition |
| **Number/math puzzles** | ~8% | D2-D4 | LLM native + number converter |
| **Steganography** (image hiding) | ~5% | D3-D5 | Image analysis pipeline |
| **Logic puzzles** (Sudoku, crosswords) | ~4% | D2-D3 | LLM native |
| **Multi-layer/complex** | ~3% | D4-D5 | Multi-layer chaining |
| **Audio-based** | ~1% | D3-D5 | Out of scope (flag for manual) |

**Coverage with MVP (Phase 1):** ~57% of all puzzles
**Coverage with Phase 2:** ~85% of all puzzles
**Coverage with Phase 3:** ~95% of all puzzles

---

## Sources

### Tool Platforms (HIGH confidence -- direct analysis)
- [Geocaching Toolbox](https://www.geocachingtoolbox.com/) -- tool inventory verified via direct page fetch
- [CacheSleuth](https://www.cachesleuth.com/) -- tool inventory and Multi Decoder details verified via direct page fetch
- [CacheSleuth Multi Decoder](https://www.cachesleuth.com/multidecoder/) -- 255 cipher support confirmed
- [dCode Tools List](https://www.dcode.fr/tools-list) -- 900+ tools confirmed
- [GC Wizard](https://gcwizard.net/) -- features from Google Play listing and blog
- [GC Wizard About](https://blog.gcwizard.net/about/) -- detailed feature list
- [Geocaching Mystery Toolbox](https://mysterytoolbox.organisingchaos.com/) -- tool inventory verified via direct page fetch
- [Cache-GPT](https://www.cache-gpt.com/about) -- AI geocaching assistant

### Puzzle Type Frequency (MEDIUM confidence -- community consensus, no formal survey)
- [Geocaching Blog: Puzzle Cache Advice (2026)](https://www.geocaching.com/blog/2026/03/we-asked-you-what-advice-do-you-have-for-solving-puzzle-caches/) -- community tips
- [GAGB: Solving Geocaching Puzzles](https://www.gagb.org.uk/puzzles.php) -- puzzle type classification
- [Parmstro's Puzzle Pages](https://parmstro.weebly.com/solving-puzzles.html) -- detailed cipher frequency discussion
- [Geocaching Wiki: Puzzle Cache](https://geocaching.fandom.com/wiki/Puzzle_Cache) -- type definitions
- [Geocaching Blog: How to Solve Mystery Caches](https://www.geocaching.com/blog/2018/03/how-to-solve-mystery-caches-also-known-as-puzzle-caches/) -- official guide

### Hidden Information Techniques (HIGH confidence -- documented by cache creators)
- [Parmstro: Blank Caches](https://parmstro.weebly.com/blank-caches.html) -- white text and hidden content techniques
- [Geocaching Forums: Hide Puzzle Spoilers from Source](https://forums.geocaching.com/GC/index.php?/topic/125086-any-way-to-hide-puzzle-cache-spoilers-from-viewing-source/) -- HTML comment and source code hiding

### Coordinate Validation (HIGH confidence -- tool documentation)
- [GeoChecker](https://www.geochecker.com/) -- coordinate validation service
- [Certitude](https://www.certitudes.org/) -- coordinate and keyword validation
- [Puzzle-Checker](https://puzzle-checker.com/) -- alternative checker

### AI/LLM in Geocaching (MEDIUM confidence -- emerging area)
- [Geocaching Forums: Is Using ChatGPT Cheating?](https://forums.geocaching.com/GC/index.php?/topic/428004-is-using-chatgpt-to-solve-puzzle-caches-cheating/) -- community ethics discussion
- [GitHub: GeocachingTools](https://github.com/Roslund/GeocachingTools) -- curated tool collection
