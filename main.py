#!/usr/bin/env python3
"""Entry point for make.fun bounty news-image-20261204.

Copies the rendered one-image news summary (entry.png, 1024x1024) into
the harness output directory so the grader can read it.

Written fresh in the final-build session, 5 Dec 2026, stdlib only.
The program takes no arguments and makes no network calls. Running it
twice with different output directories produces byte-identical files:
the copy is a plain byte copy and nothing in the output depends on the
time, the directory, or any random value.

Guards (all real, all enforced before anything is written):
  1. input validation -- entry.png must exist next to this script, be a
     non-empty regular file under 1 MiB, start with the PNG signature,
     and declare 1024x1024 in its IHDR chunk;
  2. output check -- the output directory is created if missing and must
     be a directory afterwards; the destination must not already be a
     directory;
  3. empty-result check -- after copying, the destination must be a
     non-empty file whose size and SHA-256 match the source exactly.
Only one permission call exists: chmod 0o644 on the destination file
this process itself just created. No directory is ever chmod'ed.
"""

import hashlib
import os
import shutil
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # competition cap: image under 1 MiB
EXPECT_W = 1024
EXPECT_H = 1024


def sha256_file(path):
    """SHA-256 hex digest of a file, streamed in 64 KiB blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def read_png_size(path):
    """Return (width, height) from the PNG IHDR chunk.

    Reads only the 33-byte header (8 signature + 25 IHDR bytes) and
    checks the chunk type is IHDR; raises ValueError otherwise.
    """
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33:
        raise ValueError("file too short to be a PNG: %d bytes" % len(head))
    if head[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    if head[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk first")
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    return width, height


def validate_source(path):
    """Guard 1: input validation. Returns (size, sha256) on success."""
    if not os.path.isfile(path):
        raise FileNotFoundError("entry image missing: %s" % path)
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError("entry image is empty: %s" % path)
    if size >= MAX_BYTES:
        raise ValueError(
            "entry image %d bytes exceeds the 1 MiB cap" % size)
    width, height = read_png_size(path)
    if (width, height) != (EXPECT_W, EXPECT_H):
        raise ValueError(
            "entry image is %dx%d, expected %dx%d"
            % (width, height, EXPECT_W, EXPECT_H))
    return size, sha256_file(path)


def prepare_output_dir(path):
    """Guard 2 (part 1): the output directory must exist and be a dir."""
    if os.path.exists(path) and not os.path.isdir(path):
        raise NotADirectoryError(
            "output path exists and is not a directory: %s" % path)
    os.makedirs(path, exist_ok=True)
    if not os.path.isdir(path):
        raise NotADirectoryError(
            "could not create output directory: %s" % path)


def copy_and_verify(src, dst, src_size, src_sha):
    """Copy src to dst, then verify the result byte for byte.

    Guard 2 (part 2): the destination must not already be a directory.
    Guard 3: the copied file must be non-empty and match the source in
    both size and SHA-256. Returns the destination SHA-256.
    """
    if os.path.isdir(dst):
        raise IsADirectoryError("destination is a directory: %s" % dst)
    shutil.copyfile(src, dst)
    if not os.path.isfile(dst):
        raise ValueError("destination is not a regular file after copy: %s"
                         % dst)
    os.chmod(dst, 0o644)  # file this process created; never a directory
    dst_size = os.path.getsize(dst)
    if dst_size == 0:
        raise ValueError("copied file is empty: %s" % dst)
    if dst_size != src_size:
        raise ValueError(
            "copied size %d differs from source size %d"
            % (dst_size, src_size))
    dst_sha = sha256_file(dst)
    if dst_sha != src_sha:
        raise ValueError("copied SHA-256 differs from source SHA-256")
    return dst_sha


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")
    src_size, src_sha = validate_source(src)
    prepare_output_dir(out_dir)
    dst_sha = copy_and_verify(src, dst, src_size, src_sha)
    print("copied %s (%d bytes) -> %s" % (src, src_size, dst))
    print("sha256 %s" % dst_sha)
    print("OK")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(1)
