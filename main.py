#!/usr/bin/env python3
"""mf-news-image-1203: deliver the 3 December 2026 world-news image.

The front page itself is composed in this session by build_image.py from
four generated photographs (Beijing, Washington, Damascus, Southern
California) and two flat illustrations drawn with PIL (New Delhi, Khartoum),
then typeset with PIL so every label is crisp. It is shipped beside this
program as entry.png (JPEG bytes, which the rules allow under the entry.png
name). This entrypoint only copies that file to the grader's output
directory and checks the gate limits, so both grader runs write identical
bytes: the program does no drawing, needs no network, and uses only the
standard library.

Gate limits enforced here: at most 1 MiB, at most 1024x1024 pixels.

Run locally with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
SOURCE = REPO / "entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def read_dimensions(path):
    """(width, height) from a PNG IHDR or a JPEG frame header, else None."""
    head = path.read_bytes()[:65536]
    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return struct.unpack(">II", head[16:24])
    if head[:2] != b"\xff\xd8":
        return None
    pos = 2
    while pos + 9 <= len(head) and head[pos] == 0xFF:
        marker = head[pos + 1]
        if marker in (0x01, 0xD0, 0xD1, 0xD2, 0xD3, 0xD4,
                      0xD5, 0xD6, 0xD7, 0xD8):
            pos += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", head[pos + 5:pos + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            pos += 2 + struct.unpack(">H", head[pos + 2:pos + 4])[0]
    return None


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(SOURCE, dest)

    size = dest.stat().st_size
    dims = read_dimensions(dest)
    problems = []
    if size > MAX_BYTES:
        problems.append(f"entry.png is {size} bytes (max {MAX_BYTES})")
    if dims is None:
        problems.append("entry.png is neither a readable PNG nor JPEG")
    elif dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        problems.append(f"entry.png is {dims[0]}x{dims[1]} (max {MAX_SIDE}x{MAX_SIDE})")
    print(f"copied entry.png ({size} bytes, {dims[0]}x{dims[1]}) to {dest}")
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
