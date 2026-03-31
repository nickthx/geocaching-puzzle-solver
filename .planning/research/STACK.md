# Technology Stack

**Project:** Geocaching Puzzle Solver Skill
**Researched:** 2026-03-31 (updated with version verification)
**Constraint:** Python stdlib + requests + Pillow only (no obscure dependencies)

## Recommended Stack

### Runtime

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| Python | 3.13.12+ | Runtime | Stable maintenance release, excellent Windows support, full Pillow/requests compatibility. Prefer 3.13 over 3.14 because 3.14 is newer and some edge-case library compatibility issues may exist. 3.13 is in active bugfix phase until Oct 2029. Python 3.14.3 is also acceptable if already installed. | HIGH |

**Verified:** Python 3.13.12 released 2026-02-03. Python 3.14.3 released 2026-02-03. Both confirmed via [python.org releases](https://www.python.org/downloads/).

**Python 3.13 breaking changes that affect us:**
- `imghdr` module removed (PEP 594) -- use `Image.open(f).format` instead
- `audioop` module removed -- does not affect us (audio is out of scope)
- `cgi` module removed -- does not affect us (no CGI parsing needed)
- All 19 "dead battery" removals confirmed; none impact this project

**Python 3.14 features available if on 3.14:**
- `compression.zstd` module for Zstandard compression (not needed)
- UUID versions 6-8 (not needed)
- Template string literals (nice-to-have for output formatting)

### Core Dependencies (pip install)

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| Pillow | 12.1.1 | Image analysis: EXIF extraction, pixel manipulation, channel splitting, enhancement, steganography detection | The only serious Python image library. 12.1.1 is the latest stable (2026-02-11). Provides `getexif()`, `get_ifd()`, `ImageEnhance`, `ImageFilter`, `ImageOps`, `ImageChops`, `ImageStat`, `ImageDraw`, `PixelAccess` -- covers every image analysis need for this project. | HIGH |
| requests | 2.33.0 | HTTP client for fetching cache pages, images, GeoCheck validation | Stable, universally supported, handles cookies/sessions/redirects. Latest release 2026-03-25. Required for downloading geocache page content and images when browser automation is unavailable. | HIGH |

**Verified versions and release dates:**
- Pillow 12.1.1: 2026-02-11 (patch for PSD out-of-bounds write CVE). Next quarterly: 12.2.0 around 2026-04-01.
- requests 2.33.0: 2026-03-25 (CVE-2026-25645 fix, dropped Python 3.9). Requires Python 3.10+.

**Pillow 12.x breaking changes to be aware of:**
- `ImageMath.eval()` removed in 12.0.0 -- use `ImageMath.lambda_eval()` or direct PixelAccess manipulation
- `getdata()` deprecated in 12.1.0 -- use `get_flattened_data()` instead
- `Image._show()` deprecated in 12.0.0 -- use `show()` instead
- Dropped Python 3.9 support in 12.0.0
- Dropped FreeType 2.9.0 support (2.9.1 minimum)

**requests 2.33.0 changes:**
- CVE-2026-25645: `extract_zipped_paths` security fix (does not affect our usage)
- Dropped Python 3.9 support
- Migrated to PEP 517 build system

### Python Standard Library Modules (no install needed)

These stdlib modules cover the majority of the puzzle-solving domain. Organized by function.

#### Encoding/Decoding

| Module | Purpose | What It Handles |
|--------|---------|-----------------|
| `base64` | Base16/32/64/85 encoding | `b64encode`, `b64decode`, `b32encode`, `b32decode`, `b16encode`, `b16decode`, `a85encode`, `a85decode`, `b85encode`, `b85decode` |
| `binascii` | Binary-to-ASCII conversions | `hexlify`, `unhexlify`, `crc32` -- hex encoding, CRC checksums |
| `codecs` | Codec registry | `rot_13` codec built in (`codecs.decode(text, 'rot_13')`), UTF-8/16 handling |
| `struct` | Binary data packing/unpacking | Reading binary file formats, extracting data appended after image EOF markers |

#### Cryptographic Hashing

| Module | Purpose | What It Handles |
|--------|---------|-----------------|
| `hashlib` | Hash generation | MD5, SHA-1, SHA-256 for certitude/GeoCheck verification. Note: stdlib does NOT provide symmetric encryption (AES, etc.) -- but we do not need it. |

#### Text Processing & Pattern Matching

| Module | Purpose | What It Handles |
|--------|---------|-----------------|
| `re` | Regular expressions | Coordinate extraction (DD, DM, DMS patterns), HTML content parsing, puzzle text pattern matching |
| `string` | String constants | `ascii_uppercase`, `ascii_lowercase`, `digits` -- used in cipher alphabet construction |
| `unicodedata` | Unicode database | Zero-width character detection (`\u200b`, `\u200c`, `\u200d`, `\ufeff`), character name lookups |
| `textwrap` | Text wrapping/dedenting | Formatting solve reports and output |

#### HTML Parsing

| Module | Purpose | What It Handles |
|--------|---------|-----------------|
| `html.parser` | HTML parsing | Geocaching.com page parsing: extract description, hints, images, metadata, HTML comments |
| `html` | HTML entity handling | `html.unescape()` for decoding `&#78;`, `&amp;`, etc. in puzzle content |
| `urllib.parse` | URL manipulation | Resolving relative image URLs, parsing query parameters, URL decoding (%4E -> N) |

#### Math & Coordinate Processing

| Module | Purpose | What It Handles |
|--------|---------|-----------------|
| `math` | Mathematical functions | `modf()` for DD/DMS conversion, trigonometric functions for distance calculations, `radians()`/`degrees()`, `sin()`/`cos()`/`atan2()` for Haversine |
| `decimal` | Precise decimal arithmetic | Coordinate precision (avoid floating point drift in MM.MMM calculations) |
| `fractions` | Rational number arithmetic | Exact fraction handling in some puzzle types |

#### Data Handling

| Module | Purpose | What It Handles |
|--------|---------|-----------------|
| `json` | JSON serialization | Session state, solve reports, structured output for all scripts |
| `csv` | CSV parsing | Lookup tables (periodic table, NATO alphabet, Morse code mappings) |
| `sqlite3` | Embedded database | Optional: caching solved puzzles, lookup tables, pattern databases |
| `collections` | Specialized containers | `Counter` for frequency analysis, `OrderedDict`, `defaultdict` |
| `itertools` | Iteration tools | `permutations`, `combinations` for brute-force cipher key search, `product` for multi-alphabet iteration |

#### System & I/O

| Module | Purpose | What It Handles |
|--------|---------|-----------------|
| `argparse` | CLI argument parsing | Every script accepts input via CLI args per project constraint |
| `pathlib` | Path manipulation | Cross-platform file paths (Windows backslash handling, spaces in paths) |
| `io` | I/O streams | `BytesIO` for in-memory image processing (downloaded images -> Pillow without temp files) |
| `subprocess` | Process execution | Invoking external tools if needed (e.g., browser automation fallback) |
| `os` | OS interface | File existence checks, environment variables |
| `sys` | System parameters | Script exit codes, stderr output |
| `tempfile` | Temporary files | Intermediate image processing artifacts |
| `logging` | Logging | Solve pipeline step tracking, debug output |

#### Date & Time

| Module | Purpose | What It Handles |
|--------|---------|-----------------|
| `datetime` | Date/time handling | Cache placement dates, solve session timestamps |

## Capability Map: What Each Dependency Covers

### What stdlib handles (no install needed)

| Puzzle Domain | Stdlib Solution | Notes |
|---------------|----------------|-------|
| Caesar/ROT-N ciphers | `codecs.decode(text, 'rot_13')` + manual chr/ord shifts | Trivial to implement |
| Atbash cipher | `str.maketrans()` + `string.ascii_uppercase` | One-liner |
| Vigenere cipher | `ord()`/`chr()` arithmetic | 10-line function |
| A1Z26 (letter-number) | `ord(c) - ord('A') + 1` | Trivial |
| Base64/32/16 decode | `base64` module | Direct stdlib support |
| Hex decode | `binascii.unhexlify()` | Direct stdlib support |
| ASCII decode | `chr(int(n))` | Built-in |
| Binary decode | `int(bits, 2)` then `chr()` | Built-in |
| Morse code | Dictionary lookup | Implement as data table |
| Roman numerals | Custom parser | ~20 lines |
| Phone keypad (T9) | Dictionary lookup | Implement as data table |
| Coordinate parsing | `re` module with DD/DM/DMS patterns | Custom regex patterns |
| Coordinate validation | `math` module for distance calc | Haversine formula ~10 lines |
| Coordinate conversion | `math.modf()` for DD/DMS split | Trivial arithmetic: `DD = D + M/60 + S/3600` |
| HTML parsing | `html.parser.HTMLParser` subclass | Sufficient for geocaching.com pages; use `convert_charrefs=True` |
| URL encoding | `urllib.parse.unquote()` | Direct stdlib support |
| HTML entities | `html.unescape()` | Direct stdlib support |
| MD5/SHA hash verify | `hashlib.md5()`, `hashlib.sha256()` | Direct stdlib support |
| Frequency analysis | `collections.Counter` | Direct stdlib support |
| Rail fence cipher | Custom algorithm | ~15 lines |
| Columnar transposition | Custom algorithm | ~20 lines |
| Playfair cipher | Custom algorithm | ~50 lines with 5x5 grid |
| Brute-force key search | `itertools.product`/`permutations` | Direct stdlib support |
| Zero-width char detection | `unicodedata` + character checks | Direct stdlib support |
| Word value / gematria | `sum(ord(c) - ord('A') + 1 ...)` | Trivial |
| Periodic table lookup | Embedded dictionary | Static data, ~118 entries |
| Bacon cipher | Binary group decode | Parse A/B groups of 5 |

### What Pillow handles

| Puzzle Domain | Pillow Solution | Specific API |
|---------------|----------------|-------------|
| EXIF extraction | `Image.getexif()` | `exif.get_ifd(0x8825)` for GPS IFD -- NOT `exif[0x8825]` |
| GPS coordinate extraction | `ExifTags.GPSTAGS` | Decode lat/lon from EXIF GPS tags |
| Image type detection | `Image.open(f).format` | Replaces removed `imghdr` module. Returns 'JPEG', 'PNG', 'GIF', etc. |
| RGB channel separation | `image.split()` | Returns (R, G, B) as separate Image objects |
| LSB steganography detection | `image.load()` (PixelAccess) | `pixel & 1` on each channel, no NumPy needed |
| Brightness/contrast adjustment | `ImageEnhance.Brightness/Contrast` | Reveal hidden white-on-white text |
| Color value extraction | `image.getpixel((x, y))` | Returns RGB tuple; use `load()` for bulk access |
| Hex color encoding | `f"#{r:02x}{g:02x}{b:02x}"` | From Pillow pixel data |
| Image comparison / diff | `ImageChops.difference()` | Overlay/XOR two images to reveal hidden content |
| Statistical analysis | `ImageStat.Stat(image)` | Mean, stddev, extrema per channel |
| Edge detection | `ImageFilter.FIND_EDGES` | Visual pattern extraction |
| Histogram analysis | `image.histogram()` | Detect anomalous pixel distributions (stego indicator) |
| Auto-contrast/equalize | `ImageOps.autocontrast()`, `ImageOps.equalize()` | Enhance hidden visual content |
| Image mode conversion | `image.convert('L'/'RGB'/'1')` | Grayscale conversion, binary thresholding |
| Animated GIF frames | `ImageSequence.Iterator(img)` | Extract individual frames |
| Image math (pixel-level) | `ImageMath.lambda_eval()` | NOT `ImageMath.eval()` (removed in 12.0) |

### What requests handles

| Puzzle Domain | requests Solution | Notes |
|---------------|-------------------|-------|
| Fetch cache page HTML | `requests.get(url)` | For non-auth pages; auth pages use browser |
| Download images | `requests.get(img_url, stream=True)` | Stream to `io.BytesIO` for Pillow processing |
| GeoCheck validation | `requests.get(geocheck_url)` | Check solved coordinates against checker |
| Fetch external resources | `requests.get()` | Linked pages, hint URLs, reference material |

### Pixel Manipulation Performance Guide

| Method | Speed | Use When |
|--------|-------|----------|
| `image.load()` -> `px[x, y]` (PixelAccess) | Fast | Per-pixel read/write in loops (LSB extraction, color sampling) |
| `image.getpixel((x, y))` | Slow | Quick one-off reads of a few pixels |
| `image.split()` -> channel operations | Fast | Whole-channel analysis (channel separation, channel statistics) |
| `ImageChops` operations | Fast | Image-level math (difference, add, multiply) |
| `ImageOps` operations | Fast | Whole-image transforms (autocontrast, equalize, invert) |

**Rule:** Never use `getpixel()`/`putpixel()` in loops. Use `load()` for PixelAccess object instead.

## What We Explicitly Do NOT Need

### Libraries Rejected

| Library | Why Rejected |
|---------|-------------|
| **NumPy** | Not needed. Pillow's `PixelAccess` (`image.load()[x,y]`) and `image.split()` handle all pixel operations. LSB extraction works fine with bitwise ops on PixelAccess values. Performance is acceptable for puzzle images (typically < 2000x2000 pixels). |
| **OpenCV** | Massive dependency (200+ MB). Pillow covers all our image analysis needs. We do not need real-time video processing or advanced computer vision. |
| **BeautifulSoup** | Would be convenient but violates the stdlib-only constraint for parsing. `html.parser.HTMLParser` is sufficient for geocaching.com pages. Use `convert_charrefs=True` in constructor for better entity handling. |
| **pyzbar** | Requires the zbar C shared library (not pure Python). QR/barcode decoding cannot be done with stdlib+Pillow alone. **Recommendation:** Flag QR codes for manual scanning or use a web-based decoder (geocachingtoolbox.com). This is an acceptable gap -- QR puzzles are uncommon. |
| **exifread** | Pillow 12.x `getexif()` + `get_ifd()` handles EXIF and GPS data extraction natively. No separate EXIF library needed. The `get_ifd(0x8825)` method resolves the historical GPSInfo-returns-integer bug. |
| **cryptography / pycryptodome** | Geocaching ciphers are classical (Caesar, Vigenere, Playfair, etc.), not modern cryptographic algorithms. All solvable with basic `ord()`/`chr()` arithmetic. No AES/RSA/ChaCha20 needed. |
| **geopy / pyproj** | Coordinate conversion (DD/DMS/decimal) is simple arithmetic. Distance validation uses the Haversine formula (~10 lines). No geodesy library needed for 2-mile radius checks. |
| **lxml** | Fast HTML parser but requires C dependency (libxml2). `html.parser` is adequate for our use case. |
| **Click / Typer** | CLI frameworks that add external dependencies. `argparse` from stdlib is sufficient since Claude Code is the only "user" of these scripts. |
| **filetype / python-magic** | Image type detection libraries. Pillow's `Image.open(f).format` already handles this. |

### Capabilities We Cannot Cover (Documented Gaps)

| Gap | Impact | Workaround |
|-----|--------|------------|
| QR code / barcode scanning | Cannot decode QR codes embedded in puzzle images | Flag for manual scan; suggest geocachingtoolbox.com or phone QR reader |
| Audio analysis (spectrogram, DTMF, SSTV) | Cannot analyze audio-based puzzles | Already listed as out-of-scope in PROJECT.md |
| Advanced steganography (steghide, password-protected) | Can detect LSB anomalies but cannot crack password-protected stego | Flag anomalies; suggest steghide/zsteg as external tools |
| OCR (text in images) | Cannot read text rendered in images programmatically | Claude's multimodal vision handles this natively when images are provided |
| XMP/IPTC metadata | Pillow reads EXIF but not XMP/IPTC metadata natively | Check raw bytes for XMP markers; most geocaching images use EXIF only |

## Installation

```bash
# Core dependencies (only two packages to install)
pip install Pillow==12.1.1 requests==2.33.0

# Verify installation
python -c "from PIL import Image; print(f'Pillow {Image.__version__}')"
python -c "import requests; print(f'requests {requests.__version__}')"

# Verify Python version
python --version  # Should be 3.13.x or 3.14.x
```

No other `pip install` is needed. Everything else comes from Python's standard library.

## Script Architecture (CLI Tool Pattern)

Per project constraint, all scripts are standalone CLI tools invoked via `python script.py <args>`.

```
scripts/
  cipher_solver.py      # stdlib only: codecs, string, itertools, re, collections
  coordinate_extractor.py  # stdlib only: re, math, decimal, json
  image_analyzer.py     # Pillow + stdlib: PIL, struct, io, json
  number_converter.py   # stdlib only: base64, binascii, string, json
  html_extractor.py     # requests + stdlib: requests, html.parser, urllib.parse, html, json
```

Each script follows this pattern:

```python
#!/usr/bin/env python3
"""Script description. Accepts CLI args, prints JSON to stdout."""
import argparse
import json
import sys

def main():
    parser = argparse.ArgumentParser(description="...")
    parser.add_argument("--input", required=True, help="...")
    parser.add_argument("--format", choices=["json", "text"], default="json")
    args = parser.parse_args()

    try:
        result = process(args)
        print(json.dumps(result))
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
```

## Pillow API Quick Reference (Geocaching-Specific)

### EXIF/GPS Extraction (use `get_ifd`, not direct GPSInfo access)

```python
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

img = Image.open("photo.jpg")
exif = img.getexif()

# Regular EXIF tags
for tag_id, value in exif.items():
    tag_name = TAGS.get(tag_id, tag_id)
    print(f"{tag_name}: {value}")

# GPS IFD (correct method for Pillow 12.x)
# NEVER use exif[0x8825] directly -- it returns an integer offset, not a dict
gps_ifd = exif.get_ifd(0x8825)
for key, value in gps_ifd.items():
    print(f"{GPSTAGS.get(key, key)}: {value}")

# Convert GPS DMS to decimal degrees
def gps_to_decimal(gps_coords, ref):
    """Convert GPS EXIF data (degrees, minutes, seconds) to decimal."""
    d, m, s = gps_coords
    decimal = float(d) + float(m) / 60 + float(s) / 3600
    if ref in ('S', 'W'):
        decimal = -decimal
    return decimal
```

### LSB Steganography Detection (Pillow-only, no NumPy)

```python
from PIL import Image

img = Image.open("suspect.png").convert("RGB")
px = img.load()  # PixelAccess -- much faster than getpixel()
width, height = img.size

# IMPORTANT: Only run LSB on lossless formats (PNG, BMP). JPEG compression
# destroys LSB data, so LSB extraction on JPEGs always produces noise.
if img.format == 'JPEG':
    print("Warning: LSB analysis unreliable on JPEG images", file=sys.stderr)

# Extract LSB of each channel into a visible image
lsb_img = Image.new("RGB", (width, height))
lsb_px = lsb_img.load()

for y in range(height):
    for x in range(width):
        r, g, b = px[x, y]
        lsb_px[x, y] = ((r & 1) * 255, (g & 1) * 255, (b & 1) * 255)

lsb_img.save("lsb_output.png")

# Quick check: extract LSB bits as text (first 1000 bytes)
bits = []
for y in range(height):
    for x in range(width):
        r, g, b = px[x, y]
        bits.extend([r & 1, g & 1, b & 1])
        if len(bits) >= 8000:  # 1000 bytes
            break
    if len(bits) >= 8000:
        break

# Convert bits to bytes
text_bytes = bytearray()
for i in range(0, len(bits) - 7, 8):
    byte = 0
    for bit in bits[i:i+8]:
        byte = (byte << 1) | bit
    text_bytes.append(byte)

# Check if result looks like text
try:
    decoded = text_bytes.decode('ascii', errors='ignore')
    printable = ''.join(c for c in decoded if c.isprintable())
    if len(printable) > 10:
        print(f"Possible hidden text in LSB: {printable[:200]}")
except:
    pass
```

### Channel Separation

```python
from PIL import Image

img = Image.open("image.png").convert("RGB")
r, g, b = img.split()
r.save("red_channel.png")
g.save("green_channel.png")
b.save("blue_channel.png")
```

### Hidden Text Reveal (Brightness/Contrast Enhancement)

```python
from PIL import Image, ImageEnhance, ImageOps

img = Image.open("image.png")

# Auto-contrast to reveal near-invisible content
enhanced = ImageOps.autocontrast(img, cutoff=0)
enhanced.save("autocontrast.png")

# Extreme brightness boost
bright = ImageEnhance.Brightness(img).enhance(5.0)
bright.save("brightness_boosted.png")

# Histogram equalization
equalized = ImageOps.equalize(img)
equalized.save("equalized.png")

# Invert colors (reveal light-on-light or dark-on-dark)
inverted = ImageOps.invert(img.convert("RGB"))
inverted.save("inverted.png")
```

### Image Comparison (Find Differences Between Two Images)

```python
from PIL import Image, ImageChops

img1 = Image.open("image1.png").convert("RGB")
img2 = Image.open("image2.png").convert("RGB")

# Must be same size
if img1.size == img2.size:
    diff = ImageChops.difference(img1, img2)
    # Amplify differences for visibility
    enhanced_diff = ImageOps.autocontrast(diff)
    enhanced_diff.save("difference.png")
```

### Appended Data Detection (Data After Image EOF)

```python
import struct

def check_appended_data(filepath):
    """Check for data appended after image EOF marker."""
    with open(filepath, 'rb') as f:
        data = f.read()

    # JPEG: look for FFD9 (End of Image)
    if data[:2] == b'\xff\xd8':  # JPEG magic bytes
        eoi = data.rfind(b'\xff\xd9')
        if eoi != -1 and eoi + 2 < len(data):
            appended = data[eoi + 2:]
            return {"format": "JPEG", "appended_bytes": len(appended),
                    "preview": appended[:200].hex()}

    # PNG: look for IEND chunk
    if data[:4] == b'\x89PNG':
        iend = data.find(b'IEND')
        if iend != -1:
            # IEND chunk is 4 (length) + 4 (IEND) + 4 (CRC) = 12 bytes total
            end_pos = iend + 8  # past IEND + CRC
            if end_pos < len(data):
                appended = data[end_pos:]
                return {"format": "PNG", "appended_bytes": len(appended),
                        "preview": appended[:200].hex()}

    return {"format": "unknown", "appended_bytes": 0}
```

## Sources

- [Python 3.13 What's New](https://docs.python.org/3/whatsnew/3.13.html) -- PEP 594 dead batteries removal confirmed
- [Python 3.14 What's New](https://realpython.com/python-news-november-2025/) -- free-threaded builds, JIT, t-strings
- [Python version status](https://devguide.python.org/versions/) -- 3.13 in bugfix, 3.14 in bugfix, 3.15 in alpha
- [Python 3.14.3 release](https://blog.python.org/2026/02/python-3143-and-31312-are-now-available.html) -- latest release verified
- [Pillow 12.1.1 documentation](https://pillow.readthedocs.io/en/stable/) -- current stable release
- [Pillow 12.1.0 release notes](https://pillow.readthedocs.io/en/stable/releasenotes/12.1.0.html) -- getdata() deprecated, get_flattened_data() added
- [Pillow 12.0.0 release notes](https://pillow.readthedocs.io/en/stable/releasenotes/12.0.0.html) -- dropped Python 3.9, ImageMath.eval() removed
- [Pillow ExifTags module](https://pillow.readthedocs.io/en/stable/reference/ExifTags.html) -- GPS IFD access documentation
- [Pillow PixelAccess class](https://pillow.readthedocs.io/en/stable/reference/PixelAccess.html) -- load() vs getpixel() performance
- [Pillow Image module reference](https://pillow.readthedocs.io/en/stable/reference/Image.html) -- full API reference
- [Pillow GitHub Issue #5863](https://github.com/python-pillow/Pillow/issues/5863) -- GPSInfo integer offset workaround
- [requests 2.33.0 on PyPI](https://pypi.org/project/requests/) -- latest stable
- [requests documentation](https://requests.readthedocs.io/en/latest/community/updates/) -- CVE-2026-25645 fix, dropped Python 3.9
- [Python base64 module docs](https://docs.python.org/3/library/base64.html) -- Base16/32/64/85 support
- [Python html.parser docs](https://docs.python.org/3/library/html.parser.html) -- HTMLParser class
- [Python hashlib docs](https://docs.python.org/3/library/hashlib.html) -- hash function coverage
- [pyzbar on PyPI](https://pypi.org/project/pyzbar/) -- requires zbar C library, not stdlib-compatible
- [Pillow-only steganography approach](https://cprieto.com/posts/2019/04/steganography-python-and-pillow.html) -- LSB without NumPy
- [GPS EXIF extraction with Python](https://www.blog.pythonlibrary.org/2021/01/13/getting-gps-exif-data-with-python/) -- get_ifd pattern
- [Coordinate conversion formulas](https://gsp.humboldt.edu/olm/Courses/GSP_318/03_6_ConvertingCoordinates.html) -- DMS to DD math
