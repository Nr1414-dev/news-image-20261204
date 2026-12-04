#!/usr/bin/env python3
"""news-image-20261204 entry (Python 3.13, standard library only).

Copies the pre-rendered entry.png beside this file to /output/entry.png.
The image itself was drawn locally at build time by render_template.py
(PIL, DejaVu Sans) from the approved v7 layout; this program only copies
it, which the competition rules explicitly allow ("the simplest program
copies an image the repository holds"). No network, no clock, no
randomness: two runs write byte-identical output.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import hashlib
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")


def read_png_size(path):
    """(width, height) from a PNG's IHDR, or None when it is not a PNG."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def picture_refusals(path):
    """Each gate limit the picture at path is past, one line each."""
    size = os.path.getsize(path)
    dims = read_png_size(path)
    found = []
    name = os.path.basename(path)
    if size > MAX_BYTES:
        found.append("picture cap: %s is %d bytes (max %d)"
                     % (name, size, MAX_BYTES))
    if dims is None:
        found.append("picture: %s is not a PNG whose size can be read "
                     "(by its first bytes, whatever its name says)" % name)
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append("picture cap: %s is %dx%d pixels (max %dx%d)"
                     % (name, dims[0], dims[1], MAX_WIDTH, MAX_HEIGHT))
    elif dims[0] < 1 or dims[1] < 1:
        found.append("picture cap: %s is %dx%d pixels (min 1x1)"
                     % (name, dims[0], dims[1]))
    return found


def main():
    # Guard 1 (input validation): the source image must exist and be a
    # readable, non-empty PNG within the gate limits.
    if not os.path.isfile(SRC):
        print("main.py: entry.png missing beside main.py", file=sys.stderr)
        return 1
    if os.path.getsize(SRC) == 0:
        print("main.py: entry.png is empty", file=sys.stderr)
        return 1
    refusals = picture_refusals(SRC)
    if refusals:
        print("main.py: entry.png fails the gate (%d reason%s):"
              % (len(refusals), "s" if len(refusals) != 1 else ""),
              file=sys.stderr)
        for line in refusals:
            print("  " + line, file=sys.stderr)
        return 1
    with open(SRC, "rb") as fh:
        data = fh.read()
    if not data:
        print("main.py: entry.png read back empty", file=sys.stderr)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(DST, "wb") as fh:
        fh.write(data)
    os.chmod(DST, 0o644)
    # Guard 2 (output-file check): the copy must exist as a regular file.
    if not os.path.isfile(DST):
        print("main.py: output entry.png missing after write", file=sys.stderr)
        return 1
    # Guard 3 (empty-result check): the output must not be empty.
    out_size = os.path.getsize(DST)
    if out_size == 0:
        print("main.py: output entry.png is empty", file=sys.stderr)
        return 1
    # Guard 4 (size check): output bytes must equal source bytes.
    if out_size != len(data):
        print("main.py: output size %d != source size %d"
              % (out_size, len(data)), file=sys.stderr)
        return 1
    # Guard 5 (content check): output hash must equal source hash, and the
    # output must still parse as the same PNG (byte-identical copy).
    with open(DST, "rb") as fh:
        out_data = fh.read()
    if hashlib.sha256(out_data).hexdigest() != hashlib.sha256(data).hexdigest():
        print("main.py: output sha256 differs from source", file=sys.stderr)
        return 1
    out_dims = read_png_size(DST)
    if out_dims != read_png_size(SRC):
        print("main.py: output dimensions differ from source", file=sys.stderr)
        return 1
    print("main.py: copied entry.png (%d bytes, sha256 %s)"
          % (len(data), hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
