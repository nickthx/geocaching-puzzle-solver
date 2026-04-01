#!/usr/bin/env python3
"""image_analyzer.py -- Analyze images for hidden geocaching puzzle data.

Subcommands:
    exif        Extract EXIF metadata including GPS coordinates
    pixels      Sample RGB color values at specified pixel locations
    channels    Separate and save R/G/B channels
    enhance     Adjust brightness/contrast to reveal hidden content
    lsb         Extract least significant bits (PNG only)
    eof         Detect data appended after image EOF markers
    diff        Compare two images to reveal differences
    dimensions  Report image dimensions as potential coordinate digits

Usage:
    python image_analyzer.py exif --file image.jpg
    python image_analyzer.py pixels --file image.png --coords "0,0 10,10 100,50"
    python image_analyzer.py dimensions --file image.png

Output: JSON to stdout.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image
from PIL.ExifTags import GPSTAGS, IFD, TAGS


# ---------------------------------------------------------------------------
# Helper: GPS DMS to decimal degrees
# ---------------------------------------------------------------------------
def _gps_to_decimal(dms_tuple, ref):
    """Convert GPS DMS tuple to decimal degrees.

    Pillow returns GPS coordinates as tuples of IFDRational values.
    Each rational supports float() conversion.
    """
    if dms_tuple is None:
        return None

    try:
        degrees = float(dms_tuple[0])
        minutes = float(dms_tuple[1])
        seconds = float(dms_tuple[2])

        decimal = degrees + minutes / 60.0 + seconds / 3600.0

        if ref in ("S", "W"):
            decimal = -decimal

        return round(decimal, 6)
    except (TypeError, IndexError, ValueError):
        return None


# ---------------------------------------------------------------------------
# IMAG-01: EXIF / GPS extraction
# ---------------------------------------------------------------------------
def extract_exif(image_path):
    """Extract EXIF metadata including GPS coordinates.

    Returns dict with labelled EXIF fields and decoded GPS coordinates.
    Uses ``exif.get_ifd(IFD.GPSInfo)`` -- NEVER ``exif[0x8825]``.
    """
    img = Image.open(image_path)
    exif = img.getexif()

    if not exif:
        return {"has_exif": False, "exif": {}, "gps": None}

    # Label standard EXIF tags
    labeled = {}
    for tag_id, value in exif.items():
        tag_name = TAGS.get(tag_id, f"Tag_{tag_id}")
        if isinstance(value, bytes) and len(value) > 100:
            labeled[tag_name] = f"<binary {len(value)} bytes>"
        else:
            labeled[tag_name] = str(value)

    # Extract GPS IFD (correct Pillow 12.x pattern)
    gps_ifd = exif.get_ifd(IFD.GPSInfo)
    gps_data = None

    if gps_ifd:
        gps_labeled = {
            GPSTAGS.get(k, f"GPSTag_{k}"): v for k, v in gps_ifd.items()
        }

        lat = _gps_to_decimal(
            gps_labeled.get("GPSLatitude"),
            gps_labeled.get("GPSLatitudeRef", "N"),
        )
        lon = _gps_to_decimal(
            gps_labeled.get("GPSLongitude"),
            gps_labeled.get("GPSLongitudeRef", "E"),
        )

        raw_serializable = {}
        for k, v in gps_labeled.items():
            if isinstance(v, bytes):
                raw_serializable[k] = v.hex()
            elif isinstance(v, tuple):
                raw_serializable[k] = [str(x) for x in v]
            else:
                raw_serializable[k] = str(v)

        gps_data = {
            "latitude": lat,
            "longitude": lon,
            "latitude_ref": gps_labeled.get("GPSLatitudeRef"),
            "longitude_ref": gps_labeled.get("GPSLongitudeRef"),
            "altitude": str(gps_labeled["GPSAltitude"])
            if "GPSAltitude" in gps_labeled
            else None,
            "raw": raw_serializable,
        }

    return {"has_exif": True, "exif": labeled, "gps": gps_data}


# ---------------------------------------------------------------------------
# IMAG-02: Pixel color sampling
# ---------------------------------------------------------------------------
def get_pixel_colors(image_path, coordinates):
    """Sample RGB colour values at specified pixel locations.

    Args:
        image_path: Path to the image file.
        coordinates: List of ``(x, y)`` tuples.

    Returns:
        Dict with pixel colour data and image size.
    """
    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    pixels = []

    for x, y in coordinates:
        if 0 <= x < width and 0 <= y < height:
            r, g, b = img.getpixel((x, y))
            pixels.append(
                {
                    "x": x,
                    "y": y,
                    "hex": f"#{r:02x}{g:02x}{b:02x}",
                    "rgb": [r, g, b],
                }
            )
        else:
            pixels.append(
                {
                    "x": x,
                    "y": y,
                    "error": (
                        f"({x},{y}) out of bounds "
                        f"(image is {width}x{height})"
                    ),
                }
            )

    return {"pixels": pixels, "image_size": [width, height]}


# ---------------------------------------------------------------------------
# IMAG-08: Dimension digit extraction
# ---------------------------------------------------------------------------
def analyze_dimensions(image_path):
    """Report image dimensions as potential coordinate digit sources.

    Geocaching puzzles sometimes encode coordinate digits in image
    dimensions (e.g. a 1920x1080 image -> digits 1,9,2,0,1,0,8,0).
    """
    img = Image.open(image_path)
    width, height = img.size

    width_digits = [int(d) for d in str(width)]
    height_digits = [int(d) for d in str(height)]
    all_digits = width_digits + height_digits

    return {
        "width": width,
        "height": height,
        "width_digits": width_digits,
        "height_digits": height_digits,
        "all_digits": all_digits,
        "digit_count": len(all_digits),
        "note": "Image dimensions may encode coordinate digits in puzzle caches",
    }


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------
def _parse_coords(coords_str):
    """Parse '--coords "x1,y1 x2,y2 ..."' into list of (x, y) tuples."""
    pairs = coords_str.strip().split()
    result = []
    for pair in pairs:
        parts = pair.split(",")
        result.append((int(parts[0]), int(parts[1])))
    return result


def main():
    parser = argparse.ArgumentParser(
        prog="image_analyzer",
        description="Analyze images for hidden geocaching puzzle data.",
    )
    subparsers = parser.add_subparsers(dest="command")

    # -- exif --
    sp_exif = subparsers.add_parser("exif", help="Extract EXIF metadata")
    sp_exif.add_argument("--file", required=True, help="Path to image")

    # -- pixels --
    sp_pixels = subparsers.add_parser("pixels", help="Sample pixel colours")
    sp_pixels.add_argument("--file", required=True, help="Path to image")
    sp_pixels.add_argument(
        "--coords",
        required=True,
        help='Coordinates: "x1,y1 x2,y2 ..."',
    )

    # -- channels (stub -- filled in Task 2) --
    sp_chan = subparsers.add_parser("channels", help="Separate R/G/B channels")
    sp_chan.add_argument("--file", required=True)
    sp_chan.add_argument("--output-dir", default=None)

    # -- enhance (stub -- filled in Task 2) --
    sp_enh = subparsers.add_parser("enhance", help="Brightness/contrast")
    sp_enh.add_argument("--file", required=True)
    sp_enh.add_argument("--output-dir", default=None)
    sp_enh.add_argument("--brightness", type=float, default=3.0)
    sp_enh.add_argument("--contrast", type=float, default=3.0)

    # -- lsb (stub -- filled in Task 2) --
    sp_lsb = subparsers.add_parser("lsb", help="LSB steganography (PNG only)")
    sp_lsb.add_argument("--file", required=True)
    sp_lsb.add_argument("--bytes", type=int, default=1000, dest="num_bytes")

    # -- eof (stub -- filled in Task 2) --
    sp_eof = subparsers.add_parser("eof", help="Detect appended data")
    sp_eof.add_argument("--file", required=True)

    # -- diff (stub -- filled in Task 2) --
    sp_diff = subparsers.add_parser("diff", help="Compare two images")
    sp_diff.add_argument("--file1", required=True)
    sp_diff.add_argument("--file2", required=True)
    sp_diff.add_argument("--output", default=None)

    # -- dimensions --
    sp_dim = subparsers.add_parser(
        "dimensions", help="Report dimension digits"
    )
    sp_dim.add_argument("--file", required=True, help="Path to image")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "exif":
            result = extract_exif(args.file)
        elif args.command == "pixels":
            coords = _parse_coords(args.coords)
            result = get_pixel_colors(args.file, coords)
        elif args.command == "dimensions":
            result = analyze_dimensions(args.file)
        elif args.command in ("channels", "enhance", "lsb", "eof", "diff"):
            print(
                json.dumps({"error": f"{args.command} not yet implemented"}),
                file=sys.stderr,
            )
            sys.exit(1)
        else:
            parser.print_help()
            sys.exit(1)

        print(json.dumps(result, indent=2))
    except FileNotFoundError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
