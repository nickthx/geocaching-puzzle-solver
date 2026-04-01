# Technology Stack

**Analysis Date:** 2026-04-01

## Languages

**Primary:**
- Python 3.14.3 - Core implementation language for all solver scripts

**Secondary:**
- None - Project is Python-only

## Runtime

**Environment:**
- Python 3.14.3 (CPython) - Installed on Windows 10/11 system
- shebang: `#!/usr/bin/env python3`

**Package Manager:**
- pip - Standard Python package manager
- Lockfile: Missing - No requirements.txt or Pipfile.lock detected

## Frameworks

**Core:**
- None - Scripts use Python stdlib only

**Testing:**
- pytest - Test files in `tests/test_cipher_solver.py`, `tests/test_coordinate_extractor.py`, `tests/test_number_converter.py`

**Build/Dev:**
- None detected - No setup.py, pyproject.toml, or build tooling

## Key Dependencies

**Critical:**
- Pillow - Required for image analysis (EXIF extraction, pixel manipulation, steganography detection)
  - Not yet installed in project
  - Listed in STACK.md research as required dependency
  - Version 12.1.1 recommended
- requests - Required for HTTP fetching of geocaching.com pages and images
  - Not yet installed in project
  - Listed in STACK.md research as required dependency
  - Version 2.33.0 recommended

**Infrastructure:**
- None - All scripts are CLI tools, no server/framework infrastructure

## Configuration

**Environment:**
- No .env files detected (correctly avoided per security guidelines)
- Configuration handled via CLI arguments passed to each script
- No environment variables required

**Build:**
- No build configuration files present
- Scripts run directly via `python script.py` invocation

## Platform Requirements

**Development:**
- Python 3.13.12+ or Python 3.14.3+ (3.14.3 currently installed)
- Windows platform (project on Windows, but scripts are cross-platform compatible)
- pip for installing Pillow and requests (not yet installed)

**Production:**
- Same as development - scripts are invoked directly by Claude Code
- No deployment infrastructure needed
- Output is JSON to stdout for consumption by skill orchestration layer

## Python Standard Library Modules

**All scripts use stdlib only (no pip install needed):**

### Core Script Dependencies

**`cipher_solver.py` (1446 lines):**
- `argparse` - CLI argument parsing
- `json` - Output formatting
- `re` - Pattern matching in ciphertext
- `string` - Alphabet constants
- `sys` - stderr and exit codes
- `collections.Counter` - Frequency analysis

**`coordinate_extractor.py` (1023 lines):**
- `argparse` - CLI argument parsing
- `ast` - Safe formula evaluation (prevents arbitrary code execution)
- `json` - Output formatting
- `math` - Haversine distance calculation
- `operator` - Safe arithmetic operations in AST evaluation
- `re` - Coordinate regex patterns (DD, DDM, DMS, decimal)
- `sys` - stderr and exit codes
- `dataclasses` - Coordinate data model
- `decimal` - High-precision coordinate arithmetic (avoid float drift)

**`number_converter.py` (566 lines):**
- `argparse` - CLI argument parsing
- `base64` - Base64 encoding/decoding
- `binascii` - Hex encoding/decoding
- `json` - Output formatting
- `re` - Pattern matching
- `string` - Alphabet constants
- `sys` - stderr and exit codes

### Planned Dependencies (Phase 4)

**html_extractor.py (not yet implemented):**
- `html.parser.HTMLParser` - Parse geocaching.com page HTML
- `html.unescape()` - Decode HTML entities
- `urllib.parse` - Resolve relative image URLs
- `unicodedata` - Detect zero-width characters for hidden content

**image_analyzer.py (not yet implemented):**
- Pillow (PIL) - Image operations (EXIF, pixel access, channel splitting)
- `struct` - Binary data unpacking for EOF-appended data detection
- `io.BytesIO` - In-memory image processing

## Installation Instructions

**Setup (not yet run):**
```bash
pip install Pillow==12.1.1 requests==2.33.0
```

**Verify:**
```bash
python --version  # Should be 3.13.12+ or 3.14.3+
python -c "import PIL; print(PIL.__version__)"  # Should output 12.1.1
python -c "import requests; print(requests.__version__)"  # Should output 2.33.0
```

## Script Architecture

**CLI Tool Pattern:**
All scripts follow the same structure:
1. Shebang: `#!/usr/bin/env python3`
2. Docstring with usage examples
3. Function definitions for core logic
4. `_build_parser()` returning argparse.ArgumentParser with subcommands
5. `main(argv=None)` entry point
6. `if __name__ == "__main__": main()`
7. Output: JSON printed to stdout via `json.dumps()`

**Invocation:**
```bash
python cipher_solver.py caesar --text "URYYB"
python coordinate_extractor.py parse --text "N 40 26.767 W 079 58.933"
python number_converter.py base64 --encode "Hello"
```

## Version Compatibility Notes

**Python 3.14.3 (current):**
- PEP 594 "dead batteries" removals confirmed (imghdr, audioop, cgi) - none impact this project
- `Image.open(f).format` used instead of removed `imghdr` module
- All scripts tested on Python 3.14.3

**Python 3.13.12+ (also supported):**
- Stable bugfix phase until October 2029
- Recommended minimum version for this project

**Pillow 12.1.1 API changes:**
- `getexif().get_ifd(0x8825)` for GPS data (not direct `exif[0x8825]` access)
- `ImageMath.lambda_eval()` for pixel math (not removed `ImageMath.eval()`)
- `get_flattened_data()` for pixel data (not deprecated `getdata()`)

---

*Stack analysis: 2026-04-01*
