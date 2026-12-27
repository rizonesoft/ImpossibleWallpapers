#!/usr/bin/env python3
"""Every design under a desktop: seven ways to lay it, the labels that can be read on it, and the surface of the originals.

    python3 tools/views.py --check             the labels in manifest.json and docs/quality.md are the measured ones, and no surface has a fault
    python3 tools/views.py --write             measure again and write the labels into both
    python3 tools/views.py --surface [files]   only the surface, of the originals or of these JPEGs of this folder
    python3 tools/views.py --out build/views   draw the views, to look at
    python3 tools/views.py --same [commit]     each original still is the picture of that commit (HEAD), and how much sharper it is

With --faults build/faults, --check, --surface and --same also cut out the place of each fault into that new folder, at its own
size; --same puts the old picture, enlarged, and the difference beside it.

A desktop shows a picture whole, at Full HD, filled, stretched, fitted, centred or tiled. In each view the worst pixel under
the first five icons at the left says how well a white and a dark label can be read, without a shadow. The better one goes
into manifest.json when it reaches 4.5:1 in every view; a picture on which neither does is refused. Beside a picture that does
not fill the screen the desktop chooses the colour, so that is not measured.

A tall picture is laid on three phones, filled. One colour of clock has to be readable on all of them, at 3:1.
"""
import argparse
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager, suppress
from io import BytesIO
from pathlib import Path

import numpy
from PIL import Image, ImageChops

import cuts
from common.readme import renew
from common.shell import Refused, digest, inside

ROOT = cuts.ROOT
SCREENS = {(1024, 768): 1, (1920, 1080): 1, (3840, 2160): 2}     # and how large the desktop draws there
WAYS = ("filled", "stretched", "fitted", "centred", "tiled")
CELLS = [(8, 8 + 84 * n, 104, 92 + 84 * n) for n in range(5)]     # the first five icons, each with its label
READABLE = 4.5     # WCAG 2.2, 1.4.3
PHONES = ((1170, 2532), (1080, 2400), (1080, 1920))
CLOCK = (10, 8, 90, 28)     # where the clock and the date stand on a locked phone, in percent: left, top, right, bottom
LARGE = 3.0     # WCAG 2.2, 1.4.3, for large letters
LIGHT = numpy.array([c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (n / 255 for n in range(256))])
LABELS = {"#FFFFFF": "white", "#1B1B1B": "dark"}
SMALLEST = 32     # pixels on a side, for the surface
LIMITS = {"blocks": 1.8, "a seam": 3.5, "steps": 0.006}
STAGING = "build/.staging"     # where a folder is made; only this tool uses it, and each run empties it first
SHOWN = 256     # pixels on a side, of the place of a fault that is cut out
APART = 12     # levels of 255 between an original and the one it replaces, in the worst cell of 16 pixels


def lay(size, screen, way):
    """(the part of the picture that is shown, where it stands on the screen), each as left, top, right, bottom. Not for tiled."""
    (w, h), (wide, high) = size, screen
    if way == "stretched":
        return (0, 0, w, h), (0, 0, wide, high)
    if way == "centred":
        x, y = (wide - w) // 2, (high - h) // 2
        return (max(-x, 0), max(-y, 0), min(w, wide - x), min(h, high - y)), (max(x, 0), max(y, 0), min(wide, x + w), min(high, y + h))
    if way == "filled":
        scale = max(wide / w, high / h)
        cw, ch = min(w, wide / scale), min(h, high / scale)
        return ((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2), (0, 0, wide, high)
    scale = min(wide / w, high / h)     # fitted
    pw, ph = min(wide, round(w * scale)), min(high, round(h * scale))
    x, y = (wide - pw) // 2, (high - ph) // 2
    return (0, 0, w, h), (x, y, x + pw, y + ph)


def draw(picture, screen, way, box=("stretched", "fitted")):
    """(the screen, the part of it that the picture covers)"""
    view = Image.new("RGB", screen)
    if way == "tiled":
        for y in range(0, screen[1], picture.height):
            for x in range(0, screen[0], picture.width):
                view.paste(picture, (x, y))
        return view, (0, 0, *screen)
    part, place = lay(picture.size, screen, way)
    how = Image.Resampling.BOX if way in box else Image.Resampling.BILINEAR     # as Impossible OS does it
    shown = picture.resize((place[2] - place[0], place[3] - place[1]), how, box=part)
    view.paste(shown, place[:2])
    return view, place


def views(picture):
    """(name, screen, the covered part, how large the desktop draws)"""
    yield "whole", picture, (0, 0, *picture.size), 1
    yield "full-hd", *draw(picture, (1920, 1080), "stretched", ()), 1
    for screen, scale in SCREENS.items():
        for way in WAYS:
            yield f"{way}-{screen[0]}x{screen[1]}", *draw(picture, screen, way), scale


def phones(picture):
    """As views(), for a tall picture."""
    for screen in PHONES:
        yield "{}x{}".format(*screen), *draw(picture, screen, "filled"), 1


def contrast(view, place, scale, cells=CELLS):
    """{label: (its contrast at the worst pixel, that pixel, the number of the icon)}; empty when no icon stands on the picture."""
    found = {}
    for number, cell in enumerate(cells, 1):
        left, top = (max(a * scale, b) for a, b in zip(cell[:2], place[:2]))
        right, bottom = (min(a * scale, b) for a, b in zip(cell[2:], place[2:]))
        if left >= right or top >= bottom:
            continue
        ground = LIGHT[numpy.asarray(view.crop((left, top, right, bottom)))] @ (0.2126, 0.7152, 0.0722)
        for label in LABELS:
            light = LIGHT[int(label[1:3], 16)]     # both are grey
            ratio = (numpy.maximum(ground, light) + 0.05) / (numpy.minimum(ground, light) + 0.05)
            y, x = numpy.unravel_index(ratio.argmin(), ratio.shape)
            one = float(ratio[y, x]), (int(left + x), int(top + y)), number
            found[label] = min(found.get(label, one), one)
    return found


def lowest(picture):
    """{label: (its lowest contrast of all views, the pixel, the icon, the view)}"""
    found = {}
    for name, view, place, scale in views(picture):
        for label, one in contrast(view, place, scale).items():
            found[label] = min(found.get(label, (*one, name)), (*one, name))
    return found


def label(picture):
    """({"colour": the better label, "contrast": its lowest}, what is wrong with it or None, [(view, what, pixel)] of the fault)"""
    worst = lowest(picture)
    colour = max(worst, key=lambda name: worst[name][0])
    cut = lambda value: int(value * 10 + 1e-9) / 10     # never rounded up to a pass
    if worst[colour][0] >= READABLE:
        return {"colour": colour, "contrast": cut(worst[colour][0])}, None, []
    places = " and ".join(f"a {LABELS[name]} one reaches {cut(ratio)}:1 at {x}, {y} under icon {icon} in {view}" for name, (ratio, (x, y), icon, view) in worst.items())
    return None, f"has no label that can be read everywhere: {places}, not {READABLE}:1", [(view, f"{LABELS[name]}-label", at) for name, (_, at, _, view) in worst.items()]


def clocks(picture):
    """{colour: (its lowest contrast behind the clock of all phones, the pixel, the box, the phone)}"""
    worst = {}
    for name, view, place, scale in phones(picture):
        (w, h), (left, top, right, bottom) = view.size, CLOCK
        box = w * left // 100, h * top // 100, -(-w * right // 100), -(-h * bottom // 100)
        for colour, one in contrast(view, place, scale, [box]).items():
            worst[colour] = min(worst.get(colour, (*one, name)), (*one, name))
    return worst


def clock(picture):
    """(what is wrong with the place of the clock or None, [(view, what, pixel)] of the fault)"""
    worst = clocks(picture)
    if max(ratio for ratio, *_ in worst.values()) >= LARGE:
        return None, []
    places = " and ".join(f"a {LABELS[colour]} one reaches {int(ratio * 100) / 100}:1 at {x}, {y} on a phone of {view}" for colour, (ratio, (x, y), _, view) in worst.items())
    return f"has no clock that can be read on every phone: {places}, not {LARGE:g}:1", [(view, f"{LABELS[colour]}-clock", at) for colour, (_, at, _, view) in worst.items()]


def cells(values, side):
    """The mean of each square with this side. A square that the right or the lower edge cuts goes on as the edge is."""
    values = values.reshape(*values.shape[:2], -1)
    values = numpy.pad(values, [(0, -n % side) for n in values.shape[:2]] + [(0, 0)], mode="edge")
    high, wide = (n // side for n in values.shape[:2])
    return values.reshape(high, side, wide, side, -1).mean((1, 3))


def surface(picture):
    """How much each fault of a surface shows, and where: {name: (value, place in words, a pixel where it is seen)}."""
    grey = numpy.asarray(picture.convert("L"), dtype=numpy.int16)
    found, side = dict.fromkeys(LIMITS, (0.0, "", (0, 0))), SMALLEST
    for one, way, line in ((grey, "across", "column"), (grey.T, "down", "row")):
        d = numpy.diff(one, axis=1)
        soft = numpy.abs(d)
        at = numpy.arange(d.shape[1]) % 8 == 7
        calm = soft < 12     # the grid of a JPEG shows where the picture is calm, not in its grain or at an edge
        mean = lambda which: (soft[:, which] * calm[:, which]).sum() / max(1, calm[:, which].sum())
        jumps = numpy.abs(numpy.median(d, axis=0))
        # A step: level on five pixels, a jump of 4 to 16, level on five pixels. Saved as a JPEG, level means one more or less; a higher jump is an edge that was drawn.
        n, quiet = d.shape[1] - 10, soft <= 1
        level = lambda at: numpy.logical_and.reduce([quiet[:, at + k:at + k + n] for k in range(5)]) & (numpy.abs(one[:, at:at + n] - one[:, at + 5:at + 5 + n]) <= 1)
        step = level(0) & (soft[:, 5:5 + n] >= 4) & (soft[:, 5:5 + n] <= 16) & level(6)
        y, x = numpy.unravel_index(step.argmax(), step.shape)
        most = cells(numpy.where(at, 7, -1) * (soft * calm), side - 1)[..., 0]     # where the grid stands out
        seam = int(jumps.argmax())
        row = cells(numpy.abs(d[:, seam:seam + 1] - numpy.median(d[:, seam])).repeat(side - 1, 1), side - 1)[:, 0, 0].argmin()     # where the seam is as clear as anywhere
        middle = lambda n, whole: min(int(n) * (side - 1) + side // 2, whole - 1)
        turn = lambda x, y: (int(x), int(y)) if way == "across" else (int(y), int(x))
        by, bx = numpy.unravel_index(most.argmax(), most.shape)
        first = turn(x + 6, y)
        for name, value, place, pixel in (("blocks", mean(at) / max(0.05, mean(~at)), way, turn(middle(bx, d.shape[1]), middle(by, d.shape[0]))), ("a seam", jumps.max(), f"at {line} {seam + 1}", turn(seam + 1, middle(row, d.shape[0]))),
                                          ("steps", 100 * step.mean(), f"{way}, the first at {first[0]}, {first[1]}", first)):
            found[name] = max(found[name], (float(value), place, pixel))
    return found


def flaws(picture):
    """[(what is wrong with the surface, its name, a pixel where it is seen)]. The limits lie between the originals and what was spoilt on purpose: docs/quality.md."""
    if min(picture.size) < SMALLEST:
        return [("is {} x {}, too small to be measured: {} pixels on each side at least".format(*picture.size, SMALLEST), "size", (0, 0))]
    return [(f"has {name} {place} ({value:.3g}, the limit is {LIMITS[name]})", name.removeprefix("a "), pixel) for name, (value, place, pixel) in surface(picture).items() if value > LIMITS[name]]


def originals(listed):
    """(design, light, "master" or "phone") of every original."""
    return [(p["id"], mode, kind) for p in listed["pairs"] for mode in ("light", "dark") for kind in cuts.originals(p, mode)]


def called(name, mode, kind="master"):
    return f"{name}-{mode}" + ("" if kind == "master" else f"-{kind}")


def original(listed, root, name, mode, kind="master"):
    """(its path, the picture), when it is the one of the manifest: a decoder says nothing of a byte that changed in the middle."""
    pair = next(p for p in listed["pairs"] if p["id"] == name)
    path, row = cuts.originals(pair, mode)[kind], pair[mode].get(kind)
    there = inside(root, path, "wallpapers")
    picture = cuts.picture(there, path)
    if not isinstance(row, dict) or row.get("path") != path or row.get("sha256") != digest(there.read_bytes()):
        raise Refused(f"{path} differs from the manifest: python3 tools/cuts.py --write")
    if kind == "phone":
        if list(picture.size) != cuts.TALL:
            raise Refused("{} is {} x {}, and a picture for phones has {} x {}".format(path, *picture.size, *cuts.TALL))
    elif fault := cuts.wrong(picture.size, listed) or cuts.wrong(row.get("size"), listed):
        raise Refused(f"{path} {fault}")
    if row.get("size") != list(picture.size):
        raise Refused("{} is {} x {}, and the manifest says {}: python3 tools/cuts.py --write".format(path, *picture.size, json.dumps(row.get("size"))))
    return path, picture


def around(picture, x, y):
    left, top = (max(0, min(at - SHOWN // 2, whole - SHOWN)) for at, whole in zip((x, y), picture.size))
    return picture.crop((left, top, min(left + SHOWN, picture.width), min(top + SHOWN, picture.height)))


def places(name, picture, where, laid=views):
    """{name of a file: the place of a fault at its own size}. where: [(view, what, pixel)]."""
    if not where:
        return {}
    wanted = {view for view, _, _ in where}
    drawn = {"whole": picture} if "whole" in wanted else {}
    for view, shown, _, _ in laid(picture) if len(drawn) < len(wanted) else ():
        if view in wanted:
            drawn[view] = shown
    found = {}
    for view, what, (x, y) in where:
        found[f"{name}-{view}-{what}-{x}-{y}.png"] = around(drawn[view], x, y)
    return found


def measure(listed, root, read=True, shown=None):
    """({design: {light or dark: its label}}, what is wrong with a label, what is wrong with a surface). read: with the labels. shown: takes the places of the faults."""
    def look(one):
        path, picture = original(listed, root, *one)
        tall, good = one[2] == "phone", None
        if not read:
            bad, where = None, []
        elif tall:
            bad, where = clock(picture)
        else:
            good, bad, where = label(picture)
        found = flaws(picture)
        if shown is not None:
            shown.update(places(called(*one), picture, where + [("whole", what, at) for _, what, at in found if what != "size"], phones if tall else views))
        return good, [f"{path} {bad}"] if bad else [], [f"{path} {words}" for words, _, _ in found]
    each = originals(listed)
    with ThreadPoolExecutor(2) as pool:
        seen = []
        for one in pool.map(look, each):
            seen.append(one)
            if sys.stderr.isatty():     # somebody waits
                print(f"{len(seen)} of {len(each)}: {called(*each[len(seen) - 1])}", file=sys.stderr)
    found = {}
    for (name, mode, kind), (good, _, _) in zip(each, seen):
        if kind == "master":
            found.setdefault(name, {})[mode] = good
    return found, [f for _, faults, _ in seen for f in faults], [f for _, _, faults in seen for f in faults]


def under(root, place):
    """Where a new folder of this name goes: under build/, which has to be a plain folder on this disk, because the folder moves there in one step."""
    build, staging = root / "build", root / STAGING
    if build.is_symlink() or build.exists() and build.stat().st_dev != root.stat().st_dev:
        raise Refused("build/ is a link or another disk: make it a plain folder")
    there = inside(root, str(place), "build")
    if there == build.resolve() or there.is_relative_to(staging.resolve()):
        raise Refused(f"{place} is this tool's own place; name a folder under build/")
    if there.exists():
        raise Refused(f"{place} exists already; name a new folder")
    return there


@contextmanager
def folder(root, place):
    """A new folder under build/, there whole or not at all: made in STAGING and moved. A run that is killed costs one more run."""
    there, staging = under(root, place), root / STAGING
    new = [p for p in there.parents if not p.exists()]
    try:
        if staging.exists():
            shutil.rmtree(staging)
        staging.mkdir(parents=True)
        yield staging
        there.parent.mkdir(parents=True, exist_ok=True)
        staging.rename(there)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        for one in new:     # the innermost first; one that somebody else uses by now stays
            with suppress(OSError):
                one.rmdir()
        raise


def out(listed, root, place):
    """Every view of every picture, in a new folder."""
    count = 0
    with folder(root, place) as made:
        for one in originals(listed):
            for view, picture, _, _ in (phones if one[2] == "phone" else views)(original(listed, root, *one)[1]):
                picture.save(made / f"{called(*one)}-{view}.png", compress_level=1)
                count += 1
    return count


def apart(new, old):
    """(how far the picture is from the one it replaces, in the worst cell of 16 pixels; the middle of that cell in the new one)"""
    each = numpy.abs(numpy.asarray(new.resize(old.size, Image.Resampling.LANCZOS), numpy.int16) - numpy.asarray(old, numpy.int16))
    worst = cells(each, 16).max(2)
    y, x = numpy.unravel_index(worst.argmax(), worst.shape)
    return float(worst[y, x]), tuple(int(min(n * 16 + 8, b - 1) * a / b) for n, a, b in zip((x, y), new.size, old.size))


def detail(picture, size):
    """What stands in the picture that this smaller size cannot hold, where there is most of it, in levels."""
    grey = picture.convert("L")
    above = numpy.asarray(grey, numpy.float32) - numpy.asarray(grey.resize(size, Image.Resampling.LANCZOS).resize(grey.size, Image.Resampling.LANCZOS), numpy.float32)
    return float(numpy.percentile(numpy.sqrt(cells(above * above, 32)), 99))


def enlarged(picture, size):
    """Only made larger, and saved as an original is."""
    out = BytesIO()
    picture.resize(size, Image.Resampling.BICUBIC).save(out, "JPEG", quality=95, subsampling=0)
    return Image.open(out).convert("RGB")


def same(listed, root, commit, shown=None):
    """(what is another picture than at that commit or gone since, a line for each original). shown: takes the places of the faults."""
    ask = lambda *words: subprocess.run(["git", *words], cwd=root, capture_output=True)
    at = ask("rev-parse", "--verify", "--quiet", "--end-of-options", f"{commit}^{{commit}}").stdout.decode().strip()
    if not at:
        raise Refused(f"{commit!r} is no commit of this repository")

    def git(*words):
        done = ask(*words)
        if done.returncode:
            raise Refused(f"{commit} cannot be read: {done.stderr.decode(errors='replace').strip()}")
        return done.stdout
    held = set(git("ls-tree", "-r", "-z", "--name-only", at, "--", "wallpapers/", "manifest.json").decode().split("\0"))
    try:
        rows = {row["path"]: row["sha256"] for pair in json.loads(git("show", f"{at}:manifest.json"))["pairs"] for mode in ("light", "dark") for row in (pair[mode][kind] for kind in ("master", "phone") if kind in pair[mode])}
    except (ValueError, KeyError, TypeError) as error:
        raise Refused(f"manifest.json of {commit} is not one of these pictures: {error!r}") from None

    def look(one):
        path, new = original(listed, root, *one)
        if path not in held:
            return None, f"{path}: not in {commit}, so there is nothing to compare"
        then = git("show", f"{at}:{path}")
        old = cuts.picture(BytesIO(then), f"{path} of {commit}")
        if digest(then) != rows.get(path):
            raise Refused(f"{path} of {commit} differs from the manifest of that commit")
        if new.width * old.height != new.height * old.width or new.width < old.width:
            return "{} is {} x {}, and {} x {} in {}".format(path, *new.size, *old.size, commit), None
        value, place = apart(new, old)
        if value > APART:
            if shown is not None:
                here, there = around(new, *place), around(old.resize(new.size, Image.Resampling.BICUBIC), *place)
                for what, picture in (("new", here), ("old", there), ("difference", ImageChops.difference(here, there))):
                    shown[f"{called(*one)}-{what}-{place[0]}-{place[1]}.png"] = picture
            return f"{path} is another picture than in {commit}: {value:.3g} apart at {place[0]}, {place[1]}, the limit is {APART}", None
        if new.size == old.size:
            return None, f"{path}: {value:.2g} apart, as large as before"
        times = detail(new, old.size) / max(0.1, detail(enlarged(old, new.size), old.size))     # a plain picture has none at all
        return None, f"{path}: {value:.2g} apart, {f'{times:.1f} times the detail of an enlarged file' if times >= 1.25 else 'no more detail than an enlarged file'}"
    with ThreadPoolExecutor(2) as pool:
        each = [pool.submit(look, one) for one in originals(listed)]
        if sys.stderr.isatty():     # somebody waits, and is told of each as it is done
            for number, done in enumerate(as_completed(each), 1):
                fault, line = done.result()
                print(f"{number} of {len(each)}: {fault or line}", file=sys.stderr)
        seen = [one.result() for one in each]
    here = {path for p in listed["pairs"] for mode in ("light", "dark") for path in cuts.originals(p, mode).values()}
    gone = sorted(path for path in held if path.endswith(".jpg") and path not in here)
    return [fault for fault, _ in seen if fault] + [f"{path} is in {commit}, and not here" for path in gone], [line for _, line in seen if line]


def differences(name, here, right):
    """What manifest.json says of a design and what is measured, field by field. As JSON: 5 is not 5.0, nor true 1."""
    say = lambda value: json.dumps(value, sort_keys=True)
    at = lambda fields, field: say(fields[field]) if field in fields else "missing"
    found = []
    for mode in right:
        old = here.get(mode) if isinstance(here, dict) else None
        if not isinstance(old, dict):
            found.append(f"{mode} is {say(old)}, measured is {say(right[mode])}")
            continue
        found += [f"{mode} {field} is {at(old, field)}, measured is {at(right[mode], field)}" for field in sorted({*old, *right[mode]}) if at(old, field) != at(right[mode], field)]
    if isinstance(here, dict):
        found += [f"{key} is {say(here[key])}, and there is no such light" for key in here if key not in right]
    return [f"manifest.json: labels of {name}, {fault}: python3 tools/views.py --write" for fault in found]


def table(seen, listed):
    """docs/quality.md as it is, and with the measured labels."""
    old = (ROOT / "docs/quality.md").read_text()
    begin, end = (f"\n<!-- {mark}made:labels -->\n" for mark in ("", "/"))
    if old.count(begin) != 1 or old.count(end) != 1 or old.index(begin) > old.index(end):
        raise Refused("docs/quality.md has no place for the labels: <!-- made:labels --> and <!-- /made:labels -->, each on a line of its own")
    rows = [f"| {p['title']}, {day} | `{seen[p['id']][mode]['colour']}` | {seen[p['id']][mode]['contrast']}:1 |" for p in listed["pairs"] for mode, day in (("light", "day"), ("dark", "night"))]
    return old, renew(old, {"labels": "| Picture | Label | Lowest contrast |\n| --- | --- | --- |\n" + "\n".join(rows)})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--check", action="store_true")
    what.add_argument("--write", action="store_true")
    what.add_argument("--surface", nargs="*", metavar="FILE")
    what.add_argument("--out", type=Path)
    what.add_argument("--same", nargs="?", const="HEAD", metavar="COMMIT")
    parser.add_argument("--faults", type=Path, metavar="FOLDER")
    given = parser.parse_args()
    if given.faults and (given.write or given.out):
        parser.error("--faults goes with --check, --surface or --same")
    try:
        if given.faults:
            under(ROOT, given.faults)     # before a minute of measuring
        shown = {} if given.faults else None
        if given.surface:
            found = []
            listed = cuts.read(ROOT) if any(path.startswith("wallpapers/") for path in given.surface) else {"pairs": []}
            known = {cuts.originals(p, mode)[kind]: (p["id"], mode, kind) for p in listed["pairs"] for mode in ("light", "dark") for kind in cuts.originals(p, mode)}
            for number, path in enumerate(given.surface, 1):
                picture = original(listed, ROOT, *known[path])[1] if path in known else cuts.picture(inside(ROOT, path, "."), path)
                bad = flaws(picture)
                found += [f"{path} {words}" for words, _, _ in bad]
                if shown is not None:
                    shown.update(places(f"{number}-{Path(path).stem}", picture, [("whole", what, at) for _, what, at in bad if what != "size"]))
            done = f"{len(given.surface)} surfaces are sound"
        elif given.out:
            print(f"{out(cuts.read(ROOT), ROOT, given.out)} views in {given.out}")
            return 0
        elif given.same:
            found, lines = same(cuts.read(ROOT), ROOT, given.same, shown)
            done = "\n".join(lines)
            if found and lines:
                print(done)
        else:
            listed = cuts.read(ROOT)
            seen, unread, found = measure(listed, ROOT, given.surface is None, shown)
            tall = len(originals(listed)) - 2 * len(seen)
            done = f"{2 * len(seen) + tall} surfaces are sound"
            if given.surface is None:
                found = unread + found
                stale = [] if found else [fault for p in listed["pairs"] for fault in differences(p["id"], p.get("labels"), seen[p["id"]])]
                done = f"{2 * len(seen)} pictures measured in {2 + len(SCREENS) * len(WAYS)} views each" + (f", and {tall} tall ones on {len(PHONES)} phones" if tall else "")
                if not found:
                    old, new = table(seen, listed)
                    if given.check:
                        found = stale + (["docs/quality.md: the table of the labels is not the measured one: python3 tools/views.py --write"] if new != old else [])
                    if given.write and stale:
                        for pair in listed["pairs"]:
                            pair["labels"] = seen[pair["id"]]
                        cuts.place(ROOT / "manifest.json", lambda beside: beside.write_text(json.dumps(listed, indent=2) + "\n"))
                    if given.write and new != old:
                        cuts.place(ROOT / "docs/quality.md", lambda beside: beside.write_text(new))
        if shown:
            with folder(ROOT, given.faults) as made:
                for name, picture in shown.items():
                    picture.save(made / name)
            found.append(f"{len(shown)} places in {given.faults}")
    except (Refused, OSError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    print("\n".join(found) or done, file=sys.stderr if found else sys.stdout)
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main())
