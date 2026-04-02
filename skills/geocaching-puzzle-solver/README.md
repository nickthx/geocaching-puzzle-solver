# Geocaching Puzzle Solver

A Claude Code skill that solves geocaching mystery/puzzle caches by identifying cipher types and producing validated final coordinates.

## Installation

### Prerequisites
- Python 3.13 or later
- Claude Code with Skills support

### Setup
```bash
pip install Pillow requests
```

Scripts are located at `skills/geocaching-puzzle-solver/scripts/`. No additional installation needed.

## Usage

### Quick Start
Give Claude a geocaching puzzle URL or paste puzzle content:

```
"Solve this geocaching puzzle: https://www.geocaching.com/geocache/GC12345"
```

```
"I have this cipher text from a geocaching puzzle: URYYB JBEYQ. The cache title is 'ROT Around' and the posted coordinates are N 40 30.000 W 074 30.000"
```

```
"Here's the page source from a mystery cache: <html>..."
```

### Example Prompts
- "Solve this geocaching puzzle: [URL]"
- "Decode this cipher from a geocache: [text]"
- "What puzzle type is this? [text or image]"
- "Check if these coordinates are valid for GC12345: N 40 30.123 W 074 30.456"
- "Analyze this image from a geocache puzzle: [image path]"

## Supported Puzzle Types

### Ciphers (11 types)
Caesar/ROT-N, A1Z26, Atbash, Vigenere, Morse, Frequency Analysis, Pigpen, Bacon, Rail Fence, Playfair, Braille

### Encodings (8+ types)
Base64, Binary, Hexadecimal, Octal, Roman Numerals, T9/Phone Keypad, Periodic Table, Word Value/Gematria, Semaphore, NATO Phonetic

See [puzzle-types.md](puzzle-types.md) for identification signals and solving approach for each type.

## Architecture

| Script | Purpose | Subcommands |
|--------|---------|-------------|
| `coordinate_extractor.py` | Coordinate parsing, conversion, validation | parse, substitute, proximity, checksum |
| `cipher_solver.py` | 11 cipher decoders | caesar, a1z26, atbash, vigenere, morse, frequency, pigpen, bacon, railfence, playfair, braille |
| `number_converter.py` | 8 encoding converters | number, base64, roman, t9, periodic, gematria, semaphore, nato |
| `html_extractor.py` | HTML parsing, hidden content detection | extract |
| `image_analyzer.py` | Image analysis (EXIF, LSB, channels) | exif, pixels, channels, enhance, lsb, eof, diff, dimensions |
| `puzzle_solver.py` | Multi-decoder orchestrator | (top-level, 16 decoder registry) |

See [tools.md](tools.md) for complete CLI reference.

## Workflow

The skill follows a 5-phase workflow:

1. **Recon** -- Acquire puzzle content via Firecrawl scrape, saved HTML file, or pasted input
2. **Identify** -- Detect puzzle type from cipher clues, hints, and image analysis
3. **Solve** -- Run appropriate decoders (automatic or targeted)
4. **Validate** -- Parse coordinates, check proximity, verify checksums
5. **Report** -- Produce standardized solve report with coordinates in all formats

See [SKILL.md](SKILL.md) for the full workflow instructions that Claude Code follows.

## Known Limitations

| Limitation | Impact | Workaround |
|------------|--------|------------|
| No QR code / barcode scanning | Cannot decode QR codes in puzzle images | Use phone QR reader or geocachingtoolbox.com |
| No audio analysis | Cannot solve spectrogram, DTMF, or SSTV puzzles | Use Audacity or specialized tools |
| No OCR (text in images) | Cannot read text rendered as image | Claude's vision handles this natively for most cases |
| No password-protected steganography | Can detect LSB anomalies but not crack passwords | Suggest steghide/zsteg as external tools |
| JPEG LSB unreliable | JPEG compression destroys LSB data | Only PNG/BMP/TIFF for LSB analysis |
| Recursive decode combinatorial | 16 decoders x depth can be slow | Use --hints to narrow decoder list, or --no-recursive |
| Firecrawl public-only | Cannot scrape Premium-only caches | Save page as HTML file and use html_extractor.py fallback |
| Firecrawl misses hidden HTML content | HTML comments, white text, zero-width chars not in markdown | Use html_extractor.py on raw HTML when hidden content suspected |

## Dependencies
- **Python 3.13+** (stdlib provides base64, hashlib, re, html.parser, argparse, etc.)
- **Pillow 12.1+** (image analysis: EXIF, channels, LSB, enhance)
- **requests 2.33+** (HTTP: fetch pages, download images, GeoCheck)

## License
Part of the geocaching-puzzles project.
