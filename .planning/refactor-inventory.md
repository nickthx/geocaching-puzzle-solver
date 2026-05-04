# Skill Refactor Inventory

Inventory of every public CLI subcommand across the 6 scripts in
`skills/geocaching-puzzle-solver/scripts/`, with KEEP / CUT / MERGE
verdicts based on whether a current frontier LLM can handle the task
natively in-context.

Source LOC totals (incl. blank lines and module docstrings):
- `cipher_solver.py` — 1234
- `coordinate_extractor.py` — 860
- `puzzle_solver.py` — 762
- `number_converter.py` — 467
- `html_extractor.py` — 364
- `image_analyzer.py` — 346
- **Total scripts LOC: 4033**

LOC per subcommand below is the rough size of the implementation function(s)
plus its argparse block — not the whole file.

## Inventory

| Subcommand | LOC | Verdict | Reason |
|---|---|---|---|
| `cipher_solver.py caesar` | ~95 | CUT | ROT13 / Caesar shift is a one-liner an LLM does in-context; chi-squared ranking across 26 shifts is also trivial when text length matters. |
| `cipher_solver.py a1z26` | ~100 | CUT | A=1..Z=26 mapping is trivial in-context, including reversed and ASCII-offset variants. |
| `cipher_solver.py atbash` | ~17 | CUT | Self-inverse reverse-alphabet substitution; one `str.maketrans` line. |
| `cipher_solver.py vigenere` | ~65 | CUT | With a known/candidate key, Vigenere is straightforward modular arithmetic an LLM does correctly without tools. |
| `cipher_solver.py morse` | ~110 | CUT | Morse table is fixed and small; LLM has it memorized including dit/dah/binary/Unicode-dash normalization. |
| `cipher_solver.py frequency` | ~75 | KEEP | Chi-squared frequency analysis on ciphertexts >200 chars is an explicit KEEP rule; LLMs are unreliable at quantitative letter-count statistics. |
| `cipher_solver.py pigpen` | ~95 | CUT | v1 stub only handles `[A]..[Z]` bracketed notation — direct letter passthrough an LLM trivially does; image-based recognition is already documented as multimodal LLM work. |
| `cipher_solver.py bacon` | ~60 | CUT | 5-bit A/B group lookup is a 26-entry table; explicit CUT example. |
| `cipher_solver.py railfence` | ~110 | CUT | Zigzag transposition for rails 2..10 with chi-squared ranking is small and well within LLM in-context reasoning. |
| `cipher_solver.py playfair` | ~140 | CUT | With key already known, the 5x5 grid + digraph rules are deterministic and reliably done in-context (explicit CUT example). |
| `cipher_solver.py braille` | ~80 | CUT | v1 stub: 6-bit binary → A-Z table lookup, 26 entries. |
| `number_converter.py number` | ~75 | CUT | ASCII↔binary↔hex↔octal byte conversion is native LLM territory. |
| `number_converter.py base64` | ~25 | CUT | Standard Base64 encode/decode; explicit CUT example. |
| `number_converter.py roman` | ~40 | CUT | Roman numeral 1..3999 conversion; explicit CUT example. |
| `number_converter.py t9` | ~30 | CUT | Phone keypad multi-tap lookup, 8-key table. |
| `number_converter.py periodic` | ~80 | CUT | 118-element periodic table is general knowledge; atomic-number→letter mapping is trivial. |
| `number_converter.py gematria` | ~25 | CUT | A=1..Z=26 sum is a one-liner. |
| `number_converter.py semaphore` | ~50 | CUT | v1 stub: 26-entry angle-pair → letter lookup. |
| `number_converter.py nato` | ~50 | CUT | NATO/ICAO alphabet is general knowledge; bidirectional table lookup. |
| `coordinate_extractor.py parse` | ~290 | KEEP | DDM/DMS/DD regex with hemisphere/sign deduplication and span overlap is fiddly and error-prone; explicit KEEP example (DDM↔DD↔DMS conversion). |
| `coordinate_extractor.py substitute` | ~145 | KEEP | Safe AST evaluator (whitelisted ops, single-digit 0-9 constraint, mod() rewriting, nested parens) is a security boundary that should not move into an LLM. |
| `coordinate_extractor.py proximity` | ~50 | KEEP | Haversine distance against a 2-mile threshold is an explicit KEEP example; LLM floating-point trig is unreliable. |
| `coordinate_extractor.py checksum` | ~20 | KEEP | Digit-sum verification is an explicit KEEP example; deterministic verification belongs in code. |
| `image_analyzer.py exif` | ~55 | KEEP | Pillow `getexif()` + `get_ifd(IFD.GPSInfo)` reads binary metadata an LLM cannot access. |
| `image_analyzer.py pixels` | ~25 | KEEP | RGB sampling at exact coordinates needs binary file access via Pillow. |
| `image_analyzer.py channels` | ~25 | KEEP | R/G/B channel split via Pillow → saved files; LLM cannot generate output PNGs. |
| `image_analyzer.py enhance` | ~35 | KEEP | Brightness/contrast/autocontrast/equalize/invert via Pillow produces files for re-inspection. |
| `image_analyzer.py lsb` | ~55 | KEEP | LSB extraction over millions of pixels is a binary operation; explicit KEEP example. |
| `image_analyzer.py eof` | ~50 | KEEP | Scanning past JPEG `FFD9` / PNG `IEND` for appended payload is an explicit KEEP example. |
| `image_analyzer.py diff` | ~25 | KEEP | `ImageChops.difference` over two images is binary, not in-context. |
| `image_analyzer.py dimensions` | ~15 | MERGE | Reading `img.size` is a 1-line call; merge into `exif` output (or add to `pixels`) rather than its own subcommand. |
| `html_extractor.py extract` | ~330 | KEEP | Zero-width Unicode steganography decoding, white-on-white CSS detection, hidden-link detection, HTML comment capture — explicit KEEP example, and Firecrawl markdown loses these signals. |
| `puzzle_solver.py` (top-level) | ~760 | CUT | The 16-decoder orchestrator exists only because the per-cipher scripts exist; with 12 of those gone, recursive multi-layer orchestration via subprocess is exactly the "routing reasoning through subprocess" anti-pattern. Claude drives the surviving decoders directly. |

## Test impact

**Delete entirely:**
- `tests/test_number_converter.py` (293 lines) — every covered subcommand is CUT.
- `tests/test_puzzle_solver.py` (622 lines) — orchestrator is CUT.

**Trim heavily:**
- `tests/test_cipher_solver.py` (1020 lines) — keep only `TestFrequencyAnalysis` and the `calculate_chi_squared` tests; drop all 10 other cipher test classes. Estimate ~120 lines retained, ~900 lines removed.
- `tests/test_integration.py` (180 lines) — update `ALL_SCRIPTS` to drop `cipher_solver.py` (or keep, slimmed), `number_converter.py`, `puzzle_solver.py`; remove the substitution-cipher and orchestrator E2E flows; keep coordinate / image / html-extract flows. Estimate ~60 lines retained, ~120 lines removed.

**Trim lightly:**
- `tests/test_image_analyzer.py` (458 lines) — only the `dimensions` test class needs to migrate or be removed if `dimensions` is merged. ~20 lines affected.

**Keep as-is:**
- `tests/test_coordinate_extractor.py` (616 lines) — every subcommand survives.
- `tests/test_html_extractor.py` (489 lines) — `extract` survives.

Total test LOC removed estimate: ~293 + 622 + 900 + 120 + 20 ≈ **~1955 lines**.

## Surviving surface area

After the refactor, the script layer is:

- `coordinate_extractor.py parse` — extract DDM/DMS/DD coordinate pairs from arbitrary text and emit all four formats.
- `coordinate_extractor.py substitute` — replace single-letter variables and safely evaluate single-digit arithmetic expressions in a coordinate template.
- `coordinate_extractor.py proximity` — Haversine distance check against a 2-mile / 3.2 km threshold.
- `coordinate_extractor.py checksum` — digit-sum verification of a coordinate string against an expected value.
- `cipher_solver.py frequency` — chi-squared monoalphabetic substitution frequency analysis (only retained cipher subcommand; rename file or leave as `cipher_solver.py` with a single subcommand).
- `image_analyzer.py exif` — EXIF metadata + GPS IFD extraction (with image dimensions folded in from `dimensions`).
- `image_analyzer.py pixels` — RGB sampling at named coordinates.
- `image_analyzer.py channels` — split RGB into per-channel PNGs.
- `image_analyzer.py enhance` — produce brightness / contrast / autocontrast / equalize / invert variants.
- `image_analyzer.py lsb` — LSB steganography extraction (PNG / BMP / TIFF).
- `image_analyzer.py eof` — detect data appended past JPEG `FFD9` / PNG `IEND`.
- `image_analyzer.py diff` — `ImageChops.difference` between two images.
- `html_extractor.py extract` — geocaching.com page parser with hidden-content detection (HTML comments, white-on-white text, zero-width Unicode steganography, hidden links).

Eliminated entirely: `number_converter.py`, `puzzle_solver.py`. `cipher_solver.py` shrinks to a single-subcommand frequency-analysis utility (or merges into a new `text_analysis.py`).

## LOC delta estimate

Approx. **~2,380 lines of Python removed** from the script layer (≈ 59% of the current 4,033 LOC), plus **~1,955 lines of tests removed**. Net: **~4,335 lines deleted**, leaving ~1,650 LOC of scripts and ~1,180 LOC of tests.
