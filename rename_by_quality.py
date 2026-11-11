#!/usr/bin/env python3
"""Prepend resolution and bitrate to MP4 filenames.

Renames  9aae71789f2ca4d7f5b7ec393fe6e1.mp4
to       2160p_10269_9aae71789f2ca4d7f5b7ec393fe6e1.mp4

Safe to re-run: files already carrying the prefix are skipped.
Files whose new name would exceed the macOS 255-byte limit are skipped.

Usage:
    rename_by_quality.py                # dry run (shows what would happen)
    rename_by_quality.py --apply       # actually rename
    rename_by_quality.py --dir /path   # default: current directory
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

MAX_NAME_BYTES = 255  # APFS/HFS+ filename limit, in UTF-8 bytes
PREFIX_RE = re.compile(r"^\d+p_\d+_")


def probe(path: Path) -> dict | None:
    """Return {'height': int, 'bitrate_kbps': int} or None if unreadable."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-print_format", "json",
             "-show_format", "-show_streams", str(path)],
            capture_output=True, text=True, check=True,
        )
    except FileNotFoundError:
        sys.exit("ffprobe not found — install with: brew install ffmpeg")
    except subprocess.CalledProcessError as e:
        print(f"  ffprobe failed: {e.stderr.strip()}", file=sys.stderr)
        return None

    data = json.loads(out.stdout)
    video = next((s for s in data.get("streams", [])
                  if s.get("codec_type") == "video"), None)
    if video is None:
        print("  no video stream", file=sys.stderr)
        return None

    height = int(video.get("height") or 0)

    # Prefer the stream bitrate; fall back to the format (container) bitrate,
    # which is the more reliable figure for MP4s.
    bitrate_bps = video.get("bit_rate") or data["format"].get("bit_rate")
    if bitrate_bps is None:
        # Compute from file size / duration when metadata omits it.
        duration = float(data["format"].get("duration") or 0)
        bitrate_bps = (path.stat().st_size * 8 / duration) if duration else None
    if not height or not bitrate_bps:
        print("  could not determine resolution or bitrate", file=sys.stderr)
        return None

    return {"height": height, "bitrate_kbps": round(int(bitrate_bps) / 1000)}


def rename_files(directory: Path, apply: bool) -> tuple[int, int]:
    """Rename eligible MP4s; return (renamed, skipped) counts."""
    renamed = skipped = 0
    for path in sorted(directory.glob("*.mp4")):
        rel = path.relative_to(directory)

        if PREFIX_RE.match(rel.stem):
            print(f"SKIP (already renamed): {rel}")
            skipped += 1
            continue

        print(f"Probing: {rel}")
        info = probe(path)
        if info is None:
            skipped += 1
            continue

        new_name = f"{info['height']}p_{info['bitrate_kbps']}_{rel.name}"

        # macOS filename limit: 255 UTF-8 bytes. Err on the safe side and
        # also leave room for a Finder-style " copy" suffix on collision.
        name_bytes = len(new_name.encode("utf-8"))
        if name_bytes > MAX_NAME_BYTES - len(" copy"):
            print(f"SKIP (name too long, {name_bytes} bytes): {rel}")
            skipped += 1
            continue

        target = path.with_name(new_name)
        if target.exists():
            print(f"SKIP (target already exists): {target.name}")
            skipped += 1
            continue

        verb = "RENAME" if apply else "WOULD RENAME"
        print(f"{verb}: {rel} -> {target.name}\n")
        if apply:
            path.rename(target)
        renamed += 1

    return renamed, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path.cwd(),
                        help="directory containing MP4s (default: current)")
    parser.add_argument("--apply", action="store_true",
                        help="actually rename files (without this, dry run)")
    args = parser.parse_args()

    if not args.dir.is_dir():
        sys.exit(f"not a directory: {args.dir}")
    if not args.apply:
        print("DRY RUN — no files will be changed. Add --apply to rename.\n")

    renamed, skipped = rename_files(args.dir, args.apply)
    print(f"Done: {renamed} renamed, {skipped} skipped"
          + (" (dry run — nothing changed)" if not args.apply else ""))


if __name__ == "__main__":
    main()
