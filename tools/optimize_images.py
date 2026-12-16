#!/usr/bin/env python3
"""Create review-only WebP copies of PNG/JPEG assets without changing originals.

Usage:
  python -m pip install Pillow
  python tools/optimize_images.py
  python tools/optimize_images.py --root . --quality 84
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

SUPPORTED = {".png", ".jpg", ".jpeg"}
SKIP_DIRS = {".git", ".github", "node_modules", ".venv", "venv"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--quality", type=int, default=84)
    parser.add_argument("--min-bytes", type=int, default=20_000)
    args = parser.parse_args()

    root = args.root.resolve()
    report_path = root / "webp-optimization-report.csv"
    rows = []
    converted = skipped = errors = 0

    for source in root.rglob("*"):
        if not source.is_file() or source.suffix.lower() not in SUPPORTED:
            continue
        if any(part in SKIP_DIRS for part in source.relative_to(root).parts):
            continue
        if source.stat().st_size < args.min_bytes:
            skipped += 1
            continue

        target = source.with_suffix(".webp")
        try:
            with Image.open(source) as original:
                if getattr(original, "is_animated", False):
                    rows.append([source.relative_to(root), "", source.stat().st_size, "", "SKIPPED: animated"])
                    skipped += 1
                    continue

                image = ImageOps.exif_transpose(original)
                save_args = {"format": "WEBP", "quality": args.quality, "method": 6}
                if "A" in image.getbands():
                    save_args["alpha_quality"] = 100
                if "icc_profile" in original.info:
                    save_args["icc_profile"] = original.info["icc_profile"]
                if "exif" in original.info:
                    save_args["exif"] = original.info["exif"]

                image.save(target, **save_args)

            old_size = source.stat().st_size
            new_size = target.stat().st_size
            saving = old_size - new_size
            percent = (saving / old_size * 100) if old_size else 0
            rows.append([
                str(source.relative_to(root)),
                str(target.relative_to(root)),
                old_size,
                new_size,
                f"{percent:.1f}% smaller" if saving > 0 else f"{abs(percent):.1f}% larger",
            ])
            converted += 1
        except (OSError, UnidentifiedImageError, ValueError) as exc:
            rows.append([str(source.relative_to(root)), "", source.stat().st_size, "", f"ERROR: {exc}"])
            errors += 1

    with report_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["original", "webp_copy", "original_bytes", "webp_bytes", "result"])
        writer.writerows(rows)

    print(f"WebP copies created: {converted}")
    print(f"Skipped: {skipped}")
    print(f"Errors: {errors}")
    print(f"Report: {report_path}")
    print("Original files were not modified or deleted.")
    print("Review visual quality and report before changing any website image paths.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
