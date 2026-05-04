---
name: "Geocaching Puzzle Solver"
description: "Solve geocaching mystery/puzzle caches by recognizing common ciphers and encodings in-context using LLM knowledge, with scripts reserved for image binary analysis, hidden-HTML detection, and coordinate parsing/math. Use when given a geocaching.com URL, pasted puzzle content, or a saved cache HTML file."
---

# Geocaching Puzzle Solver

## Approach

For common ciphers and encodings — Caesar/ROT13, Atbash, A1Z26, Vigenere, Morse, Bacon, Rail Fence, Playfair, base64, hex, binary, octal, Roman numerals, T9, periodic table, gematria, NATO, semaphore — decode in-context using your own knowledge. Do not shell out for these. Scripts are reserved for tasks the LLM genuinely cannot do well: reading binary image data (EXIF, channels, LSB, appended-EOF data, image diffs), scanning HTML for hidden content the rendered page hides from you, parsing/substituting/checking coordinate strings, and chi-squared frequency analysis on long unknown-substitution ciphertext. For page acquisition, use `web_fetch` on public cache pages; for Premium-only caches, ask the user to paste the page source. Read posted coordinates and look at every puzzle image multimodally before deciding what to do — those are the most informative inputs.

## When to call a script

- **coordinate_extractor.py** — coordinate parse / substitute / proximity / checksum.
  Example: `python skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py proximity --candidate "N 40 09.123 W 083 04.456" --posted "N 40 09.000 W 083 04.200"`
- **image_analyzer.py** — exif / pixels / channels / enhance / lsb / eof / diff.
  Example: `python skills/geocaching-puzzle-solver/scripts/image_analyzer.py exif --file puzzle.jpg`
- **html_extractor.py** — hidden content detection (zero-width chars, HTML comments, white-on-white text, hidden links).
  Example: `python skills/geocaching-puzzle-solver/scripts/html_extractor.py hidden --file saved_cache.html`
- **frequency_analyzer.py** — chi-squared monoalphabetic frequency analysis on long ciphertexts (>200 chars).
  Example: `python skills/geocaching-puzzle-solver/scripts/frequency_analyzer.py frequency --text "LONG_CIPHERTEXT_HERE"`

## Recognition signals

- "rotation" or "shift" in title → Caesar/ROT13
- Owner name is a likely Vigenere key
- EXIF often hides coordinates in puzzle images
- Two-typeface text (bold/italic A/B groups of 5) → Bacon
- Symbols on a grid with dots → Pigpen
- Element symbols Fe/Au/Cu → periodic table
- Dots and dashes → Morse
- Numbers 1-26 → A1Z26
- "Alpha Bravo Charlie" words → NATO phonetic
- Even-length text with no J → Playfair (need keyword)
- ROT13'd hint often names the cipher
- Hidden HTML comments or zero-width chars → run html_extractor

## Output

Report final coordinates in DDM with a proximity check vs posted; do not generate the multi-format SOLVE REPORT unless the user asks for it.
