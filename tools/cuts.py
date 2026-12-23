#!/usr/bin/env python3
"""The sizes in web/ are cut from the masters in wallpapers/, and manifest.json names every file.

    python3 tools/cuts.py            every file is the one manifest.json names, and every cut was made from its master
    python3 tools/cuts.py --write    cut again what belongs to a changed master, and write the manifest

A cut is never larger than its master. "focus" in the manifest says which part stays when a side is cut off, in percent.
Pillow writes other bytes in another version, so a cut is bound to the digest of its master and not drawn again to compare.
"""
import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def size(data):
    """Width and height of a baseline or progressive JPEG, without a library."""
    at = 2
    while at + 9 < len(data) and data[at] == 0xFF:
        if data[at + 1] in (0xC0, 0xC1, 0xC2):
            return [int.from_bytes(data[at + 7:at + 9], "big"), int.from_bytes(data[at + 5:at + 7], "big")]
        at += 2 + int.from_bytes(data[at + 2:at + 4], "big")
    return None


def box(master, wanted, focus):
    """The largest part of the master with the shape of the cut, around its focus."""
    width, height = min(master[0], master[1] * wanted[0] / wanted[1]), min(master[1], master[0] * wanted[1] / wanted[0])
    left, top = (master[0] - width) * focus[0] / 100, (master[1] - height) * focus[1] / 100
    return tuple(round(v) for v in (left, top, left + width, top + height))


def cut(listed, pair, mode, name):
    from PIL import Image
    wanted, out = listed["cuts"][name]["size"], ROOT / f"web/{pair['id']}-{mode}-{name}.jpg"
    with Image.open(ROOT / f"wallpapers/{pair['id']}-{mode}.jpg") as image:
        made = image.convert("RGB").resize(tuple(wanted), Image.Resampling.LANCZOS, box=box(listed["master"], wanted, pair["focus"]))
    new = out.with_suffix(".new")
    made.save(new, "JPEG", quality=90 if wanted[0] > 640 else 82, optimize=True, progressive=True, subsampling=0 if wanted[0] > 640 else 2)
    new.replace(out)


def faults(listed):
    found, named = [], set()
    for pair in listed["pairs"]:
        for mode in ("light", "dark"):
            files = pair[mode]
            for name in ("master", *listed["cuts"]):
                path = f"wallpapers/{pair['id']}-{mode}.jpg" if name == "master" else f"web/{pair['id']}-{mode}-{name}.jpg"
                row, there = files.get(name), ROOT / path
                named.add(path)
                if not there.is_file():
                    found.append(f"{path} is missing")
                elif not row or row["path"] != path or row["sha256"] != digest(there) or row["bytes"] != there.stat().st_size:
                    found.append(f"{path} differs from the manifest")
                elif size(there.read_bytes()) != (listed["master"] if name == "master" else listed["cuts"][name]["size"]):
                    found.append(f"{path} has another size")
                elif name != "master" and (row.get("size"), row.get("focus")) != (listed["cuts"][name]["size"], pair["focus"]):
                    found.append(f"{path} was cut for another size or around another focus")
                elif name != "master" and row["of"] != files["master"]["sha256"]:
                    found.append(f"{path} was cut from an older master")
    have = {str(p.relative_to(ROOT)) for folder in ("wallpapers", "web") for p in (ROOT / folder).iterdir()}
    return found + [f"{path} is not in the manifest" for path in sorted(have - named)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true")
    given, place = parser.parse_args(), ROOT / "manifest.json"
    listed = json.loads(place.read_bytes())
    if given.write:
        (ROOT / "web").mkdir(exist_ok=True)
        for pair in listed["pairs"]:
            for mode in ("light", "dark"):
                files, row = pair[mode], lambda path: {"path": path, "sha256": digest(ROOT / path), "bytes": (ROOT / path).stat().st_size}
                files["master"] = row(f"wallpapers/{pair['id']}-{mode}.jpg")
                for name, about in listed["cuts"].items():
                    path, how = f"web/{pair['id']}-{mode}-{name}.jpg", {"of": files["master"]["sha256"], "size": about["size"], "focus": pair["focus"]}
                    old = files.get(name)
                    if not old or any(old.get(k) != v for k, v in how.items()) or not (ROOT / path).is_file() or digest(ROOT / path) != old["sha256"]:
                        cut(listed, pair, mode, name)
                    files[name] = row(path) | how
        new = place.with_suffix(".new")
        new.write_text(json.dumps(listed, indent=2) + "\n")
        new.replace(place)
    found = faults(listed)
    print("\n".join(found) or f"{len(listed['pairs']) * 2 * (1 + len(listed['cuts']))} pictures match", file=sys.stderr if found else sys.stdout)
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
