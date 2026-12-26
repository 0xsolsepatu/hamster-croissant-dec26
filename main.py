#!/usr/bin/env python3
"""Wordless picture: a tiny hamster hauling an enormous croissant.

Copies the bundled 1024x1024 entry.png next to this script to the
output destination. Standard library only: no Pillow, no network,
no fonts. Deterministic: the output is byte-identical to entry.png.
"""
import os
import shutil
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    with open(src, "rb") as f:
        header = f.read(len(PNG_MAGIC))
    if header != PNG_MAGIC:
        print("bundled entry.png is not a PNG", file=sys.stderr)
        return 1
    if len(sys.argv) > 1:
        dest = sys.argv[1]
    elif os.path.isdir("/output") and os.access("/output", os.W_OK):
        dest = "/output/entry.png"
    else:
        dest = os.path.join(os.getcwd(), "entry.png")
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    if os.path.abspath(src) != os.path.abspath(dest):
        shutil.copyfile(src, dest)
    print(dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
