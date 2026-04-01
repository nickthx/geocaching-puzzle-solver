# Phase 4: Page and Image Analysis - Research

**Researched:** 2026-04-01
**Domain:** HTML page extraction (geocaching.com), image analysis (EXIF/GPS, steganography, channel analysis)
**Confidence:** HIGH

## Summary

Phase 4 introduces two new scripts: `html_extractor.py` for parsing geocaching.com cache pages and `image_analyzer.py` for analyzing puzzle images. This is the first phase that uses external dependencies (Pillow 12.1.1 and requests 2.33.1), moving beyond the stdlib-only constraint of Phases 1-3. Both scripts follow the established CLI pattern (argparse subcommands, JSON to stdout) from `coordinate_extractor.py` and `cipher_solver.py`.

The HTML extractor parses saved geocaching.com page HTML using Python's stdlib `html.parser.HTMLParser`. Geocaching.com uses ASP.NET-style element IDs (`ctl00_ContentBody_*`) that are well-documented through the geocaching userscript ecosystem. The extractor handles metadata extraction (title, GC code, D/T, owner), content extraction (descriptions, hints with ROT13 decryption), hidden content detection (HTML comments, zero-width characters, white-on-white text, disguised hyperlinks), and image URL harvesting. The browser-first input mode (PIPE-06) means Claude reads authenticated pages in Chrome and saves HTML; the script processes saved files.

The image analyzer uses Pillow 12.1.1 for all image operations: EXIF/GPS extraction via `getexif()`/`get_ifd(0x8825)`, RGB channel separation via `image.split()`, brightness/contrast enhancement via `ImageEnhance`, LSB steganography extraction via `PixelAccess` (PNG only), EOF-appended data detection via raw byte scanning for JPEG FFD9/PNG IEND markers, and image diffing via `ImageChops.difference()`.

**Primary recommendation:** Build html_extractor.py (PIPE requirements) and image_analyzer.py (IMAG requirements) as two separate scripts with subcommand CLIs. Split into 3 plans: (1) html_extractor.py with metadata + content extraction, (2) html_extractor.py hidden content detection + browser fallback mode, (3) image_analyzer.py with all IMAG requirements.

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| PIPE-01 | Extract puzzle description text, title, GC code, D/T, owner, attributes from page via browser automation | HTMLParser-based extraction targeting `ctl00_ContentBody_*` element IDs. Browser automation means Claude reads the page in Chrome; the script parses saved HTML. |
| PIPE-02 | Decrypt ROT13 hint automatically as first analysis step | `codecs.decode(text, 'rot_13')` applied to `ctl00_ContentBody_uxEncryptedHint` content. Already proven in Phase 2 cipher_solver.py. |
| PIPE-03 | Detect hidden content in HTML source (comments, white-on-white text, zero-width characters) | HTMLParser `handle_comment()` for comments; regex for `color:white`/`color:#ffffff` on white backgrounds; `unicodedata` + char checks for U+200B/200C/200D/FEFF zero-width chars. |
| PIPE-04 | Extract all image URLs from cache page for downstream analysis | Parse `<img>` tags in description, resolve relative URLs via `urllib.parse.urljoin()`, collect from `ctl00_ContentBody_LongDescription` and `ctl00_ContentBody_ShortDescription`. |
| PIPE-05 | Analyze title and GC code for cipher clues (anagrams, cipher name references, thematic hints) | Pattern matching on extracted title and GC code: check for cipher name substrings (caesar, vigenere, morse, etc.), detect anagram indicators, flag thematic keywords. |
| PIPE-06 | Support browser-first input mode with paste/file fallback | Script accepts `--file path.html` for saved page content and `--text "pasted HTML"` for clipboard paste. Browser interaction is Claude's responsibility (read page, save/paste). Script provides `--mode browser` hint in output when file input succeeds. |
| PIPE-07 | Detect hidden hyperlinks disguised as plain text or images | Parse `<a>` tags where display text differs from href, or where link styling makes it invisible (color matching background, font-size:0, display:none). Also detect image-wrapped links. |
| IMAG-01 | Extract EXIF metadata including GPS coordinates | Pillow `getexif()` + `get_ifd(IFD.GPSInfo)` for GPS data. Convert DMS tuples to decimal degrees. Extract Make, Model, DateTime, Artist, ImageDescription, UserComment, Copyright. |
| IMAG-02 | Extract RGB color values at specified pixel locations as hex codes | `image.getpixel((x, y))` returns RGB tuple; format as `f"#{r:02x}{g:02x}{b:02x}"`. Accept `--pixels "x1,y1 x2,y2"` CLI arg. |
| IMAG-03 | Separate and save individual R/G/B channels for inspection | `image.split()` returns (R, G, B) channels as separate Image objects; save each to file. |
| IMAG-04 | Adjust brightness/contrast to reveal near-invisible text | `ImageEnhance.Brightness(image).enhance(factor)` and `ImageEnhance.Contrast(image).enhance(factor)`. Also `ImageOps.autocontrast()` and `ImageOps.equalize()`. |
| IMAG-05 | Perform LSB extraction on PNG images (skip JPEGs) | Check `image.format == 'PNG'` before LSB extraction. Use `image.load()` PixelAccess for `pixel & 1` on each channel. Assemble bits into bytes, check if result is printable text. |
| IMAG-06 | Detect data appended after EOF markers in image files | Read raw bytes: JPEG EOF is `b'\xff\xd9'` (scan from end), PNG EOF is `b'IEND'` chunk followed by CRC. If data exists after marker, extract and report. |
| IMAG-07 | Diff two images using XOR/subtract operations | `ImageChops.difference(img1, img2)` for visual diff. Images must be same size; resize smaller to match if needed. Save diff image and report non-zero pixel count. |
| IMAG-08 | Report image dimensions as potential coordinate digit sources | `image.size` returns (width, height). Report dimensions and suggest how digits could map to coordinates (e.g., 1920x1080 -> digits 1,9,2,0,1,0,8,0). |
</phase_requirements>

## Standard Stack

### Core (new external dependencies for Phase 4)

| Library | Version | Purpose | Why Standard | Confidence |
|---------|---------|---------|--------------|------------|
| Pillow | 12.1.1 | Image analysis: EXIF, channels, enhancement, LSB, diffs | Only serious Python image library. Installed and verified on this machine. | HIGH |
| requests | 2.33.1 | HTTP client for fetching images, GeoCheck validation | Stable, universally supported. Just installed and verified. | HIGH |

### Core (stdlib, no install needed)

| Module | Purpose | Why Standard | Confidence |
|--------|---------|--------------|------------|
| `html.parser` | Parse geocaching.com HTML pages | Stdlib HTMLParser sufficient for ASP.NET-rendered pages; no BeautifulSoup needed | HIGH |
| `html` | Entity decoding | `html.unescape()` for `&#78;`, `&amp;`, etc. in puzzle content | HIGH |
| `urllib.parse` | URL manipulation | `urljoin()` for resolving relative image URLs, `unquote()` for URL decoding | HIGH |
| `codecs` | ROT13 decryption | `codecs.decode(text, 'rot_13')` for automatic hint decryption | HIGH |
| `unicodedata` | Zero-width character detection | Character name lookups for U+200B, U+200C, U+200D, U+FEFF | HIGH |
| `re` | Pattern matching | Regex for CSS color matching, coordinate patterns, cipher name detection | HIGH |
| `struct` | Binary data unpacking | Reading EXIF GPS rational values, parsing appended data after EOF | HIGH |
| `io` | In-memory streams | `BytesIO` for downloaded image -> Pillow without temp files | HIGH |
| `argparse` | CLI interface | Subcommand structure per Phase 1-3 pattern | HIGH |
| `json` | Structured output | All results as JSON to stdout per project constraint | HIGH |
| `pathlib` | Path handling | Cross-platform file paths (Windows backslash handling) | HIGH |
| `os` | File operations | File existence checks, size reporting | HIGH |

### Pillow Modules Used

| Module | Purpose | Specific APIs |
|--------|---------|---------------|
| `PIL.Image` | Core image operations | `open()`, `getexif()`, `split()`, `load()`, `getpixel()`, `size`, `format`, `convert()` |
| `PIL.ExifTags` | Tag name lookups | `TAGS`, `GPSTAGS`, `IFD` enum |
| `PIL.ImageEnhance` | Brightness/contrast | `Brightness(img).enhance(f)`, `Contrast(img).enhance(f)` |
| `PIL.ImageOps` | Whole-image transforms | `autocontrast()`, `equalize()`, `invert()` |
| `PIL.ImageChops` | Image arithmetic | `difference(img1, img2)` for visual diff |
| `PIL.ImageStat` | Statistical analysis | `Stat(image)` for mean, stddev, extrema per channel |
| `PIL.ImageFilter` | Convolution filters | `FIND_EDGES` for edge detection (optional) |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `html.parser` | BeautifulSoup | Violates stdlib constraint; HTMLParser is sufficient for known geocaching.com structure |
| Pillow PixelAccess | NumPy arrays | NumPy adds 50+ MB dependency; PixelAccess adequate for puzzle images (<2000x2000) |
| `struct` for EXIF | exifread library | Pillow 12.x handles EXIF natively via `getexif()`/`get_ifd()` |

**Installation:**
```bash
pip install Pillow==12.1.1 requests==2.33.1
```

**Version verification:** Both packages verified installed on this machine:
- Pillow 12.1.1 (2026-02-11)
- requests 2.33.1 (2026-03-25, installed today)

## Architecture Patterns

### Recommended Project Structure

```
skills/geocaching-puzzle-solver/scripts/
    coordinate_extractor.py   # Phase 1 (exists)
    cipher_solver.py          # Phase 2-3 (exists)
    number_converter.py       # Phase 3 (exists)
    html_extractor.py         # Phase 4 NEW
    image_analyzer.py         # Phase 4 NEW
```

### Pattern 1: HTMLParser Subclass for Geocaching Pages

**What:** Custom `HTMLParser` subclass that tracks element IDs and extracts structured data from geocaching.com pages.

**When to use:** Parsing saved HTML files from geocaching.com cache detail pages.

**Implementation:**

```python
from html.parser import HTMLParser
import codecs
import html
import re
from urllib.parse import urljoin

class GeocachePageParser(HTMLParser):
    """Parse geocaching.com cache detail page HTML.

    Extracts metadata (title, GC code, D/T, owner), content
    (descriptions, hint), images, and hidden elements.
    """

    # Known geocaching.com element IDs (ASP.NET control IDs)
    ELEMENT_MAP = {
        'ctl00_ContentBody_CacheName': 'cache_name',
        'ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoCode': 'gc_code',
        'ctl00_ContentBody_uxLegendScale': 'difficulty',
        'ctl00_ContentBody_Localize12': 'terrain',
        'ctl00_ContentBody_mcd1': 'placed_by',
        'ctl00_ContentBody_mcd2': 'cache_info',
        'ctl00_ContentBody_ShortDescription': 'short_description',
        'ctl00_ContentBody_LongDescription': 'long_description',
        'ctl00_ContentBody_uxEncryptedHint': 'encrypted_hint',
        'ctl00_ContentBody_detailWidget': 'attributes',
        'ctl00_ContentBody_size': 'container_size',
        'ctl00_ContentBody_Location': 'location',
        'ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoLinkControl': 'coordinates',
    }

    def __init__(self, base_url=''):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.result = {}
        self.images = []
        self.hidden_content = []
        self._current_id = None
        self._current_field = None
        self._capture_depth = 0
        self._captured_text = []

    def handle_starttag(self, tag, attrs):
        attr_dict = dict(attrs)
        elem_id = attr_dict.get('id', '')

        # Track known geocaching elements
        if elem_id in self.ELEMENT_MAP:
            self._current_field = self.ELEMENT_MAP[elem_id]
            self._current_id = elem_id
            self._capture_depth = 1
            self._captured_text = []
        elif self._capture_depth > 0:
            self._capture_depth += 1

        # Collect image URLs
        if tag == 'img':
            src = attr_dict.get('src', '')
            if src:
                self.images.append(urljoin(self.base_url, src))

        # Detect hidden links (PIPE-07)
        if tag == 'a':
            style = attr_dict.get('style', '')
            href = attr_dict.get('href', '')
            if self._is_hidden_style(style) and href:
                self.hidden_content.append({
                    'type': 'hidden_link',
                    'href': href,
                    'style': style,
                })

    def handle_data(self, data):
        if self._capture_depth > 0:
            self._captured_text.append(data)

    def handle_endtag(self, tag):
        if self._capture_depth > 0:
            self._capture_depth -= 1
            if self._capture_depth == 0 and self._current_field:
                text = ''.join(self._captured_text).strip()
                self.result[self._current_field] = text
                self._current_field = None

    def handle_comment(self, data):
        """Capture HTML comments as hidden content (PIPE-03)."""
        stripped = data.strip()
        if stripped and not stripped.startswith(('/', '[if')):
            self.hidden_content.append({
                'type': 'html_comment',
                'content': stripped,
            })

    @staticmethod
    def _is_hidden_style(style):
        """Detect CSS that hides an element."""
        style_lower = style.lower().replace(' ', '')
        return any(p in style_lower for p in [
            'display:none', 'visibility:hidden',
            'font-size:0', 'color:#ffffff', 'color:white',
            'opacity:0',
        ])
```

### Pattern 2: EXIF/GPS Extraction with Pillow 12.x

**What:** Extract GPS coordinates and metadata from image EXIF data using the correct `get_ifd()` pattern.

**When to use:** Analyzing puzzle images that may contain GPS coordinates in EXIF metadata.

**Critical detail:** NEVER use `exif[0x8825]` directly -- it returns an integer offset, not a dict. Always use `exif.get_ifd(0x8825)` or `exif.get_ifd(IFD.GPSInfo)`.

```python
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS, IFD

def extract_exif(image_path):
    """Extract EXIF metadata including GPS coordinates.

    Returns dict with labeled EXIF fields and decoded GPS coordinates.
    """
    img = Image.open(image_path)
    exif = img.getexif()

    if not exif:
        return {'exif': {}, 'gps': None, 'has_exif': False}

    # Extract standard EXIF tags
    labeled = {}
    for tag_id, value in exif.items():
        tag_name = TAGS.get(tag_id, f'Tag_{tag_id}')
        # Skip binary/large data
        if isinstance(value, bytes) and len(value) > 100:
            labeled[tag_name] = f'<binary {len(value)} bytes>'
        else:
            labeled[tag_name] = str(value)

    # Extract GPS IFD (the correct way for Pillow 12.x)
    gps_ifd = exif.get_ifd(IFD.GPSInfo)  # or exif.get_ifd(0x8825)
    gps_data = None

    if gps_ifd:
        gps_labeled = {
            GPSTAGS.get(k, f'GPSTag_{k}'): v
            for k, v in gps_ifd.items()
        }

        # Convert GPS DMS tuples to decimal degrees
        lat = _gps_to_decimal(
            gps_labeled.get('GPSLatitude'),
            gps_labeled.get('GPSLatitudeRef', 'N'),
        )
        lon = _gps_to_decimal(
            gps_labeled.get('GPSLongitude'),
            gps_labeled.get('GPSLongitudeRef', 'E'),
        )

        if lat is not None and lon is not None:
            gps_data = {
                'latitude': lat,
                'longitude': lon,
                'latitude_ref': gps_labeled.get('GPSLatitudeRef'),
                'longitude_ref': gps_labeled.get('GPSLongitudeRef'),
                'altitude': gps_labeled.get('GPSAltitude'),
                'raw': gps_labeled,
            }

    return {
        'exif': labeled,
        'gps': gps_data,
        'has_exif': True,
    }


def _gps_to_decimal(dms_tuple, ref):
    """Convert GPS DMS tuple ((deg, 1), (min, 1), (sec, 100)) to decimal.

    Pillow returns GPS coordinates as tuples of IFDRational values.
    Each rational is a (numerator, denominator) pair or a float.
    """
    if dms_tuple is None:
        return None

    try:
        # Handle IFDRational objects (they support float conversion)
        degrees = float(dms_tuple[0])
        minutes = float(dms_tuple[1])
        seconds = float(dms_tuple[2])

        decimal = degrees + minutes / 60.0 + seconds / 3600.0

        if ref in ('S', 'W'):
            decimal = -decimal

        return round(decimal, 6)
    except (TypeError, IndexError, ValueError):
        return None
```

### Pattern 3: LSB Steganography Extraction (PNG only)

**What:** Extract least significant bits from each pixel channel to detect hidden data.

**When to use:** Analyzing PNG images for steganographic content. NEVER run on JPEGs (lossy compression destroys LSB data).

```python
from PIL import Image

def extract_lsb(image_path, num_bytes=1000):
    """Extract LSB data from a PNG image.

    Args:
        image_path: Path to PNG image.
        num_bytes: Maximum number of bytes to extract.

    Returns:
        Dict with extracted data analysis.
    """
    img = Image.open(image_path)

    # Guard: only process lossless formats
    if img.format not in ('PNG', 'BMP', 'TIFF'):
        return {
            'error': f'LSB extraction skipped: {img.format} is lossy',
            'recommendation': 'LSB only works on lossless formats (PNG, BMP)',
        }

    img = img.convert('RGB')
    px = img.load()
    width, height = img.size

    bits = []
    total_bits_needed = num_bytes * 8

    for y in range(height):
        for x in range(width):
            r, g, b = px[x, y]
            bits.extend([r & 1, g & 1, b & 1])
            if len(bits) >= total_bits_needed:
                break
        if len(bits) >= total_bits_needed:
            break

    # Convert bits to bytes
    extracted_bytes = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte_val = 0
        for bit_pos in range(8):
            byte_val = (byte_val << 1) | bits[i + bit_pos]
        extracted_bytes.append(byte_val)

    # Analyze the extracted data
    printable_count = sum(1 for b in extracted_bytes if 32 <= b < 127)
    total = len(extracted_bytes)
    printable_ratio = printable_count / total if total > 0 else 0

    result = {
        'bytes_extracted': total,
        'printable_ratio': round(printable_ratio, 3),
        'likely_contains_data': printable_ratio > 0.7,
    }

    if printable_ratio > 0.7:
        # Decode as text
        try:
            text = extracted_bytes.decode('ascii', errors='replace')
            # Find null terminator or garbage boundary
            null_pos = text.find('\x00')
            if null_pos > 0:
                text = text[:null_pos]
            result['extracted_text'] = text.strip()
        except Exception:
            result['extracted_text'] = None

    return result
```

### Pattern 4: EOF-Appended Data Detection

**What:** Scan for data appended after image EOF markers (JPEG `FFD9`, PNG `IEND` chunk).

```python
def detect_appended_data(image_path):
    """Detect data appended after image EOF markers.

    JPEG: scan for last FFD9 marker
    PNG: scan for IEND chunk + 4-byte CRC

    Returns dict with findings.
    """
    with open(image_path, 'rb') as f:
        data = f.read()

    file_size = len(data)
    result = {'file_size': file_size, 'appended_data': None}

    # Detect format from magic bytes
    if data[:2] == b'\xff\xd8':
        # JPEG: find last FFD9 marker
        # Must parse properly -- FFD9 can appear inside JPEG data
        # Simple approach: find last occurrence of FFD9
        eof_pos = data.rfind(b'\xff\xd9')
        if eof_pos != -1:
            eof_pos += 2  # skip past the marker
            if eof_pos < file_size:
                appended = data[eof_pos:]
                result['format'] = 'JPEG'
                result['eof_marker_pos'] = eof_pos
                result['appended_bytes'] = len(appended)
                result['appended_data'] = _analyze_appended(appended)

    elif data[:8] == b'\x89PNG\r\n\x1a\n':
        # PNG: find IEND chunk
        iend_pos = data.find(b'IEND')
        if iend_pos != -1:
            # IEND chunk: 4-byte length + 4-byte type + 4-byte CRC = skip 8 after IEND
            # But length field is 4 bytes before IEND, and CRC is 4 bytes after IEND+data
            # IEND has 0-byte data, so: [4-len][IEND][4-CRC] = 12 bytes total
            eof_pos = iend_pos + 8  # IEND(4) + CRC(4)
            if eof_pos < file_size:
                appended = data[eof_pos:]
                result['format'] = 'PNG'
                result['eof_marker_pos'] = eof_pos
                result['appended_bytes'] = len(appended)
                result['appended_data'] = _analyze_appended(appended)

    return result


def _analyze_appended(data):
    """Analyze appended byte data for content type."""
    if not data:
        return None

    # Check for known file signatures
    if data[:2] == b'PK':
        return {'type': 'zip_archive', 'size': len(data)}
    if data[:3] == b'Rar':
        return {'type': 'rar_archive', 'size': len(data)}
    if data[:4] == b'%PDF':
        return {'type': 'pdf_document', 'size': len(data)}

    # Check if it's text
    try:
        text = data.decode('utf-8', errors='strict')
        return {'type': 'text', 'content': text[:500], 'size': len(data)}
    except UnicodeDecodeError:
        pass

    return {'type': 'binary', 'size': len(data), 'hex_preview': data[:64].hex()}
```

### Anti-Patterns to Avoid

- **Using `exif[0x8825]` directly:** Returns integer offset, not GPS dict. Always use `get_ifd(0x8825)`.
- **Running LSB on JPEGs:** JPEG compression destroys LSB data. Always check `image.format` first.
- **Using `ImageMath.eval()`:** Removed in Pillow 12.0. Use `ImageMath.lambda_eval()` instead.
- **Using `getdata()` for pixel data:** Deprecated in Pillow 12.1.0. Use `get_flattened_data()` instead.
- **Assuming geocaching.com element IDs are stable forever:** ASP.NET control IDs have changed before. Design parser to gracefully handle missing elements.
- **Using BeautifulSoup or lxml:** Violates the stdlib+Pillow+requests dependency constraint. `html.parser` is sufficient.
- **Hardcoding image file paths without quoting:** Windows paths contain spaces ("geocaching puzzles"). Always use `pathlib.Path` or quote paths.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Image EXIF extraction | Custom EXIF parser | `Image.getexif()` + `get_ifd()` | EXIF format is complex; Pillow handles all variants including MakerNote |
| GPS DMS-to-decimal | Manual byte parsing | Pillow `IFDRational` objects support `float()` | Pillow returns rational values that auto-convert cleanly |
| Image channel separation | Manual pixel-by-pixel copy | `image.split()` | Returns separate channel images in one call |
| Brightness/contrast | Manual pixel arithmetic | `ImageEnhance.Brightness/Contrast` | Handles edge cases, floating point precision, and gamma |
| Image diffing | Pixel-by-pixel XOR loop | `ImageChops.difference()` | Optimized C implementation, handles mode conversion |
| Auto-contrast/equalize | Custom histogram stretching | `ImageOps.autocontrast()`/`equalize()` | Battle-tested implementations handle edge cases |
| ROT13 hint decryption | Manual chr/ord rotation | `codecs.decode(text, 'rot_13')` | One-liner, stdlib, already used in cipher_solver.py |
| HTML entity decoding | Regex replacement | `html.unescape()` | Handles all named and numeric entities correctly |
| URL resolution | String concatenation | `urllib.parse.urljoin()` | Handles relative paths, protocol-relative URLs, edge cases |

**Key insight:** Both Pillow and stdlib provide well-tested solutions for every image and HTML operation needed. The only custom code needed is the geocaching-specific logic (element ID mapping, puzzle-specific heuristics, coordinate-from-pixels interpretation).

## Common Pitfalls

### Pitfall 1: GPSInfo Returns Integer Instead of Dict
**What goes wrong:** `exif[0x8825]` returns an integer offset, not the GPS data dictionary.
**Why it happens:** Pillow's `getexif()` stores IFD pointers as integer offsets; the actual sub-directory must be fetched separately.
**How to avoid:** Always use `exif.get_ifd(IFD.GPSInfo)` or `exif.get_ifd(0x8825)`.
**Warning signs:** Getting `TypeError: 'int' object is not iterable` when iterating GPS data.

### Pitfall 2: LSB Extraction on JPEG Images
**What goes wrong:** LSB extraction produces random noise, not hidden data.
**Why it happens:** JPEG is a lossy format; compression modifies least significant bits.
**How to avoid:** Check `image.format` and only extract LSB from PNG, BMP, or TIFF.
**Warning signs:** `printable_ratio` near 0.25 (random bytes) instead of >0.7 (hidden text).

### Pitfall 3: JPEG FFD9 Marker Appearing Mid-Stream
**What goes wrong:** False positive on appended data detection -- finding FFD9 inside JPEG data.
**Why it happens:** FFD9 can appear inside JPEG entropy-coded data (it's escaped by FF00 in valid streams, but some encoders produce non-standard files).
**How to avoid:** Use `rfind(b'\xff\xd9')` to find the LAST occurrence (the actual EOF), not the first. This is a practical heuristic; a full JPEG parser would be more precise but unnecessary for puzzle detection.
**Warning signs:** "Appended data" that is actually part of the JPEG image data.

### Pitfall 4: Geocaching.com Element IDs Changing
**What goes wrong:** Parser silently fails to extract some fields.
**Why it happens:** ASP.NET control IDs can change with site updates.
**How to avoid:** Design parser to gracefully handle missing elements -- return `None` for missing fields rather than raising exceptions. Include a `fields_found` list in output so the caller knows what was extracted. Also support fallback regex patterns for critical fields.
**Warning signs:** Empty/null values for fields that should have data.

### Pitfall 5: White-on-White Text Detection False Positives
**What goes wrong:** Normal white-background pages flagged as having hidden text.
**Why it happens:** Many geocaching pages use white backgrounds with white borders or spacers.
**How to avoid:** Only flag text content (not empty elements) with white-on-white styling. Check that the element contains non-whitespace text.
**Warning signs:** Dozens of "hidden text" findings that are just empty styled elements.

### Pitfall 6: Zero-Width Characters in Normal Unicode Text
**What goes wrong:** False positive hidden content detection from legitimate Unicode formatting.
**Why it happens:** Zero-width joiners (U+200D) appear in some emoji sequences and RTL text.
**How to avoid:** Only flag zero-width characters that appear within ASCII/Latin text blocks, not in emoji or RTL contexts. Count consecutive zero-width chars -- a single ZWJ in an emoji is normal; a sequence of ZWNJs in puzzle text is suspicious.
**Warning signs:** Flagging emoji (which use ZWJ) as hidden content.

### Pitfall 7: Windows Path Spaces in Subprocess Calls
**What goes wrong:** Scripts fail when invoked with paths containing spaces.
**Why it happens:** The project directory is "geocaching puzzles" (space in name).
**How to avoid:** Use `pathlib.Path` for all file operations. In `argparse`, paths are received as strings already handled by the shell. In tests, use `os.path.join()` for path construction.
**Warning signs:** `FileNotFoundError` on paths that visually look correct.

### Pitfall 8: PNG IEND Chunk CRC Calculation
**What goes wrong:** Off-by-one error in determining where appended data starts.
**Why it happens:** PNG chunks have structure: [4-byte length][4-byte type][data][4-byte CRC]. IEND has 0 bytes of data, but the 4-byte length field comes BEFORE the type name.
**How to avoid:** After finding `IEND` in the byte stream, the actual end is `iend_pos + 8` (4 bytes for "IEND" type + 4 bytes for CRC). The 4-byte length field is at `iend_pos - 4`.
**Warning signs:** "Appended data" that starts with 4 bytes of CRC.

## Code Examples

### Zero-Width Character Detection (PIPE-03)

```python
import unicodedata

# Zero-width characters used in steganography
ZERO_WIDTH_CHARS = {
    '\u200b': 'ZWSP (Zero Width Space)',
    '\u200c': 'ZWNJ (Zero Width Non-Joiner)',
    '\u200d': 'ZWJ (Zero Width Joiner)',
    '\u200e': 'LRM (Left-to-Right Mark)',
    '\u200f': 'RLM (Right-to-Left Mark)',
    '\u202c': 'PDF (Pop Directional Formatting)',
    '\ufeff': 'BOM (Byte Order Mark / ZWNBSP)',
    '\u2060': 'WJ (Word Joiner)',
    '\u2061': 'FA (Function Application)',
    '\u2062': 'IT (Invisible Times)',
    '\u2063': 'IS (Invisible Separator)',
}


def detect_zero_width(text):
    """Detect zero-width characters in text that may encode hidden data.

    Returns dict with findings including positions and decoded attempt.
    """
    findings = []
    for i, char in enumerate(text):
        if char in ZERO_WIDTH_CHARS:
            findings.append({
                'position': i,
                'char': f'U+{ord(char):04X}',
                'name': ZERO_WIDTH_CHARS[char],
                'context': text[max(0, i-10):i+10].replace(char, '[ZW]'),
            })

    if not findings:
        return {'found': False, 'count': 0}

    # Attempt binary decode (common zero-width stego pattern)
    zw_chars = [text[f['position']] for f in findings]
    binary_attempt = _try_zw_binary_decode(zw_chars)

    return {
        'found': True,
        'count': len(findings),
        'positions': findings,
        'binary_decode_attempt': binary_attempt,
    }


def _try_zw_binary_decode(chars):
    """Try to decode zero-width chars as binary (ZWSP=0, ZWNJ=1 pattern)."""
    # Common encoding: ZWSP = 0, ZWNJ = 1
    bit_map = {'\u200b': '0', '\u200c': '1'}
    bits = ''.join(bit_map.get(c, '') for c in chars)

    if len(bits) < 8:
        return None

    # Try to decode as 8-bit ASCII
    try:
        byte_list = [int(bits[i:i+8], 2) for i in range(0, len(bits) - 7, 8)]
        text = ''.join(chr(b) for b in byte_list if 32 <= b < 127)
        if len(text) > 2:
            return text
    except ValueError:
        pass

    return None
```

### Hidden Style Detection (PIPE-03, PIPE-07)

```python
import re

def detect_hidden_styles(html_content):
    """Detect elements with CSS styles that hide content.

    Finds white-on-white text, display:none with content,
    zero-size fonts, and invisible elements.
    """
    patterns = [
        # White text on white background
        (r'style\s*=\s*"[^"]*color\s*:\s*(?:white|#fff(?:fff)?)\b[^"]*"',
         'white_text'),
        # Display none with text content
        (r'style\s*=\s*"[^"]*display\s*:\s*none[^"]*"[^>]*>[^<]+<',
         'display_none'),
        # Font-size: 0
        (r'style\s*=\s*"[^"]*font-size\s*:\s*0[^"]*"[^>]*>[^<]+<',
         'zero_font'),
        # Visibility hidden with content
        (r'style\s*=\s*"[^"]*visibility\s*:\s*hidden[^"]*"[^>]*>[^<]+<',
         'visibility_hidden'),
        # Opacity 0
        (r'style\s*=\s*"[^"]*opacity\s*:\s*0[^"]*"[^>]*>[^<]+<',
         'zero_opacity'),
    ]

    findings = []
    for pattern, hide_type in patterns:
        for match in re.finditer(pattern, html_content, re.IGNORECASE):
            findings.append({
                'type': hide_type,
                'match': match.group()[:200],
                'position': match.start(),
            })

    return findings
```

### Image Dimension Analysis (IMAG-08)

```python
def analyze_dimensions(image_path):
    """Report image dimensions as potential coordinate digit sources.

    Geocaching puzzles sometimes encode coordinate digits in image
    dimensions (e.g., a 1920x1080 image -> digits 1,9,2,0,1,0,8,0).
    """
    img = Image.open(image_path)
    width, height = img.size

    # Extract individual digits
    width_digits = [int(d) for d in str(width)]
    height_digits = [int(d) for d in str(height)]
    all_digits = width_digits + height_digits

    return {
        'width': width,
        'height': height,
        'width_digits': width_digits,
        'height_digits': height_digits,
        'all_digits': all_digits,
        'digit_count': len(all_digits),
        'note': 'Image dimensions may encode coordinate digits in puzzle caches',
    }
```

### Channel Separation with Save (IMAG-03)

```python
from PIL import Image
from pathlib import Path

def separate_channels(image_path, output_dir=None):
    """Separate R, G, B channels and save as individual images.

    Args:
        image_path: Path to input image.
        output_dir: Directory to save channel images. Defaults to same dir as input.

    Returns:
        Dict with paths to saved channel images and analysis.
    """
    img_path = Path(image_path)
    img = Image.open(img_path)
    img_rgb = img.convert('RGB')

    r, g, b = img_rgb.split()

    if output_dir is None:
        output_dir = img_path.parent
    else:
        output_dir = Path(output_dir)

    stem = img_path.stem
    channels = {'R': r, 'G': g, 'B': b}
    saved = {}

    for name, channel in channels.items():
        out_path = output_dir / f'{stem}_{name}.png'
        channel.save(str(out_path))
        saved[name] = str(out_path)

    return {
        'channels_saved': saved,
        'original_size': list(img.size),
        'original_mode': img.mode,
    }
```

## Geocaching.com Page Structure Reference

### Known Element IDs (from userscript ecosystem analysis)

| Element ID | Field | Type | Notes |
|------------|-------|------|-------|
| `ctl00_ContentBody_CacheName` | Cache name/title | `<span>` | Text content is the cache name |
| `ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoCode` | GC code | `<span>` class `CoordInfoCode` | e.g., "GC12345" |
| `ctl00_ContentBody_uxLegendScale` | Difficulty rating | Container | Contains star images; parse `alt` or `title` attribute |
| `ctl00_ContentBody_Localize12` | Terrain rating | Container | Same star-image pattern as difficulty |
| `ctl00_ContentBody_mcd1` | "A cache by [owner]" | `<div>` | Contains `<a>` with owner name |
| `ctl00_ContentBody_mcd2` | Hidden date / cache type | `<div>` | Parse "Hidden : MM/DD/YYYY" text |
| `ctl00_ContentBody_ShortDescription` | Short description | `<span>` | May contain HTML; user-supplied content |
| `ctl00_ContentBody_LongDescription` | Long description | `<span>` | Main puzzle content; HTML with images |
| `ctl00_ContentBody_uxEncryptedHint` | Encrypted hint | `<div>` | ROT13 encoded text |
| `ctl00_ContentBody_lnkDH` | "Decrypt" link | `<a>` | Click toggles hint decryption |
| `ctl00_ContentBody_detailWidget` | Attributes | Container | Contains attribute icons |
| `ctl00_ContentBody_size` | Container size | Container | Contains size description |
| `ctl00_ContentBody_Location` | Location (region) | `<span>` | e.g., "In Ohio, United States" |
| `ctl00_ContentBody_lblFindCounts` | Find count | `<span>` | Number of finds |
| `ctl00_ContentBody_MapLinks_MapLinks` | Map links | `<ul>` | Contains coordinate links |

### Input Mode Design (PIPE-06)

The browser-first workflow:
1. **Browser mode (preferred):** Claude reads the authenticated geocaching.com page in Chrome. Claude copies the page HTML (View Source or Save As). Claude invokes `html_extractor.py --file saved_page.html`.
2. **Paste mode (fallback):** If browser automation fails, user pastes the page content. Claude invokes `html_extractor.py --text "pasted HTML content"`.
3. **URL mode (optional):** For public (non-premium) caches, `html_extractor.py --url "https://..."` fetches via `requests.get()`. Most mystery caches require authentication, so this mode has limited utility.

The script itself does NOT perform browser automation. It processes HTML that has already been obtained. The "browser-first" strategy is a workflow instruction for the SKILL.md (Phase 6), not a feature of html_extractor.py.

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| `Image._getexif()` (flattened dict) | `Image.getexif()` + `get_ifd()` | Pillow 8.2+ | GPS data must be fetched via IFD sub-directory |
| `ImageMath.eval()` | `ImageMath.lambda_eval()` | Pillow 12.0.0 | `eval()` removed for security; use lambda-based API |
| `getdata()` | `get_flattened_data()` | Pillow 12.1.0 | `getdata()` deprecated; new name for clarity |
| `imghdr` module | `Image.open(f).format` | Python 3.13 (PEP 594) | stdlib `imghdr` removed; Pillow handles format detection |
| Separate `exifread` library | Pillow native EXIF | Pillow 8.x+ | No external EXIF library needed |

**Deprecated/outdated:**
- `ImageMath.eval()`: Removed in Pillow 12.0.0. Use `ImageMath.lambda_eval()`.
- `Image._getexif()`: Private API, replaced by `Image.getexif()`.
- `getdata()` on Image: Deprecated 12.1.0; use `get_flattened_data()`.
- `imghdr` stdlib module: Removed in Python 3.13 (PEP 594).

## Open Questions

1. **Geocaching.com Element ID Stability**
   - What we know: ASP.NET control IDs documented through userscript ecosystem. Multiple independent scripts (CacheTour, Project-GC) use these IDs successfully.
   - What's unclear: How frequently Geocaching.com updates their HTML structure. Last known change was reported on userscripts-mirror.org but no date found.
   - Recommendation: Implement extraction with known IDs but add fallback regex patterns for critical fields (GC code, description, hint). Include a `parser_version` field in output so stale parsers can be detected.

2. **Difficulty/Terrain Parsing Details**
   - What we know: D/T stored in star image containers with IDs `ctl00_ContentBody_uxLegendScale` and `ctl00_ContentBody_Localize12`.
   - What's unclear: Exact HTML structure (img alt text vs. image filename pattern vs. aria attributes).
   - Recommendation: Parse star images via alt text pattern (`"X out of 5"`) with fallback to counting star images. Accept that this may need adjustment after first real page test.

3. **Attribute Widget HTML Structure**
   - What we know: Attributes are in `ctl00_ContentBody_detailWidget` container.
   - What's unclear: Whether attributes are `<img>` tags with alt text, `<span>` elements, or a different structure.
   - Recommendation: Extract alt text from attribute images as a first pass. Flag if structure is unrecognized.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | All scripts | Yes | 3.14.3 | -- |
| Pillow | image_analyzer.py (IMAG-*) | Yes | 12.1.1 | -- |
| requests | html_extractor.py URL mode | Yes | 2.33.1 | File/paste input only |
| html.parser | html_extractor.py | Yes | stdlib | -- |
| codecs (rot_13) | PIPE-02 hint decryption | Yes | stdlib | -- |
| unicodedata | PIPE-03 zero-width detection | Yes | stdlib | -- |

**Missing dependencies with no fallback:** None. All required dependencies are available.

**Missing dependencies with fallback:** None.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | unittest (stdlib, Python 3.14.3) |
| Config file | None (unittest discovery via `python -m unittest`) |
| Quick run command | `python -m pytest tests/test_html_extractor.py tests/test_image_analyzer.py -x` |
| Full suite command | `python -m pytest tests/ -x` |

### Phase Requirements -> Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| PIPE-01 | Extract title, GC code, D/T, owner, description, attributes | unit | `python -m pytest tests/test_html_extractor.py::TestMetadataExtraction -x` | No -- Wave 0 |
| PIPE-02 | Decrypt ROT13 hint | unit | `python -m pytest tests/test_html_extractor.py::TestHintDecryption -x` | No -- Wave 0 |
| PIPE-03 | Detect hidden HTML comments, white-on-white, zero-width | unit | `python -m pytest tests/test_html_extractor.py::TestHiddenContentDetection -x` | No -- Wave 0 |
| PIPE-04 | Extract all image URLs | unit | `python -m pytest tests/test_html_extractor.py::TestImageUrlExtraction -x` | No -- Wave 0 |
| PIPE-05 | Analyze title/GC code for cipher clues | unit | `python -m pytest tests/test_html_extractor.py::TestCipherClueDetection -x` | No -- Wave 0 |
| PIPE-06 | Browser-first with paste/file fallback | unit | `python -m pytest tests/test_html_extractor.py::TestInputModes -x` | No -- Wave 0 |
| PIPE-07 | Detect hidden hyperlinks | unit | `python -m pytest tests/test_html_extractor.py::TestHiddenLinkDetection -x` | No -- Wave 0 |
| IMAG-01 | EXIF extraction including GPS | unit | `python -m pytest tests/test_image_analyzer.py::TestExifExtraction -x` | No -- Wave 0 |
| IMAG-02 | Pixel color values as hex | unit | `python -m pytest tests/test_image_analyzer.py::TestPixelColorExtraction -x` | No -- Wave 0 |
| IMAG-03 | RGB channel separation | unit | `python -m pytest tests/test_image_analyzer.py::TestChannelSeparation -x` | No -- Wave 0 |
| IMAG-04 | Brightness/contrast enhancement | unit | `python -m pytest tests/test_image_analyzer.py::TestEnhancement -x` | No -- Wave 0 |
| IMAG-05 | LSB extraction (PNG only) | unit | `python -m pytest tests/test_image_analyzer.py::TestLSBExtraction -x` | No -- Wave 0 |
| IMAG-06 | EOF-appended data detection | unit | `python -m pytest tests/test_image_analyzer.py::TestEofAppendedData -x` | No -- Wave 0 |
| IMAG-07 | Image diff | unit | `python -m pytest tests/test_image_analyzer.py::TestImageDiff -x` | No -- Wave 0 |
| IMAG-08 | Image dimensions as coordinate digits | unit | `python -m pytest tests/test_image_analyzer.py::TestDimensionAnalysis -x` | No -- Wave 0 |

### Sampling Rate
- **Per task commit:** `python -m pytest tests/test_html_extractor.py tests/test_image_analyzer.py -x`
- **Per wave merge:** `python -m pytest tests/ -x`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_html_extractor.py` -- covers PIPE-01 through PIPE-07
- [ ] `tests/test_image_analyzer.py` -- covers IMAG-01 through IMAG-08
- [ ] Test fixture: sample geocaching.com HTML page (synthetic, not real) for parser tests
- [ ] Test fixture: synthetic test images (small PNG with known EXIF, known pixel values, known LSB data)

## Project Constraints (from CLAUDE.md)

### File Organization
- Source scripts go in `skills/geocaching-puzzle-solver/scripts/` (not root)
- Test files go in `tests/` directory
- Files must stay under 500 lines (html_extractor.py and image_analyzer.py each target ~400 lines)

### Dependencies
- Python scripts limited to stdlib + requests + Pillow only (per PROJECT.md constraints)
- All scripts accept input via CLI args and print clean JSON output
- Must follow Claude Code skill folder conventions

### CLI Pattern
- Scripts use argparse with subcommands (established in Phase 1-3)
- All output is JSON to stdout
- Input via `--file`, `--text`, or `--url` flags

### Testing
- TDD: tests first, implementation second, verification via pytest
- Always run tests after making code changes
- Always verify build succeeds before committing

### Security
- Never hardcode API keys or secrets
- Validate file paths to prevent directory traversal
- Sanitize user input at system boundaries

## Sources

### Primary (HIGH confidence)
- Pillow 12.1.1 documentation -- `getexif()`, `get_ifd()`, ExifTags, GPS extraction verified locally
- Pillow ExifTags module (verified on this machine) -- `IFD.GPSInfo = 0x8825`, `IFD.Exif = 0x8769`, full GPSTAGS mapping
- [Pillow GitHub Issue #5863](https://github.com/python-pillow/Pillow/issues/5863) -- `get_ifd()` pattern for GPS data access
- [Pillow 12.0.0 release notes](https://pillow.readthedocs.io/en/stable/releasenotes/12.0.0.html) -- `ImageMath.eval()` removed
- [Pillow 12.1.1 documentation](https://pillow.readthedocs.io/en/stable/) -- current stable reference
- Local environment verification: Python 3.14.3, Pillow 12.1.1, requests 2.33.1 all confirmed working

### Secondary (MEDIUM confidence)
- [CacheTour userscript](https://greasyfork.org/en/scripts/23571-cachetour/code) -- geocaching.com element IDs (verified against multiple userscripts)
- [Project-GC userscript](https://greasyfork.org/en/scripts/9713-geocaching-com-project-gc/code) -- additional element ID verification
- [Geocaching API documentation](https://api.groundspeak.com/documentation) -- field names for cache objects
- [GPS EXIF extraction pattern](https://www.blog.pythonlibrary.org/2021/01/13/getting-gps-exif-data-with-python/) -- `get_ifd()` workflow
- [JPEG EOF detection](https://yasoob.me/posts/understanding-and-writing-jpeg-decoder-in-python/) -- FFD9 marker scanning
- [Steganography LSB with Pillow](https://itnext.io/steganography-101-lsb-introduction-with-python-4c4803e08041) -- LSB extraction without NumPy

### Tertiary (LOW confidence)
- Geocaching.com page structure details beyond element IDs (D/T star parsing, attribute widget internals) -- based on multiple userscript patterns but not directly verified against a live page
- [Zero-width Unicode steganography](https://330k.github.io/misc_tools/unicode_steganography.html) -- ZWSP/ZWNJ binary encoding pattern

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- all dependencies verified installed and working locally
- Architecture: HIGH -- follows established Phase 1-3 patterns; Pillow APIs verified on this machine
- Geocaching HTML structure: MEDIUM -- element IDs verified via multiple userscripts but not against a live page
- Pitfalls: HIGH -- documented from official Pillow sources and verified behavior
- Image analysis patterns: HIGH -- all Pillow methods verified as existing and functional

**Research date:** 2026-04-01
**Valid until:** 2026-05-01 (stable -- Pillow 12.x and geocaching.com structure are slow-moving targets)
