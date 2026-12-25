#!/usr/bin/env python3
"""The sizes in web/ are cut from the masters in wallpapers/, and manifest.json names every file.

    python3 tools/cuts.py            every file is the one manifest.json names, and every cut shows its part of its master
    python3 tools/cuts.py --write    cut again what belongs to a changed master, and write the manifest

"master" in the manifest is the least size of an original; the row of each says its own, of the same shape. A cut is never
larger than its master, and one that would be as large is not made, because that file is there already. A design with
"phone": true has two tall originals as well, wallpapers/phone/<design>-<light or dark>.jpg; nothing is cut from them. "focus" in the manifest says which part stays when a side is cut off, in percent.
The Pillow of requirements.txt makes the same bytes every time, so the check makes each cut again: one that is damaged, or
of another picture, is found although its digest was renewed. What no tool can know is whether a new master that decodes
whole was damaged before it came: a person looks at each at full size, as docs/quality.md says.
"""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image

from common.shell import Refused, inside, slug

ROOT = Path(__file__).resolve().parents[1]
LEAST = [2560, 1440]     # docs/quality.md
TALL = [1440, 3120]     # a picture made for phones, exactly
MOST = 8192     # a side; more is refused before it is decoded
NEEDED = {"640", "1920", "2560", "laptop", "tablet"}     # the website shows them, and 2560 is what an importer had before an original grew


def pillow(root=ROOT):
    """Another Pillow writes other bytes, and every cut would look wrong."""
    want = re.search(r"(?m)^pillow==(\S+)$", (root / "requirements.txt").read_text())
    if not want or want[1] != Image.__version__:
        raise Refused(f"Pillow {Image.__version__} is not the one of requirements.txt: python3 -m pip install -r requirements.txt")


def wrong(size, listed):
    """What is wrong with the size of an original, or None."""
    least = listed["master"]
    if not (isinstance(size, (list, tuple)) and len(size) == 2 and all(type(n) is int for n in size)):
        return "has no size: python3 tools/cuts.py --write"
    if size[0] < least[0] or size[1] < least[1]:
        return "is {} x {}, and an original has {} x {} at least".format(*size, *least)
    if size[0] * least[1] != size[1] * least[0]:
        return "is {} x {}, not of the shape of {} x {}".format(*size, *least)


def made(listed, size):
    """The names of the cuts of an original of this size."""
    return [name for name, about in listed["cuts"].items() if about["size"] != list(size)]


def originals(pair, mode):
    """{the name of the row: the path} of each original of a design in this light."""
    file = f"{pair['id']}-{mode}.jpg"
    return {"master": f"wallpapers/{file}"} | ({"phone": f"wallpapers/phone/{file}"} if pair.get("phone") else {})


def title(path):
    """The name of a picture where files of all folders stand together, as in an archive."""
    folder, _, file = path.rpartition("/")
    return file.replace(".jpg", "-phone.jpg") if folder == "wallpapers/phone" else file


def at(root, path):
    """Where a picture stands. A link that leads out of its folder is refused: the file would be one that only this computer has."""
    return inside(root, path, path.partition("/")[0])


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
    need(listed, "it", schema_version=lambda v: type(v) is int and v == 1, licence=text, default=table, master=lambda v: pixels(v) and all(a >= b for a, b in zip(v, LEAST)),
         phone=lambda v: pixels(v) and v == TALL, cuts=lambda v: table(v) and v, pairs=lambda v: isinstance(v, list) and v)
    if missing := sorted(NEEDED - listed["cuts"].keys()):
        raise Refused(f"manifest.json: the cut {missing[0]} is missing")
    for name, about in listed["cuts"].items():
        need(about, f"the cut {name}", size=pixels, **{"for": text})
        if name == "phone":
            raise Refused("manifest.json: a cut is named phone")
        if name == "master" or any(c > m for c, m in zip(about["size"], listed["master"])):
            raise Refused(f"manifest.json: the cut {name} would be larger than its master" if name != "master" else "manifest.json: a cut is named master")
    if listed["cuts"]["2560"]["size"] != LEAST:
        raise Refused("manifest.json: the cut 2560 is not {} x {}".format(*LEAST))
    for pair in listed["pairs"]:
        need(pair, "a design", id=text)
        slug(pair["id"])
        need({"phone": False} | pair, pair["id"], phone=lambda v: type(v) is bool)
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
            if max(image.size) > MOST:
                raise Refused("{} is {} x {}, more than {} on a side".format(name, *image.size, MOST))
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


def cut(whole, wanted, focus):
    """The bytes of a cut. A larger original loses its fine grain on the way down, and at 90 its soft sky would show the squares of a JPEG."""
    out, large, fine = BytesIO(), wanted[0] > 640, 97 if whole.size[0] > LEAST[0] else 90
    image = whole.resize(tuple(wanted), Image.Resampling.LANCZOS, box=box(whole.size, wanted, focus))
    image.save(out, "JPEG", quality=fine if large else 82, optimize=True, progressive=True, subsampling=0 if large else 2)
    return out.getvalue()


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
    def look(one):
        master, wanted, focus, cuts = one
        try:
            whole = picture(root / master[0], master[0])
            if list(whole.size) != list(wanted):
                raise Refused("{} is {} x {}, not {} x {}".format(master[0], *whole.size, *wanted))
        except Refused as error:
            return [str(error)]
        found = []
        for path, _, size in cuts:
            try:
                image = picture(root / path, path)
            except Refused as error:
                found.append(str(error))
                continue
            if list(image.size) != list(size):
                found.append("{} is {} x {}, not {} x {}".format(path, *image.size, *size))
            elif (root / path).read_bytes() != cut(whole, size, focus):
                found.append(f"{path} is not the cut of {master[0]}")
        return found
    with ThreadPoolExecutor(2) as pool:
        return tuple(fault for found in pool.map(look, state) for fault in found)


def faults(listed, root=ROOT):
    pillow(root)
    found, named, state = [], set(), []
    for pair in listed["pairs"]:
        for mode in ("light", "dark"):
            files, own = pair[mode], originals(pair, mode)
            size = files["master"].get("size") if isinstance(files.get("master"), dict) else None
            if fault := wrong(size, listed):
                found.append(f"manifest.json: the original of {pair['id']} by {mode} {fault}")
                size = listed["master"] if "has no size" in fault else size
            sizes, have = made(listed, size), {}
            found += [f"manifest.json: {pair['id']} has a row {name!r} by {mode} that is no size" for name in files if name not in own and name not in listed["cuts"]]
            found += [f"manifest.json: {pair['id']} has a row {name!r} by {mode}, and its original is that size" for name in files if name in listed["cuts"] and name not in sizes]
            for name in (*own, *sizes):
                path = own.get(name) or f"web/{pair['id']}-{mode}-{name}.jpg"
                named.add(path)
                try:
                    row, there = files.get(name), at(root, path)
                except Refused as error:
                    found.append(str(error))
                    continue
                if not there.is_file():
                    found.append(f"{path} is missing")
                    continue
                data = there.read_bytes()
                have[name] = path, sha256(data).hexdigest()
                if not isinstance(row, dict) or (row.get("path"), row.get("sha256"), row.get("bytes")) != (*have[name], len(data)):
                    found.append(f"{path} differs from the manifest")
                elif name == "phone":
                    if json.dumps(row.get("size")) != json.dumps(TALL):     # 1440.0 is not 1440
                        found.append(f"manifest.json: the row of {path} does not say {TALL[0]} x {TALL[1]}")
                elif name != "master" and (row.get("size"), row.get("focus")) != (listed["cuts"][name]["size"], pair["focus"]):
                    found.append(f"{path} was cut for another size or around another focus")
                elif name != "master" and isinstance(files.get("master"), dict) and row.get("of") != files["master"].get("sha256"):
                    found.append(f"{path} was cut from an older master")
            if "master" in have:
                state.append((have["master"], tuple(size), tuple(pair["focus"]), tuple((*have[n], tuple(listed["cuts"][n]["size"])) for n in have if n not in own)))
            if "phone" in have:
                state.append((have["phone"], tuple(TALL), (50, 50), ()))
        light, dark = (pair[mode]["master"].get("size") if isinstance(pair[mode].get("master"), dict) else None for mode in ("light", "dark"))
        if light != dark:
            found.append(f"manifest.json: the two originals of {pair['id']} differ in size")
    there = {str(p.relative_to(root)) for folder in ("wallpapers", "web") if (root / folder).is_dir() for p in (root / folder).rglob("*") if not p.is_dir()}
    found += [f"{path} is not in the manifest" for path in sorted(there - named)]
    return found or list(shown(root, tuple(state)))


def write(listed, root=ROOT):
    """Every master is decoded before the first cut is made. The manifest comes last, so a run that broke off is done again."""
    pillow(root)
    sizes = {}
    for pair in listed["pairs"]:
        for mode in ("light", "dark"):
            path = f"wallpapers/{pair['id']}-{mode}.jpg"
            if not at(root, path).is_file():
                raise Refused(f"{path} is missing")
            sizes[path] = list(picture(root / path, path).size)
            if fault := wrong(sizes[path], listed):
                raise Refused(f"{path} {fault}")
            if tall := originals(pair, mode).get("phone"):
                if not at(root, tall).is_file():
                    raise Refused(f"{tall} is missing")
                size = list(picture(root / tall, tall).size)
                if size != TALL:
                    raise Refused("{} is {} x {}, and a picture for phones has {} x {}".format(tall, *size, *TALL))
        light, dark = (sizes[f"wallpapers/{pair['id']}-{mode}.jpg"] for mode in ("light", "dark"))
        if light != dark:
            raise Refused("the two originals of {} differ in size: {} x {} and {} x {}".format(pair["id"], *light, *dark))
    (root / "web").mkdir(exist_ok=True)
    row = lambda path: {"path": path, "sha256": digest(root / path), "bytes": (root / path).stat().st_size}
    for pair in listed["pairs"]:
        for mode in ("light", "dark"):
            path = f"wallpapers/{pair['id']}-{mode}.jpg"
            files, whole = {"master": row(path) | {"size": sizes[path]}}, None
            for name in made(listed, sizes[path]):
                wanted, path = listed["cuts"][name]["size"], f"web/{pair['id']}-{mode}-{name}.jpg"
                how, old = {"of": files["master"]["sha256"], "size": wanted, "focus": pair["focus"]}, pair[mode].get(name)
                if not isinstance(old, dict) or any(old.get(k) != v for k, v in how.items()) or not (root / path).is_file() or digest(root / path) != old.get("sha256"):
                    whole = whole or picture(root / files["master"]["path"], files["master"]["path"])
                    place(root / path, lambda new: new.write_bytes(cut(whole, wanted, pair["focus"])))
                files[name] = row(path) | how
            if tall := originals(pair, mode).get("phone"):
                files["phone"] = row(tall) | {"size": TALL}
            pair[mode] = files
    place(root / "manifest.json", lambda new: new.write_text(json.dumps(listed, indent=2) + "\n"))
    for pair in listed["pairs"]:     # an original that became smaller has no need of a cut any more, nor of one that a killed run began
        for mode in ("light", "dark"):
            for name in listed["cuts"].keys() - pair[mode].keys():
                for end in ("jpg", "new"):
                    (root / f"web/{pair['id']}-{mode}-{name}.{end}").unlink(missing_ok=True)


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
    print("\n".join(found) or f"{sum(len(p[mode]) for p in listed['pairs'] for mode in ('light', 'dark'))} pictures match", file=sys.stderr if found else sys.stdout)
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main())
