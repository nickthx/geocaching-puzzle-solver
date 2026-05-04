# Geocaching Puzzle Solver

A Claude Code skill that solves geocaching mystery/puzzle caches by recognizing common ciphers and encodings in-context, with a small Python script layer for the things the LLM cannot do (image binary analysis, hidden-HTML detection, coordinate parsing/math, and chi-squared frequency analysis).

## Changelog

- **2026-05-03**: Major refactor. LLM-native cipher/encoding operations removed from the script layer (-5,440 LOC, 142 tests passing). Skill now favors LLM reasoning over subprocess orchestration. See [SKILL.md](SKILL.md) for the new approach.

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

### LLM-native (no script needed)
Decoded in-context using the model's own knowledge:

Caesar/ROT-N, Atbash, A1Z26, Vigenere, Morse, Bacon, Rail Fence, Playfair, Pigpen, Braille, base64, base32, base16/hex, binary, octal, Roman numerals, T9/phone keypad, periodic table, word value/gematria, NATO phonetic, semaphore, ASCII, URL/HTML entity decoding, simple wordplay and riddles.

### Script-backed (LLM cannot do reliably)
- **Image binary analysis** — EXIF/GPS extraction, channel separation, brightness/contrast enhancement to surface hidden content, LSB steganography (PNG only), data appended after EOF, two-image diffs.
- **Hidden HTML detection** — zero-width characters, HTML comments, white-on-white text, hidden links the rendered page omits.
- **Coordinate math** — parsing DD/DDM/DMS, substituting variables in formula coordinates, proximity check vs posted, digit-sum checksum verification.
- **Frequency analysis** — chi-squared scoring for long unknown-substitution ciphertext (>200 chars) where guessing by eye is unreliable.

See [puzzle-types.md](puzzle-types.md) for identification signals and solving approach for each type.

## Architecture

| Script | Purpose | Subcommands |
|--------|---------|-------------|
| `coordinate_extractor.py` | Coordinate parsing, conversion, validation | parse, substitute, proximity, checksum |
| `image_analyzer.py` | Image binary analysis | exif, pixels, channels, enhance, lsb, eof, diff |
| `html_extractor.py` | Hidden HTML content detection | hidden |
| `frequency_analyzer.py` | Chi-squared monoalphabetic frequency analysis | frequency |

See [tools.md](tools.md) for complete CLI reference.

## Known Limitations

| Limitation | Impact | Workaround |
|------------|--------|------------|
| No QR code / barcode scanning | Cannot decode QR codes in puzzle images | Use phone QR reader or geocachingtoolbox.com |
| No audio analysis | Cannot solve spectrogram, DTMF, or SSTV puzzles | Use Audacity or specialized tools |
| No OCR (text in images) | Cannot read text rendered as image programmatically | Claude's multimodal vision handles this natively for most cases |
| No password-protected steganography | Can detect LSB anomalies but not crack passwords | Suggest steghide/zsteg as external tools |
| JPEG LSB unreliable | JPEG compression destroys LSB data | Only PNG/BMP/TIFF for LSB analysis |
| Premium-only cache pages | Cannot fetch authenticated geocaching.com pages | Ask user to paste page source; run `html_extractor.py hidden` on the saved HTML when hidden content is suspected |

## Dependencies
- **Python 3.13+** (stdlib provides base64, hashlib, re, html.parser, argparse, etc.)
- **Pillow 12.1+** (image analysis: EXIF, channels, LSB, enhance)
- **requests 2.33+** (HTTP: fetch pages, download images, GeoCheck)

## License
Part of the geocaching-puzzles project.
