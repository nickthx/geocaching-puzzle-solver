# Puzzle Types Recognition Cheat-Sheet

Identification signals only. Decode in-context unless a section says otherwise.

### Caesar / ROT-N
- **Signals:** "rotation", "shift", "ROT13" in title or hint; garbled English with intact spacing.
- **Geocaching tells:** ROT13 dominates; the encrypted hint block is always ROT13 and often names the cipher.
### A1Z26
- **Signals:** Number sequences in 1-26 range separated by dashes, spaces, or commas.
- **Geocaching tells:** "A=1" or "letter number" hints; mixes well with periodic table puzzles.
### Atbash
- **Signals:** "reverse alphabet", "mirror", "atbash"; substitution where Z↔A, Y↔B.
- **Geocaching tells:** Self-inverse — same operation encodes and decodes.
### Vigenere
- **Signals:** "vigenere", "polyalphabetic", "keyword"; substitution that resists single-shift Caesar.
- **Geocaching tells:** Owner name and cache title are the two most common keys; GC code third.
### Morse
- **Signals:** Dots and dashes (`.- -...`), "dit/dah", `/` or `|` between groups.
- **Geocaching tells:** Often disguised as binary 0/1 or unicode dashes; word separator is `/`.
### Frequency
- **Signals:** Long unknown-substitution ciphertext, English-like word lengths, no obvious key.
- **Geocaching tells:** Rare on its own; usually the fallback when no cipher type is named.
- **Note:** Script-backed (`frequency_analyzer.py frequency`) for >200-char samples.
### Pigpen / Masonic
- **Signals:** Grid/L-shaped symbols with optional dots; Freemason or Masonic references.
- **Geocaching tells:** Almost always image-only — recognize symbols visually.
### Bacon
- **Signals:** Two-typeface text (bold/italic alternating); A/B groups of 5; "baconian".
- **Geocaching tells:** Steganographic — the carrier text is irrelevant, only the styling matters.
### Rail Fence
- **Signals:** "zigzag", "rail fence"; transposed text where letter frequencies look English but order is wrong.
- **Geocaching tells:** Rails count (2-5) is sometimes hinted by container size or D/T rating.
### Playfair
- **Signals:** "playfair", digraph patterns, no J in ciphertext, even-length output.
- **Geocaching tells:** Needs a keyword — try cache title, owner, GC code; I and J share a cell.
### Braille
- **Signals:** 2x3 raised-dot grids; references to Louis Braille or accessibility.
- **Geocaching tells:** Usually image-only — Grade 1 (A-Z) covers ~all geocaching uses.
### Base64
- **Signals:** Mixed-case alphanumerics plus `+/`, ending with `=` or `==`.
- **Geocaching tells:** Often wraps another layer — decode then re-examine.
### Binary
- **Signals:** Long runs of 0s and 1s, usually space-separated in groups of 8.
- **Geocaching tells:** Watch for binary that decodes to ASCII digits which then decode to letters.
### Hex
- **Signals:** Pairs of `[0-9A-F]`; pairs in 32-7E ASCII range decode to printable text.
- **Geocaching tells:** Sometimes presented as RGB color codes — interpret each `#RRGGBB` as three byte values.
### Octal
- **Signals:** Three-digit groups in range 000-177; "octal" reference.
- **Geocaching tells:** Rare; usually accompanies other base conversions.
### Roman Numerals
- **Signals:** I, V, X, L, C, D, M letter combinations following Roman ordering.
- **Geocaching tells:** Often a coordinate digit source — convert each numeral to a number.
### T9 / Phone Keypad
- **Signals:** Repeated digit groups (e.g., `44 33 555 555 6`), digits 2-9 only.
- **Geocaching tells:** Spaces separate keypresses; multi-tap selects letter position.
### Periodic Table
- **Signals:** Element symbols (Fe, Au, Cu) or atomic numbers; chemistry references.
- **Geocaching tells:** Atomic numbers 1-26 frequently re-mapped to A-Z via A1Z26.
### Gematria / Word Value
- **Signals:** "word value", "letter sum", "A=1 Z=26".
- **Geocaching tells:** Result is almost always plugged into a coordinate digit slot.
### Semaphore
- **Signals:** Stick-figure flag positions; compass-direction angle pairs.
- **Geocaching tells:** Almost always image-only — describe arm angles per figure.
### NATO Phonetic
- **Signals:** "Alpha Bravo Charlie" style word lists; ICAO spelling (ALFA, JULIETT).
- **Geocaching tells:** Each word is one letter; use the first letter.
