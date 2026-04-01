#!/usr/bin/env python3
"""html_extractor.py -- Extract puzzle content from geocaching.com pages.

Parses geocaching.com HTML to extract metadata, descriptions, hints (ROT13),
image URLs, cipher clues, and hidden content (comments, white text, zero-width
chars, disguised links). Usage: python html_extractor.py extract --file page.html
"""

from __future__ import annotations

import argparse
import codecs
import json
import os
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin

ELEMENT_MAP: dict[str, str] = {
    "ctl00_ContentBody_CacheName": "cache_name",
    "ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoCode": "gc_code",
    "ctl00_ContentBody_uxLegendScale": "difficulty",
    "ctl00_ContentBody_Localize12": "terrain",
    "ctl00_ContentBody_mcd1": "placed_by",
    "ctl00_ContentBody_mcd2": "cache_info",
    "ctl00_ContentBody_ShortDescription": "short_description",
    "ctl00_ContentBody_LongDescription": "long_description",
    "ctl00_ContentBody_uxEncryptedHint": "encrypted_hint",
    "ctl00_ContentBody_detailWidget": "attributes",
    "ctl00_ContentBody_size": "container_size",
    "ctl00_ContentBody_Location": "location",
    "ctl00_ContentBody_CoordInfoLinkControl1_uxCoordInfoLinkControl": "coordinates",
}

CIPHER_KEYWORDS: dict[str, list[str]] = {
    "caesar": ["caesar", "rot13", "rot-13", "rotation", "shift cipher"],
    "vigenere": ["vigenere", "vigenere", "polyalphabetic"],
    "morse": ["morse", "dit", "dah", ".-", "dots and dashes"],
    "atbash": ["atbash", "reverse alphabet"],
    "a1z26": ["a1z26", "a=1", "letter number", "letter-number"],
    "base64": ["base64", "base 64"],
    "binary": ["binary", "01001", "ones and zeros"],
    "hex": ["hexadecimal", "0x"],
    "playfair": ["playfair", "play fair"],
    "bacon": ["bacon", "baconian"],
    "braille": ["braille"],
    "semaphore": ["semaphore", "flag"],
    "pigpen": ["pigpen", "pig pen", "masonic", "freemason"],
    "rail_fence": ["rail fence", "railfence", "zigzag"],
    "roman": ["roman numeral"],
    "nato": ["nato", "phonetic alphabet"],
}

ANAGRAM_INDICATORS: list[str] = [
    "scrambled",
    "mixed up",
    "rearranged",
    "anagram",
    "jumbled",
    "shuffled",
]

# Image URL patterns that are tracking pixels or site infrastructure
_TRACKING_PATTERNS: list[str] = [
    "img.geocaching.com/stats/",
    "geocaching.com/stats/",
    "/stats/img",
]

# Zero-width Unicode characters used in steganography (PIPE-03)
ZERO_WIDTH_CHARS: dict[str, str] = {
    "\u200b": "ZWSP (Zero Width Space)",
    "\u200c": "ZWNJ (Zero Width Non-Joiner)",
    "\u200d": "ZWJ (Zero Width Joiner)",
    "\u200e": "LRM (Left-to-Right Mark)",
    "\u200f": "RLM (Right-to-Left Mark)",
    "\u202c": "PDF (Pop Directional Formatting)",
    "\ufeff": "BOM (Byte Order Mark)",
    "\u2060": "WJ (Word Joiner)",
}

# CSS patterns that indicate hidden content (PIPE-03, PIPE-07)
HIDDEN_STYLE_PATTERNS: list[str] = [
    "display:none",
    "visibility:hidden",
    "font-size:0",
    "color:#ffffff",
    "color:white",
    "opacity:0",
]

# White text CSS patterns (subset of HIDDEN_STYLE_PATTERNS)
_WHITE_TEXT_PATTERNS: list[str] = [
    "color:white",
    "color:#ffffff",
    "color:#fff",
]

_BOILERPLATE_COMMENT_PREFIXES: tuple[str, ...] = ("/", "[if", "end ", "#")


class GeocachePageParser(HTMLParser):
    """Parse geocaching.com cache detail page HTML."""

    _VOID_ELEMENTS = frozenset({
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    })

    def __init__(self, base_url: str = "") -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.result: dict[str, str | None] = {}
        self.images: list[str] = []
        self.hidden_content: list[dict] = []
        self._current_field: str | None = None
        self._capture_depth: int = 0
        self._captured_text: list[str] = []
        self._fields_found: list[str] = []
        self._in_description: bool = False
        self._hidden_text_capturing: bool = False
        self._hidden_text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_dict = dict(attrs)
        elem_id = attr_dict.get("id", "")

        # Check if this element is one we want to capture
        if elem_id in ELEMENT_MAP:
            self._current_field = ELEMENT_MAP[elem_id]
            self._capture_depth = 1
            self._captured_text = []
            # Track if we're inside a description element for image collection
            if self._current_field in ("short_description", "long_description"):
                self._in_description = True
        elif self._capture_depth > 0 and tag not in self._VOID_ELEMENTS:
            # Nested non-void tag within a captured element -- increase depth
            self._capture_depth += 1

        # Collect image URLs from within description elements or any captured region
        if tag == "img":
            src = attr_dict.get("src", "") or attr_dict.get("data-src", "")
            if src:
                resolved = urljoin(self.base_url, src) if self.base_url else src
                self.images.append(resolved)

            # Also capture alt text if we're in a captured region
            # (useful for D/T star images)
            alt = attr_dict.get("alt", "")
            if alt and self._capture_depth > 0:
                self._captured_text.append(alt)

        # Detect hidden links (PIPE-07)
        style = attr_dict.get("style", "") or ""
        if tag == "a":
            href = attr_dict.get("href", "") or ""
            if href and self._is_hidden_style(style):
                self.hidden_content.append({
                    "type": "hidden_link",
                    "href": href,
                    "style": style,
                })

        # Detect white text start (PIPE-03)
        if style and self._is_white_text_style(style):
            self._hidden_text_capturing = True
            self._hidden_text_parts = []

    def handle_data(self, data: str) -> None:
        if self._capture_depth > 0:
            self._captured_text.append(data)
        if self._hidden_text_capturing:
            self._hidden_text_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        # Finalize white text capture on any end tag
        if self._hidden_text_capturing:
            text = "".join(self._hidden_text_parts).strip()
            if text:
                self.hidden_content.append({
                    "type": "white_text",
                    "content": text,
                })
            self._hidden_text_capturing = False
            self._hidden_text_parts = []

        if self._capture_depth > 0:
            self._capture_depth -= 1
            if self._capture_depth == 0 and self._current_field is not None:
                text = "".join(self._captured_text).strip()
                if text:
                    self.result[self._current_field] = text
                    self._fields_found.append(self._current_field)
                # Reset description tracking
                if self._current_field in ("short_description", "long_description"):
                    self._in_description = False
                self._current_field = None
                self._captured_text = []

    def handle_comment(self, data: str) -> None:
        """Capture non-boilerplate HTML comments as hidden content (PIPE-03)."""
        stripped = data.strip()
        if not stripped:
            return
        if stripped.startswith(_BOILERPLATE_COMMENT_PREFIXES):
            return
        self.hidden_content.append({
            "type": "html_comment",
            "content": stripped,
        })

    @staticmethod
    def _is_hidden_style(style: str) -> bool:
        n = style.lower().replace(" ", "")
        return any(p in n for p in HIDDEN_STYLE_PATTERNS)

    @staticmethod
    def _is_white_text_style(style: str) -> bool:
        n = style.lower().replace(" ", "")
        return any(p in n for p in _WHITE_TEXT_PATTERNS)


# -- Helper Functions --------------------------------------------------

def decrypt_hint(encrypted_text: str) -> str | None:
    """Decrypt a ROT13-encoded geocaching hint."""
    if not encrypted_text or not encrypted_text.strip():
        return None
    return codecs.decode(encrypted_text.strip(), "rot_13")


def extract_images(parser_images: list[str], base_url: str = "") -> list[str]:
    """Deduplicate and filter image URLs, removing tracking pixels."""
    seen: set[str] = set()
    result: list[str] = []
    for url in parser_images:
        url_lower = url.lower()
        if any(p in url_lower for p in _TRACKING_PATTERNS):
            continue
        if url not in seen:
            seen.add(url)
            result.append(url)
    return result


def detect_cipher_clues(
    title: str, gc_code: str, owner: str = "", description: str = "",
) -> list[dict[str, str]]:
    """Detect cipher keyword references in title, GC code, and owner."""
    clues: list[dict[str, str]] = []

    # Build search targets with source tracking
    search_targets = [
        ("title", title.lower()),
        ("gc_code", gc_code.lower()),
        ("owner", owner.lower()),
    ]

    # Check each cipher's keywords against each source
    for cipher_name, keywords in CIPHER_KEYWORDS.items():
        for source_name, search_text in search_targets:
            for keyword in keywords:
                if keyword in search_text:
                    clues.append({
                        "cipher": cipher_name,
                        "keyword": keyword,
                        "source": source_name,
                    })
                    break  # Only one match per cipher per source
            else:
                continue
            break  # Found match for this cipher, move to next cipher

    # Check for anagram indicators
    combined_lower = (title + " " + gc_code + " " + owner).lower()
    for indicator in ANAGRAM_INDICATORS:
        if indicator in combined_lower:
            clues.append({
                "cipher": "anagram",
                "keyword": indicator,
                "source": "title",
            })
            break  # Only report first anagram indicator

    return clues


def detect_zero_width(text: str) -> dict:
    """Detect zero-width Unicode chars; attempt ZWSP/ZWNJ binary decode."""
    findings: list[dict] = []
    for i, char in enumerate(text):
        if char in ZERO_WIDTH_CHARS:
            context_start = max(0, i - 10)
            context_end = min(len(text), i + 11)
            context = text[context_start:context_end].replace(char, "[ZW]")
            findings.append({
                "position": i,
                "char": f"U+{ord(char):04X}",
                "name": ZERO_WIDTH_CHARS[char],
                "context": context,
            })

    if not findings:
        return {"found": False, "count": 0}

    # Attempt binary decode (common zero-width steganography pattern)
    zw_chars = [text[f["position"]] for f in findings]
    binary_attempt = _try_zw_binary_decode(zw_chars)

    return {
        "found": True,
        "count": len(findings),
        "positions": findings,
        "binary_decode_attempt": binary_attempt,
    }


def _try_zw_binary_decode(chars: list[str]) -> str | None:
    """Decode zero-width chars as binary (ZWSP=0, ZWNJ=1); None if noise."""
    bit_map = {"\u200b": "0", "\u200c": "1"}
    bits = "".join(bit_map.get(c, "") for c in chars)

    if len(bits) < 8:
        return None

    try:
        byte_list = [int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8)]
        printable = [b for b in byte_list if 32 <= b < 127]
        if len(printable) / len(byte_list) < 0.7:
            return None
        text = "".join(chr(b) for b in byte_list if 32 <= b < 127)
        return text if len(text) > 0 else None
    except ValueError:
        return None


def extract_from_html(
    html_content: str, base_url: str = "", source_mode: str = "file",
) -> dict:
    """Parse geocaching.com HTML and return structured extraction result."""
    parser = GeocachePageParser(base_url)
    parser.feed(html_content)

    # Build result from parser data
    result: dict = {}

    # Copy all known fields, defaulting to None for missing ones
    all_field_names = set(ELEMENT_MAP.values())
    for field_name in all_field_names:
        result[field_name] = parser.result.get(field_name)

    # Add decrypted hint
    encrypted = parser.result.get("encrypted_hint", "") or ""
    result["decrypted_hint"] = decrypt_hint(encrypted)

    # Add deduplicated/filtered images
    result["images"] = extract_images(parser.images, base_url)

    # Add cipher clues
    result["cipher_clues"] = detect_cipher_clues(
        result.get("cache_name") or "",
        result.get("gc_code") or "",
        result.get("placed_by") or "",
    )

    # Detect zero-width characters in description text (PIPE-03)
    hidden_content = list(parser.hidden_content)
    desc_text = " ".join(
        filter(None, [
            parser.result.get("short_description"),
            parser.result.get("long_description"),
        ])
    )
    if desc_text:
        zw_result = detect_zero_width(desc_text)
        if zw_result["found"]:
            # Pitfall 6: skip if only a single ZWJ (emoji context)
            if not (zw_result["count"] == 1
                    and zw_result["positions"][0]["char"] == "U+200D"):
                hidden_content.append({
                    "type": "zero_width_chars",
                    "analysis": zw_result,
                })

    result["hidden_content"] = hidden_content

    # Add metadata
    result["fields_found"] = list(parser._fields_found)
    result["source_mode"] = source_mode
    result["parser_version"] = "1.0"

    return result


def main() -> None:
    """CLI entry point for html_extractor."""
    ap = argparse.ArgumentParser(prog="html_extractor")
    sub = ap.add_subparsers(dest="command")
    ep = sub.add_parser("extract", help="Extract metadata, content, hidden items")
    grp = ep.add_mutually_exclusive_group()
    grp.add_argument("--file", type=str, help="Path to saved HTML file")
    grp.add_argument("--text", type=str, help="Inline HTML string")
    ep.add_argument("--base-url", type=str, default="", help="Base URL for images")
    args = ap.parse_args()
    if args.command != "extract":
        ap.print_help()
        sys.exit(1)
    if args.file:
        if not os.path.isfile(args.file):
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8") as f:
            html_content = f.read()
        source_mode = "file"
    elif args.text:
        html_content = args.text
        source_mode = "text"
    else:
        print("Error: either --file or --text is required", file=sys.stderr)
        sys.exit(1)
    result = extract_from_html(html_content, base_url=args.base_url, source_mode=source_mode)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
