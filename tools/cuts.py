#!/usr/bin/env python3
"""The sizes in web/ are cut from the masters in wallpapers/, and manifest.json names every file.

    python3 tools/cuts.py            every file is the one manifest.json names, and every cut shows its part of its master
    python3 tools/cuts.py --write    cut again what belongs to a changed master, and write the manifest

A cut is never larger than its master. "focus" in the manifest says which part stays when a side is cut off, in percent.
Pillow writes other bytes in another version, so a cut is not drawn again to compare its bytes: both are made small and
compared as pictures. For the same reason a lost cut is not made again by a machine: importers know it by its digest.
"""
import argparse
import json
import re
import sys
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from common.shell import Refused, slug

ROOT = Path(__file__).resolve().parents[1]
LEAST = [2560, 1440]     # docs/quality.md
# Measured on the first 40 cuts: a true one differs from its master by 1.33 of 255 at most, one that is 5 percent of the focus off by 3.
ALIKE = 2


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(root=ROOT):
    """manifest.json in the shape every tool here relies on. The rows of the files may be missing: --write makes them."""
    try:
        listed = json.loads((root / "manifest.json").read_bytes())
    except ValueError as error:
        raise Refused(f"manifest.json is no JSON: {error}") from None
    text = lambda v: isinstance(v, str) and v.strip()
    table = lambda v: isinstance(v, dict)
    pixels = lambda v: isinstance(v, list) and len(v) == 2 and all(type(n) is int and n > 0 for n in v)

    def need(row, where, **right):
        for key, test in right.items():
            if not table(row) or key not in row or not test(row[key]):
                raise Refused(f"manifest.json: {where} has no right {key!r}")
    need(listed, "it", schema_version=lambda v: v == 1, licence=text, default=table, master=lambda v: pixels(v) and all(a >= b for a, b in zip(v, LEAST)),
         cuts=lambda v: table(v) and v, pairs=lambda v: isinstance(v, list) and v)
    for name, about in listed["cuts"].items():
        need(about, f"the cut {name}", size=pixels, **{"for": text})
        if name == "master" or any(c > m for c, m in zip(about["size"], listed["master"])):
            raise Refused(f"manifest.json: the cut {name} would be larger than its master" if name != "master" else "manifest.json: a cut is named master")
    for pair in listed["pairs"]:
        need(pair, "a design", id=text)
        slug(pair["id"])
        need(pair, pair["id"], title=text, line=text, about=text, light=table, dark=table,
             focus=lambda v: isinstance(v, list) and len(v) == 2 and all(type(n) in (int, float) and 0 <= n <= 100 for n in v),
             colours=lambda v: isinstance(v, list) and v and all(isinstance(c, str) and re.fullmatch("#[0-9A-Fa-f]{6}", c) for c in v))
    names = [p["id"] for p in listed["pairs"]]
    if twice := sorted({n for n in names if names.count(n) > 1}):
        raise Refused(f"manifest.json: {twice[0]} is there twice")
    need(listed["default"], "the default", pair=lambda v: v in names, mode=lambda v: v in ("light", "dark"))
    return listed


def picture(path, name):
    """The whole picture, decoded. A damaged one, one cut short, another format and a turned or tagged one are refused."""
    try:
        with Image.open(path, formats=["JPEG"]) as image:
            tags = sorted({"exif", "icc_profile", "xmp", "photoshop", "comment"} & set(image.info))
            made = image.convert("RGB")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise Refused(f"{name} is no whole JPEG: {error}".replace(str(path), name)) from None
    if tags:
        raise Refused(f"{name} carries {', '.join(tags)}")
    return made


def box(master, wanted, focus):
    """The largest part of the master with the shape of the cut, around its focus."""
    width, height = min(master[0], master[1] * wanted[0] / wanted[1]), min(master[1], master[0] * wanted[1] / wanted[0])
    left, top = (master[0] - width) * focus[0] / 100, (master[1] - height) * focus[1] / 100
    return tuple(round(v) for v in (left, top, left + width, top + height))


def small(image, wanted, part=None):
    return image.resize((160, max(1, round(160 * wanted[1] / wanted[0]))), Image.Resampling.BOX, box=part)


def place(out, write):
    """Written beside its place first. A write that breaks off leaves the old file, and nothing beside it."""
    new = out.with_suffix(".new")
    try:
        write(new)
        new.replace(out)
    except BaseException:
        new.unlink(missing_ok=True)
        raise


@lru_cache(maxsize=4)     # the website is built twice in one test run, from the same files
def shown(root, state):
    """What the pictures themselves show wrong. state holds the size, the focus and the digest of each, so it also tells when to look again."""
    found = []
    for master, wanted, focus, cuts in state:
        try:
            whole = picture(root / master[0], master[0])
            if list(whole.size) != list(wanted):
                raise Refused("{} is {} x {}, not {} x {}".format(master[0], *whole.size, *wanted))
        except Refused as error:
            found.append(str(error))
            continue
        for path, _, size in cuts:
            try:
                image = picture(root / path, path)
            except Refused as error:
                found.append(str(error))
                continue
            if list(image.size) != list(size):
                found.append("{} is {} x {}, not {} x {}".format(path, *image.size, *size))
            elif max(ImageStat.Stat(ImageChops.difference(small(image, size), small(whole, size, box(wanted, size, focus)))).mean) > ALIKE:
                found.append(f"{path} does not show its part of {master[0]}")
    return tuple(found)


def faults(listed, root=ROOT):
    found, named, state = [], set(), []
    for pair in listed["pairs"]:
        for mode in ("light", "dark"):
            files, master = pair[mode], f"wallpapers/{pair['id']}-{mode}.jpg"
            found += [f"manifest.json: {pair['id']} has a row {name!r} by {mode} that is no size" for name in files if name != "master" and name not in listed["cuts"]]
            have = {}
            for name in ("master", *listed["cuts"]):
                path = master if name == "master" else f"web/{pair['id']}-{mode}-{name}.jpg"
                row, there = files.get(name), root / path
                named.add(path)
                if not there.is_file():
                    found.append(f"{path} is missing")
                    continue
                data = there.read_bytes()
                have[name] = path, sha256(data).hexdigest()
                if not isinstance(row, dict) or (row.get("path"), row.get("sha256"), row.get("bytes")) != (*have[name], len(data)):
                    found.append(f"{path} differs from the manifest")
                elif name != "master" and (row.get("size"), row.get("focus")) != (listed["cuts"][name]["size"], pair["focus"]):
                    found.append(f"{path} was cut for another size or around another focus")
                elif name != "master" and isinstance(files.get("master"), dict) and row.get("of") != files["master"].get("sha256"):
                    found.append(f"{path} was cut from an older master")
            if "master" in have:
                state.append((have["master"], tuple(listed["master"]), tuple(pair["focus"]), tuple((*have[n], tuple(listed["cuts"][n]["size"])) for n in have if n != "master")))
    there = {str(p.relative_to(root)) for folder in ("wallpapers", "web") if (root / folder).is_dir() for p in (root / folder).iterdir()}
    found += [f"{path} is not in the manifest" for path in sorted(there - named)]
    return found or list(shown(root, tuple(state)))


def write(listed, root=ROOT):
    """Every master is decoded before the first cut is made. The manifest comes last, so a run that broke off is done again."""
    for pair in listed["pairs"]:
        for mode in ("light", "dark"):
            path = f"wallpapers/{pair['id']}-{mode}.jpg"
            if not (root / path).is_file():
                raise Refused(f"{path} is missing")
            if list((whole := picture(root / path, path)).size) != listed["master"]:
                raise Refused("{} is {} x {}, not {} x {}".format(path, *whole.size, *listed["master"]))
    (root / "web").mkdir(exist_ok=True)
    row = lambda path: {"path": path, "sha256": digest(root / path), "bytes": (root / path).stat().st_size}
    for pair in listed["pairs"]:
        for mode in ("light", "dark"):
            files, whole = {"master": row(f"wallpapers/{pair['id']}-{mode}.jpg")}, None
            for name, about in listed["cuts"].items():
                wanted, path = about["size"], f"web/{pair['id']}-{mode}-{name}.jpg"
                how, old = {"of": files["master"]["sha256"], "size": wanted, "focus": pair["focus"]}, pair[mode].get(name)
                if not isinstance(old, dict) or any(old.get(k) != v for k, v in how.items()) or not (root / path).is_file() or digest(root / path) != old.get("sha256"):
                    whole = whole or picture(root / files["master"]["path"], files["master"]["path"])
                    made = whole.resize(tuple(wanted), Image.Resampling.LANCZOS, box=box(listed["master"], wanted, pair["focus"]))
                    large = wanted[0] > 640
                    place(root / path, lambda new: made.save(new, "JPEG", quality=90 if large else 82, optimize=True, progressive=True, subsampling=0 if large else 2))
                files[name] = row(path) | how
            pair[mode] = files
    place(root / "manifest.json", lambda new: new.write_text(json.dumps(listed, indent=2) + "\n"))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true")
    given = parser.parse_args()
    try:
        listed = read()
        if given.write:
            write(listed)
        found = faults(listed)
    except (Refused, OSError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    print("\n".join(found) or f"{len(listed['pairs']) * 2 * (1 + len(listed['cuts']))} pictures match", file=sys.stderr if found else sys.stdout)
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main())
