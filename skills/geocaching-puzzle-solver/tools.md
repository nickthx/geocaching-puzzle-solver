# Tools Reference

CLI reference for the four Python scripts in the geocaching puzzle solver toolkit. All scripts emit JSON to stdout and accept input via CLI arguments.

## coordinate_extractor.py

Parse, convert, and validate geocaching coordinates. The foundational output module — every other workflow ultimately produces text that this tool turns into a coordinate, validates against posted, or substitutes into a formula template.

| Subcommand | Purpose | Key Args |
|------------|---------|----------|
| `parse` | Extract DD/DDM/DMS coordinates from arbitrary text | `--text` (required), `--posted` (optional) |
| `substitute` | Replace formula variables in a coordinate template | `--template` (required), `--values` (JSON dict, required) |
| `proximity` | Validate candidate coords are within 2-mile threshold | `--candidate` (required), `--posted` (required) |
| `checksum` | Verify digit-sum of a coordinate string | `--coordinate` (required), `--expected` (integer, required) |

```bash
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py parse --text "N 40 26.767 W 079 58.933"
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py substitute --template "N 40 0A.BCD W 074 0E.FGH" --values '{"A":3,"B":5,"C":1,"D":2,"E":7,"F":4,"G":8,"H":9}'
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py proximity --candidate "N 40 30.123 W 074 30.456" --posted "N 40 30.000 W 074 30.000"
python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py checksum --coordinate "N 40 26.767 W 079 58.933" --expected 76
```

## frequency_analyzer.py

Chi-squared frequency analysis for monoalphabetic substitution ciphers. Use when the ciphertext is long (>200 alpha chars) and the cipher type is unknown — the LLM cannot reliably do this by eye.

| Subcommand | Purpose | Key Args |
|------------|---------|----------|
| `frequency` | Map ciphertext frequencies to English; score by chi-squared | `--text` (required) |

```bash
python skills/geocaching-puzzle-solver/scripts/frequency_analyzer.py frequency --text "LONG SAMPLE OF SUBSTITUTION CIPHERTEXT..."
```

## html_extractor.py

Detect content the rendered geocaching.com page hides from the viewer: HTML comments, white-on-white text, zero-width characters, and disguised links. Run on a saved HTML file when you suspect the puzzle hides content the user cannot see.

| Subcommand | Purpose | Key Args |
|------------|---------|----------|
| `hidden` | Scan HTML for hidden content (comments, white text, zero-width, hidden links) | `--file` (saved HTML path) or `--text` (inline HTML) |

```bash
python skills/geocaching-puzzle-solver/scripts/html_extractor.py hidden --file saved_cache.html
python skills/geocaching-puzzle-solver/scripts/html_extractor.py hidden --text "<html>...</html>"
```

## image_analyzer.py

Binary image analysis. Requires Pillow. Covers the things multimodal vision cannot see: EXIF/GPS bytes, individual color channels, LSB steganography, data appended past the image EOF marker, and pixel-level diffs between two image versions.

| Subcommand | Purpose | Key Args |
|------------|---------|----------|
| `exif` | Extract EXIF metadata, GPS, and image dimensions | `--file` (required) |
| `pixels` | Sample RGB values at specific pixel locations | `--file` (required), `--coords` (e.g. `"0,0 10,10"`) |
| `channels` | Save R/G/B channels as separate images | `--file` (required), `--output-dir` (optional) |
| `enhance` | Apply brightness/contrast/equalize/invert to surface hidden content | `--file` (required), `--brightness`, `--contrast`, `--output-dir` |
| `lsb` | LSB steganography extraction (PNG/BMP only — JPEG destroys LSB) | `--file` (required), `--bytes` (default 1000) |
| `eof` | Detect data appended after the image EOF marker | `--file` (required) |
| `diff` | Pixel-level diff of two images | `--file1` (required), `--file2` (required), `--output` (optional) |

```bash
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py exif --file image.jpg
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py pixels --file image.png --coords "0,0 10,10 100,50"
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py channels --file image.png
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py enhance --file image.png --brightness 5.0 --contrast 5.0
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py lsb --file image.png --bytes 500
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py eof --file image.jpg
python skills/geocaching-puzzle-solver/scripts/image_analyzer.py diff --file1 original.png --file2 modified.png
```
