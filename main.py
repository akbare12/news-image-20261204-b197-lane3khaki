#!/usr/bin/env python3
"""Copy the pre-rendered news sheet to the grader output directory."""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    # entry.png is rendered at build time by gen.py and committed in-repo.
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(dst)


if __name__ == "__main__":
    main()
