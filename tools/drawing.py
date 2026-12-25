#!/usr/bin/env python3
"""Draws the original pictures of a design: python3 tools/drawing.py aurora --out build/aurora

Two wide ones at 3840 x 2160 and two tall ones at 1440 x 3120, by day and by night, each drawn at its own size and never
enlarged. The files in wallpapers/ are the design: another version of numpy or Pillow draws the same picture with other bytes."""
import argparse
import importlib
import shutil
import sys
import tempfile
from pathlib import Path

from common.shell import ROOT, Refused
from draw import paint

DESIGNS = tuple(sorted(path.stem for path in (Path(__file__).parent / "draw").glob("*.py") if path.stem != "paint"))
SIZES = {"": (3840, 2160), "-phone": (1440, 3120)}


def drawn(design):
    """(name of the file, the light of the picture)"""
    program = importlib.import_module(f"draw.{design}")
    for kind, size in SIZES.items():
        for mode, values in program.draw(*size).items():
            yield f"{design}-{mode}{kind}.jpg", values


def write(design, out):
    out = out.resolve()
    if out.exists():
        raise Refused(f"{out} exists already; name a new folder")
    if out.is_relative_to((ROOT / "wallpapers").resolve()):
        raise Refused(f"{out} lies in wallpapers/, which has the designs themselves; name a folder in build/")
    out.parent.mkdir(parents=True, exist_ok=True)
    made = Path(tempfile.mkdtemp(prefix=".drawing-", dir=out.parent))
    try:
        for name, values in drawn(design):
            paint.picture(values).save(made / name, quality=97, subsampling=0, optimize=True)
        made.chmod(0o755)
        made.rename(out)
    except BaseException:
        shutil.rmtree(made, ignore_errors=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("design", choices=DESIGNS)
    parser.add_argument("--out", type=Path, required=True, help="a new folder")
    options = parser.parse_args()
    try:
        write(options.design, options.out)
    except (Refused, OSError) as error:
        print(f"drawing: {error}", file=sys.stderr)
        return 1
    print(f"four pictures in {options.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
