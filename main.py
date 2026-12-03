#!/usr/bin/env python3
"""Entrypoint for the news-image-20261203 entry.

The front page (Thursday 3 December 2026) is drawn by draw.py in this
session and shipped as entry.png. This program just copies that image
to the grader's output directory, so both runs write identical bytes.
No network, no randomness, no timestamps: the output is a byte copy
of the file in this repository.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import sys


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
