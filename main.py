#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — entry program.

Copies the finished breakfast photograph (entry.png, shipped in this
repository) to $MAKEFUN_OUTPUT_DIR/entry.png (default /output) and
verifies the result against the competition gate: a whole PNG,
exactly 1024x1024 pixels, at most 1 MiB (1,048,576 bytes).

Standard library only; no network access.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MIN_BYTES = 1
EXPECTED_SIZE = (1024, 1024)


def read_png_size(path):
    """Return (width, height) of a PNG file, verifying its signature."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: bad signature")
    # First chunk must be IHDR: length (4) + type (4) + width (4) + height (4).
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate_entry(path):
    """Check the finished file against the competition gate.

    Returns a list of error strings (empty when the file passes):
    valid PNG signature, exactly 1024x1024 pixels, at most 1 MiB.
    """
    errors = []
    size = os.path.getsize(path)
    if size < MIN_BYTES:
        errors.append("file is empty")
        return errors
    try:
        width, height = read_png_size(path)
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
        return errors
    if (width, height) != EXPECTED_SIZE:
        errors.append(
            "dimensions are %dx%d, expected 1024x1024" % (width, height)
        )
    if size > MAX_BYTES:
        errors.append("file is %d bytes, over the 1 MiB limit" % size)
    return errors


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")

    shutil.copyfile(source, dest)

    errors = validate_entry(dest)
    if errors:
        print("GATE FAILED: " + "; ".join(errors), file=sys.stderr)
        return 1

    size = os.path.getsize(dest)
    print("OK: entry.png is a valid PNG, 1024x1024, %d bytes" % size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
