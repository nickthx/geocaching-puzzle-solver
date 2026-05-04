#!/usr/bin/env python3
"""html_extractor.py -- Detect hidden content in geocaching.com page HTML.

Looks for steganographic / hidden-content signals that are lost when a page
is rendered to markdown by web_fetch / Firecrawl:

  - non-boilerplate HTML comments
  - zero-width Unicode characters (with binary-decode attempt)
  - white-on-white / display:none / visibility:hidden / off-screen text
  - anchor tags hidden via the same CSS patterns

Title / owner / hints / image URLs are intentionally NOT parsed -- the LLM
reads those from the rendered markdown instead. Usage:

    python html_extractor.py hidden --file page.html
    python html_extractor.py hidden --text "<html>...</html>"
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from html.parser import HTMLParser

# Zero-width Unicode characters used in steganography
ZERO_WIDTH_CHARS: dict[str, str] = {
    "​": "ZWSP (Zero Width Space)",
    "‌": "ZWNJ (Zero Width Non-Joiner)",
    "‍": "ZWJ (Zero Width Joiner)",
    "‎": "LRM (Left-to-Right Mark)",
    "‏": "RLM (Right-to-Left Mark)",
    "‬": "PDF (Pop Directional Formatting)",
    "﻿": "BOM (Byte Order Mark)",
    "⁠": "WJ (Word Joiner)",
}

# CSS patterns that indicate hidden content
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


class HiddenContentParser(HTMLParser):
    """Scan HTML for hidden-content signals only."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hidden_content: list[dict] = []
        self._all_text_parts: list[str] = []
        self._hidden_text_capturing: bool = False
        self._hidden_text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_dict = dict(attrs)
        style = attr_dict.get("style", "") or ""

        if tag == "a":
            href = attr_dict.get("href", "") or ""
            if href and self._is_hidden_style(style):
                self.hidden_content.append({
                    "type": "hidden_link",
                    "href": href,
                    "style": style,
                })

        if style and self._is_white_text_style(style):
            self._hidden_text_capturing = True
            self._hidden_text_parts = []

    def handle_data(self, data: str) -> None:
        self._all_text_parts.append(data)
        if self._hidden_text_capturing:
            self._hidden_text_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self._hidden_text_capturing:
            text = "".join(self._hidden_text_parts).strip()
            if text:
                self.hidden_content.append({
                    "type": "white_text",
                    "content": text,
                })
            self._hidden_text_capturing = False
            self._hidden_text_parts = []

    def handle_comment(self, data: str) -> None:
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
    bit_map = {"​": "0", "‌": "1"}
    bits = "".join(bit_map.get(c, "") for c in chars)

    if len(bits) < 8:
        return None

    try:
        byte_list = [int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8)]
        if not byte_list:
            return None
        printable = [b for b in byte_list if 32 <= b < 127]
        if len(printable) / len(byte_list) < 0.7:
            return None
        text = "".join(chr(b) for b in byte_list if 32 <= b < 127)
        return text if len(text) > 0 else None
    except ValueError:
        return None


def detect_hidden(html_content: str, source_mode: str = "file") -> dict:
    """Parse HTML and return only hidden-content findings."""
    parser = HiddenContentParser()
    parser.feed(html_content)

    hidden_content = list(parser.hidden_content)

    full_text = "".join(parser._all_text_parts)
    if full_text:
        zw_result = detect_zero_width(full_text)
        if zw_result["found"]:
            # Skip a single lone ZWJ (emoji-joiner false positive)
            if not (zw_result["count"] == 1
                    and zw_result["positions"][0]["char"] == "U+200D"):
                hidden_content.append({
                    "type": "zero_width_chars",
                    "analysis": zw_result,
                })

    return {
        "hidden_content": hidden_content,
        "source_mode": source_mode,
        "parser_version": "2.0",
    }


def main() -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(prog="html_extractor")
    sub = ap.add_subparsers(dest="command")
    hp = sub.add_parser("hidden", help="Detect hidden content in HTML")
    grp = hp.add_mutually_exclusive_group()
    grp.add_argument("--file", type=str, help="Path to saved HTML file")
    grp.add_argument("--text", type=str, help="Inline HTML string")
    args = ap.parse_args()

    if args.command != "hidden":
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

    result = detect_hidden(html_content, source_mode=source_mode)
    # Use ensure_ascii so zero-width chars survive Windows cp1252 stdout.
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
