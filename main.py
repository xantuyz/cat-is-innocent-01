#!/usr/bin/env python3
"""Entrypoint: ship the committed entry.png to the output directory.

Standard library only, because the grader sandbox has no Pillow.
The picture itself was rendered at build time by render.py and is
committed next to this file; here we just copy it byte for byte and
verify the copy, so every run produces the identical image.
"""
import hashlib
import os
import shutil
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024


def output_dir(argv):
    """Where the grader wants entry.png: argv, env, then /output."""
    if len(argv) > 1 and argv[1]:
        return argv[1]
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    return "/output"


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as fh:
        head = fh.read(24)
    if head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        raise SystemExit("entry.png is not a PNG")
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    if width > 1024 or height > 1024:
        raise SystemExit("entry.png is %dx%d, over the 1024 cap"
                         % (width, height))
    size = os.path.getsize(source)
    if size > MAX_BYTES:
        raise SystemExit("entry.png exceeds 1 MiB: %d bytes" % size)

    dest_dir = output_dir(argv)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "entry.png")
    shutil.copyfile(source, dest)
    if digest(source) != digest(dest):
        raise SystemExit("copied entry.png differs from the committed one")
    print(dest, size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
