#!/usr/bin/env python3
"""html_extractor.py -- Extract puzzle content from geocaching.com pages.

Parses saved geocaching.com HTML pages to extract metadata, descriptions,
hints (ROT13 decrypted), image URLs, and cipher clues from title/GC code.

Subcommands:
    extract    Parse HTML and extract metadata, content, hint, images, cipher clues

Usage:
    python html_extractor.py extract --file saved_page.html
    python html_extractor.py extract --text "<html>..."

Output: JSON to stdout.
"""

from __future__ import annotations

import argparse
import codecs
import html
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin


# ===================================================================
# Constants
# ===================================================================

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


# ===================================================================
# GeocachePageParser
# ===================================================================

class GeocachePageParser(HTMLParser):
    """Parse geocaching.com cache detail page HTML.

    Extracts metadata (title, GC code, D/T, owner), content
    (descriptions, hint), and image URLs from known element IDs.
    """

    # Void elements that do not have end tags -- do not increment depth
    _VOID_ELEMENTS = frozenset({
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    })

    def __init__(self, base_url: str = "") -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.result: dict[str, str | None] = {}
        self.images: list[str] = []
        self._current_field: str | None = None
        self._capture_depth: int = 0
        self._captured_text: list[str] = []
        self._fields_found: list[str] = []
        self._in_description: bool = False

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

    def handle_data(self, data: str) -> None:
        if self._capture_depth > 0:
            self._captured_text.append(data)

    def handle_endtag(self, tag: str) -> None:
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


# ===================================================================
# Helper Functions
# ===================================================================

def decrypt_hint(encrypted_text: str) -> str | None:
    """Decrypt a ROT13-encoded geocaching hint.

    Args:
        encrypted_text: ROT13-encoded hint text from the cache page.

    Returns:
        Decrypted plaintext string, or None if input is empty/whitespace.
    """
    if not encrypted_text or not encrypted_text.strip():
        return None
    return codecs.decode(encrypted_text.strip(), "rot_13")


def extract_images(parser_images: list[str], base_url: str = "") -> list[str]:
    """Deduplicate and filter image URLs.

    Removes tracking pixels and duplicates while preserving order.

    Args:
        parser_images: Raw list of image URLs from the parser.
        base_url: Base URL for resolving relative paths (already resolved by parser).

    Returns:
        Deduplicated, filtered list of image URLs.
    """
    seen: set[str] = set()
    result: list[str] = []

    for url in parser_images:
        # Skip tracking pixels
        url_lower = url.lower()
        if any(pattern in url_lower for pattern in _TRACKING_PATTERNS):
            continue

        # Deduplicate
        if url not in seen:
            seen.add(url)
            result.append(url)

    return result


def detect_cipher_clues(
    title: str,
    gc_code: str,
    owner: str = "",
    description: str = "",
) -> list[dict[str, str]]:
    """Detect cipher references in cache title, GC code, and owner name.

    Scans the provided text fields for keywords that suggest which cipher
    type might be used in the puzzle.

    Args:
        title: Cache title/name.
        gc_code: GC code identifier.
        owner: Cache owner name.
        description: Optional description text (not used for primary detection).

    Returns:
        List of clue dicts with 'cipher', 'keyword', and 'source' fields.
    """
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


def extract_from_html(
    html_content: str,
    base_url: str = "",
    source_mode: str = "file",
) -> dict:
    """Extract all structured data from geocaching.com page HTML.

    This is the main entry point for HTML extraction. It runs the parser,
    decrypts the hint, collects images, and detects cipher clues.

    Args:
        html_content: Raw HTML string from a geocaching.com cache page.
        base_url: Base URL for resolving relative image URLs.
        source_mode: Input mode identifier ('file' or 'text').

    Returns:
        Dict with all extracted fields, images, cipher clues, and metadata.
    """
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

    # Add metadata
    result["fields_found"] = list(parser._fields_found)
    result["source_mode"] = source_mode
    result["parser_version"] = "1.0"

    return result


# ===================================================================
# CLI Entry Point
# ===================================================================

def main() -> None:
    """Parse CLI arguments and run the extract subcommand."""
    top_parser = argparse.ArgumentParser(
        prog="html_extractor",
        description="Extract puzzle content from geocaching.com pages.",
    )
    subparsers = top_parser.add_subparsers(dest="command")

    # extract subcommand
    extract_parser = subparsers.add_parser(
        "extract",
        help="Parse HTML and extract metadata, content, hint, images, cipher clues",
    )
    input_group = extract_parser.add_mutually_exclusive_group()
    input_group.add_argument(
        "--file",
        type=str,
        help="Path to saved HTML file",
    )
    input_group.add_argument(
        "--text",
        type=str,
        help="Inline HTML string",
    )
    extract_parser.add_argument(
        "--base-url",
        type=str,
        default="",
        help="Base URL for resolving relative image URLs",
    )

    args = top_parser.parse_args()

    if args.command != "extract":
        top_parser.print_help()
        sys.exit(1)

    # Determine input source
    html_content: str
    source_mode: str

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
        print(
            "Error: either --file or --text is required",
            file=sys.stderr,
        )
        sys.exit(1)

    result = extract_from_html(
        html_content,
        base_url=args.base_url,
        source_mode=source_mode,
    )

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
