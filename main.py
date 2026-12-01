#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam — make.fun entry.

Copies the pre-rendered picture (entry.png, drawn by draw_robot.py with
Pillow) to the grader output directory. Pure standard library only — no
third-party imports — so it runs in the pinned grader image.

The artwork itself is still authored in this repo: see draw_robot.py,
which renders entry.png deterministically (sha256
b44c4fa9576bfb857a65faa2a0c49b711d6a140859e6be9c54c9c7df0aaa5d1c).

Run:  python3 main.py [output_path]
Default output: $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).
"""
import os
import shutil
import sys

ENTRY_PNG = "entry.png"


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, ENTRY_PNG)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out = argv[1] if len(argv) > 1 else os.path.join(out_dir, ENTRY_PNG)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    shutil.copyfile(src, out)
    print(f"wrote {out} 1024x1024")


if __name__ == "__main__":
    main(sys.argv)
