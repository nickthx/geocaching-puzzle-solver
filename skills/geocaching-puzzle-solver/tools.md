# Tools Reference

Complete CLI reference for all 6 Python scripts in the geocaching puzzle solver toolkit. All scripts output JSON to stdout and accept input via CLI arguments.

## coordinate_extractor.py

Parse, convert, and validate geocaching coordinates. The foundational output module -- all other tools ultimately produce text that this tool parses into coordinates.

### Subcommands

| Subcommand | Purpose | Key Arguments |
|------------|---------|---------------|
| `parse` | Extract coordinates from arbitrary text | `--text` (required), `--posted` (optional, flags closest match) |
| `substitute` | Replace formula variables in coordinate templates | `--template` (required), `--values` (required, JSON dict) |
| `proximity` | Validate candidate coords are within 2-mile threshold | `--candidate` (required), `--posted` (required) |
| `checksum` | Verify digit-sum of coordinate string | `--coordinate` (required), `--expected` (required, integer) |

### Example Invocations

```bash
# Parse coordinates from decoded text
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py parse --text "N 40 26.767 W 079 58.933"

# Parse with posted coords to flag closest match
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py parse --text "Found N 40 30.123 W 074 30.456 in the output" --posted "N 40 30.000 W 074 30.000"

# Formula substitution (replace variables in template)
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py substitute --template "N 40 0A.BCD W 074 0E.FGH" --values '{"A":3,"B":5,"C":1,"D":2,"E":7,"F":4,"G":8,"H":9}'

# Proximity check (validates within 2-mile/3.2km radius)
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py proximity --candidate "N 40 30.123 W 074 30.456" --posted "N 40 30.000 W 074 30.000"

# Checksum verification (digit sum)
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py checksum --coordinate "N 40 26.767 W 079 58.933" --expected 76
```

### Output Format

**parse:** `{"coordinates": [{"lat": {"dd": "...", "ddm": "...", "dms": "...", "decimal": "..."}, "lon": {...}, "confidence": "high", "original": "...", "format_detected": "DDM", "is_posted": false}]}`

**substitute:** `{"substituted": "N 40 03.512 W 074 07.489", "coordinates": [...], "variables_used": {...}}`

**proximity:** `{"pass": true, "distance_miles": 0.1234, "distance_km": 0.1987, "threshold_miles": 2.0, "threshold_km": 3.2, "message": "0.12 miles -- PASS"}`

**checksum:** `{"pass": true, "computed_sum": 76, "expected_sum": 76, "digits_used": "40267670795893"}`

---

## cipher_solver.py

Decode common geocaching ciphers. 11 subcommands covering classical cipher types.

### Subcommands

| Subcommand | Purpose | Key Arguments |
|------------|---------|---------------|
| `caesar` | Caesar/ROT-N cipher | `--text` (required), `--shift` (optional, omit to try all), `--variant` (letters/rot13/rot5/rot18/rot47) |
| `a1z26` | Letter-number cipher | `--text` (required), `--variant` (standard/reversed/auto) |
| `atbash` | Reverse-alphabet cipher | `--text` (required) |
| `vigenere` | Polyalphabetic cipher | `--text` (required), `--key` or `--try-keys` (comma-separated) |
| `morse` | Morse code decoder | `--text` (required) |
| `frequency` | Frequency analysis | `--text` (required) |
| `pigpen` | Pigpen/Masonic cipher | positional `text` (e.g., "[A][H][I]"), `--variant` |
| `bacon` | Bacon cipher | positional `text`, `--pattern` (default: AB) |
| `railfence` | Rail Fence transposition | positional `text`, `--rails` (optional), `--max-rails` (default: 10) |
| `playfair` | Playfair cipher | positional `text`, `--key` or `--try-keys` (space-separated) |
| `braille` | Braille binary patterns | positional `text`, `--format` (default: binary) |

### Example Invocations

```bash
# Caesar: try all 26 shifts (ranked by English frequency)
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py caesar --text "URYYB"

# Caesar: specific shift
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py caesar --text "URYYB" --shift 13

# Caesar: ROT18 variant (letters + digits)
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py caesar --text "URYYB 12345" --variant rot18

# A1Z26: auto-detect variant
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py a1z26 --text "8 5 12 12 15" --variant auto

# Atbash
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py atbash --text "SVOOL"

# Vigenere with known key
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py vigenere --text "LXFOPV" --key "SECRET"

# Vigenere with candidate keys
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py vigenere --text "LXFOPV" --try-keys "key1,key2,secret"

# Morse code
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py morse --text ".... . .-.. .-.. --- / .-- --- .-. .-.. -.."

# Frequency analysis
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py frequency --text "LONG SAMPLE OF SUBSTITUTION CIPHERTEXT"

# Pigpen (bracketed notation)
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py pigpen "[A][H][I]"

# Bacon cipher
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py bacon "AAAABAABABAAABB" --pattern AB

# Rail Fence (auto-detect rails)
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py railfence "WECRLTEERDSOEEFEAOCAIVDEN"

# Rail Fence (known rails)
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py railfence "WECRLTEERDSOEEFEAOCAIVDEN" --rails 3

# Playfair with key
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py playfair "BMNDZBXDKYBEJVDMUIXMMNUVIF" --key "PLAYFAIR"

# Playfair with candidate keys
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py playfair "BMNDZBXDKYBEJVDMUIXMMNUVIF" --try-keys key1 key2 key3

# Braille (binary 6-dot patterns)
python skills/geocaching-puzzle-solver/scripts/cipher_solver.py braille "100000110000"
```

### Output Format

All subcommands return JSON with a `cipher_type` field. Key-ranked decoders (caesar, vigenere, playfair) include a `results` or `candidates` array sorted by chi-squared score. Non-ranked decoders return result directly.

**caesar:** `{"cipher_type": "caesar", "variant": "letters", "results": [{"shift": 13, "plaintext": "HELLO", "chi_squared": 12.5, "rank": 1}, ...]}`

**a1z26:** `{"cipher_type": "a1z26", "variant": "auto", "results": [{"variant": "standard", "plaintext": "HELLO", "score": 15.2}, ...]}`

**atbash:** `{"cipher_type": "atbash", "plaintext": "HELLO", "note": "Atbash is self-inverse"}`

**morse:** `{"cipher_type": "morse", "plaintext": "HELLO", "warning": null}`

**frequency:** `{"cipher_type": "frequency", "plaintext": "...", "mapping": {"X": "E", ...}, "chi_squared": 25.3, "confidence": "high"}`

**pigpen:** `{"cipher_type": "pigpen", "result": "AHI", "method": "pigpen_bracketed", "confidence": 0.9, ...}`

**bacon:** `{"cipher_type": "bacon", "result": "...", "method": "bacon", "groups_decoded": N, ...}`

**railfence:** `{"cipher_type": "railfence", "result": "...", "best_rails": 3, "candidates": [...]}`

**playfair:** `{"cipher_type": "playfair", "result": "...", "key": "PLAYFAIR", "chi_squared": 18.7}`

**braille:** `{"cipher_type": "braille", "result": "...", "groups_processed": N, "groups_decoded": N, ...}`

---

## number_converter.py

Bidirectional number and encoding converter. 8 subcommands covering encoding types.

### Subcommands

| Subcommand | Purpose | Key Arguments |
|------------|---------|---------------|
| `number` | ASCII/binary/hex/octal conversions | positional `from_format` `to_format`, `--encode` or `--decode` |
| `base64` | Base64 encoding/decoding | `--encode` or `--decode` |
| `roman` | Roman numeral conversion | `--encode` (integer) or `--decode` (string) |
| `t9` | T9 phone keypad decoding | positional `input` (space-separated digit groups) |
| `periodic` | Periodic table element lookup | positional `input` (symbols or atomic numbers) |
| `gematria` | Word value / letter sum | positional `input` (text) |
| `semaphore` | Semaphore flag decoding | positional `input` (angle pairs) |
| `nato` | NATO phonetic alphabet | `--encode` or `--decode` |

### Example Invocations

```bash
# Number: hex to ASCII
python skills/geocaching-puzzle-solver/scripts/number_converter.py number hex ascii --decode "48454C4C4F"

# Number: ASCII to binary
python skills/geocaching-puzzle-solver/scripts/number_converter.py number ascii binary --encode "HELLO"

# Number: binary to ASCII
python skills/geocaching-puzzle-solver/scripts/number_converter.py number binary ascii --decode "01001000 01000101 01001100 01001100 01001111"

# Number: octal to ASCII
python skills/geocaching-puzzle-solver/scripts/number_converter.py number octal ascii --decode "110 105 114 114 117"

# Base64 decode
python skills/geocaching-puzzle-solver/scripts/number_converter.py base64 --decode "SGVsbG8sIFdvcmxkIQ=="

# Base64 encode
python skills/geocaching-puzzle-solver/scripts/number_converter.py base64 --encode "Hello, World!"

# Roman numeral decode
python skills/geocaching-puzzle-solver/scripts/number_converter.py roman --decode "MCMXCIV"

# Roman numeral encode
python skills/geocaching-puzzle-solver/scripts/number_converter.py roman --encode 1994

# T9 phone keypad
python skills/geocaching-puzzle-solver/scripts/number_converter.py t9 "44 33 555 555 6"

# Periodic table (atomic numbers to letters)
python skills/geocaching-puzzle-solver/scripts/number_converter.py periodic "8 5 12 12 15"

# Periodic table (element symbols)
python skills/geocaching-puzzle-solver/scripts/number_converter.py periodic "O H L L N"

# Gematria (word value)
python skills/geocaching-puzzle-solver/scripts/number_converter.py gematria "CACHE"

# Semaphore (angle pairs)
python skills/geocaching-puzzle-solver/scripts/number_converter.py semaphore "45,90;0,90;315,90"

# NATO decode
python skills/geocaching-puzzle-solver/scripts/number_converter.py nato --decode "SIERRA OSCAR SIERRA"

# NATO encode
python skills/geocaching-puzzle-solver/scripts/number_converter.py nato --encode "SOS"
```

### Output Format

**number:** `{"result": "HELLO", "from_format": "hex", "to_format": "ascii", "byte_count": 5}`

**base64:** `{"result": "Hello, World!", "operation": "decode"}`

**roman:** `{"result": 1994, "operation": "decode", "roman": "MCMXCIV"}` (decode) or `{"result": "MCMXCIV", "operation": "encode", "number": 1994}` (encode)

**t9:** `{"result": "HELLO", "input": "44 33 555 555 6"}`

**periodic:** `{"result": "HELLO", "method": "atomic_numbers"}` or `{"result": "HELLO", "method": "symbols"}`

**gematria:** `{"value": 30, "breakdown": {"C": 3, "A": 1, "H": 8, "E": 5}, "text": "CACHE"}`

**semaphore:** `{"result": "ABC", "input": "45,90;0,90;315,90"}`

**nato:** `{"result": "SOS", "operation": "decode"}` or `{"result": "SIERRA OSCAR SIERRA", "operation": "encode"}`

---

## html_extractor.py

> **Note:** For URL-based puzzles, Firecrawl is the preferred scraping method (Claude reads the markdown output directly). This tool is used as a fallback when working with saved HTML files or when hidden content detection (HTML comments, white text, zero-width characters) is needed.

Parse geocaching.com HTML pages to extract metadata, descriptions, hints (ROT13 auto-decrypted), image URLs, cipher clues, and hidden content (comments, white text, zero-width characters, disguised links).

### Subcommands

| Subcommand | Purpose | Key Arguments |
|------------|---------|---------------|
| `extract` | Extract all puzzle content from HTML | `--file` (saved HTML path) or `--text` (inline HTML string), `--base-url` (optional, for image URL resolution) |

### Example Invocations

```bash
# From saved HTML file (fallback when Firecrawl unavailable)
python skills/geocaching-puzzle-solver/scripts/html_extractor.py extract --file saved_page.html

# From pasted/inline HTML (fallback path)
python skills/geocaching-puzzle-solver/scripts/html_extractor.py extract --text "<html>...</html>"

# With base URL for image resolution
python skills/geocaching-puzzle-solver/scripts/html_extractor.py extract --file saved_page.html --base-url "https://www.geocaching.com/geocache/GC12345"
```

### Output Format

```json
{
  "cache_name": "Cache Title",
  "gc_code": "GC12345",
  "placed_by": "OwnerName",
  "short_description": "...",
  "long_description": "...",
  "encrypted_hint": "...",
  "decrypted_hint": "ROT13-decrypted hint text",
  "coordinates": "N 40 26.767 W 079 58.933",
  "images": ["https://example.com/image1.jpg", ...],
  "cipher_clues": [{"cipher": "caesar", "keyword": "rot13", "source": "title"}],
  "hidden_content": [
    {"type": "html_comment", "content": "secret message"},
    {"type": "white_text", "content": "hidden text"},
    {"type": "zero_width_chars", "analysis": {"found": true, "count": 16, ...}},
    {"type": "hidden_link", "href": "...", "style": "..."}
  ],
  "fields_found": ["cache_name", "gc_code", ...],
  "source_mode": "file",
  "parser_version": "1.0"
}
```

Key fields for puzzle solving: `cipher_clues` (auto-detected cipher keywords from title/GC code/owner), `decrypted_hint` (auto ROT13), `hidden_content` (comments, white text, zero-width chars), `images` (URLs for image analysis).

---

## image_analyzer.py

Analyze images for hidden geocaching puzzle data. Requires Pillow. 8 subcommands covering EXIF, pixel analysis, steganography, and enhancement.

### Subcommands

| Subcommand | Purpose | Key Arguments |
|------------|---------|---------------|
| `exif` | Extract EXIF metadata and GPS coordinates | `--file` (required) |
| `pixels` | Sample RGB values at specific pixel locations | `--file` (required), `--coords` (required, "x1,y1 x2,y2") |
| `channels` | Separate R/G/B channels into individual images | `--file` (required), `--output-dir` (optional) |
| `enhance` | Apply brightness/contrast to reveal hidden content | `--file` (required), `--output-dir`, `--brightness` (default: 3.0), `--contrast` (default: 3.0) |
| `lsb` | LSB steganography extraction (PNG/BMP only) | `--file` (required), `--bytes` (default: 1000) |
| `eof` | Detect data appended after image EOF marker | `--file` (required) |
| `diff` | Compare two images via pixel difference | `--file1` (required), `--file2` (required), `--output` (optional) |
| `dimensions` | Report image dimensions as coordinate digit sources | `--file` (required) |

### Example Invocations

```bash
# EXIF/GPS extraction (check for hidden coordinates in image metadata)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py exif --file image.jpg

# Pixel color sampling (extract hex/RGB values at specific positions)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py pixels --file image.png --coords "0,0 10,10 100,50"

# Channel separation (save R, G, B as separate images for inspection)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py channels --file image.png

# Image enhancement (reveal white-on-white or near-invisible content)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py enhance --file image.png --brightness 5.0 --contrast 5.0

# LSB steganography extraction (PNG only -- JPEG destroys LSB data)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py lsb --file image.png --bytes 500

# EOF appended data detection (data hidden after image end marker)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py eof --file image.jpg

# Image comparison (find differences between two versions)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py diff --file1 original.png --file2 modified.png

# Dimension digit extraction (width/height digits as coordinate values)
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py dimensions --file image.png
```

### Output Format

**exif:** `{"has_exif": true, "exif": {"Make": "...", ...}, "gps": {"latitude": 40.446117, "longitude": -79.982217, "latitude_ref": "N", "longitude_ref": "W", ...}}`

**pixels:** `{"pixels": [{"x": 0, "y": 0, "hex": "#ff0000", "rgb": [255, 0, 0]}, ...], "image_size": [800, 600]}`

**channels:** `{"channels_saved": {"R": "image_R.png", "G": "image_G.png", "B": "image_B.png"}, "original_size": [800, 600], ...}`

**enhance:** `{"enhanced_images": {"brightness": "image_bright.png", "contrast": "image_contrast.png", "autocontrast": "...", "equalized": "...", "inverted": "..."}, ...}`

**lsb:** `{"bytes_extracted": 1000, "printable_ratio": 0.85, "likely_contains_data": true, "extracted_text": "hidden message..."}` (or `{"error": "LSB extraction skipped: JPEG is lossy"}`)

**eof:** `{"file_size": 125000, "appended_data": {"type": "text", "content": "secret coordinates...", "size": 45}, "format": "JPEG", "eof_marker_pos": 124955, ...}`

**diff:** `{"diff_image": "original_diff_modified.png", "non_zero_pixels": 1500, "total_pixels": 480000, "identical": false, "difference_ratio": 0.003125}`

**dimensions:** `{"width": 480, "height": 267, "width_digits": [4, 8, 0], "height_digits": [2, 6, 7], "all_digits": [4, 8, 0, 2, 6, 7], "digit_count": 6, ...}`

---

## puzzle_solver.py

Intelligence layer orchestrator. Runs all 16 decoders against unknown ciphertext, extracts candidate keys from page metadata, scores results by coordinate plausibility, and produces a ranked hypothesis list. Supports recursive multi-layer decoding up to 5 layers.

### Arguments (Top-Level)

| Argument | Purpose | Required |
|----------|---------|----------|
| `--text` | Ciphertext to solve | Yes |
| `--title` | Cache page title for key extraction | No |
| `--owner` | Cache owner for key extraction | No |
| `--gc-code` | GC code for key extraction | No |
| `--posted` | Posted coordinates for proximity validation | No |
| `--hints` | Comma-separated cipher type hints | No |
| `--keys` | Explicit candidate keys (comma-separated, overrides extraction) | No |
| `--recursive` / `--no-recursive` | Enable/disable recursive multi-layer decoding (default: enabled) | No |

### Example Invocations

```bash
# Full automated solve with page metadata
python skills/geocaching-puzzle-solver/scripts/puzzle_solver.py --text "URYYB JBEYQ" --title "Cache Title" --owner "OwnerName" --gc-code "GC12345" --posted "N 40 30.000 W 074 30.000"

# With explicit hints to prioritize specific decoders
python skills/geocaching-puzzle-solver/scripts/puzzle_solver.py --text "CIPHERTEXT" --hints "caesar,base64"

# With explicit keys for keyed ciphers
python skills/geocaching-puzzle-solver/scripts/puzzle_solver.py --text "LXFOPV" --keys "secret,keyword,cache"

# Single-layer only (disable recursive chaining)
python skills/geocaching-puzzle-solver/scripts/puzzle_solver.py --text "URYYB" --no-recursive

# Minimal invocation (ciphertext only)
python skills/geocaching-puzzle-solver/scripts/puzzle_solver.py --text "URYYB JBEYQ"
```

### Output Format

Output is two parts separated by `---`:

1. **Human summary** (first line): `"caesar -> N 40 30.123 W 074 30.456 (HIGH)"`
2. **Full JSON hypothesis list** (after `---`):

```json
[
  {
    "rank": 1,
    "score": 85.3,
    "confidence_level": "HIGH",
    "decode_path": [
      {
        "decoder": "caesar",
        "input_preview": "URYYB...",
        "output_preview": "HELLO...",
        "score_contribution": 85.3
      }
    ],
    "coordinates_found": [{"lat": {...}, "lon": {...}}],
    "error": null,
    "human_readable_summary": "caesar -> N 40 30.123 W 074 30.456 (HIGH)",
    "max_depth_reached": false
  }
]
```

### Scoring System

- **Coordinate match:** 50 points (50% weight) if any coordinates found in decoded output
- **Chi-squared:** 30 points (30% weight) for English-like decoded text
- **Key confidence:** 20 points (20% weight) based on key presence and length
- **Proximity bonus:** +10 points if coordinates within 2 miles of posted
- **Confidence levels:** HIGH (score >70, path <=2), MEDIUM (40-70 or >70 with path 3-4), LOW (<40 or path >=5)
