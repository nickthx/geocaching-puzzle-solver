#!/usr/bin/env python3
"""image_analyzer.py -- Analyze images for hidden geocaching puzzle data.

Subcommands: exif, pixels, channels, enhance, lsb, eof, diff, dimensions
Usage:
    python image_analyzer.py exif --file image.jpg
    python image_analyzer.py pixels --file image.png --coords "0,0 10,10"
    python image_analyzer.py dimensions --file image.png
Output: JSON to stdout.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageOps
from PIL.ExifTags import GPSTAGS, IFD, TAGS


# -- Helper: GPS DMS to decimal degrees -----------------------------------
def _gps_to_decimal(dms_tuple, ref):
    """Convert GPS DMS tuple to decimal degrees."""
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


# -- IMAG-01: EXIF / GPS extraction ---------------------------------------
def extract_exif(image_path):
    """Extract EXIF metadata including GPS coordinates.

    Uses ``exif.get_ifd(IFD.GPSInfo)`` -- NEVER ``exif[0x8825]``.
    """
    img = Image.open(image_path)
    exif = img.getexif()
    if not exif:
        return {"has_exif": False, "exif": {}, "gps": None}

    labeled = {}
    for tag_id, value in exif.items():
        tag_name = TAGS.get(tag_id, f"Tag_{tag_id}")
        if isinstance(value, bytes) and len(value) > 100:
            labeled[tag_name] = f"<binary {len(value)} bytes>"
        else:
            labeled[tag_name] = str(value)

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
        raw_ser = {}
        for k, v in gps_labeled.items():
            if isinstance(v, bytes):
                raw_ser[k] = v.hex()
            elif isinstance(v, tuple):
                raw_ser[k] = [str(x) for x in v]
            else:
                raw_ser[k] = str(v)
        gps_data = {
            "latitude": lat,
            "longitude": lon,
            "latitude_ref": gps_labeled.get("GPSLatitudeRef"),
            "longitude_ref": gps_labeled.get("GPSLongitudeRef"),
            "altitude": str(gps_labeled["GPSAltitude"])
            if "GPSAltitude" in gps_labeled else None,
            "raw": raw_ser,
        }
    return {"has_exif": True, "exif": labeled, "gps": gps_data}


# -- IMAG-02: Pixel color sampling ----------------------------------------
def get_pixel_colors(image_path, coordinates):
    """Sample RGB values at specified pixel locations as hex codes."""
    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    pixels = []
    for x, y in coordinates:
        if 0 <= x < width and 0 <= y < height:
            r, g, b = img.getpixel((x, y))
            pixels.append({
                "x": x, "y": y,
                "hex": f"#{r:02x}{g:02x}{b:02x}",
                "rgb": [r, g, b],
            })
        else:
            pixels.append({
                "x": x, "y": y,
                "error": f"({x},{y}) out of bounds (image is {width}x{height})",
            })
    return {"pixels": pixels, "image_size": [width, height]}


# -- IMAG-08: Dimension digit extraction -----------------------------------
def analyze_dimensions(image_path):
    """Report image dimensions as potential coordinate digit sources."""
    img = Image.open(image_path)
    width, height = img.size
    w_digits = [int(d) for d in str(width)]
    h_digits = [int(d) for d in str(height)]
    all_digits = w_digits + h_digits
    return {
        "width": width, "height": height,
        "width_digits": w_digits, "height_digits": h_digits,
        "all_digits": all_digits, "digit_count": len(all_digits),
        "note": "Image dimensions may encode coordinate digits in puzzle caches",
    }


# -- IMAG-03: Channel separation ------------------------------------------
def separate_channels(image_path, output_dir=None):
    """Separate R, G, B channels and save as individual images."""
    img_path = Path(image_path)
    img = Image.open(img_path)
    original_mode = img.mode
    img_rgb = img.convert("RGB")
    r, g, b = img_rgb.split()
    out = Path(output_dir) if output_dir else img_path.parent
    stem = img_path.stem
    saved = {}
    for name, channel in {"R": r, "G": g, "B": b}.items():
        p = out / f"{stem}_{name}.png"
        channel.save(str(p))
        saved[name] = str(p)
    return {
        "channels_saved": saved,
        "original_size": list(img.size),
        "original_mode": original_mode,
    }


# -- IMAG-04: Image enhancement -------------------------------------------
def enhance_image(image_path, output_dir=None,
                  brightness_factor=3.0, contrast_factor=3.0):
    """Apply brightness/contrast enhancements to reveal hidden content.

    Produces 5 variants: brightness, contrast, autocontrast, equalized, inverted.
    """
    img_path = Path(image_path)
    img = Image.open(img_path).convert("RGB")
    out = Path(output_dir) if output_dir else img_path.parent
    stem = img_path.stem
    enhanced = {}

    for label, proc in [
        ("brightness", lambda: ImageEnhance.Brightness(img).enhance(brightness_factor)),
        ("contrast",   lambda: ImageEnhance.Contrast(img).enhance(contrast_factor)),
        ("autocontrast", lambda: ImageOps.autocontrast(img)),
        ("equalized",  lambda: ImageOps.equalize(img)),
        ("inverted",   lambda: ImageOps.invert(img)),
    ]:
        suffix = {"brightness": "bright", "contrast": "contrast",
                  "autocontrast": "autocontrast", "equalized": "equalized",
                  "inverted": "inverted"}[label]
        p = str(out / f"{stem}_{suffix}.png")
        proc().save(p)
        enhanced[label] = p

    return {
        "enhanced_images": enhanced,
        "factors": {"brightness": brightness_factor, "contrast": contrast_factor},
    }


# -- IMAG-05: LSB steganography extraction ---------------------------------
def extract_lsb(image_path, num_bytes=1000):
    """Extract least significant bits from each pixel channel.

    Only operates on lossless formats (PNG, BMP, TIFF).
    """
    img = Image.open(image_path)
    fmt = img.format
    if fmt not in ("PNG", "BMP", "TIFF"):
        return {
            "error": f"LSB extraction skipped: {fmt} is lossy",
            "recommendation": "LSB only works on lossless formats (PNG, BMP)",
        }
    img = img.convert("RGB")
    px = img.load()
    width, height = img.size
    bits = []
    total_bits_needed = num_bytes * 8
    for y in range(height):
        for x in range(width):
            r, g, b = px[x, y]
            bits.extend([r & 1, g & 1, b & 1])
            if len(bits) >= total_bits_needed:
                break
        if len(bits) >= total_bits_needed:
            break
    # Convert bits to bytes
    extracted = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte_val = 0
        for bp in range(8):
            byte_val = (byte_val << 1) | bits[i + bp]
        extracted.append(byte_val)
    printable_count = sum(1 for b in extracted if 32 <= b < 127)
    total = len(extracted)
    printable_ratio = printable_count / total if total > 0 else 0.0
    result = {
        "bytes_extracted": total,
        "printable_ratio": round(printable_ratio, 3),
        "likely_contains_data": printable_ratio > 0.7,
    }
    if printable_ratio > 0.7:
        try:
            text = extracted.decode("ascii", errors="replace")
            null_pos = text.find("\x00")
            if null_pos > 0:
                text = text[:null_pos]
            result["extracted_text"] = text.strip()
        except Exception:
            result["extracted_text"] = None
    return result


# -- IMAG-06: EOF-appended data detection ----------------------------------
def _analyze_appended(data):
    """Analyse appended byte data for content type."""
    if not data:
        return None
    if data[:2] == b"PK":
        return {"type": "zip_archive", "size": len(data)}
    if data[:3] == b"Rar":
        return {"type": "rar_archive", "size": len(data)}
    if data[:4] == b"%PDF":
        return {"type": "pdf_document", "size": len(data)}
    try:
        text = data.decode("utf-8", errors="strict")
        return {"type": "text", "content": text[:500], "size": len(data)}
    except UnicodeDecodeError:
        pass
    return {"type": "binary", "size": len(data), "hex_preview": data[:64].hex()}


def detect_appended_data(image_path):
    """Detect data appended after image EOF markers.

    JPEG: scans for last FFD9 marker.  PNG: scans for IEND chunk + CRC.
    """
    data = Path(image_path).read_bytes()
    file_size = len(data)
    result = {"file_size": file_size, "appended_data": None}

    if data[:2] == b"\xff\xd8":
        eof_pos = data.rfind(b"\xff\xd9")
        if eof_pos != -1:
            eof_pos += 2
            if eof_pos < file_size:
                appended = data[eof_pos:]
                result.update(format="JPEG", eof_marker_pos=eof_pos,
                              appended_bytes=len(appended),
                              appended_data=_analyze_appended(appended))
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        iend_pos = data.find(b"IEND")
        if iend_pos != -1:
            eof_pos = iend_pos + 8  # 4 bytes "IEND" + 4 bytes CRC
            if eof_pos < file_size:
                appended = data[eof_pos:]
                result.update(format="PNG", eof_marker_pos=eof_pos,
                              appended_bytes=len(appended),
                              appended_data=_analyze_appended(appended))
    return result


# -- IMAG-07: Image diff ---------------------------------------------------
def diff_images(image_path1, image_path2, output_path=None):
    """Compare two images via ImageChops.difference(). Must be same size."""
    img1 = Image.open(image_path1).convert("RGB")
    img2 = Image.open(image_path2).convert("RGB")
    if img1.size != img2.size:
        return {"error": f"Size mismatch: {img1.size} vs {img2.size}"}
    diff = ImageChops.difference(img1, img2)
    diff_l = diff.convert("L")
    px = diff_l.load()
    w, h = diff_l.size
    non_zero = sum(1 for y in range(h) for x in range(w) if px[x, y] > 0)
    total = w * h
    if output_path is None:
        s1, s2 = Path(image_path1).stem, Path(image_path2).stem
        output_path = str(Path(image_path1).parent / f"{s1}_diff_{s2}.png")
    diff.save(output_path)
    return {
        "diff_image": output_path,
        "non_zero_pixels": non_zero,
        "total_pixels": total,
        "identical": non_zero == 0,
        "difference_ratio": round(non_zero / total, 6) if total else 0,
    }


# -- CLI entry point -------------------------------------------------------
def _parse_coords(coords_str):
    """Parse "x1,y1 x2,y2 ..." into list of (x, y) tuples."""
    return [(int(p.split(",")[0]), int(p.split(",")[1]))
            for p in coords_str.strip().split()]


def main():
    ap = argparse.ArgumentParser(
        prog="image_analyzer",
        description="Analyze images for hidden geocaching puzzle data.",
    )
    sp = ap.add_subparsers(dest="command")

    for name, hlp, extra in [
        ("exif",       "Extract EXIF metadata",    [("--file", True, {})]),
        ("pixels",     "Sample pixel colours",     [("--file", True, {}),
                                                     ("--coords", True, {"help": '"x1,y1 x2,y2"'})]),
        ("channels",   "Separate R/G/B channels",  [("--file", True, {}),
                                                     ("--output-dir", False, {"default": None})]),
        ("enhance",    "Brightness/contrast",      [("--file", True, {}),
                                                     ("--output-dir", False, {"default": None}),
                                                     ("--brightness", False, {"type": float, "default": 3.0}),
                                                     ("--contrast", False, {"type": float, "default": 3.0})]),
        ("lsb",        "LSB stego (PNG only)",     [("--file", True, {}),
                                                     ("--bytes", False, {"type": int, "default": 1000, "dest": "num_bytes"})]),
        ("eof",        "Detect appended data",     [("--file", True, {})]),
        ("diff",       "Compare two images",       [("--file1", True, {}),
                                                     ("--file2", True, {}),
                                                     ("--output", False, {"default": None})]),
        ("dimensions", "Report dimension digits",  [("--file", True, {})]),
    ]:
        sub = sp.add_parser(name, help=hlp)
        for flag, req, kw in extra:
            sub.add_argument(flag, required=req, **kw)

    args = ap.parse_args()
    if not args.command:
        ap.print_help()
        sys.exit(1)

    try:
        cmd = args.command
        if cmd == "exif":
            result = extract_exif(args.file)
        elif cmd == "pixels":
            result = get_pixel_colors(args.file, _parse_coords(args.coords))
        elif cmd == "dimensions":
            result = analyze_dimensions(args.file)
        elif cmd == "channels":
            result = separate_channels(args.file, output_dir=args.output_dir)
        elif cmd == "enhance":
            result = enhance_image(args.file, output_dir=args.output_dir,
                                   brightness_factor=args.brightness,
                                   contrast_factor=args.contrast)
        elif cmd == "lsb":
            result = extract_lsb(args.file, num_bytes=args.num_bytes)
        elif cmd == "eof":
            result = detect_appended_data(args.file)
        elif cmd == "diff":
            result = diff_images(args.file1, args.file2, output_path=args.output)
        else:
            ap.print_help()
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
