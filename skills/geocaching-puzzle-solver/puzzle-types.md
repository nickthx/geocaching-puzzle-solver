# Puzzle Types Reference

All 16 supported decoder types for geocaching puzzle solving, grouped by cipher and encoding categories.

## Ciphers (cipher_solver.py)

### Caesar / ROT-N
- **Subcommand:** `cipher_solver.py caesar`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** "rotation", "shift", "ROT13", "ROT-13", numbers offset by consistent amount, text that looks like garbled English with preserved spacing and punctuation
- **Solving approach:** Try all 26 shifts and rank by English frequency chi-squared. ROT13 is the most common variant in geocaching. Variants include ROT5 (digits), ROT18 (letters+digits), ROT47 (printable ASCII).
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py caesar --text "URYYB" --shift 13`
- **Common gotchas:** Chi-squared requires 50+ characters for reliable ranking; short texts get insufficient_sample warning. Omit --shift to try all 26 shifts automatically.

### A1Z26 (Letter-Number)
- **Subcommand:** `cipher_solver.py a1z26`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** Number sequences 1-26 separated by dashes, spaces, or commas; "a=1", "letter number", "letter-number" references; number groups with values in the 1-26 range
- **Solving approach:** Map numbers to letters (A=1, B=2, ..., Z=26). Use --variant auto to also try reversed (A=26) and ASCII offset detection.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py a1z26 --text "8 5 12 12 15" --variant auto`
- **Common gotchas:** Auto variant returns a list of hypothesis dicts (not a string) to support multi-variant evaluation. Numbers above 26 may indicate ASCII values instead.

### Atbash
- **Subcommand:** `cipher_solver.py atbash`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** "reverse alphabet", "atbash", letter substitution with Z=A pattern, mirror alphabet references
- **Solving approach:** Reverse-alphabet substitution (A=Z, B=Y, C=X, etc.). Self-inverse: encoding and decoding are the same operation.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py atbash --text "SVOOL"`
- **Common gotchas:** None specific. Atbash always produces output, so validate results against coordinate patterns.

### Vigenere
- **Subcommand:** `cipher_solver.py vigenere`
- **Key required:** Yes
- **Visual identification:** No
- **Identification signals:** "vigenere", "polyalphabetic", repeating key pattern in frequency analysis, hint mentions a keyword
- **Solving approach:** Requires a keyword for decryption. Extract candidate keys from cache title, owner, GC code. Use --try-keys to test multiple candidates ranked by chi-squared.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py vigenere --text "CIPHERTEXT" --key "SECRET"` or `--try-keys "key1,key2,key3"`
- **Common gotchas:** Key advances only on alphabetic characters; non-alpha chars pass through unchanged. Without a key, the decoder cannot operate.

### Morse Code
- **Subcommand:** `cipher_solver.py morse`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** Dots and dashes (.- patterns), "dit/dah", binary 0/1 patterns, slash or pipe word separators
- **Solving approach:** Automatic separator detection. Normalizes dit/dah, binary 0/1, Unicode dashes, and underscores to standard dot/dash format before decoding.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py morse --text ".... . .-.. .-.. ---"`
- **Common gotchas:** If >10% of decoded characters are unrecognized, returns a warning about ambiguous separators. Use / or | between words.

### Frequency Analysis
- **Subcommand:** `cipher_solver.py frequency`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** Monoalphabetic substitution, consistent letter-for-letter replacement, text with English-like word patterns but wrong letters
- **Solving approach:** Maps ciphertext letters to English frequency order using Counter.most_common(). Produces a substitution mapping and scores the result.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py frequency --text "CIPHERTEXT_SAMPLE"`
- **Common gotchas:** Needs 50+ alpha characters for reliable results. Short texts produce insufficient_sample warning. Chi-squared < 30 indicates high confidence.

### Pigpen / Masonic
- **Subcommand:** `cipher_solver.py pigpen`
- **Key required:** No
- **Visual identification:** Yes
- **Identification signals:** Grid-like symbols with dots, Masonic/Freemason references, geometric shapes (lines forming corners with optional dots)
- **Solving approach:** Claude identifies this visually via multimodal image analysis -- describe the symbols seen in the image to match this cipher type. v1 supports bracketed notation [A]-[Z] for text input. Image-based Pigpen recognition requires describing each symbol's shape.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py pigpen "[A][H][I]"`
- **Common gotchas:** v1 stub only supports bracketed notation [A]-[Z] and direct letter input. For image-based puzzles, visually identify each symbol and transcribe to bracketed notation before running the decoder.

### Bacon Cipher
- **Subcommand:** `cipher_solver.py bacon`
- **Key required:** No
- **Visual identification:** Partial (two-typeface text)
- **Identification signals:** Two-typeface text (bold/italic alternating), A/B binary groups of 5, "bacon", "baconian" references
- **Solving approach:** Decode 5-character A/B groups via lookup table. Supports custom A/B pattern mapping for steganographic variants (e.g., bold=A, italic=B).
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py bacon "AAAABAABABAAABB" --pattern AB`
- **Common gotchas:** Input must be normalized to two-character pattern. Use --pattern to map custom symbols (e.g., "HL" for H=A, L=B). Characters not matching the pattern are silently skipped.

### Rail Fence
- **Subcommand:** `cipher_solver.py railfence`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** "zigzag", "rail fence", "railfence", transposed/scrambled text that does not match substitution patterns
- **Solving approach:** Auto-detect: tries rails 2 through 10 and ranks by chi-squared. Specify --rails N if the rail count is known.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py railfence "WECRLTEERDSOEEFEAOCAIVDEN" --rails 3`
- **Common gotchas:** Returns top 5 candidates when auto-detecting. Punctuation and spaces are part of the zigzag pattern. Max rails capped at text length.

### Playfair
- **Subcommand:** `cipher_solver.py playfair`
- **Key required:** Yes
- **Visual identification:** No
- **Identification signals:** "playfair", "play fair", digraph patterns (letter pairs), no J in ciphertext (I/J share a cell), even-length ciphertext
- **Solving approach:** Requires a keyword to build the 5x5 grid. I and J share a cell. Use --try-keys to test multiple candidate keywords ranked by chi-squared.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py playfair "BMNDZBXDKYBEJVDMUIXMMNUVIF" --key "PLAYFAIR"` or `--try-keys key1 key2 key3`
- **Common gotchas:** Ciphertext must have even length (padded with X if odd). Only uppercase letters are processed. Without a key, the decoder returns an error.

### Braille
- **Subcommand:** `cipher_solver.py braille`
- **Key required:** No
- **Visual identification:** Yes
- **Identification signals:** Raised dot patterns in 2x3 grids, "braille" references, patterns of 6 binary digits
- **Solving approach:** Claude identifies this visually via multimodal image analysis -- describe the dot patterns seen in the image to match this cipher type. v1 supports Grade 1 Braille A-Z from binary 6-dot patterns (groups of 6 bits).
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/cipher_solver.py braille "100000110000"`
- **Common gotchas:** v1 stub supports Grade 1 Braille A-Z only; numbers, punctuation, and Grade 2 contractions are not yet implemented. For image puzzles, transcribe each 2x3 dot grid to a 6-bit binary string (dot1=MSB through dot6=LSB).

## Encodings (number_converter.py)

### Base64
- **Subcommand:** `number_converter.py base64`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** Alphanumeric characters plus /+ ending with = or ==, "base64", "base 64" references
- **Solving approach:** Standard Base64 decode. Supports both encode and decode directions.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/number_converter.py base64 --decode "SGVsbG8="`
- **Common gotchas:** Padding = characters may be missing. Invalid Base64 input raises an error. Check if decoded output contains further encoded layers (common in multi-layer puzzles).

### Binary / Hex / Octal
- **Subcommand:** `number_converter.py number`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** Binary: strings of 0s and 1s in groups of 8. Hex: characters 0-9 A-F in pairs. Octal: three-digit number groups in range 000-177.
- **Solving approach:** Convert between ASCII, binary, hex, and octal using the `number` subcommand with from_format and to_format positional args.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/number_converter.py number hex ascii --decode "48454C4C4F"`
- **Common gotchas:** Binary input must be a multiple of 8 bits. Hex input must have even character count. Use --decode for the input value.

### Roman Numerals
- **Subcommand:** `number_converter.py roman`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** I, V, X, L, C, D, M letter combinations following Roman numeral rules, "roman numeral" references
- **Solving approach:** Bidirectional conversion between integers (1-3999) and Roman numeral strings. Decoded numbers 1-26 often map to letters A-Z.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/number_converter.py roman --decode "MCMXCIV"`
- **Common gotchas:** Valid range is 1-3999. Invalid Roman numeral strings raise an error. Look for individual Roman numerals as coordinate digits or letter mappings.

### T9 / Phone Keypad
- **Subcommand:** `number_converter.py t9`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** Digit sequences 2-9 with repeated digits (e.g., "44 33 555 555 6"), phone keypad references, multi-tap encoding
- **Solving approach:** Multi-tap decoding where digit repetition selects the letter position on the key (2=ABC, 3=DEF, etc.).
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/number_converter.py t9 "44 33 555 555 6"`
- **Common gotchas:** Groups must be space-separated. Only digits 2-9 are valid keys. The repeat count wraps around the key's letter set (e.g., 7777 = S on PQRS).

### Periodic Table
- **Subcommand:** `number_converter.py periodic`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** Element symbols (Fe, Au, Cu) or atomic numbers, chemistry references, periodic table imagery
- **Solving approach:** Maps element symbols to atomic numbers or atomic numbers to letters (1=A, 2=B, ..., 26=Z). Supports both symbol and number input modes.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/number_converter.py periodic "8 5 12 12 15"`
- **Common gotchas:** Only atomic numbers 1-26 map to letters A-Z. Numbers above 26 are shown as bracketed values (e.g., [27]). Element symbols are case-insensitive.

### Gematria / Word Value
- **Subcommand:** `number_converter.py gematria`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** "word value", "letter sum", "A=1 Z=26", "gematria" references, puzzles asking for the numeric value of words
- **Solving approach:** Compute A=1, B=2, ..., Z=26 sum for the input text. Returns the total value, per-letter breakdown, and original text.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/number_converter.py gematria "CACHE"`
- **Common gotchas:** Non-alphabetic characters are ignored. Case-insensitive. The resulting number is often used as a coordinate digit or part of a formula.

### Semaphore
- **Subcommand:** `number_converter.py semaphore`
- **Key required:** No
- **Visual identification:** Yes
- **Identification signals:** Flag position diagrams, compass direction pairs, semaphore flag images
- **Solving approach:** Claude identifies this visually via multimodal image analysis -- describe the flag positions as angle pairs to match this cipher type. v1 uses angle-pair notation lookup (e.g., "45,90;0,90" for AB).
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/number_converter.py semaphore "45,90;0,90;315,90"`
- **Common gotchas:** v1 requires semicolon-separated angle-pair input format. Without comma in input, returns a warning. For image puzzles, estimate flag angles from the visual and convert to angle pairs.

### NATO Phonetic Alphabet
- **Subcommand:** `number_converter.py nato`
- **Key required:** No
- **Visual identification:** No
- **Identification signals:** "Alpha Bravo Charlie" style words, NATO phonetic alphabet references, "phonetic alphabet"
- **Solving approach:** Bidirectional conversion between text and NATO words. Decode: NATO words to letters. Encode: letters to NATO words.
- **Example invocation:** `python skills/geocaching-puzzle-solver/scripts/number_converter.py nato --decode "SIERRA OSCAR SIERRA"`
- **Common gotchas:** Uses official ICAO/NATO spelling (ALFA not ALPHA, JULIETT not JULIET). Unknown words decode to "?". Spaces between words separate letters; "/" separates word boundaries.
